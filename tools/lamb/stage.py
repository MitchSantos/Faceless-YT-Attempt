"""Little Lamb Stories stage: one engine for every episode. An episode is a plain spec (tools/lamb/eps/<slug>.py):
the narration, the set, the cast, timed keys for what each one does, the camera shots and the on-screen text.

Times in a spec are numbers (seconds) or strings tied to the narration: "b3" (beat 3 starts), "b3+0.5",
"m:sell-0.3" (a marked word), "end". Beats and marks come from assets/lamb/<slug>_vo.json (tools/lamb/vo.py).

    python tools/lamb/eps/<slug>.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,..]
    python tools/lamb/eps/<slug>.py FRAMES_DIR OUT.mp4 [MUSIC]          # captions, cards, sound (finish job)
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "explainer"))
sys.path.insert(0, str(HERE))
FPS = 24

# ---------------------------------------------------------------- time
class Clock:
    def __init__(self, ep):
        f = ROOT / f"assets/lamb/{ep['slug']}_vo.json"
        if f.exists():
            v = json.loads(f.read_text())
            self.beats, self.marks, self.end, self.words = v["beats"], v["marks"], v["end"], v["words"]
        else:  # blocking before the voice exists: evenly spaced beats
            n = len(ep["vo"]["beats"])
            self.beats = [i * 6.0 for i in range(n)]
            self.marks = {k: 3.0 + 2.0 * i for i, k in enumerate(ep["vo"].get("marks", {}))}
            self.end, self.words = n * 6.0 + 3, []

    def __call__(self, x):
        if isinstance(x, (int, float)):
            return float(x)
        t = 0.0
        for sign, tok in re.findall(r"([+-]?)\s*([^+-]+)", x.replace(" ", "")):
            if tok == "end":
                v = self.end
            elif tok.startswith("m:"):
                v = self.marks[tok[2:]]
            elif tok.startswith("w:"):    # a spoken word: "w:What" (its first use)
                v = next(w["s"] for w in self.words if w["w"].strip('".,?!').startswith(tok[2:]))
            elif tok.startswith("b") and tok[1:].isdigit():
                v = self.beats[int(tok[1:])]
            else:
                v = float(tok)
            t += -v if sign == "-" else v
        return t


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    if isinstance(a, tuple):
        return tuple(lerp(x, y, k) for x, y in zip(a, b))
    return a + (b - a) * k


def pop(t, t0, d=0.35):
    k = (t - t0) / d
    if k <= 0:
        return 0.0
    if k >= 1:
        return 1.0
    return 1 + 0.2 * math.sin(k * math.pi) - (1 - k) ** 2


ARMS = {  # (forward, out) shoulder angles, radians
    "down": (0.1, 0.16), "pray": (-1.1, -0.36), "open": (-0.45, 0.65), "point": (-1.25, 0.25),
    "up": (-2.7, 0.3), "reach": (-1.0, 0.12), "hug": (-1.15, -0.32), "carry": (-0.8, -0.05),
    "shoulder": (-2.2, 0.5), "sling": (-2.9, 0.2), "hold": (-0.7, 0.1), "back": (0.5, 0.15), "hips": (0.35, 0.5),
}

PEOPLE = {  # robe, skin, + extras
    "jesus": dict(robe=(0.93, 0.90, 0.83), skin=(0.60, 0.40, 0.26), beard=True, mantle=(0.66, 0.16, 0.13),
                  hair=(0.24, 0.15, 0.09)),
    "rich": dict(robe=(0.42, 0.20, 0.48), skin=(0.68, 0.47, 0.32), sash="gold", hair=(0.12, 0.08, 0.05),
                 brows=True, necklace="gold"),
    "man1": dict(robe=(0.36, 0.42, 0.56), skin=(0.58, 0.38, 0.24), cloth=(0.88, 0.82, 0.70), beard=True),
    "man2": dict(robe=(0.48, 0.52, 0.36), skin=(0.66, 0.45, 0.30), cloth=(0.80, 0.74, 0.60)),
    "man3": dict(robe=(0.56, 0.36, 0.24), skin=(0.52, 0.34, 0.22), cloth=(0.90, 0.86, 0.76), beard=True),
    "man4": dict(robe=(0.62, 0.56, 0.40), skin=(0.62, 0.42, 0.27), hair=(0.16, 0.10, 0.06), beard=True),
    "elder": dict(robe=(0.86, 0.84, 0.80), skin=(0.64, 0.45, 0.31), cloth=(0.32, 0.36, 0.58), beard=True,
                  sash=(0.70, 0.55, 0.20), beard_col=(0.88, 0.86, 0.82), brows=True),
    "woman1": dict(robe=(0.50, 0.44, 0.38), skin=(0.58, 0.38, 0.25), cloth=(0.62, 0.56, 0.48)),
    "woman2": dict(robe=(0.40, 0.48, 0.62), skin=(0.66, 0.46, 0.31), cloth=(0.90, 0.84, 0.72)),
    "woman3": dict(robe=(0.66, 0.36, 0.30), skin=(0.54, 0.35, 0.22), cloth=(0.88, 0.76, 0.52)),
    "shepherd": dict(robe=(0.40, 0.27, 0.17), skin=(0.60, 0.40, 0.26), cloth=(0.90, 0.86, 0.74), beard=True,
                     sash=(0.62, 0.22, 0.16), brows=True),
    "soldier": dict(robe=(0.55, 0.30, 0.22), skin=(0.60, 0.40, 0.26), cloth="armor", beard=True, brows=True),
    "king": dict(robe=(0.46, 0.18, 0.30), skin=(0.62, 0.42, 0.28), mantle="gold", hair=(0.20, 0.13, 0.08),
                 beard=True, brows=True, sash="gold", necklace="gold"),
    "giant": dict(robe="armor", skin=(0.62, 0.43, 0.30), cloth="armor", beard=True, brows=True,
                  hair=(0.16, 0.10, 0.06), sash=(0.42, 0.26, 0.16)),
    "boy": dict(robe=(0.56, 0.48, 0.40), skin=(0.62, 0.42, 0.28), hair=(0.14, 0.09, 0.05), child=True, h=0.55),
    "girl": dict(robe=(0.70, 0.42, 0.40), skin=(0.60, 0.40, 0.26), hair=(0.18, 0.11, 0.06), child=True, h=0.55),
}


# Clothes in the colour of the skin look like no clothes at all: whoever wears such a robe gets another one.
NEW_ROBES = {(0.56, 0.36, 0.24): (0.74, 0.54, 0.16), (0.52, 0.33, 0.22): (0.33, 0.15, 0.10), (0.60, 0.42, 0.24): (0.26, 0.38, 0.24), (0.56, 0.40, 0.27): (0.33, 0.40, 0.56), (0.60, 0.34, 0.18): (0.56, 0.18, 0.13), (0.56, 0.48, 0.40): (0.30, 0.50, 0.50), (0.70, 0.42, 0.40): (0.70, 0.28, 0.44)}  # Peter, Moses, Abraham, Elisha, Esau, any boy, any girl
CLOTH_BOX = [(0.56, 0.18, 0.13), (0.24, 0.42, 0.42), (0.44, 0.25, 0.44), (0.36, 0.47, 0.24), (0.31, 0.40, 0.58), (0.76, 0.56, 0.16), (0.64, 0.30, 0.42), (0.50, 0.56, 0.54)]


def _lab(c):
    r, g, b = c
    f = [t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116 for t in ((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.9505, 0.2126 * r + 0.7152 * g + 0.0722 * b, (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.089)]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


def dressed(cast, near=12.5, bare=15.5):
    """{name: another robe} for everybody in the cast whose robe can't be told from the skin."""
    far = lambda a, b: math.dist(_lab(a), _lab(b))    # noqa: E731
    who = {}
    for n, a in cast.items():
        if a.get("kind", "person") == "person" and a.get("preset") != "soldier":
            p = dict(PEOPLE[a.get("preset", "man1")], **{k: a[k] for k in ("robe", "skin", "cloth", "sash") if k in a})
            if isinstance(p["robe"], tuple):
                who[n] = (p["robe"], p["skin"], near if p.get("cloth") else bare)
    bad = [n for n, (r, k, lim) in who.items() if far(r, k) < lim]
    worn, out = [r for n, (r, k, lim) in who.items() if n not in bad], {}
    for n in bad:
        r, k, _ = who[n]
        same = [out[b] for b in out if who[b][0] == r]          # the same person twice (young and old)
        q = same[0] if same else NEW_ROBES.get(tuple(round(v, 2) for v in r))
        if q is None:
            q = max(CLOTH_BOX, key=lambda c: (min([far(c, w) for w in worn] + [22.0]) if far(c, k) > 17 else 0.0) - 0.01 * ((CLOTH_BOX.index(c) - round(500 * sum(r))) % len(CLOTH_BOX)))
        out[n] = q
        worn.append(q)
    return out


# ---------------------------------------------------------------- engine (needs bpy; imported lazily)
def _blender():
    global bpy, Vector, Matrix, Euler, kit, W
    import bpy  # noqa: F401
    from mathutils import Euler, Matrix, Vector  # noqa: F401
    import kit  # noqa: F401
    import lworld as W  # noqa: F401
    import props as P  # noqa: F401
    globals()["P"] = P
    kit.box = W.box


def empty(name, children=(), loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    for o in children:
        o.parent = e
    e.location = loc
    return e


def _m(mats, name, col):
    if isinstance(col, str):
        return mats[col]
    return W.M(name, col)


def person(mats, name, robe, skin, cloth=None, beard=False, sash=None, mantle=None, hair=None, brows=False,
           necklace=None, h=0.85, child=False, beard_col=None, locks=False):
    """Nativity-set person with pivots: root (feet) > robe (squashes from the floor) + torso > head, shoulders."""
    robe_m, skin_m = _m(mats, name + "_robe", robe), _m(mats, name + "_skin", skin)
    hair_m = _m(mats, name + "_hair", hair) if hair else mats["hair"]
    robe_o = W.cone((0, 0, 0), 0.30 * (h / 0.85) ** 0.5, 0.17, h, robe_m, name=name + "_robe")
    robe_o.data.transform(Matrix.Translation((0, 0, h / 2)))
    robe_o.location = (0, 0, 0)
    parts = [W.ball((0, 0, 0.03), 0.17, robe_m, scale=(1.15, 1.0, 0.6), name=name + "_shoulders")]
    if sash:
        s = W.cone((0, 0, h * 0.62), 0.215, 0.205, 0.07, _m(mats, name + "_sash", sash), name=name + "_sash",
                   bevel=0.02)
        s.parent = robe_o
    if mantle:
        parts.append(W.ball((0.05, 0.0, -0.12), 0.2, _m(mats, name + "_mantle", mantle), scale=(0.95, 0.78, 1.35),
                            rot=(0, 0.35, 0), name=name + "_mantle"))
    if necklace:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.018, location=(0, -0.02, 0.06),
                                         rotation=(0.35, 0, 0))
        nk = bpy.context.object
        W.smooth_obj(nk)
        nk.data.materials.append(_m(mats, name + "_nk", necklace))
        parts += [nk, W.ball((0, -0.16, -0.02), 0.035, _m(mats, name + "_nk", necklace), name=name + "_pendant")]
    hz = 0.13
    hp = [W.ball((0, 0, hz), 0.17, skin_m, name=name + "_head")]
    if cloth:
        cm = _m(mats, name + "_cloth", cloth)
        hp.append(W.ball((0, 0.075, hz + 0.03), 0.2, cm, scale=(1.0, 0.85, 1.0), name=name + "_hood"))
        hp.append(W.ball((0, 0.11, hz - 0.12), 0.2, cm, scale=(1.05, 0.7, 1.15), name=name + "_drape"))
        hp.append(W.cone((0, 0.045, hz + 0.1), 0.19, 0.19, 0.045, mats["band"], name=name + "_band", bevel=0.01))
    else:
        hp.append(W.ball((0, 0.03, hz + 0.06), 0.172, hair_m, scale=(1.02, 1, 0.85), name=name + "_hair"))
        if hair and not child:
            hp.append(W.ball((0, 0.07, hz - 0.06), 0.16, hair_m, scale=(1.0, 0.75, 1.1), name=name + "_hairback"))
    if locks:                       # long hair, over both shoulders and down the back
        for sx in (-1, 1):
            hp += [W.ball((sx * 0.150, 0.035, hz - 0.06), 0.085, hair_m, scale=(0.85, 1.0, 1.8), name=name + "_lock"), W.ball((sx * 0.150, -0.050, hz - 0.235), 0.075, hair_m, scale=(0.95, 0.85, 1.9), rot=(0.12, sx * 0.10, 0), name=name + "_lock")]
        hp.append(W.ball((0, 0.115, hz - 0.20), 0.17, hair_m, scale=(1.05, 0.62, 1.6), name=name + "_lock"))
    fy = -0.165
    eyes, sparks = [], []
    for sx in (-1, 1):
        e = W.ball((sx * 0.06, fy - 0.005, hz + 0.025), 0.032, mats["pupil"], scale=(0.9, 0.6, 1.15), seg=16,
                   name=name + "_eye")
        eyes.append(e)
        sp = W.ball((sx * 0.06 - 0.008, fy - 0.028, hz + 0.04), 0.007, mats["spark"], seg=10, name=name + "_spk")
        sparks.append(sp)
        hp += [e, sp]
    hp.append(W.ball((0, fy - 0.01, hz - 0.03), 0.028, skin_m, scale=(1, 1.1, 1.2), seg=16, name=name + "_nose"))
    if beard:
        bm = _m(mats, name + "_beard", beard_col) if beard_col else hair_m
        hp.append(W.ball((0, -0.115, hz - 0.115), 0.095, bm, scale=(1.2, 0.7, 0.8), name=name + "_beard"))
    brow = []
    if brows:
        for sx in (-1, 1):
            b = kit.box(name + "_brow", (sx * 0.06, -0.15, hz + 0.085), (0.075, 0.025, 0.018), mats["pupil"],
                        0.008)
            brow.append(b)
            hp.append(b)
    head = empty(name + "_neck", hp, (0, 0, 0.12))
    sh, hands = {}, {}
    for sx, k in ((-1, "L"), (1, "R")):
        arm = W.rod((0, 0, 0), (0, 0, -0.36), 0.06, robe_m, name=name + "_arm")
        hand = W.ball((0, 0, -0.39), 0.06, skin_m, seg=20, name=name + "_hand")
        hands[k] = hand
        sh[k] = empty(name + "_sh" + k, [arm, hand], (sx * 0.2, 0, -0.02))
        sh[k].rotation_mode = "YXZ"
    torso = empty(name + "_torso", parts + [head, sh["L"], sh["R"]], (0, 0, h))
    tilt = empty(name + "_tilt", [robe_o, torso])     # lying down rotates here, about the feet
    root = empty(name, [tilt])
    return dict(kind="person", root=root, tilt=tilt, robe=robe_o, torso=torso, head=head, sh=sh, hands=hands,
                eyes=eyes, sparks=sparks, brows=brow, h=h)


def pose_person(p, c, t, seed):
    """c: the actor's channels at time t."""
    walk = c["walk"]
    bob = 0.05 * abs(math.sin(t * math.pi * 2 * 1.6)) * walk
    p["root"].location = (c["x"], c["y"], c["z"] + bob)
    p["root"].rotation_euler = (0, 0, c["face"])
    s = c["s"]
    p["root"].scale = (s, s, s)
    p["tilt"].rotation_euler = (-math.pi / 2 * c["lie"], 0, 0)
    p["tilt"].location = (0, 0, 0.17 * abs(c["lie"]))   # lie < 0 falls forward, on the face
    h, kneel = p["h"], c["kneel"]
    p["robe"].scale = (1, 1, 1 - 0.5 * kneel)
    p["torso"].location = (0, 0, h * (1 - 0.5 * kneel))
    p["torso"].rotation_euler = (-c["lean"] + 0.12 * c["proud"], 0, 0.05 * math.sin(t * 3.1) * walk)
    hx, hy, hz = c["head"]
    p["head"].rotation_euler = (hx + 0.35 * c["sad"] - 0.12 * c["proud"] - 0.15 * c["joy"], hy, hz)
    sw = 0.35 * math.sin(t * math.pi * 2 * 1.6) * walk
    wave = c["wave"] * 0.35 * math.sin(t * 9.0)
    aL, aR = c["armL"], c["armR"]
    # both arms in front with the hands close together: something is being carried, so the arms hardly swing while walking
    u, v = min(1.0, max(0.0, (-max(aL[0], aR[0]) - 0.55) / 0.25)), min(1.0, max(0.0, (0.20 - max(aL[1], aR[1])) / 0.15))
    sw *= 1 - 0.88 * u * u * (3 - 2 * u) * v * v * (3 - 2 * v)
    p["sh"]["L"].rotation_euler = (aL[0] + sw, aL[1], 0)          # first outwards, then forwards; the two sides mirror each other
    p["sh"]["R"].rotation_euler = (aR[0] - sw, -aR[1] - wave, 0)
    ph = (t + seed) % 3.7
    bl = 0.15 if ph < 0.09 else 1.0
    closed = c["eyes"]
    for e in p["eyes"]:
        e.scale = (0.9, 0.6, max(0.08, 1.15 * bl * (1 - 0.45 * c["sad"]) * (1 - 0.9 * closed)))
    shut = closed > 0.5 or bl < 1.0      # no catch-light floating over a closed or blinking eye
    for sp in p.get("sparks", []):
        sp.scale = (0.0, 0.0, 0.0) if shut else (1.0, 1.0, 1.0)
    for i, b in enumerate(p["brows"]):
        sx = -1 if i == 0 else 1
        b.rotation_euler = (0, sx * 0.45 * c["sad"] * (1 - c["joy"]), 0)
        b.location.z = 0.215 + 0.012 * c["sad"] + 0.01 * c["joy"]


DEFAULTS = dict(x=0.0, y=0.0, z=0.0, face=0.0, kneel=0.0, lean=0.0, sad=0.0, proud=0.0, joy=0.0, lie=0.0,
                head=(0.0, 0.0, 0.0), armL=ARMS["down"], armR=ARMS["down"], s=1.0, wave=0.0, eyes=0.0, rz=0.0,
                rx=0.0, ry=0.0, sz=1.0, look=0.0, walk=None, hold=None, vis=1.0, lit=1.0)


MOODS = {  # light and sky by name; EP["mood"] = [(time, name, seconds to get there)]
    "story": dict(key=1.0, col=(1.0, 0.64, 0.38), sky0=(1.0, 0.58, 0.30), sky1=(0.40, 0.36, 0.62), glow=0.35, world=(0.40, 0.28, 0.30), amb=0.35, sun=4.0, suncol=(1.0, 0.8, 0.45)),
    "storm": dict(key=0.34, col=(0.80, 0.78, 0.86), sky0=(0.44, 0.42, 0.48), sky1=(0.15, 0.17, 0.25), glow=0.24, world=(0.30, 0.33, 0.42), amb=0.42, sun=0.12, suncol=(0.6, 0.6, 0.7)),
    "dusk": dict(key=0.50, col=(1.0, 0.56, 0.40), sky0=(0.80, 0.38, 0.32), sky1=(0.16, 0.16, 0.38), glow=0.30, world=(0.28, 0.22, 0.34), amb=0.34, sun=2.2, suncol=(1.0, 0.62, 0.36)),
    "void": dict(key=0.11, col=(0.42, 0.56, 1.0), sky0=(0.075, 0.095, 0.19), sky1=(0.012, 0.014, 0.036), glow=0.34, world=(0.10, 0.15, 0.32), amb=0.50, sun=0.0, suncol=(0.5, 0.6, 1.0)),
    "firstlight": dict(key=1.05, col=(1.0, 0.66, 0.34), sky0=(1.0, 0.64, 0.24), sky1=(0.98, 0.40, 0.17), glow=0.38, world=(0.46, 0.28, 0.18), amb=0.30, sun=4.0, suncol=(1.0, 0.8, 0.45)),
    "morning": dict(key=1.0, col=(1.0, 0.82, 0.66), sky0=(1.0, 0.68, 0.48), sky1=(0.46, 0.56, 0.82), glow=0.36, world=(0.36, 0.36, 0.44), amb=0.42, sun=4.0, suncol=(1.0, 0.84, 0.55)),
    "night": dict(key=0.17, col=(0.58, 0.68, 1.0), sky0=(0.20, 0.20, 0.42), sky1=(0.05, 0.06, 0.18), glow=0.42, world=(0.10, 0.13, 0.27), amb=0.50, sun=2.4, suncol=(0.86, 0.90, 1.0)),
}


class Track:
    """Channel values over time: each key eases from the value before it to its own over `dur` seconds."""

    def __init__(self, init):
        self.init = dict(DEFAULTS, **init)
        self.keys = []   # (t0, dur, {channel: value})

    def add(self, t0, dur, vals):
        self.keys.append((t0, dur, vals))
        self.keys.sort(key=lambda k: k[0])

    def at(self, t, resolve):
        c = {k: resolve(v, t) for k, v in self.init.items()}
        for t0, dur, vals in self.keys:
            if t < t0:
                break
            k = smooth((t - t0) / dur) if dur > 0.06 else 1.0     # up to a frame long = a cut: no halfway frame
            for ch, v in vals.items():
                v = resolve(v, t)
                if isinstance(v, str) and ch != "hold":
                    continue          # an unresolved '@name' (first pass)
                if ch in ("hold",):
                    c[ch] = v
                elif ch == "face":
                    a = c[ch] if not isinstance(c[ch], str) else v
                    d = (v - a + math.pi) % (2 * math.pi) - math.pi
                    c[ch] = a + d * k
                elif v is None or c[ch] is None:
                    c[ch] = v
                else:
                    c[ch] = lerp(c[ch], v, k)
        return c


class Stage:
    def __init__(self, ep):
        self.ep = ep
        self.T = Clock(ep)
        self.n_frames = int(round(self.T.end * FPS))
        self.A = {}       # name -> built object(s)
        self.tracks = {}
        self.rng = random.Random(ep.get("seed", 7))
        self.P = None

    def snap(self, t):
        """An instant change next to a camera cut happens on the cut itself, never a frame before or after it (that would flash)."""
        if not hasattr(self, "cuts"):
            self.cuts = [self.T(s[0]) for s in self.ep["shots"] if s[0] is not None]
        for u in self.cuts:
            if abs(t - u) < 1.5 / FPS:
                return u - 1e-6 + 1e-6 * (t - u) * FPS / 1.5     # still in the order they were written
        return t

    # ------------------------------------------------ build
    def build(self):
        ep, rng = self.ep, self.rng
        S = ep.get("set", {})
        sc, mats, co = W.setup(ep.get("look", "story"))
        self.cam, self.mats = co, mats
        self.P = P                                        # the props module, for an episode's own machinery
        mats.update(P.materials(W))
        if S.get("desert"):                               # sand instead of grass, dunes instead of hills
            mats["grass"], mats["grass2"] = W.M("desert", (0.86, 0.66, 0.42)), W.M("desert2", (0.80, 0.58, 0.36))
        W.base(mats, r=S.get("r", 4.4))
        if S.get("road", True):
            y, wd = S["road"] if isinstance(S.get("road"), tuple) else (-0.05, 0.95)
            kit.box("road", (0, y, -0.005), (8.6, wd, 0.03), mats["road"], 0.02)
        W.hills(mats, rng, n=S.get("hills", 10), r=4.2, ymin=0.9)
        W.stones(mats, rng, n=S.get("stones", 16), r=3.8)
        W.sky_card(mats, ep.get("look", "story"))
        if S.get("tall"):                                 # a taller sky, for looking up into it
            o = bpy.data.objects["sky"]
            o.scale.z, o.location.z = S["tall"], o.location.z + (S["tall"] - 1) * 4.0
        if S.get("sun", (-1.6, 4.4, 2.6)):
            sun = W.M("sun", (1.0, 0.86, 0.5), emit=(1.0, 0.8, 0.45), strength=4.0, clay=0.2)
            W.ball(S.get("sun", (-1.6, 4.4, 2.6)), 0.55, sun, scale=(1, 0.3, 1), name="sun")
        W.clouds(mats, rng, S.get("clouds", [(-2.6, 4.0, 4.4, 1.0), (1.4, 4.1, 5.2, 0.8), (3.0, 4.0, 3.9, 0.7)]),
                 W.M("cloudm", (0.98, 0.93, 0.88), rough=0.9))
        for x, y, s in S.get("trees", [(-2.9, 2.0, 1.1), (2.9, 1.8, 0.95), (-0.6, 2.9, 0.85), (1.6, 3.0, 0.8)]):
            W.tree(mats, rng, (x, y, 0), s)
        for x, y, rz in S.get("sheep", []):
            W.parent(W.lamb(mats, rng), "sheep", (x, y, 0), rz, 0.45)
        for kind, kw in S.get("decor", []):
            P.build(kind, mats, rng, dict(kw), W, kit)
        robes = dressed(ep["cast"])
        for name, a in ep["cast"].items():
            self.add_actor(name, dict(a, robe=robes[name]) if name in robes else dict(a))
        for name, a in ep.get("props", {}).items():
            obj = P.build(a["kind"], mats, rng, dict(a.get("args", {})), W, kit, name=name)
            init = {k: a[k] for k in ("x", "y", "z", "rz", "rx", "ry", "s", "sz", "hold", "vis") if k in a}
            self.A[name] = dict(kind="prop", root=obj, loop=a.get("loop"), flap=a.get("flap"), wings=[(o, -1 if "_wingL" in o.name else 1) for o in obj.children if "_wingL" in o.name or "_wingR" in o.name])
            self.tracks[name] = Track(init)
        for k in ep.get("keys", []):
            t0, name, vals = k[0], k[1], dict(k[2])
            dur = k[3] if len(k) > 3 else 0.6
            if isinstance(dur, str):     # "until" a time
                dur = max(0.05, self.T(dur) - self.T(t0))
            for ch in ("armL", "armR"):
                if isinstance(vals.get(ch), str):
                    vals[ch] = ARMS[vals[ch]]
            if "arms" in vals:
                a = vals.pop("arms")
                vals["armL"] = vals["armR"] = ARMS[a] if isinstance(a, str) else a
            self.tracks[name].add(self.snap(self.T(t0)) if dur <= 0.06 else self.T(t0), dur, vals)
        if ep.get("push", True):
            feet = set()
            for n, tr in self.tracks.items():
                if self.A[n]["kind"] != "prop":
                    for i in range(0, self.n_frames, 6):
                        c = tr.at(i / FPS, lambda v, tt: 0.0 if isinstance(v, str) else v)
                        if c["s"] > 0.1:
                            feet.add((round(c["x"], 1), round(c["y"], 1)))
            for o in [o for o in bpy.data.objects if o.name.split(".")[0] == "stone"]:
                if any((o.location.x - x) ** 2 + (o.location.y - y) ** 2 < 0.42 ** 2 for x, y in feet):
                    bpy.data.objects.remove(o)
            # mounds slide back, out of the way of everyone who stands or walks there
            for o in [o for o in bpy.data.objects if o.name.split(".")[0] == "hill"]:
                hx, hy, hz = self.half(o)
                e = 1 / math.sqrt(max(1e-6, 1 - min(0.999, (o.location.z / hz) ** 2)))     # its outline at ground level
                rx, ry = hx / e + 0.36, hy / e + 0.36
                hit = lambda: any(((o.location.x - x) / rx) ** 2 + ((o.location.y - y) / ry) ** 2 < 1 for x, y in feet)  # noqa: E731
                while hit() and o.location.y < 3.9:
                    o.location.y += 0.1
                if hit():
                    bpy.data.objects.remove(o)
        for x0, x1, y0, y1 in S.get("clear", []):        # floors where no mound or pebble may show
            for o in [o for o in bpy.data.objects if o.name.split(".")[0] in ("hill", "stone")]:
                hx, hy, _ = self.half(o)
                if x0 - hx < o.location.x < x1 + hx and y0 - hy < o.location.y < y1 + hy:
                    bpy.data.objects.remove(o)
        self.lamps = {n: [(o, o.data.energy) for o in self.family(a["root"]) if o.type == "LIGHT"] for n, a in self.A.items()}
        nt = bpy.data.materials["sky"].node_tree
        self.sky = dict(key=bpy.data.objects["key"].data, e0=bpy.data.objects["key"].data.energy, bg=sc.world.node_tree.nodes["Background"],
                        ramp=next(n for n in nt.nodes if n.type == "VALTORGB").color_ramp, b=nt.nodes["Principled BSDF"],
                        sun=next((m.node_tree.nodes["Principled BSDF"] for m in bpy.data.materials if m.name == "sun" and m.use_nodes and "Principled BSDF" in m.node_tree.nodes), None))
        bpy.context.view_layer.update()
        # solid scenery people walk around: walls, rocks, trunks and low leaves, urns, columns, fences
        self.blocks = []
        mine = {o for a in self.A.values() for o in self.family(a["root"])}
        for o in bpy.data.objects:
            part = o.name.split(".")[0]
            if o.type != "MESH" or o in mine or not any(k in part for k in (
                    "walls", "rock", "trunk", "leaves", "urn_body", "bush", "col_", "column", "fence", "post")):
                continue
            q = [o.matrix_world @ Vector(v) for v in o.bound_box]
            x0, x1, y0, y1, z0, z1 = (f(getattr(v, k) for v in q) for k in "xyz" for f in (min, max))
            if z0 < 1.0 and z1 > 0.10 and x1 - x0 < 3:
                self.blocks.append(((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, "walls" in part))
        self.mounds = [(*o.location, *self.half(o)) for o in bpy.data.objects if o.name.split(".")[0] == "hill"]
        return sc, self.A

    @classmethod
    def family(cls, o):
        return [o] + [x for c in o.children for x in cls.family(c)]

    @staticmethod
    def half(o):
        """Half sizes of an ellipsoid object, whatever mix of mesh size and scale made it."""
        return tuple(d / 2 for d in o.dimensions)

    def ground(self, x, y):
        """Height of the ground at a spot: 0, or the top of the mound there."""
        g = 0.0
        for a, b, z, rx, ry, rz in self.mounds:
            q = 1 - ((x - a) / rx) ** 2 - ((y - b) / ry) ** 2
            if q > 0:
                g = max(g, z + rz * math.sqrt(q))
        return g

    def add_actor(self, name, a):
        kind = a.pop("kind", "person")
        init = {k: a.pop(k) for k in list(a) if k in DEFAULTS}
        if "arms" in a:
            arms = a.pop("arms")
            init["armL"] = init["armR"] = ARMS[arms] if isinstance(arms, str) else arms
        for ch in ("armL", "armR"):
            if isinstance(init.get(ch), str):
                init[ch] = ARMS[init[ch]]
        if kind == "person":
            preset = dict(PEOPLE[a.pop("preset", "man1")])
            preset.update(a)
            obj = person(self.mats, name, **preset)
            self.A[name] = obj
        elif kind in ("lamb", "pip"):
            parts = W.lamb(self.mats, self.rng, host=(kind == "pip"))
            root = W.parent(parts, name, (0, 0, 0), 0.0, 1.0)
            heads = [o for o in root.children if o.name.split(".")[0] in
                     ("head", "tuft", "ear", "eye", "pupil", "spark", "nose", "bell", "bellrim", "clapper")]
            neck = empty(name + "_neck", [], (0, -0.44, 0.55))
            neck.parent = root
            for o in heads:
                o.parent = neck
                o.location = o.location - Vector((0, -0.44, 0.55))
            self.A[name] = dict(kind="lamb", root=root, neck=neck, h=0.75)
            init.setdefault("s", 0.62 if kind == "pip" else 0.45)
        else:  # any animal or creature from props.py, posed as a whole
            obj = P.build(kind, self.mats, self.rng, a.get("args", {}), W, kit, name=name)
            self.A[name] = dict(kind="animal", root=obj, h=a.get("h", 0.9), circles=a.get("circles"))
        self.tracks[name] = Track(init)

    # ------------------------------------------------ evaluation
    def pos(self, name):
        a = self.A[name]
        if a["kind"] == "person":
            return a["head"].matrix_world.to_translation() + Vector((0, 0, 0.12))
        if a["kind"] == "lamb":
            return a["neck"].matrix_world.to_translation()
        c = self.state[name]
        return a["root"].matrix_world.to_translation() + Vector((0, 0, 0.6 * a.get("h", 0.5) * c["s"]))

    def pose_frame(self, sc, O_, i):
        t = i / FPS
        if self.ep.get("mood"):
            self.mood(t)
        keep = lambda v, tt: v   # noqa: E731  (pass 1: '@name' faces are left as they were)
        first = {n: tr.at(t, keep) for n, tr in self.tracks.items()}

        def facing(me):
            def r(v, tt):
                if isinstance(v, str) and v.startswith("@"):
                    o = first[v[1:]]
                    return math.atan2(o["x"] - first[me]["x"], -(o["y"] - first[me]["y"]))
                return v
            return r
        self.state = {}
        self.snap(t)
        fresh = any(u <= t < u + 0.1 for u in self.cuts)      # just after a camera cut a small new position is not a step
        for name, tr in self.tracks.items():
            c = tr.at(t, facing(name))
            if c["walk"] is None:   # walking is automatic while moving across the ground
                c2 = tr.at(max(0.0, t - 0.1), facing(name))
                sp = math.hypot(c["x"] - c2["x"], c["y"] - c2["y"]) / 0.1 if not c.get("hold") else 0.0
                if fresh or sp > 3.0 or c2["s"] < 0.1 <= c["s"]:      # put in place on a cut: go by where they walk next
                    c2 = tr.at(t + 0.1, facing(name))
                    sp = math.hypot(c["x"] - c2["x"], c["y"] - c2["y"]) / 0.1 if not c.get("hold") else 0.0
                    sp = 0.0 if sp > 3.0 else sp
                c["walk"] = min(1.0, sp / 0.6) if sp > 0.05 else 0.0
            self.state[name] = c
        if self.ep.get("push", True):
            self.personal_space()
        for name, c in self.state.items():
            a = self.A[name]
            s = c["s"] if c["vis"] >= 0.5 else 0.0
            if c.get("hold") and self.state[c["hold"].split(".")[0]]["s"] < 0.1:
                s = 0.0                                   # nobody there to hold it
            if a["kind"] == "person":
                pose_person(a, dict(c, s=s), t, (sum(map(ord, name)) % 37) / 10)
                continue
            r = a["root"]
            if a["kind"] == "lamb":
                bob = 0.04 * abs(math.sin(t * math.pi * 2 * 2.0)) * c["walk"]
                r.location = (c["x"], c["y"], c["z"] + bob)
                r.rotation_euler = (c["rx"], c["ry"] + 1.4 * c["lie"], c["face"] + c["rz"])
                a["neck"].rotation_euler = (-0.45 * c["look"] + 0.04 * math.sin(t * 2.0 + len(name)), 0,
                                            0.15 * math.sin(t * 0.8 + len(name)))
            else:
                bob = 0.03 * abs(math.sin(t * math.pi * 2 * 1.4)) * c["walk"]
                r.location = (c["x"], c["y"], c["z"] + bob)
                r.rotation_euler = (c["rx"], c["ry"] + (1.4 * c["lie"] if a["kind"] == "animal" else 0),
                                    c["rz"] + c["face"])
            r.scale = (s, s, max(1e-4, s * c["sz"]))      # sz: ropes that pay out
            if a.get("loop"):                             # rain: slides one pattern length, again and again
                dx, dz, T = a["loop"]
                q = (t % T) / T
                r.location.x, r.location.z = r.location.x + dx * q, r.location.z + dz * q
            for o, sx in a.get("wings", ()):              # wave=0: folded against the body; wave=1: flying
                per, amp = a.get("flap") or (0.26, 0.85)
                q = amp * math.sin(2 * math.pi * t / per + len(name))
                back = Vector((-0.26 * sx, 0.90, -0.40)).normalized()          # folded: along the flank, the tips meeting over the tail
                out = Vector((sx, 0, 0)) - back * back.x * sx
                out.normalize()
                fold = Matrix((sx * back, out.cross(sx * back), out)).transposed().to_quaternion()
                o.rotation_mode = "QUATERNION"
                o.rotation_quaternion = fold.slerp(Euler((0, -sx * q, 0)).to_quaternion(), min(1.0, max(0.0, c["wave"])))
            for o, e in self.lamps.get(name, ()):         # a hidden house is dark; lit=0 puts its lamps out
                o.data.energy = e * min(1.0, s) * c["lit"]
        bpy.context.view_layer.update()
        if self.ep.get("hands", self.ep.get("push", True)):
            self.hands_off()
            bpy.context.view_layer.update()
        for name, c in self.state.items():   # carried things follow a hand, or sit across the shoulders
            if not c.get("hold"):
                continue
            who, where = c["hold"].split(".")
            h, r = self.A[who], self.A[name]["root"]
            if where == "robe":              # worn: (x, y, z) from the wearer's feet, turning with them
                r.matrix_world = h["root"].matrix_world @ Matrix.Translation(
                    (c["x"], c["y"], c["z"])) @ Matrix.Rotation(c["face"], 4, "Z") @ Matrix.Scale(
                    max(r.scale.x, 1e-4), 4)
                if self.A[name]["kind"] == "person":     # a rider: what is in their hands comes after them
                    bpy.context.view_layer.update()
            elif where == "over":            # hangs over somebody, and does not turn with them
                r.location = h["root"].matrix_world.to_translation() + Vector((c["x"], c["y"], c["z"]))
            elif where in ("L", "R"):
                r.location = h["hands"][where].matrix_world.to_translation() + Vector((c["x"], c["y"], c["z"]))
            else:
                r.location = h["torso"].matrix_world @ Vector((0.0, 0.08, -0.03))
                r.rotation_euler = (0, 0, self.state[who]["face"] + math.pi / 2)
        bpy.context.view_layer.update()
        if self.hand_over(t):
            bpy.context.view_layer.update()
        if self.ep.get("each"):                           # an episode's own machinery
            self.ep["each"](self, t)
            bpy.context.view_layer.update()
        self.camera(t)
        if self.ep.get("after"):                          # an episode's own lens: the dark, a blur
            self.ep["after"](self, t)
        pts = {}
        for name, a in self.A.items():
            if a["kind"] == "person":
                pts[name] = tuple(self.pos(name) + Vector((0, 0, 0.3)))
            else:
                pts[name] = tuple(a["root"].matrix_world.to_translation() + Vector((0, 0, 0.45)))
        return {"pts": pts}

    def hand_over(self, t, dur=0.21):
        """What passes from one hand to another, or from a table into a hand, travels there instead of being there at once."""
        moved = False
        for name, tr in self.tracks.items():
            if self.A[name]["kind"] == "person" or self.state[name]["s"] < 0.1 or self.state[name]["vis"] < 0.5:
                continue
            th = max((k[0] for k in tr.keys if "hold" in k[2] and k[0] <= t < k[0] + dur), default=None)
            if th is None or any(th - 0.07 < u <= t for u in self.cuts):
                continue
            c = tr.at(th - 1e-4, lambda v, tt: 0.0 if isinstance(v, str) and v.startswith("@") else v)
            if c.get("hold") == self.state[name].get("hold") or c["s"] < 0.1 or c["vis"] < 0.5:
                continue
            was = Vector((c["x"], c["y"], c["z"]))
            turn = Euler((c["rx"], c["ry"] + (1.4 * c["lie"] if self.A[name]["kind"] in ("animal", "lamb") else 0), c["rz"] + c["face"])).to_quaternion()
            if c.get("hold"):
                who, where = c["hold"].split(".")
                if self.state[who]["s"] < 0.1 or where not in ("L", "R", "robe", "over"):
                    continue
                h = self.A[who]
                if where == "robe":
                    turn = h["root"].matrix_world.to_quaternion() @ Euler((0, 0, c["face"])).to_quaternion()
                was = h["root"].matrix_world @ was if where == "robe" else (h["root"] if where == "over" else h["hands"][where]).matrix_world.to_translation() + was
            r = self.A[name]["root"]
            now, to, size = r.matrix_world.decompose()
            if (now - was).length > 1.6 or ((now - was).length < 0.10 and turn.rotation_difference(to).angle < 0.3):
                continue
            k = smooth((t - th + 0.5 / FPS) / dur)
            at = was.lerp(now, k) + Vector((0, 0, 0.28 * (now - was).length * k * (1 - k)))
            r.matrix_world = Matrix.LocRotScale(at, turn.slerp(to, k), size)
            moved = True
        return moved

    def mood(self, t):
        """Ease the light and the sky from one named mood to the next."""
        v = dict(MOODS["story"])
        for a, name, dur in self.ep.get("mood", ()):
            q = (t - self.T(a)) / dur if dur > 0.06 else float(t >= self.snap(self.T(a)))
            k = smooth(min(1.0, max(0.0, q)))
            for ch, x in MOODS[name].items():
                v[ch] = tuple(lerp(p, q_, k) for p, q_ in zip(v[ch], x)) if isinstance(x, tuple) else lerp(v[ch], x, k)
        z = self.sky
        z["key"].energy, z["key"].color = z["e0"] * v["key"], v["col"]
        z["ramp"].elements[0].color, z["ramp"].elements[1].color = (*v["sky0"], 1), (*v["sky1"], 1)
        z["b"].inputs["Emission Strength"].default_value = v["glow"]
        z["bg"].inputs["Color"].default_value, z["bg"].inputs["Strength"].default_value = (*v["world"], 1), v["amb"]
        if z["sun"]:
            z["sun"].inputs["Emission Strength"].default_value, z["sun"].inputs["Emission Color"].default_value = v["sun"], (*v["suncol"], 1)
            z["sun"].inputs["Base Color"].default_value = (*(0.9 * x for x in v["suncol"]), 1)

    def personal_space(self):
        """Nudge characters apart so that no body stands inside another. A robe is 0.29 wide at the hem (a child's 0.24);
        people on a boat, a deck or anything else above the ground are left alone. EP["near"] = {("a", "b"): 0.45}
        lets a pair stand closer (an embrace); tools/ci/clipcheck.py checks the result."""
        near = {frozenset(k): v for k, v in self.ep.get("near", {}).items()}
        who = []                                       # [name, state, circles in the actor's own frame, how easily it yields]
        for n, c in self.state.items():
            a, s = self.A[n], c["s"] if c["vis"] >= 0.5 else 0.0
            if s < 0.15 or c.get("hold") or abs(c["z"]) > 0.03 or a["kind"] == "prop":
                continue
            if a["kind"] == "person":
                r, h = (0.255 if a.get("h", 0.85) < 0.7 else 0.295) * min(1.0, s * 1.05), a.get("h", 0.85) * s
                lie = c["lie"]
                shape = [(0, 0, r)] if abs(lie) < 0.5 else [(0, math.copysign(u, lie), 0.24 * s) for u in (0.1, 0.4 * h, 0.8 * h, h + 0.15)]
                w = 1.0 if abs(lie) < 0.5 else 0.0
            elif a["kind"] == "lamb":
                shape, w = [(0, 0.05 * s, 0.40 * s), (0, -0.45 * s, 0.20 * s)], 0.7
            else:
                shape, w = [(0, y * s, q * s) for y, q in a.get("circles") or ((0.1, 0.33), (-0.2, 0.26), (-0.6, 0.22))], 0.3
            who.append((n, c, shape, w))

        def circles(c, shape):
            f = c["face"] if isinstance(c["face"], (int, float)) else 0.0
            cs, sn = math.cos(f + c["rz"]), math.sin(f + c["rz"])
            return [(c["x"] + x * cs - y * sn, c["y"] + x * sn + y * cs, r) for x, y, r in shape]
        for _ in range(16):
            moved = False
            for i, (n, c, sh, w) in enumerate(who):
                for m, d, sg, v in who[i + 1:]:
                    if w + v == 0:
                        continue
                    for x, y, r in circles(c, sh):
                        for X, Y, R in circles(d, sg):
                            dx, dy = X - x, Y - y
                            gap, dist = near.get(frozenset((n, m)), r + R), math.hypot(dx, dy)
                            if dist >= gap - 1e-4:
                                continue
                            if dist < 1e-3:
                                dx, dy, dist = 1e-3, 0.0, 1e-3
                            k = (gap - dist) / dist / (w + v)
                            c["x"], c["y"] = c["x"] - dx * k * w, c["y"] - dy * k * w
                            d["x"], d["y"] = d["x"] + dx * k * v, d["y"] + dy * k * v
                            moved = True
                if w == 0:
                    continue
                for ox, oy, hx, hy, box in self.blocks:   # walls, rocks and trunks do not move
                    for x, y, r in circles(c, sh):
                        qx, qy = min(max(x, ox - hx), ox + hx), min(max(y, oy - hy), oy + hy)
                        if not box:                       # round things
                            t = math.hypot(x - ox, y - oy) or 1e-3
                            k = min(1.0, (hx + hy) / 2 / t)
                            qx, qy = ox + (x - ox) * k, oy + (y - oy) * k
                        dx, dy = x - qx, y - qy
                        dist = math.hypot(dx, dy)
                        if dist >= r - 1e-4:
                            continue
                        if dist < 1e-4:                   # the centre is inside: leave by the nearest side
                            sides = [(x - ox + hx, -1, 0), (ox + hx - x, 1, 0), (y - oy + hy, 0, -1), (oy + hy - y, 0, 1.5)]
                            t, dx, dy = min(sides, key=lambda q: q[0])
                            c["x"], c["y"] = c["x"] + dx * (t + r), c["y"] + dy * (t + r)
                        else:
                            c["x"], c["y"] = c["x"] + dx / dist * (r - dist), c["y"] + dy / dist * (r - dist)
                        moved = True
            if not moved:
                break
        for n, c in self.state.items():
            if self.A[n]["kind"] != "prop" and not c.get("hold") and abs(c["z"]) <= 0.03:
                g = self.ground(c["x"], c["y"])
                c["z"] += max(0.0, g - 0.015) if g > 0.02 else 0.0

    def hands_off(self):
        """An arm stops at the surface of whoever it reaches: never a hand inside a body or a head."""
        people = [(n, self.A[n], c) for n, c in self.state.items()
                  if self.A[n]["kind"] == "person" and c["s"] > 0.1 and c["vis"] >= 0.5 and not c.get("hold")]
        body = {}
        for n, a, c in people:
            body[n] = (a["root"].matrix_world.to_translation(), c["s"], a["h"] * (1 - 0.5 * c["kneel"]),
                       a["head"].matrix_world @ Vector((0, 0.03, 0.14)))

        def deep(p, m):
            """How far point p is inside person m (0 outside), hand size included."""
            root, s, h, head = body[m]
            z, d = (p.z - root.z) / s, math.hypot(p.x - root.x, p.y - root.y) / s
            r = 0.29 - 0.115 * z / h if z < h else 0.20
            k = r + 0.05 - d if -0.05 < z < h + 0.12 else 0.0
            return max(k, 0.255 - (p - head).length / s, 0.0) * s
        for n, a, c in people:
            others = [m for m, _, _ in people if m != n and (n, m) not in self.ep.get("touch", ()) and (body[m][0] - body[n][0]).length < 1.3]
            if not others or c["lie"]:
                continue
            for side, sx in (("L", -1), ("R", 1)):
                e, M = a["sh"][side], a["torso"].matrix_world
                full, rest = Vector(e.rotation_euler), Vector((0.1, -0.16 * sx, 0))

                def worst(k):
                    r = rest.lerp(full, k)
                    R = Euler(r, "YXZ").to_matrix()
                    pts = [M @ (e.location + R @ Vector((0, 0, -u))) for u in (0.41, 0.30, 0.18)]
                    return max(deep(p, m) - 0.05 * j for j, p in enumerate(pts) for m in others)
                d1 = worst(1.0)
                if d1 <= 0.004:
                    continue
                lo, hi = 0.0, 1.0
                for _ in range(8):
                    mid = (lo + hi) / 2
                    lo, hi = (mid, hi) if worst(mid) <= 0.004 else (lo, mid)
                w = smooth(max(0.0, 1.0 - (d1 - 0.004) / 0.09))        # blocked eases into free: the arm never snaps
                e.rotation_euler = Euler(rest.lerp(full, lo).lerp(full, w), "YXZ")

    def target(self, tgt, t, t0, t1):
        if isinstance(tgt, str):
            names = tgt.lstrip("@").split("|")
            vs = [self.pos(n) for n in names]
            return sum(vs, Vector((0, 0, 0))) / len(vs)
        if isinstance(tgt, list):   # keyframed target: [(time, target), ...]
            pts = [(self.T(k), v) for k, v in tgt]
            prev = pts[0]
            for kt, kv in pts:
                if t < kt:
                    a = self.target(prev[1], t, t0, t1)
                    b = self.target(kv, t, t0, t1)
                    return a.lerp(b, smooth((t - prev[0]) / max(0.05, kt - prev[0])))
                prev = (kt, kv)
            return self.target(prev[1], t, t0, t1)
        return Vector(tgt)

    def camera(self, t):
        t0 = 0.0
        shots = self.ep["shots"]
        for j, sh in enumerate(shots):
            until, tgt, az, el, dist, lens = sh[:6]
            drift = sh[6] if len(sh) > 6 else 0.05
            u = self.T(until) if until is not None else self.T.end + 1
            if t < u or j == len(shots) - 1:
                k = (t - t0) / max(0.1, u - t0)
                v = self.target(tgt, t, t0, u)
                if isinstance(dist, list):                    # keyed like a target: the camera pulls back or comes in
                    dist = self.target([(a, (d, 0.0, 0.0)) for a, d in dist], t, t0, u)[0]
                W.aim(self.cam, v, az + 4 * k, el, dist * (1 - drift * k), lens)
                return
            t0 = u

    # ------------------------------------------------ overlay
    def overlay(self, argv):
        from PIL import ImageFont
        import hud
        ep, T = self.ep, self.T
        Wd, Hd = hud.W, hud.H
        CREAM, INK, GOLD, WINE = (250, 242, 226), (58, 36, 24), (226, 164, 58), (150, 40, 34)
        fonts = {}

        def F(n, s):
            if (n, s) not in fonts:
                fonts[(n, s)] = ImageFont.truetype(str(ROOT / "assets/fonts" / n), s)
            return fonts[(n, s)]
        caps = chunks(T.words)
        tags = [(T(q[0]), T(q[1]), q[2], q[3], q[4] if len(q) > 4 else 26, q[5] if len(q) > 5 else 0) for q in ep.get("tags", [])]     # (from, until, over whom, words[, size[, higher by]])
        labels = [(T(a), T(b), text) for a, b, text in ep.get("labels", [])]          # big words where the title was
        flash = [(T(a), up, down, k) for a, up, down, k in ep.get("flash", [])]        # one soft burst of light
        endt = T(ep.get("endcard_at", "b%d-0.2" % (len(T.beats) - 1)))
        endt = next((u for u in sorted(T(s[0]) for s in ep["shots"] if s[0] is not None) if endt < u < endt + 0.6), endt)     # the verse never opens over the picture that is about to be cut away

        def draw(d, t, row, L):
            for a, up, down, k in flash:
                q = hud.ease((t - a + up) / up) * (1 - hud.ease((t - a) / down))
                if q > 0.004:
                    d.rectangle((0, 0, Wd, Hd), fill=(255, 246, 224, int(255 * k * q)))
            for a, b, text in labels:
                if a <= t < b:
                    q = hud.ease((t - a) / 0.25) * (1 - hud.ease((t - b + 0.25) / 0.25))
                    size = 78                                                  # long words shrink until they fit
                    while d.textlength(text, font=F("Lora-Bold.ttf", size)) > Wd - 130:
                        size -= 2
                    d.text((Wd / 2, (330 if a < T.beats[1] else 190) - 14 * (1 - hud.ease((t - a) / 0.3))), text, font=F("Lora-Bold.ttf", size), fill=CREAM + (int(255 * q),), anchor="mm", stroke_width=6, stroke_fill=INK + (int(215 * q),))
            if t < T.beats[1]:
                a = int(255 * (1 - hud.ease((t - T.beats[1] + 0.6) / 0.6)))
                size = 60
                while d.textlength(ep["title"], font=F("Lora-Bold.ttf", size)) > Wd - 120:
                    size -= 2
                d.text((Wd / 2, 170), ep["title"], font=F("Lora-Bold.ttf", size), fill=CREAM + (a,), anchor="mm",
                       stroke_width=6, stroke_fill=INK + (int(a * 0.85),))
                d.text((Wd / 2, 238), ep["ref"], font=F("Lora-MediumItalic.ttf", 40), fill=CREAM + (a,),
                       anchor="mm", stroke_width=4, stroke_fill=INK + (int(a * 0.8),))
            for t0, t1, who, label, size, up in tags:
                if t0 <= t < t1 and who in row["pts"]:
                    x, y = row["pts"][who]
                    fi, fo = min(0.2, (t1 - t0) / 6), min(0.3, (t1 - t0) / 6)
                    a = int(255 * hud.ease((t - t0) / fi) * (1 - hud.ease((t - t1 + fo) / fo)))
                    hud.chip(d, x * Wd, y * Hd - size - up, label, size, fill=CREAM, ink=WINE, a=a, pad=(int(size * 0.7), int(size * 0.46)))
            if t >= endt:
                k = hud.ease((t - endt) / 0.5)
                a = int(255 * k)
                lines = ep["verse"]
                hgt = 130 + 78 * len(lines) + 90
                x0, y0, x1 = 90, ep.get("card_y", 250) + int(30 * (1 - k)), Wd - 90
                d.rounded_rectangle((x0, y0, x1, y0 + hgt), 34, fill=(250, 240, 220, int(235 * k)), outline=GOLD + (a,),
                                    width=5)
                size = 50
                while max(d.textlength(s, font=F("Lora-MediumItalic.ttf", size)) for s in lines) > x1 - x0 - 70:
                    size -= 2
                for i, line in enumerate(lines):
                    d.text((Wd / 2, y0 + 100 + i * 78), line, font=F("Lora-MediumItalic.ttf", size), fill=INK + (a,),
                           anchor="mm")
                d.text((Wd / 2, y0 + hgt - 75), ep["verse_ref"], font=F("Nunito-Black.ttf", 36), fill=WINE + (a,),
                       anchor="mm")
            for c in caps:
                if c["s"] - 0.05 <= t < c["e"]:
                    k = hud.ease((t - c["s"] + 0.05) / 0.12)
                    size = 66
                    txt = c["text"].upper()
                    while d.textlength(txt, font=F("Nunito-Black.ttf", size)) > Wd - 140:
                        size -= 2
                    x = Wd / 2 - d.textlength(txt, font=F("Nunito-Black.ttf", size)) / 2
                    y = 1405 + 18 * (1 - k)
                    for w in c["words"]:
                        s = w["w"].replace('"', "").replace("...", "\u2026").upper()
                        col = GOLD if w["s"] <= t < w["e"] + 0.05 else CREAM
                        d.text((x, y), s, font=F("Nunito-Black.ttf", size), fill=col + (int(255 * k),), anchor="lm",
                               stroke_width=7, stroke_fill=INK + (int(230 * k),))
                        x += d.textlength(s + " ", font=F("Nunito-Black.ttf", size))
                    break
        cues = [(0.0, str(ROOT / f"assets/lamb/{ep['slug']}_vo.mp3"), 1.0), (0.05, "ding.wav", 0.16)]
        cues += [(T(a), s, v) for a, s, v in ep.get("sfx", [])]
        cues += [(endt, "ding.wav", 0.16), (endt + 0.6, "sparkle.wav", 0.10)]
        hud.run(draw, cues, T.end, argv)


def chunks(words, maxw=4):
    """Caption groups: up to 4 words, broken at punctuation and at pauses; a group stays up through short gaps."""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        brk = len(cur) >= maxw or w["w"][-1] in ".,?!\u2026\"" or (nxt and nxt["s"] - w["e"] > 0.35)
        if brk or nxt is None:
            out.append({"text": " ".join(x["w"] for x in cur).replace('"', "").replace("...", "\u2026"),
                        "s": cur[0]["s"], "e": cur[-1]["e"], "words": list(cur)})
            cur = []
    for a, b in zip(out, out[1:]):
        a["e"] = min(a["e"] + 0.6, b["s"])
    return out


def main(ep):
    argv = sys.argv[1:]
    if len(argv) >= 2 and argv[1].endswith(".mp4"):
        return Stage(ep).overlay(argv)
    _blender()
    st = Stage(ep)
    kit.run(st.build, st.pose_frame, st.n_frames)
