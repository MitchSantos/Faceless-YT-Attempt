"""Nightmare Minutes EP42: My Wife Never Takes Off Her Ribbon. A told story, no gore.
Folklore (docs/horror/SLATE.md, story 42): the woman with the band round her neck, best known through Washington Irving's "The Adventure of the German Student"
(Tales of a Traveller, 1824) and told at sleepovers ever since. Everybody knows what is under the ribbon. The husband, and whose ribbon it is, are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

SX, QX, EZ = 20.0, 60.0, 1.58                                   # as in ruban.py: the bed, the square; my eyes above the floor
NP, NT, ME = (-0.35, 3.0), (-0.75, 2.75), (-0.73, 2.04)         # where she stands by day, by candle, and where I stand


def look(p, q, ln, *cut, roll=0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def path(t, *keys):
    """keys: (time, value or tuple), eased between."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t < b:
            u = ease(t, a, b)
            return tuple(p + (q - p) * u for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * u
    return keys[-1][1]


SHOTS = (("0", "a2-0.20", "hook"), ("a2-0.20", "slp-0.12", "wed"), ("slp-0.12", "forty-0.12", "sleep"), ("forty-0.12", "a3-0.25", "years"), ("a3-0.25", "b1-0.30", "ask"), ("b1-0.30", "b2-0.20", "room"), ("b2-0.20", "b3-0.20", "wall"),
         ("b3-0.20", "coll-0.12", "cut"), ("coll-0.12", "b4-0.20", "collar"), ("b4-0.20", "c1-0.35", "laugh"), ("c1-0.35", "eyes-0.02", "rain"), ("eyes-0.02", "d1-0.35", "over"), ("d1-0.35", "d2-0.25", "night"), ("d2-0.25", "d3-0.15", "untie"),
         ("d3-0.15", "d4-0.20", "bare"), ("d4-0.20", "v3_e+0.20", "turn"), ("v3_e+0.20", "tip-0.15", "glass"), ("tip-0.15", "v5-0.25", "tip"), ("v5-0.25", "v5_e+0.25", "tie"), ("v5_e+0.25", "end", "last"))
DAY = ("hook", "wed", "years", "ask", "room", "wall", "cut", "collar", "laugh", "last")
EVE = ("night", "untie", "bare", "turn", "glass", "tip", "tie")
SNOW, CANDLE, MOON, SOFT = (0.86, 0.93, 1.0), (1.0, 0.66, 0.36), (0.55, 0.70, 1.0), (1.0, 0.93, 0.85)
GREEN0 = 0.150


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)), (SHOTS[-1][2], T(SHOTS[-1][0]), T("end")))


def build(st):
    import bpy
    import birch as BI
    import nstage
    import ruban as A
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 400
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = A.mats()
    st.flat, st.bed, st.sq = A.Flat(m), A.Bed(m), A.Square(m)
    st.y, st.o = A.Lady("yw", m), A.Lady("ow", m, True, "night")
    st.him, st.mir, st.cuts, st.locks = A.Him(m), A.Mirror(m), A.Shears(m), A.Locks(m)
    st.hand = {k: A.myhand("me" + k, m, s) for k, s in (("l", -1), ("r", 1))}
    st.strip = [A.Strip(f"u_str{k}", 90, m["rib"]) for k in range(3)]
    st.flap = [A.Strip(f"u_str_f{k}", 60, m["linen"]) for k in range(2)]
    st.breath = A.E.Puffs("u_br", 4, True)
    st.says = BI.words(EP["slug"], ("v1", "v2", "v3", "v4", "v5"))
    st.area = [A.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def hold(h, at, F, n, gap, k=1.0, rest=(0.62, 0.74, 0.84)):
    """Finger and thumb of a hand (scaled by k) on something small. Returns the matrix of its wrist."""
    import bengal as B
    import gloam as Z
    from mathutils import Vector as V3
    Z.pinch(h, at, F, n, gap, rest)
    key = (h.name if hasattr(h, "name") else id(h), round(gap, 4))
    R = B.grip(V3((0, 0, 0)), V3(F), V3(n))
    return B.grip(V3(at) - R.to_3x3() @ Z._PIN[key][3] * k, V3(F), V3(n))


def animate(st, f):
    import bengal as B
    import birch as BI
    import numpy as np
    import rider as R
    import ruban as A
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    M4 = f["cam"]
    cam, CM = M4.translation, M4.to_3x3()
    day, eve = w in DAY, w in EVE
    BI.mist((0, 0, 0))
    st.sky((0.20, 0.21, 0.22) if day else (0.030, 0.032, 0.045), (0.15, 0.16, 0.17) if day else (0.018, 0.020, 0.030), 0.55 if day else 0.5)
    st.sun.data.energy = 0.0
    st.sc.view_settings.exposure = 0.45
    st.cam_o.data.dof.aperture_fstop = 5.6
    for a in st.area:
        a.data.energy = 0.0
    # ---- places
    st.flat.set(day or eve, (0.0, 0.0) if day else (0.0, 3.2), t, 0.95 if day else 0.035, SNOW if day else MOON, st.m)
    st.bed.set(w == "sleep"), st.sq.set(False)
    st.y.hide(), st.o.hide(), st.him.set(A.FAR), st.mir.set(), st.cuts.set(), st.locks.set()
    for q in st.strip + st.flap:
        q.set()
    for k in range(4):
        st.breath.set(k, (0, 0, -300), tuple(cam), 0.05, 0.0, (0.5, 0.5, 0.5), 0.0)
    for h in st.hand.values():
        h.place()
    R.tint(st.m["brown"], (0.090, 0.045, 0.022), 0.5)
    if day:
        fill(st, 0, (-2.02, 2.35, 1.70), (0.6, 2.75, 1.25), 1.15, 30, SNOW), fill(st, 3, (0.7, -1.6, 2.7), (0.2, 4.6, 1.2), 1.6, 42, SNOW)
    if eve:
        fill(st, 0, (-1.55, 2.10, 1.42), (-0.7, 2.75, 1.42), 0.25, 9.0, CANDLE), fill(st, 1, (0.9, 1.2, 2.0), (-0.75, 2.75, 1.35), 0.7, 5.0, MOON)
    blink = 1 - max(0.0, 1 - abs((t % 3.7) - 1.9) / 0.09)
    br = 0.004 * S(1.6 * t)                                     # she breathes
    talk = BI.talk(st.says, t)
    at = lambda p, a=0.0: tr((p[0], p[1], br)) @ rot(a, 4, "Z")    # noqa: E731
    L = lambda x, y, z: M4 @ V3((x, y, z))                      # a point before my eyes: right, up, back  # noqa: E731
    D3 = lambda x, y, z: CM @ V3((x, y, z))    # noqa: E731
    # ---- shot by shot
    if w in ("hook", "years", "last"):
        who, M = st.y, at(NP, PI)
        k = 0.0
        if w == "years":
            k = min(1.0, max(0.0, (t - t0) / (t1 - t0 - 0.35)))
            c = [a + (b - a) * ease(k, 0.05, 0.72) for a, b in zip((0.090, 0.045, 0.022), (0.600, 0.590, 0.570))]
            R.tint(st.m["brown"], tuple(c), 0.6)
            yr = 2 * PI * k * 5
            fill(st, 0, (-2.02, 2.35 + 0.35 * S(yr), 1.70 + 0.35 * C(yr)), (0.6, 2.75, 1.25), 1.15, 26 + 16 * (0.5 - 0.5 * C(yr)), tuple(a + (b - a) * (0.5 - 0.5 * C(yr)) for a, b in zip(SNOW, (1.0, 0.86, 0.62))))
            if k > 0.74:
                who = st.o
        if w == "last":
            who = st.o
        who.dressed("black")
        yaw = 0.42 * ease(t, T("rib-0.30"), T("rib+0.55")) if w == "hook" else 0.10 * S(yr) if w == "years" else 0.0
        kw = dict(yaw=yaw, nod=0.02 + 0.04 * S(0.9 * t) * (w == "hook"), gaze=(12 if w == "hook" else 0, 0), lids=blink)
        if w == "last":                                         # she ties her own
            u = 0.75 * (1 - ease(t, t0 + 0.05, t0 + 0.95))
            g = ease(t, t0 + 1.00, t0 + 1.75)
            kw["nod"] = 0.16 * (1 - g) + 0.02
            wr = []
            for i, s in enumerate((-1, 1)):
                p = V3((s * (0.030 + 0.030 * (1 - u / 0.75)) * (1 - g) + s * 0.24 * g, 0.105 + 0.02 * g, -0.195 - 0.60 * g))
                q = who.world(M, p)
                R3 = M.to_3x3()
                wr.append(hold(who.g.hands[i], q, R3 @ V3((-s * 0.80, 0.10, 0.45 - 0.9 * g)), R3 @ V3((-s * 0.35, -0.85, -0.35)), 0.0050))
            who.pose(M, tuple(wr), (0.95, 0.10, -0.30 - 0.30 * g), **kw)
            who.rib.tied(u, None, t)
        else:
            who.pose(M, **kw)
            who.rib.tied(0.0, None, t)
        fill(st, 1, (0.9, 1.6, 1.9), (NP[0], NP[1], 1.40), 0.8, 5.0, SOFT)
    if w == "wed":
        st.y.dressed("ivory", True)
        g = ease(t, t0 + 0.2, t0 + 1.2)
        st.y.pose(at((-0.62, 3.55), 0.08), yaw=-0.14 + 0.20 * g, nod=0.10 - 0.06 * g, tilt=0.05 * g, gaze=(-4 * g, 2), lids=blink * 0.95, smile=0.35 + 0.50 * g)
        st.y.rib.tied(0.0, None, t)
        fill(st, 1, (-0.2, 1.9, 1.9), (-0.6, 3.5, 1.45), 0.7, 7.0, SOFT)
    if w == "sleep":
        st.y.dressed("ivory")
        st.y.pose(tr((SX, 0.0, 0.205 + 0.003 * S(1.2 * t))) @ rot(-PI / 2, 4, "X"), yaw=0.28, nod=0.10, tilt=0.04, lids=0.0, smile=0.12)
        st.y.rib.tied(0.0, None, 0.0, 0.8)
        fill(st, 0, (SX - 1.5, 1.9, 1.5), (SX, 1.5, 0.2), 0.7, 26, MOON), fill(st, 1, (SX + 1.2, 0.4, 1.4), (SX, 1.4, 0.2), 0.8, 5, SOFT)
    if w == "ask":
        st.y.dressed("black")
        a, b = T("asked+0.25"), T("v1-0.10")
        g, h = ease(t, a, a + 0.9), ease(t, b - 0.5, b + 0.35)
        M = at((-1.05, 2.72), 0.62 - 0.12 * h)
        p = path(t, (a, V3((-0.10, -0.12, -0.55)).to_tuple()), (a + 0.95, (-0.022, -0.066, -0.170)))
        R3 = M.to_3x3()
        H0 = B.grip(st.y.world(M, p) - R3 @ V3((0.70, 0.16, 0.70)) * 0.155 + R3 @ V3((0, -0.012, 0)), R3 @ V3((0.70, 0.16, 0.70)), R3 @ V3((0.12, 0.98, -0.12)))
        st.y.g.hands[0].set((0.20, 0.16, 0.20, 0.30), 0.25)
        st.y.pose(M, (H0 if g > 0 else None, None), (0.55, 0.25, -0.95), yaw=-0.62 + 0.40 * g + 0.02 * h, nod=0.14 - 0.10 * h, tilt=0.03, gaze=(-10 * (1 - h), -4 * (1 - h)), lids=blink * (0.70 + 0.22 * h), jaw=0.62 * talk, smile=0.10 + 0.25 * ease(t, T("v1_e"), T("v1_e+0.5")))
        st.y.rib.tied(0.0, None, t)
        fill(st, 1, (0.1, 1.5, 1.9), (-1.05, 2.7, 1.5), 0.7, 4.0, SOFT)
    if w == "room":
        st.y.dressed("black")
        st.y.pose(at((-1.42, 2.95), -PI / 2 - 0.35), yaw=0.10, nod=0.05, lids=blink)
        st.y.rib.tied(0.0, None, t)
        fill(st, 1, (1.6, -1.0, 2.5), (0.4, 4.0, 1.2), 1.4, 12.0, SNOW)
    if w == "wall":
        fill(st, 1, (0.4, 1.6, 2.3), (1.35, 4.5, 1.5), 0.9, 12.0, SNOW)
    if w in ("cut", "collar", "laugh"):
        st.o.dressed("black") if w != "cut" else st.o.dressed("grey")
        hands, hint, kw = (None, None), (0.55, 0.45, -0.60), {}
        M = at((0.0, 2.14), 0.0)
        R3 = M.to_3x3()
        if w == "cut":
            sn = 0.5 + 0.5 * S(2 * PI * 1.15 * (t - t0) - 0.6)
            sn = sn ** 1.5
            P = tr(L(0.012 + 0.012 * S(1.3 * t), 0.083, -0.265)) @ M4.to_quaternion().to_matrix().to_4x4() @ rot(PI / 2 - 0.12, 4, "Z") @ rot(0.25, 4, "Y")
            st.cuts.set(P, 0.07 + 0.20 * sn)
            q = P @ V3((0, -0.074, 0))
            wr = hold(st.o.g.hands[1], q, D3(-0.72, 0.55, 0.42), D3(-0.30, -0.45, 0.85), 0.030, 1.0, (0.55, 0.62, 0.70))
            c = L(-0.058, 0.105, -0.245)
            wl = hold(st.o.g.hands[0], c, D3(0.60, 0.62, 0.50), D3(0.55, -0.40, 0.73), 0.0060, 1.0, (0.50, 0.60, 0.72))
            hands, hint = (wl, wr), (0.95, 0.25, -0.20)
            st.locks.set(M4, t)
            kw = dict(yaw=0.05 * S(0.8 * t), nod=0.03, tilt=0.09 + 0.03 * S(0.9 * t), gaze=(2 * S(1.1 * t), 7), lids=0.92 * blink, smile=0.10)
        if w == "collar":
            tug = max(0.0, 1 - abs(t - T("top+0.25")) / 0.22)
            up = ease(t, t0, T("top+0.1"))
            wr = []
            for i, s in enumerate((-1, 1)):
                q = L(s * (0.040 - 0.019 * up + 0.012 * tug) + 0.006 * S(5.1 * t + s) * (1 - tug), -0.128 + 0.030 * up + 0.010 * tug + 0.004 * S(6.3 * t + 2 * s), -0.235)
                b = L(s * (0.042 - 0.022 * up), -0.235, -0.060)               # the two sides of my collar
                u = np.linspace(0, 1, 60)[:, None]
                P = np.array(q + D3(s * 0.010, 0.004, 0.004)) * (1 - u) + np.array(b) * u + np.array(D3(0, 0.010, 0)) * 4 * u * (1 - u)
                W_ = np.array(D3(1, 0, 0)) * (1 - 0.3 * u) + np.array(D3(0, 0.25 * s, -0.10 * s)) * u
                st.flap[(s + 1) // 2].set(*A.rails(P, W_, 0.040))
                wr.append(hold(st.o.g.hands[i], q, D3(-s * 0.55, 0.62, 0.56), D3(-s * 0.70, -0.55, 0.40), 0.0070))
            hands, hint = tuple(wr), (0.80, 0.30, -0.60)
            z = ease(t, T("top+0.35"), T("top+0.95"))
            kw = dict(yaw=0.0, nod=0.17 - 0.13 * z, tilt=-0.03, gaze=(0, -8 * (1 - z)), lids=blink * (0.74 + 0.18 * z), smile=0.15 + 0.35 * z)
        if w == "laugh":
            a = T("holds-0.12")
            g = ease(t, a, a + 0.42)
            z = ease(t, T("laugh-0.4"), T("laugh+0.3"))
            wr = []
            for i, s in enumerate((-1, 1)):
                q = L(s * (0.074 + 0.10 * (1 - g)), -0.168 - 0.28 * (1 - g), -0.305 - 0.04 * (1 - g))
                st.o.g.hands[i].set((0.12, 0.10, 0.10, 0.14), 0.15)
                wr.append(B.grip(q, D3(s * 0.08, 0.76, 0.64), D3(-s * 0.96, 0.05, 0.05)))
            if g > 0:
                hands, hint = tuple(wr), (0.95, 0.20, -0.50)
            m_ = 1 - ease(t, a + 0.1, a + 0.6)                  # she laughs too, until it is too much
            kw = dict(yaw=0.03 * S(2.1 * t), nod=0.02 + 0.03 * S(9 * t) * z * m_, tilt=0.05 * z, gaze=(0, 0), lids=blink * (0.90 - 0.22 * z * m_ + 0.08 * (1 - m_)), jaw=0.55 * z * m_, smile=0.35 + 0.65 * z * m_ - 0.15 * (1 - m_))
        st.o.pose(M, hands, hint, **kw)
        st.o.rib.tied(0.0, None, t)
        fill(st, 1, (0.55, 1.15, 1.95), (0.0, 2.1, 1.5), 0.6, 5.5, SOFT)
    if w in ("rain", "over"):
        st.sky((0.300, 0.325, 0.360), (0.175, 0.195, 0.230), 1.0), BI.mist((0.030, 0.034, 0.040))
        st.sc.view_settings.exposure = 0.15
        st.sq.set(True, tuple(cam), t, True, (QX, 0.0, 0.62) if w == "over" else None)
        if w == "over":
            st.y.dressed("grey")
            g = ease(t, T("there+0.1"), T("there+1.0"))
            h = ease(t, T("inh-1.2"), T("inh-0.2"))
            pant = S(2 * PI * 1.25 * t) * (1 - 0.4 * h)
            M = tr((QX + 0.01, 1.42, 0.735 + 0.008 * pant)) @ rot(math.radians(79), 4, "X")
            zz, wr, ps = 0.50, [], []
            for i, s in enumerate((-1, 1)):                     # local side -1 is on the picture's left
                q = V3((QX + s * (0.072 + 0.008 * pant), 0.075 - 0.03 * h, zz + 0.010 * S(2.2 * t + s)))
                ps.append(q)
                wr.append(hold(st.y.g.hands[i], q, V3((-s * 0.45, -0.72, -0.52)), V3((-s * 0.55, 0.62, -0.55)), 0.0050))
            st.y.pose(M, tuple(wr), (0.85, 0.30, -0.55), yaw=0.0, nod=-0.04 - 0.05 * g, tilt=0.06 * S(0.8 * t), gaze=(0, -3), lids=blink, jaw=0.20 + 0.14 * pant, smile=0.10 + 0.45 * h)
            u = np.linspace(0, 1, 90)
            a, b = (np.array(q) for q in ps)
            P = a * (1 - u)[:, None] + b * u[:, None] + np.stack([0 * u, 0.020 * np.sin(PI * u), -0.050 * np.sin(PI * u)], 1)
            W_ = np.stack([0.25 * np.sin(5 * u), 1.0 + 0 * u, 0.55 * np.cos(4 * u + 0.5)], 1)
            st.strip[0].set(*A.rails(P, W_))
            for k, (q, s) in enumerate(zip(ps, (-1, 1))):       # and both ends hang down
                v = np.linspace(0, 1, 40)
                P = np.array(q) + np.stack([s * (0.010 * v + 0.012 * np.sin(4 * v + 1.5 * t)), 0.030 * v, -0.17 * v], 1)
                st.strip[1 + k].set(*A.rails(P, np.stack([np.cos(2.5 * v), np.sin(2.5 * v), 0 * v], 1)))
            fill(st, 0, (QX - 0.9, 0.55, 0.70), (QX, -0.1, 0.95), 0.6, 3.6, SNOW), fill(st, 1, (QX + 0.9, -0.9, 1.3), (QX, 0.0, 0.95), 0.6, 8.0, SNOW)
            for k in range(3):                                  # her breath
                v = (t * 1.25 + k / 3 + 0.25) % 1.0
                p = st.y.world(M, (0.0, -0.105 - 0.10 * v, -0.070 - 0.03 * v))
                st.breath.set(k, tuple(p), tuple(cam), 0.018 + 0.05 * v, float(0.10 * S(PI * v)), (0.75, 0.80, 0.86), t + k)
    if eve:
        st.o.dressed("night")
    if w == "night":
        g = ease(t, T("v2-0.35"), T("v2+0.35"))
        h = ease(t, T("unt-0.35"), T("unt+0.25"))
        st.o.pose(at(NT, PI + 0.10), yaw=(0.75 * g) * (1 - h), nod=0.05 + 0.12 * h, tilt=-0.04 * g, gaze=(16 * g * (1 - h), 0), lids=blink * 0.9, jaw=0.62 * talk, smile=0.25 * g)
        st.o.rib.tied(0.0, None, t)
    if w in ("untie", "bare", "turn"):
        M = at(NT, PI)
        X = M @ tr(A.HC)
        a = T("pull-0.15")
        dip = 0.0
        if w == "untie":
            dip = 0.42 * ease(t, a + 1.35, a + 1.62)
            st.o.pose(M, nod=0.15 + dip, lids=0.5)
            shake = (1 - ease(t, a - 0.2, a)) * 0.0028
            q = path(t, (t0, (-0.40, 2.30, 1.10)), (t0 + 0.75, (-0.710, 2.590, 1.275)), (a, (-0.700, 2.575, 1.268)), (a + 0.60, (-0.610, 2.470, 1.225)), (a + 1.75, (-0.40, 2.24, 1.10)))
            q = V3(q) + V3((shake * S(31 * t), 0, shake * S(37 * t + 1)))
            gr = t > t0 + 0.75
            to = X.inverted() @ q
            u = ease(t, a, a + 0.62)
            if not gr:
                st.o.rib.tied(0.0, None, t)
            elif u < 0.999:
                st.o.rib.tied(u, tuple(to), t)
            else:
                st.o.rib.slip(0.46 * ease(t, a + 0.55, a + 2.15) ** 1.2, tuple(to), t)
            h = st.hand["r"]
            h.place(hold(h, q, V3((-0.50, 0.80, 0.34)), V3((-0.72, -0.62, 0.30)), 0.0045))
        if w == "bare":
            st.o.pose(M, nod=0.57 - 0.42 * ease(t, t0 + 0.5, t0 + 2.0), lids=0.5)
            st.o.rib.none()
        if w == "turn":
            a = T("d4+0.25")
            g = ease(t, a, a + 1.25)
            hd = ease(t, a - 0.15, a + 0.85)
            M = at((NT[0], NT[1] - 0.06 * g), PI + (PI * g))
            st.o.pose(M, yaw=0.55 * hd * (1 - g) * 1.4, nod=0.10 * (1 - g) + 0.02, tilt=0.04 * g, gaze=(14 * hd * (1 - g), 0), lids=blink * 0.92, jaw=0.62 * talk, smile=0.30 * hd + 0.15 * ease(t, T("v3_e-0.3"), T("v3_e")))
            st.o.rib.none()
    if w == "glass":
        g = ease(t, t0 - 0.10, t0 + 0.55)
        M = at((NT[0], NT[1] - 0.06), 0.0)
        F = Matrix((tuple(D3(1, 0, 0)), tuple(D3(0, 0, -1)), tuple(D3(0, 1, 0)))).transposed().to_4x4()
        P = tr(L(0.0 + 0.05 * (1 - g), -0.012 - 0.32 * (1 - g), -0.325)) @ F @ rot(0.118, 4, "X") @ rot(0.02 * S(1.1 * t), 4, "Y")
        st.mir.set(P)
        q = P @ V3((0, 0, -0.205))
        R3 = P.to_3x3()
        h = st.o.g.hands[1]
        h.set((0.72, 0.74, 0.76, 0.80), 0.70)
        wr = B.grip(q - R3 @ V3((-0.90, 0.0, 0.42)).normalized() * 0.075 + R3 @ V3((0, 0.030, 0)), R3 @ V3((-0.90, 0.0, 0.42)), R3 @ V3((0.0, -1.0, 0.0)))
        c = ease(t, T("d5-0.62"), T("d5-0.12"))
        st.o.pose(M, (None, wr), (0.75, 0.35, -0.70), yaw=0.0, nod=0.02, tilt=0.05, lids=blink * 0.92, smile=0.35)
        st.o.rib.none()
        # I stand where the camera is; only the glass can see me
        fw = D3(0, 0, -1)
        Y = tr(cam) @ rot(math.atan2(-fw.x, fw.y) + PI, 4, "Z") @ tr((0, 0.085, -0.004))
        wd = ease(t, T("d5-0.05"), T("d5+0.25"))
        st.him.set(Y, c, nod=0.02, lids=blink * (0.78 + 0.22 * wd), gaze=(0, -10 * c), jaw=0.18 * wd)
        hy = st.hand["r"]
        hy.set((0.16, 0.20, 0.74, 0.80), 0.50)
        q = Y @ V3((-0.014, -0.070, -0.150 - 0.046 * c)) + V3((0, 0, -0.30 * (1 - ease(t, T("d5-1.05"), T("d5-0.62")))))
        RY = Y.to_3x3()
        hy.place(B.grip(q - RY @ V3((0.24, 0.42, 0.88)).normalized() * 0.168, RY @ V3((0.24, 0.42, 0.88)), RY @ V3((0.0, 0.90, -0.43))))
        for o in A.fam(hy.root):
            if o.type != "EMPTY":
                o.visible_camera = False
        fill(st, 2, tuple(L(-0.55, 0.10, -0.75)), tuple(cam + V3((0, 0, -0.10))), 0.3, 4.2, CANDLE), fill(st, 3, tuple(L(0.6, 0.35, -0.7)), tuple(cam + V3((0, 0, -0.10))), 0.4, 1.6, SOFT)
    else:
        for o in A.fam(st.hand["r"].root):
            if o.type != "EMPTY":
                o.visible_camera = True
    if w in ("tip", "tie"):
        M = at((NT[0], NT[1] - 0.06), 0.0)
        a = T("tip")
        hands, hint = (None, None), (0.55, 0.45, -0.60)
        # where my face is, upright, whatever the camera does
        N = f["cam"]
        if w == "tip":
            al = ease(t, a + 0.75, a + 1.05)
            c = ease(t, a + 1.30, a + 1.88)                     # she catches it
            wr = []
            for i, s in enumerate((-1, 1)):
                q0 = V3((NT[0] + s * 0.24, NT[1] - 0.30, 1.05))
                q1 = N @ V3((s * 0.076, -0.160, -0.300))
                st.o.g.hands[i].set((0.12, 0.10, 0.10, 0.14), 0.15)
                q = q0 + (q1 - q0) * c
                wr.append(B.grip(q, (D3(s * 0.08, 0.76, 0.64) * c + V3((0, -0.8, 0.3)) * (1 - c)), (D3(-s * 0.96, 0.05, 0.05) * c + V3((-s, 0, 0.0)) * (1 - c))))
            if c > 0:
                hands, hint = tuple(wr), (0.95, 0.20, -0.50)
            ok = ease(t, T("v4-0.15"), T("v4+0.10"))
            st.o.pose(M, hands, hint, yaw=0.0, nod=0.04 + 0.10 * c * (1 - ease(t, T("v4_e+0.2"), T("v5-0.4"))), tilt=0.0, gaze=(0, -6 * c * (1 - ease(t, T("v4_e+0.2"), T("v5-0.4")))), lids=0.90 + 0.12 * al * (1 - ok), jaw=max(0.62 * talk, 0.42 * al * (1 - ok)), smile=0.35 * (1 - al) + 0.55 * ok)
            g = ease(t, t0 - 0.25, t0 + 0.30)
            pl = ease(t, a + 0.28, a + 0.75)
            if t < a + 1.62:                                    # the end of mine, in my own fingers
                q = N @ V3((0.030 + 0.085 * pl, -0.075 - 0.10 * (1 - g) - 0.01 * pl, -0.270 - 0.03 * pl))
                h = st.hand["r"]
                h.place(hold(h, q, D3(-0.42, 0.80, -0.42), D3(-0.80, -0.35, 0.10), 0.0045))
                b = N @ V3((0.0, -0.215, -0.030))
                u = np.linspace(0, 1, 90)[:, None]
                P = np.array(q) * (1 - u) + np.array(b) * u + np.array((0, 0, -1.0)) * (0.050 * (1 - pl) + 0.004) * 4 * u * (1 - u)
                e = np.array(D3(1, 0, 0))
                st.strip[0].set(*A.rails(P, e + np.array(D3(0, 0.25, 0))))
                v = np.linspace(0, 1, 40)
                P = np.array(q) + np.stack([0.010 * np.sin(5 * v + 2 * t), 0.012 * v, -0.085 * v], 1)
                st.strip[1].set(*A.rails(P, np.stack([np.cos(1.6 * v), np.sin(1.6 * v), 0 * v], 1)))
        else:
            wr = []
            z = ease(t, T("again-0.25"), T("again+0.25"))
            pull = ease(t, T("v5+0.2"), T("again-0.3")) * (1 - z)
            ps = []
            for i, s in enumerate((-1, 1)):
                q = L(s * (0.022 + 0.040 * pull) + 0.005 * S(4.3 * t + 2 * s) * (1 - z), -0.098 + 0.005 * S(5.1 * t + s) - 0.13 * z, -0.235)
                ps.append(q)
                wr.append(hold(st.o.g.hands[i], q, D3(-s * 0.55, 0.62, 0.56), D3(-s * 0.70, -0.55, 0.40), 0.0050))
            for k, (q, s) in enumerate(zip(ps, (-1, 1))):       # the two ends she is tying
                b = L(s * 0.004, -0.205, -0.090)
                u = np.linspace(0, 1, 60)[:, None]
                P = np.array(q) * (1 - u) + np.array(b) * u + np.array((0, 0, -1.0)) * 0.012 * 4 * u * (1 - u)
                st.strip[k].set(*A.rails(P, np.array(D3(0.3 * s, 1, 0.3))))
            v = np.linspace(0, 1, 40)
            P = np.array(ps[1]) + np.stack([0.010 * np.sin(5 * v + 2 * t) + 0.02 * v, 0.0 * v, -0.075 * v], 1)
            st.strip[2].set(*A.rails(P, np.stack([np.cos(1.6 * v), np.sin(1.6 * v), 0 * v], 1)))
            st.o.pose(M, tuple(wr), (0.80, 0.30, -0.60), yaw=0.0, nod=0.16 - 0.12 * z, tilt=0.03 + 0.04 * z, gaze=(0, -8 * (1 - z)), lids=blink * (0.74 + 0.20 * z), jaw=0.62 * talk, smile=0.30 + 0.15 * z)
        st.o.rib.none()
        fill(st, 2, (-0.35, 1.75, 1.95), (NT[0], NT[1], 1.5), 0.4, 3.0, SOFT)


FOCUS = dict(hook=(NP[0], NP[1] - 0.05, 1.41), wed=(-0.62, 3.44, 1.52), sleep=(SX, 1.50, 0.28), ask=(-1.10, 2.62, 1.50), room=(-1.42, 2.95, 1.4), wall=(1.35, 4.55, 1.6), cut=(0, 2.04, 1.53), collar=(0, 2.04, 1.53), laugh=(0, 2.04, 1.53), rain=(QX, 3.0, 2.0),
             over=(QX, -0.10, 0.86), night=(NT[0], NT[1], 1.45), untie=(NT[0], NT[1] - 0.05, 1.40), bare=(NT[0], NT[1] - 0.05, 1.40), turn=(NT[0], NT[1] - 0.12, 1.50), tip=(NT[0], NT[1] - 0.15, 1.53), tie=(NT[0], NT[1] - 0.15, 1.53))
FOCUS["years"] = FOCUS["last"] = FOCUS["hook"]


def focus(st, f):
    from mathutils import Vector as V3
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    z = lambda p: max(0.12, -(f["cam"].inverted() @ V3(p)).z)    # noqa: E731
    if w == "glass":                                            # what a mirror shows lies as far behind the glass as I am before it
        return 0.62
    return z(FOCUS[w])


def movers(st):
    import ruban as A
    mesh = lambda *r: [o for q in r for o in A.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(handl=mesh(st.hand["l"].root), handr=mesh(st.hand["r"].root), young=st.y.parts(), old=st.o.parts(), mirror=mesh(st.mir.root), shears=mesh(st.cuts.root)), ("moon", "cam", "u_rain", "u_br", "u_lock", "u_str")


def laughing():
    """I laugh: the picture shakes, more and more, until she holds it still."""
    P, Q, keys = (0.03, 1.55, EZ), (0.0, 2.04, 1.508), []
    keys.append(("b4-0.20", *look(P, Q, 31, "cut")))
    for k in range(9):
        u = k / 8
        a = 0.006 + 0.020 * u
        s = 1 if k % 2 else -1
        keys.append((f"laugh-{0.10 - 0.145 * k:.3f}" if k == 0 else f"laugh+{0.145 * k - 0.10:.3f}", *look((P[0] + 0.3 * a * s, P[1] - 0.2 * a, P[2] + a * s), (Q[0], Q[1], Q[2] + 0.6 * a * s), 31, roll=(2.0 + 6.5 * u) * (1 if k % 4 < 2 else -1))))
    keys += [("holds+0.10", *look((0.00, 1.56, EZ - 0.012), Q, 31, roll=11)), ("holds+0.45", *look((0.01, 1.57, EZ), Q, 31, roll=0)), ("c1-0.35", *look((0.0, 1.61, EZ - 0.005), Q, 32))]
    return keys


FC = (NT[0], NT[1] - 0.165, 1.505)                              # her face, when she has turned round
N0 = (NP[0] + 0.03, NP[1] - 0.05, 1.388)
CAMERA = [
    ("0.0", *look((-0.22, 2.30, 1.450), N0, 44)), ("a2-0.20", *look((-0.27, 2.40, 1.435), N0, 45)),
    ("a2-0.20", *look((-0.42, 2.30, 1.56), (-0.61, 3.5, 1.42), 37, "cut")), ("slp-0.12", *look((-0.45, 2.42, 1.55), (-0.61, 3.5, 1.43), 38)),
    ("slp-0.12", *look((SX + 0.10, 0.88, 0.98), (SX, 1.47, 0.20), 37, "cut")), ("forty-0.12", *look((SX + 0.06, 0.92, 0.92), (SX, 1.47, 0.20), 37)),
    ("forty-0.12", *look((-0.22, 2.30, 1.450), N0, 44, "cut")), ("a3-0.25", *look((-0.27, 2.40, 1.435), N0, 45)),
    ("a3-0.25", *look((-0.62, 1.70, 1.57), (-1.07, 2.68, 1.40), 37, "cut")), ("b1-0.30", *look((-0.70, 1.86, 1.56), (-1.07, 2.68, 1.42), 39)),
    ("b1-0.30", *look((0.95, -1.75, 1.50), (-0.42, 3.4, 1.18), 25, "cut")), ("b2-0.20", *look((0.85, -1.40, 1.50), (-0.42, 3.4, 1.18), 25)),
    ("b2-0.20", *look((1.05, 2.45, 1.52), (1.33, 4.6, 1.40), 30, "cut")), ("b3-0.20", *look((1.12, 2.80, 1.55), (1.35, 4.6, 1.50), 31)),
    ("b3-0.20", *look((0.02, 1.52, 1.50), (0.0, 2.04, 1.49), 28, "cut")), ("coll-0.12", *look((0.01, 1.55, 1.505), (0.0, 2.04, 1.49), 28)),
    ("coll-0.12", *look((0.02, 1.52, EZ), (0.0, 2.04, 1.435), 29, "cut")), ("b4-0.20", *look((0.01, 1.555, EZ), (0.0, 2.04, 1.448), 29)),
    *laughing(),
    ("c1-0.35", *look((QX, 0.0, 0.25), (QX + 0.42, 3.7, 3.35), 21, "cut", roll=-5)), ("eyes-0.02", *look((QX + 0.03, 0.05, 0.23), (QX + 0.46, 3.7, 3.55), 21, roll=4)),
    ("eyes-0.02", (QX, 0.02, 0.16), 0, 86, 3, 30, "cut"), ("d1-0.35", (QX + 0.01, 0.01, 0.22), 0, 86, -1, 31),
    ("d1-0.35", *look((-0.30, 1.52, 1.52), (-0.86, 2.72, 1.33), 33, "cut")), ("d2-0.25", *look((-0.38, 1.75, 1.52), (-0.82, 2.72, 1.38), 35)),
    ("d2-0.25", *look((-0.63, 2.02, 1.50), (-0.74, 2.70, 1.376), 42, "cut")), ("d3-0.15", *look((-0.65, 2.10, 1.485), (-0.74, 2.70, 1.376), 43)),
    ("d3-0.15", *look((-0.62, 2.16, 1.46), (-0.75, 2.70, 1.392), 50, "cut")), ("d4-0.20", *look((-1.06, 2.28, 1.42), (-0.76, 2.72, 1.396), 52)),
    ("d4-0.20", *look((-0.60, 1.90, 1.56), (-0.75, 2.66, 1.445), 36, "cut")), ("v3_e+0.20", *look((-0.68, 1.99, 1.57), (-0.75, 2.62, 1.470), 37)),
    ("v3_e+0.20", *look((*ME, EZ), FC, 31, "cut")), ("tip-0.15", *look((ME[0], ME[1] + 0.02, EZ), FC, 32)),
    ("tip-0.15", *look((*ME, EZ), (FC[0], FC[1], 1.475), 30, "cut")), ("tip+0.45", *look((*ME, EZ), (FC[0], FC[1], 1.475), 30, roll=0)), ("tip+0.80", *look((ME[0] - 0.012, ME[1], EZ - 0.004), FC, 30, roll=-5)),
    ("tip+1.25", *look((ME[0] - 0.05, ME[1] + 0.01, EZ - 0.02), FC, 30, roll=-19)), ("tip+1.55", *look((ME[0] - 0.14, ME[1] + 0.04, EZ - 0.10), FC, 30, roll=-48)),
    ("tip+1.84", *look((ME[0] - 0.235, ME[1] + 0.10, EZ - 0.36), FC, 30, roll=-88)), ("tip+1.98", *look((ME[0] - 0.225, ME[1] + 0.10, EZ - 0.33), FC, 30, roll=-80)), ("tip+2.15", *look((ME[0] - 0.225, ME[1] + 0.10, EZ - 0.34), FC, 30, roll=-83)),
    ("v4_e+0.10", *look((ME[0] - 0.22, ME[1] + 0.10, EZ - 0.33), FC, 30, roll=-81)), ("v5-0.32", *look((*ME, EZ - 0.005), FC, 30, roll=0)), ("v5-0.25", *look((*ME, EZ - 0.005), FC, 30, roll=0)),
    ("v5-0.25", *look((ME[0], ME[1] - 0.02, EZ), (FC[0], FC[1], 1.435), 30, "cut")), ("v5_e+0.25", *look((ME[0], ME[1] + 0.03, EZ), (FC[0], FC[1], 1.458), 31)),
    ("v5_e+0.25", *look((-0.22, 2.24, 1.455), N0, 43, "cut")), ("end", *look((-0.22, 2.30, 1.450), N0, 44)),
]

SAY = [
    dict(id="a1", text="My wife has never taken off her ribbon.", pre=0.35, post=0.45, marks={"rib": "ribbon"}),
    dict(id="a2", text="Not at our wedding. Not to sleep. Not once, in forty years.", pre=0.0, post=0.45, marks={"wed": "wedding", "slp": "Not@2", "forty": "once"}),
    dict(id="a3", text="I only asked her about it one time.", pre=0.0, post=0.30, marks={"asked": "asked"}),
    dict(id="v1", text="If you love me, don't ask.", pre=0.05, post=0.60, voice="wife", marks={"dont": "don't"}),
    dict(id="b1", text="So I stopped asking. But you notice things.", pre=0.0, post=0.35, marks={"things": "notice"}),
    dict(id="b2", text="We don't own a mirror. She says they're bad luck.", pre=0.0, post=0.40, marks={"mir": "mirror"}),
    dict(id="b3", text="She cuts my hair herself. And every morning, she does up my collar. All the way to the top.", pre=0.0, post=0.40, marks={"cuts": "cuts", "coll": "every", "top": "All"}),
    dict(id="b4", text="And if I laugh too hard, she holds my face in both hands.", pre=0.0, post=0.70, marks={"laugh": "laugh", "holds": "holds"}),
    dict(id="c1", text="We met in Paris, in the rain. I don't remember much. A square. A crowd. Drums.", pre=0.0, post=0.55, marks={"rain": "rain", "crowd": "crowd", "drums": "Drums"}),
    dict(id="c2", text="Then I opened my eyes, and there she was. Out of breath, with a ribbon in her hands.", pre=0.0, post=0.80, marks={"eyes": "eyes", "there": "there", "inh": "ribbon"}),
    dict(id="d1", text="Last night, she finally said it.", pre=0.0, post=0.30, marks={"last": "Last"}),
    dict(id="v2", text="You've waited long enough. Go on. Untie it.", pre=0.05, post=0.45, voice="wifeo", marks={"unt": "Untie"}),
    dict(id="d2", text="My hands were shaking. I pulled.", pre=0.0, post=1.70, marks={"pull": "pulled"}),
    dict(id="d3", text="Nothing. Not a scar. Not even a line.", pre=0.0, post=0.55, marks={"scar": "scar", "line": "line"}),
    dict(id="d4", text="Then why did you wear it?", pre=0.0, post=0.35, marks={"why": "why"}),
    dict(id="v3", text="So you would never ask about yours.", pre=0.05, post=1.30, voice="wifeo", marks={"yours": "yours"}),
    dict(id="d5", text="Mine?", pre=0.0, post=1.05),
    dict(id="tip", hold=2.60),
    dict(id="v4", text="Got you.", pre=0.0, post=0.90, voice="wifeo"),
    dict(id="v5", text="Every winter, my love. Every winter, you ask.", pre=0.0, post=2.40, voice="wifeo", marks={"again": "Every@2"}),
]
ONE, AIR = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
EP = dict(
    slug="ribbon", look="dove", choices=[], build=build, animate=animate, focus=focus, movers=movers, black=[("c1_e+0.12", "eyes-0.02")], black_from=None, live=True, camera=CAMERA,
    pairs=[("old", "mirror"), ("old", "shears")],
    mix=[
        ("dawn", 0, "a3-0.25", 0.13, AIR), ("kitchen_clock", 0, "c1-0.35", 0.17, dict(fade=0.4, fadein=0.03)), ("cloth_tilt", "rib-0.30", "rib+0.8", 0.22, ONE),
        ("old_sleep", "slp-0.12", "forty-0.10", 0.24, dict(fade=0.1, fadein=0.05)),
        ("ward_quiet", "a3-0.25", "c1-0.35", 0.12, AIR), ("cloth_tilt", "asked+0.30", "v1", 0.22, ONE),
        ("shears_snip", "b3-0.10", "coll-0.12", 0.42, dict(loop=False, fade=0.1, fadein=0.002)), ("satin_tie", "coll+0.10", "top-0.05", 0.26, ONE), ("mask_cloth", "top+0.12", "top+1.0", 0.34, ONE),
        ("mask_cloth", "holds-0.12", "holds+0.7", 0.36, ONE),
        ("rain_yard", "c1-0.35", "d1-0.35", 0.27, AIR), ("crowd_low", "c1-0.35", "c1_e+0.12", 0.27, dict(fade=0.05, fadein=0.4)), ("roll_drums", "c1-0.20", "c1_e+0.16", 0.38, dict(loop=False, fade=0.05, fadein=0.6, start=1.35)),
        ("breath_in", "eyes-0.05", "eyes+1.6", 0.42, ONE),
        ("snow_night", "d1-0.35", "v5_e+0.25", 0.17, AIR), ("candle_flare", "d1-0.35", "d1+1.2", 0.20, ONE), ("kitchen_clock", "d1-0.35", "d2-0.25", 0.11, dict(fade=0.6, fadein=0.03)),
        ("cloth_tilt", "v2_e+0.10", "v2_e+1.1", 0.18, ONE), ("satin_slip", "pull-0.16", "d3-0.10", 0.75, dict(loop=False, fade=0.15, fadein=0.002)),
        ("wool_coat", "d4+0.25", "d4+1.8", 0.26, ONE), ("mask_cloth", "v3_e+0.15", "v3_e+0.9", 0.24, ONE), ("mask_cloth", "d5-0.62", "d5+0.2", 0.40, dict(ONE, rate=0.9)),
        ("satin_slip", "tip-0.10", "tip+1.0", 0.48, dict(loop=False, fade=0.2, fadein=0.002, start=0.75)), ("body_fall", "tip+1.72", "tip+2.6", 0.36, ONE), ("bed_creak", "tip+0.70", "tip+1.7", 0.20, ONE),
        ("satin_tie", "v5-0.15", "v5+3.0", 0.44, dict(loop=False, fade=0.2, fadein=0.01)),
        ("dawn", "v5_e+0.25", "end", 0.15, dict(fade=0.4, fadein=0.03, start=2.0)), ("kitchen_clock", "v5_e+0.25", "end", 0.19, dict(fade=0.1, fadein=0.03)), ("satin_tie", "v5_e+0.25", "v5_e+1.4", 0.34, dict(loop=False, fade=0.2, fadein=0.01, start=1.75)),
    ],
    sound=dict(drone=[("0", 0.36), ("a3", 0.42), ("v1", 0.50), ("b1", 0.36), ("b3", 0.32), ("holds", 0.55), ("c1", 0.40), ("crowd", 0.50), ("c1_e+0.12", 0.0), ("eyes+0.4", 0.30), ("inh", 0.46), ("d1", 0.40), ("unt", 0.62), ("d3", 0.12), ("d4", 0.36), ("v3", 0.46), ("d5-0.62", 0.60), ("tip+0.7", 0.70), ("tip+1.85", 0.10), ("v5", 0.42), ("v5_e+0.25", 0.38)],
               booms=[("holds", 0.30), ("c1_e+0.12", 0.70), ("d3-0.10", 0.40), ("d5-0.45", 0.40), ("tip+1.84", 0.36), ("v5_e+0.25", 0.30)], heart=[("d2-0.2", "pull"), ("d5-0.4", "tip+1.6")], sting=[]),
    say=SAY,
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
