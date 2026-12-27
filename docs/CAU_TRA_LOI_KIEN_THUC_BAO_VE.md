# Cẩm nang ôn tập kiến thức & câu hỏi vấn đáp bảo vệ — Tuhib (Project 18)

Dành cho **Đỗ Ngọc Tú (`12424032`)** và **Trần Đức Hiệp (`12424010`)** cùng ôn luyện trước buổi vấn đáp. Cả hai thành viên cần hiểu trọn vẹn cả phần học máy (ML) lẫn phần triển khai web/API.

---

### 1. Bài toán của nhóm là gì và vì sao không nhận ảnh trực tiếp?
Phân loại nhị phân hai giống nho khô `Kecimen` (0) và `Besni` (1) từ **7 đặc trưng hình học đã trích xuất sẵn**: 5 biến kích thước (`Area`, `MajorAxisLength`, `MinorAxisLength`, `ConvexArea`, `Perimeter`) và 2 biến hình dạng (`Eccentricity`, `Extent`). Bộ UCI Raisin chỉ công bố bảng số đo sau xử lý ảnh, không công bố ảnh gốc nên phạm vi dự án bắt đầu từ 7 con số đó.

### 2. Vì sao cần nhiều seed với 900 mẫu? *(Câu hỏi gợi ý trong đề)*
Tập dữ liệu nhỏ (900 mẫu; tập phát triển 720 mẫu → mỗi fold validation chỉ 144 mẫu). Nếu chỉ chia một lần, thứ tự xáo trộn may mắn có thể làm điểm dao động vài phần trăm. Dùng **5-fold × 5 seed (`11, 23, 42, 67, 101`)** tạo 25 lượt train–validation mỗi ứng viên và báo **`mean ± std`**, giúp chứng minh lựa chọn không dựa vào một lần chia thuận lợi.

### 3. Stratified split là gì và vì sao chia 720 / 180?
Chia phân tầng (`stratify=Class`) giữ đúng tỷ lệ 50/50 giữa `Kecimen` và `Besni` ở cả tập phát triển (**720 mẫu = 360/360**), tập test (**180 mẫu = 90/90**, `split_seed = 2026`) và mọi fold CV (**576 train / 144 validation**). Tập test được khóa bằng checksum và chỉ mở duy nhất 1 lần sau khi chốt mô hình.

### 4. Vì sao không dùng tập test để chọn `ccp_alpha` hay đổi sang Random Forest?
Nếu dùng test để chọn tham số hoặc đổi mô hình sau khi xem ROC-AUC test (`0,9136` của RF so với `0,8741` của cây), thông tin từ test sẽ bị rò rỉ vào quyết định thiết kế → điểm test không còn là ước lượng độc lập cho khả năng tổng quát nữa. Do đó nhóm giữ nguyên `alpha_0.01` vì nó đứng đầu tiêu chí `F1-macro CV` (`0,863752` vs `0,863621`) đã khóa trước khi mở test.

### 5. Chỉ số Gini hoạt động như thế nào trong cây CART?
Tại nút `t`, `G(t) = 1 − Σ p_tk²` (nhị phân: `2p(1 − p)`). Nút thuần có Gini = 0; nút 50/50 có Gini = 0,5. CART chọn điều kiện `x_j ≤ t` tối đa hóa độ giảm Gini có trọng số: `Δ_t = G(t) − [(n_L/n_t)G(L) + (n_R/n_t)G(R)]`.

### 6. Cost-complexity pruning (`ccp_alpha`) giúp giảm quá khớp ra sao?
Hàm mục tiêu cắt tỉa là `R_α(T) = R(T) + α |L(T)|`, trong đó `R(T)` là tổng impurity có trọng số của các lá và `|L(T)|` là số lá. Khi `α` tăng từ `0` lên `0,01`:
- Cây tự do (`alpha = 0`): `68,4` lá, F1 train = `1,0000`, F1 val = `0,8023 ± 0,0117` (học vẹt).
- Cây cắt tỉa (`alpha = 0,01`): `3,92` lá TB trên CV (cây cuối: **4 lá**, độ sâu 2), F1 train = `0,8806`, F1 val = **`0,8638 ± 0,0050`**.
Nếu tăng `α` quá lớn (`0,03` hoặc `0,1`), cây bị đơn giản hóa quá mức (2 lá, ngang stump).

### 7. Chênh lệch train–test cho biết gì? *(Câu hỏi gợi ý trong đề)*
Khoảng cách `metric(train) − metric(test)` lớn là tín hiệu cho thấy mô hình khớp quá sát tập train (overfitting) hoặc phân bố dữ liệu khác nhau. Trên lần chạy cuối:
- Cây cắt tỉa (`alpha_0.01`): train `0,8805` − test `0,8389` = **`4,17` đ.%**.
- Random Forest 300 cây: train `0,9402` − test `0,8385` = **`10,17` đ.%**.
Cây cắt tỉa tổng quát ổn định hơn đáng kể.

### 8. Tăng số cây Random Forest có luôn giải quyết overfit không? *(Câu hỏi gợi ý trong đề)*
**Không.** Tăng số cây `B` chủ yếu giảm phần phương sai do lấy mẫu ngẫu nhiên `(1 − ρ)/B` trong công thức `Var = σ²[ρ + (1 − ρ)/B]`, nhưng không loại bỏ được tương quan `ρ` giữa các cây hay độ lệch (bias) của từng cây. Thực tế thí nghiệm E03 cho thấy từ 50 → 100 → 300 cây, F1 CV lần lượt là `0,8625 → 0,8622 → 0,8636` (không tăng đơn điệu), std giảm nhẹ (`0,0057 → 0,0035`), AUC tăng nhẹ (`0,9278 → 0,9300`), còn thời gian fit tăng gấp ~6,3× (`53,8 ms → 339,7 ms`).

### 9. Cây cắt tỉa cuối cùng gồm những quy tắc nào?
Cây sâu tối đa 2, có 3 nút quyết định và 4 lá:
1. `Perimeter ≤ 1122,496` và `Eccentricity ≤ 0,871` → **Kecimen** (`P(Besni) ≈ 0,113`)
2. `Perimeter ≤ 1122,496` và `Eccentricity > 0,871` → **Besni** (`P(Besni) ≈ 0,800`)
3. `Perimeter > 1122,496` và `MajorAxisLength ≤ 449,483` → **Besni** (`P(Besni) ≈ 0,613`)
4. `Perimeter > 1122,496` và `MajorAxisLength > 449,483` → **Besni** (`P(Besni) ≈ 0,970`)

### 10. Vì sao không chuẩn hóa (StandardScaler / MinMaxScaler) cho 7 đặc trưng?
Cây quyết định chọn ngưỡng cắt theo thứ tự giá trị từng cột độc lập, không dùng khoảng cách Euclid. Dữ liệu UCI Raisin cũng không có giá trị thiếu. Giữ nguyên số đo gốc giúp pipeline đơn giản hơn và ngưỡng cây dễ đọc theo đơn vị pixel gốc.

### 11. Ma trận nhầm lẫn `[[75, 15], [14, 76]]` nói lên điều gì?
Hàng = nhãn thật, cột = nhãn dự đoán (thứ tự `Kecimen / Besni`):
- Đúng `75/90` Kecimen (`F1 = 0,8380`), nhầm `15` mẫu sang Besni.
- Đúng `76/90` Besni (`F1 = 0,8398`), nhầm `14` mẫu sang Kecimen.
- Tổng đúng `151/180 = 83,89%`, tổng sai `29/180 = 16,11%`. Hai lớp khá cân bằng, không thiên lệch mạnh về một giống.

### 12. Lỗi sai tập trung ở đâu? Có thể kết luận nguyên nhân nhân quả không?
Theo tứ phân vị tính từ tập phát triển, lỗi tập trung cao ở vùng trung gian (`Area` Q2–Q3: `23,26%–25,53%`; `Eccentricity` Q2: `28,57%`), còn vùng cực trị rất thấp (`Area` Q4: `4,65%`; `Eccentricity` Q4: `4,35%`). Ví dụ mẫu sai thật `r0847` (dòng Excel 848, thật `Besni`, dự đoán `Kecimen`). Đây chỉ là **quan sát mô tả tương quan**, không chứng minh quan hệ nhân quả.

### 13. Vì sao trên cây cắt tỉa, `MajorAxisLength` có Permutation Importance bằng 0?
Vì ở nhánh phải (`Perimeter > 1122,496`), cả hai lá con của `MajorAxisLength ≤ 449,483` đều có `P(Besni) ≥ 0,5` (`0,613` và `0,970`), nên đều trả nhãn dự đoán **`Besni`**. Khi xáo trộn `MajorAxisLength`, xác suất có đổi nhưng nhãn dự đoán không đổi → độ giảm `F1-macro` bằng `0,0000`!

### 14. Xác suất `88,70%` có nghĩa chắc chắn đúng 88,7% cho riêng hạt nho đó không?
**Không.** Con số này chỉ là **tỷ lệ lớp tại lá cây** trên tập huấn luyện (`720` mẫu dev) và **chưa được hiệu chuẩn** (Platt scaling / Isotonic regression). Không được xem nó là cam kết chắc chắn cho từng mẫu đơn lẻ.

### 15. Vì sao Backend Node.js cần `Math.fround()`?
Trong scikit-learn, `DecisionTreeClassifier` ép đầu vào về kiểu **`float32`** trước khi so sánh với ngưỡng cây lưu ở `float64`. Nếu Node.js giữ nguyên `float64` (`number`), các mẫu nằm sát ranh giới có thể rẽ khác nhánh. Dùng `Math.fround()` giúp toàn bộ **3.192 ca parity** (`2.880` dòng thật dev + `312` ca kỹ thuật sát ngưỡng) đạt **0 lệch nhãn** và **sai số xác suất `0`**.

### 16. Cảnh báo ngoài miền (OOD) hoạt động thế nào và có giới hạn gì?
Backend so từng giá trị đầu vào với `min–max` và hàng rào Tukey `[Q1 − 1,5×IQR, Q3 + 1,5×IQR]` tính **riêng trên 720 mẫu phát triển** (`models/dev_feature_bounds.json`). Nó chỉ gắn cờ `oodWarnings` tham khảo và **không sửa nhãn/xác suất**. Giới hạn: đây mới là kiểm tra **đơn biến** từng cột, chưa phát hiện bất thường tổ hợp đa biến.

### 17. Tại sao không cần cơ sở dữ liệu (SQLite/PostgreSQL) cho ứng dụng?
Ứng dụng không có tài khoản người dùng, không lưu lịch sử vận hành hay quản lý kho. Toàn bộ mô hình đã khóa lưu ở JSON (~1 KB cho cây cắt tỉa) và nạp một lần vào RAM khi backend khởi động, giúp kiến trúc tối giản, dễ tái lập và đạt độ trễ phản hồi rất thấp (xem `reports/performance.json`).

### 18. Điểm khác biệt giữa `sample_uci_dev.csv` và các ca kiểm thử kỹ thuật?
- `frontend/public/sample_uci_dev.csv`: **10 dòng thật UCI** từ tập phát triển (chỉ gồm 7 cột đặc trưng, không có `Class`/`row_id`), truy vết tại `data/demo_samples_provenance.json`.
- `data/technical_test_cases.json` & `data/technical_invalid_sample.csv`: các bản sao cố ý sửa trường (từ mẫu `r0239`) để kiểm thử lỗi HTTP `422` và cảnh báo OOD `200`, tuyệt đối không đưa vào huấn luyện hay đánh giá.

### 19. Vì sao `alpha_0.01` được chọn dù trên E01 `depth_2` có F1 CV là `0,8662`?
Theo giao thức `ml/protocol.json` đã khóa trước thực nghiệm, vai trò `tree` được chọn trong **họ cây cắt tỉa `ccp_alpha > 0`** (E02), chứ không chọn từ `depth_grid` (E01, chỉ nhằm quan sát hành vi quá khớp theo độ sâu). Trong `alpha_grid` dương, `alpha_0.01` đạt F1-macro CV cao nhất (`0,8638 ± 0,0050`). Việc giữ đúng chính sách đã khóa quan trọng hơn chạy theo một con số cao hơn nhỏ ở lưới khác.

### 20. Hạn chế lớn nhất khi đưa Tuhib vào dây chuyền thực tế?
Dữ liệu chỉ gồm 900 mẫu từ 1 nguồn duy nhất, không có ID quả/lô, đo theo pixel chưa hiệu chuẩn vật lý, xác suất chưa hiệu chuẩn và cảnh báo OOD mới ở mức đơn biến. Vì vậy Tuhib **chỉ hỗ trợ sàng lọc tham khảo** cho người vận hành.
