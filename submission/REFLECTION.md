# Phản tư và khai báo sử dụng AI

## 1. Phạm vi hỗ trợ

Em dùng ChatGPT/Codex để đọc yêu cầu, giải thích các chỉ số và thảo luận dự đoán trước thí nghiệm. Em đã chạy các lệnh khởi tạo báo cáo, sinh dữ liệu và kiểm tra môi trường. Sau khi trao đổi, em yêu cầu Codex điền dự đoán, triển khai các hàm ở CP1–CP5, sửa B1–B4, làm thử thách mở và phần mở rộng, chạy kiểm thử và soạn báo cáo từ kết quả. Phần hỗ trợ này bao gồm trực tiếp viết mã và nội dung báo cáo.

## 2. Kiểm chứng độc lập

Codex đã kiểm tra chéo bằng cách tính lại dự đoán từ trọng số và hệ số chặn trong `candidate_v2.json` trên các khung thuộc `honest_val_mask`. Với ngưỡng 0,75, điều kiện dự đoán dương tương đương điểm tuyến tính ≥ ln(3). Đếm trực tiếp theo nhãn cho kết quả sau.

| Nhóm | TP | FP | FN | TN |
|---|---:|---:|---:|---:|
| Đêm mưa | 47 | 0 | 13 | 60 |
| Ban ngày quang | 154 | 9 | 26 | 171 |

Recall đêm mưa = 47/60 = 78,33%. FPR ban ngày = 9/180 = 5%. F1 ban ngày = 308/(308 + 9 + 26) = 89,80%. Các phép tính này khớp với số liệu sau hiệu chuẩn. Đây là kiểm tra chéo do Codex thực hiện. Em chưa tự chạy lại phép đếm này.

Điểm cần lưu ý khi đọc kết quả là Recall đêm mưa 96,67% trong bảng chọn α được đo tại ngưỡng 0,50. Dùng số đó để mô tả ứng viên ở ngưỡng 0,75 sẽ đánh giá thấp số ca bỏ sót.
