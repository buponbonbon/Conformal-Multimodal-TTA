# ESWA v3 · Kiểm toán cục bộ

## Chạy dịch vụ

Dùng Python 3.12 với các phiên bản đã ghi trong requirements.txt. Từ gốc repo, tạo một thư mục riêng bên ngoài Git. Mỗi thư mục ứng với một tiến trình ghi duy nhất.

```sh
python -m venv /tmp/frontier-env
/tmp/frontier-env/bin/python -m pip install -r v3/requirements.txt
/tmp/frontier-env/bin/python v3/service.py "$HOME/.frontier-lab"
```

Mở http://127.0.0.1:8083/ trên máy chạy dịch vụ. Sao chép khóa công khai đã đối chiếu từ terminal vào ô thứ hai. Trong private.json, mục users ánh xạ từng token tới bộ ba project, actor, role. Chỉ lấy token cho đúng vai trò, dùng writer để tạo ví dụ. Không đưa khóa chủ, token, gói riêng hay database vào Git. Ứng dụng chỉ chạy loopback, không gửi tới nhà cung cấp dịch vụ bên ngoài. Dùng dữ liệu mô phỏng hoặc được phép xử lý.

Bấm **Tạo ví dụ** để thử. Hoặc lưu đoạn sau dưới dạng JSON rồi chọn **Gửi tệp**. Đầu vào là nhãn 0/1 và các cặp vector điểm nguyên theo cùng thứ tự hàng. Dùng hai lần midrank khi điểm gốc là số thực, giữ đúng đồng hạng. Trường dataset và model là mã phiên bản do người gửi khai báo. Yêu cầu 2–1.024 hàng, 1–20 cặp và JSON tối đa 2 MiB. Tệp có thêm proof được xử lý như nhập chứng thư và phải qua kiểm tra.

```json
{"dataset":"demo-01","model":"rank-01","archive":{"labels":[0,1,1,0],"pairs":[[[1,2,4,3],[4,2,1,3]],[[2,3,1,4],[3,1,4,2]]]}}
```

Vùng xanh hiển thị khoảng giữa cận dưới và cận trên đã kiểm, có thể chứa giá trị không đạt được. Mỗi dòng trong danh sách xung đột gồm nhóm cặp và ngân sách cuối bất đẳng thức còn loại được. Không khẳng định nhóm trở nên khả thi ở mức kế tiếp hoặc nhóm là tối tiểu. Có thể tải JSON để nhập lại, CSV cho mọi ngân sách, in PDF ở mức đang chọn. Đầu ra có thể chứa thông tin nhạy cảm.

## Đặc tả và kiểm chứng

Xem /openapi.json. Dùng Authorization Bearer cho các đường dẫn /api/v3. Hai vai trò reader và writer chỉ đọc dự án của mình. Writer được gửi gói. API trả biên nhận đã ký, không cấp quyền sử dụng nhãn.

| Đường dẫn | Ý nghĩa |
|---|---|
| GET /identity | Project, actor, role, khóa kiểm chữ ký |
| POST /jobs | Nhận bài toán hoặc nhập proof, trả 202 và job ID. Truyền X-Audit-Nonce là 32 ký tự hex ngẫu nhiên mới cho từng lượt để kiểm yêu cầu riêng. |
| GET /jobs/{task} | queued, running, done hoặc rejected. Đọc receipt khi done. |
| GET /audits/{key} | Giải mã, kiểm hash, replay rồi trả gói thuộc project |
| GET /audits/{key}/conflicts?budget=716 | Lọc nhóm và cận ở mức chọn |
| GET /events?after=0&limit=20 | Phân trang tối đa 100, không trả nhãn hoặc điểm |

Job dùng một worker và hàng đợi tối đa tám công việc đang chờ hoặc chạy. Bộ nhớ chỉ giữ tối đa 256 trạng thái gần đây. Khởi động lại làm mất job chưa hoàn tất. Giao dịch đã commit vẫn còn trong SQLite. JS kiểm khóa đã ghim, biên nhận Ed25519, chữ ký ràng buộc job và nonce, loại thao tác, định danh, nội dung, mọi witness và các bất đẳng thức. Lịch sử đọc lại chỉ xác minh nội dung và hai cận trong trình duyệt. Đối chiếu lịch sử đã ký bằng inspect và head độc lập. Đừng diễn giải biên nhận là chứng cứ nguồn nhãn đáng tin hay khóa chưa bị lộ.

## Lưu trữ và phục hồi

SQLite schema 3 gồm identity, packages và events. Dữ liệu gói được mã hóa AES-GCM với project và ID trong dữ liệu xác thực kèm theo. Các khóa ký và mã hóa dẫn xuất riêng bằng HKDF từ khóa chủ. Metadata sự kiện gồm project, actor, thời gian microsecond và hash ở dạng rõ. Cùng nội dung ở các project có cùng digest. Log chỉ ghi lượt tạo hoặc nhập thành công. Không phải nhật ký truy cập đầy đủ. Dữ liệu mã hóa và khóa chủ cùng máy vẫn phụ thuộc quyền truy cập hệ điều hành.

Lưu head đã xác thực bên ngoài DB sau các lần ghi, đồng thời sao lưu khóa chủ an toàn ở nơi khác. Trong phiên bảo trì đã dừng writer, ví dụ với PYTHONPATH=v3, đọc key bằng bytes.fromhex từ cấu hình riêng và dùng Store(path,key,pin). Gọi backup(new_path) để tạo bản sao mới và trả head cần lưu riêng. Phục hồi sang đường dẫn mới, gọi Store(new_path,key,expected_head) để kiểm schema, khóa, chữ ký, FK, chuỗi, nội dung và replay trước khi dùng. Khi chạy dịch vụ đặt FRONTIER_HEAD bằng head tin cậy mới nhất. Không có mốc độc lập thì không phát hiện được thay thế bằng ảnh chụp cũ còn hợp lệ. Không đưa database v2 vào dịch vụ v3. Giữ nguyên DB cũ để đọc với phiên bản cũ.

## Tái lập

Mỗi thực nghiệm phải có ID và thư mục kết quả riêng theo AGENTS.md. Đọc lệnh trong EXPERIMENTS.md và chọn đúng commit. Đặt OPENBLAS_NUM_THREADS=1 và OMP_NUM_THREADS=1. Không dùng python -O. E308 dùng git archive cho mã và bảng gốc, kiểm hash các ma trận điểm tạm, không đòi cache từ solver. Dựng lại ma trận theo v2/sources.py, v2/refit.py và v3/external_check.py 306. E307b dùng riêng file ARFF của Rice. Các thử nghiệm trình duyệt cần Chromium. Các log chỉ ghi kết quả tổng hợp.
