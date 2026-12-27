"""Development-only experiments, OOD range bounds, model selection, and locking.

This script NEVER accesses or scores held-out test rows.
"""
from datetime import datetime, timezone
import importlib.metadata
import os
from pathlib import Path
import time

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[1] / ".cache/matplotlib"))
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier, plot_tree

from common import (
    CLASSES,
    FEATURES,
    ROOT,
    digest,
    frame,
    positive_probability,
    protocol,
    save_json,
    scores,
    verify_split_inputs,
    xy,
)

FIG = ROOT / "reports/figures"
# Tuhib chart palette (distinct from reference purple theme)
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


def candidates(cfg):
    result = [
        dict(id="majority", experiment="baseline", kind="majority", params={}),
        dict(id="stump", experiment="baseline", kind="tree", params={"max_depth": 1}),
    ]
    for depth in cfg["depth_grid"]:
        result.append(dict(
            id=f"depth_{depth}",
            experiment="depth",
            kind="tree",
            params={"max_depth": depth, "min_samples_leaf": 1, "ccp_alpha": 0.0},
        ))
    for alpha in cfg["alpha_grid"]:
        result.append(dict(
            id=f"alpha_{alpha:g}",
            experiment="pruning",
            kind="tree",
            params={"max_depth": None, "min_samples_leaf": 1, "ccp_alpha": alpha},
        ))
    for trees in cfg["forest_grid"]:
        result.append(dict(
            id=f"forest_{trees}",
            experiment="forest",
            kind="forest",
            params={
                "n_estimators": trees,
                "max_depth": cfg["forest_max_depth"],
                "min_samples_leaf": cfg["forest_min_samples_leaf"],
                "max_features": cfg["forest_max_features"],
                "bootstrap": True,
                "n_jobs": 1,
            },
        ))
    return result


def make_model(candidate, seed):
    if candidate["kind"] == "majority":
        model = DummyClassifier(strategy="most_frequent")
    elif candidate["kind"] == "tree":
        model = DecisionTreeClassifier(criterion="gini", random_state=seed, **candidate["params"])
    else:
        model = RandomForestClassifier(criterion="gini", random_state=seed, **candidate["params"])
    return Pipeline([("model", model)])


def complexity(model):
    estimator = model.named_steps["model"]
    trees = estimator.estimators_ if isinstance(estimator, RandomForestClassifier) else [estimator]
    return float(np.mean([t.get_n_leaves() if hasattr(t, "tree_") else 1 for t in trees])), len(trees)


def rank(candidate, cfg):
    return (
        -round(candidate["f1_macro_mean"], cfg["score_tie_decimal_places"]),
        candidate["mean_leaves"],
        candidate["n_trees"],
        candidate["id"],
    )


def export_model(model, candidate):
    estimator = model.named_steps["model"]
    if isinstance(estimator, DummyClassifier):
        p = float(estimator.predict_proba(np.zeros((1, len(FEATURES))))[0, 1])
        trees = [{"left": [-1], "right": [-1], "feature": [-2], "threshold": [-2.0], "pBesni": [p]}]
    else:
        trees = []
        for tree in (estimator.estimators_ if isinstance(estimator, RandomForestClassifier) else [estimator]):
            t = tree.tree_
            values = t.value[:, 0, :]
            trees.append({
                "left": t.children_left.tolist(),
                "right": t.children_right.tolist(),
                "feature": t.feature.tolist(),
                "threshold": t.threshold.tolist(),
                "pBesni": (values[:, 1] / values.sum(axis=1)).tolist(),
            })
    return {
        "schemaVersion": 1,
        "candidateId": candidate["id"],
        "kind": candidate["kind"],
        "features": FEATURES,
        "classes": CLASSES,
        "inputDtype": "float32",
        "threshold": protocol()["threshold"],
        "tieClass": "Besni",
        "trees": trees,
    }


def compute_dev_feature_bounds(dev: pd.DataFrame) -> dict:
    """Compute observed range & Tukey IQR bounds strictly from the 720-row development set."""
    bounds = {}
    for col in FEATURES:
        s = dev[col]
        q1, med, q3 = s.quantile([0.25, 0.5, 0.75]).tolist()
        iqr = q3 - q1
        bounds[col] = {
            "min": float(s.min()),
            "max": float(s.max()),
            "q1": float(q1),
            "median": float(med),
            "q3": float(q3),
            "iqr": float(iqr),
            "mean": float(s.mean()),
            "std": float(s.std(ddof=1)),
            "tukey_low": float(q1 - 1.5 * iqr),
            "tukey_high": float(q3 + 1.5 * iqr),
        }
    return {
        "basis": "720-row development split only (no held-out test rows used).",
        "n_development": int(len(dev)),
        "note": "Out-of-range warnings are advisory only and never alter predicted label or probabilities.",
        "features": bounds,
    }


def figure(name):
    plt.tight_layout()
    plt.savefig(FIG / f"{name}.png", dpi=180, bbox_inches="tight")
    plt.close()


def plots(dev, cv, summaries, path, fitted):
    # 1. EDA distributions
    fig, axes = plt.subplots(2, 4, figsize=(13.5, 6.4))
    for feature, ax in zip(FEATURES, axes.flat):
        for cls, color in zip(CLASSES, [TEAL, AMBER]):
            ax.hist(dev.loc[dev.Class == cls, feature], bins=18, alpha=0.55, label=cls, color=color, edgecolor="white", linewidth=0.3)
        ax.set_title(feature, fontsize=10, fontweight="bold", color=FOREST_DARK)
        ax.set_ylabel("Số mẫu", fontsize=8)
        ax.grid(axis="y", alpha=0.6)
    axes.flat[-1].axis("off")
    handles, labels = axes.flat[0].get_legend_handles_labels()
    axes.flat[-1].legend(handles, labels, loc="center", frameon=True, title="Giống nho khô (n=720 dev)", fontsize=10)
    fig.suptitle("Phân bố 7 đặc trưng hình học trên tập phát triển (n = 720)", fontsize=12, fontweight="bold", color=FOREST_DARK)
    figure("eda_distributions")

    # 2. Correlation heatmap
    corr = dev[FEATURES].corr()
    plt.figure(figsize=(8.2, 6.2))
    im = plt.imshow(corr, vmin=-1, vmax=1, cmap="BrBG")
    plt.colorbar(im, label="Hệ số tương quan Pearson (r)")
    plt.xticks(range(7), FEATURES, rotation=38, ha="right", fontsize=9)
    plt.yticks(range(7), FEATURES, fontsize=9)
    for i in range(7):
        for j in range(7):
            val = corr.iloc[i, j]
            plt.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=8.5,
                     color="white" if abs(val) > 0.65 else FOREST_DARK)
    plt.title("Ma trận tương quan Pearson trên tập phát triển (n = 720)", fontsize=11.5, fontweight="bold", color=FOREST_DARK, pad=12)
    figure("eda_correlation")

    # 3. E01, E02, E03 curves
    specs = [
        ("depth", "depth_curve", "E01 — Ảnh hưởng của độ sâu cây (max_depth)", "max_depth (None = không giới hạn)"),
        ("pruning", "alpha_curve", "E02 — Chọn tham số cắt tỉa (ccp_alpha)", "ccp_alpha"),
        ("forest", "forest_curve", "E03 — So sánh Random Forest 50 / 100 / 300 cây", "Số lượng cây (n_estimators)"),
    ]
    for exp, filename, title, xlabel in specs:
        selected = [s for s in summaries if s["experiment"] == exp]
        axis = np.arange(len(selected))
        labels = [
            str(s["params"].get("max_depth") if exp == "depth" else s["params"].get("ccp_alpha") if exp == "pruning" else s["params"]["n_estimators"])
            for s in selected
        ]
        plt.figure(figsize=(8.8, 4.3))
        plt.plot(axis, [s["train_f1_macro_mean"] for s in selected], "o--", color=AMBER, linewidth=2, markersize=6, label="Train CV (trung bình)")
        plt.errorbar(
            axis,
            [s["f1_macro_mean"] for s in selected],
            yerr=[s["f1_macro_std"] for s in selected],
            fmt="s-",
            color=TEAL,
            linewidth=2.2,
            markersize=6,
            capsize=4,
            label="Validation CV (mean ± std, 5 seed)",
        )
        plt.xticks(axis, labels, fontsize=9)
        plt.xlabel(xlabel, fontsize=9.5)
        plt.ylabel("F1-macro", fontsize=9.5)
        ymin = 0.72 if exp == "forest" else 0.0
        plt.ylim(ymin, 1.03)
        plt.grid(True, alpha=0.6)
        plt.legend(frameon=True, fontsize=9)
        plt.title(title, fontsize=11.5, fontweight="bold", color=FOREST_DARK, pad=10)
        figure(filename)

    # 4. E02 Pruning path
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.2))
    axes[0].step(path["ccp_alphas"], path["impurities"], where="post", color=TEAL, linewidth=2)
    axes[0].set_ylabel("Tổng Gini impurity có trọng số", fontsize=9.5)
    axes[0].grid(True, alpha=0.6)
    axes[1].step(path["ccp_alphas"], path["leaves"], where="post", color=AMBER, linewidth=2)
    axes[1].set_ylabel("Số nút lá còn lại", fontsize=9.5)
    axes[1].grid(True, alpha=0.6)
    for ax in axes:
        ax.set_xlabel("ccp_alpha", fontsize=9.5)
        ax.axvline(0.01, color=SLATE, linestyle=":", linewidth=1.2, label="alpha = 0.01")
        ax.legend(fontsize=8)
    fig.suptitle("E02 — Đường cắt tỉa (Pruning path): train của seed 11, fold 1", fontsize=11.5, fontweight="bold", color=FOREST_DARK)
    figure("pruning_path")

    # 5. E04 Seed stability
    plt.figure(figsize=(8.6, 4.4))
    role_styles = [
        ("majority", "Lớp phổ biến", "#94A3B8", "v:"),
        ("stump", "Decision stump", SAGE, "^--"),
        ("tree", "Cây cắt tỉa (alpha=0.01)", TEAL, "o-"),
        ("forest", "Random Forest (300 cây)", AMBER, "s-"),
    ]
    for role, label, color, fmt in role_styles:
        _, candidate = fitted[role]
        means = cv[cv.candidate == candidate["id"]].groupby("seed").validation_f1_macro.mean()
        plt.plot(means.index.astype(str), means.values, fmt, color=color, linewidth=2, markersize=6, label=label)
    plt.ylabel("F1-macro validation (TB 5 fold)", fontsize=9.5)
    plt.xlabel("Seed cross-validation", fontsize=9.5)
    plt.ylim(0.28, 0.92)
    plt.grid(True, alpha=0.6)
    plt.legend(frameon=True, fontsize=8.5, loc="center right")
    plt.title("E04 — Độ ổn định qua 5 seed (11, 23, 42, 67, 101)", fontsize=11.5, fontweight="bold", color=FOREST_DARK, pad=10)
    figure("seed_stability")

    # 6. Final pruned decision tree
    estimator = fitted["tree"][0].named_steps["model"]
    plt.figure(figsize=(max(12, estimator.get_n_leaves() * 3.0), max(6.2, estimator.get_depth() * 2.8)))
    plot_tree(
        estimator,
        feature_names=FEATURES,
        class_names=CLASSES,
        filled=True,
        rounded=True,
        proportion=True,
        precision=3,
        fontsize=9,
    )
    plt.title("Cây quyết định cắt tỉa cuối cùng (ccp_alpha = 0.01, seed = 42, tập phát triển n = 720)", fontsize=12, fontweight="bold", color=FOREST_DARK, pad=12)
    figure("final_tree")


def main():
    cfg = protocol()
    split = verify_split_inputs()
    if (ROOT / "reports/evaluation.json").exists():
        raise ValueError("Final evaluation exists. Use scripts/reproduce.py for isolated reproduction; do not tune after test.")
    all_data = frame()
    dev = all_data.loc[split["development"]]
    FIG.mkdir(parents=True, exist_ok=True)
    (ROOT / "models").mkdir(exist_ok=True)

    definitions = candidates(cfg)
    records = []
    for candidate in definitions:
        print(f"CV {candidate['id']} — 25 fits", flush=True)
        for f in split["folds"]:
            xtrain, ytrain = xy(dev.loc[f["train"]])
            xval, yval = xy(dev.loc[f["validation"]])
            model = make_model(candidate, f["seed"])
            start = time.perf_counter()
            model.fit(xtrain, ytrain)
            fit_ms = (time.perf_counter() - start) * 1000
            start = time.perf_counter()
            pval = positive_probability(model, xval)
            predict_ms = (time.perf_counter() - start) * 1000
            train_score = scores(ytrain, positive_probability(model, xtrain))
            val_score = scores(yval, pval)
            leaves, trees = complexity(model)
            row = {
                "candidate": candidate["id"],
                "seed": f["seed"],
                "fold": f["fold"],
                "fit_ms": fit_ms,
                "predict_ms": predict_ms,
                "leaves": leaves,
                "trees": trees,
            }
            for key in ("accuracy", "f1_macro", "roc_auc"):
                row[f"train_{key}"] = train_score[key]
                row[f"validation_{key}"] = val_score[key]
            records.append(row)

    cv = pd.DataFrame(records)
    cv.to_csv(ROOT / "reports/cv_results.csv", index=False, lineterminator="\r\n")

    summaries = []
    for candidate in definitions:
        rows = cv[cv.candidate == candidate["id"]]
        seed_means = rows.groupby("seed").mean(numeric_only=True)
        summary = {**candidate, "seed_results": []}
        for metric in ("accuracy", "f1_macro", "roc_auc"):
            summary[f"{metric}_mean"] = float(seed_means[f"validation_{metric}"].mean())
            summary[f"{metric}_std"] = float(seed_means[f"validation_{metric}"].std(ddof=cfg["std_ddof"]))
            summary[f"train_{metric}_mean"] = float(seed_means[f"train_{metric}"].mean())
        for seed, row in seed_means.iterrows():
            summary["seed_results"].append({
                "seed": int(seed),
                **{m: float(row[f"validation_{m}"]) for m in ("accuracy", "f1_macro", "roc_auc")},
            })
        summary.update(
            mean_leaves=float(rows.leaves.mean()),
            n_trees=int(rows.trees.iloc[0]),
            fit_ms_mean=float(rows.fit_ms.mean()),
            predict_ms_mean=float(rows.predict_ms.mean()),
        )
        summaries.append(summary)

    tree = min([s for s in summaries if s["experiment"] == "pruning" and s["params"]["ccp_alpha"] > 0], key=lambda s: rank(s, cfg))
    forest = min([s for s in summaries if s["experiment"] == "forest"], key=lambda s: rank(s, cfg))
    final_choices = {"majority": summaries[0], "stump": summaries[1], "tree": tree, "forest": forest}
    serving_role = min(final_choices, key=lambda role: rank(final_choices[role], cfg))

    fitted = {}
    xdev, ydev = xy(dev)
    for role, candidate in final_choices.items():
        model = make_model(candidate, cfg["final_seed"])
        model.fit(xdev, ydev)
        joblib.dump(model, ROOT / f"models/{role}.joblib")
        save_json(ROOT / f"models/{role}.json", export_model(model, candidate))
        fitted[role] = (model, candidate)

    serving_path = ROOT / "models/serving.json"
    serving_path.write_bytes((ROOT / f"models/{serving_role}.json").read_bytes())

    f0 = split["folds"][0]
    xp, yp = xy(dev.loc[f0["train"]])
    pruning = DecisionTreeClassifier(random_state=f0["seed"]).cost_complexity_pruning_path(xp, yp)
    path = {
        "seed": f0["seed"],
        "fold": f0["fold"],
        "training_ids": f0["train"],
        "ccp_alphas": pruning.ccp_alphas.tolist(),
        "impurities": pruning.impurities.tolist(),
        "leaves": [int(DecisionTreeClassifier(random_state=f0["seed"], ccp_alpha=float(a)).fit(xp, yp).get_n_leaves()) for a in pruning.ccp_alphas],
    }
    save_json(ROOT / "reports/pruning_path.json", path)
    save_json(ROOT / "reports/cv_summary.json", summaries)

    groups = {feat: dev[feat].quantile(cfg["error_group_quantiles"]).tolist() for feat in cfg["error_group_features"]}
    save_json(ROOT / "reports/error_group_boundaries.json", groups)

    # Save OOD range bounds strictly from development set.
    dev_bounds = compute_dev_feature_bounds(dev)
    save_json(ROOT / "models/dev_feature_bounds.json", dev_bounds)

    lock = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "selection_basis": "Development CV only, before final test",
        "serving_role": serving_role,
        "protocol_sha256": digest(ROOT / "ml/protocol.json"),
        "split_sha256": digest(ROOT / "data/splits.json"),
        "processed_sha256": digest(ROOT / "data/processed/raisin.csv"),
        "serving_sha256": digest(serving_path),
        "error_groups_sha256": digest(ROOT / "reports/error_group_boundaries.json"),
        "dev_feature_bounds_sha256": digest(ROOT / "models/dev_feature_bounds.json"),
        "selected_candidates": {role: c["id"] for role, c in final_choices.items()},
        "models": {
            role: {
                "joblib_sha256": digest(ROOT / f"models/{role}.joblib"),
                "json_sha256": digest(ROOT / f"models/{role}.json"),
            }
            for role in final_choices
        },
        "versions": {name: importlib.metadata.version(name) for name in ["numpy", "pandas", "scikit-learn", "matplotlib", "openpyxl", "joblib"]},
    }
    save_json(ROOT / "models/selection_lock.json", lock)
    dev.describe(include="all").to_csv(ROOT / "reports/development_description.csv", lineterminator="\r\n")
    plots(dev, cv, summaries, path, fitted)
    print(f"Frozen selected model: {serving_role} / {final_choices[serving_role]['id']}. Test not evaluated.", flush=True)


if __name__ == "__main__":
    main()
