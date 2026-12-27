# ESWA · NO-GO cho thử nghiệm tái sử dụng chứng thư

Giữ bản Applied Intelligence ở thẻ audit-v1.0. Không chuyển tạp chí hoặc nộp bài dựa vào thử nghiệm này. [Giao thức](PROTOCOL.md) được chốt trước E193. Các ngưỡng là điều kiện đầu tư nội bộ.

## Kết quả chính

Mỗi nguồn có 2.048 ca, một cây đối chứng cố định và 19 mô hình ExtraTrees, mỗi mô hình có 10 checkpoint huấn luyện. Cần xác định cho từng cặp và từng checkpoint liệu AUROC vượt đối chứng hơn 0,01 hay không. Mọi cách điền các nhãn chưa mở phải đồng ý. Tất cả chính sách được giữ nhãn qua các lần cập nhật. Đây là replay cùng tập ca, không có sai số sau kiểm tra, không đánh giá đồng thời F-beta, thay đổi quần thể hay lợi ích lâm sàng.

| Nguồn | Max | Sum | Đề xuất | Cận dưới mọi chính sách | Chứng thư chuyển được / 171 |
|---|---:|---:|---:|---:|---:|
| a9a |1974|1979|1974|1872|164|
| cod-rna |2013|2003|2006|1952|141|
| ijcnn1 |2048|2048|2048|2009|136|
| mushrooms |1964|1944|1951|1417|130|
| phishing |2041|2040|2041|1957|159|
| svmguide1 |1992|1962|1965|1851|154|
| w8a |1961|1961|1961|1812|159|
| **Tổng** |**13993**|**13937**|**13946**|**12870**|**1043 / 1197**|

Max lấy ảnh hưởng hạng tuyệt đối lớn nhất, Sum cộng ảnh hưởng của mọi cặp chưa quyết định, phương pháp đề xuất chuẩn hóa từng cặp theo tổng ảnh hưởng còn lại trước khi cộng. So với Sum, mức tiết kiệm là −0,0646%, khoảng percentile bootstrap 95% [−0,1938%, +0,0642%] trên 7 nguồn với đối chứng được chọn cố định theo tổng. Thắng 1, hòa 2, thua 4. Khoảng này mang tính thăm dò, không điều chỉnh chọn đối chứng. 13.202 trong 13.946 nhãn của phương pháp mới được mở ngay phiên bản đầu, còn 744 nhãn ở 9 lần cập nhật. Sum lần lượt dùng 13.540 và 397. Không loại phiên đầu khỏi tiêu chí.

Đã chuyển 87,1% chứng thư ở thời điểm đổi phiên bản, giảm 1.043 trong 214.113 lần tính cận chính xác (0,49%). Tắt chuyển chứng thư giữ nguyên mọi truy vấn. Thời gian xử lý toàn bộ panel chính 4,30 giây so với 4,41 giây khi tắt chuyển và 3,50 giây cho Sum. Một lượt đo cục bộ gồm tính hạng và lập kế hoạch, chưa gồm huấn luyện, kiểm tra hậu nghiệm hoặc lao động con người. Không kết luận tăng tốc thực tế.

## Quyết định theo cổng

| Cổng | Nghiệm thu |
|---|---|
| ES1 | Chưa đủ. E193 có truy vấn timeout. E195 đọc bốn bài và metadata một gói nghiên cứu. Không tuyên bố đầu tiên. |
| ES2 | Đã chứng minh điều kiện đủ để chuyển và điều kiện quay về kiểm tra đầy đủ. Tính mới riêng của bất đẳng thức chưa được xác lập. |
| ES3 | Không đạt 10%. Cận dưới hậu nghiệm E200–201 cũng loại trừ ngưỡng này trong thiết kế hiện tại. |
| ES4 | 1/7, cần ít nhất 5/7. |
| ES5–7 | Đạt cả 5, 10, 20 mô hình, 10 phiên bản, 256 đến 2048 ca, đủ 3360 bản ghi, không timeout. |
| ES8 | Không đạt vì khoảng chứa 0. |
| ES9 | Có replay, đo chi phí và ablation. Dừng trước tích hợp web theo quy tắc đầu tư. |
| ES10 | Qua các kiểm tra đã chạy. 8960 quyết định cặp–phiên bản cho mỗi chính sách được kiểm tra lại bằng tính cận mới và nhãn đầy đủ. Kiểm tra độc lập 10000 cặp cực trị, 5000 phép chuyển và 100 bài nhỏ vét cạn cận dưới. |

## Lập luận và giới hạn

Với d là chênh lệch hạng trung bình nhân đôi, z là bảng nhãn và p là số dương, đặt M(z) = 50 d·z − p(n−p). Chứng nhận PASS nếu cận dưới nguyên của M dương, FAIL nếu cận trên không dương. Bảng một lớp cho M bằng 0. Với mỗi số nhãn dương bổ sung, lấy tiền tố nhỏ nhất hoặc lớn nhất của d trên ca chưa mở cho cực trị chính xác.

Nếu khoảng [L,U] đúng trước cập nhật và Δ = 50(d_mới−d_cũ), trên tập khả thi thu hẹp chỉ cần cộng tổng Δ của ca dương đã biết vào cả hai cận, cộng thêm tổng min(0,Δ) trên phần chưa biết vào L và tổng max(0,Δ) vào U. Điều này theo đẳng thức M_mới(z)−M_cũ(z) = Δ·z. Nếu khoảng còn cắt ngưỡng thì tính lại chính xác. Bỏ chứng thư khi tập ca thay đổi hoặc nhãn đã biết bị sửa.

### Cận dưới hậu nghiệm

Gọi x là vector chỉ thị hợp các ca đã kiểm tra qua mọi phiên bản, y là nhãn thật. Hợp này là chứng thư cho mọi so sánh cũ vì thêm thông tin chỉ thu hẹp tập khả thi. Với bảng tấn công a, bảng z = a + (y−a) nhân từng phần với x ở số hạng thứ hai cũng phải cho quyết định thật. Đặt q = tổng z.

* PASS. Chọn a_i bằng 1 khi d_i âm. Đặt l = tổng min(a_i,y_i), h = tổng max(a_i,y_i). Vì q² ≤ (l+h)q−lh nên (50d + l+h−n)·z ≥ 1+lh là cần thiết.
* FAIL. Đặt p = tổng y. Từ q² ≥ 2pq−p² suy ra (n−2p−50d)·z ≥ −p² là cần thiết. Chọn a_i bằng 1 khi hệ số này âm.

Thay z vào cho hệ Ax ≥ b. Với mọi trọng số nguyên không âm w và W dương, W tổng x ≥ w·b − tổng_i max(0,(Aᵀw)_i−W), do 0 ≤ x_i ≤ 1. E200 dùng HiGHS để tìm trọng số rồi làm tròn, E201 tính lại bằng số nguyên, không dựa vào tính tối ưu số thực. Cộng cận đã làm tròn lên từng nguồn được 12.870. Vì 90% của 13.937 chỉ cho phép tối đa 12.543 lượt, tiết kiệm nhiều nhất 7,66% so với Sum. Đây là cận trên, không phải kết quả của một chính sách. Chỉ áp dụng trên những bảng điểm, nhãn, cặp và tiêu chuẩn đã thử.

## Đối chiếu và tái lập

[Reusable holdout](https://doi.org/10.1126/science.aaa9375) quan tâm tính hợp lệ thống kê khi sử dụng lặp lại. [Active Testing](https://proceedings.mlr.press/v139/kossen21a.html) ước lượng tổn thất. [Contextual Active Model Selection](https://proceedings.neurips.cc/paper_files/paper/2024/hash/5966e7c5c017d8449d215faeb1db4173-Abstract-Conference.html) lựa chọn mô hình với chi phí nhãn. [Kuboyama](https://arxiv.org/abs/2609.18622) nghiên cứu chứng thư AUGRC, [Certifying Remaining AUC](https://arxiv.org/abs/2612.01729) nghiên cứu cận AUC cho kết quả được xác minh một phần. [Gói nghiên cứu xếp hạng](https://doi.org/10.5281/zenodo.23812960) chỉ được đối chiếu qua metadata. Chưa loại trừ chồng chéo incremental verification. Trang hướng dẫn ESWA trả 403. Không suy ra xác suất đậu tạp chí từ các tiêu chí nội bộ.

Trong bản sao thử nghiệm riêng dùng Python, NumPy, SciPy, pandas, scikit-learn, g++ và mạng tới LIBSVM. Chạy từ gốc dự án với thư mục đệm riêng, giữ bản lưu các đầu ra trước khi tái lập.

    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
    python eswa/train.py
    g++ -O3 -shared -fPIC eswa/repair.cpp -o /tmp/repair.so
    python eswa/check.py
    python eswa/run.py
    python eswa/report.py
    python eswa/tight.py
    python eswa/verify.py

E195 ghi lại lỗi hệ số ban đầu trong bộ đối chiếu, E199 ghi lỗi kiểu dữ liệu trước khi giải LP. E196 và E200 dùng lại đúng seed. Tệp JSON trong E201 là trọng số kiểm tra cận dưới cho dữ liệu gốc. Không dùng cờ --generate khi kiểm tra chứng thư đã lưu.
