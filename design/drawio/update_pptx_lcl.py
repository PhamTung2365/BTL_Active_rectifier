# -*- coding: utf-8 -*-
"""Thay hinh slide 3, 4, 5, 7, 27 cua deck bang hinh draw.io co bo loc LCL.
build_v7_slides.py goi apply_lcl(prs) ngay truoc khi luu -> Active Rectifier_v7.pptx la ban duy nhat (da co hinh LCL).
Chay rieng (ap dung tai cho len Active Rectifier_v7.pptx): python design/drawio/update_pptx_lcl.py"""
import os
from pptx import Presentation
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DECK = os.path.join(ROOT, 'Active Rectifier_v7.pptx')

# (slide, ten shape, file png, vi tri/kich thuoc EMU (x, y, w, h), crop srcRect)
# Vi tri, kich thuoc va crop lay theo ban da chinh tay trong PowerPoint (Active Rectifier_v7_LCL.pptx, 2026-12-09)
JOBS = [
    (3, 'So do mach luc LCL', 'Mach_luc_LCL.png', (5641694, 1221462, 6550306, 2726341), {'r': '3603'}),
    (4, 'Picture 90', 'Bo_loc_LCL.png', (8186737, 1325880, 4005263, 1423988), None),
    (5, 'Picture 7', 'Mach_luc_LCL.png', (5690823, 1325880, 6501177, 2726341), {'l': '593', 'r': '3733'}),
    (7, 'Picture 68', 'Cau_truc_dieu_khien_LCL.png', (201311, 1298450, 11786330, 4857750), {'l': '1102', 'r': '3324'}),
    (27, 'fig5_dsp_structure.png', 'Cau_truc_dieu_khien_so_LCL.png', (274320, 1325880, 8503152, 4613317), None),
]
SRC_RECT = '{http://schemas.openxmlformats.org/drawingml/2006/main}srcRect'


def apply_lcl(prs, verbose=True):
    slides = list(prs.slides)
    for n, name, png, (x, y, w, h), crop in JOBS:
        sl = slides[n - 1]
        pic = next(s for s in sl.shapes if s.name == name)
        _, rid = sl.part.get_or_add_image_part(os.path.join(HERE, png))
        bf = pic._element.blipFill
        bf.blip.rEmbed = rid
        sr = bf.find(SRC_RECT)
        if sr is not None:
            bf.remove(sr)
        if crop:
            sr = etree.SubElement(bf, SRC_RECT, crop)
            bf.remove(sr); bf.insert(list(bf).index(bf.blip) + 1, sr)      # srcRect ngay sau a:blip
        pic.left, pic.top, pic.width, pic.height = x, y, w, h
        if verbose:
            print(f'slide {n}: {png} -> {w/914400:.2f} x {h/914400:.2f} in tai ({x/914400:.2f}, {y/914400:.2f})')


if __name__ == '__main__':
    prs = Presentation(DECK)
    apply_lcl(prs)
    prs.save(DECK)
    print('->', DECK)
