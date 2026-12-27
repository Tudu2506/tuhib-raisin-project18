# Phần học máy offline — Tuhib (Project 18)

Python (`pandas`, `scikit-learn`, `matplotlib`, `openpyxl`, `joblib`) chịu trách nhiệm tải dữ liệu, kiểm định chất lượng, chia tập, huấn luyện, đối chiếu parity và đánh giá test một lần. Backend web phục vụ suy luận vẫn là **Node.js + Express** nạp mô hình JSON đã khóa.

## 1. Chuẩn bị môi trường

Yêu cầu **Python 3.12** (đã kiểm chứng trên `Python 3.12.10` với `requirements-lock.txt`, do `scipy==1.18.1` yêu cầu Python ≥ 3.12):

```sh
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\python -m pip install -r requirements-lock.txt
# macOS / Linux:
# .venv/bin/python -m pip install -r requirements-lock.txt
```

- `requirements-lock.txt`: bộ khóa đầy đủ dùng để tái tạo artifact chính thức.
- `requirements.txt`: danh sách thư viện trực tiếp phục vụ phát triển.
- `requirements-docs.txt`: thư viện riêng (`python-docx`, `python-pptx`) chỉ cần khi sinh lại báo cáo DOCX và bộ 12 slide PPTX.

## 2. Thứ tự pipeline chuẩn (trong thư mục thí nghiệm mới)

```text
download_data.py → data.py → export_demo_samples.py → train.py → check_parity.py → evaluate.py
```

1. `ml/download_data.py`: tải trực tiếp (hoặc kiểm bản cục bộ với `--offline`) gói `raisin.zip` từ UCI ID 850, đối chiếu SHA-256 `5d516c040923fd154ecf85e31b6e1b5a096724fa0e68d588c33fb5a2f0c3e5db`, kiểm cấu trúc workbook `Raisin_Dataset.xlsx` (sheet `Raisin_Grains_Dataset`) và ghi `data/source_manifest.json`.
2. `ml/data.py`: kiểm chất lượng (thiếu, trùng vector đặc trưng, xung đột nhãn, hữu hạn, quan hệ hình học, thống kê IQR tham khảo), thêm mã truy vết `row_id` (`r0001`–`r0900`), tạo `data/processed/raisin.csv`, `data/splits.json` (720 dev / 180 test, `split_seed = 2026`, 5-fold × 5 seed `11, 23, 42, 67, 101`) và `reports/data_quality.json`.
3. `ml/export_demo_samples.py`: trích **chỉ từ tập phát triển (720 mẫu)** 3 mẫu form thật (`r0239`, `r0882`, `r0109`), 10 mẫu CSV thật (`frontend/public/sample_uci_dev.csv`, chỉ 7 cột đặc trưng), lưu truy vết nhãn thật vào `data/demo_samples_provenance.json` và tạo ca kiểm thử kỹ thuật tách biệt trong `data/technical_test_cases.json`.
4. `ml/train.py`: chạy 23 ứng viên × 25 lượt = 575 lượt fit trên tập phát triển (baseline `majority`/`stump`, E01 độ sâu, E02 pruning path/`ccp_alpha`, E03 Random Forest 50/100/300 cây, E04 ổn định 5 seed). Tính **ngưỡng cảnh báo OOD** (`models/dev_feature_bounds.json`) chỉ từ tập phát triển, khóa `models/selection_lock.json` và xuất JSON mô hình + biểu đồ Tuhib. **Tuyệt đối không chấm tập test.**
5. `ml/check_parity.py`: sinh 3.192 ca kiểm chứng (`2.880` dòng thật tập phát triển + `312` đầu vào kỹ thuật sát ngưỡng `float32`) và tự gọi `node scripts/check-parity.mjs` để xác nhận Node.js khớp Python.
6. `ml/evaluate.py`: kiểm tra lại SHA-256 khóa lựa chọn và bằng chứng parity rồi mới chấm **một lần duy nhất** trên 180 mẫu test. Xuất `reports/evaluation.json`, `reports/test_predictions.csv`, `models/metadata.json`, các biểu đồ test và phần mở rộng mô tả **Permutation Importance** (`n_repeats = 30`, `scoring = f1_macro`, `random_state = 42`).

## 3. Tái lập từ bản checkout đã khóa test

Vì tập test đã được đánh giá và khóa, `ml/train.py` chủ động từ chối chạy đè lên thư mục gốc. Dùng script tái lập cô lập để kiểm chứng lại toàn bộ 575 lượt fit:

```sh
.venv\Scripts\python scripts/reproduce.py
.venv\Scripts\python -m unittest discover -s ml -p "test_*.py" -v
node scripts/check-parity.mjs
```

Script tạo thư mục sạch trong `.cache/reproduction-*`, chạy lại đủ chuỗi `data.py → train.py → check_parity.py → evaluate.py`, rồi đối chiếu 7 phép kiểm (`split`, `selected_candidates`, `serving_model`, `all_json_models`, `test_metrics`, `test_predictions`, `dev_bounds`) và ghi `reports/reproduction.json`.

## 4. Quy ước tệp & kết nối Node.js

- `.gitattributes` giữ nguyên byte của các tệp mô hình, dữ liệu và giao thức có dấu kiểm. Các tệp văn bản khác dùng quy ước xuống dòng theo loại tệp.
- Backend Node.js nạp `models/serving.json` một lần khi khởi động sau khi kiểm SHA-256 với `selection_lock.json` và `metadata.json`. Backend sử dụng `Math.fround()` để khớp hành vi ép kiểu `float32` của `DecisionTreeClassifier` trong scikit-learn.
- Không huấn luyện lại theo request và không đưa CSV người dùng tải lên vào tập đánh giá.
