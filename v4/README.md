# ESWA v4 · Kết luận E311–326

Nhánh nghiên cứu eswa/frontier-v4 kế thừa e72a1bd. [Tiêu chí khóa trước](GATES.md) · [Bản thảo](../results/E323/main.pdf) · [Nhật ký](../EXPERIMENTS.md) · [Đối chiếu sáu công trình](../v3/CLAIMS.md).

## Kết quả giữ lại

| Phạm vi | Mốc so sánh | Kết quả | Kết luận |
|---|---|---|---|
| 716 nhãn, 18 nguồn, 2 panel mỗi nguồn, 10 và 20 so sánh | v1 đóng 64/72, v3 đóng 65/72 | E317 đóng 72/72 | Đạt cả hai ngưỡng. Có thêm thời gian tìm kiếm |
| 10 so sánh, 66 ngân sách | E286b rộng 354, đóng 2.039 | E321 rộng 81, đóng 2.296/2.376 | Giảm 77,1% |
| 20 so sánh, 66 ngân sách | E288 rộng 3.924, đóng 1.221 | E320 rộng 2.791, E322 rộng 2.071, đóng 1.412/2.376 | E320 riêng trượt. Tổ hợp giảm 47,2% |
| LP trên 5 nguồn UCI mới, 330 ô | 177 | 44 | Giảm 75,1%. CI bootstrap theo nguồn cho mức giảm trung bình mỗi ô từ 0,148 đến 0,661 quyết định |

Độ rộng là tổng chênh lệch cận trên và dưới cho số phán quyết có thể chứng nhận. Còn 80 ô mở ở cấu hình 10 và 964 ô ở cấu hình 20. Kết quả 716 là hậu kiểm trên các ca đã biết. Không suy ra tăng tốc, hiệu quả lâm sàng hay tiết kiệm khi lấy nhãn tương lai.

### Cơ chế và bằng chứng

[Secant](secant.py) dùng bộ giải LP đề xuất hệ số. [Trình kiểm số nguyên](checker.py) tính lại khoảng thay đổi số nhãn dương từ các ràng buộc chung, dùng dây cung chặn số hạng bình phương, rồi kiểm loại trừ cả nhóm. E312 loại 11/12 nhóm còn lại. E316b tìm được 716 hàng cho đủ 20 phán quyết của house_16H_1_20. E315 so 320 ô nhỏ với vét cạn và từ chối 192 chứng thư sửa. E317 từ chối thêm 33 ca sai. Không suy rộng thành đảm bảo cho mọi đầu vào đối kháng.

E319 kiểm riêng LP cũ. Tổng rộng HTRU2 32 → 1, Iranian Churn 23 → 18, Electrical Grid 14 → 10, Occupancy 62 → 2, Debrecen 46 → 13. Tổng thời gian đo 9,443 giây gồm nghiệm nền và kiểm chứng, chưa tính huấn luyện. EEG bị bỏ vì lỗi đọc. Hai nguồn đóng góp 91/133 đơn vị. Chưa kiểm secant trên tập ngoài độc lập.

### Tái kiểm

Chạy tại gốc kho bằng Python 3.12, bật assert, OPENBLAS_NUM_THREADS=1 và OMP_NUM_THREADS=1. Cần điểm E244 tại /tmp/scores244 khớp SHA-256. Không lưu điểm và nhãn vào Git.

- python v4/fixed.py kiểm lại 72 ca ở 716.
- E324 kiểm 517 tập hàng theo mọi số lượng nhãn dương ẩn, 273 chuỗi và 1.801 cut LP. Lần tạo gói E324 cần cache E286b. Các cut đã lưu tại results/E324/cuts.json.
- python v4/gridcheck.py tái dựng 4.752 ô từ E286b và E320 cùng các chứng cứ bổ sung, không cần cache E286b. Đây là kiểm tra ghép cận sau E324, không tự kiểm lại mọi chứng cứ nền.
- E323 biên dịch qua v4/paperbuild.py với lớp nguồn v3 và v4. 47 mục thư mục, sáu khóa chồng chéo xuất hiện mỗi khóa một lần. Bản PDF ở results/E323/main.pdf.

### Hệ thống và quyết định

E325 dùng bốn luồng ghi 100 gói tổng hợp khác nhau, mỗi gói 1.024 hàng và 10 cặp. Thời gian ghi 1,662 giây, p95 98,99 ms. Sao lưu 1,688 giây, mở lại với checkpoint 1,542 giây. Đối chiếu đúng từng sự kiện và gói. Chỉ đo SQLite cục bộ. REST và web vẫn dùng giao thức v3 theo [báo cáo v3](../v3/DECISION.md). Chưa tích hợp chuỗi secant vào trình duyệt hoặc API. Chưa nghiệm thu tải production, TLS, định danh tổ chức, quản lý khóa và backup theo lịch ở môi trường thật.

Không giữ lợi ích riêng của allowance động vì ablation trước cho 0%. Chưa xác nhận ưu tiên học thuật do thiếu toàn văn Satoh–Uno, DOI 10.1007/11811220_30. Điểm cần phản biện là cách kết hợp ràng buộc AUROC, giới hạn thay đổi số nhãn và chứng thư có thể kiểm bằng số nguyên. Không tuyên bố mới cho LP, dây cung hay hitting set. HOLD nộp bài và triển khai công khai đến khi được thẩm định phù hợp.
