"""Music and effects of a pause-game episode, all made from numbers.   python3 tools/pause/sound.py three"""
import importlib.util
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100
ROOT = Path(__file__).resolve().parents[2]
R = np.random.default_rng(5)
tt = lambda d: np.arange(int(SR * d)) / SR    # noqa: E731
flt = lambda x, f, kind="low", k=2: sosfilt(butter(k, f, kind, fs=SR, output="sos"), x)    # noqa: E731


def saw(f, d, n=9):
    t = tt(d)
    return sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, n) if f * k < 9000)


def env(d, a=0.004, r=0.12, s=6.0):
    t = tt(d)
    return np.minimum(1, t / a) * np.exp(-t * s) * np.clip((d - t) / r, 0, 1)


def kick():
    t = tt(0.32)
    return np.sin(2 * np.pi * np.cumsum(46 + 120 * np.exp(-t * 32)) / SR) * np.exp(-t * 9) + 0.25 * np.exp(-t * 300)


def clap():
    t = tt(0.22)
    x = flt(R.normal(size=len(t)), (900, 5200), "band")
    return x * (np.exp(-t * 26) + 0.7 * np.exp(-np.abs(t - 0.012) * 260) + 0.6 * np.exp(-np.abs(t - 0.024) * 260))


def hat(o=False):
    t = tt(0.16 if o else 0.05)
    return flt(R.normal(size=len(t)), 7000, "high") * np.exp(-t * (22 if o else 80))


def pluck(f, d=0.34):
    t = tt(d)
    x = saw(f, d, 12) * np.exp(-t * 9) * 0.6 + np.sign(np.sin(2 * np.pi * f * 2 * t)) * 0.16 * np.exp(-t * 16)
    return flt(x, 3600) * env(d, 0.003, 0.05, 2)


def bass(f, d):
    t = tt(d)
    return flt(saw(f, d, 14) + 0.8 * np.sin(2 * np.pi * f * t), 520) * np.minimum(1, t / 0.005) * np.clip((d - t) / 0.02, 0, 1)


def noise(d, f0, f1, shape):
    """A band of noise that moves from f0 to f1."""
    n = int(SR * d)
    x, o, m = R.normal(size=n), np.zeros(n), 24
    e = np.linspace(0, n, m + 1).astype(int)
    for k in range(m):
        f = f0 * (f1 / f0) ** (k / (m - 1))
        y = flt(x, (f * 0.7, min(f * 1.4, 20000)), "band")
        w = np.clip(1 - np.abs(np.arange(n) - (e[k] + e[k + 1]) / 2) / (n / m), 0, 1)
        o += y * w
    return o * shape(np.arange(n) / n)


def mel(f, d=0.5, s=7.0):                                       # a clean bell
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * 2.01 * f * t) + 0.18 * np.sin(2 * np.pi * 3.9 * f * t) * np.exp(-t * 14)) * np.exp(-t * s) * np.minimum(1, t / 0.003) * np.clip((d - t) / 0.05, 0, 1)


def main(slug):
    s = importlib.util.spec_from_file_location("ep", Path(__file__).parent / f"eps/{slug}.py")
    ep = importlib.util.module_from_spec(s)
    s.loader.exec_module(ep)
    A, B, C, D, END = ep.A, ep.B, ep.C, ep.D, ep.END
    n = int(SR * END)
    mus, fx = np.zeros((n, 2)), np.zeros((n, 2))

    def put(b, at, x, g=1.0, pan=0.0, wrap=False):
        i = int(at * SR)
        x = np.stack([x * g * (1 - max(0, pan)), x * g * (1 + min(0, pan))], 1)
        if i < 0 or i >= n:
            return
        k = min(len(x), n - i)
        b[i:i + k] += x[:k]
        if wrap and k < len(x):
            b[:len(x) - k] += x[k:]
    # ---- music: 64 beats that end where they begin
    bt = END / 64
    m2 = lambda k: 440 * 2 ** ((k - 69) / 12)    # noqa: E731
    ch = [(45, (57, 60, 64, 69)), (41, (57, 60, 65, 69)), (48, (55, 60, 64, 67)), (43, (55, 59, 62, 67))]    # Am F C G
    arp = (0, 2, 3, 1, 2, 3, 0, 3)
    for b in range(64):
        r, c = ch[(b // 4) % 4]
        a = b * bt
        put(mus, a, kick(), 0.85, wrap=True)
        if b % 2:
            put(mus, a, clap(), 0.30, wrap=True)
        for q in range(4):
            put(mus, a + q * bt / 4, hat(q == 2), 0.10 if q != 2 else 0.13, 0.25, wrap=True)
        for q, g in ((0.5, 1.0), (0.75, 0.7)):
            put(mus, a + q * bt, bass(m2(r - 12 if r > 45 else r), bt * 0.24), 0.36, wrap=True)
        put(mus, a, bass(m2(r - 12 if r > 45 else r), bt * 0.40), 0.30, wrap=True)
        for q in range(2):
            put(mus, a + q * bt / 2, pluck(m2(c[arp[(2 * b + q) % 8]] + 12)), 0.20, -0.3 if q else 0.3, wrap=True)
    hooky = {0: 76, 1.5: 74, 3: 72, 4: 72, 5.5: 74, 7: 69, 8: 79, 9.5: 76, 11: 74, 12: 74, 13.5: 71, 15: 74}
    for k in range(4):
        for b, p in hooky.items():
            put(mus, (16 * k + b) * bt, pluck(m2(p), 0.45), 0.30, 0.0, wrap=True)
    # under the questions the music goes behind a door; at the flash and in the fall it stops
    lo = np.stack([flt(mus[:, k], 260, "low", 3) for k in (0, 1)], 1)
    t = np.arange(n) / SR
    w = np.zeros(n)
    for a, b in ((A["watch"], A["go"]), (B["flash"][0] - 0.35, B["ask"][1]), (C["ask"][0], C["ask"][1])):
        w = np.maximum(w, np.clip((t - a) / 0.12, 0, 1) * np.clip((b - t) / 0.03, 0, 1))
    v = np.ones(n)
    for a, b in ((A["flash"][0] - 0.02, A["flash"][1]), (B["flash"][0] - 0.02, B["flash"][1]), (B["fall"], B["rw"][1])):
        v *= 1 - np.clip((t - a) / 0.02, 0, 1) * np.clip((b - t) / 0.02, 0, 1)
    mus = (mus * (1 - w)[:, None] + 1.5 * lo * w[:, None]) * v[:, None]
    # ---- your feet
    ph = ep.phases()
    for i in range(1, ep.N):
        r = ep.runner(i / ep.FPS)
        if int(ph[i] / math.pi) != int(ph[i - 1] / math.pi) and r["v"] > 0.3 and not r["air"] and not B["rw"][0] <= i / ep.FPS < B["rw"][1]:
            x = flt(R.normal(size=int(SR * 0.07)), (180, 1500 if r["room"] != "3" else 3200), "band") * np.exp(-tt(0.07)[:int(SR * 0.07)] * 60)
            put(fx, i / ep.FPS, x, 0.34 * r["v"], 0.2 if int(ph[i] / math.pi) % 2 else -0.2)
        p = ep.runner((i - 1) / ep.FPS)
        if p["air"] and not r["air"] and not r.get("fall"):     # landing
            x = np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-tt(0.16) * 40)) / SR) * np.exp(-tt(0.16) * 22)
            put(fx, i / ep.FPS, x, 0.55)
            if r["room"] == "2":
                put(fx, i / ep.FPS, mel(m2(76 + 3 * min(4, int((r["y"] - 5.5) / 1.78))), 0.4), 0.26)
        if r["air"] and not p["air"]:
            put(fx, i / ep.FPS, noise(0.28, 500, 1500, lambda u: np.sin(np.pi * u) ** 2), 0.16)
    # ---- things that happen
    for k, a in enumerate((1.75, 2.15)):                        # plaza, wall
        x = np.sin(2 * np.pi * np.cumsum(48 + 70 * np.exp(-tt(0.5) * 14)) / SR) * np.exp(-tt(0.5) * 8) + 0.3 * flt(R.normal(size=int(SR * 0.5)), 900) * np.exp(-tt(0.5) * 18)
        put(fx, a, x, 0.75)
    for a in (0.0, 0.75, 3.02, 9.25, C["t0"] + 0.25, D["t0"] + 0.25, 28.52):    # a word appears
        put(fx, a, noise(0.12, 900, 3000, lambda u: (1 - u) ** 2), 0.20), put(fx, a, mel(880, 0.12, 30), 0.12)
    for a, b in ((A["flash"]), (B["flash"])):                   # the flash: a bright chord, cut off
        x = sum(mel(m2(p), b - a, 1.5) for p in (76, 81, 85, 88))
        put(fx, a, x * np.clip((b - a - tt(b - a)) / 0.01, 0, 1), 0.20), put(fx, b, noise(0.10, 5000, 700, lambda u: 1 - u), 0.25)
    for a, b in (A["ask"], B["ask"], C["ask"]):                 # the clock, faster towards the end
        x = a
        k = 0
        while x < b - 0.05:
            put(fx, x, mel(1250 if k % 2 else 1650, 0.07, 55), 0.42)
            left = (b - x) / (b - a)
            x += 0.5 if left > 0.5 else 0.25 if left > 0.2 else 0.125
            k += 1
        put(fx, b, mel(520, 0.35, 9) + 0.6 * mel(780, 0.35, 9), 0.30)
    put(fx, A["go"] + 0.05, noise(0.9, 900, 90, lambda u: (1 - u) ** 1.2), 0.45)     # two floors let go
    for a in (A["go"] + 0.1, B["rw"][1], C["ask"][1] + 0.1):    # right
        for k, p in enumerate((72, 76, 79, 84)):
            put(fx, a + 0.06 * k, mel(m2(p), 0.4), 0.24)
    for o in (A["out"], B["out"], C["out"]):                     # through a door
        put(fx, o - 0.35, noise(0.75, 300, 3800, lambda u: np.sin(np.pi * u) ** 1.5), 0.42)
    x = sum(np.sin(2 * np.pi * f * tt(0.7)) * np.exp(-tt(0.7) * d) for f, d in ((1870, 12), (2740, 15), (3910, 20), (5230, 26))) + 1.4 * flt(R.normal(size=int(SR * 0.7)), 2500, "high") * np.exp(-tt(0.7) * 14)
    put(fx, B["fall"] - 0.02, x, 0.30), put(fx, B["fall"] - 0.28, flt(R.normal(size=int(SR * 0.2)), (1500, 5000), "band") * np.exp(-tt(0.2) * 20), 0.22)
    put(fx, B["fall"], noise(0.82, 2200, 260, lambda u: u ** 0.5 * np.clip((1 - u) * 12, 0, 1)), 0.50)
    a, b = B["rw"]                                              # the last two seconds, backwards and fast
    q = (mus + fx)[int(B["back"] * SR):int(a * SR)][::-1]
    u = np.linspace(0, len(q) - 1, int((b - a) * SR))
    q = np.stack([np.interp(u, np.arange(len(q)), q[:, k]) for k in (0, 1)], 1)
    fx[int(a * SR):int(a * SR) + len(q)] += 0.6 * q
    put(fx, a, sum(np.sin(2 * np.pi * np.cumsum(np.linspace(300 * k, 1500 * k, int((b - a) * SR))) / SR) for k in (1, 1.5)) * np.sin(np.pi * np.linspace(0, 1, int((b - a) * SR))) ** 0.5, 0.10)
    for k in range(2):                                          # behind the wrong doors
        put(fx, C["ask"][1] + 0.10 + 0.07 * k, flt(saw(62 - 6 * k, 0.8, 30) * (1 + 0.6 * np.sin(2 * np.pi * 27 * tt(0.8))), 900) * env(0.8, 0.03, 0.3, 2.5), 0.24, 0.4 - 0.2 * k)
    put(fx, 28.10, np.sin(2 * np.pi * np.cumsum(320 + 900 * (tt(0.35) / 0.35) ** 1.5) / SR) * np.sin(np.pi * tt(0.35) / 0.35) ** 0.7, 0.26)    # hop
    o = 0.50 * mus + 0.95 * fx
    o = np.tanh(o * 1.25)
    o *= 0.92 / np.abs(o).max()
    dst = ROOT / f"assets/pause/{slug}.mp3"
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        wavfile.write(f.name, SR, (o * 32767).astype(np.int16))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f.name, "-af", "loudnorm=I=-15:TP=-1.2:LRA=11", "-ar", "44100", "-b:a", "192k", str(dst)], check=True)
    print(dst)


if __name__ == "__main__":
    main(sys.argv[1])
