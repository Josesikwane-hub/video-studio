#!/usr/bin/env python3
"""Glitch_Scenes renderer: story JSON -> vertical 1080x1920 MP4
(animated pixel-art scenes + typewriter text + glitch effects + voice + procedural music).

Usage:
    python render/render.py channels/glitch_scenes/stories/001_save_file.json
    python render/render.py all
    python render/render.py <story.json> --silent       # no voice (quick look-test)
    python render/render.py <story.json> --fake-voice   # beeps instead of voice (tests the audio mix)

Needs: ffmpeg, Pillow, numpy. Voice needs piper-tts + a downloaded voice (see workflow).
"""
import argparse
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
import music  # noqa: E402
import scenes  # noqa: E402
import monsters  # noqa: E402,F401  (registers the monster scenes)

W, H, FPS = 1080, 1920, 24
ROOT = os.path.dirname(HERE)
CONFIG = json.load(open(os.path.join(ROOT, "config.json")))
OUT_DIR = os.path.join(ROOT, "output")
TEXT_CY = int(H * 0.76)   # text sits in the lower part, artwork above it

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
VOICE_SR = 22050
_kpipe = {}


def kokoro_line(text, wav_path):
    """Kokoro-82M (Apache-2.0) narration. Used when GLITCH_VOICE=kokoro."""
    import soundfile as sf
    if "p" not in _kpipe:
        from kokoro import KPipeline
        _kpipe["p"] = KPipeline(lang_code="b")
    chunks = [np.asarray(a, dtype=np.float32) for _, _, a in
              _kpipe["p"](text, voice=CONFIG.get("kokoro_voice", "bm_george"), speed=CONFIG.get("kokoro_speed", 0.88))]
    audio = np.concatenate(chunks + [np.zeros(int(0.2 * 24000), dtype=np.float32)])
    sf.write(wav_path, audio, 24000)
    return len(audio) / 24000.0


def voice_for_line(text, wav_path):
    """Make a wav with Piper (or Kokoro when GLITCH_VOICE=kokoro). Returns duration in seconds."""
    if os.environ.get("GLITCH_VOICE") == "kokoro":
        global VOICE_SR
        VOICE_SR = 24000
        return kokoro_line(text, wav_path)
    voice = CONFIG["voice_model"]
    cmd = [sys.executable, "-m", "piper", "--model", voice, "--output_file", wav_path,
           "--length_scale", str(CONFIG.get("length_scale", 1.15)),
           "--sentence_silence", "0.25"]
    subprocess.run(cmd, input=text.encode(), check=True)
    return wav_duration(wav_path)


def fake_voice_for_line(text, wav_path):
    """Test-only: a gated tone, same length a real voice would roughly have."""
    dur = estimate_duration(text)
    sr = 22050
    t = np.arange(int(dur * sr)) / sr
    sig = 0.3 * np.sin(2 * np.pi * 180 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 4 * t))
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((sig * 32767).astype(np.int16).tobytes())
    return dur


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
    """RGBA layer with the typewriter text, centred in the lower part of the screen."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    full_lines = wrap(text, FONT_BIG, W - 140, d)
    remaining = shown_chars
    line_h = 112
    y = TEXT_CY - (len(full_lines) * line_h) // 2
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
    if int(t * 2) % 2 == 0:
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


def text_band_mask():
    """Darkens the lower area so the text is always readable over the artwork."""
    m = np.ones((H, 1, 1), dtype=np.float32)
    a, b, ramp = TEXT_CY - 330, TEXT_CY + 300, 90
    for y in range(max(0, a - ramp), min(H, b + ramp)):
        if y < a:
            k = (y - (a - ramp)) / ramp
        elif y > b:
            k = 1 - (y - b) / ramp
        else:
            k = 1.0
        m[y] = 1 - 0.62 * k
    return np.broadcast_to(m, (H, W, 1))


VIG = vignette_mask()
BAND = text_band_mask()


# ---------------------------------------------------------------- timeline
def build_timeline(lines, durations):
    segs, t = [], 0.8  # short intro before the first line
    for i, (ln, dur) in enumerate(zip(lines, durations)):
        pause = ln.get("pause", 0.7)
        segs.append(dict(start=t, speak_end=t + dur, end=t + dur + pause,
                         text=ln["text"],
                         danger=ln.get("danger", i / max(1, len(lines) - 1)),
                         scene=ln.get("scene", "static"),
                         monster=ln.get("scene", "static") in monsters.MONSTER_SCENES,
                         scene_text=ln.get("scene_text", "")))
        t += dur + pause
    return segs, t


def draw_scene(seg, t, rng, danger):
    prog = min(1.0, max(0.0, (t - seg["start"]) / max(0.1, seg["end"] - seg["start"])))
    arr = scenes.render_scene(seg["scene"], t, prog, danger, rng, seg["scene_text"])
    age = max(0.0, t - seg["start"])
    z = 1.0 + 0.10 * prog                       # slow push-in on every scene
    if seg.get("monster"):                      # jump-scare: sudden zoom that settles
        z += 0.28 * max(0.0, 1 - age / 0.45)
        arr = np.clip(arr * (1 + 1.2 * max(0.0, 1 - age / 0.12)), 0, 255)
    cw, ch = int(scenes.CW / z), int(scenes.CH / z)
    x0, y0 = (scenes.CW - cw) // 2, (scenes.CH - ch) // 2
    img = Image.fromarray(arr[y0:y0 + ch, x0:x0 + cw].astype(np.uint8)).resize((W, H), Image.NEAREST)
    return np.asarray(img, dtype=np.float32)


def frame_at(t, segs, total, code, rng):
    seg = next((s for s in segs if s["start"] <= t < s["end"]), None)
    scene_seg = seg or (segs[0] if t < segs[0]["start"] else segs[-1])
    danger = seg["danger"] if seg else (segs[-1]["danger"] if t >= total else 0.0)

    base = draw_scene(scene_seg, t, rng, danger)
    frame = np.clip(base * 1.3 * VIG * BAND, 0, 255).astype(np.uint8)

    if seg:
        dur = max(0.1, seg["speak_end"] - seg["start"])
        prog = min(1.0, (t - seg["start"]) / (dur * 0.9))
        shown = int(len(seg["text"]) * prog)
        frame = blend(frame, make_text_layer(seg["text"], shown, danger))

    fresh = bool(seg) and (t - seg["start"]) < (0.40 if seg.get("monster") else 0.14)   # glitch jolt on scene change
    burst = fresh or rng.random() < (0.04 + 0.22 * danger)
    shift = int(4 + 26 * danger) if burst else int(2 + 6 * danger)
    frame = rgb_split(frame, shift)
    if burst:
        frame = tear(frame, rng, bands=int(2 + 8 * danger) + (4 if fresh else 0),
                     max_shift=int(30 + 120 * danger))
    if rng.random() < 0.02 + 0.05 * danger:  # flicker
        frame = (frame.astype(np.float32) * rng.uniform(0.3, 0.7)).astype(np.uint8)
    frame = noise(frame, 0.08 + 0.18 * danger + (0.25 if burst else 0), rng)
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
def build_audio(story_id, wavs, segs, total, silent, seed):
    """Finished audio: voice (pitch-dropped) + procedural music + faint static."""
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, story_id + ".wav")
    inputs, filters = [], []
    k = 0
    voice_label = None
    if not silent:
        labels = []
        for i, (seg, wav) in enumerate(zip(segs, wavs)):
            inputs += ["-i", wav]
            delay = int(seg["start"] * 1000)
            pitch = CONFIG.get("pitch", 0.93)
            f = (f"[{k}:a]aresample={VOICE_SR},asetrate={VOICE_SR}*{pitch},aresample=44100,atempo={1/pitch:.4f},"
                 f"adelay={delay}|{delay}")
            if seg["danger"] > 0.55:
                f += ",aecho=0.8:0.6:40|90:0.35|0.25"
            f += f"[v{i}]"
            filters.append(f)
            labels.append(f"[v{i}]")
            k += 1
        filters.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0,"
                       "aformat=sample_rates=44100:channel_layouts=stereo,asetpts=N/SR/TB[voice]")
        voice_label = "[voice]"

    mix_in = []
    if CONFIG.get("music", True):
        mp = os.path.join(OUT_DIR, "_music_" + story_id + ".wav")
        music.synth_music(total, segs, seed, mp, level=CONFIG.get("music_level", 0.55))
        inputs += ["-i", mp]
        mix_in.append(f"[{k}:a]")
        k += 1
    inputs += ["-f", "lavfi", "-t", str(total), "-i", "anoisesrc=color=brown:amplitude=0.05:sample_rate=44100"]
    filters.append(f"[{k}:a]volume=0.5,aformat=sample_rates=44100:channel_layouts=stereo[stat]")
    mix_in.append("[stat]")
    if voice_label:
        mix_in.insert(0, voice_label)
    filters.append("".join(mix_in) + f"amix=inputs={len(mix_in)}:normalize=0:duration=longest,"
                   f"apad=whole_dur={total},atrim=0:{total},alimiter=limit=0.89[a]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inputs + [
        "-filter_complex", ";".join(filters), "-map", "[a]", "-c:a", "pcm_s16le", out]
    subprocess.run(cmd, check=True)
    return out


# ---------------------------------------------------------------- main
def render(story_path, silent=False, fake_voice=False):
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
            fn = fake_voice_for_line if fake_voice else voice_for_line
            durations.append(fn(ln["text"], wp))
            wavs.append(wp)
    segs, speech_end = build_timeline(lines, durations)
    total = speech_end + 2.5
    seed = story.get("seed", 7)
    audio = build_audio(sid, wavs, segs, total, silent, seed)

    rng = np.random.default_rng(seed)
    code = story.get("file_code", sid.upper())
    out = os.path.join(OUT_DIR, sid + ".mp4")
    n_frames = int(total * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", audio,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-maxrate", "3500k", "-bufsize", "7000k", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n_frames):
        t = i / FPS
        if t >= speech_end:
            fr = scanlines(noise(end_card(i, n_frames), 0.08, rng))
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
    ap.add_argument("--fake-voice", action="store_true", help="beeps instead of the voice (tests the mix)")
    args = ap.parse_args()
    if args.story == "all":
        paths = sorted(glob.glob(os.path.join(ROOT, "channels", "glitch_scenes", "stories", "*.json")))
    else:
        paths = [args.story]
    for sp in paths:
        render(sp, silent=args.silent, fake_voice=args.fake_voice)
