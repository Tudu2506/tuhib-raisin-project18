# BÁO CÁO BÀI TẬP LỚN HỌC MÁY CƠ BẢN — TUHIB (PROJECT 18)

**Đề tài:** Phân loại giống nho khô từ ảnh đã trích đặc trưng  
**Đơn vị:** Trường Đại học Công nghệ Kỹ thuật Hưng Yên · Khoa Công nghệ thông tin  
**Lớp:** `124241` · **Giảng viên hướng dẫn:** PGS.TS. Nguyễn Văn Hậu  
**Nhóm thực hiện:** Đỗ Ngọc Tú (`12424032`) & Trần Đức Hiệp (`12424010`)  
**Mô hình phục vụ:** `tuhib-raisin-1-fe3677bd45ef` (`alpha_0.01`, `final_seed = 42`)

> Đây là bản Markdown đồng bộ số liệu với báo cáo chính thức tại `deliverables/TranDucHiep-DoNgocTu-BaoCao.docx` và `.pdf` để đọc/duyệt nhanh trên GitHub.

---

## Tóm tắt

Đề tài xây dựng hệ thống **Tuhib** phân loại hai giống nho khô `Kecimen` và `Besni` từ 7 đặc trưng hình học của bộ dữ liệu **UCI Raisin (ID 850, 900 mẫu cân bằng 450/450, CC BY 4.0, DOI `10.24432/C5660T`)**. Dữ liệu được chia phân tầng `80/20` (`split_seed = 2026`): 720 mẫu phát triển dùng cho EDA, Stratified 5-fold CV × 5 seed (`11, 23, 42, 67, 101`) và ngưỡng OOD; 180 mẫu test khóa độc lập và chỉ đánh giá một lần sau khi khóa checksum trong `models/selection_lock.json`.

Trong 23 ứng viên (575 lượt fit), cây quyết định cắt tỉa `ccp_alpha = 0.01` (7 node, 4 lá) đạt `F1-macro CV = 0.8638 ± 0.0050` và được khóa làm mô hình phục vụ. Trên tập test độc lập 180 mẫu: **Accuracy `83.89%`, F1-macro `0.8389`, ROC-AUC `0.8741`**, ma trận `[[75, 15], [14, 76]]`, gap F1 train–test **`4.17 đ.%`**. Random Forest 300 cây đạt cùng Accuracy `83.89%` và ROC-AUC cao hơn (`0.9136`), nhưng F1-macro thấp hơn nhẹ (`0.8385`) và gap F1 lớn hơn (`10.17 đ.%`).

## 1. Dữ liệu & Kiểm soát rò rỉ

- Nguồn: `https://archive.ics.uci.edu/static/public/850/raisin.zip` (tải trực tiếp, `data/source_manifest.json`).
- SHA-256 ZIP (dự án tính, không phải checksum UCI công bố): `5d516c040923fd154ecf85e31b6e1b5a096724fa0e68d588c33fb5a2f0c3e5db`.
- Workbook xử lý: `Raisin_Dataset.xlsx`, sheet `Raisin_Grains_Dataset` (900 mẫu, 0 thiếu, 0 trùng vector đặc trưng, 0 xung đột nhãn, 0 lỗi hình học; không loại hoặc sửa dòng).
- Mẫu demo form (`r0239`, `r0882`, `r0109`) và `frontend/public/sample_uci_dev.csv` (10 dòng, chỉ 7 cột đặc trưng) đều trích từ **tập phát triển** (`data/demo_samples_provenance.json`). Ca kiểm thử lỗi kỹ thuật/OOD tách riêng trong `data/technical_test_cases.json`.

## 2. Kết quả chính (CV & Test độc lập)

| Mô hình | F1-macro CV (dev, 5×5) | Accuracy test | F1-macro test | ROC-AUC test | Gap F1 (train–test) |
|---|---:|---:|---:|---:|---:|
| Lớp phổ biến (`majority`) | `0.3333 ± 0.0000` | `50.00%` | `0.3333` | `0.5000` | `0.00 đ.%` |
| Decision stump (`stump`) | `0.8626 ± 0.0040` | `82.78%` | `0.8278` | `0.8278` | `4.44 đ.%` |
| **Cây cắt tỉa (`alpha_0.01`)** | **`0.8638 ± 0.0050`** | **`83.89%`** | **`0.8389`** | `0.8741` | **`4.17 đ.%`** |
| Random Forest (`forest_300`) | `0.8636 ± 0.0035` | `83.89%` | `0.8385` | **`0.9136`** | `10.17 đ.%` |

*Nguồn: `reports/evaluation.json` (`test_used_for_selection = false`).*

- **E01–E02:** Cây tự do (68,4 lá) ghi nhớ train (`F1 = 1.0000`) nhưng validation giảm còn `0.8023 ± 0.0117`. Cắt tỉa `ccp_alpha = 0.01` rút xuống 3,92 lá TB (cây cuối 4 lá) và nâng F1 validation lên `0.8638 ± 0.0050`.
- **E03:** Random Forest 50 / 100 / 300 cây đạt F1 CV `0.8625 / 0.8622 / 0.8636`, AUC CV `0.9278 / 0.9296 / 0.9300`, thời gian fit TB trên máy hiện tại `53.8 / 113.0 / 339.7 ms`.
- **E04:** Ổn định qua 5 seed (`11, 23, 42, 67, 101`).
- **Phân tích lỗi:** 29/180 mẫu sai tập trung ở vùng trung gian (`Area` Q2–Q3: `23.26%–25.53%`, `Eccentricity` Q2: `28.57%`) so với vùng cực trị (~`4.5%`). Ví dụ mẫu sai thật: `r0847` (dòng Excel 848, thật `Besni`, dự đoán `Kecimen`).
- **Mở rộng Permutation Importance (mô tả, `n_repeats = 30`):** `Perimeter` giảm F1 mạnh nhất trên cả cây cắt tỉa (`−0.3255`) và Random Forest (`−0.1618`).

## 3. Web/API, Parity, Hiệu năng & Tái lập

- **Kiến trúc:** Python ML offline → JSON khóa SHA-256 → Node.js/Express (`POST /api/raisin-classify`) → React + TypeScript (**Tuhib** W1, bố cục Sidebar + Split-Pane 2 cột song song + cảnh báo OOD đơn biến).
- **Parity Python ↔ Node.js (`reports/parity.json`):** `3.192` ca (`2.880` dòng thật dev + `312` ca kỹ thuật sát ngưỡng `float32`), `0` lệch nhãn, sai số xác suất tối đa `0`.
- **Hiệu năng API (`reports/performance.json`, CPU `Intel Core i7-14650HX`, Node `v26.13.1`, lặp mẫu thật `r0239`):**
  - `batch_size = 1`: median `0.513 ms`, **p95 `0.952 ms`** (min `0.413 ms`, max `0.956 ms`).
  - `batch_size = 1000`: median `4.502 ms`, **p95 `6.362 ms`** (min `3.845 ms`, max `7.363 ms`).
- **Kiểm thử tự động:** `10/10` Python unittest · `8/8` frontend · `10/10` backend, tổng `28/28` · `tsc --noEmit` + `vite build` · chụp ảnh thật desktop (`1440×920`) & mobile (`375×812`) không tràn ngang.
- **Tái lập cô lập & máy thứ hai:** Đạt `7/7` phép kiểm trong thư mục sạch cô lập trên cùng máy (`reports/reproduction.json`). Lần chạy tự động trên Ubuntu và Windows cũng đạt cả hai job tại commit `1cd99e5`. Biên bản máy vật lý thứ hai còn chờ thông tin, log và chữ ký của nhóm. [Kết quả GitHub Actions](https://github.com/Tudu2506/tuhib-raisin-project18/actions/runs/52128756112)

## 4. Giới hạn & Khai báo sử dụng AI

- Chỉ hỗ trợ sàng lọc tham khảo (không tự động loại sản phẩm); không nhận ảnh thô; 900 mẫu 1 nguồn thiếu ID lô; xác suất chưa hiệu chuẩn; OOD mới kiểm tra đơn biến.
- AI đã hỗ trợ thiết kế mã nguồn, chạy script tái lập/parity/benchmark và sinh bản thảo báo cáo/slide; mọi số liệu đều kiểm chứng từ tệp JSON/CSV thật. Các bằng chứng cá nhân (nhật ký 6 tuần, phân công thật, Git commits, thông số chi tiết và chữ ký máy vật lý thứ hai) để trống có đánh dấu tại [`docs/GROUP_FORMS_TEMPLATE.md`](GROUP_FORMS_TEMPLATE.md).
