# Lộ trình quyết định AUROC sau E020

## A1 · Khóa trước E021

Đầu ra mới là khoảng chính xác của chênh AUROC trung bình có hướng trên mọi nhóm người đọc và mọi cách sửa tối đa k nhãn chưa xác minh. So với hai đường cơ sở là chỉ dùng nhóm đầy đủ và lấy hiệu hai khoảng AUROC riêng (có thể chọn hai bộ nhãn trái nhau). Đầu ra phải có nhân chứng đạt hai đầu mút, cập nhật được sau khi xác minh ca. Không dùng số ca tiết kiệm E018 làm kết quả mới.

- Franken và VanDyke là dữ liệu phát triển ghép cặp. Soh là bộ bổ sung, so hai nhóm AU và SG, giữ các ca đủ điểm của mọi người, báo số loại. Bỏ từng người trong nhóm tương ứng và giữ nguyên nhóm còn lại. Không sử dụng Kundel vì thiết kế khác. Định hướng theo dấu chênh toàn nhóm ban đầu và cố định khi sửa nhãn. Chỉ phân tích độ nhạy hồi cứu.
- k=2 duy nhất. Ngưỡng chính 0,01 AUROC chỉ để thử quyết định, chưa có cơ sở lâm sàng. Ngưỡng 0 mô tả phụ. Tính trên toàn nhóm và từng lần bỏ một người. Kiểm tra lúc đầu, sau khi khóa ca đầu đúng và sau khi sửa ca đầu. Không chọn ca theo kết quả.
- Kỹ thuật đạt nếu sai số tuyệt đối hai cực trị ≤1e−10, mọi nhân chứng đúng, không có chứng nhận sai ở cả 9 trạng thái khi so vét cạn bằng đếm so cặp. Đo thời gian lõi JS trên máy này, mục tiêu <1 giây mỗi trạng thái. Không suy rộng sang thiết bị khác.
- Ứng dụng thăm dò đạt nếu ở trạng thái đầu, khoảng chung hẹp hơn ≥20% so với hiệu khoảng riêng ở ít nhất 2/3 bộ và có ít nhất một bộ đổi quyết định tại 0,01 so với một đối chứng. Hẹp hơn tính bằng 1−độ rộng chung/độ rộng đối chứng. Báo riêng Soh. Không đổi ngưỡng hậu nghiệm.

## A2 · Bản web ngoại tuyến

Mở HTML cục bộ, nạp dữ liệu giả lập và tệp JSON, hiển thị khoảng và nhân chứng, khóa hoặc sửa nhãn, hoàn tác và xuất báo cáo. Phải chặn đầu vào thiếu điểm, nhóm thiếu người, ngân sách làm rỗng lớp và sửa vượt trần. Kiểm Chromium hai chiều rộng 390/1280, không tràn ngang, không yêu cầu mạng, không lỗi JS. Không đưa dữ liệu bệnh nhân lên Git.

## A3 · Điều kiện để đổi quyết định chọn đề tài

Cần đồng thời rà soát toàn văn về extrema of paired AUC under label uncertainty, partial identification, imperfect reference, ROC sensitivity analysis và MRMC, phản biện chứng minh độc lập, so sánh với đối chứng mạnh dùng chung nhãn, xác nhận ngoài trên ≥2 nghiên cứu có nhãn tái thẩm định và ngưỡng do chuyên gia đặt trước. Đánh giá workflow bằng thử nghiệm có người dùng, tiêu chí đề xuất giảm ≥20% thời gian trung vị với CI ghép cặp 95% có cận dưới >0 và không tăng chứng nhận sai. Không coi giao diện hoặc độ hẹp so với khoảng riêng là bằng chứng vượt SOTA. Dừng dò trên cùng mẫu khi hết tiêu chí, giữ cả kết quả âm.

## A2b · E025 khóa trước chạy, thăm dò sau E021

Mục tiêu là chọn một ca sao cho độ rộng lớn nhất sau hai kết quả thẩm định là nhỏ nhất. k=2, trạng thái đầu ba bộ A1. Chỉ xét hiệu đối xứng của hai nhân chứng cực trị. So với duyệt mọi ca và cả hai kết quả bằng cùng lõi đã kiểm A1. Yêu cầu sai số giá trị ≤1e−10, ≤2k ứng viên, không tăng độ rộng. Đối chứng chọn ca có |chênh hạng trung bình| lớn nhất toàn nhóm, phá hòa theo chỉ số nhỏ. Tín hiệu thực hành nếu giảm thêm ≥5 điểm phần trăm độ rộng ban đầu ở ≥2/3 bộ so với đối chứng. Không thay tiêu chí A1. Kiểm lại giao diện ngoại tuyến A2 sau tích hợp.

## A2c · E027 thăm dò chọn hai ca cùng lúc

Sau E025 hòa, thử duy nhất lô 2 ca cố định trước khi đọc kết quả, k=2. Tối thiểu hóa độ rộng xấu nhất sau thẩm định, đối chứng hai chênh hạng tuyệt đối lớn nhất và chọn tuần tự theo giảm độ rộng xấu nhất nhưng khóa cả hai ca trước khi xem nhãn. Dùng nhánh cận theo cặp nhân chứng, kiểm bằng duyệt mọi cặp trên 30 mẫu giả lập 8 ca, 3 người mỗi bên, điểm 1..5, hai thiết kế xen kẽ, seed 2701. Sai số ≤1e−10. Báo 3 bộ cũ, yêu cầu giảm thêm ≥5 điểm phần trăm độ rộng ban đầu so với đối chứng tốt hơn trên ≥2/3 bộ. Dừng mở rộng ngân sách trên cùng bộ kể cả khi âm.

## Sau E027 · Giới hạn bằng chứng

[Tải tệp HTML](audit_web/AUROC.html) bằng Download raw file, mở trong trình duyệt hỗ trợ tệp cục bộ. Mẫu giả lập và định dạng nằm trong tệp. Không cần máy chủ. Khi thay mã, ghép core.js vào index.html như test_ui.py và xuất lại bản đóng gói. Web hỗ trợ một bước, chọn lô ở batch.js là nguyên mẫu nghiên cứu. Chưa có thử nghiệm với bác sĩ. Chromium quản trị chặn mở file:// nên E024 và E026 nạp nội dung tệp trong bộ nhớ khi tắt mạng.

### Khoảng chính xác

Với nhóm cố định, d là hiệu hai hạng trung bình theo người đọc (hạng bắt đầu từ 1, lấy trung bình khi hòa), hướng giữ cố định. Với nhãn y sau cập nhật và p ca dương, Δ=d·y/[p(n−p)] do phần tam giác của Mann–Whitney triệt tiêu. Khi còn b lỗi, cố định u ca âm chuyển dương và v ca dương chuyển âm, u+v≤b. Mẫu số chỉ phụ thuộc p+u−v. Tìm cực tiểu bằng u giá trị d nhỏ nhất ở lớp âm và v giá trị d lớn nhất ở lớp dương trong các ca chưa khóa. Đảo thứ tự cho cực đại. Xét mọi u,v và mọi nhóm cho cực trị đạt được cùng nhân chứng. Sau khi có d, chi phí sắp xếp và tổng tiền tố là O(n log n + b²) mỗi nhóm. Đây là hệ quả của công thức hạng và sắp xếp, không nhận hai công cụ này là mới. Khoảng bao cực trị không hàm ý mọi giá trị giữa hai đầu đều đạt được.

### Chọn ca theo độ rộng xấu nhất

Gọi W(S) là độ rộng lớn nhất trên các kết quả kiểm tra khả thi của tập S. Mỗi kết quả giữ những kịch bản có cùng trạng thái lỗi trên S. Chọn một kết quả có độ rộng W(S), cùng hai kịch bản đạt hai đầu, có tập lỗi F và G. Nếu các ca bổ sung không gặp hiệu đối xứng của F và G thì hai kịch bản vẫn cho cùng kết quả trên tập mở rộng. Không thể giảm W(S), vì thêm thông tin cũng không thể làm tăng W. Do đó mọi cải thiện nghiêm ngặt phải chọn ít nhất một trong tối đa 2k ca phân biệt hai đầu. Nếu tập này rỗng, bất định do nhóm người đọc có thể làm kiểm thêm nhãn vô ích.

Đệ quy với mỗi ca đó cho đến ngân sách s, lưu cả giá trị tại nút hiện tại. Nếu tồn tại lô tốt hơn, ít nhất một nhánh giữ được lô đó. Quy nạp theo số ca còn lại cho nghiệm tối ưu của lô cố định trước khi xem nhãn. Số nút tối đa là tổng (2k)^j với j từ 0 đến s, mỗi nút xét tối đa 2^s kết quả kiểm tra. Đây không phải chính sách thích nghi nhiều bước. Mẫu lập luận gần hitting set, phân biệt giả thuyết và tìm kiếm phân nhánh theo nhân chứng. Cần tra cứu cả test cover, value of information, minimax active querying và parameterized hitting set trước khi nhận quyền ưu tiên.

### Quyết định

- [E021](results/E021/ranges.csv) đạt 9/9, hẹp hơn 38–62% ở trạng thái đầu so với khoảng riêng. Đối chứng này bỏ qua tính phụ thuộc nhãn. Không đổi quyết định chính ở 0,01. VanDyke toàn nhóm có cận dưới +0,00631 nhưng khi bỏ từng người có thể xuống −0,00700. Đây là thay đổi kết luận ở ngưỡng phụ 0.
- [E025](results/E025/next.csv) chỉ xét 4 ca mỗi bộ, khớp duyệt hết, hòa chính sách chênh hạng. [E027](results/E027/pairs.csv) khớp 30/30 mô phỏng. Trên dữ liệu thật chỉ xét 15 tập mỗi bộ kể cả nút rỗng, cùng độ rộng với chọn tham lam. Không diễn giải số nút thành thời gian giảm tương ứng.
- Nguồn [MRMCaov](https://github.com/cran/MRMCaov/tree/master/data), kiểm hash trong audit_rank.py và audit_web/check.py. Soh là nhóm người đọc khác nhau, chỉ dùng 55/60 ca đủ điểm. Cả ba là điểm thật với lỗi giả định. Không suy luận bệnh nhân cụ thể bị gán nhãn sai. Chưa có lợi ích thực địa đủ để chốt A3. Không chấm điểm novelty dựa trên số chức năng.
