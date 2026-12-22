"""Sounds made from numbers, not bought: a deep skin drum on a slow walk and a shell horn far up a mountain.   python3 tools/horror/synth.py"""
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
OUT = Path(__file__).resolve().parents[2] / "assets/horror/sfx"


def room(x, secs, bright, wet, seed=1):
    """A valley: the sound comes back from the mountain, darker each time."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    out = []
    for k in range(2):
        h = r.normal(size=n) * np.exp(-t * 6.2 / secs)
        h = lfilter([1 - np.exp(-2 * np.pi * bright / SR)], [1, -np.exp(-2 * np.pi * bright / SR)], h)
        h[: int(0.018 * SR)] = 0
        for d, g in ((0.21 + 0.02 * k, 0.9), (0.47 - 0.03 * k, 0.55)):
            i = int(d * SR)
            h[i:i + 400] += g * np.hanning(400) * 0.25
        h /= np.sqrt((h ** 2).sum())
        w = fftconvolve(x, h)
        out.append(w * wet)
    L = np.stack(out, 1)
    L[: len(x)] += x[:, None] * (1 - 0.5 * wet)
    return L


def hit(force, seed):
    r = np.random.default_rng(seed)
    t = np.arange(int(SR * 1.5)) / SR
    f = 58 * (1 + 0.55 * np.exp(-t * 34)) * (1 + 0.01 * r.normal())
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 4.6) + 0.42 * np.sin(1.59 * ph + 0.4) * np.exp(-t * 9) + 0.22 * np.sin(2.14 * ph + 1) * np.exp(-t * 13) + 0.10 * np.sin(2.65 * ph) * np.exp(-t * 17)
    skin = sosfilt(butter(2, (260, 1500), "band", fs=SR, output="sos"), r.normal(size=len(t))) * np.exp(-t * 60)
    a = np.minimum(1, t / 0.0025)
    return force * a * (x + 0.55 * force * skin)


def drums(secs=12.0, step=1.10, near=True):
    """Two low beats to a pace, like a slow heart: DOOM ... doom, DOOM ... doom."""
    x = np.zeros(int(SR * (secs + 2)))
    k = 0
    t = 0.05
    while t < secs:
        for d, g in ((0.0, 1.0), (0.36, 0.50)):
            h = hit(g * (1 + 0.05 * np.sin(k * 2.3)), 10 + k)
            i = int((t + d + 0.004 * np.sin(k * 5.1)) * SR)
            e = min(len(x), i + len(h))
            x[i:e] += h[: e - i]
            k += 1
        t += step
    x = np.tanh(x * 1.2) / 1.2
    y = room(x, 1.6 if near else 3.4, 1500 if near else 420, 0.22 if near else 0.85)
    return y[: int(SR * secs)]


def conch(secs=4.2, f0=233.0):
    """A big shell: breath first, then one round note that opens and falls away."""
    r = np.random.default_rng(3)
    n = int(SR * secs)
    t = np.arange(n) / SR
    env = np.clip(t / 0.38, 0, 1) ** 1.6 * np.clip((secs - 0.25 - t) / 0.9, 0, 1) ** 1.2 * (0.86 + 0.14 * np.sin(np.pi * t / secs))
    wob = np.cumsum(r.normal(size=n)) / SR ** 0.5
    wob -= np.linspace(0, wob[-1], n)
    f = f0 * (1 - 0.055 * np.exp(-t * 7) - 0.030 * np.clip((t - secs + 1.1) / 1.1, 0, 1) ** 2 + 0.0035 * np.sin(2 * np.pi * 4.6 * t) * np.clip(t - 0.9, 0, 1) + 0.0022 * wob)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.zeros(n)
    for k in range(1, 15):
        x += np.sin(k * ph + 0.7 * k) * (1 / k ** 1.05) * np.clip(env, 1e-4, 1) ** (1 + 0.42 * (k - 1)) * (1.25 if k in (2, 3) else 1.0)
    br = sosfilt(butter(2, (500, 2600), "band", fs=SR, output="sos"), r.normal(size=n)) * (0.10 * env + 0.20 * np.exp(-((t - 0.10) / 0.10) ** 2))
    buzz = 1 + 0.10 * lfilter([0.02], [1, -0.98], r.normal(size=n)) * 6
    x = np.tanh(1.3 * (x * env * buzz * 0.55 + br))
    x = sosfilt(butter(1, 2600, "low", fs=SR, output="sos"), x)
    return room(np.concatenate([x, np.zeros(int(SR * 2.6))]), 3.0, 900, 0.70, 5)[: int(SR * (secs + 2.4))]


def save(name, y, peak):
    y = y / np.abs(y).max() * peak
    n = int(0.02 * SR)
    y[-n:] *= np.linspace(1, 0, n)[:, None]
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        wavfile.write(f.name, SR, (y * 32767).astype(np.int16))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f.name, "-b:a", "160k", str(OUT / f"{name}.mp3")], check=True)
    print(name, round(len(y) / SR, 2), "s", "rms", round(20 * np.log10(np.sqrt((y ** 2).mean())), 1))


if __name__ == "__main__":
    save("pahu_far", drums(13.2, 1.10, False), 0.80)
    save("pahu_near", drums(13.2, 1.10, True), 0.90)
    save("conch", conch(), 0.80)
