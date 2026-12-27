# E212–216 • Kiểm định ngân sách trên nhãn nhị phân gốc

**NO-GO cho ESWA theo [kế hoạch đã khóa](NATURAL.md).** Cận tăng trên 10/10 tác vụ nhưng chỉ thêm một cảnh báo trong khi yêu cầu ít nhất ba. Không đổi ngân sách sau khi xem kết quả. Không mở giai đoạn web.

| Tác vụ | Cận đối chứng mạnh nhất | Cận mới | Thêm cảnh báo tại 102 nhãn |
|---|---:|---:|---|
| Chess |91|96|Không|
| Churn |79|101|Không|
| Clean1 |68|78|Không|
| Coil2000 |80|98|Không|
| Hypothyroid |95|113|Có|
| Magic |69|82|Không|
| Phoneme |75|85|Không|
| Spambase |71|94|Không|
| Tic-tac-toe |73|77|Không|
| Titanic |75|85|Không|

Mức tăng 13,3 mẫu trên 256, tương đương 5,195 điểm phần trăm. Khoảng percentile bootstrap 95% theo tác vụ 3,672–6,719, 10.000 lần lấy mẫu. Tất cả cận có xét nhãn chung được kiểm tra lại từ điểm bằng số nguyên. Hai đối chứng MILP trả cùng giá trị trên cả mười tác vụ. Ràng buộc tỷ lệ lớp là xấp xỉ tiếp tuyến, chưa tối ưu trên từng tỷ lệ khả dĩ. Đối chứng dựa vào trạng thái tối ưu của HiGHS với gap 0 và kiểm tra nghiệm nguyên, chưa có chứng thư độc lập về tối ưu. Không suy ra tiết kiệm nhãn, tính khả thi hay hiệu quả lâm sàng.

Dùng PMLB qua Git LFS, E213 thất bại trước khi nhận điểm. E214 hoàn tất chín tác vụ. E215 bổ sung Titanic bằng trung vị tập huấn luyện sau lỗi giá trị thiếu. Một lần chia theo dòng mỗi nguồn, có thể trùng thực thể. Các trò chơi và mô phỏng giới hạn tính đại diện. Mã hóa đặc trưng theo bản phân phối PMLB. Thời gian tính cận mới tối đa 0,441 giây, không gồm huấn luyện và đối chứng.

[Thử quy mô](../results/E216/scale.txt) trên a9a riêng, 256 dòng. Năm, bảy và mười cặp mất 1,296, 1,466 và 12,818 giây. Đỉnh RSS toàn tiến trình khoảng 64,25 MiB. Chỉ một lượt, gồm khởi tạo ở phép đo đầu. Số vector tăng từ 33 lên 1025.

[Rà soát tiêu đề](../results/E216/prior.json) trả 65 bản ghi trước khử trùng, một truy vấn Crossref lỗi 429. [Kuboyama](https://arxiv.org/abs/2609.18622) đã có cận trước khi xem nhãn. [Active Testing](https://arxiv.org/abs/2103.05331) và [Online Active Model Selection](https://arxiv.org/abs/2010.09818) là các hướng lân cận cần phân biệt với bảo đảm cho mọi cách hoàn tất nhãn. Chưa xác lập ưu tiên cho kết hợp nhiều phán quyết AUROC. Không dùng kết quả tìm tiêu đề làm bằng chứng độc quyền.

[Đầu ra](../results/E216/report.txt) lần lượt là tên, cận đơn, LP, cận mới, MILP, MILP bổ sung tỷ lệ lớp, chênh lệch và giây. Chạy natural.py trong thư mục gốc với mã lượt mới và tên các tác vụ theo NATURAL.md, tạo trước results/E tương ứng. report.py nhận mã lượt và cần cache điểm /tmp/nat_*.npy. Không ghi đè lịch sử.
