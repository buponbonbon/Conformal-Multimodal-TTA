from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor
for name,face in [('body','DejaVuSans'),('heavy','DejaVuSans-Bold'),('title','DejaVuSerif')]:
    fm.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+face+'.ttf'))
pdf=Canvas('paper/review-vi.pdf',pagesize=(595,842))
pdf.setTitle('Phản biện phương pháp • AUROC ghép cặp')
ink='#122F3A';teal='#006E65';red='#9C4127'
def line(x,y,t,font='body',size=10,color=ink):
    pdf.setFillColor(HexColor(color));pdf.setFont(font,size);pdf.drawString(x,y,t)
def page(i,title,sub):
    global y
    line(45,799,'PHẢN BIỆN PHƯƠNG PHÁP     /     AUROC GHÉP CẶP', 'heavy',9,teal)
    line(500,799,'E074–075','heavy',9,teal)
    pdf.setStrokeColor(HexColor('#B7CEC9'));pdf.line(45,786,550,786)
    line(45,743,title,'title',22)
    line(45,718,sub,'heavy',10,red)
    line(45,32,'Đánh giá nội bộ bằng mã viết riêng   •   Chưa qua phản biện bên ngoài','body',8)
    line(512,32,str(i)+' / 3','heavy',9,teal)
    y=684
def para(t):
    global y
    for s in simpleSplit(t,'body',11.1,502):
        line(45,y,s,'body',11.1);y-=17
    y-=11
def head(t,url=None):
    global y
    line(45,y,t,'heavy',12,teal)
    if url:pdf.linkURL(url,(45,y-3,540,y+14))
    y-=22
def end():
    print(y);assert y>40
    pdf.showPage()
page(1,'Giữ hướng phương pháp','Chưa nộp ESWA. Chưa có lý do để hạ mục tiêu chỉ vì trùng ý tưởng chung.')
head('Phán quyết')
para('Phần mạnh nhất của bản sửa là cách chứng nhận đồng thời nhiều chênh lệch AUROC khi một số nhãn đã đọc vẫn có thể sai. Phần yếu nhất là lợi ích bổ sung của hệ thống chọn ca so với một quy tắc đơn giản. Hai phần này cần được đánh giá riêng.')
head('Kết quả kiểm tra độc lập với mã cũ')
para('E074 tính AUROC trực tiếp bằng cách đếm từng cặp dương–âm, rồi đối chiếu với một thuật toán mới sắp thứ hạng và tách số ca dương trong tập đã đọc thành hai dãy chẵn, lẻ. Cả 218.700 giá trị trên 12 bảng sáu ca đều khớp. Có 639 lần phải hiệu chỉnh một đơn vị trong 43.740 phép so sánh ở biên 0,01. Các lần kiểm tra này dùng lại cùng bảng, không phải các nghiên cứu độc lập.')
para('E075 tính lại phía bất khả thi bằng 19 đoạn ngân sách, 309 lá của cây chia miền giá và kiểm tra lại từng lá bằng sắp xếp đầy đủ. Kết quả tái lập trên cùng dữ liệu RSNA, không có nhóm bệnh nhân mới. Không có phản biện viên bên ngoài tham gia.')
head('Giới hạn nào đã được xác định?')
para('Với 26.684 ảnh, hai đối chứng, biên nghiêm ngặt 0,01 và giả định nhãn lịch sử được xác nhận, 17.228 ảnh đủ tại 1,66%. Mọi kích thước đều bị loại tại 1,67%. Cận cho ngưỡng liên tục là từ 286/17.228 đến 0,0167. Chưa xác định chính xác giá trị thực trong khoảng này.')
head('Điều kiện ứng dụng vẫn trượt')
para('Ở ngân sách 75%, hệ thống tìm được 9 phương án trên 90 cấu hình, đối chứng mạnh đạt 8. Mức tăng 1,11 điểm phần trăm trên một bộ dữ liệu thấp hơn mốc 5 điểm trên hai bộ. Lần thắng thêm trên Sonar chỉ cho phép 0 lỗi sau làm tròn. Đây chưa phải bằng chứng tiết kiệm công sức trong thực hành y khoa.')
end()
page(2,'Phần nào còn có thể bảo vệ?','Các tiêu đề màu xanh dẫn đến tài liệu đối chiếu.')
head('01   Ngân sách nhãn và chứng nhận thứ hạng','https://arxiv.org/abs/2609.18622')
para('Kuboyama đã nghiên cứu tập nhãn đủ cho lựa chọn mô hình theo AUGRC. Goyal đã nghiên cứu nhiều đảo chiều accuracy dưới cùng ngân sách sửa nhãn. Kết hợp hai ý tưởng có thể biểu diễn yêu cầu bằng phủ đa bội. Điểm còn cần bảo vệ là cách khai thác cấu trúc của AUROC để tránh liệt kê mọi cấu hình nhãn vi phạm.')
head('02   Ngân sách bất định thay đổi theo quyết định','https://doi.org/10.1007/s10288-012-0217-9')
para('Poss đã công bố mô hình ngân sách bất định biến thiên năm 2013. Công thức lấy phần nguyên của tỷ lệ nhân số ca, tự nó, không đủ là đóng góp. Điểm đáng kiểm chứng là cận loại trừ có thể kiểm tra lại cho mọi kích thước dưới hai ràng buộc AUROC cùng lúc.')
head('03   Phân bổ tài nguyên lồi và ràng buộc khoảng cách','https://doi.org/10.15807/jorsj.62.109')
para('Minamikawa và Shioura đã xử lý phân bổ lồi rời rạc với ràng buộc khoảng cách L1. Với một kế hoạch đã biết, sai lệch nhãn nhị phân chính là khoảng cách L1. Cần phân biệt bài toán kiểm một kế hoạch với việc chọn tập dùng chung khi mỗi đối chứng sắp thứ hạng khác nhau.')
head('04   Tối ưu rời rạc theo tính chẵn lẻ','https://doi.org/10.1137/040618710')
para('Ando, Murota và Shioura cùng các cộng sự đã nghiên cứu trao đổi rời rạc và tính lồi trên các tập có cấu trúc bước nhảy. Bản sửa chứng minh trực tiếp bằng làm tròn trung điểm. Chưa xác định được liệu định lý mới có phải hệ quả trực tiếp của một kết quả tổng quát không.')
head('05   Lựa chọn mô hình theo nhóm','https://arxiv.org/abs/2612.01868')
para('Archer và Kelbel đưa ra khung lựa chọn theo Brier risk khi phải đọc cả nhóm. Vì vậy chỉ thêm giao diện gộp bệnh nhân khó tạo khác biệt. Một điểm còn mở là bảo đảm AUROC tất định khi mỗi bệnh nhân có nhiều ảnh, chi phí và mức sai khác nhau.')
para('Tra bổ sung 13 truy vấn chung và 12 truy vấn theo tiêu đề trên OpenAlex, thu 195 và 20 dòng trước loại trùng. Xét thêm hồ sơ Crossref và DataCite. Đây là sàng lọc có mục tiêu, không phải tổng quan hệ thống hay xác nhận quyền ưu tiên.')
end()
page(3,'Ba hướng đầu tư tiếp theo','Ưu tiên theo khả năng tạo khác biệt có thể kiểm chứng.')
head('1   Chứng minh biên tính toán cho số đối chứng cố định')
para('Bản sửa đưa ra một thuật toán kiểm tra tuyến tính sau sắp xếp, không phụ thuộc độ lớn của trần lỗi. Lập luận theo chẵn lẻ cho phép kiểm tra một số hữu hạn vị trí lân cận và suy ra thuật toán đa thức khi số đối chứng cố định, với biên hữu tỉ bất kỳ. Đây là cải thiện so với ghi chú E073 vốn dựa trên một họ biên hẹp.')
para('Cổng tiếp theo là nhờ chuyên gia tối ưu kiểm riêng bước làm tròn, các trường hợp biên và bảng trạng thái. Đối chiếu trực tiếp với thuật toán của Minamikawa–Shioura. Nếu chỉ là hệ quả quen thuộc, thu hẹp đóng góp vào phần chọn tập dùng chung và chi phí tính toán.')
head('2   Chứng cứ loại trừ kiểm tra được, thay vì thêm giao diện')
para('Mỗi kết luận bất khả thi nên đi kèm cây chứng cứ, quy tắc làm tròn, thứ tự ca và phiên bản dữ liệu. Tệp E075 đã lưu trọng số của 309 lá. Mục tiêu tiếp theo là xây trình kiểm riêng đọc cây có sẵn, phát hiện lá bị sửa, đo kích thước chứng cứ và thời gian kiểm tra so với chạy lại bộ giải.')
para('Chưa có so sánh tốc độ ngang điều kiện với bộ giải hiện đại. Không dùng độ phức tạp đa thức làm bằng chứng phần mềm chạy nhanh. Bảng trạng thái cho nhiều đối chứng vẫn chưa được triển khai đầy đủ.')
head('3   Kiểm tra quyết định trên một nhóm dữ liệu chưa dùng')
para('Khóa trước ứng viên, hai đối chứng, ngưỡng và cách tính chi phí. Đánh giá riêng các trường hợp có thể thắng ngay từ đầu nhưng chưa biết ngân sách có đủ hay không. Phải giữ kết quả trên toàn bộ mẫu song song để không che giấu thất bại.')
para('Đo số quyết định được giải quyết ở cùng mức rủi ro và chi phí thực. Không dùng lại 18 tác vụ cũ để xác nhận. Nếu tiếp tục chỉ thu thêm một cấu hình nhờ làm tròn xuống 0 lỗi, nên bỏ tuyên bố hệ thống giúp cải thiện quyết định.')
head('Rào cản mới cần đọc toàn văn','https://doi.org/10.1016/j.orl.2026.107586')
para('Chen–Poss, Decision-dependent information discovery for robust cardinality-constrained combinatorial optimization problems. Mới kiểm metadata với số in dự kiến năm 2027. Chưa kết luận mức chồng chéo.')
end()
pdf.save()
