# Kế hoạch 6 tuần, 5 Cổng kiểm tra & Ma trận đối chiếu Rubric — Tuhib (Project 18)

Tài liệu đối chiếu trực tiếp với `Project_18_phan_loai_hat_nho_kho.docx` để theo dõi mức độ hoàn thiện trước khi nộp.

---

## 1. Tiến độ theo kế hoạch 6 tuần của đề giao

| Tuần | Nội dung chính theo đề | Minh chứng tương ứng trong Tuhib | Trạng thái |
|---:|---|---|---|
| 1 | Chốt câu hỏi, thời điểm dự đoán, nguồn/giấy phép, schema & kế hoạch baseline | `docs/PROJECT_BRIEF.md`, `data/README.md`, `shared/features.json`, `ml/protocol.json` | Đã có sản phẩm (chờ ghi nhật ký/commit thật) |
| 2 | Tải/làm sạch, EDA trên train, hoàn thiện split và baseline | `ml/download_data.py`, `ml/data.py`, `data/splits.json`, `reports/data_quality.json`, `eda_*.png`, `ml/eda_raisin.ipynb` | Đã hoàn thành kỹ thuật |
| 3 | Pipeline mô hình chính, CV 5×5, theo dõi thí nghiệm E01–E04 | `ml/train.py`, `reports/cv_results.csv`, `reports/cv_summary.json`, `reports/pruning_path.json` | Đã hoàn thành kỹ thuật |
| 4 | Khóa mô hình, đánh giá test 1 lần, phân tích lỗi & model card | `models/selection_lock.json`, `reports/evaluation.json`, `reports/test_predictions.csv`, `docs/MODEL_CARD.md` | Đã hoàn thành kỹ thuật |
| 5 | Đóng gói API Node.js, parity Python–Node, giao diện web & kiểm thử | `backend/`, `frontend/`, `reports/parity.json`, `reports/performance.json`, `reports/verification.json` | Đã hoàn thành kỹ thuật |
| 6 | Hoàn thiện báo cáo DOCX/PDF, 12 slide, diễn tập & tái lập trên máy sạch khác | `deliverables/`, `reports/reproduction.json` (cùng máy), `docs/GROUP_FORMS_TEMPLATE.md` | GitHub Actions đã tái lập trên Ubuntu và Windows. Chờ biên bản máy vật lý thứ hai, Git history và kết quả diễn tập. |

---

## 2. Năm cổng kiểm tra trước khi nộp

| Cổng | Điều kiện đạt theo đề | Minh chứng & Trạng thái |
|---|---|---|
| **Dữ liệu** | Nguồn truy cập được; giấy phép/trích dẫn rõ; script tái tạo; không dữ liệu nhạy cảm | **Đạt** — tải trực tiếp UCI ID 850, CC BY 4.0, `ml/download_data.py`, `data/source_manifest.json` |
| **Đánh giá** | Split hợp lệ; baseline; validation/test tách; bảng metric và phân tích lỗi | **Đạt** — `data/splits.json` khớp 100% dự án gốc, `selection_lock.json` khóa trước test, E01–E04 đầy đủ |
| **Kỹ thuật** | Một lệnh/hướng dẫn ngắn chạy train/evaluate/app; không đường dẫn tuyệt đối cá nhân | **Đạt** — `README.md`, `ml/README.md`, `npm run verify`, `scripts/reproduce.py` |
| **Web** | Luồng chính và API chạy; input xấu không làm sập; model card/giới hạn hiện rõ | **Đạt** — 4 màn hình Tuhib, 28/28 test tự động, parity 3.192 ca, benchmark API, ảnh thật desktop + mobile |
| **Học thuật** | Mọi bảng/hình có nguồn; không sao chép; ghi rõ công cụ AI và cách kiểm chứng | **Đạt phần báo cáo; còn chờ hồ sơ nhóm** — đã khai báo AI & nguồn dưới mọi bảng/hình; chờ hai bạn điền Phụ lục D |

---

## 3. Ma trận đối chiếu Rubric đánh giá (100 điểm)

| Tiêu chí | Điểm tối đa | Minh chứng trong dự án Tuhib | Mức độ sẵn sàng |
|---|---:|---|---|
| **1. Bài toán & phạm vi** | 8 | `docs/PROJECT_BRIEF.md`, Báo cáo Phần 1, Slide 2 | Đầy đủ |
| **2. Dữ liệu & EDA** | 12 | `data/README.md`, `data/DATA_DICTIONARY.md`, `docs/DATA_CARD.md`, `reports/data_quality.json`, `eda_distributions.png`, `eda_correlation.png`, Báo cáo Phần 2 | Đầy đủ |
| **3. Split, leakage & tái lập** | 15 | `ml/protocol.json`, `data/splits.json`, `models/selection_lock.json`, `scripts/reproduce.py`, `reports/reproduction.json` | Tái lập đạt trên Ubuntu và Windows qua [GitHub Actions](https://github.com/Tudu2506/tuhib-raisin-project18/actions/runs/52128756112). Bổ sung log và chữ ký máy vật lý thứ hai ở Phụ lục D. |
| **4. Mô hình & thí nghiệm** | 18 | 2 baseline (`majority`, `stump`), cây cắt tỉa (`alpha_0.01`), RF 50/100/300, E01–E04 đủ 5 seed, `reports/cv_summary.json`, `reports/pruning_path.json` | Đầy đủ (+ Permutation Importance mô tả) |
| **5. Đánh giá & phân tích lỗi** | 18 | `reports/evaluation.json`, `reports/test_predictions.csv`, `confusion_matrices.png`, `roc_test.png`, `train_test_gap.png`, `error_groups.png`, ví dụ lỗi thật `r0847`, Báo cáo Phần 4 | Đầy đủ |
| **6. Web/API** | 12 | `backend/`, `frontend/` (Tuhib W1), `POST /api/raisin-classify`, cảnh báo OOD, `reports/parity.json`, `reports/performance.json`, `reports/verification.json` | Đầy đủ |
| **7. Mã nguồn & bàn giao** | 7 | `README.md`, `ml/README.md`, `requirements-lock.txt`, `package-lock.json`, `.github/workflows/verify.yml`, `docs/DATA_CARD.md`, `docs/MODEL_CARD.md`, 28 kiểm thử đơn vị và tích hợp | Đạt trên [GitHub Actions](https://github.com/Tudu2506/tuhib-raisin-project18/actions/runs/52128756112) |
| **8. Báo cáo, trình bày & nhóm** | 10 | Báo cáo 21 trang thân bài (DOCX+PDF), 12 slide chia 2 nửa + kịch bản demo; `docs/GROUP_FORMS_TEMPLATE.md` | **Còn thiếu bằng chứng cá nhân:** Git commit của cả hai bạn, nhật ký 6 tuần thật, phân công thực tế & diễn tập đo giờ |
| **Tổng cộng** | **100** | — | Phần kỹ thuật hoàn chỉnh; cần bổ sung hồ sơ nhóm trước ngày nộp |
