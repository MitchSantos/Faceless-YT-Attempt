"""Sound bed for a decision story: recorded-style effects (assets/horror/sfx) placed on the timeline, a synthesised drone,
heartbeat and countdown, and the tape: during a rewind the scene's own sound (voice included) plays backwards and fast
under the machine noise.
    python tools/horror/dbed.py wolf

EP["mix"] = [(file, from, to, gain[, dict(fade=0.3, start=0, loop=True, pan=0.5, rate=1.0)])]
EP["sound"] = dict(drone=[(time, level)], heart=[(from, to)], booms=[(time, gain)], sting=[(time, gain)])
"""
import importlib.util
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dstage  # noqa: E402

SR = 44100
ROOT = dstage.ROOT
rng = np.random.default_rng(7)


def load(f):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)


def even(x):
    """Same loudness for every effect: active level to -20 dB, peaks kept under control."""
    k = SR // 20
    e = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, "same"))
    act = e[e > e.max() * 0.15]
    x = x * (0.1 / (np.sqrt((act ** 2).mean()) + 1e-9))
    return np.tanh(x / 0.75) * 0.75


def band(x, lo, hi):
    X, f = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (f / hi) ** 4) * ((1 - 1 / (1 + (f / lo) ** 4)) if lo else 1)
    y = np.fft.irfft(X * g, len(x))
    return y / (np.abs(y).max() + 1e-9)


def under(bed, vo, over=0.0, most=11.0):
    """Wherever somebody speaks, whatever is louder than the voice above 250 Hz steps back just far enough. Deep notes stay."""
    n = len(bed)
    f = np.fft.rfftfreq(n, 1 / SR)
    lp = 1 / (1 + (f / 250) ** 4)
    low = np.stack([np.fft.irfft(np.fft.rfft(bed[:, k]) * lp, n) for k in (0, 1)], 1)
    high = bed - low
    v = vo - np.fft.irfft(np.fft.rfft(vo) * lp, n)
    h = SR // 100

    def level(x, win):                                          # dB every 10 ms
        c = np.concatenate([[0], np.cumsum(x ** 2)])
        i = np.arange(0, n, h)
        a, b = np.clip(i - win // 2, 0, n), np.clip(i + win // 2, 0, n)
        return 10 * np.log10((c[b] - c[a]) / np.maximum(1, b - a) + 1e-9)
    V, B = level(v, int(0.45 * SR)), level(high.mean(1), int(0.25 * SR))
    cut = np.where(V > -40, np.clip(B - V - over, 0, most), 0)
    hold = np.max([np.roll(cut, k) for k in range(-6, 13)], 0)   # down a little before, back a little after
    k = np.hanning(17) / np.hanning(17).sum()
    g = np.interp(np.arange(n), np.arange(0, n, h), np.convolve(np.pad(hold, 8, "edge"), k, "valid"))
    print("steps back for the voice: %.1f dB at most, %d %% of the time" % (g.max(), 100 * (g > 1).mean()))
    return low + high * (10 ** (-g / 20))[:, None]


def main(slug):
    s = importlib.util.spec_from_file_location("ep", HERE / "eps" / f"{slug}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    ep = m.EP
    T = dstage.Clock(ep)
    n = int(T.end * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    cache = {}

    def add(at, y, g=1.0, pan=0.5):
        i = int(at * SR)
        if i >= n:
            return
        y = y[max(0, -i):n - i]
        i = max(i, 0)
        out[i:i + len(y)] += np.stack([y * (1 - pan), y * pan], 1) * 2 * g
    for q in ep["mix"]:
        name, a, b, g = q[:4]
        o = q[4] if len(q) > 4 else {}
        a, b = T(a), T(b)
        if name not in cache:
            cache[name] = even(load(ROOT / f"assets/horror/sfx/{name}.mp3"))
        x = cache[name][int(o.get("start", 0) * SR):]
        if o.get("rate", 1.0) != 1.0:
            k = np.arange(0, len(x) - 1, o["rate"])
            x = np.interp(k, np.arange(len(x)), x)
        if "lp" in o:                                                  # pull down everything above, keep a trace of it
            X, fr = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / SR)
            x = np.fft.irfft(X * (0.04 + 0.96 / (1 + (fr / o["lp"]) ** 6)), len(x))
        L = int((b - a) * SR)
        if o.get("loop", True) and len(x) < L:                        # loop with a crossfade
            c = int(0.35 * SR)
            y = x.copy()
            while len(y) < L:
                w = np.linspace(0, 1, c)
                y = np.concatenate([y[:-c], y[-c:] * (1 - w) + x[:c] * w, x[c:]])
            x = y
        x = x[:L].copy()
        f = min(int(o.get("fade", 0.25) * SR), len(x) // 2)
        fi = min(int(o.get("fadein", o.get("fade", 0.25)) * SR), len(x) // 2)
        if f:
            x[-f:] *= np.linspace(1, 0, f)
        if fi:
            x[:fi] *= np.linspace(0, 1, fi)
        add(a, x, g, o.get("pan", 0.5))
    S = ep["sound"]
    ks = [(T(a), v) for a, v in S["drone"]]
    lv = np.interp(t, [a for a, _ in ks], [v for _, v in ks])
    dr = sum(a * np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * 0.07 * t + i)) for i, (f, a) in
             enumerate(((41.2, 0.5), (41.9, 0.5), (61.9, 0.25), (87.5, 0.14), (123.6, 0.08), (131.0, 0.07))))
    out += (0.14 * lv * dr)[:, None]
    u = np.arange(int(3.0 * SR)) / SR
    boom = np.sin(2 * np.pi * (34 * u + 14 * (1 - np.exp(-u * 5)))) * np.exp(-u * 1.6)
    for a, g in S.get("booms", []):
        add(T(a), boom, g)
    w = np.arange(int(0.3 * SR)) / SR
    th = np.sin(2 * np.pi * 48 * w) * np.exp(-w * 17)
    beats = list(S.get("heart", [])) + [(c["id"], c["id"] + "_e") for c in ep["choices"]]
    for a, b in beats:
        x, gap = T(a), 0.86
        while x < T(b) - 0.25:
            add(x, th, 0.26), add(x + 0.23, th, 0.17)
            x, gap = x + gap, max(0.56, gap * 0.965)
    for a, g in S.get("sting", []):
        v = np.arange(int(2.6 * SR)) / SR
        cl = sum(np.sin(2 * np.pi * f * v * (1 + 0.004 * np.sin(2 * np.pi * 6 * v + f))) / (1 + i * 0.25) for i, f in enumerate((311, 329, 466, 494, 698, 740, 1108)))
        add(T(a), cl / 5 * np.minimum(1, v / 0.02) * np.exp(-v * 1.3) + 0.5 * band(rng.normal(size=len(v)), 300, 3000) * np.exp(-v * 9), g)
    # the choice: the scene ducks, a wooden tick for every second (the last ones closer), a click when it freezes
    vo = load(ROOT / f"assets/horror/{slug}_vo.mp3")
    vo = np.pad(vo, (0, max(0, n - len(vo))))[:n]
    v = np.arange(int(0.12 * SR)) / SR
    tick = (np.sin(2 * np.pi * 1850 * v) * np.exp(-v * 90) + 0.6 * np.sin(2 * np.pi * 920 * v) * np.exp(-v * 60))
    clunk = np.sin(2 * np.pi * 95 * v) * np.exp(-v * 38) + 0.5 * band(rng.normal(size=len(v)), 500, 3500) * np.exp(-v * 70)
    env = np.ones(n)
    for c in ep["choices"]:
        a, b, r0, r1, ag = T(c["id"]), T(c["id"] + "_e"), T(c["rewind"]), T(c["rewind"] + "_e"), T(c["again"])
        for x0, x1, k in ((a, b, 0.42), (r0, r1, 0.0), (r1, ag, 0.5)):
            env *= 1 - (1 - k) * np.clip((t - x0) / 0.05, 0, 1) * np.clip((x1 - t) / 0.05, 0, 1)
    dry = out.copy()
    out *= env[:, None]
    tape = load(ROOT / "assets/horror/sfx/vhs_rewind.mp3")
    for c in ep["choices"]:
        a, b, r0, r1, ag = T(c["id"]), T(c["id"] + "_e"), T(c["rewind"]), T(c["rewind"] + "_e"), T(c["again"])
        add(a, clunk, 0.30)
        for k in range(5):
            add(a + k, tick, 0.10 + 0.018 * k, 0.42 + 0.16 * (k % 2))
            if k >= 3:
                add(a + k + 0.5, tick, 0.09)
        if c.get("late"):                                       # nothing runs backwards: the answer comes much later
            add(T(c["late"][2]), clunk, 0.42), add(T(c["late"][3]), clunk, 0.30)
            continue
        # the wrong branch, backwards: read the finished mix from its end to its start on the same curve as the picture
        L = int((r1 - r0) * SR)
        q = np.arange(L) / L
        e = 0.35 * q + 0.65 * q * q * (3 - 2 * q)
        src = (r0 - (r0 - b) * np.minimum(1, e / 0.965)) * SR
        wet = dry.mean(1) * 1.1 + vo * 0.8
        y = np.interp(np.clip(src, 0, n - 2), np.arange(n), wet)
        y = band(y, 350, 7000) * 0.30 * np.clip(q / 0.05, 0, 1) * np.clip((1 - q) / 0.06, 0, 1)
        add(r0, y, 1.0)
        # the machine: clunk, whirr up to speed, clunk; the recording is 3 s long, so keep both ends and shorten the middle
        x = tape / (np.abs(tape).max() + 1e-9)
        k0, k1 = int(0.95 * SR), int(0.55 * SR)
        mid = max(0, L + int(0.12 * SR) - k0 - k1)
        xf = int(0.08 * SR)
        z = np.concatenate([x[:k0], x[k0:k0 + mid]])
        tail = x[int(2.88 * SR) - k1:int(2.95 * SR)]
        zz = np.zeros(max(len(z), L - k1 + int(0.1 * SR) + len(tail)))
        zz[:len(z)] += z * np.concatenate([np.ones(max(0, len(z) - xf)), np.linspace(1, 0, min(xf, len(z)))])
        i0 = L - k1 + int(0.05 * SR)
        zz[i0:i0 + len(tail)] += tail * np.concatenate([np.linspace(0, 1, xf), np.ones(len(tail) - xf)])
        add(r0 - 0.02, zz, 0.62)
        add(r1 - 0.01, clunk, 0.42)
        add(ag, clunk, 0.18)
    for a, b in ep.get("mute", []):
        out *= (1 - np.clip((t - T(a)) / 0.03, 0, 1) * np.clip((T(b) - t) / 0.03, 0, 1))[:, None]
    cut = T(ep["black_from"]) if ep.get("black_from") else T.end
    out *= (np.clip((cut + 0.05 - t) / 0.05, 0, 1) * np.clip(t / 0.05, 0, 1))[:, None]
    print("peak %.2f" % np.abs(out).max())
    out = under(np.tanh(out * 1.15) * 0.9, vo)
    wav = Path(f"/tmp/{slug}_bed.wav")
    with wave.open(str(wav), "wb") as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(SR)
        f.writeframes((out * 32767).astype("<i2").tobytes())
    dst = ROOT / f"assets/horror/{slug}_bed.mp3"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(wav), "-b:a", "192k", str(dst)], check=True)
    wav.unlink()
    print(dst)


if __name__ == "__main__":
    main(sys.argv[1])
