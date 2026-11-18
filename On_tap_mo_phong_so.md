# Ôn tập: kiến thức cần có để làm và trình bày phần mô phỏng điều khiển số

Tài liệu này hệ thống lại những gì cần nắm trước khi trình bày Phần 5 (slide 25–39 của `Active Rectifier_v6.pptx`).
Mỗi mục gồm: cần hiểu gì, công thức và con số của nhóm, xem ở đâu, và câu hỏi tự kiểm tra.

Thứ tự học đề xuất: mục 1 → 2 → 3 → 4 → 5 → 6 → 7. Mục 1–2 là nền (không có thì không giải thích được phần số), mục 3–6 là nội dung chính của bạn, mục 7 là cách đọc kết quả.

---

## 0. Bức tranh chung trong một đoạn

Phần 3 thiết kế bộ điều khiển **liên tục** (hàm truyền theo s). Phần 4 mô phỏng nó. Phần 5 trả lời câu hỏi: *khi đưa đúng bộ điều khiển đó vào vi điều khiển (lấy mẫu 20 kHz, ADC 12 bit, tính bằng phương trình sai phân, PWM số) thì kết quả có còn như cũ không, và phải chọn cách rời rạc hóa nào?*

Cấu trúc điều khiển của nhóm (bản v6) làm **đúng theo bài giảng Chương 4, Hình 5.15**: PI điện áp → nhân sin θ → PR dòng điện → `u_s*` → chia u_dc → m → PWM. Không có lọc Notch, không có feedforward.

Câu trả lời của nhóm: **còn như cũ** (TDD 3,49% so với 3,36% trên lưới 220 V; đáp ứng động trùng nhau), với điều kiện rời rạc hóa đúng cách ở các khâu nhạy pha/tần số là PR và SOGI. Trên lưới méo (THD áp 7,1%) cả hai bản đều có TDD hơi vượt 5% (5,12% liên tục, 5,24% số): đây là hạn chế của cấu trúc (PR chỉ khử e_n ở 50 Hz), không phải do số hóa.

Đường tín hiệu cần thuộc lòng (slide 26):

```
mạch lực → mạch đo (0–3 V) → ADC (0–4095) → chuẩn hóa (pu) → thuật toán (ngắt 50 µs)
        → hệ số điều chế m → ePWM (CMPA, CMPB) → driver → mạch lực
```

---

## 1. Nền tảng A: mạch lực và cấu trúc điều khiển (Phần 2–3)

**Cần hiểu**

- Cầu H là nguồn áp điều khiển được: `u_s = m·u_dc`, với −1 ≤ m ≤ 1.
- Cuộn cảm biến chênh lệch áp thành dòng: `L·di_s/dt = e_n − u_s`.
- Tụ DC cân bằng công suất: `C·du_dc/dt = m·i_s − i_tải`.
- Công suất một pha đập mạch ở 100 Hz ⇒ u_dc luôn có gợn 100 Hz (≈ 7 V đỉnh–đỉnh).
- Cấu trúc hai vòng (slide 5): u_dc đo về → PI điện áp (chậm) → biên độ dòng `I_m*` → nhân `sin θ` từ PLL → dòng đặt `i_s*` → PR dòng điện (nhanh) → `u_s*` → chia `u_dc` → `m` → PWM.
- **Đầu ra của PR là điện áp đặt của cầu H `u_s*`, không phải điện áp trên cuộn cảm.** Theo bài giảng (tr. 16, 25–26): đối tượng của vòng dòng là `G_iv(s) = i_s/u_s = 1/(Ls + r_L)`, còn e_n là **nhiễu** cộng vào sau u_s. PR có hệ số khuếch đại vô cùng tại 50 Hz nên tự tạo ra thành phần ≈ e_n trong u_s* và khử hết ảnh hưởng của nhiễu này ở 50 Hz. Vì vậy không cần đo e_n để cộng vào (feedforward).
- **Dấu của sai lệch dòng:** nhóm lấy chiều dương của i_s từ lưới vào bộ biến đổi (9.82): `L·di_s/dt = e_n − u_s`. Muốn tăng i_s phải **giảm** u_s, nên sai lệch đưa vào PR là `e_i = i_s − i_s*` (ghi chú dưới sơ đồ slide 5). Bài giảng lấy chiều dòng ngược lại (từ bộ biến đổi ra lưới) nên viết `i_s* − i_s`; hai cách là một.
- **Gợn 100 Hz và hài bậc 3 (slide 11):** gợn 100 Hz của u_dc đi qua K_pv vào `I_m*`, nhân với sin θ sinh ra hài bậc 3 trong dòng: `H3 ≈ K_pv·ΔV_pp/(4·Î_s)`. Đây là lý do vòng áp phải chậm: chọn T_ov = 25 ms để H3 ≈ 3,2% < 4% (với 20 ms là 4,0%, 15 ms là 5,3%).
- Khối chia u_dc tách vòng dòng khỏi biến động của u_dc (kể cả gợn 100 Hz).

**Con số của nhóm**

| Đại lượng | Giá trị |
|---|---|
| Lưới | 220 V, 50 Hz (đỉnh 311 V) |
| L, r_L, C_dc | 5 mH; 0,1 Ω; 2200 µF |
| u_dc đặt | 400 V |
| Công suất định mức | 2 kW (dòng đỉnh 12,86 A) |
| f_s = f_PWM | 20 kHz (T_s = 50 µs) |
| Vòng dòng | f_c = 1 kHz, PM = 60° (đã tính trễ 1,5T_s) |
| Vòng áp | T_ov = 25 ms, K_pv = 0,226 A/V, T_iv = 88 ms, f_c ≈ 6,4 Hz, PM 74–90°, GM 48 dB |
| PLL | 20 Hz |

**Tự kiểm tra**

1. Vì sao vòng dòng dùng PR chứ không dùng PI? (PI chỉ có hệ số khuếch đại vô cùng ở 0 Hz; dòng đặt là sin 50 Hz nên cần vô cùng tại 50 Hz.)
2. Gợn 100 Hz của u_dc gây hại gì và nhóm xử lý thế nào? (Lọt qua PI áp vào `I_m*` sinh hài bậc 3; nhóm chọn vòng áp chậm, T_ov = 25 ms, để H3 ≈ 3,4% < 4%.)
3. Vì sao u_dc = 400 V? (Phải lớn hơn đỉnh lưới 311 V, kể cả 342 V khi lưới +10%, vì |m| ≤ 1.)
4. Đầu ra của bộ PR là gì, vì sao không cần cộng e_n? (Là u_s*; e_n là nhiễu của vòng dòng, PR có khuếch đại vô cùng ở 50 Hz nên tự bù. Cái giá: hài của điện áp lưới không được bù, truyền sang dòng ≈ 0,7% dòng cho mỗi 1% hài áp.)

---

## 2. Nền tảng B: lý thuyết hệ rời rạc tối thiểu

**Cần hiểu**

- **Lấy mẫu:** tín hiệu chỉ được đọc mỗi T_s. Tần số cao nhất biểu diễn được là f_s/2 = 10 kHz (Nyquist).
- **Biến z:** `z⁻¹` nghĩa là "trễ một mẫu". Hàm truyền theo z tương đương một phương trình sai phân.
- **Ổn định:** hệ liên tục ổn định khi cực nằm bên trái trục ảo; hệ rời rạc ổn định khi **cực nằm trong đường tròn đơn vị** (|z| < 1). Quan hệ: `z = e^(sT_s)`.
- **ZOH (giữ bậc không):** đầu ra bộ điều khiển được giữ nguyên trong một chu kỳ. Đối tượng nhìn từ DSP phải rời rạc hóa theo ZOH.
- **Trễ = mất pha:** trễ T_d làm mất pha `360°·f·T_d` tại tần số f, không đổi biên độ.

**Ba cách xấp xỉ tích phân** (slide 29) — phải thuộc:

| Phương pháp | Thay s bằng | Phương trình tích phân | Đặc điểm |
|---|---|---|---|
| Euler lùi | `(z−1)/(z·T_s)` | `u_k = u_{k−1} + T_s·e_k` | Đơn giản, luôn ổn định, thêm giảm chấn |
| Euler tiến | `(z−1)/T_s` | `u_{k+1} = u_k + T_s·e_k` | Đơn giản, có thể mất ổn định |
| Tustin (hình thang) | `(2/T_s)·(z−1)/(z+1)` | `u_k = u_{k−1} + (T_s/2)(e_k + e_{k−1})` | Chính xác nhất, giữ ổn định, nhưng méo trục tần số |

- **Prewarp:** Tustin làm lệch tần số; prewarp hiệu chỉnh để đúng tuyệt đối tại **một** tần số chọn trước (50 Hz cho SOGI).
- **Quy tắc tỉ số f_s/f:** tần số đặc trưng của khâu càng thấp so với f_s thì cách rời rạc hóa càng ít quan trọng.

**Tự kiểm tra**

1. Viết phương trình sai phân của khâu tích phân `1/s` theo Euler lùi.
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
  Ví dụ PI áp: `heso_P = K_pv·U_dc,b/I_b = 0,2263×500/20 = 5,657`.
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

## 4. Rời rạc hóa từng bộ điều chỉnh (slide 29–33)

Nguyên tắc chọn của nhóm: **khâu nào quyết định pha/tần số tại một điểm thì phải rời rạc hóa chính xác; khâu tích phân thông thường thì Euler lùi là đủ.**

| Khâu | f đặc trưng | f_s/f | Cách chọn |
|---|---|---|---|
| Vòng áp (PI) | 6,4 Hz | 3142 | Euler lùi |
| PLL (PI + tích phân góc) | 20 Hz | 1000 | Euler lùi |
| PR (cộng hưởng) | 50 Hz | 400 | Hai khâu tích phân |
| SOGI | 50 Hz | 400 | Tustin + prewarp 50 Hz |
| Vòng dòng (tần số cắt) | 1 kHz | 20 | Chỉ còn ảnh hưởng của trễ |

### 4.1 PI điện áp (slide 30)

```
e(k)   = u_dc*(k) − u_dc(k)
u_p(k) = K_pv·e(k)
u_i(k) = u_i(k−1) + K_iv·T_s·e(k)
I_m*(k) = u_p(k) + u_i(k),   giới hạn 0…1 pu (0…20 A)
```

- K_pv = 0,226 A/V; K_iv = 2,57 A/(V·s). Sau chuẩn hóa: heso_P = 5,657; heso_I = 3,214·10⁻³.
- **Chống bão hòa tích phân (anti-windup):** khi đầu ra chạm giới hạn thì ngừng cộng tích phân, nếu không lúc khởi động tích phân phình to và gây vọt áp.

### 4.2 PR dòng điện (slide 31–32) — trọng tâm

- PR liên tục: `K_p + K_r·s/(s² + 2ω_rc·s + ω_1²)`. Trong DSP: k_p = 1,394; k_r = 485,8 (pu).
- Thay s trực tiếp bằng Euler **không dùng được**:
  - Euler lùi: đỉnh cộng hưởng tụt −4,9 dB (|C| tại 50 Hz còn 1006 thay vì 1771) ⇒ bám kém.
  - Euler tiến: cực có thể ra ngoài đường tròn đơn vị ⇒ mất ổn định.
- **Cấu trúc hai khâu tích phân** (theo bài giảng): một khâu Euler tiến, một khâu Euler lùi trong vòng cộng hưởng. Sai số của hai khâu bù nhau ⇒ đỉnh cộng hưởng đúng 50 Hz (lệch 0,0044 Hz), biên độ 1771 như liên tục, không cần tính tan(·).

```
v_pre(k) = v(k−1)
w(k)     = w(k−1) + T_s·v_pre(k)
u(k)     = K_r·e(k) − 2ω_rc·v_pre(k) − ω_1²·w(k)
v(k)     = v(k−1) + T_s·u(k)
u_s*(k)  = K_p·e(k) + cos θ_d·v_pre(k) − ω_1·sin θ_d·w(k),   e = i_s − i_s*
```

- **Bù trễ θ_d = 1,5·ω_1·T_s = 1,35°:** xoay pha đầu ra khâu cộng hưởng để bù trễ 1,5T_s. Ở 50 Hz gần như không đáng kể; quan trọng khi thêm khâu cộng hưởng cho hài bậc cao.

### 4.3 SOGI-PLL (slide 33)

- SOGI tạo ra tín hiệu cùng pha `v'` và vuông pha `qv'` từ e_n. **Pha của SOGI chính là pha của dòng đặt**, nên sai 1° ở đây là dòng lệch pha 1°.
- SOGI dùng Euler tiến/lùi: lệch +0,9° và −88,6° ⇒ PLL khóa lệch ≈ 1°.
- SOGI dùng Tustin + prewarp 50 Hz: đúng 0° và −90° ⇒ **chọn cách này**.
- PLL: Park → sai lệch `ε = e_q/e_d` → PI (Euler lùi) → tần số → tích phân ra góc θ (pu, 0…1).
- Chi tiết dễ sai: phép Park và `i_s*` phải dùng **cùng một góc θ(k−1)**; dùng góc sau cập nhật sẽ sớm pha 0,9°.

**Tự kiểm tra**

1. Vì sao PI áp dùng Euler lùi được mà PR thì không? (f_s/f = 3142 so với khâu cộng hưởng rất nhạy với vị trí cực.)
2. "Hai khâu tích phân" khác "thay s bằng Tustin" ở điểm nào về khối lượng tính toán?
3. SOGI rời rạc hóa sai thì chỉ tiêu nào xấu đi? (Lệch pha: 2,63° so với 1,52°, tức sớm thêm 1,1°.)
4. Vì sao PI áp dùng trực tiếp u_dc chưa lọc? (Theo bài giảng; gợn 100 Hz được hạn chế bằng cách chọn vòng áp chậm, T_ov = 25 ms.)

---

## 5. Kiểm tra ổn định trong miền z (slide 35)

**Cần hiểu**

- Đối tượng dòng điện `1/(Ls + r)` rời rạc theo ZOH: `G_iv(z) = 9,995·10⁻³/(z − 0,9990005)`.
  (Kiểm tra: T_s/L = 50·10⁻⁶/5·10⁻³ = 0,01; cực = e^(−r·T_s/L) = e^(−0,001).)
- Hàm truyền hở: `L_i(z) = G_PR(z)·z⁻¹·G_iv(z)`. Thừa số `z⁻¹` là trễ tính toán; nửa chu kỳ của PWM đã nằm trong ZOH.
- Kết quả:

| Vòng dòng | f_c (Hz) | PM | GM (dB) |
|---|---|---|---|
| Liên tục, trễ 1,5T_s | 1000 | 60,0° | 10,4 |
| Số, hai tích phân | 996 | 60,1° | 10,1 |
| Số, Tustin | 1004 | 59,9° | 10,0 |

- Cực vòng kín lớn nhất |z| = 0,9906 < 1 ⇒ ổn định.
- Vòng áp số (T_ov = 25 ms): f_c 6,3 Hz / PM 90° (100% tải); 6,5 Hz / 82° (50% tải); 6,6 Hz / 74° (tải công suất không đổi); GM 46,6 dB. PLL: PM 66°.
- Ý nghĩa: mô hình số trùng với thiết kế liên tục có trễ 1,5T_s ⇒ giả thiết ở Phần 3 là đúng.

**Tự kiểm tra**

1. PM và GM nói lên điều gì? Vì sao chọn PM = 60°?
2. Nếu bỏ quên `z⁻¹` trong mô hình thì PM tính ra sẽ lớn hơn hay nhỏ hơn thực tế?

---

## 6. Mô hình Simulink và mã chương trình ngắt (slide 36, Phụ lục E – slide 44)

**Các file cần biết** (thư mục `simulation/`)

| File | Vai trò |
|---|---|
| `AR_digital.slx` | Mô hình: mạch lực + bộ điều khiển số |
| `dsp_isr.m` | Chương trình ngắt: toàn bộ thuật toán, viết kiểu C, float32, biến pu |
| `dsp_par.m` | Tính các hệ số đã chuẩn hóa |
| `params_sim.m` | Tham số mạch lực và bộ điều khiển |
| `run_base.m` | Chạy tất cả kịch bản của bản v6 (liên tục + số, `sw_notch = 0`, `sw_ff = 0`, T_ov = 25 ms), xuất hình `figures/sim4b_*.png`, `figures/sim5b_*.png` và `results_base.txt` |
| `AR_cont.slx` | Bản liên tục (Phần 4) để so sánh |

**Mô hình mô phỏng những gì của phần cứng**

- ADC: lấy mẫu mỗi T_s tại đáy bộ đếm, lượng tử 12 bit, giới hạn 0…4095.
- Ngắt: khối gọi `dsp_isr.m` mỗi 50 µs.
- Thanh ghi so sánh nạp ở chu kỳ sau: khối `z⁻¹`.
- ePWM: bộ đếm 0…2500, nhánh a dẫn khi CTR < CMPA.

**Trình tự trong một lần ngắt** (đọc `dsp_isr.m` theo đúng thứ tự này)

1. Chuẩn hóa ba mã ADC về pu.
2. SOGI → `v'`, `qv'`.
3. PLL → góc θ.
4. PI điện áp → `I_m*`; nhân `sin θ` → `i_s*`.
5. PR dòng điện với `e = i_s − i_s*` → điện áp đặt của cầu H `u_s`.
6. Chia cho u_dc → m (giới hạn ±1).
7. Tính CMPA, CMPB.

Lưu ý: trong `dsp_isr.m` và mô hình vẫn còn nhánh Notch và feedforward (dùng cho bản v5) nhưng đã tắt bằng `sw_notch = 0`, `sw_ff = 0`. Mã viết `e = i_s* − i_s` rồi đổi dấu đầu ra (`us = −uL`), tương đương với `e = i_s − i_s*` trên slide.

**Tự kiểm tra**

1. Chỉ ra trong mô hình khối nào tạo ra trễ 1 T_s và khối nào tạo ra 0,5 T_s.
2. Tắt lượng tử ADC trong mô hình bằng cách nào? (Tham số `q_adc` trong `run_base.m`.)

---

## 7. Kịch bản mô phỏng và cách đọc kết quả (slide 37–39)

**Các chỉ tiêu cần định nghĩa được**

- **TDD:** tổng méo hài của dòng tính theo dòng định mức; giới hạn IEEE 1547 là 5% (và có giới hạn riêng cho từng bậc, 4% với bậc < 11).
- **H3 / H5 / H7:** biên độ hài bậc 3, 5, 7 theo % dòng định mức.
- **Lệch pha, PF:** góc giữa dòng và áp lưới; hệ số công suất.
- **Sụt áp / thời gian về ±1%:** đáp ứng của u_dc khi nhảy tải.

**Kịch bản:** lưới 220 V và lưới có hài (bậc 3, 5, 7 = 5%, 4%, 3%), 100% tải, nhảy tải 50% ↔ 100%, khởi động — giống hệt Phần 4 để so sánh được.

**Kết quả 1: số so với liên tục** (slide 37–38)

| Chỉ tiêu | Liên tục | Số |
|---|---|---|
| TDD, lưới 220 V | 3,36% | 3,49% |
| H3 / H5 / H7, lưới 220 V | 3,36 / 0,08 / 0,04% | 3,49 / 0,06 / 0,04% |
| TDD, lưới có hài | 5,12% | 5,24% |
| H3 / H5 / H7, lưới có hài | 3,59 / 2,87 / 2,26% | 3,55 / 2,94 / 2,50% |
| Lệch pha, lưới 220 V | 1,79° | 1,76° |
| PF, lưới 220 V / lưới có hài | 0,9989 / 0,9990 | 0,9988 / 0,9991 |
| Sụt áp khi tải 50→100% | 17,4 V | 17,4 V |
| Thời gian về ±1% | 202 ms | 202 ms |
| Vọt áp khi tải 100→50% | 18,4 V | 18,4 V |
| Sai lệch dòng lớn nhất khi khởi động | 9,8 A | 9,8 A |

Cách nói: "Bộ điều khiển số cho kết quả trùng với liên tục: TDD 3,49% so với 3,36% trên lưới 220 V, đáp ứng động giống hệt. Hài bậc 3 ≈ 3,4% là do gợn 100 Hz của u_dc đi qua PI áp, có ở cả hai bản và đúng như ước tính khi thiết kế (3,2%)."

Hai điểm phải giải thích được:

- **Lệch pha ≈ 1,8°** (dòng so với áp lưới) có ở cả bản liên tục: do gợn 100 Hz qua PI áp tạo thêm một thành phần 50 Hz vuông pha nhỏ, không phải do số hóa.
- **Lưới méo, TDD ≈ 5,1–5,2% (hơi vượt 5%)**: PR chỉ khử e_n tại 50 Hz nên hài bậc 5, 7 của điện áp lưới truyền sang dòng (≈ 0,7% dòng / 1% hài áp), cộng với H3 sẵn có. Từng bậc hài vẫn < 4%. Đây là kịch bản kiểm tra thêm, khắc nghiệt hơn đề bài (THD áp 7,1%).

**Kết quả 2: ảnh hưởng của từng lựa chọn khi số hóa** (lưới có hài, slide 39)

| Phương án | TDD | H3 / H5 / H7 (%) | Lệch pha |
|---|---|---|---|
| Liên tục | 5,12% | 3,59 / 2,87 / 2,26 | 1,55° |
| Số: PR hai tích phân + bù trễ, SOGI Tustin (chọn) | 5,24% | 3,55 / 2,94 / 2,50 | 1,52° |
| Số: PR Tustin + prewarp | 5,22% | 3,56 / 2,87 / 2,51 | 1,54° |
| Số: không bù trễ | 5,25% | 3,54 / 2,97 / 2,49 | 1,53° |
| Số: không lượng tử ADC | 5,24% | 3,57 / 2,89 / 2,52 | 1,51° |
| Số: SOGI Euler | 5,27% | 3,59 / 2,96 / 2,46 | **2,63°** |

Ba kết luận cần nói được:

1. PR hai tích phân hay Tustin, có bù trễ hay không, có lượng tử ADC hay không: TDD đổi ≤ 0,02% ⇒ không đáng kể ở f_s = 20 kHz.
2. Riêng SOGI rời rạc hóa bằng Euler làm dòng sớm pha thêm 1,1° ⇒ khâu quyết định pha phải dùng Tustin + prewarp.
3. Số hóa không làm thay đổi kết luận của Phần 4: hài còn lại là do cấu trúc (gợn 100 Hz, hài áp lưới), không phải do cách rời rạc hóa.

**Điều phải nói thật khi bị hỏi**

- Trên lưới méo THD áp 7,1%, TDD 5,12% (số 5,24%) hơi vượt giới hạn 5%. Hướng cải thiện: lọc Notch 100 Hz trên u_dc đo về (giảm H3), feedforward e_n hoặc thêm khâu cộng hưởng bậc 3, 5, 7 (giảm hài truyền từ lưới). Nhóm đã thử Notch + feedforward ở một bản khác (v5): TDD còn dưới 1%.
- Hệ số mạch đo là giả định; đây là mô phỏng, chưa nạp lên DSP thật, chưa xét thời gian chết và sai lệch tham số L, C.

---

## 8. Câu hỏi thầy có thể hỏi

1. Vì sao chọn f_s = 20 kHz bằng tần số PWM? (Một lần lấy mẫu mỗi chu kỳ đóng cắt, tại đáy sóng mang.)
2. Trễ 1,5 T_s gồm những gì và ảnh hưởng thế nào đến dự trữ pha? (Mất 27° tại 1 kHz.)
3. Vì sao không thay s bằng Euler cho bộ PR?
4. Prewarp là gì, vì sao chọn 50 Hz?
5. Chuẩn hóa pu để làm gì khi đã có FPU? (Dễ kiểm soát tràn/giới hạn, hệ số độc lập với mạch đo, chuyển sang dấu phẩy tĩnh được.)
6. ADC 12 bit có đủ không? (1 LSB = 9,8 mA ≈ 0,08% dòng định mức; mô phỏng tắt lượng tử cho kết quả như nhau.)
7. Anti-windup là gì, nếu không có thì sao?
8. Làm sao biết hệ số ổn định sau khi rời rạc? (Cực vòng kín |z| = 0,9906 < 1; PM 60,1°.)
9. Mô hình Simulink khác gì chạy trên DSP thật? (Chưa có thời gian chết, nhiễu đo, sai số linh kiện, thời gian tính thực.)
10. Đầu ra của PR là u_s hay u_L? (Là u_s*, đúng Hình 5.15 của bài giảng; e_n là nhiễu, PR tự bù ở 50 Hz.)
11. Vì sao sai lệch dòng trên sơ đồ là i_s − i_s*? (Chiều dương của i_s từ lưới vào cầu: L·di/dt = e_n − u_s, tăng u_s làm giảm i_s nên phải đảo dấu; bài giảng lấy chiều ngược lại.)
12. Vì sao dòng còn 3,4% hài bậc 3, giảm bằng cách nào? (Gợn 100 Hz của u_dc qua PI áp; giảm bằng vòng áp chậm hơn, tụ lớn hơn, hoặc lọc Notch 100 Hz.)
13. Vì sao khởi động sai lệch dòng tới 9,8 A? (Lúc cho phép, khâu cộng hưởng của PR chưa có thành phần e_n trong u_s*, cần khoảng 1 chu kỳ lưới để hình thành; đỉnh dòng 13,0 A ≈ biên độ định mức nên không quá dòng.)

---

## 9. Lộ trình học gợi ý

| Buổi | Nội dung | Kết quả cần đạt |
|---|---|---|
| 1 | Mục 1 + slide 5, 11 | Tự vẽ lại sơ đồ hai vòng, giải thích đầu ra PR là u_s*, trả lời 4 câu tự kiểm tra |
| 2 | Mục 2 | Viết được phương trình sai phân của tích phân theo 3 cách |
| 3 | Mục 3 + slide 25–28, 34 | Tự tính lại 3 ví dụ ADC và CMPA/CMPB; giải thích T_d = 75 µs |
| 4 | Mục 4 + slide 29–33 | Giải thích vì sao PR và SOGI cần cách rời rạc hóa riêng |
| 5 | Mục 5–6: mở `dsp_isr.m` và `AR_digital.slx` | Chỉ được từng bước của ngắt trong mã và trong mô hình |
| 6 | Mục 7–8: chạy `run_base.m`, tập nói slide 37–39 | Trình bày được hai bảng kết quả và ba kết luận |

Tài liệu gốc của môn để đọc thêm: bài giảng "Digital PE" (tr. 9: PR hai tích phân; tr. 43–47: chuẩn hóa, PI, PLL) và giáo trình mục 9.4 (chỉnh lưu tích cực một pha, SOGI-PLL).
