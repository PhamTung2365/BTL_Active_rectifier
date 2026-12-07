# -*- coding: utf-8 -*-
"""Tao phuong trinh OMML (Office Math) cho PowerPoint bang Python - dung trong build_v7_slides.py.

Cu phap gon:  I('L_i') -> chu nghieng;  N('= 400') -> chu dung (so, don vi, toan tu);
              Sub(a, b), Sup(a, b), Frac(tu, mau), Sqrt(x), Abs(x);  mot list = noi tiep nhau.
Mot chuoi tran (str) duoc hieu la I(...).
"""
import copy
from lxml import etree

NS_A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
NS_M = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
NS_P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
NS_A14 = 'http://schemas.microsoft.com/office/drawing/2010/main'
NS_MC = 'http://schemas.openxmlformats.org/markup-compatibility/2006'
A, M, P, A14, MC = ('{%s}' % n for n in (NS_A, NS_M, NS_P, NS_A14, NS_MC))
MATH_FONT = 'Cambria Math'
TEXT_FONT = 'Lato'


def ital(s):
    """doi chu cai sang ky tu toan hoc nghieng (nhu PowerPoint luu)"""
    out = []
    for ch in s:
        o = ord(ch)
        if ch == 'h':
            out.append('ℎ')
        elif 0x41 <= o <= 0x5A:
            out.append(chr(0x1D434 + o - 0x41))
        elif 0x61 <= o <= 0x7A:
            out.append(chr(0x1D44E + o - 0x61))
        elif 0x3B1 <= o <= 0x3C9:
            out.append(chr(0x1D6FC + o - 0x3B1))
        else:
            out.append(ch)
    return ''.join(out)


class Node:
    pass


class I(Node):
    def __init__(self, s): self.s = s


class N(Node):
    def __init__(self, s): self.s = s


class Sub(Node):
    def __init__(self, e, s): self.e, self.s = e, s


class Sup(Node):
    def __init__(self, e, s): self.e, self.s = e, s


class Frac(Node):
    def __init__(self, n, d): self.n, self.d = n, d


class Sqrt(Node):
    def __init__(self, e): self.e = e


class Abs(Node):
    def __init__(self, e): self.e = e


class Hat(Node):
    def __init__(self, e): self.e = e


def _rpr(sz, color=None, plain=False):
    r = etree.Element(A + 'rPr', lang='en-US', i='0' if plain else '1', sz=str(sz))
    if color:
        sf = etree.SubElement(r, A + 'solidFill'); etree.SubElement(sf, A + 'srgbClr', val=color)
    etree.SubElement(r, A + 'latin', typeface=MATH_FONT)
    return r


def _ctrl(parent, tag, sz):
    pr = etree.SubElement(parent, M + tag)
    c = etree.SubElement(pr, M + 'ctrlPr'); c.append(_rpr(sz))
    return pr


def _emit(parent, x, sz, color):
    if isinstance(x, str):
        x = I(x)
    if isinstance(x, (list, tuple)):
        for y in x:
            _emit(parent, y, sz, color)
    elif isinstance(x, I) or isinstance(x, N):
        r = etree.SubElement(parent, M + 'r')
        plain = isinstance(x, N)
        if plain:
            rp = etree.SubElement(r, M + 'rPr'); etree.SubElement(rp, M + 'sty', {M + 'val': 'p'})
        r.append(_rpr(sz, color, plain))
        etree.SubElement(r, M + 't').text = x.s if plain else ital(x.s)
    elif isinstance(x, (Sub, Sup)):
        tag = 'sSub' if isinstance(x, Sub) else 'sSup'
        el = etree.SubElement(parent, M + tag); _ctrl(el, tag + 'Pr', sz)
        _emit(etree.SubElement(el, M + 'e'), x.e, sz, color)
        _emit(etree.SubElement(el, M + ('sub' if tag == 'sSub' else 'sup')), x.s, sz, color)
    elif isinstance(x, Frac):
        el = etree.SubElement(parent, M + 'f'); _ctrl(el, 'fPr', sz)
        _emit(etree.SubElement(el, M + 'num'), x.n, sz, color)
        _emit(etree.SubElement(el, M + 'den'), x.d, sz, color)
    elif isinstance(x, Sqrt):
        el = etree.SubElement(parent, M + 'rad')
        pr = etree.SubElement(el, M + 'radPr'); etree.SubElement(pr, M + 'degHide', {M + 'val': '1'})
        c = etree.SubElement(pr, M + 'ctrlPr'); c.append(_rpr(sz))
        etree.SubElement(el, M + 'deg')
        _emit(etree.SubElement(el, M + 'e'), x.e, sz, color)
    elif isinstance(x, Abs):
        el = etree.SubElement(parent, M + 'd')
        pr = etree.SubElement(el, M + 'dPr')
        etree.SubElement(pr, M + 'begChr', {M + 'val': '|'}); etree.SubElement(pr, M + 'endChr', {M + 'val': '|'})
        c = etree.SubElement(pr, M + 'ctrlPr'); c.append(_rpr(sz))
        _emit(etree.SubElement(el, M + 'e'), x.e, sz, color)
    elif isinstance(x, Hat):
        el = etree.SubElement(parent, M + 'acc')
        pr = etree.SubElement(el, M + 'accPr'); etree.SubElement(pr, M + 'chr', {M + 'val': '̂'})
        c = etree.SubElement(pr, M + 'ctrlPr'); c.append(_rpr(sz))
        _emit(etree.SubElement(el, M + 'e'), x.e, sz, color)
    else:
        raise TypeError(x)


def plain_text(x):
    """ban chu thuong cua phuong trinh (cho mc:Fallback)"""
    if isinstance(x, str):
        return x
    if isinstance(x, (list, tuple)):
        return ''.join(plain_text(y) for y in x)
    if isinstance(x, (I, N)):
        return x.s
    if isinstance(x, Sub):
        return plain_text(x.e) + '_' + plain_text(x.s)
    if isinstance(x, Sup):
        return plain_text(x.e) + '^' + plain_text(x.s)
    if isinstance(x, Frac):
        return '(' + plain_text(x.n) + ')/(' + plain_text(x.d) + ')'
    if isinstance(x, Sqrt):
        return 'sqrt(' + plain_text(x.e) + ')'
    if isinstance(x, Abs):
        return '|' + plain_text(x.e) + '|'
    if isinstance(x, Hat):
        return plain_text(x.e) + '^'
    return ''


def text_run(p, s, sz, bold=False, italic=False, color=None):
    r = etree.SubElement(p, A + 'r')
    rp = etree.SubElement(r, A + 'rPr', lang='vi-VN', sz=str(sz), b='1' if bold else '0', i='1' if italic else '0', dirty='0')
    if color:
        sf = etree.SubElement(rp, A + 'solidFill'); etree.SubElement(sf, A + 'srgbClr', val=color)
    for t in ('latin', 'ea', 'cs'):
        etree.SubElement(rp, A + t, typeface=TEXT_FONT)
    etree.SubElement(r, A + 't').text = s


def math_run(p, expr, sz, color=None):
    m = etree.SubElement(p, A14 + 'm')
    om = etree.SubElement(m, M + 'oMath')
    _emit(om, expr, sz, color)


def fill_textbox(sp, paras, fallback=False):
    """paras: list cac dong; moi dong la list cac phan ('t', text, opts) | ('m', expr, opts)
       opts: sz, bold, italic, color, align ('l'/'ctr'), space_before (pt)."""
    tb = sp.find(P + 'txBody')
    if tb is None:
        tb = sp.find(A + 'txBody')          # o bang (a:tc)
    for p in tb.findall(A + 'p'):
        tb.remove(p)
    for line in paras:
        lo = line[0] if isinstance(line[0], dict) else {}
        parts = line[1:] if isinstance(line[0], dict) else line
        p = etree.SubElement(tb, A + 'p')
        ppr = etree.SubElement(p, A + 'pPr', algn=lo.get('align', 'l'))
        if lo.get('space_before'):
            sb = etree.SubElement(ppr, A + 'spcBef'); etree.SubElement(sb, A + 'spcPts', val=str(int(lo['space_before']*100)))
        for kind, val, o in parts:
            sz = o.get('sz', 1800)
            if kind == 't':
                text_run(p, val, sz, o.get('bold', False), o.get('italic', False), o.get('color'))
            elif fallback:
                text_run(p, plain_text(val), sz, color=o.get('color'))
            else:
                math_run(p, val, sz, o.get('color'))


def make_math_shape(sp, paras):
    """thay sp (p:sp cua textbox) bang mc:AlternateContent: Choice = phuong trinh, Fallback = chu thuong"""
    fb = copy.deepcopy(sp)
    fill_textbox(sp, paras)
    fill_textbox(fb, paras, fallback=True)
    ac = etree.Element(MC + 'AlternateContent', nsmap={'mc': NS_MC})
    ch = etree.SubElement(ac, MC + 'Choice', nsmap={'a14': NS_A14}, Requires='a14')
    fbk = etree.SubElement(ac, MC + 'Fallback')
    parent = sp.getparent()
    parent.replace(sp, ac)
    ch.append(sp)
    fbk.append(fb)
    return ac
