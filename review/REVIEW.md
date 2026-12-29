# Phản biện nội bộ sau V10

**Khuyến nghị sửa lớn trước khi nộp.** Ba lượt đánh giá AI độc lập về lập luận, công trình gần và bố cục. Chưa có phản biện ngoài nhóm hay báo cáo iThenticate. Mức phù hợp với ESWA phụ thuộc vào giá trị quyết định của chứng thư cho người kiểm toán.

## Các phát hiện quyết định

1. **Nghiêm trọng, đã sửa.** Đạt tối ưu ở ngân sách hiện tại chưa đủ để ngừng chi vĩnh viễn. Trong 2.089 ô được chứng minh tối ưu, 1.465 đạt trần toàn hành động, 79 ô chỉ bảo đảm thêm bước 128 đến 256, 545 ô chỉ xác nhận tại mức hiện tại. Ví dụ ở phụ lục C cho phép kiểm lại quy tắc.
2. **Nghiêm trọng, đã sửa.** Trong 648 ô ngân sách 0 chỉ hai ô đạt trần toàn hành động. Lấy 1.301 trừ 648 trộn hai định nghĩa. Đối chứng đúng là 1.299. Trên 3.888 ô ngân sách dương, cận tách nâng lên 1.800, dự trữ lên 1.830 với kế hoạch cố định, toàn bộ quy trình lên 2.089. Không gán toàn bộ mức tăng cho cận mới. Xem E392b và E408.
3. **Còn giới hạn thực nghiệm.** 543 ô tối ưu có giá trị 0. Còn 1.799 ô chưa khép khoảng cách, trung vị 2. Không có bằng chứng vượt mua trước ở cả ba phép so sánh. Không coi các ô lặp trên cùng nguồn là mẫu độc lập. Phụ lục B kiểm tra độ nhạy theo nguồn. Muốn tuyên bố ưu thế triển khai cần dữ liệu chi phí và lỗi xác minh thực tế trên nguồn mới.
4. **Giá trị ứng dụng.** Đặt câu hỏi quyết định mua, xác minh hay dừng ngay ở phần mở đầu. Giữ hệ thống làm đường kiểm chứng quyết định. Không suy từ thử nghiệm phần mềm ra khả năng chống mọi hành vi giả mạo.

## Phạm vi đóng góp có thể bảo vệ

- [Li và cộng sự](https://arxiv.org/abs/2612.01729) đã xét trần AUC dưới xác minh chọn lọc. [Dervovic và Cashmore](https://arxiv.org/abs/2504.18385) nghiên cứu chỉ số thiếu nhãn. Cận chỉ số và bất định nhãn nói chung không đủ tạo tính mới.
- [Kuboyama](https://arxiv.org/abs/2609.18622) xét ngân sách chứng nhận người thắng. Không tuyên bố đầu tiên về dừng hay chứng nhận theo ngân sách. Cần phân biệt mục tiêu số cặp cố định dùng chung nhãn và hai thao tác có mức tin cậy khác nhau.
- [Hara](https://doi.org/10.1007/s10994-024-06603-1) và [Satoh–Uno](https://doi.org/10.1007/11811220_30) cần được xét khi quy công cho kỹ thuật tối ưu. Trọng tâm hẹp là cận dự trữ q dưới các tập lỗi lồng nhau khi nhãn mua vẫn có thể sai. Mức tăng riêng chỉ 30 ô với kế hoạch cố định.
- E411 ghi nguồn đã kiểm. Chỉ kiểm được siêu dữ liệu hoặc tóm tắt của một số tài liệu. Cần đối chiếu toàn văn Satoh–Uno và [Goyal](https://doi.org/10.5281/zenodo.23812960) trước khi tuyên bố ưu tiên. Tác giả cần khai rõ phần dùng lại từ bài đã công bố hoặc đang xét nếu có, gồm dữ liệu, định lý, mã và hình.

## Bố cục và kiểm tra trước khi gửi

Đối chiếu [Fajri et al., ESWA 242, 122842](https://doi.org/10.1016/j.eswa.2023.122842), bản nhà xuất bản 12 trang, 5 hình, 7 bảng. Bài cùng hướng chọn nhãn, khác mục tiêu. Tham khảo thêm [Deeva et al.](https://doi.org/10.1016/j.eswa.2022.118182). Bản sửa tổ chức thành mở đầu, nghiên cứu liên quan, phát biểu bài toán, phương pháp, thiết kế thực nghiệm, kết quả và thảo luận, kết luận. Hai hình đầu lần lượt mô tả quy trình và hệ thống. Bốn phụ lục lưu dữ liệu nguồn, độ nhạy, ví dụ và hướng dẫn tái lập.

Bản hai cột dùng elsarticle 5p để xem bố cục. Đây không phải mẫu in bắt buộc. [Hướng dẫn ESWA](https://www.sciencedirect.com/journal/expert-systems-with-applications/publish/guide-for-authors) trả HTTP 403 khi kiểm tra. Trước khi gửi cần đối chiếu quy định hiện hành về ẩn danh, highlights, tệp hình, thông tin tác giả, CRediT, tài trợ, xung đột lợi ích, quyền dữ liệu và khai báo AI. Không tự điền các cam kết thay tác giả.
