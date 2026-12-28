# ESWA v5 · 125463c
Giữ v1–4. Git riêng từng lần kể cả lỗi. Dữ liệu phát triển đã xem. Không đưa dữ liệu gốc lên Git.
1. Frontier 4752 ô E321/E322. Đóng ≥4515, đơn điệu, không rộng hơn, mọi thay đổi có chứng cứ số nguyên hoặc quét witness. Nếu hụt chỉ nhận cải thiện từng ô đã kiểm, HOLD mục tiêu tổng.
2. Chứng minh bao hàm và ví dụ nghiêm ngặt xuất phát từ rank hợp lệ, kiểm vét cạn. Không nhận quyền ưu tiên cho secant tổng quát.
3. Khóa trước mã và thứ tự 10 nguồn chưa dùng, báo cả lỗi, cùng máy một luồng, cùng thời gian và bộ nhớ, đối chứng LP không secant và MILP có cuts. Báo mọi timeout, CI bootstrap nguồn, chỉ tuyên bố vượt khi cận dưới 95% >0 và bằng chứng xác minh. Tách kiểm chứng tính đúng khỏi hiệu năng.
4. Hai trình kiểm độc lập Python và JS, 100000 ca chứng thư sai khác nhau, không nhận sai, kiểm dương, DB/API/web kiểm lại cùng nội dung sau restart. Chỉ chạy cục bộ.
5. Đối chiếu toàn văn và bảng định lý, phân biệt phần chưa đọc. Không tự xác nhận ưu tiên, nghiệm thu người dùng, thẩm định ngoài, TLS hoặc quản trị khóa thực tế. Không nộp bài.

E331 trước tải. Rdatasets theo danh sách external.py, 10 bảng đầu đọc được, n≥112, test phân tầng 64 hàng, 4 cặp rừng cây, 32 mức chẵn 0–62. Chỉ đo số mức loại được cả nhóm, không so trọn frontier. Cùng một CPU, BLAS một luồng, trần bộ nhớ 4 GiB, chỉ nhận kết quả hoàn thành trong 250 ms gồm replay nếu có, luân phiên thứ tự. MILP HiGHS mặc định trên cover, không nhận trạng thái solver làm chứng thư. Bootstrap 10000 lần theo nguồn seed 331. Báo timeout và CI hai đối chiếu. Không dùng cho quyết định về cá nhân.
