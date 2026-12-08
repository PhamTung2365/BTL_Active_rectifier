# -*- coding: utf-8 -*-
"""Ky hieu dung chung cho so do cau truc dieu khien (slide 7) va cau truc so (slide 25), theo kieu hinh cu:
cam bien ap (khuech dai vi sai + dem), cam bien dong (vong om day co cham), nut cong (x) tron, khau nhan vuong,
mui ten rong S1-S4, ky hieu ADC (ngu giac nhon o dau vao)."""
import schemdraw
import schemdraw.elements as elm
from schemdraw.segments import Segment, SegmentArc, SegmentCircle, SegmentPoly, SegmentText
import draw_power_lcl as pc

LW = 1.5


class VSensor(elm.Element):
    """Cam bien ap: hai dau vao (+ tren, - duoi) o phia goc, dau ra o dinh. side=-1: dau ra ben trai."""
    def __init__(self, side=-1, **kw):
        super().__init__(**kw)
        s = side
        trap = [(0, 0.42), (s * 0.55, 0.2), (s * 0.55, -0.2), (0, -0.42), (0, 0.42)]
        self.segments.append(Segment(trap))
        self.segments.append(Segment([(s * 0.55, 0), (s * 0.68, 0)]))
        self.segments.append(Segment([(s * 0.68, 0.17), (s * 1.0, 0), (s * 0.68, -0.17), (s * 0.68, 0.17)]))
        self.segments.append(SegmentText((s * 0.11, 0.24), '+', fontsize=11))
        self.anchors.update(p=(0, 0.25), n=(0, -0.25), out=(s * 1.0, 0), center=(0, 0))


class ISensor(elm.Element):
    """Cam bien dong dat tren day: nua vong om day + cham, tin hieu lay ra tu cham."""
    def __init__(self, r=0.22, **kw):
        super().__init__(**kw)
        self.segments.append(SegmentArc((0, 0), 2 * r, 2 * r, theta1=0, theta2=180))
        self.segments.append(SegmentCircle((0, 0), 0.075, fill=True))
        self.segments.append(SegmentText((-r - 0.12, 0.2), '+', fontsize=11))
        self.anchors.update(center=(0, 0), out=(0, 0))


class MultBox(elm.Element):
    """Khau nhan: hinh vuong co dau X."""
    def __init__(self, a=0.75, **kw):
        super().__init__(**kw)
        h = a / 2
        self.segments.append(Segment([(0, -h), (a, -h), (a, h), (0, h), (0, -h)]))
        self.segments.append(Segment([(0, -h), (a, h)]))
        self.segments.append(Segment([(0, h), (a, -h)]))
        self.anchors.update(W=(0, 0), E=(a, 0), N=(h, h), S=(h, -h), center=(h, 0))


class SumX(elm.Element):
    """Nut cong: hinh tron co dau X (nhu hinh cu)."""
    def __init__(self, r=0.35, **kw):
        super().__init__(**kw)
        k = r * 0.7071
        self.segments.append(SegmentCircle((r, 0), r))
        self.segments.append(Segment([(r - k, -k), (r + k, k)]))
        self.segments.append(Segment([(r - k, k), (r + k, -k)]))
        self.anchors.update(W=(0, 0), E=(2 * r, 0), N=(r, r), S=(r, -r), center=(r, 0))


class ADC(elm.Element):
    """Ky hieu ADC: ngu giac, dinh nhon o dau vao (tren), dau ra o day."""
    def __init__(self, w=1.5, h=1.05, tip=0.38, color='black', fs=13, **kw):
        super().__init__(**kw)
        x = w / 2
        pts = [(0, 0), (x, -tip), (x, -h), (-x, -h), (-x, -tip), (0, 0)]
        self.segments.append(SegmentPoly(pts[:-1], closed=True, color=color, fill='white'))
        self.segments.append(SegmentText((0, -(tip + h) / 2 - 0.02), 'ADC', fontsize=fs, color=color))
        self.anchors.update(N=(0, 0), S=(0, -h), center=(0, -(tip + h) / 2))


class HollowUp(elm.Element):
    """Mui ten rong huong len (xung S1-S4)."""
    def __init__(self, length=1.0, w=0.28, hw=0.62, hl=0.45, **kw):
        super().__init__(**kw)
        a, b = w / 2, hw / 2
        L = length
        pts = [(-a, 0), (a, 0), (a, L - hl), (b, L - hl), (0, L), (-b, L - hl), (-a, L - hl)]
        self.segments.append(SegmentPoly(pts, closed=True, fill='white'))
        self.anchors.update(S=(0, 0), N=(0, L))


def put(d, e, xy, anchor=None):
    e = e.at(xy).theta(0)
    if anchor:
        e = e.anchor(anchor)
    return d.add(e)


def line(d, *pts, **kw):
    for p, q in zip(pts[:-1], pts[1:]):
        d.add(elm.Line(**kw).at(p).to(q))


def vline_hop(d, x, y0, y1, ycross, r=0.18):
    """Duong doc tu y0 xuong y1, nhay qua day ngang tai ycross."""
    line(d, (x, y0), (x, ycross + r))
    d.add(elm.Arc2(k=0.6).at((x, ycross + r)).to((x, ycross - r)))
    line(d, (x, ycross - r), (x, y1))


def power_with_sensors(d, xi=1.55, lead=2.3):
    """Mach luc LCL + cam bien ap e_n (trai), cam bien dong i_s (truoc L_g), cam bien ap u_dc (phai).
    Tra ve dict toa do cac dau ra cam bien."""
    c = pc.build(d, lead=lead, is_label=False)
    H, ya, ylow, ybot, xr = c['H'], c['ya'], c['ylow'], c['ybot'], c['xr']
    # cam bien dong i_s: tren doan tu luoi toi L_g (khop mo hinh: luoi -> do i_s -> L_g)
    put(d, ISensor(), (xi, ya))
    d.add(elm.Label().at((xi + 0.45, ya + 0.35)).label('$i_s$', fontsize=19))
    # cam bien ap e_n: dau vao tu hai dau nguon, dau ra sang trai
    ym = (ya + ylow) / 2
    xv = -1.35
    se = put(d, VSensor(side=-1), (xv, ym))
    d.add(elm.Dot().at((0, ya))); d.add(elm.Dot().at((0, ylow)))
    line(d, (0, ya), (-0.85, ya), (-0.85, ym + 0.25), (xv, ym + 0.25))
    line(d, (0, ylow), (-0.85, ylow), (-0.85, ym - 0.25), (xv, ym - 0.25))
    # cam bien ap u_dc: dau vao tu hai thanh cai DC, dau ra sang phai
    yd = (H + ybot) / 2
    xd = xr + 1.75
    sd = put(d, VSensor(side=1), (xd, yd))
    d.add(elm.Dot().at((xr, H))); d.add(elm.Dot().at((xr, ybot)))
    line(d, (xr, H), (xr + 1.3, H), (xr + 1.3, yd + 0.25), (xd, yd + 0.25))
    line(d, (xr, ybot), (xr + 1.3, ybot), (xr + 1.3, yd - 0.25), (xd, yd - 0.25))
    c.update(e_out=tuple(se.absanchors['out']), u_out=tuple(sd.absanchors['out']), i_out=(xi, ya), ym=ym, yd=yd)
    return c
