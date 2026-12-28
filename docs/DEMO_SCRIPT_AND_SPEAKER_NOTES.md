# Kịch bản Thuyết trình Chi tiết Từng Slide & Demo Trực tiếp — Tuhib (Project 18)

> **Trạng thái:** *Kịch bản dự kiến — hai bạn nhớ đọc nhẩm, diễn tập bấm giờ thật và ghi lại thời lượng vào bảng ở trang cuối trước khi lên bảo vệ.*
>
> **Cách chia vai:** Chia gọn thành **2 nửa liên tục**, **chỉ 01 lần chuyển lời duy nhất** từ **Trần Đức Hiệp → Đỗ Ngọc Tú** (cuối Slide 7 → đầu Slide 8). Cả bài chia rõ **6 phần** tách bạch **Cây quyết định cắt tỉa** và **Random Forest**, khớp 100% với bản slide **12 trang** mới. Lời nói bên dưới viết theo **văn nói tự nhiên**, câu ngắn, dễ đọc thẳng khi thuyết trình.

---

## 0. Tổng quan thời lượng & Phân phần (`14 phút 00 giây` — khung đề `12–15 phút`)

| Nửa / Phần | Người nói | Slides | Nội dung chính | Thời lượng dự kiến |
|---|---|---|---|---|
| **Nửa 1 · Phần 1** *(Bài toán & Dữ liệu)* | **Trần Đức Hiệp** (`12424010`) | Slide 1 | Bìa, giới thiệu nhóm & 3 chỉ số nổi bật | `0:20` |
| | Trần Đức Hiệp | Slide 2 | Bài toán, thách thức & lý do chọn mô hình | `0:45` |
| | Trần Đức Hiệp | Slide 3 | Bộ dữ liệu UCI #850 & chia 80/20 chống rò rỉ | `0:45` |
| **Nửa 1 · Phần 2** *(Cây cắt tỉa)* | Trần Đức Hiệp | Slide 4 | **3 công thức lõi & tính Gini tại nút gốc (720 quả)** | `0:50` |
| | Trần Đức Hiệp | Slide 5 | **Cấu trúc cây cắt tỉa (4 lá) & 3 quả nho thật UCI** | `0:55` |
| | Trần Đức Hiệp | Slide 6 | **E01 độ sâu & E02 cắt tỉa `ccp_alpha`** | `0:55` |
| **Nửa 1 · Phần 3** *(Random Forest)* | Trần Đức Hiệp | Slide 7 | **Random Forest (E03–E04)** & khóa `alpha_0.01` | `1:00` |
| **Chuyển lời** | **Hiệp → Tú** | **Cuối Slide 7** | **01 lần chuyển lời duy nhất** | *(trong Slide 7)* |
| **Nửa 2 · Phần 4** *(Test & Lỗi)* | **Đỗ Ngọc Tú** (`12424032`) | Slide 8 | Test độc lập (180 quả), CM, ROC & bất đồng `5–5` | `1:00` |
| | Đỗ Ngọc Tú | Slide 9 | Phân tích lỗi theo nhóm & `Permutation Importance` | `0:45` |
| **Nửa 2 · Phần 5** *(Web & Demo)* | Đỗ Ngọc Tú | Slide 10 | Kiến trúc offline–web, Parity `3.192` ca & `28/28` test | `0:50` |
| | Đỗ Ngọc Tú | Slide 11 | **Giao diện Tuhib & Demo trực tiếp** (5 bước) | `5:15` *(5–6 phút)* |
| **Nửa 2 · Phần 6** *(Tái lập & Kết)* | Đỗ Ngọc Tú | Slide 12 | Tái lập (`7/7` trên Ubuntu và Windows), giới hạn & kết | `0:40` |
| **Tổng cộng** | **2 sinh viên** | **12 slide** | **Nửa 1 (Hiệp): `5:30` · Nửa 2 (Tú + demo): `8:30`** | **`14:00`** |

### Chuẩn bị trước 5 phút khi lên bảng
1. Nhấp đúp `start.bat` (mặc định `http://127.0.0.1:4000`, xem URL in trong cửa sổ lệnh nếu cổng bận) — hoặc chạy `npm run build && npm start` (ở `http://127.0.0.1:4000`).
2. Mở trình duyệt xem góc trái dưới đã hiện **`API kết nối · Mô hình sẵn sàng`** và phiên bản **`tuhib-raisin-1-fe3677bd45ef`** chưa.
3. Mở sẵn thư mục có tệp **`frontend/public/sample_uci_dev.csv`** để lát nữa chọn nhanh khi demo.
4. Bấm `F5` trình chiếu `deliverables/Tuhib_Slide_BaoVe_12Slide.pptx`, thử `Alt + Tab` qua lại giữa slide và trình duyệt.
5. Nếu máy chiếu hơi nhỏ, chỉnh zoom trình duyệt tầm `90%–100%` để nhìn gọn cả 2 cột màn hình *Phân loại*.

---

## NỬA 1 — TRẦN ĐỨC HIỆP (`12424010`) · Slides 1–7 (`5 phút 30 giây`)

#### PHẦN 1 — BÀI TOÁN, DỮ LIỆU UCI & CHỐNG RÒ RỈ (Slides 1–3)

### Slide 1 — Trang bìa (`0:20` · Trần Đức Hiệp)
- **Mục tiêu:** Chào thầy, giới thiệu nhóm và lướt nhanh 3 con số nổi bật bên phải.
- **Chỉ dẫn sân khấu / con trỏ:** Đứng gọn bên trái, chỉ nhẹ sang 3 thẻ số bên phải (`900`, `83.89%`, `4 lá`).
- **Lời thuyết trình nguyên văn:**
  > “Em chào thầy ạ! Nhóm em gồm em là **Trần Đức Hiệp**, mã sinh viên `12424010`, và bạn **Đỗ Ngọc Tú**, mã sinh viên `12424032`, lớp `124241`. Hôm nay nhóm trình bày Project 18 — hệ thống **Tuhib** phân loại hai giống nho khô **Kecimen** và **Besni** từ 7 đặc trưng hình học.
  > Nhìn nhanh 3 con số bên phải: **900** quả nho khô UCI, độ chính xác test **83,89%**, và cây cắt tỉa tối ưu chỉ có **4 lá**. Em sẽ nói **Slides 1–7** từ dữ liệu, cây cắt tỉa đến Random Forest; sau đó bạn Tú nói **Slides 8–12** gồm kết quả test, web/API, demo trực tiếp và kết luận.”

### Slide 2 — Bài toán, thách thức & lý do chọn mô hình (`0:45` · Trần Đức Hiệp)
- **Mục tiêu:** Nói rõ bài toán, 3 khó khăn thực tế và lý do chọn họ mô hình cây thay vì hộp đen.
- **Chỉ dẫn sân khấu / con trỏ:** Lướt 3 hàng ngang `01 → 02 → 03` bên trái, dừng nhẹ ở cột tím mận bên phải chứa câu hỏi nghiên cứu (`RQ1–RQ4`).
- **Lời thuyết trình nguyên văn:**
  > “Vào **Phần 1**, nhìn 3 hàng ngang bên trái màn hình ạ. Thứ nhất là bài toán: phân loại hai giống `Kecimen` và `Besni` từ **7 số đo hình học** trích sẵn từ ảnh — **không nhận ảnh thô trực tiếp** — để hỗ trợ xưởng đóng gói sàng lọc nhanh hơn.
  > Thứ hai là thách thức: mấy quả cỡ vừa hình dạng chồng lên nhau nên rất dễ nhầm; các số đo kích thước lại tương quan mạnh nên cây sâu dễ học vẹt; còn mô hình hộp đen như SVM hay CNN thì khó giải thích ngưỡng cắt pixel.
  > Thứ ba là giải pháp: nhóm dùng **cây cắt tỉa 4 lá** để đọc luật rõ ràng, đối chứng với **Rừng ngẫu nhiên**, rồi đóng gói thành web **Tuhib** chạy tách rời offline và serving. Câu hỏi nghiên cứu nằm ở cột tím mận bên phải: cây cắt tỉa đã đủ tốt chưa, rừng ngẫu nhiên thêm được bao nhiêu, và web Node.js có khớp y hệt Python không.”

### Slide 3 — Bộ dữ liệu UCI #850 & chia tập chống rò rỉ (`0:45` · Trần Đức Hiệp)
- **Mục tiêu:** Chứng minh dữ liệu sạch, nguồn rõ ràng và giải thích thanh chia 80/20 chống leakage.
- **Chỉ dẫn sân khấu / con trỏ:** Điểm cột 4 KPI dọc bên trái (`900`, `7`, `0`, `50/50%`), lướt thanh chia `DEV 80% | TEST 20%` ở phía trên bên phải, rồi dừng nhẹ ở 2 thẻ thông số phía dưới.
- **Lời thuyết trình nguyên văn:**
  > “Dữ liệu **UCI Raisin ID 850** nhóm tải thẳng từ UCI, giấy phép **CC BY 4.0**, DOI `10.24432/C5660T`, có ghim mã **SHA-256 do nhóm tự tính** để kiểm tra toàn vẹn. Bộ này rất sạch: đủ **900 quả**, **7 thông số**, **0 lỗi thiếu hay trùng**, cân bằng **50–50** giữa hai giống nên nhóm giữ nguyên toàn bộ.
  > Để chống rò rỉ dữ liệu, nhóm chia ngay **80/20** theo tỷ lệ lớp với seed `2026`. Phần xanh Navy bên trái thanh chia là **720 quả phát triển** dùng để khám phá dữ liệu, chạy **5-fold × 5 seed (`575` lần fit)**, chọn `α` và tính ngưỡng cảnh báo OOD. Phần tím mận bên phải là **180 quả test** khóa riêng lại, chỉ mở đúng **1 lần duy nhất** sau khi khóa checksum `selection_lock.json`.”

#### PHẦN 2 — CÂY QUYẾT ĐỊNH & CẮT TỈA (Slides 4–6)

### Slide 4 — Ba công thức lõi & tính thử tại nút gốc (`0:50` · Trần Đức Hiệp)
- **Mục tiêu:** Giảng dễ hiểu 3 công thức của cây CART và áp dụng số thật ngay tại nút gốc 720 quả.
- **Chỉ dẫn sân khấu / con trỏ:** Lướt hàng trên (`A: 01 Gini → 02 ΔG → 03 ccp_alpha`), rồi hạ xuống dải dưới (`B: 1. Tỷ lệ lớp → 2. Gini gốc = 0,5000`), chốt ở ô tím mận kết quả bên phải.
- **Lời thuyết trình nguyên văn:**
  > “Chuyển sang **Phần 2: Cây quyết định và cắt tỉa**. Hàng trên là 3 công thức lõi của thuật toán CART.
  > Công thức **1** là **Gini**, đo mức độ lẫn lộn hai giống trong một nút — nút càng thuần thì Gini càng gần 0. Công thức **2** là **độ giảm tạp `ΔG`**, máy sẽ chọn phép chia nào làm `ΔG` lớn nhất. Công thức **3** là **cắt tỉa `ccp_alpha`**: lấy sai số cộng thêm mức phạt `α` nhân số lá, để tránh cây mọc quá rườm rà.
  > Nhìn xuống dải dưới áp vào đúng nút gốc có **720 quả tập phát triển**: 360 Kecimen, 360 Besni nên `p0 = p1 = 0,5`, thay vào ra ngay **`G_root = 0,5000`** — mức lẫn tối đa. Ô tím mận bên phải chốt phép chia tốt nhất ở gốc là **`Perimeter ≤ 1122,50 px`**, và sau khi cắt tỉa tại `α = 0,01`, cây gọn từ `68,4` lá xuống chỉ còn **4 lá**.”

### Slide 5 — Cấu trúc Cây cắt tỉa (4 lá) & 3 quả nho thật UCI (`0:55` · Trần Đức Hiệp)
- **Mục tiêu:** Đọc trực tiếp hình cây 4 lá, chỉ ra vì sao nó dễ hiểu và minh họa 3 mẫu thật tập phát triển.
- **Chỉ dẫn sân khấu / con trỏ:** Chỉ hình cây cắt tỉa lớn bên phải, đọc luật ở khung vàng kem bên trái, rồi lướt nhanh bảng 3 dòng `r0239 / r0882 / r0109` ngay bên dưới luật.
- **Lời thuyết trình nguyên văn:**
  > “Đây là hình thật của **cây cắt tỉa 4 lá** ở bên phải sau khi huấn luyện trên 720 quả phát triển. Nhìn khung vàng kem bên trái, luật cực kỳ dễ đọc bằng mắt thường.
  > Nếu chu vi `Perimeter ≤ 1122,50 px`: xét tiếp độ lệch tâm `Eccentricity` — nhỏ hơn hoặc bằng `0,871` thì ra **`Kecimen` (88,7%)**, lớn hơn thì ra **`Besni` (80,0%)**. Còn nếu `Perimeter > 1122,50 px`: xét tiếp trục lớn `MajorAxisLength` — cả hai nhánh đều ra **`Besni`** với mức `61,3%` và `97,0%`. Chính chi tiết này giải thích vì sao lát nữa cột `MajorAxisLength` có độ quan trọng xáo trộn bằng 0.
  > Ở bảng dưới là **3 quả nho thật** từ tập phát triển mà lát nữa bạn Tú sẽ dùng demo: `r0239` (dòng Excel 240) ra `Kecimen`, `r0882` (dòng 883) ra `Besni`, còn `r0109` (dòng 110) chu vi `1115,8` nằm sát ngưỡng gốc nên dễ bị đổi lớp nếu đo lệch một chút.”

### Slide 6 — E01 độ sâu & E02 cắt tỉa `ccp_alpha` (`0:55` · Trần Đức Hiệp)
- **Mục tiêu:** Chỉ rõ hiện tượng học vẹt khi cây sâu (`E01`) và hiệu quả rõ rệt khi cắt tỉa (`E02`).
- **Chỉ dẫn sân khấu / con trỏ:** Chỉ bảng so sánh ở trên bên trái (dòng hồng đậm `α = 0.01 ★`) và thẻ tím mận kết luận `Thu gọn ~94% số lá` ở dưới bên trái; sau đó đối chiếu cột biểu đồ bên phải gồm `E01` ở trên và `E02` ở dưới (vạch `alpha = 0.01`).
- **Lời thuyết trình nguyên văn:**
  > “Sang thí nghiệm kiểm chứng cho cây quyết định. Nhìn đồ thị **E01** ở góc trên bên phải, khi cho cây mọc sâu không giới hạn, đường cam trên tập train leo thẳng lên **`1,0000`** với **`68,4` lá** — tức học vẹt tập train. Nhưng đường xanh validation lại tụt xuống **`0,8023`**, lệch nhau gần **`19,8` điểm phần trăm**.
  > Hạ xuống **E02** ngay bên dưới, áp dụng cắt tỉa ở vạch nét đứt **`ccp_alpha = 0,01`**, số lá giảm khoảng **94%** từ `68,4` xuống chỉ còn **4 lá** cuối. Lúc này, nhìn sang bảng và thẻ tím mận bên trái, F1 validation bật ngược lên **`0,8638 ± 0,0050`**, khoảng chênh train–validation chỉ còn khoảng **`1,68` điểm phần trăm** và độ lệch chuẩn giảm hơn một nửa. Tóm lại, cắt tỉa giúp cây tổng quát tốt hơn hẳn và gọn hơn nhiều.”

#### PHẦN 3 — RỪNG NGẪU NHIÊN (RANDOM FOREST · E03–E04)

### Slide 7 — Cây cắt tỉa hay Rừng ngẫu nhiên? Độ hội tụ & ổn định (`1:00` · Trần Đức Hiệp + **CHUYỂN LỜI**)
- **Mục tiêu:** Phân biệt rõ **Random Forest** với **cây cắt tỉa**, chứng minh thêm cây không tăng F1 mãi và chốt lý do khóa `alpha_0.01` trước khi mở test.
- **Chỉ dẫn sân khấu / con trỏ:** Chỉ 2 biểu đồ xếp dọc bên trái (`E03` ở trên, `E04` ở dưới), rồi so khối **`VS`** bên phải gồm **Cây cắt tỉa** (tím nhạt ở trên) và **Random Forest** (vàng kem ở dưới).
- **Lời thuyết trình nguyên văn:**
  > “Chuyển sang **Phần 3: Rừng ngẫu nhiên — Random Forest**. Khác với 1 cây cắt tỉa ở Slides 4–6, ở đây nhóm ghép **50, 100 rồi 300 cây** học trên mẫu bootstrap, mỗi nút chỉ xét ngẫu nhiên `√7` đặc trưng, xong lấy trung bình xác suất.
  > Nhìn thẻ vàng kem bên phải và đồ thị `E03` ở góc trên bên trái: đúng là Random Forest có AUC CV cao (`0,9300`) và độ lệch chuẩn nhỏ (`0,0035`), nhưng **F1 không tăng đều khi thêm cây** — 100 cây được `0,8622`, hơi thấp hơn 50 cây (`0,8625`), tới 300 cây mới lên `0,8636`. Trong khi đó thời gian huấn luyện tăng gấp **`~6,3` lần**, từ **`53,8 ms` lên `339,7 ms`**.
  > Ngay bên dưới là đồ thị `E04` qua 5 seed `11, 23, 42, 67, 101`: các mô hình có học đều nằm sát nhau quanh `0,86–0,87`, cách xa baseline đoán số đông (`0,3333`). Theo đúng luật khóa trước khi mở test, **cây cắt tỉa `alpha_0.01`** (`0,8638`, 4 lá) nhỉnh hơn nhẹ **rừng 300 cây** (`0,8636`), lại đơn giản và dễ hiểu hơn nên nhóm **khóa `alpha_0.01`** làm mô hình phục vụ.”

> **ĐIỂM CHUYỂN LỜI DUY NHẤT (TRẦN ĐỨC HIỆP → ĐỖ NGỌC TÚ):**
> *“Đó là toàn bộ phần bài toán, dữ liệu, công thức cây quyết định cắt tỉa và Random Forest của nhóm em. Tiếp theo em xin mời bạn Đỗ Ngọc Tú trình bày kết quả test độc lập, phân tích lỗi, kiến trúc web/API, demo trực tiếp trên Tuhib và kết luận ạ.”*

---

## NỬA 2 — ĐỖ NGỌC TÚ (`12424032`) · Slides 8–12 + Demo trực tiếp (`8 phút 30 giây`)

#### PHẦN 4 — TEST ĐỘC LẬP, PHÂN TÍCH LỖI & MỞ RỘNG (Slides 8–9)

### Slide 8 — Kết quả Test độc lập (180 quả): Cây cắt tỉa vs Rừng ngẫu nhiên (`1:00` · Đỗ Ngọc Tú)
- **Mục tiêu:** Báo cáo công bằng 1 lần trên tập test, so sánh ma trận nhầm lẫn & ROC, và nhấn mạnh 2 mô hình bất đồng đúng `5–5`.
- **Chỉ dẫn sân khấu / con trỏ:** Đi theo lưới 2×2 — dòng đậm **Cây cắt tỉa** trong bảng trên-trái, đường cong ROC ở trên-phải, ma trận nhầm lẫn ở dưới-trái, rồi chốt 3 thẻ số xếp dọc ở góc dưới-phải (`146 đúng · 24 cùng sai`, `RF đúng 5 · DT đúng 5`, `FP: 15 · FN: 14`).
- **Lời thuyết trình nguyên văn:**
  > “Cảm ơn Hiệp! Em tiếp tục **Phần 4** với kết quả mở **180 quả test độc lập** đúng một lần sau khi đã khóa mô hình.
  > Nhìn bảng trên bên trái: **cây cắt tỉa** thắng xa baseline đoán số đông (`+33,89` điểm phần trăm Accuracy) và nhỉnh hơn stump (`+1,11`), đạt **Accuracy `83,89%`, F1 `0,8389` và AUC `0,8741`**. So với **Random Forest 300 cây**: đúng là rừng có AUC test cao hơn (`0,9136`), nhưng F1 thấp hơn nhẹ (`0,8385`) và khoảng chênh train–test lên tới **`10,17` điểm phần trăm**, gấp hơn đôi mức **`4,17`** của cây cắt tỉa. Nhóm **giữ nguyên cây cắt tỉa**, không xem test rồi quay lại đổi sang rừng.
  > Nhìn 3 thẻ xếp dọc ở góc dưới bên phải: hai mô hình **đồng thuận tới `170/180` quả (`94,4%`)** — cùng đúng `146`, cùng sai `24`. Chỉ bất đồng đúng **`10` quả**, và chia đều tuyệt đối **`RF đúng 5 — DT đúng 5`**. Lỗi hai lớp của cây cắt tỉa cũng rất cân bằng: nhầm `15` Kecimen sang Besni và `14` Besni sang Kecimen.”

### Slide 9 — Các quả dự đoán sai tập trung ở đâu & Permutation Importance (`0:45` · Đỗ Ngọc Tú)
- **Mục tiêu:** Giải thích lỗi nằm ở nhóm cỡ trung bình và nói rõ `Permutation Importance` chỉ mang tính mô tả.
- **Chỉ dẫn sân khấu / con trỏ:** Điểm nhanh thanh kết luận ở trên cùng, sau đó chỉ 2 biểu đồ bên dưới — biểu đồ cột cam bên trái và Permutation Importance (`Perimeter`) bên phải.
- **Lời thuyết trình nguyên văn:**
  > “Vậy **29 quả đoán sai** tập trung ở đâu? Nhìn biểu đồ bên trái, tỷ lệ sai dồn hẳn vào khúc cỡ trung bình: **`Area` Q2–Q3 sai `23,3%–25,5%`**, **`Eccentricity` Q2 sai `28,6%`**, còn mấy quả rất nhỏ hay rất to ở `Q4` chỉ sai tầm **`4,5%`**. Ví dụ mẫu sai thật `r0847`, dòng Excel 848 — khớp đúng với vùng chồng lấn lúc khám phá dữ liệu.
  > Biểu đồ bên phải là phần mở rộng **Permutation Importance** trên tập phát triển (xáo 30 lần): xáo cột **`Perimeter`** làm F1 giảm mạnh nhất trên cả cây cắt tỉa (**`−0,325`**) lẫn Random Forest (**`−0,162`**). Nhóm lưu ý đây chỉ là phân tích mô tả để hiểu mô hình đang dựa vào cột nào, không kết luận nhân quả và không dùng để chọn lại mô hình.”

#### PHẦN 5 — HỆ THỐNG WEB/API TUHIB, PARITY & DEMO TRỰC TIẾP (Slides 10–11)

### Slide 10 — Tách Offline–Serving, Parity 3.192 ca & 28/28 Kiểm thử (`0:50` · Đỗ Ngọc Tú)
- **Mục tiêu:** Nói gọn cách tách huấn luyện khỏi web, chứng minh Node.js tính y hệt Python và đọc thông số hiệu năng.
- **Chỉ dẫn sân khấu / con trỏ:** Lướt sơ đồ kiến trúc 4 bước xếp dọc bên trái (`01 → 02 → 03 → 04`), chỉ dòng **Tổng cộng** trong bảng parity bên phải, rồi điểm 3 thẻ kiểm chứng kỹ thuật bên dưới (`Math.fround()`, `27 / 27 đạt`, `0,95 ms`).
- **Lời thuyết trình nguyên văn:**
  > “Qua **Phần 5 về kiến trúc web/API**, nhóm **tách hẳn lúc huấn luyện với lúc chạy web**. Python huấn luyện offline rồi xuất mô hình ra JSON và khóa SHA-256. Server **Node.js/Express** chỉ kiểm tra checksum và nạp mô hình **1 lần lúc khởi động** — không gọi Python khi dự đoán.
  > Trả lời câu hỏi **RQ4**, bảng đối chiếu bên phải giữa Python và Node kiểm **`3.192` ca**: gồm `2.880` lượt dòng thật tập phát triển và `312` ca kỹ thuật ngay sát ngưỡng `float32` (312 ca này không tính vào điểm mô hình). Nhờ dùng `Math.fround()` giống cách scikit-learn ép `float32`, kết quả là **`0` lệch nhãn và sai số xác suất bằng `0`**.
  > Ba thẻ bên dưới là kiểm chứng kỹ thuật: API chặn đủ lỗi `400/413/415/422/503/404`, **`28/28` kiểm thử tự động** đạt 100% (`10` Python, `8` Frontend, `10` Backend), và độ trễ cục bộ `p95` chỉ **`0,95 ms`** cho 1 mẫu và **`6,36 ms`** cho lô 1.000 mẫu.”

### Slide 11 — Giao diện Tuhib & Demo trực tiếp (`5:15`, trong khung `5–6 phút` · Đỗ Ngọc Tú)
- **Mục tiêu:** Giới thiệu nhanh 2 màn hình thực tế trên Slide 11 (~15 giây), sau đó `Alt + Tab` vào ứng dụng thật Tuhib để demo 5 bước.
- **Thao tác chuyển cảnh:** Chỉ nhanh ảnh *Dự đoán 1 mẫu* (trái) và *Lô CSV* (phải), rồi nhấn **`Alt + Tab`** mở **Tuhib** (`http://127.0.0.1:4000` theo mặc định, hoặc URL in ra bởi `start.bat`).

| Bước | Thời gian | Bấm / làm trên màn hình | Câu nói tự nhiên khi đang demo |
|---|---|---|---|
| **01. Tổng quan & Trạng thái** | `~0:35` | Ở *Tổng quan & Phạm vi*, chỉ góc trái dưới (`API kết nối · Mô hình sẵn sàng`, `tuhib-raisin-1-fe3677bd45ef`) và bảng 7 đặc trưng. | “Đây là web Tuhib chạy thật ạ. Góc dưới báo API đang nạp đúng **cây cắt tỉa** bản `tuhib-raisin-1-fe3677bd45ef`, không gọi Python. Dưới đây là 7 đặc trưng kèm dải số đo lấy từ 720 mẫu phát triển.” |
| **02. Dự đoán 1 mẫu thật UCI** | `~1:25` | Vào *02 Phân loại* (`Một mẫu`). Bấm **`r0239 - Kecimen`** (Excel `240`), bấm **Phân loại mẫu này**. Chỉ nhãn, xác suất (`~88,7% / 11,3%`) và 2 bước đi của cây. Xong bấm thử **`r0882 - Besni`** (Excel `883`). | “Em nạp mẫu thật `r0239`, dòng Excel 240. Bên phải ra ngay `Kecimen` kèm **2 điều kiện cây đi qua** nên nhìn là hiểu vì sao ra kết quả đó. Bấm sang `r0882` (Excel 883) thì rẽ đúng sang `Besni` ạ.” |
| **03. Lỗi `[422]` & cảnh báo OOD `[200]`** | `~1:00` | Trong *Ca kiểm thử kỹ thuật* (bản sửa thử từ `r0239`): bấm ca **`[422]` Trục lớn < trục nhỏ** → bấm phân loại → chỉ lỗi **HTTP 422**. Bấm tiếp ca **`[200]` Ngoài miền (OOD)** → chỉ hộp vàng **`oodWarnings`**. | “Giờ em thử nhập sai: trục lớn nhỏ hơn trục nhỏ thì API chặn ngay với lỗi **422** và báo rõ chỗ sai, web không treo. Còn số hợp lệ nhưng vượt dải từng gặp thì web vẫn dự đoán bình thường nhưng hiện hộp vàng **cảnh báo OOD** để nhắc người kiểm tra.” |
| **04. Lô CSV thật & tải kết quả** | `~1:20` | Chuyển qua tab **`Lô CSV`**. Chọn **`sample_uci_dev.csv`** (10 mẫu dev, chỉ 7 cột). Đổi thử 1–2 đặc trưng trên **histogram**, bấm **Phân loại lô CSV**, rồi bấm **Tải CSV kết quả**. | “Ở tab **Lô CSV**, em nạp `sample_uci_dev.csv` gồm 10 dòng thật, không có nhãn. Web tự vẽ histogram phân bố — em đổi cột thử cho thầy xem — rồi dự đoán cả lô một lượt và xuất ra file CSV kết quả kèm cờ OOD.” |
| **05. Dashboard & Model Card** | `~0:55` | Mở *03 Đánh giá & Thí nghiệm* (click lướt `E02 · Cắt tỉa`, `E03 · Random Forest`, `Phân tích lỗi & Importance`), rồi sang *04 Hồ sơ* chỉ Data/Model Card, SHA-256 và bảng parity **`3.192 ca · 0 lệch`**. Xong `Alt + Tab` về Slide 12. | “Cuối cùng, trang *Đánh giá* đọc thẳng từ file kết quả lần chạy mới — đủ `E02` cắt tỉa, `E03` Random Forest và phân tích lỗi. Sang trang *Hồ sơ* thì xem được CC BY 4.0, SHA-256 và bảng parity 3.192 ca. Em xin quay lại slide chốt phần cuối ạ.” |

> **Phương án dự phòng khi demo:** Nếu lỡ terminal hoặc trình duyệt gặp trục trặc, quay lại ngay ảnh thật trên **Slide 11** và thư mục `reports/screenshots/` để trình bày tiếp mạch lạc, đồng thời báo thẳng với thầy về sự cố kỹ thuật.

#### PHẦN 6 — TÁI LẬP, GIỚI HẠN & KẾT LUẬN (Slide 12)

### Slide 12 — Tái lập, Giới hạn & Kết luận (`0:40` · Đỗ Ngọc Tú)
- **Mục tiêu:** Chốt xác nhận tái lập (`7/7` trên Ubuntu và Windows), giới hạn, hướng phát triển, câu trả lời nghiên cứu và chào kết.
- **Chỉ dẫn sân khấu / con trỏ:** Lướt nhẹ 3 thẻ đánh số `01 → 02 → 03` bên trái và cột tím mận bên phải (câu trả lời nghiên cứu, phạm vi sử dụng, lời cảm ơn), cuối câu cả Hiệp và Tú cùng đứng chào.
- **Lời thuyết trình nguyên văn:**
  > “Chốt lại ở **Phần 6**: về tái lập, nhóm khóa phiên bản thư viện, chạy lại ở thư mục sạch cùng máy **khớp `7/7` phép kiểm**, và GitHub Actions tái lập thành công trên cả **Ubuntu và Windows**. Biên bản máy vật lý của nhóm còn chờ log, cấu hình và chữ ký. [Kết quả GitHub Actions](https://github.com/Tudu2506/tuhib-raisin-project18/actions/runs/52128756112)
  > Về giới hạn, dữ liệu mới có 900 mẫu từ 1 nguồn, đơn vị là pixel, thiếu mã lô, xác suất ở lá chưa hiệu chuẩn và cảnh báo OOD mới xét từng cột. Sau này nếu làm tiếp, nhóm sẽ gom thêm dữ liệu đa nguồn, hiệu chuẩn Platt/Isotonic, nâng cấp OOD đa biến và nối bước trích đặc trưng từ ảnh.
  > Nhìn sang cột tím mận bên phải: **cây cắt tỉa 4 lá** đạt F1 test **`0,8389`**, ngang ngửa Random Forest (`0,8385`) nhưng ít quá khớp hơn hẳn (`4,17` so với `10,17` đ.%), giải thích minh bạch và khớp `3.192` ca trên Node.js. Nhóm nhấn mạnh hệ thống **chỉ hỗ trợ sàng lọc tham khảo**. Cảm ơn thầy và các bạn đã lắng nghe ạ, nhóm em sẵn sàng trả lời câu hỏi!”

---

## Phụ lục nhanh: 6 Câu hỏi Vấn đáp Dự kiến (trả lời gọn, dễ nhớ 20 giây)

*(Xem bản phân tích đầy đủ hơn ở [CAU_TRA_LOI_KIEN_THUC_BAO_VE.md](CAU_TRA_LOI_KIEN_THUC_BAO_VE.md).)*

1. **Vì sao cần chạy nhiều seed với 900 mẫu?** *(câu hỏi trong đề)*
   → Vì 900 mẫu hơi ít, chia 1 lần dễ trúng lúc hên hoặc xui. Chạy **5-fold × 5 seed (`11, 23, 42, 67, 101`)** rồi báo trung bình ± độ lệch chuẩn thì đáng tin hơn nhiều ạ.
2. **Chênh lệch train–test nói lên điều gì?** *(câu hỏi trong đề)*
   → Nó cho biết mô hình có bị **học vẹt** không. Cây tự do lúc CV lệch tận `~19,77` đ.%, Random Forest trên test lệch `10,17`, còn **cây cắt tỉa** chỉ lệch **`4,17` đ.%** nên ổn định hơn.
3. **Tăng số cây Random Forest mãi có hết overfit không?** *(câu hỏi trong đề)*
   → **Dạ không.** Theo công thức $\text{Var} = \sigma^2[\rho + (1-\rho)/B]$, thêm cây $B$ chỉ giảm phần nhiễu $(1-\rho)/B$ chứ không bỏ được độ giống nhau $\rho$ giữa các cây. Bằng chứng ở `E03` là điểm F1 còn tụt nhẹ ở 100 cây (`0,8625 → 0,8622 → 0,8636`) mà thời gian chạy tăng `~6,3×`.
4. **Sao Random Forest có AUC test cao hơn (`0,9136` vs `0,8741`) mà nhóm vẫn chọn cây cắt tỉa?**
   → Vì nhóm chốt chọn theo **F1-macro CV trước khi mở test** (`alpha_0.01 = 0,8638` > `forest_300 = 0,8636`). Mở test xong quay lại đổi sang rừng thì không còn khách quan. Hơn nữa cây 4 lá dễ hiểu và ít quá khớp hơn.
5. **Làm sao biết web Node.js tính giống hệt Python?**
   → Xuất cây ra JSON kèm SHA-256, bên Node dùng `Math.fround()` giống scikit-learn ép `float32`. Đã test chéo **3.192 ca** (`2.880` dòng thật + `312` ca sát ngưỡng), **0 lệch nhãn và sai số `0`**.
6. **Sao `MajorAxisLength` có ở tầng 2 mà Permutation Importance lại bằng `0`?**
   → Ở nhánh phải (`Perimeter > 1122,496`), **cả hai lá con đều ra lớp `Besni`** (`0,613` và `0,970`). Xáo cột đó đổi xác suất nhưng vẫn trên ngưỡng `0,5`, nhãn không đổi nên F1 không giảm ạ.

---

## Bảng ghi nhận thời lượng diễn tập thật (`[Sinh viên tự điền sau diễn tập]`)

| Lần diễn tập | Ngày giờ | Nửa 1 — Hiệp (Slides 1–7) | Demo trực tiếp (Slide 11) | Nửa 2 — Tú (Slides 8–12) | Tổng thực tế | Ghi chú cần chỉnh |
|---|---|---|---|---|---|---|
| Lần 1 | `[Tự điền]` | `[mm:ss]` | `[mm:ss]` | `[mm:ss]` | `[mm:ss]` | `[Tự điền]` |
| Lần 2 | `[Tự điền]` | `[mm:ss]` | `[mm:ss]` | `[mm:ss]` | `[mm:ss]` | `[Tự điền]` |
