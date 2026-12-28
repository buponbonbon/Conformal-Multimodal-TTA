# ESWA v5 · quyết định nghiệm thu

Gốc 125463c, nhánh eswa/frontier-v5. [Ngưỡng trước thử nghiệm](GATES.md) · [Bản thảo 15 trang](../results/E339/main.pdf) · [Đường biên từng ô](../results/E334/curve.csv) · [So sánh từng lần chạy](../results/E331/paired.csv) · [Sổ Git](../EXPERIMENTS.md).

**Giữ cải thiện frontier và chứng minh bao hàm. Chưa xác nhận ưu thế ngoài mẫu, quyền ưu tiên hoặc khả năng triển khai thực tế.** Tính tối ưu ở đây chỉ nói về số quyết định AUROC mà một tập hàng có thể chứng nhận. Không đo chất lượng dự đoán hay tiết kiệm nhãn trong tương lai.

## 1. Trên 18 nguồn phát triển

Hai panel 1.024 hàng mỗi nguồn, hai cấu hình, 66 ngân sách từ 0 đến 1.024 bước 16 cộng 716. Mỗi ô có cận dưới L từ một tập hàng và cận trên U từ các nhóm bị loại. Đóng khi L bằng U. Tổng rộng cộng U−L trên các ô.

| Lần | Tổng rộng 10 cặp | Tổng rộng 20 cặp | Đóng / 4.752 |
|---|---:|---:|---:|
| v4 E321/E322 | 81 | 2.071 | 3.708 |
| E327 nhóm sống qua bộ lọc | 81 | 957 | 4.009 |
| E332 thêm chứng cứ và tập hàng | 81 | 388 | 4.358 |
| E334 tái cân bằng, tiếp tuyến | 51 | 172 | **4.543** |

Đạt 95,60%, vượt ngưỡng 4.515 đúng 28 ô. Tổng rộng từ 2.152 còn 223, giảm 89,64%. Còn 51 ô mở ở 10 cặp và 158 ô ở 20 cặp. Riêng 716 vẫn đóng 72/72 từ v4. Đây là kết quả cộng dồn sau khi xem các ca khó. Không quy toàn bộ mức tăng cho secant, không nhận nhanh hơn ở cùng ngân sách tính toán. E335 quét 821 tập hàng, kiểm 3.198 gói loại trừ và 129.017 bất đẳng thức trọng số, bảo đảm mọi cận mới có chứng cứ, đơn điệu và nằm trong cận nền. Tái kiểm dùng cận v4 đã nghiệm thu.

## 2. Điểm mới và đối chiếu

| Kết quả đã biết | Phần v5 thực sự chứng minh |
|---|---|
| Boyd và Vandenberghe §3.1.1, (3.1), dây cung chặn trên hàm lồi. McCormick 1976 về relaxation, mới xác minh metadata McCormick. | Dùng cùng tập ẩn để chặn thay đổi số nhãn dương của từng so sánh rồi thêm dây cung. Không nhận phát minh dây cung. |
| Cheung, Gleixner và Steffy §3, tổ hợp tuyến tính, làm tròn và chứng thư tuần tự. | Tổng r phần tử nhỏ nhất kiểm được từng đầu mút nguyên và phép loại nhóm mà không chạy lại LP. |
| Kuboyama Định lý 2–3, chứng nhận người thắng và prelabel. | Đếm đồng thời nhiều verdict AUROC với số dương thay đổi. |
| Amaldi và cộng sự về IIS, Satoh–Uno về giải thích tối tiểu. | Chỉ chứng nhận không thể xác nhận đồng thời một nhóm ở mọi ngân sách ≤ b. Không chứng minh nhóm tối tiểu hay khả thi ở b+1. |

E328 cho ví dụ hai cặp hạng thực hiện được, 10 hàng, b=4. Một điểm hữu tỉ thỏa cover ban đầu nhưng miền mới rỗng. Vét cạn 1.024 cách gán xác nhận độc lập. Phép giao giữ mọi nghiệm chứng nhận và có thể siết chặt nghiêm ngặt. Không suy ra luôn siết được hay ưu tiên học thuật. Xem [ví dụ](../results/E328/strict.json), [kiểm tra nguồn E333](../results/E333/log.txt), [sáu công trình đã rà](../v3/CLAIMS.md). Springer trả 503 cho Satoh–Uno, OpenAlex ghi closed. Không suy diễn chi tiết từ tiêu đề. Chưa có đánh giá chuyên gia độc lập.

## 3. Thử nghiệm ngoài mẫu E331

Khóa mã 8d9669b. Mười bảng Rdatasets từ MASS, ISLR, AER. Target của Affairs là gender. Chỉ dùng như bài thử tính toán hồi cứu. Panel 64 hàng, 4 cặp, 32 mức chẵn. Mỗi lần xét có thể loại toàn bộ nhóm hay không. Khác thiết kế 1.024 hàng và cả frontier. Luân phiên thứ tự, cùng một CPU, 4 GiB giới hạn không gian địa chỉ, cùng ngưỡng 250 ms tính cả replay khi có. Không có timeout. Số loại trên 320 và tổng thời gian đo được lần đầu như sau.

| Phương pháp | Loại | Giây |
|---|---:|---:|
| LP có chứng cứ | 200 | 0,857 |
| LP thêm tối đa hai vòng secant | 201 | 1,521 |
| HiGHS MILP trên cover, cắt mặc định | 203 | 3,807 |

Cải thiện duy nhất so với LP ở Affairs. Bootstrap 10.000 lần theo bảng, chênh lệch trung bình số mức loại được mỗi bảng so LP [0,0; 0,3], so MILP [−0,5; 0,0]. **HOLD ưu thế.** Trạng thái MILP chỉ là đối chứng. Chưa so với mọi solver hay mô hình hóa chính xác. Nhiều bảng cùng bộ sưu tập, không xem 320 truy vấn là 320 nguồn độc lập.

## 4. Đối kháng, cơ sở dữ liệu và giao diện

E329 hai trình kiểm nhận 284 gói đúng và từ chối 1.420 biến thể sai cấu trúc cùng 100.000 loại trừ sai khi đã thấy hết nhãn. E336 thêm 100.000 loại trừ sai ở ngân sách một phần, 100 biến thể trên mỗi trường hợp có tập hàng khả thi kiểm bằng vét cạn. Không ca sai nào được chấp nhận trong bộ thử. Các biến thể phụ thuộc nhau. Không xác thực nguồn nhãn, không bao quát mọi dữ liệu độc hại.

E330 và E337 dùng Chromium qua loopback, kiểm cục bộ, hai đầu thanh ngân sách, lưu và đọc sau restart. E338 dùng TestClient ghi 284 gói khác nhau, backup 16.838.656 byte, kiểm checkpoint ngoài, đọc đủ ba trang có dữ liệu, đúng 284 đối tượng và thứ tự sự kiện. Tổng 29,47 giây gồm chuẩn bị và kiểm, không phải độ trễ mạng. Có cảnh báo deprecation TestClient với httpx. Không đo tải đồng thời production.

Web v5 kiểm chứng một nhóm. V3 tiếp tục phục vụ frontier cũ. Trình kiểm JS và Python độc lập về triển khai, cùng nhóm phát triển. Không thay cho phản biện người dùng, kiểm toán bên ngoài, TLS, định danh tổ chức, xoay khóa hay backup theo lịch. Chưa gửi bài hoặc triển khai công khai.

## 5. Tái lập

E340 thiếu results/E312/proofs.json trong danh sách xuất. E340b sửa danh sách và kiểm lại thành công từ git archive. Tải lại 10 bảng, huấn luyện lại, khớp hash nguồn và 960 kết quả gồm cả trạng thái quá hạn. Khớp nhật ký E335 với điểm E244 đã đối chiếu hash, chạy lại Chromium và kiểm ví dụ nghiêm ngặt. Đây là lần tái lập trên cùng máy, không phải mẫu xác nhận mới. Xem [hướng dẫn](README.md).
