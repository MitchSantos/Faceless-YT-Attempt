"""Decision stories: a POV film that freezes on a choice, plays the wrong one, rewinds like a tape to the same frame, and
goes on with the right one.

EP adds to a normal episode:
    choices = [dict(id="c1", title="WHAT DO YOU DO?", a="RUN", b="KEEP WALKING", wrong="a", rewind="rw1", again="b1+1.2")]
        c1 .. c1_e      the picture is frozen, two options, a five second countdown
        c1_e .. rw1     the wrong branch
        rw1 .. rw1_e    the wrong branch runs backwards, tape-style, and lands on the frozen frame
        rw1_e .. again  the frozen frame once more: the wrong option struck out, the right one lit
    camera = keys (time, (x, y, z), yaw, pitch, roll, lens[, "cut"]) or (time, "@c1"): exactly the state of the frozen frame
    wolf   = keys (time, x, y, heading, gait, dict(...)[, "cut"]) or (time, "@c1")
    build(st) makes the world; animate(st, f) poses everything else for frame record f.
"""
import importlib.util
import json
import math
import random
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import nstage  # noqa: E402

FPS = 24


class Clock(nstage.Clock):
    def __init__(self, ep):
        v = json.loads((ROOT / f"assets/horror/{ep['slug']}_vo.json").read_text())
        self.beats, self.marks, self.end, self.words = v["beats"], v["marks"], v["end"], v["words"]

    def __call__(self, x):
        if isinstance(x, (int, float)):
            return float(x)
        import re
        t = 0.0
        for sign, tok in re.findall(r"([+-]?)\s*([^+-]+)", x.replace(" ", "")):
            v = self.end if tok == "end" else self.marks[tok] if tok in self.marks else float(tok)
            t += -v if sign == "-" else v
        return t


def pchip(ts, vs, t):
    """Smooth through every key, never past one (monotone cubic). ts rising, vs keys x channels."""
    if len(ts) == 1 or t <= ts[0]:
        return vs[0]
    if t >= ts[-1]:
        return vs[-1]
    i = int(np.searchsorted(ts, t, side="right")) - 1
    h = np.diff(ts)
    d = np.diff(vs, axis=0) / h[:, None]

    def slope(k):
        if k == 0 or k == len(ts) - 1:
            return np.zeros(vs.shape[1])
        a, b = d[k - 1], d[k]
        w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
        with np.errstate(divide="ignore", invalid="ignore"):
            m = (w1 + w2) / (w1 / a + w2 / b)
        return np.where(a * b > 0, np.nan_to_num(m), 0.0)
    u = (t - ts[i]) / h[i]
    m0, m1 = slope(i) * h[i], slope(i + 1) * h[i]
    return vs[i] * (1 + 2 * u) * (1 - u) ** 2 + m0 * u * (1 - u) ** 2 + vs[i + 1] * u * u * (3 - 2 * u) + m1 * u * u * (u - 1)


class Track:
    """Keys of numbers with cuts; a key may be a reference to an earlier moment ("@c1")."""

    def __init__(self, T, keys, parse, linear=False):
        self.seg, self.linear = [], linear                    # [(times, values, steps)]
        for k in keys:
            t, cut = T(k[0]), k[-1] == "cut" or isinstance(k[1], str)
            if isinstance(k[1], str):
                v, st = self.at(T(k[1][1:]))
            else:
                v, st = parse(k)
            if cut or not self.seg:
                self.seg.append(([], [], []))
            s = self.seg[-1]
            s[0].append(t), s[1].append(np.array(v, float)), s[2].append(st)

    def segment(self, t):
        for s in reversed(self.seg):
            if s[0][0] <= t + 1e-6:
                return s
        return self.seg[0]

    def at(self, t):
        ts, vs, st = self.segment(t)
        i = max(0, int(np.searchsorted(ts, t + 1e-6, side="right")) - 1)
        return pchip(np.array(ts), np.stack(vs), t), st[i]


WK = ("low", "sit", "yaw", "nod", "jaw", "eyes", "z", "pitch", "s", "lie")


class Stage:
    def __init__(self, ep):
        self.ep, self.T = ep, Clock(ep)
        T = self.T
        self.n_frames = int(round(T.end * FPS))
        self.frozen, self.resume = [], []                     # (t0, t1, shown moment), (time, moment it continues from)
        for c in ep["choices"]:
            m, r = c["id"], c["rewind"]
            t = T(m)
            self.frozen += [(t, T(m + "_e"), t), (T(r), T(c["again"]), t)]
            self.resume.append((T(c["again"]), t))
        self.cam = Track(T, ep["camera"], lambda k: ((*k[1], *k[2:6]), None))
        ws = ep.get("wolf")
        dflt = dict(low=0, sit=0, yaw=0, nod=0, jaw=0, eyes=1, z=0, pitch=0, s=1, lie=0)
        self.wt = Track(T, ws, lambda k: ((k[1], k[2], k[3], *[{**dflt, **k[5]}[q] for q in WK]), k[4])) if ws else None
        self.records()

    def shown(self, t):
        """The story moment on screen at output time t: frozen stretches show their one frame."""
        for a, b, m in self.frozen:
            if a - 1e-6 <= t < b - 1e-6:
                return m, True
        return t, False

    def records(self):
        """Everything that adds up over time (steps taken, metres walked), continuous through freezes and rewinds."""
        F, by_t = [], {}
        res = {int(round(a * FPS)): int(round(m * FPS)) for a, m in self.resume}
        for i in range(self.n_frames):
            t = i / FPS
            te, fr = self.shown(t)
            j = int(round(te * FPS))
            if fr and j < i:
                F.append(dict(F[j], still=i > 0 and self.shown((i - 1) / FPS) == (te, True), i=i))
                continue
            v, _ = self.cam.at(t)
            f = dict(i=i, t=t, still=False, pos=v[:3], yaw=v[3], pitch=v[4], roll=v[5], lens=v[6])
            p = F[res[i]] if i in res else (F[-1] if F else None)
            cont = p is not None and self.cam.segment(t) is self.cam.segment(p["t"]) or i in res
            sp = float(np.linalg.norm((v - (self.cam.at(t - 1 / FPS)[0]))[:2]) * FPS) if cont and i not in res and i else (p["sp"] if p else 0)
            sp = p["sp"] + (sp - p["sp"]) * 0.22 if cont and p else sp
            f["sp"] = sp
            # how much the walking camera wobbles: the same speed, but every shot starts with its OWN speed, not with that of the shot before the cut
            if cont and p:
                f["wob"] = p["wob"] + (float(np.linalg.norm((v - (self.cam.at(t - 1 / FPS)[0]))[:2]) * FPS) - p["wob"]) * 0.22 if i not in res else p["wob"]
            else:
                f["wob"] = float(np.linalg.norm((self.cam.at(t + 1 / FPS)[0] - v)[:2]) * FPS) if self.cam.segment(t + 1 / FPS) is self.cam.segment(t) else 0.0
            f["tau"] = (p["tau"] if p else -1 / FPS) + 1 / FPS
            f["step"] = (p["step"] if p else 0.0) + (min(1.95, 0.9 + 0.95 * sp) if sp < 2 else 2.75) / FPS * (sp > 0.08)
            if self.wt:
                w, g = self.wt.at(t)
                ws = self.wt.segment(t)
                same = p is not None and (ws is self.wt.segment(p["t"]) or i in res)
                f["wolf"], f["gait"] = w, g
                f["dist"] = p["dist"] + (float(np.hypot(*(w[:2] - p["wolf"][:2]))) if i not in res else 0.0) if same else 0.0
            F.append(f)
        self.F = F

    # ------------------------------------------------ render side
    def build(self):
        self.sc = self.ep["build"](self)
        return self.sc, {}

    def pose(self, sc, O, i):
        import bpy
        from mathutils import Euler, Matrix, Vector
        f = self.F[min(i, len(self.F) - 1)]
        t, k = f["tau"], min(1.0, f["wob"] / 1.0)
        run = max(0.0, min(1.0, (f["wob"] - 1.8) / 1.5))
        ph = 2 * math.pi * f["step"]
        n = lambda a, p: math.sin(t * a + p) * 0.6 + math.sin(t * a * 2.3 + p * 1.7) * 0.4    # noqa: E731
        if any(self.T(p) <= f["t"] < self.T(q) for p, q in self.ep.get("still", ())):         # a camera that stands on a shelf
            n, k, run = lambda a, p: 0.0, 0.0, 0.0
        for p, q, less in self.ep.get("ride", ()):              # a camera that is carried along on wheels, not by somebody running
            if self.T(p) <= f["t"] < self.T(q):
                k, run = k * less, run * less
        if self.ep.get("steady"):                               # a long lens: the hand shakes less, or the picture would jump about
            n0, q = n, min(1.0, self.ep["steady"] / f["lens"])
            n = lambda a, p: q * n0(a, p)    # noqa: E731
        amp = 0.022 * k + 0.050 * run
        pos = Vector(f["pos"]) + Vector((0.012 * n(0.7, 1.3) + (0.018 * k + 0.03 * run) * math.sin(ph / 2), 0,
                                         0.008 * n(0.9, 4) - amp * abs(math.sin(ph / 2))))
        yaw = f["yaw"] + 0.7 * n(0.5, 2.1) + (0.5 * k + 1.6 * run) * math.sin(ph / 2 + 0.6)
        pitch = f["pitch"] + 0.5 * n(0.6, 5.2) + (0.45 * k + 1.8 * run) * math.sin(ph)
        roll = f["roll"] + 0.4 * n(0.4, 0.7) + 1.8 * run * math.sin(ph / 2)
        rot = Euler((math.radians(90 + pitch), 0, math.radians(-yaw)), "XYZ").to_matrix() @ Matrix.Rotation(math.radians(-roll), 3, "Z")
        f["cam"] = Matrix.Translation(pos) @ rot.to_4x4()
        self.cam_o.matrix_world = f["cam"]
        self.cam_o.data.lens = f["lens"]
        focus = self.ep.get("focus", 5.0)
        focus = focus(self, f) if callable(focus) else focus
        if self.wt:
            w = f["wolf"]
            q = dict(zip(WK, w[3:]))
            if "beast" in self.ep:
                q = self.ep["beast"](self, f, q)
            self.wolf.pose(w[0], w[1], w[2], dist=f["dist"], gait=f["gait"], sit=q["sit"], look=(q["yaw"], q["nod"]), low=q["low"],
                           jaw=q["jaw"], eyes=q["eyes"], z=self.ep.get("floor", 0.165) + q["z"], pitch=q["pitch"], s=q["s"], t=t, lie=q["lie"])
            h = f["cam"].inverted() @ self.wolf.head
            if q["s"] > 0.1 and h.z < -0.3 and abs(h.x / h.z) < 0.6 and abs(h.y / h.z) < 0.9:
                focus = -h.z
        self.cam_o.data.dof.focus_distance = focus
        was = getattr(self, "was_", None)                       # the picture posed just before this one
        cut = was is None or was[0] != i - 1 or (Vector(f["pos"]) - was[1]).length > 0.25 or abs(f["yaw"] - was[2]) > 8 or abs(f["lens"] - was[3]) > 1.5
        self.was_ = (i, Vector(f["pos"]), f["yaw"], f["lens"])
        again, rounds = 0, 3 if cut else 1                      # places that are read back (heads that turn to someone) need one round after a set was put up or built
        while again < rounds:
            if again:
                bpy.context.view_layer.update()
            if "bengal" in sys.modules:
                sys.modules["bengal"].Hand.fresh()
            had = len(getattr(self, "got", ()))
            self.ep["animate"](self, f)
            if len(getattr(self, "got", ())) > had:             # something was built in the middle of a shot, and what stood there already was put away: this picture once more
                rounds = again + 3
            again += 1
        for o in bpy.data.objects:                              # what is put away stands far out behind us: sink it, or it is a dot on the horizon when we look that way
            if o.parent is None and o.location.y <= -399 and abs(o.location.x) < 1e-3 and o.location.z > -60:
                o.location.z = -80.0
        return {"pts": {}, "still": f["still"]}


# ---------------------------------------------------------------- the tape
class Tape:
    """What a VCR shows while it rewinds with the picture on: the heads cross several tracks at once, so the picture is cut into
    bands from slightly different moments, split by rolling bars of noise; colour is mostly lost; the top of the frame bends."""

    def __init__(self, W, H):
        self.W, self.H = W, H
        self.y = np.arange(H, dtype=np.float32)
        r = np.random.default_rng(3)
        n = r.random((H + 600, W // 6 + 200)).astype(np.float32)
        for _ in range(2):
            n = (n + np.roll(n, 1, 1) + np.roll(n, 2, 1)) / 3        # noise on tape is stretched along the line
        self.n = (n - n.mean()) / n.std()

    def streaks(self, g):
        oy, ox = g.integers(0, 600), g.integers(0, 200)
        return np.repeat(self.n[oy:oy + self.H, ox:ox + self.W // 6], 6, axis=1)[:, :self.W]

    def __call__(self, frames, amount, i, speed=1.0):
        """frames: 4 pictures (HxWx3 float) for the bands. amount 0..1."""
        H, W, y = self.H, self.W, self.y
        g = np.random.default_rng(1000 + i)
        A = float(amount)
        bars = [((k / 3 - i * 0.047 * speed + 0.012 * math.sin(i * 1.7 + k)) % 1.0) * (H + 200) - 100 for k in range(3)]
        hw = (26 + 46 * A) * (1 + 0.25 * g.random(3))
        band = np.zeros(H, int)
        for b in bars:
            band += (y > b).astype(int)
        shift = g.normal(0, 1.6 * A, H) + 7 * A * np.sin(y / 90 + i * 0.9) + 5 * A * np.sin(y / 23 + i * 2.1)
        nb = np.zeros(H, np.float32)
        for b, h in zip(bars, hw):
            e = np.exp(-((y - b) / h) ** 2)
            nb = np.maximum(nb, e)
            tear = np.exp(-np.clip(y - b, 0, None) / 130) * (y > b)       # the picture leans over after each bar, then recovers
            shift += A * (e * g.normal(0, 60, H) + tear * 95 * (1 if i % 2 else 0.75))
        shift += A * 120 * np.exp(-y / 70) * math.sin(i * 0.8 + 0.5)            # flagging at the top
        jy = int(round(A * g.normal(0, 5)))
        yy = np.clip(np.arange(H) + jy, 0, H - 1)
        xs = (np.arange(W)[None, :] + shift[:, None].astype(int)).clip(0, W - 1)
        img = np.stack([frames[k % len(frames)] for k in range(4)])[band % 4, yy][np.arange(H)[:, None], xs]
        # colour: luma survives; chroma smears sideways, slips and mostly drops out
        Y = img @ np.array((0.299, 0.587, 0.114), np.float32)
        C = img - Y[..., None]
        m = max(1, int(26 * A) // 2 * 2 + 1)
        cs = np.cumsum(np.pad(C, ((0, 0), (m // 2 + 1, m // 2), (0, 0)), mode="edge"), axis=1)
        C = (cs[:, m:] - cs[:, :-m])[:, :W] / m
        C = np.roll(C, int(16 * A), axis=1)
        keep = (1 - 0.86 * A) + 0.5 * A * (g.random(H) < 0.03)[:, None]
        soft = (np.roll(Y, 1, 1) + Y + np.roll(Y, -1, 1) + np.roll(Y, -2, 1)) / 4
        Y = Y * (1 - A) + A * (soft + 0.55 * (soft - np.roll(soft, 5, 1)))       # ringing on edges
        Y = Y * (1 + 0.55 * A) + 0.055 * A
        out = Y[..., None] + C * keep[..., None]
        s = self.streaks(g)
        a = (nb[:, None] * A) * np.clip(0.55 + 0.55 * s, 0, 1)
        out = out * (1 - a[..., None]) + a[..., None] * np.clip(0.62 + 0.42 * s, 0, 1.1)[..., None]
        fl = (s > 3.0 - 0.25 * A) & (g.random(H)[:, None] < 0.35)               # loose dropouts between the bars
        out[fl] = out[fl] * (1 - 0.85 * A) + 0.85 * A
        hs = int(44 * min(1, A * 2))                                             # head switching at the very bottom
        if hs > 4:
            sh = np.roll(out[-hs:], 140, axis=1)
            out[-hs:] = sh * 0.55 + np.clip(0.35 + 0.35 * s[-hs:], 0, 1)[..., None] * 0.45
        out *= 1 - 0.10 * A * ((np.arange(H) // 2) % 2)[:, None, None]
        return out


def osd(text, sym, size=7):
    """Blocky recorder lettering: drawn tiny, scaled up without smoothing. sym: "rew", "pause" or "play"."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(str(ROOT / "assets/fonts/Inter-Black.otf"), 11)
    im = Image.new("L", (110, 15), 0)
    d = ImageDraw.Draw(im)
    if sym == "rew":
        for x in (1, 8):
            d.polygon([(x, 7), (x + 6, 2), (x + 6, 12)], fill=255)
        x0 = 19
    elif sym == "pause":
        d.rectangle((1, 2, 3, 12), fill=255), d.rectangle((6, 2, 8, 12), fill=255)
        x0 = 13
    else:
        d.polygon([(1, 2), (1, 12), (9, 7)], fill=255)
        x0 = 14
    d.text((x0, 7), text, font=f, fill=255, anchor="lm")
    im = im.point(lambda v: 255 if v > 95 else 0)
    im = im.crop((0, 0, im.getbbox()[2] + 1, 15))
    return im.resize((im.width * size, im.height * size), Image.NEAREST)


# ---------------------------------------------------------------- finish
def _init(ep, fd, tmp):
    nstage._finish_init(dict(ep, slug=ep["slug"]), fd, tmp)
    g = nstage.G
    g["st"], g["T"] = Stage(ep), Clock(ep)
    for w in g["T"].words if ep.get("colon") else ():           # colon=True: a caption always ends at a colon
        w["cut"] = w["w"].endswith(":")
    g["caps"] = nstage._chunks(g["T"].words)
    g["tape"] = Tape(g["post"].W, g["post"].H)
    g["cache"] = {}


def _graded(j):
    """The finished picture of rendered frame j (graded), without letters."""
    g = nstage.G
    if j in g["cache"]:
        return g["cache"][j]
    post, st = g["post"], g["st"]
    j = max(0, min(st.n_frames - 1, j))
    f = next((x for x in (g["fd"] / f"f_{j + 1:04d}.png", g["fd"] / f"still_{j + 1:04d}.png") if x.exists()), None)
    if f is None:
        return None
    g["i"] = j
    a = post.load(f)
    if "shimmer" in g["ep"]:                                  # (T, t) -> (top, bottom, pixels) or None: heat haze
        q = g["ep"]["shimmer"](g["T"], j / FPS)
        a = post.shimmer(a, j / FPS, *q) if q else a
    a = getattr(post, g["ep"].get("look", "cine"))(a).astype(np.float32)
    for x, y in g["ep"].get("black", []):
        if g["T"](x) <= j / FPS < g["T"](y):
            a = a * 0
    if len(g["cache"]) > 5:
        g["cache"].pop(next(iter(g["cache"])))
    g["cache"][j] = a
    return a


def _card(img, c, t, T, mode, k=1.0):
    """The choice. mode "ask" (with countdown) or "answer" (the wrong one struck out, the right one lit)."""
    from PIL import Image, ImageDraw, ImageFont
    W, H = img.size
    F = lambda n: ImageFont.truetype(str(ROOT / "assets/fonts/Inter-Black.otf"), n)    # noqa: E731
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    A = lambda v: int(v * k)    # noqa: E731
    late = mode == "late"                                                       # answered long after it was asked, over the running picture
    mode = "answer" if late else mode
    wide = d.textlength(c["title"], font=F(76))                                 # a long question gets smaller letters, never cut-off ones
    d.text((W / 2, 330), c["title"], font=F(int(76 * min(1.0, 0.915 * W / wide))), fill=(250, 246, 238, A(255)), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0, A(190)))
    if mode == "ask":
        left = T(c["id"] + "_e") - t
        n, cx, cy, r = max(1, math.ceil(left - 1e-3)), W / 2, 505, 74
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(8, 8, 10, A(170)), outline=(255, 255, 255, A(60)), width=11)
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * left / 5.0, fill=(236, 70, 48, A(255)), width=11)
        pop = 1 + 0.25 * max(0, 1 - (n - left) / 0.16)
        d.text((cx, cy), str(n), font=F(int(80 * pop)), fill=(250, 246, 238, A(255)), anchor="mm")
    for i, key in enumerate("ab"):
        y0, x0, x1 = 1262 + i * 142, 70, W - 190
        slide = 1 - (1 - min(1, max(0, (t - T(c["id"]) - 0.08 * i) / 0.22))) ** 3 if mode == "ask" else 1
        x0, x1 = x0 - (1 - slide) * 500, x1 - (1 - slide) * 500
        bad, good = mode == "answer" and key in c["wrong"], mode == "answer" and key not in c["wrong"]
        since = t - T(c["late"][2 if bad else 3]) + (0.55 if good else 0.0) if late else t - T(c["rewind"] + "_e")
        bad = bad and not (late and since < 0)
        gk = min(1, max(0, (since - 0.55) / 0.2)) if good else 0
        fill = (44, 10, 9, A(215)) if bad else (12 + int(24 * gk), 13 + int(62 * gk), 15 + int(22 * gk), A(218))
        line = (222, 62, 44, A(255)) if bad else (244, 240, 230, A(255)) if not good else (244 - int(130 * gk), 240 - int(14 * gk), 230 - int(110 * gk), A(255))
        d.rounded_rectangle((x0, y0, x1, y0 + 122), 32, fill=fill, outline=line, width=6)
        d.ellipse((x0 + 22, y0 + 20, x0 + 104, y0 + 102), fill=line)
        d.text((x0 + 63, y0 + 61), key.upper(), font=F(50), fill=(14, 13, 13, A(255)), anchor="mm")
        s = 50
        while d.textlength(c[key], font=F(s)) > x1 - x0 - 190:
            s -= 2
        d.text((x0 + 130, y0 + 61), c[key], font=F(s), fill=(250, 246, 238, A(120 if bad else 255)), anchor="lm")
        if bad:                                                             # struck out, stroke by stroke
            u = min(1, max(0, (since - 0.12) / 0.22))
            w = d.textlength(c[key], font=F(s))
            d.line((x0 + 122, y0 + 66, x0 + 122 + (w + 18) * u, y0 + 58), fill=(236, 70, 48, A(255)), width=11)
    return Image.alpha_composite(img, lay)


def cap_height(ep, T, caps, j, t):
    """How high caption j stands at t. EP["cap_y"] says it by time; but one caption never changes its height within one shot: the height it has most of the time wins."""
    R = ep.get("cap_y", [])
    if not R:
        return 1400
    R = [(T(p), T(q), h) for p, q, h in R]
    cuts = [T(k[0]) for k in ep.get("camera", []) if k[-1] == "cut" or isinstance(k[1], str)]
    lo = max([caps[j]["s"] - 0.04] + ([caps[j - 1]["e"]] if j else []) + [c for c in cuts if c <= t + 1e-6])
    hi = min([caps[j]["e"]] + [c for c in cuts if c > t + 1e-6])
    n = [q / 24 for q in range(math.ceil(lo * 24 - 1e-6), int(hi * 24) + 2) if q / 24 < hi - 1e-9] or [t]
    y = [next((h for p, q, h in R if p <= v < q), 1400) for v in n]
    return max(reversed(y), key=y.count)


def _frame(i):
    from PIL import Image, ImageDraw
    g = nstage.G
    ep, T, st, post = g["ep"], g["T"], g["st"], g["post"]
    if (g["fd"] / "only.txt").exists() and str(i) not in (g["fd"] / "only.txt").read_text().split():
        return
    t = i / FPS
    card, tape, a = None, None, None
    for c in ep["choices"]:
        c0, ce, r0, re, ag = T(c["id"]), T(c["id"] + "_e"), T(c["rewind"]), T(c["rewind"] + "_e"), T(c["again"])
        fc = int(round(c0 * FPS))
        if c0 <= t < ce:
            a, card = _graded(fc), (c, "ask", min(1, (t - c0) / 0.12))
            tape = ("PAUSE", "pause", 1.0)
        elif r0 <= t < re:                                                     # backwards, through frames that really happened
            u = (t - r0) / (re - r0)
            e = u * u * (3 - 2 * u)
            e = 0.35 * u + 0.65 * e
            last, first = r0 * FPS - 1, ce * FPS
            src = last + (first - last) * min(1.0, e / 0.965)
            sp = abs(last - first) * (0.35 + 0.65 * 6 * u * (1 - u)) / ((re - r0) * FPS)
            amt = min(1, u / 0.07) * min(1, max(0, (1 - u) / 0.10)) ** 0.7
            fr = [_graded(int(round(min(last, max(first, src + k * sp * 0.8))))) for k in range(4)]
            if e >= 0.965:                                                     # home: the very frame we froze on
                fr = [_graded(fc)] * 4
            fr = [x if x is not None else np.zeros((post.H, post.W, 3), np.float32) for x in fr]
            a = g["tape"](fr, 0.12 + 0.88 * amt if u < 0.97 else amt, i, 0.6 + sp / 3)
            left = max(0.0, (src - ce * FPS) / FPS)
            tape = (f"REW -0:{int(left):02d}:{int(left % 1 * FPS):02d}", "rew", 1.0)
        elif re <= t < ag:
            a, card = _graded(fc), (c, "answer", min(1, (ag - t) / 0.18))
            if t - re < 0.8:
                tape = ("PAUSE", "pause", 1.0)
        elif ag <= t < ag + 0.9 or ce <= t < ce + 0.7:
            s = t - (ag if t >= ag else ce)
            tape = ("PLAY", "play", 1.0 if s < 0.6 else 0.0)
        if c.get("late") and T(c["late"][0]) <= t < T(c["late"][1]):           # (from, until, wrong one struck out, right one lit)
            card = (c, "late", min(1, (t - T(c["late"][0])) / 0.15, (T(c["late"][1]) - t) / 0.18))
    if a is None:
        a = _graded(i)
        if a is None:
            return
    if ep.get("black_from") and t >= T(ep["black_from"]):
        a = a * 0
    if card:
        a = a * (1 - (0.12 if card[1] == "late" else 0.30) * card[2])
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    if card:
        img = _card(img, card[0], t, T, card[1], card[2])
    d = ImageDraw.Draw(img)
    if tape and tape[2]:
        m = osd(tape[0], tape[1])
        ox = 70 + (int(3 * math.sin(i * 2.3)) if tape[1] == "rew" else 0)
        img.paste((0, 0, 0, 255), (ox + 5, 131), m)
        img.paste((236, 242, 236, 255), (ox, 126), m)
    if (not card or card[1] == "late") and not (tape and tape[1] == "rew"):
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for j, c in enumerate(g["caps"]):
            if c["s"] - 0.04 <= t < c["e"]:
                k, sz = min(1.0, (t - c["s"] + 0.04) / 0.10), 74
                while d.textlength(c["text"], font=g["font"](sz)) > post.W - 150:
                    sz -= 3
                y = cap_height(ep, T, g["caps"], j, t)          # out of the way of something to read
                d.text((post.W / 2, y), c["text"], font=g["font"](sz), fill=(244, 240, 232, int(255 * k)), anchor="mm", stroke_width=6,
                       stroke_fill=(0, 0, 0, int(200 * k)))
                break
        img = Image.alpha_composite(img, lay)
    img.convert("RGB").save(g["tmp"] / f"o_{i + 1:04d}.jpg", quality=94)


def finish(ep, argv, only=None):
    from multiprocessing import Pool
    T = Clock(ep)
    fd, out = Path(argv[0]), argv[1]
    bed = argv[2] if len(argv) > 2 and argv[2] else str(ROOT / f"assets/horror/{ep['slug']}_bed.mp3")
    slim = {k: v for k, v in ep.items() if not callable(v)}
    with tempfile.TemporaryDirectory() as tmp:
        with Pool(initializer=_init, initargs=(slim, str(fd), only or tmp)) as p:
            p.map(_frame, range(int(round(T.end * FPS))) if only is None else [int(x) for x in argv[3].split(",")], chunksize=6)
        if only:
            return
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/o_%04d.jpg",
                        "-i", str(ROOT / f"assets/horror/{ep['slug']}_vo.mp3"), "-i", bed, "-filter_complex",
                        f"[1:a]volume={ep.get('vo_vol', 1.15)},apad[v];[2:a]volume={ep.get('bed_vol', 0.9)},apad[b];"
                        "[v][b]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]",
                        "-map", "0:v", "-map", "[a]", "-t", f"{T.end}", "-c:v", "libx264", "-crf", "20", "-maxrate", "16M", "-bufsize",
                        "32M", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", out], check=True)
    print(out)


def main(ep):
    argv = sys.argv[1:]
    if len(argv) >= 2 and argv[1].endswith(".mp4"):
        return finish(ep, argv)
    if len(argv) >= 2 and argv[1] == "--cards":              # a few finished frames: OUT_FRAMES --cards OUT_DIR n,n,n
        Path(argv[2]).mkdir(parents=True, exist_ok=True)
        return finish(ep, [argv[0], "x", "", argv[3]], only=argv[2])
    if "--labels-only" in argv:                              # the finish job asks for this; nothing here needs it
        return
    sys.path.insert(0, str(ROOT / "tools/explainer"))
    import kit
    st = Stage(ep)
    kit.run(st.build, st.pose, st.n_frames, default_samples=24)
