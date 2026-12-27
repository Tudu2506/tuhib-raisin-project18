# Hồ sơ dữ liệu UCI Raisin — Tuhib (Project 18)

## Nguồn chính thức và giấy phép

- **Trang dữ liệu:** [UCI Machine Learning Repository — Raisin (ID 850)](https://archive.ics.uci.edu/dataset/850/raisin)
- **Tệp tải chính thức:** https://archive.ics.uci.edu/static/public/850/raisin.zip
- **DOI:** https://doi.org/10.24432/C5660T
- **Giấy phép:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (ghi công nguồn gốc và nêu rõ thay đổi nếu có)
- **Trích dẫn bộ dữ liệu:** Çinar, İ., Koklu, M., & Tasdemir, S. (2020). *Raisin [Dataset].* UCI Machine Learning Repository. https://doi.org/10.24432/C5660T.
- **Bài báo liên quan:** Cinar, I., Koklu, M., & Tasdemir, S. (2020). *Classification of Raisin Grains Using Machine Vision and Artificial Intelligence Methods.* Gazi Journal of Engineering Sciences, 6(3), 200–209. https://doi.org/10.30855/gmbd.2020.03.03

## Tải lại và xác minh checksum

- Tệp nguồn được tải trực tiếp từ UCI bằng script `ml/download_data.py` và lưu nguyên trạng trong `data/raw/` (được `.gitignore` bỏ qua).
- **SHA-256 của `raisin.zip` (do dự án tự tính, KHÔNG phải checksum UCI công bố):**
  `5d516c040923fd154ecf85e31b6e1b5a096724fa0e68d588c33fb5a2f0c3e5db`
- Thông tin thời điểm tải UTC, môi trường kiểm tra, dung lượng và SHA-256 của từng tệp bên trong gói nằm tại [`data/source_manifest.json`](source_manifest.json).

```sh
.venv\Scripts\python ml/download_data.py
.venv\Scripts\python ml/download_data.py --offline
```

## Tệp xử lý và kiểm tra chất lượng

- Workbook được chọn làm nguồn xử lý: `data/raw/Raisin_Dataset/Raisin_Dataset.xlsx`, sheet `Raisin_Grains_Dataset` (header dòng 1, dữ liệu dòng 2–901, cột A:H).
- Không ghép thêm `Raisin_Dataset.arff` hoặc `Raisin_Dataset.txt` để tránh nhân đôi mẫu.
- Toàn bộ 900 mẫu (450 `Kecimen`, 450 `Besni`) có 0 ô thiếu, 0 vector đặc trưng trùng, 0 xung đột nhãn và 0 lỗi hình học. Không có dòng nào bị loại hoặc chỉnh sửa giá trị. Chi tiết thống kê xem tại `reports/data_quality.json`.
- Cột `row_id` (`r0001`–`r0900`) trong `data/processed/raisin.csv` là mã truy vết do dự án thêm vào (tương ứng dòng Excel `int(row_id[1:]) + 1`), không dùng làm đặc trưng học.

## Mẫu demo và ca kiểm thử kỹ thuật

- Mẫu form demo và `frontend/public/sample_uci_dev.csv` (10 dòng, chỉ gồm 7 đặc trưng) đều được trích **trực tiếp từ tập phát triển (720 mẫu)**, tuyệt đối không lấy từ tập test. Đường dẫn truy vết đầy đủ lưu tại [`data/demo_samples_provenance.json`](demo_samples_provenance.json).
- Các ca lỗi/ngoài miền (OOD) dùng kiểm thử API nằm tách biệt trong [`data/technical_test_cases.json`](technical_test_cases.json) và `data/technical_invalid_sample.csv`. Không đưa các bản sửa vào huấn luyện, đánh giá hay demo thông thường.
