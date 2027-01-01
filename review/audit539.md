# E539b · Rà soát trích dẫn cho hai bản PDF

Đối chiếu theo tên tác giả và năm trong mã nguồn LaTeX, xem danh sách tại main.txt và supplementary.txt của E539b. Main có 44 mục, phụ lục 19, giao 15, hợp 48. Đây là số nguồn gồm cả tài liệu phần mềm và gói nghiên cứu. Không coi tất cả là bài phản biện. Kiểm tra khớp tên năm không chứng minh nội dung của mọi nguồn.

## Đối chiếu 16 mục từng dẫn tới arXiv

| Mục cũ | Xử lý |
|---|---|
| Ash 2020, Sener 2018 | ICLR qua OpenReview. Trang yêu cầu xác minh trình duyệt nên chưa đọc lại được hai bản đích trong phiên. |
| Golovin và Krause 2011 | Giữ thông tin JAIR 42, 427–486. Không gắn DOI chưa xác minh. |
| Golovin và cộng sự 2010, Grinsztajn 2022, Northcutt 2021 | Đối chiếu tiêu đề trong kỷ yếu NeurIPS và track Datasets and Benchmarks. |
| Gupta 2011, Peterson 2019 | Crossref xác nhận DOI 10.1109/FOCS.2011.48 và 10.1109/ICCV.2019.00971. |
| Papadopoulos 2016 | Trang bài CVPR trên CVF. |
| Houlsby 2011 | Dẫn cách dùng BALD của Gal và cộng sự tại ICML 2017. Không quy công phát minh BALD cho Gal. |
| Goh và Mueller 2023 | Dẫn tài liệu hàm chấm điểm của Cleanlab cho phần triển khai. Bản thử dùng 2.7.1, trang stable có thể thay đổi. |
| Chow 2015, Duan 2026 | Bỏ hai so sánh phụ về tối ưu chính sách và luồng thay đổi. |
| Fernández-Barrios 2026, Kuboyama 2026, Li 2026 | Chưa xác minh bản chính thức. Bỏ so sánh cụ thể và các kết quả vay mượn. Giữ hồ sơ riêng trong prior-work.txt. Phải kiểm tra lại trước bất kỳ tuyên bố ưu tiên nào về nhãn chung, ngân sách chứng nhận và AUROC với xác minh chọn lọc. |

## Phạm vi hỗ trợ

- Main mục 2–5 bổ sung Begg và Greenes cho sai lệch do xác minh chọn lọc, Grinsztajn cho nguồn dữ liệu, Efron cho bootstrap, Dixon và Mood cho sign test. Bỏ Quinlan vì không đánh giá ID3. Giữ nguồn nền tảng dù cũ khi dẫn đúng phương pháp gốc.
- S1–S8 bổ sung nguồn mô hình rừng, bootstrap và sign test. S9–S13 dẫn scikit-learn, PMLB và mô tả biến thể BALD. S14–S16 dẫn tài liệu HiGHS và CP-SAT. S17–S21 phân biệt dữ liệu CIFAR-10H của Peterson với phiếu đánh giá của Northcutt. Các phép thử và định lý tự xây dựng được mô tả trong bài, không gán cho nguồn ngoài.
- Giữ Goyal dưới dạng gói nghiên cứu Zenodo vì đây là đối chứng trực tiếp. Không có bằng chứng trong đợt rà soát này để đổi thành bài tạp chí.
- Không xác minh toàn văn từng nguồn hay toàn bộ DOI. Các tài liệu phần mềm mô tả công cụ, không chứng minh bảo mật hệ thống hoặc hiệu năng thuật toán. Chưa thể kết luận không còn công trình chồng chéo.
