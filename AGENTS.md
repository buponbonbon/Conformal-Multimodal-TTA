# Quy ước thực nghiệm

- Đầu phiên đọc phần “Tiếp tục từ đây” và bảng giai đoạn trong EXPERIMENTS.md. Chỉ mở các mục và artifact liên quan khi cần. Dùng nhật ký Git làm nguồn trạng thái chính.
- Trước mỗi lần chạy thực nghiệm, thêm một mục RUNNING trong EXPERIMENTS.md theo mẫu, kể cả chạy lại, ablation và chạy thử. Chọn ID mới và thư mục kết quả riêng để tránh ghi đè. Một lệnh chạy một ma trận seed/cấu hình là một lần chạy.
- Ngay khi kết thúc hoặc bị ngắt, cập nhật mục đó với dữ liệu thực, kể cả lỗi và kết quả âm. Cập nhật phần đầu file và trạng thái giai đoạn trước lần chạy tiếp theo. Nếu gặp RUNNING từ phiên trước, kiểm tra tiến trình và artifact trước khi kết luận.
- Sau mỗi lần chạy, kiểm tra diff, commit nhật ký cùng mã và kết quả tổng hợp an toàn vào Git, đồng bộ nhánh dự án khi được phép. Nếu không thể push, báo rõ commit và nguyên nhân. Không force push, không đưa dữ liệu bệnh nhân, token hay thay đổi ngoài phạm vi vào Git.
- Không sửa ngược tiêu chí theo kết quả test. Ghi phiên bản mới và lý do trước lần xác nhận trên holdout mới. Giữ lịch sử cũ.
