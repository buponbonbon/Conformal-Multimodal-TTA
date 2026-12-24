# Chứng nhận không cần trần lỗi và giới hạn số ảnh phải kiểm

Giữ điểm cố định và cùng nhãn cho tất cả nhóm. Với một nhóm, d là chênh hạng trung bình B−A, P là số ảnh dương và δ≥0. Biên cần dương là d·y−δP(n−P). Xét cả P=0 và n với biên bằng 0 vì tổng d bằng 0. Điều đó ngăn chứng nhận khi chưa bảo đảm đủ hai lớp.

## Tính chính xác sau mỗi lần kiểm

Với tập đã kiểm S và q ca dương đã biết, sắp hệ số chưa kiểm thành c₁≤…≤cᵤ. Biên nhỏ nhất với s ca dương bổ sung là tổng d của các ca dương đã biết cộng tổng s phần tử đầu, trừ δ(q+s)(n−q−s). Thay một hệ số đã chọn bằng hệ số nhỏ hơn chưa chọn không tăng biên. Lấy min trên s=0..u và mọi nhóm là điều kiện cần và đủ. Độ phức tạp O(n log n) mỗi nhóm mỗi bước. Phải xét mọi cách gán còn lại, kể cả khi nhãn cũ đã sai nhiều hơn dự kiến.

## Đối ngẫu rời rạc

Đặt h(t)=min trên p nguyên từ 0 đến n của tp−δp(n−p). Với mọi t, biên nhỏ nhất không dưới

    h(t) + Σ_{i∈S} (d_i−t)y_i + Σ_{i∉S} min(0,d_i−t).

Tại s tối ưu, chọn t trong giao của [c_s,c_{s+1}] và [δ(n−2(q+s)−1),δ(n−2(q+s)+1)]. Dùng vô cực ở đầu thiếu của c. Giao khác rỗng do so sánh giá trị tối ưu với hai lân cận hợp lệ. Công thức thứ hai cho phép p=q+s đạt min trong h, còn công thức thứ nhất chọn đúng s hệ số rẻ nhất, kể cả khi hòa. Vì vậy đạt đẳng thức. Có thể giới hạn |t|≤δn do các điểm gãy của h và tổng độ dốc từ các hạng còn lại. Cụ thể khi t>δn thì h=0 và các hạng còn lại không tăng theo t, khi t<−δn thì h có độ dốc n và tổng độ dốc không âm.

E029 dùng t này để ước lượng lợi ích khóa ca i ở nhóm có biên xấu nhất. Lợi ích tại t cố định là (d_i−t)y_i−min(0,d_i−t). Nó là cận dưới cho mức tăng của chính nhóm đó sau tối ưu lại. Thay y_i bằng xác suất giả định để xếp thứ tự không bảo đảm mức tăng thực, cũng không bảo đảm tối ưu cho mọi nhóm. Điều kiện dừng luôn tính lại chính xác.

## Tối ưu khi đã biết đáp án

E030 dùng nhãn đích y đã biết, biến x_i cho biết có mở ca i. Với mỗi nhóm có t riêng, chặn h bởi n+1 đường thẳng. Mỗi ca có biến v_i không vượt 0 và d_i−t khi chưa mở. Nếu mở nhãn 1 thì nới cận 0, nếu mở nhãn 0 thì nới cận d_i−t. Các hằng nới lấy tại hai biên của t. Yêu cầu h+Σv_i dương cho mỗi nhóm, tối thiểu tổng x. Trong E030 nhân biên với 1000 để mọi giá trị biên là nguyên, nên ngưỡng ≥1 là chính xác. Các ca cùng cột d và cùng nhãn đổi chỗ được. Mọi quy trình mở ca tuần tự thành công cũng tạo một tập S khả thi. Chi phí tối ưu hậu nghiệm vì thế là cận dưới số ca của mọi quy trình đó, không phải quy tắc khả dụng khi chưa biết nhãn.

Phạm vi chỉ gồm điểm cố định, δ≥0, ảnh có chi phí bằng nhau và mọi nhãn chưa xem đều có thể đổi. Không suy ra giới hạn cho hệ thống có thông tin ngoài, chi phí theo bệnh nhân, suy luận xác suất hay thời gian làm việc. Công thức dùng hạng, sắp xếp, đối ngẫu hàm lồi và MILP quen thuộc. Cần đối chiếu với minimum certificates, active testing, robust optimization và partial identification trước khi nhận quyền ưu tiên.

## E031 · Cận dưới không dùng bộ giải tối ưu

Với một nhóm và t cố định, chọn m lợi ích khóa lớn nhất tối đa hóa cận đối ngẫu trong mọi tập m ca. Có thể đổi thứ tự hai phép max theo t và theo tập khóa hữu hạn. Với mỗi tập khóa, hàm đối ngẫu tuyến tính từng đoạn với điểm gãy ở d_i, giao hai đường liên tiếp trong h và hai đầu miền t. Vì vậy chỉ cần xét hợp các điểm này, không cần thêm giao điểm của các đường lợi ích khi thứ tự thay đổi. E031 dùng hạng nhân hai bằng đếm so cặp và số nguyên. Sáu chi phí tối thiểu riêng là 540, 528, 546, 531, 537, 531. Bất kỳ tập chung nào đều cần ít nhất 546 ảnh. Cận này tự loại mốc 508 dù chưa chứng minh riêng giá trị chính xác 550 của MILP. Hai phép kiểm dùng chung khâu nạp dữ liệu và cùng lập luận đối ngẫu, không phải phản biện độc lập bên ngoài.
