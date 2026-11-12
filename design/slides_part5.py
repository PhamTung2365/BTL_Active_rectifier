# -*- coding: utf-8 -*-
"""Noi dung slide Phan 5 (thiet ke dieu khien so) theo tai lieu Digital PE.
So lieu: design/digital_output.txt (digital_part5.py) va simulation/results_part5.txt (run_part5.m)."""
import os

from pptx_tools import M, P, T

RED = "C00000"
GRN = "2E7D32"
SIMFIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "simulation", "figures")
GREEN_FILL, RED_FILL = "E2EFDA", "FADBD8"

# --- so lieu mo phong (100% tai): TDD, H3, H5, H7, lech pha, sut ap, hoi phuc, loi khoi dong, PF, vot ap,
#     |i - i*|max ; c_* = bo dieu khien lien tuc (Phan 4), ci_* = lien tuc cai tien
SIM = {
    "c_ideal":        (3.36, 3.36, 0.08, 0.04, 1.79, 17.4, 202, 9.84, 0.9989, 18.4, 0.43),
    "c_harm":         (5.12, 3.59, 2.87, 2.26, 1.55, 17.4, 202, 8.23, 0.9990, 18.4, 1.25),
    "ci_ideal":       (0.14, 0.05, 0.05, 0.05, -0.05, 12.3, 142, 4.75, 0.9999, 12.8, 0.25),
    "ci_harm":        (0.38, 0.30, 0.18, 0.03, -0.13, 12.3, 142, 2.99, 0.9972, 12.8, 0.25),
    "dsp_base_ideal": (3.49, 3.49, 0.06, 0.04, 1.76, 17.4, 202, 9.85, 0.9988, 18.4, 0.50),
    "dsp_base_harm":  (5.24, 3.55, 2.94, 2.50, 1.52, 17.4, 202, 8.27, 0.9991, 18.4, 1.36),
    "dsp_tustin":     (5.22, 3.56, 2.87, 2.51, 1.54, 17.4, 202, 8.21, 0.9991, 18.4, 1.37),
    "dsp_nothd":      (5.25, 3.54, 2.97, 2.49, 1.53, 17.4, 202, 8.25, 0.9991, 18.4, 1.37),
    "dsp_noadc":      (5.24, 3.57, 2.89, 2.52, 1.51, 17.4, 202, 8.24, 0.9991, 18.4, 1.34),
    "dsp_sogi_euler": (5.27, 3.59, 2.96, 2.46, 2.63, 17.4, 202, 8.31, 0.9984, 18.4, 1.35),
    "dsp_imp_ideal":  (0.18, 0.05, 0.03, 0.07, -0.06, 12.3, 143, 4.69, 0.9999, 12.8, 0.37),
    "dsp_imp_harm":   (0.66, 0.32, 0.40, 0.38, -0.14, 12.3, 143, 2.98, 0.9972, 12.8, 0.43),
}

REMARK_XL = [
    P([("t", "Số ≈ liên tục: TDD 3,49 / 3,36% (lưới lý tưởng), 5,24 / 5,12% (lưới có hài); H3 do gợn 100 Hz, "
             "H5, H7 do hài áp lưới – giống hệt Phần 4")], bullet=True, sz=1300),
    P([("t", "Lệch pha 1,5–1,8° do gợn 100 Hz qua PI áp (như liên tục), không phải do số hóa")], bullet=True, sz=1300),
]
REMARK_DONG = [
    T("Đáp ứng động trùng với liên tục: vòng áp 6,4 Hz, vòng dòng 1 kHz ≪ fs = 20 kHz", bullet=True, sz=1500),
    T("Trễ 1,5Ts đã nằm trong thiết kế PR (PM 60°) ⇒ không cần chỉnh lại tham số", bullet=True, sz=1500),
]
REMARK_LC = [
    T("PR Tustin, tắt bù trễ θ_d, tắt lượng tử ADC: TDD thay đổi ≤ 0,03% ⇒ không đáng kể ở fs = 20 kHz", bullet=True,
      sz=1400),
    T("SOGI Euler tiến/lùi: dòng sớm pha thêm 1,1° (2,63° so với 1,52°) ⇒ khâu quyết định pha phải dùng Tustin + prewarp",
      bullet=True, sz=1400, color=RED),
    T("⇒ Cấu trúc hai tích phân của bài giảng + SOGI Tustin là đủ; số hóa không làm thay đổi kết luận của Phần 4",
      bullet=True, sz=1400),
]


def f2(x):
    return f"{x:.2f}".replace(".", ",")


def f1(x):
    return f"{x:.1f}".replace(".", ",")


def make(ctx):
    fig_png, subtitle, head, FIG = ctx["fig_png"], ctx["subtitle"], ctx["head"], ctx["FIG"]

    def pic_fit(sb, name, x, y, wmax, hmax, d=FIG, center=False):
        png, ar = fig_png(name, d=d)
        w, h = wmax, wmax / ar
        if h > hmax:
            h = hmax; w = h * ar
        if center:
            x = x + (wmax - w) / 2
        sb.picture(x, y, w, h, png, name)
        return w, h

    def s_cau_truc(sb):
        subtitle(sb, "Cấu trúc điều khiển trên DSP và giản đồ thời gian")
        w, h = pic_fit(sb, "fig5_dsp_structure.png", 0.4, 1.4, 12.5, 2.6, center=True)
        y = 1.4 + h + 0.1
        w2, h2 = pic_fit(sb, "fig5_timing.png", 0.4, y, 7.2, 7.1 - y)
        x0 = 0.4 + w2 + 0.25
        sb.text(x0, y + 0.05, 13.05 - x0, [
            head("Một chương trình ngắt mỗi Ts", sz=1700),
            P([("m", r"T_s=1/f_s=50\ \mu\mathrm{s}"), ("t", " cho mọi mạch vòng")], bullet=True, sz=1400),
            T("ADC kích tại đáy bộ đếm: đọc đúng dòng trung bình, không cần lọc chống chồng phổ", bullet=True, sz=1400),
            T("CMP mới nạp vào thanh ghi đệm, có hiệu lực ở chu kỳ sau", bullet=True, sz=1400),
            P([("t", "Tổng trễ "), ("m", r"T_d=T_s+0{,}5T_s=75\ \mu\mathrm{s}"), ("t", ": đúng giả thiết Phần 3")],
              bullet=True, sz=1400),
        ])

    def s_phuong_phap(sb):
        subtitle(sb, "Chọn phương pháp gián đoạn hóa (Bảng 3.1 – Digital PE)")
        rows = [
            [T("Phương pháp"), T("Xấp xỉ tích phân"), T("Ánh xạ"), T("Méo ≤ 3%")],
            [T("Euler lùi (chữ nhật)"), P([("m", r"u_k=u_{k-1}+\frac{T_s}{T_i}e_k")]), P([("m", r"s=\frac{z-1}{zT_s}")]),
             P([("m", r"f_s/f>20")])],
            [T("Euler tiến"), P([("m", r"u_{k+1}=u_k+\frac{T_s}{T_i}e_k")]), P([("m", r"s=\frac{z-1}{T_s}")]),
             P([("m", r"f_s/f>20")])],
            [T("Tustin (hình thang)"), P([("m", r"u_k=u_{k-1}+\frac{T_s}{2T_i}(e_k+e_{k-1})")]),
             P([("m", r"s=\frac{2}{T_s}\frac{z-1}{z+1}")]), P([("m", r"f_s/f>10")])],
        ]
        y = sb.table(0.47, 1.45, [2.9, 4.5, 2.9, 2.1], rows, sz=1300, row_h=0.42, name="Bang phuong phap")
        rows2 = [
            [T("Khâu"), T("f đặc trưng"), T("fs/f"), T("Chọn")],
            [T("Vòng dòng (tần số cắt)"), T("1 kHz"), T("20"), P([("t", "tại 1 kHz PR ≈ "), ("m", "K_p"),
                                                               ("t", ": chỉ còn ảnh hưởng của trễ")])],
            [T("PR (cộng hưởng)"), T("50 Hz"), T("400"), T("Hai khâu tích phân Euler (tr. 9)")],
            [T("SOGI"), T("50 Hz"), T("400"), T("Tustin + prewarp 50 Hz (phải đúng pha)")],
            [T("PLL"), T("20 Hz"), T("1000"), T("Euler lùi (tr. 47)")],
            [T("Vòng áp (T_ov = 25 ms)"), T("6,4 Hz"), T("3142"), T("Euler lùi (tr. 45)")],
            [T("Mở rộng: Notch (điểm chặn)"), T("100 Hz"), T("200"), T("Tustin + prewarp 100 Hz")],
        ]
        sb.table(0.47, y + 0.2, [3.4, 1.8, 1.7, 5.5], rows2, sz=1300, row_h=0.32,
                 fills={(1, 2): "FFF2CC", **{(6, c): "F2F2F2" for c in range(4)}}, name="Bang fs/f")

    def s_pi(sb):
        subtitle(sb, "Bộ điều chỉnh PI điện áp số và chuẩn hóa")
        sb.vline(6.67, 1.5, 5.4)
        sb.text(0.45, 1.45, 6.05, [
            head("Sai phân – Euler lùi (tr. 45)", sz=1800),
            M(r"u_p(k)=K_{pv}\,e(k)", sz=1600),
            M(r"u_i(k)=u_i(k-1)+K_{iv}T_s\,e(k)", sz=1600),
            M(r"I_m^*(k)=u_p(k)+u_i(k)", sz=1600),
            M(r"G_{PI}(z)=\frac{(K_{pv}+K_{iv}T_s)-K_{pv}z^{-1}}{1-z^{-1}}", sz=1600),
            P([("m", r"K_{pv}=0{,}226\ \mathrm{A/V},\ K_{iv}=2{,}57\ \mathrm{A/(V\,s)}"), ("t", " (T_ov = 25 ms)")], sz=1400),
            head("Chống bão hòa tích phân", sz=1800, before=8),
            T("Macro PI_NORMAL của tài liệu chỉ giới hạn đầu ra ⇒ tích phân vẫn tăng khi bão hòa", bullet=True, sz=1400),
            T("Bổ sung clamping: chỉ cập nhật u_i khi đầu ra chưa bão hòa", bullet=True, sz=1400),
        ])
        sb.text(6.85, 1.45, 6.1, [
            head("Chuẩn hóa (tr. 45–46)", sz=1800),
            P([("t", "Chia theo giá trị lớn nhất của mạch đo: "), ("m", r"U_{dc,b}=500\ \mathrm{V},\ I_b=20\ \mathrm{A}")],
              sz=1400),
            M(r"u_p^{dsp}(k)=heso\_P\cdot e^{dsp}(k),\quad heso\_P=K_{pv}\frac{U_{dc,b}}{I_b}", sz=1600),
            M(r"u_i^{dsp}(k)=u_i^{dsp}(k-1)+heso\_I\cdot e^{dsp}(k)", sz=1600),
            M(r"heso\_I=K_{iv}T_s\frac{U_{dc,b}}{I_b}", sz=1600),
            M(r"heso\_P=5{,}657,\quad heso\_I=3{,}214\cdot10^{-3}", sz=1600),
            P([("t", "Giới hạn "), ("m", r"I_m^{*,dsp}\in[0;\,1]"), ("t", " (= 0…20 A)")], bullet=True, sz=1400),
        ])

    def s_pr(sb):
        subtitle(sb, "Bộ điều chỉnh PR số: cấu trúc hai khâu tích phân (Digital PE tr. 9)")
        w, h = pic_fit(sb, "fig5_pr_structure.png", 0.4, 1.4, 12.5, 2.95, center=True)
        y = 1.4 + h + 0.05
        sb.vline(6.67, y, 7.1 - y)
        sb.text(0.45, y, 6.05, [
            M(r"v_{pre}(k)=v(k-1),\quad w(k)=w(k-1)+T_sv_{pre}(k)", sz=1400),
            M(r"u(k)=K_re(k)-2\omega_{rc}v_{pre}(k)-\omega_1^2w(k)", sz=1400),
            M(r"v(k)=v(k-1)+T_su(k)", sz=1400),
            M(r"y(k)=K_pe(k)+\cos\theta_d\,v_{pre}(k)-\omega_1\sin\theta_d\,w(k)", sz=1400),
        ])
        sb.text(6.85, y, 6.1, [
            P([("t", "PR lý tưởng: cực "), ("t", "đúng trên đường tròn đơn vị, lệch tần số ≈ "),
               ("m", r"\omega_1^2T_s^2/24\approx10^{-5}")], bullet=True, sz=1400),
            P([("t", "Bù trễ "), ("m", r"\theta_d=1{,}5\,\omega_1T_s=1{,}35^\circ"),
               ("t", ": nhỏ với khâu cơ bản, cần cho khâu cộng hưởng hài bậc h (bậc 7: 9,5°)")], bullet=True, sz=1400),
            P([("t", "Trong DSP dùng "), ("m", r"x_2=\omega_1w"), ("t", " để hai trạng thái cùng bậc độ lớn (float32)")],
              bullet=True, sz=1400),
        ])

    def s_pr_ss(sb):
        subtitle(sb, "Bộ điều chỉnh PR số: so sánh các phương pháp gián đoạn hóa")
        w, h = pic_fit(sb, "fig5_PR_discrete.png", 0.35, 1.4, 7.6, 5.6)
        x0 = 0.35 + w + 0.25
        rows = [
            [T("Phương pháp"), T("f đỉnh (Hz)"), T("|C| 50 Hz")],
            [T("Liên tục"), T("50,0000"), T("1771")],
            [T("Euler lùi (thay s)"), T("49,9937"), T("1006")],
            [T("Euler tiến (thay s)"), T("50,0014"), T("8138")],
            [T("Tustin + prewarp"), T("50,0000"), T("1771")],
            [T("Hai tích phân (bài giảng)"), T("50,0044"), T("1771")],
        ]
        W = 13.05 - x0
        y = sb.table(x0, 1.5, [W - 2.5, 1.35, 1.15], rows, sz=1300, row_h=0.36,
                     fills={(2, 2): RED_FILL, (3, 2): RED_FILL, (5, 0): GREEN_FILL, (5, 1): GREEN_FILL,
                            (5, 2): GREEN_FILL}, name="Bang PR")
        sb.text(x0, y + 0.15, W, [
            T("Thay s bằng Euler lùi: tăng giảm chấn, đỉnh cộng hưởng −4,9 dB", bullet=True, sz=1400),
            T("Thay bằng Euler tiến: giảm giảm chấn; PR lý tưởng sẽ có cực ngoài đường tròn đơn vị ⇒ mất ổn định",
              bullet=True, sz=1400),
            T("Hai tích phân (Euler tiến + Euler lùi): trùng liên tục và Tustin + prewarp, không cần tính tan(·)",
              bullet=True, sz=1400, color=GRN),
        ])

    def s_pll(sb):
        subtitle(sb, "SOGI-PLL số: khâu quyết định pha của dòng đặt")
        sb.vline(6.67, 1.5, 5.4)
        sb.text(0.45, 1.45, 6.05, [
            head("SOGI – pha của SOGI là pha của i_s*", sz=1700),
            T("Euler tiến/lùi (đơn giản, như PR):", sz=1400),
            M(r"D(e^{j\omega_0T_s})=1\angle+0{,}9^\circ,\quad Q=1\angle-88{,}6^\circ", sz=1400),
            P([("t", "⇒ PLL khóa lệch ≈ 1°, dòng sớm pha lưới (kiểm chứng ở mô phỏng)")], sz=1400, color=RED),
            T("Tustin + prewarp 50 Hz (2 biquad, DF-II chuyển vị):", sz=1400, before=4),
            M(r"D(z)=\frac{0{,}010985\,(1-z^{-2})}{1-1{,}97779z^{-1}+0{,}97803z^{-2}}", sz=1400),
            M(r"D=1\angle0^\circ,\quad Q=1\angle-90^\circ", sz=1400),
            T("⇒ chọn Tustin + prewarp cho SOGI", sz=1400, color=GRN),
        ])
        sb.text(6.85, 1.45, 6.1, [
            head("PLL – tr. 47 (góc, tần số dạng pu)", sz=1700),
            M(r"\varepsilon(k)=e_q/e_d,\quad y_i(k)=y_i(k-1)+heso\_I\,\varepsilon(k)", sz=1400),
            M(r"f^{dsp}(k)=f_0^{dsp}+heso\_P\,\varepsilon(k)+y_i(k)", sz=1400),
            M(r"\theta^{dsp}(k)=\theta^{dsp}(k-1)+T_sF_b\,f^{dsp}(k)", sz=1400),
            P([("m", r"\theta^{dsp}\in[0;1)"), ("t", " dùng trực tiếp với __sinpuf32 / __cospuf32 (TMU)")], sz=1300),
            P([("t", "Park và "), ("m", r"i_s^*"), ("t", " phải dùng cùng góc "), ("m", r"\theta^{dsp}(k-1)"),
               ("t", "; dùng góc sau cập nhật ⇒ sớm pha "), ("m", r"\omega_0T_s=0{,}9^\circ")], sz=1300, color=RED),
            head("Quy tắc rút ra", sz=1700, before=8),
            T("Khâu cần đúng pha / tần số tại một điểm (SOGI; Notch ở phần mở rộng): Tustin + prewarp", bullet=True,
              sz=1400),
            T("Khâu tích phân thông thường (PI, NCO): Euler lùi như bài giảng", bullet=True, sz=1400),
        ])

    def s_chuan_hoa(sb):
        subtitle(sb, "Chuẩn hóa tín hiệu đo, hệ số và PWM (Digital PE tr. 43–46)")
        rows = [
            [T("Đại lượng"), T("Dải đo (cơ sở)"), T("Chuẩn hóa ADC"), T("1 LSB")],
            [P([("m", "i_s"), ("t", " (lưỡng cực)")]), T("±20 A"), P([("m", r"(in-2048)/2^{12}\cdot2")]), T("9,8 mA")],
            [P([("m", "e_n"), ("t", " (lưỡng cực)")]), T("±450 V"), P([("m", r"(in-2048)/2^{12}\cdot2")]), T("0,22 V")],
            [P([("m", "u_{dc}"), ("t", " (đơn cực)")]), T("0…500 V"), P([("m", r"in/2^{12}")]), T("0,12 V")],
        ]
        y = sb.table(0.47, 1.45, [2.6, 2.4, 4.6, 2.8], rows, sz=1400, row_h=0.36, name="Bang ADC")
        rows2 = [
            [T("Khâu"), T("Hệ số đã chuẩn hóa (K·IN_max/OUT_max)"), T("Giá trị")],
            [T("PI áp"), P([("m", r"heso\_P;\ heso\_I")]), T("5,657; 3,214·10⁻³")],
            [T("PR dòng"), P([("m", r"k_p=K_pI_b/U_b;\ k_r=K_rI_b/U_b")]), T("1,394; 485,8")],
            [T(""), P([("m", r"\omega_1T_s;\ \cos\theta_d;\ \sin\theta_d")]), T("0,01571; 0,99972; 0,02356")],
            [T("PI PLL"), P([("m", r"K_{p}/(2\pi F_b);\ K_{i}T_s/(2\pi F_b)")]), T("0,284; 1,257·10⁻³")],
            [T("Khối chia"), P([("m", r"m=u_s^{dsp}\,(U_b/U_{dc,b})/u_{dc}^{dsp}")]), T("U_b/U_dc,b = 0,9")],
        ]
        y = sb.table(0.47, y + 0.2, [2.6, 6.1, 3.7], rows2, sz=1400, row_h=0.36, name="Bang he so")
        sb.text(0.47, y + 0.15, 12.4, [
            P([("t", "PWM 16 bit, 100 MHz đếm lên–xuống: TBPRD = 2500; "),
               ("m", r"CMPA=\frac{1+m}{2}TBPRD,\ CMPB=\frac{1-m}{2}TBPRD"), ("t", "; 1 LSB = 0,04% ≈ 0,32 V")],
              bullet=True, sz=1400),
        ])

    def s_on_dinh(sb):
        subtitle(sb, "Kiểm tra ổn định trong miền z (đối tượng ZOH, trễ tính toán z⁻¹)")
        w, h = pic_fit(sb, "fig5_current_loop_z.png", 0.35, 1.4, 8.0, 3.6)
        sb.text(0.45, 1.4 + h + 0.1, 7.9, [
            M(r"G_{iv}(z)=\frac{9{,}995\cdot10^{-3}}{z-0{,}9990005},\quad L_i(z)=G_{PR}(z)\,z^{-1}G_{iv}(z)", sz=1500),
            P([("t", "Cực kín: "), ("m", r"0{,}9905\pm j0{,}0128;\ 0{,}509\pm j0{,}235"), ("t", "; max|z| = 0,9906 < 1")],
              sz=1400),
        ])
        x0 = 0.35 + w + 0.25
        W = 13.05 - x0
        rows = [
            [T("Vòng dòng"), T("fc"), T("PM"), T("GM")],
            [T("Liên tục, trễ 1,5Ts"), T("1000"), T("60,0°"), T("10,4")],
            [T("Số, hai tích phân"), T("996"), T("60,1°"), T("10,1")],
            [T("Số, Tustin"), T("1004"), T("59,9°"), T("10,0")],
        ]
        y = sb.table(x0, 1.5, [W - 2.7, 0.8, 0.95, 0.95], rows, sz=1300, row_h=0.36, name="Bang dong z")
        rows2 = [
            [T("Vòng áp (số, T_ov = 25 ms)"), T("fc"), T("PM")],
            [T("100% tải"), T("6,3"), T("90°")],
            [T("50% tải"), T("6,5"), T("82°")],
            [T("P = const"), T("6,6"), T("74°")],
        ]
        y = sb.table(x0, y + 0.25, [W - 1.9, 0.9, 1.0], rows2, sz=1300, row_h=0.36, name="Bang ap z")
        sb.text(x0, y + 0.15, W, [
            T("Mô hình số khớp thiết kế liên tục có trễ 1,5Ts ⇒ giả thiết ở Phần 3 đúng", bullet=True, sz=1400),
            T("Vòng áp: GM 46,6 dB; PLL: PM 66° (liên tục 65,7°)", bullet=True, sz=1400),
        ])

    def s_mo_hinh(sb):
        subtitle(sb, "Mô hình mô phỏng bộ điều khiển số (AR_digital.slx)")
        w, h = pic_fit(sb, "sim5_model_ctrl.png", 0.35, 1.4, 8.0, 5.6, d=SIMFIG)
        x0 = 0.35 + w + 0.3
        sb.text(x0, 1.45, 13.05 - x0, [
            head("Giống phần cứng", sz=1800),
            T("ADC: lấy mẫu Ts tại đáy bộ đếm, mã 12 bit (lượng tử + giới hạn 0…4095)", bullet=True, sz=1400),
            T("Chương trình ngắt dsp_isr.m: toàn bộ thuật toán, float32, biến pu", bullet=True, sz=1400),
            T("Thanh ghi so sánh nạp ở chu kỳ sau (z⁻¹)", bullet=True, sz=1400),
            T("ePWM 16 bit: bộ đếm 0…2500, nhánh a dẫn khi CTR < CMPA", bullet=True, sz=1400),
            head("Mạch lực, kịch bản như Phần 4", sz=1800, before=8),
            T("Cấu trúc cơ sở theo bài giảng (T_ov = 25 ms)", bullet=True, sz=1400),
            T("Tùy chọn: PR Tustin, tắt bù trễ, tắt lượng tử ADC, SOGI Euler", bullet=True, sz=1400),
            T("Mở rộng: sw_notch = sw_ff = 1 (Notch + feedforward)", bullet=True, sz=1400),
        ])

    def s_kq_xl(sb):
        subtitle(sb, "Kết quả cấu trúc cơ sở: số và liên tục – chất lượng dòng lưới (100% tải)")
        w, h = pic_fit(sb, "sim5_cmp_spectrum.png", 0.4, 1.4, 12.5, 2.25, d=SIMFIG, center=True)
        c4i, c4h, di, dh = SIM["c_ideal"], SIM["c_harm"], SIM["dsp_base_ideal"], SIM["dsp_base_harm"]
        cs = [c4i, di, c4h, dh]
        rows = [
            [T("Chỉ tiêu"), T("Liên tục – lý tưởng"), T("Số – lý tưởng"), T("Liên tục – có hài"), T("Số – có hài")],
            [T("TDD (%)")] + [T(f2(r[0])) for r in cs],
            [T("H3 / H5 / H7 (%)")] + [T(f"{f2(r[1])} / {f2(r[2])} / {f2(r[3])}") for r in cs],
            [T("Lệch pha (°)")] + [T(f2(r[4])) for r in cs],
            [T("PF")] + [T(f"{r[8]:.4f}".replace(".", ",")) for r in cs],
        ]
        y = sb.table(0.9, 1.4 + h + 0.15, [2.6, 2.4, 2.4, 2.4, 2.4], rows, sz=1300, row_h=0.31, name="Bang so lien tuc")
        sb.text(0.9, y + 0.08, 12.0, REMARK_XL)

    def s_kq_dong(sb):
        subtitle(sb, "Kết quả cấu trúc cơ sở: số và liên tục – đáp ứng động (lưới lý tưởng)")
        w1, h1 = pic_fit(sb, "sim5_cmp_loadstep.png", 0.35, 1.4, 7.4, 2.7, d=SIMFIG)
        w2, h2 = pic_fit(sb, "sim5_cmp_startup.png", 0.35, 1.4 + h1 + 0.1, 7.4, 2.7, d=SIMFIG)
        x0 = 0.35 + max(w1, w2) + 0.3
        c, d = SIM["c_ideal"], SIM["dsp_base_ideal"]
        rows = [
            [T("Chỉ tiêu"), T("Liên tục"), T("Số")],
            [T("Sụt áp 50→100%"), T(f"{f1(c[5])} V"), T(f"{f1(d[5])} V")],
            [T("Về ±1%"), T(f"{c[6]} ms"), T(f"{d[6]} ms")],
            [T("Vọt áp 100→50%"), T(f"{f1(c[9])} V"), T(f"{f1(d[9])} V")],
            [T("Lỗi dòng khởi động"), T(f"{f1(c[7])} A"), T(f"{f1(d[7])} A")],
        ]
        W = 13.05 - x0
        y = sb.table(x0, 1.5, [W - 2.4, 1.2, 1.2], rows, sz=1400, row_h=0.4, name="Bang dong so")
        sb.text(x0, y + 0.25, W, REMARK_DONG)

    def s_lua_chon(sb):
        subtitle(sb, "Ảnh hưởng của các lựa chọn khi số hóa (cấu trúc cơ sở, lưới có hài, 100% tải)")
        rows = [[T("Phương án"), T("TDD"), T("H3 / H5 / H7 (%)"), T("Lệch pha"), T("|i − i*| max"), T("Lỗi khởi động")]]
        for k, lab in [("c_harm", "Liên tục (Phần 4)"), ("dsp_base_harm", "Số: PR hai tích phân + bù trễ, SOGI Tustin"),
                       ("dsp_tustin", "Số: PR Tustin + prewarp"), ("dsp_nothd", "Số: không bù trễ (θ_d = 0)"),
                       ("dsp_noadc", "Số: không lượng tử ADC"), ("dsp_sogi_euler", "Số: SOGI Euler tiến/lùi")]:
            r = SIM[k]
            rows.append([T(lab), T(f"{f2(r[0])}%"), T(f"{f2(r[1])} / {f2(r[2])} / {f2(r[3])}"), T(f"{f2(r[4])}°"),
                         T(f"{f2(r[10])} A"), T(f"{f1(r[7])} A")])
        y = sb.table(0.47, 1.45, [4.9, 1.2, 2.4, 1.3, 1.4, 1.3], rows, sz=1400, row_h=0.4,
                     fills={**{(2, c): GREEN_FILL for c in range(6)}, (6, 3): RED_FILL}, name="Bang lua chon")
        sb.text(0.47, y + 0.25, 12.4, REMARK_LC)

    def s_mr_ly(sb):
        subtitle(sb, "Mở rộng – số hóa cấu trúc cải tiến: Notch 100 Hz và feedforward e_n")
        sb.vline(6.67, 1.5, 5.4)
        sb.text(0.45, 1.45, 6.05, [
            head("Notch 100 Hz – Tustin + prewarp", sz=1700),
            M(r"G_N(z)=\frac{0{,}98454\,(1-1{,}99900z^{-1}+z^{-2})}{1-1{,}96810z^{-1}+0{,}96907z^{-2}}", sz=1500),
            T("Biquad DF-II chuyển vị (2 trạng thái), trên u_dc đã chuẩn hóa", bullet=True, sz=1400),
            P([("t", "Điểm không đúng 100,000 Hz, "), ("m", r"|G_N|\approx10^{-13}")], bullet=True, sz=1400),
            T("Nếu dùng Euler lùi: điểm không lệch về 99,98 Hz, chỉ suy giảm 30 dB ⇒ gợn lọt qua",
              bullet=True, sz=1400, color=RED),
            head("PI áp với T_ov = 15 ms", sz=1700, before=8),
            M(r"heso\_P=9{,}428,\quad heso\_I=5{,}357\cdot10^{-3}", sz=1500),
            T("Vòng áp số (có Notch): fc ≈ 10,5 Hz, PM 73–83°, GM ≥ 39 dB", bullet=True, sz=1400),
        ])
        sb.text(6.85, 1.45, 6.1, [
            head("Feedforward e_n trong DSP", sz=1700),
            M(r"u_s^{dsp}(k)=e_n^{dsp}(k)-u_L^{dsp}(k)", sz=1500),
            T("Cùng thang U_b nên cộng trực tiếp, không cần hệ số", bullet=True, sz=1400),
            head("Giới hạn do trễ 1,5Ts", sz=1700, before=8),
            P([("t", "Điện áp bù tới chậm 1,5Ts ⇒ ở bậc h còn lại phần chưa bù")], sz=1400),
            M(r"\Delta_h=2\sin(0{,}75\,h\,\omega_1T_s)", sz=1400),
            T("Bậc 3: 7%, bậc 5: 12%, bậc 7: 16%", bullet=True, sz=1400),
            P([("t", "Lưới có hài 3% ở bậc 7 ⇒ ước tính H7 ≈ 0,38% dòng định mức")], bullet=True, sz=1400),
            T("Cải thiện nếu cần: dự báo e_n trước 1,5Ts (từ SOGI) hoặc khâu cộng hưởng hài", bullet=True, sz=1400),
        ])

    def s_mr_kq(sb):
        subtitle(sb, "Mở rộng – kết quả số hóa cấu trúc cải tiến (100% tải)")
        w, h = pic_fit(sb, "sim5x_cmp_spectrum.png", 0.4, 1.4, 12.5, 2.15, d=SIMFIG, center=True)
        cs = [SIM["dsp_base_ideal"], SIM["dsp_imp_ideal"], SIM["dsp_base_harm"], SIM["dsp_imp_harm"]]
        ci = [None, SIM["ci_ideal"], None, SIM["ci_harm"]]
        rows = [
            [T("Chỉ tiêu (số)"), T("Cơ sở – lý tưởng"), T("Cải tiến – lý tưởng"), T("Cơ sở – có hài"), T("Cải tiến – có hài")],
            [T("TDD (%)")] + [T(f2(r[0]) + (f" (liên tục {f2(c[0])})" if c else "")) for r, c in zip(cs, ci)],
            [T("H3 / H5 / H7 (%)")] + [T(f"{f2(r[1])} / {f2(r[2])} / {f2(r[3])}") for r in cs],
            [T("Lệch pha (°)")] + [T(f2(r[4])) for r in cs],
            [T("Sụt áp / hồi phục")] + [T(f"{f1(r[5])} V / {r[6]} ms") for r in cs],
            [T("Lỗi dòng khởi động")] + [T(f"{f1(r[7])} A") for r in cs],
        ]
        fills = {(1, 3): RED_FILL, (1, 2): GREEN_FILL, (1, 4): GREEN_FILL}
        y = sb.table(0.9, 1.4 + h + 0.12, [2.6, 2.4, 2.4, 2.4, 2.4], rows, sz=1300, row_h=0.29, fills=fills,
                     name="Bang mo rong so")
        sb.text(0.9, y + 0.06, 12.0, [
            T("Số hóa giữ nguyên hiệu quả của Notch + FF; H5, H7 còn lại khớp ước tính do trễ 1,5Ts của feedforward",
              sz=1300, i=True),
        ])

    def s_ma_c(sb):
        subtitle(sb, "E. Chương trình ngắt trên DSP (giả mã C)")
        code = [
            "__interrupt void adca_isr(void)        // CTR = 0, mỗi Ts = 50 us",
            "{  is  = (AdcResult.IS  - 2048.0f)*(2.0f/4096);     // pu I_b",
            "   en  = (AdcResult.EN  - 2048.0f)*(2.0f/4096);     // pu U_b",
            "   udc =  AdcResult.UDC*(1.0f/4096);                // pu Udc_b",
            "   sd = BIQUAD(&sogiD, en);  sq = BIQUAD(&sogiQ, en);  // SOGI Tustin prewarp",
            "   s = __sinpuf32(th);  c = __cospuf32(th);           // góc θ(k-1) cho Park và i*",
            "   PI_PLL((sd*c + sq*s)/(sd*s - sq*c));  th += TsFb*(f0 + PI_PLL.OUT);  if (th >= 1) th -= 1;",
            "   udcf = udc + sw_notch*(BIQUAD(&notch, udc) - udc); // Notch 100 Hz",
            "   if (state == WAIT) { reset_ctrl(); CMPA = CMPB = 0; return; }",
            "   PI_CLAMP(&piv, vref - udcf);  iref = piv.OUT*s;",
            "   e = iref - is;  vpre = x1;  x2 += w1Ts*vpre;     // PR hai tích phân",
            "   x1 += Ts*(kr*e - 2*wrc*vpre - w1*x2);",
            "   uL = kp*e + cos_thd*vpre - sin_thd*x2;",
            "   us = sw_ff*en - uL;  m = __fsat(us*Ub_Udcb/fmaxf(udc, udc_min), 1, -1);",
            "   EPwm1Regs.CMPA.bit.CMPA = (1 + m)*0.5f*TBPRD;   // nạp shadow -> chu kỳ sau",
            "   EPwm2Regs.CMPA.bit.CMPA = (1 - m)*0.5f*TBPRD;  }",
        ]
        sb.text(0.6, 1.5, 12.2, [T(c, sz=1350, font="Consolas", after=0) for c in code])

    return {"p5": [s_cau_truc, s_phuong_phap, s_pi, s_pr, s_pr_ss, s_pll, s_chuan_hoa, s_on_dinh, s_mo_hinh,
                   s_kq_xl, s_kq_dong, s_lua_chon, s_mr_ly, s_mr_kq],
            "appendix": [s_ma_c]}
