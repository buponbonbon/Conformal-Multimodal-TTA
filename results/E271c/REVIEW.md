Phản biện đọc độc lập tại 9f78610 xác nhận JS kiểm đúng hai trường và băm toàn gói. SQLite v2 dừng khi thiếu bảng, kể cả khi bật chuyển đổi. Không còn vấn đề chặn được phát hiện khi đọc trong phạm vi demo cục bộ. Phải giữ head ngoài DB. E270c chỉ dùng 36 panel con 8 hàng × 5 cặp.

Hồi quy riêng dừng ở robust.py dòng 73 với sqlite3.OperationalError do bảng events chưa tồn tại. Sau E271b giao dịch rollback luôn cả DDL khi nhập gói sai vào DB mới. Không có dữ liệu sai được chấp nhận. Cần bảo toàn hợp đồng DB rỗng có schema sau rollback như E264.
