# Thí nghiệm mở rộng · 2A202603929

## ST1 · Chọn ngưỡng kiểm chứng nhãn

Chạy `python -m stretch.tune_trust` từ thư mục gốc. Thử 169 cặp ngưỡng IoU và điểm tin cậy từ 0,30 đến 0,90 với bước 0,05. Trong các cặp có Precision từ 98% trên 60 mẫu kiểm tay, ưu tiên số mẫu giữ trên tập kiểm tay, sau đó số mẫu giữ trên toàn kho. Nếu vẫn bằng nhau, chọn IoU rồi điểm tin cậy cao hơn.

| IoU | Điểm | Mẫu kiểm tay giữ lại | Precision | Giữ trên toàn kho | Sau khử trùng | α* | Recall đêm mưa |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0,60 | 0,55 | 33 | 100% | 410 | 313 | 30% | 96,67% |
| 0,65 | 0,70 | 33 | 100% | 410 | 313 | 30% | 96,67% |

Hai cặp ngưỡng giữ đúng cùng các mẫu. Recall thay đổi 0 điểm phần trăm. Tập kiểm tay được dùng để chọn ngưỡng nên cần một đợt kiểm tay mới để đánh giá khả năng tổng quát hóa.

## ST2 · Chọn 50% mẫu khó

Chạy `python -m stretch.hard_mining`. Kho sạch gồm 313 mẫu Gen và 407 mẫu Sim đã hiệu chỉnh. Mỗi phương án lấy 360 mẫu, giữ tổng trọng số huấn luyện ở 684 và đo tại ngưỡng 0,50. Mẫu ngẫu nhiên lấy không hoàn lại với seed 12. Khoảng cách trung bình từ xác suất v1 đến 0,50 giảm từ 0,275 ở nhóm ngẫu nhiên xuống 0,144 ở nhóm khó.

| α | Recall đêm mưa ngẫu nhiên | Recall đêm mưa mẫu khó | F1 ban ngày ngẫu nhiên | F1 ban ngày mẫu khó |
|---:|---:|---:|---:|---:|
| 0% | 43,33% | 43,33% | 95,34% | 95,34% |
| 10% | 75,00% | 68,33% | 94,21% | 94,51% |
| 20% | 88,33% | 81,67% | 93,11% | 93,96% |
| 30% | 96,67% | 90,00% | 92,31% | 93,70% |
| 45% | 98,33% | 98,33% | 89,32% | 91,97% |
| 65% | 100% | 100% | 86,65% | 89,26% |
| 85% | 100% | 100% | 82,98% | 85,48% |

Cả hai cách đều chọn α = 30%. Tại đây, chọn mẫu khó giữ F1 ban ngày cao hơn 1,39 điểm phần trăm nhưng giảm Recall đêm mưa 6,67 điểm. Ở α = 45%, nhóm mẫu khó còn đạt sàn F1 nhưng Recall ban ngày 92,22% đã thấp hơn sàn 92,67%. Với mục tiêu CP5, chọn ngẫu nhiên tốt hơn trong lần chạy này. Cần thử nhiều seed trước khi kết luận về ưu thế trung bình.
