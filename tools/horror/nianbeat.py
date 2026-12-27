"""EP92: when the drum is hit, and how far the dance is. Plain Python: the picture (tangren.py, noshoes.py) and the sound (synth.py) both read it, so the sticks land when you hear them."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]
_got = {}


def marks():
    if not _got:
        d = json.loads((HERE / "assets/horror/noshoes_vo.json").read_text())
        _got.update(d["marks"], end=d["end"])
    return _got


NIGHT, STREET, FAST, SLOW, ONE = 0.56, 0.50, 0.34, 0.98, 0.62   # seconds to a beat


def parts():
    """(from, to, what): where somebody is drumming."""
    q = marks()
    return dict(hook=(0.0, q["a2"] - 0.20), bang=q["noise"], street=(q["b1"] - 0.30, q["looked"] - 0.05), on=(q["kept1"] - 0.62, q["broke"]), ending=(q["played1"] + 0.10, q["bows"] - 0.05), bows=(q["bows"], q["gone"]), night=(q["g1"] - 0.15, q["end"]))


def _run(t):
    """The beat of what goes on in the street, from 0 at b1 - 0.30, slower and faster as told."""
    q = marks()
    t0, a, b, c = q["b1"] - 0.30, q["slowed"] - 0.15, q["looked2"] - 0.10, q["sped"] - 0.10
    n = min(t, a) - t0
    n /= STREET
    if t > a:                                                   # it runs down
        u = min(t, b) - a
        n += u / STREET + (1 / SLOW - 1 / STREET) * u * u / (2 * (b - a))
    if t > b:
        n += (min(t, c) - b) / SLOW
    if t > c:
        n += (t - c) / FAST
    return n


def phase(t):
    """Beats since something. It is a whole number of bars at the loop."""
    q, p = marks(), parts()
    if t < p["hook"][1]:
        return t / NIGHT
    if t >= q["g1"] - 0.15:
        return (t - q["end"]) / NIGHT
    return _run(t)


# one bar of four beats, in halves of a beat: (when, hand, how hard)
BAR = ((0.0, 1, 1.0), (1.0, 0, 0.66), (2.0, 1, 0.90), (2.5, 0, 0.55), (3.0, 1, 0.78))
BUSY = ((0.0, 1, 1.0), (0.5, 0, 0.50), (1.0, 1, 0.72), (1.5, 0, 0.50), (2.0, 1, 0.95), (2.5, 0, 0.55), (3.0, 1, 0.75), (3.5, 0, 0.60))


def _bars(a, b, bar, fn, off=0.0):
    """Every hit between a and b, found by walking along the beat."""
    out, n0, n1 = [], math.floor((fn(a) - off) / 4) - 1, math.floor((fn(b) - off) / 4) + 1
    for n in range(n0, n1 + 1):
        for x, h, f in bar:
            want = 4 * n + x + off
            lo, hi = a - 4.0, b + 4.0
            if not fn(a) - 1e-6 <= want < fn(b) - 1e-6:
                continue
            lo, hi = a, b
            for _ in range(40):
                m = (lo + hi) / 2
                lo, hi = (m, hi) if fn(m) < want else (lo, m)
            out.append(((lo + hi) / 2, h, f))
    return out


def bows():
    """The three times it bends down."""
    a, b = parts()["bows"]
    return [a + 0.12 + (b - a - 0.35) / 3 * k for k in range(3)]


def hits():
    """All of them: (time, hand 1 right / 0 left, how hard)."""
    q, p = marks(), parts()
    if "hits" in _got:
        return _got["hits"]
    out = _bars(*p["hook"], BAR, lambda t: t / NIGHT)
    out += [(p["bang"], 1, 1.0), (p["bang"] + 0.24, 0, 0.8), (p["bang"] + 0.48, 1, 0.9)]
    c = q["sped"] - 0.10
    out += _bars(*p["street"], BUSY, _run) + _bars(p["on"][0], c, BUSY, _run) + _bars(c, p["on"][1] - 0.12, BUSY, _run) + [(p["on"][1], 1, 1.0)]
    a, b = p["ending"]
    n = int((b - a) / 0.31)
    out += [(a + (b - a) * i / n, 0, 0.45 + 0.35 * i / n) for i in range(n)]
    for t in bows():                                            # a run-up, and the big one
        out += [(t - 0.30 + 0.10 * i, 0, 0.35 + 0.12 * i) for i in range(3)] + [(t, 0, 1.0)]
    out += _bars(*p["night"], BAR, lambda t: (t - q["end"]) / NIGHT)
    _got["hits"] = sorted((round(t, 4), h, f) for t, h, f in out)
    return _got["hits"]


def stick(t, hand, lift=0.17):
    """How high that stick is over the skin (metres): it falls on the hit and jumps back."""
    H = [h for h in hits() if h[1] == hand]
    nxt = min((h[0] for h in H if h[0] >= t - 1e-6), default=1e9)
    lst = max((h[0] for h in H if h[0] < t - 1e-6), default=-1e9)
    a, b = t - lst, nxt - t
    up = lift * (1 - math.exp(-a / 0.075))
    k = min(1.0, max(0.0, b / 0.105))
    return up * k * k * (3 - 2 * k) if b < 0.105 else up


def last(t):
    """Seconds since the drum was last hit, and how hard."""
    H = [h for h in hits() if h[0] <= t + 1e-6]
    return (t - H[-1][0], H[-1][2]) if H else (9.0, 0.0)


if __name__ == "__main__":
    print(parts(), bows(), len(hits()))
    print([round(h[0], 2) for h in hits()])
