# Kịch bản Thuyết trình 12 Slide & Demo Trực tiếp — Tuhib (Project 18)

> **Trạng thái:** *Kịch bản dự kiến — hai sinh viên cần diễn tập thật và cập nhật lại thời lượng thực tế trước buổi bảo vệ.*
> **Cấu trúc phân vai:** Chia **nghiêm ngặt thành 2 nửa liên tục**, **chỉ 01 điểm chuyển lời duy nhất** (từ Đỗ Ngọc Tú → Trần Đức Hiệp giữa Slide 7 và Slide 8). Tổng thời lượng dự kiến: **14 phút 40 giây** (gồm **~5,5 phút demo trực tiếp**).

- **Nửa 1 — Đỗ Ngọc Tú (`12424032`):** Slides 1–7 (`6 phút 25 giây`).
- **Điểm chuyển lời duy nhất:** Cuối Slide 7 → Slide 8 (*Tú chuyển sang Hiệp*).
- **Nửa 2 — Trần Đức Hiệp (`12424010`):** Slides 8–12 + Demo trực tiếp (`8 phút 15 giây`).

---

## NỬA 1 — ĐỖ NGỌC TÚ (Slides 1–7)

### Slide 1 — Trang bìa (`20 giây` · Tú)
- **Trọng tâm:** Giới thiệu tên đề tài, nhóm 2 sinh viên (Đỗ Ngọc Tú `12424032`, Trần Đức Hiệp `12424010`), lớp `124241`, GVHD PGS.TS. Nguyễn Văn Hậu, tên ứng dụng **Tuhib**.
- **Lời dẫn:** “Kính chào thầy. Nhóm em gồm Đỗ Ngọc Tú và Trần Đức Hiệp thực hiện Project 18 với ứng dụng **Tuhib**, hỗ trợ phân loại hai giống nho khô Kecimen và Besni từ 7 đặc trưng hình học của bộ dữ liệu UCI Raisin. Phần trình bày gồm hai phần nối tiếp: em trình bày trọn phần bài toán, dữ liệu, thí nghiệm và phân tích lỗi; sau đó Hiệp trình bày kiến trúc hệ thống, demo trực tiếp trên Tuhib và kết luận.”

### Slide 2 — Bối cảnh, Câu hỏi Nghiên cứu & 7 Đặc trưng (`45 giây` · Tú)
- **Trọng tâm:** Dây chuyền đóng gói cần sàng lọc từ 7 số đo đã trích xuất (5 kích thước + 2 hình dạng); không nhận ảnh thô; 3 câu hỏi nghiên cứu; phạm vi chỉ hỗ trợ sàng lọc.
- **Lời dẫn:** “Mỗi dòng dữ liệu là một quả nho khô đã qua xử lý ảnh. Mô hình không nhận ảnh trực tiếp mà nhận 7 đại lượng hình học: 5 biến kích thước gồm Area, MajorAxisLength, MinorAxisLength, ConvexArea, Perimeter và 2 biến hình dạng là Eccentricity, Extent. Mục tiêu của nhóm là kiểm chứng quy tắc cây có tổng quát trên test không và Random Forest cải thiện bao nhiêu so với cây cắt tỉa.”

### Slide 3 — Dữ liệu UCI Raisin & Kiểm định Chất lượng (`45 giây` · Tú)
- **Trọng tâm:** Nguồn UCI ID 850 (CC BY 4.0, DOI `10.24432/C5660T`), tải trực tiếp & SHA-256 dự án tính (`5d516c04...`), 900 mẫu cân bằng 450/450, 0 thiếu, 0 trùng, 0 lỗi hình học, không loại dòng.
- **Lời dẫn:** “Nhóm tải trực tiếp tệp `raisin.zip` từ UCI và ghim checksum SHA-256 do dự án tính. Kiểm tra trực tiếp sheet `Raisin_Grains_Dataset` cho thấy 900 mẫu cân bằng 450 Kecimen và 450 Besni, không có ô thiếu, không có vector đặc trưng trùng, không có xung đột nhãn hay lỗi quan hệ hình học. Biểu đồ phân bố tập phát triển cho thấy sự chồng lấn rõ giữa hai giống ở vùng trung gian.”

### Slide 4 — Chia tập, Chống Rò rỉ & Giao thức CV 5×5 (`50 giây` · Tú)
- **Trọng tâm:** 900 → 720 dev (360/360) + 180 test khóa (90/90), `split_seed = 2026`; 5-fold × 5 seed (`11, 23, 42, 67, 101`) = 25 lượt/ứng viên; 23 ứng viên × 25 = 575 lượt fit; khóa trước khi mở test.
- **Lời dẫn:** “Để tránh rò rỉ dữ liệu, nhóm chia phân tầng 80/20 ngay sau bước kiểm tra chất lượng. Mọi EDA, chọn tham số, tính ngưỡng OOD và ngưỡng tứ phân vị lỗi đều chỉ dùng 720 mẫu phát triển. 23 ứng viên chạy 5-fold qua 5 seed, tức 575 lượt fit, và chọn theo F1-macro. Chỉ sau khi khóa checksum mô hình trong `selection_lock.json`, nhóm mới đánh giá đúng một lần trên 180 mẫu test.”

### Slide 5 — E01 & E02: Độ sâu, Pruning Path & Cắt tỉa (`65 giây` · Tú)
- **Trọng tâm:** Cây tự do (F1 train `1,0000`, F1 val `0,8023`, ~68,4 lá) vs cây `ccp_alpha = 0,01` (F1 train `0,8806`, F1 val `0,8638 ± 0,0050`, ~3,92 lá, cây cuối 4 lá).
- **Lời dẫn:** “Ở thí nghiệm E01, khi độ sâu tăng, điểm train tiến tới 1,0000 nhưng validation rơi xuống 0,8023 do quá khớp với khoảng 68 lá. Sang E02, áp dụng cost-complexity pruning tại `ccp_alpha = 0,01` cắt cây xuống trung bình gần 4 lá: F1 train giảm nhẹ về 0,8806 nhưng F1 validation tăng vọt lên 0,8638 ± 0,0050. Trong kiểm định chéo này, cây cắt tỉa đạt F1 cao hơn cây tự do.”

### Slide 6 — E03 & E04: Random Forest, Độ ổn định 5 Seed & Khóa Mô hình (`65 giây` · Tú)
- **Trọng tâm:** Bảng 50/100/300 cây; biểu đồ `seed_stability`; so sánh lý do khóa `alpha_0.01` (`0,8638 ± 0,0050`, 4 lá) hơn nhẹ `forest_300` (`0,8636 ± 0,0035`, 300 cây).
- **Lời dẫn:** “Ở E03, Random Forest tăng số cây từ 50 lên 300 giúp AUC CV tăng nhẹ lên 0,9300 và giảm độ lệch chuẩn, nhưng F1 không tăng đơn điệu và thời gian huấn luyện tăng khi dùng nhiều cây hơn. Ở E04, kết quả qua 5 seed khá ổn định. Theo quy tắc F1-macro CV đã khóa trước khi mở test, cây cắt tỉa `alpha_0.01` đạt 0,8638, nhỉnh hơn rừng 300 cây là 0,8636 và nhỏ gọn chỉ 4 lá nên được chọn làm mô hình phục vụ.”

### Slide 7 — Kết quả Test Độc lập, Phân tích Lỗi & Permutation Importance (`95 giây` · Tú)
- **Trọng tâm:** Bảng test 4 mô hình (cây `83,89%`, F1 `0,8389`, AUC `0,8741`, gap `4,17` đ.%; RF `83,89%`, F1 `0,8385`, AUC `0,9136`, gap `10,17` đ.%), ma trận `[[75, 15], [14, 76]]`, lỗi tập trung ở tứ phân vị giữa (`Area` Q2–Q3, `Eccentricity` Q2), và mở rộng Permutation Importance (`Perimeter` cao nhất; lưu ý chỉ mô tả).
- **Lời dẫn:** “Khi mở tập test độc lập 180 mẫu, cây cắt tỉa đạt Accuracy 83,89%, F1-macro 0,8389 và AUC 0,8741, gap train–test chỉ 4,17 điểm phần trăm so với 10,17 của Random Forest. Nhóm không đổi sang rừng sau khi xem AUC test để giữ tính trung thực của giao thức. Ma trận nhầm lẫn cân bằng với 75/90 Kecimen và 76/90 Besni; 29 mẫu sai tập trung ở vùng diện tích và độ lệch tâm trung gian. Phần mở rộng Permutation Importance xác nhận `Perimeter` ảnh hưởng F1 mạnh nhất trên cả cây và rừng, tuy nhiên đây chỉ là mô tả mô hình chứ không khẳng định nhân quả.”
- **ĐIỂM CHUYỂN LỜI DUY NHẤT (Tú → Hiệp):** *“Trên đây là toàn bộ phần dữ liệu, thiết kế thí nghiệm, khóa mô hình và phân tích lỗi. Tiếp theo, em xin mời bạn Trần Đức Hiệp trình bày kiến trúc triển khai, kết quả đối chiếu Python–Node, demo trực tiếp trên Tuhib và kết luận của nhóm.”*

---

## NỬA 2 — TRẦN ĐỨC HIỆP (Slides 8–12 + Demo trực tiếp)

### Slide 8 — Kiến trúc Offline–Serving & Parity Python–Node (`50 giây` · Hiệp)
- **Trọng tâm:** Tách huấn luyện offline (Python) khỏi suy luận (Node.js/Express); khóa SHA-256 trong `models/selection_lock.json`; API `POST /api/raisin-classify`; bảng parity **3.192 ca** (2.880 dòng phát triển thật + 312 ca kỹ thuật tại ngưỡng float32, 0 lệch nhãn, sai số xác suất `0`).
- **Lời dẫn:** “Cảm ơn Tú. Về phần triển khai, huấn luyện chạy hoàn toàn offline bằng Python; mô hình được xuất JSON kèm checksum và Node.js nạp một lần khi khởi động. Để chắc chắn thuật toán duyệt cây trong Node khớp hoàn toàn scikit-learn, nhóm kiểm chứng 3.192 trường hợp, tách rõ 2.880 lượt trên dòng thật tập phát triển và 312 đầu vào kỹ thuật sát ngưỡng float32. Kết quả là 0 lệch nhãn và sai số xác suất bằng 0.”

### Slide 9 — Giao diện Tuhib, Mở rộng OOD & Kiểm thử (`45 giây` · Hiệp)
- **Trọng tâm:** Ảnh chụp thực tế giao diện **Tuhib** (bố cục Sidebar trái + Split-Pane 2 cột song song); cảnh báo ngoài miền quan sát (OOD) tính từ 720 mẫu dev; kết quả kiểm thử tự động (8 frontend, 9 backend, 10 Python, `tsc` + `vite build`).
- **Lời dẫn:** “Giao diện Tuhib được thiết kế lại với thanh điều hướng dọc và màn hình phân loại 2 cột song song để nhìn ngay kết quả mà không phải cuộn trang. Ngoài phần bắt buộc, nhóm bổ sung cảnh báo ngoài miền OOD dựa trên dải min–max và Tukey IQR của tập phát triển. Tất cả kiểm thử tự động phía frontend, backend và Python đều đạt 100%.”

### Slide 10 — Demo Trực tiếp trên Tuhib (`5–6 phút` · Hiệp)
> Chạy trên ứng dụng thật (`npm run build && npm start` → `http://127.0.0.1:4000`).

1. **Bước 1 (`~40 giây`) — Trạng thái & Tổng quan:** Mở trang *Tổng quan & Phạm vi*, chỉ phiên bản mô hình `tuhib-raisin-1-fe3677bd45ef`, trạng thái `API kết nối · Mô hình sẵn sàng`, và bảng 7 đặc trưng kèm khoảng quan sát từ tập phát triển.
2. **Bước 2 (`~90 giây`) — Dự đoán 1 mẫu thật UCI:** Chuyển sang *Phân loại* (`Một mẫu`). Bấm nạp mẫu thật `r0239` (dòng Excel **240**, tập phát triển, nhãn nguồn `Kecimen`), rồi bấm *Phân loại mẫu này* → chỉ nhãn dự đoán, xác suất 2 lớp và **đường đi trong cây**. Bấm tiếp mẫu `r0882` (dòng Excel **883**, `Besni`) để đối chiếu nhanh.
3. **Bước 3 (`~60 giây`) — Kiểm thử lỗi kỹ thuật & OOD:** Mở mục *Ca kiểm thử kỹ thuật*. Chọn ca `[422] Vi phạm trục lớn < trục nhỏ` (tạo từ bản sao `r0239`) → bấm dự đoán → chỉ thông báo từ chối **HTTP 422**. Chọn tiếp ca `[200] Ngoài miền quan sát (OOD)` → chỉ hộp cảnh báo `oodWarnings` hiển thị mà không làm sập hệ thống.
4. **Bước 4 (`~90 giây`) — Lô CSV thật & xuất kết quả:** Chuyển sang tab `Lô CSV`. Tải/chọn `sample_uci_dev.csv` (10 mẫu thật tập phát triển, chỉ 7 cột đặc trưng). Xem bảng xem trước, đổi đặc trưng trên histogram phân bố, bấm *Phân loại lô CSV (10 mẫu)*, xem tóm tắt Kecimen/Besni và bấm *Tải CSV kết quả*.
5. **Bước 5 (`~60 giây`) — Dashboard Đánh giá & Hồ sơ Mô hình:** Chuyển sang *Đánh giá & Thí nghiệm* (mở tab `So sánh 4 mô hình`, `E02 · Cắt tỉa` và `Phân tích lỗi & Importance`), rồi sang *Hồ sơ Dữ liệu & Mô hình* để đối chiếu checksum, parity 3.192 ca và danh mục giới hạn.

### Slide 11 — Khả năng Tái lập & Giới hạn (`40 giây` · Hiệp)
- **Trọng tâm:** Đã tái lập khớp hoàn toàn trong thư mục sạch cô lập trên cùng máy (`reports/reproduction.json`); **chưa xác nhận trên máy vật lý thứ hai**; các giới hạn chính (900 mẫu 1 nguồn, thiếu ID lô, xác suất chưa hiệu chuẩn, OOD đơn biến).
- **Lời dẫn:** “Quy trình học máy đã được chạy lại trong một thư mục sạch cô lập trên cùng máy và cho kết quả, checksum trùng khớp hoàn toàn; việc chạy kiểm chứng trên một máy vật lý khác sẽ được ghi nhận vào biên bản ở Phụ lục D. Về giới hạn, bộ dữ liệu chỉ có 900 mẫu từ một nguồn và xác suất chưa hiệu chuẩn, nên Tuhib chỉ hỗ trợ sàng lọc chứ không tự động loại sản phẩm.”

### Slide 12 — Kết luận, Hướng Phát triển & Sẵn sàng Vấn đáp (`30 giây` · Hiệp)
- **Trọng tâm:** Chốt 4 kết quả chính (pipeline tái lập, cắt tỉa hiệu quả, F1 test `0,8389`, web/API parity 0 lỗi), 3 hướng phát triển (dữ liệu ngoài nguồn/ID lô, hiệu chuẩn xác suất, OOD đa biến) và lời cảm ơn.
- **Lời dẫn:** “Tóm lại, nhóm đã hoàn thành trọn vẹn pipeline từ dữ liệu gốc UCI đến ứng dụng web Tuhib tái lập được và kiểm chứng trung thực. Hướng phát triển tiếp theo là thu thập dữ liệu ngoài nguồn kèm ID lô, hiệu chuẩn xác suất và phát hiện ngoài miền đa biến. Nhóm em xin cảm ơn thầy đã lắng nghe và sẵn sàng trả lời các câu hỏi vấn đáp.”
