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
    if not story.get("no_intro"):
        lines.insert(0, {"text": "Welcome to Giggle Grove!", "scene": "meadow", "chars": ["wiggle"], "voice": "narrator", "pause": 0.2, "intro": True, "style": "welcome"})
        lines.insert(1, {"text": CATCH, "scene": "meadow", "chars": ["wiggle"], "voice": "wiggle", "pause": 0.8, "intro": True, "style": "excited"})
    lines.append({"text": "Bye bye! See you soon in Giggle Grove!", "scene": "meadow", "chars": everyone, "voice": "narrator", "pause": 0.2, "style": "welcome"})
    lines.append({"text": CATCH, "scene": "meadow", "chars": everyone, "voice": "wiggle", "pause": 1.0, "style": "excited"})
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
        sp = sprite(c["id"], c["mood"], t)
        sc = base * (pop(age) if c["id"] not in prev_ids and age >= 0 else 1 + 0.012 * math.sin(t * 3))
        dy = 0.0
        if seg["speaker"] == c["id"] and seg["start"] <= t < seg["speak_end"]:
            dy = -abs(math.sin(t * 8)) * 18
        if c["id"] == "wiggle" and seg["speaker"] != "wiggle":
            sc *= 1.0
        w = max(2, int(SIZE * sc))
        img = sp.resize((w, w), Image.LANCZOS) if abs(sc - 1) > 0.004 else sp
        gx, gy = c["x"] * W, 1040 + dy                                   # ground line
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
        for i, (seg, (wav, rec)) in enumerate(zip(segs, wavs)):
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
        if silent:
            durs.append(max(1.8, len(parse_marks(ln["text"])[0].split()) / 2.4 + 0.3))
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
