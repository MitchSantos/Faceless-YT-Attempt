"""Nightmare Minutes EP84, told: My Shadow Waved at Me (after Am Fear Liath Mor, the Big Grey Man of the Cairngorms, and the Brocken spectre). No gore.
Whoever talks here is forty yards tall. He doesn't know it. No picture lies about it: every camera of his stands higher than a house."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -150 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            k = ease(t, a, b)
            return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return keys[-1][1]


SHOTS = (("0", "a2-0.12", "hook"), ("a2-0.12", "notice-0.75", "live"), ("notice-0.75", "b1-0.15", "notice"), ("b1-0.15", "smaller-0.25", "low"), ("smaller-0.25", "b2-0.15", "small"), ("b2-0.15", "dont-0.32", "hat"), ("dont-0.32", "b3-0.15", "nohat"),
         ("b3-0.15", "c1-0.17", "lunch"), ("c1-0.17", "big-0.45", "sign"), ("big-0.45", "onestep-0.30", "behind"), ("onestep-0.30", "c2-0.17", "steps"), ("c2-0.17", "always-0.30", "never"), ("always-0.30", "d1-0.17", "feet"),
         ("d1-0.17", "showed-0.28", "tea"), ("showed-0.28", "scream-0.10", "spectre"), ("scream-0.10", "d2-0.15", "scream"), ("d2-0.15", "e1-0.15", "itscr"), ("e1-0.15", "after-0.25", "ran"), ("after-0.25", "three2-0.20", "after"),
         ("three2-0.20", "mine-0.28", "three"), ("mine-0.28", "f1-0.15", "mine"), ("f1-0.15", "village-0.95", "lost"), ("village-0.95", "f2-0.15", "down"), ("f2-0.15", "knocked-0.20", "yellow"), ("knocked-0.20", "gently-0.55", "knock"),
         ("gently-0.55", "f3-0.15", "gently"), ("f3-0.15", "f4-0.15", "door"), ("f4-0.15", "g1-0.15", "spire"), ("g1-0.15", "still-0.55", "weeks"), ("still-0.55", "g2-0.15", "still"), ("g2-0.15", "h1-0.15", "half"),
         ("h1-0.15", "stand-0.42", "show"), ("stand-0.42", "first-0.60", "stand"), ("first-0.60", "end", "wave"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b) or w == "wave":
            return w, T(a), T(b)


PX, GX, TX, RX = 1000.0, 2000.0, 3000.0, 5000.0                 # path, glen, town, kitchen (munro.py)
FIRST = ((0.0, -30.0, 1.95), (0.0, 0.0, 1.22), 205)             # the first picture, and the last one
RUN = 4.6                                                       # metres a second


def px(y):
    """The middle of the path, sideways."""
    return 0.5 * math.sin(y * 0.16)


def yran(T, t):
    return 0.6 + RUN * 1.12 * (t - T("e1") + 0.15)


def ythree(T, t):
    """Three steps, slowly: 0.81 m each."""
    return 1.5 - 2.43 * (t - T("three2") + 0.20) / (T("mine") - 0.28 - T("three2") + 0.20)


def _camera():
    import dstage
    from munro import pz1, trackx, tz1
    T = dstage.Clock(dict(slug="waved"))
    A = dict(
        hook=[("0", *FIRST), ("1", (0.0, -30.0, 1.95), (0.0, 0.0, 1.26), 232)],
        live=[("0", (0.0, -33.0, 5.0), (-26.0, 6.0, 2.2), 29), ("1", (0.0, -33.0, 5.0), (9.0, 8.0, 3.0), 31)],
        notice=[("0", (0.0, -33.0, 5.0), (-4.6, -21.0, 5.1), 56), ("1", (0.0, -33.0, 5.0), (5.4, -20.0, 5.9), 56)],
        low=[("0", (0.0, -36.0, 3.0), (0.4, 0.0, 1.0), 118), ("1", (0.0, -36.0, 3.0), (0.1, 0.0, 1.1), 128)],
        small=[("0", (0.0, -33.0, 2.4), (0.0, 0.0, 1.10), 210), ("1", (0.0, -33.0, 3.6), (0.0, 0.0, 0.2), 46)],
        hat=[("0", (0.25, -27.0, 1.80), (0.0, -0.35, 1.42), 520), ("1", (0.25, -27.0, 1.80), (0.0, -0.35, 1.46), 560)],
        nohat=[("0", (0.0, -31.0, 3.0), (0.0, 0.0, 1.8), 40), ("0+0.75", (0.0, -31.0, 3.0), (0.0, -6.0, 13.0), 38), ("1", (0.0, -31.0, 3.0), (0.3, -7.0, 13.6), 38)],
        lunch=[("0", (0.0, -28.0, 1.70), (0.0, 0.1, 0.78), 330), ("1", (0.0, -28.0, 1.70), (0.0, 0.1, 0.80), 370)],
        sign=[("0", (-1.85, -4.2, 1.75), (-2.26, 0.70, 0.86), 62), ("1", (-2.00, -3.7, 1.55), (-2.28, 0.70, 0.90), 74)],
        behind=[("0", (-1.05, 4.0, 1.75), (-2.6, -18.0, 0.9), 27), ("1", (-1.15, 3.7, 1.75), (-2.3, -18.0, 1.3), 28)],
        steps=[("0", (-2.22, -2.3, 1.05), (-2.52, 0.69, 0.70), 128), ("three1+0.10", (-2.22, -2.3, 1.05), (-2.34, 0.69, 0.70), 116), ("1", (-2.18, -2.2, 1.05), (-2.16, 0.69, 0.70), 104)],
        never=[("0", (0.0, -33.0, 4.0), (-20.0, -10.0, 2.6), 30), ("never+0.30", (0.0, -33.0, 4.0), (-22.0, -8.0, 2.8), 30), ("never+1.00", (0.0, -33.0, 4.0), (22.0, -6.0, 2.8), 30), ("1", (0.0, -33.0, 4.0), (20.0, -5.0, 2.4), 30)],
        feet=[("0", (GX, -5.5, 33.0), (GX, 9.0, 0.0), 30), ("always+0.35", (GX, -1.2, 33.0), (GX, 4.4, 0.0), 32), ("1", (GX, -1.0, 31.0), (GX, 4.2, 0.0), 34)],
        tea=[("0", (0.0, -28.0, 1.80), (0.0, -0.35, 1.02), 300), ("1", (0.0, -28.0, 1.80), (0.0, -0.35, 1.10), 380)],
        spectre=[("0", (1.05, 3.5, 1.85), (-0.35, -20.0, 5.4), 25), ("1", (0.95, 3.1, 1.80), (-0.35, -20.0, 5.9), 26)],
        scream=[("0", (0.22, -1.72, 1.36), (0.0, -0.35, 1.42), 35), ("0+0.30", (0.16, -1.60, 1.34), (0.0, -0.35, 1.44), 35), ("1", (0.10, -1.50, 1.34), (0.0, -0.35, 1.44), 35)],
        itscr=[("0", (0.0, -34.0, 4.2), (0.35, 0.0, 0.3), 74), ("1", (0.0, -34.0, 4.2), (0.25, 0.0, 0.4), 80)],
        ran=lambda t: ((0.0, -32.0, 6.5), (float(trackx(yran(T, t))) * 0.8, yran(T, t), tz1(float(trackx(yran(T, t))), yran(T, t)) + 0.7), 150 + 14 * (t - T("e1"))),
        after=[("0", (PX + 0.10, -2.6, 0.60), (PX + 1.05, 8.0, 3.6), 21), ("1", (PX + 0.10, -2.9, 0.60), (PX + 1.05, 8.0, 3.8), 21)],
        three=lambda t: ((PX + px(ythree(T, t)) + 0.16, ythree(T, t) - 1.75, pz1(px(ythree(T, t) - 1.75), ythree(T, t) - 1.75) + 0.26), (PX + px(ythree(T, t)), ythree(T, t), pz1(px(ythree(T, t)), ythree(T, t)) + 0.30), 34),
        mine=[("0", (PX - 1.10, -4.0, 0.55), (PX + 0.9, 8.0, 2.9), 23), ("mine", (PX - 1.10, -4.0, 0.55), (PX + 0.9, 8.0, 2.7), 23), ("1", (PX - 1.00, -3.7, 0.50), (PX + 0.7, 8.0, 1.6), 24)],
        lost=[("0", (PX + 0.15, -1.05, 0.98), (PX + 0.42, 0.95, 0.36), 38), ("lost+0.80", (PX + 0.15, -1.05, 0.98), (PX + 0.46, 0.95, 0.42), 38), ("1", (PX + 0.15, -1.05, 0.98), (PX + 0.50, 0.95, 0.98), 36)],
        down=[("0", (TX - 2.0, -36.0, 26.0), (TX + 0.6, 16.0, 4.0), 27), ("1", (TX - 2.0, -28.0, 23.0), (TX + 1.0, 16.0, 3.0), 28)],
        yellow=[("0", (TX - 16.0, -14.0, 24.0), (TX + 4.0, 14.0, 2.0), 40), ("1", (TX - 15.0, -10.0, 22.0), (TX + 5.6, 13.7, 2.8), 58)],
        knock=[("0", (TX - 15.0, -2.0, 15.5), (TX + 4.9, 13.0, 3.4), 60), ("1", (TX - 15.0, -2.0, 15.5), (TX + 4.9, 13.0, 3.2), 62)],
        gently=[("0", (RX + 0.42, -2.25, 1.42), (RX + 0.02, 0.4, 1.08), 29), ("1", (RX + 0.34, -1.85, 1.42), (RX + 0.02, 0.4, 1.12), 30)],
        door=[("0", (TX - 11.0, -18.0, 25.0), (TX + 1.5, 14.0, 1.0), 31), ("1", (TX - 10.0, -19.0, 26.5), (TX + 1.0, 15.0, 1.0), 30)],
        spire=[("0", (TX + 0.6, 7.0, 1.60), (TX + 0.1, 41.5, 1.75), 112), ("left-0.20", (TX + 0.6, 7.0, 1.60), (TX + 0.1, 41.5, 2.0), 112), ("left+0.75", (TX + 0.6, 7.0, 1.60), (TX - 0.97, 50.0, 19.3), 130), ("1", (TX + 0.6, 7.0, 1.60), (TX - 0.99, 50.0, 20.3), 290)],
        weeks=[("0", (0.0, -33.0, 3.0), (0.0, 0.0, 0.7), 112), ("1", (0.0, -33.0, 3.0), (0.0, 0.0, 0.8), 124)],
        still=[("0", (0.4, -17.5, 8.4), (1.4, -3.6, 0.7), 50), ("1", (0.4, -17.0, 7.6), (1.4, -4.0, 0.9), 54)],
        half=[("0", (0.55, -7.5, 6.0), (0.05, 0.40, 0.40), 100), ("half+0.20", (0.52, -7.3, 5.8), (0.05, 0.42, 0.44), 205), ("1", (0.50, -7.2, 5.7), (0.05, 0.42, 0.44), 225)],
        show=[("0", (0.0, -33.0, 3.4), (0.45, 0.0, 0.55), 84), ("1", (0.0, -33.0, 3.2), (0.2, 0.0, 0.8), 98)],
        stand=[("0", (1.85, 5.0, 1.25), (-0.95, -20.0, 4.0), 28), ("1", (1.60, 4.5, 1.25), (-0.95, -20.0, 4.3), 29)],
        wave=[("0", (0.0, -31.0, 2.3), (0.0, 0.0, 1.05), 150), ("1", *FIRST)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        if callable(A[w]):                                      # a camera that keeps up with her
            n = max(2, round((t1 - t0) / 0.2))
            for i in range(n + 1):
                t = min(t0 + (t1 - t0) * i / n, t1 - 0.002)
                p, q_, ln = A[w](t)
                out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 else ()))))
            continue
        for i, (k, p, q_, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") else t1 - float(k[2:]) if k.startswith("1-") else t0 + float(k[2:]) if k.startswith("0+") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
    return out


def build(st):
    import bpy
    import birch as BI
    import nstage
    import munro as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.05, 4200
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as it is seen, and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}
    st.make = dict(
        top=lambda: M.Top(m, random.Random(2)), peaks=lambda: M.Peaks(m), fog=lambda: M.MI.Fog(m), eve=lambda: M.MI.Evening(m), una=lambda: M.Una(m), gi=lambda: M.Giant(m), paw=lambda: M.Paw(m, "pw_", 1), frin=lambda: M.Fringe(m), ring=lambda: M.Glory(m),
        wall=lambda: M.Wall(m), way=lambda: M.Path(m), glen=lambda: M.Glen(m), town=lambda: M.Town(m), kit=lambda: M.Kitchen(m), cup=lambda: M.cup(m), sw=lambda: M.sandwich(m), paper=lambda: M.waxpaper(m), hat=lambda: M.lonehat(m, need_(st, "una")),
        bird=lambda: M.MI.Raven(m), gro=lambda: M.Grouse(m), folk=lambda: M.Folk(m), dust=lambda: M.E.Puffs("mn_dust", 16, True), mist=lambda: M.E.Puffs("mn_mist", 14, True), steam=lambda: M.E.Puffs("mn_steam", 7, True))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 40
    calm()
    return sc


def need_(st, k):
    if k not in st.got:
        st.got[k] = st.make[k]()
    return st.got[k]


def calm():
    import bpy
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"


def fill(st, k, p, q, size, e, col):
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    from mathutils import Matrix
    li.matrix_world = Matrix.Translation(p) @ (q - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


def jolt(t, hits, h=0.16, long=0.34):
    """Something loose on a table when the table is struck: up, down, and twice more, lower."""
    y = 0.0
    for a in hits:
        for d, k, l_ in ((0.0, 1.0, long), (long, 0.34, long * 0.58), (long * 1.58, 0.12, long * 0.36)):
            u = (t - a - d) / l_
            if 0 < u < 1:
                y = max(y, h * k * 4 * u * (1 - u))
    return y


def animate(st, f):
    import birch as BI
    import numpy as np
    import munro as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = f["cam"].translation.copy()
    c3 = f["cam"].to_3x3()
    L = lambda x, y, z: f["cam"] @ V3((x, y, z))    # noqa: E731
    Dv = lambda x, y, z: c3 @ V3((x, y, z))    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.9) - 2.1) / 0.10)    # noqa: E731
    off_ = lambda q: q.set(False)    # noqa: E731
    none = lambda q: q.set()    # noqa: E731
    gone = lambda q: setattr(q, "matrix_world", M.FAR)    # noqa: E731
    away = dict(top=off_, peaks=off_, fog=none, eve=none, una=lambda q: q.hide(), gi=lambda q: q.hide(), paw=lambda q: q.place(), frin=none, ring=none, wall=none, way=off_, glen=off_, town=off_, kit=off_, cup=gone, sw=gone, paper=gone, hat=gone,
                bird=none, gro=none, folk=lambda q: q.hide(), dust=lambda q: q.hide(), mist=lambda q: q.hide(), steam=lambda q: q.hide())
    for k, q in st.got.items():
        away[k](q)

    def need(k):
        if k not in st.got:
            had = "una" in st.got                               # building the lone hat may build her too; never hide her once she stands in the picture
            q = st.make[k]()
            st.got[k] = q
            for j in ((k,) if had else ("una", k)):
                if j in st.got:
                    away[j](st.got[j])
            calm()
        return st.got[k]

    for a in st.area:
        a.data.energy, a.visible_glossy = 0, False
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731
    mix = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k    # noqa: E731
    P = lambda x, y, z: V3((x, y, z))    # noqa: E731
    GOLD, ICE, WARM, ROSE = (1.0, 0.76, 0.46), (0.58, 0.76, 1.0), (1.0, 0.88, 0.70), (1.0, 0.66, 0.56)
    HE = M.Matrix.Scale(M.K, 4)

    def sunlight(d, e, col, ang=0.02):
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, col, ang
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    lies = lambda e: min(e, 0.80) if e < 0.93 else e          # the snow never lies level with the moss: that comes through in stripes  # noqa: E731

    def morn(ex=0.0, amb=0.42, sun=1.0, high=0.75, side=0.0, snow=0.0, disc=True, r=24.0, k=1.0, fogk=1.0):
        """Sunrise on the top. high: the sun's height in degrees above my eyes; side: how far it stands to the right."""
        need("top").set(True, t)
        st.got["top"].snow(snow)
        st.sky((0.62, 0.60, 0.60), (0.22, 0.34, 0.52), 1.0), BI.mist((0.72, 0.62, 0.52))
        sunlight((-0.06 - side / 900, -0.97, -0.16), 4.6 * sun, (1.0, 0.70, 0.40))
        st.sc.view_settings.exposure, st.amb.default_value = ex, amb
        need("peaks").set(True, only=None)
        need("fog").set(20 + t, mix((0.10, 0.13, 0.20), (0.330, 0.370, 0.490), k), mix((0.30, 0.32, 0.40), (0.880, 0.620, 0.440), k), 0.40 * fogk, 0.0, False)
        need("eve").set(k, 0.0, high if disc else None, tuple(cam), (side + cam.x, 900.0), r, 0.40 if disc else 0.17, 0.34)

    def gloam(ex=0.30, amb=1.5, fogl=None):
        """Late dusk in the village, his fog coming with him."""
        st.sky((0.075, 0.110, 0.165), (0.018, 0.032, 0.070), 1.0), BI.mist((0.08, 0.11, 0.16))
        sunlight((0.45, 0.30, -0.80), 0.8, (0.50, 0.68, 1.0))
        st.sc.view_settings.exposure, st.amb.default_value = ex, amb
        if fogl is not None:
            q = need("fog")
            q.o.location.x = TX
            q.set(8 + 3.0 * t, (0.085, 0.120, 0.175), (0.230, 0.290, 0.370), 0.42, fogl, False)

    def haze(ex=0.05, amb=1.0):
        """Inside the cloud, on the path."""
        st.sky((0.600, 0.620, 0.640), (0.420, 0.470, 0.530), 1.0), BI.mist((0.60, 0.62, 0.64))
        sunlight((0.45, 0.72, -0.52), 1.5, (1.0, 0.90, 0.76), 0.5)
        st.sc.view_settings.exposure, st.amb.default_value = ex, amb
        need("way").set(True, t, 1.6)
        q = need("mist")
        for k in range(14):
            a = V3((PX - 16 + 32 * ((k * 0.37 + 0.02 * t) % 1.0), 14 + 3.4 * (k % 7), 1.8 + 1.5 * (k % 3)))
            q.set(k, a, cam, 7.0 + 1.2 * (k % 4), 0.26, (0.62, 0.64, 0.66), 0.0)

    if st.got.get("fog"):
        st.got["fog"].o.location.x = 0.0
    una = lambda M0, face=None, **kw: need("una").pose(M0, dict(dict(lids=1.0 - 0.95 * blink(), smile=0.30), **(face or {})), **kw)    # noqa: E731
    HOME = tr((0.0, -0.35, 0.0))                                # where she stands on the rock
    hands2 = lambda Mu, c, up=0.0: (Mu @ G(P(c[0] - 0.052, c[1] + 0.090, c[2] - 0.026), P(0.22, -0.95, 0.24), P(0.95, 0.22, 0.06)), Mu @ G(P(c[0] + 0.052, c[1] + 0.090, c[2] - 0.026), P(-0.22, -0.95, 0.24), P(-0.95, 0.22, 0.06)))    # noqa: E731

    def waves(k, v, down=(-0.262, -0.025, 0.765)):
        """Her right arm: k 0 hanging, 1 up; v: how far it swings now."""
        a, b = V3(down), P(-0.385 + 0.10 * v, -0.10, 1.625)
        mid = P(-0.50, -0.20, 1.18)
        p = a * (1 - k) ** 2 + mid * 2 * k * (1 - k) + b * k * k
        F_ = P(-0.05, -0.12, -0.99).lerp(P(-0.18 + 0.42 * v, -0.10, 0.96), k) + P(-0.8, -0.5, 0) * 4 * k * (1 - k) * 0.5
        n_ = P(0.98, 0.05, -0.05).lerp(P(0.0, -0.99, -0.08), k)
        return HOME @ G(p, F_.normalized(), n_)

    def curls(k=0.12, th=0.15, who=0):
        need("una").g.hands[who].set((k, k + 0.03, k + 0.06, k + 0.10), th)

    def his(M0, k=0.0, col=(0.5, 0.5, 0.5), low=0.0, **kw):
        g = need("gi")
        g.fog(k, col, low)
        g.pose(M0 @ HE, **kw)
        return g

    def paw(at, F_, n_, curl=(0.10, 0.12, 0.15, 0.20), th=0.15, snow=False, tip=False):
        q = need("paw")
        for a, c, z in st.m["fogs"]:
            a.default_value, z.default_value = 0.0, 0.0
        q.set(curl, th)
        q.place(M.big(q.reach(at, F_, n_) if tip else at, F_, n_), snow)
        return q

    hero, wide = P(0, 0, 1.2), 3.0
    if w in ("hook", "wave"):
        tau = t if w == "hook" else t - T("end")
        morn(0.02)
        k = ease(tau, -0.55, 0.40) * (1 - ease(tau, 2.62, 3.45))
        v = S(2 * PI * 1.15 * (tau - 0.40)) * ease(tau, 0.30, 0.62) * (1 - ease(tau, 2.35, 2.75))
        una(HOME, dict(smile=0.38), nod=-0.05, hands=(waves(k, v), None), hint=(0.30 + 0.60 * k, 0.75 - 0.65 * k, -0.40), tilt=0.03 * v)
        curls(0.10 + 0.2 * (1 - k))
        F(0, (-3.0, -7.0, 3.6), (0, 0, 1.2), 3.0, 95, ICE), F(1, (1.5, -5.0, 0.4), (0, 0, 1.2), 2.0, 24, WARM)
        hero, wide = P(0, -0.35, 1.2), 9.0
    elif w == "live":
        morn(0.0, 0.5, disc=True, high=2.2, r=27.0)
        need("frin").set(f["cam"], f["lens"], t, 0.17)
        hero, wide = P(0, 0, 0), 30.0
    elif w == "notice":
        morn(0.05, 0.6, high=1.6)
        k = (u + 0.10) / (t1 - t0)
        p = P(-5.6 + 12.0 * k, -21.5 + 2.0 * k, 5.5 + 1.0 * k + 0.22 * S(2.4 * t))
        d = P(12.0, 2.0, 1.0 + 0.9 * C(2.4 * t)).normalized()
        x_ = d.cross(P(0, 0, 1)).normalized()
        R = Matrix((x_, d.cross(x_) * -1, d)).transposed()
        need("bird").set(tr(p) @ R.to_4x4() @ rot(0.25 * S(1.3 * t), 4, "Z") @ M.Matrix.Scale(2.1, 4), 1.0, 0.42 * t + 0.6 * max(0.0, S(1.1 * t)))
        need("frin").set(f["cam"], f["lens"], t, 0.14)
        hero, wide = p, 8.0
    elif w in ("low", "small"):
        morn(0.0, high=0.55 if w == "low" else 0.75)
        if w == "low":
            a, b, c = P(3.4, 5.4, 0), P(1.5, 1.7, 0), P(0, -0.35, 0)
            z = float(M.tz1(a.x, a.y))
            ln = (b - a).length + (c - b).length
            s = min(ln, max(0.0, 1.45 * (t - t0) * ln / (1.45 * (t1 - t0 - 0.55))))
            k1 = (b - a).length
            p, d = (a.lerp(b, s / k1), b - a) if s < k1 else (b.lerp(c, (s - k1) / (ln - k1)), c - b)
            g_ = 0.03 if math.hypot(p.x, p.y) < 1.45 else M.tz1(p.x, p.y) + 0.04
            ang = math.atan2(d.x, -d.y)
            end = ease(t, t1 - 0.80, t1 - 0.30)
            q = M.BT.stride(s, 0.96)
            q["feet"] = [tuple(x + (y - x) * end for x, y in zip(a_, b_)) for a_, b_ in zip(q["feet"], ((-0.085, 0, 0, 0), (0.085, 0, 0, 0)))]
            q["drop"] *= 1 - end
            una(tr((p.x, p.y, g_)) @ rot(ang * (1 - end), 4, "Z"), None, **q)
        else:
            una(HOME, dict(smile=0.35), nod=-0.04, turn=0.12 * S(0.9 * t))
        F(0, (-3.0, -7.0, 3.6), (0, 0, 1.2), 3.0, 190, ICE)
        hero, wide = P(0, -0.35, 1.0), 9.0
    elif w == "hat":
        morn(0.10, 0.75, high=0.60)
        k = ease(u, 0.20, 0.55) * (1 - ease(u, 1.15, 1.60))
        tug = 0.016 * max(0.0, S(2 * PI * 2.6 * (u - 0.55))) * ease(u, 0.55, 0.60) * (1 - ease(u, 1.10, 1.15))
        ds = []
        for s in (-1, 1):
            a, b = P(s * 0.262, -0.030, 0.770), P(s * 0.165, -0.115, 1.500 - tug)
            mid = P(s * 0.33, -0.33, 1.25)
            p = a * (1 - k) ** 2 + mid * 2 * k * (1 - k) + b * k * k
            ds.append(HOME @ G(p, P(-s * 0.10, -0.2, -0.97).lerp(P(-s * 0.48, 0.10, 0.87), k).normalized(), P(-s * 0.98, 0.05, 0.05).lerp(P(-s * 0.72, 0.62, -0.33), k).normalized()))
        una(HOME, dict(smile=0.40, gaze=(0, 5 * k)), nod=-0.03 + 0.05 * k, hands=tuple(ds), hint=(0.30 + 0.65 * k, 0.70 - 0.70 * k, -0.35))
        curls(0.34, 0.35, 0), curls(0.34, 0.35, 1)
        F(0, (-2.6, -6.0, 3.0), (0, -0.35, 1.45), 2.0, 330, WARM), F(1, (2.5, -6.0, 1.6), (0, -0.35, 1.45), 2.0, 90, ICE)
        hero, wide = P(0, -0.4, 1.48), 14.0
    elif w == "nohat":
        morn(0.0, 0.6, high=0.9)
        una(HOME, dict(smile=0.35))
        k = ease(u, 0.05, 0.80)
        need("frin").set(f["cam"], f["lens"], t, 0.10 + 0.52 * k, 1.3)
        F(0, L(-2, -1, 1), L(0, 0.4, -1), 1.5, 26, WARM)
        hero, wide = L(0, 0, -1.05), 6.0
    elif w == "lunch":
        morn(0.05, 0.62, high=0.45)
        Mu = tr((0.0, 0.42, 0.0))
        up = ease(t, T("sandwich") - 0.75, T("sandwich") - 0.12) * (1 - ease(t, T("sandwich") + 0.70, T("sandwich") + 1.25))
        chew = 0.10 * abs(S(2 * PI * 1.7 * t)) * ease(t, T("sandwich") + 0.55, T("sandwich") + 0.70)
        c = P(0, -0.30, 0.86).lerp(P(0.0, -0.215, 1.150), up)
        ds = [Mu @ G(c + P(s * 0.070, 0.035, -0.085), P(-s * 0.40, -0.45, 0.80), P(-s * 0.90, 0.10, -0.42)) for s in (-1, 1)]
        una(Mu, dict(smile=0.25, jaw=max(0.45 * up * ease(t, T("sandwich") - 0.35, T("sandwich") - 0.12) * (1 - ease(t, T("sandwich") + 0.08, T("sandwich") + 0.22)), chew)), drop=0.233, feet=((-0.10, -0.40, 0.0, 0.0), (0.11, -0.44, 0.0, 0.0)), knees=(0.10, 0.10), lean=0.06 + 0.08 * up, nod=0.05 + 0.08 * up, hands=tuple(ds), hint=(0.75, 0.10, -0.65), pack=False)
        curls(0.46, 0.45, 0), curls(0.46, 0.45, 1)
        need("sw").matrix_world = Mu @ tr(c) @ rot(-0.55 + 0.42 * up, 4, "X") @ M.Matrix.Scale(1.15, 4) @ tr((0, 0, -0.018))
        F(0, (-2.6, -6.0, 3.0), (0, 0.2, 1.0), 2.0, 300, WARM), F(1, (2.5, -6.0, 1.6), (0, 0.2, 1.0), 2.0, 90, ICE)
        hero, wide = P(0, 0.1, 1.0), 12.0
    elif w in ("sign", "steps"):
        morn(0.10, 0.9, high=1.5)
        F(0, (-3.6, -2.6, 2.6), (-2.3, 0.7, 0.9), 1.2, 95, WARM)
        hero, wide = P(-2.30, 0.68, 0.95), 3.0
    elif w in ("behind", "spectre"):
        morn(-0.05, 0.55, disc=False)
        st.got["peaks"].set(True, (0.40, 0.42, 0.50), (0.62, 0.54, 0.58), only="b")
        need("wall").set((0, -86, 2), 0.96, 0.86, (1.0, 0.85, 0.68))
        if w == "behind":
            k = u / (t1 - t0)
            stp = ease(t, T("big") - 0.10, T("fog") - 0.25)
            his(tr((13.0 - 7.0 * stp, -47.0, -26.5 - 0.5 * S(PI * stp))) @ rot(PI - 1.15 + 0.35 * k, 4, "Z"), 0.80, (0.70, 0.64, 0.62), 0.15, legs=((0.35 - 0.60 * stp, 0.10 + 0.5 * S(PI * stp)), (-0.25 + 0.5 * stp, 0.15)), arms=((-0.25 + 0.5 * stp, 0.12, 0.25), (0.25 - 0.5 * stp, 0.12, 0.25)), nod=0.10)
            hero, wide = P(-2.3, 0.7, 1.0), 6.0
        else:
            a = T("waved2")
            k = ease(t, a - 0.42, a + 0.16)
            v = S(2 * PI * 0.95 * (t - a - 0.16)) * ease(t, a + 0.05, a + 0.30)
            his(tr((0.0, -37.5, -26.8)) @ rot(PI, 4, "Z"), 0.965, (0.215, 0.250, 0.345), 0.02, arms=((0.10, 0.14, 0.22), (0.10 + 0.05 * k, 0.14 + (2.42 + 0.20 * v) * k, 0.22 + 0.30 * k)), nod=0.02, tilt=0.05 * k, curl=(0.06, 0.06, 0.08, 0.10), hands=(0.0, -0.9 * k))
            need("ring").set((0.0, -30.8, 4.9), tuple(cam), 12.2, 0.42)
            q = ease(t, a + 0.35, a + 0.60)                     # she looks at her own hands
            c = (0.0, -0.31, 1.12 - 0.05 * q)
            una(HOME, dict(smile=0.2), nod=-0.12 + 0.42 * q, turn=0.10 * S(1.1 * t) * (1 - q), hands=hands2(HOME, c), hint=(0.80, 0.25, -0.60))
            curls(0.52, 0.4, 0), curls(0.52, 0.4, 1)
            need("cup").matrix_world = HOME @ tr((c[0], c[1], c[2] - 0.045))
            hero, wide = P(0, -0.4, 1.3), 5.0
    elif w == "tea":
        morn(0.06, 0.68, high=0.80)
        a = T("supposed")
        sip = ease(t, a - 0.95, a - 0.45) * (1 - ease(t, a + 0.10, a + 0.60))
        c = P(0, -0.31, 1.13).lerp(P(0, -0.190, 1.345), sip)
        cock = 0.20 * ease(t, a + 0.95, a + 1.30) * (1 - ease(t, a + 1.75, a + 2.05))
        una(HOME, dict(smile=0.36 * (1 - 0.5 * sip)), nod=-0.03 - 0.06 * sip, tilt=cock, hands=hands2(HOME, c), hint=(0.85, 0.15, -0.55))
        curls(0.52, 0.4, 0), curls(0.52, 0.4, 1)
        need("cup").matrix_world = HOME @ tr((c.x, c.y, c.z - 0.045)) @ rot(-0.55 * sip, 4, "X")
        q = need("steam")
        for k in range(7):
            s = ((t * 0.55 + k / 7) % 1.0)
            q.set(k, HOME @ (c + P(0.02 * S(3 * t + k) + 0.05 * s, 0, 0.06 + 0.26 * s)), cam, 0.030 + 0.055 * s, 0.10 * S(PI * s), (1.0, 0.90, 0.78), 0.0)
        F(0, (-2.6, -6.0, 3.0), (0, -0.35, 1.3), 2.0, 300, WARM), F(1, (2.5, -6.0, 1.6), (0, -0.35, 1.3), 2.0, 90, ICE)
        hero, wide = P(0, -0.4, 1.3), 12.0
    elif w in ("scream", "itscr"):
        a = T("scream")
        k = ease(t, a - 0.02, a + 0.22)
        hop = max(0.0, S(PI * (t - a) / 0.34)) * 0.10 * (0 < t - a < 0.34)
        sh = S(2 * PI * 7.5 * t) * k
        ds = [HOME @ G(P(s * mix(0.12, 0.232, k), mix(-0.30, -0.27, k) + 0.01 * sh, mix(1.12, 1.33, k) + hop), P(-s * 0.10 + s * 0.25 * k, -0.35, 0.93), P(-s * mix(0.95, 0.15, k), mix(0.2, -0.97, k), 0.0)) for s in (-1, 1)]
        una(HOME @ tr((0.004 * sh, 0.03 * k, hop)), dict(smile=-0.65, jaw=mix(0.2, 1.80, k) + 0.08 * sh, lids=1.38, gaze=(0, 6)), nod=-0.12 * k, lean=-0.08 * k, hands=tuple(ds), hint=(0.85, 0.10, -0.55))
        for i in (0, 1):
            need("una").g.hands[i].set((0.06, 0.02, 0.05, 0.12), 0.05)
        q = t - a - 0.05                                        # the cup goes its own way
        c = P(0, -0.33, 1.08) if q < 0 else P(0.30 * q, -0.33 - 0.55 * q, 1.08 + 2.3 * q - 4.9 * q * q)
        if c.z > 0.0:
            need("cup").matrix_world = HOME @ tr(c) @ rot(5.0 * max(0, q), 4, "Y") @ rot(3.0 * max(0, q), 4, "X")
        if w == "scream":
            morn(0.10, 0.85, high=1.2)
            F(0, (-1.3, -2.2, 2.0), (0, -0.4, 1.45), 0.9, 48, WARM), F(1, (1.5, -2.0, 1.1), (0, -0.4, 1.45), 0.8, 18, ICE)
            hero, wide = P(0, -0.45, 1.45), 3.0
        else:
            morn(0.0, 0.62, high=1.3)
            v = S(2 * PI * 0.95 * (t - T("waved2") - 0.16)) * (1 - ease(u, 0.55, 0.95))
            paw(L(1.42 + 0.42 * v, -4.7 + 0.10 * abs(v), -13.0), Dv(-0.16 + 0.22 * v, 0.98, -0.12), Dv(0.03, 0.12, -0.99), (0.05, 0.05, 0.08, 0.12), 0.05)
            need("frin").set(f["cam"], f["lens"], t, 0.13)
            F(0, L(-6, 4, -2), L(2, -2, -13), 5.0, 560, WARM), F(1, (-3.0, -7.0, 3.6), (0, 0, 1.2), 3.0, 240, WARM)
            hero, wide = P(0, -0.35, 1.0), 14.0
    elif w == "ran":
        morn(0.0, 0.62, high=1.6)
        y = yran(T, t)
        x = float(M.trackx(y))
        dx = float(M.trackx(y + 0.1) - M.trackx(y)) / 0.1
        q = M.BT.stride(y, 0.96, 1.62, 2.4)
        q["lean"] = 0.24
        M0 = tr((x, y, M.tz1(x, y) + 0.05)) @ rot(math.atan2(dx, -1.0), 4, "Z")
        q["hands"] = tuple(M0 @ G(P(s * (0.30 + 0.09 * S(13 * t + s)), -0.02 + 0.05 * C(11 * t + 2 * s), 1.60 + 0.03 * S(17 * t)), P(s * (0.15 + 0.45 * S(13 * t + s)), 0.05, 0.95), P(0.0, -0.99, 0.10)) for s in (-1, 1))
        una(M0, dict(jaw=0.9), hint=(0.90, 0.15, -0.35), **q)
        need("frin").set(f["cam"], f["lens"], t, 0.11)
        F(0, (x - 3.0, y - 7.0, 4.0), (x, y, 1.0), 2.4, 260, WARM)
        hero, wide = P(x, y, 0.5), 14.0
    elif w in ("after", "three", "mine", "lost"):
        haze()
        a = T("mine")
        # her: she passes y = 0 just before his foot comes down
        y = -0.9 - RUN * (t - (a - 0.28))
        if w in ("after", "three"):
            y = ythree(T, t) if w == "three" else 2.6 + RUN * 0.72 * (t1 - t)
            z = M.pz1(px(y), y) + 0.02
            q = M.BT.stride(-y, 0.96, 1.62, 2.4)
            q["lean"] = 0.22
            fl = max(0.0, t - T("sorry") - 5)
            una(tr((PX + px(y), y, z)) @ rot(0.0, 4, "Z"), dict(jaw=0.75, lids=1.25, smile=0.0, gaze=(0, 3)), nod=-0.12, **q)
            del fl
        # him: one foot in the air for as long as she needs for three steps
        k = ease(t, T("after") - 0.4, a - 0.02) if w != "lost" else 1.0
        up = S(PI * k) ** 0.8 if 0 < k < 1 else 0.0
        if w != "lost":
            by = 24.0 - 9.5 * k
            his(tr((PX + 5.2, by, M.pz1(5.2, by) + mix(0.4, -2.7, ease(k, 0.55, 1.0)))), 0.24 if w == "mine" else 0.46, (0.60, 0.62, 0.64), 0.0, legs=((mix(-0.42, 0.42, k), 0.10 + 0.75 * up), (mix(0.36, -0.40, k), 0.12)), arms=((mix(0.30, -0.25, k), 0.14, 0.25), (mix(-0.25, 0.30, k), 0.14, 0.25)), nod=0.30)
        if w == "after":
            F(0, (PX - 1.5, y - 3.0, 2.6), (PX, y, 1.2), 1.6, 120, WARM)
            hero, wide = P(PX, y, 1.2), 8.0
        elif w == "three":
            F(0, (PX - 2.4, y - 0.6, 1.6), (PX, y, 0.4), 1.2, 70, WARM)
            hero, wide = P(PX + px(y), y, 0.4), 5.0
        elif w == "mine":
            q = t - a
            d = need("dust")
            for j in range(16):
                s = max(0.0, q) / 0.9
                aa = 2 * PI * j / 16
                e = 1.6 + 3.0 * s ** 0.5
                d.set(j, P(PX + 2.9 + C(aa) * e, 8.2 + S(aa) * e * 1.6, 0.4 + 0.8 * s + M.pz1(2.9, 8.2)), cam, 0.7 + 1.5 * s, 0.42 * (q > 0) * max(0.0, 1 - s) ** 1.2, (0.52, 0.47, 0.42), 0.0)
            h = max(0.0, t - (a + 0.03))                        # the hat hops off as she passes, turns over and lands
            f1 = min(1.0, h / 0.72)
            y0 = -0.9 - RUN * 0.31
            p = P(PX + mix(px(y0), 0.34, f1), mix(y0, 0.95, f1), 0.0)
            p.z = mix(1.50 + M.pz1(px(y0), y0), M.pz1(0.34, 0.95) + 0.02, f1) + 4 * f1 * (1 - f1) * 0.62
            q_ = M.BT.stride(-y * 0.7, 0.96, 1.62, 2.4)
            q_["lean"] = 0.22
            una(tr((PX + px(y), y, M.pz1(px(y), y) + 0.02)), dict(jaw=0.8, lids=1.25, smile=-0.2), hat=q <= 0, nod=-0.10, **q_)
            if q > 0:
                need("hat").matrix_world = tr(p) @ rot(-2 * PI * f1 + 0.0, 4, "X") @ rot(0.5 * f1, 4, "Z")
            F(0, (PX - 2.0, -3.5, 3.0), (PX + 0.5, 1.0, 0.6), 1.6, 90, WARM)
            hero, wide = P(PX + 0.5, 6.0, 1.0), 5.0
        else:
            hz = M.pz1(0.34, 0.95) + 0.02
            rr, g0, g1 = 0.185, t0 + 0.42, T("lost") + 0.62     # his forefinger slides under it, then goes up with it
            d = mix(-1.15, 0.26, ease(t, g0, g1))               # how far the tip has passed the middle of the hat
            lift = ease(t, g1 + 0.05, t1 + 0.12)
            e = min(max(d + 0.12, 0.0), 0.30) / 0.30
            z = hz + 2 * rr * math.sqrt(max(0.0, 1 - (1 - e) ** 2)) * 0.97
            up = 1.45 * lift
            q = P(PX + 0.34 - 0.10 * e, 0.95, z + up)
            need("hat").matrix_world = tr(q) @ rot(-0.30 * S(PI * e) + 0.05 * S(2.6 * t) * lift, 4, "Y") @ rot(0.5, 4, "Z") @ M.Matrix.Scale(1.25, 4)
            F_, n_ = P(-0.998, 0.0, 0.03 - 0.10 * lift).normalized(), P(0.03, 0.0, 0.998)
            tip = P(PX + 0.34 - d - 0.10 * e, 0.95, hz + rr * 0.86 + up)
            need("paw").set((0.03, 0.55, 0.72, 0.85), 0.55)
            need("paw").place(M.big(need("paw").reach(tip, F_, n_), F_, n_))
            for a_, c, z_ in st.m["fogs"]:
                a_.default_value, z_.default_value = 0.0, 0.0
            F(0, (PX - 1.8, -1.8, 2.6), (PX + 0.34, 0.95, 0.5), 1.4, 85, WARM), F(1, (PX + 2.5, -1.0, 1.8), (PX + 0.34, 0.95, 1.2), 1.4, 30, ICE)
            hero, wide = q + P(0, 0, 0.1), 4.0
    elif w == "never":
        morn(0.0, 0.5, high=2.0, r=26.0)
        need("frin").set(f["cam"], f["lens"], t, 0.20, 1.6)
        hero, wide = P(0, 0, 0), 30.0
    elif w == "feet":
        st.sky((0.62, 0.66, 0.70), (0.34, 0.46, 0.60), 1.0), BI.mist((0.55, 0.60, 0.64))
        sunlight((0.72, 0.34, -0.60), 3.6, (1.0, 0.86, 0.66))
        st.sc.view_settings.exposure, st.amb.default_value = -0.12, 0.85
        need("glen").set(True, t)
        q = need("mist")
        for k in range(14):
            a = V3((GX - 15 + 30 * ((k * 0.61 + 0.02 * t) % 1.0), -14 + 34 * ((k * 0.37) % 1.0), 15.0 + 1.0 * (k % 4)))
            q.set(k, a, cam, 5.0 + 0.8 * (k % 4), 0.12, (0.80, 0.80, 0.80), 0.0)
        need("frin").set(f["cam"], f["lens"], t, 0.13)
        hero, wide = P(GX, 4, 0), 30.0
    elif w in ("down", "yellow", "knock", "door"):
        hits = (T("knocked") + 0.02, T("knocked") + 0.46)
        al = t > hits[0] and (t * 2.2) % 1.0 < 0.5
        lit = [1.0] * 8
        gloam(dict(down=0.75, door=0.62).get(w, 0.42), 1.6)
        q = need("mist")
        for k in range(14):                                     # his fog comes down the slopes with him
            s = (-1, 1)[k % 2]
            come = ease(u, -0.4, 2.2) if w == "down" else 1.0
            a = V3((TX + s * (mix(26, 15.5, come) + 2.0 * S(0.3 * t + k)), -14 + 9.6 * (k // 2) + 1.2 * S(0.2 * t + 2 * k), 1.6 + 0.9 * (k % 3)))
            q.set(k, a, cam, 11.0 + 1.2 * (k % 4), 0.27, (0.120, 0.160, 0.220), 0.0)
        jump, roll = 0.0, 0.0
        if w == "knock":
            jump = jolt(t, hits, 0.42, 0.24)
            roll = 0.020 * S(26 * (t - hits[0])) * math.exp(-4.0 * max(0.0, (t - hits[0]) % 0.44)) * (t > hits[0])
            if any(0.0 < t - h < 0.09 or 0.16 < t - h < 0.21 for h in hits):
                lit[1] = 0.25
        if w == "door":                                         # one after the other
            for k, j in enumerate((4, 0, 5, 6, 2, 7, 3, 1)):
                lit[j] = 1.0 if t < T("nobody") + 0.30 + 0.17 * k + (0.22 if j == 1 else 0) else 0.0
        need("town").set(True, 1.0, lit, tuple(cam), 0.30, 1.0 if al and w in ("knock", "door") else 0.0, jump, roll)
        if w == "knock":
            r = min(1.0, max(0.0, max(math.exp(-((t - h) / 0.075) ** 2) for h in hits)))
            tip = P(TX + 4.86, 13.60, 1.75)                     # the door
            F_ = (tip - L(5.4, -8.6, -9.5)).normalized()
            n_ = Dv(-0.45, -0.80, 0.10)
            n_ = (n_ - F_ * n_.dot(F_)).normalized()
            paw(tip - F_ * 1.7 * (1 - r), F_, n_, (0.06, 0.98, 1.02, 1.05), 0.72, tip=True)
            F(0, (TX - 6.0, 4.0, 12.0), (TX + 4.0, 13.0, 3.0), 3.0, 700, ICE), F(1, (TX - 2.0, 16.0, 2.5), (TX + 2.0, 13.0, 3.0), 2.0, 260, GOLD)
        if w != "down":
            need("frin").set(f["cam"], f["lens"], t, 0.15)
        hero, wide = P(TX + 4.9, 13.6, 2.0), 20.0
    elif w == "gently":
        hits = (T("gently") + 0.42, T("gently") + 0.92)
        hp = jolt(t, hits, 0.115, 0.30)
        sw_ = sum(0.16 * S(5.2 * (t - h)) * math.exp(-1.1 * (t - h)) for h in hits if t > h)
        flick = 0.35 if any(0.0 < t - h < 0.06 or 0.13 < t - h < 0.17 for h in hits) else 1.0
        need("kit").set(True, t, hp, 0.0, flick, sw_)
        st.sky((0.05, 0.06, 0.09), (0.02, 0.03, 0.05), 1.0), BI.mist((0.05, 0.06, 0.09))
        st.sun.data.energy = 0.0
        st.sc.view_settings.exposure, st.amb.default_value = 0.34, 0.8
        Mu = tr((RX, 0.66, 0.0))
        k = ease(t, hits[0], hits[0] + 0.12)
        g_ = P(RX, -2, 1.3) - P(RX, 0.5, 1.45)
        del g_
        gz = 6.0 * S(2.1 * (t - hits[0])) * (t > hits[1] + 0.2)
        ds = [Mu @ G(P(s * 0.17, -0.36, 0.815 + 0.35 * hp), P(-s * 0.30, -0.95, 0.02), P(0.0, 0.05, -1.0)) for s in (-1, 1)]
        una(Mu @ tr((0, 0, -0.40 + 0.6 * hp)), dict(smile=0.05, jaw=0.35 * k, lids=1.0 + 0.32 * k - (0.95 * blink(1.2) if t < hits[0] - 0.2 else 0), gaze=(gz, 6 * k)), hat=False, pack=False, lean=0.10 - 0.10 * k, nod=-0.05 - 0.10 * k, turn=0.0, hands=tuple(ds), hint=(0.85, 0.20, -0.50))
        r = min(1.0, max(math.exp(-((t - h) / 0.085) ** 2) for h in hits))
        F_, n_ = P(0.05, -0.10, -0.99).normalized(), P(0.0, -0.99, 0.10)
        paw(P(RX + 0.32, 2.35 - 0.62 * r, 1.16), F_, n_, (0.05, 0.98, 1.02, 1.05), 0.72, tip=True)
        F(0, (RX - 1.0, -1.7, 1.9), (RX, 0.5, 1.4), 0.9, 17, WARM), F(1, (RX + 1.6, -1.2, 1.2), (RX, 0.5, 1.4), 0.8, 6, ICE), F(2, (RX - 1.2, 1.75, 2.9), (RX + 0.3, 2.4, 1.8), 0.6, 42, ICE)
        hero, wide = P(RX, 0.5, 1.4), 4.0
    elif w == "spire":
        st.sky((0.74, 0.72, 0.68), (0.36, 0.52, 0.68), 1.0), BI.mist((0.68, 0.70, 0.70))
        sunlight((0.52, 0.66, -0.50), 3.8, (1.0, 0.86, 0.66))
        st.sc.view_settings.exposure, st.amb.default_value = -0.10, 0.85
        need("town").set(True, 0.0, (0,) * 8, tuple(cam))
        up = ease(t, T("left") - 0.35, T("left") + 0.15)
        need("folk").set(P(TX, 0, 0), t, up)
        una(tr((TX + 0.35, 40.4, 0.03)) @ rot(PI + 0.10, 4, "Z"), dict(smile=0.1), hat=False, pack=False, nod=-0.10 - 0.42 * up)
        need("hat").matrix_world = tr((TX + M.KIRK.x, M.KIRK.y, M.TIP - 0.30)) @ rot(0.50, 4, "X") @ rot(0.12, 4, "Y") @ rot(0.4 + 0.06 * S(1.7 * t), 4, "Z") @ M.Matrix.Scale(3.6, 4)
        hero, wide = P(TX - 1.0, 50.0, 12.0), 12.0
    elif w == "weeks":
        k = u / (t1 - t0)
        d = (k * 5.5) % 1.0                                     # days go by
        lgt = max(0.0, S(PI * d)) ** 0.6
        morn(-0.25 + 0.30 * lgt, 0.30 + 0.35 * lgt, 0.35 + 0.65 * lgt, 0.1 + 3.4 * S(PI * d), 100 * (d - 0.5) * 2, lies(ease(k, 0.10, 0.62)), True, 24.0, 0.45 + 0.55 * lgt)
        hero, wide = P(0, 0, 0.5), 9.0
    elif w == "still":
        morn(0.0, 0.70, 0.9, 1.0, snow=1.0)
        F_, n_ = Dv(-0.22, 0.86, -0.46).normalized(), Dv(-0.02, -0.46, -0.88).normalized()
        w0 = L(0.62, -2.10, -9.6)
        paw(w0, F_, n_, (0.10, 0.13, 0.17, 0.24), 0.10, True)
        q = w0 + F_ * 1.62 - n_ * 0.45 + P(0, 0, 0.02)          # somebody has moved in
        need("gro").set(tr(q) @ rot(0.55, 4, "Z") @ M.Matrix.Scale(2.0, 4), 0.75 * S(1.1 * t) * abs(S(1.1 * t)) ** 0.2, 0.0)
        need("frin").set(f["cam"], f["lens"], t, 0.12, 0.3)
        F(0, L(-5, 5, -4), q, 3.0, 330, WARM)
        hero, wide = q, 9.0
    elif w == "half":
        morn(0.05, 0.80, high=1.0, snow=0.45)
        c = M.SEAT + P(0.02, -0.02, 0.424)
        need("paper").matrix_world = tr(c) @ rot(0.2, 4, "Z")
        need("sw").matrix_world = tr(c + P(0.0, 0.0, 0.006)) @ rot(0.55, 4, "Z") @ M.Matrix.Scale(1.25, 4)
        k = ease(t, T("rock") - 0.45, T("rock") + 0.35)
        F_, n_ = P(-0.52, 0.72, -0.46).normalized(), P(-0.30, -0.40, -0.86)
        F_ = (c + P(0.27, -0.16, 0.16) - L(1.6, -1.9, -4.2)).normalized()
        n_ = Dv(-0.35, -0.85, -0.10)
        n_ = (n_ - F_ * n_.dot(F_)).normalized()
        paw(c + P(0.27, -0.16, 0.20) - F_ * 2.2 * (1 - k), F_, n_, (0.05, 0.92, 0.98, 1.02), 0.70, tip=True)
        F(0, (-3.0, -4.0, 4.0), (0, 0.4, 0.4), 2.0, 480, WARM)
        hero, wide = c, 14.0
    elif w == "show":
        morn(0.0, 0.62, high=0.9)
        k = ease(t, T("show") - 0.55, T("show") + 0.75)
        paw(L(1.20, -4.1 - 3.6 * k, -13.0), Dv(-0.12, 0.98 - 0.3 * k, -0.14), Dv(0.03, 0.12, -0.99), (0.08 + 0.4 * k, 0.08 + 0.4 * k, 0.10 + 0.4 * k, 0.14 + 0.4 * k), 0.15)
        una(HOME, dict(smile=0.35), nod=-0.05, turn=0.10 * S(0.8 * t))
        need("frin").set(f["cam"], f["lens"], t, 0.13)
        F(0, L(-6, 4, -2), L(2, -2, -13), 5.0, 560, WARM), F(1, (-3.0, -7.0, 3.6), (0, 0, 1.2), 3.0, 240, WARM)
        hero, wide = P(0, -0.35, 1.0), 14.0
    elif w == "stand":
        morn(-0.05, 0.62, sun=0.42, disc=False)
        st.got["peaks"].set(True, (0.40, 0.42, 0.50), (0.62, 0.54, 0.58), only="b")
        his(tr((0.4, -33.5, -26.2)) @ rot(PI + 0.03, 4, "Z"), 0.10, (0.52, 0.50, 0.54), 0.62, arms=((0.10, 0.10, 0.20), (0.10, 0.10, 0.20)), nod=0.16 + 0.03 * S(1.2 * t), tilt=0.05 * S(0.8 * t))
        una(HOME, dict(smile=0.3), nod=-0.30, turn=0.05 * S(0.9 * t))
        F(1, (3.0, 5.0, 2.6), (0, -0.4, 1.3), 1.4, 60, WARM)
        hero, wide = P(0, -0.4, 1.3), 9.0
    del np
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide * 1.5
    d.focus_distance = focus(st, f)


def movers(st):
    import bpy
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    import munro as M
    g = st.got
    ok = lambda obs: [o for o in obs if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(una=ok(g["una"].objs()), paw=[g["paw"].h.ob], hat=ok(M.fam(g["hat"])), cup=ok(M.fam(g["cup"])), sw=ok(M.fam(g["sw"])), bird=ok(g["bird"].ob), gro=ok(g["gro"].ob), folk=ok(g["folk"].objs())), ("gi_", "pw_", "mn_fr", "mn_twg", "mn_mist", "mn_dust", "mn_steam", "mn_ring", "mn_wallc", "mi_", "mn_pk")


PAIRS = (("una", "cup"), ("una", "sw"), ("paw", "hat"), ("paw", "sw"), ("paw", "gro"), ("una", "folk"))
BLACK = []

CAPS = [("showed-0.10", "scream+0.20", 420), ("stand-0.42", "first-0.70", 1660)]
RIDE = [("e1-0.15", "after-0.25", 0.0), ("three2-0.20", "mine-0.28", 0.25)]

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.5, fadein=0.01, **k):
    """The squeezebox; bar: 0..5, two and three quarter seconds each."""
    return ("box84", at, to, vol, dict(loop=False, start=0.02 + 2.72 * bar, fade=fade, fadein=fadein, **k))


def lone(at, to, vol, bar=0, fade=0.9, fadein=0.05, **k):
    """The low whistle; bar: 0..3, 3.94 s each."""
    return ("lone84", at, to, vol, dict(loop=False, start=0.02 + 3.944 * bar, fade=fade, fadein=fadein, **k))


TOP = lambda a, b, v=0.22, start=0.0, **k: ("top84", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
FOG = lambda a, b, v=0.24, start=0.0, **k: ("fog84", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
DUSK = lambda a, b, v=0.22, start=0.0, **k: ("dusk84", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
CLOCK = lambda a, b, v=0.18, start=0.0, **k: ("kitchen_clock", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
RUNS = lambda a, b, v=0.34, start=0.0, **k: ("runs84", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731

MIX = [
    # my shadow waved at me
    TOP("0", "a2-0.12", 0.24, 1.0, fadein=0.15), tune("0+0.30", "a2-0.05", 0.26, 0, 0.7),
    # I live up on the mountain, and I notice things
    TOP("a2-0.12", "b1-0.15", 0.30, 5.0), one("stone84", "a2-0.05", 1.9, 0.20), one("raven76", "notice-0.60", 2.4, 0.28),
    # it is smaller than I would like
    TOP("b1-0.15", "b2-0.15", 0.20, 0.5), ("walk_leaves", "b1-0.15", "smaller-0.40", 0.12, dict(LOOP, lp=2600)), tune("b1-0.10", "b3-0.40", 0.24, 1, 0.8), one("arm84b", "smaller-0.20", 2.2, 0.14, 0.6),
    # a red hat
    TOP("b2-0.15", "b3-0.15", 0.18, 6.0), one("wool_coat", "b2+0.05", 1.5, 0.16), one("stone84", "dont-0.30", 1.7, 0.16),
    # a sandwich
    TOP("b3-0.15", "c1-0.17", 0.18, 3.0), one("paper84", "b3+0.10", 0.9, 0.26), one("crust_bite", "sandwich-0.10", 1.0, 0.22),
    # the sign
    TOP("c1-0.17", "big-0.45", 0.22, 8.0), one("sign_flip", "c1-0.10", 1.4, 0.12), FOG("big-0.45", "c2-0.17", 0.34), one("boomfar84", "big-0.05", 2.9, 0.40, 0.03),
    one("crunch84a", "three1-0.30", 0.62, 0.28, 0.02), one("crunch84b", "three1+0.02", 0.62, 0.28, 0.02), one("crunch84c", "three1+0.34", 0.62, 0.28, 0.02), one("boomfar84", "three1+0.72", 1.3, 0.34, 0.03, fade=0.4),
    # I've never seen it
    TOP("c2-0.17", "d1-0.17", 0.26, 2.0), one("arm84b", "never+0.62", 2.2, 0.22, 1.0), one("grouse84", "always+0.15", 1.35, 0.20, 0.03), lone("never-0.10", "d1-0.25", 0.18, 0, 0.6),
    # anyway
    TOP("d1-0.17", "showed-0.28", 0.18, 4.0), tune("d1-0.10", "showed-0.30", 0.23, 3, 0.45), one("satin_slip", "supposed-0.90", 1.0, 0.14),
    # I waved
    FOG("showed-0.28", "scream-0.10", 0.22, 5.0), ("halo84", "showed-0.20", "scream-0.10", 0.24, dict(ONE, fade=0.10, fadein=0.2, start=0.3)), one("arm84a", "waved2-0.10", 1.35, 0.44, 1.0), one("arm84b", "waved2+0.75", 0.75, 0.30, 0.7, fade=0.1),
    # it screamed
    TOP("scream-0.10", "d2-0.15", 0.10, 9.0), one("scream84", "scream+0.05", 4.1, 1.05, 0.05, fade=0.5), one("mug84", "scream+1.20", 2.0, 0.34, 0.03),
    TOP("d2-0.15", "e1-0.15", 0.18, 1.5), one("stone84", "d2+0.10", 1.35, 0.20),
    # and it ran
    RUNS("e1-0.15", "after-0.25", 0.34), TOP("e1-0.15", "after-0.25", 0.16, 4.0), tune("e1-0.10", "after-0.25", 0.20, 4, 0.25),
    FOG("after-0.25", "f2-0.15", 0.30, 2.0), RUNS("after-0.25", "three2-0.20", 0.20, 1.2, lp=2400), one("boomfar84", "after+0.42", 1.5, 0.34, 0.03),
    one("crunch84a", "three2+0.03", 0.62, 0.42, 0.02), one("crunch84b", "three2+0.45", 0.62, 0.42, 0.02), one("crunch84c", "three2+0.88", 0.62, 0.42, 0.02),
    one("boom84", "mine+0.00", 3.0, 0.48, 0.03, fade=0.6), one("hat84", "mine+0.02", 1.4, 0.24, 0.03), RUNS("mine+0.10", "f1-0.10", 0.16, 0.6, lp=1800),
    # it lost its hat
    one("slide84", "f1+0.25", 1.35, 0.26, 0.05), one("boomfar84", "village-0.55", 2.6, 0.24, 0.03),
    # the village
    DUSK("village-0.95", "gently-0.55", 0.22, 1.2), lone("village-0.90", "knocked-0.25", 0.18, 2, 0.5),
    one("knock84a", "knocked+0.02", 0.42, 0.95, 0.03, fade=0.03), one("knock84b", "knocked+0.46", 1.7, 1.0, 0.03), ("alarm84", "knocked+0.62", "f4-0.18", 0.10, dict(LOOP, fadein=0.05, fade=0.4)),
    CLOCK("gently-0.55", "f3-0.15", 0.20, 1.0), one("hop84a", "gently+0.42", 0.48, 0.85, 0.03, fade=0.03), one("hop84b", "gently+0.92", 1.5, 0.95, 0.03),
    # nobody came to the door
    DUSK("f3-0.15", "f4-0.15", 0.20, 6.5), one("lights84", "nobody+0.30", 2.1, 0.36, 0.02),
    # where it would see it
    ("rice_hush", "f4-0.15", "g1-0.15", 0.10, dict(LOOP, lp=1500)), ("crowd_low", "f4-0.15", "left+0.40", 0.12, dict(LOOP, fade=0.6)), one("church_bell", "left+0.45", 2.4, 0.24, 0.30, fade=0.9),
    # eleven weeks
    one("weeks84", "g1-0.15", 2.65, 0.44, fade=0.3), ("snow_hush", "still-0.55", "g2-0.15", 0.26, dict(LOOP)), one("grouse84", "still+0.55", 1.4, 0.18, 0.03), lone("g1+0.10", "g2-0.10", 0.20, 0, 1.0),
    # half a sandwich
    TOP("g2-0.15", "h1-0.15", 0.18, 7.0), one("paper84", "half-0.35", 1.5, 0.30), one("stone84", "rock-0.45", 1.6, 0.18), tune("g2+0.25", "h1-0.20", 0.24, 0, 0.6),
    # and I let it go first
    TOP("h1-0.15", "end", 0.24, 0.0), one("stone84", "show-0.55", 1.8, 0.20), tune("h1-0.05", "stand-0.42", 0.20, 2, 0.6), lone("stand-0.40", "first-0.35", 0.20, 1, 0.7), tune("first+0.05", "end", 0.26, 4, 0.5),
]
SOUND = dict(drone=[("0", 0.0), ("c1", 0.0), ("big", 0.36), ("three1+0.5", 0.42), ("c2", 0.10), ("d1", 0.0), ("showed", 0.10), ("waved2", 0.30), ("scream", 0.0), ("after-0.2", 0.16), ("mine", 0.30), ("f1", 0.05), ("village", 0.18), ("knocked", 0.26),
                    ("gently", 0.05), ("f4", 0.0), ("still", 0.06), ("g2", 0.0), ("end", 0.0)],
             booms=[("big-0.05", 0.22), ("mine", 0.34)], heart=[], sting=[])
EP = dict(
    slug="waved", look="munro", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[],
    spoken={},
    pairs=PAIRS, black=BLACK, steady=60.0,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="My shadow waved at me this morning. ... I hadn't waved.", pre=0.45, post=0.60, marks={"shadow1": "shadow", "waved1": "waved", "hadnt": "hadn't"}),
        dict(id="a2", text="I live up on the mountain. ... It's just me up here. ... So I notice things.", post=0.55, marks={"live": "live", "justme": "just", "notice": "notice"}),
        dict(id="b1", text="I only have a shadow when the sun is low. ... It's smaller than I'd like.", post=0.55, marks={"only": "only", "low": "low", "smaller": "smaller"}),
        dict(id="b2", text="It wears a red hat. ... I don't have a red hat.", post=0.60, marks={"redhat": "red", "dont": "don't"}),
        dict(id="b3", text="Once, it sat down and ate a sandwich. ... I was standing.", post=0.70, marks={"sat": "sat", "sandwich": "sandwich", "standing": "standing"}),
        dict(id="c1", text="There's a sign at the top. ... It says something big walks behind you, in the fog. ... One step, for every three of yours.", post=0.60, marks={"sign": "sign", "big": "big", "fog": "fog", "onestep": "One", "three1": "three"}),
        dict(id="c2", text="I've never seen it. ... And I'm always here.", post=0.80, marks={"never": "never", "always": "always"}),
        dict(id="d1", text="Anyway. ... A shadow is supposed to do what you do. ... So one morning, I showed it. ... I waved.", post=0.45, marks={"anyway": "Anyway", "supposed": "supposed", "showed": "showed", "waved2": "waved"}),
        dict(id="scream", hold=1.9),
        dict(id="d2", text="It screamed.", post=0.45, marks={"screamed": "screamed"}),
        dict(id="e1", text="And it ran. ... So I went after it, to say sorry. ... Three of its steps. ... One of mine.", post=0.75, marks={"ran": "ran", "after": "after", "sorry": "sorry", "three2": "Three", "mine": "mine"}),
        dict(id="f1", text="It lost its hat. ... So I took it down to the village.", post=0.65, marks={"lost": "lost", "hat2": "hat", "village": "village"}),
        dict(id="f2", text="It lives in the yellow house. ... I knocked. ... Very gently.", post=0.75, marks={"yellow": "yellow", "knocked": "knocked", "gently": "gently"}),
        dict(id="f3", text="Nobody came to the door.", post=0.55, marks={"nobody": "Nobody", "door": "door"}),
        dict(id="f4", text="So I left the hat where it would see it.", post=0.90, marks={"left": "left", "seeit": "see"}),
        dict(id="g1", text="It didn't come back for eleven weeks. ... I stood very still, the whole time.", post=0.70, marks={"back": "back", "eleven": "eleven", "still": "still"}),
        dict(id="g2", text="Then, on Sunday, there was half a sandwich on my rock.", post=0.95, marks={"sunday": "Sunday", "half": "half", "rock": "rock"}),
        dict(id="h1", text="So I don't show it things anymore. ... I just stand here. ... And I let it go first.", post=0.25, marks={"show": "show", "stand": "stand", "first": "first"}),
        dict(id="tip", hold=1.3),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
