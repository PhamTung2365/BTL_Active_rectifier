# Tổng hợp lý thuyết: Điều khiển chỉnh lưu tích cực 1 pha (EE4331)

Nguồn đối chiếu:

- **[CT]** *Control of DC_AC.pdf* (PELAB, bản 22/02/2025, 37 trang) — bản mới, dùng làm chuẩn.
- **[C4]** *Chap 4. Điều khiển các BBD DC-AC.pdf* (TS. Nguyễn Kiên Trung, 2021) — phần 1 pha (tr. 3–36) **trùng nội dung với [CT]**; [CT] chỉ bổ sung: bảng giới hạn hài IEEE 1547 / IEC 61727, dải lưới thử nghiệm (180–260 V, 47–63 Hz, THD áp ≤ 8%), ghi chú bộ lọc L/LCL. Phần 3 pha (tr. 37–85) không dùng.
- **[DPE]** *Digital PE.pdf* (PGS.TS Vũ Hoàng Phương) — điều khiển số, tr. 3–9 (gián đoạn hóa) và tr. 38–47 (triển khai DSP).

> Quy ước của bài giảng: chỉnh lưu tích cực = **nghịch lưu nguồn áp (NLNA) 1 pha làm việc nối lưới**, chiều dòng $i_s$ quy ước **từ bộ biến đổi ra lưới**.
> Phần cuối file (mục 9) liệt kê chỗ slide `Active Rectifier_v4.pptx` đang khác với bài giảng.

---

## 1. Mạch lực và mô tả toán học ([CT] tr. 3–4)

Cầu H gồm 4 van điều khiển hoàn toàn (MOSFET/IGBT), nối giữa lưới xoay chiều và bus DC.

Mô hình khóa chuyển mạch (mỗi nhánh là một khóa hai vị trí, $S_a, S_b \in \{-1, +1\}$):

$$u_{aN} = S_a\frac{U_{dc}}{2},\qquad u_{bN} = S_b\frac{U_{dc}}{2},\qquad u_{ab} = (S_a - S_b)\frac{U_{dc}}{2}$$

Giá trị trung bình trong một chu kỳ điều chế (trung bình ngắn hạn):

$$\bar u_{aN} = \frac{1}{T_s}\int_t^{t+T_s} u_{aN}\,dt = m_a\frac{U_{dc}}{2},\qquad
\bar u_{ab} = (m_a - m_b)\frac{U_{dc}}{2} = m\,U_{dc},\qquad -1 \le m \le 1$$

⇒ **Khâu PWM + cầu H có hệ số khuếch đại bằng 1** đối với $u_s^* = m\,U_{dc}$, khi bộ điều khiển chia $m = u_s^*/u_{dc}$.

## 2. Điều chế PWM ([CT] tr. 5–11)

| | Hai cực (bipolar) | Đơn cực (unipolar) |
|---|---|---|
| Điện áp ra | $\pm U_{dc}$ | $0, \pm U_{dc}$ |
| Sóng hài đầu tiên | quanh $f_s$ | quanh $2f_s$ (tần số hiệu dụng gấp đôi) |
| Gợn dòng | lớn hơn | nhỏ hơn (cùng $f_s$) |

Ví dụ bài giảng ($U_{dc}$ = 300 V, R = 5 Ω, L = 2 mH): đơn cực cho THD dòng 5,21%, hài tập trung quanh bậc 200 (= $2f_s/f_1$). **Cấu trúc chỉnh lưu tích cực trong bài giảng dùng điều chế đơn cực.**

## 3. Cấu trúc điều khiển chỉnh lưu tích cực ([CT] tr. 24, Hình 5.1)

```
u_dc* ─(+)─► [ĐC điện áp PI] ─► I* ─►(×)─► i_s* ─(+)─► [ĐC dòng PR] ─► u_s* ─► (÷ u_dc) ─► m ─► [PWM đơn cực] ─► cầu H
        (−)u_dc                      ▲            (−)i_s
                                 sin(θ) ◄─ [PLL] ◄─ e_n
```

| Khối | Chức năng |
|---|---|
| ĐC điện áp (PI) | sai lệch $u_{dc}^* - u_{dc}$ → biên độ dòng đặt |
| PLL (SOGI) | góc pha $\theta$ của lưới → $i_s^* = I^*\sin\theta$ (dòng đồng pha áp lưới, PF ≈ 1) |
| ĐC dòng điện (PR) | bám dòng sin 50 Hz, đầu ra là điện áp đặt $u_s^*$ của cầu H |
| Khối chia | $m = u_s^*/u_{dc}$ — tách vòng dòng khỏi biến động $u_{dc}$ |
| PWM | đơn cực |

Yêu cầu trong bài giảng ([CT] tr. 24): IEEE 1547 / IEC 61727 — hài dòng bậc lẻ: $h<11$: 4%; $11\le h<17$: 2%; $17\le h<23$: 1,5%; $23\le h<35$: 0,6%; $h\ge35$: 0,3%; **THD tổng 5%**. Lưới thử nghiệm: 180–260 V, 47–63 Hz, THD áp tối đa 8%. Bộ lọc L hoặc LCL (LCL: hàm truyền bậc 3, cần active/passive damping).

## 4. Mạch vòng dòng điện — bộ điều chỉnh PR

### 4.1. Hàm truyền đối tượng ([CT] tr. 25)

$$L\frac{di_s}{dt} = u_s - e_n
\;\Rightarrow\;
G_{iv}(s)\Big|_{e_n=0} = \frac{i_s(s)}{u_s(s)} = \frac{1}{Ls}
\quad\text{hoặc}\quad \frac{1}{Ls + r_L}\ \text{(có nội trở cuộn cảm)}$$

$e_n$ (điện áp lưới) đóng vai trò **nhiễu** tại tần số $\omega_1$.

### 4.2. Vì sao dùng PR ([CT] tr. 15–16)

$$y(s) = \frac{G_{dt}G_c}{1 + G_{dt}G_c}\,y^*(s) - \frac{G_{dt}}{1 + G_{dt}G_c}\,e_n(s)$$

Để triệt tiêu sai lệch tĩnh với lượng đặt sin và khử nhiễu $e_n$: $\;|G_c(j\omega_1)| = \infty$.

Xây dựng PR từ PI: thay $s \to s \mp jh\omega_1$ (thành phần thứ tự thuận/ngược) rồi cộng lại:

$$G_{PR}(s) = 2K_p + \frac{K_i}{s - jh\omega_1} + \frac{K_i}{s + jh\omega_1}
= K_{pr} + K_{ir}\frac{s}{s^2 + \omega_h^2}$$

### 4.3. Tính tham số PR — phương pháp $\omega_c$ – PM ([CT] tr. 17)

$$|G_{PR}(j\omega)| = \frac{\sqrt{K_{pr}^2(\omega_h^2-\omega^2)^2 + K_{ir}^2\omega^2}}{|\omega_h^2-\omega^2|},\qquad
\angle G_{PR}(j\omega) = \arctan\frac{K_{ir}\,\omega}{K_{pr}(\omega_h^2 - \omega^2)}$$

1. Chọn tần số cắt $f_c \le f_s/10$ ($\omega_c \gg \omega_h$).
2. Chọn dự trữ pha PM (người thiết kế chọn).
3. Góc pha cần có của PR tại $\omega_c$:
   $$A_c = PM - \left[\angle G_{dt}(j\omega_c) + 180^\circ\right]$$
4. Điều kiện biên độ (vì $\omega_c \gg \omega_h$):
   $$|G_{PR}(j\omega_c)| \simeq \sqrt{K_{pr}^2 + \frac{K_{ir}^2}{\omega_c^2}} = \frac{1}{|G_{dt}(j\omega_c)|}$$
5. Điều kiện pha:
   $$K_{ir} = \frac{\tan(A_c)\,K_{pr}\,(\omega_h^2 - \omega_c^2)}{\omega_c}$$

Giải 4 và 5 cùng lúc cho dạng gọn: $K_{pr} = \dfrac{\cos A_c}{|G_{dt}(j\omega_c)|}$, rồi $K_{ir}$ theo bước 5.

### 4.4. Lưu ý với PR ([CT] tr. 18)

**PR không lý tưởng** (khi tần số lưới dao động so với tần số cộng hưởng):

$$G_{PR}(s) = K_{pr} + \frac{2K_{ir}\,\omega_{PRc}\,s}{s^2 + 2\omega_{PRc}\,s + \omega_h^2}$$

Tại $\omega_h$ khuếch đại khâu cộng hưởng bằng $K_{ir}$ (hữu hạn); $\omega_{PRc}$ quyết định độ rộng dải. Ví dụ Bode: $\omega_{PRc} = 2\pi$ rad/s.

PR không cải thiện được góc pha; nếu PM không đủ thì thêm khâu bù sớm pha (lead):

$$G_{PR\_Lead}(s) = \left(K_{pr} + K_{ir}\frac{s}{s^2+\omega_h^2}\right)\frac{1 + s/\omega_z}{1 + s/\omega_p}$$

## 5. Mạch vòng điện áp DC — bộ điều chỉnh PI ([CT] tr. 26–27)

### 5.1. Mô hình tín hiệu nhỏ

Bỏ qua tổn thất bộ biến đổi, tải phía DC coi là $P_{load}$:

$$\frac{1}{2}C\frac{dv_C^2}{dt} = P_{load} - i_s v_g$$

Tuyến tính hóa quanh điểm làm việc $v_c = V_c + \tilde v_c$, $i_g = I_g + \tilde i_g$, $v_g = V_g + \tilde v_g$, bỏ các tích tín hiệu nhỏ bậc 2:

$$CV_c\frac{d\tilde v_c}{dt} = -(\tilde i_g V_g + \tilde v_g I_g)
\;\Rightarrow\;
\frac{\tilde v_c}{\tilde i_g}\Big|_{\tilde v_g = 0} = -\frac{V_g}{CV_c\,s}$$

- Đối tượng là **khâu tích phân**; dấu "−" do chiều dòng quy ước từ bộ biến đổi ra lưới.
- Giả thiết mạch vòng dòng kín là khâu tỉ lệ 1:1.
- *Ghi chú áp dụng 1 pha:* đầu ra PI nhân $\sin\theta$ nên là **biên độ** dòng; công suất trung bình $= E\,I/2$ ⇒ thay $V_g$ bằng $E/2$ (E là biên độ áp lưới) khi tính số.

### 5.2. Tổng hợp PI theo phương pháp gán cực (dạng chuẩn bậc 2)

Hàm truyền kín:

$$\frac{\tilde v_c}{\tilde v_c^*} = \frac{-\left(\frac{K_pV_g}{CV_c}s + \frac{K_iV_g}{CV_c}\right)}{s^2 - \left(\frac{K_pV_g}{CV_c}s + \frac{K_iV_g}{CV_c}\right)}
\;\Longleftrightarrow\;
G_2(s) = \frac{2\xi\omega_n s + \omega_n^2}{s^2 + 2\xi\omega_n s + \omega_n^2}$$

$$\boxed{K_p = -\frac{2\xi\omega_n\,V_cC}{V_g},\qquad K_i = -\omega_n^2\,\frac{V_cC}{V_g}}$$

$\xi$: hệ số tắt dần; $\omega_n$: tần số dao động riêng (người thiết kế chọn). Với quy ước dòng **từ lưới vào bộ biến đổi** (chế độ chỉnh lưu) thì đối tượng đổi dấu và $K_p, K_i$ dương.

**Áp dụng số cho đề bài** (E = 311,1 V, C = 2200 µF, V_dc = 400 V, ξ = 0,707): đối tượng $\dfrac{E/2}{CV_{dc}s} = \dfrac{176{,}8}{s}$.
Ràng buộc: gợn 100 Hz của $u_{dc}$ ($\Delta V_{pp} = P/(\omega_1 C V_{dc}) = 7{,}23$ V) đi qua $K_p$ sinh hài bậc 3 của dòng $H_3 \approx K_p\Delta V_{pp}/(4I_s)$ ⇒ cần $\omega_n$ nhỏ.

| $f_n$ | $K_p$ (A/V) | $K_i$ (A/(V·s)) | $H_3$ ước tính |
|---|---|---|---|
| 3 Hz | 0,151 | 2,01 | 2,1% |
| 4 Hz | 0,201 | 3,57 | 2,8% |
| 4,5 Hz | 0,226 | 4,52 | 3,2% |
| 5 Hz | 0,251 | 5,58 | 3,5% |

## 6. Vòng khóa pha SOGI-PLL ([CT] tr. 28–29)

### 6.1. Khối tạo điện áp β ảo (SOGI, Hình 5.4)

$$H_d(s) = \frac{e_{n\alpha}(s)}{e_n(s)} = \frac{k\omega s}{s^2 + k\omega s + \omega^2},\qquad
H_q(s) = \frac{e_{n\beta}(s)}{e_n(s)} = \frac{k\omega^2}{s^2 + k\omega s + \omega^2}$$

$\omega$: tần số cộng hưởng (lưới 50 Hz); $k$: quyết định giải thông của bộ lọc (bài giảng ghi $k = 0{,}71$). Tại $\omega$: $H_d = 1\angle0^\circ$, $H_q = 1\angle-90^\circ$ ⇒ hai tín hiệu trực giao.

### 6.2. PLL (Hình 5.3, 5.5, 5.6)

$e_{n\alpha}, e_{n\beta}$ → Park ($\alpha\beta \to dq$, dùng $\theta$) → $e_q$ → PI → $\omega = \omega_{ref} + \Delta\omega$ → tích phân → $\theta$.
Khâu so pha $E_n\sin(\Delta\theta) \approx \Delta\theta$ (tuyến tính hóa, chuẩn hóa biên độ):

$$G_\theta(s) = \frac{K_p s + K_i}{s^2 + K_p s + K_i}
\;\Longleftrightarrow\;
\frac{2\xi\omega_n s + \omega_n^2}{s^2 + 2\xi\omega_n s + \omega_n^2}
\;\Rightarrow\;
\boxed{K_p = 2\xi\omega_n,\quad K_i = \omega_n^2},\quad 0 < \xi < 1$$

Ví dụ áp dụng: $\xi = 0{,}707$, $\omega_n = 2\pi\cdot20$ ⇒ $K_p = 177{,}7$, $K_i = 15\,791$.

## 7. Ví dụ trong bài giảng ([CT] tr. 31–35)

R = 100 Ω, C = 1000 µF, L = 8 mH, $f_s$ = 5 kHz. PLL: $K_p$ = 1,01; $K_i$ = 19,906. Dòng: $K_p$ = 26,17; $K_i$ = 1610,2. Áp: $K_p$ = 3,636; $K_i$ = 18,1. Kết quả: $V_{dc}$ = 400 V, THD dòng 3,81% (hài bậc 3 ≈ 3,5% — do gợn 100 Hz, giống kết quả của nhóm).

---

## 8. Điều khiển số ([DPE])

### 8.1. Nguyên lý ([DPE] tr. 3, 43–44)

Chuỗi trên DSP, mỗi chu kỳ $T_s$:

```
Mạch đo (0–3 V) → ADC 12 bit (0–4095) → chuẩn hóa float (−1;1) → thuật toán → m ∈ (0;1) → CMP = m·Period → PWM 16 bit → driver
```

Chuẩn hóa ADC theo giá trị lớn nhất mạch đo ($I_{s,max}, U_{s,max}, U_{dc,max}$):

- Tín hiệu đơn cực: $out = \dfrac{in - offset}{2^{12}}$
- Tín hiệu lưỡng cực: $out = \dfrac{in - offset}{2^{12}}\cdot 2$

Tổ chức chương trình C2000 ([DPE] tr. 38–41): CPU khởi tạo ngoại vi, truyền thông, máy trạng thái (START/STOP/CONFIG/CHECKING); ngắt điều khiển (CLA Task 1) kích bởi PWM: đọc ADC → thuật toán (Clarke/Park/PLL/PI/PR) → cập nhật PWM.

### 8.2. Gián đoạn hóa ([DPE] tr. 4–7)

| Phương pháp | Xấp xỉ tích phân | Ánh xạ | Giới hạn méo 3% |
|---|---|---|---|
| Euler lùi (chữ nhật) | $u_{I,k} = u_{I,k-1} + \frac{T_s}{T_i}e_{k-1}$ | $s = \frac{z-1}{zT_s}$ | $f_s/f > 20$ |
| Euler tiến | $u_{I,k+1} = u_{I,k} + \frac{T_s}{T_i}e_k$ | $s = \frac{z-1}{T_s}$ | $f_s/f > 20$ |
| **Tustin (hình thang)** | $u_{I,k} = u_{I,k-1} + \frac{T_s}{2T_i}(e_k + e_{k-1})$ | $\boxed{s = \frac{2}{T_s}\frac{z-1}{z+1}}$ | $f_s/f > 10$ |

Tustin ánh xạ **toàn bộ nửa trái mặt phẳng s vào trong đường tròn đơn vị** ⇒ bộ điều khiển ổn định luôn cho bộ điều khiển số ổn định; trục $j\omega$ ánh xạ đúng lên đường tròn đơn vị ⇒ khâu cộng hưởng không bị thêm/bớt tắt dần.

**→ Trong bài thuyết trình chỉ dùng Tustin** (yêu cầu của giảng viên).

### 8.3. PI rời rạc theo Tustin ([DPE] tr. 6)

$$u_{PI,k} = u_{PI,k-1} + K_P\left[e_k - e_{k-1} + \frac{T_s}{2T_i}(e_k + e_{k-1})\right]$$

Với $K_i = K_P/T_i$:

$$u_k = u_{k-1} + \left(K_P + \frac{K_iT_s}{2}\right)e_k - \left(K_P - \frac{K_iT_s}{2}\right)e_{k-1}
\quad\Longleftrightarrow\quad
G_{PI}(z) = \frac{\left(K_P + \frac{K_iT_s}{2}\right) - \left(K_P - \frac{K_iT_s}{2}\right)z^{-1}}{1 - z^{-1}}$$

Chống bão hòa: dạng gia số này chỉ cần **giới hạn $u_k$ rồi lưu giá trị đã giới hạn** làm $u_{k-1}$ cho bước sau — tích phân không tự tăng khi bão hòa.

### 8.4. Khâu bậc 2 (PR, SOGI) theo Tustin

Thay $s = K\frac{z-1}{z+1}$, $K = 2/T_s$:

**PR (không lý tưởng)** $\;G(s) = K_{pr} + \dfrac{K_r s}{s^2 + 2\omega_{rc}s + \omega_1^2}$ (với $K_r = 2K_{ir}\omega_{PRc}$):

$$a_0 = K^2 + 2\omega_{rc}K + \omega_1^2,\quad
b_0 = \frac{K_rK}{a_0},\ b_1 = 0,\ b_2 = -b_0,\quad
a_1 = \frac{2(\omega_1^2 - K^2)}{a_0},\quad
a_2 = \frac{K^2 - 2\omega_{rc}K + \omega_1^2}{a_0}$$

$$y_r(k) = b_0\left[e(k) - e(k-2)\right] - a_1y_r(k-1) - a_2y_r(k-2),\qquad u_s^*(k) = K_{pr}e(k) + y_r(k)$$

Số liệu đề bài ($T_s$ = 50 µs, $K_r$ = 10 931, $\omega_{rc} = \pi$): $b_0$ = 0,27321; $a_1$ = −1,999439; $a_2$ = 0,999686.

**SOGI** ($k = \sqrt2$, $\omega = 100\pi$): $a_0 = K^2 + k\omega K + \omega^2$,

- $H_d$: $b_0 = k\omega K/a_0 = 0{,}010985$, $b_1 = 0$, $b_2 = -b_0$
- $H_q$: $b_0 = b_2 = k\omega^2/a_0 = 8{,}627\cdot10^{-5}$, $b_1 = 2b_0$
- chung: $a_1 = -1{,}977787$, $a_2 = 0{,}978031$

**Méo tần số (warping) của Tustin:** tần số tương tự $\omega_a$ hiện ra ở tần số số $\omega_d = \frac{2}{T_s}\arctan\frac{\omega_aT_s}{2}$. Với $f_s/f_1 = 400$: đỉnh cộng hưởng 50 Hz dời về **49,999 Hz** (lệch 0,001 Hz) — không đáng kể so với dải $\omega_{rc}$ = π rad/s (±0,5 Hz) ⇒ Tustin thường là đủ, không cần prewarp. (Prewarp chỉ là Tustin với $K = \omega_1/\tan(\omega_1T_s/2)$ thay cho $2/T_s$, nếu muốn đỉnh đúng 50,000 Hz.)

**Tích phân góc PLL** theo Tustin: $\theta_k = \theta_{k-1} + \frac{T_s}{2}(\omega_k + \omega_{k-1})$.

### 8.5. Chuẩn hóa hệ số ([DPE] tr. 45–46)

Biến trong DSP chia cho giá trị cơ sở (giá trị lớn nhất của mạch đo). Với PI áp (vào $u_{dc}$, ra dòng):

$$heso\_P = K_P\frac{U_{dc,max}}{I_{s,max}},\qquad heso\_I = K_iT_s\frac{U_{dc,max}}{I_{s,max}}$$

(macro `PI_NORMAL_MACRO`: `heso_P = Kp·IN_max/OUT_max`, `heso_I = Ki·Ts·IN_max/OUT_max`, đầu ra giới hạn ±1). Khi dùng Tustin, hệ số tích phân là $K_iT_s/2$ nhân với $(e_k + e_{k-1})$.

### 8.6. PR trong tài liệu số ([DPE] tr. 9)

Bài giảng vẽ PR dạng **hai khâu tích phân** ($K_I$ → $\frac{1}{s}$, hồi tiếp $\omega_1^2\frac{1}{s}$), bản số dùng $\frac{T_s}{1-z^{-1}}$ (ghi "Backward-Euler") và khâu bù trễ $\cos\theta_d$, $\omega_1\sin\theta_d$. **Đây là phương pháp Euler — không dùng trong bài thuyết trình** theo yêu cầu chỉ dùng Tustin; thay bằng biquad Tustin ở mục 8.4.

---

## 9. Đối chiếu slide `Active Rectifier_v4.pptx` với bài giảng

### Khớp với bài giảng

- Cấu trúc hai mạch vòng (slide 5–6): PI áp → × sinθ → PR dòng → $u_s^*$ → chia $u_{dc}$ → PWM đơn cực — đúng Hình 5.1.
- Đối tượng vòng dòng $G_{iv} = 1/(Ls + r_L)$ (slide 8) — đúng [CT] tr. 25.
- Tính PR (slide 9): $A_c$, $K_p = \cos A_c/|G_{dt}|$, $K_r = \tan(-A_c)K_p(\omega_c^2 - \omega_1^2)/\omega_c$ — tương đương công thức [CT] tr. 17 (đã kiểm tra lại: $K_p$ = 31,37; $K_r$ = 10 931). $f_c$ = 1 kHz ≤ $f_s/10$ ✓.
- PLL PI $K_p = 2\xi\omega_n$, $K_i = \omega_n^2$ (slide 12) — đúng [CT] tr. 29.
- Tiêu chí IEEE 1547, kịch bản lưới méo THD áp 7,1% (< 8% của bài giảng) ✓.

### Khác bài giảng — cần sửa hoặc nói rõ

| # | Slide | Hiện tại | Bài giảng | Đề xuất |
|---|---|---|---|---|
| 1 | 7, 8, 44 | Chiều $i_s$ từ lưới vào bộ biến đổi; $L\,di_s/dt + r_Li_s = -mv_{dc} + e_n$; sai lệch $e = i_s - i_s^*$ | $L\,di_s/dt = u_s - e_n$, chiều từ bộ biến đổi ra lưới; sai lệch $i_s^* - i_s$ | Viết lại theo quy ước bài giảng, hoặc giữ nhưng ghi rõ “đổi chiều $i_s$ ⇒ đối tượng vòng áp đổi dấu, $K_p, K_i$ dương” |
| 2 | 8, 11, 42 | Vòng áp: đối tượng quán tính bậc 1 $K_v/(T_vs+1)$ (tải R), PI bù hằng số thời gian $T_{iv} = T_v$, $T_{ov}$ = 25 ms — theo giáo trình (9.87)–(9.90) | Đối tượng tích phân $-V_g/(CV_cs)$, PI gán cực bậc 2 ($\xi$, $\omega_n$) | Thay bằng phương pháp bài giảng (mục 5.2). Với $\xi$ = 0,707, $f_n$ = 4,5 Hz ⇒ $K_p$ = 0,226 (bằng giá trị cũ), $K_i$ = 4,52 (cũ 2,57) — cần chạy lại mô phỏng |
| 3 | 9, 13 | $G_{PR} = K_p + K_r s/(s^2 + 2\omega_{rc}s + \omega_1^2)$ | $K_{pr} + 2K_{ir}\omega_{PRc}s/(s^2 + 2\omega_{PRc}s + \omega_h^2)$ | Cùng hàm truyền, khác ký hiệu: $K_{ir} = K_r/(2\omega_{rc})$ = 1740. Nên viết theo dạng bài giảng |
| 4 | 9, 10 | Thêm trễ số $1{,}5T_s$ vào $G_{dt}$ | Bài giảng không xét trễ | Giữ được (mở rộng hợp lý, PM 60° có tính trễ) nhưng nói rõ là bổ sung so với bài giảng |
| 5 | 12, 13 | SOGI $k = \sqrt2$ ($\xi = 1/\sqrt2$, dạng $2\xi\omega_n$) | $k\omega$ với $k$ = 0,71 | Viết SOGI theo dạng $k\omega$ của bài giảng; nêu lý do chọn $k$ = √2 (giá trị phổ biến) hoặc đổi sang 0,71 như bài giảng |
| 6 | 7–13, 41 | Trích công thức theo giáo trình 2019 “(9.82)…(9.109)”, “mục 9.4.2” | Bài giảng [CT] | Đổi tham chiếu sang trang bài giảng ([CT] tr. 17, 25–29) |
| 7 | 29 | Bảng chọn Euler lùi / Euler tiến / Tustin cho từng khâu | Chỉ dùng Tustin | Bỏ bảng so sánh; chỉ còn: “mọi khâu rời rạc bằng Tustin, $f_s/f$ ≥ 20 > 10” |
| 8 | 30 | PI áp sai phân Euler lùi | Tustin | Viết lại theo mục 8.3 |
| 9 | 31, 32 | PR hai tích phân (Euler) + bù trễ $\theta_d$; bảng so sánh 5 phương pháp | Tustin | Thay bằng biquad Tustin (mục 8.4); bỏ bảng so sánh, có thể giữ 1 dòng “warping 0,001 Hz ⇒ không cần prewarp” |
| 10 | 33 | So sánh SOGI Euler với Tustin; PLL & NCO Euler lùi | Tustin | Chỉ giữ SOGI Tustin; PI PLL và tích phân góc theo Tustin |
| 11 | 34 | Hệ số chuẩn hóa: $\omega_1T_s$, $\cos\theta_d$, $\sin\theta_d$, Euler | Tustin | Thay bằng hệ số biquad PR/SOGI và $heso\_I = K_iT_s/2$ |
| 12 | 35, 36, 39 | Bảng “hai tích phân / Tustin”; tùy chọn “SOGI Euler”, “tắt bù trễ” | Tustin | Chỉ giữ dòng Tustin. Kiểm tra z dùng mô hình ZOH của **đối tượng** — đây không phải cách rời rạc bộ điều khiển nên giữ được, nhưng cần nói rõ |
| 13 | 37–40, 44 | Kết quả số và kết luận ghi “PR hai khâu tích phân; SOGI Tustin + prewarp” | Tustin | Chạy lại mô phỏng số với toàn bộ Tustin, cập nhật số liệu và giả mã ISR |
