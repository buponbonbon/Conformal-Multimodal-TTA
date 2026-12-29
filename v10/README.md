# ESWA V10 · bản phản biện

[PDF](../results/E406/main.pdf) · [LaTeX](../results/E406/source.zip) · [Tiêu chí trước chạy](GATES.md) · [Gói phản biện](../results/E407/review.zip)

Bài tập trung vào quyết định dừng chi và chứng nhận tối ưu. Giữ nguyên kết luận V9 về 2.089/3.888 ô ngân sách dương. Còn 1.799 ô mở. Năm hướng bổ sung áp dụng cho các bảng nhỏ có thể vét cạn. Các mức ngân sách lân cận dùng lại kế hoạch nên không xem từng ô là quan sát độc lập.

| Hướng | Kết quả và giới hạn |
|---|---|
| A · E399 | Khi thứ tự ảnh hưởng và giá tương thích trong bốn nhóm, đổi chỗ giảm bài toán một phán quyết về bốn độ dài prefix. Đúng 384/384 kể cả vô nghiệm. Không áp dụng cho mọi danh mục. Cận dự trữ kết hợp trần còn giữ 259 ca bất khả thi trên 7.632 ca. |
| B · E400 và E405 | Trừ lỗi phát hiện giữ mọi bảo đảm trong 26.112 ca nhất quán. Cấp lại hạn mức có 656 đảo chiều, tất cả thuộc nhóm r=0 vốn mâu thuẫn giả định khi phát hiện lỗi. Sau sửa, tối ưu lại 1.776 ô cho 548 giảm, 435 tăng. |
| C · E401 | Mô phỏng cây bằng hợp hành động cho điều kiện đủ để hai chính sách hòa. Chỉ 2/1.908 ô mới có lợi thế thích nghi. Không khẳng định công thức mới cho khoảng cách xấu nhất. |
| D · E402 và E404 | HiGHS và CP-SAT cùng khớp vét cạn ở 48 ca chính và 72 ca thăm dò. Hai solver dùng cùng mã hóa. Ba quy tắc chọn từng bước được chấm theo nhánh xấu nhất. Entropy dùng phân phối đều trên completion và trung bình đều hai đáp án mua, không phải tái lập một hệ Bayesian hoàn chỉnh. |
| E · E403 | 204 lượt cập nhật. Trung vị giảm 54,13% khi đã lưu số lỗi, chưa gồm tạo cache. Kiểm tra 120 gói khác, phát hiện mọi sửa đổi thử nghiệm. Đây là thời gian cục bộ, chưa đo người dùng. |

## Rà soát novelty

Xem [E399](../results/E399/screen.json), [V8](../v8/README.md), [V9](../v9/README.md). Crossref trả 429 cho một truy vấn. Các kết quả về noisy decision trees và locally budgeted uncertainty cho thấy chồng chéo về khung chung. Không dùng metadata để kết luận không có thuật toán tương đương. Lập luận hoán đổi, mô phỏng cây và điều kiện hóa là kỹ thuật quen thuộc. Phần cần thẩm định là điều kiện áp dụng cho AUROC, tiền mua, lỗi lồng nhau và cận dự trữ. Chưa xác minh toàn văn Goyal và Satoh–Uno. Không tuyên bố ưu tiên. Cần chuyên gia ngoài đánh giá và tác giả xác nhận thông tin nộp bài.

## Tái lập

Giải nén source.zip và chạy latexmk -pdf main.tex. Dùng Python với NumPy, SciPy, pandas, g++ và OR-Tools 9.12.4544 cho D. Chạy từ gốc Git, theo AGENTS.md cấp ID mới và thư mục results/E<ID>. Thứ tự script exchange.py, repair.py, tree.py, compare10.py, system10.py, secondary.py, reopt.py với tham số ID. Không bật Python -O. Mã V10 dùng các thư viện V3, V7, V8, V9 và ví dụ E386. Gói phản biện gồm nguồn LaTeX, số liệu và mã V10. Mã phụ thuộc đầy đủ nằm trong nhánh eswa/frontier-v10. Web V9 chưa xử lý tự động nhãn bị sửa. Các thử nghiệm này chạy ngoại tuyến.
