# -*- coding: utf-8 -*-
"""Sinh cac file draw.io co bo loc LCL tu 2 file goc (chi chen LCL, giu nguyen cam bien / khoi).
Dau vao : Mach_luc_chinh_luu_tich_cuc.drawio, Cau_truc_dieu_khien.drawio (ban goc, dat cung thu muc)
Dau ra  : Mach_luc_LCL.drawio, Cau_truc_dieu_khien_LCL.drawio, Bo_loc_LCL.drawio, Cau_truc_dieu_khien_so_LCL.drawio
Chay    : python build_lcl_drawio.py
"""
import copy, os
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BLUE, GREEN = '#1F4E99', '#2E7D32'
YB = 290            # day ve moi (cu 271) de du cho C_f + R_d


class Doc:
    def __init__(self, path):
        self.tree = ET.parse(path)
        self.root = self.tree.getroot().find('.//root')
        self.n_ins = 2                                    # chen phan tu moi ngay sau cell 0, 1 (nam duoi cung)

    def c(self, cid):
        return next(e for e in self.root if e.get('id') == cid)

    def rm(self, *ids):
        for i in ids:
            self.root.remove(self.c(i))

    def _ins(self, el, top=False):
        if top:
            self.root.append(el)
        else:
            self.root.insert(self.n_ins, el); self.n_ins += 1
        return el

    def vertex(self, cid, style, x, y, w, h, value='', top=False):
        el = ET.Element('mxCell', id=cid, parent='1', style=style, value=value, vertex='1')
        ET.SubElement(el, 'mxGeometry', {'x': f'{x:g}', 'y': f'{y:g}', 'width': f'{w:g}', 'height': f'{h:g}', 'as': 'geometry'})
        return self._ins(el, top)

    def wire(self, cid, pts, arrow=False, sw=2, top=False, extra=''):
        st = (f'endArrow=block;endFill=1;endSize={8 if sw == 2 else 7};' if arrow else 'endArrow=none;') + \
             f'html=1;rounded=0;strokeWidth={sw};strokeColor=#000000;' + extra
        el = ET.Element('mxCell', id=cid, edge='1', parent='1', style=st, value='')
        g = ET.SubElement(el, 'mxGeometry', relative='1', **{'as': 'geometry'})
        if len(pts) > 2:
            arr = ET.SubElement(g, 'Array', **{'as': 'points'})
            for x, y in pts[1:-1]:
                ET.SubElement(arr, 'mxPoint', x=f'{x:g}', y=f'{y:g}')
        ET.SubElement(g, 'mxPoint', x=f'{pts[0][0]:g}', y=f'{pts[0][1]:g}', **{'as': 'sourcePoint'})
        ET.SubElement(g, 'mxPoint', x=f'{pts[-1][0]:g}', y=f'{pts[-1][1]:g}', **{'as': 'targetPoint'})
        return self._ins(el, top)

    def geo(self, cid, **kw):
        g = self.c(cid).find('mxGeometry')
        for k, v in kw.items():
            g.set(k, f'{v:g}')

    def move(self, cid, dx=0, dy=0, xmin=-1e9):
        """dich moi toa do (geometry + diem) cua cell, chi voi x >= xmin"""
        el = self.c(cid)
        for g in el.iter('mxGeometry'):
            if g.get('x') is not None and float(g.get('x')) >= xmin:
                g.set('x', f'{float(g.get("x")) + dx:g}')
            if g.get('y') is not None and g.get('relative') != '1':
                g.set('y', f'{float(g.get("y")) + dy:g}')
        for p in el.iter('mxPoint'):
            if float(p.get('x', 0)) >= xmin:
                p.set('x', f'{float(p.get("x", 0)) + dx:g}')
            p.set('y', f'{float(p.get("y", 0)) + dy:g}')

    def set_y(self, cid, old, new):
        for p in self.c(cid).iter('mxPoint'):
            if abs(float(p.get('y', 0)) - old) < 1e-6:
                p.set('y', f'{new:g}')

    def save(self, path, name, pw, ph):
        d = self.tree.getroot().find('diagram')
        d.set('name', name)
        m = d.find('mxGraphModel'); m.set('pageWidth', str(pw)); m.set('pageHeight', str(ph))
        ET.indent(self.tree, '  ')
        self.tree.write(path, encoding='utf-8', xml_declaration=False)
        print('->', path)


def label(doc, cid, html, x, y, w=70, h=36, align='center', size=26, color='#000000', top=False, extra=''):
    st = (f'text;html=1;fillColor=none;strokeColor=none;fontColor={color};align={align};verticalAlign=middle;'
          f'fontFamily=Times New Roman;fontSize={size};spacing=0;' + extra)
    return doc.vertex(cid, st, x, y, w, h, html, top)


def sym(v, s=None):
    """ky hieu nghieng: sym('L','g') -> L_g"""
    return f'<i>{v}</i>' + (f'<sub><i>{s}</i></sub>' if s else '')


def add_lcl(doc, X, styles, ii_arrow=False, x_end=None):
    """chen L_g, r_Lg, i_s, nut, C_f + R_d, L_i, r_Li. X = x bat dau L_g (wire o y=157.5)."""
    Lst, Rst, Cst, Dst = styles
    W = 157.5
    xLg, xrLg = X, X + 85
    xN = X + 190                       # nut tu C_f
    xLi, xrLi = X + 205, X + 290
    doc.vertex('Lg', Lst, xLg, 137.5, 72.5, 20)
    doc.vertex('rLg', Rst, xrLg, 151.25, 61, 12.5)
    doc.vertex('Li', Lst, xLi, 137.5, 72.5, 20)
    doc.vertex('rLi', Rst, xrLi, 151.25, 61, 12.5)
    doc.vertex('Cf', Cst, xN - 25, 175, 50, 12.5)
    doc.vertex('Rd', Rst, xN - 6.25, 207, 12.5, 50)
    doc.vertex('dotF', Dst, xN - 3.5, W - 3.5, 7, 7)
    doc.vertex('dotFb', Dst, xN - 3.5, YB - 3.5, 7, 7)
    doc.wire('wLg', [(xLg + 72.5, W), (xrLg, W)])
    doc.wire('wis', [(xrLg + 61, W), (xN - 12, W)], arrow=True)
    doc.wire('wN', [(xrLg + 61, W), (xLi, W)])
    doc.wire('wLi', [(xLi + 72.5, W), (xrLi, W)])
    doc.wire('wCf1', [(xN, W), (xN, 175)])
    doc.wire('wCf2', [(xN, 187.5), (xN, 207)])
    doc.wire('wRd', [(xN, 257), (xN, YB)], top=True)     # ve sau day ve -> khong bi nhay cung o nut T
    if x_end is not None:
        doc.wire('wbr', [(xrLi + 61, W), (x_end, W)], arrow=ii_arrow)
    label(doc, 'lbl_Lg', sym('L', 'g'), xLg + 1.25, 103.5)
    label(doc, 'lbl_rLg', sym('r', 'Lg'), xrLg - 4.5, 103.5)
    label(doc, 'lbl_is', sym('i', 's'), xrLg + 62, 103.5, w=40)
    label(doc, 'lbl_Li', sym('L', 'i'), xLi + 1.25, 103.5)
    label(doc, 'lbl_rLi', sym('r', 'Li'), xrLi - 4.5, 103.5)
    label(doc, 'lbl_Cf', sym('C', 'f'), xN + 30, 163, align='left')
    label(doc, 'lbl_Rd', sym('R', 'd'), xN + 14, 214, align='left')
    return xrLi + 61


def styles_of(doc):
    return (doc.c('L').get('style'), doc.c('rL').get('style'), doc.c('Cdc').get('style'), doc.c('dot0').get('style'))


# =============================== 1. MACH LUC ===============================
SRC_P = os.path.join(HERE, 'Mach_luc_chinh_luu_tich_cuc.drawio')
SRC_C = os.path.join(HERE, 'Cau_truc_dieu_khien.drawio')

D1 = 110                                               # cau H + phia DC dich phai
p = Doc(SRC_P)
ST = styles_of(p)
LEFT = {'en', 'lbl_en', 'w1', 'L', 'rL', 'w2', 'w3', 'w4', 'lbl_L', 'lbl_rL', 'lbl_is'}
for el in list(p.root)[2:]:
    if el.get('id') not in LEFT:
        p.move(el.get('id'), dx=D1, xmin=300)
p.rm('L', 'rL', 'w2', 'w3', 'w4', 'lbl_L', 'lbl_rL', 'lbl_is')
xr = add_lcl(p, 130, ST, x_end=409 + D1)
w1 = p.c('w1'); w1.set('target', 'Lg')
p.set_y('oEoOLA0U8mm10Y6YsgMc-1', 271, YB); p.geo('dot1', y=YB - 3.5)
p.save(os.path.join(HERE, 'Mach_luc_LCL.drawio'), 'Mach luc chinh luu tich cuc 1 pha - LCL', 955 + D1, 425)

# =============================== 2. BO LOC LCL (slide 4) ===============================
f = Doc(SRC_P)
STf = styles_of(f)
keep = {'0', '1', 'en', 'lbl_en', 'w1', 'oEoOLA0U8mm10Y6YsgMc-1'}
for el in list(f.root):
    if el.get('id') not in keep:
        f.root.remove(el)
f.n_ins = 2
XB = 560                                               # mep trai khoi cau H
add_lcl(f, 130, STf, ii_arrow=True, x_end=XB)
f.c('w1').set('target', 'Lg')
label(f, 'lbl_ii', sym('i', 'i'), 495, 103.5, w=40)
bot = f.c('oEoOLA0U8mm10Y6YsgMc-1')
bot.attrib.pop('target'); f.set_y(bot.get('id'), 271, YB)
bot.find('mxGeometry').find("mxPoint[@as='targetPoint']").set('x', str(XB))
f.vertex('Hbr', 'rounded=0;whiteSpace=wrap;html=1;strokeWidth=2;strokeColor=#000000;fillColor=#FFFFFF;'
         'fontFamily=Times New Roman;fontSize=26;fontColor=#000000;',
         XB, 120, 165, 200, 'Cầu H<br><br>' + sym('u', 's') + ' = <i>m</i>&nbsp;' + sym('u', 'dc'), top=True)
f.save(os.path.join(HERE, 'Bo_loc_LCL.drawio'), 'Bo loc LCL', 760, 340)

# =============================== 3. CAU TRUC DIEU KHIEN ===============================
D2 = 130


def control_doc(dsp=False):
    c = Doc(SRC_C)
    STc = styles_of(c)
    CHAIN = {'c_PR', 'c_DIV', 'c_PWM', 'c_gate', 'c_e5', 'c_e6', 'c_l_us', 'c_l_m', 'c_l_udc2',
             'c_dot_bus', 'c_udc_div', 'c_l_gate'}
    LEFT = {'L', 'rL', 'w2', 'w3', 'w4', 'lbl_L', 'lbl_rL', 'lbl_is'}
    for el in list(c.root)[2:]:
        if el.get('id') not in CHAIN | LEFT:
            c.move(el.get('id'), dx=D2, xmin=600)
    c.rm(*LEFT)
    add_lcl(c, 450, STc, x_end=709 + D2)
    c.c('c_w_isen_L').set('target', 'Lg')
    # day ve y=290
    c.set_y('oEoOLA0U8mm10Y6YsgMc-1', 271, YB); c.geo('dot1', y=YB - 3.5)
    c.set_y('c_l_en_n', 271, YB); c.geo('c_dot_en_n', y=YB - 3.5)
    # chuoi dieu khien phia sau J2: PR -> / -> PWM (PWM nam duoi cau H da dich phai)
    if not dsp:
        xPR, wPR, xDIV, xPWM, wPWM = 490, 160, 700, 850, 100
    else:
        xPR, wPR, xDIV, xPWM, wPWM = 485, 160, 690, 795, 220
    c.geo('c_PR', x=xPR, width=wPR)
    c.geo('c_DIV', x=xDIV)
    c.geo('c_PWM', x=xPWM, width=wPWM)
    cd, cp = xDIV + 35, xPWM + wPWM / 2
    c.geo('c_l_us', x=(xPR + wPR + xDIV) / 2 - 35)
    c.geo('c_l_m', x=(xDIV + 70 + xPWM) / 2 - 35)
    c.geo('c_l_udc2', x=cd + 8)
    c.geo('c_dot_bus', x=cd - 3.5)
    c.geo('c_l_gate', x=cp + 16)
    tp = c.c('c_gate').find('mxGeometry').find("mxPoint[@as='targetPoint']"); tp.set('x', f'{cp:g}')
    return c


c = control_doc()
c.save(os.path.join(HERE, 'Cau_truc_dieu_khien_LCL.drawio'), 'Cau truc dieu khien - LCL', 1340 + D2, 640)

# =============================== 4. CAU TRUC DIEU KHIEN SO (DSP) ===============================
DY = 180
d = control_doc(dsp=True)
for cid in ['c_J1', 'c_PI', 'c_MUL', 'c_J2', 'c_PR', 'c_DIV', 'c_PWM', 'c_PLL', 'c_in', 'c_e1', 'c_e2', 'c_e3',
            'c_e4', 'c_e5', 'c_e6', 'c_sin', 'c_dot_bus', 'c_udc_div', 'c_l_udcref', 'c_l_m1', 'c_l_udc1',
            'c_l_Im', 'c_l_isref', 'c_l_m2', 'c_l_us', 'c_l_m', 'c_l_udc2', 'c_l_sin']:
    d.move(cid, dy=DY)
d.geo('c_l_Im', x=264)
d.geo('c_l_udc1', y=735)
d.geo('c_l_is', y=375)
d.geo('c_l_gate', y=545)
cp = 795 + 110
d.c('c_gate').find('mxGeometry').find("mxPoint[@as='sourcePoint']").set('x', f'{cp:g}')
d.c('c_PWM').set('value', 'ePWM1, ePWM2<br>20 kHz, đếm lên–xuống<br>TBPRD = 2500')
d.c('c_PWM').set('style', d.c('c_PWM').get('style').replace('strokeColor=#000000', f'strokeColor={BLUE}')
                 .replace('fontColor=#000000', f'fontColor={BLUE}').replace('fontSize=18', 'fontSize=16'))
d.geo('c_PWM', y=470 + DY - 5, height=70)

YA, HA = 445, 42                                       # hang ADC
ADC = (f'shape=offPageConnector;direction=west;size=0.3;whiteSpace=wrap;html=1;strokeWidth=2;strokeColor={BLUE};'
       f'fillColor=#FFFFFF;fontColor={BLUE};fontFamily=Times New Roman;fontSize=18;spacingTop=8;')
X_EN, X_IS, X_DC = 204, 415, 1302 + D2
for cid, xc in [('adc_en', X_EN), ('adc_is', X_IS), ('adc_dc', X_DC)]:
    d.vertex(cid, ADC, xc - 35, YA, 70, HA, 'ADC', top=True)

# e_n: VSEN -> ADC -> SOGI-PLL
en = d.c('c_en'); en.attrib.pop('target')
en.find('mxGeometry').find("mxPoint[@as='targetPoint']").set('y', str(YA))
d.wire('c_en2', [(X_EN, YA + HA), (X_EN, 335 + DY)], arrow=True, sw=1.5, top=True)
# i_s: cam bien -> ADC -> J2
ci = d.c('c_is'); ci.attrib.pop('target')
t = ci.find('mxGeometry').find("mxPoint[@as='targetPoint']"); t.set('x', str(X_IS)); t.set('y', str(YA))
d.wire('c_is2', [(X_IS, YA + HA), (X_IS, 485 + DY)], arrow=True, sw=1.5, top=True)
# u_dc: cam bien -> ADC -> bus -> J1
cu = d.c('c_udc'); cu.attrib.pop('target')
g = cu.find('mxGeometry'); g.remove(g.find('Array'))
arr = ET.Element('Array', **{'as': 'points'}); ET.SubElement(arr, 'mxPoint', x=f'{X_DC:g}', y='220'); g.insert(0, arr)
t = g.find("mxPoint[@as='targetPoint']"); t.set('x', f'{X_DC:g}'); t.set('y', str(YA))
d.wire('c_udc2', [(X_DC, YA + HA), (X_DC, 600 + DY), (90, 600 + DY), (90, 515 + DY)], arrow=True, sw=1.5, top=True)

# khung DSP, khung vong ap, chu thich
XR = X_DC + 50
d.vertex('dsp_box', f'rounded=0;whiteSpace=wrap;html=1;dashed=1;dashPattern=6 4;strokeWidth=2;strokeColor={BLUE};fillColor=none;',
         10, 425, XR - 10, 410, top=False)
d.vertex('vloop_box', f'rounded=0;whiteSpace=wrap;html=1;dashed=1;dashPattern=6 4;strokeWidth=1.5;strokeColor={GREEN};fillColor=none;',
         62, 612, 210, 112, top=False)
label(d, 'lbl_vloop', 'Vòng áp: ' + sym('T', 'v') + ' = 1 ms = 20' + sym('T', 's'), 68, 614, w=215, h=26,
      align='left', size=17, color=GREEN, top=True)
label(d, 'lbl_dsp', '<b>DSP TMS320F28379D</b><br><font style="font-size:18px">3 kênh ADC 12 bit (mã 0–4095)</font>',
      490, 440, w=330, h=60, align='left', size=22, color=BLUE, top=True)
label(d, 'lbl_isr', 'Ngắt ADC mỗi ' + sym('T', 's') + ' = 50 μs (ePWM phát SOC tại CTR = 0): đọc ADC, SOGI-PLL, '
      'PR + khử hài, chia ' + sym('u', 'dc') + ', ghi CMPA', 22, 795, w=1000, h=32, align='left', size=18,
      color=BLUE, top=True)
d.save(os.path.join(HERE, 'Cau_truc_dieu_khien_so_LCL.drawio'), 'Cau truc dieu khien so - LCL', XR + 20, 850)
