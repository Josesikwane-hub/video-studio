"""Animated pixel-art scenes, drawn in code (original artwork, no copyright issues).

Every scene draws on a small 270x480 canvas; render.py scales it up 4x for a chunky retro look.
Each scene function: scene_x(t, prog, danger, rng, text) -> PIL image
  t      = seconds since the video started (for blinking / drifting)
  prog   = 0..1 progress through this line
  danger = 0..1 how tense the story is right now
  text   = optional "scene_text" from the story file
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CW, CH = 270, 480
FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
_fonts = {}


def font(size):
    if size not in _fonts:
        f = None
        for p in FONT_PATHS:
            if os.path.exists(p):
                f = ImageFont.truetype(p, size)
                break
        _fonts[size] = f or ImageFont.load_default()
    return _fonts[size]


def new(bg=(6, 6, 12)):
    im = Image.new("RGB", (CW, CH), bg)
    return im, ImageDraw.Draw(im)


def dust(d, t, n=45, col=(90, 90, 110)):
    for i in range(n):
        x = (i * 53) % CW + math.sin(t * 0.6 + i) * 8
        y = (i * 97 + t * (6 + (i % 5) * 3)) % CH
        d.point((int(x), int(y)), fill=col)


def center_text(d, y, txt, f, fill):
    w = d.textlength(txt, font=f)
    d.text(((CW - w) / 2, y), txt, font=f, fill=fill)


def wrap_words(txt, n):
    out, cur = [], ""
    for w in txt.split():
        if len((cur + " " + w).strip()) <= n:
            cur = (cur + " " + w).strip()
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


# ------------------------------------------------------------------ scenes
def scene_attic(t, prog, danger, rng, text):
    im, d = new((7, 7, 13))
    for k in range(-5, 6):
        d.line([(135, 30), (135 + k * 45, 190)], fill=(32, 24, 20), width=3)
    d.polygon([(0, 190), (270, 190), (135, 30)], outline=(40, 30, 24))
    d.rectangle((105, 110, 165, 175), fill=(36, 48, 74))
    d.line((135, 110, 135, 175), fill=(14, 14, 20), width=3)
    d.line((105, 142, 165, 142), fill=(14, 14, 20), width=3)
    d.polygon([(105, 175), (165, 175), (235, 350), (35, 350)], fill=(17, 21, 34))
    d.rectangle((0, 350, 270, CH), fill=(13, 10, 9))
    d.rectangle((25, 300, 85, 352), fill=(40, 28, 20))
    d.rectangle((190, 310, 250, 352), fill=(34, 24, 18))
    d.rectangle((95, 300, 175, 352), fill=(48, 34, 24))
    d.rectangle((108, 276, 162, 300), fill=(78, 78, 84))
    d.rectangle((114, 284, 156, 289), fill=(16, 16, 18))
    led = (255, 40, 40) if int(t * 2) % 2 == 0 else (80, 10, 10)
    d.ellipse((152, 292, 156, 296), fill=led)
    dust(d, t)
    return im


def scene_console(t, prog, danger, rng, text):
    im, d = new((6, 6, 10))
    d.rectangle((40, 190, 230, 310), fill=(62, 62, 68))
    d.rectangle((40, 190, 230, 200), fill=(84, 84, 92))
    d.rectangle((60, 214, 210, 230), fill=(10, 10, 12))
    d.rectangle((90, 196, 180, 222), fill=(36, 70, 52))      # cartridge
    d.text((112, 202), "?", font=font(16), fill=(220, 220, 220))
    for i in range(3):
        d.ellipse((62 + i * 22, 262, 76 + i * 22, 276), fill=(30, 30, 34))
    on = int(t * 2) % 2 == 0
    d.ellipse((196, 262, 208, 274), fill=(255, 40, 40) if on else (70, 8, 8))
    if on:
        d.ellipse((190, 256, 214, 280), outline=(90, 14, 14))
    d.rectangle((0, 330, 270, CH), fill=(11, 9, 8))
    dust(d, t)
    return im


def scene_screen(t, prog, danger, rng, text):
    im, d = new((4, 6, 5))
    d.rounded_rectangle((20, 105, 250, 375), radius=18, fill=(28, 28, 32))
    d.rounded_rectangle((36, 121, 234, 359), radius=10, fill=(5, 20, 12))
    g, dim, f = (70, 255, 150), (30, 110, 70), font(11)
    cont = text == "CONTINUE"
    name = text if text and not cont else "YOUR NAME"
    d.text((46, 130), "SELECT SAVE FILE", font=f, fill=g)
    d.line((46, 148, 224, 148), fill=dim)
    for i, (a, b) in enumerate([("SLOT 1", "EMPTY"), ("SLOT 2", name + "  100%"), ("SLOT 3", "EMPTY")]):
        y = 160 + i * 36
        hl = i == 1
        if hl and (cont or int(t * 3) % 2 == 0):
            d.rectangle((42, y - 3, 228, y + 26), outline=g)
        d.text((48, y), a, font=f, fill=g if hl else dim)
        d.text((48, y + 13), b, font=f, fill=g if hl else dim)
    if cont:
        d.rectangle((70, 290, 200, 320), fill=g)
        d.text((100, 298), "CONTINUE", font=f, fill=(0, 20, 10))
    elif int(t * 2) % 2 == 0:
        d.rectangle((48, 335, 56, 347), fill=g)
    return im


def scene_progress(t, prog, danger, rng, text):
    im, d = new((4, 6, 5))
    pct = min(1.0, prog * 1.5)
    g = (70, 255, 150)
    center_text(d, 150, text or "SAVE DATA", font(16), (40, 150, 90))
    d.rectangle((35, 215, 235, 250), outline=g, width=2)
    d.rectangle((38, 218, 38 + int(194 * pct), 247), fill=g)
    label = "%d%%" % int(pct * 100)
    center_text(d, 270, label, font(46), g if pct < 1 else (255, 70, 70))
    if pct >= 1:
        center_text(d, 335, "COMPLETE", font(16), (255, 70, 70))
    for _ in range(int(3 + 10 * danger)):
        x, y = int(rng.integers(0, CW - 30)), int(rng.integers(100, 400))
        d.rectangle((x, y, x + int(rng.integers(4, 30)), y + 3), fill=(20, 90, 50))
    return im


def scene_clock(t, prog, danger, rng, text):
    im, d = new((8, 4, 5))
    digits = text or "03:14"
    if int(t * 2) % 2 == 1:
        digits = digits.replace(":", " ")
    f = font(64)
    w = d.textlength(digits, font=f)
    x = (CW - w) / 2
    d.text((x + 3, 183), digits, font=f, fill=(70, 10, 10))
    d.text((x, 180), digits, font=f, fill=(255, 50, 50))
    center_text(d, 265, "AM", font(18), (160, 40, 40))
    d.line((40, 330, 230, 330), fill=(60, 14, 14))
    dust(d, t, col=(120, 40, 40))
    return im


def scene_bedroom(t, prog, danger, rng, text):
    im, d = new((5, 5, 9))
    d.rectangle((35, 80, 235, 420), fill=(22, 17, 19))
    for y in range(80, 420, 22):
        d.line((35, y, 235, y), fill=(16, 12, 14))
    d.rectangle((50, 330, 220, 400), fill=(34, 20, 26))
    d.rectangle((78, 150, 192, 350), fill=(44, 38, 58))
    d.rectangle((88, 158, 182, 190), fill=(76, 72, 94))
    d.rectangle((78, 196, 192, 350), fill=(36, 50, 84))
    breath = math.sin(t * 2.2) * 3
    d.ellipse((120, 166, 150, 188), fill=(188, 150, 128))
    d.ellipse((100, 205, 170, 300 + breath), fill=(30, 42, 72))
    d.rectangle((105, 78, 165, 88), fill=(70, 52, 34))
    if text == "door" or danger > 0.85:
        d.rectangle((127, 80, 143, 92), fill=(0, 0, 0))     # something in the doorway
    red = (210, 40, 40)
    for (x, y, dx, dy) in [(28, 70, 1, 1), (242, 70, -1, 1), (28, 430, 1, -1), (242, 430, -1, -1)]:
        d.line((x, y, x + 18 * dx, y), fill=red, width=2)
        d.line((x, y, x, y + 18 * dy), fill=red, width=2)
    d.text((38, 76), "CAM 02", font=font(10), fill=red)
    return im


def scene_popup(t, prog, danger, rng, text):
    im, d = new((6, 6, 14))
    for y in range(0, CH, 6):
        d.line((0, y, CW, y), fill=(9, 9, 20))
    ox = int(rng.integers(-3, 4)) if danger > 0.5 else 0
    oy = int(rng.integers(-3, 4)) if danger > 0.5 else 0
    x0, y0 = 25 + ox, 160 + oy
    d.rectangle((x0, y0, x0 + 220, y0 + 160), fill=(198, 198, 204), outline=(20, 20, 24), width=2)
    d.rectangle((x0 + 2, y0 + 2, x0 + 218, y0 + 22), fill=(170, 20, 30))
    d.text((x0 + 8, y0 + 5), "SYSTEM", font=font(11), fill=(255, 255, 255))
    d.rectangle((x0 + 198, y0 + 4, x0 + 214, y0 + 19), fill=(198, 198, 204))
    d.text((x0 + 202, y0 + 5), "x", font=font(11), fill=(20, 20, 24))
    for i, ln in enumerate(wrap_words((text or "PLAYER 2 HAS JOINED").upper(), 14)):
        d.text((x0 + 14, y0 + 40 + i * 24), ln, font=font(15), fill=(20, 20, 24))
    d.rectangle((x0 + 75, y0 + 122, x0 + 145, y0 + 146), fill=(170, 170, 176), outline=(20, 20, 24))
    d.text((x0 + 97, y0 + 128), "OK", font=font(13), fill=(20, 20, 24))
    return im


def scene_controller(t, prog, danger, rng, text):
    im, d = new((6, 6, 10))
    cx = 120
    body = (30, 30, 36)
    if prog > 0.45:      # the second controller appears behind, glowing
        pulse = 0.5 + 0.5 * math.sin(t * 9)
        c = (int(90 + 90 * pulse), 10, 10)
        d.rounded_rectangle((cx + 20, 215, cx + 160, 285), radius=26, fill=c)
        for r in (30, 46):
            d.ellipse((cx + 90 - r, 250 - r, cx + 90 + r, 250 + r), outline=(110, 14, 14))
    d.rounded_rectangle((cx - 60, 250, cx + 90, 320), radius=28, fill=body, outline=(60, 60, 70))
    d.ellipse((cx - 78, 275, cx - 22, 345), fill=body, outline=(60, 60, 70))
    d.ellipse((cx + 52, 275, cx + 108, 345), fill=body, outline=(60, 60, 70))
    d.rectangle((cx - 52, 276, cx - 28, 284), fill=(12, 12, 14))
    d.rectangle((cx - 44, 268, cx - 36, 292), fill=(12, 12, 14))
    for i, (bx, by) in enumerate([(cx + 56, 270), (cx + 72, 282), (cx + 56, 294), (cx + 40, 282)]):
        lit = i == 0 and int(t * 4) % 2 == 0
        d.ellipse((bx - 6, by - 6, bx + 6, by + 6), fill=(80, 220, 255) if lit else (16, 16, 20))
    d.line((cx, 320, cx - 20, 380, cx + 10, 440), fill=(20, 20, 24), width=3)
    dust(d, t, n=25)
    return im


def scene_eyes(t, prog, danger, rng, text):
    im, d = new((2, 2, 4))
    size = 8 + 18 * prog
    blink = (int(t * 1.3) % 5 == 0) and (t * 1.3 % 1 < 0.15)
    for ex in (100, 170):
        for k in (3, 2, 1):
            r = size + k * 6
            d.ellipse((ex - r, 240 - r * 0.6, ex + r, 240 + r * 0.6), fill=(24 * (4 - k), 2, 2))
        h = 2 if blink else size * 0.55
        d.ellipse((ex - size, 240 - h, ex + size, 240 + h), fill=(235, 230, 215))
        d.ellipse((ex - 4, 240 - min(h, 8), ex + 4, 240 + min(h, 8)), fill=(10, 0, 0))
    return im


def scene_corridor(t, prog, danger, rng, text):
    im, d = new((4, 4, 8))
    vx, vy = 135, 215
    d.polygon([(0, 80), (vx - 30, vy - 40), (vx - 30, vy + 40), (0, 400)], fill=(14, 12, 20))
    d.polygon([(270, 80), (vx + 30, vy - 40), (vx + 30, vy + 40), (270, 400)], fill=(14, 12, 20))
    d.polygon([(0, 400), (vx - 30, vy + 40), (vx + 30, vy + 40), (270, 400)], fill=(9, 8, 12))
    for c in (0, 80, 160, 240, 270):
        d.line((c, 80 if c < 135 else 80, vx, vy), fill=(24, 22, 34))
        d.line((c, 400, vx, vy), fill=(20, 18, 28))
    d.rectangle((vx - 30, vy - 40, vx + 30, vy + 40), fill=(2, 2, 4))
    s = 0.3 + 0.9 * prog     # the figure walks closer
    hh = 70 * s
    d.ellipse((vx - 9 * s, vy - hh - 18 * s, vx + 9 * s, vy - hh + 2 * s), fill=(0, 0, 0))
    d.rectangle((vx - 11 * s, vy - hh, vx + 11 * s, vy + 36), fill=(0, 0, 0))
    ex = 4 * s
    d.ellipse((vx - 5 * s - ex / 2, vy - hh - 11 * s, vx - 5 * s + ex / 2, vy - hh - 8 * s), fill=(255, 60, 60))
    d.ellipse((vx + 5 * s - ex / 2, vy - hh - 11 * s, vx + 5 * s + ex / 2, vy - hh - 8 * s), fill=(255, 60, 60))
    return im


def scene_rain(t, prog, danger, rng, text):
    im, d = new((2, 5, 3))
    chars = "01XERROR#@?"
    f = font(12)
    for ci in range(19):
        x = ci * 14 + 4
        speed = 40 + (ci * 37) % 70
        head = (t * speed + ci * 53) % (CH + 160)
        for j in range(10):
            y = head - j * 16
            if 0 <= y < CH:
                ch = chars[int(ci * 7 + j * 3 + t * 6) % len(chars)]
                v = 255 - j * 22
                d.text((x, y), ch, font=f, fill=(20, max(40, v), 70) if j else (200, 255, 210))
    if text:
        center_text(d, 225, text, font(30), (255, 70, 70))
    return im


def scene_static(t, prog, danger, rng, text):
    n = rng.integers(0, 90, size=(CH // 2, CW // 2), dtype=np.uint8)
    n = np.repeat(np.repeat(n, 2, axis=0), 2, axis=1)
    arr = np.stack([n, n, n], axis=-1)
    return Image.fromarray(arr)


def scene_lake(t, prog, danger, rng, text):
    out = text == "out"                                    # "out" = the dock light has gone dark
    im, d = new((3, 6, 11))
    for y in range(0, 270, 6):
        d.rectangle((0, y, CW, y + 6), fill=(6, 10 + y // 20, 20 + y // 12))
    for (sx, sy) in ((30, 40), (80, 90), (150, 30), (230, 70), (110, 140), (60, 190), (240, 160)):
        d.point((sx, sy), fill=(200, 200, 220) if int(t * 2 + sx) % 5 else (90, 90, 110))
    d.ellipse((188, 70, 218, 100), fill=(214, 220, 226))
    d.polygon([(0, 270), (0, 230), (22, 250), (40, 215), (60, 252), (90, 225), (120, 255), (160, 220), (190, 250), (230, 222), (270, 245), (270, 270)], fill=(2, 4, 6))
    d.rectangle((0, 270, CW, CH), fill=(3, 8, 12) if out else (6, 14, 22))
    for j in range(6):                                     # moon streaks on the water
        d.line((190 - j * 3 + int(math.sin(t * 1.5 + j) * 3), 280 + j * 12, 214 + j * 3 + int(math.sin(t * 1.5 + j) * 3), 280 + j * 12), fill=(40, 52, 62))
    d.rectangle((105, 330, 165, CH), fill=(36, 26, 18))                  # the dock
    for y in range(330, CH, 18):
        d.line((105, y, 165, y), fill=(20, 14, 10))
    if not out:
        for j in range(7):                                                # lamp light shimmering on the water
            w = 10 + j * 7
            d.line((175 - w // 2 + int(math.sin(t * 2 + j) * 3), 296 + j * 9, 175 + w // 2 + int(math.sin(t * 2 + j) * 3), 296 + j * 9), fill=(110, 90, 28), width=2)
        for r, c in ((46, (30, 24, 8)), (32, (70, 56, 16)), (18, (140, 112, 30))):
            d.ellipse((161 - r, 288 - r, 161 + r, 288 + r), fill=c)
    d.rectangle((158, 292, 164, 345), fill=(30, 22, 16))                 # lamp post
    d.rectangle((150, 282, 172, 292), fill=(30, 22, 16))
    if not out:
        d.ellipse((154, 280, 168, 294), fill=(255, 226, 130))
    else:
        d.ellipse((155, 283, 167, 295), fill=(22, 20, 18))
    dust(d, t, n=30, col=(80, 90, 100))
    return im


def scene_window(t, prog, danger, rng, text):
    im, d = new((14, 10, 12))
    d.rectangle((60, 100, 210, 320), fill=(52, 36, 26))
    d.rectangle((70, 110, 200, 310), fill=(10, 18, 34))
    d.ellipse((150, 130, 176, 156), fill=(210, 216, 224))                # moon
    for k in range(3):                                                    # branches moving in the wind
        sway = math.sin(t * 1.2 + k) * 6
        d.line((70, 180 + k * 40, 120 + sway, 210 + k * 30, 170 + sway, 190 + k * 40), fill=(4, 6, 10), width=3)
    d.line((135, 110, 135, 310), fill=(52, 36, 26), width=4)
    d.line((70, 210, 200, 210), fill=(52, 36, 26), width=4)
    d.polygon([(30, 90), (84, 90), (74, 340), (30, 360)], fill=(70, 22, 28))
    d.polygon([(240, 90), (186, 90), (196, 340), (240, 360)], fill=(60, 18, 24))
    d.rectangle((50, 330, 220, 345), fill=(40, 28, 20))                  # sill
    dust(d, t, n=25)
    return im


def scene_door(t, prog, danger, rng, text):
    im, d = new((10, 8, 10))
    d.rectangle((70, 80, 200, 424), fill=(46, 30, 22), outline=(24, 16, 12), width=3)
    for (x0, y0, x1, y1) in ((84, 96, 186, 220), (84, 236, 186, 330), (84, 344, 186, 410)):
        d.rectangle((x0, y0, x1, y1), outline=(30, 20, 15), width=2)
    d.ellipse((174, 258, 186, 270), fill=(170, 138, 50))                 # knob
    flick = 0.7 + 0.3 * math.sin(t * 9) if danger > 0.5 else 1.0
    c = (int(250 * flick), int(214 * flick), int(110 * flick))
    d.rectangle((70, 424, 200, 431), fill=c)                             # light under the door
    d.polygon([(70, 431), (200, 431), (240, 480), (30, 480)], fill=(int(60 * flick), int(50 * flick), int(24 * flick)))
    if prog > 0.45 and danger > 0.4:                                      # two shadows stand on the other side
        d.rectangle((108, 424, 124, 431), fill=(8, 6, 6))
        d.rectangle((146, 424, 162, 431), fill=(8, 6, 6))
    d.rectangle((0, 431, CW, CH), fill=(14, 11, 10), outline=None)
    d.polygon([(70, 431), (200, 431), (240, 480), (30, 480)], fill=(int(60 * flick), int(50 * flick), int(24 * flick)))
    return im


SCENES = {
    "attic": scene_attic, "console": scene_console, "screen": scene_screen,
    "progress": scene_progress, "clock": scene_clock, "bedroom": scene_bedroom,
    "popup": scene_popup, "controller": scene_controller, "eyes": scene_eyes,
    "corridor": scene_corridor, "rain": scene_rain, "static": scene_static,
    "lake": scene_lake, "window": scene_window, "door": scene_door,
}


def render_scene(name, t, prog, danger, rng, text=""):
    """Returns float32 array (CH, CW, 3) with a red tension tint applied."""
    fn = SCENES.get(name, scene_static)
    arr = np.asarray(fn(t, prog, danger, rng, text), dtype=np.float32)
    arr[..., 0] *= 1 + 0.45 * danger
    arr[..., 1] *= 1 - 0.25 * danger
    arr[..., 2] *= 1 - 0.25 * danger
    return np.clip(arr, 0, 255)
