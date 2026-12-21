"""Sound bed for a Nightmare Minutes episode, all synthesised: wind, insects, drone, footsteps, heartbeat, hits.
    python tools/horror/bed.py lantern
The spec's sound = dict(hush=time insects stop, heart=(from, to), booms=[times], sting=time, silence=(from, to)).
"""
import importlib.util
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import nstage  # noqa: E402

SR = 44100
rng = np.random.default_rng(7)


def band(x, lo, hi):
    X, f = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (f / hi) ** 4)
    if lo:
        g = g * (1 - 1 / (1 + (f / lo) ** 4))
    y = np.fft.irfft(X * g, len(x))
    return y / (np.abs(y).max() + 1e-9)


def main(slug):
    s = importlib.util.spec_from_file_location("ep", HERE / "eps" / f"{slug}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    st = nstage.Stage(m.EP)
    T, S = st.T, m.EP["sound"]
    n = int(T.end * SR)
    t = np.arange(n) / SR
    env = lambda a, b, f=0.5: np.clip((t - a) / f, 0, 1) * np.clip((b - t) / f, 0, 1)    # noqa: E731
    out = np.zeros((n, 2))
    for c in (0, 1):                                   # wind, different in each ear
        gust = 0.55 + 0.45 * band(rng.normal(size=n), 0, 0.25)
        out[:, c] += 0.16 * band(rng.normal(size=n), 90, 420) * gust + 0.03 * band(rng.normal(size=n), 900, 2600) * gust ** 2
    hush = T(S["hush"])
    for k in range(5):                                 # insects: soft pulsed trills, until everything goes quiet
        f, r, ph, pan = rng.uniform(3300, 4700), rng.uniform(13, 19), rng.uniform(0, 6), rng.uniform(0.2, 0.8)
        trill = np.clip(np.sin(2 * np.pi * r * t + ph), 0, 1) ** 2 * np.clip(np.sin(2 * np.pi * rng.uniform(0.25, 0.5) * t + ph) * 3, 0, 1)
        x = 0.012 * np.sin(2 * np.pi * f * t) * trill * env(-1, hush, 0.12)
        out += np.stack([x * (1 - pan), x * pan], 1)
    tense = np.interp(t, [0, 4, hush, hush + 1, T.end], [0.35, 0.2, 0.45, 0.75, 1.0])
    dr = sum(a * np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * 0.07 * t + i)) for i, (f, a) in
             enumerate(((41.2, 0.5), (41.9, 0.5), (61.9, 0.25), (87.5, 0.14), (123.6, 0.08), (131.0, 0.07))))
    out += (0.13 * tense * dr)[:, None]

    def add(at, y, g=1.0, pan=0.5):
        i = int(at * SR)
        if 0 <= i < n:
            y = y[:n - i]
            out[i:i + len(y)] += np.stack([y * (1 - pan), y * pan], 1) * 2 * g
    # footsteps: one on each beat of the walking bob while the camera really moves
    k = 0
    for j in range(int(T.end * 1.8)):
        at = (j + 0.5) / 1.8
        (_, sp) = st.cam_at(at)
        if sp > 0.35:
            L = int(0.16 * SR)
            u = np.arange(L) / SR
            y = band(rng.normal(size=L), 250, 2400) * np.exp(-u * 32) + 0.6 * np.sin(2 * np.pi * 70 * u) * np.exp(-u * 45)
            add(at + rng.uniform(-0.02, 0.02), y, 0.085 * rng.uniform(0.7, 1.1), 0.42 + 0.16 * (k % 2))
            k += 1
    u = np.arange(int(3.2 * SR)) / SR
    boom = np.sin(2 * np.pi * (34 * u + 14 * (1 - np.exp(-u * 5)))) * np.exp(-u * 1.5)
    for b in S.get("booms", []):
        add(T(b), boom, 0.34)
    a, b = (T(x) for x in S["heart"])
    x, gap = a, 0.95
    w = np.arange(int(0.3 * SR)) / SR
    thump = np.sin(2 * np.pi * 48 * w) * np.exp(-w * 17)
    while x < b:
        add(x, thump, 0.24)
        add(x + 0.24, thump, 0.16)
        x, gap = x + gap, max(0.62, gap * 0.975)
    if S.get("silence"):
        a, b = (T(x) for x in S["silence"])
        out *= (1 - 0.93 * env(a, b, 0.06))[:, None]
    at = T(S["sting"])                                 # the reveal: a bowed, dissonant cluster over a hit
    u = np.arange(int(2.6 * SR)) / SR
    cl = sum(np.sin(2 * np.pi * f * u * (1 + 0.004 * np.sin(2 * np.pi * 6 * u + f))) / (1 + i * 0.25)
             for i, f in enumerate((311, 329, 466, 494, 698, 740, 1108)))
    y = cl / 5 * np.minimum(1, u / 0.02) * np.exp(-u * 1.3) + 0.5 * band(rng.normal(size=len(u)), 300, 3000) * np.exp(-u * 9)
    add(at, y, 0.20)
    add(at, boom[:len(u)], 0.45)
    cut = T(m.EP["black_from"]) if m.EP.get("black_from") else T.end
    out *= np.clip((cut + 0.05 - t) / 0.05, 0, 1)[:, None]       # the picture cuts to black: so does the sound
    out *= np.clip(t / 0.05, 0, 1)[:, None]
    print("peak", np.abs(out).max())
    out = np.tanh(out * 1.1) * 0.9
    wav = Path(f"/tmp/{slug}_bed.wav")
    with wave.open(str(wav), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((out * 32767).astype("<i2").tobytes())
    dst = nstage.ROOT / f"assets/horror/{slug}_bed.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-b:a", "192k", str(dst)], check=True)
    wav.unlink()
    print(dst)


if __name__ == "__main__":
    main(sys.argv[1])
