# ESWA V8 · Quyết định trước khi có nhãn

Đọc [tiêu chí](GATES.md), [phụ lục kỹ thuật](../results/E389/main.pdf) và [nhật ký](../EXPERIMENTS.md). Gốc V7 là 5da9825. Không sửa sản phẩm cũ. V8 là mô-đun nghiên cứu ngoại tuyến.

## Quyết định nghiệm thu

| Bằng chứng | Nhận định |
|---|---|
| [E382](../results/E382/exact.csv), [E386](../results/E386/trees.json) | 49.152 phương án không sai cực trị. Tối ưu minimax thích nghi thắng tĩnh 2/3.930 ô. Đã kiểm lại riêng cả hai cây. Dùng làm bằng chứng tồn tại. |
| [E383](../results/E383/blind.csv) | Đạt kiểm tra 36.288 ô. Mỗi thứ tự được tính trên phần đã thấy. Kiểm đảo nhãn ẩn ở batch đầu mỗi đường chạy, đối chiếu cực trị bằng trình quét khác. Ngân sách là trần giá, không buộc chi bằng nhau. |
| [E384](../results/E384/paired.csv) | HOLD. Chỉ 35/42 cận dưới dương sau hiệu chỉnh. So với mua trước rồi kiểm, chỉ 3/6 cấu hình có cận dưới dương. Không dùng đối chứng ngẫu nhiên để thay thế. |
| [E385](../results/E385/paired.csv) | HOLD. 10 bảng ngoài E244, 10.080 ô chính sách, 8/42 cận dưới dương. Cùng số lỗi trên 64 hàng gây áp lực lớn hơn trên 1.024 hàng. Không diễn giải như 10 tổ chức độc lập. |
| [E386b](../results/E386b/bounds.csv) | PASS thăm dò. Cận trên mới khép thêm 1.147 ô. Tại ngân sách dương, 1.800/3.888 ô đạt tối ưu hồi cứu và 2.088 ô còn khoảng cách. Không suy ra tối ưu trước khi có nhãn. |
| [E386c](../results/E386c/groups.csv) | HOLD. Siết cận ở 276 ô nhưng không thêm ô khép. Chỉ lưu để kiểm toán, không đưa vào phương pháp đề xuất. |
| E387, E387b, E389 | E387 qua phần số và hồi quy, lỗi dựng PDF. E387b qua sau khi đưa dòng bảng trực tiếp vào TeX. E389 kiểm tích hợp từ bản xuất Git. Không tái huấn luyện E244. |

### Đọc đúng đối chứng

V7 dùng archive khi chọn và không được lấy làm đối chứng mù nhãn. V8 giữ điểm mô hình, giá và 716 hàng ngẫu nhiên giống nhau giữa các chính sách. Có bảy đối chứng triển khai được, cùng một đường đáp án cho mỗi seed và cùng giới hạn số lần cập nhật. Chính sách tĩnh không dùng hết giới hạn. Không tuyên bố khớp thời gian CPU. Cột envelope chọn tốt nhất sau khi biết kết quả của bảy đối chứng theo từng ô và chỉ để tham khảo. Đánh giá tổng số quyết định qua lưới, không phải số quyết định khác nhau. Mỗi nguồn được một trọng số sau khi lấy trung bình panel và seed.

Khi r=e, kiểm lại không loại được completion nào. Đây là lý do khoa học để báo kết quả hòa, không phải lý do xóa cấu hình khỏi kiểm định. Ngưỡng lỗi r nằm trong e. Nếu chuyên gia thay đổi nhãn, trạng thái và kế hoạch phải được cập nhật. Nghiên cứu này giả định xác nhận giá trị đã ghi.

## Rà chồng chéo song song

[E381](../results/E381/sources.json) ghi cả HTTP 429, 403 và 503. [E388](../results/E388/pages.json) kiểm mã băm và vị trí trích yếu trên bốn PDF. Đã kiểm một số đoạn liên quan. Tìm từ khóa không đủ để loại trừ thuật toán tương đương. Kế thừa [rà soát V6](../v6/OVERLAP.md) và [V7](../v7/README.md).

| Công trình | Phần đã có và ranh giới phát biểu |
|---|---|
| [Golovin và Krause](https://arxiv.org/abs/1003.3967), Định nghĩa 3 | Lợi ích kỳ vọng biên có điều kiện, chọn thích nghi. V8 dùng tối thiểu trên mọi trả lời. Không nhận định lý xấp xỉ tham lam. |
| [Golovin, Krause và Ray](https://arxiv.org/abs/1010.3091), trang PDF 2–7 | Kiểm thử nhiễu và phân biệt lớp tương đương. V8 đếm riêng từng verdict còn ổn định dưới hai hạn mức lỗi lồng nhau. |
| [ActiveLab](https://arxiv.org/abs/2301.11856), trang PDF 1–6 | Hỏi nhãn mới và hỏi lại đã có tiền lệ. Không coi hai thao tác này tự thân là novelty. |
| [Active Testing](https://arxiv.org/abs/2103.05331), trang PDF 2–3 | Ước lượng rủi ro từ tập test chọn chủ động. V8 kiểm bất biến của so sánh AUROC. |
| [Lee, Kolla và Chen](https://doi.org/10.1038/s41598-024-58633-3) | Crossref xác nhận tiêu đề và tác giả. Chỉ coi là ứng viên đối chiếu về estimator. |

Điểm đáng bảo vệ nhất là cận ngân sách kết hợp phần tổn thất hạng trên hàng ẩn với số lỗi không thể loại bỏ dù đã kiểm, kèm hai cây minh họa khoảng cách giữa ba chế độ thông tin. Không nhận phát minh Bellman, fractional knapsack, multicover hay thứ tự ưu tiên công bố. Còn thiếu toàn văn Goyal và Satoh–Uno.

## Cổng chốt V9 trước V10

1. Chốt đóng góp hẹp về chứng nhận và trần chi phí. Muốn thêm tuyên bố chính sách vượt trội phải khóa phép kiểm mới trước dữ liệu mới và báo nguyên kết quả HOLD hiện tại.
2. Chọn nguồn mới độc lập theo đơn vị thu thập, chia nhóm theo cá thể nếu lặp, đăng ký trước cả tỷ lệ lỗi và batch tương đối. Kiểm thêm đối chứng đã công bố khi có thể ánh xạ đúng mục tiêu. Tách ca r=e làm kiểm tra cơ chế trong nghiên cứu mới.
3. Yêu cầu người phản biện độc lập kiểm chứng định lý, số liệu và nguy cơ trùng lặp. Nếu thiếu, chỉ phát hành bản thảo để phản biện. Không tuyên bố hiệu quả chuyên gia thực địa.
4. Hợp nhất bài chính và phụ lục, ghi nguồn dữ liệu, phiên bản, giới hạn và gói tái lập. Chỉ mô tả đúng web V7, vì chưa có bộ xác minh giao diện cho mô hình lồng nhau V8.

## Tái lập

Chạy từ gốc dự án và tuân thủ AGENTS.md với ID mới. Mã check.py dựng bản xuất Git tạm, dùng cache /tmp/scores244 được đối chiếu SHA qua v3/data.py. Cần Python với NumPy, SciPy, pandas, matplotlib, scikit-learn, các phụ thuộc V7, g++, Chromium, latexmk, pdftotext. Dùng OPENBLAS_NUM_THREADS=1 và OMP_NUM_THREADS=1. E385 cần truy cập Rdatasets, danh sách thực tế trong transfer8.py và SHA ở results/E385/log.txt. Benchmark không ghi nhãn thật lên Git.
