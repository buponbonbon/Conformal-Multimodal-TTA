# Frontier v2 · nghiên cứu hậu kiểm

Nhánh riêng từ 3e1f947. Chỉ dùng khi đã biết nhãn để đo khả năng chứng nhận trong hồi cứu. Không chọn ca trước khi có nhãn. Mục tiêu là số so sánh giữ nguyên phán quyết với mọi cách điền nhãn còn thiếu, theo đúng quy ước v1 kể cả khi chỉ có một lớp. Với d là hiệu midrank nhân hai, PASS khi 50 d·y > p(n−p), p là số dương. Mỗi ngân sách cho phép dùng tối đa b hàng. Tập hàng tối ưu ở hai ngân sách có thể không lồng nhau.

## E249–251 · oracle và gói kiểm toán

Từ gốc repo, Python 3.12, chỉ thư viện chuẩn. Chạy trong môi trường cục bộ với dữ liệu mô phỏng. SQLite lưu rõ cả điểm và nhãn. Không có xác thực, mã hóa hay bảo vệ chống quá tải.

```sh
python v2/api.py /tmp/frontier.sqlite
```

Ở terminal khác chạy

```sh
curl -s http://127.0.0.1:8080/audits -H 'Content-Type: application/json' \
  -d '{"archive":{"labels":[0,1,1],"pairs":[[[1,3,2],[2,1,3]],[[2,2,1],[3,2,1]]]}}'
```

POST /audits tạo gói hoặc nhận thêm proof cùng cấp với archive để nhập gói đã có. Trả 201 hoặc 200 nếu trùng. GET /audits/{id} trả cả hai trường sau kiểm tra lại, thêm /conflicts để chỉ lấy giải thích. 400 cho dữ liệu sai, 404 nếu không có, 500 nếu hỏng lưu trữ. Giữ id SHA-256 bên ngoài làm mốc tin cậy. ID băm JSON sắp khóa, phân cách bằng dấu phẩy và dấu hai chấm, không khoảng trắng. Replay kiểm tra ngữ nghĩa ngay cả khi tính lại hash. Không xác nhận nguồn gốc nhãn hoặc phát hiện xóa toàn bộ lịch sử.

Giới hạn 1–12 hàng nhị phân, 1–8 cặp vector điểm nguyên, POST tối đa 65536 byte. Bit thấp nhất là hàng hoặc so sánh đầu tiên. Mỗi flips[j] liệt kê các tập đảo nhãn tối tiểu làm đổi kết luận j. Tập đã biết cần và đủ giao mọi tập đảo tương ứng vì mọi phản ví dụ hữu hạn chứa một phản ví dụ tối tiểu. minimum[C] là số hàng ít nhất để chứng nhận đồng thời C. frontier[b] chứa nghiệm đạt cận. Bộ kiểm độc lập đếm thắng theo cặp và lan truyền phản ví dụ qua tập con, chỉ nhận gói chuẩn với cùng quy tắc phá hòa.

C bất khả thi khi b < minimum[C]. C tối tiểu theo bao hàm khi thêm điều kiện b ≥ max minimum[C bỏ i] với i thuộc C, do tính đơn điệu. Do đó first..last là khoảng đóng tối tiểu, trước first vẫn có thể bất khả thi. deletions theo thứ tự bit tăng là chứng cứ khả thi khi bỏ từng so sánh tại first. rows chứng minh khả thi ở required = last+1. E249 khớp vét cạn, E250 thử sửa gói, E251 thử lưu và đọc qua HTTP. Đây là kiểm tra chức năng trên dữ liệu tổng hợp.

## E252 · khoảng cho panel lớn

[Đường biên](../results/E252/curve.csv) và [chứng cứ](../results/E252/summary.json) dùng thứ tự rows của demo trong budgetlab/audit.html rồi nối các hàng còn lại tăng dần. Tái tạo với NumPy và SciPy như v1. Đây là nhánh tính riêng, chưa hỗ trợ qua HTTP. Tìm nhị phân ngân sách đầu tiên từng so sánh được chứng nhận trên prefix vì thêm nhãn chỉ thu hẹp tập completion. Đây là cận dưới.

Với dấu s bằng +1 cho PASS và −1 cho FAIL, đặt g_i=max(0,s d_i(2y_i−1)). Do tổng d bằng 0, giá trị nhỏ nhất của s d·z trên các completion là −Σ|d_i|/2 cộng tổng g trên hàng đã biết. Do 0 ≤ p(n−p) ≤ n²/4, điều kiện cần là tổng g ít nhất Σ|d_i|/2 cộng 1 cho PASS hoặc trừ floor(n²/200) cho FAIL. Cộng các điều kiện theo nhóm rồi lấy tổng b lợi ích lớn nhất. Nếu available < required_gain tại last, nhóm bị loại ở mọi b từ 0 đến last. Sau đó chứng cứ này hết hiệu lực, nhóm có thể vẫn bất khả thi. Cận trên là kích thước lớn nhất còn sống. Chi phí tăng theo 2^m. Không dùng khoảng này thay cho lifetime tối tiểu chính xác.

Trên một demo tổng hợp, 586/1025 mức đóng, 439 còn mở. 268 mức có cận trên tốt hơn singleton. Tại 716 đã dùng lại nghiệm v1. Các mức ngân sách phụ thuộc nhau, không phải mẫu độc lập. Chưa kiểm tra 18 nguồn E245 hay vượt bộ giải v1. Bước tiếp theo là khóa tiêu chí so sánh nhiều ngân sách với chạy riêng từng mức trên panel ngoài mẫu, tính cả chi phí tạo thứ tự và replay.

## Chồng chéo và quyết định

HOLD về tính mới và công bố. [Sàng lọc E249](../results/E249/prior.json) có 15 lượt tiêu đề, gồm trùng lặp, và 5 lỗi 429 bao gồm cả hai truy vấn trực tiếp về AUC. [Enumerating Minimal Explanations by Minimal Hitting Set Computation](https://doi.org/10.1007/11811220_30) chồng chéo giải thích. [Amaldi và cộng sự](https://doi.org/10.1007/s10107-002-0363-5) chồng chéo siêu đồ thị bất khả thi. [Gocht và Nordström](https://doi.org/10.1609/aaai.v35i5.16494) có kiểm chứng chứng minh. [Quyết định v1](../eswa-paper/DECISION.md) đã ghi nhận Kuboyama, phủ chung, chứng thư kép và replay. Điều kiện phủ E252 dùng lại budgetlab/ceiling.py. Công thức lifetime suy trực tiếp từ đơn điệu. Không nhận ưu tiên cho các thành phần này, SQLite hay REST. Cần đọc toàn văn về đường biên ngân sách chứng nhận chung và kiểm tra trùng công bố với v1 trước khi đánh giá đóng góp riêng.

Các script E249–252 ghi trực tiếp vào thư mục kết quả theo ID. Khi chạy lại, tuân theo AGENTS.md và đổi ID cùng đường dẫn đầu ra trước khi chạy.
