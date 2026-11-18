# -*- coding: utf-8 -*-
"""Kieu ve so do khoi dung chung: net den manh, khoi trang / xam nhat, chu Arial."""
from matplotlib.patches import Rectangle, Circle

K = "#000000"
GRAY = "#d9d9d9"      # khoi ngoai (mach luc, mach do, luoi)
PANEL = "#f2f2f2"     # nen nhom khoi
BLUE = "#1f5fbf"
RED = "#c0392b"
DASHDOT = (0, (9, 3, 2, 3))
RC = {"font.family": "Arial", "mathtext.fontset": "custom", "mathtext.rm": "Arial",
      "mathtext.it": "Arial:italic", "mathtext.bf": "Arial:bold"}
LW = 1.0


def box(ax, x, y, w, h, text="", fc="white", fs=10, bold=False, ls="-"):
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=fc, ec=K, lw=LW, ls=ls, zorder=2))
    if text:
        ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=3, linespacing=1.25,
                fontweight="bold" if bold else "normal")
    return (x - w / 2, x + w / 2, y - h / 2, y + h / 2)


def arrow(ax, p, q, text=None, tpos=0.5, dy=0.8, dx=0.0, fs=10, ls="-", ha="center", va="bottom", color=K):
    ax.annotate("", xy=q, xytext=p, zorder=4,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=LW, ls=ls, shrinkA=0, shrinkB=0, mutation_scale=11))
    if text:
        ax.text(p[0] + (q[0] - p[0]) * tpos + dx, p[1] + (q[1] - p[1]) * tpos + dy, text, ha=ha, va=va, fontsize=fs)


def line(ax, pts, ls="-", color=K, lw=LW):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, ls=ls, solid_capstyle="butt", zorder=3)


def dot(ax, x, y):
    ax.plot(x, y, "o", color=K, ms=3.5, zorder=5)


def summ(ax, x, y, r=1.6):
    ax.add_patch(Circle((x, y), r, fc="white", ec=K, lw=LW, zorder=2))
    d = r * 0.7
    ax.plot([x - d, x + d], [y - d, y + d], color=K, lw=0.7, zorder=3)
    ax.plot([x - d, x + d], [y + d, y - d], color=K, lw=0.7, zorder=3)
    return r


def mult(ax, x, y, r=1.6, fs=12):
    ax.add_patch(Circle((x, y), r, fc="white", ec=K, lw=LW, zorder=2))
    ax.text(x, y, "×", ha="center", va="center", fontsize=fs, zorder=3)


def group(ax, x0, y0, w, h, label=None, fc="none", ls=DASHDOT, fs=9, lx=None, ly=None):
    ax.add_patch(Rectangle((x0, y0), w, h, fc=fc, ec=K, lw=0.9, ls=ls, zorder=0))
    if label:
        ax.text(x0 + 1.2 if lx is None else lx, y0 + h - 1.0 if ly is None else ly, label, fontsize=fs,
                fontweight="bold", ha="left", va="top")
