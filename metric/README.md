# E090–E097 | Quyết định nghiên cứu
**Chọn E để thẩm định tiếp. Tạm dừng A. HOLD nộp bài.** [Ghi chú và chứng minh](note.pdf).

## E
So sánh hai dự đoán nhị phân cố định trên cùng nhãn, với nhãn chưa đọc tùy ý và tối đa r sai sót ở phần đã đọc. Sau khi đếm 12 ô, số phép toán cần cho kiểm định chênh lệch F beta không phụ thuộc n hoặc r. Số bit của số nguyên vẫn tăng. Đầu ra là cực tiểu biểu thức nhân chéo.

Không nhận tính mới cho cận giao tập, sắp thứ tự, tối ưu F hay phân hoạch chẵn lẻ riêng lẻ. Cần tìm thêm đối chiếu về so sánh ghép cặp, nhận dạng từng phần và tối ưu nguyên tham số. Nếu đã có thuật toán cùng giả thiết và cùng giới hạn phép toán, dừng tuyên bố mới này trước khi xây web. E094–096 có truy vấn lỗi và nhiều kết quả không liên quan. AP-Perf và Waegeman phân tích học hoặc dự đoán. Chưa chứng minh ưu tiên. Chen–Poss có bản HAL nhưng máy chủ trả 403. Hai đối chứng là phép nới lỏng nội bộ. Phép quét chính xác cho kết quả bằng nhau.

## A
E090 tối ưu chi phí đánh giá hàm Boolean. A hòa khi r=1. E091–093 đổi mục tiêu sang xác suất chứng nhận khi mức lỗi tăng một lần. Không thay cổng chi phí bằng chỉ số này.

Với cap cố định, tập nhãn hợp lệ chỉ thu hẹp sau mỗi lần đọc. Do đó với mục tiêu tối đa xác suất thành công trước hạn, có thể dời lần kiểm tra đến cuối mỗi đoạn cap không đổi. Với một lần tăng, thử chứng nhận ở cuối đoạn đầu, rồi kiểm hết nếu chưa đạt. Ở đoạn đầu, một trạng thái đạt khi mọi cách điền đáp án còn thiếu đều đạt kiểm tra toàn phần với cap đầu. Mỗi nhãn thật hợp lệ mở rộng thành đáp án tương lai bằng cách giữ nguyên các bit chưa đọc. E092–093 tối ưu nhánh trên bảy bit cuối, so với mọi tập bốn bit chọn trước. Bảo đảm có điều kiện trên cap tại lúc dừng. So sánh hai thí nghiệm khác cả cỡ mẫu và tỷ lệ, không suy ra nhân quả.

## Reproduction
Use Python 3.12 with NumPy, SciPy and scikit-learn as in E086. Only metric/verify.py is needed for the core verifier and it uses the standard library.

    import runpy
    m = runpy.run_path('metric/verify.py')
    C = m['compress']([1,1,0],[0,1,1],[1,1,-1])
    paths = set(m['candidates'](C,0))
    certified = m['slack'](paths,u=1,v=1,a=1,b=100)>0

Set PYTHONPATH=stress, OMP_NUM_THREADS=1 and OPENBLAS_NUM_THREADS=1 from repository root. Create empty results/E094 through E097 in a separate copy and run python metric/verify.py, python metric/study.py, python metric/strong.py, python metric/correction.py in order. Keep E086 source hashes. For A run sequential/pilot.py, cliff.py, panel.py and positive.py in order with results/E090 through E093 ready. Web searches are separate and time dependent.
