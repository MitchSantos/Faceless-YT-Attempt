"""Nightmare Minutes EP64, told: Every Friday Night, My Brothers Lock Me in the Barn (after the lobizon of Argentina, the seventh son). No gore.
Clue for the eyes: at sunset seven men cross the yard, and six of the long shadows on the barn have ears."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

KX, PX, HY = 200.0, 250.0, -19.0                                # the kitchen, the book, the front of the house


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


SHOTS = (("0", "a2-0.20", "lock"), ("a2-0.20", "b1-0.20", "love"), ("b1-0.20", "everyone-1.30", "line"), ("everyone-1.30", "friday-0.20", "moon"), ("friday-0.20", "b3-0.20", "page"), ("b3-0.20", "c1-0.20", "medal"),
         ("c1-0.20", "s1-0.25", "yard"), ("s1-0.25", "his-0.45", "juan"), ("his-0.45", "mine-0.12", "his"), ("mine-0.12", "d1-0.35", "mine"), ("d1-0.35", "sheep-0.15", "asleep"), ("sheep-0.15", "d2-0.25", "sheep"),
         ("d2-0.25", "except-0.15", "table"), ("except-0.15", "e1-0.25", "me"), ("e1-0.25", "e2-0.25", "phone"), ("e2-0.25", "e3-0.25", "video"), ("e3-0.25", "f1-0.35", "nothing"), ("f1-0.35", "f2-0.30", "run"),
         ("f2-0.30", "door-0.10", "other"), ("door-0.10", "s2-0.25", "door"), ("s2-0.25", "h1-0.35", "hungry"), ("h1-0.35", "s3-0.45", "second"), ("s3-0.45", "tip-0.20", "morning"), ("tip-0.20", "end", "eye"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T("end")


# ---------------------------------------------------------------- the cameras
def _camera():
    import dstage
    T = dstage.Clock(dict(slug="barn"))
    A = {
        "lock": (("0", (0.16, 3.35, 1.32), (0.10, -4.0, 1.50), 24), ("lock+0.75", (0.10, 2.85, 1.32), (0.02, -4.0, 1.46), 24)),
        "love": (("0", (0.50, 3.75, 1.28), (-0.14, 1.38, 0.55), 30), ("1", (0.22, 3.40, 1.16), (-0.22, 1.38, 0.52), 31)),
        "line": (("0", (9.30, HY + 5.75, 1.50), (9.26, HY + 3.4, 1.40), 32), ("six+2.45", (4.92, HY + 5.55, 1.36), (4.86, HY + 3.4, 1.22), 32), ("1", (4.84, HY + 5.40, 1.34), (4.80, HY + 3.4, 1.20), 33)),
        "moon": (("0", (-1.9, -6.6, 1.10), (-6.6, -15.8, 4.1), 27), ("1", (-2.2, -7.2, 1.25), (-6.8, -15.8, 5.0), 28)),
        "page": (("0", (PX - 0.13, -0.13, 0.36), (PX - 0.11, 0.000, 0.0), 40), ("wolf-0.10", (PX + 0.215, -0.115, 0.315), (PX + 0.222, 0.004, 0.0), 41), ("1", (PX + 0.222, -0.095, 0.270), (PX + 0.224, 0.012, 0.0), 42)),
        "medal": (("0", (KX - 0.62, 1.22, 1.62), (KX - 1.92, 1.36, 1.545), 35), ("medal-0.45", (KX - 0.98, 1.27, 1.55), (KX - 1.92, 1.36, 1.49), 38), ("medal+0.10", (KX - 1.36, 1.31, 1.42), (KX - 1.92, 1.356, 1.375), 40), ("1", (KX - 1.40, 1.32, 1.41), (KX - 1.92, 1.355, 1.370), 41)),
        "yard": (("0", (2.70, -12.2, 4.70), (-1.45, 0.0, 1.25), 38), ("1", (2.40, -11.2, 4.45), (-1.60, 0.0, 1.22), 40)),
        "juan": (("0", (0.10, 1.25, 1.47), (0.00, -0.45, 1.555), 46), ("1", (0.07, 0.92, 1.50), (0.00, -0.55, 1.580), 47)),
        "his": (("0", (0.030, 0.56, 1.265), (0.000, 0.0, 1.245), 44), ("1", (0.030, 0.50, 1.262), (0.000, 0.0, 1.240), 45)),
        "mine": (("0", (-0.12, 1.06, 1.42), (-0.25, 0.0, 1.235), 33), ("1", (-0.10, 1.00, 1.41), (-0.21, 0.0, 1.230), 34)),
        "asleep": (("0", (0.52, 3.12, 0.52), (0.05, 0.20, 3.05), 24), ("1", (0.52, 3.12, 0.54), (0.02, 0.20, 2.85), 24)),
        "sheep": (("0", (-7.02, -4.72, 0.56), (-9.6, -5.10, 0.44), 27), ("1", (-7.08, -4.74, 0.52), (-9.6, -5.08, 0.36), 27)),
        "table": (("0", (KX + 0.02, -0.92, 1.36), (KX, 1.95, 0.98), 25), ("1", (KX + 0.01, -0.62, 1.33), (KX, 1.95, 1.02), 26)),
        "me": (("0", (KX + 0.01, -0.50, 1.30), (KX + 0.01, 0.70, 0.845), 25), ("1", (KX + 0.01, -0.47, 1.30), (KX, 0.86, 0.900), 25)),
        "phone": (("0", (0.06, 5.46, 0.90), (0.00, 6.30, 0.44), 30), ("all-0.30", (0.03, 5.62, 0.70), (0.00, 6.30, 0.47), 33), ("1", (0.02, 5.56, 0.68), (0.00, 6.30, 0.48), 30)),
        "video": (("0", (0.06, 6.15, 1.12), (0.12, 3.0, 0.70), 27), ("1", (0.06, 6.15, 1.12), (0.12, 3.0, 0.70), 27)),
        "nothing": (("0", (0.03, 4.08, 1.42), (0.10, 3.30, 1.375), 28), ("1", (0.05, 4.05, 1.43), (0.10, 3.30, 1.385), 28)),
        "run": (("0", (0.06, 1.05, 1.42), (0.10, -6.0, 1.45), 25), ("ran-0.15", (0.06, 0.62, 1.44), (0.60, -6.0, 1.45), 25), ("1", (0.55, -2.90, 1.52), (4.2, -19.0, 1.9), 26)),
        "other": (("0", (0.57, -3.10, 1.52), (4.4, -19.0, 1.9), 26), ("0+0.22", (0.58, -3.24, 1.52), (4.4, -18.0, 1.8), 26), ("other-0.02", (0.50, -3.62, 1.52), (0.0, 0.0, 1.42), 26), ("1", (0.30, -2.70, 1.52), (0.0, 0.0, 1.50), 27)),
        "door": (("0", (-0.22, -0.98, 1.32), (-0.20, 0.0, 1.40), 32), ("g1-0.10", (-0.10, -0.92, 1.96), (-0.12, 0.0, 2.02), 33), ("never+0.10", (-0.06, -1.10, 1.92), (-0.10, 0.0, 1.90), 31), ("1", (0.22, -3.05, 1.60), (-0.10, 0.0, 1.42), 28)),
        "hungry": (("0", (0.72, -1.62, 1.50), (-1.20, -1.30, 1.45), 30), ("eat-0.30", (0.52, -1.56, 1.52), (-0.98, -1.30, 1.56), 34), ("1", (0.08, -1.42, 1.55), (-0.98, -1.30, 1.60), 36)),
        "second": (("0", (0.10, 0.98, 1.50), (0.0, 0.0, 1.36), 34), ("second+0.35", (0.07, 0.80, 1.48), (0.0, 0.0, 1.405), 36), ("1", (0.16, 3.30, 1.42), (0.0, 0.0, 1.50), 25)),
        "morning": (("0", (0.10, 2.55, 1.28), (0.0, 0.0, 1.46), 28), ("1", (0.08, 2.25, 1.34), (0.0, 0.0, 1.52), 29)),
        "eye": (("0", (0.02, 0.74, 1.46), (-0.02, 0.0, 1.42), 34), ("tip+1.05", (-0.03, 0.62, 1.66), (-0.055, 0.0, 2.14), 40), ("1", (-0.045, 0.50, 1.74), (-0.062, 0.0, 2.16), 46)),
    }
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        for j, (s, p, q, ln) in enumerate(A[w]):
            s = t0 if s == "0" else t1 if s == "1" else t0 + float(s[2:]) if s.startswith("0+") else T(s)
            out.append((round(s, 4), *look(p, q, ln, *(("cut",) if j == 0 else ()))))
    return out


# ---------------------------------------------------------------- building
def build(st):
    import bpy
    import birch as BI
    import nstage
    import pampa as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 5000
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives
    lp, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}
    st.make = dict(barn=lambda: M.Barn(m, random.Random(3), sc), yard=lambda: M.Yard(m, random.Random(4), sc), bed=lambda: M.Bed(m), kitchen=lambda: M.Kitchen(m, sc), book=lambda: M.Book(m), phone=lambda: M.Phone(m),
                   treats=lambda: M.Treats(m, need_bale(st)), stand=lambda: _stand(m, need_bale(st)), shades=lambda: M.Shades(m), lids=lambda: M.Lids(m), eye=lambda: M.Eye(m), sun=lambda: M.sun_disc(m), moon=lambda: M.CN.Moon(m),
                   stars=lambda: M.CN.stars(5, 900), dog=lambda: M.dog(sc), me=lambda: _me(m), osd=lambda: M.AL.Osd(m), hr=lambda: M.Brazo("hr", m, 1), hl=lambda: M.Brazo("hl", m, -1), roll=lambda: _roll(m),
                   **{f"b{i}": (lambda i=i: _bro(m, i)) for i in range(6)})
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.says = {k: BI.words(EP["slug"], (k,)) for k in ("s1", "s2")}
    st.hero = V3((0, 0, 1.5))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    calm()
    return sc


def need_bale(st):
    import pampa as M
    if not hasattr(st, "bale") or st.bale is None:
        st.bale = st.got["barn"].one if "barn" in st.got else M.bale_mesh(st.m)
    return st.bale


def _stand(m, one):
    """The bale my phone stands on."""
    import bpy
    o = bpy.data.objects.new("q_stand", one)
    bpy.context.scene.collection.objects.link(o)
    return o


def _roll(m):
    """What I take from my plate."""
    import pampa as M
    return M.Kitchen.croissant(None, m, None, (0, 0, 0), 0.0)


def _me(m):
    import pampa as M
    q = M.Me(m)
    q.straw = M.strawhair(m, q.h)
    return q


WOOL = (((-0.10, -0.121, 1.16, 1.0), (0.05, -0.131, 1.05, 0.8), (-0.085, -0.103, 1.262, 0.7), (0.15, -0.050, 1.285, 0.9)), ((0.09, -0.124, 1.18, 1.0), (-0.12, -0.108, 1.22, 0.7)), ((-0.06, -0.130, 1.12, 0.9), (0.13, -0.060, 1.285, 0.7)),
        ((0.06, -0.128, 1.14, 1.0),), ((-0.09, -0.122, 1.17, 0.9), (0.10, -0.112, 1.22, 0.6)), ((0.02, -0.133, 1.08, 0.8),))


def _bro(m, i):
    import pampa as M
    q = M.Bro(m, i)
    q.wool(m, WOOL[i])
    return q


def calm():
    import bpy
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


GOLD, AMBER, BLUE, PALE, WARM = (1.0, 0.62, 0.30), (1.0, 0.74, 0.46), (0.45, 0.68, 1.0), (0.88, 0.95, 1.0), (1.0, 0.88, 0.72)
EVE = (-0.40, 0.90, -0.105)                                     # which way the light goes at sunset
MORN = (0.80, 0.42, -0.40)                                      # and in the morning


def animate(st, f):
    import bpy
    import birch as BI
    import gloam as Z
    import pampa as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u, M4 = t - t0, f["cam"]
    k1 = u / (t1 - t0)
    CM, cam = M4.to_3x3(), M4.translation.copy()
    L, Dv = (lambda x, y, z: M4 @ V3((x, y, z))), (lambda x, y, z: CM @ V3((x, y, z)))    # noqa: E731
    at = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    blink = lambda s=0.0: 1 - max(0.0, 1 - abs(((t + s) % 3.7) - 1.9) / 0.09)    # noqa: E731
    off = lambda q: setattr(q, "matrix_world", M.FAR)    # noqa: E731
    away = dict(barn=lambda q: q.set(False), yard=lambda q: q.set(False), bed=lambda q: q.set(False), kitchen=lambda q: q.set(False), book=lambda q: q.set(False), phone=lambda q: q.set(), treats=lambda q: q.set(False), stand=off,
                shades=lambda q: q.set(), lids=lambda q: q.set(), eye=lambda q: q.set(), sun=lambda q: q.set((0, 0, 0)), moon=lambda q: q.set((0, 0, 0)), stars=off, dog=lambda q: q.pose(0, -500, 0, eyes=0.0), me=lambda q: q.hide(),
                osd=lambda q: q.set(), hr=lambda q: q.place(), hl=lambda q: q.place(), roll=off, **{f"b{i}": (lambda q: (q.hide(), q.wolfish(False), q.teeth(0.0))) for i in range(6)})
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
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731
    m = st.m
    m["wingk"].inputs["Emission Strength"].default_value = 0.0
    m["irisk"].inputs["Emission Strength"].default_value = 0.0
    m["brassy"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = {"morning": 0.004, "eye": 0.004, "second": 0.045}.get(w, 0.085)

    def light(sun, col, d, amb, exp, lo, hi, mist):
        st.sky(lo, hi, 1.0), BI.mist(mist)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = sun, col, 0.010
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, st.sc.view_settings.exposure = amb, exp
    eve = lambda exp=0.10, amb=1.2, d=EVE, sun=4.6: light(sun, (1.0, 0.50, 0.22), d, amb, exp, (0.95, 0.35, 0.10), (0.20, 0.20, 0.34), (0.62, 0.25, 0.11))    # noqa: E731
    morn = lambda exp=0.0, amb=1.0, d=MORN, sun=4.6: light(sun, (1.0, 0.86, 0.66), d, amb, exp, (0.80, 0.64, 0.42), (0.22, 0.36, 0.55), (0.62, 0.50, 0.35))    # noqa: E731
    noon = lambda exp=0.0, amb=1.0, d=(-0.45, -0.62, -0.64), sun=4.8: light(sun, (1.0, 0.94, 0.84), d, amb, exp, (0.60, 0.66, 0.64), (0.15, 0.31, 0.55), (0.52, 0.55, 0.50))    # noqa: E731
    night = lambda exp=0.7, amb=1.6, d=(0.25, 0.80, -0.42), sun=1.5: light(sun, (0.62, 0.78, 1.0), d, amb, exp, (0.050, 0.085, 0.120), (0.012, 0.022, 0.045), (0.040, 0.066, 0.092))    # noqa: E731

    def pinch(h, p, Fd, n, gap=0.0030, sh=(0.26, -0.42, -0.10), hint=None, k=1.0, LL=0.30):
        """My hand holds something thin between finger and thumb at p."""
        q = h.h
        Z.pinch(q, p, Fd, n, gap)
        key = (q.name if hasattr(q, "name") else id(q), round(gap, 4))
        R = G(V3((0, 0, 0)), V3(Fd), V3(n))
        X = G(V3(p) - R.to_3x3() @ Z._PIN[key][3], V3(Fd), V3(n))
        h.place(X, L(*sh), hint or tuple(Dv(0.6 * h.s, -0.7, 0.2)), LL)
        return X
    hero, wide = V3((0, 0, 1)), 1.0
    if w in ("lock", "love", "yard", "juan", "his", "mine", "asleep", "phone", "video", "nothing", "run", "other", "door", "hungry", "second", "morning", "eye"):
        bn = need("barn")
        bn.pad.rotation_euler = (0, 0, 0)
    if w in ("lock", "line", "moon", "yard", "juan", "sheep", "run", "other", "door", "hungry"):
        yd = need("yard")
        yd.set(True, 1.9 * t, t, 0.0, collar=w == "sheep")

    # ------------------------------------------------------------ six shapes against the sun; two doors
    if w == "lock":
        eve(0.0, 0.9, (-0.10, 0.985, -0.135), 5.0)
        k = path(t, (0.0, 0.0), (0.42, 0.03), (T("lock") + 0.12, 1.0))
        a = 104 * (1 - k)
        bn.set(True, (a, a * 0.97), out=ease(t, T("lock") + 0.42, T("lock") + 0.66))
        need("sun").set(cam, (0.10, -0.985, 0.175), 0.105, 0.55)
        for i, s in ((0, -1), (1, 1)):                          # two of them bring the doors
            r = math.radians(a)
            hx, d = s * M.DW, 0.92
            e = V3((hx - s * d * C(r), -d * S(r), 0)) + V3((s * S(r), -C(r), 0)) * 0.42
            q = need(f"b{i}")
            q.pose(at(e.x, e.y, PI - s * r * 0.9), dict(nod=0.05), True, **M.BT.stride(1.6 * k + 0.2 * i, q.g.k, 0.62, 0.0))
        for i, (x, y) in zip((2, 3, 4, 5), ((-0.80, -2.35), (0.30, -2.10), (0.98, -2.55), (-0.24, -2.75))):
            q = need(f"b{i}")
            q.pose(at(x, y, PI + 0.06 * S(i * 2)), dict(nod=0.06), True, lean=0.01 * S(1.3 * t + i))
        F(0, (0.4, 4.6, 2.5), (0, 0.6, 1.2), 1.2, 10, (1.0, 0.55, 0.32))
        hero, wide = V3((0, -1.9, 1.4)), 3.0
    # ------------------------------------------------------------ what they leave for me
    elif w == "love":
        eve(0.35, 1.0, (-0.25, 0.95, -0.15), 5.2)
        bn.set(True, (0, 0), 1.0, 0.0)
        need("treats").set(True)
        dg = need("dog")
        dg.pose(0.46, 1.00, 196, gait="stand", sit=1.0, eyes=0.0, s=0.72, look=(path(t, (t0 + 1.0, 0.0), (t0 + 1.5, 24.0), (t0 + 2.5, 24.0), (t0 + 2.9, -4.0)), 14), t=t)
        go = u * 0.62                                            # they walk away: the light under the door goes on and off
        need("shades").set([(-0.75 + 0.05 * S(9 * u), -0.55 - go, 2.0), (0.10, -0.70 - go * 1.1, 1.95), (0.72 + 0.05 * S(8 * u + 1), -0.50 - go * 0.9, 1.9)])
        j = 1 + 0.05 * S(t * 11) + 0.04 * S(t * 17.3)
        F(0, (0.26, 1.42, 0.42), (-0.45, 1.62, 0.36), 0.10, 1.5 * j, GOLD), F(1, (1.1, 3.4, 1.7), (-0.2, 1.4, 0.4), 0.7, 34, AMBER), F(2, (-1.6, 3.0, 2.2), (0.0, 0.6, 0.9), 1.0, 26, (1.0, 0.58, 0.34))
        hero, wide = V3((-0.34, 1.60, 0.42)), 1.6
    # ------------------------------------------------------------ seven in a row, in front of the house
    elif w == "line":
        noon(-0.05, 1.35, (-0.45, -0.62, -0.64), 3.4)
        yd.tree.location.z = -90                                # its shade would speckle their faces
        for i in range(6):
            q, x = need(f"b{i}"), 9.35 - 0.74 * i
            s = max(0.0, 1 - abs(cam.x - x) / 0.62)              # each has his moment
            q.pose(at(x, HY + 3.40 + 0.05 * S(i * 2.4), PI + 0.04 * S(i * 3)), dict(yaw=(0.10 * S(i * 1.7) + (0.42 if i in (3, 5) else 0) * (1 - s)), nod=(0.02, 0.04, -0.02, 0.05, 0.02, 0.0)[i] - 0.05 * s, smile=0.15 + 0.35 * s, lids=0.9 * blink(i * 0.8), gaze=(0, 0)), True,
                   lean=0.008 * S(1.2 * t + i), twist=0.04 * S(i), hands=(None, None))
        q = need("me")
        q.straw.hide_render = True
        q.pose(at(4.86, HY + 3.42, PI - 0.03), dict(yaw=path(t, (T("six") + 1.9, 0.45), (T("six") + 2.5, 0.0)), nod=-0.02, smile=0.30, lids=0.92 * blink(0.6)), lean=0.008 * S(1.2 * t))
        need("dog").pose(4.22, HY + 3.55, 187, gait="stand", sit=1.0, eyes=0.0, s=0.72, look=(path(t, (T("six") + 2.6, 34.0), (T("six") + 3.0, 0.0)), 10), t=t)
        F(0, (cam.x - 0.9, cam.y + 0.5, 1.7), (cam.x, HY + 3.4, 1.4), 1.2, 34, WARM)
        hero, wide = V3((cam.x, HY + 3.45, 1.45)), 1.8
    # ------------------------------------------------------------ the moon behind the wind pump
    elif w == "moon":
        light(1.1, (0.66, 0.74, 1.0), (0.42, 0.86, -0.26), 1.9, 0.62, (0.200, 0.120, 0.130), (0.020, 0.030, 0.070), (0.110, 0.080, 0.100))
        need("moon").set(cam, (-0.462, -0.84, 0.235 + 0.050 * k1), 0.125, 0.20)
        need("stars").location = cam
        m["wingk"].inputs["Emission Strength"].default_value = 1.4
        hero, wide = V3((-6.9, -15.8, 5.0)), 2.2
    # ------------------------------------------------------------ the old page
    elif w == "page":
        night(0.55, 0.6, sun=0.0)
        need("book").set(True)
        j = 1 + 0.05 * S(t * 9) + 0.04 * S(t * 14.7)
        F(0, (PX - 0.42, -0.36, 0.55), (PX + 0.06, 0.0, 0.0), 0.12, 3.4 * j, (1.0, 0.72, 0.42)), F(1, (PX + 0.62, 0.42, 0.5), (PX + 0.2, 0, 0), 0.2, 0.9, BLUE)
        hero, wide = L(0, 0, -1) * 0 + V3((cam.x, 0.02, 0.0)), 2.0
    # ------------------------------------------------------------ godfather
    elif w == "medal":
        noon(0.32, 1.0, (0.55, -0.55, -0.62), 0.0)
        kt = need("kitchen")
        a = T("medal") + 0.02
        kt.set(True, 0.0 if t < a else 0.34 * math.exp(-1.5 * (t - a)) * S(9.5 * (t - a)))
        F(0, (KX - 0.2, 2.6, 2.0), (KX - 1.9, 1.35, 1.5), 0.7, 21, PALE), F(1, (KX - 0.5, 0.2, 1.7), (KX - 1.9, 1.35, 1.45), 0.5, 10, WARM)
        k = ease(t, a - 0.42, a) * (1 - ease(t, a + 0.10, a + 0.55))
        if k > 0.01:
            h = need("hr")
            h.h.set((0.05, 0.96, 1.0, 1.0), 0.72)
            tip = V3((KX - 1.862, 1.372, 1.322)) + V3((0.10, 0.10, -0.13)) * (1 - k)
            Fd = V3((-0.62, -0.32, 0.72)).normalized()
            h.place(G(tip - Fd * 0.176, Fd, V3((-0.70, 0.10, -0.60))), L(0.22, -0.46, -0.12), tuple(Dv(0.7, -0.6, 0.1)))
        hero, wide = V3((KX - 1.89, 1.35, 1.46)), 1.8
    # ------------------------------------------------------------ across the yard: count the ears
    elif w == "yard":
        eve(0.12, 0.85, (-0.45, 0.89, -0.050), 5.6)
        bn.set(True, (172, 172))
        yd.set(True, 0.0, t, bare=True)
        d = V3((-0.453, 0.891, 0))
        for i, who in enumerate(("b0", "b2", "b4", "me", "b5", "b3", "b1")):
            q = need(who)
            X0, Y0 = 0.72 - 0.60 * i, -5.35 + 0.40 * i
            p = V3((X0, Y0, 0)) + d * (-1.75 + 0.92 * u + (0.10 if i % 2 else 0))
            kw = M.BT.stride(0.92 * u + 0.37 * i, q.g.k, 0.98, 0.75)
            if who == "me":
                q.straw.hide_render = True
                q.pose(at(p.x, p.y, PI - 0.47), dict(nod=0.10), **kw)
            else:
                q.wolfish(True)
                q.pose(at(p.x, p.y, PI - 0.47), dict(nod=0.05), True, **kw)
        F(0, (4.0, -11.5, 3.4), (0.0, -3.0, 1.2), 2.0, 60, (1.0, 0.60, 0.36))
        hero, wide = V3((-0.9, -3.4, 1.3)), 2.6
    # ------------------------------------------------------------ don't open
    elif w == "juan":
        eve(0.12, 1.0, (0.16, 0.96, -0.20), 3.2)
        k, z = ease(t, T("s1_e") - 0.05, t1 + 0.25), ease(t, T("s1_e") - 0.30, t1)
        bn.set(True, (58 - 40 * k, 66 - 46 * k))
        q = need("b0")
        jaw = BI.talk(st.says["s1"], t)
        q.pose(at(0.0, -0.46 - 1.15 * z, PI, 0.0), dict(yaw=0.05 * S(0.9 * u), nod=0.10 + 0.05 * S(1.7 * u) * jaw, lids=0.92 * blink(1.2), smile=0.22, jaw=jaw, gaze=(0, -4)), True, lean=0.05, hands=(None, None))
        for i, (x, y) in ((2, (0.66, -1.75)), (1, (-0.70, -2.05))):
            need(f"b{i}").pose(at(x, y, PI), dict(nod=0.05, lids=0.9), True)
        e = q.eye
        m["irisk"].inputs["Emission Strength"].default_value = 0.11 * ease(t, T("hear") + 0.2, T("dont"))
        F(0, tuple(e + V3((0.75, 1.10, 0.10))), tuple(e), 0.5, 13.0, AMBER), F(1, tuple(e + V3((-0.9, 0.9, 0.35))), tuple(e), 0.6, 6.0, BLUE)
        need("sun").set(cam, (-0.42, -0.90, 0.10), 0.075, 0.40)
        hero, wide = e, 1.5
    # ------------------------------------------------------------ his side, my side
    elif w in ("his", "mine"):
        eve(-0.20, 1.0, (-0.06, 0.97, -0.17), 5.0)
        a, b = T("his") + 0.05, T("mine") + 0.45
        o1, o2 = ease(t, a, a + 0.26), path(t, (b, 0.0), (b + 0.42, 1.0))
        bn.set(True, (0, 0), o1, o2)
        bpy.context.view_layer.update()
        if w == "his":
            F(0, (0.4, 0.75, 1.75), (0, 0.0, 1.25), 0.3, 17.0, (1.0, 0.66, 0.42)), F(1, (-0.7, 0.8, 1.0), (0, 0.0, 1.25), 0.4, 5.0, BLUE)
            hero = V3((0, 0.0, 1.24))
        else:
            F(0, (0.7, 1.25, 1.95), (-0.15, 0.0, 1.25), 0.4, 30.0, (1.0, 0.68, 0.44)), F(1, (-0.9, 0.9, 1.0), (-0.15, 0.0, 1.25), 0.4, 9.0, BLUE)
            k, z = ease(t, t0 - 0.10, b - 0.08), ease(t, b + 0.62, b + 1.10)
            p = bn.handle(1) + V3((-0.10, 0.22, -0.16)) * (1 - k) + V3((-0.12, 0.26, -0.22)) * z
            h = need("hr")
            pinch(h, p, (0.42, -0.74, 0.52), (0.60, -0.10, -0.79), 0.034 + 0.03 * (1 - k) + 0.03 * z, (0.24, -0.46, -0.04))
            hero = V3((-0.16, 0.06, 1.24))
        wide = 1.5
    # ------------------------------------------------------------ I fall asleep, I wake up
    elif w == "asleep":
        k = ease(t, T("asleep") + 0.25, T("wake") - 0.10)
        a = path(t, (t0, -0.10), (T("asleep"), 0.75))
        if t < T("wake") - 0.06:
            night(1.25, 1.9, (0.35 * a, 0.80, -0.75 + 0.30 * a), 2.6)
            F(0, (0.8, 4.0, 1.6), (0, 0.6, 3.0), 1.0, 26, BLUE)
        else:
            morn(0.42, 1.0, (0.30, 0.90, -0.35), 6.0)
            F(0, (0.8, 4.0, 1.6), (0, 0.6, 3.0), 1.0, 62, (1.0, 0.62, 0.30))
        bn.set(True, (0, 0), 1.0, 1.0)
        z = max(ease(t, T("asleep") - 0.10, T("asleep") + 0.36) * (1 - ease(t, T("wake") - 0.02, T("wake") + 0.34)), 0.55 * max(0.0, 1 - abs(t - T("d1") - 1.35) / 0.22))
        need("lids").set(M4, z)
        hero, wide = V3((0, 0.3, 3.0)), 2.0
    # ------------------------------------------------------------ they saw it
    elif w == "sheep":
        morn(-0.10, 1.0, (0.52, 0.52, -0.62), 4.4)
        yd.set(True, 1.9 * t, t, 0.0, True, stare=(cam.x, cam.y))
        F(0, (-6.6, -4.6, 1.5), (-9.4, -4.9, 0.7), 0.8, 14, WARM)
        k = ease(t, t0 + 0.55, t0 + 0.95)
        hero, wide = V3((-9.75, -4.8, 0.8)).lerp(V3((-8.0, -4.74, 0.06)), k), 0.9
    # ------------------------------------------------------------ breakfast
    elif w in ("table", "me"):
        morn(0.30, 1.0, (0.10, -0.80, -0.55), 0.0)
        kt = need("kitchen")
        kt.set(True)
        seat = (((0.0, 3.17, 0.0), 0), ((-0.755, 0.86, PI / 2), 1), ((0.755, 0.86, -PI / 2), 2), ((-0.755, 1.64, PI / 2), 3), ((0.755, 1.64, -PI / 2), 4), ((-0.755, 2.40, PI / 2), 5))
        a = T("except")
        g = ease(t, a + 1.00, a + 1.32)                          # and then they all look at me
        for (x, y, r), i in seat:
            q = need(f"b{i}")
            X = at(KX + x, y, r)
            side = 0 if i == 0 else 1 if x < 0 else -1           # to look at me they turn right or left
            to = 0.0 if i == 0 else math.atan2(y + 0.50, abs(x)) * 0.80 * side
            low = (0.26, 0.34, 0.30, 0.38, 0.28, 0.32)[i]
            idle = 0.10 * S(0.7 * t + 2 * i)
            hd = [X @ G(V3((s * (0.17 + 0.02 * (i % 2)), -0.385, 0.808)), V3((-s * (0.30 + 0.12 * (i % 3)), -0.93, -0.06)), V3((0.0, 0.05, -1.0))) for s in (-1, 1)]
            q.pose(X, dict(yaw=(idle * 0.5) * (1 - g) + to * g * 0.86, nod=low * (1 - g) + 0.05 * g, gaze=(0, -8 * (1 - g)), lids=(0.72 + 0.18 * g) * blink(i * 0.9), smile=0.02 + 0.10 * g), True if i in (0, 5) else None, drop=0.262, lean=0.07, hands=tuple(hd),
                   feet=((-0.125, -0.38, 0, 0), (0.130, -0.35, 0, 0)), knees=(0.10, 0.10), hint=(0.80, 0.45, -0.40))
        F(0, (KX + 0.6, 3.92, 1.75), (KX, 1.6, 0.9), 0.9, 62, PALE), F(1, (KX + 0.2, -1.4, 2.3), (KX, 1.4, 1.0), 1.1, 40, WARM), F(2, (KX - 1.3, -0.6, 1.9), (KX, 1.2, 1.0), 0.8, 14, PALE)
        hero = V3((KX, 1.5, 1.2))
        if w == "me":
            F(1, (KX + 0.2, -1.5, 2.3), (KX, 1.4, 1.0), 1.1, 34, WARM)
            k, z = ease(t, t0 + 0.05, a + 0.38), ease(t, a + 0.52, a + 1.05)
            home = V3((KX + 0.036, 0.168, 0.806))
            p = home.lerp(L(0.045, -0.115, -0.33), z) + V3((0.12, -0.12, 0.07)) * (1 - k)
            h = need("hr")
            pinch(h, p, (-0.30, 0.66, -0.69), (-0.34, -0.36, -0.87), 0.030 + 0.03 * (1 - k), (0.25, -0.40, 0.00))
            need("roll").matrix_world = tr(home.lerp(p, 1.0 if k >= 1 else 0.0) - V3((0.026, -0.020, 0.018))) @ rot(-0.5 + 0.6 * z, 4, "Z") @ rot(-0.4 * z, 4, "X")
            kt.mine.hide_render = True
            hero = V3((KX, 0.30, 0.80)).lerp(V3((KX, 1.2, 1.2)), ease(t, a + 0.70, a + 1.10))
        else:
            kt.mine.hide_render = False
        wide = 1.8
    # ------------------------------------------------------------ REC
    elif w == "phone":
        night(0.70, 1.2)
        bn.set(True, (0, 0), 1.0, 1.0)
        need("stand").matrix_world = tr((0.0, 6.34, 0.19)) @ rot(0.03, 4, "Z")
        ph = need("phone")
        a, b = t0 + 1.55, T("filmed") + 0.02
        P1 = tr((0.0, 6.295, 0.392)) @ rot(-0.20, 4, "X")
        P0 = M4 @ tr((0.05, -0.17, -0.42)) @ rot(-PI / 2 + 0.25, 4, "X") @ rot(0.12, 4, "Y")
        k = path(t, (t0 + 0.35, 0.0), (a, 1.0))
        X = P0.lerp(P1, k) if k < 1 else P1
        X = tr((0, 0, 0.05 * S(PI * k))) @ X
        ph.set(X, "film")
        ph.btn.scale = (1.0, 1.0, 1.0) if t < b else (0.62,) * 3
        on = t >= b and (t - b) % 1.0 < 0.55 or t < b - 9
        for o in M.fam(ph.film):
            if o.name.startswith(("ph_dot", "ph_rec")):
                o.hide_render = not on
        m["scrk"].inputs["Emission Strength"].default_value = 0.22
        h = need("hr")
        z, y = ease(t, a + 0.12, a + 0.50), ease(t, b - 0.42, b - 0.02)
        if t < a + 0.55:
            R = X.to_3x3()
            pinch(h, X @ V3((0.029, 0.0, 0.080)) + V3((0.16, -0.10, 0.02)) * z, tuple(R @ V3((-0.86, 0.30, 0.42))), tuple(R @ V3((0.30, -0.90, 0.28))), 0.0095 + 0.03 * z, (0.24, -0.42, 0.0))
        elif t < b + 0.55:
            h.h.set((0.04, 0.95, 1.0, 1.0), 0.72)
            q = ease(t, b + 0.08, b + 0.50)
            Fd = V3((-0.46, 0.84, -0.30)).normalized()
            tip = P1 @ V3((0.0, -0.007, 0.019)) + V3((0.09, -0.13, 0.03)) * (1 - y) + V3((0.14, -0.20, 0.0)) * q
            h.place(G(tip - Fd * 0.176, Fd, V3((-0.10, -0.34, -0.93))), L(0.40, -0.44, -0.10), tuple(Dv(0.9, -0.6, 0.0)), 0.34)
        F(0, (0.02, 6.20, 0.55), (0.04, 5.5, 0.8), 0.06, 0.25, BLUE), F(1, (-0.9, 5.2, 1.9), (0.0, 6.3, 0.45), 0.5, 13, (0.66, 0.84, 1.0)), F(2, (1.3, 5.9, 1.5), (0.1, 6.3, 0.4), 0.4, 5, AMBER)
        hero, wide = P1 @ V3((0, 0, 0.07)), 1.6
    # ------------------------------------------------------------ nine hours
    elif w == "video":
        a, sn, tk = T("e2"), T("snore"), T("steal")
        pose = 0 if t < a + 0.55 else 1 if t < sn - 0.35 else 2
        h_ = path(t, (t0, 0.004), (a + 0.50, 1.2), (a + 1.2, 4.1), (sn - 0.30, 6.3), (sn - 0.29, 6.4), (tk - 0.35, 6.4006), (t1, 6.4015))
        d = (0.42 - 0.12 * h_, 0.80, -0.46 - 0.03 * h_)
        night(1.05, 1.5, d, 2.2)
        bn.set(True, (0, 0), 1.0, 1.0)
        bd = need("bed")
        k = path(t, (tk + 0.12, 0.0), (tk + 0.95, 1.0))
        br = S((t - sn) * 2 * PI / 1.55) if pose == 2 else S(t * 9)
        bd.set(True, 2 if pose == 1 else 0, k, br)
        q = need("me")
        q.straw.hide_render = pose == 0
        X = tr((M.BED[0] - 0.86, M.BED[1], M.BED[2] + 0.145)) @ Matrix(((0, 0, 1, 0), (-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
        hands = (None, None)
        rea = ease(t, tk - 0.42, tk + 0.10)
        if pose == 2 and rea > 0.01:                             # and then this
            g = V3([float(x) for x in bd.now[62]])
            p = V3((0.30, 3.24, 0.52)).lerp(g + V3((0.0, -0.075, 0.075)), rea)
            hands = (G(p, V3((-0.05, 0.72, -0.62)), V3((0.05, -0.62, -0.78))), None)
            X = X @ rot(-0.30 * rea, 4, "Z")
            grab = ease(t, tk + 0.02, tk + 0.14)
            q.g.hands[0].set(tuple(0.25 + 0.75 * grab * x for x in (0.95, 1.0, 1.02, 1.04)), 0.3 + 0.45 * grab)
        q.pose(X, dict(yaw=(0.0, 0.85, -0.55)[pose], nod=(0.0, 0.05, -0.12)[pose], lids=0.0, smile=0.05, jaw=(0.42 + 0.20 * br) if pose == 2 else 0.0), feet=((-0.09, 0, 0, 0.5), (0.09, 0, 0, 0.5)), hands=hands)
        up = ease(t, tk + 0.42, tk + 0.72)
        lk = path(t, (tk + 0.70, 0.0), (tk + 0.95, 1.0))
        need("dog").pose(0.12, 4.02, 90, lie=1.0 - 0.40 * up, gait="stand", eyes=0.0, s=0.72, look=(20 * up - 70 * lk, 34 * up), t=t)
        # feet go by outside
        s_ = [(2.6 - 1.05 * ((t - t0) * 1.9 - 2.2 * j) if t < sn - 0.3 else 9 + j, -0.42 - 0.2 * j, 2.35 - 0.12 * j) for j in range(4)] + [(0.95 - 0.55 * max(0.0, t - sn), -0.50, 2.38)]
        need("shades").set(s_)
        need("osd").set(M4, 27.0, h_ * 3600 + (t - t0), (t % 1.0) < 0.6)
        F(0, (0.6, 6.2, 2.4), (0, 3.4, 0.4), 0.9, 46, (0.70, 0.92, 0.92)), F(1, (-0.8, 2.3, 2.7), (0, 0, 1.4), 0.9, 34, BLUE)
        hero, wide = V3((0.1, 3.5, 0.45)), 5.0
    elif w == "nothing":
        morn(0.28, 1.0, (0.22, 0.90, -0.36), 5.0)
        bn.set(True, (0, 0), 1.0, 1.0)
        q = need("me")
        q.straw.hide_render = False
        k = ease(t, t0 + 0.15, t0 + 0.50) * (1 - ease(t, t0 + 1.05, t0 + 1.40))
        X = at(0.10, 3.30, PI, 0.0)
        hand = X @ G(V3((-0.175, -0.300, 1.225 - 0.34 * (1 - k))), V3((0.10 + 0.2 * S(5 * u), -0.10, 0.99)), V3((0.35 * S(5 * u), 0.94 , 0.10)))
        q.g.hands[0].set((0.10, 0.12, 0.14, 0.18), 0.15)
        q.pose(X, dict(yaw=-0.30 * k, nod=0.10 * k, gaze=(-10 * k, -8 * k), lids=0.95 * blink(-t0 + 1.2), smile=0.10 + 0.45 * ease(t, t0 + 1.05, t0 + 1.35)), hands=(hand if k > 0.01 else None, None))
        need("osd").set(M4, 28.0, 9 * 3600 + 131 + u, (t % 1.0) < 0.6)
        F(0, tuple(q.eye + V3((-0.5, 1.1, 0.35))), tuple(q.eye), 0.5, 15, WARM), F(1, tuple(q.eye + V3((0.9, 0.6, 0.0))), tuple(q.eye), 0.5, 6.0, PALE)
        hero, wide = q.eye, 2.0
    # ------------------------------------------------------------ out
    elif w == "run":
        k = path(t, (T("happy") - 0.10, 0.0), (T("ran") + 0.05, 1.0))
        morn(0.30 - 0.32 * ease(t, T("ran") - 0.1, T("ran") + 0.5), 1.0)
        bn.set(True, (108 * k, 112 * k), 0.0, 1 - ease(t, t0 + 0.10, t0 + 0.34))
        z = ease(t, T("ran") - 0.10, T("ran") + 0.25)
        if z < 1:
            for n_, s in (("hr", 1), ("hl", -1)):
                h = need(n_)
                h.h.set((0.10, 0.08, 0.10, 0.16), 0.25)
                a = math.radians(108 * k)
                h.place(G(L(s * (0.145 + 0.05 * k), -0.225 - 0.20 * z, -0.34 - 0.08 * k + 0.10 * z), Dv(-s * 0.10, 0.93, -0.34), Dv(-s * 0.10, -0.33, -0.94)), L(s * 0.25, -0.44, 0.02), tuple(Dv(0.7 * s, -0.6, 0.1)))
        F(0, (0.3, 1.9, 2.2), (0, 0, 1.4), 0.8, 26 * (1 - k), AMBER)
        hero, wide = V3((1.0, -9.0, 1.4)), 2.0
    # ------------------------------------------------------------ the other side
    elif w == "other":
        morn(-0.06)
        k = path(t, (t0 + 0.35, 0.0), (t1 - 0.55, 1.0))
        bn.set(True, (108 - 106 * k, 112 - 109.5 * k), 0.0, 0.0)
        F(0, (1.6, -3.4, 2.2), (0, 0, 1.5), 0.9, 20, PALE)
        hero, wide = V3((0, -0.1, 1.5)), 1.8
    elif w == "door":
        morn(-0.02)
        bn.set(True, (2, 2.5), 0.0, 0.0)
        F(0, tuple(cam + V3((0.9, -0.3, 0.5))), (-0.1, 0, cam.z), 0.7, 5.5, PALE)
        k, z = ease(t, t0 + 0.25, t0 + 0.80), ease(t, T("g1") - 0.65, T("g1") - 0.15)
        if z < 1:                                                # my hand is too small for it
            h = need("hr")
            h.h.set((0.03, 0.02, 0.03, 0.05), 0.12)
            y = 0.095 * ease(t, t0 + 0.95, t0 + 1.75)
            h.place(G(V3((-0.255 + 0.18 * (1 - k), -0.074 - 0.16 * (1 - k) - 0.26 * z, 1.470 - 0.14 * (1 - k) - y - 0.12 * z * z)), V3((-0.12, 0.00, 0.99)), V3((0.02, 1.0, 0.0))), L(0.20, -0.46, -0.10), tuple(Dv(0.7, -0.5, 0.2)))
        a = T("g1_e") - 0.35                                     # somebody comes round the corner; only the light knows
        if t > a - 0.05:
            q = need("b0")
            q.wolfish(True)
            q.pose(at(-3.10 + 1.42 * ease(t, a, a + 0.95), -0.62, PI / 2), dict(nod=0.0), True, **M.BT.stride(1.42 * ease(t, a, a + 0.95), q.g.k, 0.9, 0.3))
        hero, wide = V3((-0.15, -0.03, cam.z)), 1.6
    # ------------------------------------------------------------ hungry?
    elif w == "hungry":
        morn(-0.22, 1.05, (0.72, 0.42, -0.50), 4.6)
        bn.set(True, (2, 2.5), 0.0, 0.0)
        jaw = BI.talk(st.says["s2"], t)
        a = T("eat")
        g = ease(t, a - 0.40, a + 0.10)
        q = need("b0")
        q.pose(at(-0.98, -1.30, PI / 2 - 0.10), dict(yaw=0.04 * S(1.1 * u), nod=0.06 - 0.03 * g, lids=0.88 * blink(0.3) + 0.08 * g, smile=0.28 + 0.42 * g, jaw=max(jaw, 0.34 * ease(t, a + 0.25, a + 0.60)), tilt=0.10 * g, gaze=(0, 0)), True, lean=0.05 + 0.05 * g)
        q.teeth(ease(t, a - 0.25, a + 0.05))
        for i, (x, y, r) in ((1, (-1.95, -0.62, 0.05)), (2, (-1.80, -2.02, -0.22)), (3, (-2.75, -1.25, 0.0)), (4, (-2.90, -2.62, -0.25)), (5, (-2.95, -0.18, 0.12))):
            b = need(f"b{i}")
            b.pose(at(x, y, PI / 2 + r), dict(yaw=0.05 * S(t + i), nod=0.05, lids=0.9 * blink(i * 0.7), smile=0.25 + 0.45 * g, gaze=(0, 0)), None, lean=0.03)
        m["irisk"].inputs["Emission Strength"].default_value = 0.20 + 0.45 * g
        e = q.eye
        F(0, tuple(e + V3((1.15, -0.75, 0.30))), tuple(e), 0.5, 9.0, WARM), F(1, tuple(e + V3((1.0, 0.8, 0.0))), tuple(e), 0.5, 4.5, PALE), F(2, (0.6, -2.6, 2.0), (-2.4, -1.4, 1.5), 0.8, 26, WARM)
        hero, wide = e, 1.7
    # ------------------------------------------------------------ on my side
    elif w == "second":
        a = T("second") + 0.32
        z = ease(t, T("side") + 0.5, t1)
        light(5.0 - 3.2 * z, (1.0, 0.50, 0.22), (-0.06, 0.97, -0.17), 1.0, 0.05 + 0.30 * z, (0.95, 0.33, 0.09), (0.20, 0.20, 0.34), (0.62, 0.28, 0.14))
        bn.set(True, (0, 0), 1.0, 1.0, 1.0 if t > a else 0.0)
        bn.pad.rotation_euler = (0, 0.0 if t < a + 0.35 else 0.30 * math.exp(-1.6 * (t - a - 0.35)) * S(8.0 * (t - a - 0.35)), 0)
        k, y = ease(t, a - 1.05, a - 0.35), ease(t, a + 0.18, a + 0.60)
        if t < a + 0.65:
            h = need("hr")
            p = V3((0.0, 0.098, 1.372 - 0.012 * (1 - ease(t, a - 0.10, a)))) + V3((-0.12, 0.24, -0.20)) * (1 - k) + V3((-0.10, 0.24, -0.20)) * y
            pinch(h, p, (0.40, -0.66, 0.63), (0.72, 0.10, -0.68), 0.030 + 0.03 * (1 - k) + 0.03 * y, (0.24, -0.44, -0.02))
        q = ease(t, T("side") + 0.2, T("side") + 1.6)
        need("shades").set([(x, -0.62 - 1.2 * (1 - q) - 0.25 * (j % 2), hh) for j, (x, hh) in enumerate(((-2.62, 2.30), (-1.62, 2.10), (-0.55, 2.45), (0.50, 2.55), (1.55, 2.20), (2.55, 2.35)))])
        F(0, (0.8, 1.5 + 1.6 * z, 2.0), (0, 0.0, 1.4), 0.5, 17.0 + 16 * z, (1.0, 0.68, 0.44)), F(1, (-1.0, 1.1 + 1.6 * z, 1.0), (0, 0.0, 1.4), 0.5, 7.0 + 14 * z, BLUE)
        hero, wide = V3((0, 0.06, 1.42)), 1.8
    # ------------------------------------------------------------ morning, he says
    elif w == "morning":
        a = T("open") - 0.42
        night(0.92, 1.5, (0.10, 0.90, -0.36), 2.4)
        bn.set(True, (0, 0), 1.0, 1.0, 1.0)
        need("shades").set([(-0.02 + 0.03 * S(0.8 * t), -0.36, 2.62)])
        k = ease(t, a - 0.45, a + 0.05)
        X = M4 @ tr((0.040, -0.128 - 0.16 * (1 - k), -0.40)) @ rot(-PI / 2 - 0.10, 4, "X") @ rot(-0.06, 4, "Y") @ tr((0, 0, -0.074))
        if k > 0.01:
            ph = need("phone")
            ph.set(X, "3:07" if t > a else None)
            m["scrk"].inputs["Emission Strength"].default_value = 1.0 if t > a else 0.02
            h = need("hr")
            h.h.set((0.20, 0.22, 0.24, 0.28), 0.34)
            R = X.to_3x3()
            h.place(G(X @ V3((0.034, 0.047, -0.062)), R @ V3((-0.30, 0.06, 0.95)), R @ V3((-0.18, -0.98, 0.02))), L(0.24, -0.50, -0.06), tuple(Dv(0.7, -0.6, 0.1)))
            F(2, tuple(X @ V3((0, -0.10, 0.10))), tuple(X @ V3((0.03, 0.0, 0.0))), 0.05, 0.10 if t > a else 0.0, BLUE)
        F(0, (0.9, 2.7, 2.3), (0, 0, 1.4), 0.8, 24, BLUE)
        hero, wide = V3((0, 0, 1.5)).lerp(X @ V3((0, 0, 0.09)), ease(t, a - 0.05, a + 0.35)), 1.4
    # ------------------------------------------------------------ much too high up
    else:
        a = T("tip")
        night(0.95, 1.5, (0.10, 0.90, -0.36), 2.4)
        bn.set(True, (0, 0), 1.0, 1.0, 1.0)
        bl = max(max(0.0, 1 - abs(t - a - 1.62) / 0.13), 1 - ease(t, a + 0.55, a + 0.80))
        k = path(t, (a + 0.9, 0.0), (a + 1.25, 1.0))
        need("eye").set((-0.0645, -0.058, 2.166), (0.10 - 0.12 * k, -0.42 - 0.22 * k), bl)
        need("shades").set([(-0.06, -0.46, 2.72)])
        m["goldk"].inputs["Emission Strength"].default_value = 0.40
        F(0, (0.5, 1.1, 2.0), (0, 0, 1.9), 0.4, 5.0, BLUE), F(1, (-0.4, 0.6, 2.5), (-0.06, 0, 2.15), 0.2, 0.9, PALE)
        hero, wide = V3((-0.06, -0.02, cam.z + 0.3)), 1.4
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide
    bpy.context.view_layer.update()
    d.focus_distance = focus(st, f)


def focus(st, f):
    from mathutils import Vector as V3
    return max(0.12, -(f["cam"].inverted() @ V3(st.hero)).z)


def movers(st):
    import pampa as M
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    g = st.got
    no = lambda q: [o for o in q.objs() if not o.name.startswith(("bo_ear", "bo_muz"))]    # noqa: E731
    d = dict(me=g["me"].objs(), hound=[g["dog"].ob], my=g["hr"].objs() + g["hl"].objs(), phone=mesh(g["phone"].root), **{f"bro{i}": no(g[f"b{i}"]) for i in range(6)}, leaves=[o for h, s in g["barn"].leaf for o in mesh(h)], table=[o for o in mesh(g["kitchen"].root) if o.name.startswith(("kt_top", "kt_leg", "kt_apr", "kt_bench", "kt_bl"))])
    return d, ("bn_", "yd_", "kt_", "tr_", "q_", "be_")


PAIRS = [("bro0", "bro2"), ("bro0", "bro1"), ("bro1", "bro3"), ("bro2", "bro4"), ("bro3", "bro5"), ("bro4", "bro5"), ("bro5", "me"), ("bro4", "me"), ("me", "hound"), ("my", "leaves"), ("my", "table"), ("bro0", "leaves"), ("bro1", "leaves"), ("bro0", "table"), ("bro1", "table"), ("bro2", "table"), ("bro3", "table"), ("bro4", "table"), ("bro5", "table")]
BLACK = []

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
CAPS = [("b3-0.15", "c1-0.15", 1640), ("d2-0.15", "e1-0.15", 1720), ("e2-0.15", "e3-0.15", 1690), ("s3-0.15", "tip-0.15", 420)]


def one(name, at, long, vol, hit=0.0, **k):
    """One sound; `hit` is where in the file its first strike lies, so that `at` is what the eye sees."""
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(name, at, to, vol, **k):
    return (name, at, to, vol, dict(dict(loop=False, fade=0.5, fadein=0.002), **k))


MIX = [
    # two doors close on the sun
    ("pampa_dusk", "0", "a2-0.40", 0.30, LOOP), one("barn_shut", "lock+0.12", 1.9, 0.62, 1.00, fade=0.5), one("bolt_theirs", "lock+0.92", 0.9, 0.44, 0.26),
    # what they leave for me
    ("barn_night", "a2-0.40", "b1-0.15", 0.22, LOOP), tune("milonga", "a2-0.20", "b1+3.6", 0.20, fade=1.4), one("dog_sleep", "a2+0.60", 2.2, 0.08, fade=0.6),
    # six and one
    ("pampa_day", "b1-0.15", "b2-0.20", 0.31, LOOP),
    # the moon behind the pump; the old page
    ("pampa_dusk", "b2-0.20", "friday-0.20", 0.37, dict(fade=0.05, fadein=0.03, start=5.0)), one("page_rip", "friday-0.16", 0.7, 0.0), one("paper_flutter", "friday-0.18", 1.4, 0.16, fade=0.6), ("room_wood", "friday-0.20", "c1-0.15", 0.16, LOOP), ("hound_whine", "wolf-0.10", "wolf+1.5", 0.07, dict(loop=False, fade=0.5, fadein=0.2, lp=900)),
    # the medal
    tune("milonga", "b3-0.20", "b3_e+0.40", 0.15, start=7.36, fade=0.8), one("medal_ting", "medal-0.02", 1.7, 0.34, 0.02),
    # they walk me across the yard
    ("pampa_dusk", "c1-0.15", "c2-0.10", 0.33, LOOP), ("row_walk", "c1-0.15", "s1-0.30", 0.36, dict(fade=0.05, fadein=0.05)),
    # his side, my side
    one("barn_shut", "s1_e+0.36", 1.6, 0.44, 1.00, fade=0.4, start=0.0), ("barn_night", "c2-0.05", "sheep+0.0", 0.26, LOOP), one("bolt_theirs", "his+0.05", 0.95, 0.62, 0.02), one("bolt_mine", "mine+0.43", 1.15, 0.60, 0.02), one("wool_coat", "mine-0.10", 1.0, 0.12),
    # asleep, awake
    one("breath_in", "asleep-0.05", 0.7, 0.10, fadein=0.2), ("dawn", "wake-0.02", "sheep+0.02", 0.24, dict(fade=0.05, fadein=0.1)),
    # one sheep fewer
    ("pampa_day", "sheep+0.0", "d2-0.15", 0.32, dict(fade=0.05, fadein=0.03, start=3.0)), one("neck_bell", "sheep+0.10", 2.0, 0.40, 0.02, fade=0.6),
    # breakfast
    ("kitchen_clock", "d2-0.15", "e1-0.15", 0.30, LOOP), one("cup_down", "word+0.30", 0.9, 0.20), one("crust_bite", "except+0.35", 1.3, 0.40),
    # filmed
    ("barn_night", "e1-0.15", "e2-0.15", 0.28, dict(fade=0.05, fadein=0.03, start=4.0)), one("straw_pick", "see+0.05", 0.9, 0.30), one("rec_beep", "filmed+0.02", 0.65, 0.42, 0.02),
    # nine hours
    ("barn_night", "e2-0.15", "e3-0.15", 0.19, dict(fade=0.05, fadein=0.03, lp=2600, start=6.0)), ("old_sleep", "snore-0.55", "steal-0.05", 0.34, dict(loop=False, fade=0.4, fadein=0.05, lp=3200)), one("sheet_throw", "steal+0.18", 1.1, 0.42), one("dog_home", "steal+0.95", 1.2, 0.0),
    one("hound_whine", "steal+0.95", 1.4, 0.13, fade=0.5), ("barn_night", "e3-0.15", "f1-0.15", 0.19, dict(fade=0.05, fadein=0.03, lp=2600)),
    # out to tell them
    one("bolt_mine", "f1-0.05", 0.9, 0.40, 0.10, fade=0.3), one("barn_open", "ran-0.14", 1.9, 0.50, 0.02), ("grass_run", "ran+0.10", "f2-0.18", 0.34, dict(loop=False, fade=0.2, fadein=0.05)), ("pampa_day", "ran-0.10", "s2-0.10", 0.24, dict(fade=0.05, fadein=0.3)),
    # the other side of the door
    one("door_creep", "other-0.50", 2.6, 0.42, 0.02, fade=0.3), one("groove_hand", "door+0.40", 1.5, 0.44, 0.02), one("wood_bolt", "door+1.60", 0.6, 0.0),
    # you're up early
    one("corner_boots", "s2-1.16", 1.6, 0.46, 0.02), ("pampa_day", "s2-0.10", "h1-0.15", 0.13, dict(fade=0.05, fadein=0.03, start=6.0)), ("sheep_none", "eat", "eat+1", 0.0, ONE),
    # on my side
    ("barn_night", "h1-0.15", "s3-0.20", 0.24, LOOP), one("chain_tug", "second-0.45", 0.75, 0.34, 0.0, fade=0.25), one("lock_snap", "second+0.32", 0.6, 0.62, 0.0), ("row_walk", "side+0.55", "h1_e+0.25", 0.15, dict(loop=False, fade=0.4, fadein=0.3, lp=1100)),
    # it's morning, he says
    ("barn_night", "s3-0.20", "tip-0.15", 0.17, dict(fade=0.05, fadein=0.03, start=8.0)), one("phone_open", "open-0.38", 0.9, 0.18, fade=0.4),
    # much too high up
    ("barn_night", "tip-0.15", "end", 0.12, dict(fade=0.05, fadein=0.03, start=2.0)), one("gap_breath", "tip+0.02", 2.55, 0.56, 0.05, fade=0.25),
]
MIX = [q for q in MIX if q[3] > 0]
SOUND = dict(drone=[("0", 0.10), ("lock+0.12", 0.36), ("a2", 0.08), ("b1-0.15", 0.05), ("b2", 0.16), ("friday", 0.30), ("wolf", 0.38), ("b3-0.15", 0.05), ("c1", 0.18), ("s1", 0.26), ("dont", 0.42), ("c2", 0.24), ("mine", 0.34), ("d1", 0.20), ("wake", 0.06), ("sheep", 0.26),
                    ("d2-0.15", 0.12), ("hungry", 0.30), ("e1", 0.18), ("e2-0.15", 0.04), ("e3", 0.06), ("f1-0.15", 0.02), ("other-0.10", 0.12), ("other+1.2", 0.40), ("door_e", 0.36), ("never", 0.48), ("s2-0.1", 0.32), ("eat", 0.44), ("h1-0.15", 0.22), ("second", 0.32), ("side", 0.40),
                    ("s3-0.2", 0.38), ("open", 0.42), ("tip-0.15", 0.52), ("tip+1.7", 0.40)],
             booms=[("lock+0.10", 0.26), ("wolf-0.02", 0.24), ("sheep+0.02", 0.20), ("other+1.25", 0.32), ("never-0.05", 0.34), ("eat+0.10", 0.28), ("open+0.10", 0.20), ("tip+0.62", 0.38)], heart=[("door+0.2", "g1_e"), ("s3+0.4", "tip+0.5")], sting=[])
EP = dict(
    slug="barn", look="pampa", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=[],
    spoken={},
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="Every Friday night, my brothers lock me in the barn.", pre=0.40, post=0.40, marks={"night": "night", "lock": "lock"}),
        dict(id="a2", text="It's okay. ... They do it because they love me.", post=0.70, marks={"love": "love"}),
        dict(id="b1", text="I'm the seventh son. Six older brothers, no sisters.", post=0.45, marks={"six": "Six"}),
        dict(id="b2", text="And out here, everyone knows what happens to the seventh son. ... On Friday nights, he turns into a wolf.", post=0.60, marks={"everyone": "everyone", "friday": "On", "wolf": "wolf"}),
        dict(id="b3", text="That's why the president is my godfather. ... I'm serious. We have the medal.", post=0.65, marks={"president": "president", "serious": "I'm", "medal": "medal"}),
        dict(id="c1", text="So every Friday, at sunset, they walk me across the yard.", post=0.45, marks={"sunset": "sunset"}),
        dict(id="s1", voice="juan", text="Whatever you hear tonight ... don't open this door.", post=0.50, marks={"hear": "hear", "dont": "don't"}),
        dict(id="c2", text="He locks his side. ... And he makes me lock mine.", post=0.75, marks={"his": "his", "mine": "And"}),
        dict(id="d1", text="I never remember anything. I fall asleep, I wake up, and one of our sheep is gone.", post=0.50, marks={"asleep": "asleep", "wake": "wake", "sheep": "sheep"}),
        dict(id="d2", text="At breakfast, nobody says a word. ... Nobody's even hungry. ... Except me.", post=0.75, marks={"word": "word", "hungry": "Nobody's", "except": "Except"}),
        dict(id="e1", text="Last Friday, I wanted to see it. ... So I filmed myself. All night.", post=0.55, marks={"see": "see", "filmed": "So", "all": "All"}),
        dict(id="e2", text="Nine hours. ... I snore. ... I steal the dog's blanket.", post=0.55, marks={"snore": "snore", "steal": "steal"}),
        dict(id="e3", text="I don't turn into anything.", post=0.70, marks={"turn": "turn"}),
        dict(id="f1", text="I was so happy, I ran out to tell them.", post=0.55, marks={"happy": "happy", "ran": "ran"}),
        dict(id="f2", text="And then I saw the other side of the door.", post=0.35, marks={"other": "other"}),
        dict(id="door", hold=2.2),
        dict(id="g1", text="They were never keeping me in.", post=0.70, marks={"never": "never"}),
        dict(id="s2", voice="juan", text="You're up early, little brother. ... Hungry?", post=1.00, marks={"eat": "Hungry"}),
        dict(id="h1", text="It's Friday again. ... I put a second lock on the door. ... On my side.", post=0.90, marks={"again": "again", "second": "second", "side": "On"}),
        dict(id="s3", voice="juan2", text="It's morning, little brother. ... You can open up now.", post=0.45, marks={"open": "You"}),
        dict(id="tip", hold=2.6),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
