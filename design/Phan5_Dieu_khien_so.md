# PHẦN 5. THIẾT KẾ ĐIỀU KHIỂN SỐ

> Tiếp nối [Ly_thuyet_Phan1-3_va_goi_y_Phan5.md](Ly_thuyet_Phan1-3_va_goi_y_Phan5.md). Lý thuyết theo tài liệu *Điều khiển số cho bộ biến đổi điện tử công suất* (Digital PE, PGS. TS. Vũ Hoàng Phương).
> - Tính toán: [digital_part5.py](digital_part5.py) → [digital_output.txt](digital_output.txt).
> - Mô phỏng: [../simulation](../simulation): `build_model('dsp')` → `AR_digital.slx`, chương trình ngắt [dsp_isr.m](../simulation/dsp_isr.m), hệ số chuẩn hóa [dsp_par.m](../simulation/dsp_par.m), kịch bản [run_part5.m](../simulation/run_part5.m) → `results_part5.txt`.
>
> Đối tượng số hóa chính là **cấu trúc cơ sở theo bài giảng** (Phần 2–3: PI áp với $T_{ov}$ = 25 ms, PR, SOGI-PLL, đảo dấu, chia $u_{dc}$). Cấu trúc cải tiến ở Phần 4 (Notch 100 Hz + feedforward $e_n$) được số hóa ở **mục 5.10 – Mở rộng**; trong chương trình chỉ cần đặt `sw_notch = sw_ff = 1`.

---

## 5.1 Cấu trúc điều khiển trên DSP

![Cấu trúc DSP](figures/fig5_dsp_structure.png)

Theo Digital PE (tr. 43), toàn bộ thuật toán chạy trong **một chương trình ngắt ADC** với chu kỳ $T_s$:

1. **ADC 12 bit** đọc $i_s$, $e_n$, $u_{dc}$ (mã 0–4095).
2. **Chuẩn hóa** về số thực trong khoảng $(-1;1)$ theo giá trị lớn nhất của mạch đo.
3. **Thuật toán điều khiển** (float32, mọi biến ở dạng tương đối – pu).
4. **Đổi hệ số điều chế** $m$ sang số đếm so sánh của bộ PWM 16 bit: $out = in\cdot period$.

Vi điều khiển giả định: TMS320F28379D (FPU float32, TMU có sẵn hàm $\sin/\cos$ theo góc pu), xung nhịp PWM 100 MHz, đếm lên–xuống ⇒ TBPRD = 100 MHz/(2·20 kHz) = **2500**.

### Giản đồ thời gian

![Giản đồ thời gian](figures/fig5_timing.png)

- **$T_s$ = 1/$f_s$ = 50 µs** cho mọi mạch vòng (dòng, áp, PLL).
- **ADC được kích tại đáy bộ đếm** (CTR = 0). Với PWM đối xứng, tại thời điểm này dòng đúng bằng giá trị trung bình trong chu kỳ, nên không lẫn gợn đóng cắt và không cần lọc chống chồng phổ.
- **Giá trị so sánh mới nạp vào thanh ghi đệm (shadow) và có hiệu lực ở đáy kế tiếp** (trễ tính toán $z^{-1}$). Cộng với trễ trung bình 0,5$T_s$ của PWM, tổng trễ là $T_d$ = 1,5$T_s$ = 75 µs, đúng giả thiết khi tổng hợp PR ở Phần 3.

---

## 5.2 Chọn phương pháp gián đoạn hóa

Ba cách xấp xỉ tích phân (Digital PE tr. 4–7):

| Phương pháp | Xấp xỉ tích phân | Ánh xạ | Vùng ổn định ảnh của nửa trái mặt phẳng $s$ |
|---|---|---|---|
| Hình chữ nhật – **Euler lùi** | $u_{I,k}=u_{I,k-1}+\frac{T_s}{T_i}e_k$ | $s=\dfrac{z-1}{zT_s}$ | hình tròn tâm 0,5 bán kính 0,5 (nằm trong đường tròn đơn vị) |
| **Euler tiến** | $u_{I,k+1}=u_{I,k}+\frac{T_s}{T_i}e_k$ | $s=\dfrac{z-1}{T_s}$ | nửa mặt phẳng $\mathrm{Re}\,z<1$ (có thể ra ngoài đường tròn đơn vị) |
| Hình thang – **Tustin** | $u_{I,k}=u_{I,k-1}+\frac{T_s}{2T_i}(e_k+e_{k-1})$ | $s=\dfrac{2}{T_s}\dfrac{z-1}{z+1}$ | đúng bằng đường tròn đơn vị |

Bảng 3.1 của tài liệu (méo ≤ 3%): Euler cần $f_s/f>20$, Tustin cần $f_s/f>10$. Kiểm tra cho từng khâu:

| Khâu | Tần số đặc trưng $f$ | $f_s/f$ | Euler | Tustin | Chọn |
|---|---|---|---|---|---|
| Vòng dòng (tần số cắt) | 1 kHz | 20 | sát ngưỡng | đạt | – (tỉ lệ $K_p$ không phụ thuộc phương pháp) |
| PR (cộng hưởng) | 50 Hz | 400 | đạt | đạt | **hai khâu tích phân** (Euler tiến + Euler lùi, tr. 9) |
| SOGI | 50 Hz | 400 | đạt | đạt | **Tustin + prewarp 50 Hz** (pha của SOGI là pha của dòng đặt, mục 5.5) |
| Vòng PLL | 20 Hz | 1000 | đạt | đạt | **Euler lùi** (tr. 47) |
| Vòng áp ($T_{ov}$ = 25 ms) | 6,4 Hz | 3142 | đạt | đạt | **Euler lùi** (tr. 45) |
| *Mở rộng:* Notch (điểm chặn) | 100 Hz | 200 | đạt | đạt | Tustin + prewarp 100 Hz (mục 5.10) |

Ở vòng dòng, $f_s/f_c$ = 20 vừa đúng ngưỡng của Euler. Tuy nhiên tại 1 kHz bộ PR gần như chỉ còn khâu tỉ lệ $K_p$ (không phụ thuộc phương pháp gián đoạn hóa). Ảnh hưởng thật sự của lấy mẫu ở tần số này là **trễ** $1{,}5T_s$, và trễ này đã được tính khi thiết kế. Mọi khâu khác có $f_s/f\ge400$, nên dùng được các công thức Euler đơn giản của bài giảng.

Ngoại lệ là các khâu cần **đúng pha hoặc đúng tần số tại một điểm** (SOGI tại 50 Hz; Notch tại 100 Hz ở phần mở rộng). Với các khâu này, sai số cỡ $\omega T_s/2$ của Euler (≈ 1° ở 50 Hz) đi thẳng vào kết quả, nên dùng Tustin + prewarp.

---

## 5.3 Bộ điều chỉnh PI điện áp số

Liên tục (Phần 3, $T_{ov}$ = 25 ms): $I_m^*=\left(K_{pv}+\dfrac{K_{iv}}{s}\right)(u_{dc}^*-u_{dc})$, với $K_{pv}$ = 0,2263 A/V, $K_{iv}=K_{pv}/T_{iv}$ = 2,571 A/(V·s).

**Sai phân (Euler lùi, Digital PE tr. 45):**

$$\begin{cases}u_p(k)=K_{pv}\,e(k)\\ u_i(k)=u_i(k-1)+K_{iv}T_s\,e(k)\\ I_m^*(k)=u_p(k)+u_i(k)\end{cases}\qquad\Longleftrightarrow\qquad G_{PI}(z)=\frac{(K_{pv}+K_{iv}T_s)-K_{pv}z^{-1}}{1-z^{-1}}$$

**Chuẩn hóa (tr. 45–46):** chia hai vế cho giá trị lớn nhất của đại lượng ra và đại lượng vào:

$$u_p^{dsp}(k)=\underbrace{K_{pv}\frac{U_{dc,b}}{I_b}}_{heso\_P}e^{dsp}(k),\qquad
u_i^{dsp}(k)=u_i^{dsp}(k-1)+\underbrace{K_{iv}T_s\frac{U_{dc,b}}{I_b}}_{heso\_I}e^{dsp}(k)$$

với $heso\_P$ = 5,657, $heso\_I$ = 3,214·10⁻³; giới hạn $I_m^{*,dsp}\in[0;\,1]$ (= 0…20 A).

**Chống bão hòa tích phân.** Macro `PI_NORMAL_MACRO` của tài liệu chỉ giới hạn đầu ra, nên tích phân vẫn tiếp tục tăng khi đã bão hòa (windup). Trong `dsp_isr.m` dùng kiểu *clamping*: chỉ cập nhật $u_i$ khi đầu ra chưa bão hòa.

---

## 5.4 Bộ điều chỉnh PR dòng điện số

### a) Cấu trúc hai khâu tích phân (Digital PE tr. 9)

![Cấu trúc PR số](figures/fig5_pr_structure.png)

$G_{PR}(s)=K_p+\dfrac{K_r s}{s^2+2\omega_{rc}s+\omega_1^2}$ được thực hiện bằng hai khâu tích phân nối vòng. Khâu thứ nhất là Euler lùi $T_s/(1-z^{-1})$ nối tiếp $z^{-1}$, tức tương đương **Euler tiến**. Khâu thứ hai (hồi tiếp) là **Euler lùi**. Bài giảng dùng PR lý tưởng; ở đây thêm nhánh $2\omega_{rc}$ để giữ PR không lý tưởng của Phần 3. Thêm hai hệ số $\cos\theta_d$, $\omega_1\sin\theta_d$ ở đầu ra để **bù trễ**:

$$\begin{cases}
v_{pre}(k)=v(k-1)\\
w(k)=w(k-1)+T_s\,v_{pre}(k)\\
u(k)=K_r\,e(k)-2\omega_{rc}\,v_{pre}(k)-\omega_1^2\,w(k)\\
v(k)=v(k-1)+T_s\,u(k)\\
y(k)=K_p\,e(k)+\cos\theta_d\,v_{pre}(k)-\omega_1\sin\theta_d\,w(k)
\end{cases}$$

Hàm truyền tương đương:

$$G_{PR}(z)=K_p+\frac{K_rT_s\,z^{-1}\left[\cos\theta_d(1-z^{-1})-\omega_1T_s\sin\theta_d\right]}{(1-z^{-1})^2+2\omega_{rc}T_sz^{-1}(1-z^{-1})+\omega_1^2T_s^2z^{-1}}$$

Với PR lý tưởng ($\omega_{rc}=0$), mẫu số là $z^2-(2-\omega_1^2T_s^2)z+1$. Hai cực nằm **đúng trên đường tròn đơn vị** tại $\cos(\Omega T_s)=1-\omega_1^2T_s^2/2$, nên lệch tần số cộng hưởng chỉ khoảng $\omega_1^2T_s^2/24\approx10^{-5}$. Đây là lý do chọn cặp Euler tiến / Euler lùi: chính xác như Tustin + prewarp nhưng không cần tính hệ số theo tan.

Trong DSP dùng biến $x_2=\omega_1w$ để hai trạng thái có cùng bậc độ lớn (an toàn với float32).

**Bù trễ $\theta_d$.** Pha của khâu cộng hưởng tại $\omega_1$ được đẩy sớm một góc $\theta_d$. Chọn $\theta_d=1{,}5\,\omega_1T_s$ = 1,35° (bù đúng trễ $T_d$ tại 50 Hz). Với khâu cộng hưởng cơ bản, góc này rất nhỏ. Bù trễ trở nên quan trọng khi thêm khâu cộng hưởng sóng hài bậc $h$ (góc $h\cdot1{,}5\omega_1T_s$, ví dụ bậc 7 là 9,5°).

### b) So sánh các phương pháp ([digital_output.txt](digital_output.txt))

| Phương pháp | Tần số đỉnh | $\lvert G_{PR}\rvert$ tại 50 Hz | Pha 50 Hz | Pha 1 kHz |
|---|---|---|---|---|
| Liên tục | 50,0000 Hz | 1771 | 0,00° | −3,18° |
| Euler lùi (thay $s$) | 49,9937 Hz | **1006** | 0,03° | −3,13° |
| Euler tiến (thay $s$) | 50,0014 Hz | **8138** | 0,27° | −3,18° |
| Tustin không prewarp | 49,9990 Hz | 1771 | −0,12° | −3,16° |
| Tustin + prewarp 50 Hz | 50,0000 Hz | 1771 | 0,00° | −3,16° |
| **Hai tích phân (bài giảng), $\theta_d$ = 0** | 50,0044 Hz | 1771 | 0,06° | −3,18° |
| **Hai tích phân + bù trễ** | 50,0046 Hz | 1771 | 1,38° | −3,18° |

![PR số](figures/fig5_PR_discrete.png)

Nhận xét:
- Thay $s$ trực tiếp bằng Euler lùi làm tăng giảm chấn: đỉnh cộng hưởng còn 1006 (−4,9 dB), nên sai lệch xác lập ở 50 Hz tăng.
- Thay bằng Euler tiến làm giảm giảm chấn (8138). Với PR lý tưởng, Euler tiến đưa cực **ra ngoài đường tròn đơn vị**, tức mất ổn định (đúng như vùng ổn định ở bảng 5.2).
- Cấu trúc hai tích phân của bài giảng cho đáp ứng trùng với liên tục và với Tustin + prewarp. Tustin được giữ làm tùy chọn trong `dsp_isr.m` (`pr_method = 2`) để so sánh.

---

## 5.5 SOGI-PLL số

**SOGI.** PLL khóa góc $\hat\theta$ theo pha của cặp $(v', qv')$, và dòng đặt $i_s^*=I_m^*\sin\hat\theta$ nhận đúng góc này. Vì vậy **sai số pha của SOGI tại 50 Hz trở thành sai số pha của dòng lưới**. So sánh hai cách gián đoạn hóa ($a=\omega_0T_s$ = 0,01571):

| Cách gián đoạn hóa | Phương trình | $D$ tại 50 Hz | $Q$ tại 50 Hz |
|---|---|---|---|
| Cặp Euler tiến / Euler lùi (như PR) | $v'(k)=v'(k-1)+a[k(e(k)-v'(k-1))-qv'(k-1)]$; $qv'(k)=qv'(k-1)+a\,v'(k)$ | 1,000 ∠+0,90° | 1,000 ∠−88,65° |
| **Tustin + prewarp 50 Hz** (2 biquad) | $D(z)=\dfrac{0{,}010985(1-z^{-2})}{1-1{,}97779z^{-1}+0{,}97803z^{-2}}$; $Q(z)=\dfrac{8{,}628\cdot10^{-5}(1+z^{-1})^2}{\text{cùng mẫu}}$ | 1 ∠0° | 1 ∠−90° |

Mô phỏng (mục 5.9) xác nhận: với SOGI Euler, dòng **sớm pha thêm 1,1°** so với SOGI Tustin. Vì vậy chọn Tustin + prewarp cho SOGI.

**Thứ tự cập nhật góc.** Biến đổi Park ở mẫu $k$ dùng góc đang lưu $\theta(k-1)$, và PLL khóa sao cho $e_q=0$ với chính góc này. Dòng đặt phải dùng **cùng góc**. Nếu dùng góc sau khi NCO đã cập nhật, $\theta(k)=\theta(k-1)+\omega T_s$, thì $i_s^*$ sớm pha thêm $\omega_0T_s$ = 0,9°. Lỗi này được phát hiện khi mô phỏng và đã sửa trong `dsp_isr.m`.

**PLL** (Digital PE tr. 47). Sai lệch pha chuẩn hóa $\varepsilon=e_q/e_d$; tần số và góc ở dạng tương đối $f^{dsp}=f/F_b$, $\theta^{dsp}=\theta/2\pi\in[0;1)$:

$$\begin{cases}
y_i(k)=y_i(k-1)+heso\_I_{PLL}\,\varepsilon(k)\\
f^{dsp}(k)=f_0^{dsp}+heso\_P_{PLL}\,\varepsilon(k)+y_i(k)\qquad(\text{giới hạn }\pm30\text{ rad/s})\\
\theta^{dsp}(k)=\theta^{dsp}(k-1)+T_sF_b\,f^{dsp}(k)\quad(\text{trừ 1 khi}\ \ge1)
\end{cases}$$

với $heso\_P_{PLL}=K_{p,PLL}/(2\pi F_b)$ = 0,284, $heso\_I_{PLL}=K_{i,PLL}T_s/(2\pi F_b)$ = 1,257·10⁻³, $T_sF_b$ = 0,005. Góc pu dùng trực tiếp được với lệnh `__sinpuf32` của TMU.

---

## 5.6 Chuẩn hóa tín hiệu đo và PWM

**Giá trị lớn nhất của mạch đo (cơ sở chuẩn hóa)** và độ phân giải:

| Đại lượng | Dải đo | Chuẩn hóa ADC (tr. 44) | 1 LSB |
|---|---|---|---|
| $i_s$ (lưỡng cực) | ±$I_b$ = ±20 A | $(in-2048)/2^{12}\cdot2$ | 9,77 mA |
| $e_n$ (lưỡng cực) | ±$U_b$ = ±450 V | $(in-2048)/2^{12}\cdot2$ | 0,22 V |
| $u_{dc}$ (đơn cực) | 0…$U_{dc,b}$ = 500 V | $in/2^{12}$ | 0,12 V |
| Tần số | $F_b$ = 100 Hz | – | – |

**Hệ số đã chuẩn hóa** (quy tắc $heso=K\cdot IN_{max}/OUT_{max}$):

| Khâu | Hệ số | Giá trị |
|---|---|---|
| PI áp ($T_{ov}$ = 25 ms) | $heso\_P=K_{pv}U_{dc,b}/I_b$; $heso\_I=K_{iv}T_sU_{dc,b}/I_b$ | 5,657; 3,214·10⁻³ |
| PR dòng | $k_p=K_pI_b/U_b$; $k_r=K_rI_b/U_b$ | 1,3941; 485,81 |
| | $\omega_1T_s$; $2\omega_{rc}T_s$; $\cos\theta_d$; $\sin\theta_d$ | 0,015708; 3,14·10⁻⁴; 0,99972; 0,02356 |
| PI PLL | $heso\_P$; $heso\_I$ | 0,284; 1,257·10⁻³ |
| Khối chia | $m=u_s^{dsp}\,(U_b/U_{dc,b})/u_{dc}^{dsp}$ | $U_b/U_{dc,b}$ = 0,9 |

**PWM** (tr. 43): $CMPA=\frac{1+m}{2}\,TBPRD$, $CMPB=\frac{1-m}{2}\,TBPRD$. Nhánh a dẫn khi CTR < CMPA, nhánh b dẫn khi CTR < CMPB (PWM đơn cực). 1 LSB = 1/2500 = 0,04% ≈ 0,32 V điện áp ra.

---

## 5.7 Kiểm tra ổn định trong miền $z$

Đối tượng vòng dòng rời rạc hóa bằng **ZOH**, vì PWM giữ $m$ không đổi trong cả chu kỳ:

$$G_{iv}(z)=\frac{(1-e^{-r_LT_s/L})/r_L}{z-e^{-r_LT_s/L}}=\frac{9{,}995\cdot10^{-3}}{z-0{,}9990005},\qquad L_i(z)=G_{PR}(z)\,z^{-1}\,G_{iv}(z)$$

| Vòng dòng | $f_c$ | PM | GM |
|---|---|---|---|
| Liên tục, trễ $e^{-1{,}5sT_s}$ (thiết kế Phần 3) | 1000 Hz | 60,0° | 10,4 dB |
| Số: PR hai tích phân + bù trễ | 996 Hz | 60,1° | 10,1 dB |
| Số: PR hai tích phân, $\theta_d$ = 0 | 995 Hz | 60,1° | 10,1 dB |
| Số: PR Tustin + prewarp | 1004 Hz | 59,9° | 10,0 dB |

Cực vòng kín: $0{,}9905\pm j0{,}0128$ (cặp cộng hưởng, $\tau\approx$ 5,3 ms) và $0{,}509\pm j0{,}235$; max|z| = 0,9906 < 1 ⇒ **ổn định**. Mô hình số khớp với thiết kế liên tục có trễ $1{,}5T_s$, tức giả thiết trễ ở Phần 3 là đúng.

![Vòng dòng số](figures/fig5_current_loop_z.png)

| Vòng áp (PI Euler lùi · $T_{i,z}$ · $G_{v,ZOH}$, $T_{ov}$ = 25 ms) | $f_c$ | PM | GM |
|---|---|---|---|
| 100% tải | 6,3 Hz | 89,6° | 46,6 dB |
| 50% tải | 6,5 Hz | 82,0° | 46,6 dB |
| Tải công suất không đổi | 6,6 Hz | 74,2° | 46,6 dB |

Kết quả trùng với thiết kế liên tục ở Phần 3 (PM 90° / 82° / 74°). PLL: liên tục $f_c$ = 31,2 Hz, PM = 65,7°; số (PI + NCO Euler lùi) $f_c$ = 31,2 Hz, PM = 66,0°.

![Vòng áp số](figures/fig5_voltage_loop_z.png)

---

## 5.8 Chương trình ngắt (một chu kỳ $T_s$)

Mã đầy đủ: [dsp_isr.m](../simulation/dsp_isr.m) (viết theo phong cách C, biến float32). Với cấu trúc cơ sở `sw_notch = sw_ff = 0`; các dòng có `sw_notch`, `sw_ff` dành cho phần mở rộng. Dạng giả mã C:

```c
__interrupt void adca_isr(void)            // kích bởi ePWM tại CTR = 0, mỗi Ts = 50 us
{
    // 1. chuẩn hóa ADC
    is  = ((float)AdcResult.IS  - 2048.0f) * (2.0f/4096.0f);   // pu I_b
    en  = ((float)AdcResult.EN  - 2048.0f) * (2.0f/4096.0f);   // pu U_b
    udc =  (float)AdcResult.UDC * (1.0f/4096.0f);              // pu Udc_b
    // 2. SOGI (2 biquad Tustin prewarp 50 Hz) + PLL
    sd = BIQUAD(&sogiD, en);   sq = BIQUAD(&sogiQ, en);
    s  = __sinpuf32(th);   c = __cospuf32(th);       // góc θ(k-1): dùng cho cả Park và i_s*
    eq = sd*c + sq*s;   ed = fmaxf(sd*s - sq*c, 0.05f);
    PI_PLL(eq/ed);   f = f0 + PI_PLL.OUT;   th += TsFb*f;   if (th >= 1.0f) th -= 1.0f;
    // 3. (mở rộng) Notch 100 Hz (biquad DF-II chuyển vị)
    udcf = udc + sw_notch*(BIQUAD(&notch, udc) - udc);
    // 4. trình tự khởi động
    if (state == WAIT) { reset_controllers(); EPwmRegs.CMPA = EPwmRegs.CMPB = 0; return; }
    // 5. PI áp (Euler lùi, clamping) -> biên độ dòng đặt
    PI_CLAMP(&piv, vref - udcf);   iref = piv.OUT * s;
    // 6. PR hai tích phân + bù trễ
    e = iref - is;   vpre = x1;   x2 += w1Ts*vpre;
    x1 += Ts*(kr*e - 2*wrc*vpre - w1*x2);
    uL = kp*e + cos_thd*vpre - sin_thd*x2;
    // 7. đảo dấu (+ feedforward ở phần mở rộng), chia u_dc, ghi thanh ghi so sánh
    us = sw_ff*en - uL;
    m  = __fsat(us*Ub_Udcb/fmaxf(udc, udc_min), 1.0f, -1.0f);
    EPwm1Regs.CMPA.bit.CMPA = (Uint16)((1.0f + m)*0.5f*TBPRD);   // shadow -> có hiệu lực ở CTR = 0 kế tiếp
    EPwm2Regs.CMPA.bit.CMPA = (Uint16)((1.0f - m)*0.5f*TBPRD);
}
```

---

## 5.9 Mô phỏng kiểm chứng (cấu trúc cơ sở)

### Mô hình `AR_digital.slx`

![Mô hình bộ điều khiển số](../simulation/figures/sim5_model_ctrl.png)

- **Mạch lực, tải, kịch bản lưới:** giống Phần 4 (van IGBT/diode mặc định).
- **ADC:** lấy mẫu $T_s$ tại đáy bộ đếm; mã = offset + $x/X_{max}$·thang đo, lượng tử 1 mã, giới hạn 0…4095.
- **DSP ISR:** khối MATLAB Function gọi [dsp_isr.m](../simulation/dsp_isr.m). Toàn bộ thuật toán viết dạng sai phân, float32, biến pu; tham số `P_dsp` lấy từ [dsp_par.m](../simulation/dsp_par.m).
- **Shadow register $z^{-1}$:** khâu Unit Delay $T_s$ (CMP có hiệu lực ở chu kỳ sau).
- **ePWM 16 bit:** bộ đếm tam giác 0…2500; nhánh a dẫn khi CTR < CMPA, nhánh b dẫn khi CTR < CMPB.

### Kết quả ([results_part5.txt](../simulation/results_part5.txt))

**So với bộ điều khiển liên tục (Phần 4), cấu trúc cơ sở, 100% tải:**

| Chỉ tiêu | Liên tục – lý tưởng | **Số – lý tưởng** | Liên tục – có hài | **Số – có hài** |
|---|---|---|---|---|
| TDD | 3,36% | **3,49%** | 5,12% | **5,24%** |
| $H_3/H_5/H_7$ | 3,36/0,08/0,04% | 3,49/0,06/0,04% | 3,59/2,87/2,26% | 3,55/2,94/2,50% |
| Lệch pha / PF | 1,79° / 0,9989 | 1,76° / 0,9988 | 1,55° / 0,9990 | 1,52° / 0,9991 |
| Sụt áp / hồi phục (50→100%) | 17,4 V / 202 ms | 17,4 V / 202 ms | – | – |
| Vọt áp / hồi phục (100→50%) | 18,4 V / 192 ms | 18,4 V / 192 ms | – | – |
| Sai lệch dòng khi khởi động | 9,8 A | 9,9 A | 8,2 A | 8,3 A |

(50% tải: TDD số 1,75% lưới lý tưởng, 5,14% lưới có hài.)

![Phổ hài số – liên tục](../simulation/figures/sim5_cmp_spectrum.png)
![Đáp ứng động số – liên tục](../simulation/figures/sim5_cmp_loadstep.png)

**Ảnh hưởng của từng lựa chọn khi số hóa (cấu trúc cơ sở, lưới có hài, 100% tải):**

| Phương án | TDD | $H_3/H_5/H_7$ | Lệch pha | $\lvert i-i^*\rvert_{max}$ |
|---|---|---|---|---|
| Liên tục (Phần 4) | 5,12% | 3,59/2,87/2,26% | 1,55° | 1,25 A |
| **Số: PR hai tích phân + bù trễ, SOGI Tustin, ADC 12 bit** | 5,24% | 3,55/2,94/2,50% | 1,52° | 1,36 A |
| PR Tustin + prewarp | 5,22% | 3,56/2,87/2,51% | 1,54° | 1,37 A |
| Không bù trễ ($\theta_d$ = 0) | 5,25% | 3,54/2,97/2,49% | 1,53° | 1,37 A |
| Không lượng tử ADC | 5,24% | 3,57/2,89/2,52% | 1,51° | 1,34 A |
| SOGI Euler tiến/lùi | 5,27% | 3,59/2,96/2,46% | **2,63°** | 1,35 A |

**Nhận xét:**
1. **Số ≈ liên tục.** Chất lượng dòng và đáp ứng động gần như trùng (TDD lệch ≈ 0,1%). Lý do: trễ $1{,}5T_s$ đã nằm trong thiết kế PR (PM 60°, mục 5.7), và vòng áp, PLL có $f_s/f\ge1000$. Mọi đặc điểm của cấu trúc cơ sở giữ nguyên khi số hóa: $H_3$ ≈ 3,5% và lệch pha ≈ 1,5–1,8° do gợn 100 Hz qua PI áp; $H_5$, $H_7$ do hài áp lưới; lưới có hài làm TDD vượt nhẹ 5%.
2. **PR Tustin, bù trễ $\theta_d$, lượng tử ADC 12 bit:** TDD thay đổi ≤ 0,03%, tức không đáng kể ở $f_s$ = 20 kHz. Cấu trúc hai tích phân của bài giảng là đủ và đơn giản hơn.
3. **SOGI Euler làm dòng sớm pha thêm 1,1°** (2,63° so với 1,52°), đúng như phân tích ở mục 5.5. Các khâu quyết định pha phải dùng Tustin + prewarp.

---

## 5.10 Mở rộng: số hóa cấu trúc cải tiến (Notch 100 Hz + feedforward $e_n$)

Cấu trúc cải tiến được đề xuất và kiểm chứng ở Phần 4 (mục 4.4). Khi số hóa chỉ cần thêm hai khâu vào chương trình ngắt và đổi hệ số PI áp.

**Notch 100 Hz** – Tustin + prewarp tại $\omega_N=2\omega_1$ (biquad, DF-II chuyển vị, trên $u_{dc}$ đã chuẩn hóa):

$$G_N(z)=\frac{0{,}98454\,(1-1{,}99900z^{-1}+z^{-2})}{1-1{,}96810z^{-1}+0{,}96907z^{-2}}$$

Điểm không nằm **đúng 100,000 Hz** ($|G_N|$ ≈ 10⁻¹³). Nếu dùng Euler lùi, điểm không lệch về 99,98 Hz và chỉ còn suy giảm 30 dB, nên gợn không bị chặn hoàn toàn.

**PI áp với $T_{ov}$ = 15 ms:** $K_{pv}$ = 0,3771 A/V, $K_{iv}$ = 4,286 A/(V·s) ⇒ $heso\_P$ = 9,428, $heso\_I$ = 5,357·10⁻³. Vòng áp số có Notch: $f_c$ ≈ 10,5 Hz, PM 83,2° / 78,4° / 73,4° (100% / 50% / P = const), GM ≥ 39 dB.

**Feedforward $e_n$:** $u_s^{dsp}(k)=e_n^{dsp}(k)-u_L^{dsp}(k)$. Hai đại lượng cùng thang $U_b$ nên cộng trực tiếp. Do điện áp bù tới chậm $1{,}5T_s$, ở bậc $h$ còn lại phần chưa bù

$$\Delta_h=\left|1-e^{-jh\omega_1\cdot1{,}5T_s}\right|=2\sin(0{,}75\,h\,\omega_1T_s)\ :\quad 7\%\ (h=3),\ 12\%\ (h=5),\ 16\%\ (h=7).$$

Với lưới có 3% hài bậc 7: $0{,}03\cdot311\cdot0{,}165/|K_p+j7\omega_1L|$ ≈ 0,049 A ≈ 0,38% dòng định mức.

**Kết quả (100% tải):**

| Chỉ tiêu | Số, cơ sở – lý tưởng | Số, cải tiến – lý tưởng | Số, cơ sở – có hài | Số, cải tiến – có hài |
|---|---|---|---|---|
| TDD | 3,49% | **0,18%** (liên tục 0,14%) | 5,24% ✗ | **0,66%** (liên tục 0,38%) |
| $H_3/H_5/H_7$ | 3,49/0,06/0,04% | 0,05/0,03/0,07% | 3,55/2,94/2,50% | 0,32/0,40/0,38% |
| Lệch pha / PF | 1,76° / 0,9988 | −0,06° / 0,9999 | 1,52° / 0,9991 | −0,14° / 0,9972 |
| Sụt áp / hồi phục | 17,4 V / 202 ms | 12,3 V / 143 ms | 17,4 V / 202 ms | 12,3 V / 143 ms |
| Sai lệch dòng khi khởi động | 9,9 A | 4,7 A | 8,3 A | 3,0 A |

![Phổ hài: cơ sở – cải tiến (số)](../simulation/figures/sim5x_cmp_spectrum.png)

Nhận xét:
- Số hóa giữ nguyên hiệu quả của cấu trúc cải tiến:
  - TDD giảm từ 5,24% xuống 0,66% (lưới có hài);
  - lệch pha ≈ 0;
  - sụt áp giảm khoảng 30% và hồi phục nhanh hơn khoảng 60 ms.
- $H_5$, $H_7$ của bản số cao hơn bản liên tục do feedforward trễ $1{,}5T_s$: ước tính $H_7$ ≈ 0,38%, mô phỏng cũng ra 0,38%. Nếu cần có thể cải thiện bằng feedforward có bù pha (dự báo $e_n$ trước $1{,}5T_s$ từ SOGI) hoặc khâu cộng hưởng sóng hài; hiện tại đã đạt rất xa giới hạn.

---

## 5.11 Kết luận Phần 5

- Bộ điều khiển số được xây dựng đúng cấu trúc chương trình của tài liệu:
  - ADC 12 bit → chuẩn hóa → thuật toán pu (float32) → số đếm PWM 16 bit;
  - một ngắt mỗi 50 µs;
  - cập nhật PWM ở chu kỳ sau.
- **Chọn phương pháp theo $f_s/f$ và yêu cầu của từng khâu:**
  - PI áp, PI PLL và NCO dùng Euler lùi (tr. 45–47);
  - PR dùng cấu trúc hai khâu tích phân (tr. 9) có bù trễ;
  - SOGI dùng Tustin + prewarp vì cần đúng pha tại 50 Hz (Notch ở phần mở rộng cũng vậy).
- **Kiểm tra miền $z$** (cấu trúc cơ sở): vòng dòng PM 60,1°, GM 10,1 dB; vòng áp PM 74–90°, GM 46,6 dB; PLL PM 66°. Các giá trị này khớp thiết kế liên tục có trễ $1{,}5T_s$ ở Phần 3.
- **Mô phỏng ở mức thanh ghi** (ADC, ISR, shadow register, bộ đếm PWM):
  - cấu trúc cơ sở số cho kết quả gần như trùng bản liên tục (TDD 3,49% / 5,24%);
  - kết luận của Phần 4 giữ nguyên;
  - lỗi pha do SOGI Euler hoặc do dùng sai thứ tự cập nhật góc đã được phân tích và loại bỏ.
- **Mở rộng:** cấu trúc cải tiến số hóa đạt TDD 0,18% / 0,66%, PF ≈ 1. Khác biệt duy nhất so với bản liên tục (hài bậc 5, 7 do feedforward trễ) được giải thích định lượng.
- Mã `dsp_isr.m` viết theo phong cách C, có thể chuyển gần như trực tiếp sang chương trình ngắt của TMS320F28379D.
