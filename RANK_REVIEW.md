# Thẩm định đề xuất kiểm toán thứ tự AUROC

**HOLD cho đề tài chính.** Dừng claim tiết kiệm chi phí của MILP trên hai nghiên cứu hiện có. Giữ kết quả lý thuyết làm ứng viên phản biện. [Định nghĩa, giả thiết, dữ liệu](RANK_AUDIT.md).

## 1. Kiểm tra độc lập với bộ giải

[E012](verify_reduction.py) dùng so sánh từng cặp dương/âm và tính nửa điểm khi hòa, không gọi solver hoặc công thức tổng hạng. Với 1.099 đồ thị đơn có nhãn 1–5 đỉnh, xét mọi tập 0, 1, 2 lần lật, mọi panel bỏ một người đọc và cả panel đầy đủ. Đã kiểm tra cả hai dạng điểm. Mọi cặp (tập lật phá dấu, người bị bỏ) đúng như dự đoán. Không có ca phụ trong tập phá dấu. Vì thế tối ưu kiểm tra chỉ cần xét tập con đỉnh. [Số đếm](results/E012/checks.csv). Tính toán hữu hạn chỉ kiểm lỗi, tính tối thiểu theo phủ đỉnh là hệ quả khi đã xác nhận tập cạnh.

### Mở rộng lập luận sang đúng ba mức điểm

Với k=2, r=0 và số người đọc không bị chặn, bài quyết định có tồn tại tập kiểm cỡ ≤B giữ dấu dương nghiêm ngặt cho panel đầy đủ và từng panel bỏ một người đọc thuộc NP (kiểm mọi tập lỗi cỡ ≤2). Quy dẫn từ Vertex Cover trong đề cương vẫn đúng trong lớp điểm thứ bậc ba mức sau đây.

- Thêm 0–2 ca âm không thay đổi để N chia hết cho 3. Mỗi người đọc có N/3 ca ở mỗi mức 0,1,2 trong mỗi quy trình. Với từng người, gán các khối trong quy dẫn vào các mức liên tiếp, điền các vị trí thừa giống nhau ở A và B. Mỗi mức cần tối đa hai vị trí cho các khối nên đủ chỗ. Hạng giữa của hai mức kề nhau cách nhau N/3, do đó mọi chênh hạng bằng chênh điểm nhân cùng hằng số dương. Chuẩn hóa bỏ hằng số này.
- Bốn người cơ sở, mỗi người hoán đổi một ca dương tăng 1 với một ca âm giảm 1, các cặp rời nhau. Tổng T có biên 4. Mỗi cạnh dùng ba người chỉ đổi các ca dương. Người thứ nhất có D giảm 2 ở mỗi đầu mút, tăng 1 ở bốn ca phụ. Mỗi người còn lại tăng 1 ở mỗi đầu mút, giảm 1 ở hai ca phụ khác nhau giữa hai người. Ba vector cộng thành 0.
- Bỏ người cơ sở còn biên 3, mỗi lỗi hại tối đa 1. Bỏ một người bù còn biên 4, mỗi lỗi hại tối đa 1. Bỏ người đầu của cạnh còn T−D có biên 4, chỉ hai đầu mút có thiệt hại 2. Lật cả hai đưa biên về 0. Mọi tập lật khác cỡ ≤2 vẫn giữ dấu. Hai lớp luôn còn ca. Vậy một tập kiểm chặn mọi trường hợp hòa hoặc đảo khi không phát hiện lỗi khi và chỉ khi nó chứa một phủ đỉnh. Giữ nguyên ngân sách B, số người đọc 4+3|E|. Suy ra NP-complete cho phiên bản quyết định này nếu lập luận đứng vững.
- Không suy ra khó khi số người đọc cố định. Không suy ra khó cho yêu cầu đảo nghiêm ngặt, vì ví dụ tạo hòa. Cân bằng ba mức là cấu trúc nhân tạo. Chưa chứng minh kết quả này là mới.

### Biên khả giải khi cả R người đọc và L mức cố định

Với p=R+1 panel, nhóm các ca theo nhãn và vector điểm ở cả hai quy trình. Có ≤2 L^(2R) kiểu. Trong một kiểu t, mỗi panel j có chung thiệt hại nguyên w_jt theo hạng nhân đôi. Quyết định số ca kiểm x_t trong n_t ca. Với mỗi panel, đối thủ có thể chọn tối đa k ca trong đó tối đa r đã kiểm. Tổng hại cực đại bằng min trên a,b≥0 của

    k a + r b + Σ_t [(n_t−x_t)(w_jt−a)₊ + x_t(w_jt−a−b)₊].

Đây là đối ngẫu của hai hạn ngạch lồng nhau trong đề cương. Đặt c=a+b. Miền 0≤a≤c, các điểm gãy là a hoặc c bằng một mức w. Có thể chặn c bởi max w (đồng thời giảm a nếu cần). Hàm tuyến tính từng mảnh nên có nghiệm tại đỉnh với a,c thuộc tập gồm 0 và các mức w. Liệt kê cặp cho từng panel, giữ tổ hợp thỏa các biên bằng bài toán nguyên tuyến tính theo x_t. Số biến và số tổ hợp chỉ phụ thuộc R,L. Theo [Lenstra 1983](https://doi.org/10.1287/moor.8.4.538), đây là lập luận FPT theo (R,L) với chi phí kiểm đồng nhất, không phải chứng cứ chạy nhanh. Chưa giải quyết R cố định với điểm liên tục. Kỹ thuật ILP số chiều cố định là có sẵn.

## 2. Mức chồng chéo

| Thành phần | Đánh giá | Bằng chứng và giới hạn |
|---|---|---|
| Hạng Mann–Whitney, ảnh hưởng tuyến tính của một lần lật, đổi thứ hạng vì nhãn sai | Cao | [Northcutt et al.](https://github.com/cleanlab/label-errors), [ROCS](https://github.com/cran/rocs/blob/master/man/e.roc.Rd), [fragility](https://github.com/cran/fragility). Các mục tiêu khác nhau nhưng không nhận khái niệm độ nhạy là mới. |
| Chọn ít ca để đánh giá mô hình | Cao về mục đích | [Kossen et al.](https://proceedings.mlr.press/v139/kossen21a.html), [CAMS](https://neurips.cc/virtual/2024/poster/94616). Ước lượng hay chọn online khác chứng nhận tất định trên panel cố định. |
| Tập kiểm tối thiểu khi r=0 | Rất cao về cấu trúc | Với biến Boolean e chỉ lỗi, miền tổng e ≤ k, hàm f(e) là hội các bất đẳng thức giữ dấu. Kiểm S không phát hiện lỗi tương ứng cố định e_S=0 đủ suy ra f=1. Đây chính là minimum sufficient reason có ràng buộc miền. Xem [AAAI 2022](https://aaai.org/papers/05660-sufficient-reasons-for-classifier-decisions-in-the-presence-of-domain-constraints/), [XDual](https://github.com/alexeyignatiev/xdual). Khi r>0, mỗi tập lỗi xấu phải trúng ít nhất r+1 lần, là set multicover. Tương đương này chưa tự chứng minh NP-hard trong lớp ma trận hạng hiện thực được. |
| MILP và đối ngẫu, FPT bằng gom kiểu | Cao về kỹ thuật | [Fortification](https://doi.org/10.1287/ijoc.2021.1111) cùng họ thiết kế phòng vệ, khác hàm mục tiêu. Không tuyên bố sáng tạo công cụ tối ưu. |
| Quy dẫn thực hiện được bằng ba mức dưới ràng buộc bỏ một người đọc | Chưa rõ, phần đáng giữ | Chưa tìm thấy trùng khít trong tập đã sàng lọc. Phải đối chiếu thêm lý thuyết tập điều kiện đủ cho hội các ngưỡng, interdiction, ordinal ranking, MRMC và sai nhãn chung. |

[E013](screen_rank.py) sàng lọc metadata [PaperCopilot phiên bản cố định](https://github.com/papercopilot/paperlists/tree/c9e8ea38d659b1bac5afd31e1c21d8054ec6d4f9) qua GitHub. [43 tệp](results/E013/sources.csv) thuộc 9 chuỗi hội nghị, năm không liên tục 2020–2026. 83.239 bản ghi có tiêu đề, 81.499 có trường tóm tắt không rỗng. [29 trúng bộ lọc](results/E013/hits.csv) gồm cả dương giả, bản trùng và bài bị từ chối. Đây không phải 83.239 bài đọc toàn văn. Ví dụ KDD 2023 “Fragility Index: A New Approach for Binary Classification” chỉ có tiêu đề, cần kiểm tra toàn văn. Truy vấn OpenAlex, Crossref, PubMed, arXiv đều 403 ngay cả khi thử lại. Thiếu tạp chí thống kê, OR, chẩn đoán và các công trình cũ. Không suy diễn tỷ lệ trùng từ số hit.

## 3. Kiểm tra giá trị thực nghiệm

[E014](prune_controls.py) lấy hợp nghiệm đơn lẻ rồi lần lượt thử bỏ các ca theo mức rủi ro tương đối tối đa tăng dần. Chỉ bỏ nếu vẫn an toàn theo kiểm tra top-k. Không tra optimum khi chọn. [Kết quả](results/E014/prune.csv) khớp optimum 12/12 cấu hình khả thi, trong đó 9 ô cần kiểm thật sự. Bỏ theo thứ tự ngẫu nhiên cũng có trung vị khớp ở cả 12 ô. Các cấu hình không độc lập, chỉ có hai nghiên cứu cũ. Đây là baseline hậu nghiệm, dùng chung hàm kiểm tra, không có bảo đảm tối ưu tổng quát. MILP vẫn chứng minh tối thiểu. Không suy ra tiết kiệm chi phí thực địa, độ tin cậy lâm sàng hay xác suất qua desk review.

**Quyết định** chỉ đầu tư sâu nếu phản biện ngoài nhóm xác nhận tính mới của lớp ba mức hoặc tìm được ranh giới khó hơn cho ít người đọc, đồng thời có nghiên cứu tái thẩm định thật nếu nhắm tạp chí y sinh. Không đổi tiêu chí sau khi thấy 12 ô hòa.
