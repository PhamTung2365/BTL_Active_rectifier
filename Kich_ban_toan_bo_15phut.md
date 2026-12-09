# Kịch bản thuyết trình toàn bộ – bản 15 phút (v7)

*Rút gọn từ **Kich_ban_toan_bo_chi_tiet.md**, theo **Active Rectifier_v7.pptx** (nói slide 1–40; slide 41–47 chỉ dùng khi thầy hỏi). **👉** = chỉ vào đâu; **🗣** = lời nói. ⭐ = slide quan trọng, nói chậm và đủ ý; các slide khác nói lướt. Lời nói ở đây chính là notes của slide 1–40 trong pptx (build_v7_slides.py đọc file này khi build). Bản đầy đủ (~35 phút) nằm trong file chi tiết để tra khi thầy hỏi sâu.*

*Ước tính ~140 từ/phút, cộng 5 s chuyển slide:*

| Phần | Slide | Thời gian |
|---|---|---|
| Mở đầu | 1–2 | 0:30 |
| 1. Bài toán thiết kế | 3–4 | 1:09 |
| 2. Mô hình hóa | 5–6 | 0:51 |
| 3. Cấu trúc điều khiển, tổng hợp bộ điều chỉnh | 7–13 | 2:23 |
| 4. Mô phỏng, kiểm chứng | 14–25 | 4:03 |
| 5. Thiết kế điều khiển số | 26–39 | 4:08 |
| 6. Kết luận | 40 | 0:40 |
| **Tổng** | | **13:44** |

*Để dư ~1,5–2 phút cho lúc chỉ đồ thị, ngừng nghỉ, nói chậm ở slide ⭐ → thực tế khoảng 15 phút.*

**Mẹo giữ 15 phút:** không đọc lại số đã có trên slide nếu không cần; với đồ thị chỉ nói *nhìn vào đâu* và *kết luận gì*. Nếu chậm hơn kế hoạch, bỏ hẳn các slide 13, 15, 29, 33, 34, 36 (chỉ bấm qua).

---

## Mở đầu

**Slide 1 – Tiêu đề**
🗣 "Em chào thầy. Em xin đại diện nhóm 26 trình bày đề tài Thiết kế hệ thống điều khiển chỉnh lưu tích cực một pha."

**Slide 2 – Outline**
🗣 "Bài gồm sáu phần: bài toán, mô hình hóa, cấu trúc điều khiển, mô phỏng, điều khiển số và kết luận."

---

## 1. Bài toán thiết kế

**Slide 3 – Yêu cầu thiết kế**
👉 Sơ đồ bên phải, rồi bảng bên trái.
🗣 "Mạch lực gồm lưới e_n, bộ lọc LCL có điện trở damping, cầu H bốn IGBT, tụ C_dc và tải nguồn dòng. Lưới 220 V ± 10%, 2 kVA, đầu ra 400 V, đóng cắt 20 kHz. Yêu cầu: V_dc ổn định 400 V, dòng lưới sin, đồng pha, PF ≈ 1, THD dưới 5%, bám được tần số lưới."

**Slide 4 – Tính toán thông số mạch lực và bộ lọc LCL**
👉 Bảng, rồi dòng đỏ bên phải.
🗣 "Theo góp ý của thầy, thông số gom vào một bảng, chi tiết ở phụ lục F, G. Tụ DC 2200 μF để gợn dưới 2%. Bộ lọc LCL theo tài liệu Filter Design: L_i 1 mH, C_f 3,3 μF, L_g 0,5 mH, R_d 3,3 Ω; cộng hưởng 4,8 kHz, hệ số điều chế lớn nhất 0,853. Vòng dòng thiết kế trên mô hình lọc L 1,5 mH, cắt 500 Hz, còn mô phỏng dùng LCL đầy đủ."

---

## 2. Mô hình hóa

**Slide 5 – Mô hình trung bình tổng quát**
👉 Hai phương trình, rồi phần rút gọn LCL.
🗣 "Mô hình trung bình gồm phương trình dòng i_s và phương trình áp v_dc, liên hệ qua hệ số điều chế m. Vì 500 Hz nhỏ hơn nhiều 4,8 kHz, dòng qua tụ lọc rất nhỏ, nên gộp hai cuộn thành L = 1,5 mH để thiết kế."

**Slide 6 – Hàm truyền đối tượng**
👉 Cột trái, rồi cột phải.
🗣 "Phương trình dòng đã tuyến tính theo i_s và m nên vòng dòng không cần tuyến tính hóa; đối tượng là 1/(Ls + r_L), thêm trễ số 1,5T_s. Vòng áp là phương trình năng lượng phi tuyến nên phải tuyến tính hóa, được khâu tích phân 176,8/s."

---

## 3. Cấu trúc điều khiển, tổng hợp bộ điều chỉnh

**Slide 7 – Cấu trúc điều khiển hai mạch vòng** ⭐
👉 Đi theo mũi tên từ u_dc* sang phải.
🗣 "Vòng ngoài: PI áp cho biên độ dòng đặt I_m*. SOGI-PLL lấy góc pha lưới, nhân với I_m* được dòng đặt sin đồng pha. Vòng trong: dòng i_s đo bằng cảm biến dòng đặt ngay sau nguồn lưới, trước L_g, tức dòng phía lưới; bộ PR cộng khử hài bậc 3, 5, 7 ra u_s*, chia cho u_dc được m, đưa vào PWM đơn cực."

**Slide 8 – Chức năng các khối**
🗣 "Bảng này tóm tắt chức năng từng khối; đáng chú ý là PI áp giới hạn ±20 A, phần âm dùng cho chế độ nghịch lưu."

**Slide 9 – Tổng hợp bộ điều chỉnh dòng điện PR** ⭐
👉 Các bước bên phải, rồi khối khử hài.
🗣 "Dùng phương pháp tần số cắt – dự trữ pha, có tính trễ 1,5T_s. Theo hướng dẫn của thầy, chọn f_c = 500 Hz, khoảng một phần mười tần số cộng hưởng, PM 60°, được K_pr = 4,49, K_ir = 710. Thêm khâu cộng hưởng bậc 3, 5, 7 với K_ir chia k: 237, 142, 101."

**Slide 10 – Kiểm tra mạch vòng dòng điện** ⭐
👉 Đường xanh, rồi đường cam.
🗣 "Đường xanh là mô hình thiết kế: cắt đúng 500 Hz, PM 60°. Đường cam là vòng thực với LCL đầy đủ và khử hài: cắt 548 Hz, PM 48°, GM 11,9 dB. Đỉnh cộng hưởng 4,8 kHz đã được damping dập dưới −10 dB, nên hệ vẫn ổn định."

**Slide 11 – Tổng hợp bộ điều chỉnh điện áp PI**
👉 Bảng, ô đỏ và dòng xanh.
🗣 "Tính PI bằng gán cực. Tăng f_n thì nhanh hơn nhưng gợn 100 Hz qua K_p làm hài bậc 3 tăng; ở 6 Hz đã vượt 4%. Nhóm chọn 4,5 Hz: K_p 0,226, K_i 4,52. Bảng tính với vòng dòng lý tưởng nên cắt 7 Hz; trên Bode có vòng dòng thực, cắt 6,85 Hz, PM 64,9°."

**Slide 12 – Vòng khóa pha SOGI-PLL**
🗣 "SOGI tạo hai tín hiệu trực giao, PI của PLL chọn 20 Hz, xác lập khoảng 45 ms."

**Slide 13 – Bảng tổng hợp tham số** *(bấm qua)*
🗣 "Đây là bảng tổng hợp tham số dùng cho mô phỏng."

---

## 4. Mô phỏng, kiểm chứng

**Slide 14 – Mô hình mạch lực**
🗣 "Mạch lực dựng bằng Specialized Power Systems, bộ lọc LCL đúng giá trị thiết kế, tải là nguồn dòng; giá trị −5 A dùng cho nghịch lưu."

**Slide 15 – Mô hình bộ điều khiển** *(bấm qua)*
🗣 "Bộ điều khiển liên tục đúng cấu trúc ở Phần 3."

**Slide 16 – Kịch bản và tiêu chí đánh giá** ⭐
👉 Bảng kịch bản, rồi mục Tiêu chí.
🗣 "Tải nhảy 50 lên 100% ở 0,6 s và về lại ở 1,0 s. Theo yêu cầu của thầy, thêm kịch bản nghịch lưu: ở 1,3 s phía DC trả 2 kW về lưới. Lưới xét 220 V; ở đầy tải cho lưới nhảy ±10% và tần số lệch ±1%; thêm lưới méo 7,1%. Sóng hài đánh giá theo IEEE 1547: TDD dưới 5% và giới hạn từng bậc."

**Slide 17 – Kết quả toàn cảnh**
🗣 "u_dc tăng lên 400 V sau khi cho phép PWM, dòng lưới sin đồng pha, PLL khóa 50 Hz sau khoảng 60 ms."

**Slide 18 – Nhảy tải 50% ↔ 100%** ⭐
👉 Đồ thị trên, vùng 0,6 s và 1,0 s.
🗣 "Tăng tải: u_dc sụt 17,1 V; giảm tải: vọt 17,6 V, đều dưới 5%, về ±1% sau khoảng 120 ms, không dao động. Dòng vẫn sin trong suốt quá độ."

**Slide 19 – Xác lập 100% tải**
👉 Phổ hài bên phải.
🗣 "Mọi bậc hài nằm dưới đường giới hạn IEEE 1547; chỉ bậc 3 đáng kể do gợn 100 Hz. PF 0,9989, TDD 3,38%."

**Slide 20 – Lưới ±10%: đồ thị**
👉 Đồ thị trái, rồi hình zoom bên phải.
🗣 "Tải giữ 100%, chỉ lưới nhảy 220 lên 242 rồi xuống 198 V. u_dc lệch tối đa 7,7 V, về ±1% sau 79 ms; I_m* tự đổi theo điện áp lưới, dòng vẫn sin, đồng pha."

**Slide 21 – Lưới ±10%: số liệu**
👉 Bảng.
🗣 "Ở cả ba mức 220, 242 và 198 V: V_dc 400 V, PF trên 0,998, TDD khoảng 3,3%."

**Slide 22 – Tần số lưới ±1%**
👉 Đồ thị tần số dưới cùng, rồi hình zoom bên phải.
🗣 "Kịch bản bổ sung: ở đầy tải, tần số lưới nhảy từ 50 lên 50,5 Hz rồi xuống 49,5 Hz. PLL bám tần số mới sau khoảng 40 ms; u_dc lệch dưới 0,2 V, dòng vẫn sin, đồng pha. PF trên 0,998, TDD dưới 3,5%: dải cộng hưởng 1% của PR đủ rộng, không cần chỉnh theo tần số."

**Slide 23 – Lưới có hài bậc 3, 5, 7** ⭐
👉 Đồ thị trái, rồi phổ hài bên phải.
🗣 "Áp lưới méo 7,1% nhưng dòng vẫn gần sin, đồng pha. Nhờ ba khâu khử hài bậc 3, 5, 7 đi kèm PR, bậc 5 và 7 dưới 0,7%, chỉ còn bậc 3 khoảng 3,2% do gợn u_dc; TDD 3,37%, mọi bậc dưới giới hạn IEEE 1547."

**Slide 24 – Chế độ nghịch lưu** ⭐
👉 Đồ thị trên cùng, rồi hai đồ thị dưới.
🗣 "Tại 1,3 s dòng tải đổi dấu. u_dc vọt 58,2 V rồi về ±1% sau 217 ms. Dòng lưới đảo ngược pha với áp lưới: trả 1988 W về lưới, PF −0,999, TDD 3,23%. Cùng một cấu trúc điều khiển, bộ biến đổi làm việc được hai chiều."

**Slide 25 – Tổng kết Phần 4**
🗣 "Mọi yêu cầu đều đạt. Hạn chế còn lại là hài bậc 3 khoảng 3,2% do gợn u_dc, và vọt áp 14,6% khi đảo chiều công suất."

---

## 5. Thiết kế điều khiển số

**Slide 26 – Lựa chọn vi điều khiển**
🗣 "Nhóm chọn TMS320F28379D: có FPU, ADC 12 bit đồng bộ với ePWM; 50 µs tương đương 10 000 chu kỳ lệnh, đủ cho toàn bộ thuật toán."

**Slide 27 – Cấu trúc điều khiển số** ⭐
👉 Ba ký hiệu ADC, khối ePWM, khung xanh lá.
🗣 "Theo góp ý của thầy, sơ đồ cấu trúc điều khiển ở slide 7 được ghép với cầu H, phần chạy trong DSP đóng khung xanh. Dòng i_s đo phía lưới, trước L_g, đúng như mô hình mô phỏng. Ba kênh ADC 12 bit, mã từ 0 đến 4095, lấy mẫu tại đáy bộ đếm; ePWM 20 kHz, TBPRD 2500. Có hai chu kỳ trích mẫu: ngắt dòng T_s = 50 µs, và vòng áp T_v = 1 ms."

**Slide 28 – Giản đồ thời gian** ⭐
👉 Mũi tên đỏ, khoảng T_d.
🗣 "Lấy mẫu ở đáy bộ đếm nên đọc đúng dòng trung bình. Giá trị m tính xong chỉ có hiệu lực ở chu kỳ sau, nên trễ tổng 1,5T_s = 75 µs, đúng trễ đã dùng khi thiết kế PR."

**Slide 29 – Mạch đo, ADC, chuẩn hóa** *(bấm qua)*
🗣 "Tín hiệu đo chuẩn hóa theo 20 A, 450 V và 500 V; bước lượng tử dòng chỉ 0,08%."

**Slide 30 – Gián đoạn hóa Tustin**
🗣 "Dùng Tustin vì giữ ổn định và độ tắt dần của khâu cộng hưởng. Tỉ số lấy mẫu trên tần số đều lớn hơn 10: vòng dòng 40, vòng áp 146."

**Slide 31 – PI điện áp số**
🗣 "PI áp dạng gia số với T_v = 1 ms, có chống bão hòa ±20 A; hệ số chuẩn hóa 5,654 và 0,1131."

**Slide 32 – PR số**
🗣 "PR và ba khâu khử hài thành các biquad song song. Đỉnh cộng hưởng dời không quá 0,35 Hz, nằm trong dải ±0,5 Hz, nên không cần hiệu chỉnh trước."

**Slide 33 – SOGI-PLL số** *(bấm qua)*
🗣 "SOGI thành hai biquad, vẫn trực giao đúng tại 50 Hz."

**Slide 34 – Hệ số và PWM** *(bấm qua)*
🗣 "Bảng hệ số đã chuẩn hóa, sẵn sàng nạp vào chương trình."

**Slide 35 – Kiểm tra ổn định bản số** ⭐
👉 Bode, rồi bảng.
🗣 "Bode số gồm PR Tustin, trễ z⁻¹ và LCL đầy đủ rời rạc ZOH: cắt 547 Hz, PM 48,1°, gần như trùng bản liên tục 48,0°. Cực kín lớn nhất 0,996, hệ ổn định. Vòng áp ở 1 ms còn PM 63,7°."

**Slide 36 – Mô hình mô phỏng số** *(bấm qua)*
🗣 "Theo góp ý của thầy, mô hình số chạy theo từng chu kỳ: khối dòng kích mỗi 50 µs, khối áp mỗi 1 ms, ADC lượng tử 12 bit."

**Slide 37 – Chất lượng dòng: số và liên tục** ⭐
👉 Hai phổ hài, rồi bảng.
🗣 "Cột cam là liên tục, cột xanh là số. Lưới 220 V: TDD 3,38 và 3,33%. Lưới méo: 3,37 và 3,58%. Mọi bậc đều dưới giới hạn IEEE 1547."

**Slide 38 – Đáp ứng động: số và liên tục**
🗣 "Đường số đè lên đường liên tục: nhảy tải sụt 17,2 V, về sau 119 ms; nghịch lưu vọt 58,4 V, về sau 214 ms."

**Slide 39 – Khởi động không giật** ⭐
👉 Đồ thị trên, phần Giải pháp, đồ thị dưới.
🗣 "Khi bật PWM, PR bắt đầu từ 0 nên dòng vọt 37,3 A. Nhóm nạp trước trạng thái PR bằng −e_n lấy từ SOGI, để u_s* bằng áp lưới ngay từ mẫu đầu. Dòng lớn nhất còn 11,4 A, dưới giới hạn 20 A."

---

## 6. Kết luận

**Slide 40 – Kết quả đạt được và hướng phát triển**
🗣 "Tóm lại, nhóm đã thiết kế PR dòng 500 Hz có khử hài, PI áp và SOGI-PLL; mô phỏng với LCL đầy đủ đạt V_dc 400 V, PF 0,999, TDD 3,38% theo IEEE 1547, và làm việc được hai chiều. Bản số 50 µs và 1 ms cho kết quả trùng bản liên tục. Hướng phát triển: lọc Notch 100 Hz cho hài bậc 3, xét thời gian chết và thử trên DSP thật. Em xin cảm ơn thầy đã lắng nghe."

---

## Nếu thầy hỏi

Dùng slide phụ lục (41–46) và lời nói đầy đủ trong **Kich_ban_toan_bo_chi_tiet.md**:

| Câu hỏi có thể gặp | Trả lời ngắn | Slide |
|---|---|---|
| Vì sao PM thực chỉ 48°? | Thiết kế 60° trên mô hình L; LCL đầy đủ và khử hài làm giảm, vẫn ổn định, GM 11,9 dB | 10 |
| Tần số lưới lệch thì sao? | PLL bám sau ≈ 40 ms; dải cộng hưởng PR 1% ω1 đủ rộng: ±1% vẫn PF ≥ 0,998, TDD ≤ 3,48% | 22 |
| Vì sao còn hài bậc 3? | Gợn 100 Hz của u_dc qua K_p nằm sẵn trong dòng đặt; giảm bằng Notch 100 Hz | 11, 43 |
| Tính L_i, C_f, L_g thế nào? | Theo 5 bước Filter Design – PELAB | 46 |
| Chương trình ngắt? | Ngắt ADC 50 µs + ngắt CPU timer 1 ms | 44 |
| Hàm truyền vòng áp? | Cân bằng năng lượng trên tụ, tuyến tính hóa quanh V_dc | 42 |
