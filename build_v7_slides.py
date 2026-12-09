# -*- coding: utf-8 -*-
"""Tao Active Rectifier_v7.pptx tu v6 theo nhan xet cua giang vien (loc LCL, PR moi, khu hai, nghich luu, DSP da toc do).
Slide 3: so do mach luc LCL + bang thong so; slide 4: goi dong voi L_i, tinh C_dc, m_max;
slide 5 moi: "Thiet ke bo loc LCL" (theo tai lieu Filter Design - PELAB).
Chay: python build_v7_slides.py
"""
import copy, os
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Emu
from omml import I, N, Sub, Sup, Frac, Sqrt, Abs, Hat, make_math_shape, fill_textbox, A as ANS, M as MNS

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'Active Rectifier_v6.pptx')
DST = os.environ.get('V7_OUT', os.path.join(ROOT, 'Active Rectifier_v7.pptx'))
DES = os.path.join(ROOT, 'design', 'figures')
RED = 'C02134'
P_NS = '{http://schemas.openxmlformats.org/presentationml/2006/main}'

prs = Presentation(SRC)
S = {i: s for i, s in enumerate(prs.slides, 1)}          # so slide theo thu tu v6


def t(s, **o):
    return ('t', s, o)


def m(e, **o):
    return ('m', e, o)


def shape(sl, name):
    return next(sh for sh in sl.shapes if sh.name == name)


def new_slide_like(src, after, keep):
    """slide moi cung layout voi src, chep cac shape co ten trong keep, dat sau slide so `after`"""
    sl = prs.slides.add_slide(src.slide_layout)
    tree = sl.shapes._spTree
    for sh in list(sl.shapes):
        tree.remove(sh._element)
    for name in keep:
        tree.append(copy.deepcopy(shape(src, name)._element))
    lst = prs.slides._sldIdLst
    el = lst[-1]; lst.remove(el); lst.insert(after, el)
    return sl


def set_text(sh, s):
    """giu dinh dang run dau, thay toan bo chu"""
    p = sh.text_frame.paragraphs[0]
    runs = p.runs
    runs[0].text = s
    for r in runs[1:]:
        p._p.remove(r._r)


def math_box(sl, x, y, w, h, paras):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.text_frame.word_wrap = True
    make_math_shape(tb._element, paras)
    return tb


# ======================= Slide 5 moi: THIET KE BO LOC LCL =======================
s4 = S[4]
sl = new_slide_like(s4, 4, ['Title 1', 'Slide Number Placeholder 5', 'TextBox 7', 'Straight Connector 13'])
set_text(shape(sl, 'TextBox 7'), 'Thiết kế bộ lọc LCL (tài liệu Filter Design – PELAB)')
hdr = shape(sl, 'TextBox 7'); hdr.left = Inches(2.2); hdr.width = Inches(8.93)

H = dict(sz=1700, bold=True)          # dong tieu de buoc
Q = dict(sz=1600)                     # phuong trinh
QR = dict(sz=1600, color=RED)         # gia tri chon
SB = {'space_before': 8}
arrow = N('→')
ms = lambda *xs: list(xs)
hm = lambda e: m(e, sz=1700)          # ky hieu toan trong dong tieu de

left = [
    [t('Bước 0 – Giá trị cơ bản', **H)],
    [m(ms(Sub('Z', 'b'), N('='), Frac(Sup(Sub('U', 's'), N('2')), 'P'), N('=24,2 Ω,    '),
          Sub('C', 'b'), N('='), Frac(N('1'), [Sub('ω', 'n'), Sub('Z', 'b')]), N('=131,5 μF,    '),
          Sub('L', 'b'), N('='), Frac(Sub('Z', 'b'), Sub('ω', 'n')), N('=77 mH')), **Q)],
    [SB, t('Bước 1 – ', **H), hm(Sub('L', 'i')), t(' theo đập mạch dòng 20% (đơn cực)', **H)],
    [m(ms(Sub('L', 'i'), N('='), Frac(Sub('V', 'dc'), [N('8'), Sub('f', 's'), Sub('I', 'rated'), N('·%'), I('ripple')]),
          N('='), Frac(N('400'), N('8·20·10³·12,86·0,2')), N('=0,97 mH ')), **Q),
     m(ms(arrow, Sub('L', 'i'), N('=1 mH')), **QR)],
    [SB, t('Bước 2 – ', **H), hm(Sub('C', 'f')), t(' theo công suất phản kháng ', **H), hm(I('x')), t(' = 2,5%', **H)],
    [m(ms(Sub('C', 'f'), N('='), I('x'), Sub('C', 'b'), N('=0,025·131,5 μF=3,29 μF ')), **Q),
     m(ms(arrow, Sub('C', 'f'), N('=3,3 μF')), **QR)],
    [SB, t('Bước 3 – ', **H), hm(Sub('L', 'g')), t(' theo độ suy giảm %i = 1% tại 2', **H), hm(Sub('f', 's'))],
    [m(ms(N('%'), I('i'), N('='), Frac(N('1'), Abs([N('1+'), I('r'), N('(1−'), I('a'), I('x'), N(')')])), N(',    '),
          I('a'), N('='), Sub('L', 'i'), Sub('C', 'b'), Sup(Sub('ω', 'sw'), N('2')), N('=8308')), **Q)],
    [m(ms(Sub('ω', 'sw'), N('=2π·2'), Sub('f', 's'), N(';    %'), I('i'), N('=1%  ⇒  '), I('r'), N('=0,489')), **Q)],
    [m(ms(Sub('L', 'g'), N('='), I('r'), Sub('L', 'i'), N('=0,49 mH ')), **Q),
     m(ms(arrow, Sub('L', 'g'), N('=0,5 mH')), **QR)],
]
math_box(sl, 0.25, 1.3, 6.0, 5.6, left)

pic = sl.shapes.add_picture(os.path.join(DES, 'fig_lcl_filter.png'), Inches(7.75), Inches(1.32), width=Inches(4.0))
right = [
    [t('Bước 4 – Tần số cộng hưởng', **H)],
    [m(ms(Sub('f', 'res'), N('='), Frac(N('1'), N('2π')), Sqrt(Frac([Sub('L', 'i'), N('+'), Sub('L', 'g')],
                                                                  [Sub('L', 'i'), Sub('L', 'g'), Sub('C', 'f')])),
          N('=4,8 kHz')), **Q)],
    [m(ms(N('10'), Sub('f', 'n'), N('<'), Sub('f', 'res'), N('<'), Sub('f', 's'), N('/2,    '),
          Sub('L', 'i'), N('+'), Sub('L', 'g'), N('=1,5 mH<0,1'), Sub('L', 'b'), N('=7,7 mH')), **Q)],
    [SB, t('Bước 5 – Điện trở damping nối tiếp ', **H), hm(Sub('C', 'f'))],
    [m(ms(Sub('R', 'd'), N('='), Frac(N('1'), [N('3'), Sub('ω', 'res'), Sub('C', 'f')]), N('=3,35 Ω ')), **Q),
     m(ms(arrow, Sub('R', 'd'), N('=3,3 Ω')), **QR)],
    [{'space_before': 10}, t('Điều khiển: thiết kế vòng dòng theo mô hình lọc L', sz=1500, bold=True, color=RED)],
    [m(ms(I('L'), N('='), Sub('L', 'i'), N('+'), Sub('L', 'g'), N('=1,5 mH,    '), Sub('f', 'c'), N('=500 Hz≪'),
          Sub('f', 'res'), N('=4,8 kHz')), sz=1500, color=RED)],
]
math_box(sl, 6.55, 3.45, 6.6, 3.5, right)

sl.notes_slide.notes_text_frame.text = (
    '[Chỉ: sơ đồ bên phải] Theo nhận xét của thầy, nhóm thay cuộn cảm L bằng bộ lọc LCL: cuộn L_i phía cầu H, '
    'tụ C_f nối tiếp điện trở damping R_d, và cuộn L_g phía lưới. Dòng đo để điều khiển là dòng lưới i_s.\n'
    '[Chỉ: cột trái] Tính theo 5 bước của tài liệu Filter Design. Bước 0 tính giá trị cơ bản Z_b, C_b, L_b. '
    'Bước 1: chọn đập mạch dòng 20%; điều chế đơn cực nên công thức có hệ số 8, được L_i = 1 mH. '
    'Bước 2: tụ lọc lấy 2,5% C_b, được 3,3 μF. Bước 3: muốn sóng hài đóng cắt ở 40 kHz qua lưới chỉ còn 1%, '
    'giải ra r = 0,489, L_g = 0,5 mH.\n'
    '[Chỉ: cột phải] Bước 4: tần số cộng hưởng 4,8 kHz, nằm giữa 10f_n và f_s/2, tổng điện cảm 1,5 mH nhỏ hơn 10% L_b. '
    'Bước 5: điện trở damping bằng 1/3 dung kháng tại cộng hưởng, chọn 3,3 Ω.\n'
    '[Chỉ: dòng đỏ] Theo hướng dẫn của thầy, bộ điều khiển dòng thiết kế trên mô hình lọc L với L = L_i + L_g = 1,5 mH, '
    'tần số cắt 500 Hz, nhỏ hơn khoảng 10 lần tần số cộng hưởng; khi mô phỏng thì dùng mạch LCL đầy đủ.')


# ======================= Slide 3: so do mach luc LCL, bang thong so =======================
def not_fb(e):
    return not any(etree.QName(y).localname == 'Fallback' for y in e.iterancestors())


def mtexts(el):
    return [x for x in el.iter(ANS + 't', MNS + 't') if not_fb(x)]


def rep_m(sl, pairs):
    for old, new in pairs:
        k = 0
        for x in mtexts(sl._element):
            if x.text and old in x.text:
                x.text = x.text.replace(old, new); k += 1
        assert k, f'khong thay "{old}"'


s3 = S[3]
old = shape(s3, 'Picture 34')
x0, y0, w0, h0 = old.left, old.top, old.width, old.height
old._element.getparent().remove(old._element)
pic3 = s3.shapes.add_picture(os.path.join(DES, 'fig_power_circuit_lcl.png'), x0, Inches(1.35), width=w0)
pic3.name = 'So do mach luc LCL'
# chuyen khoi "Yeu cau dau ra" sang cot phai, duoi so do -> bang ben trai duoc them 1 dong
g19 = shape(s3, 'Group 19'); g19.left = Inches(6.75); g19.top = Inches(4.35)

tbl = [t_ for t_ in s3._element.iter(ANS + 'tbl') if not_fb(t_)][0]
rows = tbl.findall(ANS + 'tr')
row_L = next(r for r in rows if 'Cuộn' in ''.join(x.text or '' for x in r.iter(ANS + 't')))
row_C = copy.deepcopy(row_L); row_L.addnext(row_C)
CS = dict(sz=1800)


def cell_text(row, c, s):
    ts = [x for x in row.findall(ANS + 'tc')[c].iter(ANS + 't')]
    ts[0].text = s
    for x in ts[1:]:
        x.text = ''


def cell_math(row, c, expr):
    fill_textbox(row.findall(ANS + 'tc')[c], [[{'align': 'ctr'}, m(expr, **CS)]])


cell_text(row_L, 0, 'Cuộn cảm lọc')
cell_math(row_L, 1, [Sub('L', 'i'), N('; '), Sub('L', 'g')])
cell_math(row_L, 2, [N('1 mH; 0,5 mH')])
cell_text(row_C, 0, 'Tụ lọc + damping')
cell_math(row_C, 1, [Sub('C', 'f'), N('; '), Sub('R', 'd')])
cell_math(row_C, 2, [N('3,3 μF; 3,3 Ω')])
# do cao khung bang tang them 1 dong
gf = next(e for e in tbl.iterancestors() if etree.QName(e).localname == 'graphicFrame')
ext = gf.find('.//' + ANS + 'ext') if gf.find('.//' + ANS + 'ext') is not None else None
xfrm = gf.find('{http://schemas.openxmlformats.org/presentationml/2006/main}xfrm')
xe = xfrm.find(ANS + 'ext'); xe.set('cy', str(int(xe.get('cy')) + int(row_L.get('h'))))
s3.notes_slide.notes_text_frame.text = (
    '[Chỉ: sơ đồ bên phải, rồi bảng bên trái]\n'
    'Đây là sơ đồ mạch lực: lưới e_n nối qua bộ lọc LCL gồm cuộn L_g phía lưới, tụ C_f nối tiếp điện trở damping R_d, '
    'và cuộn L_i phía cầu H; cầu H gồm 4 IGBT S1 đến S4; phía một chiều có tụ C_dc, và tải được mô hình bằng nguồn dòng i_t.\n'
    'Thông số: lưới 220 V ± 10%, 50 Hz ± 1%, công suất 2 kVA, điện áp ra 400 V, tần số đóng cắt 20 kHz. '
    'Các phần tử thụ động do nhóm tự tính: bộ lọc LCL 1 mH, 0,5 mH, 3,3 μF, 3,3 Ω và tụ DC 2200 μF — cách tính ở hai slide sau.\n'
    'Yêu cầu đầu ra: V_dc ổn định 400 V; dòng lưới hình sin, đồng pha với áp lưới, PF ≈ 1, THD < 5%; bám được tần số lưới.')

# ======================= Slide 4: goi dong voi L_i, tu DC, he so dieu che =======================
for nm in ('Group 42', 'Group 43'):
    e = shape(s4, nm)._element; e.getparent().remove(e)
HC = dict(sz=2000, bold=True)
top_right = [
    [{'align': 'ctr'}, t('Chọn tần số đóng cắt & kiểu điều chế', **HC)],
    [{'space_before': 6}, t('Chọn ', sz=1800), m(Sub('f', 's'), sz=1800), t(' = 20 kHz, điều chế đơn cực', sz=1800)],
    [{'space_before': 4}, m([N('Δ'), Sub('I', 'pp'), N('='), Frac(Sub('V', 'dc'), [N('8'), Sub('L', 'i'), Sub('f', 's')]),
                             N('='), Frac(N('400'), N('8·10⁻³·20·10³')), N('=2,5 A (≈19%'), Hat(Sub('I', 's')), N(')')], sz=1800)],
    [{'space_before': 6}, t('→ sóng hài đóng cắt ở 2', sz=1600), m(Sub('f', 's'), sz=1600),
     t(' = 40 kHz; bộ lọc LCL giảm còn ≈ 1% phía lưới (slide 5)', sz=1600)],
]
math_box(s4, 6.4, 1.38, 6.75, 2.6, top_right)
bot_left = [
    [{'align': 'ctr'}, t('Tụ DC (gợn áp ≤ 2%)', **HC)],
    [t(' ', sz=900)],
    [{'space_before': 24}, m([N('Δ'), Sub('V', [I('dc'), N(','), I('pp')]), N('='), Frac('P', [Sub('ω', '1'), Sub('C', 'dc'), Sub('V', 'dc')]),
                             N('≤2%'), Sub('V', 'dc'), N('  ⇒  '), Sub('C', 'dc'), N('≥1989 μF')], sz=1800)],
    [{'space_before': 6}, m([N('→ '), Sub('C', 'dc'), N('=2200 μF:  Δ'), Sub('V', [I('dc'), N(','), I('pp')]), N('=7,23 V (≈1,8%'),
                             Sub('V', 'dc'), N(')')], sz=1800, color=RED)],
]
math_box(s4, 0.2, 4.0, 5.85, 2.5, bot_left)
rep_m(s4, [('341,6', '341,1'), ('0,854', '0,853'), ('=9.09', '=9,09'), ('=10.10', '=10,10'), ('4.2', '4,2')])
s4.notes_slide.notes_text_frame.text = (
    'Slide này kiểm tra thông số mạch lực theo bốn ý.\n'
    'Thứ nhất, dòng điện: dòng lưới định mức 9,09 A; lớn nhất là khi lưới thấp 198 V, biên độ dòng 14,28 A. Dòng tải 5 A.\n'
    'Thứ hai, tần số đóng cắt 20 kHz, điều chế đơn cực: với L_i = 1 mH, gợn dòng phía cầu là 2,5 A, khoảng 19%, '
    'nhưng nằm ở 40 kHz và bộ lọc LCL chặn lại, phía lưới chỉ còn khoảng 1%.\n'
    'Thứ ba, tụ DC: muốn gợn áp 100 Hz không quá 2% thì C_dc phải lớn hơn 1989 μF, nhóm chọn 2200 μF, gợn 7,23 V, khoảng 1,8%.\n'
    'Thứ tư, hệ số điều chế lớn nhất khi lưới 242 V: m = 0,853 < 1, nên cầu H luôn tạo đủ điện áp, không bị quá điều chế.')


# ======================= Slide 6 (v6: 5): mo hinh trung binh - rut gon LCL ve L, bo diem lam viec =======================
def drop_ac(sl, name):
    """xoa mc:AlternateContent (hoac shape) co cNvPr name"""
    for e in list(sl.shapes._spTree):
        if any(c.get('name') == name for c in e.iter('{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr')):
            sl.shapes._spTree.remove(e); return
    raise KeyError(name)


def dd(num, den):
    """d num / d den"""
    return Frac([I('d'), num], [I('d'), den])


s6 = S[5]
drop_ac(s6, 'TextBox 4')
old = shape(s6, 'So do mach luc'); old._element.getparent().remove(old._element)
s6.shapes.add_picture(os.path.join(DES, 'fig_power_circuit_lcl.png'), Inches(6.75), Inches(1.75), width=Inches(6.3))
HL = dict(sz=2000, bold=True)
EQ = dict(sz=2000)
left6 = [
    [t('Mô hình trung bình', **HL)],
    [m([I('L'), dd(Sub('i', 's'), I('t')), N('+'), Sub('r', 'L'), Sub('i', 's'), N('=−'), I('m'), Sub('v', 'dc'),
        N('+'), Sub('e', 'n')], **EQ)],
    [m([I('C'), dd(Sub('v', 'dc'), I('t')), N('='), I('m'), Sub('i', 's'), N('−'), Sub('i', 't')], **EQ)],
    [t('m', sz=1800, italic=True), t(': hệ số điều chế, −1 ≤ m ≤ 1', sz=1800)],
    [{'space_before': 14}, t('Rút gọn bộ lọc LCL về lọc L', **HL)],
    [t('Dải tần điều khiển ', sz=1800), m([Sub('f', 'c'), N('=500 Hz≪'), Sub('f', 'res'), N('=4,8 kHz')], sz=1800),
     t(': dòng qua ', sz=1800), m(Sub('C', 'f'), sz=1800), t(' rất nhỏ → ', sz=1800), m([Sub('i', 'i'), N('≈'), Sub('i', 's')], sz=1800)],
    [{'space_before': 6}, m([I('L'), N('='), Sub('L', 'i'), N('+'), Sub('L', 'g'), N('=1,5 mH,   '),
                             Sub('r', 'L'), N('='), Sub('r', 'Li'), N('+'), Sub('r', 'Lg'), N('=0,1 Ω')], sz=1800, color=RED)],
]
math_box(s6, 0.45, 1.45, 6.1, 5.4, left6)
s6.notes_slide.notes_text_frame.text = (
    '[Chỉ: hai phương trình bên trái]\n'
    'Lấy trung bình trong một chu kỳ đóng cắt, ta có mô hình trung bình gồm hai phương trình: phương trình thứ nhất cho dòng i_s, '
    'phương trình thứ hai cho điện áp v_dc trên tụ. Hai phương trình liên hệ với nhau qua hệ số điều chế m, nằm trong khoảng −1 đến 1.\n'
    '[Chỉ: phần rút gọn LCL]\n'
    'Theo hướng dẫn của thầy, mô hình để thiết kế điều khiển dùng lọc L. Vì tần số cắt vòng dòng 500 Hz nhỏ hơn nhiều tần số cộng hưởng 4,8 kHz, '
    'dòng qua tụ C_f rất nhỏ, dòng phía cầu gần bằng dòng lưới, nên gộp hai cuộn cảm: L = L_i + L_g = 1,5 mH, r_L = 0,1 Ω. '
    'Mạch LCL đầy đủ chỉ dùng khi mô phỏng.')

# ======================= Slide 7 (v6: 6): ham truyen - vong dong la mo hinh tuyen tinh, bo dau ~ =======================
s7 = S[6]
drop_ac(s7, 'TextBox 5')
left7 = [
    [{'align': 'ctr'}, t('Mạch vòng dòng điện', **HL)],
    [t('Coi ', sz=1800), m(Sub('v', 'dc'), sz=1800), t(' ≈ const, ', sz=1800), m(Sub('e', 'n'), sz=1800),
     t(' là nhiễu (PR khử ở 50 Hz): phương trình dòng đã tuyến tính theo ', sz=1800),
     m(Sub('i', 's'), sz=1800), t(', ', sz=1800), m(I('m'), sz=1800), t(' → không cần tuyến tính hóa', sz=1800)],
    [{'space_before': 6}, m([Sub('G', 'i'), N('('), I('s'), N(')='), Frac([Sub('i', 's'), N('('), I('s'), N(')')], [I('m'), N('('), I('s'), N(')')]),
                             N('='), Frac(Sub('V', 'dc'), [I('Ls'), N('+'), Sub('r', 'L')])], **EQ)],
    [{'space_before': 6}, t('Chuẩn hóa ', sz=1800), m([I('m'), N('='), Sup(Sub('u', 's'), N('*')), N('/'), Sub('v', 'dc')], sz=1800), t(':', sz=1800)],
    [m([Sub('G', 'iv'), N('('), I('s'), N(')='), Frac(N('1'), [I('Ls'), N('+'), Sub('r', 'L')]), N('='),
        Frac(N('1'), [N('0,0015'), I('s'), N('+0,1')])], **EQ)],
    [{'space_before': 6}, t('Trễ số ', sz=1800), m([Sub('T', 'd'), N('=1,5'), Sub('T', 's'), N('=75 μs')], sz=1800), t(':', sz=1800)],
    [m([Sub('G', 'dt'), N('('), I('s'), N(')='), Frac(Sup(I('e'), [N('−'), I('s'), Sub('T', 'd')]), [I('Ls'), N('+'), Sub('r', 'L')])], **EQ)],
]
math_box(s7, 0.43, 1.45, 6.1, 5.4, left7)
s7.notes_slide.notes_text_frame.text = (
    '[Chỉ: cột trái, rồi cột phải]\n'
    'Với mạch vòng dòng: coi v_dc gần như không đổi, e_n là nhiễu được bộ PR khử ở 50 Hz. Khi đó phương trình dòng đã là tuyến tính theo i_s và m, '
    'nên không cần tuyến tính hóa quanh điểm làm việc. Sau khi chuẩn hóa m = u_s*/v_dc, đối tượng chỉ còn là 1/(Ls + r_L) với L = 1,5 mH. '
    'Thêm trễ số T_d = 1,5Ts = 75 µs để dùng cho thiết kế.\n'
    'Với mạch vòng áp: phương trình năng lượng trên tụ là phi tuyến, nên vẫn phải tuyến tính hóa; coi tải là nhiễu và mạch vòng dòng xấp xỉ bằng 1. '
    'Đối tượng là một khâu tích phân, G_v = 176,8/s.')


# ======================= Phan 3: cau truc dieu khien, PR moi + khu hai, Bode voi LCL =======================
def table_of(sl):
    return [t_ for t_ in sl._element.iter(ANS + 'tbl') if not_fb(t_)][0]


def cell_set(row, c, parts, align='l'):
    fill_textbox(row.findall(ANS + 'tc')[c], [[{'align': align}] + parts])


def add_row_after(tbl, row):
    new = copy.deepcopy(row); row.addnext(new)
    gf = next(e for e in tbl.iterancestors() if etree.QName(e).localname == 'graphicFrame')
    xe = gf.find('{http://schemas.openxmlformats.org/presentationml/2006/main}xfrm').find(ANS + 'ext')
    xe.set('cy', str(int(xe.get('cy')) + int(row.get('h'))))
    return new


def replace_pic(sl, name, path, width=None, height=None, left=None, top=None):
    old = shape(sl, name)
    x0, y0, w0 = old.left, old.top, old.width
    old._element.getparent().remove(old._element)
    kw = {'height': height} if height is not None else {'width': width if width is not None else w0}
    p_ = sl.shapes.add_picture(path, left if left is not None else x0, top if top is not None else y0, **kw)
    p_.name = name
    return p_


us_ = Sup(Sub('u', 's'), N('*'))
KIRK = [I('ir'), N(','), I('k')]
Im_ = Sup(Sub('I', 'm'), N('*'))

# ---- Slide 8: so do cau truc ----
s8 = S[7]
p8 = replace_pic(s8, 'Picture 68', os.path.join(DES, 'fig_control_structure_lcl.png'), height=Inches(5.5), top=Inches(1.38))
p8.left = int((prs.slide_width - p8.width) / 2)
s8.notes_slide.notes_text_frame.text = (
    '[Chỉ: đi theo mũi tên từ u_dc* ở góc dưới trái sang phải]\n'
    'Đây là cấu trúc điều khiển hai mạch vòng theo bài giảng, mạch lực đã có bộ lọc LCL.\n'
    'Vòng ngoài: so sánh u_dc* với u_dc đo được, bộ PI điện áp cho ra biên độ dòng đặt I_m*.\n'
    'Khối SOGI-PLL lấy điện áp lưới e_n, cho ra sin θ. Nhân I_m* với sin θ được dòng đặt i_s* hình sin, đồng pha với lưới.\n'
    'Vòng trong: dòng i_s đo bằng cảm biến dòng ngay sau nguồn lưới, trước L_g. Bộ PR dòng, có thêm các khâu khử hài bậc 3, 5, 7, cho ra điện áp đặt u_s*. '
    'Chia cho u_dc được hệ số điều chế m, đưa vào khối PWM để tạo xung S1 đến S4.')

# ---- Slide 9: bang chuc nang ----
s9 = S[8]
rows = table_of(s9).findall(ANS + 'tr')
T9 = dict(sz=1500)
cell_set(rows[1], 1, [m([Sup(Sub('u', 'dc'), N('*')), N('−'), Sub('u', 'dc')], **T9), t(' → biên độ dòng đặt ', **T9),
                      m(Im_, **T9), t(', giới hạn ±20 A (âm: nghịch lưu)', **T9)])
cell_set(rows[3], 0, [t('ĐC dòng điện PR + khử hài', **T9)])
cell_set(rows[3], 1, [t('Bám dòng sin 50 Hz, khử hài bậc 3, 5, 7 (', **T9), m([Sub('K', KIRK), N('='), Sub('K', 'ir'), N('/'), I('k')], **T9),
                      t('); đầu ra là điện áp đặt ', **T9), m(us_, **T9)])
s9.notes_slide.notes_text_frame.text = (
    '[Lướt từng dòng của bảng]\n'
    'Bảng tóm tắt chức năng từng khối.\n'
    'PI áp: đối tượng là khâu tích phân, tính bằng gán cực; đầu ra giới hạn ±20 A, giá trị âm ứng với chế độ nghịch lưu.\n'
    'SOGI-PLL: tạo điện áp trực giao, cho góc pha để PF ≈ 1.\n'
    'PR dòng: khuếch đại rất lớn tại tần số lưới nên bám dòng sin 50 Hz; thêm các khâu cộng hưởng ở bậc 3, 5, 7 với hệ số K_ir/k để khử hài của điện áp lưới.\n'
    'Khối chia: tách vòng dòng khỏi biến động của u_dc. PWM đơn cực: hệ số khuếch đại bằng 1, sóng hài nằm quanh 2f_s.')

# ---- Slide 10: PR moi (f_c = 500 Hz) + bo khu hai ----
s10 = S[9]
drop_ac(s10, 'TextBox 6')
Q8 = dict(sz=1800)
jw = [I('j'), Sub('ω', 'c')]
right10 = [
    [{'align': 'ctr'}, t('Phương pháp ', sz=2000, bold=True), m(Sub('ω', 'c'), sz=2000), t(' – PM', sz=2000, bold=True)],
    [t('• Chọn ', **Q8), m([Sub('f', 'c'), N('=500 Hz≈'), Sub('f', 'res'), N('/10')], **Q8), t('; PM = 60°', **Q8)],
    [t('• Điều kiện biên độ: ', **Q8), m([Abs([Sub('G', 'PR'), N('('), jw, N(')')]), N('·'), Abs([Sub('G', 'dt'), N('('), jw, N(')')]), N('=1')], **Q8)],
    [t('• Điều kiện pha: ', **Q8), m([N('arg'), Sub('G', 'PR'), N('('), jw, N(')='), Sub('A', 'c')], **Q8)],
    [t('• Tại ', **Q8), m([Sub('ω', 'c'), N('≫'), Sub('ω', '1')], **Q8), t(': ', **Q8),
     m([Sub('G', 'PR'), N('('), jw, N(')≈'), Sub('K', 'pr'), N('−'), I('j'),
        Frac([N('2'), Sub('K', 'ir'), Sub('ω', 'PRc'), Sub('ω', 'c')], [Sup(Sub('ω', 'c'), N('2')), N('−'), Sup(Sub('ω', '1'), N('2'))])], **Q8)],
    [{'space_before': 6}, m([Sub('A', 'c'), N('=PM−(arg'), Sub('G', 'dt'), N('('), jw, N(')+180°)=−17,72°')], **Q8)],
    [{'space_before': 4}, m([Sub('K', 'pr'), N('='), Frac([N('cos'), Sub('A', 'c')], Abs([Sub('G', 'dt'), N('('), jw, N(')')])), N('=4,49')], sz=1800, color=RED)],
    [{'space_before': 4}, m([Sub('K', 'ir'), N('='), Frac([N('tan('), Sub('A', 'c'), N(')'), Sub('K', 'pr'), N('('), Sup(Sub('ω', '1'), N('2')), N('−'),
                                                         Sup(Sub('ω', 'c'), N('2')), N(')')], [N('2'), Sub('ω', 'PRc'), Sub('ω', 'c')]),
                             N('=710')], sz=1800, color=RED)],
]
math_box(s10, 6.85, 1.45, 6.3, 5.4, right10)
left10 = [
    [t('Bộ khử hài (công thức PR mở rộng)', sz=2000, bold=True)],
    [m([Sub('G', 'HC'), N('('), I('s'), N(')='), Sub(N('∑'), [I('k'), N('=3,5,7')]),
        Frac([N('2'), Sub('K', KIRK), Sub('ω', 'PRc'), I('s')], [Sup(I('s'), N('2')), N('+2'), Sub('ω', 'PRc'), I('s'), N('+'),
                                                                  Sup([N('('), I('k'), Sub('ω', '1'), N(')')], N('2'))])], **Q8)],
    [m([Sub('K', KIRK), N('='), Frac(Sub('K', 'ir'), I('k')), N('=237; 142; 101')], sz=1800, color=RED)],
    [t('Bậc 3, 5, 7 nằm dưới ', sz=1600), m(Sub('f', 'c'), sz=1600), t(': khử hài của điện áp lưới', sz=1600)],
]
math_box(s10, 0.45, 4.3, 6.1, 2.4, left10)
s10.notes_slide.notes_text_frame.text = (
    '[Chỉ: công thức G_PR bên trái]\n'
    'Bộ PR gồm khâu tỉ lệ K_pr và khâu cộng hưởng. ω1 = 100π rad/s là tần số lưới; ω_PRc = π rad/s, tức 1% của ω1, ứng với dao động ±1% của tần số lưới. '
    'Đối tượng là mô hình lọc L có tính trễ T_d.\n'
    '[Chỉ: các bước bên phải]\n'
    'Nhóm dùng phương pháp ω_c – PM. Theo hướng dẫn của thầy, tần số cắt chọn nhỏ hơn nhiều tần số cộng hưởng LCL: f_c = 500 Hz, khoảng f_res/10, PM = 60°. '
    'Từ điều kiện biên độ và pha tại ω_c, với ω_c ≫ ω1 thì phần thực của PR bằng K_pr. Tính được A_c = −17,72°, K_pr = 4,49 và K_ir = 710.\n'
    '[Chỉ: bộ khử hài phía dưới bên trái]\n'
    'Theo công thức PR mở rộng thầy cho, nhóm cộng thêm các khâu cộng hưởng ở bậc 3, 5, 7 với K_ir,k = K_ir/k, tức 237, 142 và 101. '
    'Chỉ giữ các bậc nằm dưới tần số cắt để không làm mất ổn định vòng dòng.')

# ---- Slide 11: Bode vong dong voi LCL + khu hai ----
s11 = S[10]
replace_pic(s11, 'Bode vong dong', os.path.join(DES, 'fig_current_loop_bode_lcl.png'), height=Inches(5.3), top=Inches(1.5))
tb11 = table_of(s11); r11 = tb11.findall(ANS + 'tr')
r11b = add_row_after(tb11, r11[1])
T11 = dict(sz=1600)
cell_set(r11[1], 0, [t('Thiết kế: PR, lọc L', **T11)])
cell_set(r11[1], 1, [t('60,0°', **T11)]); cell_set(r11[1], 2, [t('16,6 dB', **T11)])
cell_set(r11b, 0, [t('Kiểm tra: PR + khử hài, LCL', **T11)])
cell_set(r11b, 1, [t('48,0°', **T11)]); cell_set(r11b, 2, [t('11,9 dB', **T11)])
note11 = [
    [t('• Biên độ vòng hở tại 50 / 150 / 250 / 350 Hz: 63 / 45 / 36 / 30 dB → bám dòng 50 Hz, khử hài bậc 3, 5, 7', sz=1600)],
    [{'space_before': 6}, t('• Cộng hưởng LCL 4,8 kHz được ', sz=1600), m(Sub('R', 'd'), sz=1600),
     t(' dập, nằm dưới −10 dB → vòng dòng vẫn ổn định', sz=1600)],
    [{'space_before': 6}, t('• Cả hai trường hợp đều tính trễ số 1,5', sz=1600), m(Sub('T', 's'), sz=1600)],
    [{'space_before': 6}, t('• Khử hài làm PM giảm từ 60° xuống 48°, vẫn đủ dự trữ ổn định', sz=1600)],
]
math_box(s11, 7.4, 3.3, 5.75, 3.4, note11)
s11.notes_slide.notes_text_frame.text = (
    '[Chỉ: đường xanh] Đường xanh là vòng hở dùng để thiết kế: PR với mô hình lọc L và trễ 1,5Ts; cắt 0 dB đúng 500 Hz, PM = 60°, GM = 16,6 dB.\n'
    '[Chỉ: đường cam] Đường cam là vòng hở thực: PR cộng bộ khử hài, với mạch LCL đầy đủ. Ba đỉnh ở 150, 250, 350 Hz là các khâu khử hài; '
    'tại 50 Hz biên độ khoảng 63 dB nên dòng bám được dòng đặt hình sin.\n'
    '[Chỉ: chấm xanh lá và vạch đỏ] Tần số cắt dịch nhẹ lên 548 Hz, PM còn 48°, GM 11,9 dB tại 2,9 kHz. '
    'Cộng hưởng LCL ở 4,8 kHz đã được điện trở damping dập, nằm dưới −10 dB, nên hệ vẫn ổn định với dự trữ đủ lớn.')

# ---- Slide 12: Bode vong ap ----
s12 = S[11]
replace_pic(s12, 'Bode vong ap', os.path.join(DES, 'fig_voltage_loop_bode_lcl.png'), width=Inches(6.1), left=Inches(6.95), top=Inches(1.4))
nt = s12.notes_slide.notes_text_frame
nt.text = nt.text.replace('PM = 65,1°', 'PM = 64,9°').replace('1486 Hz, GM = 48,2 dB', '803 Hz, GM = 43,5 dB').replace(
    'có tính vòng dòng và trễ', 'có tính vòng dòng (LCL + khử hài) và trễ').replace(
    'đỏ ở 1486 Hz', 'đỏ ở 803 Hz').replace('tại khoảng 7 Hz', 'tại 6,85 Hz').replace('f_c = 7 Hz', 'f_c = 6,85 Hz')

# ---- Slide 14: bang tong hop ----
s14 = S[13]
tb14 = table_of(s14); r14 = tb14.findall(ANS + 'tr')
T14 = dict(sz=1600)
cell_set(r14[2], 0, [t('ĐC dòng điện PR', **T14)])
cell_set(r14[2], 2, [t('4,49 Ω; 710 Ω', **T14)])
rhc = add_row_after(tb14, r14[3])
cell_set(rhc, 0, [t('Khử hài', **T14)])
cell_set(rhc, 1, [m([I('k'), N(';  '), Sub('K', KIRK), N('='), Sub('K', 'ir'), N('/'), I('k')], **T14)], align='ctr')
cell_set(rhc, 2, [t('3, 5, 7;  237; 142; 101 Ω', **T14)])
cell_set(r14[5], 2, [t('[−20; 20] A', **T14)])
for r_ in tb14.findall(ANS + 'tr'):
    if int(r_.get('h')) > int(r14[1].get('h')):
        gf14 = next(e for e in tb14.iterancestors() if etree.QName(e).localname == 'graphicFrame')
        xe14 = gf14.find('{http://schemas.openxmlformats.org/presentationml/2006/main}xfrm').find(ANS + 'ext')
        xe14.set('cy', str(int(xe14.get('cy')) - int(r_.get('h')) + int(r14[1].get('h'))))
        r_.set('h', r14[1].get('h'))
s14.notes_slide.notes_text_frame.text = (
    '[Lướt bảng]\n'
    'Đây là bảng tổng hợp toàn bộ tham số dùng cho mô phỏng: PR K_pr = 4,49, K_ir = 710; khử hài bậc 3, 5, 7 với K_ir/k = 237, 142, 101; '
    'PI áp 0,226 và 4,52, giới hạn ±20 A; SOGI k = √2; PLL 178,4 và 15 791; trễ số 75 µs.')


# ======================= Phan 4: mo phong lien tuc (ban v9, LCL + khu hai, them nghich luu) =======================
SIM = os.path.join(ROOT, 'simulation', 'figures')
EMU = 914400


def table_by(sl, name):
    for e in sl.shapes._spTree:
        if any(c.get('name') == name for c in e.iter(P_NS + 'cNvPr')):
            return [t_ for t_ in e.iter(ANS + 'tbl') if not_fb(t_)][0]
    raise KeyError(name)


def move(sl, name, x=None, y=None, cx=None, cy=None):
    """dat vi tri / kich thuoc cho shape (ca Choice va Fallback cua mc:AlternateContent)"""
    for e in sl.shapes._spTree:
        if any(c.get('name') == name for c in e.iter(P_NS + 'cNvPr')):
            for xf in [x_ for x_ in e.iter() if etree.QName(x_).localname == 'xfrm'
                       and etree.QName(x_.getparent()).localname in ('spPr', 'graphicFrame', 'grpSpPr')]:
                off, ext = xf.find(ANS + 'off'), xf.find(ANS + 'ext')
                if x is not None: off.set('x', str(int(x*EMU)))
                if y is not None: off.set('y', str(int(y*EMU)))
                if cx is not None: ext.set('cx', str(int(cx*EMU)))
                if cy is not None: ext.set('cy', str(int(cy*EMU)))
            return
    raise KeyError(name)


def rows_h(tbl, h):
    """dat chieu cao moi hang = h (inch), cap nhat cy cua graphicFrame"""
    rs = tbl.findall(ANS + 'tr')
    for r_ in rs:
        r_.set('h', str(int(h*EMU)))
    gf = next(e for e in tbl.iterancestors() if etree.QName(e).localname == 'graphicFrame')
    gf.find(P_NS + 'xfrm').find(ANS + 'ext').set('cy', str(int(h*EMU)*len(rs)))


def cells(row, vals):
    for c_, v in enumerate(vals):
        if v is not None:
            cell_text(row, c_, v)


def copy_fill(src_tc, dst_tc):
    dp_ = dst_tc.find(ANS + 'tcPr')
    for f in dp_.findall(ANS + 'solidFill'):
        dp_.remove(f)
    f = src_tc.find(ANS + 'tcPr').find(ANS + 'solidFill')
    if f is not None:
        dp_.append(copy.deepcopy(f))


def notes(sl, txt):
    sl.notes_slide.notes_text_frame.text = txt


B16 = dict(sz=1600)
HB = dict(sz=1800, bold=True)
blt = lambda *parts: [t('• ', **B16)] + list(parts)

# ---- Slide 15: mo hinh mach luc (LCL) ----
s15 = S[14]
p15 = replace_pic(s15, 'sim4_model_power.png', os.path.join(SIM, 'sim9c_model_power.png'), height=Inches(2.75), top=Inches(1.4))
p15.left = int((prs.slide_width - p15.width) / 2)
tb15 = table_by(s15, 'Bang phan tu'); r15 = tb15.findall(ANS + 'tr')
rl = add_row_after(tb15, r15[1])
cell_text(rl, 0, 'Bộ lọc LCL')
fill_textbox(rl.findall(ANS + 'tc')[1], [[{'align': 'ctr'}, m([Sub('L', 'i'), N('=1 mH; '), Sub('L', 'g'), N('=0,5 mH; '),
                                                               Sub('C', 'f'), N('=3,3 μF; '), Sub('R', 'd'), N('=3,3 Ω')], sz=1350)]])
cell_text(rl, 2, 'Slide 4, phụ lục G')
cells(r15[3], [None, 'Nguồn dòng điều khiển: 2,5 A ↔ 5 A; −5 A', 'Âm: nghịch lưu'])
rows_h(tb15, 0.42); move(s15, 'Bang phan tu', y=4.25)
notes(s15,
      'Mạch lực dựng bằng thư viện Specialized Power Systems.\n'
      '[Chỉ: hình mạch lực, từ trái sang phải]\n'
      'Nguồn lưới e_n, đo dòng lưới i_s, cuộn L_g, nhánh tụ lọc C_f nối tiếp điện trở dập R_d, cuộn L_i, cầu H, tụ C_dc và tải nguồn dòng i_t. '
      'Tải điều khiển bởi các khối bước Load up, Load down và Load rev cho kịch bản nghịch lưu.\n'
      '[Chỉ: bảng]\n'
      'Cầu H dùng khối Universal Bridge, 2 nhánh IGBT/diode, R_on = 1 mΩ, V_f = 0. Bộ lọc LCL đúng giá trị đã thiết kế: L_i = 1 mH, L_g = 0,5 mH, '
      'C_f = 3,3 µF nối tiếp R_d = 3,3 Ω. Tụ C = 2200 µF lý tưởng. Tải là nguồn dòng 2,5 A ↔ 5 A; giá trị −5 A là chế độ nghịch lưu. '
      'powergui rời rạc, bước tính 0,25 µs.')

# ---- Slide 16: mo hinh bo dieu khien ----
s16 = S[15]
replace_pic(s16, 'sim4_model_ctrl.png', os.path.join(SIM, 'sim9c_model_ctrl.png'), height=Inches(5.28))
rep_m(s16, [('PI áp, PR dòng, SOGI-PLL dạng hàm truyền theo s', 'PI áp, PR dòng + khử hài 3, 5, 7, SOGI-PLL dạng hàm truyền theo s')])
notes(s16,
      '[Có thể bỏ nếu thiếu thời gian]\n'
      '[Chỉ: mục Tổ chức mô hình] Mô hình chia ba khối H-Bridge, AC_DC CONTROLLER và RESULT, nối với nhau bằng Goto/From.\n'
      '[Chỉ: Vctrl → Cctrl → Unipolar PWM] Đúng cấu trúc bài giảng: PI áp, nhân sin θ, PR dòng cộng ba khâu khử hài bậc 3, 5, 7 ra u_s*, '
      'chia cho u_dc rồi đưa vào PWM đơn cực 20 kHz. Các khâu ở dạng hàm truyền theo s, không có trễ số.\n'
      '[Chỉ: hai dòng in nghiêng] Khối Notch và đường e_n có trong mô hình nhưng đang tắt. Phần 5 thay khối này bằng bộ điều khiển số Tustin.')

# ---- Slide 17: kich ban + tieu chi IEEE 1547 ----
s17 = S[16]
tA = table_by(s17, 'Bang dien bien'); rA = tA.findall(ANS + 'tr')
ra = add_row_after(tA, rA[-1])
cells(ra, ['1,3 s (KB 4)', 'Đảo chiều dòng tải 2,5 A → −5 A ⇒ nghịch lưu, trả 2 kW về lưới'])
rows_h(tA, 0.32); move(s17, 'Bang dien bien', y=1.35)
cell_text(rA[0], 1, 'Sự kiện tải (KB 1, 3, 4)')
tB = table_by(s17, 'Bang kich ban luoi'); rB = tB.findall(ANS + 'tr')
cell_text(rB[2], 0, '2. Điện áp lưới ±10%, 100% tải')
fill_textbox(rB[2].findall(ANS + 'tc')[1], [[{'align': 'ctr'}, m([I('U'), N(': 220 → 242 V (0,5 s) → 198 V (0,9 s)')], sz=1400)]])
rb = add_row_after(tB, rB[-1])
cell_text(rb, 0, '4. Nghịch lưu, lưới 220 V')
fill_textbox(rb.findall(ANS + 'tc')[1], [[{'align': 'ctr'}, m([Sub('e', 'n'), N('=311sin'), Sub('ω', '1'), I('t'), N(';  '),
                                                               Sub('i', 't'), N(': 2,5 A → −5 A')], sz=1400)]])
cell_text(rb, 2, 'Trao đổi công suất hai chiều')
rc = add_row_after(tB, rb)
cell_text(rc, 0, '5. Tần số lưới ±1%, 100% tải')
fill_textbox(rc.findall(ANS + 'tc')[1], [[{'align': 'ctr'}, m([I('f'), N(': 50 → 50,5 Hz (0,5 s) → 49,5 Hz (0,9 s)')], sz=1400)]])
cell_text(rc, 2, 'PLL bám f; PR, khử hài giữ ở 50 Hz')
rows_h(tB, 0.36); move(s17, 'Bang kich ban luoi', y=3.1)
drop_ac(s17, 'TextBox 6')
math_box(s17, 0.47, 5.5, 12.4, 1.45, [
    [t('Tiêu chí', **HB)],
    blt(t('Sóng hài dòng theo IEEE 1547: FFT 5 chu kỳ trước mỗi bước nhảy, tính theo dòng định mức ', **B16),
        m([Sub(Hat('I'), 'R'), N('=12,86 A')], **B16), t(': TDD < 5%; từng bậc ', **B16), m([I('h'), N('<11')], **B16),
        t(': 4%, 11–17: 2%, 17–23: 1,5%, 23–35: 0,6%, ≥ 35: 0,3%', **B16)),
    blt(t('Đáp ứng động: độ sụt / vọt ', **B16), m(Sub('u', 'dc'), **B16), t(' (lọc trung bình 10 ms), thời gian về ±1%; PF và góc lệch pha giữa ', **B16),
        m(Sub('i', 's'), **B16), t(' và ', **B16), m(Sub('e', 'n'), **B16)),
])
notes(s17,
      '[Chỉ: bảng trên] Trước 0,6 s hệ xác lập ở 50% tải. Tại 0,6 s tải tăng lên 100%, tức 2 kW; tại 1,0 s giảm lại 50%. '
      'Kịch bản 4 thêm theo yêu cầu của thầy: tại 1,3 s dòng tải đổi dấu từ 2,5 A sang −5 A, phía DC trả 2 kW về lưới, bộ biến đổi chuyển sang nghịch lưu.\n'
      '[Chỉ: bảng kịch bản lưới] Lưới định mức 220 V; kịch bản 2 giữ 100% tải, chỉ cho lưới nhảy 220 → 242 → 198 V, tức ±10%; lưới có hài bậc 3, 5, 7 với 5%, 4%, 3%, THD áp 7,1%; và nghịch lưu.\n'
      '[Chỉ: mục Tiêu chí] Đánh giá sóng hài theo IEEE 1547: FFT 5 chu kỳ, tính theo dòng định mức 12,86 A. TDD dưới 5%; '
      'từng bậc dưới 11 không quá 4%, bậc 11 đến 17 không quá 2%, 17 đến 23 là 1,5%, 23 đến 35 là 0,6%, từ 35 trở lên 0,3%. '
      'Đáp ứng động: độ sụt, vọt của u_dc và thời gian về ±1%; thêm PF và góc lệch pha.')

# ---- Slide 18: toan canh ----
s18 = S[17]
replace_pic(s18, 'sim4d_c_ideal_overview_noKD.png', os.path.join(SIM, 'sim9c_c_ideal_overview.png'), height=Inches(5.35), left=Inches(0.6))
rep_m(s18, [('7,4 V', '7,3 V')])
math_box(s18, 8.46, 4.0, 4.6, 2.3, [
    [t('Khởi động', **HB)],
    blt(t('t = 0,1 s cho phép PWM; ', **B16), m(Sup(Sub('u', 'dc'), N('*')), **B16), t(' tăng dốc 300 → 400 V', **B16)),
    blt(t('PLL khóa pha sau ≈ 60 ms, trước khi cho phép PWM', **B16)),
])
notes(s18,
      '[Chỉ: đồ thị 1 – u_dc (xanh) và u_dc* (đỏ)] Trước 0,1 s cầu chạy như chỉnh lưu diode, u_dc khoảng 297 V. Tại 0,1 s cho phép PWM, '
      'u_dc* tăng dốc lên 400 V. Tại 0,6 s tăng tải, u_dc sụt rồi về 400 V; tại 1,0 s giảm tải, u_dc vọt rồi về lại.\n'
      '[Chỉ: đồ thị 2 – i_s (xanh) và e_n/20 (đỏ)] Dòng i_s hình sin, đồng pha với áp lưới; biên độ gấp đôi trong khoảng 0,6–1,0 s khi đầy tải.\n'
      '[Chỉ: đồ thị 3 – I_m*] Biên độ dòng đặt khoảng 6 A ở 50% tải, khoảng 13 A ở 100% tải; có dao động nhỏ 100 Hz theo gợn u_dc.\n'
      '[Chỉ: đồ thị 4 – tần số PLL] PLL khóa 50 Hz sau khoảng 60 ms và giữ ổn định suốt quá trình nhảy tải.\n'
      '[Chỉ: cột chữ bên phải] Nhảy tải 50 → 100%: sụt 17,1 V, về ±1% sau 120 ms. 100 → 50%: vọt 17,6 V, về ±1% sau 119 ms. Gợn u_dc 7,3 V đỉnh-đỉnh ở đầy tải.')

# ---- Slide 19: nhay tai ----
s19 = S[18]
replace_pic(s19, 'sim4c_c_ideal_loadstep.png', os.path.join(SIM, 'sim9c_c_ideal_loadstep.png'), width=Inches(8.0))
rep_m(s19, [('7,0', '6,85')])
nt = s19.notes_slide.notes_text_frame
nt.text = nt.text.replace('f_c ≈ 7 Hz', 'f_c ≈ 6,85 Hz')

# ---- Slide 20: xac lap 100% ----
s20 = S[19]
replace_pic(s20, 'sim4c_c_ideal_steady.png', os.path.join(SIM, 'sim9c_c_ideal_steady.png'), width=Inches(5.24))
replace_pic(s20, 'sim4c_c_ideal_spectrum.png', os.path.join(SIM, 'sim9c_c_ideal_spectrum.png'), width=Inches(6.0))
r20 = table_by(s20, 'Bang xac lap').findall(ANS + 'tr')
cells(r20[1], [None, '400,0 V', '3,8 V', '0,9988', '1,78°', '3,56%', '1,79%', None])
cells(r20[2], [None, '400,0 V', '7,3 V', '0,9989', '1,78°', '3,36%', '3,38%', None])
rep_m(s20, [('3,33%', '3,36%'), ('(3,35%)', '(3,16%)')])
notes(s20,
      '[Chỉ: đồ thị trái trên] Ở xác lập 100% tải, dòng i_s màu xanh hình sin, gần như trùng dòng đặt i_s* và đồng pha với e_n/20 màu đỏ.\n'
      '[Chỉ: đồ thị trái dưới] u_dc dao động quanh 400 V với gợn 100 Hz, khoảng 7,3 V đỉnh-đỉnh.\n'
      '[Chỉ: phổ hài bên phải] Cột xanh lá là 50% tải, xanh dương là 100% tải, đường đỏ là giới hạn từng bậc của IEEE 1547. '
      'Chỉ có hài bậc 3 đáng kể, do gợn 100 Hz của u_dc qua bộ PI áp; các bậc khác gần 0, kể cả vùng cộng hưởng LCL.\n'
      '[Chỉ: bảng] 50% tải: PF 0,9988, lệch pha 1,78°, TDD 1,79%. 100% tải: PF 0,9989, THD 3,36%, TDD 3,38%. Cả hai đều đạt IEEE 1547.')

# ---- Slide 21: luoi +-10% (tai 100% co dinh, chi dien ap luoi thay doi 220 -> 242 -> 198 V) ----
# Tach 2 slide: (a) hinh lon + nhan xet ngan; (b) bang so lieu (chuyen bang + 2 dong ket luan sang slide moi)
s21 = S[20]
set_text(shape(s21, 'TextBox 3'), 'Kết quả – điện áp lưới thay đổi ±10% (220 → 242 → 198 V, 100% tải)')
r21 = table_by(s21, 'Bang luoi 10').findall(ANS + 'tr')
cells(r21[0], [None, None, None, None, None, None, 'Bước áp', 'Lệch áp DC / về ±1%'])
cells(r21[1], ['220 V (đến 0,5 s)', '400,3 V', '8,0 V', '12,9 A', '0,9989', '3,34%', '—', '—'])
cells(r21[2], ['242 V (+10%)', '400,0 V', '7,3 V', '11,8 A', '0,9987', '3,28%', '220 → 242 V', '+4,2 V / 14 ms'])
cells(r21[3], ['198 V (−10%)', '400,0 V', '7,3 V', '14,4 A', '0,9992', '3,26%', '242 → 198 V', '−7,7 V / 79 ms'])
rep_m(s21, [('PF ≥ 0,9987; TDD 3,39% (198 V) và 3,31% (242 V) < 5%',
             'PF ≥ 0,9987; TDD 3,26–3,34% < 5%; khi nhảy áp, áp DC lệch ≤ 7,7 V (1,9%), về ±1% sau ≤ 79 ms')])
s21b = new_slide_like(s21, list(prs.slides).index(s21) + 1, ['Title 1', 'Slide Number Placeholder 8', 'TextBox 3'])
set_text(shape(s21b, 'TextBox 3'), 'Kết quả – điện áp lưới ±10%: số liệu xác lập và quá độ (100% tải)')
from pptx.opc.constants import RELATIONSHIP_TYPE as _RT
_RID = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed'
for _nm in ('Bang luoi 10', 'TextBox 7'):
    _e = next(e for e in s21.shapes._spTree if any(c.get('name') == _nm for c in e.iter(P_NS + 'cNvPr')))
    for _b in _e.iter():
        if _b.get(_RID):
            _b.set(_RID, s21b.part.relate_to(s21.part.related_part(_b.get(_RID)), _RT.IMAGE))
    s21.shapes._spTree.remove(_e); s21b.shapes._spTree.append(_e)
rows_h(table_by(s21b, 'Bang luoi 10'), 0.6)
move(s21b, 'Bang luoi 10', y=1.6)
move(s21b, 'TextBox 7', y=4.25)
math_box(s21b, 0.47, 5.05, 12.4, 1.75, [
    [t('Nhận xét', **HB)],
    blt(t('Ngay khi nhảy áp, ', **B16), m(Sup(Sub('I', 'm'), N('*')), **B16), t(' chưa đổi nên công suất lấy từ lưới ', **B16),
        m([I('P'), N('='), I('E'), Sup(Sub('I', 'm'), N('*')), N('/2')], **B16),
        t(' đổi theo E: +10% → thừa công suất, ', **B16), m(Sub('u', 'dc'), **B16), t(' vọt; −18% (242 → 198 V) → thiếu, ', **B16),
        m(Sub('u', 'dc'), **B16), t(' sụt nhiều hơn', **B16)),
    blt(t('PI áp chỉnh ', **B16), m(Sup(Sub('I', 'm'), N('*')), **B16), t(': 12,5 → 11,3 → 14,0 A (đỉnh 15,25 A < 20 A); ', **B16),
        m([Abs(Sub('i', 's')), N('max')], **B16), t(' = 15,2 A khi lưới xuống 198 V', **B16)),
])
s21.shapes.add_picture(os.path.join(SIM, 'sim9c_volt_overview.png'), Inches(0.35), Inches(1.42), height=Inches(5.25))
s21.shapes.add_picture(os.path.join(SIM, 'sim9c_volt_zoom.png'), Inches(7.6), Inches(1.42), width=Inches(5.4))
for _nm in ('sim4d_c_198_overview_noKD.png', 'sim4d_c_242_overview_noKD.png'):
    _o = shape(s21, _nm); _o._element.getparent().remove(_o._element)
_T14 = dict(sz=1400)
_b14 = lambda *parts: [t('• ', **_T14)] + list(parts)
math_box(s21, 7.5, 4.45, 5.65, 2.45, [
    [t('Tải giữ 100%; chỉ điện áp lưới thay đổi', sz=1500, bold=True)],
    _b14(t('220 → 242 V: ', **_T14), m(Sub('u', 'dc'), **_T14), t(' vọt 4,2 V, về ±1% sau 14 ms', **_T14)),
    _b14(t('242 → 198 V: ', **_T14), m(Sub('u', 'dc'), **_T14), t(' sụt 7,7 V (1,9%), về ±1% sau 79 ms', **_T14)),
    _b14(m(Sup(Sub('I', 'm'), N('*')), **_T14), t(' tự chỉnh theo ', **_T14), m([Sub(Hat('I'), 's'), N('=2'), I('P'), N('/'), I('E')], **_T14),
         t(': 12,9 → 11,8 → 14,4 A; ', **_T14), m(Sub('i', 's'), **_T14), t(' sin, đồng pha ', **_T14), m(Sub('e', 'n'), **_T14)),
    [{'space_before': 4}, t('⇒ ', sz=1500, bold=True, color=RED), m(Sub('V', 'dc'), sz=1500, color=RED),
     t(' giữ 400 V trên cả dải lưới ±10%', sz=1500, bold=True, color=RED)],
])
notes(s21,
      '[Chỉ: đồ thị trái] Tải giữ 100%, chỉ điện áp lưới thay đổi: 220 V, lên 242 V tại 0,5 s, xuống 198 V tại 0,9 s. u_dc vẫn bám 400 V; I_m* tự giảm khi lưới tăng và tăng khi lưới giảm.\n'
      '[Chỉ: đồ thị phải] Dòng i_s bám i_s* sau khoảng một chu kỳ, luôn đồng pha với e_n.\n'
      '[Chỉ: bảng] Biên độ dòng theo Î_s = 2P/E: 12,9 A ở 220 V, 11,8 A ở 242 V, 14,4 A ở 198 V. PF ≥ 0,9987; TDD 3,26–3,34%. '
      'Khi nhảy áp, u_dc lệch 4,2 V và 7,7 V, về ±1% sau 14 ms và 79 ms.')

# ---- Slide 22: luoi co hai - hieu qua khu hai ----
s22 = S[21]
set_text(shape(s22, 'TextBox 3'), 'Lưới có sóng hài bậc 3, 5, 7 (THD áp 7,1%) – hiệu quả bộ khử hài')
replace_pic(s22, 'sim4c_c_harm_steady.png', os.path.join(SIM, 'sim9c_c_harm_steady.png'), width=Inches(5.24))
replace_pic(s22, 'sim4c_c_harm_spectrum.png', os.path.join(SIM, 'sim9c_hc_harm_spectrum.png'), width=Inches(6.2), left=Inches(6.8), top=Inches(1.45))
tb22 = table_by(s22, 'Bang luoi hai'); r22 = tb22.findall(ANS + 'tr')
cells(r22[1], [None, '0,9973', '1,59°', '2,05%', '1,61 / 0,56 / 0,67', 'Đạt'])
cells(r22[2], [None, '0,9970', '1,60°', '3,37%', '3,19 / 0,47 / 0,66', 'Đạt'])
copy_fill(r22[1].findall(ANS + 'tc')[5], r22[2].findall(ANS + 'tc')[5])
drop_ac(s22, 'TextBox 7')
math_box(s22, 0.9, 6.22, 11.6, 0.6, [
    blt(t('PR + khử hài 3, 5, 7 (', **B16), m([Sub('K', KIRK), N('='), Sub('K', 'ir'), N('/'), I('k')], **B16),
        t('): H5, H7 < 0,7%; TDD = 3,37%; mọi bậc dưới giới hạn IEEE 1547', **B16))])
notes(s22,
      '[Chỉ: đồ thị trái] Lưới méo, THD áp 7,1%: e_n/20 màu đỏ bị méo, nhưng dòng i_s vẫn gần sin và đồng pha.\n'
      '[Chỉ: phổ hài bên phải] Cột xanh là khi chỉ dùng PR: hài bậc 3, 5, 7 của áp lưới truyền sang dòng, khoảng 16 đến 20% mỗi bậc, TDD 30,95%. '
      'Lý do: với lọc LCL, tần số cắt vòng dòng chỉ 500 Hz nên khuếch đại ở 150–350 Hz không đủ lớn. '
      'Cột cam là khi thêm ba khâu khử hài bậc 3, 5, 7 với K_ir/k: bậc 5 và 7 giảm xuống dưới 1%, chỉ còn bậc 3 khoảng 3,2% do gợn u_dc.\n'
      '[Chỉ: bảng] Với bộ khử hài: 50% tải TDD 2,05%, 100% tải TDD 3,37%, H3/H5/H7 = 3,19/0,47/0,66%. Cả hai mức tải đều đạt IEEE 1547.')

# ---- Slide 23 moi: che do nghich luu ----
pos = list(prs.slides).index(s22) + 1
s23 = new_slide_like(s22, pos, ['Title 1', 'Slide Number Placeholder 8', 'TextBox 3'])
set_text(shape(s23, 'TextBox 3'), 'Kết quả – chế độ nghịch lưu: đảo chiều dòng tải, trả 2 kW về lưới')
s23.shapes.add_picture(os.path.join(SIM, 'sim9c_rev.png'), Inches(0.6), Inches(1.42), height=Inches(5.3))
math_box(s23, 7.85, 1.45, 5.25, 5.4, [
    [t('Quá độ (', **HB), m([Sub('i', 't'), N(': 2,5 A → −5 A tại 1,3 s')], sz=1800), t(')', **HB)],
    blt(m(Sub('u', 'dc'), **B16), t(' vọt 58,2 V (14,6%) sau 42 ms, về ±1% sau 217 ms', **B16)),
    blt(m(Sup(Sub('I', 'm'), N('*')), **B16), t(' đổi dấu, chạm giới hạn −20 A rồi về ≈ −12,8 A', **B16)),
    blt(m([Abs(Sub('i', 's')), N('max')], **B16), t(' = 18,9 A < 20 A', **B16)),
    [{'space_before': 10}, t('Xác lập nghịch lưu', **HB)],
    blt(t('P = −1988 W; PF = −0,999 (', **B16), m(Sub('i', 's'), **B16), t(' ngược pha ', **B16), m(Sub('e', 'n'), **B16), t(', 178,2°)', **B16)),
    blt(m(Sub('u', 'dc'), **B16), t(' = 400,0 V; TDD 3,23% → đạt IEEE 1547', **B16)),
    [{'space_before': 10}, t('⇒ Cùng cấu trúc điều khiển, bộ biến đổi làm việc hai chiều: chỉnh lưu ↔ nghịch lưu', sz=1600, bold=True, color=RED)],
    [{'space_before': 6}, t('Vọt áp lớn hơn nhảy tải vì bước công suất 3 kW (+1 → −2 kW) và ', sz=1400, italic=True),
     m(Sup(Sub('I', 'm'), N('*')), sz=1400), t(' bị giới hạn', sz=1400, italic=True)],
])
notes(s23,
      '[Chỉ: đồ thị trên cùng] Kịch bản 4, theo yêu cầu của thầy: tại 1,3 s dòng tải phía DC đổi dấu từ 2,5 A sang −5 A, tức phía DC bơm 2 kW vào. '
      'u_dc vọt lên 58,2 V, khoảng 14,6%, sau 42 ms, rồi về dải ±1% sau 217 ms.\n'
      '[Chỉ: đồ thị I_m*] Bộ PI áp đảo dấu biên độ dòng đặt; I_m* chạm giới hạn −20 A rồi về khoảng −12,8 A.\n'
      '[Chỉ: hai đồ thị dưới] Trước khi đảo chiều, dòng i_s đồng pha với e_n: chỉnh lưu 50% tải. Sau khi đảo chiều, i_s ngược pha với e_n, '
      'biên độ khoảng 12,8 A: bộ biến đổi trả gần 2 kW về lưới, P = −1988 W, PF = −0,999, TDD 3,23%, vẫn đạt IEEE 1547.\n'
      'Vọt áp lớn hơn khi nhảy tải vì bước công suất ở đây là 3 kW, từ +1 kW sang −2 kW, và I_m* bị giới hạn ±20 A. '
      'Kết luận: cùng một cấu trúc điều khiển, bộ biến đổi làm việc được hai chiều.')

# ---- Slide moi sau luoi +-10%: tan so luoi thay doi +-1% ----
pos = list(prs.slides).index(s21b) + 1
sF = new_slide_like(s22, pos, ['Title 1', 'Slide Number Placeholder 8', 'TextBox 3'])
T15 = dict(sz=1500)
b15 = lambda *parts: [t('• ', **T15)] + list(parts)
set_text(shape(sF, 'TextBox 3'), 'Kết quả – tần số lưới thay đổi ±1% (50 → 50,5 → 49,5 Hz)')
sF.shapes.add_picture(os.path.join(SIM, 'sim9c_freq_overview.png'), Inches(0.35), Inches(1.42), height=Inches(5.25))
sF.shapes.add_picture(os.path.join(SIM, 'sim9c_freq_zoom.png'), Inches(7.6), Inches(1.42), width=Inches(5.4))
T14 = dict(sz=1400)
b14 = lambda *parts: [t('• ', **T14)] + list(parts)
math_box(sF, 7.5, 4.45, 5.65, 2.45, [
    [t('100% tải; PR và khử hài vẫn đặt ở 50 Hz', sz=1500, bold=True)],
    b14(t('PLL bám sau ≈ 40 ms; ', **T14), m(Sub('f', 'PLL'), **T14), t(' gợn ±0,15 Hz (SOGI cố định 50 Hz)', **T14)),
    b14(m(Sub('u', 'dc'), **T14), t(' lệch < 0,2 V; ', **T14), m(Sub('i', 's'), **T14), t(' sin, bám ', **T14), m(Sup(Sub('i', 's'), N('*')), **T14),
        t(', đồng pha ', **T14), m(Sub('e', 'n'), **T14)),
    b14(t('PF / TDD: 0,9982 / 3,48% (50,5 Hz); 0,9994 / 3,29% (49,5 Hz)', **T14)),
    [{'space_before': 4}, t('⇒ ', sz=1500, bold=True, color=RED), m([Sub('ω', 'rc'), N('=π rad/s (1% '), Sub('ω', '1'), N(')')], sz=1500, color=RED),
     t(' đủ rộng: đạt IEEE 1547', sz=1500, bold=True, color=RED)],
])

# ---- Slide 24: tong ket phan 4 ----
s24 = S[22]
tb24 = table_by(s24, 'Bang tong ket'); r24 = tb24.findall(ANS + 'tr')
cells(r24[1], [None, '400,0 V; gợn 7,3 V pp (1,8%)', None])
cells(r24[3], [None, 'THD 3,36%; TDD 3,38%; từng bậc đạt IEEE 1547', None])
rep_m(s24, [('3,31–3,39%', '3,26–3,34%; lệch ≤ 7,7 V'), ('Điện áp lưới 220 V ± 10%', 'Lưới ±10% (220 → 242 → 198 V)')])
cells(r24[6], ['Lưới méo (THD áp 7,1%)', 'Khử hài 3, 5, 7: TDD 3,37%; H5/H7 ≤ 0,66%', 'Đạt'])
copy_fill(r24[1].findall(ANS + 'tc')[2], r24[6].findall(ANS + 'tc')[2])
r24n = add_row_after(tb24, r24[6])
cells(r24n, ['Nghịch lưu (trả 2 kW về lưới)', 'P = −1988 W; PF = −0,999; TDD 3,23%', 'Đạt'])
r24f = add_row_after(tb24, r24n)
cells(r24f, ['Tần số lưới ±1% (50 → 50,5 → 49,5 Hz)', 'PLL bám sau ≈ 40 ms; PF ≥ 0,998; TDD ≤ 3,48%', 'Đạt'])
rows_h(tb24, 0.42)
drop_ac(s24, 'TextBox 5')
math_box(s24, 0.47, 5.45, 12.4, 1.2, [
    blt(t('Cấu trúc và tham số theo bài giảng đáp ứng yêu cầu đề bài, cả với lọc LCL và khi đảo chiều công suất', **B16)),
    blt(t('Hạn chế còn lại: hài bậc 3 (≈ 3,2%) do gợn 100 Hz của ', **B16), m(Sub('u', 'dc'), **B16),
        t(' nằm sẵn trong dòng đặt; vọt áp 14,6% khi đảo chiều 3 kW', **B16)),
])
notes(s24,
      '[Chỉ: bảng, đọc từng dòng] V_dc ổn định 400,0 V, gợn 7,3 V, tức 1,8%. PF 0,9989, lệch pha 1,8°. THD 3,36%, TDD 3,38%, từng bậc trong giới hạn IEEE 1547. '
      'Nhảy tải 50 ↔ 100%: sụt 17,1 V, vọt 17,6 V, về ±1% sau 0,12 s. Lưới nhảy 220 → 242 → 198 V: V_dc 400 V, PF ≥ 0,9987, TDD 3,26–3,34%, u_dc lệch tối đa 7,7 V.\n'
      'Lưới méo: nhờ khử hài 3, 5, 7, TDD 3,37%, đạt. Nghịch lưu: trả 1988 W về lưới, PF −0,999, TDD 3,23%, đạt.\n'
      '[Chỉ: hai dòng dưới bảng] Hạn chế còn lại là hài bậc 3 khoảng 3,2% do gợn 100 Hz của u_dc, nằm sẵn trong dòng đặt nên bộ khử hài không loại được; '
      'và vọt áp 14,6% khi đảo chiều công suất.')


# ======================= Phan 5: dieu khien so (da toc do T_s / T_v, PR + khu hai, LCL) =======================
def set_para(sh_el, idx, s):
    """dat chu cho doan thu idx cua shape (giu dinh dang run dau, xoa cac run sau)"""
    ps = [p for p in sh_el.iter(ANS + 'p') if not_fb(p)]
    rs = ps[idx].findall(ANS + 'r')
    rs[0].find(ANS + 't').text = s
    for r_ in rs[1:]:
        ps[idx].remove(r_)


def shp_el(sl, name):
    for e in sl.shapes._spTree:
        if any(c.get('name') == name for c in e.iter(P_NS + 'cNvPr')):
            return e
    raise KeyError(name)


T15 = dict(sz=1500)
H16 = dict(sz=1600, bold=True)
b15 = lambda *parts: [t('• ', **T15)] + list(parts)
Ts_ = Sub('T', 's'); Tv_ = Sub('T', 'v')
udc_ = Sub('u', 'dc')
UDB = [I('dc'), N(','), I('b')]

# ---- Slide 25: chon vi dieu khien (chi sua ghi chu) ----
notes(S[23],
      '[Chỉ: bảng, rồi phần Cơ sở lựa chọn]\n'
      'Phần 5 đưa thuật toán xuống vi điều khiển. Nhóm chọn TMS320F28379D của TI: 200 MHz, có FPU để tính số thực trực tiếp, '
      'ADC 12 bit đồng bộ với ePWM để lấy mẫu đúng đáy sóng mang. Một chu kỳ ngắt 50 µs tương đương 10 000 chu kỳ lệnh, '
      'đủ cho SOGI-PLL, PR dòng và ba khâu khử hài; vòng áp chạy riêng mỗi 1 ms nên gần như không tốn thời gian ngắt.')

rep_m(S[23], [('đủ cho SOGI-PLL, PI điện áp và PR dòng điện (tất cả dạng sai phân Tustin)',
               'đủ cho SOGI-PLL, PR dòng + khử hài; PI áp chạy riêng mỗi Tv = 1 ms')])

# ---- Slide 26: cau truc dieu khien so (theo nhan xet GV) ----
s26 = S[24]
p26 = replace_pic(s26, 'fig5_dsp_structure.png', os.path.join(DES, 'fig5_dsp_structure_lcl.png'),
                  height=Inches(5.05), left=Inches(0.3), top=Inches(1.45))
drop_ac(s26, 'TextBox 5')
math_box(s26, 9.75, 1.4, 3.4, 5.5, [
    [t('Ngoại vi của DSP', **H16)],
    b15(t('ADC 12 bit (mã 0–4095): 3 kênh ', **T15), m(Sub('i', 's'), **T15), t(' (dòng phía lưới, trước ', **T15),
        m(Sub('L', 'g'), **T15), t('), ', **T15), m(Sub('e', 'n'), **T15), t(', ', **T15),
        m(udc_, **T15), t('; ePWM phát SOC tại CTR = 0', **T15)),
    b15(t('ePWM1, ePWM2: 20 kHz, đếm lên–xuống, TBPRD = 2500; CMPA nạp qua thanh ghi đệm', **T15)),
    [{'space_before': 8}, t('Hai chu kỳ trích mẫu', **H16)],
    b15(m(Ts_, **T15), t(' = 50 µs (ngắt ADC): SOGI-PLL, PR + khử hài, chia ', **T15), m(udc_, **T15), t(', ghi CMPA', **T15)),
    b15(m(Tv_, **T15), t(' = 1 ms = 20', **T15), m(Ts_, **T15), t(' (CPU timer): PI điện áp; ', **T15),
        m(Im_, **T15), t(' giữ nguyên giữa hai lần cập nhật', **T15)),
    [{'space_before': 8}, t('Vòng áp chậm (', sz=1400, italic=True), m(Sub('f', 'c'), sz=1400), t(' = 6,85 Hz) ⇒ ', sz=1400, italic=True),
     m([Frac(Sub('f', 'v'), Sub('f', 'c')), N('≈146')], sz=1400), t(', vẫn đủ lớn; giảm tải cho ngắt', sz=1400, italic=True)],
])
notes(s26,
      '[Chỉ: phần mạch lực phía trên] Đây là sơ đồ cấu trúc điều khiển ở Phần 3, ghép với cầu H và bộ lọc LCL, và đánh dấu phần nằm trong DSP bằng khung xanh.\n'
      '[Chỉ: ba ký hiệu ADC] Ba đại lượng đo là dòng lưới i_s (cảm biến ngay sau nguồn lưới, trước L_g), áp lưới e_n và áp một chiều u_dc. '
      'Mỗi kênh qua ADC 12 bit; ePWM phát lệnh bắt đầu chuyển đổi tại đáy bộ đếm, CTR = 0.\n'
      '[Chỉ: khối ePWM] ePWM1 và ePWM2 chạy 20 kHz, đếm lên–xuống với TBPRD = 2500; giá trị so sánh ghi vào thanh ghi đệm, có hiệu lực ở chu kỳ sau.\n'
      '[Chỉ: dòng chữ dưới khung và khung xanh lá] Có hai chu kỳ trích mẫu. Ngắt ADC mỗi T_s = 50 µs chạy SOGI-PLL, PR dòng với khử hài, khối chia và ghi CMPA. '
      'Vòng áp, khung xanh lá, chạy mỗi T_v = 1 ms, tức 20 chu kỳ T_s, theo CPU timer; I_m* được giữ nguyên giữa hai lần cập nhật. '
      'Vòng áp có tần số cắt 6,85 Hz nên tần số lấy mẫu 1 kHz vẫn lớn gấp khoảng 146 lần.')

# ---- Slide 27: gian do thoi gian ----
s27 = S[25]
rep_m(s27, [('cho mọi mạch vòng', 'cho vòng dòng, PLL; vòng áp mỗi Tv = 1 ms = 20Ts')])
notes(s27,
      '[Chỉ: mũi tên đỏ từ ô "tính m_k" tới CMPA; khoảng T_d ở dưới]\n'
      'Mỗi chu kỳ T_s: tại đáy bộ đếm, ADC lấy mẫu dòng i_s(k), nên đọc đúng dòng trung bình, không dính gợn đóng cắt. '
      'Ngắt tính m_k, ghi vào thanh ghi đệm, và chỉ có hiệu lực ở chu kỳ sau – như mũi tên đỏ.\n'
      'Vì vậy trễ tổng là 1 chu kỳ tính toán cộng nửa chu kỳ PWM, T_d = 1,5T_s = 75 µs, đúng trễ đã dùng khi thiết kế PR ở Phần 3.\n'
      'Vòng áp không nằm trong mỗi ngắt: cứ 20 chu kỳ T_s, tức T_v = 1 ms, mới cập nhật I_m* một lần.')

# ---- Slide 29: Tustin, bang fs/f ----
s29 = S[27]
tb29 = table_by(s29, 'Bang fs/f'); r29 = tb29.findall(ANS + 'tr')
cells(r29[1], [None, '500 Hz', '40'])
r29n = add_row_after(tb29, r29[2])
cells(r29n, ['Khử hài bậc 3, 5, 7', '150–350 Hz', '133–57'])
cells(r29[4], ['Vòng áp (lấy mẫu Tv = 1 ms)', '6,85 Hz', '146 (fv/f)'])
rows_h(tb29, 0.4); move(s29, 'Bang fs/f', y=3.85)
set_para(shp_el(s29, 'TextBox 6'), 0, '⇒ Mọi khâu dùng Tustin: PR, khử hài, SOGI, PLL với Ts = 50 µs; PI áp với Tv = 1 ms')
notes(s29,
      '[Chỉ: công thức hình thang] Nhóm dùng Tustin, tức xấp xỉ tích phân hình thang. Tustin ánh xạ nửa trái mặt phẳng s vào trong đường tròn đơn vị, '
      'nên bộ liên tục ổn định thì bản số cũng ổn định, và khâu cộng hưởng giữ nguyên độ tắt dần.\n'
      '[Chỉ: bảng fs/f] Điều kiện dùng là f_s/f > 10. Vòng dòng cắt ở 500 Hz cho tỉ số 40; khâu khử hài bậc 7 ở 350 Hz cho 57; '
      'vòng áp lấy mẫu 1 kHz, cắt ở 6,85 Hz, cho 146. Mọi tỉ số đều lớn hơn 10.\n'
      '[Chỉ: dòng cuối] Vì vậy PR, khử hài, SOGI và PLL dùng Tustin với T_s = 50 µs, còn PI áp dùng Tustin với T_v = 1 ms.')

# ---- Slide 30: PI ap so (T_v) ----
s30 = S[28]
drop_ac(s30, 'TextBox 5'); drop_ac(s30, 'TextBox 6')
ek = lambda k: [I('e'), N('(' + k + ')')]
Imk = lambda k: [Im_, N('(' + k + ')')]
math_box(s30, 0.45, 1.45, 6.1, 5.4, [
    [t('Sai phân Tustin dạng gia số, chu kỳ ', **HB), m(Tv_, sz=1800), t(' = 1 ms', **HB)],
    [{'space_before': 4}, m(Imk('k') + [N('=')] + Imk('k−1'), sz=1600)],
    [m([N('   +'), Sub('K', 'p'), N('[')] + ek('k') + [N('−')] + ek('k−1') + [N(']+'), Frac([Sub('K', 'i'), Tv_], N('2')), N('[')]
       + ek('k') + [N('+')] + ek('k−1') + [N(']')], sz=1600)],
    [m(ek('k') + [N('='), Sup(udc_, N('*')), N('(k)−'), udc_, N('(k)')], sz=1600)],
    [{'space_before': 6}, m([Sub('G', 'PI'), N('(z)='), Frac([N('0,228422−0,223899'), Sup('z', N('−1'))], [N('1−'), Sup('z', N('−1'))])], sz=1600)],
    [{'space_before': 10}, t('Chọn ', **HB), m(Tv_, sz=1800), t(' = 1 ms = 20', **HB), m(Ts_, sz=1800)],
    b15(t('Vòng áp cắt 6,85 Hz ⇒ ', **T15), m([Frac(Sub('f', 'v'), Sub('f', 'c')), N('≈146≫10')], **T15)),
    b15(t('Bode số: PM 63,7° (liên tục 64,9°), GM 35,2 dB', **T15)),
    [{'space_before': 10}, t('Chống bão hòa tích phân', **HB)],
    b15(t('Giới hạn ', **T15), m([Imk('k'), N('∈[−20; 20] A')], **T15), t(' (âm: nghịch lưu) rồi lưu giá trị đã giới hạn', **T15)),
])
math_box(s30, 6.85, 1.45, 6.1, 5.0, [
    [t('Chuẩn hóa (tr. 45–46)', **HB)],
    b15(t('Chia theo giá trị lớn nhất của mạch đo: ', **T15), m([Sub('U', UDB), N('=500 V, '), Sub('I', 'b'), N('=20 A')], **T15)),
    [{'space_before': 6, 'align': 'ctr'}, t('heso_P = ', sz=1600), m([Frac([Sub('K', 'p'), Sub('U', UDB)], Sub('I', 'b')), N('=5,654')], sz=1600)],
    [{'space_before': 6, 'align': 'ctr'}, t('heso_I = ', sz=1600), m([Frac([Sub('K', 'i'), Tv_, Sub('U', UDB)], Sub('I', 'b')), N('=0,1131')], sz=1600)],
    b15(t('Trong sai phân dùng heso_I/2·[', **T15), m([I('e'), N('(k)+'), I('e'), N('(k−1)')], **T15), t(']', **T15)),
    b15(t('Giới hạn ', **T15), m([Sup(Sub('I', 'm'), N('*,dsp')), N('∈[−1; 1]')], **T15), t(' (= ±20 A)', **T15)),
    b15(m(Im_, **T15), t(' giữ nguyên trong 20 lần ngắt ', **T15), m(Ts_, **T15), t(' giữa hai lần cập nhật', **T15)),
])
notes(s30,
      '[Chỉ: phương trình sai phân bên trái] PI áp ở dạng gia số sau khi thay Tustin, nhưng chu kỳ lấy mẫu là T_v = 1 ms chứ không phải T_s. '
      'Hàm truyền số G_PI(z) = (0,228422 − 0,223899 z⁻¹)/(1 − z⁻¹).\n'
      '[Chỉ: phần Chọn T_v] Vòng áp cắt ở 6,85 Hz nên lấy mẫu 1 kHz vẫn gấp 146 lần; Bode số cho PM 63,7°, so với 64,9° ở bản liên tục.\n'
      '[Chỉ: chống bão hòa] I_m* giới hạn trong ±20 A, giá trị âm ứng với nghịch lưu, rồi lưu giá trị đã giới hạn để tích phân không tăng mãi.\n'
      '[Chỉ: bên phải] Chuẩn hóa theo 500 V và 20 A: heso_P = 5,654, heso_I = K_i·T_v·U_dc,b/I_b = 0,1131. '
      'Giữa hai lần cập nhật, I_m* được giữ nguyên trong 20 lần ngắt dòng.')

# ---- Slide 31: PR so + khu hai ----
s31 = S[29]
rep_m(s31, [('0,273209', '0,111497'), ('10931', '4461'), ('1771', '714')])
move(s31, 'Straight Connector 4', cy=3.75)
math_box(s31, 0.45, 5.3, 12.5, 1.6, [
    [t('Khử hài bậc ', **H16), m(I('k'), sz=1600), t(' = 3, 5, 7: cùng dạng biquad với ', **H16),
     m([Sub('K', KIRK), N('='), Sub('K', 'ir'), N('/'), I('k'), N(', '), Sub('ω', 'k'), N('='), I('k'), Sub('ω', '1')], sz=1600),
     t(', cộng song song: ', **H16), m([us_, N('='), Sub('K', 'pr'), I('e'), N('+'), Sub('y', 'r'), N('+'), Sub('y', '3'), N('+'), Sub('y', '5'), N('+'), Sub('y', '7')], sz=1600)],
    b15(m(I('k'), **T15), t(' = 3:  b0 = 0,037147;  a1 = −1,997467;  a2 = 0,999686;  đỉnh 150 → 149,97 Hz', **T15)),
    b15(m(I('k'), **T15), t(' = 5:  b0 = 0,022266;  a1 = −1,993528;  a2 = 0,999686;  đỉnh 250 → 249,87 Hz', **T15)),
    b15(m(I('k'), **T15), t(' = 7:  b0 = 0,015881;  a1 = −1,987635;  a2 = 0,999687;  đỉnh 350 → 349,65 Hz (lệch 0,1% ≪ dải ±0,5 Hz)', **T15)),
])
notes(s31,
      '[Chỉ: biquad bên trái] PR sau Tustin thành một khâu biquad, b0 = 0,1115, a1 = −1,9994, a2 = 0,9997, với K_r = 2K_ir·ω_PRc = 4461.\n'
      '[Chỉ: méo tần số bên phải] Đỉnh cộng hưởng chỉ dời từ 50 Hz về 49,999 Hz, rất nhỏ so với dải ±0,5 Hz, '
      'và khuếch đại tại 50 Hz là 714, bằng bản liên tục, nên không cần hiệu chỉnh trước.\n'
      '[Chỉ: phần khử hài phía dưới] Ba khâu khử hài bậc 3, 5, 7 có cùng dạng biquad, hệ số K_ir/k, cộng song song vào đầu ra PR. '
      'Tần số càng cao thì méo Tustin càng lớn, nhưng bậc 7 cũng chỉ dời từ 350 về 349,65 Hz, vẫn nằm trong dải ±0,5 Hz, nên cũng không cần hiệu chỉnh.')

# ---- Slide 33: bang he so ----
s33 = S[31]
tb33 = table_by(s33, 'Bang he so'); r33 = tb33.findall(ANS + 'tr')
cells(r33[1], [None, None, '5,654; 0,1131 (Tv = 1 ms)'])
rep_m(s33, [('[1,40626; −2,78745; 1,38154]', '[0,204508; −0,398993; 0,194534]')])
r33n = add_row_after(tb33, r33[2])
cell_set(r33n, 0, [t('Khử hài 3, 5, 7', sz=1600)])
cell_set(r33n, 1, [m([Sub('b', '0'), N('·'), Sub('I', 'b'), N('/'), Sub('U', 'b'), N(' ('), Sub('b', '1'), N('=0, '), Sub('b', '2'), N('=−'), Sub('b', '0'), N(')')], sz=1600)])
cell_set(r33n, 2, [t('1,651·10⁻³; 9,896·10⁻⁴; 7,058·10⁻⁴', sz=1600)])
move(s33, 'TextBox 5', y=5.15)
notes(s33,
      '[Có thể bỏ nếu thiếu thời gian] Bảng hệ số đã chuẩn hóa, sẵn sàng nạp vào chương trình. '
      'PI áp: 5,654 và 0,1131 với T_v = 1 ms. PR: tử số đã nhân I_b/U_b, mẫu số giữ nguyên. Ba khâu khử hài chỉ khác b0.\n'
      'ePWM đếm lên–xuống, TBPRD = 2500; ví dụ m = 0,778 thì CMPA = 2222, CMPB = 278. Độ phân giải 1/2500, tức khoảng 0,32 V phía xoay chiều.')

# ---- Slide 34: on dinh ban so ----
s34 = S[32]
replace_pic(s34, 'fig5_current_loop_z.png', os.path.join(DES, 'fig5_current_loop_z.png'), width=Inches(4.9), left=Inches(0.35), top=Inches(1.4))
tb34 = table_by(s34, 'Bang on dinh'); r34 = tb34.findall(ANS + 'tr')
cells(r34[1], ['Dòng – liên tục: (PR + khử hài)·LCL, trễ 1,5Ts', '548 Hz', '48,0°', '11,9 dB'])
cells(r34[2], ['Dòng – số: Tustin · z⁻¹ · ZOH{LCL}', '547 Hz', '48,1°', '12,3 dB'])
cells(r34[3], ['Áp – PI Tustin, Tv = 1 ms', '6,85 Hz', '63,7°', '35,2 dB'])
cells(r34[4], ['Áp – liên tục (đối chiếu)', '6,85 Hz', '64,9°', '43,5 dB'])
drop_ac(s34, 'TextBox 5')
Gz = lambda nm: [Sub('G', nm), N('(z)')]
math_box(s34, 5.43, 5.0, 7.6, 1.8, [
    [m([Sub('L', 'i'), N('(z)=[')] + Gz('PR') + [N('+')] + Gz('KH') + [N(']·'), Sup('z', N('−1')), N('·ZOH{'), Sub('G', 'LCL'), N('(s)}')], sz=1600),
     t('  — LCL đầy đủ, không xấp xỉ', sz=1400, italic=True)],
    [t('Tustin cho bộ điều khiển; ', sz=1400), m(Sup('z', N('−1')), sz=1400), t(': 1 chu kỳ tính toán; ZOH: PWM giữ giá trị (≈ 0,5', sz=1400),
     m(Ts_, sz=1400), t('). Cực vòng kín: max|p| = 0,996 < 1 ⇒ ổn định', sz=1400)],
])
set_para(shp_el(s34, 'TextBox 7'), 0, 'Bản số khớp liên tục (PM 48,1° / 48,0°) ⇒ giả thiết trễ 1,5Ts đúng')
move(s34, 'TextBox 7', y=4.25)
notes(s34,
      '[Chỉ: Bode bên trái] Đây là Bode vòng dòng của bản số: bộ PR và khử hài đã rời rạc Tustin, nhân trễ tính toán z⁻¹ và đối tượng LCL đầy đủ rời rạc bằng ZOH.\n'
      '[Chỉ: bảng] Vòng dòng liên tục với LCL và khử hài: 548 Hz, PM 48,0°, GM 11,9 dB. Bản số: 547 Hz, PM 48,1°, GM 12,3 dB — gần như trùng. '
      'Cực vòng kín lớn nhất có môđun 0,996, nhỏ hơn 1, nên hệ ổn định.\n'
      'Vòng áp với PI Tustin T_v = 1 ms: 6,85 Hz, PM 63,7°, GM 35,2 dB; so với liên tục 64,9°, chỉ giảm khoảng 1° do lấy mẫu chậm hơn. PLL: 31,2 Hz, PM 65,1°.\n'
      '[Chỉ: dòng chữ dưới bảng] Bản số khớp bản liên tục, nên giả thiết trễ 1,5T_s khi thiết kế ở Phần 3 là đúng.')

# ---- Slide 35: mo hinh so ----
s35 = S[33]
replace_pic(s35, 'sim5_model_ctrl.png', os.path.join(SIM, 'sim9d_model_ctrl.png'), width=Inches(8.0))
tb35 = shp_el(s35, 'TextBox 5')
set_para(tb35, 2, 'Hai khối kích sườn: dsp_isr.m mỗi Ts = 50 µs (SOGI-PLL, PR + khử hài), dsp_vloop.m mỗi Tv = 1 ms (PI áp); float32, biến pu')
set_para(tb35, 5, 'Mạch lực LCL, kịch bản như Phần 4')
set_para(tb35, 6, 'Khởi động không giật: nạp trước trạng thái PR bằng −e_n (lấy từ SOGI) khi cho phép PWM')
notes(s35,
      '[Chỉ: chuỗi ADC bên trái] Mỗi kênh đo qua khối lấy mẫu, hệ số, offset 2048, lượng tử 12 bit và giới hạn 0–4095, giống ADC thật.\n'
      '[Chỉ: hai khối ở giữa] Bộ điều khiển chia hai khối kích sườn: khối trên là ngắt dòng, kích mỗi 50 µs bởi SOC tại CTR = 0, chạy SOGI-PLL, PR và khử hài; '
      'khối dưới là vòng áp, kích mỗi 1 ms bởi CPU timer. Cả hai viết bằng float32 theo đơn vị tương đối.\n'
      '[Chỉ: khối 1/z và ePWM] Thanh ghi so sánh nạp chậm một chu kỳ, rồi vào ePWM 16 bit.\n'
      'Mạch lực LCL và các kịch bản giữ như Phần 4. Riêng bản số có thêm nạp trước trạng thái PR khi khởi động, trình bày ở cuối phần này.')

# ---- Slide 36: chat luong dong luoi ----
s36 = S[34]
p36 = replace_pic(s36, 'sim5c_cmp_spectrum.png', os.path.join(SIM, 'sim9x_cmp_spectrum.png'), width=Inches(7.3), top=Inches(1.38))
p36.left = int((prs.slide_width - p36.width) / 2)
tb36 = table_by(s36, 'Bang so lien tuc'); r36 = tb36.findall(ANS + 'tr')
cells(r36[0], [None, None, None, 'Liên tục – lưới méo', 'Số – lưới méo'])
cells(r36[1], [None, '3,38', '3,33', '3,37', '3,58'])
cells(r36[2], [None, '3,19 / 0,04 / 0,03', '3,14 / 0,08 / 0,01', '3,19 / 0,47 / 0,66', '3,00 / 0,55 / 0,86'])
cells(r36[3], [None, '1,78', '1,75', '1,60', '1,58'])
cells(r36[4], [None, '0,9989', '0,9989', '0,9970', '0,9965'])
rows_h(tb36, 0.32); move(s36, 'Bang so lien tuc', y=4.68)
move(s36, 'TextBox 6', y=6.3)
set_para(shp_el(s36, 'TextBox 6'), 0, 'Số ≈ liên tục: TDD 3,33 / 3,38% (lưới 220 V), 3,58 / 3,37% (lưới méo, có khử hài); mọi bậc dưới giới hạn IEEE 1547')
set_para(shp_el(s36, 'TextBox 6'), 1, 'Bản số có thêm hài bậc cao (11–21, ≤ 0,86%) do lấy mẫu và trễ; H3 do gợn 100 Hz qua PI áp, như liên tục')
notes(s36,
      '[Chỉ: phổ bên trái – lưới 220 V] Cột cam là bộ điều khiển liên tục, cột xanh là bộ điều khiển số. Hài chủ yếu là bậc 3, hai cột gần bằng nhau; TDD 3,38% và 3,33%.\n'
      '[Chỉ: phổ bên phải – lưới méo] Có thêm bậc 5 và 7 nhưng đã được khâu khử hài nén dưới 1%; TDD 3,37% và 3,58%. Mọi cột đều dưới đường giới hạn IEEE 1547.\n'
      '[Chỉ: bảng] Lưới 220 V: H3 3,19% và 3,14%, lệch pha 1,78° và 1,75°, PF đều 0,9989. Lưới méo: H3/H5/H7 = 3,19/0,47/0,66% so với 3,00/0,55/0,86%, PF 0,9970 và 0,9965.\n'
      '[Chỉ: hai dòng chữ] Bản số gần như bằng bản liên tục; khác biệt là vài hài bậc cao, 11 đến 21, dưới 0,9%, do lấy mẫu và trễ. H3 vẫn do gợn 100 Hz qua PI áp.')

# ---- Slide 37: dap ung dong ----
s37 = S[35]
replace_pic(s37, 'sim5d_cmp_loadstep_cao.png', os.path.join(SIM, 'sim9x_cmp_loadstep.png'),
            width=Inches(7.9), left=Inches(2.7), top=Inches(3.4))
tb37 = table_by(s37, 'Bang dong so'); r37 = tb37.findall(ANS + 'tr')
cells(r37[1], [None, '17,1 V', '17,2 V'])
cells(r37[2], [None, '120 ms', '119 ms'])
cells(r37[3], [None, '17,6 V', '17,6 V'])
r37a = add_row_after(tb37, r37[3]); cells(r37a, ['Vọt áp khi đảo chiều 3 kW', '58,2 V', '58,4 V'])
r37b = add_row_after(tb37, r37a); cells(r37b, ['Về ±1% sau đảo chiều', '217 ms', '214 ms'])
rows_h(tb37, 0.3); move(s37, 'Bang dong so', x=0.6, y=1.45)
move(s37, 'TextBox 7', x=7.0, y=1.55, cx=6.0, cy=1.8)
set_para(shp_el(s37, 'TextBox 7'), 0, 'Đáp ứng động trùng liên tục: vòng áp 6,85 Hz, vòng dòng 500 Hz ≪ fs = 20 kHz')
set_para(shp_el(s37, 'TextBox 7'), 1, 'PI áp lấy mẫu Tv = 1 ms vẫn cho sụt/vọt và thời gian hồi phục như liên tục, cả khi nghịch lưu')
notes(s37,
      '[Chỉ: bảng] Nhảy tải 50→100%: sụt 17,1 V ở bản liên tục và 17,2 V ở bản số, về ±1% sau 120 và 119 ms. Vọt áp khi giảm tải đều 17,6 V. '
      'Khi đảo chiều 3 kW sang nghịch lưu: vọt 58,2 V và 58,4 V, về ±1% sau 217 và 214 ms.\n'
      '[Chỉ: đồ thị] Đường số màu xanh đè lên đường liên tục màu cam ở cả hai lần nhảy tải.\n'
      '[Chỉ: dòng chữ] Đáp ứng động trùng vì vòng áp 6,85 Hz và vòng dòng 500 Hz đều rất nhỏ so với 20 kHz; '
      'PI áp chỉ lấy mẫu mỗi 1 ms nhưng vẫn cho kết quả như liên tục.')

# ---- Slide 38: luong tu ADC ----
s38 = S[36]
tb38 = table_by(s38, 'Bang ADC'); r38 = tb38.findall(ANS + 'tr')
cells(r38[1], [None, '3,37%', '3,19 / 0,47 / 0,66', '1,60°', '0,87 A'])
cells(r38[2], [None, '3,58%', '3,00 / 0,55 / 0,86', '1,58°', '1,37 A'])
cells(r38[3], [None, '3,49%', '3,04 / 0,54 / 0,81', '1,59°', '1,24 A'])
tb38e = shp_el(s38, 'TextBox 5')
set_para(tb38e, 0, 'Lượng tử ADC 12 bit chỉ làm TDD tăng 0,09% (3,58 so với 3,49%): không đáng kể')
set_para(tb38e, 1, 'Chênh lệch số – liên tục (≈ 0,1–0,2% TDD) do lấy mẫu, trễ 1,5Ts và méo tần số của các khâu khử hài')
set_para(tb38e, 2, '⇒ Số hóa không làm thay đổi kết luận của Phần 4: hài còn lại chủ yếu là bậc 3 do gợn 100 Hz')
notes(s38,
      '[Chỉ: bảng, từng dòng] So sánh ở lưới méo, 100% tải, có khử hài. Liên tục: TDD 3,37%, H3/H5/H7 = 3,19/0,47/0,66%, sai lệch dòng lớn nhất 0,87 A. '
      'Số với ADC 12 bit: 3,58%, 3,00/0,55/0,86%, 1,37 A. Số không lượng tử: 3,49%, 3,04/0,54/0,81%, 1,24 A.\n'
      '[Chỉ: dòng chữ] Lượng tử ADC chỉ thêm 0,09% TDD. Chênh lệch với bản liên tục khoảng 0,1 đến 0,2% là do lấy mẫu, trễ và méo tần số. '
      'Kết luận của Phần 4 giữ nguyên: hài còn lại chủ yếu là bậc 3 do gợn 100 Hz.')

# ---- Slide moi sau 38: khoi dong khong giat ----
pos = list(prs.slides).index(s38) + 1
s39 = new_slide_like(s38, pos, ['Title 1', 'Slide Number Placeholder 6', 'TextBox 3'])
set_text(shape(s39, 'TextBox 3'), 'Khởi động không giật: nạp trước trạng thái bộ PR (chỉ ở bản số)')
s39.shapes.add_picture(os.path.join(SIM, 'sim9d_startup_bumpless.png'), Inches(0.35), Inches(1.42), height=Inches(5.3))
math_box(s39, 9.1, 1.45, 4.0, 5.4, [
    [t('Vấn đề', **HB)],
    b15(t('Cho phép PWM tại ', **T15), m(Sub('t', 'en'), **T15), t(': PR bắt đầu từ 0 ⇒ ', **T15), m([us_, N('≈0')], **T15),
        t(' trong khi ', **T15), m(Sub('e', 'n'), **T15), t(' ≈ 311 V ⇒ xung dòng 37,3 A', **T15)),
    [{'space_before': 8}, t('Giải pháp', **HB)],
    b15(t('Ở mẫu đầu tiên, nạp trạng thái biquad PR để dao động tự do của nó bằng ', **T15), m([N('−'), Sub('e', 'n')], **T15),
        t(' (lấy từ SOGI):', **T15)),
    [{'align': 'ctr'}, m([Sub('s', '1'), N('=−'), I('v'), N('′(k),  '), Sub('s', '2'), N('='), Sub('a', '2'), I('v'), N('′(k−1)')], sz=1500)],
    b15(t('⇒ ', **T15), m([us_, N('='), Sub('e', 'n')], **T15), t(' ngay từ mẫu đầu', **T15)),
    [{'space_before': 8}, t('Kết quả (lưới méo)', **HB)],
    b15(m([Abs(Sub('i', 's')), N('max')], **T15), t(': 37,3 A → 11,4 A (< 20 A)', **T15)),
    b15(t('Dòng bám ', **T15), m(Sup(Sub('i', 's'), N('*')), **T15), t(' sau khoảng một chu kỳ lưới', **T15)),
])
notes(s39,
      '[Chỉ: đồ thị trên] Khi cho phép PWM ở 0,1 s, bộ PR bắt đầu từ trạng thái 0 nên điện áp đặt u_s* gần bằng 0, trong khi áp lưới đang khoảng 311 V. '
      'Hiệu điện áp đặt lên bộ lọc làm dòng vọt tới 37,3 A.\n'
      '[Chỉ: phần Giải pháp] Bộ PR là một bộ dao động; ở mẫu đầu tiên nhóm nạp hai biến trạng thái của biquad sao cho dao động tự do của nó bằng −e_n, '
      'lấy từ đầu ra v′ của SOGI ở mẫu k và k−1. Nhờ vậy u_s* bằng e_n ngay từ mẫu đầu.\n'
      '[Chỉ: đồ thị dưới] Dòng lớn nhất còn 11,4 A, dưới giới hạn 20 A, và bám dòng đặt sau khoảng một chu kỳ. '
      'Kỹ thuật này chỉ dùng ở bản số, vì trên DSP ta truy cập trực tiếp được trạng thái của bộ điều khiển.')

# ---- Phu luc E: gia ma (2 ngat: T_s va T_v) ----
sE = S[41]
code = [
    '__interrupt void adca_isr(void)                // SOC tại CTR = 0, mỗi Ts = 50 us',
    '{  is  = (AdcResult.IS - 2048.0f)*(2.0f/4096);  en = (AdcResult.EN - 2048.0f)*(2.0f/4096);',
    '   udc = AdcResult.UDC*(1.0f/4096);                       // pu: I_b, U_b, Udc_b',
    '   sd1 = sd;  sd = BIQUAD(&sogiD, en);  sq = BIQUAD(&sogiQ, en);   // SOGI Tustin',
    '   s = __sinpuf32(th);  c = __cospuf32(th);  eps = (sd*c + sq*s)/(sd*s - sq*c);',
    '   y = SAT(y + kpp*(eps - eps1) + 0.5f*kip*(eps + eps1), dwmax);  eps1 = eps;',
    '   f_old = f;  f = f0 + y;  th += 0.5f*TsFb*(f + f_old);  if (th >= 1) th -= 1;',
    '   if (!pwm_on) { reset_ctrl(); first = 1; CMPA = CMPB = 0; return; }',
    '   if (first) { prRes.s1 = -sd; prRes.s2 = a2*sd1; first = 0; }  // nạp trước PR',
    '   e  = Im*s - is;                                        // Im: từ vòng áp',
    '   us = -(kp*e + BIQUAD(&prRes, e) + BIQUAD(&hc3, e) + BIQUAD(&hc5, e) + BIQUAD(&hc7, e));',
    '   m  = __fsat(us*Ub_Udcb/fmaxf(udc, udc_min), 1, -1);     // chia u_dc',
    '   EPwm1Regs.CMPA.bit.CMPA = (1 + m)*0.5f*TBPRD;          // nạp shadow -> chu kỳ sau',
    '   EPwm2Regs.CMPA.bit.CMPA = (1 - m)*0.5f*TBPRD;  }',
    '__interrupt void cpu_timer0_isr(void)          // mỗi Tv = 1 ms = 20 Ts',
    '{  ev = vref - udc;                                       // PI áp Tustin với Tv',
    '   Im = SAT(Im + kpv*(ev - ev1) + 0.5f*kiv*(ev + ev1), 1);  ev1 = ev;  }   // [-1, 1] pu',
]
tbE = shape(sE, 'TextBox 4')._element
psE = [p for p in tbE.iter(ANS + 'p')]
txb = psE[0].getparent()
while len(psE) < len(code):
    n_ = copy.deepcopy(psE[-1]); psE[-1].addnext(n_); psE.append(n_)
for p_, s_ in zip(psE, code):
    rs = p_.findall(ANS + 'r'); rs[0].find(ANS + 't').text = s_
    for r_ in rs[1:]:
        p_.remove(r_)
for p_ in psE[len(code):]:
    txb.remove(p_)
notes(sE,
      '[Chỉ nói nếu thầy hỏi] Có hai ngắt. Ngắt ADC chạy mỗi 50 µs: đọc ADC và chuẩn hóa, chạy SOGI-PLL, nạp trước PR ở mẫu đầu tiên, '
      'tính PR và ba khâu khử hài, chia u_dc rồi ghi giá trị so sánh cho ePWM. '
      'Ngắt CPU timer chạy mỗi 1 ms: PI điện áp, cập nhật I_m* dùng cho 20 lần ngắt dòng tiếp theo.')


# ======================= Phan 6: ket luan (so lieu v9) =======================
s40 = S[37]
tb40 = table_by(s40, 'Bang ket luan'); r40 = tb40.findall(ANS + 'tr')
C15 = dict(sz=1500)
fc_ = Sub('f', 'c')


def cell_paras(row, c, paras):
    fill_textbox(row.findall(ANS + 'tc')[c], paras)


cell_paras(r40[1], 1, [[t('Mô hình trung bình; hàm truyền vòng dòng (lọc L để thiết kế, LCL để kiểm tra), vòng áp', **C15)]])
cell_paras(r40[2], 1, [
    [t('PR dòng: ', **C15), m([fc_, N('=500 Hz')], **C15), t(', PM = 60° (tính trễ 1,5', **C15), m(Ts_, **C15),
     t('); khử hài bậc 3, 5, 7 với ', **C15), m([Sub('K', KIRK), N('='), Sub('K', 'ir'), N('/'), I('k')], **C15)],
    [t('PI áp gán cực: ', **C15), m([I('ξ'), N('=0,707, '), Sub('f', 'n'), N('=4,5 Hz, '), fc_, N('≈6,85 Hz')], **C15), t('; SOGI-PLL 20 Hz', **C15)],
])
cell_paras(r40[3], 1, [
    [m(Sub('V', 'dc'), **C15), t(' = 400 V; PF = 0,999; TDD 3,38% < 5%, từng bậc đạt IEEE 1547', **C15)],
    [t('Nhảy tải 50 ↔ 100%: lệch 17,1 / 17,6 V (< 5%), hồi phục 0,12 s; lưới ±10%: TDD ≤ 3,34%', **C15)],
    [t('Lưới méo (THD áp 7,1%): TDD 3,37% nhờ khử hài; nghịch lưu: P = −1988 W, PF = −0,999; tần số ±1%: TDD ≤ 3,48%', **C15)],
])
cell_paras(r40[4], 1, [
    [t('ADC 12 bit, float32, Tustin; vòng dòng ', **C15), m([Ts_, N('=50 μs')], **C15), t(', vòng áp ', **C15),
     m([Tv_, N('=1 ms')], **C15), t('; khởi động 11,4 A', **C15)],
    [t('Trùng liên tục: TDD 3,33 / 3,38% (lưới 220 V), 3,58 / 3,37% (lưới méo); PM 48,1 / 48,0°', **C15)],
])
cell_text(r40[4], 0, 'Điều khiển số (DSP)')
drop_ac(s40, 'TextBox 5')
math_box(s40, 0.47, 5.55, 12.4, 1.2, [
    [t('Hạn chế và hướng phát triển', **HB)],
    b15(t('Hài bậc 3 (≈ 3,2%) do gợn 100 Hz của ', **T15), m(udc_, **T15),
        t(' trong dòng đặt → thêm lọc Notch 100 Hz; vọt áp 14,6% khi đảo chiều 3 kW', **T15)),
    b15(t('Chưa xét thời gian chết, sai lệch tham số L, C và kiểm chứng thực nghiệm trên DSP', **T15)),
])
notes(s40,
      '[Chỉ: bảng, từng dòng] Tóm lại, nhóm đã xây dựng mô hình trung bình và hàm truyền hai mạch vòng; bộ dòng thiết kế trên mô hình lọc L và kiểm tra với LCL đầy đủ.\n'
      'Bộ điều chỉnh: PR dòng cắt 500 Hz, PM 60° có tính trễ, thêm khử hài bậc 3, 5, 7; PI áp gán cực f_n 4,5 Hz, cắt 6,85 Hz; SOGI-PLL 20 Hz.\n'
      'Mô phỏng liên tục: V_dc 400 V, PF 0,999, TDD 3,38%, từng bậc đạt IEEE 1547; nhảy tải lệch dưới 5%; lưới méo TDD 3,37%; '
      'chế độ nghịch lưu trả gần 2 kW về lưới.\n'
      'Điều khiển số: vòng dòng 50 µs, vòng áp 1 ms; kết quả trùng bản liên tục, và khởi động không giật nhờ nạp trước PR.\n'
      '[Chỉ: phần Hạn chế] Hài bậc 3 khoảng 3,2% do gợn 100 Hz của u_dc nằm sẵn trong dòng đặt; có thể thêm lọc Notch 100 Hz. '
      'Hướng phát triển: xét thời gian chết, sai lệch tham số, và kiểm chứng trên DSP thật.')


# ======================= Gop y 6: rut gon thong so - gop slide 4 + 5, chi tiet chuyen xuong phu luc F, G =======================
s_par = S[4]                                   # "Tinh toan thong so mach luc"
s_lcl = list(prs.slides)[4]                    # "Thiet ke bo loc LCL" (slide 5 moi)
assert 'LCL' in shape(s_lcl, 'TextBox 7').text_frame.text

sP = new_slide_like(s_par, 3, ['Title 1', 'Slide Number Placeholder 5', 'TextBox 7'])
hP = shape(sP, 'TextBox 7'); set_text(hP, 'Tính toán thông số mạch lực và bộ lọc LCL')
hP.left = Inches(0.37); hP.width = Inches(12.59)
from pptx.enum.text import PP_ALIGN
hP.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# bang: chep cau truc bang tu slide 14 (Choice), Fallback dung ban chu thuong
ac_src = shp_el(S[13], 'Bang tham so')
ac = copy.deepcopy(ac_src)
gf_c = ac[0][0]
for c_ in gf_c.iter(P_NS + 'cNvPr'):
    c_.set('id', '90'); c_.set('name', 'Bang thong so mach luc')
tblc = gf_c.find('.//' + ANS + 'tbl')
rs_ = tblc.findall(ANS + 'tr')
for r_ in rs_[9:]:
    tblc.remove(r_)
for g_, w_ in zip(tblc.iter(ANS + 'gridCol'), (2.3, 3.85, 2.35)):
    g_.set('w', str(int(w_*EMU)))
sP.shapes._spTree.append(ac)
X14 = dict(sz=1400)
XB = dict(sz=1400, bold=True)
CP = [
    [[t('Thông số', **XB)], [t('Tiêu chí chọn', **XB)], [t('Tính → chọn', **XB)]],
    [[t('Tần số đóng cắt', **X14)], [t('Điều chế đơn cực: hài ở 2', **X14), m(Sub('f', 's'), **X14), t(' = 40 kHz', **X14)],
     [m([Sub('f', 's'), N('=20 kHz')], **X14)]],
    [[t('Dòng lưới', **X14)], [m([Sub('I', 's'), N('='), I('P'), N('/'), Sub('U', 's')], **X14), t('; lớn nhất ở lưới 198 V', **X14)],
     [t('9,09 A (đỉnh 12,86 A); max 14,28 A', **X14)]],
    [[t('Tụ DC ', **X14), m(Sub('C', 'dc'), **X14)], [t('Gợn ', **X14), m([I('Δ'), Sub('V', 'dc'), N('='), I('P'), N('/('), Sub('ω', '1'), Sub('C', 'dc'), Sub('V', 'dc'), N(')')], **X14), t(' ≤ 2%', **X14)],
     [t('≥ 1989 → 2200 μF', **X14)]],
    [[t('Cuộn phía cầu ', **X14), m(Sub('L', 'i'), **X14)], [t('Đập mạch dòng 20%: ', **X14), m([Sub('L', 'i'), N('='), Sub('V', 'dc'), N('/(8'), Sub('f', 's'), I('Δ'), I('I'), N(')')], **X14)],
     [t('0,97 → 1 mH', **X14)]],
    [[t('Tụ lọc ', **X14), m(Sub('C', 'f'), **X14)], [t('Công suất phản kháng 2,5%: ', **X14), m([Sub('C', 'f'), N('=0,025'), Sub('C', 'b')], **X14)],
     [t('3,29 → 3,3 μF', **X14)]],
    [[t('Cuộn phía lưới ', **X14), m(Sub('L', 'g'), **X14)], [t('Hài 2', **X14), m(Sub('f', 's'), **X14), t(' phía lưới còn 1%: ', **X14), m([Sub('L', 'g'), N('='), I('r'), Sub('L', 'i')], **X14)],
     [t('0,49 → 0,5 mH', **X14)]],
    [[t('Điện trở damping ', **X14), m(Sub('R', 'd'), **X14)], [m([Sub('R', 'd'), N('=1/(3'), Sub('ω', 'res'), Sub('C', 'f'), N(')')], **X14)],
     [t('3,35 → 3,3 Ω', **X14)]],
    [[t('Kiểm tra', **X14)], [m([Sub('f', 'res'), N('=4,8 kHz ∈ (10'), Sub('f', 'n'), N('; '), Sub('f', 's'), N('/2)')], **X14), t('; ', **X14),
                              m([Sub('m', 'max'), N('=0,853<1')], **X14)],
     [t('Đạt', sz=1400, bold=True, color='2E7D32')]],
]


def fill_tbl(tbl, data, fb):
    for r_, row in zip(tbl.findall(ANS + 'tr'), data):
        for tc, parts in zip(r_.findall(ANS + 'tc'), row):
            fill_textbox(tc, [[{'align': 'l'}] + parts], fallback=fb)


fill_tbl(tblc, CP, False)
fbk = ac[1]
for e in list(fbk):
    fbk.remove(e)
gf_f = copy.deepcopy(gf_c); fbk.append(gf_f)
fill_tbl(gf_f.find('.//' + ANS + 'tbl'), CP, True)
rows_h(tblc, 0.56); rows_h(gf_f.find('.//' + ANS + 'tbl'), 0.56)
move(sP, 'Bang thong so mach luc', x=0.3, y=1.45, cx=8.5)
sP.shapes.add_picture(os.path.join(DES, 'fig_lcl_filter.png'), Inches(9.05), Inches(1.45), width=Inches(4.0))
math_box(sP, 9.0, 3.75, 4.1, 3.1, [
    [t('Theo tài liệu Filter Design – PELAB', **H16)],
    b15(t('Cơ bản: ', **T15), m([Sub('Z', 'b'), N('=24,2 Ω; '), Sub('C', 'b'), N('=131,5 μF')], **T15)),
    b15(t('Chi tiết các bước: Phụ lục F, G', **T15)),
    [{'space_before': 10}, t('Điều khiển', sz=1600, bold=True, color=RED)],
    b15(t('Theo lọc L: ', **T15), m([I('L'), N('='), Sub('L', 'i'), N('+'), Sub('L', 'g'), N('=1,5 mH')], **T15)),
    b15(m([Sub('f', 'c'), N('=500 Hz≪'), Sub('f', 'res'), N('=4,8 kHz')], **T15), t('; mô phỏng với LCL đầy đủ', **T15)),
])
notes(sP,
      '[Chỉ: bảng, từ trên xuống] Theo góp ý của thầy, phần tính thông số được gom vào một bảng; công thức chi tiết để ở phụ lục F và G.\n'
      'Chọn f_s = 20 kHz, điều chế đơn cực nên hài đóng cắt nằm ở 40 kHz. Dòng lưới định mức 9,09 A, đỉnh 12,86 A; lớn nhất 14,28 A ở lưới 198 V.\n'
      'Tụ DC chọn theo gợn áp 100 Hz không quá 2%: cần ít nhất 1989 μF, chọn 2200 μF.\n'
      'Bộ lọc LCL theo tài liệu Filter Design của PELAB: L_i theo đập mạch dòng 20%, được 1 mH; C_f theo công suất phản kháng 2,5%, được 3,3 μF; '
      'L_g để hài 2f_s phía lưới còn 1%, được 0,5 mH; điện trở damping 3,3 Ω.\n'
      'Kiểm tra: tần số cộng hưởng 4,8 kHz nằm giữa 10f_n và f_s/2; hệ số điều chế lớn nhất 0,853 < 1 ở lưới 242 V.\n'
      '[Chỉ: dòng đỏ bên phải] Bộ điều khiển dòng thiết kế trên mô hình lọc L với L = 1,5 mH, tần số cắt 500 Hz, nhỏ hơn khoảng 10 lần tần số cộng hưởng; khi mô phỏng dùng LCL đầy đủ.')

# hai slide chi tiet -> phu luc F, G (truoc slide THANK YOU)
rep_m(s_par, [('(slide 5)', '(phụ lục G)')])
for sl_, sub_ in ((s_par, 'F. Tính toán thông số mạch lực'), (s_lcl, 'G. Thiết kế bộ lọc LCL (tài liệu Filter Design – PELAB)')):
    set_text(shape(sl_, 'Title 1'), 'Phụ lục')
    h_ = shape(sl_, 'TextBox 7'); set_text(h_, sub_); h_.left = Inches(0.37); h_.width = Inches(12.59)
    h_.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    lst = prs.slides._sldIdLst
    el = lst[list(prs.slides).index(sl_)]
    lst.remove(el); lst.insert(len(lst) - 1, el)
    notes(sl_, '[Phụ lục – chỉ nói nếu thầy hỏi]\n' + sl_.notes_slide.notes_text_frame.text)
notes(S[3], S[3].notes_slide.notes_text_frame.text.replace('cách tính ở hai slide sau', 'cách tính ở slide sau'))
notes(S[38], 'Các slide sau là tài liệu tham khảo và phụ lục: A – hàm truyền vòng áp; B, C – gợn 100 Hz và hài bậc 3; '
      'E – giả mã hai chương trình ngắt; F, G – tính toán thông số mạch lực và bộ lọc LCL. Em xin phép trình bày khi thầy cần.')

# ======================= Bo slide luong tu ADC (khong lien ket voi slide truoc/sau) =======================
_q = ' (kiểm chứng bằng mô phỏng ở cuối phần)'
_hit = [sl_ for sl_ in prs.slides if any(x.text and _q in x.text for x in mtexts(sl_._element))]
assert len(_hit) == 1, len(_hit)
rep_m(_hit[0], [(_q, '')])
_lst = prs.slides._sldIdLst
_el = _lst[list(prs.slides).index(s38)]
prs.part.drop_rel(_el.rId); _lst.remove(_el)

# ======================= Notes slide 1-40 theo kich ban 15 phut =======================
# Nguon: Kich_ban_toan_bo_15phut.md. "👉 x" -> "[Chỉ: x]", "🗣 "..."" -> loi noi; slide phu luc giu notes day du.
import re as _re
K15 = os.path.join(ROOT, 'Kich_ban_toan_bo_15phut.md')
_notes15, _cur = {}, None
for _ln in open(K15, encoding='utf-8').read().splitlines():
    if _ln.startswith('## Nếu'):
        _cur = None; continue
    _mm = _re.match(r'\*\*Slide (\d+) – .*?\*\*(.*)', _ln)
    if _mm:
        _cur = int(_mm.group(1)); _notes15[_cur] = ['[Bấm qua nếu thiếu thời gian]'] if 'bấm qua' in _mm.group(2) else []
        continue
    if _cur is None:
        continue
    if _ln.startswith('👉 '):
        _notes15[_cur].append('[Chỉ: ' + _ln[2:].strip().rstrip('.') + ']')
    elif _ln.startswith('🗣 "'):
        _s = _ln[3:].strip().rstrip('"')
        if _notes15[_cur] and _notes15[_cur][-1].startswith('[Chỉ:'):
            _notes15[_cur][-1] += ' ' + _s
        else:
            _notes15[_cur].append(_s)
_all = list(prs.slides)
assert sorted(_notes15) == list(range(1, 41)), sorted(_notes15)
for _n, _ls in _notes15.items():
    notes(_all[_n - 1], '\n'.join(_ls))

# ======================= Hinh draw.io co bo loc LCL (slide 3, 4, 5, 7, 27) =======================
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, 'design', 'drawio'))
from update_pptx_lcl import apply_lcl
apply_lcl(prs)

prs.save(DST)
print('Da luu', DST)
