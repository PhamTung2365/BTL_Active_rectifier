# Thiết kế hệ thống điều khiển chỉnh lưu tích cực 1 pha (EE4331 – Bài 26)

> Nội dung Phần 1–3 (lý thuyết, tính toán) và Phần 4 (mô phỏng, thư mục [../simulation](../simulation)). Phần 5 (điều khiển số) ở [Phan5_Dieu_khien_so.md](Phan5_Dieu_khien_so.md).
> Mọi con số trong tài liệu đều được tính bởi [design_calc.py](design_calc.py) (kết quả in ở [design_output.txt](design_output.txt)); tham số cho Simulink nằm trong [params_active_rectifier.m](params_active_rectifier.m).
> Tài liệu tham chiếu: giáo trình *"Mô hình hóa và điều khiển điện tử công suất"* (2019), chương 9 (gọi tắt **[GT]**, số công thức như (9.85)); bài giảng *"Thiết kế điều khiển tuyến tính cho bộ biến đổi nghịch lưu nguồn áp một pha"* – PGS.TS Vũ Hoàng Phương (gọi tắt là **[BG]**, số trang ghi theo slide).

**Quy ước dấu dùng xuyên suốt:** dòng $i_s$ có chiều **từ lưới vào bộ biến đổi** (quy ước "động cơ"), nên công suất $P>0$ nghĩa là lấy từ lưới nạp cho bus DC. [BG] dùng quy ước ngược lại (dòng đi ra lưới, chế độ nghịch lưu), vì vậy ở [BG] tr.26–27 hàm truyền vòng áp và $K_p, K_i$ mang dấu âm. Với quy ước của chúng ta, mọi hệ số đều dương.

---

## PHẦN 1. BÀI TOÁN THIẾT KẾ

### 1.1 Yêu cầu thiết kế

| Thông số | Ký hiệu | Giá trị |
|---|---|---|
| Điện áp lưới | $U_s$ | 220 V ± 10% (198 … 242 V rms) |
| Tần số lưới | $f$ | 50 Hz ± 1% (49,5 … 50,5 Hz) |
| Công suất thiết kế | $S$ | 2 kVA (PF = 1 ⇒ $P$ = 2 kW) |
| Cuộn cảm lọc | $L$, $r_L$ | 5 mH, 0,1 Ω |
| Tụ bus DC | $C_{dc}$ | 2200 µF |
| Điện áp một chiều | $V_{dc}$ | 400 V |
| Tần số đóng cắt (tự chọn) | $f_s$ | **20 kHz**, điều chế đơn cực |

**Mục tiêu điều khiển:**
1. Giữ điện áp bus DC $v_{dc}$ ổn định ở 400 V khi tải thay đổi và điện áp lưới dao động ±10%.
2. Dòng lưới $i_s$ hình sin, **đồng pha** với điện áp lưới $e_n$ (hệ số công suất ≈ 1), THD thấp (IEEE 1547 / IEC 61727: THD < 5%, sóng hài bậc $h<11$ < 4% – [BG] tr.24).
3. Bám đồng bộ lưới trong dải tần số 49,5 … 50,5 Hz.

### 1.2 Sơ đồ mạch lực

![Sơ đồ mạch lực](figures/fig_power_circuit.png)

Cầu H gồm 4 IGBT kèm diode ngược ($S_1$…$S_4$). Nhánh AC gồm lưới $e_n$, điện trở $r_L$ và cuộn cảm $L$ nối vào hai điểm giữa cầu a, b. Phía DC gồm tụ $C_{dc}$ và tải.

**Bộ lọc L hay LCL?** Đề bài cho bộ lọc L (5 mH); so sánh để trả lời câu hỏi của bài giảng:

| | Bộ lọc L | Bộ lọc LCL ($L_1$–$C_f$–$L_2$) |
|---|---|---|
| Suy giảm sóng hài đóng cắt | −20 dB/dec | −60 dB/dec sau tần số cộng hưởng ⇒ cùng mức gợn chỉ cần tổng điện cảm nhỏ hơn nhiều (rẻ, nhỏ, sụt áp trên cuộn cảm nhỏ hơn) |
| Đối tượng điều khiển | Bậc 1, $1/(Ls+r_L)$ — ổn định dễ, thiết kế PR đơn giản | Bậc 3, có đỉnh **cộng hưởng** $f_{res}=\frac{1}{2\pi}\sqrt{\frac{L_1+L_2}{L_1L_2C_f}}$ ⇒ cần **giảm chấn** (thụ động: điện trở nối tiếp $C_f$, gây tổn hao; hoặc tích cực: phản hồi dòng tụ) |
| Nhạy với lưới | Ít nhạy với trở kháng lưới | $f_{res}$ dịch theo điện cảm lưới, có thể mất ổn định với lưới yếu |
| Phù hợp | Công suất nhỏ, $f_s$ cao (như đề bài: 2 kVA, 20 kHz) | Công suất lớn, $f_s$ thấp, yêu cầu hài khắt khe |

Với 2 kVA và $f_s$ = 20 kHz, gợn dòng của bộ lọc L đã đủ nhỏ (mục 1.3) nên giữ **bộ lọc L** — đơn giản và chắc chắn ổn định.

### 1.3 Tính toán, kiểm tra các phần tử mạch lực

**a) Dòng điện lưới và tải định mức**

$$I_s=\frac{P}{U_s}=\frac{2000}{220}=9{,}09\ \text{A}\quad(\hat I_s=12{,}86\ \text{A})$$

$$I_{s,\max}=\frac{P}{U_{s,\min}}=\frac{2000}{198}=10{,}10\ \text{A}\quad(\hat I_{s,\max}=14{,}28\ \text{A})$$

$$R_{tải}=\frac{V_{dc}^2}{P}=80\ \Omega,\qquad I_{tải}=\frac{P}{V_{dc}}=5\ \text{A}$$

**b) Chọn tần số đóng cắt và kiểu điều chế**

Với điều chế **đơn cực** (unipolar, [BG] tr.5–7) điện áp $u_{ab}$ nhảy giữa $0$ và $\pm V_{dc}$, gợn dòng có tần số $2f_s$. Đập mạch dòng đỉnh–đỉnh lớn nhất (khi $|e_n| = V_{dc}/2$):

$$\Delta I_{pp,\max}^{unipolar}=\frac{V_{dc}}{8Lf_s}=\frac{400}{8\cdot 5\cdot10^{-3}\cdot 20\cdot10^{3}}=0{,}5\ \text{A}\ (\approx 3{,}9\%\ \hat I_s)$$

So sánh: điều chế lưỡng cực cho $\Delta I_{pp}=V_{dc}/(2Lf_s)=2$ A, lớn gấp 4 lần ⇒ chọn đơn cực.

Lý do chọn $f_s = 20$ kHz:
- nằm ngoài dải nghe được, gợn dòng nhỏ (0,5 A) với $L$ = 5 mH cho sẵn;
- IGBT 650 V dòng tốc độ cao làm việc tốt ở 20 kHz, tổn hao đóng cắt chấp nhận được ở 2 kW;
- cho phép băng thông vòng dòng ~1 kHz mà vẫn còn dự trữ cho trễ của điều khiển số (Phần 5): $f_{ci}=1\text{ kHz}=f_s/20 \le f_s/10$ ([BG] tr.25).

**c) Đập mạch điện áp 100 Hz trên bus DC**

Công suất tức thời phía lưới khi $\cos\varphi=1$: $p(t)=e_n i_s = P\,(1-\cos 2\omega t)$. Thành phần $-P\cos 2\omega t$ do tụ gánh:

$$\Delta V_{dc,pp}\approx\frac{P}{\omega C_{dc}V_{dc}}=\frac{2000}{314{,}16\cdot 2200\cdot10^{-6}\cdot 400}=7{,}23\ \text{V}\ (1{,}8\%\ V_{dc})$$

⇒ $C_{dc}$ = 2200 µF đạt yêu cầu (< 2%). Tuy nhiên gợn 100 Hz này **phải được lọc trước khi vào bộ điều chỉnh áp** (xem Phần 2, 3.5).

**d) Kiểm tra điện áp bus DC / hệ số điều chế**

Điện áp phía AC bộ biến đổi cần tạo (phasor, dòng đồng pha lưới):

$$\underline U_s=\underline E_n-(r_L+j\omega L)\,\underline I_s$$

Trường hợp xấu nhất $U_s$ = 242 V, $f$ = 50,5 Hz, $P$ = 2 kW: $|\underline U_s|\sqrt2 = 341{,}6$ V, lệch pha −3,1° so với $e_n$

$$m_{\max}=\frac{341{,}6}{400}=0{,}854<1$$

Còn ~15% dự trữ điện áp cho quá trình quá độ của vòng dòng. Khi $U_s$ = 198 V: $m$ = 0,70. Điều kiện tăng áp $V_{dc} > \hat E_{n,\max}=342$ V được thỏa mãn.

**e) Ứng suất van – gợi ý chọn van**

$$V_{CE,\max}\approx V_{dc}+\tfrac12\Delta V_{dc,pp}=403{,}6\ \text{V},\qquad I_{C,\max}\approx\hat I_{s,\max}+\tfrac12\Delta I_{pp}=14{,}5\ \text{A}$$

Với hệ số an toàn điện áp ~1,5 và dòng ~2 ⇒ chọn IGBT **650 V / ≥ 30 A** có diode ngược tích hợp, loại tốc độ cao (ví dụ dòng TRENCHSTOP™ 5 H5 như IKW40N65H5 – cần kiểm tra lại datasheet khi chốt). Tổn hao đồng trên $r_L$: $r_L I_{s,\max}^2\approx 10$ W.

---

## PHẦN 2. CẤU TRÚC ĐIỀU KHIỂN

![Cấu trúc điều khiển](figures/fig_control_structure.png)

Cấu trúc hai mạch vòng lồng nhau (cascade) **đúng như bài giảng** ([BG] tr.24, Hình 5.1) — chưa thêm Notch hay feedforward (xem "Mở rộng" bên dưới):

| Khối | Chức năng | Ghi chú thiết kế |
|---|---|---|
| **ĐC điện áp PI** (+ giới hạn, anti-windup) | Sai lệch $e_v=u_{dc}^*-u_{dc}$ → biên độ dòng đặt $I_m^*$ | Giới hạn $0\le I_m^*\le 20$ A; kẹp tích phân (clamping) khi bão hòa. Không có Notch nên gợn 100 Hz của $u_{dc}$ đi thẳng vào PI ⇒ chọn $K_{pv}$ nhỏ (mục 3.5) |
| **SOGI-PLL** | Ước lượng góc pha $\hat\theta$ và tần số của lưới | Hệ 1 pha không có sẵn tín hiệu trực giao ⇒ SOGI tạo $qv'$ lệch 90° ([BG] tr.28–29) |
| **Nhân $I_m^*\sin\hat\theta$** | Tạo dòng đặt $i_s^*$ hình sin đồng pha lưới | PF = 1 |
| **ĐC dòng điện PR** | Bám dòng hình sin 50 Hz với sai lệch tĩnh bằng 0; khử luôn nhiễu $e_n$ ở 50 Hz | Lý do dùng PR thay PI: xem mục 3.4 |
| **Đảo dấu (−1)** | $u_s^*=-u_L^*$ | Do quy ước $i_s$ đi từ lưới vào cầu: muốn dòng tăng phải **giảm** $u_s$. Khối này có sẵn trong mô hình mẫu của bài giảng (Gain −1 sau bộ PR) |
| **Chia cho $u_{dc}$** | $m=u_s^*/u_{dc}$ | Chuẩn hóa ⇒ khâu PWM + cầu H có hệ số khuếch đại bằng 1, độc lập với gợn/biến động $u_{dc}$ |
| **PWM đơn cực** | So sánh $\pm m$ với sóng mang tam giác 20 kHz | [BG] tr.5, 7 |

**Mở rộng (sẽ bổ sung sau khi hoàn thành bản theo bài giảng):**
- *Notch 100 Hz* trên đường đo $u_{dc}$: chặn gợn $2\omega$ ⇒ cho phép tăng $K_{pv}$ (vòng áp nhanh hơn) mà không sinh hài bậc 3;
- *Feedforward $e_n$ trước khối chia* ($u_s^*=e_n-u_L^*$): PR chỉ còn tạo điện áp rơi trên $L$ ⇒ khởi động êm hơn và giảm hài dòng do hài áp lưới.

**Trình tự khởi động (gợi ý cho Phần 4):** (1) nạp trước tụ qua các diode ngược (cầu diode không điều khiển, có điện trở hạn dòng) ⇒ $v_{dc}\approx \hat E_n$ ≈ 311 V; (2) PLL khóa pha; (3) cho phép PWM, đặt $v_{dc}^*$ tăng dạng dốc từ 311 V lên 400 V trong ~0,15 s để tránh bão hòa dòng.

---

## PHẦN 3. MÔ HÌNH HÓA, TỔNG HỢP BỘ ĐIỀU CHỈNH

### 3.1 Mô hình đóng cắt

Đặt $S_a, S_b\in\{0,1\}$ là trạng thái van trên của nhánh a, b (van dưới đóng cắt bù). Hàm chuyển mạch của cầu $s = S_a - S_b\in\{-1,0,1\}$:

$$u_s = u_{ab} = s\,v_{dc},\qquad i_{dc}=s\,i_s$$

Áp dụng định luật Kirchhoff cho nhánh AC và nút DC:

$$\begin{cases}
L\dfrac{di_s}{dt} = e_n - r_L\,i_s - s\,v_{dc}\\[2mm]
C_{dc}\dfrac{dv_{dc}}{dt} = s\,i_s - i_{tải}
\end{cases}
\qquad\Longleftrightarrow\qquad
\frac{d}{dt}\begin{bmatrix}i_s\\ v_{dc}\end{bmatrix}=
\begin{bmatrix}-\frac{r_L}{L} & -\frac{s}{L}\\ \frac{s}{C_{dc}} & 0\end{bmatrix}
\begin{bmatrix}i_s\\ v_{dc}\end{bmatrix}+
\begin{bmatrix}\frac1L & 0\\ 0 & -\frac{1}{C_{dc}}\end{bmatrix}
\begin{bmatrix}e_n\\ i_{tải}\end{bmatrix}$$

### 3.2 Mô hình trung bình

Trung bình hóa trong một chu kỳ đóng cắt $T_s$ (bỏ các thành phần tần số $f_s$ trở lên), $s$ được thay bằng hệ số điều chế $m=\bar s\in[-1,1]$ ([BG] tr.4):

$$\begin{cases}
L\dfrac{d\bar i_s}{dt} = e_n - r_L\,\bar i_s - m\,\bar v_{dc}\\[2mm]
C_{dc}\dfrac{d\bar v_{dc}}{dt} = m\,\bar i_s - i_{tải}
\end{cases}$$

Mô hình **phi tuyến** (tích $m\cdot v_{dc}$, $m\cdot i_s$). Khác với bộ Boost trong bài mẫu, **điểm làm việc phía AC không phải hằng số** (dòng, áp, $m$ đều hình sin) nên không tuyến tính hóa trực tiếp quanh một điểm DC được. Ta tách thành hai mô hình theo hai thang thời gian:
- vòng dòng (nhanh): coi $v_{dc}$ = const, dùng phép chia $m=u_s^*/v_{dc}$ để khử phi tuyến;
- vòng áp (chậm): dùng **cân bằng công suất trung bình trên một chu kỳ lưới**, rồi tuyến tính hóa quanh $(V_{dc}, I_{m0})$ ([BG] tr.26).

### 3.3 Hàm truyền đối tượng

**a) Đối tượng vòng dòng điện** $G_{iv}(s)$

Vì $m=u_s^*/v_{dc}$ nên $u_s=m\,v_{dc}=u_s^*$ (khâu PWM + cầu H có hệ số 1, bỏ qua trễ). Với khối đảo dấu $u_s^*=-u_L^*$:

$$L\frac{di_s}{dt}+r_Li_s = e_n-u_s = u_L^*+e_n\quad\Longrightarrow\quad
i_s(s)=\underbrace{\frac{1}{Ls+r_L}}_{G_{iv}(s)}\big[u_L^*(s)+e_n(s)\big]$$

$$\boxed{G_{iv}(s)=\frac{i_s(s)}{u_L^*(s)}=\frac{1}{Ls+r_L}=\frac{1}{0{,}005\,s+0{,}1}}$$

(trùng với [BG] tr.25). Điện áp lưới $e_n$ là **nhiễu** cộng ở đầu vào đối tượng — bộ PR phải tự khử (mục 3.4). Nếu **không** chuẩn hóa theo $v_{dc}$ thì đối tượng từ $m$ đến $i_s$ là $V_{dc}/(Ls+r_L)$.

**Trễ của khâu PWM + lấy mẫu/tính toán số:** $G_{PWM}(s)\approx e^{-sT_d}$, $T_d = 1{,}5\,T_s = 75\ \mu$s (1 chu kỳ tính toán + 0,5 chu kỳ do ZOH/PWM). Ở $f_{ci}$ = 1 kHz trễ này gây thêm −27° pha — không thể bỏ qua nếu sau này thực thi số (Phần 5). Do đó đối tượng dùng để thiết kế:

$$G_{dt}(s)=\frac{e^{-sT_d}}{Ls+r_L}$$

**b) Đối tượng vòng điện áp** $G_{vi}(s)$

Năng lượng tụ: $\dfrac{d}{dt}\left(\tfrac12 C_{dc}v_{dc}^2\right)=p_{ac}-p_{tải}$, với

$$p_{ac}=u_s i_s = e_n i_s - r_L i_s^2 - L i_s\frac{di_s}{dt}$$

Với $e_n=V_m\sin\theta$, $i_s=I_m\sin\theta$, lấy trung bình trên một chu kỳ lưới (số hạng $L\,i_s\,di_s/dt$ có trung bình bằng 0):

$$\bar p_{ac}=\frac{V_mI_m}{2}-\frac{r_LI_m^2}{2}\approx\frac{V_mI_m}{2}$$

Tuyến tính hóa quanh $v_{dc}=V_{dc}+\tilde v_{dc}$, $I_m=I_{m0}+\tilde I_m$, bỏ các tích nhỏ bậc 2:

$$C_{dc}V_{dc}\frac{d\tilde v_{dc}}{dt}=\left(\frac{V_m}{2}-r_LI_{m0}\right)\tilde I_m-\tilde p_{tải}\approx \frac{V_m}{2}\tilde I_m-\tilde p_{tải}$$

($r_LI_{m0}$ ≈ 1,3 V ≪ $V_m/2$ = 155,6 V.) Với tải công suất không đổi ($\tilde p_{tải}=0$ – trường hợp xấu nhất):

$$\boxed{G_{vi}(s)=\frac{\tilde v_{dc}(s)}{\tilde I_m(s)}=\frac{V_m}{2C_{dc}V_{dc}}\cdot\frac1s=\frac{K_v}{s},\qquad K_v=\frac{311{,}1}{2\cdot2200\cdot10^{-6}\cdot400}=176{,}8\ \frac{\text{V/s}}{\text{A}}}$$

So với [BG] tr.26 ($-V_g/(CV_c s)$): khác dấu do quy ước chiều dòng, và thừa số ½ do ta điều khiển **biên độ** $I_m$ (công suất trung bình $V_mI_m/2$).

Với tải trở $R$ ($p_{tải}=v_{dc}^2/R$ ⇒ $\tilde p_{tải}=2V_{dc}\tilde v_{dc}/R$):

$$G_{vi,R}(s)=\frac{V_mR}{2V_{dc}(RC_{dc}s+2)}$$

có cực tại $2/(RC_{dc})$ = 11,4 rad/s (1,8 Hz), nằm dưới tần số cắt vòng áp (6,4 Hz) ⇒ quanh tần số cắt đối tượng vẫn xấp xỉ khâu tích phân; thiết kế theo $K_v/s$ là đủ.

### 3.4 Tổng hợp bộ điều chỉnh dòng điện PR

**Vì sao dùng PR?** Theo nguyên lý mô hình nội, để bám tín hiệu sin tần số $\omega_0$ với sai lệch tĩnh bằng 0, bộ điều chỉnh phải có $|G_c(j\omega_0)|=\infty$ ([BG] tr.15). PI chỉ có khuếch đại vô cùng ở $\omega=0$. Ví dụ: chỉ dùng khâu P với $K_p$ = 31,4, hệ số khuếch đại vòng hở ở 50 Hz là $31{,}4/|j\omega_0L+r_L|$ ≈ 20 ⇒ dòng thực chậm pha ≈ 2,8° và nhỏ hơn đặt 0,4%. PR ($s\to s\mp j\omega_0$ trong PI, [BG] tr.16) triệt tiêu hoàn toàn sai lệch này:

$$G_{PR}(s)=K_p+\frac{K_r\,s}{s^2+\omega_0^2},\qquad \omega_0=2\pi\cdot50\ \text{rad/s}$$

**Phương pháp** ([BG] tr.17): chọn tần số cắt $\omega_c$ và dự trữ pha $PM$, khi đó tại $\omega_c$:

$$\begin{cases}
|G_{PR}(j\omega_c)|\cdot|G_{dt}(j\omega_c)|=1\\[1mm]
\angle G_{PR}(j\omega_c)=A_c=PM-\left(\angle G_{dt}(j\omega_c)+180^\circ\right)
\end{cases}$$

Vì $G_{PR}(j\omega_c)=K_p-j\dfrac{K_r\,\omega_c}{\omega_c^2-\omega_0^2}$ nên ($A_c<0$ khi $\omega_c>\omega_0$):

$$\boxed{K_p=\frac{\cos A_c}{|G_{dt}(j\omega_c)|},\qquad K_r=\frac{\tan(A_c)\,K_p\,(\omega_0^2-\omega_c^2)}{\omega_c}}$$

(công thức $K_r$ trùng [BG] tr.17; công thức $K_p$ là dạng chính xác của xấp xỉ $|G_{PR}|\approx\sqrt{K_p^2+K_r^2/\omega_c^2}$ ở [BG].)

**Chọn thông số thiết kế:**
- $f_c$ = 1 kHz ($\omega_c$ = 6283 rad/s): nằm trong khoảng [10 $f_1$; $f_s$/10] như [GT] mục 9.5, gấp ~95 lần băng thông vòng áp.
- $PM$ = 60° **đã tính cả trễ** $T_d$ = 75 µs.

**Tính toán:**

| Đại lượng | Giá trị |
|---|---|
| $\lvert G_{dt}(j\omega_c)\rvert = 1/\lvert j\omega_cL+r_L\rvert$ | 0,03183 (−29,9 dB) |
| $\angle G_{iv}(j\omega_c)$ | −89,82° |
| $\angle e^{-j\omega_cT_d}$ | −27,00° |
| $A_c = 60 - (-116{,}82+180)$ | **−3,18°** |
| $K_p=\cos(3{,}18^\circ)/0{,}03183$ | **31,37 Ω** |
| $K_r=\tan(3{,}18^\circ)\cdot31{,}37\cdot(\omega_c^2-\omega_0^2)/\omega_c$ | **10 931 Ω/s** |

Nhận xét về lựa chọn $PM$: pha của đối tượng (kể cả trễ) tại 1 kHz là −116,8° ⇒ PM lớn nhất đạt được là 63,2° (khi $K_r\to0$). Chọn PM nhỏ hơn làm $K_r$ tăng rất nhanh (PM = 50° ⇒ $K_r$ ≈ 44 900; PM = 45° ⇒ $K_r$ ≈ 61 400) và khâu cộng hưởng lấn sang vùng tần số cắt, gây vọt lố. PM = 60° là thỏa hiệp tốt.

**Đối chiếu với phương pháp băng thông của [GT] (9.59), (9.60), (9.86).** [GT] chọn $K_p$ theo băng thông nhỏ nhất $\omega_{ib}$ và $K_i$ theo băng thông lớn nhất $\omega_{fb}$ của hệ kín. Áp dụng cho thông số của nhóm:

| $f_{ib}$ / $f_{fb}$ | $K_p$ | $K_i$ | PM không trễ | PM có trễ 1,5 $T_s$ |
|---|---|---|---|---|
| 500 / 600 Hz (như ví dụ [GT]) | 15,8 | 1,51·10⁵ | 32,1° | 6,4° |
| 1000 / 1200 Hz | 31,5 | 6,08·10⁵ | 31,9° | −19,5° (mất ổn định) |

Phương pháp này cho PM chỉ ~32° ngay cả khi chưa có trễ, và mất ổn định khi tính trễ số 1,5 $T_s$ ([GT] mục 9.3.2.3 nêu rõ trễ này làm giảm chất lượng, có thể gây mất ổn định). Vì vậy nhóm chọn **phương pháp tần số cắt – dự trữ pha (9.108)–(9.109)** của [GT] mục 9.5, đưa trễ vào ngay trong $G_{dt}(s)$.

**Ý nghĩa vật lý của $K_r$:** quanh $\omega_0$, cặp cực kín của hệ nằm tại $s\approx -\dfrac{K_r}{2K_p}\pm j\omega_0$ ⇒ sai lệch biên độ/pha dòng điện tắt dần với hằng số thời gian

$$\tau\approx\frac{2K_p}{K_r}=5{,}7\ \text{ms}\ (\approx 0{,}3\ \text{chu kỳ lưới})$$

**Kiểm tra:**

| Trường hợp | $f_c$ | PM | GM |
|---|---|---|---|
| Không trễ (bộ điều khiển liên tục – Phần 4) | 1000 Hz | 87,0° | ∞ |
| Có trễ 1,5 $T_s$ (thực thi số) | 1000 Hz | 60,0° | 10,4 dB |
| PR không lý tưởng $\omega_{rc}=\pi$, có trễ | 1000 Hz | 60,0° | 10,4 dB |

![Bode vòng dòng](figures/fig_current_loop_bode.png)

**Tần số lưới biến động ±1% — PR không lý tưởng ([BG] tr.18).** PR lý tưởng có khuếch đại vô cùng *đúng tại* 50 Hz; khi lưới lệch sang 50,5 Hz khuếch đại giảm mạnh và nhạy với sai số rời rạc hóa. Dùng dạng có băng thông:

$$G_{PR}(s)=K_p+\frac{K_r\,s}{s^2+2\omega_{rc}s+\omega_0^2},\qquad \omega_{rc}=\pi\ \text{rad/s}\ (\text{băng thông}\ \pm0{,}5\ \text{Hz} \leftrightarrow \pm1\%)$$

(tương đương dạng [BG] tr.18 với $K_{ir}=K_r/(2\omega_{rc})$ ≈ 1740). Hệ số khuếch đại vòng hở tại 49,5 / 50 / 50,5 Hz là ≈ 800 / 1125 / 790 ⇒ sai lệch biên độ ≤ 0,13% trong toàn dải tần số lưới. Có thể thay $\omega_0$ bằng tần số $\hat\omega$ do PLL ước lượng (PR thích nghi tần số).

![Bode bộ PR](figures/fig_PR_bode.png)

**Khử nhiễu điện áp lưới (không có feedforward).** Từ 3.3a, sai lệch dòng do $e_n$ gây ra là $i_s/e_n = G_{iv}/(1+G_{PR}G_{dt})$:

| Bậc | $\lvert i_s/e_n\rvert$ (A/V) | Ý nghĩa |
|---|---|---|
| 1 (50 Hz) | 0,00056 | $e_n$ = 311 V chỉ gây sai lệch 0,18 A **cùng pha** $e_n$ (do PR không lý tưởng có hệ số hữu hạn 1771 ở 50 Hz) ⇒ vòng áp tự bù, PF không đổi |
| 3 / 5 / 7 | 0,031 / 0,033 / 0,033 | cứ 1% $\hat E$ hài áp lưới sinh ≈ 0,75–0,80% hài dòng (so với dòng định mức 12,86 A) |

⇒ Với lưới méo (mục 4.3) hài dòng gần bằng hài áp: đây là giới hạn của cấu trúc cơ sở, là lý do để bổ sung feedforward $e_n$ hoặc khâu cộng hưởng ở bậc 3, 5, 7 sau này.

**Khởi động:** lúc cho phép PWM, tích phân của PR bằng 0 nên chưa tạo được điện áp 311 V đối kháng $e_n$; sai lệch ban đầu cỡ $e_n/K_p$ và tắt dần với $\tau\approx2K_p/K_r$ = 5,7 ms. Cho phép PWM tại điểm qua 0 của $e_n$ (do PLL cung cấp) để giảm xung dòng; mô phỏng cho $|i_s|_{max}$ ≈ 13 A < 20 A.

### 3.5 Tổng hợp bộ điều chỉnh điện áp PI

*(Theo mục 9.3.3 giáo trình [GT], công thức (9.87)–(9.90).)* Vòng dòng có băng thông lớn hơn ~150 lần nên với vòng áp coi hàm truyền kín vòng dòng bằng 1. Đối tượng (Phụ lục A) với tải trở $R$ = 80 Ω:

$$G_v(s)=\frac{\tilde v_{dc}}{\tilde I_s}=\frac{K_v}{T_vs+1},\qquad K_v=\frac{m_eR}{4}=15{,}56\ \Omega,\quad T_v=\frac{RC}{2}=88\ \text{ms}$$

(dạng như (9.87) của [GT]; hệ số khác vì ở đây $I_s$ là **biên độ** dòng sin — công suất trung bình $E I_s/2$ — và công suất phía lưới do vòng dòng áp đặt, không phụ thuộc $v_{dc}$.)

Bộ PI (9.88) chọn **hằng số thời gian tích phân bằng hằng số thời gian đối tượng** để bù cực, khi đó hệ kín là khâu quán tính bậc 1 (9.89):

$$G_{PI}(s)=K_{pv}\left(1+\frac{1}{T_{iv}s}\right),\ T_{iv}=T_v\ \Rightarrow\ G_{kv}(s)=\frac{1}{T_{ov}s+1},\qquad \boxed{K_{pv}=\frac{T_v}{T_{ov}K_v}}\ \ (9.90)$$

[GT] yêu cầu $T_{ov}>0{,}01$ s vì $v_{dc}$ có gợn ở $2\omega_1$. **Cấu trúc bài giảng không có Notch** nên gợn này (biên độ $\Delta V$ = 3,62 V ở 100% tải, mục 1.3c) đi thẳng qua $K_{pv}$:

$$I_m^*=I_{m0}+K_{pv}\Delta V\cos2\omega t\ \Rightarrow\ i_s^*=I_m^*\sin\omega t\ \text{chứa hài bậc 3 biên độ}\ \frac{K_{pv}\Delta V}{2}\ \Rightarrow\ H_3\approx\frac{K_{pv}\Delta V}{2\hat I_s}$$

đồng thời thành phần cơ bản bị lệch pha ≈ $\arcsin H_3$. Tỉ số này **không phụ thuộc tải** ($\Delta V$ và $\hat I_s$ cùng tỉ lệ với $P$). Yêu cầu $H_3$ < 4% (IEEE 1547) có dự trữ ⇒ **chọn** $T_{ov}$ = 25 ms:

$$K_{pv}=\frac{0{,}088}{0{,}025\cdot15{,}56}=0{,}226\ \text{A/V},\qquad T_{iv}=88\ \text{ms}\ \ (K_{iv}=K_{pv}/T_{iv}=2{,}57\ \text{A/(V·s)})$$

Tần số cắt $f_{cv}=1/(2\pi T_{ov})$ = 6,4 Hz, nhỏ hơn $f_{ci}$ = 1 kHz khoảng 157 lần ⇒ tách vòng hợp lệ. So sánh lựa chọn $T_{ov}$ (ước tính từ [design_calc.py](design_calc.py), kiểm chứng bằng mô phỏng đóng cắt Phần 4):

| $T_{ov}$ | $K_{pv}$ | $f_{cv}$ | $H_3$ ước tính | $H_3$ mô phỏng | Sụt áp khi tải 50→100% (mô phỏng) |
|---|---|---|---|---|---|
| 10 ms | 0,566 | 15,9 Hz | 8,0% | – | – |
| 15 ms | 0,377 | 10,6 Hz | 5,3% ✗ | 5,8% ✗ | 12,0 V, hồi phục 144 ms |
| 20 ms | 0,283 | 8,0 Hz | 4,0% (sát giới hạn) | – | – |
| **25 ms** | **0,226** | **6,4 Hz** | **3,2%** ✓ | **3,5%** ✓ | **17,4 V (4,4%), hồi phục 202 ms** |

Giá phải trả của $T_{ov}$ lớn là vòng áp chậm hơn (sụt áp sâu hơn). Khi bổ sung Notch (phần mở rộng) có thể quay lại $T_{ov}$ = 15 ms.

**Kiểm tra** (Bode ở dưới, $T_i$ = hàm truyền kín vòng dòng có trễ):

| Vòng hở | $f_{cv}$ | PM | GM |
|---|---|---|---|
| $G_{PI}\cdot G_v$ (tải 100%) | 6,4 Hz | 90,0° | ∞ |
| $G_{PI}\cdot T_i\cdot G_v$, tải 100% | 6,3 Hz | 89,7° | 48,2 dB |
| như trên, tải 50% | 6,5 Hz | 82,1° | 48,2 dB |
| như trên, tải công suất không đổi ($G_v=E/(2CV_{dc}s)$) | 6,6 Hz | 74,3° | 48,2 dB |

![Bode vòng áp](figures/fig_voltage_loop_bode.png)

**Giới hạn và anti-windup:** $0\le I_m^*\le 20$ A (dòng đỉnh cần thiết lớn nhất là 14,3 A khi lưới 198 V; phần dư dùng cho quá độ, vẫn thấp hơn khả năng của van). Khi đầu ra bão hòa thì ngừng tích phân (clamping) để tránh vọt lố lớn khi khởi động / nhảy tải.

### 3.6 Tổng hợp SOGI-PLL

**SOGI** ([BG] tr.28; [GT] (9.104) với $k=2\xi$):

$$D(s)=\frac{v'}{e_n}=\frac{k\omega_0 s}{s^2+k\omega_0s+\omega_0^2},\qquad Q(s)=\frac{qv'}{e_n}=\frac{k\omega_0^2}{s^2+k\omega_0s+\omega_0^2}$$

Chọn $\xi=1/\sqrt2$ ⇒ $k=\sqrt2$, đúng như [GT] mục 9.4.2. Với $k=\sqrt2$: hằng số thời gian đường bao $2/(k\omega_0)$ = 4,5 ms; hệ số truyền của hài bậc 3/5/7 qua $D$: 0,47 / 0,28 / 0,20, qua $Q$: 0,16 / 0,06 / 0,03.

**Park và phát hiện pha:** với $v'=V_m\sin\theta$, $qv'=-V_m\cos\theta$ và góc ước lượng $\hat\theta$:

$$e_d=v'\sin\hat\theta-qv'\cos\hat\theta=V_m\cos(\theta-\hat\theta)\to V_m,\qquad e_q=v'\cos\hat\theta+qv'\sin\hat\theta=V_m\sin(\theta-\hat\theta)\approx V_m\,\Delta\theta$$

**Bộ PI của PLL** ([BG] tr.29; [GT] (9.100)–(9.102)): $\omega=\omega_{ref}+K_{p,PLL}\,e_q+K_{i,PLL}\int e_q\,dt$, $\hat\theta=\int\omega\,dt$. Tuyến tính hóa:

$$\frac{\hat\theta}{\theta}=\frac{V_mK_ps+V_mK_i}{s^2+V_mK_ps+V_mK_i}\ \Rightarrow\ K_{p,PLL}=\frac{2\zeta\omega_n}{V_m},\quad K_{i,PLL}=\frac{\omega_n^2}{V_m}$$

Chọn $\xi$ = 0,71 (như (9.103)), $f_{n,PLL}$ = 20 Hz ($\omega_n$ = 125,7 rad/s) — đủ nhanh (xác lập ~45 ms ≈ 2,3 chu kỳ) nhưng thấp hơn 100 Hz để không bị gợn/hài làm dao động:

$$K_{p,PLL}=\frac{2\cdot0{,}71\cdot125{,}7}{311{,}1}=0{,}574,\qquad K_{i,PLL}=\frac{125{,}7^2}{311{,}1}=50{,}8$$

(Nếu chuẩn hóa $e_q/\hat V_m$ như (9.99)–(9.102) của [GT] thì $K_p=2\xi\omega_n$ = 178,4, $K_i=\omega_n^2$ = 15 791 — độc lập với biến động ±10% của lưới, **khuyến nghị dùng**.) Giới hạn đầu ra PI ±30 rad/s như [GT].

### 3.7 Bảng tổng hợp tham số (dùng cho Phần 4)

| Khối | Tham số | Giá trị |
|---|---|---|
| Mạch lực | $f_s$, điều chế | 20 kHz, đơn cực |
| PR dòng điện | $K_p$ / $K_r$ / $\omega_0$ / $\omega_{rc}$ | 31,37 / 10 931 / 314,16 rad/s / π rad/s |
| PI điện áp | $K_{pv}$ / $T_{iv}$ / giới hạn $I_m^*$ | 0,226 A/V / 88 ms / [0; 20] A |
| SOGI | $k$ | √2 |
| PLL | $K_p$ / $K_i$ (chuẩn hóa $e_q/V_m$) | 178,4 / 15 791 |
| Khởi động | $v_{dc}^*$ dốc | 311 → 400 V trong 0,15 s |

### 3.8 Kiểm tra sơ bộ trên mô hình trung bình

*(Chỉ để xác nhận các tham số; kết quả chính là mô phỏng đóng cắt ở Phần 4.)* Mô hình trung bình phi tuyến (3.2) + đủ các khối ở Phần 2 (không Notch, không feedforward), có trễ 75 µs, dựng trong [design_calc.py](design_calc.py):

| Chế độ | $V_{dc}$ trung bình | Gợn $V_{dc}$ pp | $\lvert i_s-i_s^*\rvert_{\max}$ |
|---|---|---|---|
| 50% tải, 220 V | 400,8 V | 4,5 V | 0,20 A |
| 100% tải, 220 V | 399,7 V | 7,6 V | 0,23 A |
| 100% tải, 198 V | 399,9 V | 7,4 V | 0,21 A |
| 100% tải, 242 V | 400,1 V | 7,4 V | 0,25 A |

$|i_s-i_s^*|$ ≈ 0,2 A chính là sai lệch cùng pha do $e_n$ qua PR không lý tưởng (mục 3.4), không ảnh hưởng PF. Nhảy tải 50% → 100%: $v_{dc}$ sụt 20,9 V và hồi phục về ±1% sau 201 ms; THD dòng 3,4% (toàn bộ là hài bậc 3 do gợn 100 Hz).

![Kiểm tra mô hình trung bình](figures/fig_avg_model_check.png)

---

## PHẦN 4. MÔ PHỎNG

Chi tiết trong thư mục [../simulation](../simulation):
- `build_model.m` dựng tự động mô hình theo bố cục mẫu *totempole* của bài giảng: `build_model('cont')` → `AR_cont.slx` (bộ điều khiển liên tục, Phần 4), `build_model('disc')` → `AR_digital.slx` (Phần 5);
- `run_part4.m` chạy các kịch bản → `results_part4.txt`, hình `simulation/figures/sim4_*.png`;
- `compare_plots.m` vẽ lại hình so sánh từ `results_part4.mat`; `export_model_png.m` xuất ảnh sơ đồ Simulink.

### 4.1 Mô hình
- **H-Bridge** (Specialized Power Systems, powergui rời rạc 0,25 µs, solver ode3): nguồn áp điều khiển $e_n=\sqrt2U[\sin\omega t+h_3\sin3\omega t+h_5\sin5\omega t+h_7\sin7\omega t]$, $L$–$r_L$, cầu H (Universal Bridge 2 nhánh IGBT/diode, **thiết lập mặc định của thư viện**: $R_{on}$ = 1 mΩ, $V_f$ = 0, snubber $10^5$ Ω), $C_{dc}$ (đã nạp trước 311 V), tải 2 × 160 Ω (một nửa đóng/cắt bằng khóa lý tưởng). Thời gian chết, sụt áp van, ESR tụ có thể bật trong `params_sim.m` (`t_dead`, `Vf_sw`, `ESR`), mặc định bằng 0.
- **AC_DC CONTROLLER** (liên tục): SOGI-PLL; *Vctrl* (PI áp × $\sin\hat\theta$); *Cctrl* (PR → $u_s^*=sw_{ff}\,e_n-u_L^*$ → ÷ $u_{dc}$ → bão hòa ±1); khối *Notch 100 Hz* trên $u_{dc}$ đo về ($u_{dc,f}=u_{dc}+sw_{notch}(G_Nu_{dc}-u_{dc})$); PWM đơn cực 20 kHz. Vctrl/Cctrl là *Enabled Subsystem* như mẫu; trước $t_{en}$ gate khóa (cầu chạy như chỉnh lưu diode).
- $sw_{notch}=sw_{ff}=0$: cấu trúc bài giảng (cơ sở, $T_{ov}$ = 25 ms); $sw_{notch}=sw_{ff}=1$: cấu trúc cải tiến ($T_{ov}$ = 15 ms).
- **RESULT**: Scope + lưu dữ liệu.

### 4.2 Kịch bản
0 → 0,1 s: cầu diode, PLL bắt pha; 0,1 s: cho phép điều khiển, $u_{dc}^*$ dốc 311 → 400 V trong 0,15 s; 0,6 s: tải 50% → 100%; 1,0 s: tải 100% → 50%. Hai trường hợp lưới: **(1) lý tưởng**; **(2) có hài bậc 3, 5, 7 = 5%, 4%, 3%** (THD$_e$ = 7,1%, sát giới hạn 8% của IEEE 519/EN 50160). Sóng hài dòng tính bằng FFT 5 chu kỳ trước mỗi bước tải, theo % dòng định mức 12,86 A (TDD, IEEE 1547).

### 4.3 Kết quả cấu trúc cơ sở (theo bài giảng)

| Chỉ tiêu (100% tải) | Lưới lý tưởng | Lưới có hài 3, 5, 7 | Yêu cầu |
|---|---|---|---|
| $V_{dc}$ trung bình / gợn pp | 399,2 V / 8,2 V | 399,2 V / 7,5 V | 400 V |
| PF / lệch pha cơ bản | 0,9989 / 1,8° | 0,9990 / 1,6° | ≈ 1 |
| TDD dòng lưới | 3,36% ✓ | **5,12%** ✗ | < 5% |
| $H_3$ / $H_5$ / $H_7$ | 3,36 / 0,08 / 0,04% | 3,59 / 2,87 / 2,26% | < 4% |
| Nhảy tải 50→100% / 100→50% | sụt 17,4 V / vọt 18,4 V, về ±1% sau ≈ 0,2 s | như lý tưởng | – |
| Sai lệch dòng khi khởi động | 9,8 A | 8,2 A | – |

(50% tải: TDD 1,65% lưới lý tưởng, 4,96% lưới có hài.)

Nhận xét:
1. Lưới lý tưởng: đạt, nhưng $H_3$ = 3,36% (gần như toàn bộ méo) do gợn 100 Hz qua PI áp, khớp ước tính mục 3.5; dòng lệch pha 1,8°. Với $T_{ov}$ = 15 ms: $H_3$ = 5,70%, lệch pha 3° ⇒ không thể tăng tốc vòng áp nếu không lọc gợn.
2. Lưới méo: hài áp truyền sang dòng ($H_5$, $H_7$ từ ≈ 0 lên 2,87 / 2,26%, tức ≈ 0,7% hài dòng cho mỗi 1% hài áp – đúng dự báo mục 3.4) ⇒ TDD 5,12% vượt giới hạn.
3. Khởi động: $u_s^*$ bắt đầu từ 0 ⇒ sai lệch ≈ $e_n/K_p$ ≈ 10 A.

![Toàn cảnh – cơ sở, lưới lý tưởng](../simulation/figures/sim4_base_ideal_overview.png)

### 4.4 Đề xuất cải tiến: Notch 100 Hz + feedforward $e_n$

![Cấu trúc cải tiến](figures/fig_control_structure_imp.png)

- **Notch** $G_N(s)=\dfrac{s^2+\omega_N^2}{s^2+\frac{\omega_N}{Q}s+\omega_N^2}$, $\omega_N=2\omega_1$, $Q=1$, đặt trên $u_{dc}$ đo về: $I_m^*$ không còn dao động 100 Hz ⇒ không sinh $H_3$, không lệch pha; cho phép $T_{ov}$ = 15 ms ($K_{pv}$ = 0,377 A/V, $f_c$ ≈ 10,5 Hz, PM 74–83°).
- **Feedforward** $u_s^*=e_n-u_L^*$ trước khối chia: điện áp lưới được bù trực tiếp, PR chỉ còn tạo $L\,di_s/dt$ ⇒ dòng không phụ thuộc hài áp lưới, khởi động mềm.

| Lưới có hài, 100% tải | TDD | $H_3$ | $H_5$ / $H_7$ | Lệch pha | Sụt áp / hồi phục | Lỗi khởi động |
|---|---|---|---|---|---|---|
| Cơ sở ($T_{ov}$ = 25 ms) | 5,12% | 3,59% | 2,87 / 2,26% | 1,55° | 17,4 V / 202 ms | 8,2 A |
| + Notch ($T_{ov}$ = 15 ms) | 4,99% | 3,31% | 3,00 / 2,22% | −0,13° | 12,3 V / 142 ms | 6,4 A |
| + Feedforward ($T_{ov}$ = 25 ms) | 3,39% | 3,38% | 0,24 / 0,05% | 1,62° | 17,4 V / 202 ms | 5,1 A |
| **+ Notch + feedforward** | **0,38%** | 0,30% | 0,18 / 0,03% | −0,13° | 12,3 V / 142 ms | **3,0 A** |

Lưới lý tưởng: cải tiến đạt TDD 0,14% (cơ sở 3,36%), PF 0,9999, lệch pha −0,05°; sụt áp 12,3 V / 142 ms, vọt áp 12,8 V / 139 ms (cơ sở 17,4 V / 202 ms, 18,4 V / 192 ms); lỗi khởi động 4,8 A (cơ sở 9,8 A).

Nhận xét:
1. Notch loại $H_3$ do gợn (lưới lý tưởng: 3,36 → 0,05%), triệt lệch pha và cho phép vòng áp nhanh hơn (sụt / vọt áp −30%, hồi phục nhanh hơn ≈ 60 ms); một mình Notch không giảm được hài do lưới.
2. Feedforward tách dòng khỏi hài áp lưới ($H_5$/$H_7$: 2,87/2,26 → 0,24/0,05%) và giảm sai lệch lúc khởi động; một mình feedforward không giảm được $H_3$ do gợn.
3. Hai khối bổ sung cho nhau: TDD 5,12 → 0,38% (lưới có hài), 3,36 → 0,14% (lưới lý tưởng). Ở lưới có hài PF cải tiến (0,9972) thấp hơn cơ sở (0,9990) vì dòng không còn "bắt chước" méo của $e_n$ (PF tính theo trị hiệu dụng toàn phần) – đây là hành vi mong muốn.
4. Phần 5 kiểm tra lại các kết quả này với bộ điều khiển số (trích mẫu, trễ tính toán).

![Phổ hài so sánh](../simulation/figures/sim4_cmp_spectrum.png)
![Nhảy tải so sánh](../simulation/figures/sim4_cmp_loadstep.png)
![Khởi động so sánh](../simulation/figures/sim4_cmp_startup.png)

---

## PHẦN 5. THIẾT KẾ ĐIỀU KHIỂN SỐ

Trình bày trong tài liệu riêng **[Phan5_Dieu_khien_so.md](Phan5_Dieu_khien_so.md)**, theo tài liệu *Digital PE* của giảng viên, gồm:
- cấu trúc chương trình trên DSP (ADC 12 bit → chuẩn hóa → thuật toán pu → PWM 16 bit), giản đồ thời gian, trễ $1{,}5T_s$;
- chọn phương pháp gián đoạn hóa theo điều kiện $f_s/f$ (Euler lùi / Euler tiến / Tustin);
- số hóa **cấu trúc cơ sở**: PI áp, PI PLL (Euler lùi, chuẩn hóa `heso_P`, `heso_I`), PR hai khâu tích phân có bù trễ, SOGI Tustin + prewarp;
- kiểm tra ổn định miền $z$;
- mô phỏng bộ điều khiển số ở mức thanh ghi (`AR_digital.slx`, `dsp_isr.m`), so sánh với điều khiển liên tục;
- mở rộng: số hóa cấu trúc cải tiến (Notch Tustin + prewarp 100 Hz, feedforward $e_n$ và giới hạn do trễ $1{,}5T_s$).

---

## PHỤ LỤC – Diễn giải một số biến đổi

**A. Pha của bộ PR tại $\omega_c$.** $G_{PR}(j\omega)=K_p+\dfrac{jK_r\omega}{\omega_0^2-\omega^2}$ ⇒ $\angle G_{PR}(j\omega_c)=\arctan\dfrac{K_r\omega_c}{K_p(\omega_0^2-\omega_c^2)}$ ([BG] tr.17). Với $\omega_c>\omega_0$ mẫu số âm ⇒ bộ PR gây **trễ pha** $A_c<0$ tại $\omega_c$, và $|G_{PR}(j\omega_c)|=K_p/\cos A_c$ ⇒ công thức $K_p$ ở 3.4.

**B. Cực kín quanh $\omega_0$.** Phương trình đặc tính vòng dòng (bỏ trễ): $(s^2+\omega_0^2)(Ls+r_L+K_p)+K_rs=0$. Đặt $s=j\omega_0+\delta$, $|\delta|\ll\omega_0$: $2j\omega_0\delta(j\omega_0L+r_L+K_p)+jK_r\omega_0\approx0$ ⇒ $\delta\approx-\dfrac{K_r}{2(K_p+r_L+j\omega_0L)}\approx-\dfrac{K_r}{2K_p}$ ⇒ $\tau=2K_p/K_r$.

**C. Tần số cắt vòng áp.** $|L_v(j\omega)|^2=\dfrac{(2\zeta\omega_n\omega)^2+\omega_n^4}{\omega^4}=1$; đặt $x=(\omega/\omega_n)^2$: $x^2-4\zeta^2x-1=0$; với $\zeta=1/\sqrt2$: $x=1+\sqrt2$.

**D. Hài bậc 3 do gợn 100 Hz.** $i_s^*=(I_m+a\cos2\omega t)\sin\omega t=I_m\sin\omega t+\tfrac a2\left(\sin3\omega t-\sin\omega t\right)$ ⇒ hài bậc 3 biên độ $a/2$.

**E. Gợn điện áp 100 Hz.** $C_{dc}V_{dc}\dfrac{d\tilde v}{dt}=-P\cos2\omega t$ ⇒ $\tilde v=-\dfrac{P}{2\omega C_{dc}V_{dc}}\sin2\omega t$ ⇒ $\Delta V_{pp}=\dfrac{P}{\omega C_{dc}V_{dc}}$.
