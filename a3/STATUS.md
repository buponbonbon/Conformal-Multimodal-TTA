# A3 · Quyết định sau E033

**Giữ bài toán chứng nhận làm ứng viên phương pháp. Chưa chốt bài JBHI.** [Giao thức](PROTOCOL.md) · [Lập luận](DERIVATION.md) · [Web đóng gói](../audit_web/AUROC.html) · [Nghiên cứu người dùng](study/README.md).

| Bằng chứng | Kết quả và giới hạn |
|---|---|
| [E028](../results/E028/summary.json) | 810 ảnh PA của 532 bệnh nhân. 43 thay đổi âm sang dương và 57 theo chiều ngược lại khi thay chuẩn NIH bằng hội chẩn. B−A tăng từ 0,08177 lên 0,09440. Không đổi quyết định ở 0,01 hoặc 0. Hai công trình cùng ảnh nên chỉ một quần thể. |
| [E029](../results/E029/cost.csv) | Không giả định k. 621 ảnh so với 635 của đối chứng mạnh nhất, giảm 2,20%. 328.050 trạng thái nhỏ khớp vét cạn. Chưa có lợi ích 20% về số ảnh. |
| [E030](../results/E030/bound.json) và [E031](../results/E031/lower.json) | Cùng luật dừng, MILP hậu nghiệm báo tối ưu 550, giảm tối đa 85/635 = 13,39%. Phép tính số nguyên theo nhóm cho cận dưới 546. Mục tiêu 508 bất khả thi ở đây. Không suy ra giới hạn thời gian hoặc các nghiên cứu khác. |
| [E032](../results/E032/unrestricted.json) | Web tính khoảng không cần k. Kiểm 100 trạng thái và hai chiều rộng, HTML được nạp trong bộ nhớ. Khi thiếu xác minh hai lớp, chỉ hiển thị khoảng có điều kiện. Chọn ca E029 là mã Python, web chỉ gợi ý khi có k. |
| [E033](../results/E033/checks.json) | 4 kiểm thử phần mềm với dữ liệu giả. Chưa có người dùng thật. |

## Đối chiếu và giới hạn xác minh

- [Kossen và cộng sự, Active Testing](https://proceedings.mlr.press/v139/kossen21a.html), toàn văn mục 2–3, xét lấy mẫu và ước lượng rủi ro. E029 yêu cầu mọi cách điền nhãn còn lại đều vượt ngưỡng trên mẫu cố định. Không nhận tính mới cho ý tưởng chọn mẫu chủ động.
- [Mã phân tích ROC với chuẩn không hoàn hảo](https://github.com/syf6250/Nonpara-ROC-label-noise/blob/4b9af971a4483bc366d89ad1b57f2074bc7fd50e/FUN-np.R) triển khai hiệu chỉnh AUC với pi0 và pi1 theo Sun và cộng sự, Biometrics 2024, ujae063. Mới kiểm mã, chưa so toàn văn. E029 không dùng các tỷ lệ này.
- [Majkowska](https://github.com/iachas/nih-chest-xray-labels/tree/e5597f2abc6c8dcb0fb6e4884720cd5965e2ddd4/four_findings_expert_labels) và [Nabulsi](https://github.com/iachas/nih-chest-xray-labels/tree/e5597f2abc6c8dcb0fb6e4884720cd5965e2ddd4/all_findings_expert_labels) được đối chiếu bằng tài liệu dữ liệu. Điểm tổng hợp phiếu được tạo lại, không phải hai phương thức chụp thực tế. Không dùng ảnh chung làm hai lần xác nhận.
- Đã tìm thêm tác phẩm và dữ liệu trên GitHub, gồm CheXpert, VinDr và PI-CAI. Chưa xác minh nguồn thứ hai có đủ nhãn ban đầu, thẩm định, điểm nhiều người cùng ca và ngưỡng tiền định. OpenAlex, arXiv, Crossref và Europe PMC bị chặn ở phiên này. Chưa đủ cơ sở tuyên bố ưu tiên học thuật.
- Phản biện độc lập cần kiểm phép đổi thứ tự min/max, xử lý lớp rỗng, khả năng suy ra trực tiếp từ partial identification và minimum sufficient reasons, tính hợp lệ của thiết kế tổng hợp phiếu và so sánh theo bệnh nhân. Không dùng tự kiểm mã thay phản biện.
- Để xét lại A3 cần hai nguồn xác nhận có chuyên gia đặt ngưỡng trước, kiểm tra độc lập, toàn văn và dữ liệu người dùng. NIH đã mở kết quả và dùng phát triển, không tính thành holdout tiền định. Các tiêu chí A1 và A2b/c từng không đạt vẫn giữ nguyên.

## Tái lập

Dùng Python với numpy và scipy, Node và Playwright Chromium cho web. Lấy bản dữ liệu đúng commit ghi trong PROTOCOL.md ở ngoài repo, không đăng lại dòng dữ liệu. Tại bản sao sạch không có thư mục kết quả đích, chạy từng script replay.py, free.py, oracle.py, lower.py trong a3 bằng Python với đối số đầu là đường dẫn thư mục gốc dữ liệu. Chạy từ gốc repo. Các script tạo mới thư mục và không ghi đè. Đăng ký ID mới trong EXPERIMENTS.md trước mỗi lần chạy lại theo quy ước dự án.
