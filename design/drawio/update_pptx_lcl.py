# -*- coding: utf-8 -*-
"""Thay hinh slide 3, 4, 5, 7, 26 cua Active Rectifier_v7.pptx bang hinh draw.io co LCL -> Active Rectifier_v7_LCL.pptx"""
import os
from pptx import Presentation
from pptx.util import Inches
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, 'Active Rectifier_v7.pptx')
DST = os.path.join(ROOT, 'Active Rectifier_v7_LCL.pptx')
prs = Presentation(SRC)
SW = prs.slide_width

# (slide, ten shape, file png, che do giu: 'w' giu chieu rong / 'h' giu chieu cao / ('fit', wmax, hmax))
JOBS = [
    (3, 'So do mach luc LCL', 'Mach_luc_LCL.png', 'w'),
    (4, 'Picture 90', 'Bo_loc_LCL.png', 'w'),
    (5, 'Picture 7', 'Mach_luc_LCL.png', 'w'),
    (7, 'Picture 68', 'Cau_truc_dieu_khien_LCL.png', ('fit', Inches(12.3), Inches(5.5))),
    (27, 'fig5_dsp_structure.png', 'Cau_truc_dieu_khien_so_LCL.png', 'w'),
]
slides = list(prs.slides)
for n, name, png, mode in JOBS:
    sl = slides[n - 1]
    pic = next(s for s in sl.shapes if s.name == name)
    path = os.path.join(HERE, png)
    _, rid = sl.part.get_or_add_image_part(path)
    pic._element.blipFill.blip.rEmbed = rid
    for a in ('l', 't', 'r', 'b'):                   # bo crop neu co
        pic._element.blipFill.find('{http://schemas.openxmlformats.org/drawingml/2006/main}srcRect') is not None and \
            pic._element.blipFill.remove(pic._element.blipFill.find('{http://schemas.openxmlformats.org/drawingml/2006/main}srcRect'))
    w, h = Image.open(path).size
    if mode == 'w':
        pic.height = int(pic.width * h / w)
    elif mode == 'h':
        pic.width = int(pic.height * w / h)
    else:
        _, wm, hm = mode
        k = min(wm / w, hm / h)
        pic.width, pic.height = int(w * k), int(h * k)
        pic.left = int((SW - pic.width) / 2)
    print(f'slide {n}: {png} -> {pic.width/914400:.2f} x {pic.height/914400:.2f} in tai ({pic.left/914400:.2f}, {pic.top/914400:.2f})')
prs.save(DST)
print('->', DST)
