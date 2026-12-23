# Khi nào chọn tập tái thẩm định AUROC trở thành bài toán khó?

Mệnh đề đề xuất cho [bài toán kiểm nhãn](RANK_AUDIT.md). Xét AUROC thực nghiệm trung bình trên toàn bộ người đọc và mỗi nhóm bỏ một người. Biên B trừ A ban đầu dương ở mọi nhóm. Hai lớp đều có hơn k ca. Một tập kiểm S đạt nếu mọi tập lật nhãn F có nhiều nhất k ca gây thất bại ở ít nhất một nhóm đều có |S ∩ F| ≥ r+1. Xét riêng hai nghĩa thất bại là mất ưu thế (>0 thành ≤0) và đảo thứ tự (>0 thành <0).

**Phân loại theo k,r nguyên không âm.** Với r ≥ k−1, có thể tìm nghiệm ít ca nhất hoặc phát hiện vô nghiệm trong thời gian đa thức. Với mỗi cặp cố định r ≤ k−2, quyết định có nghiệm trong ngân sách là NP-đầy đủ khi số người đọc được tăng theo đầu vào. Điều này đúng cho cả hai quy ước, kể cả điểm nhị phân với đúng một nửa điểm 1 ở từng người và từng quy trình, nhãn ban đầu cũng cân bằng.

## Phần dễ

Theo công thức hạng ở tài liệu trên, mỗi nhóm có biên b = d·y, mất đi tổng các giá trị có dấu d_i(2y_i−1) trên F. Kiểm tra tổng lớn nhất của tối đa min(r,k) tổn thất dương cho từng nhóm. Nếu đã đủ gây thất bại thì vô nghiệm. Nếu không, r ≥ k cho nghiệm rỗng. Khi r = k−1, mọi tập gây thất bại có đúng k phần tử và phải được kiểm toàn bộ. Hợp của chúng là nghiệm tối thiểu duy nhất. Để xét một ca có thuộc hợp hay không, cộng tổn thất có dấu của nó với k−1 tổn thất lớn nhất còn lại trong từng nhóm và so với b theo quy ước tương ứng. Cũng có thể kiểm một S cho trước bằng cách thử từng số ca trong S từ 0 đến min(r,k,|S|), lấy các tổn thất lớn nhất trong và ngoài theo ngân sách. Do đó bài toán quyết định thuộc NP.

## Phần khó

Lấy đồ thị đơn G có ít nhất một cạnh. Tạo m ca cơ sở gồm một ca mỗi đỉnh, r ca chung và k−2−r ca riêng mỗi cạnh. Khối H_e gồm hai đầu cạnh e, toàn bộ ca chung và ca riêng của e. Giả sử các tập thất bại đúng bằng các khối này.

Chi phí tối thiểu là r + τ(G), với τ là số đỉnh phủ nhỏ nhất. Chọn mọi ca chung và một phủ đỉnh cho cận trên. Ngược lại bỏ ca ngoài các khối, gọi s là số ca chung đã chọn. Mỗi khối còn ít nhất r+1−s ca được chọn ngoài phần chung. Xóa phần chung và bất kỳ r−s ca đã chọn khác vẫn chạm mọi khối. Thay mỗi ca riêng còn lại bằng một đầu cạnh tương ứng rồi bỏ trùng thu được phủ đỉnh kích thước tối đa |S|−r.

### Hiện thực bằng điểm nhị phân

Đặt h = 2m+2k. Có h ca dương gồm m ca cơ sở, m ca ghép tương ứng và 2k ca bảo vệ. Trong h ca âm chọn 2k ca bảo vệ ghép với các ca bảo vệ dương. Mỗi người đọc có vectơ D = B−A. Với số vị trí +1 và −1 bằng nhau và không quá h, ta luôn điền được hai dãy điểm, bằng cách thêm các số 1 chung trên vị trí D bằng 0 cho đủ h mỗi dãy. Với nhãn mới y′ và số ca hai lớp P′, N′, chênh AUROC bằng (1/P′ + 1/N′)(D·y′)/2 do AUROC nhị phân bằng trung bình độ nhạy và độ đặc hiệu và tổng D bằng 0. Vì thế chỉ cần xét tổng D của từng nhóm.

- Người đầu có +1 trên ca cơ sở, −1 trên ca ghép.
- Mỗi cặp bảo vệ có một người cho +1 trên ca dương và −1 trên ca âm của cặp.
- Mỗi cạnh thêm hai người có vectơ U_e và −U_e. U_e cho −1 trên khối và +1 trên ca ghép tương ứng. Chỉ trong thiết kế đảo thứ tự, cộng thêm vectơ của người bảo vệ đầu tiên. Các vị trí chưa nêu bằng 0.

Gọi T là tổng đầy đủ. Các cặp cạnh triệt tiêu. Biên đầy đủ và khi bỏ người đầu là 2k, bỏ một người bảo vệ là 2k−1. Tổn thất mỗi lần lật tối đa 1 nên tất cả an toàn vì k ≥ 2.

Bỏ −U_e cho T+U_e. Thiết kế mất ưu thế có biên 2k và tổn thất tối đa 1 mỗi ca. Thiết kế đảo thứ tự có biên 2k+1 và tổn thất tối đa 2. Cả hai an toàn.

Bỏ U_e cho T−U_e. Chỉ k ca trong khối có tổn thất 2, mọi ca khác tối đa 1. Biên là 2k khi xét mất ưu thế, 2k−1 khi xét đảo thứ tự. Chỉ lật trọn khối mới gây thất bại tương ứng. Ở thiết kế thứ hai có thể hòa ngoài khối, lý do E015 không đạt. Quy dẫn từ Vertex Cover tăng ngân sách thêm r và có kích thước đa thức.

## Giới hạn

[E017](results/E017/checks.csv) kiểm các trường hợp nhỏ bằng đếm trực tiếp độ nhạy và độ đặc hiệu. Chứng minh tổng quát cần phản biện độc lập. Số người đọc trong quy dẫn là 1+2k+2|E|. Chưa suy ra độ khó cho số người đọc cố định, lợi ích lâm sàng, hay quyền ưu tiên học thuật. Khi rà soát cần so riêng với chứng nhận quyết định tuyến tính nhiều ràng buộc, multicover và kiểm nhãn đối kháng. Phần cần đối chiếu nhất là hiện thực đồng thời các khối qua cấu trúc bỏ một người đọc.
