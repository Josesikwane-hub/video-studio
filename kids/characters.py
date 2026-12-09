"""Original toddler-friendly animal characters, drawn in code (smooth cartoon, supersampled).

draw_character(name, size=600, mood="happy", t=0.0) -> RGBA PIL image
Moods: happy, surprised, sleepy.  t drives gentle blinking / bobbing.
"""
import math
from PIL import Image, ImageDraw

SS = 3  # supersampling for smooth edges

CAST = {
    "pip": dict(name="Pip", kind="duckling", body=(255, 214, 64)),
    "bo": dict(name="Bo", kind="bear cub", body=(176, 112, 72)),
    "luna": dict(name="Luna", kind="bunny", body=(190, 160, 235)),
    "fizz": dict(name="Fizz", kind="fox", body=(255, 140, 56)),
}


def _e(d, cx, cy, rx, ry, fill, outline=None, w=0):
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=fill, outline=outline, width=w)


def _face(d, cx, cy, spread, eye_r, mood, blink, k):
    dark = (40, 30, 40)
    for s in (-1, 1):
        ex = cx + s * spread
        if blink or mood == "sleepy":
            d.arc((ex - eye_r, cy - eye_r * 0.4, ex + eye_r, cy + eye_r * 0.9), 200, 340, fill=dark, width=int(5 * k))
        else:
            r = eye_r * (1.15 if mood == "surprised" else 1.0)
            _e(d, ex, cy, r, r * 1.1, dark)
            _e(d, ex + r * 0.3, cy - r * 0.35, r * 0.38, r * 0.38, (255, 255, 255))
            _e(d, ex - r * 0.3, cy + r * 0.35, r * 0.18, r * 0.18, (255, 255, 255))


def _mouth(d, cx, cy, w, mood, k):
    dark = (40, 30, 40)
    if mood == "surprised":
        _e(d, cx, cy + w * 0.2, w * 0.28, w * 0.36, (120, 40, 50))
    elif mood == "sleepy":
        d.arc((cx - w * 0.3, cy - w * 0.1, cx + w * 0.3, cy + w * 0.3), 20, 160, fill=dark, width=int(4 * k))
    else:
        d.chord((cx - w * 0.5, cy - w * 0.3, cx + w * 0.5, cy + w * 0.55), 0, 180, fill=(120, 40, 50), outline=dark, width=int(4 * k))
        _e(d, cx, cy + w * 0.34, w * 0.2, w * 0.1, (255, 130, 140))


def draw_character(name, size=600, mood="happy", t=0.0):
    c = CAST[name]
    S = size * SS
    k = S / 600.0
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bob = math.sin(t * 3) * 6 * k
    blink = (t % 3.2) < 0.14
    cx, cy = S / 2, S * 0.56 + bob
    body = c["body"]
    shade = tuple(int(v * 0.82) for v in body)
    light = tuple(min(255, int(v + (255 - v) * 0.55)) for v in body)
    cheek = (255, 150, 150)

    d.ellipse((cx - 190 * k, S * 0.93 - 20 * k, cx + 190 * k, S * 0.93 + 20 * k), fill=(0, 0, 0, 40))  # ground shadow

    if name == "pip":
        for s in (-1, 1):                                                                 # feet
            _e(d, cx + s * 70 * k, cy + 215 * k, 55 * k, 22 * k, (255, 150, 40))
        _e(d, cx, cy + 40 * k, 190 * k, 185 * k, body)                                    # body
        _e(d, cx, cy + 95 * k, 120 * k, 105 * k, light)                                   # belly
        for s in (-1, 1):                                                                 # wings
            _e(d, cx + s * 185 * k, cy + 60 * k + (math.sin(t * 5) * 8 * k if mood == "happy" else 0), 52 * k, 92 * k, shade)
        _e(d, cx, cy - 130 * k, 160 * k, 150 * k, body)                                   # head
        for i, a in enumerate((-18, 0, 18)):                                              # head tuft
            x = cx + a * 3 * k
            d.polygon([(x - 18 * k, cy - 268 * k), (x + a * 2.2 * k, cy - 345 * k - abs(a) * -1 * k), (x + 18 * k, cy - 268 * k)], fill=body)
        _face(d, cx, cy - 150 * k, 62 * k, 20 * k, mood, blink, k)
        for s in (-1, 1):
            _e(d, cx + s * 108 * k, cy - 108 * k, 24 * k, 15 * k, cheek)
        d.polygon([(cx - 58 * k, cy - 108 * k), (cx + 58 * k, cy - 108 * k), (cx + 40 * k, cy - 55 * k), (cx - 40 * k, cy - 55 * k)], fill=(255, 150, 40))  # beak
        _e(d, cx, cy - 108 * k, 58 * k, 18 * k, (255, 170, 60))
        d.line((cx - 36 * k, cy - 80 * k, cx + 36 * k, cy - 80 * k), fill=(200, 100, 20), width=int(4 * k))
    elif name == "bo":
        for s in (-1, 1):
            _e(d, cx + s * 75 * k, cy + 215 * k, 62 * k, 34 * k, shade)                   # feet
            _e(d, cx + s * 135 * k, cy - 245 * k, 62 * k, 62 * k, body)                   # ears
            _e(d, cx + s * 135 * k, cy - 245 * k, 34 * k, 34 * k, light)
        _e(d, cx, cy + 40 * k, 200 * k, 185 * k, body)
        _e(d, cx, cy + 95 * k, 125 * k, 105 * k, light)
        for s in (-1, 1):
            _e(d, cx + s * 185 * k, cy + 35 * k, 58 * k, 82 * k, shade)                  # arms
        _e(d, cx, cy - 130 * k, 185 * k, 160 * k, body)
        _e(d, cx, cy - 95 * k, 90 * k, 68 * k, light)                                     # muzzle
        _e(d, cx, cy - 118 * k, 30 * k, 22 * k, (60, 40, 40))                             # nose
        _face(d, cx, cy - 170 * k, 72 * k, 22 * k, mood, blink, k)
        _mouth(d, cx, cy - 88 * k, 70 * k, mood, k)
        for s in (-1, 1):
            _e(d, cx + s * 130 * k, cy - 105 * k, 26 * k, 16 * k, cheek)
        d.polygon([(cx - 120 * k, cy + 12 * k), (cx + 120 * k, cy + 12 * k), (cx + 95 * k, cy + 52 * k), (cx - 95 * k, cy + 52 * k)], fill=(70, 150, 255))  # scarf
        d.polygon([(cx + 40 * k, cy + 40 * k), (cx + 90 * k, cy + 40 * k), (cx + 80 * k, cy + 130 * k), (cx + 38 * k, cy + 125 * k)], fill=(70, 150, 255))
    elif name == "luna":
        sway = math.sin(t * 2) * 10 * k
        for s in (-1, 1):
            _e(d, cx + s * 75 * k, cy + 215 * k, 62 * k, 32 * k, light)
            _e(d, cx + s * 72 * k + sway * s, cy - 300 * k, 50 * k, 150 * k, body)        # long ears
            _e(d, cx + s * 72 * k + sway * s, cy - 290 * k, 26 * k, 112 * k, (255, 170, 205))
        _e(d, cx, cy + 40 * k, 185 * k, 185 * k, body)
        _e(d, cx, cy + 95 * k, 118 * k, 105 * k, (250, 245, 255))
        for s in (-1, 1):
            _e(d, cx + s * 175 * k, cy + 50 * k, 50 * k, 80 * k, shade)
        _e(d, cx, cy - 125 * k, 170 * k, 150 * k, body)
        _face(d, cx, cy - 150 * k, 66 * k, 21 * k, mood, blink, k)
        _e(d, cx, cy - 110 * k, 20 * k, 14 * k, (255, 120, 160))                          # nose
        _mouth(d, cx, cy - 88 * k, 60 * k, mood, k)
        for s in (-1, 1):
            _e(d, cx + s * 112 * k, cy - 100 * k, 25 * k, 15 * k, cheek)
        sx, sy, R = cx, cy - 240 * k, 22 * k                                              # little gold star on forehead
        pts = []
        for i in range(10):
            r = R if i % 2 == 0 else R * 0.45
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((sx + math.cos(a) * r, sy + math.sin(a) * r))
        d.polygon(pts, fill=(255, 215, 70))
    elif name == "fizz":
        tail = math.sin(t * 3) * 14 * k
        d.polygon([(cx + 130 * k, cy + 150 * k), (cx + 330 * k + tail, cy + 20 * k), (cx + 300 * k + tail, cy + 230 * k), (cx + 150 * k, cy + 210 * k)], fill=body)   # tail
        d.polygon([(cx + 300 * k + tail, cy + 30 * k), (cx + 330 * k + tail, cy + 20 * k), (cx + 300 * k + tail, cy + 230 * k), (cx + 270 * k + tail, cy + 150 * k)], fill=(255, 255, 255))
        for s in (-1, 1):
            _e(d, cx + s * 70 * k, cy + 215 * k, 58 * k, 30 * k, (90, 55, 40))
            d.polygon([(cx + s * 60 * k, cy - 230 * k), (cx + s * 190 * k, cy - 330 * k), (cx + s * 175 * k, cy - 160 * k)], fill=body)   # ears
            d.polygon([(cx + s * 100 * k, cy - 225 * k), (cx + s * 170 * k, cy - 290 * k), (cx + s * 160 * k, cy - 185 * k)], fill=(90, 55, 40))
        _e(d, cx, cy + 40 * k, 175 * k, 185 * k, body)
        _e(d, cx, cy + 100 * k, 110 * k, 100 * k, (255, 245, 232))
        for s in (-1, 1):
            _e(d, cx + s * 168 * k, cy + 50 * k, 46 * k, 78 * k, shade)
        _e(d, cx, cy - 125 * k, 175 * k, 150 * k, body)
        for s in (-1, 1):                                                                 # white cheek fluff
            d.polygon([(cx + s * 175 * k, cy - 100 * k), (cx + s * 40 * k, cy - 40 * k), (cx + s * 100 * k, cy - 120 * k)], fill=(255, 245, 232))
        _face(d, cx, cy - 160 * k, 64 * k, 21 * k, mood, blink, k)
        _e(d, cx, cy - 92 * k, 24 * k, 17 * k, (50, 35, 40))
        _mouth(d, cx, cy - 68 * k, 54 * k, mood, k)
        for s in (-1, 1):
            _e(d, cx + s * 120 * k, cy - 100 * k, 24 * k, 14 * k, cheek)
    inner = int(size * 0.80)                      # shrink a little so ears, tuft and tail never clip
    small = im.resize((inner, inner), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(small, ((size - inner) // 2 + (int(size * 0.03) if name == "fizz" else 0), int(size * 0.17)), small)
    return out
