# Ôn tập: kiến thức cần có để làm và trình bày phần mô phỏng điều khiển số

Tài liệu này hệ thống lại những gì cần nắm trước khi trình bày Phần 5 (slide 25–39, nội dung theo `Noi_dung_sua_slide_v4.md`, bản v7).
Mỗi mục gồm: cần hiểu gì, công thức và con số của nhóm, xem ở đâu, và câu hỏi tự kiểm tra.

Thứ tự học đề xuất: mục 1 → 2 → 3 → 4 → 5 → 6 → 7. Mục 1–2 là nền (không có thì không giải thích được phần số), mục 3–6 là nội dung chính, mục 7 là cách đọc kết quả.

> Theo yêu cầu của giảng viên, **mọi khâu của bộ điều khiển số đều rời rạc hóa bằng Tustin**: PI điện áp, PR dòng điện, SOGI, PI của PLL và khâu tích phân góc (NCO).

---

## 0. Bức tranh chung trong một đoạn

Phần 3 thiết kế bộ điều khiển **liên tục** (hàm truyền theo s). Phần 4 mô phỏng nó. Phần 5 trả lời câu hỏi: *khi đưa đúng bộ điều khiển đó vào vi điều khiển (lấy mẫu 20 kHz, ADC 12 bit, tính bằng phương trình sai phân Tustin, PWM số) thì kết quả có còn như cũ không?*

Cấu trúc điều khiển làm **đúng theo bài giảng (Control of DC_AC, Hình 5.1)**: PI điện áp → nhân sin θ → PR dòng điện → `u_s*` → chia u_dc → m → PWM. Không có lọc Notch, không có feedforward.

Câu trả lời của nhóm: **còn như cũ** — TDD 3,47% so với 3,36% trên lưới 220 V, đáp ứng động trùng nhau. Lý do: mọi khâu có f_s/f ≥ 20 > 10 (điều kiện dùng Tustin), và trễ 1,5T_s đã được tính sẵn khi thiết kế PR. Trên lưới méo (THD áp 7,1%) cả hai bản đều có TDD hơi vượt 5% (5,10% liên tục, 5,19% số): đây là hạn chế của cấu trúc (PR chỉ khử e_n ở 50 Hz), không phải do số hóa.

Đường tín hiệu cần thuộc lòng (slide 26):

```
mạch lực → mạch đo (0–3 V) → ADC (0–4095) → chuẩn hóa (pu) → thuật toán (ngắt 50 µs)
        → hệ số điều chế m → ePWM (CMPA, CMPB) → driver → mạch lực
```

---

## 1. Nền tảng A: mạch lực và cấu trúc điều khiển (Phần 2–3)

**Cần hiểu**

- Cầu H là nguồn áp điều khiển được: `u_s = m·u_dc`, với −1 ≤ m ≤ 1.
- Cuộn cảm biến chênh lệch áp thành dòng: `L·di_s/dt = e_n − u_s` (chiều i_s từ lưới vào bộ biến đổi).
- Tụ DC cân bằng công suất: `C·du_dc/dt = m·i_s − i_tải`.
- Công suất một pha đập mạch ở 100 Hz ⇒ u_dc luôn có gợn 100 Hz (≈ 7 V đỉnh–đỉnh).
- Cấu trúc hai vòng (slide 5): u_dc đo về → PI điện áp (chậm) → biên độ dòng `I_m*` → nhân `sin θ` từ PLL → dòng đặt `i_s*` → PR dòng điện (nhanh) → `u_s*` → chia `u_dc` → `m` → PWM.
- **Đầu ra của PR là điện áp đặt của cầu H `u_s*`, không phải điện áp trên cuộn cảm.** Đối tượng của vòng dòng là `G_iv(s) = i_s/u_s = 1/(Ls + r_L)`, còn e_n là **nhiễu** cộng vào sau u_s. PR có hệ số khuếch đại rất lớn tại 50 Hz nên tự tạo ra thành phần ≈ e_n trong u_s* và khử ảnh hưởng của nhiễu này ở 50 Hz. Vì vậy không cần đo e_n để cộng vào (feedforward).
- **Dấu của sai lệch dòng:** chiều dương của i_s từ lưới vào bộ biến đổi: `L·di_s/dt = e_n − u_s`. Muốn tăng i_s phải **giảm** u_s, nên `u_s* = G_PR·(i_s − i_s*)`. Bài giảng lấy chiều dòng ngược lại nên viết `i_s* − i_s`; hai cách là một.
- **Vòng áp theo bài giảng (slide 8, 11):** đối tượng là khâu tích phân `G_v = (E/2)/(C·V_dc·s)` = 176,8/s (E/2 vì I là biên độ dòng, công suất trung bình E·I/2). PI tính bằng gán cực: `K_p = 2ξω_n·C·V_dc/(E/2)`, `K_i = ω_n²·C·V_dc/(E/2)`.
- **Gợn 100 Hz và hài bậc 3 (slide 11):** gợn 100 Hz của u_dc đi qua K_p vào `I_m*`, nhân với sin θ sinh ra hài bậc 3 trong dòng: `H3 ≈ K_p·ΔV_pp/(4·Î_s)`. Đây là lý do vòng áp phải chậm: chọn f_n = 4,5 Hz để H3 ≈ 3,2% < 4% (6 Hz đã là 4,2%).
- Khối chia u_dc tách vòng dòng khỏi biến động của u_dc (kể cả gợn 100 Hz).

**Con số của nhóm**

| Đại lượng | Giá trị |
|---|---|
| Lưới | 220 V, 50 Hz (đỉnh 311 V) |
| L, r_L, C_dc | 5 mH; 0,1 Ω; 2200 µF |
| u_dc đặt | 400 V |
| Công suất định mức | 2 kW (dòng đỉnh 12,86 A) |
| f_s = f_PWM | 20 kHz (T_s = 50 µs) |
| Vòng dòng | PR: K_pr = 31,37; K_ir = 1740 (K_r = 2K_ir·ω_PRc = 10 931); f_c = 1 kHz, PM = 60° (đã tính trễ 1,5T_s) |
| Vòng áp | PI gán cực ξ = 0,707, f_n = 4,5 Hz: K_p = 0,226 A/V, K_i = 4,52 A/(V·s); f_c ≈ 6,8 Hz, PM 65–79°, GM 48 dB |
| PLL | SOGI k = √2; PI K_p = 178,4, K_i = 15 791 (ξ = 0,71, f_n = 20 Hz) |

**Tự kiểm tra**

1. Vì sao vòng dòng dùng PR chứ không dùng PI? (PI chỉ có hệ số khuếch đại vô cùng ở 0 Hz; dòng đặt là sin 50 Hz nên cần khuếch đại rất lớn tại 50 Hz.)
2. Gợn 100 Hz của u_dc gây hại gì và nhóm xử lý thế nào? (Lọt qua PI áp vào `I_m*` sinh hài bậc 3; nhóm chọn vòng áp chậm, f_n = 4,5 Hz, để H3 ≈ 3,2% < 4%.)
3. Vì sao u_dc = 400 V? (Phải lớn hơn đỉnh lưới 311 V, kể cả 342 V khi lưới +10%, vì |m| ≤ 1.)
4. Đầu ra của bộ PR là gì, vì sao không cần cộng e_n? (Là u_s*; e_n là nhiễu của vòng dòng, PR tự bù ở 50 Hz. Cái giá: hài của điện áp lưới không được bù, truyền sang dòng ≈ 0,7% dòng cho mỗi 1% hài áp.)

---

## 2. Nền tảng B: lý thuyết hệ rời rạc tối thiểu

**Cần hiểu**

- **Lấy mẫu:** tín hiệu chỉ được đọc mỗi T_s. Tần số cao nhất biểu diễn được là f_s/2 = 10 kHz (Nyquist).
- **Biến z:** `z⁻¹` nghĩa là "trễ một mẫu". Hàm truyền theo z tương đương một phương trình sai phân.
- **Ổn định:** hệ liên tục ổn định khi cực nằm bên trái trục ảo; hệ rời rạc ổn định khi **cực nằm trong đường tròn đơn vị** (|z| < 1).
- **Trễ = mất pha:** trễ T_d làm mất pha `360°·f·T_d` tại tần số f, không đổi biên độ.

**Phương pháp Tustin (hình thang)** — Digital PE tr. 6–7, phải thuộc:

```
Tích phân:  u_k = u_{k−1} + (T_s/2)·(e_k + e_{k−1})
Thay s:     s = (2/T_s)·(z − 1)/(z + 1)
```

- **Tính chất:** nửa trái mặt phẳng s ánh xạ vào trong đường tròn đơn vị ⇒ bộ điều khiển liên tục ổn định thì bản số cũng ổn định. Trục jω ánh xạ lên đường tròn đơn vị ⇒ khâu cộng hưởng giữ nguyên độ tắt dần.
- **Điều kiện dùng (Bảng 3.1, méo ≤ 3%):** f_s/f > 10, với f là tần số đặc trưng của khâu.
- **Méo tần số (warping):** tần số f của bản liên tục hiện ra ở `(1/πT_s)·arctan(πfT_s)` trong bản số. Với f_s/f = 400 (khâu 50 Hz) độ lệch chỉ 0,001 Hz — không đáng kể.

**Tự kiểm tra**

1. Viết phương trình sai phân của khâu tích phân `1/s` theo Tustin.
2. Một cực ở z = 1,02 thì hệ ổn định hay không?
3. Trễ 75 µs làm mất bao nhiêu độ pha ở 1 kHz? (360 × 1000 × 75·10⁻⁶ = 27°.)

---

## 3. Phần cứng số: vi điều khiển, ADC, PWM, định thời (slide 25–28, 34)

### 3.1 Vi điều khiển TMS320F28379D (đã đối chiếu datasheet SPRS880)

- 2 nhân C28x 32 bit, 200 MHz, có FPU (tính số thực float32) và TMU (sin, cos nhanh).
- 4 ADC 12 bit, 3,5 MSPS; dải vào 0…VREFHI, nhóm chọn VREFHI = 3,0 V.
- 24 kênh ePWM, clock ePWM tối đa 100 MHz.
- 8 khối CMPSS (mỗi khối 2 bộ so sánh) để bảo vệ quá dòng.
- Lý do chọn: có FPU nên không phải làm dấu phẩy tĩnh; ADC kích đồng bộ với PWM; 50 µs ứng với 10 000 chu kỳ lệnh, đủ cho toàn bộ thuật toán.

### 3.2 Mạch đo và ADC

ADC chỉ nhận 0–3 V nên tín hiệu xoay chiều phải được **dịch mức** lên 1,5 V.

| Đại lượng | Dải đo (giá trị cơ sở) | Điện áp vào ADC | Chuẩn hóa trong DSP | 1 LSB |
|---|---|---|---|---|
| i_s | ±20 A | 1,5 + 0,075·i_s | (mã − 2048)/2048 | 9,8 mA |
| e_n | ±450 V | 1,5 + e_n/300 | (mã − 2048)/2048 | 0,22 V |
| u_dc | 0…500 V | 0,006·u_dc | mã/4096 | 0,12 V |

Ví dụ phải tự tính lại được: dòng đỉnh 12,86 A → 1,5 + 0,075×12,86 = 2,464 V → 2,464/3×4096 = 3365 → (3365−2048)/2048 = 0,643 pu (đúng bằng 12,86/20).

Lưu ý khi bị hỏi: các hệ số mạch đo là **giả định trong mô hình** cho khớp dải 0–3 V, nhóm không thiết kế mạch đo thật.

### 3.3 Đơn vị tương đối (pu)

- Mọi biến trong DSP nằm trong (−1; 1): dòng chia cho I_b = 20 A, áp lưới chia cho U_b = 450 V, áp DC chia cho U_dc,b = 500 V.
- Giá trị cơ sở chọn **lớn hơn giá trị lớn nhất khi làm việc** để không tràn.
- Hệ số bộ điều chỉnh phải đổi theo: `K_pu = K · (cơ sở đầu vào)/(cơ sở đầu ra)`.
  Ví dụ PI áp: `heso_P = K_p·U_dc,b/I_b = 0,2261×500/20 = 5,654`.
- Khối chia: u_s tính theo thang U_b, u_dc theo thang U_dc,b nên `m = u_s·(U_b/U_dc,b)/u_dc`, với U_b/U_dc,b = 0,9.

### 3.4 PWM số

- Bộ đếm lên–xuống (sóng mang tam giác): `TBPRD = 100 MHz/(2×20 kHz) = 2500`.
- `CMPA = (1+m)/2·TBPRD`, `CMPB = (1−m)/2·TBPRD` (điều chế đơn cực, hai nhánh cầu).
- Ví dụ: m = 0,778 → CMPA = 2222, CMPB = 278.
- Độ phân giải 1/2500 = 0,04% ≈ 0,32 V.

### 3.5 Định thời và trễ (slide 27) — phần hay bị hỏi nhất

1. ADC lấy mẫu tại **đáy sóng mang** (CTR = 0). Tại đó dòng đang ở giá trị trung bình của chu kỳ đóng cắt, nên không dính gợn 20 kHz.
2. Ngắt ADC chạy thuật toán, tính ra m.
3. Giá trị so sánh mới ghi vào thanh ghi đệm (shadow), **chỉ có hiệu lực từ chu kỳ sau** → trễ tính toán 1 T_s.
4. PWM giữ giá trị đó trong cả chu kỳ → tương đương trễ thêm 0,5 T_s.

```
T_d = T_s + 0,5·T_s = 1,5·T_s = 75 µs
```

Đây chính là trễ đã được tính sẵn khi tổng hợp bộ PR ở Phần 3 (PM = 60°). Vì vậy khi số hóa **không phải chỉnh lại tham số**.

**Tự kiểm tra**

1. Điện áp lưới tức thời 311,1 V cho mã ADC bao nhiêu? (2,537 V → 3464.)
2. Nếu lấy mẫu ở giữa sườn sóng mang thay vì ở đáy thì sao? (Đọc phải gợn dòng, sai số phụ thuộc điểm làm việc.)
3. Vì sao phải có thanh ghi đệm? (Để CMP không đổi giữa chu kỳ, tránh xung sai/mất xung.)

---

## 4. Rời rạc hóa từng bộ điều chỉnh bằng Tustin (slide 29–33)

Kiểm tra điều kiện f_s/f > 10 cho từng khâu (slide 29):

| Khâu | f đặc trưng | f_s/f |
|---|---|---|
| Vòng dòng (tần số cắt) | 1 kHz | 20 |
| PR, SOGI (cộng hưởng) | 50 Hz | 400 |
| PLL | 20 Hz | 1000 |
| Vòng áp | 4,5 Hz | 4444 |

Tất cả > 10 ⇒ dùng Tustin cho mọi khâu, T_s = 50 µs.

### 4.1 PI điện áp (slide 30)

```
e(k)    = u_dc*(k) − u_dc(k)
I_m*(k) = I_m*(k−1) + K_p·[e(k) − e(k−1)] + (K_i·T_s/2)·[e(k) + e(k−1)]
giới hạn I_m*(k) trong 0…1 pu (0…20 A), rồi lưu giá trị ĐÃ giới hạn làm I_m*(k−1)
```

- G_PI(z) = (0,226274 − 0,226048·z⁻¹)/(1 − z⁻¹).
- Sau chuẩn hóa: heso_P = 5,654; heso_I = K_i·T_s·U_dc,b/I_b = 5,653·10⁻³ (dùng heso_I/2 nhân (e_k + e_{k−1})).
- **Chống bão hòa tích phân (anti-windup):** dạng gia số chỉ cần giới hạn đầu ra rồi lưu giá trị đã giới hạn ⇒ tích phân không phình to khi bão hòa, không gây vọt áp lúc khởi động.

### 4.2 PR dòng điện (slide 31) — trọng tâm

- PR liên tục: `K_pr + K_r·s/(s² + 2ω_rc·s + ω_1²)`, K_r = 2K_ir·ω_PRc = 10 931, ω_rc = π rad/s.
- Thay `s = K·(z−1)/(z+1)`, K = 2/T_s = 40 000, đặt `a_0 = K² + 2ω_rc·K + ω_1²`:

```
Khâu cộng hưởng:  G_r(z) = b_0·(1 − z⁻²) / (1 + a_1·z⁻¹ + a_2·z⁻²)
b_0 = K_r·K/a_0 = 0,273209
a_1 = 2(ω_1² − K²)/a_0 = −1,999439
a_2 = (K² − 2ω_rc·K + ω_1²)/a_0 = 0,999686

y_r(k)  = b_0·[e(k) − e(k−2)] − a_1·y_r(k−1) − a_2·y_r(k−2)
u_s*(k) = K_pr·e(k) + y_r(k),    e = i_s − i_s*
```

- **Warping:** đỉnh cộng hưởng dời từ 50 Hz về 49,999 Hz (lệch 0,001 Hz ≪ dải ±0,5 Hz của ω_rc = π) ⇒ |C(50 Hz)| = 1771, bằng bản liên tục.
- Trong DSP: biquad dạng DF-II chuyển vị, float32. Hệ số b nhân I_b/U_b (đầu vào là dòng pu, đầu ra là áp pu): b = [1,40626; −2,78745; 1,38154], a = [1; −1,999439; 0,999686].

### 4.3 SOGI-PLL (slide 33)

- SOGI tạo ra tín hiệu cùng pha `v'` và vuông pha `qv'` từ e_n. **Pha của SOGI chính là pha của dòng đặt**, nên sai 1° ở đây là dòng lệch pha 1°.
- Hai biquad Tustin (cùng mẫu số):

```
D(z) = 0,010985·(1 − z⁻²) / (1 − 1,977787·z⁻¹ + 0,978031·z⁻²)
Q(z) = 8,627·10⁻⁵·(1 + 2z⁻¹ + z⁻²) / (cùng mẫu)
```

  Tại 50 Hz: D = 1∠−0,002°, Q = 1∠−90,002° ⇒ hai tín hiệu trực giao đúng.
- PLL (góc, tần số ở dạng pu):

```
ε(k) = e_q/e_d
y(k) = y(k−1) + heso_P·[ε(k) − ε(k−1)] + (heso_I/2)·[ε(k) + ε(k−1)]     (giới hạn ±30 rad/s)
f(k) = f_0 + y(k)
θ(k) = θ(k−1) + (T_s·F_b/2)·[f(k) + f(k−1)]                             (NCO Tustin, θ ∈ [0; 1))
```

  heso_P = K_p/(2πF_b) = 0,284; heso_I = K_i·T_s/(2πF_b) = 1,257·10⁻³.
- Chi tiết dễ sai: phép Park và `i_s*` phải dùng **cùng một góc θ(k−1)**; dùng góc sau cập nhật sẽ sớm pha 0,9°.

**Tự kiểm tra**

1. Viết lại các hệ số b_0, a_1, a_2 của PR từ K_r, ω_rc, ω_1 và T_s.
2. Vì sao không cần hiệu chỉnh tần số cộng hưởng sau khi dùng Tustin? (f_s/f_1 = 400 ⇒ warping 0,001 Hz, nhỏ hơn rất nhiều dải ±0,5 Hz của PR.)
3. Vì sao PI áp ở dạng gia số thì chống bão hòa đơn giản?

---

## 5. Kiểm tra ổn định của bản số (slide 35)

**Cần hiểu**

- Mọi vòng có tần số cắt ≤ f_s/20, nên kiểm tra bằng đáp ứng tần số với ω < π/T_s:

```
L_i(jω) = G_PR(e^{jωT_s}) · 1/(jωL + r_L) · e^{−jω·1,5T_s}
```

  G_PR(e^{jωT_s}) là bộ PR **đã rời rạc Tustin**; e^{−jω·1,5T_s} là trễ 1 chu kỳ tính toán + 0,5 chu kỳ do PWM giữ giá trị — đúng giả thiết khi thiết kế ở Phần 3.
- Kết quả (`design/digital_tustin_output.txt`):

| Vòng | f_c | PM | GM |
|---|---|---|---|
| Dòng – PR liên tục, trễ 1,5T_s | 1000 Hz | 60,0° | 10,4 dB |
| Dòng – PR Tustin, trễ 1,5T_s | 1000 Hz | 60,0° | 10,4 dB |
| Áp – PI Tustin, 100% tải | 6,8 Hz | 79,4° | 48,2 dB |
| Áp – PI Tustin, 50% tải | 6,9 Hz | 72,4° | 48,2 dB |
| Áp – PI Tustin, P = const | 7,0 Hz | 65,1° | 48,2 dB |
| PLL – PI + NCO Tustin, trễ T_s | 31,2 Hz | 65,1° (liên tục 65,7°) | – |

- Ý nghĩa: bản Tustin trùng thiết kế liên tục có trễ 1,5T_s ⇒ giả thiết ở Phần 3 là đúng.

**Tự kiểm tra**

1. PM và GM nói lên điều gì? Vì sao chọn PM = 60°?
2. Nếu bỏ quên trễ 1,5T_s thì PM tính ra sẽ lớn hơn hay nhỏ hơn thực tế? (Lớn hơn 27° tại 1 kHz ⇒ đánh giá sai, quá lạc quan.)

---

## 6. Mô hình Simulink và mã chương trình ngắt (slide 36, Phụ lục E – slide 44)

**Các file cần biết** (thư mục `simulation/`)

| File | Vai trò |
|---|---|
| `AR_digital.slx` | Mô hình: mạch lực + bộ điều khiển số |
| `dsp_isr.m` | Chương trình ngắt: toàn bộ thuật toán Tustin, viết kiểu C, float32, biến pu |
| `dsp_par.m` | Tính các hệ số đã chuẩn hóa |
| `params_sim.m` | Tham số mạch lực, bộ điều khiển và hệ số Tustin (`c2d(..., 'tustin')`) |
| `run_v7.m` | Chạy tất cả kịch bản (liên tục + số), xuất `figures/sim4c_*.png`, `figures/sim5c_*.png` và `results_v7.txt` |
| `AR_cont.slx` | Bản liên tục (Phần 4) để so sánh |

**Mô hình mô phỏng những gì của phần cứng**

- ADC: lấy mẫu mỗi T_s tại đáy bộ đếm, lượng tử 12 bit, giới hạn 0…4095.
- Ngắt: khối gọi `dsp_isr.m` mỗi 50 µs.
- Thanh ghi so sánh nạp ở chu kỳ sau: khối `z⁻¹`.
- ePWM: bộ đếm 0…2500, nhánh a dẫn khi CTR < CMPA.

**Trình tự trong một lần ngắt** (đọc `dsp_isr.m` theo đúng thứ tự này)

1. Chuẩn hóa ba mã ADC về pu.
2. SOGI (2 biquad Tustin) → `v'`, `qv'`.
3. PLL: Park → ε = e_q/e_d → PI Tustin → NCO Tustin → góc θ.
4. PI điện áp Tustin → `I_m*`; nhân `sin θ` → `i_s*`.
5. PR dòng điện (biquad Tustin) → điện áp đặt của cầu H `u_s`.
6. Chia cho u_dc → m (giới hạn ±1).
7. Tính CMPA, CMPB.

Lưu ý: mã viết `e = i_s* − i_s` rồi đổi dấu đầu ra (`us = −uL`), tương đương với `e = i_s − i_s*` trên slide. Nhánh Notch 100 Hz và feedforward e_n trong mã là hướng cải thiện, đã tắt (`sw_notch = 0`, `sw_ff = 0`).

**Tự kiểm tra**

1. Chỉ ra trong mô hình khối nào tạo ra trễ 1 T_s và khối nào tạo ra 0,5 T_s.
2. Tắt lượng tử ADC trong mô hình bằng cách nào? (Tham số `q_adc` trong `run_v7.m`, ca `d_noadc`.)

---

## 7. Kịch bản mô phỏng và cách đọc kết quả (slide 37–39)

**Các chỉ tiêu cần định nghĩa được**

- **TDD:** tổng méo hài của dòng tính theo dòng định mức; giới hạn IEEE 1547 là 5% (và có giới hạn riêng cho từng bậc, 4% với bậc < 11).
- **H3 / H5 / H7:** biên độ hài bậc 3, 5, 7 theo % dòng định mức.
- **Lệch pha, PF:** góc giữa dòng và áp lưới; hệ số công suất.
- **Sụt áp / thời gian về ±1%:** đáp ứng của u_dc khi nhảy tải.

**Kịch bản:** lưới 220 V và lưới có hài (bậc 3, 5, 7 = 5%, 4%, 3%), 100% tải, nhảy tải 50% ↔ 100%, khởi động — giống hệt Phần 4 để so sánh được.

**Kết quả 1: số so với liên tục** (slide 37–38)

| Chỉ tiêu | Liên tục | Số (Tustin) |
|---|---|---|
| TDD, lưới 220 V | 3,36% | 3,47% |
| H3 / H5 / H7, lưới 220 V | 3,35 / 0,14 / 0,07% | 3,47 / 0,07 / 0,06% |
| TDD, lưới có hài | 5,10% | 5,19% |
| H3 / H5 / H7, lưới có hài | 3,56 / 2,85 / 2,28% | 3,51 / 2,92 / 2,46% |
| Lệch pha, lưới 220 V | 1,79° | 1,80° |
| PF, lưới 220 V / lưới có hài | 0,9989 / 0,9990 | 0,9988 / 0,9990 |
| Sụt áp khi tải 50→100% | 15,9 V | 15,9 V |
| Thời gian về ±1% | 123 ms | 123 ms |
| Vọt áp khi tải 100→50% | 16,9 V | 16,9 V |
| Sai lệch dòng lớn nhất khi khởi động | 9,8 A | 9,7 A |

Cách nói: "Bộ điều khiển số Tustin cho kết quả trùng với liên tục: TDD 3,47% so với 3,36% trên lưới 220 V, đáp ứng động giống hệt. Hài bậc 3 ≈ 3,4% là do gợn 100 Hz của u_dc đi qua PI áp, có ở cả hai bản và đúng như ước tính khi thiết kế (3,2%)."

Hai điểm phải giải thích được:

- **Lệch pha ≈ 1,8°** (dòng so với áp lưới) có ở cả bản liên tục: do gợn 100 Hz qua PI áp tạo thêm một thành phần 50 Hz vuông pha nhỏ, không phải do số hóa.
- **Lưới méo, TDD ≈ 5,1–5,2% (hơi vượt 5%)**: PR chỉ khử e_n tại 50 Hz nên hài bậc 5, 7 của điện áp lưới truyền sang dòng (≈ 0,7% dòng / 1% hài áp), cộng với H3 sẵn có. Từng bậc hài vẫn < 4%. Đây là kịch bản kiểm tra thêm, khắc nghiệt hơn đề bài (THD áp 7,1%).

**Kết quả 2: ảnh hưởng của lượng tử ADC** (lưới có hài, slide 39)

| Phương án | TDD | H3 / H5 / H7 (%) | Lệch pha |
|---|---|---|---|
| Liên tục (Phần 4) | 5,10% | 3,56 / 2,85 / 2,28 | 1,54° |
| Số Tustin, ADC 12 bit | 5,19% | 3,51 / 2,92 / 2,46 | 1,56° |
| Số Tustin, không lượng tử | 5,19% | 3,48 / 2,92 / 2,49 | 1,56° |

Hai kết luận cần nói được:

1. Lượng tử ADC 12 bit gần như không ảnh hưởng (TDD lệch < 0,01%).
2. Chênh lệch số – liên tục (≈ 0,1% TDD) do lấy mẫu và trễ 1,5T_s; số hóa không làm thay đổi kết luận của Phần 4: hài còn lại là do cấu trúc (gợn 100 Hz, hài áp lưới).

**Điều phải nói thật khi bị hỏi**

- Trên lưới méo THD áp 7,1%, TDD 5,10% (số 5,19%) hơi vượt giới hạn 5%. Hướng cải thiện: lọc Notch 100 Hz trên u_dc đo về (giảm H3), feedforward e_n hoặc thêm khâu cộng hưởng bậc 3, 5, 7 (giảm hài truyền từ lưới).
- Hệ số mạch đo là giả định; đây là mô phỏng, chưa nạp lên DSP thật, chưa xét thời gian chết và sai lệch tham số L, C.

---

## 8. Câu hỏi thầy có thể hỏi

1. Vì sao chọn f_s = 20 kHz bằng tần số PWM? (Một lần lấy mẫu mỗi chu kỳ đóng cắt, tại đáy sóng mang.)
2. Trễ 1,5 T_s gồm những gì và ảnh hưởng thế nào đến dự trữ pha? (Mất 27° tại 1 kHz.)
3. Điều kiện để dùng Tustin là gì, các khâu của nhóm có thỏa không? (f_s/f > 10; nhỏ nhất là vòng dòng f_s/f = 20.)
4. Tustin làm lệch tần số cộng hưởng bao nhiêu, có ảnh hưởng không? (0,001 Hz ở 50 Hz; |C(50 Hz)| vẫn 1771.)
5. Chuẩn hóa pu để làm gì khi đã có FPU? (Dễ kiểm soát tràn/giới hạn, hệ số độc lập với mạch đo, chuyển sang dấu phẩy tĩnh được.)
6. ADC 12 bit có đủ không? (1 LSB = 9,8 mA ≈ 0,08% dòng định mức; mô phỏng tắt lượng tử cho kết quả như nhau.)
7. Anti-windup là gì, nếu không có thì sao?
8. Làm sao biết bộ điều khiển vẫn ổn định sau khi rời rạc? (Tustin giữ ổn định; kiểm tra với trễ 1,5T_s: PM 60,0°, GM 10,4 dB như bản liên tục.)
9. Mô hình Simulink khác gì chạy trên DSP thật? (Chưa có thời gian chết, nhiễu đo, sai số linh kiện, thời gian tính thực.)
10. Đầu ra của PR là u_s hay u_L? (Là u_s*, đúng Hình 5.1 của bài giảng; e_n là nhiễu, PR tự bù ở 50 Hz.)
11. Vì sao sai lệch dòng trên sơ đồ là i_s − i_s*? (Chiều dương của i_s từ lưới vào cầu: L·di/dt = e_n − u_s, tăng u_s làm giảm i_s nên phải đảo dấu; bài giảng lấy chiều ngược lại.)
12. Vì sao dòng còn 3,4% hài bậc 3, giảm bằng cách nào? (Gợn 100 Hz của u_dc qua PI áp; giảm bằng vòng áp chậm hơn, tụ lớn hơn, hoặc lọc Notch 100 Hz.)
13. Vì sao khởi động sai lệch dòng tới 9,8 A? (Lúc cho phép, khâu cộng hưởng của PR chưa có thành phần e_n trong u_s*, cần khoảng 1 chu kỳ lưới để hình thành; đỉnh dòng ≈ biên độ định mức nên không quá dòng.)

---

## 9. Lộ trình học gợi ý

| Buổi | Nội dung | Kết quả cần đạt |
|---|---|---|
| 1 | Mục 1 + slide 5, 8, 11 | Tự vẽ lại sơ đồ hai vòng, giải thích đầu ra PR là u_s*, tính lại K_p, K_i vòng áp |
| 2 | Mục 2 | Viết được phương trình sai phân Tustin của khâu tích phân và PI |
| 3 | Mục 3 + slide 25–28, 34 | Tự tính lại 3 ví dụ ADC và CMPA/CMPB; giải thích T_d = 75 µs |
| 4 | Mục 4 + slide 29–33 | Tự tính hệ số biquad PR và SOGI từ tham số liên tục |
| 5 | Mục 5–6: mở `dsp_isr.m` và `AR_digital.slx` | Chỉ được từng bước của ngắt trong mã và trong mô hình |
| 6 | Mục 7–8: chạy `run_v7.m`, tập nói slide 37–39 | Trình bày được hai bảng kết quả và các kết luận |

Tài liệu gốc của môn để đọc thêm: bài giảng "Digital PE" (tr. 6–7: Tustin; tr. 43–47: chuẩn hóa, PI, PLL) và bài giảng "Control of DC_AC" (tr. 17–18: PR; tr. 25–29: chỉnh lưu tích cực một pha, SOGI-PLL).
