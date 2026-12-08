"""The Glitch_Scenes monster cast, drawn in code (original designs).

Importing this module registers the monsters as scenes, so a story line can use
"scene": "tide" | "longman" | "static_tv" | "crawler".
Monster scenes also get a jump-scare entrance (zoom pop + flash + audio sting) in render.py.
"""
import math

import numpy as np
from PIL import Image

import scenes
from scenes import CH, CW, dust, font, new


# ------------------------------------------------------------------ 1. THE TIDE
def monster_tide(t, prog, danger, rng, text):
    flash = (int(t * 1.7) % 4 == 0) and ((t * 1.7) % 1 < 0.18)
    im, d = new((5, 10, 13))
    lift = 45 if flash else 0
    for y in range(0, 300, 6):
        d.rectangle((0, y, CW, y + 6), fill=(12 + lift // 2, 18 + y // 14 + lift, 22 + y // 12 + lift))
    if flash:
        d.polygon([(190, 0), (168, 92), (190, 92), (148, 205), (202, 104), (178, 104), (208, 0)], fill=(225, 248, 252))
    horizon = 300
    d.rectangle((0, horizon, CW, CH), fill=(6, 16, 21))

    rise = 1 - 0.55 * min(1.0, prog * 1.6)                 # it rises out of the water
    cx = 135 + int(math.sin(t * 0.8) * 4)
    cy = horizon - 36 + int(54 * rise) - int(4 * math.sin(t * 1.5))
    body, dark = (48, 58, 64), (18, 25, 30)
    d.ellipse((cx - 104, cy - 72, cx + 108, cy + 100), fill=body, outline=dark, width=2)       # wide, heavy body
    for k in range(5):                                                                          # skin ridges
        d.arc((cx - 88 + k * 9, cy - 62 + k * 10, cx + 80 - k * 6, cy + 10 + k * 15), 200, 340, fill=dark, width=2)
    for (x1, y1, x2, y2) in ((-60, -40, -20, 20), (-30, -52, 10, 10), (20, -50, 50, -4)):       # old scars
        d.line((cx + x1, cy + y1, cx + x2, cy + y2), fill=(88, 96, 92), width=1)
    for i in range(9):                                                                          # spines along the back
        x = cx - 72 + i * 18
        top = cy - 68 + abs(i - 4) * 7
        d.polygon([(x, top + 10), (x + 6, top - 14 - (i % 3) * 5), (x + 12, top + 10)], fill=dark)
    jaw = 8 + int(18 * min(1.0, prog * 1.4))                                                    # mouth opens as it rises
    d.polygon([(cx - 28, cy + 4), (cx + 104, cy - 4), (cx + 100, cy + 38 + jaw), (cx - 6, cy + 32 + jaw)], fill=(24, 4, 4))
    for i in range(11):                                                                         # two rows of uneven teeth
        x = cx - 20 + i * 11
        d.polygon([(x, cy + 3 - i // 5), (x + 4, cy + 20 + (i * 5) % 11), (x + 9, cy + 3 - i // 5)], fill=(205, 208, 196))
        d.polygon([(x + 2, cy + 35 + jaw - i // 4), (x + 6, cy + 21 + jaw - (i * 7) % 10), (x + 11, cy + 35 + jaw - i // 4)], fill=(190, 194, 182))
        d.line((x + 4, cy + 20 + (i * 5) % 11, x + 4, cy + 28 + (i * 5) % 11 + int(4 * math.sin(t * 2 + i))), fill=(120, 140, 130))  # drool
    d.line((cx - 44, cy - 36, cx + 50, cy - 44), fill=dark, width=6)                            # heavy brow
    pulse = 0.65 + 0.35 * math.sin(t * 6)
    for ex, ey in ((cx + 46, cy - 20), (cx + 86, cy - 14)):                                     # big red eyes with halos
        for r, col in ((28, (30, 0, 0)), (21, (70, 0, 0)), (14, (150, 8, 8)), (9, (int(255 * pulse), 30, 24))):
            d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=col)
        d.ellipse((ex - 2, ey - 10, ex + 2, ey + 10), fill=(8, 0, 0))

    pts = [(x, horizon + 14 + int(math.sin(x * 0.06 + t * 2.2) * 4)) for x in range(0, CW + 10, 10)]
    d.polygon(pts + [(CW, CH), (0, CH)], fill=(6, 16, 21))                                      # water hides its lower half
    for j in range(7):
        y = horizon + 30 + j * 24
        for x in range(-20 + (j * 37) % 60, CW, 60):
            xx = x + int(math.sin(t * 1.3 + j) * 8)
            d.line((xx, y, xx + 26, y), fill=(18, 44, 52), width=1)
    for i in range(5):                                                                          # more eyes glowing under the water
        if prog > 0.15 + i * 0.12:
            ex = 25 + (i * 61) % 220
            ey = horizon + 60 + (i * 37) % 90
            dim = 110 + int(60 * math.sin(t * 3 + i))
            d.ellipse((ex - 5, ey - 2, ex + 1, ey + 2), fill=(dim, 6, 6))
            d.ellipse((ex + 8, ey - 2, ex + 14, ey + 2), fill=(dim, 6, 6))
    for r in (1, 2, 3):                                                                         # ripples
        k = (t * 0.6 + r / 3) % 1
        d.ellipse((cx - 70 - 90 * k, horizon + 18 - 6 * k, cx + 70 + 90 * k, horizon + 28 + 6 * k),
                  outline=(24, 60, 70))
    return im


# ------------------------------------------------------------------ 2. THE LONG MAN
def monster_longman(t, prog, danger, rng, text):
    im, d = new((5, 5, 8))
    vx, vy = 135, 230
    d.polygon([(0, 60), (vx - 34, vy - 50), (vx - 34, vy + 50), (0, 440)], fill=(12, 11, 16))
    d.polygon([(270, 60), (vx + 34, vy - 50), (vx + 34, vy + 50), (270, 440)], fill=(12, 11, 16))
    d.polygon([(0, 440), (vx - 34, vy + 50), (vx + 34, vy + 50), (270, 440)], fill=(8, 7, 11))
    d.rectangle((vx - 34, vy - 50, vx + 34, vy + 50), fill=(52, 58, 68))       # cold light at the far door
    for c in (0, 90, 180, 270):
        d.line((c, 440, vx, vy + 50), fill=(20, 18, 28))
    step = int(min(prog, 0.999) * 4)                         # he moves closer in jumps, never smoothly
    if step >= 2:                                            # a second, tiny one stands in the far doorway
        d.rectangle((vx - 3, vy + 14, vx + 3, vy + 50), fill=(2, 2, 4))
        d.ellipse((vx - 3, vy + 6, vx + 3, vy + 14), fill=(190, 190, 184))
    s = 0.40 + step * 0.21
    height = 285 * s
    feet = 262 + 122 * s
    top = feet - height
    cx = vx + math.sin(t * 0.9) * 3 + (rng.integers(-2, 3) if danger > 0.6 else 0)
    black = (2, 2, 4)
    if step >= 3:                                            # red glow behind him on the last step
        d.ellipse((cx - 95, top - 20, cx + 95, feet + 10), fill=(34, 0, 0))
    w = 15 * s
    d.rectangle((cx - w, top + 30 * s, cx + w, feet - height * 0.42), fill=black)           # torso
    d.rectangle((cx - w * 0.55, feet - height * 0.42, cx + w * 0.55, feet), fill=black)     # legs
    for side in (-1, 1):                                                                      # arms past the knees, long fingers
        sway = math.sin(t * 1.4 + side) * 3 * s
        hx, hy = cx + side * (w + 9 * s) + sway, feet - 4 * s
        d.line((cx + side * w, top + 40 * s, hx, hy), fill=black, width=max(2, int(5 * s)))
        for f in range(4):
            d.line((hx, hy, hx + side * (3 + f * 3) * s + sway * 0.5, hy + (26 + f * 3) * s), fill=black, width=1)
    tilt = math.sin(t * 0.7) * 4 * s
    hx0, hy0 = cx + tilt, top
    d.ellipse((hx0 - 11 * s, hy0, hx0 + 11 * s, hy0 + 32 * s), fill=(206, 206, 198))          # pale face
    if step >= 1:                                                                             # empty eyes
        for ex in (-5, 5):
            d.ellipse((hx0 + ex * s - 2.6 * s, hy0 + 10 * s, hx0 + ex * s + 2.6 * s, hy0 + 18 * s), fill=black)
    if step >= 2:                                                                             # a grin that is too wide
        d.arc((hx0 - 9 * s, hy0 + 12 * s, hx0 + 9 * s, hy0 + 30 * s), 15, 165, fill=black, width=max(1, int(2 * s)))
    if step >= 3:
        d.line((hx0 - 10 * s, hy0 + 19 * s, hx0 - 16 * s, hy0 + 14 * s), fill=black, width=max(1, int(2 * s)))
        d.line((hx0 + 10 * s, hy0 + 19 * s, hx0 + 16 * s, hy0 + 14 * s), fill=black, width=max(1, int(2 * s)))
    return im


# ------------------------------------------------------------------ 3. STATIC
def monster_static(t, prog, danger, rng, text):
    im, d = new((4, 4, 7))
    d.polygon([(0, 80), (270, 80), (270, 360), (0, 360)], fill=(10, 4, 5) if prog > 0.6 else (6, 6, 9))
    d.rectangle((15, 360, 255, CH), fill=(22, 11, 10) if prog > 0.6 else (17, 12, 10))
    d.line((100, 152, 62, 96), fill=(70, 70, 76), width=2)
    d.line((170, 152, 208, 96), fill=(70, 70, 76), width=2)
    d.rounded_rectangle((32, 148, 238, 352), radius=16, fill=(44, 38, 33))
    d.rounded_rectangle((44, 160, 226, 338), radius=10, fill=(0, 0, 0))
    noise = rng.integers(30, 190, size=(89, 91), dtype=np.uint8)
    noise = np.repeat(np.repeat(noise, 2, axis=0), 2, axis=1)
    im.paste(Image.fromarray(np.stack([noise] * 3, axis=-1)), (46, 162))
    n = 3 + int(prog * 11) + int(danger * 3)
    for i in range(n):
        x = 60 + (i * 53) % 138 + int(math.sin(t * 1.1 + i) * 3)
        y = 176 + (i * 89) % 140
        r = 8 + (i * 7) % 7
        open_ = not ((int(t * 1.5 + i * 0.7) % 6 == 0) and ((t * 1.5 + i * 0.7) % 1 < 0.2))
        h = r * 0.62 if open_ else 2
        d.ellipse((x - r, y - h, x + r, y + h), fill=(236, 232, 218), outline=(10, 0, 0))
        if open_:
            d.ellipse((x - r * 0.4 + math.sin(t + i) * 2, y - r * 0.4, x + r * 0.4 + math.sin(t + i) * 2, y + r * 0.4),
                      fill=(190, 20, 20))
    if prog > 0.65:                                          # one huge eye pushes out of the screen
        k = min(1.0, (prog - 0.65) / 0.3)
        r = 20 + 34 * k
        ex, ey = 135, 300 + 10 * k
        blink = (int(t * 1.2) % 4 == 0) and ((t * 1.2) % 1 < 0.14)
        h = 3 if blink else r * 0.78
        d.ellipse((ex - r, ey - h, ex + r, ey + h), fill=(240, 232, 214), outline=(40, 0, 0), width=2)
        for a in range(0, 360, 30):                          # red veins
            rad = math.radians(a)
            d.line((ex + math.cos(rad) * r * 0.45, ey + math.sin(rad) * h * 0.45,
                    ex + math.cos(rad) * r * 0.95, ey + math.sin(rad) * h * 0.95), fill=(150, 20, 20), width=1)
        if not blink:
            pr = r * 0.34
            d.ellipse((ex - pr + math.sin(t * 2) * 4, ey - pr, ex + pr + math.sin(t * 2) * 4, ey + pr), fill=(170, 10, 10))
            d.ellipse((ex - pr * 0.4 + math.sin(t * 2) * 4, ey - pr * 0.4, ex + pr * 0.4 + math.sin(t * 2) * 4, ey + pr * 0.4), fill=(0, 0, 0))
    d.ellipse((205, 346, 215, 356), fill=(255, 60, 60) if int(t * 2) % 2 == 0 else (80, 14, 14))
    return im


# ------------------------------------------------------------------ 4. THE CRAWLER
def _crawler(d, cx, cy, k, t, ph0):
    skin, shade = (146, 142, 132), (88, 84, 78)
    d.ellipse((cx - 44 * k, cy - 2 * k, cx + 44 * k, cy + 18 * k), fill=(8, 8, 13))             # shadow on the ceiling
    for side in (-1, 1):                                                                        # four long, wrong-jointed limbs
        for i, row in enumerate((-1, 1)):
            ph = t * 5 + i * 2.1 + ph0 + (0 if side < 0 else 1.4)
            shoulder = (cx + side * 8 * k, cy + row * 6 * k)
            elbow = (cx + side * (42 + 6 * math.sin(ph)) * k, cy + (row * 22 - 22) * k)
            wrist = (cx + side * (58 + 6 * math.sin(ph + 0.6)) * k, cy + (row * 38 - 4) * k)
            hand = (cx + side * (72 + 8 * math.sin(ph + 1)) * k, cy + (row * 52 + 5 * math.sin(ph)) * k)
            d.line([shoulder, elbow, wrist, hand], fill=skin, width=max(1, int(4 * k)))
            for f in range(4):                                                                  # long, thin fingers
                d.line([hand, (hand[0] + side * (12 + f * 3) * k, hand[1] + (f - 1.5) * 8 * k)], fill=shade, width=1)
    d.ellipse((cx - 11 * k, cy - 16 * k, cx + 11 * k, cy + 16 * k), fill=skin)                  # narrow torso
    for j in range(4):
        d.line((cx - 7 * k, cy + (-10 + j * 7) * k, cx + 7 * k, cy + (-10 + j * 7) * k), fill=shade, width=1)
    sw = math.sin(t * 2.6 + ph0) * 3 * k                                                        # head slowly swivels
    d.ellipse((cx - 15 * k + sw, cy + 12 * k, cx + 15 * k + sw, cy + 44 * k), fill=skin)
    for ex in (-1, 1):
        x0 = cx + sw + ex * 6 * k
        d.ellipse((x0 - 4 * k, cy + 21 * k, x0 + 4 * k, cy + 31 * k), fill=(0, 0, 0))
        d.point((x0, cy + 26 * k), fill=(255, 70, 50))
    d.arc((cx + sw - 11 * k, cy + 24 * k, cx + sw + 11 * k, cy + 41 * k), 15, 165, fill=(0, 0, 0), width=max(1, int(2 * k)))
    for j in range(-4, 5):
        d.line((cx + sw + j * 2.4 * k, cy + 36 * k, cx + sw + j * 2.4 * k, cy + 40 * k), fill=(222, 218, 202), width=1)


def monster_crawler(t, prog, danger, rng, text):
    im, d = new((4, 4, 7))
    d.polygon([(0, 0), (270, 0), (270, 205), (135, 215), (0, 205)], fill=(14, 14, 20))          # ceiling
    d.polygon([(0, 205), (135, 215), (135, 480), (0, 480)], fill=(8, 8, 13))                     # left wall
    d.polygon([(270, 205), (135, 215), (135, 480), (270, 480)], fill=(10, 10, 15))               # right wall
    d.line((135, 215, 0, 0), fill=(26, 26, 38), width=2)
    d.line((135, 215, 270, 0), fill=(26, 26, 38), width=2)
    d.line((135, 215, 135, 480), fill=(24, 24, 34), width=2)
    if prog > 0.55:                                          # a second one waits in the corner
        _crawler(d, 52, 150 + 10 * math.sin(t * 0.8), 0.5, t, 2.3)
    _crawler(d, 135 + math.sin(t * 0.5) * 70, 70 + prog * 80, 1.0, t, 0.0)
    dust(d, t, n=20)
    return im


MONSTER_SCENES = {
    "tide": monster_tide,
    "longman": monster_longman,
    "static_tv": monster_static,
    "crawler": monster_crawler,
}
scenes.SCENES.update(MONSTER_SCENES)
