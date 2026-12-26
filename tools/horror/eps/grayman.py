"""Nightmare Minutes EP74, told: Nobody Looks Up (after the Gray Man of Pawleys Island, who walks the beach before the great storms). No gore.
Clue for the eyes: everything on this beach has a colour, except my sleeve. The pane of the first door shows the sea behind me, and not me."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

HK, LS = -9.0, 60.0                                             # x of the first door and of the last house
FZ = 2.75                                                       # the floor of the porches
GX_, GY_ = 0.2, -15.3                                           # the grill
GM = (57.75, -8.9)                                              # where she sees me
MX_, MY_ = 42.0, 66.0                                           # where I left the road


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


SHOTS = (("0", "a2-0.25", "hook"), ("a2-0.25", "b1-0.30", "bank"), ("b1-0.30", "quiet+0.95", "sea"), ("quiet+0.95", "birds+1.30", "birds"), ("birds+1.30", "c1-0.30", "grill"), ("c1-0.30", "sweater-0.10", "stand"), ("sweater-0.10", "d1-0.35", "warm"),
         ("d1-0.35", "looks-0.30", "last"), ("looks-0.30", "k1-0.30", "girl"), ("k1-0.30", "e1-0.30", "grey"), ("e1-0.30", "keys-0.75", "mother"), ("keys-0.75", "e2-0.35", "keys"), ("e2-0.35", "means+0.10", "drive"), ("means+0.10", "f1-0.50", "seen"),
         ("f1-0.50", "f1_e+0.15", "street"), ("f1_e+0.15", "g1-0.30", "part"), ("g1-0.30", "towels-0.25", "one"), ("towels-0.25", "h1-0.40", "towels"), ("h1-0.40", "short-0.30", "bride"), ("short-0.30", "h2-0.45", "short"), ("h2-0.45", "i1-0.40", "years"),
         ("i1-0.40", "pack-0.30", "him"), ("pack-0.30", "end", "pack"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T("end")


# ---------------------------------------------------------------- the cameras
def _camera():
    import dstage
    T = dstage.Clock(dict(slug="grayman"))
    door = lambda k: ((HK + 0.95, 1.22 + 0.10 * k, FZ + 1.62), (HK + 0.95, 4.2, FZ + 1.16 + 0.02 * k), 23.5)    # noqa: E731  the first and the last picture
    A = {
        "hook": (("0", *door(0)), ("1", *door(1))),
        "bank": (("0", (HK - 1.55, 1.55, FZ + 1.60), (HK - 14, -30, FZ + 1.0), 20), ("0+0.85", (HK - 1.74, 0.55, FZ + 1.60), (-13, -60, 12.5), 20), ("1", (HK - 1.80, 0.10, FZ + 1.58), (-13.5, -60, 14.0), 20)),
        "sea": (("0", (2.0, -28.4, 0.95), (-2.6, -60, 6.0), 22), ("1", (2.0, -28.7, 0.74), (-3.0, -60, 5.4), 22)),
        "birds": (("0", (0.0, -21.0, 2.4), (-1.0, -44.0, 20.5), 20), ("1", (0.0, -20.4, 2.4), (-0.4, -30.0, 14.6), 20)),
        "grill": (("0", (1.35, -17.60, 2.42), (0.14, -14.6, 2.16), 28), ("1", (1.10, -17.25, 2.46), (0.12, -14.6, 2.22), 29)),
        "stand": (("0", (0.95, -16.90, 2.66), (0.12, -14.3, 2.44), 29), ("shout-0.45", (0.36, -15.72, 2.80), (-0.02, -14.2, 2.66), 29), ("1", (0.30, -15.62, 2.80), (-0.02, -14.2, 2.64), 29)),
        "warm": (("0", (0.10, -16.95, 2.74), (-0.42, -14.3, 2.36), 28), ("1", (0.10, -17.25, 2.74), (-0.42, -14.3, 2.34), 28)),
        "last": (("0", (LS - 5.4, -14.8, 2.70), (LS - 1.5, -0.8, 3.20), 27), ("1", (LS - 3.0, -9.6, 2.75), (LS - 1.7, -0.8, 2.85), 29)),
        "girl": (("0", (LS - 1.62, -3.75, 2.62), (LS - 1.82, -0.95, 2.40), 34), ("1", (LS - 1.66, -3.10, 2.60), (LS - 1.82, -0.95, 2.42), 35)),
        "grey": (("0", (LS - 1.30, 0.15, 3.72), (LS - 2.02, -8.0, 1.95), 33), ("gray1-0.10", (LS - 1.42, -0.50, 3.70), (GM[0], GM[1], 2.10), 42), ("1", (LS - 1.46, -0.62, 3.66), (GM[0], GM[1], 2.16), 46)),
        "mother": (("0", (LS + 0.42, 0.30, FZ + 1.50), (LS + 0.93, 2.15, FZ + 1.44), 36), ("1", (LS + 0.50, 0.56, FZ + 1.54), (LS + 0.94, 2.15, FZ + 1.49), 38)),
        "keys": (("0", (LS + 1.66, 3.66, FZ + 1.56), (LS + 1.44, 2.4, FZ + 1.36), 28), ("1", (LS + 1.66, 3.54, FZ + 1.54), (LS + 1.40, 2.4, FZ + 1.34), 29)),
        "drive": (("0", (1.10, 17.6, 2.50), (0.10, 34, 2.05), 30), ("1", (1.10, 17.9, 2.62), (0.0, 44, 2.35), 31)),
        "seen": (("0", (0.34, 20.0, 2.86), (0.12, 23.0, 2.52), 40), ("1", (0.34, 20.6, 2.86), (0.12, 26.0, 2.50), 40)),
        "street": (("0", (0.75, 20.6, 3.10), (0.0, -4, 2.60), 21), ("1", (0.70, 20.9, 3.02), (0.0, -2, 2.10), 21)),
        "part": (("0", (LS - 2.9, -11.6, 5.3), (LS - 0.98, -3.6, 2.45), 27), ("1", (LS - 2.4, -12.6, 6.3), (LS - 0.98, -3.6, 2.30), 27)),
        "one": (("0", (LS + 5.2, -11.6, 3.7), (LS - 1.6, 2.5, 3.5), 24), ("1", (LS + 10.8, -14.8, 8.4), (LS - 6.8, 3.0, 2.3), 20)),
        "towels": (("0", (LS - 9.0, -5.9, 2.35), (LS - 6.9, -0.6, 2.72), 27), ("1", (LS - 8.2, -5.8, 2.45), (LS - 6.2, -0.6, 2.80), 27)),
        "bride": (("0", (MX_, MY_ + 5.0, 2.02), (MX_ + 11.0, 12, 3.4), 34), ("1", (MX_ + 0.25, MY_ + 3.8, 2.00), (MX_ + 11.3, 12, 3.2), 35)),
        "short": (("0", (MX_ + 0.30, MY_ + 3.0, 1.98), (MX_ + 2.0, MY_ - 3.0, 0.62), 27), ("marsh-0.55", (MX_ + 0.10, MY_ + 0.9, 1.72), (MX_ + 1.2, MY_ - 4.0, 0.72), 27), ("1", (MX_, MY_ + 0.55, 0.96), (MX_ + 3.2, MY_ - 14.0, 1.30), 27)),
        "years": (("0", (MX_, MY_ + 0.55, 0.96), (MX_ + 3.2, MY_ - 14.0, 1.30), 27), ("0+0.4", (MX_, MY_ + 0.55, 0.96), (MX_ + 3.0, MY_ - 14.0, 1.30), 26), ("1", (MX_, MY_ + 0.55, 0.98), (MX_ - 1.1, MY_ - 14.0, 1.40), 21)),
        "him": (("0", (0.70, -11.4, 2.86), (0.15, -20, 1.95), 27), ("1", (0.52, -14.0, 2.66), (0.12, -20, 2.10), 33)),
        "pack": (("0", *door(-1.2)), ("tip", *door(-0.05)), ("1", *door(0))),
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
    import strand as M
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
    nt = sc.world.node_tree                                     # the sky as I (and the water, and the glass) see it, and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    import rehe as RE

    def arm(name, s, cls=None):
        q = (cls or M.Sleeve)(name, m, s)
        if cls is None:
            q.dark()
        return q
    st.got, st.flag = {}, {}
    st.make = dict(
        isle=lambda: M.Island(m, random.Random(4)), sea=lambda: M.Sea(m), bank=lambda: M.Bank(m), flood=lambda: M.Flood(m), birds=lambda: M.Flock(m), camp=lambda: M.Camp(m), line=lambda: M.Line(m), grill=lambda: M.Grill(m, sc), ball=lambda: M.ball(m),
        right=lambda: arm("rt", 1), left=lambda: arm("lf", -1), posy=lambda: M.Posy(m), grey=lambda: M.Grey(m), dad=lambda: M.dad(m), sam=lambda: M.SL.child(m, "sam"), ivy=lambda: M.SL.child(m, "ivy"), man0=lambda: M.man(m, 0), man1=lambda: M.man(m, 1),
        pal0=lambda: M.Pal(m, 0), pal1=lambda: M.Pal(m, 1), wren=lambda: M.wren(m), mom=lambda: M.Mom(m), marm=lambda: M.momarm(m), keys=lambda: M.Keys(m), hooks=lambda: M.keyboard(m, (LS + 1.76, 2.49, FZ + 1.42)), car=lambda: M.Wagon(m, sc),
        pop=lambda: M.pop(m), tongs=lambda: M.tongs(m), rain=lambda: M.SL.Regen(4200, ((-7, 7), (0, 15), (0, 7))), dust=lambda: M.E.Specks("st_dust", 260, m["sand_"], 0.011, 3), you=lambda: M.SL.myarm(m, "yo", 1), puffs=lambda: M.E.Puffs("st_smoke", 16, True))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.lamp = M.BZ.lamp("room", "POINT", (1.0, 0.74, 0.42), 0.0, 0.10)
    st.bolt = M.BZ.lamp("bolt", "SUN", (0.80, 0.84, 1.0), 0.0, 0.1)
    st.bolt.data.angle = 0.02
    st.hero = V3((0, 0, 1.0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 40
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


WARM, PALE, BLUE, GOLD, ROSE = (1.0, 0.80, 0.56), (0.88, 0.94, 1.0), (0.55, 0.72, 1.0), (1.0, 0.78, 0.46), (1.0, 0.72, 0.62)


def animate(st, f):
    import bpy
    import birch as BI
    import strand as M
    import numpy as np
    from mathutils import Matrix, Vector as V3
    T, t, m = st.T, f["t"], st.m
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = f["cam"].translation.copy()
    c3 = f["cam"].to_3x3()
    L = lambda x, y, z: f["cam"] @ V3((x, y, z))    # noqa: E731
    Dv = lambda x, y, z: c3 @ V3((x, y, z))    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.9) - 2.1) / 0.10)    # noqa: E731  1 = shut
    hide = lambda q: q.hide()    # noqa: E731
    nil = lambda q: q.set()    # noqa: E731
    lost = lambda q: setattr(q, "matrix_world", M.FAR)    # noqa: E731
    away = dict(isle=lambda q: q.set(False), sea=hide, bank=lambda q: q.set(False), flood=hide, birds=nil, camp=lambda q: q.set(False), line=lambda q: q.set(False), grill=lambda q: q.set(False), ball=lost, right=lambda q: q.place(), left=lambda q: q.place(), posy=nil, grey=hide,
                dad=hide, sam=lambda q: q.g.hide(), ivy=lambda q: q.g.hide(), man0=hide, man1=hide, pal0=hide, pal1=hide, wren=lambda q: q.g.hide(), mom=hide, marm=hide, keys=nil, hooks=lambda q: [setattr(o, "hide_render", True) for o in q[1]], car=nil, pop=lost, tongs=lost,
                rain=nil, dust=lambda q: q.set(None), you=lambda q: q.place(), puffs=lambda q: q.hide())
    for k, q in st.got.items():
        away[k](q)

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            away[k](st.got[k])
            calm()
        return st.got[k]
    for a in st.area:
        a.data.energy = 0
    st.lamp.data.energy = st.bolt.data.energy = 0
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731

    def light(sun, d, col, amb, exp, lo, hi, mist, soft=0.015):
        st.sky(lo, hi, 1.0), BI.mist(mist)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = sun, col, soft
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, st.sc.view_settings.exposure = amb, exp
    eve = lambda e=4.6, d=(0.74, -0.64, -0.20), exp=0.0, amb=1.0: light(e, d, (1.0, 0.56, 0.27), amb, exp, (0.90, 0.46, 0.32), (0.20, 0.22, 0.46), (0.56, 0.36, 0.38))    # noqa: E731
    morn = lambda e=4.6, d=(-0.70, 0.56, -0.34), exp=-0.38, amb=0.95: light(e, d, (1.0, 0.91, 0.76), amb, exp, (0.46, 0.70, 0.76), (0.055, 0.24, 0.52), (0.44, 0.60, 0.66))    # noqa: E731

    def night(k=0.0, exp=0.95, amb=1.7):
        """k: lightning."""
        light(0.55, (0.35, 0.35, -0.8), (0.60, 0.74, 1.0), amb + 1.0 * k, exp, tuple(a + b * k for a, b in zip((0.040, 0.056, 0.080), (0.13, 0.14, 0.21))), tuple(a + b * k for a, b in zip((0.012, 0.018, 0.032), (0.045, 0.05, 0.09))), tuple(a + b * k for a, b in zip((0.030, 0.042, 0.060), (0.07, 0.075, 0.12))), 0.05)
        st.bolt.data.energy = 2.0 * k
        st.bolt.matrix_world = V3((-0.45, 0.62, -0.60)).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def flash(*at):
        """Two quick strokes and a slow end for each time in `at`."""
        k = 0.0
        for a in at:
            d = t - a
            if 0 <= d < 0.9:
                k = max(k, max(0.0, 1 - d / 0.10), 0.85 * max(0.0, 1 - abs(d - 0.21) / 0.07), 0.42 * max(0.0, 1 - max(0.0, d - 0.25) / 0.6) if d > 0.25 else 0.0)
        return k
    grd = M.gz1
    posy_ = lambda M_: M_ @ G(V3((0.075, -0.345, 1.045)), V3((-0.62, -0.74, 0.26)), V3((-0.74, 0.60, -0.10)))    # noqa: E731  his left hand comes out of the cloak with the flowers
    M.colour(m, 0.0)
    m["panek"].default_value = 0.20
    m["bulbk"].inputs["Emission Strength"].default_value = 4.0
    hero, wide = V3((0, 0, 1.5)), 1.0
    isle = need("isle")
    isle.last.open(0.0), isle.lampset([0.0] * 6, cam)          # every shot starts from a shut door and dark lamps
    evening = w in ("hook", "bank", "sea", "birds", "grill", "stand", "warm", "last", "girl", "grey", "mother", "keys", "drive", "seen", "pack")
    wind = 1.0

    def fist(h, at, k, pull=0.0):
        """My right hand at the glass: k 0 a raised fist that knocks (its back to me), 1 a flat hand on it; `at` where the knuckles (or the palm) touch.
        pull: 1 the fist is drawn back, 0 it touches."""
        F_ = V3((-0.20, 0.46, 0.86)).lerp(V3((0.20, -0.02, 0.98)), pull).lerp(V3((-0.10, 0.10, 0.99)), k).normalized()
        n_ = V3((-0.30, 0.84, -0.45)).lerp(V3((-0.40, 0.91, 0.10)), pull).lerp(V3((-0.02, 0.995, -0.10)), k).normalized()
        n_ = (n_ - F_ * n_.dot(F_)).normalized()
        wr = V3(at) - (F_ * 0.092 + n_ * 0.050).lerp(F_ * 0.10 + n_ * 0.030, k)
        h.set(tuple(a + (b - a) * k for a, b in zip((1.05, 1.08, 1.10, 1.12), (0.06, 0.03, 0.05, 0.10))), 0.85 - 0.70 * k)
        h.place(G(wr, F_, n_), L(0.40, -0.76, -0.40).lerp(L(0.36, -0.60, -0.10), k), Dv(0.7, -0.8, 0.1), 0.34)

    def bouquet(at, axis=(0.10, 1.0, 0.16), sh=(-0.40, -0.56, 0.05), hn=(-0.8, -0.6, 0.2)):
        """My left hand with the flowers."""
        h, p = need("left"), need("posy")
        A_ = Dv(*axis).normalized()
        out = Dv(0.42, 0.10, -0.90)
        F_ = (out - A_ * out.dot(A_)).normalized()
        n_ = F_.cross(A_)                                       # the palm looks to the right
        c = L(*at)
        h.set((1.12, 1.16, 1.20, 1.24), 0.80)
        h.place(G(c - F_ * 0.070 - n_ * 0.026, F_, n_), L(*sh), Dv(*hn), 0.34)
        p.set(tr(c) @ A_.to_track_quat("Z", "Y").to_matrix().to_4x4())
        for o in p.ob:
            o.visible_shadow = o.visible_glossy = False

    def supper(up=0.0):
        """The family at the table; up: how far the boy has looked up."""
        x, y, z = HK + 0.93, 4.55, FZ
        d, a, b = need("dad"), need("sam"), need("ivy")
        q = 0.5 + 0.5 * S(1.5 * t)
        Md = tr((x + 0.02, y + 0.92, z)) @ rot(0.06, 4, "Z")
        i = Md.inverted()
        d.pose(Md, dict(nod=0.42, yaw=-0.12 + 0.10 * S(0.7 * t), lids=0.55, smile=0.22), None, lean=0.16, hands=(G(V3((x - 0.10, y + 0.36 + 0.02 * q, z + 0.96 + 0.05 * q)), V3((0.18, -0.80, -0.56)), V3((0.30, 0.52, -0.80))), G(V3((x + 0.20, y + 0.40, z + 0.90)), V3((-0.32, -0.88, -0.32)), V3((-0.20, 0.30, -0.93)))))
        kn = 0.5 + 0.5 * S(2.1 * t + 1)
        a.stand(x - 0.74, y, PI / 2, z + 0.03, nod=0.40 - 0.42 * up, head=0.10 + 0.0 * up - 0.95 * up, hands=(G(V3((x - 0.46, y - 0.12, z + 0.80 + 0.07 * kn)), V3((0.90, 0.10, 0.40)), V3((0.35, 0.10, -0.92))), G(V3((x - 0.46, y + 0.14, z + 0.80 + 0.07 * kn)), V3((0.90, -0.10, 0.40)), V3((0.35, -0.10, -0.92)))), face=dict(lids=0.62 + 0.36 * up, smile=0.10, gaze=(0, 0)))
        b.stand(x + 0.74, y, -PI / 2, z + 0.0, nod=0.36, head=0.10 * S(0.9 * t), hands=(G(V3((x + 0.46, y + 0.12, z + 0.80 + 0.05 * (1 - kn))), V3((-0.90, -0.10, 0.40)), V3((-0.35, -0.10, -0.92))), G(V3((x + 0.46, y - 0.14, z + 0.82)), V3((-0.90, 0.10, 0.40)), V3((-0.35, 0.10, -0.92)))), face=dict(lids=0.60, smile=0.35))
        M.PU.seated(a, 1.0), M.PU.seated(b, 1.0)
        st.lamp.data.energy, st.lamp.location = 88, isle.hook.lampat - V3((0, 0, 0.02))
        st.lamp.data.color = (1.0, 0.74, 0.42)

    if evening:
        eve()
        isle.set(True, "ok", True, t, wind)
    if w in ("hook", "pack"):
        need("sea").set(t % 69.0 if w == "hook" else t - 69.0, 0.9), need("bank").set(True)
        up = 0.0
        if w == "hook":
            K = [T("knocked") - 0.20 + 0.34 * j for j in range(3)]
            hit = max(max(0.0, 1 - abs(t - a) / 0.165) for a in K) ** 1.5
            flat = ease(t, T("every") + 0.75, T("nobody") - 0.05)
            pull = (1 - hit) * (1 - flat)
            at = V3((HK + 1.045 + 0.085 * pull + 0.035 * flat, 2.412 - 0.150 * pull - 0.05 * S(PI * flat), FZ + 1.405 - 0.015 * flat - 0.050 * pull))
            if flat >= 1:
                at.y = 2.410
        else:
            K, flat, pull = [], 0.0, 1.0
            k = ease(t, T("pack") - 0.25, T("tip") + 0.20)
            at = V3((HK + 1.10, 2.10, FZ + 0.84)).lerp(V3((HK + 1.130, 2.262, FZ + 1.355)), k)
            up = ease(t, T("pack") + 0.10, T("pack") + 0.45) * (1 - ease(t, T("pack") + 1.30, T("pack") + 1.65))
        fist(need("right"), at, flat, pull)
        bouquet((-0.150, -0.325, -0.50))
        supper(up)
        F(0, cam + V3((-0.7, -0.5, 0.7)), (HK + 1.05, 2.4, FZ + 1.0), 0.8, 17.0, ROSE), F(1, cam + V3((0.55, -0.15, 0.45)), (HK + 1.08, 2.3, FZ + 1.36), 0.4, 11.0, PALE)
        m["panek"].default_value = 0.13
        hero, wide = V3((HK + 0.95, 3.35, FZ + 1.2)), 0.35
    if w == "bank":
        need("sea").set(t, 0.8), need("camp").set(True)
        need("bank").set(True, max(flash(T("storm") + 0.10), 0.7 * flash(T("storm") + 0.95)), cam, 0 if t < T("storm") + 0.9 else 1)
        hero, wide = V3((-13, -60, 14)), 0.4
    if w == "sea":
        a = 1 - ease(t, T("sea") - 0.25, T("quiet") + 0.35)
        s_ = need("sea")
        s_.set(t0 + u, a, a)
        need("bank").set(True)
        b = need("ball")
        x, y = 0.55 - 0.10 * u, -33.0 + 0.10 * u
        i = int(np.argmin((s_.s.X[0] - x) ** 2)), int(np.argmin((s_.s.Y[:, 0] - y) ** 2))
        z = float(s_.s.P[:, 2].reshape(s_.s.X.shape)[i[1], i[0]])
        b.matrix_world = tr((x, y, z + 0.15)) @ rot(0.9 + 0.35 * a * S(1.3 * t), 4, "X") @ rot(0.4 + 0.25 * a * S(1.0 * t), 4, "Y")
        hero, wide = V3((x, y, 0.15)), 0.5
    if w == "birds":
        need("sea").set(t, 0.0, 0.0), need("bank").set(True), need("camp").set(True)
        need("birds").set((1.0, -40.0 + 13.5 * u, 14.5), t)
        hero, wide = V3((0, -40, 14)), 0.3
    if w in ("grill", "stand", "warm"):
        need("sea").set(t, 0.0, 0.0), need("camp").set(True)
        gz_ = grd(GX_, GY_)
        gust = ease(t, T("shout") - 0.02, T("shout") + 0.16) * (1 - ease(t, T("shout") + 0.75, T("shout") + 1.5)) if w == "stand" else 0.0
        lit = T("light") + 0.02
        k = 0.0 if t < lit else 1.55 * math.exp(-(t - lit) * 1.8) * ease(t, lit, lit + 0.10) + 0.62 * ease(t, lit, lit + 0.3)
        g_ = need("grill")
        g_.set(True, t, cam, k, tr((GX_, GY_, gz_)) @ rot(0.5 * gust, 4, "Z"))
        zg = grd(0.1, -14.4)
        cold = ease(t, T("shout") + 0.10, T("shout") + 0.55) if w == "stand" else 0.0
        p, q = need("man1" if w == "warm" else "man0"), need("pal1" if w == "warm" else "pal0")
        Mp, Mq = tr((-0.02, -14.42, zg)) @ rot(0.10, 4, "Z"), tr((-0.82, -14.55, zg)) @ rot(0.42, 4, "Z")
        jig = 0.012 * S(38 * t) * cold
        if w == "warm":
            r_ = 0.5 + 0.5 * S(9.0 * t)                         # hands rubbed over the fire
            hp = [Mp @ G(V3((s * (0.060 + 0.006 * r_), -0.360, 1.075 + 0.012 * r_ * s)), V3((-s * 0.22, -0.92, 0.32)), V3((-s * 0.62, -0.05, -0.78))) for s in (-1, 1)]
            hq = [Mq @ G(V3((s * 0.125, -0.270, 1.045)), V3((-s * 0.60, -0.66, 0.45)), V3((-s * 0.55, 0.30, -0.78))) for s in (-1, 1)]
            fp = dict(yaw=-0.16, nod=0.10, lids=0.78 - 0.7 * blink(), smile=0.55, gaze=(-6, -4))
            fq = dict(yaw=0.20, nod=0.12, lids=0.78 - 0.7 * blink(1.3), smile=0.45, gaze=(6, -4))
        else:
            n0 = [Mp @ G(V3((-0.235, -0.400, 1.115 + 0.03 * S(2.2 * t))), V3((0.12, -0.90, -0.42)), V3((0.80, 0.28, -0.52))), Mp @ G(V3((0.235, -0.235, 0.990)), V3((-0.55, -0.70, 0.45)), V3((-0.70, 0.55, -0.45)))]
            n1 = [Mp @ G(V3((s * 0.075, -0.205 - 0.035 * (s > 0), 1.170 + jig)), V3((-s * 0.93, 0.10, 0.34)), V3((-s * 0.12, 0.985, -0.10))) for s in (-1, 1)]
            hp = [a.lerp(b, cold) for a, b in zip(n0, n1)]
            q0 = [Mq @ G(V3((s * 0.215, -0.215, 1.000)), V3((-s * 0.72, -0.56, 0.40)), V3((-s * 0.50, 0.62, -0.60))) for s in (-1, 1)]
            q1 = [Mq @ G(V3((s * 0.075, -0.190 - 0.035 * (s > 0), 1.140 + jig)), V3((-s * 0.93, 0.10, 0.34)), V3((-s * 0.12, 0.985, -0.10))) for s in (-1, 1)]
            hq = [a.lerp(b, cold) for a, b in zip(q0, q1)]
            ha = ease(t, lit + 0.10, lit + 0.45) if w == "grill" else 1 - ease(t, t0, t0 + 0.8)
            fp = dict(yaw=0.10 - 0.25 * ha + 0.10 * cold, nod=0.16 - 0.12 * ha + 0.14 * cold, lids=(0.85 - 0.45 * gust) * (1 - 0.95 * blink()), smile=0.30 + 0.35 * ha - 0.28 * cold, jaw=0.45 * ha * abs(S(6.5 * t)), gaze=(5, -3))
            fq = dict(yaw=0.18 * ha - 0.10, nod=0.10 + 0.14 * cold, lids=(0.85 - 0.45 * gust) * (1 - 0.95 * blink(1.1)), smile=0.30 + 0.30 * ha - 0.25 * cold, jaw=0.4 * ha * abs(S(5.7 * t + 1)), gaze=(-4, -4))
            tg = need("tongs")
            if cold < 0.02 and w == "grill":
                tg.matrix_world = hp[0] @ tr((0, -0.035, 0.075)) @ rot(PI / 2 + 0.1, 4, "X") @ rot(0.0, 4, "Y")
        p.pose(Mp, fp, None, lean=0.03 + 0.05 * cold, hands=tuple(hp), hint=(0.85, 0.35, -0.55))
        q.pose(Mq, fq, lean=0.02 + 0.05 * cold, hands=tuple(hq), hint=(0.85, 0.35, -0.55))
        for o in p.tt:
            o.hide_render = fp.get("jaw", 0.0) < 0.16
        if gust > 0.01 or w == "stand":                         # the smoke that my shout carries
            pf = need("puffs")
            for j in range(16):
                a = (t - T("shout")) * 1.35 - 0.045 * j
                on = 0 < a < 1
                y = GY_ + 0.1 + 1.9 * max(0.0, a) ** 0.8
                pf.set(j, (GX_ - 0.10 + 0.13 * S(j * 2.3) - 0.5 * max(0.0, a) * (0.5 + 0.5 * S(j * 1.7)), y, gz_ + 1.02 + 0.55 * max(0.0, a) + 0.10 * S(j * 3.1)) if on else (0, 0, -300), tuple(cam), 0.20 + 0.45 * max(0.0, a), 0.12 * S(PI * max(0.0, min(1.0, a))) if on else 0.0, (0.52, 0.44, 0.44), 0.3 * j + t)
        fk = 0.35 + 0.65 * min(1.4, k)
        F(0, (GX_ + 0.2, GY_ - 0.7, gz_ + 0.9), (-0.3, -14.4, zg + 1.4), 0.5, 13 * fk, (1.0, 0.62, 0.30)), F(1, (1.7, -16.6, zg + 2.4), (-0.3, -14.4, zg + 1.4), 1.0, 26, ROSE), F(2, (-2.2, -13.3, zg + 2.2), (-0.3, -14.4, zg + 1.5), 0.6, 26, GOLD)
        hero, wide = V3((0.0, -14.6, zg + 1.5)), 0.8
    if w in ("last", "girl", "grey"):
        g = need("wren")
        look_ = ease(t, T("looks") - 0.05, T("looks") + 0.40) if w == "girl" else 0.0 if w == "last" else 1.0
        wave = ease(t, T("waves") - 0.25, T("waves") + 0.10) * (1 - ease(t, T("k1") - 0.10, T("k1") + 0.5)) if w == "girl" else 0.0
        x, y, z = LS - 1.8, -0.93, 1.67
        Mg = tr((x, y, z)) @ Matrix.Scale(0.66, 4)
        v = 0.30 * S(9.5 * (t - T("waves")))
        r0, r1 = G(V3((-0.150, -0.330, 1.000)), V3((0.30, -0.72, 0.62)), V3((0.86, 0.10, -0.50))), G(V3((-0.335, -0.215, 1.375)), V3((0.10 + v, -0.14, 0.98)), V3((0.05, -0.99, -0.12)))
        l0 = G(V3((0.165, -0.300, 1.050)), V3((-0.36, -0.60, 0.71)), V3((-0.80, 0.20, -0.56)))
        up = (lambda A: tr(Mg @ A.translation) @ A.to_3x3().to_4x4())    # noqa: E731
        hands = (up(r0.lerp(r1, wave)), up(l0))
        if w == "grey":
            hands = (up(r0), up(l0))
        g.stand(x, y, 0.0, z, nod=0.34 - 0.52 * look_ + (0.10 if w == "grey" else 0), head=0.06 + (0.05 if w == "grey" else 0), tilt=0.10 * wave, hands=hands, face=dict(lids=(0.62 + 0.34 * look_) * (1 - 0.95 * blink(0.6)), smile=0.12 + 0.36 * wave, gaze=(0, 2 * look_)))
        if w != "grey":
            H_ = g.g.hands[1].root.matrix_world.normalized()
            need("pop").matrix_world = tr(H_ @ V3((0, -0.024, 0.058))) @ rot(-0.18, 4, "Y") @ rot(0.12, 4, "X") @ tr((0, 0, -0.028))
        need("sea").set(t, 0.0, 0.0)
        need("line").set(True, t, 0.25)
        isle.last.open(1.35)
        st.lamp.data.energy, st.lamp.location = 34, isle.last.lampat
        F(0, (LS - 2.6, -3.3, 2.9), (x, y, 2.55), 0.8, 30 if w == "girl" else 24, ROSE), F(1, (LS - 0.7, -2.0, 3.2), (x, y, 2.6), 0.5, 10, GOLD)
        hero, wide = V3((x, -1.0, 2.45)), 0.8 if w == "girl" else 0.3
    if w == "grey":
        need("bank").set(True), need("camp").set(True)
        q = need("grey")
        a = math.atan2(cam.x - GM[0], GM[1] - cam.y)
        q.pose(tr((GM[0], GM[1], grd(*GM))) @ rot(a, 4, "Z"), t, dict(yaw=0.0, nod=0.02, lids=0.85), wind=1.0, side=-1, hands=(None, posy_(tr((GM[0], GM[1], grd(*GM))) @ rot(a, 4, "Z"))))
        for o in q.objs():                                      # the sun goes through him
            o.visible_shadow = False
        r = np.random.default_rng(7)                            # sand that blows along the beach, and through him
        P0 = r.random((260, 3))
        x = GM[0] + ((P0[:, 0] * 9 + t * (3.4 + 1.6 * P0[:, 1])) % 9) - 4.5
        y = GM[1] + (P0[:, 1] - 0.5) * 3.0
        z = 1.35 + 1.55 * P0[:, 2] ** 1.7 + 0.10 * np.sin(5 * t + 9 * P0[:, 0])
        need("dust").set(np.stack([x, y, z], 1), 0.0)
        F(2, (GM[0] - 2.5, GM[1] + 3.0, 3.6), (*GM, 2.2), 1.0, 60, PALE)
        k = ease(t, T("gray1") - 0.75, T("gray1") - 0.05)
        hero, wide = V3((LS - 1.8, -0.9, 2.6)).lerp(V3((*GM, 2.4)), k), 0.55
    if w == "mother":
        q, g = need("mom"), need("wren")
        sees = ease(t, T("mother") + 0.55, T("mother") + 1.15)
        Mq = tr((LS + 0.95, 2.30, FZ)) @ rot(-0.10, 4, "Z")
        yaw = 0.50 * (1 - sees) - 0.12 * sees
        q.pose(Mq, dict(yaw=-yaw, nod=0.26 * (1 - sees) - 0.02, lids=(0.74 + 0.26 * sees) * (1 - 0.95 * blink(1.4) * (1 - sees)), smile=0.40 * (1 - sees), gaze=(-6 * (1 - sees), -2 + 3 * sees)), lean=0.03,
               hands=(None, G(V3((LS + 1.345, 2.21, FZ + 1.28)), V3((0.16, -0.42, 0.90)), V3((0.97, 0.10, -0.12)))))
        isle.last.open(1.45)
        need("sea").set(t, 0.0, 0.0)
        st.lamp.data.energy, st.lamp.location = 42, isle.last.lampat
        F(0, (LS - 0.10, 0.45, FZ + 1.9), (LS + 0.95, 2.2, FZ + 1.45), 0.7, 26, ROSE), F(1, (LS + 1.9, 0.7, FZ + 1.9), (LS + 0.95, 2.2, FZ + 1.45), 0.5, 6, PALE)
        hero = q.eye
    if w == "keys":
        isle.last.open(1.50)
        need("sea").set(t, 0.0, 0.0), need("bank").set(True), need("camp").set(True)
        e_, ob = need("hooks")
        for o in ob:
            o.hide_render = False
        h, ks = need("marm"), need("keys")
        rest = V3((LS + 1.76, 2.528, FZ + 1.436))
        k = ease(t, t0 + 0.02, T("keys") - 0.18)
        go = ease(t, T("keys") - 0.05, T("keys") + 0.55)
        Fd, n_ = V3((0.10, -0.94, 0.32)).normalized(), V3((0.90, 0.05, -0.30))
        n_ = (n_ - Fd * n_.dot(Fd)).normalized()
        grab = rest + V3((0.0, 0.012, -0.050))
        far = V3((LS + 1.30, 3.05, FZ + 0.95))
        c = far.lerp(grab, k) + V3((-0.42, 0.62, -0.34)) * go + V3((0, 0.02, 0.06)) * S(PI * go)
        cl = 0.25 + 0.75 * ease(t, T("keys") - 0.24, T("keys") - 0.06)
        h.h.set((0.75 * cl, 0.85 * cl, 0.95 * cl, 1.05 * cl), 0.30 + 0.45 * cl)
        W_ = G(c - Fd * 0.105 - n_ * 0.030, Fd, n_)
        h.bend(V3((LS + 1.72, 3.56, FZ + 0.92)), W_, V3((-0.7, 0.2, -0.7)), 0.30)
        ks.set(tr(rest if go <= 0 else c + V3((0, 0, 0.050)).lerp(V3((0, 0, 0.030)), go)) @ rot(0.0, 4, "Z"), 0.55 * S(11 * (t - T("keys"))) * math.exp(-2.0 * max(0.0, t - T("keys"))) * (t > T("keys") - 0.05))
        q = need("grey")
        q.pose(tr((*GM, grd(*GM))) @ rot(PI + 0.3, 4, "Z"), t, None, side=-1)
        for o in q.objs():
            o.visible_shadow = False
        st.lamp.data.energy, st.lamp.location = 34, V3((LS + 0.7, 4.3, FZ + 2.0))
        F(0, (LS + 2.4, 3.6, FZ + 2.0), rest, 0.5, 5.0, WARM)
        k = ease(t, T("keys") + 0.45, T("keys") + 0.85)
        hero, wide = (rest + V3((0, 0.03, -0.06))).lerp(V3((*GM, 2.3)), k * k), 1.0 - 0.3 * k
    if w in ("drive", "seen"):
        c_ = need("car")
        v = 5.0 * ease(t, T("e2") - 0.9, T("e2") + 2.0) + 2.0
        if w == "drive":
            y = 24.0 + 1.6 * u + 0.95 * u * u
        else:
            y = 24.2 + 0.55 * u + 0.62 * u * u
        Mc = tr((0.05, y, 1.31 + 0.006 * S(9 * t))) @ rot(0.004 * S(3.1 * t), 4, "Y")
        c_.set(Mc, 0.0, 0.0)
        g = need("wren")
        P_ = Mc @ V3((0.12, -1.22, 0.285))
        hands = (None, None)
        if w == "seen":
            hands = (tr(Mc @ V3((0.00, -1.600, 1.035))) @ G(V3((0, 0, 0)), V3((0.0, 0.52, 0.85)), V3((0.0, -0.85, 0.52))), None)
        g.stand(P_.x, P_.y, 0.0, P_.z, nod=-0.02, head=0.05, tilt=0.06 * S(1.1 * t), hands=hands, face=dict(lids=0.92 * (1 - 0.95 * blink(1.9)), smile=0.0, gaze=(0, 1)))
        eve(4.2, (0.60, -0.76, -0.20))
        F(0, Mc @ V3((0.50, -1.98, 1.30)), Mc @ V3((0.10, -1.30, 1.18)), 0.30, 3.6 if w == "seen" else 1.6, ROSE), F(1, (cam.x + 0.6, cam.y + 0.4, 3.9), Mc @ V3((0.1, -2.2, 0.9)), 0.8, 14 if w == "seen" else 0, ROSE)
        if w == "drive":                                        # dust behind the wheels
            pf = need("puffs")
            for j in range(16):
                a = (0.9 * t + j / 16) % 1.0
                pf.set(j, ((-0.7 if j % 2 else 0.7) * (1 + 0.5 * a), y - 2.2 - 2.4 * a, 1.42 + 0.40 * a), tuple(cam), 0.16 + 0.50 * a, 0.13 * S(PI * a) * ease(u, 0.0, 0.8), (0.85, 0.52, 0.36), 0.4 * j + 0.3 * t)
        hero = Mc @ (V3((0, -2.3, 1.0)) if w == "drive" else V3((0.1, -1.4, 1.2)))
        wide = 0.6
    if w == "street":
        k = flash(T("night") + 0.10, T("f1_e") - 0.22)
        night(k)
        front = -7.0 + 25.5 * ease(t, t0 - 1.0, t1 + 0.9)
        lev = need("flood").street(t, front)
        on_ = lambda y: 1 - ease(front, y + 1.0, y + 1.6)    # noqa: E731  each pair goes out when the water reaches it
        fl = lambda s: 0.0 if S(47 * t + s) * S(29 * t + 2 * s) > 0.72 else 1.0    # noqa: E731
        isle.set(True, "ok", True, t, 2.4, 2.0, 0.55)
        isle.lampset([on_(y) for y in (-3.6, 4.4, 12.0) for _ in (0, 1)], cam)
        for j, (kd, x, dy) in enumerate((("ball", -1.1, 1.3), ("grill", 1.5, 2.6))):   # what the evening left behind
            y = front - dy
            z = lev(x, y)
            z = 1.32 if z is None else z
            o = need(kd)
            if kd == "ball":
                o.matrix_world = tr((x + 0.3 * S(1.3 * t), y, z + 0.13)) @ rot(-2.4 * t, 4, "X")
            else:
                o.set(True, t, cam, 0.0, tr((x + 0.25 * S(1.1 * t), y, z - 0.42)) @ rot(1.2 * S(0.8 * t) + 2, 4, "Z") @ rot(0.55 + 0.14 * S(2.3 * t), 4, "X"))
        r = need("rain")
        r.b[:, 0], r.b[:, 1] = (cam.x - 7, cam.y - 15.6, 0.6), (cam.x + 7, cam.y - 0.6, 7.6)
        r.set(t, tuple(cam), 0.32 + 1.2 * k)
        hero, wide = V3((0, min(12.0, front - 1), 1.6)), 0.4
    if w == "part":
        k = max(flash(T("f1_e") + 0.75), 0.8 * flash(T("f1_e") + 1.75))
        night(k, 1.0, 1.9)
        isle.set(True, "ok", True, t, 2.6, 2.0, 0.0)
        for i, h in enumerate(isle.houses[:7]):
            h.state(None)
        need("flood").part(t, LS - 1.0, -4.2, 0.42 + 0.58 * ease(t, t0 - 0.6, t1), 0.52)
        q = need("grey")
        q.pose(tr((LS - 1.0, -4.0, 1.30)) @ rot(-0.12, 4, "Z"), t, dict(nod=0.05), wind=1.25, side=1)
        for o in q.objs():
            o.visible_shadow = False
        r = need("rain")
        r.b[:, 0], r.b[:, 1] = (LS - 9, -12.5, 0.6), (LS + 5, 2.5, 7.6)
        r.set(t, tuple(cam), 0.36 + 1.2 * k)
        F(0, (LS - 4.5, -9.0, 5.5), (LS - 1, -4, 2.2), 1.5, 150, PALE)
        hero, wide = V3((LS - 1, -4, 2.3)), 0.4
    if w in ("one", "towels"):
        morn()
        isle.set(True, "one", True, t, 0.6, 1.0, 0.0)
        need("sea").set(t, 0.55, 0.6), need("line").set(True, t, 0.6)
        isle.last.open(0.0)
        hero, wide = (V3((LS - 2, 0, 3.4)) if w == "one" else V3((LS - 7.4, -0.5, 2.7))), 0.35
    if w in ("bride", "short", "years"):
        lit = 1.0
        light(3.0, (0.75, -0.55, -0.15), (1.0, 0.56, 0.27), 1.0, 0.0, (0.86, 0.42, 0.30), (0.17, 0.18, 0.42), (0.50, 0.32, 0.36))
        isle.set(True, "first", False, t, 0.7, 1.0, 3.0)
        gone = 0.0
        if w == "years":
            y_ = (t - t0) / (t1 - t0)                           # two hundred years in three seconds
            n_ = 0.5 + 0.5 * math.cos(2 * PI * 4.0 * y_)        # days and nights
            many = ease(y_, 0.12, 0.92)
            on_ = [7] + [i for j, i in enumerate((6, 5, 4, 3, 2, 1, 0)) if many > (j + 0.5) / 7.5]
            isle.set(True, on_, many > 0.62, t, 0.7, 1.0, 2.0 + 5.0 * (1 - n_))
            isle.grass2.hide_render = isle.grass2.children[0].hide_render = many > 0.62
            a = lambda p, q: tuple(x * n_ + y * (1 - n_) for x, y in zip(p, q))    # noqa: E731
            light(3.0 * n_ + 0.25 * (1 - n_), (0.75, -0.55, -0.15 - 0.35 * S(2 * PI * 2 * y_) ** 2), a((1.0, 0.56, 0.27), (0.6, 0.74, 1.0)), 1.0, 0.0, a((0.86, 0.42, 0.30), (0.070, 0.095, 0.165)), a((0.17, 0.18, 0.42), (0.016, 0.024, 0.060)), a((0.50, 0.32, 0.36), (0.050, 0.070, 0.120)))
            isle.lampset([(1 - n_) * (many > 0.8)] * 6 if many > 0.62 else [0.0] * 6, cam)
            gone = ease(y_, 0.05, 0.55)
            hero, wide = V3((MX_ + 2.2, MY_ - 8, 0.5)), 0.35
        M.colour(m, 1.0 - gone)
        if w == "bride":
            bouquet((0.030, -0.128, -0.60), (0.06, 1.0, 0.20), (-0.22, -0.72, -0.34), (-0.5, -0.8, -0.5))
            F(0, cam + V3((0.7, 0.5, 0.6)), L(0, -0.1, -0.6), 0.5, 3.8, GOLD), F(1, L(-0.6, 0.1, -0.2), L(0, -0.1, -0.6), 0.4, 1.6, ROSE)
            k = ease(t, T("marry") + 0.35, T("marry") + 1.05)
            hero, wide = L(0, -0.05, -0.61).lerp(V3((LS, 5, 3)), k), 0.45
        else:
            fall = T("marsh") - 0.30
            p = need("posy")
            land = V3((MX_ + 0.42, MY_ - 1.25, 0.0))
            land.z = max(M.MARSH, grd(land.x, land.y)) + 0.045
            Me = tr(land) @ rot(0.9, 4, "Z") @ rot(PI / 2 - 0.08, 4, "X")
            if w == "short" and t < fall:
                bouquet((-0.115, -0.165 - 0.02 * S(5.2 * u), -0.50))
            else:
                k = min(1.0, max(0.0, (t - fall) / 0.42)) if w == "short" else 1.0
                p.set(Me if k >= 1 else tr((land + V3((-0.18, 0.55, 0.85))).lerp(land, k) + V3((0, 0, 0.35 * (k - k * k)))) @ rot(0.9, 4, "Z") @ rot((PI / 2 - 0.08) * k ** 0.7, 4, "X"))
                if w == "short":
                    h = need("left")                            # the hand that let go
                    k2 = ease(t, fall - 0.05, fall + 0.45)
                    c = L(-0.115 - 0.10 * k2, -0.165 - 0.30 * k2, -0.50)
                    A_, out = Dv(0.10, 1.0, 0.16).normalized(), Dv(0.42, 0.10, -0.90)
                    F_ = (out - A_ * out.dot(A_)).normalized()
                    n_ = F_.cross(A_)
                    h.set((1.12 - 0.9 * k2, 1.16 - 0.95 * k2, 1.20 - 0.95 * k2, 1.24 - 0.9 * k2), 0.80 - 0.6 * k2)
                    h.place(G(c - F_ * 0.070 - n_ * 0.026, F_, n_), L(-0.40, -0.56, 0.05), Dv(-0.8, -0.6, 0.2), 0.34)
            F(0, (cam.x + 0.9, cam.y - 0.4, cam.z + 0.9), land + V3((0, 0, 0.1)), 0.5, 5.0 if w == "short" else 4.0 * (1 - 0.7 * gone), GOLD)
            if w == "short":
                hero, wide = L(0, -0.12, -0.5).lerp(land, ease(t, t0 + 0.5, t0 + 1.3)).lerp(V3((LS, 5, 3)), 0.12 * ease(t, fall + 0.6, t1)), 0.5
            else:
                hero = land
    if w == "him":
        morn(4.4, (-0.62, 0.52, -0.40), -0.62, 0.85)
        isle.set(True, "ok", True, t, 0.7)
        need("sea").set(t, 0.6, 0.6), need("camp").set(True)
        q = need("grey")
        x, y = 0.10, -18.4
        stop = ease(t, T("dont") - 0.10, T("dont") + 0.35)
        Mg = tr((x, y, grd(x, y))) @ rot(PI + 0.05, 4, "Z")
        q.pose(Mg, t, dict(yaw=0.05, nod=0.02, lids=0.90 * (1 - 0.9 * blink(0.4)), smile=0.0), wind=1.0, side=1, hands=(None, posy_(Mg)))
        for o in q.objs():
            o.visible_shadow = False
        h = need("you")                                         # your own hand, about to wave
        r_ = ease(t, T("ever") + 0.10, T("ever") + 0.75) * (1 - ease(t, T("dont") + 0.95, T("dont") + 1.55))
        a = 0.28 * S(9.0 * (t - T("ever"))) * (1 - stop)
        F_, n_ = Dv(-0.10 + a, 0.985, -0.10), Dv(0.04, -0.10, -0.99)
        n_ = (n_ - F_ * n_.dot(F_)).normalized()
        h.set((0.05, 0.03, 0.05, 0.10), 0.12)
        h.place(G(L(0.150, -0.62 + 0.40 * r_, -0.62), F_, n_), L(0.30, -0.86, -0.08), Dv(0.7, -0.6, 0.2), 0.34)
        F(0, cam + V3((0.3, 0.3, 0.5)), L(0.15, -0.2, -0.6), 0.5, 2.2, WARM), F(1, (x + 1.6, y + 2.6, 3.8), (x, y, 2.2), 1.0, 34, PALE)
        hero, wide = q.eye.copy(), 0.6
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 / max(0.05, wide) * 1.5
    d.focus_distance = focus(st, f)


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


def movers(st):
    import bpy
    import strand as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    house = lambda h: mesh(h.root)    # noqa: E731
    return dict(right=g["right"].objs(), left=g["left"].objs(), you=g["you"].objs(), marm=g["marm"].objs(), hook=house(g["isle"].hook), last=house(g["isle"].last), dad=g["dad"].objs(), sam=g["sam"].objs(), ivy=g["ivy"].objs(), wren=g["wren"].objs(), mom=g["mom"].objs(),
                man0=g["man0"].objs(), man1=g["man1"].objs(), pal0=g["pal0"].objs(), pal1=g["pal1"].objs(), gman=g["grey"].objs(), grill=mesh(g["grill"].root), car=mesh(g["car"].s.root), camp=mesh(g["camp"].root)), \
        ("st_", "h_", "l_", "gm", "mom", "mm", "mn", "dd", "wren", "sam", "ivy", "pl_", "n_")


PAIRS = (("right", "hook"), ("left", "hook"), ("dad", "hook"), ("sam", "hook"), ("ivy", "hook"), ("dad", "sam"), ("dad", "ivy"), ("man0", "pal0"), ("man1", "pal1"), ("man0", "grill"), ("pal0", "grill"), ("man1", "grill"), ("pal1", "grill"), ("wren", "last"), ("mom", "last"), ("marm", "last"),
         ("wren", "car"), ("gman", "camp"), ("gman", "last"), ("man0", "camp"), ("pal0", "camp"))
BLACK = []

CAPS = []

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


MIX = [
    # the door, the beach
    ("rollers74", "0", "a2-0.25", 0.13, dict(LOOP, lp=1500)), ("rollers74", "a2-0.25", "sea-0.10", 0.24, dict(LOOP, start=3.0)), ("shore_wind", "0.05", "b1-0.30", 0.17, dict(LOOP, fadein=0.3)),
    one("puff74", "knocked-0.20", 0.8, 0.42, 0.10), one("puff74", "knocked+0.14", 0.8, 0.42, 0.10), one("puff74", "knocked+0.48", 0.8, 0.46, 0.10),
    one("thunder_far", "storm+0.45", 4.0, 0.22, fade=1.2),
    one("hush74", "sea-0.30", 6.0, 0.42, fade=0.8), ("calm74", "sea+0.80", "c1-0.30", 0.16, dict(LOOP, fadein=1.2)),
    one("flock74", "birds-0.75", 3.2, 0.42, fade=0.5),
    ("fire_wisp", "birds+1.30", "light", 0.14, LOOP), one("grill74", "light+0.02", 2.2, 0.50, 0.10), ("fire_wisp", "light+0.4", "d1-0.35", 0.26, LOOP), one("fire_pop", "light+1.05", 1.5, 0.18),
    # I shout
    ("calm74", "c1-0.30", "d1-0.35", 0.12, LOOP), one("shout74", "shout+0.02", 2.5, 0.62, 0.10), one("fire_pop", "shout+0.30", 1.4, 0.22),
    ("fire_wisp", "sweater-0.10", "d1-0.35", 0.12, LOOP),
    # somebody sees me
    ("calm74", "d1-0.35", "e1-0.30", 0.14, LOOP), one("shore_tune", "looks+0.05", 7.6, 0.30, 0.02, fade=1.6), ("rollers74", "k1-0.30", "e1-0.30", 0.08, dict(LOOP, lp=900, start=5.0)),
    ("shore_wind", "k1-0.30", "e1-0.30", 0.10, dict(LOOP, start=6.0, fadein=0.4)),
    ("calm74", "e1-0.30", "e2-0.35", 0.10, dict(LOOP, lp=1500)), one("keys74", "keys", 1.6, 0.52, 0.06), one("keys_small", "keys+0.75", 1.0, 0.18),
    one("car_door", "e2-0.38", 1.6, 0.20, lp=2600), ("ute_drive", "e2-0.35", "f1-0.50", 0.24, dict(LOOP, fadein=0.3, lp=2200)), one("shore_tune", "means+0.10", 4.2, 0.22, 0.02, start=8.72, fade=1.2),
    # the night
    ("gale74", "f1-0.50", "g1-0.30", 0.26, dict(LOOP, fadein=0.12)), one("crack74", "night+0.12", 4.0, 0.52, 0.05, fade=0.8), one("surge74", "f1-0.45", 3.2, 0.46, fade=0.5, start=1.2),
    one("crack74", "f1_e-0.18", 3.6, 0.50, 0.05, fade=0.9), ("parted74", "f1_e+0.15", "g1-0.30", 0.34, dict(LOOP, fadein=0.10)), one("crack74", "f1_e+1.80", 2.2, 0.26, 0.05, fade=0.5, lp=900),
    # the morning
    ("dawn74", "g1-0.30", "h1-0.40", 0.34, dict(LOOP, start=0.6)), ("towels74", "towels-0.60", "h1-0.40", 0.34, dict(LOOP, fadein=0.2)),
    # two hundred years ago
    ("marsh74", "h1-0.40", "h2-0.45", 0.22, dict(LOOP, start=0.4)), one("shore_tune", "h1-0.30", 5.1, 0.36, 0.02, fade=0.5),
    one("steps74", "short-0.10", 2.9, 0.40, 0.05), one("posy74", "marsh+0.10", 2.4, 0.46, 0.04), one("years74", "h2-0.45", 3.4, 0.40, fade=0.3), ("marsh74", "h2-0.45", "i1-0.40", 0.10, dict(LOOP, start=5.0)),
    # and now you
    ("rollers74", "i1-0.40", "pack-0.30", 0.15, dict(LOOP, start=2.4, fadein=0.5)), ("shore_wind", "i1-0.40", "pack-0.30", 0.14, dict(LOOP, start=0.0, fadein=0.3)),
    ("rollers74", "pack-0.30", "end", 0.13, dict(LOOP, lp=1500, start=6.5)), ("shore_wind", "pack-0.30", "end", 0.17, dict(LOOP, start=9.0)), one("puff74", "tip+0.35", 0.7, 0.40, 0.10),
]
SOUND = dict(drone=[("0", 0.20), ("quiet", 0.30), ("birds+1.30", 0.12), ("c1", 0.25), ("sweater", 0.08), ("d1", 0.05), ("k1", 0.14), ("e1", 0.34), ("means", 0.30), ("f1-0.50", 0.45), ("g1-0.30", 0.0), ("h1", 0.05), ("marsh", 0.30), ("i1-0.40", 0.25), ("end", 0.25)],
             booms=[("e1-0.30", 0.20), ("f1-0.50", 0.36), ("i1-0.40", 0.12)], heart=[("k1", "e1-0.30")], sting=[])
EP = dict(
    slug="grayman", look="squall", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=[],
    spoken={},
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="I've knocked on every door on this beach. ... Nobody looks up.", pre=0.45, post=0.55, marks={"knocked": "knocked", "every": "every", "nobody": "Nobody"}),
        dict(id="a2", text="And the storm comes tomorrow.", post=0.75, marks={"storm": "storm"}),
        dict(id="b1", text="I know how it starts. The sea goes quiet. ... The birds leave. ... And people light the grill.", post=0.70, marks={"sea": "sea", "quiet": "quiet", "birds": "birds", "light": "light"}),
        dict(id="c1", text="So I stand right in front of them. I shout. ... They put on a sweater.", post=0.75, marks={"stand": "stand", "shout": "shout", "sweater": "sweater"}),
        dict(id="d1", text="But at the last house, a little girl looks right at me. ... And she waves.", post=0.70, marks={"last": "last", "looks": "looks", "waves": "waves"}),
        dict(id="k1", voice="wren", text="Mom? ... There's a gray man on the beach.", post=0.85, marks={"mom1": "Mom", "gray1": "gray", "beach1": "beach"}),
        dict(id="e1", text="Her mother doesn't laugh. ... She gets the car keys.", post=0.60, marks={"mother": "mother", "keys": "keys"}),
        dict(id="e2", text="Because on this beach, everybody knows what it means ... if you can see me.", post=1.00, marks={"because": "Because", "means": "means", "seeme": "see"}),
        dict(id="f1", text="That night, the sea walks up the street.", post=2.60, marks={"night": "night", "walks": "walks"}),
        dict(id="g1", text="In the morning, there's one house left. ... Their towels are still on the line.", post=0.90, marks={"morning": "morning", "one": "one", "towels": "towels"}),
        dict(id="h1", text="I came here once to marry a girl. ... I took the short way. ... Across the marsh.", post=0.90, marks={"came": "came", "marry": "marry", "short": "short", "marsh": "marsh"}),
        dict(id="h2", text="That was two hundred years ago.", post=0.90, marks={"two": "two"}),
        dict(id="i1", text="So if you ever see a gray man on the beach ... don't wave. ... Pack.", post=0.15, marks={"ever": "ever", "gray2": "gray", "dont": "don't", "pack": "Pack"}),
        dict(id="tip", hold=1.1),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
