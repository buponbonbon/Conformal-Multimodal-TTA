# Phản biện chứng nhận đồng thời trên cùng nhãn

Đọc [bản thảo](MANUSCRIPT.md) và [Định lý 3](FRONTIER.md). Đây là phân tích toán và đối chiếu nguồn, chưa chạy thực nghiệm. Kết luận về quyền ưu tiên còn mở.

## Kiểm tra chứng minh

Với kế hoạch đã ấn định, mọi nhãn hợp lệ phải thỏa hội tất cả các mệnh đề. Có thể đổi thứ tự hai lượng từ phổ quát, nên kiểm riêng từng cặp là chính xác. Không cần chia r cho số cặp. Một nhãn làm hỏng một cặp đã đủ bác chứng nhận. Khi tìm kế hoạch, lượng từ tồn tại đứng ngoài hội. Tối đa các chi phí riêng chỉ là cận dưới. Với câu trả lời cố định, hợp của các kế hoạch riêng khả thi cho cận trên vì kiểm thêm chỉ thu hẹp miền. Với câu trả lời tự do, hai kế hoạch có thể mâu thuẫn, ví dụ yêu cầu đồng thời B thắng A và A thắng B.

Không thấy lỗi trong phép đổi chỗ của Định lý 3. Khi nhãn thật là (1,0), đổi trạng thái đã sắp về trạng thái đảo làm số bất đồng giảm lần lượt 1, 1, 2 cho ba kiểu trong chứng minh. Khi nhãn thật là (0,1), đổi cả hai nhãn giữ p và giảm hoặc giữ tích vô hướng. Phép này áp dụng cho mọi cặp cùng lúc nếu các hệ số trên U có một thứ tự tăng yếu chung. Khi ấy dùng cùng hai tiền tố, cùng phép quét và kiểm tất cả cặp tại mỗi điểm. Với q cặp, chi phí tối đa q lần cận một cặp, cộng việc tìm thứ tự chung bằng sắp theo tổng hệ số và kiểm từng cột. Nếu thứ tự chung tồn tại, tổng bằng nhau buộc bằng trên từng cột. Không thể ngầm giả định tính đồng thứ tự chỉ vì dùng chung mô hình B.

## Ranh giới độ khó có thể chứng minh

**Mệnh đề đề xuất.** Với số cặp là đầu vào, δ=0 và mỗi r nguyên không âm cố định, quyết định chi phí chung ≤L thuộc lớp NP-đầy đủ cho cả K★ và K(a). Điều này đúng với một mô hình B chung, điểm không hòa và chỉ những phép đổi chỗ rời nhau ở hạng kề nhau. Điều kiện có sẵn một số đánh giá cũ là một phần của phép dựng.

Cho thể hiện Set Cover với các tập Sᵢ phủ vũ trụ gồm các phần tử j. Trong thứ tự hạng tăng của B, dành cho mỗi tập một cặp liên tiếp (vᵢ,uᵢ) có trạng thái (0,?). Đặt aᵢ=1 cho phiên bản cố định. Thêm r cặp neo liên tiếp (0,1) đã kiểm và hai hàng đã kiểm (0,1) bất động. Aⱼ lấy từ B bằng cách đảo các cặp neo và mọi cặp i có j∈Sᵢ. Dùng chính các hạng nguyên làm điểm. Khi đó dⱼ bằng +2 tại vị trí cao và −2 tại vị trí thấp của từng cặp bị đảo, bằng 0 chỗ khác.

Gọi tⱼ là số tập chứa j có uᵢ mới kiểm với đáp án 1. Cho mọi hàng chưa kiểm bằng 0 và giữ nguyên hàng đã kiểm, Mⱼ/20000 = r+tⱼ. Gán 1 cho hàng chưa kiểm không thể giảm giá trị vì hệ số của hàng đó không âm. Mỗi bất đồng đã kiểm làm giảm nhiều nhất một đơn vị. Lật r nhãn cao của các cặp neo về 0 đạt đúng tⱼ, vẫn có hai lớp nhờ hai hàng bất động. Do đó chứng nhận tương đương tⱼ≥1 với mọi j. Đáp án 0 mới không giúp. Chi phí tối ưu bằng đúng kích thước phủ nhỏ nhất. Dựng ma trận mất thời gian đa thức. Kế hoạch kèm đáp án là chứng cứ kiểm được bằng Mệnh đề 1. Chứng minh không kết luận cho đúng hai cặp, δ dương hay khi chưa có hàng nào được kiểm. Đặc biệt, hai phần tử cần hai tập đơn riêng cho ví dụ chi phí chung 2 dù mỗi chi phí riêng là 1.

## Phần đã chồng lấn

Với z vi phạm ít nhất một cặp, gọi h(z)≤r là số bất đồng cũ. Đặt xᵢᵦ bằng 1 nếu chọn hàng i với đáp án b, cho phép nhiều nhất một đáp án mỗi hàng. Điều kiện cần và đủ để loại z là

    Σᵢ xᵢ,₁₋zᵢ ≥ r+1−h(z).

Áp dụng cho mọi z như vậy là mô hình phủ nhiều lần với ràng buộc loại trừ. Khi biết a, chỉ giữ biến đáp án aᵢ. Khi r=0 và biết a, đây chính xác là tìm số biến ít nhất cần cố định tại a để buộc đầu ra Boolean là 1, với đầu ra là hội các mệnh đề. Điều này giả định a làm hội đúng, nếu sai thì vô nghiệm. Bởi vậy ý tưởng giải thích chung không tự tạo novelty. Với r>0, yêu cầu khoảng cách Hamming trên các biến chọn mạnh hơn cố định chính xác. Mệnh đề 1 có thể tách một bất đẳng thức bị vi phạm tại kế hoạch nguyên, chưa chứng minh oracle cho nghiệm phân số.

Ba nguồn triển khai đã đọc README trực tiếp qua GitHub API, khóa theo commit. Các nguồn xác nhận phạm vi sau.

- [XDual](https://github.com/alexeyignatiev/xdual/tree/7507e98c833295185de44931a4a87419e6cd29f7) dùng đối ngẫu hitting set giữa giải thích abductive và contrastive, hỗ trợ tối thiểu theo bao hàm và số phần tử trên boosted trees. Chồng lấn trực tiếp mục tiêu logic. README không xác lập công thức hạng AUROC.
- [AbHS](https://github.com/psaikko/AbHS/tree/883470bc2939cfbac5c70f640da2c96b6f3066b3) là bộ giải abduction mệnh đề bằng implicit hitting set. Luân phiên chọn kế hoạch và tìm phản ví dụ thuộc họ phương pháp đã có. Cần đối chứng nếu đề xuất bộ giải kiểu này.
- [DBCOMSOC](https://github.com/TheoDlmz/DBCOMSOC/tree/14c9db233be31881ad7d35d80300b81bbb636703) nghiên cứu necessary/possible winner với lá phiếu thiếu. README mô tả ILP cho possible winner. Gần về thứ tự lượng từ trên các cách hoàn tất dữ liệu. Không dùng làm bằng chứng cho thuật toán tối ưu ngân sách AUROC.

Test Cover cổ điển yêu cầu tách mọi cặp đối tượng bằng ít nhất một phép thử. Ở đây chỉ cần phân biệt một vector đáp án cố định với từng nhãn xấu, không cần tách hai nhãn xấu với nhau. Đó là phủ các cặp chỉ định dạng hình sao khi r=0. Không thể viện độ khó của Test Cover để thay cho phép dựng hạng ở trên.

## Các nguồn còn cần đọc

Các truy vấn tới arXiv, OpenAlex và DBLP không trả về nội dung dùng được trong phiên này. Chưa đọc toàn văn [Sufficient Reasons for Classifier Decisions in the Presence of Domain Constraints](https://aaai.org/papers/05660-sufficient-reasons-for-classifier-decisions-in-the-presence-of-domain-constraints/), de Bontridder và cộng sự *Approximation algorithms for the test cover problem*, hay Xia và Conitzer *Determining Possible and Necessary Winners Given Partial Orders*. Cần rà thêm minimum explanations for multi-output classifiers, robust sufficient reasons, preference elicitation và robust ordinal regression. Chưa xác nhận khoảng trống trong các dòng này. Đóng góp đáng kiểm tra là ranh giới giữa thứ tự chung và số cặp tùy ý dưới cấu trúc hạng thực hiện được. Chưa có cơ sở cho điểm novelty 8,5–9 hoặc dự báo qua desk review.
