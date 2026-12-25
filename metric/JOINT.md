# E098–E110 | Một tập thẩm định cho AUROC và cả khoảng Fβ

**Dừng A. Giữ E như đóng góp phương pháp. Chưa nộp ESWA.** Đã giải hết 519 ô nằm trong miền giả thiết. Trong 155 ô khả thi, ngân sách chung đã đạt tối thiểu. Không còn dư địa giảm chi phí trên các ô này nếu giữ nguyên quyết định, điểm, ngưỡng, đáp án dự kiến và mức lỗi. Mức giảm 2,29% so với hợp tốt nhất không đạt 5%. Chưa có bằng chứng ưu tiên độc lập.

## Dùng web
Mở Joint.html trong Chromium. Có thể chạy máy chủ cục bộ trong thư mục metric với python -m http.server 8342 --bind 127.0.0.1 rồi truy cập http://127.0.0.1:8342/Joint.html. Không cần đưa tệp lên dịch vụ ngoài. Chạy ví dụ hoặc chọn một tệp JSON gồm ba mảng B, A, y. B là điểm ứng viên, A là điểm mô hình so sánh, y là nhãn lịch sử 0/1. Mỗi tệp dùng một đối thủ. Điểm càng cao càng nghiêng về dương. Ngưỡng phân loại 0,5. Cả hai phải có dự đoán dương. Giới hạn 2–3000 ca, 0–5 lỗi, 30000 nút.

- Optimal xác nhận số lượt tối thiểu và trả về một tập chỉ số tính từ 1.
- Bounded chỉ xác nhận tập khả thi và khoảng chứa nghiệm tối ưu.
- Impossible có nghĩa là kiểm hết cũng không đủ với cùng cap cố định.
- Export decision lưu chỉ số và giá trị kiểm tra nhân tỷ lệ. Không phải chứng minh tối ưu độc lập. Nhãn thực tế khác nhãn dự kiến cần tính lại.

## Reproduce
From repository or archive root with Python 3.12, NumPy, SciPy, scikit-learn 1.8, g++, Chromium and Playwright. Data downloads use UCI. Keep results/E086/sources.json. Use a clean copy with fresh output directories for reruns. The archived results are evidence. E106 checks against E104/E105, E107 and E109 require E106. Use a new output ID instead of overwriting a prior run. E106 output used for later checks must be placed under results/E106 in the reproduction copy. The trial code uses the helper definitions in gate/evaluate.py and transfer/fresh.py. The command-line solver expects validated inputs from the Python harness.

    export PYTHONPATH=stress OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
    g++ -O3 -std=c++17 metric/boxes.cpp -o /tmp/jointboxes
    mkdir -p results/replicate results/ties
    python metric/replicate.py replicate
    python metric/ties.py ties
    python metric/build.py
    python metric/webtest.py webcheck
    python metric/replay_all.py replaycheck
    cd metric
    pdflatex note.tex

The native codes 0, 1, 2 and 3 select joint, AUROC only, interval F only and best union. The 400000-node limit for the first three and 150000-node limit for the fourth were sufficient in this panel. The C++ integer widths are intended for this study. Do not extend input sizes or change the margin without reviewing the bounds. Tie choices may change across platforms. The web app solves the joint problem only.

## Overlap
See note.pdf pages 3 and 6 and transfer/overlap.md. Searches E098 and E104 suffered HTTP 429 responses. E110 returned 12 title rows and four empty searches. Treat the minimum-union comparison and simultaneous interval requirement as candidate distinctions. Neither a literature priority claim nor an externally validated clinical advantage follows.
