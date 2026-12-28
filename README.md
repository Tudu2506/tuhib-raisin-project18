# Tuhib — Project 18: Phân loại giống nho khô UCI Raisin

Ứng dụng web và pipeline học máy tái lập phân loại hai giống nho khô **`Kecimen`** và **`Besni`** từ **7 đặc trưng hình học** (bộ dữ liệu UCI Raisin ID 850, CC BY 4.0).

- **Nhóm thực hiện:** Đỗ Ngọc Tú (`12424032`) & Trần Đức Hiệp (`12424010`) — Lớp `124241`
- **Giảng viên hướng dẫn:** PGS.TS. Nguyễn Văn Hậu — Trường Đại học Công nghệ Kỹ thuật Hưng Yên
- **Stack:** Python (`pandas`, `scikit-learn`, `matplotlib`, `openpyxl`, `joblib`) cho ML offline · Node.js + Express cho API suy luận · React + TypeScript + Vite cho giao diện **Tuhib**

---

## 1. Kết quả chính của lần chạy mới

Mô hình đang phục vụ: **`tuhib-raisin-1-fe3677bd45ef`** (cây quyết định cắt tỉa `ccp_alpha = 0.01`, 7 node, 4 lá, `final_seed = 42`, chọn từ CV trên 720 mẫu phát triển trước khi mở test).

| Mô hình | F1-macro CV (dev, 5×5) | Accuracy test | F1-macro test | ROC-AUC test | Gap F1 (train–test) |
|---|---:|---:|---:|---:|---:|
| Lớp phổ biến (`majority`) | `0.3333 ± 0.0000` | `50.00%` | `0.3333` | `0.5000` | `0.00 đ.%` |
| Decision stump (`stump`) | `0.8626 ± 0.0040` | `82.78%` | `0.8278` | `0.8278` | `4.44 đ.%` |
| **Cây cắt tỉa (`alpha_0.01`)** | **`0.8638 ± 0.0050`** | **`83.89%`** | **`0.8389`** | `0.8741` | **`4.17 đ.%`** |
| Random Forest (`forest_300`) | `0.8636 ± 0.0035` | `83.89%` | `0.8385` | **`0.9136`** | `10.17 đ.%` |

- Ma trận nhầm lẫn trên test (`n = 180`, thứ tự `Kecimen / Besni`): `[[75, 15], [14, 76]]`.
- Đối chiếu Python ↔ Node.js (`reports/parity.json`): **3.192 ca** (`2.880` dòng thật tập phát triển + `312` ca kỹ thuật gần ngưỡng float32), **0 lệch nhãn**, **sai số xác suất tối đa `0`**.
- Benchmark độ trễ HTTP cục bộ (`reports/performance.json`, CPU `Intel Core i7-14650HX`, Node `v26.13.1`, lặp mẫu thật `r0239`): `batch_size = 1` đạt **p95 `0.952 ms`** (median `0.513 ms`); `batch_size = 1000` đạt **p95 `6.362 ms`** (median `4.502 ms`).
- GitHub Actions đã đạt trên Ubuntu và Windows tại commit `1cd99e5`. Mỗi runner thực hiện 28 kiểm thử, đối chiếu 3.192 ca Python–Node và tái lập 575 lượt huấn luyện với 7 phép so sánh. [Kết quả GitHub Actions](https://github.com/Tudu2506/tuhib-raisin-project18/actions/runs/52128756112)

## 2. Chạy ứng dụng từ máy mới

Yêu cầu: **Node.js ≥ 22.12** và **Python 3.12**.

```sh
# 1. Cài đặt và chạy kiểm thử Node + build + đối chiếu parity
npm ci
npm run verify

# 2. Chạy bản đóng gói tại cổng mặc định 4000
npm run build
npm start
```

Mở trình duyệt tại `http://127.0.0.1:4000`. Trên Windows có thể nhấp đúp `start.bat` và dùng URL in trong cửa sổ lệnh nếu cổng mặc định đang bận. Khi phát triển giao diện, chạy lệnh sau.

```sh
npm run dev
```

- Web (Vite): `http://127.0.0.1:5174`
- API health: `http://127.0.0.1:4000/api/health`

## 3. Tái lập pipeline học máy offline

```sh
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-lock.txt
.venv\Scripts\python ml/download_data.py
.venv\Scripts\python -m unittest discover -s ml -p "test_*.py" -v
.venv\Scripts\python scripts/reproduce.py
```

*(Trên macOS/Linux thay `.venv\Scripts\python` bằng `.venv/bin/python`).* Không chạy `ml/train.py` đè lên thư mục gốc sau khi tập test đã được khóa; dùng `scripts/reproduce.py` để tái lập trong thư mục sạch cô lập.

Notebook [khám phá dữ liệu phát triển](ml/eda_raisin.ipynb) đọc bản chia đã khóa, kiểm 720 mẫu phát triển và vẽ phân bố theo giống cùng ma trận tương quan. Mở bằng Jupyter hoặc VS Code và chọn Python trong `.venv`.

## 4. API

- `GET /api/health` — trạng thái server, tên ứng dụng (`Tuhib`), `modelReady` và `modelVersion`.
- `GET /api/model` — schema 7 đặc trưng, metric, kết quả CV, ma trận nhầm lẫn, Permutation Importance, khoảng quan sát OOD, mẫu demo có truy vết và thông tin Model Card.
- `POST /api/raisin-classify` (`Content-Type: application/json`, tối đa 1.000 mẫu, tối đa 1 MB):

```json
{
  "rows": [{
    "Area": 41593,
    "MajorAxisLength": 310.6748925,
    "MinorAxisLength": 178.3232873,
    "Eccentricity": 0.818864551,
    "ConvexArea": 44753,
    "Extent": 0.572669696,
    "Perimeter": 870.063
  }]
}
```

*(Ví dụ trên lấy từ mẫu thật UCI `r0239`, dòng Excel 240, tập phát triển — xem `data/demo_samples_provenance.json`).* Mã lỗi JSON: `400` (JSON lỗi), `413` (vượt 1 MB), `415` (sai Content-Type), `422` (sai schema/miền/ràng buộc hình học theo dòng/cột), `503` (mô hình chưa sẵn sàng), `404` (endpoint không tồn tại).

Ví dụ phản hồi HTTP 200 cho `r0239`, rút gọn để minh họa các trường chính:

```json
{
  "modelVersion": "tuhib-raisin-1-fe3677bd45ef",
  "count": 1,
  "predictions": [{
    "rowIndex": 0,
    "label": "Kecimen",
    "probabilities": {
      "Kecimen": 0.8870056497175142,
      "Besni": 0.11299435028248588
    }
  }]
}
```

Phản hồi đầy đủ cho mẫu này còn có một cảnh báo `oodWarnings` ở `Extent` và hai bước `explanation`. Nếu đổi `Eccentricity` thành `1.2`, API trả HTTP 422:

```json
{
  "code": "INVALID_INPUT",
  "message": "Dữ liệu đầu vào chưa hợp lệ.",
  "errors": ["Dòng 1: Eccentricity phải là số ≥ 0 và ≤ 1."]
}
```

API đã bật CORS mặc định (cấu hình qua biến môi trường `CORS_ORIGIN`, mặc định `*`) để có thể gọi độc lập từ client/web khác. Frontend hỗ trợ biến môi trường `VITE_API_BASE_URL` nếu muốn trỏ tới một địa chỉ API riêng.

## 5. Cấu trúc thư mục

```text
Project_18_phan_loai_hat_nho_kho.docx  Đề giao gốc (bản sao nguyên trạng để đối chiếu)
.github/workflows/verify.yml           CI workflow cấu hình sẵn (chưa chạy trên GitHub)
data/                                  Hồ sơ nguồn, manifest checksum, splits.json, provenance mẫu demo & ca kỹ thuật
ml/                                    Pipeline Python tách biệt + ml/README.md hướng dẫn tái lập ML
models/                                Artifact JSON mô hình đã khóa checksum, selection_lock.json, dev_feature_bounds.json, metadata.json
reports/                               Kết quả CV, evaluation.json, parity.json, performance.json, reproduction.json, figures/, screenshots/
backend/                               Node.js + Express API, validation, cảnh báo OOD, kiểm thử node:test
frontend/                              React + TypeScript + Vite (Tuhib — bố cục Sidebar + Split-Pane), CSV mẫu thật UCI
shared/                                Schema 7 đặc trưng dùng chung giữa Python, Backend và Frontend
docs/                                  PROJECT_BRIEF, KE_HOACH_VA_RUBRIC, DATA_CARD, MODEL_CARD, BAO_CAO_TUHIB, CAU_TRA_LOI_KIEN_THUC_BAO_VE, DEMO_SCRIPT & GROUP_FORMS_TEMPLATE
deliverables/                          Báo cáo DOCX/PDF và Slide 12 trang PPTX
scripts/                               reproduce.py, benchmark.mjs, check-parity.mjs, capture_ui.mjs, launch.mjs
```

## 6. Nguồn dữ liệu & khai báo sử dụng AI

- Nguồn dữ liệu: Çinar, İ., Koklu, M., & Tasdemir, S. (2020). *Raisin [Dataset].* UCI Machine Learning Repository (ID 850, CC BY 4.0). DOI: https://doi.org/10.24432/C5660T.
- Công cụ AI đã được sử dụng để hỗ trợ thiết kế cấu trúc mã nguồn, tái lập script thực nghiệm, sinh biểu mẫu tài liệu, báo cáo và slide. Toàn bộ số liệu, checksum, kết quả kiểm thử tự động, đối chiếu Python–Node và ảnh giao diện đều được sinh và kiểm chứng từ lần chạy thực tế trên workspace này.
- Các mục cần hai sinh viên tự bổ sung trước khi nộp chính thức (xem [`docs/GROUP_FORMS_TEMPLATE.md`](docs/GROUP_FORMS_TEMPLATE.md)): lịch sử Git commit của cả hai thành viên, bảng phân công & nhật ký 6 tuần thực tế, log, thông tin máy và chữ ký cho biên bản máy vật lý thứ hai và cập nhật thời lượng diễn tập thuyết trình thật.
