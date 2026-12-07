# -*- coding: utf-8 -*-
"""Cau truc dieu khien so (theo nhan xet GV): so do dieu khien slide 8 + cau H, danh dau ngoai vi DSP
(ADC 12 bit, ePWM 20 kHz / TBPRD = 2500) va hai chu ky trich mau T_s = 50 us, T_v = 1 ms."""
import os
import matplotlib
matplotlib.rcParams['mathtext.fontset'] = 'stix'
import schemdraw
import schemdraw.elements as elm
import schemdraw.dsp as dsp
import schemdraw.flow as flow
import draw_power_lcl as pc

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
schemdraw.config(fontsize=19, font='Times New Roman', lw=1.5)
FS = 17
BLUE = '#1f4e9c'
GREEN = '#2e7d32'


def box(d, xc, yc, w, h, text, fs=FS, color='black', fill=None):
    b = flow.Box(w=w, h=h).at((xc - w/2, yc)).anchor('W').label(text, fontsize=fs).color(color)
    if fill:
        b = b.fill(fill)
    return d.add(b)


def arr(d, p, q, label=None, loc='top', ofst=0.1):
    a = elm.Arrow().at(p).to(q)
    if label:
        a = a.label(label, loc=loc, ofst=ofst)
    return d.add(a)


def line(d, *pts):
    for p, q in zip(pts[:-1], pts[1:]):
        d.add(elm.Line().at(p).to(q))


def rect(d, x0, y0, x1, y1, color, ls='--', lw=1.6):
    for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        d.add(elm.Line().at(p).to(q).linestyle(ls).color(color).linewidth(lw))


def text(d, x, y, s, fs=FS, color='black', ha='left'):
    d.add(elm.Label().at((x, y)).label(s, fontsize=fs, color=color, halign=ha))


with schemdraw.Drawing(show=False) as d:
    c = pc.build(d)
    H, ya, ylow, ybot, xr = c['H'], c['ya'], c['ylow'], c['ybot'], c['xr']
    yc = -4.3                     # hang khoi dieu khien
    yadc = 0.4                    # hang ADC
    ytop = 1.35                   # canh tren khung DSP

    # --- vong ap (T_v) ---
    d.add(elm.Line().at((-5.9, yc)).to((-4.3, yc)).label('$u_{dc}^*$', loc='top', ofst=0.15))
    d.add(elm.Arrow().at((-4.4, yc)).to((-4.25, yc)))
    sv = d.add(dsp.Sum().at((-4.25, yc)).anchor('W'))
    b_pi = box(d, -1.45, yc, 3.0, 1.4, 'PI điện áp')
    arr(d, sv.E, b_pi.W)
    mx = d.add(dsp.Mixer().at((1.45, yc)).anchor('W'))
    arr(d, b_pi.E, mx.W, '$I_m^*$')
    # --- vong dong (T_s) ---
    si = d.add(dsp.Sum().at((3.55, yc)).anchor('W'))
    arr(d, mx.E, si.W, '$i_s^*$')
    b_pr = box(d, 6.95, yc, 4.1, 1.4, 'PR dòng + khử hài')
    arr(d, si.E, b_pr.W)
    b_dv = box(d, 10.2, yc, 1.1, 1.2, '÷')
    arr(d, b_pr.E, b_dv.W, '$u_s^*$')
    b_pwm = box(d, 13.55, yc, 4.0, 1.9, 'ePWM1, ePWM2\n20 kHz, đếm lên–xuống\nTBPRD = 2500', fs=14, color=BLUE)
    arr(d, b_dv.E, b_pwm.W, '$m$')
    arr(d, b_pwm.N, (b_pwm.N[0], ybot - 0.12), '$S_1–S_4$', loc='bottom', ofst=0.15)

    # --- ADC 12 bit tren 3 duong do ---
    wa, ha = 2.2, 1.05
    xe, xi, xu = -2.6, 2.6, xr + 1.3
    ADC = 'ADC 12 bit\n0–4095'
    a_e = box(d, xe, yadc, wa, ha, ADC, fs=14, color=BLUE)
    a_i = box(d, xi, yadc, wa, ha, ADC, fs=14, color=BLUE)
    a_u = box(d, xu, yadc, wa, ha, ADC, fs=14, color=BLUE)

    # e_n -> ADC -> SOGI-PLL -> sin
    d.add(elm.Dot().at((0, ya)))
    line(d, (0, ya), (xe, ya))
    arr(d, (xe, ya), a_e.N, '$e_n$', loc='bottom', ofst=0.15)
    b_pll = box(d, xe, -1.35, 2.6, 1.0, 'SOGI-PLL')
    arr(d, a_e.S, b_pll.N)
    line(d, b_pll.S, (xe, -2.45))
    d.add(elm.Line().at((xe, -2.45)).to((mx.N[0], -2.45)).label(r'$\sin\hat\theta$', loc='top', ofst=0.1))
    arr(d, (mx.N[0], -2.45), mx.N)

    # i_s = dong phia luoi (qua L_g, truoc nut C_f) -> cam bien dong (vong tron om day) -> ADC -> bo cong
    # (khop mo hinh Simulink: luoi -> 'i_s meas' -> L_g -> nut C_f -> L_i)
    rs = 0.2
    d.add(flow.Circle(r=rs).at((xi, ya)).anchor('center').color(BLUE))
    arr(d, (xi, ya - rs), a_i.N)
    text(d, xi - 0.75, yadc + 0.95, '$i_s$', fs=FS + 2)
    line(d, a_i.S, (xi, -0.6), (si.N[0], -0.6))
    arr(d, (si.N[0], -0.6), si.N)
    d.add(elm.Label().at((si.N[0] + 0.45, yc + 0.7)).label('−', fontsize=FS + 4))

    # u_dc -> ADC -> PI va khoi chia
    yu = yc - 2.0
    d.add(elm.Line().at((xr, H)).to((xu, H)))
    d.add(elm.Dot().at((xr, H)))
    arr(d, (xu, H), a_u.N, '$u_{dc}$', loc='bottom', ofst=0.15)
    line(d, a_u.S, (xu, yu), (sv.S[0], yu))
    arr(d, (sv.S[0], yu), sv.S)
    d.add(elm.Label().at((sv.S[0] - 0.5, yc - 0.7)).label('−', fontsize=FS + 4))
    d.add(elm.Dot().at((b_dv.S[0], yu)))
    arr(d, (b_dv.S[0], yu), b_dv.S)

    # --- khung DSP va hai mien toc do ---
    x0, x1, y0 = -6.4, xu + 1.2, yu - 1.45
    rect(d, x0, y0, x1, ytop, BLUE, lw=2.0)
    text(d, 4.2, ytop - 0.45, 'DSP TMS320F28379D', fs=17, color=BLUE)
    text(d, x0 + 0.25, y0 + 0.5, 'Ngắt ADC mỗi $T_s$ = 50 µs (ePWM phát SOC tại CTR = 0): đọc ADC, SOGI-PLL, PR + khử hài, chia $u_{dc}$, ghi CMPA',
         fs=15, color=BLUE)
    rect(d, -4.75, yc - 1.25, 0.45, yc + 1.5, GREEN, lw=1.8)
    text(d, -4.6, yc + 1.15, 'Vòng áp: $T_v$ = 1 ms = 20$T_s$', fs=14, color=GREEN)

    d.save(os.path.join(FIG, "fig5_dsp_structure_lcl.png"), dpi=200)
print("OK")
