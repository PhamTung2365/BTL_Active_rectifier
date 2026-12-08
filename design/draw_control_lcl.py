# -*- coding: utf-8 -*-
"""So do cau truc dieu khien hai mach vong voi mach luc LCL - slide 7.
Theo kieu hinh cu: cam bien ap e_n, u_dc; cam bien dong i_s truoc L_g (khop mo hinh Simulink);
nut cong tron (x), khau nhan vuong, mui ten rong S1-S4."""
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


def box(d, xc, yc, w, h, text, fs=FS):
    return d.add(flow.Box(w=w, h=h).at((xc - w/2, yc)).anchor('W').label(text, fontsize=fs))


def arr(d, p, q, label=None, loc='top', ofst=0.1):
    a = elm.Arrow().at(p).to(q)
    if label:
        a = a.label(label, loc=loc, ofst=ofst)
    return d.add(a)


def sign(d, x, y):
    d.add(elm.Label().at((x, y)).label('−', fontsize=FS + 4))


with schemdraw.Drawing(show=False) as d:
    c = cp.power_with_sensors(d)
    ya, ylow, ybot = c['ya'], c['ylow'], c['ybot']
    yc = -3.4

    # --- hang dieu khien ---
    d.add(elm.Line().at((-6.0, yc)).to((-4.6, yc)).label('$u_{dc}^*$', loc='top', ofst=0.15))
    sv = cp.put(d, cp.SumX(), (-4.6, yc), 'W')
    d.add(elm.Arrow().at((-4.8, yc)).to(sv.W))
    b_pi = box(d, -2.05, yc, 3.0, 1.4, 'ĐC điện áp PI')
    arr(d, sv.E, b_pi.W)
    mx = cp.put(d, cp.MultBox(), (0.25, yc), 'W')
    arr(d, b_pi.E, mx.W, '$I_m^*$')
    si = cp.put(d, cp.SumX(), (2.05, yc), 'W')
    arr(d, mx.E, si.W, '$i_s^*$')
    b_pr = box(d, 5.35, yc, 4.1, 1.4, 'PR dòng + khử hài')
    arr(d, si.E, b_pr.W)
    b_dv = box(d, 8.65, yc, 1.1, 1.2, '÷')
    arr(d, b_pr.E, b_dv.W, '$u_s^*$')
    b_pwm = box(d, 10.95, yc, 1.9, 1.3, 'PWM')
    arr(d, b_dv.E, b_pwm.W, '$m$')
    cp.put(d, cp.HollowUp(length=ybot - 0.12 - b_pwm.N[1]), b_pwm.N, 'S')
    d.add(elm.Label().at((b_pwm.N[0] + 0.45, (b_pwm.N[1] + ybot) / 2)).label('$S_1–S_4$', fontsize=FS + 2, halign='left'))

    # --- e_n -> SOGI-PLL -> sin(theta) ---
    xe = -3.1
    eo = c['e_out']
    cp.line(d, eo, (xe, eo[1]))
    b_pll = box(d, xe, 0.45, 2.6, 1.0, 'SOGI-PLL')
    arr(d, (xe, eo[1]), b_pll.N, '$e_n$', loc='bottom', ofst=0.15)
    cp.line(d, b_pll.S, (xe, -1.45), (mx.N[0], -1.45))
    arr(d, (mx.N[0], -1.45), mx.N, r'$\sin\hat\theta$', loc='bottom', ofst=0.1)

    # --- i_s: tu cam bien xuong nut cong (nhay qua day ve) ---
    xi = c['i_out'][0]
    yi = 0.35
    cp.vline_hop(d, xi, ya, yi, ylow)
    cp.line(d, (xi, yi), (si.N[0], yi))
    arr(d, (si.N[0], yi), si.N, '$i_s$', loc='bottom', ofst=0.1)
    sign(d, si.N[0] + 0.55, yc + 0.65)

    # --- u_dc: tu cam bien ve nut cong ap va khoi chia ---
    uo = c['u_out']
    xu, yu = uo[0] + 0.6, yc - 2.0
    cp.line(d, uo, (xu, uo[1]), (xu, yu), (sv.S[0], yu))
    d.add(elm.Label().at((xu + 0.15, (uo[1] + yu) / 2)).label('$u_{dc}$', halign='left'))
    arr(d, (sv.S[0], yu), sv.S, '$u_{dc}$', loc='bottom', ofst=0.1)
    sign(d, sv.S[0] - 0.55, yc - 0.65)
    d.add(elm.Dot().at((b_dv.S[0], yu)))
    arr(d, (b_dv.S[0], yu), b_dv.S, '$u_{dc}$', loc='bottom', ofst=0.1)

    d.save(os.path.join(FIG, "fig_control_structure_lcl.png"), dpi=200)
print("OK")
