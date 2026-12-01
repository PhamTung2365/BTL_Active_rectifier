# Kịch bản thuyết trình toàn bộ – bản sơ bộ (đầy đủ ~12–13 phút; bỏ phần "(có thể bỏ)" và nói nhanh ~10–11 phút)

*Theo file v6 hiện tại, **43 slide** (đã bỏ slide Outline trùng). Mỗi slide gồm: **👉 chỉ vào** = nhìn/chỉ vào chỗ nào trên slide; **🗣 nói** = lời nói. Chỉ nói những gì có trên hình, bảng, đồ thị; không giải thích phép tính không có trên slide.*

| Phần | Slide | Thời gian |
|---|---|---|
| Mở đầu | 1–2 | 0:20 |
| 1. Bài toán thiết kế | 3–4 | 1:00 |
| 2. Mô hình hóa | 5–6 | 1:00 |
| 3. Cấu trúc điều khiển, tổng hợp bộ điều chỉnh | 7–13 | 2:45 |
| 4. Mô phỏng, kiểm chứng | 14–23 | 3:00 |
| 5. Thiết kế điều khiển số | 24–37 | 2:30 |
| 6. Kết luận | 38–43 | 0:30 |

*Nếu bị giới hạn đúng 10 phút: bỏ phần in nghiêng "(có thể bỏ)" ở các slide.*

---

## Mở đầu (0:20)

**Slide 1 – Tiêu đề**
🗣 "Em chào thầy. Em xin đại diện nhóm 26 trình bày đề tài *Thiết kế hệ thống điều khiển chỉnh lưu tích cực một pha*."

**Slide 2 – Outline**
🗣 "Bài trình bày gồm 6 phần: bài toán thiết kế, mô hình hóa, cấu trúc điều khiển và tổng hợp bộ điều chỉnh, mô phỏng kiểm chứng, thiết kế điều khiển số, và cuối cùng là kết luận."

---

## 1. Bài toán thiết kế (1:00)

**Slide 3 – Yêu cầu thiết kế**
👉 Sơ đồ bên phải, rồi bảng bên trái.
🗣 "Đây là sơ đồ mạch lực: lưới e_n nối qua cuộn cảm L, r_L vào cầu H gồm 4 IGBT S1 đến S4, phía một chiều có tụ C_dc, và tải được mô hình bằng nguồn dòng i_t.
Thông số theo bảng: lưới 220 V ± 10%, 50 Hz ± 1%, công suất 2 kVA, cuộn cảm 5 mH và 0,1 Ω, tụ 2200 µF, điện áp ra 400 V, tần số đóng cắt 20 kHz.
Yêu cầu đầu ra có ba ý: giữ V_dc ổn định ở 400 V; dòng lưới hình sin, đồng pha với áp lưới, tức PF ≈ 1 và THD < 5%; và bám được tần số lưới."

**Slide 4 – Tính toán thông số mạch lực**
👉 Đi từ cột trái xuống, rồi sang cột phải.
🗣 "Từ thông số này nhóm tính các giá trị định mức.
Dòng lưới định mức 9,09 A, biên độ 12,86 A; khi lưới thấp nhất 198 V thì dòng lớn nhất 10,1 A, biên độ 14,28 A. Tải là nguồn dòng 5 A, ở 50% tải là 2,5 A.
Đập mạch điện áp 100 Hz trên tụ là 7,23 V, khoảng 1,8% V_dc.
Ứng suất van khoảng 404 V và 14,5 A, nên chọn IGBT 650 V, từ 30 A trở lên.
Bên phải: chọn 20 kHz, điều chế đơn cực, gợn dòng chỉ 0,5 A, khoảng 3,9% biên độ dòng, thỏa THD < 5%.
Hệ số điều chế lớn nhất, xét ở lưới 242 V, là 0,854 < 1, nên không bị quá điều chế."

---

## 2. Mô hình hóa (1:00)

**Slide 5 – Mô hình trung bình tổng quát**
👉 Hai phương trình bên trái, rồi phần Nhận xét.
🗣 "Lấy trung bình trong một chu kỳ đóng cắt, ta có hai phương trình: phương trình dòng qua cuộn cảm và phương trình áp trên tụ, liên hệ với nhau qua hệ số điều chế m, nằm trong khoảng −1 đến 1. Chiều dòng i_s quy ước từ lưới vào bộ biến đổi.
Tại điểm làm việc xác lập, hệ số điều chế khoảng 0,778, biên độ dòng 12,86 A.
Nhận xét: mô hình là phi tuyến. Tụ C lớn nên v_dc biến thiên chậm, còn i_s biến thiên nhanh, vì vậy ta tách thành hai mạch vòng lồng nhau. Tuyến tính hóa quanh điểm làm việc để có hàm truyền đối tượng, chi tiết ở Phụ lục A."

**Slide 6 – Hàm truyền đối tượng**
👉 Cột trái, rồi cột phải.
🗣 "Với mạch vòng dòng: coi v_dc gần như không đổi, e_n là nhiễu được bộ PR khử ở 50 Hz. Sau khi chuẩn hóa m = u_s*/v_dc, đối tượng chỉ còn là 1/(Ls + r_L). Thêm trễ số T_d = 1,5Ts = 75 µs để dùng cho thiết kế.
Với mạch vòng áp: dùng cân bằng năng lượng trên tụ, coi tải là nhiễu và mạch vòng dòng xấp xỉ bằng 1. Đối tượng là một khâu tích phân, G_v = 176,8/s."

---

## 3. Cấu trúc điều khiển, tổng hợp bộ điều chỉnh (2:45)

**Slide 7 – Cấu trúc hai mạch vòng** ⭐
👉 Đi theo mũi tên từ u_dc* ở góc dưới trái sang phải.
🗣 "Đây là cấu trúc điều khiển hai mạch vòng theo bài giảng.
Vòng ngoài: so sánh u_dc* với u_dc đo được, bộ PI điện áp cho ra biên độ dòng đặt I_m*.
Khối SOGI-PLL lấy điện áp lưới e_n, cho ra sin θ. Nhân I_m* với sin θ được dòng đặt i_s* hình sin, đồng pha với lưới.
Vòng trong: so sánh i_s* với i_s đo, bộ PR dòng điện cho ra điện áp đặt u_s*. Chia cho u_dc được hệ số điều chế m, đưa vào khối PWM để tạo xung S1 đến S4."

**Slide 8 – Chức năng các khối**
👉 Lướt từng dòng của bảng.
🗣 "Bảng tóm tắt chức năng từng khối.
PI áp: đối tượng là khâu tích phân, tính bằng gán cực, đầu ra giới hạn 0 đến 20 A.
SOGI-PLL: tạo điện áp trực giao, cho góc pha để PF ≈ 1.
PR dòng: khuếch đại vô cùng tại tần số lưới, nên sai lệch tĩnh bằng 0 và khử được nhiễu e_n.
Khối chia: tách vòng dòng khỏi biến động của u_dc, kể cả gợn 100 Hz.
PWM đơn cực: hệ số khuếch đại bằng 1, sóng hài nằm quanh 2f_s."

**Slide 9 – Tổng hợp bộ điều chỉnh PR** ⭐
👉 Công thức G_PR bên trái, rồi các bước bên phải.
🗣 "Bộ PR gồm thành phần tỉ lệ K_pr cộng khâu cộng hưởng tại ω1 = 100π. Nhóm dùng PR không lý tưởng với ω_PRc = π rad/s để bền vững khi tần số lưới lệch ±1%. Đối tượng có tính trễ e^(−sT_d).
Phương pháp là chọn tần số cắt và độ dự trữ pha: f_c = 1 kHz, nhỏ hơn f_s/10; PM = 60°, đã tính trễ 1,5Ts.
Từ hai điều kiện biên độ và pha tại f_c, ta được góc A_c = −3,18°, K_pr = 31,37 và K_ir = 1740."

**Slide 10 – Kiểm tra mạch vòng dòng**
👉 Biểu đồ Bode: chấm xanh ở 1000 Hz, vạch đỏ ở 3300 Hz; rồi bảng.
🗣 "Đây là Bode của vòng dòng hở. Biên độ có đỉnh rất lớn ở 50 Hz, đó là khâu cộng hưởng. Đường cắt 0 dB tại 1000 Hz.
Đường xanh là không trễ, PM 87°. Đường cam là có trễ 1,5Ts: pha bị kéo xuống ở tần số cao, PM còn đúng 60° như thiết kế, và GM = 10,4 dB tại 3300 Hz."

**Slide 11 – Tổng hợp bộ điều chỉnh PI áp** ⭐
👉 Công thức gán cực, rồi bảng f_n, rồi Bode bên phải.
🗣 "PI áp được tính bằng gán cực: so hàm truyền kín với dạng chuẩn bậc hai để có K_p, K_i theo ξ và ω_n.
Chọn ω_n dựa vào hài bậc 3: gợn 100 Hz trên u_dc, khoảng 7,2 V đỉnh-đỉnh, đi qua K_p sẽ sinh hài bậc 3 trong dòng.
Bảng cho thấy f_n càng lớn thì đáp ứng nhanh hơn nhưng H3 càng tăng; ở 6 Hz thì H3 đã 4,2%, vượt 4%. Nhóm chọn f_n = 4,5 Hz, ξ = 0,707, được K_p = 0,226, K_i = 4,52, H3 ≈ 3,2%. PM luôn 65° vì chỉ phụ thuộc ξ.
Bode bên phải xác nhận: f_c = 7 Hz, PM = 65,1°, GM = 48,2 dB."

**Slide 12 – SOGI-PLL**
👉 Khung SOGI bên trái, khối PI PLL bên phải.
🗣 "Khâu SOGI trong khung nét đứt tạo từ e_n hai tín hiệu trực giao e_nα và e_nβ, với k = √2.
Chuyển sang hệ dq, thành phần q đưa vào bộ PI, cộng tần số danh định ω_ref rồi tích phân ra góc θ.
PI của PLL chọn ξ = 0,71, f_n = 20 Hz, được K_p = 178,4, K_i = 15 791, thời gian xác lập khoảng 45 ms."

**Slide 13 – Bảng tổng hợp tham số**
👉 Chỉ lướt qua bảng.
🗣 "Đây là bảng tổng hợp toàn bộ tham số dùng cho mô phỏng: PR K_pr = 31,37, K_ir = 1740; PI áp 0,226 và 4,52, giới hạn 0–20 A; SOGI k = √2; PLL 178,4 và 15 791; trễ số 75 µs."

---

## 4. Mô phỏng, kiểm chứng (3:00)

**Slide 14 – Mô hình mạch lực**
👉 Sơ đồ Simulink, rồi bảng bên dưới.
🗣 "Mạch lực dựng bằng Specialized Power Systems: nguồn lưới, cuộn cảm, cầu H, tụ, và tải nguồn dòng có điều khiển nhảy giữa 2,5 A và 5 A như Hình 5.15 bài giảng. Tụ được nạp sẵn đến 311 V. Bước tính 0,25 µs, solver ode3 bước cố định."

**Slide 15 – Mô hình bộ điều khiển** *(có thể bỏ)*
🗣 "Bộ điều khiển gồm các khối Vctrl, Cctrl và SOGI-PLL, đúng cấu trúc bài giảng, dạng hàm truyền liên tục theo s. Điều khiển được cho phép tại t = 0,1 s."

**Slide 16 – Kịch bản và tiêu chí**
👉 Bảng thời điểm, rồi bảng kịch bản lưới.
🗣 "Kịch bản: từ 0 đến 0,1 s PWM khóa, cầu diode tự nạp tụ, PLL bắt pha. Tại 0,1 s cho phép điều khiển, u_dc* tăng dốc từ 311 lên 400 V trong 0,15 s. Tại 0,6 s nhảy tải 50 lên 100%, tại 1,0 s giảm về 50%.
Chạy với ba trường hợp lưới: 220 V định mức, 198 V và 242 V, và lưới có hài bậc 3, 5, 7.
Tiêu chí: sóng hài dòng so với IEEE 1547 – TDD < 5%, từng bậc dưới 4%; và độ sụt, vọt, thời gian về ±1%."

**Slide 17 – Kết quả toàn cảnh** ⭐
👉 Đi lần lượt 4 đồ thị từ trên xuống.
🗣 "Đồ thị trên cùng là u_dc: trước 0,1 s, cầu diode chỉ nạp được khoảng 284 V. Sau đó u_dc bám theo dốc lên 400 V. Tại 0,6 s và 1,0 s có sụt và vọt nhỏ khi nhảy tải rồi về lại 400 V.
Đồ thị thứ hai: dòng lưới màu xanh. Lúc đầu dạng xung của chỉnh lưu diode, sau đó thành hình sin, biên độ tăng khi tải tăng.
Đồ thị thứ ba là I_m*: tăng khi tải tăng, có dao động nhỏ 100 Hz theo gợn u_dc.
Đồ thị cuối là tần số PLL: khóa vào 50 Hz trước 0,1 s và giữ ổn định suốt quá trình."

**Slide 18 – Khởi động**
👉 Đồ thị trên ở vùng 0,1 s; đồ thị dưới.
🗣 "Phóng to giai đoạn khởi động. Trước 0,1 s dòng dạng xung, PLL đã khóa ở 49,999 Hz.
Sau khi cho phép điều khiển, dòng i_s màu xanh bám dòng đặt sau khoảng một chu kỳ lưới, vì khâu cộng hưởng cần thời gian tạo thành phần e_n trong u_s*. Sai lệch dòng lớn nhất 11,4 A, đỉnh dòng 15,4 A, dưới giới hạn 20 A nên không quá dòng.
Đồ thị dưới: u_dc tăng theo dốc đặt từ 311 lên 400 V."

**Slide 19 – Nhảy tải 50% ↔ 100%** ⭐
👉 Đồ thị u_dc ở 0,6 s và 1,0 s, rồi bảng.
🗣 "Khi tăng tải tại 0,6 s, u_dc sụt 17,1 V, tức 4,3%, về ±1% sau 120 ms. Khi giảm tải tại 1,0 s, vọt 17,6 V, 4,4%, về sau 119 ms. Cả hai đều dưới 5% và không dao động.
Đồ thị dưới: I_m* màu đỏ tăng từ 6,5 lên 12,9 A, dòng i_s vẫn giữ dạng sin trong suốt quá độ. Kết quả phù hợp thiết kế ξ = 0,707, f_c ≈ 7 Hz."

**Slide 20 – Xác lập 100% tải** ⭐
👉 Đồ thị dòng-áp trái trên, gợn u_dc trái dưới, phổ hài bên phải, bảng.
🗣 "Ở xác lập, dòng lưới màu xanh hình sin và đồng pha với điện áp lưới màu đỏ. u_dc dao động quanh 400 V, gợn 7,4 V đỉnh-đỉnh.
Phổ hài bên phải: thành phần đáng kể duy nhất là hài bậc 3, đều dưới đường giới hạn IEEE 1547 màu đỏ.
Theo bảng: PF 0,9989, lệch pha 1,79°, THD 3,33%, TDD 3,36% ở đầy tải, đạt yêu cầu. Hài bậc 3 chủ yếu do gợn 100 Hz của u_dc đi qua bộ PI áp."

**Slide 21 – Lưới ±10%**
👉 Hai cụm đồ thị trái (198 V) và phải (242 V), rồi bảng.
🗣 "Bên trái là lưới 198 V, bên phải là 242 V. Ở cả hai trường hợp, u_dc vẫn giữ 400 V, PLL vẫn khóa 50 Hz.
Biên độ dòng tự thay đổi: 14,4 A ở 198 V và 11,8 A ở 242 V. PF ≥ 0,9987, TDD 3,39% và 3,31%, dưới 5%. Sụt áp và thời gian hồi phục gần như lưới định mức; ở 242 V không bị bão hòa điều chế."

**Slide 22 – Lưới có sóng hài** *(có thể rút gọn)*
👉 Phổ hài: ba cột bậc 3, 5, 7.
🗣 "Kiểm tra thêm với lưới méo, THD áp 7,1%. Dòng vẫn gần sin, hệ ổn định, PF ≈ 1.
Phổ hài bây giờ có thêm bậc 5 và 7, vì PR chỉ khử e_n ở 50 Hz nên hài áp lưới truyền sang dòng. Từng bậc vẫn dưới 4%, nhưng TDD ở đầy tải là 5,08%, vượt nhẹ 0,08%."

**Slide 23 – Tổng kết Phần 4** ⭐
👉 Cột Đánh giá.
🗣 "Đối chiếu với yêu cầu: V_dc ổn định 400 V; dòng sin đồng pha PF 0,9989; THD 3,33%; nhảy tải sụt/vọt dưới 5%, về ±1% sau 0,12 s; lưới ±10% đều đạt. Chỉ trường hợp kiểm tra thêm lưới méo là TDD vượt 0,08%.
Hạn chế còn lại là hài bậc 3 do gợn 100 Hz, và hài truyền từ áp lưới."

---

## 5. Thiết kế điều khiển số (2:30)

**Slide 24 – Lựa chọn vi điều khiển**
👉 Bảng, rồi phần Cơ sở lựa chọn.
🗣 "Phần 5 đưa thuật toán xuống vi điều khiển. Nhóm chọn TMS320F28379D của TI: 200 MHz, có FPU để tính số thực trực tiếp, ADC 12 bit đồng bộ với ePWM để lấy mẫu đúng đáy sóng mang. Một chu kỳ ngắt 50 µs tương đương 10 000 chu kỳ lệnh, đủ cho SOGI-PLL, PI áp và PR dòng."

**Slide 25 – Cấu trúc điều khiển số**
👉 Đi theo vòng: mạch lực → mạch đo → ADC → chuẩn hóa → thuật toán → ePWM.
🗣 "Cấu trúc và tham số giữ nguyên như Phần 3, chỉ thay bộ điều khiển liên tục bằng chương trình ngắt. Tín hiệu đi qua mạch đo thành 0–3 V, ADC thành mã 0–4095, chuẩn hóa về đơn vị tương đối rồi vào thuật toán. Đầu ra m đổi thành giá trị so sánh cho ePWM. ADC được kích tại đáy sóng mang, CTR = 0."

**Slide 26 – Giản đồ thời gian** ⭐
👉 Mũi tên đỏ từ ô "tính m_k" tới CMPA; khoảng T_d ở dưới.
🗣 "Mỗi chu kỳ Ts: tại đáy bộ đếm, ADC lấy mẫu dòng i_s(k), nên đọc đúng dòng trung bình, không dính gợn đóng cắt. Ngắt tính m_k, ghi vào thanh ghi đệm, và chỉ có hiệu lực ở chu kỳ sau – như mũi tên đỏ.
Vì vậy trễ tổng là 1 chu kỳ tính toán cộng nửa chu kỳ PWM, T_d = 1,5Ts = 75 µs. Đây đúng là trễ đã dùng khi thiết kế PR ở Phần 3."

**Slide 27 – Mạch đo, ADC và chuẩn hóa** *(có thể rút gọn)*
👉 Chuỗi khối trên cùng với số màu xanh.
🗣 "Ví dụ với dòng đỉnh định mức 12,86 A: qua mạch đo thành 2,464 V, ADC cho mã 3365, chuẩn hóa thành 0,643 pu. Giá trị cơ sở lấy lớn hơn giá trị lớn nhất khi làm việc: 20 A, 450 V và 500 V. Một bước lượng tử dòng là 9,8 mA, chỉ 0,08% dòng định mức."

**Slide 28 – Gián đoạn hóa Tustin** ⭐
👉 Bảng fs/f, ô vàng 20.
🗣 "Nhóm dùng Tustin, tức xấp xỉ tích phân hình thang. Tustin ánh xạ nửa trái mặt phẳng s vào trong đường tròn đơn vị, nên bộ liên tục ổn định thì bản số cũng ổn định, và khâu cộng hưởng giữ nguyên độ tắt dần.
Điều kiện dùng là fs/f > 10. Bảng cho thấy tỉ số nhỏ nhất là 20 ở vòng dòng, nên mọi khâu đều dùng Tustin với Ts = 50 µs."

**Slide 29–31 – PI số, PR số, SOGI-PLL số** *(nói gộp)*
👉 Lướt qua ba slide, mỗi slide chỉ vào phương trình sai phân chính.
🗣 "Ba slide tiếp theo là phương trình sai phân sau khi thay Tustin.
PI áp ở dạng gia số, có chống bão hòa tích phân bằng cách lưu giá trị đã giới hạn 0–20 A.
PR thành một khâu biquad. Đỉnh cộng hưởng chỉ lệch 0,001 Hz, rất nhỏ so với dải ±0,5 Hz, nên không cần hiệu chỉnh.
SOGI thành hai biquad; tại 50 Hz hai tín hiệu lệch nhau đúng 90°, nên trực giao đúng."

**Slide 32 – Hệ số sau chuẩn hóa, khâu PWM** *(có thể bỏ)*
🗣 "Bảng hệ số đã chuẩn hóa, sẵn sàng nạp vào chương trình. ePWM đếm lên-xuống, TBPRD = 2500; ví dụ m = 0,778 thì CMPA = 2222."

**Slide 33 – Kiểm tra ổn định bản số**
👉 Bode bên trái (hai đường trùng nhau), rồi bảng.
🗣 "Bode vòng dòng: đường PR liên tục và PR Tustin trùng nhau, cùng f_c 1000 Hz, PM 60°, GM 10,4 dB. Vòng áp PM 65,1° ở mọi mức tải; PLL PM 65,1°. Vậy giả thiết trễ 1,5Ts ở Phần 3 là đúng."

**Slide 34 – Mô hình mô phỏng số** *(có thể rút gọn)*
👉 Chuỗi ADC bên trái, khối DSP ISR, khối ePWM.
🗣 "Mô hình số mô phỏng giống phần cứng: mỗi kênh đo qua khối lấy mẫu, lượng tử 12 bit, giới hạn 0–4095; chương trình ngắt viết toàn bộ thuật toán bằng float32; thanh ghi so sánh nạp chậm một chu kỳ; ePWM 16 bit. Mạch lực và kịch bản giữ như Phần 4."

**Slide 35 – Chất lượng dòng: số và liên tục** ⭐
👉 Hai phổ hài: cột xanh dương (liên tục) cạnh cột xanh lá (số).
🗣 "Mỗi bậc hài, cột xanh dương là liên tục, xanh lá là số; hai cột gần như bằng nhau. TDD bản số 3,49% so với 3,36% ở lưới 220 V, và 5,17% so với 5,08% ở lưới có hài. PF và lệch pha gần như không đổi. Hài còn lại do gợn 100 Hz và hài áp lưới, không phải do số hóa."

**Slide 36 – Đáp ứng động: số và liên tục**
👉 Bốn đồ thị bên trái, đường xanh lá đè lên đường xanh dương.
🗣 "Ở cả nhảy tải và khởi động, đường số đè lên đường liên tục. Bảng: sụt 17,1 V, vọt 17,6 V, về ±1% sau 120 ms, lỗi dòng khởi động 11,4 A – giống hệt nhau. Lý do là vòng áp 7 Hz và vòng dòng 1 kHz đều rất nhỏ so với 20 kHz, và trễ đã được tính sẵn trong thiết kế."

**Slide 37 – Ảnh hưởng lượng tử ADC**
👉 Hai dòng cuối của bảng.
🗣 "Tắt lượng tử ADC thì TDD là 5,18%, so với 5,17% khi có lượng tử – lệch dưới 0,01%, nên ADC 12 bit là đủ. Chênh lệch khoảng 0,1% giữa số và liên tục là do lấy mẫu và trễ. Kết luận: số hóa bằng Tustin không làm thay đổi kết luận của Phần 4."

---

## 6. Kết luận (0:30)

**Slide 38 – Kết quả đạt được và hướng phát triển**
👉 Bảng, rồi phần Hạn chế.
🗣 "Tóm lại, nhóm đã xây dựng mô hình trung bình và hàm truyền hai mạch vòng; tổng hợp PR dòng f_c 1 kHz, PM 60° có tính trễ, PI áp gán cực f_n 4,5 Hz, và SOGI-PLL. Mô phỏng đạt mọi yêu cầu: V_dc 400 V, PF 0,999, THD 3,33%, nhảy tải lệch dưới 5%. Bản số trùng bản liên tục.
Hướng phát triển: thêm lọc Notch 100 Hz và feedforward e_n để giảm hài; xét thêm thời gian chết, sai lệch tham số, và kiểm chứng trên DSP thật."

**Slide 39–42 – Tài liệu tham khảo, phụ lục**
🗣 "Các slide sau là tài liệu tham khảo và phụ lục: hàm truyền vòng áp, phân tích hài bậc 3 và gợn 100 Hz, và giả mã chương trình ngắt. Em xin phép trình bày khi thầy cần."

**Slide 43 – Thank you**
🗣 "Em xin cảm ơn thầy đã lắng nghe, mong nhận được góp ý của thầy."

---

## Nếu thầy hỏi vào phụ lục (chỉ nói theo slide)
- **Slide 40 – Phụ lục A:** "Từ cân bằng năng lượng trên tụ, lấy trung bình e_n·i_s = E·I/2, tuyến tính hóa quanh V_dc, coi tải là nhiễu thì được G_v = E/(2CV_dc·s). Tải là nguồn dòng nên G_v không đổi theo mức tải; nếu tải điện trở thì có thêm cực ở 1,8 Hz và PM tăng lên 79°."
- **Slide 41 – Phụ lục B, C:** "Gợn u_dc tần số 100 Hz, ΔV_pp = P/(ωCV_dc). Gợn này qua K_p làm dòng đặt có thành phần cos 2ωt; nhân với sin ωt sinh ra hài bậc 3, khoảng 3,2% dòng định mức."
- **Slide 42 – Phụ lục E:** "Đây là giả mã ngắt ADC chạy mỗi 50 µs: đọc ADC và chuẩn hóa, chạy SOGI-PLL, PI áp, PR dòng, rồi ghi giá trị so sánh cho ePWM."
