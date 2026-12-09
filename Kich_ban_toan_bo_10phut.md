# Kịch bản thuyết trình toàn bộ – bản 10 phút (v7, theo góp ý của giảng viên)

*Theo file **Active Rectifier_v7.pptx**, **47 slide**: slide 1–40 trình bày, slide 41–46 là tài liệu tham khảo và phụ lục, slide 47 cảm ơn. Mỗi slide: **👉** = chỉ vào đâu; **🗣** = lời nói, 1–3 câu. Ghi chú slide trong pptx là bản 15 phút (`Kich_ban_toan_bo_15phut.md`); bản đầy đủ từng ý nằm trong `Kich_ban_toan_bo_chi_tiet.md`. ⭐ = slide quan trọng, giữ lại khi bị giục; phần *(có thể bỏ)* thì lướt qua.*

| Phần | Slide | Thời gian |
|---|---|---|
| Mở đầu | 1–2 | 0:15 |
| 1. Bài toán thiết kế | 3–4 | 0:50 |
| 2. Mô hình hóa | 5–6 | 0:45 |
| 3. Cấu trúc điều khiển, tổng hợp bộ điều chỉnh | 7–13 | 2:00 |
| 4. Mô phỏng, kiểm chứng | 14–25 | 3:17 |
| 5. Thiết kế điều khiển số | 26–39 | 2:47 |
| 6. Kết luận | 40 | 0:25 |
| **Tổng** | | **≈ 10:18** |

**Số liệu cần nhớ (v9: lọc LCL, PR + khử hài, vòng áp số Tv = 1 ms):**

| Chỉ tiêu | Liên tục | Số |
|---|---|---|
| Vòng dòng (LCL + khử hài) | fc 548 Hz, PM 48,0°, GM 11,9 dB | fc 547 Hz, PM 48,1°, GM 12,3 dB |
| Vòng áp | fc 6,85 Hz, PM 64,9° | PM 63,7° (Tv = 1 ms) |
| TDD lưới 220 V, 100% tải | 3,38% | 3,33% |
| TDD lưới méo (THD áp 7,1%) | 3,37% (chỉ PR: 30,95%) | 3,58% |
| Nhảy tải 50 ↔ 100% | sụt 17,1 V, vọt 17,6 V, 120 ms | 17,2 V, 17,6 V, 119 ms |
| Nghịch lưu (−2 kW) | vọt 58,2 V, 217 ms; PF −0,999 | vọt 58,4 V, 214 ms |
| Khởi động | – | 37,3 A → 11,4 A nhờ nạp trước PR |

---

## Mở đầu (0:15)

**Slide 1 – Tiêu đề**
🗣 "Em chào thầy. Em xin đại diện nhóm 26 trình bày đề tài Thiết kế hệ thống điều khiển chỉnh lưu tích cực một pha."

**Slide 2 – Outline**
🗣 "Bài gồm 6 phần: bài toán thiết kế, mô hình hóa, cấu trúc điều khiển và tổng hợp bộ điều chỉnh, mô phỏng, điều khiển số và kết luận."

---

## 1. Bài toán thiết kế (0:50)

**Slide 3 – Yêu cầu thiết kế**
👉 Sơ đồ bên phải, rồi bảng.
🗣 "Mạch lực gồm lưới e_n, bộ lọc LCL – L_g, C_f nối tiếp R_d, L_i – cầu H bốn IGBT, tụ C_dc và tải nguồn dòng i_t. Lưới 220 V ± 10%, 2 kVA, ra 400 V, đóng cắt 20 kHz. Yêu cầu: V_dc ổn định 400 V, dòng lưới sin, đồng pha, THD < 5%, bám tần số lưới."

**Slide 4 – Thông số mạch lực và bộ lọc LCL** ⭐
👉 Bảng, từ trên xuống; rồi dòng đỏ bên phải.
🗣 "Theo góp ý của thầy, phần thông số gom vào một bảng, chi tiết ở phụ lục F, G. Tụ DC chọn 2200 µF để gợn áp dưới 2%. Bộ lọc LCL theo tài liệu Filter Design: L_i = 1 mH, C_f = 3,3 µF, L_g = 0,5 mH, R_d = 3,3 Ω; cộng hưởng 4,8 kHz. Điều khiển dòng thiết kế trên mô hình lọc L, L = 1,5 mH, còn mô phỏng dùng LCL đầy đủ."

---

## 2. Mô hình hóa (0:45)

**Slide 5 – Mô hình trung bình**
👉 Hai phương trình; phần rút gọn LCL.
🗣 "Mô hình trung bình gồm phương trình dòng i_s và phương trình áp v_dc, liên hệ qua hệ số điều chế m. Vì vòng dòng cắt 500 Hz, rất thấp so với 4,8 kHz, nên gộp L = L_i + L_g = 1,5 mH để thiết kế."

**Slide 6 – Hàm truyền đối tượng**
👉 Cột trái, rồi cột phải.
🗣 "Phương trình dòng đã tuyến tính theo i_s và m nên không cần tuyến tính hóa: đối tượng là 1/(Ls + r_L), thêm trễ số 1,5Ts = 75 µs. Vòng áp từ cân bằng năng lượng trên tụ, phải tuyến tính hóa, được khâu tích phân G_v = 176,8/s."

---

## 3. Cấu trúc điều khiển, tổng hợp bộ điều chỉnh (2:00)

**Slide 7 – Cấu trúc hai mạch vòng** ⭐
👉 Đi theo mũi tên từ u_dc* sang phải.
🗣 "PI áp cho biên độ I_m*, nhân sin θ từ SOGI-PLL được dòng đặt i_s*. Dòng i_s đo phía lưới bằng cảm biến dòng đặt ngay sau nguồn lưới, trước L_g. Bộ PR cộng khử hài bậc 3, 5, 7 cho u_s*, chia u_dc ra m rồi vào PWM."

**Slide 8 – Chức năng các khối** *(có thể bỏ)*
🗣 "Bảng tóm tắt chức năng: PI áp giới hạn ±20 A, âm là nghịch lưu; PR bám sin 50 Hz; khử hài với K_ir/k; khối chia tách vòng dòng khỏi u_dc."

**Slide 9 – Tổng hợp PR** ⭐
👉 Các bước bên phải; bộ khử hài phía dưới.
🗣 "Phương pháp ω_c – PM có tính trễ: f_c = 500 Hz, khoảng f_res/10, PM = 60°, được K_pr = 4,49, K_ir = 710. Thêm khâu cộng hưởng bậc 3, 5, 7 với K_ir/k = 237, 142, 101."

**Slide 10 – Kiểm tra vòng dòng** ⭐
👉 Đường xanh, rồi đường cam.
🗣 "Đường xanh là thiết kế với lọc L: 500 Hz, PM 60°. Đường cam là thực tế với LCL và khử hài: 548 Hz, PM 48°, GM 11,9 dB; cộng hưởng LCL đã được R_d dập, hệ ổn định."

**Slide 11 – Tổng hợp PI áp**
👉 Bảng, ô 4,5 Hz; Bode bên phải.
🗣 "Gán cực ξ = 0,707. f_n càng lớn thì hài bậc 3 do gợn 100 Hz càng lớn, nên chọn 4,5 Hz: K_p = 0,226, K_i = 4,52, H3 ≈ 3,2%. Bode: f_c = 6,85 Hz, PM = 64,9°."

**Slide 12 – SOGI-PLL**
🗣 "SOGI tạo hai tín hiệu trực giao, PI của PLL chọn f_n = 20 Hz: K_p = 178,4, K_i = 15 791, xác lập khoảng 45 ms."

**Slide 13 – Bảng tham số** *(có thể bỏ)*
🗣 "Đây là bảng tổng hợp tham số dùng cho mô phỏng."

---

## 4. Mô phỏng, kiểm chứng (2:45)

**Slide 14 – Mô hình mạch lực**
🗣 "Mạch lực dựng bằng Specialized Power Systems với LCL đúng giá trị thiết kế; tải nguồn dòng 2,5 ↔ 5 A, và −5 A cho nghịch lưu."

**Slide 15 – Mô hình bộ điều khiển** *(có thể bỏ)*
🗣 "Bộ điều khiển đúng cấu trúc bài giảng, PR cộng ba khâu khử hài, PWM đơn cực 20 kHz."

**Slide 16 – Kịch bản và tiêu chí** ⭐
👉 Bảng kịch bản; mục tiêu chí.
🗣 "Nhảy tải tại 0,6 s và 1,0 s; tại 1,3 s đảo chiều sang nghịch lưu theo yêu cầu của thầy. Lưới 220 V; ở đầy tải cho lưới nhảy ±10% và tần số ±1%; thêm lưới méo THD 7,1%. Sóng hài đánh giá theo IEEE 1547: TDD < 5% và giới hạn từng bậc."

**Slide 17 – Toàn cảnh**
👉 Bốn đồ thị từ trên xuống.
🗣 "u_dc từ 297 V lên 400 V, dòng sin đồng pha với lưới, I_m* đổi theo tải, PLL khóa 50 Hz sau khoảng 60 ms."

**Slide 18 – Nhảy tải** ⭐
🗣 "Tăng tải: sụt 17,1 V, về ±1% sau 120 ms; giảm tải: vọt 17,6 V. Đều dưới 5%, không dao động."

**Slide 19 – Xác lập 100% tải**
👉 Phổ hài với đường giới hạn đỏ.
🗣 "Dòng sin, PF 0,9989, TDD 3,38%; chỉ có hài bậc 3 do gợn 100 Hz, mọi bậc dưới giới hạn IEEE 1547."

**Slide 20 – Lưới ±10%: đồ thị**
🗣 "Tải 100%, lưới nhảy 220 → 242 → 198 V: u_dc lệch tối đa 7,7 V rồi về 400 V, dòng vẫn sin, đồng pha."

**Slide 21 – Lưới ±10%: số liệu**
🗣 "Cả ba mức điện áp: PF ≥ 0,9987, TDD dưới 3,4%."

**Slide 22 – Tần số lưới ±1%**
🗣 "Tần số lưới nhảy 50 → 50,5 → 49,5 Hz ở đầy tải: PLL bám sau khoảng 40 ms, dòng vẫn sin, PF ≥ 0,998, TDD ≤ 3,48%."

**Slide 23 – Lưới méo, hiệu quả khử hài** ⭐
👉 Phổ hài bên phải: xanh lá 50% tải, xanh lam 100% tải.
🗣 "Lưới méo 7,1%: nhờ khử hài 3, 5, 7 đi kèm PR, bậc 5 và 7 dưới 0,7%, TDD 3,37%, đạt IEEE 1547."

**Slide 24 – Nghịch lưu** ⭐
👉 Đồ thị trên cùng, rồi hai đồ thị dưới.
🗣 "Tại 1,3 s dòng tải đổi dấu: u_dc vọt 58,2 V, về ±1% sau 217 ms. Sau đó i_s ngược pha e_n: trả 1988 W về lưới, PF −0,999, TDD 3,23%. Cùng cấu trúc, bộ biến đổi làm việc hai chiều."

**Slide 25 – Tổng kết Phần 4**
🗣 "Mọi yêu cầu đều đạt. Hạn chế còn lại là hài bậc 3 khoảng 3,2% do gợn u_dc, và vọt áp 14,6% khi đảo chiều."

---

## 5. Thiết kế điều khiển số (3:00)

**Slide 26 – Chọn vi điều khiển**
🗣 "Nhóm chọn TMS320F28379D: FPU float32, ADC 12 bit đồng bộ với ePWM, đủ tính trong 50 µs."

**Slide 27 – Cấu trúc điều khiển số** ⭐
👉 Khung DSP, ba ký hiệu ADC, khối ePWM, khung xanh lá.
🗣 "Theo góp ý của thầy, sơ đồ cấu trúc ở slide 7 được ghép với cầu H. Dòng i_s đo phía lưới, trước L_g. Ba kênh đo qua ADC 12 bit, mã 0–4095, kích tại CTR = 0. ePWM 20 kHz, TBPRD = 2500. Có hai chu kỳ trích mẫu: ngắt ADC mỗi Ts = 50 µs cho PLL và vòng dòng, vòng áp mỗi Tv = 1 ms."

**Slide 28 – Giản đồ thời gian** ⭐
👉 Mũi tên đỏ, khoảng T_d.
🗣 "Lấy mẫu ở đáy bộ đếm nên không dính gợn; giá trị so sánh có hiệu lực ở chu kỳ sau, nên trễ Td = 1,5Ts = 75 µs, đúng trễ đã dùng khi thiết kế PR."

**Slide 29 – Mạch đo, chuẩn hóa** *(có thể bỏ)*
🗣 "Giá trị cơ sở 20 A, 450 V, 500 V; một bước lượng tử dòng chỉ 0,08% định mức."

**Slide 30 – Tustin**
👉 Bảng fs/f.
🗣 "Mọi khâu dùng Tustin vì giữ ổn định và giữ độ tắt dần của khâu cộng hưởng. Tỉ số fs/f nhỏ nhất là 40, lớn hơn 10."

**Slide 31 – PI áp số**
🗣 "PI dạng gia số với Tv = 1 ms; vòng áp cắt 6,85 Hz nên lấy mẫu 1 kHz vẫn đủ. Hệ số chuẩn hóa 5,654 và 0,1131."

**Slide 32 – PR số**
🗣 "PR và ba khâu khử hài thành các biquad. Đỉnh cộng hưởng chỉ dời 0,001 Hz ở 50 Hz và 0,35 Hz ở 350 Hz, trong dải ±0,5 Hz, nên không cần hiệu chỉnh."

**Slide 33, 34 – SOGI-PLL số, bảng hệ số** *(có thể bỏ)*
🗣 "SOGI và PLL cũng rời rạc Tustin; bảng hệ số đã chuẩn hóa sẵn để nạp vào chương trình."

**Slide 35 – Ổn định bản số** ⭐
👉 Bảng.
🗣 "Vòng dòng số với LCL: 547 Hz, PM 48,1°, gần như trùng liên tục 48,0°; cực kín lớn nhất 0,996 < 1. Vòng áp Tv = 1 ms: PM 63,7°."

**Slide 36 – Mô hình số** *(có thể bỏ)*
🗣 "Mô hình số có hai khối kích theo chu kỳ: ngắt dòng mỗi 50 µs và vòng áp mỗi 1 ms, có ADC 12 bit và thanh ghi nạp chậm một chu kỳ."

**Slide 37 – Chất lượng dòng: số và liên tục** ⭐
👉 Hai phổ hài.
🗣 "TDD số so với liên tục: 3,33/3,38% ở lưới 220 V và 3,58/3,37% ở lưới méo; mọi bậc dưới giới hạn IEEE 1547."

**Slide 38 – Đáp ứng động**
🗣 "Đường số đè lên đường liên tục: sụt 17,2 V, về ±1% sau 119 ms; nghịch lưu vọt 58,4 V, về sau 214 ms."

**Slide 39 – Khởi động không giật** ⭐
👉 Đồ thị trên, rồi đồ thị dưới.
🗣 "Nếu PR bắt đầu từ 0 thì lúc cho phép PWM dòng vọt 37,3 A. Nhóm nạp trước trạng thái PR bằng −e_n lấy từ SOGI, dòng lớn nhất còn 11,4 A."

---

## 6. Kết luận (0:25)

**Slide 40 – Kết quả và hướng phát triển**
🗣 "Tóm lại: PR 500 Hz có khử hài, PI áp 6,85 Hz, mô phỏng với LCL đạt mọi yêu cầu và IEEE 1547, làm việc được cả nghịch lưu; bản số với hai chu kỳ trích mẫu trùng bản liên tục. Hướng phát triển: lọc Notch 100 Hz, xét thời gian chết và kiểm chứng trên DSP thật."

**Slide 41–46 – Tài liệu tham khảo, phụ lục**
🗣 "Các slide sau là tài liệu tham khảo và phụ lục A, B, C, E, F, G; em xin phép trình bày khi thầy cần."

**Slide 47 – Thank you**
🗣 "Em xin cảm ơn thầy đã lắng nghe, mong nhận được góp ý của thầy."

---

## Nếu thầy hỏi (trả lời ngắn)
- **Vì sao PM vòng dòng còn 48° thay vì 60°?** Thiết kế trên mô hình L cho 60°; với LCL và ba khâu khử hài thì tần số cắt dịch lên 548 Hz, PM 48°, GM 11,9 dB – vẫn đủ dự trữ (slide 10).
- **Vì sao không bỏ trễ và dùng PR lý tưởng?** Nhóm đã thử: thiết kế có tính trễ 1,5Ts vẫn đúng khi số hóa (PM số 48,1° so với 48,0°), nên giữ nguyên.
- **Vì sao vòng áp lấy mẫu 1 ms?** Vòng áp cắt 6,85 Hz, fv/fc ≈ 146 ≫ 10; PM chỉ giảm từ 64,9° xuống 63,7°, và giảm tải cho ngắt.
- **Hài bậc 3 còn 3,2%?** Do gợn 100 Hz của u_dc qua K_p, nằm sẵn trong dòng đặt; khử hài trong vòng dòng không loại được. Có thể thêm lọc Notch 100 Hz (phụ lục B, C).
- **Chi tiết tính LCL?** Phụ lục F, G (slide 45, 46).
