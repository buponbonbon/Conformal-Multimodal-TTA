# ESWA V9 · bản chốt để xin phản biện

[PDF](../results/E397/main.pdf) · [Bộ 15 tệp](../results/E398/review.zip) · [LaTeX độc lập](../results/E397/source.zip) · [Tiêu chí trước chạy](GATES.md) · [Nhật ký](../EXPERIMENTS.md)

## Quyết định biên tập

Giữ đóng góp về cận chi phí, nghiệm khả thi và phân biệt bảo đảm trước khi mua với tối ưu hồi cứu. HOLD tuyên bố thắng mọi chính sách. Chưa nộp hoặc triển khai công khai. Gốc V8 là 69ff867. Nhật ký lưu cả các lần lỗi.

| Nghiệm thu | Kết quả | Giới hạn |
|---|---|---|
| E390, E395 | Xác nhận metadata Query by Committee và Committee-Based Sample Selection, bổ sung tài liệu về hàm Boolean, kiểm thử nhiễu và độ bền | Các PDF không khớp tiêu đề bị loại. Goyal và Satoh–Uno chưa lấy được toàn văn. |
| E391b, E395 | 12 bảng ngoài V8, 9.072 ô. Đảo nhãn ẩn mọi batch và quét cực trị độc lập. 18/24 cận dưới dương | Chỉ 3/3 trước vote entropy theo giá, 0/3 trước mua rồi kiểm. Không nhận thắng chung. |
| E392b | 147 cận trên chặt hơn, 1.595 cận dưới cao hơn. Khép thêm 289 ô | Riêng cận trên khép thêm 30. Kết quả chung 2.089/3.888 ô ngân sách dương. Còn 1.799 ô mở. |
| E393–394 | 34.618 ô trên 120 bảng, từ chối 120 biến thể và 16 ca sửa lịch sử. Desktop, mobile, 105 sự kiện, khôi phục | Cục bộ, một tiến trình ghi, không đánh giá hiệu quả chuyên gia. |
| E396 | Xuất Git tái lập cận, kiểm 1.595 phương án, số liệu bootstrap và ứng dụng | Dùng bộ điểm E244 đã kiểm SHA, không tái huấn luyện 18 nguồn. Không tải lại 12 bảng trong E396. |
| E397–398 | 9 trang, 22 tham chiếu, 4 highlights, 3 hình. ZIP LaTeX dựng lại cùng văn bản PDF | Bản để phản biện nội bộ. Cần xác nhận thông tin tác giả, tài trợ, xung đột lợi ích, quyền sử dụng dữ liệu và hướng dẫn nộp hiện hành. |

E391 đầu có nguy cơ lộ đáp án qua biến liên quan đến kết quả vay, thời gian đào tạo và theo dõi. Chỉ dùng [E391b](../results/E391b/sources.csv) sau khi loại biến, giữ SHA và ngưỡng. Đây là lần sửa trên cùng mẫu. Xem [manifest](../results/E398/sources.csv) và [đối chứng đã kiểm lại bằng tổng nguyên](../results/E395/paired.csv). E392 lỗi trùng tên module trước khi tính, được sửa ở E392b. Cận mới và tìm kiếm hồi cứu dùng lại benchmark cũ, không dùng để đo lợi ích tiền cứu.

### Phản biện

Rà soát nội bộ độc lập bằng tác nhân thứ hai đã kiểm công thức AUROC và cận V8. Đã tách tập mua A khỏi ngân sách B, giải thích trường hợp r=e, đưa lại các công trình gần và dùng cận dự trữ q. Kiểm bằng máy không thay phản biện chuyên gia ngoài. Phần cần hỏi reviewer là mức chồng chéo của cận có dự trữ, tính thực tế của giả định xác nhận không sửa nhãn, và độ tin cậy suy diễn khi có 12 cụm thuộc cùng bộ sưu tập. Không tuyên bố quyền ưu tiên tuyệt đối. Đọc cùng [đối chiếu V8](../v8/README.md), [E390](../results/E390/sources.json) và [E395](../results/E395/refs.json).

## Sử dụng cục bộ

Cần Python, NumPy, SciPy, FastAPI, Uvicorn và cryptography có public_bytes_raw. Từ gốc dự án, tạo thư mục riêng quyền 0700. Đặt AUDIT_KEY là khóa ngẫu nhiên 32 byte dạng 64 ký tự hex và AUDIT_TOKEN là bí mật độc lập tối thiểu 32 ký tự. Giữ ngoài Git. Dùng tệp SQLite mới, không mở đè V7.

    python v9/api.py /duong-dan-rieng/audit9.sqlite

Mở http://127.0.0.1:8739 trên cùng máy. Dùng [ví dụ](example.json). Với tối đa 8 hàng có thêm bảo đảm tĩnh và thích nghi trên mọi trả lời, với 9–12 hàng chỉ có tối ưu hồi cứu. Trường reviewErrors phải là 0 hoặc 1 và không lớn hơn errors. Cả hai thuộc cùng hạn mức. Xác minh giả định giữ nguyên giá trị đã ghi. Nếu sửa phải chạy lại.

REST dùng Authorization Bearer. POST /api/v9/plans nhận gói input và frontier, tính lại toàn bộ trước khi lưu. GET /api/v9/plans/{id} đọc gói, GET /api/v9/events?after=0 đọc tối đa 100 sự kiện. Giữ head mới nhất ngoài cơ sở sau từng lần ghi. Khi khởi động lại dùng AUDIT_PIN bằng head đã lưu và giữ AUDIT_KEY. Khi chưa có sự kiện, head là 64 số 0. Sao lưu bằng Store.backup và giữ pin đúng phiên bản. Metadata còn đọc được và JSON xuất là bản rõ. Không đặt server lên Internet.

## Tái lập

Theo AGENTS.md, mỗi lần chạy mới cần ID và thư mục riêng. Đặt OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1. v9/replay.py dùng g++, Node, Chromium, Playwright, pandas và môi trường V8, cần cache /tmp/scores244. v9/transfer.py cần scikit-learn và Rdatasets. v9/build.py cần latexmk và matplotlib. Để chỉ dựng bài, giải nén source.zip vào thư mục mới rồi chạy latexmk -pdf main.tex. Gói review.zip có SHA256SUMS, dùng sha256sum -c SHA256SUMS tại thư mục đã giải nén.
