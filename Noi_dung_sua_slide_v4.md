# Nội dung sửa cho `Active Rectifier_v4.pptx` (bản v7)

Hai thay đổi chính so với v4:

1. **Vòng điện áp tính theo bài giảng** (Control of DC_AC, tr. 26–27). Đối tượng coi là khâu tích phân, PI tính bằng cách gán cực với ξ = 0,707 và f_n = 4,5 Hz. Kết quả K_p = 0,226 A/V (bằng giá trị cũ), K_i = 4,52 A/(V·s) (cũ là 2,57).
2. **Điều khiển số chỉ dùng Tustin** cho mọi khâu: PI áp, PR, SOGI, PI của PLL và khâu tích phân góc (NCO). Bỏ hết phần Euler, cấu trúc PR hai khâu tích phân, bù trễ θ_d và prewarp.

Số liệu lấy từ `simulation/results_v7.txt`, `design/design_output.txt`, `design/digital_tustin_output.txt`. Hình mới nằm trong `simulation/figures/sim4c_*`, `sim5c_*` và `design/figures/`.

Ký hiệu: **[GIỮ]** = để nguyên; **[SỬA]** = thay nội dung như ghi dưới; **[BỎ]** = xóa slide.

---

## Phần 1–2 (slide 1–6)

**Slide 1–5 [GIỮ].**

**Slide 6 – Chức năng các khối [SỬA 2 ô]**
- Dòng "ĐC điện áp PI", cột Ghi chú: `Đối tượng khâu tích phân, PI gán cực (ξ, ω_n); giới hạn 0 ≤ I_m* ≤ 20 A`
- Dòng "SOGI-PLL", cột Ghi chú: `SOGI tạo điện áp trực giao (bài giảng tr. 28); PF ≈ 1` (bỏ "mục 9.4.2")

---

## Phần 3 – Mô hình hóa, tổng hợp bộ điều chỉnh

**Slide 7 – Mô hình trung bình [SỬA nhẹ]**
- Đổi nhãn "(9.82)", "(9.83)", "(9.84)" thành tham chiếu bài giảng: *Control of DC_AC, tr. 25–26*.
- Thêm 1 dòng dưới "Chiều dòng i_s…": `Bài giảng quy ước i_s từ bộ biến đổi ra lưới ⇒ đối tượng vòng áp mang dấu "−" và K_p, K_i âm; ở đây đổi chiều nên K_p, K_i dương`.

**Slide 8 – Hàm truyền đối tượng [SỬA khung "Mạch vòng điện áp"]**

Khung trái (mạch vòng dòng) giữ nguyên, chỉ đổi "(9.85)" và "mục 9.3.2.3" thành *bài giảng tr. 25*.

Khung phải thay toàn bộ bằng:
- Cân bằng năng lượng trên tụ, bỏ qua tổn thất (bài giảng tr. 26):
  $\frac12 C\frac{dv_{dc}^2}{dt} = e_n i_s - P_{load}$
- Tuyến tính hóa, coi tải là nhiễu, mạch vòng dòng ≈ 1:
  $G_v(s) = \dfrac{\tilde v_{dc}}{\tilde I_s} = \dfrac{V_g}{C V_{dc}\, s}$
- 1 pha: $i_s^* = I\sin\theta$ với I là biên độ ⇒ công suất trung bình $E\,I/2$ ⇒ $V_g = E/2$:
  $G_v(s) = \dfrac{E/2}{C V_{dc}\,s} = \dfrac{176{,}8}{s}$
- Ghi chú nhỏ: `Tải R chỉ thêm một cực ở 1/(RC/2) = 1,8 Hz; dùng để kiểm tra lại, không dùng khi tổng hợp`

**Slide 9 – Tổng hợp PR [SỬA cách viết]**
- Viết PR theo dạng bài giảng (tr. 18):
  $G_{PR}(s) = K_{pr} + \dfrac{2K_{ir}\,\omega_{PRc}\,s}{s^2 + 2\omega_{PRc}s + \omega_1^2}$
- Bước tính theo bài giảng tr. 17: $A_c = PM - [\angle G_{dt}(j\omega_c) + 180^\circ] = -3{,}18^\circ$;
  $K_{pr} = \cos A_c / |G_{dt}(j\omega_c)| = 31{,}37$; $K_{ir} = \tan(A_c)K_{pr}(\omega_1^2 - \omega_c^2)/\omega_c$ ⇒ $2K_{ir}\omega_{PRc} = 10\,931$, tức $K_{ir}$ = 1740 với ω_PRc = π rad/s.
- Giữ dòng "f_c = 1 kHz ≤ f_s/10, PM = 60° (đã tính trễ 1,5T_s)" và thêm `trễ 1,5T_s là phần bổ sung so với bài giảng, do điều khiển số`.
- **Bỏ** dòng "Đối chiếu: phương pháp băng thông (9.86)…".

**Slide 10 – Kiểm tra vòng dòng [SỬA 1 dòng]**: bỏ dòng "So với (9.86): PM 60° thay vì 32°…". Phần còn lại giữ.

**Slide 11 – Tổng hợp PI vòng áp [SỬA toàn bộ]**
- Tiêu đề khung: `Bộ điều chỉnh PI – gán cực (bài giảng tr. 27)`
- Hàm truyền kín:
  $\dfrac{\tilde v_{dc}}{\tilde v_{dc}^*} = \dfrac{K_g K_p s + K_g K_i}{s^2 + K_g K_p s + K_g K_i} \;\Leftrightarrow\; \dfrac{2\xi\omega_n s + \omega_n^2}{s^2 + 2\xi\omega_n s + \omega_n^2},\quad K_g = \dfrac{E/2}{CV_{dc}}$
- Công thức:
  $K_p = \dfrac{2\xi\omega_n\,CV_{dc}}{E/2},\qquad K_i = \dfrac{\omega_n^2\,CV_{dc}}{E/2}$
- Chọn ω_n: gợn 100 Hz của u_dc (7,2 V pp) đi qua K_p sinh hài bậc 3 của dòng, $H_3 \approx K_p\Delta V_{pp}/(4I_s)$. Bảng nhỏ:

  | f_n | K_p | K_i | f_c | PM | H_3 |
  |---|---|---|---|---|---|
  | 3 Hz | 0,151 | 2,01 | 4,3 Hz | 86° | 2,1% |
  | 4 Hz | 0,201 | 3,57 | 6,0 Hz | 81° | 2,8% |
  | **4,5 Hz** | **0,226** | **4,52** | **6,8 Hz** | **79°** | **3,2%** |
  | 5 Hz | 0,251 | 5,58 | 7,6 Hz | 78° | 3,5% |
  | 6 Hz | 0,302 | 8,04 | 9,1 Hz | 76° | 4,2% |

- Kết luận: `ξ = 0,707, f_n = 4,5 Hz ⇒ K_p = 0,226 A/V, K_i = 4,52 A/(V·s); giới hạn I_m* ∈ [0; 20] A, chống bão hòa tích phân`
- Kiểm tra (có mạch vòng dòng): `f_c ≈ 6,8 Hz; PM = 79° (100% tải), 72° (50%), 65° (P = const); GM = 48 dB`
- Hình: `design/figures/fig_voltage_loop_bode.png` (đã vẽ lại).

**Slide 12 – SOGI-PLL [SỬA cách viết]**
- Tiêu đề: `Vòng khóa pha SOGI-PLL (bài giảng tr. 28–29)`
- SOGI theo dạng bài giảng:
  $H_d = \dfrac{k\omega s}{s^2 + k\omega s + \omega^2},\quad H_q = \dfrac{k\omega^2}{s^2 + k\omega s + \omega^2}$, ω = 100π rad/s, k = √2
- Ghi chú: `k = √2 tương ứng hệ số tắt dần 0,707 của khâu lọc (bài giảng ghi k = 0,71)`
- PI: $K_p = 2\xi\omega_n = 178{,}4$, $K_i = \omega_n^2 = 15\,791$ (ξ = 0,71, ω_n = 2π·20 rad/s) – giữ nguyên.

**Slide 13 – Bảng tham số [SỬA]**

| Khối | Tham số | Giá trị | Cơ sở |
|---|---|---|---|
| Mạch lực | f_s, điều chế | 20 kHz, đơn cực | Mục 1 |
| ĐC dòng PR | K_pr; K_ir | 31,37 Ω; 1740 Ω | bài giảng tr. 17–18 |
| | ω_1; ω_PRc | 314,16 rad/s; π rad/s | PR không lý tưởng |
| ĐC áp PI | K_p; K_i | 0,226 A/V; 4,52 A/(V·s) | bài giảng tr. 27, ξ = 0,707, f_n = 4,5 Hz |
| | Giới hạn I_m* | [0; 20] A | chống bão hòa |
| SOGI | k | √2 | bài giảng tr. 28 |
| PI của PLL | K_p; K_i | 178,4; 15 791 | bài giảng tr. 29, ξ = 0,71 |
| Trễ số | T_d | 75 µs = 1,5T_s | bổ sung (điều khiển số) |

**Slide 14 – Kiểm tra trên mô hình trung bình [SỬA số liệu]**
- `V_dc = 400 V xác lập, gợn 7,3 V pp (1,8%)`
- `Nhảy tải: sụt 19,5 V, hồi phục về ±1% sau 0,12 s`
- `|i_s − i_s*| < 0,25 A, dòng cùng pha e_n; THD 3,4% (hài bậc 3 do gợn 100 Hz)`
- Hình: `design/figures/fig_avg_model_check.png` (đã vẽ lại).

---

## Phần 4 – Mô phỏng (bộ điều khiển liên tục)

**Slide 15 [GIỮ].**

**Slide 16 [SỬA 1 dòng]**: `Vctrl, Cctrl…` giữ; đổi dòng cuối thành `Phần 5: thay bằng bộ điều khiển số (Tustin)`.

**Slide 17 [GIỮ].**

**Slide 18 – Toàn cảnh (lưới 220 V)** — hình `sim4c_c_ideal_overview.png`
- Khởi động: `Cầu diode: u_dc ≈ 288 V`; `u_dc bám dốc lên 400 V; PLL khóa 50 Hz trước 0,1 s`
- Nhảy tải: `50 → 100%: sụt 15,9 V, về ±1% sau 123 ms`; `100 → 50%: vọt 16,9 V, về ±1% sau 121 ms`
- Xác lập: `u_dc = 400 V, gợn 7,4 V pp (100% tải)`; `I_m* dao động 100 Hz theo gợn u_dc`

**Slide 19 – Khởi động** — hình `sim4c_c_ideal_startup.png`
- Số liệu gần như không đổi: `Sai lệch dòng lớn nhất 9,8 A, đỉnh dòng 13,1 A ≈ biên độ định mức ⇒ không quá dòng`. Các dòng khác giữ.

**Slide 20 – Nhảy tải** — hình `sim4c_c_ideal_loadstep.png`

| Bước tải | Sụt / vọt áp | Về ±1% |
|---|---|---|
| 50 → 100% | −15,9 V (4,0%) | 123 ms |
| 100 → 50% | +16,9 V (4,2%) | 121 ms |

- `u_dc lệch dưới 5% và trở về 400 V sau khoảng 0,12 s, không dao động`
- `I_m* tăng 6,5 → 12,9 A; i_s giữ dạng sin trong quá độ`
- `Phù hợp thiết kế: ξ = 0,707, f_n = 4,5 Hz, f_c ≈ 6,8 Hz` (thay dòng "T_ov = 25 ms, f_c ≈ 6,4 Hz")

**Slide 21 – Xác lập** — hình `sim4c_c_ideal_steady.png`, `sim4c_c_ideal_spectrum.png`

| Tải | V_dc | Gợn pp | PF | Lệch pha | THD_i | TDD | IEEE 1547 |
|---|---|---|---|---|---|---|---|
| 50% | 400,0 V | 3,7 V | 0,9987 | 1,78° | 3,29% | 1,65% | Đạt |
| 100% | 400,0 V | 7,4 V | 0,9989 | 1,79° | 3,34% | 3,36% | Đạt |

Câu kết luận giữ nguyên (THD 3,34%, hài bậc 3 3,35%).

**Slide 22 – Lưới ±10%** — hình `sim4c_c_198_overview.png`, `sim4c_c_242_overview.png`

| Lưới | V_dc | Gợn pp | Biên độ i_s | PF | TDD | Sụt / hồi phục | Vọt / hồi phục |
|---|---|---|---|---|---|---|---|
| 198 V | 400,0 V | 7,4 V | 14,4 A | 0,9991 | 3,39% | 17,2 V / 131 ms | 18,3 V / 128 ms |
| 220 V | 400,0 V | 7,4 V | 12,9 A | 0,9989 | 3,36% | 15,9 V / 123 ms | 16,9 V / 121 ms |
| 242 V | 400,0 V | 7,4 V | 11,8 A | 0,9987 | 3,32% | 14,9 V / 116 ms | 15,7 V / 115 ms |

- `PF ≥ 0,9987; TDD 3,32–3,39% < 5%; không bão hòa điều chế ở 242 V`

**Slide 23 – Lưới có hài 3, 5, 7** — hình `sim4c_c_harm_steady.png`, `sim4c_c_harm_spectrum.png`

| Tải | PF | Lệch pha | TDD | H3 / H5 / H7 | IEEE 1547 |
|---|---|---|---|---|---|
| 50% | 0,9988 | 1,47° | 4,95% | 3,21 / 3,00 / 2,27 | Đạt |
| 100% | 0,9990 | 1,54° | 5,10% | 3,56 / 2,85 / 2,28 | TDD vượt 0,10% |

**Slide 24 – Tổng kết Phần 4 [SỬA số]**
- V_dc: `400,0 V; gợn 7,4 V pp (1,8%)` – Đạt
- PF: `0,9989; lệch pha 1,8°` – Đạt
- THD: `THD 3,34%; TDD 3,36%` – Đạt
- Nhảy tải: `Sụt 15,9 V / vọt 16,9 V (< 5%); về ±1% sau 0,12 s` – Đạt
- Lưới ±10%: `V_dc = 400 V; PF ≥ 0,9987; TDD 3,32–3,39%` – Đạt
- Lưới méo: `Ổn định; TDD 5,10%; từng bậc hài ≤ 3,56%` – TDD vượt 0,10%
- Dòng kết luận đầu: `Cấu trúc và cách tính tham số theo bài giảng đáp ứng các yêu cầu của đề bài`

---

## Phần 5 – Điều khiển số (chỉ Tustin)

**Slide 25 – Chọn DSP [GIỮ].** Dòng cuối có thể sửa: `…đủ cho SOGI-PLL, PI điện áp và PR dòng điện (tất cả dạng sai phân Tustin)`.

**Slide 26 – Cấu trúc điều khiển số [GIỮ].**

**Slide 27 – Giản đồ thời gian [GIỮ].**

**Slide 28 – Mạch đo, ADC [GIỮ].**

**Slide 29 – Phương pháp gián đoạn hóa [SỬA toàn bộ]** — tiêu đề: `Gián đoạn hóa bằng phương pháp Tustin (Digital PE tr. 6–7)`
- Xấp xỉ tích phân bằng hình thang:
  $u_{I,k} = u_{I,k-1} + \dfrac{T_s}{2T_i}(e_k + e_{k-1}) \;\Rightarrow\; s = \dfrac{2}{T_s}\dfrac{z-1}{z+1}$
- Tính chất: `Nửa trái mặt phẳng s ánh xạ vào trong đường tròn đơn vị ⇒ bộ điều khiển liên tục ổn định thì bản số cũng ổn định; trục jω ánh xạ lên đường tròn đơn vị ⇒ khâu cộng hưởng giữ nguyên độ tắt dần`
- Điều kiện Bảng 3.1 (Tustin cần f_s/f > 10):

  | Khâu | f đặc trưng | f_s/f |
  |---|---|---|
  | Vòng dòng (tần số cắt) | 1 kHz | 20 |
  | PR, SOGI (cộng hưởng) | 50 Hz | 400 |
  | PLL | 20 Hz | 1000 |
  | Vòng áp | 4,5 Hz | 4444 |

- Kết luận: `Mọi khâu (PI áp, PR, SOGI, PI PLL, tích phân góc) dùng Tustin, T_s = 50 µs`

**Slide 30 – PI điện áp số [SỬA]** — tiêu đề: `Bộ điều chỉnh PI điện áp số (Tustin) và chuẩn hóa`
- Sai phân Tustin dạng gia số (Digital PE tr. 6):
  $I_m^*(k) = I_m^*(k-1) + K_p[e(k) - e(k-1)] + \dfrac{K_iT_s}{2}[e(k) + e(k-1)]$
  $G_{PI}(z) = \dfrac{(K_p + K_iT_s/2) - (K_p - K_iT_s/2)z^{-1}}{1 - z^{-1}} = \dfrac{0{,}226274 - 0{,}226048\,z^{-1}}{1 - z^{-1}}$
- Chống bão hòa: `Giới hạn I_m*(k) ∈ [0; 20] A rồi lưu giá trị đã giới hạn làm I_m*(k−1) ⇒ tích phân không tăng khi bão hòa`
- Chuẩn hóa (tr. 45–46), U_dc,b = 500 V, I_b = 20 A:
  $heso\_P = K_p\dfrac{U_{dc,b}}{I_b} = 5{,}654,\qquad heso\_I = K_iT_s\dfrac{U_{dc,b}}{I_b} = 5{,}653\cdot10^{-3}$ (dùng $heso\_I/2\,(e_k + e_{k-1})$)
- `I_m,dsp* ∈ [0; 1] (= 0…20 A)`

**Slide 31 – PR số [SỬA toàn bộ]** — tiêu đề: `Bộ điều chỉnh PR số (Tustin)`. Bỏ hình `fig5_pr_structure.png`.
- Thay $s = \frac{2}{T_s}\frac{z-1}{z+1}$, đặt $K = 2/T_s$, $a_0 = K^2 + 2\omega_{rc}K + \omega_1^2$:
  $G_r(z) = \dfrac{b_0(1 - z^{-2})}{1 + a_1z^{-1} + a_2z^{-2}}$, $\;b_0 = \dfrac{K_rK}{a_0} = 0{,}273209$, $a_1 = \dfrac{2(\omega_1^2 - K^2)}{a_0} = -1{,}999439$, $a_2 = \dfrac{K^2 - 2\omega_{rc}K + \omega_1^2}{a_0} = 0{,}999686$
- Sai phân:
  $y_r(k) = b_0[e(k) - e(k-2)] - a_1y_r(k-1) - a_2y_r(k-2)$
  $u_s^*(k) = K_{pr}\,e(k) + y_r(k),\qquad e = i_s^* - i_s$
- Hiện tượng méo tần số (warping) của Tustin: `đỉnh cộng hưởng 50 Hz dời về 49,999 Hz (lệch 0,001 Hz ≪ dải ±0,5 Hz của ω_PRc = π) ⇒ |C(50 Hz)| = 1771, bằng bản liên tục ⇒ không cần prewarp`
- `Trong DSP: biquad dạng DF-II chuyển vị, float32, hệ số b nhân I_b/U_b`

**Slide 32 [BỎ]** (bảng so sánh các phương pháp gián đoạn hóa PR).

**Slide 33 – SOGI-PLL số [SỬA]** — tiêu đề: `SOGI-PLL số (Tustin)`
- SOGI: 2 biquad Tustin
  $D(z) = \dfrac{0{,}010985(1 - z^{-2})}{1 - 1{,}977787z^{-1} + 0{,}978031z^{-2}}$, $Q(z) = \dfrac{8{,}627\cdot10^{-5}(1 + 2z^{-1} + z^{-2})}{\text{(cùng mẫu)}}$
- Tại 50 Hz: `D = 1∠−0,002°, Q = 1∠−90,002° ⇒ hai tín hiệu trực giao đúng`
- PLL (góc, tần số dạng pu):
  $\varepsilon(k) = e_q/e_d$
  $y(k) = y(k-1) + heso\_P[\varepsilon(k) - \varepsilon(k-1)] + \dfrac{heso\_I}{2}[\varepsilon(k) + \varepsilon(k-1)]$
  $f(k) = f_0 + y(k),\qquad \theta(k) = \theta(k-1) + \dfrac{T_sF_b}{2}[f(k) + f(k-1)]$
- `θ ∈ [0; 1) dùng trực tiếp với __sinpuf32 / __cospuf32 (TMU)`
- Giữ: `Park và i_s* dùng cùng góc θ(k−1)`
- **Bỏ** phần "Euler tiến/lùi… lệch ≈ 1°" và khung "Quy tắc rút ra".

**Slide 34 – Hệ số đã chuẩn hóa [SỬA bảng]**

| Khâu | Hệ số | Giá trị |
|---|---|---|
| PI áp | heso_P; heso_I (Tustin dùng heso_I/2) | 5,654; 5,653·10⁻³ |
| PR dòng | b·I_b/U_b; a | [1,40626; −2,78745; 1,38154]; [1; −1,999439; 0,999686] |
| PI PLL | K_p/(2πF_b); K_iT_s/(2πF_b) | 0,284; 1,257·10⁻³ |
| Khối chia | U_b/U_dc,b | 0,9 |

Phần "Khâu PWM" (TBPRD = 2500, CMPA, CMPB, ví dụ m = 0,778) giữ nguyên.

**Slide 35 – Kiểm tra ổn định của bản số [SỬA]** — hình mới `design/figures/fig5_current_loop_z.png`
- **Bỏ** dòng $G_{iv}(z)$ (ZOH) và dòng cực vòng kín.
- Thay bằng: $L_i(j\omega) = G_{PR}(e^{j\omega T_s})\cdot\dfrac{1}{j\omega L + r_L}\cdot e^{-j\omega\,1{,}5T_s}$, ω < π/T_s
- Ghi chú: `G_PR(e^{jωTs}) là PR đã rời rạc Tustin; e^{−jω·1,5Ts}: 1 chu kỳ tính toán + 0,5 chu kỳ PWM giữ giá trị`

| Vòng | f_c | PM | GM |
|---|---|---|---|
| Dòng – PR liên tục, trễ 1,5T_s | 1000 Hz | 60,0° | 10,4 dB |
| Dòng – PR Tustin, trễ 1,5T_s | 1000 Hz | 60,0° | 10,4 dB |
| Áp – PI Tustin, 100% tải | 6,8 Hz | 79,4° | 48,2 dB |
| Áp – PI Tustin, 50% tải | 6,9 Hz | 72,4° | 48,2 dB |
| Áp – PI Tustin, P = const | 7,0 Hz | 65,1° | 48,2 dB |
| PLL – PI + NCO Tustin, trễ T_s | 31,2 Hz | 65,1° (liên tục 65,7°) | – |

- `Bản số khớp thiết kế liên tục có trễ 1,5T_s ⇒ giả thiết ở Phần 3 đúng`

**Slide 36 – Mô hình mô phỏng số [SỬA 2 dòng]**
- `Chương trình ngắt dsp_isr.m: toàn bộ thuật toán, float32, biến pu, mọi khâu dạng sai phân Tustin`
- Dòng "Tùy chọn: PR Tustin, tắt bù trễ, tắt lượng tử ADC, SOGI Euler" đổi thành `Tùy chọn: tắt lượng tử ADC (để kiểm tra ảnh hưởng)`
- `Cùng cấu trúc bài giảng (PR → u_s* → chia u_dc), PI áp ξ = 0,707, f_n = 4,5 Hz`

**Slide 37 – Chất lượng dòng: số và liên tục** — hình `sim5c_cmp_spectrum.png`

| Chỉ tiêu | Liên tục – 220 V | Số – 220 V | Liên tục – có hài | Số – có hài |
|---|---|---|---|---|
| TDD (%) | 3,36 | 3,47 | 5,10 | 5,19 |
| H3 / H5 / H7 (%) | 3,35 / 0,14 / 0,07 | 3,47 / 0,07 / 0,06 | 3,56 / 2,85 / 2,28 | 3,51 / 2,92 / 2,46 |
| Lệch pha (°) | 1,79 | 1,80 | 1,54 | 1,56 |
| PF | 0,9989 | 0,9988 | 0,9990 | 0,9990 |

- `Số ≈ liên tục: TDD 3,47 / 3,36% (lưới 220 V), 5,19 / 5,10% (lưới có hài); H3 do gợn 100 Hz, H5, H7 do hài áp lưới`
- `Lệch pha 1,5–1,8° do gợn 100 Hz qua PI áp (như liên tục), không phải do số hóa`

**Slide 38 – Đáp ứng động: số và liên tục** — hình `sim5c_cmp_loadstep.png`, `sim5c_cmp_startup.png`

| Chỉ tiêu | Liên tục | Số |
|---|---|---|
| Sụt áp 50→100% | 15,9 V | 15,9 V |
| Về ±1% | 123 ms | 123 ms |
| Vọt áp 100→50% | 16,9 V | 16,9 V |
| Lỗi dòng khởi động | 9,8 A | 9,7 A |

- `Đáp ứng động trùng liên tục: vòng áp 6,8 Hz, vòng dòng 1 kHz ≪ f_s = 20 kHz`
- `Trễ 1,5T_s đã nằm trong thiết kế PR (PM 60°) ⇒ không cần chỉnh lại tham số`

**Slide 39 – [SỬA thành] Ảnh hưởng của lượng tử ADC** (lưới có hài, 100% tải) — hoặc **[BỎ]** nếu muốn rút ngắn

| Phương án | TDD | H3 / H5 / H7 (%) | Lệch pha | \|i − i*\| max |
|---|---|---|---|---|
| Liên tục (Phần 4) | 5,10% | 3,56 / 2,85 / 2,28 | 1,54° | 1,25 A |
| Số Tustin, ADC 12 bit | 5,19% | 3,51 / 2,92 / 2,46 | 1,56° | 1,36 A |
| Số Tustin, không lượng tử | 5,19% | 3,48 / 2,92 / 2,49 | 1,56° | 1,36 A |

- `Lượng tử ADC 12 bit gần như không ảnh hưởng (TDD lệch < 0,01%)`
- `Chênh lệch số – liên tục (≈ 0,1% TDD) do lấy mẫu và trễ 1,5T_s của vòng dòng`

---

## Phần 6, tài liệu tham khảo, phụ lục

**Slide 40 – Kết luận [SỬA]**
- Tổng hợp bộ điều chỉnh: `PR dòng: f_c = 1 kHz, PM = 60° (đã tính trễ 1,5T_s)`; `PI áp gán cực: ξ = 0,707, f_n = 4,5 Hz, f_c ≈ 6,8 Hz; SOGI-PLL 20 Hz`
- Mô phỏng: `V_dc = 400 V; PF = 0,999; THD dòng 3,34% < 5%`; `Nhảy tải 50% ↔ 100%: lệch áp 15,9 / 16,9 V (< 5%), hồi phục 0,12 s`; `Lưới ±10%: giữ 400 V, TDD 3,32–3,39%`
- Điều khiển số: `f_s = 20 kHz, ADC 12 bit, float32; mọi khâu rời rạc bằng Tustin`; `Kết quả trùng bộ liên tục: TDD 3,47% so với 3,36%`
- Hạn chế: `Hài bậc 3 (3,35%) do gợn 100 Hz của u_dc qua PI áp; lưới méo (THD áp 7,1%): TDD 5,10% (số: 5,19%) vì PR chỉ khử e_n ở 50 Hz ⇒ hướng cải thiện: lọc Notch 100 Hz, feedforward e_n`. Dòng cuối giữ.

**Slide 41 – Tài liệu tham khảo [SỬA]**
- [1] `PELAB, Bài giảng EE4331 "Control of DC/AC converters" – Cấu trúc điều khiển nghịch lưu nguồn áp một pha làm việc chỉnh lưu tích cực, ĐHBK Hà Nội, 2025.`
- [2] `Nguyễn Kiên Trung, "Thiết kế điều khiển điện tử công suất – Chương 4: Điều khiển các bộ biến đổi DC-AC", ĐHBK Hà Nội, 2021.`
- [3] giữ (Digital PE). [4] giữ (IEEE 1547).
- Bỏ giáo trình 2019, hoặc giữ làm tài liệu đọc thêm nếu vẫn dùng mô hình trung bình (9.82).

**Slide 42 – Phụ lục A [SỬA]** — tiêu đề: `A. Hàm truyền đối tượng mạch vòng điện áp (bài giảng tr. 26)`
- $\frac12 C\frac{dv_{dc}^2}{dt} = e_n i_s - P_{load}$; với $i_s = I\sin\theta$, $e_n = E\sin\theta$ ⇒ trung bình $e_n i_s = EI/2$
- Tuyến tính hóa quanh V_dc, coi P_load là nhiễu: $CV_{dc}\dfrac{d\tilde v_{dc}}{dt} = \dfrac{E}{2}\tilde I \Rightarrow G_v = \dfrac{E}{2CV_{dc}s}$
- `So với bài giảng: V_g = E/2 vì I là biên độ; dấu dương vì i_s quy ước từ lưới vào bộ biến đổi`
- `Khi có tải R: thêm cực ở 2/(RC) ⇒ G_v = (m_eR/4)/((RC/2)s + 1), dùng để kiểm tra PM ở slide 11`

**Slide 43 – Phụ lục B, C, D [SỬA 1 dòng]**: ở mục C đổi $a = K_p\Delta V_{dc}/2 = 0{,}82$ A (giữ nguyên, vì K_p không đổi). B, D giữ.

**Slide 44 – Phụ lục E: giả mã ISR [SỬA]** — thay khối code bằng:

```c
__interrupt void adca_isr(void)        // CTR = 0, mỗi Ts = 50 us – mọi khâu Tustin
{  is  = (AdcResult.IS  - 2048.0f)*(2.0f/4096);     // pu I_b
   en  = (AdcResult.EN  - 2048.0f)*(2.0f/4096);     // pu U_b
   udc =  AdcResult.UDC*(1.0f/4096);                // pu Udc_b
   sd = BIQUAD(&sogiD, en);  sq = BIQUAD(&sogiQ, en);   // SOGI Tustin
   s = __sinpuf32(th);  c = __cospuf32(th);            // góc θ(k-1) cho Park và i*
   eps = (sd*c + sq*s)/(sd*s - sq*c);
   y  = SAT(y + kpp*(eps - eps1) + 0.5f*kip*(eps + eps1), dwmax);  eps1 = eps;
   f_old = f;  f = f0 + y;  th += 0.5f*TsFb*(f + f_old);  if (th >= 1) th -= 1;
   if (state == WAIT) { reset_ctrl(); CMPA = CMPB = 0; return; }
   ev = vref - udc;                                    // PI áp Tustin, lưu giá trị đã giới hạn
   Im = SAT01(Im + kpv*(ev - ev1) + 0.5f*kiv*(ev + ev1));  ev1 = ev;
   e  = Im*s - is;                                     // e = i_s* - i_s
   us = kp*e + BIQUAD(&prRes, e);                      // PR Tustin -> u_s* (pu U_b)
   m  = __fsat(us*Ub_Udcb/fmaxf(udc, udc_min), 1, -1); // chia u_dc
   EPwm1Regs.CMPA.bit.CMPA = (1 + m)*0.5f*TBPRD;       // nạp shadow -> chu kỳ sau
   EPwm2Regs.CMPA.bit.CMPA = (1 - m)*0.5f*TBPRD;  }
```

**Slide 45 [GIỮ].**

---

### Tổng số slide sau khi sửa
Bỏ slide 32 (và slide 39 nếu muốn rút ngắn) ⇒ còn 43–44 slide. Nhớ đánh lại số trang.
