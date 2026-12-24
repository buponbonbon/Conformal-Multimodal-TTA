# Lộ trình quyết định AUROC sau E020

## A1 · Khóa trước E021

Đầu ra mới là khoảng chính xác của chênh AUROC trung bình có hướng trên mọi nhóm người đọc và mọi cách sửa tối đa k nhãn chưa xác minh. So với hai đường cơ sở là chỉ dùng nhóm đầy đủ và lấy hiệu hai khoảng AUROC riêng (có thể chọn hai bộ nhãn trái nhau). Đầu ra phải có nhân chứng đạt hai đầu mút, cập nhật được sau khi xác minh ca. Không dùng số ca tiết kiệm E018 làm kết quả mới.

- Franken và VanDyke là dữ liệu phát triển ghép cặp. Soh là bộ bổ sung, so hai nhóm AU và SG, giữ các ca đủ điểm của mọi người, báo số loại. Bỏ từng người trong nhóm tương ứng và giữ nguyên nhóm còn lại. Không sử dụng Kundel vì thiết kế khác. Định hướng theo dấu chênh toàn nhóm ban đầu và cố định khi sửa nhãn. Chỉ phân tích độ nhạy hồi cứu.
- k=2 duy nhất. Ngưỡng chính 0,01 AUROC chỉ để thử quyết định, chưa có cơ sở lâm sàng. Ngưỡng 0 mô tả phụ. Tính trên toàn nhóm và từng lần bỏ một người. Kiểm tra lúc đầu, sau khi khóa ca đầu đúng và sau khi sửa ca đầu. Không chọn ca theo kết quả.
- Kỹ thuật đạt nếu sai số tuyệt đối hai cực trị ≤1e−10, mọi nhân chứng đúng, không có chứng nhận sai ở cả 9 trạng thái khi so vét cạn bằng đếm so cặp. Đo thời gian lõi JS trên máy này, mục tiêu <1 giây mỗi trạng thái. Không suy rộng sang thiết bị khác.
- Ứng dụng thăm dò đạt nếu ở trạng thái đầu, khoảng chung hẹp hơn ≥20% so với hiệu khoảng riêng ở ít nhất 2/3 bộ và có ít nhất một bộ đổi quyết định tại 0,01 so với một đối chứng. Hẹp hơn tính bằng 1−độ rộng chung/độ rộng đối chứng. Báo riêng Soh. Không đổi ngưỡng hậu nghiệm.

## A2 · Bản web ngoại tuyến

Mở HTML cục bộ, nạp dữ liệu giả lập và tệp JSON, hiển thị khoảng và nhân chứng, khóa hoặc sửa nhãn, hoàn tác và xuất báo cáo. Phải chặn đầu vào thiếu điểm, nhóm thiếu người, ngân sách làm rỗng lớp và sửa vượt trần. Kiểm Chromium hai chiều rộng 390/1280, không tràn ngang, không yêu cầu mạng, không lỗi JS. Không đưa dữ liệu bệnh nhân lên Git.

## A3 · Điều kiện để đổi quyết định chọn đề tài

Cần đồng thời rà soát toàn văn về extrema of paired AUC under label uncertainty, partial identification, imperfect reference, ROC sensitivity analysis và MRMC, phản biện chứng minh độc lập, so sánh với đối chứng mạnh dùng chung nhãn, xác nhận ngoài trên ≥2 nghiên cứu có nhãn tái thẩm định và ngưỡng do chuyên gia đặt trước. Đánh giá workflow bằng thử nghiệm có người dùng, tiêu chí đề xuất giảm ≥20% thời gian trung vị với CI ghép cặp 95% có cận dưới >0 và không tăng chứng nhận sai. Không coi giao diện hoặc độ hẹp so với khoảng riêng là bằng chứng vượt SOTA. Dừng dò trên cùng mẫu khi hết tiêu chí, giữ cả kết quả âm.

## A2b · E025 khóa trước chạy, thăm dò sau E021

Mục tiêu là chọn một ca sao cho độ rộng lớn nhất sau hai kết quả thẩm định là nhỏ nhất. k=2, trạng thái đầu ba bộ A1. Chỉ xét hiệu đối xứng của hai nhân chứng cực trị. So với duyệt mọi ca và cả hai kết quả bằng cùng lõi đã kiểm A1. Yêu cầu sai số giá trị ≤1e−10, ≤2k ứng viên, không tăng độ rộng. Đối chứng chọn ca có |chênh hạng trung bình| lớn nhất toàn nhóm, phá hòa theo chỉ số nhỏ. Tín hiệu thực hành nếu giảm thêm ≥5 điểm phần trăm độ rộng ban đầu ở ≥2/3 bộ so với đối chứng. Không thay tiêu chí A1. Kiểm lại giao diện ngoại tuyến A2 sau tích hợp.
