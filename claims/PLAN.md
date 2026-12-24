# Ba lượt sau E033 · Kiểm toán ưu thế AUROC

## E034 · Độ mong manh trên điểm mô hình công khai

Khóa sau khi xem mô tả, cấu trúc và số lớp, đã thấy một số thống kê và nhận định DeLong trong README nguồn. Đây là phân tích thứ cấp thăm dò, không phải xác nhận mù. Dùng cả ba CNN có cùng cột xác suất nội bộ trong [snapshot](https://github.com/xulinpan/cxr-densenet121/tree/61e12a6c6e6ce6372f29c8cfb2b0d5b8ee4b48a8). Ghép theo path (chuẩn hóa dấu phân cách và tên tệp duy nhất) cho Kermany, patientId trên RSNA. Kiểm đủ 502 và 26684 dòng. Không gộp kết quả. RSNA target_any chính, clean là tập con mô tả. Kermany là nhãn pneumonia, RSNA là lung opacity. Không tuyên bố tái huấn luyện, tính độc lập theo bệnh nhân, nhãn sai thực hay cùng định nghĩa bệnh.

So ba cặp từng bộ, cố định hướng theo chênh quan sát. Tính số đổi nhãn ít nhất đưa Δ xuống ≤0,01 (chính), ≤0, và <0. Giữ hai lớp. Riêng nếu có thể mất lớp phải báo không xác định ở ngưỡng đó. Đối chiếu nhân chứng bằng đếm cặp qua tìm kiếm nhị phân, kiểm tối thiểu trên 100 bài n=8 điểm hòa seed 3401 bằng vét cạn. Tín hiệu nếu mỗi bộ chính có ít nhất một cặp Δ>0,01 có thể mất mức này với ≤1% số dòng. Tỷ lệ 1% chỉ là kịch bản độ nhạy. Không diễn giải thành tỷ lệ kết luận sai. Không điều chỉnh theo kết quả.

## E035 · Khi chính nhãn hội chẩn cũng có thể sai

Xét một tuyên bố B−A>δ, δ=0,01, điểm đóng băng. Mọi nhãn chưa kiểm tùy ý, tối đa r nhãn đã kiểm có thể sai. Tìm chính xác biên xấu nhất, nhân chứng, số ca tối thiểu buộc phải kiểm thêm để có cơ hội loại kịch bản đó dù kết quả đọc thuận lợi nhất. Kiểm trên 100 bộ 8 ca seed 3501, 3 trạng thái khóa mỗi bộ, r=0,1,2. Đối chứng vét cạn cả trạng thái thiếu lớp. Phải khớp biên nguyên, nhân chứng và cận không được vượt số truy vấn có thể thành công. Kiểm r=0,1,2,5 trên tất cả cặp E034 sau khi coi nhãn hiện có là đã rà soát, chỉ để kiểm chéo. Không gọi đó là hội chẩn thật. Trên NIH E028 xét B so với A toàn nhóm bằng công thức hạng trung bình riêng, 6 nhóm như E028, r=0,1,2,5 sau khi xem toàn bộ nhãn đích. Không tinh chỉnh.

## E036 · Web xuất và kiểm lại bằng chứng

Ứng dụng ngoại tuyến cho từng cặp mô hình, nhập JSON, hiển thị kịch bản bất lợi và số lần kiểm cần thiết tối thiểu, gợi ý ca từ kịch bản, cập nhật sau xác minh, xuất nhật ký và tái kiểm từ đầu trên cùng dữ liệu. Chặn nhầm nguồn, sửa kết quả, thiếu lớp, lỗi đầu vào. Kiểm thử Chromium ở 390 và 1280 px, ngoại tuyến, không tràn ngang, nhập/xuất, phát hiện sửa tệp và hoàn tác. Đối chiếu web với kết quả E034 trên bộ chính. Chứng nhận chỉ trên mẫu với giả định đã nêu. A3 người thật, phản biện và ngoại kiểm vẫn là cổng riêng.
