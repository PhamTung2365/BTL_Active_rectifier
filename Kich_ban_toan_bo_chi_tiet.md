# Kịch bản thuyết trình toàn bộ – bản v7 (theo góp ý của giảng viên)

*Theo file **Active Rectifier_v7.pptx**, **47 slide** (slide 41–46 là tài liệu tham khảo và phụ lục). Mỗi slide gồm: **👉** = chỉ vào chỗ nào trên slide; **🗣** = lời nói. Đây là bản đầy đủ để tra khi thầy hỏi sâu; ghi chú (notes) trong pptx là bản 15 phút (`Kich_ban_toan_bo_15phut.md`), slide 41–47 giữ notes đầy đủ như dưới đây. ⭐ = slide quan trọng; *(có thể bỏ)* = bỏ khi thiếu thời gian.*

*Thời gian ước tính với tốc độ ~140 từ/phút, cộng 5 s chuyển slide.*

| Phần | Slide | Đầy đủ | Rút gọn |
|---|---|---|---|
| Mở đầu | 1–2 | 0:37 | 0:37 |
| 1. Bài toán thiết kế | 3–4 | 2:30 | 2:30 |
| 2. Mô hình hóa | 5–6 | 1:55 | 1:55 |
| 3. Cấu trúc điều khiển, tổng hợp bộ điều chỉnh | 7–13 | 6:18 | 5:50 |
| 4. Mô phỏng, kiểm chứng | 14–25 | 11:25 | 11:25 |
| 5. Thiết kế điều khiển số | 26–39 | 11:39 | 9:09 |
| 6. Kết luận | 40 | 1:16 | 1:16 |
| **Tổng** | | **35:40** | **32:42** |

**Các góp ý của thầy đã xử lý (để trả lời nhanh nếu thầy hỏi):**

| Góp ý | Xử lý | Slide |
|---|---|---|
| 1. Lọc LCL: thiết kế điều khiển trên mô hình L, mô phỏng với LCL đầy đủ | Thiết kế LCL theo Filter Design; PR thiết kế với L = 1,5 mH, kiểm tra Bode với LCL | 4, 5, 10, 14 |
| 2. Vẽ lại cấu trúc điều khiển số theo sơ đồ slide 7 + cầu H, ghi rõ ngoại vi, chu kỳ trích mẫu | Khung DSP, ADC 12 bit, ePWM 20 kHz / TBPRD = 2500, Ts = 50 µs, Tv = 1 ms | 27 |
| 3. Mô phỏng số theo từng chu kỳ | Hai khối kích sườn: ngắt ADC mỗi Ts, vòng áp mỗi Tv | 36 |
| 4. Vòng dòng không tuyến tính hóa, không dùng dấu ngã | Phương trình dòng đã tuyến tính theo i_s và m | 6 |
| 5. Đánh giá theo IEEE 1547 | Tiêu chí từng bậc hài + TDD, phổ hài so với giới hạn | 16, 19, 37 |
| 6. Rút gọn trình bày thông số | Gộp thành 1 bảng; chi tiết ở phụ lục F, G | 4, 45, 46 |
| 7. Thêm kịch bản nghịch lưu | Đảo chiều dòng tải, trả 2 kW về lưới | 24, 38 |

---

## Mở đầu

**Slide 1 – Tiêu đề**
🗣 "Em chào thầy. Em xin đại diện nhóm 26 trình bày đề tài Thiết kế hệ thống điều khiển chỉnh lưu tích cực một pha."

**Slide 2 – Outline**
🗣 "Bài trình bày gồm 6 phần: bài toán thiết kế, mô hình hóa, cấu trúc điều khiển và tổng hợp bộ điều chỉnh, mô phỏng kiểm chứng, thiết kế điều khiển số, và cuối cùng là kết luận."

---

## 1. Bài toán thiết kế

**Slide 3 – Yêu cầu thiết kế**
👉 Sơ đồ bên phải, rồi bảng bên trái.
🗣 "Đây là sơ đồ mạch lực: lưới e_n nối qua bộ lọc LCL gồm cuộn L_g phía lưới, tụ C_f nối tiếp điện trở damping R_d, và cuộn L_i phía cầu H; cầu H gồm 4 IGBT S1 đến S4; phía một chiều có tụ C_dc, và tải được mô hình bằng nguồn dòng i_t. Thông số: lưới 220 V ± 10%, 50 Hz ± 1%, công suất 2 kVA, điện áp ra 400 V, tần số đóng cắt 20 kHz. Các phần tử thụ động do nhóm tự tính: bộ lọc LCL 1 mH, 0,5 mH, 3,3 μF, 3,3 Ω và tụ DC 2200 μF — cách tính ở slide sau. Yêu cầu đầu ra: V_dc ổn định 400 V; dòng lưới hình sin, đồng pha với áp lưới, PF ≈ 1, THD < 5%; bám được tần số lưới."

**Slide 4 – Tính toán thông số mạch lực và bộ lọc LCL**
👉 Bảng, từ trên xuống.
🗣 "Theo góp ý của thầy, phần tính thông số được gom vào một bảng; công thức chi tiết để ở phụ lục F và G. Chọn f_s = 20 kHz, điều chế đơn cực nên hài đóng cắt nằm ở 40 kHz. Dòng lưới định mức 9,09 A, đỉnh 12,86 A; lớn nhất 14,28 A ở lưới 198 V. Tụ DC chọn theo gợn áp 100 Hz không quá 2%: cần ít nhất 1989 μF, chọn 2200 μF. Bộ lọc LCL theo tài liệu Filter Design của PELAB: L_i theo đập mạch dòng 20%, được 1 mH; C_f theo công suất phản kháng 2,5%, được 3,3 μF; L_g để hài 2f_s phía lưới còn 1%, được 0,5 mH; điện trở damping 3,3 Ω. Kiểm tra: tần số cộng hưởng 4,8 kHz nằm giữa 10f_n và f_s/2; hệ số điều chế lớn nhất 0,853 < 1 ở lưới 242 V."
👉 Dòng đỏ bên phải.
🗣 "Bộ điều khiển dòng thiết kế trên mô hình lọc L với L = 1,5 mH, tần số cắt 500 Hz, nhỏ hơn khoảng 10 lần tần số cộng hưởng; khi mô phỏng dùng LCL đầy đủ."

---

## 2. Mô hình hóa

**Slide 5 – Mô hình trung bình tổng quát**
👉 Hai phương trình bên trái.
🗣 "Lấy trung bình trong một chu kỳ đóng cắt, ta có mô hình trung bình gồm hai phương trình: phương trình thứ nhất cho dòng i_s, phương trình thứ hai cho điện áp v_dc trên tụ. Hai phương trình liên hệ với nhau qua hệ số điều chế m, nằm trong khoảng −1 đến 1."
👉 Phần rút gọn LCL.
🗣 "Theo hướng dẫn của thầy, mô hình để thiết kế điều khiển dùng lọc L. Vì tần số cắt vòng dòng 500 Hz nhỏ hơn nhiều tần số cộng hưởng 4,8 kHz, dòng qua tụ C_f rất nhỏ, dòng phía cầu gần bằng dòng lưới, nên gộp hai cuộn cảm: L = L_i + L_g = 1,5 mH, r_L = 0,1 Ω. Mạch LCL đầy đủ chỉ dùng khi mô phỏng."

**Slide 6 – Hàm truyền đối tượng**
👉 Cột trái, rồi cột phải.
🗣 "Với mạch vòng dòng: coi v_dc gần như không đổi, e_n là nhiễu được bộ PR khử ở 50 Hz. Khi đó phương trình dòng đã là tuyến tính theo i_s và m, nên không cần tuyến tính hóa quanh điểm làm việc. Sau khi chuẩn hóa m = u_s*/v_dc, đối tượng chỉ còn là 1/(Ls + r_L) với L = 1,5 mH. Thêm trễ số T_d = 1,5Ts = 75 µs để dùng cho thiết kế. Với mạch vòng áp: phương trình năng lượng trên tụ là phi tuyến, nên vẫn phải tuyến tính hóa; coi tải là nhiễu và mạch vòng dòng xấp xỉ bằng 1. Đối tượng là một khâu tích phân, G_v = 176,8/s."

---

## 3. Cấu trúc điều khiển, tổng hợp bộ điều chỉnh

**Slide 7 – Cấu trúc điều khiển hai mạch vòng** ⭐
👉 Đi theo mũi tên từ u_dc* ở góc dưới trái sang phải.
🗣 "Đây là cấu trúc điều khiển hai mạch vòng theo bài giảng, mạch lực đã có bộ lọc LCL. Vòng ngoài: so sánh u_dc* với u_dc đo được, bộ PI điện áp cho ra biên độ dòng đặt I_m*. Khối SOGI-PLL lấy điện áp lưới e_n, cho ra sin θ. Nhân I_m* với sin θ được dòng đặt i_s* hình sin, đồng pha với lưới. Vòng trong: dòng i_s đo bằng cảm biến dòng đặt ngay sau nguồn lưới, trước L_g – tức dòng phía lưới, đúng như mô hình mô phỏng; e_n và u_dc đo bằng hai cảm biến áp. Bộ PR dòng, có thêm các khâu khử hài bậc 3, 5, 7, cho ra điện áp đặt u_s*. Chia cho u_dc được hệ số điều chế m, đưa vào khối PWM để tạo xung S1 đến S4."

**Slide 8 – Chức năng các khối trong cấu trúc điều khiển**
*(Lướt từng dòng của bảng)*
🗣 "Bảng tóm tắt chức năng từng khối. PI áp: đối tượng là khâu tích phân, tính bằng gán cực; đầu ra giới hạn ±20 A, giá trị âm ứng với chế độ nghịch lưu. SOGI-PLL: tạo điện áp trực giao, cho góc pha để PF ≈ 1. PR dòng: khuếch đại rất lớn tại tần số lưới nên bám dòng sin 50 Hz; thêm các khâu cộng hưởng ở bậc 3, 5, 7 với hệ số K_ir/k để khử hài của điện áp lưới. Khối chia: tách vòng dòng khỏi biến động của u_dc. PWM đơn cực: hệ số khuếch đại bằng 1, sóng hài nằm quanh 2f_s."

**Slide 9 – Tổng hợp bộ điều chỉnh dòng điện PR** ⭐
👉 Công thức G_PR bên trái.
🗣 "Bộ PR gồm khâu tỉ lệ K_pr và khâu cộng hưởng. ω1 = 100π rad/s là tần số lưới; ω_PRc = π rad/s, tức 1% của ω1, ứng với dao động ±1% của tần số lưới. Đối tượng là mô hình lọc L có tính trễ T_d."
👉 Các bước bên phải.
🗣 "Nhóm dùng phương pháp ω_c – PM. Theo hướng dẫn của thầy, tần số cắt chọn nhỏ hơn nhiều tần số cộng hưởng LCL: f_c = 500 Hz, khoảng f_res/10, PM = 60°. Từ điều kiện biên độ và pha tại ω_c, với ω_c ≫ ω1 thì phần thực của PR bằng K_pr. Tính được A_c = −17,72°, K_pr = 4,49 và K_ir = 710."
👉 Bộ khử hài phía dưới bên trái.
🗣 "Theo công thức PR mở rộng thầy cho, nhóm cộng thêm các khâu cộng hưởng ở bậc 3, 5, 7 với K_ir,k = K_ir/k, tức 237, 142 và 101. Chỉ giữ các bậc nằm dưới tần số cắt để không làm mất ổn định vòng dòng."

**Slide 10 – Kiểm tra mạch vòng dòng điện** ⭐
👉 Đường xanh.
🗣 "Đường xanh là vòng hở dùng để thiết kế: PR với mô hình lọc L và trễ 1,5Ts; cắt 0 dB đúng 500 Hz, PM = 60°, GM = 16,6 dB."
👉 Đường cam.
🗣 "Đường cam là vòng hở thực: PR cộng bộ khử hài, với mạch LCL đầy đủ. Ba đỉnh ở 150, 250, 350 Hz là các khâu khử hài; tại 50 Hz biên độ khoảng 63 dB nên dòng bám được dòng đặt hình sin."
👉 Chấm xanh lá và vạch đỏ.
🗣 "Tần số cắt dịch nhẹ lên 548 Hz, PM còn 48°, GM 11,9 dB tại 2,9 kHz. Cộng hưởng LCL ở 4,8 kHz đã được điện trở damping dập, nằm dưới −10 dB, nên hệ vẫn ổn định với dự trữ đủ lớn."

**Slide 11 – Tổng hợp bộ điều chỉnh điện áp PI**
👉 Công thức gán cực.
🗣 "So hàm truyền kín vòng áp với dạng chuẩn bậc hai, ta có K_p, K_i theo ξ và ω_n,v, với K_g = E/(2CV_dc)."
👉 Dòng "Chọn ω_n,v".
🗣 "Gợn 100 Hz của u_dc, 7,2 V đỉnh-đỉnh, đi qua K_p sẽ sinh hài bậc 3 trong dòng, H3 ≈ K_p·ΔV_pp/(4Î_s)."
👉 Bảng, đọc từ trên xuống.
🗣 "Khi f_n tăng từ 3 lên 6 Hz thì K_p và f_c tăng, đáp ứng nhanh hơn, nhưng H3 cũng tăng từ 2,1% lên 4,2%. PM luôn 65° vì chỉ phụ thuộc ξ."
👉 Ô đỏ 6 Hz, rồi dòng xanh 4,5 Hz.
🗣 "Ở 6 Hz, H3 = 4,2% đã vượt 4%. Nhóm chọn 4,5 Hz: K_p = 0,226, K_i = 4,52, H3 = 3,2%. Bảng tính với vòng dòng lý tưởng, bằng 1, nên f_c = 7,0 Hz; khi tính cả vòng dòng thực và trễ như trên Bode thì f_c = 6,85 Hz."
👉 Bode bên phải – chấm xanh lá.
🗣 "Bode vòng áp hở, có tính vòng dòng (LCL + khử hài) và trễ: biên độ cắt 0 dB tại 6,85 Hz, PM = 64,9°."
👉 Vạch đỏ ở 803 Hz.
🗣 "Pha cắt −180° tại 803 Hz, GM = 43,5 dB."
👉 Dòng "Chọn" dưới Bode.
🗣 "Vậy chọn ξ = 0,707, f_n = 4,5 Hz, được K_p = 0,226 và K_i = 4,52."

**Slide 12 – Vòng khóa pha SOGI-PLL (bài giảng tr. 28–29)**
👉 Khung SOGI bên trái, khối PI PLL bên phải.
🗣 "Khâu SOGI tạo từ e_n hai tín hiệu trực giao e_nα và e_nβ, với k = √2. Chuyển sang hệ dq, thành phần q đưa vào bộ PI, cộng tần số danh định ω_ref rồi tích phân ra góc θ. PI của PLL chọn ξ = 0,71, f_n = 20 Hz, được K_p = 178,4, K_i = 15 791, thời gian xác lập khoảng 45 ms."

**Slide 13 – Bảng tổng hợp tham số bộ điều khiển** *(có thể bỏ)*
*(Lướt bảng)*
🗣 "Đây là bảng tổng hợp toàn bộ tham số dùng cho mô phỏng: PR K_pr = 4,49, K_ir = 710; khử hài bậc 3, 5, 7 với K_ir/k = 237, 142, 101; PI áp 0,226 và 4,52, giới hạn ±20 A; SOGI k = √2; PLL 178,4 và 15 791; trễ số 75 µs."

---

## 4. Mô phỏng, kiểm chứng

**Slide 14 – Mô hình mô phỏng – mạch lực (Specialized Power Systems)**
🗣 "Mạch lực dựng bằng thư viện Specialized Power Systems."
👉 Hình mạch lực, từ trái sang phải.
🗣 "Nguồn lưới e_n, đo dòng lưới i_s, cuộn L_g, nhánh tụ lọc C_f nối tiếp điện trở dập R_d, cuộn L_i, cầu H, tụ C_dc và tải nguồn dòng i_t. Tải điều khiển bởi các khối bước Load up, Load down và Load rev cho kịch bản nghịch lưu."
👉 Bảng.
🗣 "Cầu H dùng khối Universal Bridge, 2 nhánh IGBT/diode, R_on = 1 mΩ, V_f = 0. Bộ lọc LCL đúng giá trị đã thiết kế ở slide 4 và phụ lục G: L_i = 1 mH, L_g = 0,5 mH, C_f = 3,3 µF nối tiếp R_d = 3,3 Ω. Tụ C = 2200 µF lý tưởng. Tải là nguồn dòng 2,5 A ↔ 5 A; giá trị −5 A là chế độ nghịch lưu. powergui rời rạc, bước tính 0,25 µs."

**Slide 15 – Mô hình mô phỏng – bộ điều khiển**
*(Có thể bỏ nếu thiếu thời gian)*
👉 Mục Tổ chức mô hình.
🗣 "Mô hình chia ba khối H-Bridge, AC_DC CONTROLLER và RESULT, nối với nhau bằng Goto/From."
👉 Vctrl → Cctrl → Unipolar PWM.
🗣 "Đúng cấu trúc bài giảng: PI áp, nhân sin θ, PR dòng cộng ba khâu khử hài bậc 3, 5, 7 ra u_s*, chia cho u_dc rồi đưa vào PWM đơn cực 20 kHz. Các khâu ở dạng hàm truyền theo s, không có trễ số."
👉 Hai dòng in nghiêng.
🗣 "Khối Notch và đường e_n có trong mô hình nhưng đang tắt. Phần 5 thay khối này bằng bộ điều khiển số Tustin."

**Slide 16 – Kịch bản mô phỏng và tiêu chí đánh giá** ⭐
👉 Bảng trên.
🗣 "Trước 0,6 s hệ xác lập ở 50% tải. Tại 0,6 s tải tăng lên 100%, tức 2 kW; tại 1,0 s giảm lại 50%. Kịch bản 4 thêm theo yêu cầu của thầy: tại 1,3 s dòng tải đổi dấu từ 2,5 A sang −5 A, phía DC trả 2 kW về lưới, bộ biến đổi chuyển sang nghịch lưu."
👉 Bảng kịch bản lưới.
🗣 "Lưới định mức 220 V; kịch bản 2 giữ 100% tải, chỉ cho lưới nhảy 220 → 242 → 198 V, tức ±10%; lưới có hài bậc 3, 5, 7 với 5%, 4%, 3%, THD áp 7,1%; nghịch lưu; và kịch bản 5: tần số lưới lệch ±1% ở đầy tải."
👉 Mục Tiêu chí.
🗣 "Đánh giá sóng hài theo IEEE 1547: FFT 5 chu kỳ, tính theo dòng định mức 12,86 A. TDD dưới 5%; từng bậc dưới 11 không quá 4%, bậc 11 đến 17 không quá 2%, 17 đến 23 là 1,5%, 23 đến 35 là 0,6%, từ 35 trở lên 0,3%. Đáp ứng động: độ sụt, vọt của u_dc và thời gian về ±1%; thêm PF và góc lệch pha."

**Slide 17 – Kết quả – toàn cảnh (lưới 220 V)**
👉 Đồ thị 1 – u_dc (xanh) và u_dc* (đỏ).
🗣 "Trước 0,1 s cầu chạy như chỉnh lưu diode, u_dc khoảng 297 V. Tại 0,1 s cho phép PWM, u_dc* tăng dốc lên 400 V. Tại 0,6 s tăng tải, u_dc sụt rồi về 400 V; tại 1,0 s giảm tải, u_dc vọt rồi về lại."
👉 Đồ thị 2 – i_s (xanh) và e_n/20 (đỏ).
🗣 "Dòng i_s hình sin, đồng pha với áp lưới; biên độ gấp đôi trong khoảng 0,6–1,0 s khi đầy tải."
👉 Đồ thị 3 – I_m*.
🗣 "Biên độ dòng đặt khoảng 6 A ở 50% tải, khoảng 13 A ở 100% tải; có dao động nhỏ 100 Hz theo gợn u_dc."
👉 Đồ thị 4 – tần số PLL.
🗣 "PLL khóa 50 Hz sau khoảng 60 ms và giữ ổn định suốt quá trình nhảy tải."
👉 Cột chữ bên phải.
🗣 "Nhảy tải 50 → 100%: sụt 17,1 V, về ±1% sau 120 ms. 100 → 50%: vọt 17,6 V, về ±1% sau 119 ms. Gợn u_dc 7,3 V đỉnh-đỉnh ở đầy tải."

**Slide 18 – Kết quả – nhảy tải 50% ↔ 100% (lưới 220 V)** ⭐
👉 Đồ thị trên – vùng 0,6 s.
🗣 "Tại 0,6 s tải tăng 50 → 100%: u_dc sụt 17,1 V, tức 4,3%, rồi quay về dải ±1% (hai đường chấm) sau 120 ms."
👉 Đồ thị trên – vùng 1,0 s.
🗣 "Tại 1,0 s tải giảm 100 → 50%: u_dc vọt 17,6 V, tức 4,4%, về ±1% sau 119 ms. Không có dao động."
👉 Đồ thị dưới.
🗣 "I_m* màu đỏ tăng từ khoảng 6,3 lên 12,7 A rồi giảm lại; dòng i_s màu xanh đổi biên độ theo mà vẫn giữ dạng sin trong suốt quá độ."
👉 Bảng và các dòng chữ.
🗣 "Sụt và vọt đều dưới 5%, về 400 V sau khoảng 0,12 s, phù hợp thiết kế ξ = 0,707, f_n = 4,5 Hz, f_c ≈ 6,85 Hz."

**Slide 19 – Kết quả – xác lập 100% tải (lưới 220 V)**
👉 Đồ thị trái trên.
🗣 "Ở xác lập 100% tải, dòng i_s màu xanh hình sin, gần như trùng dòng đặt i_s* và đồng pha với e_n/20 màu đỏ."
👉 Đồ thị trái dưới.
🗣 "u_dc dao động quanh 400 V với gợn 100 Hz, khoảng 7,3 V đỉnh-đỉnh."
👉 Phổ hài bên phải.
🗣 "Cột xanh lá là 50% tải, xanh dương là 100% tải, đường đỏ là giới hạn từng bậc của IEEE 1547. Chỉ có hài bậc 3 đáng kể, do gợn 100 Hz của u_dc qua bộ PI áp; các bậc khác gần 0, kể cả vùng cộng hưởng LCL."
👉 Bảng.
🗣 "50% tải: PF 0,9988, lệch pha 1,78°, TDD 1,79%. 100% tải: PF 0,9989, THD 3,36%, TDD 3,38%. Cả hai đều đạt IEEE 1547."

**Slide 20 – Kết quả – điện áp lưới thay đổi ±10% (220 → 242 → 198 V, 100% tải)**
👉 Đồ thị trái.
🗣 "Tải giữ 100%, chỉ điện áp lưới thay đổi: 220 V, lên 242 V tại 0,5 s, xuống 198 V tại 0,9 s. u_dc vẫn bám 400 V; I_m* tự giảm khi lưới tăng và tăng khi lưới giảm."
👉 Đồ thị phải.
🗣 "Dòng i_s bám i_s* sau khoảng một chu kỳ, luôn đồng pha với e_n."
👉 Cột chữ dưới hình zoom.
🗣 "Lên 242 V, u_dc vọt 4,2 V; xuống 198 V, u_dc sụt 7,7 V, tức 1,9%; V_dc giữ 400 V trên cả dải lưới ±10%."

**Slide 21 – Kết quả – điện áp lưới ±10%: số liệu xác lập và quá độ (100% tải)**
👉 Cột Biên độ i_s, PF, TDD.
🗣 "Biên độ dòng theo Î_s = 2P/E: 12,9 A ở 220 V, 11,8 A ở 242 V, 14,4 A ở 198 V. PF 0,9989, 0,9987 và 0,9992; TDD 3,34%, 3,28% và 3,26%, đều dưới 5%."
👉 Hai cột cuối.
🗣 "Lên 242 V, u_dc vọt 4,2 V, về ±1% sau 14 ms; xuống 198 V, u_dc sụt 7,7 V, tức 1,9%, về ±1% sau 79 ms."
👉 Mục Nhận xét.
🗣 "Ngay khi nhảy áp, biên độ dòng đặt chưa kịp đổi nên công suất lấy từ lưới, P = E·I_m*/2, đổi theo E: lưới tăng 10% thì thừa công suất, u_dc vọt; lưới giảm 18%, từ 242 xuống 198 V, thì thiếu nhiều hơn nên u_dc sụt sâu hơn. Bộ PI áp chỉnh I_m* từ 12,5 xuống 11,3 rồi lên 14 A, đỉnh 15,25 A, vẫn dưới giới hạn 20 A."

**Slide 22 – Kết quả – tần số lưới thay đổi ±1% (50 → 50,5 → 49,5 Hz)**
👉 Đồ thị tần số dưới cùng bên trái.
🗣 "Kịch bản bổ sung: ở 100% tải, tần số lưới nhảy từ 50 lên 50,5 Hz tại 0,5 s, rồi xuống 49,5 Hz tại 0,9 s, pha liên tục. Bộ điều khiển giữ nguyên, PR và các khâu khử hài vẫn đặt ở 50 Hz. Đường tím là tần số PLL: bám tần số mới sau khoảng 40 ms; còn gợn khoảng ±0,15 Hz vì khâu SOGI đặt cố định ở 50 Hz, nhưng giá trị trung bình đúng bằng tần số lưới."
👉 Hình zoom bên phải.
🗣 "Quanh thời điểm nhảy tần số, dòng i_s vẫn hình sin, bám dòng đặt và đồng pha với áp lưới; u_dc lệch dưới 0,2 V."
👉 Cột chữ bên phải.
🗣 "Xác lập: 50 Hz PF 0,9989, TDD 3,34%; 50,5 Hz PF 0,9982, TDD 3,48%; 49,5 Hz PF 0,9994, TDD 3,29%. PF thay đổi nhẹ vì độ lợi PR lệch khỏi đỉnh cộng hưởng, nhưng dải cộng hưởng ω_rc = π rad/s, tức 1% của ω1, đủ rộng nên vẫn đạt IEEE 1547 mà không cần chỉnh tần số cho PR."

**Slide 23 – Lưới có sóng hài bậc 3, 5, 7 (THD áp 7,1%) – hiệu quả bộ khử hài** ⭐
👉 Đồ thị trái.
🗣 "Lưới méo, THD áp 7,1%: e_n/20 màu đỏ bị méo, nhưng dòng i_s vẫn gần sin và đồng pha."
👉 Phổ hài bên phải: cột xanh lá 50% tải, cột xanh lam 100% tải.
🗣 "Bộ điều khiển thiết kế gồm PR và ba khâu khử hài bậc 3, 5, 7 với K_ir/k. Với lọc LCL, tần số cắt vòng dòng chỉ 500 Hz nên riêng PR không đủ khuếch đại ở 150–350 Hz; các khâu khử hài bù đúng các bậc này. Kết quả: bậc 5 và 7 dưới 0,7%, chỉ còn bậc 3 khoảng 3,2% do gợn u_dc, mọi bậc dưới đường giới hạn IEEE 1547."
👉 Bảng.
🗣 "Với bộ khử hài: 50% tải TDD 2,05%, 100% tải TDD 3,37%, H3/H5/H7 = 3,19/0,47/0,66%. Cả hai mức tải đều đạt IEEE 1547."

**Slide 24 – Kết quả – chế độ nghịch lưu: đảo chiều dòng tải, trả 2 kW về lưới** ⭐
👉 Đồ thị trên cùng.
🗣 "Kịch bản 4, theo yêu cầu của thầy: tại 1,3 s dòng tải phía DC đổi dấu từ 2,5 A sang −5 A, tức phía DC bơm 2 kW vào. u_dc vọt lên 58,2 V, khoảng 14,6%, sau 42 ms, rồi về dải ±1% sau 217 ms."
👉 Đồ thị I_m*.
🗣 "Bộ PI áp đảo dấu biên độ dòng đặt; I_m* chạm giới hạn −20 A rồi về khoảng −12,8 A."
👉 Hai đồ thị dưới.
🗣 "Trước khi đảo chiều, dòng i_s đồng pha với e_n: chỉnh lưu 50% tải. Sau khi đảo chiều, i_s ngược pha với e_n, biên độ khoảng 12,8 A: bộ biến đổi trả gần 2 kW về lưới, P = −1988 W, PF = −0,999, TDD 3,23%, vẫn đạt IEEE 1547. Vọt áp lớn hơn khi nhảy tải vì bước công suất ở đây là 3 kW, từ +1 kW sang −2 kW, và I_m* bị giới hạn ±20 A. Kết luận: cùng một cấu trúc điều khiển, bộ biến đổi làm việc được hai chiều."

**Slide 25 – Tổng kết Phần 4 – đối chiếu yêu cầu thiết kế**
👉 Bảng, đọc từng dòng.
🗣 "V_dc ổn định 400,0 V, gợn 7,3 V, tức 1,8%. PF 0,9989, lệch pha 1,8°. THD 3,36%, TDD 3,38%, từng bậc trong giới hạn IEEE 1547. Nhảy tải 50 ↔ 100%: sụt 17,1 V, vọt 17,6 V, về ±1% sau 0,12 s. Lưới nhảy 220 → 242 → 198 V: V_dc 400 V, PF ≥ 0,9987, TDD 3,26–3,34%, u_dc lệch tối đa 7,7 V. Lưới méo: nhờ khử hài 3, 5, 7, TDD 3,37%, đạt. Nghịch lưu: trả 1988 W về lưới, PF −0,999, TDD 3,23%, đạt. Tần số lưới ±1%: PLL bám sau khoảng 40 ms, PF ≥ 0,998, TDD ≤ 3,48%, đạt."
👉 Hai dòng dưới bảng.
🗣 "Hạn chế còn lại là hài bậc 3 khoảng 3,2% do gợn 100 Hz của u_dc, nằm sẵn trong dòng đặt nên bộ khử hài không loại được; và vọt áp 14,6% khi đảo chiều công suất."

---

## 5. Thiết kế điều khiển số

**Slide 26 – Lựa chọn vi điều khiển: TMS320F28379D (TI C2000)**
👉 Bảng, rồi phần Cơ sở lựa chọn.
🗣 "Phần 5 đưa thuật toán xuống vi điều khiển. Nhóm chọn TMS320F28379D của TI: 200 MHz, có FPU để tính số thực trực tiếp, ADC 12 bit đồng bộ với ePWM để lấy mẫu đúng đáy sóng mang. Một chu kỳ ngắt 50 µs tương đương 10 000 chu kỳ lệnh, đủ cho SOGI-PLL, PR dòng và ba khâu khử hài; vòng áp chạy riêng mỗi 1 ms nên gần như không tốn thời gian ngắt."

**Slide 27 – Cấu trúc điều khiển số** ⭐
👉 Phần mạch lực phía trên.
🗣 "Theo góp ý của thầy, sơ đồ cấu trúc điều khiển ở slide 7 được ghép với cầu H và bộ lọc LCL; phần chạy trong DSP đóng khung xanh."
👉 Ba ký hiệu ADC.
🗣 "Ba đại lượng đo là dòng lưới i_s, đo bằng cảm biến dòng ngay sau nguồn lưới, trước L_g, đúng như mô hình mô phỏng; áp lưới e_n và áp một chiều u_dc. Mỗi kênh qua ADC 12 bit, cho mã từ 0 đến 4095 – cách quy đổi ở slide 29; ePWM phát lệnh bắt đầu chuyển đổi tại đáy bộ đếm, CTR = 0."
👉 Khối ePWM.
🗣 "ePWM1 và ePWM2 chạy 20 kHz, đếm lên–xuống với TBPRD = 2500; giá trị so sánh ghi vào thanh ghi đệm, có hiệu lực ở chu kỳ sau."
👉 Dòng chữ dưới khung và khung xanh lá.
🗣 "Có hai chu kỳ trích mẫu. Ngắt ADC mỗi T_s = 50 µs chạy SOGI-PLL, PR dòng với khử hài, khối chia và ghi CMPA. Vòng áp, khung xanh lá, chạy mỗi T_v = 1 ms, tức 20 chu kỳ T_s, theo CPU timer; I_m* được giữ nguyên giữa hai lần cập nhật. Vòng áp có tần số cắt 6,85 Hz nên tần số lấy mẫu 1 kHz vẫn lớn gấp khoảng 146 lần."

**Slide 28 – Giản đồ thời gian: lấy mẫu – tính toán – cập nhật PWM** ⭐
👉 Mũi tên đỏ từ ô "tính m_k" tới CMPA; khoảng T_d ở dưới.
🗣 "Mỗi chu kỳ T_s: tại đáy bộ đếm, ADC lấy mẫu dòng i_s(k), nên đọc đúng dòng trung bình, không dính gợn đóng cắt. Ngắt tính m_k, ghi vào thanh ghi đệm, và chỉ có hiệu lực ở chu kỳ sau – như mũi tên đỏ. Vì vậy trễ tổng là 1 chu kỳ tính toán cộng nửa chu kỳ PWM, T_d = 1,5T_s = 75 µs, đúng trễ đã dùng khi thiết kế PR ở Phần 3. Vòng áp không nằm trong mỗi ngắt: cứ 20 chu kỳ T_s, tức T_v = 1 ms, mới cập nhật I_m* một lần."

**Slide 29 – Mạch đo, ADC và chuẩn hóa tín hiệu đo** *(có thể bỏ)*
👉 Chuỗi khối trên cùng với số màu xanh.
🗣 "Ví dụ với dòng đỉnh định mức 12,86 A: qua mạch đo thành 2,464 V, ADC cho mã 3365, chuẩn hóa thành 0,643 pu. Giá trị cơ sở lấy lớn hơn giá trị lớn nhất khi làm việc: 20 A, 450 V và 500 V. Một bước lượng tử dòng là 9,8 mA, chỉ 0,08% dòng định mức."

**Slide 30 – Gián đoạn hóa bằng phương pháp Tustin (Digital PE tr. 6–7)**
👉 Công thức hình thang.
🗣 "Nhóm dùng Tustin, tức xấp xỉ tích phân hình thang. Tustin ánh xạ nửa trái mặt phẳng s vào trong đường tròn đơn vị, nên bộ liên tục ổn định thì bản số cũng ổn định, và khâu cộng hưởng giữ nguyên độ tắt dần."
👉 Bảng fs/f.
🗣 "Điều kiện dùng là f_s/f > 10. Vòng dòng cắt ở 500 Hz cho tỉ số 40; khâu khử hài bậc 7 ở 350 Hz cho 57; vòng áp lấy mẫu 1 kHz, cắt ở 6,85 Hz, cho 146. Mọi tỉ số đều lớn hơn 10."
👉 Dòng cuối.
🗣 "Vì vậy PR, khử hài, SOGI và PLL dùng Tustin với T_s = 50 µs, còn PI áp dùng Tustin với T_v = 1 ms."

**Slide 31 – Bộ điều chỉnh PI điện áp số (Tustin) và chuẩn hóa**
👉 Phương trình sai phân bên trái.
🗣 "PI áp ở dạng gia số sau khi thay Tustin, nhưng chu kỳ lấy mẫu là T_v = 1 ms chứ không phải T_s. Hàm truyền số G_PI(z) = (0,228422 − 0,223899 z⁻¹)/(1 − z⁻¹)."
👉 Phần Chọn T_v.
🗣 "Vòng áp cắt ở 6,85 Hz nên lấy mẫu 1 kHz vẫn gấp 146 lần; Bode số cho PM 63,7°, so với 64,9° ở bản liên tục."
👉 Chống bão hòa.
🗣 "I_m* giới hạn trong ±20 A, giá trị âm ứng với nghịch lưu, rồi lưu giá trị đã giới hạn để tích phân không tăng mãi."
👉 Bên phải.
🗣 "Chuẩn hóa theo 500 V và 20 A: heso_P = 5,654, heso_I = K_i·T_v·U_dc,b/I_b = 0,1131. Giữa hai lần cập nhật, I_m* được giữ nguyên trong 20 lần ngắt dòng."

**Slide 32 – Bộ điều chỉnh PR số (Tustin)**
👉 Biquad bên trái.
🗣 "PR sau Tustin thành một khâu biquad, b0 = 0,1115, a1 = −1,9994, a2 = 0,9997, với K_r = 2K_ir·ω_PRc = 4461."
👉 Méo tần số bên phải.
🗣 "Đỉnh cộng hưởng chỉ dời từ 50 Hz về 49,999 Hz, rất nhỏ so với dải ±0,5 Hz, và khuếch đại tại 50 Hz là 714, bằng bản liên tục, nên không cần hiệu chỉnh trước."
👉 Phần khử hài phía dưới.
🗣 "Ba khâu khử hài bậc 3, 5, 7 có cùng dạng biquad, hệ số K_ir/k, cộng song song vào đầu ra PR. Tần số càng cao thì méo Tustin càng lớn, nhưng bậc 7 cũng chỉ dời từ 350 về 349,65 Hz, vẫn nằm trong dải ±0,5 Hz, nên cũng không cần hiệu chỉnh."

**Slide 33 – SOGI-PLL số (Tustin)** *(có thể bỏ)*
👉 D(z), Q(z) bên trái; các phương trình PLL bên phải.
🗣 "SOGI thành hai biquad D và Q. Tại 50 Hz, D lệch −0,002° và Q lệch −90,002°, nên hai tín hiệu trực giao đúng. Pha của SOGI chính là pha của dòng đặt. PLL tính theo đơn vị tương đối: sai lệch pha qua PI ra tần số f, tích phân Tustin ra góc θ; sin, cos lấy bằng bộ TMU."

**Slide 34 – Hệ số bộ điều chỉnh sau chuẩn hóa và khâu PWM (Digital PE tr. 43–46)** *(có thể bỏ)*
*(Có thể bỏ nếu thiếu thời gian)*
🗣 "Bảng hệ số đã chuẩn hóa, sẵn sàng nạp vào chương trình. PI áp: 5,654 và 0,1131 với T_v = 1 ms. PR: tử số đã nhân I_b/U_b, mẫu số giữ nguyên. Ba khâu khử hài chỉ khác b0. ePWM đếm lên–xuống, TBPRD = 2500; ví dụ m = 0,778 thì CMPA = 2222, CMPB = 278. Độ phân giải 1/2500, tức khoảng 0,32 V phía xoay chiều."

**Slide 35 – Kiểm tra ổn định của bản số** ⭐
👉 Bode bên trái.
🗣 "Đây là Bode vòng dòng của bản số: bộ PR và khử hài đã rời rạc Tustin, nhân trễ tính toán z⁻¹ và đối tượng LCL đầy đủ rời rạc bằng ZOH."
👉 Bảng.
🗣 "Vòng dòng liên tục với LCL và khử hài: 548 Hz, PM 48,0°, GM 11,9 dB. Bản số: 547 Hz, PM 48,1°, GM 12,3 dB — gần như trùng. Cực vòng kín lớn nhất có môđun 0,996, nhỏ hơn 1, nên hệ ổn định. Vòng áp với PI Tustin T_v = 1 ms: 6,85 Hz, PM 63,7°, GM 35,2 dB; so với liên tục 64,9°, chỉ giảm khoảng 1° do lấy mẫu chậm hơn. PLL: 31,2 Hz, PM 65,1°."
👉 Dòng chữ dưới bảng.
🗣 "Bản số khớp bản liên tục, nên giả thiết trễ 1,5T_s khi thiết kế ở Phần 3 là đúng."

**Slide 36 – Mô hình mô phỏng bộ điều khiển số (AR_digital.slx)** *(có thể bỏ)*
👉 Chuỗi ADC bên trái.
🗣 "Mỗi kênh đo qua khối lấy mẫu, hệ số, offset 2048, lượng tử 12 bit và giới hạn 0–4095, giống ADC thật."
👉 Hai khối ở giữa.
🗣 "Bộ điều khiển chia hai khối kích sườn: khối trên là ngắt dòng, kích mỗi 50 µs bởi SOC tại CTR = 0, chạy SOGI-PLL, PR và khử hài; khối dưới là vòng áp, kích mỗi 1 ms bởi CPU timer. Cả hai viết bằng float32 theo đơn vị tương đối."
👉 Khối 1/z và ePWM.
🗣 "Thanh ghi so sánh nạp chậm một chu kỳ, rồi vào ePWM 16 bit. Mạch lực LCL và các kịch bản giữ như Phần 4. Riêng bản số có thêm nạp trước trạng thái PR khi khởi động, trình bày ở cuối phần này."

**Slide 37 – Kết quả: số và liên tục – chất lượng dòng lưới (100% tải)** ⭐
👉 Phổ bên trái – lưới 220 V.
🗣 "Cột cam là bộ điều khiển liên tục, cột xanh là bộ điều khiển số. Hài chủ yếu là bậc 3, hai cột gần bằng nhau; TDD 3,38% và 3,33%."
👉 Phổ bên phải – lưới méo.
🗣 "Có thêm bậc 5 và 7 nhưng đã được khâu khử hài nén dưới 1%; TDD 3,37% và 3,58%. Mọi cột đều dưới đường giới hạn IEEE 1547."
👉 Bảng.
🗣 "Lưới 220 V: H3 3,19% và 3,14%, lệch pha 1,78° và 1,75°, PF đều 0,9989. Lưới méo: H3/H5/H7 = 3,19/0,47/0,66% so với 3,00/0,55/0,86%, PF 0,9970 và 0,9965."
👉 Hai dòng chữ.
🗣 "Bản số gần như bằng bản liên tục; khác biệt là vài hài bậc cao, 11 đến 21, dưới 0,9%, do lấy mẫu và trễ. H3 vẫn do gợn 100 Hz qua PI áp."

**Slide 38 – Kết quả: số và liên tục – đáp ứng động (lưới 220 V)**
👉 Bảng.
🗣 "Nhảy tải 50→100%: sụt 17,1 V ở bản liên tục và 17,2 V ở bản số, về ±1% sau 120 và 119 ms. Vọt áp khi giảm tải đều 17,6 V. Khi đảo chiều 3 kW sang nghịch lưu: vọt 58,2 V và 58,4 V, về ±1% sau 217 và 214 ms."
👉 Đồ thị.
🗣 "Đường số màu xanh đè lên đường liên tục màu cam ở cả hai lần nhảy tải."
👉 Dòng chữ.
🗣 "Đáp ứng động trùng vì vòng áp 6,85 Hz và vòng dòng 500 Hz đều rất nhỏ so với 20 kHz; PI áp chỉ lấy mẫu mỗi 1 ms nhưng vẫn cho kết quả như liên tục."

**Slide 39 – Khởi động không giật: nạp trước trạng thái bộ PR (chỉ ở bản số)** ⭐
👉 Đồ thị trên.
🗣 "Khi cho phép PWM ở 0,1 s, bộ PR bắt đầu từ trạng thái 0 nên điện áp đặt u_s* gần bằng 0, trong khi áp lưới đang khoảng 311 V. Hiệu điện áp đặt lên bộ lọc làm dòng vọt tới 37,3 A."
👉 Phần Giải pháp.
🗣 "Bộ PR là một bộ dao động; ở mẫu đầu tiên nhóm nạp hai biến trạng thái của biquad sao cho dao động tự do của nó bằng −e_n, lấy từ đầu ra v′ của SOGI ở mẫu k và k−1. Nhờ vậy u_s* bằng e_n ngay từ mẫu đầu."
👉 Đồ thị dưới.
🗣 "Dòng lớn nhất còn 11,4 A, dưới giới hạn 20 A, và bám dòng đặt sau khoảng một chu kỳ. Kỹ thuật này chỉ dùng ở bản số, vì trên DSP ta truy cập trực tiếp được trạng thái của bộ điều khiển."

---

## 6. Kết luận

**Slide 40 – Kết quả đạt được và hướng phát triển**
👉 Bảng, từng dòng.
🗣 "Tóm lại, nhóm đã xây dựng mô hình trung bình và hàm truyền hai mạch vòng; bộ dòng thiết kế trên mô hình lọc L và kiểm tra với LCL đầy đủ. Bộ điều chỉnh: PR dòng cắt 500 Hz, PM 60° có tính trễ, thêm khử hài bậc 3, 5, 7; PI áp gán cực f_n 4,5 Hz, cắt 6,85 Hz; SOGI-PLL 20 Hz. Mô phỏng liên tục: V_dc 400 V, PF 0,999, TDD 3,38%, từng bậc đạt IEEE 1547; nhảy tải lệch dưới 5%; lưới méo TDD 3,37%; chế độ nghịch lưu trả gần 2 kW về lưới. Điều khiển số: vòng dòng 50 µs, vòng áp 1 ms; kết quả trùng bản liên tục, và khởi động không giật nhờ nạp trước PR."
👉 Phần Hạn chế.
🗣 "Hài bậc 3 khoảng 3,2% do gợn 100 Hz của u_dc nằm sẵn trong dòng đặt; có thể thêm lọc Notch 100 Hz. Hướng phát triển: xét thời gian chết, sai lệch tham số, và kiểm chứng trên DSP thật."

---

## Tài liệu tham khảo, phụ lục (chỉ nói nếu thầy hỏi)

**Slide 41 – Tài liệu tham khảo**
🗣 "Các slide sau là tài liệu tham khảo và phụ lục: A – hàm truyền vòng áp; B, C – gợn 100 Hz và hài bậc 3; E – giả mã hai chương trình ngắt; F, G – tính toán thông số mạch lực và bộ lọc LCL. Em xin phép trình bày khi thầy cần."

**Slide 42 – A. Hàm truyền đối tượng mạch vòng điện áp**
*(Chỉ nói nếu thầy hỏi)*
🗣 "Từ cân bằng năng lượng trên tụ, lấy trung bình e_n·i_s = E·I/2, tuyến tính hóa quanh V_dc, coi tải là nhiễu thì được G_v = E/(2CV_dc·s). Tải là nguồn dòng nên G_v không đổi theo mức tải; nếu tải điện trở thì có thêm cực ở 1,8 Hz và PM tăng lên 79°."

**Slide 43 – B, C. Một số biến đổi bổ sung**
*(Chỉ nói nếu thầy hỏi)*
🗣 "Gợn u_dc tần số 100 Hz, ΔV_pp = P/(ωCV_dc). Gợn này qua K_p làm dòng đặt có thành phần cos 2ωt; nhân với sin ωt sinh ra hài bậc 3, khoảng 3,2% dòng định mức."

**Slide 44 – E. Chương trình ngắt trên DSP (giả mã C)**
*(Chỉ nói nếu thầy hỏi)*
🗣 "Có hai ngắt. Ngắt ADC chạy mỗi 50 µs: đọc ADC và chuẩn hóa, chạy SOGI-PLL, nạp trước PR ở mẫu đầu tiên, tính PR và ba khâu khử hài, chia u_dc rồi ghi giá trị so sánh cho ePWM. Ngắt CPU timer chạy mỗi 1 ms: PI điện áp, cập nhật I_m* dùng cho 20 lần ngắt dòng tiếp theo."

**Slide 45 – F. Tính toán thông số mạch lực**
*(Phụ lục – chỉ nói nếu thầy hỏi)*
🗣 "Slide này kiểm tra thông số mạch lực theo bốn ý. Thứ nhất, dòng điện: dòng lưới định mức 9,09 A; lớn nhất là khi lưới thấp 198 V, biên độ dòng 14,28 A. Dòng tải 5 A. Thứ hai, tần số đóng cắt 20 kHz, điều chế đơn cực: với L_i = 1 mH, gợn dòng phía cầu là 2,5 A, khoảng 19%, nhưng nằm ở 40 kHz và bộ lọc LCL chặn lại, phía lưới chỉ còn khoảng 1%. Thứ ba, tụ DC: muốn gợn áp 100 Hz không quá 2% thì C_dc phải lớn hơn 1989 μF, nhóm chọn 2200 μF, gợn 7,23 V, khoảng 1,8%. Thứ tư, hệ số điều chế lớn nhất khi lưới 242 V: m = 0,853 < 1, nên cầu H luôn tạo đủ điện áp, không bị quá điều chế."

**Slide 46 – G. Thiết kế bộ lọc LCL (tài liệu Filter Design – PELAB)**
*(Phụ lục – chỉ nói nếu thầy hỏi)*
👉 Sơ đồ bên phải.
🗣 "Theo nhận xét của thầy, nhóm thay cuộn cảm L bằng bộ lọc LCL: cuộn L_i phía cầu H, tụ C_f nối tiếp điện trở damping R_d, và cuộn L_g phía lưới. Dòng đo để điều khiển là dòng lưới i_s."
👉 Cột trái.
🗣 "Tính theo 5 bước của tài liệu Filter Design. Bước 0 tính giá trị cơ bản Z_b, C_b, L_b. Bước 1: chọn đập mạch dòng 20%; điều chế đơn cực nên công thức có hệ số 8, được L_i = 1 mH. Bước 2: tụ lọc lấy 2,5% C_b, được 3,3 μF. Bước 3: muốn sóng hài đóng cắt ở 40 kHz qua lưới chỉ còn 1%, giải ra r = 0,489, L_g = 0,5 mH."
👉 Cột phải.
🗣 "Bước 4: tần số cộng hưởng 4,8 kHz, nằm giữa 10f_n và f_s/2, tổng điện cảm 1,5 mH nhỏ hơn 10% L_b. Bước 5: điện trở damping bằng 1/3 dung kháng tại cộng hưởng, chọn 3,3 Ω."
👉 Dòng đỏ.
🗣 "Theo hướng dẫn của thầy, bộ điều khiển dòng thiết kế trên mô hình lọc L với L = L_i + L_g = 1,5 mH, tần số cắt 500 Hz, nhỏ hơn khoảng 10 lần tần số cộng hưởng; khi mô phỏng thì dùng mạch LCL đầy đủ."

**Slide 47 – Thank you**
🗣 "Em xin cảm ơn thầy đã lắng nghe, mong nhận được góp ý của thầy."

---
