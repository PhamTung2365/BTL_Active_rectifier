# -*- coding: utf-8 -*-
"""Ve lai so do mach luc theo bo cuc cua nhom (nguon ben trai, day ve cua nguon tach khoi thanh cai DC-)."""
import os
import schemdraw
import schemdraw.elements as elm

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
schemdraw.config(fontsize=14)


def switch(d, name, at):
    """IGBT + diode nguoc, collector o tren. Tra ve (collector, emitter)."""
    q = d.add(elm.IgbtN(anchor="collector").at(at).theta(0).label(name, loc="left", ofst=0.1))
    top, bot = q.collector, q.emitter
    d.add(elm.Line().at(top).right(0.9))
    d.add(elm.Diode().down().toy(bot).reverse())
    d.add(elm.Line().left(0.9).to(bot))
    return top, bot


def build(d, show_vdc=True):
    """Ve mach luc vao Drawing d (dung lai trong so do cau truc dieu khien)."""
    d.config(unit=2.0)
    H = 8.0                     # thanh cai DC+
    xa, xb = 7.0, 11.5          # nhanh S1-S4, nhanh S3-S2
    gap = 2.4                   # doan day giua 2 van cua moi nhanh

    s1t, s1b = switch(d, "$S_1$", (xa, H))
    s4t, s4b = switch(d, "$S_4$", (xa, s1b[1] - gap))
    s3t, s3b = switch(d, "$S_3$", (xb, H))
    s2t, s2b = switch(d, "$S_2$", (xb, s3b[1] - gap))
    ybot = s4b[1]               # thanh cai DC-
    ya = s1b[1] - 0.8           # diem giua nhanh A (noi cuon cam)
    yb = s1b[1] - 1.6           # diem giua nhanh B (day ve cua nguon)

    # doan giua cua 2 nhanh
    d.add(elm.Line().at(s1b).to(s4t))
    d.add(elm.Line().at(s3b).to(s2t))

    # thanh cai DC+ / DC- (DC- chi bat dau tu emitter S4)
    xc, xr = 14.5, 17.5
    d.add(elm.Line().at((xa, H)).to((xr, H)))
    d.add(elm.Line().at((xa, ybot)).to((xr, ybot)))
    for x_ in (xb, xc):
        d.add(elm.Dot().at((x_, H))); d.add(elm.Dot().at((x_, ybot)))
    d.add(elm.Capacitor().at((xc, H)).toy(ybot).down().label("$C_{dc}$", loc="bottom", ofst=0.3))
    d.add(elm.ResistorIEC().at((xr, H)).toy(ybot).down().label("$R_t$", loc="bottom", ofst=0.3))
    if show_vdc:
        d.add(elm.Gap().at((xr + 1.6, H)).toy(ybot).down().label(["+", "$v_{dc}$", "−"]))

    # nhanh AC: nguon -> L -> rL -> diem giua nhanh A
    xs = 0.0
    ylow = ybot - 1.0           # day ve cua nguon chay duoi thanh cai DC-
    d.add(elm.Dot().at((xa, ya)))
    d.add(elm.SourceSin().at((xs, ylow)).toy(ya).up().label("$U_s$", loc="bottom", ofst=0.3))
    d.add(elm.Line().right(0.6))
    d.add(elm.Inductor2(loops=3).right(2.2).label("$L$", loc="top"))
    d.add(elm.ResistorIEC().right(2.2).label("$r_L$", loc="top"))
    d.add(elm.Line().to((xa, ya)).label("$i_s$ →", loc="top"))

    # day ve: diem giua nhanh B -> trai, nhay qua nhanh A -> xuong -> ve nguon
    xr_ret = 4.6
    d.add(elm.Dot().at((xb, yb)))
    d.add(elm.Line().at((xb, yb)).to((xa + 0.3, yb)))
    d.add(elm.Arc2(k=0.6).at((xa + 0.3, yb)).to((xa - 0.3, yb)))   # dau nhay day
    d.add(elm.Line().at((xa - 0.3, yb)).to((xr_ret, yb)))
    d.add(elm.Line().toy(ylow))
    d.add(elm.Line().to((xs, ylow)))



if __name__ == "__main__":
    with schemdraw.Drawing(show=False) as d:
        build(d)
        d.save(os.path.join(FIG, "fig_power_circuit_v2.png"), dpi=200)
        d.save(os.path.join(FIG, "fig_power_circuit_v2.svg"))
    print("OK")
