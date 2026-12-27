# Data Card — Bộ dữ liệu UCI Raisin (Tuhib · Project 18)

| Trường | Thông tin |
|---|---|
| Tên bộ dữ liệu | Raisin (UCI Machine Learning Repository, ID 850) |
| Tác giả & năm | Çinar, İ., Koklu, M., & Tasdemir, S. (2020) |
| DOI | https://doi.org/10.24432/C5660T |
| URL tải chính thức | https://archive.ics.uci.edu/static/public/850/raisin.zip |
| Giấy phép | CC BY 4.0 (ghi công, liên kết giấy phép, nêu rõ biến đổi nếu có) |
| Nguồn tệp xử lý | `Raisin_Dataset.xlsx`, sheet `Raisin_Grains_Dataset` (900 dòng, A:H) |
| SHA-256 (ZIP nguồn) | `5d516c040923fd154ecf85e31b6e1b5a096724fa0e68d588c33fb5a2f0c3e5db` *(checksum do dự án tính, UCI không công bố checksum riêng)* |
| Biến đổi của dự án | Không loại dòng, không sửa giá trị gốc; chỉ thêm mã truy vết `row_id` (`r0001`–`r0900`) vào `data/processed/raisin.csv` |
| Phân bố lớp | Cân bằng 50/50: 450 `Kecimen` (50%), 450 `Besni` (50%) |
| Chất lượng dữ liệu | 0 ô thiếu, 0 vector đặc trưng trùng, 0 xung đột nhãn, 0 lỗi quan hệ hình học |
| Cách chia tập | Stratified 80/20, `split_seed = 2026`: 720 phát triển (360/360) · 180 test khóa (90/90) |
| Cross-validation | 5-fold Stratified CV × 5 seed (`11, 23, 42, 67, 101`) chỉ trên tập phát triển |
| Ngoại lệ thống kê | Ghi nhận theo hàng rào Tukey IQR để minh bạch trong `reports/data_quality.json`; **không** xóa mẫu |
| Dữ liệu nhạy cảm | Không chứa dữ liệu cá nhân hay dữ liệu nhạy cảm |
| Giới hạn chính | Không có ảnh thô, không có ID quả/lô để loại trừ mọi phụ thuộc phi trùng lặp; chỉ 900 mẫu từ một nguồn duy nhất |
| Rủi ro thiên lệch / chuyển miền | Hệ số đo theo pixel phụ thuộc điều kiện chụp và thuật toán trích đặc trưng; không đảm bảo tổng quát sang dây chuyền khác chưa hiệu chuẩn |
