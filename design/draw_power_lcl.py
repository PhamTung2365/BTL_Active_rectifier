# -*- coding: utf-8 -*-
"""So do mach luc chinh luu tich cuc voi bo loc LCL va tai nguon dong i_t (thay hinh draw.io cu dung loc L)."""
import os
import matplotlib
matplotlib.rcParams['mathtext.fontset'] = 'stix'
import schemdraw
import schemdraw.elements as elm

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
schemdraw.config(fontsize=22, font="Times New Roman", lw=1.6)


def switch(d, name, at):
    """IGBT + diode nguoc, collector o tren. Tra ve (collector, emitter)."""
    q = d.add(elm.IgbtN(anchor="collector").at(at).theta(0).label(name, loc="left", ofst=0.1))
    top, bot = q.collector, q.emitter
    d.add(elm.Line().at(top).right(0.9))
    d.add(elm.Diode().down().toy(bot).reverse())
    d.add(elm.Line().left(0.9).to(bot))
    return top, bot


def build(d, lead=0.4, is_label=True):
    """lead: doan day tu nguon toi L_g (dai hon khi can dat cam bien dong o day)."""
    d.config(unit=2.0)
    H = 8.0                      # thanh cai DC+
    xa, xb = 8.6, 12.6           # nhanh S1-S4, nhanh S3-S2
    gap = 2.4
    s1t, s1b = switch(d, "$S_1$", (xa, H))
    s4t, s4b = switch(d, "$S_4$", (xa, s1b[1] - gap))
    s3t, s3b = switch(d, "$S_3$", (xb, H))
    s2t, s2b = switch(d, "$S_2$", (xb, s3b[1] - gap))
    ybot = s4b[1]
    ya = s1b[1] - 0.8            # diem giua nhanh A
    yb = s1b[1] - 1.6            # diem giua nhanh B
    d.add(elm.Line().at(s1b).to(s4t))
    d.add(elm.Line().at(s3b).to(s2t))

    # thanh cai DC, tu C_dc, tai nguon dong i_t
    xc, xr = 15.4, 18.4
    d.add(elm.Line().at((xa, H)).to((xr, H)))
    d.add(elm.Line().at((xa, ybot)).to((xr, ybot)))
    for x_ in (xb, xc):
        d.add(elm.Dot().at((x_, H))); d.add(elm.Dot().at((x_, ybot)))
    d.add(elm.Capacitor().at((xc, H)).toy(ybot).down().label("$C_{dc}$", loc="top", ofst=0.3))
    d.add(elm.Gap().at((xc + 1.5, H - 0.4)).toy(ybot + 0.4).down().label(["+", "$u_{dc}$", "−"]))
    d.add(elm.SourceI().at((xr, H)).toy(ybot).down().label("$i_t$", loc="bottom", ofst=0.3))

    # nhanh AC: nguon -> Lg -> nut loc (Cf + Rd) -> Li -> diem giua nhanh A
    xs = 0.0
    ylow = ybot - 1.0            # day ve cua nguon
    d.add(elm.Dot().at((xa, ya)))
    d.add(elm.SourceSin().at((xs, ylow)).toy(ya).up().label("$e_n$", loc="bottom", ofst=0.3))
    d.add(elm.Line().right(lead))
    d.add(elm.Inductor2(loops=3).right(1.9).label("$L_g, r_{Lg}$", loc="top"))
    d.add(elm.Line().right(0.9).label("$i_s$ →" if is_label else "", loc="top"))
    nd = d.add(elm.Dot())
    d.add(elm.Line().right(0.3))
    d.add(elm.Inductor2(loops=3).right(1.9).label("$L_i, r_{Li}$", loc="top"))
    d.add(elm.Line().to((xa, ya)))
    d.add(elm.Capacitor().at(nd.center).down().length(1.6).label("$C_f$", loc="bottom", ofst=0.2))
    d.add(elm.ResistorIEC().down().toy(ylow).label("$R_d$", loc="bottom", ofst=0.2))
    d.add(elm.Dot())

    # day ve: diem giua nhanh B -> trai, nhay qua nhanh A -> xuong -> ve nguon
    xr_ret = 6.9
    d.add(elm.Dot().at((xb, yb)))
    d.add(elm.Line().at((xb, yb)).to((xa + 0.3, yb)))
    d.add(elm.Arc2(k=0.6).at((xa + 0.3, yb)).to((xa - 0.3, yb)))
    d.add(elm.Line().at((xa - 0.3, yb)).to((xr_ret, yb)))
    d.add(elm.Line().toy(ylow))
    d.add(elm.Line().to((xs, ylow)))
    return dict(H=H, ybot=ybot, ya=ya, ylow=ylow, xa=xa, xb=xb, xc=xc, xr=xr, xs=xs, nd=tuple(nd.center))


if __name__ == "__main__":
    with schemdraw.Drawing(show=False) as d:
        build(d)
        d.save(os.path.join(FIG, "fig_power_circuit_lcl.png"), dpi=220)
    print("OK")
