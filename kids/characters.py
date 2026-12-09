"""Tiny Wiggle Tales cast: original toddler-friendly characters, drawn in code (v2: extra cute).

draw_character(name, size=600, mood="happy", t=0.0) -> RGBA PIL image
Names: wiggle (the star!), pip, bo, luna, fizz.  Moods: happy, surprised, sleepy.
Chibi proportions: huge head, tiny body, huge sparkly eyes. Colours chosen to stand out on
bright green / blue / yellow backgrounds.
"""
import math
from PIL import Image, ImageDraw

SS = 3
DARK = (60, 38, 66)
CHEEK = (255, 128, 150)

CAST = {
    "wiggle": dict(name="Tiny Wiggle", kind="rainbow caterpillar"),
    "pip": dict(name="Pip", kind="duckling"),
    "bo": dict(name="Bo", kind="bear cub"),
    "luna": dict(name="Luna", kind="bunny"),
    "fizz": dict(name="Fizz", kind="fox"),
}


def _e(d, cx, cy, rx, ry, fill, outline=None, w=0):
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=fill, outline=outline, width=w)


def _eyes(d, cx, cy, spread, r, mood, blink, k, t=0.0):
    for s in (-1, 1):
        ex = cx + s * spread
        if blink or mood in ("sleepy", "yawn"):
            d.arc((ex - r, cy - r * 0.5, ex + r, cy + r), 200, 340, fill=DARK, width=int(7 * k))
        else:
            rr = r * (1.12 if mood == "surprised" else 1.0)
            _e(d, ex, cy, rr, rr * 1.12, DARK)
            _e(d, ex + rr * 0.1, cy + rr * 0.25, rr * 0.7, rr * 0.7, (90, 60, 110))      # soft iris
            _e(d, ex + rr * 0.28, cy - rr * 0.38, rr * 0.4, rr * 0.4, (255, 255, 255))   # big shine
            _e(d, ex - rr * 0.32, cy + rr * 0.42, rr * 0.2, rr * 0.2, (255, 255, 255))   # small shine


def _mouth(d, cx, cy, w, mood, k):
    if mood == "yawn":
        _e(d, cx, cy + w * 0.25, w * 0.34, w * 0.46, (150, 50, 70))
        _e(d, cx, cy + w * 0.5, w * 0.2, w * 0.18, (255, 140, 160))
    elif mood == "surprised":
        _e(d, cx, cy + w * 0.2, w * 0.26, w * 0.34, (150, 50, 70))
    elif mood == "sleepy":
        d.arc((cx - w * 0.3, cy - w * 0.15, cx + w * 0.3, cy + w * 0.3), 20, 160, fill=DARK, width=int(5 * k))
    else:                                                      # tiny open smile
        d.chord((cx - w * 0.5, cy - w * 0.25, cx + w * 0.5, cy + w * 0.6), 0, 180, fill=(160, 50, 80), outline=DARK, width=int(4 * k))
        _e(d, cx, cy + w * 0.36, w * 0.24, w * 0.12, (255, 140, 160))


def _cheeks(d, cx, cy, spread, k):
    for s in (-1, 1):
        _e(d, cx + s * spread, cy, 36 * k, 24 * k, CHEEK)
        _e(d, cx + s * spread - 8 * k, cy - 7 * k, 8 * k, 5 * k, (255, 205, 215))


def _shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def _star(d, x, y, R, fill):
    pts = []
    for i in range(10):
        r = R if i % 2 == 0 else R * 0.45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((x + math.cos(a) * r, y + math.sin(a) * r))
    d.polygon(pts, fill=fill)


def draw_character(name, size=600, mood="happy", t=0.0):
    S = size * SS
    k = S / 800.0
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bob = math.sin(t * 3) * 7 * k
    blink = (t % math.pi) < 0.2          # loops cleanly over t in [0, 2*pi)
    cx, cy = S / 2, S * 0.56 + bob
    ground = S * 0.90

    d.ellipse((cx - 230 * k, ground - 18 * k, cx + 230 * k, ground + 22 * k), fill=(0, 60, 40, 55))

    if name == "wiggle":
        pal = [(255, 168, 60), (255, 224, 70), (120, 222, 140), (110, 190, 255), (190, 150, 255)]
        for i in range(5):                                       # tail -> neck, each a bit bigger
            r = (50 + i * 10) * k
            x = cx + (215 - i * 88) * k
            y = ground - r - (8 + 12 * (0.5 + 0.5 * math.sin(t * 4 + i * 1.2))) * k
            col = pal[i]
            _e(d, x, ground - 10 * k, 30 * k, 15 * k, _shade(col, 0.78))                       # little feet
            _e(d, x, y, r, r, col)
            _e(d, x - r * 0.3, y - r * 0.35, r * 0.34, r * 0.22, _shade(col, 1.18))           # shine
            d.arc((x - r * 0.9, y - r * 0.9, x + r * 0.9, y + r * 0.9), 300, 60, fill=_shade(col, 0.88), width=int(6 * k))
        hx, hy = cx - 205 * k, ground - 215 * k - 10 * k * math.sin(t * 4)
        hr = 128 * k
        head = (255, 120, 185)
        for s in (-1, 1):                                        # antennae with glowing tips
            sway = math.sin(t * 5 + s) * 14 * k
            tip = (hx + s * 62 * k + sway + s * 20 * k, hy - hr - 78 * k)
            d.line([(hx + s * 42 * k, hy - hr * 0.85), (hx + s * 56 * k + sway * 0.5, hy - hr - 36 * k), tip], fill=_shade(head, 0.82), width=int(11 * k))
            _e(d, tip[0], tip[1] - 8 * k, 22 * k, 22 * k, (255, 236, 90))
            _e(d, tip[0] - 6 * k, tip[1] - 15 * k, 7 * k, 7 * k, (255, 255, 255))
        _e(d, hx, hy, hr * 1.15, hr, head)
        _e(d, hx - hr * 0.4, hy - hr * 0.55, hr * 0.28, hr * 0.14, (255, 178, 218))
        _eyes(d, hx, hy - 8 * k, 62 * k, 30 * k, mood, blink, k)
        _cheeks(d, hx, hy + 40 * k, 104 * k, k)
        _mouth(d, hx, hy + 44 * k, 40 * k, mood, k)
        _star(d, hx + hr * 0.7, hy - hr * 0.62, 17 * k, (255, 236, 90))
    else:
        if name == "pip":
            body = (255, 222, 80)
            belly = (255, 244, 180)
        elif name == "bo":
            body = (226, 164, 112)
            belly = (255, 226, 190)
        elif name == "luna":
            body = (214, 178, 250)
            belly = (255, 244, 255)
        else:
            body = (255, 152, 72)
            belly = (255, 240, 220)
        sh = _shade(body, 0.86)
        hy = cy - 70 * k
        # feet
        for s in (-1, 1):
            _e(d, cx + s * 78 * k, ground - 20 * k, 60 * k, 34 * k, sh if name != "pip" else (255, 160, 60))
        # extras behind the body
        if name == "fizz":
            tail = math.sin(t * 3) * 16 * k
            d.ellipse((cx + 90 * k, cy + 40 * k, cx + 330 * k + tail, cy + 260 * k), fill=body)
            d.ellipse((cx + 240 * k + tail, cy + 40 * k, cx + 330 * k + tail, cy + 150 * k), fill=(255, 255, 255))
        if name == "luna":
            sway = math.sin(t * 2) * 10 * k
            for s in (-1, 1):
                _e(d, cx + s * 100 * k + sway * s, hy - 240 * k, 60 * k, 120 * k, body)
                _e(d, cx + s * 100 * k + sway * s, hy - 232 * k, 32 * k, 92 * k, (255, 170, 210))
        if name == "bo":
            for s in (-1, 1):
                _e(d, cx + s * 160 * k, hy - 170 * k, 78 * k, 78 * k, body)
                _e(d, cx + s * 160 * k, hy - 165 * k, 44 * k, 44 * k, (255, 190, 180))
        if name == "fizz":
            for s in (-1, 1):
                d.polygon([(cx + s * 60 * k, hy - 150 * k), (cx + s * 200 * k, hy - 300 * k), (cx + s * 215 * k, hy - 90 * k)], fill=body)
                d.polygon([(cx + s * 105 * k, hy - 150 * k), (cx + s * 190 * k, hy - 255 * k), (cx + s * 195 * k, hy - 120 * k)], fill=(255, 190, 170))
        # tiny body
        _e(d, cx, cy + 150 * k, 150 * k, 128 * k, body)
        _e(d, cx, cy + 175 * k, 98 * k, 84 * k, belly)
        for s in (-1, 1):                                        # tiny arms
            wave = math.sin(t * 6) * 10 * k if (s == 1 and mood == "happy") else 0
            _e(d, cx + s * 148 * k, cy + 140 * k - wave, 40 * k, 62 * k, sh)
        if name == "pip":
            for s in (-1, 1):
                pass
        # huge head
        _e(d, cx, hy, 235 * k, 205 * k, body)
        _e(d, cx - 95 * k, hy - 110 * k, 62 * k, 34 * k, _shade(body, 1.15))      # soft highlight
        if name == "pip":
            for a in (-1, 0, 1):                                 # three little head feathers
                x = cx + a * 30 * k
                top = (x + a * 22 * k, hy - 275 * k + abs(a) * 22 * k)
                d.polygon([(x - 17 * k, hy - 185 * k), top, (x + 17 * k, hy - 185 * k)], fill=body)
                _e(d, top[0], top[1] + 8 * k, 13 * k, 13 * k, body)
        if name == "bo":
            _e(d, cx, hy + 55 * k, 98 * k, 72 * k, belly)                         # muzzle
            _e(d, cx, hy + 22 * k, 30 * k, 22 * k, (100, 60, 70))                 # nose
            _e(d, cx - 8 * k, hy + 14 * k, 8 * k, 5 * k, (255, 255, 255))
        if name == "fizz":
            for s in (-1, 1):                                    # white cheek fluff
                d.polygon([(cx + s * 232 * k, hy + 20 * k), (cx + s * 60 * k, hy + 105 * k), (cx + s * 120 * k, hy - 20 * k)], fill=(255, 245, 232))
            _e(d, cx, hy + 34 * k, 26 * k, 19 * k, (100, 60, 70))
        if name == "luna":
            _e(d, cx, hy + 36 * k, 22 * k, 15 * k, (255, 120, 170))
            _star(d, cx, hy - 150 * k, 28 * k, (255, 224, 80))
        if name == "pip":
            _e(d, cx, hy + 50 * k, 62 * k, 30 * k, (255, 150, 50))                # beak
            _e(d, cx - 12 * k, hy + 42 * k, 20 * k, 8 * k, (255, 195, 120))
        _eyes(d, cx, hy - 18 * k, 92 * k, 38 * k, mood, blink, k)
        _cheeks(d, cx, hy + 50 * k, 150 * k, k)
        if name == "pip":
            pass
        elif name == "bo":
            _mouth(d, cx, hy + 66 * k, 52 * k, mood, k)
        else:
            _mouth(d, cx, hy + 66 * k, 52 * k, mood, k)
        if name == "bo":                                         # coral scarf
            sc = (255, 105, 125)
            d.polygon([(cx - 120 * k, cy + 70 * k), (cx + 120 * k, cy + 70 * k), (cx + 100 * k, cy + 112 * k), (cx - 100 * k, cy + 112 * k)], fill=sc)
            d.polygon([(cx + 50 * k, cy + 100 * k), (cx + 102 * k, cy + 100 * k), (cx + 92 * k, cy + 195 * k), (cx + 46 * k, cy + 190 * k)], fill=sc)
            for yy in (130, 165):
                d.line((cx + 52 * k, cy + yy * k, cx + 98 * k, cy + (yy - 4) * k), fill=(255, 215, 220), width=int(7 * k))
    return im.resize((size, size), Image.LANCZOS)
