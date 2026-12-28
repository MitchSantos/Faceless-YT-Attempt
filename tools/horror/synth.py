"""Sounds made from numbers, not bought: a skin drum, a shell horn, a sliding paper door, a thread ball with a bell in it, a plucked silk string.   python3 tools/horror/synth.py"""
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


def band(x, a, b, k=2):
    return sosfilt(butter(k, (a, b), "band", fs=SR, output="sos"), x)


def inside(x, secs, bright, wet, seed=1):
    """A room with paper walls: many small reflections, soon gone."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    out = []
    for k in range(2):
        r = np.random.default_rng(seed + 50 * k)
        h = lfilter([1 - np.exp(-2 * np.pi * bright / SR)], [1, -np.exp(-2 * np.pi * bright / SR)], r.normal(size=n) * np.exp(-t * 6.2 / secs) * np.clip((t - 0.006) / 0.004, 0, 1))
        out.append(fftconvolve(x, h / np.sqrt((h ** 2).sum()))[: len(x)] * wet + x * (1 - 0.5 * wet))
    return np.stack(out, 1)


def slide_door(secs=0.95, seed=4):
    """A paper door on a worn wooden groove: a dry hiss that rattles a little, then wood on wood."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    v = np.clip(t / 0.08, 0, 1) * np.clip((0.66 - t) / 0.10, 0, 1) * (0.55 + 0.45 * np.sin(np.pi * np.clip(t / 0.66, 0, 1)))
    x = band(r.normal(size=n), 380, 2300) * v * (0.75 + 0.25 * np.sin(2 * np.pi * 23 * t + 3 * np.sin(9 * t))) * 0.5
    x += band(r.normal(size=n), 90, 260) * v * 1.1
    for i in range(16):                                         # the frame ticks over the grain
        a = 0.06 + 0.036 * i + r.uniform(-0.008, 0.008)
        q = np.clip(t - a, 0, None)
        x += (t > a) * 0.13 * r.uniform(0.4, 1) * np.exp(-q * 190) * np.sin(2 * np.pi * r.uniform(620, 1150) * q)
    q = np.clip(t - 0.655, 0, None)
    x += (t > 0.655) * (0.95 * np.exp(-q * 34) * np.sin(2 * np.pi * 168 * q) + 0.45 * np.exp(-q * 60) * np.sin(2 * np.pi * 415 * q) + 0.30 * np.exp(-q * 120) * r.normal(size=n))
    return inside(np.concatenate([x, np.zeros(int(SR * 0.35))]), 0.35, 2600, 0.30, 7)[: int(SR * (secs + 0.35))]


def thread_ball(secs=2.5, seed=9):
    """A child's thread ball on straw mats, a tiny bell somewhere in the middle of it."""
    r = np.random.default_rng(seed)
    n = int(SR * (secs + 0.6))
    t = np.arange(n) / SR
    v = np.clip(1 - t / secs, 0, 1) ** 0.75
    x = band(r.normal(size=n), 120, 700) * v * (0.7 + 0.3 * np.sin(2 * np.pi * 5.5 * t)) * 0.30
    a, ph = 0.03, 0
    while a < secs:                                             # one ring for every half turn
        g = (0.35 + 0.65 * (1 - a / secs)) * r.uniform(0.55, 1.0)
        q = np.clip(t - a, 0, None)
        f = 3350 * (1 + 0.012 * r.normal())
        x += (t > a) * 0.16 * g * (np.exp(-q * 17) * np.sin(2 * np.pi * f * q) + 0.5 * np.exp(-q * 24) * np.sin(2 * np.pi * f * 1.47 * q) + 0.3 * np.exp(-q * 40) * np.sin(2 * np.pi * f * 2.09 * q))
        a += (0.105 + 0.16 * (a / secs) ** 2) * r.uniform(0.85, 1.2)
    return inside(x, 0.5, 4200, 0.35, 11)[:n]


def string(f0, secs, bright=0.55, force=1.0, seed=1, bend=0.0):
    """One silk string over a hollow board, plucked hard; bend: how much it is pressed down after the pluck (half steps)."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = f0 * 2 ** ((bend * np.clip((t - 0.16) / 0.16, 0, 1) + 0.10 * np.exp(-t * 18)) / 12)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.zeros(n)
    for k in range(1, 22):
        if f0 * k > 9000:
            break
        g = np.abs(np.sin(np.pi * k * 0.14)) / k ** (1.25 - 0.45 * bright)
        x += g * np.sin(k * (1 + 0.00012 * k * k) * ph + 0.3 * k) * np.exp(-t * (0.9 + 0.42 * k ** 1.15))
    nail = band(r.normal(size=n), 900, 5200) * np.exp(-t * 210) * 0.5
    wood = np.sin(2 * np.pi * 126 * t) * np.exp(-t * 30) * 0.35
    return force * np.minimum(1, t / 0.0012) * (x + nail + wood)


def koto(notes, secs, seed=1):
    """notes: (second, half steps above the low D, force, bend)."""
    x = np.zeros(int(SR * (secs + 0.1)))
    for k, (a, st, g, b) in enumerate(notes):
        h = string(146.83 * 2 ** (st / 12), min(4.5, secs - a), 0.35 + 0.4 * g, g, seed + k, b)
        i = int(a * SR)
        e = min(len(x), i + len(h))
        x[i:e] += h[: e - i]
    return inside(x, 1.5, 3000, 0.34, 21)[: int(SR * secs)]


def loop(x, fade=1.0):
    """The end runs into the beginning without a seam (equal power)."""
    n = int(SR * fade)
    a, b = np.sqrt(np.linspace(0, 1, n)), np.sqrt(np.linspace(1, 0, n))
    a, b = (a[:, None], b[:, None]) if x.ndim == 2 else (a, b)
    y = x[: len(x) - n].copy()
    y[:n] = x[:n] * a + x[len(x) - n:] * b
    return y


def wide(fn, seeds=(1, 2)):
    return np.stack([fn(np.random.default_rng(q)) for q in seeds], 1)


def cabin_road(secs=13.0):
    """Inside a modern car at speed: tyres on asphalt, air round the glass, an engine far away."""
    n = int(SR * secs)
    t = np.arange(n) / SR

    def one(r):
        w = r.normal(size=n)
        slow = 1 + 0.10 * np.interp(t, np.arange(0, secs + 1), r.normal(size=int(secs) + 1))
        return band(w, 45, 210) * 2.4 * slow + band(w, 210, 700) * 0.42 * slow + band(r.normal(size=n), 900, 3800) * 0.055
    y = wide(one)
    ph = 2 * np.pi * (58 * t + 0.15 * np.sin(2 * np.pi * 0.31 * t))
    y += (0.16 * np.sin(ph) + 0.10 * np.sin(2 * ph + 1) + 0.05 * np.sin(3 * ph))[:, None]
    for a in np.arange(0.35, secs, 1.47):                       # the seams of the road
        for d, g in ((0.0, 1.0), (0.115, 0.7)):
            q = np.clip(t - a - d, 0, None)
            y += ((t > a + d) * 0.22 * g * np.exp(-q * 42) * np.sin(2 * np.pi * 78 * q))[:, None]
    return loop(y)


def truck_rumble(secs=11.0, rpm=760, seed=3):
    """An old V8 that has done too many miles."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    a, k = 0.0, 0
    amp = 1 + 0.22 * r.normal(size=8)
    while a < secs - 0.1:
        i = int(a * SR)
        q = np.arange(int(0.075 * SR)) / SR
        g = amp[k % 8] * r.uniform(0.75, 1.2)
        x[i:i + len(q)] += g * np.exp(-q * 52) * (np.sin(2 * np.pi * 62 * q) + 0.6 * np.sin(2 * np.pi * 118 * q + 1) + 0.35 * r.normal(size=len(q)) * np.exp(-q * 130))
        a += 60 / rpm / 4 * (1 + 0.035 * r.normal())
        k += 1
    x = band(x, 38, 900) + 0.10 * band(r.normal(size=n), 300, 1500) * (0.7 + 0.3 * np.sin(2 * np.pi * 12.6 * t)) + 0.05 * np.sin(2 * np.pi * 1180 * t) * band(r.normal(size=n), 1, 9) * 0.6
    return loop(inside(x, 0.25, 1800, 0.35, 5))


def beam_flash(secs=1.1, seed=2):
    """High beams on, twice: a relay clicks, and the air seems to move."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for a, g in ((0.0, 1.0), (0.17, 0.45), (0.27, 1.0), (0.56, 0.45)):
        q = np.clip(t - a, 0, None)
        on = t >= a
        x += on * g * (0.55 * np.exp(-q * 900) * r.normal(size=n) + 0.35 * np.exp(-q * 240) * np.sin(2 * np.pi * 2350 * q) + 0.20 * np.exp(-q * 130) * np.sin(2 * np.pi * 880 * q))
        if g == 1.0:
            x += on * (0.85 * np.exp(-q * 13) * np.sin(2 * np.pi * (54 * q + 14 * (1 - np.exp(-q * 30)) / 30)) * np.clip(q / 0.004, 0, 1) + 0.10 * band(r.normal(size=n), 500, 2600) * np.exp(-((q - 0.05) / 0.045) ** 2))
    return inside(x, 0.4, 3000, 0.30, 4)


def belt_chime(secs=2.4):
    """Somebody has not buckled up: three soft tones."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for a in (0.0, 0.72, 1.44):
        q = np.clip(t - a, 0, None)
        x += (t >= a) * np.clip(q / 0.004, 0, 1) * np.exp(-q * 5.2) * (np.sin(2 * np.pi * 784 * q) + 0.55 * np.sin(2 * np.pi * 988 * q) + 0.12 * np.sin(2 * np.pi * 1976 * q) * np.exp(-q * 9))
    return inside(x, 0.18, 3800, 0.22, 6)


def car_latch(shut, secs=1.0, seed=5):
    """The door of a modern car. shut=False: the latch lets go, the seal sighs. shut=True: a soft heavy thump."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for a, f, g in (((0.02, 1650, 0.8), (0.055, 980, 1.0), (0.10, 2200, 0.35)) if not shut else ((0.10, 1500, 0.35), (0.125, 900, 0.5))):
        q = np.clip(t - a, 0, None)
        x += (t >= a) * g * (0.5 * np.exp(-q * 160) * np.sin(2 * np.pi * f * q) + 0.35 * np.exp(-q * 420) * r.normal(size=n))
    if shut:
        q = np.clip(t - 0.115, 0, None)
        x += (t >= 0.115) * (1.5 * np.exp(-q * 24) * np.sin(2 * np.pi * 76 * q) + 0.7 * np.exp(-q * 44) * np.sin(2 * np.pi * 143 * q) + 0.25 * np.exp(-q * 70) * band(r.normal(size=n), 200, 900) * 3)
        x += band(r.normal(size=n), 300, 1400) * 0.35 * np.exp(-((t - 0.07) / 0.03) ** 2)
    else:
        x += band(r.normal(size=n), 500, 3200) * 0.30 * np.exp(-((t - 0.24) / 0.10) ** 2) + 0.35 * np.exp(-((t - 0.17) / 0.05) ** 2) * np.sin(2 * np.pi * 105 * t)
        for i in range(7):                                      # the hinge
            a = 0.36 + 0.05 * i
            q = np.clip(t - a, 0, None)
            x += (t >= a) * 0.05 * np.exp(-q * 60) * np.sin(2 * np.pi * (520 + 26 * i) * q)
    return inside(x, 0.35, 2600, 0.30, 8)


def corn_night(secs=13.0):
    """Dry leaves that never quite stop, crickets, a little wind."""
    n = int(SR * secs)
    t = np.arange(n) / SR

    def one(r):
        gust = np.interp(t, np.arange(0, secs + 1.5, 1.5), np.clip(0.55 + 0.35 * r.normal(size=len(np.arange(0, secs + 1.5, 1.5))), 0.15, 1.3))
        tick = np.clip(band(r.normal(size=n), 6, 28, 1) * 6, 0, None)
        y = band(r.normal(size=n), 2200, 7800) * tick * gust * 0.30 + band(r.normal(size=n), 120, 480) * gust * 0.30
        for f, rate, g in ((4180, 2.15, 0.050), (3890, 1.62, 0.035), (4520, 2.71, 0.026)):
            ph = r.uniform(0, 1)
            u = (t * rate * (1 + 0.004 * np.sin(t)) + ph) % 1
            y += g * np.sin(2 * np.pi * f * t) * np.clip(np.sin(2 * np.pi * u * 3 / 0.52), 0, 1) * (u < 0.52)
        return y
    return loop(wide(one))


def floor_it(secs=3.2):
    """The pedal goes down: the engine drops a gear, climbs, changes up."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = np.where(t < 1.75, 62 + 78 * np.clip(t / 1.75, 0, 1) ** 0.8, 96 + 34 * np.clip((t - 1.75) / 1.45, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    r = np.random.default_rng(4)
    e = np.clip(t / 0.25, 0, 1) * (1 - 0.45 * np.exp(-((t - 1.77) / 0.05) ** 2)) * np.clip((secs - t) / 0.7, 0, 1)
    x = (np.sin(ph) + 0.7 * np.sin(2 * ph + 0.6) + 0.5 * np.sin(3 * ph) + 0.35 * np.sin(4.5 * ph) + 0.22 * np.sin(6 * ph + 1)) * 0.35
    x = np.tanh(1.6 * x + 0.18 * band(r.normal(size=n), 120, 900)) * e + band(r.normal(size=n), 400, 2400) * 0.10 * np.clip(t / 2, 0, 1) * e
    return inside(x, 0.25, 1500, 0.35, 9)


def gravel_stop(secs=2.6, seed=6):
    """Tyres leave the asphalt and stop in loose stones."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    v = np.clip(t / 0.15, 0, 1) * np.clip(1 - t / 2.0, 0, 1) ** 0.6
    x = band(r.normal(size=n), 90, 420) * v * 0.7
    k = r.poisson(1.0, size=n // 60) * 1.0
    g = np.zeros(n)
    for i in np.flatnonzero(k):
        j = i * 60
        if r.random() < v[min(n - 1, j)] ** 2:
            q = np.arange(min(500, n - j)) / SR
            g[j:j + len(q)] += r.uniform(0.2, 1) * np.exp(-q * 420) * np.sin(2 * np.pi * r.uniform(1100, 4200) * q)
    return inside(x + 0.55 * g, 0.3, 3200, 0.25, 3)


def ship_bell(secs=5.2):
    """A small bronze bell on a ship: two strokes close together, and two again."""
    n = int(SR * secs)
    x = np.zeros(n)
    r = np.random.default_rng(3)
    for a, g in ((0.03, 1.0), (0.44, 0.86), (1.75, 0.95), (2.17, 0.82)):
        t = np.arange(n - int(a * SR)) / SR
        h = sum(q * np.sin(2 * np.pi * 742 * m * (1 + 0.0009 * w) * t + w) * np.exp(-t * d) for m, q, d, w in ((0.5, 0.35, 0.9, 0), (1.0, 1.0, 1.3, 1), (1.0021, 0.5, 1.3, 2), (1.19, 0.55, 1.7, 3), (1.56, 0.35, 2.6, 4), (2.0, 0.50, 2.9, 5), (2.66, 0.30, 4.6, 6), (3.01, 0.22, 6.0, 7), (4.17, 0.16, 9.0, 8), (5.4, 0.10, 14.0, 9)))
        h += 0.5 * band(r.normal(size=len(t)), 1800, 7000) * np.exp(-t * 160)
        x[int(a * SR):] += g * h * np.minimum(1, t / 0.0012)
    return room(x, 2.6, 1500, 0.42, 5)[:n]


def oar_row(secs=9.68, step=2.42):
    """Four oars in time: the wood groans in its pins, the blades go in, the water runs off."""
    def one(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        x = 0.05 * band(r.normal(size=n), 120, 700) * (1 + 0.3 * np.sin(2 * np.pi * 0.21 * t))
        for k in range(int(secs / step) + 1):
            a = k * step + 0.10
            for j in range(4):                                  # the pins
                o = a + 0.055 * j * (1 + 0.3 * r.random())
                u = (t - o) / 0.62
                w = np.where((u > 0) & (u < 1), np.sin(np.pi * np.clip(u, 0, 1)) ** 1.5, 0)
                f = (92 + 17 * j) * (1 + 0.25 * np.clip(u, 0, 1) + 0.03 * np.sin(t * 60 + j))
                saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
                x += 0.15 * w * band(saw * (0.6 + 0.4 * r.random(n)), 260, 1900)
            u = t - a - 0.06                                      # in goes the blade
            x += 0.55 * band(r.normal(size=n), 260, 1500) * np.where(u > 0, np.exp(-np.clip(u, 0, 9) * 7.0) * np.minimum(1, np.clip(u, 0, 9) / 0.05), 0)
            x += 0.24 * band(r.normal(size=n), 500, 3200) * np.exp(-((t - a - 0.62) / 0.26) ** 2)
            for q in range(9):                                    # drops
                o = a + 1.15 + 1.05 * r.random()
                u = t - o
                f = 900 + 1500 * r.random()
                x += 0.045 * r.random() * np.where(u > 0, np.sin(2 * np.pi * f * np.clip(u, 0, 1) * (1 + 2.0 * np.clip(u, 0, 0.05))) * np.exp(-np.clip(u, 0, 9) * 70), 0)
        return x
    return loop(wide(one))[: int(SR * secs)]


def flag_gale(secs=9.0):
    """A big flag in a wind that is not there: heavy cloth, cracking at its end, and a rope that beats the mast."""
    def one(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        x = 0.10 * band(r.normal(size=n), 90, 420) * (1 + 0.35 * np.sin(2 * np.pi * 0.31 * t))
        a = 0.0
        while a < secs + 0.9:
            u = t - a
            g = 0.5 + 0.5 * r.random()
            w = np.where(u > 0, np.exp(-np.clip(u, 0, 9) * (20 + 14 * r.random())) * np.minimum(1, np.clip(u, 0, 9) / 0.006), 0)
            x += g * w * (0.60 * band(r.normal(size=n), 110, 620) + 0.22 * band(r.normal(size=n), 900, 4200))
            a += 0.29 * (0.75 + 0.5 * r.random())
        for k in range(int(secs / 0.83)):
            u = t - (0.4 + 0.83 * k + 0.12 * r.random())
            x += 0.10 * np.where(u > 0, (np.sin(2 * np.pi * 612 * u) + 0.6 * np.sin(2 * np.pi * 1490 * u)) * np.exp(-np.clip(u, 0, 9) * 26), 0)
        return x
    return loop(wide(one))


def fog_horn(secs=5.5):
    """A big modern ship, far away in fog: one long low note."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    w = np.clip(t / 0.22, 0, 1) * np.clip((2.7 - t) / 0.35, 0, 1)
    x = np.zeros(n)
    for f, g in ((73.4, 1.0), (110.3, 0.7), (147.2, 0.35)):
        for k in range(1, 9):
            x += g / k ** 1.25 * np.sin(2 * np.pi * f * k * t * (1 + 0.0006 * k) + k * f + 0.02 * np.sin(2 * np.pi * 5.1 * t))
    return room(band(np.tanh(0.7 * x) * w, 50, 900), 3.4, 520, 0.80, 8)[:n]


def pencil(secs=1.6):
    """A pencil on paper: quick small strokes."""
    r = np.random.default_rng(12)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x, a = np.zeros(n), 0.04
    while a < secs - 0.12:
        d = 0.045 + 0.075 * r.random()
        u = (t - a) / d
        x += (0.5 + 0.5 * r.random()) * np.where((u > 0) & (u < 1), np.sin(np.pi * np.clip(u, 0, 1)) ** 0.8, 0) * band(r.normal(size=n), 1500 + 700 * r.random(), 5200)
        a += d * 1.15 + (0.09 if r.random() < 0.22 else 0.012)
    x += 0.25 * band(x, 180, 600)
    return inside(x, 0.12, 2400, 0.20, 4)[:n]


def cape_sea(secs=13.0):
    """Heavy water against a rock, heard from the open sea."""
    def one(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        x = 0.22 * band(r.normal(size=n), 45, 260)
        a = -0.6
        while a < secs + 1:
            u = (t - a) / (2.4 + r.random())
            w = np.where(u > 0, np.clip(u / 0.35, 0, 1) ** 2 * np.exp(-np.clip(u - 0.35, 0, 9) * 2.6), 0)
            x += (0.6 + 0.4 * r.random()) * w * (0.55 * band(r.normal(size=n), 70, 620) + 0.20 * band(r.normal(size=n), 700, 3400))
            a += 2.1 + 1.0 * r.random()
        return x
    return loop(wide(one))


def ship_under(secs=6.0):
    """The old ship leans over us: big timbers, slowly."""
    r = np.random.default_rng(21)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for a, d, f0 in ((0.1, 2.3, 46), (1.6, 1.5, 71), (2.7, 2.4, 39), (4.2, 1.5, 58)):
        u = np.clip((t - a) / d, 0, 1)
        f = f0 * (1 + 0.45 * u * u) * (1 + 0.10 * np.sin(2 * np.pi * 3.1 * t + a))
        ph = np.cumsum(f) / SR
        tick = np.exp(-((ph % 1) * 9)) * (0.6 + 0.4 * r.random(n))
        x += np.sin(np.pi * u) ** 1.3 * (band(tick, 90, 900) + 0.5 * band(tick, 900, 2600))
    return room(x, 1.5, 900, 0.45, 9)[:n]


def phone_buzz(secs=1.05):
    """A phone that buzzes on a wooden counter: the motor, and the wood that rattles with it."""
    r = np.random.default_rng(5)
    n = int(SR * secs)
    t = np.arange(n) / SR
    env = np.clip(t / 0.03, 0, 1) * np.clip((0.95 - t) / 0.05, 0, 1)
    ph = 2 * np.pi * np.cumsum(172 + 3 * np.sin(2 * np.pi * 5.3 * t)) / SR
    x = sum(np.sin(k * ph + k) / k ** 1.1 for k in range(1, 9))
    tick = np.maximum(0, np.sin(ph / 2)) ** 14 * (0.6 + 0.4 * r.random(n))
    return inside(env * (0.8 * x + 1.6 * band(tick, 700, 3600) + 0.5 * band(x, 80, 300)), 0.22, 2600, 0.25, 6)[:n]


def kitchen_tap(secs=8.0):
    """A thin stream into a full sink, and foam."""
    def one(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        x = 0.30 * band(r.normal(size=n), 900, 5200) + 0.35 * band(r.normal(size=n), 240, 900)
        for a in np.sort(r.random(int(26 * secs))) * (secs + 0.9):     # single drops and bubbles
            i, d = int(a * SR), int(0.05 * SR)
            q = np.arange(min(d, n - i)) / SR
            f = 420 + 1300 * r.random()
            x[i:i + len(q)] += 0.20 * r.random() * np.sin(2 * np.pi * f * q * (1 + 5 * q)) * np.exp(-q * 70)
        return x * (1 + 0.12 * np.sin(2 * np.pi * 0.53 * t))
    return loop(wide(one))


def ward_quiet(secs=11.0):
    """A hospital room at the end of a corridor: air, and one patient beep."""
    n = int(SR * (secs + 1.0))
    t = np.arange(n) / SR
    y = wide(lambda r: 0.55 * band(r.normal(size=n), 60, 260) + 0.10 * band(r.normal(size=n), 300, 1500))
    y += (0.05 * np.sin(2 * np.pi * 120 * t))[:, None]
    b = np.zeros(n)
    for a in np.arange(0.4, secs + 1, 1.1):                     # 55 a minute, and the loop fits ten of them
        q = t - a
        b += np.where((q > 0) & (q < 0.11), np.clip(q / 0.006, 0, 1) * np.clip((0.11 - q) / 0.02, 0, 1), 0) * (np.sin(2 * np.pi * 880 * t) + 0.25 * np.sin(2 * np.pi * 1760 * t))
    return loop(y + 0.16 * inside(b, 0.5, 1800, 0.5, 8)[:n])


def ring_stone(secs=1.3):
    """A gold ring set down on a stone: it ticks, and it sings for a moment."""
    r = np.random.default_rng(8)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for a, g in ((0.02, 1.0), (0.105, 0.45), (0.160, 0.28), (0.196, 0.18), (0.218, 0.12)):
        q = np.clip(t - a, 0, None)
        on = t > a
        for f, k, d in ((3420, 0.7, 13), (5160, 1.0, 10), (8230, 0.5, 18), (11900, 0.25, 30)):
            x += on * g * k * np.exp(-q * d) * np.sin(2 * np.pi * f * (1 + 0.002 * r.normal()) * q)
        x += on * g * 1.2 * np.exp(-q * 260) * band(r.normal(size=n), 900, 4200)
    return room(x, 0.7, 3800, 0.22, 11)[:n]


def higurashi(secs=14.0):
    """A Japanese lane at dusk: evening cicadas that rise and fall, far away, and the air over the roofs."""
    n = int(SR * (secs + 1.0))
    t = np.arange(n) / SR
    y = wide(lambda r: 0.30 * band(r.normal(size=n), 90, 420) + 0.05 * band(r.normal(size=n), 700, 2600))
    r = np.random.default_rng(21)
    for k in range(9):
        a, d, f = r.uniform(-0.5, secs), r.uniform(2.6, 3.8), r.uniform(3650, 4350)
        for w in (0.0, secs):                                   # the loop closes
            q = (t - a - w) / d
            on = (q > 0) & (q < 1)
            e = np.where(on, np.sin(np.pi * np.clip(q, 0, 1)) ** 1.4 * (1 - 0.35 * q), 0)
            trill = 0.5 + 0.5 * np.sin(2 * np.pi * (17 - 6 * np.clip(q, 0, 1)) * t + k)
            v = e * trill ** 1.6 * (np.sin(2 * np.pi * f * (1 - 0.035 * np.clip(q, 0, 1)) * t) + 0.35 * np.sin(2 * np.pi * f * 1.51 * t)) * r.uniform(0.10, 0.26)
            p = r.uniform(0.25, 0.75)
            y += np.stack([v * (1 - p), v * p], 1)
    return loop(room(y.mean(1), 1.4, 2600, 0.5, 4)[:n] * 0.8 + y * 0.6)


def lamp_buzz(secs=6.0):
    """An old street lamp right overhead: mains hum with a rattle in it."""
    n = int(SR * (secs + 1.0))
    t = np.arange(n) / SR
    r = np.random.default_rng(3)
    x = sum(g * np.sin(2 * np.pi * f * t + p) for f, g, p in ((100, 0.5, 0), (200, 0.6, 1), (300, 0.35, 2), (500, 0.22, 0.5), (700, 0.14, 1.4), (1100, 0.08, 2.2)))
    gate = np.clip(np.sin(2 * np.pi * 100 * t), 0, 1) ** 6
    x = np.tanh(1.4 * x) + 0.8 * gate * band(r.normal(size=n), 1800, 6500)
    x *= 1 + 0.18 * band(r.normal(size=n), 0.5, 5) / 0.02 * 0.02
    return loop(np.stack([x, np.roll(x, 190)], 1))


def lamp_tick(on=True, secs=0.9):
    """The lamp catches: tick, a ring in the glass, hum. Or it goes: tick, and nothing."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(5 if on else 6)
    x = np.zeros(n)
    for a, g in (((0.02, 0.6), (0.10, 0.45), (0.22, 1.0)) if on else ((0.02, 1.0),)):
        q, o = np.clip(t - a, 0, None), t > a
        x += o * g * (1.5 * np.exp(-q * 420) * band(r.normal(size=n), 1500, 9000) * 3 + 0.35 * np.exp(-q * 30) * np.sin(2 * np.pi * 4870 * q) + 0.2 * np.exp(-q * 45) * np.sin(2 * np.pi * 7310 * q) + 0.5 * np.exp(-q * 80) * np.sin(2 * np.pi * 320 * q))
        x += o * g * 0.25 * np.exp(-q * (3.5 if on else 22)) * np.sign(np.sin(2 * np.pi * 100 * q)) * (0.4 + 0.6 * np.sin(2 * np.pi * 200 * q))
    return room(x, 0.8, 3000, 0.25, 12)[:n]


def shears_snip(secs=1.1, slow=True):
    """Big tailor's shears: the blades slide along each other, then they meet."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(14)
    a = 0.46 if slow else 0.16
    u = np.clip(t / a, 0, 1)
    e = np.where(t < a, np.sin(np.pi * np.clip(u, 0, 1) ** 1.6) * (0.35 + 0.65 * u), 0)
    s = band(r.normal(size=n), 3200, 11000) * 5 * (0.6 + 0.4 * np.sin(2 * np.pi * (70 + 90 * u) * t) ** 2)
    ph = 2 * np.pi * np.cumsum(5200 + 2600 * u) / SR
    x = e * (s + 0.12 * np.sin(ph) + 0.08 * np.sin(1.47 * ph))
    q, o = np.clip(t - a, 0, None), t > a
    for f, g, d in ((2310, 0.7, 26), (3890, 1.0, 16), (6120, 0.7, 20), (9050, 0.4, 30)):
        x += o * g * 0.55 * np.exp(-q * d) * np.sin(2 * np.pi * f * q)
    x += o * 1.2 * np.exp(-q * 300) * band(r.normal(size=n), 900, 6000) * 3
    return room(x, 0.7, 4200, 0.18, 13)[:n]


def mask_cloth(secs=1.0):
    """Thick cotton pulled over skin, very close."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(15)
    e = np.sin(np.pi * np.clip(t / (secs * 0.86), 0, 1)) ** 0.8 * (0.55 + 0.45 * np.clip(band(r.normal(size=n), 3, 22) * 12, -1, 1))
    x = e * (1.2 * band(r.normal(size=n), 500, 3400) + 0.5 * band(r.normal(size=n), 3400, 8500))
    return inside(x, 0.3, 3000, 0.2, 14)


def hat_drop(secs=0.9):
    """A light school hat lands on the road and rocks."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(16)
    x = np.zeros(n)
    for a, g in ((0.02, 1.0), (0.17, 0.42), (0.29, 0.26), (0.38, 0.16)):
        q, o = np.clip(t - a, 0, None), t > a
        x += o * g * (np.exp(-q * 60) * np.sin(2 * np.pi * 210 * q) + 2.4 * np.exp(-q * 90) * band(r.normal(size=n), 300, 2600) * 2)
    return room(x, 0.8, 2200, 0.25, 16)[:n]


def screw_lock(secs=1.5):
    """A small brass screw lock in a sliding door: a turn, a new grip, a turn, and it sits."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(17)
    x = np.zeros(n)
    for a, b in ((0.02, 0.34), (0.56, 0.88)):
        e = np.where((t > a) & (t < b), np.sin(np.pi * np.clip((t - a) / (b - a), 0, 1)) ** 0.6, 0)
        x += e * (0.8 * band(r.normal(size=n), 1400, 5200) * 3 * (0.35 + 0.65 * (np.sin(2 * np.pi * 34 * t) > 0.3)) + 0.10 * np.sin(2 * np.pi * (1900 + 500 * (t - a)) * t))
    for a, g in ((0.35, 0.35), (0.55, 0.30), (0.89, 1.0)):
        q, o = np.clip(t - a, 0, None), t > a
        x += o * g * (np.exp(-q * 70) * np.sin(2 * np.pi * 2650 * q) + 0.7 * np.exp(-q * 50) * np.sin(2 * np.pi * 410 * q) + 2 * np.exp(-q * 240) * band(r.normal(size=n), 800, 5000))
    return inside(x, 0.5, 2600, 0.25, 17)


def school_steps(secs=9.6, step=0.40):
    """Indoor shoes of a child on asphalt, an easy walk, and a satchel that clicks along."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(18)
    x = np.zeros(n)
    k, a = 0, 0.05
    while a < secs - 0.3:
        g = 1.0 if k % 2 else 0.82
        for d, h, lo, hi in ((0.0, 1.0, 180, 1500), (0.055, 0.5, 600, 4200)):
            q, o = np.clip(t - a - d, 0, None), t > a + d
            x += o * g * h * np.exp(-q * 62) * band(r.normal(size=n), lo, hi) * 3
        q, o = np.clip(t - a - 0.10, 0, None), t > a + 0.10
        x += o * 0.10 * np.exp(-q * 90) * np.sin(2 * np.pi * (3300 + 200 * (k % 3)) * q)
        k, a = k + 1, a + step
    return room(x, 0.9, 2400, 0.25, 18)[:n]


def modes(tab, secs, force=1.0, click=0.0, seed=1):
    """Something solid is struck: every row is (tone, strength, how fast it dies)."""
    r = np.random.default_rng(seed)
    t = np.arange(int(SR * secs)) / SR
    x = sum(g * np.sin(2 * np.pi * f * (1 + 0.012 * r.normal()) * t * (1 + 0.05 * np.exp(-t * 60))) * np.exp(-t * d) for f, g, d in tab)
    x = x + click * band(r.normal(size=len(t)), 500, 5200) * np.exp(-t * 190)
    return force * x * np.minimum(1, t / 0.0012)


def put(x, y, at, g=1.0):
    i = int(at * SR)
    k = min(len(y), len(x) - i)
    if k > 0:
        x[i:i + k] += g * y[:k]


def shaft(x, wet, secs=2.6, bright=1700, seed=1):
    """A long low tunnel: the sound runs away, and comes back dull."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    out = []
    for k in range(2):
        r = np.random.default_rng(seed + 50 * k)
        c = np.exp(-2 * np.pi * bright / SR)
        h = lfilter([1 - c], [1, -c], r.normal(size=n) * (np.exp(-t * 7 / secs) + 0.5 * np.exp(-((t - 0.34 - 0.02 * k) / 0.05) ** 2)) * np.clip((t - 0.012) / 0.006, 0, 1))
        out.append(fftconvolve(x, h / np.sqrt((h ** 2).sum()))[: len(x)] * wet + x * (1 - 0.6 * wet))
    return np.stack(out, 1)


WALL = [(88, 1.0, 21), (141, 0.70, 26), (233, 0.40, 34), (377, 0.22, 48), (610, 0.12, 70)]
ROCK = [(61, 1.0, 13), (97, 0.75, 17), (166, 0.42, 24), (290, 0.24, 40), (820, 0.10, 55)]
PICK = [(1240, 0.55, 42), (2110, 0.42, 60), (3380, 0.22, 85), (410, 0.40, 60), (150, 0.60, 45)]


def wall_three():
    """Three knocks inside a kitchen wall, 0.55 s apart: lath, plaster, a hollow behind it, and cups that answer."""
    x = np.zeros(int(SR * 2.6))
    r = np.random.default_rng(5)
    for k, g in enumerate((0.88, 0.94, 1.0)):
        put(x, modes(WALL, 0.7, g, 0.30, 3 + k), 0.004 + 0.55 * k)
        for q in range(7):                                      # china on hooks
            f = 2300 + 1900 * r.random()
            put(x, modes([(f, 1, 26), (f * 1.52, 0.5, 38)], 0.3, 0.018 * r.random() * g, 0, 20 + q), 0.03 + 0.55 * k + 0.17 * r.random())
    return inside(x, 0.42, 2400, 0.30, 7)


def rock_three():
    """The same three knocks, half a mile down: a fist on the mountain from the inside."""
    x = np.zeros(int(SR * 4.2))
    for k, g in enumerate((0.86, 0.93, 1.0)):
        put(x, modes(ROCK, 1.0, g, 0.34, 13 + k), 0.004 + 0.55 * k)
    return shaft(np.tanh(1.5 * x) / 1.5, 0.42)


def rock_taps(secs=9.0, seed=8):
    """Small hammers somewhere in the rock: two or three at once, never quite in time."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(seed)
    for who, (step, g, tone) in enumerate(((0.46, 1.0, 1.0), (0.61, 0.55, 1.17), (0.83, 0.38, 0.86))):
        t = 0.02 + 0.33 * who
        while t < secs - 0.5:
            if r.random() < 0.84:
                put(x, modes([(f * tone, a, d) for f, a, d in PICK], 0.4, g * (0.7 + 0.3 * r.random()), 0.14, int(1e4 * r.random())), t)
            t += step * (1 + 0.10 * r.normal())
    return shaft(x, 0.62, 2.8, 1500, 3)


def wall_taps(secs=5.6):
    """Quick light taps in the kitchen wall: 0.31 s apart, a little uneven, as in the picture."""
    x = np.zeros(int(SR * secs))
    for k in range(16):
        put(x, modes([(f * 1.7, a, d * 1.6) for f, a, d in WALL], 0.4, 0.65 + 0.35 * np.sin(k * 1.9) ** 2, 0.35, 60 + k), 0.2 + 0.31 * k + 0.05 * np.sin(k * 2.7))
    return inside(x, 0.38, 2600, 0.30, 9)


def mine_air(secs=14.0):
    """Half a mile of rock: air that hardly moves, water that finds a way, timber that carries."""
    n = int(SR * (secs + 1))
    t = np.arange(n) / SR
    r = np.random.default_rng(31)
    d = np.zeros(n)
    for a in np.sort(r.random(9)) * secs:
        f, q = 700 + 900 * r.random(), np.arange(int(0.09 * SR)) / SR
        put(d, np.sin(2 * np.pi * f * q * (1 + 3.2 * q)) * np.exp(-q * 42), a, 0.10 + 0.16 * r.random())
    wet = shaft(d, 0.75, 2.8, 2600, 5)
    air = wide(lambda q: band(q.normal(size=n), 38, 170) * (1 + 0.25 * np.sin(2 * np.pi * 0.11 * t)) + 0.10 * band(q.normal(size=n), 300, 900) * (1 + 0.4 * np.sin(2 * np.pi * 0.17 * t + 1)))
    return loop(0.55 * air / np.abs(air).max() + wet)


def cave_in(secs=6.4, full=3.25, seed=12):
    """The roof lets go far behind and runs after us: posts crack one by one, closer and closer, stone over stone; full force after 3.25 s, then it dies down."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    up = np.clip(t / full, 0, 1) ** 1.7 * np.where(t > full, np.exp(-(t - full) / 0.85), 1)
    x = np.zeros(n)
    for k in range(9):                                          # the sets go: a sharp crack, and the cap lands
        a = full * (1 - (1 - (k + 0.3) / 9) ** 1.25)
        g = 0.25 + 0.75 * (a / full) ** 1.5
        for q in range(4):
            put(x, modes([(430 + 260 * r.random(), 0.7, 60), (1150 + 700 * r.random(), 0.5, 95)], 0.25, g * 0.55, 1.1, int(1e4 * r.random())), a + 0.03 * q * r.random())
        put(x, modes(ROCK, 1.0, g, 0.3, 90 + k), a + 0.12)
    for a in r.random(330):                                     # stones
        s = secs * a ** 0.8
        i = min(n - 1, int(s * SR))
        f = 90 + 520 * r.random() ** 2
        put(x, modes([(f, 1.0, 26), (f * 1.83, 0.5, 40), (f * 3.1, 0.25, 60)], 0.35, up[i] * (0.15 + 0.5 * r.random() ** 2), 0.45, int(1e5 * r.random())), s)

    def body(q):
        w = q.normal(size=n)
        return up * (1.7 * band(w, 28, 110) + 1.0 * band(w, 110, 520) + 0.35 * band(w, 700, 4200) * (0.5 + 0.5 * np.clip((t - full * 0.6) / 1.0, 0, 1)))
    b = wide(body, (3, 4))
    y = shaft(x, 0.45, 2.6, 2400, 6) + 0.85 * b / np.abs(b).max() * 1.3
    return np.tanh(1.6 * y / np.abs(y).max()) / np.tanh(1.6)


def drift_run(secs=5.0, step=0.331, seed=21):
    """Two men in nailed boots run for their lives: gravel, now and then a sleeper."""
    n = int(SR * secs)
    r = np.random.default_rng(seed)
    x = np.zeros(n)
    for who, (off, g) in enumerate(((0.05, 1.0), (0.20, 0.72))):
        a = off
        while a < secs - 0.25:
            q = np.arange(int(0.16 * SR)) / SR
            put(x, band(r.normal(size=len(q)), 900, 6000) * np.exp(-q * 34) * np.minimum(1, q / 0.004) * (0.6 + 0.8 * r.random(len(q)) ** 3), a, 0.75 * g)
            put(x, modes([(82, 1.0, 40), (150, 0.6, 50)] + ([(330, 0.7, 45), (560, 0.4, 60)] if r.random() < 0.3 else []), 0.3, 0.8 * g, 0.2, int(1e4 * r.random())), a)
            a += step * (1 + 0.03 * r.normal())
    return shaft(x, 0.40, 2.0, 2200, 8)


def chalk_three():
    """Three strokes of chalk on a post, 0.42 s apart."""
    x = np.zeros(int(SR * 1.7))
    r = np.random.default_rng(2)
    for k in range(3):
        q = np.arange(int(0.24 * SR)) / SR
        put(x, band(r.normal(size=len(q)), 1900, 7600) * np.sin(np.pi * q / 0.24) ** 0.6 * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 96 * q * (1 - 0.8 * q)))), 0.01 + 0.42 * k)
        put(x, modes([(420, 0.8, 70), (900, 0.4, 90)], 0.2, 1.4, 0.5, k), 0.01 + 0.42 * k)
    return shaft(x, 0.25, 1.4, 2600, 4)


def crust_bite(secs=1.9):
    """Hard old pastry between the teeth: one break, then chewing, mouth closed."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(14)
    for a, d, g, m in ((0.02, 0.13, 1.0, 60), (0.55, 0.10, 0.36, 26), (0.95, 0.10, 0.30, 22), (1.36, 0.10, 0.24, 18)):
        for q in r.random(m):
            f = 700 + 3200 * r.random() if g > 0.5 else 380 + 1200 * r.random()
            put(x, modes([(f, 1, 170), (f * 1.6, 0.5, 240)], 0.05, g * (0.2 + 0.8 * r.random() ** 2), 0.8 if g > 0.5 else 0.25, int(1e5 * r.random())), a + d * q)
    return inside(x, 0.25, 2800, 0.16, 5)


HALL = [(196, 0.30, 14), (311, 0.26, 17), (523, 0.20, 22), (880, 0.12, 30)]


def tube_hum(t, base=100.0, k=1.0):
    """Old light tubes: the mains and its family, a little out of step."""
    return sum(a * np.sin(2 * np.pi * base * h * t + p + 0.25 * np.sin(2 * np.pi * (0.13 + 0.05 * h) * t)) for h, a, p in ((1, 1.0, 0), (2, 0.55, 1), (3, 0.22, 2), (6, 0.13, 0.4), (12, 0.05, 1.1), (25, 0.018 * k, 0.7)))


def metro_hall(secs=14.0):
    """A tiled station after midnight: tubes that hum, air from the tunnel, one drip."""
    n = int(SR * (secs + 1))
    t = np.arange(n) / SR
    d = np.zeros(n)
    for a in (2.7, 8.9):
        q = np.arange(int(0.08 * SR)) / SR
        put(d, np.sin(2 * np.pi * 980 * q * (1 + 3 * q)) * np.exp(-q * 45), a, 0.10)
    air = wide(lambda q: band(q.normal(size=n), 45, 210) * (1 + 0.35 * np.sin(2 * np.pi * t / 7.0)) + 0.16 * band(q.normal(size=n), 350, 1300) * (1 + 0.5 * np.sin(2 * np.pi * t / 14.0 + 1)))
    return loop(0.60 * air / np.abs(air).max() + 0.12 * tube_hum(t)[:, None] + shaft(d, 0.8, 2.8, 3200, 5))


def leaf_doors(shut=False, secs=1.5, seed=14):
    """Two door leaves moved by air: the valve, the rollers, the rubber edges (shut) or the stops (open)."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    go = np.clip(t / 0.05, 0, 1) * np.clip((0.78 - t) / 0.12, 0, 1)
    x = 0.50 * band(r.normal(size=n), 2200, 9000) * np.exp(-np.abs(t - 0.06) * 7) + 0.34 * band(r.normal(size=n), 180, 900) * go * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t)) + 0.10 * band(r.normal(size=n), 1200, 3000) * go
    for k, a in enumerate((0.655, 0.690) if shut else (0.690, 0.735)):
        put(x, modes([(74, 1.0, 26), (131, 0.7, 34), (242, 0.35, 50), (610, 0.12, 80)] if shut else [(118, 0.8, 38), (330, 0.5, 60), (740, 0.3, 80), (1650, 0.12, 110)], 0.5, 1.15 if shut else 0.75, 0.18, seed + k), a)
    if shut:
        x += 0.42 * band(r.normal(size=n), 1500, 7000) * np.clip((t - 0.80) / 0.02, 0, 1) * np.exp(-np.clip(t - 0.80, 0, 9) * 9)
    return inside(x, 0.55, 3800, 0.34, 6)


def rail_pairs(n, times, g, seed=3):
    """The wheels of a bogie over a joint: da-dunk."""
    x = np.zeros(n)
    for k, a in enumerate(times):
        for d, q in ((0.0, 0.85), (0.115, 1.0)):
            put(x, modes([(57, 1.0, 20), (104, 0.6, 30), (212, 0.25, 45), (930, 0.05, 70)], 0.4, g * q * (0.9 + 0.1 * np.sin(k * 2.1)), 0.22, seed + k), a + d)
    return x


def metro_ride(secs=9.6):
    """Inside, at speed: iron rolling under the floor, joints every 1.2 s, a motor that sings, a pane that rattles."""
    n = int(SR * (secs + 1))
    t = np.arange(n) / SR
    roll = wide(lambda q: band(q.normal(size=n), 34, 150) + 0.42 * band(q.normal(size=n), 150, 620) * (1 + 0.2 * np.sin(2 * np.pi * t / 2.4)) + 0.05 * band(q.normal(size=n), 2000, 6000))
    sing = 0.050 * np.sin(2 * np.pi * 415 * t + 1.6 * np.sin(2 * np.pi * t / 4.8)) + 0.032 * np.sin(2 * np.pi * 622 * t + 1.3 * np.sin(2 * np.pi * t / 3.2))
    pane = 0.05 * band(np.random.default_rng(8).normal(size=n), 1500, 3400) * (np.sin(2 * np.pi * 17 * t) > 0.6) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 4.8))
    j = rail_pairs(n, np.arange(0.35, secs + 0.9, 1.2), 0.62)
    return loop(0.62 * roll / np.abs(roll).max() + (sing + pane)[:, None] + inside(j, 0.25, 1500, 0.25, 4)[:n])


def metro_in(secs=6.2, stop=4.6):
    """A train comes out of the tunnel and stops at the platform: first the air, then the iron, the brakes at the end, and a sigh."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    v = np.clip((stop - t) / 2.6, 0, 1) ** 0.75                 # speed
    near = np.clip(t / 2.6, 0, 1) ** 2.2
    k = near * np.clip(v * 1.5, 0, 1)
    body = wide(lambda q: k * (1.0 * band(q.normal(size=n), 32, 140) + 0.7 * band(q.normal(size=n), 140, 800) + 0.16 * band(q.normal(size=n), 1500, 6000)) + 0.35 * np.clip(t / 1.5, 0, 1) * v * band(q.normal(size=n), 90, 420))
    ph = 2 * np.pi * np.cumsum(170 + 520 * v) / SR
    x = 0.12 * k * (np.sin(ph) + 0.5 * np.sin(1.5 * ph))
    sq = np.clip((t - stop + 1.25) / 0.5, 0, 1) * np.clip((stop - t) / 0.10, 0, 1)
    ph = 2 * np.pi * np.cumsum(2350 - 420 * np.clip((t - stop + 1.25) / 1.25, 0, 1) + 14 * np.sin(2 * np.pi * 31 * t)) / SR
    x += 0.055 * sq * (np.sin(ph) + 0.6 * np.sin(1.337 * ph) + 0.4 * np.sin(1.92 * ph)) * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * t))
    a, js = 0.8, []
    while a < stop - 0.4:
        js.append(a)
        a += 0.30 / max(0.25, v[int(a * SR)])
    x += rail_pairs(n, js, 0.5, 40) * np.clip(near * 1.2, 0, 1)
    put(x, modes([(66, 1.0, 14), (120, 0.6, 20), (260, 0.2, 40)], 0.7, 0.5, 0.1, 9), stop - 0.02)
    r = np.random.default_rng(77)
    x += 0.16 * band(r.normal(size=n), 1800, 8000) * np.clip((t - stop - 0.18) / 0.03, 0, 1) * np.exp(-np.clip(t - stop - 0.18, 0, 9) * 3.4)
    return shaft(x, 0.45, 2.6, 2600, 11) + 0.85 * body / np.abs(body).max()


def metro_out(secs=7.0):
    """And one that leaves: the motors climb, the joints come faster, the tunnel swallows it."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    v = np.clip(t / 4.2, 0, 1) ** 0.9
    far = np.exp(-np.clip(t - 2.4, 0, 99) / 1.25)
    k = np.clip(t / 0.25, 0, 1) * (0.25 + 0.75 * np.clip(t / 1.8, 0, 1)) * far
    body = wide(lambda q: k * (1.0 * band(q.normal(size=n), 32, 140) + 0.6 * band(q.normal(size=n), 140, 700) + 0.10 * band(q.normal(size=n), 1500, 5000)))
    ph = 2 * np.pi * np.cumsum(120 + 640 * v) / SR
    x = 0.17 * k * (np.sin(ph) + 0.5 * np.sin(1.5 * ph) + 0.25 * np.sin(2 * ph))
    a, js = 0.9, []
    while a < secs - 0.6:
        js.append(a)
        a += 0.32 / max(0.2, v[int(a * SR)])
    x += rail_pairs(n, js, 0.55, 60) * far
    return shaft(x, 0.5, 2.8, 2200, 12) + 0.85 * body / np.abs(body).max()


def metro_idle(secs=8.0):
    """A train that stands with its lights on: the converter, warm air, a relay now and then."""
    n = int(SR * (secs + 1))
    t = np.arange(n) / SR
    x = 0.20 * tube_hum(t, 50.0, 0.2) + 0.05 * np.sin(2 * np.pi * 400 * t + 0.6 * np.sin(2 * np.pi * t / 4)) + 0.03 * np.sin(2 * np.pi * 801 * t)
    air = wide(lambda q: band(q.normal(size=n), 120, 900) + 0.3 * band(q.normal(size=n), 900, 3500))
    put(x, modes([(1300, 0.3, 90), (420, 0.3, 60)], 0.2, 0.22, 0.3, 4), 5.3)
    return loop(x[:, None] + 0.34 * air / np.abs(air).max())


def tube_out(secs=1.6):
    """A light tube dies: tink, a flutter, tink."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 0.10 * tube_hum(t, 100, 3) * (np.sin(2 * np.pi * 21 * t) > 0.2) * np.clip((0.34 - t) / 0.02, 0, 1)
    for a, g in ((0.0, 0.8), (0.17, 0.35), (0.35, 1.0)):
        put(x, modes([(2650, 0.5, 34), (4120, 0.35, 48), (6700, 0.2, 70), (180, 0.5, 60)], 0.4, g, 0.35, int(100 * a) + 3), a + 0.002)
    return shaft(x, 0.4, 2.2, 5000, 8)


def news_down(secs=1.5, seed=17):
    """A big newspaper is lowered: dry creases, one after the other."""
    n = int(SR * secs)
    r = np.random.default_rng(seed)
    x = np.zeros(n)
    for a in np.concatenate([0.05 + 0.75 * r.random(70) ** 0.8, 0.95 + 0.25 * r.random(14)]):
        q = np.arange(int(0.03 * SR)) / SR
        put(x, band(r.normal(size=len(q)), 1100 + 1500 * r.random(), 7500) * np.exp(-q * (110 + 160 * r.random())) * np.minimum(1, q / 0.0008), a, (0.2 + 0.8 * r.random() ** 2) * np.sin(np.pi * min(1, (a + 0.15) / 1.4)))
    return inside(x, 0.35, 4500, 0.22, 6)


METROSET = dict(news_down=(news_down, 0.70), metro_hall=(metro_hall, 0.42), doors_open=(leaf_doors, 0.80), doors_shut=(lambda: leaf_doors(True), 0.88), metro_ride=(metro_ride, 0.70), metro_in=(metro_in, 0.90), metro_out=(metro_out, 0.85), metro_idle=(metro_idle, 0.42), tube_out=(tube_out, 0.70))
MINESET = dict(wall_three=(wall_three, 0.88), rock_three=(rock_three, 0.92), rock_taps=(rock_taps, 0.60), wall_taps=(wall_taps, 0.60), mine_air=(mine_air, 0.50), cave_in=(cave_in, 0.95), drift_run=(drift_run, 0.75), chalk_three=(chalk_three, 0.50), crust_bite=(crust_bite, 0.70))


def lift_ride(secs=8.0):
    """Inside an old elevator that moves: the motor far above, the guide shoes on the rails, a light tube."""
    n = int(SR * (secs + 1))
    t = np.arange(n) / SR
    low = wide(lambda q: band(q.normal(size=n), 38, 170) * (1 + 0.25 * np.sin(2 * np.pi * t / 1.6)) + 0.18 * band(q.normal(size=n), 400, 1500))
    sing = 0.16 * np.sin(2 * np.pi * 62.5 * t) + 0.10 * np.sin(2 * np.pi * 125 * t + 0.8 * np.sin(2 * np.pi * t / 4.0)) + 0.035 * np.sin(2 * np.pi * 375 * t + 1.2 * np.sin(2 * np.pi * t / 2.0))
    d = np.zeros(n)
    for k, a in enumerate(np.arange(0.5, secs + 0.9, 1.6)):
        put(d, modes([(92, 1.0, 26), (187, 0.5, 40), (530, 0.12, 80)], 0.4, 0.34, 0.10, 40 + k), a)
    return loop(0.50 * low / np.abs(low).max() + (sing + 0.03 * tube_hum(t))[:, None] + inside(d, 0.3, 2200, 0.3, 4)[:n])


def lift_ding(secs=2.4):
    """The floor is reached: one small bell, a little flat."""
    x = modes([(1318, 1.0, 3.2), (2643, 0.42, 5.0), (3990, 0.16, 8.0), (659, 0.20, 4.0)], secs, 0.9, 0.05, 3)
    return inside(x, 0.45, 5200, 0.36, 6)


def lift_btn(secs=0.5, k=1.0):
    """A worn steel button: down, and up again."""
    x = np.zeros(int(SR * secs))
    put(x, modes([(420, 0.7, 70), (1240, 0.6, 95), (2900, 0.35, 130)], 0.2, 1.0 * k, 0.5, 5), 0.015)
    put(x, modes([(510, 0.5, 80), (1580, 0.5, 110), (3300, 0.25, 140)], 0.2, 0.55 * k, 0.4, 6), 0.125)
    return inside(x, 0.35, 5200, 0.30, 6)


def btn_many(secs=2.4):
    """Again and again, faster than it helps."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(9)
    for a in np.arange(0.02, secs - 0.25, 0.24):
        put(x, modes([(420, 0.7, 70), (1240, 0.6, 95), (2900, 0.35, 130)], 0.2, r.uniform(0.75, 1.0), 0.5, 5), a), put(x, modes([(510, 0.5, 80), (1580, 0.5, 110)], 0.2, 0.45, 0.4, 6), a + 0.10)
    return inside(x, 0.35, 5200, 0.30, 6)


def orange_roll(secs=2.6, fall=0.18, stop=1.70):
    """An orange drops on terrazzo, hops once, rolls and comes to rest against a shoe."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for a, g in ((fall, 1.0), (fall + 0.21, 0.42), (fall + 0.32, 0.18), (stop, 0.30)):
        put(x, modes([(96, 1.0, 34), (205, 0.55, 48), (460, 0.18, 80)], 0.35, g, 0.30, int(a * 100)), a)
    v = np.clip((t - fall - 0.34) / 0.10, 0, 1) * np.clip((stop - t) / 1.1, 0, 1) ** 0.7
    x += 0.30 * band(np.random.default_rng(4).normal(size=n), 160, 900) * v * (0.65 + 0.35 * np.sin(2 * np.pi * np.cumsum(1.5 + 4.5 * v) / SR))
    return inside(x, 0.40, 3600, 0.34, 6)


def xing_bell(secs=8.32):
    """The old bell at a railroad crossing: one flat iron gong, a little faster than you would like, on and on."""
    x = np.zeros(int(SR * (secs + 1.04)))
    for k, a in enumerate(np.arange(0.0, secs + 0.9, 0.26)):
        put(x, modes([(742, 1.0, 9), (1186, 0.75, 12), (1893, 0.55, 16), (2710, 0.35, 24), (3920, 0.18, 34), (371, 0.25, 8)], 0.9, 1.0 if k % 2 else 0.86, 0.30, 7), a)
    return loop(inside(x, 0.9, 2600, 0.30, 5), 1.04)


def train_horn(secs=3.4):
    """Five horns at once, far too close: the chord every town by the tracks knows."""
    t = np.arange(int(SR * secs)) / SR
    e = np.clip(t / 0.09, 0, 1) * np.clip((2.45 - t) / 0.22, 0, 1)
    bend = 1 - 0.035 * np.exp(-t * 16) - 0.03 * np.clip((t - 2.25) / 0.25, 0, 1)
    r = np.random.default_rng(4)
    x = np.zeros(len(t))
    for f in (311.1, 370.0, 415.3, 493.9, 622.3):
        ph = 2 * np.pi * np.cumsum(f * bend * (1 + r.uniform(-0.004, 0.004) + 0.0015 * np.sin(2 * np.pi * r.uniform(4, 6) * t))) / SR
        x += sum(np.sin(k * ph + k) * k ** -0.85 for k in range(1, 9))
    x = np.tanh(0.32 * x) * e + 0.10 * band(r.normal(size=len(t)), 700, 4200) * e
    return room(x, 1.6, 1900, 0.34, 6)[: len(t)]


def freight_pass(secs=11.0, near=1.0):
    """Eighty tons at a time over one joint in the rail, right in front of the bumper."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    swell = np.clip(t / 1.1, 0.06, 1) ** 1.3 * np.clip((secs - t) / 1.6, 0, 1) ** 0.8
    roll = wide(lambda q: 1.0 * band(q.normal(size=n), 28, 120) + 0.55 * band(q.normal(size=n), 120, 560) * (1 + 0.35 * np.sin(2 * np.pi * t / 1.07)) + 0.10 * band(q.normal(size=n), 900, 4200))
    x = np.zeros(n)
    for a in np.arange(0.55, secs - 0.6, 1.07):                  # two trucks of wheels, then the next car
        for d in (0.0, 0.30):
            x[: n] += rail_pairs(n, [a + d], 0.95, int(a * 10))
    sq = np.sin(2 * np.pi * np.cumsum(2350 + 130 * np.sin(2 * np.pi * 0.9 * t) + 60 * np.sin(2 * np.pi * 5.3 * t)) / SR) * np.clip(np.sin(2 * np.pi * t / 3.21 - 0.8) - 0.45, 0, 1)
    y = 0.60 * roll / np.abs(roll).max() + inside(x + 0.035 * sq * near, 0.5, 2200, 0.30, 8)
    return y * swell[:, None]


def belt_click(secs=0.7, seed=3):
    """The strap runs out, and the tongue goes home."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    x = 0.16 * band(r.normal(size=n), 1400, 6200) * np.clip(t / 0.05, 0, 1) * np.clip((0.40 - t) / 0.06, 0, 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 62 * t))
    put(x, modes([(1650, 0.9, 85), (2740, 0.8, 110), (4300, 0.5, 150), (520, 0.8, 70), (240, 0.6, 60)], 0.25, 1.0, 1.0, seed), 0.435)
    put(x, modes([(2100, 0.6, 120), (3600, 0.5, 150), (640, 0.4, 90)], 0.2, 0.55, 0.7, seed + 1), 0.462)
    return inside(x, 0.12, 4200, 0.30, 5)


def spring_sink(secs=1.7, up=False, seed=5):
    """Weight comes down on an old car: the springs complain, then it rocks and is still."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    x = np.zeros(n)
    for a, d, f0, f1, g in ((0.03, 0.42, 310, 215, 1.0), (0.50, 0.24, 240, 275, 0.45), (0.80, 0.20, 262, 225, 0.24)):
        if up:
            f0, f1 = f1, f0 * 1.05
        q = np.clip((t - a) / d, 0, 1)
        on = (t > a) & (t < a + d)
        f = f0 + (f1 - f0) * q
        ph = np.cumsum(f * (1 + 0.02 * np.interp(t, np.arange(0, secs + 0.02, 0.02), r.normal(size=int(secs / 0.02) + 2)[: len(np.arange(0, secs + 0.02, 0.02))]))) / SR
        saw = 2 * (ph % 1) - 1
        x += g * on * np.sin(np.pi * q) ** 0.6 * (0.5 * band(saw, 200, 2600) + 0.35 * np.sin(2 * np.pi * ph) * (np.sin(2 * np.pi * 31 * t) > -0.3))
    put(x, modes([(48, 1.0, 11), (91, 0.6, 18), (178, 0.25, 30)], 0.7, 0.9, 0.10, seed), 0.06)
    return inside(x, 0.30, 2400, 0.25, 5)


def powder_shake(secs=1.5, seed=6):
    """A plastic bottle of baby powder, shaken over a trunk."""
    n = int(SR * secs)
    r = np.random.default_rng(seed)
    x = np.zeros(n)
    for a in np.arange(0.05, secs - 0.3, 0.30):
        m = int(0.17 * SR)
        q = np.arange(m) / m
        put(x, band(r.normal(size=m), 1800, 7000) * np.sin(np.pi * q) ** 1.5 * 0.45, a), put(x, band(r.normal(size=m), 1100, 4800) * np.sin(np.pi * q) ** 2 * 0.28, a + 0.14)
        put(x, modes([(330, 0.8, 60), (760, 0.4, 80)], 0.15, 0.30, 0.3, seed), a + 0.09)
    return inside(x, 0.12, 5200, 0.20, 4)


def hand_pats(secs=2.6, at=(0.02, 0.44, 0.98, 1.11, 1.24, 1.37, 1.50, 1.63, 1.76, 1.89), seed=7):
    """Small hands on sheet metal: one, and one more, and then all of them."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(seed)
    for k, a in enumerate(at):
        f = r.uniform(0.92, 1.12)
        put(x, modes([(118 * f, 1.0, 26), (236 * f, 0.5, 34), (410 * f, 0.30, 45), (905 * f, 0.12, 80)], 0.4, 1.0 if k < 2 else r.uniform(0.55, 0.85), 0.42, seed + k), a)
    return inside(x, 0.35, 2600, 0.30, 5)


def tyre_creep(secs=6.0):
    """A car that rolls with nobody driving: rubber on gravelly asphalt, one little stone at a time."""
    n = int(SR * (secs + 1))
    t = np.arange(n) / SR
    r = np.random.default_rng(8)
    x = np.zeros(n)
    for a in np.sort(r.uniform(0, secs + 0.9, 260)):
        put(x, modes([(r.uniform(900, 3400), 1.0, 220), (r.uniform(300, 700), 0.6, 160)], 0.05, r.uniform(0.05, 0.40) ** 1.3, 0.8, 3), a)
    y = wide(lambda q: 0.34 * band(q.normal(size=n), 60, 260) + 0.10 * band(q.normal(size=n), 400, 1800)) * (1 + 0.25 * np.sin(2 * np.pi * t / 2.1))[:, None]
    return loop(y + inside(x, 0.15, 5200, 0.25, 6)[: n])


def brake_ratchet(secs=0.9):
    """The parking brake: teeth, teeth, teeth, and the last one."""
    x = np.zeros(int(SR * secs))
    for k, a in enumerate((0.03, 0.085, 0.135, 0.18, 0.225, 0.27, 0.33)):
        put(x, modes([(1320, 0.8, 100), (2260, 0.6, 130), (410, 0.8, 80), (3600, 0.3, 160)], 0.15, 0.55 + 0.07 * k, 0.8, 9 + k), a)
    put(x, modes([(74, 1.0, 20), (166, 0.6, 30), (320, 0.3, 50)], 0.4, 0.9, 0.2, 3), 0.345)
    return inside(x, 0.12, 4200, 0.25, 5)


def gear_shift(secs=0.6):
    x = np.zeros(int(SR * secs))
    put(x, modes([(210, 0.9, 50), (540, 0.6, 70), (1480, 0.35, 110)], 0.25, 0.7, 0.5, 2), 0.02), put(x, modes([(96, 1.0, 34), (260, 0.7, 50), (880, 0.35, 90)], 0.35, 1.0, 0.5, 4), 0.13)
    return inside(x, 0.12, 3600, 0.25, 5)


def school_bell(secs=6.5, n=8):
    """A bell in a little tower on a roof, that nobody has rung for thirty years. It swings by itself."""
    x = np.zeros(int(SR * secs))
    for k in range(n):
        put(x, modes([(262, 0.45, 1.5), (523, 1.0, 2.2), (628, 0.62, 2.8), (784, 0.50, 3.4), (1046, 0.62, 4.2), (1568, 0.30, 6.5), (2130, 0.18, 9), (2790, 0.10, 13)], 3.0, (0.75 + 0.25 * min(1, k / 3)) * (1 if k % 2 else 0.86), 0.10, 11), 0.05 + 0.525 * k)
    return room(x, 1.9, 2300, 0.30, 9)[: len(x)]


def palm_glass(secs=1.0, seed=5):
    """A small wet hand is laid on a window from the inside."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    x = np.zeros(n)
    put(x, modes([(142, 1.0, 26), (388, 0.45, 42), (1010, 0.16, 80)], 0.4, 1.0, 0.45, seed), 0.03)
    q = np.clip((t - 0.16) / 0.40, 0, 1)
    ph = np.cumsum(720 + 260 * q + 24 * np.sin(2 * np.pi * 38 * t)) / SR
    x += 0.11 * np.sin(np.pi * q) ** 1.2 * band(2 * (ph % 1) - 1, 600, 4200) * (0.55 + 0.45 * np.sin(2 * np.pi * 47 * t)) + 0.05 * np.sin(np.pi * q) * band(r.normal(size=n), 900, 3600)
    return inside(x, 0.18, 3200, 0.30, 5)


BRICK = [(212, 1.0, 34), (437, 0.75, 46), (815, 0.60, 60), (1330, 0.42, 78), (2090, 0.26, 95)]


def brick_set(secs=1.1, seed=4, scrape=0.16):
    """A brick is put down on a brick: one edge, the other edge, and the grit between them."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(seed)
    n = int(SR * scrape)
    t = np.arange(n) / SR
    gr = band(r.normal(size=n), 900, 5200) * (0.35 + 0.65 * (np.interp(t, np.arange(0, scrape + 0.02, 0.006), r.random(len(np.arange(0, scrape + 0.02, 0.006)))) > 0.45))
    put(x, gr * np.sin(np.pi * np.clip(t / scrape, 0, 1)) ** 0.7, 0.13, 0.17)
    for at, g, k in ((0.02, 1.0, 1.0), (0.105, 0.62, 1.09), (0.31, 0.16, 0.95)):
        put(x, modes([(f * k, a, d) for f, a, d in BRICK] + [(62, 1.1, 22), (104, 0.7, 26)], 0.5, g, 0.20, seed + int(100 * at)), at)
    return inside(x, 0.32, 2600, 0.30, 7)


def brick_drag(secs=2.6, seed=9):
    """Fired clay dragged over floorboards, in two pulls, slowly. It chatters over every gap."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    tt = np.arange(0, secs + 0.05, 0.004)
    chat = np.interp(t, tt, r.random(len(tt)))
    on = np.interp(t, [0, 0.05, 0.42, 0.52, 0.66, 0.74, 1.14, 1.34, secs], [0, 1, 0.8, 0, 0, 1, 0.9, 0, 0])
    no = r.normal(size=n)
    x = on * (0.45 * band(no, 240, 900) + 0.32 * band(no, 1100, 3600) * (0.25 + chat ** 2) + 0.42 * band(no, 60, 170))
    ph = np.cumsum(96 + 26 * on + 5 * chat) / SR
    x += on * 0.10 * band(2 * (ph % 1) - 1, 150, 1700)
    for at, g in ((0.03, 0.5), (0.27, 0.32), (0.45, 0.55), (0.76, 0.40), (0.98, 0.30), (1.22, 0.60)):
        put(x, modes(BRICK + [(88, 0.8, 26)], 0.3, g * 0.8, 0.10, seed + int(100 * at)), at)
    return inside(x, 0.34, 2200, 0.32, 8)


def clay_crack(secs=1.8, seed=12, m=26):
    """Dried mud that bends: many small dry ticks, close together at first."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(seed)
    for k in range(m):
        at = 0.02 + (secs - 0.35) * (k / m) ** 1.35 + 0.03 * r.random()
        f = 900 + 2600 * r.random() ** 2
        put(x, modes([(f, 1.0, 210), (f * 2.3, 0.6, 330), (f * 0.31, 0.5, 120)], 0.08, 0.25 + 0.75 * r.random() ** 2, 0.45, 40 + k), at)
    return inside(x, 0.22, 3400, 0.22, 9)


def keys_jingle(secs=1.6, seed=31, n=34, heavy=1.0):
    """A big ring of old keys that is set down or shaken once: brass against iron, and it settles."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(seed)
    for k in range(n):
        at = 0.01 + (secs - 0.5) * (k / n) ** 1.7 + 0.02 * r.random()
        f = 1500 + 3300 * r.random()
        put(x, modes([(f, 1.0, 26 + 22 * r.random()), (f * 1.83, 0.55, 40), (f * 2.71, 0.30, 60), (f * 0.31 * heavy, 0.35, 70)], 0.35, 0.95 * (1 - 0.75 * k / n) * (0.35 + 0.65 * r.random()), 0.12, seed + 3 * k), at)
    return inside(x, 0.30, 4200, 0.24, 8)


def key_lock(secs=1.7, seed=6):
    """A small key finds its way into an old iron lock, turns, and the bolt goes back."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(seed)
    for k, (at, g) in enumerate(((0.02, 0.25), (0.11, 0.35), (0.17, 0.20), (0.24, 0.45))):
        put(x, modes([(2900 + 700 * r.random(), 1, 90), (1240, 0.5, 80), (410, 0.4, 70)], 0.2, g, 0.5, seed + k), at)
    for k in range(9):                                          # the wards
        put(x, modes([(1700 + 900 * r.random(), 1, 160), (620, 0.6, 120)], 0.1, 0.16 + 0.10 * r.random(), 0.6, 60 + k), 0.72 + 0.034 * k)
    put(x, modes([(165, 1.0, 26), (392, 0.7, 38), (980, 0.45, 60), (2150, 0.22, 90)], 0.6, 1.0, 0.55, 77), 1.06)
    put(x, modes([(210, 0.6, 34), (1330, 0.35, 70)], 0.4, 0.45, 0.3, 78), 1.15)
    return inside(x, 0.45, 2500, 0.32, 12)


def door_three(secs=2.0, step=0.34):
    """Three knocks on a small thick door, from the other side of it."""
    x = np.zeros(int(SR * secs))
    for k, g in enumerate((0.85, 0.92, 1.0)):
        put(x, modes([(104, 1.0, 22), (171, 0.8, 27), (268, 0.55, 36), (455, 0.25, 55), (760, 0.10, 80)], 0.6, g, 0.10, 90 + k), 0.004 + step * k)
        put(x, modes([(1850, 0.5, 120), (2700, 0.3, 150)], 0.12, 0.10 * g, 0.2, 95 + k), 0.012 + step * k)         # the lock rattles
    return inside(np.tanh(1.4 * x) / 1.4, 0.75, 1500, 0.38, 14)


def clock_room(secs=8.0):
    """Twenty clocks that agree about the hour and not about the second."""
    n = int(SR * secs)
    r = np.random.default_rng(44)
    x = np.zeros(n)
    for c in range(20):
        beat, f, g = r.choice((0.25, 0.4, 0.5, 1.0)), 900 + 2600 * r.random(), 0.12 + 0.35 * r.random()
        if beat == 1.0:
            f, g = 420 + 260 * r.random(), 0.9
        for k, at in enumerate(np.arange(beat * r.random(), secs - 0.12, beat)):
            put(x, modes([(f * (1.0 if k % 2 else 0.86), 1, 120), (f * 2.3, 0.4, 200), (f * 0.4, 0.4, 90)], 0.10, g, 0.5, 200 + c), at)
    y = inside(x, 0.40, 3000, 0.30, 15)
    return y


def pool_vault(secs=9.0):
    """Still water under a stone vault: a lap at the edge now and then, and drops with a long answer."""
    def one(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        x = 0.05 * band(r.normal(size=n), 120, 480) * (1 + 0.5 * np.sin(2 * np.pi * 0.31 * t))
        for _ in range(int(3.2 * secs)):
            a = r.random() * (secs + 0.7)
            f, d = 260 + 420 * r.random(), 0.16
            q = np.arange(int(d * SR)) / SR
            put(x, np.sin(2 * np.pi * f * q * (1 + 2.6 * q)) * np.sin(np.pi * q / d) ** 1.5, a, 0.10 + 0.14 * r.random())
        for _ in range(int(0.55 * secs)):
            a, f = r.random() * (secs + 0.6), 900 + 900 * r.random()
            q = np.arange(int(0.09 * SR)) / SR
            put(x, np.sin(2 * np.pi * f * q * (1 + 5 * q)) * np.exp(-q * 48), a, 0.55)
        m = int(SR * 2.2)
        h = lfilter([0.35], [1, -0.65], r.normal(size=m)) * np.exp(-np.arange(m) / SR * 2.6)
        return x + 0.55 * fftconvolve(x, h / np.sqrt((h ** 2).sum()))[: n]
    return loop(wide(one, (61, 62)))


def sponge_rub(secs=3.0, rate=2.47):
    """A wet sponge on metal, in quick small circles."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(71)
    e = 0.35 + 0.65 * np.abs(np.sin(2 * np.pi * rate * t)) ** 1.3
    x = e * (0.5 * band(r.normal(size=n), 700, 2600) + 0.35 * band(r.normal(size=n), 2600, 6500))
    x += 0.05 * e ** 3 * np.sin(2 * np.pi * np.cumsum(1500 + 420 * np.sin(2 * np.pi * rate * t)) / SR)
    return inside(x, 0.16, 3600, 0.20, 16)


def steel_three(secs=2.4, step=0.42):
    """Three polite knocks on a hollow steel door, with a tiled staircase behind it."""
    x = np.zeros(int(SR * secs))
    for k, g in enumerate((0.80, 0.86, 1.0)):
        put(x, modes([(146, 1.0, 11), (233, 0.75, 13), (391, 0.55, 17), (612, 0.42, 22), (985, 0.22, 30), (1540, 0.10, 42)], 0.9, g, 0.16, 190 + k), 0.004 + step * k)
        put(x, modes([(2350, 0.5, 90), (3300, 0.35, 120)], 0.12, 0.07 * g, 0.2, 195 + k), 0.010 + step * k)            # the chain
    return inside(np.tanh(1.3 * x) / 1.3, 0.95, 2600, 0.42, 24)


def env_slide(secs=1.1):
    """A thick envelope pushed over floor tiles: a dry hiss that slows, with a tick at each joint."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(201)
    v = np.clip(1 - t / 0.85, 0, 1) ** 0.8 * np.clip(t / 0.03, 0, 1)
    x = v * (0.55 * band(r.normal(size=n), 1500, 5200) + 0.35 * band(r.normal(size=n), 5200, 11000)) * (1 + 0.35 * band(r.normal(size=n), 8, 40) * 6)
    for at, g in ((0.10, 0.6), (0.26, 0.5), (0.52, 0.35)):
        put(x, modes([(980, 1, 160), (2100, 0.7, 200), (3900, 0.4, 260)], 0.05, g * 0.5, 0.6, int(210 + at * 100)), at)
    return inside(x, 0.35, 4200, 0.20, 25)


def paper_bride(secs=2.4):
    """Somebody made of paper turns her head: dry crackles in little runs, bamboo that gives, folds rubbing."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(221)
    env = np.exp(-((t - 0.22) / 0.16) ** 2) + 0.75 * np.exp(-((t - 0.80) / 0.24) ** 2) + 0.45 * np.exp(-((t - 1.55) / 0.30) ** 2)
    x = 0.16 * env * band(r.normal(size=n), 1800, 9000)
    for _ in range(210):
        a = r.choice((0.22, 0.80, 1.55), p=(0.42, 0.36, 0.22)) + r.normal() * 0.15
        if 0.004 < a < secs - 0.08:
            put(x, modes([(1200 + 2600 * r.random(), 1, 320), (4200 + 3000 * r.random(), 0.7, 420)], 0.03, 0.10 + 0.42 * r.random() ** 3, 0.8, int(r.integers(1e6))), a)
    for at, f0, d in ((0.30, 310, 0.34), (0.98, 262, 0.42)):    # bamboo
        q = np.arange(int(d * SR)) / SR
        ph = np.cumsum(38 + 30 * q / d + 5 * np.sin(40 * q))
        cl = np.maximum(0, np.cos(2 * np.pi * ph / SR)) ** 40
        put(x, sosfilt(butter(2, (f0, f0 * 5), "band", fs=SR, output="sos"), cl) * np.sin(np.pi * q / d) ** 0.7, at, 0.85)
    return inside(x, 0.22, 5000, 0.16, 26)


def thread_pull(secs=2.2):
    """A slack thread that snaps tight and hums."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(231)
    x = np.clip(t / 0.10, 0, 1) * (t < 0.12) * 0.30 * band(r.normal(size=n), 2500, 9000)                                  # it runs over the floor
    q = np.arange(n - int(0.12 * SR)) / SR
    f = 196 * (1 + 0.10 * np.exp(-q * 18) + 0.004 * np.sin(2 * np.pi * 5 * q))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(g * np.sin(k * ph * (1 + 0.0006 * k * k)) * np.exp(-q * (2.2 + 1.3 * k)) for k, g in ((1, 1.0), (2, 0.7), (3, 0.5), (4, 0.35), (5, 0.25), (7, 0.15), (9, 0.08)))
    y += 0.8 * band(r.normal(size=len(q)), 700, 5000) * np.exp(-q * 90)
    put(x, y, 0.12, 0.9)
    return inside(x, 0.60, 2600, 0.30, 27)


def broom_tile(secs=2.6):
    """Two strokes of a plastic broom on tiles with something flat in front of it."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(241)
    e = np.zeros(n)
    for a, b, g in ((0.10, 0.80, 0.8), (1.20, 1.70, 1.0)):
        u = np.clip((t - a) / (b - a), 0, 1)
        e += g * np.sin(np.pi * u) ** 0.7
    x = e * (0.7 * band(r.normal(size=n), 900, 3800) + 0.45 * band(r.normal(size=n), 3800, 9500)) * (1 + 1.2 * np.abs(band(r.normal(size=n), 20, 90)))
    for at in (0.12, 1.22):
        put(x, modes([(240, 1, 40), (610, 0.6, 60), (1300, 0.3, 90)], 0.12, 0.35, 0.5, int(250 + at * 10)), at)
    return inside(x, 0.35, 3600, 0.22, 28)


def desk_bell(secs=2.6):
    """The bell on a hotel counter, pressed once: bright, clean, a long shine."""
    x = np.zeros(int(SR * secs))
    put(x, modes([(2093, 1.0, 3.4), (2101, 0.6, 3.0), (4310, 0.55, 5.5), (7050, 0.30, 9), (10400, 0.14, 15), (1046, 0.10, 6)], secs - 0.1, 0.8, 0.10, 301), 0.030)
    put(x, modes([(420, 1, 90), (980, 0.6, 130), (3100, 0.4, 200)], 0.06, 0.40, 0.5, 302), 0.004)
    return inside(x, 0.70, 5200, 0.22, 31)


def coach(secs=9.0):
    """Inside a closed cab: two horses at a trot on cobbles, iron tyres, leather straps, a loose pane."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(311)
    x = 0.55 * band(r.normal(size=n), 60, 300) * (1 + 0.5 * band(r.normal(size=n), 3, 12) * 5) + 0.10 * band(r.normal(size=n), 900, 2600) * (0.6 + 0.4 * np.abs(band(r.normal(size=n), 8, 30)) * 8)
    k, at = 0, 0.01
    while at < secs - 0.12:                                     # a trot: pairs of hooves
        for h, o in ((0, 0.0), (1, 0.115)):
            f = (820, 700)[h] * (1 + 0.06 * r.normal())
            put(x, modes([(f, 1, 60), (f * 1.62, 0.7, 80), (f * 2.7, 0.35, 120), (190, 0.6, 40)], 0.14, 0.40 + 0.16 * r.random(), 0.5, int(r.integers(1e6))), min(at + o + 0.012 * r.random(), secs - 0.15))
        k += 1
        at = 0.01 + 0.375 * k
    for _ in range(26):                                         # wheels over the joints, the pane in its frame
        a = r.uniform(0.0, secs - 0.2)
        put(x, modes([(95, 1, 28), (170, 0.7, 36), (410, 0.3, 60)], 0.18, 0.55 * r.random() + 0.2, 0.3, int(r.integers(1e6))), a)
        put(x, modes([(2700, 1, 150), (4100, 0.6, 190)], 0.05, 0.10 * r.random(), 0.7, int(r.integers(1e6))), a + 0.03)
    for a, f0 in ((1.4, 290), (3.9, 240), (6.3, 330)):
        q = np.arange(int(0.5 * SR)) / SR
        cl = np.maximum(0, np.cos(2 * np.pi * np.cumsum(46 + 24 * q / 0.5 + 5 * np.sin(31 * q)) / SR)) ** 30
        put(x, sosfilt(butter(2, (f0, f0 * 5), "band", fs=SR, output="sos"), cl) * np.sin(np.pi * q / 0.5) ** 0.7, a, 0.30)
    x = sosfilt(butter(2, 5200, "low", fs=SR, output="sos"), x)
    return loop(inside(x, 0.12, 2600, 0.25, 32), 0.75)


def wall_rip(secs=1.9):
    """Fresh, wet wallpaper comes off in one long strip: a thick zip with a smack of paste at the end."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(321)
    e = np.clip(t / 0.05, 0, 1) * np.clip((1.12 - t) / 0.12, 0, 1) * (0.55 + 0.45 * np.sin(np.pi * np.clip(t / 1.1, 0, 1)))
    ph = np.cumsum(70 + 85 * np.clip(t / 1.1, 0, 1) + 26 * band(r.normal(size=n), 2, 14) * 3) / SR                    # the paper lets go in steps
    st = np.abs(np.sin(np.pi * ph)) ** 6
    x = e * ((0.25 + 0.95 * st) * band(r.normal(size=n), 700, 3400) + 0.45 * st * band(r.normal(size=n), 3400, 8000) + 0.35 * st * band(r.normal(size=n), 180, 700))
    put(x, modes([(150, 1, 30), (310, 0.7, 40), (720, 0.4, 70)], 0.2, 0.55, 0.9, 322), 1.12)
    for a in (1.17, 1.26, 1.40):
        put(x, modes([(900 + 500 * r.random(), 1, 160), (2100, 0.5, 220)], 0.05, 0.22, 0.8, int(r.integers(1e6))), a)
    return inside(np.tanh(1.4 * x) / 1.4, 0.35, 3800, 0.18, 33)


def page_rip(secs=1.5):
    """A page leaves a big book: a dry, slow tear, then the sheet shakes once."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(331)
    e = np.clip(t / 0.02, 0, 1) * np.clip((0.86 - t) / 0.05, 0, 1) * (0.45 + 0.55 * np.clip(t / 0.8, 0, 1) ** 1.5)
    st = np.abs(np.sin(np.pi * np.cumsum(95 + 130 * np.clip(t / 0.85, 0, 1)) / SR)) ** 8
    x = e * (0.25 + st) * (0.8 * band(r.normal(size=n), 1600, 5200) + 0.7 * band(r.normal(size=n), 5200, 12000))
    f = np.exp(-((t - 1.02) / 0.05) ** 2) + 0.6 * np.exp(-((t - 1.16) / 0.05) ** 2)
    x += 0.5 * f * band(r.normal(size=n), 300, 4200)
    return inside(x, 0.45, 4600, 0.20, 34)


def palm_wet(secs=1.2):
    """A palm on a wall that should be dry: a soft slap, then it sticks a little and lets go."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(341)
    x = np.zeros(n)
    put(x, modes([(120, 1, 28), (260, 0.6, 40)], 0.2, 0.55, 0.5, 342), 0.02)
    for _ in range(46):
        a = 0.60 + 0.22 * r.random() ** 0.8
        f = 500 + 1500 * r.random()
        q = np.arange(int(0.018 * SR)) / SR
        put(x, np.sin(2 * np.pi * f * q * (1 + 18 * q)) * np.exp(-q * 230), a, 0.10 + 0.22 * r.random())
    x += 0.20 * np.exp(-((t - 0.70) / 0.09) ** 2) * band(r.normal(size=n), 900, 4200)
    return inside(x, 0.30, 3600, 0.16, 35)


def wall_push(secs=3.2):
    """Paper pushed out from behind: it creaks, stretches, and a little plaster runs down inside."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(351)
    u = np.clip(t / 1.7, 0, 1)
    x = 0.10 * np.sin(np.pi * np.clip(t / 2.2, 0, 1)) * band(r.normal(size=n), 700, 3600) * (1 + 1.4 * np.abs(band(r.normal(size=n), 5, 28)) * 6)
    cl = np.maximum(0, np.cos(2 * np.pi * np.cumsum(24 + 46 * u + 7 * np.sin(9 * t)) / SR)) ** 36
    x += 0.95 * sosfilt(butter(2, (330, 1900), "band", fs=SR, output="sos"), cl) * np.sin(np.pi * np.clip(t / 2.0, 0, 1)) ** 0.8
    for _ in range(90):
        a = 0.9 + 2.0 * r.random()
        put(x, modes([(1500 + 2600 * r.random(), 1, 380), (4300, 0.5, 500)], 0.02, 0.03 + 0.10 * r.random() ** 2, 0.7, int(r.integers(1e6))), a)
    return inside(x, 0.40, 3000, 0.22, 36)


def hall_run(secs=3.0):
    """Shoes that run on a carpet and then on a marble floor."""
    x = np.zeros(int(SR * secs))
    for k in range(9):
        a = 0.02 + 0.285 * k
        hard = k > 5
        put(x, modes([(92, 1, 34), (185, 0.7, 44), (340, 0.3, 60)], 0.2, 0.75, 0.4, 360 + k), a)
        if hard:
            put(x, modes([(1250, 1, 95), (2300, 0.7, 130), (3900, 0.3, 170)], 0.08, 0.55, 0.6, 380 + k), a + 0.004)
    return inside(x, 0.80, 3400, 0.26, 37)


def _take(name, a, b):
    """A piece of one of our effects as mono samples."""
    import subprocess
    q = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", str(OUT / f"{name}.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(q, "<f4").astype(float)


def _bend(x, n, r0, r1):
    """Play x at a speed that goes from r0 to r1, for n samples."""
    at = np.cumsum(np.linspace(r0, r1, n))
    return np.interp(at, np.arange(len(x)), x, right=0.0)


def tree_cry(secs=1.9):
    """The crying, very close now, and it slides down into something made of wood."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    c = _take("baby_woods", 2.42, 5.2)
    x = 1.0 * _bend(c, n, 1.02, 0.46) + 0.8 * _bend(c, n, 0.72, 0.30) + 0.5 * _bend(c, n, 0.36, 0.17)
    r = np.random.default_rng(391)
    ph = np.cumsum(52 + 30 * np.sin(2 * np.pi * 1.3 * t) + 14 * t) / SR
    g = np.maximum(0, np.sin(2 * np.pi * ph)) ** 14 * (0.6 + 0.4 * r.random(n))
    w = band(g, 140, 900) + 0.7 * band(g, 900, 3200)
    x = x / (np.abs(x).max() + 1e-9) + 0.75 * w / (np.abs(w).max() + 1e-9) * np.clip(t / 0.5, 0.25, 1)
    x = np.tanh(1.6 * x) * np.clip(t / 0.012, 0, 1) * np.clip((secs - t) / 0.12, 0, 1)
    return inside(x, 0.5, 5200, 0.14, 39)


def sash_down(secs=1.6):
    """An old wooden window slides down in its frame and shuts hard."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(392)
    e = np.clip(t / 0.05, 0, 1) * (t < 0.60) * (0.35 + 0.65 * np.clip(t / 0.6, 0, 1) ** 1.6)
    st = np.abs(np.sin(np.pi * np.cumsum(26 + 60 * np.clip(t / 0.6, 0, 1)) / SR)) ** 6
    x = 0.55 * e * (0.35 + st) * (band(r.normal(size=n), 260, 1500) + 0.5 * band(r.normal(size=n), 1500, 4200))
    put(x, modes([(118, 1, 24), (236, 0.8, 34), (410, 0.5, 46), (830, 0.3, 70)], 0.5, 0.9, 0.6, 393), 0.60, 1.5)
    put(x, modes([(1900, 0.6, 38), (2750, 0.5, 46), (3900, 0.3, 60)], 0.35, 0.35, 0.5, 394), 0.605, 0.35)      # the panes
    return inside(x, 0.5, 4600, 0.22, 40)


def air_row(secs=11.424, step=2.856):
    """Eight paddles that push nothing but cold air: a soft sweep, a creak of birchbark, and no water at all."""
    def one(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        x = 0.05 * band(r.normal(size=n), 160, 900) * (1 + 0.4 * np.sin(2 * np.pi * 0.17 * t))
        for k in range(int(secs / step) + 1):
            for j in range(8):
                a = k * step + 0.05 + 0.050 * j + 0.03 * r.random()
                u = (t - a) / 1.05
                w = np.where((u > 0) & (u < 1), np.sin(np.pi * np.clip(u, 0, 1)) ** 2.2, 0)
                c = 520 + 90 * j
                x += 0.13 * w * band(r.normal(size=n), c * 0.55, c * 1.9)
            for j in range(3):                                  # the bark and the root lashings
                o = k * step + 0.35 + 0.42 * j + 0.1 * r.random()
                u = (t - o) / 0.34
                w = np.where((u > 0) & (u < 1), np.sin(np.pi * np.clip(u, 0, 1)) ** 1.4, 0)
                ph = np.cumsum(38 + 16 * np.clip(u, 0, 1) + 3 * j) / SR
                x += 0.55 * w * band(np.maximum(0, np.sin(2 * np.pi * ph)) ** 16, 420, 2600)
        return x
    return loop(wide(one))[: int(SR * secs)]


def reel_far(secs=6.4):
    """A dance behind a window: one fiddle, two feet that never stop, and a floor that gives. The tune is mine."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(411)
    b = 60 / 118 / 4                                             # sixteenths
    tune = [7, 11, 14, 11, 16, 14, 11, 9, 7, 9, 11, 7, 4, 7, 2, 4, 7, 11, 14, 16, 19, 16, 14, 11, 12, 9, 6, 9, 7, 7, 2, 2]
    x = np.zeros(n)
    k = 0
    while k * b < secs - 0.05:
        f = 220 * 2 ** ((tune[k % 32] + 0.05 * r.normal()) / 12)
        ln = int(SR * b * 1.15)
        u = np.arange(ln) / SR
        ph = np.cumsum(f * (1 + 0.004 * np.sin(2 * np.pi * 5.8 * u))) / SR
        y = (2 * (ph % 1) - 1) + 0.35 * (2 * ((ph * 1.4983) % 1) - 1)
        y = band(y + 0.10 * r.normal(size=ln), 200, 5200) * np.minimum(1, u / 0.012) * np.exp(-u * 3.2) * (1.0 if k % 4 == 0 else 0.72)
        put(x, y, k * b, 0.34)
        k += 1
    for q in range(int(secs / (2 * b))):                         # the feet: long, short, short
        for o, g in ((0.0, 1.0), (1.0, 0.55), (1.5, 0.62)):
            if q % 2 == 0:
                put(x, modes([(72, 1, 26), (118, 0.7, 34), (240, 0.35, 60)], 0.22, 1.0, 0.35, 420 + q), (q + o) * 2 * b + 0.004 * r.random(), 0.85 * g)
    x += 0.05 * band(r.normal(size=n), 250, 1500) * (1 + 0.5 * np.sin(2 * np.pi * 0.9 * t))
    y = band(x, 60, 1050)                                        # through the glass
    return inside(y, 0.5, 1500, 0.35, 43)


def iron_touch(secs=4.0):
    """Wood against a wrought-iron cross: a dry knock, then the iron goes on by itself."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    put(x, modes([(310, 1, 60), (690, 0.6, 85), (1210, 0.3, 110)], 0.4, 1.0, 0.6, 431), 0.02, 0.9)
    put(x, modes([(196, 1.0, 1.1), (207.5, 0.7, 1.2), (523, 0.55, 1.7), (884, 0.4, 2.4), (1391, 0.22, 3.6), (2230, 0.10, 6)], 3.9, 1.0, 0.2, 432), 0.025, 0.75)
    r = np.random.default_rng(433)
    x += 0.10 * band(r.normal(size=n), 2500, 8000) * np.exp(-((t - 0.45) / 0.35) ** 2)   # it hisses where it was touched
    return inside(x, 1.2, 3000, 0.25, 44)


def bow_drops(secs=2.6):
    """What was flying is not flying any more: the wind climbs, the lashings strain."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        u = t / secs
        lo, mid, hi = band(r.normal(size=n), 90, 420), band(r.normal(size=n), 400, 1400), band(r.normal(size=n), 1300, 5200)
        x = 0.7 * lo * np.minimum(1, t / 0.15) + mid * u ** 1.2 * 0.9 + hi * u ** 2.4 * 0.7
        ph = np.cumsum(34 + 70 * u ** 1.5) / SR
        x += 1.1 * band(np.maximum(0, np.sin(2 * np.pi * ph)) ** 14, 260, 2400) * np.clip((t - 0.1) / 0.2, 0, 1) * (1 - 0.3 * u)
        return x * np.minimum(1, (secs - t) / 0.03)
    return wide(one)


def flakes_melt(secs=4.0):
    """Snow on something hot: tiny, dry, one flake after the other."""
    def one(r):
        n = int(SR * secs)
        x = 0.02 * band(r.normal(size=n), 3000, 9000)
        for _ in range(int(secs * 9)):
            ln = int(SR * r.uniform(0.05, 0.22))
            u = np.arange(ln) / ln
            put(x, band(r.normal(size=ln), 2600, 9500) * (1 - u) ** 1.5 * np.minimum(1, u / 0.06), r.uniform(0, secs - 0.25), r.uniform(0.15, 0.7))
        return x
    return wide(one)


def tree_step(secs=2.0):
    """Something very heavy sets one root down: soil, then the whole trunk settles."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(395)
    x = np.zeros(n)
    put(x, modes([(41, 1, 9), (63, 0.8, 12), (97, 0.5, 20)], 0.9, 1.0, 0.5, 396), 0.02, 1.4)
    x += 0.5 * np.exp(-t / 0.10) * band(r.normal(size=n), 120, 1400)
    ph = np.cumsum(30 + 24 * np.sin(2 * np.pi * 0.8 * t + 1)) / SR
    g = np.maximum(0, np.sin(2 * np.pi * ph)) ** 18 * np.clip((t - 0.18) / 0.15, 0, 1) * np.clip((1.75 - t) / 0.7, 0, 1)
    x += 2.6 * (band(g, 180, 1100) + 0.5 * band(g, 1100, 3000))
    return inside(x, 0.6, 3600, 0.20, 41)


def twig_glass(secs=5.0):
    """Thin dry fingers on a window pane, in no hurry."""
    n = int(SR * secs)
    r = np.random.default_rng(397)
    x = np.zeros(n)
    at = 0.25
    while at < secs - 0.4:
        for k in range(r.integers(2, 5)):
            put(x, modes([(1450 + 260 * r.random(), 1, 70), (2600 + 300 * r.random(), 0.7, 90), (4300, 0.4, 130)], 0.12, 0.3, 0.5, int(r.integers(9999))), at + 0.075 * k, 0.35 + 0.4 * r.random())
        at += 0.55 + 0.7 * r.random()
    t = np.arange(n) / SR
    for a in (1.6, 3.4):                                        # and one long scratch
        e = np.clip((t - a) / 0.1, 0, 1) * np.clip((a + 0.7 - t) / 0.3, 0, 1)
        x += 0.10 * e * (0.4 + np.abs(np.sin(2 * np.pi * 31 * t)) ** 4) * band(r.normal(size=n), 2400, 6200)
    return inside(x, 0.45, 6000, 0.20, 42)


def phone_deny(secs=0.8):
    """A phone says no: two short dry shakes of its motor against a palm."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for at, ln in ((0.0, 0.085), (0.150, 0.110)):
        u = t - at
        e = np.clip(u / 0.006, 0, 1) * np.clip((ln - u) / 0.014, 0, 1) * (u > 0)
        x = np.sin(2 * np.pi * 172 * u) + 0.55 * np.sin(2 * np.pi * 344 * u + 0.4) + 0.30 * np.sin(2 * np.pi * 860 * u) + 0.16 * np.sin(2 * np.pi * 1560 * u)
        y += e * np.tanh(1.8 * x)
    return inside(y, 0.35, 5200, 0.08, 401)


def phone_open(secs=1.3):
    """A lock lets go: a tiny latch, then two soft notes, going up."""
    n = int(SR * secs)
    y = np.zeros(n)
    r = np.random.default_rng(402)
    k = int(SR * 0.05)
    c = band(r.normal(size=k) * np.exp(-np.arange(k) / SR / 0.004), 1800, 9000)
    put(y, c / np.abs(c).max(), 0.0, 0.42), put(y, c / np.abs(c).max(), 0.045, 0.26)
    for at, f, g in ((0.075, 659.3, 0.8), (0.190, 987.8, 1.0)):
        m = int(SR * 0.95)
        u = np.arange(m) / SR
        x = (np.sin(2 * np.pi * f * u) + 0.28 * np.sin(2 * np.pi * 2 * f * u) * np.exp(-u / 0.10) + 0.10 * np.sin(2 * np.pi * 3.01 * f * u) * np.exp(-u / 0.05)) * np.exp(-u / 0.26) * np.clip(u / 0.004, 0, 1)
        put(y, x, at, 0.5 * g)
    return inside(y, 0.5, 6500, 0.10, 402)


def face_wipe(secs=1.0):
    """Cloth goes slowly over skin, once, and under it something gives, like a thumb on wet clay."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(403)
    e = np.sin(np.pi * np.clip(t / 0.62, 0, 1)) ** 0.8
    a = band(r.normal(size=n), 500, 3400) * e * (0.75 + 0.25 * np.sin(2 * np.pi * 21 * t + 2 * np.sin(9 * t)))
    g = (r.random(n) < 260 / SR * (0.3 + e)) * r.random(n)
    k = np.exp(-np.arange(int(SR * 0.012)) / SR / 0.0025) * np.sin(2 * np.pi * 620 * np.arange(int(SR * 0.012)) / SR)
    w = band(np.convolve(g, k)[:n] * e, 220, 1900)
    y = a / np.abs(a).max() * 0.8 + 0.75 * w / (np.abs(w).max() + 1e-9)
    return inside(y * np.clip((secs - t) / 0.08, 0, 1), 0.4, 4200, 0.12, 403)


def satin_slip(secs=2.6):
    """A satin bow is pulled open: the loops give, one after the other, then the ribbon runs, long and soft, off a neck."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(421)
    e = 0.55 * np.clip(t / 0.05, 0, 1) * np.exp(-((t - 0.10) / 0.10) ** 2) + 0.75 * np.exp(-((t - 0.42) / 0.075) ** 2)
    u = np.clip((t - 0.62) / 1.45, 0, 1)
    e = e + 0.62 * np.sin(np.pi * u ** 0.75) ** 0.8 * (u > 0) * (u < 1)
    f = 1 + 0.35 * u
    x = band(r.normal(size=n), 1400, 5200) * e * (0.80 + 0.20 * np.sin(2 * np.pi * np.cumsum(38 * f) / SR)) + 0.45 * band(r.normal(size=n), 5200, 11000) * e ** 1.4
    x = x + 0.35 * band(r.normal(size=n), 260, 900) * np.exp(-((t - 0.42) / 0.05) ** 2)
    put(x, 0.6 * band(r.normal(size=int(0.10 * SR)), 900, 7000) * np.exp(-np.arange(int(0.10 * SR)) / SR / 0.018), 2.10)          # the end lets go
    return inside(x, 0.45, 5200, 0.20, 421)


def satin_tie(secs=3.2):
    """Fingers make a bow: cross, through, two loops, and a small firm tug."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(422)
    e = np.zeros(n)
    for a, w, g in ((0.18, 0.09, 0.5), (0.52, 0.07, 0.7), (0.95, 0.12, 0.5), (1.42, 0.08, 0.8), (1.85, 0.10, 0.6), (2.42, 0.045, 1.2), (2.56, 0.05, 0.9)):
        e += g * np.exp(-((t - a) / w) ** 2)
    x = band(r.normal(size=n), 1200, 4800) * e + 0.4 * band(r.normal(size=n), 4800, 10000) * e ** 1.5
    return inside(x, 0.45, 4600, 0.20, 422)


def shears_snip(secs=2.9):
    """Old steel scissors, three cuts through hair."""
    n = int(SR * secs)
    r = np.random.default_rng(423)
    x = np.zeros(n)
    for k, at in enumerate((0.12, 0.99, 1.86)):
        m = int(0.20 * SR)
        q = np.arange(m) / SR
        g = np.clip(q / 0.15, 0, 1) ** 1.5 * (q < 0.155)
        put(x, 0.35 * band(r.normal(size=m), 2600, 9000) * g * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * (90 + 260 * q) * q))), at)      # blades, and hair between them
        put(x, modes([(2350, 0.7, 30), (3720, 1.0, 26), (5480, 0.6, 34), (7900, 0.35, 50)], 0.30, 0.55, 0.9, 430 + k), at + 0.155)
        put(x, 0.12 * band(r.normal(size=m), 1800, 6000) * np.exp(-((q - 0.10) / 0.05) ** 2), at + 0.40)
    return inside(x, 0.40, 5200, 0.22, 423)


def roll_drums(secs=9.0):
    """Many side drums far away on a wet square, one long roll that grows, and stops."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(424)
    x = np.zeros(n)
    m = int(0.16 * SR)
    q = np.arange(m) / SR
    stop = secs - 1.9
    for d in range(7):                                          # seven drummers, never quite together
        f0, at = r.uniform(165, 205), r.uniform(0, 0.03)
        k = 0
        while at < stop:
            h = np.sin(2 * np.pi * f0 * q * (1 + 0.25 * np.exp(-q * 60))) * np.exp(-q * 34) + 0.65 * band(r.normal(size=m), 700, 4200) * np.exp(-q * 42)
            put(x, h, at + 0.004 * r.normal() + 0.01, (0.30 + 0.70 * (at / stop) ** 1.3) * (1.25 if k % 8 == 0 else 1) * r.uniform(0.7, 1.0))
            at += 0.0625
            k += 1
    x = x + 0.0 * t
    return room(np.tanh(x / 4), 1.7, 1300, 0.62, 424)[:n]


def crowd_low(secs=11.0):
    """A few hundred people who talk low, in the open."""
    n = int(SR * (secs + 1))
    t = np.arange(n) / SR

    def one(r):
        x = np.zeros(n)
        for k in range(46):
            f0 = r.uniform(85, 135) if k % 3 else r.uniform(165, 230)
            syl = np.interp(t, np.cumsum(r.uniform(0.10, 0.30, 120)), r.uniform(0, 1, 120) ** 1.6 * (r.random(120) < 0.72))
            ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.06 * np.sin(2 * np.pi * r.uniform(0.3, 1.1) * t + 6 * r.random()))) / SR
            src = sum(np.sin(j * ph + j) / j ** 0.9 for j in range(1, 12))
            a = r.uniform(380, 760)
            x += syl * (band(src, a * 0.8, a * 1.25) + 0.45 * band(src, a * 2.0, a * 2.9)) * r.uniform(0.4, 1)
        return x + 0.10 * np.abs(x).max() * band(r.normal(size=n), 250, 1800)
    y = wide(one, (425, 426))
    y = np.stack([room(y[:, k] / np.abs(y).max(), 1.3, 1500, 0.55, 425 + k)[:n, k] for k in (0, 1)], 1)
    return loop(y, 1.0)


def save(name, y, peak):
    y = y / np.abs(y).max() * peak
    n = int(0.02 * SR)
    y[-n:] *= np.linspace(1, 0, n)[:, None]
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        wavfile.write(f.name, SR, (y * 32767).astype(np.int16))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f.name, "-b:a", "160k", str(OUT / f"{name}.mp3")], check=True)
    print(name, round(len(y) / SR, 2), "s", "rms", round(20 * np.log10(np.sqrt((y ** 2).mean())), 1))


RINGSET = dict(phone_buzz=(phone_buzz, 0.70), kitchen_tap=(kitchen_tap, 0.55), ward_quiet=(ward_quiet, 0.45), ring_stone=(ring_stone, 0.70))
MASKSET = dict(higurashi=(higurashi, 0.55), lamp_buzz=(lamp_buzz, 0.45), lamp_on=(lamp_tick, 0.75), lamp_off=(lambda: lamp_tick(False), 0.75), shears_slow=(shears_snip, 0.75), shears_fast=(lambda: shears_snip(0.8, False), 0.80),
               mask_cloth=(mask_cloth, 0.60), hat_drop=(hat_drop, 0.65), screw_lock=(screw_lock, 0.70), school_steps=(school_steps, 0.65))
SEASET = dict(ship_bell=(ship_bell, 0.60), oar_row=(oar_row, 0.62), flag_gale=(flag_gale, 0.72), fog_horn=(fog_horn, 0.62), pencil=(pencil, 0.55), cape_sea=(cape_sea, 0.70), ship_under=(ship_under, 0.70))
ROADSET = dict(cabin_road=(cabin_road, 0.62), truck_rumble=(truck_rumble, 0.70), beam_flash=(beam_flash, 0.80), belt_chime=(belt_chime, 0.55), latch_open=(lambda: car_latch(False), 0.75), latch_shut=(lambda: car_latch(True), 0.85), corn_night=(corn_night, 0.55),
               floor_it=(floor_it, 0.75), gravel_stop=(gravel_stop, 0.75))

RAILSET = dict(xing_bell=(xing_bell, 0.50), train_horn=(train_horn, 0.72), freight_pass=(freight_pass, 0.78), belt_click=(belt_click, 0.72), spring_sink=(spring_sink, 0.70), spring_up=(lambda: spring_sink(up=True, seed=8), 0.68),
               powder_shake=(powder_shake, 0.60), hand_pats=(hand_pats, 0.72), hand_pats2=(lambda: hand_pats(1.6, [0.02 + 0.085 * k for k in range(10)], 9), 0.72), tyre_creep=(tyre_creep, 0.55), brake_ratchet=(brake_ratchet, 0.70),
               gear_shift=(gear_shift, 0.70), school_bell=(school_bell, 0.60), palm_glass=(palm_glass, 0.65))
BRICKSET = dict(brick_set=(brick_set, 0.75), brick_drag=(brick_drag, 0.62), clay_crack=(clay_crack, 0.55))
RIBBONSET = dict(satin_slip=(satin_slip, 0.62), satin_tie=(satin_tie, 0.55), shears_snip=(shears_snip, 0.62), roll_drums=(roll_drums, 0.72), crowd_low=(crowd_low, 0.55))
CANOESET = dict(air_row=(air_row, 0.60), reel_far=(reel_far, 0.62), iron_touch=(iron_touch, 0.75), bow_drops=(bow_drops, 0.80), flakes_melt=(flakes_melt, 0.45))
PHONESET = dict(phone_deny=(phone_deny, 0.62), phone_open=(phone_open, 0.55), face_wipe=(face_wipe, 0.62))
CRYSET = dict(tree_cry=(tree_cry, 0.85), sash_down=(sash_down, 0.78), tree_step=(tree_step, 0.80), twig_glass=(twig_glass, 0.55))
HOTELSET = dict(desk_bell=(desk_bell, 0.55), coach=(coach, 0.65), wall_rip=(wall_rip, 0.80), page_rip=(page_rip, 0.72), palm_wet=(palm_wet, 0.62), wall_push=(wall_push, 0.70), hall_run=(hall_run, 0.72))
PAPERSET = dict(steel_three=(steel_three, 0.85), env_slide=(env_slide, 0.62), paper_bride=(paper_bride, 0.80), thread_pull=(thread_pull, 0.75), broom_tile=(broom_tile, 0.60))
HOOKSET = dict(keys_jingle=(keys_jingle, 0.62), keys_small=(lambda: keys_jingle(0.9, 37, 9), 0.50), key_lock=(key_lock, 0.72), door_three=(door_three, 0.85), clock_room=(clock_room, 0.55), pool_vault=(pool_vault, 0.60), sponge_rub=(sponge_rub, 0.50))
LIFTSET = dict(lift_ride=(lift_ride, 0.60), lift_ding=(lift_ding, 0.62), lift_btn=(lift_btn, 0.72), btn_many=(btn_many, 0.72), orange_roll=(orange_roll, 0.72))


# ---------------------------------------------------------------- El Cadejo: a goat's hoof on wet stone
def _hoof(seed, hard=1.0):
    """Two small toes of horn that land a few milliseconds apart: dry, bright, short."""
    r = np.random.default_rng(seed)
    n = int(0.30 * SR)
    x = np.zeros(n)
    for k, (dt, g) in enumerate(((0.0, 1.0), (r.uniform(0.009, 0.017), 0.72))):
        f = r.uniform(0.94, 1.07)
        q = modes([(1180 * f, 1.0, 0.016), (1930 * f, 0.75, 0.012), (3150 * f, 0.55, 0.008), (4700 * f, 0.30, 0.005), (410 * f, 0.55, 0.022)], 0.26, 1.0, 0.55, seed * 7 + k)
        put(x, q / np.abs(q).max(), dt, g * hard)
    return x / np.abs(x).max()


def hoof_click(seed=451):
    n = int(1.0 * SR)
    y = np.zeros((n, 2))
    for k in (0, 1):
        x = np.zeros(n)
        put(x, _hoof(seed), 0.02, 1.0)
        w = room(x, 0.9, 3600, 0.30, seed + k)[:n]
        y[:, k] = (w if w.ndim == 1 else w[:, k])
    return y


def _hooves(secs, beats, seed, wet):
    """beats: (time, strength) of every foot."""
    n = int(secs * SR)
    x = np.zeros(n)
    for i, (t, g) in enumerate(beats):
        if t < secs - 0.35:
            put(x, _hoof(seed + i % 9), t, g)
    y = np.zeros((n, 2))
    for k in (0, 1):
        w = room(x, 0.9, 3200, wet, seed + k)[:n]
        y[:, k] = (w if w.ndim == 1 else w[:, k])
    return y


def hoof_walk():
    """Two animals with hooves, walking; not quite in step with each other."""
    r = np.random.default_rng(45)
    b = [(0.05 + 0.315 * i + r.uniform(-0.018, 0.018), r.uniform(0.55, 1.0)) for i in range(26)] + [(0.17 + 0.342 * i + r.uniform(-0.02, 0.02), r.uniform(0.30, 0.62)) for i in range(24)]
    return _hooves(8.0, sorted(b), 460, 0.34)


def hoof_one():
    """One of them, slower."""
    r = np.random.default_rng(46)
    return _hooves(8.0, [(0.05 + 0.36 * i + r.uniform(-0.02, 0.02), r.uniform(0.6, 1.0)) for i in range(22)], 480, 0.34)


def hoof_rush():
    r = np.random.default_rng(47)
    b, t = [], 0.04
    while t < 1.5:
        for d in (0.0, 0.055, 0.15, 0.20):
            b.append((t + d + r.uniform(-0.006, 0.006), (0.55 + 0.45 * t / 1.5) * r.uniform(0.8, 1.0)))
        t += 0.33
    return _hooves(2.0, b, 500, 0.26)


CADEJOSET = dict(hoof_click=(hoof_click, 0.80), hoof_walk=(hoof_walk, 0.70), hoof_one=(hoof_one, 0.70), hoof_rush=(hoof_rush, 0.80))


# ---------------------------------------------------------------- Hamelin: what a deaf boy feels through a step, and the one thing he ever hears
def _pipe(notes, secs, breath=0.10, seed=3):
    """A wooden pipe. notes: (at, length, Hz). It breathes, it bends into every tone a little from below."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    x = np.zeros(n)
    for i, (at, ln, f) in enumerate(notes):
        k = int(SR * (ln + 0.09))
        t = np.arange(k) / SR
        env = np.minimum(1, t / 0.045) * np.clip((ln + 0.09 - t) / 0.09, 0, 1)
        vib = 0.0055 * np.clip((t - 0.22) / 0.35, 0, 1) * np.sin(2 * np.pi * 5.1 * t + i)
        fr = f * (1 - 0.022 * np.exp(-t * 30) + vib)
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = np.sin(ph) + 0.30 * np.sin(2 * ph + 0.4) + 0.13 * np.sin(3 * ph + 1.1) + 0.035 * np.sin(4 * ph)
        ch = band(r.normal(size=k), 900, 2600) * np.exp(-t * 55) * 0.55
        w = band(r.normal(size=k), f * 0.96, min(9000, f * 2.2)) * breath
        put(x, (y * (0.9 + 0.1 * np.sin(2 * np.pi * 5.1 * t + i)) + w + ch) * env, at)
    return x


def piper_song(secs=13.0):
    """A little dance in D dorian, six beats to the bar; the last tone is not the one you wait for."""
    D4 = 587.33
    s = lambda k: D4 * 2 ** (k / 12)                             # noqa: E731
    q = 0.235
    tune = [(0, 2), (3, 1), (7, 2), (5, 1), (3, 2), (2, 1), (3, 2), (0, 1), (-2, 2), (2, 1), (0, 3), (7, 2), (9, 1), (10, 2), (9, 1), (7, 2), (5, 1), (7, 3), (3, 2), (5, 1), (7, 1), (5, 1), (3, 1), (2, 2), (-2, 1), (0, 3), (12, 2), (10, 1), (9, 2), (7, 1), (2, 6)]
    at, N = 0.02, []
    for k, b in tune:
        N.append((at, b * q * 0.93, s(k)))
        at += b * q
    x = _pipe(N, secs)
    return room(x[:int(SR * (secs - 0.1))], 2.4, 2600, 0.42, 5)[:int(SR * secs)]


def felt_crowd(secs=10.0):
    """A hundred and thirty children skipping past: no sound, only the stone under him."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n)
        for k in range(int(secs * 26)):
            t = np.arange(int(SR * 0.22)) / SR
            f = r.uniform(38, 74)
            put(x, np.sin(2 * np.pi * f * t * (1 - 0.6 * t)) * np.exp(-t * 26) * np.minimum(1, t / 0.006), (round(r.uniform(0, secs) * 3.1) / 3.1 + r.normal() * 0.035) % (secs - 0.3), r.uniform(0.25, 1.0))
        return band(x, 28, 150)
    return loop(wide(one), 0.8)


def felt_rats(secs=9.0):
    """Ten thousand small feet, felt with the palm of a hand."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = band(r.normal(size=n), 55, 170) * (0.55 + 0.45 * np.abs(band(r.normal(size=n), 5, 13)) * 9)
        return x * (1 + 0.25 * np.sin(2 * np.pi * 0.31 * t))
    return loop(wide(one), 0.9)


def felt_bell(secs=7.0):
    """A bell nobody has to hear: it comes up through the wall, once every swing."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n)
        for k in range(7):
            t = np.arange(int(SR * 2.4)) / SR
            put(x, (np.sin(2 * np.pi * 58.0 * t) + 0.6 * np.sin(2 * np.pi * 58.7 * t + 1) + 0.25 * np.sin(2 * np.pi * 116.4 * t)) * np.exp(-t * 1.7) * np.minimum(1, t / 0.05), 0.12 + 0.95 * k, 1.0 if k % 2 == 0 else 0.7)
        return band(x, 30, 190)
    return wide(one)


def felt_hill(secs=7.0):
    """The hill moves: the ground does not stop shaking."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = band(r.normal(size=n), 24, 95) + 0.7 * band(r.normal(size=n), 60, 240) * (np.abs(band(r.normal(size=n), 2, 9)) * 7)
        return x * np.minimum(1, t / 0.4) * np.clip((secs - t) / 1.2, 0, 1)
    return wide(one)


HAMELNSET = dict(piper_song=(piper_song, 0.80), felt_crowd=(felt_crowd, 0.80), felt_rats=(felt_rats, 0.70), felt_bell=(felt_bell, 0.80), felt_hill=(felt_hill, 0.85))


# ---------------------------------------------------------------- EP47: pennies on a window sill
CENT = [(2350, 0.35, 26), (4180, 1.0, 20), (6120, 0.75, 24), (8900, 0.45, 32), (11800, 0.22, 44)]


def _cent(seed, force=1.0, secs=0.5, soft=1.0):
    """A copper penny touches wood."""
    r = np.random.default_rng(seed)
    y = modes([(f * r.uniform(0.96, 1.04), g, d * soft) for f, g, d in CENT], secs, 0.30 * force, 0.5, seed)
    return y + modes([(410 * r.uniform(0.9, 1.1), 0.9, 60), (930, 0.5, 80)], secs, 0.45 * force, 0.3, seed + 1)


def coin_slide(secs=0.80):
    """A claw drags a penny over old wood."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        e = np.interp(t, (0, 0.03, 0.10, 0.34, 0.42, secs), (0, 0.5, 1.0, 0.8, 0.0, 0.0))
        x = (band(r.normal(size=n), 1500, 7200) * 0.8 + band(r.normal(size=n), 260, 900) * 1.3) * e * (1 + 0.8 * np.abs(band(r.normal(size=n), 20, 60)) * 7) * 0.30
        put(x, _cent(int(r.integers(1, 999)), 0.55, 0.3), 0.004)
        put(x, _cent(int(r.integers(1, 999)), 0.30, 0.3), 0.40)
        return x
    return inside(one(np.random.default_rng(4701)), secs, 5200, 0.10, 4701)


def coin_set(secs=0.60):
    x = np.zeros(int(SR * secs))
    put(x, _cent(4711, 1.0, 0.4), 0.004), put(x, _cent(4712, 0.35, 0.3), 0.075)
    return inside(x, secs, 5200, 0.12, 4702)


def coins_hop(secs=1.2):
    """Somebody walks into the window sill and thirteen small things jump."""
    r = np.random.default_rng(4720)
    x = np.zeros(int(SR * secs))
    put(x, modes([(92, 1.0, 16), (171, 0.7, 22), (330, 0.4, 34)], 0.7, 1.4, 0.4, 4721), 0.004)
    for k in range(22):
        put(x, _cent(4722 + k, r.uniform(0.25, 0.8), 0.4), 0.05 + 0.50 * r.random() ** 1.5)
    return inside(x, secs, 4800, 0.14, 4703)


def coin_fall(secs=2.9):
    """Off the edge, on the boards, round in a curve, through the gap, and into the mud."""
    r = np.random.default_rng(4730)
    n = int(SR * secs)
    x = np.zeros(n)
    at, dt, g = 0.42, 0.26, 1.0
    while dt > 0.05:
        put(x, _cent(int(at * 1000), g, 0.45), at)
        at, dt, g = at + dt, dt * 0.62, g * 0.66
    t = np.arange(n) / SR
    roll = band(r.normal(size=n), 900, 6200) * (0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(np.interp(t, (1.0, 1.85), (17, 8))) / SR)) * np.interp(t, (0.95, 1.10, 1.70, 1.86, 1.88), (0, 0.32, 0.22, 0.12, 0))
    x = x + 0.55 * roll
    put(x, _cent(4741, 0.55, 0.3), 1.87)
    m = int(SR * 0.35)
    u = np.arange(m) / SR
    plop = np.sin(2 * np.pi * np.cumsum(np.interp(u, (0, 0.05, 0.16), (150, 95, 190))) / SR) * np.exp(-u * 17) + 0.5 * band(r.normal(size=m), 300, 1500) * np.exp(-u * 42)
    put(x, plop, 2.34, 0.55)
    return inside(x, secs, 4600, 0.13, 4704)


def button_rip(secs=0.90):
    """Three threads give, one after the other."""
    r = np.random.default_rng(4750)
    n = int(SR * secs)
    x = np.zeros(n)
    t = np.arange(n) / SR
    x += band(r.normal(size=n), 500, 3800) * np.interp(t, (0, 0.10, 0.40, 0.46, 0.5), (0, 0.10, 0.26, 0.05, 0)) * (1 + 0.9 * np.sin(2 * np.pi * 31 * t))
    for at, g in ((0.27, 0.5), (0.36, 0.7), (0.45, 1.2)):
        m = int(SR * 0.10)
        u = np.arange(m) / SR
        put(x, band(r.normal(size=m), 700, 7600) * np.exp(-u * 70) + 0.5 * np.sin(2 * np.pi * 240 * u) * np.exp(-u * 60), at, g)
    return inside(x, secs, 5200, 0.08, 4705)


def egg_tap(secs=0.70):
    """An egg is put down on a kitchen table."""
    x = np.zeros(int(SR * secs))
    put(x, modes([(760, 0.8, 62), (1430, 0.6, 75), (2520, 0.35, 95), (170, 0.9, 40)], 0.4, 0.8, 0.25, 4761), 0.004)
    put(x, modes([(820, 0.6, 70), (1510, 0.4, 85)], 0.3, 0.25, 0.15, 4762), 0.070)
    return inside(x, secs, 4200, 0.16, 4706)


def clock_run(secs=3.0):
    """A wall clock whose hands are in a hurry: the ticks run into each other."""
    def one(r):
        n = int(SR * secs)
        x, at, k = np.zeros(n), 0.02, 0
        while at < secs - 0.1:
            put(x, modes([(1900 if k % 2 else 2350, 1.0, 95), (3600, 0.5, 130), (640, 0.5, 60)], 0.12, 0.5, 0.4, 4770 + k % 7), at)
            at += float(np.interp(at, (0, 0.5, 2.4, 3.0), (0.20, 0.055, 0.055, 0.22)))
            k += 1
        return x
    return inside(one(np.random.default_rng(4707)), secs, 4800, 0.14, 4707)


BAYOUSET = dict(coin_slide=(coin_slide, 0.70), coin_set=(coin_set, 0.75), coins_hop=(coins_hop, 0.82), coin_fall=(coin_fall, 0.78), button_rip=(button_rip, 0.72), egg_tap=(egg_tap, 0.72), clock_run=(clock_run, 0.62))


# ---------------------------------------------------------------- EP48: a garden in the north of England, and what lies under the green
def _drop(seed, hz=900.0, soft=1.0):
    """One drop falls into still water: a tick, and the bubble that rises in pitch."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.22)
    t = np.arange(n) / SR
    f = hz * (1 + 1.6 * np.clip(t / 0.05, 0, 1) ** 2)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 34) * np.clip(t / 0.003, 0, 1) + 0.18 * soft * band(r.normal(size=n), 1500, 7000) * np.exp(-t * 160)


def _slosh(n, r, lo, hi, rate):
    """Water that moves: noise whose strength wanders."""
    x = band(r.normal(size=n), lo, hi)
    g = np.abs(np.interp(np.arange(n), np.linspace(0, n, max(4, int(n / SR * rate))), r.uniform(0.1, 1.0, max(4, int(n / SR * rate)))))
    return x * g


def mere_day(secs=14.03):
    """Wind in a hedge, far rooks, one small bird who thinks it is a nice day."""
    def one(r):
        n = int(SR * (secs + 2))
        t = np.arange(n) / SR
        x = 0.55 * _slosh(n, r, 180, 900, 0.8) + 0.30 * _slosh(n, r, 1200, 4200, 1.3)
        q = np.random.default_rng(4811)                         # the bird sings the same song in both ears
        at = 1.1
        while at < secs - 1.5:
            for k in range(int(q.integers(3, 6))):
                m = int(SR * q.uniform(0.07, 0.17))
                u = np.arange(m) / m
                f = q.uniform(2300, 3400) * (1 + q.uniform(-0.16, 0.20) * u + 0.03 * np.sin(2 * np.pi * q.uniform(3, 7) * u))
                put(x, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u) ** 1.2, at, 0.075 * q.uniform(0.6, 1.0))
                at += m / SR + q.uniform(0.03, 0.12)
            at += q.uniform(1.4, 3.0)
        for at in (3.4, 3.95, 9.8, 10.4, 11.0):                 # rooks
            m = int(SR * 0.30)
            u = np.arange(m) / SR
            c = band(np.sign(np.sin(2 * np.pi * (165 - 60 * u) * u * 1.0)) * (1 + 0.6 * np.sin(2 * np.pi * 71 * u)) + 0.6 * q.normal(size=m), 500, 1900)
            put(x, c * np.interp(u, (0, 0.03, 0.18, 0.30), (0, 1, 0.7, 0)), at, 0.10)
        return x
    return loop(wide(one, (4801, 4802)), 2.0)


def ball_kick(secs=1.0):
    """A rubber ball and a small shoe."""
    r = np.random.default_rng(4820)
    x = np.zeros(int(SR * secs))
    m = int(SR * 0.35)
    u = np.arange(m) / SR
    put(x, np.sin(2 * np.pi * np.cumsum(np.interp(u, (0, 0.03, 0.2), (240, 150, 128))) / SR) * np.exp(-u * 17) + 0.55 * np.sin(2 * np.pi * 690 * u) * np.exp(-u * 32) + 0.6 * band(r.normal(size=m), 500, 4200) * np.exp(-u * 95), 0.012)
    return inside(x, secs, 4200, 0.06, 4821)


def ball_plop(secs=1.8):
    """It comes down on what ought to be grass. Grass doesn't make that sound."""
    r = np.random.default_rng(4830)
    n = int(SR * secs)
    x = np.zeros(n)
    m = int(SR * 0.6)
    u = np.arange(m) / SR
    put(x, 1.0 * np.sin(2 * np.pi * np.cumsum(np.interp(u, (0, 0.05, 0.16, 0.6), (165, 92, 210, 230))) / SR) * np.exp(-u * 12) + 0.75 * band(r.normal(size=m), 260, 2600) * np.exp(-u * 26), 0.012)
    for k in range(16):
        put(x, _drop(4831 + k, r.uniform(700, 1700)), 0.14 + 1.0 * r.random() ** 1.4, r.uniform(0.05, 0.22))
    return inside(x, secs, 4600, 0.08, 4832)


def brick_splash(secs=4.0):
    """A brick into deep water: the slap, the hollow behind it, everything that comes down again, and the green that closes."""
    r = np.random.default_rng(4840)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    m = int(SR * 1.1)
    u = np.arange(m) / SR
    put(x, 1.1 * band(r.normal(size=m), 200, 5200) * np.exp(-u * 13) + 0.55 * band(r.normal(size=m), 1800, 9000) * np.exp(-u * 8), 0.010)
    put(x, 1.5 * np.sin(2 * np.pi * np.cumsum(np.interp(u, (0, 0.06, 0.20, 0.5), (120, 58, 118, 150))) / SR) * np.exp(-u * 7.5), 0.030)       # the hole snaps shut
    for k in range(54):
        put(x, _drop(4841 + k, r.uniform(420, 1500)), 0.25 + 1.5 * r.random() ** 1.25, r.uniform(0.08, 0.42))
    x += 0.28 * _slosh(n, r, 220, 1700, 5) * np.interp(t, (0.1, 0.5, 1.4, 2.4), (0, 1, 0.4, 0))
    fizz = band(r.normal(size=n), 3000, 9500) * (r.random(n) > 0.9985).astype(float)
    k_ = np.exp(-np.arange(int(SR * 0.004)) / (SR * 0.0011))
    fizz = np.convolve((r.random(n) > 0.9990).astype(float) * r.uniform(0.2, 1, n), k_ * r.normal(size=len(k_)), "same")
    x += 0.55 * band(fizz, 1200, 9000) * np.interp(t, (0.5, 1.1, 2.6, 3.6), (0, 1, 0.7, 0))                                                  # ten thousand little leaves find their places
    return inside(x, secs, 5200, 0.07, 4842)


def pull_under(secs=2.4):
    """Something takes it by both sides and goes down."""
    r = np.random.default_rng(4850)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    m = int(SR * 0.75)
    u = np.arange(m) / SR
    put(x, 1.2 * np.sin(2 * np.pi * np.cumsum(np.interp(u, (0, 0.25, 0.5, 0.75), (210, 74, 52, 130))) / SR) * np.interp(u, (0, 0.05, 0.45, 0.75), (0, 0.8, 1, 0)), 0.30)
    x += 0.35 * _slosh(n, r, 180, 1200, 9) * np.interp(t, (0.1, 0.4, 0.95, 1.6), (0, 1, 0.8, 0))
    at = 1.02
    for k in range(11):                                         # and what was in there comes up
        m = int(SR * 0.11)
        u = np.arange(m) / SR
        f0 = r.uniform(150, 330)
        put(x, np.sin(2 * np.pi * np.cumsum(f0 * (1 + 7 * u)) / SR) * np.sin(np.pi * np.clip(u / 0.11, 0, 1)) ** 0.7, at, r.uniform(0.25, 0.6) * (1 - 0.06 * k))
        at += r.uniform(0.045, 0.17)
    return inside(x, secs, 3600, 0.10, 4851)


def wet_rise(secs=2.6):
    """It comes up slowly and lets the water run off."""
    r = np.random.default_rng(4860)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 0.55 * _slosh(n, r, 240, 1500, 7) * np.interp(t, (0, 0.8, 1.6, 2.5), (0, 1, 0.55, 0))
    for k in range(34):
        put(x, _drop(4861 + k, r.uniform(500, 1500)), 0.55 + 1.8 * r.random(), r.uniform(0.08, 0.30))
    return inside(x, secs, 4200, 0.09, 4862)


def swim_under(secs=3.0):
    """Nothing to see. A slow push of water, and another."""
    r = np.random.default_rng(4870)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 50, 420) * (0.25 + np.clip(np.sin(2 * np.pi * (0.75 * t + 0.10 * t * t)), 0, 1) ** 1.5) * np.interp(t, (0, 0.4, 2.4, 3.0), (0, 1, 1, 0))
    return inside(x, secs, 1400, 0.10, 4871)


def wet_fingers(secs=1.6):
    """Four long wet fingers close on a painted board, one after the other."""
    r = np.random.default_rng(4880)
    x = np.zeros(int(SR * secs))
    for k, at in enumerate((0.10, 0.27, 0.43, 0.60)):
        put(x, modes([(190 + 14 * k, 1.0, 34), (410 + 22 * k, 0.6, 48), (980, 0.3, 70)], 0.4, 1.0, 0.35, 4881 + k), at, 0.8 + 0.1 * k)
        m = int(SR * 0.10)
        u = np.arange(m) / SR
        put(x, band(r.normal(size=m), 900, 5200) * np.exp(-u * 55), at + 0.004, 0.45)
    m = int(SR * 0.55)
    u = np.arange(m) / m
    put(x, modes([(143, 1.0, 9), (288, 0.6, 13), (455, 0.3, 17)], 0.55, 0.0, 0.0, 4889) * 0.4 + band(r.normal(size=m), 200, 900) * np.sin(np.pi * u) ** 2 * 0.22 * (1 + 0.8 * np.sin(2 * np.pi * 27 * u)), 0.82)      # the bed gives a little
    return inside(x, secs, 4400, 0.12, 4882)


def tub_drip(secs=10.0):
    """A tiled bathroom. The tap isn't quite shut."""
    def one(r):
        n = int(SR * (secs + 2))
        x = 0.05 * band(r.normal(size=n), 90, 420)
        for k, at in enumerate((0.7, 3.1, 5.55, 7.9, 10.2)):
            put(x, _drop(4890 + k, 760 + 40 * (k % 3)), at, 0.9)
        return room(x, secs + 2, 5200, 0.55, int(r.integers(1, 9999)))[:n] if x.ndim == 1 else x
    y = one(np.random.default_rng(4891))
    return loop(y, 2.0)


def wet_grin(secs=2.2):
    """Lips that haven't been opened for a long time."""
    r = np.random.default_rng(4900)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    at = 0.10
    while at < 1.45:                                            # it peels
        m = int(SR * 0.030)
        u = np.arange(m) / SR
        put(x, (band(r.normal(size=m), 700, 4600) + 0.7 * np.sin(2 * np.pi * r.uniform(420, 900) * (1 + 9 * u) * u)) * np.exp(-u * 150), at, r.uniform(0.35, 1.0) * float(np.interp(at, (0.1, 0.7, 1.45), (0.5, 1.0, 0.45))))
        at += r.uniform(0.018, 0.095)
    x += 0.10 * band(r.normal(size=n), 250, 1500) * np.interp(t, (0.1, 0.9, 1.6), (0, 1, 0))
    for k, at in enumerate((1.62, 1.68)):
        put(x, modes([(1250, 1.0, 85), (2380, 0.6, 110), (520, 0.4, 60)], 0.2, 0.7, 0.3, 4901 + k), at, 0.75 - 0.3 * k)
    return inside(x, secs, 5200, 0.16, 4903)


def ball_stone(secs=1.2):
    """A wet ball, put down gently on stone in the night. It rocks once."""
    x = np.zeros(int(SR * secs))
    for k, (at, g) in enumerate(((0.012, 1.0), (0.21, 0.45), (0.34, 0.20))):
        put(x, modes([(148, 1.0, 26), (690, 0.35, 45), (310, 0.4, 36)], 0.35, 0.6, 0.30, 4910 + k), at, g)
    for k in range(5):
        put(x, _drop(4915 + k, 900 + 90 * k), 0.42 + 0.14 * k, 0.20)
    return inside(x, secs, 3800, 0.10, 4911)


def ball_truck(secs=2.2):
    """Rubber on a steel load bed, twice, and it rolls against the side."""
    r = np.random.default_rng(4920)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k, (at, g) in enumerate(((0.012, 1.0), (0.46, 0.55), (0.76, 0.30), (0.95, 0.16))):
        put(x, modes([(118, 1.0, 11), (214, 0.8, 14), (391, 0.5, 19), (640, 0.3, 26), (150, 0.8, 24)], 0.7, 0.8, 0.35, 4921 + k), at, g)
    x += 0.16 * band(r.normal(size=n), 120, 900) * np.interp(t, (1.0, 1.15, 1.7, 1.9), (0, 1, 0.6, 0)) * (1 + 0.5 * np.sin(2 * np.pi * 9 * t))
    return inside(x, secs, 3800, 0.08, 4922)


MERESET = dict(mere_day=(mere_day, 0.60), ball_kick=(ball_kick, 0.85), ball_plop=(ball_plop, 0.82), brick_splash=(brick_splash, 0.90), pull_under=(pull_under, 0.85), wet_rise=(wet_rise, 0.72), swim_under=(swim_under, 0.75), wet_fingers=(wet_fingers, 0.80),
               tub_drip=(tub_drip, 0.70), wet_grin=(wet_grin, 0.75), ball_stone=(ball_stone, 0.80), ball_truck=(ball_truck, 0.85))


def _heel(seed, force=1.0, floor="cement", gap=0.082):
    """A thin heel, and after it the sole: ko-i."""
    r = np.random.default_rng(seed)
    q = r.uniform(0.97, 1.03)
    if floor == "cement":
        a = modes([(1180 * q, 1.0, 62), (2040 * q, 0.75, 85), (3310 * q, 0.42, 120), (640 * q, 0.70, 48), (4600 * q, 0.20, 160)], 0.30, force, 0.55, seed)
        b = modes([(410 * q, 0.9, 55), (870 * q, 0.5, 75), (1650 * q, 0.22, 110)], 0.30, 0.42 * force, 0.40, seed + 1)
    else:                                                       # earth that a thousand feet have made hard
        a = modes([(520 * q, 1.0, 75), (960 * q, 0.45, 95), (210 * q, 0.9, 45)], 0.30, force, 0.55, seed)
        b = modes([(230 * q, 0.9, 50), (480 * q, 0.35, 80)], 0.30, 0.45 * force, 0.70, seed + 1)
        k = band(r.normal(size=int(SR * 0.16)), 900, 5200) * np.exp(-np.arange(int(SR * 0.16)) / SR * 32)
        b[:len(k)] += 0.10 * force * k
    x = np.zeros(int(SR * 0.6))
    put(x, a, 0.004), put(x, b, 0.004 + gap)
    return x


def heel_one(secs=1.3):
    """Koi. A long room with a cement floor."""
    x = np.zeros(int(SR * secs))
    put(x, _heel(4900), 0.0)
    return inside(x, secs, 3600, 0.34, 4901)


def heel_two(secs=1.3):
    """Koi. The other foot."""
    x = np.zeros(int(SR * secs))
    put(x, _heel(4910, 0.92, gap=0.074), 0.0)
    return inside(x, secs, 3400, 0.34, 4911)


def heel_dust(secs=0.9):
    """The same shoes in the yard."""
    x = np.zeros(int(SR * secs))
    put(x, _heel(4920, 1.0, "dust", 0.090), 0.0)
    return inside(x, secs, 2600, 0.07, 4921)


def heel_dust2(secs=0.9):
    x = np.zeros(int(SR * secs))
    put(x, _heel(4930, 0.92, "dust", 0.084), 0.0)
    return inside(x, secs, 2600, 0.07, 4931)


def dorm_night(secs=14.03):
    """Thirty-six girls asleep: slow breath from many beds, and the crickets behind the louvres."""
    q0 = np.random.default_rng(4940)
    beds = [(q0.uniform(3.4, 5.2), q0.uniform(0, 5), q0.uniform(380, 700), q0.uniform(-1, 1), q0.uniform(0.35, 1.0)) for _ in range(9)]

    def one(r, side=[0]):
        side[0] += 1
        n = int(SR * (secs + 2))
        t = np.arange(n) / SR
        x = 0.05 * band(r.normal(size=n), 60, 240)
        for per, ph, f, pan, g in beds:
            c = ((t + ph) % per) / per
            e = np.sin(np.pi * np.clip(c / 0.40, 0, 1)) ** 2 + 0.75 * np.sin(np.pi * np.clip((c - 0.46) / 0.42, 0, 1)) ** 2
            x += 0.16 * g * (0.5 + 0.5 * pan * (1 if side[0] % 2 else -1)) * e * band(r.normal(size=n), f, f * 2.4)
        for f, rate, g in ((3150, 14.0, 0.030), (3620, 17.5, 0.020), (2480, 9.0, 0.016)):
            on = np.clip(np.sin(2 * np.pi * t / r.uniform(2.6, 4.1) + r.uniform(0, 6)) * 3 + 1.2, 0, 1)
            x += g * np.sin(2 * np.pi * f * t) * np.clip(np.sin(2 * np.pi * rate * t), 0, 1) ** 2 * on
        return x
    return loop(wide(one, (4941, 4942)), 2.0)


def dusk_yard(secs=12.03):
    """A dry wind over the yard, doves in the mango tree, voices behind a wall."""
    def one(r):
        n = int(SR * (secs + 2))
        t = np.arange(n) / SR
        x = 0.50 * _slosh(n, r, 160, 800, 0.7) + 0.22 * _slosh(n, r, 1500, 5200, 1.6)
        q = np.random.default_rng(4951)
        for at in (0.7, 4.4, 9.2):
            for k, (d, dt, f) in enumerate(((0.16, 0.0, 520), (0.42, 0.24, 585), (0.20, 0.78, 505), (0.20, 1.06, 505))):
                m = int(SR * d)
                u = np.arange(m) / m
                put(x, np.sin(2 * np.pi * np.cumsum(f * (1 + 0.05 * np.sin(np.pi * u))) / SR) * np.sin(np.pi * u) ** 0.8, at + dt, 0.085)
        for _ in range(26):
            m = int(SR * q.uniform(0.09, 0.22))
            u = np.arange(m) / SR
            f = q.uniform(240, 400)
            v = band(np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.12 * np.sin(2 * np.pi * 3 * u + q.uniform(0, 6)))) / SR)), 450, 1300)
            put(x, v * np.sin(np.pi * np.arange(m) / m), q.uniform(0, secs), 0.020)
        return x
    return loop(wide(one, (4952, 4953)), 2.0)


def rim_bell(secs=3.6):
    """The school bell: an iron rod against the rim of a lorry wheel."""
    x = np.zeros(int(SR * secs))
    for at, g, sd in ((0.02, 1.0, 4960), (0.62, 0.8, 4961)):
        put(x, modes([(437, 1.0, 1.9), (903, 0.8, 2.4), (1391, 0.65, 3.0), (2118, 0.5, 4.2), (2954, 0.35, 6.0), (4180, 0.22, 9.0)], secs - at, g, 0.5, sd), at)
    return inside(x, secs, 4200, 0.06, 4962)


def net_press(secs=2.4):
    """Fingers on a mosquito net: the threads stretch, the bed frame gives a little."""
    r = np.random.default_rng(4970)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.interp(t, (0, 0.25, 0.9, 1.3, 2.4), (0, 0.8, 1.0, 0.35, 0))
    x = 0.5 * band(r.normal(size=n), 2600, 7000) * e * (0.6 + 0.4 * np.sin(2 * np.pi * 5.1 * t) ** 2)
    for k in range(46):                                         # single threads
        put(x, modes([(r.uniform(1400, 3200), 1.0, 90)], 0.06, 1.0, 0.8, 4971 + k), 0.15 + 1.1 * r.random(), r.uniform(0.05, 0.22))
    m = int(SR * 0.9)
    u = np.arange(m) / m
    put(x, band(np.sign(np.sin(2 * np.pi * np.cumsum(58 + 30 * u + 6 * r.normal(size=m).cumsum() / 60) / SR)), 300, 1500) * np.sin(np.pi * u) ** 2, 0.55, 0.20)
    return inside(x, secs, 3600, 0.16, 4972)


def shoe_slide(secs=1.5):
    """A pair of shoes is pushed over cement, under a bed."""
    r = np.random.default_rng(4980)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.interp(t, (0, 0.06, 0.5, 0.95, 1.05, 1.5), (0, 1.0, 0.8, 0.7, 0, 0))
    x = band(r.normal(size=n), 420, 3600) * e * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t))
    for at, g in ((0.03, 0.7), (0.41, 0.3), (0.72, 0.35), (1.0, 0.9)):
        put(x, _heel(4981 + int(at * 10), 1.0), at, g)
    return inside(x, secs, 3200, 0.18, 4985)


def shoes_off(secs=1.6):
    """Two red shoes are set down, side by side, by somebody who doesn't want to wake anyone."""
    x = np.zeros(int(SR * secs))
    put(x, _heel(4990, 0.55, gap=0.055), 0.02), put(x, _heel(4993, 0.42, gap=0.050), 0.46)
    return inside(x, secs, 2800, 0.30, 4995)


def bare_pats(secs=4.6):
    """Bare feet on cement, slow, a step behind."""
    r = np.random.default_rng(5000)
    x = np.zeros(int(SR * secs))
    for k in range(8):
        m = int(SR * 0.16)
        u = np.arange(m) / SR
        y = np.sin(2 * np.pi * np.cumsum(np.interp(u, (0, 0.04, 0.16), (150, 95, 80))) / SR) * np.exp(-u * 34) + 0.55 * band(r.normal(size=m), 260, 1900) * np.exp(-u * 46)
        put(x, y, 0.03 + 0.56 * k + r.uniform(-0.01, 0.01), r.uniform(0.75, 1.0))
        put(x, 0.5 * band(r.normal(size=m), 700, 3400) * np.exp(-((u - 0.05) / 0.03) ** 2), 0.12 + 0.56 * k, 0.28)
    return inside(x, secs, 2400, 0.12, 5001)


KOISET = dict(heel_one=(heel_one, 0.85), heel_two=(heel_two, 0.82), heel_dust=(heel_dust, 0.82), heel_dust2=(heel_dust2, 0.80), dorm_night=(dorm_night, 0.45), dusk_yard=(dusk_yard, 0.55), rim_bell=(rim_bell, 0.80),
              net_press=(net_press, 0.70), shoe_slide=(shoe_slide, 0.80), shoes_off=(shoes_off, 0.80), bare_pats=(bare_pats, 0.80))


# ---------------------------------------------------------------- EP50: an old ute in the outback, and a light behind it
def _diesel(r, n, hz, rough):
    """A worn four-cylinder: hz firing strokes a second, no two alike, through a body of loose tin."""
    x, k = np.zeros(n), 0.0
    i = 0
    while k < n / SR - 0.05:
        g = (1.0, 0.72, 0.90, 0.66)[i % 4] * r.uniform(0.85, 1.1)
        m = int(SR * 0.045)
        u = np.arange(m) / SR
        q = np.sin(2 * np.pi * (74 - 260 * u) * u) * np.exp(-u * 70) + 0.35 * r.normal(size=m) * np.exp(-u * 190) + 0.22 * np.sin(2 * np.pi * 212 * u) * np.exp(-u * 85)
        a = int(k * SR)
        x[a:a + m] += (g * q)[:n - a]
        k += (1 / hz) * r.uniform(0.985, 1.015)
        i += 1
    return x + 0.0 * rough


def ute_drive(secs=12.03, hz=31.0, rough=1.0, seeds=(5001, 5002)):
    """From the seat: the engine under the floor, dirt under the wheels, something loose in the tray."""
    q0 = np.random.default_rng(5000)
    n = int(SR * (secs + 1))
    t = np.arange(n) / SR
    eng = band(_diesel(q0, n, hz, rough), 38, 900)
    knocks = [(q0.uniform(0, secs), q0.uniform(0.3, 1.0), q0.integers(1, 9999)) for _ in range(int(15 * rough))]

    def one(r):
        gr = band(r.normal(size=n), 260, 2600) * (0.60 + 0.40 * np.abs(band(r.normal(size=n), 2, 11)) / 0.02).clip(0, 2.2)
        lo = band(r.normal(size=n), 32, 130) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.31 * t + r.uniform(0, 6)))
        x = 1.0 * eng / np.abs(eng).max() + 0.060 * rough * gr + 0.55 * rough ** 0.5 * lo
        for at, g, sd in knocks:
            y = modes([(188, 1.0, 26), (331, 0.6, 34), (742, 0.28, 52), (1480, 0.12, 80)], 0.25, 0.16 * g * rough, 0.5, int(sd))
            put(x, y, at)
            put(x, y, at + 0.085, 0.45)
        return loop(x, 1.0)
    return wide(one, seeds)


def ute_rough(secs=8.03):
    """The same car off the road."""
    return ute_drive(secs, 27.0, 2.6, (5011, 5012))


def ute_idle(secs=8.03):
    return ute_drive(secs, 14.5, 0.12, (5021, 5022))


def _squeal(secs=1.15):
    """Old drums: two tones that rub against each other, and the car settles back."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.clip(t / 0.05, 0, 1) * np.clip((0.86 - t) / 0.10, 0, 1)
    f = 1480 - 330 * (t / 0.86).clip(0, 1) ** 2 + 14 * np.sin(2 * np.pi * 31 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    r = np.random.default_rng(5031)
    x = e * (0.60 * np.sin(ph) + 0.34 * np.sin(ph * 1.503 + 1) + 0.20 * np.sin(ph * 2.01)) * (0.72 + 0.28 * np.sin(2 * np.pi * 47 * t))
    x += 0.55 * e * band(r.normal(size=n), 500, 3600)
    put(x, modes([(96, 1.0, 16), (170, 0.5, 24), (420, 0.2, 40)], 0.28, 0.9, 0.3, 5032), 0.86)
    return x


def ute_brake(secs=2.0):
    x = np.zeros(int(SR * secs))
    put(x, _squeal(), 0.0)
    return inside(x, secs, 4200, 0.10, 5033)


def _far_off(x, secs, seed, top=1500):
    """The same sound from a hundred yards behind: no edges left, and the plain gives a little of it back."""
    y = np.zeros(int(SR * secs))
    y[:len(x)] = band(x, 140, top)[:len(y)]
    return room(y, secs, 900, 0.55, seed)


def far_brake(secs=2.6):
    return _far_off(_squeal(), secs, 5034)


def _slam(seed, q=1.0):
    r = np.random.default_rng(seed)
    x = modes([(68 * q, 1.0, 17), (124 * q, 0.9, 22), (236 * q, 0.55, 30), (505 * q, 0.35, 34), (910 * q, 0.22, 42), (1720 * q, 0.10, 60)], 0.75, 1.0, 0.9, seed)
    n = int(SR * 0.30)
    k = band(r.normal(size=n), 700, 4600) * np.exp(-np.arange(n) / SR * 40)
    x[:n] += 0.35 * k
    put(x, modes([(1240 * q, 1.0, 60), (2210 * q, 0.6, 90)], 0.15, 0.30, 0.3, seed + 1), 0.045)       # the latch
    put(x, 0.30 * x[:int(SR * 0.4)].copy(), 0.070)                                                      # the window rattles in the door
    return x


def ute_door(secs=1.4):
    x = np.zeros(int(SR * secs))
    put(x, _slam(5041), 0.004)
    return inside(x, secs, 3600, 0.12, 5042)


def far_doors(secs=2.8):
    """Two doors, a third of a second apart, behind us."""
    x = np.zeros(int(SR * 1.3))
    put(x, _slam(5043), 0.004), put(x, _slam(5045, 1.07), 0.344, 0.92)
    return _far_off(x, secs, 5047, 1900)


def far_ute(secs=8.03):
    """An engine that could be miles away, or ours."""
    def one(r):
        n = int(SR * (secs + 1))
        t = np.arange(n) / SR
        return loop(band(_diesel(np.random.default_rng(5050), n, 31.0, 1), 45, 210) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.23 * t + r.uniform(0, 1))) + 0.02 * band(r.normal(size=n), 90, 300), 1.0)
    return wide(one, (5051, 5052))


def dog_nod(secs=6.03):
    """The spring in a little dog's neck."""
    x = np.zeros(int(SR * secs))
    k = 0
    while k * 0.4363 < secs - 0.15:                             # twice in every nod
        put(x, modes([(2310 + 60 * (k % 2), 1.0, 70), (3890, 0.4, 95), (1220, 0.35, 60)], 0.12, 0.8 if k % 2 else 1.0, 0.25, 5060 + k), 0.01 + k * 0.4363)
        k += 1
    return inside(x, secs, 4200, 0.16, 5069)


def tin_tick(secs=8.03):
    """An engine that was running a moment ago."""
    r = np.random.default_rng(5071)
    x = np.zeros(int(SR * secs))
    k = 0.1
    while k < secs - 0.2:
        q = r.uniform(0.94, 1.07)
        put(x, modes([(2650 * q, 1.0, 75), (4180 * q, 0.6, 110), (1390 * q, 0.3, 70)], 0.12, r.uniform(0.35, 1.0), 0.35, int(r.integers(1, 9999))), k)
        k += r.uniform(0.28, 0.75)
    return inside(x, secs, 4600, 0.12, 5072)


def light_rush(secs=2.4):
    """It comes: a breath of hot wire that swells and stops dead at 2.0."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        u = (t / 2.0).clip(0, 1)
        e = u ** 2.6 * (t < 2.0) + np.exp(-(t - 2.0).clip(0) * 26) * (t >= 2.0)
        ph = 2 * np.pi * np.cumsum(92 + 150 * u ** 3) / SR
        x = 0.7 * np.sin(ph) + 0.4 * np.sin(2.003 * ph + r.uniform(0, 1)) + 0.22 * np.sin(5.01 * ph)
        w = band(r.normal(size=n), 500, 5200)
        return e * (x + 0.9 * u * w)
    return wide(one, (5081, 5082))


def pump_bell(secs=2.2):
    """Ding: one gallon."""
    x = np.zeros(int(SR * secs))
    put(x, modes([(1865, 1.0, 3.2), (3730, 0.40, 5.0), (5120, 0.22, 8), (930, 0.12, 6)], 2.0, 1.0, 0.10, 5091), 0.004)
    return inside(x, secs, 5200, 0.10, 5092)


def hand_glass(secs=0.9):
    """A palm on a cold window."""
    x = np.zeros(int(SR * secs))
    put(x, modes([(142, 1.0, 34), (318, 0.5, 48), (890, 0.14, 80)], 0.3, 0.9, 0.35, 5095), 0.004)
    return inside(x, secs, 2400, 0.18, 5096)


UTESET = dict(ute_drive=(ute_drive, 0.62), ute_rough=(ute_rough, 0.72), ute_idle=(ute_idle, 0.55), ute_brake=(ute_brake, 0.78), far_brake=(far_brake, 0.72), ute_door=(ute_door, 0.85), far_doors=(far_doors, 0.80), far_ute=(far_ute, 0.50),
              dog_nod=(dog_nod, 0.55), tin_tick=(tin_tick, 0.55), light_rush=(light_rush, 0.80), pump_bell=(pump_bell, 0.70), hand_glass=(hand_glass, 0.65))


# ---------------------------------------------------------------- EP51: a bathroom, and the one behind the glass
def fan_hum(secs=10.03):
    """The little fan in the ceiling that comes on with the light."""
    def one(r):
        n = int(SR * (secs + 1))
        t = np.arange(n) / SR
        x = sum(g * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, g in ((59.7, 0.8), (119.4, 0.55), (238.9, 0.20), (358.0, 0.08)))
        return loop(0.35 * x * (1 + 0.06 * np.sin(2 * np.pi * 1.7 * t)) + 0.55 * band(r.normal(size=n), 160, 1500) + 0.10 * band(r.normal(size=n), 1500, 5000), 1.0)
    return wide(one, (5101, 5102))


def _glassy(seed, secs, soft=1.0):
    return modes([(311, 0.8, 1.6), (742, 1.0, 1.9), (1189, 0.75 * soft, 2.4), (1873, 0.5 * soft, 3.1), (2741, 0.32 * soft, 4.4), (4127, 0.2 * soft, 6.5)], secs, 1.0, 0.05, seed)


def mirror_turn(secs=3.4):
    """A sheet of glass breathes in; at 1.00 s everything in it changes places, with one low knock."""
    ring = _glassy(5111, 2.3)
    n = int(SR * 1.0)
    x = np.zeros(int(SR * secs))
    put(x, ring[:n][::-1] * np.linspace(0, 1, n) ** 1.3, 0.0, 0.55), put(x, ring, 1.0, 0.85)
    put(x, modes([(46, 1.0, 5), (71, 0.7, 7), (118, 0.3, 14)], 1.2, 1.0, 0.25, 5113), 1.0, 1.5)
    return inside(x, secs, 5200, 0.30, 5114)


def glass_bang(secs=2.7):
    """Two fists on the wrong side of a mirror, one after the other, every 0.21 s from 0.004."""
    x = np.zeros(int(SR * secs))
    for k in range(10):
        put(x, modes([(88 + 5 * (k % 2), 1.0, 24), (171, 0.8, 30), (402, 0.35, 42), (961, 0.10, 60)], 0.35, 1.0, 0.45, 5120 + k), 0.004 + 0.21 * k, 1.0 - 0.02 * k)
    return inside(x, secs, 1500, 0.24, 5131)


def glass_grip(secs=1.7):
    """Skin that will not come off a pane."""
    r = np.random.default_rng(5141)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 330 + 190 * np.sin(2 * np.pi * 1.1 * t + 0.4) + 60 * np.sin(2 * np.pi * 7.3 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.clip(np.sin(2 * np.pi * 2.3 * t + 0.3), 0, 1) ** 1.6 * np.exp(-0.3 * t)
    x = e * (np.sin(ph) + 0.6 * np.sin(2.01 * ph) + 0.4 * np.sin(3.02 * ph)) * (0.8 + 0.2 * np.sign(np.sin(ph * 0.25))) * 0.5 + 0.25 * e * band(r.normal(size=n), 700, 4200)
    y = np.zeros(n)
    put(y, x, 0.0), put(y, modes([(74, 1.0, 9), (131, 0.6, 14)], 0.6, 1.0, 0.3, 5143), 0.02, 0.9)
    return inside(y, secs, 3800, 0.18, 5144)


def fall_away(secs=5.4):
    """No floor: air that gets lower and wider, and the room up there going out like a radio."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        u = (t / secs).clip(0, 1)
        w = band(r.normal(size=n), 60, 420) * (0.15 + 1.1 * u ** 1.3) + 0.35 * band(r.normal(size=n), 420, 1800) * np.sin(np.pi * u) ** 2
        ph = 2 * np.pi * np.cumsum(138 * 2 ** (-2.1 * u)) / SR
        return (w + 0.45 * (np.sin(ph) + 0.5 * np.sin(1.503 * ph + r.uniform(0, 1))) * np.sin(np.pi * u) ** 0.8) * np.minimum(1, t / 0.5) * np.minimum(1, (secs - t) / 0.15)
    return wide(one, (5151, 5152))


def letters_flip(secs=1.8):
    """Fourteen letters turn over, 0.045 s apart, the first at 0.02."""
    x = np.zeros(int(SR * secs))
    for k in range(14):
        put(x, modes([(1240 * 1.035 ** k, 1.0, 60), (2610 * 1.03 ** k, 0.5, 85), (640, 0.5, 48)], 0.15, 0.8 + 0.03 * k, 0.5, 5160 + k), 0.02 + 0.045 * k)
    put(x, _glassy(5179, 1.0, 0.7), 0.70, 0.55)
    return inside(x, secs, 5200, 0.22, 5180)


VANITYSET = dict(fan_hum=(fan_hum, 0.50), mirror_turn=(mirror_turn, 0.80), glass_bang=(glass_bang, 0.85), glass_grip=(glass_grip, 0.72), fall_away=(fall_away, 0.78), letters_flip=(letters_flip, 0.75))


def _bell(seed, hz=1480.0, secs=1.6, soft=1.0):
    """A small house bell, struck once by its own clapper."""
    return modes([(hz * 0.5, 0.35, 3.2), (hz, 1.0, 3.6), (hz * 1.51, 0.55, 5.0), (hz * 2.02, 0.70, 6.5), (hz * 2.74, 0.42 * soft, 9.0), (hz * 3.63, 0.26 * soft, 13.0), (hz * 4.4, 0.15 * soft, 18.0)], secs, 1.0, 0.10 * soft, seed)


def wire_bell(secs=3.4):
    """A bell on a coil of steel in my kitchen: somebody pulls the wire once, it nods and nods. First stroke at 0.02."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(5201)
    at, g, k = 0.02, 1.0, 0
    while at < secs - 0.4 and g > 0.05:
        put(x, _bell(5202 + k, 1710, min(1.3, secs - at), 0.5 + 0.5 * g), at, g * (1.0 if k % 2 == 0 else 0.72))
        at += 0.115 + 0.018 * k ** 0.6 + 0.012 * r.normal()
        g *= 0.86
        k += 1
    n = int(SR * 1.4)
    t = np.arange(n) / SR
    put(x, np.sin(2 * np.pi * (212 + 30 * np.sin(2 * np.pi * 9 * t)) * t) * np.exp(-3.2 * t), 0.0, 0.16)                      # the coil itself
    return inside(x, secs, 4600, 0.20, 5230)


def gate_ring(secs=3.0):
    """The bell at her gate, pulled as if the house were on fire: a stroke every 0.13 s for 2.1 s, from 0.02."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(5241)
    for k in range(16):
        put(x, _bell(5242 + k, 1130, 1.1), 0.02 + 0.13 * k + 0.010 * r.normal() * (k > 0), (1.0 if k % 2 == 0 else 0.7) * (1 - 0.018 * k))
    return inside(x, secs, 3600, 0.24, 5260)


def blue_fire(secs=2.4):
    """A breath of burning gas: it catches at 0.02 with a thump, roars, and is sucked back at 1.9."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        e = np.interp(t, (0, 0.02, 0.10, 0.5, 1.7, 2.05, secs), (0, 0.3, 1.0, 0.85, 0.80, 0.08, 0))
        fl = 1 + 0.35 * np.interp(t, np.arange(0, secs + 0.05, 0.05), r.normal(size=len(np.arange(0, secs + 0.05, 0.05))))
        x = e * fl * (1.5 * band(r.normal(size=n), 55, 330) + 0.8 * band(r.normal(size=n), 330, 1500) + 0.30 * band(r.normal(size=n), 2200, 7500))
        m = int(SR * 0.5)
        u = np.arange(m) / SR
        put(x, np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-u * 26)) / SR) * np.exp(-u * 8), 0.02, 1.5)
        return np.tanh(x * 1.1)
    return wide(one, (5271, 5272))


def irons_shut(secs=1.4):
    """Two iron cuffs: click at 0.02, click at 0.20, then the chain runs out."""
    x = np.zeros(int(SR * secs))
    for k, (at, g) in enumerate(((0.02, 1.0), (0.20, 0.9))):
        put(x, modes([(1240, 0.9, 38), (2310, 1.0, 46), (3870, 0.7, 60), (520, 0.7, 34), (5900, 0.3, 80)], 0.4, g, 0.9, 5281 + k), at), put(x, modes([(1660, 0.6, 60), (2980, 0.6, 80)], 0.2, g, 0.6, 5285 + k), at + 0.035, 0.6)
    r = np.random.default_rng(5290)
    for k in range(11):
        put(x, modes([(r.uniform(2100, 5200), 1.0, 70), (r.uniform(1100, 1900), 0.6, 60)], 0.2, 1.0, 0.3, 5291 + k), 0.34 + 0.055 * k + 0.012 * r.normal(), 0.34 * (1 - 0.06 * k))
    return inside(x, secs, 4200, 0.18, 5305)


def cloak_leap(secs=1.6):
    """Steel gives in a boot heel, and a big cloth goes over a wall: twang at 0.02, two flaps, the air closing."""
    r = np.random.default_rng(5311)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    m = int(SR * 0.8)
    u = np.arange(m) / SR
    ph = 2 * np.pi * np.cumsum(118 + 85 * np.exp(-u * 9) + 14 * np.sin(2 * np.pi * 21 * u)) / SR
    put(x, (np.sin(ph) + 0.6 * np.sin(2.76 * ph) + 0.35 * np.sin(5.4 * ph)) * np.exp(-u * 6.5) * np.minimum(1, u / 0.002), 0.02, 0.55)
    x += 1.6 * band(r.normal(size=n), 160, 900) * np.interp(t, (0, 0.05, 0.28, 0.60, 1.2, secs), (0, 0.2, 1.0, 0.45, 0.06, 0))
    for at, g in ((0.24, 1.0), (0.46, 0.75), (0.72, 0.4)):
        k = int(SR * 0.16)
        v = np.arange(k) / k
        put(x, band(r.normal(size=k), 90, 1500) * np.sin(np.pi * v) ** 1.5 * (1 + 0.6 * np.sign(np.sin(2 * np.pi * 9 * v))), at, 1.5 * g)
    return inside(x, secs, 2600, 0.20, 5320)


def gate_slam(secs=2.0):
    """An iron gate against its post at 0.02, a latch, the bars humming."""
    x = np.zeros(int(SR * secs))
    put(x, modes([(96, 1.0, 12), (187, 0.9, 9), (433, 0.8, 6), (871, 0.7, 6), (1395, 0.5, 8), (2210, 0.35, 12), (3320, 0.22, 18)], 1.9, 1.0, 0.9, 5331), 0.02)
    put(x, modes([(1180, 0.8, 40), (2440, 0.8, 55), (3900, 0.4, 70)], 0.3, 1.0, 0.7, 5332), 0.13, 0.55)
    for k in range(5):
        put(x, modes([(433, 0.8, 14), (871, 0.7, 15), (1395, 0.4, 18)], 0.5, 1.0, 0.4, 5333 + k), 0.20 + 0.085 * k, 0.40 * 0.72 ** k)
    return inside(x, secs, 2800, 0.24, 5340)


def puff_out(secs=1.4):
    """I blow (0 to 0.40), the flame flaps, and at 0.42 it is gone: a small wet tick, and the wick."""
    r = np.random.default_rng(5351)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 420, 3600) * np.interp(t, (0, 0.10, 0.30, 0.42, 0.50, secs), (0, 0.8, 1.0, 0.55, 0.0, 0))
    x += 0.9 * band(r.normal(size=n), 60, 240) * np.interp(t, (0, 0.14, 0.40, 0.44, secs), (0, 0.7, 1.0, 0, 0)) * (1 + 0.7 * np.sin(2 * np.pi * 19 * t))
    put(x, modes([(640, 0.6, 60), (1900, 0.3, 90)], 0.2, 1.0, 0.8, 5352), 0.42, 0.30)
    x += 0.10 * band(r.normal(size=n), 3800, 9000) * np.interp(t, (0, 0.44, 0.50, secs), (0, 0, 1, 0))
    return inside(x, secs, 4200, 0.14, 5353)


def cobble_walk(secs=5.4):
    """Leather soles on wet cobbles between two walls, a step every 0.60 s from 0.10."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(5361)
    k, at = 0, 0.10
    while at < secs - 0.4:
        g = (0.95 if k % 2 else 1.0) * (1 + 0.08 * r.normal())
        put(x, modes([(168 + 12 * (k % 2), 1.0, 44), (390, 0.6, 58), (930, 0.35, 80), (2100, 0.14, 120)], 0.25, g, 0.7, 5362 + k), at)
        m = int(SR * 0.11)
        put(x, band(r.normal(size=m), 900, 5200) * np.sin(np.pi * np.arange(m) / m) ** 2, at + 0.045, 0.20 * g)
        at += 0.60 + 0.012 * r.normal()
        k += 1
    return inside(x, secs, 2400, 0.30, 5380)


def smoke_night(secs=14.03):
    """London in February, 1838: thick air, a gas lamp that breathes, something iron a street away."""
    def one(r):
        n = int(SR * (secs + 1))
        t = np.arange(n) / SR
        slow = np.interp(t, np.arange(int(secs) + 2), 1 + 0.30 * r.normal(size=int(secs) + 2)).clip(0.3, 2)
        x = 1.5 * band(r.normal(size=n), 45, 190) * slow + 0.40 * band(r.normal(size=n), 190, 700) * slow + 0.055 * band(r.normal(size=n), 3000, 8000) * (1 + 0.4 * np.sin(2 * np.pi * 0.37 * t))
        for k in range(4):
            put(x, band(modes([(r.uniform(300, 700), 1.0, 7), (r.uniform(700, 1200), 0.4, 9)], 0.8, 1.0, 0.2, 5391 + k), 200, 1100), r.uniform(1, secs - 1), 0.10)
        return loop(x, 1.0)
    return wide(one, (5401, 5402))


def blue_hiss(secs=1.6):
    """A wick that catches the wrong fire: a small gulp at 0.02, then a thin steady gas flame."""
    r = np.random.default_rng(5411)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 260, 1800) * np.interp(t, (0, 0.02, 0.09, 0.30, secs), (0, 0.2, 1.0, 0.22, 0)) + 0.40 * band(r.normal(size=n), 2600, 8000) * np.interp(t, (0, 0.05, 0.12, 1.0, secs), (0, 0.4, 1.0, 0.6, 0))
    put(x, np.sin(2 * np.pi * np.cumsum(70 + 130 * np.exp(-t[: int(SR * 0.3)] * 22)) / SR) * np.exp(-t[: int(SR * 0.3)] * 13), 0.02, 1.1)
    return inside(x, secs, 5200, 0.12, 5412)


SOOTSET = dict(wire_bell=(wire_bell, 0.72), gate_ring=(gate_ring, 0.80), blue_fire=(blue_fire, 0.90), irons_shut=(irons_shut, 0.75), cloak_leap=(cloak_leap, 0.82), gate_slam=(gate_slam, 0.88), puff_out=(puff_out, 0.70), cobble_walk=(cobble_walk, 0.75), smoke_night=(smoke_night, 0.60), blue_hiss=(blue_hiss, 0.75))


# ---------------------------------------------------------------- EP53: a canal in Siam
def _chirr(r, secs, hz, rate, on=0.55):
    """An insect: one thin tone in quick pulses, in phrases."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    k = np.arange(int(secs) + 3)
    ph = np.interp(t, k * 1.0, r.uniform(0.25, 1.0, len(k)))
    pul = np.clip(np.sin(2 * np.pi * rate * t + 6 * r.random()) * 1.6 + on - 0.5, 0, 1)
    return np.sin(2 * np.pi * hz * t + 0.4 * np.sin(2 * np.pi * 3 * t)) * pul * ph


def _lap(r, secs, every):
    """Small water against posts."""
    n = int(SR * secs)
    x = np.zeros(n)
    at = r.uniform(0.1, 0.9)
    while at < secs - 1.0:
        m = int(SR * r.uniform(0.35, 0.8))
        e = np.sin(np.pi * np.linspace(0, 1, m)) ** 1.6
        put(x, band(r.normal(size=m), 240, 1300) * e, at, r.uniform(0.3, 1.0))
        if r.random() < 0.6:
            put(x, _drop(int(r.integers(1 << 30)), r.uniform(320, 640), 0.4), at + r.uniform(0.1, 0.5), 0.55 * r.uniform(0.3, 1))
        at += every * r.uniform(0.6, 1.5)
    return x


def canal_night(secs=14.03):
    """Night on the water: three kinds of cricket, a few frogs, small water under the house."""
    def one(r):
        x = 0.060 * _chirr(r, secs, 4350, 17.0) + 0.045 * _chirr(r, secs, 5120, 31.0, 0.7) + 0.030 * _chirr(r, secs, 3260, 9.0)
        for _ in range(9):
            hz, m = r.uniform(230, 420), int(SR * 0.16)
            q = np.arange(m) / SR
            fr = np.sign(np.sin(2 * np.pi * 38 * q)) * 0.5 + 0.5
            y = np.sin(2 * np.pi * hz * q + 1.6 * np.sin(2 * np.pi * hz * 2 * q)) * fr * np.sin(np.pi * q / q[-1])
            a = r.uniform(0.2, secs - 1.2)
            for j in range(int(r.integers(2, 5))):
                put(x, y, a + 0.24 * j, 0.10 * r.uniform(0.3, 1))
        return x + 0.55 * _lap(r, secs, 1.1) + 0.05 * band(r.normal(size=len(x)), 120, 700)
    return loop(wide(one, (5301, 5302)), 1.0)


def canal_dusk(secs=12.03):
    """The last light: one long cicada that swells and stops, far birds, the boat going through the water."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        k = np.arange(int(secs) + 3)
        ci = band(r.normal(size=n), 5200, 7600) * (0.6 + 0.4 * np.sin(2 * np.pi * 86 * t)) * np.interp(t, k * 1.0, 0.3 + 0.7 * np.abs(np.sin(k * 0.7 + 1)))
        x = 0.10 * ci + 0.55 * _lap(r, secs, 0.9) + 0.05 * band(r.normal(size=n), 150, 800)
        for _ in range(5):
            m = int(SR * 0.20)
            q = np.arange(m) / SR
            f = r.uniform(1500, 2300) * (1 + 0.18 * np.sin(np.pi * q / q[-1]))
            put(x, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * q / q[-1]) ** 2, r.uniform(0.3, secs - 1), 0.05)
        return x
    return loop(wide(one, (5311, 5312)), 1.0)


def shutter_shut(secs=1.3):
    """A neighbour's wooden shutter over the water: a short creak, the clap at 0.36, the bar at 0.52."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(5321)
    m = int(SR * 0.34)
    q = np.arange(m) / SR
    st = np.sin(2 * np.pi * np.cumsum(np.interp(q, (0, 0.34), (240, 420)) * (1 + 0.06 * np.sin(2 * np.pi * 27 * q))) / SR)
    put(x, band(np.sign(st) * 0.5 + 0.1 * r.normal(size=m), 380, 2600) * np.sin(np.pi * q / q[-1]) ** 0.7, 0.0, 0.16)
    put(x, modes([(168, 1.0, 17), (287, 0.7, 22), (512, 0.45, 30), (940, 0.25, 44)], 0.5, 1.0, 0.8, 5322), 0.36)
    put(x, modes([(420, 0.6, 38), (760, 0.4, 50), (1330, 0.25, 64)], 0.3, 1.0, 0.5, 5323), 0.52, 0.5)
    return room(x, 1.1, 2100, 0.20, 5324)[: len(x)]


def _lime(hits, r0, r1, thud, secs, seed):
    """hits: [(time, strength)] on the boards, it rolls r0..r1, and lands in the dust at thud."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(seed)
    for k, (a, g) in enumerate(hits):
        put(x, modes([(212, 1.0, 26), (355, 0.55, 34), (690, 0.30, 52)], 0.35, 1.0, 0.35, seed + k), a, g)
    m = int(SR * (r1 - r0))
    q = np.linspace(0, 1, m)
    wob = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * np.cumsum(np.interp(q, (0, 1), (7.5, 5.0))) / SR))
    put(x, band(r.normal(size=m), 150, 900) * wob * np.minimum(1, q * 12) * np.minimum(1, (1 - q) * 25), r0, 1.1)
    for a in np.arange(r0 + 0.10, r1 - 0.05, 0.155):            # over the seams of the boards
        put(x, modes([(330, 0.6, 60), (610, 0.4, 80)], 0.12, 1.0, 0.4, seed + int(a * 100)), a + 0.02 * r.normal(), 0.30)
    if thud < secs - 0.2:
        put(x, modes([(96, 1.0, 34), (150, 0.5, 40)], 0.25, 1.0, 0.25, seed + 9), thud, 0.55)
        put(x, band(r.normal(size=int(SR * 0.12)), 300, 1800) * np.exp(-np.arange(int(SR * 0.12)) / SR * 38), thud, 0.16)
    return inside(x, secs, 3000, 0.22, seed + 20)


def lime_fall(secs=2.2):
    """A lime on the porch: down at 0.02, a hop at 0.26, it rolls, it is gone at 0.80, and lands under the house at 1.49."""
    return _lime([(0.02, 1.0), (0.26, 0.35)], 0.10, 0.80, 1.49, secs, 5331)


def lime_fall2(secs=2.2):
    """The same in the temple hut: down at 0.02, a hop at 0.19, gone at 0.97, lands at 1.56."""
    return _lime([(0.02, 0.8), (0.19, 0.25)], 0.08, 0.97, 1.56, secs, 5341)


def dust_pat(secs=0.6):
    """A flat hand on dry earth."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(5351)
    x = 0.9 * np.sin(2 * np.pi * (92 - 60 * t) * t) * np.exp(-t * 30) + 0.7 * band(r.normal(size=n), 260, 2400) * np.exp(-t * 42) * np.minimum(1, t / 0.003) + 0.12 * band(r.normal(size=n), 2500, 8000) * np.exp(-t * 14) * np.clip(t / 0.05, 0, 1)
    return inside(x, secs, 2200, 0.16, 5352)


def arm_slide(secs=3.2):
    """Skin over old boards, metre after metre, and two thin bangles that tick on the seams."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(5361)
    g = np.abs(np.interp(t, np.linspace(0, secs, 26), r.uniform(0.35, 1.0, 26)))
    x = 0.50 * band(r.normal(size=n), 420, 3000) * g + 0.35 * band(r.normal(size=n), 90, 320) * g
    at = 0.12
    while at < secs - 0.25:                                     # an elbow comes over the edge
        put(x, modes([(180, 0.8, 40), (420, 0.4, 60)], 0.2, 1.0, 0.25, int(at * 1000)), at, 0.55 * r.uniform(0.5, 1))
        put(x, modes([(3150, 0.6, 26), (4720, 0.4, 34), (6900, 0.25, 48)], 0.25, 1.0, 0.0, int(at * 1000) + 1), at + 0.03, 0.16 * r.uniform(0.4, 1))
        at += 0.27 * r.uniform(0.85, 1.15)
    e = np.minimum(1, t / 0.10) * np.minimum(1, (secs - t) / 0.35)
    return inside(x * e, secs, 3200, 0.22, 5362)


def _pour(r, secs, g):
    """A stream into a puddle: hiss, gurgle, bubbles. g: strength over time."""
    n = int(SR * secs)
    x = (0.55 * band(r.normal(size=n), 900, 5200) * (0.7 + 0.3 * np.abs(_slosh(n, r, 4, 30, 6))) + 0.6 * _slosh(n, r, 260, 900, 14)) * g
    at = 0.0
    while at < secs - 0.25:
        k = float(g[min(n - 1, int(at * SR))])
        put(x, _drop(int(r.integers(1 << 30)), r.uniform(420, 1100), 0.3), at, 0.75 * k * r.uniform(0.2, 1))
        at += r.uniform(0.018, 0.060)
    return x


def jar_run(secs=6.03):
    """Water out of the jar on to wet ground (loop)."""
    return loop(wide(lambda r: _pour(r, secs, np.ones(int(SR * secs))), (5371, 5372)), 0.8)


def jar_dry(secs=4.2):
    """The jar runs empty: the stream thins, one swallow of air at 0.9, then single drops."""
    r = np.random.default_rng(5381)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = _pour(r, secs, np.interp(t, (0, 0.7, 1.5, 1.9), (0.85, 0.5, 0.10, 0.0)))
    m = int(SR * 0.45)
    q = np.arange(m) / SR
    put(x, np.sin(2 * np.pi * np.cumsum(170 + 70 * np.sin(2 * np.pi * 9 * q)) / SR) * np.clip(np.sin(2 * np.pi * 9 * q), 0, 1) * np.sin(np.pi * q / q[-1]), 0.9, 0.8)
    for a, g, hz in ((1.75, 0.8, 760), (2.02, 0.6, 900), (2.42, 0.9, 700), (3.05, 1.0, 820), (3.80, 0.9, 740)):
        put(x, _drop(int(a * 1000), hz, 1.0), a, g)
    return inside(x, secs, 3600, 0.25, 5382)


def plug_pop(secs=0.7):
    """A wooden plug comes out of a clay jar: three small twists, and the pop at 0.30."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(5391)
    for a in (0.0, 0.10, 0.20):
        m = int(SR * 0.06)
        put(x, band(r.normal(size=m), 500, 1900) * np.sin(np.pi * np.linspace(0, 1, m)), a, 0.35)
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    put(x, np.sin(2 * np.pi * np.cumsum(230 + 420 * np.exp(-t * 60)) / SR) * np.exp(-t * 26), 0.30, 1.0)
    put(x, modes([(410, 0.5, 22), (655, 0.4, 26), (1180, 0.2, 34)], 0.35, 1.0, 0.4, 5392), 0.30, 0.6)
    return inside(x, secs, 3000, 0.22, 5393)


def water_glide(secs=4.0):
    """Something long is pulled over still water: a thin steady ripple that gets nearer."""
    r = np.random.default_rng(5401)
    n = int(SR * secs)
    t = np.arange(n) / SR
    g = np.interp(t, (0, 0.8, 3.4, 4.0), (0.10, 0.25, 1.0, 0.6))
    x = 0.8 * _slosh(n, r, 380, 2200, 11) * g + 0.25 * band(r.normal(size=n), 2200, 6500) * g ** 2
    at = 0.1
    while at < secs - 0.3:
        put(x, _drop(int(r.integers(1 << 30)), r.uniform(380, 900), 0.4), at, 0.5 * float(np.interp(at, (0, 4), (0.2, 1))) * r.uniform(0.3, 1))
        at += r.uniform(0.05, 0.16)
    return room(x, 1.4, 2600, 0.16, 5402)[:n]


def boat_grab(secs=2.0):
    """Two hands take the stern: 0.02 and 0.44. The hull booms, the boat stops, water runs up behind it."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(5411)
    for a, g in ((0.02, 1.0), (0.44, 0.85)):
        put(x, modes([(88, 1.0, 9), (141, 0.7, 13), (236, 0.45, 20), (420, 0.25, 34)], 0.9, 1.0, 0.9, int(a * 100) + 5412), a, g)
        m = int(SR * 0.10)
        put(x, band(r.normal(size=m), 500, 3800) * np.exp(-np.arange(m) / SR * 60), a, 0.5 * g)
    m = int(SR * 1.5)
    put(x, _slosh(m, r, 220, 1600, 9) * np.sin(np.pi * np.linspace(0, 1, m) ** 0.6), 0.10, 0.65)
    return room(x, 1.2, 2200, 0.18, 5414)[: len(x)]


def leaf_peel(secs=0.6):
    """A sticky leaf comes off cloth: a quick row of tiny ticks."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(5421)
    for k in range(34):
        m = int(SR * 0.012)
        put(x, band(r.normal(size=m), 1400, 7200) * np.exp(-np.arange(m) / SR * 420), 0.02 + 0.30 * (k / 34) ** 0.8, 0.35 + 0.65 * (k / 34))
    return inside(x, secs, 4200, 0.14, 5422)


def eave_bells(secs=10.03):
    """Little brass bells under the temple roof, and a breath of wind."""
    def one(r):
        n = int(SR * secs)
        x = 0.05 * band(r.normal(size=n), 200, 900) * np.interp(np.arange(n), np.linspace(0, n, 9), r.uniform(0.4, 1, 9))
        for hz in (2210, 2480, 2790, 3310):
            for a in r.uniform(0.1, secs - 2.2, 4):
                put(x, modes([(hz, 1.0, 2.6), (hz * 2.41, 0.35, 5.0), (hz * 3.9, 0.12, 9.0)], 2.0, 1.0, 0.05, int(a * 1000) + hz), a, 0.10 * r.uniform(0.25, 1))
        return x
    return loop(wide(one, (5431, 5432)), 1.0)


LIMESET = dict(canal_night=(canal_night, 0.50), canal_dusk=(canal_dusk, 0.50), shutter_shut=(shutter_shut, 0.80), lime_fall=(lime_fall, 0.80), lime_fall2=(lime_fall2, 0.80), dust_pat=(dust_pat, 0.80), arm_slide=(arm_slide, 0.65), jar_run=(jar_run, 0.55),
               jar_dry=(jar_dry, 0.65), plug_pop=(plug_pop, 0.80), water_glide=(water_glide, 0.65), boat_grab=(boat_grab, 0.85), leaf_peel=(leaf_peel, 0.70), eave_bells=(eave_bells, 0.55))


def _coal(r, secs, force=1.0, hz=1.0):
    """One stroke of charcoal over rough lime: dry grains, a little squeak, the wall behind it."""
    n = int(SR * secs)
    e = np.sin(np.pi * np.linspace(0, 1, n) ** 0.8) ** 0.7
    grit = np.interp(np.arange(n), np.arange(0, n + 90, 90), r.uniform(0, 1, len(np.arange(0, n + 90, 90))) ** 2.2)
    x = band(r.normal(size=n), 1100 * hz, 5200 * hz) * (0.25 + grit) + 0.5 * band(r.normal(size=n), 260, 900) * (0.3 + 0.7 * grit)
    return force * x * e


def _surf(r, secs, every, lo=70, hi=900):
    """The sea against a wall: every wave comes, stands, and runs down again."""
    n = int(SR * secs)
    x, at = np.zeros(n), r.uniform(0.0, 0.6)
    while at < secs - 0.4:
        m = int(SR * min(r.uniform(2.6, 4.2), secs - at))
        v = np.linspace(0, 1, m)
        e = np.interp(v, (0, 0.22, 0.34, 1), (0, 0.55, 1.0, 0)) ** 1.5
        put(x, band(r.normal(size=m), lo, hi) * e + 0.35 * band(r.normal(size=m), hi, hi * 4) * np.interp(v, (0, 0.30, 0.45, 1), (0, 0.2, 1, 0)) ** 2, at, r.uniform(0.5, 1.0))
        at += every * r.uniform(0.75, 1.25)
    return x


def _creak(r, secs=0.9, hz=170):
    """Wood that carries weight: a slow row of small clicks through a hollow hull."""
    x, at, d = np.zeros(int(SR * (secs + 0.4))), 0.0, r.uniform(0.020, 0.034)
    while at < secs:
        k = at / secs
        put(x, modes([(hz * (1 + 0.25 * k), 1.0, 34), (hz * 2.7, 0.7, 48), (hz * 5.1, 0.35, 70)], 0.12, 1.0, 0.25, int(r.integers(1 << 30))), at, math_sin(k) * r.uniform(0.5, 1.0))
        at += d * (1 + 0.9 * (k - 0.5) ** 2) * r.uniform(0.85, 1.15)
    return x


def math_sin(k):
    return float(np.sin(np.pi * min(1.0, max(0.0, k))) ** 0.6)


def _flap(r, force=1.0, secs=0.34):
    """A yard of old canvas."""
    n = int(SR * secs)
    v = np.arange(n) / SR
    return force * (band(r.normal(size=n), 90, 520) * np.exp(-v * 13) * 1.5 + band(r.normal(size=n), 700, 3400) * np.exp(-v * 30)) * np.minimum(1, v / 0.004)


def cell_night(secs=15.03):
    """A stone room with the sea on the other side of the wall. One drop, now and then."""
    def one(r):
        x = 0.60 * _surf(r, secs, 3.4, 60, 420) + 0.05 * band(r.normal(size=int(SR * secs)), 90, 380)
        for _ in range(4):
            put(x, _drop(int(r.integers(1 << 30)), r.uniform(700, 1300), 0.3), r.uniform(0.3, secs - 1.4), 0.14 * r.uniform(0.4, 1))
        return x
    return loop(wide(one, (5401, 5402)), 1.0)


def fort_sea(secs=13.03):
    """The open sea at night, against a long wall."""
    return loop(wide(lambda r: _surf(r, secs, 2.3, 110, 1500) + 0.5 * _lap(r, secs, 0.8), (5403, 5404)), 1.0)


def coal_draw(secs=3.4):
    """Somebody draws: long, short, short, long. First stroke at 0.02."""
    r, x = np.random.default_rng(5411), np.zeros(int(SR * secs))
    for at, d, g in ((0.02, 0.62, 1.0), (0.80, 0.22, 0.8), (1.08, 0.24, 0.85), (1.50, 0.80, 1.0), (2.50, 0.30, 0.8), (2.86, 0.34, 0.7)):
        put(x, _coal(r, d, g, r.uniform(0.9, 1.15)), at)
    return inside(x, secs, 3200, 0.22, 5412)


def coal_long(secs=3.2):
    """One line, as long as an arm, then a second one under it."""
    r, x = np.random.default_rng(5413), np.zeros(int(SR * secs))
    put(x, _coal(r, 1.45, 1.0, 0.95), 0.02), put(x, _coal(r, 1.05, 0.9, 1.05), 1.75)
    return inside(x, secs, 3000, 0.22, 5414)


def coal_ticks(secs=3.0):
    """Four short ones and one across; again; again."""
    r, x = np.random.default_rng(5415), np.zeros(int(SR * secs))
    for j in range(3):
        for i in range(4):
            put(x, _coal(r, 0.10, 0.9, 1.15), 0.02 + 0.98 * j + 0.16 * i)
        put(x, _coal(r, 0.20, 1.0, 1.0), 0.02 + 0.98 * j + 0.66)
    return inside(x, secs, 3400, 0.18, 5416)


def sails_full(secs=3.4):
    """Loose canvas in a closed room: it stirs at 0.10, it flaps, and at 1.20 the wind has it. Then the ropes take the weight."""
    r, x = np.random.default_rng(5421), np.zeros(int(SR * secs))
    n = len(x)
    t = np.arange(n) / SR
    x += 0.9 * band(r.normal(size=n), 140, 760) * np.interp(t, (0, 0.5, 1.15, 1.5, 2.6, secs), (0, 0.25, 1.0, 0.45, 0.18, 0))
    for at, g in ((0.10, 0.25), (0.42, 0.40), (0.70, 0.5), (0.92, 0.6)):
        put(x, _flap(r, g), at)
    put(x, _flap(r, 1.7, 0.5), 1.20)
    put(x, modes([(62, 1.0, 7), (124, 0.5, 9)], 1.0, 1.3, 0.0, 5422), 1.20)
    put(x, _creak(r, 1.0, 150), 1.55, 0.35), put(x, _creak(r, 0.5, 210), 2.45, 0.22)
    return inside(x, secs, 2300, 0.24, 5423)


def ship_room(secs=11.03):
    """A ship under way, and the room round it: hull, ropes, water along the side."""
    def one(r):
        n = int(SR * secs)
        x = 0.50 * _slosh(n, r, 260, 1700, 2.2) + 0.30 * _surf(r, secs, 2.6, 90, 700)
        for _ in range(6):
            put(x, _creak(r, r.uniform(0.5, 1.1), r.uniform(120, 230)), r.uniform(0.1, secs - 1.8), 0.20 * r.uniform(0.5, 1))
        for _ in range(3):
            put(x, _flap(r, 0.30), r.uniform(0.1, secs - 1.2))
        return x
    return loop(wide(one, (5431, 5432)), 1.0)


def step_in(secs=2.0):
    """A foot on a wall that is not there: a soft dry breath of dust at 0.05, then a deck plank at 0.72."""
    r, x = np.random.default_rng(5441), np.zeros(int(SR * secs))
    n = int(SR * 0.9)
    v = np.linspace(0, 1, n)
    put(x, band(r.normal(size=n), 500, 3800) * np.sin(np.pi * v ** 0.6) ** 2, 0.05, 0.7)
    put(x, modes([(104, 1.0, 16), (233, 0.8, 22), (512, 0.35, 34)], 0.7, 1.4, 0.3, 5442), 0.72)
    put(x, _creak(r, 0.6, 180), 0.86, 0.30)
    return inside(x, secs, 2600, 0.24, 5443)


def sail_out(secs=3.6):
    """It goes round the corner and out of the window: canvas and water, smaller and smaller, and then only the sea."""
    r = np.random.default_rng(5451)
    n = int(SR * secs)
    t = np.arange(n) / SR
    g = np.interp(t, (0, 0.5, 1.3, 2.2, secs), (0.4, 1.0, 0.7, 0.22, 0))
    x = (0.8 * _slosh(n, r, 300, 2100, 5) + 0.7 * band(r.normal(size=n), 160, 620)) * g
    put(x, _flap(r, 0.8), 0.45), put(x, _creak(r, 0.8, 190), 0.75, 0.25), put(x, _flap(r, 0.35), 1.35)
    return inside(x, secs, 2400, 0.22, 5452)


COALSET = dict(cell_night=(cell_night, 0.50), fort_sea=(fort_sea, 0.50), coal_draw=(coal_draw, 0.70), coal_long=(coal_long, 0.70), coal_ticks=(coal_ticks, 0.70), sails_full=(sails_full, 0.85), ship_room=(ship_room, 0.55),
               step_in=(step_in, 0.80), sail_out=(sail_out, 0.75))


# ---------------------------------------------------------------- EP55: a pot, a barrel, a rake
def _iron(r, force=1.0, secs=1.0, hz=1.0):
    """An old cast iron pot is knocked: dull, with a short clang."""
    return modes([(318 * hz, 1.0, 13), (742 * hz, 0.85, 11), (1291 * hz, 0.55, 14), (2087 * hz, 0.34, 19), (3310 * hz, 0.16, 28)], secs, force, 0.35, int(r.integers(1 << 30)))


def _wood(r, force=1.0, hz=1.0, secs=0.3):
    return modes([(236 * hz, 1.0, 38), (587 * hz, 0.8, 52), (1130 * hz, 0.45, 70), (2160 * hz, 0.2, 95)], secs, force, 0.5, int(r.integers(1 << 30)))


def _crust(r, force=1.0, secs=0.30):
    """Dry bread gives way: a handful of small cracks, no ring at all."""
    x = np.zeros(int(SR * secs))
    for _ in range(int(16 * force) + 6):
        at = r.uniform(0, 1) ** 1.9 * (secs - 0.05)
        m = int(SR * r.uniform(0.004, 0.016))
        put(x, band(r.normal(size=m), 700, 6500) * np.linspace(1, 0, m) ** 1.5, at, r.uniform(0.3, 1.0))
    return x * force + 0.8 * force * modes([(150, 1.0, 40), (320, 0.5, 60)], secs, 1.0, 0.0, int(r.integers(1 << 30)))


def _clatter(r, secs, every, force=1.0):
    """It walks: sticks, a barrel stave, and now and then the pot."""
    x, at, k = np.zeros(int(SR * secs)), 0.02, 0
    while at < secs - 0.3:
        put(x, _wood(r, force, r.uniform(0.62, 0.80)), at, 1.0)
        put(x, _wood(r, force, r.uniform(1.3, 1.9)), at + r.uniform(0.03, 0.07), 0.42)
        put(x, band(r.normal(size=int(SR * 0.14)), 500, 4200) * np.linspace(1, 0, int(SR * 0.14)) ** 2, at + 0.01, 0.5 * force)
        if k % 3 == 1:
            put(x, _iron(r, 0.22 * force, 0.5), at + 0.09)
        at, k = at + every * r.uniform(0.93, 1.07), k + 1
    return x


def _roar(r, secs, rate=9.0):
    """Fire in a hurry."""
    n = int(SR * secs)
    f = np.interp(np.arange(n), np.arange(0, n + SR // 12, SR // 12), r.uniform(0.35, 1, len(np.arange(0, n + SR // 12, SR // 12))))
    x = (band(r.normal(size=n), 60, 420) * 1.6 + 0.55 * band(r.normal(size=n), 420, 2600)) * f
    for _ in range(int(secs * rate)):
        put(x, band(r.normal(size=int(SR * 0.012)), 1200, 7000) * np.linspace(1, 0, int(SR * 0.012)), r.uniform(0, secs - 0.05), r.uniform(0.6, 2.4))
    return x


def rake_tap(secs=0.8):
    """Three teeth on the bed board, .00 .15 .30."""
    r, x = np.random.default_rng(5501), np.zeros(int(SR * secs))
    for at, g in ((0.004, 0.8), (0.154, 0.9), (0.304, 1.0)):
        for j in range(3):
            put(x, _wood(r, 0.6, 1.25 + 0.12 * j, 0.2), at + 0.006 * j, g)
    return inside(x, secs, 1700, 0.34, 5502)


def pot_set(secs=1.5):
    r, x = np.random.default_rng(5503), np.zeros(int(SR * secs))
    put(x, band(r.normal(size=int(SR * 0.4)), 900, 4200) * np.sin(np.pi * np.linspace(0, 1, int(SR * 0.4))) ** 2, 0.10, 0.22)
    put(x, _iron(r, 0.9, 1.0, 0.92), 0.55), put(x, _wood(r, 0.8, 0.7), 0.552)
    put(x, _iron(r, 0.25, 0.6, 0.94), 0.70)
    return inside(x, secs, 2300, 0.16, 5504)


def broom_in(secs=1.0):
    r, x = np.random.default_rng(5505), np.zeros(int(SR * secs))
    n = int(SR * 0.55)
    put(x, band(r.normal(size=n), 1800, 8000) * (0.3 + 0.7 * np.interp(np.arange(n), np.arange(0, n + 700, 700), r.uniform(0, 1, len(np.arange(0, n + 700, 700))))) * np.sin(np.pi * np.linspace(0, 1, n)) ** 0.8, 0.0, 0.8)
    put(x, _iron(r, 0.5, 0.4, 1.02), 0.48), put(x, _wood(r, 0.4, 1.1), 0.49)
    return inside(x, secs, 3000, 0.14, 5506)


def rake_in(secs=1.3):
    r, x = np.random.default_rng(5507), np.zeros(int(SR * secs))
    put(x, _creak(r, 0.45, 260), 0.02, 0.8), put(x, _wood(r, 1.0, 0.9), 0.50), put(x, _wood(r, 0.5, 1.5), 0.57), put(x, _creak(r, 0.35, 420), 0.66, 0.40)
    return inside(x, secs, 2600, 0.14, 5508)


def snow_drop(secs=0.5):
    """One warm drop on cold snow."""
    r, x = np.random.default_rng(5509), np.zeros(int(SR * secs))
    n = int(SR * 0.05)
    put(x, band(r.normal(size=n), 260, 1500) * np.linspace(1, 0, n) ** 2, 0.004, 1.0)
    n = int(SR * 0.30)
    put(x, band(r.normal(size=n), 3500, 9000) * np.linspace(1, 0, n) ** 3, 0.03, 0.20)
    return inside(x, secs, 2600, 0.10, 5510)


def coal_wake(secs=2.4):
    """Something in the pot draws breath, and catches."""
    r = np.random.default_rng(5511)
    n = int(SR * secs)
    v = np.arange(n) / SR
    x = band(r.normal(size=n), 200, 1600) * np.interp(v, (0, 0.18, 0.24, 0.5, secs), (0, 0.9, 0.1, 0, 0))
    x = x + _roar(r, secs, 14)[:n] * np.interp(v, (0, 0.20, 0.27, 0.7, secs), (0, 0, 1.0, 0.35, 0)) + 1.6 * np.sin(2 * np.pi * (52 * v - 6 * v * v)) * np.exp(-np.maximum(0, v - 0.22) * 4) * (v > 0.22)
    put(x, _iron(r, 0.22, 1.2, 0.80), 0.25)
    return inside(x, secs, 2200, 0.22, 5512)


def axe_row(secs=4.0):
    """An axe that never misses a beat: a blow every 1/2.6 s, the first at 0.23."""
    r, x = np.random.default_rng(5513), np.zeros(int(SR * (secs + 0.5)))
    k = 0
    while 0.231 + k / 2.6 < secs:
        at = 0.231 + k / 2.6
        put(x, modes([(172, 1.0, 26), (415, 0.8, 34), (905, 0.5, 48), (1870, 0.25, 70)], 0.35, 1.0, 0.9, int(r.integers(1 << 30))), at, r.uniform(0.85, 1.0))
        put(x, band(r.normal(size=int(SR * 0.10)), 900, 6000) * np.linspace(1, 0, int(SR * 0.10)) ** 2, at + 0.02, 0.22)
        k += 1
    return room(x, 1.2, 2100, 0.34, 5514)[: int(SR * secs)]


def tree_down(secs=3.0):
    """It cracks, it leans, and it is down at 0.95."""
    r, x = np.random.default_rng(5515), np.zeros(int(SR * secs))
    for at, g in ((0.0, 1.0), (0.07, 0.7), (0.19, 0.8), (0.26, 0.4)):
        put(x, modes([(390, 1.0, 60), (930, 0.8, 80), (1900, 0.5, 110)], 0.2, 1.0, 1.2, int(r.integers(1 << 30))), at, 0.55 * g)
    n = int(SR * 0.85)
    put(x, band(r.normal(size=n), 300, 3800) * np.linspace(0, 1, n) ** 2.4, 0.12, 1.0)
    n = int(SR * 0.9)
    v = np.arange(n) / SR
    put(x, 2.4 * np.sin(2 * np.pi * (58 * v - 16 * v * v)) * np.exp(-v * 7) + band(r.normal(size=n), 90, 900) * np.exp(-v * 8) * 1.8 + band(r.normal(size=n), 2000, 8000) * np.exp(-v * 3.4) * 0.5, 0.95, 1.0)
    return room(x, 1.3, 1800, 0.30, 5516)[: int(SR * secs)]


def fire_fly(secs=4.0):
    """A burning thing comes over the fields and passes just above."""
    r = np.random.default_rng(5517)
    n = int(SR * secs)
    v = np.arange(n) / SR
    near = np.interp(v, (0, 1.2, 2.6, 3.2, secs), (0.05, 0.16, 0.75, 1.0, 0.25))
    a, b = _roar(r, secs, 10)[:n], band(r.normal(size=n), 700, 5200)
    x = (a + 0.55 * b * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * v))) * near
    put(x, _clatter(r, 1.4, 0.21, 0.9), 2.3, 0.8)
    pan = np.interp(v, (0, 2.4, secs), (0.35, 0.5, 0.72))
    return np.stack([x * np.sqrt(1 - pan), x * np.sqrt(pan)], 1)


def _dig(secs, seed, low=False):
    r, x = np.random.default_rng(seed), np.zeros(int(SR * (secs + 0.5)))
    k = 0
    while k * 0.52 < secs:
        n = int(SR * 0.20)
        put(x, band(r.normal(size=n), 700, 5200) * np.linspace(0.3, 1, n) ** 1.5 * np.interp(np.arange(n), (0, n * 0.92, n), (1, 1, 0)), k * 0.52 + 0.02, r.uniform(0.7, 1.0))
        put(x, _wood(r, 0.35, 0.8), k * 0.52 + 0.215)
        n = int(SR * 0.22)
        put(x, band(r.normal(size=n), 300, 2400) * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.6, k * 0.52 + 0.30, r.uniform(0.35, 0.55))
        k += 1
    return x[: int(SR * secs)]


def shovel_row(secs=6.24):
    """A shovelful every 0.52 s: scrape, lift, throw. (loop)"""
    return room(_dig(secs, 5518), 0.8, 2600, 0.20, 5519)[: int(SR * secs)]


def shovel_in(secs=6.24):
    """The same from my bed: through a wall, and lumps land under the window. (loop)"""
    r = np.random.default_rng(5520)
    x = band(_dig(secs, 5518), 60, 700) * 2.4
    for k in range(int(secs / 0.52)):
        n = int(SR * 0.12)
        put(x, band(r.normal(size=n), 70, 520) * np.linspace(1, 0, n) ** 2, k * 0.52 + 0.44, r.uniform(0.6, 1.3))
    return inside(x, secs, 900, 0.40, 5521)


def sieve_pour(secs=3.2):
    """Water through a hundred holes, until there is nothing left to run. It thins from 1.9 on."""
    r, x = np.random.default_rng(5522), np.zeros(int(SR * secs))
    put(x, _pour(r, secs, np.interp(np.arange(len(x)) / SR, (0, 0.5, 1.9, 2.6, secs), (0, 1, 0.9, 0.05, 0))), 0.0)
    for at in np.cumsum(r.uniform(0.02, 0.06, 90)):
        if 0.3 < at < 2.7:
            put(x, _drop(int(r.integers(1 << 30)), r.uniform(900, 2300), 0.5), at, 0.35 * (1 if at < 1.9 else 0.5))
    return room(x, 0.7, 3000, 0.14, 5523)[: int(SR * secs)]


def ice_take(secs=2.0):
    """The cold takes hold: fine cracks running outwards, then one clear note."""
    r, x = np.random.default_rng(5524), np.zeros(int(SR * secs))
    for _ in range(95):
        at = r.uniform(0, 1) ** 0.8 * 0.62
        put(x, modes([(r.uniform(2600, 6200), 1.0, 130), (r.uniform(1400, 2600), 0.5, 100)], 0.06, 1.0, 0.7, int(r.integers(1 << 30))), at, r.uniform(0.1, 0.6))
    put(x, modes([(1180, 1.0, 7), (2790, 0.7, 9), (4480, 0.4, 12)], 1.2, 0.7, 0.2, 5525), 0.62)
    return inside(x, secs, 5200, 0.30, 5526)


def crust_snap(secs=1.8):
    """A step of the ladder breaks at 0.0, three more under it, and everything lands at 0.75."""
    r, x = np.random.default_rng(5527), np.zeros(int(SR * secs))
    for at, g in ((0.004, 1.6), (0.16, 1.1), (0.27, 1.2), (0.36, 0.9)):
        put(x, _crust(r, g), at)
    n = int(SR * 0.35)
    v = np.arange(n) / SR
    put(x, 1.9 * np.sin(2 * np.pi * (74 * v - 40 * v * v)) * np.exp(-v * 12) + band(r.normal(size=n), 200, 2600) * np.exp(-v * 13), 0.75)
    put(x, _clatter(r, 0.75, 0.13, 0.8), 0.76, 0.8), put(x, _iron(r, 0.7, 0.9, 0.95), 0.80)
    return room(x, 0.8, 2400, 0.20, 5528)[: int(SR * secs)]


def crust_steps(secs=6.0):
    """It climbs: wood on wood, and the step under it complains. (loop)"""
    r, x = np.random.default_rng(5529), np.zeros(int(SR * secs))
    for k in range(int(secs / 0.5)):
        put(x, _wood(r, 0.6, r.uniform(0.7, 0.95)), 0.5 * k + 0.02), put(x, _crust(r, 0.45), 0.5 * k + 0.05), put(x, _wood(r, 0.3, 1.5), 0.5 * k + 0.24)
    return room(x, 0.7, 2600, 0.16, 5530)[: int(SR * secs)]


def burn_run(secs=4.0):
    """It runs in circles, all on fire. Once round in 0.87 s."""
    r = np.random.default_rng(5531)
    n = int(SR * secs)
    v = np.arange(n) / SR
    x = _roar(r, secs, 26)[:n] + 0.9 * _clatter(r, secs, 0.147, 0.9)[:n]
    p = 0.5 + 0.34 * np.cos(7.2 * v + 0.9)
    y = np.stack([x * np.sqrt(p), x * np.sqrt(1 - p)], 1) * (0.72 + 0.28 * np.sin(7.2 * v + 0.9))[:, None]
    return y


def rake_glass(secs=1.6):
    """Knuckles of wood on an upstairs window, at 0, .32 and .64."""
    r, x = np.random.default_rng(5532), np.zeros(int(SR * secs))
    for at, g in ((0.004, 0.9), (0.324, 0.95), (0.644, 1.0)):
        put(x, modes([(188, 1.0, 26), (640, 0.9, 30), (1720, 0.7, 34), (3150, 0.45, 40)], 0.5, 1.0, 0.8, int(r.integers(1 << 30))), at, g)
        for q in range(5):                                      # the pane shivers in its frame
            put(x, modes([(2400, 1.0, 90), (4100, 0.6, 120)], 0.08, 0.10, 0.4, int(r.integers(1 << 30))), at + 0.03 + 0.022 * q, 1 - 0.18 * q)
    return inside(x, secs, 2100, 0.42, 5533)


def pot_tilt(secs=0.9):
    """The head turns on its post."""
    r, x = np.random.default_rng(5534), np.zeros(int(SR * secs))
    put(x, _creak(r, 0.22, 330), 0.0, 1.0), put(x, _iron(r, 0.22, 0.6, 0.86), 0.20)
    return inside(x, secs, 2000, 0.30, 5535)


def kratt_come(secs=2.1):
    """Over the board of the bed and at me: wood, straw, and a fire that opens. Silence at 1.6."""
    r = np.random.default_rng(5536)
    n = int(SR * secs)
    v = np.arange(n) / SR
    x = _roar(r, secs, 30)[:n] * np.interp(v, (0, 0.10, 0.6, 1.5, 1.62, secs), (0, 0.25, 0.8, 1.7, 0, 0))
    put(x, _clatter(r, 1.5, 0.12, 1.0), 0.08, 1.0)
    x = x + 1.6 * np.sin(2 * np.pi * (44 * v + 11 * v * v)) * np.interp(v, (0, 0.3, 1.5, 1.62, secs), (0, 0.5, 1.3, 0, 0))
    return inside(np.tanh(x * 0.8), secs, 2600, 0.20, 5537) * np.interp(v, (0, 1.60, 1.66, secs), (1, 1, 0, 0))[:, None]


KRATTSET = dict(rake_tap=(rake_tap, 0.60), pot_set=(pot_set, 0.80), broom_in=(broom_in, 0.70), rake_in=(rake_in, 0.75), snow_drop=(snow_drop, 0.60), coal_wake=(coal_wake, 0.85), axe_row=(axe_row, 0.80), tree_down=(tree_down, 0.85),
                fire_fly=(fire_fly, 0.85), shovel_row=(shovel_row, 0.70), shovel_in=(shovel_in, 0.60), sieve_pour=(sieve_pour, 0.60), ice_take=(ice_take, 0.70), crust_snap=(crust_snap, 0.85), crust_steps=(crust_steps, 0.65), burn_run=(burn_run, 0.85),
                rake_glass=(rake_glass, 0.80), pot_tilt=(pot_tilt, 0.60), kratt_come=(kratt_come, 0.95))


# ---------------------------------------------------------------- EP56: a hotel on the south coast of Java
def bay_day(secs=14.03):
    """Her room in the morning: long surf below the terrace, silk that moves, two small birds."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = 0.8 * _surf(r, secs, 3.1, 90, 1300) + 0.05 * band(r.normal(size=n), 1800, 6000) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.21 * t + r.uniform(0, 6))) ** 2
        for _ in range(4):
            a, hz = r.uniform(0.3, secs - 1.8), r.uniform(2600, 3600)
            for j in range(int(r.integers(3, 6))):
                m = int(SR * 0.075)
                q = np.arange(m) / SR
                put(x, np.sin(2 * np.pi * (hz * q + 5200 * q * q)) * np.sin(np.pi * q / q[-1]) ** 2, a + 0.13 * j, 0.035)
        return x
    return loop(wide(one, (5601, 5602)), 1.0)


def bay_night(secs=14.03):
    """The same sea at night, nearer and heavier."""
    return loop(wide(lambda r: _surf(r, secs, 2.4, 60, 1100) + 0.35 * _surf(r, secs, 3.7, 40, 260), (5603, 5604)), 1.0)


def sea_stops(secs=3.0):
    """The last wave runs back over the pebbles and takes its own sound with it (silence at 0.62)."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        e = np.interp(t, (0, 0.40, 0.58, 0.64, secs), (0.35, 1.0, 0.8, 0.0, 0.0))
        x = band(r.normal(size=n), 260, 2600) * e
        for _ in range(60):
            put(x, modes([(r.uniform(900, 2400), 1.0, 120)], 0.05, 1.0, 0.5, int(r.integers(1 << 30))), r.uniform(0.05, 0.55), 0.18)
        return x + 0.10 * np.sin(2 * np.pi * 61 * t) * np.interp(t, (0, 0.62, 0.8, secs), (0, 0, 1, 0))
    return wide(one, (5605, 5606))


def wet_dress(secs=5.6):
    """Many yards of wet silk are pulled up a stone staircase, step by step: a pull every 0.60 s, it slaps, it runs out."""
    r = np.random.default_rng(5610)
    n = int(SR * secs)
    x, t = np.zeros(n), np.arange(n) / SR
    for k in range(9):
        at = 0.04 + 0.60 * k + r.uniform(-0.03, 0.03)
        m = int(SR * 0.52)
        u = np.arange(m) / m
        put(x, (band(r.normal(size=m), 380, 2300) + 0.45 * band(r.normal(size=m), 2300, 7000)) * np.sin(np.pi * u ** 0.6) ** 1.5 * (0.7 + 0.3 * np.sin(2 * np.pi * (31 * u + 9 * u * u))), at, r.uniform(0.7, 1.0))
        q = int(SR * 0.16)
        v = np.arange(q) / SR
        put(x, band(r.normal(size=q), 120, 900) * np.exp(-v * 34) * np.minimum(1, v / 0.003), at + 0.40, 1.5 * r.uniform(0.7, 1.1))
        for _ in range(4):
            put(x, _drop(int(r.integers(1 << 30)), r.uniform(700, 1500)), at + r.uniform(0.3, 0.6), r.uniform(0.10, 0.28))
    x += 0.20 * _slosh(n, r, 500, 2600, 5) * np.interp(t, (0, 0.5, secs - 0.4, secs), (0.3, 1, 1, 0))
    return inside(x, secs, 2600, 0.34, 5611)


def silk_smooth(secs=2.8):
    """Two flat hands stroke a silk cover from the middle outwards; again (0.10 and 1.25)."""
    r = np.random.default_rng(5612)
    x = np.zeros(int(SR * secs))
    for at, d in ((0.10, 0.95), (1.25, 1.05)):
        m = int(SR * d)
        u = np.arange(m) / m
        put(x, band(r.normal(size=m), 1500, 7500) * np.sin(np.pi * u) ** 1.4 * (0.85 + 0.15 * np.sin(2 * np.pi * 23 * u)) + 0.3 * band(r.normal(size=m), 250, 900) * np.sin(np.pi * u) ** 2, at)
    return inside(x, secs, 4200, 0.12, 5613)


def sheet_soak(secs=1.8):
    """A palm goes down on linen, and the linen is full of water (0.10)."""
    r = np.random.default_rng(5614)
    x = np.zeros(int(SR * secs))
    m = int(SR * 0.95)
    u = np.arange(m) / m
    put(x, band(r.normal(size=m), 300, 1900) * np.exp(-u * 3.2) * np.minimum(1, u / 0.04) * (0.6 + 0.4 * np.sin(2 * np.pi * (22 * u - 8 * u * u)) ** 2), 0.10)
    for k in range(26):
        put(x, _drop(5615 + k, r.uniform(420, 1500), 0.4), 0.14 + 0.95 * r.random() ** 1.3, r.uniform(0.10, 0.42))
    return inside(x, secs, 3400, 0.12, 5616)


def cover_off(secs=2.6):
    """A big cotton cover slides off a rail (0.02), falls, and six hangers knock together (0.55 on)."""
    r = np.random.default_rng(5620)
    x = np.zeros(int(SR * secs))
    m = int(SR * 0.72)
    u = np.arange(m) / m
    put(x, (band(r.normal(size=m), 500, 4200) + 0.8 * band(r.normal(size=m), 110, 500)) * np.interp(u, (0, 0.15, 0.7, 0.85, 1), (0, 0.6, 1.0, 1.3, 0)), 0.02)
    q = int(SR * 0.30)
    v = np.arange(q) / SR
    put(x, band(r.normal(size=q), 70, 620) * np.exp(-v * 17) * np.minimum(1, v / 0.004), 0.66, 1.9)
    for k in range(15):
        a = 0.55 + 0.09 * k + r.uniform(-0.03, 0.03)
        put(x, modes([(r.uniform(2100, 2600), 1.0, 26), (r.uniform(3900, 4700), 0.6, 34), (6400, 0.3, 50)], 0.3, 1.0, 0.25, 5621 + k), a, 0.42 * math_exp(-0.16 * k))
    return inside(x, secs, 3600, 0.20, 5640)


def math_exp(v):
    return float(np.exp(v))


def wave_silk(secs=2.4):
    """A wave gets up: low water, and over it a rustle, as if it wore something."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        e = np.interp(t, (0, 1.5, 2.0, secs), (0.15, 1.0, 0.8, 0)) ** 1.4
        return (1.3 * band(r.normal(size=n), 45, 420) + 0.40 * band(r.normal(size=n), 1600, 6500) * (0.5 + 0.5 * np.sin(2 * np.pi * (3.1 * t + r.uniform(0, 1)))) ** 1.5) * e
    return wide(one, (5641, 5642))


def queen_knock(secs=3.2):
    """Three slow, polite knocks on teak (0.04, 0.35, 0.65). Every one of them goes on under the floor, and gold rings answer."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(5650)
    for k, at in enumerate((0.04, 0.35, 0.65)):
        put(x, _wood(r, 1.0, 0.86 - 0.02 * k, 0.4), at)
        put(x, modes([(58, 1.0, 3.2), (87, 0.6, 4.2), (131, 0.25, 6.0)], 2.2, 1.0, 0.0, 5651 + k), at, 0.75)
        for j in range(3):
            put(x, modes([(3150 + 260 * j, 1.0, 16), (5230 + 190 * j, 0.6, 22)], 0.4, 1.0, 0.1, 5655 + 3 * k + j), at + 0.012 + 0.021 * j, 0.10)
    return inside(x, secs, 2300, 0.30, 5660)


def _bubbles(r, secs, rate, lo=260, hi=1100):
    x = np.zeros(int(SR * secs))
    at = r.uniform(0, 0.2)
    while at < secs - 0.25:
        m = int(SR * r.uniform(0.04, 0.12))
        q = np.arange(m) / SR
        hz = r.uniform(lo, hi)
        put(x, np.sin(2 * np.pi * (hz * q + 2600 * q * q)) * np.abs(np.sin(np.pi * q / q[-1])) ** 1.5, at, r.uniform(0.2, 1.0))
        at += r.exponential(1.0 / rate)
    return x


def air_thick(secs=2.4):
    """The hall fills with something heavier than air: every other sound goes dull, the ears press (full at 1.5)."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        e = np.interp(t, (0, 1.5, 2.2, secs), (0, 1.0, 1.0, 0.0)) ** 2
        x = band(r.normal(size=n), 35, 190) * e * 1.4 + np.sin(2 * np.pi * np.cumsum(np.interp(t, (0, secs), (92, 47))) / SR) * e * 0.8
        return x + 0.35 * _bubbles(r, secs, 9, 180, 600) * e
    return wide(one, (5661, 5662))


def under_room(secs=6.03):
    """A room that is full of sea: pressure, slow water, bubbles, and far off a string of small shells."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = 0.9 * band(r.normal(size=n), 40, 260) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.35 * t + r.uniform(0, 6))) + 0.30 * _bubbles(r, secs, 13)
        for k in range(7):
            put(x, modes([(r.uniform(700, 1150), 1.0, 7)], 0.8, 1.0, 0.0, int(r.integers(1 << 30))), r.uniform(0.1, secs - 1.6), 0.07)
        return x
    return loop(wide(one, (5663, 5664)), 1.0)


def hotel_below(secs=9.03):
    """Still water at night; from under it, dull, a hotel that is open: the bell on the desk, a trolley, steps, somebody hums."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        y = np.zeros(n)
        for a in (0.6, 3.9, 4.25, 7.0):
            put(y, _bell(5670, 1180.0, 1.6), a, 0.9)
        for k in range(int(secs / 0.52)):
            put(y, _wood(r, 0.5, 0.55, 0.25), 0.2 + 0.52 * k + r.uniform(-0.02, 0.02), 0.6)
        y += 0.45 * band(r.normal(size=n), 180, 700) * (0.5 + 0.5 * np.sin(2 * np.pi * 7.3 * t)) * np.interp(t, (0, 2, 4.5, 6, secs), (0.2, 1, 0.2, 0.9, 0.2))
        f = np.interp(t, np.arange(0, secs + 1, 0.75), np.array([196, 220, 247, 220, 196, 165, 185, 196, 247, 262, 247, 220, 196, 196])[:len(np.arange(0, secs + 1, 0.75))])
        y += 0.35 * np.sin(2 * np.pi * np.cumsum(f * (1 + 0.006 * np.sin(2 * np.pi * 5.2 * t))) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 1.5 - 1)) ** 0.6
        y = band(y, 70, 640) * (1 + 0.25 * np.sin(2 * np.pi * 0.7 * t + r.uniform(0, 6)))
        return y + 0.35 * _lap(r, secs, 1.2) + 0.12 * _bubbles(r, secs, 3)
    return loop(wide(one, (5665, 5666)), 1.0)


def door_seep(secs=3.0):
    """Water comes out from under a door and finds its way."""
    r = np.random.default_rng(5680)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = _slosh(n, r, 420, 2400, 9) * np.interp(t, (0, 0.5, 2.2, secs), (0, 1, 0.8, 0)) + 0.5 * _bubbles(r, secs, 16, 500, 1700) * np.interp(t, (0, 0.4, 2.4, secs), (0, 1, 0.7, 0))
    return inside(x, secs, 3000, 0.25, 5681)


QUEENSET = dict(bay_day=(bay_day, 0.60), bay_night=(bay_night, 0.75), sea_stops=(sea_stops, 0.75), wet_dress=(wet_dress, 0.75), silk_smooth=(silk_smooth, 0.50), sheet_soak=(sheet_soak, 0.70), cover_off=(cover_off, 0.80), wave_silk=(wave_silk, 0.85),
                queen_knock=(queen_knock, 0.90), air_thick=(air_thick, 0.85), under_room=(under_room, 0.75), hotel_below=(hotel_below, 0.70), door_seep=(door_seep, 0.60))


def storm_oak(secs=15.0):
    """A storm goes through bare old trees: a deep roar that comes and goes, dry branches knock, one trunk complains."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        k = np.arange(0, secs + 1.5, 1.5)
        g = np.interp(t, k, r.uniform(0.35, 1.0, len(k)))
        x = 1.5 * band(r.normal(size=n), 60, 330) * g + 0.75 * band(r.normal(size=n), 330, 1100) * g ** 1.8 + 0.18 * band(r.normal(size=n), 1100, 4200) * g ** 3
        for _ in range(34):
            put(x, _wood(r, 1.0, r.uniform(1.1, 2.6), 0.2), r.uniform(0.1, secs - 0.4), r.uniform(0.03, 0.12))
        for at in (3.2, 9.6):
            put(x, _creak(r, 1.3, 120), at + r.uniform(-0.5, 0.5), 0.16)
        return x
    return loop(wide(one, (5701, 5702)), 1.0)


def _links(r, secs, rate, hz=1.0, heavy=1.0):
    """Links of a thick iron chain knock against each other. rate: how many a second, over time (array)."""
    n = int(SR * secs)
    x, at = np.zeros(n), 0.0
    rate = np.asarray(rate, float)
    while at < secs - 0.12:
        at += r.exponential(1.0 / rate.max())
        if at > secs - 0.12 or r.random() * rate.max() > float(np.interp(at / secs, np.linspace(0, 1, len(rate)), rate)):
            continue
        f = r.uniform(0.86, 1.16) * hz
        put(x, modes([(612 * f, 1.0, 26), (1490 * f, 0.8, 30), (2710 * f, 0.6, 36), (4380 * f, 0.4, 48), (6100 * f, 0.18, 60)], 0.24, 1.0, 0.35, int(r.integers(1 << 30))), at, r.uniform(0.25, 1.0))
        if r.random() < 0.35:
            put(x, modes([(168 * f, 1.0, 22), (295 * f, 0.7, 28)], 0.25, 1.0, 0.1, int(r.integers(1 << 30))), at, 0.8 * heavy)
    return x


def chain_down(secs=2.2):
    """One end of a heavy chain hits a wet road (0.02) and the rest comes after it."""
    r = np.random.default_rng(5710)
    x = _links(r, secs, (46, 38, 24, 9, 2, 0, 0), 0.92, 1.3)
    n = int(SR * 0.4)
    v = np.arange(n) / SR
    put(x, band(r.normal(size=n), 45, 260) * np.exp(-v * 15) * np.minimum(1, v / 0.003), 0.02, 14.0)
    return room(x, secs, 2600, 0.45, 5711)


def chain_up(secs=3.4):
    """The other end goes up: the chain runs off the road link by link, higher and higher away."""
    r = np.random.default_rng(5720)
    x = _links(r, secs, (10, 22, 30, 30, 26, 18, 8, 0), 1.0, 0.8)
    t = np.arange(len(x)) / SR
    far = np.clip(t / secs, 0, 1)
    x = x * (1 - far) ** 0.8 + band(x, 300, 1900) * far * 0.8
    return room(x, secs, 2400, 0.50, 5721)


def chain_wind(secs=4.4):
    """A chain is dragged round a trunk three times: rasp of bark, and a clank as each turn lies down (0.6, 2.0, 3.3)."""
    r = np.random.default_rng(5730)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.zeros(n)
    for a in (0.0, 1.35, 2.65):
        e += np.interp(t, (a, a + 0.15, a + 0.75, a + 1.0), (0, 1, 0.8, 0), left=0, right=0)
    x = 0.55 * band(r.normal(size=n), 260, 2300) * e * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * t)) + 0.8 * _links(r, secs, (22, 26, 12, 24, 26, 12, 24, 24, 6), 0.95, 1.0)
    for a in (0.6, 2.0, 3.3):
        put(x, _wood(r, 1.0, 0.55, 0.4), a, 1.6)
        put(x, _links(r, 0.5, (40, 20, 0), 0.8, 1.6), a, 0.9)
    return inside(x, secs, 2600, 0.18, 5731)


def chain_tug(secs=3.6):
    """He pulls. The slack goes (0.02), iron rings tight, the whole oak groans, the bark burns under the links."""
    r = np.random.default_rng(5740)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    put(x, _links(r, 0.4, (60, 60, 10), 0.85, 1.8), 0.0, 1.0)
    put(x, modes([(74, 1.0, 5), (118, 0.8, 6), (392, 0.5, 5), (911, 0.35, 6), (1733, 0.2, 7)], 1.8, 1.0, 0.4, 5741), 0.10, 2.2)
    put(x, _creak(r, 2.3, 74), 0.25, 1.5)
    put(x, _creak(r, 1.9, 118), 0.45, 0.8)
    e = np.interp(t, (0, 0.2, 0.6, 2.3, secs), (0, 0, 1, 0.55, 0))
    x += 0.38 * band(r.normal(size=n), 2100, 8200) * e * (0.7 + 0.3 * band(r.normal(size=n), 4, 22) * 6).clip(0.2, 1.4) + 0.7 * band(r.normal(size=n), 38, 130) * e
    return inside(x, secs, 2100, 0.30, 5742)


def root_crack(secs=2.6):
    """Roots as thick as a man give way under a road: three cracks (0.02, 0.30, 0.52), asphalt breaks, earth thumps."""
    r = np.random.default_rng(5750)
    x = np.zeros(int(SR * secs))
    for a, g in ((0.02, 1.0), (0.30, 0.75), (0.52, 1.1)):
        m = int(SR * 0.10)
        put(x, band(r.normal(size=m), 500, 7000) * np.linspace(1, 0, m) ** 3, a, 1.7 * g)
        put(x, modes([(61, 1.0, 9), (133, 0.9, 13), (287, 0.6, 22)], 0.8, 1.0, 0.3, int(r.integers(1 << 30))), a, 1.9 * g)
    for _ in range(46):
        put(x, _wood(r, 0.6, r.uniform(1.6, 3.4), 0.12), 0.55 + 1.4 * r.random() ** 1.7, r.uniform(0.05, 0.28))
    return room(x, secs, 2200, 0.40, 5751)


def chain_slack(secs=2.4):
    """The pull is gone. The whole chain comes down out of the sky at once (0.35 on) and lies still."""
    r = np.random.default_rng(5760)
    x = _links(r, secs, (0, 6, 52, 48, 26, 10, 3, 0, 0, 0), 0.90, 1.5)
    n = int(SR * 0.5)
    v = np.arange(n) / SR
    for a, g in ((0.40, 12.0), (0.62, 8.0), (0.95, 4.0)):
        put(x, band(r.normal(size=n), 45, 300) * np.exp(-v * 14) * np.minimum(1, v / 0.004), a, g)
    return room(x, secs, 2600, 0.42, 5761)


def pack_run(secs=7.0):
    """A hundred dogs run past, left and right: claws on a wet road, spray, breath. No barking now."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = 0.35 * band(r.normal(size=n), 500, 3200) + 0.5 * band(r.normal(size=n), 60, 300)
        for _ in range(int(secs * 46)):
            m = int(SR * r.uniform(0.010, 0.030))
            put(x, band(r.normal(size=m), 1200, 6500) * np.linspace(1, 0, m) ** 2, r.uniform(0, secs - 0.05), r.uniform(0.4, 1.7))
        for _ in range(int(secs * 15)):
            put(x, modes([(r.uniform(70, 120), 1.0, 34)], 0.12, 1.0, 0.05, int(r.integers(1 << 30))), r.uniform(0, secs - 0.2), r.uniform(0.6, 1.4))
        for k in range(int(secs / 0.30)):                       # breath, in the time of a gallop
            m = int(SR * 0.15)
            put(x, band(r.normal(size=m), 700, 2600) * np.hanning(m), 0.02 + 0.30 * k + r.uniform(-0.03, 0.03), r.uniform(0.5, 1.2))
        return x
    return loop(wide(one, (5771, 5772)), 1.0)


def coat_road(secs=1.8):
    """Somebody lies down on a wet road: knees (0.10), two hands (0.42, 0.52), a parka, a torch that rolls (0.95)."""
    r = np.random.default_rng(5780)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 0.45 * band(r.normal(size=n), 700, 4200) * np.interp(t, (0, 0.1, 0.9, 1.3, secs), (0, 0.6, 1, 0.2, 0))
    for a, g, f in ((0.10, 1.6, 95), (0.42, 1.0, 180), (0.52, 1.0, 190), (0.80, 1.2, 80)):
        put(x, modes([(f, 1.0, 26), (f * 2.3, 0.4, 40)], 0.3, 1.0, 0.25, int(r.integers(1 << 30))), a, g)
    for k in range(6):
        put(x, modes([(940, 1.0, 45), (2210, 0.5, 60)], 0.12, 1.0, 0.3, 5781 + k), 0.95 + 0.11 * k, 0.5 * math_exp(-0.4 * k))
    return inside(x, secs, 3000, 0.12, 5790)


def dog_gone(secs=2.2):
    """What was a dog is a boy: a breath of wind goes inwards, claws stop, two shoes stand on the road (1.30, 1.42)."""
    r = np.random.default_rng(5795)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 200, 2600) * np.interp(t, (0, 1.05, 1.20, secs), (0, 1, 0, 0)) ** 2.2
    for a in (1.30, 1.42):
        put(x, modes([(120, 1.0, 30), (310, 0.5, 44)], 0.25, 1.0, 0.4, int(r.integers(1 << 30))), a, 0.9)
    return room(x, secs, 2400, 0.30, 5796)


HUNTSET = dict(storm_oak=(storm_oak, 0.60), chain_down=(chain_down, 0.85), chain_up=(chain_up, 0.75), chain_wind=(chain_wind, 0.80), chain_tug=(chain_tug, 0.90), root_crack=(root_crack, 0.90),
               chain_slack=(chain_slack, 0.85), pack_run=(pack_run, 0.75), coat_road=(coat_road, 0.75), dog_gone=(dog_gone, 0.75))


# ------------------------------------------------------------------ the Santa Compana (EP58)
def wax_crack(secs=1.6):
    """Stiff fingers bend, and the wax on them breaks: tiny dry ticks, two of them bigger."""
    r = np.random.default_rng(581)
    x = np.zeros(int(SR * secs))
    for k in range(26):
        g = r.uniform(0.15, 0.5) if k % 11 else 1.0
        f = r.uniform(1500, 3600) * (0.7 if g == 1.0 else 1)
        put(x, modes([(f, 1.0, 190), (f * 1.9, 0.6, 260)], 0.06, g, 0.7, int(r.integers(1 << 30))), min(secs - 0.1, 0.02 + r.beta(1.3, 2.2) * (secs - 0.2)))
    return inside(x, 0.35, 4200, 0.18, 58)


def wax_drops(secs=5.0):
    """Hot wax falls on stone now and then: soft, no splash."""
    r = np.random.default_rng(582)
    x = np.zeros(int(SR * secs))
    for at in (0.10, 1.30, 2.05, 3.60, 4.20):
        put(x, modes([(210 * r.uniform(0.9, 1.2), 1.0, 60), (520, 0.5, 90)], 0.12, r.uniform(0.6, 1.0), 0.35, int(r.integers(1 << 30))), at)
    return inside(x, 0.8, 2600, 0.35, 59)


def boots_down(secs=5.6, gap=0.512):
    """Rubber boots come down wooden stairs, no hurry, nobody awake in them."""
    r = np.random.default_rng(583)
    x = np.zeros(int(SR * secs))
    for k in range(int((secs - 0.4) / gap)):
        at, up = 0.05 + k * gap + r.uniform(-0.012, 0.012), k < 5
        put(x, modes([(82, 1.4, 26), (148 if up else 118, 1.0, 34), (330, 0.35, 60)], 0.34, 1.0 if k % 2 else 0.88, 0.18, int(r.integers(1 << 30))), at)
        n = int(SR * 0.10)
        put(x, band(r.normal(size=n), 300, 1500) * np.hanning(n), at + 0.10, 0.9)                                    # the sole peels off again
        if up and k % 2:
            put(x, _creak(r, 0.26, 210), at + 0.04, 0.16)
    return inside(x, 1.0, 2400, 0.42, 60)


def boots_stone(secs=9.0, gap=0.62):
    """The same boots on wet stone, and the foot of the staff at every second step."""
    r = np.random.default_rng(584)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for k in range(int(secs / gap)):
        at, m = 0.03 + k * gap, int(SR * 0.16)
        v = np.arange(m) / SR
        put(x, band(r.normal(size=m), 160, 1300) * np.exp(-v * 34) * np.minimum(1, v / 0.004), at, 4.2 * r.uniform(0.85, 1.1))
        put(x, band(r.normal(size=m), 1200, 5200) * np.exp(-v * 50), at + 0.07, 0.7)
        if k % 2:
            put(x, modes([(410, 1.0, 46), (930, 0.7, 60), (2050, 0.4, 90)], 0.2, 0.55, 0.4, int(r.integers(1 << 30))), at + 0.05)
    return room(x[:n], 1.4, 2200, 0.30, 61)


def boots_lane():
    """The same walk, slower: he has all night."""
    return boots_stone(9.2, 0.935)


def candles_pass(secs=6.03):
    """Many small flames in moving air. Close to the ear it is almost cloth."""
    n = int(SR * secs)

    def one(r):
        x = np.zeros(n)
        t = np.arange(n) / SR
        for _ in range(9):
            f, p = r.uniform(5, 11), r.uniform(0, 6)
            x += band(r.normal(size=n), 90, r.uniform(380, 900)) * np.clip(np.sin(2 * np.pi * f * t + p + 1.4 * np.sin(1.7 * t + p)), 0, 1) ** 2 * (0.5 + 0.5 * np.sin(0.8 * t + 2 * p))
        for _ in range(26):
            m = int(SR * 0.008)
            put(x, band(r.normal(size=m), 1800, 7000) * np.linspace(1, 0, m), r.uniform(0, secs - 0.05), r.uniform(0.3, 1.2))
        return x
    return loop(wide(one, (585, 586)), 1.0)


def wick_catch(secs=1.6):
    """A candle nobody lit."""
    r = np.random.default_rng(587)
    n = int(SR * secs)
    v = np.arange(n) / SR
    x = band(r.normal(size=n), 160, 1600) * np.exp(-((v - 0.16) / 0.09) ** 2) * 2.2 + band(r.normal(size=n), 90, 420) * np.clip((v - 0.2) / 0.2, 0, 1) * np.exp(-v * 2.0)
    for k in range(7):
        m = int(SR * 0.006)
        put(x, band(r.normal(size=m), 2200, 8000) * np.linspace(1, 0, m), 0.01 + 0.03 * k, 1.6)
    return inside(x, 0.6, 3000, 0.25, 62)


def staff_take(secs=1.5):
    """A hand closes round a long staff: skin on wood, the candles rattle in their cups, the foot of it leaves the stone."""
    r = np.random.default_rng(588)
    x = np.zeros(int(SR * secs))
    put(x, modes([(300, 1.0, 40), (720, 0.6, 60)], 0.2, 0.9, 0.25, 5), 0.02)
    for at, g in ((0.10, 0.5), (0.17, 0.35), (0.27, 0.22)):
        put(x, modes([(1650, 1.0, 60), (2900, 0.7, 75), (4400, 0.4, 95)], 0.14, g * 0.7, 0.3, int(r.integers(1 << 30))), at)
    m = int(SR * 0.4)
    put(x, band(r.normal(size=m), 500, 2600) * np.hanning(m), 0.35, 0.9)
    return inside(x, 0.8, 3000, 0.30, 63)


def spoons_cross(secs=0.9):
    """Two wooden spoons are held up as a cross."""
    r = np.random.default_rng(589)
    x = np.zeros(int(SR * secs))
    put(x, _wood(r, 1.0, 2.4, 0.2), 0.02), put(x, _wood(r, 0.45, 2.7, 0.2), 0.12), put(x, _wood(r, 0.2, 2.55, 0.2), 0.19)
    return inside(x, 0.6, 3400, 0.30, 64)


def pen_arm(secs=2.4, letters=12):
    """A ballpoint on skin: short soft strokes, a lift between letters."""
    r = np.random.default_rng(590)
    x, at = np.zeros(int(SR * (secs + 0.1))), 0.02
    gap = secs / letters
    for _ in range(letters):
        q = at
        for _ in range(int(r.integers(2, 4))):
            m = int(SR * r.uniform(0.35, 0.6) * gap / 2)
            put(x, band(r.normal(size=m), 1300, 5200) * np.hanning(m) ** 0.6 * (1 + 0.5 * np.sin(np.arange(m) * 2 * np.pi * 120 / SR)), q, r.uniform(0.6, 1.0))
            q += m / SR * 0.9
        at += gap
    return inside(x, 0.25, 4200, 0.10, 65)


def coins_back(secs=1.3):
    """Four coins under a flat hand, across an old wooden counter."""
    r = np.random.default_rng(591)
    n = int(SR * secs)
    v = np.arange(n) / SR
    e = np.clip(np.sin(np.pi * np.clip(v / 0.75, 0, 1)), 0, 1)
    x = band(r.normal(size=n), 300, 2400) * e * 1.6
    for _ in range(22):
        f = r.choice([5200, 6100, 7300, 8100]) * r.uniform(0.98, 1.02)
        put(x, modes([(f, 1.0, 60), (f * 1.52, 0.5, 80)], 0.1, r.uniform(0.1, 0.4), 0.2, int(r.integers(1 << 30))), r.uniform(0.03, 0.74))
    return inside(x, 0.6, 4200, 0.22, 66)


def loaf_slide(secs=1.2):
    """A heavy loaf over the same counter."""
    r = np.random.default_rng(592)
    n = int(SR * secs)
    v = np.arange(n) / SR
    e = np.clip(np.sin(np.pi * np.clip(v / 0.90, 0, 1)), 0, 1)
    x = (band(r.normal(size=n), 120, 700) * 1.6 + band(r.normal(size=n), 700, 2600) * 0.7) * e * (1 + 0.35 * np.sin(2 * np.pi * 31 * v))
    return inside(x, 0.6, 2600, 0.24, 67)


def phone_shelf(secs=0.9):
    """Thin glass edge down on a board, then the back leans on a tin."""
    r = np.random.default_rng(593)
    x = np.zeros(int(SR * secs))
    put(x, modes([(420, 1.0, 60), (1300, 0.7, 80), (3100, 0.3, 120)], 0.2, 1.0, 0.5, 9), 0.02)
    put(x, modes([(900, 1.0, 40), (2350, 0.8, 50), (3900, 0.5, 60)], 0.3, 0.45, 0.2, int(r.integers(1 << 30))), 0.20)
    return inside(x, 0.5, 3600, 0.24, 68)


def stone_lane(secs=14.03):
    """A village at night in fog: no wind to speak of, a gutter somewhere, very far a stream."""
    n = int(SR * secs)

    def one(r):
        t = np.arange(n) / SR
        x = band(r.normal(size=n), 60, 300) * (0.55 + 0.25 * np.sin(2 * np.pi * t / 7.0)) + 0.16 * band(r.normal(size=n), 700, 2600)
        for _ in range(9):
            put(x, _drop(int(r.integers(1 << 30)), r.uniform(700, 1500)), r.uniform(0, secs - 0.4), r.uniform(0.05, 0.22))
        return x
    return loop(wide(one, (594, 595)), 1.0)


def door_alone(secs=3.2):
    """A heavy house door is drawn shut by no hand: hinge, a long pause, the latch."""
    r = np.random.default_rng(596)
    x = np.zeros(int(SR * secs))
    put(x, _creak(r, 1.45, 150), 0.02, 0.55), put(x, _creak(r, 0.5, 118), 1.35, 0.40)
    put(x, modes([(74, 1.6, 17), (131, 1.0, 26), (260, 0.5, 40)], 0.7, 1.2, 0.25, 12), 2.02)
    put(x, modes([(1250, 0.8, 50), (2600, 0.6, 70)], 0.2, 0.8, 0.5, 13), 2.16), put(x, modes([(1050, 0.7, 50), (2300, 0.4, 70)], 0.2, 0.5, 0.4, 14), 2.27)
    return inside(x, 1.2, 2600, 0.42, 69)


WAXSET = dict(wax_crack=(wax_crack, 0.70), wax_drops=(wax_drops, 0.60), boots_down=(boots_down, 0.80), boots_stone=(boots_stone, 0.70), boots_lane=(boots_lane, 0.70), candles_pass=(candles_pass, 0.60), wick_catch=(wick_catch, 0.75), staff_take=(staff_take, 0.80),
              spoons_cross=(spoons_cross, 0.80), pen_arm=(pen_arm, 0.60), coins_back=(coins_back, 0.70), loaf_slide=(loaf_slide, 0.70), phone_shelf=(phone_shelf, 0.75), stone_lane=(stone_lane, 0.55), door_alone=(door_alone, 0.85))


# ---------------------------------------------------------------- EP59: brass bells, an iron comb, frost, tea glasses
def _brass(r, force=1.0, hz=None, secs=0.9):
    """One of the small cast bells on its rope: cracked with cold, short."""
    f = hz or r.choice([612, 655, 702, 748, 801, 866])
    return modes([(f, 1.0, 9), (f * 1.71, 0.8, 12), (f * 2.63, 0.62, 15), (f * 3.92, 0.34, 21), (f * 5.31, 0.18, 30)], secs, force, 0.22, int(r.integers(1 << 30)))


def brass_sway(secs=9.03):
    """It stands and breathes: now and then a bell touches the next. A loop."""
    def one(r):
        x, at = np.zeros(int(SR * secs)), 0.05
        while at < secs - 1.0:
            put(x, _brass(r, r.uniform(0.25, 0.8)), at, r.uniform(0.3, 1.0))
            if r.random() < 0.5:
                put(x, _brass(r, 0.4), at + r.uniform(0.05, 0.16), r.uniform(0.2, 0.5))
            at += r.uniform(0.30, 1.05)
        return x
    return loop(wide(one, (600, 601)), 0.8)


def brass_step(secs=2.2):
    """One heavy foot in the snow and all nine bells at once. The foot is at 0.02."""
    r = np.random.default_rng(602)
    x = np.zeros(int(SR * secs))
    put(x, modes([(52, 1.6, 15), (88, 1.0, 22), (150, 0.5, 34)], 0.7, 1.3, 0.35, 15), 0.02, 1.1)
    n = int(SR * 0.42)
    put(x, band(r.normal(size=n), 500, 3200) * np.linspace(1, 0, n) ** 1.6 * 5, 0.03, 0.8)
    for k in range(16):
        put(x, _brass(r, 0.8), 0.04 + 0.9 * r.random() ** 2.0, r.uniform(0.25, 0.8) * (1 - k / 22))
    return room(x[:int(SR * 1.1)], 1.1, 2600, 0.30, 603)


def comb_up(secs=1.6):
    """The iron comb is lifted: a long scrape along frozen wool, the teeth sing."""
    r = np.random.default_rng(604)
    n = int(SR * 1.1)
    v = np.arange(n) / SR
    x = np.zeros(int(SR * secs))
    e = np.abs(np.sin(np.pi * np.clip(v / 1.1, 0, 1))) ** 0.8
    put(x, (band(r.normal(size=n), 900, 5200) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * (26 + 30 * v) * v)))) * e * 1.5, 0.02)
    for k in range(18):
        f = 1900 + 95 * k
        put(x, modes([(f, 1.0, 7), (f * 2.03, 0.4, 12)], 0.7, 0.35, 0.05, 605 + k), 0.10 + 0.048 * k, 0.32)
    return inside(x, 1.0, 5200, 0.30, 606)


def comb_down(secs=1.8):
    """It comes down: air, then iron teeth on ice at 0.40."""
    r = np.random.default_rng(607)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.42)
    v = np.arange(n) / SR
    put(x, band(r.normal(size=n), 160, 1500) * (v / 0.42) ** 2.4 * 5.0, 0.0)
    put(x, modes([(48, 1.8, 9), (77, 1.2, 13), (131, 0.7, 20)], 1.0, 1.5, 0.3, 18), 0.40, 1.5)
    for k in range(9):
        put(x, modes([(2300 + 170 * k, 1.0, 16), (4100 + 230 * k, 0.5, 26)], 0.4, 0.8, 0.3, 620 + k), 0.40 + 0.004 * k, 0.40)
    for _ in range(38):
        m = int(SR * r.uniform(0.003, 0.014))
        put(x, band(r.normal(size=m), 1500, 9000) * np.linspace(1, 0, m), 0.41 + 0.9 * r.random() ** 2.2, r.uniform(0.6, 2.4))
    return inside(x, 1.2, 4200, 0.28, 608)


def frost_creep(secs=2.6):
    """Ice grows over glass from the edges, faster and faster."""
    def one(r):
        n = int(SR * secs)
        v = np.arange(n) / SR
        x = band(r.normal(size=n), 2600, 9000) * (v / secs) ** 1.4 * 0.9
        for _ in range(230):
            m = int(SR * r.uniform(0.002, 0.010))
            put(x, band(r.normal(size=m), 1800, 9500) * np.linspace(1, 0, m), r.random() ** 0.55 * (secs - 0.05), r.uniform(0.5, 2.6))
        for k in range(26):
            f = r.uniform(2400, 6200)
            put(x, modes([(f, 1.0, 14), (f * 1.47, 0.5, 20)], 0.35, 0.3, 0.05, int(r.integers(1 << 30))), r.random() ** 0.6 * (secs - 0.4), r.uniform(0.2, 0.7))
        return x * np.clip((secs - v) / 0.35, 0, 1) ** 0.7
    return wide(one, (609, 610))


def _clink(r, force=1.0):
    """A tulip glass touches its saucer."""
    f = r.uniform(2550, 3300)
    return modes([(f, 1.0, 22), (f * 1.62, 0.6, 30), (f * 2.31, 0.35, 42), (f * 0.52, 0.25, 40)], 0.35, force, 0.12, int(r.integers(1 << 30)))


def tray_walk(secs=8.58):
    """Six full glasses on a hanging tray, somebody walks (one step every 0.52 s). A loop."""
    def one(r):
        x = np.zeros(int(SR * secs))
        for k in range(int(round(secs / 0.52))):
            for _ in range(int(r.integers(1, 4))):
                put(x, _clink(r, r.uniform(0.2, 0.7)), 0.02 + 0.52 * k + r.uniform(0, 0.10), r.uniform(0.25, 1.0))
            if r.random() < 0.25:
                put(x, _iron(r, 0.25, 0.4, 2.4), 0.05 + 0.52 * k, 0.25)
        return x
    return loop(wide(one, (611, 612)), 0.26)


def tray_shake(secs=1.6):
    """My hand is not steady: a short rattle of glasses."""
    r = np.random.default_rng(613)
    x = np.zeros(int(SR * secs))
    for k in range(15):
        put(x, _clink(r, 0.6), 0.02 + 0.075 * k + r.uniform(0, 0.02), (1 - k / 17) * r.uniform(0.5, 1.0))
    return inside(x, 0.6, 5600, 0.20, 614)


def glass_six(secs=0.9):
    """The sixth glass is set down on its saucer, 0.02."""
    r = np.random.default_rng(615)
    x = np.zeros(int(SR * secs))
    put(x, _clink(r, 1.0), 0.02), put(x, modes([(410, 1.0, 40), (930, 0.5, 60)], 0.2, 0.7, 0.3, 16), 0.022, 0.7), put(x, _clink(r, 0.4), 0.13, 0.4)
    return inside(x, 0.6, 4600, 0.22, 616)


def _squash(r, secs, force=1.0):
    """Dry snow is pressed: it squeaks and gives."""
    n = int(SR * secs)
    v = np.arange(n) / SR / secs
    g = np.abs(np.sin(np.pi * v)) ** 0.7
    grain = np.interp(np.arange(n), np.arange(0, n + 220, 220), r.random(len(np.arange(0, n + 220, 220))) ** 2)
    return (band(r.normal(size=n), 420, 2600) * 3.0 * grain + band(r.normal(size=n), 90, 380) * 2.4) * g * force + 0.10 * np.sin(2 * np.pi * (620 + 240 * v) * np.arange(n) / SR) * g * grain


def snow_offer(secs=1.0):
    """A big paw full of snow is held out."""
    r = np.random.default_rng(617)
    x = np.zeros(int(SR * secs))
    put(x, _squash(r, 0.55), 0.02)
    return inside(x, 0.5, 3000, 0.16, 618)


def snow_press(secs=1.9):
    """A handful of snow is pressed on a face: hit at 0.02, then it is packed."""
    r = np.random.default_rng(619)
    x = np.zeros(int(SR * secs))
    put(x, modes([(63, 1.6, 14), (118, 1.0, 22), (240, 0.5, 34)], 0.6, 1.3, 0.4, 17), 0.02, 1.3)
    put(x, _squash(r, 0.35, 1.5), 0.02), put(x, _squash(r, 0.8, 0.9), 0.34), put(x, _squash(r, 0.5, 0.6), 1.05)
    return inside(x, 0.6, 1500, 0.20, 621)


def snow_fist(secs=2.0):
    """The paw closes and the snow in it breaks and runs out."""
    r = np.random.default_rng(622)
    x = np.zeros(int(SR * secs))
    put(x, _squash(r, 0.95, 1.2), 0.02)
    for _ in range(60):
        m = int(SR * r.uniform(0.003, 0.010))
        put(x, band(r.normal(size=m), 1400, 6500) * np.linspace(1, 0, m), 0.35 + 1.2 * r.random(), r.uniform(0.2, 0.9))
    return inside(x, 0.6, 3000, 0.18, 623)


def lamp_catch(secs=2.4):
    """A street lamp that was dead: a relay at 0.02, a stutter, then it hums."""
    r = np.random.default_rng(624)
    n = int(SR * secs)
    t = np.arange(n) / SR
    g = np.interp(t, (0, 0.02, 0.05, 0.12, 0.18, 0.26, 0.34, 0.50, secs - 0.5, secs), (0, 0, 1.2, 1.0, 0.25, 0.2, 0.9, 1.0, 0.7, 0))
    hum = sum(a * np.sin(2 * np.pi * f * t + k) for k, (f, a) in enumerate(((100, 1.0), (200, 0.7), (300, 0.5), (500, 0.3), (700, 0.22), (1100, 0.12))))
    x = np.tanh(hum * 1.4) * 0.30 * g + band(r.normal(size=n), 1500, 6000) * 0.5 * g ** 2 * np.exp(-t * 3)
    put(x, modes([(900, 1.0, 50), (2100, 0.8, 60), (150, 1.2, 40)], 0.2, 1.0, 0.5, 18), 0.02, 1.0), put(x, modes([(940, 1.0, 55), (2300, 0.7, 60)], 0.2, 1.0, 0.5, 19), 0.31, 0.7)
    return inside(x, 0.8, 3200, 0.22, 625)


def sign_out(secs=1.8):
    """The tube over the door dies: buzz, a sink in pitch, a relay at 0.26."""
    r = np.random.default_rng(626)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = np.interp(t, (0, 0.10, 0.30, secs), (120, 120, 62, 40))
    g = np.interp(t, (0, 0.02, 0.10, 0.28, 0.9, secs), (0, 1, 0.9, 0.35, 0.05, 0))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.tanh(2.2 * (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.5 * np.sin(5 * ph))) * 0.40 * g + band(r.normal(size=n), 2000, 7000) * 0.4 * g ** 2
    put(x, modes([(70, 1.6, 9), (145, 1.0, 16), (900, 0.7, 50), (2000, 0.4, 60)], 0.9, 1.2, 0.35, 20), 0.26, 1.2)
    return inside(x, 1.0, 2800, 0.30, 627)


def fleece_breath(secs=7.03):
    """Something very large breathes behind a lot of frozen wool. A loop: out 0.4 to 2.2, in 3.6 to 5.2."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        o = np.clip(np.sin(np.pi * np.clip((t - 0.4) / 1.8, 0, 1)), 0, 1) ** 1.2
        i = np.clip(np.sin(np.pi * np.clip((t - 3.6) / 1.6, 0, 1)), 0, 1) ** 1.5
        x = band(r.normal(size=n), 70, 420) * (2.6 * o + 1.4 * i) + band(r.normal(size=n), 500, 1300) * (0.9 * o + 0.8 * i)
        rattle = np.clip(np.sin(2 * np.pi * (17 + 3 * np.sin(t)) * t), 0, 1) ** 3
        return x * (0.75 + 0.5 * rattle * o)
    return loop(wide(one, (628, 629)), 0.3)


KARASET = dict(brass_sway=(brass_sway, 0.60), brass_step=(brass_step, 0.85), comb_up=(comb_up, 0.70), comb_down=(comb_down, 0.90), frost_creep=(frost_creep, 0.75), tray_walk=(tray_walk, 0.60), tray_shake=(tray_shake, 0.65), glass_six=(glass_six, 0.75),
               snow_offer=(snow_offer, 0.65), snow_press=(snow_press, 0.90), snow_fist=(snow_fist, 0.75), lamp_catch=(lamp_catch, 0.75), sign_out=(sign_out, 0.85), fleece_breath=(fleece_breath, 0.60))


# ---------------------------------------------------------------- EP60: a June party on the river, and a tune that never stops
STEP = 0.13                                                     # a sixteenth of the dance; the tune is 128 of them (16.64 s)
FOLE = [(0, 69, 2), (3, 69, 2), (6, 71, 1), (7, 72, 1), (8, 74, 2), (11, 72, 2), (14, 71, 1), (15, 69, 1), (16, 68, 2), (19, 69, 2), (22, 71, 1), (23, 69, 1), (24, 66, 3), (28, 64, 2), (30, 66, 2)]
FOLE += [(32 + a, b, c) for a, b, c in FOLE[:12]] + [(56, 66, 2), (59, 64, 2), (62, 62, 2)]
FOLE += [(64 + a, b, c) for a, b, c in ((0, 74, 3), (4, 76, 1), (5, 74, 1), (6, 72, 2), (8, 71, 3), (12, 72, 1), (13, 71, 1), (14, 69, 2), (16, 68, 1), (17, 69, 1), (18, 71, 1), (19, 72, 2), (22, 71, 2), (24, 69, 5), (30, 68, 1), (31, 69, 1))]
FOLE += [(96 + a, b, c) for a, b, c in ((0, 69, 2), (3, 69, 2), (6, 71, 1), (7, 72, 1), (8, 74, 2), (11, 76, 2), (14, 74, 1), (15, 72, 1), (16, 71, 2), (19, 69, 2), (22, 68, 1), (23, 66, 1), (24, 64, 3), (27, 62, 4))]
CHORD = (62, 62, 64, 62, 62, 62, 64, 62, 67, 67, 64, 62, 62, 62, 64, 62)     # the bass of every bar
HANDS = {62: (57, 60, 66), 64: (56, 59, 62), 67: (59, 62, 67)}  # and what the left hand plays above it


def _reed(m, secs, force=1.0, bright=1.0, seed=1):
    """Two metal tongues that are not quite in tune, on a leather lung."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 440 * 2 ** ((m - 69) / 12)
    x = np.zeros(n)
    for c, g in ((-0.0024, 0.8), (0.0026, 0.8), (0.0, 0.5)):
        ph = r.uniform(0, 6.28)
        for k in range(1, 20):
            hz = f * k * (1 + c)
            if hz > 9000:
                break
            a = k ** -0.80 * (1 + 1.6 * np.exp(-((hz - 1250) / 520) ** 2) + 0.9 * np.exp(-((hz - 2700) / 700) ** 2)) * np.exp(-hz / (4200 * bright))
            x += g * a * np.sin(2 * np.pi * hz * t + ph * k)
    e = np.clip(t / 0.016, 0, 1) * np.clip((secs - t) / 0.030, 0, 1) * (1 + 0.45 * np.exp(-t * 14))
    return x * e * force * 0.10


def _round(x, n):
    """What rings on after the end is heard again at the beginning."""
    y = x[:n].copy()
    q = x[n:2 * n]
    y[: len(q)] += q
    return y


def fole():
    """The accordion alone. A loop of 16.64 s."""
    n = int(round(SR * STEP * 128))
    x, r = np.zeros(2 * n), np.random.default_rng(60)
    for i, (a, m, k) in enumerate(FOLE):
        put(x, _reed(m, STEP * k * 0.94, 1.0 if a % 8 in (0, 3) else 0.80, 1.0, 100 + i), STEP * a, 1.0)
        if a % 16 == 8 or a >= 96:                              # a second voice, a third or a fourth below
            put(x, _reed(m - (4 if (m - 62) % 12 in (0, 4, 7, 9) else 3), STEP * k * 0.92, 0.55, 0.9, 200 + i), STEP * a, 1.0)
    for b, root in enumerate(CHORD):
        for s, notes, g in ((0, (root - 24,), 0.9), (3, (root - 17,), 0.7), (2, HANDS[root], 0.30), (6, HANDS[root], 0.34)):
            for q in notes:
                put(x, _reed(q, STEP * (1.6 if s in (0, 3) else 0.9), g, 0.55, 300 + 9 * b + s), STEP * (8 * b + s), 1.0)
    air = band(r.normal(size=2 * n), 500, 3000) * 0.012 * (0.6 + 0.4 * np.sin(2 * np.pi * np.arange(2 * n) / SR / 2.08))
    air[n:] = 0
    y = _round(x, n) + air[:n]
    k = np.concatenate([y, y])                                  # the room of the night round it, without a seam
    return inside(k, 0.8, 3200, 0.24, 601)[n:]


def forro():
    """The others: a big drum with two voices, a triangle, a guitar, a shaker of small tins. A loop of 16.64 s, in step with fole."""
    n = int(round(SR * STEP * 128))
    x, r = np.zeros(2 * n), np.random.default_rng(61)
    low = lambda g: modes([(64, 1.0, 9), (97, 0.55, 14), (150, 0.20, 24)], 0.5, g, 0.10, 7) * 1.5    # noqa: E731
    stick = lambda g: modes([(410, 0.4, 60), (780, 0.3, 80)], 0.12, g, 0.9, 8)    # noqa: E731
    tri = lambda g, d: modes([(3920, 0.5, d), (6240, 0.55, d * 1.2), (9100, 0.30, d * 1.6), (5130, 0.22, d)], 0.5, g, 0.05, 9)    # noqa: E731
    for b in range(16):
        for s, g in ((0, 1.0), (3, 0.82)) + (((6, 0.35),) if b % 4 == 3 else ()):
            put(x, low(g * r.uniform(0.93, 1.05)), STEP * (8 * b + s) + r.uniform(0, 0.006), 0.95)
        for s, g in ((2, 0.5), (4, 0.35), (6, 0.6), (7, 0.25)):
            put(x, stick(g), STEP * (8 * b + s) + r.uniform(0, 0.008), 0.42)
        for s in range(8):
            o = s % 4 == 2
            put(x, tri((0.30 if o else 0.15) * r.uniform(0.85, 1.1), 7 if o else 60), STEP * (8 * b + s) + r.uniform(0, 0.005), 0.62)
            if s % 2:
                put(x, sum(modes([(f * r.uniform(0.97, 1.03), 0.3, 45) for f in (4700, 5900, 7600)], 0.16, 0.10 * r.uniform(0.6, 1), 0.4, int(r.integers(999))) for _ in range(2)), STEP * (8 * b + s), 0.5)
        root = CHORD[b]
        for s, up in ((2, 0), (3, 1), (6, 0)):                  # nylon strings
            for j, q in enumerate((root - 12, root - 5, root, root + 4, root + (10 if root == 62 else 7))):
                f = 440 * 2 ** ((q - 69) / 12)
                put(x, modes([(f, 0.5, 9), (2 * f, 0.28, 13), (3 * f, 0.16, 18), (4 * f, 0.07, 26)], 0.45, 0.17, 0.02, 40 + j), STEP * (8 * b + s) + 0.009 * (4 - j if up else j), 0.8)
    y = _round(x, n)
    return inside(np.concatenate([y, y]), 0.7, 3600, 0.22, 611)[n:]


def party_feet(secs=8.32):
    """Many bare feet and sandals on boards, two steps and a drag. A loop."""
    def one(r):
        n = int(round(SR * secs))
        x = np.zeros(2 * n)
        for b in range(16):
            for k in range(7):
                at = 0.52 * b + r.normal(0, 0.030) + 0.05
                put(x, modes([(r.uniform(85, 130), 0.8, 30), (r.uniform(200, 320), 0.35, 45)], 0.2, r.uniform(0.3, 0.9), 0.05, int(r.integers(9999))), max(0, at), 0.5)
                m = int(SR * r.uniform(0.10, 0.24))
                put(x, band(r.normal(size=m), 700, 3600) * np.sin(np.pi * np.linspace(0, 1, m)) ** 1.4, max(0, at + r.uniform(0.10, 0.22)), 0.34 * r.uniform(0.3, 1))
        return _round(x, n)
    return wide(one, (620, 621))


def brim_wave(secs=2.4):
    """The edge of a hat moves like a fish: soft, wet, slow."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        e = np.abs(np.sin(np.pi * t / 0.8)) ** 2 * np.clip((secs - t) / 0.4, 0, 1)
        return band(r.normal(size=n), 160, 700) * e * 1.6 + 0.5 * _bubbles(r, secs, 5, 220, 520) * e + band(r.normal(size=n), 900, 2600) * e * 0.18
    return wide(one, (630, 631))


def eye_wet(secs=0.7):
    """Lids that were stuck together come apart: a small wet click, a slip (0.02 and 0.13)."""
    r = np.random.default_rng(632)
    x = np.zeros(int(SR * secs))
    put(x, modes([(1250, 0.5, 60), (2300, 0.4, 85), (640, 0.4, 50)], 0.12, 0.9, 0.5, 633), 0.02)
    put(x, _drop(634, 620, 0.5), 0.05, 0.6)
    put(x, modes([(1500, 0.4, 70), (2700, 0.3, 95)], 0.10, 0.7, 0.4, 635), 0.13)
    m = int(SR * 0.34)
    put(x, band(r.normal(size=m), 500, 2400) * np.sin(np.pi * np.linspace(0, 1, m)) ** 2, 0.10, 0.5)
    return inside(x, 0.4, 3400, 0.18, 636)


def gill_breath(secs=5.0):
    """Two shoes breathe through the mouth of a fish: every 1.25 s the covers open and shut again (first opening at 0.02)."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n)
        for k in range(4):
            at = 0.02 + 1.25 * k
            m = int(SR * 0.62)
            v = np.linspace(0, 1, m)
            put(x, band(r.normal(size=m), 260, 1500) * np.abs(np.sin(np.pi * v)) ** 1.3 * 1.5, at, 1.0)
            put(x, modes([(330, 0.6, 34), (760, 0.4, 55), (1500, 0.2, 70)], 0.2, 0.7, 0.25, 640 + k), at + 0.03, 0.55)
            put(x, modes([(240, 0.8, 30), (610, 0.5, 50)], 0.2, 0.9, 0.35, 650 + k), at + 0.66, 0.75)
            put(x, 0.7 * _bubbles(r, 0.5, 16, 300, 900), at + 0.60, 1.0)
        return x
    return wide(one, (637, 638))


def hat_peel(secs=2.0):
    """It holds on with everything it has, then lets go (pulls from 0.02, gives at 0.40)."""
    r = np.random.default_rng(640)
    n = int(SR * secs)
    t = np.arange(n) / SR
    v = np.clip(t / 0.40, 0, 1)
    ph = 2 * np.pi * np.cumsum(np.interp(t, (0, 0.40, secs), (150, 330, 330))) / SR
    x = np.clip(np.sin(ph), 0, 1) ** 6 * np.where(t < 0.40, v ** 1.5, 0) * 0.55
    x += band(r.normal(size=n), 300, 1900) * np.where(t < 0.40, v ** 2, 0) * 0.9
    pop = np.sin(2 * np.pi * np.cumsum(np.interp(np.arange(int(SR * 0.16)) / SR, (0, 0.03, 0.16), (170, 520, 700))) / SR) * np.exp(-np.arange(int(SR * 0.16)) / SR * 32)
    put(x, pop, 0.40, 1.5)
    for k in range(9):
        put(x, _drop(660 + k, r.uniform(500, 1300), 0.6), 0.46 + 0.13 * k + r.uniform(0, 0.06), 0.42 * r.uniform(0.4, 1))
    m = int(SR * 0.5)
    put(x, band(r.normal(size=m), 350, 2600) * np.exp(-np.arange(m) / SR * 9), 0.41, 1.1)
    return inside(x, 0.5, 3200, 0.18, 641)


def hat_drip(secs=6.23):
    """Water runs out of a hat onto boards. A loop."""
    def one(r):
        n = int(SR * secs)
        x, at = np.zeros(n), 0.02
        while at < secs - 0.3:
            put(x, modes([(r.uniform(380, 700), 0.5, 60), (r.uniform(1100, 1900), 0.4, 90)], 0.1, 0.7, 0.8, int(r.integers(9999))), at, r.uniform(0.3, 1.0))
            at += r.exponential(0.13) + 0.02
        return x
    return loop(wide(one, (642, 643)), 0.2)


def hat_alive(secs=2.6):
    """A muscle as wide as two hands turns over (0.02), then wet slaps, faster (0.42 on)."""
    r = np.random.default_rng(644)
    x = np.zeros(int(SR * secs))
    slap = lambda g, k: modes([(150, 0.9, 26), (290, 0.6, 38), (720, 0.3, 60)], 0.24, g, 0.7, k) + np.pad(band(r.normal(size=int(SR * 0.10)), 700, 4200) * np.exp(-np.arange(int(SR * 0.10)) / SR * 40), (0, int(SR * 0.24) - int(SR * 0.10))) * 0.7 * g    # noqa: E731
    m = int(SR * 0.42)
    put(x, band(r.normal(size=m), 120, 900) * np.sin(np.pi * np.linspace(0, 1, m)) ** 1.4, 0.02, 2.0)
    at = 0.42
    for k in range(9):
        put(x, slap(0.55 + 0.05 * k, 645 + k), at, 1.0)
        at += max(0.13, 0.36 - 0.03 * k)
    return inside(x, 0.4, 3000, 0.16, 655)


def ray_leap(secs=3.0):
    """Two beats of two wet wings (0.02, 0.30), a second of air, and the river takes it (1.02)."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = np.zeros(n)
        for at, g in ((0.02, 1.0), (0.30, 0.8), (0.56, 0.45)):
            m = int(SR * 0.24)
            v = np.linspace(0, 1, m)
            put(x, band(r.normal(size=m), 110, 1100) * np.abs(np.sin(np.pi * v)) ** 1.2, at, 2.2 * g)
            put(x, modes([(170, 0.9, 30), (420, 0.4, 45)], 0.2, g, 0.6, 656), at + 0.02, 0.7)
        m = int(SR * 0.9)
        q = np.arange(m) / SR
        put(x, band(r.normal(size=m), 200, 3800) * np.clip(q / 0.012, 0, 1) * np.exp(-q * 6.5), 1.02, 2.0)
        put(x, np.sin(2 * np.pi * np.cumsum(np.interp(q, (0, 0.10, 0.9), (70, 150, 210))) / SR) * np.exp(-q * 9), 1.04, 1.3)
        put(x, 0.9 * _bubbles(r, 1.4, 22, 240, 1200) * np.interp(np.arange(int(SR * 1.4)) / SR, (0, 0.1, 1.4), (0, 1, 0)), 1.16)
        for k in range(10):
            put(x, _drop(int(r.integers(9999)), r.uniform(600, 1500), 0.6), 1.35 + r.exponential(0.35), 0.30)
        return x
    return wide(one, (657, 658))


def hole_blow(secs=2.2):
    """It opens (0.02) and breathes out, short and strong, the way big things do that live under water; then in, quickly (0.62)."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        e = np.clip((t - 0.06) / 0.03, 0, 1) * np.where(t < 0.52, 1, np.exp(-np.clip(t - 0.52, 0, None) * 18)) * np.interp(t, (0, 0.06, 0.20, 0.52, secs), (0, 1, 0.8, 0.45, 0))
        x = band(r.normal(size=n), 260, 5200) * e * 1.6 + band(r.normal(size=n), 90, 330) * e * 1.4
        i = np.abs(np.sin(np.pi * np.clip((t - 0.62) / 0.42, 0, 1))) ** 1.2
        x += band(r.normal(size=n), 600, 2600) * i * 0.75
        put(x, modes([(420, 0.8, 40), (900, 0.5, 60)], 0.15, 1.0, 0.5, 660), 0.02, 0.9)
        return x + 0.25 * _bubbles(r, secs, 14, 500, 1500) * e
    return wide(one, (661, 662))


def hole_shut(secs=0.6):
    """And closes: one soft wet lip (0.02)."""
    x = np.zeros(int(SR * secs))
    put(x, modes([(260, 1.0, 34), (560, 0.6, 50), (1200, 0.25, 70)], 0.2, 1.0, 0.45, 663), 0.02)
    put(x, _drop(664, 480, 0.3), 0.05, 0.5)
    return inside(x, 0.4, 2800, 0.16, 665)


def pier_step(secs=3.0):
    """A heel leaves the last board (0.02). The river closes over him almost without a sound (0.62)."""
    def one(r):
        x = np.zeros(int(SR * secs))
        put(x, modes([(120, 0.9, 24), (260, 0.4, 40)], 0.25, 0.9, 0.12, 666), 0.02, 0.9)
        m = int(SR * 1.1)
        q = np.arange(m) / SR
        put(x, np.sin(2 * np.pi * np.cumsum(np.interp(q, (0, 0.16, 1.1), (62, 118, 190))) / SR) * np.exp(-q * 5.5) * np.clip(q / 0.02, 0, 1), 0.62, 1.7)
        put(x, band(r.normal(size=m), 160, 1100) * np.clip(q / 0.05, 0, 1) * np.exp(-q * 4.5), 0.62, 0.95)
        put(x, 0.7 * _bubbles(r, 1.5, 13, 200, 760) * np.linspace(1, 0, int(SR * 1.5)), 0.86)
        return x
    return wide(one, (667, 668))


def dorso_roll(secs=2.8):
    """A long smooth back comes up, breathes once (0.55) and slides under again."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = band(r.normal(size=n), 220, 1300) * np.interp(t, (0, 0.35, 0.9, 1.7, secs), (0, 0.9, 0.35, 0.75, 0)) * 0.9
        e = np.clip((t - 0.55) / 0.03, 0, 1) * np.exp(-np.clip(t - 0.62, 0, None) * 8)
        x += band(r.normal(size=n), 350, 4600) * e * 1.5 + band(r.normal(size=n), 90, 320) * e
        return x + 0.5 * _bubbles(r, secs, 10, 260, 900) * np.interp(t, (0, 1.3, 1.9, secs), (0, 0.2, 1, 0))
    return wide(one, (669, 670))


def box_run(secs=2.2):
    """An old man runs down a pier with an accordion on his back: sandals on boards, and the box knocks and sighs on every step."""
    def one(r):
        x = np.zeros(int(SR * secs))
        for k in range(8):
            at = 0.03 + 0.241 * k
            if at > 1.5:
                break
            g = 1.0 if at < 1.15 else 0.6
            put(x, modes([(105, 1.0, 26), (230, 0.6, 38), (510, 0.25, 60)], 0.22, g, 0.35, 671 + k), at)
            put(x, modes([(330, 0.4, 40), (870, 0.3, 65)], 0.14, 0.6 * g, 0.4, 680 + k), at + 0.07, 0.6)
            put(x, sum(_reed(q, 0.16, 0.35, 0.5, 690 + k) for q in (57, 60, 63)), at + 0.08, 0.35 * g)
        return x
    return wide(one, (672, 673))


BOTOSET = dict(fole=(fole, 0.75), forro=(forro, 0.80), party_feet=(party_feet, 0.70), brim_wave=(brim_wave, 0.60), eye_wet=(eye_wet, 0.70), gill_breath=(gill_breath, 0.70), hat_peel=(hat_peel, 0.85), hat_drip=(hat_drip, 0.55),
               hat_alive=(hat_alive, 0.80), ray_leap=(ray_leap, 0.90), hole_blow=(hole_blow, 0.85), hole_shut=(hole_shut, 0.60), pier_step=(pier_step, 0.80), dorso_roll=(dorso_roll, 0.75), box_run=(box_run, 0.75))


# ---------------------------------------------------------------- EP61: the early one
PLOW_TURN = 116.66 / 61                                          # one turn of the light on the roof


def _plow(r, n, near=1.0):
    """The big diesel and the blade that scrapes over ice."""
    t = np.arange(n) / SR
    e = _diesel(r, n, 17.0, 1)
    rub = 0.55 + 0.45 * np.interp(t, np.arange(int(n / SR) * 4 + 6) / 4, r.uniform(0, 1, int(n / SR) * 4 + 6))
    x = 1.1 * band(e, 40, 240) + 0.34 * near * band(e, 240, 1500) + 0.30 * near * band(r.normal(size=n), 420, 2600) * rub ** 2
    return x + 0.10 * near * band(r.normal(size=n), 2600, 7200) * rub ** 4


def plow_far(secs=10.4):
    return wide(lambda r: loop(band(_plow(r, int(SR * secs), 0.35), 45, 620), 0.37), (6101, 6102))


def plow_pass(secs=4.2):
    """It comes along the road and throws up a wave of snow."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    g = np.interp(t, (0, 1.2, 2.9, 3.6, secs), (0.10, 0.26, 0.95, 1.0, 0.45)) ** 1.3
    def one(r):
        return _plow(r, n) * g + 0.55 * band(r.normal(size=n), 500, 5200) * np.interp(t, (0, 1.9, 3.1, 3.5, secs), (0, 0.05, 0.75, 1.0, 0.25)) ** 2
    return wide(one, (6103, 6104))


def plow_stop(secs=2.4):
    """It stands in front of the house, shakes, and is switched off (1.05)."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    def one(r):
        x = _plow(r, n, 0.5) * np.interp(t, (0, 0.10, 0.85, 1.05, 1.22, secs), (0.0, 0.75, 0.9, 0.8, 0.0, 0.0))
        for k, (at, g) in enumerate(((1.10, 1.0), (1.21, 0.75), (1.36, 0.5))):
            put(x, modes([(58, 1.0, 16), (97, 0.7, 20), (188, 0.3, 30)], 0.4, 1.0, 0.1, 6110 + k), at, 1.5 * g)
        put(x, band(r.normal(size=int(SR * 0.5)), 1500, 6500) * np.exp(-np.arange(int(SR * 0.5)) / SR * 9), 1.52, 0.30)      # the air brake
        return band(x, 40, 2400)
    return wide(one, (6105, 6106))


def _stomp(seed, force=1.0):
    """A heavy winter boot on a mat on boards, and the snow that jumps off it."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * 0.62))
    put(x, modes([(66, 1.0, 15), (112, 0.95, 19), (203, 0.6, 27), (371, 0.30, 38), (690, 0.12, 60)], 0.5, 1.0, 0.30, seed), 0.0, 1.0)
    n = int(SR * 0.16)
    put(x, band(r.normal(size=n), 160, 1500) * np.exp(-np.arange(n) / SR * 42), 0.0, 3.2)
    for _ in range(26):
        m = int(SR * r.uniform(0.003, 0.012))
        put(x, band(r.normal(size=m + 60), 900, 6000)[:m] * np.linspace(1, 0, m) ** 2, r.uniform(0.02, 0.30) ** 1.2, r.uniform(0.3, 1.2))
    return force * x


def stomp_two(secs=1.5):
    x = np.zeros(int(SR * secs))
    put(x, _stomp(6121), 0.02), put(x, _stomp(6122, 0.92), 0.34)
    return inside(x, secs, 2600, 0.24, 6123)


def stomp_far(secs=1.5):
    """The same through a closed door."""
    y = stomp_two(secs)
    return np.stack([band(y[:, k], 40, 620) for k in (0, 1)], 1)


def boots_in(secs=2.4):
    """In over the sill: one boot on the mat (0.42), the other (1.02), crumbs of snow."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(6124)
    put(x, _stomp(6125, 0.8), 0.42), put(x, _stomp(6126, 0.75), 1.02)
    for at in (0.55, 1.16):
        for _ in range(22):
            m = int(SR * r.uniform(0.004, 0.014))
            put(x, band(r.normal(size=m + 60), 700, 4200)[:m] * np.linspace(1, 0, m) ** 2, at + r.exponential(0.16), r.uniform(0.3, 1.4))
    return inside(x, secs, 3000, 0.22, 6127)


def tv_low(secs=12.4):
    """A quiet film about animals, two rooms away in your head: strings, wind, a man who murmurs."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r0 = np.random.default_rng(6130)
    e, at = np.zeros(n), 0.5
    while at < secs - 0.6:                                      # syllables, with pauses for breath
        for _ in range(int(r0.integers(6, 13))):
            m = int(SR * r0.uniform(0.10, 0.20))
            put(e, np.sin(np.pi * np.linspace(0, 1, m)) ** 0.8, at, r0.uniform(0.5, 1.0))
            at += r0.uniform(0.13, 0.20)
        at += r0.uniform(0.7, 1.7)
    f = 104 * (1 + 0.07 * np.sin(2 * np.pi * 0.31 * t) + 0.04 * np.sin(2 * np.pi * 1.7 * t))
    ph = np.cumsum(f) / SR
    buzz = 2 * (ph % 1) - 1
    man = band(buzz, 180, 560) * e
    def one(r):
        p = sum(g * np.sin(2 * np.pi * q * t * (1 + 0.0006 * r.normal()) + r.uniform(0, 6)) * (0.6 + 0.4 * np.sin(2 * np.pi * t / secs * k + r.uniform(0, 6))) for q, g, k in ((196, 0.5, 1), (246.9, 0.4, 2), (293.7, 0.4, 1), (392, 0.18, 3)))
        return loop(0.16 * p + 0.55 * man + 0.30 * band(r.normal(size=n), 240, 1100) * (0.5 + 0.5 * np.sin(2 * np.pi * t / secs * 2 + 1)) ** 2, 0.37)
    return wide(one, (6131, 6132))


def house_snow(secs=14.4):
    """A wooden house in deep snow: hardly anything. The fridge, a beam that settles."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    def one(r):
        x = 0.8 * band(r.normal(size=n), 45, 210) + 0.05 * band(r.normal(size=n), 400, 1800) + 0.050 * np.sin(2 * np.pi * 50 * t) + 0.030 * np.sin(2 * np.pi * 100 * t + 1) + 0.012 * np.sin(2 * np.pi * 150 * t)
        for _ in range(3):
            put(x, _wood(r, 1.0, r.uniform(0.6, 1.0), 0.25), r.uniform(0.8, secs - 1.2), 0.10 * r.uniform(0.4, 1.0))
        return loop(x, 0.37)
    return wide(one, (6133, 6134))


def cushion(secs=2.0):
    """Somebody heavy sits down, and nobody is there: cloth, a tired spring, the frame takes the weight."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(6140)
    x = 2.4 * band(r.normal(size=n), 220, 1500) * np.interp(t, (0, 0.10, 0.45, 0.9, secs), (0, 0.55, 0.80, 0.10, 0)) ** 1.4
    put(x, _creak(r, 0.75, 128), 0.12, 0.55)
    put(x, modes([(61, 1.0, 9), (94, 0.6, 12), (171, 0.3, 20)], 0.8, 1.0, 0.0, 6141), 0.42, 1.3)
    f = 212 - 60 * np.clip((t - 0.3) / 0.8, 0, 1)
    x += 0.16 * np.sin(2 * np.pi * np.cumsum(f) / SR + 1.6 * np.sin(2 * np.pi * 9 * t)) * np.interp(t, (0, 0.30, 0.42, 1.0, secs), (0, 0, 1, 0, 0))
    return inside(x, secs, 2600, 0.18, 6142)


def cold_door(secs=3.0):
    """The latch (0.02), the rubber lets go (0.13), the hinge, and the cold comes in."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(6150)
    x = np.zeros(n)
    put(x, modes([(1180, 1.0, 44), (2260, 0.7, 60), (3710, 0.3, 80), (410, 0.5, 40)], 0.25, 0.8, 0.5, 6151), 0.02)
    m = int(SR * 0.22)
    put(x, band(r.normal(size=m), 140, 900) * np.sin(np.pi * np.linspace(0, 1, m)) ** 0.7, 0.10, 3.0)
    put(x, _creak(r, 0.85, 236), 0.26, 0.42)
    y = inside(x, secs, 3200, 0.20, 6152)
    air = np.interp(t, (0, 0.22, 0.75, 1.5, secs), (0, 0, 1.0, 0.62, 0.42))
    return y + np.stack([0.95 * air * band(np.random.default_rng(q).normal(size=n), 150, 1700) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.7 * t + q)) for q in (1, 2)], 1)


def tv_off(secs=1.3):
    """A click, the picture falls together, a crackle on the glass."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(6160)
    x = np.zeros(n)
    put(x, modes([(640, 1.0, 60), (1490, 0.8, 80), (2950, 0.5, 110)], 0.2, 1.0, 0.6, 6161), 0.02)
    f = 180 + 2600 * np.exp(-np.clip(t - 0.04, 0, 9) * 8.5)
    x += 0.42 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-np.clip(t - 0.04, 0, 9) * 6.0) * (t > 0.04)
    for _ in range(40):
        put(x, band(r.normal(size=260), 2500, 9000) * np.linspace(1, 0, 260), 0.08 + r.exponential(0.16), 0.5 * r.random())
    return inside(x, secs, 4200, 0.16, 6162)


def beacon(secs=5 * PLOW_TURN):
    """The orange light goes over the ceiling twice a turn: air more than sound. Loudest at 0, 0.96, 1.91 …"""
    n = int(SR * secs)
    t = np.arange(n) / SR
    g = np.cos(2 * np.pi * t / PLOW_TURN) ** 2
    return wide(lambda r: g ** 3 * (band(r.normal(size=n), 90, 420) * 1.5 + 0.10 * np.sin(2 * np.pi * 82.4 * t) + 0.07 * np.sin(2 * np.pi * 123.5 * t + r.uniform(0, 6))), (6170, 6171))


VARDESET = dict(plow_far=(plow_far, 0.55), plow_pass=(plow_pass, 0.85), plow_stop=(plow_stop, 0.75), stomp_two=(stomp_two, 0.85), stomp_far=(stomp_far, 0.75), boots_in=(boots_in, 0.75), tv_low=(tv_low, 0.45),
                house_snow=(house_snow, 0.40), cushion=(cushion, 0.75), cold_door=(cold_door, 0.75), tv_off=(tv_off, 0.70), beacon=(beacon, 0.50))


# ------------------------------------------------------------------- EP62: the coin under the pillow (Naples)
def _pluck(m, secs=2.6, force=1.0, seed=1, soft=0.5):
    """A pair of thin steel strings, nearly in tune, plucked with a bit of horn: a mandolin."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    out = np.zeros(n)
    for c in (-2.6, 2.6):
        d = SR / (440 * 2 ** ((m - 69 + c / 100) / 12))
        k = int(d)
        q = d - k
        x = np.zeros(n)
        x[:k] = r.uniform(-1, 1, k)
        x[:k] = lfilter([1 - soft], [1, -soft], x[:k])
        p = max(2, int(k * 0.17))
        x[p:k + p] -= x[:k] * 0.9                               # plucked near the bridge
        a = np.zeros(k + 2)
        g = 0.9962 if m > 60 else 0.9978
        a[0], a[k], a[k + 1] = 1.0, -g * (1 - q), -g * q
        out += lfilter([1.0], a, x)
    out = out / np.abs(out).max()
    body = band(out, 280, 900) * 0.5
    return force * (out + body) * np.clip(np.arange(n) / (0.0008 * SR), 0, 1)


BASSOTUNE = ((0, 74, 4), (2, 69, 3), (3, 77, 4), (4, 76, 1), (5, 74, 2), (6, 73, 4), (8, 76, 3), (9, 69, 4), (10, 70, 1), (11, 69, 2), (12, 67, 4), (13, 70, 3), (14, 74, 1), (15, 77, 4), (16, 76, 3), (17, 74, 2),
             (18, 73, 4), (19, 70, 2), (20, 67, 1), (21, 69, 4), (23, 69, 3),
             (0, 50, 3), (6, 45, 4), (12, 43, 3), (18, 45, 4), (3, 57, 2), (9, 57, 1), (15, 58, 2), (21, 57, 1),
             (0, 65, 0), (6, 64, 0), (12, 62, 0), (15, 74, 0), (18, 64, 0))


def _mando(left, secs=9.6, beat=0.30, slow=0.0):
    """The same small tune every time; whoever is gone takes his notes with him. left: how many are still there (5 .. 1)."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(620)
    for k, (b, m, who) in enumerate(BASSOTUNE):
        if who < 5 - left:
            continue
        at = 0.03 + b * beat * (1 + slow * b / 24) + r.uniform(-0.008, 0.008)
        if at < secs - 0.4:
            put(x, _pluck(m, 2.8, (0.95 if m > 60 else 0.70) * r.uniform(0.82, 1.0), 700 + k), at)
    return inside(x, 0.9, 3400, 0.40, 621)


def _buckle(r, force=1.0):
    """A small wet shoe on a tile, and a silver buckle that answers."""
    x = np.zeros(int(SR * 0.34))
    q = r.uniform(0.95, 1.06)
    n = int(SR * 0.05)
    put(x, band(r.normal(size=n), 500, 3600) * np.exp(-np.arange(n) / SR * 95), 0.0, 1.7 * force)
    put(x, modes([(265 * q, 1.0, 60), (610 * q, 0.5, 80)], 0.16, 0.8 * force, 0.2, int(r.integers(1 << 30))), 0.0)
    for at, g in ((0.036, 1.0), (0.060, 0.45), (0.079, 0.22)):
        put(x, modes([(4180 * q, 1.0, 46), (6120 * q, 0.75, 60), (7850 * q, 0.4, 82), (2660 * q, 0.35, 55)], 0.20, 0.62 * force * g, 0.08, int(r.integers(1 << 30))), at)
    return x


def buckle_walk(secs=3.25):
    """Ten small steps, one every 0.325 s from 0.02. Runs round."""
    def one(r):
        x = np.zeros(int(SR * (secs + 0.5)))
        for k in range(10):
            put(x, _buckle(np.random.default_rng(6200 + k), 1.0 if k % 2 == 0 else 0.82), 0.02 + k * 0.325)
        x += 0.10 * _slosh(len(x), r, 300, 1500, 3.0) * 0.35
        return x
    return _round(inside(one(np.random.default_rng(1)), 0.55, 4200, 0.42, 622), int(SR * secs))


def buckle_hall(secs=4.6):
    """The same, two rooms away, coming nearer; the wall takes the edges off."""
    x = np.zeros(int(SR * secs))
    for k in range(9):
        put(x, _buckle(np.random.default_rng(6230 + k), 0.40 + 0.075 * k), 0.10 + k * 0.42)
    y = lfilter([0.22], [1, -0.78], x) + 0.30 * x
    return inside(y, 1.5, 2100, 0.75, 623)


def well_breath(secs=9.03):
    """Nine metres of stone breathe in and out, and far down it drips. A loop."""
    n = int(SR * (secs + 1.0))
    t = np.arange(n) / SR

    def one(r):
        e = np.abs(np.sin(np.pi * t / 2.0075)) ** 1.7
        x = band(r.normal(size=n), 130, 520) * e * 2.0 + band(r.normal(size=n), 60, 170) * (0.5 + 0.5 * e) * 2.6
        at = 0.6
        while at < secs - 0.4:
            put(x, _drop(int(r.integers(1 << 30)), r.uniform(520, 1150)), at, r.uniform(0.25, 0.75))
            at += r.uniform(0.7, 1.9)
        return x
    return loop(shaft(one(np.random.default_rng(5)), 0.80, 2.4, 1900, 624), 1.0)


def hatch_shut(secs=1.9):
    """A wooden leaf swings to (creak), knocks shut at 0.80, the bolt goes over at 1.12."""
    r = np.random.default_rng(6250)
    x = np.zeros(int(SR * secs))
    put(x, _creak(r, 0.66, 330), 0.04, 0.55)
    put(x, _wood(r, 1.5, 0.75), 0.80), put(x, _wood(r, 0.7, 1.05), 0.835)
    n = int(SR * 0.13)
    put(x, band(r.normal(size=n), 900, 4200) * np.sin(np.pi * np.linspace(0, 1, n)), 1.12, 0.8)
    put(x, _iron(r, 0.7, 0.5, 1.9), 1.25)
    return inside(x, 0.6, 3400, 0.35, 625)


def hatch_open(secs=2.6):
    """The bolt slides by itself (0.02), both leaves come open slowly and stop against the wall at 1.25; behind them the shaft."""
    r = np.random.default_rng(6260)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.16)
    put(x, band(r.normal(size=n), 900, 4200) * np.sin(np.pi * np.linspace(0, 1, n)), 0.02, 0.9)
    put(x, _iron(r, 0.8, 0.5, 1.8), 0.17)
    put(x, _creak(r, 0.95, 250), 0.22, 0.8), put(x, _creak(r, 0.90, 300), 0.30, 0.55)
    put(x, _wood(r, 0.8, 0.8), 1.25), put(x, _wood(r, 0.6, 0.9), 1.33)
    m = int(SR * 2.2)
    put(x, band(r.normal(size=m), 110, 480) * np.sin(np.pi * np.linspace(0, 1, m)) ** 1.2, 0.25, 1.6)
    return shaft(x, 0.45, 1.8, 2200, 626)


def climb_well(secs=2.6):
    """Hands and small shoes in the holes of the shaft, coming up: one every 0.45 s from 0.02; grit falls into the water."""
    r = np.random.default_rng(6270)
    x = np.zeros(int(SR * secs))
    for k in range(5):
        at = 0.02 + 0.45 * k
        put(x, _buckle(np.random.default_rng(6271 + k), 1.0), at)
        n = int(SR * 0.22)
        put(x, band(r.normal(size=n), 700, 3000) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2, at + 0.17, 0.7)
        put(x, _drop(6280 + k, r.uniform(700, 1100)), min(secs - 0.3, at + 0.62), 0.6)
    return shaft(x, 0.70, 2.0, 2300, 627)


def kibble(secs=1.6):
    """Dry dog food shifts in a china bowl."""
    r = np.random.default_rng(6290)
    x = np.zeros(int(SR * secs))
    for _ in range(64):
        at = 0.03 + 1.05 * r.beta(1.3, 2.6)
        f = r.uniform(900, 2100)
        put(x, modes([(f, 1.0, 95), (f * 1.8, 0.5, 130)], 0.07, r.uniform(0.2, 0.9), 0.5, int(r.integers(1 << 30))), at)
    for at in (0.10, 0.31, 0.52):
        put(x, modes([(1460, 1.0, 26), (3300, 0.4, 40)], 0.25, 0.30, 0.05, int(r.integers(1 << 30))), at)
    return inside(x, 0.35, 4200, 0.25, 628)


def _coin(r, force=1.0, damp=1.0):
    q = r.uniform(0.985, 1.015)
    return modes([(5230 * q, 1.0, 13 * damp), (7940 * q, 0.62, 17 * damp), (11300 * q, 0.35, 24 * damp), (2890 * q, 0.22, 20 * damp)], 0.9, force, 0.10, int(r.integers(1 << 30)))


def coin_wood(secs=1.1):
    """A gold coin is laid on a night table, against another one: click at 0.02, ring."""
    r = np.random.default_rng(6300)
    x = np.zeros(int(SR * secs))
    put(x, _wood(r, 0.55, 1.5), 0.02), put(x, _coin(r, 0.8, 1.6), 0.02), put(x, _coin(r, 0.45, 1.2), 0.075)
    return inside(x, 0.45, 5200, 0.30, 629)


def coin_pile(secs=1.2):
    """And one more on top of them."""
    r = np.random.default_rng(6310)
    x = np.zeros(int(SR * secs))
    for at, g in ((0.02, 0.9), (0.058, 0.5), (0.10, 0.28)):
        put(x, _coin(r, g, 0.95), at)
    put(x, _wood(r, 0.30, 1.5), 0.025)
    return inside(x, 0.45, 5200, 0.30, 630)


def coin_tiles(secs=2.6):
    """It falls on glazed tiles at 0.02, once more at 0.26, spins on its edge faster and faster, and is still at 0.90."""
    r = np.random.default_rng(6320)
    x = np.zeros(int(SR * secs))
    put(x, _coin(r, 1.0, 0.7), 0.02), put(x, modes([(1750, 1.0, 60), (3100, 0.6, 80)], 0.2, 0.7, 0.4, 3), 0.02)
    put(x, _coin(r, 0.7, 0.8), 0.26)
    at, d = 0.34, 0.052
    while at < 0.90:
        u = (at - 0.34) / 0.56
        put(x, _coin(r, 0.34 * (1 - 0.45 * u), 3.2 + 3 * u), at)
        put(x, modes([(1700, 1.0, 90)], 0.06, 0.16, 0.3, int(r.integers(1 << 30))), at)
        d *= 0.93
        at += max(0.013, d)
    return inside(x, 1.1, 5000, 0.42, 631)


def hand_gone(secs=1.6):
    """Something is no longer there: the air closes over the place at 0.30."""
    r = np.random.default_rng(6330)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.where(t < 0.30, (t / 0.30) ** 3.0, np.exp(-(t - 0.30) * 26))
    x = band(r.normal(size=n), 260, 2600) * e * 1.4 + 1.5 * np.sin(2 * np.pi * (62 + 60 * np.exp(-t * 7)) * t) * np.where(t < 0.30, 0, np.exp(-(t - 0.30) * 9))
    return inside(x, 0.8, 2600, 0.35, 632)


def vico_day(secs=14.03):
    """An open window over an alley: pigeons, a scooter two streets away, somebody's plates, a church far off. A loop."""
    n = int(SR * (secs + 1.0))
    t = np.arange(n) / SR

    def one(r):
        x = band(r.normal(size=n), 90, 700) * 0.55 * (0.8 + 0.2 * np.sin(2 * np.pi * t / 7.5 + 6 * r.random()))
        for at in (1.2, 5.9, 10.1):                             # a pigeon
            for k in range(4):
                m = int(SR * 0.30)
                u = np.arange(m) / SR
                f = 330 + 55 * np.sin(np.pi * u / 0.30)
                put(x, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u / 0.30) ** 1.5 * (1 + 0.6 * np.sin(2 * np.pi * 23 * u)), at + 0.38 * k + r.uniform(0, 0.03), 0.36 * r.uniform(0.5, 1))
        m = int(SR * 5.0)                                       # the scooter
        u = np.arange(m) / SR
        f = np.interp(u, (0, 1.6, 1.9, 5.0), (70, 118, 84, 128))
        ph = np.cumsum(f) / SR
        put(x, band(np.sign(np.sin(2 * np.pi * ph)) * 0.5 + 0.3 * np.sin(4 * np.pi * ph), 110, 900) * np.sin(np.pi * u / 5.0) ** 2, 7.6, 0.55)
        for at in (3.7, 3.95, 11.9):
            put(x, modes([(2100 * r.uniform(0.9, 1.1), 1.0, 30), (4300, 0.5, 44)], 0.3, 0.30, 0.1, int(r.integers(1 << 30))), at)
        return x
    y = np.stack([one(np.random.default_rng(q)) for q in (31, 32)], 1)
    b = np.zeros(n)
    for at in (4.9, 6.7):
        put(b, modes([(392, 1.0, 1.3), (784, 0.5, 2.0), (1010, 0.35, 2.6), (1960, 0.12, 4.0)], 3.4, 0.5, 0.0, 9), at)
    return loop(y + 0.55 * room(b, secs + 1.0, 900, 0.8, 633)[:n], 1.0)


def dog_home(secs=5.2):
    """A small dog, happy: panting, and its tail against a chair, and the tag on its collar. A loop."""
    r = np.random.default_rng(6350)
    n = int(SR * (secs + 0.4))
    x = np.zeros(n)
    for k in range(int(secs / 0.26)):
        m = int(SR * 0.19)
        e = np.sin(np.pi * np.linspace(0, 1, m)) ** 1.4
        put(x, band(r.normal(size=m), 700 if k % 2 else 450, 3600 if k % 2 else 2300) * e, 0.26 * k, r.uniform(0.6, 0.9))
    for k in range(int(secs / 0.385)):
        put(x, modes([(150, 1.0, 45), (320, 0.6, 60)], 0.14, 0.9 * r.uniform(0.6, 1), 0.3, int(r.integers(1 << 30))), 0.10 + 0.385 * k)
        if r.random() < 0.5:
            put(x, modes([(3900, 1.0, 40), (5700, 0.6, 52)], 0.12, 0.25, 0.05, int(r.integers(1 << 30))), 0.16 + 0.385 * k)
    return _round(inside(x, 0.45, 3800, 0.30, 634), int(SR * secs))


def lead_swing(secs=3.4):
    """A dog's lead on a nail swings and slows down: clip and tag."""
    r = np.random.default_rng(6360)
    x = np.zeros(int(SR * secs))
    for k in range(5):
        at, g = 0.05 + 0.675 * k, 0.72 ** k
        put(x, modes([(2950, 1.0, 26), (4700, 0.7, 34), (6900, 0.35, 48)], 0.4, 0.8 * g, 0.15, int(r.integers(1 << 30))), at)
        put(x, _creak(r, 0.10, 620), at + 0.22, 0.20 * g)
    return inside(x, 0.7, 4200, 0.40, 635)


def slip_linen(secs=2.0):
    """A small hand goes under a pillow with a coin (0.05 to 0.85) and comes back without it."""
    r = np.random.default_rng(6370)
    x = np.zeros(int(SR * secs))
    for at, d, g in ((0.05, 0.80, 1.0), (1.05, 0.70, 0.7)):
        n = int(SR * d)
        put(x, _slosh(n, r, 900, 5200, 14) * np.sin(np.pi * np.linspace(0, 1, n)) ** 0.8, at, g)
    put(x, _coin(r, 0.22, 5.0), 0.90)
    return inside(x, 0.35, 5000, 0.20, 636)


BASSOSET = dict(mando5=(lambda: _mando(5), 0.70), mando4=(lambda: _mando(4), 0.70), mando3=(lambda: _mando(3), 0.70), mando2=(lambda: _mando(2), 0.70), mando1=(lambda: _mando(1, 11.0, 0.33, 0.15), 0.70),
                buckle_walk=(buckle_walk, 0.80), buckle_hall=(buckle_hall, 0.75), well_breath=(well_breath, 0.60), hatch_shut=(hatch_shut, 0.85), hatch_open=(hatch_open, 0.80), climb_well=(climb_well, 0.80), kibble=(kibble, 0.70),
                coin_wood=(coin_wood, 0.80), coin_pile=(coin_pile, 0.80), coin_tiles=(coin_tiles, 0.80), hand_gone=(hand_gone, 0.80), vico_day=(vico_day, 0.50), dog_home=(dog_home, 0.55), lead_swing=(lead_swing, 0.70),
                slip_linen=(slip_linen, 0.65))


# ---------------------------------------------------------------- EP63: the man on the pass who wants to wrestle
PI = np.pi


def _gust(r, n, lo=0.25):
    """How hard the wind blows, over n samples: it comes, stands, goes."""
    m = max(4, int(n / SR / 1.6) + 3)
    return np.interp(np.arange(n) / SR, np.arange(m) * 1.6, r.uniform(lo, 1.0, m))


def pass_night(secs=14.03):
    """A mountain pass in autumn: dry silver grass that hisses in long gusts, one late cricket, no water anywhere."""
    def one(r):
        n = int(SR * (secs + 2))
        g = _gust(r, n)
        x = 0.62 * band(r.normal(size=n), 90, 420) * g + 0.85 * band(r.normal(size=n), 2100, 7600) * g ** 2.2 + 0.30 * band(r.normal(size=n), 700, 1900) * g ** 1.5
        return x + 0.018 * _chirr(r, secs + 2, 4150, 17, 0.40)
    return loop(wide(one, (6301, 6302)), 2.0)


def pass_day(secs=14.03):
    """The same grass in the morning, softer, with two small birds that answer each other."""
    def one(r):
        n = int(SR * (secs + 2))
        g = _gust(r, n, 0.15)
        return 0.40 * band(r.normal(size=n), 110, 480) * g + 0.42 * band(r.normal(size=n), 2300, 7200) * g ** 2
    x = wide(one, (6305, 6306))
    r = np.random.default_rng(6307)
    for k, (at, side) in enumerate(((1.1, 0), (2.4, 1), (5.2, 0), (6.6, 1), (7.3, 1), (10.4, 0), (11.7, 1), (13.0, 0))):
        for i in range(3 + k % 2):
            m = int(SR * 0.11)
            u = np.linspace(0, 1, m)
            f = (3300 + 420 * side) * (1 + 0.16 * np.abs(np.sin(PI * u))) * r.uniform(0.98, 1.02)
            y = np.sin(2 * PI * np.cumsum(f) / SR) * np.abs(np.sin(PI * u)) ** 1.4
            put(x[:, side], y, at + 0.17 * i, 0.10)
            put(x[:, 1 - side], y, at + 0.17 * i + 0.012, 0.035)
    return loop(x, 2.0)


def _air_door(r, secs=1.1):
    """A valve lets go, two leaves fold, rubber meets rubber."""
    n = int(SR * secs)
    v = np.arange(n) / SR
    x = 1.7 * band(r.normal(size=n), 1500, 8200) * (np.exp(-v * 7) + 0.25 * np.clip(1 - np.abs(v - 0.45) / 0.35, 0, 1)) * np.minimum(1, v / 0.004)
    put(x, modes([(96, 1.0, 20), (210, 0.7, 28), (430, 0.35, 36)], 0.35, 0.85, 0.30, 6311), 0.72)
    put(x, modes([(180, 0.7, 30), (520, 0.3, 45)], 0.25, 0.40, 0.25, 6312), 0.80)
    return x


def bus_in(secs=3.6):
    """A country bus rolls in: engine down, brakes (until 1.36), air, doors from 1.45 on."""
    r = np.random.default_rng(6313)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = _diesel(r, n, 11.5, 1)
    x = 1.1 * band(e, 40, 230) * np.interp(t, (0, 1.1, 1.5, secs), (1.0, 0.8, 0.5, 0.5)) + 0.30 * band(e, 230, 1300) * np.interp(t, (0, 1.1, 1.5, secs), (0.9, 0.7, 0.3, 0.3))
    x += 0.9 * band(r.normal(size=n), 300, 2400) * np.clip(1 - t / 1.36, 0, 1) ** 1.2                      # tyres
    q = np.clip((t - 0.30) / 0.35, 0, 1) * np.clip((1.38 - t) / 0.10, 0, 1)
    f = 2050 - 260 * np.clip(t / 1.36, 0, 1) + 18 * np.sin(2 * PI * 23 * t)
    x += 0.085 * q * np.sin(2 * PI * np.cumsum(f) / SR) * (0.7 + 0.3 * np.sin(2 * PI * 41 * t))
    put(x, 0.55 * band(r.normal(size=int(SR * 0.7)), 1200, 7000) * np.exp(-np.arange(int(SR * 0.7)) / SR * 9), 1.38)
    put(x, 0.55 * _air_door(r), 1.45)
    return inside(x, 0.5, 2600, 0.12, 6314)


def bus_idle(secs=8.03):
    """Inside the bus while it stands: the engine is under the floor, a grab handle ticks."""
    def one(r):
        n = int(SR * (secs + 1))
        e = _diesel(r, n, 11.5, 1)
        x = 1.0 * band(e, 40, 200) + 0.16 * band(e, 200, 900) + 0.05 * band(r.normal(size=n), 300, 2400)
        for k in range(int((secs + 1) / 0.35) - 1):
            put(x, modes([(1900, 1.0, 90), (3100, 0.5, 120)], 0.06, 1.0, 0.2, 6315 + k), k * 0.35 + r.uniform(0, 0.06), 0.035 * r.uniform(0.3, 1))
        return x
    return loop(wide(one, (6316, 6317)), 1.0)


def bus_out(secs=5.4):
    """Doors shut (0.02 to 0.9), then it pulls away down the valley."""
    r = np.random.default_rng(6318)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    put(x, 0.75 * _air_door(r), 0.02)
    a = _diesel(r, n, 15.0, 1)
    g = np.interp(t, (0, 0.8, 1.6, 3.0, secs), (0.45, 0.5, 1.0, 0.7, 0.10))
    x += (1.15 * band(a, 45, 260) + 0.34 * band(a, 260, 1500)) * g + 0.35 * band(r.normal(size=n), 300, 2000) * np.interp(t, (0, 1.4, 2.6, secs), (0, 0.1, 0.8, 0.05))
    return room(x, secs, 1500, 0.22, 6319)


def fire_wisp(secs=8.03):
    """Four cold flames in the air: no wood, no crackle. Soft puffs, and glass that sings very low."""
    def one(r):
        n = int(SR * (secs + 1))
        t = np.arange(n) / SR
        x = 0.8 * band(r.normal(size=n), 120, 520) * _gust(r, n, 0.3) * (0.7 + 0.3 * np.sin(2 * PI * 5.1 * t + r.uniform(0, 6)))
        for f, g in ((311, 0.050), (467, 0.040), (622.5, 0.026), (936, 0.014)):
            x += g * np.sin(2 * PI * (f + r.uniform(-1.5, 1.5)) * t) * _gust(r, n, 0.1)
        return x
    return loop(wide(one, (6321, 6322)), 1.0)


def fire_pop(secs=1.6):
    """They stop being lanterns: four small breaths at 0.02, 0.17, 0.34 and 0.48."""
    r = np.random.default_rng(6323)
    x = np.zeros(int(SR * secs))
    for k, at in enumerate((0.02, 0.17, 0.34, 0.48)):
        n = int(SR * 0.5)
        v = np.arange(n) / SR
        put(x, 3.0 * band(r.normal(size=n), 140, 760) * np.exp(-v * 9) * np.minimum(1, v / 0.012) + 0.12 * np.sin(2 * PI * (311 * 1.26 ** k) * v) * np.exp(-v * 7), at)
    return inside(x, 0.8, 2400, 0.25, 6324)


def _thud(r, force=1.0, secs=0.5):
    """A big straw foot on packed sand."""
    x = modes([(52, 1.0, 13), (88, 0.8, 18), (150, 0.4, 26)], secs, force, 0.0, int(r.integers(1 << 30)))
    n = len(x)
    v = np.arange(n) / SR
    x += force * (1.5 * band(r.normal(size=n), 200, 900) * np.exp(-v * 26) + 0.9 * band(r.normal(size=n), 1800, 6000) * np.exp(-v * 20))
    return x


def _straws(r, secs, rate=60, force=1.0):
    """Dry sorghum stalks rub and snap."""
    n = int(SR * secs)
    x = 0.55 * band(r.normal(size=n), 2200, 8000) * np.interp(np.arange(n), np.linspace(0, n, 14), r.uniform(0.1, 1.0, 14))
    for _ in range(int(rate * secs)):
        m = int(SR * r.uniform(0.003, 0.012))
        put(x, band(r.normal(size=m), 1500, 8500) * np.linspace(1, 0, m) ** 1.6, r.uniform(0, max(0.01, secs - 0.02)), r.uniform(0.4, 1.8))
    return x * force


def big_stomps(secs=2.9):
    """He stamps from one leg to the other for joy: every 0.62 s from 0.03; every second one is the straw leg."""
    r = np.random.default_rng(6331)
    x = np.zeros(int(SR * secs))
    for k in range(4):
        put(x, _thud(r, 1.0 if k % 2 == 0 else 0.55), 0.03 + 0.62 * k)
        if k % 2:
            put(x, 0.8 * _straws(r, 0.22, 90), 0.03 + 0.62 * k)
    return inside(x, 0.35, 1500, 0.10, 6332)


def pass_run(secs=4.0):
    """I run down the sandy path with a full backpack: a step every 0.30 s from 0.02."""
    r = np.random.default_rng(6333)
    x = np.zeros(int(SR * secs))
    k = 0
    while 0.02 + 0.30 * k < secs - 0.35:
        n = int(SR * 0.16)
        v = np.arange(n) / SR
        put(x, 2.6 * band(r.normal(size=n), 500, 3600) * np.exp(-v * 24) * np.minimum(1, v / 0.004) + modes([(92, 1.0, 34), (170, 0.5, 44)], 0.16, 0.55, 0.0, 6334 + k), 0.02 + 0.30 * k, r.uniform(0.8, 1.05))
        put(x, 0.30 * _buckle(r, 0.6), 0.02 + 0.30 * k + 0.09)
        k += 1
    return inside(x, 0.3, 2400, 0.08, 6335)


def big_grab(secs=1.4):
    """Two big hands take my jacket (0.02) and the ground goes away (0.30 to 1.1)."""
    r = np.random.default_rng(6336)
    x = np.zeros(int(SR * secs))
    put(x, 2.0 * _flap(r, 1.0, 0.30), 0.02)
    put(x, modes([(74, 1.0, 16), (140, 0.6, 24)], 0.4, 0.9, 0.0, 6337), 0.02)
    n = int(SR * 0.85)
    v = np.linspace(0, 1, n)
    w = band(r.normal(size=n), 260, 1200) * (1 - v) + band(r.normal(size=n), 800, 3600) * v
    put(x, 2.4 * w * np.abs(np.sin(PI * v ** 0.8)) ** 1.3, 0.28)
    return inside(x, 0.4, 2600, 0.12, 6338)


def belt_take(secs=1.2):
    """A folded cotton belt leaves his fist and lies in mine: slides from 0.02, falls straight at 0.55."""
    r = np.random.default_rng(6339)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.45)
    put(x, 2.2 * band(r.normal(size=n), 700, 4200) * np.abs(np.sin(PI * np.linspace(0, 1, n))) ** 0.8, 0.02)
    put(x, 0.8 * _flap(r, 0.8, 0.28), 0.55)
    return inside(x, 0.3, 4000, 0.12, 6340)


def belt_snap(secs=1.3):
    """The blue belt is pulled tight round a belly full of straw: snap at 0.05, the straw answers, a pat at 0.62."""
    r = np.random.default_rng(6341)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.12)
    v = np.arange(n) / SR
    put(x, 3.4 * band(r.normal(size=n), 600, 5200) * np.exp(-v * 55), 0.05)
    put(x, modes([(118, 1.0, 26), (240, 0.6, 36)], 0.3, 0.9, 0.3, 6342), 0.05)
    put(x, 0.8 * _straws(r, 0.40, 110), 0.07)
    put(x, _thud(r, 0.55, 0.3), 0.62)
    put(x, 0.5 * _straws(r, 0.25, 80), 0.63)
    return inside(x, 0.35, 3200, 0.12, 6343)


def hold_strain(secs=4.03):
    """Two wrestlers who lean on each other: cloth that creaks, straw inside it, feet that look for ground. A loop."""
    def one(r):
        n = int(SR * (secs + 1))
        x = 0.8 * band(r.normal(size=n), 160, 900) * _gust(r, n, 0.1) ** 1.5 + 0.40 * _straws(r, secs + 1, 26)[:n]
        for k in range(4):
            m = int(SR * 0.5)
            put(x, 0.9 * band(r.normal(size=m), 500, 2600) * np.abs(np.sin(PI * np.linspace(0, 1, m))) ** 1.2, 0.4 + 1.15 * k + r.uniform(0, 0.3))
        for k in range(3):
            put(x, 0.35 * _creak(r, 0.5, 210), 0.9 + 1.4 * k)
        return x
    return loop(wide(one, (6345, 6346)), 1.0)


def hook_dull(secs=1.0):
    """My foot against the good leg: like kicking a gatepost (0.02). Nothing moves."""
    r = np.random.default_rng(6347)
    x = np.zeros(int(SR * secs))
    put(x, modes([(128, 1.0, 34), (262, 0.7, 42), (540, 0.25, 60)], 0.4, 1.0, 0.35, 6348), 0.02)
    n = int(SR * 0.4)
    put(x, 0.8 * band(r.normal(size=n), 500, 2800) * np.exp(-np.arange(n) / SR * 12), 0.10)
    return inside(x, 0.35, 1800, 0.12, 6349)


def hook_straw(secs=1.6):
    """My foot behind the straw leg (0.02): it folds with a long dry crackle."""
    r = np.random.default_rng(6350)
    x = np.zeros(int(SR * secs))
    put(x, modes([(140, 0.8, 36), (300, 0.4, 50)], 0.3, 0.6, 0.3, 6351), 0.02)
    n = int(SR * 1.1)
    y = 1.6 * _straws(r, 1.1, 190)[:n] * np.interp(np.arange(n), (0, n * 0.12, n * 0.5, n), (0.5, 1.0, 0.7, 0))
    put(x, y, 0.04)
    return inside(x, 0.35, 4200, 0.12, 6352)


def straw_fall(secs=3.0):
    """All of him comes down: air (0 to 0.55), the ground at 0.56, once more at 0.86, then straw rains."""
    r = np.random.default_rng(6353)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.58)
    v = np.linspace(0, 1, n)
    put(x, 1.8 * band(r.normal(size=n), 180, 1100) * v ** 2.2, 0.0)
    put(x, modes([(41, 1.0, 7), (66, 0.9, 10), (110, 0.6, 16), (190, 0.3, 24)], 1.0, 1.7, 0.0, 6354), 0.56)
    m = int(SR * 0.7)
    w = np.arange(m) / SR
    put(x, (2.6 * band(r.normal(size=m), 150, 1300) + 1.2 * band(r.normal(size=m), 1500, 6000)) * np.exp(-w * 7) * np.minimum(1, w / 0.003), 0.56)
    put(x, 1.2 * _thud(r, 0.7), 0.86)
    k = int(SR * 2.0)
    put(x, 0.7 * _straws(r, 2.0, 70)[:k] * np.exp(-np.arange(k) / SR * 1.8), 0.72)
    return room(x, secs, 1700, 0.18, 6355)


def belt_tie(secs=2.2):
    """Cloth round bark: pulled 0.05 to 0.6, pulled 0.8 to 1.3, the knot at 1.55."""
    r = np.random.default_rng(6356)
    x = np.zeros(int(SR * secs))
    for at, d, g in ((0.05, 0.55, 1.0), (0.80, 0.50, 0.9), (1.45, 0.16, 1.3)):
        n = int(SR * d)
        put(x, 2.0 * _slosh(n, r, 420, 3400, 26) * np.abs(np.sin(PI * np.linspace(0, 1, n))) ** 0.7, at, g)
    put(x, modes([(170, 1.0, 40), (330, 0.4, 55)], 0.25, 0.55, 0.3, 6357), 1.55)
    return inside(x, 0.3, 3200, 0.10, 6358)


def sweep_sand(secs=4.68):
    """A stiff broom on sand and dry leaves: a stroke every 0.78 s, there and back. A loop."""
    r = np.random.default_rng(6359)
    N = int(SR * secs)
    x = np.zeros(2 * N)
    for k in range(6):
        n = int(SR * 0.52)
        v = np.linspace(0, 1, n)
        y = band(r.normal(size=n), 900, 6800) * np.abs(np.sin(PI * v ** 0.75)) ** 0.9
        c = np.interp(np.arange(n), np.arange(0, n + 160, 160), r.uniform(0.25, 1.0, len(np.arange(0, n + 160, 160))))
        put(x, y * c * (1.9 if k % 2 == 0 else 1.45), 0.05 + 0.78 * k)
        put(x, 0.45 * _straws(r, 0.40, 40), 0.12 + 0.78 * k)
    return inside(_round(x, N), 0.3, 4500, 0.08, 6360)


def paper_slide(secs=2.4):
    """A paper door in a wooden groove: starts at 0.05, runs, stops at the post at 1.32. The paper hums a little."""
    r = np.random.default_rng(6361)
    n = int(SR * 1.28)
    v = np.linspace(0, 1, n)
    g = np.interp(v, (0, 0.08, 0.5, 0.9, 1), (0, 0.8, 1.0, 0.8, 0.3))
    x = np.zeros(int(SR * secs))
    rub = 1.7 * band(r.normal(size=n), 220, 1500) * g + 0.55 * band(r.normal(size=n), 1500, 4800) * g * (0.6 + 0.4 * np.sin(2 * PI * 31 * v * 1.28))
    put(x, rub + 0.10 * np.sin(2 * PI * 96 * v * 1.28) * g, 0.05)
    put(x, 0.8 * _wood(r, 1.0, 0.7), 0.05)
    put(x, 1.2 * _wood(r, 1.0, 0.62), 1.32)
    for k in range(4):
        put(x, 0.22 * modes([(640, 1.0, 60), (1120, 0.5, 80)], 0.12, 1.0, 0.3, 6362 + k), 1.36 + 0.05 * k, 0.7 ** k)
    return inside(x, 0.5, 2600, 0.22, 6367)


def room_wood(secs=12.03):
    """A small wooden room at night: the grass outside, dull, and a clock two rooms away. Loop."""
    def one(r):
        n = int(SR * (secs + 1))
        g = _gust(r, n)
        return 0.8 * band(r.normal(size=n), 70, 340) * g + 0.16 * band(r.normal(size=n), 900, 2200) * g ** 2
    x = loop(wide(one, (6371, 6372)), 1.0)
    for k in range(12):
        y = modes([(980, 1.0, 95), (1720, 0.5, 120)], 0.09, 1.0, 0.25, 6373 + k % 2)
        for c in (0, 1):
            put(x[:, c], y, 0.4 + k * 1.0, 0.045)
    return x


def buk_beat(secs=14.88):
    """A barrel drum somewhere in the grass, played by nobody: skin and wooden rim, six bars of twelve small beats (0.2067 s each) from 0.02."""
    r = np.random.default_rng(6381)
    x = np.zeros(int(SR * secs))
    for b in range(6):
        for k, kind, g in ((0, 0, 1.0), (3, 1, 0.55), (4, 1, 0.30), (6, 0, 0.75), (8, 1, 0.50), (9, 0, 0.45), (10, 1, 0.35)):
            at = 0.02 + (12 * b + k) * secs / 72 + r.uniform(0, 0.006)
            y = modes([(78, 1.0, 9), (131, 0.6, 14), (196, 0.35, 19), (268, 0.15, 26)], 0.6, 1.0, 0.18, 6382 + b * 12 + k) if kind == 0 else modes([(620, 1.0, 52), (1130, 0.6, 70), (1840, 0.3, 95)], 0.2, 0.55, 0.30, 6382 + b * 12 + k)
            put(x, y, at, g * r.uniform(0.9, 1.05))
    return inside(x, 0.9, 1700, 0.28, 6399)


GOGAESET = dict(pass_night=(pass_night, 0.55), pass_day=(pass_day, 0.50), bus_in=(bus_in, 0.80), bus_idle=(bus_idle, 0.55), bus_out=(bus_out, 0.80), fire_wisp=(fire_wisp, 0.50), fire_pop=(fire_pop, 0.75), big_stomps=(big_stomps, 0.85),
                pass_run=(pass_run, 0.80), big_grab=(big_grab, 0.85), belt_take=(belt_take, 0.70), belt_snap=(belt_snap, 0.85), hold_strain=(hold_strain, 0.60), hook_dull=(hook_dull, 0.85), hook_straw=(hook_straw, 0.80),
                straw_fall=(straw_fall, 0.90), belt_tie=(belt_tie, 0.75), sweep_sand=(sweep_sand, 0.70), paper_slide=(paper_slide, 0.80), room_wood=(room_wood, 0.50), buk_beat=(buk_beat, 0.80))


# ---------------------------------------------------------------- EP64: a sheep farm on the plain (PAMPASET)
def _vane(r, secs, every=2.5, g=1.0):
    """A wind pump that wants oil: once round, two notes that rub."""
    x, at, k = np.zeros(int(SR * secs)), r.uniform(0.3, 0.9), 0
    while at < secs - 0.9:
        n = int(SR * 0.62)
        v = np.arange(n) / n
        f = (1180 if k % 2 else 1040) * (1 + 0.05 * np.sin(PI * v)) + 9 * np.sin(2 * PI * 27 * v)
        ph = 2 * PI * np.cumsum(f) / SR
        put(x, np.abs(np.sin(PI * v)) ** 1.4 * (0.6 * np.sin(ph) + 0.3 * np.sin(1.51 * ph) + 0.14 * np.sin(2.7 * ph)) * (0.7 + 0.3 * np.sin(2 * PI * 41 * v)), at, g * r.uniform(0.6, 1.0))
        put(x, modes([(410, 1.0, 26), (930, 0.5, 34)], 0.3, 0.5, 0.2, int(r.integers(1 << 30))), at + 0.60, 0.7 * g)
        at, k = at + every * r.uniform(0.46, 0.54), k + 1
    return x


def pampa_day(secs=13.03):
    """Wind over the plain by day: dry grass, two birds a long way off, the pump going round. Loop."""
    def one(r):
        n = int(SR * (secs + 2))
        g = _gust(r, n, 0.35)
        x = 0.75 * band(r.normal(size=n), 80, 380) * g + 0.55 * band(r.normal(size=n), 1900, 6800) * g ** 2 + 0.034 * _vane(r, secs + 2)[:n]
        for _ in range(7):
            m, f = int(SR * r.uniform(0.10, 0.17)), r.uniform(2900, 3900)
            v = np.arange(m) / m
            put(x, np.sin(PI * v) ** 2 * np.sin(2 * PI * np.cumsum(f * (1 - 0.22 * v)) / SR), r.uniform(0, secs), 0.022)
        return x
    return loop(wide(one, (6401, 6402)), 2.0)


def pampa_dusk(secs=13.03):
    """The same plain when the sun touches it: less wind, the first crickets, the pump. Loop."""
    def one(r):
        n = int(SR * (secs + 2))
        g = _gust(r, n, 0.30)
        return 0.70 * band(r.normal(size=n), 70, 330) * g + 0.30 * band(r.normal(size=n), 1700, 5200) * g ** 2 + 0.034 * _vane(r, secs + 2, 3.1)[:n] + 0.022 * _chirr(r, secs + 2, 4350, 21, 0.55) + 0.014 * _chirr(r, secs + 2, 3720, 17, 0.40)
    return loop(wide(one, (6403, 6404)), 2.0)


def barn_night(secs=13.03):
    """In the barn at night: the wind looks for gaps, now and then a beam settles, crickets through the wall. Loop."""
    def one(r):
        n = int(SR * (secs + 2))
        g = _gust(r, n, 0.20)
        f = 330 + 90 * np.interp(np.arange(n), np.linspace(0, n, 12), r.uniform(-1, 1, 12))
        x = 0.9 * band(r.normal(size=n), 60, 260) * g + 0.10 * g ** 2.5 * np.sin(2 * PI * np.cumsum(f) / SR) * (0.6 + 0.4 * np.interp(np.arange(n), np.linspace(0, n, 90), r.uniform(0, 1, 90))) + 0.24 * band(r.normal(size=n), 300, 900) * g ** 2 + 0.008 * _chirr(r, secs + 2, 3900, 19, 0.5)
        for _ in range(3):
            put(x, _wood(r, 0.16, r.uniform(0.5, 0.8), 0.4), r.uniform(0, secs))
        return x
    return loop(wide(one, (6405, 6406)), 2.0)


def _hinge(r, secs, f0=210, f1=330, g=1.0):
    """An iron hinge with rust in it: a groan made of small steps."""
    n = int(SR * secs)
    v = np.arange(n) / n
    f = f0 + (f1 - f0) * v + 26 * np.interp(np.arange(n), np.linspace(0, n, 14), r.uniform(-1, 1, 14))
    ph = 2 * PI * np.cumsum(f) / SR
    saw = 2 * (ph / (2 * PI) % 1.0) - 1
    e = np.clip(v / 0.10, 0, 1) * np.clip((1 - v) / 0.12, 0, 1) * np.interp(np.arange(n), np.linspace(0, n, 20), r.uniform(0.35, 1.0, 20))
    return g * e * (0.9 * band(saw, 260, 2600) + 0.35 * band(saw, 2600, 6000))


def barn_shut(secs=2.6):
    """Two big leaves come together: hinges from 0.02, the clap at 1.00, planks and iron rattle after it."""
    r = np.random.default_rng(6411)
    x = np.zeros(int(SR * secs))
    put(x, _hinge(r, 0.98, 170, 260, 0.55), 0.02), put(x, _hinge(r, 0.80, 240, 330, 0.35), 0.16)
    for at, g in ((1.00, 1.0), (1.075, 0.55)):
        put(x, modes([(62, 1.0, 9), (118, 0.9, 13), (236, 0.6, 20), (470, 0.35, 30)], 0.9, 1.0, 0.45, 6412), at, g)
        m = int(SR * 0.2)
        put(x, 2.2 * band(r.normal(size=m), 180, 1500) * np.exp(-np.arange(m) / SR * 26), at, g)
    for k in range(6):
        put(x, _wood(r, 0.45 * 0.72 ** k, r.uniform(0.7, 1.3), 0.3), 1.12 + 0.055 * k * (1 + 0.2 * k))
    for k in range(3):
        put(x, _iron(r, 0.20 * 0.6 ** k, 0.6, 1.4), 1.09 + 0.11 * k)
    return inside(x, 0.9, 2600, 0.42, 6413)


def _bolt(r, slide, dull):
    x = np.zeros(int(SR * (slide + 0.75)))
    n = int(SR * slide)
    v = np.arange(n) / n
    e = np.clip(v / 0.12, 0, 1) * np.clip((1 - v) / 0.06, 0, 1)
    put(x, e * (1.0 * band(r.normal(size=n), 700, 3400) * (0.5 + 0.5 * np.abs(np.sin(2 * PI * 17 * v * slide))) + 0.30 * np.sin(2 * PI * np.cumsum(620 + 120 * v) / SR)), 0.02)
    for k in range(5):
        put(x, _iron(r, 0.22, 0.25, r.uniform(1.8, 2.6)), 0.03 + slide * (k + r.random() * 0.6) / 5.5)
    put(x, _iron(r, 1.0, 0.6, 1.25), slide + 0.02), put(x, _wood(r, 0.9, 0.7), slide + 0.022), put(x, _iron(r, 0.28, 0.4, 1.9), slide + 0.075)
    return band(x, 60, dull)


def bolt_theirs(secs=1.0):
    """The bolt on the other side of the door: slides 0.02 to 0.26, strikes at 0.26."""
    return inside(_bolt(np.random.default_rng(6421), 0.24, 1500), 0.8, 1500, 0.55, 6422)


def bolt_mine(secs=1.2):
    """The bolt on my side: slides 0.02 to 0.42, strikes at 0.42."""
    return inside(_bolt(np.random.default_rng(6423), 0.40, 9000), 0.8, 3200, 0.32, 6424)


def row_walk(secs=5.03):
    """Seven pairs of boots over dry earth, none of them in step. Loop."""
    def one(r):
        x = np.zeros(int(SR * (secs + 1)))
        for k in range(7):
            at, ev, g = r.uniform(0, 0.5), 0.62 * r.uniform(0.95, 1.06), r.uniform(0.5, 1.0)
            while at < secs + 0.7:
                m = int(SR * 0.16)
                v = np.arange(m) / SR
                y = 0.9 * band(r.normal(size=m), 160, 700) * np.exp(-v * 34) + 0.65 * band(r.normal(size=m), 1500, 6500) * np.exp(-v * 24) * (0.5 + 0.5 * np.abs(np.sin(2 * PI * 45 * v)))
                put(x, y, at, g * r.uniform(0.7, 1.0)), put(x, y, at + 0.085, 0.35 * g)
                at += ev * r.uniform(0.97, 1.03)
        return x
    return loop(wide(one, (6431, 6432)), 1.0)


def neck_bell(secs=2.2):
    """The little brass bell of a sheep, in the grass: it turns over once. Hits 0.02, 0.19, 0.31."""
    r = np.random.default_rng(6441)
    x = np.zeros(int(SR * secs))
    for at, g, h in ((0.02, 1.0, 1.0), (0.19, 0.55, 1.012), (0.31, 0.30, 0.99)):
        put(x, modes([(1290 * h, 1.0, 7), (2110 * h, 0.7, 9), (3475 * h, 0.45, 13), (4930 * h, 0.22, 19)], 1.6, 1.0, 0.30, int(r.integers(1 << 30))), at, g)
    m = int(SR * 0.45)
    put(x, 0.9 * band(r.normal(size=m), 1800, 7000) * np.sin(PI * np.arange(m) / m) ** 2, 0.02)
    return np.stack([x, np.roll(x, 60)], 1)


def medal_ting(secs=1.8):
    """A medal is nudged and swings against its board: 0.02, then lighter."""
    r = np.random.default_rng(6442)
    x = np.zeros(int(SR * secs))
    for k in range(6):
        put(x, modes([(3180, 1.0, 9), (5230, 0.6, 13), (7410, 0.3, 19)], 0.9, 1.0, 0.18, 6443 + k), 0.02 + 0.33 * k * (1 - 0.02 * k), 0.62 ** k)
        put(x, _wood(r, 0.30, 1.9, 0.15), 0.02 + 0.33 * k * (1 - 0.02 * k), 0.62 ** k)
    return inside(x, 0.5, 4500, 0.25, 6444)


def rec_beep(secs=0.7):
    """A phone starts to film: tap 0.02, two short notes 0.05 and 0.16."""
    r = np.random.default_rng(6445)
    x = np.zeros(int(SR * secs))
    put(x, _wood(r, 0.5, 2.6, 0.1), 0.02)
    for at, f in ((0.05, 1568), (0.16, 2093)):
        m = int(SR * 0.09)
        v = np.arange(m) / m
        put(x, np.sin(PI * v) ** 0.6 * (np.sin(2 * PI * f * np.arange(m) / SR) + 0.2 * np.sin(4 * PI * f * np.arange(m) / SR)), at, 0.55)
    return inside(x, 0.5, 4000, 0.25, 6446)


def barn_open(secs=2.0):
    """Both leaves are pushed open: planks knock 0.02, hinges, and the outside comes in."""
    r = np.random.default_rng(6451)
    n = int(SR * secs)
    x = np.zeros(n)
    put(x, _wood(r, 1.0, 0.55, 0.4), 0.02), put(x, _iron(r, 0.4, 0.5, 1.5), 0.04), put(x, _hinge(r, 0.85, 260, 190, 0.55), 0.05), put(x, _hinge(r, 0.70, 340, 250, 0.35), 0.12)
    t = np.arange(n) / SR
    x += 0.8 * band(r.normal(size=n), 200, 2600) * np.interp(t, (0, 0.10, 0.55, 1.2, secs), (0, 0.15, 0.8, 0.35, 0.0))
    put(x, modes([(74, 1.0, 11), (150, 0.8, 17), (330, 0.4, 28)], 0.7, 0.7, 0.35, 6452), 0.86)
    return np.stack([x, np.roll(x, 90)], 1)


def door_creep(secs=2.8):
    """A leaf swings back by itself: one long slow creak from 0.02, it touches at 2.10."""
    r = np.random.default_rng(6453)
    x = np.zeros(int(SR * secs))
    put(x, _hinge(r, 1.30, 190, 300, 0.55), 0.02), put(x, _hinge(r, 0.85, 300, 215, 0.50), 1.18)
    put(x, 0.5 * _creak(r, 1.6, 150), 0.30)
    put(x, modes([(70, 1.0, 11), (142, 0.8, 16), (310, 0.4, 26)], 0.7, 0.60, 0.30, 6454), 2.10), put(x, _iron(r, 0.22, 0.5, 1.6), 2.13)
    return inside(x, 0.7, 2200, 0.30, 6457)


def groove_hand(secs=1.6):
    """Fingertips go down furrows in old wood: 0.02 to 1.05."""
    r = np.random.default_rng(6455)
    n = int(SR * 1.05)
    v = np.arange(n) / n
    x = np.zeros(int(SR * secs))
    y = band(r.normal(size=n), 900, 5200) * np.sin(PI * v) ** 0.8 * (0.55 + 0.45 * np.interp(np.arange(n), np.linspace(0, n, 60), r.uniform(0, 1, 60)))
    put(x, 1.1 * y, 0.02)
    for k in range(9):
        put(x, _wood(r, 0.30, r.uniform(1.6, 2.4), 0.08), 0.06 + 0.105 * k + r.uniform(0, 0.03), r.uniform(0.3, 0.8))
    return inside(x, 0.3, 4500, 0.15, 6458)


def corner_boots(secs=1.6):
    """Somebody comes round the corner of the barn: steps at 0.02, 0.50 and 0.98, dry grass."""
    r = np.random.default_rng(6456)
    x = np.zeros(int(SR * secs))
    for k, g in enumerate((0.55, 0.75, 1.0)):
        m = int(SR * 0.22)
        v = np.arange(m) / SR
        put(x, 1.6 * band(r.normal(size=m), 90, 520) * np.exp(-v * 24) + 0.8 * band(r.normal(size=m), 1500, 6500) * np.exp(-v * 17), 0.02 + 0.48 * k, g)
        put(x, 0.5 * band(r.normal(size=m), 2200, 7000) * np.exp(-v * 14), 0.11 + 0.48 * k, g)
    return np.stack([x, np.roll(x, 110)], 1)


def gap_breath(secs=4.2):
    """Something with a very big chest breathes at a gap in the door: in 0.05 to 1.15, out 1.45 to 3.4."""
    r = np.random.default_rng(6461)
    n = int(SR * secs)
    t = np.arange(n) / SR
    a = np.clip((t - 0.05) / 0.75, 0, 1) ** 1.5 * np.clip((1.15 - t) / 0.22, 0, 1)
    b = np.clip((t - 1.45) / 0.16, 0, 1) * np.exp(-np.clip(t - 1.6, 0, None) * 1.25) * np.clip((3.6 - t) / 0.6, 0, 1)
    x = 1.0 * band(r.normal(size=n), 420, 1900) * a + 0.4 * band(r.normal(size=n), 1900, 4200) * a + 1.35 * band(r.normal(size=n), 160, 900) * b + 0.45 * band(r.normal(size=n), 900, 2600) * b
    q = np.zeros(n)                                             # and low down, a rattle that is not quite a growl
    at = 1.55
    while at < 3.2:
        put(q, modes([(58, 1.0, 34), (116, 0.7, 42), (205, 0.4, 55)], 0.12, 1.0, 0.0, int(r.integers(1 << 30))), at, r.uniform(0.5, 1.0))
        at += r.uniform(0.034, 0.050)
    return inside(x + 0.75 * q * b, 0.6, 1500, 0.30, 6462)


def _nylon(midi, secs, force, seed):
    """A gut string of a guitar, plucked with the thumb."""
    f = 440 * 2 ** ((midi - 69) / 12)
    t = np.arange(int(SR * secs)) / SR
    r = np.random.default_rng(seed)
    x = sum(np.sin(2 * PI * f * k * (1 + 0.00006 * k * k) * t + r.uniform(0, 6)) * abs(math_sin(0.21 * k)) / k ** 1.15 * np.exp(-t * (1.1 + 0.55 * k) * (f / 180) ** 0.4) for k in range(1, 15) if f * k < 9000)
    x += 0.10 * band(r.normal(size=len(t)), 300, 2400) * np.exp(-t * 70)
    x += 0.20 * modes([(104, 1.0, 14), (208, 0.6, 20)], secs, 1.0, 0.0, seed)[: len(t)]
    return force * x * np.minimum(1, t / 0.003) * np.clip((secs - t) / 0.08, 0, 1)


def milonga(secs=15.6):
    """A few bars on an old guitar, three-three-two: one bar is 1.84 s from 0.02."""
    e = 0.23
    ch = [(40, 55, 59, 64), (40, 55, 59, 66), (45, 57, 60, 64), (47, 57, 63, 66), (40, 55, 59, 64), (45, 57, 60, 64), (47, 57, 63, 66), (40, 55, 59, 64)]
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(6471)
    for b, c in enumerate(ch):
        for k, (i, g) in enumerate(((0, 1.0), (2, 0.55), (3, 0.60), (1, 0.80), (2, 0.50), (3, 0.62), (0, 0.85), (2, 0.50))):
            put(x, _nylon(c[i] + (7 if i == 0 and k == 6 else 0), 1.5 if i else 2.2, g * r.uniform(0.85, 1.0), 6472 + 8 * b + k), 0.02 + e * (8 * b + k) + r.uniform(0, 0.012))
    return inside(x, 0.9, 3200, 0.30, 6473)


PAMPASET = dict(pampa_day=(pampa_day, 0.50), pampa_dusk=(pampa_dusk, 0.50), barn_night=(barn_night, 0.50), barn_shut=(barn_shut, 0.90), bolt_theirs=(bolt_theirs, 0.80), bolt_mine=(bolt_mine, 0.85), row_walk=(row_walk, 0.65), neck_bell=(neck_bell, 0.70),
                medal_ting=(medal_ting, 0.65), rec_beep=(rec_beep, 0.65), barn_open=(barn_open, 0.80), door_creep=(door_creep, 0.75), groove_hand=(groove_hand, 0.60), corner_boots=(corner_boots, 0.80), gap_breath=(gap_breath, 0.85), milonga=(milonga, 0.70))



# ---------------------------------------------------------------- EP65: an old German town on an autumn night (KNOLLSET)
def _shoe(seed, force=1.0, low=0.0):
    """A child's leather shoe on a cobble; low: how much weight comes down with it."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * 0.62))
    put(x, modes([(310 * r.uniform(0.94, 1.06), 1.0, 60), (780, 0.6, 80), (1650, 0.35, 110)], 0.25, 0.9, 0.5, seed + 1), 0.0, 0.55 * force)
    n = int(SR * 0.10)
    put(x, band(r.normal(size=n), 900, 5200) * np.exp(-np.arange(n) / SR * 46) * 2.2, 0.006, 0.40 * force)
    if low:
        n = int(SR * 0.42)
        v = np.arange(n) / SR
        put(x, np.sin(2 * PI * (62 * v - 26 * v * v)) * np.exp(-v * 11) * 1.4, 0.004, low)
        put(x, band(r.normal(size=n), 60, 240) * np.exp(-v * 13) * 7, 0.004, 0.5 * low)
        n = int(SR * 0.30)
        w = np.arange(n) / n
        f = 170 + 60 * np.sin(PI * w) + 12 * np.sin(2 * PI * 23 * w)
        put(x, np.abs(np.sin(PI * w)) ** 1.6 * band(np.sign(np.sin(2 * PI * np.cumsum(f) / SR)), 200, 2400) * 0.30, 0.16, 0.45 * low)
    return x


def _walk(times, secs, force, low, seed):
    x = np.zeros(int(SR * (secs + 0.8)))
    for i, t in enumerate(times):
        put(x, _shoe(seed + 7 * i, force * (0.9 + 0.2 * ((i * 5) % 3) / 2), low), t, 1.0)
    k = int(SR * secs)
    x[:len(x) - k] += x[k:]
    y = x[:k]
    return np.stack([y, np.roll(y, 90)], 1)


def heavy_walk():
    """Seven steps, one every 0.64 s from 0.02, with something heavy on them. Loop."""
    return _walk([0.02 + 0.64 * i for i in range(7)], 4.48, 1.0, 1.0, 3)


def light_walk():
    """The same shoes with next to nothing on them: every 0.46 s from 0.02. Loop."""
    return _walk([0.02 + 0.46 * i for i in range(8)], 3.68, 0.8, 0.0, 91)


def _leaves_(r, n, lo=2200, hi=9000):
    g = _gust(r, n, 0.25)
    x = band(r.normal(size=n), lo, hi) * g
    return x * (0.75 + 0.25 * np.abs(band(r.normal(size=n), 3, 14)) * 4)


def orchard_night(secs=13.03):
    """Wind in the last dry leaves of an apple tree, a branch that rubs, an owl a long way off. Loop."""
    def one(r):
        n = int(SR * (secs + 1.5))
        x = _leaves_(r, n) * 0.55 + band(r.normal(size=n), 90, 520) * _gust(r, n, 0.35) * 0.75
        for t in (2.4, 7.9):
            put(x, _creak(r, 0.9, 190), t, 0.16)
        for t in (5.2, 5.75, 6.05, 11.0):
            q = int(SR * 0.42)
            v = np.arange(q) / SR
            put(x, np.sin(2 * PI * (372 - 20 * v) * v) * np.abs(np.sin(PI * np.arange(q) / q)) ** 1.5, t, 0.085)
        return x
    return loop(wide(one, (5, 6)), 1.5)


def lane_night(secs=12.03):
    """A street of old houses: air between the gables, gas in the lamps, an iron sign that swings. Loop."""
    def one(r):
        n = int(SR * (secs + 1.5))
        x = band(r.normal(size=n), 120, 700) * _gust(r, n, 0.30) * 0.85 + band(r.normal(size=n), 3000, 7000) * 0.035
        for t in (1.7, 4.6, 7.4, 10.2):
            q = int(SR * 0.7)
            v = np.arange(q) / q
            f = 640 + 130 * np.sin(PI * v)
            put(x, np.abs(np.sin(PI * v)) ** 2 * (np.sin(2 * PI * np.cumsum(f) / SR) + 0.4 * np.sin(4.1 * PI * np.cumsum(f) / SR)), t, 0.045)
        return x
    return loop(wide(one, (15, 16)), 1.5)


def apple_pick():
    """Leaves, the stem gives at 0.35, the twig swings back."""
    r = np.random.default_rng(8)
    x = np.zeros(int(SR * 1.5))
    n = int(SR * 0.42)
    put(x, band(r.normal(size=n), 2600, 9000) * np.linspace(0, 1, n) ** 1.5 * (0.5 + 0.5 * np.abs(band(r.normal(size=n), 8, 30)) * 5), 0.0, 0.34)
    put(x, modes([(1450, 1.0, 70), (2700, 0.8, 90), (4900, 0.4, 130)], 0.2, 1.0, 0.8, 9), 0.35, 0.75)
    put(x, modes([(420, 1.0, 34), (880, 0.4, 50)], 0.3, 0.8, 0.3, 10), 0.36, 0.45)
    for i in range(5):
        n = int(SR * 0.12)
        put(x, band(r.normal(size=n), 2400, 8000) * np.sin(PI * np.arange(n) / n) ** 2, 0.42 + 0.15 * i, 0.50 * 0.7 ** i)
    return inside(x, 0.3, 0.3, 0.08, 4)


def pouch_in():
    """An apple goes into a woollen pouch: wool, and a soft knock at 0.42."""
    r = np.random.default_rng(12)
    x = np.zeros(int(SR * 1.0))
    n = int(SR * 0.55)
    put(x, band(r.normal(size=n), 500, 3600) * np.abs(np.sin(PI * np.arange(n) / n)) ** 1.2 * (0.6 + 0.4 * np.abs(band(r.normal(size=n), 10, 40)) * 4), 0.02, 0.55)
    put(x, modes([(150, 1.0, 22), (260, 0.5, 30)], 0.3, 0.9, 0.2, 13), 0.42, 0.8)
    return inside(x, 0.2, 0.2, 0.04, 5)


def back_thud():
    """Something lands on my back at 0.02: a body, cloth, the air goes out of me."""
    r = np.random.default_rng(21)
    x = np.zeros(int(SR * 1.7))
    n = int(SR * 0.7)
    v = np.arange(n) / SR
    put(x, np.sin(2 * PI * (74 * v - 30 * v * v)) * np.exp(-v * 7.5), 0.02, 1.5)
    put(x, band(r.normal(size=n), 70, 420) * np.exp(-v * 12), 0.02, 7.0)
    put(x, band(r.normal(size=n), 600, 3200) * np.exp(-v * 26), 0.02, 3.0)
    put(x, _flap(r, 1.0, 0.3), 0.10, 0.5)
    n = int(SR * 0.42)
    v = np.arange(n) / n
    put(x, (band(r.normal(size=n), 700, 1500) + 0.5 * band(r.normal(size=n), 2400, 3300)) * np.sin(PI * v) ** 0.7 * (1 - v) ** 0.8, 0.09, 1.5)
    put(x, band(r.normal(size=n), 900, 4200) * (0.4 + np.abs(band(r.normal(size=n), 20, 60)) * 4) * (1 - v), 0.24, 0.45)
    return inside(x, 0.3, 0.2, 0.06, 6)


def wool_pats():
    """Two pats on a woollen chest: 0.02 and 0.42."""
    r = np.random.default_rng(31)
    x = np.zeros(int(SR * 1.0))
    for t, g in ((0.02, 1.0), (0.42, 0.85)):
        put(x, modes([(118, 1.0, 20), (205, 0.6, 28)], 0.3, 1.0, 0.1, 32), t, 0.9 * g)
        n = int(SR * 0.10)
        put(x, band(r.normal(size=n), 400, 2600) * np.exp(-np.arange(n) / SR * 40), t, 2.2 * g)
    return inside(x, 0.2, 0.2, 0.05, 7)


def knees_down():
    """Knees in the grass at 0.15, two hands at 0.50, then the weight presses on: roots, wool, earth."""
    r = np.random.default_rng(41)
    secs = 3.9
    x = np.zeros(int(SR * secs))
    for t, g in ((0.15, 1.0), (0.21, 0.8), (0.50, 0.55), (0.55, 0.5)):
        n = int(SR * 0.4)
        v = np.arange(n) / SR
        put(x, np.sin(2 * PI * (68 * v - 20 * v * v)) * np.exp(-v * 12), t, 1.2 * g)
        put(x, band(r.normal(size=n), 150, 1300) * np.exp(-v * 18), t, 4.0 * g)
        put(x, band(r.normal(size=n), 2500, 8000) * np.exp(-v * 15), t, 0.9 * g)
    n = int(SR * 2.9)
    v = np.arange(n) / n
    f = 46 + 20 * v
    put(x, np.sin(2 * PI * np.cumsum(f) / SR) * np.sin(PI * v) ** 0.8, 0.9, 0.55)
    put(x, band(r.normal(size=n), 60, 300) * v ** 1.2 * np.minimum(1, (1 - v) * 8), 0.9, 3.4)
    for i in range(16):
        t = 1.0 + 2.7 * (i / 16) ** 0.8 + r.uniform(0, 0.06)
        put(x, _wood(r, 0.5 + 0.5 * i / 16, r.uniform(0.6, 1.5), 0.16), t, 0.30)
    return inside(x, 0.3, 0.2, 0.05, 8)


def hop_two():
    """Two hops on cobbles: up at 0.0 and 0.50, down at 0.42 and 0.92."""
    r = np.random.default_rng(51)
    x = np.zeros(int(SR * 1.7))
    for t in (0.42, 0.92):
        put(x, _shoe(int(t * 100), 1.0, 0.55), t, 1.0), put(x, _shoe(int(t * 100) + 5, 0.9, 0.0), t + 0.025, 0.9)
    for t in (0.03, 0.53):
        put(x, _flap(r, 0.6, 0.2), t, 0.35)
    return inside(x, 0.5, 0.35, 0.16, 9)


def shrink():
    """An apple in autumn, in half a second: skin that draws together, and a cork at 0.42."""
    r = np.random.default_rng(61)
    x = np.zeros(int(SR * 1.2))
    n = int(SR * 0.42)
    v = np.arange(n) / n
    f = 520 + 900 * v ** 2 + 34 * np.sin(2 * PI * 31 * v)
    ph = 2 * PI * np.cumsum(f) / SR
    put(x, (np.sin(ph) + 0.5 * np.sin(2.02 * ph)) * np.sin(PI * v) ** 0.8 * (0.5 + 0.5 * np.abs(np.sin(2 * PI * 24 * v))), 0.02, 0.45)
    put(x, band(r.normal(size=n), 1400, 5200) * np.abs(np.sin(2 * PI * 17 * v)) ** 3 * np.sin(PI * v), 0.02, 0.9)
    put(x, modes([(640, 1.0, 30), (1290, 0.5, 40)], 0.3, 0.9, 0.2, 62), 0.42, 0.8)
    return inside(x, 0.4, 0.3, 0.12, 10)


def grow(secs=2.6):
    """And the other way round: leather that is pulled wider and wider, a low moan under it."""
    r = np.random.default_rng(71)
    n = int(SR * secs)
    v = np.arange(n) / n
    f = 150 - 72 * v + 5 * np.sin(2 * PI * 9 * v)
    ph = 2 * PI * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3.01 * ph)) * np.abs(np.sin(PI * v)) ** 0.6 * 0.5
    x += band(r.normal(size=n), 60, 220) * v * 3.0
    at = 0.05
    while at < secs - 0.3:
        put(x, _creak(r, 0.24, 210 - 90 * at / secs), at, 0.45)
        at += r.uniform(0.16, 0.30)
    x *= np.minimum(1, (1 - v) * 12)
    return inside(x, 0.3, 0.2, 0.06, 11)


def step_crack():
    """The doorstep gives way: 0.02, and again at 0.55, then stones go down."""
    r = np.random.default_rng(81)
    x = np.zeros(int(SR * 2.3))
    for t, g in ((0.02, 1.0), (0.55, 1.1)):
        put(x, modes([(210, 1.0, 14), (470, 0.8, 22), (1150, 0.7, 40), (2900, 0.5, 70)], 0.5, 1.0, 0.6, int(t * 100) + 82), t, 1.0 * g)
        n = int(SR * 0.5)
        w = np.arange(n) / SR
        put(x, np.sin(2 * PI * (58 * w - 20 * w * w)) * np.exp(-w * 8), t, 1.4 * g)
        put(x, band(r.normal(size=n), 300, 5000) * np.exp(-w * 16), t, 2.0 * g)
    for i in range(26):
        t = 0.62 + 1.2 * (i / 26) ** 1.2
        put(x, modes([(r.uniform(500, 1500), 1.0, 60), (r.uniform(1800, 3600), 0.5, 90)], 0.12, 0.9, 0.5, 200 + i), t, 0.34 * (1 - i / 30) * r.uniform(0.5, 1))
    return inside(x, 0.5, 0.25, 0.14, 12)


def hands_off():
    """Two hands let go of a jumper, 0.10 and 0.26, and slide back over the shoulders; then only air and a leaf."""
    r = np.random.default_rng(101)
    x = np.zeros(int(SR * 1.8))
    for t in (0.10, 0.26):
        n = int(SR * 0.48)
        v = np.arange(n) / n
        put(x, band(r.normal(size=n), 700, 4200) * np.sin(PI * v) ** 0.8 * (0.6 + 0.4 * np.abs(band(r.normal(size=n), 12, 40)) * 4), t, 0.75)
    n = int(SR * 0.9)
    v = np.arange(n) / n
    put(x, (np.sin(2 * PI * np.cumsum(300 + 260 * v) / SR) * 0.22 + band(r.normal(size=n), 500, 1800) * 0.7) * np.sin(PI * v) ** 1.4, 0.62, 0.55)
    return inside(x, 0.4, 0.3, 0.10, 13)


def apple_set():
    """Down in the grass at 0.02."""
    r = np.random.default_rng(111)
    x = np.zeros(int(SR * 0.7))
    put(x, modes([(170, 1.0, 24), (330, 0.5, 34)], 0.3, 0.9, 0.2, 112), 0.02, 0.9)
    n = int(SR * 0.35)
    put(x, band(r.normal(size=n), 2200, 8000) * np.exp(-np.arange(n) / SR * 12), 0.0, 0.9)
    return inside(x, 0.2, 0.3, 0.05, 14)


def chair_load():
    """A kitchen chair takes more than it should: 0.10 and 0.80."""
    r = np.random.default_rng(121)
    x = np.zeros(int(SR * 1.8))
    for t, g, hz in ((0.10, 1.0, 230), (0.80, 0.85, 180)):
        put(x, _creak(r, 0.42, hz), t, 1.0 * g)
        put(x, _wood(r, 1.0, 0.8, 0.3), t + 0.02, 0.7 * g)
        n = int(SR * 0.4)
        w = np.arange(n) / SR
        put(x, np.sin(2 * PI * 60 * w) * np.exp(-w * 11), t, 0.9 * g)
    return inside(x, 0.4, 0.3, 0.12, 15)


def leier():
    """A small barrel organ, an own little waltz in A minor, a bar every 1.50 s from 0.02; the last note stays open. 15 s."""
    beat = 0.50
    tune = [(0, 76, 1), (1, 72, 1), (2, 69, 1), (3, 71, 2), (5, 72, 1), (6, 74, 1), (7, 72, 1), (8, 71, 1), (9, 69, 3), (12, 69, 1), (13, 72, 1), (14, 76, 1), (15, 77, 2), (17, 76, 1), (18, 74, 1), (19, 71, 1), (20, 68, 1), (21, 71, 3), (24, 76, 1), (25, 72, 1), (26, 69, 1), (27, 68, 3)]
    bass = [(45, 60, 64), (40, 59, 64), (40, 59, 62), (45, 60, 64), (45, 60, 64), (50, 62, 65), (40, 56, 62), (40, 59, 64), (45, 60, 64), (40, 56, 62)]
    x = np.zeros(int(SR * 17.5))
    for b, p, d in tune:
        put(x, _reed(p, d * beat * 0.94, 1.0, 0.7, p + b), 0.02 + b * beat, 0.62)
        put(x, _reed(p + 12, d * beat * 0.90, 0.6, 0.5, p + b + 300), 0.02 + b * beat, 0.16)
    for i, (lo, a, c) in enumerate(bass):
        put(x, _reed(lo, beat * 0.8, 1.0, 0.35, 500 + i), 0.02 + 3 * i * beat, 0.42)
        for k in (1, 2):
            put(x, _reed(a, beat * 0.45, 0.7, 0.4, 600 + 9 * i + k) + _reed(c, beat * 0.45, 0.7, 0.4, 700 + 9 * i + k), 0.02 + (3 * i + k) * beat, 0.16)
    x = x[:int(SR * 15.0)]
    n = len(x)
    x = x * (1 - 0.10 * (0.5 + 0.5 * np.sin(2 * PI * 1.9 * np.arange(n) / SR)))     # the crank
    return inside(x, 0.6, 0.35, 0.16, 16)


KNOLLSET = dict(heavy_walk=(heavy_walk, 0.85), light_walk=(light_walk, 0.70), orchard_night=(orchard_night, 0.50), lane_night=(lane_night, 0.50), apple_pick=(apple_pick, 0.75), pouch_in=(pouch_in, 0.65), back_thud=(back_thud, 0.92), wool_pats=(wool_pats, 0.75),
                knees_down=(knees_down, 0.90), hop_two=(hop_two, 0.80), shrink=(shrink, 0.75), grow=(grow, 0.85), step_crack=(step_crack, 0.92), hands_off=(hands_off, 0.65), apple_set=(apple_set, 0.70), chair_load=(chair_load, 0.85), leier=(leier, 0.70))


# ---------------------------------------------------------------- EP66: a gorge, a goat, a paper story, the first snow (GOTTSET)
def gorge_day(secs=13.0):
    """High over a river: it roars far down, the wind goes round the stones."""
    def one_(r):
        n = int(SR * (secs + 1.0))
        x = band(r.normal(size=n), 70, 420) * 1.0 * (0.8 + 0.2 * _gust(r, n, 0.5)) + band(r.normal(size=n), 420, 1500) * 0.32
        g = _gust(r, n, 0.10)
        return x + band(r.normal(size=n), 260, 900) * 1.1 * g ** 2 + band(r.normal(size=n), 1800, 3600) * 0.16 * g ** 3
    return loop(wide(one_, (6601, 6602)), 1.0)


def snow_hush(secs=12.0):
    """After the first snow: hardly anything. Now and then some of it slides off a branch."""
    def one_(r):
        n = int(SR * (secs + 1.0))
        x = band(r.normal(size=n), 90, 380) * 0.55 * (0.7 + 0.3 * _gust(r, n, 0.3)) + band(r.normal(size=n), 2500, 5200) * 0.045
        for t in (3.1, 7.7):
            k = int(SR * 0.9)
            put(x, band(r.normal(size=k), 300, 1800) * np.exp(-np.arange(k) / SR * 5.5) * np.linspace(0, 1, k) ** 0.3, t + r.uniform(0, 0.4), 0.55)
        return x
    return loop(wide(one_, (6603, 6604)), 1.0)


def _goatbell(r, force=1.0):
    """A folded iron bell with a bone clapper: more tonk than ring."""
    return modes([(512, 1.0, 9), (803, 0.8, 13), (1290, 0.55, 18), (1985, 0.30, 26), (2770, 0.14, 36)], 0.8, force, 0.20, int(r.integers(1 << 30)))


def toni_bell(secs=2.2):
    """He turns his head: tonk at 0.02, 0.20 and 0.46."""
    r = np.random.default_rng(6605)
    x = np.zeros(int(SR * secs))
    for t, g in ((0.02, 1.0), (0.20, 0.55), (0.46, 0.30)):
        put(x, _goatbell(r, g), t)
    return inside(x, 0.5, 4200, 0.18, 6606)


def bridge_fall(secs=4.4):
    """A piece of the old bridge lets go (0.02), knocks on the cliff (0.55, 0.95), goes into the river far down (1.95)."""
    r = np.random.default_rng(6607)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.8)
    put(x, band(r.normal(size=n), 60, 700) * np.exp(-np.arange(n) / SR * 5) * 6, 0.02), put(x, _clatter(r, 0.9, 0.055, 1.0), 0.04, 0.9)
    for t, g in ((0.55, 0.8), (0.95, 0.55), (1.22, 0.35)):
        put(x, _wood(r, g, 0.55, 0.3), t), put(x, _thud(r, g, 0.4), t, 1.4)
    n = int(SR * 1.7)
    v = np.arange(n) / SR
    put(x, band(r.normal(size=n), 120, 1500) * np.minimum(1, v / 0.05) * np.exp(-v * 2.6) * 3.2, 1.95)
    return room(x, 1.6, 1500, 0.30, 6608)[:int(SR * secs)]


def one_night(secs=3.0):
    """Something enormous puts the last stone down: a grind, then it sits (0.62)."""
    r = np.random.default_rng(6609)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.62)
    v = np.arange(n) / n
    put(x, band(r.normal(size=n), 60, 520) * (0.3 + 0.7 * np.abs(np.sin(2 * PI * 13 * v))) * v ** 1.5 * 4.0, 0.0)
    put(x, modes([(38, 1.0, 5), (61, 0.8, 7), (97, 0.5, 11), (163, 0.25, 16)], 1.8, 1.0, 0.0, 6610), 0.62, 1.5)
    n = int(SR * 0.5)
    put(x, band(r.normal(size=n), 80, 900) * np.exp(-np.arange(n) / SR * 11) * 5, 0.62)
    return room(x, 1.8, 900, 0.40, 6611)[:int(SR * secs)]


def _card(r, force=1.0, hz=1.0):
    """A figure cut out of card is set down on a table."""
    n = int(SR * 0.05)
    x = band(r.normal(size=n), 700 * hz, 4200) * np.exp(-np.arange(n) / SR * 95) * 3.0
    y = modes([(230 * hz, 1.0, 70), (460 * hz, 0.5, 90)], 0.10, 1.0, 0.3, int(r.integers(1 << 30)))
    y[:n] += x
    return force * y


def card_steps(secs=3.3):
    """The man in green comes down the paper mountain: a tap every 0.3307 s from 0.02."""
    r = np.random.default_rng(6612)
    x = np.zeros(int(SR * secs))
    k = 0
    while 0.02 + 0.3307 * k < secs - 0.12:
        put(x, _card(r, 0.7 + 0.3 * (k % 2), 0.9 + 0.2 * (k % 2)), 0.02 + 0.3307 * k)
        k += 1
    return inside(x, 0.35, 5200, 0.14, 6613)


def card_bridge(secs=2.2):
    """Eleven stones of card: pairs at 0.02, 0.22 ... 0.82, the keystone at 1.02, and the road slaps down at 1.48."""
    r = np.random.default_rng(6614)
    x = np.zeros(int(SR * secs))
    for k in range(6):
        put(x, _card(r, 0.9, 0.8 + 0.07 * k), 0.02 + 0.20 * k)
        if k < 5:
            put(x, _card(r, 0.7, 0.95 + 0.07 * k), 0.045 + 0.20 * k)
    n = int(SR * 0.25)
    put(x, band(r.normal(size=n), 250, 2600) * np.exp(-np.arange(n) / SR * 26) * 3.4, 1.48), put(x, _card(r, 1.4, 0.55), 1.48)
    return inside(x, 0.45, 4600, 0.18, 6615)


def card_back(secs=0.8):
    """Six paper people take one step back, all together: 0.02 to 0.25."""
    r = np.random.default_rng(6616)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.24)
    put(x, band(r.normal(size=n), 900, 5200) * np.sin(PI * np.arange(n) / n) ** 0.7 * 0.9, 0.02)
    for k in range(6):
        put(x, _card(r, 0.8, r.uniform(0.8, 1.3)), 0.19 + 0.012 * k)
    return inside(x, 0.35, 5000, 0.14, 6617)


def card_goat(secs=1.6):
    """A paper goat trots: little taps every 0.2417 s from 0.02, in twos."""
    r = np.random.default_rng(6618)
    x = np.zeros(int(SR * secs))
    for k in range(6):
        put(x, _card(r, 0.8, 1.5), 0.02 + 0.2417 * k), put(x, _card(r, 0.55, 1.7), 0.075 + 0.2417 * k)
    return inside(x, 0.35, 6000, 0.14, 6619)


def card_town(secs=0.9):
    """A page of a pop-up book: one village lies down, the next one stands up (0.02 to 0.38)."""
    r = np.random.default_rng(6620)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.40)
    v = np.arange(n) / n
    put(x, band(r.normal(size=n), 700, 6000) * np.abs(np.sin(PI * v)) ** 0.8 * (0.5 + 0.5 * np.abs(np.sin(2 * PI * 9 * v))) * 1.3, 0.02)
    for t in (0.24, 0.30, 0.37):
        put(x, _card(r, 1.0, r.uniform(0.6, 0.9)), t)
    return inside(x, 0.4, 5000, 0.16, 6621)


def hackbrett(secs=19.6):
    """An old round in three on a hammered dulcimer; one bar is 1.38 s from 0.02. It stops on the wrong note."""
    e = 0.23
    tune_ = ((57, 64, 69, 72, 69, 64), (55, 62, 67, 71, 67, 62), (53, 60, 65, 69, 72, 69), (52, 59, 64, 68, 71, 68), (57, 64, 69, 72, 76, 72), (55, 62, 67, 71, 74, 71), (53, 60, 65, 69, 67, 65), (52, 59, 64, 68, 64, 59), (57, 64, 69, 72, 69, 64), (55, 62, 67, 71, 74, 71),
             (53, 60, 65, 69, 72, 69), (52, 59, 64, 68, 71, 74), (57, 64, 69, 76))
    r = np.random.default_rng(6622)
    x = np.zeros(int(SR * secs))
    for b, bar in enumerate(tune_):
        for k, q in enumerate(bar):
            f = 440 * 2 ** ((q - 69) / 12)
            n = modes([(f, 1.0, 2.6), (f * 1.004, 0.7, 2.9), (f * 2.001, 0.55, 4.2), (f * 3.004, 0.30, 6.0), (f * 4.01, 0.16, 9.0), (f * 5.9, 0.08, 15.0)], 2.2, 1.0, 0.10, 6623 + 7 * b + k)
            put(x, n, 0.02 + e * (6 * b + k) + r.uniform(0, 0.012), (1.0 if k == 0 else 0.55 if k == 3 else 0.42) * r.uniform(0.88, 1.0))
    return inside(x, 1.0, 5200, 0.26, 6624)


def goat_chew(secs=2.963):
    """He chews: once every 0.7407 s from 0.10. Loop."""
    r = np.random.default_rng(6625)
    x = np.zeros(int(SR * secs))
    for k in range(4):
        n = int(SR * 0.22)
        v = np.arange(n) / n
        put(x, band(r.normal(size=n), 350, 3000) * np.abs(np.sin(PI * v)) ** 1.4 * (0.6 + 0.4 * np.abs(np.sin(2 * PI * 6 * v))), 0.10 + 0.7407 * k)
        put(x, _crust(r, 0.25, 0.16), 0.17 + 0.7407 * k, 0.5), put(x, _eyewet(r), 0.36 + 0.7407 * k, 0.4)
    return np.stack([x, np.roll(x, 60)], 1)


def _eyewet(r):
    n = int(SR * 0.05)
    v = np.arange(n) / n
    return np.sin(2 * PI * np.cumsum(500 + 900 * v) / SR) * np.sin(PI * v) * 0.35 + band(r.normal(size=n), 1500, 5000) * np.sin(PI * v) * 0.3


def _snowstep(r, hoof, force=1.0):
    n = int(SR * 0.5)
    x = np.zeros(n)
    y = _squash(r, 0.34 if not hoof else 0.20, 1.0)
    put(x, y, 0.0, 1.0 if not hoof else 0.75)
    k = int(SR * 0.20)
    put(x, band(r.normal(size=k), 60, 320) * np.exp(-np.arange(k) / SR * 22) * (5.0 if not hoof else 3.0), 0.004)
    if hoof:                                                    # it is narrower, and there is horn under it
        put(x, modes([(930, 1.0, 60), (1720, 0.6, 85), (2650, 0.3, 110)], 0.10, 0.8, 0.4, int(r.integers(1 << 30))), 0.012, 0.55)
    return force * x


def print_shoe(secs=1.0):
    r = np.random.default_rng(6626)
    x = np.zeros(int(SR * secs))
    put(x, _snowstep(r, False), 0.02)
    return inside(x, 0.5, 2600, 0.20, 6627)


def print_hoof(secs=1.0):
    r = np.random.default_rng(6628)
    x = np.zeros(int(SR * secs))
    put(x, _snowstep(r, True), 0.02)
    return inside(x, 0.5, 3200, 0.20, 6629)


def odd_walk(secs=6.4):
    """Shoe, hoof, shoe, hoof: one every 0.64 s from 0.02, the shoe a little longer on the ground. Loop."""
    r = np.random.default_rng(6630)
    x = np.zeros(int(SR * (secs + 0.6)))
    for k in range(10):
        put(x, _snowstep(r, k % 2 == 1, r.uniform(0.85, 1.0)), 0.02 + 0.64 * k + (0.05 if k % 2 else 0))
    n = int(SR * secs)
    x[:len(x) - n] += x[n:]
    y = x[:n]
    return np.stack([y, np.roll(y, 70)], 1)


def felt_off(secs=1.3):
    """A felt hat comes off, politely: cloth 0.02, the band lets go 0.16, a small bow in a stiff coat to 0.9."""
    r = np.random.default_rng(6631)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.30)
    put(x, band(r.normal(size=n), 400, 3600) * np.abs(np.sin(PI * np.arange(n) / n)) ** 0.7 * 1.0, 0.02), put(x, _wood(r, 0.25, 0.8, 0.10), 0.16)
    n = int(SR * 0.62)
    put(x, band(r.normal(size=n), 250, 1800) * np.abs(np.sin(PI * np.arange(n) / n)) ** 1.5 * 0.7, 0.28)
    return inside(x, 0.4, 3600, 0.16, 6632)


GOTTSET = dict(gorge_day=(gorge_day, 0.50), snow_hush=(snow_hush, 0.45), toni_bell=(toni_bell, 0.70), bridge_fall=(bridge_fall, 0.92), one_night=(one_night, 0.95), card_steps=(card_steps, 0.65), card_bridge=(card_bridge, 0.75), card_back=(card_back, 0.65),
               card_goat=(card_goat, 0.62), card_town=(card_town, 0.70), hackbrett=(hackbrett, 0.62), goat_chew=(goat_chew, 0.60), print_shoe=(print_shoe, 0.80), print_hoof=(print_hoof, 0.80), odd_walk=(odd_walk, 0.75), felt_off=(felt_off, 0.62))


# ---------------------------------------------------------------- EP67: a path in the grass, a small house and big feet (PUNSOSET)
def path_night(secs=13.03):
    """A warm night: crickets left and right, a few frogs a field away, palm leaves that rub. Loop."""
    n = int(SR * (secs + 1.0))

    def one(r):
        x = 0.10 * _chirr(r, n / SR, 4300, 17, 0.55)[:n] + 0.07 * _chirr(r, n / SR, 5150, 23, 0.45)[:n] + 0.05 * _chirr(r, n / SR, 3480, 11, 0.40)[:n]
        x = x + 0.30 * _leaves_(r, n, 900, 5200) + 0.35 * band(r.normal(size=n), 60, 260) * _gust(r, n, 0.3)
        for _ in range(9):
            t0, f = r.uniform(0.3, secs - 1.0), r.uniform(330, 520)
            for k in range(int(r.integers(2, 5))):
                put(x, modes([(f, 1.0, 30), (f * 2.1, 0.5, 40), (f * 3.3, 0.2, 60)], 0.16, 1.0, 0.05, int(r.integers(1 << 30))), t0 + 0.21 * k, 0.045)
        return x
    return loop(wide(one, (6701, 6702)), 1.0)


def barrio_day(secs=13.03):
    """Noon heat: cicadas that swell, two birds, dry palm leaves, a pot lid somewhere. Loop."""
    n = int(SR * (secs + 1.0))
    t = np.arange(n) / SR

    def one(r):
        sw = 0.45 + 0.55 * np.abs(np.sin(2 * PI * t / 6.5 + r.uniform(0, 3)))
        x = 0.16 * band(r.normal(size=n), 5200, 8200) * (0.6 + 0.4 * np.sin(2 * PI * 41 * t)) * sw
        x = x + 0.34 * _leaves_(r, n, 1200, 6500) + 0.25 * band(r.normal(size=n), 80, 320)
        for _ in range(7):
            t0, f = r.uniform(0.3, secs - 1.2), r.uniform(2100, 3100)
            for k in range(int(r.integers(2, 4))):
                m = int(SR * 0.11)
                v = np.arange(m) / m
                put(x, np.sin(2 * PI * np.cumsum(f * (1 + 0.25 * np.sin(PI * v))) / SR) * np.abs(np.sin(PI * v)) ** 1.5, t0 + 0.16 * k, 0.10)
        put(x, modes([(1240, 1.0, 9), (2310, 0.6, 12), (3720, 0.3, 18)], 0.5, 1.0, 0.1, 6705), 8.4, 0.03)
        return x
    return loop(wide(one, (6703, 6704)), 1.0)


def _bam(midi, secs, force, seed):
    """A bamboo tube is tapped on its end: hollow, warm, soon over."""
    f = 440 * 2 ** ((midi - 69) / 12)
    y = modes([(f, 1.0, 7.5), (f * 2.02, 0.16, 14), (f * 2.76, 0.34, 22), (f * 5.4, 0.16, 42), (f * 8.1, 0.06, 70)], secs, force, 0.16, seed)
    n = min(len(y), int(SR * 0.10))
    y[:n] += force * 0.8 * band(np.random.default_rng(seed + 1).normal(size=n), max(60, f * 0.6), min(9000, f * 2.4)) * np.exp(-np.arange(n) / SR * 60)
    return y


_HOME = ((0, 0), (2, 1), (4, 2), (5, 4), (7, 2), (9, 1), (10, 2), (12, 4), (14, 5), (16, 4), (18, 2), (20, 1), (22, 0), (24, 1), (26, 2), (28, 4), (29, 2), (31, 1), (33, 2), (34, 0), (36, -1), (38, 0), (40, 2), (42, 4), (44, 5), (46, 7), (48, 5), (50, 4), (52, 2), (53, 4), (55, 2), (57, 1), (58, 0), (60, -1), (62, 0))
_FIVE = (0, 2, 4, 7, 9)


def _tune67(root, beat, secs, low, seed):
    """The same little tune for both houses: only the size of the tubes changes."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * secs))
    for k, d in _HOME:
        put(x, _bam(root + 12 * (d // 5) + _FIVE[d % 5], low, 1.0 if k % 8 == 0 else 0.72, seed + k), 0.02 + beat * k + r.uniform(0, 0.006))
    for k in range(0, 64, 4):
        put(x, _bam(root - 12 + (0, 7, 0, 9)[(k // 4) % 4], low * 1.2, 0.62, seed + 100 + k), 0.02 + beat * k + 0.004)
    return x


def tiny_tune(secs=10.6):
    """Somebody very small plays on straws: quick and high, beat 0.155 s from 0.02."""
    return inside(_tune67(79, 0.155, secs, 0.30, 6710), 0.4, 6500, 0.18, 6711)


def big_tune(secs=14.4):
    """The same tune on tubes as thick as trees: beat 0.42 s from 0.02 (its first half)."""
    return inside(_tune67(43, 0.42, secs, 1.60, 6712), 2.0, 1500, 0.34, 6713)


def tiny_door(secs=1.5):
    """A door as high as a thumb: latch at 0.04, hinges 0.12 to 0.75, it knocks against the wall at 0.80."""
    r = np.random.default_rng(6714)
    x = np.zeros(int(SR * secs))
    put(x, modes([(2600, 1.0, 60), (4100, 0.5, 80)], 0.12, 1.0, 0.4, 6715), 0.04, 0.8)
    put(x, _creak(r, 0.60, 620), 0.12, 0.55), put(x, _wood(r, 1.0, 1.5, 0.16), 0.80, 0.9)
    return inside(x, 0.35, 6500, 0.16, 6716)


def over_air(secs=3.0):
    """Something as big as a church goes over the roof: the air is pushed ahead (loudest at 1.35), leaves fly, the walls tick."""
    r = np.random.default_rng(6717)
    n = int(SR * secs)
    v = np.arange(n) / SR
    g = np.exp(-((v - 1.35) / 0.62) ** 2)
    x = (4.2 * band(r.normal(size=n), 38, 170) + 1.3 * band(r.normal(size=n), 170, 700) + 0.45 * _leaves_(r, n, 1500, 6000)) * g
    for q in (0.75, 1.02, 1.30, 1.62, 1.95):
        put(x, _wood(r, 0.8, r.uniform(0.7, 1.2), 0.16), q, 0.55)
    return inside(x, 0.9, 2600, 0.22, 6718)


def giant_down(secs=3.4):
    """And there it stands: a soft rubber sole of eight metres at 0.05; the house jumps, cups ring, the heel slaps after it at 0.62."""
    r = np.random.default_rng(6719)
    x = np.zeros(int(SR * secs))
    put(x, modes([(31, 1.0, 3.6), (47, 0.9, 5.0), (72, 0.55, 8.0), (118, 0.25, 13)], 2.4, 1.0, 0.0, 6720), 0.05, 1.5)
    n = int(SR * 1.2)
    put(x, band(r.normal(size=n), 45, 420) * np.exp(-np.arange(n) / SR * 5.5) * 3.2, 0.05)
    put(x, band(r.normal(size=n), 900, 4200) * np.exp(-np.arange(n) / SR * 4.0) * 0.18, 0.12)
    for q in (0.11, 0.17, 0.26, 0.38):
        put(x, _wood(r, 0.8, r.uniform(0.7, 1.3), 0.18), q, 0.6)
    for q in (0.14, 0.22, 0.31, 0.45, 0.60):
        put(x, modes([(r.uniform(2100, 3300), 1.0, 13), (r.uniform(4200, 5600), 0.5, 18)], 0.5, 1.0, 0.1, int(r.integers(1 << 30))), q, 0.07)
    m = int(SR * 0.5)
    put(x, band(r.normal(size=m), 130, 900) * np.exp(-np.arange(m) / SR * 15) * 2.0, 0.62)
    return inside(x, 1.2, 1900, 0.24, 6721)


def _flop(r, force=1.0):
    """A flip-flop: the foot comes down in the dust, then the sole claps against the heel."""
    x = np.zeros(int(SR * 0.42))
    n = int(SR * 0.09)
    put(x, band(r.normal(size=n), 220, 1700) * np.exp(-np.arange(n) / SR * 48) * 1.6, 0.0)
    put(x, band(r.normal(size=n), 700, 3800) * np.exp(-np.arange(n) / SR * 80) * 1.9, 0.21), put(x, modes([(410, 1.0, 60), (760, 0.6, 80)], 0.09, 0.8, 0.2, int(r.integers(1 << 30))), 0.21)
    return force * x


def flop_walk(secs=4.48):
    """My flip-flops on the dusty path: a step every 0.56 s from 0.02. Loop."""
    r = np.random.default_rng(6722)
    n = int(SR * secs)
    x = np.zeros(2 * n)
    for k in range(8):
        put(x, _flop(r, r.uniform(0.8, 1.0)), 0.02 + 0.56 * k)
    y = _round(x, n)
    return np.stack([y, np.roll(y, 70)], 1)


def rice_bite(secs=0.9):
    """One bite: dry grains between the teeth at 0.05, again at 0.36."""
    r = np.random.default_rng(6723)
    x = np.zeros(int(SR * secs))
    for t0, g in ((0.05, 1.0), (0.36, 0.7)):
        put(x, _crust(r, 0.6, 0.20), t0, g), put(x, _eyewet(r), t0 + 0.12, 0.4 * g)
    return inside(x, 0.2, 5200, 0.08, 6724)


def grass_up(secs=2.8):
    """The grass grows, or I shrink: rustling that gets deeper and closer until 2.1, joints of bamboo that stretch."""
    r = np.random.default_rng(6725)
    n = int(SR * secs)
    u = np.clip(np.arange(n) / SR / 2.1, 0, 1)
    g = u ** 1.3 * np.clip((secs - np.arange(n) / SR) / 0.6, 0, 1)
    x = (band(r.normal(size=n), 2600, 8000) * (1 - u) + 1.5 * band(r.normal(size=n), 500, 2400) * u) * g * (0.6 + 0.4 * np.abs(np.sin(2 * PI * np.cumsum(13 - 8 * u) / SR)))
    x = x + 0.55 * np.sin(2 * PI * np.cumsum(210 * 2 ** (-1.6 * u)) / SR) * g
    for k in range(7):
        put(x, _creak(r, 0.22, 430 - 45 * k), 0.25 + 0.27 * k, 0.30 + 0.05 * k)
    return inside(x, 0.7, 3600, 0.20, 6726)


def ice_down(secs=2.0):
    """A block of ice as high as his chest is set down in front of the door: 0.05, and it sings."""
    r = np.random.default_rng(6727)
    x = np.zeros(int(SR * secs))
    put(x, modes([(96, 1.0, 18), (171, 0.7, 24), (290, 0.4, 34)], 0.5, 1.0, 0.2, 6728), 0.05, 1.3)
    put(x, modes([(1318, 1.0, 5.0), (1975, 0.6, 6.5), (3950, 0.35, 9.0), (5274, 0.16, 13)], 1.6, 1.0, 0.0, 6729), 0.055, 0.34)
    for q in (0.09, 0.16, 0.30):
        put(x, modes([(r.uniform(2600, 4200), 1.0, 40)], 0.1, 1.0, 0.5, int(r.integers(1 << 30))), q, 0.15)
    return inside(x, 0.7, 5200, 0.20, 6730)


def fan_leaf(secs=4.8):
    """A fan of plaited leaf: to and fro, one stroke every 0.40 s from 0.02. Loop."""
    r = np.random.default_rng(6731)
    n = int(SR * secs)
    x = np.zeros(2 * n)
    m = int(SR * 0.36)
    v = np.arange(m) / m
    for k in range(12):
        put(x, band(r.normal(size=m), 180, 1500) * np.abs(np.sin(PI * v)) ** 2 * r.uniform(0.8, 1.0) + 0.25 * band(r.normal(size=m), 2200, 6000) * np.abs(np.sin(PI * v)) ** 5, 0.02 + 0.40 * k)
    return np.stack([_round(x, n), np.roll(_round(x, n), 80)], 1)


def moon_out(secs=2.6):
    """The moon goes out: the night holds its breath, a deep breath of air from above, 0.1 to 1.9."""
    r = np.random.default_rng(6732)
    n = int(SR * secs)
    v = np.arange(n) / SR
    g = np.clip(v / 0.9, 0, 1) ** 1.6 * np.clip((secs - v) / 0.9, 0, 1)
    x = (3.4 * band(r.normal(size=n), 34, 130) + 0.7 * band(r.normal(size=n), 130, 520)) * g + 0.5 * np.sin(2 * PI * np.cumsum(66 - 14 * np.clip(v / 1.6, 0, 1)) / SR) * g
    return inside(x, 1.4, 1200, 0.25, 6733)


def cap_ring(secs=1.0):
    """A bottle cap full of rice is set on stone: a tiny bell with a full belly, 0.02."""
    x = np.zeros(int(SR * secs))
    put(x, modes([(3150, 1.0, 22), (5230, 0.6, 30), (7900, 0.3, 44)], 0.4, 1.0, 0.3, 6740), 0.02), put(x, modes([(640, 1.0, 60), (980, 0.5, 70)], 0.1, 1.0, 0.3, 6741), 0.02, 0.7)
    return inside(x, 0.35, 7000, 0.16, 6742)


PUNSOSET = dict(path_night=(path_night, 0.50), barrio_day=(barrio_day, 0.45), tiny_tune=(tiny_tune, 0.62), big_tune=(big_tune, 0.80), tiny_door=(tiny_door, 0.70), over_air=(over_air, 0.90), giant_down=(giant_down, 0.95), flop_walk=(flop_walk, 0.70),
                rice_bite=(rice_bite, 0.70), grass_up=(grass_up, 0.75), ice_down=(ice_down, 0.80), fan_leaf=(fan_leaf, 0.55), moon_out=(moon_out, 0.85), cap_ring=(cap_ring, 0.55))


# ---------------------------------------------------------------- EP68, the parade
BEAT68, L68 = 0.537, 32 * 0.537                                 # the drums: 32 beats, then again


def _sparrows(r, n, many, force=1.0):
    x = np.zeros(n)
    for _ in range(many):
        t0 = r.uniform(0.2, n / SR - 0.8)
        for k in range(int(r.integers(2, 6))):
            m = int(SR * r.uniform(0.035, 0.070))
            u = np.arange(m) / m
            f = r.uniform(3300, 4600) * (1 + 0.22 * np.sin(PI * u) - 0.16 * u)
            put(x, np.sin(2 * PI * np.cumsum(f) / SR) * np.abs(np.sin(PI * u)), t0 + 0.13 * k + 0.02 * r.random(), 0.05 * force)
    return x


def street_day(secs=13.03):
    """A cold bright afternoon between brick houses: air, sparrows in a gutter, a city a long way off. Loop."""
    n = int(SR * (secs + 1.0))

    def one(r):
        return 0.55 * band(r.normal(size=n), 70, 420) * _gust(r, n, 0.45) + 0.10 * band(r.normal(size=n), 900, 3600) * _gust(r, n, 0.2) + _sparrows(r, n, 7)
    return loop(wide(one, (6801, 6802)), 1.0)


def bare_field(secs=11.03):
    """The same air with no walls round it: wind in dead grass, one bird far up. Loop."""
    n = int(SR * (secs + 1.0))

    def one(r):
        x = 0.40 * band(r.normal(size=n), 90, 500) * _gust(r, n, 0.25) + 0.42 * _leaves_(r, n, 1500, 7500) * _gust(r, n, 0.15)
        for t0 in (2.2, 2.9, 7.4):
            m = int(SR * 0.5)
            u = np.arange(m) / m
            put(x, np.sin(2 * PI * np.cumsum(1900 + 500 * np.sin(PI * u) - 350 * u) / SR) * np.abs(np.sin(PI * u)) ** 2, t0, 0.018)
        return x
    return loop(wide(one, (6811, 6812)), 1.0)


def _bassdrum(r, force=1.0, hz=1.0):
    """A big calfskin drum, hit with a ball of felt."""
    n = int(SR * 0.85)
    v = np.arange(n) / SR
    f = 74 * hz * (1 + 0.55 * np.exp(-v * 34))
    x = np.sin(2 * PI * np.cumsum(f) / SR) * np.exp(-v * 6.8) * 1.5
    x += modes([(118 * hz, 0.55, 12), (171 * hz, 0.34, 17), (236 * hz, 0.20, 24), (322 * hz, 0.12, 30)], 0.85, 1.0, 0.0, int(r.integers(1 << 30)))[:n]
    x += band(r.normal(size=n), 180, 1300) * np.exp(-v * 55) * 2.4
    return x * force


def _bars(put_one, tail=1.0):
    """32 beats that run into each other, and one second more, so that a cut anywhere stays in step."""
    n = int(SR * L68)
    x = np.zeros(n + int(SR * 2.0))
    put_one(x)
    x[: int(SR * 2.0)] += x[n:]
    return np.concatenate([x[:n], x[: int(SR * tail)]])


def march_drums():
    """Three big drums and the rims of three more: 32 beats of 0.537 s, the first one at 0."""
    r = np.random.default_rng(6820)

    def go(x):
        for b in range(32):
            q = b % 8
            f = (1.0, 0.55, 0.85, 0.55, 1.0, 0.80, 0.90, 0.0)[q]
            for k, hz in enumerate((1.0, 0.90, 1.14)):
                if f:
                    put(x, _bassdrum(r, f * (0.9 + 0.2 * r.random()), hz), max(0.0, b * BEAT68 + 0.012 * k * r.random()), 0.42)
            for h in ((0.5,) if q in (4, 5) else ()):           # one that runs to catch up
                put(x, _bassdrum(r, 0.60, 1.0), (b + h) * BEAT68, 0.5)
            for h in (0.0, 0.5, 0.75) if q % 2 else (0.5,):     # sticks on the hoops
                put(x, modes([(820, 1.0, 60), (1490, 0.7, 75), (2380, 0.4, 95)], 0.2, 1.0, 0.35, int(r.integers(1 << 30))), (b + h) * BEAT68 + 0.008 * r.random(), 0.085 * (1.0 if h == 0 else 0.7))
    x = _bars(go)
    y = inside(x, 1.3, 1700, 0.42, 6821)
    return y


def march_pipe():
    """A tune for wooden pipes, over the same 32 beats. Everybody knows it, nobody knows the words."""
    E, F, G, A, B_, D, Ds, B0 = 659.3, 740.0, 784.0, 880.0, 987.8, 587.3, 622.3, 493.9
    tune = ((B0, 1), (E, 1), (E, .5), (F, .5), (G, 1), (F, 1), (E, 1), (D, 1), (B0, 1), (B0, 1), (E, 1), (E, .5), (F, .5), (G, 1), (A, 1.5), (G, .5), (F, 2),
            (G, 1), (G, .5), (A, .5), (B_, 1), (A, 1), (G, 1), (E, 1), (F, 1), (D, 1), (E, .5), (F, .5), (G, 1), (F, .5), (E, .5), (Ds, 1), (E, 3), (0, 1))
    at, a, b = 0.0, [], []
    for f, k in tune:
        if f:
            a.append((at * BEAT68, k * BEAT68 * 0.86, f)), b.append((at * BEAT68 + 0.016, k * BEAT68 * 0.82, f * 1.0045))
        at += k
    out = []
    for q, sd in ((a, 6831), (b, 6832)):
        z = _pipe(q, L68 + 2.0, 0.10, sd)
        out.append(_bars(lambda x, z=z: put(x, z[: len(x)], 0.0, 1.0)))
    l, r = inside(out[0], 1.4, 3600, 0.34, 6833), inside(out[1], 1.4, 3600, 0.34, 6834)
    return l * np.array([0.8, 0.5]) + r * np.array([0.5, 0.8])


def streets_down(secs=2.6):
    """A street goes back into the ground: house after house, and then the grass stands up."""
    r = np.random.default_rng(6840)
    x = np.zeros(int(SR * (secs + 0.6)))
    n = int(SR * 1.5)
    u = np.arange(n) / n
    put(x, (band(r.normal(size=n), 40, 170) * 7 + band(r.normal(size=n), 240, 1500) * 1.3) * np.abs(np.sin(PI * u)) ** 0.6, 0.0, 0.50)
    for i, t0 in enumerate((0.05, 0.22, 0.36, 0.55, 0.70, 0.88, 1.12)):
        put(x, _thud(r, 1.0, 0.6), t0, 0.62 - 0.03 * i)
        put(x, _iron(r, 0.5, 0.5, 0.7 + 0.1 * i), t0 + 0.03, 0.10)
    m = int(SR * 1.0)
    w = np.arange(m) / m
    put(x, band(r.normal(size=m), 1400, 8000) * np.abs(np.sin(PI * w)) ** 1.4, 1.20, 0.9)
    return inside(x[: int(SR * secs)], 1.0, 2200, 0.25, 6841)


def globe_out(secs=1.1):
    """A street lamp gives up: a relay, the glass ticks, the hum runs down."""
    r = np.random.default_rng(6845)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = _iron(r, 0.9, secs, 0.55)[:n] * 0.8
    x = x + modes([(96, 1.0, 11), (150, 0.6, 16)], secs, 1.0, 0.2, 6846)[:n] * 0.9
    x += np.sign(np.sin(2 * PI * np.cumsum(120 * np.exp(-t * 1.6)) / SR)) * 0.10 * np.exp(-t * 4.5)
    for t0 in (0.16, 0.30, 0.55):
        put(x, _clink(r, 0.5), t0, 0.16)
    return inside(x, 1.0, 2600, 0.40, 6847)


def ice_tick(secs=3.4):
    """Ice that is still growing: it ticks, it sings a little, the iron under it groans."""
    r = np.random.default_rng(6850)
    n = int(SR * secs)
    x = 0.35 * _creak(r, secs, 210)[:n]
    for t0 in np.sort(r.uniform(0.0, secs - 0.5, 16)):
        put(x, modes([(r.uniform(2600, 5200), 1.0, 34), (r.uniform(5400, 7600), 0.6, 46)], 0.4, 1.0, 0.25, int(r.integers(1 << 30))), t0, r.uniform(0.10, 0.30))
    return inside(x, 1.2, 5200, 0.35, 6851)


def hop_down(secs=0.7):
    """Two rubber boots, a size too big, come down together."""
    r = np.random.default_rng(6855)
    x = np.zeros(int(SR * secs))
    for t0 in (0.004, 0.030):
        put(x, _thud(r, 0.7, 0.4), t0, 0.6)
        put(x, modes([(240, 1.0, 40), (520, 0.6, 55)], 0.25, 1.0, 0.4, int(r.integers(1 << 30))), t0, 0.5)
    m = int(SR * 0.10)
    u = np.arange(m) / m
    put(x, np.sin(2 * PI * np.cumsum(900 + 700 * u) / SR) * np.abs(np.sin(PI * u)), 0.05, 0.10)
    return inside(x, 0.5, 2600, 0.20, 6856)


def coat_by(secs=1.3):
    """A long wool coat goes past very close, and the boots under it."""
    r = np.random.default_rng(6860)
    n = int(SR * secs)
    u = np.arange(n) / n
    x = band(r.normal(size=n), 260, 2600) * np.abs(np.sin(PI * u)) ** 2.2 * (0.8 + 0.2 * np.sin(2 * PI * 9 * u)) * 1.6
    for t0 in (0.22, 0.72):
        put(x, _shoe(6861 + int(100 * t0), 0.8, 0.5), t0, 0.6)
    return np.stack([x * (1 - 0.7 * u), x * (0.3 + 0.7 * u)], 1)


def mitt_out(secs=0.9):
    """A wool mitten slides out of a hand."""
    r = np.random.default_rng(6865)
    n = int(SR * secs)
    u = np.arange(n) / n
    x = band(r.normal(size=n), 700, 4200) * np.interp(u, [0, 0.10, 0.45, 0.60, 1], [0, 0.5, 1.0, 0.1, 0]) * (0.7 + 0.3 * np.sin(2 * PI * 38 * u * (1 + u)))
    put(x, _thud(r, 0.25, 0.3), 0.50, 0.5)
    return np.stack([x, np.roll(x, 70)], 1)


def hand_in(secs=0.8):
    """And something small and warm slides into it."""
    r = np.random.default_rng(6870)
    n = int(SR * secs)
    x = np.zeros(n)
    m = int(SR * 0.16)
    u = np.arange(m) / m
    put(x, band(r.normal(size=m), 500, 2600) * np.abs(np.sin(PI * u)), 0.0, 0.55)
    put(x, _squash(r, 0.22, 0.8), 0.13, 0.9), put(x, _thud(r, 0.5, 0.35), 0.13, 0.8)
    m = int(SR * 0.30)
    u = np.arange(m) / m
    put(x, band(r.normal(size=m), 300, 1400) * np.abs(np.sin(PI * u)) ** 2, 0.30, 0.28)     # it closes
    return np.stack([x, np.roll(x, 60)], 1)


def two_home(step=0.463):
    """Two pairs of boots walk home over cold asphalt. One pair has something in it that taps. Loop."""
    r = np.random.default_rng(6875)
    n = int(SR * step * 16)
    x = np.zeros(2 * n)
    for i in range(16):
        t0 = i * step + 0.008 * r.random()
        put(x, _shoe(6880 + i, 0.9, 0.42), t0, 0.75)
        m = int(SR * 0.12)
        u = np.arange(m) / m
        put(x, band(r.normal(size=m), 1200, 5200) * (1 - u) * np.minimum(1, u * 9), t0 + 0.05 + 0.02 * r.random(), 0.22)
        put(x, modes([(1850, 1.0, 95), (3100, 0.7, 120), (690, 0.5, 70)], 0.12, 1.0, 0.3, int(r.integers(1 << 30))), t0 + 0.030, 0.20)
        put(x, modes([(2050, 1.0, 105), (3400, 0.6, 130)], 0.10, 1.0, 0.3, int(r.integers(1 << 30))), t0 + 0.085, 0.13)
    y = _round(x, n)
    return inside(np.concatenate([y, y]), 1.1, 2400, 0.30, 6876)[n:]


MARCHESET = dict(street_day=(street_day, 0.45), bare_field=(bare_field, 0.45), march_drums=(march_drums, 0.92), march_pipe=(march_pipe, 0.62), streets_down=(streets_down, 0.90), globe_out=(globe_out, 0.75), ice_tick=(ice_tick, 0.60), hop_down=(hop_down, 0.80),
                 coat_by=(coat_by, 0.70), mitt_out=(mitt_out, 0.55), hand_in=(hand_in, 0.70), two_home=(two_home, 0.70))


def _dynamo(r, v, hum=1.0, sand=1.0):
    """The little generator that rubs against a bicycle tire, and the tire on a sandy path. v: how fast, 1 = 2.8 metres a second, for every sample."""
    n = len(v)
    turn = np.cumsum(v * 1.333) / SR                             # turns of the wheel
    ph = 2 * PI * np.cumsum(232 * v * (1 + 0.007 * np.sin(2 * PI * turn) + 0.003 * np.sin(2 * PI * 3 * turn + 1))) / SR
    a = np.clip(v, 0, 3) ** 0.8
    y = a * (0.50 * np.sin(ph) + 0.36 * np.sin(2 * ph + 0.4) + 0.24 * np.sin(3 * ph + 1.1) + 0.12 * np.sin(5 * ph) + 0.07 * np.sin(8 * ph + 2)) * (0.86 + 0.14 * np.sin(2 * PI * turn))
    y = y + 1.5 * a * band(r.normal(size=n), 900, 2600) * (0.7 + 0.3 * np.sin(ph / 4)) * 0.55
    w = band(r.normal(size=n), 260, 3000) * 1.2 * np.clip(v, 0, 3) ** 0.9
    c = np.zeros(n)
    i = 0
    while i < n:                                                # grains of sand
        m = min(n - i, int(SR * 0.006))
        c[i:i + m] += r.uniform(0.2, 1.0) * r.normal(size=m) * np.exp(-np.arange(m) / SR * 900) * min(1.0, v[i] * 1.3)
        i += int(SR * r.exponential(1 / (30 + 60 * max(0.02, v[i])))) + 1
    return hum * y + sand * (0.55 * w + 0.60 * band(c, 700, 7000))


def dyn_ride(secs=9.0):
    """Riding: one steady hum."""
    r = np.random.default_rng(6901)
    x = _dynamo(r, np.ones(int(SR * secs)), 0.62, 1.0)
    return np.stack([x, np.roll(x, 70)], 1)


def dyn_stop(secs=2.4):
    """I stop: the hum sinks for 1.2 s and is gone; a last crunch of sand, a chain that settles."""
    r = np.random.default_rng(6902)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = _dynamo(r, 0.68 * np.clip(1 - t / 1.2, 0, 1), 0.70, 1.0)
    put(x, _crust(r, 0.55, 0.30), 1.12, 0.6), put(x, _iron(r, 0.10, 0.4, 1.5), 1.30), put(x, _iron(r, 0.05, 0.3, 1.8), 1.46)
    return np.stack([x, np.roll(x, 70)], 1)


def dyn_start(secs=3.2):
    """And off again: from nothing to full in one second."""
    r = np.random.default_rng(6903)
    t = np.arange(int(SR * secs)) / SR
    x = _dynamo(r, 0.96 * np.clip(t / 1.0, 0, 1), 0.66, 1.0)
    return np.stack([x, np.roll(x, 70)], 1)


def dyn_spin(secs=5.0):
    """A wheel held up and spun by hand: three slaps of a palm on rubber, 0.62 s apart from 0.02, and the hum climbs a step each time."""
    r = np.random.default_rng(6904)
    t = np.arange(int(SR * secs)) / SR
    v = np.zeros(len(t))
    for i in range(3):
        z = t - 0.02 - 0.62 * i
        k = np.clip(z / 0.30, 0, 1)
        v += np.where(z > 0, np.clip(1 - 0.16 * z, 0, 1) * k * k * (3 - 2 * k), 0)
    x = _dynamo(r, 0.42 * v, 0.85, 0.0)
    for i in range(3):
        at = 0.02 + 0.62 * i
        put(x, modes([(150, 1.0, 26), (320, 0.6, 38), (690, 0.25, 60)], 0.3, 0.8, 0.5, 6905 + i), at)
        m = int(SR * 0.24)
        q = np.arange(m) / m
        put(x, 1.6 * band(r.normal(size=m), 500, 3200) * np.sin(PI * q) ** 1.5 * 0.5, at + 0.01)
    k = 0
    turns = np.cumsum(0.42 * v * 1.333) / SR
    for i in range(1, len(t)):                                  # a spoke reflector ticks by
        if int(turns[i] * 3) > k:
            k = int(turns[i] * 3)
            put(x, _iron(r, 0.05, 0.12, 2.6), i / SR)
    return np.stack([x, np.roll(x, 70)], 1)


def _hummer(r, secs, hz, late=0.0):
    """Somebody hums with her mouth shut."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = hz * (1 + 0.0045 * np.sin(2 * PI * 4.7 * t + r.uniform(0, 6)) * np.clip((t - late - 0.8) / 1.2, 0, 1) + 0.004 * np.interp(t, np.linspace(0, secs, 9), r.uniform(-1, 1, 9)) - 0.020 * np.exp(-np.clip(t - late, 0, 99) * 5))
    ph = 2 * PI * np.cumsum(f) / SR
    y = sum(g * np.sin(k * ph + 0.7 * k) for k, g in ((1, 1.0), (2, 0.42), (3, 0.16), (4, 0.05), (5, 0.03)))
    y = y + 0.10 * band(r.normal(size=n), hz * 0.8, hz * 3.0)
    e = np.clip((t - late) / 0.9, 0, 1) * np.clip((secs - t) / 1.2, 0, 1)
    return y * e * e * (3 - 2 * e) * (0.86 + 0.14 * np.sin(2 * PI * 0.23 * t + r.uniform(0, 6)))


def fog_hum(secs=11.0):
    """Three women hum the note of my dynamo, one after the other: the note, a third over it, a fourth under it."""
    r = np.random.default_rng(6911)
    x = [_hummer(r, secs - 2.0, hz, late) for hz, late in ((232.0, 0.0), (276.0, 0.7), (174.0, 1.3))]
    m = int(SR * secs)
    out = np.zeros((m, 2))
    for y, (a, b) in zip(x, ((0.8, 0.8), (0.45, 1.0), (1.0, 0.45))):
        w = room(np.concatenate([y, np.zeros(m - len(y))]), 2.2, 1500, 0.55, 6912)[:m]
        out += w * np.array([a, b])[None]
    return out


def fog_rise(secs=5.0):
    """Fog comes up out of a hill: a long breath without a mouth, and something in it that is nearly a voice. It is fullest at 2.0."""
    r = np.random.default_rng(6913)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.interp(t, (0, 2.0, 3.0, secs), (0, 1, 0.7, 0)) ** 1.4
    x = 1.6 * band(r.normal(size=n), 160, 520) + 0.9 * band(r.normal(size=n), 700, 1300) * (0.6 + 0.4 * np.sin(2 * PI * 0.6 * t)) + 0.35 * band(r.normal(size=n), 2400, 6000)
    x = x * e
    for hz in (174.0, 232.0):
        x = x + 0.16 * _hummer(r, secs, hz, 0.8)[:n]
    return room(x, 2.4, 1800, 0.45, 6914)[:n]


def heath_fog(secs=13.03):
    """A heath at night in fog: nearly nothing. A little air low down, dry heather, a drop now and then. Loop."""
    def one(r):
        n = int(SR * (secs + 1.5))
        g = _gust(r, n, 0.35)
        x = 1.2 * band(r.normal(size=n), 70, 330) * g + 0.16 * band(r.normal(size=n), 1900, 5200) * g ** 2
        for k in range(5):
            put(x, 0.10 * modes([(r.uniform(900, 1500), 1.0, 34), (r.uniform(2000, 2900), 0.4, 60)], 0.2, 1.0, 0.1, int(r.integers(9999))), r.uniform(0.5, secs))
        return x
    y = np.stack([one(np.random.default_rng(6915)), one(np.random.default_rng(6916))], 1)
    return loop(y, 1.5)


def gate_kick(secs=3.2):
    """A boot against a field gate: the kick at 0.02, the iron latch jumps, the hinges complain and it swings away."""
    r = np.random.default_rng(6917)
    x = np.zeros(int(SR * secs))
    put(x, 2.2 * _thud(r, 1.0, 0.4), 0.02), put(x, _wood(r, 1.1, 0.75, 0.4), 0.022), put(x, _wood(r, 0.5, 1.2, 0.3), 0.075)
    for k, (at, g) in enumerate(((0.05, 0.8), (0.13, 0.45), (0.24, 0.25), (0.40, 0.12))):
        put(x, _iron(r, g, 0.7, 1.15 + 0.12 * k), at)
    put(x, _hinge(r, 1.25, 230, 360, 0.42), 0.20), put(x, _hinge(r, 0.7, 330, 250, 0.22), 1.50)
    put(x, _wood(r, 0.35, 0.8, 0.3), 2.10)
    return np.stack([x, np.roll(x, 60)], 1) * 0.8 + room(x, 1.4, 1500, 0.25, 6918)[:len(x)] * 0.3


def bike_set(secs=1.6):
    """A bicycle put against a wall indoors: the handlebar knocks at 0.02, spokes and chain answer, the bell gives half a ring."""
    r = np.random.default_rng(6919)
    x = np.zeros(int(SR * secs))
    put(x, _wood(r, 0.8, 1.1, 0.3), 0.02), put(x, _iron(r, 0.35, 0.5, 1.5), 0.03)
    for k in range(6):
        put(x, _iron(r, 0.16 * 0.75 ** k, 0.25, r.uniform(1.8, 2.8)), 0.06 + 0.055 * k)
    put(x, _bell(6920, 2350.0, 1.2, 1.0) * 0.10, 0.05)
    return inside(x, 0.8, 3600, 0.40, 6921)


def rink_air(secs=9.03):
    """An ice rink at the end of practice: a big cold hall, blades that scratch, a puck against the boards. Loop."""
    r = np.random.default_rng(6922)
    n = int(SR * (secs + 1.5))
    x = 0.30 * band(r.normal(size=n), 80, 260)
    y = np.zeros(n)
    for k in range(16):
        m = int(SR * r.uniform(0.22, 0.46))
        q = np.arange(m) / m
        put(y, r.uniform(0.35, 1.0) * band(r.normal(size=m), 2300, 8200) * np.abs(np.sin(PI * q ** 0.7)) ** 1.4, 0.3 + 0.60 * k + r.uniform(-0.08, 0.08))
    for at, g in ((1.9, 0.7), (4.8, 1.0), (4.98, 0.4), (7.7, 0.6)):
        put(y, _wood(r, g * 1.6, 0.8, 0.4), at)
    w = room(y, 2.6, 2600, 0.62, 6923)[:n]
    return loop(np.stack([x, np.roll(x, 900)], 1) + w, 1.5)


def skates_run(secs=4.2):
    """I run through heather with two skates on my back: a step every 0.30 s from 0.02, dry stalks, steel on steel."""
    r = np.random.default_rng(6924)
    x = np.zeros(int(SR * (secs + 0.6)))
    for i in range(int(secs / 0.30)):
        at = 0.02 + 0.30 * i
        put(x, 1.3 * _thud(r, 0.9, 0.22), at)
        m = int(SR * 0.22)
        put(x, 1.1 * band(r.normal(size=m), 1300, 7000) * np.exp(-np.arange(m) / SR * 15), at + 0.01)
        put(x, _iron(r, 0.10 + 0.05 * (i % 2), 0.22, 2.0 + 0.3 * (i % 2)), at + 0.10)
    x = x[:int(SR * secs)]
    return np.stack([x, np.roll(x, 60)], 1)


WITTESET = dict(dyn_ride=(dyn_ride, 0.60), dyn_stop=(dyn_stop, 0.65), dyn_start=(dyn_start, 0.62), dyn_spin=(dyn_spin, 0.80), fog_hum=(fog_hum, 0.60), fog_rise=(fog_rise, 0.65), heath_fog=(heath_fog, 0.45), gate_kick=(gate_kick, 0.88),
                bike_set=(bike_set, 0.75), rink_air=(rink_air, 0.55), skates_run=(skates_run, 0.75))


# ---------------------------------------------------------------- EP70: the bathhouse
def bath_night(secs=13.03):
    """A winter night by the woods: hardly any wind, snow that takes every sound, a fire somewhere inside logs, one branch that lets its snow go. Loop."""
    r = np.random.default_rng(7001)
    n = int(SR * (secs + 1.5))
    x = 0.55 * band(r.normal(size=n), 90, 420) * _gust(r, n, 0.35) + 0.16 * band(r.normal(size=n), 900, 3200) * _gust(r, n, 0.2)
    y = np.zeros(n)
    for _ in range(26):                                         # the fire, through a wall
        put(y, _wood(r, r.uniform(0.05, 0.22), r.uniform(1.2, 2.4), 0.12), r.uniform(0.1, secs))
    m = int(SR * 0.9)
    put(y, 1.5 * band(r.normal(size=m), 200, 1500) * np.exp(-np.arange(m) / SR * 5) * np.minimum(1, np.arange(m) / SR / 0.12), 8.2)
    w = room(y, 1.4, 1700, 0.5, 7002)[:n]
    return loop(np.stack([x, np.roll(x, 700)], 1) + 1.3 * w, 1.5)


def bath_dark(secs=10.03):
    """Inside, in the dark: warm wet wood, a drop on hot stones, and something large that breathes through hair. Loop."""
    r = np.random.default_rng(7003)
    n = int(SR * (secs + 1.0))
    t = np.arange(n) / SR
    ph = (t % 5.015) / 5.015
    g = np.where(ph < 0.40, np.sin(PI * np.clip(ph / 0.40, 0, 1)) ** 1.6, 0.8 * np.sin(PI * np.clip((ph - 0.48) / 0.46, 0, 1)) ** 1.3)
    lo = np.where(ph < 0.44, 1.0, 0.0)
    b = 1.5 * band(r.normal(size=n), 150, 620) * g * (0.6 + 0.4 * lo) + 0.7 * band(r.normal(size=n), 700, 1900) * g * lo + 0.9 * band(r.normal(size=n), 55, 140) * g
    x = 0.20 * band(r.normal(size=n), 60, 240) + b
    y = np.zeros(n)
    for at in (2.2, 6.1, 8.9):                                  # a drop, and the stones hiss
        put(y, _drop(int(at * 10), 900, 0.5) * 0.35, at)
        m = int(SR * 0.7)
        put(y, 0.5 * band(r.normal(size=m), 2600, 8000) * np.exp(-np.arange(m) / SR * 6), at + 0.05)
    w = room(y, 1.1, 2600, 0.5, 7004)[:n]
    return loop(np.stack([x, np.roll(x, 500)], 1) + w, 1.0)


def bath_open(secs=2.8):
    """The low door gives way inwards: wood on wood, no iron, then warm air."""
    r = np.random.default_rng(7005)
    n = int(SR * secs)
    x = np.zeros(n)
    put(x, _wood(r, 0.9, 0.62, 0.4), 0.02)
    put(x, _creak(r, 1.5, 128) * 1.5, 0.12)
    put(x, _creak(r, 1.0, 172) * 0.7, 0.75)
    v = np.arange(n) / SR
    x += 0.35 * band(r.normal(size=n), 220, 900) * np.clip((v - 0.3) / 0.9, 0, 1) * np.clip((secs - v) / 1.0, 0, 1)
    return inside(x, 0.9, 2300, 0.32, 7006)


def bath_shut(secs=2.8):
    """The same door, by itself: a slow creak that stops just before, and a soft knock at 1.70 s."""
    r = np.random.default_rng(7007)
    x = np.zeros(int(SR * secs))
    put(x, _creak(r, 1.35, 150) * 1.2, 0.02)
    put(x, _wood(r, 1.5, 0.58, 0.5), 1.70), put(x, 2.2 * _thud(r, 0.8, 0.3), 1.70), put(x, _wood(r, 0.35, 1.3, 0.2), 1.79)
    return inside(x, 0.9, 2300, 0.34, 7008)


def palm_big(secs=1.7):
    """A hand as wide as a plate is laid on somebody's back: linen, a chest that answers, long hair that settles. Contact at 0.10."""
    r = np.random.default_rng(7009)
    n = int(SR * secs)
    x = np.zeros(n)
    put(x, 6.0 * _thud(r, 1.0, 0.45), 0.10), put(x, modes([(74, 1.0, 16), (121, 0.7, 20), (188, 0.3, 30)], 0.5, 1.0, 0.1, 7010) * 0.9, 0.10)
    m = int(SR * 0.9)
    v = np.arange(m) / SR
    put(x, 1.1 * band(r.normal(size=m), 1100, 5200) * (np.exp(-v * 9) + 0.30 * np.sin(PI * np.clip(v / 0.9, 0, 1)) ** 2 * (0.6 + 0.4 * np.sin(2 * PI * 7 * v))), 0.09)
    return np.stack([x, np.roll(x, 60)], 1)


def palm_kid(secs=1.0):
    """The same with a small hand. Contact at 0.08."""
    r = np.random.default_rng(7011)
    x = np.zeros(int(SR * secs))
    put(x, 4.2 * _thud(r, 0.6, 0.25), 0.08), put(x, modes([(142, 1.0, 26), (230, 0.6, 34)], 0.3, 0.7, 0.1, 7012) * 0.5, 0.08)
    m = int(SR * 0.5)
    v = np.arange(m) / SR
    put(x, 0.9 * band(r.normal(size=m), 1800, 6800) * (np.exp(-v * 13) + 0.18 * np.sin(PI * v / 0.5) ** 2), 0.07)
    return np.stack([x, np.roll(x, 60)], 1)


def broom_gone(secs=2.4):
    """A birch broom is picked up (0.05) and drawn over boards into the dark."""
    r = np.random.default_rng(7013)
    n = int(SR * secs)
    v = np.arange(n) / SR
    x = np.zeros(n)
    put(x, _clatter(r, 0.45, 0.05, 0.25), 0.04)
    k = np.clip((v - 0.35) / 0.25, 0, 1) * np.clip((2.0 - v) / 0.9, 0, 1)
    x += (1.4 * band(r.normal(size=n), 1500, 7600) * (0.45 + 0.55 * np.abs(band(r.normal(size=n), 5, 22)) * 5) + 0.7 * band(r.normal(size=n), 300, 1100)) * k
    return inside(x, 0.7, 3600, 0.22, 7014)


def sew_run(secs=6.0):
    """Wool goes through linen, again and again, quicker and quicker."""
    r = np.random.default_rng(7015)
    x = np.zeros(int(SR * (secs + 0.5)))
    at, k = 0.02, 0
    while at < secs - 0.2:
        m = int(SR * r.uniform(0.085, 0.14))
        u = np.arange(m) / m
        f = 900 + 1500 * u
        put(x, (band(r.normal(size=m), 1200, 6500) * 0.9 + 0.28 * np.sin(2 * PI * np.cumsum(f) / SR) * band(r.normal(size=m), 20, 200) * 3) * np.sin(PI * u) ** 1.2, at, r.uniform(0.7, 1.0))
        put(x, _wood(r, 0.13, 2.6, 0.05), at - 0.01 if at > 0.01 else at)
        at += max(0.085, 0.26 * 0.955 ** k)
        k += 1
    x = x[:int(SR * secs)]
    return np.stack([x, np.roll(x, 240)], 1)


def steam_in(secs=3.4):
    """Warm air that leaves a room and goes into somebody: a breath that only goes in. Ends at 2.7 with nothing."""
    r = np.random.default_rng(7017)
    n = int(SR * secs)
    v = np.arange(n) / SR
    g = np.clip(v / 2.6, 0, 1) ** 2.2 * (v < 2.72) * np.minimum(1, np.maximum(0, 2.72 - v) / 0.03)
    c = 0.5 + 0.5 * np.clip(v / 2.7, 0, 1)
    x = (1.2 * band(r.normal(size=n), 240, 1100) + 0.9 * band(r.normal(size=n), 1100, 4200) * c + 0.6 * band(r.normal(size=n), 60, 160)) * g
    put(x, 2.0 * _thud(r, 0.7, 0.4), 2.70)
    return inside(x, 1.2, 2600, 0.30, 7018)


def logs_gone(secs=2.6):
    """A wall of firewood, taken away armful after armful, a winter in two seconds."""
    r = np.random.default_rng(7019)
    x = np.zeros(int(SR * (secs + 0.5)))
    at, k = 0.02, 0
    while at < 2.15:
        put(x, _wood(r, r.uniform(0.5, 1.0), r.uniform(0.75, 1.5), 0.16), at)
        if k % 3 == 0:
            put(x, 1.6 * _thud(r, 0.7, 0.2), at)
        at += r.uniform(0.045, 0.10)
        k += 1
    x = x[:int(SR * secs)]
    return inside(x, 0.5, 4200, 0.18, 7020)


def frost_walk(secs=4.2):
    """Hoarfrost creeps over black logs: hundreds of dry little ticks, a log that cracks at 2.3."""
    r = np.random.default_rng(7021)
    x = np.zeros(int(SR * secs))
    for _ in range(420):
        at = r.uniform(0.02, secs - 0.3)
        put(x, _glassy(int(r.integers(1 << 20)), 0.07, 0.3) * r.uniform(0.02, 0.13), at)
    put(x, _wood(r, 1.5, 0.9, 0.35), 2.30), put(x, 1.6 * _thud(r, 0.9, 0.3), 2.30)
    return inside(x, 1.3, 5200, 0.34, 7022)


def spring_day(secs=12.03):
    """Grass, birch leaves, small birds, linen that moves on a line. Loop."""
    r = np.random.default_rng(7023)
    n = int(SR * (secs + 1.5))
    x = 0.50 * _leaves_(r, n, 1800, 7600) + 0.35 * band(r.normal(size=n), 160, 600) * _gust(r, n, 0.3)
    y = _sparrows(r, n, 9, 0.8)
    for at in (1.2, 4.4, 7.1, 9.6):
        m = int(SR * 0.42)
        v = np.arange(m) / m
        put(x, 1.1 * band(r.normal(size=m), 260, 2200) * np.sin(PI * v) ** 0.8 * (0.4 + 0.6 * np.abs(np.sin(2 * PI * 5 * v))), at, r.uniform(0.5, 0.9))
    w = room(y, 0.9, 6000, 0.35, 7024)[:n]
    return loop(np.stack([x, np.roll(x, 900)], 1) + 0.8 * w, 1.5)


def pane_palm(secs=1.6):
    """A palm on a frozen window: the ice gives a little under it (0.04), and cracks finely."""
    r = np.random.default_rng(7025)
    x = np.zeros(int(SR * secs))
    put(x, 2.4 * _thud(r, 0.5, 0.2), 0.04), put(x, _crust(r, 0.5, 0.35), 0.05)
    for _ in range(60):
        put(x, _glassy(int(r.integers(1 << 20)), 0.06, 0.3) * r.uniform(0.02, 0.12), 0.06 + 1.2 * r.random() ** 2)
    return inside(x, 0.5, 5200, 0.22, 7026)


def pane_thaw(secs=2.4):
    """The hole in the ice grows: a crackle that runs outwards along five fingers, and drops."""
    r = np.random.default_rng(7027)
    x = np.zeros(int(SR * secs))
    for k in range(300):
        u = r.random()
        put(x, _glassy(int(r.integers(1 << 20)), 0.08, 0.35) * r.uniform(0.04, 0.20) * (1 - 0.6 * u), 0.03 + 1.25 * u)
    m = int(SR * 1.3)
    v = np.arange(m) / m
    put(x, 0.8 * band(r.normal(size=m), 1800, 7000) * np.sin(PI * v ** 0.6) ** 1.2, 0.02)
    for at in (1.35, 1.72, 1.98):
        put(x, _drop(int(at * 100), 1250, 0.4) * 0.35, at)
    return inside(x, 0.6, 5200, 0.25, 7028)


def ash_rub(secs=2.0):
    """Two hands rub themselves with cold ash: 0.05, 0.45, 0.85, 1.25."""
    r = np.random.default_rng(7029)
    x = np.zeros(int(SR * secs))
    for k in range(4):
        m = int(SR * 0.34)
        v = np.arange(m) / m
        put(x, (band(r.normal(size=m), 900, 5200) + 0.6 * band(r.normal(size=m), 250, 900)) * np.sin(PI * v) ** 1.1 * (0.7 + 0.3 * np.abs(np.sin(2 * PI * 9 * v))), 0.05 + 0.40 * k)
    return inside(x, 0.6, 3200, 0.22, 7030)


def _gusli(midi, secs, force, seed):
    """One string of a small wing-shaped harp: bright at the finger, then a long soft ring with the neighbours humming along."""
    f = 440 * 2 ** ((midi - 69) / 12)
    y = modes([(f, 1.0, 1.7), (f * 2.003, 0.55, 2.6), (f * 3.01, 0.34, 3.8), (f * 4.03, 0.18, 5.5), (f * 5.06, 0.10, 8), (f * 0.5, 0.10, 1.4)], secs, force, 0.10, seed)
    return y


def bath_song(secs=18.0):
    """Ours: a slow round for a small harp, in A minor, like something hummed while one waits. A bar is 2.4 s; it ends open."""
    x = np.zeros(int(SR * (secs + 3.0)))
    q = 0.60
    tune = [(0, 69, 0.9), (2, 72, 0.7), (3, 71, 0.6), (4, 69, 0.8), (6, 64, 0.7), (8, 67, 0.8), (10, 69, 0.6), (11, 67, 0.6), (12, 64, 0.8), (16, 69, 0.8), (18, 72, 0.7), (19, 74, 0.6), (20, 72, 0.7), (21, 71, 0.6), (22, 69, 0.7), (24, 68, 0.8), (26, 64, 0.6)]
    low = [(0, 45), (4, 41), (8, 43), (12, 40), (16, 45), (20, 41), (24, 40)]
    for k, (b, m, g) in enumerate(tune):
        put(x, _gusli(m, 3.4, g, 7040 + k), 0.02 + b * q)
    for k, (b, m) in enumerate(low):
        put(x, _gusli(m + 12, 4.0, 0.55, 7070 + k), 0.02 + b * q), put(x, _gusli(m, 4.0, 0.40, 7080 + k), 0.05 + b * q)
        put(x, _gusli(m + 19, 3.0, 0.22, 7090 + k), 0.02 + (b + 2) * q)
    x = x[:int(SR * secs)]
    x *= np.minimum(1, (len(x) - np.arange(len(x))) / (SR * 0.8))
    return inside(x, 1.8, 3400, 0.36, 7099)


BANYASET = dict(bath_night=(bath_night, 0.45), bath_dark=(bath_dark, 0.55), bath_open=(bath_open, 0.75), bath_shut=(bath_shut, 0.78), palm_big=(palm_big, 0.88), palm_kid=(palm_kid, 0.80), broom_gone=(broom_gone, 0.65), sew_run=(sew_run, 0.55),
                steam_in=(steam_in, 0.72), logs_gone=(logs_gone, 0.75), frost_walk=(frost_walk, 0.62), spring_day=(spring_day, 0.50), pane_palm=(pane_palm, 0.65), pane_thaw=(pane_thaw, 0.65), ash_rub=(ash_rub, 0.60), bath_song=(bath_song, 0.80))


def _oudish(midi, secs, force, seed):
    """A short-necked lute with a skin of wood: dry, dark, a quill on gut in pairs."""
    f = 440 * 2 ** ((midi - 69) / 12)
    t = np.arange(int(SR * secs)) / SR
    r = np.random.default_rng(seed)
    x = np.zeros(len(t))
    for d in (1.0, 1.0021):                                     # the two strings of a course never quite agree
        x += sum(np.sin(2 * PI * f * d * k * (1 + 0.00004 * k * k) * t + r.uniform(0, 6)) * abs(math_sin(0.55 * k)) / k ** 0.95 * np.exp(-t * (2.0 + 0.95 * k) * (f / 180) ** 0.45) for k in range(1, 18) if f * d * k < 9500)
    x += 0.55 * band(r.normal(size=len(t)), 900, 4200) * np.exp(-t * 160)
    x += 0.35 * modes([(118, 1.0, 16), (236, 0.7, 22), (410, 0.3, 34)], secs, 1.0, 0.0, seed)[: len(t)]
    return force * x * np.minimum(1, t / 0.0015) * np.clip((secs - t) / 0.06, 0, 1)


Q71 = 0.24                                                      # an eighth
TUNE71 = [(0, 62, 1.0), (2, 65, .7), (3, 67, .7), (4, 69, .95), (6, 67, .6), (7, 65, .6), (8, 67, .9), (10, 64, .6), (11, 65, .6), (12, 62, .9), (14, 69, .7), (15, 72, .7),
          (16, 74, 1.0), (18, 72, .7), (19, 70, .7), (20, 69, .95), (22, 67, .6), (23, 65, .6), (24, 64, .9), (26, 67, .6), (27, 65, .6), (28, 62, .95), (30, 57, .6), (31, 60, .6)]


def _tune71(half, secs):
    """Ours, eight little bars in D. half: every second note is missing, and the bass with it."""
    x = np.zeros(int(SR * (secs + 3)))
    r = np.random.default_rng(7101)
    for rnd in range(2):
        for i, (b, m, g) in enumerate(TUNE71):
            if half and i % 2:
                continue
            put(x, _oudish(m, 1.5, 0.80 * g, 7102 + i + 40 * rnd), 0.02 + (b + 32 * rnd) * Q71 + r.uniform(0, 0.010))
        for i, m in enumerate((38, 45, 43, 38, 46, 45, 40, 38)):
            if half and i % 2:
                continue
            put(x, _oudish(m, 2.2, 0.85, 7180 + i), 0.02 + (4 * i + 32 * rnd) * Q71)
            if not half:
                put(x, _oudish(m + 12, 1.2, 0.35, 7190 + i), 0.02 + (4 * i + 2 + 32 * rnd) * Q71)
    return inside(x[:int(SR * secs)], 0.8, 3600, 0.24, 7199)


def oud_whole(secs=15.36):
    """The tune as it should be: 64 eighths of 0.24 s from 0.02."""
    return _tune71(False, secs)


def oud_half(secs=15.36):
    """The same bars with every second note gone."""
    return _tune71(True, secs)


def _hop71(r, force=1.0, sand=1.0):
    """One sandal comes down flat with a whole weight on it, and sand settles after it."""
    x = np.zeros(int(SR * 0.62))
    n = int(SR * 0.40)
    v = np.arange(n) / SR
    put(x, 5.0 * _thud(r, 0.7, 0.3), 0.0, 0.8), put(x, modes([(188, 1.0, 40), (420, 0.7, 60), (980, 0.4, 90)], 0.2, 0.8, 0.4, int(r.integers(1, 9999))), 0.0, 0.55)
    put(x, band(r.normal(size=n), 1400, 7000) * (np.exp(-v * 34) * 1.2 + sand * 0.35 * np.exp(-((v - 0.13) / 0.07) ** 2)), 0.004)
    return x * force


def hop_three(secs=1.7):
    """He goes away on one foot: 0.34, 0.68 and 1.02, and no second foot in between."""
    r = np.random.default_rng(7110)
    x = np.zeros(int(SR * secs))
    for i, a in enumerate((0.34, 0.68, 1.02)):
        put(x, _hop71(r, 1.0 - 0.14 * i), a)
    return inside(x, 0.35, 3400, 0.22, 7111)[:int(SR * secs)]


def hop_one(secs=0.9):
    """One hop. Down at 0.40; the cloth and the push before it."""
    r = np.random.default_rng(7112)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.30)
    put(x, 0.5 * band(r.normal(size=n), 700, 3800) * np.sin(PI * np.arange(n) / n) ** 2, 0.06), put(x, _hop71(r, 1.0), 0.40)
    return inside(x, 0.35, 3400, 0.20, 7113)[:int(SR * secs)]


def sand_run(secs=6.0):
    """Fine sand runs out of something and lands on its own little heap. Loop."""
    r = np.random.default_rng(7114)
    n = int(SR * (secs + 0.5))
    t = np.arange(n) / SR
    g = np.interp(t, np.linspace(0, secs + 0.5, 60), r.uniform(0.6, 1.0, 60))
    x = 0.9 * band(r.normal(size=n), 3200, 9500) * g + 0.5 * band(r.normal(size=n), 900, 2600) * g ** 2
    for _ in range(900):
        m = int(SR * r.uniform(0.001, 0.004))
        put(x, band(r.normal(size=m + 40), 2500, 9000)[:m] * np.linspace(1, 0, m), r.uniform(0, secs + 0.4), r.uniform(0.5, 2.2))
    x = loop(x, 0.5)[:int(SR * secs)]
    return np.stack([x, np.roll(x, 70)], 1)


def glass_tip(secs=1.6):
    """Two fingertips meet a cold mirror where there should be a hand: 0.05 and 0.62, and the wooden frame answers."""
    x = np.zeros(int(SR * secs))
    r = np.random.default_rng(7115)
    for a, g in ((0.05, 1.0), (0.62, 0.7)):
        put(x, _glassy(7116, 0.9, 0.8), a, 0.55 * g), put(x, 2.5 * _thud(r, 0.5, 0.15), a, 0.6 * g), put(x, modes([(640, 1.0, 40), (1500, 0.6, 60)], 0.2, 0.8, 0.5, 7117), a, 0.8 * g)
        put(x, modes([(171, 1.0, 18), (259, 0.5, 24)], 0.5, 0.8, 0.1, 7118), a + 0.012, 0.35 * g)
    return inside(x, 0.5, 4200, 0.20, 7119)[:int(SR * secs)]


def grip_pull(secs=1.5):
    """A hand shuts (0.10) and pulls: skin, a sleeve drawn tight (0.18 to 0.6), feet that slide on grit."""
    r = np.random.default_rng(7120)
    x = np.zeros(int(SR * secs))
    put(x, 5.0 * _thud(r, 0.6, 0.2), 0.10, 0.9)
    m = int(SR * 0.12)
    put(x, band(r.normal(size=m), 700, 3600) * np.exp(-np.arange(m) / SR * 30) * 1.6, 0.10)
    m = int(SR * 0.45)
    w = np.arange(m) / m
    put(x, band(r.normal(size=m), 500, 2600) * np.sin(PI * w) ** 1 * (0.7 + 0.3 * np.sin(2 * PI * 31 * w)) * 1.1, 0.18)
    m = int(SR * 0.75)
    w = np.arange(m) / m
    put(x, band(r.normal(size=m), 1500, 7500) * np.interp(w, (0, 0.15, 0.6, 1), (0, 1, 0.5, 0)) * 0.8, 0.45)
    return inside(x, 0.4, 3200, 0.18, 7121)[:int(SR * secs)]


def wadi_lane(secs=13.0):
    """Late morning between mud walls: sparrows, doves far off, a hammer on tin two streets away, a warm draught. Loop."""
    r = np.random.default_rng(7122)
    n = int(SR * (secs + 1.0))
    t = np.arange(n) / SR
    y = []
    birds = _sparrows(r, n, 16, 0.55)
    dove = np.zeros(n)
    for a in (2.1, 2.75, 3.15, 8.4, 9.05, 9.45):
        m = int(SR * 0.42)
        w = np.arange(m) / SR
        put(dove, np.sin(2 * PI * (430 * w - 40 * w * w)) * np.sin(PI * np.arange(m) / m) ** 1 * 0.16, a)
    tin = np.zeros(n)
    for a in (5.0, 5.42, 5.86, 6.28, 11.2, 11.6, 12.05):
        put(tin, modes([(1240, 1.0, 16), (2210, 0.7, 22), (3480, 0.3, 30)], 0.4, 0.7, 0.2, 7123) * 0.10, a)
    for s in range(2):
        q = np.random.default_rng(7124 + s)
        g = 0.55 + 0.45 * np.interp(t, np.linspace(0, secs + 1, 12), q.uniform(0, 1, 12))
        y.append(3.2 * band(q.normal(size=n), 90, 420) * g * 0.30 + 0.22 * band(q.normal(size=n), 800, 2600) * g * 0.35 + np.roll(birds, 340 * s) + np.roll(dove, 500 * s) + np.roll(tin, 260 * s))
    y = [loop(q, 1.0)[:int(SR * secs)] for q in y]
    return np.stack(y, 1)


def oven_mud(secs=6.0):
    """A clay oven at work: fire down in a belly, bread that ticks. Loop."""
    r = np.random.default_rng(7130)
    n = int(SR * (secs + 0.6))
    g = np.interp(np.arange(n), np.linspace(0, n, 30), r.uniform(0.5, 1.0, 30))
    x = 5.0 * band(r.normal(size=n), 60, 260) * g + 0.35 * band(r.normal(size=n), 500, 2400) * g
    for _ in range(46):
        m = int(SR * r.uniform(0.002, 0.008))
        put(x, band(r.normal(size=m + 60), 900, 6500)[:m] * np.linspace(1, 0, m), r.uniform(0, secs), r.uniform(1.0, 5.0))
    x = loop(x, 0.6)[:int(SR * secs)]
    return np.stack([x, np.roll(x, 110)], 1)


def bread_down(secs=1.0):
    """A cloth full of flat bread is set down on the ground at 0.05."""
    r = np.random.default_rng(7131)
    x = np.zeros(int(SR * secs))
    put(x, 5.0 * _thud(r, 0.6, 0.3), 0.05, 0.8)
    m = int(SR * 0.5)
    v = np.arange(m) / SR
    put(x, band(r.normal(size=m), 600, 4200) * (np.exp(-v * 18) + 0.3 * np.exp(-((v - 0.2) / 0.08) ** 2)) * 1.1, 0.05)
    return inside(x, 0.3, 3200, 0.15, 7132)[:int(SR * secs)]


def run_mud(secs=3.0):
    """Sandals run over packed earth between high walls, one step every 0.27 from 0.02."""
    r = np.random.default_rng(7133)
    x = np.zeros(int(SR * (secs + 0.8)))
    for i in range(int(secs / 0.27)):
        put(x, _hop71(r, 0.62 + 0.10 * (i % 2), 0.5), 0.02 + 0.27 * i)
    y = inside(x, 0.6, 3000, 0.32, 7134)[:int(SR * secs)]
    return y * np.clip((secs - np.arange(len(y)) / SR) / 0.15, 0, 1)[:, None]


def stairs_mud(secs=2.0):
    """The same feet on clay steps inside a house: quicker, harder, every 0.19 from 0.02."""
    r = np.random.default_rng(7135)
    x = np.zeros(int(SR * (secs + 0.8)))
    for i in range(int(secs / 0.19)):
        put(x, _hop71(r, 0.62 + 0.10 * (i % 2), 0.12), 0.02 + 0.19 * i), put(x, modes([(150 + 9 * i, 1.0, 26), (320, 0.5, 40)], 0.25, 0.7, 0.2, 7136 + i), 0.02 + 0.19 * i, 0.30)
    y = inside(x, 0.7, 2800, 0.40, 7137)[:int(SR * secs)]
    return y * np.clip((secs - np.arange(len(y)) / SR) / 0.15, 0, 1)[:, None]


def home_mud(secs=10.0):
    """A cool room with thick walls: the street is far down, a pot simmers behind a door. Loop."""
    r = np.random.default_rng(7140)
    n = int(SR * (secs + 0.8))
    t = np.arange(n) / SR
    y = []
    pot = np.zeros(n)
    for _ in range(150):
        m = int(SR * r.uniform(0.02, 0.05))
        w = np.arange(m) / SR
        put(pot, np.sin(2 * PI * (r.uniform(240, 520) * w + 1800 * w * w)) * np.hanning(m), r.uniform(0, secs), r.uniform(0.05, 0.22))
    for s in range(2):
        q = np.random.default_rng(7141 + s)
        y.append(4.0 * band(q.normal(size=n), 60, 240) * 0.20 + band(q.normal(size=n), 400, 1500) * 0.05 + np.roll(pot, 210 * s))
    y = [loop(q, 0.8)[:int(SR * secs)] for q in y]
    return np.stack(y, 1)


WADISET = dict(oud_whole=(oud_whole, 0.80), oud_half=(oud_half, 0.80), hop_three=(hop_three, 0.78), hop_one=(hop_one, 0.78), sand_run=(sand_run, 0.50), glass_tip=(glass_tip, 0.75), grip_pull=(grip_pull, 0.80), wadi_lane=(wadi_lane, 0.50),
               oven_mud=(oven_mud, 0.55), bread_down=(bread_down, 0.70), run_mud=(run_mud, 0.75), stairs_mud=(stairs_mud, 0.75), home_mud=(home_mud, 0.45))


# ---------------------------------------------------------------- EP72: the last day of school
def _toy72(midi, secs, force, seed):
    """The school's little glockenspiel: a steel bar, a wooden beater, something slightly out of tune."""
    f = 440 * 2 ** ((midi - 69) / 12) * (1 + 0.0022 * math_sin(seed * 1.7))
    return modes([(f, 1.0, 3.6), (2.756 * f, 0.34, 7.5), (5.404 * f, 0.13, 15), (0.5 * f, 0.10, 9)], secs, force, 0.10, seed)


Q72 = 0.30                                                       # an eighth note
TUNE72 = [(0, 79, 1.0), (1, 76, .7), (2, 79, .9), (3, 81, .7), (4, 79, .9), (5, 76, .7), (6, 72, .9),
          (8, 77, 1.0), (9, 74, .7), (10, 77, .9), (11, 79, .7), (12, 77, .9), (13, 74, .7), (14, 71, .9),
          (16, 79, 1.0), (17, 76, .7), (18, 79, .9), (19, 84, .8), (20, 83, .9), (21, 81, .7), (22, 79, .7), (23, 77, .7),
          (24, 76, 1.0), (26, 74, .8), (28, 72, 1.0)]


def _tune72(secs, seven=False, slow=1.0):
    """Ours: a counting rhyme for a playground. seven: one note more than there are children, a little too low and a little too late."""
    x = np.zeros(int(SR * (secs + 4)))
    r = np.random.default_rng(7201)
    q = Q72 * slow
    for i, (b, m, g) in enumerate(TUNE72):
        put(x, _toy72(m, 2.2, 0.8 * g, 7202 + i), 0.02 + b * q + r.uniform(0, 0.012))
    for i, m in enumerate((60, 62, 60, 60)):
        for k, d in enumerate((0, 7)):
            put(x, _toy72(m + d, 2.6, 0.30, 7240 + 2 * i + k), 0.02 + (8 * i + 4 * k) * q)
    if seven:
        for b, m in ((7.18, 68), (15.18, 67), (30.4, 63)):
            put(x, _toy72(m, 3.0, 0.80, 7260 + int(b)), 0.02 + b * q)
    return inside(x[:int(SR * secs)], 1.7, 3400, 0.42, 7270)


def rhyme72(secs=11.5):
    return _tune72(secs)


def rhyme72b(secs=13.5):
    return _tune72(secs, True, 1.12)


def seven_notes(secs=4.6):
    """Six notes and one more: 0.02, then every 0.36 s; the seventh a breath late, at 2.42."""
    x = np.zeros(int(SR * (secs + 1)))
    for i, m in enumerate((72, 74, 76, 77, 79, 81)):
        put(x, _toy72(m, 1.8, 0.75, 7280 + i), 0.02 + 0.36 * i)
    put(x, _toy72(68, 3.2, 1.0, 7290), 2.42), put(x, _toy72(56, 3.2, 0.5, 7291), 2.42)
    return inside(x[:int(SR * secs)], 1.7, 3200, 0.42, 7292)


def _kids72(r, n, many, force=1.0):
    """Children far away, over a fence: only the vowels get this far."""
    x = np.zeros(n)
    for _ in range(many):
        m = int(SR * r.uniform(0.16, 0.42))
        u = np.arange(m) / m
        f = r.uniform(420, 720) * (1 + r.uniform(0.05, 0.35) * np.sin(PI * u * r.uniform(0.7, 1.2)) - 0.12 * u)
        ph = 2 * PI * np.cumsum(f) / SR
        v = sum(np.sin(k * ph) / k ** 1.3 for k in range(1, 7))
        c = r.uniform(900, 1700)
        v = band(v, 0.55 * c, 1.5 * c) * np.abs(np.sin(PI * u)) ** 0.8
        t0 = r.uniform(0.1, n / SR - 0.6)
        for k in range(int(r.integers(1, 3))):
            put(x, v, t0 + k * (m / SR + 0.07), 0.12 * force * r.uniform(0.3, 1.0))
    return x


def june_yard(secs=13.03):
    """A playground in June: sparrows, a breeze in big trees, children who play somewhere behind it."""
    def one(r):
        n = int(SR * (secs + 2))
        w = band(r.normal(size=n), 500, 3600) * 0.16 * _gust(r, n, 0.35)
        return w + _sparrows(r, n, 13, 0.9) + band(_kids72(r, n, 26, 1.3), 300, 2600)
    y = np.stack([one(np.random.default_rng(7300 + k)) for k in range(2)], 1)
    return loop(y, 2.0)[:int(SR * secs)]


def hall_sun(secs=12.03):
    """An empty school hall with the sun in it: boards that tick, a fly at the window, the yard very far off."""
    def one(r):
        n = int(SR * (secs + 2))
        x = band(r.normal(size=n), 70, 420) * 0.26 + band(_kids72(r, n, 9, 0.7) + _sparrows(r, n, 6, 0.5), 250, 1500) * 0.8
        for _ in range(7):
            put(x, _wood(r, 0.22, r.uniform(1.0, 1.5), 0.2), r.uniform(0.2, secs), 0.30)
        m = int(SR * 3.4)
        u = np.arange(m) / m
        f = 205 + 26 * np.interp(u, np.linspace(0, 1, 11), r.uniform(-1, 1, 11))
        z = 2 * (np.cumsum(f) / SR % 1.0) - 1
        put(x, band(z, 180, 2400) * np.abs(np.sin(PI * u)) ** 1.4 * np.interp(u, np.linspace(0, 1, 9), r.uniform(0.2, 1, 9)), r.uniform(1, 7), 0.050)
        return x
    y = np.stack([one(np.random.default_rng(7320 + k)) for k in range(2)], 1)
    return loop(y, 2.0)[:int(SR * secs)]


def rain_hall(secs=12.03):
    """The same hall on a wet day: rain on the roof high up and on the landing outside the open doors."""
    def one(r):
        n = int(SR * (secs + 2))
        g = 0.8 + 0.2 * _gust(r, n, 0.3)
        x = band(r.normal(size=n), 380, 2600) * 0.34 * g + band(r.normal(size=n), 2600, 8200) * 0.13 * g + band(r.normal(size=n), 60, 260) * 0.30
        for _ in range(230):
            put(x, _drop(int(r.integers(1, 1 << 30)), r.uniform(700, 2100), 0.6), r.uniform(0, secs + 1.2), r.uniform(0.02, 0.10))
        return x
    y = np.stack([one(np.random.default_rng(7340 + k)) for k in range(2)], 1)
    return loop(y, 2.0)[:int(SR * secs)]


def big_doors(secs=2.8):
    """Two tall school doors are pushed open: the bar at 0.04, long hinges, and at 1.40 they knock against the wall."""
    r = np.random.default_rng(7350)
    x = np.zeros(int(SR * secs))
    put(x, _iron(r, 0.8, 0.5, 0.9), 0.04), put(x, _wood(r, 0.8, 0.7, 0.4), 0.05)
    put(x, _hinge(r, 1.20, 150, 236, 0.55), 0.16), put(x, _hinge(r, 1.05, 118, 170, 0.45), 0.24)
    n = int(SR * 1.5)
    put(x, 0.7 * band(r.normal(size=n), 120, 900) * np.abs(np.sin(PI * np.arange(n) / n)) ** 1.5, 0.12)
    put(x, 2.2 * _thud(r, 0.6, 0.4), 1.40), put(x, _wood(r, 0.8, 0.62, 0.4), 1.40), put(x, _wood(r, 0.6, 0.70, 0.4), 1.47)
    return inside(x, 1.3, 2400, 0.42, 7351)[:int(SR * secs)]


def doors_slam72(secs=3.4):
    """They fall shut by themselves: both leaves at 0.06, and the whole hall answers."""
    r = np.random.default_rng(7355)
    x = np.zeros(int(SR * secs))
    put(x, 7.0 * _thud(r, 1.0, 0.6), 0.06), put(x, _wood(r, 1.6, 0.60, 0.6), 0.06), put(x, _wood(r, 1.2, 0.68, 0.5), 0.085), put(x, _iron(r, 0.9, 0.6, 0.8), 0.10), put(x, _iron(r, 0.35, 0.4, 1.3), 0.21)
    n = int(SR * 0.05)
    put(x, 1.2 * band(r.normal(size=n), 200, 2200) * np.linspace(0, 1, n) ** 2, 0.01)
    return inside(x, 2.2, 1900, 0.55, 7356)[:int(SR * secs)]


def shades_drawn(secs=3.2):
    """Something without weight is pulled away over boards: a long dry breath backwards, grows until 2.70 and is gone."""
    r = np.random.default_rng(7360)
    n = int(SR * secs)
    v = np.arange(n) / SR
    e = np.where(v < 2.70, (np.clip(v / 2.70, 0, 1)) ** 2.4, np.exp(-(v - 2.70) * 46))
    def one(k):
        q = np.random.default_rng(7361 + k)
        a = band(q.normal(size=n), 240, 1300) * (0.75 + 0.25 * np.sin(2 * PI * np.cumsum(5 + 9 * v / secs) / SR))
        b = band(q.normal(size=n), 1800, 6400) * 0.5
        lo = np.sin(2 * PI * np.cumsum(92 - 30 * v / secs) / SR) * 0.9
        return (a + b + lo) * e
    return np.stack([one(0), one(1)], 1)


def shade_slide(secs=2.4):
    """Six (seven) of them slide over the sill after their children: soft, like coats over a table. Fullest at 1.0."""
    r = np.random.default_rng(7364)
    x = np.zeros(int(SR * secs))
    for i in range(7):
        n = int(SR * r.uniform(0.9, 1.3))
        u = np.arange(n) / n
        put(x, band(r.normal(size=n), 500 + 80 * i, 2700) * np.abs(np.sin(PI * u)) ** 1.6 * (0.8 + 0.2 * np.sin(2 * PI * (7 + i) * u)), 0.10 + 0.12 * i, 0.40)
    return inside(x, 0.9, 2600, 0.35, 7365)[:int(SR * secs)]


def six_steps(secs=1.1):
    """Six children take one step, together (0.05), and the other foot (0.42)."""
    r = np.random.default_rng(7368)
    x = np.zeros(int(SR * secs))
    for at, g in ((0.05, 1.0), (0.42, 0.8)):
        for i in range(6):
            d = abs(float(r.normal(0, 0.012)))
            put(x, _shoe(7369 + 11 * i + int(at * 100), 0.55 * g, 0.5), at + d), put(x, 0.9 * _thud(r, 0.35, 0.3), at + d)
    return inside(x, 0.7, 2800, 0.30, 7380)[:int(SR * secs)]


def lamps_on72(secs=2.4):
    """A knob is pulled in a car across the yard (0.04), a second one (0.62), and the light arrives."""
    r = np.random.default_rng(7384)
    x = np.zeros(int(SR * secs))
    v = np.arange(int(SR * 1.7)) / SR
    for at, f in ((0.04, 98.0), (0.62, 110.0)):
        put(x, modes([(1900, 0.5, 90), (840, 1.0, 60), (260, 0.9, 40)], 0.2, 1.0, 0.7, int(at * 100) + 5), at)
        h = sum(np.sin(2 * PI * f * k * v + k) / k for k in (1, 2, 3, 5)) * np.exp(-v * 1.9) * np.minimum(1, v / 0.05)
        put(x, h, at + 0.03, 0.42)
    return inside(x, 1.1, 2600, 0.36, 7385)[:int(SR * secs)]


def squeeze72(secs=0.9):
    """A small hand closes on yours (0.10) and presses (0.42)."""
    r = np.random.default_rng(7388)
    x = np.zeros(int(SR * secs))
    for at, g in ((0.10, 0.8), (0.42, 1.0)):
        n = int(SR * 0.20)
        put(x, band(r.normal(size=n), 400, 2600) * np.abs(np.sin(PI * np.arange(n) / n)) ** 1.2, at, g), put(x, modes([(120, 1.0, 26), (205, 0.6, 34)], 0.25, 0.7, 0.0, 9 + int(at * 100)), at + 0.02, g)
    return inside(x, 0.25, 3000, 0.18, 7389)[:int(SR * secs)]


def ball72s(secs=1.0):
    """A rubber ball into two hands (0.03)."""
    r = np.random.default_rng(7392)
    x = np.zeros(int(SR * secs))
    put(x, modes([(168, 1.0, 18), (336, 0.5, 26), (610, 0.25, 40)], 0.4, 1.0, 0.35, 7393), 0.03), put(x, 0.7 * _thud(r, 0.4, 0.2), 0.03)
    return inside(x, 0.4, 3000, 0.16, 7394)[:int(SR * secs)]


def yard_steps(secs=6.03):
    """Rubber soles that hop and run on asphalt, further off. A loop."""
    r = np.random.default_rng(7396)
    t, times = 0.1, []
    while t < secs - 0.1:
        times.append(t)
        t += float(r.choice((0.24, 0.26, 0.30, 0.52)))
    return _walk(times, secs, 0.55, 0.3, 7397)


def leaves72s(secs=2.6):
    """September: a handful of dry leaves scrape over asphalt."""
    r = np.random.default_rng(7398)
    n = int(SR * secs)
    v = np.arange(n) / n
    x = band(r.normal(size=n), 900, 5200) * np.abs(np.sin(PI * v)) ** 1.3 * 0.25
    for _ in range(70):
        m = int(SR * r.uniform(0.01, 0.05))
        put(x, band(r.normal(size=max(m, 64)), 1800, 8000) * np.linspace(1, 0, max(m, 64)), float(np.clip(r.normal(0.5, 0.2), 0.02, 0.95)) * secs, r.uniform(0.2, 0.9))
    return np.stack([x, np.roll(x, 70)], 1)


SCHOOLSET = dict(rhyme72=(rhyme72, 0.80), rhyme72b=(rhyme72b, 0.80), seven_notes=(seven_notes, 0.80), june_yard=(june_yard, 0.50), hall_sun=(hall_sun, 0.45), rain_hall=(rain_hall, 0.50), big_doors=(big_doors, 0.80), doors_slam72=(doors_slam72, 0.90),
                 shades_drawn=(shades_drawn, 0.70), shade_slide=(shade_slide, 0.60), six_steps=(six_steps, 0.78), lamps_on72=(lamps_on72, 0.80), squeeze72=(squeeze72, 0.70), ball72=(ball72s, 0.75), yard_steps=(yard_steps, 0.55), leaves72=(leaves72s, 0.60))


# ---------------------------------------------------------------- EP73: a road between flooded rice, a taxi, and somebody tall
def _pan73(midi, secs, force, seed):
    """A steel pan, played softly: the note, its octave a breath later, a little tin."""
    f = 440 * 2 ** ((midi - 69) / 12)
    n = int(SR * secs)
    v = np.arange(n) / SR
    x = np.sin(2 * PI * f * v + 0.10 * np.sin(2 * PI * f * v) * np.exp(-v * 9)) * np.exp(-v * 3.0) * np.minimum(1, v / 0.004)
    x += 0.52 * np.sin(2 * PI * 2.003 * f * v + seed) * np.exp(-v * 3.9) * np.minimum(1, v / 0.030)
    x += 0.20 * np.sin(2 * PI * 3.01 * f * v + 2 * seed) * np.exp(-v * 6.5) + 0.09 * np.sin(2 * PI * 4.06 * f * v) * np.exp(-v * 9)
    return force * x


Q73 = 0.36                                                       # an eighth note in three-four
TUNE73 = [(0, 65, .9), (2, 69, .7), (3, 72, .9), (6, 70, .8), (8, 69, .6), (9, 67, .8), (12, 67, .9), (14, 70, .7), (15, 74, .9), (18, 72, .8), (20, 70, .6), (21, 69, .8),
          (24, 65, .9), (26, 69, .7), (27, 72, .9), (29, 74, .6), (30, 77, 1.0), (33, 76, .7), (35, 72, .5), (36, 74, .8), (37, 72, .6), (38, 70, .7), (39, 69, .8), (41, 67, .6), (42, 65, 1.0)]
BASS73 = [(0, 41), (6, 46), (12, 43), (18, 48), (24, 41), (30, 46), (36, 48), (42, 41)]


def _tune73(secs, wrong=False):
    """Ours: a slow waltz for one pan, for a road at night. wrong: now and then a note a half step beside itself, like a second moon."""
    x = np.zeros(int(SR * (secs + 4)))
    r = np.random.default_rng(7301)
    for i, (b, m, g) in enumerate(TUNE73):
        at = 0.02 + b * Q73 + r.uniform(0, 0.016)
        put(x, _pan73(m, 2.6, 0.85 * g, 0.7 * i), at)
        if wrong and i % 3 == 2:
            put(x, _pan73(m + 1, 2.6, 0.55 * g, 0.9 * i), at + 0.10)
    for i, (b, m) in enumerate(BASS73):
        put(x, _pan73(m, 3.4, 0.55, 0.3 * i), 0.02 + b * Q73)
        for k in (2, 4):
            put(x, _pan73(m + (12 if k == 2 else 19), 1.6, 0.22, 0.5 * i + k), 0.02 + (b + k) * Q73)
    return inside(x[:int(SR * secs)], 2.4, 4200, 0.50, 7302)


def pan_tune(secs=17.6):
    return _tune73(secs)


def pan_tune2(secs=17.6):
    return _tune73(secs, True)


def _whistler73(r, n, hz, every, force):
    """One whistling frog, no bigger than a thumb: two high notes, again and again."""
    x = np.zeros(n + SR)
    at = r.uniform(0, every)
    while at < n / SR - 0.4:
        for f, d, long in ((hz, 0.0, 0.07), (hz * 1.21, 0.10, 0.13)):
            m = int(SR * long)
            v = np.arange(m) / SR
            put(x, np.sin(2 * PI * (f * v + 260 * v * v)) * np.sin(PI * np.linspace(0, 1, m)) ** 0.8, at + d, force * r.uniform(0.7, 1.0))
        at += every * r.uniform(0.86, 1.16)
    return x[:n]


def rice_night(secs=14.03):
    """Flooded rice under a full moon: whistling frogs near and far, a few deep ones, wind in the palms, water that hardly moves. A loop."""
    def one(r):
        n = int(SR * (secs + 2))
        x = 0.9 * band(r.normal(size=n), 220, 900) * (0.25 + 0.75 * _gust(r, n, 0.2)) + 0.5 * band(r.normal(size=n), 1900, 5200) * _gust(r, n, 0.1) ** 2
        x = 0.16 * x / (np.abs(x).max() + 1e-9)
        for k in range(9):
            x += _whistler73(r, n, r.uniform(2150, 3100), r.uniform(0.9, 1.9), 0.10 if k < 2 else 0.028)
        for _ in range(int(secs / 3.4)):
            m = int(SR * 0.22)
            v = np.arange(m) / SR
            put(x, np.sin(2 * PI * (118 + 30 * np.sin(PI * v / 0.22)) * v) * (0.5 + 0.5 * np.sign(np.sin(2 * PI * 38 * v))) * np.sin(PI * v / 0.22), r.uniform(0.2, secs), 0.10)
        q = _lap(r, secs + 2, 2.6)
        x[:min(n, len(q))] += 0.05 * q[:n]
        return loop(x, 2.0)[:int(SR * secs)]
    return wide(one, (7311, 7312))


def rice_hush(secs=12.03):
    """The same fields when every frog has stopped at once: a hollow wind and a drop now and then. A loop."""
    def one(r):
        n = int(SR * (secs + 2))
        x = band(r.normal(size=n), 70, 260) * (0.4 + 0.6 * _gust(r, n, 0.3)) * 1.3 + 0.35 * band(r.normal(size=n), 380, 760) * _gust(r, n, 0.1) ** 2
        x = 0.30 * x / (np.abs(x).max() + 1e-9)
        for i in range(int(secs / 2.6)):
            put(x, _drop(int(r.integers(1 << 30)), r.uniform(620, 980), 0.6), r.uniform(0.2, secs), 0.10)
        return loop(x, 2.0)[:int(SR * secs)]
    return wide(one, (7321, 7322))


def _timber73(r, secs, hz, force=1.0):
    """Something as thick as a mast bends: slow, deep, dry."""
    x = 1.0 * _creak(r, secs, hz)
    n = len(x)
    x += 0.8 * np.resize(_creak(r, secs * 0.8, hz * 0.52), n)
    v = np.linspace(0, 1, n)
    x += 0.5 * band(r.normal(size=n), 45, 130) * np.sin(PI * v) ** 1.2 * 3.0
    return force * x


def knee_creak(secs=2.8):
    """One knee gives a little, and takes the weight again: from 0.05, the knock at 0.95."""
    r = np.random.default_rng(7331)
    x = np.zeros(int(SR * (secs + 1)))
    put(x, _timber73(r, 0.85, 66), 0.05, 1.0), put(x, modes([(58, 1.0, 9), (97, 0.8, 13), (171, 0.5, 20), (340, 0.25, 34)], 0.9, 1.0, 0.25, 7332), 0.95, 1.5)
    put(x, _timber73(r, 0.6, 88), 1.45, 0.45)
    return inside(x[:int(SR * secs)], 1.6, 2400, 0.35, 7333)


def fold_down(secs=4.6):
    """Twenty-two metres fold up: creaks that run down from the neck to the knees, air that is pushed aside, a hand on the road (3.30)."""
    r = np.random.default_rng(7341)
    n = int(SR * (secs + 1))
    x = np.zeros(n)
    for at, hz, g in ((0.05, 104, 0.6), (0.65, 82, 0.8), (1.30, 64, 1.0), (2.10, 52, 1.1), (2.80, 70, 0.7)):
        put(x, _timber73(r, r.uniform(0.6, 0.95), hz), at, g)
    v = np.arange(n) / SR
    x += 2.6 * band(r.normal(size=n), 60, 340) * np.exp(-((v - 2.3) / 0.9) ** 2)
    put(x, _thud(r, 1.6, 0.9), 3.30, 1.4)
    return inside(x[:int(SR * secs)], 1.8, 2200, 0.35, 7342)


def big_pat(secs=1.8):
    """A hand as long as a bed, patting the road to feel what is there: contact at 0.03, the ditch answers."""
    r = np.random.default_rng(7351)
    x = np.zeros(int(SR * (secs + 1)))
    put(x, modes([(41, 1.0, 9), (66, 0.9, 12), (118, 0.5, 19), (212, 0.3, 30)], 1.0, 1.0, 0.0, 7352), 0.03, 1.5), put(x, _thud(r, 1.3, 0.6), 0.03, 1.0)
    m = int(SR * 0.9)
    put(x, band(r.normal(size=m), 500, 2300) * np.sin(PI * np.linspace(0, 1, m)) ** 2, 0.22, 0.9)
    return inside(x[:int(SR * secs)], 1.2, 2600, 0.28, 7353)


def _motor73(r, n, hz):
    x = _diesel(r, n, hz, 0.8)[:n]
    x = np.pad(x, (0, max(0, n - len(x))))
    return x / (np.abs(x).max() + 1e-9)


def taxi_run(secs=10.03):
    """Inside an old taxi on a quiet road: a small engine, tyres, something loose in the glove box. A loop."""
    def one(r):
        n = int(SR * (secs + 2))
        x = 0.55 * _motor73(np.random.default_rng(7361), n, 31) + 1.1 * band(r.normal(size=n), 90, 420) * (0.8 + 0.2 * _gust(r, n, 0.4)) + 0.10 * band(r.normal(size=n), 1200, 3400)
        for _ in range(int(secs * 1.3)):
            put(x, modes([(1850, 1.0, 60), (3120, 0.6, 85)], 0.12, 1.0, 0.3, int(r.integers(1 << 30))), r.uniform(0, secs + 1), 0.05)
        return loop(x, 2.0)[:int(SR * secs)]
    return wide(one, (7362, 7363))


def taxi_die(secs=4.4):
    """The engine stumbles from 0.30, coughs at 0.95 and 1.35, and is gone at 1.70; the car rolls on for a moment, then only hot tin ticks."""
    r = np.random.default_rng(7371)
    n = int(SR * (secs + 1))
    x = np.zeros(n)
    m = int(SR * 1.7)
    q = _motor73(r, m, 24)
    v = np.arange(m) / SR
    put(x, q * np.interp(v, (0, 0.30, 0.55, 0.75, 0.90, 1.10, 1.25, 1.45, 1.69), (1, 1, 0.35, 0.9, 0.12, 0.9, 0.06, 0.6, 0)), 0.0, 1.0)
    for at in (0.95, 1.35):
        put(x, modes([(74, 1.0, 16), (133, 0.7, 24), (260, 0.4, 40)], 0.4, 1.0, 0.8, int(at * 1000)), at, 0.9)
    v = np.arange(n) / SR
    x += 0.9 * band(r.normal(size=n), 160, 900) * np.interp(v, (0, 1.6, 2.9, 3.1), (0.35, 0.40, 0.08, 0))
    for at in (3.2, 3.55, 4.02):
        put(x, modes([(2400, 1.0, 90), (4100, 0.5, 120)], 0.1, 1.0, 0.3, int(at * 100)), at, 0.18)
    return inside(x[:int(SR * secs)], 0.8, 4200, 0.18, 7372)


def taxi_go(secs=5.4):
    """It starts by itself as if nothing had been: two turns of the starter, the engine catches at 0.75, and drives away."""
    r = np.random.default_rng(7381)
    n = int(SR * (secs + 1))
    x = np.zeros(n)
    for k in range(7):
        put(x, modes([(196 + 9 * k, 1.0, 30), (402, 0.6, 44), (910, 0.3, 60)], 0.12, 1.0, 0.7, 7382 + k), 0.05 + 0.095 * k, 0.5)
    m = int(SR * (secs - 0.75))
    v = np.arange(m) / SR
    put(x, _motor73(r, m, 29) * np.interp(v, (0, 0.12, 0.6, secs - 0.8), (0.2, 1.0, 0.8, 0.0)), 0.75, 1.0)
    return inside(x[:int(SR * secs)], 1.2, 3600, 0.25, 7383)


def knob73(secs=0.8):
    """An old knob on the dashboard is pushed in: a click (0.02), a relay (0.09)."""
    x = np.zeros(int(SR * (secs + 0.5)))
    put(x, modes([(1240, 1.0, 55), (2480, 0.7, 70), (4300, 0.4, 95)], 0.2, 1.0, 0.6, 7391), 0.02, 1.0), put(x, modes([(620, 1.0, 60), (1730, 0.6, 80)], 0.2, 1.0, 0.5, 7392), 0.09, 0.6)
    return inside(x[:int(SR * secs)], 0.5, 4200, 0.18, 7393)


def push_roll(secs=8.03):
    """Two people push a car whose engine is off: tyres on old tar, shoes that search for a hold, a breath. A loop."""
    def one(r):
        n = int(SR * (secs + 2))
        v = np.arange(n) / SR
        x = band(r.normal(size=n), 120, 700) * (0.75 + 0.25 * np.sin(2 * PI * v / 0.80)) * 0.8 + 0.20 * band(r.normal(size=n), 2200, 5200) * (0.6 + 0.4 * np.sin(2 * PI * v / 0.80 + 1))
        q = np.random.default_rng(7401)
        for k in range(int((secs + 2) / 0.40)):
            put(x, _thud(q, 0.35, 0.25), 0.05 + 0.40 * k + q.uniform(-0.03, 0.03), 0.9 if k % 2 else 0.6)
            m = int(SR * 0.16)
            put(x, band(q.normal(size=m), 1400, 5200) * np.sin(PI * np.linspace(0, 1, m)) ** 1.4, 0.07 + 0.40 * k, 0.30)
        return loop(x, 2.0)[:int(SR * secs)]
    return wide(one, (7402, 7403))


def moon_hum(secs=12.0):
    """What the moon would sound like if it were near: glass that never stops ringing, two tones that beat."""
    def one(r):
        n = int(SR * secs)
        v = np.arange(n) / SR
        x = np.zeros(n)
        for f, g in ((523.25, 0.5), (525.1, 0.5), (784.0, 0.30), (786.6, 0.28), (1046.5, 0.14), (261.6, 0.35), (1568.0, 0.06)):
            x += g * np.sin(2 * PI * f * v + r.uniform(0, 6)) * (0.8 + 0.2 * np.sin(2 * PI * r.uniform(0.07, 0.2) * v + r.uniform(0, 6)))
        x += 0.05 * band(r.normal(size=n), 2500, 6000)
        return x * np.interp(v, (0, 1.2, secs - 1.6, secs), (0, 1, 1, 0))
    return wide(one, (7411, 7412))


def lid_shut(secs=1.6):
    """It blinks: two halves of a hollow trunk meet (0.05) and part again with a dry creak (0.42)."""
    r = np.random.default_rng(7421)
    x = np.zeros(int(SR * (secs + 1)))
    put(x, _wood(r, 1.0, 0.42, 0.6), 0.05, 1.6), put(x, modes([(84, 1.0, 12), (149, 0.8, 18), (301, 0.4, 28)], 0.7, 1.0, 0.2, 7422), 0.05, 1.3), put(x, _creak(r, 0.42, 120), 0.42, 0.9)
    return inside(x[:int(SR * secs)], 1.3, 3000, 0.34, 7423)


def eye_near(secs=3.6):
    """It comes closer: the ringing of the moon slides down into a rumble; fullest at 2.9."""
    def one(r):
        n = int(SR * secs)
        v = np.arange(n) / SR
        g = np.interp(v, (0, 2.9, 3.35, secs), (0.02, 1.0, 0.7, 0.0)) ** 1.6
        x = np.zeros(n)
        for f, a in ((523.25, 0.4), (531.0, 0.4), (784.0, 0.2)):
            x += a * np.sin(2 * PI * f * (v - 0.055 * v * v) + r.uniform(0, 6))
        x += 3.2 * band(r.normal(size=n), 36, 140) + 0.9 * band(r.normal(size=n), 200, 700)
        return x * g
    return wide(one, (7431, 7432))


def hat_plop(secs=0.9):
    """A thick knitted hat goes over a lamp: wool on glass (0.04), wool on wood (0.16)."""
    r = np.random.default_rng(7441)
    x = np.zeros(int(SR * (secs + 0.5)))
    for at, g, m_ in ((0.04, 0.8, 0.14), (0.16, 1.0, 0.22)):
        m = int(SR * m_)
        put(x, band(r.normal(size=m), 180, 1500) * np.exp(-np.arange(m) / SR * 16) * 5, at, g)
    put(x, modes([(140, 1.0, 26), (263, 0.6, 38)], 0.4, 1.0, 0.0, 7442), 0.16, 1.2)
    return inside(x[:int(SR * secs)], 0.5, 2600, 0.15, 7443)


GAZERSET = dict(pan_tune=(pan_tune, 0.80), pan_tune2=(pan_tune2, 0.80), rice_night=(rice_night, 0.45), rice_hush=(rice_hush, 0.45), knee_creak=(knee_creak, 0.85), fold_down=(fold_down, 0.85), big_pat=(big_pat, 0.85), taxi_run=(taxi_run, 0.50), taxi_die=(taxi_die, 0.80),
                taxi_go=(taxi_go, 0.80), knob73=(knob73, 0.80), push_roll=(push_roll, 0.50), moon_hum=(moon_hum, 0.60), lid_shut=(lid_shut, 0.85), eye_near=(eye_near, 0.85), hat_plop=(hat_plop, 0.80))


# ---------------------------------------------------------------- EP74: a beach before a storm, and somebody who is only wind
Q74 = 0.29
TUNE74 = [(0, 62, .8), (2, 65, .6), (3, 69, .9), (5, 67, .6), (6, 69, .9), (8, 72, .7), (9, 74, 1.0), (12, 72, .9), (14, 69, .6), (15, 67, .8), (17, 65, .6), (18, 67, .9), (20, 62, .6), (21, 64, .8),
          (24, 62, .8), (26, 65, .6), (27, 69, .9), (29, 72, .7), (30, 74, .9), (32, 77, .8), (33, 76, 1.0), (36, 72, .9), (38, 69, .6), (39, 67, .8), (41, 64, .6), (42, 62, 1.0), (45, 69, .4), (47, 74, .45)]


def shore_tune(secs=17.0):
    """Ours: a small tune in six-eight on a mountain dulcimer, two strings always humming under it."""
    x = np.zeros(int(SR * (secs + 4)))
    r = np.random.default_rng(7401)
    for i, (b, m, g) in enumerate(TUNE74):
        put(x, _pluck(m, 2.6, 0.80 * g, 7410 + i, 0.62), 0.02 + b * Q74 + r.uniform(0, 0.012))
    for k in range(8):
        for j, (m, d) in enumerate(((50, 0.0), (57, 0.03), (62, 0.06))):
            put(x, _pluck(m, 3.0, 0.34 if j else 0.5, 7450 + 3 * k + j, 0.74), 0.02 + k * 6 * Q74 + d)
        put(x, _pluck(57, 1.6, 0.18, 7490 + k, 0.74), 0.02 + (k * 6 + 3) * Q74)
    return inside(x[:int(SR * secs)], 2.0, 3600, 0.34, 7402)


def shore_wind(secs=17.0):
    """The same tune, but nobody plays it: wind over the neck of a bottle."""
    n = int(SR * secs)
    v = np.arange(n) / SR

    def one(r):
        y = np.zeros(n)
        for i, (b, m, g) in enumerate(TUNE74):
            if b % 3 == 2:
                continue
            at, long = 0.02 + b * Q74, 1.35
            k = int(SR * long)
            if int(at * SR) + k > n:
                k = n - int(at * SR)
            e = np.sin(np.pi * np.linspace(0, 1, k)) ** 1.4
            hz = 440 * 2 ** ((m - 69) / 12)
            q = band(r.normal(size=k), hz * 0.985, hz * 1.015) * 9 + band(r.normal(size=k), hz * 1.97, hz * 2.03) * 2.4 + 0.10 * band(r.normal(size=k), 400, 2200)
            put(y, q * e * g, at)
        return y + 0.10 * band(r.normal(size=n), 90, 420) * (0.6 + 0.4 * np.sin(2 * np.pi * v / 7.0 + r.uniform(0, 6)))
    x = wide(one, (7421, 7422))
    return x


def _breaker(r, secs=4.6, force=1.0):
    """One long roller: it draws breath, falls over from one end to the other, and hisses up the sand."""
    n = int(SR * secs)
    v = np.linspace(0, 1, n)
    low = band(r.normal(size=n), 45, 260) * np.interp(v, (0, 0.20, 0.30, 0.55, 1), (0, 0.35, 1.0, 0.35, 0)) ** 1.3 * 3.0
    mid = band(r.normal(size=n), 260, 1500) * np.interp(v, (0, 0.22, 0.33, 0.60, 1), (0, 0.10, 1.0, 0.45, 0)) ** 1.4 * 1.5
    fizz = band(r.normal(size=n), 1800, 7500) * np.interp(v, (0, 0.28, 0.46, 0.72, 1), (0, 0.10, 0.75, 0.45, 0)) ** 1.5 * 0.7
    return (low + mid + fizz) * force


def rollers74(secs=14.03):
    """A wide open beach with long rollers."""
    def one(r):
        x = np.zeros(int(SR * (secs + 6)))
        at = r.uniform(0, 0.8)
        while at < secs:
            put(x, _breaker(r, r.uniform(4.0, 5.4), r.uniform(0.6, 1.0)), at)
            at += r.uniform(2.1, 3.3)
        return x[:int(SR * secs)] + 0.12 * band(r.normal(size=int(SR * secs)), 70, 600)
    return loop(wide(one, (7431, 7432)))


def hush74(secs=7.0):
    """Two last rollers, each smaller than the one before. Then the sea has nothing more to say."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n + SR * 5)
        put(x, _breaker(r, 3.6, 1.0), 0.0)
        put(x, _breaker(r, 3.0, 0.50), 1.45)
        put(x, _breaker(r, 2.4, 0.20), 2.70)
        x = x[:n]
        return x * np.interp(np.arange(n) / SR, (0, 3.4, 5.0, secs), (1, 0.9, 0.25, 0.0))
    return wide(one, (7441, 7443))


def calm74(secs=13.03):
    """The evening after the sea has stopped: almost nothing. A wire that ticks against a flagpole, far away."""
    def one(r):
        n = int(SR * secs)
        x = 0.30 * band(r.normal(size=n), 60, 240) + 0.030 * band(r.normal(size=n), 900, 3000)
        for at in np.arange(1.2, secs - 1.0, 2.9):
            put(x, modes([(2210, 1.0, 9), (3680, 0.5, 14), (5120, 0.2, 20)], 0.5, 0.5, 0.0, int(at * 100)), at + r.uniform(-0.1, 0.4), 0.05 * r.uniform(0.4, 1))
        return x
    return loop(wide(one, (7451, 7452)))


def flock74(secs=4.6):
    """A hundred birds go over, low and in a hurry."""
    n = int(SR * secs)
    v = np.arange(n) / SR
    e = np.interp(v, (0, 0.9, 1.9, 2.8, secs), (0.10, 0.55, 1.0, 0.55, 0.0)) ** 1.5

    def one(r):
        x = np.zeros(n + SR)
        for _ in range(420):                                    # wings
            at = r.uniform(0, secs - 0.15)
            m = int(SR * r.uniform(0.035, 0.06))
            put(x, band(r.normal(size=m), 380, 2600) * np.hanning(m), at, r.uniform(0.2, 1.0) * 0.55)
        for _ in range(26):                                     # short calls
            at, hz = r.uniform(0.2, secs - 0.5), r.uniform(1500, 2500)
            m = int(SR * r.uniform(0.09, 0.17))
            q = np.arange(m) / SR
            ph = 2 * np.pi * np.cumsum(hz * (1 + 0.16 * np.sin(np.pi * q / q[-1]) + 0.02 * np.sin(2 * np.pi * 55 * q))) / SR
            put(x, (np.sin(ph) + 0.35 * np.sin(2 * ph)) * np.hanning(m), at, 0.16 * r.uniform(0.3, 1))
        return x[:n] * e
    return wide(one, (7461, 7462))


def puff74(secs=0.9, at=0.10):
    """A hand that knocks and only moves the air."""
    n = int(SR * secs)
    v = np.arange(n) / SR - at

    def one(r):
        e = np.where(v < 0, np.exp(v * 26), np.exp(-v * 9))
        return band(r.normal(size=n), 110, 520) * e * 2.0 + band(r.normal(size=n), 700, 2100) * e ** 2 * 0.30
    return wide(one, (7471, 7472))


def shout74(secs=2.6, at=0.10):
    """He shouts with all he has. It is a gust with the shape of a voice in it: two vowels, no word."""
    n = int(SR * secs)
    v = np.arange(n) / SR
    e = np.interp(v, (0, at, at + 0.16, at + 0.75, at + 1.3, secs), (0, 0.15, 1.0, 0.85, 0.30, 0.0))
    k = np.interp(v, (0, at + 0.2, at + 1.0, secs), (0, 0, 1, 1))

    def one(r):
        w = r.normal(size=n)
        a = band(w, 640, 820) * 3.2 + band(w, 1080, 1280) * 2.2 + band(w, 2500, 2800) * 0.6
        b = band(w, 380, 500) * 3.4 + band(w, 780, 920) * 1.8 + band(w, 2400, 2700) * 0.4
        return (a * (1 - k) + b * k) * e + band(r.normal(size=n), 90, 420) * e * 1.6 + band(r.normal(size=n), 2600, 7000) * e ** 2 * 0.25
    return wide(one, (7481, 7482))


def grill74(secs=2.4, at=0.10):
    """A match, and the charcoal goes up."""
    n = int(SR * secs)
    v = np.arange(n) / SR

    def one(r):
        e = np.interp(v, (0, at, at + 0.10, at + 0.35, at + 1.0, secs), (0, 0.05, 1.0, 0.8, 0.3, 0.0))
        g = 1 + 0.5 * np.interp(v, np.arange(0, secs + 0.06, 0.05), r.normal(size=len(np.arange(0, secs + 0.06, 0.05))))
        x = band(r.normal(size=n), 60, 380) * e * g * 3.0 + band(r.normal(size=n), 380, 1900) * e * 0.8
        for _ in range(26):
            m = int(SR * 0.012)
            put(x, band(r.normal(size=m), 900, 5200) * np.exp(-np.arange(m) / SR * 420), r.uniform(at + 0.2, secs - 0.1), r.uniform(0.4, 2.2))
        return x
    return wide(one, (7491, 7492))


def keys74(secs=1.7, at=0.06):
    """Keys with a cork fish come off a brass hook."""
    r = np.random.default_rng(7501)
    x = np.zeros(int(SR * (secs + 1)))
    for i, d in enumerate((0, 0.045, 0.10, 0.17, 0.26, 0.31, 0.44, 0.60, 0.83)):
        hz = r.uniform(3100, 5200)
        put(x, modes([(hz, 1.0, 22), (hz * 1.52, 0.6, 30), (hz * 2.13, 0.3, 40)], 0.4, 1.0, 0.3, 7510 + i), at + d, (0.9, 0.5, 0.7, 0.45, 0.5, 0.35, 0.3, 0.2, 0.12)[i])
    put(x, modes([(420, 1.0, 45), (690, 0.5, 60)], 0.2, 1.0, 0.4, 7530), at + 0.12, 0.7)
    return inside(x[:int(SR * secs)], 0.7, 4200, 0.22, 7531)


def surge74(secs=5.4):
    """The sea comes up a street: a low roar that grows, water between posts, things that knock against each other."""
    n = int(SR * secs)
    v = np.arange(n) / SR
    e = np.interp(v, (0, 1.2, 3.4, secs), (0.12, 0.45, 1.0, 0.9))

    def one(r):
        x = band(r.normal(size=n), 38, 190) * 3.0 * e + band(r.normal(size=n), 190, 1100) * 1.0 * e * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * v + r.uniform(0, 6))) + band(r.normal(size=n), 1500, 6000) * 0.35 * e ** 1.6
        x += 0.8 * _surf(r, secs, 1.4, 120, 900) * e
        for at in r.uniform(0.6, secs - 0.5, 7):
            put(x, _wood(r, 1.0, r.uniform(0.5, 0.9), 0.35), at, 0.9 * r.uniform(0.3, 1.0) * np.interp(at, (0, secs), (0.4, 1.0)))
        return x[:n]
    return wide(one, (7541, 7542))


def gale74(secs=13.03):
    """Rain on roofs, and a wind that howls round the corners of wooden houses."""
    def one(r):
        n = int(SR * secs)
        v = np.arange(n) / SR
        g = _gust(r, n, 0.35)
        x = band(r.normal(size=n), 60, 300) * 2.2 * g + band(r.normal(size=n), 1300, 6500) * (0.30 + 0.16 * g)
        for hz, a in ((330, 0.8), (415, 0.55), (560, 0.35)):
            sw = hz * (1 + 0.10 * (np.interp(v, np.arange(0, secs + 2, 1.7), r.uniform(-1, 1, len(np.arange(0, secs + 2, 1.7))))))
            m = band(r.normal(size=n), 2, 16)
            x += a * np.sin(2 * np.pi * np.cumsum(sw) / SR) * m / (np.abs(m).max() + 1e-6) * g ** 2 * 0.55
        return x
    return loop(wide(one, (7551, 7552)))


def crack74(secs=5.0, at=0.05):
    """Lightning not far away."""
    n = int(SR * secs)
    v = np.arange(n) / SR - at

    def one(r):
        on = v >= 0
        u = np.maximum(v, 0)
        x = band(r.normal(size=n), 900, 6500) * np.exp(-u * 9) * on * 0.9 + band(r.normal(size=n), 160, 1100) * np.exp(-u * 3.2) * on * 1.6
        roll = np.interp(u, (0, 0.15, 0.6, 1.1, 1.7, 2.6, secs), (0, 1.0, 0.55, 0.9, 0.45, 0.35, 0.0))
        return x + band(r.normal(size=n), 28, 150) * roll * on * 4.2
    return wide(one, (7561, 7562))


def parted74(secs=5.03):
    """The water goes round: loud on both sides, and a strange quiet in the middle."""
    def one(r):
        n = int(SR * secs)
        x = band(r.normal(size=n), 45, 240) * 2.2 + band(r.normal(size=n), 240, 900) * 0.8 * (0.8 + 0.2 * np.sin(np.arange(n) / SR * 2 * np.pi * 0.8 + r.uniform(0, 6))) + 0.6 * _surf(r, secs, 1.2, 150, 1000)
        return x[:n]
    return loop(wide(one, (7571, 7572)), 0.6)


def dawn74(secs=13.03):
    """The morning after: small clean waves, two gulls, one towel that moves."""
    n = int(SR * secs)

    def one(r):
        x = np.zeros(n + SR * 6)
        at = r.uniform(0, 0.8)
        while at < secs:
            put(x, _breaker(r, r.uniform(3.2, 4.2), r.uniform(0.25, 0.45)), at)
            at += r.uniform(2.6, 3.8)
        x = x[:n]
        for at0, hz in ((2.2, 1320), (7.9, 1180)):              # a gull laughs
            for j in range(4):
                m = int(SR * (0.34 if j == 0 else 0.20))
                q = np.linspace(0, 1, m)
                f = hz * (1 + 0.32 * np.sin(np.pi * q ** 0.7)) * (1 - 0.03 * j)
                ph = 2 * np.pi * np.cumsum(f) / SR
                put(x, (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph)) * np.hanning(m), at0 + 0.30 * j + (0.16 if j else 0), 0.055)
        return x
    return loop(wide(one, (7581, 7582)))


def towels74(secs=5.03):
    """Wet towels on a line, in no hurry."""
    n = int(SR * secs)

    def one(r):
        x = np.zeros(n + SR)
        at = r.uniform(0, 0.3)
        while at < secs - 0.5:
            put(x, _flap(r, r.uniform(0.3, 1.0), r.uniform(0.25, 0.5)), at)
            at += r.uniform(0.35, 1.0)
        return x[:n] + 0.05 * band(r.normal(size=n), 200, 1400)
    return loop(wide(one, (7591, 7592)), 0.5)


def marsh74(secs=13.03):
    """A salt marsh two hundred years ago, in the evening: reeds, one marsh hen far off, mud that ticks."""
    n = int(SR * secs)

    def one(r):
        g = _gust(r, n, 0.3)
        x = band(r.normal(size=n), 1100, 5200) * 0.30 * g + band(r.normal(size=n), 90, 420) * 0.35
        for at in r.uniform(0, secs - 0.2, 46):
            put(x, modes([(r.uniform(900, 2300), 1.0, 90)], 0.06, 1.0, 0.3, int(at * 1000)), at, 0.10 * r.uniform(0.2, 1))
        for at0 in (3.1, 9.4):
            for j in range(6):
                m = int(SR * 0.07)
                q = np.arange(m) / SR
                put(x, np.sign(np.sin(2 * np.pi * (760 - 22 * j) * q)) * np.hanning(m), at0 + 0.16 * j * (1 - 0.05 * j), 0.040 * (1 - 0.1 * j))
        return x[:n]
    return loop(wide(one, (7601, 7602)))


def steps74(secs=3.0):
    """Boots in soft ground: every step a little deeper, and a little harder to take back."""
    r = np.random.default_rng(7611)
    x = np.zeros(int(SR * (secs + 1)))
    for i, at in enumerate((0.05, 0.62, 1.28, 2.05)):
        m = int(SR * (0.30 + 0.07 * i))
        q = np.linspace(0, 1, m)
        put(x, band(r.normal(size=m), 90, 620 - 70 * i) * np.sin(np.pi * q ** 0.55) * 3.4, at, 0.8 + 0.12 * i)
        put(x, _bubbles(r, 0.32, 26, 170, 520), at + 0.10, 0.45 + 0.15 * i)
    return inside(x[:int(SR * secs)], 0.8, 2200, 0.14, 7612)


def posy74(secs=2.6):
    """Flowers fall on black water. One bubble."""
    r = np.random.default_rng(7621)
    x = np.zeros(int(SR * (secs + 1)))
    m = int(SR * 0.22)
    put(x, band(r.normal(size=m), 500, 2600) * np.exp(-np.arange(m) / SR * 22) * 2.2, 0.03)
    put(x, _drop(7622, 520, 0.4), 0.05, 0.8)
    for at, hz, g in ((0.55, 300, 0.6), (0.92, 250, 0.8), (1.5, 210, 0.9)):
        put(x, _drop(int(hz), hz, 0.3), at, g)
    return inside(x[:int(SR * secs)], 1.6, 2400, 0.30, 7623)


def years74(secs=3.6):
    """Two hundred years in three seconds: day, night, day, night, like a card in the spokes of a wheel."""
    n = int(SR * secs)
    v = np.arange(n) / SR
    k = 0.5 + 0.5 * np.cos(2 * np.pi * 4 * v / 3.35)

    def one(r):
        x = band(r.normal(size=n), 300, 2400) * k ** 3 * 0.8 + band(r.normal(size=n), 60, 240) * (1 - k) ** 2 * 1.6
        for i, m in enumerate((50, 57, 62, 64)):
            hz = 440 * 2 ** ((m - 69) / 12)
            x += 0.20 * np.sin(2 * np.pi * hz * v * (1 + 0.0015 * i) + r.uniform(0, 6)) * (0.35 + 0.65 * k) * np.minimum(1, v / 0.3)
        return x * np.interp(v, (0, 0.25, secs - 0.5, secs), (0, 1, 0.8, 0))
    return wide(one, (7631, 7632))


SQUALLSET = dict(shore_tune=(shore_tune, 0.80), shore_wind=(shore_wind, 0.60), rollers74=(rollers74, 0.70), hush74=(hush74, 0.75), calm74=(calm74, 0.40), flock74=(flock74, 0.75), puff74=(puff74, 0.70), shout74=(shout74, 0.85), grill74=(grill74, 0.80), keys74=(keys74, 0.80),
                 surge74=(surge74, 0.85), gale74=(gale74, 0.70), crack74=(crack74, 0.90), parted74=(parted74, 0.70), dawn74=(dawn74, 0.60), towels74=(towels74, 0.60), marsh74=(marsh74, 0.50), steps74=(steps74, 0.75), posy74=(posy74, 0.75), years74=(years74, 0.75))


# ---------------------------------------------------------------- EP75: a farm road in the rain, and something soft that stands in it
Q75 = 0.32
TUNE75 = [(0, 74, 3, .9), (3, 76, 1, .5), (4, 79, 3, 1.0), (7, 76, 1, .5), (8, 74, 2, .8), (10, 71, 2, .7), (12, 69, 4, .9), (16, 71, 2, .7), (18, 74, 2, .8), (20, 76, 3, .9), (23, 74, 1, .5), (24, 71, 4, .8), (28, 69, 2, .6), (30, 71, 2, .6),
          (32, 74, 3, .9), (35, 76, 1, .5), (36, 79, 3, 1.0), (39, 81, 1, .6), (40, 79, 2, .8), (42, 76, 2, .7), (44, 74, 6, .9)]


def _don75(r, force=1.0, hz=62.0, secs=1.5):
    """A big drum with a cowhide: the skin, the barrel, the room."""
    n = int(SR * secs)
    v = np.arange(n) / SR
    f = hz * (1 + 0.55 * np.exp(-v * 26))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-v * 4.6) + 0.45 * np.sin(2 * np.pi * np.cumsum(f * 1.59) / SR) * np.exp(-v * 9) + 0.22 * np.sin(2 * np.pi * np.cumsum(f * 2.6) / SR) * np.exp(-v * 15)
    k = int(SR * 0.05)
    x[:k] += band(r.normal(size=k), 300, 2600) * np.exp(-np.arange(k) / SR * 130) * 1.5
    return x * force


def fue75(secs=17.0):
    """Ours: a little tune for a bamboo flute, five notes, the kind children walk home to."""
    note = [(0.02 + a * Q75, long * Q75 * 0.96, 440 * 2 ** ((m - 69) / 12)) for a, m, long, g in TUNE75]
    x = np.asarray(_pipe(note, secs, 0.30, 7701), float)
    x = x.mean(1) if x.ndim == 2 else x
    n = int(SR * secs)
    x = np.pad(x, (0, max(0, n - len(x))))[:n]
    r = np.random.default_rng(7702)
    y = np.zeros(n + 2 * SR)
    for a, g in ((0, .8), (12, .45), (16, .6), (24, .5), (32, .8), (44, .6), (47, .3)):
        put(y, _don75(r, g, 58.0), 0.02 + a * Q75, 0.55)
    return inside(x / (np.abs(x).max() + 1e-9) + y[:n], 2.4, 3200, 0.36, 7703)


def taiko75(secs=3.6):
    """Two children on one big drum: seven strokes, one every 0.30 s, the first at 0.02."""
    r = np.random.default_rng(7711)
    x = np.zeros(int(SR * (secs + 2)))
    for i, g in enumerate((1.0, 0.55, 0.70, 1.0, 0.55, 0.75, 1.1)):
        put(x, _don75(r, g, 66.0 if i % 2 else 63.0), 0.02 + 0.30 * i)
    return inside(x[:int(SR * secs)], 1.3, 2600, 0.30, 7712)


def two75(secs=1.8):
    """She shows it: two strokes you would hardly wake a cat with. 0.02 and 0.36."""
    r = np.random.default_rng(7716)
    x = np.zeros(int(SR * (secs + 2)))
    put(x, _don75(r, 0.55, 64.0), 0.02), put(x, _don75(r, 0.42, 64.0), 0.36)
    return inside(x[:int(SR * secs)], 1.3, 1900, 0.30, 7717)


def rain75(secs=14.03):
    """Steady rain on earth and on standing water: a hiss with thousands of small round drops in it."""
    def one(r):
        n = int(SR * secs)
        x = band(r.normal(size=n), 1500, 8000) * 0.34 * (0.85 + 0.15 * _gust(r, n, 0.5)) + band(r.normal(size=n), 220, 900) * 0.16
        for at in r.uniform(0, secs - 0.12, 900):
            m = int(SR * r.uniform(0.012, 0.035))
            q = np.arange(m) / SR
            f = r.uniform(900, 3400)
            put(x, np.sin(2 * np.pi * (f * q + f * 5.0 * q ** 2)) * np.exp(-q * 110), at, 0.30 * r.uniform(0.05, 1) ** 1.6)
        return x[:n]
    return loop(wide(one, (7721, 7722)))


def brolly75(secs=8.03):
    """Under an umbrella: every drop is a finger on tight cloth."""
    def one(r):
        n = int(SR * secs)
        x = 0.10 * band(r.normal(size=n), 300, 2400)
        for at in r.uniform(0, secs - 0.1, 330):
            m = int(SR * 0.045)
            q = np.arange(m) / SR
            f = r.uniform(210, 420)
            put(x, (np.sin(2 * np.pi * f * q) * np.exp(-q * 85) + 0.5 * band(r.normal(size=m), 700, 3800) * np.exp(-q * 240)), at, r.uniform(0.10, 1) ** 1.8)
        return x[:n]
    return loop(wide(one, (7731, 7732)))


def skin75(secs=9.03):
    """Water that runs down something soft and very big. Somewhere inside it, very slowly, breath."""
    def one(r):
        n = int(SR * secs)
        v = np.arange(n) / SR
        x = 0.30 * _surf(r, secs, 1.1, 500, 2600)[:n] + 0.22 * band(r.normal(size=n), 900, 4200)
        for at in r.uniform(0, secs - 0.4, 34):
            put(x, _drop(int(at * 977) + 3, r.uniform(420, 1300), 0.3), at, 0.30 * r.uniform(0.2, 1))
        br = np.clip(np.sin(2 * np.pi * v / 4.5), 0, 1) ** 1.6
        return x[:n] + band(r.normal(size=n), 45, 190) * br * 1.9
    return loop(wide(one, (7741, 7742)), 0.6)


def bump75(secs=1.5, at=0.06):
    """An umbrella walks into nothing: cloth that flattens, ribs that ping, a low soft give."""
    r = np.random.default_rng(7751)
    n = int(SR * (secs + 1))
    x = np.zeros(n)
    m = int(SR * 0.5)
    q = np.arange(m) / SR
    put(x, np.sin(2 * np.pi * (92 * q + 34 * np.sin(q * 21) / 21)) * np.exp(-q * 9), at, 1.0)
    put(x, band(r.normal(size=m), 260, 2200) * np.exp(-q * 26) * 3.0, at, 0.9)
    for i, d in enumerate((0.02, 0.05, 0.11, 0.16)):
        put(x, modes([(r.uniform(1500, 2600), 1.0, 26), (r.uniform(3000, 4600), 0.4, 40)], 0.3, 1.0, 0.2, 7752 + i), at + d, 0.20)
    return inside(x[:int(SR * secs)], 0.7, 3600, 0.20, 7756)


def soft75(secs=1.4, at=0.02, hz=118.0, seed=7761):
    """A stick against wet jelly the size of a house. Two taps, 0.30 s apart."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * (secs + 1)))
    m = int(SR * 0.7)
    q = np.arange(m) / SR
    for i in range(2):
        put(x, np.sin(2 * np.pi * (hz * q + hz * 0.30 * np.sin(2 * np.pi * 6.5 * q) / (2 * np.pi * 6.5))) * np.exp(-q * 7.5), at + 0.30 * i, 1.0)
        put(x, band(r.normal(size=m), 380, 1900) * np.exp(-q * 60) * 3.2, at + 0.30 * i, 0.8)
        put(x, _bubbles(r, 0.4, 20, 400, 1200), at + 0.05 + 0.30 * i, 0.22)
    return inside(x[:int(SR * secs)], 0.9, 2600, 0.20, seed + 1)


def low75():
    """The same stick, down at the heel: deeper, and something answers."""
    return soft75(1.4, 0.02, 66.0, 7766)


def lean75(secs=3.6):
    """Something as high as a house bends over you. It has never needed to hurry."""
    n = int(SR * secs)
    v = np.linspace(0, 1, n)

    def one(r):
        f = np.interp(v, (0, 0.5, 1), (74, 52, 43)) * (1 + 0.02 * np.sin(2 * np.pi * 3.1 * v * secs))
        ph = 2 * np.pi * np.cumsum(f) / SR
        g = np.interp(v, (0, 0.12, 0.6, 1), (0, 0.6, 1, 0))
        x = (np.sin(ph) + 0.6 * np.sin(2.01 * ph) + 0.35 * np.sin(3.02 * ph) + 0.18 * np.sin(5.0 * ph)) * g * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * v * secs) * v)
        x += band(r.normal(size=n), 500, 3800) * np.interp(v, (0, 0.4, 0.8, 1), (0.05, 0.4, 0.8, 0.1)) * 0.75
        for at in r.uniform(0.6, secs - 0.4, 26):
            put(x, _drop(int(at * 733) + 1, r.uniform(500, 1500), 0.3), at, 0.30 * r.uniform(0.2, 1))
        return x[:n]
    return wide(one, (7771, 7772))


def eyes75(secs=1.0):
    """Two holes open in standing water. 0.05 and 0.17."""
    r = np.random.default_rng(7776)
    x = np.zeros(int(SR * (secs + 1)))
    for d, hz in ((0.05, 260), (0.17, 225)):
        put(x, _drop(int(hz), hz, 0.1), d, 1.0)
        put(x, _bubbles(r, 0.3, 24, 240, 620), d + 0.02, 0.5)
    return inside(x[:int(SR * secs)], 0.8, 2400, 0.24, 7777)


def rush75(secs=2.4, top=1.70):
    """It comes at you: a wave with no sea. Loudest at 1.70, then nothing."""
    n = int(SR * secs)
    v = np.arange(n) / SR
    e = np.where(v < top, (np.minimum(v / top, 1)) ** 2.6, np.exp(-np.maximum(v - top, 0) * 40))

    def one(r):
        return (band(r.normal(size=n), 40, 240) * 3.6 + band(r.normal(size=n), 240, 1500) * 1.5 + band(r.normal(size=n), 1500, 7000) * 0.6) * e
    return wide(one, (7781, 7782))


def hop75(secs=2.6, at=0.04, air=0.44):
    """Two huge feet come out of the mud together, and go back in 0.44 s later."""
    r = np.random.default_rng(7791)
    x = np.zeros(int(SR * (secs + 2)))
    m = int(SR * 0.26)
    q = np.linspace(0, 1, m)
    put(x, band(r.normal(size=m), 160, 900) * np.sin(np.pi * q ** 0.5) * 2.4, at, 0.7)
    put(x, _bubbles(r, 0.35, 40, 160, 520), at, 0.6)
    for d, g in ((0.0, 1.0), (0.035, 0.8)):
        put(x, _don75(r, g, 41.0, 1.3), at + air + d, 1.3)
        k = int(SR * 0.9)
        z = np.arange(k) / SR
        put(x, (band(r.normal(size=k), 300, 1800) * 2.4 + band(r.normal(size=k), 1800, 7000) * 0.9) * np.exp(-z * 6) * np.minimum(1, z / 0.012), at + air + d, 0.9)
    for d in r.uniform(at + air + 0.2, secs - 0.4, 26):
        put(x, _drop(int(d * 911), r.uniform(700, 2200), 0.3), d, 0.35 * r.uniform(0.1, 1))
    return inside(x[:int(SR * secs)], 1.2, 3600, 0.20, 7792)


def step75(secs=2.0, at=0.30):
    """One step: the heel comes up out of the mud and the whole thing comes down again, at 0.30."""
    r = np.random.default_rng(7796)
    x = np.zeros(int(SR * (secs + 2)))
    m = int(SR * 0.28)
    put(x, band(r.normal(size=m), 120, 700) * np.sin(np.pi * np.linspace(0, 1, m) ** 1.4) * 2.2, 0.0, 0.6)
    put(x, _don75(r, 1.0, 37.0, 1.4), at, 1.4)
    k = int(SR * 0.8)
    z = np.arange(k) / SR
    put(x, (band(r.normal(size=k), 220, 1500) * 2.6 + band(r.normal(size=k), 1500, 6000) * 0.7) * np.exp(-z * 6.5) * np.minimum(1, z / 0.015), at, 0.9)
    return inside(x[:int(SR * secs)], 1.2, 2800, 0.20, 7797)


def tremble75(secs=6.03):
    """It is shaking: water that shivers, like a bowl on a table when a train goes by."""
    def one(r):
        n = int(SR * secs)
        v = np.arange(n) / SR
        k = 0.55 + 0.45 * np.sin(2 * np.pi * 10.2 * v + 0.8 * np.sin(2 * np.pi * 0.9 * v))
        x = band(r.normal(size=n), 60, 260) * k ** 2 * 1.9 + band(r.normal(size=n), 1100, 4200) * k ** 3 * 0.55
        for at in np.arange(0.05, secs - 0.2, 0.098):
            put(x, _drop(int(at * 1000), r.uniform(900, 1700), 0.4), at, 0.10 * r.uniform(0.2, 1))
        return x[:n]
    return loop(wide(one, (7801, 7802)), 0.5)


def other75(secs=1.6, at=0.02):
    """A knock from the other side. Knuckles, a lot of water in between."""
    r = np.random.default_rng(7811)
    x = np.zeros(int(SR * (secs + 1)))
    put(x, _don75(r, 1.0, 84.0, 0.7), at, 1.0)
    put(x, modes([(196, 1.0, 20), (331, 0.6, 30), (512, 0.3, 42)], 0.4, 1.0, 0.2, 7812), at, 0.7)
    m = int(SR * 0.7)
    q = np.arange(m) / SR
    put(x, band(r.normal(size=m), 700, 3000) * np.sin(2 * np.pi * 8 * q) ** 2 * np.exp(-q * 6) * 0.9, at + 0.02, 0.5)
    return inside(x[:int(SR * secs)], 1.5, 1500, 0.34, 7813)


def lampout75(secs=1.3, at=0.03):
    """A street lamp a long way off: clack, and the hum lies down."""
    r = np.random.default_rng(7821)
    n = int(SR * (secs + 1))
    x = np.zeros(n)
    m = int(SR * 0.9)
    q = np.arange(m) / SR
    put(x, modes([(730, 1.0, 34), (1490, 0.7, 48), (2630, 0.35, 70)], 0.35, 1.0, 0.6, 7822), at, 1.0)
    ph = 2 * np.pi * np.cumsum(100 * np.exp(-q * 1.1)) / SR
    put(x, (np.sin(ph) + 0.7 * np.sin(2 * ph) + 0.4 * np.sin(3 * ph)) * np.exp(-q * 5.5), at + 0.01, 0.55)
    return inside(x[:int(SR * secs)], 1.6, 2600, 0.34, 7823)


def buzz75(secs=8.03):
    """Lamps on poles along a road, and a machine that sells cold tea to nobody."""
    def one(r):
        n = int(SR * secs)
        v = np.arange(n) / SR
        x = sum(a * np.sin(2 * np.pi * 100 * k * v + r.uniform(0, 6)) for k, a in ((1, 1.0), (2, 0.7), (3, 0.35), (4, 0.25), (6, 0.12))) * (0.92 + 0.08 * np.sin(2 * np.pi * 0.25 * v))
        return x * 0.5 + band(r.normal(size=n), 90, 420) * 0.35
    return loop(wide(one, (7831, 7832)), 0.5)


def fall75(secs=2.8, at=0.02):
    """A wall of water lets go. All of it, straight down. Then the road is only a road."""
    n = int(SR * secs)
    v = np.arange(n) / SR
    e = np.interp(v, (0, at, at + 0.22, at + 0.42, at + 0.9, secs), (0, 0.10, 0.75, 1.0, 0.30, 0.0)) ** 1.2

    def one(r):
        x = (band(r.normal(size=n), 45, 260) * 2.6 + band(r.normal(size=n), 260, 1700) * 1.5 + band(r.normal(size=n), 1700, 7500) * 0.8) * e
        put(x, _don75(r, 0.9, 44.0, 1.2), at + 0.34, 1.0)
        for d in r.uniform(at + 0.7, secs - 0.3, 30):
            put(x, _drop(int(d * 877), r.uniform(700, 2400), 0.3), d, 0.4 * r.uniform(0.1, 1))
        return x[:n]
    return wide(one, (7841, 7842))


def dark75(secs=7.03):
    """The other one. No breath, no feet. It sounds like wet paper that is being unrolled."""
    def one(r):
        n = int(SR * secs)
        v = np.arange(n) / SR
        g = 0.35 + 0.65 * np.clip(np.sin(2 * np.pi * v / 2.34 + r.uniform(0, 0.4)), 0, 1) ** 2
        x = band(r.normal(size=n), 700, 3400) * g * 0.55 + band(r.normal(size=n), 34, 95) * 2.4
        for at in r.uniform(0, secs - 0.1, 150):
            m = int(SR * r.uniform(0.004, 0.016))
            put(x, band(r.normal(size=m), 900, 5200) * np.hanning(m), at, r.uniform(0.2, 1.6) * np.interp(at, v, g))
        return x[:n]
    return loop(wide(one, (7851, 7852)), 0.5)


def reach75(secs=2.4, top=1.55):
    """It has seen that nobody is in the way any more. Loudest at 1.55."""
    n = int(SR * secs)
    v = np.arange(n) / SR
    e = np.where(v < top, (np.minimum(v / top, 1)) ** 2.0, np.exp(-np.maximum(v - top, 0) * 40))

    def one(r):
        x = (band(r.normal(size=n), 34, 130) * 4.2 + band(r.normal(size=n), 800, 4200) * 0.8 * (0.6 + 0.4 * np.sin(2 * np.pi * (5 + 6 * v) * v))) * e
        for at in np.sort(r.uniform(0.1, top, 70)):
            m = int(SR * 0.012)
            put(x, band(r.normal(size=m), 900, 5200) * np.hanning(m), at, 2.2 * (at / top) ** 2)
        return x[:n]
    return wide(one, (7861, 7862))


def palms75(secs=8.03):
    """Wet palms along the other side of a wall. Set down, drag, let go. Set down."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n + SR)
        for i, at in enumerate(np.arange(0.10, secs - 0.9, 0.56)):
            m = int(SR * 0.10)
            q = np.arange(m) / SR
            put(x, band(r.normal(size=m), 140, 1300) * np.exp(-q * 40) * 3.0, at, 0.9 if i % 2 else 0.7)
            k = int(SR * 0.42)
            z = np.linspace(0, 1, k)
            f = r.uniform(330, 470) * (1 + 0.12 * np.sin(np.pi * z))
            ph = 2 * np.pi * np.cumsum(f) / SR
            put(x, (0.10 * np.sin(ph) * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * z * 0.42)) + band(r.normal(size=k), 500, 2600) * 0.45) * np.sin(np.pi * z) ** 1.2, at + 0.07, 0.8)
        return x[:n]
    return loop(wide(one, (7871, 7872)), 0.4)


def field75(secs=12.03):
    """Early morning on the rice fields: water finds its way from one field to the next, sparrows, two frogs that are still up."""
    def one(r):
        n = int(SR * secs)
        x = 0.10 * band(r.normal(size=n), 700, 3600) + np.asarray(_sparrows(r, n, 16, 0.5), float)[:n] * 0.55
        for at in r.uniform(0, secs - 0.3, 60):
            put(x, _drop(int(at * 997), r.uniform(500, 1300), 0.3), at, 0.20 * r.uniform(0.2, 1))
        for at0, hz in ((1.4, 1180), (6.7, 1050)):               # a tree frog
            for j in range(9):
                m = int(SR * 0.085)
                q = np.arange(m) / SR
                put(x, np.sin(2 * np.pi * hz * q) * (0.5 + 0.5 * np.sin(2 * np.pi * 62 * q)) * np.hanning(m), at0 + 0.19 * j, 0.10)
        return x[:n]
    return loop(wide(one, (7881, 7882)))


def rice75(secs=1.0, at=0.06):
    """A rice ball is set down on a leaf."""
    r = np.random.default_rng(7891)
    x = np.zeros(int(SR * (secs + 1)))
    m = int(SR * 0.16)
    q = np.arange(m) / SR
    put(x, band(r.normal(size=m), 1200, 5200) * np.exp(-q * 30) * 1.2, at - 0.02, 0.6)
    put(x, band(r.normal(size=m), 90, 480) * np.exp(-q * 42) * 4.0, at, 1.0)
    return inside(x[:int(SR * secs)], 0.4, 3200, 0.12, 7892)


TAMBOSET = dict(fue75=(fue75, 0.75), taiko75=(taiko75, 0.88), two75=(two75, 0.80), rain75=(rain75, 0.55), brolly75=(brolly75, 0.55), skin75=(skin75, 0.55), bump75=(bump75, 0.82), soft75=(soft75, 0.80), low75=(low75, 0.84), lean75=(lean75, 0.82), eyes75=(eyes75, 0.75), rush75=(rush75, 0.88), hop75=(hop75, 0.90), step75=(step75, 0.90),
                tremble75=(tremble75, 0.60), other75=(other75, 0.86), lampout75=(lampout75, 0.80), buzz75=(buzz75, 0.45), fall75=(fall75, 0.88), dark75=(dark75, 0.65), reach75=(reach75, 0.88), palms75=(palms75, 0.65), field75=(field75, 0.50), rice75=(rice75, 0.70))


# ---------------------------------------------------------------- EP76: a fire lookout, a ridge, eleven people who never move
Q76 = 0.36
TUNE76 = [(0, 69, 3, .9), (3, 71, 1, .5), (4, 74, 2, .8), (6, 73, 3, .9), (9, 71, 3, .7), (12, 69, 3, .8), (15, 66, 1, .5), (16, 67, 2, .7), (18, 64, 6, .9),
          (24, 69, 3, .9), (27, 71, 1, .5), (28, 74, 2, .8), (30, 76, 3, 1.0), (33, 74, 3, .7), (36, 73, 2, .8), (38, 71, 1, .5), (39, 69, 3, .8), (42, 62, 5, .9)]
BASS76 = [(0, 50), (6, 45), (12, 47), (18, 40), (24, 50), (30, 43), (36, 45), (42, 38)]


def ridge76(secs=17.4):
    """Ours: a slow waltz on a gut-string guitar, the kind one man plays to nobody."""
    n = int(SR * secs)
    x = np.zeros(n + 4 * SR)
    for i, (a, m, long, g) in enumerate(TUNE76):
        put(x, _nylon(m, min(3.2, long * Q76 + 1.4), g, 7600 + i), 0.02 + a * Q76, 0.62)
    for i, (a, m) in enumerate(BASS76):
        put(x, _nylon(m, 3.0, 0.9, 7640 + i), 0.02 + a * Q76, 0.55)
        for j, (o, q) in enumerate(((2, 12), (3, 16 if m in (50, 43, 45, 38) else 15), (4, 19), (5, 16 if m in (50, 43, 45, 38) else 15))):
            put(x, _nylon(m + q, 1.6, 0.42, 7660 + 5 * i + j), 0.02 + (a + o) * Q76, 0.34)
    return inside(x[:n], 2.0, 3600, 0.24, 7690)


def _grass76(r, n, rate=0.5):
    """Dry stalks rubbing against each other when a gust runs through."""
    t = np.arange(n) / SR
    g = np.clip(0.42 + 0.34 * np.sin(2 * PI * t * round(rate * n / SR) / (n / SR) + 1.0) + 0.24 * np.sin(2 * PI * t * round(1.7 * rate * n / SR) / (n / SR) + 4.0), 0.03, 1)
    x = band(r.normal(size=n), 2600, 8200) * g ** 1.6 * 0.9
    tick = (r.random(n) < 26 / SR) * r.normal(size=n) * g
    return x + band(np.convolve(tick, np.exp(-np.arange(400) / 60), "same"), 1800, 7000) * 3.2


def wind76(secs=13.0):
    """The ridge at sunset: a wide slow wind, dry grass, nothing else for twenty miles."""
    def f(r):
        n = int(SR * secs) + 4410
        t = np.arange(n) / SR
        g = 0.55 + 0.30 * np.sin(2 * PI * t * 2 / secs + 0.6) + 0.15 * np.sin(2 * PI * t * 5 / secs)
        x = band(r.normal(size=n), 60, 420) * g * 2.6 + band(r.normal(size=n), 420, 1300) * g ** 2 * 0.8
        return loop(x + _grass76(r, n, 0.22) * 0.55, 0.1)
    return wide(f, (7701, 7702))


def tower76(secs=12.0):
    """A glass room on legs at night: the wind hums in a wire, a pane ticks, boards settle."""
    def f(r):
        n = int(SR * secs) + 4410
        t = np.arange(n) / SR
        g = 0.55 + 0.45 * np.sin(2 * PI * t * 1 / secs * 2 + 2.0)
        x = band(r.normal(size=n), 70, 360) * (0.5 + 0.5 * np.abs(g)) * 1.8
        x += np.sin(2 * PI * np.cumsum(233 + 7 * np.sin(2 * PI * t * 3 / secs)) / SR) * np.abs(g) ** 2 * 0.055 + np.sin(2 * PI * np.cumsum(349 + 9 * np.sin(2 * PI * t * 3 / secs)) / SR) * np.abs(g) ** 3 * 0.030
        for at, q in ((1.7, .7), (1.92, .4), (5.6, .5), (8.8, .8), (9.01, .5), (9.3, .3)):
            put(x, _wood(r, q, 1.35, 0.2), at, 0.20)
        for k in range(int(secs * 2.2)):                        # crickets far below
            at = k / 2.2 + 0.03 * r.normal()
            if 0 < at < secs - 0.3:
                v = np.arange(int(SR * 0.16)) / SR
                put(x, np.sin(2 * PI * 4150 * v) * (np.sin(2 * PI * 31 * v) > 0) * np.sin(PI * v / 0.16) * 0.045, at, 1.0)
        return loop(x, 0.1)
    return wide(f, (7711, 7712))


def raven76(secs=2.6):
    """Four beats of big wings, claws on felt, and one dry word."""
    r = np.random.default_rng(7721)
    x = np.zeros(int(SR * secs))
    for i, at in enumerate((0.04, 0.27, 0.49, 0.69)):
        k = int(SR * 0.20)
        v = np.arange(k) / k
        put(x, band(r.normal(size=k), 90, 1500 - 180 * i) * np.sin(PI * v ** 0.6) ** 2, at, 1.5 - 0.22 * i)
    put(x, band(r.normal(size=2200), 200, 1400) * np.exp(-np.arange(2200) / 420), 0.92, 1.6)
    for at, f0, ln in ((1.32, 210, 0.27), (1.70, 188, 0.33)):
        k = int(SR * ln)
        v = np.arange(k) / SR
        f = f0 * (1 + 0.10 * np.sin(PI * v / ln)) * (1 + 0.05 * band(r.normal(size=k), 20, 90))
        p = np.cumsum(f) / SR
        buzz = sum(np.sin(2 * PI * p * h_) * math_exp(-((h_ * f0 - 1150) / 620.0) ** 2) for h_ in range(1, 16)) + 0.28 * band(r.normal(size=k), 700, 2600)
        put(x, buzz * np.sin(PI * np.clip(v / ln, 0, 1)) ** 0.6 * (0.72 + 0.28 * np.sin(2 * PI * 47 * v)), at, 0.42)
    return inside(x, 1.0, 4200, 0.10, 7722)


def wheel76(secs=1.2):
    """The focus wheel of a pair of field glasses: a greased turn with tiny teeth."""
    r = np.random.default_rng(7731)
    n = int(SR * secs)
    x = np.zeros(n)
    for i in range(17):
        put(x, _wood(r, 0.5 + 0.5 * r.random(), 1.6, 0.05), 0.03 + 0.052 * i + 0.006 * r.normal(), 0.16)
    t = np.arange(n) / SR
    x += band(r.normal(size=n), 700, 2600) * np.clip(t / 0.05, 0, 1) * np.clip((0.98 - t) / 0.08, 0, 1) * 0.20
    put(x, _iron(r, 0.5, 0.12, 1.5), 0.99, 0.18)
    return np.stack([x, np.roll(x, 60)], 1)


def gone76(secs=3.0):
    """Eleven people leave without a step: the wind draws in its breath and is not given back."""
    def f(r):
        n = int(SR * secs)
        u = np.arange(n) / n
        g = np.where(u < 0.62, (u / 0.62) ** 2.2, np.exp(-(u - 0.62) * 26))
        lo = np.sin(2 * PI * np.cumsum(92 - 34 * u) / SR) * g * 0.5
        return band(r.normal(size=n), 130, 900) * g * 2.4 + band(r.normal(size=n), 1500, 5200) * g ** 2 * 0.7 + lo
    return wide(f, (7741, 7742))


def book76(secs=1.8):
    """An old cloth-bound logbook pulled over a table and opened: the drag, the spine, the board on the wood."""
    r = np.random.default_rng(7751)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 260, 1700) * np.clip(t / 0.06, 0, 1) * np.clip((0.52 - t) / 0.10, 0, 1) * 0.55
    x[: int(SR * 1.4)] += np.pad(_creak(r, 0.42, 340), (int(SR * 0.66), int(SR * 1.4)))[: int(SR * 1.4)] * 0.20
    k = int(SR * 0.42)
    put(x, band(r.normal(size=k), 900, 5200) * np.sin(PI * np.arange(k) / k) ** 2, 0.72, 0.42)
    put(x, _wood(r, 1.0, 0.72, 0.4), 1.16, 0.75)
    return inside(x, 0.6, 4200, 0.12, 7752)


def pages76(secs=1.7):
    """Forty days under a thumb: a run of pages, then one falls flat."""
    r = np.random.default_rng(7761)
    n = int(SR * secs)
    x = np.zeros(n)
    at = 0.03
    for i in range(20):
        k = int(SR * 0.05)
        put(x, band(r.normal(size=k), 1300, 7600) * np.exp(-np.arange(k) / SR * 90), at, 0.5 + 0.4 * r.random())
        at += 0.074 - 0.0024 * i
    k = int(SR * 0.20)
    put(x, band(r.normal(size=k), 400, 4200) * np.sin(PI * (np.arange(k) / k) ** 0.5) ** 2, at + 0.02, 0.85)
    return np.stack([x, np.roll(x, 70)], 1)


def finger76(secs=1.5):
    """A fingertip under a line of handwriting."""
    r = np.random.default_rng(7771)
    n = int(SR * secs)
    t = np.arange(n) / SR
    g = np.clip(t / 0.10, 0, 1) * np.clip((secs - 0.1 - t) / 0.25, 0, 1) * (0.62 + 0.38 * np.sin(2 * PI * 2.6 * t + 0.4))
    x = band(r.normal(size=n), 1500, 6200) * g
    return np.stack([x, np.roll(x, 50)], 1)


def pats76(secs=1.1):
    """Two pats on a wool blanket rolled tight: 0.05 and 0.51."""
    r = np.random.default_rng(7781)
    x = np.zeros(int(SR * secs))
    for at, g in ((0.05, 1.0), (0.51, 0.85)):
        put(x, modes([(118, 1.0, 34), (196, .6, 46), (310, .3, 60)], 0.30, g, 0.0, 7782), at, 0.9)
        put(x, band(r.normal(size=5200), 240, 1900) * np.exp(-np.arange(5200) / 700), at, 3.2 * g)
    return inside(x, 0.6, 2600, 0.10, 7783)


def _dust76(r, force=1.0, secs=0.34):
    """A boot sole on dry fine dirt: the heel, the roll, the grains."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 80, 420) * np.exp(-t * 34) * 4.4 + band(r.normal(size=n), 900, 4800) * (np.exp(-t * 26) * 0.9 + 0.8 * np.exp(-((t - 0.13) / 0.05) ** 2))
    return x * force


def trail76(secs=6.0):
    """Uphill on a dirt trail, a step every half second, a pack that creaks."""
    def f(r):
        n = int(SR * secs) + 4410
        x = np.zeros(n)
        for i in range(int(secs / 0.5)):
            put(x, _dust76(r, 0.9 if i % 2 else 1.0), 0.04 + 0.5 * i + 0.012 * r.normal(), 0.9)
            if i % 2:
                put(x, _creak(r, 0.20, 520), 0.16 + 0.5 * i, 0.10)
        return loop(x, 0.1)
    return wide(f, (7791, 7792))


def stand76(secs=2.4):
    """One boot, then the other, put exactly where somebody already stood: 0.05 and 0.72."""
    r = np.random.default_rng(7801)
    x = np.zeros(int(SR * secs))
    put(x, _dust76(r, 1.0, 0.5), 0.05, 1.0), put(x, _dust76(r, 0.9, 0.5), 0.72, 1.0)
    return inside(x, 1.0, 5200, 0.06, 7802)


def pencil76(secs=1.8):
    """A pencil writes two words and a number."""
    r = np.random.default_rng(7811)
    n = int(SR * secs)
    x = np.zeros(n)
    for at, ln in ((0.04, .10), (0.16, .07), (0.27, .13), (0.44, .09), (0.55, .16), (0.76, .08), (0.95, .15), (1.16, .08), (1.30, .22)):
        k = int(SR * ln)
        v = np.arange(k) / k
        put(x, band(r.normal(size=k), 1700, 6400) * np.sin(PI * v) ** 0.7 * (0.7 + 0.3 * np.sin(2 * PI * 90 * v * ln)), at, 0.9)
        put(x, _wood(r, 0.4, 1.5, 0.05), at, 0.10)
    return np.stack([x, np.roll(x, 40)], 1)


def light76(secs=3.4):
    """A light goes on, half a mile away. Nobody could hear that. The bulb hums anyway."""
    r = np.random.default_rng(7821)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    put(x, _iron(r, 0.8, 0.14, 1.2), 0.03, 0.55), put(x, _wood(r, 0.8, 1.3, 0.10), 0.05, 0.35)
    g = np.clip((t - 0.06) / 0.25, 0, 1) * np.clip((secs - t) / 1.2, 0, 1)
    x += sum(np.sin(2 * PI * 120 * h_ * t + h_) / h_ ** 1.3 for h_ in (1, 2, 3, 5, 8)) * g * 0.085
    return inside(x, 1.6, 3400, 0.30, 7822)


MIRADORSET = dict(ridge76=(ridge76, 0.75), wind76=(wind76, 0.60), tower76=(tower76, 0.55), raven76=(raven76, 0.80), wheel76=(wheel76, 0.65), gone76=(gone76, 0.80), book76=(book76, 0.80), pages76=(pages76, 0.75), finger76=(finger76, 0.60), pats76=(pats76, 0.85), trail76=(trail76, 0.75), stand76=(stand76, 0.85), pencil76=(pencil76, 0.65), light76=(light76, 0.75))


# ---------------------------------------------------------------- EP77: starlings
Q77 = 0.62                                                      # a quarter note
TUNE77 = [(0, 69, 2.0), (2, 72, 1.0), (3, 74, 2.5), (5.5, 72, 0.5), (6, 69, 1.5), (7.5, 67, 0.5), (8, 65, 1.0), (9, 62, 3.0), (12, 65, 1.0), (13, 67, 1.0), (14, 69, 2.0), (16, 77, 2.0), (18, 76, 1.0), (19, 72, 2.0), (21, 69, 1.0), (22, 67, 1.0), (23, 69, 3.0), (26, 62, 2.0)]
BASS77 = [(0, 38, (45, 50)), (3, 46, (50, 53)), (6, 41, (48, 53)), (9, 38, (45, 50)), (12, 41, (48, 53)), (14, 45, (52, 57)), (16, 46, (53, 58)), (19, 48, (55, 60)), (22, 43, (50, 55)), (25, 38, (45, 50))]


def _clars77(midi, secs, force=1.0, seed=1):
    """One brass string of a small old harp: a bright start and a very long bell-like end."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 440 * 2 ** ((midi - 69) / 12)
    x = np.zeros(n)
    for k in range(1, 13):
        fk = f * k * (1 + 0.00009 * k * k)
        if fk > 11000:
            break
        g = abs(math_sin(k * 0.21)) / k ** 0.85
        x += g * np.sin(2 * PI * fk * t + r.uniform(0, 6.28)) * (0.65 * np.exp(-t * (0.75 + 0.34 * k)) + 0.35 * np.exp(-t * (0.35 + 0.10 * k)))
    x += 0.20 * band(r.normal(size=n), 1500, 6000) * np.exp(-t * 120)
    return force * x * np.minimum(1, t / 0.0015)


def slow77(secs=17.4):
    """Ours: a slow air for one small harp, by a window."""
    n = int(SR * secs)
    x = np.zeros(n + 6 * SR)
    for i, (a, m, long) in enumerate(TUNE77):
        put(x, _clars77(m, 4.2, 1.0, 7710 + i), 0.02 + a * Q77, 0.60)
    for i, (a, m, up) in enumerate(BASS77):
        put(x, _clars77(m, 5.0, 1.0, 7740 + i), 0.02 + a * Q77, 0.50)
        for j, q in enumerate(up):
            put(x, _clars77(q, 3.6, 0.7, 7760 + 3 * i + j), 0.02 + (a + 1 + j) * Q77, 0.34)
    return inside(x[:n], 2.6, 4200, 0.30, 7790)


def _wing77(r, force=1.0, low=1.0, secs=0.10):
    """One beat of a starling's wings, close by."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.sin(PI * np.clip(t / secs, 0, 1)) ** 2 * np.exp(-t * 14)
    return force * e * (1.5 * band(r.normal(size=n), 260 * low, 1100 * low) + 0.9 * band(r.normal(size=n), 1200, 5200))


def _many77(r, n, rate, lo=0.3, near=1.0):
    """Wingbeats of a lot of birds: rate per second (a number or an array of n)."""
    x = np.zeros(n + SR)
    m = np.broadcast_to(np.asarray(rate, float), (n,))
    at = np.flatnonzero(r.random(n) < m / SR)
    bank_ = [_wing77(np.random.default_rng(100 + k), 1.0, 0.7 + 0.08 * k, 0.07 + 0.006 * k) for k in range(12)]
    for i in at:
        b = bank_[int(r.integers(12))]
        x[i:i + len(b)] += b * r.uniform(lo, 1.0) ** 2 * near
    return x[:n]


def flock77(secs=13.0):
    """Ten thousand of them turning over one roof: it comes and goes like surf, but it is feathers."""
    def f(r):
        n = int(SR * (secs + 0.4))
        t = np.arange(n) / SR
        g = 0.42 + 0.33 * np.sin(2 * PI * t * 3 / secs + 0.4) + 0.25 * np.sin(2 * PI * t * 5 / secs + 2.0)
        g = np.clip(g, 0.06, 1)
        a = band(r.normal(size=n), 300, 1400) * g ** 1.4 * 1.5 + band(r.normal(size=n), 1400, 6500) * g ** 2.2 * 0.9
        a *= 1 + 0.35 * band(r.normal(size=n), 6, 14) / 0.02 * 0.02
        return loop(a + _many77(r, n, 170 * g, 0.2) * 0.45, 0.4)
    return wide(f, (7801, 7802))


def rush77(secs=5.0):
    """They pour in through an opening. Fullest at 1.6."""
    def f(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        g = np.interp(t, (0, 0.5, 1.6, 3.4, secs), (0.03, 0.35, 1.0, 0.8, 0.0))
        return band(r.normal(size=n), 220, 1500) * g ** 1.5 * 2.2 + band(r.normal(size=n), 1500, 7000) * g ** 2 * 0.9 + _many77(r, n, 260 * g, 0.25) * 1.3
    x = wide(f, (7811, 7812))
    return inside(x.mean(1), 0.5, 4200, 0.25, 7813) * 0.5 + x


def room77(secs=7.0):
    """A small room full of wings."""
    def f(r):
        n = int(SR * (secs + 0.3))
        t = np.arange(n) / SR
        g = 0.75 + 0.25 * np.sin(2 * PI * t * 4 / secs + 1.0)
        return loop(band(r.normal(size=n), 240, 1600) * g * 1.3 + _many77(r, n, 210 * g, 0.25) * 1.4 + _sparrows(r, n, 14, 0.9), 0.3)
    return wide(f, (7821, 7822))


def _talk77(r, n, rate):
    """Starlings among themselves: clicks, wheezes, a long falling whistle now and then. rate per second (array of n)."""
    x = np.zeros(n + 2 * SR)
    at = np.flatnonzero(r.random(n) < np.asarray(rate, float) / SR)
    for i in at:
        q = r.random()
        if q < 0.50:                                            # clicks
            for k in range(int(r.integers(3, 9))):
                m = int(SR * 0.012)
                u = np.arange(m) / m
                put(x, np.sin(2 * PI * r.uniform(1800, 4200) * np.arange(m) / SR) * (1 - u) ** 2, i / SR + 0.055 * k, 0.22)
        elif q < 0.82:                                          # a chirp that wobbles
            m = int(SR * r.uniform(0.07, 0.20))
            u = np.arange(m) / m
            fr = r.uniform(2100, 4300) * (1 + 0.16 * np.sin(2 * PI * r.uniform(2, 6) * u) - 0.10 * u)
            put(x, np.sin(2 * PI * np.cumsum(fr) / SR) * np.sin(PI * u), i / SR, 0.20)
        elif q < 0.93:                                          # a wheeze
            m = int(SR * r.uniform(0.12, 0.30))
            u = np.arange(m) / m
            put(x, band(r.normal(size=m), 2400, 5200) * np.sin(PI * u) * (0.5 + 0.5 * np.sin(2 * PI * 38 * u * m / SR)), i / SR, 0.50)
        else:                                                   # the long whistle down
            m = int(SR * r.uniform(0.45, 0.80))
            u = np.arange(m) / m
            fr = r.uniform(3000, 3900) * (1 - 0.52 * u ** 0.7)
            put(x, np.sin(2 * PI * np.cumsum(fr) / SR) * np.sin(PI * u) ** 0.7, i / SR, 0.13)
    return x[:n]


def chat77(secs=11.0):
    """The whole roof talks."""
    def f(r):
        n = int(SR * (secs + 0.4))
        return loop(_talk77(r, n, np.full(n, 34.0)) + _many77(r, n, 26.0, 0.1) * 0.3, 0.4)
    x = wide(f, (7831, 7832))
    y = wide(lambda r: loop(_talk77(r, int(SR * (secs + 0.4)), np.full(int(SR * (secs + 0.4)), 60.0)), 0.4), (7833, 7834))
    return x + 0.35 * np.stack([band(y[:, 0], 900, 3600), band(y[:, 1], 900, 3600)], 1)


def hush77(secs=5.0):
    """And then nobody says anything. The last of them at 1.3; one small click at 3.1."""
    def f(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        g = np.interp(t, (0, 0.5, 1.15, 1.35, secs), (1.0, 0.8, 0.10, 0.0, 0.0))
        x = _talk77(r, n, 60 * g) * np.interp(t, (0, 1.2, 1.6), (1, 0.8, 0)) + _many77(r, n, 60 * g, 0.1) * 0.4
        return x
    x = wide(f, (7841, 7842))
    n = len(x)
    m = int(SR * 0.012)
    for k in range(2):
        y = np.zeros(n)
        put(y, np.sin(2 * PI * 2600 * np.arange(m) / SR) * (1 - np.arange(m) / m) ** 2, 3.1 + 0.09 * k, 0.10)
        x += y[:, None]
    return x


def hail77(secs=3.6):
    """Beaks and bodies on boards. First hit at 0.02, thickest until 1.2."""
    r = np.random.default_rng(7851)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    t = 0.0
    while t < secs - 0.5:
        g = math_exp(-0.35 * t)
        put(x, _wood(r, r.uniform(0.25, 1.0) * g, r.uniform(0.75, 1.9), 0.16), 0.02 + t, 0.9)
        if r.random() < 0.24:
            put(x, modes([(118, 1.0, 20), (205, 0.7, 28), (420, 0.35, 40)], 0.3, r.uniform(0.5, 1.0) * g, 0.4, int(r.integers(1 << 30))), 0.02 + t, 1.2)
        t += r.exponential(0.028) + 0.004 + 0.012 * t
    a = _many77(r, n, 120 * np.interp(np.arange(n) / SR, (0, 0.3, 2.2, secs), (0.6, 1, 0.5, 0.0)), 0.2) * 0.9
    return inside(x[:n] + a, 0.45, 3400, 0.30, 7852)


def pecks77(secs=9.0):
    """They have not gone. A beak, a claw, a beak, here and there on the boards and the roof."""
    r = np.random.default_rng(7861)
    n = int(SR * (secs + 0.3))
    x = np.zeros(n + SR)
    for _ in range(44):
        a = r.uniform(0, secs)
        for k in range(int(r.integers(1, 5))):
            put(x, _wood(r, r.uniform(0.2, 0.7), r.uniform(1.0, 2.1), 0.10), a + 0.075 * k, 0.7)
    x = x[:n] + _many77(r, n, 14.0, 0.15) * 0.5 + _talk77(r, n, np.full(n, 3.0)) * 0.35
    return loop(inside(band(x, 90, 4600), 0.5, 2600, 0.35, 7862), 0.3)


def _leafshut77(r, force=1.0):
    return modes([(148, 1.0, 17), (263, 0.8, 24), (540, 0.5, 36), (1180, 0.25, 60)], 0.6, force, 0.7, int(r.integers(1 << 30)))


def shut77(secs=2.2):
    """Two old shutters: the hinges from 0, they meet at 0.72, the bar drops into its hooks at 1.32."""
    r = np.random.default_rng(7871)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _hinge(r, 0.60, 250, 390, 0.30), 0.06), put(x, _hinge(r, 0.52, 310, 420, 0.22), 0.14)
    put(x, _leafshut77(r, 1.0), 0.72, 1.1), put(x, _leafshut77(r, 0.6), 0.755, 1.0)
    put(x, _straws(r, 0.34, 30, 0.10), 0.94)
    put(x, _wood(r, 0.8, 0.72, 0.4), 1.32, 1.4), put(x, _iron(r, 0.5, 0.5, 1.2), 1.325, 0.5), put(x, _wood(r, 0.5, 0.8, 0.4), 1.40, 1.2)
    return inside(x[:n], 0.45, 3000, 0.28, 7872)


def unbar77(secs=1.6):
    """The bar comes out of its hooks (0.03) and stands in the corner (0.71)."""
    r = np.random.default_rng(7881)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _wood(r, 0.7, 0.75, 0.4), 0.03, 1.2), put(x, _iron(r, 0.4, 0.5, 1.2), 0.035, 0.45), put(x, _straws(r, 0.30, 30, 0.08), 0.10)
    put(x, _wood(r, 0.8, 0.62, 0.4), 0.71, 1.4), put(x, _wood(r, 0.3, 0.7, 0.4), 0.80, 1.0)
    return inside(x[:n], 0.45, 3000, 0.28, 7882)


def open77(secs=4.4):
    """Both shutters thrown back (they hit the wall at 0.66), and the whole morning comes in."""
    r = np.random.default_rng(7891)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n + SR)
    put(x, _hinge(r, 0.55, 380, 260, 0.26), 0.06)
    put(x, _leafshut77(r, 0.8), 0.66, 1.0), put(x, _leafshut77(r, 0.5), 0.72, 1.0)
    y = inside(x[:n], 0.45, 3000, 0.25, 7892)
    g = np.interp(t, (0, 0.10, 0.75, 1.8, secs), (0, 0.05, 1.0, 0.5, 0.0))
    return y + wide(lambda q: (band(q.normal(size=n), 160, 900) * 1.2 + band(q.normal(size=n), 900, 6000) * 0.5) * g ** 1.4 * 0.9, (7893, 7894))


def soul77(secs=5.0):
    """One small bird in the air of a room: soft, quick, never still."""
    def f(r, k):
        n = int(SR * (secs + 0.2))
        x = np.zeros(n + SR)
        t = 0.0
        while t < secs + 0.1:
            on = 0.5 + 0.5 * math_sin(2 * 3.14159265 * 2 * t / secs + 1.2 * k)
            put(x, _wing77(r, 1.0, 1.15, 0.075), t, 0.35 + 0.65 * on)
            t += 1 / 13.6 * r.uniform(0.94, 1.06)
        return loop(x[:n], 0.2)
    return np.stack([f(np.random.default_rng(7901), 0), f(np.random.default_rng(7901), 1)], 1)


def taps77(secs=2.0):
    """It flies against the boards: 0.05, 0.42, 0.88, 1.20."""
    r = np.random.default_rng(7911)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for a, g in ((0.05, 0.9), (0.42, 0.6), (0.88, 1.0), (1.20, 0.7)):
        put(x, _wood(r, g * 0.5, 1.7, 0.12), a, 1.0)
        for k in range(4):
            put(x, _wing77(r, 1.0, 1.1, 0.06), a - 0.02 + 0.045 * k, 0.9)
    return inside(x[:n], 0.45, 3600, 0.25, 7912)


def soot77(secs=3.0):
    """Something comes down the chimney: a trickle (0.05), a clump (0.44), a fall (0.86)."""
    r = np.random.default_rng(7921)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for a, g, long in ((0.05, 0.35, 0.5), (0.44, 0.7, 0.6), (0.86, 1.0, 1.4)):
        put(x, _straws(r, long, 160, 0.22 * g), a), put(x, _thud(r, 0.7 * g, 0.5), a + 0.03, 1.2)
    x = x[:n] + _many77(r, n, 90 * np.interp(np.arange(n) / SR, (0, 0.6, 1.4, 2.4, secs), (0, 0.15, 1, 1, 0)), 0.2) * 0.9
    return inside(band(x, 50, 3800), 0.9, 1500, 0.45, 7922)


def tick77(secs=1.4):
    """A finger against a pendulum: the last tick (0.04), and brass that stops ringing."""
    r = np.random.default_rng(7931)
    x = np.zeros(int(SR * secs) + SR)
    put(x, _wood(r, 0.6, 1.8, 0.10), 0.04, 1.0), put(x, modes([(1310, 0.7, 16), (2890, 0.4, 26), (4700, 0.2, 40)], 0.5, 0.6, 0.2, 7), 0.045, 0.5), put(x, _wood(r, 0.25, 1.2, 0.10), 0.16, 1.0)
    return inside(x[:int(SR * secs)], 0.4, 3600, 0.22, 7932)


ROOSTSET = dict(slow77=(slow77, 0.75), flock77=(flock77, 0.60), rush77=(rush77, 0.85), room77=(room77, 0.70), chat77=(chat77, 0.55), hush77=(hush77, 0.60), hail77=(hail77, 0.85), pecks77=(pecks77, 0.60), shut77=(shut77, 0.85), unbar77=(unbar77, 0.80),
                open77=(open77, 0.85), soul77=(soul77, 0.55), taps77=(taps77, 0.70), soot77=(soot77, 0.80), tick77=(tick77, 0.70))


# ---------------------------------------------------------------- EP78: the last slice
Q78 = 0.26
# (eighth, length, midi, force): fingers on low strings, on tiptoe
TUNE78 = [(0, 1, 57, .9), (2, 1, 60, .7), (4, 1, 64, .8), (6, 1, 63, .9), (7, 1, 64, .5), (8, 1, 60, .8), (10, 1, 57, .7), (12, 1, 56, .8), (14, 1, 52, .7),
          (16, 1, 57, .9), (18, 1, 60, .7), (20, 1, 65, .8), (22, 1, 64, .8), (23, 1, 62, .5), (24, 1, 60, .8), (26, 1, 59, .7), (28, 2, 57, .9),
          (32, 1, 69, .8), (34, 1, 68, .7), (36, 1, 69, .7), (38, 1, 65, .8), (39, 1, 64, .5), (40, 1, 62, .8), (42, 1, 65, .7), (44, 1, 64, .8), (46, 1, 60, .7),
          (48, 1, 59, .9), (50, 1, 62, .7), (52, 1, 65, .8), (54, 1, 64, .8), (55, 1, 63, .5), (56, 1, 64, .8), (58, 1, 56, .7), (60, 2, 57, .9)]
BASS78 = [(0, 33), (4, 40), (8, 33), (12, 40), (16, 33), (20, 38), (24, 40), (28, 33), (32, 38), (36, 38), (40, 38), (44, 33), (48, 40), (52, 40), (56, 40), (60, 33)]


def _pizz78(midi, force, seed):
    """One finger on a gut string: short, round, a knock of wood in it."""
    f = 440 * 2 ** ((midi - 69) / 12)
    n = int(SR * 0.9)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    y = sum(np.sin(2 * PI * f * k * (1 + 0.0004 * k * k) * t + 0.3 * k) * np.exp(-t * (5.0 + 3.6 * k)) / k ** 1.35 for k in range(1, 9) if f * k < 9000)
    y = y * np.minimum(1, t / 0.0018) + band(r.normal(size=n), 300, 1500) * np.exp(-t / 0.007) * 0.35
    return y * force


def tiptoe78(secs=17.0):
    """Plucked strings that try not to wake anybody. Eighth 0.26 s from 0.02; the second half starts at 8.34."""
    n = int(SR * secs)
    x, b = np.zeros(n + 2 * SR), np.zeros(n + 2 * SR)
    for i, (a, _, k, g) in enumerate(TUNE78):
        put(x, _pizz78(k, g, 9000 + i), 0.02 + a * Q78, 0.55)
        if a % 8 == 6:
            put(x, _pizz78(k + 12, g * 0.35, 9100 + i), 0.02 + a * Q78 + 0.012, 0.5)
    for i, (a, k) in enumerate(BASS78):
        put(b, _pizz78(k, 1.0, 9200 + i), 0.02 + a * Q78, 0.75)
    for i in range(64):                                         # nails on a tile keep the time
        if i % 8 in (2, 6, 7):
            put(x, modes([(1750, 0.8, 90), (2900, 0.5, 110), (820, 0.3, 60)], 0.12, 0.5, 0.3, 9300 + i), 0.02 + i * Q78, 0.10 if i % 8 != 7 else 0.06)
    r = room(x[:n] + b[:n] * 0.9, 1.2, 3600, 0.24, 9401)[:n]
    return r


def _nail78(r, force, hz=1.0):
    """One long toenail on fired clay."""
    return modes([(1420 * hz * r.uniform(0.94, 1.06), 0.9, 75), (2480 * hz * r.uniform(0.95, 1.05), 0.55, 95), (4100 * hz, 0.30, 130), (610 * hz, 0.45, 42)], 0.16, force, 0.35, int(r.integers(1, 1 << 30)))


def _toes78(r, force, hz=1.0):
    """A foot comes down: five nails one after the other, then the weight on the tile."""
    x = np.zeros(int(SR * 0.7))
    for i in range(5):
        put(x, _nail78(r, force * r.uniform(0.6, 1.0), hz * (1 + 0.04 * i)), 0.02 + 0.017 * i + r.uniform(0, 0.006))
    put(x, _thud(r, 0.5 * force, 0.3), 0.115, 1.6), put(x, modes([(300 * hz, 0.8, 30), (520 * hz, 0.5, 38)], 0.25, 0.7 * force, 0.1, 5), 0.115, 0.8)
    return x


def step78(seed=0, secs=0.8):
    """Heard from the bed: a foot on the tiles over my head. Nails from 0.02, weight 0.115."""
    r = np.random.default_rng(9500 + seed)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _toes78(r, 0.9, 1.0 - 0.06 * seed), 0.0)
    return inside(band(x[:n], 60, 5200), 0.7, 2600, 0.42, 9510 + seed)


def near78(seed=0, secs=0.9):
    """The same from close by, outside."""
    r = np.random.default_rng(9520 + seed)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _toes78(r, 1.0, 1.05 + 0.05 * seed), 0.0), put(x, _straws(r, 0.25, 60, 0.10), 0.12, 0.8)
    return inside(x[:n], 0.22, 6000, 0.10, 9530 + seed)


def slide78(secs=2.6):
    """A roof tile is pushed aside: clay over clay with grit in between (0.04 to 0.95), it settles at 1.02."""
    r = np.random.default_rng(9541)
    n = int(SR * secs)
    t = np.arange(n) / SR
    g = np.interp(t, (0, 0.04, 0.20, 0.55, 0.92, 1.0, secs), (0, 0.15, 0.9, 0.7, 1.0, 0.0, 0.0))
    j = 0.55 + 0.45 * np.abs(np.sin(2 * PI * (21 * t + 1.4 * np.sin(5 * t))))
    s = band(r.normal(size=n), 380, 2600) * j * g * 1.5 + band(r.normal(size=n), 2600, 7500) * j * g * 0.45
    x = np.concatenate([s, np.zeros(SR)])
    put(x, modes([(420, 0.9, 26), (880, 0.6, 34), (1500, 0.5, 48), (2600, 0.3, 70)], 0.5, 1.0, 0.3, 9542), 1.02, 1.3), put(x, _straws(r, 0.9, 70, 0.10), 0.9)
    return inside(x[:n], 0.5, 3400, 0.30, 9543)


def grit78(secs=2.2):
    """Old dust and crumbs of clay trickle down (from 0.05, thickest at 0.35)."""
    r = np.random.default_rng(9551)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for _ in range(170):
        a = 0.05 + min(1.8, abs(r.normal()) * 0.42 + r.random() * 0.12)
        put(x, modes([(r.uniform(2200, 5200), 0.8, 160), (r.uniform(900, 1800), 0.5, 90)], 0.05, r.uniform(0.05, 0.35), 0.5, int(r.integers(1, 1 << 30))), a, 0.8)
    s = band(r.normal(size=n), 2500, 8000) * np.interp(np.arange(n) / SR, (0, 0.05, 0.35, 1.2, secs), (0, 0.1, 0.5, 0.1, 0)) * 0.12
    return inside(x[:n] + s, 0.4, 4200, 0.20, 9552)


def hook78(secs=1.4):
    """Five nails take hold of the edge of a tile, one after the other: 0.03, 0.10, 0.16, 0.21, 0.27."""
    r = np.random.default_rng(9561)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i, a in enumerate((0.03, 0.10, 0.16, 0.21, 0.27)):
        put(x, _nail78(r, 1.0 - 0.08 * i, 0.92 + 0.05 * i), a)
    put(x, _straws(r, 0.3, 40, 0.06), 0.30)
    return inside(x[:n], 0.45, 4600, 0.26, 9562)


def tap78(secs=0.9):
    """And they wait: three taps, 0.02, 0.18, 0.34."""
    r = np.random.default_rng(9571)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for a, g in ((0.02, 0.9), (0.18, 0.75), (0.34, 1.0)):
        put(x, _nail78(r, g, 1.0), a), put(x, _nail78(r, g * 0.5, 1.1), a + 0.012)
    return inside(x[:n], 0.45, 4600, 0.26, 9572)


def _crick78(r, n, many, hz, force):
    """Crickets: each its own note, its own beat."""
    t = np.arange(n) / SR
    y = np.zeros(n)
    for _ in range(many):
        f, beat, ph, on = hz * r.uniform(0.86, 1.16), r.uniform(1.4, 2.6), r.uniform(0, 1), r.uniform(0.25, 0.5)
        u = (t * beat + ph) % 1.0
        pul = np.clip(np.sin(2 * PI * r.uniform(26, 38) * t), 0, 1) ** 0.7
        y += np.sin(2 * PI * f * t + 3 * np.sin(2 * PI * 0.3 * t)) * pul * np.clip((on - u) / 0.04, 0, 1) * np.clip(u / 0.03, 0, 1) * r.uniform(0.3, 1.0)
    return y * force / many ** 0.5


def kitchen78(secs=13.03):
    """The kitchen at night: an old fridge, a clock far off, crickets behind the window."""
    def f(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        y = sum(np.sin(2 * PI * k * 60 * t + k) * g for k, g in ((1, 0.30), (2, 0.42), (3, 0.10), (4, 0.16), (6, 0.05))) * (0.9 + 0.1 * np.sin(2 * PI * 0.7 * t)) * 0.10
        y = y + band(r.normal(size=n), 90, 700) * 0.030 + band(_crick78(r, n, 5, 4100, 1.0), 2500, 6000) * 0.035
        return loop(y, 1.0)
    return wide(f, (9581, 9582))


def bed78(secs=13.03):
    """A bedroom right under the tiles: crickets through every gap, air over clay, a frog a long way off."""
    def f(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        y = band(_crick78(r, n, 9, 3900, 1.0), 2200, 6500) * 0.10 + band(r.normal(size=n), 120, 900) * (0.055 + 0.030 * np.sin(2 * PI * 2 * t / secs + r.uniform(0, 6)))
        for a in (2.2, 2.75, 7.9, 8.45, 9.0):
            i = int(a * SR)
            u = np.arange(int(0.24 * SR)) / SR
            y[i:i + len(u)] += np.sin(2 * PI * (310 * u + 90 * u * u)) * np.clip(np.sin(2 * PI * 38 * u), 0, 1) * np.sin(PI * u / 0.24) * 0.035
        return loop(y, 1.0)
    return wide(f, (9591, 9592))


def ridge78(secs=11.03):
    """Up on the roof: the whole night full of crickets, wind in dry grass."""
    def f(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        w = 0.6 + 0.4 * np.sin(2 * PI * 2 * t / secs + r.uniform(0, 6))
        return loop(band(_crick78(r, n, 14, 4000, 1.0), 2200, 7000) * 0.14 + band(r.normal(size=n), 140, 1100) * 0.15 * w + band(r.normal(size=n), 2500, 7000) * 0.03 * w ** 2, 1.0)
    return wide(f, (9601, 9602))


def plate78(secs=1.5):
    """A plate is pulled over oilcloth (0.04 to 0.95), the fork on it sings a little."""
    r = np.random.default_rng(9611)
    n = int(SR * secs)
    t = np.arange(n) / SR
    g = np.interp(t, (0, 0.04, 0.16, 0.7, 0.95, secs), (0, 0.1, 1.0, 0.8, 0.0, 0.0))
    s = band(r.normal(size=n), 240, 1500) * g * (0.75 + 0.25 * np.sin(2 * PI * 33 * t)) * 0.9
    x = np.concatenate([s, np.zeros(SR)])
    for a in (0.10, 0.33, 0.61, 0.93):
        put(x, modes([(2650, 0.6, 22), (4350, 0.4, 30), (6100, 0.2, 40)], 0.4, 0.22, 0.2, int(a * 1000)), a, 0.5)
    return inside(x[:n], 0.35, 4200, 0.18, 9612)


def fork78(secs=0.9):
    """A fork goes down on an empty plate (0.03, again 0.13)."""
    r = np.random.default_rng(9621)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for a, g in ((0.03, 1.0), (0.13, 0.5), (0.19, 0.25)):
        put(x, modes([(2350, 0.8, 14), (3900, 0.5, 20), (5600, 0.35, 28), (1180, 0.3, 18)], 0.7, g, 0.3, int(9000 * a)), a)
    return inside(x[:n], 0.40, 5200, 0.22, 9622)


def _spoon78(r, wet, secs=0.5):
    """A spoon goes into something soft in a pot and comes out full."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    y = band(r.normal(size=n), 350, 2400 if not wet else 1300) * np.sin(PI * np.clip(t / 0.26, 0, 1)) * 0.8
    x = np.concatenate([y, np.zeros(SR)])
    put(x, modes([(760, 0.5, 26), (1720, 0.5, 30), (3100, 0.3, 40)], 0.4, 0.55, 0.2, int(r.integers(1, 1 << 30))), 0.10, 0.7)
    if wet:
        put(x, _bubbles(r, 0.3, 40, 180, 520), 0.12, 1.0), put(x, _squash(r, 0.25, 0.7), 0.05, 1.0)
    return x


def rice78(secs=1.2):
    """A spoon in cold rice (0.02)."""
    r = np.random.default_rng(9631)
    x = np.zeros(int(SR * secs) + 2 * SR)
    put(x, _spoon78(r, False), 0.02)
    return inside(x[:int(SR * secs)], 0.4, 4200, 0.2, 9632)


def beans78(secs=1.2):
    """A spoon in the beans (0.02)."""
    r = np.random.default_rng(9641)
    x = np.zeros(int(SR * secs) + 2 * SR)
    put(x, _spoon78(r, True), 0.02)
    return inside(x[:int(SR * secs)], 0.4, 3600, 0.2, 9642)


def munch78(secs=1.5):
    """A full mouth: three chews (0.05, 0.42, 0.78) and it goes down (1.12)."""
    r = np.random.default_rng(9651)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for a, g in ((0.05, 1.0), (0.42, 0.8), (0.78, 0.7)):
        put(x, _squash(r, 0.24, 0.8 * g), a, 1.0), put(x, _straws(r, 0.12, 80, 0.07 * g), a + 0.02)
    u = np.arange(int(0.16 * SR)) / SR
    put(x, np.sin(2 * PI * (150 * u + 900 * u * u)) * np.sin(PI * u / 0.16) ** 2 * 0.8, 1.12)
    return inside(band(x[:n], 80, 3200), 0.25, 2600, 0.10, 9652)


def feast78(secs=4.4):
    """Everything at once: bread, spoon, pot, plate, bread, a glass."""
    r = np.random.default_rng(9661)
    n = int(SR * secs)
    x = np.zeros(n + 2 * SR)
    put(x, _straws(r, 0.22, 170, 0.35), 0.28), put(x, _squash(r, 0.24, 0.8), 0.32), put(x, _spoon78(r, False), 0.70, 0.9), put(x, modes([(2350, 0.8, 14), (3900, 0.5, 20)], 0.6, 0.5, 0.3, 3), 0.98, 0.6)
    put(x, _squash(r, 0.24, 0.8), 1.18), put(x, _straws(r, 0.22, 170, 0.35), 1.80), put(x, _squash(r, 0.24, 0.8), 1.84), put(x, modes([(1900, 0.8, 9), (3300, 0.4, 14)], 0.7, 0.4, 0.2, 4), 2.10, 0.5)
    put(x, _spoon78(r, True), 2.28, 0.9), put(x, _squash(r, 0.24, 0.9), 2.62), put(x, _straws(r, 0.3, 60, 0.12), 2.80), put(x, _wood(r, 0.5, 0.9, 0.2), 2.86, 1.0)
    for a in (3.10, 3.42, 3.74):
        put(x, _squash(r, 0.24, 0.8), a), put(x, _straws(r, 0.12, 80, 0.07), a + 0.02)
    return inside(x[:n], 0.35, 4200, 0.18, 9662)


def belly78(secs=1.9):
    """Two pats on a belly like a drum (0.05, 0.45), and something inside answers (0.95)."""
    r = np.random.default_rng(9671)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for a, g in ((0.05, 1.0), (0.45, 0.85)):
        put(x, modes([(118, 1.0, 11), (188, 0.6, 15), (290, 0.35, 20)], 0.5, g, 0.05, 6), a, 1.0), put(x, band(r.normal(size=int(0.05 * SR)), 300, 2200) * np.exp(-np.arange(int(0.05 * SR)) / SR / 0.008) * 0.8 * g, a)
    u = np.arange(int(0.75 * SR)) / SR
    f = 95 + 55 * np.sin(2 * PI * 2.6 * u) + 30 * np.sin(2 * PI * 7 * u)
    put(x, np.sin(2 * PI * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * PI * 17 * u + 3 * np.sin(9 * u))) * np.sin(PI * u / 0.75) ** 0.8 * 0.42, 0.95)
    return inside(x[:n], 0.35, 2400, 0.16, 9672)


def press78(secs=5.0):
    """A weight settles on a chest: springs, a long low push, no air (fullest at 1.9)."""
    r = np.random.default_rng(9681)
    n = int(SR * secs)
    t = np.arange(n) / SR
    g = np.interp(t, (0, 0.3, 1.9, 3.6, secs), (0, 0.25, 1.0, 0.7, 0))
    x = (np.sin(2 * PI * 41 * t + 0.6 * np.sin(2 * PI * 0.7 * t)) * 0.9 + np.sin(2 * PI * 62 * t) * 0.35 + band(r.normal(size=n), 60, 260) * 1.2) * g * 0.6
    x = np.concatenate([x, np.zeros(SR)])
    for a, h in ((0.10, 1.0), (0.62, 0.86), (1.35, 0.78)):
        put(x, _creak(r, 0.42, 520 * h), a, 0.30), put(x, modes([(910 * h, 0.5, 9), (1370 * h, 0.4, 12)], 0.7, 0.14, 0.05, int(a * 100)), a + 0.05, 0.6)
    return inside(x[:n], 0.6, 1500, 0.25, 9682)


def sunup78(secs=4.6):
    """The first sun comes through the gaps: the push lets go, a chord opens (from 0.2, fullest at 2.0), small birds."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(9691)
    g = np.interp(t, (0, 0.2, 2.0, 3.4, secs), (0, 0.06, 1.0, 0.6, 0))
    y = sum(np.sin(2 * PI * 440 * 2 ** ((k - 69) / 12) * t * (1 + d) + k) * h for k, h in ((57, 0.5), (64, 0.45), (69, 0.4), (73, 0.36), (76, 0.25), (81, 0.12)) for d in (-0.0015, 0.0017)) * g * 0.16
    b = _sparrows(r, n, 9, 0.5) * np.interp(t, (0, 1.0, 2.4, secs), (0, 0, 1, 0.6)) * 0.35
    x = band(y, 80, 5000) + b
    return room(np.concatenate([x, np.zeros(SR // 2)]), 1.4, 4200, 0.30, 9692)[:n]


def blow78(secs=1.6):
    """Six candles, one breath (in 0.0 to 0.35, out 0.40 to 0.85), six wicks."""
    r = np.random.default_rng(9701)
    n = int(SR * secs)
    t = np.arange(n) / SR
    a = band(r.normal(size=n), 700, 4200) * np.interp(t, (0, 0.05, 0.30, 0.36, 2), (0, 0.10, 0.22, 0, 0))
    b = band(r.normal(size=n), 260, 2600) * np.interp(t, (0, 0.40, 0.50, 0.74, 0.88, 2), (0, 0, 1.0, 0.8, 0, 0)) * 1.1
    c = band(r.normal(size=n), 3500, 9000) * np.interp(t, (0, 0.72, 0.80, 1.3, 2), (0, 0, 0.10, 0, 0))
    return inside(a + b + c, 0.35, 5000, 0.14, 9702)


def toot78(secs=1.3):
    """A paper party horn unrolls: 0.03 up, falls back 0.72."""
    r = np.random.default_rng(9711)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = np.interp(t, (0, 0.03, 0.10, 0.60, 0.72, 2), (300, 320, 415, 425, 300, 280)) * (1 + 0.008 * np.sin(2 * PI * 23 * t))
    ph = 2 * PI * np.cumsum(f) / SR
    g = np.interp(t, (0, 0.03, 0.07, 0.62, 0.74, 2), (0, 0, 1, 0.9, 0, 0))
    y = np.tanh(2.4 * (np.sin(ph) + 0.5 * np.sin(2 * ph + 1) + 0.3 * np.sin(3 * ph))) * g * 0.5 + band(r.normal(size=n), 900, 5000) * g * 0.12
    x = np.concatenate([band(y, 280, 6000), np.zeros(SR)])
    put(x, _straws(r, 0.18, 120, 0.12), 0.72)
    return inside(x[:n], 0.4, 4600, 0.2, 9712)


def sleep78(secs=5.2):
    """A small girl asleep with a full stomach: in 0.1, a little whistle out 1.15; again 2.7 and 3.75."""
    r = np.random.default_rng(9721)
    n = int(SR * secs)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for a in (0.1, 2.7):
        y += band(r.normal(size=n), 500, 2600) * np.interp(t, (0, a, a + 0.45, a + 0.85, 9), (0, 0, 0.30, 0, 0))
        e = np.interp(t, (0, a + 1.05, a + 1.35, a + 2.1, 9), (0, 0, 1, 0, 0))
        y += band(r.normal(size=n), 300, 1800) * e * 0.22 + np.sin(2 * PI * np.cumsum(1150 - 180 * np.clip(t - a - 1.05, 0, 1)) / SR) * e ** 2 * 0.045
    return inside(y, 0.35, 4200, 0.14, 9722)


EAVESET = dict(tiptoe78=(tiptoe78, 0.75), step78a=(lambda: step78(0), 0.85), step78b=(lambda: step78(1), 0.85), step78c=(lambda: step78(2), 0.85), near78a=(lambda: near78(0), 0.85), near78b=(lambda: near78(1), 0.85), slide78=(slide78, 0.85),
               grit78=(grit78, 0.60), hook78=(hook78, 0.80), tap78=(tap78, 0.75), kitchen78=(kitchen78, 0.40), bed78=(bed78, 0.45), ridge78=(ridge78, 0.50), plate78=(plate78, 0.65), fork78=(fork78, 0.70), rice78=(rice78, 0.70), beans78=(beans78, 0.70),
               munch78=(munch78, 0.65), feast78=(feast78, 0.80), belly78=(belly78, 0.85), press78=(press78, 0.85), sunup78=(sunup78, 0.65), blow78=(blow78, 0.65), toot78=(toot78, 0.60), sleep78=(sleep78, 0.45))


# ---------------------------------------------------------------- EP79: the gold comb
Q79 = 0.42
# (eighth, length, midi, force): a waltz with a hole in it, for something that turns and turns
TUNE79 = [(0, 4, 74, .9), (4, 1, 72, .6), (5, 1, 71, .6), (6, 4, 69, .8), (10, 2, 65, .6), (12, 3, 67, .7), (15, 1, 69, .5), (16, 2, 67, .6), (18, 5, 64, .8),
          (24, 4, 72, .9), (28, 1, 71, .6), (29, 1, 69, .6), (30, 4, 68, .8), (34, 2, 71, .6), (36, 4, 69, .9)]
BASS79 = [(0, (50, 57, 65)), (6, (53, 60, 65)), (12, (48, 55, 64)), (18, (45, 52, 61)), (24, (50, 57, 65)), (30, (52, 56, 62)), (36, (45, 52, 60))]


def _glass79(midi, secs, force, seed):
    """A wet finger on the rim of a glass, and a tap to start it."""
    f = 440 * 2 ** ((midi - 69) / 12)
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    v = 1 + 0.0022 * np.sin(2 * PI * 4.7 * t + r.uniform(0, 6))
    p = 2 * PI * np.cumsum(f * v) / SR
    y = np.sin(p) + 0.22 * np.sin(2.76 * p) * np.exp(-t * 3.0) + 0.10 * np.sin(2 * p)
    e = np.minimum(1, t / 0.030) * np.exp(-t * 0.95) * np.clip((secs - t) / 0.25, 0, 1)
    return force * (y * e + 0.10 * band(r.normal(size=n), 1800, 6500) * np.exp(-t * 60))


def comb79(secs=17.7):
    """42 eighths of 0.42 s from 0.02: glass over gut strings, in three."""
    n = int(SR * secs)
    x, b = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    for i, (a, d, k, g) in enumerate(TUNE79):
        put(x, _glass79(k, min(3.2, d * Q79 + 1.1), g, 9730 + i), 0.02 + a * Q79, 0.42)
    for i, (a, ch) in enumerate(BASS79):
        put(b, _nylon(ch[0], 2.4, 0.9, 9760 + 3 * i), 0.02 + a * Q79, 0.55)
        for j, w in ((2, ch[1]), (4, ch[2])):
            put(b, _nylon(w, 1.4, 0.5, 9761 + 3 * i + j), 0.02 + (a + j) * Q79, 0.45)
    return room(x[:n] + b[:n], 1.5, 4200, 0.30, 9790)[:n]


def _teeth79(r, secs, force, wet=0.0):
    """Teeth of a comb go down through long hair: a silk hiss with fine ticks in it that slows at the end."""
    n = int(SR * secs)
    u = np.linspace(0, 1, n)
    e = np.clip(u / 0.08, 0, 1) * np.clip((1 - u) / 0.22, 0, 1) * (0.65 + 0.35 * np.sin(PI * u))
    s = band(r.normal(size=n), 1500, 7800) * (0.75 + 0.25 * np.abs(_slosh(n, r, 5, 40, 9))) * e * 1.1 + band(r.normal(size=n), 420, 1500) * e * 0.35
    x = np.concatenate([s, np.zeros(SR)])
    for _ in range(int(46 * secs)):
        at = r.uniform(0.03, 0.92) * secs
        put(x, modes([(3300 * r.uniform(0.8, 1.3), 0.6, 260), (5200 * r.uniform(0.9, 1.1), 0.4, 320)], 0.03, 0.5, 0.2, int(r.integers(1 << 30))), at, 0.16 * r.random())
    return force * x[:n]


def stroke79(seed=0, secs=2.6):
    """One stroke close by (0.05 to 2.1)."""
    r = np.random.default_rng(9800 + seed)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _teeth79(r, 2.05, 1.0), 0.05)
    return inside(x[:n], 0.5, 6500, 0.16, 9810 + seed)


def nine79(secs=16.0):
    """All nine, from across the water, in time with the clock of the pictures: down for 2.3 s of every 3.2, then up."""
    r = np.random.default_rng(9821)
    n = int(SR * secs)
    x = np.zeros(n + 2 * SR)
    for b in range(5):
        for k in range(9):
            g = r.uniform(0.35, 0.9)
            put(x, _teeth79(r, 2.20 + r.uniform(-0.05, 0.05), g), b * 3.2 + 0.03 + r.uniform(0, 0.03), 0.34)
            put(x, _teeth79(r, 0.62, g * 0.4), b * 3.2 + 2.42 + r.uniform(0, 0.03), 0.22)
    y = band(x[:n], 500, 5200)
    return inside(y, 1.5, 3600, 0.42, 9822)


def spring79():
    """A spring in a bowl of rock at night: a thread of water, drops, a cricket or two over the edge."""
    n = int(SR * 14.0)

    def f(r):
        g = 0.55 + 0.15 * np.abs(_slosh(n, r, 0.1, 0.5, 0.6))
        y = 0.42 * _pour(r, 14.0, g) + 0.35 * _lap(r, 14.0, 2.6)[:n]
        z = np.zeros(n + SR)
        at = 0.4
        while at < 13.4:
            put(z, _drop(int(r.integers(1 << 30)), r.uniform(620, 1300), 0.6), at, r.uniform(0.3, 1.0)), put(z, _drop(int(r.integers(1 << 30)), r.uniform(620, 1300), 0.2), at + 0.21, 0.12)
            at += r.uniform(0.5, 1.7)
        y = y + 0.55 * z[:n] + 0.13 * _crick78(r, n, 3, 4300, 1.0)
        return loop(y, 1.0)
    return wide(f, (9831, 9832))


def grow79(secs=5.6):
    """Hair that grows: thousands of threads run over cloth and stone, more and more of them (from 0.05, fullest at 3.6)."""
    n = int(SR * secs)
    t = np.arange(n) / SR

    def f(r):
        e = np.interp(t, (0, 0.05, 0.8, 2.2, 3.6, 5.2, secs), (0, 0.05, 0.22, 0.55, 1.0, 0.85, 0.0))
        c = 0.6 + 0.4 * np.abs(_slosh(n, r, 3, 18, 6))
        y = band(r.normal(size=n), 900, 6200) * e * c + band(r.normal(size=n), 160, 700) * e ** 2 * 0.9
        y += 0.10 * _creak(r, secs, 210)[:n] * e ** 2
        return y
    return wide(f, (9841, 9842))


def blink79(secs=1.5):
    """Three small lights: pink, blue, pink. Not a sound they make, only what they feel like (0.02, 0.34, 0.66)."""
    n = int(SR * secs)
    x = np.zeros(n + 3 * SR)
    put(x, _glass79(88, 0.7, 0.8, 9851), 0.02, 0.55), put(x, _glass79(95, 0.7, 0.5, 9852), 0.34, 0.5), put(x, _glass79(88, 0.7, 0.5, 9853), 0.66, 0.45)
    return room(x[:n], 0.8, 6000, 0.22, 9853)[:n]


def fires79(secs=4.2):
    """Bonfires a long way down the hill catch one after the other."""
    r = np.random.default_rng(9861)
    n = int(SR * secs)
    x = np.zeros(n + 2 * SR)
    for k in range(13):
        m = int(SR * r.uniform(0.5, 0.8))
        e = np.sin(PI * np.linspace(0, 1, m) ** 0.45) ** 2
        put(x, band(r.normal(size=m), 90, 620) * e, 0.05 + 0.17 * k, r.uniform(0.4, 1.0) * 1.6)
        for _ in range(5):
            put(x, modes([(1900 * r.uniform(0.6, 1.4), 0.8, 190)], 0.05, 0.5, 0.6, int(r.integers(1 << 30))), 0.2 + 0.17 * k + r.uniform(0, 0.8), 0.16)
    return inside(x[:n], 1.1, 2600, 0.40, 9862)


def out79(secs=3.4):
    """And go out: a breath, a hiss, one after the other (every 0.145 s from 0.10)."""
    r = np.random.default_rng(9871)
    n = int(SR * secs)
    x = np.zeros(n + 2 * SR)
    for k in range(12):
        m = int(SR * 0.42)
        e = np.exp(-np.linspace(0, 1, m) * 5) * np.minimum(1, np.linspace(0, 1, m) / 0.03)
        put(x, band(r.normal(size=m), 500, 3400) * e, 0.10 + 0.145 * k, r.uniform(0.5, 1.0)), put(x, _thud(r, 0.5, 0.25), 0.10 + 0.145 * k, 2.0)
    return inside(x[:n], 1.0, 2800, 0.36, 9872)


def pull79(secs=2.8):
    """Two fists on a rope of hair: it goes tight (0.05 to 0.5) and creaks."""
    r = np.random.default_rng(9881)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.interp(t, (0, 0.05, 0.45, 2.2, secs), (0, 0.1, 1.0, 0.8, 0.0))
    y = band(r.normal(size=n), 700, 4200) * np.interp(t, (0, 0.05, 0.30, 0.60, secs), (0, 0.6, 1.0, 0.18, 0.05)) + 0.75 * _creak(r, secs, 150)[:n] * e + 0.4 * _creak(r, secs, 340)[:n] * e ** 2
    return inside(y, 0.5, 4200, 0.20, 9882)


def back79(secs=3.6):
    """And the hair pulls back: a whip of it round two wrists (0.08, 0.24, 0.40), then it drags."""
    r = np.random.default_rng(9891)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n + SR)
    for k, at in enumerate((0.08, 0.24, 0.40, 0.53)):
        m = int(SR * 0.20)
        e = np.sin(PI * np.linspace(0, 1, m) ** 0.6) ** 2
        put(x, band(r.normal(size=m), 800 + 250 * k, 6000) * e, at, 1.5), put(x, _thud(r, 0.6, 0.2), at + 0.13, 2.4)
    d = np.interp(t, (0, 0.6, 0.9, 1.6, 2.4, 3.2, secs), (0, 0, 0.7, 0.8, 1.0, 1.0, 0))
    x[:n] += band(r.normal(size=n), 260, 2600) * d * (0.6 + 0.4 * np.abs(_slosh(n, r, 4, 22, 7))) * 0.9 + 0.5 * _creak(r, secs, 120)[:n] * d
    return inside(x[:n], 0.4, 4200, 0.18, 9892)


def snip79(secs=1.6):
    """Big scissors bite through all of it: the blades run together from 0.02 and meet at 0.16."""
    r = np.random.default_rng(9901)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    m = int(SR * 0.16)
    u = np.linspace(0, 1, m)
    put(x, band(r.normal(size=m), 2200, 9000) * (0.3 + 0.7 * u) * 0.9, 0.02), put(x, _crust(r, 0.7, 0.18), 0.03, 0.9)
    put(x, modes([(2350, 1.0, 16), (3720, 0.7, 20), (5480, 0.5, 26), (8100, 0.3, 40)], 1.0, 1.0, 0.7, 9902), 0.16, 0.9), put(x, _thud(r, 0.4, 0.15), 0.16, 1.5)
    return inside(x[:n], 0.7, 7500, 0.22, 9903)


def slither79(secs=3.4):
    """What was cut runs away over the stone and into the water (from 0.02; water from 0.55)."""
    r = np.random.default_rng(9911)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.interp(t, (0, 0.02, 0.25, 0.75, 1.2, 1.7, secs), (0, 0.2, 0.8, 1.0, 0.5, 0.0, 0.0))
    y = band(r.normal(size=n), 700 , 5200) * e * (0.7 + 0.3 * np.abs(_slosh(n, r, 5, 26, 8)))
    y += 0.9 * _pour(r, secs, np.interp(t, (0, 0.5, 0.8, 1.3, 1.9, secs), (0, 0, 0.9, 0.8, 0.12, 0.0)))
    x = np.concatenate([y, np.zeros(SR)])
    for k in range(9):
        put(x, _drop(9912 + k, r.uniform(420, 900), 0.4), 1.2 + 0.2 * k + r.uniform(0, 0.1), 0.6 * (1 - k / 10))
    return inside(x[:n], 0.8, 4600, 0.26, 9930)


def ting79(secs=2.6):
    """The gold comb hits the stone (0.02), once more (0.24), and goes into the water (0.52)."""
    r = np.random.default_rng(9931)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for at, g, hz in ((0.02, 1.0, 1.0), (0.24, 0.5, 1.06)):
        put(x, modes([(2090 * hz, 1.0, 7), (3340 * hz, 0.6, 9), (5230 * hz, 0.45, 13), (7700 * hz, 0.2, 22)], 1.6, g, 0.4, 9932 + int(at * 100)), at, 0.8)
    put(x, _drop(9940, 330, 1.0), 0.52, 1.9), put(x, _drop(9941, 560, 0.6), 0.60, 1.0)
    return inside(x[:n], 1.1, 7000, 0.30, 9942)


def lay79(secs=1.1):
    """A pair of scissors is laid on a wooden table (0.02), its other ring follows (0.09)."""
    r = np.random.default_rng(9951)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _wood(r, 0.6, 1.2, 0.3), 0.02, 1.0), put(x, modes([(1850, 0.8, 40), (3300, 0.6, 52), (6100, 0.3, 80)], 0.4, 0.8, 0.5, 9952), 0.02, 0.55)
    put(x, _wood(r, 0.35, 1.5, 0.2), 0.09, 0.8), put(x, modes([(2150, 0.7, 48), (3900, 0.5, 60)], 0.3, 0.5, 0.4, 9953), 0.09, 0.5)
    return inside(x[:n], 0.4, 5600, 0.18, 9954)


def camp79():
    """Round a big fire on a warm night: it roars low and spits, crickets behind it."""
    n = int(SR * 13.0)

    def f(r):
        t = np.arange(n) / SR
        y = band(r.normal(size=n), 60, 420) * (0.75 + 0.25 * np.abs(_slosh(n, r, 0.3, 2.2, 1.4))) * 1.2 + band(r.normal(size=n), 500, 2600) * 0.10
        z = np.zeros(n + SR)
        at = 0.1
        while at < 12.6:
            put(z, modes([(1500 * r.uniform(0.5, 1.7), 0.9, 150), (3300 * r.uniform(0.7, 1.3), 0.5, 230)], 0.06, r.uniform(0.2, 1.0) ** 2, 0.7, int(r.integers(1 << 30))), at, 0.9)
            at += r.exponential(0.16)
        return loop(y * (1 + 0.04 * np.sin(2 * PI * 0.4 * t)) + z[:n] + 0.16 * _crick78(r, n, 5, 4500, 1.0), 1.0)
    return wide(f, (9961, 9962))


FUENTESET = dict(comb79=(comb79, 0.80), stroke79a=(lambda: stroke79(0), 0.75), stroke79b=(lambda: stroke79(1), 0.75), nine79=(nine79, 0.75), spring79=(spring79, 0.70), grow79=(grow79, 0.80), blink79=(blink79, 0.70), fires79=(fires79, 0.80),
                 out79=(out79, 0.80), pull79=(pull79, 0.80), back79=(back79, 0.85), snip79=(snip79, 0.85), slither79=(slither79, 0.80), ting79=(ting79, 0.80), lay79=(lay79, 0.80), camp79=(camp79, 0.75))


# ---------------------------------------------------------------- EP80: the hands in the window
Q80 = 0.235
# (eighth, length, midi, force): shop music that nobody has turned off for nine years. A bossa on vibes, 8 bars of 8.
TUNE80 = [(0, 3, 76, .9), (3, 1, 74, .6), (4, 2, 71, .7), (7, 4, 72, .8), (12, 1, 71, .5), (13, 3, 69, .8),
          (16, 3, 74, .9), (19, 1, 72, .6), (20, 2, 69, .7), (23, 5, 71, .8), (29, 2, 67, .6),
          (32, 3, 72, .9), (35, 1, 71, .6), (36, 2, 67, .7), (39, 4, 69, .8), (44, 1, 67, .5), (45, 3, 66, .8),
          (48, 2, 65, .8), (51, 2, 69, .7), (54, 1, 72, .7), (55, 6, 71, .9)]
CHORD80 = [(0, (57, 60, 64, 67)), (8, (57, 60, 64, 67)), (16, (50, 60, 65, 69)), (24, (55, 59, 65, 69)), (32, (48, 59, 64, 67)), (40, (54, 60, 64, 69)), (48, (53, 57, 60, 64)), (56, (52, 56, 62, 65))]


def _vibes80(midi, secs, force, seed):
    """A soft mallet on a metal bar, the motor on."""
    f = 440 * 2 ** ((midi - 69) / 12)
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    y = np.sin(2 * PI * f * t) * np.exp(-t * 1.5) + 0.20 * np.sin(2 * PI * 4.0 * f * t + 0.4) * np.exp(-t * 6.0) + 0.05 * np.sin(2 * PI * 9.9 * f * t) * np.exp(-t * 26)
    y *= (1 + 0.30 * np.sin(2 * PI * 5.4 * t + r.uniform(0, 6))) * np.minimum(1, t / 0.002) * np.clip((secs - t) / 0.12, 0, 1)
    return force * (y + 0.10 * band(r.normal(size=n), 700, 2600) * np.exp(-t / 0.006))


def vibes80(secs=17.0):
    """64 eighths of 0.235 s from 0.02, out of a tired loudspeaker over the door; the second half starts at 7.54."""
    n = int(SR * secs)
    x, b = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    r = np.random.default_rng(9970)
    for i, (a, d, k, g) in enumerate(TUNE80):
        put(x, _vibes80(k, min(3.0, d * Q80 + 0.9), g, 9971 + i), 0.02 + a * Q80, 0.42)
    for a, ch in CHORD80:
        for j, at in enumerate((0, 3, 6)):                          # the low string: one, and a little before three
            put(b, _nylon(ch[0] - 12 + (7 if j == 1 else 0), 1.2, 0.9 - 0.2 * (j == 2), 10000 + a + j), 0.02 + (a + at) * Q80, 0.60)
        for j, at in enumerate((1, 3, 6, 7)):
            for q, k in enumerate(ch[1:]):
                put(b, _nylon(k, 0.7, 0.42, 10100 + 9 * a + 4 * j + q), 0.02 + (a + at) * Q80 + 0.004 * q, 0.34)
    for i in range(64):                                             # brushes
        m = int(SR * 0.07)
        put(b, band(r.normal(size=m), 4200, 9500) * np.exp(-np.arange(m) / SR / 0.018), 0.02 + i * Q80, 0.16 if i % 8 in (0, 3, 6) else 0.07)
    y = x[:n] + b[:n]
    t = np.arange(n) / SR                                           # the tape runs a little unevenly
    y = np.interp(np.clip(t + 0.0022 * np.sin(2 * PI * 0.55 * t) + 0.0005 * np.sin(2 * PI * 6.1 * t), 0, secs - 0.01), t, y)
    return room(np.tanh(1.5 * band(y, 230, 4300)), 1.1, 3400, 0.26, 9995)[:n]


def street80():
    """A wet side street under a low sky: drops from the awning, a car far off that hisses by, no people."""
    n = int(SR * 14.0)

    def f(r):
        t = np.arange(n) / SR
        y = band(r.normal(size=n), 70, 480) * 0.30 * (0.8 + 0.2 * _slosh(n, r, 0.1, 0.5, 0.4)) + band(r.normal(size=n), 900, 5200) * 0.055
        y += band(r.normal(size=n), 500, 3400) * 0.42 * np.exp(-((t - 6.8) / 1.5) ** 2)
        z = np.zeros(n + SR)
        at = 0.3
        while at < 13.4:
            g = r.uniform(0.25, 1.0)
            put(z, _drop(int(r.integers(1 << 30)), r.uniform(900, 2300), 0.3), at, 0.55 * g), put(z, modes([(520 * r.uniform(0.8, 1.3), 0.7, 60), (1300, 0.3, 90)], 0.1, 0.6, 0.4, int(r.integers(1 << 30))), at, 0.30 * g)
            at += r.uniform(0.25, 1.05)
        return loop(y + 0.8 * z[:n], 1.0)
    return wide(f, (10201, 10202))


def tube80():
    """The strip light over the window: it hums, and it ticks now and then."""
    n = int(SR * 11.0)
    t = np.arange(n) / SR

    def f(r):
        w = 1 + 0.10 * _slosh(n, r, 0.2, 1.2, 0.6)
        y = sum(g * np.sin(2 * PI * 120 * k * t + k) for k, g in ((1, 0.5), (2, 0.42), (3, 0.16), (5, 0.10), (9, 0.05), (15, 0.03))) * w * 0.35 + band(r.normal(size=n), 5000, 9500) * 0.03
        z = np.zeros(n + SR)
        for at in (0.7, 0.83, 3.9, 6.2, 6.28, 6.45, 9.1):
            put(z, modes([(3100 * r.uniform(0.9, 1.1), 0.8, 210), (5600, 0.5, 260)], 0.05, 0.8, 0.5, int(r.integers(1 << 30))), at, 0.6)
        return loop(y + z[:n], 1.0)
    return wide(f, (10211, 10212))


def _joint80(r, force):
    """One wrist of a shop dummy turns in its socket: a dry little creak, and a click as it stops."""
    secs = r.uniform(0.16, 0.24)
    x = np.zeros(int(SR * 0.7))
    c = _creak(r, secs, r.uniform(420, 640))
    m = len(c)
    put(x, c * np.sin(PI * np.linspace(0, 1, m)) ** 0.5, 0.0, 0.8 * force)
    hz = r.uniform(0.88, 1.14)
    put(x, modes([(1180 * hz, 1.0, 58), (2160 * hz, 0.7, 80), (3650 * hz, 0.4, 110), (510 * hz, 0.6, 46)], 0.2, force, 0.4, int(r.integers(1 << 30))), secs, 0.9)
    return x


def joints80(seed=0, secs=1.2):
    """Five wrists, nearly together (from 0.02; the clicks lie between 0.18 and 0.44)."""
    r = np.random.default_rng(10221 + seed)
    n = int(SR * secs)
    x = np.zeros(n + 2 * SR)
    for i in range(5):
        put(x, _joint80(r, r.uniform(0.6, 1.0)), 0.02 + 0.045 * i + r.uniform(0, 0.03))
    return inside(x[:n], 0.45, 5200, 0.24, 10231 + seed)


def _squeak80(r, secs, f0, f1, wet=0.4):
    """A fingertip drags over wet glass: it sticks and slips, and sings a little."""
    n = int(SR * secs)
    u = np.linspace(0, 1, n)
    e = np.sin(PI * np.clip(u, 0, 1) ** 0.7) ** 0.7
    f = f0 + (f1 - f0) * u + 26 * _slosh(n, r, 3, 18, 7)
    p = 2 * PI * np.cumsum(f) / SR
    g = np.clip(0.55 + 0.8 * _slosh(n, r, 5, 30, 9), 0, 1.3)
    y = (np.sin(p) + 0.45 * np.sin(2 * p + 0.6) + 0.22 * np.sin(3 * p) + 0.10 * np.sin(5 * p)) * g * 0.42
    return (y + wet * band(r.normal(size=n), 700, 4600) * (0.5 + 0.5 * g)) * e


STROKES80 = dict(A=((0.00, 0.22, 640, 900), (0.23, 0.20, 900, 620), (0.45, 0.15, 780, 830)), L=((0.00, 0.34, 900, 600), (0.35, 0.25, 620, 700)), I=((0.00, 0.60, 930, 610),), V=((0.00, 0.30, 920, 620), (0.31, 0.29, 620, 960)),
                 E=((0.00, 0.22, 930, 640), (0.24, 0.11, 700, 760), (0.37, 0.10, 760, 820), (0.49, 0.12, 690, 760)))


def write80(letter, seed, secs=0.95):
    """One letter in 0.62 s (from 0.02)."""
    r = np.random.default_rng(10241 + seed)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for a, d, f0, f1 in STROKES80[letter]:
        put(x, _squeak80(r, d, f0, f1), 0.02 + a, 1.0), put(x, _eyewet(r), 0.02 + a, 0.10)
    return inside(x[:n], 0.3, 6200, 0.14, 10251 + seed)


def quick80(seed=0, secs=1.5):
    """A whole word, faster than anybody can write it: five fingers' worth of squeaks (from 0.02, 0.085 apart, 0.42 each)."""
    r = np.random.default_rng(10261 + seed)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i in range(5):
        a = 0.02 + 0.085 * i
        for j in range(3):
            put(x, _squeak80(r, 0.13, r.uniform(640, 960), r.uniform(620, 980), 0.3), a + 0.14 * j, 0.7)
    return inside(x[:n], 0.35, 6000, 0.16, 10271 + seed)


def mist80(secs=1.0):
    """Breath on a cold pane (0.03 to 0.6)."""
    r = np.random.default_rng(10281)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.interp(t, (0, 0.03, 0.14, 0.34, 0.62, secs), (0, 0.1, 1.0, 0.7, 0.0, 0.0))
    y = band(r.normal(size=n), 380, 1500) * e + band(r.normal(size=n), 1500, 4300) * e * 0.5
    return inside(y, 0.2, 5000, 0.10, 10282)


def under80():
    """The air under the grate: it goes a long way down. One drop, much later its echo."""
    n = int(SR * 12.0)

    def f(r):
        a = 0.6 + 0.4 * _slosh(n, r, 0.08, 0.4, 0.3)
        y = band(r.normal(size=n), 45, 210) * 1.5 * a + band(r.normal(size=n), 210, 620) * 0.34 * a
        t = np.arange(n) / SR
        y += 0.16 * np.sin(2 * PI * 61 * t + 1.5 * np.sin(2 * PI * 0.13 * t)) * a
        z = np.zeros(n + 3 * SR)
        for at in (0.9, 3.7, 6.1, 8.8):
            d = _drop(int(r.integers(1 << 30)), r.uniform(520, 820), 0.5)
            for k in range(5):
                put(z, band(d, 100, 3600 / (1 + 0.6 * k)), at + 0.31 * k, 1.1 * 0.52 ** k)
        return loop(y + z[:n], 1.0)
    return wide(f, (10291, 10292))


def comes80(secs=3.4):
    """Something long comes up through a gap in the bars (from 0.05 to 1.40): skin on iron, small knuckles, a breath of cellar air. Then it opens its fingers (1.50, 1.58, 1.65, 1.71)."""
    r = np.random.default_rng(10301)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.interp(t, (0, 0.05, 0.5, 1.1, 1.45, 1.8, secs), (0, 0.1, 0.75, 1.0, 0.25, 0.0, 0.0))
    y = band(r.normal(size=n), 320, 2300) * e * (0.6 + 0.4 * np.abs(_slosh(n, r, 4, 18, 7))) * 0.8 + band(r.normal(size=n), 60, 260) * np.interp(t, (0, 1.0, 2.0, secs), (0, 1.0, 0.5, 0)) * 1.3
    y += 0.5 * _creak(r, secs, 170)[:n] * e
    x = np.concatenate([y, np.zeros(SR)])
    for at, g in ((0.35, 0.4), (0.62, 0.5), (0.98, 0.7), (1.50, 1.0), (1.58, 0.8), (1.65, 0.9), (1.71, 0.6)):
        put(x, _knuckle80(r, g), at, 1.0)
    return inside(x[:n], 0.9, 4200, 0.30, 10302)


def _knuckle80(r, force):
    """A knuckle gives."""
    hz = r.uniform(0.85, 1.2)
    x = np.zeros(int(SR * 0.16))
    put(x, modes([(880 * hz, 1.0, 95), (1720 * hz, 0.7, 130), (3100 * hz, 0.4, 190)], 0.09, force, 0.6, int(r.integers(1 << 30))), 0.0), put(x, modes([(1300 * hz, 0.7, 150), (2700 * hz, 0.5, 200)], 0.06, 0.6 * force, 0.7, int(r.integers(1 << 30))), 0.012)
    return x


def shape80(seed=0, secs=0.8):
    """A long hand makes a letter: skin, and two or three knuckles (0.02 to 0.22)."""
    r = np.random.default_rng(10311 + seed)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    m = int(SR * 0.24)
    put(x, band(r.normal(size=m), 500, 3200) * np.sin(PI * np.linspace(0, 1, m)) ** 2, 0.02, 0.45)
    for at in sorted(r.uniform(0.05, 0.22, 3)):
        put(x, _knuckle80(r, r.uniform(0.5, 1.0)), at, 1.0)
    return inside(x[:n], 0.5, 5000, 0.22, 10321 + seed)


def wipe80(secs=2.0):
    """A wet sleeve goes over a big window: across (0.02 to 0.36), back (0.46 to 0.80), across again (0.92 to 1.24). Water runs down after it."""
    r = np.random.default_rng(10331)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for a, d, f0, f1 in ((0.02, 0.36, 420, 640), (0.46, 0.36, 620, 430), (0.92, 0.32, 440, 680)):
        put(x, _squeak80(r, d, f0, f1, 1.1), a, 1.0)
        m = int(SR * d)
        put(x, band(r.normal(size=m), 160, 900) * np.sin(PI * np.linspace(0, 1, m)) ** 0.7, a, 0.8)
    for k in range(9):
        put(x, _drop(10332 + k, r.uniform(900, 1900), 0.3), 0.5 + 0.15 * k + r.uniform(0, 0.08), 0.35)
    return inside(x[:n], 0.4, 5600, 0.18, 10345)


def arms80(secs=3.6):
    """And below the hands there are arms, and below the arms there is a hole in the floor: wood, knuckles, a deep note that opens (fullest at 1.3)."""
    r = np.random.default_rng(10351)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.interp(t, (0, 0.2, 1.3, 2.2, secs), (0, 0.15, 1.0, 0.7, 0.0))
    y = sum(g * np.sin(2 * PI * f * t * (1 - 0.018 * t / secs) + f) for f, g in ((55, 1.0), (58.3, 0.8), (82.4, 0.5), (87.3, 0.45), (164, 0.12), (174.6, 0.12))) * e * 0.5
    y += band(r.normal(size=n), 50, 340) * e * 0.8 + 0.7 * _creak(r, secs, 105)[:n] * e + 0.4 * _creak(r, secs, 230)[:n] * e ** 2
    x = np.concatenate([y, np.zeros(SR)])
    for at in (0.42, 0.70, 0.93, 1.12, 1.24, 1.33, 1.60, 2.05):
        put(x, _knuckle80(r, r.uniform(0.5, 1.0)), at, 1.1)
    return inside(x[:n], 1.0, 3600, 0.32, 10352)


def boot80(seed=0, secs=0.6):
    """A small rubber boot on wet stone."""
    r = np.random.default_rng(10361 + seed)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _shoe(10363 + seed, 0.8, 1.0), 0.02, 1.0), put(x, _squash(r, 0.30, 0.5), 0.03, 0.7), put(x, _squeak80(r, 0.07, 520, 700, 0.1), 0.15, 0.10)
    return inside(x[:n], 0.4, 4600, 0.18, 10365 + seed)


def slip80(secs=0.8):
    """Two bare hands that held each other come apart (0.03 to 0.32)."""
    r = np.random.default_rng(10371)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    m = int(SR * 0.30)
    put(x, band(r.normal(size=m), 600, 4200) * np.sin(PI * np.linspace(0, 1, m) ** 1.6) ** 1.4, 0.03, 0.9), put(x, _thud(r, 0.3, 0.12), 0.30, 1.6)
    return inside(x[:n], 0.25, 4800, 0.12, 10372)


def dayoff80(secs=0.6):
    """The day goes out over a street, and comes back: a relay, a tube that catches (0.02, 0.20, 0.27)."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for at, g, s in ((0.02, 1.0, 1), (0.20, 0.7, 2), (0.27, 0.9, 3)):
        put(x, modes([(1500, 0.9, 60), (2900, 0.7, 90), (4700, 0.4, 130), (240, 0.7, 34)], 0.25, g, 0.5, 10380 + s), at, 0.9)
    return inside(x[:n], 0.6, 5200, 0.26, 10385)


VITRINESET = dict(vibes80=(vibes80, 0.80), street80=(street80, 0.60), tube80=(tube80, 0.55), joints80a=(lambda: joints80(0), 0.80), joints80b=(lambda: joints80(1), 0.80), joints80c=(lambda: joints80(2), 0.80),
                  write80a=(lambda: write80("A", 0), 0.75), write80l=(lambda: write80("L", 1), 0.75), write80i=(lambda: write80("I", 2), 0.75), write80v=(lambda: write80("V", 3), 0.75), write80e=(lambda: write80("E", 4), 0.75),
                  quick80a=(lambda: quick80(0), 0.75), quick80b=(lambda: quick80(1), 0.75), mist80=(mist80, 0.65), under80=(under80, 0.75), comes80=(comes80, 0.80), shape80a=(lambda: shape80(0), 0.75), shape80b=(lambda: shape80(1), 0.75),
                  wipe80=(wipe80, 0.80), arms80=(arms80, 0.90), boot80a=(lambda: boot80(0), 0.75), boot80b=(lambda: boot80(1), 0.75), slip80=(slip80, 0.70), dayoff80=(dayoff80, 0.80))


# ---------------------------------------------------------------- EP81: the road without a corner
Q81 = 0.170
# (eighth, length, midi, force): six-eight on a marimba, 16 bars of 6. It never quite sits on the straight beat.
TUNE81 = [(0, 2, 69, .9), (2, 1, 72, .7), (3, 2, 76, .9), (5, 1, 74, .6), (6, 2, 72, .8), (8, 1, 71, .6), (9, 3, 69, .8),
          (12, 2, 65, .8), (14, 1, 69, .7), (15, 2, 74, .9), (17, 1, 72, .6), (18, 6, 71, .9),
          (24, 2, 76, .9), (26, 1, 77, .7), (27, 2, 76, .8), (29, 1, 74, .6), (30, 2, 72, .8), (32, 1, 74, .6), (33, 3, 72, .8),
          (36, 2, 71, .8), (38, 1, 72, .7), (39, 2, 71, .8), (41, 1, 68, .7), (42, 6, 69, .9),
          (48, 2, 77, .9), (50, 1, 76, .7), (51, 2, 74, .8), (53, 1, 72, .7), (54, 3, 74, .8), (57, 3, 69, .7),
          (60, 2, 76, .9), (62, 1, 74, .7), (63, 2, 72, .8), (65, 1, 71, .7), (66, 3, 72, .8), (69, 3, 64, .7),
          (72, 2, 65, .8), (74, 1, 69, .7), (75, 2, 72, .8), (77, 1, 77, .7), (78, 2, 76, .9), (80, 1, 74, .7), (81, 3, 68, .8), (84, 9, 69, .9)]
BASS81 = [(0, 45), (6, 45), (12, 50), (18, 52), (24, 45), (30, 41), (36, 52), (42, 45), (48, 50), (54, 50), (60, 48), (66, 45), (72, 41), (78, 52), (84, 45), (90, 45)]


def _marimba81(midi, secs, force, seed):
    """A rosewood bar over a gourd with a little skin that buzzes."""
    f = 440 * 2 ** ((midi - 69) / 12)
    x = modes([(f, 1.0, 5.0 + f / 260), (3.93 * f, 0.30, 26), (9.2 * f, 0.09, 60), (2.0 * f, 0.05, 9)], secs, force, 0.16, seed)
    t = np.arange(len(x)) / SR
    return x + 0.16 * band(np.tanh(5 * x), 900, 3600) * np.exp(-t * 7.0)


def marimba81(secs=17.0, slow=1.0):
    """96 eighths of 0.170 s from 0.02; the second half starts at 8.18. slow: how much longer every beat is."""
    n = int(SR * secs)
    x, b = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    r = np.random.default_rng(10400)
    q_ = Q81 * slow
    for i, (a, d, k, g) in enumerate(TUNE81):
        at = 0.02 + a * q_ + r.uniform(-0.006, 0.006) * (a > 0)
        if at > secs - 0.1:
            break
        if d >= 6:                                                  # a long one is a roll
            for j in range(int(d * q_ / 0.075)):
                put(x, _marimba81(k - 12 * (j % 2), 0.7, g * (0.42 + 0.20 * math_sin(j * 0.3)), 10401 + 40 * i + j), at + 0.075 * j, 0.44)
        else:
            put(x, _marimba81(k, 1.1, g, 10401 + 40 * i), at, 0.62), put(x, _marimba81(k - 12, 1.1, g * 0.5, 10402 + 40 * i), at + 0.012, 0.44)
    for i, (a, k) in enumerate(BASS81):
        for j, g in ((0, 1.0), (3, 0.55), (4, 0.45)):
            at = 0.02 + (a + j) * q_
            if at < secs - 0.2:
                put(b, _marimba81(k + (12 if j else 0) + (7 if j == 4 else 0), 1.4, g, 12600 + 5 * i + j), at, 0.70)
    y = np.tanh(1.2 * (x[:n] + 0.9 * b[:n]))
    return room(y, 1.3, 5200, 0.24, 10399)[:n]


def cart81(secs=8.0, far=False):
    """Two wheels made of boards, a wooden axle that sings, a bell on the yoke. Loop."""
    n = int(SR * (secs + 0.6))

    def f(r):
        t = np.arange(n) / SR
        turn = 1.45                                                 # turns a second
        lump = sum(g * np.abs(np.sin(PI * turn * k * t + p)) ** 9 for k, p, g in ((1, 0.3, 1.0), (1, 1.7, 0.8), (3, 0.9, 0.5)))
        y = band(r.normal(size=n), 38, 190) * (0.9 + 1.5 * lump) * 1.1 + band(r.normal(size=n), 240, 900) * (0.16 + 0.42 * lump) * 0.55
        for s, (h0, p) in enumerate(((412, 0.0), (467, 2.1))):      # the axle sings, twice a turn
            w = np.clip(np.sin(2 * PI * turn * t + p), 0, 1) ** 1.6
            fr = h0 * (1 + 0.10 * np.sin(2 * PI * turn * t + p + 0.7) + 0.012 * _slosh(n, r, 0.4, 3.0, 2.0))
            ph = 2 * PI * np.cumsum(fr) / SR
            y += 0.13 * w * (np.sin(ph) + 0.55 * np.sin(2 * ph + 0.4) + 0.34 * np.sin(3 * ph) + 0.20 * np.sin(5 * ph))
        z = np.zeros(n + SR)
        for i in range(int((secs + 0.4) * turn * 2)):
            put(z, _wood(r, r.uniform(0.4, 1.0), r.uniform(0.5, 0.9), 0.25), 0.05 + i / turn / 2 + r.uniform(-0.03, 0.03), 0.75)
            if i % 3 == 1:
                put(z, _goatbell(r, r.uniform(0.25, 0.6)), 0.10 + i / turn / 2, 0.24)
        return loop(y + z[:n], 0.6)
    y = wide(f, (10431, 10432))
    return np.stack([band(y[:, k], 45, 1100) for k in (0, 1)], 1) if far else y


def racer81(secs=8.0):
    """Four pram wheels on new asphalt and a box of boards that rattles. Loop."""
    n = int(SR * (secs + 0.6))

    def f(r):
        t = np.arange(n) / SR
        w = 1 + 0.25 * _slosh(n, r, 0.3, 2.0, 0.8)
        y = band(r.normal(size=n), 90, 420) * 0.55 * w + band(r.normal(size=n), 700, 2600) * 0.20 * w
        ph = 2 * PI * np.cumsum(196 * (1 + 0.02 * np.sin(2 * PI * 5.7 * t))) / SR
        y += 0.05 * np.sin(ph) + 0.03 * np.sin(2.01 * ph)
        z, at = np.zeros(n + SR), 0.02
        while at < secs + 0.5:
            put(z, _wood(r, r.uniform(0.2, 0.8), r.uniform(1.2, 2.2), 0.12), at, 0.40)
            if r.random() < 0.25:
                put(z, modes([(2350, 0.7, 60), (3720, 0.4, 80)], 0.12, 0.6, 0.3, int(r.integers(1 << 30))), at, 0.18)
            at += r.uniform(0.05, 0.16)
        return loop(y + z[:n], 0.6)
    return wide(f, (10441, 10442))


def skid81(secs=2.0):
    """The rope comes in: small tyres scrub round a corner (0.05 to 1.1), then stones under them."""
    n = int(SR * secs)

    def f(r):
        t = np.arange(n) / SR
        e = np.clip(t / 0.12, 0, 1) * np.clip((1.25 - t) / 0.35, 0, 1)
        ph = 2 * PI * np.cumsum(690 + 160 * np.sin(PI * np.clip(t / 1.2, 0, 1)) + 26 * _slosh(n, r, 5, 40, 3)) / SR
        y = e * (0.26 * np.tanh(2.2 * (np.sin(ph) + 0.5 * np.sin(1.504 * ph))) + 0.55 * band(r.normal(size=n), 500, 3200))
        z, at = np.zeros(n + SR), 1.05
        while at < secs - 0.12:                                     # cobbles
            put(z, _thud(r, r.uniform(0.3, 0.7), 0.12), at, 2.0), put(z, _wood(r, 0.6, r.uniform(1.1, 1.8), 0.12), at + 0.01, 0.5)
            at += r.uniform(0.07, 0.12) * (1 + 1.1 * (at - 1.0))
        return y + z[:n]
    return wide(f, (10451, 10452))


def halt81(secs=2.6):
    """A heavy cart stops from one second to the next: everything on it wants to go on (0.03), then it only creaks."""
    r = np.random.default_rng(10461)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for at, g in ((0.03, 1.0), (0.10, 0.6), (0.19, 0.4)):
        put(x, _thud(r, g, 0.5), at, 5.5), put(x, _wood(r, g, 0.55, 0.5), at, 1.5)
    put(x, _clatter(r, 0.7, 0.05, 0.8), 0.06, 0.9), put(x, _goatbell(r, 0.8), 0.05, 0.5), put(x, _goatbell(r, 0.4), 0.42, 0.4)
    for at, h_, g in ((0.45, 150, 0.9), (0.95, 128, 0.7), (1.55, 140, 0.45)):
        put(x, _creak(r, 0.42, h_), at, 1.5 * g)
    return room(x[:n], 0.8, 3600, 0.22, 10462)[:n]


def crash81(secs=5.0):
    """A cart that meets a corner: the blow (0.03), the boards, one wheel that goes on by itself (from 1.0)."""
    n = int(SR * secs)

    def f(r):
        x = np.zeros(n + 2 * SR)
        for at, g in ((0.03, 1.0), (0.09, 0.8), (0.22, 0.6), (0.47, 0.45)):
            put(x, _thud(r, g, 0.7), at, 8.0), put(x, _wood(r, g, 0.45, 0.6), at, 2.2)
            m = int(SR * 0.5)
            put(x, band(r.normal(size=m), 180, 3600) * np.exp(-np.arange(m) / SR / 0.09), at, 1.6 * g)
        for i in range(46):                                         # boards on asphalt, fewer and fewer
            at = 0.08 + 1.75 * r.random() ** 1.7
            put(x, _wood(r, r.uniform(0.3, 1.0), r.uniform(0.6, 1.7), 0.35), at, 1.05 * (1.15 - at / 2.0))
        for i in range(9):
            put(x, _iron(r, r.uniform(0.3, 0.7), 0.5, r.uniform(1.2, 1.8)), 0.1 + 1.2 * r.random(), 0.34)
        put(x, _goatbell(r, 1.0), 0.35, 0.8), put(x, _goatbell(r, 0.6), 0.86, 0.6), put(x, _goatbell(r, 0.3), 1.25, 0.5)
        t = np.arange(n) / SR                                       # the wheel: away, down the hill
        w = np.clip((t - 0.9) / 0.5, 0, 1) * np.clip((secs - 0.1 - t) / 2.4, 0, 1) ** 1.3
        lump = np.abs(np.sin(PI * 1.46 * t)) ** 8
        y = band(r.normal(size=n), 60, 700) * w * (0.35 + 0.9 * lump) * 0.8
        return x[:n] + y
    y = wide(f, (10471, 10472))
    return np.tanh(1.1 * y / np.max(np.abs(y)) * 1.6)


def wheel81(secs=6.0):
    """One wheel with an iron tyre, alone on a road at night. Loop."""
    n = int(SR * (secs + 0.6))

    def f(r):
        t = np.arange(n) / SR
        tu = 1.5
        lump = np.abs(np.sin(PI * tu * t)) ** 10
        y = band(r.normal(size=n), 70, 520) * (0.30 + 1.1 * lump) + band(r.normal(size=n), 1600, 4200) * (0.05 + 0.10 * lump)
        z = np.zeros(n + SR)
        for i in range(int((secs + 0.4) * tu)):
            put(z, _wood(r, 0.7, 0.7, 0.3), 0.33 + i / tu, 0.8), put(z, _iron(r, 0.25, 0.3, 1.7), 0.335 + i / tu, 0.22)
        return loop(y + z[:n], 0.6)
    return wide(f, (10481, 10482))


def cone81(k=0):
    """A traffic cone is put down on a road: the rubber foot (0.03), the hollow above it."""
    r = np.random.default_rng(10491 + k)
    n = int(SR * 0.7)
    x = np.zeros(n + SR)
    put(x, _thud(r, 0.8, 0.2), 0.03, 4.0), put(x, modes([(176 * (1 + 0.06 * k), 1.0, 26), (402, 0.7, 34), (905, 0.4, 50), (1720, 0.18, 70)], 0.3, 0.9, 0.5, 10495 + k), 0.032, 1.0)
    m = int(SR * 0.09)
    put(x, band(r.normal(size=m), 500, 3500) * np.sin(PI * np.linspace(0, 1, m)), 0.06, 0.35)
    return inside(x[:n], 0.3, 3800, 0.14, 10499 + k)


def line81(secs=8.0):
    """The man who paints the line: a small spray, a wheel that squeaks once a turn. Loop."""
    n = int(SR * (secs + 0.6))

    def f(r):
        t = np.arange(n) / SR
        y = band(r.normal(size=n), 2600, 8200) * 0.16 * (1 + 0.12 * _slosh(n, r, 1, 8, 1.5)) + band(r.normal(size=n), 90, 300) * 0.22
        z = np.zeros(n + SR)
        for i in range(int((secs + 0.3) / 0.8)):
            m = int(SR * 0.20)
            u = np.linspace(0, 1, m)
            ph = 2 * PI * np.cumsum(1180 + 260 * u + 40 * np.sin(2 * PI * 31 * u)) / SR
            put(z, (np.sin(ph) + 0.4 * np.sin(2 * ph)) * np.sin(PI * u) ** 1.5, 0.2 + 0.8 * i, 0.10 * r.uniform(0.6, 1.0))
            put(z, _shoe(int(r.integers(1 << 30)), 0.5, 0.7), 0.05 + 0.8 * i, 0.5), put(z, _shoe(int(r.integers(1 << 30)), 0.5, 0.7), 0.45 + 0.8 * i, 0.5)
        return loop(y + z[:n], 0.6)
    return wide(f, (10511, 10512))


def boots81(secs=6.0):
    """A heavy man runs on asphalt: three steps a second. Loop."""
    n = int(SR * (secs + 0.6))
    r = np.random.default_rng(10521)
    x = np.zeros(n + SR)
    for i in range(int((secs + 0.5) * 3)):
        at = 0.02 + i / 3 + r.uniform(-0.012, 0.012)
        put(x, _thud(r, r.uniform(0.7, 1.0), 0.2), at, 4.2), put(x, _shoe(int(r.integers(1 << 30)), 1.0, 0.8), at, 1.0)
    y = loop(x[:n], 0.6)
    return np.stack([y, np.roll(y, 60)], 1)


def hill81(secs=13.0):
    """The top of the hill at night: wind in dry grass, crickets, the town far down. Loop."""
    n = int(SR * (secs + 1))

    def f(r):
        w = _gust(r, n, 0.35)
        y = band(r.normal(size=n), 130, 900) * 0.24 * w + band(r.normal(size=n), 2400, 6500) * 0.05 * w ** 2 + band(r.normal(size=n), 50, 160) * 0.16
        return loop(y + _crick78(r, n, 7, 4100, 0.05), 1.0)
    return wide(f, (10531, 10532))


def street81(secs=13.0):
    """An afternoon in a town of bends: sparrows, somebody who sweeps two corners away. Loop."""
    n = int(SR * (secs + 1))

    def f(r):
        y = band(r.normal(size=n), 90, 700) * 0.10 * _gust(r, n, 0.5) + _sparrows(r, n, 16, 0.35)[:n]
        z = np.zeros(n + SR)
        for i in range(int(secs / 1.3)):
            m = int(SR * 0.45)
            put(z, band(r.normal(size=m), 900, 3600) * np.sin(PI * np.linspace(0, 1, m)) ** 1.4, 0.3 + 1.3 * i + r.uniform(-0.05, 0.05), 0.13)
        return loop(y + z[:n], 1.0)
    return wide(f, (10541, 10542))


def yoke81(secs=2.2):
    """Bent wood comes down round a neck: a slide, and a knock on each side (0.62, 0.70)."""
    r = np.random.default_rng(10551)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    m = int(SR * 0.62)
    put(x, band(r.normal(size=m), 300, 1900) * np.linspace(0, 1, m) ** 1.6, 0.0, 0.55)
    put(x, _creak(r, 0.45, 210), 0.12, 1.2)
    for at, g in ((0.62, 1.0), (0.70, 0.85)):
        put(x, _wood(r, g, 0.62, 0.5), at, 1.5), put(x, _thud(r, g, 0.3), at, 3.6)
    put(x, _goatbell(r, 0.9), 0.66, 0.8), put(x, _links(r, 0.5, np.full(int(SR * 0.5), 9.0), 1.3, 0.5), 0.75, 0.35)
    return room(x[:n], 0.7, 3600, 0.20, 10552)[:n]


CARRETASET = dict(marimba81=(marimba81, 0.72), slow81=(lambda: marimba81(17.0, 1.45), 0.70), cart81=(cart81, 0.85), cartfar81=(lambda: cart81(8.0, True), 0.80), racer81=(racer81, 0.75), skid81=(skid81, 0.80), halt81=(halt81, 0.90), crash81=(crash81, 0.95),
                  wheel81=(wheel81, 0.80), cone81a=(lambda: cone81(0), 0.80), cone81b=(lambda: cone81(1), 0.80), cone81c=(lambda: cone81(2), 0.80), line81=(line81, 0.70), boots81=(boots81, 0.80), hill81=(hill81, 0.65), street81=(street81, 0.70), yoke81=(yoke81, 0.85))


# ---------------------------------------------------------------- EP82: the cups in the mill
Q82 = 0.21
# (eighth, length, midi, force): a waltz for a spoon and a shelf of cups, 12 bars of 6 eighths.
TUNE82 = [(0, 2, 83, .9), (2, 2, 79, .6), (4, 2, 76, .7), (6, 3, 81, .9), (9, 1, 79, .5), (10, 2, 76, .7), (12, 2, 78, .8), (14, 2, 75, .6), (16, 2, 71, .7), (18, 6, 76, .9),
          (24, 2, 83, .9), (26, 2, 79, .6), (28, 2, 84, .8), (30, 3, 83, .9), (33, 1, 81, .5), (34, 2, 76, .7), (36, 2, 78, .8), (38, 2, 81, .7), (40, 2, 75, .7), (42, 6, 76, .9),
          (48, 2, 79, .8), (50, 2, 84, .8), (52, 2, 88, .9), (54, 3, 86, .9), (57, 1, 83, .5), (58, 2, 79, .7), (60, 2, 81, .8), (62, 2, 78, .6), (64, 2, 75, .7), (66, 6, 76, .9)]
BASS82 = [(40, (59, 64, 67)), (45, (60, 64, 69)), (47, (57, 63, 66)), (40, (59, 64, 67)), (40, (59, 64, 67)), (45, (60, 64, 69)), (47, (57, 63, 66)), (40, (59, 64, 67)),
          (48, (60, 64, 67)), (43, (59, 62, 67)), (47, (57, 63, 66)), (40, (59, 64, 67))]


def _cup82(midi, secs, force, seed):
    """A cup with water in it, struck with a teaspoon."""
    f = 440 * 2 ** ((midi - 69) / 12) * (1 + 0.0025 * math_sin(seed * 2.3))
    return modes([(f, 1.0, 6.5), (2.71 * f, 0.30, 15), (4.93 * f, 0.13, 30), (1.006 * f, 0.35, 7.5)], secs, force, 0.13, seed)


def _rim82(midi, secs, force, seed):
    """A wet finger goes round the rim of a glass."""
    f = 440 * 2 ** ((midi - 69) / 12)
    n = int(SR * (secs + 0.5))
    t = np.arange(n) / SR
    e = np.clip(t / 0.16, 0, 1) ** 1.4 * np.clip((secs + 0.45 - t) / 0.5, 0, 1) ** 1.6
    w = 1 + 0.16 * np.sin(2 * PI * (4.6 + 0.3 * math_sin(seed)) * t + seed)
    ph = 2 * PI * f * t + 0.05 * np.sin(2 * PI * 4.6 * t + seed)
    r = np.random.default_rng(seed)
    return e * w * force * (np.sin(ph) + 0.16 * np.sin(2 * ph + 1) + 0.05 * np.sin(3 * ph) + 0.10 * band(r.normal(size=n), f * 0.92, f * 1.08) * 3)


def waltz82(secs=17.0, slow=1.0, rims=False):
    """Bars of 1.26 s from 0.02; the second part starts at 5.06, the third at 10.10. rims: only fingers on glasses, slower."""
    n = int(SR * secs)
    x, b = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    r = np.random.default_rng(12800)
    q_ = Q82 * slow
    for i, (a, d, k, g) in enumerate(TUNE82):
        at = 0.02 + a * q_ + (r.uniform(-0.008, 0.008) if a else 0.0)
        if at > secs - 0.1:
            break
        if rims:
            put(x, _rim82(k, d * q_ * 0.96, g, 12801 + i), at, 0.42), put(x, _rim82(k - 12, d * q_ * 0.96, g, 12841 + i), at, 0.20)
        else:
            put(x, _cup82(k, 1.3, g, 12801 + i), at, 0.70)
            if d >= 3:
                put(x, _rim82(k, d * q_ * 0.9, g, 12841 + i), at + 0.05, 0.16)
    for i, (lo, ch) in enumerate(BASS82):
        at = 0.02 + 6 * i * q_
        if at > secs - 0.2:
            break
        put(b, _pizz78(lo, 0.9, 12881 + i), at, 0.75)
        for j in (2, 4):
            for l_, k in enumerate(ch):
                if rims:
                    put(b, _rim82(k, 1.7 * q_, 0.5, 12900 + 20 * i + 3 * j + l_), at + j * q_, 0.12)
                else:
                    put(b, _cup82(k, 0.8, 0.45, 12900 + 20 * i + 3 * j + l_), at + j * q_ + 0.012 * l_ + r.uniform(0, 0.006), 0.34)
    y = np.tanh(1.1 * (x[:n] + 0.8 * b[:n]))
    return room(y, 1.7 if rims else 1.1, 5600, 0.32 if rims else 0.22, 12790)[:n]


def _nail82(r, force=1.0, hz=1.0):
    """A small fingertip, on the inside of a cup."""
    return modes([(1130 * hz, 1.0, 34), (2190 * hz, 0.55, 46), (3460 * hz, 0.22, 60), (520 * hz, 0.5, 60)], 0.30, force, 0.18, int(r.integers(1 << 30)))


def taps82(secs=1.1, seed=13000, hz=1.0):
    """Tap tap tap from inside (0.03, 0.20, 0.37); the foot of the cup rattles on the board."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * secs) + SR)
    for at, g in ((0.03, 0.85), (0.20, 0.75), (0.37, 1.0)):
        put(x, _nail82(r, g, hz), at, 1.0), put(x, _wood(r, 0.35 * g, 1.7, 0.10), at + 0.012, 0.5)
        for k in range(3):
            put(x, modes([(2600 * hz, 0.6, 90), (4100 * hz, 0.4, 110)], 0.08, 0.5, 0.4, int(r.integers(1 << 30))), at + 0.030 + 0.021 * k, 0.16 / (k + 1))
    return room(x[:int(SR * secs)], 0.5, 5200, 0.16, seed + 1)[:int(SR * secs)]


def lift82(secs=0.6, seed=13010):
    """A cup leaves the board: a little grit, a little ring."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.concatenate([band(r.normal(size=n), 1400, 5200) * np.sin(PI * np.clip(t / 0.10, 0, 1)) * 0.55, np.zeros(SR)])
    put(x, _nail82(r, 0.4, 1.25), 0.02, 0.6), put(x, _cup82(86 + seed % 3, 0.5, 0.35, seed), 0.07, 0.5)
    return room(x[:n], 0.5, 5200, 0.16, seed + 1)[:n]


def set82(secs=0.8, seed=13020):
    """And is set down the right way round (0.03)."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * secs) + SR)
    k = (79, 83, 76, 81, 84)[seed % 5]
    put(x, _wood(r, 0.7, 1.3, 0.2), 0.03, 1.0), put(x, _nail82(r, 0.9, 0.9), 0.03, 0.8), put(x, _cup82(k, 0.75, 0.8, seed), 0.034, 0.8), put(x, _nail82(r, 0.3, 1.1), 0.085, 0.4)
    return room(x[:int(SR * secs)], 0.6, 5200, 0.18, seed + 1)[:int(SR * secs)]


def mill82(secs=13.0, inside_=False):
    """A water wheel that takes its time: buckets fill, pour, a wooden axle complains once a turn. inside_: through a floor. Loop."""
    n = int(SR * (secs + 1.0))

    def f(r):
        t = np.arange(n) / SR
        beat = np.abs(np.sin(PI * t / 1.0)) ** 3                     # a bucket a second
        y = band(r.normal(size=n), 260, 2400) * (0.35 + 0.65 * beat) * 0.9 + band(r.normal(size=n), 60, 260) * (0.6 + 0.8 * beat) * 0.8 + 0.5 * _slosh(n, r, 900, 5200, 3.0)
        z = np.zeros(n + SR)
        for i in range(int(secs + 1)):
            put(z, _thud(r, r.uniform(0.3, 0.6), 0.3), 0.5 + i + r.uniform(-0.04, 0.04), 2.6), put(z, _bubbles(r, 0.8, 22, 200, 700), 0.4 + i, 0.6)
            if i % 4 == 1:
                put(z, _creak(r, 0.9, 118), 0.2 + i, 1.0)
        return y + z[:n]
    y = wide(f, (13031, 13032))
    if inside_:
        r = np.random.default_rng(13033)
        q = np.stack([band(y[:, k], 45, 420) for k in (0, 1)], 1) * 1.6
        d = np.zeros(n + SR)
        for i, at in enumerate((1.6, 5.1, 8.9, 11.7)):               # somewhere in the house water drips
            put(d, _drop(13040 + i, 820 + 60 * (i % 2)), at, 0.55)
        d = room(d[:n], 1.6, 4200, 0.5, 13045)[:n]
        t = np.arange(n) / SR
        clock = np.zeros(n + SR)
        for i in range(int((secs + 1.0) / 0.8125)):
            put(clock, _wood(r, 0.25, 1.8 if i % 2 else 1.55, 0.08), 0.1 + 0.8125 * i, 0.5)
        y = q + d + np.stack([clock[:n], np.roll(clock[:n], 70)], 1)
    return loop(y, 1.0)


def splat82(secs=0.5, seed=13050):
    """One drop from a wet coat on a stone tile (0.01)."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.concatenate([band(r.normal(size=n), 900, 6500) * np.exp(-t * 70) * 0.9 + band(r.normal(size=n), 180, 700) * np.exp(-t * 60) * 1.6, np.zeros(SR)])
    put(x, _drop(seed + 1, 640 + 50 * (seed % 3), 0.5), 0.012, 0.5)
    return room(np.concatenate([np.zeros(int(0.01 * SR)), x])[:n], 0.7, 4600, 0.26, seed + 2)[:n]


def free82(secs=3.4):
    """What was in the cup comes out: one round bloop (0.05), and then something that has been holding its breath for a long time lets go."""
    n = int(SR * secs)

    def f(r):
        t = np.arange(n) / SR
        x = np.zeros(n + SR)
        m = int(SR * 0.22)
        q = np.arange(m) / SR
        put(x, np.sin(2 * PI * (210 * q + 1500 * q * q)) * np.sin(PI * q / q[-1]), 0.05, 1.0), put(x, _bubbles(r, 0.9, 14, 420, 1300), 0.20, 0.35)
        e = np.clip((t - 0.25) / 0.9, 0, 1) ** 1.5 * np.clip((secs - 0.05 - t) / 1.6, 0, 1)
        for k, g in ((76, 0.6), (83, 0.5), (88, 0.42), (92, 0.22)):
            fr = 440 * 2 ** ((k - 69) / 12) * (1 + 0.004 * np.sin(2 * PI * 4.7 * t + k)) * (0.94 + 0.06 * np.clip(t / 1.3, 0, 1))
            x[:n] += 0.34 * g * e * np.sin(2 * PI * np.cumsum(fr) / SR) * (1 + 0.2 * np.sin(2 * PI * 5.1 * t + k))
        x[:n] += 0.30 * band(r.normal(size=n), 1100, 4200) * np.sin(PI * np.clip((t - 0.3) / 1.5, 0, 1)) ** 2
        return x[:n]
    y = wide(f, (13061, 13062))
    return np.stack([room(y[:, k], 1.8, 5200, 0.35, 13063 + k)[:n, k] for k in (0, 1)], 1)


def float82(secs=8.0):
    """Light that flies: two glasses that never quite agree. Loop."""
    n = int(SR * (secs + 1.0))

    def f(r):
        t = np.arange(n) / SR
        y = np.zeros(n)
        for k, g, w in ((76, 0.5, 0.21), (83, 0.45, 0.33), (88, 0.35, 0.27), (90, 0.14, 0.41)):
            fr = 440 * 2 ** ((k - 69) / 12) * (1 + 0.003 * np.sin(2 * PI * 4.4 * t + k))
            y += g * (0.55 + 0.45 * np.sin(2 * PI * w * t + r.uniform(0, 6))) * np.sin(2 * PI * np.cumsum(fr) / SR)
        return 0.5 * y + 0.10 * _slosh(n, r, 1800, 5200, 2.0)
    return loop(wide(f, (13071, 13072)), 1.0)


def wake82(secs=3.6):
    """Sixty-seven cups, and in every one of them somebody small has seen the light."""
    n = int(SR * secs)

    def f(r):
        x = np.zeros(n + SR)
        for i in range(120):
            u = r.random() ** 0.6
            at = 0.05 + (secs - 0.7) * u
            put(x, _nail82(r, r.uniform(0.15, 0.6), r.uniform(0.75, 1.7)), at, 0.24 * (0.25 + 0.75 * u) * (1.0 if at < secs - 1.2 else 0.5))
        t = np.arange(n) / SR
        e = np.clip(t / 1.8, 0, 1) ** 1.4 * np.clip((secs - 0.05 - t) / 0.9, 0, 1)
        for k, g in ((64, 0.6), (71, 0.5), (76, 0.45), (79, 0.32), (83, 0.22)):
            x[:n] += 0.26 * g * e * np.sin(2 * PI * 440 * 2 ** ((k - 69) / 12) * t + r.uniform(0, 6)) * (1 + 0.25 * np.sin(2 * PI * (4 + 0.1 * k % 1) * t + k))
        return x[:n]
    y = wide(f, (13081, 13082))
    return np.stack([room(y[:, k], 1.4, 5200, 0.30, 13083 + k)[:n, k] for k in (0, 1)], 1)


def match82(secs=1.6):
    """Struck on brick (0.02), it spits (0.20), it burns."""
    def f(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        g = np.interp(np.arange(n), np.arange(0, n + 160, 160), r.random(len(np.arange(0, n + 160, 160))) ** 1.5)
        y = band(r.normal(size=n), 1600, 7800) * np.sin(PI * np.clip((t - 0.02) / 0.20, 0, 1)) * (0.4 + g) * 1.3
        y += band(r.normal(size=n), 500, 6800) * np.clip((t - 0.19) / 0.03, 0, 1) * np.exp(-np.clip(t - 0.20, 0, 9) * 6.0) * 1.5
        return y + band(r.normal(size=n), 220, 1800) * np.clip((t - 0.25) / 0.2, 0, 1) * (0.5 + 0.9 * g) * 0.24 * np.clip((secs - t) / 0.3, 0, 1)
    return wide(f, (13091, 13092))


def whoomp82(secs=2.6):
    """Dry wood that has waited for this (0.03)."""
    n = int(SR * secs)

    def f(r):
        t = np.arange(n) / SR
        e = np.clip(t / 0.10, 0, 1) * np.exp(-np.clip(t - 0.12, 0, 9) * 2.2)
        y = band(r.normal(size=n), 40, 240) * e * 3.4 + band(r.normal(size=n), 240, 1400) * e * 1.0 + np.sin(2 * PI * np.cumsum(58 + 34 * np.exp(-t * 6)) / SR) * e * 0.8
        z = np.zeros(n + SR)
        for _ in range(26):
            put(z, modes([(r.uniform(900, 2600), 1.0, 70), (r.uniform(2800, 5200), 0.5, 100)], 0.08, 0.8, 0.5, int(r.integers(1 << 30))), 0.15 + (secs - 0.4) * r.random(), r.uniform(0.1, 0.6))
        return y + z[:n]
    return wide(f, (13101, 13102))


def steam82(secs=3.0):
    """A wet coat in front of a fire."""
    n = int(SR * secs)

    def f(r):
        t = np.arange(n) / SR
        e = np.clip(t / 0.25, 0, 1) * np.exp(-np.clip(t - 0.4, 0, 9) * 1.1) * np.clip((secs - t) / 0.4, 0, 1)
        g = np.interp(np.arange(n), np.arange(0, n + 500, 500), r.random(len(np.arange(0, n + 500, 500))))
        return band(r.normal(size=n), 2600, 9000) * e * (0.6 + 0.6 * g) + band(r.normal(size=n), 700, 2200) * e * 0.35 * g
    return wide(f, (13111, 13112))


def shrink82(secs=0.9, lo=190.0, seed=13120):
    """He gets smaller (0.03 to 0.38): a slide whistle made of cloth and air, and a puff."""
    n = int(SR * secs)

    def f(r):
        t = np.arange(n) / SR
        u = np.clip((t - 0.03) / 0.35, 0, 1)
        e = np.sin(PI * np.clip((t - 0.02) / 0.42, 0, 1)) ** 0.8
        fr = lo * 2 ** (0.95 * u ** 1.3) * (1 + 0.05 * np.sin(2 * PI * 17 * t) * (1 - u))
        ph = 2 * PI * np.cumsum(fr) / SR
        y = 0.55 * e * (np.sin(ph) + 0.35 * np.sin(2 * ph + 0.5) + 0.16 * np.sin(3 * ph))
        y += band(r.normal(size=n), 500, 3800) * np.exp(-((t - 0.30) / 0.12) ** 2) * 1.1
        z = np.concatenate([y, np.zeros(SR)])
        put(z, _cup82(int(69 + 12 * np.log2(lo * 3.8 / 440)), 0.5, 0.5, seed + 1), 0.37, 0.30)
        return z[:n]
    y = wide(f, (seed + 2, seed + 3))
    return np.stack([room(y[:, k], 0.7, 4800, 0.2, seed + 4 + k)[:n, k] for k in (0, 1)], 1)


def dome82(secs=2.2, hit=1.46):
    """A cup comes down over somebody very small. It lands at 1.46 and the world is outside."""
    n = int(SR * secs)

    def f(r):
        t = np.arange(n) / SR
        u = np.clip(t / hit, 0, 1)
        fr = 520 * np.exp(-1.9 * u)
        y = u ** 2.4 * (t < hit) * (0.9 * np.sin(2 * PI * np.cumsum(fr) / SR) + 1.1 * band(r.normal(size=n), 90, 900))
        z = np.concatenate([y, np.zeros(2 * SR)])
        put(z, modes([(74, 1.0, 5.0), (186, 0.8, 7), (331, 0.7, 9), (890, 0.5, 11), (1410, 0.35, 14)], 0.9, 1.0, 0.25, 13131), hit, 1.7)
        return z[:n]
    return wide(f, (13132, 13133))


def card82(secs=1.0):
    """A postcard goes under (0.02 to 0.75), the cup rides up on it."""
    n = int(SR * secs)

    def f(r):
        t = np.arange(n) / SR
        g = np.interp(np.arange(n), np.arange(0, n + 300, 300), r.random(len(np.arange(0, n + 300, 300))))
        y = band(r.normal(size=n), 1200, 6200) * np.sin(PI * np.clip((t - 0.02) / 0.76, 0, 1)) ** 0.6 * (0.35 + 0.8 * g)
        z = np.concatenate([y, np.zeros(SR)])
        put(z, _nail82(r, 0.5, 0.95), 0.22, 0.5), put(z, _nail82(r, 0.3, 1.0), 0.72, 0.4)
        return z[:n]
    return wide(f, (13141, 13142))


def homes82(secs=3.2):
    """One lamp after the other goes on round the pond: every 0.23 s from 0.10."""
    n = int(SR * secs)
    x = np.zeros(n + 2 * SR)
    for i, k in enumerate((76, 80, 83, 88, 85, 92, 88, 95, 92)):
        put(x, _cup82(k, 1.4, 0.8, 13150 + i), 0.10 + 0.23 * i, 0.62), put(x, _rim82(k - 12, 0.8, 0.5, 13170 + i), 0.12 + 0.23 * i, 0.16)
    return room(x[:n], 2.0, 5600, 0.36, 13190)[:n]


CUPSET = dict(waltz82=(lambda: waltz82(), 0.7), rims82=(lambda: waltz82(17.0, 1.45, True), 0.6), taps82=(taps82, 0.7), taps82b=(lambda: taps82(1.1, 13004, 0.94), 0.7), taps82c=(lambda: taps82(1.1, 13007, 1.5), 0.6),
              lift82=(lift82, 0.5), **{f"set82{c}": ((lambda s_: (lambda: set82(0.8, s_)))(13020 + i), 0.6) for i, c in enumerate("abcde")},
              mill82=(mill82, 0.6), mill82in=(lambda: mill82(13.0, True), 0.6), splat82a=(splat82, 0.5), splat82b=(lambda: splat82(0.5, 13054), 0.5), free82=(free82, 0.7), float82=(float82, 0.5), wake82=(wake82, 0.7),
              match82=(match82, 0.6), whoomp82=(whoomp82, 0.8), steam82=(steam82, 0.5), **{f"shrink82{c}": ((lambda h_, s_: (lambda: shrink82(0.9, h_, s_)))(150.0 * 1.52 ** i, 13120 + 10 * i + 400), 0.6) for i, c in enumerate("abcde")},
              dome82=(dome82, 0.8), card82=(card82, 0.5), homes82=(homes82, 0.6))


# ---------------------------------------------------------------- EP83: the gold bird on the salt
S83 = 0.125
# (sixteenth, length, midi, force): a small ten-string guitar, sixteen bars of eight sixteenths, long-short-short.
TUNE83 = [(0, 2, 76, .9), (2, 1, 79, .6), (3, 1, 81, .6), (4, 2, 83, .9), (6, 2, 81, .7), (8, 2, 79, .8), (10, 1, 81, .5), (11, 1, 79, .6), (12, 4, 76, .9),
          (16, 2, 74, .8), (18, 1, 76, .5), (19, 1, 79, .6), (20, 2, 81, .9), (22, 2, 79, .7), (24, 2, 76, .8), (26, 1, 79, .5), (27, 1, 76, .6), (28, 4, 71, .9),
          (32, 2, 76, .9), (34, 1, 79, .6), (35, 1, 81, .6), (36, 2, 83, .9), (38, 2, 86, .8), (40, 2, 83, .8), (42, 1, 81, .5), (43, 1, 79, .6), (44, 4, 81, .9),
          (48, 2, 79, .8), (50, 1, 76, .5), (51, 1, 74, .6), (52, 2, 76, .8), (54, 2, 74, .7), (56, 8, 76, .9),
          (64, 2, 88, .9), (66, 1, 86, .6), (67, 1, 83, .6), (68, 2, 86, .9), (70, 2, 83, .7), (72, 2, 81, .8), (74, 1, 83, .5), (75, 1, 81, .6), (76, 4, 79, .9),
          (80, 2, 81, .8), (82, 1, 83, .5), (83, 1, 86, .6), (84, 2, 88, .9), (86, 2, 86, .7), (88, 2, 83, .8), (90, 1, 81, .5), (91, 1, 79, .6), (92, 4, 83, .9),
          (96, 2, 81, .8), (98, 1, 79, .5), (99, 1, 76, .6), (100, 2, 79, .8), (102, 2, 81, .7), (104, 2, 83, .9), (106, 1, 81, .5), (107, 1, 79, .6), (108, 4, 76, .9),
          (112, 2, 74, .8), (114, 1, 76, .5), (115, 1, 79, .6), (116, 2, 76, .8), (118, 2, 74, .7), (120, 8, 76, 1.0)]
BASS83 = [(40, (64, 67, 71)), (40, (64, 67, 71)), (43, (62, 67, 71)), (47, (62, 66, 71)), (40, (64, 67, 71)), (43, (62, 67, 71)), (45, (64, 69, 72)), (40, (64, 67, 71)),
          (48, (64, 67, 72)), (43, (62, 67, 71)), (45, (64, 69, 72)), (47, (62, 66, 71)), (48, (64, 67, 72)), (43, (62, 67, 71)), (47, (62, 66, 71)), (40, (64, 67, 71))]


def _chara83(midi, secs, force, seed):
    """Two thin gut strings side by side on a very small guitar, never quite in tune."""
    f = 440 * 2 ** ((midi - 69) / 12)
    a = modes([(f, 1.0, 5.5), (2.003 * f, 0.62, 7.5), (3.01 * f, 0.40, 10), (4.03 * f, 0.22, 14), (5.05 * f, 0.13, 19), (6.1 * f, 0.07, 26)], secs, force, 0.10, seed)
    g = f * 1.0034
    b = modes([(g, 0.9, 6.0), (2.004 * g, 0.50, 8.0), (3.02 * g, 0.30, 11), (4.04 * g, 0.15, 15)], secs, force, 0.05, seed + 1)
    x = np.zeros(len(a) + 600)
    x[:len(a)] += a
    x[260:260 + len(b)] += b
    return x


def salt83(secs=17.0, slow=1.0):
    """Bars of 1.00 s from 0.02, the second half from 8.02. slow: the same, tired, with a breath of a pipe over it."""
    n = int(SR * secs)
    x, b, p = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    r = np.random.default_rng(13600)
    q_ = S83 * slow
    for i, (a, d, k, g) in enumerate(TUNE83):
        at = 0.02 + a * q_ + (r.uniform(-0.006, 0.006) if a else 0.0)
        if at > secs - 0.1:
            break
        put(x, _chara83(k, 1.1 + 0.2 * d, g, 13601 + 2 * i), at, 0.42)
        if slow > 1.2 and d >= 2:
            put(p, _pipe([(0.0, d * q_ * 0.96, 440 * 2 ** ((k - 12 - 69) / 12))], d * q_ + 0.4, 0.20, 13760 + i), at + 0.02, 0.17)
    for i, (lo, ch) in enumerate(BASS83):
        for h in (0, 4):
            at = 0.02 + (8 * i + h) * q_
            if at > secs - 0.2:
                break
            put(b, _pizz78(lo + (7 if h else 0), 0.9, 13840 + 2 * i + h // 4), at, 0.62)
            for j, up in ((2, 0), (3, 1)):
                for l_, k in enumerate(ch[::-1] if up else ch):
                    put(b, _chara83(k, 0.5, 0.34, 13880 + 40 * i + 4 * h + 8 * j + l_), at + j * q_ + 0.011 * l_, 0.22)
    y = np.tanh(1.15 * (x[:n] + 0.75 * b[:n] + p[:n]))
    return room(y, 1.9 if slow > 1.2 else 1.0, 5200, 0.30 if slow > 1.2 else 0.18, 13590)[:n]


def salt_night83(secs=13.0, day=False):
    """Nothing for forty miles: a thin wind, and now and then the salt ticks as it cools. day: a warm one, over a tin roof."""
    def one(r):
        n = int(SR * (secs + 1.0))
        g = _gust(r, n, 0.30)
        x = band(r.normal(size=n), 160, 520) * 1.5 * g + band(r.normal(size=n), 900, 2100) * 0.34 * g ** 2.2 + band(r.normal(size=n), 45, 110) * 0.8
        for _ in range(3 if day else 9):
            put(x, modes([(r.uniform(1900, 3600), 1.0, 90), (r.uniform(4200, 6500), 0.5, 140)], 0.12, r.uniform(0.2, 0.8), 0.5, int(r.integers(1 << 30))), r.uniform(0.2, secs - 0.4), 0.34)
        if day:
            for _ in range(5):
                put(x, modes([(r.uniform(210, 330), 1.0, 9), (r.uniform(620, 900), 0.6, 14), (r.uniform(1500, 2100), 0.3, 24)], 0.5, r.uniform(0.3, 0.7), 0.1, int(r.integers(1 << 30))), r.uniform(0.2, secs - 0.8), 0.22)
        return loop(x, 1.0)
    return wide(one, (13550 + 7 * day, 13551 + 7 * day))


def _claw83(r, force, heavy):
    """Three long toes on a salt crust; heavy: with a belly full of ore above them."""
    n = int(SR * 0.5)
    x = np.zeros(n)
    y = _crust(r, 0.5 + 0.8 * heavy, 0.16 + 0.10 * heavy)
    put(x, y, 0.004, 0.75 * force)
    for j in range(3):
        put(x, modes([(r.uniform(2300, 3300), 1.0, 85), (r.uniform(4600, 6200), 0.5, 120)], 0.10, 1.0, 0.4, int(r.integers(1 << 30))), 0.002 + 0.012 * j, 0.34 * force)
    if heavy:
        put(x, modes([(58, 1.0, 16), (97, 0.7, 22), (170, 0.3, 32)], 0.40, 1.0, 0.0, int(r.integers(1 << 30))), 0.006, 0.95 * force)
    return x


def waddle83(secs=7.2, step=0.60):
    """Left, right, left, right: heavy, and at every step the ore shifts inside."""
    n = int(SR * secs)
    x = np.zeros(n + 2 * SR)
    r = np.random.default_rng(14000)
    for i in range(int(round(secs / step))):
        at = 0.02 + i * step
        put(x, _claw83(r, 0.9 + 0.1 * (i % 2), 1.0), at, 0.8)
        for j in range(3):
            put(x, _coin(r, r.uniform(0.3, 0.7), 1.5), at + 0.14 + 0.035 * j + r.uniform(0, 0.02), 0.075)
    x[:2 * SR] += x[n:n + 2 * SR]                               # the last step rings on into the first
    y = x[:n]
    return np.stack([y, np.roll(y, 70)], 1)


def scurry83(secs=4.0, step=0.125):
    """Hungry: eight steps a second."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(14040)
    for i in range(int(round(secs / step))):
        put(x, _claw83(r, r.uniform(0.7, 1.0), 0.0), 0.01 + i * step, 0.8)
    x[:SR] += x[n:n + SR]
    y = x[:n]
    return np.stack([y, np.roll(y, 70)], 1)


def boots83(secs=5.6, step=0.70, slow=False):
    """My own shoes on the crust, as quiet as they go."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(14080 + 5 * slow)
    for i in range(int(round(secs / step))):
        at = 0.02 + i * step
        put(x, _crust(r, 1.0, 0.26), at, 0.70), put(x, _squash(r, 0.22, 0.6), at + 0.02, 0.50), put(x, _crust(r, 0.5, 0.16), at + 0.15, 0.35)
        put(x, modes([(95, 1.0, 26), (160, 0.5, 34)], 0.25, 0.8, 0.0, 14090 + i), at, 0.30)
    x[:SR] += x[n:n + SR]
    y = x[:n]
    return np.stack([y, np.roll(y, 60)], 1)


def gulp83(secs=2.2):
    """The beak throws it up (0.02), shuts (0.10), it goes down a long throat (0.30 to 1.05) and lands on the others (1.12)."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(14120)
    put(x, _coin(r, 0.8, 1.2), 0.02, 0.22), put(x, modes([(820, 1.0, 60), (1500, 0.7, 80)], 0.12, 1.0, 0.3, 14121), 0.10, 0.50)
    m = int(SR * 0.80)
    u = np.linspace(0, 1, m)
    f = 330 * (0.42 + 0.58 * (1 - u) ** 1.2) * (1 + 0.10 * np.sin(2 * PI * 7 * u))
    e = np.clip(u / 0.06, 0, 1) * np.clip((1 - u) / 0.25, 0, 1)
    put(x, e * (np.sin(np.cumsum(2 * PI * f / SR)) + 0.35 * np.sin(np.cumsum(4 * PI * f / SR)) + 0.35 * band(r.normal(size=m), 200, 900)), 0.30, 0.42)
    put(x, modes([(130, 1.0, 20), (215, 0.6, 28)], 0.4, 1.0, 0.0, 14122), 1.10, 0.75)
    for j in range(6):
        put(x, _coin(r, r.uniform(0.4, 1.0), 0.9), 1.12 + 0.045 * j + r.uniform(0, 0.02), 0.20)
    return room(x[:n], 0.7, 4800, 0.16, 14123)[:n]


def glow83(secs=8.0):
    """What a belly full of gold sounds like from close by: a warm chord that breathes."""
    def one(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        x = np.zeros(n)
        for i, f in enumerate((164.8, 246.9, 329.6, 493.9, 659.3, 987.8)):
            x += (0.9 / (1 + 0.8 * i)) * np.sin(2 * PI * f * t + r.uniform(0, 6.28)) * (0.65 + 0.35 * np.sin(2 * PI * (0.18 + 0.07 * i) * t + r.uniform(0, 6.28)))
        for _ in range(12):
            put(x, modes([(r.choice([1975, 2637, 3136, 3951]) * 1.0, 1.0, 4.5)], 0.9, r.uniform(0.2, 0.7), 0.0, int(r.integers(1 << 30))), r.uniform(0.1, secs - 0.3), 0.13)
        return loop(x + 0.10 * band(r.normal(size=n), 300, 1200), 1.0)
    return wide(one, (14150, 14151))


def out83(secs=3.0):
    """The light goes out: the chord slides down and is shut (0.55). After that there is only the wind."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(14170)
    m = int(SR * 0.58)
    u = np.linspace(0, 1, m)
    for i, f in enumerate((329.6, 493.9, 659.3, 987.8)):
        x[:m] += (0.6 / (1 + 0.5 * i)) * np.sin(np.cumsum(2 * PI * f * (1 - 0.62 * u ** 2) / SR)) * np.clip(u / 0.03, 0, 1) * (1 - u ** 6)
    put(x, modes([(46, 1.0, 7), (73, 0.7, 10), (118, 0.3, 16)], 1.4, 1.0, 0.0, 14171), 0.55, 1.1)
    for j in range(5):
        put(x, modes([(r.uniform(1800, 3300), 1.0, 26)], 0.3, 0.6, 0.2, 14172 + j), 0.62 + 0.13 * j, 0.08)
    return room(x[:n], 1.6, 3000, 0.28, 14178)[:n]


def flare83(secs=3.4):
    """And on again, all of it: it swells for half a second (full at 0.55) and stands there ringing."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(14190)
    e = np.clip(t / 0.55, 0, 1) ** 2.2 * np.exp(-np.clip(t - 0.55, 0, None) * 1.25)
    x = np.zeros(n)
    for i, f in enumerate((164.8, 247, 329.6, 415.3, 493.9, 659.3, 830.6, 987.8)):
        x += (0.7 / (1 + 0.35 * i)) * np.sin(2 * PI * f * t + i) * (1 + 0.12 * np.sin(2 * PI * (4 + 0.3 * i) * t))
    x = x * e + band(r.normal(size=n), 260, 1900) * 1.7 * np.clip(t / 0.55, 0, 1) ** 3 * np.exp(-np.clip(t - 0.55, 0, None) * 5.5)
    y = np.zeros(n + SR)
    y[:n] = x
    put(y, modes([(55, 1.0, 5), (82, 0.7, 7)], 1.6, 1.0, 0.0, 14191), 0.53, 0.9)
    for j in range(14):
        put(y, _coin(r, r.uniform(0.4, 1.0), 0.6), 0.55 + 0.07 * j + r.uniform(0, 0.03), 0.07)
    return room(y[:n], 2.0, 5200, 0.28, 14198)[:n]


def rope_fall83(secs=1.2):
    """A coil of rope lands on the salt (0.03) and settles."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(14210)
    for j, (at, g) in enumerate(((0.03, 1.0), (0.10, 0.6), (0.19, 0.45), (0.33, 0.25))):
        put(x, modes([(120, 1.0, 34), (210, 0.7, 44), (390, 0.35, 60)], 0.25, g, 0.05, 14211 + j), at, 0.75), put(x, _crust(r, 0.8, 0.20), at + 0.004, 0.55 * g)
        put(x, _squash(r, 0.16, 0.7), at + 0.02, 0.35 * g)
    return room(x[:n], 0.6, 3600, 0.14, 14218)[:n]


def sack_fall83(secs=1.4):
    """An empty sack: one soft breath of air (0.03), then cloth."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(14230)
    m = int(SR * 0.55)
    u = np.linspace(0, 1, m)
    put(x, band(r.normal(size=m), 140, 700) * np.clip(u / 0.05, 0, 1) * np.exp(-u * 5) * 3.6, 0.03, 0.7)
    put(x, modes([(74, 1.0, 20), (128, 0.5, 28)], 0.35, 1.0, 0.0, 14231), 0.03, 0.55)
    for j in range(3):
        put(x, _flap(r, 0.5, 0.26), 0.14 + 0.16 * j, 0.30 / (1 + j))
    return room(x[:n], 0.6, 3000, 0.14, 14238)[:n]


def pebbles83(secs=4.2):
    """A few stones go over (from 0.02), and it takes them a long time to get there (2.3)."""
    n = int(SR * secs)
    x, f = np.zeros(n + SR), np.zeros(n + SR)
    r = np.random.default_rng(14250)
    st = lambda g, h: modes([(h * 900, 1.0, 55), (h * 1720, 0.7, 75), (h * 2900, 0.4, 100)], 0.2, g, 0.3, int(r.integers(1 << 30)))    # noqa: E731
    for j in range(11):
        put(x, st(r.uniform(0.4, 1.0), r.uniform(0.7, 1.5)), 0.02 + 0.055 * j + r.uniform(0, 0.03), 0.34)
    for j in range(3):
        put(x, st(0.7, r.uniform(0.8, 1.2)), 0.85 + 0.30 * j, 0.15)
    for j in range(6):
        put(f, st(r.uniform(0.4, 0.9), r.uniform(0.6, 1.0)), 2.30 + 0.12 * j + r.uniform(0, 0.08), 0.20)
    y = room(x[:n], 1.0, 4200, 0.22, 14256)[:n]
    z = room(f[:n], 2.4, 1700, 0.85, 14257)[:n]
    return y + 0.7 * z


def rope_throw83(secs=2.2):
    """It is thrown (0.03), it runs out down the wall, and it is caught (0.85)."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(14270)
    m = int(SR * 0.80)
    u = np.linspace(0, 1, m)
    nz = r.normal(size=m)
    put(x, (band(nz, 500, 1600) * (1 - u) + band(nz, 1200, 3200) * u) * np.clip(u / 0.10, 0, 1) * (1 - u ** 5) * (0.55 + 0.45 * np.sin(2 * PI * (9 * u + 7 * u * u))), 0.03, 1.5)
    put(x, modes([(150, 1.0, 26), (260, 0.7, 36), (520, 0.3, 50)], 0.3, 1.0, 0.1, 14271), 0.85, 0.75)
    put(x, _squash(r, 0.30, 1.0), 0.87, 0.55), put(x, _squash(r, 0.26, 0.8), 1.30, 0.35)
    return room(x[:n], 1.8, 3000, 0.34, 14278)[:n]


def bird83(kind, secs=1.3):
    """It has very little to say. ask: up at the end; yes: down, content; hic: too much, too fast."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(14290 + len(kind) + ord(kind[0]))

    def call(d, f0, f1, g, roll):
        m = int(SR * d)
        u = np.linspace(0, 1, m)
        f = f0 + (f1 - f0) * u ** 1.6 + 14 * np.sin(PI * u)
        ph = np.cumsum(2 * PI * f / SR)
        am = 1 - roll * (0.5 + 0.5 * np.sin(2 * PI * 24 * d * u))
        return g * np.abs(np.sin(PI * u)) ** 0.7 * am * (np.sin(ph) + 0.55 * np.sin(2 * ph + 0.4) + 0.28 * np.sin(3 * ph + 1.0) + 0.10 * np.sin(5 * ph) + 0.10 * band(r.normal(size=m), 500, 1500))
    if kind == "ask":
        put(x, call(0.16, 290, 300, 0.7, 0.6), 0.03, 0.6), put(x, call(0.42, 280, 420, 1.0, 0.45), 0.24, 0.6)
    elif kind == "yes":
        put(x, call(0.50, 330, 215, 1.0, 0.75), 0.03, 0.6), put(x, call(0.30, 230, 200, 0.6, 0.8), 0.60, 0.5)
    else:
        put(x, call(0.11, 260, 620, 1.0, 0.0), 0.03, 0.75), put(x, modes([(120, 1.0, 26)], 0.2, 1.0, 0.0, 14299), 0.03, 0.5)
        for j in range(4):
            put(x, _coin(r, r.uniform(0.5, 1.0), 1.0), 0.13 + 0.05 * j, 0.20)
    return room(x[:n], 1.2, 3600, 0.22, 14298)[:n]


def wings83(secs=2.6):
    """Two wings nobody has flown with for years are opened (0.05 to 0.7): air, quills, and a drawer full of coins."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(14310)
    m = int(SR * 0.9)
    u = np.linspace(0, 1, m)
    put(x, (band(r.normal(size=m), 90, 420) * 2.4 + band(r.normal(size=m), 700, 2200) * 0.8) * np.sin(PI * u ** 0.7) ** 2, 0.05, 0.9)
    for j in range(22):
        put(x, modes([(r.uniform(700, 1500), 1.0, 60), (r.uniform(2100, 3300), 0.5, 90)], 0.12, r.uniform(0.3, 0.8), 0.4, 14311 + j), 0.10 + 0.026 * j, 0.14)
        put(x, _coin(r, r.uniform(0.2, 0.8), 1.0), 0.14 + 0.040 * j + r.uniform(0, 0.02), 0.06)
    return room(x[:n], 1.4, 4200, 0.24, 14339)[:n]


def tarp83(secs=6.0):
    """A blue sheet of plastic where a piece of roof used to be."""
    def one(r):
        x = np.zeros(int(SR * (secs + 1.0)))
        at = 0.1
        while at < secs + 0.4:
            g = r.uniform(0.3, 1.0)
            put(x, _flap(r, g, r.uniform(0.18, 0.32)), at, 0.55)
            m = int(SR * 0.22)
            put(x, band(r.normal(size=m), 1800, 5200) * np.exp(-np.linspace(0, 6, m)) * g, at + 0.02, 0.28)
            at += r.uniform(0.22, 0.85)
        return loop(x, 1.0)
    return wide(one, (14350, 14351))


def hat83(secs=0.9):
    """Felt pulled down over both ears (0.05)."""
    n = int(SR * secs)
    r = np.random.default_rng(14370)
    x = np.zeros(n + SR)
    m = int(SR * 0.34)
    u = np.linspace(0, 1, m)
    put(x, band(r.normal(size=m), 500, 2400) * np.sin(PI * u) ** 1.0 * (0.6 + 0.4 * np.sin(2 * PI * 5 * u)), 0.05, 1.0), put(x, modes([(140, 1.0, 40)], 0.2, 1.0, 0.0, 14371), 0.36, 0.45)
    return inside(x[:n], 0.5, 3800, 0.10, 14372)[:n]


def tooth83(secs=2.4):
    """The tip of a beak on a gold tooth (0.03): ting."""
    n = int(SR * secs)
    x = modes([(3520, 1.0, 5.0), (5280, 0.5, 8), (7040, 0.30, 12), (9400, 0.14, 20)], secs, 1.0, 0.25, 14390)[:n]
    x = np.concatenate([np.zeros(int(0.03 * SR)), x])[:n] * 0.6
    return room(np.concatenate([x, np.zeros(max(0, n - len(x)))]), 1.4, 7000, 0.24, 14391)[:n]


def hook83(secs=0.9, heavy=False):
    """Something is lifted off a nail in the wall (0.05). heavy: the whole sack."""
    n = int(SR * secs)
    r = np.random.default_rng(14410 + heavy)
    x = np.zeros(n + SR)
    put(x, modes([(1240, 1.0, 30), (2950, 0.6, 45), (4700, 0.3, 60)], 0.4, 0.8, 0.2, 14412 + heavy), 0.05, 0.34)
    put(x, _squash(r, 0.30 if heavy else 0.20, 0.9), 0.06, 0.6)
    if heavy:
        put(x, _flap(r, 0.7, 0.30), 0.16, 0.5)
    return inside(x[:n], 0.5, 3600, 0.20, 14415)[:n]


def nugget83(secs=1.2):
    """A lump of gold is taken out of a palm (0.03): dull, and heavier than it looks."""
    n = int(SR * secs)
    x = modes([(1480, 1.0, 26), (2310, 0.6, 34), (3890, 0.4, 44), (620, 0.6, 30)], secs, 1.0, 0.3, 14430)[:n] * 0.6
    return room(np.concatenate([np.zeros(int(0.03 * SR)), x])[:n], 0.7, 5200, 0.16, 14431)[:n]


SALTSET = dict(salt83=(lambda: salt83(), 0.7), slow83=(lambda: salt83(17.0, 1.45), 0.65), night83=(salt_night83, 0.5), day83=(lambda: salt_night83(13.0, True), 0.5), waddle83=(waddle83, 0.7), scurry83=(scurry83, 0.7),
               boots83=(boots83, 0.6), stroll83=(lambda: boots83(5.6, 1.40, True), 0.6), gulp83=(gulp83, 0.8), glow83=(glow83, 0.5), out83=(out83, 0.8), flare83=(flare83, 0.8), rope83=(rope_fall83, 0.7), sack83=(sack_fall83, 0.7),
               pebbles83=(pebbles83, 0.6), throw83=(rope_throw83, 0.7), ask83=(lambda: bird83("ask"), 0.7), yes83=(lambda: bird83("yes", 1.5), 0.7), hic83=(lambda: bird83("hic", 1.0), 0.7), wings83=(wings83, 0.8), tarp83=(tarp83, 0.6),
               hat83=(hat83, 0.6), tooth83=(tooth83, 0.7), hook83a=(lambda: hook83(), 0.6), hook83b=(lambda: hook83(0.9, True), 0.6), nugget83=(nugget83, 0.6))


# ---------------------------------------------------------------- EP84: the big one on the mountain
S84 = 0.17
# (sixteenth, length, midi, force): a squeezebox air with the short note first, eight bars of sixteen.
TUNE84 = [(0, 1, 74, .7), (1, 3, 79, .9), (4, 3, 83, .8), (7, 1, 81, .6), (8, 1, 79, .7), (9, 3, 76, .8), (12, 4, 74, .8),
          (16, 1, 71, .6), (17, 3, 74, .9), (20, 3, 76, .8), (23, 1, 79, .6), (24, 8, 81, .8),
          (32, 1, 83, .7), (33, 3, 86, .9), (36, 3, 83, .8), (39, 1, 81, .6), (40, 1, 79, .7), (41, 3, 76, .8), (44, 4, 74, .8),
          (48, 1, 76, .6), (49, 3, 79, .9), (52, 2, 81, .7), (54, 2, 76, .6), (56, 8, 79, .9),
          (64, 1, 88, .7), (65, 3, 86, .9), (68, 3, 83, .8), (71, 1, 86, .6), (72, 1, 88, .7), (73, 3, 83, .8), (76, 4, 81, .8),
          (80, 1, 83, .6), (81, 3, 86, .9), (84, 3, 81, .8), (87, 1, 79, .6), (88, 8, 76, .8),
          (96, 1, 74, .7), (97, 3, 79, .9), (100, 3, 83, .8), (103, 1, 81, .6), (104, 1, 79, .7), (105, 3, 76, .8), (108, 4, 74, .7)]
BASS84 = [(43, (62, 67, 71)), (43, (62, 66, 69)), (40, (59, 64, 67)), (43, (62, 67, 71)), (48, (60, 64, 67)), (45, (61, 64, 69)), (43, (62, 67, 71)), (43, (62, 67, 71))]


def _box84(midi, secs, force, seed):
    """One button of a small squeezebox: the bellows lean into it and let go."""
    y = _reed(midi, secs + 0.16, 1.0, 0.62, seed)
    t = np.arange(len(y)) / SR
    e = np.clip(t / 0.035, 0, 1) * np.clip((secs + 0.10 - t) / 0.10, 0, 1) * (0.78 + 0.22 * np.sin(PI * np.clip(t / max(secs, 0.1), 0, 1)))
    return y * e * force


def box84(secs=17.0, slow=1.0, alone=False):
    """Eight bars of 2.72 s from 0.02 (six fit into 17 s), the second half from 10.90.
    alone: one low whistle and nothing else, slower (x1.45)."""
    n = int(SR * secs)
    x, b = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    r = np.random.default_rng(14500)
    q_ = S84 * slow
    for i, (a, d, k, g) in enumerate(TUNE84):
        at = 0.02 + a * q_ + (r.uniform(-0.007, 0.007) if a else 0.0)
        if at > secs - 0.1:
            break
        if alone:
            put(x, _pipe([(0.0, d * q_ * 0.95, 440 * 2 ** ((k - 12 - 69) / 12))], d * q_ + 0.4, 0.26, 14501 + i), at, 0.42 * (0.5 + 0.5 * g))
        else:
            put(x, _box84(k, d * q_ * 0.92, g, 14501 + i), at, 0.13), put(x, _box84(k - 12, d * q_ * 0.92, g, 14561 + i), at + 0.004, 0.055)
    if not alone:
        for i, (lo, ch) in enumerate(BASS84):
            for h in (0, 4, 8, 12):
                at = 0.02 + (16 * i + h) * q_
                if at > secs - 0.2:
                    break
                put(b, _pizz78(lo + (7 if h in (4, 12) else 0), 0.9, 14600 + 4 * i + h // 4), at, 0.55)
                for l_, k in enumerate(ch):
                    put(b, _box84(k, 0.9 * q_, 0.6, 14640 + 16 * i + h + l_), at + 2 * q_, 0.050)
    y = np.tanh(1.1 * (x[:n] + b[:n]))
    return room(y, 2.4 if alone else 1.0, 4200 if alone else 5200, 0.42 if alone else 0.18, 14490)[:n]


def top84(secs=13.0):
    """The top of a mountain at sunrise: a wide, soft wind, heather that hisses a little, one very small bird a long way down. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        g = _gust(r, n, 0.30)
        x = band(r.normal(size=n), 110, 420) * 1.6 * g + band(r.normal(size=n), 1800, 5200) * 0.30 * g ** 2 + band(r.normal(size=n), 40, 95) * 0.7
        q = np.random.default_rng(14702)
        for at in (3.1, 3.52, 8.7, 9.05, 9.40):
            m = int(SR * 0.16)
            u = np.linspace(0, 1, m)
            put(x, np.sin(np.cumsum(2 * PI * (3150 - 700 * u + 120 * np.sin(2 * PI * 9 * u)) / SR)) * np.sin(PI * u) ** 1.0, at + q.uniform(0, 0.03), 0.075)
        return loop(x, 1.0)
    return wide(one, (14700, 14701))


def fog84(secs=12.0):
    """Inside the cloud: everything has wool round it. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        g = _gust(r, n, 0.55)
        x = band(r.normal(size=n), 60, 260) * 1.5 * g + band(r.normal(size=n), 420, 760) * 0.16 * g
        for _ in range(4):
            put(x, _drop(int(r.integers(1 << 30)), r.uniform(700, 1100), 0.6), r.uniform(0.2, secs - 0.4), 0.10)
        return loop(x, 1.0)
    return wide(one, (14710, 14711))


def dusk84(secs=12.0):
    """A village at supper time, heard from above: a burn behind the houses, a gate, one sheep that has something to say about it. Loop."""
    n = int(SR * (secs + 1.0))

    def one(r):
        g = _gust(r, n, 0.45)
        x = 0.8 * _slosh(n, r, 420, 2600, 5.0) + band(r.normal(size=n), 90, 340) * 1.0 * g
        q = np.random.default_rng(14722)
        for at, hz in ((2.2, 330), (3.3, 318), (8.6, 402)):
            m = int(SR * q.uniform(0.55, 0.8))
            u = np.linspace(0, 1, m)
            f = hz * (1 - 0.10 * u) * (1 + 0.035 * np.sign(np.sin(2 * PI * 8.5 * u * m / SR)))
            ph = np.cumsum(2 * PI * f / SR)
            y = sum(np.sin(k * ph) / k ** 0.8 * np.exp(-((k * hz - 1100) / 900) ** 2) for k in range(1, 9))
            put(x, y * np.clip(u / 0.08, 0, 1) * np.clip((1 - u) / 0.3, 0, 1) * (0.65 + 0.35 * np.sin(2 * PI * 8.5 * u * m / SR)), at, 0.13)
        return loop(x, 1.0)
    return wide(one, (14720, 14721))


def _gravel84(r, force=1.0, secs=0.30):
    x = _crust(r, 0.9, secs) * 0.7
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = x[:n] + band(r.normal(size=n), 700, 4200) * np.clip(t / 0.02, 0, 1) * np.exp(-t * 17) * 0.8
    return force * (x + 0.5 * modes([(105, 1.0, 28), (190, 0.5, 40)], secs, 1.0, 0.0, int(r.integers(1 << 30)))[:n])


def runs84(secs=4.5, step=0.30):
    """Boots on gravel in a very great hurry; the pack jumps after every step. Loop."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(14730)
    for i in range(int(round(secs / step))):
        at = 0.01 + i * step
        put(x, _gravel84(r, r.uniform(0.8, 1.0), 0.26), at, 0.8), put(x, _flap(r, 0.6, 0.20), at + 0.11, 0.30), put(x, _coin(r, 0.4, 1.6), at + 0.12, 0.05)
    x[:SR] += x[n:n + SR]
    y = x[:n]
    return np.stack([y, np.roll(y, 70)], 1)


def crunch84(secs=0.7, seed=14740):
    """One of her steps (0.02)."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * secs) + SR)
    put(x, _gravel84(r, 1.0, 0.42), 0.02, 1.0), put(x, _gravel84(r, 0.4, 0.25), 0.16, 0.6)
    return inside(x[:int(SR * secs)], 0.5, 3000, 0.14, seed + 1)[:int(SR * secs)]


def boom84(secs=3.2, seed=14750, far=False):
    """One of his (0.03). Afterwards the small stones need a moment."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, modes([(33, 1.0, 4.2), (47, 0.9, 6), (71, 0.6, 9), (118, 0.35, 14), (205, 0.2, 22)], 2.0, 1.0, 0.0, seed), 0.03, 1.3)
    m = int(SR * 0.6)
    put(x, band(r.normal(size=m), 60, 380) * np.exp(-np.arange(m) / SR * 7), 0.03, 2.2)
    if not far:
        put(x, _gravel84(r, 1.0, 0.5), 0.035, 1.0)
        for _ in range(26):
            put(x, modes([(r.uniform(900, 2600), 1.0, 60), (r.uniform(2800, 5200), 0.4, 90)], 0.10, r.uniform(0.2, 0.7), 0.4, int(r.integers(1 << 30))), 0.12 + r.uniform(0, 1) ** 1.6 * 1.5, 0.12)
    return room(x[:n], 2.4, 900 if far else 2600, 0.45 if far else 0.22, seed + 1)[:n]


def knock84(secs=1.8, seed=14760, indoors=False):
    """A finger as thick as a chimney, on somebody's front door (0.03): the house hops, every window says so, it lands (0.27).
    indoors: the same from the kitchen; the plates hop too and come down (0.33)."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for at, g in ((0.03, 1.0), (0.27, 0.55)):
        put(x, modes([(52, 1.0, 9), (83, 0.9, 12), (141, 0.6, 18), (236, 0.45, 26), (410, 0.22, 34)], 1.0, 1.0, 0.0, seed + int(100 * at)), at, 1.2 * g)
        put(x, _wood(r, g, 0.45, 0.5), at, 0.9)
        for j in range(7):
            put(x, modes([(r.uniform(1500, 2500), 1.0, 40), (r.uniform(3000, 4600), 0.6, 60)], 0.2, 1.0, 0.35, int(r.integers(1 << 30))), at + 0.015 + 0.028 * j + r.uniform(0, 0.012), 0.16 * g * (0.4 if indoors else 1.0))
    if indoors:
        for k, at in ((79, 0.33), (84, 0.35), (76, 0.41), (84, 0.45), (91, 0.38), (88, 0.50)):
            put(x, _cup82(k, 0.7, r.uniform(0.5, 1.0), int(r.integers(1 << 20))), at, 0.42), put(x, _clink(r, 0.7), at + 0.004, 0.35)
        return inside(x[:n], 0.7, 3600, 0.25, seed + 1)[:n]
    return room(x[:n], 1.6, 2400, 0.24, seed + 1)[:n]


def alarm84(secs=4.0):
    """A small blue car is very upset. Two tones, half a second each, heard from thirty metres up. Loop."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = np.where((t % 1.0) < 0.5, 640.0, 480.0)
    ph = np.cumsum(2 * PI * f / SR)
    x = np.tanh(2.2 * np.sin(ph)) + 0.3 * np.sin(3 * ph)
    g = np.clip((t % 0.5) / 0.02, 0, 1) * np.clip((0.5 - t % 0.5) / 0.03, 0, 1)
    y = band(x * g, 380, 2200)
    return room(np.concatenate([y, y]), 1.2, 1700, 0.45, 14771)[n:2 * n]


def lights84(secs=2.2):
    """House after house decides that nobody is at home: eight switches, 0.17 s apart (from 0.02), and a bolt."""
    r = np.random.default_rng(14780)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for k in range(8):
        q = 1.0 + 0.10 * ((k * 5) % 7 - 3) / 3
        put(x, modes([(1700 * q, 1.0, 90), (3300 * q, 0.6, 120), (420 * q, 0.6, 70)], 0.12, 1.0, 0.5, 14781 + k), 0.02 + 0.17 * k + (0.03 if k % 3 == 1 else 0), 0.9)
    put(x, _iron(r, 0.7, 0.4, 1.5), 1.52, 0.5), put(x, _wood(r, 0.7, 0.9, 0.2), 1.62, 0.8)
    return room(x[:n], 0.9, 3400, 0.28, 14790)[:n]


def arm84(secs=2.4, seed=14800):
    """An arm as long as a street goes through the fog (loudest at 1.0): air, and a lot of grass."""
    n = int(SR * secs)
    u = np.arange(n) / SR
    e = np.exp(-((u - 1.0) / 0.42) ** 2)

    def one(r):
        x = band(r.normal(size=n), 50, 210) * 2.2 * e + band(r.normal(size=n), 210, 900) * 0.8 * e ** 1.5 + band(r.normal(size=n), 2200, 6500) * 0.30 * np.exp(-((u - 1.08) / 0.34) ** 2) * (0.6 + 0.4 * np.sin(2 * PI * 13 * u + r.uniform(0, 6)))
        return x
    return wide(one, (seed, seed + 1))


def stone84(secs=2.0, seed=14810):
    """Something made of mountain moves: a low grumble with grit in it, and a few crumbs that fall off."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        e = np.sin(PI * np.clip(t / (secs - 0.3), 0, 1)) ** 1.2
        x = band(r.normal(size=n), 45, 170) * 2.4 * e * (0.6 + 0.4 * np.abs(np.sin(2 * PI * 6.3 * t + 2 * np.sin(2 * PI * 0.9 * t)))) + band(r.normal(size=n), 260, 1100) * 0.45 * e * np.abs(np.sin(2 * PI * 11 * t)) ** 3
        for _ in range(9):
            put(x, modes([(r.uniform(1100, 2700), 1.0, 70)], 0.08, r.uniform(0.3, 1), 0.4, int(r.integers(1 << 30))), secs * r.uniform(0.35, 0.92), 0.16)
        return x
    return wide(one, (seed, seed + 1))


def halo84(secs=5.0):
    """Rings of colour on a cloud, if you could hear them: glass, breath, a fifth that isn't quite one."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = np.zeros(n)
        for i, f in enumerate((293.7, 440.0, 662.0, 881.5, 1319.0)):
            x += (0.8 / (1 + 0.55 * i)) * np.sin(2 * PI * f * (1 + 0.0012 * np.sin(2 * PI * 0.4 * t + i)) * t + r.uniform(0, 6.28)) * (0.6 + 0.4 * np.sin(2 * PI * (0.23 + 0.09 * i) * t + r.uniform(0, 6.28)))
        x += band(r.normal(size=n), 1500, 4000) * 0.20
        return x * np.clip(t / 1.2, 0, 1) * np.clip((secs - t) / 1.2, 0, 1)
    return wide(one, (14820, 14821))


def mug84(secs=2.2):
    """An enamel mug that nobody is holding any more finds a rock (0.03), and then two more."""
    r = np.random.default_rng(14830)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for at, g in ((0.03, 1.0), (0.31, 0.6), (0.50, 0.42), (0.61, 0.3), (0.69, 0.2)):
        put(x, modes([(1240, 1.0, 14), (2310, 0.8, 19), (3790, 0.5, 26), (5600, 0.25, 40)], 0.6, 1.0, 0.25, 14831 + int(100 * at)), at, 0.8 * g), put(x, _gravel84(r, 0.5 * g, 0.12), at, 0.5)
    m = int(SR * 0.4)
    put(x, band(r.normal(size=m), 900, 5200) * np.exp(-np.arange(m) / SR * 9), 0.04, 0.5)
    return room(x[:n], 1.6, 4200, 0.25, 14839)[:n]


def hat84(secs=1.6):
    """A woollen hat leaves a head (0.03), turns over in the air, and arrives on gravel (0.95)."""
    r = np.random.default_rng(14840)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    m = int(SR * 0.85)
    u = np.linspace(0, 1, m)
    put(x, _flap(r, 1.0, 0.25), 0.03, 0.8), put(x, band(r.normal(size=m), 500, 2600) * np.abs(np.sin(PI * 4 * u)) ** 2 * (1 - u), 0.08, 0.6)
    put(x, modes([(150, 1.0, 40), (270, 0.5, 55)], 0.2, 1.0, 0.0, 14841), 0.95, 0.7), put(x, _gravel84(r, 0.35, 0.18), 0.95, 0.6)
    return room(x[:n], 0.7, 3600, 0.15, 14842)[:n]


def slide84(secs=2.0):
    """A stone finger goes under it, as carefully as a stone finger can (0.05 to 1.2), and lifts."""
    r = np.random.default_rng(14850)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.clip(t / 0.08, 0, 1) * np.clip((1.25 - t) / 0.25, 0, 1)
    x = np.concatenate([band(r.normal(size=n), 260, 2400) * e * (0.5 + 0.5 * np.abs(np.sin(2 * PI * 9 * t))) * 1.1 + band(r.normal(size=n), 50, 180) * e * 1.6, np.zeros(SR)])
    for _ in range(14):
        put(x, modes([(r.uniform(1300, 3200), 1.0, 70)], 0.08, r.uniform(0.2, 0.8), 0.4, int(r.integers(1 << 30))), r.uniform(0.1, 1.3), 0.2)
    return inside(x[:n], 0.5, 3600, 0.14, 14851)[:n]


def grouse84(secs=2.2):
    """Go back, go back, says the grouse. Nobody was going anywhere."""
    r = np.random.default_rng(14860)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for at, hz, ln in ((0.03, 230, 0.10), (0.17, 300, 0.17), (0.52, 226, 0.10), (0.65, 290, 0.17), (1.05, 215, 0.08), (1.20, 210, 0.08), (1.33, 205, 0.08)):
        m = int(SR * ln)
        u = np.linspace(0, 1, m)
        ph = np.cumsum(2 * PI * hz * (1 - 0.18 * u) / SR)
        y = sum(np.sin(k * ph) / k ** 0.6 * np.exp(-((k * hz - 1250) / 800) ** 2) for k in range(1, 13)) * (0.6 + 0.4 * np.sin(2 * PI * 34 * u * ln))
        put(x, y * np.sin(PI * u) ** 0.7, at, 0.6)
    return room(x[:n], 1.0, 3000, 0.22, 14861)[:n]


def paper84(secs=1.6):
    """Waxed paper under a pebble, in a small wind."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n + SR)
        for _ in range(26):
            m = int(SR * r.uniform(0.01, 0.05))
            put(x, band(r.normal(size=m), 1500, 7500) * np.linspace(1, 0, m), r.uniform(0.0, secs - 0.2), r.uniform(0.2, 0.9))
        t = np.arange(n) / SR
        return x[:n] * np.sin(PI * np.clip(t / secs, 0, 1)) ** 0.7
    return wide(one, (14870, 14871))


def weeks84(secs=3.0):
    """Eleven weeks go by: wind that is let out in eleven breaths, colder every time."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        k = t / secs
        g = np.abs(np.sin(PI * (t * 11 / secs))) ** 1.4
        return (band(r.normal(size=n), 160, 620) * 1.7 * (1 - 0.4 * k) + band(r.normal(size=n), 900, 2600) * 0.75 * k) * (0.25 + 0.75 * g) * np.clip(t / 0.1, 0, 1) * np.clip((secs - t) / 0.4, 0, 1)
    return wide(one, (14880, 14881))


def scream84(secs=4.2):
    """The bought one, a little lower than it came (from 0.05 to 1.40), said again by three mountains."""
    x = _take("scream84raw", 0.80, 1.98)
    x = band(_bend(x, int(len(x) / 0.80), 0.80, 0.80), 180, 6200)
    x = np.tanh(1.6 * x) * np.clip(np.arange(len(x)) / 300, 0, 1)
    n = int(SR * secs)
    y = np.zeros((n + SR, 2))
    y[:len(x), 0] += x
    y[:len(x), 1] += x
    for at, g, top, l_, r_ in ((0.85, 0.30, 2600, 1.0, 0.35), (1.62, 0.17, 1900, 0.3, 1.0), (2.50, 0.09, 1700, 0.8, 0.7)):
        i = int(at * SR)
        z = band(x, 260, top) * g
        y[i:i + len(z), 0] += z * l_
        y[i:i + len(z), 1] += z * r_
    w = room(y[:n].mean(1), 2.6, 1500, 1.0, 14890)[:n] - 0.5 * np.stack([y[:n].mean(1)] * 2, 1)
    return y[:n] + 0.16 * w


MUNROSET = dict(box84=(box84, 0.7), lone84=(lambda: box84(17.0, 1.45, True), 0.7), top84=(top84, 0.5), fog84=(fog84, 0.5), dusk84=(dusk84, 0.5), runs84=(runs84, 0.8), crunch84a=(crunch84, 0.8),
                crunch84b=(lambda: crunch84(seed=14743), 0.8), crunch84c=(lambda: crunch84(seed=14746), 0.8), boom84=(boom84, 0.9), boomfar84=(lambda: boom84(3.2, 14753, True), 0.8), knock84a=(knock84, 0.9),
                knock84b=(lambda: knock84(seed=14764), 0.9), hop84a=(lambda: knock84(seed=14766, indoors=True), 0.9), hop84b=(lambda: knock84(seed=14768, indoors=True), 0.9), alarm84=(alarm84, 0.5),
                lights84=(lights84, 0.7), arm84a=(arm84, 0.7), arm84b=(lambda: arm84(seed=14803), 0.7), stone84=(stone84, 0.7), halo84=(halo84, 0.5), mug84=(mug84, 0.7), hat84=(hat84, 0.7), slide84=(slide84, 0.7),
                grouse84=(grouse84, 0.6), paper84=(paper84, 0.6), weeks84=(weeks84, 0.6), scream84=(scream84, 0.9))


# ---------------------------------------------------------------- EP85: the hill that does the opposite
S85 = 0.205
# (eighth, length, midi, force): seven to the bar (3+2+2), twelve bars. The second four bars are the first four upside down.
TUNE85 = [(0, 1, 74, .9), (1, 1, 76, .6), (2, 1, 78, .6), (3, 2, 79, .9), (5, 2, 78, .7), (7, 1, 76, .8), (8, 1, 78, .6), (9, 1, 76, .6), (10, 2, 74, .8), (12, 2, 72, .7),
          (14, 1, 74, .9), (15, 1, 76, .6), (16, 1, 78, .6), (17, 2, 81, .9), (19, 2, 79, .7), (21, 3, 78, .8), (24, 2, 76, .7), (26, 2, 74, .7),
          (28, 1, 86, .9), (29, 1, 84, .6), (30, 1, 83, .6), (31, 2, 81, .9), (33, 2, 83, .7), (35, 1, 84, .8), (36, 1, 83, .6), (37, 1, 84, .6), (38, 2, 86, .8), (40, 2, 88, .7),
          (42, 1, 86, .9), (43, 1, 84, .6), (44, 1, 83, .6), (45, 2, 79, .9), (47, 2, 81, .7), (49, 3, 83, .8), (52, 2, 84, .7), (54, 2, 86, .7),
          (56, 1, 78, .8), (57, 1, 79, .6), (58, 1, 81, .6), (59, 2, 84, .9), (61, 2, 83, .7), (63, 1, 81, .8), (64, 1, 79, .6), (65, 1, 78, .6), (66, 2, 76, .8), (68, 2, 72, .7),
          (70, 1, 74, .8), (71, 1, 76, .6), (72, 1, 78, .6), (73, 2, 76, .8), (75, 2, 73, .7), (77, 5, 74, .9)]
BASS85 = [(38, 62), (36, 60), (38, 62), (43, 59), (43, 62), (36, 64), (43, 62), (38, 66), (38, 66), (36, 60), (45, 61), (38, 62)]


def _dulc85(midi, secs, force, seed):
    """A string course under a small wooden hammer; a long note is a quick roll."""
    r = np.random.default_rng(seed)
    f = 440 * 2 ** ((midi - 69) / 12)
    n = int(SR * (secs + 0.9))
    t = np.arange(n) / SR
    one = sum(g * np.sin(2 * PI * f * k * (1 + 0.0004 * k * k) * d * t + r.uniform(0, 6)) * np.exp(-t * (2.6 + 1.5 * k)) for d in (0.9988, 1.0013) for k, g in ((1, 0.60), (2, 0.42), (3, 0.24), (4, 0.16), (5, 0.10), (7, 0.05)))
    one = (one + 0.5 * band(r.normal(size=n), 1200, 5200) * np.exp(-t * 260)) * np.minimum(1, t / 0.0010)
    x = np.zeros(n)
    hits = 1 if secs < 0.30 else max(2, int(secs / 0.075))
    for i in range(hits):
        put(x, one, i * 0.075 + (r.uniform(-0.004, 0.004) if i else 0.0), force * (1.0 if i == 0 else 0.30 + 0.12 * (i % 2)))
    return x * 0.5


def dulc85(secs=17.3, slow=1.0, alone=False):
    """Twelve bars of 1.435 s from 0.02. alone: the hammer only, low, slower (x1.6), in a wide dark place."""
    n = int(SR * secs)
    x, b = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    r = np.random.default_rng(14900)
    q_ = S85 * slow
    for i, (a, d, k, g) in enumerate(TUNE85):
        at = 0.02 + a * q_ + (r.uniform(-0.006, 0.006) if a else 0.0)
        if at > secs - 0.1:
            break
        put(x, _dulc85(k - (12 if alone else 0), d * q_ * (0.4 if alone else 1.0), g, 14901 + i), at, 0.40)
    if not alone:
        for i, (lo, hi) in enumerate(BASS85):
            for h, k, g in ((0, lo, 1.0), (3, hi, 0.6), (5, lo + 7, 0.75)):
                at = 0.02 + (7 * i + h) * q_
                if at < secs - 0.2:
                    put(b, _pizz78(k, 0.9, 14980 + 3 * i + h), at, 0.52 * g)
            for h, g in ((0, 1.0), (1.5, 0.35), (3, 0.6), (4, 0.3), (5, 0.7), (6, 0.35)):          # a hand on a small frame drum
                at = 0.02 + (7 * i + h) * q_
                if at < secs - 0.2:
                    put(b, modes([(148 if h == 0 else 262, 0.9, 16), (330, 0.35, 30), (505, 0.2, 40)], 0.3, 1.0, 0.5, 15020 + 6 * i + int(h)), at, 0.16 * g)
    y = np.tanh(1.1 * (x[:n] + b[:n]))
    return room(y, 3.0 if alone else 1.0, 2600 if alone else 5400, 0.55 if alone else 0.17, 15100)[:n]


def _press85(x, k=0.9):
    """The loudest crack gives way, so that what follows it can be heard."""
    e = 3.2 * np.std(x) + 1e-9
    return np.tanh(k * x / e)


def day85(secs=12.0):
    """A village on a slope in the late sun: warm air, hens, somebody hammering two lanes away, voices that are only a hum. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        x = band(r.normal(size=n), 180, 900) * 0.42 * _gust(r, n, 0.4) + band(r.normal(size=n), 2200, 5200) * 0.07
        q = np.random.default_rng(15110)
        for at in (1.2, 1.55, 2.05, 6.7, 7.0, 9.6):                    # a hen, talking to herself
            m = int(SR * q.uniform(0.10, 0.20))
            u = np.linspace(0, 1, m)
            f = q.uniform(480, 620) * (1 + 0.25 * np.sin(PI * u))
            v = sum(np.sin(2 * PI * np.cumsum(f * k) / SR) / k for k in range(1, 7))
            put(x, band(v, 700, 2600) * np.sin(PI * u) ** 0.6, at, 0.10)
        for i in range(5):
            put(x, modes([(1240, 0.5, 14), (2150, 0.35, 20), (420, 0.5, 26)], 0.4, 1.0, 0.3, 15112 + i), 3.4 + 0.62 * i, 0.075)
        put(x, band(_kids72(q, n, 20, 0.8), 200, 1300), 0.0, 0.8)
        return loop(x, 1.0)
    return wide(one, (15120, 15121))


def night85(secs=12.0):
    """Night on the road between the hills: cold air close to the ground, two crickets who are not in a hurry. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        g = _gust(r, n, 0.35)
        x = band(r.normal(size=n), 90, 380) * 1.1 * g + band(r.normal(size=n), 700, 1700) * 0.12 * g ** 2
        t = np.arange(n) / SR
        for f, p, o in ((4150, 1.55, 0.0), (3720, 2.35, 0.8)):
            e = (np.sin(2 * PI * 28 * t) > 0) * (np.mod(t + o, p) < 0.42)
            x += 0.045 * np.sin(2 * PI * f * t) * np.convolve(e.astype(float), np.ones(120) / 120, "same")
        return loop(x, 1.0)
    return wide(one, (15130, 15131))


def edge85(secs=12.0):
    """Hanging over thirty metres of nothing: wind that goes round me, and a lake a long way down. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        g = _gust(r, n, 0.25)
        return loop(band(r.normal(size=n), 160, 700) * 1.5 * g + band(r.normal(size=n), 1300, 3000) * 0.20 * g ** 2 + _slosh(n, r, 260, 900, 0.45) * 0.10, 1.0)
    return wide(one, (15140, 15141))


def thumb85(secs=0.9):
    """Two thumbs: a sleeve and a small, decided 'dup', twice."""
    x = np.zeros(int(SR * secs))
    for i, (at, f) in enumerate(((0.05, 1.0), (0.42, 1.25))):
        put(x, _flap(np.random.default_rng(15150 + i), 0.5, 0.16), max(0, at - 0.05), 0.5), put(x, modes([(210 * f, 0.9, 22), (440 * f, 0.4, 30), (700 * f, 0.2, 44)], 0.3, 1.0, 0.25, 15152 + i), at, 0.8)
    return room(x, 0.5, 3600, 0.12, 15154)[:len(x)]


def breath85(secs=4.4, seed=15160, out=1.0):
    """Something the size of a hill breathes in through its nose, and lets it go."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        a = np.clip(np.sin(PI * np.clip(t / (0.42 * secs), 0, 1)), 0, 1) ** 1.3 * 0.6 + np.clip(np.sin(PI * np.clip((t - 0.46 * secs) / (0.52 * secs), 0, 1)), 0, 1) ** 1.1 * out
        return (band(r.normal(size=n), 45, 150) * 4.0 + band(r.normal(size=n), 150, 420) * 1.6 + band(r.normal(size=n), 600, 1400) * 0.14) * a
    return wide(one, (seed, seed + 1))


def ear85(secs=1.5, seed=15170):
    """An ear as big as a door turns towards a voice: thick leather, a few long hairs, the ring knocks against it."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    x = np.zeros(n)
    c = _creak(r, 0.75, 95)
    put(x, band(c, 90, 1500), 0.05, 1.2), put(x, _flap(r, 1.0, 0.40), 0.30, 0.9), put(x, _thud(r, 1.0, 0.4), 0.42, 3.0)
    put(x, modes([(820, 0.6, 5), (1640, 0.35, 7), (2590, 0.2, 9), (3900, 0.1, 12)], 0.9, 1.0, 0.1, seed + 2), 0.62, 0.20)
    return room(x, 0.9, 3400, 0.22, seed + 3)[:n]


def puff85(secs=1.0):
    """Someone small blows with all her might."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        e = np.clip(t / 0.05, 0, 1) * np.exp(-np.clip(t - 0.30, 0, 9) * 7)
        return (band(r.normal(size=n), 500, 2400) * 1.1 + band(r.normal(size=n), 2600, 6000) * 0.35) * e
    return wide(one, (15180, 15181))


def stuck85(secs=1.1):
    """The whole dandelion comes back: a soft 'fwoop' and a hundred little pats."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n)
        m = int(SR * 0.26)
        u = np.linspace(0, 1, m)
        put(x, band(r.normal(size=m), 300, 1800) * u ** 2.4, 0.0, 1.4)
        put(x, _thud(r, 1.0, 0.25), 0.24, 4.0)
        for _ in range(70):
            k = int(SR * 0.014)
            put(x, band(r.normal(size=k), 900, 4200) * np.linspace(1, 0, k), 0.24 + 0.30 * r.random() ** 1.8, r.uniform(0.15, 0.6))
        return _press85(x)
    return wide(one, (15190, 15191))


def beg85(secs=3.4):
    """Forty people on their roofs shout for something at the same time; no word can be made out."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n)
        for i in range(46):
            m = int(SR * r.uniform(0.35, 0.95))
            u = np.arange(m) / m
            f0 = r.choice((130, 165, 210, 250, 310, 380)) * r.uniform(0.9, 1.1)
            f = f0 * (1 + 0.22 * np.sin(PI * u) + 0.012 * np.sin(2 * PI * 5.5 * u * m / SR))
            v = sum(np.sin(k * 2 * PI * np.cumsum(f) / SR + r.uniform(0, 6)) / k ** 0.9 for k in range(1, 16))
            a, b = r.choice(((620, 1150), (430, 1900), (700, 1300)))
            v = band(v, 0.8 * a, 1.2 * a) + 0.6 * band(v, 0.85 * b, 1.15 * b) + 0.12 * band(v, 2300, 3200)
            put(x, v * np.sin(PI * u) ** 0.5, r.uniform(0.0, secs - m / SR), 0.10 * r.uniform(0.3, 1.0))
        t = np.arange(n) / SR
        return x * np.clip(t / 0.3, 0, 1) * np.clip((secs - t) / 0.5, 0, 1)
    y = wide(one, (15200, 15201))
    return y + 0.35 * room(y.mean(1), 1.4, 2600, 0.8, 15202)[:len(y)]


def thunder85(secs=3.4):
    """The answer: one roll, straight above the roofs."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = np.zeros(n)
        for _ in range(9):
            at = 0.55 * r.random() ** 1.5
            m = n - int(SR * at)
            u = np.arange(m) / SR
            put(x, band(r.normal(size=m), 28, 170) * np.exp(-u * r.uniform(1.2, 3.0)) * np.clip(u / 0.012, 0, 1), at, r.uniform(1.2, 3.4))
        return x + band(r.normal(size=n), 300, 1800) * 0.8 * np.exp(-t * 7) + band(r.normal(size=n), 60, 300) * 1.2 * np.exp(-t * 1.6)
    return wide(one, (15210, 15211))


def brolly85(secs=1.4):
    """Seven umbrellas, all ready."""
    r = np.random.default_rng(15220)
    x = np.zeros(int(SR * secs))
    for i in range(7):
        at = 0.04 + 0.11 * i + r.uniform(0, 0.05)
        put(x, _flap(r, r.uniform(0.6, 1.1), 0.20), at, 0.9), put(x, _clink(r, 0.4), at + 0.09, 0.22), put(x, _thud(r, 0.8, 0.2), at + 0.02, 2.0)
    return room(x, 0.6, 5200, 0.16, 15221)[:len(x)]


def crutch85(secs=1.1):
    """Two crutches and one plaster foot."""
    r = np.random.default_rng(15230)
    x = np.zeros(int(SR * secs))
    for at, f, g in ((0.04, 1.0, 0.8), (0.10, 1.12, 0.7), (0.52, 0.62, 1.0)):
        put(x, _wood(r, 1.0, f, 0.25), at, 0.55 * g), put(x, _gravel84(r, 0.6, 0.12), at, 0.5)
    return room(x, 0.5, 4200, 0.12, 15231)[:len(x)]


def queue85(secs=4.0):
    """A long line of people, each with something bad to wish: feet in the dust, low friendly talk."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n)
        for i in range(26):
            put(x, _gravel84(r, r.uniform(0.3, 0.8), 0.16), r.uniform(0, secs - 0.2), 0.40)
        for i in range(20):
            m = int(SR * r.uniform(0.12, 0.3))
            u = np.arange(m) / m
            f = r.choice((112, 128, 150, 205, 235)) * (1 + 0.10 * np.sin(PI * u) - 0.10 * u)
            v = sum(np.sin(k * 2 * PI * np.cumsum(f) / SR) / k for k in range(1, 12))
            v = band(v, 380, 760) + 0.5 * band(v, 1100, 1900)
            at = r.uniform(0, secs - 1.0)
            for k in range(int(r.integers(1, 4))):
                put(x, v * np.sin(PI * u) ** 0.7, at + 0.24 * k, 0.12 * r.uniform(0.4, 1.0))
        t = np.arange(n) / SR
        return x * np.clip(t / 0.15, 0, 1) * np.clip((secs - t) / 0.4, 0, 1)
    return wide(one, (15240, 15241))


def dance85(secs=2.6):
    """Hands and feet in seven: DUM da da DUM da DUM da, with a shout on top."""
    r = np.random.default_rng(15250)
    n = int(SR * secs)
    x = np.zeros(n)
    for b in range(2):
        for h, g in ((0, 1.0), (3, 0.7), (5, 0.8)):
            at = 0.02 + (7 * b + h) * S85 * 0.85
            put(x, _thud(r, 1.0, 0.3), at, 4.5 * g), put(x, _gravel84(r, 0.9, 0.12), at, 0.4 * g)
            for _ in range(7):                                         # claps, never quite together
                m = int(SR * 0.022)
                put(x, band(r.normal(size=m), 900, 3400) * np.linspace(1, 0, m) ** 2, at + r.uniform(0.0, 0.028), 0.55 * g * r.uniform(0.4, 1.0))
    y = room(x, 0.6, 5200, 0.18, 15251)[:n]
    z = beg85(secs)[:n]
    return y + 0.30 * z


def bikebell85(secs=1.6):
    """My present. One 'dring'."""
    x = np.zeros(int(SR * secs))
    for i in range(9):
        put(x, modes([(2310, 0.7, 3.6), (4630, 0.45, 5), (6120, 0.22, 7), (3490, 0.15, 6)], 1.5, 1.0, 0.25, 15260 + i), 0.02 + 0.034 * i, 0.16 * (0.6 + 0.4 * (i % 2)))
    return room(x, 0.6, 7000, 0.14, 15270)[:len(x)]


def turn85(secs=3.4):
    """A hill gets up on its elbow and looks round: rock on rock, turf that tears, small stones that run away."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        e = np.clip(t / 0.35, 0, 1) * np.clip((secs - t) / 1.2, 0, 1)
        x = (band(r.normal(size=n), 26, 90) * 5.0 + band(r.normal(size=n), 90, 260) * 1.5 * (0.55 + 0.45 * np.sin(2 * PI * 3.1 * t + r.uniform(0, 6)))) * e
        put(x, band(_creak(r, 1.6, 46), 50, 900), 0.15, 1.6)
        for _ in range(38):
            put(x, _gravel84(r, r.uniform(0.3, 1.0), 0.14), 0.5 + (secs - 0.9) * r.random() ** 1.2, 0.42)
        return x
    return wide(one, (15280, 15281))


def rings85(secs=1.8, seed=15290):
    """Three gold rings on a wrist as thick as a tree."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * secs))
    for i in range(9):
        f = r.choice((560, 640, 735)) * r.uniform(0.99, 1.01)
        put(x, modes([(f, 0.6, 4), (2.41 * f, 0.4, 5.5), (3.87 * f, 0.25, 7), (5.6 * f, 0.12, 9)], 1.4, 1.0, 0.12, seed + i), 0.02 + 0.10 * i + r.uniform(0, 0.05), 0.24 * r.uniform(0.35, 1.0) * (1 - 0.06 * i))
    return room(x, 1.1, 5200, 0.25, seed + 20)[:len(x)]


def pinch85(secs=1.9):
    """Two fingers take my backpack: the straps go tight, and the ground is gone."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n)
        put(x, _thud(r, 1.0, 0.4), 0.02, 4.5), put(x, _flap(r, 1.0, 0.25), 0.04, 1.0), put(x, band(_creak(r, 0.4, 210), 300, 2600), 0.12, 0.7)
        m = int(SR * 1.3)
        u = np.linspace(0, 1, m)
        w = band(r.normal(size=m), 240, 900) * (1 - u) + band(r.normal(size=m), 900, 2600) * 0.8 * u
        put(x, w * np.sin(PI * u ** 0.7) ** 1.2, 0.35, 1.7)
        return _press85(x, 1.3)
    return wide(one, (15310, 15311))


def fly85(secs=4.0):
    """The world goes by underneath: a big, slow arm in the wind. Loop."""
    def one(r):
        n = int(SR * (secs + 0.6))
        t = np.arange(n) / SR
        a = 0.62 + 0.38 * np.sin(2 * PI * t / 1.0)
        return loop(band(r.normal(size=n), 150, 620) * 1.9 * a + band(r.normal(size=n), 900, 2600) * 0.40 * a, 0.6)
    return wide(one, (15320, 15321))


def drop85(secs=2.2):
    """It lets go: strap, then only air, thinner and thinner."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = np.zeros(n)
        put(x, _flap(r, 1.0, 0.22), 0.02, 1.2)
        k = np.clip((t - 0.10) / 1.6, 0, 1)
        x += (band(r.normal(size=n), 260, 900) * (1 - k) + band(r.normal(size=n), 900, 3200) * 0.9 * k) * 1.9 * np.clip((t - 0.08) / 0.2, 0, 1) * (1 - 0.75 * k) * np.clip((secs - t) / 0.2, 0, 1)
        return x
    y = wide(one, (15330, 15331))
    n = len(y)
    t = np.arange(n) / SR                                             # a whistle that goes down with me, very quiet
    f = 1250 * np.exp(-0.85 * np.clip(t - 0.15, 0, 9))
    w = np.sin(2 * PI * np.cumsum(f) / SR) * np.clip((t - 0.15) / 0.1, 0, 1) * np.clip((secs - 0.1 - t) / 0.5, 0, 1)
    return y + 0.10 * np.stack([w, w], 1)


def splash85(secs=3.4):
    """In I go: a slap, a hollow 'whoomp', then it all comes down again as rain."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = band(r.normal(size=n), 500, 6000) * 2.0 * np.exp(-t * 7) * np.clip(t / 0.004, 0, 1) + band(r.normal(size=n), 60, 300) * 3.6 * np.exp(-t * 5)
        x += np.sin(2 * PI * np.cumsum(150 - 70 * np.clip(t / 0.3, 0, 1)) / SR) * np.exp(-t * 9) * 1.2
        x += band(r.normal(size=n), 1200, 5200) * 0.65 * np.clip((t - 0.35) / 0.4, 0, 1) * np.exp(-np.clip(t - 0.7, 0, 9) * 2.4)
        for _ in range(60):
            put(x, _drop(int(r.integers(1 << 30)), r.uniform(500, 1500), 0.8), 0.7 + 2.2 * r.random() ** 1.4, r.uniform(0.10, 0.40))
        return _press85(x + _slosh(n, r, 250, 1100, 0.9) * 0.35 * np.clip(t / 0.5, 0, 1), 1.2)
    return wide(one, (15340, 15341))


def roof85(secs=3.4):
    """The roof comes off like the lid of a pot: every nail, one long groan, then the whole night comes in."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = np.zeros(n)
        put(x, _thud(r, 1.0, 0.6), 0.02, 6.0)
        for i in range(16):
            put(x, _wood(r, r.uniform(0.6, 1.2), r.uniform(0.5, 1.3), 0.30), 0.04 + 0.62 * r.random(), 0.55)
        put(x, band(_creak(r, 1.1, 70), 70, 1800), 0.15, 2.0), put(x, band(_creak(r, 0.8, 118), 110, 2400), 0.45, 1.2)
        for _ in range(30):
            put(x, _gravel84(r, r.uniform(0.3, 0.9), 0.12), 0.4 + 1.6 * r.random(), 0.35)
        k = np.clip((t - 0.55) / 0.6, 0, 1)
        return _press85(x + (band(r.normal(size=n), 120, 700) * 2.0 + band(r.normal(size=n), 900, 2600) * 0.35) * k * np.clip((secs - t) / 0.5, 0, 1), 1.3)
    return wide(one, (15350, 15351))


def hush85(secs=0.7):
    """My hand over her mouth: a soft pat, and one 'mpf'."""
    r = np.random.default_rng(15360)
    n = int(SR * secs)
    x = np.zeros(n)
    put(x, _thud(r, 1.0, 0.2), 0.03, 3.0)
    m = int(SR * 0.02)
    put(x, band(r.normal(size=m), 700, 2600) * np.linspace(1, 0, m), 0.03, 0.8)
    m = int(SR * 0.24)
    u = np.linspace(0, 1, m)
    v = sum(np.sin(2 * PI * k * np.cumsum(228 + 30 * np.sin(PI * u)) / SR) / k ** 1.4 for k in range(1, 6))
    put(x, band(v, 150, 700) * np.sin(PI * u) ** 0.6, 0.10, 0.55)
    return room(x, 0.5, 3200, 0.10, 15361)[:n]


def sulk85(secs=3.0):
    """It has heard enough: the ear slides down the glass, and a very big somebody is a little hurt."""
    r = np.random.default_rng(15370)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    m = int(SR * 0.95)                                                 # skin on a window pane
    u = np.linspace(0, 1, m)
    f = 640 - 330 * u + 25 * np.sin(2 * PI * 7 * u)
    put(x, band(np.sign(np.sin(2 * PI * np.cumsum(f) / SR)) * (0.6 + 0.4 * np.sin(2 * PI * 31 * u)), 400, 2600) * np.sin(PI * u) ** 0.8, 0.05, 0.16)
    m = int(SR * 1.7)
    u = np.linspace(0, 1, m)
    f = 92 - 34 * u + 3 * np.sin(2 * PI * 4.5 * u * 1.7)
    v = sum(np.sin(2 * PI * k * np.cumsum(f) / SR) / k ** 1.0 for k in range(1, 22))
    v = band(v, 180, 520) + 0.35 * band(v, 700, 1100) + 0.5 * band(v, 60, 180)
    put(x, v * np.clip(u / 0.12, 0, 1) * (1 - u) ** 0.8, 0.95, 0.75)
    put(x, band(r.normal(size=m), 120, 600) * np.sin(PI * u) ** 1.2, 0.95, 0.9)
    return room(x, 1.8, 2200, 0.35, 15371)[:n]


def sit85(secs=2.4):
    """And then a hill sits down behind the houses, carefully."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n)
        put(x, _thud(r, 1.0, 0.9), 0.10, 8.0), put(x, modes([(38, 1.0, 3.2), (61, 0.7, 4.5), (88, 0.35, 7)], 2.0, 1.0, 0.0, int(r.integers(1 << 30))), 0.10, 1.0)
        for _ in range(26):
            put(x, _gravel84(r, r.uniform(0.2, 0.8), 0.12), 0.25 + 1.5 * r.random() ** 1.6, 0.36)
        for i in range(5):                                             # every cup in the village
            put(x, _clink(r, 0.5), 0.16 + 0.05 * i, 0.14)
        return _press85(x)
    return wide(one, (15380, 15381))


def cake85(secs=4.0):
    """Nine small flames, close. Loop."""
    def one(r):
        n = int(SR * (secs + 0.5))
        t = np.arange(n) / SR
        x = band(r.normal(size=n), 160, 700) * 0.45 * (0.7 + 0.3 * np.sin(2 * PI * 6.3 * t) * np.sin(2 * PI * 0.9 * t))
        for _ in range(26):
            m = int(SR * 0.006)
            put(x, band(r.normal(size=m), 1500, 6500), r.uniform(0, secs), r.uniform(0.2, 0.8))
        return loop(_press85(x), 0.5)
    return wide(one, (15390, 15391))


DIVSET = dict(dulc85=(dulc85, 0.7), low85=(lambda: dulc85(17.3, 1.6, True), 0.7), day85=(day85, 0.5), night85=(night85, 0.5), edge85=(edge85, 0.5), thumb85=(thumb85, 0.7), breath85=(breath85, 0.8),
              sniff85=(lambda: breath85(2.6, 15164, 0.35), 0.7), ear85a=(ear85, 0.8), ear85b=(lambda: ear85(seed=15174), 0.8), puff85=(puff85, 0.6), stuck85=(stuck85, 0.7), beg85=(beg85, 0.7), thunder85=(thunder85, 0.9),
              brolly85=(brolly85, 0.7), crutch85=(crutch85, 0.7), queue85=(queue85, 0.6), dance85=(dance85, 0.8), bikebell85=(bikebell85, 0.6), turn85=(turn85, 0.9), rings85a=(rings85, 0.6),
              rings85b=(lambda: rings85(seed=15400), 0.6), pinch85=(pinch85, 0.8), fly85=(fly85, 0.6), drop85=(drop85, 0.8), splash85=(splash85, 0.9), roof85=(roof85, 0.9), hush85=(hush85, 0.7), sulk85=(sulk85, 0.8),
              sit85=(sit85, 0.9), cake85=(cake85, 0.4))


# ---------------------------------------------------------------- EP86: the coat of mirrors
S86 = 0.205
# (eighth, length, midi, force): six to the bar, twelve bars, a small limping dance in E minor
TUNE86 = [(0, 1.5, 76, .9), (1.5, .5, 78, .5), (2, 2, 79, .8), (4, 2, 83, .7), (6, 1.5, 81, .9), (7.5, .5, 79, .5), (8, 4, 78, .8), (12, 1.5, 79, .9), (13.5, .5, 78, .5), (14, 2, 76, .8), (16, 2, 75, .7), (18, 2, 76, .9), (20, 4, 71, .7),
          (24, 1.5, 72, .9), (25.5, .5, 74, .5), (26, 2, 76, .8), (28, 2, 81, .7), (30, 1.5, 79, .9), (31.5, .5, 78, .5), (32, 4, 76, .8), (36, 1.5, 78, .9), (37.5, .5, 76, .5), (38, 2, 75, .8), (40, 2, 78, .7), (42, 6, 76, .9),
          (48, 1, 88, .8), (49, 1, 86, .6), (50, 2, 83, .8), (52, 2, 79, .7), (54, 1, 84, .8), (55, 1, 83, .6), (56, 4, 81, .8), (60, 1.5, 83, .9), (61.5, .5, 81, .5), (62, 2, 79, .8), (64, 2, 78, .7), (66, 5, 76, .9)]
BASS86 = [(40, 59), (43, 59), (40, 59), (40, 55), (45, 60), (40, 59), (47, 57), (40, 59), (43, 59), (45, 60), (47, 57), (40, 59)]


def _shard86(midi, secs, force, seed):
    """A strip of mirror glass, tapped with a fingernail: a clear note with two crooked ones above it."""
    r = np.random.default_rng(seed)
    f = 440 * 2 ** ((midi - 69) / 12)
    n = int(SR * (secs + 0.8))
    t = np.arange(n) / SR
    y = sum(g * np.sin(2 * PI * f * k * d * t + r.uniform(0, 6)) * np.exp(-t * q) for k, g, q in ((1, 0.70, 2.6), (2.756, 0.30, 7.0), (5.404, 0.12, 14.0)) for d in (0.9990, 1.0012))
    y = y + 0.35 * band(r.normal(size=n), 2500, 8000) * np.exp(-t * 420)
    return y * np.minimum(1, t / 0.0008) * np.clip((secs + 0.75 - t) / 0.2, 0, 1) * force * 0.5


def shard86(secs=15.6, slow=1.0, alone=False):
    """Twelve bars of 1.23 s from 0.02. alone: only the glass, an octave down and much slower, somewhere below."""
    n = int(SR * secs)
    x, b = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    r = np.random.default_rng(15500)
    q_ = S86 * slow
    for i, (a, d, k, g) in enumerate(TUNE86):
        at = 0.02 + a * q_ + (r.uniform(-0.007, 0.007) if a else 0.0)
        if at > secs - 0.1:
            break
        put(x, _shard86(k - (12 if alone else 0), d * q_, g, 15501 + i), at, 0.42)
    if not alone:
        for i, (lo, hi) in enumerate(BASS86):
            for h, k, g in ((0, lo, 1.0), (2, hi, 0.55), (4, hi + 4 if i in (6, 10) else hi, 0.55)):
                at = 0.02 + (6 * i + h) * q_
                if at < secs - 0.2:
                    put(b, _pizz78(k, 0.9, 15560 + 3 * i + h), at, 0.50 * g)
    y = np.tanh(1.1 * (x[:n] + b[:n]))
    return room(y, 3.4 if alone else 1.0, 3000 if alone else 5600, 0.60 if alone else 0.18, 15600)[:n]


def oven86(secs=12.0):
    """A bakery after closing: the oven cools, ticks, and hums to itself. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        x = band(r.normal(size=n), 60, 260) * 0.9 + 0.16 * np.sin(2 * PI * 98 * t) + 0.07 * np.sin(2 * PI * 196.6 * t)
        q = np.random.default_rng(15610)
        for i in range(17):
            f = q.uniform(1500, 3300)
            put(x, modes([(f, 0.8, 34), (f * 1.52, 0.4, 50), (f * 0.43, 0.5, 40)], 0.25, 1.0, 0.3, 15611 + i), q.uniform(0.2, secs - 0.3), q.uniform(0.05, 0.17))
        return loop(x, 1.0)
    return wide(one, (15630, 15631))


def cell86(secs=14.0):
    """The cellar: the air stands still, and once in a while a drop falls into something that is nearly full. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        x = band(r.normal(size=n), 45, 190) * 2.2 * _gust(r, n, 0.55) + band(r.normal(size=n), 500, 1300) * 0.05
        for i, at in enumerate((1.4, 4.9, 5.25, 9.1, 12.6)):
            put(x, room(_drop(15640 + i, 820 + 170 * (i % 3), 0.4), 1.6, 3600, 0.55, 15650 + i).mean(1), at, 0.34)
        return loop(x, 1.0)
    return wide(one, (15660, 15661))


def _ring86(n, r, many, at0, spread, g):
    """Many small mirrors touch."""
    x = np.zeros(n)
    for _ in range(many):
        f = 440 * 2 ** ((r.choice((88, 91, 95, 98, 100, 103)) + r.normal() * 0.25 - 69) / 12)
        k = modes([(f, 0.8, 9), (f * 1.51, 0.4, 14), (f * 2.62, 0.25, 22)], 0.7, 1.0, 0.05, int(r.integers(1 << 30)))
        put(x, k, max(0.0, at0 + abs(r.normal()) * spread), g * r.uniform(0.3, 1.0))
    return x


def coat86(secs=1.8, seed=15670, many=16, spread=0.16):
    """Somebody in a coat of forty mirrors turns round."""
    def one(r):
        return _ring86(int(SR * secs), r, many, 0.04, spread, 0.16)
    return wide(one, (seed, seed + 1))


def laugh86(secs=3.2):
    """The coat laughs along: a shake for every ha."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n)
        for i in range(15):
            x += _ring86(n, r, 6, 0.03 + 0.1923 * i, 0.022, 0.15 * (1.0 if i % 2 == 0 else 0.7) * (1 - 0.04 * i))
        return x
    return wide(one, (15680, 15681))


def needle86(secs=1.1):
    """A needle through thick wool, and the thread comes after it."""
    r = np.random.default_rng(15690)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    put(x, modes([(900, 0.6, 60), (2100, 0.3, 80)], 0.1, 1.0, 0.8, 15691), 0.06, 0.35)
    e = np.clip((t - 0.16) / 0.10, 0, 1) * np.clip((0.86 - t) / 0.25, 0, 1)
    x += band(r.normal(size=n), 1400, 5200) * e * (0.35 + 0.25 * np.abs(np.sin(2 * PI * 31 * t))) * 0.6
    return room(x, 0.5, 5200, 0.10, 15692)[:n]


def tap86(secs=1.0):
    """A fingertip on a mirror, twice."""
    x = np.zeros(int(SR * secs))
    for i, at in enumerate((0.05, 0.39)):
        put(x, modes([(690, 0.7, 40), (1720, 0.5, 34), (3260, 0.3, 40), (5200, 0.12, 60)], 0.3, 1.0, 0.35, 15700 + i), at, 0.8)
    return room(x, 0.7, 5200, 0.16, 15702)[:len(x)]


def ball86(secs=3.0):
    """A rubber ball comes down stone steps, one every 0.27 s, and rolls away across the floor."""
    r = np.random.default_rng(15710)
    n = int(SR * secs)
    x = np.zeros(n)
    for i in range(8):
        g = 1.0 if i < 6 else 0.55
        m = int(SR * 0.22)
        t = np.arange(m) / SR
        f = 150 + 55 * np.exp(-t * 40)
        k = np.sin(2 * PI * np.cumsum(f) / SR) * np.exp(-t * 26) + 0.55 * np.sin(2 * PI * np.cumsum(f * 4.1) / SR) * np.exp(-t * 38) + 0.7 * band(r.normal(size=m), 500, 2300) * np.exp(-t * 90)
        put(x, k, 0.03 + 0.27 * i, g * 0.8)
    t = np.arange(n) / SR
    e = np.clip((t - 1.9) / 0.2, 0, 1) * np.clip((secs - t) / 0.7, 0, 1)
    x += band(r.normal(size=n), 120, 620) * e * (0.7 + 0.3 * np.sin(2 * PI * 5.5 * t)) * 0.7
    return room(x, 1.4, 3600, 0.32, 15712)[:n]


def roll86(secs=2.0):
    """The ball rolls up to something and stops. Then a claw is put down beside it."""
    r = np.random.default_rng(15720)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.clip(t / 0.05, 0, 1) * np.clip((0.62 - t) / 0.45, 0, 1)
    x = band(r.normal(size=n), 110, 560) * e * (0.7 + 0.3 * np.sin(2 * PI * (6.0 * t - 3.2 * t * t))) * 1.3
    put(x, _claw86(15722, 1.0), 1.05, 0.85)
    return room(x, 1.4, 4200, 0.30, 15723)[:n]


def _claw86(seed, force):
    """A scaly foot on stone: three hooks land one after the other, and one of them scrapes."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * 0.7))
    for i in range(3):
        f = r.uniform(1500, 2500)
        put(x, modes([(f, 0.8, 45), (f * 1.7, 0.5, 60), (380, 0.8, 34)], 0.2, 1.0, 0.7, seed + 3 * i + 1), 0.02 + 0.045 * i + 0.02 * r.random(), force * (0.9, 0.7, 0.6)[i])
    m = int(SR * 0.22)
    u = np.linspace(0, 1, m)
    put(x, band(r.normal(size=m), 1800, 4800) * np.sin(PI * u) ** 0.8 * (0.5 + 0.5 * np.sign(np.sin(2 * PI * 62 * u))), 0.14, force * 0.30)
    put(x, _thud(r, 1.0, 0.3), 0.03, force * 3.5)
    return x


def claw86(secs=1.3, seed=15730, force=1.0):
    x = np.zeros(int(SR * secs))
    put(x, _claw86(seed, force), 0.02, 1.0)
    return room(x, 1.6, 4200, 0.34, seed + 9)[:len(x)]


def cord86(secs=2.4):
    """A baker's long shovel bends, and a string runs over its edge."""
    r = np.random.default_rng(15750)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    put(x, _creak(r, 0.9, 140), 0.05, 0.5), put(x, _creak(r, 0.7, 170), 1.25, 0.4)
    x += band(r.normal(size=n), 700, 2600) * np.abs(np.sin(2 * PI * 7.0 * t)) ** 3 * np.clip(t / 0.2, 0, 1) * np.clip((secs - 0.2 - t) / 0.3, 0, 1) * 0.30
    return room(x, 1.2, 3600, 0.28, 15752)[:n]


def flash86(secs=0.9):
    """A telephone takes a picture with the light on."""
    r = np.random.default_rng(15760)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for at, f, g in ((0.03, 2600, 1.0), (0.105, 1900, 0.8)):
        put(x, modes([(f, 0.7, 70), (f * 1.6, 0.4, 90), (f * 0.4, 0.4, 60)], 0.15, 1.0, 0.9, int(f)), at, g)
    x += 0.05 * np.sin(2 * PI * (5200 * t + 1700 * t * t)) * np.exp(-t * 5) + 0.12 * band(r.normal(size=n), 3000, 8000) * np.exp(-t * 14)
    return room(x, 0.8, 6000, 0.20, 15762)[:n]


def eyes86(secs=2.2):
    """An eye opens in every mirror at once."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = np.zeros(n)
        for i in range(40):                                     # forty wet little clicks
            f = r.uniform(700, 1500)
            put(x, modes([(f, 0.8, 70), (f * 1.9, 0.3, 90)], 0.12, 1.0, 0.5, int(r.integers(1 << 30))), 0.10 + abs(r.normal()) * 0.055, 0.22)
        e = np.clip((t - 0.12) / 0.05, 0, 1) * np.exp(-np.clip(t - 0.17, 0, 9) * 1.6)
        for f in (329.6, 349.2, 493.9, 523.3, 784.0):
            x += 0.13 * e * np.sin(2 * PI * f * t * (1 + 0.002 * np.sin(2 * PI * 5 * t)) + r.uniform(0, 6))
        return x
    return wide(one, (15770, 15771))


def stone86(secs=2.4, seed=15780, back=False):
    """Skin turns into stone: a creeping crackle that ends in one dull knock. back: it lets go again, and somebody breathes in."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for i in range(150):
        u = r.random() ** 0.8
        at = 0.04 + 1.15 * u
        f = 900 + 1700 * r.random() * (1 - 0.5 * u)
        put(x, modes([(f, 0.7, 90), (f * 0.38, 0.6, 60)], 0.1, 1.0, 0.8, int(r.integers(1 << 30))), at, (0.10 + 0.22 * u) * r.uniform(0.4, 1.0))
    x += band(r.normal(size=n), 180, 900) * np.clip(t / 0.3, 0, 1) * np.clip((1.35 - t) / 0.25, 0, 1) * 0.55
    if back:
        m = int(SR * 0.7)
        u = np.linspace(0, 1, m)
        put(x, band(r.normal(size=m), 700, 3200) * np.sin(PI * u) ** 1.2 * (0.4 + 0.6 * u), 1.30, 0.75)
    else:
        put(x, modes([(92, 1.0, 11), (171, 0.6, 16), (420, 0.35, 30)], 0.8, 1.0, 0.7, seed + 2), 1.26, 1.1)
    return room(np.tanh(1.3 * x), 1.6, 3600, 0.30, seed + 3)[:n]


def cluck86(secs=1.3, seed=15800):
    """A rooster with a very old throat thinks about something: one low, slow 'boook'."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    x = np.zeros(n)
    for at, d, f0, f1, g in ((0.05, 0.13, 150, 175, 0.6), (0.30, 0.62, 165, 118, 1.0)):
        m = int(SR * d)
        u = np.linspace(0, 1, m)
        p = np.cumsum((f0 + (f1 - f0) * u) * (1 + 0.05 * np.sin(2 * PI * 27 * u * d))) / SR
        v = sum(np.sin(2 * PI * k * p) / k ** 0.75 for k in range(1, 16))
        v = band(v, 260, 520) * 1.2 + band(v, 800, 1500) * 0.9 + 0.30 * band(r.normal(size=m), 500, 2200) * (0.5 + 0.5 * np.sin(2 * PI * 24 * u * d))
        put(x, v * np.clip(u / 0.08, 0, 1) * np.clip((1 - u) / 0.35, 0, 1), at, g * 0.5)
    return room(x, 1.6, 2600, 0.32, seed + 3)[:n]


def neck86(secs=2.0):
    """It breathes out, warm, right behind me: a wheeze with a rattle at the end, and a few feathers stir."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        e = np.abs(np.sin(PI * np.clip(t / 1.35, 0, 1))) ** 1.1
        x = (band(r.normal(size=n), 280, 1100) * 1.1 + band(r.normal(size=n), 1500, 3200) * 0.25) * e
        x += 0.10 * e * np.sin(2 * PI * np.cumsum(410 + 30 * np.sin(2 * PI * 6 * t)) / SR) + band(r.normal(size=n), 160, 420) * 1.2 * e * (np.sin(2 * PI * 23 * t) > 0.2) * np.clip((t - 0.7) / 0.3, 0, 1)
        return x + band(r.normal(size=n), 3200, 7000) * 0.05 * np.abs(np.sin(PI * np.clip((t - 0.2) / 1.6, 0, 1)))
    return wide(one, (15820, 15821))


def egg86(secs=1.4):
    """Something inside knocks, twice."""
    x = np.zeros(int(SR * secs))
    for i, at in enumerate((0.05, 0.23)):
        put(x, modes([(640, 0.9, 34), (1130, 0.6, 44), (2450, 0.3, 60), (240, 0.6, 30)], 0.25, 1.0, 0.45, 15840 + i), at, 0.9 if i else 0.75)
    put(x, modes([(3300, 0.5, 80), (5100, 0.4, 100)], 0.1, 1.0, 0.9, 15843), 0.245, 0.35)
    return room(x, 0.5, 4600, 0.12, 15844)[:len(x)]


def kids86(secs=2.6):
    """Two pairs of small shoes run down stone steps."""
    r = np.random.default_rng(15850)
    n = int(SR * secs)
    x = np.zeros(n)
    for k, (t0, p) in enumerate(((0.05, 0.150), (0.52, 0.165))):
        for i in range(12):
            at = t0 + p * i
            if at < secs - 0.3:
                put(x, modes([(310 + 60 * k, 0.9, 40), (760, 0.4, 60), (1750, 0.25, 80)], 0.15, 1.0, 0.8, 15851 + 20 * k + i), at + r.uniform(-0.01, 0.01), 0.55 * r.uniform(0.7, 1.0))
    return room(x, 1.4, 3400, 0.34, 15899)[:n]


COATSET = dict(shard86=(shard86, 0.62), low86=(lambda: shard86(30.0, 2.2, True), 0.62), oven86=(oven86, 0.5), cell86=(cell86, 0.5), coat86=(coat86, 0.6), coat86b=(lambda: coat86(1.6, 15674, 9, 0.22), 0.55), laugh86=(laugh86, 0.65), needle86=(needle86, 0.5),
               tap86=(tap86, 0.6), ball86=(ball86, 0.75), roll86=(roll86, 0.7), claw86a=(claw86, 0.7), claw86b=(lambda: claw86(1.3, 15734, 1.0), 0.75), claw86c=(lambda: claw86(1.4, 15738, 1.0), 0.8), cord86=(cord86, 0.5), flash86=(flash86, 0.7),
               eyes86=(eyes86, 0.75), stone86=(stone86, 0.75), stone86b=(lambda: stone86(2.4, 15786), 0.75), thaw86=(lambda: stone86(2.4, 15792, True), 0.7), cluck86=(cluck86, 0.6), cluck86b=(lambda: cluck86(1.3, 15806), 0.6), neck86=(neck86, 0.65),
               egg86=(egg86, 0.6), kids86=(kids86, 0.6))


# ---------------------------------------------------------------- EP87: the drop bears
S87 = 0.21
# (eighth, length, midi, force): six to the bar, twelve bars, somebody plays a guitar at a camp fire and is in no hurry
TUNE87 = [(0, 1, 67, .8), (1, 1, 71, .6), (2, 2, 74, .9), (4, 1, 76, .7), (5, 1, 74, .5), (6, 2, 71, .8), (8, 1, 67, .5), (9, 3, 69, .8), (12, 1, 72, .8), (13, 1, 76, .6), (14, 2, 79, .9), (16, 1, 77, .7), (17, 1, 76, .5), (18, 4, 74, .8), (22, 2, 71, .5),
          (24, 1, 69, .8), (25, 1, 72, .6), (26, 2, 74, .9), (28, 1, 78, .7), (29, 1, 74, .5), (30, 2, 76, .8), (32, 1, 72, .5), (33, 3, 67, .8), (36, 1, 71, .8), (37, 1, 70, .5), (38, 2, 71, .8), (40, 2, 74, .7), (42, 5, 67, .9),
          (48, 1, 76, .8), (49, 1, 79, .6), (50, 2, 84, .9), (52, 2, 79, .7), (54, 1, 83, .8), (55, 1, 79, .6), (56, 3, 74, .8), (59, 1, 71, .5), (60, 1, 73, .8), (61, 1, 76, .6), (62, 2, 79, .9), (64, 2, 78, .7), (66, 5, 79, .9)]
BASS87 = [(43, 55, 59), (38, 55, 59), (48, 55, 60), (43, 55, 59), (38, 54, 60), (48, 55, 60), (43, 55, 59), (43, 55, 59), (48, 55, 60), (47, 55, 59), (45, 55, 61), (43, 55, 59)]


def gum87(secs=15.8):
    """Twelve bars of 1.26 s from 0.02: a gut string guitar with a thumb for the bass."""
    n = int(SR * secs)
    x = np.zeros(n + 6 * SR)
    r = np.random.default_rng(15900)
    for i, (a, d, k, g) in enumerate(TUNE87):
        put(x, _nylon(k, d * S87 + 0.9, g, 15901 + i), 0.02 + a * S87 + (r.uniform(-0.009, 0.009) if a else 0), 0.50)
    for i, (lo, m1, m2) in enumerate(BASS87):
        for h, k, g in ((0, lo, 1.0), (2, m1, 0.50), (3, m2, 0.42), (4, m1, 0.50)):
            at = 0.02 + (6 * i + h) * S87 + r.uniform(0, 0.008)
            if at < secs - 0.2:
                put(x, _nylon(k, 1.1, 0.8, 15960 + 4 * i + h), at, 0.42 * g)
    return room(np.tanh(1.1 * x[:n]), 0.8, 5000, 0.14, 16010)[:n]


def low87(secs=32.0):
    """The same tune when somebody is sitting above it: one low string, minor, very slow; bars of 2.646 s."""
    n = int(SR * secs)
    x = np.zeros(n + 6 * SR)
    q = S87 * 2.1
    flat = {71: 70, 76: 75, 83: 82, 78: 77, 69: 68}
    for i, (a, d, k, g) in enumerate(TUNE87):
        put(x, _pizz78(flat.get(k, k) - 24, g, 16020 + i), 0.02 + a * q, 0.75)
    for i in range(12):                                         # and one that is bowed, far down
        m = int(SR * 2.9)
        t = np.arange(m) / SR
        f = 440 * 2 ** ((BASS87[i][0] - 12 - 69) / 12)
        y = sum(np.sin(2 * PI * f * h * t + h) / h ** 1.3 for h in range(1, 9)) * (0.8 + 0.2 * np.sin(2 * PI * 4.3 * t))
        put(x, y * np.minimum(1, t / 0.8) * np.clip((2.85 - t) / 0.7, 0, 1), 0.02 + i * 6 * q, 0.055)
    return room(np.tanh(1.1 * x[:n]), 3.2, 2600, 0.5, 16080)[:n]


def bush87(secs=14.0):
    """A gum forest at night: leaves far up, crickets, and two frogs that sound like a plucked banjo. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        x = _leaves_(r, n, 1500, 6000) * 0.35 + band(r.normal(size=n), 90, 420) * 0.35 * _gust(r, n, 0.4)
        q = np.random.default_rng(16090)
        for hz, rate, g in ((4180, 21, 0.10), (3620, 13, 0.07)):
            x += _chirr(q, secs + 1.0, hz, rate)[:n] * g
        for at, f, g in ((1.3, 172, 0.5), (1.95, 158, 0.42), (5.2, 172, 0.45), (6.0, 158, 0.40), (6.7, 158, 0.3), (9.8, 172, 0.5), (11.9, 158, 0.42)):
            y = modes([(f, 1.0, 9), (f * 2.02, 0.7, 12), (f * 3.05, 0.5, 17), (f * 4.1, 0.3, 24)], 0.45, 1.0, 0.05, int(at * 10) + 16100)
            put(x, y, at + r.uniform(0, 0.002), g * 0.34)
        return loop(x, 1.0)
    return wide(one, (16110, 16111))


def _fork87(seed, hz=1.0, force=1.0, secs=1.6):
    """A steel fork is touched: thin, clear, it goes on for a while."""
    r = np.random.default_rng(seed)
    f = 1865 * hz * r.uniform(0.985, 1.015)
    return modes([(f, 1.0, 4.2), (f * 1.004, 0.6, 4.4), (f * 2.41, 0.6, 7), (f * 3.93, 0.35, 11), (f * 0.38, 0.35, 16)], secs, force, 0.15, seed)


def ting87(secs=1.8):
    r = np.random.default_rng(16120)
    x = np.zeros(int(SR * secs))
    put(x, _fork87(16121, 1.0), 0.02, 0.5)
    return room(x, 0.9, 7000, 0.2, 16122)[:len(x)]


def forks87(secs=1.8):
    """Four forks in a fist."""
    r = np.random.default_rng(16130)
    x = np.zeros(int(SR * (secs + 1.5)))
    for i in range(11):
        put(x, _fork87(16131 + i, r.uniform(0.8, 1.35), r.uniform(0.3, 1.0), 0.9), 0.02 + 0.055 * i + r.uniform(0, 0.03), 0.30)
    return room(x[:int(SR * secs)], 0.7, 7000, 0.15, 16145)[:int(SR * secs)]


def tuck87(secs=1.1):
    """A fork goes behind a hat band."""
    r = np.random.default_rng(16150)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 500, 3600) * np.clip(t / 0.04, 0, 1) * np.clip((0.30 - t) / 0.14, 0, 1) * 1.5
    put(x, _wood(r, 0.6, 0.8, 0.15), 0.27, 0.35)
    put(x, _fork87(16151, 0.92, 0.8, 0.8), 0.28, 0.32)
    return room(x, 0.6, 6000, 0.12, 16152)[:n]


def smear87(secs=1.6):
    """Something thick and black on skin."""
    r = np.random.default_rng(16160)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.clip(np.sin(2 * PI * 1.43 * t), 0, 1) ** 0.7 * np.clip((secs - 0.1 - t) / 0.2, 0, 1)
    x = band(r.normal(size=n), 250, 1700) * e * 2.0
    for i in range(26):
        at = r.uniform(0.05, secs - 0.35)
        put(x, _drop(16161 + i, r.uniform(500, 1100), 0.3), at, 0.18 * float(e[int(at * SR)]))
    return room(x, 0.5, 4200, 0.08, 16190)[:n]


def click87(secs=0.6):
    """The switch of a torch."""
    r = np.random.default_rng(16200)
    x = np.zeros(int(SR * secs))
    for at, g in ((0.02, 1.0), (0.055, 0.6)):
        put(x, modes([(1650, 1.0, 85), (3900, 0.7, 120), (720, 0.5, 70)], 0.12, 1.0, 0.7, int(at * 1000) + 16201), at, 0.6 * g)
    return room(x, 0.5, 6000, 0.12, 16203)[:len(x)]


def sizzle87(secs=6.0):
    """Fat drips into a fire. Loop."""
    def one(r):
        n = int(SR * (secs + 0.8))
        x = band(r.normal(size=n), 3200, 11000) * 0.30 * (0.7 + 0.3 * np.abs(band(r.normal(size=n), 2, 9)) * 4)
        for _ in range(150):
            at, d = r.uniform(0, secs), r.uniform(0.004, 0.03)
            k = int(SR * 0.12)
            put(x, band(r.normal(size=k), 1800, 9000) * np.exp(-np.arange(k) / SR / d), at, r.uniform(0.2, 1.0))
        return loop(x, 0.8)
    return wide(one, (16210, 16211))


def snore87(secs=4.4):
    """Something small and round is asleep in a tree: in with a rattle, out with a whistle."""
    r = np.random.default_rng(16220)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for a in (0.05, 2.25):
        e = np.clip((t - a) / 0.25, 0, 1) * np.clip((a + 1.05 - t) / 0.25, 0, 1)
        f = 62 + 14 * np.clip((t - a) / 1.0, 0, 1)
        p = np.cumsum(f) / SR
        g = np.exp(-((p % 1.0) * 5.0))
        x += band(r.normal(size=n), 180, 1500) * g * e * 2.6 + band(g * e, 60, 700) * 1.1
        o = np.clip((t - a - 1.15) / 0.12, 0, 1) * np.clip((a + 1.95 - t) / 0.45, 0, 1)
        h = np.cumsum(1050 - 380 * np.clip((t - a - 1.15) / 0.8, 0, 1)) / SR
        x += (np.sin(2 * PI * h) * 0.20 + band(r.normal(size=n), 700, 2600) * 0.35) * o
    return room(x, 1.2, 4200, 0.18, 16221)[:n]


def blink87(secs=1.2):
    """An eye opens that should not: one wet tick, and a note that slides up."""
    r = np.random.default_rng(16230)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 420 + 330 * np.clip((t - 0.05) / 0.16, 0, 1) ** 0.6
    x = np.sin(2 * PI * np.cumsum(f) / SR) * np.clip((t - 0.03) / 0.02, 0, 1) * np.exp(-np.clip(t - 0.05, 0, None) * 5.5) * 0.45
    x += np.sin(2 * PI * np.cumsum(f * 1.498) / SR) * np.clip((t - 0.03) / 0.02, 0, 1) * np.exp(-np.clip(t - 0.05, 0, None) * 7) * 0.20
    put(x, _drop(16231, 1500, 0.2), 0.02, 0.35)
    return room(x, 1.8, 5000, 0.35, 16232)[:n]


def crack87(secs=2.6):
    """Something heavy lands on a branch: the wood cracks, bends, complains; leaves come down."""
    r = np.random.default_rng(16240)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n + SR)
    put(x, _press85(_wood(r, 1.0, 0.75, 0.35), 0.75), 0.03, 0.95)
    for i in range(16):
        put(x, _wood(r, r.uniform(0.3, 1.0), r.uniform(0.9, 1.7), 0.12), 0.035 + r.exponential(0.07), 0.42)
    put(x, _thud(r, 1.0, 0.5), 0.03, 0.9)
    put(x, _creak(r, 1.3, 120), 0.28, 0.75)
    x = x[:n] + _leaves_(r, n, 1800, 9000) * np.clip(t / 0.05, 0, 1) * np.exp(-t * 1.5) * 1.3
    return room(x, 1.3, 5200, 0.20, 16241)[:n]


def land87(secs=2.2):
    """It meets the ground: fur, a lot of it, and dry leaves."""
    r = np.random.default_rng(16250)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n + SR)
    put(x, _thud(r, 1.0, 0.7), 0.02, 1.6)
    put(x, _thud(r, 0.7, 0.4), 0.27, 0.6)
    x = x[:n] + band(r.normal(size=n), 60, 380) * np.exp(-np.clip(t - 0.02, 0, None) * 12) * (t > 0.02) * 3.0
    x += _leaves_(r, n, 1600, 8000) * (t > 0.03) * np.exp(-np.clip(t - 0.03, 0, None) * 2.6) * 1.6
    return room(x, 0.8, 4200, 0.16, 16251)[:n]


def poke87(secs=1.9):
    """Four prongs from below, and the fork keeps shaking: ting, dooong."""
    r = np.random.default_rng(16260)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n + SR)
    put(x, _fork87(16261, 0.9, 1.0, 1.6), 0.02, 0.55)
    put(x, _squash(r, 0.12, 1.0), 0.02, 0.7)
    f = 96 + 60 * np.exp(-t * 6)
    p = np.cumsum(f) / SR
    y = np.sign(np.sin(2 * PI * p)) * 0.5 + np.sin(2 * PI * p)
    x = x[:n] + band(y, 80, 2600) * np.clip((t - 0.03) / 0.01, 0, 1) * np.exp(-np.clip(t - 0.03, 0, None) * 3.4) * 0.40
    return room(x, 0.7, 5200, 0.14, 16262)[:n]


def fall87(secs=1.3):
    """Something big comes down fast."""
    r = np.random.default_rng(16270)
    n = int(SR * secs)
    t = np.arange(n) / SR
    k = np.clip(t / 0.9, 0, 1)
    x = band(r.normal(size=n), 160, 900) * k ** 2 * 1.5 + band(r.normal(size=n), 900, 3800) * k ** 3 * 0.9
    e = np.clip((1.05 - t) / 0.12, 0, 1)
    p = np.cumsum(620 - 330 * k) / SR
    return room((x + np.sin(2 * PI * p) * 0.20 * k) * e, 0.6, 5200, 0.12, 16271)[:n]


def rain87(secs=2.0):
    """Eyes open everywhere, and then they all let go."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = np.zeros(n + SR)
        for i in range(22):
            put(x, _drop(16281 + i, r.uniform(1100, 2300), 0.2), 0.05 + 0.028 * i, 0.22)
        for i, a in enumerate((0.42, 0.50, 0.56, 0.62, 0.88)):
            put(x, _wood(r, 0.8, r.uniform(0.7, 1.3), 0.25), a, 0.55)
            m = int(SR * 1.1)
            v = np.arange(m) / SR
            put(x, band(r.normal(size=m), 200, 2600) * np.clip(v / 0.9, 0, 1) ** 2 * np.clip((1.05 - v) / 0.1, 0, 1), a, 1.0)
        return np.tanh(x[:n] * 1.2) * np.clip((secs - t) / 0.12, 0, 1)
    return wide(one, (16310, 16311))


def climb87(secs=2.6):
    """Claws let go of bark and take hold again a little lower."""
    r = np.random.default_rng(16320)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    at = 0.05
    i = 0
    while at < secs - 0.35:
        k = int(SR * 0.22)
        v = np.arange(k) / SR
        put(x, band(r.normal(size=k), 900, 5200) * np.clip(v / 0.02, 0, 1) * np.exp(-v * 13) * (0.5 + 0.5 * np.sign(np.sin(2 * PI * 62 * v))), at, 1.1)
        put(x, _wood(r, 0.8, r.uniform(0.6, 0.9), 0.14), at + 0.20, 0.45)
        at += 0.30 + 0.03 * (i % 2)
        i += 1
    return room(x[:n], 0.7, 5000, 0.14, 16321)[:n]


def hop87(secs=1.2):
    """Two soft feet, then it sits."""
    r = np.random.default_rng(16330)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for at, g in ((0.03, 0.6), (0.50, 1.0)):
        put(x, _thud(r, g, 0.3), at, 1.1)
        k = int(SR * 0.3)
        v = np.arange(k) / SR
        put(x, _leaves_(r, k, 1600, 8000) * np.exp(-v * 11), at, 1.3 * g)
    return room(x[:n], 0.6, 4600, 0.12, 16331)[:n]


def cute87(secs=3.2):
    """The noise a heart makes: a music box, all the way up."""
    n = int(SR * secs)
    x = np.zeros(n + 3 * SR)
    for i, k in enumerate((79, 83, 86, 91, 95, 98)):
        put(x, _shard86(k, 1.6, 0.9, 16340 + i), 0.02 + 0.095 * i, 0.42)
    t = np.arange(n) / SR
    c = sum(np.sin(2 * PI * 440 * 2 ** ((k - 69) / 12) * d * t + k) for k in (67, 71, 74, 79) for d in (0.997, 1.003)) * 0.045
    x = x[:n] + c * np.clip(t / 0.7, 0, 1) * np.clip((secs - 0.1 - t) / 1.2, 0, 1)
    return room(x, 1.8, 6500, 0.35, 16350)[:n]


def snap87(secs=1.0):
    """Two round pupils become two lines."""
    r = np.random.default_rng(16360)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    put(x, modes([(2900, 0.8, 18), (4310, 0.6, 24), (6120, 0.4, 30)], 0.6, 1.0, 0.5, 16361), 0.03, 0.45)
    x += band(r.normal(size=n), 2600, 9000) * np.clip(t / 0.03, 0, 1) * np.exp(-t * 26) * 0.9
    return room(x, 1.2, 7000, 0.3, 16362)[:n]


def grin87(secs=2.3):
    """A smile gets wider, and wider, and there is still more of it."""
    r = np.random.default_rng(16370)
    n = int(SR * secs)
    t = np.arange(n) / SR
    k = np.clip(t / (secs - 0.3), 0, 1)
    x = np.zeros(n + SR)
    at = 0.05
    while at < secs - 0.35:                                     # tooth after tooth
        put(x, _claw83_(r, 0.5 + 0.5 * at / secs), at, 0.55)
        at += 0.17 - 0.09 * at / secs
    x = x[:n]
    f = 70 + 95 * k ** 1.5                                      # skin that is stretched like a balloon
    p = np.cumsum(f) / SR
    x += band((p % 1.0 - 0.5) * 2, 300, 2400) * (0.10 + 0.34 * k) * np.clip((secs - 0.05 - t) / 0.12, 0, 1)
    for m in (43, 44, 49, 50, 55, 56):
        w = 440 * 2 ** ((m + 7 * k ** 2 - 69) / 12)
        q = np.cumsum(w) / SR
        x += sum(np.sin(2 * PI * q * h + m) / h for h in (1, 2, 3)) * 0.05 * k ** 1.3 * np.clip((secs - 0.05 - t) / 0.12, 0, 1)
    return room(np.tanh(1.3 * x), 0.7, 5200, 0.12, 16371)[:n]


def _claw83_(r, g):
    return modes([(1900 * r.uniform(0.9, 1.15), 1.0, 60), (3300 * r.uniform(0.9, 1.1), 0.6, 80), (820, 0.5, 55)], 0.14, g, 0.6, int(r.integers(1 << 30)))


def proud87(secs=2.4):
    """It is very pleased with itself: a breath through the nose, a paw on the chest, and two bars for a very small brass band."""
    r = np.random.default_rng(16380)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n + 2 * SR)
    x[:n] += band(r.normal(size=n), 500, 2600) * np.clip(t / 0.10, 0, 1) * np.clip((0.55 - t) / 0.3, 0, 1) * 0.55
    put(x, _thud(r, 0.6, 0.25), 0.52, 0.9)
    for i, (at, k, d) in enumerate(((0.75, 67, 0.16), (0.93, 67, 0.10), (1.05, 71, 0.16), (1.25, 74, 0.75))):
        m = int(SR * (d + 0.25))
        v = np.arange(m) / SR
        f = 440 * 2 ** ((k - 69) / 12)
        e = np.clip(v / 0.025, 0, 1) * np.clip((d + 0.12 - v) / 0.10, 0, 1)
        y = sum(np.sin(2 * PI * f * h * v + 0.02 * np.sin(2 * PI * 5.5 * v)) * np.exp(-h * (0.55 - 0.18 * e)) for h in range(1, 10))
        put(x, y * e, at, 0.30)
    return room(x[:n], 0.7, 4800, 0.16, 16381)[:n]


def growl87(secs=1.6):
    """The most dangerous growl it has got. It is not very big."""
    r = np.random.default_rng(16390)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 205 + 60 * np.sin(PI * np.clip(t / 1.2, 0, 1)) + 6 * np.sin(2 * PI * 7 * t)
    p = np.cumsum(f) / SR
    y = sum(np.sin(2 * PI * p * h) / h ** 0.8 for h in range(1, 14))
    rr = 0.45 + 0.55 * np.clip(np.sin(2 * PI * np.cumsum(27 + 3 * np.sin(2 * PI * 1.3 * t)) / SR), 0, 1)
    e = np.clip(t / 0.05, 0, 1) * np.clip((1.12 - t) / 0.25, 0, 1)
    y = band(y, 420, 3400) * 0.8 + band(y, 1100, 1900) * 0.9
    x = (y * rr * 0.30 + band(r.normal(size=n), 900, 3800) * rr * 0.55) * e
    k = np.clip(t - 1.12, 0, None)                              # and a squeak at the end
    x += np.sin(2 * PI * np.cumsum(780 + 900 * k) / SR) * (t > 1.12) * np.exp(-k * 22) * 0.35
    return room(x, 0.6, 5600, 0.12, 16391)[:n]


def can87(secs=1.6):
    """A fork goes round in a tin of beans."""
    r = np.random.default_rng(16400)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for at, g in ((0.03, 1.0), (0.30, 0.5), (0.62, 0.8), (0.95, 0.5)):
        put(x, modes([(1240, 1.0, 28), (2210, 0.7, 36), (3680, 0.4, 44), (610, 0.5, 30)], 0.3, g, 0.3, int(at * 100) + 16401), at, 0.5)
        put(x, _squash(r, 0.16, 0.6), at + 0.05, 0.35)
    return room(x[:n], 0.5, 5600, 0.10, 16405)[:n]


def table87(secs=9.0):
    """Dinner. Nobody says anything. A clock, the lamp, a fork on a plate. Loop."""
    def one(r):
        n = int(SR * (secs + 0.8))
        t = np.arange(n) / SR
        x = band(r.normal(size=n), 70, 300) * 0.35 + 0.05 * np.sin(2 * PI * 120 * t)
        for i in range(int(secs)):
            put(x, _wood(np.random.default_rng(16410 + i % 2), 0.7, 1.5 - 0.3 * (i % 2), 0.08), 0.4 + i, 0.20)
        return loop(x, 0.8)
    return wide(one, (16420, 16421))


def ceil87(secs=2.0):
    """Upstairs something heavy puts down one foot."""
    r = np.random.default_rng(16430)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _thud(r, 1.0, 0.5), 0.03, 1.3)
    put(x, _creak(r, 1.0, 150), 0.16, 0.9)
    put(x, _wood(r, 0.8, 0.6, 0.2), 0.04, 0.5)
    return room(x[:n], 0.8, 1900, 0.20, 16431)[:n]


BEARSET = dict(gum87=(gum87, 0.62), low87=(low87, 0.62), bush87=(bush87, 0.5), ting87=(ting87, 0.6), forks87=(forks87, 0.6), tuck87=(tuck87, 0.6), smear87=(smear87, 0.6), click87=(click87, 0.6), sizzle87=(sizzle87, 0.5), snore87=(snore87, 0.6),
               blink87=(blink87, 0.6), crack87=(crack87, 0.85), land87=(land87, 0.85), poke87=(poke87, 0.75), fall87=(fall87, 0.7), rain87=(rain87, 0.8), climb87=(climb87, 0.6), hop87=(hop87, 0.7), cute87=(cute87, 0.6), snap87=(snap87, 0.6),
               grin87=(grin87, 0.8), proud87=(proud87, 0.6), growl87=(growl87, 0.7), can87=(can87, 0.55), table87=(table87, 0.5), ceil87=(ceil87, 0.7))


# ---------------------------------------------------------------- EP88: two dogs
S88 = 0.22
# (eighth, length, midi, force): six to the bar, twelve bars; a musical box for somebody who is going to sleep
TUNE88 = [(0, 2, 77, .8), (2, 1, 76, .5), (3, 3, 72, .7), (6, 2, 74, .8), (8, 1, 72, .5), (9, 3, 69, .7), (12, 1, 70, .7), (13, 1, 72, .5), (14, 1, 74, .6), (15, 2, 77, .8), (17, 1, 74, .5), (18, 5, 72, .7),
          (24, 2, 77, .8), (26, 1, 79, .5), (27, 3, 81, .8), (30, 2, 79, .7), (32, 1, 77, .5), (33, 3, 74, .7), (36, 1, 72, .7), (37, 1, 74, .5), (38, 1, 76, .6), (39, 2, 79, .8), (41, 1, 76, .5), (42, 5, 77, .8),
          (48, 2, 82, .8), (50, 1, 81, .5), (51, 3, 79, .7), (54, 2, 81, .8), (56, 1, 79, .5), (57, 3, 77, .7), (60, 1, 74, .7), (61, 1, 77, .5), (62, 1, 81, .6), (63, 2, 79, .8), (65, 1, 74, .5), (66, 5, 72, .7)]
BASS88 = [(53, 60, 65), (50, 57, 65), (46, 58, 62), (53, 60, 65), (53, 60, 69), (55, 58, 62), (48, 58, 64), (53, 60, 65), (46, 58, 65), (53, 60, 69), (55, 58, 65), (48, 58, 64)]


def _comb88(midi, force, seed, secs=1.7):
    """One tooth of the comb of a musical box."""
    f = 440 * 2 ** ((midi - 69) / 12)
    r = np.random.default_rng(seed)
    q = r.uniform(0.998, 1.002)
    return modes([(f * q, 1.0, 2.6), (f * 2.0 * q, 0.28, 4.4), (f * 6.27, 0.24, 15), (f * 3.01, 0.12, 9)], secs, force, 0.10, seed)


def box88(secs=15.9):
    """Twelve bars of 1.32 s from 0.02."""
    n = int(SR * secs)
    x = np.zeros(n + 6 * SR)
    r = np.random.default_rng(16500)
    for i, (a, d, k, g) in enumerate(TUNE88):
        put(x, _comb88(k + 12, g, 16501 + i), 0.02 + a * S88 + r.uniform(0, 0.008), 0.6)
    for i, b in enumerate(BASS88):
        for h, k, g in ((0, b[0], 0.9), (2, b[1], 0.4), (3, b[2], 0.45), (5, b[1], 0.35)):
            put(x, _comb88(k + 12, g, 16560 + 6 * i + h), 0.02 + (6 * i + h) * S88 + r.uniform(0, 0.010), 0.42)
    return room(np.tanh(0.9 * x[:n]), 0.9, 7000, 0.18, 16640)[:n]


def low88(secs=33.2):
    """The same roll when somebody else turns the handle: minor, very slow (bars of 2.772 s), and something bowed underneath."""
    n = int(SR * secs)
    x = np.zeros(n + 6 * SR)
    q = S88 * 2.1
    flat = {69: 68, 81: 80, 76: 75, 74: 73}
    for i, (a, d, k, g) in enumerate(TUNE88):
        y = _comb88(flat.get(k, k), g, 16650 + i, 2.8)
        put(x, _bend(np.concatenate([y, np.zeros(400)]), len(y), 1.0, 0.985), 0.02 + a * q, 0.55)
    for i in range(12):
        m = int(SR * 3.1)
        t = np.arange(m) / SR
        f = 440 * 2 ** ((BASS88[i][0] - 24 - 69) / 12)
        y = sum(np.sin(2 * PI * f * h * t + h) / h ** 1.25 for h in range(1, 11)) * (0.82 + 0.18 * np.sin(2 * PI * 3.7 * t))
        put(x, y * np.minimum(1, t / 0.9) * np.clip((3.05 - t) / 0.7, 0, 1), 0.02 + i * 6 * q, 0.060)
    return room(np.tanh(1.0 * x[:n]), 3.4, 2800, 0.5, 16720)[:n]


def room88(secs=14.0):
    """A bedroom at night: the house breathes, a clock somewhere, wind at the window. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        x = band(r.normal(size=n), 60, 260) * 0.8 * _gust(r, n, 0.5) + band(r.normal(size=n), 700, 2600) * 0.10 * _gust(r, n, 0.2) ** 2
        x += 0.10 * np.sin(2 * PI * 100 * t) + 0.04 * np.sin(2 * PI * 200 * t + 1)
        for k in range(int(secs)):
            put(x, modes([(1450, 1.0, 95), (2700, 0.6, 130), (610, 0.6, 60)], 0.08, 1.0, 0.3, 16740 + k % 2), 0.4 + k, 0.10)
        return loop(x, 1.0)
    return wide(one, (16750, 16751))


def breath88(secs=6.6139):
    """Something very big breathes under the bed: in 1.65 s, out 1.65 s, twice. Loop, no seam."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        w = np.sin(1.9 * t)
        up = np.clip(np.cos(1.9 * t), 0, 1) ** 0.8               # the bed goes up: in
        dn = np.clip(-np.cos(1.9 * t), 0, 1) ** 0.8
        x = band(r.normal(size=n), 220, 900) * up * 0.75 + band(r.normal(size=n), 110, 520) * dn * 1.5 + band(r.normal(size=n), 900, 2600) * dn * 0.20
        p = np.cumsum(41 + 5 * w) / SR
        x += band(np.exp(-((p % 1.0) * 6.0)) * dn, 50, 420) * 0.7
        return x
    return wide(one, (16760, 16761))


def _lick88(r, secs, lo, hi, force=1.0):
    """A wet tongue: a soft slap, then a smear that opens."""
    n = int(SR * secs)
    v = np.arange(n) / n
    x = np.zeros(n)
    for a, b, g in ((lo, lo * 2.2, 1.6), (lo * 2.2, hi, 1.0), (hi, hi * 2.4, 0.45)):
        k = np.interp(np.arange(n), np.linspace(0, n, 26), r.uniform(0.2, 1.0, 26))
        x += g * band(r.normal(size=n), a, b) * k * np.sin(PI * v) ** 0.8 * (0.5 + 0.5 * v if a > lo else 1.0)
    for _ in range(int(34 * secs)):                             # small bubbles
        put(x, _drop(int(r.integers(1 << 30)), r.uniform(500, 1500), 0.6), r.uniform(0.04, 0.9) * secs, r.uniform(0.15, 0.7) * force)
    put(x, modes([(130, 1.0, 26), (290, 0.6, 38)], 0.25, 1.0, 0.2, int(r.integers(1 << 30))), 0.0, 1.3)
    put(x, band(r.normal(size=int(SR * 0.03)), 700, 3600) * np.linspace(1, 0, int(SR * 0.03)), secs * 0.93, 1.6)
    return x * force


def lick88(secs=1.8):
    r = np.random.default_rng(16780)
    x = np.zeros(int(SR * secs))
    put(x, _lick88(r, 1.15, 170, 1300), 0.05)
    return inside(x, 0.35, 4200, 0.22, 16781)


def lickb88(secs=2.0):
    """The second time it takes longer."""
    r = np.random.default_rng(16790)
    x = np.zeros(int(SR * secs))
    put(x, _lick88(r, 1.40, 150, 1050), 0.05)
    return inside(x, 0.35, 4200, 0.22, 16791)


def lap88(secs=1.2):
    """Biscuit's tongue: small and quick."""
    r = np.random.default_rng(16800)
    x = np.zeros(int(SR * secs))
    for a in (0.05, 0.34, 0.62):
        put(x, _lick88(r, 0.20, 420, 2300, 0.8), a)
    return inside(x, 0.35, 5200, 0.2, 16801)


def pant88(secs=2.4):
    """A small dog that is happy. Loop."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        a = np.clip(np.sin(2 * PI * 5 * t), 0, 1) ** 1.2
        b = np.clip(-np.sin(2 * PI * 5 * t), 0, 1) ** 1.2
        return band(r.normal(size=n), 1300, 4200) * a + band(r.normal(size=n), 700, 2300) * b * 1.2
    return wide(one, (16810, 16811))


def wag88(secs=2.3077):
    """The small tail on a quilt, six times. Loop."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n + SR)
        for k in range(12):
            put(x, modes([(140, 1.0, 34), (310, 0.4, 50)], 0.16, 1.0, 0.0, 16820 + k) + band(np.random.default_rng(16840 + k).normal(size=int(SR * 0.16)), 250, 1500) * np.exp(-np.arange(int(SR * 0.16)) / SR * 40) * 3, (k + 0.5) / 5.2, 1.0 if k % 2 else 0.7)
        x[: SR] += x[n: n + SR]
        return x[:n]
    return wide(one, (16830, 16831))


def wagb88(secs=2.3077):
    """The other tail, on the floor boards, in exactly the same time. Loop."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n + SR)
        for k in range(12):
            m = int(SR * 0.5)
            v = np.arange(m) / SR
            y = modes([(47, 1.0, 11), (74, 0.9, 15), (128, 0.6, 22), (236, 0.25, 34)], 0.5, 1.0, 0.0, 16860 + k) + band(np.random.default_rng(16880 + k).normal(size=m), 160, 900) * np.exp(-v * 20) * 2.6
            put(x, y, (k + 0.5) / 5.2, 1.0 if k % 2 else 0.75)
        x[: SR] += x[n: n + SR]
        return x[:n]
    return room(wide(one, (16870, 16871)).mean(1), 0.6, 1800, 0.10, 16875)[: int(SR * secs)]


def _bob88(r, force=1.0):
    """A rubber ball on boards."""
    return modes([(196, 1.0, 30), (392, 0.5, 44), (905, 0.35, 70), (74, 0.7, 24)], 0.35, force, 0.5, int(r.integers(1 << 30)))


def _rolls88(r, secs, lo=90, hi=620):
    """It rolls over the joints of the floor."""
    n = int(SR * secs)
    v = np.arange(n) / n
    x = band(r.normal(size=n), lo, hi) * 1.1 + band(r.normal(size=n), hi, hi * 4) * 0.12
    at, d = 0.02, 0.07
    while at < secs - 0.1:
        put(x, modes([(210, 1.0, 46), (480, 0.5, 60)], 0.10, 1.0, 0.25, int(r.integers(1 << 30))), at, r.uniform(0.4, 0.9))
        at += d
        d *= 1.09
    return x * np.interp(v, (0, 0.05, 1), (0.6, 1.0, 0.0))


def ball88(secs=3.2):
    """Dropped (first hit at 0.10), three bounces, away under the bed."""
    r = np.random.default_rng(16900)
    x = np.zeros(int(SR * secs))
    for a, g in ((0.10, 1.0), (0.378, 0.62), (0.534, 0.40), (0.612, 0.25)):
        put(x, _bob88(r, g), a, 1.4)
    put(x, _rolls88(r, 2.3), 0.62, 0.55)
    return inside(x, 0.35, 4200, 0.2, 16901)


def back88(secs=2.3):
    """It comes back out: slower, wet; at 1.75 it lies still and lets go of a drop."""
    r = np.random.default_rng(16910)
    x = np.zeros(int(SR * secs))
    put(x, _rolls88(r, 1.75, 80, 480), 0.02, 0.55)
    n = int(SR * 1.7)
    put(x, _slosh(n, r, 380, 1500, 9) * np.linspace(1, 0.3, n), 0.02, 0.8)
    for a in (0.25, 0.62, 0.98, 1.30, 1.60, 1.84, 2.02):
        put(x, _drop(16912 + int(a * 100), r.uniform(420, 900), 1.0), a, r.uniform(0.5, 1.0))
    return inside(x, 0.35, 4200, 0.2, 16911)


def wet88(secs=1.4):
    """Spit: it stretches, it drips."""
    r = np.random.default_rng(16920)
    n = int(SR * secs)
    x = np.zeros(n)
    m = int(SR * 0.5)
    v = np.arange(m) / m
    put(x, (band(r.normal(size=m), 320, 1500) * 2 + band(r.normal(size=m), 1500, 5000) * 0.5) * (0.4 + 0.6 * np.sin(2 * PI * 23 * v) ** 2) * np.sin(PI * v) ** 0.7, 0.03, 0.8)
    for a, f, g in ((0.10, 460, 1.0), (0.52, 640, 1.3), (0.95, 520, 0.9)):
        put(x, _drop(16922 + int(a * 100), f, 1.0), a, g * 1.6)
    return inside(x, 0.4, 4600, 0.25, 16921)


def throw88(secs=0.9):
    """Pyjamas and a good arm. The ball leaves at 0.28."""
    r = np.random.default_rng(16930)
    n = int(SR * secs)
    v = np.arange(n) / SR
    x = band(r.normal(size=n), 300, 1500) * np.exp(-((v - 0.24) / 0.10) ** 2) * 2.4 + band(r.normal(size=n), 1200, 4800) * np.exp(-((v - 0.34) / 0.07) ** 2) * 1.0
    return inside(x, 0.35, 4600, 0.2, 16931)


def halls88(secs=2.4):
    """The ball in the long hall: hits at 0.60 and 1.19, then it rolls and stops at 1.6."""
    r = np.random.default_rng(16940)
    x = np.zeros(int(SR * secs))
    for a, g in ((0.60, 1.0), (1.19, 0.55), (1.38, 0.28)):
        put(x, _bob88(r, g), a, 1.4)
    put(x, _rolls88(r, 0.55), 1.22, 0.4)
    return room(x, 0.9, 3600, 0.35, 16941)[: int(SR * secs)]


def rush88(secs=3.0):
    """0.05: the floor hears it first. From 0.70 it runs: four big feet, claws, the pictures on the wall, wind; 1.75 over us; gone by 2.6."""
    r = np.random.default_rng(16950)
    n = int(SR * secs)
    t = np.arange(n) / SR
    near = np.interp(t, (0, 0.05, 0.70, 1.70, 2.0, 2.7, secs), (0, 0.12, 0.30, 1.0, 0.75, 0.10, 0))
    x = band(r.normal(size=n), 32, 120) * 2.6 * near + band(r.normal(size=n), 160, 900) * 0.9 * near ** 2
    at = 0.72
    k = 0
    while at < 2.35:
        g = float(np.interp(at, (0.7, 1.7, 2.4), (0.45, 1.0, 0.35)))
        put(x, modes([(44, 1.2, 9), (71, 1.0, 13), (118, 0.7, 20), (240, 0.3, 34)], 0.5, 1.0, 0.0, 16960 + k), at, 2.0 * g)
        for j in range(3):
            put(x, _claw83_(r, 0.5), at + 0.015 * j + r.uniform(0, 0.01), g)
        at += (0.105, 0.105, 0.075, 0.115)[k % 4]
        k += 1
    for i in range(10):                                         # the frames knock against the wall
        a = 0.95 + 0.085 * i
        for j in range(3):
            put(x, _wood(r, 0.8 * 0.6 ** j, r.uniform(1.4, 2.1)) + 0.30 * modes([(3100 * r.uniform(0.9, 1.1), 1.0, 30), (5200, 0.4, 44)], 0.3, 1.0, 0.0, int(r.integers(1 << 30))), a + 0.09 * j + r.uniform(0, 0.02), float(np.interp(a, (0.9, 1.7), (0.4, 0.9))))
    return np.tanh(1.2 * room(x, 0.8, 3000, 0.25, 16951)[:n])


def bang88(secs=2.4):
    """An iron bed that was two hands off the floor comes down: at 0.05, again at 0.34, 0.43; springs, a glass of water, the lamp."""
    r = np.random.default_rng(16980)
    x = np.zeros(int(SR * secs))
    for a, g in ((0.05, 1.0), (0.34, 0.40), (0.43, 0.22)):
        for d in (0.0, 0.006, 0.013, 0.021):
            put(x, _iron(r, 0.7, 0.9, r.uniform(0.62, 0.90)), a + d, g)
            put(x, _wood(r, 1.0, r.uniform(0.6, 0.8)), a + d, g)
        put(x, modes([(39, 1.4, 7), (63, 1.1, 10), (102, 0.7, 16)], 0.9, 1.0, 0.0, 16982), a, 2.4 * g)
        m = int(SR * 0.4)
        put(x, band(r.normal(size=m), 200, 2600) * np.exp(-np.arange(m) / SR * 16), a, 1.6 * g)
    for i in range(9):                                          # the springs
        f = r.uniform(230, 620)
        m = int(SR * 0.7)
        t = np.arange(m) / SR
        put(x, np.sin(2 * PI * f * t + 5 * np.sin(2 * PI * (9 + i) * t) * np.exp(-t * 5)) * np.exp(-t * 6), 0.07 + 0.045 * i, 0.16)
    for i in range(7):                                          # brass and glass
        put(x, _coin(r, 0.5, 2.0), 0.09 + 0.055 * i + r.uniform(0, 0.02), 0.20 * 0.82 ** i)
    return np.tanh(1.15 * inside(x, 0.6, 3800, 0.3, 16981))


def bolt88(secs=1.0):
    """A small brass bolt: it slides from 0.02 and is home at 0.24."""
    r = np.random.default_rng(17000)
    n = int(SR * 0.22)
    v = np.arange(n) / n
    x = np.zeros(int(SR * secs))
    put(x, band(r.normal(size=n), 1200, 5200) * (0.5 + 0.5 * np.abs(np.sin(2 * PI * 7 * v))) * np.sin(PI * v) ** 0.5, 0.02, 0.8)
    put(x, _iron(r, 0.8, 0.5, 2.3), 0.24), put(x, _wood(r, 0.9, 1.0), 0.24)
    return inside(x, 0.4, 5000, 0.25, 17001)


def _cry88(secs, f0, f1, f2, seed, breathy=0.25):
    """A dog that is sad through its nose: up, held, down."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    v = np.arange(n) / n
    f = np.interp(v, (0, 0.18, 0.55, 1.0), (f0, f1, f1 * 0.97, f2)) * (1 + 0.012 * np.sin(2 * PI * 6.2 * v * secs) + 0.006 * np.interp(v, np.linspace(0, 1, 20), r.uniform(-1, 1, 20)))
    p = np.cumsum(f) / SR
    x = sum(np.sin(2 * PI * p * h) * g for h, g in ((1, 1.0), (2, 0.42), (3, 0.20), (4, 0.10), (5, 0.05)))
    e = np.clip(v / 0.10, 0, 1) ** 1.3 * np.clip((1 - v) / 0.35, 0, 1) ** 1.2
    return (x + breathy * band(r.normal(size=n), f1 * 1.2, f1 * 3.2)) * e


def whine88(secs=3.4):
    """Biscuit at the door: at 0.05 and at 1.65."""
    x = np.zeros(int(SR * secs))
    put(x, _cry88(1.15, 560, 860, 520, 17010), 0.05), put(x, _cry88(1.35, 600, 930, 470, 17011), 1.65, 0.9)
    return inside(x, 0.5, 4200, 0.28, 17012)


def whineb88(secs=3.0):
    """And something cries back: the same tune, three octaves of dog further down."""
    x = np.zeros(int(SR * secs))
    y = _cry88(2.2, 98, 158, 78, 17020, 0.5)
    put(x, y, 0.05)
    put(x, 0.5 * _cry88(2.2, 49, 79, 39, 17021, 0.2), 0.05)
    x = 0.75 * lfilter([0.10], [1, -0.90], x) * 3 + 0.4 * x
    return room(x, 1.1, 1400, 0.4, 17022)[: int(SR * secs)]


def sniff88(secs=1.5):
    """A very big nose at a very small gap."""
    r = np.random.default_rng(17030)
    n = int(SR * secs)
    x = np.zeros(n)
    for a, d, g in ((0.05, 0.22, 0.8), (0.36, 0.22, 0.9), (0.70, 0.50, 1.2)):
        m = int(SR * d)
        v = np.arange(m) / m
        put(x, (band(r.normal(size=m), 260, 1300) * 1.5 + band(r.normal(size=m), 1300, 3800) * 0.5 * v) * np.sin(PI * v ** 0.7) * (0.75 + 0.25 * np.sin(2 * PI * 34 * v * d)), a, g)
    return room(x, 0.6, 2600, 0.2, 17031)[:n]


def splat88(secs=0.9):
    """A wet paw is put on a sheet of paper."""
    r = np.random.default_rng(17040)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.30)
    v = np.arange(n) / SR
    put(x, band(r.normal(size=n), 260, 2400) * np.exp(-v * 22) * 2.4, 0.05)
    put(x, modes([(82, 1.2, 18), (150, 0.8, 26)], 0.4, 1.0, 0.0, 17041), 0.05, 1.6)
    put(x, _flap(r, 0.35, 0.2), 0.07)
    for a in (0.16, 0.24, 0.41):
        put(x, _drop(17042 + int(a * 100), 700, 1.0), a, 0.7)
    return inside(x, 0.35, 4600, 0.2, 17043)


def tub88(secs=1.8):
    """An enamel tub that has been licked clean gets one more lick."""
    r = np.random.default_rng(17050)
    x = np.zeros(int(SR * secs))
    for a, g in ((0.05, 0.6), (0.42, 0.4), (0.95, 0.5)):
        put(x, _iron(r, 0.6, 1.0, 1.7), a, g)
        put(x, _lick88(r, 0.24, 420, 2300, 0.5), a + 0.03, g)
    return inside(x, 0.5, 4800, 0.25, 17051)


def _grr88(secs, f0, rate, lo, hi, seed):
    """A growl without beginning or end."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    w = 2 * PI / secs
    f = f0 * (1 + 0.06 * np.sin(2 * w * t) + 0.03 * np.sin(5 * w * t + 1))
    p = np.cumsum(f) / SR
    p *= np.round(p[-1]) / p[-1]
    y = sum(np.sin(2 * PI * p * h + h * h) / h ** 0.75 for h in range(1, 16))
    q = np.cumsum(rate * (1 + 0.10 * np.sin(3 * w * t))) / SR
    q *= np.round(q[-1]) / q[-1]
    g = 0.35 + 0.65 * np.clip(np.sin(2 * PI * q), 0, 1) ** 0.7
    return (band(y, lo, hi) * 0.5 + band(r.normal(size=n), lo * 1.3, hi * 1.2) * 0.55) * g * (0.85 + 0.15 * np.sin(4 * w * t))


def growl88(secs=5.0):
    """Biscuit means it. Loop."""
    return room(_grr88(secs, 118, 25, 260, 2300, 17060), 0.6, 4200, 0.10, 17061)[: int(SR * secs)]


def growlb88(secs=6.0):
    """The other one means it, and the bed on its back rattles. Loop."""
    r = np.random.default_rng(17070)
    x = _grr88(secs, 41, 13.7, 55, 620, 17071) * 1.2
    n = int(SR * secs)
    y = np.zeros(n + SR)
    for k in range(int(13.7 * secs / 2)):
        put(y, _iron(r, 0.5, 0.25, r.uniform(1.5, 2.6)) * 0.5 + 0.4 * _wood(r, 0.6, 1.3, 0.25), k * 2 / 13.7 + r.uniform(0, 0.012), r.uniform(0.3, 1.0))
    y[:SR] += y[n:]
    return room(np.tanh(x) + 0.16 * y[:n], 0.6, 2600, 0.12, 17072)[:n]


def creak88(secs=4.2):
    """A closet door that nobody touches: it takes its time (0.05 to 3.8)."""
    r = np.random.default_rng(17080)
    x = np.zeros(int(SR * secs))
    put(x, _creak(r, 2.0, 210), 0.05, 0.9), put(x, _creak(r, 1.7, 260), 2.0, 0.8)
    put(x, _hinge(r, 3.4, 420, 560, 0.10), 0.2)
    return room(x, 0.7, 3400, 0.3, 17081)[: int(SR * secs)]


def latch88(secs=0.8):
    """Click (0.05), from the inside."""
    r = np.random.default_rng(17090)
    x = np.zeros(int(SR * secs))
    put(x, _iron(r, 0.5, 0.4, 2.6), 0.05), put(x, _wood(r, 0.8, 1.5), 0.05), put(x, _wood(r, 0.4, 1.9), 0.13)
    return inside(x, 0.3, 3000, 0.4, 17091)


def paws88(secs=0.7):
    """A small dog lands on a quilt: at 0.05."""
    r = np.random.default_rng(17100)
    x = np.zeros(int(SR * secs))
    for a in (0.05, 0.085, 0.12, 0.15):
        put(x, modes([(120, 1.0, 26), (260, 0.4, 40)], 0.25, 1.0, 0.0, 17101 + int(a * 1000)) + band(r.normal(size=int(SR * 0.25)), 200, 1300) * np.exp(-np.arange(int(SR * 0.25)) / SR * 30) * 1.6, a)
    return inside(x, 0.3, 3600, 0.2, 17102)


def yip88(secs=0.9):
    """Hm? says Biscuit."""
    x = np.zeros(int(SR * secs))
    put(x, _cry88(0.34, 420, 720, 960, 17110, 0.2), 0.05)
    return inside(x, 0.35, 4600, 0.22, 17111)


DOGSET = dict(box88=(box88, 0.62), low88=(low88, 0.62), room88=(room88, 0.5), breath88=(breath88, 0.6), lick88=(lick88, 0.7), lickb88=(lickb88, 0.7), lap88=(lap88, 0.6), pant88=(pant88, 0.5), wag88=(wag88, 0.6), wagb88=(wagb88, 0.75), ball88=(ball88, 0.7),
              back88=(back88, 0.6), wet88=(wet88, 0.6), throw88=(throw88, 0.6), halls88=(halls88, 0.7), rush88=(rush88, 0.92), bang88=(bang88, 0.95), bolt88=(bolt88, 0.6), whine88=(whine88, 0.6), whineb88=(whineb88, 0.75), sniff88=(sniff88, 0.7),
              splat88=(splat88, 0.7), tub88=(tub88, 0.55), growl88=(growl88, 0.6), growlb88=(growlb88, 0.8), creak88=(creak88, 0.6), latch88=(latch88, 0.6), paws88=(paws88, 0.6), yip88=(yip88, 0.6))


# ---------------------------------------------------------------- EP89: the visitor on the stairs
S89 = 0.245
# (eighth, length, midi, force): eight to the bar, eight bars; a small pump organ climbs the stairs, reads the sign, and goes home
TUNE89 = [(0, 1, 62, .6), (1, 1, 64, .6), (2, 1, 65, .7), (3, 1, 67, .7), (4, 3, 69, .9), (8, 1, 70, .7), (9, 1, 69, .6), (10, 1, 67, .6), (11, 1, 69, .6), (12, 3, 65, .8),
          (16, 1, 64, .6), (17, 1, 65, .6), (18, 1, 67, .7), (19, 1, 70, .7), (20, 2, 73, .9), (22, 2, 70, .7), (24, 6, 69, .8),
          (32, 1, 74, .7), (33, 1, 72, .6), (34, 1, 70, .6), (35, 1, 69, .6), (36, 3, 67, .8), (40, 1, 72, .7), (41, 1, 70, .6), (42, 1, 69, .6), (43, 1, 67, .6), (44, 3, 65, .8),
          (48, 1, 67, .6), (49, 1, 65, .6), (50, 1, 64, .6), (51, 1, 61, .6), (52, 2, 64, .8), (54, 2, 61, .7), (56, 6, 62, .9)]
BASS89 = [(38, 45, 41), (43, 38, 41), (45, 40, 43), (45, 49, 45), (43, 46, 50), (41, 45, 48), (45, 43, 40), (38, 45, 38)]


def _pump89(midi, secs, force, seed):
    """One note of a small organ with a leather lung: it breathes in, it leaks a little at the end."""
    y = _reed(midi, secs + 0.10, 1.0, 0.62, seed)
    v = np.arange(len(y)) / SR
    return y * force * np.clip(v / 0.030, 0, 1) * np.clip((secs + 0.09 - v) / 0.085, 0, 1) * (1 + 0.05 * np.sin(2 * PI * 5.1 * v))


def climb89(secs=15.74):
    """Eight bars of 1.96 s from 0.02: organ, a plucked double bass, and a clock."""
    n = int(SR * secs)
    x = np.zeros(n + 6 * SR)
    r = np.random.default_rng(17200)
    for i, (a, d, k, g) in enumerate(TUNE89):
        put(x, _pump89(k, d * S89 * 0.94, g, 17201 + i), 0.02 + a * S89 + r.uniform(0, 0.012), 0.085)
    for i, b in enumerate(BASS89):
        for h, k, g in ((0, b[0], 1.0), (3, b[1], 0.55), (4, b[2], 0.85), (6, b[1], 0.50)):
            put(x, _pizz78(k + 0, g, 17260 + 8 * i + h), 0.02 + (8 * i + h) * S89, 0.85)
        for h in range(4):
            put(x, modes([(1980 if h % 2 else 1610, 1.0, 70), (3300, 0.5, 95), (720, 0.5, 60)], 0.10, 1.0, 0.3, 17340 + h), 0.02 + (8 * i + 2 * h) * S89, 0.10 if h else 0.14)
    return room(np.tanh(0.9 * x[:n]), 0.8, 5200, 0.16, 17350)[:n]


def low89(secs=33.1):
    """The same stairs, much slower and lower (bars of 4.116 s); the clock keeps its own time."""
    n = int(SR * secs)
    x = np.zeros(n + 6 * SR)
    q = S89 * 2.1
    for i, (a, d, k, g) in enumerate(TUNE89):
        put(x, _pump89(k - 12, d * q * 0.96, g, 17360 + i) * 1.0, 0.02 + a * q, 0.075)
    for i, b in enumerate(BASS89):
        m = int(SR * 4.4)
        t = np.arange(m) / SR
        f = 440 * 2 ** ((b[0] - 12 - 69) / 12)
        y = sum(np.sin(2 * PI * f * h * t + h) / h ** 1.2 for h in range(1, 12)) * (0.8 + 0.2 * np.sin(2 * PI * 3.1 * t))
        put(x, y * np.minimum(1, t / 0.8) * np.clip((4.3 - t) / 0.6, 0, 1), 0.02 + i * 8 * q, 0.070)
        put(x, _pizz78(b[2], 0.6, 17420 + i), 0.02 + (8 * i + 4) * q, 0.6)
    return room(np.tanh(1.0 * x[:n]), 2.6, 2600, 0.42, 17430)[:n]


def stair89(secs=14.0):
    """A stairwell at night: the lamp hums, the street is far below, one cricket behind the pierced wall. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        x = band(r.normal(size=n), 50, 300) * 0.75 * _gust(r, n, 0.5) + band(r.normal(size=n), 500, 1800) * 0.07 * _gust(r, n, 0.3)
        x += 0.055 * np.sin(2 * PI * 100 * t) + 0.030 * np.sin(2 * PI * 300 * t + 1) + 0.010 * np.sin(2 * PI * 500 * t)
        x += 0.020 * _chirr(r, secs + 1.0, 4300, 21, 0.45)[:n]
        for _ in range(3):
            put(x, band(r.normal(size=int(SR * 2.2)), 90, 420) * np.hanning(int(SR * 2.2)), r.uniform(0.5, secs - 3), 0.7)
        return loop(x, 1.0)
    return wide(one, (17440, 17441))


def _step89(seed, force=1.0):
    """A very long leg puts a soft sole on a stone stair: heel, weight, toe."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * 0.75))
    put(x, modes([(86, 1.0, 17), (142, 0.8, 24), (268, 0.4, 40)], 0.5, 1.0, 0.1, seed + 1), 0.0, 1.0 * force)
    n = int(SR * 0.09)
    put(x, band(r.normal(size=n), 260, 1700) * np.exp(-np.arange(n) / SR * 40), 0.004, 3.2 * force)
    n = int(SR * 0.16)
    put(x, band(r.normal(size=n), 700, 2600) * np.hanning(n), 0.13, 0.55 * force)
    return x


def stepa89(secs=1.6):
    x = np.zeros(int(SR * secs))
    put(x, _step89(17450), 0.02)
    return room(x, 1.2, 1900, 0.34, 17451)[: int(SR * secs)]


def stepb89(secs=1.6):
    x = np.zeros(int(SR * secs))
    put(x, _step89(17455, 0.9), 0.02), put(x, _creak(np.random.default_rng(17456), 0.16, 330), 0.12, 0.10)
    return room(x, 1.2, 1700, 0.34, 17457)[: int(SR * secs)]


def finger89(secs=3.2):
    """A dry fingertip follows chalk on painted wood: eleven letters, a stop between the words."""
    r = np.random.default_rng(17460)
    n = int(SR * secs)
    v = np.arange(n) / SR
    g = np.interp(v, (0, 0.05, 0.25, 1.10, 1.22, 1.32, 1.45, 2.80, 3.0), (0, 0, 1, 0.9, 0.05, 0.05, 1, 0.9, 0)) * (0.42 + 0.58 * np.abs(np.sin(2 * PI * 2.6 * v)) ** 0.7)
    x = (1.4 * band(r.normal(size=n), 900, 3400) + 0.5 * band(r.normal(size=n), 3400, 9000)) * g
    ph = np.cumsum(980 + 240 * np.sin(2 * PI * 2.6 * v) + 40 * np.interp(v, np.linspace(0, secs, 30), r.uniform(-1, 1, 30))) / SR
    x += 0.10 * np.sin(2 * PI * ph) * g ** 3
    for a in (0.08, 1.42):
        put(x, _wood(r, 0.5, 1.2), a)
    return inside(x, 0.5, 4200, 0.25, 17461)


def _lens89(seed, force=1.0):
    """The brass ring of its spy-hole turns a little: two small teeth."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * 0.4))
    for a, h in ((0.0, 2.3), (0.055, 2.9)):
        put(x, _iron(r, 0.5 * force, 0.18, h), a)
    n = int(SR * 0.07)
    put(x, band(r.normal(size=n), 1500, 5200) * np.hanning(n), 0.0, 0.5 * force)
    return x


def lens89(secs=0.6):
    x = np.zeros(int(SR * secs))
    put(x, _lens89(17470), 0.02)
    return inside(x, 0.4, 5000, 0.24, 17471)


def lensrow89(secs=1.2):
    """It reads: the ring turns five times."""
    x = np.zeros(int(SR * secs))
    for i, a in enumerate((0.02, 0.22, 0.42, 0.62, 0.84)):
        put(x, _lens89(17475 + i, 0.8 if i < 4 else 1.1), a)
    return inside(x, 0.4, 5000, 0.24, 17480)


def coat89(secs=1.4):
    """A long heavy coat moves."""
    def one(r):
        n = int(SR * secs)
        v = np.arange(n) / n
        g = np.interp(v, np.linspace(0, 1, 14), r.uniform(0.15, 1.0, 14)) * np.sin(PI * v) ** 0.7
        return band(r.normal(size=n), 140, 900) * g * 1.3 + band(r.normal(size=n), 900, 4200) * g ** 1.6 * 0.35
    return wide(one, (17485, 17486))


def pull89(secs=2.4):
    """A whole door is lifted out of the ground and put down again: creak from 0.02, thump at 0.55, a loose screw rolls."""
    r = np.random.default_rng(17490)
    x = np.zeros(int(SR * secs))
    put(x, _creak(r, 0.42, 150), 0.02, 0.8)
    put(x, _thud(r, 1.1, 0.8), 0.55), put(x, _wood(r, 1.0, 0.42, 0.6), 0.55), put(x, _iron(r, 0.45, 0.7, 1.5), 0.56)
    for i, a in enumerate((0.86, 1.02, 1.14, 1.23, 1.30, 1.36, 1.41)):
        put(x, modes([(3900 + 90 * i, 1.0, 40), (6200, 0.6, 60)], 0.12, 1.0, 0.2, 17491 + i), a, 0.20 * 0.85 ** i)
    return room(x, 0.9, 3200, 0.22, 17499)[: int(SR * secs)]


def shoe89(secs=0.9):
    """A shoe as long as a loaf of bread lands on a mat of coconut fibre."""
    r = np.random.default_rng(17500)
    x = np.zeros(int(SR * secs))
    put(x, _step89(17501, 1.1), 0.02)
    n = int(SR * 0.22)
    put(x, band(r.normal(size=n), 1400, 7000) * np.exp(-np.arange(n) / SR * 20) * np.interp(np.arange(n), np.linspace(0, n, 20), r.uniform(0.2, 1, 20)), 0.02, 1.6)
    return inside(x, 0.5, 4200, 0.25, 17502)


def wipe89(secs=2.7):
    """It wipes, and wipes, faster and faster (the same swing as in the picture: 2.6 t + 1.4 t² times)."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        w = np.cos(2 * PI * (2.6 * t + 1.4 * t * t))
        rough = np.interp(np.arange(n), np.arange(0, n + 130, 130), r.random(len(np.arange(0, n + 130, 130))) ** 1.5)
        x = band(r.normal(size=n), 700, 5200) * np.abs(w) ** 0.8 * (0.35 + 0.9 * rough) * (0.8 + 0.2 * np.sign(w)) + band(r.normal(size=n), 110, 420) * np.abs(w) * 1.4
        return x * np.interp(t, (0, 0.05, secs - 0.15, secs), (0.4, 1, 1, 0))
    return wide(one, (17510, 17511))


def sign89(secs=0.5):
    """A fingertip taps an enamel sign."""
    r = np.random.default_rng(17515)
    x = np.zeros(int(SR * secs))
    put(x, modes([(1240, 1.0, 34), (2710, 0.6, 46), (4100, 0.3, 60), (330, 0.7, 40)], 0.4, 1.0, 0.4, 17516), 0.02), put(x, _wood(r, 0.4, 1.0), 0.02)
    return inside(x, 0.4, 5000, 0.22, 17517)


def _mew89(secs, f0, f1, f2, seed, rough=0.0):
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    v = np.arange(n) / n
    f = np.interp(v, (0, 0.30, 0.62, 1.0), (f0, f1, f1 * 0.94, f2)) * (1 + 0.010 * np.sin(2 * PI * 7 * v * secs))
    p = np.cumsum(f) / SR
    x = np.zeros(n)
    fm = np.interp(v, (0, 0.35, 1.0), (900, 2100, 1100))        # the mouth opens and shuts
    for h in range(1, 12):
        x += np.sin(2 * PI * p * h) * (0.25 / h + np.exp(-((f * h - fm) / 520) ** 2) + 0.4 * np.exp(-((f * h - 3900) / 700) ** 2))
    x *= 1 - rough * np.clip(np.sin(2 * PI * 27 * v * secs), 0, 1)
    return (x + 0.10 * band(r.normal(size=n), 1800, 6000)) * np.clip(v / 0.12, 0, 1) * np.clip((1 - v) / 0.30, 0, 1)


def cat89(secs=1.3):
    """It is lifted up, and it has a question."""
    x = np.zeros(int(SR * secs))
    put(x, _mew89(0.62, 560, 820, 640, 17520), 0.05)
    return inside(x, 0.6, 5200, 0.24, 17521)


def purr89(secs=2.9):
    """A cat on a warm lap. Loop: in, out."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        b = np.sin(2 * PI * t / secs)
        p = np.cumsum(25.0 + 1.8 * b) / SR
        e = np.exp(-((p % 1.0) * 5.0))
        return (band(r.normal(size=n), 120, 900) * e * 1.6 + band(e, 40, 380) * 1.2) * (0.35 + 0.65 * np.abs(b) ** 0.6)
    return wide(one, (17525, 17526))


def wall89(secs=2.0):
    """The clock in our flat: two ticks. Loop."""
    def one(r):
        x = np.zeros(int(SR * secs))
        for k in (0, 1):
            put(x, modes([(1150 if k else 1420, 1.0, 60), (2900, 0.6, 80), (480, 0.7, 46)], 0.2, 1.0, 0.4, 17530 + k), 0.02 + k)
            put(x, _iron(r, 0.10, 0.2, 2.4), 0.05 + k)
        return x
    return wide(one, (17532, 17533))


def tiny89(secs=2.0):
    """A very small wrist watch, held to the ear: five a second. Loop."""
    def one(r):
        x = np.zeros(int(SR * secs) + 4000)
        for k in range(10):
            put(x, modes([(5200 if k % 2 else 6100, 1.0, 130), (8800, 0.5, 170), (2300, 0.4, 110)], 0.06, 1.0, 0.5, 17540 + k % 2), 0.01 + k / 5, 1.0 if k % 2 else 0.8)
        return x[: int(SR * secs)]
    return wide(one, (17542, 17543))


def clunk89(secs=0.8):
    """The big hand of the wall clock moves on by one minute."""
    r = np.random.default_rng(17550)
    x = np.zeros(int(SR * secs))
    put(x, modes([(190, 1.0, 22), (430, 0.8, 34), (1240, 0.5, 56)], 0.5, 1.0, 0.4, 17551), 0.02), put(x, _iron(r, 0.35, 0.4, 1.7), 0.06)
    return inside(x, 0.5, 4200, 0.28, 17552)


def sit89(secs=2.6):
    """Somebody very tall sits down on a stair: cloth, wood that complains, a long breath out."""
    r = np.random.default_rng(17560)
    n = int(SR * secs)
    x = np.zeros(n)
    c = coat89(1.4).mean(1)
    put(x, c, 0.0, 0.9)
    put(x, _creak(r, 0.75, 120), 0.45, 0.9)
    put(x, _thud(r, 0.6, 0.6), 0.98)
    m = int(SR * 1.2)
    v = np.arange(m) / m
    put(x, band(r.normal(size=m), 240, 1100) * np.sin(PI * v) ** 1.3 * np.linspace(1, 0.5, m), 1.25, 0.55)
    return room(x, 1.2, 2200, 0.30, 17561)[:n]


def turn89(secs=1.9):
    """A child's finger pushes the big hand backwards, all the way round: a ratchet, faster in the middle."""
    r = np.random.default_rng(17570)
    x = np.zeros(int(SR * secs))
    k = np.linspace(0, 1, 46)
    for i, a in enumerate(np.interp(k, (0, 0.2, 0.8, 1), (0.02, 0.42, 1.20, 1.60))):
        put(x, modes([(2100 + 40 * (i % 3), 1.0, 90), (760, 0.8, 70), (3900, 0.4, 120)], 0.08, 1.0, 0.4, 17571 + i % 5), float(a), r.uniform(0.6, 1.0))
    put(x, _iron(r, 0.3, 0.5, 1.9), 1.62)
    return inside(x, 0.4, 5000, 0.24, 17580)


def jump89(secs=2.2):
    """The tiny watch goes to twelve: a click at 0.02, and a bell as big as a pea, twice."""
    x = np.zeros(int(SR * secs))
    put(x, modes([(3100, 1.0, 60), (900, 0.8, 50), (6100, 0.5, 90)], 0.2, 1.0, 0.6, 17590), 0.02)
    for a, g in ((0.20, 1.0), (0.62, 0.85)):
        put(x, modes([(3140, 1.0, 5.5), (3152, 0.7, 5.5), (6870, 0.4, 9), (9200, 0.2, 14)], 1.2, 1.0, 0.1, 17591), a, 0.55 * g)
    return room(x, 1.0, 6500, 0.28, 17595)[: int(SR * secs)]


def handle89(secs=1.4):
    """A door handle goes down very slowly; a spring that needs oil."""
    r = np.random.default_rng(17600)
    x = np.zeros(int(SR * secs))
    put(x, _hinge(r, 0.80, 420, 640, 0.35), 0.02)
    put(x, _iron(r, 0.55, 0.4, 1.35), 0.84), put(x, _wood(r, 0.3, 1.1), 0.845)
    return inside(x, 0.5, 4600, 0.28, 17601)


def open89(secs=2.0):
    """Our front door comes open by itself."""
    r = np.random.default_rng(17610)
    x = np.zeros(int(SR * secs))
    put(x, _iron(r, 0.6, 0.4, 1.2), 0.02), put(x, _hinge(r, 1.25, 150, 250, 0.9), 0.10), put(x, _creak(r, 0.9, 210), 0.30, 0.5)
    n = int(SR * 1.7)
    put(x, band(r.normal(size=n), 60, 380) * np.sin(PI * np.arange(n) / n), 0.15, 1.5)      # the air of the stairs comes in
    return room(x, 1.0, 2800, 0.30, 17611)[: int(SR * secs)]


def four89(secs=0.9):
    """Four long fingers, one after the other, on the edge of the door."""
    r = np.random.default_rng(17620)
    x = np.zeros(int(SR * secs))
    for i, a in enumerate((0.02, 0.12, 0.215, 0.30)):
        put(x, _wood(r, 0.9 - 0.08 * i, 1.0 + 0.10 * i), a), put(x, modes([(1900, 1.0, 90), (3700, 0.4, 120)], 0.07, 0.4, 0.3, 17621 + i), a)
    return inside(x, 0.5, 4200, 0.28, 17626)


def eye89(secs=1.8):
    """The little brass lid swings up, and something looks at us."""
    r = np.random.default_rng(17630)
    n = int(SR * secs)
    x = np.zeros(n)
    put(x, _hinge(r, 0.16, 900, 1300, 0.4), 0.0), put(x, _iron(r, 0.9, 0.7, 2.0), 0.16), put(x, _lens89(17631), 0.30)
    v = np.arange(n) / SR
    f = 58 * np.exp(-v * 0.10)
    x += np.sin(2 * PI * np.cumsum(f) / SR + 1.6 * np.sin(2 * PI * 87 * v)) * np.clip((v - 0.16) / 0.03, 0, 1) * np.exp(-np.clip(v - 0.2, 0, None) * 1.7) * 0.9
    return room(x, 1.1, 2600, 0.30, 17635)[:n]


def write89(secs=2.0):
    """A thick felt pen on paper: eleven short strokes. It squeaks when it goes back."""
    r = np.random.default_rng(17640)
    x = np.zeros(int(SR * secs))
    a = 0.02
    for i in range(11):
        n = int(SR * r.uniform(0.09, 0.15))
        v = np.arange(n) / n
        put(x, band(r.normal(size=n), 1600, 7000) * np.sin(PI * v) ** 0.5 * 0.8 + 0.22 * np.sin(2 * PI * np.cumsum(1750 + 380 * (1 if i % 2 else -1) * v + 60 * np.sin(2 * PI * 60 * v)) / SR) * np.sin(PI * v) ** 2, a, r.uniform(0.7, 1.0))
        a += n / SR + r.uniform(0.02, 0.06)
    return inside(x, 0.3, 5600, 0.18, 17641)


def slide89(secs=1.5):
    """A sheet of paper goes over tiles and under a door."""
    r = np.random.default_rng(17650)
    n = int(SR * secs)
    x = np.zeros(n)
    m = int(SR * 0.95)
    v = np.arange(m) / m
    put(x, band(r.normal(size=m), 1300, 7500) * np.sin(PI * v) ** 0.6 * np.interp(v, np.linspace(0, 1, 16), r.uniform(0.35, 1, 16)), 0.02, 0.9)
    for a in (0.18, 0.40, 0.60, 0.78):                           # the joints
        put(x, modes([(900, 1.0, 90), (2100, 0.5, 120)], 0.05, 1.0, 0.4, 17651), a, 0.25)
    return inside(x, 0.35, 5600, 0.20, 17655)


def paper89(secs=1.1):
    """A sheet is picked up with both hands."""
    r = np.random.default_rng(17660)
    x = np.zeros(int(SR * secs))
    for a, d, g in ((0.02, 0.20, 1.0), (0.24, 0.13, 0.6), (0.42, 0.30, 0.8)):
        n = int(SR * d)
        put(x, band(r.normal(size=n), 900, 8000) * np.interp(np.arange(n), np.linspace(0, n, 12), r.uniform(0, 1, 12) ** 1.5) * np.hanning(n) ** 0.4, a, g)
    put(x, _flap(r, 0.25, 0.25), 0.44)
    return room(x, 0.7, 4200, 0.20, 17661)[: int(SR * secs)]


def chair89(secs=3.0):
    """In the next room, in the dark, a chair takes somebody's weight: once at 0.02, and once more, longer, at 1.05."""
    r = np.random.default_rng(17670)
    x = np.zeros(int(SR * secs))
    put(x, _creak(r, 0.34, 205), 0.02, 0.9), put(x, _wood(r, 0.35, 0.8), 0.40)
    put(x, _creak(r, 0.95, 158), 1.05, 1.1)
    put(x, _bend(np.concatenate([_creak(r, 0.8, 320), np.zeros(9000)]), int(SR * 1.0), 1.0, 0.7), 1.10, 0.30)
    return room(band(x, 90, 3600), 1.1, 2400, 0.42, 17675)[: int(SR * secs)]


def face89(secs=2.6):
    """The door that is its face comes open: small hinges, and behind them a room that is much too big."""
    r = np.random.default_rng(17680)
    n = int(SR * secs)
    x = np.zeros(n)
    put(x, _iron(r, 0.7, 0.4, 1.7), 0.02)
    put(x, _hinge(r, 0.95, 330, 190, 0.8), 0.10)
    v = np.arange(n) / n
    put(x, band(r.normal(size=n), 70, 520) * np.clip(v / 0.35, 0, 1) ** 1.5 * np.clip((1 - v) / 0.25, 0, 1), 0.0, 1.8)
    put(x, _iron(r, 0.8, 0.6, 2.0), 1.04), put(x, _lens89(17681, 1.1), 1.16)
    t = np.arange(n) / SR
    x += 0.8 * np.sin(2 * PI * 49 * t + 2.0 * np.sin(2 * PI * 73.5 * t)) * np.clip((t - 1.04) / 0.04, 0, 1) * np.exp(-np.clip(t - 1.1, 0, None) * 1.2)
    return room(x, 2.2, 2600, 0.45, 17685)[:n]


def days89(secs=2.6):
    """Days and nights go by in a stairwell: birds, crickets, birds, crickets."""
    def one(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        d = np.clip(0.5 + 1.6 * np.sin(2 * PI * 2.6 * t + 0.4), 0, 1)
        x = 0.35 * _chirr(r, secs, 4300, 24, 0.6)[:n] * (1 - d) + band(r.normal(size=n), 200, 1500) * 0.5 * np.abs(np.sin(2 * PI * 2.6 * t + 0.4)) ** 2
        for k in range(22):
            a = r.uniform(0.02, secs - 0.2)
            if d[int(a * SR)] > 0.6:
                m = int(SR * 0.07)
                f = r.uniform(2600, 4200)
                put(x, np.sin(2 * PI * np.cumsum(np.linspace(f, f * r.uniform(0.8, 1.35), m)) / SR) * np.hanning(m), a, 0.7)
        return x * np.interp(t, (0, 0.08, secs - 0.3, secs), (0, 1, 1, 0))
    return wide(one, (17690, 17691))


def hang89(secs=0.9):
    """A coat is hung on an arm."""
    r = np.random.default_rng(17700)
    x = np.zeros(int(SR * secs))
    put(x, _flap(r, 0.9, 0.4), 0.02), put(x, _flap(r, 0.5, 0.3), 0.20), put(x, modes([(1700, 1.0, 40), (2900, 0.6, 55)], 0.2, 0.25, 0.2, 17701), 0.06)
    return room(x, 0.7, 3200, 0.22, 17705)[: int(SR * secs)]


def ticket89(secs=0.7):
    """A number is torn off a roll."""
    r = np.random.default_rng(17710)
    x = np.zeros(int(SR * secs))
    for i in range(26):
        m = int(SR * 0.006)
        put(x, band(r.normal(size=m), 1500, 9000) * np.hanning(m), 0.03 + 0.010 * i, r.uniform(0.6, 1.0) * (0.5 + i / 40))
    put(x, modes([(1350, 1.0, 30), (2750, 0.5, 40)], 0.3, 0.5, 0.3, 17711), 0.31)
    return room(x, 0.7, 5200, 0.20, 17715)[: int(SR * secs)]


def token89(secs=0.9):
    """Three hops over the board."""
    r = np.random.default_rng(17720)
    x = np.zeros(int(SR * secs))
    for i, a in enumerate((0.02, 0.15, 0.28)):
        put(x, _wood(r, 0.8 + 0.1 * i, 1.55 + 0.12 * i, 0.2), a)
    return inside(x, 0.3, 5000, 0.18, 17725)


def rip89(secs=0.9):
    """A sheet is torn off a door, tape and all."""
    r = np.random.default_rng(17730)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.30)
    v = np.arange(n) / n
    put(x, band(r.normal(size=n), 1100, 9000) * np.interp(v, np.linspace(0, 1, 40), r.uniform(0.3, 1, 40)) * np.clip(v / 0.08, 0, 1) * np.clip((1 - v) / 0.25, 0, 1), 0.02, 1.3)
    put(x, _flap(r, 0.5, 0.3), 0.24)
    return room(x, 0.7, 5200, 0.20, 17735)[: int(SR * secs)]


def shut89(secs=1.2):
    """Our door falls shut, seen from the stairs."""
    r = np.random.default_rng(17740)
    x = np.zeros(int(SR * secs))
    put(x, _thud(r, 0.8, 0.6), 0.02), put(x, _wood(r, 1.0, 0.45, 0.5), 0.02), put(x, _iron(r, 0.5, 0.5, 1.5), 0.05)
    return room(x, 1.2, 2600, 0.34, 17745)[: int(SR * secs)]


DOORSET = dict(climb89=(climb89, 0.62), low89=(low89, 0.62), stair89=(stair89, 0.5), stepa89=(stepa89, 0.7), stepb89=(stepb89, 0.7), finger89=(finger89, 0.6), lens89=(lens89, 0.6), lensrow89=(lensrow89, 0.6), coat89=(coat89, 0.6), pull89=(pull89, 0.8),
               shoe89=(shoe89, 0.75), wipe89=(wipe89, 0.65), sign89=(sign89, 0.6), cat89=(cat89, 0.6), purr89=(purr89, 0.6), wall89=(wall89, 0.6), tiny89=(tiny89, 0.5), clunk89=(clunk89, 0.7), sit89=(sit89, 0.7), turn89=(turn89, 0.6), jump89=(jump89, 0.6),
               handle89=(handle89, 0.6), open89=(open89, 0.8), four89=(four89, 0.7), eye89=(eye89, 0.8), write89=(write89, 0.55), slide89=(slide89, 0.6), paper89=(paper89, 0.6), chair89=(chair89, 0.75), face89=(face89, 0.85), days89=(days89, 0.6),
               hang89=(hang89, 0.6), ticket89=(ticket89, 0.6), token89=(token89, 0.6), rip89=(rip89, 0.7), shut89=(shut89, 0.75))


# ---------------------------------------------------------------- EP90: the hook on the car door
S90 = 0.265
# (eighth, length, midi, force): eight to the bar, eight bars; a guitar with a wobble in it, at a drive-in after the last film
TUNE90 = [(0, 3, 64, .9), (3, 1, 67, .6), (4, 2, 71, .9), (6, 2, 70, .7), (8, 3, 67, .8), (11, 1, 64, .6), (12, 4, 66, .8),
          (16, 3, 64, .8), (19, 1, 60, .6), (20, 2, 64, .8), (22, 2, 67, .7), (24, 6, 63, .9),
          (32, 3, 64, .9), (35, 1, 67, .6), (36, 2, 71, .9), (38, 2, 74, .8), (40, 3, 72, .9), (43, 1, 71, .6), (44, 4, 67, .8),
          (48, 2, 66, .8), (50, 2, 69, .7), (52, 2, 71, .8), (54, 2, 63, .7), (56, 7, 64, .9)]
BASS90 = [(40, 47, 52), (40, 47, 50), (45, 52, 48), (47, 54, 51), (40, 47, 52), (45, 52, 48), (47, 51, 54), (40, 47, 52)]


def _surf90(midi, secs, force, seed, wob=5.6):
    """One note of an electric guitar through a wobbling amplifier."""
    n = int(SR * (secs + 1.6))
    t = np.arange(n) / SR
    f = 440 * 2 ** ((midi - 69) / 12) * (1 + 0.010 * np.exp(-t / 0.035) + 0.0016 * np.sin(2 * PI * 5.0 * t) * np.clip(t - 0.25, 0, 1))
    ph = 2 * PI * np.cumsum(f) / SR
    y = sum(np.sin(h * ph + 0.7 * h) * np.sin(PI * h * 0.17) / h ** 0.92 * np.exp(-t * (0.9 + 0.42 * h)) for h in range(1, 17) if h * 440 * 2 ** ((midi - 69) / 12) < 9000)
    r = np.random.default_rng(seed)
    y = y * (1 - 0.42 * (0.5 + 0.5 * np.sin(2 * PI * wob * t + r.uniform(0, 1)))) + 0.10 * band(r.normal(size=n), 1800, 5200) * np.exp(-t / 0.006)
    return np.tanh(1.5 * y * force) * np.minimum(1, t / 0.002) * np.where(t < secs, 1.0, np.exp(-(t - secs) / 0.14))


def _brush90(seed, force, long=False):
    r = np.random.default_rng(seed)
    n = int(SR * (0.30 if long else 0.12))
    t = np.arange(n) / SR
    return band(r.normal(size=n), 1800, 7800) * force * (np.sin(PI * t / t[-1]) ** 2 if long else np.exp(-t / 0.028))


def surf90(secs=17.0):
    """Eight bars of 2.12 s from 0.02: guitar, plucked bass, brushes."""
    n = int(SR * secs)
    x = np.zeros(n + 6 * SR)
    for i, (a, d, k, g) in enumerate(TUNE90):
        put(x, _surf90(k, d * S90 * 0.96, g, 17800 + i), 0.02 + a * S90, 0.20)
    for i, b in enumerate(BASS90):
        for h, k, g in ((0, b[0], 1.0), (3, b[1], 0.55), (4, b[2] - 12, 0.85), (6, b[1], 0.50)):
            put(x, _pizz78(k, g, 17840 + 8 * i + h), 0.02 + (8 * i + h) * S90, 0.90)
        for h in range(8):
            put(x, _brush90(17910 + 8 * i + h, 0.35 if h % 4 == 2 else 0.16, h % 4 == 2), 0.02 + (8 * i + h) * S90, 0.16)
    return room(np.tanh(0.95 * x[:n]), 1.9, 3600, 0.34, 17980)[:n]


def low90(secs=34.0):
    """The same tune an octave down and half as fast (bars of 4.24 s), out over the water."""
    n = int(SR * secs)
    x = np.zeros(n + 8 * SR)
    q = S90 * 2
    for i, (a, d, k, g) in enumerate(TUNE90):
        put(x, _surf90(k - 12, d * q * 0.98, g, 17990 + i, 3.1), 0.02 + a * q, 0.19)
    for i, b in enumerate(BASS90):
        m = int(SR * 4.6)
        t = np.arange(m) / SR
        f = 440 * 2 ** ((b[0] - 12 - 69) / 12)
        y = sum(np.sin(2 * PI * f * h * t + h) / h ** 1.25 for h in range(1, 12)) * (0.75 + 0.25 * np.sin(2 * PI * 3.1 * t))
        put(x, y * np.minimum(1, t / 0.9) * np.clip((4.5 - t) / 0.7, 0, 1), 0.02 + i * 8 * q, 0.080)
    return room(np.tanh(1.0 * x[:n]), 3.2, 2400, 0.46, 18030)[:n]


def lake90(secs=14.0):
    """A lake at night: crickets near and far, small water on a shore, one frog. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        x = band(r.normal(size=n), 60, 420) * 0.35 * _gust(r, n, 0.4)
        for hz, rate, g in ((4150, 17, 0.040), (4620, 23, 0.026), (3700, 13, 0.018)):
            x += g * _chirr(r, secs + 1.0, hz, rate, 0.5)[:n]
        x += 0.16 * _lap(r, secs + 1.0, 2.6)[:n]
        for at in r.uniform(1, secs - 2, 2):
            m = int(SR * 0.30)
            t = np.arange(m) / SR
            put(x, np.sin(2 * PI * (310 - 80 * t) * t) * np.maximum(0, np.sin(2 * PI * 34 * t)) * np.sin(PI * t / 0.30) ** 2, at, 0.030)
        return loop(x, 1.0)
    return wide(one, (18040, 18041))


def drive90(secs=8.0):
    """Inside the old car on a small road. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        x = band(r.normal(size=n), 45, 260) * 1.0 + band(r.normal(size=n), 400, 1500) * 0.07
        ph = 2 * PI * np.cumsum(47 + 1.5 * np.sin(2 * PI * 0.21 * t)) / SR
        x += 0.40 * np.sin(ph) + 0.24 * np.sin(2 * ph + 0.4) + 0.12 * np.sin(3.5 * ph)
        for at in np.arange(0.4, secs, 0.86):
            put(x, _thud(r, 0.35, 0.22), at + r.uniform(-0.05, 0.05), 1.6)
        return loop(x, 1.0)
    return wide(one, (18045, 18046))


def swing90(secs=3.4):
    """The claw swings on the handle: horn on chrome at each end of the swing, less and less. First knock at 0.05."""
    r = np.random.default_rng(18050)
    x = np.zeros(int(SR * secs))
    for k in range(7):
        g = np.exp(-0.26 * k)
        put(x, modes([(2350 + 60 * (k % 2), 0.8, 26), (4180, 0.6, 34), (1240, 0.7, 40), (640, 0.6, 60)], 0.4, g, 0.25, 18051 + k), 0.05 + 0.490 * k, 0.5)
        put(x, _creak(r, 0.24, 620)[: int(SR * 0.30)] * np.hanning(int(SR * 0.30)), 0.17 + 0.490 * k, 0.16 * g)
    return room(x, 0.8, 5200, 0.16, 18060)[: int(SR * secs)]


def slam90(secs=1.6):
    """A heavy old car door; the claw is caught in the handle. The door shuts at 0.10."""
    r = np.random.default_rng(18061)
    x = np.zeros(int(SR * secs))
    put(x, _thud(r, 1.0, 0.5), 0.10, 9.0), put(x, _iron(r, 0.9, 0.5, 0.7), 0.10, 0.9), put(x, _thud(r, 0.6, 0.3), 0.13, 5.0)
    put(x, modes([(2350, 0.9, 24), (4180, 0.6, 30), (1240, 0.8, 34)], 0.4, 1.0, 0.3, 18063), 0.17, 0.42)
    return room(x, 0.9, 3400, 0.22, 18064)[: int(SR * secs)]


def pin90(secs=0.5):
    """The little lock pin goes down."""
    r = np.random.default_rng(18065)
    x = np.zeros(int(SR * secs))
    put(x, modes([(1900, 0.8, 45), (3300, 0.6, 60), (760, 0.8, 50)], 0.2, 0.7, 0.5, 18066), 0.05), put(x, _thud(r, 0.4, 0.14), 0.055, 5.0)
    return room(x, 0.6, 4200, 0.10, 18067)[: int(SR * secs)]


def star90(secs=2.6):
    """Two falling stars: nearly nothing."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n)
        for at, hz, g in ((0.05, 3300, 1.0), (0.72, 4100, 0.6), (1.22, 3700, 0.5)):
            m = int(SR * 0.9)
            t = np.arange(m) / SR
            y = (np.sin(2 * PI * (hz * t - 700 * t ** 2)) * 0.5 + np.sin(2 * PI * (hz * 1.5 * t - 900 * t ** 2)) * 0.25 + 0.5 * band(r.normal(size=m), 3000, 9000)) * np.minimum(1, t / 0.10) * np.exp(-t / 0.20)
            put(x, y, at, 0.3 * g)
        return x
    return np.stack([room(one(np.random.default_rng(k)), 2.4, 7000, 0.6, k)[: int(SR * secs), i] for i, k in enumerate((18070, 18071))], 1)


def _wav90(r, n, rate):
    """0..1, a new value `rate` times a second."""
    m = int(n / SR * rate) + 4
    return np.interp(np.arange(n) / SR * rate, np.arange(m), r.uniform(0.0, 1.0, m))


def _drag90(r, secs, lo, hi, stick=38):
    """Something hard and pointed drawn along a sheet: hiss, a squeal that wanders, and small stops."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    v = 0.6 + 0.4 * _wav90(r, n, 1.6)
    x = band(r.normal(size=n), lo, hi) * 1.6 * v
    f = 1450 + 260 * np.sin(2 * PI * 0.7 * t + r.uniform(0, 6)) + 90 * np.sin(2 * PI * 3.3 * t)
    ph = 2 * PI * np.cumsum(f) / SR
    gate = np.clip(0.55 + 0.6 * np.sin(2 * PI * np.cumsum(stick * (0.7 + 0.5 * v)) / SR), 0, 1)
    return x * (0.45 + 0.55 * gate) + 0.16 * (np.sin(ph) + 0.6 * np.sin(2.76 * ph)) * gate * v ** 2


def scratch90(secs=6.2):
    """From the back all the way to the front, along the outside of our car: it starts behind us and ends beside my ear."""
    n = int(SR * secs)
    out = np.zeros((n, 2))
    t = np.arange(n) / SR
    near = np.clip(t / (secs - 0.4), 0, 1)
    for k in range(5):
        r = np.random.default_rng(18080 + k)
        y = _drag90(r, secs, 900 + 150 * k, 3600 + 300 * k, 30 + 5 * k) * np.minimum(1, t / 0.25) * np.clip((secs - 0.05 - t) / 0.12, 0, 1)
        out[:, 0] += y * 0.35 * (0.35 + 0.65 * near)
        out[:, 1] += y * 0.35 * (0.50 + 0.50 * near) * (0.7 + 0.1 * k)
    body = np.zeros(n)
    r = np.random.default_rng(18090)
    for at in np.arange(0.1, secs - 0.3, 0.31):
        put(body, _iron(r, 0.25, 0.4, 0.55), at + r.uniform(0, 0.1), 0.5 * (0.3 + 0.7 * at / secs))
    x = out + np.stack([body[:n], body[:n]], 1)
    return np.stack([room(x[:, i], 0.7, 3600, 0.14, 18092 + i)[:n, i] for i in (0, 1)], 1)


def away90(secs=2.9):
    """She turns the key at 0.05, it catches, the wheels spin backwards on gravel from 0.75."""
    r = np.random.default_rng(18095)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k in range(3):
        put(x, _thud(r, 0.8, 0.12) * 5 + np.pad(_iron(r, 0.3, 0.12, 0.6), (0, 0)) * 0.4, 0.05 + 0.11 * k, 0.6)
    rev = np.clip((t - 0.34) / 0.08, 0, 1)
    f = 34 + 70 * np.clip((t - 0.60) / 1.3, 0, 1) ** 0.7
    ph = 2 * PI * np.cumsum(f) / SR
    x += rev * (np.tanh(2.2 * (np.sin(ph) + 0.6 * np.sin(2 * ph + 1) + 0.4 * np.sin(3 * ph) + 0.25 * np.sin(5.5 * ph))) * 0.34 + band(r.normal(size=n), 60, 500) * 0.8)
    x += np.clip((t - 0.74) / 0.10, 0, 1) * np.clip((secs - t) / 0.9, 0, 1) * band(r.normal(size=n), 700, 4600) * 1.3 * (0.6 + 0.4 * _wav90(r, n, 3))
    for at in np.sort(r.uniform(0.76, 2.2, 60)):
        put(x, modes([(r.uniform(900, 3600), 0.7, 60), (r.uniform(400, 900), 0.5, 70)], 0.08, 1.0, 0.4, int(at * 9999)), at, 0.10)
    return room(np.tanh(x), 0.8, 3200, 0.16, 18097)[:n]


def skid90(secs=2.6):
    """The car comes home: it is there from 0.0, brakes at 0.55, stands at 1.02 and rocks on its springs."""
    r = np.random.default_rng(18100)
    n = int(SR * secs)
    t = np.arange(n) / SR
    go = np.clip(1 - (t - 0.50) / 0.55, 0, 1)
    ph = 2 * PI * np.cumsum(38 + 62 * go) / SR
    x = np.tanh(2 * (np.sin(ph) + 0.5 * np.sin(2 * ph + 1) + 0.3 * np.sin(3 * ph))) * 0.30 * (0.35 + 0.65 * go) * np.clip(t / 0.15, 0, 1) + band(r.normal(size=n), 60, 700) * 0.9 * go
    sq = np.clip((t - 0.35) / 0.08, 0, 1) * np.clip((1.04 - t) / 0.05, 0, 1)
    ps = 2 * PI * np.cumsum(820 + 130 * np.sin(2 * PI * 2.1 * t) - 160 * t) / SR
    x += sq * (0.30 * (np.sin(ps) + 0.5 * np.sin(2.01 * ps) + 0.35 * np.sin(3.1 * ps)) + 0.8 * band(r.normal(size=n), 700, 2600))
    put(x, _thud(r, 1.0, 0.4), 1.03, 6.0)
    for k in range(4):
        put(x, _creak(r, 0.26, 330 + 40 * (k % 2)), 1.10 + 0.33 * k, 0.34 * 0.7 ** k)
    x *= np.clip((secs - t) / 0.5, 0, 1)
    return room(np.tanh(x), 1.1, 3000, 0.22, 18103)[:n]


def tip90(secs=1.8):
    """The mug goes over on the claw (0.05) and the coffee lands on the drive (0.42)."""
    r = np.random.default_rng(18110)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for at, g in ((0.05, 0.8), (0.24, 0.6), (0.43, 0.35), (0.80, 0.25)):
        put(x, modes([(1480, 0.8, 14), (2930, 0.6, 18), (4700, 0.4, 24), (610, 0.4, 30)], 0.5, g, 0.2, int(18111 + 100 * at)), at, 0.42)
    w = np.clip((t - 0.42) / 0.05, 0, 1) * np.clip((1.12 - t) / 0.25, 0, 1)
    x += w * (band(r.normal(size=n), 500, 2600) * 0.9 * (0.6 + 0.4 * _wav90(r, n, 8)) + band(r.normal(size=n), 3000, 8000) * 0.25)
    for at in r.uniform(1.05, 1.6, 6):
        put(x, _drop(int(at * 9999), 900, 0.4), at, 0.25)
    return room(x, 0.9, 4600, 0.18, 18118)[:n]


def pass90(secs=4.4):
    """Our car comes along the forest road from far away."""
    r = np.random.default_rng(18120)
    n = int(SR * secs)
    t = np.arange(n) / SR
    g = 0.06 + 0.94 * (t / secs) ** 2.4
    ph = 2 * PI * np.cumsum(52 + 3 * t) / SR
    x = g * (np.tanh(1.6 * (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph))) * 0.35 + band(r.normal(size=n), 80, 900) * 0.9 + band(r.normal(size=n), 900, 3800) * 0.35 * (t / secs))
    return room(x * np.clip((secs - t) / 0.25, 0, 1) * np.clip(t / 0.3, 0, 1), 1.8, 2400, 0.35, 18122)[:n]


def shed90(secs=13.0):
    """Inside the boathouse: water under the boards, wood that works, the lamp. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        x = 0.30 * _lap(r, secs + 1.0, 1.9)[:n] + band(r.normal(size=n), 60, 340) * 0.35 * _gust(r, n, 0.4)
        x += 0.030 * np.sin(2 * PI * 120 * t) + 0.012 * np.sin(2 * PI * 360 * t + 1)
        for at in r.uniform(0.6, secs - 1.5, 4):
            put(x, _creak(r, 0.7, r.uniform(120, 210)), at, 0.10)
        for at in r.uniform(0.6, secs - 1.5, 3):
            put(x, _wood(r, 0.25, 0.7), at, 0.25)
        return loop(x, 1.0)
    return wide(one, (18130, 18131))


def ting90(secs=2.0):
    """Steel on enamel, or steel on wood: it rings."""
    x = np.zeros(int(SR * secs))
    put(x, modes([(2210, 1.0, 3.2), (3540, 0.7, 4.2), (5980, 0.5, 6.0), (1320, 0.4, 7.0), (8100, 0.25, 9.0)], 1.8, 0.9, 0.25, 18140), 0.03)
    return room(x, 1.1, 6000, 0.24, 18141)[: int(SR * secs)]


def tock90(secs=1.6):
    """The claw on the bench, three times (0.05, 0.40, 0.75): horn, and no ring at all."""
    r = np.random.default_rng(18145)
    x = np.zeros(int(SR * secs))
    for k in range(3):
        put(x, modes([(430, 1.0, 46), (870, 0.7, 60), (1510, 0.35, 90)], 0.25, 1.0, 0.35, 18146 + k), 0.05 + 0.35 * k, 0.9), put(x, _thud(r, 0.6, 0.16), 0.05 + 0.35 * k, 4.0)
    return room(x, 0.6, 2600, 0.14, 18150)[: int(SR * secs)]


def trace90(secs=1.7):
    """The steel hook goes along one scratch, politely."""
    r = np.random.default_rng(18152)
    n = int(SR * secs)
    t = np.arange(n) / SR
    y = _drag90(r, secs, 2200, 6500, 22) * 0.35 * np.minimum(1, t / 0.2) * np.clip((secs - 0.1 - t) / 0.3, 0, 1)
    return room(y, 0.7, 5200, 0.14, 18153)[:n]


def grav90(secs=2.4):
    """Three people walk on gravel."""
    r = np.random.default_rng(18155)
    x = np.zeros(int(SR * (secs + 0.4)))
    for at, g in ((0.05, 1.0), (0.22, 0.45), (0.56, 0.95), (0.70, 0.40), (0.93, 0.35), (1.07, 1.0), (1.30, 0.42), (1.58, 0.95), (1.71, 0.40), (1.98, 0.38)):
        put(x, _gravel84(r, g, 0.30), at, 1.0)
    return room(x[: int(SR * secs)], 0.8, 4200, 0.16, 18157)[: int(SR * secs)]


def pat90(secs=0.6):
    """A small hand on a big scratch."""
    r = np.random.default_rng(18160)
    x = np.zeros(int(SR * secs))
    put(x, _thud(r, 0.7, 0.20), 0.05, 6.0), put(x, _wood(r, 0.25, 1.2), 0.05, 0.5)
    return room(x, 0.7, 3200, 0.14, 18161)[: int(SR * secs)]


def glow90(secs=3.0):
    """The light goes through it."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    y = sum(np.sin(2 * PI * f * t * (1 + 0.0007 * np.sin(k)) + k) * g * np.clip(t / (0.35 + 0.12 * k), 0, 1) ** 1.5 for k, (f, g) in enumerate(((329.6, 1.0), (392.0, 0.7), (493.9, 0.7), (739.9, 0.45), (1318.5, 0.22), (1975.5, 0.12))))
    return room(y * (0.85 + 0.15 * np.sin(2 * PI * 4.3 * t)) * np.clip((secs - t) / 1.1, 0, 1) * 0.3, 2.2, 5200, 0.45, 18165)[:n]


def wall90(secs=3.2):
    """Something leans along the outside of the boards: they take the weight one by one."""
    r = np.random.default_rng(18170)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 60, 380) * 1.4 * np.sin(PI * np.clip(t / secs, 0, 1)) ** 0.7
    for k in range(9):
        at = 0.25 + 0.30 * k + r.uniform(-0.05, 0.05)
        if at < secs - 0.4:
            put(x, _wood(r, 0.55, 0.55 + 0.1 * r.random()), at, 0.8), put(x, _creak(r, 0.32, r.uniform(110, 190)), at + 0.05, 0.26)
    x += _drag90(r, secs, 300, 1500, 16) * 0.30 * np.clip(t / 1.2, 0, 1)
    return room(x * np.clip((secs - t) / 0.3, 0, 1), 0.9, 2200, 0.26, 18172)[:n]


def rip90(secs=3.7):
    """Four claws come through the boards and go along the wall. The points are through at 0.10."""
    n = int(SR * secs)
    out = np.zeros((n, 2))
    t = np.arange(n) / SR
    env = np.clip((t - 0.06) / 0.05, 0, 1) * np.clip((3.35 - t) / 0.12, 0, 1)
    for i in (0, 1):
        r = np.random.default_rng(18180 + i)
        x = _drag90(r, secs, 260, 2400, 21) * 0.55 * env + band(r.normal(size=n), 2200, 6000) * 0.13 * env * (0.5 + 0.5 * _wav90(r, n, 5))
        q = np.random.default_rng(18185)
        for k in range(4):
            put(x, _wood(q, 1.0, 0.8 + 0.15 * k), 0.08 + 0.022 * k, 1.1)
        for at in np.arange(0.25, 3.3, 0.105):
            at = at + q.uniform(-0.03, 0.03)
            put(x, _wood(q, q.uniform(0.4, 1.0), q.uniform(0.8, 1.7), 0.2), at, 0.8 * (0.8 + 0.4 * (i == int(at > 1.6)))), put(x, modes([(q.uniform(700, 2400), 1, 50)], 0.06, q.uniform(0.3, 0.9), 0.8, int(at * 9999)), at + 0.02, 0.5)
        out[:, i] = room(np.tanh(1.1 * x[:n]), 1.0, 3200, 0.20, 18190 + i)[:n, i]
    return out


def chips90(secs=1.6):
    """The last splinters fall, and the wind has found the holes."""
    r = np.random.default_rng(18195)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 520, 1100, 3) * 0.5 * np.sin(PI * t / secs) ** 1.0
    for at in (0.05, 0.13, 0.30, 0.34, 0.52, 0.80, 1.05):
        put(x, modes([(r.uniform(1100, 2600), 0.8, 55), (r.uniform(500, 900), 0.6, 60)], 0.12, 0.8, 0.4, int(at * 9999)), at, 0.40)
    return room(x, 1.1, 4200, 0.26, 18196)[:n]


def door90(secs=2.6):
    """The iron latch (0.05), and the door comes in a little, with all it has to say (0.45 to 1.9)."""
    r = np.random.default_rng(18200)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _iron(r, 0.8, 0.5, 1.1), 0.05, 0.9), put(x, _wood(r, 0.5, 0.6), 0.07, 0.8)
    y = _hinge(r, 1.55, 160, 260, 1.0)
    put(x, y, 0.42, 0.75)
    return room(x[:n], 1.1, 3000, 0.26, 18202)[:n]


def nail90(secs=1.4):
    """Horn on an iron nail; it swings twice."""
    x = np.zeros(int(SR * secs))
    for at, g in ((0.05, 1.0), (0.42, 0.45), (0.86, 0.25)):
        put(x, modes([(1240, 0.9, 32), (2350, 0.6, 28), (3900, 0.3, 40), (520, 0.7, 50)], 0.4, g, 0.3, int(18205 + 10 * at)), at, 0.6)
    return room(x, 0.9, 4200, 0.22, 18209)[: int(SR * secs)]


def paw90(secs=3.0):
    """Wet fur comes down past the roof (0 to 0.9), two points meet very softly (1.02)."""
    r = np.random.default_rng(18210)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = (band(r.normal(size=n), 250, 2600) * 0.9 + band(r.normal(size=n), 60, 240) * 0.9) * (0.5 + 0.5 * _wav90(r, n, 4)) * np.interp(t, [0, 0.35, 0.9, 1.3, 2.0, secs], [0, 0.8, 0.35, 0.12, 0.35, 0])
    put(x, modes([(980, 1.0, 40), (1730, 0.6, 46), (3000, 0.3, 60)], 0.25, 0.8, 0.3, 18212), 1.02, 0.5), put(x, modes([(1120, 0.7, 44), (2100, 0.4, 50)], 0.25, 0.5, 0.3, 18213), 1.10, 0.4)
    for at in r.uniform(0.4, 2.8, 7):
        put(x, _drop(int(at * 9999) + 3, r.uniform(500, 900), 0.6), at, 0.22)
    return room(x, 1.2, 2800, 0.28, 18214)[:n]


def thanks90(secs=2.4):
    """A very large throat, very quietly: it has its claw back."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(18220)
    f = 41 + 9 * np.sin(PI * t / secs) - 4 * t
    ph = 2 * PI * np.cumsum(f) / SR
    pul = np.maximum(0, np.sin(ph)) ** 3
    x = sum(band(pul * (1 + 0.3 * r.normal(size=n)), a, b) * g for a, b, g in ((70, 160, 1.0), (240, 420, 0.8), (620, 980, 0.35)))
    return room(x * np.sin(PI * np.clip(t / secs, 0, 1)) ** 0.8 * 2.0, 1.8, 1500, 0.36, 18222)[:n]


def wade90(secs=3.2):
    """Out in the fog something the size of the boathouse walks along in the shallow water."""
    r = np.random.default_rng(18230)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for at, g in ((0.10, 0.8), (1.30, 1.0), (2.45, 0.9)):
        put(x, _thud(r, 1.0, 0.7), at, 7.0 * g)
        m = int(SR * 1.0)
        put(x, _slosh(m, r, 160, 900, 1.3)[:m] * np.hanning(m), at + 0.05, 0.8 * g)
    return room(x[:n], 2.4, 1300, 0.45, 18232)[:n]


def roof90(secs=3.0):
    """The springs of a car that carries much more than two."""
    r = np.random.default_rng(18240)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for k, at in enumerate((0.10, 0.62, 1.20, 1.74, 2.32)):
        put(x, _creak(r, 0.42, 210 + 50 * (k % 2)), at, 0.55), put(x, _thud(r, 0.5, 0.25), at + 0.10, 2.2)
    return room(x[:n], 0.8, 2400, 0.18, 18242)[:n]


def torch90(secs=0.5):
    """The switch of a torch."""
    x = np.zeros(int(SR * secs))
    put(x, modes([(1500, 0.8, 50), (2900, 0.7, 65), (620, 0.5, 60)], 0.15, 0.8, 0.5, 18245), 0.04)
    return room(x, 0.6, 4200, 0.12, 18246)[: int(SR * secs)]


CLAWSET = dict(surf90=(surf90, 0.62), low90=(low90, 0.62), lake90=(lake90, 0.5), drive90=(drive90, 0.6), swing90=(swing90, 0.6), slam90=(slam90, 0.85), pin90=(pin90, 0.7), star90=(star90, 0.5), scratch90=(scratch90, 0.7), away90=(away90, 0.85), skid90=(skid90, 0.85),
               tip90=(tip90, 0.7), pass90=(pass90, 0.7), shed90=(shed90, 0.5), ting90=(ting90, 0.6), tock90=(tock90, 0.8), trace90=(trace90, 0.55), grav90=(grav90, 0.65), pat90=(pat90, 0.7), glow90=(glow90, 0.55), wall90=(wall90, 0.75), rip90=(rip90, 0.9), chips90=(chips90, 0.65),
               door90=(door90, 0.75), nail90=(nail90, 0.65), paw90=(paw90, 0.7), thanks90=(thanks90, 0.7), wade90=(wade90, 0.8), roof90=(roof90, 0.7), torch90=(torch90, 0.6))


# ---------------------------------------------------------------- EP91: the teacher
S91 = 0.27
# (eighth, length, midi, force): six to the bar, eight bars; a keyed fiddle in the woods, in three
TUNE91 = [(0, 2, 62, .9), (2, 1, 65, .6), (3, 3, 69, .9), (6, 2, 67, .8), (8, 1, 64, .6), (9, 3, 60, .8), (12, 2, 62, .8), (14, 1, 64, .6), (15, 1, 65, .7), (16, 1, 67, .7), (17, 1, 69, .8), (18, 3, 71, .9), (21, 3, 69, .7),
          (24, 2, 74, .9), (26, 1, 72, .7), (27, 3, 69, .8), (30, 2, 67, .8), (32, 1, 69, .6), (33, 1, 71, .7), (34, 2, 67, .8), (36, 2, 65, .8), (38, 1, 64, .6), (39, 1, 62, .7), (40, 2, 61, .8), (42, 5.7, 62, .9)]
BASS91 = [(38, 50, 57), (36, 48, 55), (38, 50, 57), (43, 50, 59), (38, 50, 57), (43, 50, 55), (45, 52, 57), (38, 50, 57)]


def _bow91(midi, secs, force, seed, slow=0.05):
    """One stroke of a bow; the strings nobody plays go on humming behind it."""
    n = int(SR * (secs + 1.5))
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    f0 = 440 * 2 ** ((midi - 69) / 12)
    f = f0 * (1 + 0.0035 * np.sin(2 * PI * 5.3 * t + r.uniform(0, 6)) * np.clip((t - 0.18) / 0.25, 0, 1) - 0.012 * np.exp(-t / 0.03))
    ph = 2 * PI * np.cumsum(f) / SR
    y = np.zeros(n)
    for h in range(1, 22):
        fh = h * f0
        if fh > 9500:
            break
        body = 0.45 + 1.1 * np.exp(-((fh - 480) / 230) ** 2) + 0.9 * np.exp(-((fh - 1150) / 420) ** 2) + 0.7 * np.exp(-((fh - 2700) / 700) ** 2)
        y += np.sin(h * ph + 1.7 * h) / h ** 0.95 * body
    env = np.minimum(1, t / slow) * np.where(t < secs, 0.86 + 0.14 * np.sin(PI * np.clip(t / secs, 0, 1)), np.exp(-(t - secs) / 0.05))
    y = y * env + 0.35 * band(r.normal(size=n), 1500, 6500) * env * (0.35 + 0.65 * np.exp(-t / 0.05))
    hum = sum(np.sin(2 * PI * f0 * k * t + k) * g for k, g in ((1, 0.5), (2, 0.35), (3, 0.16))) * np.minimum(1, t / 0.12) * np.exp(-np.maximum(0, t - secs) / 0.55) * np.exp(-t / 2.6)
    return (0.42 * y + 0.30 * hum) * force * np.clip((n / SR - t) / 0.1, 0, 1)


def skog91(secs=13.4):
    """Eight bars of 1.62 s from 0.02: the fiddle, a drone in fifths, a soft pluck on one and a foot on three."""
    n = int(SR * secs)
    x = np.zeros(n + 6 * SR)
    for i, (a, d, k, g) in enumerate(TUNE91):
        put(x, _bow91(k, d * S91 * 0.94, g, 18300 + i), 0.02 + a * S91, 0.30)
    r = np.random.default_rng(18330)
    for i, b in enumerate(BASS91):
        for j in (1, 2):
            put(x, _bow91(b[j], 6 * S91 * 0.97, 0.5, 18332 + 3 * i + j, 0.16), 0.02 + 6 * i * S91, 0.085)
        for h, k, g in ((0, b[0], 1.0), (2, b[1], 0.40), (4, b[2], 0.62)):
            put(x, _pizz78(k, g, 18360 + 8 * i + h), 0.02 + (6 * i + h) * S91, 0.34)
        put(x, _thud(r, 0.4, 0.16), 0.02 + (6 * i + 4) * S91, 1.2)
    return room(np.tanh(0.95 * x[:n]), 1.7, 4200, 0.30, 18420)[:n]


def low91(secs=26.6):
    """The same dance, half as fast and an octave down, further in between the trees (bars of 3.24 s)."""
    n = int(SR * secs)
    x = np.zeros(n + 8 * SR)
    q = 2 * S91
    for i, (a, d, k, g) in enumerate(TUNE91):
        put(x, _bow91(k - 12, d * q * 0.98, g, 18430 + i, 0.18), 0.02 + a * q, 0.24)
    for i, b in enumerate(BASS91):
        put(x, _bow91(b[1] - 12, 6 * q * 0.99, 0.7, 18460 + i, 0.5), 0.02 + 6 * i * q, 0.12), put(x, _bow91(b[2] - 12, 6 * q * 0.99, 0.4, 18470 + i, 0.6), 0.02 + 6 * i * q, 0.10)
    return room(np.tanh(1.0 * x[:n]), 3.0, 2100, 0.45, 18480)[:n]


def class91(secs=12.0):
    """A classroom where nobody says anything: the wind in the firs behind the glass, a clock, a bench. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        x = band(r.normal(size=n), 140, 900) * 0.30 * _gust(r, n, 0.35) + band(r.normal(size=n), 50, 180) * 0.35
        for k in range(int(secs + 1)):
            put(x, modes([(1900, 0.6, 90), (3100, 0.4, 120), (820, 0.5, 80)], 0.08, 0.5, 0.4, 18490 + k % 2), k + 0.10, 0.045)
        for at in r.uniform(1.0, secs - 1.5, 3):
            put(x, _creak(r, 0.28, r.uniform(260, 420)), at, 0.05)
        return loop(x, 1.0)
    return wide(one, (18495, 18496))


def firs91(secs=14.0):
    """Tall firs in a mist: a wide slow wind, a woodpecker a long way off, one drop now and then. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        x = (band(r.normal(size=n), 220, 1500) * 0.6 + band(r.normal(size=n), 1500, 4200) * 0.16) * _gust(r, n, 0.3) + band(r.normal(size=n), 50, 200) * 0.25
        q = np.random.default_rng(18501)
        for at in (3.4, 9.7):
            for k in range(11):
                put(x, _wood(q, 0.7 * np.exp(-0.10 * k), 1.35, 0.12), at + 0.055 * k, 0.10)
        for at in r.uniform(0.8, secs - 1, 5):
            put(x, _drop(int(at * 9999) + 5, r.uniform(900, 1700), 0.5), at, 0.06)
        return room(loop(x, 1.0), 2.0, 2600, 0.25, 18502)[: int(SR * secs), 0]
    return wide(one, (18503, 18504))


def hollow91(secs=13.0):
    """Inside her: air that turns round in an old trunk, wood that works, and something that hums. Loop."""
    def one(r):
        n = int(SR * (secs + 1.0))
        t = np.arange(n) / SR
        w = _gust(r, n, 0.45)
        x = band(r.normal(size=n), 62, 98) * 2.2 * w + band(r.normal(size=n), 180, 240) * 0.9 * w + band(r.normal(size=n), 380, 640) * 0.22 * (1 - w)
        x += 0.05 * np.sin(2 * PI * 73.4 * t + 0.6 * np.sin(2 * PI * 0.13 * t)) + 0.03 * np.sin(2 * PI * 110 * t)
        for at in r.uniform(0.5, secs - 1.6, 6):
            put(x, _creak(r, r.uniform(0.4, 1.0), r.uniform(90, 170)), at, 0.16)
        for at in r.uniform(0.5, secs - 1, 3):
            put(x, _drop(int(at * 9999) + 9, r.uniform(500, 900), 0.6), at, 0.14)
        return room(loop(x, 1.0), 1.8, 1500, 0.30, 18510)[: int(SR * secs), 0]
    return wide(one, (18511, 18512))


def chalk91(secs=6.0):
    """Chalk on a board: down strokes that knock, long strokes that hiss, one small squeak."""
    r = np.random.default_rng(18515)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    at, i = 0.0, 0
    while at < secs - 0.35:
        d = r.uniform(0.09, 0.24)
        m = int(SR * d)
        t = np.arange(m) / SR
        y = band(r.normal(size=m), 1700, 6200) * np.sin(PI * np.clip(t / d, 0, 1)) ** 0.6 * r.uniform(0.6, 1.0)
        if i % 9 == 6:
            y = y + 0.16 * np.sin(2 * PI * np.cumsum(2350 + 500 * t / d) / SR) * np.sin(PI * t / d)
        put(x, y, at, 0.9), put(x, modes([(410, 0.8, 60), (980, 0.6, 80), (2300, 0.3, 90)], 0.12, r.uniform(0.4, 0.9), 0.5, 18516 + i % 7), at, 0.5)
        at, i = at + d + r.uniform(0.02, 0.10) + (0.10 if i % 5 == 4 else 0), i + 1
    return room(x[:n], 1.0, 5200, 0.20, 18525)[:n]


def swish91(secs=2.2):
    """A long dress that crosses a floor without a step."""
    r = np.random.default_rng(18528)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 500, 3600) * (0.35 + 0.65 * np.abs(np.sin(2 * PI * 0.85 * t))) * np.sin(PI * np.clip(t / secs, 0, 1)) ** 0.7
    return room(x, 1.0, 3400, 0.22, 18529)[:n]


def drop91(secs=1.9):
    """The chalk: floor (0.05), a hop (0.36), and it rolls away over the joints until 1.4."""
    r = np.random.default_rng(18532)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for at, g in ((0.05, 1.0), (0.355, 0.55), (0.47, 0.25)):
        put(x, modes([(1650, 0.9, 38), (2900, 0.7, 44), (4700, 0.4, 60), (520, 0.4, 60)], 0.25, g, 0.5, int(18533 + 9 * at)), at, 0.7)
    for k in range(17):
        at = 0.52 + 0.050 * k * (1 + 0.012 * k)
        if at < 1.5:
            put(x, modes([(1250 + 90 * (k % 3), 0.7, 70), (2600, 0.4, 90)], 0.08, 0.30 * (1 - k / 19), 0.4, 18540 + k % 5), at, 0.5)
    return room(x[:n], 1.0, 4600, 0.20, 18548)[:n]


def kneel91(secs=1.5):
    """She goes straight down; the cloth comes after her."""
    r = np.random.default_rng(18550)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 260, 2400) * np.sin(PI * np.clip(t / 1.25, 0, 1)) ** 1.2 * 1.2
    put(x, _creak(r, 0.8, 118)[: n - int(0.2 * SR)], 0.18, 0.20), put(x, _thud(r, 0.4, 0.3), 1.02, 2.2)
    return room(x[:n], 0.9, 2800, 0.20, 18552)[:n]


def glass91(secs=2.8):
    """What the glass shows: two bows, very high and very close together."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(18555)
    x = sum(np.sin(2 * PI * f * t + 0.9 * np.sin(2 * PI * v * t)) * g for f, v, g in ((1174.7, 5.1, 1.0), (1244.5, 4.7, 0.8), (2349.3, 5.6, 0.25), (587.3, 4.2, 0.5))) * 0.25 + band(r.normal(size=n), 2200, 7000) * 0.20
    return room(x * np.clip(t / 0.9, 0, 1) ** 1.6 * np.clip((secs - t) / 1.0, 0, 1), 2.2, 5200, 0.45, 18556)[:n]


def owl91(secs=1.8):
    """A very small owl, in a very small room."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(18560)
    for at, d, g in ((0.05, 0.16, 0.7), (0.36, 0.52, 1.0)):
        m = int(SR * d)
        t = np.arange(m) / SR
        f = 610 + 45 * np.sin(PI * t / d) + 5 * np.sin(2 * PI * 11 * t)
        ph = 2 * PI * np.cumsum(f) / SR
        put(x, (np.sin(ph) + 0.10 * np.sin(2 * ph) + 0.10 * band(r.normal(size=m), 400, 1400)) * np.sin(PI * t / d) ** 0.7, at, 0.6 * g)
    return room(x[:n], 0.9, 1700, 0.40, 18562)[:n]


def tail91(secs=1.6):
    """It slides out from under the hem, and the brush at its end taps the floor (0.72, 1.02)."""
    r = np.random.default_rng(18565)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 600, 4200) * np.interp(t, [0, 0.12, 0.45, 0.75, secs], [0, 0.7, 1.0, 0.15, 0])
    for at, g in ((0.72, 1.0), (1.02, 0.6)):
        put(x, _thud(r, g, 0.16), at, 2.6), put(x, band(r.normal(size=int(SR * 0.10)), 900, 5000) * np.exp(-np.arange(int(SR * 0.10)) / SR / 0.03), at, 0.7 * g)
    return room(x[:n], 0.9, 3600, 0.20, 18567)[:n]


def whip91(secs=0.7):
    """And in again, faster than you can say it."""
    r = np.random.default_rng(18570)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 700, 5200) * np.exp(-((t - 0.17) / 0.075) ** 2) * 1.6
    put(x, _thud(r, 0.6, 0.18), 0.27, 3.0)
    return room(x[:n], 0.7, 3800, 0.16, 18571)[:n]


def hush91(secs=1.2):
    """A whole class breathes in, and keeps it."""
    r = np.random.default_rng(18575)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for k in range(6):
        d = r.uniform(0.28, 0.42)
        m = int(SR * d)
        t = np.arange(m) / SR
        f = r.uniform(1100, 1900)
        put(x, (band(r.normal(size=m), f * 0.7, f * 1.5) + 0.5 * band(r.normal(size=m), 3000, 6500)) * (t / d) ** 1.4 * np.clip((d - t) / 0.03, 0, 1), 0.04 + 0.05 * k + r.uniform(0, 0.05), 0.55)
    for at in (0.42, 0.47, 0.55):
        put(x, _thud(r, 0.35, 0.10), at, 1.6)
    return room(x[:n], 0.9, 4200, 0.20, 18577)[:n]


def bow91(secs=3.4):
    """A tree of forty metres takes off its hat: the trunk first, and then everything that hangs on it."""
    r = np.random.default_rng(18580)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.interp(t, [0, 0.4, 1.4, 2.3, secs], [0, 0.35, 1.0, 0.5, 0])
    x = (band(r.normal(size=n), 260, 2400) * 1.2 + band(r.normal(size=n), 2400, 6200) * 0.35) * e
    for k, at in enumerate((0.10, 0.55, 0.98, 1.38, 1.80)):
        put(x, _creak(r, 0.85, 62 + 9 * k)[: n - int(at * SR)], at, 0.75), put(x, _wood(r, 0.6, 0.6), at + 0.1, 0.5)
    return room(x[:n], 2.0, 2400, 0.34, 18582)[:n]


def stare91(secs=2.6):
    """Somebody stops smiling."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(18585)
    tr = 0.55 + 0.45 * np.sin(2 * PI * 13.5 * t)
    x = np.zeros(n)
    for k, m in enumerate((38, 39, 50, 57)):
        y = _bow91(m, secs, 0.8, 18586 + k, 0.7)[:n]
        x += y * 0.30
    x = x * tr * np.clip(t / 0.8, 0, 1) + band(r.normal(size=n), 40, 110) * 1.2 * np.clip(t / 1.4, 0, 1)
    return room(x * np.clip((secs - t) / 0.35, 0, 1), 1.6, 1900, 0.34, 18592)[:n]


def root91(secs=3.0):
    """Desks remember where they come from: fibres that stretch, little cracks, something that winds itself round a boot."""
    r = np.random.default_rng(18600)
    n = int(SR * secs)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    for i in (0, 1):
        q = np.random.default_rng(18601 + i)
        x = band(q.normal(size=n), 300, 1900) * 0.45 * np.interp(t, [0, 0.3, 2.3, secs], [0, 1, 0.9, 0]) * (0.4 + 0.6 * _wav90(q, n, 6))
        for at in np.sort(q.uniform(0.05, secs - 0.5, 9)):
            put(x, _creak(q, q.uniform(0.25, 0.6), q.uniform(120, 330))[: n - int(at * SR)], at, 0.42)
        for at in np.sort(q.uniform(0.05, secs - 0.2, 46)):
            put(x, modes([(q.uniform(700, 2600), 1.0, 70), (q.uniform(300, 700), 0.6, 80)], 0.05, q.uniform(0.2, 0.9), 0.8, int(at * 9999)), at, 0.24)
        out[:, i] = x[:n]
    return np.stack([room(out[:, i], 0.8, 3400, 0.18, 18604 + i)[:n, i] for i in (0, 1)], 1)


def shut91(secs=1.9):
    """The hollow comes over us: air first, then wood (it is dark at 1.55)."""
    r = np.random.default_rng(18610)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 90, 700) * 1.6 * np.clip(t / 1.55, 0, 1) ** 2.2 * np.where(t < 1.56, 1.0, np.exp(-(t - 1.56) / 0.05))
    for k in range(6):
        at = 0.35 + 0.20 * k
        put(x, _creak(r, 0.35, 150 - 12 * k)[: n - int(at * SR)], at, 0.20 + 0.11 * k)
    put(x, _wood(r, 1.0, 0.5, 0.3), 1.55, 2.2), put(x, _thud(r, 1.0, 0.33), 1.55, 11.0)
    return room(np.tanh(x[:n]), 1.1, 1900, 0.26, 18612)[:n]


def blow91(secs=1.6):
    """A breath from a forest, 0.05 to 1.1."""
    r = np.random.default_rng(18615)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.interp(t, [0, 0.05, 0.25, 0.85, 1.15, secs], [0, 0.1, 1.0, 0.8, 0.1, 0])
    x = (band(r.normal(size=n), 420, 1500) + 0.5 * band(r.normal(size=n), 1500, 5200)) * e
    return room(x, 1.4, 3600, 0.26, 18616)[:n]


def sprout91(secs=1.5):
    """Two leaves open on a pencil."""
    r = np.random.default_rng(18620)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for k, (at, m) in enumerate(((0.05, 74), (0.19, 81), (0.36, 86), (0.60, 93))):
        put(x, _nylon(m, 0.7, 0.6, 18621 + k), at, 0.35)
    for at in (0.10, 0.22, 0.31, 0.44, 0.52):
        put(x, _creak(r, 0.10, 900 + 300 * r.random())[: int(SR * 0.4)], at, 0.18)
    return room(x[:n], 1.5, 5200, 0.34, 18628)[:n]


def pencil91(secs=2.7):
    """A pencil that knows all the answers: it does not stop once."""
    r = np.random.default_rng(18630)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    at = 0.02
    while at < secs - 0.2:
        d = r.uniform(0.045, 0.10)
        m = int(SR * d)
        t = np.arange(m) / SR
        put(x, band(r.normal(size=m), 1400, 5600) * np.sin(PI * t / d) ** 0.8, at, 0.8 * r.uniform(0.6, 1.0)), put(x, _wood(r, 0.16, 1.5, 0.08), at, 0.35)
        at += d + r.uniform(0.012, 0.035)
    return room(x[:n], 0.6, 4600, 0.12, 18631)[:n]


def turn91(secs=2.6):
    """The dress goes round, and there is light where there should be buttons."""
    r = np.random.default_rng(18635)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 420, 3000) * np.exp(-((t - 0.62) / 0.36) ** 2) * 0.9
    g = np.clip((t - 0.55) / 1.3, 0, 1) ** 1.5 * np.clip((secs - t) / 0.4, 0, 1)
    x += g * sum(np.sin(2 * PI * f * t + 0.5 * np.sin(2 * PI * v * t)) * a for f, v, a in ((146.8, 3.1, 0.5), (220.0, 3.7, 0.4), (349.2, 4.3, 0.25), (587.3, 4.9, 0.15))) * 0.5
    put(x, _creak(r, 0.8, 96)[: n - int(0.75 * SR)], 0.75, 0.35)
    return room(x[:n], 1.8, 2800, 0.36, 18637)[:n]


def gape91(secs=3.0):
    """It is bigger on the inside: the room we are in goes away."""
    r = np.random.default_rng(18640)
    n = int(SR * secs)
    t = np.arange(n) / SR
    u = np.clip(t / 2.2, 0, 1)
    x = band(r.normal(size=n), 70, 420) * 1.5 * u ** 1.6 + band(r.normal(size=n), 420, 1100) * 0.35 * u ** 2
    for k, m in enumerate((38, 45, 53, 62)):
        x += _bow91(m, secs, 0.7, 18641 + k, 1.4)[:n] * 0.16 * u
    for k in range(5):
        at = 0.3 + 0.42 * k
        put(x, _creak(r, 0.7, 130 - 14 * k)[: n - int(at * SR)], at, 0.30)
    return room(x[:n] * np.clip((secs - t) / 0.35, 0, 1), 2.6, 1900, 0.42, 18646)[:n]


def heads91(secs=1.4):
    """Eight small chairs, all at the same time."""
    r = np.random.default_rng(18650)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for k in range(8):
        put(x, _creak(r, 0.42, r.uniform(180, 420)), 0.05 + r.uniform(0, 0.10), 0.36), put(x, _wood(r, 0.35, r.uniform(0.9, 1.5), 0.2), 0.42 + r.uniform(0, 0.05), 0.36)
    return room(x[:n], 1.4, 2400, 0.32, 18652)[:n]


def arms91(secs=1.9):
    """Every hand in the room goes up, and none of them wanted to."""
    n = int(SR * secs)
    out = np.zeros((n, 2))
    for i in (0, 1):
        r = np.random.default_rng(18655 + i)
        x = np.zeros(n + SR)
        for k, at in enumerate((0.05, 0.16, 0.24, 0.35)):
            put(x, _creak(r, 0.62, r.uniform(140, 260)), at, 0.55), put(x, band(r.normal(size=int(SR * 0.6)), 500, 3200) * np.hanning(int(SR * 0.6)), at, 0.45)
            for j in range(7):
                put(x, _wood(r, 0.35, r.uniform(1.0, 1.8), 0.1), at + 0.08 * j + r.uniform(0, 0.03), 0.45)
        out[:, i] = room(x[:n], 1.0, 3000, 0.22, 18658 + i)[:n, i]
    return out


def twig91(secs=2.2):
    """It pulls a little more: 0.05, 0.42, 0.80, 1.25."""
    r = np.random.default_rng(18662)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for at, g in ((0.05, 0.8), (0.42, 0.6), (0.80, 1.0), (1.25, 0.7)):
        put(x, _creak(r, 0.32, 230 + 60 * r.random()), at, 0.7 * g), put(x, _wood(r, 0.4 * g, 1.6, 0.12), at + 0.06, 0.6), put(x, _wood(r, 0.3 * g, 1.3, 0.12), at + 0.17, 0.5)
    return room(x[:n], 0.8, 3400, 0.18, 18664)[:n]


def down91(secs=1.6):
    """The twig lets go, turn by turn, and a hand comes home to its desk (0.85)."""
    r = np.random.default_rng(18668)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for k in range(6):
        put(x, _wood(r, 0.45 - 0.05 * k, 1.7 - 0.12 * k, 0.12), 0.05 + 0.105 * k, 0.55), put(x, _creak(r, 0.14, 420 - 30 * k), 0.05 + 0.105 * k, 0.30)
    put(x, _thud(r, 0.6, 0.18), 0.85, 4.0), put(x, _wood(r, 0.35, 0.9, 0.2), 0.85, 0.5)
    return room(x[:n], 0.9, 3000, 0.20, 18670)[:n]


def eager91(secs=2.6):
    """Oskar cannot sit still. He never could. His bench knows it."""
    r = np.random.default_rng(18675)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for k in range(9):
        at = 0.05 + 0.33 * k * 0.86
        put(x, _wood(r, 0.55, 0.8 + 0.15 * (k % 2), 0.2), at, 0.65), put(x, _creak(r, 0.16, 520 + 120 * (k % 2)), at + 0.06, 0.35)
        put(x, band(r.normal(size=int(SR * 0.16)), 700, 3600) * np.hanning(int(SR * 0.16)), at + 0.1, 0.35)
    return room(x[:n], 0.8, 3400, 0.18, 18677)[:n]


def roll91(secs=1.7):
    """What is left on his desk: a pencil that still rolls, and stops."""
    r = np.random.default_rng(18680)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    at = 0.03
    for k in range(20):
        put(x, modes([(860 + 60 * (k % 2), 0.8, 70), (1700, 0.4, 90), (420, 0.4, 80)], 0.08, 0.7 * np.exp(-0.07 * k), 0.4, 18681 + k % 6), at, 0.5)
        at += 0.040 * (1 + 0.075 * k)
        if at > 1.35:
            break
    return room(x[:n], 1.2, 3400, 0.28, 18690)[:n]


def nod91(secs=0.9):
    """He nods. There is a small sound to it, as if a door in him moved."""
    r = np.random.default_rng(18695)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _creak(r, 0.24, 300), 0.03, 0.55), put(x, _wood(r, 0.5, 1.2, 0.2), 0.27, 0.7), put(x, _creak(r, 0.20, 340), 0.36, 0.40), put(x, _wood(r, 0.3, 1.4, 0.2), 0.58, 0.5)
    return room(x[:n], 0.7, 2600, 0.20, 18697)[:n]


def door91(secs=1.9):
    """The classroom door: it opens by itself (0.05 to 0.6)."""
    r = np.random.default_rng(18700)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _iron(r, 0.4, 0.2, 1.5), 0.04, 0.5), put(x, _hinge(r, 0.62, 310, 420, 0.7), 0.08, 0.5)
    return room(x[:n], 1.0, 3400, 0.22, 18702)[:n]


SKOGSET = {"skog91": (skog91, 0.80), "low91": (low91, 0.80), "class91": (class91, 0.60), "firs91": (firs91, 0.65), "hollow91": (hollow91, 0.75), "chalk91": (chalk91, 0.75), "swish91": (swish91, 0.60), "drop91": (drop91, 0.80), "kneel91": (kneel91, 0.70),
           "glass91": (glass91, 0.70), "owl91": (owl91, 0.70), "tail91": (tail91, 0.75), "whip91": (whip91, 0.80), "hush91": (hush91, 0.75), "bow91": (bow91, 0.85), "stare91": (stare91, 0.80), "root91": (root91, 0.85), "shut91": (shut91, 0.95),
           "blow91": (blow91, 0.75), "sprout91": (sprout91, 0.75), "pencil91": (pencil91, 0.70), "turn91": (turn91, 0.80), "gape91": (gape91, 0.85), "heads91": (heads91, 0.80), "arms91": (arms91, 0.85), "twig91": (twig91, 0.80), "down91": (down91, 0.80),
           "eager91": (eager91, 0.80), "roll91": (roll91, 0.75), "nod91": (nod91, 0.75), "door91": (door91, 0.75)}


# ---------------------------------------------------------------- EP92: the lion and the drum
B92 = 0.50                                                      # a beat in the street (nianbeat.STREET)
# (beat, length, midi, force): four to the bar, eight bars, five notes; a plucked string
TUNE92 = [(0, 1, 67, .9), (1, .5, 69, .6), (1.5, .5, 71, .7), (2, 1.5, 74, .9), (3.5, .5, 71, .6), (4, 1, 69, .8), (5, 1, 67, .7), (6, 2, 64, .8), (8, 1, 62, .8), (9, .5, 64, .6), (9.5, .5, 67, .7), (10, 1, 69, .8), (11, 1, 71, .7),
          (12, 3, 69, .9), (15, 1, 67, .5), (16, 1, 71, .9), (17, .5, 74, .7), (17.5, .5, 76, .8), (18, 1.5, 79, .9), (19.5, .5, 76, .6), (20, 1, 74, .8), (21, 1, 71, .7), (22, 2, 69, .8), (24, 1, 67, .8), (25, .5, 69, .6),
          (25.5, .5, 71, .7), (26, 1, 69, .7), (27, 1, 64, .7), (28, 3, 67, .9)]
BASS92 = [(43, 55), (40, 52), (38, 50), (45, 57), (43, 55), (38, 50), (36, 52), (43, 55)]


def _zith92(midi, secs, force, seed, bend=0.0):
    """A long silk string, plucked and pressed a little."""
    n = int(SR * (secs + 1.8))
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    f0 = 440 * 2 ** ((midi - 69) / 12)
    f = f0 * (1 + bend * 0.059 * (1 - np.exp(-np.maximum(0, t - 0.10) / 0.06)) + 0.0030 * np.sin(2 * PI * 5.6 * t) * np.clip((t - 0.22) / 0.2, 0, 1) + 0.006 * np.exp(-t / 0.02))
    ph = 2 * PI * np.cumsum(f) / SR
    y = np.zeros(n)
    for h in range(1, 26):
        if h * f0 > 11000:
            break
        y += np.sin(h * ph * (1 + 0.00006 * h * h) + h) * abs(np.sin(PI * h * 0.137)) / h ** 0.72 * np.exp(-t * (0.9 + 0.42 * h * (f0 / 300) ** 0.4))
    y += 0.5 * band(r.normal(size=n), 1800, 7000) * np.exp(-t / 0.006)
    return y * force * np.minimum(1, t / 0.0015) * np.where(t < secs, 1, np.exp(-(t - secs) / 0.28)) * np.clip((n / SR - t) / 0.2, 0, 1)


def zith92(secs=16.4):
    """Eight bars of 2.0 s from 0.02."""
    n = int(SR * secs)
    x = np.zeros(n + 6 * SR)
    for i, (a, d, k, g) in enumerate(TUNE92):
        put(x, _zith92(k, d * B92, g, 18800 + i, 0.0), 0.02 + a * B92, 0.42)
        if d >= 2:
            put(x, _zith92(k - 12, d * B92, g * 0.5, 18840 + i), 0.02 + a * B92 + 0.012, 0.30)
    for i, (a, b) in enumerate(BASS92):
        for q, k, g in ((0, a, 1.0), (1.5, b, 0.45), (2, b, 0.6), (3, a + 12, 0.35)):
            put(x, _zith92(k, 0.9, g, 18870 + 4 * i + int(q)), 0.02 + (4 * i + q) * B92, 0.34)
    return room(np.tanh(0.9 * x[:n]), 1.5, 5200, 0.26, 18910)[:n]


def low92(secs=18.6):
    """The first half of it, an octave down, on the beat of the night: four bars of 4.48 s from 0.02."""
    n = int(SR * secs)
    x = np.zeros(n + 8 * SR)
    q = 1.12
    for i, (a, d, k, g) in enumerate(TUNE92[:15]):
        put(x, _zith92(k - 12 - (1 if (k % 12) in (11, 4) else 0), d * q, g, 18920 + i, 0.4 * (d > 1.4)), 0.02 + a * q, 0.40)
    for i, (a, b) in enumerate(BASS92[:4]):
        for m, g in ((a - 5, 0.12), (a + 2, 0.09)):
            put(x, _bow91(m, 4 * q, 0.7, 18940 + 3 * i + (m % 3), 1.1), 0.02 + 4 * i * q, g)
    return room(np.tanh(1.0 * x[:n]), 3.0, 2300, 0.44, 18960)[:n]


def _drum92(r, force, hand):
    """One stroke on a drum as big as a bucket: skin, wood, stick."""
    n = int(SR * 0.85)
    t = np.arange(n) / SR
    f = (104 if hand else 109) * (1 + 0.42 * np.exp(-t / 0.018) + 0.05 * force)
    y = np.sin(2 * PI * np.cumsum(f) / SR) * np.exp(-t / 0.150) * 1.0
    for m, g, d in ((1.59, 0.52, 0.085), (2.14, 0.40, 0.065), (2.65, 0.25, 0.05), (3.16, 0.20, 0.045), (4.15, 0.12, 0.03)):
        y += np.sin(2 * PI * 107 * m * t + r.uniform(0, 6)) * np.exp(-t / d) * g * (0.5 + 0.5 * force)
    y += 0.9 * band(r.normal(size=n), 500, 2200) * np.exp(-t / 0.010) * force + 0.8 * band(r.normal(size=n), 2200, 7500) * np.exp(-t / 0.004) * force
    y += 0.10 * np.sin(2 * PI * 415 * t) * np.exp(-t / 0.05)
    return y * np.minimum(1, t / 0.0008) * force ** 1.15


def drum92(secs=None):
    """The whole evening of the drum, second by second as in the picture (nianbeat.hits)."""
    import nianbeat as NB
    secs = NB.marks()["end"] + 0.6
    n = int(SR * secs)
    r = np.random.default_rng(18970)
    wet = [np.zeros(n + 3 * SR) for _ in range(3)]              # in a room, in the street, in the hall
    q = NB.marks()
    for t, h, f in NB.hits():
        k = 0 if (t < q["a2"] or t > q["g1"] - 1) else (2 if t < q["b1"] - 1 else 1)
        put(wet[k], _drum92(r, f * (0.93 + 0.14 * r.random()), h), t + 0.002, (0.62, 1.0, 1.0)[k])
    return room(wet[0][:n], 0.8, 2600, 0.20, 18971)[:n] + room(wet[1][:n], 1.3, 4600, 0.24, 18972)[:n] + room(wet[2][:n], 1.5, 4200, 0.34, 18973)[:n]


def paws92(secs=None):
    """What dances to it: a very heavy thing that comes down softly, claws, fur. Stone in the street, boards at night."""
    import nianbeat as NB
    q, p = NB.marks(), NB.parts()
    secs = q["end"] + 0.6
    n = int(SR * secs)
    r = np.random.default_rng(18980)
    x, y = np.zeros(n + 3 * SR), np.zeros(n + 3 * SR)

    def foot(boards, g):
        m = int(SR * 0.6)
        t = np.arange(m) / SR
        a = np.sin(2 * PI * np.cumsum((58 if boards else 66) * (1 + 0.5 * np.exp(-t / 0.03))) / SR) * np.exp(-t / 0.10)
        a += 5.0 * band(r.normal(size=m), 90, 420) * np.exp(-t / 0.05) + 1.1 * band(r.normal(size=m), 900, 4200) * np.exp(-((t - 0.05) / 0.05) ** 2)
        if boards:
            a[: int(0.45 * SR)] += _creak(r, 0.4, 150 + 60 * r.random())[: int(0.45 * SR)][: m] * 0.30 * (r.random() < 0.45) if m >= int(0.45 * SR) else 0
        for k in range(r.integers(2, 5)):                       # claws
            put(a, modes([(2600 * r.uniform(0.8, 1.4), 0.5, 0.006), (4800 * r.uniform(0.8, 1.3), 0.4, 0.004)], 0.05, 1, 0.4, int(r.integers(1, 9999))), 0.012 + 0.016 * k, 0.55 if boards else 0.8)
        return a * g
    for t0, t1, boards in ((0.0, p["hook"][1], 1), (q["looked"], q["cousins2"] + 1.0, 0), (p["on"][0], q["looked2"], 0), (q["sped"], q["broke"] + 0.3, 0), (q["g1"] - 0.10, q["end"] + 0.3, 1)):
        a, b = NB.phase(t0 + 1e-3), NB.phase(min(t1, q["end"]) - 1e-3)
        for k in range(int(np.ceil(a)), int(np.floor(b)) + 1):
            lo, hi = t0, min(t1, q["end"])
            for _ in range(40):
                m = (lo + hi) / 2
                lo, hi = (m, hi) if NB.phase(m) < k else (lo, m)
            put(x if boards else y, foot(boards, 0.75 + 0.25 * (k % 2)), lo)
    if q["end"]:
        put(x, foot(1, 0.8), 0.0)
    return room(x[:n], 0.7, 2000, 0.22, 18981)[:n] + room(y[:n], 1.2, 3600, 0.20, 18982)[:n]


def clap92(secs=None):
    """The neighbours clap along."""
    import nianbeat as NB
    q = NB.marks()
    secs = q["end"] + 0.6
    n = int(SR * secs)
    r = np.random.default_rng(18990)
    x = np.zeros((n + 2 * SR, 2))
    for t0, t1 in ((q["b1"] - 0.25, q["didnt"] - 0.3), (q["kept1"] - 0.6, q["looked2"] + 0.2), (q["sped"] + 0.1, q["broke"])):
        a, b = NB.phase(t0), NB.phase(t1 - 1e-3)
        for k in range(int(np.ceil(a)), int(np.floor(b)) + 1):
            lo, hi = t0, t1
            for _ in range(40):
                m = (lo + hi) / 2
                lo, hi = (m, hi) if NB.phase(m) < k else (lo, m)
            for _ in range(5):
                m = int(SR * 0.09)
                t = np.arange(m) / SR
                f = r.uniform(900, 1700)
                c = band(r.normal(size=m), f * 0.6, f * 1.7) * np.exp(-t / 0.012) * r.uniform(0.5, 1.0)
                at, pn = lo + abs(r.normal()) * 0.018, r.uniform(0.25, 0.75)
                i = int(at * SR)
                x[i:i + m, 0] += c * (1 - pn)
                x[i:i + m, 1] += c * pn
    y = room(x[:n].mean(1), 1.1, 5200, 0.30, 18991)[:n]
    return 0.6 * x[:n] + 0.8 * y


def _cymb92(r, secs, force):
    """Two small cymbals."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for _ in range(46):
        f = 900 * 2 ** r.uniform(0, 3.3)
        y += np.sin(2 * PI * f * t + r.uniform(0, 6)) * np.exp(-t / (0.10 + 0.55 * r.random())) * r.uniform(0.2, 1) / 9
    return (y + 0.5 * band(r.normal(size=n), 3000, 11000) * np.exp(-t / 0.16)) * force * np.clip((secs - t) / 0.05, 0, 1)


def _gong92(r, secs, hz, force):
    """A gong whose note climbs a little."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for m, g, d in ((1, 1, 2.2), (1.51, .5, 1.5), (2.02, .7, 1.2), (2.74, .5, 0.9), (3.4, .35, 0.7), (4.6, .3, 0.5), (6.1, .2, 0.35)):
        f = hz * m * (1 + 0.045 * (1 - np.exp(-t / 0.25)))
        y += np.sin(2 * PI * np.cumsum(f) / SR + m) * np.exp(-t / d) * g * (1 - np.exp(-t / (0.004 + 0.02 * m)))
    return y * force * np.clip((secs - t) / 0.2, 0, 1)


def street92(secs=13.0):
    """New Year's Day: people, a kettle of noise two streets away, crackers behind the roofs. Loop."""
    def one(r):
        n = int(SR * (secs + 1))
        x = 0.9 * _kids72(r, n, 5, 0.35) + 0.8 * band(r.normal(size=n), 180, 900) * _gust(r, n, 0.55) * 0.35
        far = np.zeros(n + 3 * SR)
        for k in range(int(secs / 0.46)):                       # another lion, somewhere
            put(far, _cymb92(r, 0.5, 0.5 if k % 4 else 0.9), 0.1 + 0.46 * k, 0.5)
            put(far, _drum92(r, 0.6 if k % 2 else 0.9, k % 2), 0.1 + 0.46 * k, 0.6)
            if k % 8 == 0:
                put(far, _gong92(r, 1.6, 310, 0.8), 0.1 + 0.46 * k, 0.5)
        for at in (2.6, 9.1):                                   # and crackers
            for _ in range(60):
                put(far, band(r.normal(size=900), 400, 5000) * np.exp(-np.arange(900) / 120), at + r.random() * 1.3, r.uniform(0.3, 1.0))
        return x[:n] + 0.55 * band(far[:n], 120, 1700)
    y = wide(one, (19000, 19001))
    return loop(room(y.mean(1), 1.8, 3000, 0.35, 19002)[:len(y)] * 0.5 + 0.6 * y, 1.0)


def crack92(secs=2.8):
    """A string of crackers goes off in front of the door, 0.05 to 1.9."""
    r = np.random.default_rng(19010)
    n = int(SR * secs)
    x = np.zeros((n + SR, 2))
    for k in range(120):
        at = 0.05 + 1.9 * (k / 120) + r.uniform(-0.02, 0.02)
        m = int(SR * 0.09)
        t = np.arange(m) / SR
        g = r.uniform(0.35, 1.0) * (1.6 if r.random() < 0.06 else 1)
        c = (band(r.normal(size=m), 250, 8000) * np.exp(-t / 0.004) * 1.6 + band(r.normal(size=m), 120, 700) * np.exp(-t / 0.018) * 2.0) * g
        i, pn = int(max(0, at) * SR), r.uniform(0.3, 0.7)
        x[i:i + m, 0] += c * (1 - pn)
        x[i:i + m, 1] += c * pn
    return np.tanh(1.3 * x[:n]) + 0.6 * room(x[:n].mean(1), 1.7, 5200, 0.6, 19011)[:n]


def give92(secs=1.8):
    """A drum changes hands: it hums, a strap, a wooden ring."""
    r = np.random.default_rng(19020)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _drum92(r, 0.30, 1), 0.10, 1.0), put(x, _wood(r, 0.30, 0.9, 0.3), 0.12, 0.6)
    t = np.arange(int(SR * 0.5)) / SR
    put(x, band(r.normal(size=len(t)), 700, 3200) * np.sin(PI * t / 0.5) ** 2, 0.55, 0.45), put(x, _drum92(r, 0.38, 0), 0.98, 1.0)
    return room(x[:n], 1.2, 3600, 0.26, 19021)[:n]


def ribbon92(secs=1.1):
    """A silk ribbon is pulled tight."""
    r = np.random.default_rng(19025)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 1400, 7500) * (np.exp(-((t - 0.22) / 0.10) ** 2) + 0.7 * np.exp(-((t - 0.50) / 0.07) ** 2)) * (0.7 + 0.3 * np.sin(2 * PI * 62 * t))
    put(x, _thud(r, 0.4, 0.10), 0.56, 2.0)
    return room(x[:n], 1.0, 5000, 0.2, 19026)[:n]


def lid92(secs=0.7):
    """A wooden eyelid falls shut."""
    r = np.random.default_rng(19030)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _wood(r, 0.9, 1.5, 0.3), 0.03, 1.0), put(x, _wood(r, 0.35, 1.7, 0.3), 0.115, 1.0), put(x, _creak(r, 0.3, 420)[: int(0.3 * SR)], 0.16, 0.18)
    return room(x[:n], 0.9, 4600, 0.22, 19031)[:n]


def bells92(secs=6.0):
    """Bells on a costume that walks, cloth, sneakers. Loop."""
    r = np.random.default_rng(19040)
    n = int(SR * (secs + 0.5))
    x = np.zeros(n + SR)
    for k in range(int((secs + 0.5) / B92)):
        for j in range(5):
            f = r.uniform(3300, 6200)
            put(x, modes([(f, 1, 0.05), (f * 1.52, 0.6, 0.03), (f * 2.1, 0.3, 0.02)], 0.25, 1, 0.1, int(r.integers(1, 9999))), 0.02 + k * B92 + r.uniform(0, 0.12), r.uniform(0.15, 0.5))
        m = int(SR * 0.22)
        t = np.arange(m) / SR
        put(x, band(r.normal(size=m), 500, 3000) * np.sin(PI * t / 0.22) ** 2, k * B92 + 0.10, 0.7), put(x, _thud(r, 0.35, 0.08), 0.02 + k * B92, 1.6)
    return loop(room(x[:n], 1.0, 5200, 0.2, 19041)[:n], 0.5)


def chew92(secs=1.9):
    """Lettuce, by a mouth as wide as a door. Three times a second from 0.05."""
    r = np.random.default_rng(19050)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for k in range(5):
        at = 0.05 + k / 3.1
        for _ in range(26):
            m = int(SR * r.uniform(0.008, 0.03))
            f = r.uniform(900, 4200)
            put(x, band(r.normal(size=m), f * 0.6, min(16000, f * 2.2)) * np.exp(-np.arange(m) / (m * 0.3)), at + abs(r.normal()) * 0.05, r.uniform(0.3, 1.1))
        put(x, _squash(r, 0.20, 0.5)[: int(0.2 * SR)], at + 0.03, 0.5), put(x, _wood(r, 0.28, 0.8, 0.2), at + 0.085, 0.7)
    return room(x[:n], 0.8, 5200, 0.12, 19051)[:n]


def spit92(secs=1.7):
    """Pfff: a whole lettuce comes back, 0.05; it rains down, 0.4 to 1.3."""
    r = np.random.default_rng(19060)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 600, 6000) * np.exp(-((t - 0.13) / 0.07) ** 2) * 1.6 + band(r.normal(size=n), 150, 700) * np.exp(-((t - 0.10) / 0.05) ** 2) * 2.2
    x = np.concatenate([x, np.zeros(SR)])
    for _ in range(34):
        m = int(SR * 0.05)
        put(x, band(r.normal(size=m), 900, 5200) * np.exp(-np.arange(m) / (m * 0.25)), 0.32 + r.random() * 1.0, r.uniform(0.15, 0.7))
    return room(x[:n], 1.0, 5000, 0.18, 19061)[:n]


def gulp92(secs=1.7):
    """It swallows. 0.10; the lump arrives at 0.95."""
    r = np.random.default_rng(19070)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    m = int(SR * 0.34)
    t = np.arange(m) / SR
    f = np.interp(t, [0, 0.07, 0.16, 0.34], [150, 95, 230, 70])
    put(x, np.sin(2 * PI * np.cumsum(f) / SR) * np.interp(t, [0, 0.02, 0.10, 0.14, 0.2, 0.34], [0, 1, 0.7, 0.2, 0.9, 0]) + 0.8 * band(r.normal(size=m), 250, 1100) * np.exp(-((t - 0.13) / 0.03) ** 2), 0.10, 1.2)
    m = int(SR * 0.7)
    t = np.arange(m) / SR
    put(x, 2.2 * band(r.normal(size=m), 90, 420) * np.sin(PI * t / 0.7) ** 2 * (0.6 + 0.4 * np.sin(2 * PI * 13 * t)), 0.36, 0.8), put(x, _thud(r, 0.9, 0.3), 0.97, 5.0)
    return room(x[:n], 1.0, 2200, 0.16, 19071)[:n]


def hush92(secs=2.2):
    """The street goes away: everything is drawn out of the air, 0.0 to 0.9, and stays out."""
    r = np.random.default_rng(19080)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 200, 2600) * np.clip(t / 0.85, 0, 1) ** 2.2 * (t < 0.86) + 0.0
    y = room(x, 1.8, 1700, 0.45, 19081)[:n]
    s = sum(np.sin(2 * PI * f * t) * g for f, g in ((49.0, 1.0), (73.6, 0.5), (98.3, 0.3))) * np.exp(-((t - 0.95) / 0.5) ** 2)
    return y * 0.9 + 0.5 * np.stack([s, s], 1)


def eat92(secs=2.4):
    """Two cousins and a bowl: a chopstick, a slurp, a mouth full."""
    r = np.random.default_rng(19090)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _clink(r, 0.5), 0.05, 0.6), put(x, _clink(r, 0.35), 0.20, 0.5)
    m = int(SR * 0.42)
    t = np.arange(m) / SR
    put(x, band(r.normal(size=m), 900, 3800) * np.sin(PI * t / 0.42) ** 1 * (0.55 + 0.45 * np.sin(2 * PI * 27 * t)), 0.55, 0.6)
    for k in range(4):
        put(x, _squash(r, 0.16, 0.35)[: int(0.16 * SR)], 1.12 + 0.27 * k, 0.5)
    return room(x[:n], 0.9, 4600, 0.18, 19091)[:n]


def snap92(secs=1.9):
    """The stick: crack at 0.03; the end of it on the stones at 0.62, 0.80, 0.90."""
    r = np.random.default_rng(19100)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    m = int(SR * 0.12)
    t = np.arange(m) / SR
    put(x, band(r.normal(size=m), 600, 9000) * np.exp(-t / 0.006) * 2.2 + band(r.normal(size=m), 300, 1500) * np.exp(-t / 0.02) * 1.6, 0.03, 1.0), put(x, _wood(r, 1.0, 1.35, 0.3), 0.032, 1.0)
    for at, g in ((0.62, 0.7), (0.80, 0.4), (0.90, 0.28), (0.97, 0.18), (1.02, 0.12)):
        put(x, _wood(r, g, 1.7 + 0.1 * r.random(), 0.2), at, 1.0)
    return room(x[:n], 1.3, 5000, 0.26, 19101)[:n]


def huff92(secs=2.8):
    """A breath from something with a chest like a cupboard: in, and slowly out. 0.05 to 2.4."""
    r = np.random.default_rng(19110)
    n = int(SR * secs)
    t = np.arange(n) / SR
    i, o = np.interp(t, [0, 0.05, 0.45, 0.80, 0.95], [0, 0, 0.6, 0.5, 0]), np.interp(t, [0, 1.0, 1.2, 1.7, 2.45, secs], [0, 0, 1.0, 0.7, 0.06, 0])
    x = band(r.normal(size=n), 220, 900) * i + band(r.normal(size=n), 130, 620) * o * 1.5 + 0.25 * band(r.normal(size=n), 900, 3000) * (i + o)
    x *= 1 + 0.35 * np.sin(2 * PI * 31 * t + 2 * np.sin(2 * PI * 3 * t)) * o
    return room(x, 1.1, 2200, 0.2, 19111)[:n]


def bow92(secs=1.5):
    """Three hundred pounds of hair bends down, 0.05 to 0.6, and gets up again."""
    r = np.random.default_rng(19120)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 260, 2300) * (np.exp(-((t - 0.20) / 0.12) ** 2) + 0.55 * np.exp(-((t - 0.72) / 0.16) ** 2)) * 1.4
    put(x, _thud(r, 0.8, 0.25), 0.27, 4.0)
    return room(x, 1.1, 2800, 0.2, 19121)[:n]


def gone92(secs=3.2):
    """Smoke and paper turn round once and are only paper. 0.0 to 2.4."""
    r = np.random.default_rng(19130)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.interp(t, [0, 0.35, 0.8, 2.2, secs], [0, 1.0, 0.75, 0.12, 0])
    x = band(r.normal(size=n), 250, 1700) * e * (0.7 + 0.3 * np.sin(2 * PI * 2.1 * t)) * 1.1
    x = np.concatenate([x, np.zeros(SR)])
    for _ in range(150):
        m = int(SR * r.uniform(0.01, 0.03))
        put(x, band(r.normal(size=m), 2200, 9000) * np.exp(-np.arange(m) / (m * 0.3)), 0.15 + 2.7 * r.random() ** 1.2, r.uniform(0.08, 0.4))
    return room(x[:n], 1.8, 4200, 0.32, 19131)[:n]


def dusk92(secs=14.0):
    """The street after the feast: a little wind, paper on the stones, a broom two doors on. Loop."""
    def one(r):
        n = int(SR * (secs + 1))
        x = band(r.normal(size=n), 140, 620) * _gust(r, n, 0.4) * 0.7 + 0.12 * band(r.normal(size=n), 900, 3800) * _gust(r, n, 0.15)
        x = np.concatenate([x, np.zeros(SR)])
        for k in range(26):
            m = int(SR * r.uniform(0.02, 0.06))
            put(x, band(r.normal(size=m), 1500, 6000) * np.exp(-np.arange(m) / (m * 0.3)), r.uniform(0, secs), r.uniform(0.05, 0.22))
        return x[:n]
    return loop(wide(one, (19140, 19141)), 1.0)


def lant92(secs=4.4):
    """One string of lanterns after another begins to swing, nearer every time."""
    r = np.random.default_rng(19150)
    n = int(SR * secs)
    x = np.zeros(n + 2 * SR)
    for k, at in enumerate((0.10, 0.75, 1.35, 1.90, 2.40, 2.85, 3.25)):
        g = 0.25 + 0.11 * k
        put(x, _creak(r, 0.42, 520 - 22 * k)[: int(0.8 * SR)], at, 0.34 * g)
        m = int(SR * 0.55)
        t = np.arange(m) / SR
        put(x, band(r.normal(size=m), 500, 3600) * np.exp(-((t - 0.16) / 0.10) ** 2), at, 0.9 * g)
        for j in range(4):
            f = r.uniform(2600, 4300)
            put(x, modes([(f, 1, 0.09), (f * 2.3, 0.4, 0.04)], 0.4, 1, 0, int(r.integers(1, 9999))), at + 0.08 + 0.07 * j, 0.10 * g)
    return room(x[:n], 1.6, 3600, 0.34, 19151)[:n]


def stone92(secs=5.4):
    """Boots on flat stones, in no hurry."""
    r = np.random.default_rng(19160)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for k in range(int((secs - 0.3) / 0.56)):
        put(x, _step89(19161 + k, 0.8 + 0.2 * (k % 2)), 0.06 + 0.56 * k, 0.9)
    return room(x[:n], 1.4, 3600, 0.26, 19180)[:n]


def rise92(secs=5.0):
    """It has been there the whole time. Two low strings that lean on each other; it opens at 1.6."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(19190)
    x = np.zeros(n)
    for k, (m, g) in enumerate(((31, 1.0), (38, 0.6), (44, 0.55), (50, 0.25))):
        x += _bow91(m, secs, 0.7, 19191 + k, 1.2)[:n] * g * np.interp(t, [0, 0.3 + 0.35 * k, 1.7, secs], [0, 0.1, 1.0, 0.8])
    x = np.concatenate([0.34 * x + 0.9 * band(r.normal(size=n), 60, 240) * np.interp(t, [0, 1.6, 2.2, secs], [0, 1.0, 0.5, 0.3]), np.zeros(SR)])
    put(x, _gong92(r, 3.0, 92, 0.9), 1.6, 0.55)
    return room(x[:n] * np.clip((secs - t) / 0.4, 0, 1), 2.6, 1700, 0.4, 19196)[:n]


def home92(secs=14.0):
    """A flat at night: a lamp hums in the hall, a pipe, the building. Loop."""
    def one(r):
        n = int(SR * (secs + 1))
        t = np.arange(n) / SR
        x = 0.05 * sum(np.sin(2 * PI * 120 * k * t + k) / k for k in (1, 2, 3, 5)) + 0.7 * band(r.normal(size=n), 60, 300) * _gust(r, n, 0.6) * 0.5 + 0.05 * band(r.normal(size=n), 800, 2600)
        x = np.concatenate([x, np.zeros(SR)])
        for at in (3.1, 8.8):
            put(x, _creak(r, 0.5, 190)[: int(0.8 * SR)], at, 0.06)
        return x[:n]
    return loop(wide(one, (19200, 19201)), 1.0)


def board92(secs=2.2):
    """One paw on the boards of my room, 0.42; and back over the threshold, 1.45."""
    r = np.random.default_rng(19210)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for at, g in ((0.42, 1.0), (1.45, 0.6)):
        put(x, _thud(r, 0.9 * g, 0.28), at, 5.0), put(x, _creak(r, 0.55, 128)[: int(0.9 * SR)], at + 0.04, 0.55 * g)
        for k in range(4):
            put(x, modes([(2500 * r.uniform(0.8, 1.4), 0.5, 0.007), (4700, 0.4, 0.004)], 0.05, 1, 0.4, int(r.integers(1, 9999))), at + 0.02 + 0.030 * k, 0.9 * g)
    return room(x[:n], 0.9, 2600, 0.2, 19211)[:n]


def snort92(secs=1.9):
    """It smells the paper: two short sniffs at 0.05 and 0.32, and a snort at 0.72."""
    r = np.random.default_rng(19220)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 500, 2600) * (np.exp(-((t - 0.12) / 0.05) ** 2) + np.exp(-((t - 0.39) / 0.05) ** 2)) * 0.8
    e = np.interp(t, [0, 0.70, 0.76, 1.0, 1.35, secs], [0, 0, 1.0, 0.6, 0.0, 0.0])
    x += (band(r.normal(size=n), 160, 900) * 1.7 + 0.5 * band(r.normal(size=n), 900, 4200)) * e * (1 + 0.6 * np.sin(2 * PI * 37 * t))
    return room(x, 1.0, 2800, 0.2, 19221)[:n]


def wet92(secs=0.8):
    """This one's eyelids are not made of wood."""
    r = np.random.default_rng(19230)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _squash(r, 0.14, 0.6)[: int(0.14 * SR)], 0.04, 0.9), put(x, _squash(r, 0.12, 0.4)[: int(0.12 * SR)], 0.20, 0.7)
    return room(x[:n], 0.8, 3000, 0.2, 19231)[:n]


def year92(secs=4.0):
    """One gong, far down."""
    r = np.random.default_rng(19240)
    n = int(SR * secs)
    return room(_gong92(r, secs, 98, 1.0)[:n], 2.8, 1900, 0.4, 19241)[:n]


DRUMSET92 = {"zith92": (zith92, 0.80), "low92": (low92, 0.80), "drum92": (drum92, 0.90), "paws92": (paws92, 0.85), "clap92": (clap92, 0.70), "street92": (street92, 0.60), "crack92": (crack92, 0.80), "give92": (give92, 0.75),
             "ribbon92": (ribbon92, 0.70), "lid92": (lid92, 0.80), "bells92": (bells92, 0.65), "chew92": (chew92, 0.80), "spit92": (spit92, 0.80), "gulp92": (gulp92, 0.85), "hush92": (hush92, 0.80), "eat92": (eat92, 0.70),
             "snap92": (snap92, 0.85), "huff92": (huff92, 0.75), "bow92": (bow92, 0.80), "gone92": (gone92, 0.75), "dusk92": (dusk92, 0.60), "lant92": (lant92, 0.70), "stone92": (stone92, 0.70), "rise92": (rise92, 0.80),
             "home92": (home92, 0.60), "board92": (board92, 0.80), "snort92": (snort92, 0.80), "wet92": (wet92, 0.75), "year92": (year92, 0.80)}


# ---------------------------------------------------------------- EP93: the gentleman and the bells of the cathedral
B93 = 0.50
# (beat, length, midi, force): three to the bar, eight bars: four that climb, four that come down again
TUNE93 = [(0, 1, 67, .7), (1, 1, 72, .8), (2, 1, 76, .7), (3, 1, 69, .7), (4, 1, 74, .8), (5, 1, 77, .7), (6, 1, 71, .7), (7, 1, 76, .8), (8, .5, 79, .7), (8.5, .5, 77, .5), (9, 2, 84, 1.0), (11, 1, 79, .6),
          (12, 1, 81, .9), (13, 1, 77, .7), (14, 1, 74, .6), (15, 1, 79, .8), (16, 1, 76, .7), (17, 1, 72, .6), (18, 1, 74, .8), (19, .5, 71, .6), (19.5, .5, 72, .5), (20, 1, 74, .7), (21, 3, 72, .9)]
BASS93 = [(48, 64), (53, 65), (55, 67), (48, 67), (53, 69), (48, 67), (43, 65), (48, 64)]


def _carl93(midi, secs, force, seed, deep=1.0):
    """One bell of a carillon: hum, prime, the minor third that every church bell has, and the clapper."""
    r = np.random.default_rng(seed)
    f = 440 * 2 ** ((midi - 69) / 12)
    k = (440 / f) ** 0.35 * deep
    tab = [(f * 0.5, 0.40, 0.9 / k), (f * 1.0, 0.75, 1.3 / k), (f * 1.19, 0.52, 1.7 / k), (f * 1.5, 0.22, 2.4 / k), (f * 2.0, 0.95, 2.3 / k), (f * 2.52, 0.30, 3.6 / k), (f * 2.99, 0.34, 4.2 / k), (f * 4.05, 0.22, 6.0 / k), (f * 5.4, 0.12, 9.0 / k)]
    tab = [(a * (1 + 0.0012 * r.normal()), g, d) for a, g, d in tab if a < 15000]
    return modes(tab, secs, force, 0.05, int(seed))


def carl93(secs=14.6):
    """The carillon, far up: eight bars of 1.5 s from 0.02."""
    n = int(SR * secs)
    x = np.zeros(n + 8 * SR)
    for i, (a, d, k, g) in enumerate(TUNE93):
        put(x, _carl93(k + 12, 2.6, g, 19300 + i), 0.02 + a * B93, 0.40)
        if d >= 1 and i % 2 == 0:
            put(x, _carl93(k + 3 if k % 12 in (4, 9, 11, 2) else k + 4, 2.0, g * 0.4, 19330 + i), 0.02 + a * B93 + 0.008, 0.30)
    for i, (a, b) in enumerate(BASS93):
        put(x, _carl93(a + 12, 3.2, 0.7, 19360 + i), 0.02 + 3 * i * B93, 0.42)
        for q in (1, 2):
            put(x, _carl93(b, 1.8, 0.36, 19370 + 2 * i + q), 0.02 + (3 * i + q) * B93, 0.34)
    return room(np.tanh(0.9 * x[:n]), 2.6, 4200, 0.34, 19390)[:n]


def box93(secs=14.6):
    """The same for somebody very small: pins and a steel comb."""
    n = int(SR * secs)
    x = np.zeros(n + 4 * SR)
    for i, (a, d, k, g) in enumerate(TUNE93):
        put(x, _comb88(k + 12, g, 19400 + i, 1.4), 0.02 + a * B93, 0.50)
    for i, (a, b) in enumerate(BASS93):
        for q, k in ((0, a + 24), (1, b + 12), (2, b + 12)):
            put(x, _comb88(k, 0.45 if q else 0.6, 19440 + 3 * i + q, 1.1), 0.02 + (3 * i + q) * B93, 0.40)
    return room(x[:n], 0.7, 6500, 0.16, 19470)[:n]


def low93(secs=26.4):
    """The same bells when he is as tall as they are: eight bars of 3.0 s from 0.02."""
    n = int(SR * secs)
    x = np.zeros(n + 12 * SR)
    q = 1.0
    for i, (a, d, k, g) in enumerate(TUNE93):
        put(x, _carl93(k - 12 - (1 if k % 12 in (4, 11) else 0), 5.0, g, 19480 + i, 2.0), 0.02 + a * q, 0.34)
    for i, (a, b) in enumerate(BASS93):
        for m, g in ((a - 12, 0.12), (a - 5, 0.09)):
            put(x, _bow91(m, 3.0 * q, 0.7, 19510 + 3 * i + (m % 3), 1.1), 0.02 + 3 * i * q, g)
    return room(np.tanh(1.0 * x[:n]), 3.4, 2100, 0.46, 19540)[:n]


def square93(secs=13.0):
    """A wide paved square at dusk: air round a tower, a far bicycle, pigeons that go to bed."""
    n = int(SR * (secs + 1.0))
    r = np.random.default_rng(19550)
    t = np.arange(n) / SR
    a = np.stack([band(np.random.default_rng(19551 + c).normal(size=n), 120, 620) * (0.45 + 0.55 * _gust(np.random.default_rng(19553), n, 0.15)) for c in (0, 1)], 1) * 1.0
    a += np.stack([band(np.random.default_rng(19555 + c).normal(size=n), 420, 1500) * 0.16 * _gust(np.random.default_rng(19557), n, 0.1) for c in (0, 1)], 1)
    y = np.zeros(n)
    for at, hz in ((2.2, 2300), (2.42, 2310), (9.1, 2050)):
        put(y, _bell(19560 + int(hz), hz, 1.2, 0.5), at, 0.035)
    for at in (4.6, 5.3, 11.0):                                 # coo
        for k, (d, l) in enumerate(((0, .20), (.30, .42), (.86, .30))):
            m = int(SR * l)
            v = np.arange(m) / SR
            put(y, np.sin(2 * PI * (420 - 60 * v / l) * v) * np.abs(np.sin(PI * v / l)) ** 1.3 * (1 + 0.5 * np.sin(2 * PI * 26 * v)), at + d, 0.028)
    return loop(a * 0.5 + room(y[:n], 1.8, 2600, 0.5, 19570)[:n], 1.0)


def grow93(secs=1.15):
    """He is a little taller again: cloth, a stick of wood that stretches; the tone goes down because he gets bigger."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(19580)
    u = np.clip(t / 0.42, 0, 1)
    f = 330 * 2 ** (-1.15 * u * u * (3 - 2 * u))
    e = np.abs(np.sin(PI * np.clip(t / 0.46, 0, 1))) ** 0.7
    x = (np.sin(2 * PI * np.cumsum(f) / SR) + 0.42 * np.sin(4 * PI * np.cumsum(f) / SR + 1) + 0.2 * np.sin(6 * PI * np.cumsum(f) / SR)) * e * 0.55
    c = _creak(r, 0.5, 210)
    x[: min(n, len(c))] += 0.55 * c[: min(n, len(c))]
    x += band(r.normal(size=n), 500, 2600) * e * 0.55
    put(x, modes([(190, 1.0, 14), (410, .5, 20), (760, .3, 30)], 0.4, 1, 0.2, 19581), 0.42, 0.55)
    return room(x[:n], 0.8, 3600, 0.22, 19582)[:n]


def bgrow93(secs=2.8):
    """And now a lot: past a lamp, past a door, past a window."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(19590)
    u = np.clip(t / 1.75, 0, 1)
    f = 250 * 2 ** (-2.1 * u * u * (3 - 2 * u))
    e = np.abs(np.sin(PI * np.clip(t / 1.95, 0, 1))) ** 0.6
    ph = 2 * PI * np.cumsum(f) / SR
    x = sum(np.sin(h * ph + h) / h ** 1.1 for h in range(1, 7)) * e * 0.50
    for k in range(9):
        c = _creak(r, 0.35, 230 * 2 ** (-0.22 * k))
        put(x, c, 0.08 + 0.19 * k, 0.42)
    x += band(r.normal(size=n), 160, 1400) * e * 1.2 + band(r.normal(size=n), 1400, 5200) * e * 0.28
    for k in range(26):                                         # grit off the wall
        put(x, modes([(1500 * r.uniform(0.6, 2.2), .5, 60), (3900 * r.uniform(0.7, 1.5), .4, 90)], 0.08, 1, 0.4, 19600 + k), 0.35 + 1.7 * r.random(), 0.22 * r.random())
    return room(x[:n], 1.4, 3000, 0.28, 19630)[:n]


def shrink93(secs=0.75):
    """And the other way, quickly: up it goes, like a coin down a tube."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(19640)
    u = np.clip(t / 0.32, 0, 1)
    f = 170 * 2 ** (2.6 * u * u * (3 - 2 * u))
    e = np.abs(np.sin(PI * np.clip(t / 0.36, 0, 1))) ** 0.6
    ph = 2 * PI * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * e * 0.7 + band(r.normal(size=n), 700, 5000) * e * 0.35
    put(x, modes([(1150, 1.0, 26), (2620, .6, 34), (4300, .3, 50)], 0.3, 1, 0.3, 19641), 0.335, 0.42)
    return room(x[:n], 0.8, 5200, 0.20, 19642)[:n]


def hat93(secs=2.4):
    """A tower takes its hat off: a sail in slow motion, a little weathercock that squeaks."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(19650)
    e = np.exp(-((t - 0.55) / 0.34) ** 2) + 0.35 * np.exp(-((t - 1.3) / 0.4) ** 2)
    x = band(r.normal(size=n), 90, 900) * e * 2.0 + band(r.normal(size=n), 900, 4200) * e * 0.30
    for at, f0, f1 in ((0.35, 1500, 2050), (0.72, 2050, 1600), (1.15, 1500, 1750)):
        m = int(SR * 0.26)
        v = np.arange(m) / SR
        f = f0 + (f1 - f0) * v / 0.26
        put(x, np.sin(2 * PI * np.cumsum(f) / SR + 2.5 * np.sin(2 * PI * 61 * v)) * np.abs(np.sin(PI * v / 0.26)) ** 0.8, at, 0.13)
    return room(x[:n], 2.0, 2800, 0.34, 19651)[:n]


def cap93(secs=0.9):
    """A woollen cap comes down over two eyes: rub, and a small soft end."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(19660)
    x = band(r.normal(size=n), 350, 2400) * np.exp(-((t - 0.17) / 0.10) ** 2) * (1 + 0.5 * np.sin(2 * PI * 44 * t)) * 2.2
    x += 6.0 * band(r.normal(size=n), 90, 420) * np.exp(-np.maximum(0, t - 0.32) / 0.035) * (t > 0.32)
    return room(x, 0.6, 3200, 0.10, 19661)[:n]


def foot93(secs=2.6):
    """A shoe as long as a car on old cobbles: it lands at 0.30, everything loose jumps."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(19670)
    x = band(r.normal(size=n), 60, 500) * np.exp(-((t - 0.16) / 0.10) ** 2) * 1.6
    v = np.maximum(0, t - 0.30)
    on = t >= 0.30
    x += on * (np.sin(2 * PI * (38 * v + 1.6 * (1 - np.exp(-v / 0.05)))) * np.exp(-v / 0.24) * 1.7 + 9.0 * band(r.normal(size=n), 70, 380) * np.exp(-v / 0.07) + 2.4 * band(r.normal(size=n), 500, 3200) * np.exp(-v / 0.035))
    for k in range(34):
        a = 0.33 + 0.9 * r.random() ** 1.8
        put(x, modes([(900 * r.uniform(0.6, 1.8), .8, 40), (2100 * r.uniform(0.7, 1.6), .5, 60)], 0.12, 1, 0.5, 19680 + k), a, 0.55 * (1.35 - a) * r.random())
    return room(_press85(x[:n], 1.6), 1.6, 3000, 0.28, 19720)[:n]


def run93(secs=4.0):
    """My own shoes on the cobbles, three and a half steps a second, and my breath."""
    n = int(SR * (secs + 0.2))
    r = np.random.default_rng(19730)
    x = np.zeros(n + SR)
    for k in range(14):
        a = k / 3.5
        m = int(SR * 0.16)
        v = np.arange(m) / SR
        s = 5.0 * band(r.normal(size=m), 120, 700) * np.exp(-v / 0.022) + 2.0 * band(r.normal(size=m), 1100, 5200) * np.exp(-v / 0.012)
        put(x, s, a + 0.004 * r.random(), 0.9 + 0.2 * (k % 2))
        if k % 4 == 1:
            m = int(SR * 0.36)
            v = np.arange(m) / SR
            put(x, band(r.normal(size=m), 900 if k % 8 == 1 else 600, 3000) * np.abs(np.sin(PI * v / 0.36)) ** 1.4, a, 0.55)
    return room(x[: int(SR * secs)], 1.0, 4200, 0.22, 19750)[: int(SR * secs)]


def stars93(secs=3.4):
    """The stars go out: felt over the whole sky; every star a very small glass sound."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(19760)
    e = np.abs(np.sin(PI * np.clip(t / 3.2, 0, 1))) ** 1.2
    x = band(r.normal(size=n), 50, 420) * e * 2.2 + band(r.normal(size=n), 420, 1500) * e * 0.35
    for k in range(26):
        a = 0.25 + 1.7 * k / 26 + 0.05 * r.random()
        put(x, _bell(19770 + k, 5200 * 2 ** (-1.4 * k / 26) * r.uniform(0.95, 1.05), 0.35, 0.3), a, 0.050)
    return room(x[:n], 2.6, 3000, 0.40, 19800)[:n]


def fall93(secs=2.0):
    """A roof of felt comes down on me: the air goes out from under it; shut at 1.58."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(19810)
    k = np.clip(t / 1.58, 0, 1) ** 2.4
    x = band(r.normal(size=n), 40, 260) * k * 2.6 + band(r.normal(size=n), 260, 1300) * k * 0.9 * (t < 1.60)
    v = np.maximum(0, t - 1.58)
    x = x * np.where(t < 1.58, 1, np.exp(-v / 0.03)) + (t >= 1.58) * (np.sin(2 * PI * 41 * v) * np.exp(-v / 0.13) * 1.8 + 9.0 * band(r.normal(size=n), 60, 340) * np.exp(-v / 0.05))
    return room(x, 0.9, 1800, 0.12, 19811)[:n]


def tap93(secs=1.3):
    """A very large shoe that is waiting: three taps."""
    n = int(SR * secs)
    r = np.random.default_rng(19820)
    x = np.zeros(n + SR)
    for k in range(3):
        m = int(SR * 0.4)
        v = np.arange(m) / SR
        put(x, np.sin(2 * PI * 64 * v) * np.exp(-v / 0.06) * 0.9 + 6.0 * band(r.normal(size=m), 120, 700) * np.exp(-v / 0.03) + 1.6 * band(r.normal(size=m), 1200, 4200) * np.exp(-v / 0.012), 0.02 + 0.4545 * k, 0.9)
    return room(x[:n], 1.2, 3600, 0.22, 19821)[:n]


def hop93(secs=2.0):
    """Four very small jumps, four very small landings."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for k, a in enumerate((0.0, 0.40, 1.08, 1.48)):
        m = int(SR * 0.16)
        v = np.arange(m) / SR
        put(x, np.sin(2 * PI * (620 * v + 1500 * v * v)) * np.abs(np.sin(PI * v / 0.16)), a + 0.02, 0.20)
        put(x, modes([(1300, 1, 40), (2900, .6, 60), (5200, .3, 90)], 0.12, 1, 0.6, 19830 + k), a + 0.36, 0.7)
    return room(x[:n], 0.9, 6000, 0.16, 19835)[:n]


def lid93(secs=1.9):
    """A tin lid on a jam jar: it lands at 0.02, then it goes round."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(19840)
    x = np.zeros(n + SR)
    put(x, modes([(2350, 1, 9), (3720, .8, 12), (5650, .5, 16), (7900, .3, 22), (1180, .4, 14)], 0.6, 1, 0.3, 19841), 0.02, 0.8)
    for a, l in ((0.16, 0.34), (0.60, 0.34)):
        m = int(SR * l)
        v = np.arange(m) / SR
        g = np.abs(np.sin(PI * v / l)) ** 0.7
        put(x, (band(r.normal(size=m), 1800, 6500) * (0.6 + 0.4 * np.sin(2 * PI * 74 * v)) * 1.2 + 0.20 * np.sin(2 * PI * (2150 + 500 * v / l) * v)) * g, a, 0.7)
    put(x, modes([(1750, 1, 16), (3300, .6, 22), (900, .5, 20)], 0.3, 1, 0.4, 19842), 0.96, 0.75)
    return room(x[:n], 0.6, 6500, 0.14, 19843)[:n]


def peck93(secs=1.4):
    """From inside: he knocks on the glass, politely."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for k, a in enumerate((0.02, 0.17, 0.32, 0.86)):
        put(x, modes([(3150, 1, 20), (5230, .5, 28), (7800, .3, 40), (1480, .4, 26)], 0.3, 1, 0.3, 19850 + k), a, 0.7 - 0.1 * (k % 2))
    return room(x[:n], 0.6, 7000, 0.14, 19855)[:n]


def shelf93(secs=1.6):
    """Glass on a wooden shelf, pushed a hand further: lands at 0.02."""
    n = int(SR * secs)
    r = np.random.default_rng(19860)
    x = np.zeros(n + SR)
    put(x, modes([(420, 1, 18), (980, .6, 24), (2300, .5, 14), (4100, .3, 16)], 0.5, 1, 0.4, 19861), 0.02, 0.9)
    m = int(SR * 0.42)
    v = np.arange(m) / SR
    put(x, band(r.normal(size=m), 500, 2600) * np.abs(np.sin(PI * v / 0.42)) * (0.7 + 0.3 * np.sin(2 * PI * 58 * v)), 0.18, 0.55)
    put(x, modes([(2300, 1, 14), (4100, .6, 18), (640, .5, 24)], 0.4, 1, 0.3, 19862), 0.62, 0.35)
    return room(x[:n], 0.6, 5200, 0.14, 19863)[:n]


def swell93(secs=1.6):
    """The jar gets tight: glass that sings higher and higher; at 0.70 the lid goes."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(19870)
    x = np.zeros(n + SR)
    u = np.clip(t / 0.70, 0, 1)
    f = 900 * 2 ** (1.5 * u ** 1.6)
    ph = 2 * PI * np.cumsum(f * (1 + 0.02 * np.sin(2 * PI * 31 * t))) / SR
    x[:n] += (np.sin(ph) + 0.4 * np.sin(2.76 * ph)) * u ** 1.4 * (t < 0.70) * 0.55 + band(r.normal(size=n), 2500, 7000) * u ** 2 * (t < 0.70) * 0.4
    put(x, modes([(2350, 1, 7), (3720, .8, 10), (5650, .5, 13), (7900, .3, 18)], 0.8, 1, 0.4, 19871), 0.70, 1.0)
    m = int(SR * 0.10)
    v = np.arange(m) / SR
    put(x, np.sin(2 * PI * (260 * v + 2600 * v * v)) * np.exp(-v / 0.035), 0.695, 1.3)
    return room(x[:n], 0.7, 7000, 0.16, 19872)[:n]


def burst93(secs=3.2):
    """A hat goes through a ceiling at 0.10: boards, laths, tiles that slide off and land in the street."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(19880)
    x = np.zeros(n + 2 * SR)
    for k in range(14):
        a = 0.10 + 0.40 * (k / 14) ** 1.3
        put(x, _wood(r, 1.0 - 0.02 * k, r.uniform(0.5, 1.5), 0.5), a, 1.0 - 0.045 * k)
        m = int(SR * 0.05)
        put(x, band(r.normal(size=m), 1200, 7500) * np.exp(-np.arange(m) / SR / 0.012), a, 1.8)
    v = np.maximum(0, t - 0.10)
    x[:n] += (t > 0.10) * (np.sin(2 * PI * 52 * v) * np.exp(-v / 0.16) * 1.5 + 6.0 * band(r.normal(size=n), 90, 420) * np.exp(-v / 0.10))
    for k in range(40):
        a = 0.45 + 2.1 * r.random() ** 1.3
        put(x, modes([(1350 * r.uniform(0.7, 1.8), 1, 30), (2900 * r.uniform(0.7, 1.6), .6, 45)], 0.16, 1, 0.5, 19890 + k), a, 0.65 * r.random() * (1.15 - a / 3))
    return room(_press85(x[:n], 1.6), 1.0, 4600, 0.20, 19935)[:n]


def place93(secs=2.2):
    """He steps behind the unfinished tower and stands very still: two soft enormous steps, and a bow tie."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(19940)
    x = np.zeros(n + SR)
    for a, g in ((0.10, 0.8), (0.55, 1.0)):
        m = int(SR * 0.9)
        v = np.arange(m) / SR
        put(x, np.sin(2 * PI * 36 * v) * np.exp(-v / 0.20) * 1.4 + 7.0 * band(r.normal(size=m), 60, 330) * np.exp(-v / 0.09), a, g)
    x[:n] += band(r.normal(size=n), 200, 1500) * np.exp(-((t - 0.35) / 0.28) ** 2) * 0.7
    put(x, modes([(196, 1, 7), (392, .5, 9), (590, .35, 12), (1180, .2, 20)], 0.7, 1, 0.2, 19941), 1.22, 0.55)
    return room(x[:n], 2.4, 2400, 0.32, 19942)[:n]


def doors93(secs=4.4):
    """Doors, bolts, slippers: a whole town comes out."""
    n = int(SR * secs)
    r = np.random.default_rng(19950)
    x = np.zeros(n + SR)
    for k in range(9):
        a = 0.05 + 2.6 * (k / 9) + 0.12 * r.random()
        put(x, _bolt(r, 0.08, 2600)[: int(SR * 0.5)], a, 0.55 * r.uniform(0.5, 1))
        put(x, _wood(r, 0.6, r.uniform(0.7, 1.2), 0.4), a + 0.16, 0.5 * r.uniform(0.4, 1))
    for k in range(90):
        a = 0.35 + 3.8 * r.random()
        m = int(SR * 0.09)
        v = np.arange(m) / SR
        put(x, (4.0 * band(r.normal(size=m), 150, 800) * np.exp(-v / 0.02) + 1.0 * band(r.normal(size=m), 1200, 4800) * np.exp(-v / 0.012)), a, 0.5 * r.uniform(0.2, 1))
    return room(x[:n], 1.5, 3400, 0.34, 19990)[:n]


def ooh93(secs=1.9):
    """Sixty people look up at once: a breath in, and a very soft oh."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    y = np.zeros((n, 2))
    r = np.random.default_rng(20000)
    for k in range(22):
        a = 0.05 + abs(r.normal()) * 0.09
        kid = r.random() < 0.3
        f0 = r.uniform(250, 330) if kid else r.uniform(105, 235)
        l = r.uniform(0.7, 1.15)
        v = np.clip((t - a - 0.18) / l, 0, 1)
        f = f0 * (1.10 - 0.22 * v + 0.012 * np.sin(2 * PI * 5 * t + k))
        ph = 2 * PI * np.cumsum(f) / SR
        s = np.zeros(n)
        for h in range(1, 16):
            q = h * f0
            if q > 3600:
                break
            s += np.sin(h * ph + h) / h * (np.exp(-((q - 470) / 170) ** 2) + 0.55 * np.exp(-((q - 860) / 200) ** 2) + 0.12 * np.exp(-((q - 2500) / 420) ** 2) + 0.03)
        s *= np.abs(np.sin(PI * v)) ** 0.8
        b = band(r.normal(size=n), 900, 3600) * np.exp(-((t - a - 0.10) / 0.07) ** 2) * 0.7
        p = r.uniform(0.15, 0.85)
        y[:, 0] += (s * 1.5 + b) * (1 - p)
        y[:, 1] += (s * 1.5 + b) * p
    return 0.7 * y + room(y.mean(1), 1.6, 3000, 0.7, 20050)[:n]


def huge93(secs=2.6):
    """He grows again and now the ground knows about it."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(20060)
    u = np.clip(t / 1.0, 0, 1)
    f = 120 * 2 ** (-1.6 * u * u * (3 - 2 * u))
    e = np.abs(np.sin(PI * np.clip(t / 1.35, 0, 1))) ** 0.6
    ph = 2 * PI * np.cumsum(f) / SR
    x = sum(np.sin(h * ph + h) / h for h in range(1, 9)) * e * 0.7 + band(r.normal(size=n), 45, 330) * e * 2.4 + band(r.normal(size=n), 330, 2000) * e * 0.5
    for k in range(6):
        put(x, _creak(r, 0.4, 130 * 2 ** (-0.2 * k)), 0.05 + 0.17 * k, 0.5)
    for k in range(20):
        put(x, modes([(1200 * r.uniform(0.6, 1.9), .7, 50), (3000 * r.uniform(0.7, 1.4), .4, 80)], 0.1, 1, 0.5, 20070 + k), 0.6 + 1.3 * r.random(), 0.3 * r.random())
    return room(x[:n], 2.6, 2300, 0.34, 20095)[:n]


def lights93(secs=2.1):
    """Without the moon: house by house, then the lamps. Clunk, clunk, clunk."""
    n = int(SR * secs)
    r = np.random.default_rng(20100)
    x = np.zeros(n + SR)
    for k, a in enumerate((0.22, 0.52, 0.80, 1.05, 1.32)):
        put(x, modes([(150 - 9 * k, 1.0, 12), (410 - 20 * k, .6, 18), (1250, .35, 30), (2900, .2, 50)], 0.6, 1, 0.4, 20101 + k), a, 0.95)
        m = int(SR * 0.05)
        put(x, band(r.normal(size=m), 1500, 7000) * np.exp(-np.arange(m) / SR / 0.008), a, 0.9)
    t = np.arange(n) / SR
    x[:n] += 0.10 * np.sin(2 * PI * 100 * t) * (1 - np.clip((t - 1.2) / 0.12, 0, 1))
    return room(x[:n], 1.8, 3400, 0.30, 20110)[:n]


def moon93(secs=3.6):
    """The moon comes off its nail at 0.85; it rings a little all the way down; at 1.85 it is in the pocket."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(20120)
    x = np.zeros(n + SR)
    x[:n] += band(r.normal(size=n), 70, 700) * np.exp(-((t - 0.40) / 0.30) ** 2) * 1.5
    put(x, modes([(1046, 1, 1.6), (1046 * 2.76, .5, 2.6), (1046 * 5.4, .25, 4.0), (523, .4, 1.4)], 2.6, 1, 0.15, 20121), 0.85, 0.6)
    u = np.clip((t - 0.95) / 0.9, 0, 1)
    f = 1568 * 2 ** (-1.0 * u)
    x[:n] += np.sin(2 * PI * np.cumsum(f * (1 + 0.006 * np.sin(2 * PI * 7 * t))) / SR) * np.abs(np.sin(PI * u)) * 0.22
    v = np.maximum(0, t - 1.85)
    x[:n] = x[:n] * np.where(t < 1.85, 1, np.exp(-v / 0.05)) + (t > 1.85) * (6.0 * band(r.normal(size=n), 60, 420) * np.exp(-v / 0.08) + np.sin(2 * PI * 55 * v) * np.exp(-v / 0.12) * 1.1)
    return room(x[:n], 2.6, 4200, 0.34, 20122)[:n]


def note93(secs=1.2):
    """A new banknote, held up and shaken."""
    n = int(SR * secs)
    r = np.random.default_rng(20130)
    x = np.zeros(n + SR)
    for k in range(6):
        m = int(SR * 0.10)
        v = np.arange(m) / SR
        put(x, band(r.normal(size=m), 1500, 9000) * np.exp(-v / 0.018) + 0.6 * band(r.normal(size=m), 500, 1500) * np.exp(-v / 0.03), 0.02 + 0.105 * k + 0.02 * r.random(), 0.9 - 0.1 * k)
    return room(x[:n], 0.8, 7000, 0.14, 20131)[:n]


def heads93(secs=1.3):
    """All heads go down at once: sixty collars."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    y = np.zeros((n, 2))
    r = np.random.default_rng(20140)
    for k in range(30):
        a = 0.06 + abs(r.normal()) * 0.10 + 0.1 * r.random()
        s = band(r.normal(size=n), 300, r.uniform(1500, 3400)) * np.exp(-((t - a) / 0.05) ** 2)
        p = r.uniform(0.1, 0.9)
        y[:, 0] += s * (1 - p)
        y[:, 1] += s * p
    return y + room(y.mean(1), 1.0, 3400, 0.4, 20141)[:n]


def pat93(secs=1.9):
    """Hands as big as doors on a coat as big as a church: does he have it himself?"""
    n = int(SR * secs)
    r = np.random.default_rng(20150)
    x = np.zeros(n + SR)
    for k in range(7):
        m = int(SR * 0.4)
        v = np.arange(m) / SR
        put(x, np.sin(2 * PI * (62 + 9 * (k % 2)) * v) * np.exp(-v / 0.06) * 0.9 + 6.0 * band(r.normal(size=m), 90, 520) * np.exp(-v / 0.045) + 0.9 * band(r.normal(size=m), 700, 2600) * np.exp(-v / 0.03), 0.02 + 0.192 * k, 0.9)
    return room(x[:n], 1.8, 2400, 0.30, 20151)[:n]


def lift93(secs=3.6):
    """He comes down like an elevator: a hum, a soft tick at every floor, and at 1.96 it says ding."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(20160)
    x = np.zeros(n + 2 * SR)
    e = np.clip(t / 0.15, 0, 1) * np.clip((1.96 - t) / 0.12, 0, 1)
    f = 98 + 60 * np.clip(t / 1.96, 0, 1)
    ph = 2 * PI * np.cumsum(f) / SR
    x[:n] += sum(np.sin(h * ph + h) / h ** 0.9 for h in range(1, 8)) * e * 0.34 + band(r.normal(size=n), 300, 1800) * e * 0.35
    for a in (0.42, 0.95, 1.46):
        put(x, modes([(700, 1, 30), (1650, .6, 40), (3200, .3, 60)], 0.2, 1, 0.5, 20161), a, 0.5)
    put(x, modes([(1318, 1, 2.0), (1318 * 2.0, .5, 3.2), (1318 * 2.99, .3, 4.6), (1318 * 4.2, .15, 7)], 1.6, 1, 0.1, 20162), 1.96, 0.85)
    return room(x[:n], 1.1, 5600, 0.20, 20163)[:n]


def trot93(secs=2.4):
    """Two very small shoes that go away without hurrying too visibly."""
    n = int(SR * secs)
    r = np.random.default_rng(20170)
    x = np.zeros(n + SR)
    for k in range(16):
        put(x, modes([(1650 * (1.1 if k % 2 else 1.0), 1, 45), (3500, .6, 60), (6100, .3, 90)], 0.1, 1, 0.7, 20171 + k), 0.02 + 0.142 * k, 0.6 * r.uniform(0.7, 1))
    return room(x[:n], 0.9, 7000, 0.20, 20190)[:n]


def bloop93(secs=0.9):
    """Somebody small comes up from below."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    u = np.clip(t / 0.22, 0, 1)
    f = 380 * 2 ** (1.0 * u * u * (3 - 2 * u))
    x = (np.sin(2 * PI * np.cumsum(f) / SR) + 0.25 * np.sin(4 * PI * np.cumsum(f) / SR)) * np.abs(np.sin(PI * np.clip(t / 0.26, 0, 1))) ** 0.7 * 0.8
    put(x, _comb88(84, 0.8, 20195, 0.6)[: n - int(0.24 * SR) - 10], 0.24, 0.5)
    return room(x[:n], 0.7, 6500, 0.16, 20196)[:n]


BELLSET93 = dict(carl93=(carl93, 0.5), box93=(box93, 0.5), low93=(low93, 0.6), square93=(square93, 0.4), grow93=(grow93, 0.7), bgrow93=(bgrow93, 0.8), shrink93=(shrink93, 0.7), hat93=(hat93, 0.7), cap93=(cap93, 0.6), foot93=(foot93, 0.9), run93=(run93, 0.6),
                 stars93=(stars93, 0.6), fall93=(fall93, 0.9), tap93=(tap93, 0.7), hop93=(hop93, 0.6), lid93=(lid93, 0.6), peck93=(peck93, 0.6), shelf93=(shelf93, 0.6), swell93=(swell93, 0.8), burst93=(burst93, 0.9), place93=(place93, 0.8), doors93=(doors93, 0.6),
                 ooh93=(ooh93, 0.6), huge93=(huge93, 0.9), lights93=(lights93, 0.7), moon93=(moon93, 0.7), note93=(note93, 0.6), heads93=(heads93, 0.6), pat93=(pat93, 0.8), lift93=(lift93, 0.7), trot93=(trot93, 0.6), bloop93=(bloop93, 0.6))


# ---------------------------------------------------------------- EP94: the babysitter, 1974
B94 = 0.60
# (beat, length, midi, force): eight bars of four, for an electric piano with a slow shake
TUNE94 = [(0, 1.5, 72, .7), (1.5, .5, 74, .5), (2, 1, 76, .8), (3, 1, 81, .7), (4, 1.5, 79, .8), (5.5, .5, 77, .5), (6, 2, 74, .7), (8, 1.5, 74, .7), (9.5, .5, 77, .5), (10, 1, 81, .8), (11, 1, 79, .6), (12, 1, 76, .7), (13, 3, 72, .7),
          (16, 1.5, 76, .8), (17.5, .5, 79, .6), (18, 1, 84, .9), (19, 1, 81, .7), (20, 1.5, 81, .8), (21.5, .5, 79, .5), (22, 2, 77, .7), (24, 1, 74, .7), (25, 1, 77, .6), (26, 1, 76, .7), (27, 1, 74, .6), (28, 1, 72, .7), (29, 1, 70, .6), (30, 2, 72, .6)]
BASS94 = [(41, 57, 60, 64), (38, 57, 60, 65), (43, 58, 62, 65), (36, 58, 62, 64), (45, 55, 60, 64), (38, 57, 60, 65), (43, 58, 62, 65), (36, 55, 58, 65)]


def _rhod94(midi, secs, force, seed, shake=1.0):
    """One note of an electric piano: a tine, a tone bar, a little bark when it is struck hard."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 440 * 2 ** ((midi - 69) / 12) * (1 + 0.0009 * np.sin(seed * 1.7))
    k = (f / 262.0) ** 0.5
    I = 1.5 * force * np.exp(-t * 3.2 * k) + 0.18
    x = np.sin(2 * PI * f * t + I * np.sin(2 * PI * f * t)) * np.exp(-t * 1.05 * k)
    x += 0.16 * force * np.sin(2 * PI * f * 14.02 * t) * np.exp(-t * 16) * (f * 14 < 12000)
    x += 0.20 * np.sin(2 * PI * 2 * f * t) * np.exp(-t * 2.2 * k)
    return x * np.minimum(1, t / 0.004) * np.minimum(1, np.maximum(0, secs - t) / 0.09) * force * (1 - 0.0 * shake)


def _shake94(x, hz, deep):
    """The shake of the loudspeaker, from one side to the other."""
    t = np.arange(len(x)) / SR
    a = 0.5 + 0.5 * np.sin(2 * PI * hz * t)
    return np.stack([x * (1 - deep * a), x * (1 - deep * (1 - a))], 1)


def rhod94(secs=19.7):
    """The evening at the cabin: eight bars of 2.4 s from 0.02."""
    n = int(SR * secs)
    x = np.zeros(n + 6 * SR)
    for i, (a, d, k, g) in enumerate(TUNE94):
        put(x, _rhod94(k, d * B94 + 0.5, g, 20300 + i), 0.02 + a * B94, 0.40)
    for i, (b, *c) in enumerate(BASS94):
        put(x, _rhod94(b, 1.7, 0.75, 20340 + i), 0.02 + 4 * i * B94, 0.44), put(x, _rhod94(b + 7, 0.8, 0.5, 20350 + i), 0.02 + (4 * i + 2.5) * B94, 0.34)
        for q, m in enumerate(c):
            put(x, _rhod94(m, 1.3, 0.42, 20360 + 4 * i + q), 0.02 + (4 * i + 1) * B94 + 0.012 * q, 0.24), put(x, _rhod94(m, 0.9, 0.34, 20400 + 4 * i + q), 0.02 + (4 * i + 3) * B94 + 0.010 * q, 0.20)
    y = _shake94(np.tanh(1.1 * x[:n]), 4.4, 0.42)
    return y + 0.35 * room(x[:n], 1.0, 4200, 0.3, 20440)[:n]


def low94(secs=19.7):
    """The same with the lamp out: four bars of 4.8 s from 0.02, a tape that is running out."""
    n = int(SR * secs)
    x = np.zeros(n + 8 * SR)
    for i, (a, d, k, g) in enumerate([q for q in TUNE94 if q[0] < 16]):
        k = k - 12 - (1 if k % 12 in (4, 9) else 0)
        put(x, _rhod94(k, d * 2 * B94 + 1.2, g * 0.8, 20450 + i), 0.02 + a * 2 * B94, 0.42)
    for i, b in enumerate((29, 26, 31, 24)):
        put(x, _rhod94(b + 12, 4.6, 0.7, 20470 + i), 0.02 + 4.8 * i, 0.5)
        for m, g in ((b + 12, 0.10), (b + 19, 0.07), (b + 27, 0.05)):
            put(x, _bow91(m, 4.9, 0.6, 20480 + 4 * i + m % 4, 1.4), 0.02 + 4.8 * i, g)
    x = x[:n]
    t = np.arange(n) / SR                                       # wow
    at = np.clip(t + 0.0045 * np.sin(2 * PI * 0.61 * t) + 0.0016 * np.sin(2 * PI * 2.3 * t), 0, secs) * SR
    x = np.interp(at, np.arange(n), x)
    y = _shake94(np.tanh(1.1 * x), 2.1, 0.55)
    return y + 0.5 * room(x, 2.4, 2200, 0.45, 20500)[:n]


def room94(secs=14.0):
    """A wooden house in the evening: a small fire in an iron stove, a clock on a post, wind on a steep roof."""
    n = int(SR * (secs + 1.0))
    r = np.random.default_rng(20510)
    t = np.arange(n) / SR
    a = np.stack([band(np.random.default_rng(20511 + c).normal(size=n), 60, 300) * _gust(np.random.default_rng(20513), n, 0.3) for c in (0, 1)], 1) * 0.9
    a += np.stack([band(np.random.default_rng(20515 + c).normal(size=n), 200, 900) * (0.6 + 0.4 * _wav90(np.random.default_rng(20517), n, 7)) for c in (0, 1)], 1) * 0.30
    y = np.zeros(n)
    for k in range(70):                                         # embers
        put(y, modes([(1200 * r.uniform(0.5, 2.4), .6, 70), (3300 * r.uniform(0.7, 1.6), .5, 110)], 0.08, 1, 0.5, 20520 + k), secs * r.random(), 0.16 * r.random() ** 2)
    for k in range(int(secs * 2)):                              # tick, tock
        put(y, modes([(2300 if k % 2 else 1900, .7, 80), (4700, .4, 130), (640, .25, 60)], 0.07, 1, 0.3, 20600 + k % 2), 0.12 + 0.5 * k, 0.050)
    return loop(a * 0.6 + room(y[:n], 0.7, 5200, 0.22, 20610)[:n], 1.0)


def loft94(secs=13.0):
    """Up under the roof: warm air that does not move, the wind close by, a beam that settles."""
    n = int(SR * (secs + 1.0))
    r = np.random.default_rng(20620)
    a = np.stack([band(np.random.default_rng(20621 + c).normal(size=n), 90, 420) * _gust(np.random.default_rng(20623), n, 0.2) for c in (0, 1)], 1) * 1.1
    a += np.stack([band(np.random.default_rng(20625 + c).normal(size=n), 500, 1700) * _gust(np.random.default_rng(20627), n, 0.05) for c in (0, 1)], 1) * 0.12
    y = np.zeros(n)
    for at, hz in ((3.1, 240), (8.7, 180)):
        put(y, _creak(r, 0.5, hz), at, 0.13)
    return loop(a * 0.6 + room(y[:n], 0.8, 2400, 0.3, 20630)[:n], 1.0)


def wind94(secs=13.0):
    """Snow at night between firs."""
    n = int(SR * (secs + 1.0))
    a = np.stack([band(np.random.default_rng(20640 + c).normal(size=n), 140, 700) * _gust(np.random.default_rng(20642), n, 0.15) for c in (0, 1)], 1) * 1.2
    a += np.stack([band(np.random.default_rng(20644 + c).normal(size=n), 900, 3800) * _gust(np.random.default_rng(20646), n, 0.02) for c in (0, 1)], 1) * 0.20
    t = np.arange(n) / SR
    g = _gust(np.random.default_rng(20648), n, 0.0)
    w = np.sin(2 * PI * np.cumsum(430 + 150 * g) / SR) * g ** 2 * 0.05
    return loop(a * 0.6 + np.stack([w, 0.7 * w], 1), 1.0)


def _snort94(r, secs, hz, rough):
    """One snore on the way in: a soft palate that flaps, and air."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    u = t / secs
    e = np.abs(np.sin(PI * np.clip(u, 0, 1) ** 0.8)) ** 1.2
    f = hz * (1 + 0.25 * np.sin(PI * u)) * (1 + 0.05 * band(r.normal(size=n), 2, 9) * 3)
    ph = np.cumsum(f) / SR
    p = np.exp(-((ph % 1.0) / 0.16) ** 1.0)                     # flap
    x = band(p * (1 + rough * r.normal(size=n)) - p.mean(), 110, 900) * 1.5 + band(p * r.normal(size=n), 500, 2600) * 0.8
    return x * e


def snore94(secs=12.4):
    """Two of them, 3.1 s each time, one a third of the way behind the other: up with the snore, down with a whistle."""
    n = int(SR * secs)
    x, y = np.zeros(n + 5 * SR), np.zeros(n + 5 * SR)
    for k in range(5):
        r = np.random.default_rng(20660 + k % 4)
        # the blanket rises while sin rises: from -1/4 to +1/4 of the round
        a = 3.1 * (k - 0.25)
        for z, at, hz, wh in ((x, a, 27, 930), (y, a - 3.1 * 2.1 / (2 * PI), 36, 1280)):
            if at + 3.0 < 0:
                continue
            s = _snort94(r, 1.42, hz, 0.35)
            m = int(SR * 1.30)
            v = np.arange(m) / SR / 1.30
            o = band(r.normal(size=m), 380, 1700) * np.abs(np.sin(PI * v ** 0.6)) ** 1.6 * 0.55 + np.sin(2 * PI * np.cumsum(wh * (1 - 0.18 * v)) / SR) * np.abs(np.sin(PI * v ** 0.7)) ** 2.5 * 0.055
            for w, q, g in ((s, at, 1.0), (o, at + 1.62, 0.55)):
                if q < 0:
                    w, q = w[int(-q * SR):], 0.0
                put(z, w, q, g)
    out = np.stack([x[:n] + 0.45 * y[:n], 0.45 * x[:n] + y[:n]], 1)
    return out + 0.25 * room((x + y)[:n], 0.7, 2600, 0.3, 20680)[:n]


def bell94(secs=2.4):
    """A telephone of iron and brass: two gongs and a hammer, 1.15 s, and what is left in the room."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for k in range(25):
        hz = (1245, 1568)[k % 2]
        put(x, modes([(hz, 1.0, 4.2), (hz * 2.72, .55, 7.5), (hz * 5.1, .30, 13), (hz * 0.503, .10, 9)], 1.4, 0.9 if k else 0.7, 0.35, 20700 + k), 0.012 + 0.046 * k, 0.30)
    return room(_press85(x[:n], 1.4), 0.9, 7000, 0.20, 20730)[:n]


def lift94(secs=0.9):
    """Off the hook: plastic, a spring, half a gong."""
    n = int(SR * secs)
    r = np.random.default_rng(20740)
    x = np.zeros(n + SR)
    put(x, _wood(r, 0.8, 1.5, 0.2), 0.03, 0.7), put(x, modes([(860, .8, 30), (2100, .7, 44), (3900, .4, 70)], 0.3, 1, 0.5, 20741), 0.03, 0.7)
    put(x, modes([(1700, .5, 40), (3100, .5, 60)], 0.2, 1, 0.4, 20742), 0.13, 0.5), put(x, modes([(1245, .5, 7), (3386, .2, 12)], 0.7, 1, 0, 20743), 0.12, 0.12)
    return room(x[:n], 0.6, 5200, 0.14, 20744)[:n]


def hang94(secs=1.8):
    """And back on it, not gently: it lands at 0.05, both gongs complain."""
    n = int(SR * secs)
    r = np.random.default_rng(20750)
    x = np.zeros(n + 2 * SR)
    put(x, _wood(r, 1.6, 0.9, 0.3), 0.05, 1.2), put(x, modes([(420, 1.0, 26), (980, .9, 34), (2300, .8, 46), (4300, .5, 70)], 0.4, 1, 0.8, 20751), 0.05, 1.1)
    put(x, modes([(700, .6, 30), (1900, .6, 44)], 0.3, 1, 0.6, 20752), 0.105, 0.6)
    for hz, g in ((1245, .30), (1568, .24)):
        put(x, modes([(hz, 1.0, 3.0), (hz * 2.72, .5, 6)], 1.6, 1, 0, 20753), 0.055, g)
    return room(_press85(x[:n], 1.6), 0.9, 5200, 0.18, 20754)[:n]


def dial94(secs=2.6):
    """Nought: a finger takes the wheel all the way round (1.07 s), it goes home by itself (0.93 s, from 1.15), ten small clicks."""
    n = int(SR * secs)
    r = np.random.default_rng(20760)
    x = np.zeros(n + SR)
    t = np.arange(n) / SR
    e = np.abs(np.sin(PI * np.clip(t / 1.07, 0, 1))) ** 0.7
    x[:n] += band(r.normal(size=n), 900, 4200) * e * (0.6 + 0.4 * np.sin(2 * PI * 58 * t)) * 0.42
    for k in range(22):
        put(x, modes([(2600, .6, 90), (5200, .4, 130)], 0.05, 1, 0.5, 20761 + k), 0.03 + 1.02 * (0.5 - 0.5 * np.cos(PI * k / 21)) , 0.20)
    put(x, modes([(760, 1.0, 34), (1900, .8, 50), (3800, .5, 80)], 0.2, 1, 0.6, 20790), 1.07, 0.8)
    u = np.clip((t - 1.15) / 0.93, 0, 1)
    x[:n] += band(r.normal(size=n), 700, 3000) * np.abs(np.sin(PI * u)) ** 0.4 * 0.36 * (u > 0) * (1 + 0.6 * np.sin(2 * PI * 41 * t))
    for k in range(10):
        put(x, modes([(1500, .9, 60), (3300, .7, 90), (620, .4, 50)], 0.08, 1, 0.5, 20791 + k), 1.24 + 0.080 * k, 0.60)
    put(x, modes([(900, .8, 40), (2300, .6, 60)], 0.2, 1, 0.5, 20802), 2.08, 0.6)
    return room(x[:n], 0.6, 6000, 0.12, 20803)[:n]


def line94(secs=8.0):
    """An open line: hiss, a hum a long way off, a click from some exchange in the mountains."""
    n = int(SR * (secs + 0.8))
    r = np.random.default_rng(20810)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 900, 3300) * (0.8 + 0.2 * _wav90(np.random.default_rng(20811), n, 5)) * 0.5
    x += (np.sin(2 * PI * 120 * t) + 0.6 * np.sin(2 * PI * 240 * t + 1) + 0.5 * np.sin(2 * PI * 360 * t + 2)) * 0.05
    y = np.zeros(n)
    for k in range(9):
        put(y, modes([(1700 * r.uniform(0.7, 1.6), .7, 120)], 0.05, 1, 0.8, 20812 + k), secs * r.random(), 0.30 * r.random())
    x = x + band(y, 400, 3200)
    return loop(np.stack([x, x], 1), 0.8)


def pop94(secs=1.5):
    """Somebody eats popcorn and is not afraid."""
    n = int(SR * secs)
    r = np.random.default_rng(20830)
    x = np.zeros(n + SR)
    for k, (at, g) in enumerate(((0.06, 1.0), (0.38, .8), (0.68, .6), (0.98, .5))):
        put(x, _crust(np.random.default_rng(20831 + k), g, 0.22), at, 0.9)
    return room(band(x[:n], 180, 5200), 0.6, 4200, 0.08, 20836)[:n]


def step94(secs=0.7):
    """My foot on a wooden step."""
    n = int(SR * secs)
    r = np.random.default_rng(20840)
    x = np.zeros(n + SR)
    put(x, _wood(r, 0.7, 0.75, 0.3), 0.03, 1.0), put(x, 7.0 * _thud(r, 0.7, 0.2), 0.03, 0.8), put(x, _creak(r, 0.28, 260), 0.09, 0.16)
    return room(x[:n], 0.7, 3000, 0.16, 20841)[:n]


def boot94(secs=0.9):
    """A heavy wet boot on the same step: the wood gives, water runs out."""
    n = int(SR * secs)
    r = np.random.default_rng(20850)
    x = np.zeros(n + SR)
    put(x, _wood(r, 1.3, 0.55, 0.4), 0.03, 1.1), put(x, 11.0 * _thud(r, 1.0, 0.3), 0.03, 1.0), put(x, _creak(r, 0.42, 170), 0.10, 0.34), put(x, _squash(r, 0.22, 0.8), 0.07, 0.34)
    return room(x[:n], 0.9, 2300, 0.20, 20851)[:n]


def quilt94(secs=1.4):
    """A thick blanket that is drawn over something."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(20860)
    e = np.exp(-((t - 0.48) / 0.27) ** 2) + 0.5 * np.exp(-((t - 0.88) / 0.16) ** 2)
    x = band(r.normal(size=n), 180, 1500) * e * (0.7 + 0.3 * _wav90(np.random.default_rng(20861), n, 24)) * 2.0 + band(r.normal(size=n), 1500, 5200) * e * 0.35
    return room(x, 0.6, 2600, 0.12, 20862)[:n]


def sit94(secs=3.6):
    """They sit up: springs that are glad, wool that slides, and under it something very low that comes up with them; the top at 1.35."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(20870)
    e = np.exp(-((t - 0.70) / 0.42) ** 2)
    x = band(r.normal(size=n), 160, 1300) * e * 1.5
    for k, at in enumerate((0.10, 0.32, 0.55, 0.80, 1.02)):
        put(x, _creak(np.random.default_rng(20871 + k), 0.34, 300 - 28 * k)[: n - int(SR * at) - 1], at, 0.42)
    u = np.clip(t / 1.35, 0, 1)
    f = 62 * 2 ** (0.75 * u)
    g = np.where(t < 1.35, u ** 2.2, np.exp(-(t - 1.35) / 0.55))
    ph = 2 * PI * np.cumsum(f) / SR
    x += sum(np.sin(h * ph * (1 + 0.004 * h)) / h for h in (1, 2, 3, 5)) * g * 0.55
    return room(np.tanh(x[:n]), 1.8, 2200, 0.30, 20880)[:n]


def our94(secs=3.4):
    """Our. Everything draws breath, stops at 1.10, and one key goes down in the dark."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(20890)
    e = np.clip(t / 1.10, 0, 1) ** 3 * (t < 1.10)
    x = band(r.normal(size=n), 300, 4200) * e * 1.1 + np.sin(2 * PI * np.cumsum(110 + 70 * np.clip(t / 1.1, 0, 1) ** 2) / SR) * e * 0.4
    for m, g in ((29, 1.0), (36, .7), (42, .5), (48, .3)):
        put(x, _rhod94(m, 2.2, g, 20891 + m)[: n - int(SR * 1.12) - 1], 1.12, 0.62)
    return room(np.tanh(x[:n]), 2.2, 2600, 0.36, 20930)[:n]


def win94(secs=2.8):
    """A roof window that nobody has shut: a hinge, a sheet of glass that knocks, the night comes in."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(20940)
    x = band(r.normal(size=n), 250, 2600) * (0.35 + 0.65 * np.exp(-((t - 0.8) / 0.6) ** 2)) * np.minimum(1, t / 0.05) * np.minimum(1, (secs - t) / 0.5) * 0.8
    h = _hinge(r, 0.7, 620, 540, 0.5)
    put(x, h[: n - int(SR * 0.25) - 1], 0.25, 0.55)
    for at, g in ((0.95, .8), (1.55, .5)):
        put(x, modes([(310, .8, 16), (870, .8, 22), (2300, .6, 34), (4100, .3, 50)], 0.5, 1, 0.3, 20941 + int(9 * at)), at, 0.55 * g)
    return room(x[:n], 0.9, 4200, 0.16, 20950)[:n]


def closet94(secs=1.8):
    """A door of thin slats: a magnet lets go at 0.05, it squeaks and taps against the wall at 0.95."""
    n = int(SR * secs)
    r = np.random.default_rng(20960)
    x = np.zeros(n + SR)
    put(x, modes([(640, 1.0, 40), (1700, .8, 60), (3600, .4, 90)], 0.2, 1, 0.5, 20961), 0.05, 0.9), put(x, _hinge(r, 0.72, 760, 980, 0.6), 0.16, 0.55)
    for k in range(5):
        put(x, _wood(np.random.default_rng(20962 + k), 0.35, 1.5, 0.12), 0.93 + 0.018 * k, 0.5)
    return room(x[:n], 0.7, 4800, 0.16, 20970)[:n]


def torch94(secs=0.5):
    """The switch of a pocket torch."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, modes([(1900, 1.0, 70), (4100, .8, 110), (820, .4, 50)], 0.12, 1, 0.5, 20975), 0.02, 0.9), put(x, modes([(2700, .7, 90)], 0.08, 1, 0.5, 20976), 0.055, 0.5)
    return room(x[:n], 0.6, 5200, 0.10, 20977)[:n]


def mug94(secs=1.0):
    """A stoneware mug is put on a wooden table at 0.05."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(20980)
    put(x, modes([(1050, 1.0, 20), (2380, .7, 26), (3900, .4, 40), (380, .5, 28)], 0.6, 1, 0.2, 20981), 0.05, 0.8), put(x, _wood(r, 0.8, 0.8, 0.25), 0.05, 0.7), put(x, _slosh(int(SR * 0.4), np.random.default_rng(20982), 300, 1300, 9), 0.09, 0.25)
    return room(x[:n], 0.7, 4600, 0.14, 20983)[:n]


def sip94(secs=1.3):
    """Hot cocoa, carefully."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(20985)
    x = band(r.normal(size=n), 900, 4600) * np.exp(-((t - 0.34) / 0.17) ** 2) * (0.5 + 0.5 * np.sin(2 * PI * 31 * t) ** 2) * 1.3
    put(x, _bob88(r, 0.8)[: n - int(SR * 0.72) - 1], 0.72, 0.5)
    return room(x, 0.6, 3600, 0.08, 20986)[:n]


def front94(secs=4.6):
    """The front door: the bolt at 0.05, a heavy leaf of wood swings into the room, the weather comes in with it."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(20990)
    x = np.zeros(n + SR)
    put(x, _bolt(r, 0.10, 2600), 0.02, 1.1), put(x, _wood(r, 1.2, 0.7, 0.35), 0.16, 0.9), put(x, _hinge(r, 1.1, 250, 330, 0.7), 0.22, 0.75)
    e = np.clip((t - 0.2) / 0.9, 0, 1) ** 1.3 * np.minimum(1, (secs - t) / 1.2)
    x[:n] += band(r.normal(size=n), 180, 1100) * e * (0.6 + 0.4 * _wav90(np.random.default_rng(20991), n, 3)) * 1.3 + band(r.normal(size=n), 1100, 4200) * e * 0.28
    return room(x[:n], 1.0, 3400, 0.20, 20995)[:n]


def shut94(secs=1.6):
    """And shuts by itself: at 0.40, and the weather is outside again."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(21000)
    x = np.zeros(n + SR)
    x[:n] += band(r.normal(size=n), 180, 1400) * np.clip(1 - t / 0.42, 0, 1) * 1.1
    put(x, _wood(r, 1.7, 0.6, 0.5), 0.40, 1.1), put(x, 9.0 * _thud(r, 1.0, 0.3), 0.40, 0.8), put(x, _bolt(r, 0.06, 2200), 0.50, 0.7)
    return room(x[:n], 1.0, 2600, 0.24, 21001)[:n]


def drip94(secs=3.2):
    """Snow that melts off a coat on to a mat."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(21010)
    for k, at in enumerate((0.10, 0.62, 0.86, 1.55, 2.02, 2.60)):
        put(x, _drop(21011 + k, 900 * r.uniform(0.7, 1.5), 0.6), at, 0.7)
    x[:n] += band(r.normal(size=n), 300, 1500) * 0.05
    return room(x[:n], 0.9, 3800, 0.24, 21020)[:n]


CABINSET94 = dict(rhod94=(rhod94, 0.80), low94=(low94, 0.80), room94=(room94, 0.62), loft94=(loft94, 0.62), wind94=(wind94, 0.70), snore94=(snore94, 0.80), bell94=(bell94, 0.88), lift94=(lift94, 0.74), hang94=(hang94, 0.90), dial94=(dial94, 0.78), line94=(line94, 0.50), pop94=(pop94, 0.70),
                  step94=(step94, 0.72), boot94=(boot94, 0.84), quilt94=(quilt94, 0.70), sit94=(sit94, 0.86), our94=(our94, 0.86), win94=(win94, 0.74), closet94=(closet94, 0.76), torch94=(torch94, 0.60), mug94=(mug94, 0.70), sip94=(sip94, 0.60), front94=(front94, 0.86), shut94=(shut94, 0.88), drip94=(drip94, 0.62))


# ---------------------------------------------------------------- EP95: never do the dishes on a Tuesday night
B95 = 0.52
# (beat, length, midi, force): eight bars of three, for wet fingers on the rims of glasses
TUNE95 = [(0, 2, 76, .8), (2, 1, 79, .6), (3, 2, 77, .8), (5, 1, 74, .5), (6, 1, 72, .7), (7, 1, 74, .6), (8, 1, 76, .7), (9, 3, 74, .8), (12, 2, 79, .8), (14, 1, 83, .7), (15, 2, 81, .8), (17, 1, 77, .6), (18, 1, 76, .7), (19, 1, 72, .6), (20, 1, 71, .7), (21, 3, 72, .9)]
BASS95 = [(48, 64, 67), (50, 65, 69), (52, 67, 72), (43, 62, 67), (48, 64, 67), (53, 65, 69), (55, 64, 71), (48, 60, 64)]


def _wet95(midi, secs, force, seed, rub=0.5):
    """A wet finger goes round the rim of a glass: it starts late, swells, and trembles with the finger's round."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 440 * 2 ** ((midi - 69) / 12) * (1 + 0.0016 * np.sin(seed * 2.1))
    w = 2 * PI * r.uniform(2.6, 3.4) * t + r.uniform(0, 6)
    ph = 2 * PI * np.cumsum(f * (1 + 0.0011 * np.sin(w))) / SR
    x = np.sin(ph) + 0.10 * np.sin(2.0 * ph + 1) + 0.055 * np.sin(2.76 * ph) + 0.03 * np.sin(4.1 * ph + 2)
    x *= 1 + 0.16 * np.sin(w + 1)
    a = np.minimum(1, t / 0.11) ** 1.4 * np.minimum(1, np.maximum(0, secs - t) / 0.28) ** 1.2
    y = band(r.normal(size=n), min(f * 2.2, 5000), min(f * 5.0, 11000)) * (0.5 + 0.5 * np.sin(w)) * rub * 0.05
    return (x * 0.8 + y) * a * force


def glass95(secs=14.6):
    """Her tune: eight bars of 1.56 s from 0.02, a slow waltz on glasses, with a plucked string under it."""
    n = int(SR * secs)
    x, z = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    for i, (a, d, k, g) in enumerate(TUNE95):
        put(x, _wet95(k, d * B95 + 0.42, g, 21100 + i), 0.02 + a * B95 - 0.02 * (a > 0), 0.42)
    for i, (b, *c) in enumerate(BASS95):
        put(z, _pizz78(b, 0.8, 21130 + i), 0.02 + 3 * i * B95, 0.30)
        for q in (1, 2):
            for j, m in enumerate(c):
                put(z, _pizz78(m, 0.42, 21140 + 4 * i + j + 40 * q), 0.02 + (3 * i + q) * B95 + 0.012 * j, 0.13)
    y = room(x[:n] + 0.8 * z[:n], 1.3, 5200, 0.42, 21200)[:n]
    return y


def low95(secs=14.6):
    """The same from very near, one octave down and half as fast: four bars of 3.12 s from 0.02."""
    n = int(SR * secs)
    x = np.zeros(n + 8 * SR)
    for i, (a, d, k, g) in enumerate([q for q in TUNE95 if q[0] < 12]):
        k = k - 12 - (1 if k % 12 in (4, 9) else 0)
        put(x, _wet95(k, d * 2 * B95 + 0.9, g * 0.8, 21210 + i, 1.6), 0.02 + a * 2 * B95, 0.40)
    for i, b in enumerate((41, 38, 44, 43)):
        put(x, _bow91(b, 3.5, 0.7, 21230 + i, 1.2), 0.02 + 3.12 * i, 0.16), put(x, _wet95(b + 24, 3.4, 0.5, 21240 + i, 2.0), 0.02 + 3.12 * i, 0.18), put(x, _wet95(b + 25, 3.0, 0.3, 21250 + i, 1.0), 0.3 + 3.12 * i, 0.10)
    return room(x[:n], 1.8, 3400, 0.5, 21260)[:n]


def kit95(secs=13.0):
    """A kitchen at night: a lamp that hums, an old refrigerator behind the wall."""
    def f(r):
        n = int(SR * (secs + 1))
        t = np.arange(n) / SR
        x = 0.05 * band(r.normal(size=n), 90, 700) + 0.012 * band(r.normal(size=n), 1500, 5000)
        x += 0.030 * np.sin(2 * PI * 60 * t) + 0.018 * np.sin(2 * PI * 120 * t + 1) + 0.006 * np.sin(2 * PI * 360 * t)
        return x * (1 + 0.12 * np.sin(2 * PI * 0.4 * t))
    return loop(wide(f, (21270, 21271)), 1.0)


def tap95(secs=8.0):
    """The tap runs into a sink full of suds."""
    def f(r):
        n = int(SR * (secs + 1))
        x = 0.35 * _slosh(n, r, 500, 3800, 9) + 0.20 * _slosh(n, r, 180, 700, 5)
        return x + 0.25 * _bubbles(r, secs + 1.2, 16, 300, 900)[:n]
    return loop(wide(f, (21272, 21273)), 1.0)


def rain95(secs=13.0):
    """Rain on the step, on the little roof of the lamp, on the pane."""
    def f(r):
        n = int(SR * (secs + 1))
        x = 0.24 * band(r.normal(size=n), 700, 7000) * (0.85 + 0.15 * _gust(r, n, 0.2)) + 0.10 * band(r.normal(size=n), 150, 600)
        for at in r.uniform(0, secs + 0.8, 190):
            put(x, modes([(r.uniform(900, 2600), 1.0, 60), (r.uniform(2600, 5200), 0.5, 90)], 0.09, r.uniform(0.1, 0.45), 0.3, int(r.integers(1 << 30))), at, 0.5)
        return x
    return loop(wide(f, (21274, 21275)), 1.0)


def _slip95(r, secs, f0, f1, g=1.0, stick=17):
    """A wet palm on glass: it sticks and slips, and the pane sings."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    u = t / secs
    f = f0 + (f1 - f0) * u ** 1.3 + 26 * np.sin(2 * PI * stick * t + r.uniform(0, 6)) + 10 * np.sin(2 * PI * 5.3 * t)
    ph = 2 * PI * np.cumsum(f) / SR
    x = np.sin(ph) + 0.55 * np.sin(2 * ph + 0.6) + 0.30 * np.sin(3 * ph) + 0.16 * np.sin(5 * ph)
    a = (0.5 + 0.5 * np.sin(2 * PI * stick * t)) ** 2 * 0.7 + 0.3
    e = np.sin(PI * np.clip(u, 0, 1)) ** 0.6
    return (x * a + 0.35 * band(r.normal(size=n), 1800, 6500)) * e * g


def rub95(secs=1.6):
    """Her hand goes down the pane."""
    r = np.random.default_rng(21276)
    x = np.zeros(int(SR * secs))
    put(x, _slip95(r, 0.55, 520, 760), 0.02, 0.5), put(x, _slip95(r, 0.70, 700, 430, 0.9, 13), 0.66, 0.5)
    return inside(x, 0.5, 4200, 0.35, 21277)


def palm95(secs=0.7):
    """A flat wet hand is laid on the glass."""
    r = np.random.default_rng(21278)
    x = np.zeros(int(SR * secs))
    put(x, modes([(150, 1.0, 26), (310, 0.7, 34), (930, 0.3, 40), (1750, 0.16, 60)], 0.4, 1.0, 0.4, 21279), 0.03, 0.8), put(x, band(r.normal(size=int(SR * 0.09)), 900, 5000) * np.linspace(1, 0, int(SR * 0.09)) ** 2, 0.03, 0.5)
    return inside(x, 0.5, 3600, 0.3, 21280)


def key95(secs=1.0):
    """The key trembles in its lock."""
    r = np.random.default_rng(21281)
    x = np.zeros(int(SR * secs))
    for i in range(13):
        put(x, modes([(r.uniform(2300, 3400), 1.0, 60), (r.uniform(4100, 6200), 0.7, 85), (780, 0.4, 55)], 0.12, r.uniform(0.3, 1.0) * np.sin(PI * (i + 1) / 14), 0.7, 21282 + i), 0.03 + 0.062 * i + r.uniform(0, 0.012), 0.5)
    return inside(x, 0.4, 6000, 0.25, 21296)


def lock95(secs=1.2):
    """The key is turned: the bolt goes over at 0.18 s."""
    r = np.random.default_rng(21297)
    x = np.zeros(int(SR * secs))
    put(x, modes([(2600, 1.0, 50), (4700, 0.5, 80)], 0.15, 0.6, 0.6, 21298), 0.02, 0.4)
    put(x, modes([(210, 1.0, 26), (540, 0.9, 32), (1240, 0.7, 42), (2700, 0.5, 60), (4300, 0.3, 80)], 0.5, 1.0, 1.0, 21299), 0.18, 1.0), put(x, modes([(330, 0.6, 30), (1700, 0.5, 60)], 0.3, 0.6, 0.5, 21300), 0.235, 0.6)
    return inside(x, 0.7, 4600, 0.35, 21301)


def _straw95(r, secs, force=1.0):
    """A bundle of stiff straw meets the floor."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 1300, 7000) * np.exp(-t * 17) * 0.6
    for at in np.abs(r.normal(0, 0.05, 34)):
        put(x, modes([(r.uniform(1500, 4800), 1.0, 130)], 0.05, r.uniform(0.2, 0.8), 0.8, int(r.integers(1 << 30))), min(at, secs - 0.06), 0.35)
    return x * force


def hop95(secs=0.6):
    """The broom hops: straw and a wooden knock at 0.03 s."""
    r = np.random.default_rng(21302)
    x = np.zeros(int(SR * secs))
    put(x, _straw95(r, 0.45), 0.03, 0.9), put(x, _wood(r, 0.8, 0.75, 0.35), 0.03, 0.7), put(x, _thud(r, 0.5, 0.35), 0.03, 1.6)
    return inside(x, 0.5, 4200, 0.35, 21303)


def stand95(secs=1.0):
    """It stands up from the wall."""
    r = np.random.default_rng(21304)
    x = np.zeros(int(SR * secs))
    put(x, _creak(r, 0.35, 300), 0.02, 0.6), put(x, _straw95(r, 0.35, 0.7), 0.24, 0.8), put(x, _wood(r, 0.6, 1.3, 0.3), 0.30, 0.5)
    return inside(x, 0.5, 4200, 0.35, 21305)


def bend95(secs=1.7):
    """A stick bows, as wood should not."""
    r = np.random.default_rng(21306)
    x = np.zeros(int(SR * secs))
    put(x, _creak(r, 1.0, 230), 0.02, 1.0), put(x, _creak(r, 0.7, 410), 0.45, 0.5)
    return inside(x, 0.6, 3600, 0.4, 21307)


def _fizz95(r, secs, rate, lo=2200, hi=9000):
    """Foam: a great many small bubbles that burst."""
    n = int(SR * secs)
    x = 0.05 * band(r.normal(size=n), lo, hi)
    for at in np.sort(r.uniform(0, max(0.05, secs - 0.03), int(rate * secs))):
        put(x, modes([(r.uniform(lo, hi), 1.0, 260)], 0.02, r.uniform(0.05, 0.5), 0.2, int(r.integers(1 << 30))), at, 0.55)
    return x


def scrub95(secs=3.0):
    """A sponge full of suds goes round and round on a plate, two rounds a second and a half."""
    def f(r):
        n = int(SR * (secs + 0.5))
        t = np.arange(n) / SR
        w = 0.5 + 0.5 * np.sin(2 * PI * (4 / 3) * t + 0.4)
        x = 0.40 * band(r.normal(size=n), 700, 3600) * (0.25 + 0.75 * w ** 1.5) + 0.18 * band(r.normal(size=n), 200, 600) * w
        x += 0.8 * _fizz95(r, secs + 0.5, 130)[:n]
        for k in range(int((secs + 0.5) * 4 / 3)):
            put(x, _slip95(r, 0.12, 1500, 2100, r.uniform(0.2, 0.6), 40), 0.15 + 0.75 * k + r.uniform(0, 0.1), 0.10)
        return x
    return loop(wide(f, (21308, 21309)), 0.5)


def wipe95(secs=1.6):
    """One long wet stroke; what was there is gone."""
    r = np.random.default_rng(21310)
    n = int(SR * secs)
    u = np.arange(n) / n
    x = 0.45 * band(r.normal(size=n), 500, 4200) * np.sin(PI * np.minimum(1, u * 1.12)) ** 1.2 * (u < 0.893)
    x += 0.7 * _fizz95(r, secs, 150)[:n] * np.minimum(1, u * 5)
    put(x, _slip95(r, 0.30, 1250, 2300, 0.9, 30), 1.05, 0.22)
    return inside(x, 0.5, 6000, 0.3, 21311)


def petal95(secs=1.9):
    """The painted flowers let go of the plate, one after the other."""
    r = np.random.default_rng(21312)
    x = np.zeros(int(SR * secs))
    for i, k in enumerate((95, 91, 93, 88, 86)):
        put(x, _glass79(k, 0.8, 0.7 - 0.06 * i, 21313 + i) if False else modes([(440 * 2 ** ((k - 69) / 12), 1.0, 9), (440 * 2 ** ((k - 69) / 12) * 2.71, 0.4, 16), (440 * 2 ** ((k - 69) / 12) * 5.1, 0.15, 30)], 0.7, 0.7, 0.1, 21313 + i), 0.03 + (0.0, 0.10, 0.26, 0.36, 0.52)[i], 0.34)
        put(x, _drop(21320 + i, r.uniform(700, 1100), 0.8), 0.72 + (0.0, 0.10, 0.26, 0.36, 0.52)[i], 0.30)
    return room(x, 0.8, 6500, 0.4, 21326)[:int(SR * secs)]


def rise95(secs=2.4):
    """Something tall and white comes up behind: suds that swell, and a glass that is far too low. Whole at 1.5 s."""
    r = np.random.default_rng(21327)
    n = int(SR * secs)
    u = np.arange(n) / SR
    e = np.minimum(1, u / 1.5) ** 2 * np.minimum(1, np.maximum(0, secs - u) / 0.7)
    x = 1.0 * _fizz95(r, secs, 190, 1500, 7000)[:n] * e + 0.22 * band(r.normal(size=n), 140, 520) * e
    for m, g in ((38, 0.5), (45, 0.4), (50, 0.35), (51, 0.22)):
        x += 0.32 * _wet95(m + 12, secs, g, 21328 + m, 1.5)[:n] * e
    return room(x, 1.2, 4200, 0.45, 21390)[:n]


def bub95(secs=6.0):
    """Soap bubbles, near: they wobble past, some of them end."""
    def f(r):
        n = int(SR * (secs + 0.6))
        x = np.zeros(n)
        for at in r.uniform(0, secs + 0.3, 26):
            hz = r.uniform(700, 1900)
            q = int(SR * 0.05)
            t = np.arange(q) / SR
            put(x, np.sin(2 * PI * (hz * t + 5200 * t * t)) * np.exp(-t * 90), at, r.uniform(0.08, 0.4)), put(x, band(r.normal(size=300), 3000, 9000) * np.linspace(1, 0, 300) ** 2, at, r.uniform(0.05, 0.25))
        return x + 0.10 * _fizz95(r, secs + 0.6, 20)[:n]
    return loop(wide(f, (21391, 21392)), 0.6)


def glide95(secs=1.6):
    """She moves: a heavy smooth hem over tiles."""
    r = np.random.default_rng(21393)
    n = int(SR * secs)
    u = np.arange(n) / n
    x = 0.5 * band(r.normal(size=n), 220, 1500) * np.sin(PI * u) ** 1.3 + 0.12 * band(r.normal(size=n), 2000, 5000) * np.sin(PI * u) ** 2
    put(x, _slip95(r, 0.35, 330, 420, 0.6, 21), 0.55, 0.18)
    return inside(x, 0.6, 3400, 0.4, 21394)


def plate95(secs=0.8):
    """One plate more on the pile."""
    r = np.random.default_rng(21395)
    x = np.zeros(int(SR * secs))
    put(x, modes([(820, 1.0, 16), (1730, 0.9, 20), (2960, 0.6, 26), (4400, 0.35, 34), (260, 0.4, 30)], 0.6, 0.9, 0.7, 21396), 0.03, 0.7), put(x, modes([(900, 0.6, 24), (1880, 0.7, 28), (3200, 0.4, 36)], 0.4, 0.6, 0.6, 21397), 0.095, 0.5)
    return inside(x, 0.5, 6000, 0.3, 21398)


def chair95(secs=0.45):
    """One step of a chair: two wooden feet, one a little late. At 0.02 s."""
    r = np.random.default_rng(21399)
    x = np.zeros(int(SR * secs))
    put(x, _wood(r, 0.9, 1.15, 0.3), 0.02, 0.8), put(x, _wood(r, 0.6, 1.42, 0.3), 0.052, 0.6), put(x, _thud(r, 0.35, 0.3), 0.02, 1.2)
    return inside(x, 0.5, 4600, 0.35, 21400)


def wake95(secs=1.4):
    """A thing hears that it is meant: it gives a jerk, and rattles."""
    r = np.random.default_rng(21401)
    x = np.zeros(int(SR * secs))
    for i, at in enumerate((0.03, 0.16, 0.25, 0.33, 0.40, 0.47, 0.55, 0.65)):
        put(x, _wood(r, 0.9 * 0.86 ** i, 1.0 + 0.5 * (i % 2), 0.3), at, 0.7)
    put(x, _creak(r, 0.5, 260), 0.05, 0.5)
    return inside(x, 0.5, 4400, 0.35, 21402)


def creep95(secs=5.0):
    """A rug on its way, and what else is shuffling."""
    def f(r):
        n = int(SR * (secs + 0.6))
        t = np.arange(n) / SR
        w = np.maximum(0, np.sin(2 * PI * 1.1 * t)) ** 1.4
        x = 0.5 * band(r.normal(size=n), 260, 1700) * w
        for at in np.arange(0.1, secs + 0.4, 0.31):
            put(x, _wood(r, r.uniform(0.2, 0.55), r.uniform(0.8, 1.6), 0.3), at + r.uniform(-0.06, 0.06), 0.35)
        return x
    return loop(wide(f, (21403, 21404)), 0.6)


def splat95(secs=0.8):
    """Jam, thrown well. At 0.03 s."""
    r = np.random.default_rng(21405)
    x = np.zeros(int(SR * secs))
    put(x, _lick88(r, 0.22, 200, 2600, 1.2), 0.03, 0.9), put(x, _thud(r, 0.6, 0.35), 0.03, 2.2), put(x, _squash(r, 0.2, 0.7), 0.05, 0.4)
    for i in range(6):
        put(x, _lick88(r, 0.05, 700, 4200, 0.5), 0.12 + 0.05 * i + r.uniform(0, 0.03), 0.35)
    return inside(x, 0.5, 4200, 0.35, 21406)


def must95(secs=2.0):
    """A bottle of mustard, nearly empty, is asked for everything it has."""
    r = np.random.default_rng(21407)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 95 + 45 * np.interp(t, (0, .4, .7, 1.1, 1.5, 2.0), (0.1, 0.9, 0.3, 1.0, 0.5, 1.4))
    ph = np.cumsum(f) / SR
    e = np.interp(t, (0, .05, .55, .62, .72, 1.25, 1.36, 1.46, 1.72, 1.80, 2.0), (0, 1, .8, .15, .9, .8, .1, 1, .9, 0, 0))
    x = band((np.modf(ph)[0] < 0.22) * r.uniform(0.5, 1.0, n), 180, 2400) * e * 0.9 + 0.22 * band(r.normal(size=n), 700, 4200) * e
    return inside(x, 0.4, 3600, 0.25, 21408)


def choc95(secs=2.6):
    """Hot chocolate is poured out on wool: thick, and it goes on for a while."""
    r = np.random.default_rng(21409)
    n = int(SR * secs)
    g = np.interp(np.arange(n) / SR, (0, .12, .3, 1.6, 1.95, 2.3, 2.6), (0, .3, 1, .9, .25, 0, 0))
    x = 0.55 * _pour(r, secs, g)[:n] + 0.4 * band(r.normal(size=n), 160, 900) * g * 0.6
    for at in (2.0, 2.16, 2.36):
        put(x, _drop(21410 + int(at * 10), 520, 1.0), at, 0.4)
    return inside(x, 0.5, 3200, 0.3, 21440)


def lens95(secs=1.7):
    """The sponge comes over us: the biggest wipe of all. It starts at 0.03 s and is shut at 0.95 s."""
    r = np.random.default_rng(21441)
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.interp(t, (0, .06, .8, .98, 1.25, 1.7), (0, .7, 1, .8, .25, 0))
    x = 0.55 * band(r.normal(size=n), 260, 3600) * e + 0.9 * _fizz95(r, secs, 240, 1800, 8000)[:n] * np.interp(t, (0, .3, .95, 1.7), (.2, 1, 1, .4))
    put(x, _slip95(r, 0.42, 420, 900, 1.0, 22), 0.12, 0.45), put(x, _slip95(r, 0.38, 640, 1500, 1.0, 27), 0.56, 0.45), put(x, _thud(r, 1.0, 0.5), 0.93, 4.0)
    return inside(x, 0.6, 5200, 0.3, 21442)


def open95(secs=1.8):
    """The back door flies open (0.05 s): the night comes in."""
    r = np.random.default_rng(21443)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    put(x, modes([(180, 1.0, 22), (430, 0.8, 30), (1500, 0.5, 48), (3100, 0.3, 70)], 0.4, 1.0, 0.8, 21444), 0.05, 0.8), put(x, _hinge(r, 0.36, 250, 420, 0.7), 0.07, 0.4)
    x += 0.5 * band(r.normal(size=n), 180, 1500) * np.interp(t, (0, .06, .3, .8, 1.8), (0, .3, 1, .4, .15))
    put(x, _wood(r, 1.0, 0.7, 0.3), 0.46, 0.7)
    return inside(x, 0.7, 3600, 0.4, 21445)


def slam95(secs=1.2):
    """And it is shut again. At 0.05 s."""
    r = np.random.default_rng(21446)
    x = np.zeros(int(SR * secs))
    put(x, modes([(74, 1.0, 11), (128, 0.9, 15), (262, 0.7, 22), (690, 0.4, 36), (1800, 0.2, 60)], 0.8, 1.2, 0.8, 21447), 0.05, 0.9), put(x, _iron(r, 0.5, 0.4, 1.7), 0.09, 0.4)
    for i in range(5):
        put(x, modes([(r.uniform(2100, 3900), 1.0, 60)], 0.12, 0.5 * 0.75 ** i, 0.5, 21448 + i), 0.11 + 0.055 * i, 0.4)
    return inside(x, 0.8, 3600, 0.45, 21460)


def melt95(secs=6.4):
    """She gets smaller all night: the same three glasses, each time higher and thinner, and the suds."""
    r = np.random.default_rng(21461)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i, (at, k) in enumerate(((0.05, 60), (0.55, 64), (1.05, 67), (1.65, 65), (2.15, 69), (2.65, 72), (3.20, 72), (3.65, 76), (4.10, 79), (4.60, 84), (5.00, 88), (5.40, 91))):
        put(x, _wet95(k, 0.95 - 0.04 * i, 0.75 - 0.045 * i, 21462 + i, 1.0), at, 0.40)
    x = x[:n] + 0.8 * _fizz95(r, secs, 90, 2500, 9000)[:n] * np.interp(np.arange(n) / n, (0, .2, .6, 1), (.2, 1, 1, .1))
    return room(x, 1.4, 5200, 0.45, 21480)[:n]


def dot95(secs=0.35):
    """One freckle: the tip of a fork with jam on it. At 0.02 s."""
    r = np.random.default_rng(21481)
    x = np.zeros(int(SR * secs))
    put(x, _lick88(r, 0.07, 500, 3200, 0.9), 0.02, 0.8), put(x, modes([(3400, 1.0, 30), (5600, 0.5, 45)], 0.2, 0.25, 0.1, 21482), 0.06, 0.3)
    return inside(x, 0.3, 5200, 0.2, 21483)


def bar95(secs=1.4):
    """What is left of her, on the stone: a small bright drop, and quiet."""
    x = np.zeros(int(SR * secs))
    put(x, modes([(1180, 1.0, 5), (3240, 0.35, 9), (6100, 0.12, 16)], 1.2, 0.7, 0.05, 21484), 0.03, 0.4), put(x, _drop(21485, 640, 1.0), 0.03, 0.3)
    return room(x, 0.9, 6200, 0.4, 21486)[:int(SR * secs)]


def lather95(secs=4.0):
    """Two hands and a piece of soap."""
    def f(r):
        n = int(SR * (secs + 0.5))
        t = np.arange(n) / SR
        w = 0.5 + 0.5 * np.sin(2 * PI * 1.75 * t)
        x = 0.35 * band(r.normal(size=n), 500, 3000) * (0.2 + 0.8 * w ** 2) + 0.7 * _fizz95(r, secs + 0.5, 120)[:n]
        for k in range(int((secs + 0.4) * 1.75)):
            put(x, _lick88(r, 0.10, 300, 2200, r.uniform(0.3, 0.7)), 0.2 + 0.571 * k, 0.4)
        return x
    return loop(wide(f, (21487, 21488)), 0.5)


def hands95(secs=1.6):
    """My hands hear their name: ten small joints, and one glass that was not there before."""
    r = np.random.default_rng(21489)
    n = int(SR * secs)
    x = np.zeros(n)
    for i in range(10):
        put(x, modes([(r.uniform(1100, 2300), 1.0, 90), (r.uniform(260, 420), 0.6, 60)], 0.08, r.uniform(0.4, 1.0), 0.9, 21490 + i), 0.03 + 0.026 * i + r.uniform(0, 0.012), 0.6)
    x += 0.34 * _wet95(76, secs, 0.9, 21510, 1.5)[:n] + 0.24 * _wet95(77, secs, 0.7, 21511, 1.5)[:n] + 0.18 * _wet95(52, secs, 0.8, 21512, 1.0)[:n]
    return room(x, 1.0, 4600, 0.4, 21513)[:n]


def drip95(secs=3.4):
    """The tap, turned off."""
    x = np.zeros(int(SR * secs))
    for i, at in enumerate((0.10, 1.12, 2.32)):
        put(x, _drop(21514 + i, (760, 720, 800)[i], 0.9), at, 0.5)
    return room(x, 0.9, 4200, 0.45, 21520)[:int(SR * secs)]


SOAPSET95 = dict(glass95=(glass95, 0.80), low95=(low95, 0.80), kit95=(kit95, 0.62), tap95=(tap95, 0.66), rain95=(rain95, 0.66), rub95=(rub95, 0.76), palm95=(palm95, 0.80), key95=(key95, 0.72), lock95=(lock95, 0.86), hop95=(hop95, 0.86), stand95=(stand95, 0.80), bend95=(bend95, 0.78),
                 scrub95=(scrub95, 0.72), wipe95=(wipe95, 0.78), petal95=(petal95, 0.78), rise95=(rise95, 0.82), bub95=(bub95, 0.66), glide95=(glide95, 0.74), plate95=(plate95, 0.80), chair95=(chair95, 0.84), wake95=(wake95, 0.84), creep95=(creep95, 0.74), splat95=(splat95, 0.88), must95=(must95, 0.80),
                 choc95=(choc95, 0.80), lens95=(lens95, 0.90), open95=(open95, 0.88), slam95=(slam95, 0.92), melt95=(melt95, 0.78), dot95=(dot95, 0.78), bar95=(bar95, 0.76), lather95=(lather95, 0.70), hands95=(hands95, 0.82), drip95=(drip95, 0.70))


# ---------------------------------------------------------------- EP96: every roof has footprints, except ours
B96 = 0.50
# (beat, length, midi, force): eight bars of four, a clarinet on its toes
TUNE96 = [(0, .45, 69, .8), (1, .45, 72, .6), (1.5, .45, 71, .5), (2, .45, 69, .7), (3, .45, 64, .6), (4, .45, 68, .8), (5, .45, 71, .6), (5.5, .45, 69, .5), (6, 1.5, 68, .7),
          (8, .45, 69, .8), (9, .45, 72, .6), (9.5, .45, 74, .5), (10, .45, 76, .8), (11, .45, 72, .6), (12, .45, 71, .7), (12.5, .45, 72, .5), (13, .45, 71, .6), (14, 1.6, 68, .8),
          (16, .45, 65, .8), (17, .45, 69, .6), (17.5, .45, 72, .5), (18, .45, 77, .8), (19, .45, 76, .6), (20, .45, 74, .7), (21, .45, 72, .6), (21.5, .45, 71, .5), (22, 1.5, 72, .7),
          (24, .45, 71, .7), (25, .45, 68, .6), (25.5, .45, 71, .5), (26, .45, 74, .7), (27, .45, 71, .6), (28, 2.6, 69, .8)]
BASS96 = [(45, 52, 57), (40, 52, 56), (45, 52, 57), (40, 50, 56), (41, 53, 57), (43, 50, 55), (40, 50, 56), (45, 52, 57)]


def _clar96(midi, secs, force, seed, dark=1.0):
    """A clarinet in its low register: only the odd partials, a soft tongue, a little air."""
    r = np.random.default_rng(seed)
    n = int(SR * (secs + 0.10))
    t = np.arange(n) / SR
    f = 440 * 2 ** ((midi - 69) / 12) * (1 - 0.010 * np.exp(-t * 34)) * (1 + 0.0022 * np.sin(2 * PI * 4.9 * t + r.uniform(0, 6)) * np.minimum(1, t / 0.4))
    ph = 2 * PI * np.cumsum(f) / SR
    a = np.minimum(1, t / 0.022) ** 1.3 * np.minimum(1, np.maximum(0, secs - t) / 0.075) ** 1.2 * (0.72 + 0.28 * np.exp(-t * 7))
    x = sum(g * a ** (0.7 + 0.12 * k) * np.sin(k * ph + 0.3 * k) for k, g in ((1, 1.0), (2, 0.05), (3, 0.42), (5, 0.20 * dark), (7, 0.11 * dark), (9, 0.05 * dark)))
    return (x * a ** 0.4 + 0.05 * band(r.normal(size=n), 1200, 5200) * a) * force


def tune96(secs=16.6):
    """Eight bars of 2.0 s from 0.02: the clarinet walks on its toes, a plucked bass steps in between."""
    n = int(SR * secs)
    x, z = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    for i, (a, d, k, g) in enumerate(TUNE96):
        put(x, _clar96(k, d * B96, g, 21600 + i), 0.02 + a * B96, 0.26)
    for i, (b, *c) in enumerate(BASS96):
        put(z, _pizz78(b, 0.9, 21640 + i), 0.02 + 4 * i * B96, 0.34), put(z, _pizz78(c[0], 0.6, 21650 + i), 0.02 + (4 * i + 2) * B96, 0.24)
        for q in (1, 3):
            for j, m in enumerate(c[1:] + [c[0] + 12]):
                put(z, _pizz78(m, 0.4, 21660 + 4 * i + j + 40 * q), 0.02 + (4 * i + q) * B96 + 0.010 * j, 0.10)
    return room(x[:n] + z[:n], 1.1, 4600, 0.36, 21800)[:n]


def low96(secs=16.8):
    """The same under the snow: four bars of 4.0 s from 0.02. A bass clarinet, a bow, now and then one pluck."""
    n = int(SR * secs)
    x = np.zeros(n + 8 * SR)
    for i, (a, d, k, g) in enumerate(((0, 3.4, 45, .8), (2.0, 1.2, 52, .4), (4, 3.4, 44, .8), (6.4, 1.0, 50, .4), (8, 3.4, 41, .8), (10.0, 1.2, 48, .4), (12, 2.0, 40, .8), (14.0, 1.9, 46, .7))):
        put(x, _clar96(k, d, g, 21810 + i, 0.55), 0.02 + a, 0.32)
    for i, b in enumerate((33, 32, 29, 28)):
        put(x, _bow91(b + 12, 3.9, 0.6, 21820 + i, 1.4), 0.02 + 4 * i, 0.15), put(x, _pizz78(b + 12, 0.9, 21830 + i), 0.02 + 4 * i, 0.30), put(x, _pizz78(b + 25, 0.35, 21840 + i), 3.02 + 4 * i, 0.16)
    return room(x[:n], 1.8, 2800, 0.48, 21850)[:n]


def still96(secs=14.0):
    """A town under new snow, at night: a very thin wind, far off the sea, a tick of frost."""
    def f(r):
        n = int(SR * (secs + 1))
        g = _gust(r, n, 0.15)
        x = 0.20 * band(r.normal(size=n), 180, 620) * g + 0.045 * band(r.normal(size=n), 900, 2400) * g ** 2 + 0.16 * band(r.normal(size=n), 50, 160) * (0.6 + 0.4 * np.sin(2 * PI * np.arange(n) / SR / 7.0))
        for at in r.uniform(0, secs + 0.6, 9):
            put(x, modes([(r.uniform(2600, 5200), 1.0, 90), (r.uniform(700, 1300), 0.5, 60)], 0.08, r.uniform(0.05, 0.22), 0.4, int(r.integers(1 << 30))), at, 0.4)
        return x
    return loop(wide(f, (21860, 21861)), 1.0)


def dawn96(secs=13.0):
    """The morning after: everything muffled, two gulls a long way off, someone's shovel."""
    def f(r):
        n = int(SR * (secs + 1))
        x = 0.16 * band(r.normal(size=n), 120, 520) * _gust(r, n, 0.35) + 0.030 * band(r.normal(size=n), 1200, 3600)
        return x
    y = loop(wide(f, (21862, 21863)), 1.0)
    r = np.random.default_rng(21864)
    z = np.zeros(len(y))
    for at, f0, g in ((2.1, 1250, .8), (2.62, 1190, .7), (3.05, 1130, .5), (8.4, 1400, .5), (8.8, 1330, .45)):
        q = int(SR * 0.34)
        t = np.arange(q) / SR
        w = f0 * (1 + 0.30 * np.sin(PI * np.minimum(1, t / 0.30)) ** 2)
        ph = 2 * PI * np.cumsum(w) / SR
        put(z, (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * np.sin(PI * np.minimum(1, t / 0.33)) ** 1.2, at, 0.040 * g)
    for at in (5.2, 6.35, 10.3, 11.5):
        put(z, band(r.normal(size=int(SR * 0.42)), 700, 3000) * np.sin(PI * np.linspace(0, 1, int(SR * 0.42))) ** 0.7, at, 0.030), put(z, _iron(r, 0.3, 0.3, 1.2), at + 0.30, 0.018)
    y[:, 0] += z * 0.9
    y[:, 1] += np.roll(z, 300) * 0.7
    return y


def breath96(secs=5.6):
    """Something as big as a house sleeps: out from 0.0 s, a rest, in from 3.1 s. One loop is one breath."""
    r = np.random.default_rng(21865)
    n = int(SR * secs)
    t = np.arange(n) / SR
    out = np.interp(t, (0, .25, .9, 2.2, 2.7, 5.6), (0, .8, 1, .25, 0, 0))
    inn = np.interp(t, (0, 3.1, 3.8, 4.8, 5.3, 5.6), (0, 0, .6, .75, .1, 0))
    x = 0.8 * band(r.normal(size=n), 70, 420) * out + 0.30 * band(r.normal(size=n), 420, 1500) * out ** 2
    x += 0.5 * band(r.normal(size=n), 110, 640) * inn + 0.16 * band(r.normal(size=n), 700, 2100) * inn ** 2
    w = 2 * PI * np.cumsum(23 + 3 * np.sin(2 * PI * t / secs)) / SR
    x += 0.55 * band(np.maximum(0, np.sin(w)) ** 6, 45, 420) * out * 1.2          # it rumbles a little
    y = np.stack([x, np.roll(x, 420)], 1)
    k = int(SR * 0.02)
    y[:k] *= np.linspace(0, 1, k)[:, None]
    y[-k:] *= np.linspace(1, 0, k)[:, None]
    return y


def hoof96(secs=0.4):
    """One small hoof goes into deep snow, on tiptoe. At 0.03 s."""
    r = np.random.default_rng(21866)
    x = np.zeros(int(SR * secs))
    put(x, _crust(r, 0.8, 0.22), 0.03, 0.8), put(x, _thud(r, 0.5, 0.25), 0.035, 3.0), put(x, modes([(410, 1.0, 60), (900, 0.4, 80)], 0.12, 0.5, 0.4, 21867), 0.03, 0.35)
    return inside(x, 0.4, 3800, 0.22, 21868)


def slate96(secs=0.45):
    """The same on a roof: under the snow there are slates. At 0.03 s."""
    r = np.random.default_rng(21869)
    x = np.zeros(int(SR * secs))
    put(x, _crust(r, 0.6, 0.18), 0.03, 0.6), put(x, modes([(1240, 1.0, 48), (2150, 0.7, 60), (3380, 0.4, 80), (300, 0.6, 34)], 0.25, 0.8, 0.5, 21870), 0.034, 0.6), put(x, _thud(r, 0.4, 0.3), 0.03, 2.4)
    return inside(x, 0.5, 4200, 0.35, 21871)


def boots96(secs=0.5):
    """A child's boot in new snow. At 0.03 s."""
    r = np.random.default_rng(21872)
    x = np.zeros(int(SR * secs))
    put(x, _crust(r, 1.0, 0.36), 0.03, 0.9), put(x, _creak(r, 0.10, 620), 0.07, 0.22), put(x, _thud(r, 0.5, 0.3), 0.03, 2.6)
    return inside(x, 0.4, 4200, 0.2, 21873)


def powder96(secs=1.3):
    """Snow bursts up and comes down again. At 0.05 s."""
    r = np.random.default_rng(21874)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 400, 4600) * np.interp(t, (0, .04, .07, .35, .75, 1.3), (0, 0, 1, .28, .22, 0)) * 0.6
    put(x, _thud(r, 1.0, 0.45), 0.05, 6.0), put(x, _crust(r, 1.0, 0.3), 0.05, 0.7)
    for at in r.uniform(0.45, 1.05, 34):
        put(x, band(r.normal(size=380), 1200, 5600) * np.linspace(1, 0, 380) ** 2, at, r.uniform(0.03, 0.12))
    return inside(x, 0.5, 4600, 0.28, 21875)


def pipe96(secs=2.5):
    """Something far too big goes through a drainpipe, politely. Out at 1.95 s."""
    r = np.random.default_rng(21876)
    n = int(SR * secs)
    x = np.zeros(n)
    for i, at in enumerate((0.05, 0.42, 0.80, 1.14, 1.42, 1.64, 1.80)):
        put(x, _iron(r, 0.35 + 0.05 * i, 0.4, 0.8 + 0.09 * i), at, 0.35), put(x, _squash(r, 0.24, 0.6), at + 0.05, 0.40)
        put(x, _slip95(r, 0.20, 190 + 30 * i, 260 + 44 * i, 0.7, 26), at + 0.06, 0.40)
    y = shaft(x, 0.85, 0.7, 2600, 21877)[:n] if False else inside(x, 0.7, 2600, 0.9, 21877)
    z = np.zeros(n)
    q = int(SR * 0.11)
    t = np.arange(q) / SR
    put(z, np.sin(2 * PI * (230 * t + 2600 * t * t)) * np.exp(-t * 26), 1.95, 0.9), put(z, _crust(r, 0.8, 0.25), 2.02, 0.5)
    return y + inside(z, 0.5, 4200, 0.25, 21878)


def hay96(secs=1.7):
    """Into the haystack: straw closes behind it."""
    r = np.random.default_rng(21879)
    n = int(SR * secs)
    x = _straws(r, secs, 210, 0.9)[:n] * np.interp(np.arange(n) / SR, (0, .08, .5, 1.1, 1.7), (0, 1, .9, .3, 0))
    x += 0.35 * band(r.normal(size=n), 500, 3200) * np.interp(np.arange(n) / SR, (0, .06, .4, 1.0, 1.7), (0, 1, .5, .1, 0))
    return inside(x, 0.4, 5200, 0.2, 21880)


def hayout96(secs=1.5):
    """And out at the back, all at once. At 0.05 s."""
    r = np.random.default_rng(21881)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    x += _straws(r, secs, 260, 1.0)[:n] * np.interp(t, (0, .04, .07, .5, 1.5), (0, 0, 1, .35, .0)) + 0.6 * band(r.normal(size=n), 300, 3000) * np.interp(t, (0, .045, .06, .3, 1.5), (0, 0, 1, .12, 0))
    put(x, _thud(r, 0.9, 0.4), 0.05, 5.0)
    return inside(x, 0.4, 5200, 0.22, 21882)


def straw96(secs=0.9):
    """One last straw falls. The haystack is fine."""
    r = np.random.default_rng(21883)
    x = np.zeros(int(SR * secs))
    for at, f in ((0.03, 2600), (0.11, 3300), (0.16, 2900)):
        put(x, modes([(f, 1.0, 120), (f * 0.42, 0.5, 90)], 0.06, 0.7, 0.8, 21884 + int(at * 100)), at, 0.5)
    return inside(x, 0.4, 5600, 0.3, 21900)


def news96(secs=1.1):
    """A newspaper is shaken open. The crack at 0.34 s."""
    r = np.random.default_rng(21901)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 0.35 * band(r.normal(size=n), 900, 6500) * np.interp(t, (0, .1, .30, .36, .6, 1.1), (0, .4, .9, .6, .12, 0)) * (0.55 + 0.45 * np.sin(2 * PI * 17 * t))
    put(x, band(r.normal(size=int(SR * 0.05)), 700, 7000) * np.exp(-np.arange(int(SR * 0.05)) / SR * 90), 0.34, 1.0), put(x, _thud(r, 0.4, 0.3), 0.34, 2.0)
    return inside(x, 0.35, 6000, 0.18, 21902)


def board96(secs=0.6):
    """A finger taps the blackboard, twice. At 0.03 and 0.19 s."""
    r = np.random.default_rng(21903)
    x = np.zeros(int(SR * secs))
    put(x, _wood(r, 0.8, 1.25, 0.3), 0.03, 0.8), put(x, _wood(r, 0.65, 1.3, 0.3), 0.19, 0.7)
    return inside(x, 0.6, 3800, 0.45, 21904)


def press96(secs=1.9):
    """A weight is moved from one foot to the other: snow gives way slowly, and complains. From 0.05 s."""
    r = np.random.default_rng(21905)
    n = int(SR * secs)
    x = np.zeros(n)
    put(x, _creak(r, 0.9, 520), 0.05, 0.55), put(x, _creak(r, 0.7, 790), 0.16, 0.30)
    for i in range(26):
        put(x, _crust(r, r.uniform(0.2, 0.6), 0.10), 0.05 + 0.9 * (i / 26) ** 0.8, 0.35)
    put(x, _thud(r, 0.8, 0.6), 0.05, 5.0)
    return inside(x, 0.5, 3600, 0.28, 21906)


def look96(secs=3.2):
    """It does not look at me. It looks above me: one long note climbs out of the bass, whole at 1.1 s."""
    n = int(SR * secs)
    x = np.zeros(n + 2 * SR)
    for i, (k, at, d, g) in enumerate(((40, .02, 3.0, .8), (46, .30, 2.7, .7), (52, .55, 2.4, .6), (58, .80, 2.2, .55), (64, 1.05, 1.9, .5), (65, 1.10, 1.8, .4))):
        put(x, _clar96(k, d, g, 21907 + i, 0.6) * np.minimum(1, np.arange(int(SR * (d + 0.10))) / SR / 0.5), at, 0.24)
    return room(x[:n], 1.5, 3000, 0.45, 21915)[:n]


def lid96(secs=3.4):
    """A lid as long as a window goes up under the tiles: they lean and click; it is open at 1.1 s; then nothing breathes."""
    r = np.random.default_rng(21916)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 0.8 * band(r.normal(size=n), 45, 300) * np.interp(t, (0, .1, .9, 1.2, 3.4), (0, .5, 1, .1, 0))
    for at in np.sort(0.08 + 1.05 * r.uniform(0, 1, 46) ** 0.8):
        put(x, modes([(r.uniform(900, 1500), 1.0, 60), (r.uniform(1900, 2900), 0.6, 80), (r.uniform(320, 480), 0.4, 50)], 0.14, r.uniform(0.15, 0.7), 0.7, int(r.integers(1 << 30))), at, 0.32)
    put(x, _lick88(r, 0.40, 90, 900, 1.2), 0.72, 1.3), put(x, _squash(r, 0.35, 0.9), 0.78, 0.5)
    for i, k in enumerate((28, 35, 41, 47)):
        put(x, _bow91(k + 12, 2.2, 0.8, 21917 + i, 0.9), 1.02, 0.20)
    return room(x, 1.4, 3400, 0.42, 21925)[:n]


def settle96(secs=2.8):
    """The roof lies down again: tiles, one after the other, and one that is late (2.1 s)."""
    r = np.random.default_rng(21926)
    x = np.zeros(int(SR * secs))
    for i, at in enumerate(np.concatenate([np.linspace(0.05, 1.1, 22) + r.uniform(-0.02, 0.02, 22), [2.1]])):
        put(x, modes([(r.uniform(850, 1400), 1.0, 55), (r.uniform(1900, 2900), 0.6, 75), (380, 0.4, 50)], 0.16, r.uniform(0.3, 0.8), 0.7, 21930 + i), max(0.01, at), 0.4)
    put(x, _wood(r, 0.8, 0.6, 0.5), 0.9, 0.7)
    return inside(x, 0.6, 3800, 0.35, 21960)


def eek96(secs=0.7):
    """It has seen what it has seen: the smallest possible sound of fright. At 0.03 s."""
    x = np.zeros(int(SR * secs))
    put(x, _cry88(0.17, 760, 1500, 980, 21961, 0.35), 0.03, 0.9)
    return inside(x, 0.5, 4600, 0.35, 21962)


def warm96(secs=13.0):
    """Our room in the evening: no wind at all, wood that ticks because it is warm."""
    def f(r):
        n = int(SR * (secs + 1))
        x = 0.05 * band(r.normal(size=n), 90, 600) + 0.010 * band(r.normal(size=n), 1200, 4200)
        for at in r.uniform(0, secs + 0.6, 7):
            put(x, _wood(r, r.uniform(0.08, 0.22), r.uniform(1.0, 1.7), 0.3), at, 0.45)
        return x
    return loop(wide(f, (21963, 21964)), 1.0)


def cap96(secs=0.6):
    """Two fingers to the peak of a cap, and a satchel that swings. At 0.03 s."""
    r = np.random.default_rng(21965)
    x = np.zeros(int(SR * secs))
    put(x, _wood(r, 0.35, 1.5, 0.3), 0.03, 0.5), put(x, band(np.random.default_rng(21966).normal(size=int(SR * 0.3)), 300, 1800) * np.sin(PI * np.linspace(0, 1, int(SR * 0.3))), 0.05, 0.25), put(x, _iron(r, 0.2, 0.3, 1.8), 0.22, 0.25)
    return inside(x, 0.4, 4200, 0.2, 21967)


RIMESET96 = dict(tune96=(tune96, 0.80), low96=(low96, 0.80), still96=(still96, 0.60), dawn96=(dawn96, 0.60), breath96=(breath96, 0.75), hoof96=(hoof96, 0.75), slate96=(slate96, 0.75), boots96=(boots96, 0.75), powder96=(powder96, 0.80),
                 pipe96=(pipe96, 0.80), hay96=(hay96, 0.75), hayout96=(hayout96, 0.80), straw96=(straw96, 0.60), news96=(news96, 0.80), board96=(board96, 0.75), press96=(press96, 0.80), look96=(look96, 0.75), lid96=(lid96, 0.85),
                 settle96=(settle96, 0.75), eek96=(eek96, 0.70), warm96=(warm96, 0.60), cap96=(cap96, 0.65))


# ---------------------------------------------------------------- EP97: our beanstalk is growing down
Q97 = 2.0 / 3
# (beat, length, midi): eight bars of three, a cradle song; the harp has it, and so has Grandma's radio
TUNE97 = [(0, 2, 74), (2, 1, 71), (3, 2, 67), (5, 1, 69), (6, 1, 71), (7, 1, 72), (8, 1, 74), (9, 3, 69), (12, 2, 76), (14, 1, 72), (15, 2, 69), (17, 1, 71), (18, 1, 72), (19, 1, 69), (20, 1, 66), (21, 3, 67)]
BASS97 = [(43, 50, 55, 59, 62), (40, 47, 55, 59, 64), (43, 50, 55, 59, 62), (38, 50, 54, 57, 62), (36, 48, 55, 60, 64), (45, 52, 57, 60, 64), (38, 50, 54, 60, 66), (43, 50, 55, 59, 67)]


def _harp97(midi, secs, force, seed):
    """A small harp: a gut string, a round start, a wooden belly that answers."""
    f = 440 * 2 ** ((midi - 69) / 12)
    t = np.arange(int(SR * secs)) / SR
    r = np.random.default_rng(seed)
    x = sum(np.sin(2 * PI * f * k * (1 + 0.00004 * k * k) * t + r.uniform(0, 6)) * abs(np.sin(PI * 0.42 * k)) / k ** 1.45 * np.exp(-t * (0.9 + 0.42 * k) * (f / 240) ** 0.45) for k in range(1, 12) if f * k < 9000)
    x += 0.05 * band(r.normal(size=len(t)), 500, 3200) * np.exp(-t * 90)
    return force * x * np.minimum(1, t / 0.004) * np.clip((secs - t) / 0.1, 0, 1)


def _basson97(midi, secs, force, seed):
    """A bassoon that tiptoes: a double reed, dry, a little nasal."""
    r = np.random.default_rng(seed)
    n = int(SR * (secs + 0.08))
    t = np.arange(n) / SR
    f = 440 * 2 ** ((midi - 69) / 12) * (1 - 0.012 * np.exp(-t * 40)) * (1 + 0.0026 * np.sin(2 * PI * 5.2 * t) * np.minimum(1, t / 0.5))
    ph = 2 * PI * np.cumsum(f) / SR
    a = np.minimum(1, t / 0.018) * np.minimum(1, np.maximum(0, secs - t) / 0.06) * (0.65 + 0.35 * np.exp(-t * 9))
    f0 = 440 * 2 ** ((midi - 69) / 12)
    g = [(np.exp(-((k * f0 - 470) / 190) ** 2) + 0.45 * np.exp(-((k * f0 - 1180) / 260) ** 2) + 0.16 / k) for k in range(1, 16)]
    return force * a * (sum(q * np.sin((k + 1) * ph + 0.4 * k) for k, q in enumerate(g)) + 0.04 * band(r.normal(size=n), 900, 3800))


def tune97(secs=16.8):
    """Eight bars of 2.0 s from 0.02: the harp alone, the bassoon creeps along underneath."""
    n = int(SR * secs)
    x, z = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    for i, (a, d, k) in enumerate(TUNE97):
        put(x, _harp97(k, 2.6, 0.9, 22000 + i), 0.02 + a * Q97, 0.42)
        if d > 1.5:
            put(x, _harp97(k - 12, 2.2, 0.5, 22020 + i), 0.02 + a * Q97 + 0.02, 0.26)
    for i, c in enumerate(BASS97):
        for j, q in enumerate((1, 2, 3, 4, 3)):
            put(x, _harp97(c[q], 1.8, 0.5, 22040 + 6 * i + j), 0.02 + 2.0 * i + (j + 1) * Q97 / 2, 0.22)
        put(z, _basson97(c[0], 0.30, 0.8, 22100 + i), 0.02 + 2.0 * i, 0.30), put(z, _basson97(c[1] - 12 if c[1] > 48 else c[1], 0.16, 0.6, 22110 + i), 0.02 + 2.0 * i + 2 * Q97, 0.22)
    return room(x[:n] + z[:n], 1.5, 5200, 0.34, 22120)[:n]


def low97(secs=16.8):
    """Four bars of 4.0 s from 0.02, somewhere below: the same harp in minor, a bow that hardly moves, a bassoon that asks."""
    n = int(SR * secs)
    x = np.zeros(n + 8 * SR)
    for i, c in enumerate(((40, 47, 55, 59, 66), (36, 48, 55, 60, 66), (45, 52, 57, 60, 71), (35, 47, 54, 59, 63))):
        for j, q in enumerate((0, 2, 3, 4)):
            put(x, _harp97(c[q], 3.4, 0.7, 22130 + 5 * i + j), 0.02 + 4 * i + 0.5 * j, 0.32)
        put(x, _bow91(c[0], 3.9, 0.6, 22160 + i, 1.4), 0.02 + 4 * i, 0.13), put(x, _bow91(c[2], 3.7, 0.4, 22170 + i, 1.6), 0.12 + 4 * i, 0.07)
        for j, k in enumerate((c[3] - 12, c[2] - 12)):
            put(x, _basson97(k, 0.22, 0.6, 22180 + 2 * i + j), 2.52 + 4 * i + 0.5 * j, 0.24)
    return room(x[:n], 2.0, 3000, 0.46, 22190)[:n]


def _sing97(notes, secs, seed):
    """Somebody sings 'ah' in a box: harmonics, two vowels, a slow tremble."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f, a = np.zeros(n), np.zeros(n)
    for at, d, k in notes:
        i, j = int(SR * at), min(n, int(SR * (at + d)))
        if j > i:
            u = t[i:j] - at
            f[i:j], a[i:j] = 440 * 2 ** ((k - 69) / 12), np.minimum(1, u / 0.07) * np.clip((d - u) / 0.09, 0, 1) * (0.75 + 0.25 * np.sin(PI * u / d))
    k = int(SR * 0.05)
    f = np.convolve(np.where(f > 0, f, np.max(f)), np.ones(k) / k, "same")
    f = f * (1 + 0.011 * np.sin(2 * PI * 5.6 * t + 1) + 0.003 * np.interp(t, np.arange(int(secs * 3) + 3) / 3, r.normal(size=int(secs * 3) + 3)))
    ph = 2 * PI * np.cumsum(f) / SR
    x = np.zeros(n)
    for q in range(1, 9):
        w = q * f
        x += np.sin(q * ph) * (np.exp(-((w - 820) / 260) ** 2) + 0.7 * np.exp(-((w - 1250) / 260) ** 2) + 0.30 * np.exp(-((w - 2900) / 420) ** 2) + 0.12)
    return x * a


def _box97(x, r, k=1.0):
    """What comes out of a small old radio: no lows, no highs, a cardboard cone, dust in the valve."""
    n = len(x)
    y = np.tanh(2.2 * band(x, 380, 2700)) + 0.5 * np.tanh(3 * band(x, 700, 1500))
    y += k * 0.030 * band(r.normal(size=n), 500, 3600)
    for at in r.uniform(0, n / SR - 0.05, int(5 * n / SR)):
        put(y, modes([(r.uniform(900, 2600), 1.0, 300)], 0.03, r.uniform(0.05, 0.25), 0.6, int(r.integers(1 << 30))), at, 0.6 * k)
    return y


def radio97(secs=16.6):
    """Grandma's radio starts by itself: the valve warms for half a second, then a lady sings the cradle song. Tone from 0.45 s."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    v = _sing97([(0.45 + a * Q97, d * Q97 * 0.97, k) for a, d, k in TUNE97], secs, 22200)
    z = np.zeros(n + 4 * SR)
    for i, c in enumerate(BASS97):
        for j, q in enumerate((0, 3, 2)):
            put(z, _harp97(c[q] + 12, 1.4, 0.7, 22210 + 3 * i + j), 0.45 + 2 * i + j * Q97, 0.5)
    x = _box97((v * 0.9 + z[:n] * 0.6), np.random.default_rng(22240))
    f = 300 + 1500 * np.minimum(1, t / 0.5) ** 2
    x = x * np.clip((t - 0.10) / 0.6, 0.0, 1) + 0.10 * np.sin(2 * PI * np.cumsum(f) / SR) * np.exp(-((t - 0.25) / 0.10) ** 2)
    return inside(x, 0.5, 3200, 0.22, 22241)


def away97(secs=5.0):
    """The radio sings while somebody runs off with it, jumps (0.62 s) and falls and falls: lower, smaller, all echo."""
    n = int(SR * (secs + 1.5))
    v = _box97(_sing97([(a * Q97, d * Q97 * 0.97, k) for a, d, k in TUNE97], secs + 1.5, 22250), np.random.default_rng(22251))
    t = np.arange(int(SR * secs)) / SR
    x = _bend(v, len(t), 1.0, 0.86)[:len(t)]
    d = np.maximum(0, t - 0.62)
    x = x * np.exp(-1.15 * d)
    wet = shaft(x, 1.0, 2.6, 1500, 22252)[:len(t)]
    k = np.clip(d / 1.2, 0, 1)[:, None]
    return np.stack([x, x], 1) * (1 - 0.92 * k) + wet * (0.15 + 0.85 * k)


def day97(secs=14.0):
    """A garden in the morning: a small wind in dry grass, sparrows two hedges away. Loop."""
    def f(r):
        n = int(SR * (secs + 1))
        g = _gust(r, n, 0.25)
        return 0.14 * band(r.normal(size=n), 160, 700) * g + 0.045 * band(r.normal(size=n), 2200, 6500) * g ** 2 + 0.10 * _sparrows(r, n, 9, 0.7)
    return loop(wide(f, (22260, 22261)), 1.0)


def night97(secs=14.0):
    """The same garden at night: two crickets that take turns, and under everything a very slow breath out of the hole. Loop."""
    def f(r):
        n = int(SR * (secs + 1))
        t = np.arange(n) / SR
        b = band(r.normal(size=n), 60, 210) * (0.5 + 0.5 * np.sin(2 * PI * t / 7.0)) ** 2
        return 0.9 * b + 0.05 * band(r.normal(size=n), 220, 900) * _gust(r, n, 0.2) + 0.018 * _chirr(r, secs + 1, 4350, 26) [:n] + 0.012 * _chirr(r, secs + 1, 3900, 21)[:n]
    return loop(wide(f, (22262, 22263)), 1.0)


def hole97(secs=14.0):
    """Inside the hole: air that comes from very far below, drops, a root that gives a little. Loop."""
    def f(r):
        n = int(SR * (secs + 1))
        t = np.arange(n) / SR
        x = 0.9 * band(r.normal(size=n), 70, 260) * (0.55 + 0.45 * np.sin(2 * PI * t / 5.0 + r.uniform(0, 1))) + 0.05 * np.sin(2 * PI * 92 * t) * (0.6 + 0.4 * np.sin(2 * PI * t / 3.5))
        for at in r.uniform(0.2, secs, 6):
            put(x, _drop(int(r.integers(1 << 30)), r.uniform(900, 1700), 0.6), at, 0.30)
        for at in r.uniform(0.2, secs - 1, 2):
            put(x, _creak(r, 0.5, 120), at, 0.22)
        return x
    return loop(wide(f, (22264, 22265)), 1.0)


def town97(secs=12.0):
    """Two hundred very small people have a party in a cave: high voices, tiny feet, a hammer somewhere. Loop."""
    def f(r):
        n = int(SR * (secs + 1))
        x = 0.55 * _bend(_kids72(r, int(n * 1.7), 130, 0.9), n, 1.6, 1.6)[:n]
        for at in np.arange(0.1, secs + 0.8, 1.0 / 3):
            put(x, modes([(900 * r.uniform(0.9, 1.1), 1.0, 70), (2100, 0.4, 100)], 0.10, r.uniform(0.3, 0.7), 0.5, int(r.integers(1 << 30))), at + r.uniform(0, 0.02), 0.20)
        return x
    y = loop(wide(f, (22266, 22267)), 1.0)
    return y + 0.5 * room(y.mean(1), 1.8, 2600, 0.8, 22268)[:len(y)]


def grow97(secs=5.0):
    """A stalk as thick as an arm grows, the wrong way: fibre that stretches, leaves that unroll, faster and faster."""
    r = np.random.default_rng(22270)
    n = int(SR * secs)
    u = np.arange(n) / n
    x = 0.30 * _leaves_(r, n, 1500, 7000) * (0.15 + 0.85 * u ** 1.6)
    for at in np.sort(r.uniform(0, 1, 26)) ** 0.75 * (secs - 0.6):
        put(x, _creak(r, r.uniform(0.15, 0.4), r.uniform(150, 330) * (1 + 0.8 * at / secs)), at, 0.35 + 0.5 * at / secs)
    t = np.arange(n) / SR
    x += 0.16 * np.sin(2 * PI * np.cumsum(60 + 45 * u ** 2) / SR) * np.sin(PI * u)
    return inside(x * np.minimum(1, t / 0.1) * np.clip((secs - t) / 0.4, 0, 1), 0.5, 4200, 0.3, 22271)


def beans97(secs=1.3):
    """Five beans fall on soft earth, one after the other, from 0.03 s."""
    r = np.random.default_rng(22272)
    x = np.zeros(int(SR * secs))
    for i, at in enumerate((0.03, 0.12, 0.21, 0.30, 0.39)):
        put(x, modes([(420 + 60 * i, 1.0, 60), (980, 0.5, 90)], 0.12, 1.0, 0.4, 22273 + i), at, 0.6), put(x, _crust(r, 0.25, 0.10), at, 0.35)
    return inside(x, 0.4, 3800, 0.15, 22280)


def stone97(secs=4.0):
    """A stone falls past our ears (0.45 s) and goes on falling: a whistle that gets lower, twice it touches the wall, then nothing."""
    r = np.random.default_rng(22281)
    n = int(SR * secs)
    t = np.arange(n) / SR
    w = band(r.normal(size=n), 260, 1500) * np.exp(-((t - 0.45) / 0.16) ** 2) * 1.5
    d = np.maximum(0, t - 0.45)
    w += 0.25 * np.sin(2 * PI * np.cumsum(620 * np.exp(-0.42 * d)) / SR) * np.exp(-1.5 * d) * (t > 0.45)
    for at, g in ((1.15, 0.8), (1.75, 0.45), (2.6, 0.2)):
        put(w, modes([(640, 1.0, 50), (1500, 0.6, 80)], 0.2, g, 0.6, 22282 + int(10 * at)), at, 0.7)
    return shaft(w, 0.7, 2.4, 1700, 22285)[:n]


def drag97(secs=3.9):
    """A gold watch leaves over the lawn on its chain: five small pulls, one every 0.52 s from 0.08, then it goes over the edge (2.66 s)."""
    r = np.random.default_rng(22286)
    x = np.zeros(int(SR * secs))
    for i in range(5):
        at = 0.08 + 0.52 * i
        put(x, _links(r, 0.30, np.array([34.0, 34.0]), 4.0, 0.2)[:int(SR * 0.30)], at, 0.5), put(x, _straws(r, 0.30, 40, 0.5), at, 0.30)
    for i in range(12):
        put(x, modes([(5200, 1.0, 160), (7900, 0.5, 200)], 0.05, 0.4, 0.2, 22287 + i % 2), 0.10 + 0.2 * i, 0.12)
    put(x, _links(r, 0.55, np.array([60.0, 40.0]), 4.4, 0.3)[:int(SR * 0.55)], 2.66, 0.8), put(x, _iron(r, 0.4, 0.5, 3.2), 2.80, 0.4)
    return inside(x, 0.6, 5200, 0.25, 22290)


def hup97(secs=2.6):
    """Somebody the size of a boot climbs: leaf, leaf, a very small breath, one hold every 0.36 s from 0.05."""
    r = np.random.default_rng(22291)
    x = np.zeros(int(SR * secs))
    for i in range(6):
        put(x, _straws(r, 0.12, 30, 0.6), 0.05 + 0.36 * i, 0.5), put(x, _creak(r, 0.10, 420), 0.09 + 0.36 * i, 0.35)
        put(x, _cry88(0.09, 620 + 40 * (i % 2), 760, 600, 22292 + i, 0.8), 0.16 + 0.36 * i, 0.16)
    return inside(x, 0.5, 4600, 0.25, 22299)


def feet97(secs=4.0):
    """Bare feet no longer than my thumb, running over porch boards. Loop, eight a second."""
    r = np.random.default_rng(22300)
    x = np.zeros(int(SR * secs))
    for i in range(int(secs * 8)):
        put(x, modes([(310 * r.uniform(0.92, 1.08), 1.0, 60), (760, 0.5, 90), (1500, 0.2, 130)], 0.10, 0.7 + 0.3 * (i % 2), 0.25, 22301 + i), i / 8 + r.uniform(0, 0.012), 0.6)
    return inside(x, 0.4, 3600, 0.25, 22340)


def many97(secs=2.6):
    """They come out of the hole, all of them: forty pairs of small feet in the grass, forty small war cries."""
    def f(r):
        n = int(SR * secs)
        u = np.arange(n) / n
        x = 0.8 * _bend(_kids72(r, int(n * 2.1), 90, 1.0), n, 1.9, 1.9)[:n] * (0.1 + u ** 0.8)
        for at in r.uniform(0.15, secs - 0.1, 150):
            put(x, _straws(r, 0.05, 30, 0.7) + 0.4 * band(r.normal(size=int(SR * 0.05)), 200, 700), at, 0.5 * (0.2 + at / secs))
        return x
    y = wide(f, (22341, 22342))
    return y * np.clip((secs - np.arange(len(y)) / SR) / 0.15, 0, 1)[:, None]


def yell97(secs=1.5):
    """A very small person screams for help, with everything it has. At 0.03 s."""
    x = np.zeros(int(SR * secs))
    put(x, _cry88(0.95, 900, 1720, 1380, 22343, 0.45), 0.03, 0.9), put(x, _cry88(0.95, 906, 1745, 1370, 22344, 0.6), 0.035, 0.4)
    return inside(x, 0.8, 5200, 0.35, 22345)


def tie97(secs=1.8):
    """Nine strings are pulled tight, one after the other, and pegged down: zip, knock. From 0.03 s."""
    r = np.random.default_rng(22346)
    x = np.zeros(int(SR * secs))
    for i in range(9):
        at = 0.03 + 0.16 * i
        m = int(SR * 0.10)
        q = np.arange(m) / SR
        put(x, np.sin(2 * PI * np.cumsum(500 + 5200 * q) / SR) * np.sin(PI * q / 0.10) * 0.4 + 0.5 * band(r.normal(size=m), 1500, 6000) * np.sin(PI * q / 0.10), at, 0.35)
        put(x, _wood(r, 0.8, 1.9, 0.12), at + 0.10, 0.6)
    return inside(x, 0.4, 5000, 0.25, 22347)


def hooray97(secs=2.4):
    """Hooray, by sixty people who fit in a drawer. At 0.05 s."""
    def f(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        x = np.zeros(n)
        for i in range(34):
            p = r.uniform(0.85, 1.25)
            put(x, _cry88(r.uniform(0.5, 0.9), 700 * p, 1150 * p, 860 * p, int(r.integers(1 << 30)), 0.5), 0.05 + r.uniform(0, 0.22), 0.16)
        return (x + 0.35 * _bend(_kids72(r, int(n * 2), 60, 1.0), n, 1.8, 1.8)[:n]) * np.minimum(1, t / 0.05) * np.clip((secs - t) / 0.9, 0, 1)
    return wide(f, (22348, 22349))


def tiny97(secs=2.6):
    """The same hooray from the bottom of the hole: very small, very happy."""
    y = hooray97(1.6).mean(1)
    x = np.zeros(int(SR * secs))
    put(x, band(y, 500, 2400), 0.03, 1.0)
    return shaft(x, 0.85, 2.0, 2200, 22350)[:len(x)]


def look97(secs=1.4):
    """Up. A bow that slides from one note to a higher one, a harp string where it stops (0.40 s)."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 196 * 2 ** (np.clip(t / 0.40, 0, 1) ** 1.5 * 7 / 12)
    ph = 2 * PI * np.cumsum(f * (1 + 0.004 * np.sin(2 * PI * 5.5 * t))) / SR
    x = sum(np.sin(k * ph) / k ** 1.2 for k in range(1, 9)) * np.minimum(1, t / 0.12) * np.exp(-np.maximum(0, t - 0.45) * 5) * 0.25
    put(x, _harp97(74, 1.0, 1.0, 22351), 0.40, 0.8)
    return room(x, 0.9, 4200, 0.35, 22352)[:n]


def paper97(secs=0.6):
    """A finger on an old page: tap, and a little slide. At 0.03 s."""
    r = np.random.default_rng(22353)
    x = np.zeros(int(SR * secs))
    put(x, modes([(180, 1.0, 45), (420, 0.7, 70)], 0.15, 1.0, 0.5, 22354), 0.03, 0.9)
    m = int(SR * 0.30)
    put(x, band(r.normal(size=m), 1200, 5200) * np.sin(PI * np.linspace(0, 1, m)), 0.08, 0.20)
    return inside(x, 0.4, 4200, 0.2, 22355)


def down97(secs=6.0):
    """Two boots and two hands down a stalk: a hold every 0.62 s from 0.05, cloth, leaves that tear, a man who breathes out."""
    r = np.random.default_rng(22356)
    x = np.zeros(int(SR * secs))
    for i in range(int(secs / 0.62)):
        at = 0.05 + 0.62 * i
        put(x, _creak(r, 0.22, 130 + 30 * (i % 2)), at, 0.7), put(x, _straws(r, 0.25, 50, 0.9), at + 0.05, 0.5), put(x, _flap(r, 0.5, 0.25), at + 0.10, 0.4)
        m = int(SR * 0.26)
        put(x, band(r.normal(size=m), 380, 1500) * np.sin(PI * np.linspace(0, 1, m)) ** 1.5, at + 0.28, 0.22 + 0.10 * (i % 2))
    return inside(x, 0.6, 3600, 0.3, 22357)


def axe97(secs=6.0):
    """Tock. Nine of them, one every 0.42 s from 0.02: an axe the size of a spoon, but the whole stalk is a string and carries it up."""
    r = np.random.default_rng(22358)
    x = np.zeros(int(SR * secs))
    for i in range(9):
        at, g = 0.02 + 0.42 * i, 0.9 + 0.1 * (i == 0)
        put(x, _wood(r, 1.0, 0.85, 0.4), at, g), put(x, modes([(74, 1.0, 9), (148, 0.6, 14), (222, 0.3, 20)], 0.5, 1.0, 0.0, 22360 + i), at, 0.9 * g)
        put(x, modes([(1850, 1.0, 60), (3100, 0.5, 90)], 0.12, 0.6, 0.5, 22370 + i), at, 0.5), put(x, _straws(r, 0.22, 40, 0.5), at + 0.03, 0.25)
    return shaft(x, 0.45, 2.2, 1900, 22380)[:len(x)]


def beard97(secs=1.4):
    """A man scratches his beard and thinks. From 0.05 s."""
    r = np.random.default_rng(22381)
    x = np.zeros(int(SR * secs))
    for i in range(6):
        m = int(SR * 0.10)
        put(x, band(r.normal(size=m), 1400, 5600) * np.sin(PI * np.linspace(0, 1, m)) * (0.7 + 0.3 * np.abs(np.sin(np.arange(m) / SR * 2 * PI * 70))), 0.05 + 0.155 * i, 0.6)
    return inside(x, 0.4, 5200, 0.2, 22382)


def upfast97(secs=2.8):
    """The way up, in a third of a second: leaves, leaves, leaves, a man in the air (0.75 s), and the lawn (1.21 s)."""
    r = np.random.default_rng(22383)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 1.1 * band(r.normal(size=n), 900, 6500) * np.clip(t / 0.6, 0, 1) ** 2 * np.exp(-np.maximum(0, t - 0.72) * 9)
    for i in range(16):
        at = 0.70 * (1 - (1 - i / 16) ** 1.6)
        put(x, _creak(r, 0.06, 200 + 12 * i), at, 0.6), put(x, _straws(r, 0.08, 60, 1.0), at, 0.7)
    put(x, 6.0 * _thud(r, 1.0, 0.5), 1.21, 0.5), put(x, _straws(r, 0.5, 60, 0.7), 1.22, 0.6), put(x, _flap(r, 1.0, 0.4), 1.20, 0.5)
    put(x, 3.0 * _thud(r, 0.7, 0.4), 1.38, 0.35)
    return inside(x, 0.6, 4400, 0.25, 22384)


def torn97(secs=2.4):
    """The stalk goes, with its root: the lawn rips open (0.25 s), then everything rushes down past the edge."""
    r = np.random.default_rng(22385)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for i in range(24):
        put(x, _crust(r, 1.0, 0.16), 0.02 + 0.02 * i * (1 + 0.02 * i), 0.5), put(x, _creak(r, 0.05, 160 + 9 * i), 0.02 + 0.022 * i, 0.5)
    put(x, 6 * _thud(r, 1.0, 0.6), 0.25, 0.4)
    x += 1.4 * band(r.normal(size=n), 700, 6000) * np.clip((t - 0.2) / 0.7, 0, 1) ** 1.5 * np.exp(-np.maximum(0, t - 1.05) * 5)
    for at in r.uniform(1.0, 2.2, 22):
        put(x, modes([(r.uniform(500, 1300), 1.0, 90)], 0.06, 0.5, 0.6, int(r.integers(1 << 30))), at, 0.35)
    return shaft(x, 0.35, 1.8, 2400, 22386)[:n]


def long97(secs=4.0):
    """It falls for a very long time: a tone that slides down and grows small, and slides, and grows small."""
    r = np.random.default_rng(22387)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 700 * np.exp(-0.42 * t) * (1 + 0.012 * np.sin(2 * PI * 6 * t))
    x = (np.sin(2 * PI * np.cumsum(f) / SR) + 0.25 * np.sin(4 * PI * np.cumsum(f) / SR)) * np.exp(-0.75 * t) * np.minimum(1, t / 0.15) * 0.5
    x += band(r.normal(size=n), 300, 1400) * np.exp(-1.3 * t) * 0.6
    return shaft(x, 0.75, 2.4, 1800, 22388)[:n]


def thump97(secs=3.2):
    """Far below: one thump (0.03 s). The lawn feels it before we hear it; a few crumbs roll."""
    r = np.random.default_rng(22389)
    x = np.zeros(int(SR * secs))
    put(x, modes([(46, 1.0, 4.5), (69, 0.7, 6), (110, 0.4, 10)], 1.6, 1.0, 0.0, 22390), 0.03, 1.0), put(x, 5 * _thud(r, 1.0, 0.6), 0.03, 0.4)
    for at in r.uniform(0.15, 1.3, 26):
        put(x, modes([(r.uniform(700, 1900), 1.0, 90)], 0.06, r.uniform(0.1, 0.5), 0.6, int(r.integers(1 << 30))), at, 0.22)
    return shaft(x, 0.5, 2.6, 1200, 22391)[:len(x)]


def spade97(secs=2.6):
    """The back of a spade on fresh earth, three times: 0.05, 0.67, 1.29 s."""
    r = np.random.default_rng(22392)
    x = np.zeros(int(SR * secs))
    for i in range(3):
        at = 0.05 + 0.62 * i
        put(x, 6 * _thud(r, 0.9, 0.35), at, 0.4), put(x, _iron(r, 0.5, 0.5, 1.3), at, 0.35), put(x, _crust(r, 0.7, 0.2), at, 0.4)
    return inside(x, 0.5, 3600, 0.2, 22393)


def rattle97(secs=1.4):
    """A paper bag with beans in it is held up and shaken. At 0.03 s."""
    r = np.random.default_rng(22394)
    x = np.zeros(int(SR * secs))
    for at in np.concatenate([0.03 + r.uniform(0, 0.22, 16), 0.36 + r.uniform(0, 0.20, 14), 0.66 + r.uniform(0, 0.2, 10)]):
        put(x, modes([(r.uniform(1300, 2300), 1.0, 130), (620, 0.4, 100)], 0.06, r.uniform(0.3, 1), 0.5, int(r.integers(1 << 30))), at, 0.35)
    m = int(SR * 0.5)
    put(x, band(r.normal(size=m), 1800, 7500) * np.exp(-np.arange(m) / SR * 7), 0.03, 0.35)
    return inside(x, 0.4, 5000, 0.2, 22395)


def sky97(secs=9.0):
    """The sky has a hole and somebody breathes on the other side of it: a tone lower than a church, a harp string as thick as a rope, crumbs as big as cars. From 0.05 s."""
    r = np.random.default_rng(22396)
    n = int(SR * secs)
    t = np.arange(n) / SR
    b = band(r.normal(size=n), 50, 330) * (0.5 - 0.5 * np.cos(2 * PI * t / 3.6)) ** 1.6
    x = 1.5 * b + 0.35 * sum(np.sin(2 * PI * q * t + k) / (k + 1) for k, q in enumerate((49, 73.4, 98, 147))) * np.minimum(1, t / 2.5)
    for i, (at, k) in enumerate(((0.05, 31), (0.25, 38), (0.45, 43), (2.6, 47), (2.8, 50), (5.2, 28))):
        put(x, _harp97(k, 5.0, 1.0, 22397 + i), at, 0.9)
    for i in range(5):
        put(x, _creak(r, 0.5, 62), 0.9 + 1.2 * i, 0.7)
    return room(x, 2.6, 1500, 0.5, 22404)[:n]


def kneel97(secs=1.1):
    """Two knees on a porch, a rubber boot folds. At 0.05 s."""
    r = np.random.default_rng(22405)
    x = np.zeros(int(SR * secs))
    put(x, 4 * _thud(r, 0.6, 0.35), 0.05, 0.4), put(x, _wood(r, 0.7, 0.6, 0.4), 0.06, 0.7), put(x, _creak(r, 0.25, 260), 0.20, 0.4), put(x, _flap(r, 0.5, 0.3), 0.02, 0.4)
    return inside(x, 0.4, 3600, 0.22, 22406)


BEANSET97 = dict(tune97=(tune97, 0.80), low97=(low97, 0.80), radio97=(radio97, 0.75), away97=(away97, 0.75), day97=(day97, 0.60), night97=(night97, 0.60), hole97=(hole97, 0.65), town97=(town97, 0.65), grow97=(grow97, 0.80), beans97=(beans97, 0.70),
                 stone97=(stone97, 0.80), drag97=(drag97, 0.70), hup97=(hup97, 0.65), feet97=(feet97, 0.65), many97=(many97, 0.85), yell97=(yell97, 0.80), tie97=(tie97, 0.75), hooray97=(hooray97, 0.80), tiny97=(tiny97, 0.65), look97=(look97, 0.75),
                 paper97=(paper97, 0.65), down97=(down97, 0.75), axe97=(axe97, 0.90), beard97=(beard97, 0.60), upfast97=(upfast97, 0.90), torn97=(torn97, 0.90), long97=(long97, 0.75), thump97=(thump97, 0.90), spade97=(spade97, 0.80), rattle97=(rattle97, 0.65),
                 sky97=(sky97, 0.85), kneel97=(kneel97, 0.70))


# ---------------------------------------------------------------- EP98: the last bus is empty, the driver says it's full
Q98 = 0.72
# (beat, length, midi): eight bars of three, a lullaby for a bus
TUNE98 = [(0, 2, 76), (2, 1, 79), (3, 2, 74), (5, 1, 72), (6, 2, 71), (8, 1, 74), (9, 3, 67), (12, 2, 69), (14, 1, 72), (15, 2, 76), (17, 1, 74), (18, 1, 71), (19, 1, 69), (20, 1, 66), (21, 3, 67)]
BASS98 = [(48, 55, 59, 64), (50, 57, 60, 65), (43, 53, 59, 62), (48, 55, 59, 64), (45, 55, 60, 64), (41, 52, 57, 60), (43, 53, 57, 59), (48, 52, 55, 59)]


def _vibe98(midi, secs, force, seed):
    """A vibraphone with the motor on: a bar, its fourth partial, and the slow wah of the turning lids."""
    f = 440 * 2 ** ((midi - 69) / 12)
    t = np.arange(int(SR * secs)) / SR
    r = np.random.default_rng(seed)
    x = np.sin(2 * PI * f * t) * np.exp(-t * 0.95) + 0.30 * np.sin(2 * PI * 4.0 * f * t + 0.3) * np.exp(-t * 3.4) + 0.06 * np.sin(2 * PI * 9.9 * f * t) * np.exp(-t * 16) * (f * 9.9 < 15000)
    x *= 1 + 0.34 * np.sin(2 * PI * 4.3 * t + r.uniform(0, 6))
    x += 0.05 * band(r.normal(size=len(t)), 300, 1500) * np.exp(-t * 70)
    return force * x * np.minimum(1, t / 0.003) * np.clip((secs - t) / 0.25, 0, 1)


def _pluck98(midi, secs, force, seed):
    """A double bass, one finger."""
    f = 440 * 2 ** ((midi - 69) / 12)
    t = np.arange(int(SR * secs)) / SR
    r = np.random.default_rng(seed)
    return force * (sum(np.sin(2 * PI * f * k * t) / k ** 1.5 * np.exp(-t * (1.9 + 1.1 * k)) for k in range(1, 8)) + 0.10 * band(r.normal(size=len(t)), 90, 900) * np.exp(-t * 60)) * np.minimum(1, t / 0.006) * np.clip((secs - t) / 0.08, 0, 1)


def tune98(secs=17.3):
    """Eight bars of 2.16 s from 0.02."""
    n = int(SR * secs)
    x, z = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    r = np.random.default_rng(22500)
    for i, (a, d, k) in enumerate(TUNE98):
        put(x, _vibe98(k, 3.0 + 0.4 * d, 0.95, 22501 + i), 0.02 + a * Q98 + (0.02 if a % 3 else 0), 0.40)
    for i, c in enumerate(BASS98):
        put(z, _pluck98(c[0] - 12 if c[0] > 44 else c[0], 1.9, 0.9, 22520 + i), 0.02 + 3 * Q98 * i, 0.55)
        for b in (1, 2):
            for j, k in enumerate(c[1:]):
                put(x, _vibe98(k, 1.5, 0.42, 22530 + 8 * i + 3 * b + j), 0.02 + (3 * i + b) * Q98 + 0.012 * j, 0.17)
            m = int(SR * 0.34)
            put(z, band(r.normal(size=m), 2400, 7800) * np.sin(PI * np.arange(m) / m) ** 2, 0.02 + (3 * i + b) * Q98 - 0.08, 0.09)    # a brush goes round
    return room(x[:n] + z[:n], 1.8, 4800, 0.36, 22600)[:n]


def low98(secs=17.3):
    """The same bars, but somebody has nodded off at the vibraphone: one note, the wrong one, and a bow that is still awake. Bars of 4.32 s."""
    n = int(SR * secs)
    x = np.zeros(n + 8 * SR)
    for i, c in enumerate(((45, 52, 60, 64, 71), (41, 53, 57, 60, 71), (44, 52, 59, 62, 70), (40, 52, 55, 59, 66))):
        put(x, _bow91(c[0], 4.4, 0.6, 22610 + i, 1.7), 0.02 + 4.32 * i, 0.13), put(x, _bow91(c[2], 4.0, 0.4, 22615 + i, 1.9), 0.10 + 4.32 * i, 0.06)
        for j, (a, k) in enumerate(((0, 4), (0.72, 3), (2.16, 2), (2.90, 4))):
            put(x, _vibe98(c[k], 4.2, 0.8, 22620 + 5 * i + j), 0.02 + 4.32 * i + a, 0.24)
    return room(x[:n], 2.2, 3000, 0.48, 22645)[:n]


def _bus98(r, n, hz, load):
    """A big tired diesel under a floor: the strokes, the sheet metal, the panes."""
    x = _diesel(r, n, hz, 1.0)
    t = np.arange(n) / SR
    return 1.6 * band(x, 34, 260) + 0.55 * load * band(r.normal(size=n), 50, 190) + 0.10 * band(x, 420, 1500) + 0.020 * band(r.normal(size=n), 2400, 5200) * (0.5 + 0.5 * np.sin(2 * PI * 0.31 * t)) ** 2


def ride98(secs=14.0):
    """Inside the bus on the road. Loop."""
    def f(r):
        n = int(SR * (secs + 1))
        x = _bus98(r, n, 21.0, 1.0) + 0.22 * band(r.normal(size=n), 120, 620) * _gust(r, n, 0.5)
        for at in np.arange(0.6, secs + 0.4, 1.385):              # an expansion joint every nine metres
            put(x, 5 * _thud(r, 0.5, 0.25), at, 0.10), put(x, _iron(r, 0.3, 0.3, 1.9), at + 0.02, 0.05), put(x, 4 * _thud(r, 0.4, 0.25), at + 0.62, 0.08)
        return x
    return loop(wide(f, (22650, 22651)), 1.0)


def idle98(secs=12.0):
    """It stands at a stop and shivers. Loop."""
    def f(r):
        n = int(SR * (secs + 1))
        return 1.1 * _bus98(r, n, 11.5, 0.35)
    return loop(wide(f, (22652, 22653)), 1.0)


def out98(secs=12.0):
    """The same bus from the pavement, and a street with nobody in it. Loop."""
    def f(r):
        n = int(SR * (secs + 1))
        return 0.8 * band(_bus98(r, n, 11.5, 0.5), 40, 900) + 0.10 * band(r.normal(size=n), 200, 900) * _gust(r, n, 0.2)
    return loop(wide(f, (22654, 22655)), 1.0)


def _snore98(r, secs, hz, whistle):
    """One sleeper: in with a rattle, out with a puff (and some of them whistle)."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    u = np.clip(t / (0.46 * secs), 0, 1)
    v = np.clip((t - 0.54 * secs) / (0.40 * secs), 0, 1)
    f = hz * (1 + 0.25 * np.sin(PI * u))
    ph = np.cumsum(f) / SR
    a = np.sin(PI * u) ** 1.3 * band(r.normal(size=n), 120, 1300) * np.maximum(0, np.sin(2 * PI * ph)) ** 5 * 2.4
    b = np.sin(PI * v) ** 1.2 * band(r.normal(size=n), 260, 1500) * 0.32
    if whistle:
        b = b + 0.11 * np.sin(PI * v) ** 2 * np.sin(2 * PI * np.cumsum(whistle * (1 + 0.10 * np.sin(PI * v))) / SR)
    return a + b


def snor98(secs=12.4):
    """Fifty-one people. Four beats of 3.1 s: the whole bus breathes together, only a few are always too late. Loop."""
    def f(r):
        n = int(SR * (secs + 3.1))
        x = np.zeros(n)
        for q in range(15):
            hz, w, g, late = r.uniform(24, 62), (r.uniform(900, 1900) if q % 4 == 0 else 0), r.uniform(0.25, 1.0), r.uniform(0, 0.55) + (1.4 if q % 5 == 4 else 0)
            for b in range(5):
                put(x, _snore98(r, 2.75 * r.uniform(0.9, 1.05), hz, w), 3.1 * b + late + r.uniform(0, 0.08), 0.35 * g)
        return x[:n]
    y = np.stack([f(np.random.default_rng(q)) for q in (22660, 22661)], 1)
    m, k = int(SR * secs), int(SR * 3.1)
    z = y[:m].copy()
    w = np.linspace(0, 1, k)[:, None]
    z[:k] = y[:k] * w ** 0.5 + y[m:m + k] * (1 - w) ** 0.5
    return z


def breath98(secs=12.4):
    """Only the breathing: a bus as big as a sleeping animal. 3.1 s in and out. Loop."""
    def f(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        a, b = np.maximum(0, np.sin(2 * PI * t / 3.1)) ** 1.6, np.maximum(0, -np.sin(2 * PI * t / 3.1)) ** 1.3
        x = np.concatenate([r.normal(size=n)] * 2)
        return (band(x, 320, 1500)[n // 2:n // 2 + n] * 0 + band(r.normal(size=n), 380, 1700) * a * 0.8 + band(r.normal(size=n), 160, 780) * b)
    return wide(f, (22662, 22663))


def heat98(secs=10.0):
    """A heater under a seat: a small fan, warm air through a grille, one loose screw. Loop."""
    def f(r):
        n = int(SR * (secs + 1))
        t = np.arange(n) / SR
        x = 0.5 * band(r.normal(size=n), 220, 1100) + 0.16 * np.sin(2 * PI * 118 * t) + 0.08 * np.sin(2 * PI * 236.5 * t)
        for at in np.arange(0.2, secs + 0.6, 0.47):
            put(x, _clink(r, 0.4), at + r.uniform(0, 0.03), 0.05)
        return x
    return loop(wide(f, (22664, 22665)), 1.0)


def _hiss98(r, secs, lo=1800, hi=9000, att=0.01):
    n = int(SR * secs)
    t = np.arange(n) / SR
    return band(r.normal(size=n), lo, hi) * np.minimum(1, t / att) * np.exp(-t * 3.6 / secs) * np.clip((secs - t) / 0.05, 0, 1)


def door98(secs=1.8):
    """Air, and four leaves fold open. At 0.05 s, against the stop at 0.72."""
    r = np.random.default_rng(22670)
    x = np.zeros(int(SR * secs))
    put(x, _hiss98(r, 0.75), 0.05, 0.60), put(x, _hinge(r, 0.55, 150, 260, 0.6), 0.10, 0.18), put(x, 7 * _thud(r, 0.9, 0.4), 0.72, 0.4), put(x, _iron(r, 0.6, 0.5, 1.2), 0.73, 0.28), put(x, _hiss98(r, 0.3, 2500, 9000), 0.80, 0.25)
    return inside(x, 0.5, 5200, 0.22, 22671)


def doorc98(secs=1.7):
    """They fold shut: rubber on rubber at 0.62 s."""
    r = np.random.default_rng(22672)
    x = np.zeros(int(SR * secs))
    put(x, _hiss98(r, 0.6, 1400, 7000), 0.03, 0.55), put(x, 9 * _thud(r, 1.0, 0.4), 0.62, 0.45), put(x, _flap(r, 0.5, 0.2), 0.60, 0.3), put(x, _hiss98(r, 0.55, 3000, 10000), 0.72, 0.38)
    return inside(x, 0.5, 4600, 0.22, 22673)


def brake98(secs=4.2):
    """It comes in through the snow, brakes with one long complaining tone, and sits down with a sigh at 3.05 s."""
    r = np.random.default_rng(22674)
    n = int(SR * secs)
    t = np.arange(n) / SR
    k = np.clip(t / 3.0, 0, 1)
    x = _bus98(r, n, 17.0, 1.0) * np.minimum(1, 0.25 + 0.9 * k) * 0.8 + 0.45 * band(r.normal(size=n), 700, 4200) * np.sin(PI * np.clip(t / 3.1, 0, 1)) ** 1.5 * 0.5
    f = 1240 - 260 * k ** 2 + 14 * np.sin(2 * PI * 23 * t)
    a = np.sin(PI * np.clip((t - 0.9) / 2.15, 0, 1)) ** 1.4
    x += 0.10 * a * (np.sin(2 * PI * np.cumsum(f) / SR) + 0.5 * np.sin(2 * PI * np.cumsum(f * 1.504) / SR))
    put(x, _hiss98(r, 0.9), 3.05, 0.8), put(x, 8 * _thud(r, 0.7, 0.4), 3.05, 0.3)
    return room(x, 0.8, 5200, 0.22, 22675)[:n]


def fog98(secs=1.5):
    """Somebody breathes on a pane. At 0.05 s."""
    def f(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        return band(r.normal(size=n), 420, 2600) * np.minimum(1, np.maximum(0, t - 0.05) / 0.12) * np.exp(-np.maximum(0, t - 0.3) * 3.2) + 0.7 * band(r.normal(size=n), 900, 1400) * np.sin(PI * np.clip((t - 0.05) / 0.9, 0, 1)) ** 2
    return wide(f, (22676, 22677))


def spot98(secs=1.6):
    """A round clear place on a foggy window: one soft bar, and a drop that runs down. At 0.04 s."""
    x = np.zeros(int(SR * secs))
    put(x, _vibe98(88, 1.5, 0.7, 22678), 0.04, 0.5), put(x, _vibe98(83, 1.4, 0.5, 22679), 0.12, 0.4), put(x, _drop(22680, 1100, 1.0), 0.62, 0.35)
    return inside(x, 0.8, 5200, 0.35, 22681)


def _spring98(r, hz, secs, force):
    """A coil spring under a cushion lets go: it swings down in pitch, and shakes."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = hz * (1 + 0.55 * np.exp(-t * 9)) * (1 + 0.10 * np.exp(-t * 3) * np.sin(2 * PI * 15 * t))
    ph = 2 * PI * np.cumsum(f) / SR
    return force * (np.sin(ph) + 0.5 * np.sin(2.76 * ph + 1) * np.exp(-t * 5) + 0.25 * np.sin(5.4 * ph) * np.exp(-t * 11)) * np.exp(-t * 4.6) * np.minimum(1, t / 0.002)


def poing98(secs=1.5):
    """A cushion that has been flat for a very long time. At 0.03 s, and the dust."""
    r = np.random.default_rng(22682)
    x = np.zeros(int(SR * secs))
    put(x, _spring98(r, 236, 1.3, 1.0), 0.03, 0.95), put(x, _spring98(r, 358, 0.9, 0.6), 0.045, 0.55), put(x, 2 * _thud(r, 0.9, 0.3), 0.03, 0.35), put(x, _flap(r, 0.6, 0.25), 0.03, 0.4)
    m = int(SR * 0.7)
    put(x, band(r.normal(size=m), 500, 3200) * np.exp(-np.arange(m) / SR * 6), 0.05, 0.30)
    return inside(x, 0.4, 5200, 0.22, 22683)


def poings98(secs=3.0):
    """Fifty-one of them, from the front to the back. From 0.02 s to 1.7 s."""
    r = np.random.default_rng(22684)
    x, y = np.zeros(int(SR * secs)), np.zeros(int(SR * secs))
    for i in range(52):
        at = 0.02 + 0.115 * (i // 4) + 0.045 * ((i * 7) % 4)
        q = _spring98(r, r.uniform(190, 290) * (1 + 0.040 * (i // 4)), 0.8, 1.0)
        g = 0.42 * 0.97 ** (i // 4)
        s = 0.5 + 0.32 * (-1 if i % 4 < 2 else 1)
        put(x, q, at, g * (1 - s)), put(y, q, at, g * s)
        th = 1.6 * _thud(r, 0.7, 0.25)
        put(x, th, at, 0.16), put(y, th, at, 0.16)
        p = _flap(r, 0.6, 0.2)
        put(x, p, at, 0.14), put(y, p, at, 0.14)
    return np.stack([x, y], 1)


def sink98(secs=1.5):
    """Somebody sits down in something soft: cloth, springs, a sigh. At 0.04 s."""
    r = np.random.default_rng(22685)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 0.45 * band(r.normal(size=n), 260, 1700) * np.sin(PI * np.clip((t - 0.04) / 0.9, 0, 1)) ** 1.5
    for i in range(6):
        put(x, _spring98(r, 120 + 9 * i, 0.35, 0.5), 0.06 + 0.075 * i, 0.12)
    put(x, 6 * _thud(r, 0.6, 0.35), 0.05, 0.35), put(x, _creak(r, 0.4, 140), 0.12, 0.25)
    return inside(x, 0.4, 3800, 0.2, 22686)


def muff98(secs=0.9):
    """An earmuff comes off an ear: fluff, and a very small pop. At 0.05/0.30 s."""
    r = np.random.default_rng(22687)
    x = np.zeros(int(SR * secs))
    m = int(SR * 0.35)
    put(x, band(r.normal(size=m), 900, 4200) * np.sin(PI * np.arange(m) / m) ** 1.5, 0.02, 0.4), put(x, modes([(410, 1.0, 40), (820, 0.4, 60)], 0.2, 1.0, 0.3, 22688), 0.30, 0.5)
    return inside(x, 0.3, 4800, 0.15, 22689)


def yawn98(secs=2.8):
    """A man of sixty yawns as wide as a bus. From 0.05 s, widest at 0.95, down to 2.3."""
    r = np.random.default_rng(22690)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = np.interp(t, (0, 0.5, 1.1, 1.7, 2.4, secs), (128, 150, 196, 168, 104, 86)) * (1 + 0.010 * np.sin(2 * PI * 4.7 * t))
    a = np.interp(t, (0, 0.05, 0.6, 1.0, 1.8, 2.35, secs), (0, 0.10, 0.45, 1.0, 0.75, 0.0, 0))
    F1, F2 = np.interp(t, (0, 0.9, 1.6, 2.4), (380, 820, 700, 330)), np.interp(t, (0, 0.9, 1.6, 2.4), (1500, 1220, 1050, 760))
    ph = 2 * PI * np.cumsum(f) / SR
    x = np.zeros(n)
    for k in range(1, 26):
        h = k * f
        x += np.sin(k * ph) / k ** 0.7 * (np.exp(-((h - F1) / 130) ** 2) + 0.55 * np.exp(-((h - F2) / 170) ** 2) + 0.16 * np.exp(-((h - 2600) / 320) ** 2) + 0.03)
    x = a * (x + 0.50 * band(r.normal(size=n), 500, 2600))
    put(x, 0.5 * band(r.normal(size=int(SR * 0.5)), 700, 3000) * np.sin(PI * np.linspace(0, 1, int(SR * 0.5))) ** 2, 0.02, 0.5)
    return inside(x, 0.5, 4600, 0.24, 22691)


def steps98(secs=8.68):
    """One pair of feet in new snow, a step every 0.354 s. Loop (24.5 steps are cut to 24)."""
    r = np.random.default_rng(22692)
    n = int(SR * 0.3543 * 24)
    x = np.zeros(n + SR)
    for i in range(24):
        m = int(SR * 0.22)
        t = np.arange(m) / SR
        q = band(r.normal(size=m), 700, 5200) * (r.random(m) < 0.10 + 0.5 * np.exp(-t * 20)) * np.sin(PI * np.minimum(1, t / 0.20)) ** 0.8
        put(x, q, 0.3543 * i + r.uniform(0, 0.012), 0.8 + 0.15 * (i % 2)), put(x, 5 * _thud(r, 0.4, 0.2), 0.3543 * i, 0.10)
    return inside(x[:n], 0.3, 6000, 0.12, 22693)[:n]


def many98(secs=10.0):
    """Fifty people walk off through the snow, each at their own pace; somebody claps his arms, somebody hums. Loop."""
    def f(r):
        n = int(SR * (secs + 1))
        x = np.zeros(n)
        for q in range(16):
            p, at, g = r.uniform(0.44, 0.62), r.uniform(0, 0.5), r.uniform(0.15, 0.7)
            while at < secs + 0.7:
                m = int(SR * 0.17)
                put(x, band(r.normal(size=m), 600, 4600) * np.sin(PI * np.linspace(0, 1, m)) ** 0.9 * (r.random(m) < 0.45), at, 0.30 * g)
                at += p * r.uniform(0.96, 1.04)
        for q in range(9):                                      # words that nobody can make out
            m = int(SR * r.uniform(0.5, 1.3))
            t = np.arange(m) / SR
            hz = r.uniform(105, 230)
            ph = 2 * PI * np.cumsum(hz * (1 + 0.10 * np.sin(2 * PI * 1.7 * t + r.uniform(0, 6)))) / SR
            syl = np.abs(np.sin(2 * PI * 2.4 * t + r.uniform(0, 3))) ** 1.2
            put(x, sum(np.sin(k * ph) / k for k in range(1, 9)) * syl * np.abs(np.sin(PI * t / t[-1])) ** 0.5, r.uniform(0, secs - 0.5), 0.050 * r.uniform(0.4, 1))
        return x
    y = loop(wide(f, (22694, 22695)), 1.0)
    return np.stack([band(y[:, 0], 90, 6500), band(y[:, 1], 90, 6500)], 1)


def pinch98(secs=0.9):
    """A pinch through a winter coat, and the breath that goes in. At 0.05 s."""
    r = np.random.default_rng(22696)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.32)
    t = np.arange(n) / SR
    put(x, np.sin(2 * PI * np.cumsum(720 + 900 * (t / 0.3) ** 0.6) / SR) * np.sin(PI * t / t[-1]) ** 1.5, 0.05, 0.14), put(x, _flap(r, 0.5, 0.15), 0.03, 0.4)
    m = int(SR * 0.3)
    put(x, band(r.normal(size=m), 1500, 6000) * np.linspace(0, 1, m) ** 1.5, 0.14, 0.4)
    return inside(x, 0.3, 5200, 0.16, 22697)


def shiver98(secs=1.7):
    """Snow slides into a collar at 0.05 s, and all the way down."""
    r = np.random.default_rng(22698)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 0.6 * band(r.normal(size=n), 1800, 8000) * np.clip((t - 0.05) / 0.03, 0, 1) * np.exp(-np.maximum(0, t - 0.05) * 3.2)
    for i in range(18):                                         # teeth
        put(x, modes([(r.uniform(1700, 2100), 1.0, 90), (3300, 0.5, 130)], 0.06, 1.0, 0.4, int(r.integers(1 << 30))), 0.45 + 0.052 * i, 0.16 * np.sin(PI * (i + 1) / 19))
    q = int(SR * 0.42)
    u = np.linspace(0, 1, q)
    put(x, band(r.normal(size=q), 1300, 5200) * u ** 1.3, 0.06, 0.55)
    return inside(x, 0.3, 6000, 0.16, 22699)


def lids98(secs=1.2):
    """Two eyelids are pushed open: rubber. At 0.05 s and 0.26 s."""
    x = np.zeros(int(SR * secs))
    for at, a, b in ((0.05, 520, 980), (0.26, 600, 1180)):
        n = int(SR * 0.20)
        u = np.linspace(0, 1, n)
        f = a + (b - a) * u ** 1.4
        put(x, np.sin(2 * PI * np.cumsum(f) / SR) * (1 + 0.5 * np.sin(2 * PI * np.cumsum(f * 0.11) / SR)) * np.sin(PI * u) ** 0.7, at, 0.35)
        put(x, modes([(b, 1.0, 34), (b * 2.1, 0.3, 50)], 0.2, 1.0, 0.3, 22700), at + 0.19, 0.25)
    return inside(x, 0.3, 5200, 0.16, 22701)


def pane98(secs=1.2):
    """A forehead against a cold window. At 0.03 s."""
    r = np.random.default_rng(22702)
    x = np.zeros(int(SR * secs))
    put(x, 6 * _thud(r, 0.7, 0.3), 0.03, 0.4), put(x, modes([(196, 1.0, 14), (431, 0.5, 18), (980, 0.2, 26)], 0.8, 1.0, 0.1, 22703), 0.03, 0.5)
    return inside(x, 0.4, 3200, 0.2, 22704)


def gone98(secs=3.2):
    """Two hands go out like breath on a window: a bar bowed backwards, and air. Fades from 0.1 to 1.6 s."""
    r = np.random.default_rng(22705)
    n = int(SR * secs)
    t = np.arange(n) / SR
    a = np.interp(t, (0, 1.35, 1.6, 3.2), (0, 1, 0.55, 0)) ** 1.6
    x = a * sum(np.sin(2 * PI * f * (1 - 0.018 * np.clip((t - 1.4) / 1.5, 0, 1)) * t + k) * (1 + 0.4 * np.sin(2 * PI * (3.1 + 0.4 * k) * t)) / (k + 1.5) for k, f in enumerate((622.3, 739.9, 932.3, 1244.5)))
    x += 0.8 * a * band(r.normal(size=n), 1200, 5200) * 0.35
    return room(x, 1.8, 4200, 0.45, 22706)[:n]


def pat98(secs=1.6):
    """Empty sleeves pat a coat. At 0.05, 0.42, 0.80 s."""
    r = np.random.default_rng(22707)
    x = np.zeros(int(SR * secs))
    for at in (0.05, 0.42, 0.80):
        put(x, _flap(r, 0.7, 0.18), at, 0.5), put(x, 4 * _thud(r, 0.5, 0.2), at, 0.25)
    return inside(x, 0.3, 3600, 0.16, 22708)


def ding98(secs=3.4):
    """A button that nobody has pushed for forty years: it sticks, it gives (0.05 s), and somewhere in front a bell remembers what it is for (0.13 s)."""
    r = np.random.default_rng(22709)
    x = np.zeros(int(SR * secs))
    put(x, _wood(r, 0.9, 1.7), 0.05, 0.45), put(x, _crust(r, 0.6, 0.12), 0.03, 0.4)
    put(x, _bell(22710, 1318.5, 3.0, 0.9), 0.13, 0.95), put(x, _bell(22711, 1318.5 * 0.7937, 2.8, 0.9), 0.44, 0.80)
    return inside(x, 1.0, 8000, 0.30, 22712)


def lamp98(secs=0.8):
    """A relay, and a red lamp behind glass. At 0.03 s."""
    r = np.random.default_rng(22713)
    x = np.zeros(int(SR * secs))
    n = len(x)
    t = np.arange(n) / SR
    put(x, _wood(r, 0.8, 2.3, 0.2), 0.03, 0.6)
    x += 0.05 * np.sin(2 * PI * 120 * t) * np.exp(-t * 4) * (t > 0.03)
    return inside(x, 0.3, 5200, 0.2, 22714)


def wipe98(secs=1.2):
    """A woollen sleeve on a wet window, once round. From 0.05 to 0.8 s."""
    r = np.random.default_rng(22715)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n + SR)
    put(x, _slip95(r, 0.75, 620, 940, 0.8), 0.05, 0.40)
    y = x[:n] + 0.35 * band(r.normal(size=n), 700, 3600) * np.sin(PI * np.clip((t - 0.05) / 0.75, 0, 1))
    return inside(y, 0.3, 5200, 0.16, 22716)


def tin98(secs=1.6):
    """A lunch tin: two catches at 0.04, the lid at 0.18, and it rocks. Then nothing in it."""
    r = np.random.default_rng(22717)
    x = np.zeros(int(SR * secs))
    for at, g, h in ((0.04, 0.6, 3.0), (0.07, 0.5, 3.3), (0.18, 1.0, 1.7), (0.30, 0.55, 1.75), (0.40, 0.35, 1.8), (0.48, 0.2, 1.85)):
        put(x, _iron(r, g, 0.7, h), at, 0.40)
    put(x, _hinge(r, 0.14, 420, 700, 0.6), 0.05, 0.25)
    for i in range(5):
        put(x, _crust(r, 0.3, 0.05), 0.75 + 0.07 * i, 0.25)
    return inside(x, 0.4, 6800, 0.22, 22718)


def tel98(secs=2.6):
    """A telephone as big as a brick looks for a network that was switched off long ago: a beep at 0.05, air, two beeps at 1.35."""
    r = np.random.default_rng(22719)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 0.12 * band(r.normal(size=n), 700, 3200) * (0.5 + 0.5 * np.sin(2 * PI * 7 * t)) * np.clip((t - 0.2) / 0.1, 0, 1) * np.clip((1.3 - t) / 0.1, 0, 1)
    for at, d in ((0.05, 0.14), (1.35, 0.09), (1.50, 0.22)):
        m = int(SR * d)
        put(x, np.sign(np.sin(2 * PI * (880 if at < 1 else 620) * np.arange(m) / SR)) * np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / 200), at, 0.13)
    x = band(x, 500, 3600)
    return inside(x, 0.3, 4200, 0.12, 22720)


def turn98(secs=1.8):
    """Arms out, once round in an empty aisle: a coat, straps, two small boots. From 0.05 s."""
    r = np.random.default_rng(22721)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 0.5 * band(r.normal(size=n), 300, 1600) * np.sin(PI * np.clip((t - 0.05) / 1.5, 0, 1)) ** 1.6
    for at in (0.10, 0.45, 0.80, 1.15):
        put(x, _wood(r, 0.6, 0.8), at, 0.35), put(x, 4 * _thud(r, 0.5, 0.2), at, 0.25)
    return inside(x, 0.5, 4200, 0.24, 22722)


def hop98(secs=0.9):
    """A small person tries out a seat. At 0.02 s."""
    r = np.random.default_rng(22723)
    x = np.zeros(int(SR * secs))
    put(x, _spring98(r, 280, 0.7, 0.8), 0.02, 0.70), put(x, 2 * _thud(r, 0.7, 0.25), 0.02, 0.4), put(x, _flap(r, 0.5, 0.18), 0.02, 0.3)
    return inside(x, 0.3, 4800, 0.2, 22724)


def creep98(secs=7.0):
    """It gets warm again: fog comes back over fourteen windows, very quietly, and one by one they breathe in. Louder to 6.2 s."""
    def f(r):
        n = int(SR * secs)
        t = np.arange(n) / SR
        a = np.clip(t / 6.2, 0, 1) ** 1.8 * np.clip((secs - t) / 0.7, 0, 1)
        b = 0.5 - 0.5 * np.cos(2 * PI * t / 3.1)
        return a * (band(r.normal(size=n), 240, 1300) * b + 0.35 * band(r.normal(size=n), 2000, 6000) * b ** 2)
    x = wide(f, (22725, 22726))
    n = len(x)
    t = np.arange(n) / SR
    d = sum(np.sin(2 * PI * q * t + k) / (k + 1.4) for k, q in enumerate((110, 164.8, 233.1, 311.1))) * np.clip(t / 5.5, 0, 1) ** 2 * np.clip((secs - t) / 0.7, 0, 1) * 0.22
    return x + d[:, None]


def feel98(secs=1.0):
    """Tiptoe on a rubber floor. At 0.05 s."""
    r = np.random.default_rng(22727)
    x = np.zeros(int(SR * secs))
    put(x, _creak(r, 0.3, 380), 0.05, 0.4), put(x, _flap(r, 0.4, 0.2), 0.02, 0.35)
    return inside(x, 0.3, 4200, 0.2, 22728)


NOROOMSET98 = dict(tune98=(tune98, 0.80), low98=(low98, 0.80), ride98=(ride98, 0.60), idle98=(idle98, 0.60), out98=(out98, 0.60), snor98=(snor98, 0.70), breath98=(breath98, 0.60), heat98=(heat98, 0.60), door98=(door98, 0.80), doorc98=(doorc98, 0.80),
                   brake98=(brake98, 0.80), fog98=(fog98, 0.70), spot98=(spot98, 0.70), poing98=(poing98, 0.85), poings98=(poings98, 0.88), sink98=(sink98, 0.75), muff98=(muff98, 0.65), yawn98=(yawn98, 0.75), steps98=(steps98, 0.70), many98=(many98, 0.70),
                   pinch98=(pinch98, 0.70), shiver98=(shiver98, 0.75), lids98=(lids98, 0.65), pane98=(pane98, 0.70), gone98=(gone98, 0.75), pat98=(pat98, 0.65), ding98=(ding98, 0.90), lamp98=(lamp98, 0.65), wipe98=(wipe98, 0.70), tin98=(tin98, 0.80),
                   tel98=(tel98, 0.65), turn98=(turn98, 0.65), hop98=(hop98, 0.75), creep98=(creep98, 0.75), feel98=(feel98, 0.60))


# ---------------------------------------------------------------- EP99: betobeto-san, and what it runs away from
Q99 = 0.476                                                     # one wooden step
# (beat, length, midi): eight bars of four, somebody walks home and somebody walks behind
TUNE99 = [(0, 1, 62), (1, 1, 65), (2, 1, 69), (3, 1, 67), (4.5, 0.5, 65), (5, 1, 64), (6, 2, 62), (8, 1, 62), (9, 1, 65), (10, 1, 69), (11, 1, 72), (12.5, 0.5, 71), (13, 1, 69), (14, 2, 67),
          (16, 1, 70), (17, 1, 69), (18, 1, 67), (19, 1, 65), (20.5, 0.5, 67), (21, 1, 69), (22, 2, 64), (24, 1, 65), (25, 1, 64), (26, 1, 62), (27, 1, 61), (28.5, 0.5, 64), (29, 1, 57), (30, 2, 62)]
BASS99 = [(38, 45), (38, 43), (38, 45), (36, 43), (34, 41), (38, 45), (33, 40), (38, 45)]


def _mar99(midi, secs, force, seed):
    """A marimba, played with yarn: a dark bar over a tube of air."""
    f = 440 * 2 ** ((midi - 69) / 12)
    t = np.arange(int(SR * secs)) / SR
    r = np.random.default_rng(seed)
    d = 2.6 + f / 210
    x = np.sin(2 * PI * f * t) * np.exp(-t * d) + 0.24 * np.sin(2 * PI * 3.98 * f * t + 0.4) * np.exp(-t * d * 5.5) + 0.06 * np.sin(2 * PI * 9.6 * f * t) * np.exp(-t * 60) * (f * 9.6 < 15000)
    x += 0.10 * band(r.normal(size=len(t)), 180, 1300) * np.exp(-t * 85)
    return force * x * np.minimum(1, t / 0.002) * np.clip((secs - t) / 0.12, 0, 1)


def _geta99(r, force=1.0, side=0, road=1.0):
    """A wooden shoe: two teeth come down one after the other, the board above them rings. road: how much of the asphalt is still under the leaves."""
    hz = (1.0, 0.79)[side % 2] * r.uniform(0.985, 1.015)
    x = np.zeros(int(SR * 0.62))
    b = modes([(452 * hz, 1.0, 24), (1010 * hz, 0.62, 34), (1705 * hz, 0.34, 48), (2890 * hz, 0.16, 70), (188 * hz, 0.5, 30)], 0.42, force, 0.35, int(r.integers(1 << 30)))
    put(x, b, 0.0, 0.62 * road), put(x, b, 0.052 + 0.006 * r.random(), 1.0 * road)
    n = int(SR * 0.10)
    put(x, band(r.normal(size=n), 700, 4200) * np.sin(PI * np.arange(n) / n) ** 2, 0.07, 0.22 * force)      # it scrapes a little
    return x


def _fallen99(r, secs, force=1.0, wet=0.35):
    """A foot goes into dry fan leaves: a soft crush, then they slide back."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 1.9 * band(r.normal(size=n), 900, 5200) * np.minimum(1, t / 0.018) * np.exp(-t / 0.075) + 0.55 * band(r.normal(size=n), 2600, 9000) * np.minimum(1, t / 0.05) * np.exp(-t / 0.17)
    for _ in range(int(16 * force) + 4):
        k = int(SR * r.uniform(0.002, 0.008))
        put(x, band(r.normal(size=max(k, 64)), 1800, 9000)[:k] * np.exp(-np.arange(k) / (0.3 * k)), min(secs - 0.02, r.exponential(0.09)), r.uniform(0.5, 2.2))
    return force * (x + wet * 2.2 * band(r.normal(size=n), 60, 220) * np.exp(-t / 0.05))


def tune99(secs=15.6):
    """Eight bars of 1.904 s from 0.02: marimba, a plucked bass, and the wooden shoes themselves for a drum."""
    n = int(SR * secs)
    x, z = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    r = np.random.default_rng(22800)
    for i, (a, d, k) in enumerate(TUNE99):
        put(x, _mar99(k, 1.1 + 0.4 * d, 0.95, 22801 + i), 0.02 + a * Q99 + r.uniform(0, 0.008), 0.44)
        if d == 2:
            put(x, _mar99(k + 12, 1.2, 0.5, 22850 + i), 0.02 + (a + 1) * Q99, 0.15)
    for i, (a, b) in enumerate(BASS99):
        for q, k, g in ((0, a, 1.0), (2, b, 0.8), (3.5, a, 0.45)):
            put(z, _pluck98(k, 0.95, 0.9, 22880 + 3 * i + int(q)), 0.02 + (4 * i + q) * Q99, 0.50 * g)
        for q in range(4):
            put(z, _geta99(r, 0.5, q), 0.02 + (4 * i + q) * Q99, 0.15 if q % 2 == 0 else 0.11)
    return room(x[:n] + z[:n], 1.2, 5200, 0.26, 22920)[:n]


def low99(secs=15.6):
    """The same way home, but there is one more: low bars, a bow, and steps that don't fit. Bars of 3.808 s."""
    n = int(SR * secs)
    x = np.zeros(n + 8 * SR)
    r = np.random.default_rng(22930)
    for i, c in enumerate(((38, 45, 50, 53), (37, 44, 50, 53), (36, 43, 50, 54), (37, 45, 49, 52))):
        put(x, _bow91(c[0], 4.0, 0.7, 22931 + i, 1.4), 0.02 + 3.808 * i, 0.16), put(x, _bow91(c[2], 3.7, 0.4, 22936 + i, 1.8), 0.12 + 3.808 * i, 0.06)
        for j, (a, k) in enumerate(((0, 0), (0.952, 2), (1.666, 3), (2.380, 1), (3.094, 2))):
            put(x, _mar99(c[k], 1.8, 0.9, 22940 + 6 * i + j), 0.02 + 3.808 * i + a, 0.30)
        put(x, _geta99(r, 0.5, i), 0.02 + 3.808 * i + 2.85, 0.10)
    return room(x[:n], 1.9, 2600, 0.46, 22970)[:n]


def after99(secs=1.7):
    """After you: two notes up, an open hand. Hit .04/.28."""
    x = np.zeros(int(SR * secs))
    for i, (a, k) in enumerate(((0.04, 69), (0.28, 74), (0.285, 65))):
        put(x, _mar99(k, 1.3, 0.9, 22980 + i), a, (0.42, 0.50, 0.24)[i])
    return room(x, 1.0, 5200, 0.30, 22984)[:len(x)]


def no99(secs=1.9):
    """No. The same two notes, from far below, the other way. Hit .04/.34."""
    x = np.zeros(int(SR * secs))
    for i, (a, k) in enumerate(((0.04, 45), (0.34, 44), (0.345, 37))):
        put(x, _mar99(k, 1.5, 1.0, 22986 + i), a, (0.55, 0.62, 0.40)[i])
    return room(x, 1.4, 2600, 0.40, 22990)[:len(x)]


def idea99(secs=1.3):
    """Something occurs to me. Hit .04."""
    x = np.zeros(int(SR * secs))
    for i, k in enumerate((62, 65, 69, 74, 77)):
        put(x, _mar99(k, 0.9, 0.8, 22992 + i), 0.04 + 0.075 * i, 0.40)
    return room(x, 0.9, 5600, 0.28, 22998)[:len(x)]


def night99(secs=13.4):
    """A street of trees in November: air in dry leaves, one that ticks down now and then, a town far off, the last cricket."""
    n = int(SR * secs)

    def one_(r):
        g = _gust(r, n, 0.30)
        x = 0.42 * band(r.normal(size=n), 1500, 6500) * g ** 2 + 0.16 * band(r.normal(size=n), 60, 240) + 0.05 * band(r.normal(size=n), 240, 700)
        for _ in range(26):
            k = int(SR * r.uniform(0.004, 0.012))
            put(x, band(r.normal(size=max(k, 80)), 1600, 7000)[:k] * np.exp(-np.arange(k) / (0.35 * k)), r.uniform(0, secs - 0.1), r.uniform(0.25, 0.9))
        t = np.arange(n) / SR
        on = (np.sin(2 * PI * t / 3.35 + r.uniform(0, 6)) > 0.2) * 1.0
        on = np.convolve(on, np.ones(2205) / 2205, "same")
        return x + 0.030 * np.sin(2 * PI * 3950 * t) * (0.5 + 0.5 * np.sin(2 * PI * 17 * t)) ** 3 * on
    return loop(wide(one_, (23000, 23001)), 1.2)


def wind99(secs=3.6):
    """The whole avenue lets go of its leaves at once. Loudest at 1.2."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.minimum(1, t / 1.1) ** 1.6 * np.exp(-np.maximum(0, t - 1.2) / 0.75)
    return wide(lambda r: e * (0.8 * band(r.normal(size=n), 1300, 7000) * (0.7 + 0.5 * np.abs(band(r.normal(size=n), 4, 18)) * 3) + 0.5 * band(r.normal(size=n), 120, 600)), (23005, 23006))


def _steps99(times, secs, fn, seed, soft=0.0):
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i, a in enumerate(times):
        put(x, fn(r, i), a % secs)
    y = x[:n].copy()
    y[:SR] += x[n:]                                             # what still rings at the end rings on at the beginning
    return shaft(y, 0.16, 0.7, 4200, seed + 1) if soft == 0 else shaft(y, 0.26, 1.0, 3400, seed + 1)


def clogs99(secs=11.424):
    """Wooden shoes walk behind you through the leaves: karan, koron. A loop of 24 steps, one every .476 s."""
    def f(r, i):
        x = _geta99(r, r.uniform(0.85, 1.05), i)
        put(x, _fallen99(r, 0.4, 0.5), 0.0, 0.16)
        return x
    return _steps99([Q99 * i for i in range(24)], secs, f, 23010)


def clogrun99(secs=6.032):
    """The same shoes run for their lives. A loop of 32 steps, one every .1885 s."""
    def f(r, i):
        x = _geta99(r, r.uniform(0.9, 1.2), i)
        put(x, _fallen99(r, 0.4, 1.0), 0.0, 0.34)
        return x
    return _steps99([0.1885 * i for i in range(32)], secs, f, 23020)


def clog99(secs=0.9):
    """One wooden step. Hit .03."""
    r = np.random.default_rng(23030)
    x = np.zeros(int(SR * secs))
    put(x, _geta99(r, 1.0, 0), 0.03), put(x, _fallen99(r, 0.4, 0.5), 0.02, 0.20)
    return room(x, 0.7, 4200, 0.26, 23031)[:len(x)]


def clogb99(secs=0.9):
    """The other one. Hit .03."""
    r = np.random.default_rng(23034)
    x = np.zeros(int(SR * secs))
    put(x, _geta99(r, 1.0, 1), 0.03), put(x, _fallen99(r, 0.4, 0.5), 0.02, 0.20)
    return room(x, 0.7, 4200, 0.26, 23035)[:len(x)]


def feet99(secs=11.81):
    """My sneakers in the leaves, one step every .5905 s, 20 steps."""
    return _steps99([0.5905 * i for i in range(20)], secs, lambda r, i: _fallen99(r, 0.5, r.uniform(0.75, 1.0)), 23040)


def run99(secs=6.63):
    """My sneakers run through the leaves, one step every .3315 s, 20 steps."""
    return _steps99([0.3315 * i for i in range(20)], secs, lambda r, i: _fallen99(r, 0.42, r.uniform(1.0, 1.4)), 23050)


def _sole99(r, kind, force=1.0):
    """What one of its feet sounds like: a boot, a slipper, a swimming fin, a loafer, a roller skate, a sneaker, a high heel, a sandal."""
    x = np.zeros(int(SR * 0.6))
    if kind == 0:
        put(x, _thud(r, 1.0, 0.4), 0.0, 1.6), put(x, band(r.normal(size=4000), 200, 1400) * np.exp(-np.arange(4000) / 700), 0.0, 1.6)
    elif kind == 1:
        put(x, band(r.normal(size=5200), 400, 2600) * np.exp(-np.arange(5200) / 620), 0.0, 2.2), put(x, band(r.normal(size=2600), 900, 4200) * np.exp(-np.arange(2600) / 260), 0.10, 1.9)
    elif kind == 2:                                             # flap
        n = 7000
        put(x, band(r.normal(size=n), 160, 1900) * np.exp(-np.arange(n) / 950), 0.0, 2.6), put(x, modes([(310, 1.0, 30), (640, 0.6, 44)], 0.3, 0.8, 0.3, int(r.integers(1 << 30))), 0.0, 0.8)
    elif kind == 3:
        put(x, modes([(205, 1.0, 44), (520, 0.7, 70), (1240, 0.3, 90)], 0.3, 1.0, 0.5, int(r.integers(1 << 30))), 0.0, 0.8), put(x, _fallen99(r, 0.3, 0.4), 0.07, 0.25)
    elif kind == 4:                                             # four little wheels
        for q in range(4):
            put(x, modes([(1480 + 90 * q, 1.0, 60), (3100 + 160 * q, 0.6, 80), (640, 0.7, 55)], 0.25, 0.8, 0.3, int(r.integers(1 << 30))), 0.016 * q, 0.40)
        n = 9000
        put(x, band(r.normal(size=n), 500, 2400) * np.exp(-np.arange(n) / 3000) * (0.6 + 0.4 * np.sin(2 * PI * 46 * np.arange(n) / SR)), 0.03, 0.8)
    elif kind == 5:
        put(x, _fallen99(r, 0.4, 0.9), 0.0, 0.7)
    elif kind == 6:                                             # tock
        put(x, modes([(1320, 1.0, 60), (2650, 0.6, 85), (560, 0.6, 50)], 0.25, 1.0, 0.4, int(r.integers(1 << 30))), 0.0, 0.9)
    else:
        put(x, band(r.normal(size=4200), 300, 2200) * np.exp(-np.arange(4200) / 520), 0.0, 2.2), put(x, band(r.normal(size=1800), 1500, 6000) * np.exp(-np.arange(1800) / 200), 0.085, 1.8)
    put(x, _fallen99(r, 0.45, 0.6), 0.0, 0.30)
    return force * x


def _herd99(secs, every, seed, force=1.0):
    k = int(round(secs / every))
    return _steps99([every * i for i in range(k)], secs, lambda r, i: _sole99(r, (3 * i + i // 8) % 8, force * r.uniform(0.8, 1.1)), seed, 1.0)


def many99(secs=9.6):
    """Somebody very long walks through the leaves, and every foot wears something else: five steps a second."""
    return _herd99(secs, 0.20, 23060)


def manyr99(secs=6.0):
    """The same one runs."""
    return _herd99(secs, 0.0625, 23070)


def boot99(secs=1.5):
    """It puts down one foot, somewhere in the dark: a boot. Hit .05."""
    r = np.random.default_rng(23080)
    x = np.zeros(int(SR * secs))
    put(x, _sole99(r, 0, 1.2), 0.05), put(x, _fallen99(r, 0.6, 1.4), 0.05, 0.60)
    return room(x, 1.3, 2600, 0.40, 23081)[:len(x)]


def slip99(secs=1.5):
    """A slipper. Hit .05."""
    r = np.random.default_rng(23084)
    x = np.zeros(int(SR * secs))
    put(x, _sole99(r, 1, 1.2), 0.05), put(x, _fallen99(r, 0.6, 1.4), 0.05, 0.60)
    return room(x, 1.3, 2600, 0.40, 23085)[:len(x)]


def flap99(secs=1.5):
    """A swimming fin. Hit .05."""
    r = np.random.default_rng(23088)
    x = np.zeros(int(SR * secs))
    put(x, _sole99(r, 2, 1.3), 0.05), put(x, _fallen99(r, 0.6, 1.5), 0.05, 0.60)
    return room(x, 1.3, 2600, 0.40, 23089)[:len(x)]


def _down99(kind, seed, secs=0.9):
    """A shoe that nobody wears is put down on a stone floor. Hit .03."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * secs))
    if kind == 8:
        put(x, _geta99(r, 1.0, 0), 0.03)
    else:
        y = _sole99(r, kind, 1.0)
        put(x, y, 0.03), put(x, 0.5 * y[: SR // 4], 0.10)
    return room(x, 0.8, 4200, 0.34, seed + 1)[:len(x)]


def dn99a():
    return _down99(0, 23100)


def dn99b():
    return _down99(1, 23102)


def dn99c():
    return _down99(2, 23104)


def dn99d():
    return _down99(3, 23106)


def dn99e():
    return _down99(4, 23108)


def dn99f():
    return _down99(5, 23110)


def dn99g():
    return _down99(6, 23112)


def dn99h():
    return _down99(7, 23114)


def dn99i():
    return _down99(8, 23116)


def land99(secs=2.2):
    """Leaves come down and stay lying on somebody: a soft, dry patter in the air."""
    n = int(SR * secs)

    def one_(r):
        x = np.zeros(n)
        for _ in range(60):
            k = int(SR * r.uniform(0.006, 0.020))
            put(x, band(r.normal(size=max(k, 200)), 900, 5200)[:k] * np.exp(-np.arange(k) / (0.3 * k)), np.clip(r.normal(0.95, 0.42), 0.02, secs - 0.05), r.uniform(0.5, 1.6))
        return x + 0.10 * band(r.normal(size=n), 1800, 7000) * np.sin(PI * np.arange(n) / n) ** 2
    return wide(one_, (23120, 23121))


def letgo99(secs=1.9):
    """It isn't there any more: all its leaves drop. Hit .05, they reach the ground at .62."""
    n = int(SR * secs)
    t = np.arange(n) / SR

    def one_(r):
        x = 0.9 * band(r.normal(size=n), 1600, 7500) * np.minimum(1, np.maximum(0, t - 0.03) / 0.05) * np.exp(-np.maximum(0, t - 0.05) / 0.28)
        for _ in range(46):
            k = int(SR * r.uniform(0.005, 0.014))
            put(x, band(r.normal(size=max(k, 200)), 1200, 6500)[:k] * np.exp(-np.arange(k) / (0.3 * k)), np.clip(r.normal(0.72, 0.16), 0.1, secs - 0.05), r.uniform(0.6, 1.7))
        return x
    return wide(one_, (23124, 23125))


def rise99(secs=3.2):
    """The leaves find out how tall it is: a rustle that climbs, and a breath of cold under it. Full at 2.3."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.clip(t / 2.3, 0, 1) ** 1.5 * np.exp(-np.maximum(0, t - 2.3) / 0.35)

    def one_(r):
        x = band(r.normal(size=n), 700, 7500) * (0.45 + np.abs(band(r.normal(size=n), 5, 22)) * 3.2)
        return e * (0.8 * x + 2.4 * band(r.normal(size=n), 40, 160))
    return wide(one_, (23128, 23129))


def lean99(secs=1.8):
    """It bends down to you: many leaves slide over each other. Most at .7."""
    n = int(SR * secs)
    u = np.arange(n) / n
    e = np.sin(PI * np.clip(u, 0, 1) ** 0.8) ** 2
    return wide(lambda r: e * (0.9 * band(r.normal(size=n), 900, 6000) * (0.4 + np.abs(band(r.normal(size=n), 9, 30)) * 3) + 1.3 * band(r.normal(size=n), 60, 260)), (23132, 23133))


def shake99(secs=1.5):
    """No, no: a head full of leaves is shaken. From .05."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.minimum(1, t / 0.05) * np.exp(-t / 0.55) * np.abs(np.sin(2 * PI * 2.1 * t)) ** 0.7
    return wide(lambda r: e * band(r.normal(size=n), 1200, 7800) * (0.5 + np.abs(band(r.normal(size=n), 14, 40)) * 2.6), (23136, 23137))


def small99(secs=1.2):
    """The little one shivers under its leaves. From .04."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.minimum(1, t / 0.04) * np.exp(-t / 0.5) * (0.5 + 0.5 * np.sin(2 * PI * 11 * t))
    return wide(lambda r: e * band(r.normal(size=n), 2200, 9000), (23140, 23141))


def hop99(secs=1.1):
    """I jump to the side: off .04, down .44."""
    r = np.random.default_rng(23144)
    x = np.zeros(int(SR * secs))
    put(x, _fallen99(r, 0.4, 0.9), 0.04, 0.7), put(x, _fallen99(r, 0.6, 1.5), 0.44, 1.1), put(x, _thud(r, 0.7, 0.4), 0.44, 0.8)
    return room(x, 0.7, 4200, 0.18, 23145)[:len(x)]


def pass99(secs=2.6):
    """It runs right past me: wooden shoes from the left ear to the right, and all the leaves after it. Level with me at 1.0."""
    r = np.random.default_rng(23148)
    n = int(SR * secs)
    x, y = np.zeros(n + SR), np.zeros(n + SR)
    for i in range(13):
        a = 0.06 + 0.1815 * i
        g = 1 / (1 + (2.6 * (a - 1.0)) ** 2)
        p = np.clip(0.5 + 0.75 * (a - 1.0), 0.05, 0.95)
        s = _geta99(r, 1.1, i)
        put(s, _fallen99(r, 0.4, 1.3), 0.0, 0.40)
        put(x, s, a, g * np.sqrt(1 - p)), put(y, s, a, g * np.sqrt(p))
    t = np.arange(n) / SR
    e = np.exp(-((t - 1.12) / 0.34) ** 2)
    w = 1.2 * band(r.normal(size=n), 500, 5200) * e
    p = np.clip(0.5 + 0.75 * (t - 1.0), 0.05, 0.95)
    return np.stack([x[:n] + w * np.sqrt(1 - p), y[:n] + w * np.sqrt(p)], 1)


def lost99(secs=2.0):
    """One shoe stays behind: it turns over in the air and comes down on its teeth. Off .04, down .66, .84, .95."""
    r = np.random.default_rng(23152)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.58)
    u = np.arange(n) / SR
    put(x, band(r.normal(size=n), 500, 2600) * np.abs(np.sin(2 * PI * 4.4 * u)) ** 3 * np.sin(PI * np.arange(n) / n), 0.06, 0.9)
    put(x, _geta99(r, 0.5, 0), 0.04, 0.5), put(x, _geta99(r, 1.2, 0), 0.66), put(x, _fallen99(r, 0.5, 1.2), 0.66, 0.5), put(x, _geta99(r, 0.8, 1), 0.84, 0.5), put(x, _geta99(r, 0.6, 0), 0.95, 0.3)
    return room(x, 0.9, 4400, 0.28, 23153)[:len(x)]


def wear99(secs=1.5):
    """Somebody slips into a wooden shoe and tries it: slide .05, down .70."""
    r = np.random.default_rng(23156)
    x = np.zeros(int(SR * secs))
    n = int(SR * 0.42)
    put(x, band(r.normal(size=n), 400, 2400) * np.sin(PI * np.arange(n) / n) ** 1.3, 0.05, 1.2)
    put(x, _geta99(r, 0.35, 1), 0.16, 0.5), put(x, _geta99(r, 1.2, 1), 0.70), put(x, _fallen99(r, 0.5, 1.2), 0.70, 0.5)
    return room(x, 1.0, 3800, 0.32, 23157)[:len(x)]


def bang99(secs=1.8):
    """Home: the door flies open (.03), I am in, it falls shut (1.05)."""
    r = np.random.default_rng(23160)
    x = np.zeros(int(SR * secs))
    put(x, _slam99(r, 0.45), 0.03), put(x, _slam99(r, 1.3), 1.05)
    n = int(SR * 0.9)
    put(x, band(r.normal(size=n), 700, 4200) * np.sin(PI * np.arange(n) / n) ** 2, 0.08, 0.25)
    return room(x, 0.9, 3200, 0.40, 23161)[:len(x)]


def _slam99(r, force):
    x = modes([(74, 1.0, 11), (131, 0.8, 15), (246, 0.5, 24), (520, 0.25, 40)], 0.6, force, 0.6, int(r.integers(1 << 30)))
    n = len(x)
    return x + force * 1.8 * band(r.normal(size=n), 150, 1700) * np.exp(-np.arange(n) / SR / 0.045)


def lock99(secs=0.9):
    """The lock goes round. Hit .06/.20."""
    r = np.random.default_rng(23164)
    x = np.zeros(int(SR * secs))
    for a, g in ((0.06, 0.6), (0.20, 1.1)):
        put(x, modes([(910, 1.0, 40), (1730, 0.8, 55), (3260, 0.5, 75), (290, 0.7, 34)], 0.3, g, 0.5, int(r.integers(1 << 30))), a)
    return room(x, 0.7, 4600, 0.30, 23165)[:len(x)]


def creak99(secs=1.0):
    """A floor board, where nobody stands. From .05."""
    r = np.random.default_rng(23168)
    x = np.zeros(int(SR * secs))
    y = _creak(r, 0.42, 210)
    put(x, y, 0.05, 1.0)
    return room(x, 0.8, 3000, 0.34, 23169)[:len(x)]


def out99(secs=2.4):
    """It runs right out of its shoes: eight laces give up one after the other, and off they fly. From .04, most at .30; in the air until .80."""
    r = np.random.default_rng(23172)
    n = int(SR * secs)
    x = np.zeros(n)
    for i in range(9):
        m = int(SR * 0.05)
        put(x, band(r.normal(size=m), 200, 1500) * np.exp(-np.arange(m) / (0.18 * m)), 0.04 + 0.045 * i, 2.4)              # pop
        k = int(SR * 0.62)
        u = np.arange(k) / SR
        put(x, band(r.normal(size=k), 500 + 60 * i, 2200 + 150 * i) * np.abs(np.sin(2 * PI * (3.6 + 0.3 * i) * u)) ** 3 * np.sin(PI * np.arange(k) / k), 0.08 + 0.045 * i, 0.45)
    t = np.arange(n) / SR
    x += 0.9 * band(r.normal(size=n), 700, 6000) * np.exp(-((t - 0.62) / 0.35) ** 2)
    return shaft(x, 0.2, 1.0, 4600, 23173)


def day99(secs=11.0):
    """The same street on a Saturday: sparrows, somebody sweeps, a bicycle bell a long way off."""
    n = int(SR * secs)

    def one_(r):
        x = 0.8 * _sparrows(r, n, 26, 0.8) + 0.10 * band(r.normal(size=n), 80, 500) + 0.10 * band(r.normal(size=n), 1500, 6000) * _gust(r, n, 0.3)
        for a in np.arange(0.4, secs - 0.7, 1.25):
            k = int(SR * 0.55)
            put(x, band(r.normal(size=k), 1400, 6500) * np.sin(PI * np.arange(k) / k) ** 1.4, a, 0.22)
        return x
    return loop(wide(one_, (23180, 23181)), 1.0)


AFTERSET99 = dict(tune99=(tune99, 0.80), low99=(low99, 0.80), after99=(after99, 0.75), no99=(no99, 0.80), idea99=(idea99, 0.75), night99=(night99, 0.60), wind99=(wind99, 0.75), clogs99=(clogs99, 0.80), clogrun99=(clogrun99, 0.85), clog99=(clog99, 0.85), clogb99=(clogb99, 0.85),
                  feet99=(feet99, 0.65), run99=(run99, 0.75), many99=(many99, 0.80), manyr99=(manyr99, 0.85), boot99=(boot99, 0.88), slip99=(slip99, 0.88), flap99=(flap99, 0.88), dn99a=(dn99a, 0.80), dn99b=(dn99b, 0.75), dn99c=(dn99c, 0.80), dn99d=(dn99d, 0.75),
                  dn99e=(dn99e, 0.75), dn99f=(dn99f, 0.70), dn99g=(dn99g, 0.75), dn99h=(dn99h, 0.75), dn99i=(dn99i, 0.80), land99=(land99, 0.60), letgo99=(letgo99, 0.75), rise99=(rise99, 0.80), lean99=(lean99, 0.75), shake99=(shake99, 0.75), small99=(small99, 0.60),
                  hop99=(hop99, 0.80), pass99=(pass99, 0.88), lost99=(lost99, 0.85), wear99=(wear99, 0.80), bang99=(bang99, 0.88), lock99=(lock99, 0.75), creak99=(creak99, 0.70), out99=(out99, 0.85), day99=(day99, 0.60))


# ---------------------------------------------------------------- EP100: forty plates, borrowed from the hill
Q100 = 0.60                                                     # one beat of the waltz
# (beat, length, midi): eight bars of three, played on plates
TUNE100 = [(0, 1, 67), (1, 1, 71), (2, 1, 74), (3, 2, 76), (5, 1, 74), (6, 1, 72), (7, 1, 71), (8, 1, 69), (9, 3, 71),
           (12, 1, 67), (13, 1, 71), (14, 1, 74), (15, 1.5, 79), (16.5, 0.5, 78), (17, 1, 76), (18, 1, 74), (19, 1, 72), (20, 1, 66), (21, 3, 67)]
BASS100 = [(43, 50, 55), (40, 52, 55), (45, 52, 57), (38, 50, 54), (43, 50, 55), (36, 52, 55), (38, 50, 54), (43, 50, 55)]


def _dish100(midi, secs, force, seed, wood=0.0):
    """A china plate hung on a string and struck with a cork: a clear note, its uneven partials, no sustain to speak of."""
    f = 440 * 2 ** ((midi - 69) / 12)
    r = np.random.default_rng(seed)
    t = np.arange(int(SR * secs)) / SR
    x = np.sin(2 * PI * f * t) * np.exp(-t * (2.2 + f / 420)) + 0.30 * np.sin(2 * PI * 1.0045 * f * t + 1) * np.exp(-t * 2.6)
    for q, g, d in ((2.32, 0.34, 7), (4.23, 0.17, 13), (6.60, 0.075, 24)):
        if f * q < 15000:
            x += g * np.sin(2 * PI * f * q * t + r.uniform(0, 6)) * np.exp(-t * d)
    x += (0.05 + wood) * band(r.normal(size=len(t)), 900, 5200) * np.exp(-t * 130)
    return force * x * np.minimum(1, t / 0.0015) * np.clip((secs - t) / 0.12, 0, 1)


def _chip100(r, force=1.0, hz=1.0, secs=0.5):
    """Two pieces of china touch, not on purpose."""
    f = r.uniform(1750, 2500) * hz
    return modes([(f, 1.0, 17), (f * 1.47, 0.7, 24), (f * 2.18, 0.5, 34), (f * 3.05, 0.28, 48), (f * 0.44, 0.35, 34)], secs, force, 0.35, int(r.integers(1 << 30)))


def tune100(secs=14.6):
    """Eight bars of 1.8 s from 0.02: forty plates are enough for a waltz."""
    n = int(SR * secs)
    x, z = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    r = np.random.default_rng(23200)
    for i, (a, d, k) in enumerate(TUNE100):
        put(x, _dish100(k, 1.2 + 0.5 * d, 0.95, 23201 + i), 0.02 + a * Q100 + r.uniform(0, 0.010), 0.46)
        if d >= 2:
            put(x, _dish100(k + 4 if k in (71, 76) else k + 12, 1.2, 0.5, 23230 + i), 0.02 + (a + 1) * Q100, 0.17)
    for i, (a, b, c) in enumerate(BASS100):
        put(z, _pluck98(a, 1.1, 0.95, 23250 + 3 * i), 0.02 + 3 * i * Q100, 0.52)
        for q in (1, 2):
            put(z, _harp97(b, 0.9, 0.7, 23251 + 3 * i + q), 0.02 + (3 * i + q) * Q100, 0.20)
            put(z, _harp97(c, 0.9, 0.7, 23281 + 3 * i + q), 0.03 + (3 * i + q) * Q100, 0.18)
    return room(x[:n] + z[:n], 1.1, 5600, 0.24, 23320)[:n]


def low100(secs=14.6):
    """The same plates at dusk. Four bars of 3.6 s: one note too low, one note too late."""
    n = int(SR * secs)
    x, z = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    for i, (a, k, g) in enumerate(((0.0, 67, 0.8), (1.2, 70, 0.7), (2.4, 66, 0.8), (3.6, 63, 0.7), (4.8, 67, 0.6), (6.3, 61, 0.8), (7.2, 62, 0.8), (8.4, 70, 0.6), (9.6, 66, 0.7), (10.8, 63, 0.8), (12.3, 62, 0.9), (13.2, 55, 0.6))):
        put(x, _dish100(k, 2.6, g, 23330 + i, 0.02), 0.02 + a, 0.42)
        put(x, _dish100(k - 12, 2.2, g * 0.6, 23350 + i), 0.05 + a, 0.24)
    for i, (a, b) in enumerate(((43, 46), (39, 46), (42, 45), (38, 45))):
        put(z, _bow91(a, 3.7, 0.55, 23370 + i, 0.9), 3.6 * i, 0.30), put(z, _bow91(b, 3.5, 0.40, 23376 + i, 1.1), 3.6 * i + 0.1, 0.20)
    return room(x[:n] + z[:n], 1.8, 3600, 0.42, 23390)[:n]


def wed100(secs=15.4):
    """A wedding in the garden: the same waltz on a fiddle and a squeezebox, feet on the grass, forty people who all talk at once. Loops."""
    n = int(SR * secs)
    r = np.random.default_rng(23400)
    x, z = np.zeros(n + 6 * SR), np.zeros(n + 6 * SR)
    for i, (a, d, k) in enumerate(TUNE100):
        put(x, _bow91(k, d * Q100 * 0.96, 0.9, 23401 + i, 0.10), 0.02 + a * Q100, 0.40)
    for i, (a, b, c) in enumerate(BASS100):
        put(z, _pluck98(a, 1.0, 1.0, 23430 + i), 0.02 + 3 * i * Q100, 0.60)
        for q in (1, 2):
            for k in (b, c):
                put(z, _reed(k + 12, 0.34, 0.6, 0.5, 23440 + 6 * i + q + k), 0.02 + (3 * i + q) * Q100, 0.13)
    t = np.arange(n) / SR
    y = x[:n] + z[:n]
    out = room(y, 1.0, 3400, 0.30, 23480)[:n]

    def folk(q):
        s = np.zeros(n)
        for _ in range(70):
            m = int(SR * q.uniform(0.25, 0.9))
            f = q.choice((120, 150, 190, 230)) * q.uniform(0.9, 1.1)
            u = np.arange(m) / SR
            v = np.sign(np.sin(2 * PI * f * u * (1 + 0.04 * np.sin(2 * PI * 2.6 * u))))
            put(s, band(v + 0.3 * q.normal(size=m), 380, 1700) * np.abs(np.sin(2 * PI * 2.3 * u + q.uniform(0, 3))) * np.sin(PI * np.arange(m) / m), q.uniform(0, secs - 1), 0.055)
        for _ in range(8):
            put(s, _chip100(q, 0.5, 1.2), q.uniform(0, secs - 1), 0.10)
        return s + 0.012 * band(q.normal(size=n), 300, 3000)
    del t, r
    return loop(out * 0.8 + wide(folk, (23481, 23482)), 1.0)


def hill100(secs=13.2):
    """Evening on a bare hill: grass, wind over one stone, a cricket, a sheep bell in the valley. Loops."""
    n = int(SR * secs)

    def one_(r):
        g = _gust(r, n, 0.25)
        x = 0.75 * band(r.normal(size=n), 180, 900) * g + 0.42 * band(r.normal(size=n), 2200, 7600) * g ** 2 + 0.55 * band(r.normal(size=n), 60, 240) * g
        for a in np.arange(0.5, secs - 1.3, 2.7):
            put(x, _chirr(r, 0.7, 4300, 24, 0.5)[:int(SR * 0.7)], a + r.uniform(0, 0.4), 0.05)
        for _ in range(3):
            put(x, _dish100(r.integers(80, 86), 0.9, 0.5, int(r.integers(1 << 30))), r.uniform(0.5, secs - 1.5), 0.035)
        return x
    return loop(wide(one_, (23490, 23491)), 1.2)


def dew100(secs=13.0):
    """The hill at sunrise: a few birds, and water that drips off something. Loops."""
    n = int(SR * secs)

    def one_(r):
        x = 0.75 * _sparrows(r, n, 20, 0.7) + 0.20 * band(r.normal(size=n), 150, 900) * _gust(r, n, 0.3) + 0.12 * band(r.normal(size=n), 2200, 7000) * _gust(r, n, 0.2)
        for _ in range(16):
            put(x, _drop(int(r.integers(1 << 30)), r.uniform(700, 1500), 1.0), r.uniform(0.1, secs - 0.5), r.uniform(0.15, 0.45))
        return x
    return loop(wide(one_, (23495, 23496)), 1.0)


def knock100(secs=1.6):
    """A fist on the stone. It is not solid. Hit .03."""
    r = np.random.default_rng(23500)
    x = np.zeros(int(SR * secs))
    put(x, modes([(96, 1.0, 9), (158, 0.8, 12), (247, 0.55, 18), (610, 0.35, 45), (1320, 0.22, 70)], 0.9, 1.0, 0.45, 23501), 0.03)
    n = int(SR * 0.08)
    put(x, band(r.normal(size=n), 400, 3200) * np.exp(-np.arange(n) / SR / 0.012), 0.03, 2.2)
    return room(x, 1.3, 1900, 0.75, 23502)[:len(x)]


def open100(secs=2.8):
    """The door in the hill: a round latch, wood, and warm air that comes out. Latch .05, open by 1.2."""
    r = np.random.default_rng(23505)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    put(x, _wood(r, 1.0, 0.8), 0.05, 0.8), put(x, modes([(840, 1, 30), (1730, 0.6, 44)], 0.3, 0.7, 0.4, 23506), 0.05, 0.6)
    put(x, _hinge(r, 0.95, 170, 260, 0.8), 0.18, 0.40)
    x += 0.9 * band(r.normal(size=n), 120, 1000) * np.exp(-((t - 1.0) / 0.55) ** 2)
    for i, k in enumerate((67, 71, 74, 79)):
        put(x, _dish100(k, 1.8, 0.8, 23507 + i), 0.75 + 0.09 * i, 0.30)
    return shaft(x, 0.3, 1.2, 3600, 23512)


def _door100(secs, seed, hz=1.0):
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * secs))
    put(x, _wood(r, 1.0, 0.62 * hz, 0.5), 0.03, 1.0)
    put(x, modes([(88 * hz, 1.0, 14), (143, 0.7, 18), (262, 0.4, 26)], 0.7, 1.0, 0.2, seed + 1), 0.03, 0.9)
    for i in range(3):                                          # the letterbox rattles
        put(x, modes([(1180 * r.uniform(0.96, 1.04), 1.0, 26), (2610, 0.6, 38), (4020, 0.3, 50)], 0.25, 0.5, 0.4, seed + 2 + i), 0.045 + 0.035 * i, 0.20 * 0.7 ** i)
    return room(x, 0.8, 3400, 0.36, seed + 9)[:len(x)]


def kdoor100(secs=1.0):
    """A knock on our own front door, from outside. Hit .03."""
    return _door100(secs, 23515)


def kdoorb100(secs=1.0):
    return _door100(secs, 23530, 0.95)


def flap100(secs=1.1):
    """The flap of the letterbox goes up by itself. From .04, up at .40."""
    r = np.random.default_rng(23545)
    x = np.zeros(int(SR * secs))
    put(x, _hinge(r, 0.36, 620, 880, 0.7), 0.04, 0.55)
    put(x, modes([(1240, 1.0, 20), (2720, 0.6, 30), (3980, 0.3, 44)], 0.3, 0.5, 0.4, 23546), 0.40, 0.35)
    return room(x, 0.7, 4600, 0.30, 23547)[:len(x)]


def flapd100(secs=0.9):
    """And down. Hit .04."""
    x = np.zeros(int(SR * secs))
    for a, g in ((0.04, 1.0), (0.115, 0.45), (0.165, 0.2)):
        put(x, modes([(1090, 1.0, 18), (2480, 0.7, 28), (3870, 0.35, 42), (410, 0.4, 40)], 0.35, g, 0.5, int(23550 + 100 * a)), a)
    return room(x, 0.7, 4600, 0.34, 23552)[:len(x)]


def drips100(secs=7.0):
    """What they bring back is always wet: drops on wood and stone. Loops."""
    def one_(r):
        x = np.zeros(int(SR * secs))
        for a in np.arange(0.05, secs - 0.4, 0.27):
            put(x, _drop(int(r.integers(1 << 30)), r.uniform(600, 1500), 1.0), a + r.uniform(0, 0.16), r.uniform(0.25, 0.8))
            if r.random() < 0.5:
                put(x, _wood(r, 0.3, r.uniform(1.4, 2.2)), a + r.uniform(0, 0.16), 0.12)
        return x
    return loop(wide(one_, (23555, 23556)), 0.5)


def glint100(secs=1.8):
    """So clean that you can hear it. Hit .05."""
    x = np.zeros(int(SR * secs))
    for i, (a, k) in enumerate(((0.05, 91), (0.11, 95), (0.17, 98))):
        put(x, _dish100(k, 1.4, 0.9, 23560 + i), a, 0.5 - 0.08 * i)
    return room(x, 1.0, 9000, 0.40, 23565)[:len(x)]


def _lay100(seed, hz, secs=0.7):
    """One plate is put on another. Hit .03."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * secs))
    put(x, _chip100(r, 1.0, hz), 0.03), put(x, _chip100(r, 0.45, hz * 1.04), 0.062), put(x, modes([(310, 1.0, 34), (520, 0.6, 44)], 0.3, 0.6, 0.2, seed + 1), 0.03, 0.7)
    return room(x, 0.7, 6200, 0.24, seed + 2)[:len(x)]


def laya100(secs=0.7):
    return _lay100(23570, 1.0, secs)


def layb100(secs=0.7):
    return _lay100(23575, 1.09, secs)


def layc100(secs=0.7):
    return _lay100(23580, 0.93, secs)


def push100(secs=1.3):
    """The wrong plate goes in between the right ones: china grinds on china, then sits. From .04, home at .58."""
    r = np.random.default_rng(23585)
    n = int(SR * 0.54)
    v = np.arange(n) / n
    x = np.zeros(int(SR * secs))
    g = band(r.normal(size=n), 1300, 5200) * (0.35 + 0.65 * np.abs(np.sin(2 * PI * 13 * v))) * np.sin(PI * np.clip(v, 0, 1)) ** 0.6
    put(x, np.nan_to_num(g), 0.04, 0.9)
    for i in range(5):
        put(x, _chip100(r, 0.4, 1.1), 0.08 + 0.10 * i, 0.22)
    put(x, _chip100(r, 1.0, 0.80), 0.58, 0.9), put(x, _chip100(r, 0.5, 0.84), 0.63, 0.5)
    return room(x, 0.7, 6000, 0.26, 23586)[:len(x)]


def crash100(secs=3.0):
    """Number forty. Hit .05."""
    def one_(r):
        x = np.zeros(int(SR * secs))
        put(x, modes([(240, 1.0, 26), (690, 0.8, 32), (1480, 0.9, 30), (2320, 0.8, 34), (3650, 0.6, 42)], 0.5, 1.0, 0.7, int(r.integers(1 << 30))), 0.05, 1.0)
        n = int(SR * 0.30)
        put(x, band(r.normal(size=n), 900, 9000) * np.exp(-np.arange(n) / SR / 0.050), 0.05, 2.6)
        for _ in range(58):
            a = 0.06 + r.exponential(0.20)
            put(x, _chip100(r, 1.0, r.uniform(0.9, 2.1), 0.4), min(a, secs - 0.5), 0.55 * np.exp(-a * 1.7) * r.uniform(0.3, 1.0))
        a, d = 0.72, 0.13                                       # the last piece takes its time
        for _ in range(11):
            put(x, _chip100(r, 0.6, 0.86, 0.4), a, 0.34 * d / 0.13)
            a, d = a + d, d * 0.80
        return x
    y = wide(one_, (23590, 23591))
    q = room(y.mean(1), 1.0, 5600, 0.40, 23592)[:len(y)]
    return 0.75 * y + 0.5 * q


def ring100(secs=4.6):
    """A spoon touches my brother. Hit .04. He is thin, and he is hollow, and he is very well made."""
    x = np.zeros(int(SR * secs))
    t = np.arange(len(x) - int(0.04 * SR)) / SR
    y = np.zeros(len(t))
    for f, g, d in ((1046.5, 1.0, 0.85), (1050.3, 0.55, 0.95), (2428, 0.42, 1.7), (4427, 0.22, 3.2), (6900, 0.10, 6.0), (523.4, 0.20, 1.4)):
        y += g * np.sin(2 * PI * f * t) * np.exp(-t * d)
    y *= np.minimum(1, t / 0.0012) * np.clip((t[-1] - t) / 0.4, 0, 1)
    r = np.random.default_rng(23600)
    put(x, y, 0.04, 0.6), put(x, _chip100(r, 0.7, 1.4), 0.04, 0.5)
    return room(x, 1.6, 8000, 0.36, 23601)[:len(x)]


def _toe100(seed, hz, secs=0.8):
    """A china foot on a wooden stair, put down with the greatest care. Hit .03 heel, .10 toes."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * secs))
    put(x, _chip100(r, 0.9, 0.62 * hz), 0.03, 0.9), put(x, _wood(r, 0.7, 0.95), 0.03, 0.5)
    put(x, _chip100(r, 0.5, 0.92 * hz), 0.10, 0.6)
    return room(x, 0.8, 4600, 0.34, seed + 3)[:len(x)]


def toea100(secs=0.8):
    return _toe100(23610, 1.0, secs)


def toeb100(secs=0.8):
    return _toe100(23620, 1.10, secs)


def gone100(secs=1.2):
    """And then it isn't there: the air falls into the hole. Hit .10."""
    r = np.random.default_rng(23630)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 1.3 * band(r.normal(size=n), 200, 2600) * np.clip(t / 0.10, 0, 1) ** 3 * (t < 0.10)
    m = n - int(SR * 0.10)
    u = np.arange(m) / SR
    put(x, np.sin(2 * PI * np.cumsum(60 + 190 * np.exp(-u * 26)) / SR) * np.exp(-u * 11), 0.10, 1.0)
    put(x, _dish100(62, 0.9, 0.5, 23631), 0.13, 0.22)
    return room(x, 0.8, 3000, 0.30, 23632)[:n]


def draft100(secs=4.2):
    """No door any more: the evening comes in. Most at 1.1."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.clip(t / 1.1, 0, 1) ** 1.5 * np.exp(-np.clip(t - 1.1, 0, None) / 1.5)

    def one_(r):
        return e * (1.0 * band(r.normal(size=n), 120, 700) + 0.5 * band(r.normal(size=n), 700, 2400) * (0.6 + 0.4 * np.sin(2 * PI * 0.8 * t)) + 0.16 * np.sin(2 * PI * np.cumsum(330 + 60 * np.sin(2 * PI * 0.45 * t)) / SR))
    return wide(one_, (23640, 23641))


def near100(secs=5.0):
    """Somebody stands where the door was. Dishes hum. Full at 1.6."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    e = np.clip(t / 1.6, 0, 1) ** 2 * np.clip((secs - t) / 1.4, 0, 1)
    out = []
    for q in (23645, 23646):
        r = np.random.default_rng(q)
        x = sum(g * np.sin(2 * PI * f * (1 + r.uniform(-0.002, 0.002)) * t + r.uniform(0, 6)) for f, g in ((98, 1.0), (147, 0.5), (233, 0.32), (466, 0.12), (698, 0.06)))
        x += 0.5 * band(r.normal(size=n), 90, 420)
        for _ in range(9):
            put(x, _chip100(r, 0.35, 1.3), r.uniform(0.9, secs - 1.0), 0.16)
        out.append(x * e)
    return np.stack(out, 1)


def _glue100(seed, hz, secs=0.6):
    """A piece finds its place. Hit .03."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * secs))
    put(x, _chip100(r, 1.0, hz), 0.03), put(x, _dish100(int(76 + 5 * hz), 0.5, 0.5, seed + 1), 0.03, 0.5)
    return room(x, 0.6, 6400, 0.24, seed + 2)[:len(x)]


def gluea100(secs=0.6):
    return _glue100(23650, 1.25, secs)


def glueb100(secs=0.6):
    return _glue100(23655, 1.45, secs)


def gluec100(secs=0.6):
    return _glue100(23660, 1.08, secs)


def shove100(secs=1.2):
    """A plate of cake goes away over the table. From .03 to .80."""
    r = np.random.default_rng(23665)
    n = int(SR * 0.78)
    v = np.arange(n) / n
    x = np.zeros(int(SR * secs))
    put(x, (0.9 * band(r.normal(size=n), 300, 1500) + 0.5 * band(r.normal(size=n), 1500, 4200)) * np.abs(np.sin(PI * v)) ** 0.7 * (0.7 + 0.3 * np.sin(2 * PI * 21 * v)), 0.03)
    return room(x, 0.7, 4200, 0.26, 23666)[:len(x)]


def set100(secs=1.5):
    """The kettle stands in its own ring again. Hit .05."""
    r = np.random.default_rng(23670)
    x = np.zeros(int(SR * secs))
    put(x, modes([(184, 1.0, 7), (402, 0.8, 9), (733, 0.5, 13), (1290, 0.3, 20)], 1.2, 0.8, 0.3, 23671), 0.05)
    n = int(SR * 0.25)
    put(x, band(r.normal(size=n), 200, 2400) * np.exp(-np.arange(n) / SR / 0.05), 0.05, 1.4)
    return room(x, 0.9, 3200, 0.30, 23672)[:len(x)]


def up100(secs=8.0):
    """Two of us go up through the grass, and one of us clinks. Steps every .27. Loops."""
    n = int(SR * secs)
    r = np.random.default_rng(23675)
    x = np.zeros(n)
    for i in range(int((secs - 0.6) / 0.27)):
        put(x, _fallen99(r, 0.30, 0.6, 0.5), 0.02 + 0.27 * i, 0.5)
        if i % 2:
            put(x, _chip100(r, 0.35, 0.7), 0.05 + 0.27 * i, 0.30)
    return loop(shaft(x, 0.15, 0.9, 5000, 23676), 0.4)


PLATESET100 = dict(tune100=(tune100, 0.80), low100=(low100, 0.80), wed100=(wed100, 0.75), hill100=(hill100, 0.60), dew100=(dew100, 0.60), knock100=(knock100, 0.88), open100=(open100, 0.80), kdoor100=(kdoor100, 0.88), kdoorb100=(kdoorb100, 0.88),
                   flap100=(flap100, 0.75), flapd100=(flapd100, 0.80), drips100=(drips100, 0.70), glint100=(glint100, 0.70), laya100=(laya100, 0.80), layb100=(layb100, 0.80), layc100=(layc100, 0.80), push100=(push100, 0.80), crash100=(crash100, 0.92),
                   ring100=(ring100, 0.80), toea100=(toea100, 0.80), toeb100=(toeb100, 0.80), gone100=(gone100, 0.85), draft100=(draft100, 0.75), near100=(near100, 0.80), gluea100=(gluea100, 0.75), glueb100=(glueb100, 0.75), gluec100=(gluec100, 0.75),
                   shove100=(shove100, 0.75), set100=(set100, 0.85), up100=(up100, 0.70))


# ---------------------------------------------------------------- EP101: a game nobody remembers
Q101 = 0.24                                                     # an eighth of the arcade tune
# (eighth, length, midi): eight bars of eight; the second half never comes home
TUNE101 = [(0, 1, 76), (1, 1, 79), (2, 1, 83), (3, 1, 79), (4, 2, 81), (6, 1, 79), (7, 1, 76), (8, 1, 74), (9, 1, 76), (10, 1, 79), (11, 1, 76), (12, 3, 74),
           (16, 1, 76), (17, 1, 79), (18, 1, 83), (19, 1, 86), (20, 2, 84), (22, 1, 83), (23, 1, 79), (24, 1, 81), (25, 1, 79), (26, 1, 76), (27, 1, 74), (28, 3, 76),
           (32, 1, 72), (33, 1, 76), (34, 1, 79), (35, 1, 76), (36, 2, 78), (38, 1, 76), (39, 1, 74), (40, 1, 71), (41, 1, 74), (42, 1, 78), (43, 1, 74), (44, 3, 76),
           (48, 1, 72), (49, 1, 76), (50, 1, 79), (51, 1, 84), (52, 2, 83), (54, 1, 79), (55, 1, 78), (56, 1, 76), (57, 1, 75), (58, 1, 78), (59, 1, 81), (60, 3, 83)]
BASS101 = [40, 43, 45, 40, 36, 38, 40, 40, 36, 38, 40, 40, 36, 43, 47, 47]


def _puls101(midi, secs, duty=0.25, force=1.0, bend=0.0, vib=0.0):
    """One voice of an old sound chip: a pulse with a crooked width, without the corners that hurt."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 440 * 2 ** ((midi - 69 + bend * t / max(secs, 0.01) + vib * np.sin(2 * PI * 5.6 * t)) / 12)
    ph = 2 * PI * np.cumsum(f) / SR
    x = np.zeros(n)
    top = float(np.max(f))
    for k in range(1, 26):
        if k * top > 9000:
            break
        x += (2 / (k * PI)) * np.sin(PI * k * duty) * np.cos(k * ph) * np.exp(-0.05 * k)
    return force * x * np.minimum(1, t / 0.003) * np.clip((secs - t) / 0.012, 0, 1)


def _tri101(midi, secs, force=1.0):
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 440 * 2 ** ((midi - 69) / 12)
    x = sum(((-1) ** i) * np.sin(2 * PI * (2 * i + 1) * f * t) / (2 * i + 1) ** 2 for i in range(7))
    return force * x * np.minimum(1, t / 0.004) * np.clip((secs - t) / 0.02, 0, 1)


def _hat101(r, secs=0.05, lo=5200):
    n = int(SR * secs)
    return band(r.normal(size=n), lo, 11000) * np.exp(-np.arange(n) / SR * 90)


def tune101(secs=15.8):
    """Eight bars of 1.92 s from 0.02: what an arcade hums to itself."""
    n = int(SR * secs)
    x, z, r = np.zeros(n + 3 * SR), np.zeros(n + 3 * SR), np.random.default_rng(23700)
    for i, (a, d, k) in enumerate(TUNE101):
        e = _puls101(k, d * Q101 * 0.86, 0.25, 0.8, 0.0, 0.10 if d > 1 else 0.0)
        e = e * np.exp(-np.arange(len(e)) / SR * 2.6)
        put(x, e, 0.02 + a * Q101, 0.40), put(x, e * 0.7, 0.02 + a * Q101 + 0.36, 0.17)
    for i, k in enumerate(BASS101):
        for j in range(4):
            put(z, _tri101(k + (12 if j == 2 else 0), Q101 * 0.80, 0.9), 0.02 + (4 * i + j) * Q101, 0.42)
        for j, c in enumerate((0, 7, 12, 7)):
            put(x, _puls101(k + 24 + c, Q101 * 0.5, 0.12, 0.5), 0.02 + (4 * i + j) * Q101, 0.13)
        put(z, _hat101(r), 0.02 + (4 * i + 2) * Q101, 0.22), put(z, _hat101(r, 0.03), 0.02 + (4 * i + 3) * Q101, 0.10)
        put(z, _tri101(31, 0.09, 1.0) * np.exp(-np.arange(int(SR * 0.09)) / SR * 30), 0.02 + 4 * i * Q101, 0.5)
    return room(band(x[:n], 160, 8200) + z[:n], 0.9, 5200, 0.20, 23720)[:n]


def low101(secs=15.8):
    """The same chip, late at night: four bars of 3.84 s, and it thinks before every note."""
    n = int(SR * secs)
    x, z = np.zeros(n + 5 * SR), np.zeros(n + 5 * SR)
    for i, (a, k, g, b) in enumerate(((0.0, 64, 0.7, 0), (0.96, 67, 0.6, 0), (1.92, 71, 0.7, -0.3), (3.84, 60, 0.7, 0), (4.80, 63, 0.6, 0), (5.76, 70, 0.7, -0.3), (7.68, 57, 0.7, 0), (8.64, 60, 0.6, 0), (9.60, 66, 0.7, -0.3), (11.52, 59, 0.7, 0), (12.48, 63, 0.6, 0), (13.44, 65, 0.8, -1.0))):
        e = _puls101(k, 1.5, 0.25, g, b, 0.05)
        e = e * np.exp(-np.arange(len(e)) / SR * 1.7)
        put(x, e, 0.02 + a, 0.34), put(x, _puls101(k + 0.12, 1.5, 0.12, g * 0.6, b) * np.exp(-np.arange(int(SR * 1.5)) / SR * 1.9), 0.06 + a, 0.24)
    for i, k in enumerate((28, 24, 33, 23)):
        t = np.arange(int(SR * 3.9)) / SR
        e = sum(np.sin(2 * PI * 440 * 2 ** ((k + 12 - 69) / 12) * m_ * t + m_) / m_ ** 1.5 for m_ in (1, 1.003, 2, 3, 4)) * np.minimum(1, t / 0.5) * np.clip((3.9 - t) / 0.7, 0, 1)
        put(z, e * (1 + 0.16 * np.sin(2 * PI * 2.1 * t)), 3.84 * i, 0.26)
    return room(band(x[:n], 120, 4200) + z[:n], 1.8, 3000, 0.42, 23740)[:n]


def room101(secs=13.0):
    """The arcade when nobody listens: eight games that play their own little loops behind glass, a fan, a fridge. Loops."""
    n = int(SR * secs)

    def far(q):
        r = np.random.default_rng(23750)                        # the same games in both ears, not equally loud
        s = np.zeros(n)
        for g in range(8):
            base, step, on = int(r.integers(58, 76)), r.uniform(0.11, 0.24), r.uniform(0, 3)
            pan, scale = r.uniform(0.3, 1.0) if (g + q) % 2 else r.uniform(0.15, 0.5), (0, 3, 5, 7, 10, 12, 15)
            a = on
            while a < secs - 0.5:
                for _ in range(int(r.integers(4, 11))):
                    if a > secs - 0.4:
                        break
                    k = base + scale[int(r.integers(7))]
                    e = _puls101(k, step * 0.8, (0.5, 0.25, 0.12)[g % 3], 0.5, float(r.choice([0, 0, 0, -5, 7])))
                    put(s, e, a, 0.16 * pan)
                    a += step
                a += r.uniform(0.6, 2.6)
        return s
    r2 = [np.random.default_rng(23770 + q) for q in (0, 1)]
    t = np.arange(n) / SR
    y = np.stack([band(far(q), 260, 2600) * 0.55 + 0.05 * band(r2[q].normal(size=n), 120, 900) + 0.030 * np.sin(2 * PI * 119.6 * t + q) + 0.016 * np.sin(2 * PI * 239.2 * t) for q in (0, 1)], 1)
    w = inside(y.mean(1), 1.0, 2600, 0.5, 23780)[:n]
    return loop(0.7 * y + 0.45 * w, 1.0)


def hum101(secs=11.0):
    """The game: a transformer, a tube, and something that breathes very slowly. Loops."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    br = 0.75 + 0.25 * np.sin(2 * PI * 0.35 * t)
    x = 0.34 * np.sin(2 * PI * 60 * t) + 0.26 * np.sin(2 * PI * 120 * t + 1) + 0.14 * np.sin(2 * PI * 180 * t) + 0.09 * np.sin(2 * PI * 360 * t)
    sh = sum(np.sin(2 * PI * f * t + i) * (0.5 + 0.5 * np.sin(2 * PI * w * t + 2 * i)) for i, (f, w) in enumerate(((1319, 0.13), (1976, 0.21), (2637, 0.17), (988, 0.10))))
    L = [x * br + 0.045 * sh * br + 0.05 * band(np.random.default_rng(23790 + q).normal(size=n), 300, 1600) for q in (0, 1)]
    return loop(np.stack(L, 1), 1.0)


def day101(secs=9.0):
    """Eight in the morning: a glass front, sparrows on the pavement, a bus that does not stop. Loops."""
    n = int(SR * secs)

    def ear(r):
        t = np.arange(n) / SR
        bus = band(r.normal(size=n), 70, 420) * np.exp(-((t - 4.6) / 1.5) ** 2)
        return 0.05 * band(r.normal(size=n), 150, 1100) + 0.20 * bus + 0.20 * band(_sparrows(np.random.default_rng(23801), n, 15, 0.9), 1500, 7500)
    return loop(wide(ear, (23800, 23802)), 1.0)


def slide101(secs=1.1):
    """A coin looks for its slot along smooth plastic."""
    n = int(SR * secs)
    r = np.random.default_rng(23810)
    t = np.arange(n) / SR
    v = np.interp(t, (0, 0.06, 0.50, 0.64, 0.72, 0.98, secs), (0, 0.8, 1.0, 0.05, 0.6, 0.7, 0.0))
    x = band(r.normal(size=n), 2400, 7600) * v * (0.7 + 0.3 * np.sin(2 * PI * 47 * t)) * 0.5
    x += 0.35 * band(r.normal(size=n), 500, 1400) * v
    for a in (0.62,):
        put(x, _coin(r, 0.5, 2.6)[: int(SR * 0.2)], a, 0.5)
    return inside(x, 0.6, 3600, 0.25, 23811)[:n]


def tick101(secs=0.5):
    """Coin against panel: tock. There is nothing behind it that wants it."""
    n = int(SR * secs)
    r = np.random.default_rng(23820)
    x = np.zeros(n)
    put(x, _coin(r, 0.8, 3.0), 0.02, 0.55), put(x, _wood(r, 1.0, 0.72, 0.3), 0.021, 0.8), put(x, _thud(r, 0.6, 0.3), 0.021, 0.5)
    return inside(x, 0.7, 2600, 0.35, 23821)[:n]


def lay101(secs=1.5):
    """A coin is put down on plastic, flat, by somebody tidy."""
    n = int(SR * secs)
    r = np.random.default_rng(23830)
    x = np.zeros(n)
    put(x, _coin(r, 0.9, 1.4), 0.03, 0.8), put(x, _wood(r, 0.6, 1.2, 0.2), 0.03, 0.5)
    a, d = 0.12, 0.075
    for i in range(9):
        put(x, _coin(r, 0.42 * 0.80 ** i, 3.0), a, 0.6)
        a += d
        d *= 0.80
    return inside(x, 0.7, 4200, 0.30, 23831)[:n]


def tap101(secs=0.6):
    """Two fingers on the shoulder of a jumper."""
    n = int(SR * secs)
    r = np.random.default_rng(23840)
    x = np.zeros(n)
    for a in (0.03, 0.35):
        put(x, _thud(r, 0.9, 0.25), a, 0.8), put(x, band(r.normal(size=int(SR * 0.09)), 300, 1900) * np.exp(-np.arange(int(SR * 0.09)) / SR * 55), a, 1.6)
    return inside(x, 0.6, 2400, 0.25, 23841)[:n]


def _step101(r, force=1.0, hard=0.0):
    """A sole on thin carpet over concrete; hard: how much heel."""
    n = int(SR * 0.34)
    t = np.arange(n) / SR
    x = _thud(r, 0.8 * force, 0.34)[:n] + 3.2 * force * band(r.normal(size=n), 180, 1100) * np.exp(-t * 34) + 1.3 * force * band(r.normal(size=n), 1200, 4200) * np.exp(-t * 60)
    if hard:
        put(x, _wood(r, force, 0.82, 0.3), 0.0, hard)
    return x


def _feet101(secs, every, force, hard, seed, first=0.03):
    n = int(SR * secs)
    r = np.random.default_rng(seed)
    x = np.zeros(n + SR)
    a, i = first, 0
    while a < secs - 0.35:
        put(x, _step101(r, force * (1.0 if i % 2 else 0.86), hard), a, 1.0)
        a += every * r.uniform(0.985, 1.015)
        i += 1
    return inside(x[:n], 0.8, 2800, 0.35, seed + 1)[:n]


def walk101(secs=6.0):
    """Me, on the carpet of the arcade: 0.65 s a step, from 0.03."""
    return _feet101(secs, 0.65, 0.9, 0.0, 23850)


def man101(secs=5.0):
    """A man in good shoes: 0.54 s a step, from 0.03, and a bunch of keys."""
    n = int(SR * secs)
    y = _feet101(secs, 0.54, 1.0, 0.55, 23860)
    r = np.random.default_rng(23862)
    x = np.zeros(n)
    a = 0.10
    while a < secs - 0.4:
        for _ in range(3):
            put(x, _clink(r, 0.20)[: int(SR * 0.10)], a + r.uniform(0, 0.09), 0.5)
        a += 0.54
    return y + 0.6 * inside(x, 0.6, 5200, 0.3, 23863)[:n]


def back101(secs=2.6):
    """A key, a panel, a hinge; from inside a warm wind of fans. The latch at 0.06, open at 0.8."""
    n = int(SR * secs)
    r = np.random.default_rng(23870)
    x = np.zeros(n)
    put(x, _iron(r, 0.7, 0.3, 1.5), 0.06, 0.6), put(x, _wood(r, 0.8, 0.8, 0.3), 0.10, 0.6), put(x, _hinge(r, 0.75, 330, 460, 0.6), 0.16, 0.34)
    t = np.arange(n) / SR
    v = np.interp(t, (0, 0.3, 0.9, 2.1, secs), (0, 0, 1, 0.8, 0))
    x += v * (0.30 * band(r.normal(size=n), 160, 900) + 0.10 * np.sin(2 * PI * 233 * t) + 0.06 * np.sin(2 * PI * 466.8 * t) + 0.03 * np.sin(2 * PI * 1319 * t))
    return inside(x, 0.8, 3200, 0.30, 23871)[:n]


def pen101(secs=3.2):
    """A pencil that writes, dots an i, underlines."""
    n = int(SR * secs)
    r = np.random.default_rng(23880)
    x, a = np.zeros(n), 0.05
    while a < secs - 0.4:
        d = r.uniform(0.06, 0.20)
        k = int(SR * d)
        u = np.arange(k) / k
        put(x, band(r.normal(size=k), 1500, 6400) * np.sin(PI * u) ** 0.6 * (0.7 + 0.3 * np.sin(2 * PI * r.uniform(20, 40) * u * d)), a, r.uniform(0.5, 1.0))
        a += d + r.uniform(0.02, 0.10)
    put(x, band(r.normal(size=int(SR * 0.03)), 900, 4200) * np.exp(-np.arange(int(SR * 0.03)) / SR * 160), secs - 0.32, 2.4)
    return inside(x, 0.5, 5200, 0.18, 23881)[:n]


def _chime101(notes, secs, duty=0.25, seed=1, dry=0.30, sag=0.0):
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for a, d, k, g in notes:
        e = _puls101(k, d, duty, g, sag)
        put(x, e * np.exp(-np.arange(len(e)) / SR * 2.0), a, 0.6), put(x, _tri101(k - 12, d, g), a, 0.25)
    return room(band(x[:n], 140, 7600), 0.9, 4600, dry, seed)[:n]


def press101(secs=1.0):
    """The word PRESS comes on."""
    return _chime101(((0.02, 0.10, 71, 0.8), (0.12, 0.45, 76, 1.0)), secs, 0.25, 23890)


def start101(secs=1.4):
    """The word START comes on."""
    return _chime101(((0.02, 0.10, 76, 0.8), (0.12, 0.10, 79, 0.9), (0.22, 0.85, 83, 1.0)), secs, 0.25, 23891)


def good101(secs=1.4):
    """Well done. It is not said kindly."""
    return _chime101(((0.02, 0.09, 72, 0.8), (0.11, 0.09, 76, 0.8), (0.20, 0.09, 79, 0.9), (0.29, 0.75, 84, 1.0)), secs, 0.12, 23892)


def level101(secs=1.8):
    """The next level: everything a step higher."""
    return _chime101(tuple((0.02 + 0.075 * i, 0.075, k, 0.8) for i, k in enumerate((64, 67, 71, 76, 79, 83))) + ((0.47, 1.0, 88, 1.0), (0.47, 1.0, 76, 0.6)), secs, 0.25, 23893)


def over101(secs=2.0):
    """Game over: four steps down, and the last one gives way."""
    return _chime101(((0.02, 0.18, 76, 0.9), (0.22, 0.18, 72, 0.9), (0.42, 0.18, 69, 0.9), (0.62, 1.1, 64, 1.0)), secs, 0.5, 23894, 0.30, -1.0)


def nice101(secs=2.0):
    """Nice try: it laughs at you with two notes."""
    return _chime101(((0.02, 0.14, 79, 0.9), (0.18, 0.14, 75, 0.9), (0.34, 0.14, 79, 0.9), (0.50, 0.14, 75, 0.9), (0.68, 1.0, 63, 1.0)), secs, 0.12, 23895, 0.30, -0.6)


def high101(secs=2.6):
    """A place on the list."""
    return _chime101(((0.02, 0.12, 71, 0.9), (0.14, 0.12, 71, 0.8), (0.26, 0.12, 71, 0.8), (0.38, 0.34, 76, 1.0), (0.74, 0.12, 74, 0.8), (0.86, 1.3, 79, 1.0), (0.86, 1.3, 71, 0.6), (0.86, 1.3, 64, 0.6)), secs, 0.25, 23896)


def button101(secs=0.6):
    """A big round button goes down at 0.03 and comes up at 0.36."""
    n = int(SR * secs)
    r = np.random.default_rng(23900)
    x = np.zeros(n)
    put(x, _wood(r, 1.0, 1.1, 0.25), 0.03, 1.0), put(x, _clink(r, 0.4)[: int(SR * 0.05)], 0.034, 0.5), put(x, _thud(r, 0.9, 0.25), 0.03, 0.7), put(x, _wood(r, 0.6, 1.5, 0.2), 0.36, 0.7)
    return inside(x, 0.6, 3400, 0.25, 23901)[:n]


def night101(secs=1.6):
    """The night goes by in one breath: a sweep that ends in daylight (at 1.3)."""
    n = int(SR * secs)
    r = np.random.default_rng(23910)
    t = np.arange(n) / SR
    v = np.clip(t / 1.3, 0, 1) ** 2.4 * np.clip((1.36 - t) / 0.05, 0, 1)
    x = band(r.normal(size=n), 260, 5200) * v * 0.8 + 0.4 * np.sin(2 * PI * np.cumsum(90 + 520 * np.clip(t / 1.3, 0, 1) ** 2) / SR) * v
    return inside(x, 0.7, 4200, 0.25, 23911)[:n]


def pix101(secs=3.0):
    """The kid on the screen walks: two blips, 5.5 a second, from 0.02."""
    n = int(SR * secs)
    x = np.zeros(n)
    for i in range(int(secs * 5.5) - 1):
        put(x, _puls101(45 if i % 2 else 50, 0.045, 0.5, 0.8), 0.02 + i / 5.5, 0.6)
    return inside(x, 0.6, 3000, 0.20, 23920)[:n]


def halt101(secs=0.7):
    """The kid on the screen stops, or lifts a hand: one blip."""
    return _chime101(((0.02, 0.05, 64, 0.8), (0.08, 0.14, 71, 1.0)), secs, 0.5, 23921, 0.22)


def cloth101(secs=0.7):
    """A sleeve that goes up."""
    n = int(SR * secs)
    r = np.random.default_rng(23930)
    u = np.arange(n) / n
    x = band(r.normal(size=n), 350, 3000) * np.sin(PI * u) ** 1.6 * (0.7 + 0.3 * np.sin(2 * PI * 9 * u))
    return inside(x, 0.5, 3000, 0.15, 23931)[:n]


def up101(secs=3.6):
    """They look up, and so does the sound: every game in the room slides to one note (at 2.2)."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    r = np.random.default_rng(23940)
    for i in range(9):
        k0, k1 = r.uniform(50, 86), (64, 76, 88, 52)[i % 4]
        k = k1 + (k0 - k1) * (1 - np.clip(t / 2.2, 0, 1)) ** 1.6
        f = 440 * 2 ** ((k - 69) / 12)
        ph = 2 * PI * np.cumsum(f) / SR
        x += (np.sin(ph) + 0.33 * np.sin(3 * ph) + 0.15 * np.sin(5 * ph)) * r.uniform(0.5, 1.0)
    x = band(x, 120, 4200) * np.interp(t, (0, 1.9, 2.4, secs), (0.10, 0.75, 1.0, 0.0))
    return room(x, 1.4, 3600, 0.35, 23941)[:n]


def pull101(secs=4.0):
    """A cable over the edge of a box, hand over hand: a pull every 0.645 s from 0.05."""
    n = int(SR * secs)
    r = np.random.default_rng(23950)
    x, a = np.zeros(n), 0.05
    while a < secs - 0.5:
        k = int(SR * 0.40)
        u = np.arange(k) / k
        put(x, (band(r.normal(size=k), 500, 2600) * 1.2 + 0.7 * band(r.normal(size=k), 120, 420)) * np.sin(PI * u) ** 0.8 * (0.75 + 0.25 * np.sin(2 * PI * 26 * u)), a, 0.8)
        put(x, _thud(r, 0.5, 0.25), a + 0.38, 0.6)
        a += 0.645
    return inside(x, 0.6, 3000, 0.25, 23951)[:n]


def plug101(secs=1.0):
    """The end of the cable: a plug knocks against the floor, twice, light as a toy."""
    n = int(SR * secs)
    r = np.random.default_rng(23960)
    x = np.zeros(n)
    for a, g in ((0.03, 1.0), (0.20, 0.55), (0.30, 0.30)):
        put(x, _wood(r, g, 1.7, 0.2), a, 0.8), put(x, _clink(r, 0.35 * g)[: int(SR * 0.08)], a + 0.002, 0.6)
    return inside(x, 0.7, 3600, 0.30, 23961)[:n]


def see101(secs=3.2):
    """It turns round, and it sees you. Most at 1.3."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(23970)
    v = np.where(t < 1.3, np.clip(t / 1.3, 0, 1) ** 3, np.exp(-(t - 1.3) * 1.9))
    x = sum(g * np.sin(2 * PI * f * t + i) for i, (f, g) in enumerate(((82.4, 1.0), (87.3, 0.7), (164.8, 0.5), (311.1, 0.35), (659.3, 0.18), (698.5, 0.14)))) * v
    x += 0.5 * band(r.normal(size=n), 900, 5200) * np.where(t < 1.3, np.clip(t / 1.3, 0, 1) ** 5, 0)
    put(x, _thud(r, 1.6, 0.5), 1.3, 1.6)
    return room(x, 1.8, 2800, 0.40, 23971)[:n]


def rew101(secs=2.6):
    """The tune of the arcade, but the tape runs the other way."""
    n = int(SR * secs)
    y = tune101(15.8)[int(SR * 2.0): int(SR * 2.0) + int(1.5 * n)][::-1]
    i = np.arange(n) * 1.5
    i = np.clip(i + 160 * np.sin(2 * PI * 2.3 * np.arange(n) / SR), 0, len(y) - 2)
    out = np.stack([np.interp(i, np.arange(len(y)), y[:, c]) for c in (0, 1)], 1)
    u = np.arange(n) / SR
    return out * (np.minimum(1, u / 0.10) * np.clip((secs - u) / 0.25, 0, 1))[:, None]


def palm101(secs=0.8):
    """A small hand against the other side of the glass."""
    n = int(SR * secs)
    r = np.random.default_rng(23980)
    x = np.zeros(n)
    put(x, modes([(142, 1.0, 16), (318, 0.6, 22), (905, 0.22, 40), (2210, 0.10, 60)], 0.6, 1.0, 0.2, 23981), 0.03, 1.0)
    put(x, band(r.normal(size=int(SR * 0.10)), 700, 3200) * np.exp(-np.arange(int(SR * 0.10)) / SR * 50), 0.03, 0.9)
    return inside(x, 0.6, 2600, 0.25, 23982)[:n]


def off101(secs=2.4):
    """Everything that was somebody goes to one point in the middle, and out."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 70 + 1500 * np.exp(-t * 2.6)
    x = np.sin(2 * PI * np.cumsum(f) / SR) * np.exp(-t * 1.1) * np.minimum(1, t / 0.02)
    x += 0.4 * np.sin(2 * PI * np.cumsum(1.498 * f) / SR) * np.exp(-t * 1.6)
    x += 0.25 * band(np.random.default_rng(23990).normal(size=n), 600, 4200) * np.exp(-t * 3.4)
    return room(x, 1.2, 3600, 0.30, 23991)[:n]


GAMESET101 = dict(tune101=(tune101, 0.80), low101=(low101, 0.80), room101=(room101, 0.60), hum101=(hum101, 0.60), day101=(day101, 0.60), slide101=(slide101, 0.75), tick101=(tick101, 0.85), lay101=(lay101, 0.80), tap101=(tap101, 0.80),
                  walk101=(walk101, 0.80), man101=(man101, 0.80), back101=(back101, 0.80), pen101=(pen101, 0.75), press101=(press101, 0.80), start101=(start101, 0.80), good101=(good101, 0.80), level101=(level101, 0.80), over101=(over101, 0.80),
                  nice101=(nice101, 0.80), high101=(high101, 0.80), button101=(button101, 0.88), night101=(night101, 0.80), pix101=(pix101, 0.75), halt101=(halt101, 0.80), cloth101=(cloth101, 0.70), up101=(up101, 0.80), pull101=(pull101, 0.80),
                  plug101=(plug101, 0.85), see101=(see101, 0.88), rew101=(rew101, 0.80), palm101=(palm101, 0.88), off101=(off101, 0.80))


# ---------------------------------------------------------------- EP102: the umbrella over my bed
Q102 = 0.30                                                     # an eighth of the lullaby (6/8)
# (eighth, length, midi): eight bars of six; the seventh leans the wrong way, and the eighth never lies down
TUNE102 = [(0, 2, 78), (2, 1, 79), (3, 3, 81), (6, 2, 83), (8, 1, 81), (9, 3, 78), (12, 2, 76), (14, 1, 78), (15, 2, 79), (17, 1, 76), (18, 5, 78),
           (24, 2, 78), (26, 1, 79), (27, 3, 81), (30, 2, 83), (32, 1, 85), (33, 3, 86), (36, 2, 84), (38, 1, 81), (39, 2, 79), (41, 1, 76), (42, 5, 80)]
BASS102 = [(50, 57, 62), (55, 59, 62), (45, 55, 61), (50, 57, 66), (50, 57, 62), (55, 59, 62), (48, 55, 60), (45, 56, 61)]


def _cel102(midi, secs=2.4, force=1.0, soft=0.0):
    """A celesta: a felt hammer, a small steel bar, a wooden box under it."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 440 * 2 ** ((midi - 69) / 12)
    d = 1.9 * (f / 520) ** 0.35
    x = np.sin(2 * PI * f * t) * np.exp(-t * d) + 0.30 * (1 - 0.6 * soft) * np.sin(2 * PI * 2.0 * f * t + 0.4) * np.exp(-t * d * 2.2)
    x += 0.16 * (1 - soft) * np.sin(2 * PI * min(4.02 * f, 9000) * t) * np.exp(-t * 9) + 0.05 * (1 - soft) * np.sin(2 * PI * min(6.7 * f, 9800) * t) * np.exp(-t * 26)
    r = np.random.default_rng(24000 + int(midi))
    x[:int(0.03 * SR)] += 0.35 * band(r.normal(size=n), 180, 900)[:int(0.03 * SR)] * np.exp(-t[:int(0.03 * SR)] * 180)
    return force * x * np.minimum(1, t / 0.0025) * np.clip((secs - t) / 0.08, 0, 1)


def _pip102(midi, secs, force=1.0, seed=0, vib=0.10):
    """One pipe of a barrel organ: it chirps when it speaks, and the bellows shake it."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(24100 + seed + int(midi))
    f = 440 * 2 ** ((midi - 69 + vib * np.sin(2 * PI * 5.2 * t + seed) - 0.5 * np.exp(-t * 70)) / 12)
    ph = 2 * PI * np.cumsum(f) / SR
    x = np.sin(ph) + 0.34 * np.sin(3 * ph) + 0.12 * np.sin(2 * ph) + 0.11 * np.sin(5 * ph)
    x += 0.10 * band(r.normal(size=n), 900, 4200) * (0.4 + 2.2 * np.exp(-t * 40))
    return force * x * np.minimum(1, t / 0.014) * np.clip((secs - t) / 0.03, 0, 1) * (1 + 0.10 * np.sin(2 * PI * 5.2 * t))


def tune102(secs=14.8):
    """Eight bars of 1.8 s from 0.02."""
    n = int(SR * secs)
    x = np.zeros(n + 4 * SR)
    for i, (a, d, k) in enumerate(TUNE102):
        put(x, _cel102(k, 2.6, 0.85 + 0.15 * (a % 6 == 0)), 0.02 + a * Q102, 0.62)
    for i, ch in enumerate(BASS102):
        for j, k in enumerate((ch[0], ch[1], ch[2], ch[1])):
            put(x, _cel102(k, 2.4, 0.7, 0.7), 0.02 + (6 * i + (0, 2, 3, 5)[j]) * Q102, 0.36 if j == 0 else 0.20)
    return room(band(x, 90, 9000)[:n], 1.6, 4600, 0.30, 24020)[:n]


def day102(secs=10.2):
    """The same tune on a barrel organ, eighths of 0.20: eight bars of 1.2 s from 0.02. The best day there is."""
    n = int(SR * secs)
    q = 0.20
    x, z = np.zeros(n + 3 * SR), np.zeros(n + 3 * SR)
    for i, (a, d, k) in enumerate(TUNE102):
        put(x, _pip102(k, d * q * 0.88, 0.9, i), 0.02 + a * q, 0.42), put(x, _pip102(k + 12, d * q * 0.80, 0.4, i + 7), 0.02 + a * q, 0.22)
        if d >= 2:
            put(x, _pip102(k - 3 if k not in (80, 84) else k - 4, d * q * 0.80, 0.5, i + 13), 0.02 + a * q, 0.24)
    for i, ch in enumerate(BASS102):
        for h in (0, 3):
            put(z, _pip102(ch[0] - (0 if h == 0 else 5) + (12 if ch[0] < 46 else 0), q * 0.9, 1.0, i, 0.04), 0.02 + (6 * i + h) * q, 0.55)
            for g in (1, 2):
                for c in ch[1:]:
                    put(x, _pip102(c + 12, q * 0.45, 0.5, i + g, 0.05), 0.02 + (6 * i + h + g) * q, 0.17)
        put(z, _wood(np.random.default_rng(24150 + i), 0.6, 1.5, 0.10), 0.02 + (6 * i + 3) * q, 0.18)
    return room(band(x[:n], 180, 7600) + band(z[:n], 70, 3000), 0.8, 5200, 0.18, 24160)[:n]


def low102(secs=15.0):
    """The lullaby from in there: half as fast, minor, every note a little flat. Four bars of 3.6 s from 0.02."""
    n = int(SR * secs)
    x = np.zeros(n + 5 * SR)
    for i, (a, d, k) in enumerate([q for q in TUNE102 if q[0] < 24]):
        k = {78: 77, 83: 82}.get(k, k) - 12
        put(x, _bend(_cel102(k, 4.2, 0.9, 0.55), int(SR * 4.0), 1.0, 0.992), 0.02 + a * 2 * Q102, 0.62)
    for i, ch in enumerate(((38, 45, 53), (43, 50, 58), (33, 43, 49), (38, 45, 51))):
        for j, k in enumerate(ch):
            put(x, _cel102(k + 12, 4.6, 0.8, 0.8), 0.02 + 3.6 * i + 0.60 * j, 0.36)
    return room(band(x, 60, 6200)[:n], 2.6, 3000, 0.46, 24030)[:n]


def attic102(secs=12.0):
    """Under the roof at night: slates breathe, a beam settles, the wind is a long way off."""
    def f(r):
        n = int(SR * (secs + 1))
        x = 0.9 * band(r.normal(size=n), 60, 260) * _gust(r, n, 0.35) + 0.16 * band(r.normal(size=n), 500, 1500) * _gust(r, n, 0.1)
        for a in (2.7, 7.9):
            put(x, _creak(r, 0.35, 210 + 60 * r.random()), a + 0.3 * r.random(), 0.10)
        for a in (5.1, 10.4):
            put(x, _wood(r, 0.4, 0.8), a, 0.16)
        return x
    return loop(wide(f, (24040, 24041)), 1.0)


def noon102(secs=12.0):
    """The best day: a bird that sings the very same thing every two seconds, and a wind that is cloth."""
    n = int(SR * (secs + 1))

    def bird(r_, f0, w):
        t = np.arange(int(SR * w)) / SR
        g = f0 * (1 + 0.22 * np.sin(2 * PI * 9.0 * t) * np.exp(-t * 3))
        return np.sin(2 * PI * np.cumsum(g) / SR) * np.sin(PI * np.clip(t / w, 0, 1)) ** 0.7

    def f(r):
        x = 0.35 * band(r.normal(size=n), 160, 700) * _gust(r, n, 0.45) + 0.05 * band(r.normal(size=n), 2200, 6000) * _gust(r, n, 0.2)
        for i in range(int(secs / 2) + 1):
            for a, h, w in ((0.30, 3300, 0.09), (0.44, 3900, 0.07), (0.55, 3500, 0.16)):
                put(x, bird(r, h, w), 2.0 * i + a, 0.16)
            put(x, bird(r, 2650, 0.12), 2.0 * i + 1.25, 0.07)
        k = np.zeros(n)
        for i in range(int(secs / 3) + 1):
            m = int(SR * 0.7)
            put(k, band(r.normal(size=m), 120, 900) * np.sin(PI * np.arange(m) / m) ** 2, 3.0 * i + 1.7, 0.9)
        return x + k
    return loop(wide(f, (24050, 24051)), 1.0)


def giant102(secs=12.6):
    """Outside the edge: three breaths of somebody who fills the room, 4.2 s each. It is me."""
    def f(r):
        n = int(SR * (secs + 1))
        t = np.arange(n) / SR
        ph = (t / 4.2) % 1.0
        i_, o_ = np.sin(PI * np.clip(ph / 0.42, 0, 1)) ** 1.4, np.sin(PI * np.clip((ph - 0.48) / 0.50, 0, 1)) ** 1.2
        a = r.normal(size=n)
        x = band(a, 90, 420) * i_ * 0.8 + band(a, 60, 260) * o_ * 1.5 + band(r.normal(size=n), 700, 1700) * i_ * 0.14 + band(r.normal(size=n), 420, 1100) * o_ * 0.16
        return x + 0.10 * band(r.normal(size=n), 30, 80)
    return shaft_loop102(wide(f, (24060, 24061)))


def shaft_loop102(x):
    y = np.stack([inside(x[:, 0], 2.4, 900, 0.5, 24062)[:, 0], inside(x[:, 1], 2.4, 900, 0.5, 24063)[:, 1]], 1)
    return loop(y, 1.0)


def _silk102(r, secs, lo=900, hi=6500, force=1.0):
    n = int(SR * secs)
    t = np.arange(n) / n
    g = np.abs(np.interp(np.arange(n), np.linspace(0, n, max(4, int(secs * 46))), r.random(max(4, int(secs * 46)))))
    return force * band(r.normal(size=n), lo, hi) * np.sin(PI * t) ** 0.8 * (0.25 + g)


def pop102(secs=1.7):
    """An umbrella goes up: silk, eight ribs, and the air it pushes. The catch clicks at 0.34."""
    r = np.random.default_rng(24070)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _silk102(r, 0.34, 700, 5200), 0.0, 0.55)
    for i in range(8):
        put(x, _wood(r, 0.5, 1.7, 0.07), 0.05 + 0.030 * i, 0.16)
    m = int(SR * 0.42)
    u = np.arange(m) / SR
    put(x, band(r.normal(size=m), 45, 340) * np.exp(-u * 11) * np.minimum(1, u / 0.010), 0.27, 5.2)
    put(x, np.sin(2 * PI * (78 * u - 50 * u * u)) * np.exp(-u * 12), 0.28, 0.75)
    put(x, _bolt(r, 0.02, 5200), 0.33, 0.55)
    put(x, _silk102(r, 0.8, 300, 1700, 0.8) * np.linspace(1, 0.1, int(SR * 0.8)), 0.36, 0.22)
    return room(x[:n], 0.7, 3600, 0.20, 24071)[:n]


def fold102(secs=2.3):
    """And it comes down over my face: silk sliding, ribs folding, a soft dull end at 1.75."""
    r = np.random.default_rng(24075)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _silk102(r, 1.8, 240, 2600), 0.0, 0.9)
    for i in range(8):
        put(x, _wood(r, 0.4, 1.4, 0.07), 0.25 + 0.17 * i, 0.13)
    m = int(SR * 0.4)
    u = np.arange(m) / SR
    put(x, band(r.normal(size=m), 40, 210) * np.exp(-u * 9) * np.minimum(1, u / 0.02), 1.72, 5.0)
    return room(x[:n], 0.7, 1600, 0.25, 24076)[:n]


def sock102(secs=0.6, seed=24080):
    """A small foot in a sock on a carpeted stair; the wood under it says something."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    m = int(SR * 0.20)
    u = np.arange(m) / SR
    put(x, band(r.normal(size=m), 60, 420) * np.exp(-u * 26) * np.minimum(1, u / 0.008), 0.03, 4.2)
    put(x, band(r.normal(size=m), 1200, 3600) * np.exp(-u * 34), 0.02, 0.20)
    put(x, _creak(r, 0.16, 170 + 90 * r.random()), 0.10, 0.11)
    return room(x[:n], 0.6, 1800, 0.22, seed + 1)[:n]


def sockb102():
    return sock102(0.6, 24084)


def leaf102(secs=0.55, seed=24090):
    """A day is torn off the calendar."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    m = int(SR * 0.13)
    u = np.arange(m) / m
    put(x, band(r.normal(size=m), 1300, 8800) * (0.35 + 0.65 * u) * (0.4 + r.random(m)), 0.01, 1.0)
    put(x, _flap(r, 0.6, 0.25)[:, 0] if _flap(np.random.default_rng(1), 0.6, 0.25).ndim == 2 else _flap(r, 0.6, 0.25), 0.13, 0.35)
    return room(x[:n], 0.6, 5200, 0.10, seed + 1)[:n]


def shard102(secs=1.6):
    """A piece of a blue jug: a fingernail against glazed clay, and what is left of its ring."""
    x = modes([(1480, 0.6, 9), (2230, 0.5, 12), (3710, 0.35, 16), (5350, 0.2, 24), (880, 0.25, 14)], secs, 0.8, 0.10, 24095)
    return room(np.asarray(x), 0.9, 5200, 0.22, 24096)[:int(SR * secs)]


def peas102(secs=1.2):
    """A fork, a plate, three peas; at 0.62 they are gone."""
    r = np.random.default_rng(24100)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, np.asarray(modes([(2100, 0.5, 26), (3350, 0.4, 32), (5200, 0.2, 44)], 0.35, 0.6, 0.2, 24101)), 0.02, 0.55)
    for a, g in ((0.60, 1.0), (0.76, 0.7), (0.92, 0.6)):
        m = int(SR * 0.10)
        u = np.arange(m) / SR
        put(x, band(r.normal(size=m), 160, 1500) * np.exp(-u * 40) * np.minimum(1, u / 0.012), a, 1.7 * g)
    return room(x[:n], 0.6, 4200, 0.12, 24102)[:n]


def dog102(secs=2.6):
    """He gallops up (0 to 0.9) and pants."""
    r = np.random.default_rng(24110)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i in range(4):
        for j, d in enumerate((0, 0.045, 0.14, 0.185)):
            m = int(SR * 0.08)
            u = np.arange(m) / SR
            put(x, band(r.normal(size=m), 90, 900) * np.exp(-u * 60), 0.02 + 0.24 * i + d, 1.3 * (0.6 + 0.12 * i))
    for i in range(9):
        m = int(SR * 0.13)
        u = np.arange(m) / m
        put(x, band(r.normal(size=m), 700 if i % 2 else 1000, 3400) * np.sin(PI * u) ** 0.8, 0.95 + 0.17 * i, 0.42 if i % 2 else 0.30)
    return room(x[:n], 0.6, 5200, 0.08, 24111)[:n]


def yip102(secs=0.7):
    x = _mew89(0.17, 620, 980, 700, 24115, 0.35)
    x = x[:, 0] if np.ndim(x) == 2 else x
    y = np.zeros(int(SR * secs) + SR)
    put(y, x, 0.02, 1.0), put(y, x[:int(0.8 * len(x))], 0.26, 0.7)
    return room(y[:int(SR * secs)], 0.6, 5200, 0.08, 24116)[:int(SR * secs)]


def sign102(secs=2.2):
    """CLOSED, on two little chains, still swinging."""
    r = np.random.default_rng(24120)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i, a in enumerate((0.05, 0.62, 1.22, 1.80)):
        put(x, _creak(r, 0.22, 620 + 80 * (i % 2)), a, 0.22 * 0.75 ** i)
        put(x, _wood(r, 0.5, 1.2, 0.12), a + 0.10, 0.28 * 0.6 ** i)
    return room(x[:n], 0.6, 5200, 0.10, 24121)[:n]


def lines102(secs=4.6):
    """Eight lines in the sky, struck one after the other from 0.02, every 0.22 s; at 1.90 they all meet."""
    n = int(SR * secs)
    x = np.zeros(n + 4 * SR)
    for i, k in enumerate((50, 57, 62, 64, 69, 74, 76, 80)):
        f = 440 * 2 ** ((k - 69) / 12)
        t = np.arange(int(SR * 3.2)) / SR
        w = sum(np.sin(2 * PI * f * j * np.sqrt(1 + 0.0007 * j * j) * t + j) * np.exp(-t * (0.9 + 0.55 * j)) / j ** 1.1 for j in range(1, 8))
        put(x, w * np.minimum(1, t / 0.002), 0.02 + 0.22 * i, 0.26), put(x, w * np.minimum(1, t / 0.002), 1.90, 0.13)
    m = int(SR * 0.5)
    u = np.arange(m) / SR
    put(x, np.sin(2 * PI * 62 * u) * np.exp(-u * 7), 1.90, 0.9)
    return room(x[:n], 2.8, 3800, 0.46, 24130)[:n]


def hook102(secs=4.4):
    """The handle: something as big as a church, made of one tube, hums when you look at it."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(24140)
    x = np.asarray(modes([(55, 1.0, 0.9), (82.6, 0.7, 1.1), (147, 0.5, 1.6), (233, 0.35, 2.2), (371, 0.22, 3.2), (596, 0.12, 5.0)], secs, 1.0, 0.04, 24141))[:n]
    x = x * np.minimum(1, t / 0.05) + 0.9 * band(r.normal(size=n), 40, 160) * np.exp(-t * 1.5) * np.minimum(1, t / 0.06)
    return room(x, 3.0, 1500, 0.50, 24142)[:n]


def glow102(secs=2.4):
    """The picture lights up my face: air, and a chord nobody plays."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(24145)
    e = np.minimum(1, t / 0.35) * np.exp(-np.maximum(0, t - 0.4) * 1.5)
    x = sum(np.sin(2 * PI * 440 * 2 ** ((k - 69) / 12) * t + k) * (1 + 0.3 * np.sin(2 * PI * (0.7 + 0.13 * i) * t)) for i, k in enumerate((74, 78, 81, 86, 90))) * 0.10
    return room((x + 0.10 * band(r.normal(size=n), 2600, 8000)) * e, 1.8, 6800, 0.40, 24146)[:n]


def kitch102(secs=10.0):
    """A kitchen at night: the fridge, and a clock with a small voice."""
    def f(r):
        n = int(SR * (secs + 1))
        t = np.arange(n) / SR
        x = 0.24 * np.sin(2 * PI * 100 * t) + 0.12 * np.sin(2 * PI * 150 * t + 1) + 0.10 * np.sin(2 * PI * 200 * t) + 0.20 * band(r.normal(size=n), 80, 420)
        for i in range(int(secs) + 1):
            put(x, _wood(np.random.default_rng(24151 + i % 2), 0.35, 1.7, 0.06), i + 0.2, 0.30 if i % 2 else 0.24)
        return x
    return loop(wide(f, (24148, 24149)), 1.0)


GAMPSET102 = dict(tune102=(tune102, 0.62), day102=(day102, 0.62), low102=(low102, 0.62), attic102=(attic102, 0.5), noon102=(noon102, 0.5), giant102=(giant102, 0.6), pop102=(pop102, 0.85), fold102=(fold102, 0.75),
                  sock102=(sock102, 0.7), sockb102=(sockb102, 0.7), leaf102=(leaf102, 0.7), shard102=(shard102, 0.6), peas102=(peas102, 0.6), dog102=(dog102, 0.7), yip102=(yip102, 0.6), sign102=(sign102, 0.6),
                  lines102=(lines102, 0.7), hook102=(hook102, 0.8), glow102=(glow102, 0.55), kitch102=(kitch102, 0.45))


# ---------------------------------------------------------------- EP103: the picture in our hall
Q103 = 0.30                                                     # an eighth
# a figure of six notes that never moves while one listens: but every time it comes back, one note is somewhere else
CREEP103 = [(62, 69, 65, 69, 64, 69), (62, 69, 65, 69, 64, 70), (62, 69, 66, 69, 64, 70), (61, 69, 66, 69, 64, 70), (61, 69, 66, 68, 64, 70), (61, 68, 66, 68, 64, 70), (61, 68, 66, 68, 63, 70), (61, 68, 66, 67, 63, 71)]
BASS103 = [38, 38, 38, 37, 37, 37, 36, 35]


def _felt103(midi, secs=2.6, force=1.0, soft=0.4):
    """An old upright with a strip of felt over its strings: the hammer, the wood, not quite in tune."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(24200 + int(midi))
    f = 440 * 2 ** ((midi - 69 + r.uniform(-0.07, 0.07)) / 12)
    x = np.zeros(n)
    for k in range(1, 9):
        fk = f * k * math_sqrt103(1 + 0.00045 * k * k)
        if fk > 7000:
            break
        g = (1.0, 0.62, 0.34, 0.22, 0.12, 0.08, 0.05, 0.03)[k - 1] * (1 - 0.5 * soft) ** (k - 1)
        for d in (-0.35, 0.35):                                 # two strings to a note
            x += 0.5 * g * np.sin(2 * PI * (fk + d) * t + r.uniform(0, 6)) * np.exp(-t * (0.9 + 0.55 * k) * (f / 220) ** 0.30)
    m = int(0.05 * SR)
    x[:m] += 0.75 * band(r.normal(size=n), 90, 520)[:m] * np.exp(-t[:m] * 90)
    x[:m] += 0.05 * band(r.normal(size=n), 1500, 4200)[:m] * np.exp(-t[:m] * 160)
    return force * x * np.minimum(1, t / 0.004) * np.clip((secs - t) / 0.10, 0, 1)


def math_sqrt103(x):
    return float(np.sqrt(x))


def _kazoo103(midi, secs, force=1.0, seed=0, slide=0.0):
    """A kazoo, played by somebody who means it."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(24240 + seed)
    f = 440 * 2 ** ((midi - 69 + 0.22 * np.sin(2 * PI * 6.1 * t + seed) * np.minimum(1, t / 0.12) - 0.9 * np.exp(-t * 45) + slide * t / secs) / 12)
    ph = np.cumsum(f) / SR
    x = np.tanh(2.6 * np.sin(2 * PI * ph) + 0.8 * np.sin(4 * PI * ph + 0.6))
    b = x * (0.55 + 0.45 * np.abs(np.sin(PI * ph)))              # the paper rattles once in every wave
    y = 0.50 * band(b, 300, 900) + 0.85 * band(b, 1100, 2600) + 0.45 * band(b + 0.25 * r.normal(size=n) * np.abs(x), 3000, 6800)
    return force * y * np.minimum(1, t / 0.018) * np.clip((secs - t) / 0.035, 0, 1)


def _scrib103(r, secs, rate=9.0, force=1.0, lo=1500, hi=6500):
    """A pencil on paper: to and fro."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    ph = np.cumsum(rate * (1 + 0.25 * band(r.normal(size=n), 0.5, 4) / 0.02 * 0.02)) / SR
    e = np.abs(np.sin(PI * ph)) ** 0.7 * (0.7 + 0.3 * np.sin(2 * PI * ph * 0.5 + 1))
    x = band(r.normal(size=n), lo, hi) * e + 0.35 * band(r.normal(size=n), 260, 800) * e
    return force * x * np.minimum(1, t / 0.010) * np.clip((secs - t) / 0.03, 0, 1)


def tune103(secs=14.8):
    """Eight bars of 1.8 s from 0.02: one note further each time."""
    n = int(SR * secs)
    x = np.zeros(n + 4 * SR)
    for i, bar in enumerate(CREEP103):
        for j, k in enumerate(bar):
            new = i > 0 and CREEP103[i - 1][j] != k
            put(x, _felt103(k, 2.0, 0.95 if new else 0.72, 0.15 if new else 0.55), 0.02 + (6 * i + j) * Q103 + 0.006 * ((3 * i + j) % 3), 0.50)
        put(x, _felt103(BASS103[i], 3.0, 0.9, 0.5), 0.02 + 6 * i * Q103, 0.62), put(x, _felt103(BASS103[i] + 12, 2.4, 0.6, 0.7), 0.02 + (6 * i + 3) * Q103, 0.30)
    return room(band(x, 40, 7000)[:n], 1.3, 3600, 0.26, 24210)[:n]


def low103(secs=15.0):
    """The same creeping at the bottom of the piano, four bars of 3.6 s, and a string that is only leaned on."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n + 4 * SR)
    for i, bar in enumerate((CREEP103[0], CREEP103[2], CREEP103[4], CREEP103[7])):
        for j, k in enumerate((bar[0], bar[2], bar[4])):
            put(x, _felt103(k - 24, 3.4, 1.0, 0.45), 0.02 + 3.6 * i + 1.2 * j, 0.66)
        put(x, _felt103(BASS103[2 * i] - 0, 3.6, 0.9, 0.3), 0.02 + 3.6 * i, 0.5)
    r = np.random.default_rng(24215)
    f = 440 * 2 ** ((50 - 69 + 0.10 * np.sin(2 * PI * 0.21 * t) + 0.9 * np.clip(t / secs, 0, 1)) / 12)
    ph = 2 * PI * np.cumsum(f) / SR
    s = sum(np.sin(k * ph + k) / k ** 1.4 for k in range(1, 8)) * (0.6 + 0.4 * _gust(r, n, 0.2))
    x = x[:n] + 0.13 * band(s + 0.4 * r.normal(size=n), 120, 2400) * np.minimum(1, t / 1.5)
    return room(x, 1.8, 2600, 0.34, 24216)[:n]


def dog103(secs=6.4):
    """My dog has a march. It is played on a kazoo, and the drum is a pencil."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    b = 0.24
    N = [(0, 1, 69), (1, 0.5, 69), (1.5, 0.5, 71), (2, 1, 73), (3, 1, 74), (4, 1, 78), (5, 0.5, 76), (5.5, 0.5, 74), (6, 2, 73), (8, 1, 71), (9, 0.5, 71), (9.5, 0.5, 73), (10, 1, 74), (11, 1, 76), (12, 1, 81), (13, 0.5, 79), (13.5, 0.5, 78), (14, 1, 76), (15, 1, 75),
         (16, 1, 74), (17, 1, 69), (18, 1, 66), (19, 1, 69), (20, 3, 74)]
    for i, (a, d, k) in enumerate(N):
        put(x, _kazoo103(k, d * b * 0.90, 0.9, i, -1.6 if k == 75 else 0.0), 0.02 + a * b, 0.34)
    for i in range(23):
        r = np.random.default_rng(24260 + i)
        put(x, _scrib103(r, 0.11, 13, 1.0 if i % 2 == 0 else 0.6), 0.02 + i * b, 0.62)
        if i % 2 == 0:
            put(x, _thud(r, 0.8, 0.18), 0.02 + i * b, 0.55), put(x, _felt103((38, 45)[(i // 2) % 2], 0.5, 0.8, 0.5), 0.02 + i * b, 0.40)
    return room(x[:n], 0.7, 5200, 0.16, 24212)[:n]


def hall103(secs=12.0):
    """The hall at night: the clock over the table, a pipe, wood that settles."""
    def f(r):
        n = int(SR * (secs + 1))
        x = 0.75 * band(r.normal(size=n), 55, 240) * (0.7 + 0.3 * _gust(r, n, 0.3)) + 0.10 * band(r.normal(size=n), 400, 1300)
        for i in range(int(secs) + 1):
            q = np.random.default_rng(24220 + i % 2)
            put(x, _wood(q, 0.6, 1.55 if i % 2 else 1.75, 0.10), i + 0.25, 0.60), put(x, modes([(3100, 1, 120), (4700, 0.5, 170)], 0.05, 0.5, 0.2, 3), i + 0.25, 0.12)
        put(x, _creak(r, 0.30, 180), 6.6, 0.10)
        return x
    return loop(wide(f, (24221, 24222)), 1.0)


def morn103(secs=12.0):
    """A morning like any other: sparrows, a car far off, the clock."""
    def f(r):
        n = int(SR * (secs + 1))
        x = 0.35 * band(r.normal(size=n), 70, 380) * _gust(r, n, 0.4) + 0.05 * band(r.normal(size=n), 1500, 5000) * _gust(r, n, 0.2) + 0.55 * _sparrows(r, n, 16, 0.55)
        for i in range(int(secs) + 1):
            put(x, _wood(np.random.default_rng(24220 + i % 2), 0.6, 1.55 if i % 2 else 1.75, 0.10), i + 0.25, 0.30)
        return x
    return loop(wide(f, (24223, 24224)), 1.0)


def shift103(secs=0.9):
    """He is somewhere else now: a corner of paper, and one low note."""
    n = int(SR * secs)
    r = np.random.default_rng(24225)
    x = np.zeros(n + SR)
    m = int(0.045 * SR)
    put(x, band(r.normal(size=m), 1800, 7800) * np.exp(-np.arange(m) / SR * 95), 0.02, 1.0), put(x, band(r.normal(size=m), 900, 5200) * np.exp(-np.arange(m) / SR * 60), 0.055, 0.55)
    put(x, _felt103(37, 0.85, 1.0, 0.2), 0.02, 0.75), put(x, _felt103(44, 0.85, 0.7, 0.4), 0.025, 0.40)
    return room(x[:n], 0.9, 4200, 0.24, 24226)[:n]


def _slip103(r, force=1.0):
    """A small slipper on boards."""
    m = int(0.16 * SR)
    u = np.arange(m) / SR
    return force * (4.0 * band(r.normal(size=m), 70, 420) * np.exp(-u * 40) + 0.40 * band(r.normal(size=m), 1400, 5200) * np.exp(-u * 55) + 0.5 * _wood(r, 0.5, 0.75, 0.16)[:m])


def pass103(secs=1.9):
    """I walk past."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i in range(4):
        r = np.random.default_rng(24230 + i)
        put(x, _slip103(r, (0.6, 1.0, 1.0, 0.6)[i]), 0.06 + 0.44 * i, 1.0)
    return inside(x[:n], 0.5, 3000, 0.30, 24231)[:n]


def run103(secs=1.3):
    """And back, much faster; the slippers slide the last bit."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i in range(6):
        r = np.random.default_rng(24234 + i)
        put(x, _slip103(r, 0.55 + 0.11 * i), 0.02 + 0.135 * i, 1.0)
    r = np.random.default_rng(24241)
    m = int(0.34 * SR)
    u = np.arange(m) / m
    put(x, band(r.normal(size=m), 700, 3800) * np.sin(PI * u) * (1 - u), 0.82, 0.8)
    return inside(x[:n], 0.5, 3000, 0.30, 24242)[:n]


def brush103(secs=2.5):
    """Teeth, as quickly as possible."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(24243)
    p = np.sin(2 * PI * 4.6 * t)
    v = np.abs(np.cos(2 * PI * 4.6 * t))
    x = band(r.normal(size=n), 1800, 6800) * v * (0.75 + 0.25 * np.sign(p)) + 0.55 * band(r.normal(size=n), 500, 1500) * v * (p > 0) + 0.12 * _bubbles103(r, n)
    return inside(x * np.minimum(1, t / 0.03) * np.clip((secs - t) / 0.05, 0, 1), 0.5, 5200, 0.30, 24244)[:n]


def _bubbles103(r, n):
    x = np.zeros(n)
    for _ in range(int(26 * n / SR)):
        put(x, _drop(int(r.integers(1 << 30)), r.uniform(900, 2200), 0.6), r.uniform(0, max(0.01, n / SR - 0.2)), r.uniform(0.3, 1.0))
    return x


def turn103(secs=1.9):
    """The frame comes off its nail: wire, wood, the air it pushes; and then the nail again (at 1.45)."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(24245)
    x = np.zeros(n + SR)
    put(x, _pluck(43, 0.9, 0.5) if False else modes([(196, 1, 7), (393, 0.6, 9), (592, 0.4, 13), (1180, 0.2, 22)], 0.9, 0.5, 0.3, 5), 0.03, 0.30)
    put(x, _wood(r, 0.8, 0.9, 0.2), 0.04, 0.9)
    e = np.exp(-((t - 0.72) / 0.26) ** 2)
    x[:n] += 0.55 * band(r.normal(size=n), 200, 1300) * e
    put(x, _creak(r, 0.4, 260), 0.40, 0.10)
    put(x, _wood(r, 1.0, 0.75, 0.25), 1.45, 1.3), put(x, _thud(r, 0.6, 0.3), 1.45, 0.7), put(x, _wood(r, 0.5, 1.1, 0.2), 1.56, 0.6)
    put(x, modes([(196, 1, 9), (393, 0.6, 12), (592, 0.4, 16)], 0.4, 0.4, 0.2, 6), 1.46, 0.18)
    return inside(x[:n], 0.6, 3400, 0.30, 24246)[:n]


def rattle103(secs=1.0):
    """Behind the picture something is very busy, for half a second."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(24247)
    for i in range(9):
        put(x, _wood(r, 0.9 - 0.06 * i, 1.0 + 0.2 * r.random(), 0.10), 0.02 + 0.043 * i + 0.006 * r.random(), 0.8)
    put(x, _scrib103(r, 0.42, 16, 1.0, 900, 4200), 0.02, 0.8)
    return inside(x[:n], 0.6, 3200, 0.28, 24248)[:n]


def door103(secs=2.6):
    """The front door stands open: it moves a little on its hinges, and the night comes in."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(24249)
    x = np.zeros(n + SR)
    put(x, _hinge(r, 1.5, 180, 300, 1.0), 0.05, 0.55)
    x[:n] += 0.60 * band(r.normal(size=n), 120, 700) * np.minimum(1, t / 0.5) * _gust(r, n, 0.4)
    for i in range(int(secs / 0.21)):                           # one cricket
        m = int(0.10 * SR)
        u = np.arange(m) / SR
        if i % 3 != 2:
            put(x, np.sin(2 * PI * 4300 * u) * np.abs(np.sin(2 * PI * 34 * u)) * np.sin(PI * u / 0.10), 0.21 * i, 0.05)
    return inside(x[:n], 0.7, 4200, 0.26, 24250)[:n]


def _palm103(r, force=1.0):
    """A hand as dry as paper, put down on wood."""
    m = int(0.22 * SR)
    u = np.arange(m) / SR
    x = 3.6 * band(r.normal(size=m), 90, 560) * np.exp(-u * 48) + 0.9 * band(r.normal(size=m), 1200, 5600) * np.exp(-u * 70)
    for j in range(5):                                          # the fingers, one after the other
        k = int((0.012 + 0.011 * j) * SR)
        x[k:] += 0.8 * band(r.normal(size=m), 1600, 7000)[:m - k] * np.exp(-u[:m - k] * 190)
    return force * x


def hands103(secs=1.8, every=0.155, seed=24252, bright=3600):
    """Hand, hand, hand, over the floor and nearer."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i in range(9):
        put(x, _palm103(np.random.default_rng(seed + i), 0.45 + 0.07 * i), 0.02 + every * i, 1.0)
    return inside(x[:n], 0.6, bright, 0.30, seed + 20)[:n]


def ceil103():
    """The same, but above us: hollow, and a little dust."""
    n = int(SR * 1.8)
    y = hands103(1.8, 0.150, 24280, 2400)
    x = np.zeros(n + SR)
    for i in range(9):
        put(x, _thud(np.random.default_rng(24290 + i), 0.4 + 0.06 * i, 0.25), 0.02 + 0.150 * i, 0.8)
    z = inside(x[:n], 0.6, 1400, 0.35, 24299)[:n]
    return y + z


def clock103(secs=1.7):
    """Two hours, quickly."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    a = 0.02
    i = 0
    while a < secs - 0.12:
        put(x, _wood(np.random.default_rng(24220 + i % 2), 0.6, 1.55 if i % 2 else 1.75, 0.08), a, 0.8)
        u = a / secs
        a += 0.13 - 0.095 * np.sin(PI * min(1, u * 1.02)) ** 0.8 if 0 < u < 1 else 0.13
        i += 1
    t = np.arange(n) / SR
    r = np.random.default_rng(24302)
    x[:n] += 0.30 * band(r.normal(size=n), 400, 2200) * np.sin(PI * np.clip(t / secs, 0, 1)) ** 2
    return inside(x[:n], 0.5, 4200, 0.26, 24303)[:n]


def pen103(secs=0.7):
    """Out of my hair: a pencil."""
    n = int(SR * secs)
    r = np.random.default_rng(24304)
    x = np.zeros(n + SR)
    m = int(0.20 * SR)
    u = np.arange(m) / m
    put(x, band(r.normal(size=m), 1500, 6000) * np.sin(PI * u) ** 2, 0.02, 0.45), put(x, _wood(r, 0.6, 2.2, 0.10), 0.25, 0.8), put(x, modes([(1880, 1, 60), (3200, 0.5, 90)], 0.15, 0.5, 0.2, 8), 0.25, 0.25)
    return inside(x[:n], 0.4, 5200, 0.22, 24305)[:n]


def rub103(secs=2.2):
    """The rubber, eight rows of it, and it squeaks at the end of each."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(24306)
    q = 1.68 / 8
    u = (t / q) % 1.0
    e = np.sin(PI * u) ** 0.6 * (t < 1.68)
    x = band(r.normal(size=n), 500, 2600) * e + 0.5 * band(r.normal(size=n), 120, 500) * e
    f = 620 + 260 * np.sin(PI * u) + 40 * np.floor(t / q) % 90
    ph = 2 * PI * np.cumsum(f * (1 + 0.05 * band(r.normal(size=n), 20, 90))) / SR
    x += 0.10 * (np.sin(ph) + 0.6 * np.sin(2 * ph)) * np.clip((u - 0.62) / 0.2, 0, 1) * np.clip((1 - u) / 0.1, 0, 1) * (t < 1.68)
    return inside(x * np.minimum(1, t / 0.02), 0.4, 5200, 0.20, 24307)[:n]


def blow103(secs=0.8):
    """Off with the crumbs."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(24308)
    e = np.minimum(1, t / 0.05) * np.exp(-np.maximum(0, t - 0.10) * 9)
    x = (band(r.normal(size=n), 500, 2400) + 0.5 * band(r.normal(size=n), 2600, 7800)) * e
    return inside(x, 0.4, 5200, 0.18, 24309)[:n]


def draw103(secs=2.2):
    """Very fast, very badly: a dog."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    a = 0.02
    for i, (d, q) in enumerate(((0.22, 5), (0.16, 7), (0.12, 11), (0.20, 13), (0.13, 9), (0.16, 6), (0.13, 9), (0.12, 12), (0.14, 6), (0.30, 17))):
        r = np.random.default_rng(24310 + i)
        put(x, _scrib103(r, d, q, 1.0), a, 1.0), put(x, _wood(r, 0.5, 1.9, 0.06), a, 0.30)
        a += d + 0.018
    return inside(x[:n], 0.4, 6200, 0.16, 24321)[:n]


def rip103(secs=0.8):
    """That was his coat."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(24322)
    x = np.zeros(n)
    a = 0.02
    while a < 0.42:
        m = int(0.012 * SR)
        put(x, band(r.normal(size=m + 400), 900, 7600)[:m] * np.exp(-np.arange(m) / SR * 260), a, 0.7 + 0.6 * r.random())
        a += r.uniform(0.003, 0.010)
    x += 0.45 * band(r.normal(size=n), 700, 5200) * np.exp(-((t - 0.24) / 0.15) ** 2)
    return inside(x, 0.5, 5200, 0.22, 24323)[:n]


def yap103(secs=0.9):
    """He barks the way he is drawn."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i, (a, k, d) in enumerate(((0.02, 62, 0.15), (0.24, 60, 0.17), (0.47, 64, 0.30))):
        put(x, _kazoo103(k, d, 1.2, 31 + i, -7.0), a, 0.55), put(x, _scrib103(np.random.default_rng(24330 + i), d, 21, 1.0, 700, 5200), a, 0.60)
    return inside(x[:n], 0.5, 5200, 0.22, 24334)[:n]


def scrape103(secs=1.9):
    """A pencil nose on window glass."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(24335)
    f = 1150 + 420 * np.sin(2 * PI * 0.8 * t + 0.4) + 160 * np.sin(2 * PI * 2.7 * t)
    ph = 2 * PI * np.cumsum(f * (1 + 0.03 * band(r.normal(size=n), 30, 120))) / SR
    g = np.clip(band(r.normal(size=n), 1.0, 9.0) * 14 + 0.6, 0, 1)
    x = 0.20 * (np.sin(ph) + 0.5 * np.sin(2.01 * ph)) * g + 0.9 * band(r.normal(size=n), 1800, 7000) * (0.25 + 0.75 * g)
    x *= np.minimum(1, t / 0.02) * np.clip((secs - t) / 0.3, 0, 1)
    y = np.zeros(n + SR)
    y[:n] = x
    put(y, modes([(690, 1, 16), (1320, 0.7, 22), (2210, 0.4, 30)], 0.6, 0.8, 0.4, 11), 0.02, 0.8), put(y, _thud(r, 0.7, 0.4), 0.02, 0.6)
    return inside(y[:n], 0.6, 5200, 0.22, 24336)[:n]


PICTURESET103 = dict(tune103=(tune103, 0.62), low103=(low103, 0.62), dog103=(dog103, 0.62), hall103=(hall103, 0.5), morn103=(morn103, 0.5), shift103=(shift103, 0.75), pass103=(pass103, 0.7), run103=(run103, 0.75),
                     brush103=(brush103, 0.6), turn103=(turn103, 0.75), rattle103=(rattle103, 0.75), door103=(door103, 0.65), hands103=(hands103, 0.75), ceil103=(ceil103, 0.75), clock103=(clock103, 0.7), pen103=(pen103, 0.65),
                     rub103=(rub103, 0.6), blow103=(blow103, 0.6), draw103=(draw103, 0.65), rip103=(rip103, 0.75), yap103=(yap103, 0.75), scrape103=(scrape103, 0.65))


# ---------------------------------------------------------------- EP104: the tooth mouse
Q104 = 0.30
TIPTOE104 = ((62, 65, 69, 68, 65, 62), (61, 64, 67, 65, 64, 61), (62, 65, 70, 69, 65, 62), (60, 63, 67, 66, 63, 57), (62, 65, 69, 74, 73, 69), (61, 67, 70, 73, 70, 67), (58, 62, 67, 65, 62, 58), (57, 61, 64, 67, 64, 61))
BASS104 = (38, 45, 43, 44, 38, 45, 43, 45)


def _tooth104(hz, force, seed, secs=0.30):
    """Enamel: a small hard bright knock, almost a xylophone."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.sin(2 * PI * hz * t) * np.exp(-t * 34) + 0.55 * np.sin(2 * PI * hz * 2.76 * t + 0.5) * np.exp(-t * 60) + 0.30 * np.sin(2 * PI * hz * 5.4 * t) * np.exp(-t * 130)
    k = int(0.006 * SR)
    x[:k] += 0.8 * r.normal(size=k) * np.linspace(1, 0, k) ** 2
    return force * x * np.clip((secs - t) / 0.03, 0, 1)


def _gold104(r, force, secs=0.5):
    """One small gold coin against others."""
    f = r.uniform(2500, 4300)
    return modes([(f, 1.0, r.uniform(9, 22)), (f * 1.62, 0.7, 24), (f * 2.31, 0.45, 34), (f * 3.1, 0.22, 60)], secs, force, 0.25, int(r.integers(1 << 30)))


def _paw104(r, force, wood=1.0):
    """A mouse puts down one foot on a floor board: four little claws, hardly any weight."""
    n = int(SR * 0.09)
    x = np.zeros(n)
    for j in range(3):
        k = modes([(r.uniform(2600, 4200), 1.0, 160), (r.uniform(5200, 7600), 0.5, 220)], 0.05, 1.0, 0.8, int(r.integers(1 << 30)))
        put(x, k, 0.001 + 0.004 * j * r.uniform(0.6, 1.3), 0.5 * force)
    put(x, modes([(r.uniform(420, 560), 1.0, 70), (r.uniform(900, 1200), 0.5, 95)], 0.08, 1.0, 0.0, int(r.integers(1 << 30))), 0.002, 0.40 * force * wood)
    return x


def _patter104(secs, many, rate, force, seed):
    """Many mice walking: each has its own pace."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i in range(many):
        a, p, g_ = r.uniform(0, 0.12), 1 / (rate * r.uniform(0.88, 1.14)), r.uniform(0.35, 1.0)
        while a < secs - 0.1:
            put(x, _paw104(r, force * g_ * r.uniform(0.6, 1.0)), a, 1.0)
            a += p * r.uniform(0.93, 1.07)
    return x


def tune104(secs=14.9):
    """Eight bars of 1.8 s from 0.02: teeth for a xylophone, a bassoon on tiptoe underneath."""
    n = int(SR * secs)
    x = np.zeros(n + 4 * SR)
    for i, bar in enumerate(TIPTOE104):
        for j, k in enumerate(bar):
            f = 440 * 2 ** ((k + 12 - 69) / 12)
            put(x, _tooth104(f, 1.0 if j in (0, 3) else 0.72, 24400 + 6 * i + j, 0.42), 0.02 + (6 * i + j) * Q104 + 0.004 * ((3 * i + j) % 3), 0.62)
            if j in (0, 3):
                put(x, _pizz78(k - 12, 0.9, 24460 + 6 * i + j), 0.02 + (6 * i + j) * Q104, 0.42)
        put(x, _basson97(BASS104[i] + 12, 0.34, 0.9, 24520 + i), 0.02 + 6 * i * Q104, 0.26), put(x, _basson97(BASS104[i] + 19 - (i % 2), 0.26, 0.7, 24540 + i), 0.02 + (6 * i + 3) * Q104, 0.22)
    return room(band(x, 50, 8600)[:n], 1.1, 3800, 0.22, 24560)[:n]


def low104(secs=15.0):
    """The same steps deep in the wall, four bars of 3.6 s: a bassoon that no longer tiptoes, and something that taps along the pipes."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(24565)
    x = np.zeros(n + 4 * SR)
    for i, bar in enumerate((TIPTOE104[0], TIPTOE104[1], TIPTOE104[3], TIPTOE104[7])):
        for j, k in enumerate((bar[0], bar[2], bar[3])):
            put(x, _basson97(k - 24, 1.05, 1.0, 24570 + 3 * i + j), 0.02 + 3.6 * i + 1.2 * j, 0.42)
            put(x, _tooth104(440 * 2 ** ((k - 69) / 12), 0.7, 24590 + 3 * i + j, 0.4), 0.62 + 3.6 * i + 1.2 * j, 0.34)
    f = 440 * 2 ** ((38 - 69 + 0.08 * np.sin(2 * PI * 0.17 * t)) / 12)
    ph = 2 * PI * np.cumsum(f) / SR
    s = sum(np.sin(k * ph + k) / k ** 1.3 for k in range(1, 9)) * (0.6 + 0.4 * _gust(r, n, 0.2))
    x = x[:n] + 0.12 * band(s, 60, 1500) * np.minimum(1, t / 1.5)
    return room(x, 2.0, 2400, 0.36, 24610)[:n]


def night104(secs=11.0):
    """The house at night, close to the floor: a clock two rooms away, wood that settles, a trace of wind at the window."""
    n = int(SR * secs)
    m = n + int(0.5 * SR)

    def one_(r):
        x = 0.5 * band(r.normal(size=m), 70, 420) * _gust(r, m, 0.35) + 0.10 * band(r.normal(size=m), 1200, 3800) * _gust(r, m, 0.1)
        return x
    y = wide(one_, (24620, 24621))
    r = np.random.default_rng(24622)
    c = np.zeros(m)
    for i in range(int(secs) + 1):
        for a, g_ in ((0.0, 1.0), (0.5, 0.7)):
            if i + a < secs - 0.2:
                put(c, modes([(1450 - 260 * a, 1.0, 70), (2750, 0.4, 110)], 0.12, 1.0, 0.2, 24625 + i), i + a + 0.05, 0.30 * g_)
    for a in (2.7, 7.9):
        put(c, _wood(r, 0.5, 0.7), a, 0.35)
    c = inside(c, 1.0, 1700, 0.8, 24640)[:m]
    k = min(len(c), len(y))
    return loop(y[:k] + c[:k], 0.5)[:n]


def morn104(secs=10.0):
    """Morning in the same room: sparrows behind glass."""
    n = int(SR * secs)
    m = n + int(0.5 * SR)
    r = np.random.default_rng(24645)
    b = _sparrows(r, m, 9, 1.0)
    b = inside(np.asarray(b if np.ndim(b) == 1 else b.mean(1))[:m], 0.9, 3400, 0.6, 24646)[:m]
    y = wide(lambda q: 0.35 * band(q.normal(size=m), 90, 500) * _gust(q, m, 0.4), (24647, 24648))
    k = min(len(b), len(y))
    return loop(0.8 * b[:k] + y[:k], 0.5)[:n]


def wall104(secs=11.0):
    """Inside the wall: a high narrow place, hammers no bigger than matches, hundreds of feet."""
    n = int(SR * secs)
    m = n + int(0.5 * SR)
    r = np.random.default_rng(24650)
    x = 0.55 * _patter104(secs + 0.5, 9, 6.5, 0.5, 24651)[:m]
    a = 0.2
    while a < secs:
        for j in range(int(r.integers(2, 5))):
            put(x, _tooth104(r.uniform(900, 1900), r.uniform(0.3, 0.7), int(r.integers(1 << 30)), 0.2), min(secs, a + 0.17 * j), 0.45)
        a += r.uniform(0.5, 1.3)
    y = inside(x, 1.8, 3600, 0.9, 24652)[:m]
    w_ = wide(lambda q: 0.5 * band(q.normal(size=m), 60, 330) * _gust(q, m, 0.4) + 0.10 * band(q.normal(size=m), 640, 760) * _gust(q, m, 0.1), (24653, 24654))
    k = min(len(y), len(w_))
    return loop(y[:k] + w_[:k], 0.5)[:n]


def count104():
    """One claw on one tooth."""
    return inside(np.concatenate([_tooth104(1720, 1.0, 24660, 0.25), np.zeros(int(0.35 * SR))]), 0.7, 5200, 0.3, 24661)[:int(0.6 * SR)]


def ting104():
    """A tooth that is loose, or a coin that lies there: two notes of a very small bell."""
    n = int(SR * 1.5)
    x = np.zeros(n)
    put(x, _cel102(93, 1.4, 1.0, 0.1), 0.004, 0.8), put(x, _cel102(100, 1.3, 0.8, 0.1), 0.075, 0.6)
    return room(x, 0.9, 6000, 0.3, 24663)[:n]


def flood104(secs=2.4):
    """A small door bursts open and gold runs across the floor."""
    n = int(SR * secs)
    r = np.random.default_rng(24665)
    x = np.zeros(n + SR)
    put(x, _wood(r, 1.0, 1.5), 0.01, 0.9), put(x, _wood(r, 0.8, 1.2), 0.05, 0.6)
    for i in range(420):
        a = 0.10 + 1.55 * (i / 420) ** 1.05 + r.normal(0, 0.03)
        put(x, _gold104(r, r.uniform(0.25, 1.0), 0.35), max(0.02, a), 0.30)
        if i % 3 == 0:
            put(x, _wood(r, 0.3, 1.7, 0.1), max(0.02, a + r.uniform(0, 0.2)), 0.25)
    return room(x[:n], 0.7, 7000, 0.18, 24666)[:n]


def spill104(secs=2.6):
    """Coins through my fingers, back onto the heap."""
    n = int(SR * secs)
    r = np.random.default_rng(24670)
    x = np.zeros(n + SR)
    for i in range(230):
        put(x, _gold104(r, r.uniform(0.2, 0.9) * (1 - 0.6 * i / 230), 0.30), 0.02 + 2.0 * (i / 230) ** 1.1 + r.uniform(0, 0.04), 0.30)
    return room(x[:n], 0.7, 7000, 0.18, 24671)[:n]


def door104(secs=0.95):
    """Three planks on a hinge of wire."""
    n = int(SR * secs)
    r = np.random.default_rng(24675)
    x = np.zeros(n + SR)
    put(x, _bolt(r, 0.05, 5200)[:int(0.3 * SR)], 0.0, 0.7)
    y = _creak(r, 0.42, 940)
    put(x, y[:n], 0.09, 0.55), put(x, _wood(r, 0.6, 1.8), 0.56, 0.5)
    return room(x[:n], 0.6, 5200, 0.2, 24676)[:n]


def shut104(secs=0.6):
    n = int(SR * secs)
    r = np.random.default_rng(24680)
    x = np.zeros(n + SR)
    put(x, _wood(r, 1.0, 1.55), 0.012, 0.9), put(x, _wood(r, 0.6, 1.8), 0.050, 0.5), put(x, _bolt(r, 0.03, 5200)[:int(0.25 * SR)], 0.12, 0.6)
    return room(x[:n], 0.6, 4800, 0.22, 24681)[:n]


def pull104(secs=0.85):
    """Something behind the wall takes hold of the paper, and it is gone."""
    n = int(SR * secs)
    r = np.random.default_rng(24684)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 900, 6400) * (np.exp(-((t - 0.10) / 0.05) ** 2) * 0.5 + np.exp(-((t - 0.44) / 0.15) ** 2)) * (0.8 + 0.3 * np.sin(2 * PI * 31 * t))
    y = np.zeros(n + SR)
    put(y, x, 0.0, 1.0)
    for i in range(9):
        put(y, _paw104(r, 0.8), 0.24 + 0.055 * i, 0.8)
    return room(y[:n], 0.6, 5600, 0.15, 24685)[:n]


def feet104(secs=5.0):
    """Two dozen of them on a wooden floor."""
    n = int(SR * secs)
    y = _patter104(secs + 0.5, 15, 8.0, 0.9, 24690)
    m = n + int(0.5 * SR)
    return loop(inside(y[:m], 0.7, 6200, 0.3, 24691)[:m], 0.5)[:n]


def trot104(secs=2.0):
    """One of them."""
    n = int(SR * secs)
    return inside(_patter104(secs, 1, 9.0, 1.4, 24695)[:n], 0.7, 6200, 0.25, 24696)[:n]


def wob104(secs=1.3):
    """It sits like a peg in a hole that has become too large."""
    n = int(SR * secs)
    r = np.random.default_rng(24700)
    x = np.zeros(n + SR)
    for i in range(6):
        put(x, _wood(r, 0.4 + 0.1 * i, 1.75 - 0.10 * (i % 2), 0.12), 0.03 + 0.24 * i * 0.80, 0.55), put(x, _tooth104(1500 - 140 * (i % 2), 0.55, 24701 + i, 0.18), 0.036 + 0.24 * i * 0.80, 0.5)
    put(x, _creak(r, 0.5, 1300)[:n], 0.10, 0.16)
    return inside(x[:n], 0.7, 5200, 0.35, 24709)[:n]


def keys104(secs=3.0):
    """All of them, one after the other and back: a hand that runs over a keyboard."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    sc = (74, 76, 77, 79, 80, 82, 83, 86)
    for k in range(4):
        for j in range(8):
            q = sc[j if k % 2 == 0 else 7 - j]
            put(x, _tooth104(440 * 2 ** ((q + 3 * (k // 2) - 69) / 12), 0.75 + 0.25 * (j % 2), 24712 + 8 * k + j, 0.30), 0.03 + 0.739 * k + 0.090 * j, 0.6)
    return room(x[:n], 0.8, 6000, 0.24, 24745)[:n]


def push104(secs=2.0):
    """Two arms full of money shoved back."""
    n = int(SR * secs)
    r = np.random.default_rng(24750)
    t = np.arange(n) / SR
    x = np.zeros(n + SR)
    e = np.exp(-((t - 0.85) / 0.45) ** 2)
    x[:n] += 0.30 * band(r.normal(size=n), 700, 5200) * e
    for i in range(170):
        a = float(np.clip(r.normal(0.85, 0.40), 0.02, secs - 0.4))
        put(x, _gold104(r, r.uniform(0.2, 0.8), 0.28), a, 0.30)
    return room(x[:n], 0.7, 6000, 0.18, 24751)[:n]


def roll104(secs=2.3):
    """And they come back out, on their edges, and lie down."""
    n = int(SR * secs)
    r = np.random.default_rng(24755)
    x = np.zeros(n + 2 * SR)
    for i in range(12):
        a = 0.02 + 0.075 * i
        k = int(SR * 0.62)
        t = np.arange(k) / SR
        z = band(r.normal(size=k), 1500, 5200) * (0.5 + 0.5 * np.abs(np.sin(2 * PI * (7 + 3 * t) * t + i))) * np.minimum(1, t / 0.04)
        put(x, z, a, 0.10)
        p, q = a + 0.58, 0.10
        for j in range(8):                                      # it spins down faster and faster
            put(x, _gold104(r, 0.7 * 0.86 ** j, 0.22), p, 0.30)
            p, q = p + q, q * 0.80
    return room(x[:n], 0.7, 6400, 0.18, 24756)[:n]


def palace104(secs=6.5):
    """Everything anybody ever lost, lit from inside."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n + 4 * SR)
    for i, k in enumerate((50, 57, 62, 65, 69, 74, 77, 81)):
        f = 440 * 2 ** ((k - 69) / 12)
        y = (np.sin(2 * PI * f * t + 0.3 * np.sin(2 * PI * 0.7 * t + i)) + 0.35 * np.sin(2 * PI * 2.003 * f * t)) * np.clip((t - 0.10 * i) / 1.3, 0, 1) ** 2 * np.clip((secs - t) / 1.6, 0, 1)
        x[:n] += 0.11 * y / (1 + 0.10 * i)
        put(x, _cel102(k + 12, 2.6, 0.8, 0.2), 0.10 + 0.16 * i, 0.32)
    return room(x[:n], 2.4, 5200, 0.45, 24760)[:n]


def turn104(secs=1.2):
    """And all of them look at me."""
    n = int(SR * secs)
    r = np.random.default_rng(24765)
    x = np.zeros(n + SR)
    for i in range(14):
        put(x, 1.2 * band(r.normal(size=int(0.07 * SR)), 500, 3600) * np.hanning(int(0.07 * SR)), 0.02 + 0.020 * i + r.uniform(0, 0.01), 0.5)
    for k in (50, 56, 57):
        put(x, _bow91(k, 0.9, 1.0, 24766 + k, 0.03)[:n], 0.16, 0.42)
    return room(x[:n], 1.2, 3400, 0.35, 24769)[:n]


def comb104(secs=1.5):
    """Thirty-eight teeth in one second."""
    n = int(SR * secs)
    r = np.random.default_rng(24770)
    x = np.zeros(n + SR)
    for i in range(38):
        a = 1.05 * (i / 38) ** 0.8
        put(x, modes([(1900 - 26 * i, 1.0, 40), (3900 - 40 * i, 0.5, 70), (6100, 0.2, 120)], 0.16, 1.0, 0.3, 24771 + i), 0.02 + a, 0.55)
        put(x, _wood(r, 0.18, 1.8, 0.08), 0.02 + a + r.uniform(0.18, 0.34), 0.4)
    return room(x[:n], 0.6, 7000, 0.15, 24810)[:n]


def saw104(secs=1.6):
    """Steel, tooth by tooth; the blade sings a little."""
    n = int(SR * secs)
    r = np.random.default_rng(24812)
    x = np.zeros(n + 2 * SR)
    for i in range(40):
        a = 0.95 * (i / 40) ** 0.8
        put(x, modes([(3100 + 22 * i, 1.0, 24), (5200 + 30 * i, 0.6, 38), (7400, 0.3, 60)], 0.22, 1.0, 0.3, 24813 + i), 0.02 + a, 0.42)
    t = np.arange(n) / SR
    f = 620 + 120 * np.sin(2 * PI * 1.1 * t) + 160 * t
    x[:n] += 0.16 * np.sin(2 * PI * np.cumsum(f) / SR) * np.minimum(1, t / 0.2) * np.exp(-t * 1.2)
    del r
    return room(x[:n], 0.8, 7600, 0.22, 24855)[:n]


def rake104(secs=1.4):
    """Twelve plastic corks."""
    n = int(SR * secs)
    r = np.random.default_rng(24860)
    x = np.zeros(n + SR)
    for i in range(12):
        a = 0.85 * (i / 12.6) ** 0.8
        k = int(0.08 * SR)
        t = np.arange(k) / SR
        put(x, np.sin(2 * PI * np.cumsum(420 + 38 * i + 900 * t / 0.08) / SR) * np.exp(-t * 46), 0.02 + a, 0.9)
        put(x, _wood(r, 0.35, 1.2, 0.12), 0.02 + a + 0.42 + r.uniform(0, 0.05), 0.4) if a < 0.7 else None
    return room(x[:n], 0.6, 5600, 0.18, 24861)[:n]


def zip104(secs=1.7):
    """All the way down."""
    n = int(SR * secs)
    r = np.random.default_rng(24865)
    x = np.zeros(n + SR)
    a, i = 0.02, 0
    while a < 1.14:
        put(x, modes([(2300 + 900 * a, 1.0, 120), (4700, 0.6, 170)], 0.04, 1.0, 0.5, 24866 + i % 40), a, 0.55)
        a += 0.021 - 0.011 * min(1, a / 0.8)
        i += 1
    for i in range(60):
        put(x, modes([(r.uniform(4200, 7800), 1.0, 60)], 0.08, 1.0, 0.3, 24910 + i), 0.55 + 0.95 * r.random(), 0.16)
    t = np.arange(n) / SR
    x[:n] += 0.16 * band(r.normal(size=n), 900, 5000) * np.clip(t / 0.1, 0, 1) * np.clip((1.18 - t) / 0.05, 0, 1)
    return room(x[:n], 0.6, 7000, 0.14, 24975)[:n]


def cart104(secs=4.0):
    """Four cotton reels, one of them needs oil; and somebody's teeth, chattering on top."""
    n = int(SR * secs)
    m = n + int(0.5 * SR)
    r = np.random.default_rng(24980)
    t = np.arange(m) / SR
    x = 0.20 * band(r.normal(size=m), 160, 900) * (0.7 + 0.3 * np.sin(2 * PI * 4.3 * t))
    a = 0.1
    while a < secs:
        put(x, _creak(r, 0.12, 1500 + 200 * r.random())[:int(0.4 * SR)], a, 0.22)
        a += 0.52
    a = 0.05
    while a < secs:
        put(x, _tooth104(980, 0.8, int(r.integers(1 << 30)), 0.14), a, 0.6), put(x, _tooth104(1240, 0.5, int(r.integers(1 << 30)), 0.12), a + 0.012, 0.5)
        a += PI / 7.5
    x += 0.5 * _patter104(secs + 0.5, 6, 7.5, 0.6, 24981)[:m]
    return loop(inside(x, 0.7, 5600, 0.3, 24982)[:m], 0.5)[:n]


def shake104(secs=1.3):
    """Agreed."""
    n = int(SR * secs)
    r = np.random.default_rng(24985)
    x = np.zeros(n + SR)
    for i in range(3):
        put(x, 1.4 * band(r.normal(size=int(0.06 * SR)), 300, 2200) * np.hanning(int(0.06 * SR)), 0.02 + 0.24 * i, 1.0), put(x, _cry88(0.09, 2300 + 200 * i, 2700, 2500, 24986 + i, 0.2)[:int(0.12 * SR)], 0.03 + 0.24 * i, 0.22)
    put(x, _tooth104(1175, 0.6, 24990, 0.3), 0.80, 0.6), put(x, _tooth104(1568, 0.7, 24991, 0.4), 0.92, 0.6)
    return room(x[:n], 0.7, 5200, 0.2, 24992)[:n]


def fork104(secs=0.7):
    """A stick against a pancake against a plate."""
    n = int(SR * secs)
    r = np.random.default_rng(24995)
    x = np.zeros(n + SR)
    put(x, _thud(r, 0.7, 0.2), 0.01, 0.9), put(x, _dish100(r, 0.5)[:int(0.5 * SR)] if _dish100.__code__.co_argcount == 2 else modes([(1900, 1.0, 14), (3350, 0.5, 22)], 0.5, 1.0, 0.2, 24996), 0.014, 0.35)
    return room(x[:n], 0.6, 5200, 0.18, 24997)[:n]


def tape104(secs=1.0):
    """A tailor's tape pulled tight, twice."""
    n = int(SR * secs)
    r = np.random.default_rng(25000)
    t = np.arange(n) / SR
    x = band(r.normal(size=n), 700, 4600) * (np.exp(-((t - 0.16) / 0.09) ** 2) + 0.7 * np.exp(-((t - 0.60) / 0.08) ** 2))
    y = np.zeros(n + SR)
    put(y, x, 0.0, 0.9)
    for a, g_ in ((0.27, 1.0), (0.69, 0.8)):
        put(y, _flap(r, 0.5, 0.12)[:int(0.2 * SR)], a, 0.8 * g_)
    return room(y[:n], 0.6, 5000, 0.18, 25001)[:n]


MOUSESET104 = dict(tune104=(tune104, 0.7), low104=(low104, 0.7), night104=(night104, 0.5), morn104=(morn104, 0.5), wall104=(wall104, 0.55), count104=(count104, 0.6), ting104=(ting104, 0.6), flood104=(flood104, 0.8), spill104=(spill104, 0.75), door104=(door104, 0.65), shut104=(shut104, 0.7),
                   pull104=(pull104, 0.65), feet104=(feet104, 0.6), trot104=(trot104, 0.55), wob104=(wob104, 0.65), keys104=(keys104, 0.7), push104=(push104, 0.75), roll104=(roll104, 0.75), palace104=(palace104, 0.7), turn104=(turn104, 0.75), comb104=(comb104, 0.75), saw104=(saw104, 0.7),
                   rake104=(rake104, 0.75), zip104=(zip104, 0.75), cart104=(cart104, 0.6), shake104=(shake104, 0.65), fork104=(fork104, 0.65), tape104=(tape104, 0.65))


# ---------------------------------------------------------------- EP105: the piece of grass
Q105 = 0.30
ROUND105 = ((74, 77, 81, 79, 77, 74), (72, 76, 79, 77, 76, 72), (74, 77, 81, 84, 81, 77), (79, 77, 74, 72, 69, 72), (74, 77, 81, 79, 77, 74), (70, 74, 77, 76, 74, 70), (69, 72, 76, 79, 76, 72), (74, 72, 69, 67, 69, 72))
FLOOR105 = ((38, 45), (36, 43), (38, 45), (36, 43), (38, 45), (34, 41), (33, 40), (38, 45))


def _whist105(midi, secs, force, seed, scoop=0.6):
    """A low tin whistle: nearly a pure tone, breath around it, and it slides up into every note."""
    r = np.random.default_rng(seed)
    n = int(SR * (secs + 0.10))
    t = np.arange(n) / SR
    f = 440 * 2 ** ((midi - 69) / 12) * (2 ** (-scoop / 12 * np.exp(-t / 0.035))) * (1 + 0.0042 * np.sin(2 * PI * 5.1 * t + r.uniform(0, 6)) * np.clip((t - 0.18) / 0.25, 0, 1))
    p = 2 * PI * np.cumsum(f) / SR
    g = np.clip(t / 0.028, 0, 1) * np.clip((secs + 0.09 - t) / 0.08, 0, 1) * (0.90 + 0.10 * np.exp(-t * 7))
    br = band(r.normal(size=n), 900, 5200)
    x = np.sin(p) + 0.17 * np.sin(2 * p + 0.4) + 0.06 * np.sin(3 * p) + br * (0.16 + 0.55 * np.exp(-t * 60))
    return force * x * g


def _skin105(r, force, hz=74.0):
    """A goatskin drum played with the hand: soft, and it bends down."""
    n = int(SR * 0.55)
    t = np.arange(n) / SR
    f = hz * (1 + 0.42 * np.exp(-t * 32))
    return force * (np.sin(2 * PI * np.cumsum(f) / SR) * np.exp(-t * 11) + 0.35 * np.sin(2 * PI * 2.3 * np.cumsum(f) / SR) * np.exp(-t * 24) + 1.6 * band(r.normal(size=n), 260, 1500) * np.exp(-t * 60))


def tune105(secs=14.9):
    """Eight bars of 1.8 s from 0.02: a round dance in six that always comes back to the note it started from."""
    n = int(SR * secs)
    x, r = np.zeros(n + 4 * SR), np.random.default_rng(25100)
    for i, bar in enumerate(ROUND105):
        for j, k in enumerate(bar):
            put(x, _whist105(k, 0.27 if j % 3 else 0.33, 1.0 if j in (0, 3) else 0.74, 25110 + 6 * i + j), 0.02 + (6 * i + j) * Q105, 0.40)
            if j in (0, 2, 3, 5):
                put(x, _skin105(r, (1.0, 0, 0.42, 0.72, 0, 0.42)[j], 74 if j in (0, 3) else 92), 0.02 + (6 * i + j) * Q105, 0.50)
        for k in FLOOR105[i]:
            put(x, _reed(k + 12, 1.85, 0.75, 0.5, 25170 + i + k), 0.02 + 6 * i * Q105, 0.20)
    return room(band(x, 45, 8200)[:n], 1.5, 3800, 0.28, 25199)[:n]


def low105(secs=15.0):
    """Four slow bars of 3.6 s: the same drone, nobody dancing any more, one whistle that has forgotten the rest of the tune."""
    n = int(SR * secs)
    x = np.zeros(n + 5 * SR)
    for i, (b, notes) in enumerate((((38, 45), (74, 77)), ((36, 43), (72, 69)), ((34, 41), (70, 74)), ((33, 40), (69, 67)))):
        for k in b:
            put(x, _reed(k, 3.7, 0.9, 0.35, 25200 + i + k), 0.02 + 3.6 * i, 0.34), put(x, _reed(k + 12, 3.7, 0.5, 0.35, 25220 + i + k), 0.02 + 3.6 * i, 0.16)
        put(x, _whist105(notes[0] - 12, 1.5, 0.8, 25240 + i, 1.2), 0.02 + 3.6 * i + 0.9, 0.22), put(x, _whist105(notes[1] - 12, 1.1, 0.6, 25250 + i, 1.2), 0.02 + 3.6 * i + 2.4, 0.20)
    return room(band(x, 38, 5200)[:n], 2.0, 2400, 0.36, 25260)[:n]


def _baa105(r, force, hz, secs=0.9):
    """A sheep, two fields away."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = hz * (1 + 0.05 * np.sin(PI * t / secs)) * (1 + 0.045 * np.sin(2 * PI * 7.5 * t))
    p = 2 * PI * np.cumsum(f) / SR
    x = sum(np.sin(k * p) / k ** 0.8 for k in range(1, 9))
    return force * band(x, 350, 1500) * np.clip(t / 0.06, 0, 1) * np.clip((secs - t) / 0.25, 0, 1)


def dusk105(secs=13.0):
    """A field at the end of the day: wind in the grass, a sheep far off, one late bird."""
    def one(r):
        n = int(SR * (secs + 0.6))
        x = 0.30 * _leaves_(r, n, 1300, 6200) + 0.50 * band(r.normal(size=n), 90, 420) * _gust(r, n, 0.35)
        for at, hz in ((2.3, 330), (7.9, 270), (9.1, 350)):
            put(x, _baa105(r, 0.10, hz * r.uniform(0.98, 1.02)), at, 1.0)
        for at in (4.6, 4.95, 5.2, 11.1, 11.4):
            put(x, _whist105(98 + int(r.integers(3)), 0.09, 0.05, int(r.integers(1 << 30)), 3.0), at, 1.0)
        return x
    x = wide(one, (25301, 25302))
    return loop(x, 0.6)[:int(SR * secs)]


def _grass105(r, force, soft=1.0):
    """One step in short grass with somebody on your back."""
    n = int(SR * 0.42)
    t = np.arange(n) / SR
    a = np.clip(t / 0.03, 0, 1) * np.exp(-t * 13)
    x = 2.6 * band(r.normal(size=n), 1500, 6800) * a * (0.6 + 0.4 * r.random()) + 5.0 * band(r.normal(size=n), 120, 620) * np.exp(-t * 26) * soft
    for _ in range(9):
        put(x, band(r.normal(size=240), 2200, 9000) * np.linspace(1, 0, 240), r.uniform(0.0, 0.26), r.uniform(0.3, 1.1))
    return force * (x + 0.55 * _thud(r, 1.0, 0.42)[:n])


def _go105(secs, every, force, seed, fn=None):
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    k = int(round(secs / every))
    for i in range(k):
        put(x, (fn or _grass105)(r, force * (1.0 if i % 2 else 0.84) * r.uniform(0.9, 1.1)), 0.02 + i * secs / k + r.uniform(0, 0.012), 1.0)
    x[:SR] += x[n:n + SR]
    return x[:n]


def walk105(secs=5.04):
    return np.stack([_go105(secs, 0.42, 0.9, 25321), _go105(secs, 0.42, 0.9, 25321) * 0.8 + 0.2 * _go105(secs, 0.42, 0.9, 25322)], 1)


def run105(secs=3.92):
    x = _go105(secs, 0.245, 1.2, 25331)
    return np.stack([x, 0.8 * x + 0.2 * _go105(secs, 0.245, 1.2, 25332)], 1)


def deep105(secs=4.0):
    """Walking in one's own trench: earth on both sides, wet at the bottom."""
    def one(r, force):
        n = int(SR * 0.5)
        t = np.arange(n) / SR
        x = 4.6 * band(r.normal(size=n), 90, 520) * np.exp(-t * 16) + 1.3 * band(r.normal(size=n), 700, 2600) * np.clip(t / 0.05, 0, 1) * np.exp(-t * 14)
        put(x, _drop(int(r.integers(1 << 30)), 420, 0.8), 0.16, 0.5)
        return force * x
    x = _go105(secs, 0.50, 1.0, 25341, one)
    return room(x, 0.7, 1500, 0.35, 25342)[:int(SR * secs)]


def turn105(secs=1.5):
    """Three hundred blades of grass turn round to look."""
    r = np.random.default_rng(25351)
    n = int(SR * secs)
    v = np.arange(n) / n
    x = band(r.normal(size=n), 1800, 9000) * np.sin(PI * v) ** 1.5 * (0.45 + 0.55 * np.abs(band(r.normal(size=n), 8, 40)) * 4)
    for _ in range(170):
        a = float(np.clip(r.normal(0.62, 0.24), 0.02, 1.35))
        put(x, band(r.normal(size=300), 2600, 9500) * np.linspace(1, 0, 300) ** 1.4, a, r.uniform(0.4, 1.5))
    f = 300 + 420 * v
    x += 0.10 * np.sin(2 * PI * np.cumsum(f) / SR) * np.sin(PI * v) ** 2
    return room(x, 0.8, 5200, 0.22, 25352)[:n]


def sod105(secs=0.9):
    """The wrong piece: soft, then something underneath that is hollow."""
    r = np.random.default_rng(25361)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _grass105(r, 1.0), 0.0, 1.0), put(x, _skin105(r, 1.6, 52), 0.02, 1.0), put(x, modes([(63, 1.0, 5), (97, 0.7, 7), (171, 0.4, 11)], 0.85, 1.0, 0.0, 25362), 0.03, 0.9)
    return room(x[:n], 0.9, 1800, 0.30, 25363)[:n]


def curl105(secs=2.0):
    """It closes over the shoe, blade after blade, faster and faster, and then it holds."""
    r = np.random.default_rng(25371)
    n = int(SR * secs)
    v = np.arange(n) / n
    x = 0.8 * band(r.normal(size=n), 1300, 7000) * np.clip(v * 1.2, 0, 1) ** 2 * np.clip((0.86 - v) / 0.03, 0, 1)
    a = 0.05
    while a < 1.62:
        put(x, band(r.normal(size=420), 1600, 8000) * np.linspace(1, 0, 420) ** 1.3, a, 0.7 + a), put(x, modes([(r.uniform(900, 1900), 1.0, 90)], 0.06, 1.0, 0.3, int(r.integers(1 << 30))), a, 0.22 + 0.15 * a)
        a += 0.11 * (1 - a / 2.0) + 0.012
    q = _creak(r, 0.3, 300)
    put(x, q[:int(0.5 * SR)], 1.46, 0.9)
    return room(x[:n], 0.6, 4800, 0.18, 25372)[:n]


def close105(secs=1.9):
    """The gate goes down into the ground and the stones come together where it was."""
    r = np.random.default_rng(25381)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n + 2 * SR)
    g = np.clip(t / 0.10, 0, 1) * np.clip((0.95 - t) / 0.12, 0, 1)
    x[:n] += 3.4 * band(r.normal(size=n), 60, 700) * g * (0.5 + 0.5 * np.abs(band(r.normal(size=n), 14, 45)) * 4) + 0.9 * band(r.normal(size=n), 900, 3800) * g * (0.3 + 0.7 * np.abs(band(r.normal(size=n), 20, 70)) * 4)
    put(x, _iron(r, 0.8, 1.0, 0.8), 0.02, 0.8)
    for a in (0.30, 0.44, 0.57, 0.69, 0.79):
        put(x, _claw86(int(r.integers(1 << 30)), 0.8), a, 0.7), put(x, _thud(r, 1.6, 0.4), a, 1.1)
    put(x, _thud(r, 4.2, 0.6), 0.86, 1.5), put(x, modes([(71, 1.0, 5), (118, 0.7, 7), (243, 0.5, 12)], 0.9, 1.0, 0.1, 25382), 0.86, 1.6)
    return room(x[:n], 1.0, 3000, 0.28, 25383)[:n]


def open105(secs=1.7):
    """The gate lifts its latch by itself and swings."""
    r = np.random.default_rng(25391)
    n = int(SR * secs)
    x = np.zeros(n + 2 * SR)
    put(x, _iron(r, 1.0, 0.7, 1.55), 0.0, 1.0), put(x, _iron(r, 0.7, 0.6, 1.2), 0.07, 0.8), put(x, _hinge(r, 1.15, 330, 250, 1.0)[:int(1.15 * SR)], 0.20, 0.55), put(x, _wood(r, 1.0, 0.7, 0.4), 1.36, 1.0), put(x, _iron(r, 0.6, 0.5, 0.9), 1.37, 0.7)
    return room(x[:n], 0.9, 4200, 0.24, 25392)[:n]


def rise105(secs=1.2):
    """And up it comes again, out of the ground, dripping earth."""
    x = _bend(close105()[:int(0.84 * SR)].mean(1), int(0.70 * SR), 0.9, 1.5)[:int(0.70 * SR)]
    r = np.random.default_rng(25395)
    n = int(SR * secs)
    y = np.zeros(n + SR)
    put(y, x, 0.0, 0.9), put(y, _iron(r, 1.0, 0.8, 1.1), 0.52, 1.0), put(y, _thud(r, 2.0, 0.5), 0.52, 1.0)
    for i in range(26):
        put(y, modes([(r.uniform(500, 1500), 1.0, 120)], 0.05, 1.0, 0.8, 25396 + i), 0.55 + abs(r.normal(0, 0.18)), r.uniform(0.05, 0.25))
    return room(y[:n], 0.8, 4000, 0.22, 25399)[:n]


def toes105(secs=1.5):
    """Two pairs of toes wiggle in leather."""
    r = np.random.default_rng(25401)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i, a in enumerate((0.05, 0.47, 0.89)):
        for d in (0.0, 0.21):
            q = _creak(r, 0.12, 370 + 60 * (i % 2) + 180 * d)
            put(x, q[:int(0.34 * SR)], a + d, 1.0)
    return room(x[:n], 0.6, 6000, 0.12, 25402)[:n]


def climb105(secs=2.0):
    """Shoes on dry stone, one stone that rocks, breath."""
    r = np.random.default_rng(25411)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for a, g_ in ((0.08, 0.9), (0.42, 0.7), (0.72, 1.0), (1.14, 0.8), (1.50, 0.9)):
        put(x, _gravel84(r, 0.8, 0.4), a, g_), put(x, _claw86(int(r.integers(1 << 30)), 0.6), a + 0.05, 0.5 * g_)
    put(x, _wood(r, 0.8, 0.55, 0.3), 0.98, 0.8), put(x, _wood(r, 0.6, 0.6, 0.3), 1.06, 0.6)
    t = np.arange(n) / SR
    x[:n] += 0.7 * band(r.normal(size=n), 700, 2600) * (np.exp(-((t - 0.62) / 0.13) ** 2) + np.exp(-((t - 1.42) / 0.15) ** 2))
    return room(x[:n], 0.7, 4200, 0.16, 25412)[:n]


def many105(secs=2.4):
    """The same climb in every field there is, each a little later."""
    a = climb105().mean(1)
    r = np.random.default_rng(25421)
    n = int(SR * secs)
    y = np.zeros((n + 3 * SR, 2))
    for i in range(16):
        g_ = 1.0 / (1 + 0.32 * i)
        q, p = band(a, 90, 7000 / (1 + 0.35 * i)), r.uniform(0.15, 0.85)
        for c, w in ((0, 1 - p), (1, p)):
            k = int((0.02 + 0.115 * i) * SR)
            y[k:k + len(q), c] += q * g_ * w * 1.4
    y = y[:n]
    y[:, 0] *= np.linspace(0.6, 1.2, n)
    y[:, 1] *= np.linspace(0.6, 1.2, n)
    return y


def shoe105(secs=1.0):
    """A shoe that is not made for that foot: it scrapes, it squeaks, it goes in."""
    r = np.random.default_rng(25431)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n + SR)
    x[:n] += 1.5 * band(r.normal(size=n), 500, 3000) * np.exp(-((t - 0.30) / 0.12) ** 2)
    q = _creak(r, 0.22, 330)
    put(x, q[:int(0.5 * SR)], 0.34, 1.3), put(x, _thud(r, 2.2, 0.3), 0.66, 1.4), put(x, _wood(r, 0.7, 1.2, 0.2), 0.66, 0.7)
    return room(x[:n], 0.6, 5000, 0.13, 25432)[:n]


def blade105(secs=0.8):
    """One blade of grass turns round."""
    r = np.random.default_rng(25441)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 0.9 * band(r.normal(size=n), 2600, 9000) * np.exp(-((t - 0.30) / 0.15) ** 2)
    x += 0.35 * np.sin(2 * PI * np.cumsum(640 + 700 * np.clip(t / 0.5, 0, 1)) / SR) * np.exp(-((t - 0.30) / 0.14) ** 2)
    put(x, modes([(2350, 1.0, 26), (3760, 0.5, 40)], 0.30, 1.0, 0.2, 25442), 0.44, 0.45)
    return room(x, 0.7, 6500, 0.22, 25443)[:n]


def new105(secs=1.3):
    """New shoes: a clean little shine."""
    x = np.zeros(int(SR * secs))
    for i, k in enumerate((86, 93, 98)):
        put(x, _whist105(k, 0.10, 0.25, 25451 + i, 0.2), 0.02 + 0.06 * i, 0.5), put(x, modes([(440 * 2 ** ((k + 7 - 69) / 12), 1.0, 7), (440 * 2 ** ((k + 26 - 69) / 12), 0.4, 14)], 1.1, 1.0, 0.1, 25455 + i), 0.02 + 0.06 * i, 0.5)
    return room(x, 1.1, 8000, 0.26, 25459)[:int(SR * secs)]


def kick105(secs=2.4):
    """Her heels knock against his legs: she is enjoying this."""
    r = np.random.default_rng(25461)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i in range(6):
        a = 0.04 + 0.40 * i
        put(x, _thud(r, 1.7, 0.25), a, 1.2), put(x, band(r.normal(size=2600), 300, 2200) * np.linspace(1, 0, 2600) ** 2, a, 1.0 if i % 2 else 0.8), put(x, _wood(r, 0.35, 1.5, 0.15), a, 0.5)
    return room(x[:n], 0.6, 4200, 0.12, 25462)[:n]


def far105(secs=3.0):
    """The light is as far away as it was: the pitch rises and rises and never gets there."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k in range(7):
        u = (k + t * 0.55) % 7
        f = 70 * 2 ** (u * 0.86)
        x += np.sin(2 * PI * np.cumsum(f) / SR) * np.exp(-((u - 3.4) / 1.5) ** 2)
    x *= np.clip(t / 0.5, 0, 1) * np.clip((secs - t) / 0.25, 0, 1)
    return room(x, 1.2, 2600, 0.30, 25471)[:n]


def step105(secs=1.2):
    """My shoe goes into a print. It fits."""
    r = np.random.default_rng(25481)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _skin105(r, 1.9, 46), 0.0, 1.0), put(x, _thud(r, 3.0, 0.5), 0.0, 1.2), put(x, band(r.normal(size=9000), 200, 1500) * np.linspace(1, 0, 9000) ** 2, 0.0, 2.6)
    for i in range(14):
        put(x, modes([(r.uniform(400, 1300), 1.0, 130)], 0.05, 1.0, 0.8, 25482 + i), 0.10 + abs(r.normal(0, 0.16)), r.uniform(0.05, 0.22))
    return room(x[:n], 1.2, 1700, 0.34, 25499)[:n]


def sit105(secs=2.6):
    """A hill that has not moved for a very long time shuffles along to make room: roots let go, grass drags, a tired breath."""
    r = np.random.default_rng(25501)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n + SR)
    for a, w in ((0.62, 0.26), (1.14, 0.22)):
        x[:n] += (4.2 * band(r.normal(size=n), 70, 480) + 1.6 * band(r.normal(size=n), 1100, 5200)) * np.exp(-((t - a - w / 2) / (w * 0.55)) ** 2)
        for _ in range(16):
            put(x, modes([(r.uniform(350, 1100), 1.0, 70)], 0.08, 1.0, 0.7, int(r.integers(1 << 30))), a + r.uniform(0, w * 1.3), r.uniform(0.15, 0.5))
    v = np.exp(-((t - 0.24) / 0.20) ** 2)
    x[:n] += 1.5 * band(r.normal(size=n), 220, 900) * v + 0.30 * np.sin(2 * PI * np.cumsum(104 - 26 * t) / SR) * v
    return room(x[:n], 0.9, 2600, 0.24, 25502)[:n]


def pat105(secs=1.1):
    """Pat, pat. Here. Next to me."""
    r = np.random.default_rng(25511)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for a, g_ in ((0.03, 1.0), (0.42, 0.85)):
        put(x, _grass105(r, 0.7), a, g_), put(x, _skin105(r, 1.1, 66), a, g_)
    return room(x[:n], 0.9, 2600, 0.24, 25512)[:n]


def ears105(secs=0.9):
    """Two small hands take hold of a head by its ears."""
    r = np.random.default_rng(25521)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 2.0 * band(r.normal(size=n), 300, 2400) * (np.exp(-((t - 0.10) / 0.035) ** 2) + 0.8 * np.exp(-((t - 0.22) / 0.04) ** 2))
    put(x, _skin105(r, 0.7, 120), 0.09, 0.9), put(x, _skin105(r, 0.6, 135), 0.21, 0.9)
    return room(x, 0.6, 3600, 0.12, 25522)[:n]


def kitchen105(secs=12.0):
    """Home: the stove, a pot that simmers, a clock."""
    n = int(SR * (secs + 0.6))

    def one(r):
        x = 0.9 * band(r.normal(size=n), 60, 380) * (0.7 + 0.3 * _gust(r, n, 0.4))
        for _ in range(int(11 * secs)):
            put(x, band(r.normal(size=int(r.integers(80, 420))), 700, 5200), r.uniform(0, secs), r.uniform(0.1, 0.9) ** 2 * 2.2)
        for _ in range(int(9 * secs)):
            put(x, _drop(int(r.integers(1 << 30)), r.uniform(240, 520), 0.8), r.uniform(0, secs), r.uniform(0.10, 0.32))
        for i in range(int(secs * 2)):
            put(x, _wood(np.random.default_rng(25533 + i % 2), 0.5, 2.3 if i % 2 else 2.0, 0.12), 0.25 + 0.5 * i, 0.30)
        return x
    x = loop(wide(one, (25531, 25532)), 0.6)[:int(SR * secs)]
    return x


def soup105(secs=1.6):
    """A ladle against the rim of the pot, twice, and in it goes."""
    r = np.random.default_rng(25541)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _iron(r, 0.7, 0.9, 1.7), 0.02, 0.9), put(x, _iron(r, 0.6, 0.9, 1.75), 0.30, 0.8)
    q = _pour(r, 0.7, 0.6 * np.ones(int(SR * 0.7)))
    put(x, q if q.ndim == 1 else q.mean(1), 0.62, 0.8)
    return room(x[:n], 0.8, 5200, 0.2, 25542)[:n]


def lift105(secs=1.6):
    """Mom's steps on boards, going away."""
    r = np.random.default_rng(25551)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i, a in enumerate((0.05, 0.50, 0.95)):
        put(x, _wood(r, 1.0, 0.62, 0.3), a, 1.0 - 0.22 * i), put(x, _thud(r, 1.6, 0.3), a, 1.0 - 0.22 * i)
    q = _creak(r, 0.3, 150)
    put(x, q[:int(0.6 * SR)], 0.62, 0.35)
    return room(x[:n], 0.8, 3600, 0.22, 25552)[:n]


def down105(secs=0.7):
    """A shoe is put down on boards, next to the other."""
    r = np.random.default_rng(25561)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _wood(r, 1.0, 0.95, 0.3), 0.02, 1.0), put(x, _wood(r, 0.7, 1.15, 0.3), 0.07, 0.8), put(x, _thud(r, 1.8, 0.3), 0.02, 1.0)
    return room(x[:n], 0.7, 4200, 0.18, 25562)[:n]


def grow105(secs=2.4):
    """Something comes up between the floor boards: the wood complains, and then it is quite soft."""
    r = np.random.default_rng(25571)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for a, h in ((0.05, 135), (0.55, 170), (1.05, 220)):
        q = _creak(r, 0.35, h)
        put(x, q[:int(0.7 * SR)], a, 0.8)
    for _ in range(120):
        a = float(r.uniform(0.15, 2.0))
        put(x, band(r.normal(size=260), 1800, 8000) * np.linspace(1, 0, 260), a, r.uniform(0.2, 1.0) * (0.4 + 0.5 * a))
    return room(x[:n], 0.8, 4600, 0.2, 25572)[:n]


def none105(secs=3.2):
    """Where the door was: the room closes, like ears under water, and the clock has stopped."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(25581)
    x = np.zeros(n + 2 * SR)
    x[:n] += 0.9 * np.sin(2 * PI * np.cumsum(58 - 6 * np.clip(t / 2.5, 0, 1)) / SR) * np.clip(t / 0.03, 0, 1) * np.exp(-t * 1.0) + 0.45 * np.sin(2 * PI * 87.3 * t) * np.exp(-t * 1.5)
    x[:n] += 2.0 * band(r.normal(size=n), 120, 900) * np.exp(-t * 9)
    put(x, _reed(50, 2.6, 0.7, 0.3, 25582), 0.10, 0.30), put(x, _reed(51, 2.6, 0.7, 0.3, 25583), 0.10, 0.26)
    return room(x[:n], 1.6, 1600, 0.34, 25584)[:n]


SODSET105 = dict(tune105=(tune105, 0.7), low105=(low105, 0.7), dusk105=(dusk105, 0.5), walk105=(walk105, 0.6), run105=(run105, 0.65), deep105=(deep105, 0.65), turn105=(turn105, 0.65), sod105=(sod105, 0.8), curl105=(curl105, 0.7), close105=(close105, 0.85), open105=(open105, 0.75),
                 rise105=(rise105, 0.75), toes105=(toes105, 0.6), climb105=(climb105, 0.65), many105=(many105, 0.75), shoe105=(shoe105, 0.7), blade105=(blade105, 0.6), new105=(new105, 0.6), kick105=(kick105, 0.65), far105=(far105, 0.65), step105=(step105, 0.85), sit105=(sit105, 0.75),
                 pat105=(pat105, 0.75), ears105=(ears105, 0.65), kitchen105=(kitchen105, 0.5), soup105=(soup105, 0.65), lift105=(lift105, 0.65), down105=(down105, 0.7), grow105=(grow105, 0.65), none105=(none105, 0.8))


# ---------------------------------------------------------------- EP106: the good dog
WAG106 = 0.4833                                                 # one wag of his tail: the beat of everything
TUNE106 = ((67, 70, 74, 70), (72, 75, 79, 75), (74, 78, 81, 78), (79, 74, 70, 67), (67, 70, 74, 79), (77, 75, 72, 68), (74, 72, 69, 66), (67, 74, 67, None))
BASS106 = ((43, 50), (48, 55), (50, 57), (43, 50), (43, 50), (44, 51), (50, 45), (43, 38))


def _tail106(r, force, side=0):
    """A long tail, thumping on trodden grass."""
    n = int(SR * 0.32)
    t = np.arange(n) / SR
    x = 5.5 * band(r.normal(size=n), 85, 380) * np.exp(-t * 34) + 1.5 * band(r.normal(size=n), 1500, 6500) * np.clip(t / 0.02, 0, 1) * np.exp(-t * 22)
    x += 0.9 * np.sin(2 * PI * (82 + 8 * side) * t * (1 + 0.2 * np.exp(-t * 40))) * np.exp(-t * 26)
    return force * x


def tune106(secs=15.6):
    """Eight bars of four wags from 0.02: a clarinet out for a walk, a plucked bass, and the tail keeps time."""
    n = int(SR * secs)
    x, r = np.zeros(n + 4 * SR), np.random.default_rng(25600)
    q = WAG106
    for i, bar in enumerate(TUNE106):
        for j, k in enumerate(bar):
            at = 0.02 + (4 * i + j) * q
            if k:
                put(x, _clar96(k, 0.40 if j % 2 else 0.30, 0.9 if j in (0, 2) else 0.66, 25610 + 4 * i + j, 0.45), at, 0.46)
            put(x, _tail106(r, 0.9 if j % 2 else 0.6, j % 2), at, 0.30)
            put(x, _pizz78((62, 63, 66, 62, 62, 63, 60, 62)[i] + (0, 5)[j // 2], 0.6, 25660 + 4 * i + j), at + q / 2, 0.24)
        for j, k in enumerate(BASS106[i]):
            put(x, _pluck98(k, 0.85, 0.9, 25700 + 2 * i + j), 0.02 + (4 * i + 2 * j) * q, 0.62)
    return room(band(x, 40, 8200)[:n], 1.2, 3600, 0.22, 25720)[:n]


def low106(secs=15.0):
    """Four slow bars of 3.6 s: the clarinet at the bottom of its range, the bass bowed. Nobody keeps time."""
    n = int(SR * secs)
    x = np.zeros(n + 5 * SR)
    for i, (b, notes) in enumerate((((31, 43), (55, 58)), ((32, 44), (56, 55)), ((31, 43), (50, 54)), ((26, 38), (54, 50)))):
        for k in b:
            put(x, _bow91(k, 3.7, 0.9, 25740 + i + k, 0.5), 0.02 + 3.6 * i, 0.30)
        put(x, _clar96(notes[0], 1.6, 0.7, 25790 + i, 0.9), 0.02 + 3.6 * i + 0.8, 0.30), put(x, _clar96(notes[1], 1.2, 0.5, 25796 + i, 0.9), 0.02 + 3.6 * i + 2.3, 0.26)
    return room(band(x, 36, 4200)[:n], 2.1, 2000, 0.36, 25805)[:n]


def night106(secs=13.0):
    """The hill at night: crickets in the grass, wind over the ridge, a sheep that turns over in its sleep."""
    def one(r):
        n = int(SR * (secs + 0.6))
        x = 0.20 * _leaves_(r, n, 1300, 5200) + 0.55 * band(r.normal(size=n), 80, 360) * _gust(r, n, 0.35)
        t = np.arange(n) / SR
        for hz, rate, g in ((4180, 2.3, 0.030), (4620, 1.7, 0.022), (3890, 2.9, 0.016)):
            ph = r.uniform(0, 6)
            x += g * np.sin(2 * PI * hz * t) * np.clip(np.sin(2 * PI * rate * t + ph) * 3 - 1.2, 0, 1) * (0.6 + 0.4 * np.sin(2 * PI * 31 * t))
        put(x, _baa105(r, 0.055, 250 * r.uniform(0.98, 1.02)), 6.4, 1.0)
        return x
    return loop(wide(one, (25811, 25812)), 0.6)[:int(SR * secs)]


def tail106(secs=3.866):
    """Eight wags, close by."""
    r = np.random.default_rng(25821)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i in range(16):
        put(x, _tail106(r, (1.0 if i % 2 else 0.72) * r.uniform(0.9, 1.1), i % 2), 0.01 + i * WAG106 / 2, 1.0)
    x[:SR] += x[n:n + SR]
    return np.stack([x[:n], 0.86 * np.roll(x[:n], 90)], 1)


def pant106(secs=3.2):
    """A happy dog with his mouth open."""
    r = np.random.default_rng(25831)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i in range(20):
        k = int(SR * 0.13)
        t = np.arange(k) / k
        a = np.sin(PI * t) ** 1.3
        s = band(r.normal(size=k + 800), 900 if i % 2 else 600, 4300 if i % 2 else 2700)[:k]
        put(x, s * a * (1.0 if i % 2 else 0.75) * r.uniform(0.85, 1.1), 0.01 + i * secs / 20, 1.0)
    x[:SR] += x[n:n + SR]
    return np.stack([x[:n], 0.9 * np.roll(x[:n], 60)], 1)


def wolf106(secs=3.0):
    """Something very large breathes out through its nose, and does not hurry."""
    r = np.random.default_rng(25841)
    n = int(SR * secs)
    t = np.arange(n) / SR
    a = np.clip(t / 0.5, 0, 1) * np.clip((secs - t) / 1.2, 0, 1)
    pulse = 0.55 + 0.45 * np.sign(np.sin(2 * PI * np.cumsum(23 + 5 * np.sin(2 * PI * 0.4 * t)) / SR)) * 0.5
    x = 7.0 * band(r.normal(size=n), 70, 260) * a * pulse + 1.6 * band(r.normal(size=n), 420, 1500) * a ** 2 * (0.4 + 0.6 * np.sin(PI * np.clip(t / secs, 0, 1)))
    return room(x, 1.4, 1400, 0.30, 25842)[:n]


def crowd106(secs=5.8):
    """A whole town running uphill in its pyjamas: boots, breath, and somebody's pan."""
    def one(r):
        n = int(SR * secs)
        x = np.zeros(n + SR)
        for k in range(11):                                     # eleven pairs of feet
            ev, at, g = r.uniform(0.27, 0.36), r.uniform(0, 0.3), r.uniform(0.35, 1.0)
            while at < secs - 0.02:
                put(x, _grass105(r, g * r.uniform(0.8, 1.1), 0.8), at, 0.5)
                at += ev * r.uniform(0.95, 1.05)
        for at in np.arange(0.4, secs - 0.3, 0.83):             # tin on tin
            put(x, _iron(r, r.uniform(0.25, 0.5), 0.5, r.uniform(0.8, 1.5)), at + r.uniform(-0.1, 0.1), 0.30)
        x[:SR] += x[n:n + SR]
        return x[:n]
    return wide(one, (25851, 25852))


def light106(secs=1.4):
    """One window after the other."""
    r = np.random.default_rng(25861)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i in range(15):
        at = 0.03 + 0.85 * (i / 15) ** 0.8 + r.uniform(0, 0.02)
        put(x, _wood(r, 0.45, 1.5 + 0.02 * i, 0.12), at, 0.7), put(x, _vibe98((67, 70, 74, 79, 82)[i % 5] + 12 * (i // 8), 0.5, 0.35, 25862 + i), at + 0.01, 0.5)
    return room(x[:n], 0.9, 5200, 0.25, 25880)[:n]


def pan106(secs=1.6):
    """A frying pan with a point to make."""
    r = np.random.default_rng(25885)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, modes([(311, 1.0, 3.6), (742, 0.75, 4.6), (1190, 0.5, 6), (1835, 0.42, 8), (2710, 0.28, 11), (3960, 0.18, 15)], secs - 0.05, 1.0, 0.35, 25886), 0.02, 1.0), put(x, _thud(r, 0.8, 0.3), 0.02, 0.8)
    return room(x[:n], 0.7, 5200, 0.18, 25887)[:n]


def broom106(secs=0.9):
    """Straw through the air."""
    r = np.random.default_rng(25891)
    n = int(SR * secs)
    v = np.arange(n) / n
    x = band(r.normal(size=n), 700, 5200) * np.sin(PI * np.clip(v * 1.25, 0, 1)) ** 2.2 + 0.7 * band(r.normal(size=n), 220, 900) * np.sin(PI * np.clip(v * 1.3, 0, 1)) ** 3
    for _ in range(26):
        put(x, band(r.normal(size=260), 2600, 9000) * np.linspace(1, 0, 260), float(np.clip(r.normal(0.38, 0.13), 0.02, 0.8)), r.uniform(0.3, 1.2))
    return np.stack([x[:n], np.roll(x[:n], 160) * 0.85], 1)


def racket106(secs=1.1):
    """One tennis racket: poing."""
    r = np.random.default_rng(25895)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 392 * (1 + 0.10 * np.exp(-t * 14) + 0.018 * np.sin(2 * PI * 9 * t) * np.exp(-t * 3))
    p = 2 * PI * np.cumsum(f) / SR
    x = (np.sin(p) + 0.6 * np.sin(2.02 * p) + 0.42 * np.sin(3.05 * p) + 0.25 * np.sin(5.1 * p)) * np.exp(-t * 6.5) + 1.6 * band(r.normal(size=n), 700, 3000) * np.exp(-t * 70)
    return room(x, 0.7, 5200, 0.16, 25896)[:n]


def bite106(secs=0.9):
    """A sausage, taken very politely, and gone."""
    r = np.random.default_rng(25901)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    put(x, _squash(r, 0.20, 0.8), 0.02, 0.9), put(x, _crust(r, 0.8, 0.16), 0.03, 0.9)
    for at, g in ((0.30, 0.55), (0.50, 0.5), (0.68, 0.4)):
        put(x, _squash(r, 0.14, 0.6), at, g), put(x, _wood(r, 0.3, 1.7, 0.08), at + 0.01, 0.5)
    return np.stack([x[:n], np.roll(x[:n], 40)], 1)


def flower106(secs=1.9):
    """A flower behind an ear."""
    n = int(SR * secs)
    x = np.zeros(n + 2 * SR)
    for i, k in enumerate((74, 79, 82, 86)):
        put(x, _vibe98(k, 1.3, 0.55, 25905 + i), 0.02 + 0.085 * i, 0.7)
    return room(x[:n], 1.3, 6200, 0.30, 25910)[:n]


def tap106(secs=0.7):
    """A finger against a sheep's front tooth, twice (0.02 and 0.404)."""
    r = np.random.default_rng(25915)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for at in (0.02, 0.404):
        put(x, _tooth104(1750, 0.9, 25916 + int(10 * at), 0.18), at, 1.0), put(x, _wood(r, 0.5, 1.6, 0.12), at, 0.8)
    return room(x[:n], 0.6, 5200, 0.14, 25919)[:n]


def baker106(secs=4.72):
    """Tired boots on a sandy path, and a lantern that squeaks on its handle."""
    r = np.random.default_rng(25921)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i in range(8):
        at = 0.02 + i * 0.59
        put(x, _gravel84(r, 0.8 if i % 2 else 0.66, 0.34), at, 0.9), put(x, _thud(r, 0.7, 0.3), at, 0.8)
        put(x, _hinge(r, 0.20, 1180 if i % 2 else 1010, 1260 if i % 2 else 930, 0.5), at + 0.24, 0.30)
    x[:SR] += x[n:n + SR]
    return room(np.concatenate([x[:n], x[:SR]]), 0.7, 3600, 0.14, 25922)[:n]


def pat106(secs=3.14):
    """A small hand on a thick coat, four times."""
    r = np.random.default_rng(25931)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i in range(4):
        k = int(SR * 0.42)
        t = np.arange(k) / SR
        put(x, 3.0 * band(r.normal(size=k), 130, 700) * np.exp(-t * 24) + 0.75 * band(r.normal(size=k), 1100, 4200) * np.clip(t / 0.08, 0, 1) * np.exp(-t * 9), 0.03 + i * 0.785, r.uniform(0.85, 1.05))
    x[:SR] += x[n:n + SR]
    return np.stack([x[:n], np.roll(x[:n], 70) * 0.9], 1)


def stop106(secs=2.4):
    """The tail stops."""
    r = np.random.default_rng(25941)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.sin(2 * PI * np.cumsum(58 * (1 + 0.35 * np.exp(-t * 7))) / SR) * np.exp(-t * 1.9) + 0.5 * np.sin(2 * PI * 87 * t) * np.exp(-t * 2.6)
    put(x, _tail106(r, 1.0), 0.0, 1.0)
    return room(x[:n], 1.4, 900, 0.30, 25942)[:n]


def ear106(secs=0.7):
    """An ear stands up."""
    r = np.random.default_rng(25951)
    n = int(SR * secs)
    v = np.arange(n) / n
    x = 0.8 * band(r.normal(size=n), 900, 5200) * np.exp(-((v - 0.12) / 0.07) ** 2)
    put(x, _pizz78(74, 0.9, 25952), 0.10, 0.9), put(x, _pizz78(75, 0.6, 25953), 0.10, 0.6)
    return room(x[:n], 0.8, 4200, 0.22, 25954)[:n]


def sheep106(secs=3.0):
    """A whole flock takes one step back."""
    r = np.random.default_rng(25961)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for i in range(26):
        put(x, _grass105(r, r.uniform(0.4, 0.9), 0.7), float(np.clip(r.normal(0.55, 0.25), 0.02, 1.6)), 0.5)
    put(x, _baa105(r, 0.55, 292, 0.8), 1.15, 1.0), put(x, _baa105(r, 0.30, 236, 0.9), 1.75, 1.0)
    return room(x[:n], 1.0, 3200, 0.24, 25962)[:n]


GOODSET106 = dict(tune106=(tune106, 0.70), low106=(low106, 0.70), night106=(night106, 0.45), tail106=(tail106, 0.65), pant106=(pant106, 0.45), wolf106=(wolf106, 0.70), crowd106=(crowd106, 0.72), light106=(light106, 0.60), pan106=(pan106, 0.72),
                  broom106=(broom106, 0.60), racket106=(racket106, 0.66), bite106=(bite106, 0.65), flower106=(flower106, 0.55), tap106=(tap106, 0.62), baker106=(baker106, 0.60), pat106=(pat106, 0.55), stop106=(stop106, 0.80), ear106=(ear106, 0.55), sheep106=(sheep106, 0.60))


# ---------------------------------------------------------------- EP107: the crooked man
LIMP107 = (0.42, 0.42, 0.54)                                    # his waltz: the third beat always comes late
TUNE107 = ((69, 72, 76), (77, 76, 74), (72, 71, 69), (68, None, 64), (69, 72, 76), (81, 79, 77), (76, 74, 71), (69, None, None), (74, 77, 81), (79, 77, 76), (74, 72, 71), (76, None, 64))
CHRD107 = ((45, 60, 64), (50, 62, 65), (45, 60, 64), (40, 62, 68), (45, 60, 64), (41, 60, 65), (40, 62, 68), (45, 60, 64), (50, 62, 65), (43, 62, 65), (47, 62, 65), (40, 62, 68))


def _toy107(midi, secs, force, seed):
    """A toy piano: a hammer on a steel rod, a little too high, a wooden box."""
    r = np.random.default_rng(seed)
    f = 440 * 2 ** ((midi - 69) / 12) * r.uniform(1.001, 1.007)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k, g, d in ((1.0, 1.0, 4.2), (2.76, 0.42, 7.5), (5.40, 0.20, 13.0), (8.93, 0.10, 22.0)):
        if f * k < 15000:
            x += g * np.sin(2 * PI * f * k * t) * np.exp(-t * d)
    x += 1.6 * band(r.normal(size=n), 900, 3200) * np.exp(-t * 95)
    return force * x * np.clip(t / 0.0015, 0, 1)


def _sag107(x, sway, seed=0):
    """The whole band stands on a slope: the pitch sags and comes back. sway: list of (from, until, how deep in semitones)."""
    n = len(x)
    t = np.arange(n) / SR
    k = np.zeros(n)
    for a, b, d in sway:
        u = np.clip((t - a) / (b - a), 0, 1)
        k -= d * np.sin(PI * u) ** 2
    rate = 2 ** (k / 12)
    at = np.cumsum(rate)
    at *= (n - 1) / at[-1]                                      # it starts and ends where it did
    return np.interp(at, np.arange(n), x)


def tune107(secs=16.56):
    """Twelve bars of a waltz that limps, from 0.02: toy piano, an old accordion going oom and pah, a bassoon that would like to help."""
    n = int(SR * secs)
    x, bar = np.zeros(n + 4 * SR), sum(LIMP107)
    for i in range(12):
        t0 = 0.02 + i * bar
        b, c, d = CHRD107[i]
        put(x, _pizz78(b, 1.0, 26000 + i), t0, 0.62), put(x, _basson97(b if b > 42 else b + 12, 0.34, 0.8, 26020 + i), t0, 0.26)
        for j in (1, 2):
            at = t0 + sum(LIMP107[:j])
            for m_ in (c, d):
                put(x, _reed(m_, 0.20 if j == 1 else 0.30, 0.7, 0.8, 26040 + 4 * i + j + m_), at, 0.13)
        for j, k in enumerate(TUNE107[i]):
            if k:
                put(x, _toy107(k + 12, 1.1, (1.0, 0.72, 0.82)[j], 26200 + 3 * i + j), t0 + sum(LIMP107[:j]), 0.34)
    y = _sag107(x[:n + SR], ((2.9, 5.4, 0.55), (8.3, 9.9, 0.35), (13.6, 15.9, 0.80)))
    return room(band(y, 40, 9000)[:n], 1.1, 3800, 0.20, 26260)[:n]


def low107(secs=15.2):
    """Four slow bars of 3.7 s: the accordion holds two notes that lean on each other, the bass goes down a step, the toy piano forgets the end."""
    n = int(SR * secs)
    x = np.zeros(n + 5 * SR)
    for i, (b, c, d, k) in enumerate(((33, 57, 64, 88), (32, 56, 62, 86), (29, 57, 65, 81), (28, 56, 62, 80))):
        put(x, _bow91(b, 3.8, 0.9, 26270 + i, 0.5), 0.02 + 3.7 * i, 0.40)
        put(x, _reed(c, 3.3, 0.5, 0.45, 26280 + i), 0.02 + 3.7 * i, 0.12), put(x, _reed(d, 2.6, 0.45, 0.45, 26290 + i), 0.72 + 3.7 * i, 0.10)
        put(x, _toy107(k, 1.8, 0.7, 26300 + i), 1.30 + 3.7 * i, 0.20), put(x, _toy107(k - 5, 1.8, 0.5, 26310 + i), 2.60 + 3.7 * i, 0.18)
    y = _sag107(x[:n + SR], ((1.0, 4.2, 0.6), (5.0, 8.0, 0.7), (9.0, 11.6, 0.6), (12.0, 15.0, 0.9)))
    return room(band(y, 34, 5600)[:n], 2.1, 2200, 0.34, 26320)[:n]


def _timber107(r, secs, hz0, hz1, force=1.0, rate=1.0):
    """A big wooden frame gives way: groans that slide, and nails."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    u = t / secs
    x = np.zeros(n)
    at, d = 0.0, 0.030
    while at < secs - 0.06:                                     # stick and slip
        v = at / secs
        hz = hz0 + (hz1 - hz0) * v
        put(x, modes([(hz, 1.0, 26), (hz * 2.12, 0.6, 38), (hz * 3.9, 0.30, 60), (hz * 6.3, 0.14, 90)], 0.22, r.uniform(0.4, 1.0), 0.2, int(r.integers(1 << 30))), at, 0.55 * math_sin(PI * min(1.0, v + 0.08)) + 0.10)
        d = float(np.clip(d * r.uniform(0.80, 1.25), 0.012, 0.055))
        at += d / rate
    x += 0.9 * band(r.normal(size=n), 45, 210) * np.sin(PI * u) ** 1.2 * (0.6 + 0.4 * np.sin(2 * PI * 5.5 * t + 1))
    for _ in range(int(3 * secs)):
        put(x, _wood(r, r.uniform(0.15, 0.5), r.uniform(0.7, 1.5)), r.uniform(0.05, max(0.1, secs - 0.35)), 0.6)
    return force * x


def creak107(secs=1.6):
    """The world leans over, slowly."""
    r = np.random.default_rng(26331)
    return inside(_timber107(r, secs, 150, 215, 1.0, 0.8), secs + 0.4, 3400, 0.20, 26332)


def snap107(secs=0.7):
    """And back it goes."""
    r = np.random.default_rng(26341)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 2.6 * band(r.normal(size=n), 500, 3800) * np.exp(-((t - 0.10) / 0.055) ** 2)
    put(x, _wood(r, 1.0, 0.75), 0.17, 1.3), put(x, _wood(r, 0.7, 1.25), 0.225, 0.8)
    return inside(x, secs, 4600, 0.18, 26342)


def straw107(secs=0.55):
    """A straw hat comes off."""
    r = np.random.default_rng(26351)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 1.5 * band(r.normal(size=n), 1400, 7000) * (np.exp(-((t - 0.08) / 0.04) ** 2) + 0.7 * np.exp(-((t - 0.30) / 0.07) ** 2))
    put(x, _straws(r, 0.4, 110, 0.8), 0.04, 0.7)
    return inside(x, secs, 6000, 0.08, 26352)


def coin107(secs=1.3):
    """A bent coin: it rings, but not round."""
    r = np.random.default_rng(26361)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f, g, d in ((3120, 1.0, 5.0), (3204, 0.8, 5.5), (5180, 0.5, 8.0), (7420, 0.35, 12.0), (1490, 0.25, 7.0)):
        x += g * np.sin(2 * PI * f * t + r.uniform(0, 6)) * np.exp(-t * d) * (1 + 0.35 * np.sin(2 * PI * 7 * t))
    x += 1.2 * band(r.normal(size=n), 2500, 9000) * np.exp(-t * 120)
    return inside(x, secs, 7000, 0.10, 26362)


def bubble107(secs=0.6):
    """The bubble in the level finds its place."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for at, hz, g in ((0.03, 520, 0.6), (0.15, 640, 0.8), (0.29, 860, 1.0)):
        m = int(SR * 0.12)
        t = np.arange(m) / SR
        put(x, np.sin(2 * PI * np.cumsum(hz * (1 + 1.6 * t / 0.12)) / SR) * np.sin(PI * t / 0.12) ** 0.7 * np.exp(-t * 14), at, g)
    return inside(x[:n], secs, 5200, 0.12, 26371)


def peas107(secs=2.4):
    """Peas roll down a table, one after the other, and off."""
    r = np.random.default_rng(26381)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    t = np.arange(n) / SR
    x[:n] += 0.35 * band(r.normal(size=n), 300, 1500) * (0.5 + 0.5 * np.sin(2 * PI * 23 * t)) * np.clip(t / 0.2, 0, 1) * np.clip((1.9 - t) / 0.4, 0, 1)
    for i in range(11):
        at = 0.22 + 0.165 * i + r.uniform(-0.05, 0.05)
        for k, g in ((0.0, 1.0), (0.13, 0.5), (0.21, 0.25), (0.26, 0.12)):
            put(x, modes([(1240 * r.uniform(0.9, 1.15), 1.0, 85), (2900, 0.4, 120), (410, 0.5, 70)], 0.08, 1.0, 0.4, int(r.integers(1 << 30))), at + k, g * r.uniform(0.6, 1.0))
    return inside(x[:n], secs, 5200, 0.15, 26382)


def groan107(secs=2.6):
    """The whole house."""
    r = np.random.default_rng(26391)
    x = np.zeros(int(SR * (secs + 0.5)))
    put(x, _timber107(r, secs, 92, 62, 1.0, 0.6), 0.0, 1.0), put(x, _timber107(r, secs * 0.7, 190, 150, 0.6, 0.9), 0.3, 0.6)
    for at in (0.55, 1.35, 1.9):                                # cups in a cupboard
        for k in range(4):
            put(x, _dish100(int(r.integers(84, 94)), 0.4, 0.4, 26400 + k + int(at * 100)), at + 0.05 * k * r.uniform(0.6, 1.4), 0.16)
    return inside(x, secs + 0.4, 2600, 0.30, 26410)


def blink107(secs=0.35):
    """The coat rack blinks."""
    r = np.random.default_rng(26421)
    x = np.zeros(int(SR * secs))
    put(x, _wood(r, 1.0, 1.55), 0.01, 1.0), put(x, _wood(r, 0.9, 1.75), 0.15, 0.9)
    return inside(x, secs, 5200, 0.18, 26422)


def roll107(secs=2.2):
    """Everything turns by thirty degrees and he does not."""
    r = np.random.default_rng(26431)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = _timber107(r, secs, 120, 205, 0.8, 1.1)[:n]
    f = 70 * 2 ** (1.1 * np.clip(t / 1.5, 0, 1))
    x += 0.9 * np.sin(2 * PI * np.cumsum(f) / SR) * np.sin(PI * np.clip(t / 1.7, 0, 1)) ** 1.3
    x += 1.4 * band(r.normal(size=n), 180, 900) * np.sin(PI * np.clip(t / 1.6, 0, 1)) ** 2
    put(x, _wood(r, 1.0, 0.62), 1.62, 1.5), put(x, _toy107(93, 0.5, 1.0, 26433), 1.66, 0.5)
    return inside(x, secs, 3600, 0.24, 26432)


def tug107(secs=0.6):
    """He straightens his coat: cloth, twice."""
    r = np.random.default_rng(26441)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 2.2 * band(r.normal(size=n), 250, 2600) * (np.exp(-((t - 0.09) / 0.035) ** 2) + 0.8 * np.exp(-((t - 0.31) / 0.045) ** 2))
    return inside(x, secs + 0.05, 3600, 0.12, 26442)


def frame107(secs=0.9):
    """A picture is put straight: the frame scrapes on the wallpaper, and there."""
    r = np.random.default_rng(26451)
    n = int(SR * secs)
    x = np.zeros(n)
    put(x, _drag90(r, 0.34, 500, 2400, 30), 0.02, 0.9), put(x, _wood(r, 1.0, 1.05), 0.40, 1.3), put(x, _toy107(88, 0.5, 1.0, 26453), 0.42, 0.35)
    return inside(x, secs, 4200, 0.18, 26452)


def limp107(secs=2.76):
    """His walk, in three-four time: heel, sole, and the third one late. Two bars, loops."""
    r = np.random.default_rng(26461)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    for b in range(2):
        for j in range(3):
            at = 0.01 + b * sum(LIMP107) + sum(LIMP107[:j])
            put(x, _step101(r, (1.0, 0.7, 0.85)[j], (0.9, 0.5, 0.7)[j]), at, 1.0)
            put(x, _gravel84(r, 0.5, 0.20), at + 0.02, 0.7)
    x[:SR] += x[n:n + SR]
    return np.stack([x[:n], 0.86 * np.roll(x[:n], 110)], 1)


def cat107(secs=0.95):
    """A meow that slides off."""
    x = np.zeros(int(SR * secs))
    put(x, _mew89(0.80, 560, 900, 420, 26471, 0.15), 0.02, 1.0)
    return inside(x, secs, 5200, 0.14, 26472)


def mouse107(secs=0.6):
    """The mouse would like to be mentioned."""
    n = int(SR * secs)
    x = np.zeros(n)
    for at, f0, f1, d in ((0.03, 3000, 4300, 0.09), (0.17, 4200, 2700, 0.13)):
        m = int(SR * d)
        u = np.arange(m) / m
        put(x, np.sin(2 * PI * np.cumsum(f0 + (f1 - f0) * u) / SR) * np.sin(PI * u) ** 0.8 * (1 + 0.3 * np.sin(2 * PI * 60 * u * d)), at, 0.8)
    return inside(x, secs + 0.05, 7000, 0.10, 26481)


def heave107(secs=2.4):
    """Three people against one house: boots dig in, boards complain, and it stops with a jolt at 1.62."""
    r = np.random.default_rng(26491)
    x = np.zeros(int(SR * (secs + 0.5)))
    put(x, _timber107(r, 1.62, 78, 118, 1.0, 0.8), 0.0, 1.0)
    for i in range(6):
        put(x, _gravel84(r, 0.8, 0.30), 0.05 + 0.26 * i + r.uniform(-0.04, 0.04), 0.8)
    put(x, _thud(r, 1.0, 0.5), 1.62, 3.0), put(x, _wood(r, 1.0, 0.55), 1.63, 1.8)
    for k in range(5):
        put(x, _dish100(int(r.integers(82, 94)), 0.5, 0.4, 26500 + k), 1.66 + 0.06 * k, 0.16)
    return inside(x, secs, 2900, 0.26, 26510)


def jump107(secs=1.2):
    """Three pairs of shoes land on a crooked floor."""
    r = np.random.default_rng(26521)
    x = np.zeros(int(SR * secs))
    for i, at in enumerate((0.01, 0.045, 0.085)):
        put(x, _thud(r, 1.0, 0.5), at, 2.6), put(x, _wood(r, 1.0, (0.6, 0.8, 0.95)[i]), at, 1.5)
    for k in range(7):
        put(x, _dish100(int(r.integers(80, 94)), 0.5, 0.5, 26530 + k), 0.10 + 0.05 * k * r.uniform(0.7, 1.3), 0.18)
    put(x, _timber107(r, 0.6, 110, 90, 0.7, 1.0), 0.18, 0.8)
    return inside(x, secs, 3200, 0.24, 26540)


def fall107(secs=3.4):
    """A house falls over: it groans, it thinks about it, it goes; the ground at 1.18."""
    r = np.random.default_rng(26551)
    n = int(SR * secs)
    x = np.zeros(n + SR)
    t = np.arange(n) / SR
    put(x, _timber107(r, 1.15, 88, 170, 1.0, 1.3), 0.0, 0.9)
    x[:n] += 1.6 * band(r.normal(size=n), 120, 900) * np.clip(t / 1.15, 0, 1) ** 2.5 * (t < 1.18)
    for f, g, d in ((38, 1.0, 3.6), (57, 0.8, 5.0), (91, 0.6, 8.0)):
        m = int(SR * 1.6)
        q = np.arange(m) / SR
        put(x, np.sin(2 * PI * f * q * (1 + 0.15 * np.exp(-q * 20))) * np.exp(-q * d), 1.18, 2.6 * g)
    m = int(SR * 1.2)
    q = np.arange(m) / SR
    put(x, band(r.normal(size=m), 90, 2600) * np.exp(-q * 6.5), 1.18, 4.2)
    for i in range(26):
        put(x, _wood(r, r.uniform(0.3, 1.0), r.uniform(0.6, 1.7)), 1.20 + abs(r.normal()) * 0.55, 0.9)
    for k in range(9):
        put(x, _dish100(int(r.integers(80, 95)), 0.5, 0.5, 26560 + k), 1.24 + 0.11 * k * r.uniform(0.6, 1.4), 0.16)
    put(x, _toy107(81, 0.9, 0.8, 26575), 2.72, 0.30)            # the last thing on the last shelf
    return room(x[:n], secs, 2600, 0.24, 26580)[:n]


def plank107(secs=1.5):
    """A long man, balanced on one shoe, wobbles (0 to .5) and comes down like a plank (1.02)."""
    r = np.random.default_rng(26591)
    n = int(SR * secs)
    x = np.zeros(n)
    m = int(SR * 0.95)
    q = np.arange(m) / SR
    put(x, np.sin(2 * PI * np.cumsum(330 * 2 ** (-1.1 * q / 0.95) * (1 + 0.10 * np.sin(2 * PI * 8.5 * q))) / SR) * np.sin(PI * q / 0.95) ** 0.6, 0.05, 0.42)      # a saw blade, sort of
    put(x, _thud(r, 1.0, 0.45), 1.02, 2.8), put(x, _wood(r, 1.0, 0.68), 1.02, 1.8), put(x, _wood(r, 0.6, 0.72), 1.15, 1.0)
    return inside(x, secs, 3600, 0.24, 26592)


def slide107(secs=1.3):
    """Something long comes out through a door, feet first."""
    r = np.random.default_rng(26601)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 2.0 * band(r.normal(size=n), 260, 2300) * np.clip(t / 0.05, 0, 1) * np.exp(-t * 2.6) * (0.7 + 0.3 * np.sin(2 * PI * 17 * t))
    put(x, _wood(r, 0.8, 0.8), 0.12, 0.8), put(x, _thud(r, 0.6, 0.4), 0.46, 2.0), put(x, _fallen99(r, 0.5, 0.8), 0.50, 0.9)
    return inside(x, secs, 3400, 0.14, 26602)


def up107(secs=0.9):
    """And up again, to thirty degrees exactly."""
    r = np.random.default_rng(26611)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 150 * 2 ** (1.6 * np.clip(t / 0.22, 0, 1)) * (1 + 0.07 * np.sin(2 * PI * 13 * t) * np.exp(-t * 5))
    x = np.sin(2 * PI * np.cumsum(f) / SR) * np.exp(-np.maximum(0, t - 0.16) * 7) * np.clip(t / 0.01, 0, 1) * 0.8
    x += 1.6 * band(r.normal(size=n), 300, 2600) * np.exp(-((t - 0.10) / 0.06) ** 2)
    put(x, _wood(r, 0.9, 1.0), 0.24, 1.0)
    return inside(x, secs, 4000, 0.14, 26612)


def thumb107(secs=0.7):
    """He takes our measure: click, click, click."""
    r = np.random.default_rng(26621)
    x = np.zeros(int(SR * secs))
    for i, at in enumerate((0.02, 0.17, 0.30, 0.41)):
        put(x, _wood(r, 0.8, 1.7 + 0.12 * i), at, 0.9), put(x, _toy107(93 + 2 * i, 0.3, 0.5, 26623 + i), at, 0.25)
    return inside(x, secs, 5200, 0.14, 26630)


CROOKSET107 = dict(tune107=(tune107, 0.70), low107=(low107, 0.70), creak107=(creak107, 0.66), snap107=(snap107, 0.70), straw107=(straw107, 0.55), coin107=(coin107, 0.60), bubble107=(bubble107, 0.55), peas107=(peas107, 0.62), groan107=(groan107, 0.72),
                   blink107=(blink107, 0.55), roll107=(roll107, 0.74), tug107=(tug107, 0.60), frame107=(frame107, 0.68), limp107=(limp107, 0.60), cat107=(cat107, 0.60), mouse107=(mouse107, 0.50), heave107=(heave107, 0.76), jump107=(jump107, 0.80),
                   fall107=(fall107, 0.86), plank107=(plank107, 0.76), slide107=(slide107, 0.66), up107=(up107, 0.66), thumb107=(thumb107, 0.55))


# ---------------------------------------------------------------- EP108: a real heart
BEAT108 = 0.75708                                               # so long lies between two beats of a heart that is worried
TUNE108 = ((74, None, 78), (81, None, 78), (79, None, 76), (73, None, None), (74, None, 78), (83, None, 81), (79, 78, 76), (74, None, None), (81, None, 78), (74, None, None))
CHRD108 = ((50, 66, 69), (47, 66, 69), (52, 67, 71), (45, 64, 67), (50, 66, 69), (43, 62, 71), (45, 64, 67), (50, 66, 69), (47, 62, 66), (50, 62, 66))


def _kal108(midi, secs, force, seed):
    """A thumb piano: a steel tongue over a hole in a wooden box, and the nail that leaves it."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 440 * 2 ** ((midi - 69) / 12) * r.uniform(0.9985, 1.0015)
    x = np.sin(2 * PI * f * t * (1 + 0.002 * np.exp(-t * 30))) * np.exp(-t * 3.0) + 0.24 * np.sin(2 * PI * 2.01 * f * t) * np.exp(-t * 6) + 0.16 * np.sin(2 * PI * 5.43 * f * t) * np.exp(-t * 26)
    x += 0.09 * np.sign(np.sin(2 * PI * f * t)) * np.exp(-t * 17)
    x += 0.8 * band(r.normal(size=n), 260, 1500) * np.exp(-t * 130)
    return force * x * np.clip(t / 0.0012, 0, 1)


def _lub108(seed, force=1.0, big=0.0):
    """One beat of a heart, lub at 0 and dub at 0.25 s; big: how huge it is."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * (1.2 + 1.6 * big)))
    k = 1 - 0.36 * big
    for at, g, h in ((0.0, 1.0, 1.0), (0.25 + 0.16 * big, 0.66, 1.17)):
        n = int(SR * (0.42 + 1.1 * big))
        t = np.arange(n) / SR
        f = 62 * k * h * (1 + 0.9 * np.exp(-t * 34))
        y = np.sin(2 * PI * np.cumsum(f) / SR) * np.exp(-t * (13 - 9.5 * big)) + 0.55 * np.sin(2 * PI * np.cumsum(2.02 * f) / SR) * np.exp(-t * (17 - 11 * big)) + 0.30 * np.sin(2 * PI * np.cumsum(3.4 * f) / SR) * np.exp(-t * (24 - 12 * big))
        y += 2.2 * band(r.normal(size=n), 110, 520) * np.exp(-t * (34 - 14 * big))
        put(x, y * np.clip(t / 0.004, 0, 1), at, g)
    return force * x


def tune108(secs=15.3):
    """Ten bars of two heartbeats each, from 0.02: a thumb piano, a double bass that goes like a heart, a celesta far behind."""
    n = int(SR * secs)
    x, q = np.zeros(n + 4 * SR), 2 * BEAT108 / 3
    for i, (m, c) in enumerate(zip(TUNE108, CHRD108)):
        at = 0.02 + 2 * BEAT108 * i
        for j, k in enumerate(m):
            if k:
                put(x, _kal108(k, 2.4, 0.95 if j == 0 else 0.7, 27000 + 10 * i + j), at + q * j, 0.62)
        put(x, _pluck98(c[0] - 12, 1.6, 0.9, 27100 + i), at, 0.62), put(x, _pluck98(c[0] - 12, 1.1, 0.6, 27120 + i), at + 0.25, 0.42)
        put(x, _kal108(c[1] - 12, 1.8, 0.5, 27140 + i), at + BEAT108, 0.42), put(x, _kal108(c[2] - 12, 1.8, 0.5, 27160 + i), at + BEAT108 + 0.25, 0.36)
        put(x, _cel102(c[1] + 12, 2.2, 0.35, 0.8), at + 0.04, 0.16)
    return room(band(x, 40, 8200)[:n], 1.2, 3600, 0.22, 27190)[:n]


def low108(secs=15.4):
    """Something very large, far away, who breathes: four bars of 3.8 s; a fifth so deep that one feels it, a few tongues of the thumb piano."""
    n = int(SR * secs)
    x = np.zeros(n + 5 * SR)
    r = np.random.default_rng(27200)
    for i, (a, b, k) in enumerate(((26, 57, 74), (24, 55, 72), (23, 54, 71), (21, 52, 69))):
        at = 0.02 + 3.8 * i
        put(x, _bow91(a + 12, 3.9, 0.9, 27210 + i, 0.6), at, 0.42), put(x, _bow91(b, 3.4, 0.5, 27220 + i, 0.7), at + 0.3, 0.13)
        m = int(SR * 3.6)
        u = np.linspace(0, 1, m)
        put(x, band(r.normal(size=m), 120, 620) * np.interp(u, (0, 0.42, 0.50, 0.95, 1), (0, 1, 0.15, 0.8, 0)) ** 1.4, at, 0.70)
        put(x, _kal108(k, 2.6, 0.7, 27230 + i), at + 1.6, 0.20), put(x, _kal108(k - 1, 2.6, 0.5, 27240 + i), at + 2.75, 0.14)
    return room(band(x, 30, 4600)[:n], 2.3, 2000, 0.36, 27250)[:n]


def winter108(secs=13.0):
    """Outside, a cold bright morning after snow: air that does not move much, one far crow, a drip from the gutter."""
    def one(r):
        n = int(SR * (secs + 2))
        x = 0.9 * band(r.normal(size=n), 220, 1500) * _gust(r, n, 0.35) + 0.22 * band(r.normal(size=n), 2400, 7000) * _gust(r, n, 0.3)
        for at in (3.1, 9.4):
            m = int(SR * 0.34)
            t = np.arange(m) / SR
            for k in range(3):
                f = 620 * (1 - 0.22 * t / 0.34)
                put(x, band(np.sign(np.sin(2 * PI * np.cumsum(f * (1 + 0.02 * r.normal(size=m))) / SR)), 500, 2600) * np.sin(PI * t / 0.34) ** 0.6, at + 0.52 * k + r.uniform(0, 0.05), 0.045)
        for at in np.arange(0.7, secs, 1.9):
            put(x, _drop(int(r.integers(1 << 30)), 1500, 0.9), at + r.uniform(0, 0.4), 0.10)
        return x
    return loop(wide(one, (27301, 27302)), 0.6)[:int(SR * secs)]


def room108(secs=12.0):
    """My room: the lamp hums a little, the house ticks, the snow outside keeps everything quiet."""
    def one(r):
        n = int(SR * (secs + 2))
        t = np.arange(n) / SR
        x = 0.7 * band(r.normal(size=n), 90, 520) * _gust(r, n, 0.6) + 0.05 * np.sin(2 * PI * 120 * t) + 0.03 * np.sin(2 * PI * 240 * t)
        for at in (2.3, 6.1, 10.2):
            put(x, _wood(r, 0.5, 0.7), at + r.uniform(0, 0.5), 0.10)
        return x
    return loop(wide(one, (27311, 27312)), 0.6)[:int(SR * secs)]


def lake108(secs=12.0):
    """There was no lake yesterday: small water against the porch steps, a little wind, ice that clinks."""
    def one(r):
        n = int(SR * (secs + 2))
        x = 1.0 * _lap(r, secs + 2, 1.1)[:n] + 0.5 * band(r.normal(size=n), 200, 1100) * _gust(r, n, 0.35)
        for _ in range(9):
            put(x, modes([(r.uniform(1900, 3400), 1.0, 26), (r.uniform(4200, 6000), 0.5, 40)], 0.25, 1.0, 0.1, int(r.integers(1 << 30))), r.uniform(0.3, secs), 0.07)
        return x
    return loop(wide(one, (27321, 27322)), 0.6)[:int(SR * secs)]


def nave108(secs=13.0):
    """A very big stone room with a house in it: the air of it, a far door, one drop."""
    n = int(SR * (secs + 2))
    r = np.random.default_rng(27330)
    x = 0.55 * band(r.normal(size=n), 110, 700) * _gust(r, n, 0.5)
    for at, g in ((1.2, 0.5), (4.9, 0.8), (9.3, 0.6)):
        put(x, _drop(27331 + int(at * 10), 1100, 0.8), at, 0.55 * g)
    put(x, _wood(r, 0.9, 0.4, 0.5), 6.8, 0.7)
    return loop(room(x, 2.9, 2400, 0.62, 27340)[:n], 0.8)[:int(SR * secs)]


def well108(secs=13.0):
    """Down in a well: water that licks at round walls, drops from high up, every sound comes back at once."""
    n = int(SR * (secs + 2))
    r = np.random.default_rng(27350)
    x = 0.55 * _lap(r, secs + 2, 1.5)[:n] + 0.14 * band(r.normal(size=n), 90, 420) * _gust(r, n, 0.6)
    at = 0.4
    while at < secs + 1:
        put(x, _drop(int(r.integers(1 << 30)), r.uniform(700, 1500), 0.8), at, r.uniform(0.25, 0.9))
        at += r.uniform(0.7, 2.1)
    return loop(room(x, 1.5, 2300, 0.50, 27360)[:n], 0.7)[:int(SR * secs)]


def far108(secs=14.0):
    """High above the land: a thin wide wind, nothing else."""
    def one(r):
        n = int(SR * (secs + 2))
        t = np.arange(n) / SR
        g = _gust(r, n, 0.4)
        f = 420 * (1 + 0.25 * g)
        return 1.1 * band(r.normal(size=n), 160, 900) * g + 0.05 * np.sin(2 * PI * np.cumsum(f) / SR) * g + 0.25 * band(r.normal(size=n), 1800, 5200) * g ** 2 + 0.0 * t
    return loop(wide(one, (27371, 27372)), 0.7)[:int(SR * secs)]


def beat108(secs=1.2):
    """A beat one holds in one's hands (lub at 0.02, dub at 0.27)."""
    x = np.zeros(int(SR * secs))
    put(x, _lub108(27400, 1.0), 0.02)
    return inside(x, secs, 1500, 0.12, 27401)


def huge108(secs=4.6):
    """ONE. The whole house answers: glass, lamp, desk (lub at 0.02, dub at 0.43)."""
    n = int(SR * secs)
    r = np.random.default_rng(27410)
    x = np.zeros(n)
    put(x, _lub108(27411, 1.0, 1.0), 0.02, 1.25)
    for at, g in ((0.05, 1.0), (0.46, 0.6)):
        for _ in range(34):
            put(x, modes([(r.uniform(1500, 4300), 1.0, 22), (r.uniform(300, 900), 0.6, 30)], 0.25, 1.0, 0.3, int(r.integers(1 << 30))), at + abs(r.normal(0, 0.16)), 0.055 * g)
        put(x, _wood(r, 1.0, 0.6, 0.4), at + 0.02, 0.45 * g), put(x, _straw95(r, 0.4, 0.8), at + 0.07, 0.6 * g)
    m = int(SR * 3.6)
    t = np.arange(m) / SR
    put(x, band(r.normal(size=m), 60, 300) * np.exp(-t * 1.4) * np.clip(t / 0.03, 0, 1), 0.05, 0.9)
    return room(x, 2.0, 1900, 0.34, 27420)[:n]


def mouse108(secs=3.0):
    """Six hundred a minute: a flutter, tiny."""
    x = np.zeros(int(SR * secs) + SR)
    r = np.random.default_rng(27430)
    for i in range(int(secs * 10) - 1):
        at = 0.02 + 0.1 * i
        put(x, modes([(330, 1.0, 60), (560, 0.6, 80), (1150, 0.25, 110)], 0.09, r.uniform(0.85, 1.0), 0.35, 27431 + i), at, 0.9)
        put(x, modes([(410, 1.0, 70), (690, 0.5, 90)], 0.08, 0.6, 0.2, 27471 + i), at + 0.045, 0.7)
    return inside(x[:int(SR * secs)], 0.8, 3200, 0.12, 27480)


def eleph108(secs=2.7):
    """Thirty: it falls like a sack, and then for a long while nothing (lub at 0.02, dub at 0.30)."""
    x = np.zeros(int(SR * secs))
    put(x, _lub108(27490, 1.0, 0.42), 0.02, 1.2)
    return room(x, 1.1, 1500, 0.22, 27491)[:int(SR * secs)]


def _peep108(hz, secs, force=1.0):
    n = int(SR * secs)
    t = np.arange(n) / SR
    return force * (np.sin(2 * PI * hz * t) + 0.3 * np.sin(2 * PI * 3 * hz * t)) * np.clip(t / 0.003, 0, 1) * np.clip((secs - t) / 0.006, 0, 1)


def start108(secs=0.7):
    """A finger on the knob, a peep."""
    r = np.random.default_rng(27500)
    x = np.zeros(int(SR * secs))
    put(x, _wood(r, 0.8, 2.1, 0.15), 0.02, 0.9), put(x, _peep108(2093, 0.09), 0.05, 0.30)
    return inside(x, 0.7, 5200, 0.12, 27501)


def count108(secs=4.2):
    """A minute that goes by in four seconds: ticks that hurry, and hurry (four a second at first, twenty at the end)."""
    x, at, i = np.zeros(int(SR * secs) + SR), 0.02, 0
    while at < secs - 0.05:
        k = at / secs
        put(x, modes([(1850 if i % 2 else 2250, 1.0, 120), (3900, 0.4, 160)], 0.06, 0.6 + 0.4 * k, 0.5, 27510 + i), at)
        at += 0.25 * (1 - k) + 0.05 * k
        i += 1
    return inside(x[:int(SR * secs)], 0.7, 5200, 0.12, 27590)


def done108(secs=0.9):
    """The minute is over: peep peep peep."""
    x = np.zeros(int(SR * secs))
    for k in range(3):
        put(x, _peep108(2637, 0.075), 0.02 + 0.15 * k, 0.4)
    return inside(x, 0.7, 5200, 0.14, 27595)


def open108(secs=1.3):
    """A ribbon slides off, two flaps of cardboard, paper wool."""
    r = np.random.default_rng(27600)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 0.9 * band(r.normal(size=n), 2400, 8000) * np.exp(-((t - 0.12) / 0.08) ** 2)
    for at, h in ((0.34, 0.75), (0.58, 0.9)):
        m = int(SR * 0.22)
        u = np.linspace(0, 1, m)
        put(x, band(r.normal(size=m), 300, 2400) * np.sin(PI * u) ** 1.5, at - 0.10, 1.5), put(x, _wood(r, 0.8, h, 0.25), at + 0.10, 0.8)
    put(x, _straw95(r, 0.5, 0.7), 0.74, 1.2)
    return inside(x, 0.7, 4600, 0.12, 27601)


def card108(secs=0.7):
    """Stiff paper: taken out, turned."""
    r = np.random.default_rng(27610)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = 1.2 * band(r.normal(size=n), 1400, 7000) * (np.exp(-((t - 0.09) / 0.05) ** 2) + 0.7 * np.exp(-((t - 0.34) / 0.07) ** 2))
    f = 210 * (1 + 0.5 * np.sin(2 * PI * 9 * t))
    x += 0.7 * np.sin(2 * PI * np.cumsum(f) / SR) * np.exp(-((t - 0.33) / 0.05) ** 2)
    return inside(x, 0.6, 5200, 0.12, 27611)


def pen108(secs=1.9):
    """A thick felt pen on cardboard: it squeaks a little on every long stroke."""
    r = np.random.default_rng(27620)
    x = np.zeros(int(SR * secs) + SR)
    at = 0.02
    while at < secs - 0.15:
        m = int(SR * r.uniform(0.06, 0.15))
        u = np.linspace(0, 1, m)
        f = r.uniform(1500, 2300) * (1 + r.uniform(-0.2, 0.2) * u)
        put(x, 1.0 * band(r.normal(size=m), 1200, 5200) * np.sin(PI * u) ** 0.6 + 0.16 * np.sin(2 * PI * np.cumsum(f) / SR) * np.sin(PI * u) ** 2, at, r.uniform(0.6, 1.0))
        at += m / SR + r.uniform(0.02, 0.07)
    return inside(x[:int(SR * secs)], 0.6, 5200, 0.10, 27621)


def step108(secs=4.0):
    """Somebody walks over the land. The ground at 0.30, then snow falls from every tree."""
    n = int(SR * secs)
    r = np.random.default_rng(27630)
    x = np.zeros(n)
    m = int(SR * 0.5)
    u = np.linspace(0, 1, m)
    put(x, band(r.normal(size=m), 90, 700) * u ** 2.2 * np.clip((1 - u) / 0.05, 0, 1), 0.0, 1.0)
    m = int(SR * 2.4)
    t = np.arange(m) / SR
    f = 41 * (1 + 1.0 * np.exp(-t * 16))
    put(x, (np.sin(2 * PI * np.cumsum(f) / SR) + 0.6 * np.sin(2 * PI * np.cumsum(2.1 * f) / SR) * np.exp(-t * 2) + 0.35 * np.sin(2 * PI * np.cumsum(3.7 * f) / SR) * np.exp(-t * 5)) * np.exp(-t * 2.6) * np.clip(t / 0.004, 0, 1), 0.30, 1.3)
    put(x, band(r.normal(size=m), 200, 1700) * np.exp(-t * 6), 0.30, 2.0)
    m = int(SR * 3.0)
    t = np.arange(m) / SR
    put(x, band(r.normal(size=m), 1200, 6400) * np.clip(t / 0.35, 0, 1) * np.exp(-t * 1.5), 0.55, 0.55)
    for _ in range(9):
        put(x, 0.8 * _thud(r, 0.5, 0.35), r.uniform(0.8, 2.3), 0.30)
    return room(x, 2.4, 2100, 0.30, 27640)[:n]


def layer108(secs=2.4):
    """The wall of one thing slides past, and we are outside it (the note at 0.42)."""
    n = int(SR * secs)
    r = np.random.default_rng(27650)
    t = np.arange(n) / SR
    x = 1.3 * band(r.normal(size=n), 240, 2600) * np.exp(-((t - 0.36) / 0.17) ** 2)
    put(x, _kal108(62, 1.9, 1.0, 27651), 0.42, 0.80), put(x, _kal108(50, 1.9, 0.8, 27652), 0.42, 0.45), put(x, _cel102(74, 1.9, 0.5, 0.6), 0.44, 0.25), put(x, _pluck98(38, 1.6, 0.9, 27653), 0.42, 0.50)
    return room(x, 1.8, 3000, 0.34, 27654)[:n]


def floor108(secs=3.6):
    """The boards let go, one after the other. A long time later: water (at 1.55)."""
    n = int(SR * secs)
    r = np.random.default_rng(27660)
    x = np.zeros(n + SR)
    put(x, _creak(r, 0.5, 190), 0.0, 0.7)
    for i in range(9):
        at = 0.34 + 0.055 * i + r.uniform(0, 0.03)
        put(x, _wood(r, 1.0, r.uniform(0.55, 1.1), 0.4), at, 1.0)
    for i in range(6):
        at = 1.55 + 0.10 * i + r.uniform(0, 0.05)
        m = int(SR * 0.7)
        t = np.arange(m) / SR
        put(x, band(r.normal(size=m), 260, 2400) * np.exp(-t * 7) * np.clip(t / 0.01, 0, 1), at, 0.9), put(x, _drop(27661 + i, r.uniform(300, 700), 1.0), at + 0.12, 0.9), put(x, _wood(r, 0.6, 0.6, 0.3), at, 0.4)
    return room(x[:n], 1.7, 2200, 0.42, 27670)[:n]


def pail108(secs=2.4):
    """A rope runs over the edge, a tin bucket, a lid."""
    n = int(SR * secs)
    r = np.random.default_rng(27680)
    x = np.zeros(n + SR)
    put(x, _creak(r, 1.3, 260), 0.05, 0.55)
    for at, g, h in ((0.10, 0.6, 1.3), (0.72, 0.45, 1.5), (1.50, 1.0, 1.2), (1.58, 0.4, 1.9)):
        put(x, _iron(r, 1.0, 0.8, h), at, 0.55 * g)
    return room(x[:n], 1.4, 2600, 0.36, 27681)[:n]


def chalk108(secs=1.6):
    """Chalk on stone: one round stroke, one straight one, a dot."""
    n = int(SR * secs)
    r = np.random.default_rng(27690)
    t = np.arange(n) / SR
    e = np.exp(-((t - 0.32) / 0.24) ** 4) + np.exp(-((t - 0.92) / 0.18) ** 4)
    x = band(r.normal(size=n), 1500, 6200) * e * (0.6 + 0.4 * np.sin(2 * PI * 46 * t) ** 2)
    put(x, _wood(r, 0.9, 2.4, 0.12), 0.06, 0.6), put(x, _wood(r, 0.9, 2.4, 0.12), 1.28, 0.8)
    return room(x, 1.2, 3000, 0.30, 27691)[:n]


def squeak108(secs=0.8):
    """Something yellow and soft is pressed a little: it squeaks, of course (at 0.03 and 0.30)."""
    n = int(SR * secs)
    x = np.zeros(n)
    r = np.random.default_rng(27700)
    for at, f0, f1, d, g in ((0.03, 620, 980, 0.13, 1.0), (0.30, 900, 640, 0.20, 0.7)):
        m = int(SR * d)
        u = np.linspace(0, 1, m)
        f = (f0 + (f1 - f0) * u) * (1 + 0.03 * np.sin(2 * PI * 38 * u * d))
        p = 2 * PI * np.cumsum(f) / SR
        put(x, (np.sin(p) + 0.5 * np.sin(2 * p) + 0.35 * np.sin(3 * p) + 0.5 * band(r.normal(size=m), 1200, 5000)) * np.sin(PI * u) ** 0.5, at, g)
    return room(x, 1.1, 3000, 0.26, 27701)[:n]


def swim108(secs=4.0):
    """Small paddling: two feet, one after the other, in a round room."""
    n = int(SR * (secs + 1))
    r = np.random.default_rng(27710)
    x = 0.25 * _lap(r, secs + 1, 0.8)[:n]
    for i in range(int((secs + 1) / 0.5)):
        m = int(SR * 0.42)
        u = np.linspace(0, 1, m)
        put(x, band(r.normal(size=m), 260 + 60 * (i % 2), 1500) * np.sin(PI * u) ** 2, 0.5 * i, 0.9), put(x, _drop(27711 + i, r.uniform(500, 900), 0.6), 0.5 * i + 0.22, 0.35)
    y = room(x, 1.2, 2400, 0.34, 27730)[:n]
    return loop(y, 0.5)[:int(SR * secs)]


def eye108(secs=3.6):
    """The roof is lifted off (0.0 to 0.5), and somebody holds his breath, very near, very large."""
    n = int(SR * secs)
    r = np.random.default_rng(27740)
    t = np.arange(n) / SR
    x = 1.4 * band(r.normal(size=n), 80, 420) * np.interp(t, (0, 0.35, 0.60, 3.6), (0, 1, 0.1, 0)) + 0.0 * t
    put(x, _creak(r, 0.45, 130), 0.02, 0.9)
    f = 47 * (1 + 0.02 * np.sin(2 * PI * 0.7 * t))
    x += 0.8 * np.sin(2 * PI * np.cumsum(f) / SR) * np.interp(t, (0, 0.4, 0.8, 2.8, 3.6), (0, 0.2, 1, 0.7, 0))
    x += 1.1 * band(r.normal(size=n), 150, 800) * np.interp(t, (0, 0.6, 1.5, 1.9, 2.1, 3.3, 3.6), (0, 0, 1, 0.8, 0.05, 0.4, 0)) ** 1.5
    return room(x, 1.9, 1700, 0.34, 27750)[:n]


def lid108(secs=0.7):
    """It blinks. A wet leather curtain."""
    n = int(SR * secs)
    r = np.random.default_rng(27760)
    t = np.arange(n) / SR
    x = 1.6 * band(r.normal(size=n), 160, 1500) * (np.exp(-((t - 0.09) / 0.045) ** 2) + 0.7 * np.exp(-((t - 0.27) / 0.05) ** 2)) + 0.8 * band(r.normal(size=n), 1800, 6000) * np.exp(-((t - 0.24) / 0.03) ** 2)
    put(x, _thud(r, 0.7, 0.4), 0.11, 0.9)
    return room(x, 1.4, 2300, 0.26, 27761)[:n]


HEARTSET108 = dict(tune108=(tune108, 0.70), low108=(low108, 0.70), winter108=(winter108, 0.50), room108=(room108, 0.45), lake108=(lake108, 0.55), nave108=(nave108, 0.55), well108=(well108, 0.55), far108=(far108, 0.55), beat108=(beat108, 0.80),
                   huge108=(huge108, 0.92), mouse108=(mouse108, 0.60), eleph108=(eleph108, 0.85), start108=(start108, 0.60), count108=(count108, 0.60), done108=(done108, 0.50), open108=(open108, 0.62), card108=(card108, 0.55), pen108=(pen108, 0.55),
                   step108=(step108, 0.90), layer108=(layer108, 0.74), floor108=(floor108, 0.80), pail108=(pail108, 0.66), chalk108=(chalk108, 0.58), squeak108=(squeak108, 0.62), swim108=(swim108, 0.60), eye108=(eye108, 0.80), lid108=(lid108, 0.66))


# ---------------------------------------------------------------- EP109: a loose thread
BAR109 = 1.52                                                   # eight stitches
TUNE109 = ((69, 0, 72, 0, 76, 0, 75, 76), (72, 0, 69, 0, 68, 0, 69, 0), (69, 0, 72, 0, 77, 0, 76, 77), (74, 0, 71, 0, 68, 0, 0, 0), (76, 75, 76, 0, 72, 0, 69, 0),
           (77, 76, 77, 0, 74, 0, 69, 0), (76, 0, 74, 0, 72, 0, 71, 0), (68, 0, 71, 0, 76, 0, 0, 0), (69, 72, 76, 0, 81, 0, 76, 0), (80, 0, 76, 0, 69, 0, 0, 0))
BASS109 = ((45, 52), (45, 52), (41, 48), (40, 47), (45, 52), (38, 45), (40, 47), (40, 44), (45, 52), (40, 45))


def _needle109(r, force=1.0, hz=1.0):
    """Two bone needles touch: a dry small click with a little length to it."""
    n = int(SR * 0.09)
    t = np.arange(n) / SR
    f = 2350 * hz * r.uniform(0.97, 1.03)
    x = np.sin(2 * PI * f * t) * np.exp(-t * 95) + 0.6 * np.sin(2 * PI * 1.83 * f * t) * np.exp(-t * 130) + 0.35 * np.sin(2 * PI * 0.47 * f * t) * np.exp(-t * 80)
    x += 1.4 * band(r.normal(size=n), 1500, 7000) * np.exp(-t * 260)
    return force * x * np.clip(t / 0.0006, 0, 1)


def _stitch109(r, force=1.0, hz=1.0):
    """One stitch lets go: a soft wool pop."""
    n = int(SR * 0.07)
    t = np.arange(n) / SR
    x = np.sin(2 * PI * np.cumsum(430 * hz * (1 + 1.6 * np.exp(-t * 130))) / SR) * np.exp(-t * 75) + 3.0 * band(r.normal(size=n), 700, 4200) * np.exp(-t * 120)
    return force * x * np.clip(t / 0.001, 0, 1)


def _string109(secs, notes, force=1.0, seed=0, vib=0.004):
    """The thread itself: one string, bowed, whose pitch goes wherever it is pulled. notes: (second, midi)."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    f = 440 * 2 ** ((np.interp(t, [a for a, _ in notes], [b for _, b in notes]) - 69) / 12) * (1 + vib * np.sin(2 * PI * 5.6 * t))
    p = 2 * PI * np.cumsum(f) / SR
    x = sum(np.sin(k * p + 0.3 * k) / k ** 1.15 * (0.6 if k % 2 == 0 else 1.0) for k in range(1, 12))
    x = x * (1 + 0.10 * band(r.normal(size=n), 8, 60) * 6) + 1.3 * band(r.normal(size=n), 1800, 6500) * 0.30
    return force * band(x, 160, 7200)


def tune109(secs=15.24):
    """Ten bars of eight stitches from 0.02: gut strings under one finger, a double bass, and two needles that never stop."""
    n, q = int(SR * secs), BAR109 / 8
    x = np.zeros(n + 4 * SR)
    r = np.random.default_rng(28000)
    for i, (m, b) in enumerate(zip(TUNE109, BASS109)):
        at = 0.02 + BAR109 * i
        for j, k in enumerate(m):
            if k:
                put(x, _pizz78(k, 0.95 if j % 4 == 0 else 0.74, 28010 + 10 * i + j), at + q * j, 0.70)
                if j % 4 == 0:
                    put(x, _pizz78(k - 12, 0.5, 28110 + 10 * i + j), at + q * j + 0.006, 0.42)
            put(x, _needle109(r, (0.42, 0.75, 0.42, 0.95)[j % 4], (1.0, 1.19)[j % 2]), at + q * j + r.uniform(-0.004, 0.004), 0.30)
        put(x, _pluck98(b[0] - 12 if b[0] > 40 else b[0], 1.3, 0.9, 28210 + i), at, 0.56), put(x, _pluck98(b[1] - 12, 1.0, 0.7, 28230 + i), at + 4 * q, 0.44)
        if i in (3, 7, 9):
            put(x, _clar96(m[4] - 24 if m[4] else 44, 0.6, 0.7, 28250 + i), at + 4 * q, 0.30), put(x, _clar96(m[4] - 25 if m[4] else 43, 0.5, 0.6, 28260 + i), at + 6.5 * q, 0.24)
    return room(band(x, 40, 9000)[:n], 1.0, 3600, 0.18, 28290)[:n]


def low109(secs=15.4):
    """Four bars of 3.8 s: a low fifth, and above it one string that is pulled a little tighter in every bar."""
    n = int(SR * secs)
    x = np.zeros(n + 5 * SR)
    r = np.random.default_rng(28300)
    for i, (a, b) in enumerate(((33, 40), (32, 39), (29, 36), (28, 35))):
        at = 0.02 + 3.8 * i
        put(x, _bow91(a, 3.9, 0.9, 28310 + i, 0.5), at, 0.46), put(x, _bow91(b, 3.6, 0.6, 28320 + i, 0.6), at + 0.15, 0.24)
        y = _string109(3.7, ((0, 64 + i), (1.2, 64 + i), (3.3, 65.2 + i), (3.7, 65.2 + i)), 1.0, 28330 + i, 0.002)
        put(x, y * np.interp(np.arange(len(y)) / SR, (0, 1.1, 3.2, 3.7), (0, 0.5, 1, 0)), at, 0.10)
        for j in range(5):
            put(x, _needle109(r, 0.8, 0.84), at + 0.76 * j + (0.09 if j % 2 else 0), 0.10)
    return room(band(x, 34, 5200)[:n], 2.0, 2200, 0.34, 28390)[:n]


def room109(secs=12.0):
    """A house in the evening: a refrigerator two rooms away, a clock, a pipe now and then."""
    n = int(SR * secs) + int(0.6 * SR)

    def one(r):
        t = np.arange(n) / SR
        x = 0.8 * band(r.normal(size=n), 60, 300) + 0.10 * band(r.normal(size=n), 1500, 6000)
        x += 0.16 * np.sin(2 * PI * 100 * t) + 0.10 * np.sin(2 * PI * 150 * t + 1) + 0.05 * np.sin(2 * PI * 250 * t)
        for k in range(int(secs) + 1):
            put(x, _wood(r, 0.5, 2.1 if k % 2 else 1.8, 0.06), 0.35 + k, 0.35)
        return x
    return loop(wide(one, (28400, 28401)), 0.6)[:int(SR * secs)]


def brook109(secs=12.0):
    """A waterfall made of wool: soft, round, no hiss at the top. A small bird that somebody has crocheted."""
    n = int(SR * secs) + int(0.6 * SR)

    def one(r):
        x = 1.0 * _slosh(n, r, 180, 1100, 3) + 0.5 * _slosh(n, r, 900, 2600, 7) + 0.5 * band(r.normal(size=n), 80, 260)
        x += 0.8 * _bubbles(r, n / SR, 5, 300, 1000)[:n]
        return x
    y = wide(one, (28410, 28411))
    r = np.random.default_rng(28412)
    for at in (1.9, 2.25, 6.4, 9.7, 10.0):
        m = int(SR * 0.16)
        t = np.arange(m) / SR
        z = np.sin(2 * PI * np.cumsum(2100 + 700 * np.sin(PI * t / 0.16) * r.uniform(0.6, 1.3)) / SR) * np.sin(PI * t / 0.16) ** 2
        put(y[:, 0], z, at, 0.10), put(y[:, 1], z, at + 0.0006, 0.13)
    return loop(y, 0.6)[:int(SR * secs)]


def run109(secs=4.0):
    """A thread runs over floorboards and round a post, on and on."""
    n = int(SR * secs) + int(0.5 * SR)

    def one(r):
        t = np.arange(n) / SR
        x = band(r.normal(size=n), 1400, 5200) * (0.6 + 0.4 * np.abs(np.sin(2 * PI * 3.5 * t)) ** 2) + 0.7 * band(r.normal(size=n), 300, 1100) * (0.5 + 0.5 * np.abs(np.sin(2 * PI * 3.5 * t + 0.8)))
        for k in range(int(n / SR * 15)):
            put(x, _stitch109(r, r.uniform(0.3, 0.8), 1.5), min(k / 15 + r.uniform(0, 0.02), n / SR - 0.08), 0.6)
        return x
    return loop(wide(one, (28420, 28421)), 0.5)[:int(SR * secs)]


def undo109(secs=3.2):
    """A sweater comes undone, stitch after stitch, row after row: a zipper made of wool, a tone higher with every row."""
    n = int(SR * secs)
    x = np.zeros(n + SR)
    r = np.random.default_rng(28430)
    at, k = 0.02, 0
    while at < secs - 0.12:
        row = (k // 13) % 9
        put(x, _stitch109(r, r.uniform(0.7, 1.0), 1.0 + 0.10 * row + 0.02 * (k % 13)), at, 0.9)
        at += 1 / (30 + 12 * at / secs)
        k += 1
    t = np.arange(len(x)) / SR
    x += 0.9 * band(r.normal(size=len(x)), 500, 3200) * np.interp(t, (0, 0.05, secs - 0.15, secs), (0, 1, 1, 0)) * 0.5
    return room(x, 0.7, 4000, 0.10, 28431)[:n]


def taut109(secs=1.3):
    """The slack is gone at 0.10: the string jumps up a fifth and stands there trembling."""
    n = int(SR * secs)
    r = np.random.default_rng(28440)
    t = np.arange(n) / SR
    y = _string109(secs, ((0, 57), (0.06, 57), (0.13, 76), (0.20, 74.6), (0.30, 75.3), (secs, 75)), 1.0, 28441, 0.010)
    x = 0.55 * y * np.interp(t, (0, 0.05, 0.11, 0.35, 1.0, secs), (0, 0.4, 1.2, 0.6, 0.12, 0))
    put(x, _pizz78(76, 1.0, 28442), 0.10, 1.3), put(x, _pizz78(64, 1.0, 28443), 0.10, 1.0), put(x, _thud(r, 0.8, 0.4), 0.10, 1.3)
    x += 1.8 * band(r.normal(size=n), 900, 5000) * np.interp(t, (0, 0.09, 0.12, 0.30), (0, 0.6, 0.8, 0))
    return room(x, 1.0, 3600, 0.20, 28444)[:n]


def flap109(secs=0.55):
    """The mail slot shuts: thin iron on iron, and the door behind it."""
    r = np.random.default_rng(28450)
    x = np.zeros(int(SR * 1.0))
    put(x, _iron(r, 1.0, 0.34, 1.25), 0.015, 1.0), put(x, _iron(r, 0.5, 0.25, 1.5), 0.085, 0.8), put(x, _wood(r, 1.0, 0.62, 0.3), 0.015, 1.1), put(x, _iron(r, 0.3, 0.2, 1.45), 0.135, 0.6)
    return room(x, 0.8, 3200, 0.18, 28451)[:int(SR * secs)]


def open109(secs=1.7):
    """The flap is lifted, slowly, by nobody."""
    n = int(SR * secs)
    r = np.random.default_rng(28460)
    x = np.zeros(n + SR)
    put(x, _hinge(r, 1.35, 520, 760, 1.0), 0.05, 1.0), put(x, _iron(r, 0.25, 0.2, 1.4), 0.02, 0.6)
    t = np.arange(len(x)) / SR
    x += 0.5 * band(r.normal(size=len(x)), 200, 900) * np.interp(t, (0, 0.6, 1.2, 1.7), (0, 0.4, 1, 0))
    return room(x, 1.1, 2800, 0.24, 28461)[:n]


def flaps109(secs=2.4):
    """The flap trembles while something runs through it."""
    n = int(SR * secs) + int(0.4 * SR)
    r = np.random.default_rng(28470)
    x, at = np.zeros(n + SR), 0.0
    while at < n / SR:
        put(x, _iron(r, r.uniform(0.25, 0.7), 0.12, r.uniform(1.3, 1.5)), at, 0.8), put(x, _wood(r, r.uniform(0.2, 0.5), 0.9, 0.12), at, 0.6)
        at += r.uniform(0.07, 0.13)
    return loop(room(x, 0.6, 3000, 0.12, 28471)[:n], 0.4)[:int(SR * secs)]


def snip109(secs=0.6):
    """The scissors meet at 0.12."""
    n = int(SR * secs)
    r = np.random.default_rng(28480)
    t = np.arange(n) / SR
    x = 1.6 * band(r.normal(size=n), 2600, 9000) * np.interp(t, (0, 0.02, 0.10, 0.125, 0.14), (0, 0.5, 1, 1.2, 0))
    x += 0.5 * np.sin(2 * PI * np.cumsum(np.interp(t, (0, 0.12, 0.6), (2600, 4100, 4100))) / SR) * np.interp(t, (0, 0.03, 0.12, 0.135, 0.30), (0, 0.3, 0.7, 0.25, 0))
    put(x, _iron(r, 0.8, 0.2, 2.1), 0.12, 0.9), put(x, _pizz78(88, 0.9, 28481), 0.125, 0.8)
    return room(x, 0.7, 5200, 0.12, 28482)[:n]


def whip109(secs=0.8):
    """The cut end flies off through the slot; the slot claps at 0.34."""
    n = int(SR * secs)
    r = np.random.default_rng(28490)
    t = np.arange(n) / SR
    x = 2.6 * band(r.normal(size=n), 900, 6000) * np.interp(t, (0, 0.05, 0.22, 0.34, 0.36), (0, 0.4, 0.8, 1.3, 0))
    y = _string109(secs, ((0, 72), (0.34, 96), (secs, 96)), 1.0, 28491, 0.0)
    x += 0.30 * y * np.interp(t, (0, 0.04, 0.32, 0.36), (0, 0.5, 1, 0))
    put(x, flap109()[:, 0], 0.325, 1.5)
    return room(x, 0.9, 4200, 0.16, 28492)[:n]


def wool109(secs=2.4):
    """An empty sleeve comes in through a slot that is too narrow for it."""
    n = int(SR * secs)
    r = np.random.default_rng(28500)
    t = np.arange(n) / SR
    g = np.interp(t, (0, 0.10, 0.5, 0.62, 1.1, 1.22, 1.9, 2.4), (0, 0.9, 1, 0.45, 1, 0.5, 0.8, 0))
    x = 1.5 * band(r.normal(size=n), 260, 1900) * g * (0.7 + 0.3 * np.sin(2 * PI * 17 * t)) + 0.6 * band(r.normal(size=n), 2000, 5200) * g ** 2
    put(x, 0.5 * _creak(r, 1.0, 190), 0.1, 0.6), put(x, _iron(r, 0.4, 0.3, 1.35), 0.02, 0.7)
    for k in range(9):
        put(x, _stitch109(r, 0.6, 0.6), 0.2 + 0.21 * k + r.uniform(0, 0.05), 0.9)
    return room(x, 1.0, 2600, 0.22, 28501)[:n]


def shoot109(secs=1.3):
    """Two long arms come across the room, very fast, and there is nothing in them."""
    n = int(SR * secs)
    r = np.random.default_rng(28510)
    t = np.arange(n) / SR
    x = 2.4 * band(r.normal(size=n), 200, 2400) * np.interp(t, (0, 0.5, 1.05, 1.2, 1.3), (0, 0.3, 1.2, 1.4, 0)) ** 1.3
    y = _string109(secs, ((0, 45), (0.5, 48), (1.2, 69), (1.3, 69)), 1.0, 28511, 0.012)
    x += 0.40 * y * np.interp(t, (0, 0.4, 1.15, 1.25, 1.3), (0, 0.3, 1, 0.8, 0))
    put(x, _thud(r, 1.0, 0.5), 1.10, 2.2)
    return room(x, 1.1, 3000, 0.20, 28512)[:n]


def tie109(secs=0.9):
    """A bow is tied: wool on wool, twice, and tight at 0.52."""
    n = int(SR * secs)
    r = np.random.default_rng(28520)
    t = np.arange(n) / SR
    x = 1.5 * band(r.normal(size=n), 900, 4600) * (np.exp(-((t - 0.12) / 0.06) ** 2) + np.exp(-((t - 0.32) / 0.05) ** 2) + 0.8 * np.exp(-((t - 0.52) / 0.03) ** 2))
    y = _string109(secs, ((0, 62), (0.40, 62), (0.54, 69), (secs, 69)), 1.0, 28521, 0.0)
    x += 0.30 * y * np.interp(t, (0, 0.38, 0.53, 0.60, 0.8), (0, 0, 1, 0.3, 0))
    put(x, _pizz78(69, 0.8, 28522), 0.53, 0.8)
    return room(x, 0.7, 3800, 0.14, 28523)[:n]


def couch109(secs=3.0):
    """0.12: a couch is dragged over a floor. 0.72: it meets the door. Then it goes through the mail slot. 1.44: it is gone."""
    n = int(SR * secs)
    r = np.random.default_rng(28530)
    t = np.arange(n) / SR
    x = 2.2 * band(r.normal(size=n), 60, 420) * np.interp(t, (0, 0.10, 0.20, 0.66, 0.74), (0, 0.2, 1, 1.2, 0)) * (0.75 + 0.25 * np.sign(np.sin(2 * PI * 23 * t)))
    put(x, _timber107(r, 0.6, 210, 330, 0.9), 0.12, 0.8)
    put(x, _wood(r, 1.0, 0.42, 0.6), 0.72, 1.9), put(x, _thud(r, 1.0, 0.7), 0.72, 2.6)
    v = np.clip((t - 0.74) / 0.70, 0, 1)
    on = (v > 0) & (v < 1)
    f = 170 + 620 * v ** 2.2
    x += on * 0.75 * np.sign(np.sin(2 * PI * np.cumsum(f) / SR)) * np.abs(np.sin(2 * PI * 13 * t)) ** 0.6 * (0.3 + 0.7 * v) * 0.6
    x += on * 2.0 * band(r.normal(size=n), 300, 2600) * (0.3 + 0.9 * v)
    for k in range(5):
        put(x, _iron(r, 0.4, 0.2, 0.7 + 0.12 * k), 0.80 + 0.13 * k, 0.5)       # springs
    m = int(SR * 0.16)
    u = np.arange(m) / SR
    put(x, np.sin(2 * PI * np.cumsum(180 + 900 * np.exp(-u * 60)) / SR) * np.exp(-u * 26), 1.44, 2.6)
    put(x, flap109()[:, 0], 1.50, 1.4), put(x, _iron(r, 0.4, 0.3, 1.4), 1.78, 0.6), put(x, _iron(r, 0.2, 0.3, 1.5), 1.98, 0.5)
    return room(band(x, 36, 9000), 1.0, 3200, 0.18, 28531)[:n]


def stump109(secs=3.6):
    """0.0 it trembles; 1.10 the roots let go; it slides; 2.12 the water takes it, all of it."""
    n = int(SR * secs)
    r = np.random.default_rng(28540)
    t = np.arange(n) / SR
    x = np.zeros(n + 2 * SR)
    put(x, _timber107(r, 1.1, 130, 210, 0.7), 0.0, 0.8), put(x, _creak(r, 0.7, 180), 0.35, 0.7)
    for k in range(7):
        put(x, _wood(r, r.uniform(0.6, 1.0), r.uniform(0.5, 1.2), 0.25), 1.02 + 0.028 * k, 0.8)
    put(x, _thud(r, 1.0, 0.6), 1.10, 2.4)
    m = len(x)
    T = np.arange(m) / SR
    x += 2.0 * band(r.normal(size=m), 180, 1500) * np.interp(T, (1.10, 1.25, 1.95, 2.10), (0, 0.8, 1, 0))
    put(x, _thud(r, 1.0, 0.8), 2.12, 2.6)
    x += 2.4 * band(r.normal(size=m), 300, 3800) * np.interp(T, (2.10, 2.16, 2.40, 3.5), (0, 1.2, 0.5, 0)) + 1.0 * band(r.normal(size=m), 90, 420) * np.interp(T, (2.10, 2.20, 3.0), (0, 1.3, 0))
    put(x, _bubbles(r, 1.3, 13, 220, 760), 2.3, 1.2)
    return room(band(x, 36, 8000), 1.6, 2800, 0.24, 28541)[:n]


def ring109(secs=1.8):
    """Something down there lets go of a very big bubble."""
    n = int(SR * secs)
    r = np.random.default_rng(28550)
    x = np.zeros(n + SR)
    for at, a, b, g in ((0.10, 90, 210, 1.0), (0.42, 120, 300, 0.7), (0.62, 160, 420, 0.5), (0.80, 210, 520, 0.4)):
        m = int(SR * 0.30)
        u = np.arange(m) / SR
        put(x, np.sin(2 * PI * np.cumsum(a + (b - a) * (u / 0.30) ** 2) / SR) * np.sin(PI * u / 0.30) ** 1.5, at, g)
    t = np.arange(len(x)) / SR
    x += 0.9 * band(r.normal(size=len(x)), 200, 1300) * np.interp(t, (0, 0.35, 0.6, 1.8), (0, 0.3, 0.8, 0))
    return room(x, 2.0, 1800, 0.36, 28551)[:n]


def paws109(secs=1.2):
    """Eight small felt feet on a stone made of wool."""
    n = int(SR * secs) + int(0.3 * SR)
    r = np.random.default_rng(28560)
    x = np.zeros(n + SR)
    for k in range(int(n / SR / 0.075)):
        put(x, _pizz78((81, 84, 79, 86, 81, 88, 83, 84)[k % 8], r.uniform(0.45, 0.7), 28561 + k % 8)[:int(SR * 0.10)] * np.linspace(1, 0, int(SR * 0.10)), 0.075 * k, 0.55), put(x, _stitch109(r, 0.6, 1.3), 0.075 * k, 0.5)
    return loop(room(x, 0.6, 5200, 0.12, 28570)[:n], 0.3)[:int(SR * secs)]


def plop109(secs=1.0):
    """It goes back into the water."""
    n = int(SR * secs)
    r = np.random.default_rng(28580)
    x = np.zeros(n + SR)
    put(x, _drop(28581, 520, 0.9), 0.02, 1.4), put(x, _drop(28582, 780, 0.7), 0.13, 0.7), put(x, _drop(28583, 1050, 0.6), 0.22, 0.5)
    t = np.arange(len(x)) / SR
    x += 0.7 * band(r.normal(size=len(x)), 500, 2600) * np.interp(t, (0, 0.03, 0.30), (0, 0.8, 0))
    return room(x, 1.3, 3600, 0.26, 28584)[:n]


def more109(secs=1.6):
    """One, two, three, four, five: threads that find what they want."""
    n = int(SR * secs)
    r = np.random.default_rng(28590)
    x = np.zeros(n + SR)
    for k in range(5):
        m = int(SR * 0.40)
        u = np.arange(m) / SR
        a = 0.10 + 0.17 * k
        put(x, 1.8 * band(r.normal(size=m), 1100, 6500) * np.interp(u, (0, 0.10, 0.36, 0.40), (0, 0.6, 1, 0)), a, 0.9)
        put(x, _pizz78((64, 67, 71, 74, 78)[k], 1.0, 28591 + k), a + 0.38, 1.1), put(x, _pizz78((52, 55, 59, 62, 66)[k], 0.8, 28596 + k), a + 0.38, 0.7)
    return room(x, 0.9, 4200, 0.18, 28600)[:n]


def lamp109(secs=1.2):
    """A lamp is pulled to one side: the foot of it scrapes, the shade rattles."""
    n = int(SR * secs)
    r = np.random.default_rng(28610)
    t = np.arange(n) / SR
    x = 1.3 * band(r.normal(size=n), 500, 2600) * np.interp(t, (0, 0.06, 0.30, 0.40), (0, 1, 0.8, 0))
    put(x, _iron(r, 0.8, 0.4, 0.75), 0.10, 0.9)
    for k in range(9):
        put(x, _iron(r, 0.40 * 0.86 ** k, 0.14, 1.9), 0.30 + 0.075 * k, 0.7)
    put(x, _pizz78(67, 0.9, 28611), 0.08, 0.9)
    return room(x, 0.9, 3800, 0.16, 28612)[:n]


def fridge109(secs=1.4):
    """The refrigerator is opened from the front door: a rubber kiss at 0.10, bottles."""
    n = int(SR * secs)
    r = np.random.default_rng(28620)
    t = np.arange(n) / SR
    x = 1.8 * band(r.normal(size=n), 200, 1500) * np.exp(-((t - 0.10) / 0.03) ** 2) + 0.7 * band(r.normal(size=n), 120, 700) * np.interp(t, (0.1, 0.2, 0.5, 0.9), (0, 0.8, 0.5, 0))
    for at, g in ((0.30, 1.0), (0.37, 0.6), (0.44, 0.9), (0.56, 0.5), (0.63, 0.6), (0.80, 0.3), (0.95, 0.25)):
        put(x, _clink(r, g), at, 0.7)
    put(x, _pizz78(71, 0.9, 28621), 0.09, 0.9)
    return room(x, 0.9, 5200, 0.16, 28622)[:n]


def slide109(secs=1.3):
    """My brother is pulled backwards, twice, in his boots. He goes on eating."""
    n = int(SR * secs)
    r = np.random.default_rng(28630)
    x = np.zeros(n + SR)
    for at in (0.10, 0.55):
        put(x, 0.8 * _slip95(r, 0.30, 330, 240, 1.0), at, 0.7)
        m = int(SR * 0.30)
        put(x, 1.6 * band(r.normal(size=m), 300, 2200) * np.sin(PI * np.arange(m) / m), at, 0.9), put(x, _pizz78(74, 0.8, 28631), at, 0.7)
    for k in range(3):
        put(x, _crust(r, 0.8, 0.2), 0.86 + 0.16 * k, 0.8)
    return room(x, 0.8, 3600, 0.14, 28632)[:n]


def rope109(secs=1.12):
    """One long pull at a rope with four people on it (the length of one pull is the length of the sound)."""
    n = int(SR * secs) + int(0.10 * SR)
    r = np.random.default_rng(28640)
    t = np.arange(n) / SR
    g = np.sin(PI * np.clip(t / 0.84, 0, 1)) ** 1.5
    x = np.zeros(n + SR)
    put(x, 0.9 * _creak(r, 0.75, 165), 0.02, 0.8), put(x, _creak(r, 0.5, 240), 0.20, 0.4)
    x[:n] += 1.1 * band(r.normal(size=n), 400, 2400) * g
    y = _string109(n / SR, ((0, 50), (0.42, 57), (0.84, 50), (2, 50)), 1.0, 28641, 0.006)
    x[:n] += 0.35 * y * g
    for at in (0.05, 0.14, 0.24, 0.33):
        put(x, _shoe(28642 + int(100 * at), 0.8, 0.6), at, 0.6)
    return loop(room(x, 0.7, 3000, 0.12, 28650)[:n], 0.10)[:int(SR * secs)]


def won109(secs=1.6):
    """The front door flies open at 0.10 and hits the wall at 0.32."""
    n = int(SR * secs)
    r = np.random.default_rng(28660)
    t = np.arange(n) / SR
    x = 2.4 * band(r.normal(size=n), 90, 900) * np.interp(t, (0, 0.10, 0.28, 0.6), (0, 1, 0.7, 0))
    put(x, _bolt(r, 0.05, 1800), 0.05, 0.9), put(x, _wood(r, 1.0, 0.40, 0.7), 0.32, 2.0), put(x, _thud(r, 1.0, 0.7), 0.32, 2.4), put(x, _iron(r, 0.7, 0.3, 1.3), 0.36, 0.7), put(x, _iron(r, 0.35, 0.3, 1.4), 0.50, 0.6)
    return room(band(x, 36, 8000), 1.1, 2900, 0.20, 28661)[:n]


def guest109(secs=1.9):
    """Eight sleeves take hold of a door frame, one after the other, from 0.42 on."""
    n = int(SR * secs)
    r = np.random.default_rng(28670)
    x = np.zeros(n + SR)
    t = np.arange(len(x)) / SR
    x += 1.4 * band(r.normal(size=len(x)), 140, 1000) * np.interp(t, (0, 0.5, 1.3, 1.9), (0, 0.9, 0.7, 0))
    for k in range(8):
        a = 0.42 + 0.09 * k
        put(x, _thud(r, 0.9, 0.35), a, 1.7), put(x, _stitch109(r, 1.0, 0.5), a, 1.6), put(x, _bow91(33 + k, 0.4, 0.6, 28671 + k, 0.03)[:int(SR * 0.8)] * np.linspace(1, 0, int(SR * 0.8)), a, 0.20)
    return room(band(x, 36, 6000), 1.5, 2300, 0.28, 28680)[:n]


def slipk109(secs=0.9):
    """The knot is taken out of my hands at 0.12 and is off over the floor."""
    n = int(SR * secs)
    r = np.random.default_rng(28690)
    t = np.arange(n) / SR
    x = 2.0 * band(r.normal(size=n), 800, 5000) * np.interp(t, (0, 0.10, 0.14, 0.5, 0.9), (0, 0.3, 1.2, 0.5, 0))
    y = _string109(secs, ((0, 69), (0.12, 69), (0.35, 81), (secs, 81)), 1.0, 28691, 0.0)
    x += 0.28 * y * np.interp(t, (0, 0.10, 0.30, 0.42), (0, 0.4, 1, 0))
    put(x, _wood(r, 0.5, 1.4, 0.15), 0.46, 0.7), put(x, _wood(r, 0.4, 1.6, 0.15), 0.60, 0.6), put(x, _wood(r, 0.3, 1.5, 0.15), 0.73, 0.5)
    return room(x, 0.8, 4200, 0.14, 28692)[:n]


def clap109(secs=1.0):
    """The slot applauds: open, shut, open, shut, and a knot goes through it at 0.40."""
    n = int(SR * secs)
    r = np.random.default_rng(28700)
    x = np.zeros(n + SR)
    f = flap109()[:, 0]
    for at, g in ((0.10, 0.7), (0.33, 1.0), (0.55, 0.8)):
        put(x, f, at, g)
    put(x, _pizz78(76, 0.9, 28701), 0.40, 0.8), put(x, _stitch109(r, 1.0, 0.8), 0.40, 1.4)
    return room(x, 0.8, 3400, 0.14, 28702)[:n]


def tug109(secs=2.2):
    """Out in the hedge: four sleeves pull, and the more they pull the shorter they get."""
    n = int(SR * secs)
    r = np.random.default_rng(28710)
    x = np.zeros(n + SR)
    m = int(SR * 0.42)
    for k in range(4):
        a = 0.02 + 0.507 * k
        put(x, 1.5 * band(r.normal(size=m), 1200, 6000) * np.sin(PI * np.arange(m) / m) ** 1.4, a, 0.8), put(x, 0.7 * _creak(r, 0.3, 210 + 30 * k), a + 0.05, 0.5), put(x, _pizz78(64 + 3 * k, 0.9, 28711 + k), a + 0.12, 0.8)
        for j in range(7):
            put(x, _stitch109(r, 0.8, 1 + 0.12 * k), a + 0.14 + 0.035 * j, 0.8)
    return room(x, 1.2, 3600, 0.20, 28720)[:n]


WOOLSET109 = dict(tune109=(tune109, 0.70), low109=(low109, 0.70), room109=(room109, 0.45), brook109=(brook109, 0.55), run109=(run109, 0.55), undo109=(undo109, 0.62), taut109=(taut109, 0.85), flap109=(flap109, 0.80), open109=(open109, 0.60),
                  flaps109=(flaps109, 0.60), snip109=(snip109, 0.80), whip109=(whip109, 0.80), wool109=(wool109, 0.70), shoot109=(shoot109, 0.90), tie109=(tie109, 0.70), couch109=(couch109, 0.92), stump109=(stump109, 0.90), ring109=(ring109, 0.70),
                  paws109=(paws109, 0.55), plop109=(plop109, 0.66), more109=(more109, 0.80), lamp109=(lamp109, 0.75), fridge109=(fridge109, 0.75), slide109=(slide109, 0.72), rope109=(rope109, 0.78), won109=(won109, 0.92), guest109=(guest109, 0.88),
                  slipk109=(slipk109, 0.75), clap109=(clap109, 0.80), tug109=(tug109, 0.75))


if __name__ == "__main__":
    import sys
    if sys.argv[1:]:                                            # only these
        for q in sys.argv[1:]:
            fn, pk = {**WOOLSET109, **HEARTSET108, **CROOKSET107, **GOODSET106, **SODSET105, **MOUSESET104, **PICTURESET103, **GAMPSET102, **GAMESET101, **PLATESET100, **AFTERSET99, **NOROOMSET98, **BEANSET97, **RIMESET96, **SOAPSET95, **CABINSET94, **BELLSET93, **DRUMSET92, **SKOGSET, **CLAWSET, **DOORSET, **DOGSET, **BEARSET, **COATSET, **DIVSET, **MUNROSET, **SALTSET, **CUPSET, **CARRETASET, **VITRINESET, **FUENTESET, **EAVESET, **ROOSTSET, **MIRADORSET, **TAMBOSET, **SQUALLSET, **GAZERSET, **SCHOOLSET, **WADISET, **BANYASET, **WITTESET, **MARCHESET, **PUNSOSET, **GOTTSET, **KNOLLSET, **PAMPASET, **GOGAESET, **BASSOSET, **VARDESET, **BOTOSET, **KARASET, **WAXSET, **HUNTSET, **QUEENSET, **KRATTSET, **COALSET, **LIMESET, **SOOTSET, **VANITYSET, **UTESET, **KOISET, **MERESET, **BAYOUSET, **HAMELNSET, **CADEJOSET, **RIBBONSET, **CANOESET, **PHONESET, **CRYSET, **HOTELSET, **PAPERSET, **HOOKSET, **BRICKSET, **LIFTSET, **RAILSET, **ROADSET, **SEASET, **RINGSET, **MASKSET, **MINESET, **METROSET}[q]
            save(q, fn(), pk)
        sys.exit()
    for q, (fn, pk) in ROADSET.items():
        save(q, fn(), pk)
    save("pahu_far", drums(13.2, 1.10, False), 0.80)
    save("pahu_near", drums(13.2, 1.10, True), 0.90)
    save("conch", conch(), 0.80)
    save("slide_door", slide_door(), 0.80)
    save("thread_ball", thread_ball(), 0.70)
    save("koto_one", koto([(0.02, 0, 1.0, 0.0), (0.05, 12, 0.35, 0.0)], 4.5, 3), 0.85)                                   # one low string
    save("koto_six", koto([(0.02, 1, 0.9, 0.0), (0.06, 7, 0.8, 0.0), (0.10, 13, 0.7, 1.0)], 4.5, 40), 0.85)              # a wrong chord that bends
    save("koto_song", koto([(0.0, 12, 0.6, 0), (0.7, 13, 0.5, 0), (1.4, 12, 0.6, 0), (2.1, 8, 0.5, 0), (2.8, 7, 0.7, 0), (4.2, 5, 0.5, 0), (4.9, 7, 0.5, 0), (5.6, 8, 0.6, 0), (6.3, 7, 0.5, 0), (7.0, 1, 0.6, 0), (7.7, 0, 0.8, 0)], 11.0, 60), 0.80)
