# Kịch bản nói Phần 5 – bản ngắn (tổng duyệt, v7)

*Slide v7, slide 24–38. Khoảng 5–6 phút: mỗi slide 1–2 câu, nói ý chính rồi chuyển. ⭐ = slide quan trọng.*

| Slide | Nói gì |
|---|---|
| 24 – Chọn vi điều khiển | Phần 5 kiểm tra hệ còn đạt không khi đưa xuống DSP. Chọn TMS320F28379D: FPU float32, ADC đồng bộ ePWM, đủ tính trong 50 µs. |
| 25 – Cấu trúc số ⭐ | Theo góp ý của thầy: sơ đồ slide 7 ghép cầu H, khung DSP. ADC 12 bit (0–4095) trên i_s (phía lưới, qua L_g), e_n, u_dc, kích tại CTR = 0; ePWM 20 kHz, TBPRD = 2500. Hai chu kỳ: **Ts = 50 µs** (PLL, PR + khử hài), **Tv = 1 ms** (PI áp). |
| 26 – Giản đồ thời gian ⭐ | Lấy mẫu ở đáy bộ đếm nên không dính gợn. Trễ Td = 1,5Ts = 75 µs, **đã tính sẵn khi thiết kế PR**. Vòng áp cập nhật mỗi 20Ts. |
| 27 – Mạch đo, chuẩn hóa | Cơ sở Ib = 20 A, Ub = 450 V, Udc,b = 500 V; bước lượng tử dòng 0,08% định mức. |
| 28 – Tustin ⭐ | Tustin giữ ổn định và độ tắt dần khâu cộng hưởng. fs/f: vòng dòng 40, khử hài bậc 7 là 57, vòng áp (fv = 1 kHz) 146 – đều > 10. |
| 29 – PI áp số | PI gia số với **Tv = 1 ms**: G_PI(z) = (0,228422 − 0,223899z⁻¹)/(1 − z⁻¹). heso_P = 5,654, heso_I = 0,1131; giới hạn ±20 A (âm: nghịch lưu). |
| 30 – PR số ⭐ | PR và khử hài 3, 5, 7 thành các biquad song song; b0 = 0,1115. Đỉnh dời 0,001 Hz (50 Hz) và 0,35 Hz (350 Hz), trong dải ±0,5 Hz → không cần prewarp. |
| 31 – SOGI-PLL số | Hai biquad D, Q trực giao tại 50 Hz; PLL tính theo pu. |
| 32 – Hệ số và PWM | Bảng hệ số chuẩn hóa, có thêm dòng khử hài; CMPA = (1 + m)/2·TBPRD. |
| 33 – Ổn định bản số ⭐ | Bode số dùng **LCL đầy đủ** (Tustin · z⁻¹ · ZOH): 547 Hz, PM 48,1°, GM 12,3 dB ≈ liên tục 48,0°; cực kín max 0,996. Vòng áp Tv = 1 ms: PM 63,7°. |
| 34 – Mô hình số | Hai khối kích theo chu kỳ (ngắt ADC 50 µs, CPU timer 1 ms), ADC 12 bit, nạp thanh ghi chậm 1 chu kỳ, mạch lực LCL. |
| 35 – Chất lượng dòng ⭐ | TDD số / liên tục: **3,33 / 3,38%** (lưới 220 V), **3,58 / 3,37%** (lưới méo, có khử hài). Mọi bậc dưới giới hạn IEEE 1547. |
| 36 – Đáp ứng động | Trùng liên tục: sụt **17,2 V**, vọt **17,6 V**, về ±1% sau **119 ms**; nghịch lưu vọt **58,4 V**, về sau **214 ms**. |
| 37 – Lượng tử ADC | Tắt lượng tử: TDD 3,49% so với 3,58% – chỉ 0,09%, ADC 12 bit là đủ. |
| 38 – Khởi động không giật ⭐ | PR bắt đầu từ 0 làm dòng vọt 37,3 A; nạp trước trạng thái PR bằng −e_n (từ SOGI) → còn **11,4 A**. |

## Những thay đổi theo góp ý của thầy (nói ngắn nếu thầy hỏi)
- **Lọc LCL:** L_i = 1 mH, C_f = 3,3 µF + R_d = 3,3 Ω, L_g = 0,5 mH theo Filter Design; thiết kế điều khiển trên mô hình L = 1,5 mH, mô phỏng với LCL đầy đủ.
- **PR mới:** f_c = 500 Hz ≈ f_res/10 (trước là 1 kHz), thêm khử hài bậc 3, 5, 7 với K_ir/k; lưới méo TDD giảm từ 30,95% (chỉ PR) xuống 3,37%.
- **Cấu trúc số vẽ lại** (slide 25) với ngoại vi và hai chu kỳ trích mẫu; **mô phỏng số theo từng chu kỳ** Ts / Tv.
- **Vòng dòng không tuyến tính hóa**, không dùng dấu ngã (slide 6).
- **Đánh giá theo IEEE 1547**: TDD và giới hạn từng bậc.
- **Rút gọn thông số**: gộp thành một bảng (slide 4), chi tiết ở phụ lục F, G.
- **Thêm kịch bản nghịch lưu**: trả 1988 W về lưới, PF −0,999 (slide 22, 36).

## Xin ý kiến thầy
1. Thiết kế vòng dòng trên mô hình L rồi kiểm tra với LCL (PM 60° → 48°) như vậy đã đúng ý thầy chưa?
2. Vòng áp chạy chu kỳ Tv = 1 ms riêng với vòng dòng Ts = 50 µs có được chấp nhận không?
3. Hài bậc 3 khoảng 3,2% do gợn u_dc: có cần thêm lọc Notch 100 Hz vào bản chính không, hay chỉ nêu ở hướng phát triển?
4. Phần 5 có cần thêm thời gian chết hoặc thời gian thực thi chương trình ngắt không?
