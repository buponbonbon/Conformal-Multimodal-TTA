# V6 · a19eb1b
A. Gốc E334, 4.543/4.752. Mục tiêu ≥4.705 ô có L=U. Kiểm chứng mọi cải thiện và đơn điệu, không coi solver là chứng minh. Tách riêng độ đầy đủ lý thuyết và giới hạn thời gian thực nghiệm.
B. Trên các panel nhỏ, mọi nhóm tối tiểu phải có ngân sách đầu tiên khả thi, chứng cứ bất khả thi trước đó, witness khi bỏ từng thành viên và khớp oracle. Không gọi nhóm tối tiểu là nhóm nhỏ nhất.
C. Đưa ra phân cấp lồng nhau, ví dụ nghiêm ngặt, chứng minh hội tụ và so với vét cạn. Không nhận mới cho hitting set, MUS, secant hay branch-and-bound.
D. 40 panel ngẫu nhiên seed 341, n=7, m=4 có đồng hạng, giá hàng 1–4, lỗi xác nhận 0–2. So mọi tập hàng với oracle cặp dương âm trực tiếp. Kiểm tất cả ngân sách và nhóm. Không chấp nhận sai khác. Đánh giá bổ sung trên dữ liệu phát triển. Chỉ giữ kết quả đạt theo phạm vi. Đối chiếu nguồn song song, phân biệt metadata và toàn văn. Chưa xác nhận quyền ưu tiên.

E357 bổ sung trước thử. Oracle đường bao cho một tập hàng cố định phải khớp cực trị và trả completion đạt cực trị trên toàn bộ 40 panel E343, mọi tập và mọi e từ 0 đến số hàng thấy. Kiểm thêm 36 panel thật với e=0,1,10,100,716 so E356. Không nhận lợi ích tốc độ nếu không có kiểm tra riêng. E358 so thời gian với net shift cùng đầu vào, một luồng, chỉ báo theo e.

E359 trước khi chạy. Dùng lại 10 bảng E331 cho chính sách mới, không coi là holdout mới. 4 thứ tự LP mỗi nhánh, không dùng anchor, ngân sách chẵn 0–64, e=1,2,4. Bootstrap 10000 theo bảng, seed 359. Chỉ giữ claim tăng nếu cận dưới dương mọi e. E360 kiểm bản biên dịch với cùng ngưỡng đúng tuyệt đối như E358, chỉ nhận tốc độ ở mức e có trung vị thấp hơn bản net.
