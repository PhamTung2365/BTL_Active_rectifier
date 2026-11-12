# -*- coding: utf-8 -*-
"""Noi dung slide bo sung Phan 3 (han che cau truc co so) va Phan 4 (mo phong).
So lieu lay tu simulation/results_part4.txt (run_part4.m)."""
import os

from pptx_tools import M, P, T

RED = "C00000"
GRN = "2E7D32"
SIMFIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "simulation", "figures")

# --- so lieu mo phong (100% tai) ---
#             TDD    H3    H5    H7   lech pha  sut(V) hoi phuc(ms) loi khoi dong(A)  PF
R = {
    "base_ideal": (3.36, 3.36, 0.08, 0.04, 1.79, 17.4, 202, 9.8, 0.9989),
    "base_harm":  (5.12, 3.59, 2.87, 2.26, 1.55, 17.4, 202, 8.2, 0.9990),
    "base_Tov15": (5.70, 5.70, 0.15, 0.07, 3.03, 12.0, 144, 10.4, 0.9969),
    "notch_harm": (4.99, 3.31, 3.00, 2.22, -0.13, 12.3, 142, 6.4, 0.9996),
    "ff_harm":    (3.39, 3.38, 0.24, 0.05, 1.62, 17.4, 202, 5.1, 0.9960),
    "imp_ideal":  (0.14, 0.05, 0.05, 0.05, -0.05, 12.3, 142, 4.8, 0.9999),
    "imp_harm":   (0.38, 0.30, 0.18, 0.03, -0.13, 12.3, 142, 3.0, 0.9972),
}
# vot ap khi giam tai 100 -> 50 % (V, ms)
OVER = {"base": (18.4, 192), "imp": (12.8, 139)}


def f2(x):
    return f"{x:.2f}".replace(".", ",")


def f1(x):
    return f"{x:.1f}".replace(".", ",")


def make(ctx):
    """ctx: dict voi fig_png, subtitle, head, FIG."""
    fig_png, subtitle, head = ctx["fig_png"], ctx["subtitle"], ctx["head"]

    def pic_fit(sb, name, x, y, wmax, hmax, d=SIMFIG, center=False):
        png, ar = fig_png(name, d=d)
        w, h = wmax, wmax / ar
        if h > hmax:
            h = hmax; w = h * ar
        if center:
            x = x + (wmax - w) / 2
        sb.picture(x, y, w, h, png, name)
        return w, h

    # ------------------------------------------------------------- Phan 3
    def s_han_che(sb):
        subtitle(sb, "Hạn chế của cấu trúc cơ sở (theo bài giảng)")
        rows = [
            [T("Vấn đề"), T("Nguyên nhân"), T("Hệ quả (ước lượng)")],
            [P([("t", "Gợn 100 Hz trên "), ("m", "u_{dc}")]),
             P([("m", r"\Delta V_{pp}=P/(\omega CV_{dc})\approx7\ \mathrm{V}"), ("t", " đi qua "), ("m", "K_{pv}"),
                ("t", " vào "), ("m", "I_m^*")]),
             [P([("m", r"H_3\approx K_{pv}\Delta V/(2\hat I_s)"), ("t", " ⇒ phải chọn "), ("m", r"T_{ov}=25\ \mathrm{ms}")]),
              T("Vòng áp chậm; dòng lệch pha ≈ 1,8° so với lưới")]],
            [P([("m", "e_n"), ("t", " là nhiễu của mạch vòng dòng")]),
             P([("t", "PR chỉ có khuếch đại lớn tại 50 Hz; ở 150–350 Hz chỉ ≈ "), ("m", "K_p")]),
             [P([("m", r"|i_h/e_h|\approx1/|K_p+jh\omega_1L|\approx0{,}032\ \mathrm{A/V}")]),
              T("1% hài áp lưới ⇒ ≈ 0,8% hài dòng (so với định mức)")]],
            [T("Khởi động"),
             P([("m", "u_s^*"), ("t", " bắt đầu từ 0 ⇒ toàn bộ "), ("m", "e_n"), ("t", " đặt lên cuộn cảm")]),
             P([("t", "Sai lệch dòng ≈ "), ("m", r"e_n/K_p\approx10\ \mathrm{A}"), ("t", " trong vài chu kỳ đầu")])],
        ]
        y = sb.table(0.47, 1.5, [2.9, 4.6, 4.9], rows, sz=1600, row_h=0.62, name="Bang han che")
        sb.text(0.47, y + 0.25, 12.4, [
            head("Hướng cải tiến (kiểm chứng ở Phần 4)"),
            P([("t", "Lọc Notch 100 Hz trên "), ("m", "u_{dc}"), ("t", " đo về ⇒ tách gợn khỏi vòng áp ⇒ giảm "),
               ("m", r"T_{ov}"), ("t", " về 15 ms")], bullet=True),
            P([("t", "Feedforward "), ("m", "e_n"), ("t", " trước khối chia: "), ("m", r"u_s^*=e_n-u_L^*"),
               ("t", " ⇒ PR chỉ còn bù sụt áp trên "), ("m", "L")], bullet=True),
        ])

    # ------------------------------------------------------------- Phan 4
    def s_mo_hinh_luc(sb):
        subtitle(sb, "Mô hình mô phỏng – mạch lực (Specialized Power Systems)")
        w, h = pic_fit(sb, "sim4_model_power.png", 0.4, 1.45, 12.5, 2.4, center=True)
        y = 1.45 + h + 0.2
        rows = [
            [T("Phần tử"), T("Thiết lập"), T("Ghi chú")],
            [T("Cầu H (Universal Bridge)"), P([("t", "2 nhánh IGBT/diode, "), ("m", r"R_{on}=1\ \mathrm{m\Omega},\ V_f=0")]),
             T("Mặc định thư viện")],
            [T("Snubber"), P([("m", r"R_s=10^5\ \Omega,\ C_s=\infty")]), T("Mặc định thư viện")],
            [T("Tụ DC"), P([("m", r"C=2200\ \mu\mathrm{F}")]), T("Nạp sẵn đến 311 V")],
            [T("Tải"), P([("m", r"2\times160\ \Omega")]), T("Một nửa đóng/cắt bằng khóa")],
            [T("Bước tính"), P([("t", "powergui rời rạc "), ("m", r"0{,}25\ \mu\mathrm{s}")]), T("Solver ode3, bước cố định")],
        ]
        sb.table(1.3, y, [3.6, 4.4, 2.8], rows, sz=1400, row_h=0.36, name="Bang phan tu")

    def s_mo_hinh_dk(sb):
        subtitle(sb, "Mô hình mô phỏng – bộ điều khiển")
        w, h = pic_fit(sb, "sim4_model_ctrl.png", 0.4, 1.45, 8.2, 5.5)
        x0 = 0.4 + w + 0.3
        sb.text(x0, 1.45, 13.0 - x0, [
            head("Tổ chức như file mẫu", sz=1800),
            T("H-Bridge – AC_DC CONTROLLER – RESULT, nối bằng Goto/From", bullet=True, sz=1500),
            T("Vctrl, Cctrl: Enabled Subsystem (cho phép tại t = 0,1 s)", bullet=True, sz=1500),
            head("Bộ điều khiển liên tục", sz=1800, before=8),
            T("PI áp, PR dòng, SOGI-PLL dạng hàm truyền theo s", bullet=True, sz=1500),
            T("PWM đơn cực 20 kHz, so sánh trực tiếp (không trễ số)", bullet=True, sz=1500),
            T("Phần 5: thay bằng bộ điều khiển số", sz=1400, i=True),
            head("Công tắc cấu trúc", sz=1800, before=8),
            P([("m", r"sw_{notch}=sw_{ff}=0"), ("t", ": theo bài giảng")], bullet=True, sz=1500),
            P([("m", r"sw_{notch}=sw_{ff}=1"), ("t", ": cải tiến")], bullet=True, sz=1500),
        ])

    def s_kich_ban(sb):
        subtitle(sb, "Kịch bản mô phỏng và tiêu chí đánh giá")
        rows = [
            [T("Thời điểm"), T("Sự kiện")],
            [T("0 – 0,1 s"), T("PWM khóa: cầu diode nạp tụ (tải 50%); PLL bắt pha")],
            [T("0,1 s"), P([("t", "Cho phép điều khiển; "), ("m", "u_{dc}^*"), ("t", " tăng dốc 311 → 400 V trong 0,15 s")])],
            [T("0,6 s"), T("Nhảy tải 50% → 100% (2 kW)")],
            [T("1,0 s"), T("Nhảy tải 100% → 50%")],
        ]
        y = sb.table(0.47, 1.45, [2.0, 10.4], rows, sz=1400, row_h=0.33, name="Bang dien bien")
        rows2 = [
            [T("Kịch bản lưới"), T("Điện áp lưới"), T("THD áp")],
            [T("1. Lưới lý tưởng"), P([("m", r"e_n=311\sin\omega_1t")]), T("0%")],
            [T("2. Lưới có hài bậc 3, 5, 7"),
             P([("m", r"e_n=311\,[\sin\omega_1t+0{,}05\sin3\omega_1t+0{,}04\sin5\omega_1t+0{,}03\sin7\omega_1t]")]),
             T("7,1%")],
        ]
        y = sb.table(0.47, y + 0.2, [3.1, 7.9, 1.4], rows2, sz=1400, row_h=0.33, name="Bang kich ban luoi")
        sb.text(0.47, y + 0.15, 12.4, [
            head("Tiêu chí", sz=1800),
            P([("t", "Sóng hài dòng: FFT 5 chu kỳ trước mỗi bước tải, so với IEEE 1547 theo dòng định mức "),
               ("m", r"\hat I_R=12{,}86\ \mathrm{A}"), ("t", ": TDD < 5%, "), ("m", "H_{h<11}"), ("t", " < 4%")],
              bullet=True, sz=1400),
            P([("t", "Đáp ứng động: độ sụt / vọt "), ("m", "u_{dc}"), ("t", " (lọc trung bình 10 ms), thời gian về ±1%")],
              bullet=True, sz=1400),
            P([("t", "Hệ số công suất, góc lệch pha cơ bản giữa "), ("m", "i_s"), ("t", " và "), ("m", "e_n")],
              bullet=True, sz=1400),
        ])

    def s_co_so_tong(sb):
        subtitle(sb, "Cấu trúc cơ sở – toàn cảnh (lưới lý tưởng)")
        w, h = pic_fit(sb, "sim4_base_ideal_overview.png", 0.35, 1.42, 8.2, 5.6)
        x0 = 0.35 + w + 0.25
        b = R["base_ideal"]
        sb.text(x0, 1.45, 13.05 - x0, [
            head("Khởi động", sz=1800),
            P([("t", "Cầu diode: "), ("m", "u_{dc}"), ("t", " ≈ 288 V")], bullet=True, sz=1500),
            P([("m", "u_{dc}"), ("t", " bám dốc lên 400 V; PLL khóa 50 Hz trước 0,1 s")], bullet=True, sz=1500),
            P([("t", f"Sai lệch dòng khi cho phép: {f1(b[7])} A")], bullet=True, sz=1500, color=RED),
            head("Nhảy tải", sz=1800, before=8),
            T(f"50 → 100%: sụt {f1(b[5])} V, về ±1% sau {b[6]} ms", bullet=True, sz=1500),
            T(f"100 → 50%: vọt {f1(OVER['base'][0])} V, về ±1% sau {OVER['base'][1]} ms", bullet=True, sz=1500),
            head("Xác lập", sz=1800, before=8),
            P([("m", "u_{dc}"), ("t", " = 400 V, gợn 8,2 V pp (100% tải)")], bullet=True, sz=1500),
            P([("m", "I_m^*"), ("t", " dao động 100 Hz theo gợn "), ("m", "u_{dc}")], bullet=True, sz=1500),
        ])

    def s_co_so_xl(sb):
        subtitle(sb, "Cấu trúc cơ sở – xác lập 100% tải")
        w, h = pic_fit(sb, "sim4_base_ideal_steady.png", 0.35, 1.42, 6.2, 2.9)
        pic_fit(sb, "sim4_base_harm_steady.png", 6.75, 1.42, 6.2, 2.9)
        bi, bh = R["base_ideal"], R["base_harm"]
        rows = [
            [T("Lưới"), T("PF"), T("Lệch pha"), T("TDD"), T("H3 / H5 / H7 (%)"), T("IEEE 1547")],
            [T("Lý tưởng"), T(f"{bi[8]:.4f}".replace(".", ",")), T(f"{f2(bi[4])}°"), T(f"{f2(bi[0])}%"),
             T(f"{f2(bi[1])} / {f2(bi[2])} / {f2(bi[3])}"), T("Đạt")],
            [T("Có hài 3, 5, 7"), T(f"{bh[8]:.4f}".replace(".", ",")), T(f"{f2(bh[4])}°"), T(f"{f2(bh[0])}%"),
             T(f"{f2(bh[1])} / {f2(bh[2])} / {f2(bh[3])}"), T("Không đạt")],
        ]
        y = sb.table(0.9, 1.42 + h + 0.2, [2.4, 1.4, 1.6, 1.5, 3.0, 1.6], rows, sz=1400, row_h=0.36,
                     fills={(1, 5): "E2EFDA", (2, 3): "FADBD8", (2, 5): "FADBD8"}, name="Bang co so")
        sb.text(0.6, y + 0.12, 12.2, [
            P([("t", "Lưới lý tưởng: chỉ còn H3 = 3,36% do gợn 100 Hz qua PI áp ⇒ đạt nhưng sát giới hạn 4%; dòng lệch pha 1,8°")],
              bullet=True, sz=1400),
            P([("t", "Lưới có hài: hài áp truyền sang dòng (≈ 0,7% hài dòng / 1% hài áp) ⇒ H5, H7 = 2,87 / 2,26%, TDD 5,12% > 5%")],
              bullet=True, sz=1400),
        ])

    def s_danh_gia(sb):
        subtitle(sb, "Đánh giá cấu trúc cơ sở – động lực cải tiến")
        b, h, t = R["base_ideal"], R["base_harm"], R["base_Tov15"]

        def row(lab_tov, lab_grid, r):
            return [P([("t", "Cơ sở, "), ("m", lab_tov), ("t", ", " + lab_grid)]), T(f"{f2(r[0])}%"), T(f"{f2(r[1])}%"),
                    T(f"{f2(r[2])} / {f2(r[3])}%"), T(f"{f2(r[4])}°"), T(f"{f1(r[5])} V / {r[6]} ms"), T(f"{f1(r[7])} A")]
        rows = [
            [T("Trường hợp (100% tải)"), T("TDD"), T("H3"), T("H5 / H7"), T("Lệch pha"), T("Sụt áp / hồi phục"),
             T("Lỗi khởi động")],
            row(r"T_{ov}=25\ \mathrm{ms}", "lưới lý tưởng", b),
            row(r"T_{ov}=25\ \mathrm{ms}", "lưới có hài", h),
            row(r"T_{ov}=15\ \mathrm{ms}", "lưới lý tưởng", t),
        ]
        fills = {(2, 1): "FADBD8", (2, 3): "FADBD8", (3, 1): "FADBD8", (3, 2): "FADBD8", (1, 6): "FADBD8", (3, 6): "FADBD8"}
        y = sb.table(0.47, 1.5, [3.75, 1.2, 1.2, 1.75, 1.3, 2.0, 1.2], rows, sz=1400, row_h=0.45, fills=fills,
                     name="Bang danh gia")
        sb.text(0.47, y + 0.25, 12.4, [
            P([("t", "Gợn 100 Hz qua PI sinh H3 và lệch pha; muốn vòng áp nhanh hơn ("),
               ("m", r"T_{ov}=15\ \mathrm{ms}"), ("t", ") thì H3 tăng 3,36 → 5,70%, lệch pha 3° ⇒ cần lọc Notch 100 Hz")],
              bullet=True, sz=1600),
            P([("t", "Hài áp lưới truyền sang dòng: H5, H7 tăng từ ≈ 0 lên 2,87 / 2,26%, TDD 5,12% ⇒ cần feedforward "),
               ("m", "e_n")], bullet=True, sz=1600),
            P([("t", "Sai lệch dòng 8–10 A ngay khi cho phép điều khiển ("), ("m", r"\approx e_n/K_p"),
               ("t", ") ⇒ feedforward "), ("m", "e_n"), ("t", " giúp khởi động mềm")], bullet=True, sz=1600),
        ])

    def s_de_xuat(sb):
        subtitle(sb, "Mở rộng – đề xuất cải tiến: lọc Notch 100 Hz và feedforward điện áp lưới")
        w, h = pic_fit(sb, "fig_control_structure_imp.png", 0.4, 1.38, 12.5, 3.05, d=ctx["FIG"], center=True)
        y = 1.4 + h + 0.1
        sb.vline(6.67, y, 7.15 - y)
        sb.text(0.45, y, 6.05, [
            head("Lọc Notch 100 Hz", sz=1800, color=GRN),
            M(r"G_N(s)=\frac{s^2+\omega_N^2}{s^2+\frac{\omega_N}{Q}s+\omega_N^2},\ \omega_N=2\omega_1,\ Q=1", sz=1500),
            P([("t", "Chặn gợn "), ("m", r"2\omega_1"), ("t", " trên "), ("m", "u_{dc}"), ("t", " ⇒ "), ("m", "I_m^*"),
               ("t", " phẳng, không sinh H3")], bullet=True, sz=1400),
            P([("t", "Cho phép "), ("m", r"T_{ov}=15\ \mathrm{ms}"), ("t", " ("), ("m", r"K_{pv}=0{,}377"),
               ("t", ", "), ("m", r"f_c\approx10{,}5\ \mathrm{Hz}"), ("t", ")")], bullet=True, sz=1400),
        ])
        sb.text(6.85, y, 6.1, [
            P([("t", "Feedforward "), ("m", "e_n"), ("t", " trước khối chia")], sz=1800, b=True, color=GRN, after=2),
            M(r"u_s^*=e_n-u_L^*,\quad m=\frac{u_s^*}{u_{dc}}", sz=1600),
            P([("t", "Bù trực tiếp điện áp lưới ⇒ PR chỉ cần tạo "), ("m", r"L\,di_s/dt")], bullet=True, sz=1400),
            T("Dòng không còn phụ thuộc hài áp lưới; khởi động không giật", bullet=True, sz=1400),
        ])

    def s_ss(sb):
        subtitle(sb, "Mở rộng – so sánh cấu trúc cơ sở và cải tiến (100% tải)")
        w, h = pic_fit(sb, "sim4_cmp_spectrum.png", 0.4, 1.38, 12.5, 2.15, center=True)
        cs = [R["base_ideal"], R["imp_ideal"], R["base_harm"], R["imp_harm"]]
        rows = [
            [T("Chỉ tiêu"), T("Cơ sở – lý tưởng"), T("Cải tiến – lý tưởng"), T("Cơ sở – có hài"), T("Cải tiến – có hài")],
            [T("TDD (%)")] + [T(f2(r[0])) for r in cs],
            [T("H3 / H5 / H7 (%)")] + [T(f"{f2(r[1])} / {f2(r[2])} / {f2(r[3])}") for r in cs],
            [T("Lệch pha (°) / PF")] + [T(f"{f2(r[4])} / " + f"{r[8]:.4f}".replace(".", ",")) for r in cs],
            [T("Sụt áp / hồi phục")] + [T(f"{f1(r[5])} V / {r[6]} ms") for r in cs],
            [T("Lỗi dòng khởi động")] + [T(f"{f1(r[7])} A") for r in cs],
        ]
        fills = {(1, 3): "FADBD8", (1, 2): "E2EFDA", (1, 4): "E2EFDA", (4, 2): "E2EFDA", (4, 4): "E2EFDA",
                 (5, 2): "E2EFDA", (5, 4): "E2EFDA"}
        y = sb.table(0.9, 1.38 + h + 0.12, [2.6, 2.4, 2.4, 2.4, 2.4], rows, sz=1300, row_h=0.31, fills=fills,
                     name="Bang so sanh co so cai tien")
        sb.text(0.9, y + 0.06, 12.0, [
            T("Notch: bỏ H3 do gợn, lệch pha ≈ 0, cho phép T_ov = 15 ms (sụt áp −30%). Feedforward: tách dòng khỏi hài áp "
              "lưới, khởi động mềm. Hai khối bổ sung cho nhau (chi tiết: Phụ lục F, G)", sz=1300, i=True),
        ])

    def s_ss_dong(sb):
        subtitle(sb, "G. So sánh cơ sở – cải tiến: đáp ứng động (lưới lý tưởng)")
        w1, h1 = pic_fit(sb, "sim4_cmp_loadstep.png", 0.35, 1.4, 7.4, 2.7)
        w2, h2 = pic_fit(sb, "sim4_cmp_startup.png", 0.35, 1.4 + h1 + 0.1, 7.4, 2.7)
        x0 = 0.35 + max(w1, w2) + 0.3
        b, i = R["base_ideal"], R["imp_ideal"]
        rows = [
            [T("Chỉ tiêu"), T("Cơ sở"), T("Cải tiến")],
            [T("Sụt áp 50→100%"), T(f"{f1(b[5])} V"), T(f"{f1(i[5])} V")],
            [T("Về ±1%"), T(f"{b[6]} ms"), T(f"{i[6]} ms")],
            [T("Vọt áp 100→50%"), T(f"{f1(OVER['base'][0])} V"), T(f"{f1(OVER['imp'][0])} V")],
            [T("Về ±1%"), T(f"{OVER['base'][1]} ms"), T(f"{OVER['imp'][1]} ms")],
            [T("Lỗi dòng khởi động"), T(f"{f1(b[7])} A"), T(f"{f1(i[7])} A")],
        ]
        W = 13.05 - x0
        y = sb.table(x0, 1.5, [W - 2.4, 1.2, 1.2], rows, sz=1400, row_h=0.4,
                     fills={(r, 2): "E2EFDA" for r in range(1, 6)}, name="Bang dong")
        sb.text(x0, y + 0.25, W, [
            P([("t", "Notch cho phép "), ("m", r"T_{ov}"), ("t", " 25 → 15 ms: sụt / vọt áp giảm ≈ 30%, hồi phục nhanh hơn ≈ 60 ms")],
              bullet=True, sz=1500),
            P([("t", "Feedforward "), ("m", "e_n"), ("t", ": sai lệch dòng khi khởi động giảm từ 9,8 A xuống 4,8 A (lưới có hài: 8,2 → 3,0 A)")],
              bullet=True, sz=1500),
        ])

    def s_tong_hop(sb):
        subtitle(sb, "F. Đóng góp của từng khối cải tiến (lưới có hài, 100% tải)")
        rows = [[T("Cấu trúc"), T("TDD"), T("H3"), T("H5 / H7"), T("Lệch pha"), T("Sụt áp / hồi phục"),
                 T("Lỗi khởi động")]]
        t25, t15 = ("m", r"T_{ov}=25\ \mathrm{ms}"), ("m", r"T_{ov}=15\ \mathrm{ms}")
        names = [("base_harm", P([("t", "Cơ sở ("), t25, ("t", ")")])),
                 ("notch_harm", P([("t", "+ Notch ("), t15, ("t", ")")])),
                 ("ff_harm", P([("t", "+ Feedforward "), ("m", "e_n"), ("t", " ("), t25, ("t", ")")])),
                 ("imp_harm", P([("t", "+ Notch + feedforward ("), t15, ("t", ")")]))]
        for k, lab in names:
            r = R[k]
            rows.append([lab, T(f"{f2(r[0])}%"), T(f"{f2(r[1])}%"), T(f"{f2(r[2])} / {f2(r[3])}%"), T(f"{f2(r[4])}°"),
                         T(f"{f1(r[5])} V / {r[6]} ms"), T(f"{f1(r[7])} A")])
        y = sb.table(0.47, 1.5, [4.15, 1.1, 1.1, 1.75, 1.25, 1.95, 1.3], rows, sz=1400, row_h=0.45,
                     fills={(4, c): "E2EFDA" for c in range(7)}, name="Bang tong hop")
        sb.text(0.47, y + 0.25, 12.4, [
            head("Nhận xét", sz=1800),
            P([("t", "Notch: loại H3 do gợn (lưới lý tưởng: 3,36 → 0,05%), triệt lệch pha, cho phép "), ("m", r"T_{ov}=15\ \mathrm{ms}"),
               ("t", " ⇒ sụt áp −30%, hồi phục nhanh hơn 60 ms; không giảm được hài do lưới")], bullet=True, sz=1500),
            P([("t", "Feedforward: tách dòng khỏi hài áp lưới (H5 / H7: 2,87 / 2,26 → 0,24 / 0,05%), khởi động mềm; "
                     "không giảm được H3 do gợn")], bullet=True, sz=1500),
            P([("t", "Hai khối bổ sung cho nhau: TDD 5,12 → 0,38% (lưới lý tưởng: 3,36 → 0,14%), PF ≈ 1")],
              bullet=True, sz=1500),
        ])

    return {
        "p3": [s_han_che],
        "p4": [s_mo_hinh_luc, s_mo_hinh_dk, s_kich_ban, s_co_so_tong, s_co_so_xl, s_danh_gia, s_de_xuat, s_ss],
        "appendix": [s_tong_hop, s_ss_dong],
    }
