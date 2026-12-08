# -*- coding: utf-8 -*-
"""Cau truc dieu khien so (slide 25): cung kieu hinh slide 7 (cam bien ap e_n, u_dc; cam bien dong i_s truoc L_g;
nut cong tron, khau nhan vuong), them ky hieu ADC tren 3 duong do, ePWM 20 kHz / TBPRD = 2500
va hai chu ky trich mau Ts = 50 us, Tv = 1 ms."""
import os
import matplotlib
matplotlib.rcParams['mathtext.fontset'] = 'stix'
import schemdraw
import schemdraw.elements as elm
import schemdraw.flow as flow
import ctrl_parts as cp

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
schemdraw.config(fontsize=19, font='Times New Roman', lw=1.5)
FS = 17
BLUE = '#1f4e9c'
GREEN = '#2e7d32'


def box(d, xc, yc, w, h, text, fs=FS, color='black'):
    return d.add(flow.Box(w=w, h=h).at((xc - w/2, yc)).anchor('W').label(text, fontsize=fs).color(color))


def arr(d, p, q, label=None, loc='top', ofst=0.1):
    a = elm.Arrow().at(p).to(q)
    if label:
        a = a.label(label, loc=loc, ofst=ofst)
    return d.add(a)


def rect(d, x0, y0, x1, y1, color, ls='--', lw=1.6):
    for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        d.add(elm.Line().at(p).to(q).linestyle(ls).color(color).linewidth(lw))


def text(d, x, y, s, fs=FS, color='black', ha='left'):
    d.add(elm.Label().at((x, y)).label(s, fontsize=fs, color=color, halign=ha))


def sign(d, x, y):
    d.add(elm.Label().at((x, y)).label('−', fontsize=FS + 4))


with schemdraw.Drawing(show=False) as d:
    c = cp.power_with_sensors(d)
    ya, ylow, ybot = c['ya'], c['ylow'], c['ybot']
    yc = -4.3                     # hang khoi dieu khien
    ytop = 1.2                    # canh tren khung DSP
    yadc = 0.85                   # dinh ky hieu ADC

    # --- vong ap (Tv) ---
    d.add(elm.Line().at((-5.9, yc)).to((-4.45, yc)).label('$u_{dc}^*$', loc='top', ofst=0.15))
    sv = cp.put(d, cp.SumX(), (-4.45, yc), 'W')
    d.add(elm.Arrow().at((-4.6, yc)).to(sv.W))
    b_pi = box(d, -1.6, yc, 3.0, 1.4, 'PI điện áp')
    arr(d, sv.E, b_pi.W)
    mx = cp.put(d, cp.MultBox(), (1.15, yc), 'W')
    arr(d, b_pi.E, mx.W, '$I_m^*$')
    # --- vong dong (Ts) ---
    si = cp.put(d, cp.SumX(), (3.2, yc), 'W')
    arr(d, mx.E, si.W, '$i_s^*$')
    b_pr = box(d, 6.75, yc, 4.1, 1.4, 'PR dòng + khử hài')
    arr(d, si.E, b_pr.W)
    b_dv = box(d, 10.05, yc, 1.1, 1.2, '÷')
    arr(d, b_pr.E, b_dv.W, '$u_s^*$')
    b_pwm = box(d, 13.45, yc, 4.0, 1.9, 'ePWM1, ePWM2\n20 kHz, đếm lên–xuống\nTBPRD = 2500', fs=14, color=BLUE)
    arr(d, b_dv.E, b_pwm.W, '$m$')
    cp.put(d, cp.HollowUp(length=ybot - 0.12 - b_pwm.N[1]), b_pwm.N, 'S')
    text(d, b_pwm.N[0] + 0.45, (b_pwm.N[1] + ytop) / 2 + 0.3, '$S_1–S_4$', fs=FS + 2)

    # --- ky hieu ADC tren 3 duong do ---
    xe = -3.1
    xi = c['i_out'][0]
    uo = c['u_out']
    xu = uo[0] + 0.6
    a_e = cp.put(d, cp.ADC(color=BLUE, fs=15), (xe, yadc), 'N')
    a_i = cp.put(d, cp.ADC(color=BLUE, fs=15), (xi, yadc), 'N')
    a_u = cp.put(d, cp.ADC(color=BLUE, fs=15), (xu, yadc), 'N')

    # e_n: cam bien -> ADC -> SOGI-PLL -> sin
    eo = c['e_out']
    cp.line(d, eo, (xe, eo[1]))
    arr(d, (xe, eo[1]), a_e.N, '$e_n$', loc='bottom', ofst=0.15)
    b_pll = box(d, xe, -1.35, 2.6, 1.0, 'SOGI-PLL')
    arr(d, a_e.S, b_pll.N)
    cp.line(d, b_pll.S, (xe, -2.45), (mx.N[0], -2.45))
    arr(d, (mx.N[0], -2.45), mx.N)
    text(d, mx.N[0] - 0.2, -2.0, r'$\sin\hat\theta$', fs=FS + 2, ha='right')

    # i_s: cam bien (truoc L_g) -> nhay qua day ve -> ADC -> nut cong
    cp.vline_hop(d, xi, ya, ylow - 0.5, ylow)
    arr(d, (xi, ylow - 0.5), a_i.N)
    text(d, xi + 0.2, ylow - 0.2, '$i_s$', fs=FS + 2)
    cp.line(d, a_i.S, (xi, -0.6), (si.N[0], -0.6))
    arr(d, (si.N[0], -0.6), si.N)
    sign(d, si.N[0] + 0.55, yc + 0.65)

    # u_dc: cam bien -> ADC -> nut cong ap va khoi chia
    yu = yc - 2.0
    cp.line(d, uo, (xu, uo[1]), (xu, ylow - 0.5))
    arr(d, (xu, ylow - 0.5), a_u.N)
    text(d, xu + 0.15, (uo[1] + ytop) / 2, '$u_{dc}$')
    cp.line(d, a_u.S, (xu, yu), (sv.S[0], yu))
    arr(d, (sv.S[0], yu), sv.S)
    sign(d, sv.S[0] - 0.55, yc - 0.65)
    d.add(elm.Dot().at((b_dv.S[0], yu)))
    arr(d, (b_dv.S[0], yu), b_dv.S, '$u_{dc}$', loc='bottom', ofst=0.1)

    # --- khung DSP va hai mien toc do ---
    x0, x1, y0 = -6.4, xu + 1.2, yu - 1.45
    rect(d, x0, y0, x1, ytop, BLUE, lw=2.0)
    text(d, 6.0, ytop - 0.45, 'DSP TMS320F28379D', fs=18, color=BLUE)
    text(d, 6.0, ytop - 1.15, '3 kênh ADC 12 bit (mã 0–4095)', fs=15, color=BLUE)
    text(d, x0 + 0.25, y0 + 0.5, 'Ngắt ADC mỗi $T_s$ = 50 µs (ePWM phát SOC tại CTR = 0): đọc ADC, SOGI-PLL, PR + khử hài, chia $u_{dc}$, ghi CMPA',
         fs=15, color=BLUE)
    rect(d, -4.85, yc - 1.25, 0.35, yc + 1.5, GREEN, lw=1.8)
    text(d, -4.7, yc + 1.15, 'Vòng áp: $T_v$ = 1 ms = 20$T_s$', fs=14, color=GREEN)

    d.save(os.path.join(FIG, "fig5_dsp_structure_lcl.png"), dpi=200)
print("OK")
