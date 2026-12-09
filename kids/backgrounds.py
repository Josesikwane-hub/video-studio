"""Giggle Grove: bright storybook backgrounds (1920x1080), drawn in code.

background(name, t) -> RGB PIL image.  Static art is drawn once at 2x and cached; clouds, sparkles,
water ripples and twinkling stars are animated on top.
Places: meadow, leaf_home, pond, den, star_hill, path
"""
import math
from PIL import Image, ImageDraw

W, H, SS = 1920, 1080, 2
_cache = {}


def _grad(top, bot, h=H):
    im = Image.new("RGB", (W * SS, h * SS))
    d = ImageDraw.Draw(im)
    for y in range(h * SS):
        f = y / (h * SS)
        d.line((0, y, W * SS, y), fill=tuple(int(top[i] + (bot[i] - top[i]) * f) for i in range(3)))
    return im


class P:
    """Tiny helper that draws in 1920x1080 coordinates onto a 2x canvas."""
    def __init__(self, im):
        self.im, self.d = im, ImageDraw.Draw(im)

    def ell(self, x, y, rx, ry, fill, outline=None, w=0):
        s = SS
        self.d.ellipse(((x - rx) * s, (y - ry) * s, (x + rx) * s, (y + ry) * s), fill=fill, outline=outline, width=w * s)

    def poly(self, pts, fill):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill)

    def rect(self, x0, y0, x1, y1, fill, r=0):
        if r:
            self.d.rounded_rectangle((x0 * SS, y0 * SS, x1 * SS, y1 * SS), radius=r * SS, fill=fill)
        else:
            self.d.rectangle((x0 * SS, y0 * SS, x1 * SS, y1 * SS), fill=fill)

    def line(self, pts, fill, w):
        self.d.line([(x * SS, y * SS) for x, y in pts], fill=fill, width=int(w * SS), joint="curve")

    def arc(self, box, a0, a1, fill, w):
        self.d.arc(tuple(v * SS for v in box), a0, a1, fill=fill, width=int(w * SS))


def hills(p, base, amp, freq, phase, col, step=20):
    pts = [(0, H)]
    for x in range(0, W + step, step):
        pts.append((x, base + amp * math.sin(x * freq + phase)))
    pts.append((W, H))
    p.poly(pts, col)


def flower(p, x, y, col, s=1.0, centre=(255, 230, 80)):
    p.line([(x, y), (x, y + 38 * s)], (70, 160, 60), 5 * s)
    for a in range(0, 360, 72):
        r = math.radians(a)
        p.ell(x + math.cos(r) * 13 * s, y + math.sin(r) * 13 * s, 10 * s, 10 * s, col)
    p.ell(x, y, 8 * s, 8 * s, centre)


def tree(p, x, base, h, canopy, trunk=(150, 100, 60)):
    p.rect(x - h * 0.07, base - h * 0.55, x + h * 0.07, base, trunk, r=8)
    for dx, dy, r in ((0, -0.72, 0.34), (-0.25, -0.55, 0.27), (0.25, -0.55, 0.27), (0, -0.52, 0.3)):
        p.ell(x + dx * h, base + dy * h, r * h, r * h, canopy)
    p.ell(x - 0.12 * h, base - 0.8 * h, 0.11 * h, 0.07 * h, tuple(min(255, c + 40) for c in canopy))


def mushroom(p, x, y, s=1.0, cap=(255, 90, 110)):
    p.rect(x - 14 * s, y - 36 * s, x + 14 * s, y, (255, 240, 220), r=8)
    p.d.pieslice(((x - 42 * s) * SS, (y - 80 * s) * SS, (x + 42 * s) * SS, (y + 4 * s) * SS), 180, 360, fill=cap)
    for dx, dy in ((-18, -48), (6, -58), (22, -40)):
        p.ell(x + dx * s, y + dy * s, 7 * s, 6 * s, (255, 255, 255))


def sun(p, x, y, r):
    for k, c in ((2.0, (255, 245, 170)), (1.55, (255, 236, 120)), (1.2, (255, 224, 80))):
        p.ell(x, y, r * k, r * k, c)
    p.ell(x, y, r, r, (255, 208, 50))


def _finish(im):
    return im.resize((W, H), Image.LANCZOS)


def _draw_meadow():
    im = _grad((120, 200, 255), (200, 240, 255)); p = P(im)
    sun(p, 1580, 190, 80)
    hills(p, 640, 50, 0.004, 0.5, (150, 225, 120))
    hills(p, 720, 45, 0.005, 2.0, (110, 205, 90))
    for x, b, h in ((140, 690, 290), (330, 670, 230), (1730, 700, 300)):
        tree(p, x, b, h, (60, 170, 80))
    hills(p, 830, 40, 0.006, 4.0, (84, 190, 70))
    for i, x in enumerate(range(80, 1900, 150)):
        flower(p, x + (i % 3) * 30, 880 + (i * 47) % 130, [(255, 100, 140), (255, 170, 60), (255, 255, 255), (170, 130, 255)][i % 4], 1.1)
    return _finish(im)


def _draw_leaf_home():
    im = _draw_meadow().resize((W * SS, H * SS)); p = P(im)
    p.ell(960, 610, 520, 290, (70, 180, 80))                           # big leaf Tiny Wiggle lives on
    p.ell(940, 590, 500, 270, (90, 205, 100))
    p.line([(450, 640), (1470, 560)], (50, 140, 60), 10)               # leaf vein
    for i in range(7):
        x = 560 + i * 130
        p.line([(x, 640 - i * 11), (x + 70, 540 - i * 6)], (60, 160, 70), 6)
        p.line([(x, 640 - i * 11), (x + 80, 740 - i * 6)], (60, 160, 70), 6)
    p.line([(960, 880), (940, 1080)], (60, 150, 60), 26)               # stem
    for x, y, c in ((300, 930, (255, 100, 140)), (1560, 950, (255, 170, 60)), (1700, 880, (170, 130, 255))):
        flower(p, x, y, c, 1.4)
    return _finish(im)


def _draw_pond():
    im = _grad((120, 205, 255), (205, 240, 255)); p = P(im)
    sun(p, 330, 190, 70)
    hills(p, 520, 40, 0.004, 1.0, (130, 215, 110))
    for x, b, h in ((1650, 580, 300), (1800, 600, 240)):
        tree(p, x, b, h, (55, 165, 85))
    p.rect(0, 600, W, H, (95, 205, 90))                                 # grassy bank
    p.ell(960, 640, 780, 190, (70, 190, 120)); p.ell(960, 645, 760, 176, (90, 170, 255)); p.ell(960, 632, 720, 158, (110, 195, 255))
    for x, y in ((420, 650), (760, 700), (1160, 610), (1500, 680)):
        p.ell(x, y, 80, 28, (60, 175, 90)); p.ell(x, y - 4, 70, 22, (90, 205, 100))
        p.poly([(x, y - 4), (x + 90, y - 20), (x + 90, y + 6)], (110, 195, 255))
    p.ell(1160, 582, 22, 14, (255, 130, 170)); p.ell(1160, 575, 12, 9, (255, 190, 210))
    for x in (110, 210, 1790, 1850):
        p.line([(x, 780), (x + 8, 600)], (70, 150, 60), 8); p.rect(x - 8, 580, x + 16, 640, (150, 95, 60), r=10)
    for x, y in ((250, 960), (1640, 990)):
        mushroom(p, x, y, 1.3)
    for i, x in enumerate(range(90, 1900, 230)):
        flower(p, x, 930 + (i * 41) % 90, [(255, 100, 140), (255, 255, 255), (170, 130, 255)][i % 3], 1.2)
    return _finish(im)


def _draw_den():
    im = _grad((150, 215, 255), (225, 245, 255)); p = P(im)
    hills(p, 700, 45, 0.004, 0.0, (120, 210, 100))
    p.rect(660, 120, 1260, 1080, (160, 105, 62), r=60)                  # big tree trunk home
    p.rect(700, 140, 1220, 1080, (180, 122, 74), r=50)
    p.ell(960, 140, 560, 230, (60, 170, 85)); p.ell(640, 210, 280, 190, (75, 185, 95)); p.ell(1290, 200, 290, 190, (70, 180, 90))
    p.ell(960, 100, 400, 140, (95, 205, 110))
    p.rect(820, 560, 1100, 1010, (110, 65, 40), r=140)                  # round door
    p.rect(850, 590, 1070, 1010, (255, 214, 120), r=120)                # warm glow inside
    p.ell(960, 800, 90, 120, (255, 236, 160))
    p.ell(1060, 810, 9, 9, (150, 95, 50))
    p.rect(780, 500, 1140, 540, (255, 105, 125), r=18)                  # little awning
    for x in (790, 850, 910, 970, 1030, 1090):
        p.ell(x, 540, 30, 22, (255, 105, 125))
    p.rect(500, 1020, 1420, 1080, (95, 195, 80))
    mushroom(p, 560, 1020, 1.6); mushroom(p, 1370, 1030, 1.3, (170, 130, 255))
    for x, y, c in ((380, 1000, (255, 170, 60)), (1520, 1010, (255, 100, 140))):
        flower(p, x, y, c, 1.5)
    return _finish(im)


def _draw_star_hill():
    im = _grad((52, 38, 120), (255, 140, 170)); p = P(im)
    p.ell(1500, 230, 100, 100, (255, 244, 200)); p.ell(1540, 210, 90, 90, (92, 70, 160))    # crescent moon
    p.ell(1500, 230, 100, 100, (255, 244, 200), None); p.ell(1545, 215, 88, 92, (96, 72, 164))
    hills(p, 760, 70, 0.003, 0.2, (110, 70, 170))
    hills(p, 860, 55, 0.004, 2.5, (80, 140, 120))
    p.ell(960, 880, 900, 220, (95, 185, 130))
    for x, y, c in ((300, 940, (255, 200, 90)), (1650, 980, (255, 150, 190)), (1450, 930, (255, 255, 255))):
        flower(p, x, y, c, 1.4)
    return _finish(im)


def _draw_path():
    im = _grad((130, 205, 255), (210, 240, 255)); p = P(im)
    sun(p, 1650, 170, 70)
    hills(p, 560, 50, 0.004, 0.8, (130, 215, 105))
    for x, b, h, c in ((100, 640, 360, (255, 150, 60)), (320, 600, 260, (255, 100, 120)), (1500, 610, 280, (255, 190, 60)), (1780, 660, 380, (60, 170, 85)), (560, 585, 200, (60, 170, 85))):
        tree(p, x, b, h, c)
    p.rect(0, 620, W, H, (95, 205, 90))
    p.poly([(930, 600), (1010, 600), (1500, 1080), (360, 1080)], (255, 226, 150))              # winding path
    p.poly([(950, 600), (990, 600), (1110, 860), (940, 1080), (700, 1080), (900, 840)], (255, 236, 175))
    p.rect(1210, 770, 1240, 960, (150, 95, 60), r=10)                                           # signpost
    p.rect(1130, 740, 1360, 810, (255, 220, 130), r=18); p.poly([(1360, 740), (1410, 775), (1360, 810)], (255, 220, 130))
    p.ell(1170, 775, 14, 14, (255, 105, 125)); p.ell(1200, 775, 14, 14, (255, 170, 60)); p.ell(1230, 775, 14, 14, (110, 195, 255))
    for x, y in ((200, 900), (1650, 920)):
        mushroom(p, x, y, 1.4)
    for i, x in enumerate(range(60, 1900, 210)):
        flower(p, x, 960 + (i * 37) % 90, [(255, 100, 140), (255, 255, 255), (170, 130, 255)][i % 3], 1.2)
    return _finish(im)


DRAW = {"meadow": _draw_meadow, "leaf_home": _draw_leaf_home, "pond": _draw_pond,
        "den": _draw_den, "star_hill": _draw_star_hill, "path": _draw_path}
SKY = {"meadow", "leaf_home", "pond", "den", "path"}
_cloud = None


def _cloud_sprite():
    global _cloud
    if _cloud is None:
        im = Image.new("RGBA", (420 * SS, 180 * SS), (0, 0, 0, 0)); p = P(im)
        for x, y, r in ((90, 110, 60), (170, 80, 75), (260, 95, 65), (330, 120, 50), (210, 125, 60)):
            p.ell(x, y, r, r * 0.85, (255, 255, 255, 235))
        _cloud = im.resize((420, 180), Image.LANCZOS)
    return _cloud


def background(name, t=0.0):
    if name not in _cache:
        _cache[name] = DRAW[name]()
    im = _cache[name].copy().convert("RGBA")
    d = ImageDraw.Draw(im)
    if name in SKY:
        cl = _cloud_sprite()
        for i, (x0, y, sp, sc) in enumerate(((100, 70, 18, 1.0), (900, 150, 12, 0.8), (1500, 60, 15, 0.9))):
            x = (x0 + t * sp) % (W + 500) - 420
            c = cl.resize((int(420 * sc), int(180 * sc)), Image.LANCZOS)
            im.alpha_composite(c, (int(x), y))
    if name == "star_hill":
        for i in range(60):
            x, y = (i * 211) % W, 30 + (i * 97) % 520
            a = 0.5 + 0.5 * math.sin(t * 2 + i)
            r = 3 + 3 * a
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 220, int(120 + 135 * a)))
    if name == "pond":
        for k in range(3):
            f = (t * 0.3 + k / 3) % 1
            d.ellipse((960 - 330 * f, 640 - 70 * f, 960 + 330 * f, 640 + 70 * f), outline=(255, 255, 255, int(140 * (1 - f))), width=4)
    if name in ("meadow", "leaf_home", "path", "den"):
        for i in range(10):
            x = (i * 193 + t * (20 + i * 3)) % W
            y = 480 + (i * 83) % 420 + math.sin(t * 2 + i) * 20
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 255, 200, 190))
    return im.convert("RGB")
