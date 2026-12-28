# V8 · khóa trước E381, gốc 5da9825

Giữ nguyên V1–7. Log, commit và push riêng từng ma trận kể cả âm. Không lưu nhãn hoặc điểm thật. Mục tiêu chốt ở V9 nếu qua phản biện.

1. E381 rà song song active testing, active cleaning, acquisition with noisy tests, adaptive submodularity, test selection, AUROC robustness. Lưu URL/DOI và lỗi. Phân biệt metadata và toàn văn. Không nhận quyền ưu tiên nếu chưa loại trừ tương đương.
2. E382 kiểm vét cạn 32 bảng 8 hàng, 4 cặp có ties seed 382, mọi hành động, e=1,2,3 và r=0,1. Lỗi toàn bộ nhãn đã thấy ≤e, riêng nhóm kiểm ≤r, khác stress E371. So cực trị với đếm cặp trực tiếp, đơn điệu, trần, r=0 khớp V7, không sai khác. Tối ưu chính xác hành động hồi cứu trên bảng nhỏ. Thử thêm quyết định minimax trước khi biết nhãn mua, so với tối ưu tĩnh cùng thông tin, chi phí 1–4. Kiểm mọi nhánh và không đọc nhãn ẩn.
3. E383 đối chứng mù nhãn trên 18 nguồn E244 đã dùng, 36 panel 1024 hàng 10 cặp. Không dùng anchor phụ thuộc nhãn. O là 716 vị trí ngẫu nhiên. Seed 383,384,385. Mua 2–5, kiểm 1–3. e=1,5,10 và r=0,1. Ngân sách 0,128,256,512,768,1024,1536. Mỗi chính sách một thứ tự tuần tự, cập nhật sau mỗi 16 hành động, không thử nhiều phương án rồi chọn theo đáp án. Dừng prefix trước khi vượt giá. Không kiểm lại nhãn vừa mua. Kiểm không rò rỉ bằng đảo nhãn chưa thấy khi lập batch. Không sửa nhãn khi kiểm, mô phỏng không phải nghiên cứu tiền cứu.
4. Xếp mua theo tổng |d|/giá trên cặp chưa giải quyết, kiểm theo mất mát có hướng vượt ngưỡng lỗi thứ e+1 chia giá, bỏ r phần tử lớn nhất mỗi cặp khi kiểm còn có thể sai. Hướng từ dấu margin quan sát. Đối chứng mua thuần, kiểm thuần, mua trước rồi kiểm, xếp |d|/giá chung, ngẫu nhiên, rẻ nhất, phiên bản tĩnh của đề xuất. Thêm đối chứng mạnh lấy max hậu nghiệm tất cả đối chứng theo ô. Cùng giới hạn số lần cập nhật và đánh giá, báo riêng đối chứng hậu nghiệm. Đối chiếu độc lập số chứng nhận, không vượt giá hay giảm theo ngân sách.
5. E384 endpoint chính là tổng số chứng nhận trên lưới, trung bình seed và panel trong nguồn, paired bootstrap 20000 mẫu nguồn seed 384. Muốn tuyên bố thắng phải có cận dưới dương ở cả sáu cấu hình so với từng đối chứng triển khai được (Bonferroni 95% cho 42 so sánh). Báo hiệu số và thắng/hòa/thua, giữ HOLD nếu trượt. Không dùng lại 18 nguồn như holdout độc lập. Kiểm tra mất mát vì r=1 và đối chiếu độ nhạy riêng. Không bỏ ca bất lợi.
6. Phụ lục V8 cần định lý, đối chứng, hạn chế, tham chiếu, dữ liệu theo nguồn, tái lập từ Git và kiểm tra hồi quy web/database V7. Không gộp vào bản nộp nếu thiếu holdout mới, đánh giá độc lập hay còn phát biểu trái dữ liệu. Chưa triển khai công khai.

## Khóa bổ sung trước E385–387

- E385 xác nhận ngoài E244 trên các bảng Rdatasets chưa dùng ở E331/E365b theo danh sách cố định trong transfer8.py. Lấy tối đa 10 bảng đầu đủ điều kiện theo thứ tự, tối thiểu 6. Báo bảng thiếu, SHA, mục tiêu. 64 hàng test phân tầng, 44 hàng thấy ban đầu, 4 cặp RF/ET như E331, 3 seed, ngân sách 0,8,16,32,48,64,96. Giữ e,r, bootstrap và điều kiện thắng E384. Bảng nhỏ và batch 16 là stress chuyển cỡ mẫu, không gộp suy diễn với E383.
- E386 kiểm mọi nhánh của hai ví dụ thích nghi thắng bằng thuật toán độc lập, đếm cặp trực tiếp, xuất cây quyết định và xác nhận nghiệm tĩnh tốt nhất. Không suy rộng tỷ lệ thắng. Đối chiếu trần chính xác ở 18 nguồn với phương án đạt được, ghi riêng ca chưa khép được. Không tuyên bố tối ưu cho các ô chưa có chứng cứ.
- E387 xuất Git kiểm nhanh E382, thống kê E384, một panel E383, web và lịch sử E380. PDF phụ lục không tràn dòng, kết quả và số tham chiếu khớp. Kiểm tra thủ công bố cục. Nếu nguồn ngoài không đủ, giữ HOLD.

### E386b · bổ sung sau khi biết E383–386, phân tích thăm dò

Cận cần theo từng cặp cho mọi kế hoạch bằng tổn thất trên hàng còn ẩn và lỗi còn lại sau kiểm. Dùng số nguyên để kiểm chứng. So với trần toàn hành động E386. Kiểm tất cả ngân sách E382 với nghiệm tối ưu hồi cứu, mọi giá trị thực đạt E383 và không giảm khi tăng giá ngân sách. Chỉ giữ nếu không sai cận và khép thêm ít nhất 5% trong 3.235 ô chưa khép. Không thay tiêu chí hiệu quả E384. E387 kiểm thêm tái lập E386b.

### E386c · cận nhóm thăm dò

Với cùng dữ liệu, kiểm tất cả nhóm lớn hơn nghiệm đạt được. Dùng tổn thất gộp trên hàng ẩn và lỗi không tránh được trên r hàng đã thấy. Kiểm từng nhóm bằng ngân sách mua phân số, kết hợp loại trừ từng cặp E386b. Không sai trên E382, không loại phương án khả thi E383, không giảm cận khi tăng ngân sách. Chỉ giữ nếu khép thêm ít nhất 50 ô ngân sách dương. Không tính 648 ô ngân sách bằng 0 vào tỷ lệ khép chính.

E389 kiểm tích hợp sau sửa bảng LaTeX. Xuất Git sạch. Kiểm E382, E384, E386b trùng byte, một panel 1.008 ô trùng từng giá trị kể cả khi kiểm đảo nhãn ẩn ở mọi batch, Chromium và E380, PDF 7 trích dẫn không tràn. Không chạy lại 18 nguồn hoặc tải lại E385.
