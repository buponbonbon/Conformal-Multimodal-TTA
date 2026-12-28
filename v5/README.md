# ESWA v5

[Quyết định, bằng chứng và giới hạn](DECISION.md) · [Bản thảo](../results/E339/main.pdf) · [Giao thức đã khóa](GATES.md)

## Tái lập

Từ gốc kho, dùng Python 3.12 không bật -O. Cài v3/requirements.txt, Node 24, Chromium tại /usr/bin/chromium. Ghi phiên bản tại results/E340b/log.txt. Dùng bản sao riêng khi chạy lại vì script tạo dữ liệu thí nghiệm ghi vào thư mục kết quả.

- python v5/clean.py xuất HEAD vào thư mục tạm, tải lại mười bảng công khai, huấn luyện lại, so hash và 960 quyết định, kiểm ví dụ, Chromium và frontier. Cần có 18 tệp điểm E244 khớp hash ở /tmp/scores244. Tạo bằng budgetlab/fit244.py từ dữ liệu E243 ở /tmp/bench243. Thử nghiệm sạch không tải lại 18 nguồn này.
- python v5/reconstruct.py kiểm riêng thay đổi trên frontier với điểm E244. Kết quả phải khớp results/E335/log.txt.
- python v5/mutations.py và python v5/partial.py chạy hai bộ ca sai. python v5/interactive.py mở Chromium tự động trên localhost. python v5/restore.py thử sao lưu và phục hồi qua TestClient.
- python v5/paperbuild.py biên dịch LaTeX bằng latexmk trong thư mục tạm với các lớp eswa-paper, v3/paper, v4/paper và v5/paper. Đầu ra results/E339/main.pdf.

## Kiểm chứng một nhóm trên máy cá nhân

Khởi chạy python v5/api.py /đường/dẫn/riêng/audit.sqlite với AUDIT_KEY là khóa ngẫu nhiên 32 byte mã hex và AUDIT_TOKEN là chuỗi bí mật ngẫu nhiên có ít nhất 32 ký tự. Chỉ dùng một tiến trình ghi, một người vận hành và thư mục riêng, với khóa do người vận hành lưu ngoài cơ sở dữ liệu. Mỗi lần ghi, lưu giá trị head mới nhất bên ngoài. Khi khởi động lại dùng cùng khóa và đặt AUDIT_PIN bằng head đã lưu. Không chuyển đổi trực tiếp tệp v3.

Tại http://127.0.0.1:8735/ dán đối tượng packet trong results/E328/strict.json. Kiểm tại chỗ không cần token. Chọn ngân sách từ 0 tới 10. Với ví dụ này, mức 4 được chứng minh bất khả thi cho cả nhóm, mức 5 chưa có kết luận từ chứng thư này. Nhập token để lưu và xem lịch sử. Không đưa gói thực, khóa hoặc token vào Git.

REST dùng Authorization Bearer. POST /api/v5/exclusions nhận JSON tối đa 2 MiB, trả id và head. GET /api/v5/exclusions/{id} đọc lại gói đã kiểm. GET /api/v5/events?after=0 trả tối đa 100 sự kiện sau số thứ tự cho trước. Chỉ dùng với dữ liệu được phép. Trình kiểm xét đối tượng JSON sau phân tích, API từ chối khóa lặp. Giao diện kiểm hash nội dung và phép loại trừ, không tự xác thực danh tính máy chủ.
