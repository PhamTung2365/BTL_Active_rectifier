# -*- coding: utf-8 -*-
"""Hinh ve Phan 5 (dieu khien so): cau truc DSP, chuoi do - ADC, gian do thoi gian, cau truc PR so.
Kieu ve theo fig_style.py. Luu vao figures/fig5_*.png"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from fig_style import K, GRAY, PANEL, BLUE, RED, RC, box, arrow, line, dot, summ, group

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
plt.rcParams.update(RC)
DPI = 200

# ---------------------------------------------------------------- (1) cau truc dieu khien so
fig, ax = plt.subplots(figsize=(13, 5.0))
ax.set_xlim(24, 164); ax.set_ylim(2, 56); ax.axis("off")
Yt, Yb = 34, 14
group(ax, 30, 5, 82, 44, fc=PANEL)
ax.text(31.5, 6.5, "DSP TMS320F28379D – một ngắt ADC mỗi $T_s$ = 50 µs, số thực float32", fontsize=9.5,
        fontweight="bold", va="bottom")
b_n = box(ax, 44, Yt, 19, 11, "Chuẩn hóa (pu)\n$(in-2048)/2048$\n$in/4096$", fs=9.5)
b_a = box(ax, 73, Yt, 25, 14, "Thuật toán điều khiển\nSOGI-PLL, PI điện áp\nPR dòng điện, chia $u_{dc}$", fs=9.5)
b_p = box(ax, 100, Yt, 17, 11, "ePWM1, ePWM2\nđếm lên–xuống\nTBPRD = 2500", fs=9.5)
b_d = box(ax, 128, Yt, 12, 9, "Driver", fc=GRAY, fs=9.5)
b_c = box(ax, 151, Yt, 19, 14, "Mạch lực\ncầu H, $L$, $C_{dc}$\nlưới, tải", fc=GRAY, fs=9.5)
b_m = box(ax, 134, Yb, 19, 10, "Mạch đo\n$i_s$, $e_n$, $u_{dc}$", fc=GRAY, fs=9.5)
b_adc = box(ax, 100, Yb, 17, 10, "ADC 12 bit\n3 kênh", fs=9.5)
arrow(ax, (b_n[1], Yt), (b_a[0], Yt), "(−1; 1)", fs=9)
arrow(ax, (b_a[1], Yt), (b_p[0], Yt), "$m$", fs=10)
arrow(ax, (b_p[1], Yt), (b_d[0], Yt), "$S_1..S_4$", fs=9.5, dx=2.0)
arrow(ax, (b_d[1], Yt), (b_c[0], Yt))
line(ax, [(151, b_c[2]), (151, Yb)]); arrow(ax, (151, Yb), (b_m[1], Yb))
arrow(ax, (b_m[0], Yb), (b_adc[1], Yb), "0–3 V", fs=9, dx=2.0)
line(ax, [(b_adc[0], Yb), (44, Yb)]); arrow(ax, (44, Yb), (44, b_n[2]))
ax.text(68, Yb + 0.8, "0–4095", fontsize=9, ha="center", va="bottom")
arrow(ax, (100, b_p[2]), (100, b_adc[3]), ls="--")
ax.text(98.5, 23.5, "SOC tại CTR = 0\n(đáy sóng mang)", fontsize=8.5, ha="right", va="center")
arrow(ax, (73, 53.5), (73, b_a[3])); ax.text(74.5, 52.5, "$u_{dc}^*$ = 400 V", fontsize=9.5, ha="left", va="center")
fig.tight_layout(pad=0.2); fig.savefig(os.path.join(FIG, "fig5_dsp_structure.png"), dpi=DPI); plt.close(fig)

# ---------------------------------------------------------------- (2) chuoi mach do - ADC - chuan hoa (vi du i_s)
fig, ax = plt.subplots(figsize=(13, 2.5))
ax.set_xlim(0, 156); ax.set_ylim(0, 30); ax.axis("off")
Y = 19
c0 = box(ax, 9, Y, 16, 9, "Mạch lực", fc=GRAY, fs=10)
c1 = box(ax, 43, Y, 24, 10, "Mạch đo\n$1{,}5\\ \\mathrm{V}+0{,}075\\,i_s$", fc=GRAY, fs=10)
c2 = box(ax, 78, Y, 20, 10, "ADC 12 bit\n0–3 V → 0–4095", fs=10)
c3 = box(ax, 113, Y, 24, 10, "Chuẩn hóa\n$(in-2048)/2048$", fs=10)
c4 = box(ax, 145, Y, 18, 9, "Thuật toán\n(pu, float32)", fs=10)
for (a, b), top, ex in [((c0, c1), "$i_s$ (±20 A)", "12,86 A"), ((c1, c2), "0–3 V", "2,464 V"),
                        ((c2, c3), "0–4095", "3365"), ((c3, c4), "(−1; 1)", "0,643")]:
    arrow(ax, (a[1], Y), (b[0], Y), top, fs=9.5)
    ax.text((a[1] + b[0]) / 2, Y - 1.0, ex, fontsize=9.5, ha="center", va="top", color=BLUE, fontweight="bold")
ax.text(1, 5, "Số màu xanh: ví dụ tại đỉnh dòng lưới định mức $\\hat{I}_s$ = 12,86 A.   "
        "1 LSB = 40 A / 4096 = 9,8 mA", fontsize=9.5, va="center")
fig.tight_layout(pad=0.2); fig.savefig(os.path.join(FIG, "fig5_meas_chain.png"), dpi=DPI); plt.close(fig)

# ---------------------------------------------------------------- (3) gian do thoi gian
fig, ax = plt.subplots(figsize=(10, 4.9))
XM = 3.38
ax.set_xlim(-0.62, XM + 0.12); ax.set_ylim(-1.25, 9.6); ax.axis("off")
t = np.linspace(0, 3.15, 3151)
ctr = 1 - np.abs(2 * (t % 1) - 1)                       # 0 tai k*Ts, 1 tai giua chu ky
cmp_lv = [0.55, 0.30, 0.70, 0.70]                       # CMPA dang dung trong [k, k+1)
cmp_t = np.array([cmp_lv[min(int(x), 3)] for x in t])
rows = {"ctr": 6.6, "soc": 4.75, "isr": 2.9, "s1": 1.0}


def axis_row(y0, h, lab):
    arrow(ax, (0, y0), (XM, y0)); arrow(ax, (0, y0), (0, y0 + h + 0.35))
    ax.text(-0.08, y0 + h / 2, lab, ha="right", va="center", fontsize=10)


for k in range(4):
    line(ax, [(k, 0.55), (k, 9.2)], ls=(0, (4, 3)), lw=0.7)
H = 2.2
axis_row(rows["ctr"], H, "CTR\nCMPA")
ax.plot(t, rows["ctr"] + H * ctr, color=K, lw=1.1, zorder=3)
ax.plot(t, rows["ctr"] + H * cmp_t, color=BLUE, lw=1.6, zorder=3)
for k, lb in enumerate(["$m_{k-1}$", "$m_k$", "$m_{k+1}$"]):
    ax.text(k + 0.5, rows["ctr"] + H * cmp_lv[k] + 0.08, lb, color=BLUE, fontsize=10, ha="center", va="bottom")
ax.text(XM, rows["ctr"] + H, "TBPRD", fontsize=8.5, ha="right", va="bottom")
line(ax, [(0, rows["ctr"] + H), (XM - 0.05, rows["ctr"] + H)], ls=(0, (2, 3)), lw=0.6)

axis_row(rows["soc"], 0.8, "SOC\n(lấy mẫu ADC)")
for k in range(4):
    ax.add_patch(Rectangle((k, rows["soc"]), 0.045, 0.8, fc=K, ec=K, zorder=3))
    ax.text(k + 0.08, rows["soc"] + 0.42, ["$i_s(k)$", "$i_s(k+1)$", "$i_s(k+2)$", ""][k], fontsize=9, va="center")

axis_row(rows["isr"], 0.8, "Ngắt ADC\n(tính toán)")
for k, lb in enumerate(["tính $m_k$", "tính $m_{k+1}$", "tính $m_{k+2}$"]):
    ax.add_patch(Rectangle((k + 0.045, rows["isr"]), 0.55, 0.8, fc=GRAY, ec=K, lw=1.0, zorder=3))
    ax.text(k + 0.32, rows["isr"] + 0.4, lb, fontsize=9, ha="center", va="center", zorder=4)
    if k < 2:
        arrow(ax, (k + 0.6, rows["isr"] + 0.8), (k + 1, rows["ctr"] + H * cmp_lv[k + 1]), ls="--", color=RED)
ax.text(0.6, 4.25, "nạp CMPA (shadow)\ntại CTR = 0 kế tiếp", fontsize=8.5, color=RED, ha="right", va="center")

axis_row(rows["s1"], 0.8, "$S_1$")
s1 = (ctr < cmp_t).astype(float)
ax.plot(t, rows["s1"] + 0.8 * s1, color=K, lw=1.4, zorder=3)
ax.annotate("", xy=(1.5, 0.02), xytext=(0, 0.02), arrowprops=dict(arrowstyle="<|-|>", color=K, lw=1.0,
                                                                shrinkA=0, shrinkB=0, mutation_scale=11))
line(ax, [(1.5, -0.1), (1.5, rows["ctr"] + H)], ls=(0, (1, 2)), lw=0.8)
ax.text(0.75, 0.08, "$T_d = T_s + 0{,}5\\,T_s = 1{,}5\\,T_s$ = 75 µs", fontsize=9.5, ha="center", va="bottom")
for k, lb in enumerate(["$kT_s$", "$(k+1)T_s$", "$(k+2)T_s$", "$(k+3)T_s$"]):
    ax.text(k, -0.42, lb, fontsize=10, ha="center", va="top")
ax.text(XM, -0.42, "$t$", fontsize=10, ha="center", va="top")
fig.tight_layout(pad=0.2); fig.savefig(os.path.join(FIG, "fig5_timing.png"), dpi=DPI); plt.close(fig)

# ---------------------------------------------------------------- (4) PR hai khau tich phan co bu tre
fig, ax = plt.subplots(figsize=(11, 3.9))
ax.set_xlim(0, 112); ax.set_ylim(0, 40); ax.axis("off")


def bx(x, y, w, h, tx, fc="white", fs_=10.5):
    return box(ax, x, y, w, h, tx, fc=fc, fs=fs_)


def tip(p, q, tx=None):
    arrow(ax, p, q, tx, dy=0.7, fs=10.5)


def ln(pts):
    line(ax, pts)


Yc = 24
ax.text(0.5, Yc + 1, "$e$", fontsize=13)
ln([(2, Yc), (6, Yc)]); tip((6, Yc), (9.5, Yc))
bx(12, Yc, 5, 5, "$K_r$")
summ(ax, 22, Yc); ax.text(19.6, Yc - 4.2, "−", fontsize=12); ax.text(23.2, Yc - 4.2, "−", fontsize=12)
tip((14.5, Yc), (20.4, Yc))
bx(30, Yc, 8, 7, r"$\frac{T_s}{1-z^{-1}}$", fs_=13); tip((23.6, Yc), (26, Yc))
bx(42, Yc, 6, 5, "$z^{-1}$", fs_=12); tip((34, Yc), (39, Yc), "$v$")
bx(62, Yc, 9, 5, r"$\cos\theta_d$", fs_=11); tip((45, Yc), (57.5, Yc), "$v_{pre}$")
summ(ax, 78, Yc); ax.text(78.6, Yc - 4.3, "−", fontsize=12)
tip((66.5, Yc), (76.4, Yc)); tip((79.6, Yc), (86, Yc)); ax.text(87, Yc, "$y$", fontsize=13, va="center")
# nhanh K_p
ln([(6, Yc), (6, 35), (37.5, 35)]); bx(40, 35, 5, 4, "$K_p$"); ln([(42.5, 35), (78, 35)]); tip((78, 35), (78, Yc + 1.6))
# hoi tiep: v_pre -> Ts/(1-z^-1) -> w -> w1^2 -> (-) tong
ln([(50, Yc), (50, 12)]); tip((50, 12), (46, 12))
bx(42, 12, 8, 7, r"$\frac{T_s}{1-z^{-1}}$", fs_=13)
bx(28, 12, 6, 5, r"$\omega_1^2$"); tip((38, 12), (31, 12)); ax.text(36, 13.1, "$w$", fontsize=11)
ln([(25, 12), (21.4, 12)]); tip((21.4, 12), (21.4, Yc - 1.5))
# giam chan 2*w_rc (bo sung cho PR khong ly tuong)
bx(30, 3.5, 7, 4.2, r"$2\omega_{rc}$", fc=GRAY)
ln([(53, Yc), (53, 3.5), (33.5, 3.5)]); ln([(26.5, 3.5), (23, 3.5)]); tip((23, 3.5), (23, Yc - 1.5))
# w -> w1 sin(theta_d) -> (-) tong dau ra
ln([(34.5, 12), (34.5, 17.5), (60.5, 17.5)]); bx(66, 17.5, 11, 4.5, r"$\omega_1\sin\theta_d$", fs_=10.5)
ln([(71.5, 17.5), (78, 17.5)]); tip((78, 17.5), (78, Yc - 1.6))
for jx, jy in [(34.5, 12), (50, Yc), (53, Yc), (6, Yc)]:
    dot(ax, jx, jy)
ax.text(90, 33, "Nhánh thuận: Euler lùi + $z^{-1}$ (= Euler tiến)\nNhánh hồi tiếp: Euler lùi\n"
        r"$2\omega_{rc}$ (khối xám): PR không lý tưởng" + "\n" + r"$\theta_d=1{,}5\,\omega_1T_s$: bù trễ",
        fontsize=9.5, va="top", ha="left", linespacing=1.4)
fig.tight_layout(pad=0.2); fig.savefig(os.path.join(FIG, "fig5_pr_structure.png"), dpi=DPI); plt.close(fig)
print("Da luu hinh Phan 5 vao", FIG)
