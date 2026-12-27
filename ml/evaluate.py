"""One final batch of held-out evaluation for the four locked models + descriptive Permutation Importance."""
from datetime import datetime, timezone
import os
from pathlib import Path
import platform

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[1] / ".cache/matplotlib"))
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_curve

from common import (
    CLASSES,
    FEATURES,
    ROOT,
    digest,
    frame,
    positive_probability,
    read_json,
    save_json,
    scores,
    verify_split_inputs,
    xy,
)

TEAL = "#1F5E4B"
AMBER = "#C67D24"
SLATE = "#334155"
FOREST_DARK = "#132A24"
SAGE = "#6B8F83"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "grid.color": "#E2E8F0",
    "grid.linewidth": 0.6,
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FAFBFA",
})


def finish(figs: Path, name: str):
    plt.tight_layout()
    plt.savefig(figs / f"{name}.png", dpi=180, bbox_inches="tight")
    plt.close()


def main():
    split = verify_split_inputs()
    lock = read_json(ROOT / "models/selection_lock.json")
    for relative, key in [
        ("ml/protocol.json", "protocol_sha256"),
        ("data/splits.json", "split_sha256"),
        ("models/serving.json", "serving_sha256"),
        ("reports/error_group_boundaries.json", "error_groups_sha256"),
        ("models/dev_feature_bounds.json", "dev_feature_bounds_sha256"),
    ]:
        if digest(ROOT / relative) != lock[key]:
            raise ValueError(f"Frozen file changed: {relative}")
    parity = read_json(ROOT / "reports/parity.json")
    if not parity["passed"]:
        raise ValueError("Python/Node parity has not passed.")
    for role, entry in lock["models"].items():
        for suffix, key in [("json", "json_sha256"), ("joblib", "joblib_sha256")]:
            if digest(ROOT / f"models/{role}.{suffix}") != entry[key]:
                raise ValueError(f"Frozen model changed: {role}")
        if not any(p["role"] == role and p["passed"] and p["modelSha256"] == entry["json_sha256"] for p in parity["models"]):
            raise ValueError("Stale parity evidence.")

    lock_hash = digest(ROOT / "models/selection_lock.json")
    output = ROOT / "reports/evaluation.json"
    if output.exists():
        if read_json(output)["selection_lock_sha256"] != lock_hash:
            raise ValueError("An evaluation exists for a different frozen selection. Do not tune against test.")
        print("Final evaluation already exists for this lock; reused without another test run.")
        return

    df = frame()
    dev, test = df.loc[split["development"]], df.loc[split["test"]]
    xdev, ydev = xy(dev)
    xtest, ytest = xy(test)
    cv = read_json(ROOT / "reports/cv_summary.json")

    result = {
        "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
        "selection_lock_sha256": lock_hash,
        "serving_role": lock["serving_role"],
        "class_order": CLASSES,
        "test_used_for_selection": False,
        "models": {},
    }
    predictions = pd.DataFrame({
        "row_id": test.index,
        "excel_row": [int(str(r)[1:]) + 1 for r in test.index],
        "actual": test.Class.to_numpy(),
    })
    curves = {}
    models = {}
    for role in lock["models"]:
        model = joblib.load(ROOT / f"models/{role}.joblib")
        models[role] = model
        pdev, ptest = positive_probability(model, xdev), positive_probability(model, xtest)
        train_score, test_score = scores(ydev, pdev), scores(ytest, ptest)
        curves[role] = (ytest, ptest)
        result["models"][role] = {
            "candidateId": lock["selected_candidates"][role],
            "train": train_score,
            "test": test_score,
            "gap": {m: train_score[m] - test_score[m] for m in ["accuracy", "f1_macro", "roc_auc"]},
            "cv": next(s for s in cv if s["id"] == lock["selected_candidates"][role]),
        }
        predictions[f"{role}_pBesni"] = ptest
        predictions[f"{role}_label"] = [CLASSES[int(p >= 0.5)] for p in ptest]

    selected = lock["serving_role"]
    selected_p = curves[selected][1]
    selected_pred = (selected_p >= 0.5).astype(int)
    boundaries = read_json(ROOT / "reports/error_group_boundaries.json")
    groups = []
    for feature, cutoffs in boundaries.items():
        assignment = np.searchsorted(cutoffs, test[feature].to_numpy(), side="right")
        for group in range(4):
            mask = assignment == group
            n = int(mask.sum())
            errors_n = int((selected_pred[mask] != ytest[mask]).sum())
            groups.append({
                "feature": feature,
                "group": group + 1,
                "lower": None if group == 0 else cutoffs[group - 1],
                "upper": None if group == 3 else cutoffs[group],
                "interval": "lower inclusive, upper exclusive",
                "n": n,
                "errors": errors_n,
                "error_rate": errors_n / n if n else None,
            })
    result["error_groups"] = groups

    errors = []
    for i in np.flatnonzero(selected_pred != ytest):
        rid = str(test.index[i])
        errors.append({
            "row_id": rid,
            "excel_row": int(rid[1:]) + 1,
            "actual": CLASSES[ytest[i]],
            "predicted": CLASSES[selected_pred[i]],
            "pBesni": float(selected_p[i]),
            "features": {f: float(test.iloc[i][f]) for f in FEATURES},
        })
    result["errors"] = errors
    result["paired_forest_vs_tree"] = {
        "tree_wrong_forest_right": int(((predictions.tree_label != predictions.actual) & (predictions.forest_label == predictions.actual)).sum()),
        "tree_right_forest_wrong": int(((predictions.tree_label == predictions.actual) & (predictions.forest_label != predictions.actual)).sum()),
        "both_correct": int(((predictions.tree_label == predictions.actual) & (predictions.forest_label == predictions.actual)).sum()),
        "both_wrong": int(((predictions.tree_label != predictions.actual) & (predictions.forest_label != predictions.actual)).sum()),
        "note": "Descriptive paired comparison only; serving model was selected before test.",
    }
    result["feature_importance"] = {
        role: dict(zip(FEATURES, models[role].named_steps["model"].feature_importances_.tolist()))
        for role in ["tree", "forest"]
    }

    # Optional extension: Permutation importance (descriptive only, NOT used for model selection).
    perm_out = {"scoring": "f1_macro", "n_repeats": 30, "random_state": 42, "note": "Descriptive only; not causal and not used to select models."}
    for split_name, Xm, ym in [("development", xdev, ydev), ("test_descriptive", xtest, ytest)]:
        perm_out[split_name] = {}
        for role in ["tree", "forest"]:
            pi = permutation_importance(models[role], Xm, ym, scoring="f1_macro", n_repeats=30, random_state=42, n_jobs=1)
            perm_out[split_name][role] = {
                feat: {
                    "mean": float(pi.importances_mean[i]),
                    "std": float(pi.importances_std[i]),
                }
                for i, feat in enumerate(FEATURES)
            }
    result["permutation_importance"] = perm_out

    predictions.to_csv(ROOT / "reports/test_predictions.csv", index=False, lineterminator="\r\n")
    result["predictions_sha256"] = digest(ROOT / "reports/test_predictions.csv")
    save_json(output, result)

    # Save environment snapshot
    save_json(ROOT / "reports/environment.json", {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "os": platform.platform(),
        "python": platform.python_version(),
        "machine": platform.machine(),
        "libraries": lock["versions"],
    })

    # Figures (Tuhib palette)
    figs = ROOT / "reports/figures"
    figs.mkdir(parents=True, exist_ok=True)

    # Confusion matrices
    role_vi = {"majority": "Lớp phổ biến", "stump": "Decision stump", "tree": "Cây cắt tỉa (đang dùng)", "forest": "Random Forest (300)"}
    fig, axes = plt.subplots(1, 4, figsize=(13.6, 3.6))
    for ax, (role, values) in zip(axes, result["models"].items()):
        matrix = values["test"]["confusion_matrix"]
        ax.imshow(matrix, cmap="YlGn", vmin=0, vmax=90)
        for i in range(2):
            for j in range(2):
                ax.text(j, i, str(matrix[i][j]), ha="center", va="center", fontsize=12, fontweight="bold",
                        color="white" if matrix[i][j] > 52 else FOREST_DARK)
        ax.set_xticks([0, 1], CLASSES, fontsize=9)
        ax.set_yticks([0, 1], CLASSES, fontsize=9)
        ax.set_xlabel("Dự đoán", fontsize=9)
        ax.set_title(role_vi[role], fontsize=10, fontweight="bold", color=FOREST_DARK)
    axes[0].set_ylabel("Nhãn thật", fontsize=9)
    fig.suptitle("Ma trận nhầm lẫn trên 180 mẫu test độc lập (90 Kecimen / 90 Besni)", fontsize=11.5, fontweight="bold", color=FOREST_DARK, y=1.03)
    finish(figs, "confusion_matrices")

    # ROC curve on test
    plt.figure(figsize=(6.8, 5.2))
    roc_styles = [
        ("majority", "Lớp phổ biến", "#94A3B8", ":"),
        ("stump", "Decision stump", SAGE, "--"),
        ("tree", "Cây cắt tỉa (alpha=0.01)", TEAL, "-"),
        ("forest", "Random Forest (300)", AMBER, "-"),
    ]
    for role, label, color, ls in roc_styles:
        actual, p = curves[role]
        fpr, tpr, _ = roc_curve(actual, p)
        plt.plot(fpr, tpr, color=color, linestyle=ls, linewidth=2.2, label=f"{label} (AUC = {result['models'][role]['test']['roc_auc']:.4f})")
    plt.plot([0, 1], [0, 1], "k--", alpha=0.35, linewidth=1)
    plt.xlabel("False Positive Rate (lớp dương: Besni)", fontsize=9.5)
    plt.ylabel("True Positive Rate (lớp dương: Besni)", fontsize=9.5)
    plt.grid(True, alpha=0.6)
    plt.legend(loc="lower right", fontsize=8.5, frameon=True)
    plt.title("Đường cong ROC trên tập test độc lập (n = 180)", fontsize=11.5, fontweight="bold", color=FOREST_DARK, pad=10)
    finish(figs, "roc_test")

    # Train vs test gap
    plt.figure(figsize=(8.6, 4.4))
    idx = np.arange(4)
    role_keys = list(result["models"].keys())
    train_vals = [result["models"][r]["train"]["f1_macro"] for r in role_keys]
    test_vals = [result["models"][r]["test"]["f1_macro"] for r in role_keys]
    b1 = plt.bar(idx - 0.19, train_vals, 0.36, label="Train cuối (n = 720)", color=AMBER, alpha=0.88)
    b2 = plt.bar(idx + 0.19, test_vals, 0.36, label="Test độc lập (n = 180)", color=TEAL)
    for rect in list(b1) + list(b2):
        h = rect.get_height()
        plt.text(rect.get_x() + rect.get_width() / 2, h + 0.012, f"{h:.3f}", ha="center", va="bottom", fontsize=7.8, color=FOREST_DARK)
    plt.xticks(idx, [role_vi[r] for r in role_keys], fontsize=9)
    plt.ylim(0, 1.07)
    plt.ylabel("F1-macro", fontsize=9.5)
    plt.grid(axis="y", alpha=0.6)
    plt.legend(frameon=True, fontsize=9)
    plt.title("So sánh F1-macro giữa tập train cuối và test độc lập", fontsize=11.5, fontweight="bold", color=FOREST_DARK, pad=10)
    finish(figs, "train_test_gap")

    # Error groups by quartile
    plt.figure(figsize=(10.2, 4.4))
    labels = [f"{g['feature']}\nQ{g['group']} (n={g['n']})" for g in groups]
    rates = [100 * (g["error_rate"] or 0) for g in groups]
    colors = [TEAL if r < 16.5 else AMBER for r in rates]
    bars = plt.bar(labels, rates, color=colors, width=0.62)
    plt.axhline(100 * len(errors) / len(ytest), color=SLATE, linestyle="--", linewidth=1.2, label=f"TB test ({100 * len(errors) / len(ytest):.2f}%)")
    for rect, g in zip(bars, groups):
        plt.text(rect.get_x() + rect.get_width() / 2, rect.get_height() + 0.8, f"{g['errors']}/{g['n']}", ha="center", va="bottom", fontsize=8, color=FOREST_DARK)
    plt.ylabel("Tỷ lệ lỗi (%)", fontsize=9.5)
    plt.ylim(0, max(rates) + 6)
    plt.grid(axis="y", alpha=0.6)
    plt.legend(frameon=True, fontsize=8.5)
    plt.title("Tỷ lệ lỗi của cây cắt tỉa theo tứ phân vị (ngưỡng lấy từ tập phát triển)", fontsize=11.5, fontweight="bold", color=FOREST_DARK, pad=10)
    finish(figs, "error_groups")

    # Permutation importance vs Gini importance (extension figure)
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 4.5), sharey=True)
    y_pos = np.arange(len(FEATURES))
    for ax, role, title in [
        (axes[0], "tree", "Cây cắt tỉa (alpha = 0.01)"),
        (axes[1], "forest", "Random Forest (300 cây)"),
    ]:
        gini_v = [result["feature_importance"][role][f] for f in FEATURES]
        perm_dev_m = [perm_out["development"][role][f]["mean"] for f in FEATURES]
        perm_dev_s = [perm_out["development"][role][f]["std"] for f in FEATURES]
        ax.barh(y_pos - 0.18, gini_v, 0.34, label="Gini (MDI, train)", color=SAGE)
        ax.barh(y_pos + 0.18, perm_dev_m, 0.34, xerr=perm_dev_s, capsize=3, label="Permutation (dev, F1-macro)", color=TEAL)
        ax.set_yticks(y_pos, FEATURES, fontsize=9)
        ax.invert_yaxis()
        ax.set_xlabel("Mức đóng góp tương đối / suy giảm F1-macro", fontsize=8.8)
        ax.set_title(title, fontsize=10.5, fontweight="bold", color=FOREST_DARK)
        ax.grid(axis="x", alpha=0.6)
        ax.legend(fontsize=8, frameon=True)
    fig.suptitle("Phần mở rộng (mô tả): Gini Importance vs Permutation Importance (n_repeats = 30)", fontsize=11.5, fontweight="bold", color=FOREST_DARK)
    finish(figs, "permutation_importance")

    demo_prov = read_json(ROOT / "data/demo_samples_provenance.json") if (ROOT / "data/demo_samples_provenance.json").exists() else None
    tech_cases = read_json(ROOT / "data/technical_test_cases.json") if (ROOT / "data/technical_test_cases.json").exists() else None

    limitations = [
        "Chỉ phân biệt Kecimen/Besni từ 7 số đo hình học; không nhận ảnh thô trực tiếp.",
        "900 mẫu từ một nguồn UCI duy nhất; chưa có xác nhận trên dây chuyền hoặc dữ liệu ngoài nguồn.",
        "Xác suất là tỷ lệ lớp tại lá (cây) / trung bình xác suất lá (rừng), chưa hiệu chuẩn; không phải bảo đảm cho từng mẫu riêng lẻ.",
        "Nguồn không cung cấp ID lô/quả gốc nên chưa thể loại trừ hoàn toàn mọi dạng phụ thuộc ngoài vector trùng.",
        "Cảnh báo ngoài miền (OOD) chỉ so khoảng min–max / IQR của 720 mẫu phát triển theo từng biến đơn lẻ, chưa thay thế mô hình phát hiện OOD đa biến.",
        "Chỉ hỗ trợ sàng lọc tham khảo; không tự động loại sản phẩm.",
    ]
    metadata = {
        "status": "ready",
        "appName": "Tuhib",
        "modelVersion": f"tuhib-raisin-1-{lock['serving_sha256'][:12]}",
        "modelSha256": lock["serving_sha256"],
        "selectedRole": selected,
        "candidateId": lock["selected_candidates"][selected],
        "metrics": result["models"][selected]["test"],
        "trainMetrics": result["models"][selected]["train"],
        "comparison": result["models"],
        "experiments": cv,
        "errorGroups": groups,
        "errors": errors,
        "pairedForestVsTree": result["paired_forest_vs_tree"],
        "featureImportance": result["feature_importance"],
        "permutationImportance": perm_out,
        "devFeatureBounds": read_json(ROOT / "models/dev_feature_bounds.json"),
        "split": split["counts"],
        "splitClassCounts": split["class_counts"],
        "cvSeeds": [11, 23, 42, 67, 101],
        "selectionMetric": "F1-macro validation, mean of 5 seed averages",
        "finalSeed": 42,
        "threshold": 0.5,
        "tieClass": "Besni",
        "calibrated": False,
        "trainedAt": lock["created_at_utc"],
        "evaluatedAt": result["evaluated_at_utc"],
        "source": "https://archive.ics.uci.edu/dataset/850/raisin",
        "doi": "https://doi.org/10.24432/C5660T",
        "license": "CC BY 4.0",
        "sourceSha256": read_json(ROOT / "ml/protocol.json")["dataset_sha256"],
        "versions": lock["versions"],
        "parity": parity,
        "limitations": limitations,
        "demoSamples": demo_prov["form_samples"] if demo_prov else [],
        "demoCsvPath": "/sample_uci_dev.csv",
        "demoCsvCount": len(demo_prov["batch_csv_samples"]) if demo_prov else 0,
        "technicalCases": tech_cases["cases"] if tech_cases else [],
        "figures": [
            "depth_curve", "pruning_path", "alpha_curve", "forest_curve",
            "seed_stability", "confusion_matrices", "roc_test",
            "train_test_gap", "error_groups", "permutation_importance",
            "final_tree", "eda_distributions", "eda_correlation",
        ],
    }
    save_json(ROOT / "models/metadata.json", metadata)
    print({role: {m: round(values["test"][m], 6) for m in ["accuracy", "f1_macro", "roc_auc"]} for role, values in result["models"].items()})


if __name__ == "__main__":
    main()
