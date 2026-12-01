# Các phép biến đổi để tìm công thức bộ điều chỉnh

*Số slide theo **Active Rectifier_v6.pptx hiện tại (44 slide)**. Giáo trình gồm hai tài liệu trong thư mục `Lý thuyết/`:*
- ***[C4]*** `Chap 4. Điều khiển các BBD DC-AC.pdf`. Số trang ghi trong slide (tr. 17–18, 25–26, 27) đều tính theo file này.
- ***[DPE]*** `Digital PE.pdf`.

*File `Control of DC_AC.pdf` có cùng nội dung với [C4] nhưng lệch 1 trang: trang n của [C4] là trang n + 1 của file này.*

**Mạch ý chung:** viết mô hình đối tượng, đưa về hàm truyền, chọn dạng bộ điều chỉnh, rồi đặt điều kiện (tần số cắt và dự trữ pha, hoặc vị trí cực) để giải ra tham số. Có 3 bộ điều chỉnh: **PR dòng**, **PI áp**, **PI của PLL**. Sau đó mới số hóa chúng bằng Tustin ở Phần 5.

| # | Nội dung | Slide v6 | Giáo trình |
|---|---|---|---|
| 1 | Hàm truyền đối tượng vòng dòng (có trễ) | 7, 27 | [C4] tr. 16, 26 |
| 2 | Bộ PR, cách tính Kpr, Kir | 10, 11, 42 (B) | [C4] tr. 17–19 |
| 3 | Hàm truyền đối tượng vòng áp | 7, 41 (A) | [C4] tr. 27 |
| 4 | PI áp gán cực, chọn f_n | 12, 42 (C, D) | [C4] tr. 28 |
| 5 | SOGI và PI của PLL | 13 | [C4] tr. 29–30 |
| 6 | Bảng tổng hợp | 14 | – |
| 7 | Số hóa Tustin và chuẩn hóa | 29–34 | [DPE] tr. 5–6, 45–47 |

---

## 1. Đối tượng của mạch vòng dòng điện
**Slide 6** (mô hình trung bình), **slide 7** (cột trái). **[C4] tr. 26**.

Định luật Kirchhoff cho cuộn cảm, với chiều i_s quy ước từ lưới vào bộ biến đổi:

    L·di_s/dt + r_L·i_s = e_n − u_s ,   u_s = m·v_dc

- Coi e_n là nhiễu (bộ PR sẽ khử nó ở 50 Hz), và đầu ra của bộ điều chỉnh là điện áp u_s*.
- Khối chia m = u_s*/v_dc làm cho điện áp cầu H đúng bằng u_s*, nên đối tượng chỉ còn là cuộn cảm:

      G_iv(s) = i_s(s)/u_s(s) = 1/(Ls + r_L) = 1/(0,005s + 0,1)

- Bài giảng [C4] tr. 26 viết đúng công thức này.
- **Phần nhóm thêm** (slide 7, slide 27): điều khiển số gây trễ Td = 1,5Ts = 75 µs. Trễ này gồm 1 chu kỳ tính toán và 0,5 chu kỳ do PWM giữ giá trị. Đối tượng khi có trễ:

      G_dt(s) = e^(−s·Td)/(Ls + r_L)

  [C4] tr. 16 cho phép G_dt là "một trong các hàm truyền" của đối tượng, nên đưa trễ vào G_dt là hợp lệ.

## 2. Bộ điều chỉnh PR – phương pháp ω_c–PM
**Slide 10**, kiểm tra ở **slide 11**, biến đổi phụ ở **slide 42 mục B**. **[C4] tr. 17–19**.

### 2.1 PR sinh ra từ PI như thế nào ([C4] tr. 17)
Dời PI lên tần số ω1 cho thành phần thứ tự thuận (s → s − jω1) và thứ tự ngược (s → s + jω1), rồi cộng lại:

    K_p + K_i/(s − jω1) + K_i/(s + jω1) = K_pr + 2K_i·s/(s² + ω1²)

Tại s = jω1, mẫu số bằng 0, nên **khuếch đại vô cùng tại 50 Hz**. Kết quả là bộ PR bám dòng sin không sai lệch tĩnh và khử được nhiễu e_n (slide 10, ý thứ nhất).

**PR không lý tưởng** ([C4] tr. 19), là dạng nhóm dùng:

    G_PR(s) = K_pr + 2K_ir·ω_PRc·s/(s² + 2ω_PRc·s + ω1²)

- ω_PRc = π rad/s cho dải rộng ±0,5 Hz quanh 50 Hz, đúng bằng dải ±1% tần số lưới của đề bài.
- Để gọn, đặt K_r = 2K_ir·ω_PRc.

### 2.2 Giá trị của PR tại tần số cắt ([C4] tr. 18; slide 42 mục B)
Vì ω_c (2π·1000) lớn hơn rất nhiều so với ω1 (2π·50) và ω_PRc, ta có:

    G_PR(jω_c) ≈ K_pr − j·K_r·ω_c/(ω_c² − ω1²)

- Phần thực là K_pr, phần ảo âm. Gọi pha của PR tại ω_c là A_c (A_c < 0):

      tan A_c = −K_r·ω_c / [K_pr(ω_c² − ω1²)]
      |G_PR(jω_c)| = K_pr / cos A_c

### 2.3 Hai điều kiện thiết kế ([C4] tr. 18)
Muốn vòng hở L = G_PR·G_dt cắt 0 dB tại ω_c với dự trữ pha PM thì cần hai điều kiện.

- **Điều kiện pha:** arg L(jω_c) = −180° + PM, suy ra

      A_c = PM − 180° − arg G_dt(jω_c)

- **Điều kiện biên độ:** |G_PR|·|G_dt| = 1, suy ra

      K_pr = cos A_c / |G_dt(jω_c)|

- Từ biểu thức tan A_c ở mục 2.2:

      K_r = tan A_c · K_pr·(ω1² − ω_c²)/ω_c ,   K_ir = K_r/(2ω_PRc)

### 2.4 Thay số (slide 10)
Chọn f_c = 1 kHz (bằng fs/20, thỏa điều kiện f_c ≤ fs/10 ở [C4] tr. 18) và PM = 60°.

| Bước | Tính | Kết quả |
|---|---|---|
| ω_c | 2π·1000 | 6283 rad/s |
| \|G_dt(jω_c)\| | 1/\|0,1 + j·0,005·6283\| = 1/31,42 | 0,03183 |
| arg G_iv(jω_c) | −arctan(31,42/0,1) | −89,82° |
| arg trễ | −ω_c·Td = −6283·75·10⁻⁶ rad | −27,00° |
| arg G_dt | −89,82 − 27,00 | −116,82° |
| A_c | 60 − 180 + 116,82 | **−3,18°** |
| K_pr | cos(3,18°)/0,03183 | **31,37 Ω** |
| K_r | tan(3,18°)·31,37·(ω_c² − ω1²)/ω_c | **10 931** |
| K_ir | 10 931/(2π) | **1740 Ω** |

- **Vì sao phải tính trễ ngay từ đầu?** Nếu bỏ qua trễ (arg G_dt = −89,82°), PM tính ra là 87°. Khi chạy số, trễ làm mất thêm 27°. Thiết kế có trễ cho PM = 60° khi chạy số. Slide 11 đối chiếu hai trường hợp này: 87° và 60°.
- **Hằng số thời gian** (slide 42 mục B, slide 11): cực kín gần ω1 là s ≈ −K_r/(2K_pr) ± jω1, nên τ = 2K_pr/K_r = 2·31,37/10 931 = 5,7 ms. Đây là thời gian sai lệch biên độ ở 50 Hz tắt dần.

## 3. Đối tượng của mạch vòng điện áp
**Slide 7** (cột phải), **slide 41** (Phụ lục A). **[C4] tr. 27**.

Cân bằng năng lượng trên tụ, bỏ qua tổn thất ([C4] tr. 27):

    ½·C·d(v_dc²)/dt = e_n·i_s − P_load

Ba bước biến đổi:
1. **Trung bình một chu kỳ lưới:** với i_s = I·sinθ và e_n = E·sinθ, trung bình của e_n·i_s là E·I/2. Chỉ có I (biên độ dòng đặt I_m*) là biến điều khiển.
2. **Tuyến tính hóa** quanh v_dc = V_dc + ṽ: ½·C·d(V_dc + ṽ)²/dt ≈ C·V_dc·dṽ/dt (bỏ số hạng bậc hai).
3. **Coi P_load là nhiễu.** Với tải nguồn dòng i_t (Hình 5.15), P_load = V_dc·i_t không chứa ṽ, nên không làm đổi đối tượng.

Kết quả:

    C·V_dc·s·ṽ = (E/2)·Ĩ   ⇒   G_v(s) = (E/2)/(C·V_dc·s) = 155,6/(2200·10⁻⁶·400·s) = 176,8/s

**So với bài giảng** ([C4] tr. 27 ghi G = −V_g/(C·V_c·s)):
- V_g ứng với E/2, vì nhóm dùng I là **biên độ** dòng, không phải giá trị hiệu dụng.
- Dấu "−" mất đi vì bài giảng quy ước i_s đi từ bộ biến đổi ra lưới, còn nhóm quy ước ngược lại. Vì vậy K_p, K_i của nhóm dương (slide 6, ghi chú in nghiêng).

## 4. PI áp – phương pháp gán cực
**Slide 12**, biến đổi phụ ở **slide 42 mục C, D**. **[C4] tr. 28**.

### 4.1 Công thức
Giả thiết vòng dòng kín bằng 1, đúng vì vòng dòng nhanh hơn khoảng 143 lần. Đặt K_g = E/(2·C·V_dc) = 176,8. Hàm truyền kín:

    ṽ/ṽ* = (K_g·K_p·s + K_g·K_i)/(s² + K_g·K_p·s + K_g·K_i)

So mẫu số với dạng chuẩn bậc hai s² + 2ξω_n·s + ω_n² ([C4] tr. 28):

    K_p = 2ξω_n/K_g = 2ξω_n·C·V_dc/(E/2) ,   K_i = ω_n²/K_g

Thay số với ξ = 0,707, f_n = 4,5 Hz, tức ω_n = 28,27 rad/s:
- K_p = 2·0,707·28,27/176,8 = **0,226 A/V**
- K_i = 28,27²/176,8 = **4,52 A/(V·s)**

### 4.2 Vì sao chọn f_n = 4,5 Hz (bảng ở slide 12)
f_n càng lớn thì vòng áp càng nhanh, nhưng **gợn 100 Hz** của u_dc đi qua K_p sinh ra hài bậc 3 trong dòng lưới. Có hai bước tính.

- **Gợn áp** (slide 42 mục D): C·V_dc·dṽ/dt = −P·cos2ωt, suy ra

      ΔV_pp = P/(ω·C·V_dc) = 2000/(314,16·2200·10⁻⁶·400) = 7,23 V

- **Hài bậc 3** (slide 42 mục C): I_m* dao động với biên độ a = K_p·ΔV_pp/2 = 0,82 A. Khi đó

      i_s* = (I_m + a·cos2ωt)·sinωt = I_m·sinωt + (a/2)·[sin3ωt − sinωt]

  Suy ra H3 ≈ (a/2)/I_s = K_p·ΔV_pp/(4·I_s) = 3,2%.

f_n = 6 Hz cho H3 = 4,2%, vượt giới hạn 4%. f_n = 4,5 Hz giữ H3 = 3,2% mà vòng áp vẫn đủ nhanh (sụt áp khi nhảy tải là 17,1 V, tức 4,3%).

### 4.3 Vì sao cột PM đều bằng 65°
Vòng hở là L = K_g·(K_p·s + K_i)/s², có pha bằng −180° + arctan(K_p·ω/K_i). Vì K_p/K_i = 2ξ/ω_n, tần số cắt luôn tỉ lệ với ω_n, nên **PM chỉ phụ thuộc ξ**. Với ξ = 0,707, PM ≈ 65° ở mọi f_n.

## 5. SOGI-PLL
**Slide 13**. **[C4] tr. 29** (SOGI) và **tr. 30** (PI của PLL).

**SOGI** ([C4] tr. 29):

    H_d = k·ω·s/(s² + k·ω·s + ω²) ,   H_q = k·ω²/(s² + k·ω·s + ω²)

- Tại ω = 100π, H_d = 1∠0° và H_q = 1∠−90°, cho hai điện áp trực giao.
- So với dạng chuẩn 2ξ = k: nhóm chọn **k = √2**, ứng với ξ = 0,707. Bài giảng ghi k = 0,71; slide 13 đã nêu khác biệt này.
- Đánh đổi: k lớn thì tắt nhanh hơn (τ = 2/(k·ω) = 4,5 ms) nhưng lọc hài kém hơn.

**PI của PLL** ([C4] tr. 30): sau khi tuyến tính hóa, sai lệch pha ε ≈ θ − θ̂ (đã chia cho E). Vòng gồm PI nối tiếp khâu tích phân 1/s, nên hàm truyền kín là

    G(s) = (K_p·s + K_i)/(s² + K_p·s + K_i)

So với dạng chuẩn: K_p = 2ξω_n, K_i = ω_n². Với ξ = 0,71 và f_n = 20 Hz (ω_n = 125,7 rad/s):
- K_p = **178,4**
- K_i = **15 791**
- Thời gian xác lập ≈ 4/(ξω_n) = 45 ms.

## 6. Số hóa (Phần 5)
**Slide 29–34**. **[DPE] tr. 5–6, 45–47**.

**Tustin** ([DPE] tr. 6, slide 29): xấp xỉ tích phân bằng hình thang cho s = (2/Ts)·(z − 1)/(z + 1).

**PI áp** (slide 30; [DPE] tr. 6, dạng gia số):

    u(k) = u(k−1) + K_p·[e(k) − e(k−1)] + (K_i·Ts/2)·[e(k) + e(k−1)]

- Suy ra q0 = K_p + K_i·Ts/2 = 0,226274 và q1 = −(K_p − K_i·Ts/2) = −0,226048.

**Khâu cộng hưởng của PR** (slide 31): thay s vào K_r·s/(s² + 2ω_PRc·s + ω1²), với K = 2/Ts = 40 000:

    R(z) = K_r·K·(1 − z⁻²) / [D0 + 2(ω1² − K²)·z⁻¹ + (K² − 2ω_PRc·K + ω1²)·z⁻²],
    D0 = K² + 2ω_PRc·K + ω1²

- Chia cho D0 được b0 = 0,2732, a1 = −1,99944, a2 = 0,99969.

**Chuẩn hóa** (slide 33; [DPE] tr. 45–46): heso = K·IN_max/OUT_max. Với PI áp:
- heso_P = K_p·U_dc,b/I_b = 0,226·500/20 = 5,654
- heso_I = K_i·Ts·U_dc,b/I_b = 5,65·10⁻³

**PLL số:** [DPE] tr. 47.

---

## Những chỗ trích trang trong slide nên sửa
Đối chiếu với [C4]:

| Slide | Đang ghi | Đúng ra là |
|---|---|---|
| 9 (bảng, dòng SOGI-PLL) | "bài giảng tr. 28" | tr. 29 |
| 13 (tiêu đề) | "bài giảng tr. 28–29" | tr. 29–30 |
| 14 (bảng: SOGI / PI của PLL) | tr. 28 / tr. 29 | tr. 29 / tr. 30 |
| 41 (tiêu đề Phụ lục A) | "bài giảng tr. 26" | tr. 27 (tr. 26 là đối tượng vòng dòng) |
| 12, 14 (PI áp) | "tr. 27" | tr. 27–28 (công thức K_p, K_i nằm ở tr. 28) |
