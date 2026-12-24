# Kiểm toán AUROC sau phản biện · E046–E056

[PDF](../paper/main.pdf) · [Phụ lục](../paper/supplementary.pdf) · [Web offline](RateAudit.html) · [Kiểm tra trùng lặp](../results/E053/review.md)

**Quyết định đề xuất** Giữ câu hỏi về ngân sách khả thi khi trần sai số phụ thuộc khối lượng kiểm. Chưa nộp JBHI. Chưa xác lập quyền ưu tiên hay hiệu quả thực hành. Bằng chứng hiện tại phù hợp hơn với bài phương pháp đánh giá, có thể cân nhắc Journal of Biomedical Informatics sau phản biện độc lập. Không suy ra tỉ lệ chấp nhận.

## Diễn giải

Cố định nhãn trả lời bằng nhãn lịch sử. Mỗi ảnh chưa xem có thể nhận bất kỳ nhãn nào. Để kết luận, cả hai chênh lệch AUROC phải lớn hơn 0,01 trên mọi cách gán hợp lệ. Tại k ảnh đã kiểm, cho phép tối đa floor(k × tỷ lệ) lỗi. Trên RSNA 26.684 ảnh, các mức trong bảng là giả định độ nhạy.

| Tỷ lệ | Cận dưới | Kế hoạch đủ | Lỗi cho phép trên kế hoạch |
|---|---:|---:|---:|
|0,10%|12.454|12.889|12|
|0,50%|12.635|13.531|67|
|1,00%|13.266|14.688|146|
|1,50%|14.023|16.906|253|
|1,55%|14.107|17.546|271|
|1,60–1,90% bước 0,05 điểm %|Chưa khép khoảng|Chưa rõ|–|
|Từ 1,95%|Loại mọi kích thước|–|–|

Ở 1,55%, đọc hết cho phép 413 lỗi, vượt điểm gãy 286. Chính quy tắc trần lỗi thay đổi gây đảo chiều. Không suy ra nên dừng đọc phim sớm. Với cùng trần tuyệt đối, thêm nhãn phù hợp chỉ thu hẹp tập bất định. Kermany bị loại ở 1%. Chưa đo trần lỗi thực tế của chuyên gia. Không so tiết kiệm giữa các trần khác nhau như thể cùng một nhiệm vụ.

- [E046](../results/E046/summary.json) cùng [E048](../results/E048/summary.json) phân biệt ảnh và bệnh nhân. [E047](../results/E047/summary.json) có bốn lần hết thời gian, không tuyên bố nghiệm tối ưu.
- [E049](../results/E049/summary.json) và [E054](../results/E054/summary.json) đo sai số ước lượng điểm trên một bảng. Hai cách lấy mẫu không cho phép so sánh tại cùng mức rủi ro. E054 có ViT và Swin, không xác nhận huấn luyện hoặc độc lập. [E050](../results/E050/summary.json) và [E051](../results/E051/summary.json) có cả kết quả âm.
- [E052](../results/E052/summary.json) kiểm giao diện. [E055](../results/E055/summary.json) và [E056](../results/E056/summary.json) lưu cận và kiểm chéo. Giá trị bp bằng 100 là 1%. Mở RateAudit.html ngoại tuyến, nạp JSON gồm y, B, A, C cùng thứ tự, bấm Kiểm tra. JSON xuất có ratePlan.cases đánh số từ 1 khi tìm được kế hoạch. Cận và danh sách theo tỷ lệ tách khỏi chức năng nhật ký r=1. Tránh chia sẻ nhật ký ca. Trình duyệt có thể tạm ngừng phản hồi khi tính bảng lớn.

## Tái lập

Dùng checkout riêng. Xem nguồn và commit dữ liệu ở S7.1. Đặt các file khớp claims/inputs.sha256 trong /tmp/cxr34 và hai thư mục NIH tại /tmp/nih28. Cần Python 3 với NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, Playwright, Chromium /usr/bin/chromium và Node. Các script từ chối ghi đè thư mục kết quả, nên chuyển các thư mục kết quả cũ E046–052 và E054–056 ra ngoài checkout tái lập trước khi chạy. Đăng ký ID mới theo AGENTS.md cho các thí nghiệm mới.

Từ thư mục gốc chạy bash stress/run.sh, sau đó python stress/extended.py (cần GitHub, đối chiếu SHA256 với E054), python stress/price.py và python stress/validate.py. E053 là thẩm định tài liệu thủ công. HiGHS có giới hạn thời gian nên cận số có thể khác theo máy. E054 dùng quy tắc mở rộng đơn giản. E055 tìm lại từ đầu bằng trọng số. E056 dùng tổng trọng số bằng nhau. Các đánh giá sau E045 đều thăm dò, chưa có xác nhận tiến cứu.
