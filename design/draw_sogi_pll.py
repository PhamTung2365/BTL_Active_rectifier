# -*- coding: utf-8 -*-
"""So do khoi SOGI-PLL (muc 9.4.2 giao trinh) -> figures/fig_sogi_pll.png"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
from fig_style import RC, DASHDOT
plt.rcParams.update(RC)
K = "#000000"; EC = K; FC = "white"; PE = K; PF = "#d9d9d9"

fig, ax = plt.subplots(figsize=(13, 4.6))
ax.set_xlim(0, 13.4); ax.set_ylim(0, 4.6); ax.axis("off")


def box(x, y, w, h, t, fc=FC, ec=EC, fs=13):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="square,pad=0.03", fc=fc, ec=ec, lw=1.0))
    ax.text(x, y, t, ha="center", va="center", fontsize=fs)


def circ(x, y, t="", r=0.17):
    ax.add_patch(Circle((x, y), r, fc="white", ec=K, lw=1.0))
    if t: ax.text(x, y, t, ha="center", va="center", fontsize=12)
    else:
        d = r * 0.7
        ax.plot([x - d, x + d], [y - d, y + d], color=K, lw=0.9); ax.plot([x - d, x + d], [y + d, y - d], color=K, lw=0.9)


def arr(p, q):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", color=K, lw=1.0, shrinkA=0, shrinkB=0,
                                                    mutation_scale=13))


def ln(pts):
    xs, ys = zip(*pts); ax.plot(xs, ys, color=K, lw=1.0)


def lab(x, y, t, fs=14, **kw):
    ax.text(x, y, t, fontsize=fs, **kw)


r = 0.17
Y1, Y2 = 3.0, 1.75
# ---------------- SOGI ----------------
ax.add_patch(FancyBboxPatch((0.75, 0.95), 5.95, 3.35, boxstyle="square,pad=0.05", fc="none", ec=K, ls=DASHDOT, lw=0.9))
lab(0.85, 4.0, "SOGI (bài giảng tr. 28):  k = 2ξ = √2", fs=12, color=K, fontweight="bold")
lab(0.0, Y1 + 0.12, "$e_n$")
circ(1.25, Y1); arr((0.0, Y1), (1.25 - r, Y1)); lab(0.83, Y1 + 0.12, "+", fs=12)
box(2.25, Y1, 0.7, 0.55, "$k$")
arr((1.25 + r, Y1), (2.25 - 0.35, Y1))
circ(3.35, Y1); arr((2.25 + 0.35, Y1), (3.35 - r, Y1)); lab(2.95, Y1 + 0.12, "+", fs=12)
circ(4.35, Y1, "×"); arr((3.35 + r, Y1), (4.35 - r, Y1))
box(5.35, Y1, 0.7, 0.62, r"$\frac{1}{s}$", fs=16)
arr((4.35 + r, Y1), (5.35 - 0.35, Y1))
ln([(5.7, Y1), (6.45, Y1)]); ax.plot(6.45, Y1, "o", color=K, ms=4)
lab(6.0, Y1 + 0.15, "$v'$")
# omega vao bo nhan tren
lab(4.45, Y1 + 0.38, r"$\omega_1$"); arr((4.35, Y1 + 0.62), (4.35, Y1 + r))
# phan hoi v' ve Sigma1 (dau -)
ln([(6.45, Y1), (6.45, 3.75), (1.25, 3.75)]); arr((1.25, 3.75), (1.25, Y1 + r)); lab(1.36, Y1 + 0.3, "−", fs=13)
# nhanh qv'
ln([(6.45, Y1), (6.45, Y2)])
circ(5.75, Y2, "×"); arr((6.45, Y2), (5.75 + r, Y2))
lab(5.6, Y2 - 0.75, r"$\omega_1$"); arr((5.75, Y2 - 0.7), (5.75, Y2 - r))
box(4.65, Y2, 0.7, 0.62, r"$\frac{1}{s}$", fs=16)
arr((5.75 - r, Y2), (4.65 + 0.35, Y2))
ln([(4.3, Y2), (3.35, Y2)]); ax.plot(3.35, Y2, "o", color=K, ms=4)
arr((3.35, Y2), (3.35, Y1 - r)); lab(3.45, Y1 - 0.45, "−", fs=13)
lab(3.6, Y2 - 0.35, "$qv'$")
# ---------------- PARK ----------------
PX, PY, PW, PH = 8.15, 2.1, 1.3, 2.3
box(PX, PY, PW, PH, r"$\alpha\beta$" + "\n" + r"$\rightarrow$" + "\n" + "$dq$", fc=PF, ec=PE, fs=14)
ln([(6.45, Y1), (6.9, Y1)]); arr((6.9, Y1), (PX - PW / 2, Y1))
lab(6.8, Y1 + 0.12, r"$e_{n\alpha}$", fs=13)
ln([(3.35, Y2), (3.35, 0.65), (7.2, 0.65), (7.2, 1.2)]); arr((7.2, 1.2), (PX - PW / 2, 1.2))
lab(6.8, 1.32, r"$e_{n\beta}$", fs=13)
# ---------------- PLL ----------------
YQ = 2.75
arr((PX + PW / 2, YQ), (9.55 - 0.4, YQ)); lab(8.83, YQ + 0.33, "$e_{nq}$", fs=13)
box(9.55, YQ, 0.8, 0.55, "PI")
circ(10.55, YQ, ""); arr((9.95, YQ), (10.55 - r, YQ)); lab(10.2, YQ + 0.12, "+", fs=12)
lab(10.25, YQ + 0.85, r"$\omega_{ref}$", fs=13); arr((10.55, YQ + 0.75), (10.55, YQ + r)); lab(10.65, YQ + 0.25, "+", fs=12)
box(11.55, YQ, 0.7, 0.62, r"$\frac{1}{s}$", fs=16)
arr((10.55 + r, YQ), (11.55 - 0.35, YQ)); lab(10.85, YQ + 0.12, r"$\omega$", fs=13)
ln([(11.9, YQ), (12.5, YQ)]); ax.plot(12.5, YQ, "o", color=K, ms=4)
arr((12.5, YQ), (13.3, YQ)); lab(12.65, YQ + 0.15, r"$\hat\theta$", fs=15)
ln([(12.5, YQ), (12.5, 0.25), (PX, 0.25)]); arr((PX, 0.25), (PX, PY - PH / 2))
lab(PX + 0.1, 0.4, r"$\hat\theta$", fs=13)
arr((PX + PW / 2, 1.45), (9.9, 1.45)); lab(9.95, 1.37, r"$e_{nd}\approx E_n$", fs=13)
lab(9.0, 3.95, "PI PLL (bài giảng tr. 29):  $K_p=2\\xi\\omega_n$,  $K_i=\\omega_n^2$", fs=12, color=K, fontweight="bold")
fig.tight_layout(pad=0.2)
fig.savefig(os.path.join(FIG, "fig_sogi_pll.png"), dpi=200)
fig.savefig(os.path.join(FIG, "fig_sogi_pll.svg"))
print("OK")
