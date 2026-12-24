# E057–063 · Đánh giá sau truy cập chỉ mục học thuật

**Quyết định** Giữ bài toán chọn tập thẩm định cho AUROC ghép cặp với biên dương, sai số còn lại và trần theo quy mô. Chưa nộp JBHI. Không tuyên bố lần đầu xác định ngân sách nhãn, chứng nhận thứ hạng hay chứng minh đọc thêm gây hại. Việc đảo chiều do tập bất định thay đổi. Thế mạnh hiện tại là cận có thể kiểm chứng và ví dụ hữu hạn trên bảng thật.

## Nguồn và độ phủ

- [E057](../E057/access.txt) Crossref, OpenAlex, PubMed, Europe PMC dùng được. DBLP trả thử thách tự động, Semantic Scholar giới hạn tốc độ. Zenodo từ chối IP, dùng DataCite và kho tác giả.
- [E058](../E058/registry.csv) chứa cả ứng viên không khớp khi tra theo tên. Dùng [bảng đã đối chiếu](../../paper/doi-audit.csv) để trích dẫn. 47 DOI gốc khớp tiêu đề chuẩn hóa, thêm Yang và Gorji cùng 6 bài báo Crossref. 4 hồ sơ dự thảo/gói nghiên cứu tra qua DataCite, cả bốn khớp sau khi thử lại. Sáu bài hội nghị giữ hồ sơ gốc, hai kho dữ liệu tách riêng. Không coi DOI là bằng chứng đã bình duyệt. HiGHS trực tuyến 2017, số in 2018.
- [Mã tìm](../../stress/search.py), [E059](../E059), [E060](../E060), [E061](../E061). 307 dòng OpenAlex tìm chung, 43 theo tên, 77 Europe PMC tìm chung và 101 theo tạp chí, có trùng và nhiều kết quả ngoài chủ đề. Đây là sàng lọc có giới hạn theo thứ tự xếp hạng, không phải 528 bài độc lập hoặc tổng quan hệ thống. Chọn đọc sâu theo độ sát câu hỏi và lần theo tài liệu tham khảo. Không suy ra quyền ưu tiên từ sự vắng mặt của một kết quả.

## Phản biện mạnh nhất

| Nguồn | Phần trùng | Phần cần chứng minh riêng |
|---|---|---|
| [Kuboyama, 2026](https://arxiv.org/abs/2609.18622), bài đầy đủ, mục 4–5 | Ngân sách trước khi có nhãn, tập đủ nhỏ nhất, LP phủ nhiều ứng viên và dừng chính xác theo AUGRC | Biên AUROC dương làm phát sinh p(n−p) phụ thuộc nhãn, ngoài tổng trọng số cố định. Khi biên bằng 0 và hai lớp tồn tại, lợi thế phân biệt giảm mạnh. |
| [Goyal, 2026](https://github.com/dvgyl/ranking-certificates/tree/386eb7856e3dc6ec56f6ad7c7c36e6123d67bd72), bản chính và kiểm tra phụ lục | Chứng nhận thứ hạng dưới tập sửa nhãn chung, biên, giới hạn tính toán | Goyal xét tổng trọng số đảo chiều accuracy trên tập đã đánh dấu. Mục tiêu ở đây là chọn tập cần đọc để mọi cặp qua biên, nhãn còn lại tự do. Không nhận đóng góp chung về đảo chiều đồng thời. |
| [Li, 2026](https://arxiv.org/abs/2612.01729), bản v2 | Chứng nhận AUC với xác minh một phần, ngân sách | Li chặn AUC Bayes theo mô hình đo lường và biến cố tin cậy. Ở đây điểm của hai mô hình và bảng được cố định. |
| [Wang và cộng sự](https://arxiv.org/abs/2610.24347) | Tối ưu tình huống xấu nhất khi tử và mẫu liên hệ, nhân chứng và chi phí | nDCG từ đánh giá thứ tự cặp khác với tham chiếu nhị phân chung. |
| [Gorji và Rubin](https://doi.org/10.1609/aaai.v36i5.20507), [Yang và cộng sự](https://doi.org/10.1145/3580305.3599356), tóm tắt | Bằng chứng đủ dưới ràng buộc và khái niệm fragility | Không nhận khung logic hay tên gọi là mới. Yang đo độ lớn sai lệch, không phải số nhãn tối thiểu để mất bảo đảm. |

**Nguy cơ còn lại** Một reviewer có thể quy phần lớn đóng góp về mở rộng bài toán phủ của Kuboyama. Phải so trực tiếp cận LP trên trường hợp trọng số cố định, nêu rõ điểm cận đó mất hiệu lực, và so sánh phương pháp ngẫu nhiên ở cùng mức rủi ro trước khi tuyên bố ưu thế. Không suy rộng độ khó khi số đối chứng biến thiên sang đúng hai đối chứng.

## Chọn tạp chí dựa trên các bài đã xuất bản

1. **Statistics in Medicine** gần nhất với câu hỏi hiện tại. [Sun và cộng sự](https://doi.org/10.1002/sim.70327) ước lượng ROC khi chuẩn không hoàn hảo, [Zou và cộng sự](https://doi.org/10.1002/sim.70377) hiệu chỉnh bằng mẫu đọc hồ sơ, [Wu](https://doi.org/10.1002/sim.10109) tính cỡ mẫu so sánh hai xét nghiệm khi thiếu chuẩn. Cần giải thích rõ vai trò của cận tất định bên cạnh suy luận thống kê.
2. **Journal of Biomedical Informatics** nếu nhấn mạnh quy trình kiểm toán tái lập qua nhiều bối cảnh. [Cabanillas Silva và cộng sự](https://doi.org/10.1016/j.jbi.2024.104692) đánh giá sai lệch qua nhiều bệnh viện. Nên bổ sung nghiên cứu sử dụng ở cơ sở độc lập.
3. **IEEE JBHI** vẫn có độc giả quan tâm nhiễu nhãn, ví dụ [Wang và cộng sự](https://doi.org/10.1109/JBHI.2023.3237033) tập trung huấn luyện. Web chạy đúng chưa chứng minh thay đổi quyết định người dùng. Tham chiếu thực hành hữu ích là [đánh giá võng mạc trên dữ liệu thực](https://doi.org/10.2196/52506).

Xếp hạng trên là đánh giá phù hợp theo một số công trình, không phải ước lượng xác suất trúng tuyển.

## E062 · Ranh giới RSNA

[Chứng cứ tính toán](../E062/summary.json) và [mã](../../stress/refine.py). Cùng nhãn lịch sử, hai chênh AUROC phải >0,01. Ở 1,61%, 16.433 ca cho phép floor(0,0161 × 16.433) = 264 lỗi. Hai phép tính trên cùng bảng kiểm cả 265 lỗi, một phép gộp chi phí biên, một phép tối ưu tiền tố. Đây là cận trên chi phí. Ở 1,70% chia đoạn ngân sách, kiểm tại đầu trên mỗi đoạn với trần ở đầu dưới. Dưới 12.454 dùng cận E043, từ 16.824 đã cho phép 286 lỗi đủ phá chứng nhận ngay cả khi kiểm toàn bộ với trần đó. Xem S11 cho các đoạn còn lại. Tính đơn điệu theo tỷ lệ tại kích thước cố định cho phép ngoại suy ra ngoài hai đầu. Độ rộng còn 0,09 điểm phần trăm, giảm 77,5% từ 0,40. Không tuyên bố nghiệm chính xác, không thay kết quả lưới web E056 và không coi đây là nhóm bệnh nhân mới.
