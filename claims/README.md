## Phiên bản 2 · Lập ngân sách trước khi kiểm

[Tải ClaimAudit-v2.html](ClaimAudit-v2.html) bằng Download raw file. [Định lý và thực nghiệm E037–E041](FRONTIER.md). Mở đúng dữ liệu, đặt r và ngưỡng, nhập tổng số ca có thể đọc mới. Mức tối thiểu lạc quan là số lượt ít nhất để có cơ hội thành công. Dự toán theo nhãn cũ có thể sai. Web không hiển thị câu trả lời lạc quan cho người đọc. Chi phí tối ưu theo nhãn cũ được tính lại sau từng lần xác minh. Không dùng phần dự toán để chỉ định nhãn. Khi số ca chưa kiểm nhân (r+1)² vượt hai triệu, web ẩn dự toán và vẫn tính chứng nhận. Giới hạn cho một cặp mô hình. Tệp báo cáo có thể chứa dữ liệu nhạy cảm.

Tái lập theo quy tắc ID mới trong EXPERIMENTS.md với check_frontier.py, measure.py /tmp/cxr34 /tmp/nih28, test_budget.py /tmp/cxr34 và online.py /tmp/nih28 trong claims. Chạy từ gốc dự án. test_budget.py ghép engine.js và frontier.js vào budget.html. V2 đọc lại báo cáo v1. Tệp v1 bên dưới được giữ cho E036.

# Claim Audit

[Tải HTML độc lập](ClaimAudit.html) qua Download raw file, mở bằng trình duyệt hiện đại hỗ trợ Web Crypto. Không cần cài máy chủ. Dữ liệu và báo cáo chứa nhãn nên chỉ dùng tệp khử định danh trên thiết bị được phép. Giữ một bản gốc. [Bản thảo và chứng minh](MANUSCRIPT.md) · [Kế hoạch](PLAN.md).

1. Chọn trước B, A và ngưỡng. Nhập JSON theo mẫu ngay trong web. Hai mảng điểm theo cùng thứ tự ca. y là nhãn lịch sử. reviewed là mảng nhãn đã xác minh 0 hoặc 1, ca chưa đọc là null. Bỏ mảng này để bắt đầu chưa kiểm. Chỉ trong mô phỏng độ nhạy toàn bảng mới sao chép y sang reviewed.
2. Đặt r là trần số sai còn lại trong nhãn đã kiểm. 100 đơn vị ngưỡng nghĩa là Δ>0,01. Không chọn r theo kết quả mong muốn. Nếu chưa bảo đảm được r, chỉ báo phân tích kịch bản.
3. Mở ca theo gợi ý hoặc chỉ số, nhập kết quả sau khi đọc độc lập. Gợi ý dùng tác động của nhãn cũ so với nhân chứng theo độ dốc tại số dương của nhân chứng. Không phải xác suất sai. Không nhập theo gợi ý để ép chứng nhận.
4. Xuất bằng chứng JSON. Tại máy kiểm lại, mở đúng tệp nguồn rồi chọn kiểm báo cáo. Kết quả thuộc nhật ký đã nạp. Phiên đang nhập không bị thay thế. Tệp gồm chỉ số ca, nhãn và kịch bản. Không gửi qua kênh công khai.

## Tái lập

Dùng bản sao sạch không có thư mục đích kết quả. Cần Python, numpy, scipy, Node, Playwright và Chromium tại /usr/bin/chromium. Đăng ký ID mới trước khi chạy lại theo AGENTS.md. Không đưa tệp nguồn hay ID lên Git.

- Lấy snapshot xulinpan/cxr-densenet121 ở commit trong PLAN.md. Đưa bốn tệp rsna_* được liệt kê trong inputs.sha256 từ model_comparison vào cùng một thư mục. Với ba thư mục models_* tương ứng, sao chép test_predictions.csv thành tên thư mục cộng .csv. Giữ nguyên byte, tôn trọng giấy phép dữ liệu gốc. E034 chạy `python claims/fragility.py /tmp/cxr34`.
- Lấy snapshot NIH theo a3/PROTOCOL.md. E036 chạy `python claims/final.py /tmp/cxr34 /tmp/nih28` sau E034. Script gọi verify.py, ghép engine.js vào page.html và kiểm tra tệp đóng gói. Không cần chạy E035 bị lỗi ở commit 252568e.
- Tệp E036/web390.json và web1280.json lưu mã SHA-256 của đúng bản HTML đã kiểm thử. Các báo cáo ca thật không được lưu trong repo.
