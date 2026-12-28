# ESWA V6 · Bốn hướng và giới hạn bằng chứng

Gốc a19eb1b trên eswa/frontier-v6. [Bản thảo](../results/E367/main.pdf) · [Tiêu chí](GATES.md) · [Đối chiếu công trình](OVERLAP.md) · [Nhật ký](../EXPERIMENTS.md). Giữ nguyên v1–5. Các kết quả V6 là nghiên cứu ngoại tuyến, chưa đưa vào Web/API.

## A · Frontier có chứng cứ

| Lần | Số ô đóng / 4.752 | Tổng rộng | Quyết định |
|---|---:|---:|---|
| E334, v5 | 4.543 | 223 | Mốc |
| E342 | 4.659 | 104 | Chưa đạt 99% |
| E344 | 4.694 | 62 | Chưa đạt 99% |
| E347 | 4.717 | 39 | Đạt 99,26% |

Cấu hình 10 cặp đạt 2.370/2.376, cấu hình 20 cặp đạt 2.347/2.376. Còn 35 ô mở. Tập phát triển có 18 nguồn, hai panel 1.024 hàng mỗi nguồn và 66 ngân sách. L là số quyết định có thể xác nhận bằng cùng tập hàng. U là trần đã chứng minh. L=U chỉ xác lập số tối ưu. E346 kiểm 87 tập hàng, 621 chứng cứ loại nhóm và 325.713 phép loại theo lô. E356 kiểm bổ sung các tập hàng E347 và kết quả ghép với E344. [Bảng cuối](../results/E347/curve.csv).

Đây là quá trình tìm thêm có dùng các ca khó đã biết. Không nhận thắng solver với cùng thời gian, không nhận mọi bài toán đều đóng nhanh. V6 dựa trên bảng nền E334 và bộ điểm E244.

## B · Khi nào xung đột thật sự tối tiểu?

Với C(J) là chi phí thấp nhất để xác nhận cả nhóm J, nhóm tối tiểu theo bao hàm ở b khi và chỉ khi max C(J bỏ một thành viên) ≤ b < C(J). Chẳng hạn Bioresponse panel 0, hai so sánh đầu tiên cần riêng 379 và 341 hàng, cùng nhau cần 459. Do đó xung đột tối tiểu từ 379 đến 458. Mức dưới 379 vẫn không thể xác nhận cả hai, nhưng ít nhất một thành viên đã tự bất khả thi.

[E356](../results/E356/conflicts.csv) có đủ 36 khoảng chính xác cho **hai so sánh đầu của mỗi panel 10 cặp**, độ dài 25–249 mức nguyên. E349 chỉ đủ 33 bộ ngưỡng. E350 chưa giải quyết ba ca thiếu. E351–353 nâng lên 34, E355 xử lý hai mức biên cuối bằng duyệt hoán đổi theo giá nguyên. E356 kiểm chứng lại 108 ngưỡng. Không suy rộng tới mọi nhóm. Đọc chứng cứ E353 cùng bản vá E355 và mã E356.

## C · Phân cấp hữu hạn

Nếu một cách hoàn thành z đảo phán quyết, tập hàng được chọn phải chứa ít nhất e+1 vị trí khác với z, với e là số lỗi cho phép. Điều kiện này cho mọi z sai là cần và đủ. Mỗi phản ví dụ loại ít nhất một tập ứng viên. Dừng sau hữu hạn bước vì chỉ có 2^n tập. Cận chi phí có thể đứng yên dù tập ứng viên nhỏ đi.

E343 dùng 40 panel 7 hàng, 4 cặp có đồng hạng, chi phí 1–4, e từ 0 đến 2. E356 tái kiểm 4.055 bước thu hẹp nghiêm ngặt. So trực tiếp trên mọi completion, khớp 15.360 tập theo mức lỗi, 1.920 chi phí nhóm, 2.160 ô ngân sách và 708 khoảng tối tiểu không rỗng. [Gói tái kiểm](../results/E343/packets.json). Chi phí lớn hơn tổng chi phí một đơn vị là ký hiệu bất khả thi. Thuật toán đầy đủ trên miền hữu hạn vẫn có chi phí mũ. Chưa dùng vét cạn trên 1.024 hàng.

## D · Chịu lỗi nhãn

Cho phép tối đa e sai lệch trên các hàng đã chọn, các hàng ẩn tùy ý. E357–360 tách thay đổi ròng số dương đã thấy khỏi số dương ẩn. Mỗi bước dịch số dương tối ưu cần xét hai chỉ số kề nhau cho phần đã thấy. Phần ẩn dùng đường bao dưới các đường thẳng. Hai cực trị và hai cách hoàn thành đạt chúng tính được trong O(n log n), O(n) sau sắp xếp, bộ nhớ O(n) mỗi cặp. Phần chứng minh nằm ở mục 11 bản thảo.

| Số lỗi tối đa | 1 | 2 | 5 | 10 |
|---|---:|---:|---:|---:|
| Tập hàng ban đầu, ≤716 nhãn | 508 | 425 | 329 | 244 |
| E348 tìm lại, gồm tái dùng tập trước | 767 | 730 | 646 | 506 |
| E352 đối chứng LP cùng số đề xuất | 704 | 621 | 466 | 288 |
| E352 điều chỉnh theo lỗi | 766 | 729 | 644 | 505 |
| E361 dùng đủ 1.024 nhãn | 1.036 | 987 | 895 | 655 |

Các số đếm trên 1.080 phán quyết có phụ thuộc. E348 là tìm nghiệm khả thi. Dùng E352 để đánh giá đóng góp riêng, với cùng số đề xuất mỗi panel, có phương án quay về tập gốc. Không so thời gian vì đối chứng tái sử dụng đề xuất. Chênh lệch trung bình mỗi nguồn có khoảng bootstrap 95% lần lượt [2,61; 4,22], [4,44; 7,56], [8,00; 11,67], [10,28; 13,94]. Đây là khoảng riêng lẻ trên dữ liệu phát triển. [Đối chứng](../results/E352/control.csv) · [Số lỗi ít nhất làm đảo quyết định](../results/E361/radii.csv). Số 0 nghĩa là đã có phản ví dụ không cần sửa nhãn đã thấy. 1.025 là ký hiệu không thể đảo.

**HOLD về khả năng chuyển sang dữ liệu khác.** [E359](../results/E359/tables.csv) sử dụng lại 10 bảng E331. Mỗi nhánh có 4 thứ tự, ngân sách chẵn 0–64, không có tập dự phòng. Tổng chênh lệch +142, +76, +25 ở e=1,2,4. Tại e=4 chỉ hai bảng cải thiện, khoảng bootstrap theo bảng [0; 6,2]. Không coi đây là holdout mới.

[Đo thời gian E360](../results/E360/timing.csv) dùng 36 panel 10 cặp, 716 hàng đầu cố định. Trình C++ trả cả nhân chứng, đối chiếu 184.320 cực trị nhỏ và 3.600 cực trị lớn. Nhanh hơn NumPy ở e=10,100,716, chậm hơn ở e=0,1. Bản Python E358 chậm hơn cả năm mức. Giới hạn API native là 1.024 hàng, 20 cặp, đầu vào d là hiệu hai midrank đã nhân đôi. Không có tuyên bố nhanh hơn cho toàn bộ solver.

## Tái lập từ thư mục gốc

Dùng Python 3.12 với v3/requirements.txt và g++ C++17. Đặt OPENBLAS_NUM_THREADS=1 và OMP_NUM_THREADS=1. Không bật -O. Điểm E244 phải ở /tmp/scores244 và khớp 18 hash đã khóa. Các tệp điểm không được đưa lên Git. Xem [hướng dẫn gốc](../v5/README.md).

- python v6/snapshot.py xuất mã Git và bằng chứng vào thư mục tạm. Chạy lại E346 và E356, đối chiếu từng byte nhóm còn lại và khoảng xung đột. Không huấn luyện lại E244.
- python v6/timing.py 360 đo lại E360. Chỉ chạy trên bản sao vì mã ghi timing.csv. Bản thảo biên dịch bằng python v6/paperbuild.py với latexmk và các lớp nguồn v3–6.
- Các bước xây dựng và chạy thí nghiệm có ID riêng trong EXPERIMENTS.md. E345 lỗi trùng tên mô-đun và E345b đã khắc phục. E352 và E353 có thời gian chồng nhau, bản ghi hoàn thành E352 đã được đồng bộ lại từ commit f0a2345.

## Xác nhận trên 20 bảng bổ sung

[E365b](../results/E365b/tables.csv) và [E366](../results/E366/paired.csv) kiểm riêng 20 bảng chưa dùng trong E331. Danh sách, biến đích và cột bỏ nằm trong [fresh.py](fresh.py), hash ở [log](../results/E365b/log.txt). E365 lỗi cú pháp trước tải, đã sửa và khóa lại trước E365b. Bỏ boot/urine vì không qua bước kiểm điều kiện và Ecdat/Smoking vì HTTP 404. Không bỏ bảng có hiệu ứng 0. Mỗi nhánh dùng 4 đề xuất LP, cùng 33 ngân sách chẵn. Hai trình kiểm khớp trên 15.840 tập được đánh giá.

| Lỗi | Tổng danh nghĩa → điều chỉnh | Tăng trung bình mỗi bảng [CI 95%] | Bảng tăng / hòa / giảm | Có thể chứng nhận với đủ nhãn |
|---|---|---|---|---|
| 1 | 386 → 633 | 12,35 [8,30; 16,45] | 15 / 5 / 0 | 33/80 |
| 2 | 138 → 295 | 7,85 [3,60; 12,45] | 9 / 11 / 0 | 17/80 |
| 4 | 23 → 64 | 2,05 [0; 4,50] | 3 / 17 / 0 | 4/80 |

Tổng cộng dồn theo ngân sách, một phán quyết có thể được đếm nhiều lần. Khoảng bootstrap 10.000 mẫu theo bảng, seed 365. Mỗi bảng hòa đều có trần bằng 0. Không có phương pháp chọn tập con nào có thể bảo đảm nhiều hơn tập đầy đủ trong mô hình lỗi này. Vẫn HOLD tuyên bố vượt ở cả ba mức. Mẫu có thể phụ thuộc, không khuyến nghị sử dụng biến nhân khẩu cho quyết định cá nhân.

E364 khớp từng byte hai tệp tái kiểm trên bản xuất Git 4f430a0, dùng lại điểm E244. E367 bổ sung phần xác nhận mới vào bản thảo.
