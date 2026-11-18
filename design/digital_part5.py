# -*- coding: utf-8 -*-
"""
PHAN 5 - DIEU KHIEN SO (theo tai lieu "Digital PE" - PGS. TS. Vu Hoang Phuong)
  1. Chon phuong phap gian doan hoa: dieu kien f_s/f cho tung mach vong (Bang 3.1)
  2. Gian doan hoa cac bo dieu khien cua CAU TRUC CO SO (theo bai giang, T_ov = 25 ms):
       PI ap, PI PLL      : Euler lui (hinh chu nhat, tr. 4-5, 45-47)
       PR dong dien       : hai khau tich phan Ts/(1-z^-1) + z^-1, co / khong bu tre theta_d (tr. 9);
                            doi chieu Tustin (prewarp), Euler lui, Euler tien
       SOGI               : Tustin + prewarp 50 Hz (doi chieu cap Euler tien / lui)
     Mo rong (cau truc cai tien, T_ov = 15 ms): Notch 100 Hz Tustin + prewarp 100 Hz
  3. Kiem tra on dinh trong mien z (doi tuong ZOH + tre tinh toan z^-1)
  4. He so da chuan hoa cho DSP (ADC 12 bit, float32, PWM 16 bit) - khop simulation/dsp_par.m
  + Hinh: cau truc DSP, gian do thoi gian, PR so, vong ho dong/ap

Chay:  python digital_part5.py > digital_output.txt
"""
import math
import os
import sys

import matplotlib
import numpy as np
from scipy import signal

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
from params import *  # noqa: F401,F403,E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": 0.35,
                     "figure.dpi": 110, "savefig.dpi": 160})

# Cau truc co so: Kp_v, Ki_v (T_ov = 25 ms) lay tu params.py
# Mo rong - cau truc cai tien: Notch -> T_ov = 15 ms
Tov15 = 0.015
Kp_v15 = Tv / (Tov15 * Kv_b)
Ki_v15 = Kp_v15 / Tv
thd = 1.5 * w0 * Ts                       # goc bu tre trong PR (rad)
# He so co so chuan hoa (gia tri lon nhat cua mach do) - khop simulation/params_sim.m
I_b, U_b, Udc_b, F_b = 20.0, 450.0, 500.0, 100.0
TBCLK = 100e6
TBPRD = TBCLK / (2 * fs)


# =====================================================================
# Cong cu
# =====================================================================
def fr_s(tf, s):
    return np.polyval(tf[0], s) / np.polyval(tf[1], s)


def fr_z(tf, w, T=Ts):
    z = np.exp(1j * w * T)
    return np.polyval(tf[0], z) / np.polyval(tf[1], z)


def s_map(method, w, wp=None):
    """Bien s tuong duong khi thay z = e^{jwTs} vao phep gian doan hoa."""
    z = np.exp(1j * w * Ts)
    if method == "tustin":
        K = 2 / Ts if wp is None else wp / math.tan(wp * Ts / 2)
        return K * (z - 1) / (z + 1)
    if method == "be":
        return (z - 1) / (z * Ts)
    if method == "fe":
        return (z - 1) / Ts
    raise ValueError(method)


def c2d_tustin(num, den, wp=None):
    K = 2 / Ts if wp is None else wp / math.tan(wp * Ts / 2)
    b, a = signal.bilinear(num, den, fs=K / 2)
    return b / a[0], a / a[0]


def c2d_zoh(num, den):
    b, a, _ = signal.cont2discrete((num, den), Ts, method="zoh")
    b = np.trim_zeros(np.atleast_1d(np.squeeze(b)), "f")
    return b / a[0], a / a[0]


def zmul(*tfs):
    b, a = np.array([1.0]), np.array([1.0])
    for t in tfs:
        b = np.convolve(b, t[0]); a = np.convolve(a, t[1])
    return b, a


def margins(Lw, w):
    mag = np.abs(Lw); ph = np.unwrap(np.angle(Lw)) / deg
    k = np.where(np.diff(np.sign(mag - 1)) != 0)[0][-1]
    wc = np.interp(1, [mag[k + 1], mag[k]], [w[k + 1], w[k]])
    pm = 180 + np.interp(wc, w, ph)
    j = np.where((np.diff(np.sign(ph + 180)) != 0) & (w[:-1] > wc))[0]
    gm = -20 * np.log10(mag[j[0]]) if len(j) else np.inf
    return wc / 2 / np.pi, pm, gm


def fmt(v, n=8):
    return "[" + ", ".join(f"{x:.{n}g}" for x in v) + "]"


def pr_two_int(kp, kr, w1, wr, th):
    """PR hai khau tich phan (Digital PE tr. 9), dang da thuc theo z (bac 2):
    v = Ts/(1-q) u, v_pre = q v, w = Ts/(1-q) v_pre,  u = kr e - 2 wr v_pre - w1^2 w,
    y = kp e + cos(th) v_pre - w1 sin(th) w,  q = z^-1."""
    D = np.array([1.0, -2 + 2 * wr * Ts + (w1 * Ts) ** 2, 1 - 2 * wr * Ts])
    Nr = kr * Ts * np.array([0.0, math.cos(th) - w1 * Ts * math.sin(th), -math.cos(th)])
    return kp * D + Nr, D


def sogi_fe_be(k, w1):
    """SOGI: x1 += a[k(e - x1) - x2] (Euler tien), x2 += a x1 (Euler lui), a = w1 Ts."""
    a = w1 * Ts
    D = np.array([1.0, -2 + a * k + a * a, 1 - a * k])
    return (a * k * np.array([1.0, -1.0, 0.0]), D), (np.array([a * a * k, 0.0, 0.0]), D)


DELAY = (np.array([1.0]), np.array([1.0, 0.0]))     # z^-1
w_lo = 2 * np.pi * np.logspace(0, np.log10(0.999 * fs / 2), 200000)

# =====================================================================
# 1. CHON PHUONG PHAP
# =====================================================================
print("=" * 76)
print(f"1. DIEU KIEN f_s/f (Bang 3.1: Euler can > 20, Tustin can > 10), f_s = {fs/1e3:.0f} kHz")
print("=" * 76)
loops = [("Vong dong: tan so cat f_c", fc_i), ("PR: tan so cong huong", f_n),
         ("SOGI: tan so trung tam", f_n), ("Vong PLL: w_n", wn_p / 2 / np.pi),
         ("Vong ap: f_c (T_ov = 25 ms)", 1 / (2 * np.pi * Tov)),
         ("Mo rong - Notch: tan so chan", 2 * f_n),
         ("Mo rong - vong ap (T_ov = 15 ms)", 1 / (2 * np.pi * Tov15))]
for lab, f_ in loops:
    r = fs / f_
    print(f"  {lab:34s}: f = {f_:8.1f} Hz -> f_s/f = {r:7.0f}  Euler {'dat' if r > 20 else 'SAT/KHONG'}, "
          f"Tustin {'dat' if r > 10 else 'khong'}")

# =====================================================================
# 2. GIAN DOAN HOA BO DIEU KHIEN
# =====================================================================
print("\n" + "=" * 76)
print("2. GIAN DOAN HOA BO DIEU KHIEN")
print("=" * 76)
print(f"PI ap (T_ov = 25 ms): Kp = {Kp_v:.4f} A/V, Ki = {Ki_v:.4f} A/(V s)")
print("  Euler lui: u_p(k) = Kp e(k);  u_i(k) = u_i(k-1) + Ki Ts e(k);  I_m*(k) = u_p + u_i (gioi han 0..20 A)")
print(f"  Ki Ts = {Ki_v*Ts:.4e}")
PI_z = (np.array([Kp_v + Ki_v * Ts, -Kp_v]), np.array([1.0, -1.0]))
print(f"  PI(z) = ({PI_z[0][0]:.6f} - {Kp_v:.6f} z^-1)/(1 - z^-1)")
PI_z15 = (np.array([Kp_v15 + Ki_v15 * Ts, -Kp_v15]), np.array([1.0, -1.0]))
print(f"  Mo rong (T_ov = 15 ms): Kp = {Kp_v15:.4f} A/V, Ki = {Ki_v15:.4f} A/(V s), "
      f"PI(z) = ({PI_z15[0][0]:.6f} - {Kp_v15:.6f} z^-1)/(1 - z^-1)")

PR_c = PR_NONID
PR_2i = pr_two_int(Kp_i, Kr_i, w0, wrc, thd)
PR_2i0 = pr_two_int(Kp_i, Kr_i, w0, wrc, 0.0)
PR_T = c2d_tustin(*PR_c, wp=w0)
print(f"\nPR (Kp = {Kp_i:.3f}, Kr = {Kr_i:.1f}, w_rc = pi), theta_d = 1,5 w1 Ts = {thd:.5f} rad = {thd/deg:.3f} deg")
print(f"  Hai tich phan, bu tre : b = {fmt(PR_2i[0])}, a = {fmt(PR_2i[1])}")
print(f"  Hai tich phan, theta_d=0: b = {fmt(PR_2i0[0])}")
print(f"  Tustin prewarp 50 Hz  : b = {fmt(PR_T[0])}, a = {fmt(PR_T[1])}")
r = np.roots(PR_2i[1])
print(f"  Cuc PR hai tich phan: |z| = {np.abs(r)}, f = {np.angle(r)/Ts/2/np.pi} Hz")

# So sanh cac phuong phap tai 50 Hz va tai f_c
wz = 2 * np.pi * np.linspace(45, 55, 200001)
w50, w1k = np.array([w0]), np.array([wc_i])
methods = [("lien tuc", lambda w: fr_s(PR_c, 1j * w)),
           ("Euler lui (s=(z-1)/zTs)", lambda w: fr_s(PR_c, s_map("be", w))),
           ("Euler tien (s=(z-1)/Ts)", lambda w: fr_s(PR_c, s_map("fe", w))),
           ("Tustin khong prewarp", lambda w: fr_s(PR_c, s_map("tustin", w))),
           ("Tustin prewarp 50 Hz", lambda w: fr_z(PR_T, w)),
           ("Hai tich phan, theta_d = 0", lambda w: fr_z(PR_2i0, w)),
           ("Hai tich phan, bu tre theta_d", lambda w: fr_z(PR_2i, w))]
print(f"\n  {'Phuong phap':32s} {'f dinh (Hz)':>12s} {'|C| 50Hz':>10s} {'pha 50Hz':>9s} {'pha 1kHz':>9s}")
PR_TAB = {}
for lab, fn in methods:
    Hz = fn(wz); fpk = wz[np.argmax(np.abs(Hz))] / 2 / np.pi
    h50 = fn(w50)[0]; h1k = fn(w1k)[0]
    PR_TAB[lab] = (fpk, abs(h50), np.angle(h50) / deg, np.angle(h1k) / deg)
    print(f"  {lab:32s} {fpk:12.4f} {abs(h50):10.1f} {np.angle(h50)/deg:9.2f} {np.angle(h1k)/deg:9.2f}")

NO_z = c2d_tustin(*NOTCH, wp=wN)
NO_be = lambda w: fr_s(NOTCH, s_map("be", w))  # noqa: E731
wn_ = 2 * np.pi * np.linspace(90, 110, 200001)
print(f"\nMo rong - Notch Tustin prewarp 100 Hz: b = {fmt(NO_z[0], 10)}, a = {fmt(NO_z[1], 10)}")
print(f"  diem khong: Tustin prewarp {wn_[np.argmin(np.abs(fr_z(NO_z, wn_)))]/2/np.pi:.4f} Hz, "
      f"Euler lui {wn_[np.argmin(np.abs(NO_be(wn_)))]/2/np.pi:.4f} Hz")
print(f"  |G_N| tai 100 Hz: Tustin prewarp {abs(fr_z(NO_z, np.array([wN]))[0]):.2e}, "
      f"Euler lui {abs(NO_be(np.array([wN]))[0]):.3f}")

SD_z, SQ_z = sogi_fe_be(k_sogi, w0)
SD_T, SQ_T = c2d_tustin(*SOGI_D, wp=w0), c2d_tustin(*SOGI_Q, wp=w0)
print(f"\nSOGI (a = w0 Ts = {w0*Ts:.5f}) - pha cua SOGI quyet dinh truc tiep pha dong dat i_s*:")
print(f"  Tustin prewarp 50 Hz: D(z): b = {fmt(SD_T[0])}, a = {fmt(SD_T[1])}")
print(f"                        Q(z): b = {fmt(SQ_T[0])}")
print(f"  Euler tien/lui      : D(z): b = {fmt(SD_z[0])}, a = {fmt(SD_z[1])};  Q(z): b = {fmt(SQ_z[0])}")
for lab, (D_, Q_) in [("Tustin prewarp", (SD_T, SQ_T)), ("Euler tien/lui", (SD_z, SQ_z))]:
    hd, hq = fr_z(D_, w50)[0], fr_z(Q_, w50)[0]
    print(f"  {lab:15s} tai 50 Hz: |D| = {abs(hd):.5f} /{np.angle(hd)/deg:+.3f} deg, "
          f"|Q| = {abs(hq):.5f} /{np.angle(hq)/deg:+.3f} deg  (ly tuong 1 /0 va 1 /-90)")
print(f"  NCO: goc dung cho i_s*(k) phai la goc truoc cap nhat theta(k-1); dung theta(k) -> som pha "
      f"w0 Ts = {w0*Ts/deg:.2f} deg")

# =====================================================================
# 3. ON DINH MIEN z
# =====================================================================
print("\n" + "=" * 76)
print("3. KIEM TRA ON DINH TRONG MIEN z (doi tuong ZOH, tre tinh toan z^-1)")
print("=" * 76)
Giv_Z = c2d_zoh(*PLANT_I)
print(f"G_iv,ZOH(z) = {Giv_Z[0][0]:.6e}/(z - {-Giv_Z[1][1]:.7f})")
w_c = 2 * np.pi * np.logspace(0, 5, 200000)
Li_cd = fr_s(PR_c, 1j * w_c) * fr_s(PLANT_I, 1j * w_c) * np.exp(-1j * w_c * Td)
LOOPS_I = {"lien tuc, tre 1,5Ts (Phan 3)": (Li_cd, w_c)}
for lab, prz in [("so: PR hai tich phan + bu tre", PR_2i), ("so: PR hai tich phan, theta_d = 0", PR_2i0),
                 ("so: PR Tustin prewarp", PR_T)]:
    LOOPS_I[lab] = (fr_z(zmul(prz, Giv_Z, DELAY), w_lo), w_lo)
for lab, (Lw, ww) in LOOPS_I.items():
    fc, pm, gm = margins(Lw, ww)
    print(f"  {lab:36s}: fc = {fc:7.1f} Hz, PM = {pm:5.1f} deg, GM = {gm:5.1f} dB")
Lol = zmul(PR_2i, Giv_Z, DELAY)
char_i = np.polyadd(Lol[1], Lol[0])
poles_i = np.roots(char_i)
print(f"  Cuc kin (PR hai tich phan): {np.array2string(poles_i, precision=5)}")
print(f"  max|z| = {np.max(np.abs(poles_i)):.6f} -> {'ON DINH' if np.max(np.abs(poles_i)) < 1 else 'KHONG ON DINH'}")
Ti_z = (Lol[0], char_i)

# Vong ap: PI (Euler lui) [* Notch_z] * T_i,z * doi tuong ZOH (tai R va tai P = const)
PLANT_VB = ([Kv_b], [Tv, 1.0])
for title, pi_, extra in [("Vong ap - co so (T_ov = 25 ms, khong Notch):", PI_z, []),
                          ("Vong ap - mo rong (T_ov = 15 ms, Notch Tustin):", PI_z15, [NO_z])]:
    print(title)
    for lab, pl, R_ in [("100% tai (R = 80 Ohm)", PLANT_VB, R_load), ("50% tai (R = 160 Ohm)", None, 2 * R_load),
                        ("tai cong suat khong doi", PLANT_V, None)]:
        if pl is None:
            pl = ([me * R_ / 4], [R_ * C / 2, 1.0])
        Lw = fr_z(zmul(pi_, *extra, Ti_z, c2d_zoh(*pl)), w_lo)
        fc, pm, gm = margins(Lw, w_lo)
        print(f"  {lab:28s}: fc = {fc:6.2f} Hz, PM = {pm:5.1f} deg, GM = {gm:5.1f} dB")
Lv_c = fr_s(PI_V, 1j * w_lo) * fr_s(PLANT_VB, 1j * w_lo)
Lv_z = fr_z(zmul(PI_z, Ti_z, c2d_zoh(*PLANT_VB)), w_lo)

# PLL (sai lech da chuan hoa e_q/e_d -> loi = 1): PI Euler lui * NCO Euler lui
Kp_p, Ki_p = 2 * zeta_p * wn_p, wn_p**2
PIp_z = (np.array([Kp_p + Ki_p * Ts, -Kp_p]), np.array([1.0, -1.0]))
NCO_z = (np.array([Ts, 0.0]), np.array([1.0, -1.0]))
for lab, Lw in [("PLL lien tuc", fr_s(([Kp_p, Ki_p], [1.0, 0.0, 0.0]), 1j * w_lo)),
                ("PLL so (PI + NCO Euler lui)", fr_z(zmul(PIp_z, NCO_z), w_lo))]:
    fc, pm, gm = margins(Lw, w_lo)
    print(f"  {lab:28s}: fc = {fc:6.2f} Hz, PM = {pm:5.1f} deg")

# =====================================================================
# 4. HE SO DA CHUAN HOA (DSP)
# =====================================================================
print("\n" + "=" * 76)
print("4. HE SO DA CHUAN HOA CHO DSP (heso = he so * IN_max / OUT_max)")
print("=" * 76)
print(f"Co so: I_b = {I_b:.0f} A, U_b = {U_b:.0f} V, Udc_b = {Udc_b:.0f} V, F_b = {F_b:.0f} Hz; "
      f"TBCLK = {TBCLK/1e6:.0f} MHz -> TBPRD = {TBPRD:.0f}")
print(f"ADC: i_s, e_n luong cuc (offset 2048): 1 LSB = {2*I_b/4096*1e3:.2f} mA, {2*U_b/4096:.3f} V;"
      f"  u_dc don cuc: 1 LSB = {Udc_b/4096*1e3:.1f} mV;  PWM: 1 LSB = {1/TBPRD*100:.3f} % (= {Vdc/TBPRD*2:.2f} V)")
COEF = [
    ("PI ap", "heso_P = Kp*Udc_b/I_b", Kp_v * Udc_b / I_b),
    ("", "heso_I = Ki*Ts*Udc_b/I_b", Ki_v * Ts * Udc_b / I_b),
    ("PI mo rong", "heso_P (T_ov = 15 ms)", Kp_v15 * Udc_b / I_b),
    ("", "heso_I (T_ov = 15 ms)", Ki_v15 * Ts * Udc_b / I_b),
    ("", "gioi han I_m*/I_b", Im_max / I_b),
    ("PR dong", "kp = Kp*I_b/U_b", Kp_i * I_b / U_b),
    ("", "kr = Kr*I_b/U_b", Kr_i * I_b / U_b),
    ("", "w1*Ts", w0 * Ts),
    ("", "2*wrc*Ts", 2 * wrc * Ts),
    ("", "cos(theta_d)", math.cos(thd)),
    ("", "sin(theta_d)", math.sin(thd)),
    ("SOGI", "k, w0*Ts", w0 * Ts),
    ("PI PLL", "heso_P = Kp/(2 pi F_b)", Kp_p / (2 * np.pi * F_b)),
    ("", "heso_I = Ki*Ts/(2 pi F_b)", Ki_p * Ts / (2 * np.pi * F_b)),
    ("NCO", "Ts*F_b", Ts * F_b),
    ("Chia u_dc", "U_b/Udc_b", U_b / Udc_b),
]
for a, b, c in COEF:
    print(f"  {a:10s} {b:28s} = {c:.6g}")

# =====================================================================
# HINH
# =====================================================================
def bode2(ax, w, H, label, **kw):
    f = w / 2 / np.pi
    ax[0].semilogx(f, 20 * np.log10(np.abs(H)), label=label, **kw)
    ax[1].semilogx(f, np.unwrap(np.angle(H)) / deg, label=label, **kw)


# (a) PR: phong to quanh 50 Hz + dai rong
fig, ax = plt.subplots(2, 2, figsize=(11, 5.6))
wa = 2 * np.pi * np.linspace(47, 53, 20001)
wb = 2 * np.pi * np.logspace(1, np.log10(0.999 * fs / 2), 20000)
sty = [("lien tuc", "liên tục", dict(color="k", lw=2.2)),
       ("Euler lui (s=(z-1)/zTs)", "Euler lùi (thay s)", dict(color="C1", ls=":")),
       ("Tustin prewarp 50 Hz", "Tustin + prewarp", dict(color="C0", ls="--")),
       ("Hai tich phan, bu tre theta_d", "hai tích phân + bù trễ (bài giảng)", dict(color="C3", ls="-."))]
fnmap = dict(methods)
for key, lab, kw in sty:
    Ha, Hb = fnmap[key](wa), fnmap[key](wb)
    ax[0, 0].plot(wa / 2 / np.pi, 20 * np.log10(np.abs(Ha)), label=lab, **kw)
    ax[1, 0].plot(wa / 2 / np.pi, np.angle(Ha) / deg, label=lab, **kw)
    ax[0, 1].semilogx(wb / 2 / np.pi, 20 * np.log10(np.abs(Hb)), label=lab, **kw)
    ax[1, 1].semilogx(wb / 2 / np.pi, np.angle(Hb) / deg, label=lab, **kw)
ax[0, 0].set_title("Quanh tần số cộng hưởng 50 Hz"); ax[0, 1].set_title("Dải rộng (đến $f_s/2$)")
for a in ax[1]: a.set_xlabel("Tần số (Hz)")
ax[0, 0].set_ylabel("Biên độ (dB)"); ax[1, 0].set_ylabel("Pha (độ)")
ax[0, 0].legend(fontsize=8)
for a in ax[:, 1]: a.axvline(fc_i, color="C2", lw=0.8, ls=":")
fig.suptitle("Bộ PR rời rạc: so sánh các phương pháp gián đoạn hóa ($T_s$ = 50 µs)", fontweight="bold")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig5_PR_discrete.png")); plt.close(fig)

# (b) vong ho dong + cuc kin
fig = plt.figure(figsize=(11, 4.8))
gs = fig.add_gridspec(2, 2, width_ratios=[1.7, 1])
a0 = fig.add_subplot(gs[0, 0]); a1 = fig.add_subplot(gs[1, 0], sharex=a0); a2 = fig.add_subplot(gs[:, 1])
m = w_c < 2 * np.pi * 1e4
bode2([a0, a1], w_c[m], Li_cd[m], "liên tục, trễ 1,5$T_s$", color="k", lw=2)
bode2([a0, a1], w_lo, LOOPS_I["so: PR hai tich phan + bu tre"][0], "số: PR hai tích phân, ZOH, $z^{-1}$",
      color="C3", ls="--")
for a in (a0, a1):
    a.axvline(fc_i, color="C2", lw=0.7, ls=":"); a.axvline(fs / 2, color="k", lw=0.7, ls=":")
a0.axhline(0, color="k", lw=0.7); a1.axhline(-180, color="k", lw=0.7)
a0.set_ylim(-40, 80); a1.set_ylim(-360, 0); a0.set_ylabel("Biên độ (dB)"); a1.set_ylabel("Pha (độ)")
a1.set_xlabel("Tần số (Hz)"); a0.legend(fontsize=8); a0.set_title("Vòng hở dòng điện")
th = np.linspace(0, 2 * np.pi, 400)
a2.plot(np.cos(th), np.sin(th), "k", lw=0.8)
a2.plot(poles_i.real, poles_i.imag, "x", color="C3", ms=9, mew=2, label="cực vòng kín")
zr = np.roots(Lol[0])
a2.plot(zr.real, zr.imag, "o", mfc="none", color="C0", ms=7, label="zero")
a2.set_aspect("equal"); a2.set_xlim(-1.15, 1.15); a2.set_ylim(-1.15, 1.15)
a2.set_title(f"Cực vòng kín, max|z| = {np.max(np.abs(poles_i)):.4f}"); a2.legend(fontsize=8, loc="lower left")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig5_current_loop_z.png")); plt.close(fig)

# (c) vong ho ap
fig, ax = plt.subplots(2, 1, figsize=(7.5, 5.6), sharex=True)
m = w_lo < 2 * np.pi * 3000
bode2(ax, w_lo[m], Lv_c[m], "liên tục PI·$G_v$", color="k", lw=2)
bode2(ax, w_lo[m], Lv_z[m], r"số PI$_z$·$T_{i,z}$·$G_{v,ZOH}$", color="C3", ls="--")
ax[0].axhline(0, color="k", lw=0.7); ax[1].axhline(-180, color="k", lw=0.7)
ax[0].set_ylim(-80, 60); ax[1].set_ylim(-300, 0)
ax[0].set_ylabel("Biên độ (dB)"); ax[1].set_ylabel("Pha (độ)"); ax[1].set_xlabel("Tần số (Hz)")
ax[0].set_title("Vòng hở điện áp (100% tải, $T_{ov}$ = 25 ms): liên tục và số"); ax[0].legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig5_voltage_loop_z.png")); plt.close(fig)

# Hinh (d)-(f) (gian do thoi gian, cau truc DSP, cau truc PR so): xem draw_part5.py
print("\nDa luu hinh vao", FIG)
