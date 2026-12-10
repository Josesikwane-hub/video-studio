"""Tiny Wiggle Tales YouTube banner (2560x1440). Output: banner.png next to this script's argument or cwd."""
import sys, math, random, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "kids"))
import backgrounds as B, characters
from PIL import Image, ImageDraw, ImageFont
characters.SS = 3
OUT = sys.argv[1] if len(sys.argv) > 1 else "banner.png"
W, H = 2560, 1440; SSb = B.SS
im = Image.new("RGB", (W * SSb, H * SSb)); gd = ImageDraw.Draw(im)
for y in range(H * SSb):
    f = y / (H * SSb); gd.line((0, y, W * SSb, y), fill=(int(110 + 105 * f), int(195 + 48 * f), int(255 - 12 * f)))
p = B.P(im)
B.sun(p, 2260, 200, 85)
def cloud(x, y, s):
    for dx, dy, r in ((0, 0, 60), (-70, 15, 45), (70, 15, 50), (30, -25, 50)): p.ell(x + dx * s, y + dy * s, r * s, r * s, (255, 255, 255))
for x, y, s in ((340, 200, 1.3), (900, 140, 1.0), (1560, 170, 1.1), (2000, 110, 0.9), (160, 430, 0.8)): cloud(x, y, s)
def hills(base, amp, freq, ph, col):
    p.poly([(0, H)] + [(x, base + amp * math.sin(x * freq + ph)) for x in range(0, W + 20, 20)] + [(W, H)], col)
hills(700, 50, 0.0032, 0.5, (150, 225, 120)); hills(790, 42, 0.004, 2.0, (112, 207, 92))
for x, b, h in ((110, 860, 360), (320, 840, 280), (2400, 870, 380), (2230, 850, 290)): B.tree(p, x, b, h, (60, 170, 80))
hills(880, 34, 0.005, 4.0, (86, 192, 72))
ground = 931
p.rect(0, ground - 40, W, H, (92, 198, 76))
def rr(x0, y0, x1, y1, r, c): p.d.rounded_rectangle((x0 * SSb, y0 * SSb, x1 * SSb, y1 * SSb), radius=r * SSb, fill=c)
p.line([(690, 860), (700, ground + 60)], (60, 150, 60), 20)                                   # Wiggle's leaf
p.ell(690, 790, 330, 150, (66, 176, 78)); p.ell(680, 770, 318, 140, (92, 208, 102))
p.line([(380, 800), (1000, 745)], (50, 140, 60), 8)
for i in range(6):
    x = 450 + i * 95; p.line([(x, 795 - i * 8), (x + 60, 700)], (60, 160, 70), 6); p.line([(x, 795 - i * 8), (x + 65, 860)], (60, 160, 70), 6)
p.ell(990, 845, 300, 115, (70, 190, 120)); p.ell(990, 852, 285, 102, (90, 170, 255)); p.ell(990, 840, 262, 90, (115, 198, 255))   # Pip's pond
p.ell(1100, 835, 44, 15, (60, 175, 90)); p.ell(880, 862, 40, 14, (60, 175, 90)); p.ell(1128, 816, 15, 10, (255, 130, 170)); p.ell(1128, 810, 8, 6, (255, 190, 210))
for x in (740, 1250): p.line([(x, 890), (x + 4, 740)], (70, 150, 60), 8); p.rect(x - 8, 722, x + 12, 775, (150, 95, 60), r=8)
p.rect(1130, 300, 1430, ground + 10, (160, 105, 62), r=80); p.rect(1148, 300, 1210, ground, (178, 122, 74), r=44)               # Bo's tree
for dx, dy, r in ((0, 0, 215), (-165, 70, 160), (165, 70, 160), (0, 80, 185)): p.ell(1280 + dx, 280 + dy, r, r * 0.85, (55, 165, 82))
p.ell(1195, 205, 70, 38, (120, 215, 130))
rr(1160, 545, 1400, ground + 10, 120, (110, 70, 40)); rr(1175, 562, 1385, ground + 10, 105, (255, 224, 130))
p.ell(1580, ground + 40, 290, 190, (112, 207, 92)); p.ell(1580, ground + 28, 278, 176, (136, 222, 108))                          # Luna's burrow
rr(1465, 700, 1695, ground + 10, 115, (120, 80, 50)); rr(1480, 717, 1680, ground + 10, 100, (92, 62, 46))
for ang in (190, 225, 315, 350): p.ell(1580 + math.cos(math.radians(ang)) * 250, ground - 40 + math.sin(math.radians(ang)) * 70, 24, 17, (255, 150, 176))
def star(x, y, R, col):
    p.poly([(x + math.cos(-math.pi / 2 + i * math.pi / 5) * (R if i % 2 == 0 else R * .45), y + math.sin(-math.pi / 2 + i * math.pi / 5) * (R if i % 2 == 0 else R * .45)) for i in range(10)], col)
star(1500, 745, 18, (255, 240, 150)); star(1665, 735, 22, (255, 225, 70))
p.ell(1880, ground + 60, 330, 300, (190, 125, 70)); p.ell(1880, ground + 48, 316, 285, (215, 150, 90))                          # Fizz's den
p.d.pieslice((1740 * SSb, 640 * SSb, 2020 * SSb, (ground + 260) * SSb), 180, 360, fill=(95, 60, 40)); p.rect(1740, ground - 60, 2020, ground + 40, (95, 60, 40))
p.rect(2200, ground - 230, 2224, ground + 10, (150, 95, 60), r=6)
p.poly([(2160, ground - 230), (2300, ground - 230), (2335, ground - 196), (2300, ground - 162), (2160, ground - 162)], (255, 214, 110))
for i, c in enumerate([(255, 110, 150), (255, 170, 60), (110, 190, 255)]): p.ell(2192 + i * 30, ground - 196, 9, 9, c)
random.seed(3)
for i, x in enumerate(range(40, W, 120)): B.flower(p, x + random.randint(-20, 20), ground + 50 + (i * 37) % 150, [(255, 100, 140), (255, 255, 255), (170, 130, 255), (255, 170, 60)][i % 4], 1.4)
B.mushroom(p, 470, ground + 110, 1.6); B.mushroom(p, 2130, ground + 120, 1.6)
bg = im.resize((W, H), Image.LANCZOS).convert("RGBA")
xs = [680, 980, 1280, 1580, 1880]
names = [("wiggle", "Tiny", (255, 80, 140), 176), ("pip", "Pip", (235, 160, 10), 224), ("bo", "Bo", (175, 105, 50), 232), ("luna", "Luna", (150, 105, 235), 238), ("fizz", "Fizz", (255, 120, 30), 228)]
NF = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 46)
d = ImageDraw.Draw(bg)
for i, (c, label, col, h) in enumerate(names):
    sp = characters.draw_character(c, 900, "happy", t=0.6 + i * 0.9); sp = sp.crop(sp.getbbox())
    sp = sp.resize((int(sp.width * h / sp.height), h), Image.LANCZOS)
    top = ground - sp.height + 6
    bg.alpha_composite(sp, (xs[i] - sp.width // 2, top))
    tw = d.textlength(label, font=NF); cx = xs[i] if c != "wiggle" else xs[i] - 45
    y1 = top - 16; y0 = y1 - 66
    d.rounded_rectangle((cx - tw / 2 - 30, y0, cx + tw / 2 + 30, y1), radius=33, fill=(255, 255, 255), outline=col, width=7)
    d.text((cx, (y0 + y1) / 2 + 2), label, font=NF, fill=col, anchor="mm")
LOGO = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 90)
cols = [(255, 90, 140), (255, 160, 50), (255, 215, 50), (110, 205, 120), (90, 180, 255), (170, 130, 255)]
t = "Tiny Wiggle Tales"; ws = [d.textlength(ch, font=LOGO) for ch in t]; x = (W - sum(ws)) / 2
for k, (ch, wd) in enumerate(zip(t, ws)):
    d.text((x, 502 + math.sin(k * 0.55) * 5), ch, font=LOGO, fill=cols[k % 6], stroke_width=9, stroke_fill=(255, 255, 255)); x += wd
bg.convert("RGB").save(OUT)
