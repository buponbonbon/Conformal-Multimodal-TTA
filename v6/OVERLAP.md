# Đối chiếu novelty A–D

Phạm vi rà soát có mục tiêu, không phải tổng quan hệ thống. Tên đã trích và khóa BibTeX nằm trong [references.bib](paper/references.bib). [Đối chiếu V3](../v3/CLAIMS.md) và [V5](../v5/DECISION.md) vẫn áp dụng.

| Hướng | Kết quả đã công bố | Phần cần bảo vệ trong V6 |
|---|---|---|
| A | [Kuboyama, Định lý 2–3](https://arxiv.org/abs/2609.18622) dùng covering để cố định người thắng AUGRC và cận prelabel. | Tối đa số quyết định AUROC có thể chọn đồng thời, cùng hàng ẩn và số dương thay đổi. Phân hoạch slope nguyên và duyệt hoán đổi chỉ dùng để khép ngưỡng còn thiếu. |
| B | [Audemard và cộng sự, Định nghĩa 1](https://www.ijcai.org/proceedings/2022/0091.pdf) kiểm tối tiểu bằng bỏ từng literal. [Selvey và cộng sự, Định nghĩa 2](https://www.ijcai.org/proceedings/2023/0605.pdf) giữ nhiều quyết định qua mọi completion. | Xóa một so sánh và xác định cả khoảng ngân sách nguyên của xung đột. Công thức khoảng là hệ quả của tính di truyền. Đóng góp thực nghiệm là chứng cứ ở hai phía của từng ngưỡng. |
| C | [La Malfa và cộng sự, Minimum Hitting Set](https://www.ijcai.org/proceedings/2021/0366.pdf) lặp tối ưu chi phí và thêm tập sai khác do phản ví dụ. | Mức phủ e+1 cho nhóm verdict dưới lỗi nhãn. Với e=0 quay về hitting set. Không nhận phát minh vòng lặp, multicover hay hội tụ hữu hạn. |
| D | [Felzenszwalb và Huttenlocher, Định lý 2.1](https://doi.org/10.4086/toc.2012.v008a019) dùng đường bao để tính biến đổi khoảng cách thời gian tuyến tính. | Kết hợp hai phần phụ thuộc dịch chuyển số dương, gồm tối ưu số nhãn đổi bằng hai chỉ số kề nhau và đường bao cho hàng ẩn. Trả hai completion đạt cực trị theo đúng quy tắc đồng hạng AUROC. |

## Rủi ro chưa giải quyết

- [Goyal](https://doi.org/10.5281/zenodo.23812960) chồng chéo trực tiếp về xếp hạng khi có lỗi nhãn. E362 lấy được mô tả DataCite về 12 nhãn bị đánh dấu, 20 ví dụ tổng hợp và chứng thư primal/dual. Zenodo trả 403 khi lấy gói. Chưa xác minh toàn văn để loại trừ thuật toán tương đương.
- [Satoh–Uno](https://doi.org/10.1007/11811220_30) chồng chéo về giải thích tối tiểu. E341 ghi OpenAlex closed và lỗi 503 tại Springer. Chỉ xác nhận metadata. Không suy luận thiếu đóng góp từ việc thiếu toàn văn.
- Các kết quả không đúng chủ đề và các URL lỗi trong E341, E343 không được dùng làm căn cứ. Các mục lân cận trong chỉ mục IJCAI cũng không được coi là công trình liên quan nếu sai nội dung.

Dữ liệu rà soát gồm [E341](../results/E341/log.txt), [E343](../results/E343/prior.json), [E345b](../results/E345b/prior.json), [E358](../results/E358/prior.json), [E362](../results/E362/sources.json). Không chấm điểm ưu tiên. Phần có cơ sở nhất để phản biện là tính đúng và độ phức tạp của oracle cho hai nguồn bất định cùng lúc.
