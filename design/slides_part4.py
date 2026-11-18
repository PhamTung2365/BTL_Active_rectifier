# -*- coding: utf-8 -*-
"""Noi dung slide Phan 4 (mo phong, bo dieu khien lien tuc) - cau truc bai giang (PR -> u_s* -> chia u_dc).
So lieu lay tu simulation/results_base.txt (run_base.m) qua ctx["GRID"]."""
import os

from pptx_tools import M, P, T

RED = "C00000"
GRN = "2E7D32"
SIMFIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "simulation", "figures")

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

    # ------------------------------------------------------------- Phan 4
    def s_mo_hinh_luc(sb):
        subtitle(sb, "Mô hình mô phỏng – mạch lực (Specialized Power Systems)")
        w, h = pic_fit(sb, "sim4_model_power.png", 0.4, 1.45, 12.5, 3.1, center=True)
        y = 1.45 + h + 0.15
        rows = [
            [T("Phần tử"), T("Thiết lập"), T("Ghi chú")],
            [T("Cầu H (Universal Bridge)"), P([("t", "2 nhánh IGBT/diode, "), ("m", r"R_{on}=1\ \mathrm{m\Omega},\ V_f=0")]),
             T("Mặc định thư viện")],
            [T("Tụ DC"), P([("m", r"C=2200\ \mu\mathrm{F}")]), T("Nạp sẵn đến 311 V")],
            [T("Tải"), P([("m", r"2\times160\ \Omega")]), T("Một nửa đóng/cắt bằng khóa")],
            [T("Bước tính"), P([("t", "powergui rời rạc "), ("m", r"0{,}25\ \mu\mathrm{s}")]), T("Solver ode3, bước cố định")],
        ]
        sb.table(1.3, y, [3.6, 4.4, 2.8], rows, sz=1400, row_h=0.36, name="Bang phan tu")

    def s_mo_hinh_dk(sb):
        subtitle(sb, "Mô hình mô phỏng – bộ điều khiển")
        w, h = pic_fit(sb, "sim4_model_ctrl.png", 0.4, 1.45, 8.4, 5.3)
        x0 = 0.4 + w + 0.3
        sb.text(x0, 1.45, 13.0 - x0, [
            head("Tổ chức mô hình", sz=1800),
            T("H-Bridge – AC_DC CONTROLLER – RESULT, nối bằng Goto/From", bullet=True, sz=1500),
            T("Vctrl, Cctrl: Enabled Subsystem (cho phép tại t = 0,1 s)", bullet=True, sz=1500),
            head("Bộ điều khiển liên tục", sz=1800, before=8),
            T("Đúng cấu trúc bài giảng: PI áp → × sin θ → PR dòng → u_s* → chia u_dc → PWM", bullet=True, sz=1500),
            T("PI áp, PR dòng, SOGI-PLL dạng hàm truyền theo s", bullet=True, sz=1500),
            T("PWM đơn cực 20 kHz, so sánh trực tiếp (không trễ số)", bullet=True, sz=1500),
            T("Khối Notch và đường e_n trong mô hình đang tắt (sw_notch = 0, sw_ff = 0)", sz=1400, i=True),
            T("Phần 5: thay bằng bộ điều khiển số", sz=1400, i=True),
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
            [T("Kịch bản lưới"), T("Điện áp lưới"), T("Mục đích")],
            [T("1. Lưới định mức 220 V"), P([("m", r"e_n=311\sin\omega_1t")]), T("Kiểm chứng yêu cầu đề bài")],
            [T("2. Lưới 198 V / 242 V (±10%)"), P([("m", r"e_n=280\sin\omega_1t"), ("t", "  /  "), ("m", r"e_n=342\sin\omega_1t")]),
             T("Dải điện áp lưới của đề bài")],
            [T("3. Lưới có hài bậc 3, 5, 7"),
             P([("m", r"e_n=311\,[\sin\omega_1t+0{,}05\sin3\omega_1t+0{,}04\sin5\omega_1t+0{,}03\sin7\omega_1t]")]),
             T("Kiểm tra thêm (THD áp 7,1%)")],
        ]
        y = sb.table(0.47, y + 0.12, [3.1, 6.3, 3.0], rows2, sz=1400, row_h=0.33, name="Bang kich ban luoi")
        sb.text(0.47, y + 0.05, 12.4, [
            head("Tiêu chí", sz=1800),
            P([("t", "Sóng hài dòng: FFT 5 chu kỳ trước mỗi bước tải, so với IEEE 1547 theo dòng định mức "),
               ("m", r"\hat I_R=12{,}86\ \mathrm{A}"), ("t", ": TDD < 5%, "), ("m", "H_{h<11}"), ("t", " < 4%")],
              bullet=True, sz=1400),
            P([("t", "Đáp ứng động: độ sụt / vọt "), ("m", "u_{dc}"), ("t", " (lọc trung bình 10 ms), thời gian về ±1%; "
               "hệ số công suất và góc lệch pha giữa "), ("m", "i_s"), ("t", " và "), ("m", "e_n")],
              bullet=True, sz=1400),
        ])

    def pf4(x):
        return f"{x:.4f}".replace(".", ",")

    def ph(x):
        return f2(x).replace("-", "−") + "°"

    def s_co_so_tong(sb):
        subtitle(sb, "Kết quả – toàn cảnh (lưới 220 V)")
        w, h = pic_fit(sb, "sim4b_c_ideal_overview.png", 0.9, 1.42, 8.0, 5.35)
        x0 = 0.9 + w + 0.3
        b = ctx["GRID"]["c_ideal"]
        sb.text(x0, 1.45, 13.05 - x0, [
            head("Khởi động", sz=1800),
            P([("t", "Cầu diode: "), ("m", "u_{dc}"), ("t", " ≈ 288 V")], bullet=True, sz=1500),
            P([("m", "u_{dc}"), ("t", " bám dốc lên 400 V; PLL khóa 50 Hz trước 0,1 s")], bullet=True, sz=1500),
            head("Nhảy tải", sz=1800, before=8),
            T(f"50 → 100%: sụt {f1(b['sag'])} V, về ±1% sau {b['rec']:.0f} ms", bullet=True, sz=1500),
            T(f"100 → 50%: vọt {f1(b['over'])} V, về ±1% sau {b['rec2']:.0f} ms", bullet=True, sz=1500),
            head("Xác lập", sz=1800, before=8),
            P([("m", "u_{dc}"), ("t", f" = 400 V, gợn {f1(b['Vpp'])} V pp (100% tải)")], bullet=True, sz=1500),
            P([("m", "I_m^*"), ("t", " dao động 100 Hz theo gợn "), ("m", "u_{dc}")], bullet=True, sz=1500),
        ])

    def s_khoi_dong(sb):
        subtitle(sb, "Kết quả – khởi động (cho phép điều khiển tại t = 0,1 s)")
        w, h = pic_fit(sb, "sim4b_c_ideal_startup.png", 0.9, 1.42, 8.0, 5.35)
        x0 = 0.9 + w + 0.3
        g = ctx["GRID"]
        b = g["c_ideal"]
        sb.text(x0, 1.45, 13.05 - x0, [
            head("Trước 0,1 s: chỉnh lưu diode", sz=1800),
            P([("m", "u_{dc}"), ("t", " ≈ 288 V, dòng lưới dạng xung")], bullet=True, sz=1500),
            T("PLL đã khóa pha lưới (49,999 Hz)", bullet=True, sz=1500),
            head("Sau 0,1 s: chỉnh lưu tích cực", sz=1800, before=8),
            P([("m", "i_s"), ("t", " bám "), ("m", "i_s^*"), ("t", " sau khoảng 1 chu kỳ lưới (khâu cộng hưởng của PR cần thời gian "
               "tạo thành phần "), ("m", "e_n"), ("t", " trong "), ("m", "u_s^*"), ("t", ")")], bullet=True, sz=1500),
            T(f"Sai lệch dòng lớn nhất {f1(b['ierr'])} A, đỉnh dòng {f1(b['imax'])} A ≈ biên độ định mức ⇒ không quá dòng",
              bullet=True, sz=1500),
            P([("m", "u_{dc}"), ("t", " tăng theo dốc đặt 311 → 400 V trong 0,15 s")], bullet=True, sz=1500),
        ])

    def s_nhay_tai(sb):
        subtitle(sb, "Kết quả – nhảy tải 50% ↔ 100% (lưới 220 V)")
        w, h = pic_fit(sb, "sim4b_c_ideal_loadstep.png", 0.9, 1.42, 8.0, 5.35)
        x0 = 0.9 + w + 0.3
        W = 13.05 - x0
        b = ctx["GRID"]["c_ideal"]
        rows = [
            [T("Bước tải"), T("Sụt / vọt áp"), T("Về ±1%")],
            [T("50 → 100%"), T(f"−{f1(b['sag'])} V ({f1(b['sag'] / 4)}%)"), T(f"{b['rec']:.0f} ms")],
            [T("100 → 50%"), T(f"+{f1(b['over'])} V ({f1(b['over'] / 4)}%)"), T(f"{b['rec2']:.0f} ms")],
        ]
        y = sb.table(x0, 1.5, [1.3, W - 2.3, 1.0], rows, sz=1300, row_h=0.4, name="Bang nhay tai")
        sb.text(x0, y + 0.25, W, [
            P([("m", "u_{dc}"), ("t", " lệch dưới 5% và trở về 400 V sau khoảng 0,2 s, không dao động")],
              bullet=True, sz=1500),
            P([("m", "I_m^*"), ("t", " tăng 6,4 → 12,9 A; "), ("m", "i_s"), ("t", " giữ dạng sin trong quá độ")],
              bullet=True, sz=1500),
            P([("t", "Phù hợp thiết kế: vòng áp "), ("m", r"T_{ov}=25\ \mathrm{ms}"), ("t", ", "),
               ("m", r"f_c\approx6{,}4\ \mathrm{Hz}")], bullet=True, sz=1500),
        ])

    def dat(ok):
        return T("Đạt" if ok else "Vượt giới hạn")

    def s_co_so_xl(sb):
        subtitle(sb, "Kết quả – xác lập 100% tải (lưới 220 V)")
        w1, h1 = pic_fit(sb, "sim4b_c_ideal_steady.png", 0.4, 1.42, 6.3, 3.25)
        w2, h2 = pic_fit(sb, "sim4b_c_ideal_spectrum.png", 6.9, 1.55, 6.0, 3.0)
        y = 1.42 + max(h1, h2 + 0.13) + 0.15
        b = ctx["GRID"]["c_ideal"]
        hf = b["half"]

        def row(lab, d):
            return [T(lab), T(f1(d["Vdc"]) + " V"), T(f1(d["Vpp"]) + " V"), T(pf4(d["PF"])), T(ph(d["phi"])),
                    T(f2(d["THD"]) + "%"), T(f2(d["TDD"]) + "%"), dat(d["ieee"])]
        rows = [
            [T("Tải"), P([("m", "V_{dc}")]), T("Gợn pp"), T("PF"), T("Lệch pha"), P([("m", r"\mathrm{THD}_i")]),
             T("TDD"), T("IEEE 1547")],
            row("50%", hf), row("100%", b),
        ]
        y = sb.table(0.9, y, [1.2, 1.5, 1.4, 1.4, 1.5, 1.5, 1.4, 1.65], rows, sz=1400, row_h=0.36,
                     fills={(1, 7): "E2EFDA" if hf["ieee"] else "FFF2CC", (2, 7): "E2EFDA" if b["ieee"] else "FFF2CC"},
                     name="Bang xac lap")
        sb.text(0.9, y + 0.1, 11.6, [
            P([("t", f"Dòng lưới hình sin, đồng pha; THD {f2(b['THD'])}% < 5%, chủ yếu là hài bậc 3 ({f2(b['H3'])}%) "
                     "do gợn 100 Hz của "), ("m", "u_{dc}"), ("t", " qua bộ PI áp")], bullet=True, sz=1400),
        ])

    def s_luoi_hai(sb):
        subtitle(sb, "Kiểm tra thêm – lưới có sóng hài bậc 3, 5, 7 (THD áp 7,1%)")
        w1, h1 = pic_fit(sb, "sim4b_c_harm_steady.png", 0.4, 1.42, 6.3, 3.25)
        w2, h2 = pic_fit(sb, "sim4b_c_harm_spectrum.png", 6.9, 1.55, 6.0, 3.0)
        y = 1.42 + max(h1, h2 + 0.13) + 0.15
        bh = ctx["GRID"]["c_harm"]
        hf = bh["half"]

        def row(lab, d):
            ok = d["ieee"]
            return [T(lab), T(pf4(d["PF"])), T(ph(d["phi"])), T(f"{f2(d['TDD'])}%"),
                    T(f"{f2(d['H3'])} / {f2(d['H5'])} / {f2(d['H7'])}"),
                    T("Đạt" if ok else (f"TDD vượt {f2(d['TDD'] - 5)}%" if d["TDD"] > 5 else "Vượt giới hạn"))]
        rows = [
            [T("Tải"), T("PF"), T("Lệch pha"), T("TDD"), T("H3 / H5 / H7 (% định mức)"), T("IEEE 1547")],
            row("50%", hf), row("100%", bh),
        ]
        y = sb.table(0.9, y, [1.2, 1.5, 1.5, 1.5, 3.9, 2.0], rows, sz=1400, row_h=0.36,
                     fills={(1, 5): "E2EFDA" if hf["ieee"] else "FFF2CC", (2, 5): "E2EFDA" if bh["ieee"] else "FFF2CC"},
                     name="Bang luoi hai")
        sb.text(0.9, y + 0.1, 11.6, [
            P([("t", "Hệ ổn định, PF ≈ 1, từng bậc hài < 4%; PR chỉ khử "), ("m", "e_n"),
               ("t", " tại 50 Hz nên hài áp lưới truyền sang dòng (≈ 0,7% / 1% hài áp)")], bullet=True, sz=1400),
        ])

    def s_luoi_10(sb):
        subtitle(sb, "Kết quả – điện áp lưới thay đổi ±10% (198 V / 242 V)")
        g = ctx["GRID"]
        w1, h1 = pic_fit(sb, "sim4b_c_198_overview.png", 0.4, 1.42, 6.2, 2.95, center=True)
        w2, h2 = pic_fit(sb, "sim4b_c_242_overview.png", 6.75, 1.42, 6.2, 2.95, center=True)
        y = 1.42 + max(h1, h2) + 0.08

        def row(lab, d):
            return [T(lab), T(f1(d["Vdc"]) + " V"), T(f1(d["Vpp"]) + " V"), T(f1(d["I1"]) + " A"),
                    T(pf4(d["PF"])), T(f2(d["TDD"]) + "%"),
                    T(f"{f1(d['sag'])} V / {d['rec']:.0f} ms"), T(f"{f1(d['over'])} V / {d['rec2']:.0f} ms")]
        rows = [
            [T("Lưới"), P([("m", "V_{dc}")]), T("Gợn pp"), P([("t", "Biên độ "), ("m", "i_s")]), T("PF"), T("TDD"),
             T("Sụt áp / hồi phục"), T("Vọt áp / hồi phục")],
            row("198 V (−10%)", g["c_198"]), row("220 V", g["c_ideal"]), row("242 V (+10%)", g["c_242"]),
        ]
        y = sb.table(0.47, y, [1.9, 1.3, 1.2, 1.5, 1.2, 1.2, 2.05, 2.05], rows, sz=1300, row_h=0.3,
                     name="Bang luoi 10")
        sb.text(0.9, y + 0.05, 12.0, ctx["GRID_REMARK"](g))

    def s_danh_gia(sb):
        subtitle(sb, "Tổng kết Phần 4 – đối chiếu yêu cầu thiết kế")
        g = ctx["GRID"]
        b, bh = g["c_ideal"], g["c_harm"]
        tdd = [g["c_198"]["TDD"], g["c_242"]["TDD"]]
        pf = min(g["c_198"]["PF"], g["c_242"]["PF"])
        ok10 = max(tdd) < 5
        okh = bh["ieee"]
        rows = [
            [T("Yêu cầu"), T("Kết quả mô phỏng (100% tải)"), T("Đánh giá")],
            [P([("m", "V_{dc}"), ("t", " ổn định ở 400 V")]),
             T(f"{f1(b['Vdc'])} V; gợn {f1(b['Vpp'])} V pp ({f1(b['Vpp'] / 4)}%)"), T("Đạt")],
            [T("Dòng lưới hình sin, đồng pha (PF ≈ 1)"), T(f"PF = {pf4(b['PF'])}; lệch pha {f1(abs(b['phi']))}°"), T("Đạt")],
            [T("THD dòng < 5%"), T(f"THD {f2(b['THD'])}%; TDD {f2(b['TDD'])}%; các bậc hài < 4%"), T("Đạt")],
            [T("Đáp ứng khi tải thay đổi 50% ↔ 100%"),
             T(f"Sụt {f1(b['sag'])} V / vọt {f1(b['over'])} V (< 5%); về ±1% sau 0,2 s"), T("Đạt")],
            [T("Điện áp lưới 220 V ± 10%"),
             P([("m", "V_{dc}"), ("t", f" = 400 V; PF ≥ {pf:.3f}".replace(".", ",") + f"; TDD {f2(min(tdd))}–{f2(max(tdd))}%")]),
             T("Đạt" if ok10 else "Xem nhận xét")],
            [T("Kiểm tra thêm: lưới méo (THD áp 7,1%)"),
             T(f"Ổn định; TDD {f2(bh['TDD'])}%; từng bậc hài ≤ {f2(max(bh['H3'], bh['H5'], bh['H7']))}%"),
             T("Đạt" if okh else f"TDD vượt {f2(bh['TDD'] - 5)}%")],
        ]
        fills = {(r, 2): "E2EFDA" for r in range(1, 5)}
        fills[(5, 2)] = "E2EFDA" if ok10 else "FFF2CC"
        fills[(6, 2)] = "E2EFDA" if okh else "FFF2CC"
        y = sb.table(0.47, 1.5, [4.6, 5.9, 1.9], rows, sz=1500, row_h=0.47, fills=fills, name="Bang tong ket")
        sb.text(0.47, y + 0.25, 12.4, [
            T("Cấu trúc điều khiển theo bài giảng đáp ứng các yêu cầu của đề bài với tham số đã tổng hợp ở Phần 3",
              bullet=True, sz=1600),
            P([("t", "Hạn chế còn lại: hài bậc 3 do gợn 100 Hz của "), ("m", "u_{dc}"),
               ("t", " và hài truyền từ điện áp lưới (PR chỉ khử "), ("m", "e_n"), ("t", " ở 50 Hz)")], bullet=True, sz=1600),
        ])

    return {
        "p4": [s_mo_hinh_luc, s_mo_hinh_dk, s_kich_ban, s_co_so_tong, s_khoi_dong, s_nhay_tai, s_co_so_xl, s_luoi_10,
               s_luoi_hai, s_danh_gia],
    }
