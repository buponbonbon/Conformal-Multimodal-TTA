# E016 · Số ảnh có làm sai xác suất phát hiện melanoma khi gộp theo bệnh nhân?

Đích dự báo là có ít nhất một ảnh mang nhãn melanoma trong bộ ảnh đã thu thập của một người. Người bệnh có thể được chụp nhiều ảnh do quy trình khám, vị trí tổn thương hoặc chỉ định lâm sàng. Vì vậy dữ liệu này không ước lượng được nguy cơ trong dân số hay hiệu quả của chụp thêm ảnh.

## Thử nghiệm

Dùng [hai CSV train_set và val_set](https://github.com/olavosamp/kaggle_isic_2020/tree/d4680251997b65987f25d66a6d1d8aec1e71adaa/csv) của [E008](../G3.md). Mã kiểm tra SHA-256, tách biệt ID bệnh nhân và tên ảnh. Val từng được kiểm kê nên đây là thử nghiệm thăm dò. Lệnh gốc là `OPENBLAS_NUM_THREADS=1 python candidate2/pilot.py /tmp/g3meta`. Mã chặn ghi đè. Trước lần tái lập, đăng ký ID mới trong EXPERIMENTS.md và đổi thư mục đầu ra theo ID.

Mô hình logistic mỗi ảnh chỉ dùng metadata. Tuổi thiếu được điền trung vị, tuổi được chuẩn hóa, giới và vị trí được mã hóa one-hot trong từng fold. Dự báo ngoài fold ở train dùng để học mô hình gộp. Với xác suất ảnh pᵢ, đặt hᵢ = −log(1−pᵢ), H = Σhᵢ và n là số ảnh. Noisy-OR thô cho 1−exp(−H) theo giả định độc lập có điều kiện. Hiệu chỉnh bằng hồi quy logistic trên log H. Phương án thử thêm log n. Mean và max dùng log trung bình và log cực đại của hᵢ, cũng được hiệu chỉnh. CI percentile lấy mẫu lại cặp sai số theo người trên val, có điều kiện trên mô hình đã fit, chưa bao gồm biến thiên huấn luyện.

## Quyết định

[Điểm chi tiết](E016/summary.json) cho thấy lợi ích so với noisy-OR thô. Sau hiệu chỉnh, CI chính qua 0. Hơn nữa log H = log(H/n) + log n, nên phương án này chỉ là đổi biến từ trung bình và số ảnh với cách phạt L2 khác. Không đủ cơ sở cho đóng góp thuật toán mới. Dừng ở pilot. Nếu xét lại câu hỏi về chính sách thu nhận ảnh, cần cohort độc lập, điểm từ ảnh thật, quy trình chụp đã biết và đích lâm sàng được xác minh độc lập với số ảnh. Cần đối chiếu tài liệu về multiple-instance learning, informative cluster size và calibration trước khi kết luận novelty.
