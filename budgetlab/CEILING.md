# Verifiable Budget Limits for Joint AUROC Audits

**E241 · Giữ hướng nghiên cứu, chưa nộp ESWA.** Tập trung vào cận có thể kiểm tra độc lập. Đã đạt tiêu chí nội bộ cho 10 cặp. 20 cặp còn khoảng trống trên nửa kiểm tra. Không có chứng minh rằng đã chạm trần nghiên cứu hoặc ưu tiên công bố.

## Kết quả

[Thiết kế](PROOF.md) dùng 7 nguồn E194, 1.024 dòng mỗi nửa, 716 nhãn, một checkpoint cuối, so sánh tăng AUROC nghiêm ngặt trên 0,01. Mười cặp rời hoặc 20 cạnh vòng có chung mô hình. Nửa sau từng dùng trong các thử nghiệm cũ, cùng mô hình và nguồn, chỉ kiểm tra ổn định nội bộ. Bản khóa đầu E232 đạt 6 và 0 ô chính xác. E234–236 điều chỉnh trên nửa đầu. E237 giữ nguyên E236. Mỗi ô trả khoảng nguyên [L,U] cho số kết luận tối đa có thể chứng nhận nếu biết trước nhãn khi chọn mẫu.

| Lượt | Cặp | L=U | Tổng U−L | Đối chứng tốt nhất theo tổng độ rộng |
|---|---:|---:|---:|---:|
| E236 phát triển |10|6/7|1|3|
| E236 phát triển |20|5/7|4|38|
| E237 kiểm tra |10|6/7|1|2|
| E237 kiểm tra |20|3/7|5|34|

Đối chứng gồm xét từng cặp, trọng số đều, chuẩn hóa, và thích nghi với số dư lỏng. Đây là ablation nội bộ. Giới hạn mềm hai giây CPU một luồng, kiểm tra giữa các bước. Các bản phát triển không đồng nhất về chiến lược tìm nghiệm. [MILP bổ sung](../results/E237/milp.csv) dùng hai giây thời gian bộ giải, 11/14 chạm giới hạn, không tương đương tuyệt đối về CPU hoặc cách tìm nghiệm. Không tuyên bố vượt SOTA. [Kết quả E237](../results/E237/run.csv) và [kiểm tra độc lập](../results/E237/check.txt).

[E238](../results/E238/run.txt) chạy lại năm ô mở với tối đa 10 giây. Chỉ phishing 20 khép thêm. a9a mất một ở cận dưới khi chạy lại, do giới hạn thời gian làm thay đổi thứ tự tìm kiếm. Giao các khoảng hợp lệ giữ được kết quả tốt nhất. Không thay điểm E237 bằng thử nghiệm sau. Chưa đạt ngưỡng 5/7 ở 20 cặp. Không có bằng chứng tăng thời gian đơn thuần sẽ giải quyết hết.

## Chứng thư kiểm toán

Dựa trên [công thức đảo nhãn](HINDSIGHT.md), mỗi phán quyết j yêu cầu tổng tổn thất G của các dòng bỏ qua không vượt H. Với PASS, H bằng biên nguyên cộng bình phương giới hạn số lần đảo cùng hướng. Với FAIL chỉ cần biên nguyên. Điều kiện này cần, có thể lỏng. Với nhóm J và trọng số nguyên không âm w, nếu tổng 308 giá nhỏ nhất (giá dòng i bằng tổng wⱼGⱼᵢ) lớn hơn tổng wⱼHⱼ thì không thể chứng nhận đồng thời J. Mọi tập chứa J cũng bị loại. Trình kiểm tra đánh dấu tất cả tập chứa nhóm bị loại, kiểm tra mọi tập lớn hơn U đều bị loại. Cận dưới dùng 716 chỉ số và quét mọi số dương còn thiếu theo hạng để kiểm tra L kết luận với mọi cách hoàn tất. Không cần gọi MILP để xác minh. Cả hai cận phụ thuộc vào bảng lịch sử cung cấp. Việc kiểm chứng có chi phí m·2^m, hiện hỗ trợ m=10 hoặc 20. Tính toán trình duyệt dùng số nguyên trong miền chính xác binary64 với trọng số tối đa một triệu, 20 cặp, 1.024 dòng.

## Đối chiếu toàn văn E229

[Chỉ mục PDF và SHA256](../results/E229/index.txt). Phạm vi sáu công trình, không phải tổng quan hệ thống.

- [Kuboyama](https://arxiv.org/abs/2609.18622), Minimum certificates and their computation, đã dùng nhãn đầy đủ, phủ LP và dùng chung mẫu cho nhiều đối thủ. Không nhận là mới ý tưởng hậu kiểm, dùng chung nhãn hay cận ngân sách.
- [Deshpande và cộng sự](https://arxiv.org/abs/1303.0726) và [Gkenosis và cộng sự](https://arxiv.org/abs/1806.10660) đã phân biệt chi phí đánh giá, xác minh và chứng nhận trong các bài toán truy vấn. Khoảng so với người biết đáp án chứa lợi thế thông tin.
- [Navidi và cộng sự](https://arxiv.org/abs/1606.01530) và [Jia và cộng sự](https://arxiv.org/abs/2312.15357) nghiên cứu chi phí thích nghi theo tình huống và phản hồi nhiễu. Không nhận đóng góp chính là chiến lược truy vấn thích nghi.
- [Kossen và cộng sự](https://arxiv.org/abs/2103.05331) tập trung ước lượng rủi ro hiệu quả. Nghiên cứu này đòi phán quyết cố định dưới mọi cách điền nhãn.

Ứng viên đóng góp là kết hợp cận đảo nhãn có tỷ lệ lớp biến đổi, loại đồng thời các nhóm phán quyết, và bằng chứng hai phía cho tối đa số so sánh AUROC trên cùng ngân sách. Cần rà thêm maximum feasible subsystem, conflict hypergraphs, proof logging cho pseudo-Boolean optimization và các nghiên cứu AUROC thiếu nhãn trước khi khẳng định novelty. Đừng tách khỏi bản audit-v1.0 nếu không giải thích rõ phần kế thừa.

## Dùng công cụ ngoại tuyến

Mở audit.html để xem mẫu mô phỏng. Với Python có numpy và scipy, chạy từ thư mục chứa mã:

    OPENBLAS_NUM_THREADS=1 python export.py input.json verified.json

Tệp đầu vào có scores gồm 20 mảng × 1.024 điểm hữu hạn, y gồm 1.024 nhãn nhị phân, m bằng 10 hoặc 20. Dòng mô hình đầu trong từng cặp là ứng viên. Dùng Open JSON với verified.json. Tệp xuất chứa toàn bộ nhãn và điểm, phải giữ nội bộ. Kiểm tra tính nhất quán, không xác thực nguồn dữ liệu. E240 dùng Chromium nạp HTML trong bộ nhớ do trình duyệt môi trường chặn file URI. 28 lần phát lại qua hàm JS và 28 bản sửa trọng số bị từ chối. Chưa có nghiên cứu người dùng.

**Điểm dừng đầu tư hiện tại.** Cần phiên bản mô hình thật trên nguồn độc lập, so sánh ngang thời gian với các bộ giải chuyên dụng, và xác minh lợi ích của báo cáo cho người quản lý kiểm định. Không suy ra tiết kiệm thực tế từ chênh lệch hậu kiểm. Không sửa bản Applied Intelligence đã khóa.
