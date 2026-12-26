"""Nightmare Minutes EP73, decision: There Are Two New Trees on the Road Home (after the Moongazer of Guyana, Trinidad and St Lucia, who stands astride the road at full moon). No gore.
The rule is said early: don't give him anything better to look at. Clues for the second question: every shadow points away from the real moon, and only the real one lies in the water of the ditch."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

HX, HY, HF = -19.0, 92.0, 2.05                                  # the house: the window, the floor
YS = -30.0                                                      # where the engine dies
TX, TY = 0.0, 0.4                                               # the taxi right between his feet
EYE2 = (2.05, 9.6, 4.15)                                       # where his eye is when there are two moons
MOON2 = (-0.215, 1.0, 0.262)                                    # and the way to the real one
CAR3 = (-1.05, 1.6, 0.10)                                       # the taxi when we push to the left: x, y, turn


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -150 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


SHOTS = (("0", "b1-0.15", "hook"), ("b1-0.15", "stands-0.40", "far"), ("stands-0.40", "thatsall-0.12", "up"), ("thatsall-0.12", "b2-0.15", "toe"), ("b2-0.15", "dont-0.15", "aunt"), ("dont-0.15", "b3-0.12", "hat"), ("b3-0.12", "c0-0.20", "moons"),
         ("c0-0.20", "lights-0.22", "dies"), ("lights-0.22", "w1-0.10", "ask1"), ("w1-0.10", "socould-0.10", "heel"), ("socould-0.10", "rw1", "face"), ("rw1", "d1-0.15", "ask1b"), ("d1-0.15", "pushed-0.25", "off"), ("pushed-0.25", "d2-0.15", "push"),
         ("d2-0.15", "e1-0.15", "steps"), ("e1-0.15", "cloud-0.15", "between"), ("cloud-0.15", "lost-0.30", "cloud"), ("lost-0.30", "looking-0.20", "lost"), ("looking-0.20", "down-0.15", "bend"), ("down-0.15", "e3-0.20", "down"),
         ("e3-0.20", "w2-0.10", "ask2"), ("w2-0.10", "blinked-0.12", "right"), ("blinked-0.12", "rw2", "blink"), ("rw2", "f1-0.15", "ask2b"), ("f1-0.15", "f2-0.15", "shade"), ("f2-0.15", "never-0.25", "left"), ("never-0.25", "found-0.35", "never"),
         ("found-0.35", "g1-0.12", "found"), ("g1-0.12", "turned-0.15", "home"), ("turned-0.15", "h1-0.15", "lamp"), ("h1-0.15", "h2-0.15", "dark"), ("h2-0.15", "end", "window"))
INSIDE = ("aunt", "moons", "face")
ROOM = ("hat", "lamp", "window")
LAND = [q[2] for q in SHOTS if q[2] not in ROOM]


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T("end")


# ---------------------------------------------------------------- the cameras
def _camera():
    import dstage
    T = dstage.Clock(dict(slug="gazer"))
    A1 = ((0.30, YS + 1.15, 1.72), (0.0, 0.0, 3.2), 40)
    A2 = ((0.10, -6.9, 2.05), (0.02, 2.0, 2.02), 25)
    A = {
        "hook": (("0", (0.10, 14.8, 1.15), (0, 0, -0.85), 42), ("they-0.35", (0.10, 14.6, 1.15), (0, 0, -0.75), 41), ("knees+0.05", (0.10, 14.6, 1.25), (0, 0, 5.6), 38), ("1", (0.10, 14.4, 1.30), (0, 0, 6.0), 37)),
        "far": (("0", (0.9, -66, 2.3), (0, 0, 10.0), 36), ("1", (0.9, -61, 2.3), (0, 0, 10.4), 38)),
        "up": (("0", (0.25, -5.4, 0.9), (0, 0.6, 12.0), 20), ("1", (0.15, -4.6, 0.9), (0, 0.9, 13.6), 21)),
        "toe": (("0", (-1.20, 5.15, 1.02), (-2.42, 3.50, 0.72), 30), ("1", (-1.32, 4.98, 1.02), (-2.44, 3.46, 0.76), 34)),
        "aunt": (("0", (-0.36, -53.45 + 0.42, 1.27), (0.34, -53.45 - 0.10, 1.17), 27), ("1", (-0.33, -45.6 + 0.42, 1.27), (0.34, -45.6 - 0.10, 1.17), 28)),
        "hat": (("0", (HX + 0.30, HY - 1.22, HF + 1.42), (HX + 0.07, HY - 0.13, HF + 1.12), 35), ("1", (HX + 0.24, HY - 1.12, HF + 1.36), (HX + 0.05, HY - 0.13, HF + 1.09), 37)),
        "moons": (("0", (-0.14, -42.6 + 0.34, 1.24), (0.345, -42.6 - 0.06, 1.205), 36), ("1", (-0.02, -36.2 + 0.34, 1.23), (0.350, -36.2 - 0.06, 1.215), 44)),
        "dies": (("0", (3.2, -40.5, 1.55), (0.2, -33.0, 2.5), 25), ("ours", (3.2, -40.0, 1.55), (0.1, -30.0, 3.4), 25), ("1", (3.0, -39.2, 1.55), (0.0, -29.0, 4.0), 25)),
        "ask1": (("0", (0.30, YS + 1.15, 1.72), (0.0, 0.0, 2.0), 37), ("c1", *A1), ("1", *A1)),
        "ask1b": (("0", *A1), ("1", *A1)),
        "heel": (("0", (0.6, -10.8, 1.5), (-2.1, -0.6, 1.9), 25), ("1", (0.4, -10.0, 1.5), (-2.2, -0.4, 2.0), 26)),
        "face": (("0", (-0.26, YS + 0.02, 1.21), (-0.10, YS + 3, 1.55), 20), ("got1+0.4", (-0.24, YS + 0.05, 1.21), (-0.06, YS + 3, 1.48), 21), ("1", (-0.20, YS + 0.12, 1.21), (0.0, YS + 3, 1.44), 23)),
        "off": (("0", (1.35, YS + 8.0, 0.95), (0.1, YS + 1.6, 1.0), 33), ("1", (1.30, YS + 7.8, 0.95), (0.1, YS + 1.6, 1.0), 34)),
        "push": (("0", (-3.3, YS - 3.6, 1.35), (0.0, YS - 1.9, 0.90), 28), ("1", (-3.2, YS - 2.7, 1.35), (0.0, YS - 1.1, 0.92), 28)),
        "steps": (("0", (0.6, -13.6, 5.6), (0.0, -2.6, 0.6), 26), ("1", (0.5, -11.8, 6.3), (0.0, 0.6, 0.3), 26)),
        "between": (("0", (0.55, -6.9, 1.65), (0.05, 1.0, 1.35), 23), ("1", (0.50, -6.5, 1.70), (0.05, 1.4, 1.70), 23)),
        "cloud": (("0", (0.2, -4.4, 1.1), (0.2, 0.9, 13.0), 24), ("1", (0.2, -4.2, 1.1), (0.2, 0.9, 13.4), 25)),
        "lost": (("0", (2.6, 12.0, 19.3), (0.0, 0.6, 19.6), 38), ("1", (2.1, 11.0, 19.2), (0.0, 0.6, 19.6), 39)),
        "bend": (("0", (12.0, -15.5, 1.9), (0.8, 1.0, 9.6), 23), ("1", (11.4, -14.8, 1.9), (1.0, 2.4, 7.0), 23)),
        "down": (("0", (-2.6, -6.7, 1.30), (1.25, -1.4, 1.45), 24), ("1", (-2.5, -6.4, 1.25), (1.30, -1.4, 1.40), 25)),
        "ask2": (("0", (0.10, -6.6, 1.95), (0.02, 2.0, 1.95), 25), ("c2", *A2), ("1", *A2)),
        "ask2b": (("0", *A2), ("1", *A2)),
        "right": (("0", (0.30, -6.3, 2.0), (0.35, 2.0, 2.1), 25), ("1", (0.75, -4.8, 2.0), (0.95, 4.0, 2.5), 27)),
        "blink": (("0", (2.35, 3.0, 2.6), (EYE2[0], EYE2[1], EYE2[2] - 0.25), 34), ("got2+0.7", (2.45, 3.5, 2.8), (EYE2[0], EYE2[1], EYE2[2] - 0.15), 36), ("1", (2.75, 5.8, 3.4), (EYE2[0], EYE2[1], EYE2[2] - 0.05), 38)),
        "shade": (("0", (-1.7, -8.6, 4.7), (0.35, -3.7, 0.2), 25), ("away-0.25", (-1.6, -8.5, 4.6), (0.45, -4.0, 0.2), 25), ("real+0.10", (0.10, -6.4, 2.5), (-1.45, 6.0, 3.2), 24), ("1", (0.12, -6.2, 2.4), (-1.45, 6.0, 3.3), 24)),
        "left": (("0", (0.55, -5.9, 2.05), (0.20, 3.0, 1.75), 24), ("1", (0.35, -5.2, 2.05), (-0.10, 4.0, 1.75), 24)),
        "never": (("0", (-3.75, 3.95, 1.25), (0.4, 4.65, 1.62), 30), ("1", (-3.70, 5.55, 1.25), (0.4, 6.15, 1.66), 31)),
        "found": (("0", (-0.7, -20.0, 1.7), (0.0, 0.0, 5.2), 22), ("found+1.0", (-0.7, -20.4, 1.7), (0.0, 0.0, 8.3), 23), ("1", (-0.7, -20.8, 1.7), (0.0, 0.0, 9.6), 24)),
        "home": (("0", (HX + 6.0, HY + 12.0, 1.75), (HX - 0.9, HY, 2.7), 27), ("1", (HX + 5.4, HY + 11.0, 1.75), (HX - 0.9, HY, 2.8), 28)),
        "lamp": (("0", (HX + 0.12, HY - 1.42, HF + 1.40), (HX - 0.12, HY - 0.13, HF + 1.09), 32), ("1", (HX + 0.06, HY - 1.30, HF + 1.36), (HX - 0.13, HY - 0.13, HF + 1.09), 33)),
        "dark": (("0", (HX + 2.6, HY + 22.0, 1.9), (HX - 0.4, HY, 5.4), 34), ("1", (HX + 1.6, HY + 13.0, 2.1), (HX - 0.2, HY, 4.2), 36)),
        "window": (("0", (HX + 0.06, HY - 2.75, HF + 1.42), (HX, HY, HF + 1.36), 32), ("tip", (HX + 0.02, HY - 2.35, HF + 1.42), (HX, HY, HF + 1.44), 34), ("1", (HX + 0.02, HY - 2.10, HF + 1.42), (HX, HY, HF + 1.48), 36)),
    }
    roll = {"blink": {"1": 3.0}}
    K = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        for i, (k, p, q, ln) in enumerate(A[w]):
            if k in ("0", "1"):
                x = t0 if k == "0" else t1 - 0.001
            elif k.startswith("0+"):
                x = t0 + float(k[2:])
            elif k.startswith("1-"):
                x = t1 - float(k[2:])
            else:
                x = T(k)
            K.append((f"{x:.4f}", *look(p, q, ln, *(("cut",) if i == 0 and t0 > 0 else ()), roll=roll.get(w, {}).get(k, 0.0))))
    return K


# ---------------------------------------------------------------- the set
def build(st):
    import bpy
    import birch as BI
    import nstage
    import seawall as M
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
    nt = sc.world.node_tree                                     # the sky as I see it (in the water too), and the light it gives
    lp, mx, mr = (nt.nodes.new("ShaderNode" + q) for q in ("LightPath", "Math", "MapRange"))
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    nt.links.new(mx.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}
    st.make = dict(land=lambda: M.Coast(m, random.Random(4)), him=lambda: M.Gazer(m), taxi=lambda: M.Taxi(m, sc), aunt=lambda: M.Aunt(m), me=lambda: M.nephew(m), home=lambda: M.Home(m, sc), arm=lambda: M.auntarm(m, "au", 1), my=lambda: M.myarm(m, "my_", 1),
                   frog=lambda: M.Frog(m), cloud=lambda: M.Clouds(), mist=lambda: M.E.Puffs("sw_mist", 14, True), glint=lambda: [M.lathe("sw_gl", [(0.0, 0.0), (0.045, 0.0), (0.047, 0.002)], m["glint"], None, (0, 0, 0), 24, False) for _ in range(2)])
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for a in st.area:
        a.visible_glossy = False
    st.says = {k: BI.words(EP["slug"], v) for k, v in dict(dee=("b3",)).items()}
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


GOLD, PALE, ICE = (1.0, 0.80, 0.52), (1.0, 0.92, 0.80), (0.60, 0.78, 1.0)
FLAT = ((0.05, 0.03, 0.04, 0.09), 0.10)


def animate(st, f):
    import bpy
    import birch as BI
    import boto as BT
    import seawall as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u, z01 = t - t0, (t - t0) / (t1 - t0)
    cam = f["cam"].translation.copy()
    cam3 = f["cam"].to_3x3()
    L = lambda x, y, z: f["cam"] @ V3((x, y, z))    # noqa: E731
    Dv = lambda x, y, z: cam3 @ V3((x, y, z))    # noqa: E731
    at = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.9) - 2.1) / 0.10)    # noqa: E731  1 = shut
    off = dict(land=lambda q: q.set(False), him=lambda q: q.hide(), taxi=lambda q: q.set(), aunt=lambda q: (q.hide(), q.moons(0)), me=lambda q: q.hide(), home=lambda q: q.set(), arm=lambda q: q.hide(), my=lambda q: q.place(), frog=lambda q: q.set(), cloud=lambda q: q.set(),
               mist=lambda q: q.hide(), glint=lambda q: [setattr(o, "hide_render", True) for o in q])
    for k, q in st.got.items():
        off[k](q)

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            off[k](st.got[k])
            calm()
        return st.got[k]
    for a in st.area:
        a.data.energy = 0
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731

    def night(k=1.0, d=(0.10, -0.78, -0.58), amb=1.6, exp=0.55, e=2.4):
        """k: how much of the moon there is."""
        g = 0.42 + 0.58 * k
        st.sky(tuple(q * g for q in (0.066, 0.100, 0.160)), tuple(q * g for q in (0.014, 0.024, 0.056)), 1.0), BI.mist(tuple(q * g for q in (0.050, 0.078, 0.125)))
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e * k, (0.66, 0.80, 1.0), 0.012
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, st.sc.view_settings.exposure = amb * (0.62 + 0.38 * k), exp

    hero, wide = V3((0, 0, 1.2)), 1.0
    says = BI.talk(st.says["dee"], t)
    HE = at(0, 0, PI)                                           # he stands across the road and looks the way we are going
    him = need("him") if w in LAND + ["window"] else None
    m = st.m
    m["moonk"].default_value, m["eyek"].default_value = 1.30, 1.25
    if him:
        him.dim.default_value, him.veil.default_value = 1.0, 0.0

    def car(y, x=TX, a=0.0):
        return at(x, y, a)

    def aunt(P, face=None, s=None, hands=(None, None), lean=0.0, **kw):
        q = need("aunt")
        for h in q.g.hands:
            h.set(*FLAT)
        kv = dict(lean=lean, hands=hands, **kw)
        if s is not None:
            z = BT.stride(s, 1.0, 0.90)
            kv.update(drop=z["drop"] + 0.03, feet=z["feet"])
        q.pose(P, dict(dict(lids=0.92 - 0.9 * blink(0.4), smile=0.18), **(face or {})), **kv)
        return q

    def me(P, face=None, step=None, hands=(None, None), lean=0.0, **kw):
        q = need("me")
        e = P.to_euler()
        for h in q.g.hands:
            h.set(*FLAT)
        q.stand(P.translation.x, P.translation.y, e.z, z=P.translation.z, hands=hands, lean=lean, step=step, face=dict(dict(lids=0.95 - 0.9 * blink(1.7), smile=0.1), **(face or {})), **kw)
        return q

    def pushing(K, s, fa=None, fm=None, heave=0.0):
        """Both of us behind the taxi (matrix K), s metres pushed."""
        n = 0.03 * S(2 * PI * s / 0.90)
        P = K @ at(0.46, -2.98 + n, PI)
        hs = [K @ G(V3((0.46 + q * 0.20, -2.425, 0.845)), V3((q * 0.06, 0.62, 0.78)), V3((0, 0.78, -0.62))) for q in (1, -1)]
        a = aunt(P, fa, s, hs, 0.34 + 0.03 * S(2 * PI * s / 0.90) + heave)
        P = K @ at(-0.48, -2.74 + n, PI)
        hs = [K @ G(V3((-0.48 + q * 0.17, -2.440, 0.780)), V3((q * 0.06, 0.55, 0.83)), V3((0, 0.83, -0.55))) for q in (1, -1)]
        b = me(P, fm, s, hs, 0.20)
        return a, b

    def bend(k, at_=EYE2, tw=-0.62, face=0.0, lids=1.0, gaze=(0, 0), glow=0.26, sq=2.0, lean=1.86, at2=(0.2, -2.2, 1.2), hk=None):
        """How he comes down to look for it. at_: where the eye goes."""
        e = V3(at_)
        look_ = V3(at2) - e                        # the eye looks at us
        R = look_.to_track_quat("-Y", "Z").to_matrix() @ rot(PI + face, 3, "Y")    # upside down
        hd = tr(e - R @ V3((0, -1.0, 0))) @ R.to_4x4()
        z0_ = him.HIPZ + 5.75 - 9.6                             # at k 0 exactly where they hang anyway
        wr = [V3((him.SHX + 0.35, 0.163, z0_)).lerp(V3((5.6, 5.4, 1.0)), k), V3((-him.SHX - 0.35, 0.163, z0_)).lerp(V3((-3.4, 2.6, 6.0)), k)]
        hs = [G(wr[0], V3((0.05, 0.12, -1.0)).lerp(V3((0.25, 0.80, -0.12)), k), V3((-1.0, -0.1, 0.0)).lerp(V3((0.1, 0.0, -1.0)), k)), G(wr[1], V3((-0.05, 0.12, -1.0)).lerp(V3((0.3, 0.35, -0.9)), k), V3((1.0, -0.1, 0.0)).lerp(V3((0.9, -0.1, 0.3)), k))]
        him.pose(HE, hands=hs if k > 0.02 else (None, None), lean=-0.05 + (lean + 0.05) * k, squat=sq * k, tw=tw * k, head=hd, k=k if hk is None else hk, lids=lids, gaze=gaze, cam=cam, glow=glow * ease(k, 0.6, 1.0), out=0.25 + 1.35 * k)
        return V3(him.eye)

    if w not in ROOM:
        need("land")
    land = lambda d=None, size=0.050, **k: st.got["land"].set(True, t, cam, d, size, **k)    # noqa: E731
    beside = lambda dx=-1.2, dz=1.2: V3(him.head.matrix_world.translation) + V3((dx, 0, dz)) - cam    # noqa: E731  the moon next to his head
    # ------------------------------------------------ what he is
    if w == "hook":
        night(1.0, (0.16, -0.80, -0.52), exp=0.62)
        k = ease(t, T("knees") - 0.10, T("knees") + 0.55) - 0.55 * ease(t, T("knees") + 0.75, T("knees") + 1.35)
        him.pose(HE, knee=(0.75 * k, 0.0))
        land(None)
        need("taxi").set(car(-47 + 1.6 * t), k=1.0, sign=1.0)
        q = need("mist")
        r = random.Random(3)
        for i in range(14):
            x, y = r.uniform(-4.8, 4.8), r.uniform(4.6, 6.6)
            a = 0.72 * (1 - ease(t, T("they") + 0.2, T("knees") + 0.4))
            rr = r.uniform(1.5, 2.3)
            p_ = V3((x + 0.12 * t, y - 2.0 * (i % 2), 0.62 + 0.16 * (i % 3)))
            q.set(i, tuple(p_), cam, rr, a, (0.085, 0.122, 0.178), 0.1 * t)
            q.p[i][0].matrix_world = tr(p_) @ (cam - p_).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((rr * 1.5, 1.05, 1, 1))
        hero, wide = V3((0, 0, 3.0)), 2.0
    if w in ("far", "up", "cloud"):
        night(1.0, (0.06, -0.80, -0.58))
        him.pose(HE)
        if w == "far":
            land(beside(-0.55, 0.55), 0.047)
            need("taxi").set(car(-52 + 4.2 * u), k=1.0, sign=1.0)
            hero, wide = V3((0, -40, 2.0)), 3.0
        elif w == "up":
            land(beside(-1.5, 1.9), 0.062)
            hero, wide = V3((0, 0, 16.0)), 2.0
        else:
            c = ease(t, t0 - 0.5, t1 - 0.2)
            night(0.12, (0.06, -0.80, -0.58), exp=0.75)
            d = beside(-1.5, 1.9)
            land(d, 0.062, glow=0.30 * (1 - 0.93 * c), stars=1.0)
            m["moonk"].default_value = 1.30 * (1 - 0.985 * ease(t, t0 + 0.05, t1 - 0.45))
            need("cloud").set(cam, d, -150 + 150 * c, 1.0, (0.034, 0.048, 0.076), t)
            hero, wide = V3((0, 0, 16.0)), 2.0
    if w == "toe":                                              # that is all he does
        night(1.0, (0.45, -0.70, -0.52), exp=0.80)
        him.pose(HE)
        land(None)
        ft = him.leg[1][2].matrix_world                         # his left foot is on our left
        top = ft @ V3((-0.47, -3.40, -him.ANK + 0.66))
        need("frog").set(tr(top) @ rot(0.55, 4, "Z") @ Matrix.Scale(2.9, 4), max(0.0, S(2 * PI * (t - T("thatsall")) / 1.05)) ** 2 * (t > T("thatsall") + 0.5))
        hero, wide = top + V3((0, 0, 0.09)), 0.8
        F(0, (-1.0, 6.2, 2.2), top, 0.8, 26, ICE), F(1, (-3.6, 5.8, 1.6), top, 0.6, 8, PALE)
    # ------------------------------------------------ my aunt
    if w in ("aunt", "moons"):
        night(1.0, (0.42, -0.70, -0.55), exp=0.62)
        y = cam.y - (0.42 if w == "aunt" else 0.34)
        land(None)
        K = car(y)
        st_ = 0.05 * S(1.6 * t)
        need("taxi").set(K, inside=True, k=1.0, dash=0.8, steer=st_)
        P = K @ at(0.36, 0.0, PI)
        gr = [K @ (tr((0.36, 0.36, 0.93)) @ rot(0.42, 4, "X") @ rot(st_, 4, "Y") @ tr((q * 0.168, -0.012, 0.050 * (1 if q > 0 else 1.6)))) for q in (1, -1)]
        hs = [G(g_.translation + K.to_3x3() @ V3((0.0, -0.075, -0.030)), K.to_3x3() @ V3((-q * 0.25, 0.72, 0.62)), K.to_3x3() @ V3((-q * 0.40, 0.62, -0.66))) for g_, q in zip(gr, (1, -1))]
        if w == "aunt":
            tu = ease(t, T("rule") - 0.2, T("rule") + 0.5)
            fc = dict(yaw=0.10 + 0.72 * tu, nod=0.02 + 0.04 * tu, smile=0.20 + 0.18 * tu, gaze=(6 * tu, 0))
        else:
            k = ease(t, T("eyes") - 0.3, T("eyes") + 0.9)
            tu = ease(t, t0 + 0.1, T("long") + 0.4)
            fc = dict(yaw=0.30 + 0.62 * tu, nod=0.02, smile=0.14 + 0.18 * k, jaw=says, tilt=-0.03 * tu)
        q = aunt(P, fc, None, hs, -0.02, drop=0.300, feet=((-0.10, -0.42, 0.06, 0), (0.12, -0.40, 0.06, 0)))
        for h in q.g.hands:
            h.set((0.95, 0.98, 1.0, 1.02), 0.7)
        if w == "moons":
            q.moons(ease(t, t0 + 0.2, T("long")), (0.005 - 0.004 * k, 0.010 - 0.007 * k), 0.70 + 1.9 * k)
        else:
            q.moons(1, (0.012, 0.012), 0.45)
        hero = q.eye
        F(0, tuple(K @ V3((-0.42, 0.55, 1.42))), tuple(q.eye), 0.35, 2.8, PALE), F(1, tuple(K @ V3((1.15, 0.65, 1.55))), tuple(q.eye), 0.5, 9.0, ICE)
        F(2, tuple(K @ V3((0.0, 0.45, 0.92))), tuple(q.eye), 0.3, 0.5, GOLD)
    # ------------------------------------------------ the engine
    if w == "dies":
        night(1.0, (0.14, -0.78, -0.58), exp=0.60)
        him.pose(HE)
        go = ease(t, t0 - 1.6, T("ours") + 1.0)
        y = YS - 11.5 * (1 - go)
        jolt = 0.05 * S(26 * u) * math.exp(-abs(t - T("ours")) * 2.2)
        land(beside(-0.9, 0.9), 0.047)
        need("taxi").set(car(y + jolt), k=1.0, sign=1.0 if t < T("ours") - 0.05 else 0.35 * (S(31 * t) > 0) * (t < T("ours") + 0.35), brake=ease(t, T("ours") + 0.3, T("ours") + 0.6) * 0.5)
        hero, wide = V3((0, y, 1.0)), 2.0
    if w in ("ask1", "ask1b", "heel"):
        night(1.0, (0.10, -0.78, -0.58), exp=0.56)
        need("taxi").set(car(YS), k=0.14)
        if w == "heel":
            k = ease(t, t0 + 0.45, t0 + 1.25)
            dn = ease(t, t0 + 1.20, t0 + 1.45)
            him.pose(HE, feet=((-M.FX, 0, 0, 0.0), (M.FX - 0.15 * k, 0.5 * k, 1.15 * k * (1 - dn), -1.45 * k)), knee=(0.0, 0.35 * k), tw=-0.30 * k)
            hero, wide = V3((-2.6, -0.6, 1.2)), 1.5
        else:
            him.pose(HE)
            hero, wide = V3((0, -1.0, 2.0)), 3.0
        F(0, (0.4, YS + 6.0, 3.0), (0, -0.8, 3.4), 0.8, 4300, PALE)    # the lamps reach him
        land(beside(-0.9, 0.9), 0.047)
    if w == "face":
        out = ease(t, T("socould") + 0.10, T("socould") + 0.75)
        night(1 - 0.85 * out, (0.10, -0.78, -0.58), exp=0.62)
        K = car(YS)
        need("taxi").set(K, inside=True, k=1.0, dash=0.35)
        k = ease(t, T("socould") + 0.35, T("got1") + 0.45)
        near = ease(t, T("got1") + 0.6, T("got1") + 1.7)
        e = V3((0.05, YS + 9.5 - 5.0 * k - 0.95 * near, 7.6 - 6.05 * k - 0.05 * near))
        R = (V3((0, YS - 0.6, 1.3)) - e).to_track_quat("-Y", "Z").to_matrix()
        hd = tr(e - R @ V3((0, -1.0, 0))) @ R.to_4x4()
        him.pose(at(0, YS + 16.5, 0), lean=1.45, squat=4.2, head=hd, lids=0.72 + 0.28 * ease(t, T("got1") + 0.3, T("got1") + 0.8), cam=cam, glow=0.10, hands=(None, None))
        land(None)
        m["eyek"].default_value = 0.62 + 0.40 * near
        for o, q in zip(need("glint"), (-1, 1)):                # two very small headlights
            o.hide_render = False
            n = (R @ V3((q * 0.17, -1.0, -0.30))).normalized()
            o.matrix_world = tr(him.head.matrix_world.translation + n * 1.004) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(0.8 + 0.5 * near, 4)
        aunt(K @ at(0.36, -0.02, PI), dict(yaw=0.0), None, drop=0.300, feet=((-0.10, -0.42, 0.06, 0), (0.12, -0.40, 0.06, 0)))
        me(K @ at(-0.36, -0.06, PI, -0.12))
        hero, wide = e, 1.0
        F(0, (0.0, YS + 1.8, 0.95), tuple(e), 0.5, 60 * k, PALE)
    # ------------------------------------------------ we push
    if w == "off":
        k = 1.0 if t < T("off") + 0.02 else 0.0
        night(1.0, (0.36, -0.62, -0.62), exp=0.70)
        him.pose(HE)
        land(None)
        need("taxi").set(car(YS), k=0.55 * k)
        hero = V3((0, YS + 2.2, 0.8))
        F(0, (3.0, YS + 6.0, 2.6), (0, YS + 1, 0.8), 1.2, 60, ICE)
    if w == "push":
        s = 1.15 * u + 0.25
        night(1.0, (0.30, -0.66, -0.60), exp=0.75)
        him.pose(HE)
        K = car(YS + s - 0.25)
        need("taxi").set(K)
        a, b = pushing(K, s, dict(nod=0.10, smile=0.05), dict(lids=0.95, smile=0.0))
        land(None)
        hero = a.eye.lerp(b.eye, 0.5)
        F(0, (-2.6, YS + 0.6, 2.4), tuple(hero), 0.9, 34, ICE), F(1, (-3.6, YS - 5.0, 1.7), tuple(hero), 0.9, 15, PALE)
    if w in ("steps", "between"):
        y = -8.0 + (TY + 8.0) * (0.02 + 0.98 * min(1.0, max(0.0, (t - t0) / (T("toes") + 0.3 - t0)))) if w == "steps" else TY
        dark = ease(t, T("dark") - 0.10, T("dark") + 0.75)
        night(1 - 0.90 * dark, (0.36, -0.80, -0.55), exp=0.62)
        him.pose(HE)
        K = car(y)
        need("taxi").set(K)
        s = y + 20 if w == "steps" else TY + 20 + 0.0 * u
        pushing(K, s, dict(nod=-0.25 * dark, smile=0), dict(nod=-0.35 * dark, smile=0))
        land(None if w == "steps" else V3((-0.16, 1.0, 0.95)), 0.05)
        hero, wide = V3((0, y - 1.5, 0.8)), 2.0
        if w == "between":
            F(0, (0.5, -7.4, 2.6), (0, -2.0, 0.9), 1.4, 26, ICE)
    if w == "lost":
        night(0.12, (0.06, -0.80, -0.58), exp=0.95)
        a = 0.62 * S(2 * PI * (u + 0.15) / 2.5)
        e = V3((0, 0, 18.9))
        R = rot(PI + a, 3, "Z") @ rot(0.10 + 0.10 * S(3 * u), 3, "X")
        him.pose(HE, lean=0.02, head=tr((0, 0.45, 20.05)) @ R.to_4x4(), lids=0.92 - 0.75 * blink(1.62), cam=cam, glow=0.05)
        land(None, stars=1.0)
        m["eyek"].default_value = 0.85
        hero, wide = V3(him.eye), 1.5
        F(0, (5.5, 7.5, 22.5), (0, 0.5, 19.6), 2.0, 260, ICE)
    if w == "bend":
        k = ease(t, t0 - 0.25, t1 + 0.15)
        night(0.12, (0.06, -0.80, -0.58), exp=0.95)
        bend(k, glow=0.10)
        m["eyek"].default_value = 0.85
        need("taxi").set(car(TY))
        pushing(car(TY), 20.4)
        land(None)
        hero, wide = V3((0, 0, 6.0)), 3.0
        F(0, (16, -8, 14), (0, 1, 8), 4.0, 2600, ICE)
    if w == "down":
        night(0.12, (0.06, -0.80, -0.58), exp=0.95)
        e = bend(1.0, (4.4, 7.5, 6.6), glow=0.0)
        m["eyek"].default_value = 0.6
        K = car(TY)
        need("taxi").set(K)
        n = (t - T("down") + 0.12) / 0.86                       # pat, pat, pat
        i = max(0, min(2, int(n)))
        q = n - i
        up = 1.7 * (1 - ease(q, 0.0, 0.30)) if n < 0 or i == 0 else 1.15 * S(PI * min(1.0, max(0.0, (q + 0.55) / 0.95))) if q < 0.40 else 0.0
        up = max(0.0, 1.5 * abs(S(PI * min(1.0, max(0.0, (n % 1.0) / 1.0)))) ** 0.8)
        px = (3.25, 3.05, 3.15)[i]
        W_ = V3((px, -1.15 - 0.22 * i, 0.62 + up))
        him.arm[0][2].set((0.10, 0.06, 0.08, 0.14), 0.12)
        hd = G(W_, V3((-0.42, -0.90, -0.10 - 0.10 * up)), V3((0.05, 0.02, -1.0)))
        him.arm[0][2].place(hd @ Matrix.Scale(12.5, 4))
        sh = him.body.matrix_world @ V3((-him.SHX, 0, 5.75))
        n_ = (W_ - sh).normalized()
        q_ = min((W_ - sh).length, 9.85)
        c_ = (4.9 ** 2 + q_ * q_ - 5.0 ** 2) / (2 * 4.9 * q_)
        pl = V3((1.0, 0.25, 0.1))
        pl = (pl - n_ * pl.dot(n_)).normalized()
        el = sh + n_ * c_ * 4.9 + pl * 4.9 * math.sqrt(max(0.0, 1 - c_ * c_))
        M.bone(him.arm[0][0], sh, el, (0, -1, 0)), M.bone(him.arm[0][1], el, W_, (0, -1, 0))
        jump = 0.02 * max(0.0, 1 - (n % 1.0) / 0.25) * (n > 0)
        aunt(K @ at(0.40, -2.92, PI - 0.25), dict(nod=0.05, yaw=-0.35, smile=0, lids=1.0), None, lean=0.50, drop=0.30, feet=((-0.12, 0.10, 0, 0), (0.12, -0.20, 0, 0)))
        b = me(K @ at(-0.46, -2.74, PI - 0.55, -0.02 + jump), dict(lids=1.0, smile=0.0, yaw=0.0), lean=0.30)
        land(None)
        hero, wide = b.eye, 1.6
        F(0, (-1.8, -7.0, 2.6), (0.4, -1.8, 0.8), 1.2, 60, ICE), F(1, (1.5, -6.0, 4.2), (2.8, -1.5, 1.0), 1.2, 95, ICE)
    # ------------------------------------------------ two moons
    if w in ("ask2", "ask2b", "right", "blink", "shade", "left"):
        k = ease(t, T("back") - 0.55, T("back") + 0.35) if w == "ask2" else 1.0
        night(0.10 + 0.90 * k, (0.40, -0.80, -0.44), amb=1.45, exp=0.62, e=3.4)
        eye, lids, gz_ = EYE2, 1.0, (0, 0)
        K, s = car(TY), 20.4
        if w == "right":
            s += 0.95 * u
            a = -0.20 * ease(u, 0, 1.6)
            K = car(TY + 0.95 * u, TX + 0.12 * u, a)
        if w == "left":
            j = ease(t, t0 - 0.3, t1 + 0.5)
            s += 0.8 * u
            K = car(TY + (CAR3[1] - TY) * j, CAR3[0] * j, 0.26 * S(PI * min(1, j * 1.1)) + CAR3[2] * j)
        if w == "blink":
            q = T("blinked") + 0.12
            sh = ease(t, q, q + 0.16) - ease(t, q + 0.34, q + 0.62)
            lids = 1.0 - 1.02 * sh
            near = ease(t, T("got2") + 0.65, T("got2") + 1.6)
            eye = (EYE2[0], EYE2[1] - 1.7 * near, EYE2[2] - 0.35 * near)
        bend(k if w == "ask2" and False else 1.0, eye, lids=lids, gaze=gz_, glow=0.30 * k)
        m["eyek"].default_value = 0.30 + 1.00 * k
        him.dim.default_value, him.veil.default_value = {"blink": (0.8, 0.12), "right": (0.42, 0.80 - 0.45 * ease(u, 0.6, 2.4))}.get(w, (0.42, 0.80))
        if w != "blink":
            need("taxi").set(K)
            pushing(K, s, dict(nod=-0.12, smile=0), dict(nod=-0.18, smile=0))
        d = V3(MOON2)
        g_ = 0.42 + 0.58 * (0.10 + 0.90 * k)
        him.veilc.default_value = (0.044 * g_, 0.069 * g_, 0.114 * g_, 1)
        m["moonk"].default_value = 0.03 + 1.27 * k
        land(d, 0.057 if w != "blink" else 0.05, glow=0.30 * k)
        if w == "ask2" and k < 1:
            need("cloud").set(cam, d, 170 * k, 1.0, (0.034, 0.048, 0.076), t)
        hero, wide = V3((0, -2.4, 1.2)), 3.0
        if w == "blink":
            hero, wide = V3(him.eye), 1.0
            F(0, (0.6, 5.2, 6.4), tuple(him.eye), 1.2, 60, ICE)
        elif w == "shade":
            st.amb.default_value, st.sun.data.energy, st.sc.view_settings.exposure = 1.9, 4.4, 0.62 + 0.18 * (1 - ease(t, T("away") - 0.2, T("real") + 0.1))
            hero = V3((0.4, -3.4, 0.6)).lerp(V3((-2.0, 9.0, 3.0)), ease(t, T("away") - 0.2, T("real") + 0.1))
        else:
            F(0, (0.4, -8.6, 2.9), (0, -2.4, 0.9), 1.2, 16, ICE)
    if w == "never":
        night(1.0, (0.40, -0.80, -0.44), amb=1.5, exp=0.70, e=3.0)
        s = cam.y - 3.95
        K = car(7.35 + s, CAR3[0], 0.0)
        need("taxi").set(K)
        e = bend(1.0, (3.5, 4.65 + s * 0.90, 2.45), tw=0.0, at2=(-1.3, 4.8 + s, 1.4), glow=0.10, lids=0.92 - 0.8 * blink(0.95))
        m["eyek"].default_value = 0.95
        k = ease(t, T("never") + 0.2, T("never") + 0.8)
        a, b = pushing(K, s, dict(yaw=0.30, nod=0.04, smile=0, lids=0.95 - 0.55 * k, gaze=(8, 0)), dict(yaw=0.12, nod=0.06, smile=0, lids=0.95 - 0.95 * k))
        land(None)
        hero, wide = a.eye.lerp(b.eye, 0.5), 1.0
        F(0, (-3.0, 6.5 + s, 2.3), tuple(a.eye), 0.8, 24, PALE), F(1, (-3.8, 2.8 + s, 1.8), tuple(a.eye), 0.8, 12, ICE)
    if w == "found":
        k = 1 - ease(t, t0 - 0.2, T("found") + 0.9)
        night(1.0, (0.10, -0.78, -0.58), exp=0.60)
        bend(k, (2.0, 6.5, 5.0), tw=-0.35, glow=0.16, hk=k ** 2.6)
        him_ = V3((-0.55, 0.0, 0.55))
        d = V3((-0.55, 1.9, 20.6)) - cam
        land(d, 0.050)
        y = 14.0 + 5.5 * u + 2.0 * u * u
        need("taxi").set(car(y), k=1.0, sign=1.0)
        hero, wide = V3((0, 0, 6.0)), 3.0
    # ------------------------------------------------ home
    if w in ("home", "dark"):
        o = need("home")
        if w == "home":
            night(1.0, (0.30, 0.62, -0.62), exp=0.62)
            o.set(True, 0.0, None, cam, 0.0)
            P = tr((HX - 3.40, HY + 0.55, HF - 0.05))
            v = S(2 * PI * 0.95 * t)
            q = need("me")
            hand = P @ rot(PI, 4, "Z") @ G(V3((-0.262, -0.170, 1.090)), V3((-0.10 + 0.25 * v, -0.14, 0.98)), V3((-0.05, -0.99, -0.12)))
            me(P @ rot(PI - 0.35, 4, "Z"), dict(smile=0.3), hands=(hand, None))
            F(0, (HX - 1.0, HY + 4.0, 5.0), (HX - 3.0, HY, 3.0), 1.4, 90, ICE)
            land(None)
        else:
            night(0.0, exp=1.10, amb=1.25)
            o.set(True, 1.0, None, cam, 0.70, e=26, wide=2.4)
            land(None, stars=1.0)
        hero, wide = V3((HX, HY, 3.4)), 3.0
    if w in ROOM:
        o = need("home")
        sill = V3((HX, HY - 0.155, HF + 0.90))
        beside_ = tr(sill + V3((-0.300, 0.0, 0.0))) @ rot(0.3, 4, "Z")
        if w == "window":
            need("land")
            night(0.0, exp=0.72, amb=1.0)
            k = ease(t, T("tip") + 0.15, T("tip") + 0.95)
            him.pose(at(HX, HY + 11.0, 0.0), knee=(0.9 * k, 0.35 * k))
            land(None, stars=1.0)
            o.set(True, 1.0, beside_, cam, 0.16, e=9.0)
            F(0, (HX, HY + 0.9, 3.4), (HX, HY + 11, 4.2), 0.8, 1500, GOLD)
            hero, wide = V3((HX, HY + 1.5, 3.4)), 2.2
        else:
            night(0.8, (0.25, -0.70, -0.62), exp=0.70)
            need("land"), land(None)
            if w == "hat":                                      # her hand puts it to bed
                k = ease(t, t0 + 0.05, T("dont") + 1.05)
                go = ease(t, T("dont") + 1.45, t1 + 0.35)
                c = sill + V3((0, 0, 0.012 + 0.30 * (1 - k) ** 1.4)) + V3((0.13, -0.02, 0.0)) * (1 - k)
                H_ = tr(c) @ rot(0.4 * (1 - k), 4, "Y") @ rot(0.05, 4, "Z")
                o.set(True, 1.0 - 0.93 * ease(k, 0.72, 0.99), H_, cam, 0.30 * (1 - k), e=9.0)
                a = need("arm")
                Fg, n = V3((-0.80, 0.34, -0.50)).normalized(), V3((-0.52, 0.02, -0.85)).normalized()
                hw = c + V3((0.075, -0.030, 0.265)) - Fg * 0.075 + V3((0.55, -0.20, 0.26)) * go
                a.h.set((0.42, 0.40, 0.42, 0.46), 0.30)
                a.bend(hw + V3((0.52, -0.42, 0.10)), G(hw, Fg, n), V3((0.5, 0.0, -0.8)))
                hero = sill + V3((0, 0, 0.13))
                F(0, (HX - 0.8, HY - 1.4, HF + 2.1), tuple(hero), 0.6, 9, PALE)
            else:
                on = 1.0 if t > T("turned") + 0.42 else 0.0
                o.set(True, on, beside_, cam, 0.30 * on, e=9.0)
                q = need("my")
                sw = sill + V3((0.058, -0.030, 0.014))
                k = ease(t, t0 - 0.35, T("turned") + 0.36) - ease(t, T("turned") + 0.75, T("turned") + 1.5)
                Fg, n = V3((-0.50, 0.80, -0.33)).normalized(), V3((-0.10, -0.42, -0.90)).normalized()
                q.h.set((0.06, 0.92, 1.0, 1.0), 0.70)
                wr = sw - Fg * 0.176 + V3((0.30, -0.42, -0.26)) * (1 - k)
                q.place(G(wr, Fg, n), sw + V3((0.38 + 0.2 * (1 - k), -0.40 - 0.3 * (1 - k), -0.20 - 0.2 * (1 - k))), Dv(0.8, -0.6, 0.1), 0.32)
                hero = sill + V3((0, 0, 0.11))
                F(0, (HX - 0.7, HY - 1.5, HF + 2.0), tuple(hero), 0.6, 8, ICE)
    # ------------------------------------------------ the lens
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide * 1.5
    d.focus_distance = focus(st, f)


def focus(st, f):
    from mathutils import Vector as V3
    return max(0.10, -(f["cam"].inverted() @ V3(st.hero)).z)


CHOICES = [dict(id="c1", title="WHAT DO YOU DO?", a="LEAVE THE LIGHTS ON", b="TURN THEM OFF", wrong="a", rewind="rw1", again="d1-0.15"), dict(id="c2", title="WHICH ONE IS THE MOON?", a="THE RIGHT ONE", b="THE LEFT ONE", wrong="a", rewind="rw2", again="f1-0.15")]
BLACK = [("got1+1.60", "rw1"), ("got2+1.50", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+1.65", "rw2")]
PAIRS = [("aunt", "taxi"), ("me", "taxi"), ("aunt", "me"), ("him", "taxi"), ("him", "aunt"), ("him", "me"), ("arm", "home"), ("my", "home"), ("me", "home"), ("him", "home")]


def movers(st):
    import bpy
    import seawall as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    st.got["taxi"].cabin()
    bpy.context.view_layer.update()
    g = st.got
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    man = lambda b: [o for o in M.fam(b.g.root) + M.fam(b.h.root) + [o for q in b.g.hands for o in M.fam(q.root)] + [o for q in list(b.g.arms) + list(b.g.leg) for e in q for o in M.fam(e)] if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(aunt=man(g["aunt"]), me=[o for o in g["me"].objs() if o.type in ("MESH", "CURVE")], him=[o for o in g["him"].objs() if o.type in ("MESH", "CURVE")], taxi=mesh(g["taxi"].s.root, g["taxi"].c.root), home=mesh(g["home"].root, g["home"].hat),
                arm=g["arm"].objs(), my=g["my"].objs()), ("mom_", "me_", "gz_", "n_", "sw_", "au", "my_", "l_", "h_")

CAPS = [("b3-0.12", "c0-0.20", 395), ("d2-0.15", "cloud-0.15", 1500), ("down-0.15", "c2", 1500), ("f2-0.15", "found-0.35", 1500)]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, start=0.02, fade=0.5, fadein=0.01, two=False):
    """The slow waltz for one steel pan. two: some of its notes have a second one beside them."""
    return ("pan_tune2" if two else "pan_tune", at, to, vol, dict(loop=False, start=start, fade=fade, fadein=fadein))


NIGHT = lambda a, b, v=0.27, start=0.0: ("rice_night", a, b, v, dict(LOOP, start=start))    # noqa: E731
HUSH = lambda a, b, v=0.25, start=0.0: ("rice_hush", a, b, v, dict(LOOP, start=start))    # noqa: E731
CAR = lambda a, b, v=0.30, start=0.0: ("taxi_run", a, b, v, dict(LOOP, start=start))    # noqa: E731

MIX = [
    # two trees, and the one they belong to
    NIGHT("0", "b2-0.15", 0.27, 0.0), one("knee_creak", "knees", 2.8, 0.66, 0.05), ("taxi_run", "0", "b1-0.15", 0.07, dict(LOOP, lp=700)), tune("b1-0.10", "thatsall-0.05", 0.20), CAR("b1-0.15", "stands-0.40", 0.17, 1.0),
    one("frog_jump", "thatsall+0.10", 0.5, 0.22),
    # my aunt and her rule
    CAR("b2-0.15", "dont-0.15", 0.30, 2.0), tune("b2-0.10", "dont-0.20", 0.18, 8.66), NIGHT("dont-0.15", "b3-0.12", 0.24, 5.0), one("hat_plop", "dont+1.02", 0.9, 0.62, 0.10), CAR("b3-0.12", "c0-0.20", 0.28, 4.0), one("moon_hum", "long", 5.0, 0.30, fade=1.0, fadein=0.8),
    # the engine
    CAR("c0-0.20", "die-0.10", 0.30, 6.0), one("taxi_die", "die-0.10", 3.6, 0.44), HUSH("ours", "w1-0.10", 0.26), one("tin_tick" if False else "knee_creak", "lights+0.20", 2.8, 0.18, lp=900), HUSH("w1-0.10", "got1+1.60", 0.26, 4.0), one("knee_creak", "w1+0.45", 1.9, 0.62), one("big_pat", "w1+1.33", 0.55, 0.40, 0.03),
    one("fold_down", "socould+0.05", 1.9, 0.42), one("eye_near", "got1-0.75", 3.0, 0.52, fade=0.05),
    ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE), HUSH("rw1+1.5", "off", 0.24, 7.0),
    # we push
    one("knob73", "off", 0.8, 0.66, 0.02), NIGHT("off+0.25", "dark", 0.20, 8.0), ("push_roll", "pushed-0.25", "dark+0.30", 0.36, dict(LOOP, fadein=0.15, fade=0.6)), tune("d2-0.05", "e1-0.15", 0.12, 0.02),
    # it goes dark
    HUSH("dark-0.20", "back-0.30", 0.30, 0.0), one("moon_hum", "dark-0.5", 1.6, 0.18, fade=0.9, fadein=0.3), one("knee_creak", "lost+0.10", 1.4, 0.40), one("knee_creak", "lost+1.05", 1.2, 0.30), one("fold_down", "looking-0.45", 3.0, 0.62),
    one("big_pat", "down+0.30", 0.84, 0.52, 0.03), one("big_pat", "down+1.16", 0.84, 0.62, 0.03), one("big_pat", "e3-0.30", 0.6, 0.36, 0.03, fade=0.3),
    # two moons
    HUSH("back-0.30", "got2+1.50", 0.22, 5.0), one("moon_hum", "back-0.40", 9.0, 0.26, fade=2.0, fadein=1.0), ("push_roll", "w2-0.10", "blinked-0.12", 0.34, dict(LOOP, fadein=0.2, fade=0.2)), one("lid_shut", "blinked+0.22", 1.6, 0.66, 0.05), one("eye_near", "got2-1.35", 3.25, 0.52, fade=0.05),
    ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE), HUSH("rw2+1.5", "found-0.10", 0.20, 2.0), tune("f1-0.05", "f2-0.10", 0.17, 0.02, two=True), ("push_roll", "f2-0.15", "found-0.35", 0.32, dict(LOOP, fadein=0.2, fade=0.2, start=2.0)), one("lid_shut", "never+0.62", 1.6, 0.30, 0.05),
    one("fold_down", "found-0.35", 2.0, 0.44), NIGHT("found+0.30", "g1-0.12", 0.25, 3.0), one("taxi_go", "found-0.20", 3.4, 0.40, fade=0.8),
    # home
    NIGHT("g1-0.12", "turned-0.15", 0.25, 9.0), tune("g1-0.05", "next-0.15", 0.24, 8.66, 0.3), NIGHT("turned-0.15", "h1-0.15", 0.15, 1.0), one("knob73", "turned+0.42", 0.8, 0.62, 0.02), NIGHT("h1-0.15", "nomoon", 0.22, 6.0), HUSH("nomoon-0.05", "end", 0.26, 3.0),
    one("fold_down", "h2-1.30", 1.2, 0.20, lp=600), one("knee_creak", "tip+0.10", 1.25, 0.66, 0.05, fade=0.05), ("rice_night", "end-0.9", "end", 0.16, dict(LOOP, fadein=0.8)),
]
SOUND = dict(drone=[("0", 0.10), ("b1", 0.06), ("b2", 0.04), ("long", 0.16), ("die", 0.20), ("c1", 0.34), ("w1", 0.30), ("got1+1.6", 0.0), ("rw1+1.6", 0.20), ("off", 0.12), ("dark", 0.28), ("down", 0.34), ("c2", 0.34), ("w2", 0.32), ("got2+1.5", 0.0), ("rw2+1.6", 0.16), ("never", 0.26), ("found", 0.06), ("g1", 0.0), ("nomoon", 0.14), ("trees2", 0.28), ("end", 0.24)],
             booms=[("knees", 0.22), ("eyes", 0.22), ("ours", 0.24), ("dark", 0.26), ("two", 0.26), ("trees2", 0.28)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[])
EP = dict(
    slug="gazer", look="gazer", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=CHOICES,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    spoken={},
    say=[
        dict(id="a1", text="There are two new trees on the road home. ... They have knees.", pre=0.35, post=0.85, marks={"trees": "trees", "they": "They", "knees": "knees"}),
        dict(id="b1", text="We call him the Moongazer. One night a month, he stands over the road and looks at the full moon. That's all he does.", post=0.60, marks={"gazer1": "Moongazer", "stands": "stands", "full": "full", "thatsall": "That's"}),
        dict(id="b2", text="My aunt drives a taxi. She has one rule for him. ... Don't give him anything better to look at.", post=0.55, marks={"aunt": "aunt", "rule": "rule", "dont": "Don't"}),
        dict(id="b3", voice="dee", text="Look at the moon long enough ... and your eyes start to look like it.", post=0.70, marks={"long": "long", "eyes": "eyes"}),
        dict(id="c0", text="Engines always die near him. Ours did, too. ... The headlights didn't.", post=0.45, marks={"die": "die", "ours": "Ours", "lights": "headlights"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="At least we could see. ... So could he.", pre=0.1, post=0.10, marks={"socould": "So"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="d1", text="Lights off. ... Then we pushed.", post=0.70, marks={"off": "off", "pushed": "pushed"}),
        dict(id="d2", text="Forty steps to his heels. ... Nine more to his toes.", post=0.80, marks={"heels": "heels", "nine": "Nine", "toes": "toes"}),
        dict(id="e1", text="And right between his feet, it went dark. ... A cloud. ... He'd lost his moon.", post=0.80, marks={"between": "between", "dark": "dark", "cloud": "cloud", "lost": "lost"}),
        dict(id="e2", text="So he started looking for it. ... Down here.", post=1.30, marks={"looking": "looking", "down": "Down"}),
        dict(id="e3", text="When the light came back, there were two moons.", post=0.55, marks={"back": "back", "two": "two"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="We pushed toward the right one. ... It blinked.", pre=0.1, post=0.10, marks={"blinked": "blinked"}),
        dict(id="got2", hold=2.0),
        dict(id="rw2", hold=1.7),
        dict(id="f1", text="Look at the shadows. ... They always point away from the real one.", post=0.70, marks={"shadows": "shadows", "away": "away", "real": "real"}),
        dict(id="f2", text="So we pushed left. We never looked right. ... And he found his moon again.", post=0.90, marks={"left": "left", "never": "never", "found": "found"}),
        dict(id="g1", text="I was home by ten. I turned on my night-light.", post=0.80, marks={"home": "home", "turned": "turned"}),
        dict(id="h1", text="The next night, there was no moon at all.", post=0.90, marks={"next": "next", "nomoon": "no"}),
        dict(id="h2", text="There are two new trees outside my window.", post=0.10, marks={"trees2": "trees", "window": "window"}),
        dict(id="tip", hold=1.3),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
