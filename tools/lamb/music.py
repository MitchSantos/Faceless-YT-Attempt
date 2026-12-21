"""Gentle storybook music, synthesised in code (no samples, no licence questions): soft pads + a plucked harp.

Chords follow the story's mood: warm major, a minor turn when the story turns sad, warm again at the end.
    python tools/lamb/music.py OUT.wav --end 61.4 --sad 41.9 --resolve 54.4
"""
from __future__ import annotations

import argparse
import wave

import numpy as np

SR = 44100
BPM = 72
BEAT = 60 / BPM
WARM = [(50, [62, 66, 69]), (47, [62, 66, 71]), (43, [62, 67, 71]), (45, [61, 64, 69])]   # D Bm G A
SAD = [(47, [62, 66, 71]), (40, [64, 67, 71]), (43, [62, 67, 71]), (42, [61, 66, 69])]    # Bm Em G F#m


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def pad(f, n):
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * d * t) for d in (1.0, 1.003, 0.997)) / 3
    x += 0.25 * np.sin(2 * np.pi * f * 2 * t)
    a = np.minimum(t / 1.2, 1) * np.minimum((n / SR - t) / 1.2, 1)
    return x * np.clip(a, 0, 1)


def pluck(f, n):
    """Karplus-Strong string: a soft harp note."""
    p = max(2, int(SR / f))
    buf = np.random.default_rng(int(f)).uniform(-1, 1, p) * 0.5
    out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--end", type=float, required=True)
    ap.add_argument("--sad", type=float, default=1e9)
    ap.add_argument("--resolve", type=float, default=1e9)
    a = ap.parse_args()
    n = int(a.end * SR)
    mix = np.zeros(n + SR * 4)
    bar = 4 * BEAT
    t, k = 0.0, 0
    while t < a.end:
        prog = SAD if a.sad <= t < a.resolve else WARM
        bass, triad = prog[k % 4]
        i0, m = int(t * SR), int(bar * SR)
        for note in triad:
            mix[i0:i0 + m] += 0.06 * pad(hz(note - 12), m)
        mix[i0:i0 + m] += 0.07 * pad(hz(bass - 12), m)
        if t > 1.0:  # harp arpeggio, quieter while the narrator talks most
            for j, note in enumerate([triad[0], triad[1], triad[2], triad[1] + 12, triad[2], triad[1]]):
                s = i0 + int(j * bar / 6 * SR)
                L = int(2.5 * SR)
                mix[s:s + L] += 0.10 * pluck(hz(note), L) * np.exp(-np.arange(L) / SR / 1.1)
        t += bar
        k += 1
    mix = mix[:n]
    fade = int(2.5 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix[: int(0.8 * SR)] *= np.linspace(0, 1, int(0.8 * SR))
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.7
    st = np.stack([mix, np.roll(mix, int(0.012 * SR))], 1)
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    print(a.out)


if __name__ == "__main__":
    main()
