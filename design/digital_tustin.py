# -*- coding: utf-8 -*-
"""PHAN 5 (ban v7) - Bo dieu khien so: MOI KHAU roi rac hoa bang Tustin s = 2/Ts (z-1)/(z+1).
   PI ap, PR dong, SOGI, PI PLL, NCO. Khop simulation/params_sim.m, dsp_par.m, dsp_isr.m.
   In he so sai phan, he so da chuan hoa (Digital PE tr. 45-46) va kiem tra on dinh mien z.
   Ket qua: digital_tustin_output.txt, figures/fig5_current_loop_z.png
"""
import os
import numpy as np
from scipy import signal
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from params import *  # noqa: F401,F403

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
plt.rcParams.update({"font.family": "Arial", "font.size": 10, "savefig.dpi": 160})
I_b, U_b, Udc_b, F_b = 20.0, 450.0, 500.0, 100.0
TBPRD = 100e6 / (2 * fs)
K = 2 / Ts
zeta_p, wn_p = 0.71, 2 * np.pi * 20.0
Kp_p, Ki_p = 2 * zeta_p * wn_p, wn_p**2


def tustin(num, den):
    b, a = signal.bilinear(num, den, fs=1 / Ts)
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


def fr_s(tf, s):
    return np.polyval(tf[0], s) / np.polyval(tf[1], s)


def fr_z(tf, w):
    z = np.exp(1j * w * Ts)
    return np.polyval(tf[0], z) / np.polyval(tf[1], z)


def margins(Lw, w):
    mag = np.abs(Lw); ph = np.unwrap(np.angle(Lw)) / deg
    k = np.where(np.diff(np.sign(mag - 1)) != 0)[0][-1]
    wc = np.interp(1, [mag[k + 1], mag[k]], [w[k + 1], w[k]])
    pm = 180 + np.interp(wc, w, ph)
    j = np.where((np.diff(np.sign(ph + 180)) != 0) & (w[:-1] > wc))[0]
    gm = -20 * np.log10(mag[j[0]]) if len(j) else np.inf
    return wc / 2 / np.pi, pm, gm


def f(v, n=7):
    return ", ".join(f"{x:.{n}g}" for x in v)


out = []
def p(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)


p("=" * 76)
p(f"PHAN 5 - DIEU KHIEN SO, TUSTIN s = (2/Ts)(z-1)/(z+1), Ts = {Ts*1e6:.0f} us, K = 2/Ts = {K:.0f}")
p("=" * 76)
p("Dieu kien Bang 3.1 (Tustin can f_s/f > 10):")
for lab, fr in [("vong dong f_c", fc_i), ("PR / SOGI f_1", f_n), ("PLL f_n", 20.0), ("vong ap f_n", fn_v)]:
    p(f"  {lab:14s}: f = {fr:7.1f} Hz -> f_s/f = {fs/fr:6.0f}")

# 1. PI ap
p(f"\n1. PI ap: Kp = {Kp_v:.4f} A/V, Ki = {Ki_v:.4f} A/(V s)  (xi = {xi_v}, fn = {fn_v} Hz)")
q0, q1 = Kp_v + Ki_v * Ts / 2, -(Kp_v - Ki_v * Ts / 2)
PI_z = (np.array([q0, q1]), np.array([1.0, -1.0]))
p(f"   I*(k) = I*(k-1) + {q0:.7f} e(k) {q1:+.7f} e(k-1)   (gioi han 0..20 A, luu gia tri da gioi han)")

# 2. PR
PR_c = ([Kp_i, 2 * wrc * Kp_i + Kr_i, Kp_i * w0**2], [1.0, 2 * wrc, w0**2])
PR_z = tustin(*PR_c)
RES_z = tustin([Kr_i, 0.0], [1.0, 2 * wrc, w0**2])
p(f"\n2. PR: Kp = {Kp_i:.3f}, Kr = {Kr_i:.1f} (= 2 K_ir w_PRc, K_ir = {Kr_i/(2*wrc):.1f}), w_rc = pi")
p(f"   Khau cong huong: b = [{f(RES_z[0])}], a = [{f(RES_z[1])}]")
p(f"   Ca PR          : b = [{f(PR_z[0])}], a = [{f(PR_z[1])}]")
r = np.roots(PR_z[1]); fpk = np.angle(r[0]) / Ts / 2 / np.pi
p(f"   Cuc: |z| = {abs(r[0]):.7f}, tan so cong huong so = {abs(fpk):.4f} Hz (warping {abs(fpk)-50:+.4f} Hz)")
wg = 2 * np.pi * np.linspace(49, 51, 20001)
hz = fr_z(PR_z, wg); hc = fr_s(PR_c, 1j * wg)
p(f"   |C| tai 50 Hz: so {abs(fr_z(PR_z, np.array([w0]))[0]):.1f}, lien tuc {abs(fr_s(PR_c, 1j*w0)):.1f}; "
  f"dinh so tai {wg[np.argmax(abs(hz))]/2/np.pi:.4f} Hz")

# 3. SOGI
SD_c = ([k_sogi * w0, 0.0], [1.0, k_sogi * w0, w0**2]); SQ_c = ([k_sogi * w0**2], [1.0, k_sogi * w0, w0**2])
SD_z, SQ_z = tustin(*SD_c), tustin(*SQ_c)
p(f"\n3. SOGI (k = {k_sogi:.4f}): D(z) b = [{f(SD_z[0])}], a = [{f(SD_z[1])}]")
p(f"                    Q(z) b = [{f(SQ_z[0])}]")
hd, hq = fr_z(SD_z, np.array([w0]))[0], fr_z(SQ_z, np.array([w0]))[0]
p(f"   Tai 50 Hz: D = {abs(hd):.5f} /{np.angle(hd)/deg:+.4f} deg, Q = {abs(hq):.5f} /{np.angle(hq)/deg:+.4f} deg")

# 4. PLL
PIp_z = (np.array([Kp_p + Ki_p * Ts / 2, -(Kp_p - Ki_p * Ts / 2)]), np.array([1.0, -1.0]))
NCO_z = (np.array([Ts / 2, Ts / 2]), np.array([1.0, -1.0]))
p(f"\n4. PLL: Kp = {Kp_p:.2f}, Ki = {Ki_p:.1f};  PI Tustin + NCO theta(k) = theta(k-1) + Ts/2 (w(k) + w(k-1))")

# 5. Chuan hoa
p("\n5. HE SO DA CHUAN HOA (heso = K * IN_max / OUT_max)")
p(f"   PI ap : heso_P = Kp Udc_b/I_b = {Kp_v*Udc_b/I_b:.4f}; heso_I = Ki Ts Udc_b/I_b = {Ki_v*Ts*Udc_b/I_b:.4e} (dung heso_I/2 (e_k + e_k-1))")
p(f"   PR    : b = [{f(np.array(PR_z[0])*I_b/U_b)}] (nhan I_b/U_b), a giu nguyen")
p(f"   PLL   : heso_P = Kp/(2 pi F_b) = {Kp_p/(2*np.pi*F_b):.4f}; heso_I = Ki Ts/(2 pi F_b) = {Ki_p*Ts/(2*np.pi*F_b):.4e}")
p(f"   Khoi chia: m = u_s,pu (U_b/Udc_b) / u_dc,pu, U_b/Udc_b = {U_b/Udc_b:.2f};  TBPRD = {TBPRD:.0f}")

# 6. On dinh mien z
p("\n6. ON DINH MIEN z (doi tuong ZOH - mo hinh chinh xac cua doi tuong co mau, tre tinh toan z^-1)")
Giv_Z = c2d_zoh([1.0], [L, rL]); DELAY = (np.array([1.0]), np.array([1.0, 0.0]))
w_lo = 2 * np.pi * np.logspace(-1, np.log10(fs / 2) - 1e-4, 300000)
w_c = 2 * np.pi * np.logspace(-1, 5, 300000)
Li_c = fr_s(PR_c, 1j * w_c) / (1j * w_c * L + rL) * np.exp(-1j * w_c * Td)
Lol = zmul(PR_z, Giv_Z, DELAY); Li_z = fr_z(Lol, w_lo)
for lab, Lw, ww in [("Vong dong lien tuc, tre 1,5Ts", Li_c, w_c), ("Vong dong so (PR Tustin)", Li_z, w_lo)]:
    fc, pm, gm = margins(Lw, ww); p(f"   {lab:32s}: fc = {fc:7.1f} Hz, PM = {pm:5.1f} deg, GM = {gm:5.1f} dB")
char_i = np.polyadd(Lol[1], Lol[0]); poles = np.roots(char_i)
p(f"   Cuc kin vong dong: {np.array2string(poles, precision=5)}; max|z| = {np.max(np.abs(poles)):.5f}")
Ti_z = (Lol[0], char_i)
for lab, R_ in [("Vong ap so, 100% tai", R_load), ("Vong ap so, 50% tai", 2 * R_load), ("Vong ap so, P = const", None)]:
    pl = ([Kv], [1.0, 0.0]) if R_ is None else ([me * R_ / 4], [R_ * C / 2, 1.0])
    fc, pm, gm = margins(fr_z(zmul(PI_z, Ti_z, c2d_zoh(*pl)), w_lo), w_lo)
    p(f"   {lab:32s}: fc = {fc:7.2f} Hz, PM = {pm:5.1f} deg, GM = {gm:5.1f} dB")
for lab, Lw in [("PLL lien tuc", fr_s(([Kp_p, Ki_p], [1.0, 0.0, 0.0]), 1j * w_lo)),
                ("PLL so (PI + NCO Tustin, tre z^-1)", fr_z(zmul(PIp_z, NCO_z, DELAY), w_lo))]:
    fc, pm, gm = margins(Lw, w_lo); p(f"   {lab:32s}: fc = {fc:7.2f} Hz, PM = {pm:5.1f} deg")

open(os.path.join(HERE, "digital_tustin_output.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")

# Hinh: Bode vong dong lien tuc (tre 1,5Ts) va so (Tustin)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.5, 5.8), sharex=True)
for Lw, ww, lab, kw in [(Li_c, w_c, r"Liên tục, trễ $1{,}5T_s$", dict(color="C0")),
                        (Li_z, w_lo, "Số: PR Tustin · ZOH · $z^{-1}$", dict(color="C3", ls="--"))]:
    k = ww / 2 / np.pi >= 10
    a1.semilogx(ww[k] / 2 / np.pi, 20 * np.log10(abs(Lw[k])), label=lab, **kw)
    a2.semilogx(ww[k] / 2 / np.pi, np.unwrap(np.angle(Lw[k])) / deg, label=lab, **kw)
a1.axhline(0, color="k", lw=0.8); a2.axhline(-180, color="k", lw=0.8)
a1.set_ylim(-40, 80); a2.set_ylim(-360, 0); a2.set_xlim(10, fs / 2)
a1.set_ylabel("Biên độ (dB)"); a2.set_ylabel("Pha (độ)"); a2.set_xlabel("Tần số (Hz)")
a1.set_title("Vòng dòng điện: liên tục và số (Tustin)"); a1.legend(fontsize=8); a1.grid(alpha=.3); a2.grid(alpha=.3)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig5_current_loop_z.png"))
