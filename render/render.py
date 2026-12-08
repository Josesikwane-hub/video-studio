#!/usr/bin/env python3
"""Glitch_Scenes renderer: story JSON -> vertical 1080x1920 MP4 (frames + voice + glitch audio).

Usage:
    python render/render.py channels/glitch_scenes/stories/001_save_file.json
    python render/render.py all
    python render/render.py <story.json> --silent    # no voice, quick look-test

Needs: ffmpeg, Pillow, numpy. Voice needs piper-tts + a downloaded voice (see workflow).
"""
import argparse
import glob
import json
import math
import os
import random
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 24
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = json.load(open(os.path.join(ROOT, "config.json")))
OUT_DIR = os.path.join(ROOT, "output")

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def load_font(size):
    for p in FONT_PATHS:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


FONT_BIG = load_font(78)
FONT_SMALL = load_font(34)
FONT_END = load_font(96)


# ---------------------------------------------------------------- voice
def voice_for_line(text, wav_path):
    """Make a wav with Piper. Returns duration in seconds."""
    voice = CONFIG["voice_model"]
    cmd = [sys.executable, "-m", "piper", "--model", voice, "--output_file", wav_path,
           "--length_scale", str(CONFIG.get("length_scale", 1.15)),
           "--sentence_silence", "0.25"]
    subprocess.run(cmd, input=text.encode(), check=True)
    return wav_duration(wav_path)


def wav_duration(path):
    with wave.open(path) as w:
        return w.getnframes() / float(w.getframerate())


def estimate_duration(text):
    return max(1.6, len(text.split()) / 2.3)


# ---------------------------------------------------------------- text layout
def wrap(text, font, max_w, draw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def make_text_layer(text, shown_chars, danger):
    """RGBA layer with the typewriter text, centred. Returns numpy array."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    full_lines = wrap(text, FONT_BIG, W - 140, d)
    # reveal progressively but keep the layout of the full line (no jumping)
    remaining = shown_chars
    line_h = 112
    y = H // 2 - (len(full_lines) * line_h) // 2
    colour = (235, 235, 235, 255)
    if danger > 0.6:
        colour = (255, 70, 70, 255)
    for ln in full_lines:
        part = ln[:max(0, remaining)]
        remaining -= len(ln) + 1
        if part:
            tw = d.textlength(ln, font=FONT_BIG)
            d.text(((W - tw) / 2, y), part, font=FONT_BIG, fill=colour)
        y += line_h
    return np.array(img)


def make_hud(title_code, t, total):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((60, 70), "FILE: " + title_code, font=FONT_SMALL, fill=(255, 60, 60, 230))
    blink = int(t * 2) % 2 == 0
    if blink:
        d.ellipse((W - 330, 78, W - 306, 102), fill=(255, 30, 30, 255))
    m, s = divmod(int(t), 60)
    d.text((W - 290, 70), "REC %02d:%02d" % (m, s), font=FONT_SMALL, fill=(230, 230, 230, 230))
    d.text((60, H - 110), "@Glitch_Scenes", font=FONT_SMALL, fill=(160, 160, 160, 200))
    return np.array(img)


def blend(base, layer):
    a = layer[..., 3:4].astype(np.float32) / 255.0
    return (base.astype(np.float32) * (1 - a) + layer[..., :3].astype(np.float32) * a).astype(np.uint8)


# ---------------------------------------------------------------- glitch effects
def scanlines(frame):
    frame[::4] = (frame[::4] * 0.72).astype(np.uint8)
    return frame


def noise(frame, amount, rng):
    n = rng.integers(0, int(255 * amount) + 1, size=(H // 4, W // 4, 1), dtype=np.uint8)
    n = np.repeat(np.repeat(n, 4, axis=0), 4, axis=1)
    return np.clip(frame.astype(np.int16) + n - int(127 * amount), 0, 255).astype(np.uint8)


def rgb_split(frame, shift):
    if shift <= 0:
        return frame
    out = frame.copy()
    out[..., 0] = np.roll(frame[..., 0], shift, axis=1)
    out[..., 2] = np.roll(frame[..., 2], -shift, axis=1)
    return out


def tear(frame, rng, bands, max_shift):
    for _ in range(bands):
        y = int(rng.integers(0, H - 60))
        h = int(rng.integers(8, 90))
        s = int(rng.integers(-max_shift, max_shift + 1))
        frame[y:y + h] = np.roll(frame[y:y + h], s, axis=1)
    return frame


def vignette_mask():
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    return np.clip(1.15 - d * 0.55, 0.25, 1.0)[..., None].astype(np.float32)


VIG = vignette_mask()


# ---------------------------------------------------------------- timeline
def build_timeline(lines, durations):
    """List of segments: dict(start, end, text, danger)."""
    segs, t = [], 0.8  # short silent intro
    for i, (ln, dur) in enumerate(zip(lines, durations)):
        pause = ln.get("pause", 0.7)
        segs.append(dict(start=t, speak_end=t + dur, end=t + dur + pause,
                         text=ln["text"], danger=ln.get("danger", i / max(1, len(lines) - 1))))
        t += dur + pause
    return segs, t


def frame_at(t, segs, total, code, rng):
    seg = next((s for s in segs if s["start"] <= t < s["end"]), None)
    danger = seg["danger"] if seg else (segs[-1]["danger"] if t >= total else 0.0)

    # background: dark with slow pulse that gets redder as danger rises
    pulse = 0.5 + 0.5 * math.sin(t * 1.3)
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[..., 0] = 10 + 22 * danger * pulse
    base[..., 1] = 10 + 6 * (1 - danger)
    base[..., 2] = 14
    frame = (base * VIG).astype(np.uint8)

    if seg:
        speaking = seg["end"] - seg["start"]
        dur = max(0.1, seg["speak_end"] - seg["start"])
        prog = min(1.0, (t - seg["start"]) / (dur * 0.9))
        shown = int(len(seg["text"]) * prog)
        layer = make_text_layer(seg["text"], shown, danger)
        frame = blend(frame, layer)

    # glitch intensity: baseline from danger, plus random bursts
    burst = rng.random() < (0.04 + 0.22 * danger)
    shift = int(4 + 26 * danger) if burst else int(2 + 6 * danger)
    frame = rgb_split(frame, shift)
    if burst:
        frame = tear(frame, rng, bands=int(2 + 8 * danger), max_shift=int(30 + 120 * danger))
    if rng.random() < 0.02 + 0.05 * danger:  # flicker
        frame = (frame.astype(np.float32) * rng.uniform(0.3, 0.7)).astype(np.uint8)
    frame = noise(frame, 0.10 + 0.20 * danger + (0.25 if burst else 0), rng)
    frame = scanlines(frame)
    frame = blend(frame, make_hud(code, t, total))
    return frame


def end_card(frame_idx, total_frames):
    img = Image.new("RGB", (W, H), (8, 8, 12))
    d = ImageDraw.Draw(img)
    for txt, font, y, col in [("GLITCH", FONT_END, H // 2 - 160, (240, 240, 240)),
                              ("SCENES", FONT_END, H // 2 - 50, (255, 60, 60)),
                              ("Subscribe for the next file", FONT_SMALL, H // 2 + 120, (170, 170, 170))]:
        tw = d.textlength(txt, font=font)
        d.text(((W - tw) / 2, y), txt, font=font, fill=col)
    return np.array(img)


# ---------------------------------------------------------------- audio
def build_audio(story_id, lines, wavs, segs, total, silent):
    """Return path to a finished audio file (voice + hum + static)."""
    out = os.path.join(OUT_DIR, story_id + ".m4a")
    os.makedirs(OUT_DIR, exist_ok=True)
    bed = ("anoisesrc=color=brown:amplitude=0.05:sample_rate=44100,volume=0.8[n];"
           "sine=frequency=48:sample_rate=44100,volume=0.10[h]")
    if silent:
        cmd = ["ffmpeg", "-y", "-loglevel", "error",
               "-f", "lavfi", "-t", str(total), "-i", "anoisesrc=color=brown:amplitude=0.05:sample_rate=44100",
               "-f", "lavfi", "-t", str(total), "-i", "sine=frequency=48:sample_rate=44100",
               "-filter_complex", "[0][1]amix=inputs=2:duration=first[a]", "-map", "[a]",
               "-c:a", "aac", "-b:a", "160k", out]
        subprocess.run(cmd, check=True)
        return out

    inputs, filters, labels = [], [], []
    for i, (seg, wav) in enumerate(zip(segs, wavs)):
        inputs += ["-i", wav]
        delay = int(seg["start"] * 1000)
        pitch = CONFIG.get("pitch", 0.93)
        # lower pitch, keep tempo, add a stutter/echo on high-danger lines
        f = (f"[{i}:a]asetrate=22050*{pitch},aresample=44100,atempo={1/pitch:.4f},"
             f"adelay={delay}|{delay}")
        if seg["danger"] > 0.55:
            f += ",aecho=0.8:0.6:40|90:0.35|0.25"
        f += f"[v{i}]"
        filters.append(f)
        labels.append(f"[v{i}]")
    n = len(wavs)
    filters.append("".join(labels) + f"amix=inputs={n}:normalize=0:dropout_transition=0[voice]")
    inputs += ["-f", "lavfi", "-t", str(total), "-i", "anoisesrc=color=brown:amplitude=0.05:sample_rate=44100",
               "-f", "lavfi", "-t", str(total), "-i", "sine=frequency=48:sample_rate=44100"]
    filters.append(f"[{n}:a]volume=0.8[n];[{n+1}:a]volume=0.10[h]")
    filters.append("[voice][n][h]amix=inputs=3:normalize=0:duration=longest,"
                   f"atrim=0:{total},alimiter=limit=0.95[a]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inputs + [
        "-filter_complex", ";".join(filters), "-map", "[a]", "-c:a", "aac", "-b:a", "160k", out]
    subprocess.run(cmd, check=True)
    return out


# ---------------------------------------------------------------- main
def render(story_path, silent=False):
    story = json.load(open(story_path))
    sid = story["id"]
    lines = story["lines"]
    os.makedirs(OUT_DIR, exist_ok=True)
    tmp = os.path.join(OUT_DIR, "_tmp_" + sid)
    os.makedirs(tmp, exist_ok=True)

    wavs, durations = [], []
    for i, ln in enumerate(lines):
        if silent:
            durations.append(estimate_duration(ln["text"]))
        else:
            wp = os.path.join(tmp, f"line{i:02d}.wav")
            durations.append(voice_for_line(ln["text"], wp))
            wavs.append(wp)
    segs, speech_end = build_timeline(lines, durations)
    end_len = 2.5
    total = speech_end + end_len
    audio = build_audio(sid, lines, wavs, segs, total, silent)

    rng = np.random.default_rng(story.get("seed", 7))
    code = story.get("file_code", sid.upper())
    out = os.path.join(OUT_DIR, sid + ".mp4")
    n_frames = int(total * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", audio,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
           "-c:a", "copy", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n_frames):
        t = i / FPS
        if t >= speech_end:
            fr = end_card(i, n_frames)
            fr = scanlines(noise(fr, 0.08, rng))
        else:
            fr = frame_at(t, segs, speech_end, code, rng)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()
    if p.returncode != 0:
        raise SystemExit("ffmpeg failed")
    print(f"OK {out}  ({total:.1f}s, {n_frames} frames)")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("story", help="path to story .json or 'all'")
    ap.add_argument("--silent", action="store_true", help="skip the voice (quick look-test)")
    args = ap.parse_args()
    if args.story == "all":
        paths = sorted(glob.glob(os.path.join(ROOT, "channels", "*", "stories", "*.json")))
    else:
        paths = [args.story]
    for sp in paths:
        render(sp, silent=args.silent)
