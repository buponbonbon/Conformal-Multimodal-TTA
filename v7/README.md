# V7 · Mua thêm hay kiểm lại nhãn?

[Tiêu chí trước chạy](GATES.md) · [Bản thảo](../results/E378/main.pdf) · [Hình tóm tắt](../results/E377/graphical-abstract.pdf) · [Highlights](paper/highlights.txt) · [Nhật ký](../EXPERIMENTS.md)

## Biên bản nghiệm thu

| Hạng mục | Bằng chứng | Quyết định |
|---|---|---|
| Mô hình, đơn điệu, trần và phản ví dụ | E368, E376. 24.576 phương án, 196.608 cực trị, 7.092 ô, không sai khác. 120 ô phối hợp thắng nghiêm ngặt. | Đạt trong mô hình một vòng. |
| 18 nguồn, 36 panel, 756 ô | E369. So với hai đầu mút, cận dưới CI theo nguồn 0,28 / 0,44 / 0,33. | Đạt riêng đối chứng lồng nhau. |
| Cân bằng năm đề xuất mỗi bên | E370. Chênh lệch tổng +1 / −5 / +8. CI theo nguồn chứa 0 ở hai mức đầu. | HOLD ưu thế tổng quát. Không chọn làm mặc định cho bảng lớn. |
| Giá và sai sót khi kiểm lại | E371. Xác minh lại 756 phương án. Khi thêm một lỗi ở nhóm đã kiểm, tổng còn 1.301 / 642 / 373. | Đạt kiểm tra độ nhạy. Chưa tối ưu lại theo mô hình hai loại lỗi. |
| Chuyển miền | E372. 63/63 khớp, có cả thất bại lẫn thành công. | Đạt mô phỏng, chưa đo chi phí thực. |
| Web | E374 lỗi import được giữ trong lịch sử. E374b khớp 26.004 ô và từ chối 120 biến thể. E375 và E380 kiểm Chromium, xuất, lưu và đọc lại. | Đạt cục bộ. |
| Lịch sử và toàn vẹn | E380. 105 sự kiện trên 2 trang, 4 lần phục hồi. Từ chối 16/16 tổ hợp sửa actor, xóa đuôi, thay chữ ký hoặc nội dung với đọc, ghi, liệt kê, mở lại. | Đạt bộ thử. Kiểm toàn bộ lịch sử có chi phí tăng theo quy mô. |
| Bản thảo | E377–378. PDF 5 trang, 9 tham chiếu, 4 highlights, hai hình. Đã xem bố cục. | Đạt bản nghiên cứu ngắn. Chưa phản biện ngoài hoặc nộp bài. |
| Tái lập | E379. Xuất Git từ 315e376, đối chiếu 9 lần chạy và văn bản PDF. E380 kiểm lại web sau thay đổi SQLite. | Đạt với cache E244 đã kiểm SHA. Không tái huấn luyện hay tải lại nguồn ngoài trong E379. |

## Phản biện nội bộ và chồng chéo

- [ActiveLab](https://arxiv.org/abs/2301.11856) đã xét lấy nhãn mới và gán lại. [Bernhardt và cộng sự](https://doi.org/10.1038/s41467-022-28818-3) đã xét làm sạch theo nguồn lực. Cả hai được đưa vào [thư mục tài liệu](paper/actions.bib). [E373](../results/E373/screen.json) là rà soát có mục tiêu, gồm cả truy vấn lỗi.
- [Đối chiếu V6](../v6/OVERLAP.md) vẫn áp dụng về hitting set, giải thích tối tiểu, xếp hạng và oracle. Trọng tâm V7 là điều kiện phủ phụ thuộc loại bằng chứng cho nhiều so sánh AUROC, trần chính xác và ví dụ vi phạm tính dưới mô-đun. Chưa xác nhận ưu tiên do còn thiếu toàn văn Goyal và Satoh–Uno.
- Phản biện mạnh nhất là lợi thế do số đề xuất. E370 giữ nguyên kết quả âm. Để mở lại cần một đối chứng cân bằng trên nguồn mới, định trước chiến lược và cận dưới CI dương tại cả ba mức. Tổng theo ngân sách đếm lại cùng phán quyết, không phải số ca độc lập.
- Người chọn đã biết archive. Muốn tuyên bố tiết kiệm thực phải thử chính sách mù nhãn chưa mua, ghi cả lần chuyên gia sửa kết quả và đo thời gian cùng chi phí. Không dùng giá giả để suy ra lợi ích tài chính. Chưa có đánh giá độc giả, chuyên gia hoặc ưu thế lâm sàng.

## Chạy ứng dụng

Dùng Python với NumPy, SciPy, FastAPI, Uvicorn và cryptography hỗ trợ public_bytes_raw. Từ gốc dự án, đặt AUDIT_KEY là khóa ngẫu nhiên 32 byte dạng 64 ký tự hex, AUDIT_TOKEN là bí mật độc lập ít nhất 32 ký tự. Giữ khóa trong kho bí mật, không đưa vào Git. Tạo thư mục riêng quyền 0700 và chạy:

    python v7/api.py /duong-dan-rieng/audit.sqlite

Mở http://127.0.0.1:8737 trên máy chạy dịch vụ. Tính thử tại trình duyệt không cần token. Chỉ nhập dữ liệu được phép. Tối đa 12 hàng, 10 cặp, giá 1–20. Ví dụ ở [E368](../results/E368/example.json). Nhãn kiểm lại được giả định khớp, nếu có sửa phải tạo đầu vào mới.

REST dùng Authorization Bearer. POST /api/v7/plans nhận JSON xuất từ web gồm input và frontier. Lưu head trả về ở nơi độc lập sau mỗi lần ghi. GET /api/v7/events?after=0 trả tối đa 100 sự kiện, dùng seq cuối để tiếp tục. GET /api/v7/plans/{id} trả gói để tính lại. Khởi động lại cần AUDIT_PIN đúng bằng head mới nhất của phiên bản được phục hồi, cùng AUDIT_KEY. Với cơ sở mới chưa có sự kiện, head là 64 số 0. Dùng Store.backup với đích chưa tồn tại và lưu checkpoint cùng phiên bản ở nơi riêng. Không bỏ qua lỗi checkpoint.

Một người dùng, một tiến trình ghi. AES-GCM bảo vệ nội dung gói. Metadata SQLite vẫn đọc được. Ed25519 xác thực chuỗi sự kiện. Gói JSON xuất ra là bản rõ. Không dùng cho máy chủ công cộng. Kiểm tra lịch sử không chứng minh dữ liệu gốc đúng.

## Tái lập

Chạy từ gốc theo quy ước ghi ID mới trong AGENTS.md. v7/replay.py xuất mã từ HEAD, dùng /tmp/scores244 theo v3/data.py và so sánh với kết quả đã lưu. Cần g++, Node, Chromium, Playwright, latexmk, pdftotext, matplotlib, pandas và các phụ thuộc Python của V3–6. Đặt OPENBLAS_NUM_THREADS=1 và OMP_NUM_THREADS=1. v7/history.py kiểm riêng thay đổi E380. v7/cases.py cần scikit-learn và mạng tới UCI. Các mã băm nguồn ca nằm trong results/E372/log.txt.
