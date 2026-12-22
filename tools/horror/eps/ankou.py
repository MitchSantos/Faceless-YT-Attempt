"""Nightmare Minutes EP20, told: The Last One This Year (the Ankou, Brittany). No blood; an old woman dies in her bed, holding a hand, laughing.
Breton folklore: the last to die in a parish in a year becomes its Ankou for the next one; some tell it with the first of the new year instead.
He goes from door to door with a cart whose axle creaks. The grandmother, the clock and the question are ours."""
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

RX = 60.0                                 # the room, far away from the lane
_V = HERE.parents[1] / "assets/horror/ankou_vo.json"
MK = json.loads(_V.read_text())["marks"] if _V.exists() else {}


def look(p, q, ln, *cut, turns=0):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])) + 360 * turns, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(t, *keys):
    """Smooth lines through (time, value)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            return x + (y - x) * ease(t, a, b)
    return keys[-1][1]


def sec(x):
    """A moment like "a2-0.20" in seconds."""
    m, o = (x[:-5], float(x[-5:])) if x[-5:-4] in "+-" and len(x) > 5 else (x, 0.0)
    return (MK.get(m, 0.0) if not m.replace(".", "").isdigit() else float(m)) + o


def ride(a, b, p0, p1, q0, q1, ln):
    """The camera rolls along at one speed from a to b (and does not slow down before the cut)."""
    d = sec(b) - sec(a)
    out = []
    for k, u in enumerate((0.0, 0.05 / d, 1 - 0.05 / d, 1.0)):
        p, q = ([x + (y - x) * u for x, y in zip(*r)] for r in ((p0, p1), (q0, q1)))
        out.append((f"{a}+{u * d:.3f}", *look(tuple(p), tuple(q), ln, *(("cut",) if k == 0 else ()))))
    return out


# (from, until, name of the shot, light)
SHOTS = (("0", "a2-0.20", "hook", "lane"), ("a2-0.20", "a3-0.35", "pull", "lane"), ("a3-0.35", "year-0.25", "call", "lane"), ("year-0.25", "door-0.30", "year", "lane"), ("door-0.30", "collecting-0.10", "knock", "lane"),
         ("collecting-0.10", "then-0.35", "souls", "lane"), ("then-0.35", "b1-0.45", "offer", "lane"),
         ("b1-0.45", "asking-0.45", "gran", "room"), ("asking-0.45", "b2-0.40", "ask", "room"), ("b2-0.40", "heard-0.10", "ten", "room"), ("heard-0.10", "wheel-0.35", "hear", "room"), ("wheel-0.35", "b3-0.30", "wheel", "lane"),
         ("b3-0.30", "b4-0.35", "stop", "room"), ("b4-0.35", "stared-0.30", "hand", "room"), ("stared-0.30", "stared+0.85", "stare", "room"), ("stared+0.85", "v2-0.30", "close", "room"), ("v2-0.30", "b5-0.45", "notyet", "room"),
         ("b5-0.45", "midnight-0.25", "bells", "lane"), ("midnight-0.25", "laughed-0.30", "twelve", "room"), ("laughed-0.30", "let-0.20", "laugh", "room"), ("let-0.20", "c1-0.50", "letgo", "room"), ("c1-0.50", "c2-0.35", "made", "room"),
         ("c2-0.35", "because-0.30", "mother", "room"), ("because-0.30", "c3-0.40", "light", "room"), ("c3-0.40", "isnt-0.30", "next", "room"), ("isnt-0.30", "first-0.35", "past", "room"), ("first-0.35", "d1-0.50", "shadow", "room"),
         ("d1-0.50", "something-0.45", "again", "room"), ("something-0.45", "v3-0.85", "ours", "room"), ("v3-0.85", "end+9", "last", "room"))
# low sky, high sky, strength, mist, moon, its colour, exposure, how thick the sheets of mist are
LIGHT = dict(lane=((0.075, 0.105, 0.150), (0.020, 0.034, 0.062), 1.0, (0.062, 0.088, 0.128), 1.1, (0.62, 0.78, 1.0), 0.55, 1.0),
             room=((0.060, 0.085, 0.125), (0.018, 0.030, 0.055), 0.8, (0.055, 0.078, 0.112), 0.5, (0.62, 0.78, 1.0), 0.45, 0.8))
BEDX = RX - 1.225                         # the middle of the bed
HANDS = (RX - 0.83, 0.060)                # where they hold hands


def shot(T, t):
    return next(((n, T(a), T(b), k) for a, b, n, k in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import breizh as Z
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 400
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = Z.mats()
    st.lane, st.room = Z.Lane(m, random.Random(2)), Z.Room(m, random.Random(3))
    st.cart, st.ak, st.lamp, st.lamp2 = Z.Cart(m), Z.Ankou(m), Z.W.Lantern(m, sc), Z.W.Lantern(m, sc)
    st.gr, st.mo = Z.Gran(sc, m), Z.mother(m)
    st.mine = Z.E.myhand("mine", m, m["mine"], m["minen"], m["jersey"], 1, size=0.88)
    st.souls = Z.Souls(4)
    st.glow = Z.HU.halo("z_lh", (1.0, 0.60, 0.26))
    st.mist = Z.W.Mist(random.Random(2), [(0.0, 11.0, 7, 2.4, 0.060), (-2.0, 6.0, 5, 1.5, 0.045), (2.0, 15.0, 7, 3.0, 0.070), (0.0, 21.0, 9, 4.0, 0.080), (1.5, 2.5, 4, 0.9, 0.030), (0.5, 30.0, 12, 5.0, 0.090), (RX + 0.86, 4.6, 4, 1.7, 0.060), (RX + 0.4, 6.6, 6, 2.6, 0.080), (RX + 1.2, 9.5, 8, 3.4, 0.090)])
    fr, _ = Z.V.emit("z_rime", (0.75, 0.87, 1.0), 0.30)
    st.rime = Z.E.Specks("z_rimes", 420, fr, 0.0052, 5, 0.8)
    st.rime.o.visible_shadow = False
    st.area = [Z.lamp(f"fill{k}", "AREA", (1, 1, 1), 0, 0.5) for k in range(4)]
    st.pt = [Z.lamp(f"point{k}", "POINT", (1, 0.6, 0.3), 0, 0.05) for k in range(2)]
    for q in bpy.data.materials:                                # the mist in the materials is not a lamp
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    st.said, st.said2 = BI.words("ankou", ("v1", "v2")), BI.words("ankou", ("v3",))
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


WARM, COLD = (1.0, 0.80, 0.58), (0.62, 0.80, 1.0)


def animate(st, f):
    import birch as BI
    import breizh as Z
    import numpy as np
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1, lk = shot(T, t)
    cam = f["cam"].translation
    lo, hi, k, mi, se, scol, ex, thick = LIGHT[lk]
    st.sky(lo, hi, k), BI.mist(mi)
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = se, scol, 0.06
    st.sun.matrix_world = V3((-0.45, -0.62, -0.62)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = ex
    st.mist.set(t, cam, tuple(min(1.0, a * 1.7) for a in mi), thick * 6)
    for a in st.area + st.pt:
        a.data.energy = 0
    st.ak.hide(), st.cart.set(), st.lamp.set(), st.lamp2.set(), st.gr.hide(), st.mo.hide(), st.mine.place()
    st.glow((0, 0, -400), cam, 1, 0)
    for q in range(4):
        st.souls.set(q, None, cam)
    # frost that hangs in the air
    r = st.rime.r
    if lk == "lane" or w == "last":
        c = cam + f["cam"].to_3x3() @ V3((0, 0, -3.0)) if lk == "lane" else V3((RX + 0.86, 4.6, 1.2))
        b = np.array(((3.2, 3.2, 2.2) if lk == "lane" else (1.5, 1.9, 1.3)))
        q = np.stack([r[:, 0] + 0.012 * t, r[:, 1] - 0.018 * t, r[:, 2] - 0.030 * t], 1) + 0.010 * np.sin(t * 0.7 + r[:, 3:4] * 20)
        P = ((q - np.array(tuple(c)) / (2 * b)) % 1.0 - 0.5) * 2 * b + np.array(tuple(c))
        P[:, 2] = np.maximum(P[:, 2], 0.03)
        st.rime.set(P, t * 0.15)
    else:
        st.rime.set()
    for h in st.lane.h:
        h.set(1.0)
    st.lane.bb.inputs["Emission Strength"].default_value = 0.0
    G, room, ak = st.gr, st.room, st.ak
    blink = lambda *ks: min([1.0] + [abs(t - T(a)) / 0.09 for a in ks])    # noqa: E731
    br = 0.008 * S(1.5 * t)                                      # breath

    def lantern(M, e=30.0, r_=0.55, g=0.30):
        st.lamp.set(M, e, t)
        at = M @ V3((0, 0, 0.10))
        st.glow(at + (cam - at).normalized() * 0.12, cam, r_, g)

    def pull(y, gone, x=0.0, heading=0.0, nod=0.10, turn=0.0, lamp_e=30.0, sway=1.0, under=22.0, **kw):
        """He walks with the shafts in his hands, the cart behind him."""
        ph = gone / 0.40 * PI / 2
        B0 = tr((x, y, 0)) @ rot(heading, 4, "Z")
        M = B0 @ tr((0.014 * S(ph) * sway, 0, 0.012 * abs(C(ph)) * sway)) @ rot(0.05, 4, "X") @ rot(0.012 * S(ph) * sway, 4, "Y")
        X = B0 @ rot(0.004 * S(gone * 9), 4, "Y")
        st.cart.set(X, gone)
        hs = [X @ Z.U.fist(V3((s * 0.336, -0.170, 0.955)), (0, 1, 0), (0, 0, -1), s) for s in (-1, 1)]
        ak.pose(M, nod=nod, turn=turn, hands=hs, curl=(0.86, 0.86), hint=(0.30, 0.90, -0.15), **kw)
        L = X @ tr((0.336, -0.375, 0.935)) @ rot(0.16 * S(2.9 * t) * sway, 4, "X") @ rot(0.09 * S(2.3 * t + 1) * sway, 4, "Y") @ tr((0, -0.045, -0.327))
        lantern(L, lamp_e)
        st.lamp2.set(X @ tr((0.0, 1.72, 0.665)) @ rot(0.10 * S(2.5 * t + 2) * sway, 4, "X") @ rot(0.12 * S(2.1 * t) * sway, 4, "Y") @ tr((0, -0.045, -0.327)), under, t + 3)
        return B0

    def gran(turn=0.0, nod=0.42, tilt=0.0, lean=-0.50, hold=1.0, his=None, dy=0.0, face=None, mine=True, squeeze=0.0):
        """In her box bed, propped on two pillows, her right hand in mine."""
        hx, hy = HANDS
        wr, fd, pn = (V3((hx - 0.022 - 0.008 * squeeze, hy - 0.088, 0.936 - 0.004 * squeeze)), V3((0.38, 0.90, -0.16)), V3((0.12, 0.10, -1))) if his is None else his
        lw_ = V3((BEDX - 0.10, 0.02 + 0.004 * S(1.5 * t), 1.085))
        G.pose(BEDX, -0.32 + dy, 0.775, 180, lean=lean + br, nod=nod, turn=turn, tilt=tilt, hands=(wr, lw_), palms=(pn, V3((0.1, -0.2, -1))), fingers=(fd, V3((0.75, 0.62, -0.12))),
               curl=(tuple(0.12 + (0.50 + 0.05 * q + 0.06 * squeeze) * hold for q in range(4)), (0.22, 0.26, 0.30, 0.34)), thumb=(0.15 + 0.5 * hold, 0.2))
        G.y.face(**(face or dict(lids=0.35)))
        if mine:
            st.mine.set((0.40 + 0.08 * squeeze, 0.44, 0.46, 0.48), 0.45)
            st.mine.place(Z.B.grip(V3((hx + 0.048 + 0.004 * S(1.1 * t), hy + 0.010, 0.880 + 0.002 * S(1.5 * t))), V3((-1, 0.04, 0.02)), V3((0.0, 0.0, 1))))

    def mum(x, y, heading, nod=0.0, turn=0.0, clasped=True, **kw):
        M = tr((RX + x, y, 0)) @ rot(heading, 4, "Z") @ Matrix.Scale(1.0, 4)
        R3 = M.to_3x3()
        hs = (None, None)
        if clasped:                                              # one hand flat on her chest
            hs = (Z.B.grip(M @ V3((-0.085, -0.170, 1.130 + br)), R3 @ V3((0.80, -0.02, 0.58)), R3 @ V3((0.05, 1.0, 0.0))), None)
        st.mo.pose(M, nod=nod, turn=turn, hands=hs)
        for i, h in enumerate(st.mo.hands):
            h.set((0.14, 0.16, 0.18, 0.20) if clasped and i == 0 else (0.3, 0.34, 0.38, 0.4), 0.25)
        st.mo.look(kw.get("yaw", 0), kw.get("pitch", 0), kw.get("lids", 1.0) * blink(*kw.get("blinks", ())), kw.get("mouth", 0.0))

    def outside(k=1.0, x=RX + 0.86, dy=0.0):
        """He stands behind our door with the lantern: light under it, and his shadow in the middle of the light."""
        M = tr((x, 3.55 + dy, 0))
        ak.pose(M @ tr((0, 0.45, 0)), nod=0.12)
        lantern(tr((x + 0.10, 5.0 + dy, 0.10)), 60 * k)
        for i, s in enumerate((-1, 1)):                          # two low lights left and right of his feet
            fl = 1 + 0.06 * S(9 * t + i) + 0.04 * S(17 * t)
            fill(st, 2 + i, (x + s * 0.33, 2.86, 0.13), (x + s * 0.36, 1.6, -0.02), 0.15, 26 * k * fl, (1.0, 0.56, 0.22))
        st.pt[0].location, st.pt[0].data.energy, st.pt[0].data.color, st.pt[0].data.shadow_soft_size = (x - 0.42, 3.05 + dy, 1.25), 40 * k, (1.0, 0.56, 0.22), 0.03

    kw = dict(minutes=-10, candle=1.0, fire=1.0, full=True, door=0.0, latch=0.0)
    # ---------------------------------------------------------------- the lane
    if w == "hook":
        v = 0.62
        y = 6.3 - v * (t - t0)
        pull(y, v * (t - t0) + 1.0, turn=0.0, nod=lerp(t, (T("last"), 0.16), (t1, 0.05)))
        for h, a in ((2, "nobody+0.10"), (1, "last+0.05"), (0, "last+0.05")):      # one after the other they blow out the candle
            st.lane.h[h].set(1 - ease(t, T(a), T(a) + 0.22))
        for h in (3, 4, 5):
            st.lane.h[h].set(0.0)
        fill(st, 0, (1.6, y - 2.6, 3.2), (0, y, 1.5), 1.4, 26, COLD)
    elif w == "pull":
        v = 0.80
        y = 8.0 - v * (t - t0)
        pull(y, v * (t - t0), lamp_e=34)
        fill(st, 0, (2.1, y + 0.4, 2.3), (0.4, y + 1.6, 0.5), 0.9, 40, COLD)
    elif w == "call":
        G0 = lerp(t, (t0, 0.0), (t0 + 1.0, 0.16))
        pull(4.0 - G0, G0, nod=lerp(t, (T("call"), 0.34), (T("call+1.6"), 0.02)), turn=lerp(t, (T("call+1.0"), 0.0), (T("call+2.3"), 0.32)), sway=1 - ease(t, t0 + 0.6, t0 + 1.2) * 0.8, lamp_e=34)
        fill(st, 0, (1.9, 2.0, 2.9), (0, 3.9, 1.7), 0.8, 30, COLD)
        for h in st.lane.h:
            h.set(0.0)
        st.lane.h[3].set(0.8), st.lane.h[4].set(0.8)
    elif w == "year":
        v = 0.85
        y = 6.2 + v * (t - t0)
        pull(y, v * (t - t0), heading=PI, lamp_e=34)
        fill(st, 0, (-1.8, y - 3.8, 3.4), (0, y - 1.5, 0.9), 1.2, 40, COLD)
        for h in st.lane.h[2:]:
            h.set(1.0)
    elif w == "knock":                                          # a long hand on somebody's door (house 0: door at y = 4.5, wall at x = -2.35)
        kn = [T("door-0.05") + 0.32 * i for i in range(2)]
        d = min(abs(t - a) for a in kn)
        hit = max(0.0, 1 - d / 0.13)
        wr = V3((-2.215 + 0.030 * (1 - hit), 4.42, 1.40 + 0.012 * (1 - hit)))
        M = tr((-1.72, 4.10, 0)) @ rot(-PI / 2 - 0.35, 4, "Z")
        R3 = M.to_3x3()
        ak.pose(M, nod=0.05, hands=(Z.B.grip(wr, V3((-0.30, 0.10 + 0.10 * hit, 0.95)), V3((-0.95, 0.0, -0.30))), None), curl=(0.62, 0.4))
        lantern(tr((-1.62, 5.02, 0.30)), 20)
        fill(st, 0, (-0.9, 5.4, 2.5), (-2.2, 4.4, 1.4), 0.5, 12, COLD)
    elif w == "souls":
        G0 = 0.10 * (t - t0)
        B0 = pull(3.0 - G0, G0, lamp_e=26, sway=0.4)
        for i, (x, y, z) in enumerate(((-0.20, 1.75, 0.905), (0.17, 2.18, 0.900), (-0.10, 2.58, 0.905))):
            st.souls.set(i, B0 @ V3((x + 0.010 * S(0.9 * t + i), y + 0.010 * S(0.7 * t + 2 * i), z + 0.008 * S(1.4 * t + i))), cam, 0.75 + 0.08 * S(2.1 * t + i), 0.5, 0.10)
        u = ease(t, t0 - 0.2, T("collecting+0.95"))
        P = Z.D.bez([V3((-1.9, 4.3, 1.55)), V3((-1.3, 4.6, 1.75)), V3((-0.4, 5.1, 1.55)), B0 @ V3((0.24, 1.62, 0.92))], 40)
        q = u * 39.999
        p = P[int(q)].lerp(P[min(40, int(q) + 1)], q - int(q))
        st.souls.set(3, p + V3((0, 0, 0.015 * S(3 * t) * (1 - u))), cam, 0.85, 0.9, 0.13)
        fill(st, 0, (2.2, 3.4, 3.0), (0, 5.0, 0.9), 1.0, 34, COLD)
        st.lane.h[0].set(1 - 0.9 * ease(t, t0 + 0.3, t0 + 0.9))
    elif w == "offer":                                          # he takes his hat off, and holds it out to us
        q = ease(t, T("then+0.10"), T("job-0.05"))
        M = tr((0, 3.2, 0)) @ rot(0.03 + 0.05 * q, 4, "X")
        H = tr((0.0, 3.2 - 0.30 - 0.30 * q, 1.30 + 0.05 * q + 0.004 * S(1.6 * t))) @ rot(0.42 * q + 0.10, 4, "X")
        R3 = H.to_3x3()
        hs = [Z.B.grip(H @ V3((s * 0.272, 0.070, -0.020)), R3 @ V3((-s * 0.55, -0.80, -0.26)), R3 @ V3((s * 0.10, 0, 1))) for s in (-1, 1)]
        ak.pose(M, nod=lerp(t, (t0, 0.62), (T("job"), 0.50), (t1, 0.30)), hands=hs, curl=(0.10, 0.10), hint=(0.9, 0.30, -0.5), hat_=False)
        for h in ak.hands:
            h.set((0.02, 0.02, 0.03, 0.04), 0.10)
        G.dress(True, None, H)
        st.cart.set(tr((0.55, 4.4, 0)) @ rot(-0.35, 4, "Z") @ rot(0.0, 4, "X"), 0)
        lantern(tr((0.72, 2.75, 0.02)), 34)
        fill(st, 0, (0.85, 1.2, 2.15), (0, 2.55, 1.30), 0.5, 48, WARM), fill(st, 1, (-1.5, 4.9, 2.9), (0, 3.2, 1.7), 0.6, 55, COLD)
        for h in st.lane.h:
            h.set(0.0)
        st.lane.h[3].set(0.8)
    elif w == "wheel":
        v = 0.80
        y = 5.9 - v * (t - t0)
        pull(y, v * (t - t0), x=0.10, lamp_e=34)
        for h in st.lane.h:
            h.set(0.0)
        st.lane.h[1].set(1.0)
        fill(st, 0, (-1.75, y + 0.9, 1.9), (-0.4, y + 2.0, 0.5), 0.7, 17, COLD)
        st.sun.data.energy = 0.15
    elif w == "bells":
        for h in st.lane.h:
            h.set(1.0)
        st.lane.bb.inputs["Emission Strength"].default_value = 2.6 * ease(t, T("bells-0.30"), T("bells+0.10")) * (1 + 0.05 * S(5.2 * t))
        st.lane.bell.rotation_euler.y = 0.30 * ease(t, t0 - 0.6, T("bells")) * S(2 * PI * (t - T("bells")) / 1.5 + PI / 2)
        st.glow((0.55, 42.0, 9.7), cam, 5.5, 0.34 * ease(t, T("bells-0.30"), T("bells+0.10")))
    # ---------------------------------------------------------------- the room
    elif w == "gran":
        gran(turn=lerp(t, (t0, 0.0), (T("sick"), -0.20), (t1, -0.45)), nod=0.46, mine=False, hold=0.25, face=dict(lids=max(0.45, 1 - blink("grandmother+0.4", "sick+0.6")), jaw=0.10 + 0.05 * S(1.5 * t)))
        mum(0.62, -0.62, PI / 2 + PI - 0.30, nod=0.20, lids=0.8)
        fill(st, 0, (RX + 0.4, 0.4, 2.1), (BEDX, -0.4, 1.1), 0.7, 14, WARM), fill(st, 1, (RX - 0.80, 0.40, 1.68), (RX - 1.65, -0.35, 1.25), 0.3, 3.0, WARM)
        kw.update(minutes=-34)
    elif w == "ask":
        tk = BI.talk(st.said, t)
        gran(turn=lerp(t, (t0, -0.55), (T("v1-0.25"), -1.00)), nod=lerp(t, (t0, 0.40), (T("v1-0.2"), 0.30), (t1, 0.36)), tilt=-0.08, face=dict(jaw=0.06 + 0.9 * tk, lids=max(0.22, 1 - blink("asking+0.3", "v1_e+0.15")), look=(-0.12, 0.05)))
        fill(st, 0, (RX + 0.10, -0.15, 1.75), (BEDX, -0.65, 1.45), 0.35, 7, WARM), fill(st, 1, (RX - 0.8, 0.9, 1.7), (BEDX, -0.6, 1.4), 0.5, 9, COLD), fill(st, 2, (RX - 0.85, 0.35, 1.66), (RX - 1.72, -0.70, 1.45), 0.3, 3.0, WARM)
        kw.update(minutes=-12)
    elif w == "ten":
        kw.update(minutes=-10 + (t - t0) / 60)
        fill(st, 0, (RX + 0.55, 0.4, 2.0), (RX - 0.42, 2.0, 1.7), 0.45, 11, WARM)
    elif w == "hear":
        mum(1.20, 0.50, PI / 2 + 0.25, nod=-0.02, turn=lerp(t, (T("heard-0.05"), 0.60), (T("heard+0.45"), 0.0)), yaw=0, blinks=("heard+0.75",))
        x = lerp(t, (t0, 0.10), (t1, 1.0))
        st.pt[0].location, st.pt[0].data.energy, st.pt[0].data.color, st.pt[0].data.shadow_soft_size = (RX + 3.3, 1.9 - 0.9 * x, 1.25), 90 * x, (1.0, 0.62, 0.30), 0.05
        fill(st, 0, (RX + 0.75, 1.75, 1.85), (RX + 1.15, 0.5, 1.4), 0.4, 5, WARM)
    elif w == "stop":
        outside(ease(t, T("b3-0.2"), T("stopped+0.45")), dy=1.6 * (1 - ease(t, T("b3-0.2"), T("stopped+0.45"))))
        fill(st, 0, (RX + 0.2, -0.8, 2.1), (RX + 0.86, 2.3, 1.1), 0.6, 16, WARM)
    elif w == "hand":
        q = ease(t, T("squeezed-0.12"), T("squeezed+0.10"))
        gran(turn=0.0, squeeze=q)
        fill(st, 0, (RX - 0.45, -0.55, 1.65), (*HANDS, 0.9), 0.35, 5.5, WARM), fill(st, 1, (RX - 0.35, 1.0, 1.5), (*HANDS, 0.9), 0.4, 6.0, COLD)
    elif w == "stare":
        gran(turn=lerp(t, (t0, -0.55), (T("stared+0.10"), -0.24)), nod=0.34, face=dict(jaw=0.05, lids=0.02, look=(-0.10, 0.04)))
        fill(st, 0, (RX - 0.35, 0.30, 1.80), (BEDX, -0.65, 1.45), 0.35, 8.5, WARM), fill(st, 2, (RX - 0.85, 0.45, 1.66), (RX - 1.72, -0.70, 1.45), 0.3, 3.0, WARM), fill(st, 3, (RX - 0.75, -0.40, 1.70), (BEDX, -0.75, 1.5), 0.25, 3.0, COLD)
        kw.update(minutes=-1.2)
    elif w == "close":
        kw.update(minutes=-1.05 + 0.25 * (t - t0) / (t1 - t0))
        fill(st, 0, (RX + 0.55, 0.4, 2.0), (RX - 0.42, 2.0, 1.7), 0.45, 11, WARM)
    elif w == "notyet":
        tk = BI.talk(st.said, t)
        gran(turn=-0.30, nod=0.32, face=dict(jaw=0.04 + 0.9 * tk, smile=0.25 * ease(t, T("v2_e"), T("v2_e+0.6")), lids=max(0.05, 1 - blink("v2_e+0.45")), look=(-0.08, 0.03)))
        fill(st, 0, (RX - 0.35, 0.30, 1.80), (BEDX, -0.65, 1.45), 0.35, 8.5, WARM), fill(st, 2, (RX - 0.85, 0.45, 1.66), (RX - 1.72, -0.70, 1.45), 0.3, 3.0, WARM), fill(st, 3, (RX - 0.75, -0.40, 1.70), (BEDX, -0.75, 1.5), 0.25, 3.0, COLD)
        kw.update(minutes=-0.4)
    elif w == "twelve":
        kw.update(minutes=(t - T("midnight")) / 60)
        fill(st, 0, (RX + 0.55, 0.4, 2.0), (RX - 0.42, 2.0, 1.7), 0.45, 11, WARM)
    elif w == "laugh":
        q = ease(t, T("laughed-0.05"), T("laughed+0.45"))
        a = q * (0.5 + 0.5 * S(2 * PI * 5.2 * (t - T("laughed+0.38")))) * (1 - 0.5 * ease(t, T("laughed+0.9"), t1))
        gran(turn=lerp(t, (t0, -0.30), (T("laughed+0.7"), -0.85)), nod=0.30 - 0.10 * q + 0.03 * a, lean=-0.50 - 0.012 * a, face=dict(jaw=0.20 * q + 0.42 * a, smile=1.0 * q, lids=0.10 + 0.38 * q, look=(-0.08, 0.03)))
        fill(st, 0, (RX - 0.35, 0.10, 1.80), (BEDX, -0.65, 1.45), 0.35, 8.5, WARM), fill(st, 2, (RX - 0.85, 0.45, 1.66), (RX - 1.72, -0.70, 1.45), 0.3, 3.0, WARM), fill(st, 3, (RX - 0.75, -0.40, 1.70), (BEDX, -0.75, 1.5), 0.25, 3.0, COLD), fill(st, 1, (RX - 0.8, 0.9, 1.7), (BEDX, -0.6, 1.4), 0.5, 4, COLD)
        kw.update(minutes=0.1)
    elif w == "letgo":
        q = ease(t, T("let+0.05"), T("let+1.25"))
        hx, hy = HANDS
        gran(turn=-0.5, hold=1 - ease(t, T("let-0.05"), T("let+0.55")), his=(V3((hx - 0.022 - 0.150 * q, hy - 0.088 - 0.045 * q, 0.936 - 0.044 * q)), V3((0.38 - 0.10 * q, 0.90, -0.16 + 0.10 * q)), V3((0.12, 0.10, -1))), face=dict(lids=1.0, smile=0.5))
        fill(st, 0, (RX - 0.45, -0.55, 1.65), (*HANDS, 0.9), 0.35, 5.5, WARM), fill(st, 1, (RX - 0.35, 1.0, 1.5), (*HANDS, 0.9), 0.4, 6.0, COLD)
        kw.update(minutes=0.2)
    elif w == "made":
        gran(turn=-0.62, nod=0.36, tilt=-0.10, hold=0.25, mine=False, his=(V3((BEDX + 0.10, -0.03, 1.10)), V3((-0.72, 0.66, -0.10)), V3((-0.1, -0.2, -1))), face=dict(lids=1.0, smile=0.62))
        fill(st, 0, (RX + 0.10, -0.15, 1.85), (BEDX, -0.65, 1.45), 0.45, 8.0, WARM), fill(st, 1, (RX - 0.5, 1.2, 1.7), (BEDX, -0.4, 1.3), 0.5, 9, COLD), fill(st, 2, (RX - 0.85, 0.35, 1.66), (RX - 1.72, -0.70, 1.45), 0.3, 3.0, WARM)
        kw.update(minutes=0.5)
    elif w in ("mother", "light"):
        outside(1.0)
        if w == "mother":
            mum(0.46, 0.15, PI - 0.10, nod=-0.02, lids=1)
        fill(st, 0, (RX - 0.3, -0.9, 2.0), (RX + 0.6, 1.4, 1.1), 0.6, 15, WARM)
        kw.update(minutes=0.8)
    elif w == "next":
        mum(0.55, 0.62, PI - 0.22, nod=0.02, turn=lerp(t, (T("next+1.0"), 0.0), (T("next+1.8"), -0.10)), pitch=lerp(t, (t0, 0.0), (T("next+0.6"), -9.0), (T("next+1.5"), 0.0)), lids=1.0, blinks=("next+0.25", "next+1.9"), mouth=0.15)
        fill(st, 0, (RX + 0.05, 1.9, 1.05), (RX + 0.55, 0.6, 1.40), 0.35, 6, WARM), fill(st, 1, (RX + 1.55, 1.3, 1.9), (RX + 0.55, 0.6, 1.4), 0.4, 7, COLD)
        gran(turn=-0.62, nod=0.36, tilt=-0.10, hold=0.25, mine=False, his=(V3((BEDX + 0.10, -0.03, 1.10)), V3((-0.72, 0.66, -0.10)), V3((-0.1, -0.2, -1))), face=dict(lids=1.0, smile=0.62))
        kw.update(minutes=1.0)
    elif w == "past":
        kw.update(minutes=1.0 + 0.10 * ease(t, T("isnt+0.9"), T("isnt+1.0")))
        fill(st, 0, (RX + 0.55, 0.4, 2.0), (RX - 0.42, 2.0, 1.7), 0.45, 11, WARM)
    elif w == "shadow":                                         # the first one of the new: the candle goes out, and she opens her eyes
        op = ease(t, T("new+0.42"), T("new+0.56"))
        gran(turn=-0.62, nod=0.36, tilt=-0.10, hold=0.25, mine=False, his=(V3((BEDX + 0.10, -0.03, 1.10)), V3((-0.72, 0.66, -0.10)), V3((-0.1, -0.2, -1))), face=dict(lids=1 - op, smile=0.62 + 0.25 * ease(t, T("new+0.9"), t1), look=(-0.20 * op, -0.02)))
        q = 1 - ease(t, T("first+0.05"), T("first+0.22"))        # the light goes
        fill(st, 0, (RX + 0.10, -0.15, 1.85), (BEDX, -0.65, 1.45), 0.45, 8.0 * q, WARM), fill(st, 1, (RX - 0.45, 0.85, 1.72), (BEDX, -0.6, 1.45), 0.30, 9 + 7 * (1 - q), COLD), fill(st, 2, (RX - 0.85, 0.35, 1.66), (RX - 1.72, -0.70, 1.45), 0.3, 3.0 * q, WARM)
        kw.update(minutes=2.0, candle=q, fire=0.02 + 0.98 * q)
    elif w == "again":
        kw.update(minutes=-11, full=False)
        fill(st, 0, (RX + 0.4, 0.4, 2.1), (BEDX, -0.4, 1.1), 0.7, 14, WARM), fill(st, 1, (RX - 0.80, 0.40, 1.68), (RX - 1.65, -0.35, 1.25), 0.3, 3.0, WARM)
    elif w == "ours":
        outside(1.0, dy=0.10)
        kw.update(minutes=-10, full=False, latch=ease(t, T("ours+0.45"), T("ours+0.62")))
        fill(st, 0, (RX + 0.2, -0.8, 2.1), (RX + 0.86, 2.3, 1.1), 0.6, 16, WARM)
    elif w == "last":
        op = lerp(t, (t0 + 0.02, 0.0), (t0 + 1.05, 96.0))
        kw.update(minutes=-10 + 0.2, full=False, latch=1.0, door=op, candle=1.0)
        tk = BI.talk(st.said2, t)
        up = ease(t, T("v3-0.35"), T("v3+0.45"))
        x, y = RX + 0.84, 3.26
        G.pose(x, y, 0.60, 0, bare=True, lean=0.05 + br, nod=lerp(t, (T("v3-0.35"), 0.50), (T("v3+0.45"), 0.04)), turn=0.0, tilt=0.09 * up, hands=(V3((x - 0.12, y - 0.10, 0.62)), V3((x + 0.12, y - 0.10, 0.62))), palms=(V3((1, 0, 0)), V3((-1, 0, 0))), fingers=(V3((0, 0, -1)), V3((0, 0, -1))))
        G.y.face(jaw=0.05 + 0.9 * tk, smile=lerp(t, (T("v3_e+0.15"), 0.0), (T("v3_e+0.9"), 0.85)), lids=max(0.12, 1 - blink("v3_e+0.35")), look=(0, 0.04))
        Hm = G.headm()
        l_, r_, _ = Hm.decompose()
        G.dress(True, tr((x, y, 0.0)) @ Matrix.Diagonal((1, 1, 1.22, 1)), tr(l_) @ r_.to_matrix().to_4x4() @ tr((0, 0.010, 0.068)) @ rot(-0.04, 4, "X"))
        st.cart.set(tr((x + 0.35, 4.6, 0)) @ rot(-0.45, 4, "Z"), 0)
        lantern(tr((x - 0.56, 3.85, 0.02)), 12 * ease(t, t0, t0 + 0.5))
        fill(st, 0, (RX + 0.62, 1.90, 0.95), (x, y, 1.40), 0.35, 9.0 * ease(t, t0 + 0.75, t0 + 1.20), WARM), fill(st, 1, (x + 0.9, 4.6, 2.3), (x, y, 1.3), 0.6, 30, COLD)
        if t > T("v3_e+1.62"):
            st.sc.view_settings.exposure = -10
    room.set(t, **kw)
    if w in ("made", "next", "shadow"):                          # everything holds still but the clock
        pass


def focus(st, f):
    from mathutils import Vector
    w, t0, t1, _ = shot(st.T, f["t"])
    c, T, t = f["cam"].translation, st.T, f["t"]
    HD = (BEDX, -0.62, 1.50)
    CK = (RX - 0.42, 1.99, 1.80)
    P = dict(hook=(0, 6.1 - 0.62 * (t - t0), 1.5), pull=(0.5, 9.2 - 0.8 * (t - t0), 0.7), call=(0, 3.8, 1.8), year=(0, 5.0 + 0.85 * (t - t0), 1.0), knock=(-2.2, 4.42, 1.45), souls=(0, 5.0, 0.9), offer=(0, 2.7, 1.32),
             gran=HD, ask=HD, ten=CK, hear=(RX + 1.1, 0.42, 1.45), wheel=(-0.4, 7.4 - 0.8 * (t - t0), 0.6), stop=(RX + 0.86, 2.4, 0.5), hand=(*HANDS, 0.92), stare=HD, close=CK, notyet=HD, bells=(0.5, 44, 9), twelve=CK, laugh=HD,
             letgo=(*HANDS, 0.92), made=HD, mother=(RX + 0.46, 0.15, 1.4), light=(RX + 0.86, 2.4, 0.1), next=(RX + 0.55, 0.52, 1.42), past=CK, shadow=HD, again=(BEDX, -0.2, 1.0), ours=(RX + 0.86, 2.35, 0.9), last=(RX + 0.84, 3.15, 1.4))[w]
    st.cam_o.data.dof.aperture_fstop = dict(hook=4.0, pull=2.8, call=2.8, year=4.0, wheel=2.8, souls=2.8, offer=2.8, ten=4.0, close=4.0, twelve=4.0, past=4.0, gran=4.0, again=4.0, stop=4.0, light=2.8, ours=4.0, mother=2.8, last=4.0, bells=8.0).get(w, 3.4)
    return max(0.2, (Vector(P) - c).length)


def movers(st):
    import breizh as Z
    mesh = lambda *r: [o for q in r for o in Z.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    pick = lambda q, *p: [o for o in mesh(q) if o.name.startswith(p)]    # noqa: E731
    y = st.gr.y
    out = dict(cloak=pick(st.ak.root, "ak_cloak", "ak_cape"), skull=pick(st.ak.root, "ak_skull"), akhat=mesh(st.ak.hat), akh0=[st.ak.hands[0].ob], akh1=[st.ak.hands[1].ob], cart=mesh(st.cart.root), lamp=mesh(st.lamp.root),
               grhead=pick(y.head, "y_yiayia", "y_scarf", "y_frill"), grbody=pick(y.root, "y_shawl", "y_dress"), gr0=mesh(*[q for q in (y.arms[0].u, y.arms[0].f, y.arms[0].h)]), gr1=mesh(*[q for q in (y.arms[1].u, y.arms[1].f, y.arms[1].h)]),
               grhat=mesh(st.gr.hat), grcloak=mesh(st.gr.cape), mine=mesh(st.mine.root), mo=mesh(st.mo.root), moh0=[st.mo.hands[0].ob], moh1=[st.mo.hands[1].ob], door=mesh(st.room.d))
    return out, ("b_mist", "z_rimes", "z_lh", "so_", "cart_straw", "ak_hair", "h_", "e_flame", "bd_quilt", "bd_pillow", "z_ground", "o_glass")


R_ = lambda x, y, z: (RX + x, y, z)    # noqa: E731
CLOCK = lambda a, b, n: [(a, *look(R_(-0.30, 0.95 - 0.02 * n, 1.70), R_(-0.42, 1.99, 1.79), 45 + n, "cut")), (b, *look(R_(-0.32, 1.06 - 0.02 * n, 1.72), R_(-0.42, 1.99, 1.795), 46 + n))]    # noqa: E731
CAMERA = [
    *ride("0.0", "a2-0.20", (0.42, -0.35, 0.92), (0.36, -0.10, 0.95), (0.02, 5.0, 1.42), (0.02, 3.6, 1.32), 31),
    *ride("a2-0.20", "a3-0.35", (1.55, 7.2, 1.02), (2.05, 6.55, 0.60), (0.20, 8.0, 0.98), (0.45, 7.65, 0.60), 28),
    ("a3-0.35", *look((0.42, 1.95, 0.72), (0.0, 3.9, 1.46), 30, "cut")), ("year-0.25", *look((0.36, 2.25, 0.90), (0.0, 3.9, 1.72), 34)),
    *ride("year-0.25", "door-0.30", (0.75, 1.0, 1.95), (0.70, 1.7, 1.90), (-0.10, 6.6, 1.10), (-0.10, 7.6, 1.10), 31),
    ("door-0.30", *look((-1.30, 5.55, 1.50), (-2.12, 4.40, 1.50), 38, "cut")), ("collecting-0.10", *look((-1.36, 5.45, 1.50), (-2.13, 4.40, 1.51), 39)),
    ("collecting-0.10", *look((0.95, 6.75, 1.95), (-0.10, 4.70, 0.92), 32, "cut")), ("then-0.35", *look((0.80, 6.45, 1.80), (-0.05, 4.75, 0.90), 34)),
    ("then-0.35", *look((0.10, 1.35, 1.50), (0.0, 3.1, 1.52), 31, "cut")), ("b1-0.45", *look((0.05, 1.62, 1.56), (0.0, 3.1, 1.48), 32)),
    ("b1-0.45", *look(R_(1.05, 1.30, 1.55), R_(-0.95, -0.42, 1.22), 30, "cut")), ("asking-0.45", *look(R_(0.62, 0.95, 1.50), R_(-1.05, -0.48, 1.30), 32)),
    ("asking-0.45", *look(R_(-0.30, 0.18, 1.50), R_(-1.20, -0.66, 1.47), 40, "cut")), ("b2-0.40", *look(R_(-0.38, 0.10, 1.50), R_(-1.20, -0.66, 1.47), 43)),
    *CLOCK("b2-0.40", "heard-0.10", 0),
    ("heard-0.10", *look(R_(1.10, 2.00, 1.46), R_(1.46, 0.45, 1.42), 36, "cut")), ("wheel-0.35", *look(R_(1.10, 1.92, 1.46), R_(1.46, 0.45, 1.43), 37)),
    *ride("wheel-0.35", "b3-0.30", (-1.80, 6.35, 0.46), (-1.80, 5.35, 0.42), (-0.30, 7.75, 0.66), (-0.30, 5.95, 0.60), 28),
    ("b3-0.30", *look(R_(0.42, -0.60, 1.30), R_(0.82, 2.3, 0.92), 31, "cut")), ("b4-0.35", *look(R_(0.50, -0.05, 1.05), R_(0.84, 2.3, 0.62), 32)),
    ("b4-0.35", *look(R_(-0.50, 0.42, 1.30), R_(-0.86, 0.03, 0.91), 37, "cut")), ("stared-0.30", *look(R_(-0.52, 0.40, 1.27), R_(-0.86, 0.03, 0.91), 38)),
    ("stared-0.30", *look(R_(-0.62, 0.35, 1.44), R_(-1.21, -0.66, 1.48), 45, "cut")), ("stared+0.85", *look(R_(-0.64, 0.31, 1.44), R_(-1.21, -0.66, 1.48), 46)),
    *CLOCK("stared+0.85", "v2-0.30", 3),
    ("v2-0.30", *look(R_(-0.72, 0.28, 1.44), R_(-1.21, -0.66, 1.49), 50, "cut")), ("b5-0.45", *look(R_(-0.76, 0.20, 1.44), R_(-1.21, -0.66, 1.49), 53)),
    ("b5-0.45", *look((-0.15, 17.0, 1.35), (0.50, 44.0, 9.0), 54, "cut")), ("midnight-0.25", *look((-0.10, 17.8, 1.45), (0.52, 44.0, 9.4), 62)),
    *CLOCK("midnight-0.25", "laughed-0.30", 5),
    ("laughed-0.30", *look(R_(-0.42, 0.16, 1.48), R_(-1.21, -0.66, 1.48), 42, "cut")), ("let-0.20", *look(R_(-0.45, 0.12, 1.48), R_(-1.21, -0.66, 1.49), 44)),
    ("let-0.20", *look(R_(-0.50, 0.42, 1.30), R_(-0.86, 0.03, 0.91), 37, "cut")), ("c1-0.50", *look(R_(-0.48, 0.46, 1.36), R_(-0.87, 0.02, 0.91), 36)),
    ("c1-0.50", *look(R_(-0.30, 0.18, 1.50), R_(-1.20, -0.60, 1.40), 38, "cut")), ("c2-0.35", *look(R_(0.10, 0.52, 1.52), R_(-1.12, -0.55, 1.32), 35)),
    ("c2-0.35", *look(R_(-0.15, -1.05, 1.50), R_(0.62, 1.4, 1.18), 32, "cut")), ("because-0.30", *look(R_(-0.10, -0.85, 1.48), R_(0.64, 1.4, 1.16), 33)),
    ("because-0.30", *look(R_(0.55, 0.70, 0.34), R_(0.86, 2.3, 0.34), 30, "cut")), ("c3-0.40", *look(R_(0.62, 1.05, 0.26), R_(0.86, 2.3, 0.20), 31)),
    ("c3-0.40", *look(R_(0.42, 1.72, 1.40), R_(0.56, 0.55, 1.42), 42, "cut")), ("isnt-0.30", *look(R_(0.44, 1.58, 1.41), R_(0.56, 0.55, 1.44), 45)),
    *CLOCK("isnt-0.30", "first-0.35", 1),
    ("first-0.35", *look(R_(-0.20, 0.24, 1.50), R_(-1.18, -0.60, 1.44), 40, "cut")), ("d1-0.50", *look(R_(-0.55, -0.02, 1.50), R_(-1.20, -0.64, 1.485), 44)),
    ("d1-0.50", *look(R_(1.05, 1.30, 1.55), R_(-0.95, -0.42, 1.14), 30, "cut")), ("something-0.45", *look(R_(0.70, 1.00, 1.50), R_(-1.02, -0.45, 1.12), 32)),
    ("something-0.45", *look(R_(0.42, -0.60, 1.34), R_(0.82, 2.3, 0.98), 31, "cut")), ("v3-0.85", *look(R_(0.52, -0.05, 1.28), R_(0.80, 2.3, 0.98), 32)),
    ("v3-0.85", *look(R_(0.66, 0.42, 1.30), R_(0.84, 3.05, 1.10), 33, "cut")), ("v3+0.10", *look(R_(0.72, 0.95, 1.32), R_(0.84, 3.05, 1.18), 34)), ("v3_e+0.6", *look(R_(0.78, 1.75, 1.37), R_(0.84, 3.1, 1.39), 41)), ("end", *look(R_(0.78, 1.87, 1.37), R_(0.84, 3.1, 1.40), 43)),
]

EP = dict(
    slug="ankou", look="ardoise", choices=[], build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    spoken={"Ankou": "Ahn-koo"},
    pairs=[("akh0", "cloak"), ("akh1", "cloak"), ("cloak", "cart"), ("cloak", "lamp"), ("lamp", "cart"), ("akhat", "cart"), ("mine", "gr0"), ("gr0", "grbody"), ("gr1", "grbody"), ("gr0", "gr1"), ("moh0", "moh1"), ("moh0", "mo"), ("moh1", "mo"),
           ("grhat", "akh0"), ("grhat", "akh1"), ("grcloak", "door"), ("grhat", "door"), ("grhat", "grhead", 0.06), ("lamp", "grcloak"), ("cloak", "door"), ("akhat", "door")],
    mix=[
        ("hollow_night", 0, "door-0.30", 0.45, dict(fade=0.05, fadein=0.02)), ("cart_creak", 0, "a2-0.20", 0.60, dict(loop=False, fade=0.05, fadein=0.02, start=1.8)), ("cart_creak", "a2-0.20", "a3-0.35", 1.00, dict(loop=False, fade=0.10, fadein=0.02, start=3.7)),
        ("cart_creak", "a3-0.35", "a3+1.1", 0.45, dict(loop=False, fade=0.7, fadein=0.02, start=2.0)), ("wool_coat", "call+1.0", "call+2.2", 0.25, dict(loop=False)), ("cart_creak", "year-0.25", "door-0.30", 0.75, dict(loop=False, fade=0.05, fadein=0.03, start=4.9)),
        ("bone_knock", "door-0.17", "door+0.75", 1.05, dict(loop=False, fadein=0.01, start=0.40)), ("hollow_night", "door-0.30", "b1-0.45", 0.38, dict(fade=0.10, fadein=0.03, start=5.0)), ("candle_flare", "collecting+0.10", "then-0.35", 0.22, dict(loop=False, fade=0.3, fadein=0.5, rate=1.25)),
        ("wool_coat", "then+0.05", "job+0.3", 0.55, dict(loop=False)),
        ("hearth", "b1-0.45", "wheel-0.35", 0.40, dict(fade=0.05, fadein=0.05)), ("kitchen_clock", "b1-0.45", "b2-0.40", 0.45, dict(fade=0.05, fadein=0.05)), ("old_sleep", "b1", "asking", 0.32, dict(loop=False, fade=0.3, start=0.7)),
        ("kitchen_clock", "b2-0.40", "heard-0.10", 1.00, dict(fade=0.05, fadein=0.02)), ("cart_creak", "heard-0.15", "wheel-0.35", 0.42, dict(loop=False, fade=0.05, fadein=0.5, start=1.8, lp=1100)), ("kitchen_clock", "heard-0.10", "wheel-0.35", 0.35, dict(fade=0.05, fadein=0.02, start=1.0)),
        ("cart_creak", "wheel-0.35", "b3-0.30", 1.10, dict(loop=False, fade=0.05, fadein=0.03, start=3.8)), ("hollow_night", "wheel-0.35", "b3-0.30", 0.35, dict(fade=0.05, fadein=0.03, start=3.0)),
        ("cart_creak", "b3-0.30", "stopped+0.40", 0.60, dict(loop=False, fade=0.08, fadein=0.03, start=5.2, lp=1500)), ("wood_bolt", "stopped+0.30", "stopped+1.0", 0.40, dict(loop=False, rate=0.7, lp=1500)),
        ("hearth", "b3-0.30", "b5-0.45", 0.26, dict(fade=0.05, fadein=0.05, start=3.0)), ("kitchen_clock", "stopped+0.6", "stared+0.85", 0.55, dict(fade=0.05, fadein=0.3)), ("wool_coat", "squeezed-0.15", "squeezed+0.7", 0.40, dict(loop=False)),
        ("kitchen_clock", "stared+0.85", "v2-0.30", 1.10, dict(fade=0.05, fadein=0.02)), ("kitchen_clock", "v2-0.30", "b5-0.45", 0.70, dict(fade=0.02, fadein=0.02, start=2.0)),
        ("midnight_bells", "b5-0.45", "midnight-0.25", 0.85, dict(loop=False, fade=0.10, fadein=0.02)), ("midnight_bells", "midnight-0.25", "c1-0.50", 0.42, dict(loop=False, fade=1.2, fadein=0.05, start=2.0, lp=1700)), ("church_bell", "midnight-0.05", "laughed", 0.60, dict(loop=False, fade=0.6, lp=2200)),
        ("gran_laugh", "laughed+0.35", "c1-0.50", 0.75, dict(loop=False, fade=0.6, fadein=0.03)), ("wool_coat", "let+0.10", "let+1.3", 0.35, dict(loop=False)),
        ("hearth", "laughed-0.30", "first+0.05", 0.30, dict(fade=0.05, fadein=0.05, start=1.0)), ("kitchen_clock", "c1-0.50", "isnt-0.30", 0.38, dict(fade=0.05, fadein=0.3)), ("inn_night", "c2-0.35", "first-0.35", 0.30, dict(fade=0.05, fadein=0.3)),
        ("kitchen_clock", "isnt-0.30", "first-0.35", 1.00, dict(fade=0.05, fadein=0.02, start=1.0)), ("lamp_out", "first-0.02", "first+1.3", 0.75, dict(loop=False, fadein=0.01)), ("hollow_night", "first+0.10", "d1-0.50", 0.42, dict(fade=0.05, fadein=0.6, start=2.0, lp=1400)),
        ("hearth", "d1-0.50", "v3-0.85", 0.36, dict(fade=0.05, fadein=0.05)), ("kitchen_clock", "d1-0.50", "v3-0.85", 0.55, dict(fade=0.05, fadein=0.05)), ("cart_creak", "something-0.75", "something+0.45", 0.55, dict(loop=False, fade=0.08, fadein=0.1, start=5.2, lp=1500)), ("wood_bolt", "something+0.35", "ours", 0.40, dict(loop=False, rate=0.7, lp=1500)),
        ("latch_door", "ours+0.40", "v3+0.25", 0.95, dict(loop=False, fade=0.3, fadein=0.02, start=0.70)), ("home_door", "v3-0.80", "v3+0.40", 0.70, dict(loop=False, fadein=0.05)), ("hollow_night", "v3-0.75", "end", 0.55, dict(fade=0.05, fadein=0.3, start=4.0)),
        ("wood_bolt", "v3_e+1.60", "end", 0.55, dict(loop=False, rate=0.75)),
    ],
    sound=dict(drone=[(0, 0.9), ("a2", 0.7), ("a3-0.3", 0.8), ("call+1.0", 1.2), ("year", 0.7), ("door", 0.5), ("collecting", 0.8), ("then", 1.0), ("job", 1.3), ("b1-0.45", 0.25), ("asking", 0.35), ("ten", 0.35), ("heard", 0.8), ("wheel", 1.0), ("stopped", 1.3), ("stopped+0.9", 0.8), ("squeezed", 0.7), ("v2", 0.9), ("bells-0.3", 0.2), ("midnight", 0.25),
                      ("laughed", 0.12), ("let+0.6", 0.10), ("c1", 0.12), ("made+1.0", 0.2), ("mother", 0.5), ("because", 1.0), ("next", 0.8), ("isnt", 0.9), ("first", 1.4), ("new+0.45", 1.8), ("d1-0.5", 0.4), ("something", 1.0), ("ours+0.5", 1.5), ("v3", 1.5), ("v3_e+0.9", 1.8), ("v3_e+1.60", 0.2), ("end", 0.2)],
               booms=[("call-0.12", 0.36), ("stopped+0.32", 0.52), ("because-0.28", 0.42), ("new+0.46", 0.66), ("something+0.42", 0.48), ("v3-0.55", 0.46), ("v3_e+1.62", 0.55)], heart=[("stopped+0.8", "bells-0.6"), ("because", "first")]),
    say=[
        dict(id="a1", text="In my village, nobody wants to be the last one to die before New Year's.", pre=0.35, post=0.35, marks={"nobody": "nobody", "last": "last", "before": "before"}),
        dict(id="a2", text="Because the last one has to pull the cart.", post=0.7, marks={"has": "has", "cart": "cart"}),
        dict(id="a3", text="They call him the Ankou. For one whole year, he goes from door to door, collecting the dead. Then somebody else gets the job.", post=0.7, marks={"call": "call", "year": "year", "door": "door", "collecting": "collecting", "then": "then", "job": "job"}),
        dict(id="b1", text="Last New Year's Eve, my grandmother was very sick. And all night long, she kept asking me the same thing.", post=0.35, marks={"grandmother": "grandmother", "sick": "sick", "asking": "asking"}),
        dict(id="v1", text="What time is it?", voice="mamm", post=0.9),
        dict(id="b2", text="At ten to midnight, we heard it. A wooden wheel, creaking up the road.", post=0.5, marks={"ten": "ten", "heard": "heard", "wheel": "wheel", "road": "road"}),
        dict(id="b3", text="And it stopped at our door.", post=1.1, marks={"stopped": "stopped"}),
        dict(id="b4", text="She squeezed my hand, and she stared at that clock.", post=0.4, marks={"squeezed": "squeezed", "stared": "stared"}),
        dict(id="v2", text="Not yet.", voice="mamm", post=1.2),
        dict(id="b5", text="Then the bells rang. Midnight. And she laughed... and she let go of my hand.", pre=0.3, post=1.3, marks={"bells": "bells", "midnight": "midnight", "laughed": "laughed", "let": "let"}),
        dict(id="c1", text="She'd made it. She wasn't the last one.", post=0.7, marks={"made": "made", "wasnt": "wasn't"}),
        dict(id="c2", text="But my mother was still staring at the door. Because the cart hadn't left.", post=0.7, marks={"mother": "mother", "staring": "staring", "because": "because"}),
        dict(id="c3", text="She comes from the next village over. And there, it isn't the last one of the old year. It's the first one of the new.", post=1.3, marks={"next": "next", "isnt": "isn't", "first": "first", "new": "new"}),
        dict(id="d1", text="Tonight is New Year's Eve again. And a minute ago, something stopped at our door.", post=1.3, marks={"again": "again", "something": "something", "ours": "our"}),
        dict(id="v3", text="What time is it?", voice="mamm2", post=2.0),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
