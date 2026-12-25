# Neurocomputing · tiêu chí trước E116
Quyết định đầu tư thử nghiệm, không dự đoán chấp nhận.
1. Trên 1.000 journal-article Crossref năm 2025 (đã tra 2.711).
2. Sàng lọc 30–50 DOI Neurocomputing từ 2024 đến ngày tra cứu theo chủ đề. Ít nhất 3 bài liên quan đánh giá, phát hiện lỗi nhãn hoặc độ tin cậy (ngoài huấn luyện chống nhiễu đơn thuần). Phân biệt tiêu đề với bằng chứng toàn văn.
3. Không thấy bài trùng cả chọn tập kiểm tra tối thiểu, nhãn chưa kiểm tra tự do và bảo đảm đồng thời AUROC + Fβ trong mẫu và đối chứng ngoài tạp chí. Nếu có ứng viên mơ hồ phải đọc thêm trước khi qua. Không suy ra ưu tiên toàn cầu.
4. Có thể kiểm định trên ≥2 tập với ≥2 kiến trúc mạng, đối chứng cùng ngân sách và kiểm chứng độc lập. Nếu đạt 1–4 chạy thử. Chỉ cân nhắc nộp sau xác minh JCR, SCIE, phí, đối chiếu toàn văn bài gần nhất, kiểm định ngoài mẫu và hoàn thiện bản thảo.

E118 · Pilot trước khi chạy. Breast cancer (malignant), wine (class 1), digits (odd), 3 split stratified 30% test seeds 11801–3. MLP (32,16) chống MLP (8) và cây sâu 2. Hướng cố định, r=0,1, biên >0,01 và beta 0,5–2, ngưỡng 0,5. 36 ô phụ thuộc. Giới hạn 3000 test solver mỗi ô. Kiểm lại từng tập trả về với oracle theo số dương và hai đầu mút, đối chứng top |B−A| và 20 hoán vị đều cùng ngân sách. So thêm hợp hai kế hoạch riêng. Điều kiện tiến tới kiểm định ngoài mẫu gồm 0 lỗi, ≥90% ô có kết luận tối ưu hoặc bất khả thi, ≥2 nguồn có nghiệm và vượt top disagreement trên ≥2 nguồn. Báo riêng mạng đối mạng. Không lấy việc vượt heuristic làm bằng chứng vượt SOTA.

E119 · Chẩn đoán lại cùng 36 ô bằng metric/boxes.cpp từ đầu, 400000 nút cho mỗi bài toán, giữ tiêu chí E118, không gộp thành mẫu mới. Chỉ đóng khoảng nếu tái lập được trạng thái khả thi và kiểm tra độc lập.

E120 · Chống chọn nghiệm có lợi bằng mode 3 của E107, tìm hợp nhỏ nhất trong mọi nghiệm tối thiểu riêng. Chạy lại 36 ô và kiểm tra chuyển giao trên Australian Credit và German Credit numeric UCI, giữ nguyên seed, mô hình, chuẩn hóa và margin. Y positive = 1 Australian, 2 German. Chỉ dùng làm benchmark hồi cứu. Điều kiện tiếp tục theo trục mạng neural gồm không lỗi kiểm tra, ≥90% kết luận, ≥1 ca MLP với MLP khả thi trên mỗi nguồn mới và ≥5% giảm tổng so hợp tốt nhất trên nguồn mới. Nếu mẫu khả thi rỗng, mức giảm không xác định. Báo riêng cả hai.
