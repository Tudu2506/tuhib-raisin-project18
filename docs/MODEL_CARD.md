# Model Card — Tuhib (`tuhib-raisin-1-fe3677bd45ef`)

## 1. Thông tin chung

| Trường | Giá trị |
|---|---|
| Tên hệ thống | **Tuhib** — Project 18 (Học máy cơ bản, Lớp `124241`) |
| Nhóm thực hiện | Đỗ Ngọc Tú (`12424032`) & Trần Đức Hiệp (`12424010`) |
| Giảng viên hướng dẫn | PGS.TS. Nguyễn Văn Hậu — Trường ĐH Công nghệ Kỹ thuật Hưng Yên |
| Phiên bản mô hình | `tuhib-raisin-1-fe3677bd45ef` |
| SHA-256 (`models/serving.json`) | `fe3677bd45ef867defd8c6ba2d667b2d417d09bba39b14ed554d26140733d536` |
| Mô hình phục vụ | Cây quyết định cắt tỉa (`DecisionTreeClassifier`, `ccp_alpha = 0.01`, `criterion = gini`, `final_seed = 42`) |
| Quy mô cây cuối | 7 node (3 node quyết định + 4 lá), độ sâu tối đa 2 |
| Ngưỡng ra nhãn | `P(Besni) ≥ 0.5` → `Besni`; ngược lại `Kecimen` (xác suất chưa hiệu chuẩn) |

## 2. Mục đích & phạm vi sử dụng

- **Dùng cho:** Minh họa học máy có giám sát và **hỗ trợ sàng lọc tham khảo** hai giống nho khô `Kecimen` và `Besni` từ 7 đặc trưng hình học đã trích xuất từ ảnh.
- **Không dùng cho:** Tự động loại bỏ sản phẩm trên dây chuyền đóng gói, phân loại giống nho khác ngoài hai lớp này, hoặc suy diễn quan hệ nhân quả sinh học từ cấu trúc cây hay feature importance.

## 3. Dữ liệu & giao thức đánh giá

- **Nguồn dữ liệu:** UCI Raisin Dataset (ID 850, CC BY 4.0, DOI `10.24432/C5660T`), tệp `Raisin_Dataset.xlsx`, sheet `Raisin_Grains_Dataset`.
- **Chia tập:** Stratified split 80/20, `split_seed = 2026` → 720 mẫu phát triển (360/360) và 180 mẫu test khóa độc lập (90/90).
- **Lựa chọn mô hình:** 5-fold Stratified CV × 5 seed (`11, 23, 42, 67, 101`) chỉ trên 720 mẫu phát triển. Chọn theo `F1-macro` trung bình của 5 trung bình theo seed; hòa điểm xét `mean_leaves` → `n_trees` → `candidate ID`.
- **Chống rò rỉ:** Mọi ứng viên, ngưỡng OOD, ngưỡng tứ phân vị lỗi và lựa chọn mô hình đều khóa checksum trong `models/selection_lock.json` **trước khi** đánh giá một lần duy nhất trên tập test.

## 4. Kết quả đánh giá (nguồn: `reports/evaluation.json`)

| Mô hình | F1-macro CV (dev, mean ± std) | Accuracy test | F1-macro test | ROC-AUC test | Gap F1 (train–test) |
|---|---:|---:|---:|---:|---:|
| Lớp phổ biến (`majority`) | `0.3333 ± 0.0000` | `50.00%` | `0.3333` | `0.5000` | `0.00 đ.%` |
| Decision stump (`stump`) | `0.8626 ± 0.0040` | `82.78%` | `0.8278` | `0.8278` | `4.44 đ.%` |
| **Cây cắt tỉa (`alpha_0.01`)** | **`0.8638 ± 0.0050`** | **`83.89%`** | **`0.8389`** | `0.8741` | **`4.17 đ.%`** |
| Random Forest (`forest_300`) | `0.8636 ± 0.0035` | `83.89%` | `0.8385` | **`0.9136`** | `10.17 đ.%` |

- **Ma trận nhầm lẫn của cây cắt tỉa (test, n = 180):** `[[75, 15], [14, 76]]` (thứ tự `Kecimen / Besni`).
- **Chỉ số theo lớp (test):** `Kecimen` (Precision `0.8427`, Recall `0.8333`, F1 `0.8380`, support `90`); `Besni` (Precision `0.8352`, Recall `0.8444`, F1 `0.8398`, support `90`).

## 5. Phần mở rộng an toàn đã tích hợp

1. **Cảnh báo ngoài miền quan sát (OOD Range Warning):** So từng đặc trưng đầu vào với khoảng `min–max` và hàng rào Tukey IQR tính **chỉ trên 720 mẫu phát triển** (`models/dev_feature_bounds.json`). Trả thêm `oodWarnings` trong JSON, **không** thay đổi nhãn hay xác suất.
2. **Permutation Importance (`n_repeats = 30`, `random_state = 42`, `scoring = f1_macro`):** Tính mô tả bổ trợ trên tập phát triển và tập test sau khóa mô hình (`reports/evaluation.json`, `reports/figures/permutation_importance.png`). Không dùng để chọn mô hình và không kết luận nhân quả.

## 6. Kiểm chứng Python ↔ Node.js (`reports/parity.json`)

- Tổng số ca kiểm chứng: **3.192 ca** (`2.880` dòng thật từ tập phát triển + `312` đầu vào kỹ thuật tạo sát ngưỡng float32).
- Kết quả: **0 lệch nhãn**, **sai số xác suất lớn nhất = `0`** (ngưỡng cho phép `10⁻⁶`).

## 7. Giới hạn & điều kiện dừng

- Chỉ hỗ trợ 2 lớp `Kecimen`/`Besni` từ 7 số đo theo pixel; không nhận ảnh trực tiếp.
- Tập dữ liệu nhỏ (900 mẫu) từ một nguồn duy nhất, thiếu ID quả/lô để kiểm tra phụ thuộc nhóm.
- Xác suất lá chưa được hiệu chuẩn (Platt / Isotonic).
- Cảnh báo OOD chỉ kiểm tra đơn biến; chưa thay thế phát hiện OOD đa biến.
- Chưa kiểm thử trên dữ liệu dây chuyền thực tế hoặc trên một máy vật lý thứ hai.
