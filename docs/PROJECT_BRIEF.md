# Project Brief — Tuhib (Project 18)

- **Học phần:** Học máy cơ bản — Bài 6: Cây quyết định, cắt tỉa và rừng ngẫu nhiên
- **Lớp:** `124241` · **Giảng viên hướng dẫn:** PGS.TS. Nguyễn Văn Hậu
- **Trường:** Trường Đại học Công nghệ Kỹ thuật Hưng Yên (Khoa Công nghệ thông tin)
- **Nhóm thực hiện:** Đỗ Ngọc Tú (`12424032`) & Trần Đức Hiệp (`12424010`)
- **Tên hệ thống:** **Tuhib**

---

## 1. Bối cảnh và vấn đề cần giải quyết

Một dây chuyền sơ chế và đóng gói nho khô cần công cụ hỗ trợ sàng lọc nhanh hai giống **Kecimen** và **Besni** từ các đại lượng hình học đã được trích xuất sau bước xử lý ảnh. Phân loại thủ công ở vùng kích thước trung gian dễ thiếu nhất quán, trong khi một mô hình học máy gọn nhẹ, giải thích được và được kiểm chứng chặt chẽ sẽ cho dự đoán nhất quán kèm xác suất ước lượng để người vận hành tham khảo.

## 2. Đặc tả bài toán học máy

| Thành phần | Chốt thiết kế |
|---|---|
| Loại bài toán | Phân loại nhị phân có giám sát (`Kecimen = 0`, `Besni = 1`) |
| Đơn vị quan sát | Một quả nho khô đơn lẻ (1 dòng = 1 quả nho) |
| Đầu vào | 7 đặc trưng hình học: `Area`, `MajorAxisLength`, `MinorAxisLength`, `Eccentricity`, `ConvexArea`, `Extent`, `Perimeter` |
| Đầu ra | Nhãn dự đoán `Kecimen` / `Besni` + xác suất ước lượng 2 lớp + đường đi cây (với 1 mẫu) + cảnh báo OOD |
| Thời điểm dự đoán | Sau khi xử lý ảnh trích xuất đủ 7 số đo, trước khi biết nhãn thật |
| Nguồn dữ liệu | UCI Raisin Dataset (ID 850, CC BY 4.0, DOI `10.24432/C5660T`), 900 mẫu cân bằng 450/450 |
| Chỉ số chính | **F1-macro** (tiêu chí chọn mô hình trên CV), kèm Accuracy, ROC-AUC, chỉ số theo lớp và gap train–test |

## 3. Câu hỏi nghiên cứu

1. **RQ1:** Các quy tắc của cây quyết định có vượt baseline đơn giản (lớp phổ biến và decision stump) trên tập test độc lập hay không?
2. **RQ2:** Độ sâu cây và cắt tỉa `ccp_alpha` ảnh hưởng như thế nào đến chênh lệch chất lượng giữa train và validation?
3. **RQ3:** Random Forest (50, 100, 300 cây) cải thiện F1-macro, ROC-AUC và độ ổn định qua 5 seed bao nhiêu so với cây cắt tỉa?
4. **RQ4:** Mô hình xuất sang JSON chạy trên backend Node.js có giữ nguyên nhãn và xác suất so với Python scikit-learn hay không?

## 4. Phạm vi thực hiện

- **Bắt buộc theo đề:**
  - Hồ sơ nguồn dữ liệu, checksum, giấy phép CC BY 4.0, data dictionary, báo cáo chất lượng.
  - Chia phân tầng 80/20 (`split_seed = 2026`: 720 dev / 180 test khóa), CV 5-fold × 5 seed (`11, 23, 42, 67, 101`).
  - Baseline lớp phổ biến, decision stump, cây cắt tỉa (`ccp_alpha`) và Random Forest (50/100/300 cây) — 4 thí nghiệm E01–E04.
  - Đánh giá một lần trên test, phân tích lỗi theo nhóm tứ phân vị, ứng dụng web 3 nhóm chức năng + `POST /api/raisin-classify`.
  - Báo cáo tiếng Việt 15–25 trang (DOCX + PDF), 10–12 slide (gồm 5–7 phút demo trực tiếp), hướng dẫn tái lập và hồ sơ nhóm.
- **Phần mở rộng an toàn đã đưa vào:**
  - Cảnh báo ngoài miền quan sát (OOD Range Warning) dựa trên min–max và hàng rào Tukey IQR của riêng 720 mẫu phát triển (không đổi nhãn/xác suất).
  - Permutation Importance mô tả (`n_repeats = 30`, `scoring = f1_macro`) so sánh với Gini MDI (không dùng chọn mô hình, không suy diễn nhân quả).
- **Ngoài phạm vi:** Không nhận ảnh/camera trực tiếp, không dùng cơ sở dữ liệu người dùng, không tự động loại sản phẩm, không tự huấn luyện lại từ CSV tải lên.

## 5. Tiêu chí thành công tối thiểu & kế hoạch baseline

- Pipeline chạy lại hoàn toàn từ dữ liệu thô đến mô hình phục vụ và khớp checksum/metric khi tái lập cô lập.
- Không có rò rỉ dữ liệu: mọi bước học, chọn tham số, ngưỡng OOD và ngưỡng tứ phân vị lỗi đều fit chỉ trên tập phát triển.
- So sánh công bằng giữa 2 baseline (`majority`, `stump`), cây cắt tỉa và Random Forest trên cùng split/fold.
- API kiểm tra chặt schema/miền/quan hệ hình học (mã lỗi HTTP rõ ràng) và khớp tuyệt đối Python ↔ Node.js (`tolerance = 10⁻⁶`).
- **Ràng buộc đạo đức:** Chỉ hỗ trợ sàng lọc tham khảo; xác suất lá chưa được hiệu chuẩn nên không trình bày như bảo đảm đúng cho từng mẫu.
