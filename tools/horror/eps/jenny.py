"""Nightmare Minutes EP48: That Isn't Grass. Don't Get the Ball. A told story, no gore, no child is touched or hurt on screen.
Folklore (docs/horror/SLATE.md, story 48): Jenny Greenteeth of the north of England, long green hair, sharp teeth, and her other name, which is simply the name of the
duckweed that closes over still water. The house, the ball that comes a little nearer every morning and the ninth floor are ours.
Two colours are allowed: her green and the red of the ball."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

BX, RX, TWX, TX, TZ, PZ, FZ, R0 = 40.0, 80.0, 140.0, 200.0, 0.50, -0.10, 0.16, 0.112      # as in mere.py
HB = (0.15, -8.02)                                              # where the ball floats in the first picture
FAR_ = (0.50, -9.45)                                            # where it lands
BR = (0.05, -8.75)                                              # where the brick goes in
EY = (0.12, -8.80)                                              # where she looks out
TUBB = (TX, 0.105)                                              # the ball in the bath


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


SHOTS = (("0", "b1-0.20", "hook"), ("b1-0.20", "b1b-0.15", "house"), ("b1b-0.15", "b2-0.15", "lawn"), ("b2-0.15", "b3-0.15", "leaf"), ("b3-0.15", "mid-0.35", "kick"), ("mid-0.35", "ran+0.35", "land"), ("ran+0.35", "b4-0.10", "run"),
         ("b4-0.10", "b5-0.10", "catch"), ("b5-0.10", "threw-0.05", "brick"), ("threw-0.05", "o1-0.10", "splash"), ("o1-0.10", "o1b-0.10", "ted1"), ("o1b-0.10", "c1-0.20", "sink"), ("c1-0.20", "c2-0.15", "morn"), ("c2-0.15", "again-0.10", "laugh"),
         ("again-0.10", "d1-0.20", "plop"), ("d1-0.20", "d1b-0.12", "path"), ("d1b-0.12", "d1c-0.12", "step"), ("d1c-0.12", "d2-0.20", "kitchen"), ("d2-0.20", "o2-0.10", "told"), ("o2-0.10", "o2b-0.10", "ted2"), ("o2b-0.10", "sleeps+0.15", "eyes"),
         ("sleeps+0.15", "e1-0.20", "window"), ("e1-0.20", "e1_e+0.10", "bed"), ("e1_e+0.10", "e2-0.10", "fingers"), ("e2-0.10", "road-0.45", "grab"), ("road-0.45", "f1-0.20", "truck"), ("f1-0.20", "f2-0.20", "tower"),
         ("f2-0.20", "k1-0.10", "hall"), ("k1-0.10", "k1_e+0.05", "tub"), ("k1_e+0.05", "end", "grin"))
GARDEN = ("hook", "house", "lawn", "leaf", "kick", "land", "run", "catch", "brick", "splash", "ted1", "sink", "morn", "laugh", "plop", "path", "step", "kitchen", "told", "ted2", "eyes", "window")
LIVE = ("hook", "lawn", "leaf", "land", "run", "catch", "splash", "ted1", "sink", "laugh", "plop", "eyes", "window", "morn", "brick", "told", "ted2")      # the green moves
DAY = ("hook", "house", "lawn", "leaf", "kick", "land", "run", "catch", "brick", "splash", "ted1", "sink")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)), (SHOTS[-1][2], T(SHOTS[-1][0]), T("end")))


def build(st):
    import bpy
    import birch as BI
    import nightcar as NC
    import nstage
    import mere as M
    sf = nstage.load_sf()
    rng = random.Random(4)
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 900
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives
    lp, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.gar, st.bed, st.road, st.tower, st.bath = M.Garden(m, rng, sc), M.Bedroom(m, random.Random(2)), M.Road(m, random.Random(2)), M.Tower(m, random.Random(4)), M.Bath(m, random.Random(4))
    st.weed, st.ball, st.spl = M.green(m), M.Ball(m), M.Splash(m, *BR)
    st.sam, st.ted, st.girl, st.jen, st.grin = M.Sam(m), M.ted(m), M.girl(m), M.Jenny(m), M.Grin(m)
    st.leaf, st.brick = M.leaf(m), M.bx("a_brick", (0, 0, 0), (0.215, 0.102, 0.065), m["onebrick"], None, 0.006)
    st.hs, st.hg = M.cuff("samh", m, 1, "hood2"), M.cuff("girlh", m, 1, "pj")
    st.hr, st.hl = M.cuff("myr", m, 1, "grey"), M.cuff("myl", m, -1, "grey")
    st.truck = NC.Pickup(NC.mats(), sc)
    st.truckobs = [o for o in M.fam(st.truck.root) if o.type != "EMPTY"]
    st.trails = dict(
        morn=M.trail("tr_m", [(0.42, -7.20, 0.013), (0.30, -7.00, 0.013), (0.20, -6.78, 0.013)], 0.050, m, 3),
        path=M.trail("tr_p", [(0.20, -7.10, 0.013), (0.24, -6.0, 0.013), (0.02, -4.9, 0.013), (-0.12, -3.9, 0.013), (-0.02, -3.1, 0.013)], 0.050, m, 5),
        step=M.trail("tr_s", [(0.16, -4.9, 0.013), (0.02, -3.2, 0.013), (0.16, -1.8, 0.013), (0.10, -0.50, 0.013)], 0.050, m, 6),
        kitchen=M.trail("tr_k", [(0.06, 0.12, FZ + 0.001), (0.02, 0.42, FZ + 0.001), (0.16, 0.80, FZ + 0.001), (0.10, 1.10, FZ + 0.001)], 0.045, m, 7),
        bed=M.trail("tr_b", [(BX - 1.05, -2.2, 0.001), (BX - 0.60, -1.50, 0.001), (BX - 0.05, -0.95, 0.010), (BX + 0.12, -0.50, 0.010)], 0.048, m, 8),
        hall=M.trail("tr_h", [(TX - 0.45, -5.6, 0.001), (TX - 0.20, -4.4, 0.001), (TX - 0.36, -3.2, 0.001), (TX - 0.20, -2.2, 0.001), (TX - 0.24, -1.1, 0.001), (TX - 0.10, -0.55, 0.001)], 0.045, m, 9))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.says = BI.words(EP["slug"], ("o1", "o1b", "o2", "o2b", "k1"))
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transparent_max_bounces = 24
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import birch as BI
    import mere as M
    import numpy as np
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u, e = t - t0, (t - t0) / max(0.01, t1 - t0)
    M4 = f["cam"]
    CM = M4.to_3x3()
    L = lambda x, y, z: M4 @ V3((x, y, z))                      # a point before my eyes: right, up, back  # noqa: E731
    Dv = lambda x, y, z: CM @ V3((x, y, z))                     # noqa: E731
    sz = lambda k: Matrix.Scale(k, 4)                           # noqa: E731
    blink = 1 - max(0.0, 1 - abs((t % 3.7) - 1.9) / 0.09)
    away = M.FAR
    # ------------------------------------------------ light
    warm, cool, white = (1.0, 0.82, 0.60), (0.62, 0.80, 1.0), (1.0, 0.97, 0.92)
    if w in DAY:
        st.sky((0.66, 0.74, 0.76), (0.34, 0.46, 0.58), 1.0), BI.mist((0.46, 0.55, 0.55))
        d, en, hue, ang, exp, amb = (0.35, 0.55, -0.75), 3.4, (1.0, 0.96, 0.88), 0.05, 0.35, 2.0
    elif w in ("morn", "laugh", "plop"):
        st.sky((0.84, 0.72, 0.56), (0.40, 0.52, 0.62), 1.0), BI.mist((0.58, 0.55, 0.46))
        d, en, hue, ang, exp, amb = (0.62, 0.50, -0.42), 4.6, (1.0, 0.80, 0.56), 0.03, 0.35, 1.7
    elif w in ("path", "step", "kitchen", "told", "ted2"):
        st.sky((0.58, 0.64, 0.66), (0.36, 0.42, 0.48), 1.0), BI.mist((0.42, 0.48, 0.48))
        d, en, hue, ang, exp, amb = (0.30, 0.45, -0.80), 1.5, (0.90, 0.95, 1.0), 0.20, 0.45, 2.1
    elif w in ("eyes", "window", "bed", "fingers", "grab", "truck"):
        st.sky((0.050, 0.082, 0.135), (0.010, 0.018, 0.045), 1.0), BI.mist((0.035, 0.055, 0.085))
        d, en, hue, ang, exp, amb = (0.35, 0.30, -0.85), 2.4, (0.58, 0.74, 1.0), 0.02, 0.80, 2.3
        if w in ("bed", "fingers", "grab"):
            en, amb = 0.3, 1.9
    elif w == "tower":
        st.sky((0.72, 0.76, 0.76), (0.38, 0.48, 0.58), 1.0), BI.mist((0.52, 0.58, 0.60))
        d, en, hue, ang, exp, amb = (0.45, 0.60, -0.65), 2.2, (1.0, 0.92, 0.80), 0.05, 0.10, 1.3
    else:                                                       # the flat this morning
        st.sky((0.60, 0.66, 0.68), (0.40, 0.48, 0.56), 1.0), BI.mist((0.40, 0.46, 0.46))
        d, en, hue, ang, exp, amb = (0.3, 0.4, -0.85), 0.4, (1, 1, 1), 0.1, 0.35, 1.2
    st.amb.default_value = amb
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = en, hue, ang
    st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = exp
    for k in range(4):
        fill(st, k, (0, 0, -300), (0, 0, -301), 1.0, 0.0, (1, 1, 1))

    def lit(p, off, size, e_, col, k=0):
        fill(st, k, tuple(V3(p) + V3(off)), p, size, e_, col)
    # ------------------------------------------------ everything away, then what this shot needs
    for q in (st.sam, st.ted, st.girl):
        q.hide()
    st.jen.set(None), st.grin.set(None), st.ball.set(None), st.spl.set(None)
    st.leaf.matrix_world = st.brick.matrix_world = away
    for h in (st.hs, st.hg, st.hr, st.hl, *st.jen.hand.values()):
        h.place()
    for k, q in st.trails.items():
        M.show(M.fam(q), k == w or (k == "bed" and w in ("grab",)) or (k == "hall" and w in ("tub",)))
    M.show(st.truckobs, w == "truck")
    st.truck.root.matrix_world = away
    st.truck.lights(0.0)
    st.gar.lamp.hide_render = w not in ("eyes", "window")
    st.gar.set(1.0 if w in ("house", "lawn", "kick", "land", "run", "catch", "ted1") else 0.0)
    ho, wv = [], []                                             # holes in the green; what makes it rise and fall

    def ring(c, s, a):
        """s seconds ago something touched the water at c."""
        if s <= 0 or s > 4:
            return
        def g(P):
            r = np.sqrt(((P - c) ** 2).sum(1))
            return a * math.exp(-1.0 * s) * np.exp(-((r - 0.50 * s) / 0.20) ** 2) * np.cos((r - 0.50 * s) * 26)
        wv.append(g)

    def float_(c, s=9.0, roll=0.6, dz=0.0, wet=False):
        """The ball on the water, s seconds after it came down."""
        bob = 0.030 * math.exp(-1.6 * s) * C(9.0 * s) + 0.003 * S(1.7 * t)
        st.ball.set(tr((c[0], c[1], PZ + 0.086 + bob + dz)) @ rot(roll + 0.05 * S(1.1 * t), 4, "Y") @ rot(0.4 + 0.04 * S(1.4 * t), 4, "X"), wet)
        ho.append((c[0], c[1], 0.058 if dz > -0.03 else max(0.0, 0.100 + 0.35 * dz)))

    def claw(side, x, y, up, close, k=1.0, turn=0.0):
        """One of her hands out of the green, palm towards the shore. up: height of the wrist over the water."""
        h = st.jen.hand[side]
        s = -1 if side == "l" else 1
        F = rot(turn, 3, "Z") @ V3((-s * (0.10 + 0.38 * close), 0.10 + 0.30 * close, 0.98))
        h.set(tuple(0.08 + (0.30 + 0.05 * j) * close + 0.05 * S(1.3 * t + j) for j in range(4)), 0.10 + 0.25 * close)
        h.place(G(V3((x, y, PZ + up)), F, rot(turn, 3, "Z") @ V3((-s * 0.30, 0.95, 0.0))) @ sz(k))
        if up > -0.24:
            ho.append((x, y + 0.004, 0.036))

    def sams(Mx, side, p, F, n):
        """Sam's hand at p, in his own frame."""
        R = Mx.to_3x3().normalized()
        return G(Mx @ V3(p), R @ V3(F), R @ V3(n))

    def holding(x, y, turn, c=(0.0, -0.285, 0.93), z=0.0, lean=0.0, over=0.0, **kw):
        """Sam with the ball between his hands; c: its middle, in his frame."""
        Mx = tr((x, y, z)) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ sz(st.sam.k)
        r = R0 / st.sam.k
        hh = []
        for s in (-1, 1):
            a, b = V3((s * (r + 0.040), 0.075, -0.045)), V3((s * (r + 0.036), 0.025, -0.115))      # before him; over his head
            hh.append(sams(Mx, s, V3(c) + a.lerp(b, over), V3((-s * 0.06, -0.86, 0.42)).lerp(V3((-s * 0.05, -0.18, 0.98)), over), (-s, 0.0, 0.10)))
        st.sam.stand(x, y, turn, z, hands=tuple(hh), lean=lean, **kw)
        for h_ in st.sam.g.hands:
            h_.set((0.26, 0.28, 0.30, 0.34), 0.20)
        st.ball.set(tr(Mx @ V3(c)) @ rot(turn + 0.5, 4, "Z") @ rot(0.5, 4, "Y"))
    # ------------------------------------------------ the shots
    if w == "hook":
        float_(HB, roll=0.55)
        q = ease(t, 0.0, T("a1_e") - 0.25)
        away_ = ease(t, T("a2") + 0.15, T("a2") + 0.75)
        tip = V3((HB[0] + 0.050 + 0.02 * away_, HB[1] + 0.128 + 0.115 * (1 - q) + 0.05 * away_, PZ + 0.135 + 0.01 * S(5 * t)))
        F = V3((-0.20, -0.93, -0.30)).normalized()
        st.hs.set((0.10, 0.14, 0.18, 0.24), 0.10)
        st.hs.place(G(tip - F * 0.128, F, V3((-0.15, 0.30, -0.93))) @ sz(0.78))
        up = -0.34 + 0.40 * ease(t, T("a2") - 0.55, T("a2") + 0.95)
        cl = ease(t, T("a2") + 0.45, T("a2_e") + 0.25)
        claw("l", HB[0] - 0.170, HB[1] - 0.165, up, cl), claw("r", HB[0] + 0.180, HB[1] - 0.185, up - 0.020, cl)
        lit((HB[0], HB[1], 0.1), (0.8, 0.9, 0.9), 0.7, 9, white, 0)
    if w == "house":
        go = max(0.0, u - 1.0)
        y = -0.30 - 1.25 * max(0.0, go - 0.2)
        holding(0.0, y, 0.0, z=M.FZ - 0.02 if y > -0.50 else max(0.012, M.FZ - 0.02 - (-0.50 - y) * 0.9), step=1.25 * go if go > 0.2 else None, face=dict(smile=0.7, lids=blink, nod=0.02))
        st.gar.set(0.15 + 0.85 * ease(u, 0.25, 0.95))
        lit((0, y - 0.1, 0.8), (0.9, -2.0, 0.8), 1.2, 36, white, 0)
    if w == "lawn":
        holding(-0.20, -6.35 - 0.35 * ease(u, 0, 1.6), 0.0, z=0.012, step=0.9 + 0.35 * ease(u, 0, 1.6) if u < 1.6 else None, face=dict(smile=0.6, lids=blink))
        lit((-0.2, -6.5, 0.8), (1.4, 1.8, 1.0), 1.0, 30, white, 0)
    if w == "leaf":                                             # one leaf comes down, and the whole lawn feels it
        hit = t0 + 1.25
        c = (0.16, -8.62)
        q = min(1.0, u / 1.25)
        sw = (1 - q) * 0.30
        z = PZ + 0.012 + 0.95 * (1 - q) ** 1.1
        st.leaf.matrix_world = tr((c[0] + sw * S(6.2 * u), c[1] + 0.4 * sw * C(4 * u), z + (0.005 * S(8 * (t - hit)) * math.exp(-1.2 * (t - hit)) if q >= 1 else 0))) @ rot(0.8 + 1.2 * q, 4, "Z") @ rot(1.1 * S(6.2 * u + 0.8) * (1 - q), 4, "Y") @ rot(0.5 * C(5 * u) * (1 - q), 4, "X")
        ring(c, t - hit, 0.011), ring(c, t - hit - 0.45, 0.007)
    if w == "kick":
        k0 = T("kick") + 0.10
        s = t - k0
        a = path(t, (k0 - 0.62, 0.0), (k0 - 0.26, 0.75), (k0 + 0.10, -1.05), (k0 + 0.60, 0.0))
        run = min(0.0, s + 0.45)
        y = -4.32 - 1.3 * run * -1 * -1 if False else -4.32 + 1.25 * -run
        Mx = tr((0.0, y, 0.012)) @ sz(st.sam.k)
        sw = 0.5 * S(8 * t) if s < -0.4 else 1.0
        st.sam.stand(-0.06, y, 0.0, 0.012, step=1.25 * run if s < -0.62 else None, lean=-0.10 * ease(t, k0 - 0.4, k0) + 0.10 * ease(t, k0 + 0.1, k0 + 0.5), face=dict(smile=0.8, jaw=0.15, lids=blink, nod=0.10 * (s < 0)),
                     hands=(sams(Mx, -1, (-0.42, -0.16 * sw, 0.98), (-0.55, -0.45, -0.70), (0.5, 0, -0.5)), sams(Mx, 1, (0.40, 0.16 * sw, 1.0), (0.55, 0.40, -0.70), (-0.5, 0, -0.5))))
        if s > -0.62:
            st.sam.g.legs[1].rotation_euler.x = a
        if s < 0:
            p, rr = V3((0.02, -4.66, 0.012 + R0)), 0.0
        else:
            q = min(1.3, s / 0.95)
            p, rr = V3((0.02 + 0.10 * q, -4.66 - 4.4 * q, 0.12 + 5.9 * q * (1 - q) * 0.95)), -9 * s
        st.ball.set(tr(p) @ rot(rr, 4, "X") @ rot(0.5, 4, "Y"))
        lit((0, -4.4, 0.8), (1.0, -1.5, 0.6), 0.9, 17, white, 0)
    if w == "land":
        hit = T("mid") + 0.02
        s = t - hit
        if s < 0:
            q = 1 + s / 0.62
            st.ball.set(tr((FAR_[0] - 0.35 * (1 - q), FAR_[1] + 2.9 * (1 - q), PZ + 0.09 + 1.7 * (1 - q) + 1.9 * q * (1 - q))) @ rot(-9 * s, 4, "X"))
        else:
            float_(FAR_, s)
            ring(FAR_, s, 0.022), ring(FAR_, s - 0.4, 0.012)
    if w == "run":
        y = -4.45 - 2.05 * e                                    # he gets as far as the gap in the wall
        st.sam.stand(-0.26 + 0.12 * e, y, 0.0, 0.012, lean=0.13, step=2.05 * e * 0.9, face=dict(smile=0.7), hands=(None, None))
        float_(FAR_)
    if w == "catch":
        c0 = T("caught") + 0.02
        q, bk = ease(t, c0 - 0.42, c0 + 0.02), ease(t, c0 + 0.02, c0 + 0.32)
        y = -6.55 - 0.52 * q + 0.17 * bk
        grip_ = V3((0.0, y + 0.30 + 0.03 * bk, 1.02 + 0.02 * bk))
        F = V3((0.10, -0.90, -0.30)).normalized()
        TM = tr((0.34, y + 0.84, 0.012)) @ rot(-0.34, 4, "Z")
        st.ted.pose(TM, drop=0.05, lean=0.20 - 0.06 * bk, feet=((-0.12, -0.12, 0, 0), (0.12, 0.16, 0, 0)), nod=0.24, hands=(G(grip_ - F * 0.075 + V3((0, 0, 0.012)), F, V3((-0.70, 0.10, -0.60))), None))
        st.ted.hands[0].set((0.85, 0.90, 0.95, 1.0), 0.75), st.ted.look(0, -14, 0.9, 0.1)
        Mx = tr((0.0, y, 0.012)) @ rot(0.24 - 0.40 * bk, 4, "X") @ sz(st.sam.k)
        fl = bk * (1 - 0.6 * ease(t, c0 + 0.5, c0 + 1.2))
        st.sam.stand(0.0, y, 0.0, 0.012, lean=0.24 - 0.40 * bk, pull=tuple(grip_) if t > c0 - 0.06 else None, face=dict(smile=0.5 - 0.6 * bk, jaw=0.45 * fl, lids=1.0 + 0.1 * fl, nod=-0.10 * fl, gaze=(0, -6 * (1 - fl))),
                     hands=(sams(Mx, -1, (-0.32 - 0.12 * fl, -0.30, 1.05 + 0.25 * fl), (-0.45, -0.80, 0.25), (0.2, -0.2, -0.95)), sams(Mx, 1, (0.32 + 0.12 * fl, -0.30, 1.05 + 0.25 * fl), (0.45, -0.80, 0.25), (-0.2, -0.2, -0.95))))
        st.sam.g.legs[1].rotation_euler.x = -0.75 * bk
        lit((0, y - 0.1, 0.95), (0.9, -1.4, 0.7), 0.8, 16, white, 0)
    if w == "brick":                                            # one loose brick on the wall, his hand
        q = ease(t, T("brick") - 0.42, T("brick") - 0.08)
        up = ease(t, T("brick") + 0.02, T("brick") + 0.55)
        b = V3((0.92 - 0.10 * up, -6.62 - 0.10 * up, M.WH + 0.040 + 0.36 * up))
        st.brick.matrix_world = tr(b) @ rot(0.25 + 0.3 * up, 4, "Z") @ rot(-0.35 * up, 4, "Y")
        F = (st.brick.matrix_world.to_3x3() @ V3((0.10, -0.55, -0.82))).normalized()
        n = (st.brick.matrix_world.to_3x3() @ V3((0.0, -0.82, -0.55))) * 1.0
        h = b + V3((0.0, 0.092, 0.078)) + V3((0.0, 0.20, 0.22)) * (1 - q)
        TM = tr((1.02, -5.98, 0.012)) @ rot(0.12, 4, "Z")
        st.ted.pose(TM, lean=0.24 - 0.14 * up, nod=0.30, hands=(G(h, F, n), None))
        st.ted.hands[0].set((0.45, 0.48, 0.50, 0.52), 0.55), st.ted.look(0, -14, 0.8, 0.0)
        lit(tuple(b), (0.5, -1.0, 0.7), 0.6, 9, white, 0)
    if w == "splash":
        hit = T("threw") + 0.42
        s = t - hit
        float_(FAR_, max(0.0, s - 0.9) if s > 0.9 else 9.0)
        if s < 0:
            q = 1 + s / 0.55
            st.brick.matrix_world = tr((BR[0] + 0.55 * (1 - q), BR[1] + 1.9 * (1 - q), PZ + 1.35 * (1 - q) + 1.3 * q * (1 - q))) @ rot(5 * s, 4, "X") @ rot(2 * s, 4, "Z")
        else:
            st.spl.set(s)
            r = 0.43 * min(1.0, s / 0.16) ** 0.6 if s < 0.55 else 0.43 * (1 - ease(s, 0.55, 2.75))
            r = max(0.0, r)
            ho.append((BR[0], BR[1], r))
            ring(BR, s, 0.045), ring(BR, s - 0.35, 0.030), ring(BR, s - 0.75, 0.018)
    if w in ("ted1", "ted2", "told"):
        jaw = BI.talk(st.says, t)
        if w == "ted1":
            TM = tr((-0.10, -6.35, 0.012)) @ rot(0.12, 4, "Z")
            q = ease(t, T("pond") - 0.55, T("pond") - 0.05)
            st.ted.pose(TM, nod=0.10 - 0.05 * q, turn=-0.05, tilt=0.03, hands=(None, None), lean=0.04)
            st.ted.look(5 * (1 - q), -9 * (1 - q) + 1 * q, 0.80 * blink, 0.85 * jaw)
            st.sam.stand(0.30, -6.66, -0.15, 0.012, head=0.10, face=dict(lids=blink, smile=-0.05, yaw=-0.45, nod=-0.26, gaze=(-12, 10)))
            float_(FAR_)
            lit((-0.10, -6.5, 1.55), (0.75, -1.0, 0.15), 0.6, 10, white, 0)
        else:
            TM = tr((0.0, -6.22, 0.012)) @ rot(PI, 4, "Z")
            q = ease(t, T("d2_e") - 0.55, T("d2_e") + 0.10) if w == "told" else 1.0
            down = 1 - q
            st.ted.pose(TM, nod=0.20 * down - 0.05 * q * (w == "told"), turn=0.03, hands=(None, None), lean=0.03)
            st.ted.look(0 if w == "ted2" else 5 * q, -16 * down + (14 * q if w == "told" else 0), (0.78 + 0.16 * q) * blink, 0.85 * jaw)
            lit((0.0, -6.05, 1.55), (0.75, 1.0, 0.10), 0.6, 11, white, 0)
            if w == "told":
                b = L(0.0, -0.185, -0.560)
                st.ball.set(tr(b) @ rot(0.6, 4, "Y") @ rot(0.4 + 0.02 * S(2 * t), 4, "X"), True)
                for h, s in ((st.hr, 1), (st.hl, -1)):
                    h.set((0.34, 0.38, 0.42, 0.46), 0.30)
                    h.place(G(b + Dv(s * 0.128, -0.052, 0.080), Dv(-s * 0.16, 0.40, -0.88), Dv(-s * 0.98, 0.02, -0.10)) @ sz(0.92))
                lit(tuple(b), (-0.4, 0.75, 0.55), 0.5, 3.0, white, 1)
    if w == "sink":                                             # and whatever goes in
        a, g_, dn = T("o1b") + 0.10, T("belongs") - 0.10, T("belongs") + 0.42
        up = -0.34 + 0.37 * ease(t, a, g_)
        cl = ease(t, a + 0.35, g_ + 0.15)
        dz = -0.30 * ease(t, dn, dn + 0.60) - 0.02 * ease(t, g_, dn)
        if dz > -0.20:
            float_(FAR_, dz=dz)
        else:
            ho.append((FAR_[0], FAR_[1], 0.10 * (1 - ease(t, dn + 0.35, dn + 1.5))))
        claw("l", FAR_[0] - 0.178, FAR_[1] - 0.100, up + dz * 1.4, cl, turn=0.25), claw("r", FAR_[0] + 0.183, FAR_[1] - 0.090, up + dz * 1.4, cl, turn=-0.25)
        ring(FAR_, t - dn - 0.25, 0.016), ring(FAR_, t - dn - 0.7, 0.010)
        lit((FAR_[0], FAR_[1], 0.05), (0.8, 0.7, 0.8), 0.6, 7, white, 0)
    if w == "morn":
        st.ball.set(tr((0.20, -6.72, 0.013 + R0)) @ rot(0.7, 4, "Y") @ rot(0.9, 4, "X"), True)
        lit((0.2, -6.7, 0.15), (-0.6, 0.7, 0.6), 0.5, 5, white, 0)
    if w == "laugh":
        lf = ease(t, T("play") - 0.2, T("play") + 0.35)
        sh = S(2 * PI * 3.4 * t)
        up = ease(t, T("again") - 1.05, T("again") - 0.45)
        c = tuple(np.array((0, -0.285, 0.93)) * (1 - up) + np.array((0, -0.10, 1.74)) * up + np.array((0, -1.0, 0)) * up * (1 - up))
        holding(0.02, -6.92, 0.0, over=up, c=c, z=0.012 + 0.006 * max(0, sh) * (1 - up), lean=0.02 * sh * (1 - up) - 0.10 * up, face=dict(smile=1.0, jaw=0.30 + 0.12 * sh * (1 - up), lids=0.70 + 0.2 * up, nod=-0.05 - 0.04 * sh * (1 - up), tilt=0.05 * lf))
        lit((0, -7.0, 0.95), (0.8, -1.1, 0.4), 0.6, 9, white, 0)
    if w == "plop":                                             # something under the green goes to meet it
        hit = T("again") + 0.55
        c = (0.32, -9.05)
        s = t - hit
        if s < 0:
            q = 1 + s / 0.65
            st.ball.set(tr((c[0] - 0.25 * (1 - q), c[1] + 2.4 * (1 - q), PZ + 0.09 + 1.6 * (1 - q) + 1.7 * q * (1 - q))) @ rot(-9 * s, 4, "X"), True)
        else:
            float_(c, s, wet=True)
            ring(c, s, 0.022), ring(c, s - 0.4, 0.012)
        b = V3((-0.95, -10.35, 0)).lerp(V3((c[0] - 0.16, c[1] - 0.24, 0)), ease(t, hit + 0.05, t1 + 0.35))
        on = ease(t, hit + 0.0, hit + 0.5)
        wv.append(lambda P: 0.050 * on * np.exp(-(((P[:, 0] - b.x) / 0.17) ** 2 + ((P[:, 1] - b.y) / 0.17) ** 2)) + 0.012 * on * np.exp(-(((P[:, 0] - b.x + 0.25) / 0.34) ** 2 + ((P[:, 1] - b.y + 0.38) / 0.34) ** 2)))
    if w == "path":
        st.ball.set(tr((-0.02, -3.02, 0.013 + R0)) @ rot(0.6, 4, "Y") @ rot(0.4, 4, "X"), True)
    if w == "step":
        st.ball.set(tr((0.12, -0.26, FZ - 0.018 + R0)) @ rot(-0.5, 4, "Y") @ rot(0.6, 4, "X"), True)
        lit((0.1, -0.3, 0.3), (0.8, -1.0, 0.8), 0.6, 8, white, 0)
    if w == "kitchen":
        st.ball.set(tr((0.10, 1.14, FZ + 0.001 + R0)) @ rot(0.5, 4, "Y") @ rot(-0.4, 4, "X"), True)
        lit((0.1, 1.2, 0.3), (1.7, -0.7, 1.5), 0.9, 30, (0.90, 0.96, 1.0), 0), lit((0.0, 0.8, 0.5), (-0.6, 2.2, 1.7), 1.0, 26, white, 1), lit((0.36, 0.2, 1.5), (0.5, 1.2, 0.2), 0.5, 5, white, 2)
    if w in ("eyes", "window"):
        q = 1.0 if w == "window" else ease(t, t0 + 0.05, t0 + 1.15)
        z = PZ - 0.115 + 0.148 * q
        g = ease(t, t0 + 0.95, t0 + 1.35) if w == "eyes" else 1.0
        st.jen.set(tr((EY[0], EY[1], z)) @ rot(PI, 4, "Z") @ rot(0.10 * g, 4, "X"), look=(2 * S(1.1 * t), 2 + 9 * g), lids=0.45 + 0.45 * ease(t, t0 + 0.35, t0 + 0.95) if w == "eyes" else 0.9)
        ho.append((EY[0], EY[1] - 0.055, 0.135 * ease(z, PZ - 0.10, PZ + 0.03)))
        ring(EY, u + 0.2 if w == "eyes" else 9, 0.010)
        if w == "eyes":
            lit((EY[0], EY[1] + 0.1, 0.0), (0.75, 0.75, 0.55), 0.35, 8, (0.62, 1.0, 0.74), 0), lit((EY[0], EY[1], 0.05), (-0.8, -0.7, 0.8), 0.5, 16, cool, 1)
        else:
            lit((EY[0], EY[1], 0.05), (-0.7, 0.9, 0.9), 0.5, 14, cool, 1), lit((1.2, 0, 2.2), (-2.0, -5.0, 2.5), 2.5, 260, cool, 0)
    if w in ("bed", "fingers", "grab"):
        X0 = BX
        st.bed.set(yaw=0.55 if w != "fingers" else 0.2)
        b = V3((X0 + 0.12, -0.46, 0.008 + R0))
        lit((X0, 0.6, 0.5), (-1.55, 0.9, 1.25), 0.6, 40, (0.55, 0.76, 1.0), 0)
        if w == "bed":
            st.ball.set(tr(b) @ rot(0.6, 4, "Y") @ rot(0.5, 4, "X"), True)
            lit((X0, -0.2, 0.4), (1.1, -1.1, 0.9), 0.5, 9, warm, 1)
        if w == "fingers":                                      # from the other side of the foot board
            h = st.jen.hand["r"]
            q = ease(u, 0.10, 0.75)
            cl = tuple(ease(u, 0.66 + 0.15 * j, 0.90 + 0.15 * j) for j in range(4))
            dn = ease(u, 0.98, 1.42)                            # first over the edge, then down onto it: never through the board
            h.set(tuple(0.10 + 0.56 * c for c in cl), 0.15 + 0.2 * cl[0])
            h.place(G(V3((X0 + 0.10, -0.062 - 0.028 * (1 - dn), 0.622 + 0.048 * (1 - dn) - 0.485 * (1 - q))), V3((-0.12, 0.04 + 0.28 * dn, 0.96)), V3((0.05, 0.98, -0.10))) @ sz(1.15))
            lit((X0 + 0.1, 0.0, 0.75), (0.65, 0.65, 0.45), 0.35, 13, (0.72, 1.0, 0.82), 1), lit((X0, -2.2, 1.0), (0.9, 1.3, 0.9), 0.8, 9, cool, 2)
        if w == "grab":
            q, up = ease(t, t0 + 0.02, t0 + 0.42), ease(t, t0 + 0.45, t0 + 1.05)
            c = b.lerp(L(0.0, -0.16, -0.50), up)
            st.ball.set(tr(c) @ rot(0.6, 4, "Y") @ rot(0.5, 4, "X"), True)
            for h, s in ((st.hr, 1), (st.hl, -1)):
                h.set((0.34, 0.38, 0.42, 0.46), 0.30)
                far = 1 - q
                h.place(G(c + Dv(s * (0.128 + 0.10 * far), -0.050 - 0.18 * far, 0.082 + 0.16 * far), Dv(-s * 0.16, 0.42, -0.88), Dv(-s * 0.98, 0.02, -0.10)) @ sz(0.92))
            lit((X0 + 0.1, -0.4, 0.4), (0.5, -0.8, 1.0), 0.5, 9, warm, 1)
    if w == "truck":
        ty = path(t, (t0, 0.0), (t1, 1.0))
        th = T("truck") - 0.10
        y = 1.5 + 2.3 * (t - t0) + 0.42 * max(0, t - th) ** 2
        X_ = tr((RX - 0.55, y, 0.03 + 0.008 * S(9 * t)))
        st.truck.root.matrix_world = X_
        st.truck.lights(1.0, 0.0, 0.0, 1.0, 0.7)
        s = t - th
        q = min(1.0, max(0.0, s / 0.62))
        hand = L(0.02, -0.10, -0.55)
        inbed = X_ @ V3((-0.30, -2.05, 0.745 + R0))
        if q < 1:
            c = hand.lerp(inbed, q) + V3((0, 0, 2.6 * q * (1 - q) * 0.75))
        else:
            r = s - 0.62
            c = inbed + V3((0.10 * S(3 * r) * math.exp(-r), 0.0, 0.50 * abs(S(5.2 * r)) * math.exp(-1.3 * r)))
        st.ball.set(tr(c) @ rot(-7 * min(s, 1.2) if s > 0 else 0.0, 4, "X") @ rot(0.6, 4, "Y"), True)
        for h, sg in ((st.hr, 1), (st.hl, -1)):
            h.set((0.34, 0.38, 0.42, 0.46), 0.30)
            o_ = ease(t, th, th + 0.5)
            p = hand + Dv(sg * (0.128 + 0.03 * o_), -0.050 + 0.02 * o_ - 0.32 * ease(t, th + 0.25, th + 0.8), 0.082 - 0.05 * o_)
            h.place(G(p, Dv(-sg * 0.10, 0.42, -0.88), Dv(-sg * 0.98, 0.02, -0.10)) @ sz(0.92))
        lit(tuple(hand), (-0.3, 0.7, 0.6), 0.5, 5, cool, 0), lit((RX - 0.85, y - 2.0, 1.0), (-2.2, -3.0, 2.6), 1.6, 120, cool, 1)
    if w in ("hall", "tub", "grin"):
        X0 = TX
        op = ease(t, T("bath") - 0.25, T("bath") + 0.55)
        st.bath.set(0.14 + 0.86 * op if w == "hall" else 1.0, w == "grin")
        th_ = []
        tb = lambda c: st.ball.set(tr((c[0], c[1], TZ + 0.083 + 0.003 * S(1.7 * t))) @ rot(PI, 4, "Z") @ rot(0.55 + 0.05 * S(1.1 * t), 4, "Y") @ rot(0.4, 4, "X"), True)    # noqa: E731
        if w == "hall":
            st.girl.pose(X0 - 0.12, -0.66, 180, 0.0, dance=0.0)
            tb(TUBB), th_.append((*TUBB, 0.055))
            lit((X0, -0.5, 0.7), (0.35, 0.65, 1.0), 0.6, 26, (0.92, 0.98, 1.0), 0), lit((X0 - 0.2, -3.0, 0.4), (-0.7, -1.2, 1.7), 0.8, 16, warm, 1)
        if w == "tub":
            jw = BI.talk(st.says, t)
            q = ease(t, T("k1") - 0.1, T("k1") + 0.35) * (1 - ease(t, T("grass") - 0.45, T("grass") - 0.05))
            st.girl.pose(X0 - 0.27, -0.66, 138, 0.0, dance=0.0, arms=((-0.80, 0.12, 0.0), (-0.12, -0.10, 0)), face=dict(yaw=-1.0 * q, nod=0.10 - 0.16 * q, lids=blink, jaw=0.7 * jw, smile=0.1, gaze=(0, 6 * q)))
            tb(TUBB), th_.append((*TUBB, 0.055))
            lit((X0 - 0.2, -0.5, 0.9), (1.0, 0.65, 0.75), 0.6, 20, (0.92, 0.98, 1.0), 0), lit((X0 - 0.3, -0.7, 1.05), (0.9, -1.0, 0.3), 0.6, 9, white, 1)
        if w == "grin":
            a = t0 + 0.30
            q = ease(t, a, a + 0.80)
            tb(TUBB), th_.append((*TUBB, 0.055))
            th_.append((X0 - 0.010, -0.105, 0.064 * q, 2.0))
            st.grin.set(tr((X0 - 0.010, -0.105, TZ - 0.036)) @ rot(-PI / 2, 4, "X"), wide=0.35 + 0.65 * ease(t, a + 0.35, a + 1.25), gape=0.25 * ease(t, a + 1.0, a + 1.7))
            r = ease(t, a + 0.75, T("end") + 0.10)
            F = V3((0.20, 0.93, -0.30)).normalized()                # the first picture again, turned round
            tip = V3((X0 - 0.050, TUBB[1] - 0.243 - 0.20 * (1 - r), TZ + 0.235))
            st.hg.set((0.10, 0.14, 0.18, 0.24), 0.10)
            st.hg.place(G(tip - F * 0.128, F, V3((0.15, -0.30, -0.93))) @ sz(0.76))
            lit((X0, 0.0, 0.5), (0.55, 0.25, 1.0), 0.6, 18, (0.96, 0.99, 1.0), 0)
        st.bath.weed.set(th_, lambda P: 0.0012 * np.sin(P[:, 0] * 14 + 1.3 * t))
    M.holes(ho[:4] if w in GARDEN else ())
    if w in LIVE:
        def wave(P):
            z = 0.0010 * np.sin(P[:, 0] * 3.1 + 0.9 * t) * np.cos(P[:, 1] * 2.3 - 0.7 * t)
            for g in wv:
                z = z + g(P)
            return z
        st.weed.set(ho, wave)
    st.cam_o.data.dof.focus_distance = focus(st, f)


FOCUS = dict(house=(0, -1.2, 0.8), lawn=(-0.2, -6.5, 0.8), leaf=(0.16, -8.62, PZ), kick=(0, -4.4, 0.7), land=(FAR_[0], FAR_[1], 0), catch=(0, -7.0, 0.95), brick=(0.92, -6.65, 0.9), splash=(*BR, 0), ted1=(-0.10, -6.5, 1.55), sink=(*FAR_, 0),
             morn=(0.2, -6.7, 0.13), laugh=(0, -7.0, 0.9), plop=(0.32, -9.05, 0), path=(0, -3.0, 0.13), step=(0.12, -0.3, 0.25), told=(0, -6.05, 1.5), ted2=(0, -6.05, 1.55), eyes=(EY[0], EY[1] + 0.05, -0.07), window=(1.85, 0, 3.7),
             bed=(BX + 0.12, -0.35, 0.13), fingers=(BX + 0.1, 0.0, 0.75), tower=(TWX, 0, 20), hall=(TX, -1.9, 0.9), tub=(TX - 0.2, -0.4, 0.8), grin=(TX, 0.05, TZ + 0.10), hook=(HB[0], HB[1], 0.02))


def focus(st, f):
    from mathutils import Vector as V3
    w, t0, t1 = shot(st.T, f["t"])
    u = f["t"] - t0
    d = lambda P: max(0.12, -(f["cam"].inverted() @ V3(P)).z)   # noqa: E731
    if w == "run":
        return d((-0.2, -4.45 - 2.05 * u / (t1 - t0), 0.7))
    if w == "kitchen":
        q = ease(f["t"], st.T("locked") - 1.0, st.T("locked") - 0.1)
        return d((0.10, 1.14, 0.3)) * (1 - q) + d((0.36, 0.14, 1.5)) * q
    if w == "grab":
        return 0.9 if u < 0.6 else 0.6
    if w == "truck":
        s = f["t"] - st.T("truck") + 0.10
        return 0.62 if s < 0 else 0.62 + 4.5 * ease(s, 0.0, 0.7)
    return d(FOCUS[w])


def movers(st):
    import mere as M
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(sam=st.sam.g.parts(), ted=st.ted.parts(), girl=mesh(st.girl.root), ball=[st.ball.o], garden=mesh(st.gar.root), bed=mesh(st.bed.root), bath=mesh(st.bath.root), truck=st.truckobs,
                jhand=mesh(*[h.root for h in st.jen.hand.values()]), mine=mesh(st.hr.root, st.hl.root), brick=[st.brick]), ("samf", "g_weed", "g_tuf", "tr_", "t_weed", "g_water", "g_lawn", "ball_b", "bsam", "si")


ONE, AIR = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.06, fadein=0.03)
EP = dict(
    slug="jenny", look="mere", build=build, animate=animate, focus=focus, movers=movers, live=True, bed_vol=0.92,
    pairs=[("sam", "garden"), ("sam", "ted"), ("sam", "ball"), ("ted", "garden"), ("ball", "garden"), ("ball", "ted"), ("ball", "bed"), ("ball", "bath"), ("ball", "truck"), ("jhand", "ball"), ("jhand", "bed"), ("girl", "bath"), ("mine", "ted"), ("brick", "garden")],
    choices=[], black_from=None, cap_y=[("e1-0.20", "e2-0.12", 1190)],
    say=[
        dict(id="a1", text="Please don't get the ball.", pre=0.55, post=0.30), dict(id="a2", text="That isn't grass.", post=0.85),
        dict(id="b1", text="When I was ten, we moved to a little house in the north of England.", post=0.15), dict(id="b1b", text="Out back was the greenest lawn I'd ever seen.", post=0.25),
        dict(id="b2", text="Nobody mowed it. Nobody walked on it.", post=0.35),
        dict(id="b3", text="My little brother Sam kicked his ball right into the middle, and ran after it.", post=0.20, marks={"kick": "kicked", "mid": "middle", "ran": "ran"}),
        dict(id="b4", text="The man next door caught him by the hood.", post=0.25, marks={"caught": "caught"}),
        dict(id="b5", text="Then he picked up a brick, and threw it.", post=2.55, marks={"brick": "brick", "threw": "threw"}),
        dict(id="o1", text="That's no lawn, lad. That's a pond.", voice="ted", post=0.30, marks={"pond": "pond"}),
        dict(id="o1b", text="And whatever goes in, belongs to Jenny Greenteeth.", voice="ted", post=0.95, marks={"belongs": "belongs", "jenny": "Jenny"}),
        dict(id="c1", text="But in the morning, the ball was back. Right by our wall, soaking wet.", post=0.25),
        dict(id="c2", text="Sam laughed. He thought she wanted to play. So he threw it in again.", post=1.35, marks={"play": "play", "again": "threw"}),
        dict(id="d1", text="The next morning, it was on the path.", post=0.25), dict(id="d1b", text="Then on the step.", post=0.25),
        dict(id="d1c", text="Then in the kitchen. And the door was still locked.", post=0.55, marks={"locked": "locked"}),
        dict(id="d2", text="I told the old man she kept giving it back.", post=0.55),
        dict(id="o2", text="She's not giving it back, lad.", voice="ted", post=0.40), dict(id="o2b", text="She's finding out where he sleeps.", voice="ted", post=1.15, marks={"sleeps": "sleeps"}),
        dict(id="e1", text="That night, it was at the foot of his bed.", post=1.95),
        dict(id="e2", text="I grabbed it, ran to the road, and threw it on the first truck I saw.", post=1.55, marks={"road": "road", "truck": "threw"}),
        dict(id="f1", text="That was thirty years ago.", post=0.30), dict(id="f1b", text="I live on the ninth floor now. No garden. No pond.", post=0.45),
        dict(id="f2", text="This morning, my daughter called me from the bathroom.", post=0.45, marks={"bath": "bathroom"}),
        dict(id="k1", text="Daddy? There's grass in the bathtub.", voice="tess", post=0.10, marks={"grass": "grass"}),
        dict(id="k2", hold=2.75),
    ],
    spoken={},
    camera=[
        ("0", *look((HB[0], HB[1] + 0.215, 0.80), (HB[0], HB[1] + 0.095, PZ), 58, "cut")), ("a1_e-0.35", *look((HB[0], HB[1] + 0.34, 0.74), (HB[0], HB[1] + 0.040, PZ + 0.02), 50)), ("a2+0.55", *look((HB[0], HB[1] + 0.92, 0.47), (HB[0], HB[1] - 0.25, 0.04), 37)), ("b1-0.20", *look((HB[0], HB[1] + 0.98, 0.46), (HB[0], HB[1] - 0.30, 0.05), 37)),
        ("b1-0.20", *look((1.75, -9.7, 1.55), (0.15, 0.0, 1.95), 29, "cut")), ("b1b-0.15", *look((1.15, -8.4, 1.45), (0.05, 0.0, 1.55), 31)),
        ("b1b-0.15", *look((0.42, -4.35, 1.10), (0.02, -9.5, 0.35), 27, "cut")), ("b2-0.15", *look((0.52, -4.75, 2.05), (0.05, -10.0, -0.05), 27)),
        ("b2-0.15", *look((-0.55, -7.50, 0.34), (0.32, -9.0, -0.02), 36, "cut")), ("b3-0.15", *look((-0.40, -7.60, 0.27), (0.30, -9.0, 0.00), 36)),
        ("b3-0.15", *look((0.62, -7.05, 0.62), (0.02, -4.4, 0.66), 34, "cut")), ("mid-0.35", *look((0.60, -6.80, 0.60), (0.03, -4.4, 0.68), 34)),
        ("mid-0.35", *look((-0.35, -6.35, 1.35), (0.42, -9.4, -0.05), 33, "cut")), ("ran+0.35", *look((-0.30, -6.55, 1.25), (0.44, -9.4, -0.05), 34)),
        ("ran+0.35", *look((-0.30, -3.30, 1.34), (0.02, -7.6, 0.42), 30, "cut")), ("b4-0.10", *look((-0.26, -4.00, 1.30), (0.06, -8.2, 0.36), 30)),
        ("b4-0.10", *look((0.78, -8.80, 0.80), (0.00, -6.75, 0.86), 31, "cut")), ("b5-0.10", *look((0.62, -8.55, 0.86), (0.00, -6.75, 0.92), 32)),
        ("b5-0.10", *look((0.45, -7.75, 1.18), (0.92, -6.60, 0.92), 40, "cut")), ("threw-0.05", *look((0.48, -7.80, 1.22), (0.90, -6.60, 1.08), 40)),
        ("threw-0.05", *look((-0.35, -7.00, 0.98), (0.18, -9.0, 0.02), 31, "cut")), ("threw+1.10", *look((-0.33, -7.05, 0.95), (0.18, -9.0, 0.02), 32)), ("o1-0.10", *look((-0.22, -7.45, 0.72), (0.14, -8.95, -0.05), 36)),
        ("o1-0.10", *look((0.42, -7.95, 1.38), (0.00, -6.35, 1.42), 43, "cut")), ("o1b-0.10", *look((0.36, -7.78, 1.42), (-0.02, -6.35, 1.47), 45)),
        ("o1b-0.10", *look((0.12, -8.52, 0.56), (FAR_[0], FAR_[1], -0.02), 42, "cut")), ("c1-0.20", *look((0.18, -8.62, 0.47), (FAR_[0], FAR_[1], -0.05), 43)),
        ("c1-0.20", *look((0.62, -5.55, 0.62), (0.10, -7.2, 0.10), 33, "cut")), ("c2-0.15", *look((0.50, -5.85, 0.42), (0.14, -7.1, 0.14), 35)),
        ("c2-0.15", *look((-0.55, -8.60, 0.72), (0.02, -6.92, 0.84), 40, "cut")), ("again-0.10", *look((-0.42, -8.45, 0.70), (0.02, -6.92, 0.98), 38)),
        ("again-0.10", *look((0.60, -7.15, 0.92), (0.05, -9.4, -0.05), 32, "cut")), ("d1-0.20", *look((0.55, -7.35, 0.76), (0.06, -9.35, -0.06), 34)),
        ("d1-0.20", *look((0.42, -1.55, 0.72), (-0.02, -4.2, 0.10), 32, "cut")), ("d1b-0.12", *look((0.36, -1.85, 0.62), (-0.02, -4.2, 0.12), 32)),
        ("d1b-0.12", *look((0.55, -1.95, 0.66), (0.08, 0.05, 0.42), 36, "cut")), ("d1c-0.12", *look((0.50, -1.80, 0.62), (0.08, 0.05, 0.44), 36)),
        ("d1c-0.12", *look((0.42, 2.75, 0.92), (0.08, 0.80, 0.42), 34, "cut")), ("locked-0.95", *look((0.42, 2.60, 0.92), (0.10, 0.70, 0.46), 34)), ("locked+0.05", *look((0.44, 1.75, 1.30), (0.40, 0.12, 1.42), 38)), ("d2-0.20", *look((0.44, 1.60, 1.32), (0.41, 0.12, 1.44), 38)),
        ("d2-0.20", *look((0.05, -4.82, 1.36), (0.0, -6.22, 1.36), 32, "cut")), ("o2-0.10", *look((0.04, -4.95, 1.38), (0.0, -6.22, 1.42), 33)),
        ("o2-0.10", *look((0.16, -5.10, 1.46), (0.0, -6.22, 1.56), 47, "cut")), ("o2b-0.10", *look((0.12, -5.25, 1.48), (0.0, -6.22, 1.57), 50)),
        ("o2b-0.10", *look((0.18, -7.72, 0.11), (EY[0], EY[1], -0.055), 44, "cut")), ("sleeps+0.15", *look((0.16, -7.86, 0.09), (EY[0], EY[1], -0.052), 46)),
        ("sleeps+0.15", *look((-0.02, -9.55, 0.24), (0.95, 0.0, 2.55), 30, "cut")), ("e1-0.20", *look((-0.02, -9.45, 0.23), (1.05, 0.0, 2.75), 31)),
        ("e1-0.20", *look((BX + 0.66, -1.95, 1.05), (BX - 0.05, 0.5, 0.45), 28, "cut")), ("e1_e+0.10", *look((BX + 0.56, -1.72, 0.92), (BX - 0.02, 0.3, 0.42), 29)),
        ("e1_e+0.10", *look((BX - 0.12, 0.74, 0.96), (BX + 0.07, -0.05, 0.745), 44, "cut")), ("e2-0.10", *look((BX - 0.04, 0.60, 0.93), (BX + 0.09, -0.05, 0.755), 46)),
        ("e2-0.10", *look((BX + 0.32, -1.25, 1.10), (BX + 0.12, -0.45, 0.20), 30, "cut")), ("e2+0.35", *look((BX + 0.28, -1.12, 0.92), (BX + 0.12, -0.44, 0.18), 30)), ("e2+0.72", *look((BX + 0.22, -1.10, 1.02), (BX + 0.06, -0.50, 0.42), 30)), ("road-0.45", *look((BX - 0.30, -0.95, 1.20), (BX - 1.05, -2.6, 1.02), 28)),
        ("road-0.45", *look((RX - 2.35, -3.4, 1.32), (RX - 0.9, 3.0, 1.00), 28, "cut")), ("truck-0.10", *look((RX - 1.95, -1.0, 1.42), (RX - 0.90, 3.6, 0.98), 28)), ("f1-0.20", *look((RX - 1.75, 0.2, 1.46), (RX - 0.85, 9.0, 1.10), 34)),
        ("f1-0.20", *look((TWX - 7.0, -31, 1.7), (TWX + 0.3, 0.0, 11.5), 27, "cut")), ("f1b+0.60", *look((TWX - 5.6, -27, 6.0), (TWX + 0.8, 0.0, 19.0), 30)), ("f2-0.20", *look((TWX - 2.2, -13, 19.0), (TWX + 1.3, 0.0, 23.4), 36)),
        ("f2-0.20", *look((TX - 0.42, -5.6, 1.35), (TX - 0.22, -1.6, 0.72), 28, "cut")), ("k1-0.10", *look((TX - 0.36, -3.55, 1.38), (TX - 0.18, -0.6, 0.80), 30)),
        ("k1-0.10", *look((TX + 0.70, -1.62, 1.32), (TX - 0.23, -0.24, 0.80), 29, "cut")), ("k1_e+0.05", *look((TX + 0.62, -1.52, 1.29), (TX - 0.22, -0.20, 0.78), 30)),
        ("k1_e+0.05", *look((TX, -0.30, 1.36), (TX, -0.010, TZ), 42, "cut")), ("k2+1.5", *look((TX, -0.14, 1.40), (TX, 0.000, TZ), 54)), ("end", *look((TX, -0.110, 1.40), (TX, 0.010, TZ), 58)),
    ],
    mix=[
        ("mere_day", "0", "b1-0.20", 0.17, AIR), ("mere_day", "b1-0.20", "b1b-0.15", 0.26, AIR), ("mere_day", "b1b-0.15", "b2-0.15", 0.30, AIR), ("mere_day", "b2-0.15", "b3-0.15", 0.14, AIR), ("mere_day", "b3-0.15", "threw+0.42", 0.24, AIR),
        ("mere_day", "o1-0.10", "o1b-0.10", 0.17, dict(fade=0.06, fadein=0.8)), ("mere_day", "o1b-0.10", "belongs+0.30", 0.12, AIR), ("mere_day", "c1-0.20", "again+0.50", 0.28, AIR), ("mere_day", "d1-0.20", "d1c-0.12", 0.18, AIR),
        ("mere_day", "d2-0.20", "o2-0.10", 0.15, AIR), ("mere_day", "o2-0.10", "o2b-0.10", 0.09, AIR),
        ("wet_rise", "a2-0.45", "b1-0.20", 0.42, ONE), ("home_door", "b1-0.15", "b1b-0.15", 0.30, ONE), ("child_run", "b1+0.95", "b1b-0.15", 0.16, AIR), ("ball_plop", "b2+1.10", "b3-0.15", 0.09, dict(loop=False, fade=0.2, fadein=0.002, lp=1600)),
        ("child_run", "b3-0.15", "kick-0.10", 0.22, AIR), ("ball_kick", "kick+0.10", "mid", 0.62, ONE), ("ball_plop", "mid+0.02", "b4", 0.60, ONE), ("child_run", "ran+0.35", "caught-0.05", 0.30, AIR), ("sheet_throw", "caught-0.08", "b5", 0.42, ONE),
        ("brick_drag", "brick-0.05", "threw-0.05", 0.36, AIR), ("brick_splash", "threw+0.42", "o1+1.0", 0.78, dict(loop=False, fade=0.8, fadein=0.002)),
        ("wet_rise", "o1b+0.15", "belongs+0.30", 0.32, ONE), ("pull_under", "belongs+0.12", "c1-0.20", 0.74, ONE),
        ("ball_plop", "again+0.55", "d1-0.20", 0.58, ONE), ("swim_under", "again+0.85", "d1-0.20", 0.62, dict(loop=False, fade=0.10, fadein=0.05)),
        ("ball_stone", "d1-0.20", "d1b-0.12", 0.44, ONE), ("ball_stone", "d1b-0.12", "d1c-0.12", 0.50, ONE), ("ball_stone", "d1c-0.12", "locked-1.0", 0.56, ONE), ("slow_drips", "d1c-0.12", "d2-0.20", 0.16, AIR),
        ("hollow_night", "o2b-0.10", "e1-0.20", 0.26, AIR), ("wet_rise", "o2b-0.05", "e1-0.20", 0.40, ONE),
        ("old_sleep", "e1-0.20", "e2-0.10", 0.24, AIR), ("slow_drips", "e1-0.20", "e2-0.10", 0.15, AIR), ("wet_fingers", "e1_e+0.76", "e2-0.02", 0.72, ONE),
        ("sheet_throw", "e2-0.05", "road-0.45", 0.30, ONE), ("child_run", "e2+0.75", "road-0.40", 0.34, AIR), ("truck_rumble", "road-0.45", "f1+0.10", 0.44, dict(fade=1.6, fadein=0.05)), ("ball_truck", "truck+0.52", "f1-0.10", 0.70, ONE),
        ("dawn", "f1-0.20", "f2-0.20", 0.20, AIR), ("tub_drip", "f2-0.20", "end", 0.36, AIR), ("trunk_creak", "bath-0.25", "k1-0.10", 0.24, ONE), ("wet_grin", "k1_e+0.40", "end", 0.74, ONE),
    ],
    sound=dict(drone=[("0", 0.30), ("a2", 0.42), ("b1", 0.20), ("b1b", 0.22), ("b2", 0.34), ("b3", 0.18), ("b4", 0.26), ("threw", 0.14), ("threw+0.5", 0.44), ("o1", 0.30), ("o1b", 0.44), ("belongs+0.4", 0.58), ("c1", 0.24), ("c2", 0.22), ("again+0.8", 0.52),
                      ("d1", 0.34), ("locked", 0.50), ("d2", 0.30), ("o2", 0.32), ("o2b", 0.50), ("sleeps+0.2", 0.60), ("e1", 0.44), ("e1_e+0.8", 0.60), ("e2", 0.52), ("road", 0.46), ("f1", 0.24), ("f1b", 0.16), ("f2", 0.30), ("bath", 0.40), ("k1", 0.30), ("grass", 0.46), ("k1_e+0.6", 0.62), ("end", 0.36)],
               booms=[("threw+0.45", 0.34), ("belongs+0.44", 0.46), ("locked", 0.34), ("sleeps+0.15", 0.42), ("e1_e+1.30", 0.38), ("f1-0.20", 0.24), ("k1_e+0.95", 0.40)], heart=[("o2b", "e1-0.2"), ("e1_e", "e2+0.5"), ("grass", "end")], sting=[]),
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
