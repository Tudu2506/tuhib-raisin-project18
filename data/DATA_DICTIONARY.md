# Từ điển dữ liệu — UCI Raisin (`Raisin_Grains_Dataset`)

**Phiên bản 1.0 · Tuhib (Project 18).** Mỗi dòng biểu diễn một quả nho khô. Bảy đặc trưng có sẵn sau bước xử lý ảnh và trước thời điểm dự đoán nhãn. Nguồn UCI không kèm ảnh thô, mã quả hay mã lô.

| # | Tên biến | Cột Excel | Vai trò | Kiểu trong nguồn | Đơn vị | Miền hợp lệ API | Ghi chú |
|---:|---|---|---|---|---|---|---|
| 1 | `Area` | A | Feature | `int` (900) | pixel² | `> 0` | Số pixel bên trong vùng đối tượng |
| 2 | `MajorAxisLength` | B | Feature | `float` (900) | pixel | `> 0` và `≥ MinorAxisLength` | Độ dài trục lớn ellipse tương đương |
| 3 | `MinorAxisLength` | C | Feature | `float` (900) | pixel | `> 0` | Độ dài trục nhỏ ellipse tương đương |
| 4 | `Eccentricity` | D | Feature | `float` (900) | không đơn vị | `[0, 1]` | Gần 0 tròn hơn, gần 1 kéo dài hơn |
| 5 | `ConvexArea` | E | Feature | `int` (900) | pixel² | `> 0` và `≥ Area` | Diện tích bao lồi nhỏ nhất |
| 6 | `Extent` | F | Feature | `float` (900) | không đơn vị | `(0, 1]` | Diện tích quả / diện tích hộp bao (tỷ lệ thập phân) |
| 7 | `Perimeter` | G | Feature | `float` (900) | pixel | `> 0` | Chu vi đường bao đối tượng |
| 8 | `Class` | H | Target | `str` (900) | — | `Kecimen` / `Besni` | Quy ước dự án: `Kecimen = 0`, `Besni = 1` (lớp dương) |
| — | `row_id` | Tạo bởi dự án | ID truy vết | `str` (`r0001`–`r0900`) | — | Không đưa vào feature | Ánh xạ 1-1 với dòng Excel gốc `excel_row = id + 1` |

## Quy tắc sử dụng

- Không tự chuyển đổi pixel sang mm vì nguồn không cung cấp hệ số hiệu chuẩn vật lý.
- API và form không tự điền giá trị thiếu hoặc ép giá trị ngoài miền; mọi vi phạm trả lỗi rõ theo dòng/cột.
- CSV dự đoán chỉ chứa đúng 7 cột đặc trưng (không kèm `Class` và `row_id`).
- Kiểm tra chéo với schema ứng dụng tại [`shared/features.json`](../shared/features.json).
