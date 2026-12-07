# -*- coding: utf-8 -*-
"""So do cau truc dieu khien hai mach vong voi mach luc LCL (thay hinh draw.io cu dung loc L) - slide 8."""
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


def box(d, xc, yc, w, h, text):
    return d.add(flow.Box(w=w, h=h).at((xc - w/2, yc)).anchor('W').label(text, fontsize=FS))


def arr(d, p, q, label=None, loc='top', ofst=0.1):
    a = elm.Arrow().at(p).to(q)
    if label:
        a = a.label(label, loc=loc, ofst=ofst)
    return d.add(a)


def line(d, *pts):
    for p, q in zip(pts[:-1], pts[1:]):
        d.add(elm.Line().at(p).to(q))


with schemdraw.Drawing(show=False) as d:
    c = pc.build(d)
    H, ya, ylow, ybot, xr = c['H'], c['ya'], c['ylow'], c['ybot'], c['xr']
    yc = -3.4                     # hang khoi dieu khien
    r = 0.35                      # ban kinh nut cong / nhan

    # --- vong ap ---
    d.add(elm.Line().at((-5.6, yc)).to((-3.4 - r, yc)).label('$u_{dc}^*$', loc='top', ofst=0.15))
    d.add(elm.Arrow().at((-3.6 - r, yc)).to((-3.4 - r, yc)))
    sv = d.add(dsp.SumSigma().at((-3.4, yc)).anchor('center')) if False else d.add(dsp.Sum().at((-3.4 - r, yc)).anchor('W'))
    b_pi = box(d, -0.85, yc, 3.2, 1.4, 'ĐC điện áp PI')
    arr(d, sv.E, b_pi.W)
    mx = d.add(dsp.Mixer().at((2.05, yc)).anchor('W'))
    arr(d, b_pi.E, mx.W, '$I_m^*$')
    # --- vong dong ---
    si = d.add(dsp.Sum().at((3.75, yc)).anchor('W'))
    arr(d, mx.E, si.W, '$i_s^*$')
    b_pr = box(d, 7.15, yc, 4.1, 1.4, 'PR dòng + khử hài')
    arr(d, si.E, b_pr.W)
    b_dv = box(d, 10.4, yc, 1.1, 1.2, '÷')
    arr(d, b_pr.E, b_dv.W, '$u_s^*$')
    b_pwm = box(d, 12.55, yc, 1.9, 1.3, 'PWM')
    arr(d, b_dv.E, b_pwm.W, '$m$')
    arr(d, b_pwm.N, (b_pwm.N[0], ybot - 0.12), '$S_1–S_4$', loc='bottom', ofst=0.15)

    # --- SOGI-PLL: do e_n tai dau luoi ---
    d.add(elm.Dot().at((0, ya)))
    b_pll = box(d, -2.6, 0.2, 2.6, 1.1, 'SOGI-PLL')
    line(d, (0, ya), (-2.6, ya))
    arr(d, (-2.6, ya), b_pll.N, '$e_n$', loc='bottom', ofst=0.15)
    line(d, b_pll.S, (-2.6, -1.4), (mx.N[0], -1.4))
    arr(d, (mx.N[0], -1.4), mx.N, '$\\sin\\hat\\theta$', loc='bottom', ofst=0.1)

    # --- phan hoi dong luoi i_s: cam bien dong (vong tron om day) tren doan L_g, truoc nut C_f ---
    # (khop mo hinh Simulink: luoi -> 'i_s meas' -> L_g -> nut C_f -> L_i; giong hinh slide 25)
    xi, rs = 2.6, 0.2
    d.add(flow.Circle(r=rs).at((xi, ya)).anchor('center').color('#1f4e9c'))
    line(d, (xi, ya - rs), (xi, 0.5), (si.N[0], 0.5))
    arr(d, (si.N[0], 0.5), si.N, '$i_s$', loc='bottom', ofst=0.1)
    d.add(elm.Label().at((si.N[0] + 0.5, yc + 0.7)).label('−', fontsize=FS + 4))

    # --- phan hoi u_dc ---
    xu = xr + 1.3
    yu = yc - 2.0
    d.add(elm.Line().at((xr, H)).to((xu, H)))
    d.add(elm.Dot().at((xr, H)))
    line(d, (xu, H), (xu, yu), (sv.S[0], yu))
    arr(d, (sv.S[0], yu), sv.S, '$u_{dc}$', loc='bottom', ofst=0.1)
    d.add(elm.Label().at((sv.S[0] - 0.5, yc - 0.7)).label('−', fontsize=FS + 4))
    d.add(elm.Dot().at((b_dv.S[0], yu)))
    arr(d, (b_dv.S[0], yu), b_dv.S, '$u_{dc}$', loc='bottom', ofst=0.1)

    d.save(os.path.join(FIG, "fig_control_structure_lcl.png"), dpi=200)
print("OK")
