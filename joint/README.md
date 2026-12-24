# Shared Audit

[Tải SharedAudit.html](SharedAudit.html) bằng Download raw file, mở cục bộ với dữ liệu khử định danh. Đây là ứng dụng chuyên biệt bổ sung cho [Claim Audit V2](../claims/ClaimAudit-v2.html).

Nạp JSON gồm bốn mảng A, B, C, y theo cùng thứ tự ca. Điểm cao hơn biểu thị nghi dương hơn. Hướng B−A và B−C cố định. Cả hai phải vượt 0,01, tối đa một nhãn đã kiểm có thể sai. Dùng 2–30.000 ca, hai lớp ban đầu. Mẫu giả lập có sẵn trong tệp.

- Dự toán đầu phiên giả định lời đáp tương lai trùng y. Cận dưới không thể dùng để bác bỏ một kế hoạch khi câu trả lời thực khác giả định. Tập gợi ý cố định, không tối ưu lại sau từng ca. Ngân sách là cảnh báo.
- Phần xác nhận chỉ dùng các nhãn nhập từ việc kiểm thực tế. Mọi ca chưa kiểm đều có thể đổi. Báo cáo xuất chứa chỉ số và nhãn, cần bảo mật. Đây là nhật ký, không có xác thực danh tính hoặc phát lại như bản đơn.
- [Phương pháp](PAPER.md) · [Giao thức](PLAN.md). Tái lập từ gốc dự án với dữ liệu chuẩn bị theo claims/README.md. Chạy python joint/check.py, python joint/measure_joint.py /tmp/cxr34, python joint/test_ui.py /tmp/cxr34 và node joint/reduction.js trong bản sao mới, đăng ký ID trước khi chạy lại. Dùng Chromium, Node, Playwright, NumPy và SciPy. Các thư mục kết quả không được ghi đè.
