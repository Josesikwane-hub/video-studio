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
    """In the dark you only see glowing eyes and teeth. Each lightning flash shows more of it."""
    ph = (t * 1.1) % (2.6 - 1.0 * prog)                      # lightning gets more frequent as it rises
    flash = ph < 0.2 or 0.3 < ph < 0.4                      # double-flicker lightning
    im, d = new((4, 9, 12))
    lift = 55 if flash else 0
    for y in range(0, 345, 6):
        d.rectangle((0, y, CW, y + 6), fill=(10 + lift // 2, 16 + y // 16 + lift, 20 + y // 14 + lift))
    if flash:
        d.polygon([(200, 0), (176, 96), (198, 96), (156, 210), (210, 108), (184, 108), (214, 0)], fill=(228, 248, 252))
    horizon = 345
    d.rectangle((0, horizon, CW, CH), fill=(5, 14, 19))

    k = 1.0 if flash else 0.30                               # the body is only really visible in lightning

    def col(c, kk=None):
        kk = k if kk is None else kk
        return tuple(int(v * kk) for v in c)

    ease = min(1.0, prog * 1.5)
    rise = ease * ease * (3 - 2 * ease)
    cx = 135 + int(math.sin(t * 0.8) * 3)
    cy = 410 - int(188 * rise) - int(3 * math.sin(t * 1.5))
    if prog > 0.8:                                           # it twitches when it is fully up
        cx += int(rng.integers(-2, 3))
        cy += int(rng.integers(-2, 3))
    skin = (62, 76, 84)

    if prog > 0.45:                                          # long arms reach up out of the water
        reach = min(1.0, (prog - 0.45) / 0.35)
        for side in (-1, 1):
            base = (cx + side * 126, horizon + 12)
            elbow = (cx + side * (150 + 6 * math.sin(t * 1.2)), horizon - 55 * reach)
            hand = (cx + side * (118 + 8 * math.sin(t * 1.5 + side)), horizon - 130 * reach - 20)
            d.line([base, elbow, hand], fill=col(skin), width=10)
            for f in range(3):
                d.line([hand, (hand[0] + side * (-16 + f * 14), hand[1] - 28 - f * 3)], fill=col(skin), width=3)

    if prog > 0.7:                                           # a second, smaller pair of arms
        reach2 = min(1.0, (prog - 0.7) / 0.25)
        for side in (-1, 1):
            base = (cx + side * 88, horizon + 14)
            elbow = (cx + side * (116 + 5 * math.sin(t * 1.7)), horizon - 28 * reach2)
            hand = (cx + side * (90 + 7 * math.sin(t * 2.1 + side)), horizon - 88 * reach2)
            d.line([base, elbow, hand], fill=col(skin), width=7)
            for f in range(3):
                d.line([hand, (hand[0] + side * (-10 + f * 10), hand[1] - 20)], fill=col(skin), width=2)
    body, dark = col(skin), col((20, 27, 32))
    d.ellipse((cx - 98, cy + 30, cx + 98, cy + 240), fill=body)                                 # hulking mass below the head
    d.ellipse((cx - 106, cy - 88, cx + 106, cy + 84), fill=body, outline=dark, width=2)         # bulbous head
    for j in range(5):                                                                          # wrinkles
        d.arc((cx - 90 + j * 9, cy - 76 + j * 9, cx + 82 - j * 6, cy + 4 + j * 12), 200, 340, fill=dark, width=2)
    d.line((cx - 98, cy - 50, cx - 10, cy - 30), fill=dark, width=7)                            # angry brow
    d.line((cx + 98, cy - 52, cx + 10, cy - 32), fill=dark, width=7)

    jaw = int(22 * min(1.0, max(0.0, (prog - 0.4) / 0.5)))                                      # the mouth opens as it rises
    mx, my, rx, ry = cx, cy + 42, 60, 30 + jaw
    d.ellipse((mx - rx - 4, my - ry - 4, mx + rx + 4, my + ry + 4), fill=col((14, 18, 22)))
    d.ellipse((mx - rx, my - ry, mx + rx, my + ry), fill=(26, 3, 3))
    for ring, (sc, cl) in enumerate(((1.0, (208, 210, 198)), (0.70, (182, 184, 172)), (0.42, (144, 146, 134)))):
        n = 18 - ring * 4                                                                       # rings of teeth, pointing inward
        for i in range(n):
            a = 2 * math.pi * i / n + ring * 0.2 + (t * 0.7 if ring % 2 == 0 else -t * 0.9)   # the rings slowly turn
            p1 = (mx + math.cos(a - 0.11) * rx * sc, my + math.sin(a - 0.11) * ry * sc)
            p2 = (mx + math.cos(a + 0.11) * rx * sc, my + math.sin(a + 0.11) * ry * sc)
            tip = (mx + math.cos(a) * rx * (sc - 0.20), my + math.sin(a) * ry * (sc - 0.20))
            d.polygon([p1, p2, tip], fill=cl if flash else col(cl, 0.7))
    d.ellipse((mx - 9, my - 6, mx + 9, my + 6), fill=(0, 0, 0))                                 # throat
    for i in range(5):                                                                          # drool
        x = mx - 40 + i * 20
        d.line((x, my + ry - 2, x, my + ry + 8 + int(14 * math.sin(t * 2 + i) ** 2) + jaw // 2), fill=col((150, 170, 160)), width=1)

    pulse = 0.65 + 0.35 * math.sin(t * 6)
    eyes = ((cx - 46, cy - 14, 19), (cx + 42, cy - 20, 16), (cx - 2, cy - 52, 7),             # five red eyes, never matching
            (cx + 80, cy - 2, 8), (cx - 84, cy - 30, 6))
    for e, (ex, ey, r) in enumerate(eyes):
        for rr, c in ((r + 10, (30, 0, 0)), (r + 5, (80, 0, 0)), (r, (150, 8, 8)), (int(r * 0.6), (int(255 * pulse), 30, 24))):
            d.ellipse((ex - rr, ey - rr, ex + rr, ey + rr), fill=c)
        sw = 1 + int(2 * (0.5 + 0.5 * math.sin(t * 4 + e)))                                     # pupils open and shut
        d.ellipse((ex - sw, ey - r, ex + sw, ey + r), fill=(6, 0, 0))
        if (t * 0.9 + e * 0.37) % 4.0 < 0.12:                                                   # eyes blink out of step
            d.ellipse((ex - r - 11, ey - r - 11, ex + r + 11, ey + r + 11), fill=body)
            d.line((ex - r, ey, ex + r, ey), fill=(150, 8, 8), width=2)

    pts = [(x, horizon + 12 + int(math.sin(x * 0.06 + t * 2.2) * 4)) for x in range(0, CW + 10, 10)]
    d.polygon(pts + [(CW, CH), (0, CH)], fill=(5, 14, 19))                                      # water hides what is below
    for j in range(6):
        y = horizon + 28 + j * 24
        for x in range(-20 + (j * 37) % 60, CW, 60):
            xx = x + int(math.sin(t * 1.3 + j) * 8)
            d.line((xx, y, xx + 26, y), fill=(16, 40, 48), width=1)
    for i in range(6):                                                                          # more eyes glowing under the water
        if prog > 0.1 + i * 0.1:
            ex, ey = 20 + (i * 61) % 230, horizon + 50 + (i * 37) % 90
            dim = 110 + int(70 * math.sin(t * 3 + i))
            d.ellipse((ex - 6, ey - 2, ex, ey + 2), fill=(dim, 6, 6))
            d.ellipse((ex + 9, ey - 2, ex + 15, ey + 2), fill=(dim, 6, 6))
    for r in (1, 2, 3):                                                                         # ripples
        kk = (t * 0.6 + r / 3) % 1
        d.ellipse((cx - 70 - 90 * kk, horizon + 16 - 6 * kk, cx + 70 + 90 * kk, horizon + 26 + 6 * kk), outline=(22, 56, 66))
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
