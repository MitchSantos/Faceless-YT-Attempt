"""Nightmare Minutes EP70, told: Put Your Back to the Door (after the bannik, the spirit of the bathhouse in East Slavic folklore). No gore.
Clue for the eyes: the first hand is small and has a red thread round the wrist. The hand that touches my father and my sister is large and shaggy. The red thread is mine."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

DK = 0.16                                                       # how high the boards in front of the door are
YP, YH = -0.78, -0.32                                                      # where one stands on them


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            k = ease(t, a, b)
            return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return keys[-1][1]


SHOTS = (("0", "b1-0.35", "hook"), ("b1-0.35", "lives-0.25", "old"), ("lives-0.25", "b2-0.30", "lives"), ("b2-0.30", "c1-0.30", "sew"), ("c1-0.30", "d1-0.35", "rule"), ("d1-0.35", "p1-0.30", "dad"),
         ("p1-0.30", "d2-0.30", "dadw"), ("d2-0.30", "n1-0.30", "sis"), ("n1-0.30", "d3-0.30", "sisw"), ("d3-0.30", "keep-0.40", "print"), ("keep-0.40", "e1-0.35", "pegs"), ("e1-0.35", "waited2-0.35", "turn"),
         ("waited2-0.35", "e2-0.40", "nobody"), ("e2-0.40", "anyway-0.30", "look"), ("anyway-0.30", "f1-0.45", "said"), ("f1-0.45", "wall-0.45", "cold"), ("wall-0.45", "stayed-0.45", "wood"), ("stayed-0.45", "f2-0.35", "stove"),
         ("f2-0.35", "g1-0.45", "never"), ("g1-0.45", "outside-0.45", "spring"), ("outside-0.45", "h1-0.45", "inside"), ("h1-0.45", "i1-0.45", "pane"), ("i1-0.45", "somebody-0.35", "again"), ("somebody-0.35", "be1+0.55", "ash"),
         ("be1+0.55", "end", "end"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T("end")


# ---------------------------------------------------------------- the cameras
def _camera():
    import dstage
    T = dstage.Clock(dict(slug="warm"))
    PX_, TX, LX_, LY_, WX_, WY_ = 60.0, 100.0, -1.6, -6.4, -1.5, -8.6
    crack = lambda k: ((-0.12 + 0.03 * k, 0.94 - 0.08 * k, 1.18 - 0.03 * k), (0.02, -0.9, 0.99), 17.5)    # noqa: E731  from the dark, the first and the last picture
    A = {
        "hook": (("0", *crack(0)), ("0+3.6", *crack(1)), ("1", *crack(1.05))),
        "old": (("0", (1.75, -8.6, 1.50), (-0.25, 0, 1.62), 25), ("1", (1.15, -6.7, 1.42), (-0.22, 0, 1.52), 26)),
        "lives": (("0", (-0.92, -1.95, 0.72), (-0.02, -0.16, 0.50), 30), ("1", (-0.72, -1.62, 0.66), (-0.02, -0.02, 0.50), 31)),
        "sew": (("0", (TX, -1.42, 1.44), (TX, 0, 1.44), 28), ("cold1-0.62", (TX, -1.36, 1.46), (TX, 0, 1.46), 28), ("cold1+0.02", (TX, -1.36, 0.58), (TX, 0, 0.58), 28), ("1", (TX, -1.30, 0.57), (TX, 0, 0.57), 28)),
        "rule": (("0", (0.46, -2.60, 1.62), (-0.06, YP, 1.60), 32), ("1", (0.38, -2.22, 1.62), (-0.07, YP, 1.62), 33)),
        "dad": (("0", (1.30, -0.12, 1.62), (0.04, -0.66, 1.36), 23), ("1", (1.16, -0.12, 1.60), (0.04, -0.66, 1.37), 23.5)),
        "dadw": (("0", (0.18, -2.10, 1.70), (0.0, YP, 1.64), 35), ("1", (0.13, -1.94, 1.70), (0.0, YP, 1.65), 36)),
        "sis": (("0", (-0.10, 1.02, 1.30), (0.0, -0.9, 0.98), 18.5), ("1", (-0.07, 0.95, 1.27), (0.0, -0.9, 0.98), 18.5)),
        "sisw": (("0", (-0.20, -2.00, 1.16), (0.0, YP, 1.05), 34), ("1", (-0.15, -1.82, 1.16), (0.0, YP, 1.06), 35)),
        "print": (("0", (0.10, -0.62, 1.36), (-0.02, -2.6, 1.02), 27), ("1", (0.12, -1.25, 1.34), (-0.02, -3.2, 1.02), 28)),
        "pegs": (("0", (PX_ - 0.42, -2.55, 1.40), (PX_ - 0.36, 0, 1.30), 24), ("0+0.30", (PX_ - 0.38, -2.52, 1.40), (PX_ - 0.32, 0, 1.30), 24), ("1-0.50", (PX_ + 1.16, -0.86, 1.62), (PX_ + 1.20, 0, 1.61), 29), ("1", (PX_ + 1.18, -0.74, 1.64), (PX_ + 1.23, 0, 1.63), 30)),
        "turn": (("0", (0.06, -2.75, 1.26), (0.0, YP, 1.04), 30), ("1", (0.03, -2.15, 1.27), (0.0, YP, 1.15), 32)),
        "nobody": (("0", (1.95, -1.22, 1.18), (0.02, -0.40, 1.04), 28), ("1", (1.75, -1.18, 1.18), (0.02, -0.40, 1.04), 28)),
        "look": (("0", (0.02, -0.86, 1.34), (0.0, -3.0, 1.12), 27), ("1", (0.02, -0.98, 1.33), (0.0, -3.0, 1.12), 29)),
        "said": (("0", (0.12, -1.86, 1.32), (0.0, YP, 1.27), 35), ("1", (0.07, -1.58, 1.31), (0.0, YP, 1.29), 36)),
        "cold": (("0", (1.95, -5.6, 1.55), (-0.25, 0.1, 1.52), 25), ("1", (1.35, -4.2, 1.42), (-0.20, 0.1, 1.42), 26)),
        "wood": (("0", (-2.45, -3.55, 1.22), (-2.78, 0, 1.00), 26), ("1", (-2.60, -3.25, 1.12), (-2.80, 0, 0.92), 26)),
        "stove": (("0", (-0.20, 0.72, 1.32), (-0.66, 2.50, 0.98), 21), ("1", (-0.26, 0.86, 1.30), (-0.68, 2.50, 0.98), 21.5)),
        "never": (("0", (0.32, -4.55, 0.42), (0.05, -3.02, 0.14), 34), ("0+0.7", (0.32, -4.60, 0.44), (0.05, -3.02, 0.15), 34), ("1", (0.36, -5.25, 1.12), (0.16, -3.02, 0.80), 29)),
        "spring": (("0", (LX_ + 1.45, LY_ - 4.3, 1.38), (LX_ + 0.10, LY_, 1.34), 26), ("1", (LX_ + 0.95, LY_ - 3.2, 1.36), (LX_ + 0.10, LY_, 1.38), 27)),
        "inside": (("0", (LX_ + 0.42, LY_ - 1.95, 1.34), (LX_ + 0.10, LY_, 1.44), 30), ("1", (LX_ + 0.24, LY_ - 1.45, 1.38), (LX_ + 0.10, LY_, 1.47), 31)),
        "pane": (("0", (WX_ - 0.10, WY_ - 1.25, 1.45), (WX_ + 0.02, WY_, 1.40), 32), ("moved-0.45", (WX_ - 0.13, WY_ - 1.15, 1.44), (WX_ + 0.02, WY_, 1.41), 32), ("1", (WX_ - 0.13, WY_ - 0.98, 1.43), (WX_ + 0.02, WY_, 1.42), 32)),
        "again": (("0", (0.75, -6.1, 1.45), (-0.05, 0, 1.22), 26), ("1", (-0.34, -2.35, 1.16), (-0.20, 0.3, 1.10), 28)),
        "ash": (("0", (-1.06, 1.22, 0.98), (-1.10, 1.86, 0.24), 27), ("somebody", (-1.06, 1.22, 0.98), (-1.10, 1.86, 0.25), 27), ("1", (-1.07, 1.22, 1.00), (-1.11, 1.95, 0.40), 27)),
        "end": (("0", *crack(0.9)), ("n2", *crack(1)), ("tip", *crack(1)), ("1", *crack(0))),
    }
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        for i, (u, p, q, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(u) if u in ("0", "1") else t1 - float(u[2:]) if u.startswith("1-") else t0 + float(u[2:]) if u.startswith("0+") else T(u)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
    return out


# ---------------------------------------------------------------- the world
def build(st):
    import bpy
    import birch as BI
    import banya as M
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 1400
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives
    lp, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.all_mats()
    st.got = {}
    st.make = dict(house=lambda: M.Banya(m, sc), yard=lambda: M.Yard(m, random.Random(3)), stack=lambda: M.Stack(m), line=lambda: M.Line(m), pegs=lambda: M.Pegs(m), towel=lambda: M.Towel(m), window=lambda: M.Window(m),
                   papa=lambda: M.Dad(m, m["dadlin"]), mom=lambda: M.Mom(m), nina=lambda: M.kin(m, "nina", 0.70, "hsis", "girl", m["sislin"]), me=lambda: M.me(m), me2=lambda: M.me(m, True), lapa=lambda: M.Lapa("lapa", m, -1),
                   my=lambda: M.myarm(m), my2=lambda: M.myarm(m, "my2_", -1), clean=lambda: M.myarm(m, "myc_", 1, False), pail=lambda: M.pail(m), ven=lambda: M.venik(m), puff=lambda: M.E.Puffs("st", 26, True), br=lambda: M.E.Puffs("br", 10, True),
                   flakes=lambda: M.CN.Snow(900, 4), thaw=lambda: M.Thaw(m), moon=lambda: M.CN.Moon(m), fire=lambda: M.stovefire(m, sc))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.says = {k: BI.words(EP["slug"], v) for k, v in dict(papa=("p1",), nina=("n1", "n2")).items()}
    st.hero = V3((0, 0, 1.0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 32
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


WARM, PALE, BLUE, LAMP = (1.0, 0.80, 0.56), (0.88, 0.94, 1.0), (0.55, 0.72, 1.0), (1.0, 0.68, 0.36)
YARD = ("hook", "old", "lives", "rule", "dad", "dadw", "sis", "sisw", "print", "turn", "nobody", "look", "said", "never", "again", "end", "pane")


def animate(st, f):
    import bpy
    import birch as BI
    import banya as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = f["cam"].translation.copy()
    cam3 = f["cam"].to_3x3()
    L = lambda x, y, z: f["cam"] @ V3((x, y, z))    # noqa: E731
    Dv = lambda x, y, z: cam3 @ V3((x, y, z))    # noqa: E731
    at = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.9) - 2.1) / 0.10)    # noqa: E731  1 = shut
    away = dict(house=lambda q: q.set(False, lamp=None), yard=lambda q: q.set(False), stack=lambda q: q.set(q.k or 1.0, False), line=lambda q: q.set(False), pegs=lambda q: q.set(False), towel=lambda q: q.set(False), window=lambda q: q.set(False),
                papa=lambda q: q.hide(), mom=lambda q: q.hide(), nina=lambda q: q.hide(), me=lambda q: q.hide(), me2=lambda q: q.hide(), lapa=lambda q: q.gone(), my=lambda q: q.place(), my2=lambda q: q.place(), clean=lambda q: q.place(),
                pail=lambda q: setattr(q[0], "matrix_world", M.FAR), ven=lambda q: setattr(q, "matrix_world", M.FAR), puff=lambda q: q.hide(), br=lambda q: q.hide(), flakes=lambda q: q.set(0.0),
                thaw=lambda q: q.set(None), moon=lambda q: q.set(cam, None), fire=lambda q: q(None, t, cam))
    for k, q in st.got.items():
        away[k](q)

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            away[k](st.got[k])
            calm()
            if k in ("papa", "nina"):
                M.coated(st.got[k], st.m, w == ("stove" if k == "papa" else "never"))
        return st.got[k]
    for a in st.area:
        a.data.energy = 0
    for k, o_ in (("papa", w == "stove"), ("nina", w == "never")):
        if k in st.got:
            M.coated(st.got[k], st.m, o_)
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731

    def light(sun, col, d, amb, exp, lo, hi, mist, soft=0.02):
        st.sky(lo, hi, 1.0), BI.mist(mist)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = sun, col, soft
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, st.sc.view_settings.exposure = amb, exp
    night = lambda exp=0.75, amb=1.5, d=(0.45, 0.55, -0.62), sun=1.3: light(sun, (0.58, 0.72, 1.0), d, amb, exp, (0.060, 0.090, 0.150), (0.012, 0.020, 0.048), (0.045, 0.065, 0.105))    # noqa: E731
    grey = lambda exp=0.10, amb=1.2, d=(0.40, 0.60, -0.60), sun=1.6, c=(0.80, 0.88, 1.0): light(sun, c, d, amb, exp, (0.46, 0.53, 0.62), (0.22, 0.29, 0.40), (0.40, 0.47, 0.56), 0.4)    # noqa: E731
    warm = lambda exp=0.0, amb=1.1, d=(0.35, 0.50, -0.60), sun=5.0: light(sun, (1.0, 0.92, 0.76), d, amb, exp, (0.60, 0.72, 0.72), (0.20, 0.40, 0.62), (0.50, 0.62, 0.60))    # noqa: E731
    room = lambda exp, amb, col=(0.05, 0.06, 0.08): light(0.0, (1, 1, 1), (0, 0, -1), amb, exp, col, col, col)    # noqa: E731

    jf = lambda **k: dict(dict(lids=0.95 - 0.9 * blink(0.7), smile=0.30), **k)    # noqa: E731
    M.GT.snow(0.0 if w in ("spring", "inside") else 1.0), M.frost(0.0)
    m = st.m
    for k in ("dadk", "sisk", "sism"):
        m[k].default_value = 0.0
    hero, wide = V3((0, 0, 1.2)), 1.0

    def breath(k, p, d, s=0.0, a=0.16, per=2.7):
        a *= 0.62
        """A small cloud in the cold in front of a mouth."""
        q = need("br")
        x = ((t + s) % per) / per
        g = max(0.0, 1 - x / 0.72)
        p = V3(p) + V3(d).normalized() * (0.07 + 0.34 * x ** 0.7) + V3((0.03 * x, 0, 0.10 * x * x))
        q.set(k, tuple(p), cam, 0.045 + 0.16 * x ** 0.7, a * g * min(1.0, x / 0.08), (0.52, 0.58, 0.66), t * 0.4 + k)

    def steam(n, src, up=0.9, r=0.30, a=0.20, col=(0.42, 0.45, 0.50), first=0, rate=0.34, wind=(0.10, -0.10), spread=0.12):
        q = need("puff")
        for i in range(n):
            x = (t * rate + i / n) % 1.0
            p = (src[0] + spread * S(5.1 * i) + wind[0] * x, src[1] + spread * 0.6 * C(3.7 * i) + wind[1] * x, src[2] + up * x)
            q.set(first + i, p, cam, r * (0.35 + 0.9 * x), a * min(1, x / 0.15) * (1 - x) ** 1.2, col, 0.25 * t + i)

    def snowing(k=1.0, near=1.7):
        need("flakes").set(t, cam, (0.35, 0.25, -0.85), (9.0, 11.0, 8.0), near)

    def paw(P, k, out=(-0.22, 0.98, 1.02), tilt=0.30, wig=0.0, lift=0.0, ax=0.0):
        """The big hand comes out of the dark (k 0..1) and lies down on a back at P (where the middle of its palm goes)."""
        h = need("lapa")
        q = ease(k, 0.0, 1.0)
        a = tilt + 0.55 * (1 - q)
        n = V3((0.10 * ax, -C(a), -S(a)))
        F_ = V3((0.12 * S(1.2 * t) * 0.3 + ax, -S(a), C(a))).normalized()
        P = V3(P)
        c = (P + V3((-0.16, 0.95, -0.10))).lerp(P + V3((0, 0.028, 0)), q) + V3((0, 0, lift))
        h.set(tuple(0.10 + 0.35 * (1 - q) + 0.05 * i + wig * (0.10 + 0.10 * S(9 * t + 1.5 * i)) for i in range(4)), 0.12 + 0.3 * (1 - q))
        W_ = G(c - F_ * 0.070, F_, n)
        h.bend(W_, V3(out), (0.1, 0.2, -1.0), 0.78, S(1.3 * t))
        return W_

    if w in YARD:
        need("yard").set(True)
        night()
    # ------------------------------------------------------------ from the dark: a back, a small black hand
    if w in ("hook", "end"):
        b = need("house")
        b.set(True, 1.62, 15.0, t)
        n = need("nina")
        if w == "hook":
            k = path(t, (0.45, 0.0), (1.50, 0.52), (2.55, 0.62), (T("hand1") + 0.12, 1.0))
            shy, prt = 0.10 * S(1.1 * t), 0.0
        else:
            k = path(t, (t0, 0.0), (T("n2") - 0.95, 0.60), (T("n2") - 0.32, 1.0), (T("tip") + 0.10, 1.0), (T("tip") + 0.75, 0.0))
            shy, prt = 0.10 * S(1.1 * (t - T("end"))), 1.0 if t > T("n2") - 0.2 else 0.0
        m["sism"].default_value = prt
        hop = 0.018 * abs(S(PI * (t - T("n2")) / 0.30)) if w == "end" and T("n2") < t < T("n2") + 0.6 else 0.0
        n.stand(0.02, YH, 0.0, z=DK + hop, head=shy, nod=0.02 - 0.10 * (hop > 0), tilt=0.05 * S(0.9 * t), face=jf())
        P = V3((0.02, YH + 0.156 * 0.70 + 0.002, DK + 0.70 * 1.043))
        h = need("my")
        n_ = V3((0.0, -1.0, -0.10 - 0.35 * (1 - k))).normalized()
        F_ = V3((0.16 + 0.10 * (1 - k), -0.10 - 0.35 * (1 - k), 0.98)).normalized()
        c = V3(L(0.30, -0.42, -0.36)).lerp(P + V3((0, 0.016, 0)), k) + V3((0, 0, 0.012 * S(2.1 * t) * (1 - k) * k * 4))
        h.set(tuple(0.05 + 0.30 * (1 - k) + 0.03 * i + 0.05 * S(2.3 * t + i) * (1 - k) for i in range(4)), 0.10 + 0.25 * (1 - k))
        h.place(G(c - F_ * 0.052, F_, n_), L(0.27, -0.36, 0.06), Dv(0.75, -0.65, 0.1), 0.35)
        breath(0, (0.02, YH - 0.10, DK + 0.99), (0.25, -1, 0.1), 0.4, 0.20)
        snowing(near=1.6)
        F(0, (-0.9, -1.5, 2.2), (0.02, YH, 0.95), 0.6, 16, WARM), F(1, (0.18, 0.80, 1.72), P, 0.30, 6.5, (0.80, 0.88, 1.0))
        hero, wide = P.copy(), 1.3
    # ------------------------------------------------------------ the bathhouse
    if w == "old":
        b, s = need("house"), need("stack")
        b.set(True, 1.02, 22.0, t), s.set(1.0)
        steam(9, (-0.12, 0.05, 1.45), 1.7, 0.42, 0.20, wind=(0.25, -0.45)), steam(8, (-0.9, 2.4, 3.5), 1.9, 0.55, 0.16, first=9, wind=(0.7, 0.0), rate=0.22)
        F(0, (-0.9, -1.9, 2.0), (-0.2, 0, 1.2), 0.6, 26, LAMP)
        snowing()
        hero, wide = V3((0, 0, 1.3)), 0.5
    if w == "lives":                                            # we leave it warm water and a broom
        b = need("house")
        b.set(True, 1.20, 20.0, t)
        e, wa, ic = need("pail")
        e.matrix_world = at(0.24, -0.34, 0.5, DK)
        steam(6, (0.24, -0.34, DK + 0.24), 0.55, 0.13, 0.17, wind=(0.05, 0.03), spread=0.05)
        a, k = T("lives") + 0.05, ease(t, T("ask") - 0.42, T("ask") + 0.95)
        g = path(t, (a, 0.0), (T("lives") + 0.95, 1.0))
        gr = V3((-0.13, -0.30, DK + 0.045))
        gone = V3((-0.02, 1.15 * k, 0.16 * S(PI * min(1, k * 1.3)) * 0.6))
        V_ = need("ven")
        V_.matrix_world = tr(gr + gone) @ rot(-0.10 * k, 4, "X") @ rot(PI / 2 + 0.04, 4, "X") @ rot(0.12, 4, "Y") @ tr((0, 0, 0.045))
        h = need("lapa")
        cl = ease(t, T("lives") + 0.80, T("lives") + 1.30)
        h.set(tuple(0.22 + (0.72 + 0.04 * i) * cl + 0.08 * S(3.0 * t + i) * (1 - cl) for i in range(4)), 0.15 + 0.50 * cl)
        A_, out = V3((0.12, 1.0, 0.05)).normalized(), V3((-0.80, 0, -0.42 - 0.2 * (1 - cl)))
        F_ = (out - A_ * out.dot(A_)).normalized()
        n_ = A_.cross(F_) * -1.0
        W0 = G(gr - F_ * 0.090 - n_ * 0.034, F_, n_)
        c = V3((0.18, 1.05, 0.10)).lerp(V3((0, 0, 0.0)), g) + V3((0, 0, 0.09 * S(PI * g))) + gone
        h.bend(tr(c) @ W0, V3((0.10, 1.15, 0.62)) + gone * 0.5, (0.5, 0.1, 0.8), 0.46, S(1.3 * t))
        F(0, (-1.3, -1.5, 1.5), (0, -0.1, 0.4), 0.5, 20, LAMP), F(1, (0.9, -1.4, 1.2), (0, 0, 0.45), 0.5, 9, BLUE)
        hero, wide = V3((-0.05, -0.20, 0.35)), 1.2
    # ------------------------------------------------------------ what a hand means
    if w == "sew":
        q = need("towel")
        k = path(t, (t0, 0.10), (T("ifwarm") + 0.35, 0.205), (T("good") + 0.95, 0.500), (T("cold1") - 0.05, 0.515), (T("cold1") + 0.45, 0.70), (T("wont") + 0.55, 0.92), (t1, 0.93))
        q.set(True, k)
        room(0.10, 0.55, (0.14, 0.13, 0.12))
        cz = cam.z
        c = ease(t, T("cold1") - 0.62, T("cold1") + 0.02)
        F(0, (100 - 1.3, -1.1, cz + 0.75), (100, 0, cz), 0.35, 27 * (1 - 0.75 * c), WARM), F(1, (100 + 1.3, -1.0, cz + 0.6), (100, 0, cz), 0.35, 4 + 19 * c, (0.72, 0.84, 1.0))
        hero, wide = V3((100, 0, cz)), 1.4
    # ------------------------------------------------------------ Dad
    PD = V3((0.0, YP + 0.158 * 1.07 + 0.012, DK + 1.07 * 1.072))
    if w in ("rule", "dad", "dadw"):
        b, d = need("house"), need("papa")
        b.set(True, 1.45, 18.0, t)
        jaw = BI.talk(st.says["papa"], t)
        tn = T("turn1")
        if w == "rule":
            y_ = path(t, (tn - 0.20, 0.0), (tn + 0.42, 0.42), (tn + 0.75, 0.42), (tn + 1.0, 0.0))
            fc = dict(yaw=y_, lids=1.0 - 0.9 * blink(1.0), smile=0.05, gaze=(26 * ease(t, tn - 0.45, tn - 0.15) * (1 - ease(t, tn + 0.74, tn + 0.9)), 0))
            h = need("lapa")                                    # fingers round the frame, behind him
            g = ease(t, T("rule") - 0.1, T("rule") + 0.9) * (1 - ease(t, tn + 0.45, tn + 0.80))
            h.set((0.66, 0.62, 0.64, 0.70), 0.10)
            F_, n_ = V3((-0.12, -0.99, 0.10)).normalized(), V3((-0.99, 0.12, 0.0)).normalized()
            h.bend(G(V3((-0.368, 0.060, 1.640)) + V3((0.20, 0.30, -0.05)) * (1 - g), F_, n_), V3((0.10, 0.95, 1.20)), (0.3, 0.1, -1), 0.50, S(t))
            F(0, (-1.35, -1.95, 2.1), (0, YP, 1.6), 0.4, 14, WARM), F(1, (1.1, -2.0, 1.6), (0, YP, 1.5), 0.5, 5, BLUE), F(2, (-0.80, -0.70, 1.80), (-0.44, -0.05, 1.66), 0.2, 6.0, LAMP)
        elif w == "dad":
            lt = T("p1") - 0.62
            paw(PD + V3((0.045, 0, 0)), ease(t, t0 + 0.15, lt), out=(-0.10, 1.0, 1.20), ax=0.34)
            j = ease(t, lt - 0.05, lt + 0.12) * (1 - ease(t, lt + 0.15, lt + 0.55))
            fc = dict(lids=1.0 - 0.85 * ease(t, t0 + 0.5, t0 + 0.9) * (1 - ease(t, lt, lt + 0.2)), smile=0.0 + 0.55 * ease(t, lt + 0.15, lt + 0.6), nod=0.06 - 0.16 * j)
            F(0, (-0.7, -2.4, 2.3), (0, YP, 1.4), 0.4, 18, WARM), F(1, (0.95, -0.15, 2.0), (0.0, -0.6, 1.3), 0.4, 9, PALE)
        else:
            fc = dict(lids=0.92 - 0.9 * blink(2.2), smile=0.75, jaw=1.6 * jaw, nod=-0.12 * ease(t, T("p1"), T("p1") + 0.2) + 0.08 * ease(t, T("p1") + 0.6, T("p1") + 1.0))
            m["dadk"].default_value = 1.0
            F(0, (-1.25, -1.95, 2.1), (0, YP, 1.68), 0.4, 14, WARM), F(1, (1.2, -1.8, 1.7), (0, YP, 1.6), 0.5, 5, BLUE)
        d.pose(at(0, YP, 0, DK), fc, lean=0.045 * j if w == "dad" else 0.0)
        breath(0, d.eye + V3((0.02, -0.02, -0.07)), (0.15, -1, 0.05) if w == "dad" else (1.0, -0.6, 0.25), 0.2 if w != "dadw" else -T("p1") + 0.1, 0.17 if w != "dadw" else 0.30, 2.7 if w != "dadw" else 1.8)
        snowing()
        hero, wide = d.eye.copy(), 1.0
        if w == "dad":
            hero = PD + V3((0.1, -0.05, 0.05))
    # ------------------------------------------------------------ my sister
    yn = YH if w == "sis" else YP
    PN = V3((0.0, yn + 0.156 * 0.70 + 0.012, DK + 0.70 * 1.052))
    if w in ("sis", "sisw"):
        b, n = need("house"), need("nina")
        b.set(True, 1.62 if w == "sis" else 1.45, 18.0, t)
        jaw = BI.talk(st.says["nina"], t)
        lt = T("d2") + 0.92
        up = 0.0
        if w == "sis":
            paw(PN, 0.12 + 0.88 * ease(t, t0 - 0.1, lt), out=(0.42, 1.02, 0.62), ax=-0.10)
            sq = ease(t, t0 + 0.4, t0 + 0.8) * (1 - ease(t, lt + 0.05, lt + 0.35))
            fc = dict(lids=0.95 - 0.85 * sq, smile=0.10 + 0.6 * ease(t, lt + 0.1, lt + 0.5))
            nod, hd = 0.10 * sq, 0.0
            up = 0.012 * ease(t, lt - 0.03, lt + 0.06) * (1 - ease(t, lt + 0.06, lt + 0.3))
        else:
            tk = ease(t, T("tickles") - 0.45, T("tickles") - 0.15)
            paw(PN, 1.0, out=(-0.10, 1.05, 0.95), wig=tk, lift=0.012 * S(8 * t) * tk)
            fc = dict(lids=0.92 - 0.9 * blink(2.4) - 0.86 * tk, smile=0.85, jaw=1.6 * jaw)
            nod, hd = -0.08 * ease(t, T("n1"), T("n1") + 0.2) + 0.12 * tk, 0.16 * tk * S(9.5 * t)
            up = 0.010 * abs(S(9.5 * t)) * tk
        n.stand(0, yn, 0.0, z=DK + up, nod=nod, head=hd, tilt=0.10 * (hd != 0) * S(9.5 * t + 1), face=fc)
        breath(0, n.eye_() + V3((0.02, -0.02, -0.05)), (0.15, -1, 0.05) if w == "sis" else (1.0, -0.6, 0.25), -T("n1") + 0.1, 0.16, 1.7)
        snowing()
        if w == "sis":
            F(0, (-0.9, -1.5, 2.2), (0.02, YH, 0.95), 0.6, 16, WARM), F(1, (-0.22, 0.80, 1.74), PN, 0.30, 8.0, (0.80, 0.88, 1.0))
            hero = PN + V3((-0.05, -0.05, 0.1))
        else:
            F(0, (-1.25, -1.95, 1.8), (0, YP, 1.05), 0.4, 12, WARM), F(1, (1.1, -1.9, 1.3), (0, YP, 1.0), 0.5, 4.5, BLUE)
            hero = n.eye_()
    # ------------------------------------------------------------ what it leaves
    if w == "print":
        d, n = need("papa"), need("nina")
        s_ = 0.70 * u
        q = BT_stride(M, s_ + 0.3, 1.07)
        y = -2.55 - s_
        d.pose(at(-0.36, y, 0.0, lzz(M, -0.36, y)) @ tr((0, 0, 0)), dict(smile=0.3), drop=q["drop"], lean=q["lean"], twist=q["twist"], feet=q["feet"], hands=q["hands"])
        y2 = -2.30 - s_
        n.stand(0.40, y2, 0.0, z=lzz(M, 0.40, y2) + 0.012 * abs(S(PI * s_ / 0.31)), step=s_, head=0.65 * ease(u, 0.5, 1.0) * (1 - ease(u, 2.0, 2.5)), nod=0.10, face=jf(smile=0.7, gaze=(18, -8)))
        m["dadk"].default_value = m["sisk"].default_value = 1.0
        snowing()
        F(0, (-0.9, -0.5, 2.0), (0, -2.9, 1.1), 0.6, 34, WARM), F(1, (1.5, -1.2, 1.9), (0.2, -2.9, 1.0), 0.6, 12, BLUE)
        breath(0, d.eye + V3((0, -0.02, -0.07)), (0.15, -1, 0.05), 0.2, 0.14), breath(1, n.eye_() + V3((0, 0, -0.05)), (0.3, -1, 0.05), 1.1, 0.12)
        hero, wide = V3((0, y + 0.15, 1.2)), 0.9
    if w == "pegs":
        need("pegs").set(True)
        room(0.42, 0.62, (0.10, 0.085, 0.07))
        F(0, (60 - 1.1, -2.1, 2.6), (60, 0, 1.2), 0.45, 66, WARM), F(1, (60 + 1.9, -2.0, 1.9), (60 + 1.2, 0, 1.4), 0.5, 20, (1.0, 0.86, 0.68))
        hero, wide = V3((cam.x, 0, 1.4)), 0.9
    # ------------------------------------------------------------ my turn
    if w in ("turn", "nobody", "said"):
        b, q = need("house"), need("me")
        shut = T("nobody") + 1.42
        dr = 1.45 if w == "turn" else 0.0 if w == "said" else 1.45 * (1 - ease(t, shut - 1.25, shut) ** 1.4)
        b.set(True, dr, 18.0, t)
        eye = V3((0, YP - 0.08, DK + 0.80 * 1.42))
        if w == "turn":
            W_ = at(0, YP, 0, DK)
            R_ = W_.to_3x3()
            fid = 0.012 * S(5.2 * t)
            r_ = G(W_ @ V3((-0.135, -0.205, 0.800)), R_ @ V3((0.80, -0.30, -0.35)), R_ @ V3((0.20, 0.90, -0.35)))
            l_ = G(W_ @ V3((0.105, -0.235, 0.770 + fid)), R_ @ V3((-0.86, -0.12, 0.28)), R_ @ V3((-0.10, 0.96, 0.15)))
            q.g.hands[1].set((0.55, 0.60, 0.66, 0.72), 0.45), q.g.hands[0].set((0.35, 0.42, 0.50, 0.58), 0.35)
            q.stand(0, YP, 0.0, z=DK, hands=(r_, l_), hint=(0.8, 0.35, -0.5), nod=0.05, head=0.05 * S(1.3 * t), face=jf(smile=0.05, gaze=(22 * ease(t, T("waited"), T("waited") + 0.2) * (1 - ease(t, T("waited") + 0.7, T("waited") + 0.9)), 0)))
            breath(0, q.eye_() + V3((0.02, -0.02, -0.06)), (1.0, -0.6, 0.25), 0.0, 0.22, 1.9)
            F(0, (-1.35, -2.1, 2.0), (0, YP, 1.1), 0.4, 14, WARM), F(1, (1.25, -2.0, 1.4), (0, YP, 1.0), 0.5, 5, BLUE)
            hero = q.eye_()
        elif w == "nobody":
            e_ = T("nobody") - 0.05                             # the warm air goes into my back
            jolt = ease(t, e_ + 0.10, e_ + 0.24) * (1 - ease(t, e_ + 0.30, e_ + 0.9))
            q.stand(0, YP, 0.0, z=DK, nod=0.05 - 0.10 * jolt, lean=0.03 * jolt, face=jf(smile=0.0, lids=1.0 - 0.9 * blink(1.6) + 0.05 * jolt))
            P = V3((0, YP + 0.17, DK + 0.80 * 1.05))
            z = need("puff")
            for i in range(16):
                x = ((t - t0) * 0.62 + i / 16 + 0.1) % 1.0
                born = t - x / 0.62
                if born > e_ - 0.55:
                    continue
                s0 = V3((-0.10 + 0.20 * S(4.7 * i), 0.75 + 0.15 * C(3.1 * i), 0.95 + 0.42 * S(2.3 * i)))
                k = x ** 1.6
                p = s0.lerp(P, k) + V3((0, 0, 0.10 * S(PI * x)))
                z.set(i, tuple(p), cam, 0.30 * (1 - 0.80 * k) + 0.035, 0.34 * min(1, x / 0.15) * min(1.0, (1 - x) / 0.10), (0.44, 0.46, 0.50), 0.3 * t + i)
            if t < e_ - 0.2:
                breath(0, q.eye_() + V3((0, -0.02, -0.06)), (0.1, -1, 0.05), -t0 + 0.3, 0.20, 1.6)
            F(0, (-0.6, -2.5, 2.0), (0, YP, 1.1), 0.4, 18, WARM), F(1, (1.6, -0.3, 1.7), (0.0, -0.3, 1.05), 0.5, 16, BLUE)
            hero = P + V3((0.1, -0.05, 0.05))
        else:
            lie = T("lied")
            jaw = 0.42 * ease(t, lie, lie + 0.10) * (1 - ease(t, lie + 0.20, lie + 0.42))
            q.stand(0, YP, 0.0, z=DK, nod=0.04, tilt=0.04 * S(0.8 * t), face=jf(lids=0.97 - 0.92 * blink(T("lied") * -1 + 3.2), smile=0.02 + 0.55 * ease(t, lie + 0.30, lie + 0.75) * (1 - 0.6 * ease(t, lie + 1.1, lie + 1.5)), jaw=jaw,
                                                                         gaze=(-16 * ease(t, t0 + 0.3, t0 + 0.5) * (1 - ease(t, t0 + 0.9, t0 + 1.1)), 0)))
            steam(5, (0.0, YP + 0.02, DK + 1.00), 0.42, 0.11, 0.055, wind=(0.03, 0.02), spread=0.10)
            F(0, (-1.25, -1.95, 1.9), (0, YP, 1.25), 0.4, 12, WARM), F(1, (1.15, -1.9, 1.5), (0, YP, 1.2), 0.5, 5, BLUE)
            hero = q.eye_()
        snowing()
    if w == "look":                                             # they were all looking at me
        d, mo, n = need("papa"), need("mom"), need("nina")
        z1 = lzz(M, 0, -3.0)
        W_ = at(0.42, -3.12, PI, z1)
        hn = G(V3((0.12, -2.90, z1 + 0.86)), V3((-0.35, 0.62, -0.70)), V3((-0.25, -0.62, -0.74)))
        d.pose(at(-0.50, -3.10, PI - 0.10, z1), dict(lids=0.95 - 0.9 * blink(0.2), smile=0.45))
        mo.pose(W_, dict(lids=0.95 - 0.9 * blink(1.3), smile=0.40), hands=(None, None))
        n.stand(-0.02, -2.72, PI, z=z1 + 0.010 * abs(S(PI * t / 0.35)), face=jf(smile=0.75, lids=0.98 - 0.9 * blink(2.6)))
        for k, (p, s) in enumerate(((d.eye, 0.3), (mo.eye, 1.2), (n.eye_(), 2.0))):
            breath(k, p + V3((0, 0.02, -0.06)), (0.1, 1, 0.05), s, 0.18, 2.1)
        F(0, (-1.0, -0.7, 2.1), (0, -3.0, 1.2), 0.5, 30, WARM), F(1, (1.8, -1.6, 1.9), (0, -3.0, 1.1), 0.6, 10, BLUE)
        snowing()
        hero, wide = n.eye_(), 0.8
    # ------------------------------------------------------------ it never got hot again
    if w == "cold":
        b, s = need("house"), need("stack")
        need("yard").set(True), s.set(1.0)
        b.set(True, 0.62, None, t, ice=0.25 + 0.75 * ease(u, 0.2, 3.2))
        grey(0.05, 1.15)
        M.frost(0.25 + 0.65 * ease(u, 0.1, 3.3))
        F(0, (0.6, -2.4, 1.6), (0, 0.2, 1.2), 0.8, 14, PALE)
        snowing()
        hero, wide = V3((0, 0, 1.3)), 0.6
    if w == "wood":
        b, s = need("house"), need("stack")
        need("yard").set(True), b.set(True, 0.62, None, t, ice=1.0)
        n_ = u / (t1 - t0)
        s.set(max(0.02, 1.0 - 0.99 * ease(u, 0.12, t1 - t0 - 0.12)))
        dy = 0.5 + 0.5 * C(2 * PI * 2.6 * n_)                   # days and nights go by
        a = 1.2 - 2.4 * ((2.6 * n_ + 0.5) % 1.0)
        light(0.5 + 3.4 * dy, (1.0, 0.90 - 0.1 * (1 - dy), 0.78), (0.8 * S(a), 0.55, -0.55 - 0.3 * C(a)), 0.95 + 0.35 * dy, 0.42 - 0.38 * dy, tuple(0.05 + c * dy for c in (0.44, 0.50, 0.56)), tuple(0.02 + c * dy for c in (0.18, 0.25, 0.36)), tuple(0.05 + c * dy for c in (0.36, 0.42, 0.48)), 0.1)
        M.frost(0.55)
        hero, wide = V3((-2.8, -0.4, 0.8)), 0.6
    if w == "stove":
        b, d = need("house"), need("papa")
        b.set(True, 0.0, None, t)
        M.frost(0.72)
        need("fire")((-1.12, 2.24, DK + 0.05), t, cam)
        sh = 0.006 * S(31 * t)
        W_ = at(-0.18 + sh, 2.42, -1.35, DK)
        hs = [G(V3((-0.50, 2.42 + 0.13 * s, DK + 0.99)), V3((-0.86, 0.10 * s, 0.30)), V3((-0.40, 0.0, -0.92))) for s in (1, -1)]
        d.pose(W_, dict(lids=0.85 - 0.8 * blink(0.6), smile=0.0, nod=0.22), lean=0.10, hands=tuple(hs), hint=(0.6, 0.35, -0.7))
        breath(0, d.eye + V3((-0.03, 0, -0.07)), (-0.8, -0.35, 0.10), -t0 + 0.2, 0.34, 1.25)
        room(0.72, 0.95, (0.050, 0.070, 0.105))
        F(0, (0.95, 1.05, 2.0), (-0.6, 2.6, 1.0), 0.7, 26, (0.66, 0.80, 1.0)), F(1, (-1.05, 1.55, 0.60), (-0.5, 2.4, 1.3), 0.3, 7 + 1.2 * S(17 * t), (1.0, 0.55, 0.22))
        hero, wide = d.eye.copy(), 0.9
    # ------------------------------------------------------------ and I was never cold again
    if w == "never":
        q, n = need("me2"), need("nina")
        z1 = lzz(M, 0.05, -3.0)
        need("thaw").set((0.05, -3.02, z1 + 0.006), 0.24 + 0.17 * ease(u, 0.0, 2.6))
        q.stand(0.05, -3.02, 0.0, z=z1 + 0.006, nod=0.05 - 0.05 * ease(u, 1.0, 1.8), face=jf(smile=0.30, lids=0.96 - 0.9 * blink(1.9)))
        z2 = lzz(M, 0.72, -2.82)
        sh = 0.006 * S(33 * t)
        W_ = at(0.72 + sh, -2.82, -0.42, z2)
        R_ = W_.to_3x3()
        hs = [G(W_ @ V3((s * 0.150, -0.150, 0.835)), R_ @ V3((-s * 0.86, -0.18, 0.42)), R_ @ V3((-s * 0.10, 0.98, 0.05))) for s in (-1, 1)]
        n.stand(0.72 + sh, -2.82, -0.42, z=z2, hands=tuple(hs), hint=(0.85, 0.30, -0.55), nod=0.10, head=-0.25, face=jf(smile=0.0, gaze=(-12, 6)))
        breath(0, n.eye_() + V3((-0.02, -0.02, -0.05)), (-0.3, -1, 0.05), -t0 + 0.6, 0.24, 1.3)
        steam(6, (0.05, -3.02, z1 + 0.02), 0.45, 0.13, 0.10, wind=(0.04, 0.05), spread=0.14)
        F(0, (-1.0, -4.9, 1.7), (0.1, -3.0, 0.7), 0.6, 25, PALE), F(1, (1.7, -4.4, 1.6), (0.3, -3.0, 0.8), 0.6, 14, BLUE)
        night(0.85, 1.6)
        snowing()
        k = ease(u, 0.6, 1.7)
        hero, wide = V3((0.05, -3.10, z1 + 0.05)).lerp(q.eye_(), k), 1.0
    # ------------------------------------------------------------ spring
    if w in ("spring", "inside"):
        b, li = need("house"), need("line")
        need("yard").set(True, True), b.set(True, 0.0, None, t, snow=False, ice=0.30)
        M.frost(0.62)
        if w == "spring":
            warm(0.0, 1.1, (0.42, 0.52, -0.62), 4.8)
            mo = need("mom")
            up = 1 - ease(t, T("spring") + 0.75, T("spring") + 1.6)
            x, y = -1.6 - 0.60, -6.4 - 0.20
            W_ = at(x, y, 1.82, lzz(M, x, y, True))
            R_ = W_.to_3x3()
            lo = [G(W_ @ V3((s * 0.215, -0.100, 0.760)), R_ @ V3((s * 0.10, -0.35, -0.93)), R_ @ V3((-s * 0.95, 0.10, -0.1))) for s in (-1, 1)]
            c1 = li.at + V3((-0.125, 0, 0.02))
            hi = [G(c1 + V3((-0.10, -0.075, -0.135)), V3((0.50, 0.22, 0.84)), V3((0.45, 0.80, -0.42))), G(c1 + V3((-0.12, 0.085, -0.125)), V3((0.55, -0.24, 0.80)), V3((0.45, -0.80, -0.40)))]
            hs = tuple(a.lerp(c, up) for a, c in zip(lo, hi))
            mo.pose(W_, dict(lids=0.92 - 0.9 * blink(0.4), smile=0.35, nod=-0.20 * up, yaw=0.12), hands=hs, hint=(0.75, 0.35, -0.55))
            li.set(True, t, 0.22 + 0.10 * S(0.9 * t))
        else:
            k = ease(t, T("outside") - 0.10, T("outside") + 0.70)      # the sun comes round behind it
            light(1.2 + 5.8 * k, (1.0, 0.90, 0.70), (0.16, -0.84, -0.46), 1.0 - 0.32 * k, 0.12 - 0.12 * k, (0.60, 0.70, 0.70), (0.24, 0.42, 0.60), (0.50, 0.60, 0.58))
            li.set(True, t, 0.10 + 0.05 * S(0.9 * t))
        kk = 0.0 if w == "spring" else ease(t, T("outside") - 0.10, T("outside") + 0.70)
        li.wk.default_value, li.wf.default_value = kk, 0.62 * kk
        hero, wide = li.at + V3((0, -0.02, -0.35)), 0.7
    # ------------------------------------------------------------ he moved
    if w == "pane":
        b, q = need("house"), need("window")
        b.set(True, 0.0, None, t, ice=1.0)
        M.frost(0.62)
        need("moon").set(cam, (0.10, 0.86, 0.33), 0.034, 0.30)
        tc, mv = T("touch"), T("moved")
        on, off = ease(t, t0 - 0.2, t0 + 0.62), ease(t, mv - 0.98, mv - 0.42)
        q.set(True, ease(t, t0 + 0.6, t0 + 1.3), ease(t, mv - 0.10, mv + 0.85))
        h = need("clean")
        k = on * (1 - off)
        c = q.c
        F_, n_ = V3((0.0, 0.06 * (1 - k), 1.0)).normalized(), V3((0.0, 1.0, 0.0))
        c_ = V3(L(0.30, -0.50, -0.45)).lerp(c + V3((0.0, -0.0145, -0.012)), k)
        h.set(tuple(0.02 + 0.30 * (1 - k) for _ in range(4)), 0.02 + 0.2 * (1 - k))
        if off < 0.999:
            h.place(G(c_ - F_ * 0.052, F_, n_), L(0.24, -0.46, -0.10), Dv(0.72, -0.60, 0.2), 0.35)
        night(0.55, 1.2, (0.80, 0.30, -0.50), 1.8)
        F(0, (c.x - 0.95, c.y - 1.15, 2.05), tuple(c), 0.4, 4.6, WARM), F(1, (c.x + 0.7, c.y - 1.1, 1.0), (c.x, c.y, 1.3), 0.4, 1.0, (1.0, 0.72, 0.44))
        hero, wide = c.copy(), 1.1
        if t > mv + 0.3:
            hero = c.lerp(V3((c.x, c.y + 0.14, 1.4)), ease(t, mv + 0.3, mv + 1.1))
    # ------------------------------------------------------------ tonight
    if w == "again":
        b, s, d, mo, n = need("house"), need("stack"), need("papa"), need("mom"), need("nina")
        b.set(True, 1.18, 20.0, t), s.set(0.30)
        n.stand(0.05, YH - 0.12, 0.0, z=DK, tilt=0.05 * S(1.4 * t), face=jf(smile=0.35))
        d.pose(at(-0.98, -1.55, 0.06, lzz(M, -0.98, -1.55)), dict(lids=0.9 - 0.8 * blink(0.2), smile=0.25))
        mo.pose(at(1.00, -1.62, -0.06, lzz(M, 1.00, -1.62)), dict(lids=0.9 - 0.8 * blink(1.3), smile=0.25))
        for k, (p, s_) in enumerate(((d.eye, 0.3), (mo.eye, 1.2), (n.eye_(), 2.0))):
            breath(k, p + V3((0, -0.02, -0.06)), (0.1, -1, 0.05), s_, 0.18, 2.3)
        F(0, (-1.2, -3.6, 2.2), (0, -0.8, 1.2), 0.5, 32, WARM), F(1, (1.9, -2.8, 1.9), (0, -0.8, 1.1), 0.6, 10, BLUE)
        snowing()
        hero, wide = n.eye_(), 0.8
    if w == "ash":                                              # my hand in the cold ash, and then up
        b = need("house")
        need("yard").set(True), b.set(True, 1.36, 15.0, t)
        room(0.85, 0.65, (0.045, 0.065, 0.105))
        up = T("somebody") + 0.05
        k = ease(t, up, up + 0.62)
        h = need("clean" if t < up + 0.10 else "my")
        c0 = V3((-1.10, 1.80, DK + 0.062 - 0.012 * ease(u, 0.0, 0.25)))
        rub = 0.016 * S(2 * PI * u / 0.42) * (1 - ease(t, up - 0.1, up))
        A0 = G(c0 + V3((rub, -0.085, 0.030)), V3((0.05, 0.98, -0.16)), V3((0.0, -0.16, -0.98)))
        p1 = L(0.010, -0.075, -0.40)
        A1 = G(p1, Dv(0.04, 0.985, 0.10), Dv(0.05, -0.10, 0.99))
        q0, q1 = A0.to_quaternion(), A1.to_quaternion()
        M_ = tr(A0.translation.lerp(A1.translation, k) + V3((0, 0, 0.05 * S(PI * k)))) @ q0.slerp(q1, k).to_matrix().to_4x4()
        h.set(tuple(0.05 + 0.22 * S(PI * k) + 0.04 * i * k for i in range(4)), 0.08 + 0.10 * k)
        h.place(M_, L(0.20, -0.52, -0.10), Dv(0.75, -0.6, 0.1), 0.34)
        z = need("puff")
        for i in range(7):                                      # ash in the air
            x = max(0.0, (t - up - 0.02 * i) / 1.1)
            if 0 < x < 1:
                z.set(i, (c0.x + 0.10 * S(4 * i) * (0.4 + x), c0.y + 0.08 * C(3 * i), DK + 0.08 + 0.26 * x + 0.02 * i), cam, 0.06 + 0.15 * x, 0.16 * (1 - x) ** 1.3, (0.16, 0.16, 0.17), i + 0.5 * t)
        F(0, L(-0.35, 0.35, 0.10), tuple(M_.translation), 0.25, 1.5 + 1.3 * k, (0.74, 0.86, 1.0)), F(1, (-1.75, 1.35, 0.85), tuple(c0), 0.3, 2.4, (1.0, 0.62, 0.30))
        hero, wide = c0.lerp(M_ @ V3((0, 0, 0.09)), k), 1.0
    st.hero = hero
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide
    bpy.context.view_layer.update()
    d.focus_distance = focus(st, f)


def BT_stride(M, s, k):
    return M.BT.stride(s, k)


def lzz(M, x, y, spring=False):
    return M.lz(x, y, spring)


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


def movers(st):
    import banya as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    g = st.got
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(papa=g["papa"].objs(), mom=g["mom"].objs(), nina=g["nina"].objs(), me=g["me"].objs(), me2=g["me2"].objs(), lapa=g["lapa"].objs(), my=g["my"].objs(), my2=g["my2"].objs(), clean=g["clean"].objs(), house=mesh(g["house"].root),
                pail=mesh(g["pail"][0]), ven=mesh(g["ven"]), window=mesh(g["window"].root), line=mesh(g["line"].root), stack=mesh(g["stack"].root)), \
        ("bn_", "dad", "mom", "nina", "me", "h_", "l_", "lapa", "my")


PAIRS = (("papa", "house"), ("nina", "house"), ("me", "house"), ("mom", "house"), ("lapa", "house"), ("lapa", "papa"), ("lapa", "nina"), ("lapa", "pail"), ("ven", "house"), ("ven", "pail"), ("my", "house"), ("my", "nina"), ("my", "my2"), ("my2", "house"), ("papa", "nina"), ("papa", "mom"),
         ("mom", "nina"), ("mom", "line"), ("clean", "window"), ("me2", "nina"))
BLACK = []
CAPS = []

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    """One sound; `hit` is where in the file its first strike lies, so that `at` is what the eye sees."""
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, start=0.0, fade=0.8, fadein=0.05, **k):
    """The small harp; it always goes on from where the picture needs it."""
    return ("bath_song", at, to, vol, dict(loop=False, fade=fade, fadein=fadein, start=start, **k))


NIGHT = lambda a, b, vol=0.24, s=0.0, **k: ("bath_night", a, b, vol, dict(LOOP, start=s, **k))    # noqa: E731
DARK = lambda a, b, vol=0.20, s=0.0, **k: ("bath_dark", a, b, vol, dict(LOOP, start=s, **k))    # noqa: E731
MIX = [
    # from the dark: a back, a hand
    DARK("0", "b1-0.35", 0.34, 0.4), NIGHT("0", "b1-0.35", 0.14), one("palm_kid", "hand1+0.12", 0.95, 0.55, 0.08, fade=0.3), one("breath_in", "wait1-0.35", 1.2, 0.16, fade=0.5),
    # our old bathhouse
    NIGHT("b1-0.35", "lives-0.25", 0.34, 2.0), one("bath_open", "b1-0.10", 2.7, 0.30, fade=0.6), tune("b1-0.35", "c1-0.30", 0.22, 0.0),
    # we don't ask
    NIGHT("lives-0.25", "b2-0.30", 0.22, 4.0), DARK("lives-0.25", "b2-0.30", 0.26, 1.0), one("broom_gone", "ask-0.42", 2.3, 0.44, 0.05, fade=0.4),
    # warm, cold
    ("sew_run", "b2-0.20", "cold1-0.60", 0.17, dict(loop=False, fade=0.2, fadein=0.05)), ("sew_run", "cold1-0.05", "c1-0.30", 0.17, dict(loop=False, fade=0.05, fadein=0.05, start=2.2)), ("arctic_wind", "cold1-0.60", "c1-0.30", 0.20, dict(fade=0.05, fadein=0.7)),
    # don't turn around
    NIGHT("c1-0.30", "d1-0.35", 0.22, 6.0), DARK("c1-0.30", "d1-0.35", 0.34, 0.2), one("wall_push", "rule-0.05", 1.4, 0.15, fade=0.6),
    # Dad
    NIGHT("d1-0.35", "p1-0.30", 0.20, 1.0), DARK("d1-0.35", "p1-0.30", 0.26, 2.0), one("palm_big", "p1-0.62", 1.5, 0.75, 0.10, fade=0.5), NIGHT("p1-0.30", "d2-0.30", 0.20, 3.0), one("breath_cold", "p1+0.75", 1.4, 0.14, fade=0.6), tune("p1-0.20", "e1-0.35", 0.22, 4.82, 0.5),
    # my sister
    NIGHT("d2-0.30", "n1-0.30", 0.20, 5.0), DARK("d2-0.30", "n1-0.30", 0.24, 0.0), one("palm_big", "d2+0.92", 1.5, 0.66, 0.10, fade=0.5), NIGHT("n1-0.30", "d3-0.30", 0.20, 7.0), one("wool_coat", "tickles-0.40", 1.2, 0.20, fade=0.3), one("girl_giggle", "n1_e+0.02", 0.75, 0.16, 0.10, fade=0.4),
    # you get to keep it
    ("crust_steps", "d3-0.30", "keep-0.40", 0.30, LOOP), NIGHT("d3-0.30", "keep-0.40", 0.20, 9.0), ("room_wood", "keep-0.40", "e1-0.35", 0.24, LOOP), one("coin_wood", "keep-0.36", 1.0, 0.18, fade=0.3),
    # my turn
    NIGHT("e1-0.35", "waited2-0.35", 0.26, 10.0), DARK("e1-0.35", "waited2-0.35", 0.18, 3.0, lp=1400), one("breath_in", "waited-0.40", 1.1, 0.16, fade=0.5),
    NIGHT("waited2-0.35", "nobody+1.35", 0.20, 11.5), one("steam_in", "nobody-0.05", 3.3, 0.46, 2.70, fade=0.3), one("bath_shut", "nobody+1.42", 2.7, 0.58, 1.70, fade=0.4),
    # they were all looking at me
    NIGHT("nobody+1.35", "e2-0.40", 0.12, 1.0), NIGHT("e2-0.40", "f1-0.45", 0.24, 2.0), one("breath_cold", "looking+0.10", 2.0, 0.12, fade=0.8),
    # it never got hot again
    ("snow_night", "f1-0.45", "wall-0.45", 0.30, dict(fade=0.05, fadein=0.03, start=2.0)), one("frost_walk", "f1-0.35", 3.6, 0.62, 0.0, fade=0.4), one("logs_gone", "wall-0.40", 1.95, 0.50, 0.0, fade=0.2), ("snow_night", "wall-0.45", "stayed-0.45", 0.20, dict(fade=0.05, fadein=0.03, start=6.0)),
    ("fire_wisp", "stayed-0.45", "f2-0.35", 0.34, LOOP), one("breath_cold", "stayed-0.25", 1.6, 0.26, fade=0.5), tune("f1-0.45", "g1-0.45", 0.17, 0.0, 0.6, lp=2200),
    NIGHT("f2-0.35", "g1-0.45", 0.26, 4.0), one("flakes_melt", "f2-0.25", 2.6, 0.40, fade=0.7),
    # spring
    ("spring_day", "g1-0.45", "outside-0.45", 0.40, LOOP), ("spring_day", "outside-0.45", "h1-0.45", 0.22, dict(fade=0.05, fadein=0.03, start=6.6)), tune("g1-0.40", "outside-0.30", 0.16, 9.62, 0.5), one("sari_move", "outside-0.15", 2.2, 0.24, fade=0.6),
    # he moved
    ("room_wood", "h1-0.45", "i1-0.45", 0.24, dict(fade=0.05, fadein=0.03, start=3.0)), one("pane_palm", "h1+0.10", 1.5, 0.56, 0.04, fade=0.4), one("pane_thaw", "moved-0.08", 2.0, 0.52, 0.02, fade=0.3), DARK("moved+0.10", "i1-0.45", 0.20, 0.0),
    # tonight
    NIGHT("i1-0.45", "somebody-0.35", 0.28, 0.0), tune("i1-0.45", "end", 0.20, 0.0, 0.3), one("ash_rub", "somebody-0.15", 1.7, 0.46, 0.05, fade=0.2), DARK("somebody-0.35", "be1+0.55", 0.22, 3.0),
    DARK("be1+0.55", "end", 0.34, 5.4), NIGHT("be1+0.55", "end", 0.14, 7.0), one("palm_kid", "n2-0.32", 0.95, 0.66, 0.08, fade=0.3),
]
SOUND = dict(drone=[("0", 0.30), ("hand1", 0.42), ("b1", 0.16), ("lives", 0.30), ("b2-0.3", 0.06), ("cold1", 0.24), ("c1-0.3", 0.36), ("turn1", 0.42), ("d1-0.35", 0.26), ("p1", 0.04), ("d2-0.3", 0.14), ("n1", 0.04), ("e1-0.35", 0.16), ("waited", 0.26), ("waited2", 0.34), ("nobody", 0.50), ("nobody+1.4", 0.28),
                    ("e2-0.4", 0.24), ("lied", 0.44), ("f1-0.45", 0.32), ("stayed", 0.26), ("never2", 0.38), ("g1-0.45", 0.02), ("nohand", 0.12), ("outside", 0.48), ("h1-0.45", 0.32), ("moved", 0.56), ("i1-0.45", 0.18), ("somebody", 0.38), ("be1+0.55", 0.34), ("end", 0.30)],
             booms=[("hand1+0.12", 0.16), ("nobody", 0.26), ("outside+0.10", 0.24), ("moved+0.05", 0.22), ("be1", 0.20)], heart=[("waited2-0.2", "nobody"), ("moved+0.6", "i1-0.45")], sting=[])
EP = dict(
    slug="warm", look="banya", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=[],
    spoken={},
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="You put your back to this door. ... And you wait for a hand.", pre=0.35, post=0.75, marks={"back": "back", "door1": "door", "wait1": "wait", "hand1": "hand"}),
        dict(id="b1", text="It's our old bathhouse. Something lives in there. We don't ask what.", post=0.45, marks={"old": "old", "lives": "lives", "ask": "ask"}),
        dict(id="b2", text="If the hand is warm, you'll have a good year. ... If it's cold, you won't.", post=0.45, marks={"ifwarm": "warm", "good": "good", "cold1": "cold", "wont": "won't"}),
        dict(id="c1", text="There's one rule. You don't turn around.", post=0.65, marks={"rule": "rule", "turn1": "turn"}),
        dict(id="d1", text="My dad went first.", post=0.95, marks={"dad": "dad", "first": "first"}),
        dict(id="p1", voice="pap", text="Warm!", post=0.60, marks={"pwarm": "Warm"}),
        dict(id="d2", text="Then my sister.", gain=1.5, post=0.80, marks={"sister": "sister"}),
        dict(id="n1", voice="nina", text="Warm! ... It tickles!", post=0.55, marks={"nwarm": "Warm", "tickles": "tickles"}),
        dict(id="d3", text="It leaves a black hand on your shirt. You get to keep it.", post=0.65, marks={"leaves": "leaves", "black": "black", "keep": "keep"}),
        dict(id="e1", text="Then it was my turn. I waited. ... And waited. ... Nobody touched me.", post=1.10, marks={"myturn": "turn", "waited": "waited", "waited2": "waited@2", "nobody": "Nobody"}),
        dict(id="e2", text="But they were all looking at me. So I said it anyway. ... Warm.", post=0.90, marks={"looking": "looking", "anyway": "anyway", "lied": "Warm"}),
        dict(id="f1", text="After that night, the bathhouse never got hot again. We burned a whole wall of firewood. ... It stayed cold.", post=0.55, marks={"after": "After", "never1": "never", "wall": "wall", "stayed": "stayed"}),
        dict(id="f2", text="And I was never cold again.", post=0.95, marks={"never2": "never", "again2": "again"}),
        dict(id="g1", text="In the spring, Mom hung my shirt in the sun. There was no hand on it. ... Not on the outside.", post=1.30, marks={"spring": "spring", "sun": "sun", "nohand": "no", "outside": "outside"}),
        dict(id="h1", text="He didn't touch me that night. ... He moved.", post=1.00, marks={"touch": "touch", "moved": "moved"}),
        dict(id="i1", text="And tonight, they're out there again, with their backs to the door. ... Somebody has to be the hand.", post=0.70, marks={"tonight": "tonight", "backs": "backs", "somebody": "Somebody", "be1": "be"}),
        dict(id="n2", voice="nina2", text="Warm!", post=0.20, marks={"last": "Warm"}),
        dict(id="tip", hold=1.1),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
