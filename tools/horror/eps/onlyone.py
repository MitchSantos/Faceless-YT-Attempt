"""Nightmare Minutes EP108, told: the giant who had no heart in his body, and where he keeps it now. No gore: the heart is a light in an egg.
Rule for the pictures: CORAL RED is his (the light in the egg, his ribbon, his seal). YELLOW does not exist until the last parcel."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


SHOTS = (("0", "b1-0.10", "hook"), ("b1-0.10", "box1-0.10", "door"), ("box1-0.10", "card1-0.25", "box"), ("card1-0.25", "v1-0.10", "card"), ("v1-0.10", "only1-0.15", "read"), ("only1-0.15", "b2-0.12", "above"),
         ("b2-0.12", "lamp1-0.30", "chick"), ("lamp1-0.30", "k1-0.20", "listen"), ("k1-0.20", "mouse1-0.30", "poster"), ("mouse1-0.30", "eleph1-0.30", "mouse"), ("eleph1-0.30", "k2-0.15", "eleph"), ("k2-0.15", "wait+1.2", "timer"),
         ("wait+1.2", "k3-0.12", "stare"), ("k3-0.12", "n1-0.15", "one"), ("n1-0.15", "keep1-0.05", "wrote"), ("keep1-0.05", "n2-0.15", "back"),
         ("n2-0.15", "lake1-0.15", "morning"), ("lake1-0.15", "v2-0.10", "lake"), ("v2-0.10", "n3-0.15", "safer"), ("n3-0.15", "church1-0.45", "curtain"), ("church1-0.45", "v3-0.10", "church"), ("v3-0.10", "n4-0.15", "nobody"),
         ("n4-0.15", "well1-0.55", "floor"), ("well1-0.55", "mom1-0.25", "well"), ("mom1-0.25", "o1-0.15", "bucket"), ("o1-0.15", "chest1-1.30", "legs"), ("chest1-1.30", "o2-0.15", "chest"), ("o2-0.15", "p1-0.12", "out"),
         ("p1-0.12", "where1-0.30", "think"), ("where1-0.30", "p2-0.15", "where"), ("p2-0.15", "v4-0.12", "parcel"), ("v4-0.12", "q1-0.20", "fit"), ("q1-0.20", "q1+1.55", "duck"), ("q1+1.55", "q2-0.15", "eye"), ("q2-0.15", "end", "last"))
RX, WX, WY, WZ = 60.0, 60.0, 1.72, -7.0                         # as in duckwell.py
DK = (RX - 1.33, 3.17, 0.640)                                   # the top of my desk
POS = (RX - 1.04, 3.495, 1.52)                                  # the poster
PB = (-2.30, -3.10)                                             # the post box
SWZ = -3.6                                                      # the water, seen from far above
DU = (WX + 0.60, WY + 0.30)                                     # where I swim
BED = (WX - 0.42, WY + 0.0)
TIP = 0.80                                                      # my hand is that much smaller than a grown-up's
HOOK = ((WX + 0.47, WY - 0.80, WZ + 0.60), (WX + 0.60, WY + 0.30, WZ + 0.40), 44)


def shot(T, t):
    for a, b, w in SHOTS:
        if t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T(SHOTS[-1][1])


def _outward(T, t):
    """From the egg to the whole country: how far away, how steep, from where, at what."""
    import numpy as np
    K = ("o2-0.15", "egg2+0.15", "duck1-0.20", "duck1+0.35", "well2+0.10", "well2+0.75", "church2+0.10", "church2+0.75", "island1+0.20", "lake2-0.10", "lake2+0.55", "far1+0.20", "p1-0.12")
    D_ = (0.200, 0.255, 0.62, 1.20, 4.6, 7.0, 25.0, 36.0, 74.0, 165.0, 205.0, 330.0, 520.0)
    EL = (50, 54, 64, 70, 80, 79, 60, 55, 54, 57, 56, 44, 30)
    AZ = (212, 211, 209, 208, 206, 205, 202, 200, 197, 193, 191, 188, 186)
    Q_ = ((0, 0.03, SWZ + 0.13), (0, 0.03, SWZ + 0.12), (0, 0.00, SWZ + 0.12), (0, -0.04, SWZ + 0.10), (0, 0, SWZ + 0.05), (0, 0, SWZ + 0.4), (0, -0.5, 3.0), (0, -1.5, 5.5), (0, -2.0, 4.0), (-1, -7.0, 0.0), (0, -7.0, 0.0), (18, 40, 0.0), (42, 150, 0.0))
    x = [T(k) for k in K]
    # a soft curve through the points: the logarithm of the distance, everything else as it is
    y = np.array([[math.log(d), e, a, *q] for d, e, a, q in zip(D_, EL, AZ, Q_)])
    m = np.zeros_like(y)
    s = np.diff(y, axis=0) / np.diff(x)[:, None]
    ok = s[:-1] * s[1:] > 0
    m[1:-1] = np.where(ok, 2 * s[:-1] * s[1:] / np.where(ok, s[:-1] + s[1:], 1), 0)
    m[0], m[-1] = s[0] * 0.6, s[-1] * 0.5
    t = min(max(t, x[0]), x[-1])
    i = max(0, min(len(x) - 2, int(np.searchsorted(x, t, "right")) - 1))
    h, u = x[i + 1] - x[i], (t - x[i]) / (x[i + 1] - x[i])
    v = (2 * u ** 3 - 3 * u ** 2 + 1) * y[i] + (u ** 3 - 2 * u ** 2 + u) * h * m[i] + (-2 * u ** 3 + 3 * u ** 2) * y[i + 1] + (u ** 3 - u ** 2) * h * m[i + 1]
    d, e, a = math.exp(v[0]), math.radians(v[1]), math.radians(v[2])
    q = tuple(float(k) for k in v[3:])
    return tuple(c + d * k for c, k in zip(q, (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))), q, d


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="onlyone"))

    A = dict(
        hook=[("0", *HOOK), ("1", (WX + 0.49, WY - 0.72, WZ + 0.58), (WX + 0.60, WY + 0.30, WZ + 0.41), 46)],
        door=[("0", (0.95, -4.3, 1.20), (0.02, 0.0, 0.86), 44), ("1", (0.70, -3.5, 1.20), (0.02, 0.0, 0.78), 48)],
        box=[("0", (0.16, -1.02, 1.02), (0.0, -0.33, 0.20), 43), ("1", (0.12, -0.90, 0.98), (0.0, -0.34, 0.24), 48)],
        card=[("0", (0.52, -2.05, 1.02), (0.02, 0.20, 1.00), 47), ("1", (0.46, -1.85, 1.04), (0.02, 0.20, 1.02), 49)],
        read=[("0", (0.0, 0.06, 1.30), (0.03, -1.3, 0.60), 35), ("1", (0.0, 0.04, 1.30), (0.03, -1.3, 0.62), 36)],
        above=[("0", (2.6, -14.0, 19.0), (0.0, -0.9, 0.6), 60), ("1", (2.2, -13.0, 21.0), (0.0, -1.2, 0.4), 47)],
        chick=[("0", (RX - 0.62, 1.30, 1.20), (RX - 0.84, 3.1, 1.02), 33), ("1", (RX - 0.68, 1.55, 1.18), (RX - 0.84, 3.1, 1.03), 37)],
        listen=[("0", (RX - 1.36, 3.455, 1.10), (RX - 1.36, 2.70, 0.915), 29), ("1", (RX - 1.38, 3.44, 1.12), (RX - 1.35, 2.70, 0.935), 33)],
        poster=[("0", (RX - 0.60, 1.20, 1.36), (RX - 0.72, 3.45, 1.28), 31), ("1", (RX - 0.62, 1.50, 1.38), (RX - 0.74, 3.45, 1.30), 34)],
        mouse=[("0", (POS[0] + 0.02, 2.70, POS[2] + 0.17), (POS[0] - 0.02, 3.49, POS[2] + 0.165), 36), ("1", (POS[0] + 0.01, 2.78, POS[2] + 0.17), (POS[0] - 0.02, 3.49, POS[2] + 0.165), 36)],
        eleph=[("0", (POS[0] + 0.02, 2.70, POS[2] - 0.05), (POS[0] - 0.01, 3.49, POS[2] - 0.055), 36), ("eleph1+1.25", (POS[0] + 0.01, 2.74, POS[2] - 0.05), (POS[0] - 0.01, 3.49, POS[2] - 0.060), 36), ("1", (POS[0], 2.80, POS[2] - 0.17), (POS[0] - 0.02, 3.49, POS[2] - 0.200), 36)],
        timer=[("0", (RX - 1.06, 2.36, 1.00), (RX - 1.22, 3.07, 0.70), 39), ("1", (RX - 1.10, 2.46, 0.95), (RX - 1.24, 3.07, 0.70), 40)],
        stare=[("0", (RX - 1.26, 3.46, 0.94), (RX - 1.28, 2.70, 0.80), 25), ("1", (RX - 1.26, 3.43, 0.93), (RX - 1.28, 2.70, 0.81), 26)],
        one=[("0", (RX - 1.24, 3.40, 0.92), (RX - 1.28, 2.62, 0.83), 38), ("1", (RX - 1.25, 3.36, 0.91), (RX - 1.28, 2.62, 0.83), 41)],
        wrote=[("0", (RX - 1.16, 2.62, 1.26), (RX - 1.30, 3.12, 0.62), 40), ("1", (RX - 1.20, 2.70, 1.24), (RX - 1.31, 3.12, 0.62), 42)],
        back=[("0", (0.95, -2.75, 0.72), (0.05, -0.30, 0.52), 40), ("1", (0.85, -2.50, 0.70), (0.05, -0.30, 0.52), 41)],
        morning=[("0", (0.95, -8.6, 0.30), (0.0, 0.0, 0.62), 50), ("1", (0.85, -7.9, 0.34), (0.0, 0.0, 0.64), 51)],
        lake=[("0", (3.2, -16.0, 3.0), (0.0, 1.0, 1.35), 32), ("1", (4.6, -23.0, 6.4), (0.0, 1.0, 1.25), 35)],
        safer=[("0", (PB[0] + 0.30, PB[1] - 1.20, 0.84), (PB[0] + 0.05, PB[1] - 0.25, 0.70), 35), ("1", (PB[0] + 0.26, PB[1] - 1.10, 0.83), (PB[0] + 0.05, PB[1] - 0.25, 0.70), 36)],
        curtain=[("0", (RX - 1.72, 1.62, 1.18), (RX - 0.85, 1.45, 1.12), 27), ("1", (RX - 1.70, 1.56, 1.14), (RX - 0.85, 1.45, 1.14), 30)],
        church=[("0", (1.3, -15.2, 1.3), (0.0, 4.0, 5.2), 24), ("1", (1.1, -16.4, 2.2), (0.0, 4.0, 7.0), 23)],
        nobody=[("0", (0.46, -1.60, 1.12), (0.02, 0.0, 1.20), 38), ("1", (0.34, -1.35, 1.16), (0.02, 0.0, 1.22), 40)],
        floor=[("0", (RX - 0.42, 0.16, 2.20), (RX + 0.52, 3.10, 0.62), 21), ("gone1-0.2", (RX - 0.40, 0.18, 2.24), (RX + 0.50, 3.00, 0.55), 21), ("1", (RX - 0.30, 0.22, 2.32), (RX + 0.30, 2.45, -0.30), 21)],
        well=[("0", (WX + 0.42, WY - 0.62, 1.30), (WX - 0.05, WY + 0.05, WZ), 38), ("1", (WX + 0.36, WY - 0.55, 0.10), (WX - 0.08, WY + 0.05, WZ), 37)],
        bucket=[("0", (WX - 0.02, WY - 0.62, -2.75), (WX + 0.52, WY + 1.22, 0.22), 37), ("1", (WX - 0.04, WY - 0.66, -2.95), (WX + 0.52, WY + 1.18, -0.20), 33)],
        legs=[("0", (WX - 0.66, WY - 0.72, WZ + 1.55), (WX + 1.00, WY + 1.04, WZ + 1.30), 25), ("giant1+0.35", (WX - 0.66, WY - 0.72, WZ + 1.75), (WX + 1.00, WY + 1.04, WZ + 1.75), 25), ("1", (WX - 0.66, WY - 0.72, WZ + 2.45), (WX + 1.00, WY + 1.04, WZ + 3.30), 25)],
        chest=[("0", (WX - 0.50, WY - 0.54, WZ + 2.62), (WX + 1.00, WY + 1.04, WZ + 2.86), 30), ("1", (WX + 0.05, WY + 0.04, WZ + 2.72), (WX + 1.00, WY + 1.04, WZ + 2.84), 36)],
        think=[("0", (WX + 1.28, WY - 0.35, WZ + 1.18), (WX - 0.18, WY + 0.09, WZ + 0.94), 37), ("1", (WX + 1.14, WY - 0.31, WZ + 1.18), (WX - 0.18, WY + 0.09, WZ + 0.96), 40)],
        where=[("0", (WX + 1.24, WY + 0.02, WZ + 1.14), (WX - 0.18, WY + 0.11, WZ + 0.90), 35), ("1", (WX + 1.14, WY + 0.02, WZ + 1.14), (WX - 0.18, WY + 0.11, WZ + 0.92), 37)],
        parcel=[("0", (WX + 1.30, WY - 0.12, WZ + 1.42), (WX - 0.42, WY - 0.06, WZ + 0.98), 24), ("1", (WX + 1.26, WY - 0.12, WZ + 1.30), (WX - 0.42, WY - 0.06, WZ + 0.86), 25)],
        fit=[("0", (WX - 0.40, WY + 0.50, WZ + 1.32), (WX - 0.42, WY - 0.36, WZ + 0.78), 29), ("1", (WX - 0.40, WY + 0.46, WZ + 1.32), (WX - 0.42, WY - 0.36, WZ + 0.78), 30)],
        duck=[("0", (WX - 0.30, WY - 1.10, WZ + 1.12), (WX + 0.52, WY + 0.30, WZ + 0.26), 29), ("1", (WX - 0.22, WY - 1.02, WZ + 1.02), (WX + 0.54, WY + 0.30, WZ + 0.28), 31)],
        eye=[("0", (WX + 0.42, WY - 0.50, WZ + 0.72), (WX + 0.04, WY + 0.05, 3.0), 33), ("1", (WX + 0.42, WY - 0.50, WZ + 0.76), (WX + 0.02, WY + 0.02, 3.0), 41)],
        last=[("0", (WX + 0.42, WY - 0.98, WZ + 0.70), (WX + 0.60, WY + 0.30, WZ + 0.41), 41), ("1", *HOOK)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        n0 = len(out)
        if w == "out":
            n = int((t1 - t0) / 0.125)
            L = [(t0 + (t1 - t0) * i / n, *_outward(T, t0 + (t1 - t0) * i / n)[:2], 35) for i in range(n + 1)]
        else:
            L = [(t0 + (t1 - t0) * float(k) if k in ("0", "1") or k.startswith("0.") else T(k), p, q_, ln) for k, p, q_, ln in A[w]]
        for i, (t, p, q_, ln) in enumerate(L):
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
        for i in range(n0 + 1, len(out)):                       # inside a shot the camera turns the short way round
            k, p, y, *z = out[i]
            y0 = out[i - 1][2]
            while y - y0 > 180:
                y -= 360
            while y - y0 < -180:
                y += 360
            out[i] = (k, p, y, *z)
    return out


def build(st):
    import bpy
    import birch as BI
    import duckwell as M
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 3000
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}
    st.make = dict(house=lambda: M.House(m), garden=lambda: M.Garden(m), nave=lambda: M.Nave(m), room=lambda: M.Room(m), bed=lambda: M.raft(m), story=lambda: M.Story(m), me=lambda: M.me_(m), duk=lambda: M.duck_(m), mom=lambda: M.mom_(m),
                   egg=lambda: M.Egg(m), b1=lambda: M.Box(m, "dw_bxa", 0.34, 0.26, "dw_l1"), b5=lambda: M.Box(m, "dw_bxe", 0.52, 0.40, "dw_l5"), hay=lambda: M.hay(m), hay2=lambda: M.hay(m, 0.085, 420, 5, "dw_hy2"),
                   c0=lambda: M.card(m, "dw_card0", "dw_c0"), c1=lambda: M.card(m, "dw_card1", "dw_c1"), c2=lambda: M.card(m, "dw_card2", "dw_c2"), c3=lambda: M.card(m, "dw_card3", "dw_c3"), cm=lambda: M.card(m, "dw_mine", "dw_cm", 0.21),
                   timer=lambda: M.Timer(m), pail=lambda: M.Bucket(m), eye=lambda: M.Eye(m), fluff=lambda: M.fluffball(m), big=lambda: M.shade(m), pen=lambda: M.pen(m), cover=lambda: M.covers(m),
                   ar=lambda: M.sleeve(m, "dw_ar", 1), arl=lambda: M.sleeve(m, "dw_arl", -1), glint=lambda: M.SA.Glint(m))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.3))
    st.says = {k: BI.words("onlyone", [k]) for k in ("k3", "p1", "q2", "a1", "k1")}
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    calm()
    return sc


def calm():
    import bpy
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)
def beats():
    """When the egg beats: once in the minute I listened; fast at the end, and so at the beginning, which is the end."""
    end, P = 90.85, 90.85 / 120
    L = [P * k for k in range(7)] + [33.15]
    t, d = end, P
    while t > 84.7:
        L.append(t)
        t -= d
        d *= 1.0 if t > 87.9 else 1.09
    return sorted(L)


BEATS = beats()


def pulse(t):
    """One beat: a big bump and a small one."""
    x = 0.0
    for b in BEATS:
        d = t - b
        if -0.2 < d < 0.8:
            x += math.exp(-((d - 0.05) / 0.070) ** 2) + 0.62 * math.exp(-((d - 0.30) / 0.10) ** 2)
    return x


def animate(st, f):
    import birch as BI
    import duckwell as M
    from mathutils import Matrix, Vector as V3
    PI, S, C, G2 = math.pi, math.sin, math.cos, math.pi / 2
    tr, rot, B = Matrix.Translation, Matrix.Rotation, M.B
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = V3(f["cam"].translation)
    R3 = f["cam"].to_3x3().normalized()
    sc, m = st.sc, st.m
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
        calm()
    if not hasattr(st, "says"):
        st.says = {k: BI.words("onlyone", [k]) for k in ("k3", "p1", "q2", "a1", "k1")}
    g = st.got
    hs, gd, nv, rm, bed, sto, me, duk, mo, egg, b1, b5 = (g[k] for k in ("house", "garden", "nave", "room", "bed", "story", "me", "duk", "mom", "egg", "b1", "b5"))
    # ---- everything away
    me.hide(), duk.hide(), egg.set(), b1.set(), b5.set(), g["timer"].set(), g["pail"].set(), g["eye"].set(False), g["glint"].set(), g["ar"].place(), g["arl"].place()
    mo.pose(M.FAR, dict(lids=1, smile=0, jaw=0, gaze=(0, 0)))
    for k in ("hay", "hay2", "c0", "c1", "c2", "c3", "fluff", "big", "pen"):
        g[k].matrix_world = M.FAR
    g["cm"].matrix_world = M.FAR
    for o in g["cover"]:
        o.matrix_world = M.FAR
    bed.root.matrix_world = M.FAR
    out_ = w in ("door", "box", "card", "read", "above", "back", "morning", "lake", "safer", "church", "nobody")
    how = "nave" if w in ("church", "nobody") else "lake" if w in ("morning", "lake", "safer") else "snow"
    hs.set(out_), gd.set(how if out_ else None, t), nv.set(out_ and how == "nave")
    well_ = w in ("hook", "last", "floor", "well", "bucket", "legs", "chest", "think", "where", "parcel", "fit", "duck", "eye")
    room_ = well_ or w in ("chick", "listen", "poster", "mouse", "eleph", "timer", "stare", "one", "wrote", "curtain")
    rm.set(room_, not well_)
    sto.set(w == "out")
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.3) - 1.7) / 0.085)    # noqa: E731
    lips = lambda k: BI.talk(st.says[k], t) if T(k) - 0.05 <= t <= T(k + "_e") + 0.10 else 0.0    # noqa: E731
    gl = 0.10 + 0.95 * pulse(t)
    PALE, ICE = (0.92, 0.96, 1.0), (0.70, 0.86, 1.0)

    # ---- light
    def haze(c):
        if st.__dict__.get("fog") != c:
            st.fog = c
            BI.mist(c)

    def sun(e, col, d, big=0.05):
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, col, big
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def morn(x=0.25, e=2.6, d=(0.75, 0.35, -0.45)):
        st.sky((0.62, 0.70, 0.80), (0.30, 0.42, 0.62), 1.0)
        st.amb.default_value = 1.0
        sun(e, (1.0, 0.88, 0.80), d, 0.03)
        sc.view_settings.exposure = x
        haze((0.56, 0.64, 0.74))

    def dusk(x=0.45):
        st.sky((0.42, 0.44, 0.60), (0.10, 0.14, 0.28), 1.0)
        st.amb.default_value = 0.85
        sun(1.9, (0.80, 0.82, 1.0), (0.70, 0.52, -0.38), 0.05)
        sc.view_settings.exposure = x
        haze((0.30, 0.34, 0.48))

    def inside(x=0.45, b=0.80):
        st.sky((0.24, 0.28, 0.32), (0.24, 0.28, 0.32), 1.0)
        st.amb.default_value = b
        sun(0.0, (1, 1, 1), (0, 0, -1))
        sc.view_settings.exposure = x
        haze((0.20, 0.24, 0.32))

    def key(k, q, e, side=0.7, up=0.7, dist=1.9, size=0.7, col=PALE):
        """A lamp beside the camera: side in radians (+ to the camera's right)."""
        q = V3(q)
        d = V3((cam.x - q.x, cam.y - q.y, 0)).normalized()
        s = V3((-d.y, d.x, 0))
        F(k, q + (d * C(side) + s * S(side)) * dist + V3((0, 0, up)), q, size, e, col)

    def welllight(x=0.60, k=1.0, b=0.62):
        """Daylight from the hole up there, a little light on the water."""
        inside(x, b)
        F(3, (WX - 0.3, WY - 0.6, 2.3), (WX, WY, -6), 1.2, 240 * k, ICE)

    # ---- hands and people
    def hand(X, p, F_, n):
        R = X.to_3x3().normalized()
        return B.grip(X @ V3(p), (R @ V3(F_)).normalized(), (R @ V3(n)).normalized())

    def kid(who, x, y, turn=0.0, z=0.0, hands=None, signs=("rest", "rest"), how="stand", **kw):
        fc = dict(lids=1 - blink(), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(kw.pop("face", {}))
        for h, q in zip(who.g.hands, signs):
            h.sign(q)
        kw.setdefault("hint", (0.55, 0.35, -0.60))
        dz = dict(stand=0.0, sit=getattr(who, "off", 0.0), kneel=-0.248 * who.k)[how]
        X = tr((x, y, z + dz)) @ rot(turn, 4, "Z") @ rot(kw.get("lean", 0.0), 4, "X") @ Matrix.Scale(who.k, 4)
        if hands:
            kw["hands"] = tuple(None if q is None else q if isinstance(q, Matrix) else hand(X, *q) for q in hands)
        getattr(who, how)(x, y, turn, z=z, face=fc, **kw)
        return X

    CUP = tuple(((s * 0.062, -0.262, 1.040), (-s * 0.30, -0.90, 0.22), (-s * 0.42, 0.20, 0.88)) for s in (-1, 1))    # both hands under the egg
    HOLD = (0.0, -0.352, 1.068)

    def paper(X, c, tilt=0.30, wide=0.24):
        """A card in both hands of somebody whose frame is X: (its matrix, both hands). They read it."""
        Mc = tr(X @ V3(c)) @ (X.to_3x3().normalized().to_4x4()) @ rot(PI, 4, "Z") @ rot(tilt, 4, "X")
        R = Mc.to_3x3()
        H_ = [B.grip(Mc @ V3((s * (wide / 2 + 0.044), 0.024, -0.080)), (R @ V3((-s * 0.86, 0.0, 0.50))).normalized(), (R @ V3((-s * 0.04, -1.0, 0.02))).normalized()) for s in (1, -1)]
        return Mc, H_

    def before(c, dist=0.46, down=-0.03, side=0.0, turn=0.0, hands=(1, 1), k_=1.0):
        """A card in my own hands, from my side."""
        Mc = tr(cam + R3 @ V3((side, down, -dist))) @ R3.to_4x4() @ rot(-G2 + 0.10, 4, "X") @ rot(turn, 4, "Y")
        c.matrix_world = Mc @ Matrix.Diagonal((k_, k_, k_, 1))
        R = Mc.to_3x3()
        for k, s, on in (("ar", 1, hands[0]), ("arl", -1, hands[1])):
            if on:
                g[k].h.set((0.02, 0.02, 0.03, 0.05), 0.42)
                Wm = B.grip(Mc @ V3((s * 0.172, 0.036, -0.095)), (R @ V3((-s * 0.84, 0.0, 0.54))).normalized(), (R @ V3((-s * 0.04, -1.0, 0.02))).normalized())
                g[k].place(Wm, cam + R3 @ V3((s * 0.27, -0.34, -0.02)), hint=tuple(R3 @ V3((s * 0.70, -0.65, 0.2))), L=0.27)
        return Mc

    def raft(dz=0.0):
        bed.root.matrix_world = tr((BED[0], BED[1], WZ - 0.20 + 0.010 * S(1.5 * t) + dz)) @ rot(0.012 * S(1.1 * t), 4, "Y") @ rot(0.010 * S(0.9 * t + 1), 4, "X") @ tr((0, -1.19, 0))
        return WZ + 0.010 * S(1.5 * t) + dz

    def swim(turn=0.0, look_=0.0, nod=0.02, **face):
        """In the last parcel's coat I float like a duck."""
        z = WZ - 0.72 * duk.k + 0.012 * S(1.7 * t)
        fc = dict(lids=1.04 - blink(0.5), smile=0.12, gaze=(0.0, 0.0))
        fc.update(face)
        X = kid(duk, DU[0], DU[1], turn + 0.03 * S(0.9 * t), z, hands=CUP, signs=("hang", "hang"), nod=nod, head=look_, tilt=0.03 * S(1.1 * t), hint=(0.80, 0.25, -0.45), face=fc)
        Eg = tr(X @ V3(HOLD)) @ rot(turn, 4, "Z") @ rot(0.10, 4, "X")
        egg.set(Eg @ tr((0, 0, -0.030)), gl, 1.0, X @ V3((0, HOLD[1] - 0.075, HOLD[2] + 0.05)))
        return X
    hero, wide = (0.0, 0.0, 1.3), 1.0
    STEP = 0.058
    BX = tr((0.0, -0.40, STEP))
    EGGB = lambda X: X @ tr((0, 0, 0.128)) @ rot(1.25, 4, "X") @ tr((0, 0, -0.040))    # noqa: E731  (it lies in the hay)

    # ================================================================ I got a real heart
    if w in ("hook", "last"):
        welllight(0.62, 0.9, 0.62)
        rm.set(True, False, away=1.0)
        raft()
        X = swim(-0.10, 0.0, 0.03, jaw=0.0, smile=0.10)
        key(0, (DU[0], DU[1], WZ + 0.5), 9.0, 0.55, 0.55, 1.05, 0.5, (1.0, 0.95, 0.90))
        hero, wide = X @ V3((0, -0.12, 1.42)), 1.6
    elif w == "door":
        morn()
        q = ease(t, t0 + 0.05, t0 + 0.75)
        hs.set(True, 1.75 * q, 1.0, 26.0)
        b1.set(BX, 0.0)
        kid(me, 0.02, 0.50 - 0.16 * ease(t, t0 + 0.3, t0 + 1.0), 0.0, 0.08, nod=0.30 * ease(t, t0 + 0.55, t0 + 0.95), step=0.16 * ease(t, t0 + 0.3, t0 + 1.0), hands=(None, None), face=dict(gaze=(0, -0.4 * q), jaw=0.10 * q, smile=0.15))
        key(0, (0, 0, 1.0), 60, -0.7, 1.2, 3.2, 1.2)
        hero, wide = (0.0, 0.1, 1.0), 3.0
    elif w == "box":
        morn(0.15)
        hs.set(True, 1.75, 1.0, 20.0)
        q = ease(t, t0 + 0.02, t0 + 0.55)
        b1.set(BX, 0.25 + 0.75 * q, False)
        g["hay"].matrix_world = BX
        egg.set(EGGB(BX), 0.16 + 0.05 * S(5 * t))
        hh = 0.26 + 0.17 * (1 - 0.45 * q)
        r = 0.05 + 0.20 * q
        L = [((s * (r + 0.075) / me.k, 0, 0), (-s * 0.80, -0.45, -0.38), (-s * 0.45, 0.25, -0.86)) for s in (-1, 1)]
        X = tr((0, 0.10, 0.08 - 0.248 * me.k)) @ rot(0.16, 4, "X") @ Matrix.Scale(me.k, 4)
        H_ = [B.grip(V3((s * (r + 0.070), -0.33 + 0.02 * q, STEP + hh + 0.015)), V3((-s * 0.80, -0.50, -0.30)).normalized(), V3((-s * 0.30, 0.10, -0.94)).normalized()) for s in (-1, 1)]
        kid(me, 0, 0.12, 0.0, 0.08, hands=H_, signs=("hang", "hang"), how="kneel", lean=0.14, nod=0.35, face=dict(gaze=(0, -0.5), smile=0.2))
        key(0, (0, -0.4, 0.3), 5.5, -0.7, 0.8, 1.2, 0.5)
        hero, wide = BX @ V3((0, -0.02, 0.15)), 1.0
    elif w == "card":
        morn()
        hs.set(True, 1.75, 1.0, 22.0)
        b1.set(BX, 1.0, False)
        g["hay"].matrix_world = BX
        egg.set(EGGB(BX), 0.14)
        q = ease(t, t0, t0 + 0.55)
        X = tr((0.02, 0.26, 0.08)) @ Matrix.Scale(me.k, 4)
        Mc, H_ = paper(X, (0.0, -0.375, 1.02 + 0.06 * q), 0.42)
        g["c0"].matrix_world = Mc
        kid(me, 0.02, 0.26, 0.0, 0.08, hands=H_, signs=("open", "open"), hint=(0.70, 0.30, -0.65), nod=0.12, face=dict(gaze=(0.12 * S(3.2 * t), -0.35), smile=0.1, lids=0.92 - blink(1.0)))
        key(0, (0, 0.2, 1.0), 16, -0.7, 0.8, 2.0, 0.9)
        hero, wide = (0.02, 0.05, 1.10), 2.0
    elif w == "read":
        morn(0.10)
        hs.set(True, 1.75, 1.0, 14.0)
        b1.set(BX, 1.0, False)
        g["hay"].matrix_world = BX
        egg.set(EGGB(BX), 0.14)
        Mc = before(g["c0"], 0.47, 0.045 + 0.004 * S(1.6 * t), 0.0, 0.02 * S(0.9 * t))
        F(0, cam + R3 @ V3((-0.45, 0.40, 0.10)), Mc.translation, 0.4, 1.1, PALE)
        hero, wide = tuple(Mc.translation), 1.5
    elif w == "above":
        morn(0.15)
        hs.set(True, 1.75, 1.0, 22.0)
        b1.set(BX, 1.0, False)
        X = tr((0.02, 0.10, 0.08)) @ Matrix.Scale(me.k, 4)
        kk = ease(t, T("only1") + 0.35, T("only1") + 0.75)
        Mc, H_ = paper(X, (0.0, -0.375, 1.06), 0.42)
        g["c0"].matrix_world = Mc
        kid(me, 0.02, 0.10, 0.0, 0.08, hands=H_, signs=("open", "open"), hint=(0.70, 0.30, -0.65), nod=0.12 - 0.62 * kk, face=dict(gaze=(0.0, 0.3 * kk)))
        hero, wide = (0.02, 0.10, 1.0), 6.0

    # ================================================================ a chick, I thought
    elif w in ("chick", "listen", "stare", "one", "timer", "wrote"):
        inside(0.42, 0.72)
        day, col, lamp = 0.75, (0.72, 0.84, 1.0), 1.0
        big_ = pulse(t) if w == "stare" else 0.0
        hop = 0.022 * max(0.0, S(PI * min(1.0, max(0.0, (t - 33.16) / 0.20)))) + 0.008 * max(0.0, S(PI * min(1.0, max(0.0, (t - 33.42) / 0.16))))
        NEST = tr(rm.on_desk(-0.06, 0.02, 0.0 + hop))
        TM = tr(rm.on_desk(0.155, -0.10, 0.7 * hop)) @ rot(0.12, 4, "Z")
        if w == "chick":
            q = 0.5 - 0.5 * C(1.5 * u)
            X = kid(me, RX - 0.70, 2.86, -0.28, 0.0, hands=CUP, signs=("hang", "hang"), hint=(0.75, 0.30, -0.50), nod=0.20 + 0.05 * q, tilt=0.06 * S(1.3 * t), face=dict(smile=0.55, gaze=(0, -0.5), lids=1.0 - blink(0.7)))
            egg.set(tr(X @ V3(HOLD)) @ rot(0.06 * S(2.1 * t), 4, "Y") @ tr((0, 0, -0.030)), gl, 1.0)
            g["hay2"].matrix_world = NEST
            key(0, X @ V3((0, 0, 1.3)), 17, -0.60, 0.45, 1.4, 0.7)
            F(1, (RX + 1.2, 1.8, 2.1), (RX - 0.6, 2.9, 1.0), 0.8, 10, ICE)
            hero, wide = X @ V3((0, -0.20, 1.30)), 1.6
        else:
            g["hay2"].matrix_world = NEST
            Eg = NEST @ tr((0, 0, 0.012))
            egg.set(Eg, gl, 2.6 if w == "stare" else 1.0)
            left = 60.0
            if w in ("timer", "stare"):
                a = T("minute1") + 0.45
                left = 60.0 - 60.0 * max(0.0, min(1.0, (t - a) / (33.55 - a)))
            elif w in ("one", "wrote"):
                left = 0.0
            press = 0.0
            if w in ("timer", "stare", "one"):
                press = max(0.0, 1 - abs(t - T("timer1") - 0.42) / 0.12)
            if w not in ("wrote", "listen"):
                g["timer"].set(TM, left, 1.0, press)
            if w == "listen":
                q = ease(t, T("listen1") - 0.42, T("listen1") + 0.10)       # from under the lamp up to my ear, like a shell
                Ee = V3((-0.020, -0.320, 1.200)).lerp(V3((-0.128, -0.026, 1.425)), q) + V3((-0.075, -0.05, 0.0)) * S(PI * q)
                F_, n = V3((0.25, -0.80, 0.50)).lerp(V3((0.12, 0.05, 0.99)), q).normalized(), V3((0.45, 0.45, 0.80)).lerp(V3((0.98, 0.02, 0.05)), q).normalized()
                X = kid(me, RX - 1.38, 2.47, PI, 0.0, how="sit", lean=0.30 - 0.06 * q, tilt=-0.16 * q, nod=0.10 * (1 - q) + 0.02, head=-0.25 * (1 - q),
                        hands=((Ee - F_ * 0.078 - n * 0.040, F_, n), tr(rm.on_desk(-0.33, -0.17, 0.030)) @ B.grip(V3((0, 0, 0)), V3((0.35, 0.93, 0.05)).normalized(), V3((0.0, 0.05, -1.0)).normalized())),
                        signs=("hang", "open"), hint=(0.85, 0.15, -0.55), face=dict(lids=1.0 - 0.45 * ease(t, T("listen1") + 0.05, T("listen1") + 0.35) - blink(0.1), smile=0.25, gaze=(-0.35 * (1 - q) - 0.30 * q, -0.35 * (1 - q))))
                egg.set(tr(X @ V3(Ee)) @ rot(-0.25 * (1 - q), 4, "X") @ tr((0, 0, -0.040)), 0.20 * gl)
                sc.view_settings.exposure = 1.15
                key(0, X @ V3((0, -0.05, 1.42)), 52.0, 0.5, 0.30, 0.95, 0.6), F(1, (RX - 0.3, 2.2, 1.9), X @ V3((0, 0, 1.2)), 0.6, 8, ICE)
                hero, wide = X @ V3((0, -0.08, 1.42)), 1.4
            elif w == "timer":
                P = TM @ V3((0.045, 0.0, 0.119 - 0.007 * press))
                k = ease(t, t0 - 0.2, T("timer1") + 0.30)
                k2 = ease(t, T("timer1") + 0.60, T("timer1") + 1.2)
                Fd, n = V3((-0.42, 0.62, -0.66)).normalized(), V3((-0.35, -0.75, -0.50))
                n = (n - Fd * n.dot(Fd)).normalized()
                tip = P + V3((0.05, -0.16, 0.14)) * (1 - k) + V3((0.16, -0.30, 0.10)) * k2
                h = g["ar"].h
                h.set((0.10, 1.25, 1.30, 1.35), 0.75)
                g["ar"].place(B.grip(tip - (Fd * 0.176 + Fd.cross(n) * 0.0285) * TIP, Fd, n), V3((RX - 0.92, 2.36, 0.98)), hint=(0.8, -0.2, -0.5), L=0.27)
                F(0, (RX - 0.75, 2.45, 1.45), TM.translation, 0.4, 3.0, PALE)
                hero, wide = TM @ V3((0, -0.03, 0.05)), 1.0
            elif w in ("stare", "one"):
                v = max(0.0, min(1.0, (t - 33.13) / 0.10)) if w == "stare" else 1.0
                sl = 0.55 * ease(t, t0 + 0.4, 32.6) * (1 - v) if w == "stare" else 0.0
                X = kid(me, RX - 1.30, 2.60 - 0.05 * v, PI, 0.0, how="sit", lean=0.26 - 0.16 * v, nod=0.10 - 0.08 * v + 0.10 * sl, tilt=0.05 * (1 - v),
                        hands=[((s * 0.092, -0.170, 1.235), (-s * 0.16, 0.06, 0.98), (-s * 0.35, 0.92, -0.05)) for s in (-1, 1)] if v < 0.5 and w == "stare" else [(((s * 0.20, -0.30, 1.02)), (-s * 0.25, -0.95, 0.10), (0.0, 0.10, -0.99)) for s in (-1, 1)],
                        signs=("fist", "fist") if v < 0.5 else ("open", "open"), hint=(0.45, 0.10, -0.90) if v < 0.5 else (0.85, 0.2, -0.45),
                        face=dict(lids=(1.0 - 0.75 * sl) * (1 - v) + 1.30 * v - (blink(1.2) if w == "stare" and v < 0.1 else 0.0), smile=-0.05 * (1 - v), jaw=0.20 * v * (w == "stare") + lips("k3"), gaze=(0.0, -0.45 * (1 - 0.35 * (w == "one")))))
                if w == "stare":
                    lamp = 1.0 - 0.6 * min(1.0, big_)
                    F(2, NEST.translation + V3((0, -0.02, 0.30)), X @ V3((0, 0, 1.4)), 0.30, 11.0 * min(1.3, big_), (1.0, 0.24, 0.14))
                key(0, X @ V3((0, -0.05, 1.42)), (17.0 if w == "one" else 11.0) * (1 - 0.7 * min(1.0, big_)), 0.55, 0.30, 0.95, 0.5), F(1, (RX - 0.2, 2.0, 1.9), X @ V3((0, 0, 1.2)), 0.6, 9 * (1 - 0.6 * min(1.0, big_)), ICE)
                hero, wide = X @ V3((0, -0.10, 1.42)), 1.7
            elif w == "wrote":
                Mc = tr(rm.on_desk(-0.02, -0.105, 0.0035)) @ rot(-0.10, 4, "Z") @ rot(-G2, 4, "X") @ tr((0, 0, 0))
                egg.set(tr(rm.on_desk(-0.31, 0.02, 0.012)), gl)
                g["hay2"].matrix_world = tr(rm.on_desk(-0.31, 0.02, 0.0))
                # I have three lines already; "KEEP THIS" comes now
                a, b = t0 + 0.05, T("keep1") - 0.18
                q = max(0.0, min(1.0, (t - a) / (b - a)))
                y0 = [0.30, 0.115]                              # where the two lines stand (0..1 of the card, from below)
                i = 0 if q < 0.5 else 1
                x = 0.23 + 0.54 * ((2 * q) % 1.0 if q < 1 else 1.0)
                for j, o in enumerate(g["cover"]):
                    e_ = 0.23 if j > i else 0.80 if j < i or q >= 1 else x
                    if e_ < 0.79:
                        o.matrix_world = Mc @ tr((0.24 * (0.5 * (e_ + 0.80) - 0.5), -0.0026, 0.336 * (y0[j] + 0.085 - 0.5))) @ Matrix.Diagonal(((0.80 - e_) / 0.57, 1, 1, 1))
                g["cm"].matrix_world = Mc
                scr = 0.5 + 0.5 * S(26 * t)
                lift = 0.012 * (1 - min(1.0, abs((2 * q) % 1.0 - 0.0) / 0.06)) if 0 < q < 1 else 0.02 * min(1.0, max(0.0, t - b) / 0.2)
                P = Mc @ V3((0.24 * (x - 0.5), -0.004 - lift, 0.336 * (y0[i] + 0.035 + 0.085 * scr - 0.5)))
                Pn = tr(P) @ rot(0.55, 4, "Y") @ rot(0.45, 4, "X")
                g["pen"].matrix_world = Pn
                ax = (Pn.to_3x3() @ V3((0, 0, 1))).normalized()
                Fd = V3((-0.60, 0.42, -0.68)).normalized()
                n = V3((-0.72, 0.05, -0.60))
                n = (n - Fd * n.dot(Fd)).normalized()
                W_ = M.GM.pinch(g["ar"].h, P + ax * 0.042, Fd, n, 0.0095, (0.95, 1.10, 1.20))
                g["ar"].place(B.grip(W_, Fd, n), V3((RX - 1.00, 2.45, 0.96)), hint=(0.85, -0.2, -0.4), L=0.27)
                h = g["arl"].h
                h.set((0.20, 0.22, 0.25, 0.30), 0.35)
                g["arl"].place(B.grip(rm.on_desk(-0.215, -0.235, 0.024), V3((0.50, 0.86, -0.02)).normalized(), V3((0.05, 0.02, -1.0)).normalized()), V3((RX - 1.62, 2.45, 0.96)), hint=(-0.85, -0.2, -0.4), L=0.27)
                F(0, (RX - 1.75, 2.70, 1.35), Mc.translation, 0.4, 2.2, PALE)
                hero, wide = tuple(P), 1.2
        rm.set(True, True, 0.0, day, col, lamp)

    # ================================================================ the bigger the animal
    elif w in ("poster", "mouse", "eleph"):
        inside(0.45, 0.85)
        rm.set(True, True, 0.0, 0.75, lamp=1.0)
        g["hay2"].matrix_world = tr(rm.on_desk(-0.06, 0.02))
        egg.set(tr(rm.on_desk(-0.06, 0.02, 0.012)), gl)
        if w == "poster":
            pt = ease(t, t0 + 0.35, T("bigger1") + 0.15)
            q = ease(t, T("slower1") - 0.2, T("slower1") + 0.5)
            aim = V3((RX - 0.80, 3.30, 1.60 - 0.22 * q))
            X = tr((RX - 0.40, 2.80, 0)) @ rot(-0.10, 4, "Z") @ Matrix.Scale(me.k, 4)
            wr = V3((RX - 0.66, 3.02, 1.17 - 0.09 * q)).lerp(X @ V3((-0.20, -0.10, 0.85)), 1 - pt)
            d = (aim - wr).normalized()
            n = V3((0.2, -0.3, -0.9))
            n = (n - d * n.dot(d)).normalized()
            kid(me, RX - 0.40, 2.80, -0.10, 0.0, hands=(B.grip(wr, d, n), None), signs=("point", "rest"), hint=(0.75, 0.10, -0.60), head=-0.22 * pt + 0.12 * q, nod=-0.02, face=dict(smile=0.35, lids=1.08 - blink(0.2), gaze=(-0.2 * pt, 0.05)))
            key(0, (RX - 0.5, 3.0, 1.2), 15, -0.6, 0.75, 1.5, 0.8)
            hero, wide = (RX - 0.6, 3.2, 1.3), 2.6
        else:
            # my finger beats time next to them
            Py = POS[1] - 0.006
            if w == "mouse":
                a = max(0.0, S(2 * PI * 5.0 * (t - T("mouse1")))) if t > T("mouse1") - 0.05 else 0.35
                P = V3((POS[0] - 0.015, Py - 0.014 * a, POS[2] + 0.115))
            else:
                a = 1.0
                for b in (T("eleph1") + 0.22, T("eleph1") + 1.30):
                    a = min(a, min(1.0, abs(t - b) / 0.16))
                k = ease(t, T("eleph1") + 1.40, T("eleph1") + 1.95)
                P = V3((POS[0] - 0.005 + 0.015 * k, Py - 0.020 * a, POS[2] - 0.135 - 0.185 * k))
            Fd, n = V3((-0.52, 0.62, 0.58)).normalized(), V3((-0.62, 0.22, -0.75))
            n = (n - Fd * n.dot(Fd)).normalized()
            g["ar"].h.set((0.12, 1.25, 1.30, 1.35), 0.85)
            g["ar"].place(B.grip(P - (Fd * 0.176 + Fd.cross(n) * 0.0285) * TIP, Fd, n), cam + V3((0.24, 0.10, -0.42)), hint=(0.75, -0.25, -0.55), L=0.27)
            F(0, cam + V3((-0.55, 0.0, 0.35)), (POS[0], POS[1], POS[2]), 0.5, 5.0, PALE)
            hero, wide = (POS[0], POS[1], POS[2]), 1.8

    # ================================================================ back it goes, and what came of it
    elif w == "back":
        dusk()
        hs.set(True, 0.0, 1.25, 0.0)
        b1.set(BX, 0.0)
        X = BX @ tr((0.0, 0.055, 0.283)) @ rot(-0.35, 4, "X")
        g["cm"].matrix_world = X @ tr((0, 0, 0.165))
        q = ease(t, t0 + 0.30, t1 + 0.1)                        # something goes between us and the last light
        d = V3((0.70, 0.52, -0.38)).normalized()
        g["big"].matrix_world = tr(V3((0.0, -0.3, 1.2)) - d * 46 + V3((-0.6, 0.75, 0)).normalized() * (9.0 * (1 - q) + 0.2)) @ Matrix.Scale(1.0, 4)
        key(0, (0, -0.4, 0.5), 5 * (1 - 0.55 * q), -0.7, 0.8, 1.7, 0.7)
        hero, wide = tuple(X.translation), 1.8
    elif w == "morning":
        morn(0.25, 2.2)
        q = ease(t, t0 + 0.02, t0 + 0.55)
        hs.set(True, 1.75 * q, 1.0, 26.0)
        kid(me, 0.02, 0.36, 0.0, 0.08, nod=0.10 * ease(t, t0 + 0.4, t0 + 0.8), hands=(None, ((0.215, -0.06, 1.40), (-0.02, 0.10, 0.99), (-0.9, 0.3, 0.1))) if False else None, face=dict(lids=1.0 + 0.25 * ease(t, t0 + 0.5, t0 + 0.7) - blink(2.0), jaw=0.30 * ease(t, t0 + 0.5, t0 + 0.8), gaze=(0, -0.2)))
        key(0, (0, 0.2, 1.0), 50, -0.7, 1.0, 3.2, 1.2)
        hero, wide = (0.02, 0.2, 1.0), 2.6
    elif w == "lake":
        morn(0.20, 2.4)
        hs.set(True, 1.75, 1.0, 26.0)
        kid(me, 0.02, 0.05, 0.0, 0.08, head=0.5 * S(1.4 * u), face=dict(lids=1.2, jaw=0.2))
        hero, wide = (0.0, 0.5, 1.2), 5.0
    elif w == "safer":
        morn(0.15, 2.4)
        hs.set(True, 0.0, 1.0)
        g["c1"].matrix_world = tr((PB[0], PB[1] - 0.262, 0.695)) @ rot(-0.05, 4, "X") @ rot(0.035, 4, "Y")
        key(0, (PB[0], PB[1] - 0.25, 0.75), 4.5, -0.8, 0.5, 1.1, 0.6)
        hero, wide = (PB[0], PB[1] - 0.26, 0.72), 1.4
    elif w == "curtain":
        inside(0.45, 0.62)
        rm.set(True, True, 0.0, 0.5, (0.45, 0.72, 0.95), 0.0)
        q = ease(t, t0 + 0.1, t0 + 0.8)
        kid(me, RX - 0.92, 1.45, -G2 + 0.10, 0.0, nod=0.05 - 0.40 * q, head=0.10 * S(1.5 * u), face=dict(lids=1.0 + 0.28 * q - blink(2.2), jaw=0.28 * q, gaze=(0, 0.35 * q)))
        for i, (c, dy, dz) in enumerate((((0.10, 0.42, 1.0), -0.42, 0.10), ((0.10, 0.85, 0.62), 0.32, 0.36), ((0.55, 0.30, 1.0), 0.05, -0.12))):
            F(i, (RX - 1.78, 1.45 + dy + 0.10 * S(0.8 * t + i), 1.35 + dz), (RX - 0.92, 1.45, 1.12), 0.13, 6.0, c)
        hero, wide = (RX - 1.02, 1.45, 1.14), 1.5
    elif w in ("church", "nobody"):
        inside(0.70, 0.90)
        hs.set(True, 1.75 if w == "church" else 0.0, 1.2, 16.0 if w == "church" else 0.0)
        F(1, (0, 16, 12), (0, 2, 2), 6, 1500, (0.6, 0.75, 1.0)), F(2, (-4, -12, 6), (0, 1, 2), 3, 500, (0.8, 0.85, 1.0))
        if w == "church":
            kid(me, 0.02, 0.10, 0.0, 0.08, nod=-0.5, head=0.4 * S(1.1 * u), face=dict(lids=1.2, jaw=0.3))
            hero, wide = (0.0, 0.5, 1.4), 5.0
        else:
            g["c2"].matrix_world = tr((0.0, -0.012, 1.24)) @ rot(0.02, 4, "Y")
            F(0, (-0.75, -0.55, 2.3), (0.15, 0, 1.0), 0.06, 14, (0.25, 0.50, 1.0)), F(3, (0.8, -0.5, 0.45), (0, 0, 1.4), 0.05, 9, (0.35, 1.0, 0.75))
            hero, wide = (0.0, 0.0, 1.24), 1.4

    # ================================================================ I live in a well now
    elif w == "floor":
        inside(0.50, 0.85)
        q = ease(t, t0 + 0.0, t0 + 0.55)
        rm.set(True, False, 1.45 * q, 0.9, lamp=0.6)
        raft()
        k = ease(t, t0 + 0.25, T("gone1") - 0.15)
        y = 3.98 - 0.66 * k
        lk = ease(t, T("gone1") - 0.10, T("gone1") + 0.35)
        X = kid(me, RX + 0.80, y, 0.12, 0.0, hands=(None, None) if lk < 0.02 else [tr((0, 0, 0)) @ hand(tr((RX + 0.80, y, 0)) @ rot(0.12, 4, "Z") @ Matrix.Scale(me.k, 4), V3((s * 0.262, -0.03, 0.80)).lerp(V3((s * 0.44, -0.10, 1.10)), lk), V3((s * 0.05, -0.12, -0.99)).lerp(V3((s * 0.80, -0.35, 0.40)), lk), V3((-s * 0.98, 0.05, -0.05)).lerp(V3((0.0, -0.30, -0.95)), lk)) for s in (-1, 1)],
                signs=("rest", "rest") if lk < 0.02 else ("open", "open"), step=0.62 * k + 0.0, nod=0.45 * lk, lean=-0.10 * lk, hint=(0.8, 0.3, -0.4), face=dict(lids=1.0 + 0.28 * lk - blink(0.9) * (1 - lk), jaw=0.30 * lk, gaze=(0, -0.6 * lk)))
        F(0, (RX + 0.1, 0.5, 2.3), (RX + 0.7, 3.2, 0.9), 0.8, 26, PALE)
        F(3, (WX - 0.3, WY - 0.6, 2.3), (WX, WY, -6), 1.2, 150, ICE)
        hero, wide = (RX + 0.75, 3.2, 1.0), 3.5
    elif w in ("well", "bucket", "legs", "chest", "think", "where", "parcel", "fit"):
        welllight(0.60, 1.0 if w != "well" else 1.3)
        rm.set(True, False, 1.45, 0.9, lamp=0.0)
        z = raft()
        sx, sy = BED[0] + 0.24, BED[1] + (0.42 if w in ("parcel", "fit") else 0.06)
        LAP = tuple(((s * 0.105, -0.315, 0.800), (-s * 0.10, -0.95, -0.28), (0.0, 0.28, -0.96)) for s in (-1, 1))
        sit = lambda **kw: kid(me, sx, sy, kw.pop("turn", G2), z - 0.005, how="sit", **kw)    # noqa: E731
        LK = (WX + 0.20, WY, WZ + 0.9)
        if w == "well":
            sit(hands=LAP, signs=("open", "open"), nod=-0.45, hint=(0.75, 0.3, -0.5), face=dict(smile=0.1))
            hero, wide = (sx, sy, z + 0.6), 6.0
        elif w == "bucket":
            q = ease(t, t0 - 0.6, t1 + 1.6)
            at = V3((WX + 0.52, WY + 1.02, -0.25 - 1.75 * q))
            A_ = 0.05 * S(2.3 * t)
            X = tr((RX + 0.70, 3.30, 0.0)) @ rot(0.10, 4, "Z")
            hd = (X @ V3((-0.09, -0.56, 0.60)), X @ V3((0.03, -0.60, 0.71)))
            for h in mo.g.hands if hasattr(mo, "g") else mo.hands:
                h.set((1.02, 1.05, 1.08, 1.12), 0.85)
            dn_ = 0.05 * S(5.5 * t)
            mo.pose(X, dict(lids=1 - blink(2.2), smile=0.65, jaw=0.12, nod=0.30, yaw=0.0, gaze=(0, -0.4)), lean=0.42, hint=(0.75, 0.2, -0.6),
                    hands=tuple(B.grip(p + V3((s * 0.055, 0.045, 0.045 + s * dn_)), V3((-s * 0.75, -0.55, -0.35)).normalized(), V3((-s * 0.25, 0.62, -0.74)).normalized()) for s, p in zip((-1, 1), hd)))
            g["pail"].set(at, A_, 0.4 + 0.25 * S(0.9 * t), tuple(hd[0]))
            F(0, (WX - 0.4, WY + 0.0, 0.9), (RX + 0.65, 2.9, 1.0), 0.5, 13, PALE), F(1, (WX - 0.5, WY - 0.6, -2.6), at, 0.5, 26, (1.0, 0.90, 0.80))
            F(3, (WX - 0.3, WY - 0.6, 2.3), (WX, WY, -6), 1.2, 90, ICE)
            hero, wide = tuple(at), 4.0
        elif w in ("legs", "chest"):
            a, z0, hh = rm.chk
            q = V3((WX + 1.0 * S(a), WY + 1.0 * C(a), z0 + 0.5 * hh))
            F(0, (cam.x - 0.25, cam.y + 0.05, cam.z + 0.35), (WX + 1.4 * S(a), WY + 1.4 * C(a), cam.z - 0.1), 0.35, 11 if w == "legs" else 7, (1.0, 0.90, 0.78))
            hero, wide = (WX + 1.42 * S(a), WY + 1.42 * C(a), cam.z), 2.2
        elif w in ("think", "where"):
            k = ease(t, T("know1") + 0.5, T("know1") + 0.9)
            if w == "think":
                X = sit(hands=LAP, signs=("open", "open"), hint=(0.75, 0.3, -0.5), turn=G2 - 0.28, tilt=0.14 * k, nod=0.03, face=dict(smile=0.35 + 0.35 * k, lids=1.0 - 0.16 * k - blink(1.4), gaze=(0.0, 0.05)))
            else:
                q = ease(t, t0 + 0.05, t0 + 0.45)
                v = ease(t, T("duck2") + 0.35, T("duck2") + 0.70) * (1 - ease(t, T("duck2") + 0.95, T("duck2") + 1.25))
                v2 = ease(t, T("duck2") + 1.0, T("duck2") + 1.35)
                H_ = [(V3((s * 0.105, -0.315, 0.800)).lerp(V3((s * 0.300, -0.235, 1.060)), q), V3((-s * 0.10, -0.95, -0.28)).lerp(V3((s * 0.70, -0.66, 0.25)), q), V3((0.0, 0.28, -0.96)).lerp(V3((-s * 0.10, -0.20, 0.97)), q)) for s in (-1, 1)]
                X = sit(hands=H_, signs=("open", "open"), hint=(0.70, 0.35, -0.60), turn=G2 - 0.28, head=0.62 * v - 0.55 * v2, nod=0.02 + 0.14 * (v + v2), tilt=0.10 * q, face=dict(smile=0.10, lids=1.12 - blink(0.6), jaw=0.06, gaze=(0.35 * v - 0.35 * v2, -0.25 * (v + v2))))
            key(0, X @ V3((0, 0, 1.40)), 13, 0.60, 0.30, 1.1, 0.5, (1.0, 0.95, 0.90))
            hero, wide = X @ V3((0, -0.10, 1.42)), 1.7
        elif w in ("parcel", "fit"):
            top = z + 0.365
            q = ease(t, t0 - 0.5, t0 + 1.35) if w == "parcel" else 1.0
            zz = top + 1.45 * (1 - q)
            Xb = tr((BED[0] - 0.06, WY - 0.42, zz)) @ rot((G2 + 0.35) + 0.25 * (1 - q), 4, "Z") @ rot(0.05 * S(2.6 * t) * (1 - q), 4, "Y")
            if w == "parcel":
                b5.set(Xb, 0.0, True)
                g["pail"].set(Xb @ V3((0, 0, 0.415)), 0.0, 0.0, (BED[0] + 0.10, WY - 0.30, 0.6), False, False)
                X = sit(hands=LAP, signs=("open", "open"), hint=(0.75, 0.3, -0.5), turn=0.55 + 0.35 * (1 - q), nod=-0.42 + 0.60 * q, head=-0.10, face=dict(lids=1.10 - blink(1.9), jaw=0.10 * (1 - q), smile=0.15, gaze=(-0.1, 0.3 - 0.7 * q)))
                key(0, (sx, sy - 0.2, z + 0.9), 11, 0.7, 0.45, 1.2, 0.6, (1.0, 0.95, 0.90))
                hero, wide = (BED[0], WY - 0.1, z + 0.75), 2.4
            else:
                v = ease(t, t0 - 0.05, t0 + 0.45)
                b5.set(Xb, 0.55 + 0.45 * v, False)
                g["fluff"].matrix_world = Xb @ tr((0, 0, 0.325 + 0.012 * v)) @ rot(-0.6, 4, "Z")
                Mc = before(g["c3"], 0.447, -0.145, -0.058, -0.05 + 0.02 * S(1.1 * t), (0, 1), 0.828)     # near enough that no flap of the box reaches it
                F(0, cam + V3((0.35, -0.10, 0.35)), Mc.translation, 0.4, 2.6, PALE)
                F(1, cam + V3((-0.45, -0.3, 0.55)), Xb @ V3((0, 0, 0.35)), 0.4, 5.0, PALE)
                hero, wide = tuple(Mc.translation.lerp(Xb @ V3((0, 0, 0.42)), 0.4)), 2.2
    # ================================================================ far, far away
    elif w == "out":
        st.sky((0.62, 0.70, 0.80), (0.30, 0.42, 0.62), 1.0)
        st.amb.default_value = 1.0
        sun(2.4, (1.0, 0.88, 0.80), (0.75, 0.35, -0.42), 0.03)
        sc.view_settings.exposure = 0.06
        haze((0.60, 0.68, 0.78))
        wi = ease(t, T("duck1") - 0.55, T("duck1") + 0.25)
        li = ease(t, T("well2") + 0.55, T("well2") + 1.20)
        ro = ease(t, T("church2") + 0.05, T("church2") + 0.95)
        sto.set(True, t, wi, li, ro)
        q = 0.72 + 0.30 * math.exp(-((t - T("egg2") - 0.10) / 0.10) ** 2) + 0.18 * math.exp(-((t - T("egg2") - 0.38) / 0.12) ** 2)
        egg.set(sto.nest(), q, 1.0 - wi)
        d = _outward(T, t)[2]
        k = 1 - ease(t, T("church2") - 0.4, T("church2") + 0.2)
        F(0, (0.35, -0.5, SWZ + 2.0 + min(4.6, 0.8 * d)), (0, 0, SWZ), 0.5, (2.5 + 9.0 * min(6.0, d)) * k, PALE)
        F(1, (-0.75, 0.55, SWZ + 0.95), (0, 0, SWZ + 0.1), 0.4, 2.0 * k, ICE)
        a, b, _ = _outward(T, t)
        hero, wide = tuple(b), 1.4 + 3.0 * ease(t, T("duck1"), T("well2"))

    # ================================================================ this should fit
    elif w == "duck":
        welllight(0.62, 1.0, 0.62)
        rm.set(True, False, 1.45, 0.9)
        raft()
        q = ease(t, T("faster1") - 0.10, T("faster1") + 0.25)
        X = swim(-0.55 + 0.12 * S(0.8 * t), 0.0, 0.05 + 0.22 * q * (1 - ease(t, t1 - 0.35, t1)), gaze=(0.0, -0.45 * q), smile=0.12 - 0.2 * q, lids=1.05 - blink(0.5))
        key(0, (DU[0], DU[1], WZ + 0.45), 15, 0.60, 0.65, 1.3, 0.6, (1.0, 0.95, 0.90))
        hero, wide = X @ V3((0, -0.15, 1.30)), 2.0
    elif w == "eye":
        inside(0.55, 0.50)
        q = ease(t, t0 + 0.02, t0 + 0.42)
        p = ease(t, t0 + 0.18, t0 + 0.72)
        rm.set(True, False, 1.45, 0.4, away=max(1e-3, q))
        if p > 0.75:                                            # now there is nothing but the eye up there
            rm.root.matrix_world = M.FAR
        raft()
        bl = max(0.0, 1 - abs(t - T("somebody1") - 0.62) / 0.13)
        lr = 0.16 * (ease(t, T("worried1") - 0.05, T("worried1") + 0.10) - 2 * ease(t, T("worried1") + 0.45, T("worried1") + 0.62) + ease(t, T("somebody1") + 0.30, T("somebody1") + 0.45))
        g["eye"].set(True, (WX, WY + 0.05, 2.45 + 6.5 * (1 - p)), (lr, -0.05), (0.60 + 0.16 * ease(t, T("worried1") - 0.05, T("worried1") + 0.15)) * (1 - 0.95 * bl), 0.85)
        F(3, (WX - 0.8, WY - 0.8, -2.2), (WX, WY, 1.0), 0.8, 60, ICE)
        F(1, (WX - 0.5, WY - 0.5, WZ + 1.9), (WX + 0.3, WY + 0.6, WZ + 3.4), 0.5, 26, (1.0, 0.86, 0.72))
        F(2, (WX + 0.6, WY + 0.3, WZ + 0.35), (WX + 0.3, WY + 0.9, WZ + 2.2), 0.2, 5.0 * min(1.2, pulse(t)), (1.0, 0.24, 0.14))
        hero, wide = (WX, WY, 1.4), 5.0

    d = sc.camera.data.dof
    st.hero = V3(hero)
    d.focus_distance = focus(st, f)
    d.aperture_fstop = 2.2 * wide


def movers(st):
    import bpy
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    import duckwell as M
    import belfry as BF
    q = st.got
    mesh = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    tree = lambda e: mesh(M.fam(e))    # noqa: E731
    return dict(me=mesh(q["me"].objs()), duk=mesh(q["duk"].objs()), mom=mesh(BF.objs_(q["mom"])), egg=[q["egg"].o], b1=tree(q["b1"].root), b5=tree(q["b5"].root), pail=tree(q["pail"].root), timer=tree(q["timer"].root), bed=tree(q["bed"].root),
                card=tree(q["c0"]) + tree(q["c1"]) + tree(q["c2"]) + tree(q["c3"]) + tree(q["cm"]), eye=tree(q["eye"].root), ar=tree(q["ar"].h.root) + [q["ar"].o], arl=tree(q["arl"].h.root) + [q["arl"].o], pen=tree(q["pen"])), \
        ("fill", "sa_glint", "dw_big", "dw_hy", "dw_hy2", "dw_fb", "dw_land", "dw_lak", "dw_wat", "dw_cvr")

CAPS = [("0", "card1-0.25", 1640), ("keep1-0.05", "n2-0.15", 1640), ("church1-0.45", "v3-0.10", 1640), ("v4-0.12", "q1-0.20", 380), ("q2-0.15", "end", 1640)]
RIDE, STILL = [], [("o2-0.15", "p1-0.12")]
BLACK = []
PAIRS = [("me", "b1"), ("me", "bed"), ("me", "b5"), ("me", "card"), ("me", "egg"), ("duk", "egg"), ("duk", "bed"), ("ar", "card"), ("arl", "card"), ("ar", "timer"), ("mom", "pail"), ("pail", "bed")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.4, fadein=0.01, **k):
    """The thumb piano, bars 0..9 of 1.514 s (two beats of the heart each)."""
    return ("tune108", at, to, vol, dict(loop=False, start=0.02 + 1.51416 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.6, fadein=0.05, **k):
    """Somebody very large breathes, bars 0..3 of 3.8 s."""
    return ("low108", at, to, vol, dict(loop=False, start=0.02 + 3.8 * bar, fade=fade, fadein=fadein, **k))


AIR = lambda n, a, b, v, start=0.0, **k: (n, a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
_FAST = [q for q in BEATS if q < 4.0]
_LATE = [q for q in BEATS if q > 80]

_ALL = [
    # still beating
    AIR("well108", "0", "b1-0.10", 0.20), *[one("beat108", f"0+{q:.3f}", 1.1, 0.62, 0.0) for q in _FAST], tune("0", "b1-0.15", 0.22, 0),
    # on the doorstep
    AIR("winter108", "b1-0.10", "b2-0.12", 0.22), one("home_door", "door1-0.45", 1.5, 0.30, 0.0), one("open108", "egg1-1.00", 1.25, 0.52, 0.0), one("card108", "card1-0.30", 0.65, 0.46, 0.0), tune("b1-0.05", "v1-0.25", 0.17, 3, 0.5),
    low("v1-0.10", "b2-0.20", 0.30, 0, 0.5), one("card108", "only1+0.75", 0.6, 0.30, 0.0, rate=0.9),
    # a chick
    AIR("room108", "b2-0.12", "timer1+0.35", 0.18), tune("b2-0.05", "lamp1+0.10", 0.22, 4, 0.5), one("straw107", "chick1+0.10", 0.5, 0.0, 0.0),
    # the bigger, the slower
    AIR("mouse108", "mouse1-0.24", "eleph1-0.34", 0.42, fade=0.12, loop=False), one("eleph108", "eleph1-0.12", 1.98, 0.74, 0.0, fade=0.05), one("eleph108", "eleph1+1.88", 2.4, 0.66, 0.0), low("bigger1-0.30", "mouse1-0.40", 0.13, 1, 0.5, fadein=0.5),
    # one minute
    AIR("room108", "timer1+0.35", "0+33.13", 0.10, 4.0), one("start108", "timer1+0.42", 0.65, 0.50, 0.07), ("count108", "minute1+0.45", "0+33.12", 0.30, dict(loop=False, start=0.79, fade=0.02, fadein=0.02)),
    one("huge108", "0+33.17", 4.2, 1.05, 0.02), one("done108", "0+33.55", 0.85, 0.20, 0.02),
    # thank you, but
    AIR("room108", "n1-0.15", "keep1-0.05", 0.16, 6.0), AIR("pen108", "wrote1-0.10", "keep1-0.15", 0.30, loop=False), AIR("winter108", "keep1-0.05", "lake1-0.15", 0.24, 5.0), one("step108", "n2-0.30", 3.6, 0.58, 0.30, fade=0.8),
    # a lake
    AIR("lake108", "lake1-0.15", "n3-0.15", 0.30, 0.5), tune("lake1-0.10", "v2-0.10", 0.20, 5, 0.3), low("v2-0.10", "n3-0.20", 0.30, 1, 0.4),
    # a church
    AIR("room108", "n3-0.15", "church1-0.45", 0.14, 2.0), one("wool_coat", "church1-0.95", 0.9, 0.30, 0.0), AIR("nave108", "church1-0.45", "n4-0.15", 0.34, 0.5), one("church_bell", "church1-0.40", 2.6, 0.22, 0.3, fade=1.2), low("v3-0.10", "n4-0.25", 0.30, 2, 0.4),
    # a well
    AIR("room108", "n4-0.15", "floor1+0.10", 0.16, 1.0), one("floor108", "gone1-0.55", 3.3, 0.66, 0.34, fade=0.5), AIR("well108", "floor1+0.10", "o2-0.15", 0.26, 1.5), tune("well1-0.40", "mom1-0.20", 0.19, 2, 0.3), one("pail108", "bucket1-0.06", 2.3, 0.44, 1.50),
    # the giant with no heart in his chest
    low("old1-0.20", "chest1-1.10", 0.22, 3, 0.4), tune("chest1-1.30", "o2-0.25", 0.18, 6, 0.4),
    # egg, duck, well, church, island, lake
    AIR("well108", "o2-0.15", "church2-0.25", 0.22, 6.0, fade=0.4), AIR("nave108", "church2-0.35", "island1-0.10", 0.24, 4.0, fade=0.5, fadein=0.3), AIR("far108", "island1-0.60", "p1-0.12", 0.34, 0.5, fade=0.1, fadein=0.6),
    *[one("layer108", f"{q}-0.04", 2.3 / k, 0.42, 0.42 / k, rate=k) for q, k in (("egg2", 1.0), ("duck1", 1.1225), ("well2", 1.2599), ("church2", 1.3348), ("island1", 1.4983), ("lake2", 1.6818))],
    one("step108", "far1+0.55", 3.2, 0.22, 0.30, lp=420, fade=0.9), one("step108", "far1+1.75", 1.7, 0.26, 0.30, lp=420, fade=0.4),
    # where is the duck?
    AIR("well108", "p1-0.12", "q1-0.20", 0.26, 3.0), tune("p1-0.05", "duck2-0.10", 0.20, 0, 0.15), one("pail108", "p2+0.15", 1.35, 0.36, 0.05, fade=0.3), low("v4-0.12", "q1-0.40", 0.28, 0, 0.4), one("squeak108", "fit1+0.52", 0.75, 0.50, 0.03),
    # somebody finds out
    AIR("well108", "q1-0.20", "end", 0.20, 7.0), AIR("swim108", "q1-0.20", "q1+1.55", 0.40), *[one("beat108", f"0+{q:.3f}", 1.1, 0.60, 0.0) for q in _LATE if q < 90.4],
    one("eye108", "q1+1.57", 1.85, 0.62, 0.0, fade=0.12), one("lid108", "somebody1+0.62", 0.65, 0.56, 0.18),
    tune("end-3.028", "end", 0.22, 8, 0.05), AIR("swim108", "q2-0.15", "end", 0.18, 1.0),
]
MIX = [q for q in _ALL if q[3] > 0]
SOUND = dict(drone=[("0", 0.0), ("v1", 0.06), ("b2", 0.0), ("k1", 0.04), ("minute1+0.4", 0.10), ("33.12", 0.0), ("n1", 0.0), ("n2-0.4", 0.07), ("lake1", 0.0), ("v2", 0.06), ("n3", 0.0), ("v3", 0.06), ("n4", 0.0), ("old1", 0.06), ("o2", 0.05), ("p1", 0.0), ("v4", 0.06), ("q1", 0.0), ("q1+1.55", 0.12), ("q2-0.1", 0.03)],
             booms=[("33.17", 0.34), ("lake1-0.1", 0.16), ("church1-0.40", 0.24), ("gone1-0.5", 0.18), ("far1+0.6", 0.14), ("q1+1.95", 0.26)], heart=[], sting=[])
EP = dict(
    slug="onlyone", look="hjerte", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[], still=STILL,
    gap=0.55,
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="I got a real heart for Valentine's Day. ... It's still beating.", pre=0.35, post=0.50, marks={"got1": "got", "heart1": "heart", "still1": "still", "beat1": "beating"}),
        dict(id="b1", text="It was on our doorstep. A box, with an egg in it. And a card.", post=0.35, marks={"door1": "doorstep", "box1": "box", "egg1": "egg", "card1": "card"}),
        dict(id="v1", voice="giant108", text="Please keep it safe. It is my only one.", post=0.50, marks={"please1": "Please", "only1": "only"}),
        dict(id="b2", text="I thought it was going to be a chick. So I put it under my lamp, and I listened.", post=0.45, marks={"chick1": "chick", "lamp1": "lamp", "listen1": "listened"}),
        dict(id="k1", text="And here's the thing. The bigger the animal, the slower the heart. ... A mouse: about six hundred beats a minute. An elephant: about thirty.", post=0.45, marks={"bigger1": "bigger", "slower1": "slower", "mouse1": "mouse:", "eleph1": "elephant:"}),
        dict(id="k2", text="So I set a timer. One minute.", post=0.20, marks={"timer1": "timer", "minute1": "minute"}),
        dict(id="wait", hold=3.6),
        dict(id="k3", text="One.", gain=2.5, post=0.70, marks={"one1": "One"}),
        dict(id="n1", text="So I wrote back. Thank you, but I can't keep this.", post=0.45, marks={"wrote1": "wrote", "thank1": "Thank", "keep1": "keep"}),
        dict(id="n2", text="The next morning, there was a lake around our house.", post=0.35, marks={"next1": "next", "lake1": "lake"}),
        dict(id="v2", voice="giant108", text="It is safer now.", post=0.40, marks={"safer1": "safer"}),
        dict(id="n3", text="The morning after that, there was a church around our house.", post=0.35, marks={"after1": "after", "church1": "church"}),
        dict(id="v3", voice="giant108", text="Now nobody will look.", post=0.40, marks={"look1": "look"}),
        dict(id="n4", text="And then the floor in my room was gone. ... I live in a well now. Mom sends my lunch down in a bucket.", post=0.50, marks={"floor1": "floor", "gone1": "gone", "well1": "well", "mom1": "Mom", "bucket1": "bucket"}),
        dict(id="o1", text="There's an old story about a giant. Nobody could beat him, because he didn't keep his heart in his chest.", post=0.30, marks={"old1": "old", "giant1": "giant", "chest1": "chest"}),
        dict(id="o2", gap=0.42, text="He kept it in an egg. The egg in a duck. The duck in a well. The well in a church. The church on an island. And the island in a lake. ... Far, far away.", post=0.55,
             marks={"kept1": "kept", "egg2": "egg", "duck1": "duck", "well2": "well", "church2": "church", "island1": "island", "lake2": "lake", "far1": "Far"}),
        dict(id="p1", text="And I know what you're thinking. ... Where's the duck?", post=0.55, marks={"know1": "know", "where1": "Where's", "duck2": "duck"}),
        dict(id="p2", text="There was another box this morning.", post=0.40, marks={"another1": "another", "box2": "box"}),
        dict(id="v4", voice="giant108", text="This should fit.", post=0.80, marks={"fit1": "fit"}),
        dict(id="q1", text="It's beating faster now. I think he's worried that somebody finds out.", post=0.40, marks={"faster1": "faster", "worried1": "worried", "somebody1": "somebody"}),
        dict(id="q2", text="So please. Don't tell anyone that", post=0.02, marks={"please2": "please", "dont1": "Don't", "that1": "that"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
