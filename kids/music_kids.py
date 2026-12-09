"""Cheerful original toddler music, generated from maths (marimba-like plucks, bouncy bass, shaker).
calm=True gives a slow lullaby for bedtime stories. Ducks under the narrator's voice."""
import wave

import numpy as np

SR = 44100
SCALE = np.array([1, 9 / 8, 5 / 4, 3 / 2, 5 / 3])          # major pentatonic
PROG = [(130.81, (1, 1.2599, 1.4983)), (110.0, (1, 1.1892, 1.4983)), (87.31, (1, 1.2599, 1.4983)), (98.0, (1, 1.2599, 1.4983))]


def _smooth(x, k):
    cs = np.cumsum(np.insert(x, 0, 0.0))
    out = (cs[k:] - cs[:-k]) / k
    return np.concatenate([np.full(k - 1, out[0]), out])


def synth_music(total, segs, seed, out_path, level=0.5, calm=False):
    rng = np.random.default_rng(seed)
    n = int(total * SR)
    out = np.zeros(n)
    bpm = 70 if calm else 108
    beat = 60.0 / bpm

    def pluck(f, start, dur, amp, decay):
        i0 = int(start * SR)
        if i0 >= n:
            return
        m = min(int(dur * SR), n - i0)
        tt = np.arange(m) / SR
        env = np.exp(-tt / decay) * np.minimum(1, tt / 0.004)
        w = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt) * np.exp(-tt / (decay * 0.5)) + 0.1 * np.sin(6 * np.pi * f * tt)
        out[i0:i0 + m] += w * env * amp

    pent = [261.63 * o * r for o in (1, 2) for r in SCALE]
    pos = 4
    for bar in range(int(total / (4 * beat)) + 2):
        root, tri = PROG[bar % 4]
        t0 = bar * 4 * beat
        for b in (0, 2):                                                     # bouncy bass
            pluck(root, t0 + b * beat, beat * 1.5, 0.5 if not calm else 0.35, 0.5)
        step = beat if calm else beat / 2
        for i in range(8 if not calm else 4):                                # arpeggio
            f = root * 2 * tri[(0, 1, 2, 1)[i % 4]]
            pluck(f, t0 + i * step, step * 2, 0.17, 0.3 if not calm else 0.7)
        for i in range(4):                                                   # melody
            if rng.random() < (0.35 if calm else 0.2):
                continue
            pos = int(np.clip(pos + rng.choice([-2, -1, 0, 1, 2]), 0, 9))
            pluck(pent[pos] * 2, t0 + i * beat + (0 if rng.random() < 0.7 else beat / 2), beat * 2, 0.2, 0.5 if not calm else 0.9)
        if not calm:
            for i in range(8):                                               # soft shaker
                s0 = int((t0 + i * beat / 2 + beat / 4) * SR)
                m = int(0.03 * SR)
                if s0 + m < n:
                    out[s0:s0 + m] += rng.uniform(-1, 1, m) * np.linspace(1, 0, m) * 0.05

    mask = np.zeros(n)
    for s in segs:
        a = max(0, int((s["start"] - 0.1) * SR))
        b = min(n, int((s["speak_end"] + 0.2) * SR))
        mask[a:b] = 1.0
    out *= 1 - 0.55 * _smooth(mask, int(0.25 * SR))
    t = np.arange(n) / SR
    out *= np.minimum(1, t / 1.0) * np.minimum(1, (total - t) / 1.5)
    out = out / (np.max(np.abs(out)) + 1e-9) * level
    st = np.stack([out, np.roll(out, 500)], axis=1)
    with wave.open(out_path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())
    return out_path
