# -*- coding: utf-8 -*-
"""
Dung lai slide Phan 1-5 (+ phu luc) cho "Active Rectifier.pptx" theo giao trinh
"Mo hinh hoa va dieu khien DTCS" (chuong 9) -> xuat ra "Active Rectifier_v3.pptx".
Ban v6: dung cau truc cua bai giang (Chap 4, Hinh 5.15): PI ap -> x sin -> PR -> u_s* -> chia u_dc -> PWM,
khong Notch, khong feedforward (T_ov = 25 ms). Dau ra bo PR la u_s*.
File goc KHONG bi sua.

Chay:  python build_slides.py
"""
import io
import os
import re
import shutil
import subprocess
import sys
import zipfile

from lxml import etree
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
from pptx_tools import EMU, NS, M, P, SlideBuilder, T, preview_slide
import slides_part4
import slides_part5

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
SRC = os.path.join(PROJ, "Active Rectifier.pptx")
OUT = os.path.join(PROJ, "Active Rectifier_v6.pptx")
SCR = os.environ.get("SCRATCH", os.path.join(PROJ, "_build"))
WORK = os.path.join(SCR, "build_deck")
PREV = os.path.join(SCR, "preview")
SKILL = os.path.normpath(os.environ["PPTX_SKILL"])
FIG = os.path.join(HERE, "figures")
RED = "C00000"

# ---------------------------------------------------------------------
# 0. Giai nen
# ---------------------------------------------------------------------
shutil.rmtree(WORK, ignore_errors=True)
os.makedirs(WORK)
zipfile.ZipFile(SRC).extractall(WORK)
os.makedirs(PREV, exist_ok=True)
for f in os.listdir(PREV):
    os.remove(os.path.join(PREV, f))


def rd(p):
    return open(os.path.join(WORK, p), encoding="utf-8").read()


def wr(p, s):
    open(os.path.join(WORK, p), "w", encoding="utf-8").write(s)


# ---------------------------------------------------------------------
# 1. Them slide (nhan ban slide5) sau slide11
# ---------------------------------------------------------------------
new_files = []
after = "slide11.xml"
N_NEW = 3 + 10 + 15 + 2 + 3   # Phan 3 (PLL, bang, kiem tra) + Phan 4 + Phan 5 + ket luan, tai lieu + phu luc A, B-D, E
#                                   + phu luc mo rong F..L
for _ in range(N_NEW):
    out = subprocess.run([sys.executable, os.path.join(SKILL, "add_slide.py"), WORK, "slide5.xml", "--after", after],
                         capture_output=True, text=True, cwd=SKILL)
    m = re.search(r"(slide\d+\.xml)", out.stdout.split("Created")[-1] if "Created" in out.stdout else out.stdout)
    if out.returncode != 0 or not m:
        print(out.stdout, out.stderr); raise SystemExit("add_slide that bai")
    new_files.append(m.group(1)); after = m.group(1)
print("Slide moi:", new_files)

# slide6..11 dang dung layout5 (Blank/Chart) -> doi sang layout4 nhu cac slide noi dung khac
for k in range(6, 12):
    rp = f"ppt/slides/_rels/slide{k}.xml.rels"
    wr(rp, re.sub(r"slideLayout\d+\.xml", "slideLayout4.xml", rd(rp)))

# ---------------------------------------------------------------------
# 2. Quan ly media / rels
# ---------------------------------------------------------------------
media_dir = os.path.join(WORK, "ppt", "media")
_media_idx = [max(int(re.findall(r"\d+", f)[0]) for f in os.listdir(media_dir))]


class Rels:
    def __init__(self, slide_file):
        self.path = f"ppt/slides/_rels/{slide_file}.rels"
        self.xml = rd(self.path)
        ids = [int(x) for x in re.findall(r'Id="rId(\d+)"', self.xml)]
        self.n = max(ids + [1]) + 100

    def add_media(self, png, ext="png"):
        _media_idx[0] += 1
        name = f"image{_media_idx[0]}.{ext}"
        open(os.path.join(media_dir, name), "wb").write(png)
        return self.add_target(f"../media/{name}")

    def add_target(self, target):
        self.n += 1
        rid = f"rId{self.n}"
        self.xml = self.xml.replace("</Relationships>",
                                    f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/'
                                    f'2006/relationships/image" Target="{target}"/></Relationships>')
        return rid

    def save(self):
        wr(self.path, self.xml)

    def map(self):
        return dict(re.findall(r'Id="(rId\d+)"[^>]*Target="([^"]+)"', self.xml) +
                    [(b, a) for a, b in re.findall(r'Target="([^"]+)"[^>]*Id="(rId\d+)"', self.xml)])


def fig_png(name, pad=12, d=FIG):
    """Doc hinh, cat vien trang, tra ve (bytes, ty le w/h)."""
    im = Image.open(os.path.join(d, name)).convert("RGB")
    px = im.load()
    W, H = im.size
    def blank_row(y): return all(sum(px[x, y]) > 735 for x in range(0, W, 2))
    def blank_col(x): return all(sum(px[x, y]) > 735 for y in range(0, H, 2))
    t = 0
    while t < H - 1 and blank_row(t): t += 1
    b = H - 1
    while b > t and blank_row(b): b -= 1
    l = 0
    while l < W - 1 and blank_col(l): l += 1
    r = W - 1
    while r > l and blank_col(r): r -= 1
    im = im.crop((max(0, l - pad), max(0, t - pad), min(W, r + pad), min(H, b + pad)))
    buf = io.BytesIO(); im.save(buf, "PNG")
    return buf.getvalue(), im.width / im.height


def subtitle(sb, text):
    return sb.text(0.37, 0.84, 12.59, [T(text, sz=2200, b=True, algn="ctr", after=0)])


def head(text, **kw):
    kw.setdefault("sz", 2000); kw.setdefault("b", True); kw.setdefault("after", 2)
    return T(text, **kw)


# ---------------------------------------------------------------------
# 3. Noi dung cac slide moi (vi tri 5..16 trong bai)
# ---------------------------------------------------------------------
SLIDES = []        # (file, ham dung)


def s_cau_truc(sb):
    subtitle(sb, "Cấu trúc điều khiển hai mạch vòng (bài giảng Chương 4, Hình 5.15)")
    png, ar = fig_png("fig_control_structure.png")
    w = 12.4; h = w / ar
    if h > 5.25:
        h = 5.25; w = h * ar
    sb.picture((13.333 - w) / 2, 1.5, w, h, png, "So do cau truc dieu khien")


def s_chuc_nang(sb):
    subtitle(sb, "Chức năng các khối trong cấu trúc điều khiển")
    rows = [
        [T("Khối"), T("Chức năng"), T("Ghi chú thiết kế")],
        [T("ĐC điện áp PI"), P([("m", r"u_{dc}^*-u_{dc}"), ("t", " → biên độ dòng đặt "), ("m", "I_m^*")]),
         P([("t", "Giới hạn "), ("m", r"0\le I_m^*\le 20\ \mathrm{A}"), ("t", ", chống bão hòa tích phân")])],
        [T("SOGI-PLL"), P([("t", "Góc pha "), ("m", r"\hat\theta"), ("t", " của lưới; "), ("m", r"i_s^*=I_m^*\sin\hat\theta")]),
         T("Hệ 1 pha: SOGI tạo điện áp trực giao (mục 9.4.2); PF ≈ 1")],
        [T("ĐC dòng điện PR"), P([("t", "Bám dòng sin 50 Hz; đầu ra là điện áp đặt "), ("m", "u_s^*"), ("t", " của cầu H")]),
         P([("t", "Khuếch đại vô cùng tại "), ("m", r"\omega_1"), ("t", " ⇒ sai lệch tĩnh bằng 0, khử nhiễu "), ("m", "e_n")])],
        [T("Khối chia"), P([("m", r"m=u_s^*/u_{dc}")]),
         P([("t", "Tách vòng dòng khỏi biến động của "), ("m", "u_{dc}"), ("t", " (kể cả gợn 100 Hz)")])],
        [T("PWM đơn cực"), P([("t", "So sánh "), ("m", r"\pm m"), ("t", " với sóng mang 20 kHz")]),
         P([("t", "PWM + cầu H có hệ số khuếch đại 1; sóng hài quanh "), ("m", "2f_s")])],
    ]
    sb.table(0.47, 1.5, [2.75, 4.6, 5.05], rows, sz=1500, row_h=0.6, name="Bang chuc nang")


def s_mo_hinh(sb, circuit_rid):
    subtitle(sb, "Mô hình trung bình tổng quát")
    sb.text(0.45, 1.45, 6.5, [
        head("Mô hình trung bình (9.82)"),
        M(r"L\frac{di_s}{dt}+r_Li_s=-m\,v_{dc}+e_n", sz=2000),
        M(r"C\frac{dv_{dc}}{dt}=m\,i_s-\frac{v_{dc}}{R}", sz=2000),
        P([("m", "m"), ("t", ": hệ số điều chế, "), ("m", r"-1\le m\le 1")], bullet=True),
        P([("t", "Chiều dòng "), ("m", "i_s"), ("t", " quy ước từ lưới về bộ biến đổi")], bullet=True),
        head("Điểm làm việc xác lập (9.83)", before=8),
        M(r"m_e=\frac{E-r_Li_{se}}{V_{dc}}\approx\frac{E}{V_{dc}}=\frac{311{,}1}{400}=0{,}778", sz=2000),
        M(r"\hat I_{se}=\frac{2P}{E}=\frac{2\cdot2000}{311{,}1}=12{,}86\ \mathrm{A}", sz=2000),
    ])
    w = 5.8; h = w * 760 / 1727
    sb.shapes.append(
        f'<p:pic><p:nvPicPr><p:cNvPr id="{sb.nid()}" name="So do mach luc"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/>'
        f'</p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill><a:blip r:embed="{circuit_rid}"/><a:stretch><a:fillRect/>'
        f'</a:stretch></p:blipFill><p:spPr><a:xfrm><a:off x="{int(7.1*EMU)}" y="{int(1.5*EMU)}"/>'
        f'<a:ext cx="{int(w*EMU)}" cy="{int(h*EMU)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'</p:spPr></p:pic>')
    sb.text(7.0, 1.5 + h + 0.25, 5.95, [
        head("Nhận xét"),
        P([("t", "Mô hình phi tuyến (tích "), ("m", r"m\,v_{dc}"), ("t", ", "), ("m", r"m\,i_s"), ("t", ")")], bullet=True),
        P([("m", "C"), ("t", " lớn ⇒ "), ("m", "v_{dc}"), ("t", " biến thiên chậm, "), ("m", "i_s"),
           ("t", " biến thiên nhanh ⇒ hai mạch vòng lồng nhau")], bullet=True),
        T("Tuyến tính hóa quanh điểm làm việc (9.84) ⇒ hàm truyền đối tượng (Phụ lục A)", bullet=True),
    ])


def s_ham_truyen(sb):
    subtitle(sb, "Hàm truyền đối tượng")
    sb.vline(6.67, 1.5, 5.25)
    sb.text(0.45, 1.45, 6.05, [
        head("Mạch vòng dòng điện", algn="ctr"),
        P([("m", "v_{dc}"), ("t", " ≈ const; "), ("m", "e_n"), ("t", " là nhiễu, bộ PR khử ở 50 Hz:")]),
        M(r"G_i(s)=\frac{\tilde i_s(s)}{\tilde m(s)}=\frac{V_{dc}}{Ls+r_L}\quad(9.85)", sz=2000),
        P([("t", "Chuẩn hóa "), ("m", r"m=u_s^*/v_{dc}"), ("t", ":")]),
        M(r"G_{iv}(s)=\frac{1}{Ls+r_L}=\frac{1}{0{,}005s+0{,}1}", sz=2000),
        P([("t", "Trễ số "), ("m", r"T_d=1{,}5T_s=75\ \mu\mathrm{s}"), ("t", " (mục 9.3.2.3):")]),
        M(r"G_{dt}(s)=\frac{e^{-sT_d}}{Ls+r_L}", sz=2000),
    ])
    sb.text(6.85, 1.45, 6.1, [
        head("Mạch vòng điện áp", algn="ctr"),
        P([("t", "Mạch vòng dòng ≈ 1; "), ("m", "I_s"), ("t", ": biên độ dòng đặt; tải "), ("m", "R"), ("t", ":")]),
        M(r"G_v(s)=\frac{\tilde v_{dc}(s)}{\tilde I_s(s)}=\frac{K_v}{T_vs+1}", sz=2000),
        M(r"K_v=\frac{m_eR}{4}=15{,}56\ \mathrm{\Omega},\quad T_v=\frac{RC}{2}=88\ \mathrm{ms}", sz=2000),
        T("Dạng như (9.87); hệ số tính từ cân bằng công suất P = E·I/2 (Phụ lục A)", sz=1600, i=True),
        T("Tải công suất không đổi:"),
        M(r"G_v(s)=\frac{E}{2CV_{dc}\,s}", sz=2000),
    ])


def s_pr(sb):
    subtitle(sb, "Tổng hợp bộ điều chỉnh dòng điện PR")
    sb.vline(6.67, 1.5, 4.55)
    sb.text(0.45, 1.45, 6.05, [
        head("Bộ điều chỉnh PR", algn="ctr"),
        M(r"G_{PR}(s)=K_p+\frac{K_r\,s}{s^2+2\omega_{rc}s+\omega_1^2}", sz=2000),
        P([("t", "Khuếch đại rất lớn tại "), ("m", r"\omega_1=100\pi\ \mathrm{rad/s}"),
           ("t", " ⇒ bám dòng sin 50 Hz, sai lệch tĩnh ≈ 0")], bullet=True),
        P([("m", r"\omega_{rc}=\pi\ \mathrm{rad/s}"), ("t", " (PR không lý tưởng): bền vững khi tần số lưới thay đổi ±1%")],
          bullet=True),
        P([("t", "Đối tượng có trễ: "), ("m", r"G_{dt}(s)=\frac{e^{-sT_d}}{Ls+r_L}")], bullet=True),
    ])
    sb.text(6.85, 1.45, 6.1, [
        P([("t", "Phương pháp "), ("m", r"\omega_c"), ("t", " – PM (9.108)–(9.109)")], sz=2000, b=True, algn="ctr", after=2),
        P([("t", "Chọn "), ("m", r"f_c=1\ \mathrm{kHz}\in[10f_1;\ f_s/10]"), ("t", ", PM = 60° (đã tính trễ)")],
          bullet=True),
        M(r"A_c=\mathrm{PM}-\left(\mathrm{arg}\,G_{dt}(j\omega_c)+180^\circ\right)=-3{,}18^\circ", sz=1800),
        M(r"K_p=\frac{\cos A_c}{\left|G_{dt}(j\omega_c)\right|}=31{,}37", sz=1800),
        M(r"K_r=\frac{\tan(-A_c)\,K_p\,(\omega_c^2-\omega_1^2)}{\omega_c}=10\,931", sz=1800),
    ])
    sb.text(0.45, 6.2, 12.45, [
        P([("t", "Đối chiếu: phương pháp băng thông (9.86) với "), ("m", r"f_{ib}=1\ \mathrm{kHz}"),
           ("t", " cho PM = 32°, và −19,5° khi tính trễ "), ("m", r"1{,}5T_s"), ("t", " ⇒ không dùng")],
          sz=1600, i=True, algn="ctr"),
    ])


def s_kiem_tra_dong(sb):
    subtitle(sb, "Kiểm tra mạch vòng dòng điện")
    png, ar = fig_png("fig_current_loop_bode.png")
    h = 5.3; w = h * ar
    sb.picture(0.4, 1.5, w, h, png, "Bode vong dong")
    x0 = 0.4 + w + 0.3
    W = 13.0 - x0
    rows = [[T("Trường hợp"), T("PM"), T("GM")],
            [T("Không trễ (mô phỏng nguyên lý)"), T("87,0°"), T("∞")],
            [P([("t", "Có trễ "), ("m", r"1{,}5T_s"), ("t", " (điều khiển số)")]), T("60,0°"), T("10,4 dB")]]
    y = sb.table(x0, 1.6, [W - 2.4, 1.1, 1.3], rows, sz=1600, row_h=0.45, name="Bang du tru")
    sb.text(x0, y + 0.2, W, [
        P([("t", "Tần số cắt "), ("m", r"f_c=1\ \mathrm{kHz}")], bullet=True),
        P([("m", r"\tau=2K_p/K_r=5{,}7\ \mathrm{ms}"), ("t", ": thời gian hội tụ sai lệch tại 50 Hz")], bullet=True),
        T("Tần số lưới 49,5–50,5 Hz: sai lệch biên độ dòng ≤ 0,13%", bullet=True),
        T("So với (9.86): PM 60° thay vì 32°, không có vọt lố cộng hưởng", bullet=True),
    ])


def s_pi_ap(sb):
    subtitle(sb, "Tổng hợp bộ điều chỉnh điện áp PI")
    sb.text(0.45, 1.45, 6.6, [
        head("Bộ điều chỉnh PI (9.88)–(9.90)"),
        M(r"G_{PI}(s)=K_{pv}\left(1+\frac{1}{T_{iv}s}\right),\quad T_{iv}=T_v", sz=1800),
        M(r"G_{kv}(s)=\frac{1}{T_{ov}s+1},\quad K_{pv}=\frac{T_v}{T_{ov}K_v}", sz=1800),
        head("Chọn hằng số thời gian vòng kín", before=8),
        P([("t", "Gợn 100 Hz của "), ("m", "u_{dc}"), ("t", " (7,2 V pp) qua "), ("m", "K_{pv}"),
           ("t", " sinh hài bậc 3 của dòng:")], bullet=True),
        M(r"H_3\approx\frac{K_{pv}\,\Delta V_{pp}}{4\hat I_s}<4\%\ \Rightarrow\ T_{ov}=25\ \mathrm{ms}\ (H_3\approx3{,}2\%)", sz=1700),
        M(r"K_{pv}=0{,}226\ \mathrm{A/V},\quad T_{iv}=88\ \mathrm{ms}", sz=1800),
        P([("t", "Giới hạn "), ("m", r"I_m^*\in[0;\ 20]\ \mathrm{A}"), ("t", ", chống bão hòa tích phân")], bullet=True),
    ])
    png, ar = fig_png("fig_voltage_loop_bode.png")
    w = 5.6; h = w / ar
    sb.picture(7.25, 1.5, w, h, png, "Bode vong ap")
    sb.text(7.15, 1.5 + h + 0.1, 5.8, [
        P([("m", r"f_c\approx6{,}4\ \mathrm{Hz}"), ("t", "; PM = 90° (100% tải), 82° (50%), 74° (P = const); GM = 48 dB")],
          sz=1600),
    ])


def s_pll(sb):
    subtitle(sb, "Vòng khóa pha SOGI-PLL (mục 9.4.2)")
    png, ar = fig_png("fig_sogi_pll.png")
    w = 9.4; h = w / ar
    sb.picture((13.333 - w) / 2, 1.42, w, h, png, "So do SOGI-PLL")
    y = 1.42 + h + 0.1
    sb.text(0.45, y, 6.2, [
        head("Khâu SOGI (9.104)", sz=1800),
        M(r"H_d=\frac{2\xi\omega_ns}{s^2+2\xi\omega_ns+\omega_n^2},\ \ H_q=\frac{2\xi\omega_n^2}{s^2+2\xi\omega_ns+\omega_n^2}",
          sz=1600),
        P([("m", r"\omega_n=100\pi\ \mathrm{rad/s},\ \xi=1/\sqrt{2}"), ("t", " (k = √2)")], sz=1600),
    ])
    sb.text(6.85, y, 6.1, [
        head("Bộ điều chỉnh PI (9.100)–(9.102)", sz=1800),
        M(r"K_p=2\xi\omega_n=178{,}4,\quad K_i=\omega_n^2=15\,791", sz=1600),
        P([("m", r"\xi=0{,}71,\ \omega_n=2\pi\cdot20\ \mathrm{rad/s}"),
           ("t", "; xác lập ≈ 45 ms")], sz=1600),
    ])


def s_bang_tham_so(sb):
    subtitle(sb, "Bảng tổng hợp tham số bộ điều khiển")
    rows = [
        [T("Khối"), T("Tham số"), T("Giá trị"), T("Cơ sở")],
        [T("Mạch lực"), P([("m", "f_s"), ("t", ", điều chế")]), T("20 kHz, đơn cực"), T("Mục 1.3; mục 2.5.2")],
        [T("ĐC dòng điện PR"), P([("m", r"K_p;\ K_r")]), T("31,37 Ω; 10 931 Ω/s"), T("(9.108)–(9.109)")],
        [T(""), P([("m", r"\omega_1;\ \omega_{rc}")]), T("314,16 rad/s; π rad/s"), T("PR không lý tưởng")],
        [T("ĐC điện áp PI"), P([("m", r"K_{pv};\ T_{iv}")]), T("0,226 A/V; 88 ms"), T("(9.90), T_ov = 25 ms")],
        [T(""), P([("t", "Giới hạn "), ("m", "I_m^*")]), T("[0; 20] A"), T("Chống bão hòa tích phân")],
        [T("SOGI"), P([("m", r"k=2\xi")]), T("√2"), T("(9.104)")],
        [T("PI của PLL"), P([("m", r"K_p;\ K_i")]), T("178,4; 15 791"), T("(9.102), ξ = 0,71")],
        [T("Trễ số"), P([("m", "T_d")]), P([("t", "75 µs = "), ("m", r"1{,}5T_s")]), T("Mục 9.3.2.3")],
    ]
    sb.table(0.47, 1.5, [2.8, 3.0, 3.4, 3.2], rows, sz=1600, row_h=0.45, name="Bang tham so")


def s_kiem_tra_so_bo(sb):
    subtitle(sb, "Kiểm tra sơ bộ trên mô hình trung bình")
    png, ar = fig_png("fig_avg_model_check.png")
    h = 5.35; w = h * ar
    sb.picture(0.4, 1.5, w, h, png, "Kiem tra mo hinh trung binh")
    x0 = 0.4 + w + 0.25
    W = 13.05 - x0
    sb.text(x0, 1.45, W, [
        head("Kịch bản"),
        P([("t", "Khởi động 50% tải, "), ("m", "v_{dc}^*"), ("t", " tăng dốc lên 400 V")], bullet=True),
        T("t = 0,4 s: tải 50% → 100%", bullet=True),
        T("t = 0,9 s: lưới 198 V; t = 1,4 s: lưới 242 V", bullet=True),
        head("Kết quả", before=8),
        P([("m", "V_{dc}"), ("t", " = 400 V xác lập, gợn 7,6 V pp (1,9%)")], bullet=True),
        T("Nhảy tải: sụt 20,9 V, hồi phục về ±1% sau 0,20 s", bullet=True),
        P([("m", r"|i_s-i_s^*|<0{,}25\ \mathrm{A}"), ("t", ", dòng cùng pha "), ("m", "e_n"),
           ("t", "; THD 3,4% (hài bậc 3 do gợn 100 Hz)")], bullet=True),
        T("Mô hình trung bình, chưa có đóng cắt – mô phỏng đầy đủ ở Phần 4", sz=1600, i=True, before=8),
    ])


def s_phu_luc_a(sb):
    subtitle(sb, "A. Hàm truyền đối tượng mạch vòng điện áp")
    sb.text(0.45, 1.45, 12.45, [
        P([("t", "Mạch vòng dòng lý tưởng: "), ("m", r"i_s=I\sin\theta,\ e_n=E\sin\theta"),
           ("t", " ⇒ công suất trung bình phía lưới:")]),
        M(r"\bar p=\frac{EI}{2}-\frac{r_LI^2}{2}\approx\frac{EI}{2}", sz=1800),
        T("Cân bằng năng lượng trên tụ (tải R):"),
        M(r"\frac{d}{dt}\left(\frac{1}{2}Cv_{dc}^2\right)=\frac{EI}{2}-\frac{v_{dc}^2}{R}", sz=1800),
        P([("t", "Tuyến tính hóa quanh "), ("m", r"(V_{dc},\ I_e)"), ("t", ":")]),
        M(r"CV_{dc}\frac{d\tilde v_{dc}}{dt}=\frac{E}{2}\tilde I-\frac{2V_{dc}}{R}\tilde v_{dc}\ \Rightarrow\ "
          r"G_v(s)=\frac{m_eR/4}{(RC/2)\,s+1}", sz=1800),
        T("So với (9.87): thêm hệ số 1/2 vì I là biên độ dòng sin (công suất trung bình E·I/2)", bullet=True),
        P([("t", "Hằng số thời gian RC/2 vì công suất phía lưới do mạch vòng dòng áp đặt, không phụ thuộc "),
           ("m", "v_{dc}")], bullet=True),
        P([("t", "Tải công suất không đổi: "), ("m", r"CV_{dc}\,d\tilde v_{dc}/dt=(E/2)\,\tilde I"), ("t", " ⇒ "),
           ("m", r"G_v=E/(2CV_{dc}s)")], bullet=True),
    ])


def s_phu_luc_b(sb):
    subtitle(sb, "B, C, D. Một số biến đổi bổ sung")
    sb.vline(6.67, 1.5, 5.25)
    sb.text(0.45, 1.45, 6.05, [
        head("B. Bộ PR tại tần số cắt"),
        M(r"G_{PR}(j\omega_c)=K_p-j\frac{K_r\omega_c}{\omega_c^2-\omega_1^2}", sz=1800),
        M(r"\mathrm{arg}\,G_{PR}(j\omega_c)=A_c,\quad\left|G_{PR}(j\omega_c)\right|=\frac{K_p}{\cos A_c}", sz=1800),
        P([("t", "Cực kín gần "), ("m", r"\omega_1"), ("t", ":")]),
        M(r"s\approx-\frac{K_r}{2K_p}\pm j\omega_1\ \Rightarrow\ \tau=\frac{2K_p}{K_r}", sz=1800),
    ])
    sb.text(6.85, 1.45, 6.1, [
        head("C. Hài bậc 3 do gợn 100 Hz"),
        M(r"i_s^*=(I_m+a\,\cos2\omega t)\sin\omega t", sz=1800),
        M(r"=I_m\sin\omega t+\frac{a}{2}\left[\sin(3\omega t)-\sin(\omega t)\right]", sz=1800),
        P([("m", r"a=K_{pv}\Delta V_{dc}/2=0{,}82\ \mathrm{A}"), ("t", " ⇒ hài bậc 3: "),
           ("m", r"a/2\approx3{,}2\%\ \hat I_s")]),
        head("D. Gợn điện áp 100 Hz", before=8),
        M(r"CV_{dc}\frac{d\tilde v}{dt}=-P\,\cos2\omega t\quad\Rightarrow\quad\Delta V_{pp}=\frac{P}{\omega CV_{dc}}", sz=1800),
    ])


def parse_results(path):
    """Doc results_*.txt cua run_case.m -> {ten: so lieu 100% tai + nhay tai}."""
    txt = open(path, encoding="utf-8").read()
    out = {}
    for blk in txt.split("\n=== ")[1:]:
        name = re.search(r"\((\w+)\) ===", blk).group(1)
        num = r"(-?[\d.]+)"
        m = re.search(rf"\[100% tai\] Vdc = {num} V, gon pp = {num} V, I1 = {num} A, P = {num} W, PF = {num}, "
                      rf"lech pha = {num} deg\s+THD_i = {num} %.*?\n\s+TDD = {num} %, H3/H5/H7/H9 = {num}/{num}/{num}",
                      blk, re.S)
        v = [float(x) for x in m.groups()]
        sag = re.search(rf"sut {num} V sau {num} ms, ve \+/-1% sau {num} ms", blk).groups()
        ov = re.search(rf"vot {num} V, ve \+/-1% sau {num} ms", blk).groups()
        st = re.search(rf"\|i_s\|max = {num} A, \|i_s - i_s\*\|max = {num} A", blk).groups()
        h = re.search(rf"\[50% tai\] Vdc = {num} V, gon pp = {num} V, I1 = {num} A, P = {num} W, PF = {num}, "
                      rf"lech pha = {num} deg\s+THD_i = {num} %.*?\n\s+TDD = {num} %, H3/H5/H7/H9 = {num}/{num}/{num}",
                      blk, re.S)
        hv = [float(x) for x in h.groups()]
        half = dict(Vdc=hv[0], Vpp=hv[1], PF=hv[4], phi=hv[5], THD=hv[6], TDD=hv[7], H3=hv[8], H5=hv[9], H7=hv[10],
                    ieee="Dat IEEE 1547 (50% tai): true" in blk)
        trk = float(re.search(rf"\[100% tai\].*?\|i-i\*\|max = {num} A", blk, re.S).group(1))
        out[name] = dict(half=half, trk=trk, Vdc=v[0], Vpp=v[1], I1=v[2], P=v[3], PF=v[4], phi=v[5], THD=v[6], TDD=v[7], H3=v[8], H5=v[9],
                         H7=v[10], sag=float(sag[0]), rec=float(sag[2]), over=float(ov[0]), rec2=float(ov[1]),
                         imax=float(st[0]), ierr=float(st[1]),
                         ieee="Dat IEEE 1547 (100% tai): true" in blk)
    return out


GRID = parse_results(os.path.join(PROJ, "simulation", "results_base.txt"))   # cau truc bai giang (run_base.m)
_fc = lambda x, n=2: f"{x:.{n}f}".replace(".", ",")


def grid_remark(g):
    lo, hi = g["c_198"], g["c_242"]
    return [
        P([("m", "V_{dc}"), ("t", f" giữ 400 V trên cả dải lưới; biên độ dòng tự thay đổi theo "), ("m", r"\hat I_s=2P/E"),
           ("t", f" ({_fc(lo['I1'], 1)} A ở 198 V, {_fc(hi['I1'], 1)} A ở 242 V)")], bullet=True, sz=1400),
        P([("t", f"PF ≥ {_fc(min(lo['PF'], hi['PF']), 4)}; TDD {_fc(lo['TDD'])}% (198 V) và {_fc(hi['TDD'])}% (242 V)"
                 + (" < 5%" if max(lo["TDD"], hi["TDD"]) < 5 else "")
                 + f"; không bão hòa điều chế ở 242 V")],
          bullet=True, sz=1400),
    ]


def s_ket_luan(sb):
    subtitle(sb, "Kết quả đạt được và hướng phát triển")
    g = GRID
    lo, hi, ci, ch, di, dh = g["c_198"], g["c_242"], g["c_ideal"], g["c_harm"], g["d_ideal"], g["d_harm"]
    rows = [
        [T("Nội dung"), T("Kết quả")],
        [T("Mô hình hóa"), T("Mô hình trung bình, hàm truyền đối tượng của mạch vòng dòng điện và điện áp")],
        [T("Tổng hợp bộ điều chỉnh"),
         [P([("t", "PR dòng (đầu ra "), ("m", "u_s^*"), ("t", "): "), ("m", r"f_c=1\ \mathrm{kHz}"),
             ("t", ", PM = 60° (đã tính trễ "), ("m", r"1{,}5T_s"), ("t", ")")]),
          P([("t", "PI áp: "), ("m", r"T_{ov}=25\ \mathrm{ms}"), ("t", ", "),
             ("m", r"f_c\approx6{,}4\ \mathrm{Hz}"), ("t", "; SOGI-PLL 20 Hz")])]],
        [T("Mô phỏng (liên tục)"),
         [P([("m", "V_{dc}"), ("t", f" = 400 V; PF = {_fc(ci['PF'], 3)}; THD dòng {_fc(ci['THD'])}% < 5%")]),
          T(f"Nhảy tải 50% ↔ 100%: lệch áp {_fc(ci['sag'], 1)} / {_fc(ci['over'], 1)} V (< 5%), hồi phục 0,2 s"),
          T(f"Lưới ±10%: giữ 400 V, TDD {_fc(min(lo['TDD'], hi['TDD']))}–{_fc(max(lo['TDD'], hi['TDD']))}%")]],
        [T("Điều khiển số (DSP)"),
         [P([("m", r"f_s=20\ \mathrm{kHz}"), ("t", ", ADC 12 bit, float32; PR hai khâu tích phân; SOGI Tustin + prewarp")]),
          T(f"Kết quả trùng với bộ điều khiển liên tục: TDD {_fc(di['TDD'])}% so với {_fc(ci['TDD'])}%")]],
    ]
    y = sb.table(0.47, 1.45, [3.4, 9.0], rows, sz=1500, row_h=0.42, name="Bang ket luan")
    sb.text(0.47, y + 0.12, 12.4, [
        head("Hạn chế và hướng phát triển"),
        P([("t", f"Hài bậc 3 ({_fc(ci['H3'])}%) do gợn 100 Hz của "), ("m", "u_{dc}"),
           ("t", f" qua PI áp; lưới méo (THD áp 7,1%): TDD {_fc(ch['TDD'])}% (số: {_fc(dh['TDD'])}%) vì PR chỉ khử "),
           ("m", "e_n"), ("t", " ở 50 Hz ⇒ hướng cải thiện: lọc Notch 100 Hz, feedforward "), ("m", "e_n")],
          bullet=True, sz=1500),
        T("Chưa xét thời gian chết, sai lệch tham số L, C và kiểm chứng thực nghiệm trên DSP", bullet=True, sz=1500),
    ])


def s_tai_lieu(sb):
    subtitle(sb, "Tài liệu tham khảo")
    refs = [
        "[1] Vũ Hoàng Phương, Bài giảng học phần Điều khiển điện tử công suất (EE4331): “Thiết kế điều khiển tuyến tính "
        "cho bộ biến đổi nghịch lưu nguồn áp một pha”, Đại học Bách khoa Hà Nội.",
        "[2] Giáo trình “Mô hình hóa và điều khiển điện tử công suất”, 2019, chương 2 và chương 9 "
        "(các công thức (9.xx) trong bài).",
        "[3] Vũ Hoàng Phương, Tài liệu “Điều khiển số cho bộ biến đổi điện tử công suất” (Digital PE).",
        "[4] IEEE Std 1547, Standard for Interconnection and Interoperability of Distributed Energy Resources with "
        "Associated Electric Power Systems Interfaces (giới hạn sóng hài dòng điện).",
    ]
    sb.text(0.7, 1.7, 11.9, [T(r, sz=1800, after=14) for r in refs])


EXTRA = slides_part4.make({"fig_png": fig_png, "subtitle": subtitle, "head": head, "FIG": FIG, "GRID": GRID,
                           "GRID_REMARK": grid_remark})
EXTRA5 = slides_part5.make({"fig_png": fig_png, "subtitle": subtitle, "head": head, "FIG": FIG, "GRID": GRID})

CONTENT = [
    ("slide5.xml", "2. Cấu trúc điều khiển", s_cau_truc),
    ("slide6.xml", "2. Cấu trúc điều khiển", s_chuc_nang),
    ("slide7.xml", "3. Mô hình hóa, tổng hợp bộ điều chỉnh", "mo_hinh"),
    ("slide8.xml", "3. Mô hình hóa, tổng hợp bộ điều chỉnh", s_ham_truyen),
    ("slide9.xml", "3. Mô hình hóa, tổng hợp bộ điều chỉnh", s_pr),
    ("slide10.xml", "3. Mô hình hóa, tổng hợp bộ điều chỉnh", s_kiem_tra_dong),
    ("slide11.xml", "3. Mô hình hóa, tổng hợp bộ điều chỉnh", s_pi_ap),
]
T3 = "3. Mô hình hóa, tổng hợp bộ điều chỉnh"
_seq = ([(T3, s_pll), (T3, s_bang_tham_so), (T3, s_kiem_tra_so_bo)]
        + [("4. Mô phỏng, kiểm chứng", fn) for fn in EXTRA["p4"]]
        + [("5. Thiết kế điều khiển số", fn) for fn in EXTRA5["p5"]]
        + [("6. Kết luận", s_ket_luan), ("Tài liệu tham khảo", s_tai_lieu)]
        + [("Phụ lục", fn) for fn in [s_phu_luc_a, s_phu_luc_b] + EXTRA5["appendix"]])
assert len(_seq) == N_NEW, f"N_NEW = {N_NEW} nhung co {len(_seq)} slide moi"
CONTENT += [(new_files[k], t, fn) for k, (t, fn) in enumerate(_seq)]

for pos, (fname, title, fn) in enumerate(CONTENT, start=5):
    rels = Rels(fname)
    # bo cac quan he anh/notes cu cua slide (neu co), chi giu layout
    rels.xml = re.sub(r'<Relationship [^>]*relationships/(image|notesSlide)"[^>]*/>', "", rels.xml)
    sb = SlideBuilder(title, pos, rels.add_media)
    if fn == "mo_hinh":
        s_mo_hinh(sb, rels.add_target("../media/image14.png"))
    else:
        fn(sb)
    wr(f"ppt/slides/{fname}", sb.xml())
    rels.save()
    print(f"  vi tri {pos:2d}: {fname:12s} {title} – {getattr(fn, '__name__', fn)}")

# notesSlide cua slide5 cu khong con thuoc slide nao -> xoa tham chieu trong notesSlide2 rels (clean.py se don)
# ---------------------------------------------------------------------
# 4. Sua slide 1, 2, 4
# ---------------------------------------------------------------------
s1 = rd("ppt/slides/slide1.xml")
s1 = s1.replace("Nguyễn Hoàng Phương", "Vũ Hoàng Phương")
if "Vũ Hoàng Phương" not in s1:
    # ten co the bi tach thanh nhieu run
    s1 = re.sub(r"(<a:t>[^<]*?)Nguyễn(</a:t>)", r"\1Vũ\2", s1)
s1 = re.sub(r'<p:sp><p:nvSpPr><p:cNvPr id="\d+" name="Slide Number Placeholder[^"]*">.*?</p:sp>', "", s1, count=1, flags=re.S)
assert "Slide Number Placeholder" not in s1
wr("ppt/slides/slide1.xml", s1)

# slide 2: doi noi dung muc 03 <-> 04
s2 = etree.fromstring(rd("ppt/slides/slide2.xml").encode("utf-8"))
A = "{%s}" % NS["a"]


def set_box_text(root, name, text):
    for sp in root.iter("{%s}sp" % NS["p"]):
        c = sp.find(".//{%s}cNvPr" % NS["p"])
        if c is not None and c.get("name") == name:
            p = sp.find(f".//{A}p")
            runs = p.findall(f"{A}r")
            runs[0].find(f"{A}t").text = text
            for r in runs[1:]:
                p.remove(r)
            return True
    return False


assert set_box_text(s2, "TextBox 12", "Mô hình hóa, tổng hợp bộ điều chỉnh")
assert set_box_text(s2, "TextBox 50", "Mô phỏng, kiểm chứng")
assert set_box_text(s2, "TextBox 54", "Thiết kế điều khiển số")
assert set_box_text(s2, "TextBox 58", "Kết luận")
assert set_box_text(s2, "Slide Number Placeholder 4", "2")
for _sp in s2.iter("{%s}sp" % NS["p"]):
    if _sp.find(".//{%s}cNvPr" % NS["p"]).get("name") == "TextBox 58":
        _sp.find(f".//{A}xfrm/{A}ext").set("cx", "2400000")
wr("ppt/slides/slide2.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' +
   etree.tostring(s2, encoding="unicode"))

# slide 4: bo sung "He so dieu che" va "Ung suat van"
r4 = Rels("slide4.xml")
sb4 = SlideBuilder("", 4, r4.add_media)
sb4.next_id = 200
sb4.text(6.33, 4.5, 6.88, [
    M(r"\hat U_s=\sqrt{2}\left|E_n-(r_L+j\omega L)I_s\right|=341{,}6\ \mathrm{V}", sz=2000),
    T("(lưới 242 V, 50,5 Hz, 2 kW)", sz=1600, i=True),
    M(r"m_{\max}=\frac{\hat U_s}{V_{dc}}=\frac{341{,}6}{400}=0{,}854<1", sz=2000),
], name="TextBox He so dieu che")
sb4.text(0.0, 5.45, 5.94, [
    T("Ứng suất van", sz=2000, b=True, algn="ctr"),
    M(r"V_{CE,\max}\approx403{,}6\ \mathrm{V},\quad I_{C,\max}\approx14{,}5\ \mathrm{A}", sz=2000),
    T("⇒ chọn IGBT 650 V / ≥ 30 A", sz=1800),
], name="TextBox Ung suat van")
s4 = rd("ppt/slides/slide4.xml")
s4 = s4.replace("</p:spTree>", "".join(sb4.shapes) + "</p:spTree>", 1)
wr("ppt/slides/slide4.xml", s4)
r4.save()

# ---------------------------------------------------------------------
# 5. Sap xep: slide cam on (slide12) xuong cuoi
# ---------------------------------------------------------------------
pres = rd("ppt/presentation.xml")
prels = rd("ppt/_rels/presentation.xml.rels")
rid12 = re.search(r'Id="(rId\d+)"[^>]*Target="slides/slide12.xml"', prels) or \
    re.search(r'Target="slides/slide12.xml"[^>]*Id="(rId\d+)"', prels)
rid12 = rid12.group(1)
m = re.search(rf'<p:sldId id="\d+" r:id="{rid12}"/>', pres)
pres = pres.replace(m.group(0), "")
pres = pres.replace("</p:sldIdLst>", m.group(0) + "</p:sldIdLst>")
wr("ppt/presentation.xml", pres)

# ---------------------------------------------------------------------
# 6. Don dep, nen, kiem tra
# ---------------------------------------------------------------------
subprocess.run([sys.executable, os.path.join(SKILL, "clean.py"), WORK], cwd=SKILL, check=True)
if os.path.exists(OUT):
    os.remove(OUT)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    ct = os.path.join(WORK, "[Content_Types].xml")
    z.write(ct, "[Content_Types].xml")
    for base, _, files in os.walk(WORK):
        for f in files:
            full = os.path.join(base, f)
            arc = os.path.relpath(full, WORK).replace("\\", "/")
            if arc != "[Content_Types].xml":
                z.write(full, arc)
print("Da ghi:", OUT)

# ---------------------------------------------------------------------
# 7. Preview tung slide (gan dung) de kiem tra bo cuc
# ---------------------------------------------------------------------
pres = rd("ppt/presentation.xml")
prels = rd("ppt/_rels/presentation.xml.rels")
rmap = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="([^"]+)"', prels))
order = re.findall(r'<p:sldId id="\d+" r:id="(rId\d+)"/>', pres)
for k, rid in enumerate(order, start=1):
    f = rmap[rid].split("/")[-1]
    rl = Rels(f)
    lay = re.search(r'slideLayout(\d+)\.xml', rl.xml).group(1)
    lrels = rd(f"ppt/slideLayouts/_rels/slideLayout{lay}.xml.rels")
    bgm = re.search(r'Target="\.\./media/([^"]+)"', lrels)
    bg = os.path.join(media_dir, bgm.group(1)) if bgm else os.path.join(media_dir, "image5.png")
    preview_slide(rd(f"ppt/slides/{f}"), rl.map(), media_dir, bg, os.path.join(PREV, f"p{k:02d}.png"))
print("Preview:", PREV)
