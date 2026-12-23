# Quyết định sau E019 — kiểm nhãn để giữ thứ tự AUROC

**Giữ đóng góp lý thuyết cho phản biện. Dừng chọn làm đề tài chính cho IEEE JBHI với dữ liệu hiện tại.** Chưa có cơ sở xác nhận ưu tiên học thuật hoặc mức 8,5–9. Tất cả kết quả xét dấu AUROC thực nghiệm trên cùng các ca, cùng nhãn nhị phân, điểm cố định, đồng hạng lấy trung bình, chi phí mỗi ca bằng nhau, k nhỏ hơn cỡ mỗi lớp. Chỉ cấp chứng nhận nếu phát hiện tối đa r lỗi trong tập kiểm và tổng số lỗi không quá k.

## Mệnh đề đáng bảo vệ

**Mọi siêu đồ thị k-đều hữu hạn có thể được hiện thực chính xác làm họ tập lỗi phá dấu cỡ ≤k** khi cho phép tăng số người đọc, dù điểm từng quy trình ở từng người và nhãn ban đầu đều nhị phân cân bằng. Ở chiều ngược lại, với số người đọc cố định, tối ưu được trong thời gian đa thức ngay cả với điểm nhiều mức và k,r là đầu vào.

### Kiểm tra lại chiều khó

Trong [E017](BINARY_BOUNDARY.md), thay các khối từ đồ thị bằng chính các siêu cạnh phân biệt cỡ k≥2 trên m đỉnh. Giữ nguyên ca ghép, ca bảo vệ và cặp người đọc đối nhau cho từng siêu cạnh. Mỗi vectơ có số phần tử +1 và −1 bằng nhau và mỗi bên ≤h nên điền được điểm cân bằng. Khi bỏ người có vectơ U của một cạnh, chỉ các ca của cạnh đó đạt tổn thất 2. Tối đa k lần lật khác đạt tổng ≤2k−1. Cả cạnh đạt 2k. Biên 2k cho mất ưu thế và 2k−1 cho đảo nghiêm ngặt, với hai thiết kế riêng. Các nhóm khác an toàn theo đúng bất đẳng thức E017. Như vậy không cần tính chất giao nhau nào giữa các cạnh. Số người đọc là 1+2k+2|E|. Các ca phụ không nằm trong tập phá dấu nên xóa khỏi nghiệm không mất tính khả thi. Phép chuyển bảo toàn chi phí tối ưu của bài phủ mỗi cạnh ít nhất r+1 lần. Đây là suy luận từ chứng minh, E017 chỉ thử họ con cụ thể.

Hệ quả từ quy dẫn phủ đỉnh E017 cho từng k,r cố định với 0≤r≤k−2 là NP-đầy đủ của bài quyết định. Khi r≥k−1 dùng thuật toán hợp trong E017. Cả hai phát biểu tương thích với chiều dễ bên dưới vì số người đọc trong quy dẫn tăng theo số cạnh.

### Chiều dễ với R người đọc cố định

Có q=R+1 nhóm kể cả toàn bộ và bỏ từng người, R≥2. Dùng [công thức hạng](RANK_AUDIT.md), b_j là biên nguyên ban đầu, w_ji là tổn thất không âm sau lấy phần dương. Thay tổn thất âm bằng 0 đúng vì có thể bỏ lần lật đó. Đặt B_j=b_j−1 để giữ ưu thế hoặc b_j để cho phép hòa. Gọi x_i là chỉ báo kiểm ca i.

Với một nhóm, bỏ chỉ số j. Tổn thất tối đa bằng

    min_{0 ≤ t ≤ u} k t + r(u−t) + Σ_i max(0, w_i − t − (u−t)x_i).

Thật vậy, chọn lỗi z với 0≤z_i≤1, tổng z_i≤k và tổng trên các ca kiểm ≤r. Hai hàng ngân sách tạo ma trận hoàn toàn đơn môđun vì mọi định thức con cấp hai là 0 hoặc ±1, thêm hàng đơn vị vẫn giữ tính chất đó. Vế phải nguyên nên có nghiệm tối ưu nguyên. Đối ngẫu LP với hai giá t và u−t, khử các giá của cận trên từng z_i, cho công thức trên. Có thể chặn cả t,u ở max w mà không tăng mục tiêu. Chia tam giác theo các đường t=w_i và u=w_i. Trên mỗi miền hàm là affine nên có cực tiểu tại đỉnh, kể cả trên đường chéo. Chỉ cần ngưỡng thuộc {0} ∪ {w_i}.

Liệt kê cặp ngưỡng riêng cho từng nhóm, tối đa (n+1)^(2q) tổ hợp. Trừ phần giá ngân sách khỏi B_j, bỏ tổ hợp có phần dư âm. Với mỗi tổ hợp, duyệt lần lượt các ca. Lưu chi phí ít nhất theo vectơ dung lượng còn lại của q nhóm. Mỗi ca có hai lựa chọn, trừ (w_ji−t_j)₊ với chi phí 0 hoặc (w_ji−u_j)₊ với chi phí 1 đồng thời ở mọi nhóm. Loại trạng thái âm. Quy nạp theo số ca cho tối ưu của tổ hợp vì các lựa chọn sau chỉ phụ thuộc vào dung lượng còn lại. Lấy min mọi tổ hợp là chính xác vì mỗi nhóm được chọn giá tối ưu riêng cho cùng x.

Hai lần hạng giữa nằm trong [2,2n], nên b_j≤2Rn². Số trạng thái mỗi lớp ≤(2Rn²+1)^q. Thời gian sau tính hạng O(q n (n+1)^(2q) (2Rn²+1)^q). Đây là XP theo R, chưa chứng minh FPT theo riêng R. Bậc lớn nên không khuyến nghị chạy thay MILP ở quy mô thực. Với trọng số tùy ý viết dạng nhị phân, lập luận này chỉ cho cận giả đa thức khi q cố định. [E019](verify19.py) đối chiếu 360 ô hai ràng buộc với vét cạn, không kiểm mọi q.

## Vì sao đối chứng có thể thất bại

Xét sao L lá, k=2,r=0, thiết kế mất ưu thế. Ở mỗi nhóm nguy hiểm, hai đầu cạnh đồng hạng cao nhất và kiểm một trong hai đã đủ. Nếu tâm đứng sau mọi lá, quy tắc ổn định E014 chọn từng lá, hợp thiếu tâm, không bỏ được lá nào. Nếu tâm đứng trước, hợp chỉ gồm tâm. Các nhóm an toàn không thêm ca. Do đó tỷ số L không bị chặn khi tăng số người đọc. [E019](results/E019/stars.csv) kiểm L=2..32. Phản ví dụ chỉ áp dụng cho đúng quy tắc phá hòa và bỏ dư này. Chọn lại phần tử ngoài hợp hoặc giải nhiều thứ tự có thể tránh ví dụ.

[E018](results/E018/grid.csv) không đạt ngưỡng giảm 10% ở ít nhất một ô mỗi bộ. Trong 58 ô có 28 vô nghiệm, 26 hòa, 4 giảm 52 xuống 51 trên cùng Franken. VanDyke hòa 20/20 ô khả thi. Chưa có nhãn tái thẩm định, căn cứ chọn k hay chi phí triển khai. Kết quả không đo lợi ích trên bệnh nhân.

## Ranh giới tính mới và quyết định

- [XDual](https://github.com/alexeyignatiev/xdual) đã dùng đối ngẫu hitting set cho giải thích tối thiểu. [AAAI 2022](https://aaai.org/papers/05660-sufficient-reasons-for-classifier-decisions-in-the-presence-of-domain-constraints/) đặt bài toán lý do đủ có ràng buộc miền. Khi r=0, cố định các biến lỗi đã kiểm bằng 0 là đúng cấu trúc đó. Khi r>0, yêu cầu phủ nhiều lần cũng là mô hình quen thuộc.
- [Fortification](https://doi.org/10.1287/ijoc.2021.1111), đối ngẫu ngân sách và quy hoạch động nhiều chiều có mức chồng chéo kỹ thuật cao. [Active Testing](https://proceedings.mlr.press/v139/kossen21a.html) chia sẻ mục tiêu giảm nhãn đánh giá. Không nhận các công cụ này là mới.
- Phần cần đối chiếu trực tiếp là hiện thực siêu đồ thị bằng điểm cân bằng khi bỏ một người đọc và phân loại theo số người đọc. [Rà soát E013](RANK_REVIEW.md) thiếu tạp chí. Lần này đọc thêm mô tả XDual và MRMCaov qua GitHub, OpenAlex vẫn 403 sau thử lại, không lấy được toàn văn bổ sung qua arXiv, MIT hoặc PMLR. Đây là tự kiểm chứng, chưa có phản biện ngoài nhóm.
- Chỉ mở lại hướng lý thuyết làm bài chính sau khi kiểm tra toàn văn các quy dẫn tương đương dưới tên khác và có người độc lập kiểm chứng. Tra cứu gợi ý gồm “minimum sufficient reason” AND “conjunction of thresholds”, “hypergraph realization” AND “threshold dimension”, “AUROC” AND “adversarial label flips” AND “reader”, “interdiction” AND “multidimensional knapsack”. Kiểm tra xem định lý có bao hàm cấu trúc hạng, nhãn chung và phép bỏ từng người, hay có thể áp dụng trực tiếp bằng phép đổi biến. Với mục tiêu y sinh còn cần dữ liệu tái thẩm định ngoài hai bộ cũ và lợi ích so với đối chứng mạnh có phá hòa đa thứ tự.
