# Kịch bản thuyết trình 15–20 phút – bản v8

*Theo file **Active Rectifier_v8.pptx** (47 slide). Trình bày slide 1–40; slide 41–47 là tài liệu tham khảo và phụ lục, chỉ mở khi thầy hỏi. Mỗi slide gồm: **👉** = chỉ vào chỗ nào trên slide; **🗣** = lời nói. ⭐ = slide quan trọng, nói đủ; *(có thể bỏ)* = nói một câu hoặc bỏ qua khi bị hụt giờ.*

*Bản này dài hơn bản 15 phút (`Kich_ban_toan_bo_15phut.md`): mỗi slide chính có thêm **lý do** (vì sao chọn như vậy), không chỉ đọc số. Bản đầy đủ để tra khi thầy hỏi sâu: `Kich_ban_toan_bo_chi_tiet.md`.*

## Thời gian

Ước tính với tốc độ ~140 từ/phút, cộng 5 s chuyển slide. Khi nói thật thường chậm hơn ước tính 1–2 phút (chỉ hình, dừng thở), nên bản đủ sẽ rơi vào khoảng **18–19 phút**.

| Phần | Slide | Đủ | Bỏ các slide *(có thể bỏ)* |
|---|---|---|---|
| Mở đầu | 1–2 | 0:32 | 0:32 |
| 1. Bài toán thiết kế | 3–4 | 1:51 | 1:51 |
| 2. Mô hình hóa | 5–6 | 1:01 | 1:01 |
| 3. Cấu trúc điều khiển, tổng hợp bộ điều chỉnh | 7–13 | 3:10 | 2:46 |
| 4. Mô phỏng, kiểm chứng | 14–25 | 4:54 | 4:08 |
| 5. Thiết kế điều khiển số | 26–39 | 5:03 | 4:13 |
| 6. Kết luận | 40 | 0:48 | 0:48 |
| **Tổng** | | **≈ 17:20** | **≈ 15:20** |

Slide *(có thể bỏ)*: 8, 13, 15, 17, 22, 29, 33, 34, 36.

**Mốc kiểm tra giờ** (nhìn đồng hồ khi chuyển sang slide; tính theo bản đủ):

| Bắt đầu slide | Nên ở khoảng |
|---|---|
| 7 – Cấu trúc điều khiển | 3:30 |
| 14 – Mô hình mô phỏng | 6:40 |
| 26 – Vi điều khiển | 11:30 |
| 40 – Kết luận | 16:30 |

Nếu chậm hơn mốc khoảng 1 phút: bỏ các slide *(có thể bỏ)* ở phần kế tiếp. Nếu thầy chỉ cho 15 phút: bỏ tất cả slide *(có thể bỏ)* ngay từ đầu.

---

## Mở đầu

**Slide 1 – Tiêu đề**
🗣 "Em chào thầy. Em xin đại diện nhóm 26 trình bày đề tài Thiết kế hệ thống điều khiển chỉnh lưu tích cực một pha."

**Slide 2 – Outline**
🗣 "Bài gồm 6 phần: bài toán thiết kế, mô hình hóa, tổng hợp bộ điều chỉnh, mô phỏng kiểm chứng, điều khiển số và kết luận."

---

## 1. Bài toán thiết kế

**Slide 3 – Yêu cầu thiết kế** ⭐
👉 Sơ đồ mạch lực bên phải, từ trái sang phải.
🗣 "Mạch lực gồm lưới e_n, bộ lọc LCL – cuộn L_g, tụ C_f nối tiếp điện trở damping R_d, cuộn L_i – rồi cầu H bốn IGBT, tụ C_dc và tải nguồn dòng i_t."
👉 Bảng yêu cầu bên trái.
🗣 "Đề bài: lưới 220 V ± 10%, 50 Hz ± 1%, 2 kVA, đầu ra 400 V, đóng cắt 20 kHz. Hai yêu cầu dùng để chọn phần tử thụ động: đập mạch dòng không quá 20%, gợn áp một chiều không quá 2%. Đầu ra cần V_dc ổn định 400 V, dòng lưới sin, đồng pha, PF gần 1, THD dưới 5%."

**Slide 4 – Tính toán thông số mạch lực và bộ lọc LCL** ⭐
👉 Bảng, cột "Giá trị lựa chọn", từ trên xuống.
🗣 "Theo góp ý của thầy, thông số gom vào một bảng, chi tiết ở phụ lục F, G. Điều chế đơn cực vì THD nhỏ nhất: hài đóng cắt dời lên 40 kHz. Dòng đỉnh định mức 12,86 A, lớn nhất 14,28 A khi lưới 198 V. Tụ DC cần ít nhất 1989 μF để gợn dưới 2%, chọn 2200 μF. Bộ lọc LCL tính theo tài liệu Filter Design: L_i 1 mH theo đập mạch 20%, C_f 3,3 μF, L_g 0,5 mH để hài 40 kHz qua lưới còn 1%, R_d 3,3 Ω. Cộng hưởng 4,8 kHz, hệ số điều chế lớn nhất 0,853."
👉 Dòng đỏ bên phải.
🗣 "Bộ điều khiển dòng thiết kế trên mô hình lọc L 1,5 mH, cắt 500 Hz, khoảng một phần mười tần số cộng hưởng; mô phỏng dùng LCL đầy đủ."

---

## 2. Mô hình hóa

**Slide 5 – Mô hình trung bình tổng quát**
👉 Hai phương trình bên trái, rồi phần rút gọn LCL.
🗣 "Lấy trung bình trong một chu kỳ đóng cắt được hai phương trình, cho dòng i_s và áp v_dc, liên hệ qua hệ số điều chế m. Vì sao dùng được lọc L? Ở 500 Hz, xa cộng hưởng 4,8 kHz, dòng qua C_f rất nhỏ nên gộp hai cuộn: L = 1,5 mH, r_L = 0,1 Ω."

**Slide 6 – Hàm truyền đối tượng**
👉 Cột trái, rồi cột phải.
🗣 "Vòng dòng: phương trình dòng đã tuyến tính theo i_s và m nên không cần tuyến tính hóa; chuẩn hóa m = u_s*/v_dc, đối tượng là 1/(Ls + r_L), thêm trễ số 1,5T_s = 75 µs. Vòng áp: phương trình năng lượng trên tụ phi tuyến nên tuyến tính hóa quanh V_dc; đối tượng là khâu tích phân 176,8/s."

---

## 3. Cấu trúc điều khiển, tổng hợp bộ điều chỉnh

**Slide 7 – Cấu trúc điều khiển hai mạch vòng** ⭐
👉 Đi theo mũi tên từ u_dc* ở góc dưới trái sang phải.
🗣 "Vòng ngoài: PI áp cho biên độ dòng đặt I_m*. SOGI-PLL cho sin θ đồng pha lưới; nhân lại được dòng đặt i_s* hình sin, nhờ vậy PF gần 1. Vòng trong: dòng lưới đo trước L_g, qua PR có khử hài bậc 3, 5, 7, cho u_s*; chia cho u_dc được m đưa vào PWM. Khối chia giúp vòng dòng không phụ thuộc u_dc."

**Slide 8 – Chức năng các khối** *(có thể bỏ)*
🗣 "Bảng tóm tắt chức năng từng khối; lưu ý đầu ra PI áp giới hạn ±20 A, giá trị âm là nghịch lưu."

**Slide 9 – Tổng hợp bộ điều chỉnh dòng điện PR** ⭐
👉 Công thức G_PR bên trái.
🗣 "Vì sao dùng PR? Dòng đặt là sin 50 Hz; PI còn sai lệch, còn PR có khuếch đại rất lớn đúng tại 50 Hz. Chọn ω_rc bằng 1% ω1 để vẫn bám khi tần số lưới lệch ±1%."
👉 Các bước bên phải.
🗣 "Dùng phương pháp ω_c – PM trên mô hình L có trễ: f_c = 500 Hz, PM = 60°, được K_pr = 4,49, K_ir = 710."
👉 Bộ khử hài phía dưới.
🗣 "Thêm các khâu cộng hưởng bậc 3, 5, 7 với K_ir/k = 237, 142, 101; chỉ giữ các bậc dưới tần số cắt để không mất ổn định."

**Slide 10 – Kiểm tra mạch vòng dòng điện** ⭐
👉 Đường Bode, rồi bảng dự trữ.
🗣 "Vòng hở thực tế: PR cộng khử hài, LCL đầy đủ, trễ 1,5T_s. Tại 50 Hz biên độ 63 dB, ba đỉnh ở 150, 250, 350 Hz là khâu khử hài. Cắt 548 Hz, PM 48°, GM 11,9 dB. PM thấp hơn 60° không phải do LCL mà do ba khâu khử hài trừ khoảng 12° pha tại tần số cắt. 48° vẫn lớn hơn 45° nên đủ dự trữ ổn định."

**Slide 11 – Tổng hợp bộ điều chỉnh điện áp PI** ⭐
👉 Bảng, ô đỏ 6 Hz, dòng xanh 4,5 Hz.
🗣 "PI áp tổng hợp bằng gán cực. Chọn ω_n thế nào? Gợn 100 Hz của u_dc qua K_p tạo hài bậc 3: f_n càng lớn càng nhanh nhưng H3 càng lớn, ở 6 Hz là 4,2%, vượt 4%. Chọn ξ = 0,707, f_n = 4,5 Hz: K_p = 0,226, K_i = 4,52, H3 khoảng 3,2%."
👉 Bode bên phải.
🗣 "Bode vòng áp: cắt 6,85 Hz, PM 64,9°."

**Slide 12 – Vòng khóa pha SOGI-PLL**
🗣 "SOGI tạo hai tín hiệu trực giao, k = √2; thành phần q qua PI rồi tích phân ra góc θ. PI của PLL chọn f_n = 20 Hz, xác lập khoảng 45 ms."

**Slide 13 – Bảng tổng hợp tham số** *(có thể bỏ)*
🗣 "Đây là bảng tổng hợp tham số dùng cho mô phỏng."

---

## 4. Mô phỏng, kiểm chứng

**Slide 14 – Mô hình mô phỏng – mạch lực**
👉 Hình mạch lực, rồi bảng.
🗣 "Mạch lực dựng bằng Specialized Power Systems, dùng LCL đầy đủ chứ không phải mô hình L – đây chính là phép kiểm tra giả thiết thiết kế. Tải nguồn dòng 2,5 A, 5 A, và −5 A cho nghịch lưu."

**Slide 15 – Mô hình mô phỏng – bộ điều khiển** *(có thể bỏ)*
🗣 "Bộ điều khiển đúng cấu trúc slide 7, ở dạng liên tục."

**Slide 16 – Kịch bản mô phỏng và tiêu chí đánh giá** ⭐
👉 Bảng kịch bản, rồi mục Tiêu chí.
🗣 "Năm kịch bản: nhảy tải 50 ↔ 100%; lưới 220 → 242 → 198 V; lưới có hài 3, 5, 7; nghịch lưu theo yêu cầu của thầy; và tần số lưới ±1%. Sóng hài đánh giá theo IEEE 1547: TDD dưới 5%, từng bậc dưới 11 không quá 4%. Đáp ứng động đánh giá bằng sụt, vọt u_dc và thời gian về ±1%."

**Slide 17 – Kết quả – toàn cảnh** *(có thể bỏ)*
🗣 "Toàn cảnh: u_dc lên 400 V khi cho phép PWM, dòng sin đồng pha lưới, PLL khóa 50 Hz sau khoảng 60 ms."

**Slide 18 – Kết quả – nhảy tải 50% ↔ 100%** ⭐
👉 Đồ thị trên vùng 0,6 s và 1,0 s, rồi đồ thị dưới.
🗣 "Tăng tải: u_dc sụt 17,1 V, tức 4,3%, về ±1% sau 120 ms. Giảm tải: vọt 17,6 V, về sau 119 ms, không dao động. I_m* tăng từ 6,3 lên 12,7 A, dòng vẫn sin suốt quá độ."

**Slide 19 – Kết quả – xác lập 100% tải** ⭐
👉 Đồ thị trái, phổ hài, rồi bảng.
🗣 "Dòng trùng dòng đặt, đồng pha e_n; u_dc gợn 7,3 V, tức 1,8%. Trên phổ chỉ có hài bậc 3 đáng kể, do gợn u_dc qua PI áp như slide 11; không có hài ở vùng cộng hưởng LCL. PF 0,9989, TDD 3,38%, đạt IEEE 1547."

**Slide 20 – Kết quả – điện áp lưới ±10%**
👉 Đồ thị trái, rồi hình zoom.
🗣 "Đầy tải, lưới lên 242 V rồi xuống 198 V. u_dc vẫn giữ 400 V; I_m* tự giảm khi lưới tăng, tăng khi lưới giảm; dòng bám sau khoảng một chu kỳ, luôn đồng pha."

**Slide 21 – Điện áp lưới ±10%: số liệu**
👉 Bảng, rồi mục Nhận xét.
🗣 "PF trên 0,998, TDD 3,26 đến 3,34%. Vì sao xuống 198 V sụt sâu hơn? Lúc nhảy áp, I_m* chưa kịp đổi nên công suất đổi theo E; lên 242 V tăng 10%, u_dc vọt 4,2 V; xuống 198 V giảm 18%, sụt 7,7 V, tức 1,9%. I_m* đỉnh 15,25 A, dưới giới hạn 20 A."

**Slide 22 – Tần số lưới thay đổi ±1%** *(có thể bỏ)*
🗣 "Tần số lưới nhảy 50 → 50,5 → 49,5 Hz, PR giữ ở 50 Hz. PLL bám sau 40 ms; PF trên 0,998, TDD tối đa 3,48%, nhờ dải cộng hưởng 1% đã chọn."

**Slide 23 – Lưới có hài bậc 3, 5, 7 – hiệu quả bộ khử hài** ⭐
👉 Đồ thị trái, rồi phổ hài xanh lá, xanh lam.
🗣 "Áp lưới méo 7,1% nhưng dòng vẫn gần sin. Với LCL, tần số cắt chỉ khoảng 500 Hz nên riêng PR không đủ khuếch đại ở 150 đến 350 Hz; khâu khử hài bù đúng các bậc này: bậc 5 và 7 còn dưới 0,7%. TDD 3,37% ở đầy tải, mọi bậc dưới giới hạn."

**Slide 24 – Chế độ nghịch lưu** ⭐
👉 Đồ thị u_dc, I_m*, rồi hai đồ thị dòng.
🗣 "Tại 1,3 s dòng tải đổi từ 2,5 sang −5 A, phía một chiều bơm 2 kW vào. u_dc vọt 58,2 V, về ±1% sau 217 ms. PI áp đảo dấu I_m*, dòng chuyển sang ngược pha với e_n: trả 1988 W về lưới, PF −0,999, TDD 3,23%. Vọt lớn vì bước công suất 3 kW và I_m* chạm giới hạn. Vậy bộ biến đổi làm việc được hai chiều."

**Slide 25 – Tổng kết Phần 4**
👉 Bảng.
🗣 "Mọi yêu cầu đều đạt: V_dc 400 V, gợn 1,8%, PF 0,9989, TDD 3,38%, nhảy tải lệch dưới 5%, và cả năm kịch bản đạt IEEE 1547. Hạn chế: hài bậc 3 khoảng 3,2% do gợn u_dc, và vọt 14,6% khi đảo chiều."

---

## 5. Thiết kế điều khiển số

**Slide 26 – Lựa chọn vi điều khiển TMS320F28379D**
🗣 "Phần 5 đưa thuật toán xuống TMS320F28379D: 200 MHz, có FPU, ADC 12 bit đồng bộ với ePWM. Một chu kỳ ngắt 50 µs là 10 000 chu kỳ lệnh, thừa cho toàn bộ thuật toán."

**Slide 27 – Cấu trúc điều khiển số** ⭐
👉 Khung DSP, ba khối ADC, khối ePWM, khung xanh lá.
🗣 "Theo góp ý của thầy, sơ đồ slide 7 được ghép với cầu H và LCL, phần trong DSP đóng khung xanh. Đo i_s, e_n, u_dc qua ADC 12 bit; ePWM 20 kHz, đếm lên–xuống, TBPRD = 2500, kích ADC tại đáy bộ đếm. Ngắt ADC mỗi 50 µs chạy PLL, PR và khử hài. Vòng áp chỉ cắt 6,85 Hz nên chạy mỗi 1 ms theo CPU timer."

**Slide 28 – Giản đồ thời gian** ⭐
👉 Mũi tên đỏ và khoảng T_d.
🗣 "Lấy mẫu tại đáy bộ đếm nên đọc đúng dòng trung bình. m_k ghi vào thanh ghi đệm, có hiệu lực ở chu kỳ sau. Vì vậy trễ là một chu kỳ tính toán cộng nửa chu kỳ PWM, 1,5T_s = 75 µs – đúng trễ đã dùng khi thiết kế PR."

**Slide 29 – Mạch đo, ADC và chuẩn hóa** *(có thể bỏ)*
🗣 "Ví dụ dòng 12,86 A cho mã ADC 3365, chuẩn hóa thành 0,643 pu."

**Slide 30 – Gián đoạn hóa bằng phương pháp Tustin**
🗣 "Dùng Tustin vì bộ liên tục ổn định thì bản số cũng ổn định. Điều kiện f_s/f > 10 đều thỏa: vòng dòng 40 lần, khử hài bậc 7 khoảng 57 lần, vòng áp 146 lần."

**Slide 31 – PI điện áp số**
🗣 "PI áp Tustin với T_v = 1 ms; I_m* giới hạn ±20 A và lưu giá trị đã giới hạn để chống bão hòa tích phân. Giữa hai lần cập nhật, I_m* giữ nguyên trong 20 lần ngắt dòng."

**Slide 32 – PR số**
🗣 "PR sau Tustin là một khâu biquad. Méo tần số rất nhỏ: 50 Hz chỉ dời về 49,999 Hz, bậc 7 về 349,65 Hz, đều trong dải ±0,5 Hz nên không cần hiệu chỉnh. Ba khâu khử hài cùng dạng, cộng song song."

**Slide 33 – SOGI-PLL số** *(có thể bỏ)*
🗣 "SOGI thành hai biquad, vẫn lệch nhau đúng 90° tại 50 Hz."

**Slide 34 – Hệ số sau chuẩn hóa và khâu PWM** *(có thể bỏ)*
🗣 "Bảng hệ số đã chuẩn hóa; ví dụ m = 0,778 thì CMPA = 2222."

**Slide 35 – Kiểm tra ổn định của bản số** ⭐
👉 Bode, rồi bảng.
🗣 "Bode vòng dòng bản số: cắt 547 Hz, PM 48,1°, GM 12,3 dB, gần như trùng bản liên tục 548 Hz, 48°. Cực vòng kín lớn nhất 0,996, nhỏ hơn 1. Vòng áp lấy mẫu 1 ms còn PM 63,7°, chỉ giảm khoảng 1°. Vậy giả thiết trễ 1,5T_s là đúng."

**Slide 36 – Mô hình mô phỏng bộ điều khiển số** *(có thể bỏ)*
🗣 "Theo góp ý của thầy, mô phỏng số chạy theo từng chu kỳ: ngắt dòng mỗi 50 µs, vòng áp mỗi 1 ms, có lượng tử ADC 12 bit."

**Slide 37 – Số và liên tục – chất lượng dòng** ⭐
👉 Hai phổ, rồi bảng.
🗣 "Cột cam là liên tục, cột xanh là số. Lưới 220 V: TDD 3,38% và 3,33%; lưới méo: 3,37% và 3,58%. Mọi bậc dưới giới hạn IEEE 1547."

**Slide 38 – Số và liên tục – đáp ứng động**
🗣 "Đường số đè lên đường liên tục: sụt 17,1 và 17,2 V, đảo chiều vọt 58,2 và 58,4 V, vì cả hai vòng đều chậm hơn rất nhiều so với 20 kHz."

**Slide 39 – Khởi động không giật** ⭐
👉 Đồ thị trên, phần Giải pháp, đồ thị dưới.
🗣 "Lúc cho phép PWM, PR bắt đầu từ 0 nên u_s* gần 0 trong khi áp lưới khoảng 311 V; dòng vọt 37,3 A. Giải pháp: ở mẫu đầu tiên, nạp trạng thái của biquad PR sao cho đầu ra bằng ngay áp lưới, lấy từ SOGI. Dòng lớn nhất còn 11,4 A. Việc này làm được vì trên DSP ta truy cập trực tiếp trạng thái bộ điều khiển."

---

## 6. Kết luận

**Slide 40 – Kết quả đạt được và hướng phát triển** ⭐
👉 Bảng, rồi phần Hạn chế.
🗣 "Tóm lại, nhóm đã tính mạch lực và bộ lọc LCL; thiết kế PR dòng có khử hài trên mô hình L, kiểm tra với LCL, PM 48°; PI áp cắt 6,85 Hz; SOGI-PLL 20 Hz. Mô phỏng đạt V_dc 400 V, PF 0,999, TDD 3,38%, đạt IEEE 1547 ở cả năm kịch bản, kể cả nghịch lưu. Bản số trùng bản liên tục và khởi động không giật. Hướng phát triển: lọc Notch 100 Hz cho hài bậc 3, xét thời gian chết và thử trên DSP thật. Em xin cảm ơn thầy đã lắng nghe."

---

## Nếu thầy hỏi

Dùng slide phụ lục 41–46 và lời nói đầy đủ trong `Kich_ban_toan_bo_chi_tiet.md`.

| Câu hỏi có thể gặp | Trả lời ngắn | Slide |
|---|---|---|
| Vì sao PM thực chỉ 48°, không phải 60°? | 60° thiết kế cho riêng PR trên mô hình L. Riêng PR với LCL vẫn 60° (505 Hz) nên LCL không làm giảm PM. Ba khâu khử hài trừ khoảng 12° pha tại tần số cắt, ω_c dời 500 → 548 Hz nên trễ trừ thêm khoảng 1,3°. 48° > 45°, GM 11,9 dB, vẫn đủ. | 10 |
| Sao không thiết kế lại PR để vẫn được 60°? | Có thể tăng PM thiết kế hoặc giảm f_c, nhưng sẽ giảm khuếch đại ở 50 Hz và các bậc hài; 48° đã đủ, mô phỏng không dao động. | 10 |
| Vì sao f_c = 500 Hz? | Khoảng f_res/10 để mô hình L còn đúng và tránh cộng hưởng LCL; vẫn lớn gấp 10 lần tần số lưới. | 4, 9 |
| Vì sao chỉ khử bậc 3, 5, 7? | Là các bậc lớn nhất của lưới và nằm dưới ω_c; khâu cộng hưởng gần hoặc trên ω_c làm mất ổn định. | 9, 23 |
| Vì sao còn hài bậc 3? | Gợn 100 Hz của u_dc qua K_p nằm sẵn trong dòng đặt, khâu khử hài không phân biệt được; giảm bằng Notch 100 Hz hoặc giảm f_n vòng áp. | 11, 43 |
| Tần số lưới lệch thì sao? | PLL bám sau khoảng 40 ms; ω_rc = 1% ω1 đủ rộng: ±1% vẫn PF ≥ 0,998, TDD ≤ 3,48%. | 22 |
| Vì sao điều chế đơn cực? | Hài đóng cắt ở 2f_s = 40 kHz, THD nhỏ nhất, bộ lọc nhỏ hơn. | 4 |
| Tính L_i, C_f, L_g thế nào? | Theo 5 bước Filter Design – PELAB. | 46 |
| Vì sao vòng áp lấy mẫu 1 ms? | f_c vòng áp 6,85 Hz, 1 kHz vẫn gấp 146 lần; PM chỉ giảm từ 64,9° xuống 63,7°. | 27, 35 |
| Chương trình ngắt? | Ngắt ADC 50 µs + ngắt CPU timer 1 ms. | 44 |
| Hàm truyền vòng áp? | Cân bằng năng lượng trên tụ, tuyến tính hóa quanh V_dc. | 42 |

**Các góp ý của thầy đã xử lý:**

| Góp ý | Xử lý | Slide |
|---|---|---|
| 1. Lọc LCL: thiết kế trên mô hình L, mô phỏng với LCL đầy đủ | Thiết kế LCL theo Filter Design; PR thiết kế với L = 1,5 mH, kiểm tra Bode với LCL | 4, 5, 10, 14 |
| 2. Vẽ lại cấu trúc điều khiển số theo slide 7 + cầu H, ghi rõ ngoại vi, chu kỳ trích mẫu | Khung DSP, ADC 12 bit, ePWM 20 kHz / TBPRD = 2500, T_s = 50 µs, T_v = 1 ms | 27 |
| 3. Mô phỏng số theo từng chu kỳ | Hai khối kích sườn: ngắt ADC mỗi T_s, vòng áp mỗi T_v | 36 |
| 4. Vòng dòng không tuyến tính hóa, không dùng dấu ngã | Phương trình dòng đã tuyến tính theo i_s và m | 6 |
| 5. Đánh giá theo IEEE 1547 | Tiêu chí từng bậc hài + TDD, phổ hài so với giới hạn | 16, 19, 37 |
| 6. Rút gọn trình bày thông số | Gộp thành 1 bảng; chi tiết ở phụ lục F, G | 4, 45, 46 |
| 7. Thêm kịch bản nghịch lưu | Đảo chiều dòng tải, trả 2 kW về lưới | 24, 38 |

**Mẹo khi nói:**
- Mỗi slide ⭐ nói theo thứ tự: chỉ hình → nói kết quả → nói **vì sao**. Thầy thường hỏi "vì sao", nên câu "vì sao" đã có sẵn trong lời nói.
- Không đọc hết số trong bảng; chỉ đọc số đối chiếu với yêu cầu (400 V, PF, TDD < 5%, sụt/vọt < 5%).
- Khi chuyển phần, nói một câu nối: "Sau khi có mô hình, phần 3 là tổng hợp bộ điều chỉnh…", "Phần 4 kiểm tra các bộ điều chỉnh này trên mô hình có LCL đầy đủ…".
