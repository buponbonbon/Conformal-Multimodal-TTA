# Công cụ kiểm toán cục bộ V23

Giải nén và chạy từ thư mục chứa v9 trên Linux. Cần Python 3.12, numpy, scipy, fastapi, uvicorn và cryptography. Tạo khóa chỉ một lần cho cơ sở dữ liệu mới. Lưu bí mật trong trình quản lý mật khẩu trước khi đóng phiên.

    python -m pip install numpy scipy fastapi uvicorn cryptography
    export AUDIT_KEY="$(python -c 'import secrets;print(secrets.token_hex(32))')"
    export AUDIT_TOKEN="$(python -c 'import secrets;print(secrets.token_hex(32))')"
    python v9/api.py local.sqlite

Mở http://127.0.0.1:8739 trên máy chạy dịch vụ. Dùng giá trị AUDIT_TOKEN trong mục lưu. Lưu checkpoint mới nhất ở nơi tin cậy ngoài SQLite sau mỗi lần ghi. Khi mở lại, khôi phục đúng AUDIT_KEY, đặt AUDIT_TOKEN và AUDIT_PIN bằng checkpoint mới nhất rồi chạy lại lệnh máy chủ. Không gửi khóa hoặc token, không công khai cổng dịch vụ. Một tiến trình ghi, một dự án. Công cụ dùng dữ liệu mô phỏng và bảng nhỏ, không phải dịch vụ sản xuất.

RQ6 hiển thị cho tối đa 8 hàng. Ngân sách trượt áp dụng cho đối thủ. Hai dòng so sánh mức khớp chính xác và thiếu tối đa một phán quyết. Phần này được tính lại từ đầu vào trên trình duyệt, không được ghi như trường có chữ ký trong SQLite. API giữ định dạng V9. Các giá trị đã ký không chứng minh nhãn đầu vào đúng.
