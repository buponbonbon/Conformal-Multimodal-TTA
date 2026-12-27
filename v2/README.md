# Frontier v2 · nghiên cứu hậu kiểm

Nhánh riêng từ 3e1f947. Chỉ dùng khi đã biết nhãn để đo khả năng chứng nhận trong hồi cứu. Không chọn ca trước khi có nhãn. Mục tiêu là số so sánh giữ nguyên phán quyết với mọi cách điền nhãn còn thiếu, theo đúng quy ước v1 kể cả khi chỉ có một lớp. Với d là hiệu midrank nhân hai, PASS khi 50 d·y > p(n−p), p là số dương. Mỗi ngân sách cho phép dùng tối đa b hàng. Tập hàng tối ưu ở hai ngân sách có thể không lồng nhau.

## E249–251 · oracle và gói kiểm toán

Dịch vụ chạy từ gốc repo bằng Python 3.12 và thư viện chuẩn. Chạy trong môi trường cục bộ với dữ liệu mô phỏng. SQLite lưu rõ cả điểm và nhãn. Không có xác thực, mã hóa hay bảo vệ chống quá tải.

```sh
python v2/api.py /tmp/frontier.sqlite
```

Ở terminal khác chạy

```sh
curl -s http://127.0.0.1:8080/audits -H 'Content-Type: application/json' \
  -d '{"archive":{"labels":[0,1,1],"pairs":[[[1,3,2],[2,1,3]],[[2,2,1],[3,2,1]]]}}'
```

POST /audits tạo gói hoặc nhận thêm proof cùng cấp với archive để nhập gói đã có. Trả 201 hoặc 200 nếu trùng. GET /audits/{id} trả cả hai trường sau kiểm tra lại, thêm /conflicts để chỉ lấy giải thích. 400 cho dữ liệu sai, 404 nếu không có, 500 nếu hỏng lưu trữ. Giữ id SHA-256 bên ngoài làm mốc tin cậy. ID băm JSON sắp khóa, phân cách bằng dấu phẩy và dấu hai chấm, không khoảng trắng. Replay kiểm tra ngữ nghĩa ngay cả khi tính lại hash. Không xác nhận nguồn gốc nhãn hoặc phát hiện xóa toàn bộ lịch sử.

Giới hạn 1–12 hàng nhị phân, 1–8 cặp vector điểm nguyên an toàn cho JavaScript (trị tuyệt đối ≤ 2⁵³−1), POST tối đa 65536 byte. Bit thấp nhất là hàng hoặc so sánh đầu tiên. Mỗi flips[j] liệt kê các tập đảo nhãn tối tiểu làm đổi kết luận j. Tập đã biết cần và đủ giao mọi tập đảo tương ứng vì mọi phản ví dụ hữu hạn chứa một phản ví dụ tối tiểu. minimum[C] là số hàng ít nhất để chứng nhận đồng thời C. frontier[b] chứa nghiệm đạt cận. Bộ kiểm độc lập đếm thắng theo cặp và lan truyền phản ví dụ qua tập con, chỉ nhận gói chuẩn với cùng quy tắc phá hòa.

C bất khả thi khi b < minimum[C]. C tối tiểu theo bao hàm khi thêm điều kiện b ≥ max minimum[C bỏ i] với i thuộc C, do tính đơn điệu. Do đó first..last là khoảng đóng tối tiểu, trước first vẫn có thể bất khả thi. deletions theo thứ tự bit tăng là chứng cứ khả thi khi bỏ từng so sánh tại first. rows chứng minh khả thi ở required = last+1. E249 khớp vét cạn, E250 thử sửa gói, E251 thử lưu và đọc qua HTTP. Đây là kiểm tra chức năng trên dữ liệu tổng hợp.

## E252 · khoảng cho panel lớn

[Đường biên](../results/E252/curve.csv) và [chứng cứ](../results/E252/summary.json) dùng thứ tự rows của demo trong budgetlab/audit.html rồi nối các hàng còn lại tăng dần. Tái tạo với NumPy và SciPy như v1. Đây là nhánh tính riêng, chưa hỗ trợ qua HTTP. Tìm nhị phân ngân sách đầu tiên từng so sánh được chứng nhận trên prefix vì thêm nhãn chỉ thu hẹp tập completion. Đây là cận dưới.

Với dấu s bằng +1 cho PASS và −1 cho FAIL, đặt g_i=max(0,s d_i(2y_i−1)). Do tổng d bằng 0, giá trị nhỏ nhất của s d·z trên các completion là −Σ|d_i|/2 cộng tổng g trên hàng đã biết. Do 0 ≤ p(n−p) ≤ n²/4, điều kiện cần là tổng g ít nhất Σ|d_i|/2 cộng 1 cho PASS hoặc trừ floor(n²/200) cho FAIL. Cộng các điều kiện theo nhóm rồi lấy tổng b lợi ích lớn nhất. Nếu available < required_gain tại last, nhóm bị loại ở mọi b từ 0 đến last. Sau đó chứng cứ này hết hiệu lực, nhóm có thể vẫn bất khả thi. Cận trên là kích thước lớn nhất còn sống. Chi phí tăng theo 2^m. Không dùng khoảng này thay cho lifetime tối tiểu chính xác.

Trên một demo tổng hợp, 586/1025 mức đóng, 439 còn mở. 268 mức có cận trên tốt hơn singleton. Tại 716 đã dùng lại nghiệm v1. Các mức ngân sách phụ thuộc nhau, không phải mẫu độc lập. Xem E269–270 để đối chiếu 18 nguồn đã dùng trong v1.

## Chồng chéo và quyết định

HOLD về tính mới và công bố. [Sàng lọc E249](../results/E249/prior.json) có 15 lượt tiêu đề, gồm trùng lặp, và 5 lỗi 429 bao gồm cả hai truy vấn trực tiếp về AUC. [Enumerating Minimal Explanations by Minimal Hitting Set Computation](https://doi.org/10.1007/11811220_30) chồng chéo giải thích. [Amaldi và cộng sự](https://doi.org/10.1007/s10107-002-0363-5) chồng chéo siêu đồ thị bất khả thi. [Gocht và Nordström](https://doi.org/10.1609/aaai.v35i5.16494) có kiểm chứng chứng minh. [Quyết định v1](../eswa-paper/DECISION.md) đã ghi nhận Kuboyama, phủ chung, chứng thư kép và replay. Điều kiện phủ E252 dùng lại budgetlab/ceiling.py. Công thức lifetime suy trực tiếp từ đơn điệu. Không nhận ưu tiên cho các thành phần này, SQLite hay REST. Cần đọc toàn văn về đường biên ngân sách chứng nhận chung và kiểm tra trùng công bố với v1 trước khi đánh giá đóng góp riêng.

## E253–271 · kết luận nghiệm thu

[Báo cáo tương tác](../results/E270e/frontier.html) · [Đường biên 36 panel](../results/E270b/curve.csv) · [Đối chứng tại 716](../results/E270/comparison.csv) · [Kế hoạch](PLAN.md)

| Giai đoạn | Kết quả và giới hạn |
|---|---|
| E253–255 | Khớp mọi cận. Kiểm đơn điệu trên cả 1025 mức cho mỗi panel. Giảm 76,98%, 77,26% và 78,24% với lưới 65 mức. |
| E256–258 | 90 panel tổng hợp, 1.115 giải thích, 1.989 chứng cứ bỏ từng phần tử, đối chiếu mọi completion. |
| E259–261 | Khôi phục byte chuẩn của 16, 16 và 17 sự kiện. Có ca bốn máy khách và ca chuyển cơ sở dữ liệu cũ. |
| E262–264 | Từ chối 600 biến thể chứng thư, 108 mẫu sai kiểu hoặc cấu trúc và 27 trường hợp toàn vẹn. |
| E265–267 | Chromium tính lại 20 gói, loại 60 gói sai, kiểm demo và tương tác hai chiều rộng. |
| E268–270 | 18 hash nguồn E243 và 18 hash điểm kèm nhãn E244 khớp. 36 panel 1.024 hàng × 10 cặp, 66 ngân sách. 2.376 ô đều khớp chạy độc lập. |
| E271 | [Phản biện](../results/E271/REVIEW.md) và [đối chiếu độc lập](../results/E271/log.txt) 750 lifetime, 2.376 ô. Hai lỗi chặn được sửa E271b và [đọc lại](../results/E271c/REVIEW.md). E271c phát hiện hồi quy rollback, E271d tách khởi tạo schema khỏi nhập dữ liệu, [6 bộ kiểm tra đạt](../results/E271d/log.txt). Đây là phản biện kỹ thuật nội bộ bằng tác nhân riêng. |

### Thời gian và độ chặt

E269 dùng thứ tự giảm dần theo tổng trị tuyệt đối d, phá hòa theo chỉ số hàng. Tổng các trung vị 4 lần mỗi panel giảm từ 4,313 xuống 0,924 giây, giảm 78,58% so với tính riêng từng mức bằng cùng phép phủ đơn và đôi. Khoảng percentile bootstrap 95% [77,97%, 79,18%] từ 10.000 lượt lấy lại theo nguồn, giữ hai panel cùng nhau. Đo sau khi có d, y và thứ tự. Không bao gồm fit, I/O, E270b, API, web hay biến động giữa các máy. Chỉ 859/2.376 ô đóng. Tại 716, E269 đóng 1/36 so với v1 đóng 33/36, tổng độ rộng 277 so với 5. **Loại phương án dùng riêng lưới này thay v1.**

E270b thăm dò trên chính các panel đó. Đặt L và U là hai cận E245 tại 716 đã replay. Nâng cận dưới lên ít nhất L khi b ≥ 716, hạ cận trên xuống tối đa U khi b ≤ 716. Bước hai xếp các hàng chứng kiến trước, sắp trong từng nhóm theo tổng gain giảm dần rồi lấy cận dưới tốt hơn trong hai prefix. Bước ba giữ allowance H(716) cho b ≥ 716 vì số hàng chưa biết giảm, nên allowance đó vẫn đủ rộng. Với mỗi xung đột có trọng số w, thời điểm loại trừ cuối là b lớn nhất mà tổng b lợi ích lớn nhất còn nhỏ hơn w·(ΣG−H). Tại b nhỏ hơn 716, mọi tập hàng có thể bổ sung cho đủ 716 nên vẫn loại được. Đây là hạn hiệu lực của bất đẳng thức, chưa nói nhóm khả thi ở b kế tiếp. E271 kiểm lại hai đầu bằng tổng phần dư và tính lại các cận từ điểm gốc.

| Cấu hình | Tổng độ rộng | Ô đóng |
|---|---:|---:|
| Neo đơn điệu từ E245 | 6.524 | 1.009 |
| Thêm prefix từ tập hàng chứng kiến | 5.369 | 1.070 |
| Thêm lifetime trọng số | 5.274 | 1.076 |

Giữ hai bước bổ sung ở mức nghiên cứu. Còn 1.300 ô mở. Chưa xác nhận ngoài mẫu, chưa chứng minh tốc độ của phương án ghép. E270c kiểm riêng toàn bộ chuỗi HTTP, SQLite, restore và trình duyệt trên 36 panel con, lấy 8 hàng và 5 cặp mỗi panel, 324 trạng thái. E270e kiểm báo cáo tổng hợp ở 390 và 1280 px trong bộ nhớ sau khi Chromium chặn URI tệp tại E270d. Báo cáo không chứa nhãn, điểm hay chứng thư từng hàng.

### Web và lịch sử

Mở http://127.0.0.1:8080/ khi chạy api.py. Tạo ví dụ, chọn ngân sách, mở nhóm để xem chứng cứ. Mỗi POST thành công trả id và head, kể cả khi gói đã có. Chuỗi lưu thứ tự, loại create/import/legacy và mã nội dung. Yêu cầu bị từ chối, GET, thời gian và danh tính không thuộc lịch sử này. GET /history kiểm tra lại mọi gói trong SQLite. Trình duyệt kiểm chuỗi sự kiện rồi tính lại gói đang chọn. Luôn lưu head cuối ở nơi độc lập để nhận biết việc thay toàn bộ lịch sử hay cắt đuôi.

```sh
curl -fsS http://127.0.0.1:8080/history > /tmp/audit-history.json
python v2/history.py /tmp/restored.sqlite "$PINNED_HEAD" < /tmp/audit-history.json
```

Dùng DB đích trống và đặt PINNED_HEAD bằng giá trị đã lưu ngoài bản sao. Chỉ dùng --migrate-legacy sau đường dẫn DB của api.py khi chắc chắn đây là DB E251 chưa có lịch sử. Chuyển đổi ghi một lần legacy cho từng gói có sẵn, không thể khôi phục lượt nhập lặp chưa từng ghi. DB v2 thiếu bảng bị chặn.

### Khoảng trống A–C và tái lập

Vì bảng lộ trình chưa định nghĩa A–C, ở đây A là frontier nhiều ngân sách, B là thời hạn xung đột, C là replay và giải thích. [E249c](../results/E249c/log.txt) đọc lại 15 bản ghi, một thiếu tiêu đề khiến E249b dừng, 5 truy vấn lỗi 429. A đã có cận và phủ chung, B có tiền lệ siêu đồ thị, C có chứng minh và hitting set. Phần có thể bảo vệ bằng dữ liệu là việc tái sử dụng bất đẳng thức AUROC có hướng qua ngân sách kèm kiểm chứng thời điểm hết hiệu lực. Riêng bước lifetime giảm 95 đơn vị độ rộng và đóng thêm 6 ô sau khi đã dùng prefix. **HOLD ưu tiên học thuật**, cần đối chiếu toàn văn và xác nhận trên nguồn mới trước khi nhận đóng góp độc lập.

Dùng lệnh và base trong EXPERIMENTS.md cùng mã tại commit kết quả của từng ID, tuân thủ AGENTS.md và đổi thư mục đầu ra trước mỗi lần chạy lại. E251 gốc ở 9ffaa6e so toàn bộ JSON trước khi thêm head. E249b phải xem bản 03f0313. Dữ liệu tạm tạo lại bằng sources.py rồi refit.py trước benchmark.py 269, benchmark.py 270, anchor.py và E271.py. Phiên bản gói ở results/E268/log.txt. Dùng OPENBLAS_NUM_THREADS=1 và OMP_NUM_THREADS=1. Playwright cần Chromium. Không dùng Python -O.
