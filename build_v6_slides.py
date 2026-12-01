# -*- coding: utf-8 -*-
"""Tao Active Rectifier_v6.pptx tu v5: tai nguon dong i_t, dao thu tu Mo hinh hoa / Cau truc, hinh moi."""
import copy, os, sys
from lxml import etree
from pptx import Presentation
from PIL import Image

ROOT = r'C:\Users\Admin\Desktop\EE4331\BTL_Active_rectifier'
SRC = os.path.join(ROOT, 'Active Rectifier_v5.pptx')
DST = os.path.join(ROOT, 'Active Rectifier_v6.pptx')
SIM = os.path.join(ROOT, 'simulation', 'figures')
DES = os.path.join(ROOT, 'design', 'figures')
MACH_LUC = os.path.join(DES, 'Mach_luc_chinh_luu_tich_cuc.drawio.png')
CAU_TRUC = os.path.join(DES, 'Cau_truc_dieu_khien.drawio.png')

NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math',
      'a14': 'http://schemas.microsoft.com/office/drawing/2010/main',
      'mc': 'http://schemas.openxmlformats.org/markup-compatibility/2006',
      'p': 'http://schemas.openxmlformats.org/presentationml/2006/main'}
A = '{%s}' % NS['a']
M = '{%s}' % NS['m']
log = []

prs = Presentation(SRC)
S = {i: s for i, s in enumerate(prs.slides, 1)}   # so slide theo thu tu v5


def not_fallback(el):
    return not any(etree.QName(x).localname == 'Fallback' for x in el.iterancestors())


def tnodes(sl):
    return [t for t in sl._element.iter(A + 't', M + 't') if not_fallback(t)]


def rep(n, pairs):
    """thay chuoi con trong tung nut a:t / m:t cua slide n (v5)"""
    for old, new in pairs:
        k = 0
        for t in tnodes(S[n]):
            if t.text and old in t.text:
                t.text = t.text.replace(old, new); k += 1
        if k == 0:
            log.append(f'!! slide {n}: khong thay "{old}"')


def tables(n):
    return [t for t in S[n]._element.iter(A + 'tbl') if not_fallback(t)]


def set_cell(n, r, c, text, ti=0):
    tc = tables(n)[ti].findall(A + 'tr')[r].findall(A + 'tc')[c]
    body = tc.find(A + 'txBody')
    ps = body.findall(A + 'p')
    for p in ps[1:]:
        body.remove(p)
    p = ps[0]
    plain = lambda e: [x for x in e.iter(A + 'rPr') if etree.QName(x.getparent()).localname == 'r'
                       and etree.QName(x.getparent()).namespace == NS['a']]
    cand = plain(tc) or plain(tc.getparent()) or plain(tc.getparent().getparent())
    rpr = cand[0] if cand else None
    for ch in list(p):
        if etree.QName(ch).localname not in ('pPr', 'endParaRPr'):
            p.remove(ch)
    r = etree.SubElement(p, A + 'r')
    if rpr is not None:
        r.append(copy.deepcopy(rpr))
    etree.SubElement(r, A + 't').text = text
    end = p.find(A + 'endParaRPr')
    if end is not None:
        p.remove(end); p.append(end)


def del_row(n, r, ti=0):
    tbl = tables(n)[ti]
    tbl.remove(tbl.findall(A + 'tr')[r])


def para_with(n, s):
    for t in tnodes(S[n]):
        if t.text and s in t.text:
            return next(x for x in t.iterancestors(A + 'p'))
    raise KeyError(f'slide {n}: {s}')


def para_text(n, s, text):
    """giu run dau tien (dinh dang), dat noi dung moi, xoa phan con lai (ca cong thuc)"""
    p = para_with(n, s)
    r0 = p.find(A + 'r')
    for ch in list(p):
        if ch is not r0 and etree.QName(ch).localname not in ('pPr', 'endParaRPr'):
            p.remove(ch)
    r0.find(A + 't').text = text


def replace_pic(n, name, path):
    sl = S[n]
    old = next(sh for sh in sl.shapes if sh.name == name)
    w, h = Image.open(path).size
    sc = min(old.width / w, old.height / h)
    nw, nh = int(w * sc), int(h * sc)
    left = old.left + (old.width - nw) // 2
    pic = sl.shapes.add_picture(path, left, old.top, nw, nh)
    pic.name = name
    old._element.addprevious(pic._element)
    old._element.getparent().remove(old._element)
    return pic


# ---------------- 1. Hinh ----------------
pics = [(10, 'Bode vong dong', os.path.join(DES, 'fig_current_loop_bode.png')),
        (11, 'Bode vong ap', os.path.join(DES, 'fig_voltage_loop_bode.png')),
        (33, 'fig5_current_loop_z.png', os.path.join(DES, 'fig5_current_loop_z.png')),
        (14, 'sim4_model_power.png', os.path.join(SIM, 'sim4_model_power.png')),
        (17, 'sim4c_c_ideal_overview.png', os.path.join(SIM, 'sim4d_c_ideal_overview.png')),
        (18, 'sim4c_c_ideal_startup.png', os.path.join(SIM, 'sim4d_c_ideal_startup.png')),
        (19, 'sim4c_c_ideal_loadstep.png', os.path.join(SIM, 'sim4d_c_ideal_loadstep.png')),
        (20, 'sim4c_c_ideal_steady.png', os.path.join(SIM, 'sim4d_c_ideal_steady.png')),
        (20, 'sim4c_c_ideal_spectrum.png', os.path.join(SIM, 'sim4d_c_ideal_spectrum.png')),
        (21, 'sim4c_c_198_overview.png', os.path.join(SIM, 'sim4d_c_198_overview.png')),
        (21, 'sim4c_c_242_overview.png', os.path.join(SIM, 'sim4d_c_242_overview.png')),
        (22, 'sim4c_c_harm_steady.png', os.path.join(SIM, 'sim4d_c_harm_steady.png')),
        (22, 'sim4c_c_harm_spectrum.png', os.path.join(SIM, 'sim4d_c_harm_spectrum.png')),
        (35, 'sim5c_cmp_spectrum.png', os.path.join(SIM, 'sim5d_cmp_spectrum.png')),
        (36, 'sim5c_cmp_loadstep.png', os.path.join(SIM, 'sim5d_cmp_loadstep.png')),
        (36, 'sim5c_cmp_startup.png', os.path.join(SIM, 'sim5d_cmp_startup.png'))]
if os.path.exists(MACH_LUC):
    pics += [(3, 'Picture 34', MACH_LUC), (7, 'So do mach luc', MACH_LUC)]
    # bo cac nhan chu dat de len so do cu tren slide 3 (hinh drawio da co nhan)
    old = next(sh for sh in S[3].shapes if sh.name == 'Picture 34')
    for sp in list(S[3]._element.iter('{%s}sp' % NS['p'])):
        off = sp.find('.//' + A + 'xfrm/' + A + 'off'); ext = sp.find('.//' + A + 'xfrm/' + A + 'ext')
        if off is None or ext is None:
            continue
        x, y = int(off.get('x')), int(off.get('y'))
        if old.left <= x <= old.left + old.width and old.top <= y <= old.top + old.height \
                and int(ext.get('cx')) < old.width / 3:
            top = sp
            for anc in sp.iterancestors():   # ca khoi AlternateContent neu co
                if etree.QName(anc).localname == 'AlternateContent':
                    top = anc
            if top.getparent() is not None:
                top.getparent().remove(top)
else:
    log.append('-- chua co mach_luc.png: giu so do mach luc cu (slide 3, 7)')
if os.path.exists(CAU_TRUC):
    pics += [(5, 'Picture 68', CAU_TRUC)]
else:
    log.append('-- chua co cau_truc_dk.png: giu so do cau truc cu (slide 5)')
for n, name, path in pics:
    pic = replace_pic(n, name, path)
    if path == CAU_TRUC:   # khung cu qua det: phong to sơ đồ chiem phan trong ben duoi
        w, h = Image.open(path).size
        top, hmax = 1300000, 5100000
        pic.height = hmax; pic.width = int(hmax * w / h)
        pic.left = (prs.slide_width - pic.width) // 2; pic.top = top

# ---------------- 2. Tieu de, outline ----------------
T2, T3 = '2. Mô hình hóa', '3. Cấu trúc điều khiển, tổng hợp bộ điều chỉnh'
for n in (7, 8):
    rep(n, [('3. Mô hình hóa, tổng hợp bộ điều chỉnh', T2)])
for n in (9, 10, 11, 12, 13):
    rep(n, [('3. Mô hình hóa, tổng hợp bộ điều chỉnh', T3)])
for n in (5, 6):
    rep(n, [('2. Cấu trúc điều khiển', T3)])
for t in tnodes(S[2]):
    if t.text == 'Cấu trúc điều khiển':
        t.text = 'Mô hình hóa'
    elif t.text == 'Mô hình hóa, tổng hợp bộ điều chỉnh':
        t.text = 'Cấu trúc điều khiển, tổng hợp bộ điều chỉnh'

# ---------------- 3. Tai nguon dong ----------------
# slide 4: bo R_t, giu I_t
p = para_with(4, '=80')
maths = [x for x in p if etree.QName(x).localname == 'm']
p.remove(maths[0])
r_comma = p.find(A + 'r'); p.remove(r_comma)
r_new = copy.deepcopy(r_comma); r_new.find(A + 't').text = '  (50% tải: 2,5 A)'
maths[1].addnext(r_new)
# slide 7: C dv/dt = m i_s - i_t
p = para_with(7, '𝑅')
f = [x for x in p.iter(M + 'f')][-1]
ss = copy.deepcopy([x for x in p.iter(M + 'sSub')][1])   # i_s
ts = list(ss.iter(M + 't')); ts[0].text = '𝑖'; ts[1].text = '𝑡'
f.addprevious(ss); f.getparent().remove(f)
# slide 8
para_text(8, 'Tải R chỉ thêm', 'Tải là nguồn dòng (Hình 5.15 bài giảng): công suất tải chỉ là nhiễu ⇒ hàm truyền giữ nguyên ở mọi mức tải')
# slide 11
rep(11, [('≈6,8', '≈7,0'), ('; PM = 79° (100% tải), 72° (50%), 65° (P = const); GM = 48 dB',
                            '; PM = 65° (tải nguồn dòng, mọi mức tải); GM = 48 dB'),
         ('4,3 Hz', '4,6 Hz'), ('6,0 Hz', '6,2 Hz'), ('6,8 Hz', '7,0 Hz'), ('7,6 Hz', '7,7 Hz'), ('9,1 Hz', '9,3 Hz'),
         ('86°', '65°'), ('81°', '65°'), ('79°', '65°'), ('78°', '65°'), ('76°', '65°')])
# slide 14: bang mach luc, hang Tai
tb = tables(14)[0]
row = next(i for i, tr in enumerate(tb.findall(A + 'tr')) if 'Tải' in ''.join(tr.itertext())[:6])
set_cell(14, row, 1, 'Nguồn dòng điều khiển: 2,5 A ↔ 5 A')
set_cell(14, row, 2, 'Như Hình 5.15 bài giảng')
# slide 40
para_text(40, 'Khi có tải R', 'Tải là nguồn dòng (Hình 5.15): công suất tải là nhiễu ⇒ G_v không đổi theo mức tải '
          '(đối chiếu: nếu tải là điện trở thì thêm cực ở 2/(RC) = 1,8 Hz, PM tăng lên 79°)')

# ---------------- 4. So lieu mo phong ----------------
rep(17, [('288 V', '284 V'), ('15,9 V', '17,1 V'), ('123 ms', '120 ms'), ('16,9 V', '17,6 V'), ('121 ms', '119 ms')])
rep(18, [('288 V', '284 V'),
         ('Sai lệch dòng lớn nhất 9,8 A, đỉnh dòng 13,1 A ≈ biên độ định mức ⇒ không quá dòng',
          'Sai lệch dòng lớn nhất 11,4 A, đỉnh dòng 15,4 A < giới hạn dòng đặt 20 A ⇒ không quá dòng')])
for (r, c), v in {(1, 1): '−17,1 V (4,3%)', (1, 2): '120 ms', (2, 1): '+17,6 V (4,4%)', (2, 2): '119 ms'}.items():
    set_cell(19, r, c, v)
rep(19, [('6,8', '7,0')])
for (r, c), v in {(1, 2): '3,8 V', (1, 4): '1,79°', (1, 6): '1,66%', (2, 5): '3,33%', (2, 6): '3,36%'}.items():
    set_cell(20, r, c, v)
rep(20, [('THD 3,34%', 'THD 3,33%')])
t21 = {1: ['198 V (−10%)', '400,0 V', '7,5 V', '14,4 A', '0,9991', '3,39%', '18,5 V / 127 ms', '19,0 V / 126 ms'],
       2: ['220 V', '400,0 V', '7,4 V', '12,9 A', '0,9989', '3,36%', '17,1 V / 120 ms', '17,6 V / 119 ms'],
       3: ['242 V (+10%)', '400,0 V', '7,4 V', '11,8 A', '0,9987', '3,31%', '15,9 V / 114 ms', '16,3 V / 113 ms']}
for r, vals in t21.items():
    for c, v in enumerate(vals):
        if c >= 2:
            set_cell(21, r, c, v)
rep(21, [('3,32% (242 V)', '3,31% (242 V)')])
for (r, c), v in {(1, 1): '0,9989', (1, 3): '4,94%', (1, 4): '3,21 / 2,99 / 2,28',
                  (2, 3): '5,08%', (2, 4): '3,53 / 2,84 / 2,28', (2, 5): 'TDD vượt 0,08%'}.items():
    set_cell(22, r, c, v)
rep(23, [('3,34%', '3,33%'), ('15,9 V', '17,1 V'), ('16,9 V', '17,6 V'), ('3,32–', '3,31–'),
         ('5,10%', '5,08%'), ('3,56%', '3,53%'), ('0,10%', '0,08%')])
# slide 33: on dinh ban so
set_cell(33, 3, 0, 'Áp – PI Tustin, tải nguồn dòng (mọi mức tải)'); set_cell(33, 3, 1, '7,0 Hz')
set_cell(33, 3, 2, '65,1°'); set_cell(33, 3, 3, '48,2 dB')
set_cell(33, 4, 0, 'Áp – đối chiếu: tải R 80 Ω'); set_cell(33, 4, 1, '6,8 Hz')
set_cell(33, 4, 2, '79,4°'); set_cell(33, 4, 3, '48,2 dB')
del_row(33, 5)
t35 = {1: ['3,36', '3,49', '5,08', '5,17'],
       2: ['3,35 / 0,13 / 0,05', '3,48 / 0,06 / 0,06', '3,53 / 2,84 / 2,28', '3,46 / 2,92 / 2,49'],
       3: ['1,79', '1,80', '1,54', '1,56'], 4: ['0,9989', '0,9988', '0,9990', '0,9990']}
for r, vals in t35.items():
    for c, v in enumerate(vals, 1):
        set_cell(35, r, c, v)
rep(35, [('3,47 / 3,36%', '3,49 / 3,36%'), ('5,19 / 5,10%', '5,17 / 5,08%')])
t36 = {1: '17,1 V', 2: '120 ms', 3: '17,6 V', 4: '11,4 A'}
for r, v in t36.items():
    set_cell(36, r, 1, v); set_cell(36, r, 2, v)
rep(36, [('6,8 Hz', '7,0 Hz')])
t37 = {1: ['5,08%', '3,53 / 2,84 / 2,28', '1,54°', '1,25 A'],
       2: ['5,17%', '3,46 / 2,92 / 2,49', '1,56°', '1,36 A'],
       3: ['5,18%', '3,48 / 2,92 / 2,49', '1,56°', '1,35 A']}
for r, vals in t37.items():
    for c, v in enumerate(vals, 1):
        set_cell(37, r, c, v)
rep(38, [('6,8', '7,0'), ('3,34%', '3,33%'), ('15,9 / 16,9 V', '17,1 / 17,6 V'), ('3,32–', '3,31–'),
         ('3,47%', '3,49%'), ('5,10%', '5,08%'), ('5,19%', '5,17%')])
# slide 42: dau cua u_s* (chieu i_s tu luoi vao bo bien doi)
rep(42, [('us = kp*e + BIQUAD(&prRes, e);   ', 'us = -(kp*e + BIQUAD(&prRes, e));')])

# ---------------- 5. Dao thu tu: 1,2,3,4,7,8,5,6,9..43 ----------------
lst = prs.slides._sldIdLst
ids = list(lst)
order = [1, 2, 3, 4, 7, 8, 5, 6] + list(range(9, len(ids) + 1))
for el in ids:
    lst.remove(el)
for k in order:
    lst.append(ids[k - 1])

prs.save(DST)
print('\n'.join(log) or 'OK, khong co canh bao')
print('Da luu', DST)
