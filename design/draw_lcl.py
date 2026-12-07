# -*- coding: utf-8 -*-
"""Ve so do bo loc LCL giua luoi va cau H (dung cho slide tinh toan LCL)."""
import os
import matplotlib
matplotlib.rcParams['mathtext.fontset'] = 'stix'
import schemdraw
import schemdraw.elements as elm

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
schemdraw.config(fontsize=17, font='Times New Roman', lw=1.6)

with schemdraw.Drawing(show=False) as d:
    d.config(unit=2.0)
    y0, y1 = 0.0, 3.6
    d.add(elm.SourceSin().at((0, y0)).up().toy(y1).label("$e_n$", loc="bottom", ofst=0.25))
    d.add(elm.Line().right(0.5))
    d.add(elm.Inductor2(loops=3).right(2.0).label("$L_g,\\ r_{Lg}$", loc="top"))
    d.add(elm.Line().right(0.8).label("$i_s$ →", loc="top", ofst=0.05))
    nd = d.add(elm.Dot())
    d.add(elm.Line().right(0.4))
    d.add(elm.Inductor2(loops=3).right(2.0).label("$L_i,\\ r_{Li}$", loc="top"))
    d.add(elm.Line().right(0.9).label("$i_i$ →", loc="top", ofst=0.05))
    xb = d.here[0]
    # khoi cau H (4 doan thang)
    w, yl, yh = 2.4, y0 - 0.5, y1 + 0.5
    for a, b in [((xb, yl), (xb + w, yl)), ((xb + w, yl), (xb + w, yh)),
                 ((xb + w, yh), (xb, yh)), ((xb, yh), (xb, yl))]:
        d.add(elm.Line().at(a).to(b))
    d.add(elm.Label().at((xb + w/2, (y0 + y1)/2 + 0.45)).label("Cầu H"))
    d.add(elm.Label().at((xb + w/2, (y0 + y1)/2 - 0.45)).label("$u_s = m\\,u_{dc}$"))
    # nhanh tu: Cf noi tiep Rd
    d.add(elm.Capacitor().at(nd.center).down().length(1.8).label("$C_f$", loc="bottom", ofst=0.15))
    d.add(elm.ResistorIEC().down().toy(y0).label("$R_d$", loc="bottom", ofst=0.15))
    d.add(elm.Dot())
    d.add(elm.Line().at((0, y0)).to((xb, y0)))
    d.save(os.path.join(FIG, "fig_lcl_filter.png"), dpi=220, transparent=False)
print("OK")
