# Quyết định ESWA v3

**Giữ nguyên bản thảo đã khóa v1. Giữ v3 làm bản nghiên cứu mở rộng. HOLD nộp bài.** Các kết quả dưới đây thuộc những phép thử khác nhau. Không lấy chất lượng của bản kết hợp ngoại tuyến gán cho API hoặc tốc độ chỉ tính cận trên gán cho toàn hệ thống.

## Nghiệm thu

| Phạm vi | Số liệu | Quyết định |
|---|---|---|
| E272–274 | Sáu công trình chồng chéo được trích dẫn. Xem CLAIMS.md để biết mức truy cập. | Giữ trích dẫn, chưa tuyên bố ưu tiên. |
| E275–277c | 72 gói v1 đúng. MiniBooNE và credit-card có một số cận dưới tăng, road-safety đóng thêm 1 ô. Tại 716, đạt 33/36 và 32/36 so với 35 và 34 yêu cầu. | HOLD thay v1. Hai bộ đề xuất LP và tangent chỉ giữ trong nhật ký nghiên cứu. |
| E278–286c | Từ E270b rộng 5.274, thêm prefix còn 3.749, cặp 2.785, tái cân bằng 1.916, allowance động 1.916, bộ ba 1.267, mọi nhóm 797, LP bổ sung 354. Đóng 2.039/2.376 ô. | Đạt cổng 75% và giảm 30% sau bổ sung, thăm dò trên cùng dữ liệu. E280 và E281 giữ HOLD theo cổng riêng. |
| E281–283 | 800 ngân sách nhỏ khớp oracle, 1.980 cut đôi và đơn kiểm hai đầu. Lợi ích riêng của allowance động bằng 0% trên phép đo này. | Không lấy làm đóng góp cải thiện độ chặt. H(b) vẫn xác định tính hợp lệ của từng cut. |
| E284–289 | Nhóm bậc cao có lợi. Lưới E285 nén còn 607 điểm thay đổi trên 36 panel và khôi phục đúng. Với 20 cặp, 48.600 cut, 1.221/2.376 ô đóng sau neo đơn điệu. Tách thời gian trích cận trên 19,512 xuống 2,312 giây. | Giữ lan truyền trên tập con. Chi phí tăng theo 2 mũ m. |
| E290–295 | 360 archive thay đổi đã kiểm lại. 90 gói tốt, 540 ca sửa cấu trúc hoặc chứng thư, 180 ca sai ràng buộc hoặc quyền đọc đều bị từ chối. | Đạt trên bộ thử. Không nhận tính bất biến trước nhiễu. |
| E296–301 | 10.000 lượt ghi lặp một gói từ 4 client trong 27,26 giây, p95 15,548 ms. Crash không mất 20 commit. Loại 6 snapshot hỏng, sai checkpoint hoặc khóa bị từ chối trong thử nghiệm riêng. | Giữ SQLite cục bộ, chưa đo 10.000 gói lớn khác nhau, chưa nghiệm thu production. |
| E302–305 và sau E309b | 4.100 trạng thái trình duyệt, 8 negative replay, 72 tác vụ thực qua HTTP ở cả hai kích thước. E304b p50 628,46 ms, p95 912,02 ms. E305b 12 lượt trình duyệt gồm cả dựng giao diện p50 0,978 s, p95 1,348 s. | Đạt local. Máy khách chạy tuần tự. Không phải cam kết độ trễ dịch vụ. |
| E306–307b | Năm nguồn theo đúng danh sách đầu, giảm 1,16212 quyết định, CI bootstrap [1,04394, 1,26970]. Bản Chess thay Rice đạt 1,17879 [1,08485, 1,26970]. | Giữ ablation nhóm bậc cao. Không suy rộng sang toàn bộ LP. |
| E308 | Git archive sạch, cùng môi trường Python và đầu vào điểm đã kiểm hash, 4.752 ô phát triển và 10 ablation E307. | Đạt tái lập phép tính. Không phải tái huấn luyện trên máy độc lập. |
| E309 | Tác nhân riêng phát hiện biên nhận chưa ràng buộc giao dịch. E309b chặn tráo chữ ký giữa các lượt, kiểm schema, actor và project. | Xem nhận xét sau sửa trong results/E309c. |

## Giới hạn khoa học

Mỗi so sánh là PASS hoặc FAIL trên AUROC của cùng các hàng. Cận dưới là số quyết định một tập hàng cụ thể chứng nhận. Cận trên là trần từ các nhóm bị loại. Độ rộng bằng không chứng minh đếm tối ưu, không chứng minh mô hình dự đoán chính xác. Phân tích dùng nhãn đầy đủ để đề xuất witness. Từng bộ thử nhiễu E290–292 dùng cùng 36 panel, không phải các bộ xác nhận mới. Tại mức 10% có 31/360 phán quyết thay đổi khi đảo nhãn, 76/360 khi thay điểm. Lượng tử hóa thành bốn mức làm đổi 75/360. Thử prevalence 1%, 5%, 95% và 99% gán nhãn tổng hợp độc lập với điểm nên không tách riêng được hiệu ứng prevalence.

Rice 545 tải được ở dạng ARFF trong khi trình đọc E306 đòi XLSX. Việc dùng Chess ở lần đầu là sai lệch định dạng so với điều kiện dự phòng ban đầu, đã báo riêng và kiểm lại đúng danh sách ở E307b. Số nguồn độc lập dùng bootstrap chỉ là năm. Các ngân sách và panel trong một nguồn phụ thuộc nhau.

## Duy trì và an toàn

Giữ mã chạy thất bại và cổng HOLD trong Git để truy vết. Tác vụ mặc định dùng v3/service.py cùng engine.py và auditcheck.py, không nhập các mô-đun thử nghiệm LP. Các đường dẫn /tmp trong mã benchmark chỉ dành cho workspace nghiên cứu riêng. Không dùng thông tin thật trong demo. Kiểm chữ ký và ràng buộc nội dung không xác thực nguồn nhãn, người tạo dữ liệu hay khóa công khai được cấp nhầm. Giữ khóa, cấu hình và checkpoint tách biệt. Chưa có đánh giá của nhà phản biện bên ngoài, TLS, quản trị khóa tập trung hoặc nghiệm thu sử dụng lâm sàng.

E308b kiểm bổ sung sau phản biện. Bản Git sạch, thư mục tạm cô lập, tải lại sáu nguồn UCI, huấn luyện lại, khớp hash dữ liệu và điểm, CSV E307 và hai khoảng bootstrap của E307 và E307b. Phản biện E309c chấp nhận phạm vi cục bộ sau sửa biên nhận. Chưa có thẩm định độc lập của chuyên gia bên ngoài.
