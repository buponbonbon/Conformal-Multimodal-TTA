# Minimum Reference-Standard Audits for Reader-Robust AUROC Comparisons

**Khuyến nghị** đưa một ứng viên này qua phản biện lý thuyết trước khi chọn đề tài dài hạn. Không tái khởi động Idea 4. E010–E011 là phân tích thăm dò trên điểm đánh giá công khai, không huấn luyện mô hình. Không có bằng chứng nhãn gốc sai.

## Quyết định cần hỗ trợ

Một nghiên cứu so sánh hai quy trình chẩn đoán dùng cùng ca, cùng người đọc và cùng chuẩn tham chiếu nhị phân. Liệu thứ tự AUROC thực nghiệm có đứng vững sau khi sửa nhãn và bỏ bất kỳ một người đọc nào? Trước khi mở hồ sơ, chọn tập ít ca nhất để thẩm định nhãn. Đặt trước k là trần số nhãn sai trên toàn mẫu và r là trần số lỗi có thể phát hiện trong tập kiểm mà vẫn giữ được kết luận ban đầu. Nếu phát hiện quá r lỗi thì ngừng chứng nhận, cập nhật nhãn và đánh giá lại. Không nhầm việc kiểm tra với khả năng ngăn một kết luận thực sự sai.

Phạm vi hẹp là độ nhạy của thứ tự trên mẫu cố định. Không xét kiểm định p, suy rộng quần thể, sai số tái thẩm định hoặc thay đổi điểm đọc sau sửa nhãn. k cần căn cứ ngoài dữ liệu hoặc báo toàn đường cong. Mọi ca tốn một đơn vị kiểm tra. Nếu kiểm tra thực tế không tiếp cận được chuẩn tốt hơn thì chỉ dùng để phân tích độ nhạy hồi cứu.

## Mệnh đề ứng viên để phản biện

**Từ hạng đến tổn thất.** Với từng người đọc, dùng hạng tăng dần, đồng hạng lấy trung bình. Lấy d là tổng trên người đọc của hai lần chênh hạng quy trình B trừ A, đổi dấu chung để nhóm đầy đủ có biên d·y dương. Với n+ ca dương và n− ca âm, chênh AUROC trung bình có hướng bằng d·y / (2 R n+ n−) theo đồng nhất thức Mann–Whitney. Sau đổi nhãn, mẫu số thay đổi nhưng vẫn dương nếu k nhỏ hơn số ca lớp nhỏ hơn. Chỉ xét dấu nghiêm ngặt. Với mỗi nhóm người đọc j, biên b_j = d_j·y phải dương từ đầu. Lật ca i gây tổn thất w_ji = max(0, d_ji (2y_i−1)). Đối thủ có quyền dùng ít hơn k lỗi nên bỏ tổn thất âm là chính xác cho từng ràng buộc.

**Chứng nhận.** Với x_i=1 nếu kiểm tra, mọi tập lỗi F có |F|≤k và tổng x_i trong F ≤r phải thỏa tổng w_ji trong F < b_j cho mọi j. Tương đương mọi tập có thể phá dấu phải giao tập kiểm ít nhất r+1 lần. Cùng một nhãn áp dụng cho mọi người đọc. Một nhóm duy nhất có nghiệm bằng cách kiểm các w lớn nhất trước. Đổi một ca đang kiểm có w thấp lấy ca ngoài có w cao không làm tăng tổn thất cực đại, do có thể đổi lại trong tập đối kháng nếu vượt hạn ngạch. Khi r=0 và k=1, kiểm đúng các ca có w≥b. Tập kiểm rỗng có thể đã đủ.

**Tại sao nhiều nhóm khó hơn?** Phác thảo quy dẫn từ Vertex Cover ngay cho bộ đầy đủ cộng mọi nhóm bỏ một người đọc, k=2 và r=0, không cần đồng hạng. Đây là lập luận cần phản biện độc lập, chưa phải khẳng định ưu tiên công bố.

1. Mỗi đỉnh là một ca dương. Thêm bốn ca dương phụ, bốn ca dương bảo vệ và bốn ca âm bảo vệ, tất cả khác nhau. Trong phần này dùng chênh hạng chưa nhân đôi. Mỗi người đọc tự do chọn hai hoán vị điểm.
2. Bốn người đọc cơ sở mỗi người hoán đổi hai hạng liền kề giữa một ca dương và một ca âm bảo vệ riêng, tăng hạng ca dương 1. Tổng T có biên 4 và tổn thất mỗi ca tối đa 1.
3. Mỗi cạnh (u,v) tạo ba người đọc. Người thứ nhất dịch mỗi đầu mút xuống 2 hạng, đồng thời tăng hai ca phụ của đầu mút đó mỗi ca 1 hạng, bằng hai chu trình trên hai bộ ba hạng liên tiếp rời nhau. Gọi chênh hạng là D. Hai người tiếp theo mỗi người tăng mỗi đầu mút 1 và giảm một ca phụ tương ứng 1 bằng hai cặp hoán đổi liền kề. Mỗi người dùng một ca phụ khác nhau ở mỗi đầu mút. Tổng ba vector bằng 0. Cả ba chỉ hoán vị ca dương. Bốn ca phụ được tái sử dụng cho mọi cạnh.
4. Tổng toàn bộ là T. Bỏ một người cơ sở còn biên 3, hai lỗi mất tối đa 2. Bỏ một trong hai người bù vẫn có biên 4, tổn thất tối đa 1 mỗi ca. Bỏ người đầu của cạnh cho T−D có biên 4 và chỉ u,v cùng có tổn thất 2. Hai lỗi phá dấu khi và chỉ khi cùng lật u,v. Do đó một tập kiểm đủ khi và chỉ khi chứa ít nhất một đầu mút mỗi cạnh. Số người đọc là 4+3|E|. Kiểm tra nghiệm đa thức bằng sắp xếp. Kết quả này chỉ áp dụng khi số người đọc được phép tăng. Không suy ra độ khó cho 4–5 người đọc hoặc thang điểm 5 mức.
5. E011 chỉ kiểm tra một ví dụ phụ cho hai hạng dịch chuyển. Chưa kiểm tra bằng máy toàn bộ cấu trúc trên. Hướng lý thuyết đáng đào sâu là tìm thuật toán cho số người đọc nhỏ và nhiều đồng hạng hoặc chứng minh giới hạn của trường hợp đó.

**Giải chính xác.** Bài toán đối kháng cho mỗi j là chọn tối đa k ca, tối đa r ca trong tập kiểm. Hai tập lồng nhau cho phép giải bằng cách giữ r tổn thất lớn nhất trong tập kiểm rồi lấy k lớn nhất tổng thể. Với x cố định, thư giãn LP nguyên vì ma trận hai hàng toàn 1 và x có mọi định thức con bằng 0 hoặc ±1. Đối ngẫu có biến a,b,t không âm riêng mỗi nhóm. Ràng buộc k a + r b + Σt_i ≤ b_j−1, a+t_i ≥ w_ji(1−x_i), a+b+t_i ≥ w_ji. Khi x=0 ràng buộc đầu theo i chặt hơn, khi x=1 ràng buộc sau chặt hơn. Tối thiểu Σx_i đồng thời trên các nhóm. Đây là ứng dụng đối ngẫu chuẩn. Không nhận MILP là đóng góp tự thân.

## Dữ liệu và thực nghiệm

[MRMCaov 0.3.1, tài liệu nghiên cứu gốc](https://github.com/cran/MRMCaov/blob/49d459a9271b5afbea49d4b33ae58b77a8edce9f/R/data.R), gói GPL-3. Tải [Franken](https://github.com/cran/MRMCaov/raw/49d459a9271b5afbea49d4b33ae58b77a8edce9f/data/Franken.RData) và [VanDyke](https://github.com/cran/MRMCaov/raw/49d459a9271b5afbea49d4b33ae58b77a8edce9f/data/VanDyke.RData) vào cùng thư mục DATA. Chỉ lưu kết quả tổng hợp. Chạy Python 3.12, rdata 1.1.0, xarray, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 trong bản sao sạch không có thư mục đầu ra E010/E011.

```bash
python audit_rank.py DATA
python audit_controls.py DATA
```

[E010](results/E010/budget.csv) xác minh SHA-256, đối chiếu AUROC trực tiếp và 24 bài toán nhỏ vét cạn. Chênh lệch theo thứ tự mã B−A. Franken (X-quang sơ sinh, 100 ca, 4 người đọc) −0,010855. VanDyke (MRI động mạch chủ, 114 ca, 5 người đọc) +0,043800. Chỉ cần tồn tại 1 và 3 lần lật tương ứng để hòa hoặc đảo dấu trung bình. Nếu phải giữ kết luận khi bỏ từng người đọc thì lần lượt 1 và 2. Đây không phải số lỗi thực. Khi r≥ngưỡng phá dấu, chứng nhận vô điều kiện trong ngân sách đó bất khả thi dù kiểm hết.

[E011](results/E011/controls.csv) dùng lại cùng dữ liệu, không phải ngoại kiểm. Trên 12 cấu hình khả thi, tối ưu tốt hơn đối chứng tốt nhất trong ba quy tắc ở 4 ô, chỉ 1–2 ca. Ví dụ VanDyke k=3,r=1, kiểm 14 thay vì 29 theo mức ảnh hưởng trung bình, nhưng hợp các tập đơn lẻ cũng cần 14. Franken k=3,r=0 cần 43 thay vì 45 với xếp theo tổn thất tương đối lớn nhất. Có thể có lợi thế do cách phá hòa. Không dùng chênh lệch này để quảng cáo tiết kiệm đáng kể. Chưa có dữ liệu AI hỗ trợ đọc hay chi phí và sai số tái thẩm định thực.

## Kiểm toán prior art và biên tập

| Điểm so sánh | Đã kiểm tra | Điều cần loại trừ tiếp |
|---|---|---|
| [MRMCaov](https://github.com/cran/MRMCaov/blob/master/DESCRIPTION) | So sánh AUROC và suy luận với truth đã biết | Phân tích độ nhạy MRMC khi chuẩn tham chiếu sai |
| [Liao et al.](https://doi.org/10.1007/s12561-016-9159-7), [tài liệu ROCS](https://github.com/cran/rocs/blob/master/man/e.roc.Rd) | eROC dùng xác suất đúng của nhãn, bootstrap | Cận sắc cho chênh AUROC với lỗi tùy ý |
| [Fragility index](https://github.com/cran/fragility/blob/master/DESCRIPTION) | Đổi trạng thái biến cố làm đổi ý nghĩa thống kê | Các chỉ số fragility dành cho ROC và so sánh ghép cặp |
| [Kossen et al., ICML 2021](https://proceedings.mlr.press/v139/kossen21a.html) | Đọc bài về lấy mẫu chủ động và khử lệch ước lượng | Active testing cho ranking, chứng nhận tất định và model selection |
| [Northcutt et al.](https://github.com/cleanlab/label-errors) | Nhãn benchmark sai làm thay đổi đánh giá đã là chủ đề cũ | Thuật toán kiểm tra lại nhãn để giữ thứ tự nhiều mô hình |

OpenAlex, PubMed và trang tạp chí không truy cập được (403). Tra cứu GitHub chỉ đủ sàng lọc, chưa đủ bác bỏ trùng lặp. Truy vấn toàn văn bắt buộc tiếp theo gồm "paired AUC label flip robustness", "MRMC imperfect reference sensitivity", "minimum verification under explorable uncertainty", "robust ranking certification label corruption", "minimum cost intervention multicover", "query complexity linear threshold certificates". Tìm cả kết quả tổng quát bao hàm bài toán, không chỉ tìm tên đề tài.

Ưu tiên Statistical Methods in Medical Research nếu có bảo đảm thống kê và nghiên cứu đọc ảnh thực tế. Kiểm tra aims và hướng dẫn hiện hành trước khi nộp. Nguy cơ desk reject cao nếu chỉ có phép quy dẫn, hai bộ cũ và MILP. Cần đối tác hoặc nguồn độc lập có tái thẩm định thật, kiểm tra sai số có cấu trúc, so sánh cùng ngân sách với heuristic mạnh gồm greedy đa ràng buộc, kiểm tra chi phí khi giả thiết k sai. Không đồng nhất giữ dấu với khác biệt lâm sàng hoặc ý nghĩa thống kê.

**Điều kiện theo đuổi ở mức tham vọng 8,5–9**. Chỉ chọn làm dự án chính khi kiểm tra độc lập quy dẫn và chứng minh không bị kết quả tổng quát bao hàm, có kết quả bổ sung cho số người đọc thực tế hoặc biên ý nghĩa lâm sàng, và tiếp cận được nghiên cứu độc lập với quy trình xác minh nhãn khả tín. Nếu không, dừng trước khi đầu tư lớn. Không chấm điểm hoặc dự báo xác suất qua biên tập từ pilot này.
