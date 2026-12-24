# A3 · E028 · Tái hiện thay đổi chuẩn tham chiếu

Khóa trước tính điểm, sau khi xem README và cấu trúc cột. Dùng toàn bộ ảnh PA chung của hai nghiên cứu ChestX-ray14 có đủ 5 điểm đọc và chuẩn trước/sau. Chỉ xét pneumothorax vì có cùng trường riêng ở cả ba bảng. Đơn vị ảnh, báo số bệnh nhân. Không coi hai nghiên cứu này là hai nguồn kiểm định độc lập. Y0 là từ khóa Pneumothorax trong Finding Labels NIH, Y1 là nhãn hội chẩn của Majkowska. Đây là thay chuẩn hồi cứu, không khẳng định mọi khác biệt là sai nhãn. Chấm điểm bằng năm người đọc của nghiên cứu Nabulsi, không dùng nhãn đa số của nghiên cứu này làm chuẩn.

A là trung bình AUROC của từng bác sĩ. B là trung bình AUROC của năm điểm tổng số phiếu dương từ bốn người còn lại khi lần lượt để riêng từng bác sĩ. Đo B−A, toàn bộ và năm lần bỏ một cặp điểm cố định. Đây là mô phỏng tổng hợp phiếu trên điểm có thật, các điểm B có phụ thuộc và bỏ cặp không loại bác sĩ khỏi các phiếu khác. Không giả định hai nghiên cứu dùng bác sĩ khác nhau.

Tiêu chí kỹ thuật gồm đủ 810 ảnh, nhãn nhị phân, AUROC tính từ hạng khớp đếm trực tiếp trong 1e−10, cả 6 chênh lệch sau hội chẩn nằm trong khoảng cho phép khi biết chính xác số thay đổi theo từng chiều. Với số lượng cố định, so công thức sắp hạng với tối ưu tuyến tính theo từng lớp. Kiểm tra điều kiện k của web với tổng số thay đổi quan sát. Tín hiệu ứng dụng thăm dò nếu quyết định mọi nhóm vượt 0,01 thay đổi từ Y0 sang Y1. Báo cả ngưỡng 0. Không dùng Y1 đặt trần triển khai, không đổi cổng A1–A3.

Nguồn [ChestX-ray14 Expert Labels](https://github.com/iachas/nih-chest-xray-labels/tree/e5597f2abc6c8dcb0fb6e4884720cd5965e2ddd4), chỉ nghiên cứu và giáo dục. Xem trích dẫn đầy đủ dưới đây.

When using these labels, include the following citation:

> Anna Majkowska, Sid Mittal, David F. Steiner, Joshua J. Reicher, Scott Mayer
> McKinney, Gavin E. Duggan, Krish Eswaran, PoHsuan Cameron Chen, Yun Liu,
> Sreenivasa Raju Kalidindi, Alexander Ding, Greg S. Corrado,
> Daniel Tse, Shravya Shetty, Chest Radiograph Interpretation Using
> Deep Learning Models: Assessment Using Radiologist Adjudicated Reference
> Standards and Population-Adjusted Evaluation, Radiology, 2019.

When using these labels, include the following citation:

  > Zaid Nabulsi, Andrew Sellergren, Shahar Jamshy, Charles Lau, Eddie Santos,
  > Atilla P. Kiraly, Wenxing Ye, Jie Yang, Sahar Kazemzadeh, Jin Yu,
  > Raju Kalidindi, Mozziyar Etemadi, Florencia Garcia Vicente, David Melnick,
  > Greg S. Corrado, Lily Peng, Krish Eswaran, Daniel Tse, Neeral Beladia,
  > Yun Liu, Po-Hsuan Cameron Chen, Shravya Shetty, Deep Learning for
  > Distinguishing Normal versus Abnormal Chest Radiographs and Generalization
  > to Two Unseen Diseases Tuberculosis and COVID-19, Nature Scientific Reports,
  > 2021.
