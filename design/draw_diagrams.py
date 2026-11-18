# -*- coding: utf-8 -*-
"""Ve so do mach luc va so do cau truc dieu khien (luu vao figures/)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
import schemdraw
import schemdraw.elements as elm

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)

# =====================================================================
# 1) SO DO MACH LUC
# =====================================================================
schemdraw.config(fontsize=13)


def switch(d, name, at):
    """IGBT + diode nguoc, dat thang dung, collector o tren. Tra ve (top, bottom)."""
    q = d.add(elm.IgbtN(anchor="collector").at(at).theta(0).label(name, loc="left", ofst=0.1))
    top, bot = q.collector, q.emitter
    # diode nguoc song song (catot o collector)
    d.add(elm.Line().at(top).right(0.9))
    dd = d.add(elm.Diode().down().toy(bot).reverse())
    d.add(elm.Line().left(0.9).to(bot))
    return top, bot


with schemdraw.Drawing(show=False) as d:
    d.config(unit=2.2)
    H = 6.0
    xa, xb = 3.0, 17.0
    # leg A
    a1t, a1b = switch(d, "$S_1$", (xa, H))
    a4t, a4b = switch(d, "$S_4$", (xa, a1b[1] - 1.6))
    d.add(elm.Line().at(a1b).to(a4t))
    mid_a = (xa, (a1b[1] + a4t[1]) / 2)
    # leg B
    b3t, b3b = switch(d, "$S_3$", (xb, H))
    b2t, b2b = switch(d, "$S_2$", (xb, b3b[1] - 1.6))
    d.add(elm.Line().at(b3b).to(b2t))
    mid_b = (xb, (b3b[1] + b2t[1]) / 2)
    ybot = a4b[1]
    # thanh cai DC
    xc, xr = 21.0, 24.5
    d.add(elm.Line().at((xa, H)).to((xr, H)))
    d.add(elm.Line().at((xa, ybot)).to((xr, ybot)))
    for x_ in (xb, xc):
        d.add(elm.Dot().at((x_, H))); d.add(elm.Dot().at((x_, ybot)))
    d.add(elm.Capacitor(polar=True).at((xc, H)).toy(ybot).down()
          .label("$C_{dc}$\n2200 µF", loc="bottom", ofst=0.25))
    d.add(elm.Resistor().at((xr, H)).toy(ybot).down().label("Tải", loc="bottom", ofst=0.25))
    d.add(elm.Gap().at((xr + 3.6, H)).toy(ybot).down().label(["+", "$v_{dc}$ = 400 V", "−"]))
    # nhanh AC giua 2 diem giua cau (a, b)
    d.add(elm.Dot().at(mid_a)); d.add(elm.Dot().at(mid_b))
    d.add(elm.Line().at(mid_a).right(0.6))
    d.add(elm.Inductor2(loops=3).right(2.4).label("$L$ = 5 mH", loc="top"))
    d.add(elm.Resistor().right(2.4).label("$r_L$ = 0.1 Ω", loc="top"))
    d.add(elm.Line().right(1.2).label("← $i_s$", loc="top"))
    src_start = d.here
    d.add(elm.SourceSin().right(2.4).label("$e_n$ = 220 V, 50 Hz", loc="top", ofst=0.35)
          .label(["+", "−"], loc="bottom", ofst=0.1))
    d.add(elm.Line().to(mid_b))
    d.add(elm.Label().at((xa - 0.4, mid_a[1] + 0.4)).label("a"))
    d.add(elm.Label().at((xb + 0.4, mid_b[1] + 0.4)).label("b"))
    d.add(elm.Label().at(((xa + xb) / 2, mid_a[1] - 1.7))
          .label("$u_s = v_a - v_b = m\,v_{dc}$   (điện áp xoay chiều phía bộ biến đổi)", fontsize=12))
    d.save(os.path.join(FIG, "fig_power_circuit.png"), dpi=170)
    d.save(os.path.join(FIG, "fig_power_circuit.svg"))

# =====================================================================
# 2) SO DO CAU TRUC DIEU KHIEN (matplotlib)
# =====================================================================
import fig_style as fs_
import draw_power_circuit_v2 as pc2
C_BOX = "white"; C_EDGE = fs_.K; C_SIG = fs_.K; C_PLL = "white"; C_PLLE = fs_.K
C_NEW = fs_.GRAY; C_NEWE = fs_.K      # khoi bo sung (cau truc cai tien): nen xam
ax = None


def box(x, y, w, h, text, fc=C_BOX, ec=C_EDGE, fs=11):
    return fs_.box(ax, x, y, w, h, text, fc=fc, fs=fs)


def summ(x, y, signs="+-", r=1.6):
    return fs_.summ(ax, x, y, r)


def mult(x, y, r=1.6):
    fs_.mult(ax, x, y, r, fs=13)


def arrow(p, q, text=None, tpos=0.5, dy=1.4, dx=0, fs=12, color=C_SIG):
    fs_.arrow(ax, p, q, text, tpos=tpos, dy=dy, dx=dx, fs=fs)


def line(pts, color=C_SIG):
    fs_.line(ax, pts)


def draw_structure(imp, fname):
    """imp = False: cau truc bai giang; True: them Notch 100 Hz + feedforward e_n."""
    global ax
    plt.rcParams.update(fs_.RC)
    fig, ax = plt.subplots(figsize=(15, 6.6))
    ax.set_xlim(0, 150); ax.set_ylim(0, 66); ax.axis("off")
    Y = 44          # truc tin hieu chinh
    r = 1.6
    # vong ap
    ax.text(1.5, Y + 1.2, "$v_{dc}^*$", fontsize=14, ha="left", va="bottom")
    summ(10, Y); ax.text(10 - 3.2, Y + 1.2, "+", fontsize=11); ax.text(10 + 0.4, Y - 4.0, "−", fontsize=12)
    arrow((3, Y), (10 - r, Y))
    b_pi = box(21.5, Y, 12, 7.5, "ĐC điện áp PI\n(anti-windup)\n$K_p+K_i/s$", fs=10)
    arrow((10 + r, Y), (b_pi[0], Y), "$e_v$", dy=0.6)
    b_lim = box(33.5, Y, 6, 5.5, "", fs=9)
    line([(31.3, Y - 1.8), (32.5, Y - 1.8), (34.5, Y + 1.8), (35.7, Y + 1.8)])
    ax.text(33.5, Y + 3.5, "giới hạn", fontsize=8.5, ha="center")
    arrow((b_pi[1], Y), (b_lim[0], Y))
    mult(44, Y)
    arrow((b_lim[1], Y), (44 - r, Y), "$I_m^*$", dy=0.6)
    # vong dong
    summ(54, Y)
    if imp:
        ax.text(54 - 3.2, Y + 1.2, "+", fontsize=11); ax.text(54 + 0.4, Y - 4.0, "−", fontsize=12)
    else:
        # bai giang (Hinh 5.15): PR -> u_s*. Voi quy uoc i_s tu luoi vao cau (9.82): e_i = i_s - i_s*
        ax.text(54 - 3.2, Y + 1.2, "−", fontsize=12); ax.text(54 + 0.4, Y - 4.0, "+", fontsize=11)
    arrow((44 + r, Y), (54 - r, Y), "$i_s^*$", dy=0.6)
    b_pr = box(66, Y, 13, 10, "ĐC dòng điện PR\n$K_p+\\dfrac{K_r s}{s^2+\\omega_0^2}$", fs=10)
    arrow((54 + r, Y), (b_pr[0], Y), "$e_i$", dy=0.6)
    if imp:
        # u_s* = e_n - u_L* (feedforward dien ap luoi)
        summ(79, Y); ax.text(79 - 3.4, Y - 3.6, "−", fontsize=12); ax.text(79 + 0.5, Y + 1.8, "+", fontsize=11)
        b_neg = (79 - r, 79 + r, Y - r, Y + r)
        line([(131, 54), (131, 60), (79, 60)], color=C_NEWE); arrow((79, 60), (79, Y + r), color=C_NEWE)
        ax.text(105, 60.6, "feedforward $e_n$", fontsize=11, ha="center", color=C_NEWE)
        arrow((b_pr[1], Y), (b_neg[0], Y), "$u_L^*$", dy=0.6)
    b_div = box(90, Y, 5, 5, "÷", fs=16)
    if imp:
        arrow((b_neg[1], Y), (b_div[0], Y), "$u_s^*$", dy=0.6)
    else:
        arrow((b_pr[1], Y), (b_div[0], Y), "$u_s^*$", dy=0.6)
        ax.text(54, 28.6, "$e_i=i_s-i_s^*$: chiều dương của $i_s$ từ lưới vào bộ biến đổi (9.82)", fontsize=9,
                ha="left", va="top", style="italic")
    b_pwm = box(101, Y, 10, 6, "PWM\nđơn cực\n$f_s$ = 20 kHz", fs=10)
    arrow((b_div[1], Y), (b_pwm[0], Y), "$m$", dy=0.6)
    # khoi mach luc: ve so do mach (draw_power_circuit_v2) ngay trong khoi xam
    b_pc = box(130.5, 44.5, 37, 19, "", fc=fs_.GRAY)
    ax.text(130.5, 53.6, "MẠCH LỰC", fontsize=10, fontweight="bold", ha="center", va="top", zorder=3)
    iax = ax.inset_axes([112.6, 35.4, 35.8, 15.8], transform=ax.transData, zorder=3)
    with schemdraw.Drawing(show=False) as dpc:
        dpc.config(fontsize=10, lw=1.0)
        pc2.build(dpc, show_vdc=False)
        dpc.draw(canvas=iax, show=False)
    iax.axis("off")
    arrow((b_pwm[1], Y), (b_pc[0], Y), "$S_1..S_4$", dy=0.6)
    # v_dc do ve -> chia
    line([(90, 26), (90, Y - 2.5)]); arrow((90, 26), (90, Y - 2.5))
    ax.text(90.8, 30, "$v_{dc}$", fontsize=12)
    # phan hoi dong i_s
    yi = 33
    line([(116, b_pc[2]), (116, yi), (54, yi)]); arrow((54, yi), (54, Y - r))
    ax.text(100, yi + 0.6, "$i_s$ (đo dòng lưới)", fontsize=11, ha="center")
    # phan hoi v_dc (cau truc bai giang: chua co notch)
    yv = 22
    line([(128, b_pc[2]), (128, yv), (10, yv)])
    line([(90, yv), (90, 26)])
    fs_.dot(ax, 90, yv)
    if imp:
        b_n = box(10, 30, 10, 5, "Notch 100 Hz", fc=C_NEW, ec=C_NEWE, fs=9.5)
        arrow((10, yv), (10, b_n[2])); arrow((10, b_n[3]), (10, Y - r))
        ax.text(11, 34.2, "$v_{dc,f}$", fontsize=11)
    else:
        arrow((10, yv), (10, Y - r))
    ax.text(108, yv + 0.6, "$v_{dc}$ (đo điện áp bus DC)", fontsize=11, ha="center")
    # SOGI-PLL
    yp = 8
    b_pll = box(87, yp, 50, 9, "SOGI-PLL\n$e_n\\ \\rightarrow$ SOGI $(v', qv')$ → Park → $e_q$ → PI → $\\omega$ → $\\int$ → $\\hat\\theta$",
                fc=C_PLL, ec=C_PLLE, fs=10)
    line([(142, b_pc[2]), (142, yp), (b_pll[1], yp)]); arrow((142, yp), (b_pll[1], yp))
    ax.text(143, yp + 1, "$e_n$", fontsize=12)
    b_sin = box(50, yp, 7, 5, "sin(·)", fc=C_PLL, ec=C_PLLE, fs=11)
    arrow((b_pll[0], yp), (b_sin[1], yp), "$\\hat\\theta$", dy=0.6)
    line([(b_sin[0], yp), (44, yp)]); arrow((44, yp), (44, Y - r))
    ax.text(44.8, 14, "$\\sin\\hat\\theta$", fontsize=12)
    # chu thich vong
    fs_.group(ax, 6.8, 36.2, 31.0, 15.1)
    ax.text(7.0, 52.0, "Mạch vòng điện áp (ngoài) ~ " + ("10,5 Hz" if imp else "6,4 Hz"), fontsize=10, fontweight="bold")
    fs_.group(ax, 51.2, 36.2, 44.1, 15.1)
    ax.text(51.4, 52.0, "Mạch vòng dòng điện (trong) ~ 1 kHz", fontsize=10, fontweight="bold")
    ax.set_ylim(0, 63 if imp else 56)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, fname + ".png"), dpi=170)
    fig.savefig(os.path.join(FIG, fname + ".svg"))
    plt.close(fig)


draw_structure(False, "fig_control_structure")
draw_structure(True, "fig_control_structure_imp")
print("OK")
