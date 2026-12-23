# E020 — Cần bao nhiêu người đọc để hiện thực các khối lỗi rời nhau?

**Mệnh đề ứng viên.** Với m≥4 khối đôi một rời, mỗi khối có k≥2 ca, số người đọc tối thiểu để họ tập lỗi phá dấu cỡ ≤k đúng bằng m khối đó là m. Cho phép thêm ca phụ không tạo tập lỗi mới. Cận dưới cho điểm tùy ý, cận trên chỉ cần điểm nhị phân cân bằng. Dùng từng quy ước của [E017](BINARY_BOUNDARY.md) riêng. Đây là bài toán biểu diễn trong mô hình toán học, không phải công thức tính cỡ mẫu cho nghiên cứu chẩn đoán.

## Cận dưới

Với một tập lật cố định, gọi a_i là chênh AUROC của người i. Tổng các tổng bỏ một người bằng (R−1) lần tổng đầy đủ. Khi R≥2, nếu mọi tổng bỏ một người dương thì tổng đầy đủ dương, tương tự với không âm. Vì vậy nhóm đầy đủ không tạo thêm khả năng biểu diễn. Hệ quả này cũng đúng cho E010–E019 khi so dấu trên cùng ca với trọng số đều.

Trong một nhóm cố định, dấu được quyết định bởi biên tuyến tính trừ tổng tổn thất có dấu của các ca bị lật, theo công thức hạng. Giả sử hai khối đều phá dấu trong nhóm này. Hoán đổi một ca của khối thứ nhất với một ca của khối thứ hai. Tổng hai tổn thất giữ nguyên, nên ít nhất một khối mới vẫn phá dấu theo cùng quy ước. Cả hai khối mới đều trộn hai khối rời ban đầu và không thuộc họ cho phép. Mâu thuẫn. Mỗi nhóm bỏ một người vì thế chỉ có thể chứng kiến một khối, suy ra R≥m.

## Cận trên khớp

Dùng mk ca cơ sở dương, mỗi ca có một ca ghép dương. Thêm mk ca bảo vệ dương chia đều thành m nhóm riêng và 3mk ca âm, trong đó mk ca ghép với các ca bảo vệ. Người i có vectơ D=B−A bằng −1 trên khối i và +1 trên mọi khối khác, đổi ngược dấu trên các ca ghép dương tương ứng. Trên g_i cặp bảo vệ riêng, gán +1 cho ca dương và −1 cho ca âm, bằng 0 ở các vị trí còn lại. Chọn g_i=k cho mọi người nếu hòa là thất bại. Khi chỉ đảo nghiêm ngặt mới thất bại, chọn g_1=g_2=k−1, còn lại bằng k. Mỗi vectơ có số +1 và −1 bằng nhau nên điền được hai dãy nhị phân với đúng 3mk số 1 mỗi dãy.

Theo E017, dấu của chênh AUROC nhóm là dấu của tích vô hướng giữa tổng D và nhãn mới. Bỏ i cho biên ban đầu k(m−1)−δ, với δ=0 khi hòa là thất bại và δ thuộc {1,2} khi chỉ xét đảo nghiêm ngặt. Mỗi ca khối i có tổn thất m−1, ca cơ sở khác có m−3, ca ghép dương có tổn thất âm, ca bảo vệ có tổn thất tối đa 1≤m−3. Lật trọn khối i cho biên −δ. Mọi lựa chọn khác cỡ ≤k mất tối đa k(m−1)−2 nên biên còn ít nhất 2−δ. Do đó chỉ khối i phá dấu trong nhóm bỏ i. Khi lật khối i, nhóm đầy đủ vẫn an toàn vì biên sau lật ≥mk−2−k(m−2)=2k−2>0. Các tập còn lại an toàn theo đồng nhất thức ở cận dưới.

[E020](matching20.py) kiểm trực tiếp bằng đếm nhị phân cho m=4..8, k=2,3. [20 cấu hình](results/E020/checks.csv) đều khớp. Kiểm hữu hạn chỉ hỗ trợ chiều dựng. Với m=8 và k=3, cách dựng E017 dùng 23 người, nay còn 8, số ca phụ có thể khác. Chưa suy ra công thức cho các khối giao nhau.

## Đối chiếu novelty

- Phép hoán đổi là dạng chứng cứ trade quen thuộc của trò chơi biểu quyết. Đã kiểm tra mã [Simple Game Lab, Trade](https://github.com/stefbo/simple-game-lab/blob/6c2e48e864eb2187da8812bcc92de679a1f2dad5/js/core/SimpleGame.js#L66-L158) và [công thức kết hợp các luật](https://github.com/stefbo/simple-game-lab/blob/6c2e48e864eb2187da8812bcc92de679a1f2dad5/js/core/FWVGModelService.js). Không nhận cận dưới bằng hoán đổi hay biểu diễn bằng nhiều ngưỡng độc lập là ý tưởng mới.
- Phần cần phản biện là đạt đúng cận với các ngưỡng phụ thuộc cùng dạng tổng D trừ D_i, D_i là chênh hai dãy nhị phân cân bằng, hai quy ước hòa và không có tập lỗi phụ. Kỹ thuật trade cổ điển tự nó chưa cho cách dựng này. Cần đối chiếu thêm dimension/codimension of simple games, threshold covers, pairwise incompatible coalitions và constrained weighted representations.
- OpenAlex, arXiv, Crossref, Europe PMC và DBLP bị chặn 403 ở phiên này. Mã GitHub là bằng chứng về kỹ thuật có sẵn, không xác nhận quyền ưu tiên cho định lý. Chưa có phản biện ngoài nhóm. Giữ [quyết định E019](NOVELTY.md) vì kết quả này không giải quyết hạn chế dữ liệu ở E018.
