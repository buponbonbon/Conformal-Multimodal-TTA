# Neurocomputing · GO cho pilot, chưa nộp
E116 truy vấn Crossref theo độ liên quan, chọn thủ công 43 DOI khác nhau trong 160 lượt theo tạp chí, xem cả 33 lượt ngoài bộ lọc ISSN. Đây là mẫu có chủ đích từ 2024, không phải 43 bài mới nhất theo ngày. Tệp screen.tsv chỉ ra từng dòng gốc và vai trò. Truy vấn ngoài tạp chí có độ chính xác thấp. E117 có 4/10 tóm tắt Neurocomputing qua OpenAlex và 2/3 nguồn khác. Số 0 nghĩa là thiếu dữ liệu.
- [3D](https://doi.org/10.1016/j.neucom.2026.133587) so sánh phát hiện nhiễu thực tế và nhân tạo. Cần tách kết quả NIH khỏi giả lập.
- [Ảnh viễn thám](https://doi.org/10.1016/j.neucom.2026.134891) ước lượng và xếp hạng nhiễu nhãn, benchmark mở. Cần đối chứng cùng ngân sách.
- [Meta-evaluation](https://doi.org/10.1016/j.neucom.2026.132651) kiểm tra bảy metric giải thích trên bốn tập với ba phép thử. Nên có kiểm định độc lập và ca không thể chứng nhận.
- [ROC đa lớp](https://doi.org/10.1016/j.neucom.2024.127520) chỉ có tiêu đề về so sánh phi tham số. Phải đọc toàn văn trước khi chốt claim. Không tính làm một trong ba bằng chứng trên.
- [Kuboyama](https://doi.org/10.48550/arXiv.2609.18622) đã có khái niệm tập nhãn đủ nhỏ nhất cho AUGRC. [Goyal](https://doi.org/10.5281/zenodo.23812960) đã xét đảo thứ hạng với ngân sách sửa nhãn. Không nhận ưu tiên cho chứng nhận xếp hạng hoặc tối thiểu hóa nhãn nói chung. Giữ phạm vi biên dương đồng thời AUROC và Fβ, nhãn tự do ngoài tập và giới hạn sai trong tập. Không thấy đối chứng trùng toàn bộ ở mức dữ liệu đọc được.
- Có sẵn sklearn với ba nguồn và hai kiến trúc MLP, solver metric/interval.py cùng oracle độc lập. Đủ điều kiện đầu tư thử theo criteria.md. Còn thiếu xác minh JCR, phí, toàn văn và thử ngoài mẫu.

## Quyết định sau E120 · Dừng trước khi chuyển bản thảo
Đạt tiêu chí đầu tư thử. Chưa đạt tiêu chí chuyển giao. Không suy ra xác suất được nhận.

| Mẫu | Tối ưu | Bất khả thi | Kế hoạch chung | Hợp tùy cách phá hòa | Hợp tốt nhất |
|---|---:|---:|---:|---:|---:|
| Breast cancer |6|6|290|295|290|
| Wine |5|7|95|95|95|
| Digits |6|6|896|1007|902|
| Australian |2|10|136|138|136|
| German |2|10|265|271|265|

E118 chỉ kết luận được 30/36. E119 chạy lại bằng C++ từ đầu, khép cả 36 ô và xác nhận các tập trả về bằng kiểm tra độc lập. E120 trên cùng 36 ô và 24 ô mới. Không cộng ba lần. Ở pilot, 1281 so 1397 (8,30%) thành 1281 so 1287 (0,47%) khi kiểm soát phá hòa. Hai bộ mới 401 so 401, dưới 5%. German không có ô MLP với MLP khả thi. Toàn bộ 1682 so 1688 (0,36%), chỉ Digits có tiết kiệm. Đây là tổng lượt theo cấu hình, các tập trùng nhau.

Cùng ngân sách tối thiểu của từng ô khả thi, chọn theo bất đồng đạt 0/21 và ngẫu nhiên 0/420. Đây là kiểm tra hồi cứu, bộ tối ưu thấy nhãn lịch sử còn hai quy tắc đơn giản chỉ dùng điểm hoặc thứ tự ngẫu nhiên. Hợp tốt nhất là đối chứng mạnh hơn. Chỉ 3/30 ô giữa hai mạng MLP đạt bảo đảm, so với 18/30 khi đối thủ là cây nông. Bất khả thi nghĩa là ngay cả mở hết nhãn cũng không bảo đảm cả hai biên đã định với chiều và r cố định. Không suy ra mạng yếu hơn hay kiểm toán lãng phí. Chỉ dùng hai kiến trúc MLP, ba seed phụ thuộc, không đại diện CNN hay Transformer.

Vẫn có thể nghiên cứu phát hiện sớm kết luận không đủ bằng chứng nếu đánh giá trên luồng nhãn mới, đối chứng được dùng cùng thông tin, đo quyết định thay đổi và chi phí kiểm thực. Chưa chứng minh lợi ích đó. Không thay đổi tiêu chí để cứu kết quả.
