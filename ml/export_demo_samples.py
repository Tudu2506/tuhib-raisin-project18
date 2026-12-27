"""Extract traceable real UCI development samples for forms, CSV demos, and technical error tests.

Strictly uses the 720-row development split so held-out test samples are never leaked into demos.
"""
from common import FEATURES, ROOT, digest, frame, read_json, save_json, verify_split_inputs


def row_to_excel(row_id: str) -> int:
    # r0001 -> Excel row 2 (row 1 is header).
    return int(row_id[1:]) + 1


def extract_features(series) -> dict:
    out = {}
    for name in FEATURES:
        val = series[name]
        out[name] = int(val) if name in ("Area", "ConvexArea") and float(val).is_integer() else float(val)
    return out


def main():
    split = verify_split_inputs()
    manifest = read_json(ROOT / "data/source_manifest.json")
    df = frame()
    dev_ids = set(split["development"])
    dev = df.loc[split["development"]].copy()
    dev["excel_row"] = [row_to_excel(rid) for rid in dev.index]

    # Pick 3 named form samples strictly from development split:
    # 1. Clear Kecimen: smallest perimeter around 20th percentile of Kecimen.
    kec = dev[dev["Class"] == "Kecimen"].sort_values("Perimeter")
    bes = dev[dev["Class"] == "Besni"].sort_values("Perimeter")
    kec_clear = kec.iloc[int(len(kec) * 0.20)]
    bes_clear = bes.iloc[int(len(bes) * 0.80)]
    # 3. Intermediate/borderline sample: closest to median Perimeter across dev split.
    med_p = dev["Perimeter"].median()
    borderline = dev.iloc[(dev["Perimeter"] - med_p).abs().argsort().iloc[0]]

    def provenance_record(sample_id, label_vi, role_desc, series):
        rid = str(series.name)
        assert rid in dev_ids, f"Sample {rid} is not in development split!"
        return {
            "sample_id": sample_id,
            "label_vi": label_vi,
            "description": role_desc,
            "row_id": rid,
            "excel_row": row_to_excel(rid),
            "split": "development",
            "true_class": str(series["Class"]),
            "source_file": "data/raw/Raisin_Dataset/Raisin_Dataset.xlsx",
            "sheet_name": "Raisin_Grains_Dataset",
            "archive_sha256": manifest["archive_sha256"],
            "features": extract_features(series),
        }

    form_samples = [
        provenance_record(
            "dev_kecimen_typical",
            "Kecimen điển hình (UCI thật)",
            "Mẫu Kecimen thật ở phân vị 20% chu vi trong tập phát triển — dùng minh họa luồng dự đoán 1 mẫu.",
            kec_clear,
        ),
        provenance_record(
            "dev_besni_typical",
            "Besni điển hình (UCI thật)",
            "Mẫu Besni thật ở phân vị 80% chu vi trong tập phát triển — dùng đối chiếu trực tiếp hai giống.",
            bes_clear,
        ),
        provenance_record(
            "dev_borderline_case",
            "Mẫu vùng trung gian (UCI thật)",
            "Mẫu thật gần trung vị chu vi của tập phát triển — minh họa vùng hai giống dễ chồng lấn hình học.",
            borderline,
        ),
    ]

    # Pick 10 real development samples (5 Kecimen + 5 Besni across quantiles) for CSV batch demo.
    pcts = [0.10, 0.30, 0.50, 0.70, 0.90]
    batch_series = []
    for p in pcts:
        batch_series.append(kec.iloc[int((len(kec) - 1) * p)])
        batch_series.append(bes.iloc[int((len(bes) - 1) * p)])

    batch_provenance = []
    csv_lines = [",".join(FEATURES)]
    for i, s in enumerate(batch_series, start=1):
        rid = str(s.name)
        assert rid in dev_ids
        feats = extract_features(s)
        batch_provenance.append({
            "csv_data_row": i,
            "row_id": rid,
            "excel_row": row_to_excel(rid),
            "split": "development",
            "true_class": str(s["Class"]),
            "source_file": "data/raw/Raisin_Dataset/Raisin_Dataset.xlsx",
            "sheet_name": "Raisin_Grains_Dataset",
            "archive_sha256": manifest["archive_sha256"],
            "features": feats,
        })
        csv_lines.append(",".join(str(feats[f]) for f in FEATURES))

    demo_csv_path = ROOT / "frontend/public/sample_uci_dev.csv"
    demo_csv_path.parent.mkdir(parents=True, exist_ok=True)
    demo_csv_path.write_text("\n".join(csv_lines) + "\n", encoding="utf-8", newline="\r\n")

    save_json(ROOT / "data/demo_samples_provenance.json", {
        "note": (
            "Toàn bộ mẫu demo lấy trực tiếp từ 720 mẫu tập phát triển (development split) của workbook UCI gốc. "
            "Không dùng mẫu từ tập test độc lập. Tệp CSV dự đoán chỉ chứa 7 cột đặc trưng; nhãn thật và truy vết lưu tại đây."
        ),
        "archive_sha256": manifest["archive_sha256"],
        "processed_sha256": digest(ROOT / "data/processed/raisin.csv"),
        "split_sha256": digest(ROOT / "data/splits.json"),
        "demo_csv_path": "frontend/public/sample_uci_dev.csv",
        "demo_csv_sha256": digest(demo_csv_path),
        "form_samples": form_samples,
        "batch_csv_samples": batch_provenance,
    })

    # Technical test cases copied from the first real development sample (kec_clear).
    base_feats = extract_features(kec_clear)
    base_rid = str(kec_clear.name)
    base_excel = row_to_excel(base_rid)

    def mutate(test_id, title, field, new_val, expected_http, expected_behavior, purpose):
        mutated = dict(base_feats)
        old_val = mutated[field]
        mutated[field] = new_val
        return {
            "test_id": test_id,
            "is_technical_test": True,
            "title": title,
            "source_row_id": base_rid,
            "source_excel_row": base_excel,
            "source_split": "development",
            "modified_field": field,
            "original_value": old_val,
            "modified_value": new_val,
            "expected_http": expected_http,
            "expected_behavior": expected_behavior,
            "purpose": purpose,
            "features": mutated,
        }

    # Compute dev max Area/ConvexArea/Perimeter to build a valid-geometry OOD sample.
    ood_area = int(dev["Area"].max() * 1.15)
    ood_convex = max(ood_area + 5000, int(dev["ConvexArea"].max() * 1.15))
    ood_major = round(float(dev["MajorAxisLength"].max() * 1.15), 2)
    ood_perimeter = round(float(dev["Perimeter"].max() * 1.15), 2)
    ood_feats = dict(base_feats)
    ood_feats.update({
        "Area": ood_area,
        "ConvexArea": ood_convex,
        "MajorAxisLength": ood_major,
        "Perimeter": ood_perimeter,
    })

    technical_cases = [
        mutate(
            "tech_major_lt_minor",
            "Vi phạm trục lớn < trục nhỏ",
            "MajorAxisLength",
            round(float(base_feats["MinorAxisLength"]) - 50.0, 2),
            422,
            "Từ chối HTTP 422 với thông báo MajorAxisLength >= MinorAxisLength",
            "Kiểm thử ràng buộc hình học giữa trục lớn và trục nhỏ.",
        ),
        mutate(
            "tech_convex_lt_area",
            "Vi phạm bao lồi < diện tích",
            "ConvexArea",
            int(base_feats["Area"]) - 1000,
            422,
            "Từ chối HTTP 422 với thông báo ConvexArea >= Area",
            "Kiểm thử ràng buộc hình học giữa diện tích bao lồi và diện tích vùng.",
        ),
        mutate(
            "tech_eccentricity_gt_1",
            "Vi phạm miền Eccentricity > 1",
            "Eccentricity",
            1.25,
            422,
            "Từ chối HTTP 422 vì Eccentricity nằm ngoài [0, 1]",
            "Kiểm thử validation biên miền giá trị đặc trưng.",
        ),
        {
            "test_id": "tech_ood_range_warning",
            "is_technical_test": True,
            "title": "Hợp lệ hình học nhưng ngoài miền quan sát (OOD)",
            "source_row_id": base_rid,
            "source_excel_row": base_excel,
            "source_split": "development",
            "modified_field": "Area, ConvexArea, MajorAxisLength, Perimeter",
            "original_value": {k: base_feats[k] for k in ("Area", "ConvexArea", "MajorAxisLength", "Perimeter")},
            "modified_value": {k: ood_feats[k] for k in ("Area", "ConvexArea", "MajorAxisLength", "Perimeter")},
            "expected_http": 200,
            "expected_behavior": "Trả dự đoán HTTP 200 kèm oodWarnings cảnh báo các trường vượt max tập phát triển",
            "purpose": "Kiểm thử phần mở rộng cảnh báo ngoài miền quan sát (không thay đổi nhãn/xác suất).",
            "features": ood_feats,
        },
    ]

    save_json(ROOT / "data/technical_test_cases.json", {
        "warning": (
            "ĐÂY LÀ CÁC CA KIỂM THỬ KỸ THUẬT TẠO TỪ BẢN SAO MẪU THẬT TẬP PHÁT TRIỂN. "
            "TUYỆT ĐỐI KHÔNG ĐƯA VÀO HUẤN LUYỆN, ĐÁNH GIÁ MÔ HÌNH HAY DEMO DỰ ĐOÁN THÔNG THƯỜNG."
        ),
        "cases": technical_cases,
    })

    # Invalid CSV fixture (3 rows copied from batch_series[0:3], row 2 intentionally violates MajorAxisLength < MinorAxisLength).
    invalid_lines = [",".join(FEATURES)]
    for idx, s in enumerate(batch_series[:3], start=1):
        feats = extract_features(s)
        if idx == 2:
            feats["MajorAxisLength"] = round(float(feats["MinorAxisLength"]) - 40.0, 2)
        invalid_lines.append(",".join(str(feats[f]) for f in FEATURES))
    invalid_csv_path = ROOT / "data/technical_invalid_sample.csv"
    invalid_csv_path.write_text("\n".join(invalid_lines) + "\n", encoding="utf-8", newline="\r\n")

    print(
        f"Exported {len(form_samples)} form samples, {len(batch_provenance)} CSV dev samples, "
        f"and {len(technical_cases)} technical test cases (source split: development only)."
    )


if __name__ == "__main__":
    main()
