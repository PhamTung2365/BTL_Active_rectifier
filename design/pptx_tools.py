# -*- coding: utf-8 -*-
"""
Cong cu sinh XML slide (PowerPoint) theo dinh dang cua file "Active Rectifier.pptx":
  - hop van ban Lato, gach dau dong Wingdings (❑), cong thuc OMML (a14:m) kem anh du phong
  - bang (a:tbl), anh, duong chia cot
  - trinh xem truoc (preview) dung lai anh slide tu XML de kiem tra bo cuc
"""
import io
import os
import math
import re
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import mathtext  # noqa: F401
from lxml import etree
from latex2mathml.converter import convert as tex2mml
from PIL import Image, ImageDraw, ImageFont

EMU = 914400
NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "a14": "http://schemas.microsoft.com/office/drawing/2010/main",
}
_XSL = etree.XSLT(etree.parse(r"C:/Program Files/Microsoft Office/root/Office16/MML2OMML.XSL"))
LATO = ('<a:latin typeface="Lato" panose="020F0502020204030203" pitchFamily="34" charset="0"/>'
        '<a:ea typeface="Lato" panose="020F0502020204030203" pitchFamily="34" charset="0"/>'
        '<a:cs typeface="Lato" panose="020F0502020204030203" pitchFamily="34" charset="0"/>')
CMATH = '<a:latin typeface="Cambria Math" panose="02040503050406030204" pitchFamily="18" charset="0"/>'
BULLET = ('<a:buFont typeface="Wingdings" panose="05000000000000000000" pitchFamily="2" charset="2"/>'
          '<a:buChar char="q"/>')


def E(v):
    return int(round(v * EMU))


# ---------------------------------------------------------------------
# LaTeX -> OMML (cho PowerPoint)
# ---------------------------------------------------------------------
def omml(tex, sz, color=None):
    """Tra ve chuoi <m:oMath>...</m:oMath> co a:rPr Cambria Math (dung trong a14:m)."""
    mml = tex2mml(tex)
    om = _XSL(etree.fromstring(mml)).getroot()
    M = "{%s}" % NS["m"]
    fill = f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>' if color else ""
    for r in om.iter(M + "r"):
        rpr = r.find(M + "rPr")
        plain = rpr is not None and (rpr.find(M + "nor") is not None or
                                     any(c.get(M + "val") == "p" for c in rpr.findall(M + "sty")))
        a = etree.fromstring(f'<a:rPr xmlns:a="{NS["a"]}" lang="en-US" sz="{sz}" i="{0 if plain else 1}">'
                             f'{fill}{CMATH}</a:rPr>')
        idx = 1 if rpr is not None else 0
        r.insert(idx, a)
    s = etree.tostring(om, encoding="unicode")
    s = s.replace(f' xmlns:m="{NS["m"]}"', "", 1)
    s = re.sub(r' xmlns:a="[^"]+"', "", s)
    return s


# ---------------------------------------------------------------------
# Doan van ban
# ---------------------------------------------------------------------
class P:
    """Mot doan: runs = list[('t', text) | ('m', latex)] hoac display=latex (cong thuc rieng dong)."""
    def __init__(self, runs=None, display=None, sz=1800, b=False, bullet=False, algn="l", color=None,
                 after=3, before=0, i=False, font=None):
        self.runs = runs or []
        self.font = font
        self.display = display
        self.sz, self.b, self.bullet, self.algn, self.color = sz, b, bullet, algn, color
        self.after, self.before, self.i = after, before, i

    @property
    def has_math(self):
        return self.display is not None or any(k == "m" for k, _ in self.runs)

    def xml(self):
        ppr_attr = f' algn="{self.algn}"' if self.algn != "l" else ""
        if self.bullet:
            ppr_attr = ' marL="285750" indent="-285750"' + ppr_attr
        sp = ""
        if self.before:
            sp += f'<a:spcBef><a:spcPts val="{self.before * 100}"/></a:spcBef>'
        sp += f'<a:spcAft><a:spcPts val="{self.after * 100}"/></a:spcAft>'
        bu = BULLET if self.bullet else "<a:buNone/>"
        ppr = f"<a:pPr{ppr_attr}>{sp}{bu}</a:pPr>"
        fill = f'<a:solidFill><a:srgbClr val="{self.color}"/></a:solidFill>' if self.color else ""
        battr = ' b="1"' if self.b else ""
        iattr = ' i="1"' if self.i else ""
        face = f'<a:latin typeface="{self.font}"/><a:cs typeface="{self.font}"/>' if self.font else LATO
        rpr = f'<a:rPr lang="vi-VN" sz="{self.sz}"{battr}{iattr} dirty="0">{fill}{face}</a:rPr>'
        body = ""
        if self.display is not None:
            jc = "center" if self.algn == "ctr" else "left"
            body = (f'<a14:m><m:oMathPara xmlns:m="{NS["m"]}"><m:oMathParaPr><m:jc m:val="{jc}"/></m:oMathParaPr>'
                    f'{omml(self.display, self.sz, self.color)}</m:oMathPara></a14:m>')
        else:
            for k, v in self.runs:
                if k == "t":
                    body += f"<a:r>{rpr}<a:t>{escape(v)}</a:t></a:r>"
                else:
                    o = omml(v, self.sz, self.color).replace("<m:oMath>", f'<m:oMath xmlns:m="{NS["m"]}">', 1)
                    body += f"<a14:m>{o}</a14:m>"
        end = f'<a:endParaRPr lang="vi-VN" sz="{self.sz}" dirty="0">{LATO}</a:endParaRPr>'
        return f"<a:p>{ppr}{body}{end}</a:p>"


def T(text, **kw):
    return P([("t", text)], **kw)


def M(tex, **kw):
    return P(display=tex, **kw)


# ---------------------------------------------------------------------
# Trinh ve (matplotlib) cho anh du phong va preview
# ---------------------------------------------------------------------
_FIG = plt.figure(figsize=(1, 1), dpi=100)
_RENDERER = _FIG.canvas.get_renderer()
FONT_TEXT = "Arial"          # Lato khong co tren may -> dung Arial de uoc luong (rong hon mot chut)


def _tex_mpl(tex, display=False):
    t = tex.replace(r"\dfrac", r"\frac")
    if display:
        t = t.replace(r"\frac", r"\dfrac").replace(r"\left.", "").replace(r"\right.", "")
    t = t.replace(r"\arg", r"\mathrm{arg}").replace(r"\text{", r"\mathrm{")
    t = t.replace(r"\,", r"\ ").replace(r"\!", "")
    t = re.sub(r"\\le(?![a-zA-Z])", r"\\leq", t)
    t = re.sub(r"\\ge(?![a-zA-Z])", r"\\geq", t)
    return t


def _measure(s, size_pt, bold=False, math=False, italic=False, display=False):
    txt = _FIG.text(0, 0, f"${_tex_mpl(s, display)}$" if math else s, fontsize=size_pt,
                    fontweight="bold" if bold else "normal", fontstyle="italic" if italic else "normal",
                    family=[FONT_TEXT, "DejaVu Sans"], math_fontfamily="cm")
    bb = txt.get_window_extent(_RENDERER)
    txt.remove()
    # 100 dpi -> inch
    return bb.width / 100.0, bb.height / 100.0


def layout_paragraphs(paras, w_in):
    """Ngat dong; tra ve list cac dong: (y_top, height, items[(x, kind, text, para)]) va tong chieu cao."""
    inset_l, inset_r, inset_t = 0.1, 0.1, 0.05
    lines = []
    y = inset_t
    for p in paras:
        y += p.before / 72.0
        x0 = inset_l + (0.3125 if p.bullet else 0.0)
        avail = w_in - inset_r - x0
        if p.display is not None:
            tokens = [("md", p.display)]
        else:
            tokens = []
            for k, v in p.runs:
                if k == "m":
                    tokens.append(("m", v))
                else:
                    for wd in re.split(r"(\s+)", v):
                        if wd:
                            tokens.append(("t", wd))
        cur, cw, ch = [], 0.0, 0.0
        first = True

        def flush(first_line):
            nonlocal y
            if not cur and not first_line:
                return
            h = max([c[3] for c in cur] + [p.sz / 100 / 72 * 1.2])
            lw = (cur[-1][0] + cur[-1][4]) if cur else 0.0
            shift = max(0.0, (avail - lw) / 2) if p.algn == "ctr" else 0.0
            lines.append((y, h, [(x0 + shift + c[0], c[1], c[2], p) for c in cur], p, first_line))
            y += h * 1.12
        for kind, v in tokens:
            if kind == "t" and v.isspace():
                if cur:
                    w_sp, _ = _measure("a a", p.sz / 100, p.b)
                    w_a, _ = _measure("aa", p.sz / 100, p.b)
                    cw += max(w_sp - w_a, 0.04)
                continue
            w, h = _measure(v, p.sz / 100, p.b and kind == "t", kind != "t", p.i and kind == "t", kind == "md")
            if kind == "t":
                h = p.sz / 100 / 72 * 1.25
            if cur and cw + w > avail:
                flush(first); first = False
                cur, cw = [], 0.0
            cur.append((cw, kind, v, h, w))
            cw += w
        flush(first)
        y += p.after / 72.0
    return lines, y + 0.05


def render_box(paras, w_in, h_in=None, dpi=200, bg=None):
    lines, h_need = layout_paragraphs(paras, w_in)
    h = max(h_in or 0, h_need)
    fig = plt.figure(figsize=(w_in, h), dpi=dpi)
    if bg:
        fig.patch.set_facecolor(bg)
    else:
        fig.patch.set_alpha(0)
    for (yt, lh, items, p, first) in lines:
        if p.bullet and first:
            fig.text((0.1) / w_in, 1 - (yt + lh * 0.55) / h, "❑", fontsize=p.sz / 100 * 0.9,
                     va="center", ha="left", family="DejaVu Sans", color="#" + (p.color or "000000"))
        for (x, kind, v, _) in items:
            s =f"${_tex_mpl(v, kind == 'md')}$" if kind != "t" else v
            fig.text(x / w_in, 1 - (yt + lh * 0.55) / h, s, fontsize=p.sz / 100, va="center", ha="left",
                     fontweight="bold" if (p.b and kind == "t") else "normal",
                     fontstyle="italic" if (p.i and kind == "t") else "normal",
                     family=[FONT_TEXT, "DejaVu Sans"], math_fontfamily="cm", color="#" + (p.color or "000000"))
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, transparent=bg is None)
    plt.close(fig)
    return buf.getvalue(), h


def render_table(rows, col_w, row_h, sz=1600, header=True, dpi=200, fills=None):
    W = sum(col_w)
    # chieu cao moi dong theo noi dung
    heights = []
    cells_layout = []
    for ri, row in enumerate(rows):
        hs, lay = [], []
        for ci, cell in enumerate(row):
            paras = cell if isinstance(cell, list) else [cell]
            for p in paras:
                p.sz = sz
                if header and ri == 0:
                    p.b = True
            ln, hh = layout_paragraphs(paras, col_w[ci])
            hs.append(hh); lay.append(paras)
        heights.append(max(row_h, max(hs) + 0.04))
        cells_layout.append(lay)
    H = sum(heights)
    fig = plt.figure(figsize=(W, H), dpi=dpi)
    fig.patch.set_facecolor("white")
    y = 0
    for ri, row in enumerate(rows):
        x = 0
        for ci, cell in enumerate(row):
            if fills and fills.get((ri, ci)) or (header and ri == 0):
                col = (fills or {}).get((ri, ci), "F2F2F2")
                fig.patches.append(plt.Rectangle((x / W, 1 - (y + heights[ri]) / H), col_w[ci] / W,
                                                 heights[ri] / H, transform=fig.transFigure, fc="#" + col,
                                                 ec="none", zorder=-10))
            img, hh = render_box(cells_layout[ri][ci], col_w[ci], dpi=dpi)
            im = plt.imread(io.BytesIO(img))
            ax = fig.add_axes([x / W, 1 - (y + (heights[ri] + hh) / 2) / H, col_w[ci] / W, hh / H])
            ax.imshow(im); ax.axis("off"); ax.set_zorder(5); ax.patch.set_alpha(0)
            x += col_w[ci]
        y += heights[ri]
    # luoi
    xs = [0]
    for c in col_w:
        xs.append(xs[-1] + c)
    ys = [0]
    for hh in heights:
        ys.append(ys[-1] + hh)
    for xv in xs:
        fig.add_artist(plt.Line2D([xv / W] * 2, [0, 1], color="black", lw=1.0))
    for yv in ys:
        fig.add_artist(plt.Line2D([0, 1], [1 - yv / H] * 2, color="black", lw=1.0))
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi)
    plt.close(fig)
    return buf.getvalue(), heights


# ---------------------------------------------------------------------
# Sinh XML hinh
# ---------------------------------------------------------------------
class SlideBuilder:
    def __init__(self, title, slide_num, media_cb):
        self.shapes = []
        self.next_id = 2
        self.title = title
        self.slide_num = slide_num
        self.media_cb = media_cb       # ham (png_bytes, ext) -> rId

    def nid(self):
        self.next_id += 1
        return self.next_id

    def title_xml(self):
        return (f'<p:sp><p:nvSpPr><p:cNvPr id="2" name="Title 1"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
                f'<p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>'
                f'<a:p><a:r><a:rPr lang="vi-VN" dirty="0"/><a:t>{escape(self.title)}</a:t></a:r></a:p></p:txBody></p:sp>')

    def sldnum_xml(self):
        i = self.nid()
        return (f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="Slide Number Placeholder {i}"/><p:cNvSpPr>'
                f'<a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="sldNum" sz="quarter" idx="12"/></p:nvPr>'
                f'</p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/><a:p>'
                f'<a:fld id="{{9EA0BE3B-158A-4EDF-80DC-E394A0D1600F}}" type="slidenum"><a:rPr lang="en-US"/>'
                f'<a:t>{self.slide_num}</a:t></a:fld><a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp>')

    def text(self, x, y, w, paras, name=None, h=None, anchor="t"):
        i = self.nid()
        nm = name or f"TextBox {i}"
        png, hh = render_box(paras, w, h)
        h = max(h or 0, hh)
        body = "".join(p.xml() for p in paras)
        bp = f'<a:bodyPr wrap="square" anchor="{anchor}"><a:spAutoFit/></a:bodyPr>'
        sp = (f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="{nm}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
              f'<p:spPr><a:xfrm><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/></a:xfrm>'
              f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
              f'<p:txBody>{bp}<a:lstStyle/>{body}</p:txBody></p:sp>')
        if any(p.has_math for p in paras):
            rid = self.media_cb(png, "png")
            fb = (f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="{nm}"/><p:cNvSpPr txBox="1"><a:spLocks noRot="1" '
                  f'noChangeAspect="1" noMove="1" noResize="1" noEditPoints="1" noAdjustHandles="1" '
                  f'noChangeArrowheads="1" noChangeShapeType="1" noTextEdit="1"/></p:cNvSpPr><p:nvPr/></p:nvSpPr>'
                  f'<p:spPr><a:xfrm><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/></a:xfrm>'
                  f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:blipFill><a:blip r:embed="{rid}"/>'
                  f'<a:stretch><a:fillRect/></a:stretch></a:blipFill></p:spPr><p:txBody><a:bodyPr/><a:lstStyle/>'
                  f'<a:p><a:r><a:rPr lang="vi-VN"/><a:t> </a:t></a:r></a:p></p:txBody></p:sp>')
            sp = (f'<mc:AlternateContent xmlns:mc="{NS["mc"]}"><mc:Choice xmlns:a14="{NS["a14"]}" Requires="a14">'
                  f'{sp}</mc:Choice><mc:Fallback>{fb}</mc:Fallback></mc:AlternateContent>')
        self.shapes.append(sp)
        return y + h

    def picture(self, x, y, w, h, png_bytes, name=None):
        i = self.nid()
        rid = self.media_cb(png_bytes, "png")
        self.shapes.append(
            f'<p:pic><p:nvPicPr><p:cNvPr id="{i}" name="{name or f"Picture {i}"}"/><p:cNvPicPr>'
            f'<a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill>'
            f'<a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr><a:xfrm>'
            f'<a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/></a:xfrm><a:prstGeom prst="rect">'
            f'<a:avLst/></a:prstGeom></p:spPr></p:pic>')

    def vline(self, x, y, h):
        i = self.nid()
        self.shapes.append(
            f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{i}" name="Straight Connector {i}"/><p:cNvCxnSpPr/><p:nvPr/>'
            f'</p:nvCxnSpPr><p:spPr><a:xfrm><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="0" cy="{E(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:ln w="19050"><a:solidFill><a:schemeClr val="dk1"/>'
            f'</a:solidFill><a:prstDash val="dash"/></a:ln></p:spPr></p:cxnSp>')

    def table(self, x, y, col_w, rows, sz=1600, row_h=0.42, name=None, fills=None, header=True):
        """rows: list[list[P | list[P]]]; tra ve y day bang."""
        i = self.nid()
        nm = name or f"Table {i}"
        png, heights = render_table(rows, col_w, row_h, sz, header=header, fills=fills)
        grid = "".join(f'<a:gridCol w="{E(c)}"/>' for c in col_w)
        trs = ""
        ln = ('<a:ln{s} w="12700" cap="flat" cmpd="sng" algn="ctr"><a:solidFill><a:srgbClr val="000000"/>'
              '</a:solidFill><a:prstDash val="solid"/></a:ln{s}>')
        borders = "".join(ln.replace("{s}", s) for s in ("L", "R", "T", "B"))
        for ri, row in enumerate(rows):
            tcs = ""
            for ci, cell in enumerate(row):
                paras = cell if isinstance(cell, list) else [cell]
                for p in paras:
                    p.sz = sz
                    p.after = 0
                    if header and ri == 0:
                        p.b = True
                col = (fills or {}).get((ri, ci), "F2F2F2" if (header and ri == 0) else None)
                fill = f'<a:solidFill><a:srgbClr val="{col}"/></a:solidFill>' if col else "<a:noFill/>"
                tcs += (f'<a:tc><a:txBody><a:bodyPr/><a:lstStyle/>{"".join(p.xml() for p in paras)}</a:txBody>'
                        f'<a:tcPr marL="72000" marR="72000" marT="36000" marB="36000" anchor="ctr">{borders}{fill}'
                        f'</a:tcPr></a:tc>')
            trs += f'<a:tr h="{E(heights[ri])}">{tcs}</a:tr>'
        W, H = sum(col_w), sum(heights)
        gf = (f'<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="{i}" name="{nm}"/><p:cNvGraphicFramePr>'
              f'<a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
              f'<p:xfrm><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(W)}" cy="{E(H)}"/></p:xfrm><a:graphic>'
              f'<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table"><a:tbl>'
              f'<a:tblPr firstRow="1" bandRow="1"/><a:tblGrid>{grid}</a:tblGrid>{trs}</a:tbl></a:graphicData>'
              f'</a:graphic></p:graphicFrame>')
        has_math = any((c if isinstance(c, list) else [c])[0].has_math or
                       any(p.has_math for p in (c if isinstance(c, list) else [c])) for row in rows for c in row)
        if has_math or os.environ.get("TABLE_FALLBACK"):   # TABLE_FALLBACK=1: de preview ve ca bang thuong
            rid = self.media_cb(png, "png")
            fb = (f'<p:pic><p:nvPicPr><p:cNvPr id="{i}" name="{nm}"/><p:cNvPicPr><a:picLocks noGrp="1" '
                  f'noRot="1" noChangeAspect="1" noMove="1" noResize="1" noEditPoints="1" noAdjustHandles="1" '
                  f'noChangeArrowheads="1" noChangeShapeType="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill>'
                  f'<a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr><a:xfrm>'
                  f'<a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(W)}" cy="{E(H)}"/></a:xfrm><a:prstGeom prst="rect">'
                  f'<a:avLst/></a:prstGeom></p:spPr></p:pic>')
            gf = (f'<mc:AlternateContent xmlns:mc="{NS["mc"]}"><mc:Choice xmlns:a14="{NS["a14"]}" '
                  f'Requires="a14">{gf}</mc:Choice><mc:Fallback>{fb}</mc:Fallback></mc:AlternateContent>')
        self.shapes.append(gf)
        return y + H

    def xml(self):
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                f'<p:sld xmlns:a="{NS["a"]}" xmlns:r="{NS["r"]}" xmlns:p="{NS["p"]}"><p:cSld><p:spTree>'
                '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm>'
                '<a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm>'
                '</p:grpSpPr>' + self.title_xml() + self.sldnum_xml() + "".join(self.shapes) +
                '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')


# ---------------------------------------------------------------------
# Preview: dung anh slide tu XML (gan dung) de kiem tra bo cuc
# ---------------------------------------------------------------------
def preview_slide(slide_xml, rels, media_dir, bg_png, out_png, slide_w=13.333, slide_h=7.5, ppi=120):
    W, H = int(slide_w * ppi), int(slide_h * ppi)
    canvas = Image.open(bg_png).convert("RGB").resize((W, H))
    dr = ImageDraw.Draw(canvas)
    root = etree.fromstring(slide_xml.encode("utf-8"))
    A, Pn = "{%s}" % NS["a"], "{%s}" % NS["p"]
    try:
        f_title = ImageFont.truetype("arialbd.ttf", int(28 / 72 * ppi))
        f_num = ImageFont.truetype("arial.ttf", int(12 / 72 * ppi))
    except OSError:
        f_title = f_num = ImageFont.load_default()

    def xf(el):
        off = el.find(f"./{Pn}spPr/{A}xfrm/{A}off")
        ext = el.find(f"./{Pn}spPr/{A}xfrm/{A}ext")
        if off is None:
            off = el.find(f".//{A}xfrm/{A}off"); ext = el.find(f".//{A}xfrm/{A}ext")
        if off is None:
            off = el.find(f"./{Pn}xfrm/{A}off"); ext = el.find(f"./{Pn}xfrm/{A}ext")
        if off is None:
            return None
        return [int(off.get("x")), int(off.get("y")), int(ext.get("cx")), int(ext.get("cy"))]

    def paste(img, box):
        x, y, w, h = box
        if w <= 0 or h <= 0:
            return
        im = img.convert("RGBA").resize((max(1, int(w / EMU * ppi)), max(1, int(h / EMU * ppi))))
        canvas.paste(im, (int(x / EMU * ppi), int(y / EMU * ppi)), im)

    def plain_paras(sp):
        paras = []
        for p in sp.findall(f".//{A}p"):
            runs, sz, b = [], 1800, False
            for r in p.findall(f"{A}r"):
                rp = r.find(f"{A}rPr")
                if rp is not None and rp.get("sz"):
                    sz = int(rp.get("sz"))
                if rp is not None and rp.get("b") == "1":
                    b = True
                runs.append(("t", r.findtext(f"{A}t") or ""))
            bullet = p.find(f"{A}pPr/{A}buChar") is not None
            ppr = p.find(f"{A}pPr")
            algn = ppr.get("algn", "l") if ppr is not None else "l"
            if runs:
                paras.append(P(runs, sz=sz, b=b, bullet=bullet, algn=algn))
        return paras

    def walk(el, tf):
        for ch in el:
            tag = etree.QName(ch).localname
            if tag == "AlternateContent":
                fb = ch.find("{%s}Fallback" % NS["mc"])
                walk(fb, tf); continue
            if tag == "grpSp":
                g = ch.find(f"{Pn}grpSpPr/{A}xfrm")
                o, e = g.find(f"{A}off"), g.find(f"{A}ext")
                co, ce = g.find(f"{A}chOff"), g.find(f"{A}chExt")
                sx = int(e.get("cx")) / max(1, int(ce.get("cx"))); sy = int(e.get("cy")) / max(1, int(ce.get("cy")))
                ox, oy, cx0, cy0 = int(o.get("x")), int(o.get("y")), int(co.get("x")), int(co.get("y"))

                def tf2(b, tf=tf, sx=sx, sy=sy, ox=ox, oy=oy, cx0=cx0, cy0=cy0):
                    x, y, w, h = b
                    return tf([ox + (x - cx0) * sx, oy + (y - cy0) * sy, w * sx, h * sy])
                walk(ch, tf2); continue
            if tag not in ("sp", "pic", "graphicFrame", "cxnSp"):
                continue
            ph = ch.find(f".//{Pn}ph")
            if ph is not None and ph.get("type") == "title":
                txt = "".join(ch.itertext()).strip()
                dr.text((int(0.37 * ppi), int(0.14 * ppi)), txt, font=f_title, fill="white")
                continue
            if ph is not None and ph.get("type") == "sldNum":
                txt = "".join(ch.itertext()).strip()
                dr.text((int(12.6 * ppi), int(7.13 * ppi)), txt, font=f_num, fill=(192, 0, 0))
                continue
            box = xf(ch)
            if box is None:
                continue
            box = tf(box)
            blip = ch.find(f".//{A}blip")
            if blip is not None:
                rid = blip.get("{%s}embed" % NS["r"])
                img = Image.open(f"{media_dir}/{rels[rid].split('/')[-1]}")
                paste(img, box); continue
            if tag == "cxnSp":
                x, y, w, h = [v / EMU * ppi for v in box]
                dr.line([(x, y), (x + w, y + h)], fill="black", width=2); continue
            if tag == "sp":
                paras = plain_paras(ch)
                if paras:
                    png, hh = render_box(paras, box[2] / EMU, dpi=ppi)
                    img = Image.open(io.BytesIO(png))
                    x, y = int(box[0] / EMU * ppi), int(box[1] / EMU * ppi)
                    canvas.paste(img, (x, y), img.convert("RGBA"))
                    # khung do neu tran ra ngoai slide
                    if y + img.height > H or x + img.width > W:
                        dr.rectangle([x, y, x + img.width, y + img.height], outline="red", width=3)
    walk(root.find(f".//{Pn}spTree"), lambda b: b)
    canvas.save(out_png)
