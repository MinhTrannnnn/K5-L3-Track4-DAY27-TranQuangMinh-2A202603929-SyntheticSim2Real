# Báo cáo Lab Day 27 · Dữ liệu tổng hợp và Sim-to-Real cho ca hiếm

- **MSHV:** 2A202603929
- **Họ và tên:** Trần Quang Minh
- **Lớp (L3/L4):** L3

## 1. Dự đoán

Điền 5 dự đoán **trước khi** chạy `python run.py all` (kiểm tra bằng `python run.py check CP0`):

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Khi chia tập ngẫu nhiên theo từng khung hình thay vì theo cảnh video (`scene_id`), Recall nhóm đêm mưa trên tập kiểm định sẽ thay đổi theo chiều nào và vì sao? | Em dự đoán Recall đêm mưa sẽ cao hơn khi chia theo khung hình. Các khung liền nhau trong cùng một cảnh rất giống nhau. Nếu chúng xuất hiện ở cả hai tập, điểm kiểm định sẽ đánh giá quá cao khả năng phát hiện ở cảnh mới. |
| 2 | Nếu trộn thẳng lô dữ liệu AI sinh (`gen_pool`) chưa qua kiểm chứng nhãn vào tập huấn luyện, chuyện gì xảy ra với Recall đêm mưa và ban ngày? | Recall đêm mưa có thể tăng nhẹ vì mô hình được học thêm nhiều cảnh đêm mưa. Tuy nhiên, nhãn sai có thể hạn chế mức tăng này và khiến mô hình bỏ sót cả những đối tượng ban ngày, làm Recall ban ngày giảm. |
| 3 | Lặp lại (oversample) 24 khung đêm mưa thật lên 15 lần có mang lại lượng thông tin tương đương 360 mẫu mới độc lập không? | Không. Dù có 360 lượt học, mô hình vẫn chỉ thấy 24 khung hình khác nhau. Việc lặp lại làm tăng trọng số của các khung này mà không bổ sung góc nhìn hay điều kiện mưa mới. |
| 4 | Trong hai cách sửa dữ liệu 3D Simulator: thêm nhiễu thật rộng (rớt tín hiệu 78 %, nhiễu biên độ ±340 %) hay thêm nhiễu khớp thống kê của log đêm mưa thật chưa gán nhãn, cách nào cho kết quả tốt hơn trên dữ liệu thật? | Em dự đoán Targeted DR sẽ cho Recall đêm mưa cao hơn trên dữ liệu thật vì mức nhiễu và tỷ lệ mất tín hiệu sát với log thực tế. Với Wide DR, việc làm mất 78% tín hiệu có thể xóa cả những đặc trưng cần để nhận diện đối tượng. |
| 5 | Khi tăng tỷ lệ dữ liệu tổng hợp sạch `α` lên rất cao (85 %), chỉ số nào sẽ cảnh báo hiện tượng quên nhóm cũ (catastrophic forgetting) trên tập kiểm định thật? | Em sẽ so sánh day_clear_f1 và day_clear_recall ở α = 85% với mức α = 0 trên tập kiểm định thật. Nếu mô hình báo nhầm nhiều hơn, Precision và F1 ban ngày có thể giảm dù Recall vẫn cao. |

## 2. Kiểm toán ban đầu và rò rỉ cảnh (CP1)

| Cách chia | Cảnh chung | Recall ban ngày quang | Recall đêm mưa | Recall toàn tập | Macro Recall |
|---|---:|---:|---:|---:|---:|
| Theo cảnh | 0 | 96,67% | 43,33% | 86,93% | 85,00% |
| Theo khung | 216 | 95,83% | 86,36% | 94,44% | 92,38% |

Khi chia theo khung, cả 432 khung kiểm định đều thuộc cảnh đã xuất hiện lúc huấn luyện. Các khung liền nhau có chung nền, góc máy và đối tượng nên mô hình dễ nhận ra cảnh quen. Recall đêm mưa tăng **43,03 điểm phần trăm** khi đổi cách chia. Hai tập kiểm định cũng khác kích thước và thành phần, nên mức chênh này mô tả hai phép đo trong lab.

Ở bản chia theo cảnh, 360/612 khung là ban ngày quang, chỉ 120 khung là đêm mưa. Recall toàn tập gộp các ca dương tính nên nhóm đông và dễ nhận diện có thể che khuất nhóm khó. Ngay cả Macro Recall 85% cũng che mất việc mô hình bỏ sót hơn nửa số ca dương tính đêm mưa.

![Recall theo điều kiện và cách chia tập](../results/fig_cp1_slices.png)

## 3. Lọc dữ liệu sinh và cỡ mẫu hiệu dụng (CP2–CP3)

| Bước | Số mẫu qua bước | Diễn giải |
|---|---:|---|
| Dữ liệu AI sinh ban đầu | 640 | Mỗi mẫu chỉ tính vào nguyên nhân loại đầu tiên |
| Kiểm chứng nhãn | 410 | Loại 76 mẫu thiếu vật, 76 lệch hộp và 78 thừa vật |
| Loại rò rỉ | 391 | 19 mẫu quá giống tập kiểm định thật |
| Loại gần trùng | 313 | 78 mẫu quá giống mẫu đã giữ |
| Thử chọn theo độ bất định | 140 | Thí nghiệm riêng ở CP3. CP5 dùng đủ 313 mẫu sạch |

Bộ lọc giữ 64,06% kho ban đầu. Trong 60 mẫu kiểm tay, cả 33 mẫu được giữ đều sạch, bộ lọc loại được 100% mẫu bẩn. Kết quả này chỉ đo trên tập kiểm tay nên vẫn cần kiểm tra thêm khi đổi nguồn sinh.

Câu dự đoán dùng 24 khung làm ví dụ. Tập huấn luyện theo MSHV thực tế có **12 khung đêm mưa và 672 khung khác**. Khi nhân trọng số nhóm hiếm lên 15, tổng số lượt là 672 + 12 × 15 = 852. ESS theo Kish bằng 852² / (672 + 12 × 15²) = **215,27**, so với 852 khi mọi mẫu độc lập có trọng số bằng nhau. Việc dồn trọng số vào 12 khung làm chúng chi phối quá trình học mà không bổ sung bối cảnh mới. Recall đêm mưa khi lặp mẫu chỉ đạt 55%.

![Các bước lọc dữ liệu](../results/fig_cp3_funnel.png)

## 4. Thu hẹp khoảng cách Sim-to-Real (CP4)

Trong 420 khung mô phỏng, 9 khung chứa NaN hoặc Inf và 4 khung có giá trị ngoại lai. Còn 407 khung dùng được. Log thật cho thấy tỷ lệ mất tín hiệu `dropout_p` là **25,47%** và `mean_l2_gap` là **9,4333**. Khi ước lượng trung bình và độ lệch chuẩn từng kênh, cần loại tín hiệu đã mất để tránh tính tác động của dropout hai lần.

| Cấu hình | Recall đêm mưa | Recall ban ngày quang | F1 ban ngày quang |
|---|---:|---:|---:|
| real_only | 43,33% | 96,67% | 95,34% |
| raw_sim | 41,67% | 53,33% | 58,18% |
| wide_dr | 63,33% | 94,44% | 93,92% |
| targeted_dr | 95,00% | 93,33% | 92,31% |

Dữ liệu mô phỏng thô có nhãn chính xác nhưng lệch thang đo và thiếu hiện tượng mất tín hiệu dưới mưa. Trộn trực tiếp làm Recall của cả hai nhóm giảm. Wide DR làm mất 78% tín hiệu, cao hơn khoảng ba lần mức đo được, và biến đổi biên độ quá mạnh nên có thể xóa đặc trưng phân lớp. Targeted DR căn chỉnh từng kênh theo log thật và tăng Recall đêm mưa **51,67 điểm phần trăm** so với chỉ dùng dữ liệu thật.

![So sánh bốn cấu hình](../results/fig_cp4_sim_dr.png)

## 5. Chọn tỷ lệ trộn và hiệu chuẩn (CP5)

Tổng trọng số huấn luyện được giữ ở 684. Tại ngưỡng 0,50, mức giảm tối đa 4 điểm phần trăm đặt sàn F1 ban ngày ở 91,34% và Recall ở 92,67%. Các tỷ lệ 45%, 65% và 85% đều vi phạm cả hai sàn. Trong nhóm hợp lệ, **α* = 30%** cho Recall đêm mưa cao nhất.

| Phương án | Ngưỡng | Recall đêm mưa | Recall ban ngày | F1 ban ngày |
|---|---:|---:|---:|---:|
| v1, chỉ dữ liệu thật | 0,50 | 43,33% | 96,67% | 95,34% |
| Trộn 30% Gen chưa lọc và Sim chưa hiệu chỉnh | 0,50 | 35,00% | 71,67% | 72,07% |
| 30% Gen sạch và Sim đã hiệu chỉnh | 0,50 | 96,67% | 93,33% | 92,31% |
| det-v2 trong candidate_v2.json | 0,75 | 78,33% | 85,56% | 89,80% |

**Quyết định bàn giao.** Chuyển ứng viên sang kiểm định tiếp, chưa đề xuất phát hành. Ngưỡng 0,75 tối đa hóa F1 đêm mưa (87,85%) dưới ràng buộc FPR ban ngày 5%. ECE là 0,031528. Precision ban ngày đạt 94,48%, nhưng sau hiệu chuẩn, Recall giảm 11,11 và F1 giảm 5,55 điểm phần trăm so với v1. Cả hai vượt giới hạn khi chọn α. Bước hiệu chuẩn chỉ ràng buộc FPR nên cần kiểm tra lại các điều kiện bảo vệ sau khi đổi ngưỡng.

Tập kiểm tra trộn 240 mẫu tổng hợp từ chính kho dùng để học với 60 mẫu thật. Khi α tăng từ 30% lên 85%, Recall trên tập này tăng từ 88,36% lên 96,58% trong khi F1 ban ngày thật giảm từ 92,31% xuống 81,72%. Chọn theo đường chấm sẽ ưu tiên tỷ lệ quá cao vì tập này vừa trùng dữ liệu học vừa thiếu đại diện cho môi trường vận hành.

![Đường cong theo tỷ lệ trộn](../results/fig_cp5_mixing.png)

| Lỗi | Hậu quả và cách sửa |
|---|---|
| B1 · optimism_gap | Đảo dấu mức thổi phồng. Lấy Recall chia theo khung trừ Recall chia theo cảnh. |
| B2 · box_area | Hai cạnh âm nhân nhau tạo diện tích dương giả. Chặn từng cạnh ở 0 trước khi nhân. |
| B3 · channel_mean_std | Gộp mọi kênh làm mất khác biệt thang đo. Tính theo từng cột và chặn độ lệch chuẩn từ dưới ở 10⁻⁶. |
| B4 · expected_calibration_error | Trung bình đều khiến nhóm thưa có ảnh hưởng quá lớn. Nhân sai số mỗi nhóm với tỷ lệ mẫu trong nhóm rồi cộng lại. |

### Thử thách mở

Hàm `build_v2_recipe` thử riêng Gen sạch, Sim đã thích nghi và hỗn hợp hai nguồn. Mỗi lần huấn luyện giữ tổng trọng số cố định và cân bằng hai lớp tổng hợp khi đủ lớp. Hàm xét đồng thời α và ngưỡng trên tập kiểm định thật, giới hạn mức giảm F1 ban ngày ở 2 điểm phần trăm và Recall ở 4 điểm. Điểm lựa chọn bằng F1 đêm mưa cộng 0,25 lần F1 ban ngày rồi trừ ECE. Đây là thí nghiệm riêng của bộ chấm, tách khỏi ứng viên do `run.py all` xuất.

## 6. Đối chiếu dự đoán và đề xuất cho Day 28

1. **Đúng chiều.** Chia theo khung nâng Recall đêm mưa từ 43,33% lên 86,36% do hai tập có chung cảnh.
2. **Đúng một phần.** Recall ban ngày giảm xuống 71,67%. Recall đêm mưa cũng giảm xuống 35% dù dự đoán tăng nhẹ. Đối chứng trộn cả Sim thô nên chưa thể tách riêng tác động của nhãn Gen sai.
3. **Đúng.** Mẫu lặp không tạo thêm cảnh. ESS của cả tập chỉ đạt 215,27 trên 852 lượt danh nghĩa.
4. **Đúng.** Targeted DR vượt Wide DR 31,67 điểm phần trăm Recall đêm mưa khi mức mất tín hiệu sát log thật hơn.
5. **Đúng về chỉ số cảnh báo.** Ở α = 85%, F1 ban ngày còn 81,72% và Recall còn 84,44%. Cả hai cùng giảm trong lần chạy này.

Ở Day 28, dùng các cảnh mới tách theo scene_id để phát lại cùng nhật ký với v1 và v2. Đếm riêng ca bỏ sót người đi bộ, xe đạp dưới mưa và báo động giả ban ngày. Chọn đồng thời tỷ lệ trộn và ngưỡng trên tập kiểm định, rồi đánh giá một lần trên tập giữ riêng. Chỉ xem xét phát hành sau khi kiểm tra lại FPR, F1, Recall và hành vi phanh trong mô phỏng vòng kín.
