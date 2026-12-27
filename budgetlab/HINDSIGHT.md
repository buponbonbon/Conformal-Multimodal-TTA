# How Many AUROC Decisions Could the Same Budget Have Certified?

**GO nghiên cứu phương pháp, chưa nộp ESWA.** Đối tượng sử dụng là nhóm đánh giá đã có nhãn đầy đủ từ một đợt trước. Họ phát lại từng chính sách chỉ cho phép đọc b nhãn, so với số phán quyết tối đa có thể chứng nhận nếu biết trước nhãn để chọn tập b dòng. Mọi kết luận sau lựa chọn chỉ dựa vào nhãn của tập đó. Chênh lệch bao gồm lợi thế thông tin của người biết trước đáp án. Không suy ra số tiền có thể tiết kiệm khi mua nhãn.

## Kết quả và quyết định

E218–220, trên 10 nguồn nhị phân, chính sách cân bằng rủi ro cho 2,54 kết luận trên 5 so với 2,56 của ưu tiên cặp dễ nhất. Dừng tuyên bố cải thiện chọn mẫu trực tuyến. [Giao thức](PORTFOLIO.md). CSV E218 bị lồng hàng, dùng E220 đã chạy lại khớp báo cáo.

| Nhóm | Số ô | Đối chứng dùng tỷ lệ lớp thật | Phương pháp đầy đủ khép kín | Chênh so với chính sách ưu tiên dễ |
|---|---:|---:|---:|---:|
| 10 nguồn phát triển |50|39|50|67|
| 7 nguồn E194 dùng khi điều chỉnh |35|25|35|36|
| 5 nguồn bổ sung E227 |25|18|24|32–33|

Một ô là một nguồn tại một trong 128, 153, 179, 204, 230 nhãn trên 256 dòng, cùng 5 cặp, ngưỡng tăng AUROC nghiêm ngặt 0,01. Một lớp tính là FAIL. Các ô cùng nguồn phụ thuộc nhau. 85 ô đầu dùng phát triển. Trên nhóm bổ sung, vượt ba ngưỡng E226 gồm ≥23 ô khép kín, thêm ≥3 ô và chênh trung bình ≥0,25. Nhãn chẵn/lẻ là quy ước nhân tạo, các nguồn đã từng được dùng cho câu hỏi khác. Pendigits ở 153 nhãn còn khoảng 3–4. Tổng thời gian các bước nền 23,97 giây, phần bổ sung 19,38 giây. Đây là so sánh tích lũy có thêm thời gian tính, chưa chứng minh ưu thế khi bằng tài nguyên.

[E228](../results/E228/residual.csv) chọn tối đa sau khi xem kết quả của random, sum, max, fast, expected và portfolio riêng từng ô. Tổng này là 343 so với trần 435–436, thấp hơn ở 65 ô. Riêng nhóm bổ sung là 85 so với 100–101 và thấp hơn ở 11 ô. Các tổng lặp lại nguồn và ngân sách, không phải số quyết định riêng biệt trong triển khai. Sáu cách là đối chứng nội bộ, chưa phải sáu thuật toán SOTA.

## Nguyên lý

Với d bằng hai lần hiệu hạng trung bình, nhãn y, p tổng nhãn dương, đặt F=50 d·y−p(n−p). PASS khi F>0. Để xác minh một tập được chọn, quét mọi số dương còn thiếu, lấy tổng các d nhỏ nhất và lớn nhất tương ứng. Để tìm trần, tối đa hóa số phán quyết với cùng một vector chọn mẫu nhị phân.

1. E220 dùng điều kiện cần và đủ riêng biệt dựa trên 0 ≤ p(n−p) ≤ n²/4. Chỉ 21/50 ô khép kín.
2. E222–223 đặt s=±1 theo phán quyết thật và h=sF−1{PASS}. Đảo một tập nhãn chưa đọc làm biên còn lại bằng h trừ tổng các (50dᵢ+2p−n)s(2yᵢ−1) trên tập đảo, cộng s lần bình phương thay đổi số dương. Với PASS, chặn thay đổi bằng cách xét từng hướng đảo riêng, sắp chi phí dương và tìm số dòng lớn nhất còn tương thích với h cộng bình phương số đảo. Với FAIL có thể bỏ số hạng bình phương âm để có điều kiện cần. Riêng cải tiến này chỉ khép 26/35 ô E194 so với 25 của đối chứng dùng (n−b)². Có thể luôn dùng đủ b vì đọc thêm không phá chứng nhận.
3. E225 dùng 4p²=maxₖ(4kp−k²+(k mod 2)), k nguyên từ 0 đến 2n. Với FAIL, kiểm tra mọi k chẵn, thêm ràng buộc vi phạm. Với PASS, tồn tại k đủ vì tổng các d nhỏ nhất theo số dòng là hàm lồi rời rạc. Tại số dương cực tiểu t, hai độ dốc kề của bình phương là 2t−1 và 2t+1. Điều kiện cực tiểu bảo đảm có k nguyên trong đoạn đó triệt tiêu độ dốc của phần tuyến tính từng khúc, dùng một phía ở biên. Khi cố định k, tối ưu từng nhãn còn thiếu độc lập. Chèn tất cả điểm đổi dấu n−50dᵢ vào lưới. Giữa hai điểm, hàm đã bỏ phần chẵn lẻ là tuyến tính trừ k². Trên khoảng dài r, độ vượt dây cung tối đa r²/4, cộng 1 cho chẵn lẻ. Nới điều kiện PASS tương ứng để có cận trên, rồi thu nhỏ lưới. Cận dưới đến từ kiểm tra lại tập chọn cụ thể. E221 thử mô hình dày, dừng sớm. E224 bị treo tiến trình, E225 dùng spawn.
4. Khép kín nghĩa là nghiệm khả thi và cận trên khớp theo trạng thái tối ưu HiGHS, chưa có chứng thư số nguyên độc lập cho nhánh cận trên. E221, E222, E225 kiểm tra vét cạn các bảng nhỏ. Cần lưu tập chọn, vết giải và kiểm tra ngoài bộ giải trước khi triển khai.

## Chồng chéo và vòng quyết định kế tiếp

[Kuboyama](https://arxiv.org/abs/2609.18622) đã xét chi phí chứng nhận chọn mô hình. [Adaptive Submodular Ranking and Routing](https://doi.org/10.1287/opre.2019.1889), [Adaptivity Gaps for Stochastic Boolean Function Evaluation](https://doi.org/10.1007/978-3-031-18367-6_10) và chứng nhận đôi trong bản audit-v1.0 là tiền lệ cần đối chiếu. Thu hẹp đóng góp dự kiến vào tối đa số kết luận AUROC đồng thời trên một tập nhãn chung, tỷ lệ lớp chưa biết khi xác minh, và cách tính khoảng tối ưu hậu kiểm. [E217](../results/E217/prior.json) và [E228](../results/E228/prior.json) chỉ sàng lọc siêu dữ liệu, hai truy vấn E228 bị giới hạn. Chưa xác lập tính mới.

Trước khi viết bài, cần rà toàn văn và khóa bộ kiểm tra nhị phân mới có cặp phiên bản thật, so ngân sách CPU bằng nhau với mô hình dày, thuật toán phủ và tách ràng buộc, đo khoảng tối ưu ở 10–20 cặp và n≥1024. Tách lợi thế biết nhãn khỏi sai số chính sách bằng đối chứng có cùng thông tin. Chỉ phát triển web khi có thể tải tập chọn, xác minh độc lập từng phán quyết và hiện khoảng chưa giải. Dừng nếu tiền lệ đã giải cùng bài toán hoặc mất lợi thế khi đồng thời gian.

Mã chạy từ gốc kho, dùng cache tạm E194, E205, E208, E214–215. Xem restore.py, portfolio.py, ceiling.py, envelope.py, validate.py, sparse.py, parity.py, parity_test.py và regret.py. Các đường dẫn lượt chạy được cố định trong mã, cần đổi đầu ra khi tái chạy. Không lưu nhãn từng dòng trên Git.
