# Biểu mẫu Hồ sơ Nhóm — Tuhib (Project 18)

> **Trạng thái hồ sơ:** Hồ sơ ghi phân công và thời lượng dự kiến, cùng kết quả kiểm thử có dẫn chứng. Hai thành viên xác nhận phần việc thực hiện, giờ đã làm, kết quả diễn tập và chữ ký trước khi nộp.

## 1. Thông tin nhóm

| Thành phần | Nội dung |
|---|---|
| Học phần | Học máy cơ bản — Project 18 |
| Trường / Khoa | Trường Đại học Công nghệ Kỹ thuật Hưng Yên · Khoa Công nghệ thông tin |
| Lớp | `124241` |
| Giảng viên hướng dẫn | PGS.TS. Nguyễn Văn Hậu |
| Thành viên 1 | **Đỗ Ngọc Tú** — MSSV: `12424032` |
| Thành viên 2 | **Trần Đức Hiệp** — MSSV: `12424010` |
| Hồ sơ GitHub do Đỗ Ngọc Tú cung cấp | [Tudu2506](https://github.com/Tudu2506) |
| Kho mã nguồn Project 18 | [Tudu2506/tuhib-raisin-project18](https://github.com/Tudu2506/tuhib-raisin-project18) (riêng tư) |
| Minh chứng mã nguồn và kiểm thử | [Mã nguồn đã kiểm thử](https://github.com/Tudu2506/tuhib-raisin-project18/tree/1cd99e5bf8e42b92f99499a20e1420c09ca79833), [kết quả GitHub Actions](https://github.com/Tudu2506/tuhib-raisin-project18/actions/runs/52128756112) |
| Minh chứng đóng góp của từng thành viên | Đã đối chiếu đầu ra cấp nhóm. Chưa có commit, PR hoặc xác nhận đủ để quy từng việc cho từng thành viên. |

## 2. Bảng phân công công việc (đảm bảo cả hai cùng làm ML và Web/Báo cáo)

> Bảng dưới đây ghi phân công dự kiến. Các tệp ở cột cuối là đầu ra của dự án để đối chiếu.

| Hạng mục | Đỗ Ngọc Tú (`12424032`) | Trần Đức Hiệp (`12424010`) | Đầu ra đối chiếu |
|---|---|---|---|
| Nguồn UCI và đặc trưng | Rà 7 trường nhập của API và giao diện | Xác minh nguồn UCI và diễn giải đặc trưng | [Nguồn dữ liệu](../data/source_manifest.json), [định nghĩa trường](../shared/features.json) |
| EDA, chia tập và chống rò rỉ | Đối chiếu xuất mẫu demo từ tập phát triển | Rà chất lượng dữ liệu, EDA và phân tầng 80/20 | [Chất lượng dữ liệu](../reports/data_quality.json), [nguồn mẫu demo](../data/demo_samples_provenance.json) |
| Baseline, E01–E04 và khóa mô hình | Tổng hợp baseline, Random Forest và độ ổn định qua các seed | Thử cây tự do, cây cắt tỉa và khóa cấu hình | [Kết quả CV](../reports/cv_summary.json), [khóa mô hình](../models/selection_lock.json) |
| Đánh giá test và phân tích lỗi | Đối chiếu metric và chuẩn bị phần so sánh mô hình | Đọc ma trận nhầm lẫn, rà lỗi và độ quan trọng đặc trưng | [Đánh giá test](../reports/evaluation.json) |
| Backend API, OOD và parity | Tích hợp mô hình JSON, chạy đối chiếu Python–Node.js | Kiểm tra trường hợp sai hình học và cảnh báo ngoài miền | [API](../backend/src/app.js), [kết quả parity](../reports/parity.json) |
| Web và kiểm thử tự động | Chuẩn bị giao diện mẫu đơn, lô CSV và luồng demo | Rà dữ liệu đầu vào và kết quả các ca kiểm thử | [Giao diện](../frontend/), [GitHub Actions](https://github.com/Tudu2506/tuhib-raisin-project18/actions/runs/52252668093) |
| Báo cáo, slide và diễn tập | Phụ trách phần demo, slide 8–12 và ôn vấn đáp | Rà báo cáo, chuẩn bị phần trình bày slide 1–7 | [Kịch bản thuyết trình](DEMO_SCRIPT_AND_SPEAKER_NOTES.md), [commit cập nhật tài liệu](https://github.com/Tudu2506/tuhib-raisin-project18/commit/4df130bff6407161458d23caa0e9123cd1203519) |

## 3. Nhật ký thực hiện 6 tuần

> **Xác nhận nhật ký.** Tên trong bảng thể hiện phân công dự kiến. Dấu gạch ngang ở cột giờ thực tế là mục chờ đối chiếu. Các liên kết bên dưới ghi kết quả ở cấp dự án.

| Tuần | Người phụ trách | Công việc | Giờ dự kiến | Giờ thực tế | Kết quả để đối chiếu |
|---|---|---|---:|---:|---|
| 1 | Trần Đức Hiệp | Xác định bài toán, tìm bộ UCI Raisin và mô tả 7 đặc trưng. | 3 | — | Chốt hai lớp Kecimen và Besni, nguồn dữ liệu và phạm vi đầu vào dạng bảng. |
| 1 | Đỗ Ngọc Tú | Phác thảo quy trình huấn luyện, API và kịch bản demo. | 3 | — | Xác định luồng Python xuất mô hình, Node.js dự đoán và React hiển thị. |
| 2 | Trần Đức Hiệp | Kiểm tra chất lượng dữ liệu, khám phá phân phối và chia tập. | 5 | — | Đối chiếu 900 mẫu, chia phân tầng thành 720 mẫu phát triển và 180 mẫu test. |
| 2 | Đỗ Ngọc Tú | Chuẩn bị mô hình đối chứng và chọn mẫu thật để demo. | 4 | — | Có baseline đoán một lớp, cây một lần chia và các mẫu demo từ tập phát triển. |
| 3 | Trần Đức Hiệp | Huấn luyện cây tự do và cây cắt tỉa, phân tích theo giá trị alpha. | 5 | — | So sánh F1 validation và số lá, xem ảnh hưởng của cắt tỉa tới quá khớp. |
| 3 | Đỗ Ngọc Tú | Chạy các cấu hình Random Forest và tổng hợp số liệu kiểm định chéo. | 5 | — | Đối chiếu cây với rừng 50, 100 và 300 cây trên tập phát triển. |
| 4 | Trần Đức Hiệp | Khóa cấu hình, đánh giá trên tập test và phân tích lỗi. | 4 | — | Tính ma trận nhầm lẫn, xác nhận 151/180 mẫu đúng và 29 mẫu sai. |
| 4 | Đỗ Ngọc Tú | So sánh các chỉ số và chuẩn bị phần giải thích lựa chọn mô hình. | 4 | — | Đối chiếu F1-macro, ROC-AUC và lý do chọn cây cắt tỉa 4 lá. |
| 5 | Trần Đức Hiệp | Kiểm tra quy tắc nhập liệu và cảnh báo ngoài miền. | 4 | — | Đối chiếu trường hợp sai hình học với trường hợp dữ liệu hợp lệ nhưng có cảnh báo OOD. |
| 5 | Đỗ Ngọc Tú | Tích hợp mô hình, kiểm tra luồng dự đoán đơn và CSV, chạy đối chiếu Python–Node.js. | 6 | — | Kiểm tra các màn hình demo và đối chiếu kết quả trên 3.192 ca. |
| 6 | Trần Đức Hiệp | Rà báo cáo và đối chiếu số liệu trong phần phân tích mô hình. | 4 | — | Soát ma trận nhầm lẫn, số liệu F1 và giới hạn của tập dữ liệu. |
| 6 | Đỗ Ngọc Tú | Hoàn thiện slide, chuẩn bị demo và đối chiếu kết quả kiểm thử. | 5 | — | Kiểm tra cổng 4000, bộ 28 kiểm thử và tài liệu ôn bảo vệ. |
| **Tổng** | **Hai thành viên** | | **52** | **—** | **Giờ dự kiến gồm 25 giờ của Hiệp và 27 giờ của Tú.** |

- [Model Card và số liệu đánh giá](https://github.com/Tudu2506/tuhib-raisin-project18/blob/main/docs/MODEL_CARD.md)
- [Kết quả kiểm thử trên Ubuntu và Windows](https://github.com/Tudu2506/tuhib-raisin-project18/actions/runs/52223158587)
- [Commit cập nhật slide, báo cáo Word và bộ câu hỏi](https://github.com/Tudu2506/tuhib-raisin-project18/commit/4df130bff6407161458d23caa0e9123cd1203519)
- [Kịch bản demo và ghi chú thuyết trình](https://github.com/Tudu2506/tuhib-raisin-project18/blob/main/docs/DEMO_SCRIPT_AND_SPEAKER_NOTES.md)

## 4. Tự đánh giá đóng góp cá nhân

> Bảng ghi nội dung tự kiểm tra theo phân công dự kiến ở mục 2. Tỷ lệ hoàn thành do từng thành viên xác nhận dựa trên các đầu việc đã thực hiện.

| Tiêu chí | Đỗ Ngọc Tú (`12424032`) | Trần Đức Hiệp (`12424010`) |
|---|---|---|
| Mức độ hoàn thành nhiệm vụ (%) | Chờ xác nhận tỷ lệ thực tế. | Chờ xác nhận tỷ lệ thực tế. |
| Chống rò rỉ và quy tắc chọn mô hình | Nội dung tự kiểm tra gồm nguồn mẫu demo và quy tắc chọn theo F1-macro CV. | Nội dung tự kiểm tra gồm chia 720/180 và khóa cấu hình trước khi mở test. |
| Chỉ số, ma trận nhầm lẫn và phân tích lỗi | Luyện phân biệt Accuracy, F1-macro và ROC-AUC khi so sánh cây với rừng. | Luyện đọc 151 dự đoán đúng, 29 dự đoán sai và giải thích một mẫu nhầm. |
| API, kiểm tra dữ liệu, OOD và parity Python–Node | Luyện giải thích luồng HTTP, mô hình JSON và 3.192 ca đối chiếu. | Luyện phân biệt dữ liệu sai trả 422 với dữ liệu ngoài miền trả 200 kèm cảnh báo. |
| Chữ ký / xác nhận | Chờ Đỗ Ngọc Tú xác nhận. | Chờ Trần Đức Hiệp xác nhận. |

## 5. Biên bản chạy tái lập trên máy vật lý sạch thứ hai

> Lần tái lập tự động đã đạt trên Ubuntu và Windows tại commit `1cd99e5`. Mỗi runner đã chạy đủ 575 lượt huấn luyện và khớp 7 phép so sánh. Bảng phía dưới ghi riêng ngày chạy, log và xác nhận trên máy vật lý do nhóm sử dụng. [Kết quả GitHub Actions](https://github.com/Tudu2506/tuhib-raisin-project18/actions/runs/52128756112)

| Mục kiểm tra | Kết quả đã có hoặc trạng thái xác nhận |
|---|---|
| Người thực hiện và ngày giờ | GitHub Actions là nguồn log tự động. Người thực hiện và ngày chạy trên máy vật lý thứ hai chưa được xác nhận. |
| Hệ điều hành, CPU và RAM | CI chạy trên Ubuntu và Windows. Cấu hình máy vật lý thứ hai chưa có biên bản. |
| Phiên bản Git, Node.js và Python | CI dùng Node.js 22.12.0 trên Ubuntu, 24.13.0 trên Windows và Python 3.12. Cấu hình workflow lưu trong [`verify.yml`](../.github/workflows/verify.yml). |
| Commit theo log | Tái lập đầy đủ ở `1cd99e5`. Kiểm thử bản cập nhật tiếp theo ở `4df130b`. |
| `npm ci` và `npm run build` | Đạt trong [lượt kiểm thử `4df130b`](https://github.com/Tudu2506/tuhib-raisin-project18/actions/runs/52252668093). |
| `npm run verify` | Đạt trên hai runner của lượt kiểm thử `4df130b`. |
| Tải và đối chiếu SHA-256 dữ liệu UCI | Workflow chạy kiểm tra nguồn và dữ liệu theo [manifest](../data/source_manifest.json). Hai job của lượt `4df130b` đều thành công. |
| `scripts/reproduce.py` (tái lập ML) | Đạt trong [lượt tái lập đầy đủ](https://github.com/Tudu2506/tuhib-raisin-project18/actions/runs/52128756112). |
| Mô hình và metric test | [Kết quả tái lập cô lập trên cùng máy](../reports/reproduction.json) ghi nhận 7/7 phép đối chiếu khớp, gồm mô hình phục vụ và metric test. |
| Nhận xét và chữ ký xác nhận | CI và tái lập cô lập đã có log. Biên bản máy vật lý thứ hai chờ log riêng và chữ ký trực tiếp của nhóm. |

## 6. Biên bản diễn tập

> Lịch diễn tập dự kiến tính từ phút bắt đầu. Nhóm dùng các mốc này để bấm giờ và ghi thời lượng thực tế.

| Nội dung | Kịch bản và thời lượng dự kiến |
|---|---|
| Ngày, máy sử dụng và người tham gia | Dự kiến trước buổi bảo vệ, trên máy dùng trình chiếu. Hai người dự kiến tham gia là Hiệp và Tú. Ngày và cấu hình máy chờ lần chạy thực tế. |
| Phần trình bày của Hiệp (slide 1–7) | **00:00–04:30**. Giới thiệu đề tài, dữ liệu, phương pháp và thí nghiệm cắt tỉa. |
| Phần trình bày của Tú (slide 8–12) | **04:30–13:30**, gồm kết quả test, kiểm chứng, demo và kết luận. |
| Demo trực tiếp | **07:00–12:30**, dự kiến **5 phút 30 giây**. |
| Tổng thời lượng | Dự kiến **13 phút 30 giây**. |
| Ca demo và điểm cần rà | Kiểm tra cổng 4000, dự đoán mẫu đơn, tải lô CSV, ca sai hình học trả 422 và ca OOD trả 200 kèm cảnh báo. Đối chiếu slide với kết quả 28/28 kiểm thử. |
| Kết quả diễn tập và chữ ký | Chờ nhóm ghi thời lượng đo được, vấn đề phát sinh và xác nhận sau buổi diễn tập. |
