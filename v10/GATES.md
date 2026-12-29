# V10 · khóa trước thử nghiệm, gốc 9da276b

Bảo toàn V9. Chỉ giữ kết quả đạt đúng tiêu chí, ghi từng lượt kể cả lỗi. Dùng chung 24 panel tổng hợp seed 399, n=8, m=4, điểm nguyên 0–4, nhãn và trạng thái ban đầu nhị phân ngẫu nhiên, giá 1–4. e=1,2 và r=0,1. Kiểm mọi ngân sách nguyên. Không dùng tỷ lệ này để suy rộng dữ liệu thật.

- A E399. Kiểm định lý đổi chỗ cho một phán quyết khi giá đồng nhất theo nhóm hành động và nhãn. So chi phí tối thiểu theo bốn prefix với vét cạn cả PASS/FAIL, kể cả vô nghiệm. Đo độ lỏng cận dự trữ V9 khi giá không đều, không được loại nghiệm đúng. Rà tài liệu song song.
- B E400. Cho xác minh sửa nhãn. So tái tính gia tăng với duyệt mọi completion ở mọi kế hoạch có review, lật lần lượt từng nhãn đã kiểm. Kiểm riêng mô hình trừ lỗi đã phát hiện và mô hình cấp lại hạn mức. Không sai cực trị, không mất bảo đảm khi chỉ thu hẹp tập completion. Ghi ca thất bại khi đổi giả định.
- C E401. Đo khoảng cách minimax thích nghi và tĩnh, kiểm cận ngân sách mô phỏng bằng hợp các nhánh, chứng minh điều kiện hòa. So với lời giải V8 trên mọi ngân sách. Xác nhận cả hai ví dụ thắng E386.
- D E402. So MILP HiGHS và CP-SAT với vét cạn cùng thông tin hồi cứu, ít nhất 24 panel tại 1/3 và 2/3 tổng giá, e=2,r=1. Thêm greedy bảo thủ, giá trị thông tin một bước theo prior độc lập Bernoulli 1/2 và chọn theo giảm entropy hậu nghiệm, so minimax khi mù nhãn. Phải giải tối ưu 100% ca chính xác, không vượt ngân sách, không vượt minimax theo nhánh xấu nhất. Không nhận thắng chính sách bằng dữ liệu tổng hợp.
- E E403. Đo median/p95 theo đồng hồ đơn điệu, ít nhất 100 ca, kiểm phát hiện chứng thư sai, tái tối ưu và chi phí kiểm lại. Chỉ nhận tăng tốc nếu giảm median >=30% với cùng kết quả. Đánh giá máy, không suy diễn human study.
- Tái lập từ Git, bản thảo và kiểm nguồn. Không suy diễn quyền ưu tiên, không gửi ra ngoài.

E404–405 kiểm bổ sung thăm dò sau khi E402 chỉ đạt tổng minimax 3. E404 seed 404, 24 bảng mới như E399, e=1,r=0, ngân sách 1/2,3/4 và toàn bộ. Đối chiếu thêm cả hai solver, giữ mọi ca. E405 tái tối ưu sau sửa với giá đã chi không hoàn lại, 24 bảng E399. Kiểm mọi hàng đã thấy làm lần xác minh đầu tiên, e=1,r=0, cấp lại hạn mức. So mặt nạ cập nhật với mọi kế hoạch tính mới, định lượng thay đổi đường ngân sách. Mọi sai khác số học đều loại.
