"""Nightmare Minutes EP96, told: a line of small hoofprints over every roof of a snowed-in seaside town. Every roof but ours. No gore, nobody is touched, nobody is hurt.
Rule for the pictures: terracotta red belongs to the thing on our roof. All the other roofs are white."""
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
    return (p, y + 360 if y < -60 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            k = ease(t, a, b)
            return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return keys[-1][1]


SHOTS = (("0", "a2-0.25", "hook"), ("a2-0.25", "line-0.22", "night"), ("line-0.22", "small-0.22", "line"), ("small-0.22", "upone-0.22", "small"), ("upone-0.22", "down1-0.30", "up"), ("down1-0.30", "b1-0.25", "down"),
         ("b1-0.25", "wide-0.40", "pipe"), ("wide-0.40", "into-0.45", "wide"), ("into-0.45", "back-0.35", "hay"), ("back-0.35", "fine-0.75", "out"), ("fine-0.75", "b2-0.20", "fine"),
         ("b2-0.20", "teacher-0.25", "news"), ("teacher-0.25", "k1-0.15", "roo"), ("k1-0.15", "c1-0.25", "tip"), ("c1-0.25", "street-0.35", "follow"), ("street-0.35", "gate1-0.95", "street"), ("gate1-0.95", "stopped-0.75", "gate"),
         ("stopped-0.75", "c2-0.22", "stopped"), ("c2-0.22", "left-0.30", "stood"), ("left-0.30", "turned-0.45", "weight"), ("turned-0.45", "ran-0.30", "turned"), ("ran-0.30", "m1-0.35", "ran"),
         ("m1-0.35", "k2-0.18", "lucky"), ("k2-0.18", "e1-0.30", "why"), ("e1-0.30", "skip-0.45", "snowed"), ("skip-0.45", "ourroof-0.30", "skip"), ("ourroof-0.30", "f1-0.30", "taken"),
         ("f1-0.30", "gate2-1.00", "came"), ("gate2-1.00", "atme-0.40", "gate2"), ("atme-0.40", "f2-0.25", "atme"), ("f2-0.25", "above-0.30", "no"), ("above-0.30", "eye-0.10", "above"), ("eye-0.10", "eye+1.95", "eye"), ("eye+1.95", "g1-0.10", "flee"),
         ("g1-0.10", "dad-0.35", "warm"), ("dad-0.35", "g2-0.25", "dad"), ("g2-0.25", "h1-0.40", "nochim"), ("h1-0.40", "end", "again"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) - 1e-6 <= t < T(b) - 1e-6:
            return w, T(a), T(b)
    a, b, w = SHOTS[-1]
    return w, T(a), T(b)


FX, WX = 400.0, 460.0
HOOK = ((9.5, -56.0, 19.5), (1.5, -6.0, 3.2), 26)


def _camera():
    from dstage import Clock
    T = Clock(dict(slug="tiptoe"))
    A = dict(
        hook=[("0", *HOOK), ("1", (6.8, -46.5, 14.6), (0.6, -2.5, 4.0), 28)],
        night=[("0", (7.7, -74.6, 1.75), (9.7, -66.4, 1.25), 25), ("1", (7.9, -73.6, 1.55), (9.6, -66.4, 1.35), 26)],
        line=[("0", (9.0, -58.5, 31.0), (9.0, -50.5, 4.0), 27), ("1", (9.0, -50.5, 30.0), (9.0, -42.5, 4.0), 27)],
        small=[("0", (7.02, -7.62, 0.62), (7.15, -7.04, 0.02), 36), ("1", (7.05, -7.55, 0.55), (7.15, -7.04, 0.02), 38)],
        up=[("0", (8.0, -72.6, 1.9), (9.4, -66.3, 2.0), 23), ("upone+0.35", (8.0, -72.6, 2.4), (9.4, -66.3, 2.6), 23), ("over+0.25", (8.0, -71.6, 9.2), (9.4, -63.6, 5.8), 24), ("1", (8.2, -70.2, 10.6), (9.4, -61.2, 5.6), 24)],
        down=[("0", (10.9, -1.7, 3.0), (9.2, -7.6, 2.35), 25), ("1", (10.6, -1.9, 2.2), (9.0, -7.0, 1.0), 25)],
        pipe=[("0", (WX + 0.85, -2.65, 1.15), (WX - 0.05, 0.0, 0.38), 26), ("1", (WX + 0.30, -1.45, 0.56), (WX, 0.0, 0.20), 30)],
        wide=[("0", (WX + 0.004, -0.86, 0.160), (WX, 1.0, 0.152), 50), ("1", (WX + 0.002, -0.74, 0.158), (WX, 1.0, 0.152), 50)],
        hay=[("0", (FX + 2.9, -8.6, 2.5), (FX - 0.05, 0.0, 1.40), 26), ("1", (FX + 2.5, -7.9, 2.3), (FX - 0.05, 0.0, 1.45), 27)],
        out=[("0", (FX + 3.4, 8.3, 2.4), (FX + 0.05, 0.4, 1.35), 26), ("1", (FX + 3.0, 8.7, 2.5), (FX + 0.05, 0.6, 1.30), 26)],
        fine=[("0", (FX, -7.7, 1.60), (FX, 0.0, 1.62), 27), ("1", (FX, -7.7, 1.60), (FX, 0.0, 1.62), 27)],
        news=[("0", (-2.0, -9.0, 1.40), (-1.98, -8.55, 0.98), 26), ("1", (-2.0, -8.97, 1.38), (-1.98, -8.55, 0.98), 28)],
        roo=[("0", (FX + 0.25, -203.3, 1.52), (FX + 0.02, -200.0, 1.62), 24), ("1", (FX + 0.32, -202.9, 1.56), (FX + 0.18, -200.0, 1.70), 26)],
        tip=[("0", (4.55, -9.45, 0.92), (4.60, -7.05, 0.66), 34), ("1", (4.57, -9.30, 0.92), (4.60, -7.05, 0.67), 34)],
        follow=[("0", (1.55, -33.0, 1.22), (4.30, -38.0, 1.95), 22), ("1", (1.55, -29.9, 1.22), (4.30, -34.9, 1.95), 22)],
        street=[("0", (4.4, -43.0, 10.4), (9.2, -31.5, 5.6), 24), ("1", (4.4, -31.0, 10.0), (9.2, -19.5, 5.6), 24)],
        gate=[("0", (5.6, -14.6, 6.8), (5.2, -7.4, 1.4), 24), ("1", (2.1, -12.2, 3.0), (0.6, -6.9, 0.45), 25)],
        stopped=[("0", (0.50, -9.35, 1.25), (0.02, -5.9, 0.55), 26), ("1", (0.40, -8.95, 1.10), (0.02, -6.1, 0.45), 27)],
        stood=[("0", (0.95, -8.75, 0.78), (0.0, -6.75, 0.36), 27), ("1", (0.80, -8.45, 0.70), (0.0, -6.75, 0.32), 28)],
        weight=[("0", (0.30, -7.42, 0.50), (0.0, -6.82, 0.05), 36), ("1", (0.20, -7.36, 0.47), (0.0, -6.82, 0.05), 38)],
        turned=[("0", (0.34, -7.62, 0.74), (0.0, -6.93, 0.04), 32), ("1", (0.40, -7.66, 0.80), (0.0, -6.96, 0.04), 31)],
        ran=[("0", (-0.62, -5.55, 1.95), (0.05, -9.8, 0.25), 24), ("1", (-0.50, -5.20, 2.35), (0.10, -15.5, 0.50), 24)],
        lucky=[("0", (0.85, -3.75, 1.42), (1.95, -7.0, 1.32), 30), ("1", (0.90, -3.95, 1.42), (1.95, -7.0, 1.34), 31)],
        why=[("0", (2.95, -10.2, 0.78), (-0.35, -4.2, 2.72), 20), ("1", (2.85, -9.9, 0.76), (-0.30, -4.2, 2.86), 20)],
        snowed=[("0", (3.4, -66.0, 15.5), (4.6, -44.0, 3.2), 24), ("1", (3.0, -53.0, 13.5), (4.2, -31.0, 3.4), 24)],
        skip=[("0", (-1.4, -13.4, 3.9), (0.15, 1.5, 4.7), 21), ("1", (-1.2, -12.2, 3.9), (0.15, 1.8, 4.9), 21)],
        taken=[("0", (-6.4, -7.4, 10.2), (0.35, 2.4, 5.5), 25), ("1", (-5.6, -7.7, 9.7), (0.30, 2.2, 5.6), 26)],
        came=[("0", (-1.0, -20.0, 6.2), (9.0, -20.6, 6.7), 27), ("1", (-0.4, -17.2, 6.2), (9.0, -17.0, 6.7), 28)],
        gate2=[("0", (3.0, -10.4, 1.25), (0.0, -6.75, 1.12), 30), ("1", (2.75, -10.1, 1.25), (0.0, -6.75, 1.16), 31)],
        atme=[("0", (2.2, -0.35, 3.75), (0.0, -6.85, 1.42), 44), ("1", (2.1, -0.60, 3.68), (0.0, -6.85, 1.62), 74)],
        no=[("0", (1.45, -2.60, 2.55), (0.0, -6.85, 1.88), 92), ("1", (1.45, -2.60, 2.55), (0.0, -6.85, 1.92), 96)],
        above=[("0", (-1.05, -9.35, 1.62), (1.35, 0.0, 3.35), 24), ("above+0.02", (-1.05, -9.30, 1.62), (1.25, 0.0, 3.55), 24), ("1", (-1.05, -9.20, 1.70), (0.35, 1.2, 5.35), 24)],
        eye=[("0", (-1.4, -8.8, 3.3), (0.12, 1.5, 5.05), 24), ("1", (-0.9, -7.2, 3.6), (0.10, 1.5, 5.10), 25)],
        flee=[("0", (2.9, 8.4, 10.9), (0.1, -7.5, 1.6), 23), ("1", (2.9, 8.2, 11.3), (0.1, -9.5, 1.4), 23)],
        warm=[("0", (2.05, 3.30, 3.78), (2.28, 0.4, 3.52), 22), ("1", (2.08, 3.12, 3.76), (2.28, 0.4, 3.54), 23)],
        dad=[("0", (2.30, 0.95, 3.92), (1.22, 3.6, 3.93), 27), ("1", (2.26, 1.08, 3.92), (1.22, 3.6, 3.95), 28)],
        nochim=[("0", (-3.2, -16.6, 5.4), (0.5, 2.5, 6.4), 23), ("1", (-3.9, -15.6, 6.6), (0.4, 2.5, 6.6), 23)],
        again=[("0", (10.4, -61.0, 21.8), (1.8, -8.0, 2.8), 26), ("1", *HOOK)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        n0 = len(out)
        for i, (k, p, q_, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
        for i in range(n0 + 1, len(out)):                       # inside a shot the camera turns the short way round
            k, p, y, *z = out[i]
            out[i] = (k, p, y - 360 * round((y - out[i - 1][2]) / 360), *z)
    return out


def build(st):
    import bpy
    import numpy as np
    import rime as M
    import birch as BI
    import nstage
    import skogs as SK
    import wadi as WD
    from mathutils import Matrix, Vector as V3
    import aframe as AF
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 4200
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as it is seen, and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats2(M.mats())
    st.got = {}

    def world():
        e = M.H.empty("w96", None)
        M.land(m, e)
        st.chim = M.town(m, e)
        return e

    def seated(p, jean):
        SK.benchlegs(p, m, jean)
        return p
    st.make = dict(
        town=world, home=lambda: M.Home(m, M.H.empty("h96", None)), guest=lambda: M.Guest(m, M.H.empty("g96", None)), room=lambda: M.Room(m, M.H.empty("r96", None), sc),
        field=lambda: M.Field(m, M.H.empty("f96", None)), school=lambda: M.School(m), paper=lambda: M.Paper(m),
        hoofs=lambda: M.Hoofs(m, 330), dent=lambda: M.Dent(m), walker=lambda: M.Walker(m), tracks=lambda: AF.Tracks(dict(m, af_print=m["ri_print"]), 90),
        me=lambda: M.me_(m), sis=lambda: M.sis_(m), men=lambda: seated(M.men_(m), "ri_pyj"), sisn=lambda: seated(M.sisn_(m), "ri_pyjv"),
        post=lambda: M.post_(m), dad=lambda: M.dad_(m), miss=lambda: M.miss_(m), mug=lambda: M.mug_(m), lol=lambda: [M.lolly(m, f"rg_lol{i}") for i in range(2)],
        arm=lambda: WD.Sleeve("ri_arm", dict(m, boyskin=m["ri_mitt"], nnail=m["ri_mitt"], pyj=m["ri_green"], pyja=m["ri_green"], band_=m["ri_greend"]), 1),
        smoke=lambda: M.Smoke(m, st.chim), snow=lambda: M.Snowing(m), pow=lambda: M.BA.Flocks("ri_pow", 260, m["ri_flake"], 0.018, 8), puffs=lambda: M.E.Puffs("ri_puf", 12, True))
    st.route = M.route()
    st.rng = np.random.default_rng(12).random((260, 4))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in st.area:
        q.visible_glossy = False
    st.pt = M.BZ.lamp("pt96", "POINT", (1, 1, 1), 0.0, 0.08)
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.0))
    st.says = {k: BI.words("tiptoe", (k,)) for k in ("k1", "m1", "k2")}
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


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


SUNNY, ICE, LAMP = (1.0, 0.88, 0.78), (0.55, 0.72, 1.0), (1.0, 0.72, 0.44)
AT_GATE = (0.0, -6.85)                                          # here it stood
STAND = ((-0.056, 0.055, 0.03), (0.058, 0.020, -0.04))          # its left and its right hoof, toes toward the gate
TURN = ((-0.120, -0.215, 3.30), (0.095, -0.255, 3.05))          # and turned round
LEAPS = [(-9.6, 0.05), (-12.9, 0.12), (-16.3, -0.02), (-19.8, 0.10), (-23.3, 0.0), (-26.9, 0.12), (-30.5, 0.0)]


def animate(st, f):
    import bpy
    import birch as BI
    import numpy as np
    import rime as M
    from mathutils import Matrix, Vector as V3
    PI, S, C = math.pi, math.sin, math.cos
    tr, rot = Matrix.Translation, Matrix.Rotation
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = V3(f["cam"].translation)
    P = lambda *q: V3(q)    # noqa: E731
    sc, m, B = st.sc, st.m, M.B

    def need(k):
        if k not in st.got:
            if k == "smoke":
                need("town")
            st.got[k] = st.make[k]()
            calm()
        return st.got[k]
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731

    def off(p):
        if hasattr(p, "hide"):
            p.hide()
        else:
            p.pose(tr((0, 0, -300)), dict(lids=1, smile=0, jaw=0, gaze=(0, 0)))
    away = dict(town=lambda q: None, home=lambda q: (setattr(q.gate, "rotation_euler", (0, 0, 0))), guest=lambda q: None, room=lambda q: None, field=lambda q: None, school=lambda q: None, paper=lambda q: q.set(),
                hoofs=lambda q: q.set(), dent=lambda q: q.hide(), walker=lambda q: q.hide(), tracks=lambda q: q.set(), me=off, sis=off, men=off, sisn=off, post=off, dad=off, miss=off,
                mug=lambda q: setattr(q, "matrix_world", M.FAR), lol=lambda q: [setattr(o, "matrix_world", M.FAR) for o in q], arm=lambda q: q.place(), smoke=lambda q: q.hide(), snow=lambda q: q.set(),
                pow=lambda q: q.set(), puffs=lambda q: q.hide())
    for k, q in st.got.items():
        away[k](q)
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    st.pt.data.energy = 0.0
    m["_lit"].default_value, m["_glass"].default_value, m["_globe"].default_value = 0.0, 0.06, 0.4
    blink = lambda s=0.0, per=3.3: max(0.0, 1 - abs(((t + s) % per) - 1.6) / 0.085)    # noqa: E731
    lips = lambda k: BI.talk(st.says[k], t)    # noqa: E731
    AT = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    G0 = lambda x, y: float(M.ground(x, y))    # noqa: E731
    mix = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b))    # noqa: E731

    # ---- the light
    def light(d=1.0, e=None, amb=None, x=None):
        """d: 0 a moonlit night, 1 the pink morning after."""
        st.sky(mix((0.075, 0.120, 0.230), (1.00, 0.60, 0.48), d), mix((0.012, 0.024, 0.066), (0.24, 0.36, 0.60), d), 1.0), BI.mist(mix((0.050, 0.085, 0.165), (0.72, 0.52, 0.50), d))
        L = st.sun.data
        L.energy, L.color, L.angle = (1.1 + 3.7 * d if e is None else e), mix((0.55, 0.70, 1.0), (1.0, 0.66, 0.42), d), 0.012
        v = V3(mix((-0.62, 0.45, -0.64), (-0.80, 0.30, -0.42), d))
        st.sun.matrix_world = v.to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, sc.view_settings.exposure = (0.42 + 0.02 * d if amb is None else amb), (0.45 - 0.42 * d if x is None else x)
        m["_lit"].default_value = 1.15 - 0.75 * d

    def town(d=1.0, br=0.045, tt=None, smoke=True, puff=True, **kw):
        """Everything out of doors. tt: the clock of breath and smoke."""
        tt = t if tt is None else tt
        need("town"), need("home")
        g = need("guest")
        g.set(tt, breath=br, **kw)
        if smoke:
            need("smoke").set(cam, tt, 0.55, mix((0.10, 0.14, 0.24), (0.95, 0.70, 0.62), d))
        if puff:
            breaths(tt, d)
        return g

    def breaths(tt, d=1.0, k=1.0, big=1.0):
        """Little clouds from under the left end of the ridge: one with every breath."""
        q = need("puffs")
        for i in range(8):
            c = tt / 5.6 - 0.52 - i * 0.055
            a = c % 1.0
            life = a * 5.6 / 3.6
            v = max(0.0, 1 - life)
            r = (0.16 + 0.85 * life ** 0.8) * big
            p = P(-4.35 - 1.25 * life ** 0.8 - 0.05 * i, 3.0 + 0.10 * S(9 * i), 7.02 + 0.95 * life + 0.12 * S(5 * i))
            q.set(i, p, cam, r, 0.30 * k * v * min(1.0, life / 0.06), mix((0.15, 0.20, 0.33), (0.98, 0.80, 0.74), d), 0.4 * tt + 3 * i)

    def prints(size=1.0, upto=1e9, frm=-1.0, k=1.0, gate=True):
        """The line as far as it has come (metres)."""
        L = []
        for s, M_, wh in st.route:
            if s < frm or s > upto:
                continue
            p = M_.translation
            if gate and abs(p.x) < 0.42 and abs(p.y - AT_GATE[1]) < 0.62:
                continue
            L.append((M_, size * k))
        need("hoofs").set(L[-330:])

    def stood(d=(0.026, 0.026), d2=(0.0, 0.0), size=1.0):
        """The deep pair at the gate, in snow that really gives way."""
        q = need("dent")
        E_ = [(x, y, a, size, k) for (x, y, a), k in zip(STAND, d)] + [(x, y, a, size, k) for (x, y, a), k in zip(TURN, d2)]
        for s, M_, wh in st.route:                              # the last steps toward it
            p = M_.translation
            if abs(p.x) < 0.42 and abs(p.y - AT_GATE[1]) < 0.62 and p.y < AT_GATE[1] - 0.12:
                a = math.atan2(-M_[0][1], M_[1][1])
                E_.append((p.x - AT_GATE[0], p.y - AT_GATE[1], a, 1.0, 0.017))
        q.set(tr((*AT_GATE, G0(*AT_GATE) - 0.004)), E_)

    def powder(L):
        """L: [(seconds since it burst, place, direction)...], the last four of them."""
        q = need("pow")
        X = np.full((260, 3), (0.0, 0.0, -500.0))
        for i, (a, p, d) in enumerate(L[-4:]):
            if a <= 0 or a > 1.1:
                continue
            r = st.rng[65 * i:65 * i + 65]
            an, v = r[:, 0] * 2 * PI, 0.5 + 1.0 * r[:, 1]
            vx, vy = v * np.cos(an) * 0.55 + d[0] * (0.5 + r[:, 3]), v * np.sin(an) * 0.55 + d[1] * (0.5 + r[:, 3])
            z = (0.9 + 1.9 * r[:, 2]) * a - 4.9 * a * a
            Q = np.stack([p[0] + vx * a, p[1] + vy * a, p[2] + 0.02 + z], 1)
            Q[z < 0] = (0, 0, -500)
            X[65 * i:65 * i + 65] = Q
        q.set(X)

    # ---- people
    def hand(Mk, p, F_, n):
        R = Mk.to_3x3().normalized()
        return B.grip(Mk @ V3(p), (R @ V3(F_)).normalized(), (R @ V3(n)).normalized())

    def kid(k, x, y, a, z=None, hands=None, signs=("rest", "rest"), lean=0.0, sit=False, **kw):
        p = need(k)
        z = G0(x, y) - 0.02 if z is None else z
        Mk = tr((x, y, z + ((0.365 - 0.632 * p.k) if sit else 0.0))) @ rot(a, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)
        for h, s in zip(p.g.hands, signs):
            h.sign(s)
        H_ = tuple(None if q is None else hand(Mk, *q) for q in (hands or (None, None)))
        kw.setdefault("face", {})
        fc = dict(lids=1 - blink(x * 0.7 + (1.3 if "s" in k else 0)), smile=0.30, jaw=0.0, gaze=(0, 0))
        fc.update(kw.pop("face"))
        if sit:
            p.sit(x, y, a, z=z, hands=H_, face=fc, lean=lean, **kw)
        else:
            p.stand(x, y, a, z=z, hands=H_, face=fc, lean=lean, **kw)
        return p, Mk

    def walker(s_, at, step=0.60, lift=0.13, **kw):
        """It walks: at(metres) gives (x, y, z, slope); one hoof before the other, on its toes."""
        q = need("walker")
        q.t = t
        x0, y0, z0, _ = at(s_)
        d = 0.05
        xa, ya, *_ = at(s_ - d)
        xb, yb, *_ = at(s_ + d)
        a = math.atan2(xb - xa, -(yb - ya))
        Mw = tr((x0, y0, 0)) @ rot(a, 4, "Z")
        Mi = Mw.inverted()
        fe, zs = [], []
        for i in (0, 1):
            c = (s_ / step - 0.5 - i) / 2
            j, r = math.floor(c), c - math.floor(c)
            a0, a1 = (2 * j + i + 1) * step, (2 * j + i + 3) * step
            k = max(0.0, (r - 0.5) / 0.5)
            pa, pb = at(a0), at(a1)
            e_ = ease(k, 0.0, 1.0)
            p = V3(pa[:3]).lerp(V3(pb[:3]), e_)
            p.z += lift * S(PI * k) + max(0.0, S(PI * k)) * 0.5 * abs(pb[2] - pa[2])
            q_ = Mi @ p
            sl = pa[3] + (pb[3] - pa[3]) * e_
            fe.append((q_.x + (-1, 1)[i] * 0.022, q_.y, p.z, -sl + 0.55 * S(PI * k) + 0.35 * max(0.0, (r - 0.30) / 0.20) * (r < 0.5)))
            zs.append(p.z)
        h = min(sum(zs) / 2 + 0.96, min(zs) + 1.03) + 0.025 * C(2 * PI * s_ / step)
        kw.setdefault("lean", 0.12)
        q.pose(Mw, hips=(0, 0, h), feet=tuple(fe), **kw)
        return q

    hero, wide = (0.0, -6.0, 1.0), 1.0

    # ---- one straight line
    if w in ("hook", "again"):
        d, tt = 1.0, t
        if w == "again":                                        # a night, and the next morning
            d = ease(u, 0.75, t1 - t0 - 0.35)
            tt = t - T("end")
            need("snow").set(f["cam"], t, 0.9 * (1 - ease(u, 0.6, 1.7)), (9.0, 11.0, 12.0))
        light(d)
        town(d, 0.045, tt)
        prints(2.3, 1e9 if w == "hook" else 170 * ease(u, 0.15, t1 - t0 - 0.45) + 1.0)
        if w == "hook" or d > 0.995:
            stood((0.026, 0.026), size=1.0)
        hero, wide = (4.5, -28.0, 5.0), 0.3
    elif w == "night":
        light(0.0, x=0.55)
        town(0.0)
        n = (t - T("night1") + 0.10) / 0.205
        L, Q = [], []
        for i, (s, M_, wh) in enumerate([q for q in st.route if q[2] == "g"][:14]):
            a = (n - i) * 0.205
            if a > 0:
                L.append((M_, 1.35 * ease(a, -0.03, 0.05)))
                Q.append((a, tuple(M_.translation), (0.0, 0.25)))
        need("hoofs").set(L), powder(Q)
        need("snow").set(f["cam"], t, 1.0)
        hero, wide = (9.4, -69.0, 0.1), 0.6
    elif w == "line":
        light(1.0)
        town(1.0)
        prints(2.0)
        hero, wide = (9.4, -46.0, 5.0), 0.3
    elif w == "small":
        light(1.0)
        town(1.0, smoke=False, puff=False)
        prints(1.0)
        near = min((q for q in st.route if q[2] == "g"), key=lambda q: (q[1].translation - P(7.15, -7.05, 0)).length)[1]
        p = near.translation
        k = ease(u, 0.02, 0.42)
        q = need("arm")
        q.h.set((0.10, 0.10, 0.12, 0.16), 0.12)
        at_ = p + P(0.150, -0.125, 0.045 + 0.20 * (1 - k)) + P(0.10, -0.16, 0) * (1 - k)
        q.place(B.grip(at_, P(-0.10, 1.0, -0.06 - 0.3 * (1 - k)), P(0.05, 0.0, -1.0)), tuple(at_ + P(0.20, -0.36, 0.30)), (0.8, -0.3, -0.1), 0.27)
        hero, wide = tuple(p), 0.9
    elif w in ("up", "down"):
        light(1.0)
        town(1.0, smoke=w == "up", puff=False)
        prints(1.35)
        if w == "down":
            F(0, (13.5, 1.0, 5.0), (9.3, -7.4, 2.0), 2.4, 260, (0.80, 0.86, 1.0))
        hero, wide = ((9.4, -65.5, 4.0) if w == "up" else (9.4, -7.5, 1.8)), 0.6
    # ---- the pipe, the hay, the experts
    elif w in ("pipe", "wide"):
        light(1.0)
        need("field")
        need("hoofs").set([(M.on((WX + 0.018 * (-1) ** i, y, M.Field.drift(y) + 0.004), (0, 1, 0), (0, 0, 1)), 1.0) for i, y in enumerate(np.arange(-7.2, 7.0, 0.36)) if abs(y) > 0.42])
        if w == "pipe":
            F(0, (WX + 1.6, -3.0, 1.6), (WX, 0, 0.3), 1.2, 20, (0.86, 0.90, 1.0))
            hero, wide = (WX, -0.35, 0.2), 0.7
        else:                                                   # her eye at the other end
            k = ease(u, 0.05, 0.32)
            p, Mk = kid("sis", WX - 0.018 + 0.10 * (1 - k), 0.66, 0.0, z=0.155 - 0.72 * 1.440, face=dict(lids=(1.0 - blink(-T("wide") + 0.75, 60)) * 1.0, smile=0.25, gaze=(0.0, 0.0)), head=0.10)
            st.pt.data.energy, st.pt.data.color, st.pt.data.shadow_soft_size = 1.5, SUNNY, 0.05
            st.pt.matrix_world = tr((WX + 0.13, 0.40, 0.31))
            F(1, (WX + 0.35, -0.95, 0.45), (WX, -0.34, 0.16), 0.3, 2.2, (0.86, 0.90, 1.0))
            hero, wide = (WX, 0.56, 0.155), 0.5
    elif w in ("hay", "out", "fine"):
        light(1.0)
        need("field")
        L = [(M.on((FX + 0.03 * (-1) ** i, y, float(M.fieldz(FX, y)) + 0.004), (0, 1, 0), (0, 0, 1)), 1.35) for i, y in enumerate(np.arange(-22, 24, 0.62)) if abs(y) > 1.52]
        need("hoofs").set(L)
        if w == "out":
            F(0, (FX + 5.0, 8.0, 5.0), (FX, 0.8, 1.2), 3.0, 330, (0.84, 0.88, 1.0))
        hero, wide = (FX, -1.4 if w != "out" else 1.4, 1.5), 0.6
    elif w == "news":
        light(1.0)
        town(1.0, smoke=False, puff=False)
        k = ease(u, 0.0, 0.34)
        sh = 0.004 * S(5.1 * t)
        need("paper").set(tr((-1.98, -8.58, 0.98 - 0.42 * (1 - k) + sh)) @ rot(-0.62 - 0.5 * (1 - k), 4, "X") @ rot(0.012 * S(3.3 * t), 4, "Y"))
        F(0, (-2.6, -9.6, 2.3), (-1.98, -8.55, 0.98), 0.7, 11, SUNNY)
        hero, wide = (-1.98, -8.56, 0.98), 0.35
    elif w == "roo":
        st.sky((0.62, 0.66, 0.64), (0.40, 0.46, 0.50), 1.0), BI.mist((0.5, 0.5, 0.5))
        st.sun.data.energy, st.amb.default_value, sc.view_settings.exposure = 0.0, 0.42, 0.22
        need("school")
        A_ = M.School.AT_
        q = need("miss")
        MM = tr(A_ + P(-0.96, -0.46, 0)) @ rot(0.30, 4, "Z")
        k = ease(t, T("roo") - 0.60, T("roo") - 0.12)
        s = V3((0.200, -0.02, 1.245))
        wr = V3((0.262, -0.03, 0.80)).lerp(V3((0.600, -0.215, 1.44)), k)
        L_ = hand(MM, wr, V3((-0.05, -0.12, -0.99)).lerp(V3((0.93, -0.10, 0.28)), k), V3((-0.98, 0.05, -0.05)).lerp(V3((0.10, -0.94, -0.25)), k))
        q.pose(MM, dict(lids=1 - blink(0.4), smile=0.45, jaw=0.05, gaze=(0.0, 0.0)), hands=(None, L_), hint=(0.6, 0.35, -0.7))
        (q.hands if hasattr(q, "hands") else q.g.hands)[1].set((0.06, 0.25 + 0.7 * k, 0.30 + 0.7 * k, 0.34 + 0.72 * k), 0.2 + 0.6 * k)
        F(0, A_ + P(1.4, -4.2, 3.2), A_ + P(-0.1, 0, 1.5), 1.6, 105, (1.0, 0.86, 0.70)), F(1, A_ + P(-2.6, -2.6, 2.2), A_ + P(-0.95, -0.4, 1.5), 0.8, 26, (0.80, 0.88, 1.0))
        hero, wide = tuple(A_ + P(0.2, -0.05, 1.7)), 0.5
    elif w == "tip":
        light(1.0)
        town(1.0, puff=False)
        prints(1.0)
        k = ease(t, T("k1") + 0.02, T("k1") + 0.42)
        wob = 0.05 * k * S(6.2 * t)
        arms = tuple((tuple(V3((s * 0.262, -0.03, 0.80)).lerp(V3((s * 0.455, -0.06, 1.18 + s * 1.4 * wob)), k)), tuple(V3((-s * 0.05, -0.12, -0.99)).lerp(V3((s * 0.93, -0.12, 0.30)), k)), tuple(V3((s * -0.98, 0.05, -0.05)).lerp(V3((0, 0, -1)), k))) for s in (-1, 1))
        kid("sis", 4.62, -6.98, 0.05 + 0.4 * wob, z=G0(4.62, -6.98) - 0.075 + 0.062 * k, hands=arms, signs=("open", "open"), face=dict(jaw=lips("k1"), smile=0.55, gaze=(0, -0.05)), head=0.03, tilt=1.4 * wob, hint=(0.6, 0.3, -0.6))
        F(0, (3.4, -9.8, 2.0), (4.6, -7.0, 0.9), 1.0, 26, SUNNY)
        hero, wide = (4.62, -7.10, 1.0), 0.8
    # ---- we follow
    elif w == "follow":
        light(1.0)
        town(1.0, puff=False)
        prints(1.6)
        v = 1.12
        ys = {"me": -38.6 + v * u, "sis": -38.1 + v * u}
        xs = {"me": 3.15, "sis": 2.35}
        for k_, off_ in (("me", 0.0), ("sis", 1.7)):
            ph = S(7.4 * t + off_)
            arms = [((s * 0.235, -0.05 - 0.14 * ph * s, 0.86 + 0.03 * abs(ph)), (s * 0.05, -0.35 - 0.3 * ph * s, -0.93), (-s * 0.98, 0.05, -0.05)) for s in (-1, 1)]
            if k_ == "me":                                      # his right arm points along the roofs
                arms[0] = ((-0.470, -0.215, 1.31), (-0.86, -0.36, 0.36), (0.10, -0.55, -0.80))
            kid(k_, xs[k_], ys[k_], PI, hands=tuple(arms), signs=("point" if k_ == "me" else "rest", "rest"), step=v * t + off_, face=dict(smile=0.35, gaze=(-0.35, 0.25)), head=-0.42, nod=-0.20, hint=(0.6, 0.5, -0.6))
        L = []
        for k_, sz, st_ in (("me", 0.78, 0.40), ("sis", 0.62, 0.32)):
            y, i = -52.0, 0
            while y < ys[k_] - 0.16:
                x = xs[k_] + 0.075 * (-1) ** i
                L.append((tr((x, y, G0(x, y) + 0.004)), sz))
                y, i = y + st_, i + 1
        need("tracks").set(L[-90:])
        F(0, (0.4, -33.0 + v * u, 2.4), (2.8, -38.3 + v * u, 1.1), 1.4, 95, SUNNY)
        hero, wide = (2.8, ys["me"], 1.1), 0.5
    elif w in ("street", "gate"):
        light(1.0)
        town(1.0, smoke=w == "street", puff=False)
        prints(1.8 if w == "street" else 1.4)
        if w == "gate":
            stood()
        hero, wide = ((9.4, cam.y + 11.0, 6.0) if w == "street" else (2.0, -7.2, 0.2)), 0.4
    elif w == "stopped":
        light(1.0)
        town(1.0, smoke=False, puff=False)
        prints(1.0), stood((0.030, 0.030), size=1.0)
        hero, wide = (0.0, -6.85, 0.05), 0.7
    # ---- it stood there for a while
    elif w in ("stood", "weight", "turned"):
        light(0.0, e=2.2, amb=0.34, x=0.62)
        town(0.0, smoke=w == "stood")
        prints(1.0)
        L = 0.012 + 0.006 * ease(t, T("stood") - 0.05, T("stood") + 0.10)
        a = ease(t, T("left") + 0.02, T("left") + 0.16)
        b = ease(t, T("right") + 0.02, T("right") + 0.16)
        l_ = L + 0.021 * a
        r_ = L + 0.021 * b
        k1, k2 = ease(t, T("turned") + 0.10, T("turned") + 0.20), ease(t, T("turned") + 0.62, T("turned") + 0.72)
        stood((l_, r_), (0.036 * k1, 0.036 * k2), size=1.0 if w == "stood" else 1.0)
        g = G0(*AT_GATE) + 0.07
        Q = [(t - T(k_) - 0.03 - e_, (AT_GATE[0] + x, AT_GATE[1] + y, g), (0, 0)) for k_, e_, (x, y, _) in (("left", 0, STAND[0]), ("right", 0, STAND[1]), ("turned", 0.10, TURN[0]), ("turned", 0.62, TURN[1]))]
        powder([(a_ * 1.6, p, d) for a_, p, d in Q])
        F(0, (-1.8, -8.6, 1.5), (0, -6.9, 0.1), 0.8, 7.0, ICE)
        hero, wide = (0.0, -6.88, 0.06), 0.8
    elif w == "ran":
        light(0.0, e=2.2, amb=0.34, x=0.62)
        town(0.0, puff=False)
        n0 = T("ran") - 0.12
        L, Q = [], []
        for i, (y, x) in enumerate(LEAPS):
            a = t - n0 - 0.245 * i
            for s_ in (-1, 1):
                p = (x + 0.085 * s_, y + 0.05 * s_, G0(x, y) + 0.012)
                if a > 0:
                    L.append((M.on(p, (0.04 * s_, -1, 0), (0, 0, 1)), 1.25 * ease(a, -0.02, 0.05)))
            Q.append((a, (x, y, G0(x, y)), (0.0, -1.1)))
        s0 = [(M_, 1.0) for s, M_, wh in st.route if wh == "g" and M_.translation.y > -9 and not (abs(M_.translation.x) < 0.42 and abs(M_.translation.y - AT_GATE[1]) < 0.62)]
        need("hoofs").set(s0 + L), powder([q for q in Q if 0 < q[0] < 1.1])
        stood((0.036, 0.036), (0.036, 0.036))
        hero, wide = (0.05, -10.5, 0.2), 0.5
    elif w == "lucky":
        light(1.0)
        town(1.0, smoke=True)
        q = need("post")
        x, y = 1.98, -7.05
        MM = AT(x, y, PI - 0.18, G0(x, y) - 0.02) @ Matrix.Identity(4)
        k = ease(t, T("lucky") - 0.18, T("lucky") + 0.14)
        R_ = hand(MM, V3((-0.262, -0.03, 0.80)).lerp(V3((-0.315, -0.300, 1.600)), k), V3((0.05, -0.12, -0.99)).lerp(V3((-0.12, -0.22, 0.97)), k), V3((0.98, 0.05, -0.05)).lerp(V3((0.35, -0.92, -0.16)), k))
        q.g.hands[0].set((0.03, 0.4 + 0.65 * k, 0.45 + 0.62 * k, 0.5 + 0.6 * k), 0.3 + 0.45 * k)
        q.pose(MM, dict(lids=1 - blink(1.0), smile=0.62, jaw=0.55 * lips("m1"), gaze=(-0.05, 0.22 * k)), hat=None, hands=(R_, None), hint=(0.75, 0.35, -0.60))
        F(0, (0.2, -4.2, 2.6), (1.98, -7.0, 1.4), 1.0, 60, SUNNY)
        hero, wide = (1.98, -7.15, 1.6), 0.8
    elif w == "why":
        light(1.0)
        town(1.0)
        prints(1.0)
        k = ease(t, T("why") - 0.05, T("why") + 0.30)
        sx, sy, mx_, my_ = 0.72, -7.95, 1.42, -7.35
        a = 2.35
        d_ = P(0.0 - sx, 3.0 - sy, 6.0 - 1.0).normalized()
        Mi = rot(a, 3, "Z").inverted()
        pd = Mi @ d_
        sh = V3((-0.146, 0.004, 1.251))
        up_ = sh + pd * 0.50
        kid("sis", sx, sy, a, hands=((tuple(V3((-0.262, -0.03, 0.80)).lerp(up_, k)), tuple(V3((0.05, -0.12, -0.99)).lerp(pd, k)), tuple(V3((0.98, 0.05, -0.05)).lerp(V3((0.2, -0.5, -0.8)), k))), None), signs=("point", "rest"),
            face=dict(jaw=lips("k2"), smile=0.10, gaze=(0.0, 0.30)), nod=-0.34, head=0.18, hint=(0.6, 0.4, -0.6))
        kid("me", mx_, my_, PI + 0.35, face=dict(smile=0.1, gaze=(0, 0.3)), nod=-0.30, head=0.12 + 0.10 * ease(t, T("nosnow"), T("nosnow") + 0.5))
        L = [(tr((x + 0.075 * s_, y + 0.05 * s_, G0(x, y) + 0.004)) @ rot(a_, 4, "Z"), z_) for x, y, a_, z_ in ((sx, sy, 0.8, 0.62), (mx_, my_, 0.2, 0.78)) for s_ in (-1, 1)]
        need("tracks").set(L + [(tr((x0 + 0.42 * i, -8.9 + 0.07 * (-1) ** i + dy, G0(x0 + 0.42 * i, -8.9 + dy) + 0.004)) @ rot(PI / 2, 4, "Z"), z_) for x0, dy, z_ in ((1.4, 0.0, 0.62), (2.0, 0.9, 0.78)) for i in range(9)])
        F(0, (3.9, -10.6, 2.2), (0.9, -7.7, 1.0), 1.2, 48, SUNNY)
        hero, wide = (0.8, -7.9, 1.0), 0.5
    # ---- taken
    elif w in ("snowed", "skip"):
        light(0.0, e=1.3, x=0.62)
        town(0.0, 0.055)
        need("snow").set(f["cam"], t, 1.0, (9.0, 12.0, 12.0) if w == "snowed" else (8.0, 10.0, 10.0))
        if w == "skip":                                         # it falls on our roof too, and is gone
            q = need("puffs")
            for i in range(4):
                a = (t * 0.42 + i * 0.25) % 1.0
                q.set(8 + i, P((-2.6, 1.9, -0.6, 3.0)[i] + 0.25 * S(t + i), 1.0 + 0.4 * (i % 2), 5.55 + 0.5 * (i % 2) + 1.1 * a), cam, 0.35 + 0.8 * a, 0.17 * (1 - a) * min(1, a / 0.12), (0.17, 0.22, 0.34), 0.3 * t + i)
            F(0, (-5.0, -8.0, 9.0), (0, 1.5, 5.6), 2.0, 260, (1.0, 0.78, 0.58))
        hero, wide = ((4.0, cam.y + 22, 4.0) if w == "snowed" else (0.0, 1.0, 5.0)), 0.3
    elif w == "taken":
        light(1.0)
        k = ease(t, T("taken") - 0.10, T("taken") + 0.75) * (1 - ease(t, T("taken") + 0.95, T("taken") + 2.1))
        town(1.0, 0.05, rise=0.15 * k, tail=0.25 * k)
        prints(1.0), stood()
        hero, wide = (0.0, 1.6, 5.6), 0.4
    # ---- it came back
    elif w == "came":
        light(0.0, e=1.9, x=0.60)
        town(0.0)
        tops = [(M.FIRST - M.PITCH * i) for i in range(9)]

        def at(s):
            y = -25.2 + s
            h, sl = -9.0, 0.0
            for c in tops:
                a_ = abs(y - c)
                z = 7.32 - 0.905 * a_ if a_ < 3.45 else -9.0
                if z > h:
                    h, sl = z, math.atan(0.905) * (1 if y < c else -1)
            return (M.TX - 0.9, y, h, sl * (0 if h > 7.2 else 1))

        def smooth_at(s):
            q = [at(s + e_) for e_ in (-0.12, 0.0, 0.12)]
            return (q[1][0], q[1][1], max(q[1][2], sum(a_[2] for a_ in q) / 3), sum(a_[3] for a_ in q) / 3)
        s = 1.75 * u + 0.3
        q = walker(s, smooth_at, 0.62, 0.20, ears=0.10 + 0.25 * max(0, S(2.2 * t)), look=(3.0, -8.0, 7.0), head=(0.0, 0.10, 0.0))
        L = []
        y = -29.0
        i = 0
        while y < -25.2 + s - 0.25:
            x_, y_, z_, sl = smooth_at(y + 25.2)
            L.append((M.on((x_ + 0.03 * (-1) ** i, y_, z_ + 0.02), (0, 1, math.tan(sl)), (0, -math.tan(sl), 1)), 1.0))
            y, i = y + 0.62, i + 1
        prints(1.0)
        need("hoofs").set(L + [(M_, 1.0) for s_, M_, wh in st.route if -32 < M_.translation.y < -9][:200])
        p = q.body.matrix_world.translation
        F(0, p + P(-3.6, -2.4, 1.6), p + P(0, 0, 0.4), 1.0, 95, (0.62, 0.78, 1.0))
        hero, wide = tuple(p + P(0, 0, 0.4)), 0.4
    elif w in ("gate2", "atme", "no", "above", "eye", "flee"):
        d = dict(gate2=0.0, atme=0.0, no=0.0, above=0.0, eye=0.0, flee=0.0)[w]
        light(d, e=1.9, x=0.55)
        op = ease(t, T("eye") + 0.10, T("eye") + 1.15) if w in ("eye", "flee") else 0.0
        fl = 0.10 * (1 if w == "eye" else 0) * max(0, 1 - abs(t - T("eye") - 1.55) / 0.10)
        town(0.0, 0.05, smoke=w not in ("no",), rise=0.10 * op, lids=(-0.06 + 0.70 * op - 0.55 * fl, -0.12 - 0.44 * op), slit=0.34 - 0.24 * ease(t, T("eye") + 1.0, T("eye") + 1.35), gaze=(0.05 * op, -0.22 * op), glow=0.30 * op, tail=0.3 * op)
        prints(1.0)
        if w != "flee":
            stood((0.020, 0.020))
        if w in ("gate2", "atme", "above"):                     # my window: I am standing there
            need("room").set(t, 0.05, 26)
            m["_globe"].default_value = 1.2
            kid("men", M.MYX + 0.02, 0.86, 0.0, z=M.RM[4], face=dict(lids=1.05, smile=-0.05, gaze=(-0.25, -0.30)), head=-0.22, nod=0.10)
        q = need("walker")
        q.t = t
        z = G0(*AT_GATE) + 0.045
        feet = tuple((-x, -y, 0.0, 0.10) for x, y, a in (STAND[1], STAND[0]))
        k = 0.0
        if w == "gate2":
            Mw = AT(*AT_GATE, PI, z)
            up_ = ease(t, T("gate2") - 0.1, T("gate2") + 0.35)
            q.pose(Mw, hips=(0, 0.02, 0.96 + 0.05 * up_), feet=feet, lean=0.10 - 0.04 * up_, head=(0.0, 0.06 - 0.10 * up_, 0.0), ears=0.15 + 0.35 * up_, look=(1.2, -2.0, 2.6), breath=S(2.4 * t), lids=1 - blink(0.3))
            F(0, (2.6, -10.2, 2.2), (0, -6.9, 1.6), 0.9, 34, (0.70, 0.82, 1.0)), F(1, (2.6, -3.2, 3.4), (0, -6.9, 1.6), 0.7, 34, LAMP)
            hero, wide = (0.0, -6.75, 1.8), 0.8
        elif w in ("atme", "no"):
            Mw = AT(*AT_GATE, PI + 0.02, z)
            k = ease(t, T("no") + 0.12, T("no") + 0.62) if w == "no" else 0.0
            tilt = 0.12 * ease(u, 0.15, 0.9) if w == "atme" else 0.12 * (1 - k)
            L_ = cam.lerp(P(0.2, 0.6, 6.6), k)
            q.pose(Mw, hips=(0, 0.02, 1.01), feet=feet, lean=0.06, head=(-0.24 + 0.24 * k, -0.20 - 0.26 * k, tilt), ears=0.45 + 0.55 * k, look=tuple(L_), shake=k, breath=S(2.4 * t), lids=1.0 if w == "no" else 1 - blink(0.9))
            F(0, cam + P(-0.6, 0.3, 0.9), (0, -6.9, 1.8), 0.7, 46 if w == "atme" else 30, (0.80, 0.88, 1.0)), F(1, (3.0, -6.0, 3.0), (0, -6.9, 1.8), 0.6, 18, LAMP)
            hero, wide = (0.0, -6.78, 1.90), 0.6
        elif w == "above":
            q.pose(AT(*AT_GATE, PI, z), hips=(0, 0.02, 1.01), feet=feet, lean=0.04, head=(0.0, -0.46, 0.0), ears=1.0, look=(0.2, 0.6, 6.6), shake=1.0)
            F(0, (-5.0, -8.0, 7.5), (0, 1.2, 5.8), 1.2, 150, (1.0, 0.76, 0.52)), F(1, (-2.0, -9.6, 2.4), (0, -6.9, 1.6), 0.6, 9, ICE)
            hero, wide = (0.6, 0.0, 4.4), 0.3
        elif w == "eye":
            F(0, (-2.5, -6.0, 7.5), (0, 1.2, 5.8), 1.0, 90 + 170 * op, (1.0, 0.72, 0.45))
            hero, wide = (0.0, 1.0, 5.2), 0.5
        else:                                                   # it runs as it ran before
            F(0, (-2.5, -6.0, 9.5), (0, 1.6, 6.4), 1.2, 170, (1.0, 0.72, 0.45))
            n0 = T("eye") + 2.12
            j = (t - n0) / 0.245
            L, Q = [], []
            pts = [(AT_GATE[1] - 0.2, 0.0)] + LEAPS + [(-34.0, 0.1), (-37.5, 0.0)]
            for i, (y, x) in enumerate(LEAPS):
                a = t - n0 - 0.245 * (i + 1)
                if a > 0:
                    L += [(M.on((x + 0.085 * s_, y + 0.05 * s_, G0(x, y) + 0.012), (0.04 * s_, -1, 0), (0, 0, 1)), 1.8) for s_ in (-1, 1)]
                Q.append((a, (x, y, G0(x, y)), (0.0, -1.3)))
            prints(1.4)
            need("hoofs").set([(M_, 1.4) for s, M_, wh in st.route if M_.translation.y > -30][-200:] + L)
            powder([q_ for q_ in Q if 0 < q_[0] < 1.1])
            stood((0.036, 0.036), (0.036, 0.036))
            if j < 0:                                           # both paws up, for a moment it cannot move
                k = ease(u, 0.0, 0.10)
                q.pose(AT(*AT_GATE, PI, z + 0.10 * S(PI * min(1, u / 0.17))), hips=(0, 0.02, 1.01), feet=feet, lean=-0.05, head=(0, -0.4, 0), ears=1.0, look=(0.2, 0.6, 6.6), paws=k, shake=1.0)
                p = P(0, -6.85, 1.0)
            else:
                i = min(len(pts) - 2, int(j))
                r = j - i
                (ya, xa), (yb, xb) = pts[i], pts[i + 1]
                x, y = xa + (xb - xa) * r, ya + (yb - ya) * r
                hop = 0.95 * 4 * r * (1 - r)
                g_ = S(2 * PI * r)
                q.pose(AT(x, y, 0.0, G0(x, y) + 0.02), hips=(0, 0, 0.92 + hop), feet=((-0.09, -0.55 * C(PI * r) + 0.05, hop * 0.80 + 0.05, 0.4 * C(PI * r)), (0.09, -0.50 * C(PI * r) + 0.10, hop * 0.80 + 0.05, 0.4 * C(PI * r))), lean=0.42 + 0.10 * g_, head=(0, 0.0, 0), ears=0.0, look=(0, -60, 2), paws=0.5)
                p = P(x, y, 1.0)
            F(1, p + P(1.6, 3.0, 4.0), p + P(0, 0, 0.8), 1.0, 90, (0.66, 0.80, 1.0))
            hero, wide = (0.0, -5.0, 3.5), 0.2
    # ---- nice and warm
    elif w in ("warm", "dad"):
        light(0.0, e=1.1, amb=0.30, x=0.42)
        town(0.0, smoke=False, puff=False)
        q = need("room")
        q.set(t, 0.085, 82)
        m["_globe"].default_value = 2.2
        zf = M.RM[4]
        if w == "warm":
            need("snow").set(tr((2.3, 0.3, 3.7)) @ rot(PI, 4, "Z") @ rot(PI / 2, 4, "X"), t, 0.6, (6.0, 8.0, 7.0), 0.55)
            ls = need("lol")
            for i, (k_, x, a, ph) in enumerate((("men", M.MYX + 0.40, PI - 0.10, 0.0), ("sisn", M.MYX - 0.36, PI + 0.12, 1.9))):
                y = 0.262 + 0.24
                lk = max(0.0, S(2.3 * t + ph)) ** 0.7               # to the mouth and away again
                wr = V3((-0.150, -0.330, 1.050)).lerp(V3((-0.118, -0.275, 1.225)), lk)
                hf = wr, (0.42, -0.30, 0.86), (0.55, -0.62, -0.50)
                p, Mk = kid(k_, x, y, a, z=zf + 0.058, sit=True, hands=(hf, ((0.118, -0.300, 0.745), (-0.10, -0.98, -0.10), (0.0, 0.05, -1.0))), signs=("fist", "rest"), face=dict(smile=0.45, jaw=0.24 * lk, gaze=(0.0, -0.20)), nod=0.10 - 0.05 * lk, head=0.02, hint=(0.6, 0.35, -0.65))
                mo = p.h.root.matrix_world @ V3((0, -0.088, -0.050)) if hasattr(p.h, "root") else p.h.head.matrix_world @ V3((0, -0.088, -0.050))
                H_ = p.g.hands[0]
                G_ = hand(Mk, *hf)
                c = G_ @ V3((0.0, -0.030, 0.082))                 # the stick goes through the fist
                tp = mo.lerp(mo + (Mk.to_3x3().normalized() @ V3((-0.03, -0.11, -0.11))), 1 - lk)
                ax = (tp - c).normalized()
                ls[i].matrix_world = M.GN.frame(c - ax * 0.012, ax, Mk.to_3x3().normalized() @ V3((0, 1, 0)))
            F(0, (2.0, 2.9, 4.2), (2.3, 0.5, 3.5), 0.9, 16, LAMP)
            hero, wide = (M.MYX, 0.4, 3.75), 0.8
        else:
            q = need("dad")
            MM = tr((1.20, 3.46, zf)) @ rot(0.33, 4, "Z")
            k = ease(t, T("dad") + 0.05, T("dad") + 0.38)
            G_ = hand(MM, (-0.175, -0.330, 1.105), (0.62, -0.72, 0.10), (0.72, 0.62, 0.0))
            L_ = hand(MM, V3((0.262, -0.03, 0.80)).lerp(V3((0.300, -0.285, 1.52)), k), V3((-0.05, -0.12, -0.99)).lerp(V3((0.06, -0.10, 0.99)), k), V3((-0.98, 0.05, -0.05)).lerp(V3((-0.35, -0.93, 0.0)), k))
            q.g.hands[0].set((0.98, 1.02, 1.06, 1.10), 0.80), q.g.hands[1].set((0.03, 0.4 + 0.65 * k, 0.45 + 0.62 * k, 0.5 + 0.6 * k), 0.3 + 0.45 * k)
            q.pose(MM, dict(lids=1 - blink(0.2), smile=0.55, jaw=0.10 * abs(S(9 * t)) * (t > T("dad") + 0.25) * (t < T("chim1") + 0.4), gaze=(0.05, 0.05)), hat=None, hands=(G_, L_), hint=(0.75, 0.30, -0.62), tilt=0.05)
            up_ = MM.to_3x3().normalized() @ V3((0, 0, 1))
            c = G_ @ V3((0.0, -0.046, 0.088))
            need("mug").matrix_world = tr(c - up_ * 0.045) @ rot(0.33 + PI, 4, "Z")
            F(0, (2.2, 1.2, 4.3), (1.2, 3.4, 4.1), 0.8, 20, LAMP)
            hero, wide = (1.20, 3.34, 4.15), 0.8
    elif w == "nochim":
        light(1.0)
        k = ease(t, T("chim2") + 0.10, T("chim2") + 1.0)
        town(1.0, 0.07, tail=0.8 * k, curl=0.75 * k)
        prints(1.4), stood()
        hero, wide = (0.0, 2.0, 6.4), 0.3
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * 1.5 / wide
    d.focus_distance = focus(st, f)


def movers(st):
    import bpy
    for k in list(st.make):
        if k not in st.got:
            if k == "smoke" and "town" not in st.got:
                st.got["town"] = st.make["town"]()
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    import rime as M
    g = st.got
    ok = lambda obs: [o for o in obs if o.type in ("MESH", "CURVE")]    # noqa: E731
    fam = lambda q: [o for o in M.fam(q) if o.type != "EMPTY"]    # noqa: E731
    return dict({k: ok(M.objs_(g[k])) for k in ("me", "sis", "men", "sisn", "post", "dad", "miss")}, walker=ok(g["walker"].objs()), mug=fam(g["mug"]), lol=[o for q in g["lol"] for o in fam(q)], paper=ok(g["paper"].objs()),
                lamp=fam(g["room"].lamp), gate=fam(g["home"].gate)), ("fill", "pt96", "ri_flk", "ri_pow", "ri_puf", "ri_smk", "af_tracks", "ri_hoofs", "ri_dent", "rm_light")

CAPS, RIDE, PAIRS, BLACK, MIX = [], [], [], [], []
SOUND = dict(drone=[], booms=[], heart=[], sting=[])
EP = dict(
    slug="tiptoe", look="rime", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[],
    gap=0.70,
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="Every roof in town has footprints. ... Every roof except ours.", pre=0.40, post=0.55, marks={"every1": "Every", "prints1": "footprints", "except1": "except"}),
        dict(id="a2", text="They came in the night, with the snow. ... One straight line. ... Small, like a pony's. ... Up one wall, over the roof, and down the other side.", post=0.50,
             marks={"night1": "night", "line": "line", "small": "Small", "upone": "Up", "over": "over", "down1": "down"}),
        dict(id="b1", text="They went through a drainpipe. ... This wide. ... They went into a haystack, and out the back. ... The haystack was fine.", post=0.55,
             marks={"pipe": "drainpipe", "wide": "wide", "into": "into", "back": "back", "fine": "fine"}),
        dict(id="b2", text="The newspaper said it was a badger. ... My teacher said it was a kangaroo.", post=0.30, marks={"news": "newspaper", "badger": "badger", "teacher": "teacher", "roo": "kangaroo"}),
        dict(id="k1", voice="sis96", text="It was on tiptoe.", post=0.55, marks={"tip1": "tiptoe"}),
        dict(id="c1", text="So we followed them. ... Down our street. ... All the way to our gate. ... And there they stopped.", post=0.45,
             marks={"followed": "followed", "street": "street", "gate1": "gate", "stopped": "stopped"}),
        dict(id="c2", text="It stood there for a while. ... Left foot. ... Right foot. ... Then it turned around, ... and it ran.", post=0.70,
             marks={"stood": "stood", "left": "Left", "right": "Right", "turned": "turned", "ran": "ran"}),
        dict(id="m1", voice="post96", text="Lucky house!", post=0.40, marks={"lucky": "Lucky"}),
        dict(id="k2", voice="sis96", text="Why is there no snow on our roof?", post=0.65, marks={"why": "Why", "nosnow": "snow"}),
        dict(id="e1", text="It had snowed on every roof in town. ... It didn't skip our house. ... Our roof was taken.", post=0.80, marks={"snowed": "snowed", "skip": "skip", "ourroof": "Our@2", "taken": "taken"}),
        dict(id="f1", text="That night, it came back. ... It stood at our gate, and it looked at me.", post=0.55, marks={"night2": "night", "came": "came", "gate2": "gate", "atme": "looked"}),
        dict(id="f2", text="No. ... It looked above me.", post=0.30, marks={"no": "No", "above": "above"}),
        dict(id="eye", hold=3.00),
        dict(id="g1", text="It's always nice and warm in our house. ... Dad says that's the chimney.", post=0.60, marks={"warm": "warm", "dad": "Dad", "chim1": "chimney"}),
        dict(id="g2", text="We don't have a chimney.", post=0.90, marks={"dont": "don't", "chim2": "chimney"}),
        dict(id="h1", text="Last night, it snowed again.", post=0.45, marks={"last": "Last", "again": "again"}),
        dict(id="tip", hold=0.15),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
