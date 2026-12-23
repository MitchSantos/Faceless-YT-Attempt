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


def save(name, y, peak):
    y = y / np.abs(y).max() * peak
    n = int(0.02 * SR)
    y[-n:] *= np.linspace(1, 0, n)[:, None]
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        wavfile.write(f.name, SR, (y * 32767).astype(np.int16))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f.name, "-b:a", "160k", str(OUT / f"{name}.mp3")], check=True)
    print(name, round(len(y) / SR, 2), "s", "rms", round(20 * np.log10(np.sqrt((y ** 2).mean())), 1))


ROADSET = dict(cabin_road=(cabin_road, 0.62), truck_rumble=(truck_rumble, 0.70), beam_flash=(beam_flash, 0.80), belt_chime=(belt_chime, 0.55), latch_open=(lambda: car_latch(False), 0.75), latch_shut=(lambda: car_latch(True), 0.85), corn_night=(corn_night, 0.55),
               floor_it=(floor_it, 0.75), gravel_stop=(gravel_stop, 0.75))

if __name__ == "__main__":
    import sys
    if sys.argv[1:]:                                            # only these
        for q in sys.argv[1:]:
            save(q, ROADSET[q][0](), ROADSET[q][1])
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
