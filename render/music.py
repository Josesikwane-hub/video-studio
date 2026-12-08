"""Procedural dark-ambient music (original, generated from maths, so no copyright claims).

Layers: slow minor pad, deep sub, a heartbeat that speeds up with tension, an eerie high tone
that grows more dissonant, and glitchy noise hits on tense lines. The music dips under the voice.
"""
import wave

import numpy as np

SR = 44100


def _smooth(x, k):
    cs = np.cumsum(np.insert(x, 0, 0.0))
    out = (cs[k:] - cs[:-k]) / k
    pad = np.full(k - 1, out[0])
    return np.concatenate([pad, out])


def synth_music(total, segs, seed, out_path, level=0.55):
    rng = np.random.default_rng(seed)
    n = int(total * SR)
    t = np.arange(n) / SR

    # tension curve over time (0..1) from the story's per-line danger
    ts = [0.0] + [(s["start"] + s["speak_end"]) / 2 for s in segs] + [total]
    ds = [0.1] + [s["danger"] for s in segs] + [segs[-1]["danger"]]
    danger = np.interp(t, ts, ds)

    # ---- pad: Am - F - G - E, 8 s each, cross-faded
    roots = np.array([110.0, 87.31, 98.0, 82.41])
    L = 8.0
    idx = (t // L).astype(int)
    rc, rn = roots[idx % 4], roots[(idx + 1) % 4]
    x = (t % L) / L
    fade = np.clip((x - 0.875) / 0.125, 0, 1)
    cur, nxt = np.cos(fade * np.pi / 2), np.sin(fade * np.pi / 2)
    trem = 1 + 0.3 * np.sin(2 * np.pi * 0.2 * t)

    def tone(r):
        w = 2 * np.pi * t
        return (np.sin(w * r) + 0.6 * np.sin(w * r * 1.1892) + 0.35 * np.sin(w * r * 1.5)
                + 0.45 * np.sin(w * r * 2) + 0.4 * np.sin(w * r * 0.5))
    pad = (cur * tone(rc) + nxt * tone(rn)) * trem
    # dissonant cluster creeps in with tension
    pad += (danger ** 2) * 0.8 * np.sin(2 * np.pi * rc * 2.1189 * t) * cur
    pad *= 0.11

    # ---- heartbeat (lub-dub), speeds up with tension
    bpm = 48 + 62 * danger
    phase = np.cumsum(bpm / 60.0) / SR
    beats = np.nonzero(np.diff(np.floor(phase)) > 0)[0]
    heart = np.zeros(n)
    m = int(0.3 * SR)
    tau = np.arange(m) / SR
    thump = np.sin(2 * np.pi * (62 - 28 * tau / 0.3) * tau) * np.exp(-tau / 0.09)
    for b in beats:
        g = 0.10 + 0.75 * danger[b]
        for off, amp in ((0, 1.0), (int(0.17 * SR), 0.6)):
            s0 = b + off
            e0 = min(n, s0 + m)
            if s0 < n:
                heart[s0:e0] += thump[: e0 - s0] * g * amp
    heart *= 0.9

    # ---- eerie high tone with vibrato, swelling and clashing with tension
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5 * t)
    swell = 0.5 + 0.5 * np.sin(2 * np.pi * t / 11.0)
    eerie = (0.02 + 0.10 * danger ** 2) * swell * np.sin(2 * np.pi * 880 * vib * t)
    eerie += (0.10 * danger ** 3) * np.sin(2 * np.pi * 932.3 * vib * t)

    # ---- glitch hits at the start of tense lines
    hits = np.zeros(n)
    for s in segs:
        if s["danger"] > 0.5:
            s0 = int(s["start"] * SR)
            hl = int(0.14 * SR)
            if s0 + hl < n:
                noise = np.round(rng.uniform(-1, 1, hl) * 3) / 3     # bit-crushed noise
                env = np.linspace(1, 0, hl) ** 2
                hits[s0:s0 + hl] += noise * env * 0.35 * s["danger"]

    music = pad + heart + eerie + hits

    # ---- duck under the voice
    mask = np.zeros(n)
    for s in segs:
        a = max(0, int((s["start"] - 0.15) * SR))
        b = min(n, int((s["speak_end"] + 0.25) * SR))
        mask[a:b] = 1.0
    mask = _smooth(mask, int(0.3 * SR))
    music *= 1 - 0.6 * mask

    # fade in/out, normalise
    env = np.minimum(1, t / 1.5) * np.minimum(1, (total - t) / 1.5)
    music *= env
    music = music / (np.max(np.abs(music)) + 1e-9) * level

    # jump-scare sting when a monster appears (added after ducking so it cuts through the voice)
    for s in segs:
        if s.get("monster"):
            s0 = int(s["start"] * SR)
            m = int(1.4 * SR)
            tt = np.arange(m) / SR
            boom = np.sin(2 * np.pi * (70 - 38 * np.minimum(tt, 1.0)) * tt) * np.exp(-tt / 0.5)
            screech = np.sin(2 * np.pi * (1500 - 1100 * np.minimum(tt / 0.5, 1)) * tt) * np.exp(-tt / 0.18) * 0.35
            crash = rng.uniform(-1, 1, m) * np.exp(-tt / 0.07) * 0.5
            sting = (boom * 0.9 + screech + crash) * 0.38
            e0 = min(len(music), s0 + m)
            if s0 < len(music):
                music[s0:e0] += sting[: e0 - s0]
    music = np.clip(music, -1, 1)
    right = np.roll(music, 700)
    stereo = np.stack([music, right], axis=1)
    pcm = (np.clip(stereo, -1, 1) * 32767).astype(np.int16)
    with wave.open(out_path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out_path
