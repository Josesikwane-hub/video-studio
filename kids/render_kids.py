#!/usr/bin/env python3
"""Tiny Wiggle Tales renderer: story JSON -> 1920x1080 MP4 (Giggle Grove scenes, characters, subtitles, voice, music).

Usage:
    python kids/render_kids.py channels/kids_stories/stories/001_tiny_wiggle_says_hello.json
    python kids/render_kids.py all
    add --fake-voice for a quick test with beeps instead of the narrator, --silent for no voice at all
"""
import argparse
import re
import glob
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import backgrounds  # noqa: E402
import characters  # noqa: E402
import music_kids  # noqa: E402

characters.SS = 2
W, H, FPS = 1920, 1080, 24
ROOT = os.path.dirname(HERE)
CONFIG = json.load(open(os.path.join(ROOT, "kids_config.json")))
OUT_DIR = os.path.join(ROOT, "output")
CATCH = "Wiggle wiggle, giggle giggle!"
POS = {1: [0.5], 2: [0.30, 0.70], 3: [0.20, 0.50, 0.80], 4: [0.14, 0.38, 0.62, 0.86], 5: [0.14, 0.32, 0.50, 0.68, 0.86]}
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 58)
LOGO = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 130)

# ---------------------------------------------------------------- sprites
N, SIZE, LOOP = 36, 600, 2 * math.pi
_sprites = {}


def sprite(name, mood, t):
    idx = int(round((t % LOOP) / LOOP * N)) % N
    key = (name, mood, idx)
    if key not in _sprites:
        _sprites[key] = characters.draw_character(name, SIZE, mood, t=idx * LOOP / N)
    return _sprites[key]


def pop(a):
    return max(0.001, 1 - math.exp(-6 * a) * math.cos(11 * a)) if a < 1.2 else 1.0


# ---------------------------------------------------------------- voice
def wav_duration(path):
    with wave.open(path) as w:
        return w.getnframes() / float(w.getframerate())


def parse_marks(text):
    """'has two friends. [2]Two!' -> clean text, [(number, fraction of the line when it is said)]"""
    words, marks, clean = text.split(), [], []
    for w in words:
        m = re.match(r"^\[(\d+)\](.*)$", w)
        if m:
            marks.append((int(m.group(1)), len(clean)))
            w = m.group(2)
        clean.append(w)
    n = max(1, len(clean))
    return " ".join(clean), [(num, idx / n) for num, idx in marks]


def speech_text(text):
    for k, v in CONFIG.get("pronunciations", {}).items():
        text = re.sub(r"\b%s\b" % re.escape(k), v, text)
    return text


_kpipe = {}


def kokoro_say(text, voice, speed, wav):
    import soundfile as sf
    if "p" not in _kpipe:
        from kokoro import KPipeline
        _kpipe["p"] = KPipeline(lang_code=CONFIG.get("kokoro_lang", "a"))
    chunks = [a for _, _, a in _kpipe["p"](text, voice=voice, speed=speed)]
    audio = np.concatenate([np.asarray(x, dtype=np.float32) for x in chunks])
    audio = np.concatenate([audio, np.zeros(int(0.15 * 24000), dtype=np.float32)])
    sf.write(wav, audio, 24000)
    return len(audio) / 24000.0


def narrate(text, wav, voice="narrator", style=None):
    vc = CONFIG["voices"].get(voice, CONFIG["voices"]["narrator"])
    st = CONFIG.get("styles", {}).get(style or "", {})
    return kokoro_say(speech_text(text), vc["kokoro"], vc.get("speed", 1.0) * st.get("speed", 1.0), wav)


def fake_voice(text, wav):
    dur = max(1.8, len(text.split()) / 2.4 + 0.3)
    sr = 22050
    t = np.arange(int(dur * sr)) / sr
    sig = 0.3 * np.sin(2 * np.pi * 260 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 4 * t))
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((sig * 32767).astype(np.int16).tobytes())
    return dur


# ---------------------------------------------------------------- story -> timeline
def norm_chars(spec, mood):
    items = [{"id": c} if isinstance(c, str) else dict(c) for c in spec]
    xs = POS[min(5, max(1, len(items)))]
    for it, x in zip(items, xs):
        it.setdefault("mood", mood)
        it.setdefault("x", x)
        it.setdefault("act", None)
        it.setdefault("dir", "right")
    return items


def build_lines(story):
    lines = list(story["lines"])
    ids = []
    for l in lines:
        for c in l.get("chars", []):
            cid = c if isinstance(c, str) else c["id"]
            if cid not in ids:
                ids.append(cid)
    # any line holding the catchphrase is split so the catchphrase gets its own happy, high, fast voice
    out = []
    for l in lines:
        t = l["text"]
        if CATCH in t and t.strip() != CATCH:
            a, b = t.split(CATCH, 1)
            if a.strip():
                out.append(dict(l, text=a.strip(), pause=0.25))
            out.append(dict(l, text=CATCH, style="excited", voice="wiggle", pause=l.get("pause", 0.9)))
            if b.strip():
                out.append(dict(l, text=b.strip()))
        else:
            out.append(l)
    lines = out
    everyone = (["wiggle"] + [i for i in ids if i != "wiggle"])[:5]
    night = story.get("night")
    if night:                                                           # bedtime: stays dark and soft from first to last frame
        if not story.get("no_intro"):
            lines.insert(0, {"text": "Welcome to Giggle Grove.", "scene": "star_hill", "chars": [{"id": "wiggle", "act": "breathe", "mood": "sleepy"}], "voice": "narrator", "pause": 0.3, "intro": True, "style": "soft"})
            lines.insert(1, {"text": "Wiggle wiggle, giggle giggle.", "scene": "star_hill", "chars": [{"id": "wiggle", "act": "breathe", "mood": "sleepy"}], "voice": "wiggle", "pause": 1.0, "intro": True, "style": "soft"})
        sleepers = [{"id": i, "act": "sleep", "mood": "sleepy"} for i in everyone]
        lines.append({"text": "Sleep tight, little one.", "scene": "star_hill", "chars": sleepers, "voice": "narrator", "pause": 0.4, "style": "soft"})
        lines.append({"text": "Wiggle wiggle, giggle giggle.", "scene": "star_hill", "chars": sleepers, "voice": "wiggle", "pause": 2.5, "style": "soft"})
        return lines
    if not story.get("no_intro"):
        lines.insert(0, {"text": "Welcome to Giggle Grove!", "scene": "meadow", "chars": [{"id": "wiggle", "act": "wiggle"}], "voice": "narrator", "pause": 0.2, "intro": True, "style": "welcome"})
        lines.insert(1, {"text": CATCH, "scene": "meadow", "chars": [{"id": "wiggle", "act": "jump"}], "voice": "wiggle", "pause": 0.8, "intro": True, "style": "excited"})
    lines.append({"text": "Bye bye! See you soon in Giggle Grove!", "scene": "meadow", "chars": [{"id": i, "act": "wave"} for i in everyone], "voice": "narrator", "pause": 0.2, "style": "welcome"})
    lines.append({"text": CATCH, "scene": "meadow", "chars": [{"id": i, "act": "jump"} for i in everyone], "voice": "wiggle", "pause": 1.0, "style": "excited"})
    return lines


def build_timeline(lines, durations):
    segs, t = [], 0.8
    for ln, dur in zip(lines, durations):
        clean, marks = parse_marks(ln["text"])
        segs.append(dict(start=t, speak_end=t + dur, end=t + dur + ln.get("pause", 0.9), text=clean, marks=marks, style=ln.get("style"), scene=ln["scene"],
                         chars=norm_chars(ln.get("chars", []), ln.get("mood", "happy")), speaker=ln.get("voice") if ln.get("voice", "narrator") != "narrator" else None, voice=ln.get("voice", "narrator"),
                         intro=ln.get("intro", False)))
        t += dur + ln.get("pause", 0.9)
    return segs, t


# ---------------------------------------------------------------- drawing
def pill_text(frame, text, y=40):
    d = ImageDraw.Draw(frame)
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=FONT) <= 1560:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    lh = 76
    tw = max(d.textlength(l, font=FONT) for l in lines)
    box = ((W - tw) / 2 - 36, y, (W + tw) / 2 + 36, y + len(lines) * lh + 24)
    lay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, radius=40, fill=(40, 40, 110, 170))
    frame.alpha_composite(lay)
    d = ImageDraw.Draw(frame)
    for i, l in enumerate(lines):
        d.text(((W - d.textlength(l, font=FONT)) / 2, y + 12 + i * lh), l, font=FONT, fill=(255, 255, 255), stroke_width=1, stroke_fill=(40, 40, 110))
    return box[3]


NUMFONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 330)
NUMCOL = [(255, 90, 140), (255, 160, 50), (255, 205, 40), (90, 195, 110), (80, 170, 255), (170, 130, 255)]


def numeral(frame, num, age):
    """Big bouncy number that pops in the moment it is said."""
    sc = pop(age)
    txt = str(num)
    lay = Image.new("RGBA", (520, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse((30, 30, 490, 490), fill=(255, 255, 255, 235), outline=NUMCOL[(num - 1) % 6], width=14)
    tw = d.textlength(txt, font=NUMFONT)
    d.text(((520 - tw) / 2, 70), txt, font=NUMFONT, fill=NUMCOL[(num - 1) % 6], stroke_width=8, stroke_fill=(255, 255, 255))
    size = max(4, int(520 * 0.78 * sc))
    lay = lay.resize((size, size), Image.LANCZOS)
    frame.alpha_composite(lay, (W // 2 - size // 2, 250 - size // 2 + 190 + int(math.sin(age * 6) * 6 if age > 0.4 else 0)))


HAND = {"pip": (255, 215, 60), "bo": (222, 160, 100), "luna": (205, 175, 250), "fizz": (255, 150, 60)}
ZFONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 90)


def ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def act_state(act, a, dur, direction):
    """-> dict(dx fraction of screen width, dy px, sx, sy, rot deg, mood, streaks, hand, zzz, entrance)"""
    r = dict(dx=0.0, dy=0.0, sx=1.0, sy=1.0, rot=0.0, mood=None, streaks=False, hand=False, zzz=False, entrance=False)
    sg = 1 if direction == "right" else -1
    u = a / max(dur, 0.5)
    if act == "wave":
        r.update(rot=math.sin(a * 9) * 4, hand=True, dy=-abs(math.sin(a * 4.5)) * 10)
    elif act == "wiggle":
        r.update(sx=1 + 0.07 * math.sin(a * 14), rot=math.sin(a * 14) * 7)
    elif act == "jump":
        h = abs(math.sin(a * 7)); r.update(dy=-h * 85, sy=1 + 0.10 * h - 0.10 * (1 - h) ** 6, sx=1 - 0.05 * h)
    elif act == "hop":
        h = abs(math.sin(a * 6)); r.update(dy=-h * 55, dx=sg * 0.03 * min(1, u), sy=1 + 0.06 * h)
    elif act == "hopin":
        mv = ease(a / 1.1); h = abs(math.sin(a * 7)) if mv < 0.999 else 0
        r.update(dx=-sg * 0.45 * (1 - mv), dy=-h * 55, entrance=True)
    elif act == "walk":
        mv = ease(a / 1.4); r.update(dx=-sg * 0.30 * (1 - mv), dy=-abs(math.sin(a * 6)) * 12 * (1 if mv < 0.99 else 0), entrance=True)
    elif act == "zoom":
        mv = ease(a / 0.9)
        r.update(dx=-sg * 0.65 * (1 - mv), dy=-abs(math.sin(a * 14)) * 25 * (1 if mv < 0.97 else 0), rot=-sg * 9 * (1 - mv), streaks=mv < 0.97, entrance=True)
    elif act == "knock":
        r.update(dx=sg * 0.012 * abs(math.sin(a * 8)), rot=-sg * 4 * abs(math.sin(a * 8)))
    elif act == "yawn":
        k = math.sin(math.pi * min(1.0, a / 2.2)); r.update(mood="yawn", sy=1 + 0.08 * k, sx=1 - 0.03 * k)
    elif act == "tiptoe":
        r.update(dy=-abs(math.sin(a * 3.5)) * 12, rot=math.sin(a * 3.5) * 3)
    elif act == "breathe":
        k = math.sin(a * 1.85); r.update(sx=1 + 0.04 * k, sy=1 + 0.05 * k)
    elif act == "sleep":
        k = math.sin(a * 1.4); r.update(mood="sleepy", sx=1 + 0.02 * k, sy=1 + 0.03 * k, zzz=True)
    elif act == "shake":
        r.update(dx=math.sin(a * 32) * 0.006, rot=math.sin(a * 32) * 3)
    return r


def draw_extras(frame, st, gx, gy, w, a, sprite_img, cid):
    d_over = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(d_over)
    bb = sprite_img.getbbox() or (0, 0, w, w)
    bw, bh = (bb[2] - bb[0]) * w / sprite_img.width, (bb[3] - bb[1]) * w / sprite_img.height
    left, top = gx - w / 2 + bb[0] * w / sprite_img.width, gy - 0.9 * w + bb[1] * w / sprite_img.height
    if st["streaks"]:
        for i in range(4):
            y = top + bh * (0.35 + i * 0.14)
            d.rounded_rectangle((left - 40 - i * 25 - 120, y, left - 40 - i * 25, y + 12), radius=6, fill=(255, 255, 255, 170))
    if st["hand"]:
        col = HAND.get(cid)
        if col:
            sx_, sy_ = left + bw * 0.86, top + bh * 0.66                       # shoulder
            ang = math.radians(-62 + math.sin(a * 9) * 28)                      # swings up-and-out
            L_ = bw * 0.40
            ex, ey = sx_ + math.cos(ang) * L_, sy_ + math.sin(ang) * L_
            dark = tuple(int(c * 0.70) for c in col) + (255,)
            wd = max(12, int(bw * 0.20))
            d.line([(sx_, sy_), (ex, ey)], fill=dark, width=wd + 10)
            d.ellipse((ex - wd * 0.9 - 5, ey - wd * 0.9 - 5, ex + wd * 0.9 + 5, ey + wd * 0.9 + 5), fill=dark)
            d.line([(sx_, sy_), (ex, ey)], fill=col + (255,), width=wd)
            d.ellipse((ex - wd * 0.9, ey - wd * 0.9, ex + wd * 0.9, ey + wd * 0.9), fill=col + (255,))
            d.ellipse((ex - wd * 0.5, ey - wd * 0.6, ex - wd * 0.05, ey - wd * 0.15), fill=(255, 255, 255, 120))
    if st["zzz"]:
        for i in range(3):
            ph = ((a * 0.45) + i / 3.0) % 1.0
            alpha = int(255 * math.sin(math.pi * ph))
            sz = 0.6 + 0.5 * ph
            zt = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
            ImageDraw.Draw(zt).text((10, 0), "Z", font=ZFONT, fill=(255, 255, 255, alpha), stroke_width=4, stroke_fill=(90, 90, 180, alpha))
            zt = zt.resize((int(120 * sz), int(120 * sz)))
            d_over.alpha_composite(zt, (int(left + bw * 0.78 + ph * 70), int(top - 10 - ph * 120)))
    frame.alpha_composite(d_over)


def logo(frame, t):
    d = ImageDraw.Draw(frame)
    cols = [(255, 90, 140), (255, 160, 50), (255, 220, 60), (110, 215, 120), (90, 180, 255), (170, 130, 255)]
    title = "Tiny Wiggle Tales"
    widths = [d.textlength(ch, font=LOGO) for ch in title]
    x = (W - sum(widths)) / 2
    for i, ch in enumerate(title):
        y = 250 + math.sin(t * 5 + i * 0.5) * 12
        d.text((x, y), ch, font=LOGO, fill=cols[i % len(cols)], stroke_width=9, stroke_fill=(255, 255, 255))
        x += widths[i]


def frame_at(t, segs, speech_end):
    idx = next((i for i, s in enumerate(segs) if s["start"] <= t < s["end"]), None)
    if idx is None:
        idx = 0 if t < segs[0]["start"] else len(segs) - 1
    seg, prev = segs[idx], segs[idx - 1] if idx > 0 else None
    bg = backgrounds.background(seg["scene"], t)
    age = t - seg["start"]
    if prev and prev["scene"] != seg["scene"] and 0 <= age < 0.4:
        bg = Image.blend(backgrounds.background(prev["scene"], t), bg, age / 0.4)
    frame = bg.convert("RGBA")
    prev_ids = {c["id"] for c in prev["chars"]} if prev else set()
    n = len(seg["chars"])
    base = 1.0 if n <= 3 else 0.82 if n == 4 else 0.72
    for c in seg["chars"]:
        act = c.get("act")
        if act == "wave" and c["id"] == "wiggle":
            act = "wiggle"                                                  # a caterpillar waves by wiggling
        st = act_state(act, age, seg["speak_end"] - seg["start"], c.get("dir", "right")) if act else None
        mood = (st["mood"] if st and st["mood"] else c["mood"])
        sp = sprite(c["id"], mood, t)
        if st and st["entrance"]:
            sc = base
        else:
            sc = base * (pop(age) if c["id"] not in prev_ids and age >= 0 else 1 + 0.012 * math.sin(t * 3))
        dy = 0.0
        if seg["speaker"] == c["id"] and seg["start"] <= t < seg["speak_end"] and not act:
            dy = -abs(math.sin(t * 8)) * 18
        w = max(2, int(SIZE * sc))
        img = sp.resize((w, w), Image.LANCZOS) if abs(sc - 1) > 0.004 else sp
        gx, gy = c["x"] * W, 1040 + dy
        if st:
            gx += st["dx"] * W
            gy += st["dy"] * sc
            if abs(st["rot"]) > 0.05:
                img = img.rotate(st["rot"], resample=Image.BICUBIC, center=(w / 2, w * 0.9))
            nw, nh = max(2, int(w * st["sx"])), max(2, int(w * st["sy"]))
            if (nw, nh) != (w, w):
                img = img.resize((nw, nh), Image.LANCZOS)
            frame.alpha_composite(img, (int(gx - nw / 2), int(gy - 0.9 * nh)))
            draw_extras(frame, st, gx, gy, w, age, sp, c["id"])
        else:
            frame.alpha_composite(img, (int(gx - w / 2), int(gy - 0.9 * w)))
    if seg["intro"]:
        logo(frame, t)
    shown = None
    for num, frac in seg.get("marks", []):
        ts = seg["start"] + frac * (seg["speak_end"] - seg["start"])
        if t >= ts:
            shown = (num, t - ts)
    if shown:
        numeral(frame, *shown)
    pill_text(frame, seg["text"])
    return frame.convert("RGB")


# ---------------------------------------------------------------- audio
def build_audio(sid, wavs, segs, total, silent, seed, calm):
    out = os.path.join(OUT_DIR, sid + ".wav")
    inputs, filters, labels = [], [], []
    k = 0
    if not silent:
        for i, (seg, wr) in enumerate(zip(segs, wavs)):
            if wr is None:
                continue
            wav, rec = wr
            st = CONFIG.get("styles", {}).get(seg.get("style") or "", {})
            vc = CONFIG["voices"].get(seg.get("voice", "narrator"), {})
            P = vc.get("pitch", 1.0) * st.get("pitch", 1.0)
            gain = st.get("gain", 1.0)
            inputs += ["-i", wav]
            delay = int(seg["start"] * 1000)
            if rec:
                f = f"[{k}:a]aresample=44100,adelay={delay}|{delay}[v{i}]"
            else:
                f = (f"[{k}:a]aresample=24000,asetrate=24000*{P:.4f},aresample=44100,atempo={1 / P:.4f},volume={gain},adelay={delay}|{delay}[v{i}]")
            filters.append(f)
            labels.append(f"[v{i}]")
            k += 1
        filters.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0,"
                       "aformat=sample_rates=44100:channel_layouts=stereo,asetpts=N/SR/TB[voice]")
    mp = os.path.join(OUT_DIR, "_music_" + sid + ".wav")
    music_kids.synth_music(total, segs, seed, mp, level=CONFIG.get("music_level", 0.5), calm=calm)
    inputs += ["-i", mp]
    mix = (["[voice]"] if not silent else []) + [f"[{k}:a]"]
    filters.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,apad=whole_dur={total},atrim=0:{total},alimiter=limit=0.9[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(filters), "-map", "[a]", "-c:a", "pcm_s16le", out], check=True)
    return out


# ---------------------------------------------------------------- main
def render(story_path, silent=False, fake=False):
    story = json.load(open(story_path))
    sid = story["id"]
    lines = build_lines(story)
    os.makedirs(OUT_DIR, exist_ok=True)
    tmp = os.path.join(OUT_DIR, "_tmp_" + sid)
    os.makedirs(tmp, exist_ok=True)
    rec_dir = os.path.join(ROOT, CONFIG.get("recorded_voice_dir", "voice_recordings"), sid)
    wavs, durs = [], []
    for i, ln in enumerate(lines):
        rec = os.path.join(rec_dir, f"{i:02d}.wav")
        if ln.get("silent"):                                              # a quiet beat: "your turn, say it!"
            durs.append(ln["wait"]); wavs.append(None)
        elif silent:
            durs.append(ln["wait"] if ln.get("silent") else max(1.8, len(parse_marks(ln["text"])[0].split()) / 2.4 + 0.3))
        elif os.path.exists(rec):                                         # owner-recorded narration wins
            durs.append(wav_duration(rec)); wavs.append((rec, True))
        else:
            wp = os.path.join(tmp, f"line{i:02d}.wav")
            ct = parse_marks(ln["text"])[0]
            durs.append(fake_voice(ct, wp) if fake else narrate(ct, wp, ln.get("voice", "narrator"), ln.get("style"))); wavs.append((wp, False))
    segs, speech_end = build_timeline(lines, durs)
    total = speech_end + 2.0
    audio = build_audio(sid, wavs, segs, total, silent, story.get("seed", 5), story.get("music") == "calm")
    out = os.path.join(OUT_DIR, sid + ".mp4")
    n_frames = int(total * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", audio, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                          "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(n_frames):
        p.stdin.write(frame_at(i / FPS, segs, speech_end).tobytes())
    p.stdin.close()
    p.wait()
    if p.returncode != 0:
        raise SystemExit("ffmpeg failed")
    print(f"OK {out} ({total:.1f}s, {n_frames} frames)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--silent", action="store_true")
    ap.add_argument("--fake-voice", action="store_true")
    a = ap.parse_args()
    paths = sorted(glob.glob(os.path.join(ROOT, "channels", "kids_stories", "stories", "*.json"))) if a.story == "all" else [a.story]
    for sp in paths:
        render(sp, silent=a.silent, fake=a.fake_voice)
