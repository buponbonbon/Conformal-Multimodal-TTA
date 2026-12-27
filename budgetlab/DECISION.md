# When Is a Label Budget Too Small for Joint AUROC Audits?

**Quyết định E211** — Dừng giả thuyết tổng quát. Tiếp tục kiểm định riêng các đợt đánh giá nhiều cặp phiên bản trên cùng tập mẫu. Chưa nộp ESWA. Giữ nguyên audit-v1.0.

## Câu hỏi ứng dụng

Một nhóm kiểm định có năm cặp phiên bản mô hình, mỗi cặp phục vụ cùng tác vụ nhị phân trên cùng tập mẫu. Trước khi mua nhãn, liệu họ có thể chứng minh ngân sách chắc chắn không đủ để kết luận cho cả năm cặp, kể cả khi chọn được các mẫu thuận lợi nhất? Một mẫu chỉ có một nhãn dùng chung cho mọi cặp. Một kết luận phải đúng với mọi cách điền nhãn còn thiếu.

[Tiêu chí ban đầu](PROTOCOL.md) và [kiểm tra bổ sung](TRANSFER.md) giữ nguyên. Điểm tăng là 100 × (cận mới − cận LP dùng chung mẫu) / n. Cảnh báo mới khi cận cũ ≤ floor(0.4n) < cận mới. Không cảnh báo vẫn có thể thiếu kinh phí. Không diễn giải thành tiết kiệm nhãn hay tăng AUROC.

| Cấu hình | Tăng trung bình, điểm % | Bootstrap 95% | Nguồn tăng | Cảnh báo mới |
|---|---:|---:|---:|---:|
| Chính, chung một đối chứng, n=2048 | 0.36 | 0.007–0.935 | 3/7 | 0/7 |
| Phụ, năm cặp không chung mô hình, n=2048 | 10.55 | 9.28–11.74 | 7/7 | 3/7 |
| Bổ sung, chung một đối chứng, n=512 | 0.08 | 0–0.16 | 2/5 | 0/5 |
| Bổ sung, năm cặp không chung mô hình, n=512 | 10.66 | 8.36–12.34 | 5/5 | 3/5 |

Ngưỡng gồm tăng ≥5 điểm, thắng ≥70% nguồn, cận dưới bootstrap dương, thêm ≥2 cảnh báo, mỗi ô ≤60 giây. Cấu hình phụ vượt cả năm ở hai nhóm. Ví dụ [Letter](../results/E208/screen.csv) có ngân sách 204 nhãn. Cận đơn 101, LP 156, cận mới 218. Phải bổ sung ít nhất 14 nhãn mới có cơ hội hoàn tất. Năm bộ bổ sung dùng nhãn chẵn/lẻ nhân tạo, ba tệp .scale. Nhãn phục vụ phân tầng và huấn luyện ở bước trước. Bộ tính cận chỉ đọc điểm. Mỗi nguồn có một lần chia, ít nguồn nên khoảng bootstrap chỉ mô tả độ ổn định trong mẫu.

**Kiểm soát hậu nghiệm E209.** So sánh ban đầu thay đổi cả số mô hình và danh tính đối chứng. Với mỗi nguồn bổ sung, chia cùng 25 cạnh có hướng từ năm mô hình chỉ số lẻ sang năm mô hình chỉ số chẵn thành năm nhóm chung đối chứng hoặc năm nhóm ghép vòng. Mỗi cạnh xuất hiện đúng một lần mỗi cách chia. Mức tăng trung bình lần lượt 4.20 và 9.00 điểm, chênh lệch cùng chiều trên 5/5 nguồn, thêm 0 và 9 cảnh báo trên 25 nhóm. Đơn vị suy luận vẫn là nguồn. Không suy rộng rằng cách nhóm làm giảm tổng chi phí khi cả 25 cạnh đều bắt buộc.

## Cơ sở toán học

Đặt d bằng hai lần hiệu hạng trung bình B trừ A, z là nhãn, p là số dương và S là tổng phần dương của d. Tổng d bằng 0. PASS khi 50 d·z > p(n−p), tương đương tăng AUROC trên 0.01 với hai lớp. Quy ước một lớp FAIL. Từ cực tiểu −S và cực đại S ban đầu, PASS cần nâng cực tiểu ít nhất S+1, FAIL cần hạ cực đại ít nhất S−floor(n²/200). Đây là điều kiện cần do p chưa biết.

Với mỗi trong 32 tổ hợp phán quyết, đặt s bằng +1 cho PASS và −1 cho FAIL. Lợi ích của nhãn 1 là phần dương của sd, của nhãn 0 là phần dương của −sd. Gọi h là vector nhu cầu trên, w là trọng số nguyên không âm, W=10¹⁰. Với mẫu i đặt qᵢ bằng giá trị lớn hơn của hai tổng lợi ích theo trọng số. Nếu b mẫu đủ thì

    W b ≥ w·h − Σᵢ max(0, qᵢ − W).

Thật vậy, mỗi mẫu đã đọc đóng góp tối đa W cộng phần vượt. Lấy trần sau chia W, lấy min qua các phán quyết, rồi max với hai cận cũ. LP chỉ tìm trọng số. Cận LP đối chứng cho từng cặp nhận |d| đồng thời dù các nhãn cần thiết mâu thuẫn.

**Ví dụ tách hai cận.** Cho n chia hết cho 32, mỗi mẫu mang một trong 32 vector dấu năm chiều với tần suất bằng nhau. Mỗi cặp cho hai điểm nhị phân đối nhau theo dấu tương ứng. Khi đó d=±n, S=n²/2. Cận dùng |d| cần ceil((S−floor(n²/200))/n) mẫu. Với bất kỳ vector phán quyết nào, một nhãn hỗ trợ tối đa 5, 4 hoặc 3 cặp trên lần lượt 2, 10 hoặc 20 phần trong 32 phần. Tổng lợi ích từ b mẫu không quá n(3b+14n/32), nhu cầu ít nhất 5×0.495n². Suy ra b ≥ 163n/240. Tại n=2400 hai cận là 1188 và 1630. Đây là khoảng cách giữa các bảo đảm. [E211](../results/E211/cube.txt) sửa lỗi thiếu hệ số 1/n của trọng số thủ công E210.

## Giới hạn và quyết định đầu tư

[Kuboyama, Định lý 3](https://arxiv.org/abs/2609.18622) đã có cận trước khi đọc nhãn bằng sắp xếp tiềm năng. Phần cần đối chiếu thêm là kết hợp AUROC chưa biết tỷ lệ lớp với một nhãn chung cho nhiều phán quyết chưa biết. [Tra cứu E202](../results/E202/queries.json) chưa xác lập ưu tiên. Đối chứng hiện là hai cận toán học, chưa phải so sánh rộng với SOTA. Liệt kê 2^m nhánh mới thử m=5 trên các bảng lớn.

**Cửa tiếp theo đề xuất trước khi viết lại bài** — Khóa trước ít nhất 10 tác vụ nhị phân tự nhiên độc lập với năm cặp nâng cấp có ý nghĩa, gồm nhiều họ mô hình. Giữ các ngưỡng cũ và yêu cầu thêm cảnh báo trên ≥30% nguồn. So với cả bài toán phủ nguyên dùng |d| và cận có xét tỷ lệ lớp. Đo khả năng mở rộng tới 10 cặp, thời gian, bộ nhớ và độ chặt trên bảng nhỏ có nghiệm chính xác. Kiểm tra chồng chéo với simultaneous certification, robust model comparison và certificate complexity. Nếu mất lợi thế trước đối chứng mạnh hoặc không thay đổi quyết định ngân sách thì dừng nhánh ESWA.

[Kiểm tra độc lập](verify.py) dùng rankdata, mã băm, 33 vector trọng số mỗi ô và số nguyên, không dùng lại LP. [Kết quả](../results/E210/replay.txt) gồm 116 ô, 10.000 lần bootstrap nguồn seed 20201. Chạy từ gốc repo bằng python budgetlab/verify.py sau khi tái tạo cache điểm E194, E205 và E208. Cache tạm không lưu trên Git. [Ví dụ độc lập](separation.py) chỉ cần NumPy.
