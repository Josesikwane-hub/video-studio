"""The Glitch_Scenes monster cast, drawn in code (original designs).

Importing this module registers the monsters as scenes, so a story line can use
"scene": "tide" | "longman" | "static_tv" | "crawler".
"""
import math

import numpy as np
from PIL import Image

import scenes
from scenes import CH, CW, dust, font, new


# ------------------------------------------------------------------ 1. THE TIDE
def monster_tide(t, prog, danger, rng, text):
    flash = (int(t * 1.7) % 4 == 0) and ((t * 1.7) % 1 < 0.18)
    im, d = new((6, 12, 16))
    lift = 45 if flash else 0
    for y in range(0, 300, 6):
        d.rectangle((0, y, CW, y + 6), fill=(10 + lift // 2, 20 + y // 12 + lift, 26 + y // 10 + lift))
    if flash:
        d.polygon([(190, 0), (168, 92), (190, 92), (148, 205), (202, 104), (178, 104), (208, 0)], fill=(225, 248, 252))
    horizon = 300
    d.rectangle((0, horizon, CW, CH), fill=(8, 20, 26))

    rise = 1 - 0.5 * min(1.0, prog * 1.6)                 # it rises out of the water
    cx = 135 + int(math.sin(t * 0.8) * 4)
    cy = horizon - 30 + int(50 * rise) - int(4 * math.sin(t * 1.5))
    body, dark = (52, 64, 72), (22, 30, 36)
    d.ellipse((cx - 100, cy - 70, cx + 104, cy + 98), fill=body, outline=dark, width=2)       # wide, heavy body
    for k in range(5):                                                                          # skin ridges
        d.arc((cx - 84 + k * 9, cy - 60 + k * 10, cx + 76 - k * 6, cy + 10 + k * 15), 200, 340, fill=dark, width=2)
    for i in range(9):                                                                          # spines along the back
        x = cx - 70 + i * 17
        top = cy - 66 + abs(i - 4) * 7
        d.polygon([(x, top + 10), (x + 6, top - 12 - (i % 3) * 4), (x + 12, top + 10)], fill=dark)
    jaw = 6 + int(14 * min(1.0, prog * 1.4))                                                    # mouth opens as it rises
    d.polygon([(cx - 24, cy + 4), (cx + 100, cy - 4), (cx + 96, cy + 36 + jaw), (cx - 4, cy + 30 + jaw)], fill=(10, 14, 16))
    for i in range(10):                                                                         # two rows of uneven teeth
        x = cx - 16 + i * 11
        d.polygon([(x, cy + 3 - i // 5), (x + 4, cy + 18 + (i * 5) % 9), (x + 9, cy + 3 - i // 5)], fill=(205, 208, 196))
        d.polygon([(x + 2, cy + 33 + jaw - i // 4), (x + 6, cy + 20 + jaw - (i * 7) % 8), (x + 11, cy + 33 + jaw - i // 4)], fill=(190, 194, 182))
    d.line((cx - 40, cy - 34, cx + 46, cy - 40), fill=dark, width=5)                            # heavy brow
    pulse = 0.65 + 0.35 * math.sin(t * 6)
    for ex, ey in ((cx + 50, cy - 20), (cx + 86, cy - 14)):                                     # glowing red eyes, slit pupils
        for r, col in ((17, (50, 0, 0)), (12, (120, 6, 6)), (8, (int(255 * pulse), 30, 24))):
            d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=col)
        d.ellipse((ex - 2, ey - 8, ex + 2, ey + 8), fill=(8, 0, 0))

    pts = [(x, horizon + 14 + int(math.sin(x * 0.06 + t * 2.2) * 4)) for x in range(0, CW + 10, 10)]
    d.polygon(pts + [(CW, CH), (0, CH)], fill=(7, 18, 24))                  # water hides its lower half
    for j in range(7):
        y = horizon + 30 + j * 24
        for x in range(-20 + (j * 37) % 60, CW, 60):
            xx = x + int(math.sin(t * 1.3 + j) * 8)
            d.line((xx, y, xx + 26, y), fill=(22, 50, 60), width=1)
    for r in (1, 2, 3):                                                       # ripples
        k = (t * 0.6 + r / 3) % 1
        d.ellipse((cx - 70 - 90 * k, horizon + 18 - 6 * k, cx + 70 + 90 * k, horizon + 28 + 6 * k),
                  outline=(24, 60, 70))
    return im


# ------------------------------------------------------------------ 2. THE LONG MAN
def monster_longman(t, prog, danger, rng, text):
    im, d = new((6, 6, 10))
    vx, vy = 135, 230
    d.polygon([(0, 60), (vx - 34, vy - 50), (vx - 34, vy + 50), (0, 440)], fill=(13, 12, 18))
    d.polygon([(270, 60), (vx + 34, vy - 50), (vx + 34, vy + 50), (270, 440)], fill=(13, 12, 18))
    d.polygon([(0, 440), (vx - 34, vy + 50), (vx + 34, vy + 50), (270, 440)], fill=(9, 8, 12))
    d.rectangle((vx - 34, vy - 50, vx + 34, vy + 50), fill=(52, 58, 68))       # cold light at the far door
    for c in (0, 90, 180, 270):
        d.line((c, 440, vx, vy + 50), fill=(20, 18, 28))
    step = int(min(prog, 0.999) * 4)                         # he moves closer in jumps, never smoothly
    s = 0.40 + step * 0.20
    height = 270 * s
    feet = 262 + 118 * s
    top = feet - height
    cx = vx + math.sin(t * 0.9) * 3 + (rng.integers(-2, 3) if danger > 0.6 else 0)
    black = (3, 3, 5)
    w = 15 * s
    d.rectangle((cx - w, top + 30 * s, cx + w, feet - height * 0.42), fill=black)           # torso
    d.rectangle((cx - w * 0.55, feet - height * 0.42, cx + w * 0.55, feet), fill=black)     # legs
    for side in (-1, 1):                                                                      # arms down to the knees
        sway = math.sin(t * 1.4 + side) * 3 * s
        d.line((cx + side * w, top + 40 * s, cx + side * (w + 8 * s) + sway, feet - 16 * s), fill=black, width=max(2, int(5 * s)))
        for f in range(3):
            d.line((cx + side * (w + 8 * s) + sway, feet - 16 * s,
                    cx + side * (w + 12 * s + f * 3) + sway, feet + 2 * s), fill=black, width=1)
    tilt = math.sin(t * 0.7) * 4 * s
    d.ellipse((cx - 11 * s + tilt, top, cx + 11 * s + tilt, top + 32 * s), fill=(206, 206, 198))   # blank face
    return im


# ------------------------------------------------------------------ 3. STATIC
def monster_static(t, prog, danger, rng, text):
    im, d = new((4, 4, 7))
    d.rectangle((15, 360, 255, CH), fill=(17, 12, 10))
    d.line((100, 152, 62, 96), fill=(70, 70, 76), width=2)
    d.line((170, 152, 208, 96), fill=(70, 70, 76), width=2)
    d.rounded_rectangle((32, 148, 238, 352), radius=16, fill=(44, 38, 33))
    d.rounded_rectangle((44, 160, 226, 338), radius=10, fill=(0, 0, 0))
    noise = rng.integers(30, 190, size=(89, 91), dtype=np.uint8)
    noise = np.repeat(np.repeat(noise, 2, axis=0), 2, axis=1)
    im.paste(Image.fromarray(np.stack([noise] * 3, axis=-1)), (46, 162))
    n = 2 + int(prog * 7) + int(danger * 3)
    for i in range(n):
        x = 62 + (i * 53) % 134 + int(math.sin(t * 1.1 + i) * 3)
        y = 178 + (i * 89) % 138
        r = 8 + (i * 7) % 6
        open_ = not ((int(t * 1.5 + i * 0.7) % 6 == 0) and ((t * 1.5 + i * 0.7) % 1 < 0.2))
        h = r * 0.62 if open_ else 2
        d.ellipse((x - r, y - h, x + r, y + h), fill=(236, 232, 218), outline=(10, 0, 0))
        if open_:
            d.ellipse((x - r * 0.4 + math.sin(t + i) * 2, y - r * 0.4, x + r * 0.4 + math.sin(t + i) * 2, y + r * 0.4),
                      fill=(190, 20, 20))
    d.ellipse((205, 346, 215, 356), fill=(255, 60, 60) if int(t * 2) % 2 == 0 else (80, 14, 14))
    return im


# ------------------------------------------------------------------ 4. THE CRAWLER
def monster_crawler(t, prog, danger, rng, text):
    im, d = new((4, 4, 7))
    d.polygon([(0, 0), (270, 0), (270, 205), (135, 215), (0, 205)], fill=(15, 15, 22))      # ceiling
    d.polygon([(0, 205), (135, 215), (135, 480), (0, 480)], fill=(9, 9, 14))                 # left wall
    d.polygon([(270, 205), (135, 215), (135, 480), (270, 480)], fill=(11, 11, 17))           # right wall
    d.line((135, 215, 0, 0), fill=(26, 26, 38), width=2)
    d.line((135, 215, 270, 0), fill=(26, 26, 38), width=2)
    d.line((135, 215, 135, 480), fill=(24, 24, 34), width=2)
    cx = 135 + math.sin(t * 0.5) * 70
    cy = 80 + prog * 70
    skin, shade = (150, 146, 136), (96, 92, 86)
    d.ellipse((cx - 44, cy - 2, cx + 44, cy + 18), fill=(8, 8, 13))                             # shadow on the ceiling
    for side in (-1, 1):                                                                        # four long, wrong-jointed limbs
        for i, row in enumerate((-1, 1)):
            ph = t * 5 + i * 2.1 + (0 if side < 0 else 1.4)
            shoulder = (cx + side * 8, cy + row * 6)
            elbow = (cx + side * (44 + 6 * math.sin(ph)), cy + row * 24 - 20)
            hand = (cx + side * (64 + 8 * math.sin(ph + 1)), cy + row * 40 + 4 * math.sin(ph))
            d.line([shoulder, elbow, hand], fill=skin, width=4)
            for f in range(4):                                                                  # long fingers
                d.line([hand, (hand[0] + side * (8 + f * 2), hand[1] + (f - 1.5) * 6)], fill=shade, width=1)
    d.ellipse((cx - 11, cy - 16, cx + 11, cy + 16), fill=skin)                                  # narrow torso
    for k in range(4):
        d.line((cx - 7, cy - 10 + k * 7, cx + 7, cy - 10 + k * 7), fill=shade, width=1)         # ribs
    d.ellipse((cx - 14, cy + 12, cx + 14, cy + 42), fill=skin)                                  # head, hanging down
    d.ellipse((cx - 9, cy + 21, cx - 3, cy + 29), fill=(0, 0, 0))                               # black eye sockets
    d.ellipse((cx + 3, cy + 21, cx + 9, cy + 29), fill=(0, 0, 0))
    d.arc((cx - 10, cy + 24, cx + 10, cy + 38), 20, 160, fill=(0, 0, 0), width=2)               # wide, fixed grin
    for k in range(-3, 4):
        d.line((cx + k * 3, cy + 33, cx + k * 3, cy + 36), fill=(220, 216, 200), width=1)       # teeth
    dust(d, t, n=20)
    return im


MONSTER_SCENES = {
    "tide": monster_tide,
    "longman": monster_longman,
    "static_tv": monster_static,
    "crawler": monster_crawler,
}
scenes.SCENES.update(MONSTER_SCENES)
