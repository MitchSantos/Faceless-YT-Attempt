"""Placeholder background music, synthesised in code (no samples, no licence questions).

A bright 112 BPM loop in C major (C G Am F) whose arrangement follows the clip's beats: sparse intro, full groove
for the rush, brighter at the fix, thinned out and tense for weak Wi-Fi, full again on the cable, outro.

  python -m tools.explainer.music OUT.wav [--end 40]
"""
from __future__ import annotations

import argparse
import wave

import numpy as np

SR = 44100
BPM = 112
BEAT = 60 / BPM
CHORDS = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]   # bass, triad (MIDI)
MELODY = [0, 2, 4, 2, 7, 4, 2, 4]          # scale degrees on eighths, per bar (pentatonic-ish)
SCALE = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16]


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def env(n, a=0.003, d=0.25):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)


def pluck(m, dur=0.35, vol=0.22):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t / 0.05) \
        + 0.12 * np.sin(2 * np.pi * f * 9.1 * t) * np.exp(-t / 0.02)
    return s * env(n, 0.002, 0.18) * vol


def bass(m, dur, vol=0.32):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    return s * env(n, 0.005, dur * 0.7) * vol


def pad(notes, dur, vol=0.06):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for m in notes:
        for det in (-0.12, 0.12):
            f = hz(m + det)
            for h in (1, 2, 3):
                s += np.sin(2 * np.pi * f * h * t) / h ** 1.6
    a = np.minimum(t / 0.4, 1) * np.minimum((dur - t) / 0.3, 1)
    return s * np.clip(a, 0, 1) * vol / len(notes)


def kick(vol=0.8):
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    f = 45 + 80 * np.exp(-t / 0.04)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12) * vol


_rng = np.random.default_rng(3)


def noise_hit(dur, decay, vol, hp=True):
    n = int(dur * SR)
    x = _rng.standard_normal(n)
    if hp:
        x = np.diff(x, prepend=0)
    return x * np.exp(-np.arange(n) / SR / decay) * vol


def put(buf, x, t):
    i = int(t * SR)
    j = min(i + len(x), len(buf))
    if i < len(buf):
        buf[i:j] += x[: j - i]


def section(t, cues):
    return [k for k, (a, b) in cues.items() if a <= t < b]


def render(end=40.0, t_rush=5.0, t_fix=11.0, t_wifi=19.0, t_cable=28.0, t_recap=36.0):
    buf = np.zeros(int((end + 1) * SR))
    cues = {"pluck": (0, end - 0.5), "kick": (t_rush, t_wifi), "kick2": (t_cable, end - 1.0),
            "clap": (t_rush + BEAT * 4, t_wifi), "clap2": (t_cable, end - 1.0), "pad": (t_fix, t_wifi),
            "pad2": (t_cable, end), "hat": (0, end - 1.0), "bass": (t_rush, end - 0.6), "tense": (t_wifi, t_cable)}
    bar = BEAT * 4
    nbars = int(end / bar) + 1
    for b in range(nbars):
        t0 = b * bar
        root, triad = CHORDS[b % 4]
        on = section(t0, cues)
        if "pad" in on or "pad2" in on:
            put(buf, pad(triad, bar), t0)
        if "tense" in on:              # weak Wi-Fi: low drone, sparse ticks, no groove
            put(buf, pad([root + 12, root + 19], bar, 0.05), t0)
        for e in range(8):              # eighths
            t = t0 + e * BEAT / 2
            if t >= end:
                break
            on = section(t, cues)
            if "pluck" in on and not ("tense" in on and e % 2):
                deg = MELODY[(e + (b % 2) * 3) % 8]
                note = 72 + SCALE[deg] + (triad[0] - 60 if deg in (0, 7) else 0)
                vol = 0.12 if "tense" in on else (0.2 if t < t_rush else 0.24)
                put(buf, pluck(note, vol=vol), t)
            if "bass" in on and "tense" not in on and e % 2 == 0:
                put(buf, bass(root - 12 + 12, BEAT * 0.9), t)
            if ("kick" in on or "kick2" in on) and e % 2 == 0:
                put(buf, kick(), t)
            if ("clap" in on or "clap2" in on) and e in (2, 6):
                put(buf, noise_hit(0.18, 0.05, 0.22), t)
            if "hat" in on:
                put(buf, noise_hit(0.05, 0.012 if e % 2 else 0.02, 0.05 if "tense" not in on else 0.025), t)
    # a riser into the fix and into the cable
    for tr in (t_fix, t_cable):
        n = int(1.5 * SR)
        k = np.linspace(0, 1, n)
        put(buf, noise_hit(1.5, 10, 1.0) * k ** 3 * 0.035, tr - 1.5)
    buf = buf[: int(end * SR)]
    fade = int(1.2 * SR)
    buf[-fade:] *= np.linspace(1, 0, fade)
    buf = np.tanh(buf * 1.3)
    buf /= np.max(np.abs(buf)) + 1e-9
    return buf * 0.8


def write(path, x):
    st = np.stack([x, np.roll(x, int(0.004 * SR)) * 0.96], 1)   # a touch of width
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--end", type=float, default=40.0)
    a = ap.parse_args()
    write(a.out, render(a.end))
    print(a.out)
