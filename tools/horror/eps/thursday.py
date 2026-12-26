"""Nightmare Minutes EP80, told: Somebody Moves the Hands in This Window Every Night (after La Pascualita, the mannequin in a shop window in Mexico). No gore.
Five hands, five letters of the American manual alphabet, right hands, palm to the reader: Monday ALIVE, Tuesday BELOW, Wednesday LEAVE, Thursday OLIVE.
The first picture of the video is Thursday's."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

HY, HZ, FZ = 0.205, 1.315, 1.085                                # as in vitrine.py: how far behind the glass the hands are, their wrists, the letters below them
XS = (-0.66, -0.33, 0.0, 0.33, 0.66)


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


SHOTS = (("0", "a2-0.20", "hook"), ("a2-0.20", "b1-0.20", "front"), ("b1-0.20", "b2-0.22", "sister"), ("b2-0.22", "wetalk-0.12", "deaf"), ("wetalk-0.12", "faster-0.75", "talk"), ("faster-0.75", "c1-0.20", "fast"),
         ("c1-0.20", "m1-0.42", "monday"), ("m1-0.42", "c3-0.20", "spell"), ("c3-0.20", "d1-0.20", "alive"), ("d1-0.20", "d2-0.30", "tuesday"), ("d2-0.30", "standing-0.45", "grate"), ("standing-0.45", "e1-0.25", "below"),
         ("e1-0.25", "nothing-0.30", "yell"), ("nothing-0.30", "e2-0.25", "nothing"), ("e2-0.25", "e4-0.30", "ask"), ("e4-0.30", "f1-0.30", "name"), ("f1-0.30", "r1-0.12", "wednesday"),
         ("r1-0.12", "r2-0.12", "r1"), ("r2-0.12", "r3-0.12", "r2"), ("r3-0.12", "f3-0.25", "r3"), ("f3-0.25", "g1-0.25", "warn"), ("g1-0.25", "letgo-0.45", "today"), ("letgo-0.45", "g3-0.25", "letgo"),
         ("g3-0.25", "h1-0.20", "first"), ("h1-0.20", "tip", "those"), ("tip", "end", "tip"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b) or w == "tip":
            return w, T(a), T(b)


NEAR = ((-0.485, -0.50, 1.43), (-0.500, 0.205, 1.405), 31)      # the first picture: her initial, large
ROW = ((0.0, -1.93, 1.36), (0.0, 0.205, 1.33), 28.5)            # all five of them


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="thursday"))
    q = lambda x, d=0.92, z=1.29: ((x + 0.02, -d, z), (x, 0.10, z - 0.045), 36)    # noqa: E731
    A = dict(
        hook=[("0", *NEAR), ("moves-0.25", *ROW), ("1", (0.0, -1.88, 1.36), (0.0, 0.205, 1.33), 28.5)],
        front=[("0", (1.05, -6.1, 1.60), (0.55, 0.0, 1.72), 27), ("closed+0.45", (-0.30, -2.05, 1.86), (-0.55, 0.05, 1.98), 29), ("1", (-0.50, -1.36, 1.98), (-0.62, 0.05, 2.03), 30)],
        sister=[("0", (0.17, 0.52, 1.24), (0.08, -0.6, 0.90), 25), ("1", (0.13, 0.42, 1.14), (0.07, -0.6, 0.90), 28)],
        deaf=[("0", (0.44, -1.98, 0.98), (-0.13, -1.05, 0.90), 40), ("1", (0.34, -1.88, 0.97), (-0.13, -1.05, 0.91), 46)],
        talk=[("0", (0.16, -2.56, 0.95), (0.16, -1.10, 0.84), 29), ("1", (0.16, -2.46, 0.94), (0.16, -1.10, 0.84), 30)],
        fast=[("0", (0.44, -1.66, 1.08), (-0.13, -1.05, 0.82), 32), ("1", (0.42, -1.64, 1.07), (-0.13, -1.05, 0.82), 34)],
        monday=[("0", (0.0, -2.15, 1.32), (0.0, 0.205, 1.26), 28.5), ("1", (-0.12, -1.78, 1.32), (-0.12, 0.205, 1.27), 29)],
        spell=[("0", *q(XS[0])), ("m1+0.40", *q(XS[0] + 0.02)), ("m2-0.02", *q(XS[1] - 0.02)), ("m2+0.42", *q(XS[1] + 0.02)), ("m3-0.02", *q(XS[2] - 0.02)), ("m3+0.48", *q(XS[2] + 0.02)), ("m4-0.02", *q(XS[3] - 0.02)),
               ("m4+0.46", *q(XS[3] + 0.02)), ("m5-0.02", *q(XS[4] - 0.03)), ("m5+0.60", *q(XS[4])), ("1", *q(XS[4] - 0.03, 1.00))],
        alive=[("0", (0.0, -1.96, 1.30), (0.0, 0.205, 1.22), 24.3), ("1", (0.0, -1.88, 1.30), (0.0, 0.205, 1.23), 24.3)],
        tuesday=[("0", (0.0, -1.96, 1.30), (0.0, 0.205, 1.22), 24.3), ("1", (0.0, -1.88, 1.30), (0.0, 0.205, 1.23), 24.3)],
        grate=[("0", (0.30, -2.05, 1.62), (0.10, 0.2, 1.26), 27), ("0+0.55", (0.30, -2.05, 1.62), (0.10, 0.2, 1.24), 27), ("grate+0.35", (0.34, -1.86, 1.66), (0.10, -0.42, 0.02), 28), ("1", (0.30, -1.76, 1.60), (0.10, -0.44, 0.0), 31)],
        below=[("0", (0.08, -0.16, -1.25), (0.08, -0.60, 0.36), 21), ("1", (0.08, -0.15, -0.86), (0.08, -0.60, 0.44), 21)],
        yell=[("0", (0.19, -0.34, -0.86), (0.19, -0.82, 0.42), 25), ("1", (0.19, -0.36, -0.70), (0.19, -0.82, 0.44), 27)],
        nothing=[("0", (0.16, -1.06, 0.98), (0.16, -0.44, -0.30), 27), ("1", (0.16, -0.80, 0.50), (0.16, -0.46, -0.60), 27)],
        ask=[("0", (0.17, -0.045, 0.58), (0.15, -1.05, 0.44), 24), ("hand-0.20", (0.17, -0.045, 0.56), (0.15, -1.05, 0.40), 23.5), ("1", (0.17, -0.045, 0.52), (0.15, -1.05, 0.40), 24)],
        name=[("0", (0.17, -0.055, 0.49), (0.16, -0.90, 0.44), 26), ("name-0.10", (0.17, -0.055, 0.48), (0.17, -0.90, 0.42), 27), ("1", (0.17, -0.055, 0.47), (0.17, -0.90, 0.42), 28)],
        wednesday=[("0", (0.0, -1.96, 1.30), (0.0, 0.205, 1.22), 24.3), ("1", (0.0, -1.88, 1.30), (0.0, 0.205, 1.23), 24.3)],
        r1=[("0", (0.0, -1.96, 1.30), (0.0, 0.205, 1.23), 24.3), ("1", (0.0, -1.92, 1.30), (0.0, 0.205, 1.23), 24.3)],
        r2=[("0", (0.0, -1.92, 1.30), (0.0, 0.205, 1.23), 24.3), ("1", (0.0, -1.90, 1.30), (0.0, 0.205, 1.23), 24.3)],
        r3=[("0", (0.0, -1.90, 1.30), (0.0, 0.205, 1.23), 24.3), ("1", (0.0, -1.86, 1.30), (0.0, 0.205, 1.23), 24.3)],
        warn=[("0", (0.02, -1.10, 1.02), (0.03, 0.50, 1.60), 24), ("1", (0.04, -0.66, 0.80), (0.03, 0.50, 1.70), 24)],
        today=[("0", (0.30, -3.45, 1.52), (0.10, 0.1, 1.24), 30), ("again+0.20", (0.14, -2.95, 1.44), (0.05, 0.1, 1.27), 30), ("1", (0.06, -2.20, 1.46), (0.03, 0.1, 1.33), 31)],
        letgo=[("0", (0.02, -2.42, 0.80), (0.02, -1.30, 0.60), 30), ("1", (-0.06, -2.26, 0.82), (-0.04, -1.30, 0.64), 30)],
        first=[("0", (-0.655, -0.52, 1.43), (-0.655, 0.205, 1.42), 41), ("first+0.20", (-0.62, -0.50, 1.43), (-0.655, 0.205, 1.42), 43), ("isnt+0.75", (-0.225, -0.085, 1.44), (-0.650, 0.190, 1.42), 38), ("1", (-0.215, -0.075, 1.44), (-0.650, 0.190, 1.42), 41)],
        those=[("0", (0.0, -1.30, 1.22), (0.0, 0.205, 1.12), 25), ("arent+0.24", (0.0, -1.10, 1.22), (0.0, 0.205, 1.02), 25), ("hands+0.10", (0.03, -0.52, 1.46), (0.03, 0.20, 0.46), 22), ("1", (0.03, -0.44, 1.48), (0.03, 0.19, 0.38), 22)],
        tip=[("0", (0.0, -1.86, 1.36), (0.0, 0.205, 1.33), 28.5), ("0+0.42", (0.0, -1.80, 1.36), (0.0, 0.205, 1.33), 28.5), ("1", *NEAR)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        for i, (k, p, q_, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") else t1 - float(k[2:]) if k.startswith("1-") else t0 + float(k[2:]) if k.startswith("0+") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
    return out


def build(st):
    import bpy
    import birch as BI
    import nstage
    import vitrine as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 900
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}
    st.make = dict(
        shop=lambda: M.Shop(m, random.Random(4)), far=lambda: M.Across(m, random.Random(4)), card=lambda: M.Card(m), fog=lambda: M.Fog(m, M.XS, M.FZ), damp=lambda: M.Damp(m), reach=lambda: M.Reach(m), long=lambda: M.Long(m, "vi_up"),
        olive=lambda: M.olive(m), older=lambda: M.older(m), her=lambda: M.Sleeve(m, "her_", 1, "her"), mine=lambda: M.Sleeve(m, "mer_", 1, "me"), breath=lambda: _breath(m), drip=lambda: _drips(m),
        **{f"d{i}": (lambda i=i: M.Dummy(m, i)) for i in range(5)})
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(5)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False                                   # or the soft sun hangs in the shop glass like a white dome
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


def _breath(m):
    """Her breath on the glass: a soft round patch that comes and goes."""
    import vitrine as M
    return M.E.Puffs("vi_breath", 3, True)


def _drips(m):
    """Drops that fall from the bars into the dark."""
    import vitrine as M
    return M.E.Specks("vi_drip", 9, M.V.emit("vi_dripm", (0.62, 0.74, 0.80), 0.9)[0], 0.0042, 5, 0.6)


def calm():
    import bpy
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"


def fill(st, k, p, q, size, e, col):
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    from mathutils import Matrix
    li.matrix_world = Matrix.Translation(p) @ (q - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()


WORD = dict(mon="ALIVE", tue="BELOW", wed="LEAVE")


def animate(st, f):
    import birch as BI
    import numpy as np
    import vitrine as M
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
    away = dict(shop=off_, far=off_, card=off_, fog=lambda q: q.set(), damp=lambda q: q.set(), reach=off_, long=lambda q: q.set(), olive=lambda q: q.hide(), older=lambda q: q.hide(), her=lambda q: q.place(), mine=lambda q: q.place(),
                breath=lambda q: q.hide(), drip=lambda q: q.set(None), **{f"d{i}": off_ for i in range(5)})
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
    mix = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k    # noqa: E731

    # sun, exposure, sky low, sky high, the big soft light and its colour, the lamp in the window and its colour
    DAYS = dict(mon=(1.6, 0.80, (0.46, 0.56, 0.64), (0.30, 0.40, 0.50), 70, (0.86, 0.94, 1.0), 16, (1.0, 0.80, 0.55)),
                tue=(1.2, 0.76, (0.36, 0.48, 0.60), (0.22, 0.33, 0.47), 56, (0.72, 0.87, 1.0), 19, (1.0, 0.74, 0.46)),
                wed=(1.3, 0.78, (0.50, 0.56, 0.54), (0.36, 0.43, 0.43), 60, (0.90, 1.0, 0.90), 13, (1.0, 0.84, 0.60)),
                thu=(0.7, 0.72, (0.30, 0.41, 0.50), (0.17, 0.26, 0.37), 46, (0.70, 0.90, 1.0), 9, (1.0, 0.78, 0.52)),
                night=(0.12, 0.62, (0.020, 0.034, 0.060), (0.008, 0.016, 0.034), 7, (0.46, 0.68, 1.0), 0.6, (1.0, 0.72, 0.42)))

    def light(a, b=None, k=0.0, big=1.0, lamp=1.0, ex=0.0):
        """The light of a day; b, k: on its way to another."""
        p = tuple(mix(x, y, k) for x, y in zip(DAYS[a], DAYS[b])) if b else DAYS[a]
        st.sky(p[2], p[3], 1.0), BI.mist(p[2])
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = p[0], (0.85, 0.93, 1.0), 0.35
        st.sun.matrix_world = V3((0.25, 0.70, -0.66)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, st.sc.view_settings.exposure = 1.0, p[1] + ex
        F(0, (-1.2, -2.2, 3.2), (0, 0.2, 1.2), 1.6, p[4] * big, p[5]), F(1, (0.0, 0.30, 2.42), (0, 0.33, 1.0), 1.1, 1.25 * p[6] * lamp, p[7])

    def street(gap=False, card=True):
        need("shop").set(True, gap), need("far").set(True)
        if card:
            need("card").set(True, t)

    def five(day=None, a=None, k=0.0, nod=0.0, only=range(5)):
        """The mannequins. day: whose letters they hold (None: their arms hang down); a, k: on the way there from another day."""
        for i in range(5):
            if i in only:
                l_ = (WORD[a][i], WORD[day][i], k) if a else (WORD[day][i],) if day else ("A",)
                need(f"d{i}").set(True, bool(day), l_, 0.05 * S(3 * i + 1), 0.010 * S(9 * i), 0.0, nod * (1 + 0.12 * S(5 * i)), 0.10 * S(2.3 * i) * min(1.0, nod * 3))

    def written(day, k=1.4, on=1.0, glow=0.10):
        need("fog").set(WORD[day], on, k, glow)

    def thursday(twitch=0.0, damp=1.0, wiped=(), wide=0.10):
        five(None, nod=0.40), need("reach").set(True, "OLIVE", t, twitch), need("damp").set(damp, wiped, wide)
    avenue = lambda e=1.0: F(4, (2.0, -4.0, 7.5), (0.0, -11.0, 2.0), 6.0, 1500 * e, (0.84, 0.93, 1.0))    # noqa: E731  daylight on the houses opposite
    pinch = lambda a, d=0.34: max(0.0, S(PI * min(1.0, max(0.0, (t - a) / d)))) ** 2    # noqa: E731
    hero, wide = V3((0, HY, 1.35)), 2.0

    # ------------------------------------------------------------ the row of hands; the nights before
    if w == "hook":
        n0 = T("moves") - 0.10
        dark = max(max(0.0, 1 - abs(t - a) / 0.20) for a in (n0 + 0.18, n0 + 0.86, n0 + 1.50))
        dark = dark * dark * (3 - 2 * dark)
        day = "thu" if t < n0 + 0.18 else "wed" if t < n0 + 0.86 else "tue" if t < n0 + 1.50 else "mon"
        light(day, "night", dark)
        F(2, (-1.9, -1.9, 2.9), (0, 0.2, 1.3), 0.4, 16 * dark, (1.0, 0.62, 0.30))
        street(gap=day == "thu")
        if day == "thu":
            thursday(damp=1.0 - 0.6 * dark, twitch=pinch(0.62, 0.42))
        else:                                                   # the hands go from one day's letters to the other's while it is dark
            a, b, tn = dict(wed=("wed", "tue", n0 + 0.86), tue=("tue", "mon", n0 + 1.50), mon=("tue", "mon", n0 + 1.50))[day]
            five(b, a, ease(t, tn - 0.17, tn + 0.17), nod=dict(wed=0.24, tue=0.12, mon=0.0)[day])
        hero, wide = V3((-0.5 * (1 - ease(u, 0, 1.1)), HY, 1.42)), 2.4

    elif w == "front":
        light("mon", ex=-0.04)
        street(), five("mon")
        hero, wide = V3((-0.62, 0.05, 2.07)), 3.0

    # ------------------------------------------------------------ my sister
    elif w == "sister":
        light("mon", big=0.7, ex=0.10)
        avenue(), need("shop").set(True), need("far").set(True), five("mon", only=(0, 1, 3, 4))
        o, me = need("olive"), need("older")
        q = ease(t, T("talking") - 0.30, T("talking") + 0.15)    # she shows me what the hand says
        hd = None
        if q > 0:
            hd = G(V3((0.235, -0.36, 0.700 + 0.105 * q)), V3((0.02, 0.10, 1)), V3((0.05, 1, 0)))
            o.g.hands[0].sign("rest", "A", q)
        o.stand(0.05, -0.34, PI, nod=-0.30 + 0.16 * q, head=-0.10 + 0.10 * q, hands=(hd, None), hint=(0.40, 0.25, -0.8), face=dict(lids=1.0 * (1 - blink(1.0)), smile=0.20 + 0.45 * q, gaze=(0, 14 - 10 * q)))
        me.stand(0.52, -0.80, PI + 0.30, nod=-0.05, head=-0.25 * q, face=dict(lids=0.92 * (1 - blink(2.3)), smile=0.10, gaze=(-10 * q, 4)))
        F(2, (0.30, 0.50, 1.75), (0.08, -0.40, 0.92), 0.5, 7.5, (1.0, 0.86, 0.66))
        hero, wide = V3((0.05, -0.40, 0.93)), 1.6

    elif w in ("deaf", "talk", "fast"):
        light("mon", big=1.0, ex=0.04)
        street(), five("mon")
        o, me = need("olive"), need("older")
        X, Y = -0.17, -1.10
        ln = 0.10 * S(1.3 * t)
        if w == "deaf":                                         # she turns round to me
            q = ease(u, 0.05, 0.75)
            o.stand(X, Y, PI - (PI - 0.95) * q, nod=-0.04, head=0.18 * (1 - q) - 0.06, face=dict(lids=0.86 * (1 - blink(0.4)), smile=0.30 + 0.40 * q, gaze=(0, 6)))
            F(2, (0.55, -2.2, 1.5), (X, Y, 0.9), 0.5, 11, (1.0, 0.88, 0.72))
        elif w == "talk":
            q = ease(u, 0.0, 0.45)
            o.g.hands[0].sign("rest", "love", q), me.g.hands[1].sign("rest", "love", ease(u, 0.35, 0.85))
            k = ease(u, 0.35, 0.85)
            HO = G(V3((0.045, Y - 0.115, 0.560 + 0.175 * q + 0.006 * S(5 * t))), V3((0.10, -0.06, 1)), V3((0.95, -0.55, 0.0)))
            HM = G(V3((0.250, Y - 0.125, 0.560 + 0.185 * k + 0.006 * S(5 * t + 1))), V3((-0.08, -0.06, 1)), V3((-0.95, -0.55, 0.0)))
            o.stand(X, Y, 1.25, nod=-0.10, head=-0.05, hands=(HO, None), hint=(0.4, 0.35, -0.8), face=dict(lids=0.86 * (1 - blink(0.2)), smile=0.70, gaze=(0, 8)))
            me.stand(0.47, Y - 0.02, -1.20, nod=0.18, head=0.05, hands=(None, HM), hint=(0.4, 0.35, -0.8), face=dict(lids=0.86 * (1 - blink(1.7)), smile=0.60, gaze=(0, -10)))
            F(2, (0.1, -2.3, 1.5), (0.12, Y, 0.85), 0.6, 12, (1.0, 0.88, 0.72))
        else:                                                   # much too fast for me
            q = (t - T("faster") + 0.55) / 0.235
            i = int(max(0, min(9, math.floor(q))))
            W2 = "OLIVEOLIVE"
            o.g.hands[0].sign(W2[max(0, i - 1)], W2[i], ease(q - i, 0.0, 0.55) if i or q > 0 else 0.0)
            HO = G(V3((0.030 + 0.004 * i, Y - 0.200, 0.735 + 0.006 * S(17 * t))), V3((0.03, 0.0, 1)), V3((0.62, -0.78, 0.0)))
            o.stand(X, Y, 0.80, nod=-0.06, head=-0.02, tilt=0.06 * S(2 * t), hands=(HO, None), hint=(0.35, 0.35, -0.8), face=dict(lids=0.86 * (1 - blink(0.9)), smile=0.74, gaze=(0, 7)))
            F(2, (0.55, -2.1, 1.6), (X, Y, 0.85), 0.5, 11, (1.0, 0.88, 0.72))
        hero, wide = V3((X, Y - 0.10, 0.88)), 2.0

    # ------------------------------------------------------------ Monday
    elif w == "monday":
        light("mon")
        street(), five("mon")
        hero, wide = V3((0, HY, 1.35)), 2.4

    elif w == "spell":
        light("mon")
        street(card=False), five("mon")
        ms = [T(f"m{i}") for i in range(1, 6)]
        LN = 0.62
        need("fog").set("ALIVE", tuple(ease(t, a - 0.42, a - 0.06) for a in ms), tuple(min(1.0, max(0.0, (t - a) / LN)) + 0.4 * ease(t, a + LN, a + LN + 1.8) for a in ms))
        fo, h = need("fog"), need("her")
        h.sign("point")
        p = None
        for i, a in enumerate(ms):                              # where her finger is: on a letter, or on its way to the next
            s0 = fo.at(i, "ALIVE"[i], 0.0)
            if t < a:
                q0 = fo.at(i - 1, "ALIVE"[i - 1], 1.0) if i else s0 + V3((0.10, -0.16, -0.16))
                b = ms[i - 1] + LN if i else t0
                k = ease(t, b, a - 0.02)
                p = q0.lerp(s0, k) + V3((0, -0.050 * S(PI * k) - (0.0 if i else 0.0), 0))
                break
            if t < a + LN:
                p = fo.at(i, "ALIVE"[i], (t - a) / LN)
                break
        if p is None:
            k = ease(t, ms[4] + LN, ms[4] + LN + 0.6)
            p = fo.at(4, "E", 1.0) + V3((0.10, -0.22, -0.30)) * k
        F_, n_ = V3((-0.30, 0.66, 0.70)).normalized(), V3((-0.10, 0.70, -0.70))
        h.place(M.touch(h.h, p, F_, n_), p + V3((0.215, -0.350, -0.400)), V3((0.5, -0.2, -0.8)), 0.235)
        F(2, (cam.x + 0.5, -1.5, 1.7), (cam.x, 0.1, 1.2), 0.5, 5, (0.95, 0.97, 1.0))
        hero, wide = V3((cam.x, 0.10, 1.25)), 2.2

    elif w in ("alive", "tuesday", "wednesday", "r1", "r2", "r3"):
        day = dict(alive="mon", tuesday="tue", wednesday="wed", r1="mon", r2="tue", r3="wed")[w]
        light(day)
        street(), five(day, nod=dict(mon=0.0, tue=0.12, wed=0.24)[day])
        if w in ("alive", "r1", "r2", "r3"):
            written(day, glow=0.10 + 0.22 * max(0.0, 1 - abs(u - 0.25) / 0.25))
        else:                                                   # one after the other, as fast as she reads
            a = T("below" if day == "tue" else "leave") - 0.32
            written(day, tuple(1.4 * min(1.0, max(0.0, (t - a - 0.085 * i) / 0.42)) for i in range(5)), tuple(ease(t, a - 0.45 + 0.06 * i, a - 0.10 + 0.06 * i) for i in range(5)))
        hero, wide = V3((0, HY - 0.08, 1.25)), 2.6

    # ------------------------------------------------------------ the grate
    elif w in ("grate", "below"):
        light("tue", big=1.0)
        street(), five("tue", nod=0.12), written("tue")
        o, me = need("olive"), need("older")
        k = ease(t, T("grate") - 0.10, T("grate") + 0.60)
        o.stand(-0.20, -0.54, PI, nod=-0.18 + 0.62 * k, head=0.04, face=dict(lids=0.86, smile=0.3))
        me.stand(0.36, -0.58, PI + 0.12, nod=-0.05 + 0.55 * k, head=0.05, face=dict(lids=0.86, smile=0.1))
        if w == "grate":
            F(2, (0.9, -1.9, 2.2), (0.1, -0.5, 0.0), 0.8, 10, (0.90, 0.96, 1.0))
            hero, wide = V3((0.10, -0.45, 0.9 * (1 - ease(t, T("grate") - 0.2, T("grate") + 0.3)))), 2.6
        else:
            st.sc.view_settings.exposure += 0.45
            F(2, (-0.5, -0.1, -1.7), (0.05, -0.55, 0.2), 0.7, 30.0, (0.56, 0.80, 0.86)), F(3, (0.55, -0.35, -1.3), (0.10, -0.6, 0.9), 0.5, 18.0, (1.0, 0.80, 0.58))
            hero, wide = V3((0.05, -0.55, 0.25)), 2.0

    elif w == "yell":
        light("tue", ex=0.30)
        street(), five("tue", nod=0.12)
        me = need("older")
        q = ease(t, T("yelled") - 0.05, T("yelled") + 0.20) * (1 - ease(t, T("nothing") - 1.15, T("nothing") - 0.75))
        Y, Z, a = -1.32, -0.44, 0.36
        jaw = q * (0.42 + 0.22 * S(13 * t) + 0.12 * S(29 * t))
        MM = tr((0.20, Y, Z)) @ rot(PI, 4, "Z") @ rot(a, 4, "X") @ Matrix.Scale(0.86, 4)
        nod = 0.46
        hs = []
        for s in (1, -1):                                        # both hands round the mouth
            p, r = MM @ V3((-s * 0.122, -0.185, 1.178)), MM.to_3x3().normalized()
            hs.append(G(p, r @ V3((s * 0.16, -0.25, 0.96)), r @ V3((s * 0.90, 0.38, 0.05))))
            me.g.hands[0 if s == 1 else 1].sign("rest")
        me.stand(0.20, Y, PI, Z, nod=nod, hands=tuple(hs), hint=(0.8, 0.1, -0.6), lean=a, face=dict(lids=0.95 * (1 - blink(0.6)), smile=0.0, jaw=max(0.0, jaw), gaze=(0, -6)))
        F(2, (0.0, -0.20, -0.9), (0.19, -0.90, 0.46), 0.4, 15, (0.66, 0.86, 0.92)), F(3, (0.75, -0.40, 0.45), (0.19, -0.90, 0.46), 0.4, 6.0, (1.0, 0.84, 0.62))
        hero, wide = V3((0.19, -0.90, 0.46)), 1.8

    elif w == "nothing":
        light("tue", ex=0.12)
        street()
        n = 9
        P = np.full((n, 3), (0.0, 0.0, -300.0))
        for i in range(n):                                       # drops from the bars, one now and then
            v = u - 0.25 - 0.21 * i
            if v > 0:
                P[i] = (-0.32 + 0.08 * ((i * 5) % 9) + 0.004, -0.30 - 0.06 * ((i * 7) % 8), -0.045 - 4.2 * v * v)
        need("drip").set(P, 0.0)
        hero, wide = V3((0.16, -0.50, 0.0)), 1.8

    # ------------------------------------------------------------ she asks; it answers
    elif w in ("ask", "name"):
        light("tue", ex=0.02), avenue(0.8)
        need("shop").set(True), need("far").set(True)
        o = need("olive")
        Y, Z, a = -1.20, -0.36, 0.30
        up = ease(t, T("hand") - 0.28, T("hand") + 1.10)         # from the dark up through the gap
        # what her hand does: (from, shape, wrist, fingers, palm)
        HP = V3((0.300, -0.705, 0.350))
        wv = 0.34 * S(9.0 * (t - T("asked"))) * ease(t, T("asked") - 0.25, T("asked")) * (1 - ease(t, T("asked") + 0.95, T("asked") + 1.15))
        N0 = T("name") + 0.02
        keys = [(t0 - 9, "open"), (T("exactly") - 0.10, "fist"), (T("exactly") + 0.72, "love"), (T("exactly") + 1.45, "open"), (N0, "O"), (N0 + 0.50, "L"), (N0 + 0.98, "I"), (N0 + 1.46, "V"), (N0 + 1.94, "E")]

        def shape(at):
            i = max(j for j, (b, _) in enumerate(keys) if at >= b)
            return (keys[max(0, i - 1)][1], keys[i][1], ease(at, keys[i][0], keys[i][0] + 0.24))
        o.g.hands[0].sign(*shape(t))
        lift = 0.012 * S(3.1 * t)
        HO = G(HP + V3((0, 0, lift)), V3((wv + 0.02, 0.10, 1)), V3((0.0, 1, -0.10)))
        joy = ease(t, T("game") - 0.3, T("game") + 0.2) if w == "name" else 0.0
        awe = up * (1 - joy)
        o.stand(0.09, Y, PI, Z, nod=0.16 + 0.10 * up * (1 - joy), head=-0.04 + 0.06 * S(1.1 * t), tilt=0.05 * joy * S(2.4 * t), hands=(HO, None), hint=(0.45, 0.2, -0.8), lean=a,
                face=dict(lids=(0.86 + 0.22 * awe) * (1 - blink(0.8)), smile=0.45 - 0.35 * awe + 0.35 * joy, jaw=0.10 * awe, gaze=(4 - 8 * up, -10)))
        if up > 0:
            l_ = need("long")
            q = T("hand") + 1.05
            l_.h.sign(*(("B", "rest", ease(t, q, q + 0.35)) if t < T("exactly") - 0.45 else shape(t - 0.34)))
            z = -0.62 + (0.62 + 0.275) * up
            x = 0.158 - 0.075 * ease(up, 0.80, 1.0)
            wob = 0.10 * S(2.1 * t) * ease(up, 0.9, 1.0)
            MH = G(V3((x, -0.505, z)), V3((0.02 + 0.10 * wob, 0.02, 1)), V3((-0.05 + wob, 1, 0)))
            l_.set(MH, (0.160, -0.505, z - 1.25), (0.160, -0.500, z - 0.42))
        F(2, (0.50, -0.02, 1.35), (0.10, -0.95, 0.60), 0.45, 8.5, (1.0, 0.88, 0.72)), F(3, (-0.45, -0.30, 0.75), (0.10, -0.52, 0.32), 0.35, 3.2, (0.62, 0.86, 1.0))
        hero, wide = V3((0.16, -0.62, 0.42)) if up > 0.5 else V3((0.15, -0.90, 0.55)), 2.4

    # ------------------------------------------------------------ a warning
    elif w == "warn":
        light("wed", ex=-0.10)
        street(), five("wed", nod=0.24 + 0.34 * ease(t, T("warning") - 0.55, T("warning") + 0.75))
        F(2, (0.7, -1.2, 0.5), (0, 0.5, 1.6), 0.6, 6.0, (0.74, 0.92, 1.0))
        hero, wide = V3((0, 0.50, 1.62)), 2.2

    # ------------------------------------------------------------ Thursday
    elif w in ("today", "letgo"):
        light("thu")
        street(gap=True), thursday()
        o, me = need("olive"), need("older")
        g = ease(t, T("letgo") + 0.02, T("letgo") + 0.42) if w == "letgo" else 0.0
        P = V3((0.072, -1.335, 0.470))                           # where we hold hands
        me.g.hands[1].sign("rest", "fist", 0.52 - 0.34 * ease(g, 0.3, 1.0))
        o.g.hands[0].sign("rest", "fist", 0.45 - 0.40 * g)
        HM = G(P + V3((0.030, 0.0, 0.056)), V3((-0.42, 0.12, -0.90)), V3((-0.80, -0.30, 0.34)))
        HO = G(P + V3((-0.036, 0.004, 0.034)) + V3((-0.050, 0.10, 0.085)) * g + V3((0, 0, -0.05 * S(PI * g))), V3((0.55 - 0.30 * g, 0.10 + 0.55 * g, -0.82 + 0.5 * g)), V3((0.80, -0.10, 0.52 - 0.6 * g)))
        go = ease(t, T("letgo") + 0.30, T("letgo") + 1.20) if w == "letgo" else 0.0
        o.stand(-0.17, -1.30 + 0.22 * go, PI, nod=-0.20, head=0.02 + 0.10 * go, hands=(HO, None), hint=(0.35, 0.5, -0.7), step=0.31 * go if go > 0 else None, face=dict(lids=1.0, smile=0.0))
        me.stand(0.32, -1.34, PI, nod=-0.05 + 0.18 * g, head=0.42 * ease(g, 0.4, 1.0), hands=(None, HM), hint=(0.35, 0.5, -0.7), face=dict(lids=0.9, smile=0.0))
        F(2, (0.3, -3.2, 2.0), (0.05, -1.3, 0.6), 0.7, 13 if w == "letgo" else 9, (0.80, 0.93, 1.0))
        hero, wide = (V3((0, HY, 1.40)), 3.0) if w == "today" else (V3((-0.05, -1.36, 0.62)), 1.7)

    elif w == "first":
        light("thu", ex=0.04)
        street(gap=True, card=False), thursday()
        F(2, (cam.x + 0.10, cam.y - 0.35, 1.72), (-0.655, 0.205, 1.42), 0.30, 2.6, (0.86, 0.95, 1.0)), F(3, (-0.95, 0.10, 1.75), (-0.655, 0.205, 1.42), 0.2, 1.6, (1.0, 0.76, 0.48))
        hero, wide = V3((-0.655, 0.185, 1.43)), 1.5

    elif w == "those":
        light("thu", ex=0.06)
        a = t0 + 0.04
        K = ((a, (-0.52, 1.03)), (a + 0.32, (0.66, 1.10)), (a + 0.46, (0.62, 0.80)), (a + 0.78, (-0.60, 0.74)), (a + 0.90, (-0.56, 0.50)), (a + 1.20, (0.78, 0.50)))
        pt = lambda s: path(s, *K)    # noqa: E731
        done = [pt(a + 0.03 * i) for i in range(int(max(0, min(1.20, t - a)) / 0.03) + 1)] + ([pt(min(t, a + 1.20))] if t > a else [])
        street(gap=True, card=False), thursday(wiped=(done,) if t > a else (), wide=0.150)
        if t < a + 1.34:                                         # my sleeve
            x, z = pt(t)
            k = 1.0
            o_ = ease(t, a + 1.10, a + 1.34)
            q = need("mine")
            q.sign("open")
            p = V3((x, -0.040, z)) + V3((0.30, -0.30, -0.25)) * (1 - k) + V3((0.55, -0.30, -0.25)) * o_
            q.place(G(p - V3((-0.035, 0.0, 0.085)), V3((-0.36, 0.03, 0.93)), V3((0.06, 1, 0.02))), p + V3((0.34, -0.46, -0.62)), V3((0.6, -0.3, -0.7)), 0.44)
        F(2, (0.0, -1.0, 2.0), (0, 0.2, 0.7), 0.6, 9, (0.84, 0.95, 1.0)), F(3, (0.0, 0.70, 1.0), (0, 0.18, 0.15), 0.4, 2.2, (0.60, 0.86, 0.90))
        hero, wide = V3((0, 0.19, 0.95 - 0.55 * ease(t, T("arent"), T("hands")))), 2.6

    else:                                                        # and here it begins again
        light("thu")
        street(gap=True), thursday(twitch=pinch(t0 + 0.30, 0.46))
        hero, wide = V3((-0.5 * ease(u, 0.4, 1.3), HY, 1.42)), 2.4
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide * 1.5
    d.focus_distance = focus(st, f)


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


def movers(st):
    import bpy
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    ok = lambda obs: [o for o in obs if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(olive=ok(g["olive"].objs()), older=ok(g["older"].objs()), her=ok(g["her"].objs()), mine=ok(g["mine"].objs()), long=ok(g["long"].objs()), **{f"g{i}": ok(q.objs()) for i, q in enumerate(g["reach"].q)},
                **{f"d{i}": ok(g[f"d{i}"].objs()) for i in range(5)}), ("vi_fog", "vi_damp", "vi_breath", "vi_drip", "vi_grime", "vi_drops", "vi_pane", "vi_door_p")


PAIRS = (("olive", "older"), ("olive", "long"), ("g0", "d0"), ("g1", "d1"), ("g2", "d2"), ("g3", "d3"), ("g4", "d4"), ("g0", "g1"), ("g1", "g2"), ("g2", "g3"), ("g3", "g4"), ("d0", "d1"), ("d1", "d2"), ("d2", "d3"), ("d3", "d4"))
BLACK = []

CAPS = [("h1-0.06", "tip_e", 1600)]

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


STREET = lambda a, b, v=0.20, start=0.0, **k: ("street80", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
TUBE = lambda a, b, v=0.07, start=0.0, **k: ("tube80", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
UNDER = lambda a, b, v=0.24, start=0.0, **k: ("under80", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731

MIX = [
    # three nights in two seconds
    STREET("0", "a2-0.20", 0.18), TUBE("0", "a2-0.20", 0.10), one("vibes80", "0+0.02", 6.6, 0.24, 0.02, fade=0.6), one("shape80a", "0+0.62", 0.75, 0.46, 0.02),
    *[one("dayoff80", f"moves{-0.10 + a:+.3f}", 0.55, 0.36, 0.02, fade=0.1) for a in (0.08, 0.76, 1.40)], *[one(n, f"moves{-0.10 + a:+.3f}", 1.0, 0.62, 0.02) for n, a in (("joints80a", 0.03), ("joints80b", 0.71), ("joints80c", 1.35))],
    # nine years
    STREET("a2-0.20", "b1-0.20", 0.26, 4.0), TUBE("a2-0.20", "b1-0.20", 0.05, 3.0),
    # she sees it before I do; when she reads, the street is gone
    STREET("b1-0.20", "talking-0.45", 0.10, 9.0, lp=1300), one("shape80b", "talking-0.25", 0.6, 0.20, 0.02, lp=3200), STREET("talking-0.45", "c1-0.55", 0.17, 1.0), one("vibes80", "b2-0.24", 6.4, 0.26, 0.0, start=7.53, fade=0.5),
    one("mask_cloth", "olive-0.05", 0.9, 0.22, fade=0.3), one("mask_cloth", "wetalk-0.10", 0.8, 0.18, fade=0.3),
    # Monday, letter by letter
    STREET("c1-0.55", "c3-0.20", 0.11, 3.0), TUBE("c1-0.55", "c3-0.20", 0.07, 5.0),
    *[one("mist80", f"m{i}-0.52", 0.75, 0.30, 0.03) for i in range(1, 6)], *[one(f"write80{c}", f"m{i}+0.00", 0.75, 0.42, 0.02, fade=0.1) for i, c in enumerate("alive", 1)],
    STREET("c3-0.20", "d1-0.20", 0.14, 6.0), TUBE("c3-0.20", "d1-0.20", 0.08, 1.0), one("joints80b", "c3+0.08", 0.9, 0.30, 0.02),
    # Tuesday
    STREET("d1-0.20", "grate-0.45", 0.12, 8.0), TUBE("d1-0.20", "d2-0.30", 0.09, 4.0), one("dayoff80", "d1-0.18", 0.5, 0.26, 0.02, fade=0.1), one("joints80c", "d1-0.10", 1.0, 0.42, 0.02), one("quick80a", "below-0.34", 1.1, 0.46, 0.02, fade=0.2),
    # we were standing on it
    UNDER("grate-0.45", "standing-0.42", 0.14, 2.0), UNDER("standing-0.42", "nothing-0.31", 0.36, 0.0, fadein=0.12), one("boot80a", "standing+0.52", 0.55, 0.28, 0.02, lp=1800), one("boot80b", "standing+1.05", 0.55, 0.24, 0.02, lp=1800),
    # nothing
    UNDER("nothing-0.31", "e2-0.25", 0.46, 3.2), STREET("nothing-0.31", "e2-0.25", 0.05, 2.0, lp=1200),
    # she asks with her hands
    STREET("e2-0.25", "hand-0.40", 0.10, 9.5, lp=2600), UNDER("e2-0.25", "e4-0.30", 0.18, 5.0), one("comes80", "hand-0.30", 3.2, 0.66, 0.05, fade=0.5), one("shape80a", "exactly+0.24", 0.7, 0.60, 0.02), one("shape80b", "exactly+1.06", 0.7, 0.60, 0.02),
    one("shape80a", "exactly+1.79", 0.7, 0.44, 0.02),
    STREET("e4-0.30", "f1-0.30", 0.09, 0.5, lp=2600), UNDER("e4-0.30", "f1-0.30", 0.14, 1.0), one("vibes80", "e4-0.28", 5.0, 0.22, 0.02, start=0.0, fade=0.4),
    *[one("shape80b" if i % 2 else "shape80a", f"name{0.36 + a:+.3f}", 0.55, 0.52, 0.02, fade=0.12) for i, a in enumerate((0.02, 0.50, 0.98, 1.46, 1.94))],
    # Wednesday
    STREET("f1-0.30", "r1-0.12", 0.12, 5.0), TUBE("f1-0.30", "r1-0.12", 0.10, 6.0), one("dayoff80", "f1-0.24", 0.5, 0.26, 0.02, fade=0.1), one("joints80a", "f1-0.14", 1.0, 0.56, 0.02), one("quick80b", "leave-0.34", 1.1, 0.46, 0.02, fade=0.2),
    TUBE("r1-0.12", "f3-0.25", 0.12, 2.0), *[one(n, f"{m}-0.10", 0.95, 0.60, 0.02) for n, m in (("joints80b", "r1"), ("joints80c", "r2"), ("joints80a", "r3"))],
    # they were warning us
    TUBE("f3-0.25", "g1-0.25", 0.13, 5.0), UNDER("f3-0.25", "g1-0.25", 0.16, 6.0), one("keen_far", "warning-0.70", 2.4, 0.13, fade=1.0, lp=900),
    # Thursday
    STREET("g1-0.25", "letgo-0.45", 0.17, 2.0), one("vibes80", "g1-0.24", 5.3, 0.16, 0.0, start=7.53, fade=0.5, lp=2400),
    STREET("letgo-0.45", "g3-0.25", 0.07, 8.0, lp=1100), one("slip80", "letgo-0.02", 0.75, 0.62, 0.03), one("boot80a", "letgo+0.42", 0.55, 0.50, 0.02), one("boot80b", "letgo+1.02", 0.55, 0.50, 0.02),
    TUBE("g3-0.25", "h1-0.20", 0.13, 0.0), one("shape80b", "g3-0.10", 0.7, 0.30, 0.02), one("shape80a", "isnt+0.30", 0.7, 0.58, 0.02),
    # and those aren't theirs
    TUBE("h1-0.20", "end", 0.09, 3.0), STREET("h1-0.20", "end", 0.12, 4.0), one("wipe80", "h1-0.16", 1.9, 0.56, 0.02, fade=0.3), one("arms80", "hands-0.95", 2.7, 0.60, 0.0, fade=0.9), UNDER("arent", "tip-0.02", 0.20, 0.0, fadein=0.4),
]
SOUND = dict(drone=[("0", 0.14), ("a2", 0.10), ("b1-0.2", 0.06), ("talking", 0.18), ("b2-0.2", 0.03), ("c1-0.5", 0.10), ("c3-0.1", 0.30), ("d1", 0.18), ("below", 0.40), ("grate-0.4", 0.24), ("standing", 0.46), ("nothing-0.3", 0.52), ("e2-0.2", 0.16),
                    ("hand-0.1", 0.44), ("e4-0.2", 0.06), ("f1-0.2", 0.22), ("leave", 0.44), ("r1", 0.36), ("f3-0.2", 0.44), ("warning", 0.58), ("g1-0.2", 0.10), ("letgo-0.2", 0.36), ("g3", 0.50), ("those", 0.62), ("tip", 0.20)],
             booms=[("alive+0.02", 0.20), ("below+0.04", 0.24), ("hand+0.95", 0.20), ("leave+0.02", 0.26), ("warning+0.05", 0.22), ("isnt+0.30", 0.26), ("hands+0.02", 0.34)], heart=[("standing", "e2-0.3"), ("letgo", "h1-0.1")], sting=[])
EP = dict(
    slug="thursday", look="vitrine", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=[],
    spoken={},
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="Every night, somebody moves the hands in this window.", pre=0.45, post=0.35, marks={"night": "night", "moves": "moves", "window": "window"}),
        dict(id="a2", text="The store's been closed for nine years.", post=0.60, marks={"closed": "closed"}),
        dict(id="b1", text="My sister says that's not moving. ... That's talking.", post=0.50, marks={"sister": "sister", "talking": "talking"}),
        dict(id="b2", text="Olive's deaf. ... We talk with our hands. ... And she reads a lot faster than I do.", post=0.70, marks={"olive": "Olive's", "wetalk": "We", "faster": "faster"}),
        dict(id="c1", text="Monday.", post=0.35, marks={"monday": "Monday"}),
        dict(id="c2", text="A. ... L. ... I. ... V. ... E.", post=0.55, marks={"m1": "A", "m2": "L", "m3": "I", "m4": "V", "m5": "E"}),
        dict(id="c3", text="Alive.", post=0.90, marks={"alive": "Alive"}),
        dict(id="d1", gain=2.05, text="Tuesday. ... Below.", post=0.75, marks={"tuesday": "Tuesday", "below": "Below"}),
        dict(id="d2", text="There's a grate, right under that window. ... We were standing on it.", post=0.75, marks={"grate": "grate", "standing": "standing"}),
        dict(id="e1", text="I yelled, is somebody down there? ... Nothing.", post=0.55, marks={"yelled": "yelled", "nothing": "Nothing"}),
        dict(id="e2", text="So Olive asked with her hands.", post=1.30, marks={"asked": "asked"}),
        dict(id="e3", text="And a hand came up. ... And did exactly what hers did.", post=0.70, marks={"hand": "hand", "exactly": "exactly"}),
        dict(id="e4", text="She thought it was a game. ... So she taught it her name.", post=1.60, marks={"game": "game", "name": "name"}),
        dict(id="f1", text="Wednesday. ... Leave.", post=0.80, marks={"wednesday": "Wednesday", "leave": "Leave"}),
        dict(id="f2", text="Alive. ... Below. ... Leave.", post=0.70, marks={"r1": "Alive", "r2": "Below", "r3": "Leave"}),
        dict(id="f3", text="They weren't asking for help. ... They were warning us.", post=0.85, marks={"help": "help", "warning": "warning"}),
        dict(id="g1", text="And today, it says Alive again.", post=0.70, marks={"today": "today", "again": "again"}),
        dict(id="g2", text="That's what I thought. ... But Olive let go of my hand.", post=0.80, marks={"thought": "thought", "letgo": "let"}),
        dict(id="g3", text="That first letter isn't an A.", post=1.10, marks={"first": "first", "isnt": "isn't"}),
        dict(id="h1", text="And those aren't the mannequins' hands.", post=0.30, marks={"those": "those", "arent": "aren't", "hands": "hands"}),
        dict(id="tip", hold=1.3),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
