# Kịch bản nói Phần 5 – Thiết kế điều khiển số (bản chi tiết, v7)

*Slide v7, Phần 5 gồm slide 24–38. Lời nói giống phần 5 của `Kich_ban_toan_bo_chi_tiet.md` (bản đầy đủ; notes trong pptx là bản 15 phút). ⭐ = slide quan trọng; *(có thể bỏ)* = bỏ khi thiếu thời gian.*

**Số liệu cần nhớ (v9: lọc LCL, PR + khử hài 3, 5, 7, Ts = 50 µs, Tv = 1 ms):**

| Chỉ tiêu | Liên tục | Số (Tustin) |
|---|---|---|
| Vòng dòng (LCL + khử hài) | fc 548 Hz, PM 48,0°, GM 11,9 dB | fc 547 Hz, PM 48,1°, GM 12,3 dB; max\|p\| = 0,996 |
| Vòng áp | fc 6,85 Hz, PM 64,9°, GM 43,5 dB | PM 63,7°, GM 35,2 dB (Tv = 1 ms) |
| PLL | PM 65,7° | PM 65,1° |
| TDD lưới 220 V, 100% tải | 3,38% | 3,33% |
| TDD lưới méo, 100% tải | 3,37% | 3,58% (không lượng tử: 3,49%) |
| Sụt / vọt khi nhảy tải | 17,1 / 17,6 V, 120 ms | 17,2 / 17,6 V, 119 ms |
| Nghịch lưu: vọt, về ±1% | 58,2 V, 217 ms | 58,4 V, 214 ms |
| Khởi động \|i_s\|max | – | 37,3 A → 11,4 A (nạp trước PR) |
| Hệ số số | | G_PI(z) = (0,228422 − 0,223899z⁻¹)/(1 − z⁻¹); PR b0 = 0,111497, a1 = −1,999439, a2 = 0,999686 |

---

### Slide 24 – Lựa chọn vi điều khiển: TMS320F28379D (TI C2000)
👉 Bảng, rồi phần Cơ sở lựa chọn.
🗣 "Phần 5 đưa thuật toán xuống vi điều khiển. Nhóm chọn TMS320F28379D của TI: 200 MHz, có FPU để tính số thực trực tiếp, ADC 12 bit đồng bộ với ePWM để lấy mẫu đúng đáy sóng mang. Một chu kỳ ngắt 50 µs tương đương 10 000 chu kỳ lệnh, đủ cho SOGI-PLL, PR dòng và ba khâu khử hài; vòng áp chạy riêng mỗi 1 ms nên gần như không tốn thời gian ngắt."

### Slide 25 – Cấu trúc điều khiển số ⭐
👉 Phần mạch lực phía trên.
🗣 "Theo góp ý của thầy, sơ đồ cấu trúc điều khiển ở slide 7 được ghép với cầu H và bộ lọc LCL; phần chạy trong DSP đóng khung xanh."
👉 Ba khối ADC.
🗣 "Ba đại lượng đo là dòng lưới i_s, đo phía lưới qua L_g, trước nhánh tụ lọc, đúng như mô hình mô phỏng; áp lưới e_n và áp một chiều u_dc. Mỗi kênh qua ADC 12 bit, cho mã từ 0 đến 4095 – cách quy đổi ở slide 27; ePWM phát lệnh bắt đầu chuyển đổi tại đáy bộ đếm, CTR = 0."
👉 Khối ePWM.
🗣 "ePWM1 và ePWM2 chạy 20 kHz, đếm lên–xuống với TBPRD = 2500; giá trị so sánh ghi vào thanh ghi đệm, có hiệu lực ở chu kỳ sau."
👉 Dòng chữ dưới khung và khung xanh lá.
🗣 "Có hai chu kỳ trích mẫu. Ngắt ADC mỗi T_s = 50 µs chạy SOGI-PLL, PR dòng với khử hài, khối chia và ghi CMPA. Vòng áp, khung xanh lá, chạy mỗi T_v = 1 ms, tức 20 chu kỳ T_s, theo CPU timer; I_m* được giữ nguyên giữa hai lần cập nhật. Vòng áp có tần số cắt 6,85 Hz nên tần số lấy mẫu 1 kHz vẫn lớn gấp khoảng 146 lần."

### Slide 26 – Giản đồ thời gian: lấy mẫu – tính toán – cập nhật PWM ⭐
👉 Mũi tên đỏ từ ô "tính m_k" tới CMPA; khoảng T_d ở dưới.
🗣 "Mỗi chu kỳ T_s: tại đáy bộ đếm, ADC lấy mẫu dòng i_s(k), nên đọc đúng dòng trung bình, không dính gợn đóng cắt. Ngắt tính m_k, ghi vào thanh ghi đệm, và chỉ có hiệu lực ở chu kỳ sau – như mũi tên đỏ. Vì vậy trễ tổng là 1 chu kỳ tính toán cộng nửa chu kỳ PWM, T_d = 1,5T_s = 75 µs, đúng trễ đã dùng khi thiết kế PR ở Phần 3. Vòng áp không nằm trong mỗi ngắt: cứ 20 chu kỳ T_s, tức T_v = 1 ms, mới cập nhật I_m* một lần."

### Slide 27 – Mạch đo, ADC và chuẩn hóa tín hiệu đo *(có thể bỏ)*
👉 Chuỗi khối trên cùng với số màu xanh.
🗣 "Ví dụ với dòng đỉnh định mức 12,86 A: qua mạch đo thành 2,464 V, ADC cho mã 3365, chuẩn hóa thành 0,643 pu. Giá trị cơ sở lấy lớn hơn giá trị lớn nhất khi làm việc: 20 A, 450 V và 500 V. Một bước lượng tử dòng là 9,8 mA, chỉ 0,08% dòng định mức."

### Slide 28 – Gián đoạn hóa bằng phương pháp Tustin (Digital PE tr. 6–7)
👉 Công thức hình thang.
🗣 "Nhóm dùng Tustin, tức xấp xỉ tích phân hình thang. Tustin ánh xạ nửa trái mặt phẳng s vào trong đường tròn đơn vị, nên bộ liên tục ổn định thì bản số cũng ổn định, và khâu cộng hưởng giữ nguyên độ tắt dần."
👉 Bảng fs/f.
🗣 "Điều kiện dùng là f_s/f > 10. Vòng dòng cắt ở 500 Hz cho tỉ số 40; khâu khử hài bậc 7 ở 350 Hz cho 57; vòng áp lấy mẫu 1 kHz, cắt ở 6,85 Hz, cho 146. Mọi tỉ số đều lớn hơn 10."
👉 Dòng cuối.
🗣 "Vì vậy PR, khử hài, SOGI và PLL dùng Tustin với T_s = 50 µs, còn PI áp dùng Tustin với T_v = 1 ms."

### Slide 29 – Bộ điều chỉnh PI điện áp số (Tustin) và chuẩn hóa
👉 Phương trình sai phân bên trái.
🗣 "PI áp ở dạng gia số sau khi thay Tustin, nhưng chu kỳ lấy mẫu là T_v = 1 ms chứ không phải T_s. Hàm truyền số G_PI(z) = (0,228422 − 0,223899 z⁻¹)/(1 − z⁻¹)."
👉 Phần Chọn T_v.
🗣 "Vòng áp cắt ở 6,85 Hz nên lấy mẫu 1 kHz vẫn gấp 146 lần; Bode số cho PM 63,7°, so với 64,9° ở bản liên tục."
👉 Chống bão hòa.
🗣 "I_m* giới hạn trong ±20 A, giá trị âm ứng với nghịch lưu, rồi lưu giá trị đã giới hạn để tích phân không tăng mãi."
👉 Bên phải.
🗣 "Chuẩn hóa theo 500 V và 20 A: heso_P = 5,654, heso_I = K_i·T_v·U_dc,b/I_b = 0,1131. Giữa hai lần cập nhật, I_m* được giữ nguyên trong 20 lần ngắt dòng."

### Slide 30 – Bộ điều chỉnh PR số (Tustin)
👉 Biquad bên trái.
🗣 "PR sau Tustin thành một khâu biquad, b0 = 0,1115, a1 = −1,9994, a2 = 0,9997, với K_r = 2K_ir·ω_PRc = 4461."
👉 Méo tần số bên phải.
🗣 "Đỉnh cộng hưởng chỉ dời từ 50 Hz về 49,999 Hz, rất nhỏ so với dải ±0,5 Hz, và khuếch đại tại 50 Hz là 714, bằng bản liên tục, nên không cần hiệu chỉnh trước."
👉 Phần khử hài phía dưới.
🗣 "Ba khâu khử hài bậc 3, 5, 7 có cùng dạng biquad, hệ số K_ir/k, cộng song song vào đầu ra PR. Tần số càng cao thì méo Tustin càng lớn, nhưng bậc 7 cũng chỉ dời từ 350 về 349,65 Hz, vẫn nằm trong dải ±0,5 Hz, nên cũng không cần hiệu chỉnh."

### Slide 31 – SOGI-PLL số (Tustin) *(có thể bỏ)*
👉 D(z), Q(z) bên trái; các phương trình PLL bên phải.
🗣 "SOGI thành hai biquad D và Q. Tại 50 Hz, D lệch −0,002° và Q lệch −90,002°, nên hai tín hiệu trực giao đúng. Pha của SOGI chính là pha của dòng đặt. PLL tính theo đơn vị tương đối: sai lệch pha qua PI ra tần số f, tích phân Tustin ra góc θ; sin, cos lấy bằng bộ TMU."

### Slide 32 – Hệ số bộ điều chỉnh sau chuẩn hóa và khâu PWM (Digital PE tr. 43–46) *(có thể bỏ)*
*(Có thể bỏ nếu thiếu thời gian)*
🗣 "Bảng hệ số đã chuẩn hóa, sẵn sàng nạp vào chương trình. PI áp: 5,654 và 0,1131 với T_v = 1 ms. PR: tử số đã nhân I_b/U_b, mẫu số giữ nguyên. Ba khâu khử hài chỉ khác b0. ePWM đếm lên–xuống, TBPRD = 2500; ví dụ m = 0,778 thì CMPA = 2222, CMPB = 278. Độ phân giải 1/2500, tức khoảng 0,32 V phía xoay chiều."

### Slide 33 – Kiểm tra ổn định của bản số ⭐
👉 Bode bên trái.
🗣 "Đây là Bode vòng dòng của bản số: bộ PR và khử hài đã rời rạc Tustin, nhân trễ tính toán z⁻¹ và đối tượng LCL đầy đủ rời rạc bằng ZOH."
👉 Bảng.
🗣 "Vòng dòng liên tục với LCL và khử hài: 548 Hz, PM 48,0°, GM 11,9 dB. Bản số: 547 Hz, PM 48,1°, GM 12,3 dB — gần như trùng. Cực vòng kín lớn nhất có môđun 0,996, nhỏ hơn 1, nên hệ ổn định. Vòng áp với PI Tustin T_v = 1 ms: 6,85 Hz, PM 63,7°, GM 35,2 dB; so với liên tục 64,9°, chỉ giảm khoảng 1° do lấy mẫu chậm hơn. PLL: 31,2 Hz, PM 65,1°."
👉 Dòng chữ dưới bảng.
🗣 "Bản số khớp bản liên tục, nên giả thiết trễ 1,5T_s khi thiết kế ở Phần 3 là đúng."

### Slide 34 – Mô hình mô phỏng bộ điều khiển số (AR_digital.slx) *(có thể bỏ)*
👉 Chuỗi ADC bên trái.
🗣 "Mỗi kênh đo qua khối lấy mẫu, hệ số, offset 2048, lượng tử 12 bit và giới hạn 0–4095, giống ADC thật."
👉 Hai khối ở giữa.
🗣 "Bộ điều khiển chia hai khối kích sườn: khối trên là ngắt dòng, kích mỗi 50 µs bởi SOC tại CTR = 0, chạy SOGI-PLL, PR và khử hài; khối dưới là vòng áp, kích mỗi 1 ms bởi CPU timer. Cả hai viết bằng float32 theo đơn vị tương đối."
👉 Khối 1/z và ePWM.
🗣 "Thanh ghi so sánh nạp chậm một chu kỳ, rồi vào ePWM 16 bit. Mạch lực LCL và các kịch bản giữ như Phần 4. Riêng bản số có thêm nạp trước trạng thái PR khi khởi động, trình bày ở cuối phần này."

### Slide 35 – Kết quả: số và liên tục – chất lượng dòng lưới (100% tải) ⭐
👉 Phổ bên trái – lưới 220 V.
🗣 "Cột cam là bộ điều khiển liên tục, cột xanh là bộ điều khiển số. Hài chủ yếu là bậc 3, hai cột gần bằng nhau; TDD 3,38% và 3,33%."
👉 Phổ bên phải – lưới méo.
🗣 "Có thêm bậc 5 và 7 nhưng đã được khâu khử hài nén dưới 1%; TDD 3,37% và 3,58%. Mọi cột đều dưới đường giới hạn IEEE 1547."
👉 Bảng.
🗣 "Lưới 220 V: H3 3,19% và 3,14%, lệch pha 1,78° và 1,75°, PF đều 0,9989. Lưới méo: H3/H5/H7 = 3,19/0,47/0,66% so với 3,00/0,55/0,86%, PF 0,9970 và 0,9965."
👉 Hai dòng chữ.
🗣 "Bản số gần như bằng bản liên tục; khác biệt là vài hài bậc cao, 11 đến 21, dưới 0,9%, do lấy mẫu và trễ. H3 vẫn do gợn 100 Hz qua PI áp."

### Slide 36 – Kết quả: số và liên tục – đáp ứng động (lưới 220 V)
👉 Bảng.
🗣 "Nhảy tải 50→100%: sụt 17,1 V ở bản liên tục và 17,2 V ở bản số, về ±1% sau 120 và 119 ms. Vọt áp khi giảm tải đều 17,6 V. Khi đảo chiều 3 kW sang nghịch lưu: vọt 58,2 V và 58,4 V, về ±1% sau 217 và 214 ms."
👉 Đồ thị.
🗣 "Đường số màu xanh đè lên đường liên tục màu cam ở cả hai lần nhảy tải."
👉 Dòng chữ.
🗣 "Đáp ứng động trùng vì vòng áp 6,85 Hz và vòng dòng 500 Hz đều rất nhỏ so với 20 kHz; PI áp chỉ lấy mẫu mỗi 1 ms nhưng vẫn cho kết quả như liên tục."

### Slide 37 – Ảnh hưởng của lượng tử ADC (lưới có hài, 100% tải)
👉 Bảng, từng dòng.
🗣 "So sánh ở lưới méo, 100% tải, có khử hài. Liên tục: TDD 3,37%, H3/H5/H7 = 3,19/0,47/0,66%, sai lệch dòng lớn nhất 0,87 A. Số với ADC 12 bit: 3,58%, 3,00/0,55/0,86%, 1,37 A. Số không lượng tử: 3,49%, 3,04/0,54/0,81%, 1,24 A."
👉 Dòng chữ.
🗣 "Lượng tử ADC chỉ thêm 0,09% TDD. Chênh lệch với bản liên tục khoảng 0,1 đến 0,2% là do lấy mẫu, trễ và méo tần số. Kết luận của Phần 4 giữ nguyên: hài còn lại chủ yếu là bậc 3 do gợn 100 Hz."

### Slide 38 – Khởi động không giật: nạp trước trạng thái bộ PR (chỉ ở bản số) ⭐
👉 Đồ thị trên.
🗣 "Khi cho phép PWM ở 0,1 s, bộ PR bắt đầu từ trạng thái 0 nên điện áp đặt u_s* gần bằng 0, trong khi áp lưới đang khoảng 311 V. Hiệu điện áp đặt lên bộ lọc làm dòng vọt tới 37,3 A."
👉 Phần Giải pháp.
🗣 "Bộ PR là một bộ dao động; ở mẫu đầu tiên nhóm nạp hai biến trạng thái của biquad sao cho dao động tự do của nó bằng −e_n, lấy từ đầu ra v′ của SOGI ở mẫu k và k−1. Nhờ vậy u_s* bằng e_n ngay từ mẫu đầu."
👉 Đồ thị dưới.
🗣 "Dòng lớn nhất còn 11,4 A, dưới giới hạn 20 A, và bám dòng đặt sau khoảng một chu kỳ. Kỹ thuật này chỉ dùng ở bản số, vì trên DSP ta truy cập trực tiếp được trạng thái của bộ điều khiển."

---

### Nếu thầy hỏi vào phụ lục E (slide 43)
*(Chỉ nói nếu thầy hỏi)*
🗣 "Có hai ngắt. Ngắt ADC chạy mỗi 50 µs: đọc ADC và chuẩn hóa, chạy SOGI-PLL, nạp trước PR ở mẫu đầu tiên, tính PR và ba khâu khử hài, chia u_dc rồi ghi giá trị so sánh cho ePWM. Ngắt CPU timer chạy mỗi 1 ms: PI điện áp, cập nhật I_m* dùng cho 20 lần ngắt dòng tiếp theo."