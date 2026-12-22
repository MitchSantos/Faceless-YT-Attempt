"""The Whistler's whistle, synthesised: seven slow rising notes, the last one held until it sags. A near and a far version.
    python tools/horror/whistle.py    # assets/horror/sfx/whistle_near.mp3, whistle_far.mp3"""
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 44100
OUT = Path(__file__).resolve().parents[2] / "assets/horror/sfx"
r = np.random.default_rng(5)


def tune():
    notes = [523.25, 587.33, 622.25, 698.46, 783.99, 830.61, 987.77]          # C to B on the harmonic minor: a scale that never gets home
    dur = [0.27, 0.25, 0.27, 0.25, 0.28, 0.30, 0.95]
    f, a = [], []
    for k, (n, d) in enumerate(zip(notes, dur)):
        m = int(d * SR)
        u = np.linspace(0, 1, m)
        bend = 1 - 0.035 * np.exp(-u * d * 28)                                 # each note is slid into from below
        if k == 6:
            bend = bend * (1 - 0.055 * np.clip((u - 0.55) / 0.45, 0, 1) ** 2) * (1 + 0.007 * np.sin(2 * np.pi * 5.3 * u * d) * np.clip(u * 3, 0, 1))
        f.append(2 * n * bend)
        e = np.minimum(1, u * d / 0.030) * (1 - 0.35 * np.exp(-(((u - 1) * d) / 0.022) ** 2)) * (0.72 + 0.045 * k)
        if k == 6:
            e = e * np.clip((1 - u) / 0.35, 0, 1) ** 0.7
        a.append(e)
    f, a = np.concatenate(f), np.concatenate(a)
    k = np.ones(900) / 900
    f = np.convolve(np.pad(f, 450, "edge"), k, "same")[450:-450]
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.0016 * np.convolve(r.normal(size=len(f)), np.ones(400) / 20, "same") / 20)) / SR
    tone = np.sin(ph) + 0.055 * np.sin(2 * ph + 0.4) + 0.012 * np.sin(3 * ph)
    n = r.normal(size=len(f))                                                 # air through the lips, following the note
    air = np.convolve(n * np.cos(ph), np.ones(48) / 48, "same") * np.cos(ph) * 2 + 0.10 * n
    return (tone + 0.16 * air) * a


def room(x, secs, dull, wet):
    n = int(secs * SR)
    ir = r.normal(size=n) * np.exp(-np.linspace(0, 6.5, n))
    X = np.fft.rfft(ir)
    fr = np.fft.rfftfreq(n, 1 / SR)
    ir = np.fft.irfft(X / (1 + (fr / dull) ** 4), n)
    y = np.fft.irfft(np.fft.rfft(x, len(x) + n) * np.fft.rfft(ir, len(x) + n), len(x) + n)
    return np.concatenate([x, np.zeros(n)]) * (1 - wet) + y / np.abs(y).max() * np.abs(x).max() * wet


def save(name, x):
    x = x / np.abs(x).max() * 0.8
    w = OUT / f"{name}.wav"
    with wave.open(str(w), "wb") as f:
        f.setnchannels(1), f.setsampwidth(2), f.setframerate(SR)
        f.writeframes((x * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(w), "-b:a", "160k", str(OUT / f"{name}.mp3")], check=True)
    w.unlink()
    print(name, round(len(x) / SR, 2))


if __name__ == "__main__":
    x = tune()
    save("whistle_near", room(x, 0.9, 3500, 0.10))
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    save("whistle_far", room(np.fft.irfft(X / (1 + (fr / 1700) ** 4), len(x)), 2.6, 1500, 0.62))
