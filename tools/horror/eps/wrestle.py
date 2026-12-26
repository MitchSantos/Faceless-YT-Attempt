"""EP63 Don't Say No (Korea, the dokkaebi), decision video.

The last bus stops on the wrong side of the mountain. On the pass a very big man asks everybody the same question.
Clue for the eyes: straw sticks out of the leg on MY left, and that foot leaves no footprints, only scratches.
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

PI, S, C = math.pi, math.sin, math.cos
END = 113.19
DY = 2.0                                                        # where he stands on the pass
BX, HX = 300.0, 520.0                                           # the bus stop, my room


def look(p, q, ln, *cut, roll=0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))                     # +Y 360, -Y 180: the run turns through -X 270
    return (p, y + 360 if y < 100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


SHOTS = (("0", "a2-0.15", "hook"), ("a2-0.15", "b1-0.15", "back"), ("b1-0.15", "house-0.15", "bus"), ("house-0.15", "p1-0.20", "mount"), ("p1-0.20", "p2-0.22", "driver"), ("p2-0.22", "leg-0.20", "dont"),
         ("leg-0.20", "tie-0.15", "knee"), ("tie-0.15", "p2_e+0.10", "tie"), ("p2_e+0.10", "b3-0.12", "doors"), ("b3-0.12", "werent-0.30", "path"), ("werent-0.30", "q1-0.25", "near"), ("q1-0.25", "w1-0.10", "ask1"),
         ("w1-0.10", "q2-0.22", "run"), ("q2-0.22", "rw1", "rock"), ("rw1", "d1-0.15", "ask1"), ("d1-0.15", "d2-0.15", "glee"), ("d2-0.15", "blue-0.20", "red"), ("blue-0.20", "d3-0.15", "blue"),
         ("d3-0.15", "d4-0.15", "hug"), ("d4-0.15", "w2-0.10", "ask2"), ("w2-0.10", "q3-0.20", "wrong"), ("q3-0.20", "rw2", "your"), ("rw2", "e1-0.15", "ask2"), ("e1-0.15", "fall-0.05", "hook2"), ("fall-0.05", "q4-0.15", "fall"),
         ("q4-0.15", "e2-0.15", "match"), ("e2-0.15", "f1-0.15", "tied"), ("f1-0.15", "f2-0.15", "morn"), ("f2-0.15", "just-0.15", "broom"), ("just-0.15", "g1-0.15", "close"), ("g1-0.15", "g2-0.15", "sweep"),
         ("g2-0.15", "q5-0.35", "home"), ("q5-0.35", "tip", "shade"), ("tip", "end+9", "slide"))
HALT = ("bus", "mount", "driver", "dont", "knee", "tie", "doors")
HOMES = ("home", "shade", "slide")
DAY = ("morn", "broom", "close", "sweep")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import gogae as M
    import birch as BI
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
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    nt.links.new(mx.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.hills, st.moon, st.stars = M.hills(m), M.CN.Moon(m), M.CN.stars(5, 900)
    st.make = dict(pas=lambda: M.Pass(m, random.Random(3), sc), dok=lambda: M.Dok(m), me=lambda: M.Na(m), man=lambda: M.Gisa(m), bus=lambda: M.Bus(m, sc), halt=lambda: M.Halt(m, random.Random(6), sc), room=lambda: M.Room(m),
                   broom=lambda: M.Broom(m), band=lambda: M.Bound(m, st.got["pas"].tree), redb=lambda: M.Sash("g_redb", m["satr"]), blub=lambda: M.Sash("g_blub", m["satb"]), chaff=lambda: M.Chaff(m),
                   flame=lambda: M.U.Fires(m, 4, sc, 4), hr=lambda: M.Arm("ghr", m, 1), hl=lambda: M.Arm("ghl", m, -1), dust=lambda: M.E.Puffs("g_dust", 9, True), mist=lambda: M.TI.Mist(random.Random(5), [(-7, 14, 9, 1.8, 0.5), (6, 17, 10, 2.0, 0.5), (0, 24, 16, 2.6, 0.6)]))
    st.got = {}
    st.says = {k: BI.words(EP["slug"], v) for k, v in dict(dok=("a1", "q1", "q2", "q3", "q4", "q5"), man=("p1", "p2")).items()}
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.back = M.BZ.lamp("behind", "POINT", (0.10, 0.42, 1.0), 0.0, 0.10)
    st.hero = V3((0, 0, 0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 32
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import bpy
    import numpy as np
    import birch as BI
    import gogae as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, G = Matrix.Translation, Matrix.Rotation, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    M4 = f["cam"]
    CM, cam = M4.to_3x3(), M4.translation.copy()
    Dv = lambda x, y, z: CM @ V3((x, y, z))                     # noqa: E731
    m = st.m
    ice, pale, warm, neon = (0.40, 0.62, 1.0), (0.80, 0.90, 1.0), (1.0, 0.92, 0.80), (0.86, 0.95, 1.0)
    halt, homes, day = w in HALT, w in HOMES, w in DAY
    hill = not (halt or homes)
    away = dict(pas=lambda q: q.set(False), dok=lambda q: q.hide(), me=lambda q: q.hide(), man=lambda q: q.hide(), bus=lambda q: q.set(False), halt=lambda q: q.set(False), room=lambda q: q.set(False), broom=lambda q: q.hide(), band=lambda q: q.set(),
                redb=lambda q: q.set(), blub=lambda q: q.set(), chaff=lambda q: q.set(), flame=lambda q: q.set([], t, cam), hr=lambda q: q.place(), hl=lambda q: q.place(), dust=lambda q: q.hide(), mist=lambda q: q.set(t, cam, (0, 0, 0), 0.0), leaf=lambda q: q.set())

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            for q in bpy.data.materials:
                q.cycles.emission_sampling = "NONE"
            away[k](st.got[k])
        return st.got[k]
    # ------------------------------------------------ light
    dawn = 1.0 if day else 0.0
    if day:
        st.sky((0.72, 0.60, 0.44), (0.26, 0.38, 0.50), 1.0), BI.mist((0.55, 0.49, 0.40))
        en, col, d_, exp, amb = 5.2, (1.0, 0.76, 0.50), (-0.72, -0.48, -0.36), 0.02, 0.95
    elif homes:
        st.sky((0.010, 0.018, 0.034), (0.004, 0.008, 0.018), 1.0), BI.mist((0.010, 0.018, 0.034))
        en, col, d_, exp, amb = 0.0, (0.66, 0.78, 1.0), (0.45, 0.55, -0.62), 0.80, 3.2
    else:
        st.sky((0.072, 0.098, 0.140), (0.016, 0.026, 0.052), 1.0), BI.mist((0.062, 0.082, 0.112))
        en, col, d_, exp, amb = (0.9, (0.66, 0.78, 1.0), (0.45, 0.55, -0.62), 0.75 if w in ("bus", "mount", "doors") else 0.42, 1.5) if halt else (1.9, (0.66, 0.78, 1.0), (0.45, 0.55, -0.62), 0.66, 1.7)
    if w in ("glee", "hug", "fall", "ask2", "wrong", "hook2", "blue"):
        d_ = (0.55, -0.40, -0.60) if w in ("ask2", "wrong", "hook2") else (-0.70, -0.42, -0.56)    # from the side the camera is on
    if w in ("hook", "ask1", "back", "near", "your", "path", "red"):
        d_ = (-0.34, -0.80, -0.56)                              # from behind him: an edge of light
    if w in ("run", "rock"):
        d_ = (0.34, -0.78, -0.56)
    st.amb.default_value = amb
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = en, col, 0.02 if not day else 0.04
    st.sun.matrix_world = V3(d_).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = exp
    for q in range(4):
        fill(st, q, (0, 0, -300), (0, 0, -301), 1.0, 0.0, (1, 1, 1))
    st.back.data.energy, st.back.location = 0.0, (0, 0, -300)
    for k in st.got:
        away[k](st.got[k]) if k != "pas" or not hill else None
    st.hills.location = (BX, 0, 0) if halt else (0, 0, 0) if hill else (0, 0, -900)
    st.stars.location = cam if not (day or homes) else (0, 0, -3000)
    md = {"rock": (-0.10, -1.0, 0.62), "run": (-0.16, -1.0, 0.60), "your": (0.30, 0.85, 0.95), "mount": (0.02, 1.0, 0.50), "doors": (-0.10, 1.0, 0.50), "fall": (-1.0, 0.24, 0.33), "hug": (-0.55, 1.0, 0.52), "glee": (-0.62, 1.0, 0.34)}.get(w, (0.34, 1.0, 0.44))
    st.moon.set(cam, None if (day or homes) else V3(md).normalized(), 0.030, 1.0)
    # ------------------------------------------------ where we are
    if hill:
        p = need("pas")
        p.set(True, t)
        spots, feet = [], []
        if day:                                                 # his way over the pass: one foot, one broom
            for i in range(7):
                y = -0.10 + 0.86 * i
                x = -0.22 - 0.030 * i * i * 1.4
                if i % 2:
                    feet.append((round(x + 0.17, 3), round(y, 3), 0.12))
                else:
                    spots.append((round(x - 0.17, 3), round(y - 0.12, 3), PI - 0.15, 0.34))
        if w in ("ask2", "wrong", "hook2", "hug"):
            spots, feet = [(-0.42, 1.30, 0.0 + 0.5, 0.36), (-0.60, 1.75, 0.9, 0.34)], [(0.50, 1.55, 0.2)]
        p.sweep(spots, feet)
        need("mist").set(t, cam, (0.60, 0.60, 0.56) if day else (0.080, 0.105, 0.140), 0.8 if day else 0.55)
    if halt:
        need("halt").set(True)
        b = need("bus")
        x, door = 0.0, 1.0
        if w == "bus":
            x, door = -5.0 * (1 - min(1.0, max(0.0, u / 1.35))) ** 2, ease(t, t0 + 1.45, t0 + 2.0)
        if w == "doors":
            door = 1 - ease(t, T("didnt") - 0.62, T("didnt") - 0.02)
            q = max(0.0, t - T("didnt") - 0.42)
            x = 1.7 * q * q
        b.set(True, BX + x, 0.0, door, 260)
        fill(st, 2, (BX + x + 3.1, -0.35, 2.72), (BX + x + 3.1, 0.3, 0.6), 0.9, 42 if w in ("bus", "mount", "doors") else 15, neon), fill(st, 3, (BX + x - 1.0, 0, 2.76), (BX + x - 1.0, 0, 0.6), 2.2, 55, neon)
    says = BI.talk(st.says["dok"], t)
    bk = 1 - max(0.0, 1 - abs((t % 3.9) - 2.1) / 0.09)
    # ------------------------------------------------ the driver
    if w in ("driver", "dont", "knee", "tie", "doors", "bus", "mount"):
        g_ = need("man")
        x = BX + (x if w in ("doors", "bus") else 0.0)
        X = tr((x + 2.92, 0.52, 0.60)) @ rot(PI / 2, 4, "Z")
        jaw = 0.62 * BI.talk(st.says["man"], t)
        yaw = -0.92 + 0.03 * S(0.8 * t)
        if w == "driver":
            yaw = -0.55 - 0.38 * ease(t, t0 + 0.1, t0 + 0.7)
        if w == "doors":
            yaw = -0.92 * (1 - ease(t, T("didnt") + 0.02, T("didnt") + 0.45))
        if w in ("bus", "mount"):
            yaw = 0.0
        W_ = b.root.matrix_world @ b.wheel
        gl = lambda a: W_ @ V3((0.235 * C(a), 0.235 * S(a), 0.0))    # noqa: E731
        lh = M.clench(g_.g.hands[1], gl(0.75), (W_.to_3x3() @ V3((-S(0.75), C(0.75), 0))), W_.to_3x3() @ V3((0.75, 0.5, 0.6)), 1)
        rk = V3((x + 3.33, 0.40, 1.075))                        # his right knee
        F, n = V3((0.90, 0.25, -0.22)), V3((0.18, -0.05, -0.98))
        rest = G(rk + V3((-0.10, 0.0, 0.030)), F, n)
        g_.g.hands[0].set((0.16, 0.18, 0.22, 0.28), 0.25)
        up = 0.0
        if w == "knee":
            for a in (T("leg") + 0.02, T("leg") + 0.80, T("leg") + 1.30):
                up += 0.13 * S(PI * min(1, max(0, (t - a + 0.40) / 0.40))) if a > T("leg") + 0.1 else 0.20 * (1 - ease(t, a - 0.18, a))
            rest.translation.z += up
        rh = rest
        if w == "tie":                                          # one finger
            k = ease(t, t0 + 0.02, t0 + 0.42)
            q = 0.05 * S(9.0 * (t - T("leave"))) * ease(t, T("leave") - 0.1, T("leave") + 0.1) * (1 - ease(t, T("leave") + 0.75, T("leave") + 1.0))
            fin = G(V3((x + 3.08, 0.18, 1.50)), V3((0.05 + q * 2, -0.16, 0.98)), V3((0.20, -0.96, -0.12)))
            rh = M.AL.KH.blend(rest, fin, k) if hasattr(M.AL, "KH") else fin
            g_.g.hands[0].set((0.02, 0.95 * k, 1.0 * k, 1.02 * k), 0.75 * k)
        g_.pose(X, dict(yaw=yaw, nod=0.10, gaze=(-9, -4), lids=0.86 * bk, jaw=jaw, smile=0.0), drop=0.262, feet=((-0.12, -0.42, -0.05, 0), (0.12, -0.42, -0.05, 0)), knees=(0.10, 0.10), hands=(rh, lh), twist=0.42 * yaw, lean=0.05, hint=(0.85, 0.30, -0.65))
        e_ = g_.eye
        if w in ("driver", "dont", "tie"):
            fill(st, 0, e_ + V3((0.85, -1.25, 0.10)), e_, 0.6, 6.5, warm), fill(st, 1, e_ + V3((-0.9, -1.1, 0.45)), e_, 0.5, 3.0, ice)
        if w == "knee":
            fill(st, 0, rk + V3((0.6, -1.0, 0.55)), rk, 0.5, 7, pale)
        if w == "doors":
            fill(st, 0, (x + 3.6, -1.9, 1.75), e_, 0.6, 7 * (1 - ease(t, T("didnt") + 0.3, T("didnt") + 1.0)), pale)
        st.hero = rk if w == "knee" else e_
    if w in ("bus", "mount"):
        q = need("me")
        if w == "mount":
            q.pose(tr((BX + 7.10, -0.30, 0)) @ rot(PI + 0.06, 4, "Z"), dict(), nod=-0.12 * ease(t, t0 + 0.2, t0 + 1.2), hands=(G(V3((BX + 7.10 + 0.10, -0.42, 1.18)), V3((-0.35, -0.15, 0.9)), V3((0.1, 0.9, 0.2))), ("swing", 0.03)), hint=(0.8, 0.2, -0.6))
            st.hero = V3((BX + 7.1, -0.30, 1.4))
        else:
            q.hide()
            st.hero = V3((BX + 2.0, -1.2, 1.4))
    # ------------------------------------------------ him
    chest = V3((0, DY, 1.55))
    lit = 1.0
    fl_r, fl_s, fl_n, fl_up = 1.05, 1.0, 4, 0.0
    if w in ("hook", "back", "near", "ask1", "run", "rock", "glee", "red", "blue", "hug", "ask2", "wrong", "your", "hook2", "fall", "match", "tied", "shade", "slide"):
        k_ = need("dok")
        g = k_.g
        face = dict(lids=0.92 * bk, smile=0.62, nod=0.0, jaw=0.16)
        X = tr((0, DY, 0))
        kw, belt = {}, False
        br = 0.010 * S(1.9 * t)
        both = None                                             # the two belts he holds out
        if w in ("hook", "ask1", "back"):
            a = {"hook": T("want"), "ask1": T("hey"), "back": t0 - 5}[w]
            up = ease(t, a - 0.12, a + 0.30)
            rise = 1.0
            le = 0.10
            if w == "hook":
                le = 0.10 + 0.34 * ease(t, 0.10, 0.95)
                face.update(nod=-0.10 - 0.20 * ease(t, 0.10, 0.95), smile=0.55 + 0.35 * ease(t, T("a1_e") - 0.2, T("a1_e") + 0.3), tilt=0.10 * ease(t, T("want"), T("want") + 0.5), lids=(0.95 + 0.12 * ease(t, 0.2, 0.5)) * bk)
            if w == "ask1":
                rise = ease(t, T("hey") - 0.22, T("hey") + 0.16)
                rise += 0.10 * S(PI * min(1, max(0, (t - T("hey") - 0.10) / 0.40)))
                k = ease(t, T("q1_e") - 0.1, T("q1_e") + 0.4)
                le = 0.14 + br
                face.update(nod=-0.06, smile=0.60 + 0.30 * k, tilt=0.14 * k + 0.02 * S(0.8 * t), lids=1.0 * bk)
            if w == "back":
                face.update(nod=0.06, smile=0.80, tilt=0.12 * S(1.4 * u + 0.4))
                le = 0.12 + br
            kw.update(lean=le, drop=0.60 * (1 - rise), feet=((-0.20, 0.02, 0, 0), (0.20, -0.02, 0, 0)), knees=(0.45, 0.45))
            both = up
        if w == "near":
            face.update(smile=0.4, lids=1.0)
            X = tr((0.10, 0.55, 0))
            lit = 0.0
        if w in ("rock", "run"):
            a = T("got1")
            X = tr((0.10 + float(M.px(-9.4)), -9.36, M.ngz(M.px(-9.4), -9.4))) @ rot(PI, 4, "Z")
            up = ease(t, a - 0.05, a + 0.55)
            face.update(nod=-0.08, tilt=0.16 * (1 - up), smile=0.62 + 0.30 * up, lids=(0.92 + 0.12 * up) * bk)
            R3 = X.to_3x3()
            grab = [M4 @ V3((s * 0.34, -0.34 + 0.05 * up, -0.44)) for s in (-1, 1)]
            hands = []
            for i, s in ((0, -1), (1, 1)):
                r0 = G(X @ V3((s * 0.30, -0.40, 0.80)), R3 @ V3((-s * 0.30, -0.86, -0.40)), R3 @ V3((-s * 0.10, 0.36, -0.93)))
                r1 = G(grab[i], Dv(-(-s) * 0.10, 0.10, 0.99), Dv(-(-s) * 0.96, 0.05, 0.1))
                hands.append(M.KH.blend(r0, r1, up))
                c_ = 0.25 + 0.55 * ease(t, a + 0.35, a + 0.62)
                g.hands[i].set((c_, c_, c_, c_ + 0.05), 0.30)
            kw.update(drop=0.330 - 0.24 * up, lean=0.30 + 0.06 * up, feet=((-0.26, -0.46, -0.02, 0), (0.26, -0.44, -0.02, 0)), knees=(0.5, 0.5), hands=tuple(hands))
            chest = X @ V3((0, 0, 1.4))
        if w == "glee":                                         # he stamps from one leg to the other
            q = (t - t0 - 0.15) / 0.62
            i, z = int(max(0, q)), max(0.0, q) % 1.0
            on = 1 - ease(t, T("lets") - 0.25, T("lets") + 0.1)
            hop = 0.20 * S(PI * min(1.0, z / 0.72)) * on
            s = 1 if i % 2 else -1
            sway = 0.16 * s * S(PI * min(1, z / 0.85)) * on
            X = tr((0.0, DY, 0.0))
            face.update(smile=1.0, jaw=0.55 * on, nod=-0.12, lids=0.72 * bk, tilt=-0.10 * s * on)
            zz = 1 - on
            hs = []
            for j, q_ in ((0, -1), (1, 1)):
                a_ = X @ V3((q_ * 0.62, -0.12, 1.86 + 0.10 * S(9.0 * u + j))) if on > 0.5 else X @ V3((q_ * 0.34, -0.34, 1.02))
                hs.append(M.clench(g.hands[j], a_, (0, 0, 1) if on > 0.5 else (q_, 0, 0), (0, -1, 0.2), 1 if j else -1, 1.3))
            kw.update(roll=-sway, drop=0.05 + 0.05 * (1 - abs(2 * min(1, z / 0.72) - 1)) * on + 0.10 * zz, lean=0.05 + 0.20 * zz, feet=((-0.21 - (0.06 if s < 0 else 0) * hop / 0.2, 0, hop / 1.3 * (s < 0), 0), (0.21 + (0.06 if s > 0 else 0) * hop / 0.2, -0.02, hop / 1.3 * (s > 0), 0)), knees=(0.55, 0.55), hands=tuple(hs))
        if w in ("red", "blue"):
            belt = w == "blue" and t > T("blue") + 0.42
            face.update(nod=0.24, gaze=(0, -10), smile=0.7)
            if w == "red":
                gp = V3((-0.30, DY - 0.62, 1.42))
                both = "red"
                kw.update(lean=0.10, hands=(M.clench(g.hands[0], gp, (0, 0, 1), (0.35, -0.85, 0.2), -1, 1.3), ("swing", 0.05)), feet=((-0.20, 0.02, 0, 0), (0.20, -0.02, 0, 0)))
            else:
                k = ease(t, t0 + 0.20, T("blue") + 0.40)
                bump = S(PI * min(1, max(0, (t - T("blue") - 0.40) / 0.28)))
                hs = []
                for j, q_ in ((0, -1), (1, 1)):
                    a_ = V3((q_ * (0.10 + 0.42 * k), DY - 0.40 + 0.22 * k, 1.13 + 0.05 * bump))
                    hs.append(M.clench(g.hands[j], a_, (q_, 0.35, 0.05), (q_ * 0.4, -0.8, 0.2), 1 if j else -1, 1.3))
                kw.update(lean=0.06 - 0.10 * bump, hands=tuple(hs), feet=((-0.20, 0.02, 0, 0), (0.20, -0.02, 0, 0)), knees=(0.3, 0.3))
        if w in ("hug", "ask2", "wrong", "hook2", "fall", "your"):
            belt = True
        if w in ("hug", "fall"):
            face.update(nod=-0.25, smile=0.75 if w == "hug" else 0.9, turn=0) if False else face.update(nod=-0.20, smile=0.75, yaw=0.25)
        if w == "ask2" or w in ("wrong", "hook2"):
            face.update(nod=0.10, smile=0.6, gaze=(0, -12))
            kw.update(lean=0.12 + 0.4 * br, drop=0.05, feet=((-0.235, 0.0, 0, 0), (0.235, -0.02, 0, 0)), knees=(0.40, 0.40))
            hs = [G(V3((s * 0.52, DY - 0.52, 1.30)), V3((-s * 0.10, -0.92, -0.38)), V3((-s * 0.95, 0.0, -0.25))) for s in (-1, 1)]
            for h in g.hands:
                h.set((0.35, 0.40, 0.45, 0.50), 0.35)
            kw.update(hands=tuple(hs))
            if w == "wrong":
                q = 0.006 * S(26 * u) * ease(t, T("w2") + 0.45, T("w2") + 0.6) * (1 - ease(t, T("w2") + 1.0, T("w2") + 1.2))
                X = tr((q, DY, 0))
            if w == "hook2":                                    # the leg of straw goes out from under him
                k = ease(t, T("left") + 0.10, T("left") + 0.80)
                kw.update(feet=((-0.235 + 0.10 * k, -0.34 * k, 0.05 * k, 0.5 * k), (0.235, -0.02, 0, 0)), knees=(0.40 - 0.9 * k, 0.40), roll=-0.16 * k, drop=0.05 + 0.10 * k)
        if w == "your":
            a = T("got2")
            k = ease(t, t0, t0 + 0.55)
            face.update(nod=-0.30, smile=0.85, lids=1.0 * bk, gaze=(0, -4))
            X = tr((0, DY, 0))
            kw.update(lean=0.30 + 0.14 * k, drop=0.04, feet=((-0.24, 0.0, 0, 0), (0.24, -0.02, 0, 0)), knees=(0.4, 0.4))
            up = ease(t, a + 0.10, a + 0.60)
            hs = [G(M4 @ V3((s * 0.36, -0.52 + 0.16 * up, -0.40)), Dv(-s * 0.10, 0.25, 0.96), Dv(-s * 0.96, 0.05, 0.1)) for s in (-1, 1)]
            for h in g.hands:
                h.set((0.35, 0.38, 0.42, 0.48), 0.30)
            kw.update(hands=tuple(hs))
        if w == "hug":
            X = tr((0.17, DY + 0.40, 0))
        if w == "fall":
            a = T("fall") + 0.05
            k = min(1.0, max(0.0, (t - a) / 0.95)) ** 2.3
            after = max(0.0, t - a - 0.95)
            an = 1.47 * k - 0.07 * S(PI * min(1, after / 0.30)) * (after > 0)
            X = tr((0.0, DY + 0.42, 0.06 * k)) @ rot(-an, 4, "X")
            face.update(smile=0.9, jaw=0.35 * k, nod=-0.15)
        if w == "match":
            X = tr((0.0, DY + 0.42, 0.05)) @ rot(-1.47, 4, "X")
            k = ease(t, T("match") - 0.45, T("match") - 0.10)
            hp = X @ (V3((-0.46, -0.20, 1.05)).lerp(V3((-0.16, -0.62, 1.46)), k))
            Fh = (X.to_3x3() @ V3((0.55, -0.50, 0.62))).normalized()
            up_ = V3((0.05, 0.25, 0.97))
            up_ = (up_ - Fh * up_.dot(Fh)).normalized()
            s_ = g.hands[0].s
            g.hands[0].set((1.02, 1.05, 1.08, 1.12), -0.15)
            kw.update(hands=(G(hp, Fh, up_.cross(Fh) * s_), ("swing", 0.0)), hint=(0.9, 0.3, -0.3))
            face.update(smile=1.0, lids=(0.72 + 0.25 * ease(t, T("match") - 0.1, T("match") + 0.2)) * bk, nod=0.34, tilt=0.05 * S(9 * u) * (1 - ease(t, T("match"), T("match") + 0.3)), yaw=0.10)
        if w == "tied":
            ax, ay = M.TREE
            X = tr((ax + 0.80 * C(1.55 * PI), ay + 0.80 * S(1.55 * PI), M.ngz(ax + 0.13, ay - 0.8) - 0.02)) @ rot(0.157, 4, "Z")
            v = 0.24 * S(8.5 * u)
            q = ease(t, T("tied") - 0.1, T("tied") + 0.25)
            hs = G(X @ V3((-0.66 + 0.04 * v, -0.28, 2.02)), X.to_3x3() @ V3((-0.12 + v, -0.10, 0.98)), X.to_3x3() @ V3((-0.05, -0.99, -0.12)))
            g.hands[0].set((0.10, 0.06, 0.08, 0.14), 0.10)
            g.hands[1].set((0.30, 0.34, 0.38, 0.44), 0.30)
            hip = G(X @ V3((0.46, -0.12, 1.36)), X.to_3x3() @ V3((-0.72, -0.62, -0.30)), X.to_3x3() @ V3((-0.45, 0.50, -0.74)))
            kw.update(hands=(hs, hip), feet=((-0.17, -0.05, 0, 0), (0.17, -0.07, 0, 0)), hint=(0.8, 0.25, -0.6))
            face.update(smile=0.95, yaw=-0.12, tilt=0.12 * S(2.2 * u), nod=0.08)
            chest = X @ V3((0, 0, 1.5))
        if w in ("shade", "slide"):
            X = tr((HX + 0.46, 2.36, -0.55))
            k = ease(t, T("q5") - 0.1, T("q5") + 0.3)
            face.update(tilt=0.16 * k, smile=0.8, nod=-0.05, yaw=0.0)
            kw.update(lean=0.10, feet=((-0.17, 0.0, 0, 0), (0.17, -0.02, 0, 0)))
            if w == "slide":
                k = ease(t, t0 + 0.75, t1 - 9.0)
                face.update(smile=0.8 + 0.15 * k, lids=1.0 * bk)
                kw.update(lean=0.10 + 0.24 * k)
        face["jaw"] = max(face.get("jaw", 0.0), 0.80 * says)
        if both is not None and both != "red":
            hs = []
            for j, q_ in ((0, -1), (1, 1)):
                lo = X @ V3((q_ * 0.44, -0.30, 1.12))
                hi = X @ (V3((q_ * 0.50, -0.62, 1.80 if w != "back" else 1.70)) if w != "hook" else V3((q_ * 0.33, -0.50, 1.76))) + V3((0, 0, 0.02 * S(2.3 * t + j)))
                p_ = lo.lerp(hi, both) - V3((0, 0, 0.78 * (1 - (rise if w == "ask1" else 1.0))))
                hs.append((p_, M.clench(g.hands[j], p_, (0, 0, 1), (q_ * 0.25, -0.95, 0.15), 1 if j else -1, 1.3)))
            kw.update(hands=(hs[0][1], hs[1][1]))
            for (p_, _), k in zip(hs, ("redb", "blub")):
                need(k).set(tuple(p_ + V3((0, -0.01, -0.045))), (0.9, 0.35, 0), (0, -1, 0), 0.62, t, seed=0 if k == "redb" else 1.7)
        k_.pose(X, face, belt, **kw)
        st.hero = k_.eye
        if w == "rock" or w == "your":
            st.hero = k_.eye
        # ---- his light: the moon does the edges, the flames and a soft pale fill do the front
        e_ = k_.eye
        if w in ("hook", "ask1", "near"):
            fill(st, 0, e_ + V3((-0.95, -1.75, 0.35)), e_, 0.7, 26 * (0.12 if w == "near" else 1), warm), fill(st, 1, e_ + V3((1.05, -1.5, -0.35)), e_, 0.6, 17 * (0.5 if w == "near" else 1), ice)
        if w in ("back", "red", "blue"):
            fill(st, 0, (-1.5, -0.4, 2.3), (0, DY, 1.4), 0.9, 44, warm), fill(st, 1, (1.7, -0.2, 1.7), (0, DY, 1.3), 0.8, 30, ice)
        if w == "rock":
            fill(st, 0, e_ + V3((1.0, 1.7, 0.6)), e_, 0.7, 24, warm), fill(st, 1, e_ + V3((-1.1, 1.4, -0.2)), e_, 0.6, 20, ice)
        if w == "run":
            q = ease(t, t1 - 0.72, t1 - 0.1)
            fill(st, 1, e_ + V3((-1.1, 1.4, -0.2)), e_, 0.6, 20 * q, ice)
        if w == "glee":
            fill(st, 0, (-1.4, -1.6, 1.6), (0, DY, 1.3), 1.0, 70, warm), fill(st, 1, (2.2, -0.6, 1.0), (0, DY, 1.0), 0.8, 40, ice)
        if w == "your":
            fill(st, 0, e_ + V3((-0.9, -1.1, 0.1)), e_, 0.6, 14, warm), fill(st, 1, e_ + V3((1.0, -0.8, -0.3)), e_, 0.5, 11, ice)
        if w in ("ask2", "wrong", "hook2"):
            fill(st, 0, (-1.3, 0.2, 1.7), (0, DY, 0.6), 0.8, 38, pale), fill(st, 1, (1.5, 0.6, 0.9), (0, DY, 0.5), 0.7, 14, ice)
        if w == "match":
            fill(st, 0, e_ + V3((-0.8, 0.3, 1.3)), e_, 0.6, 15, warm), fill(st, 1, e_ + V3((1.0, -0.3, 0.9)), e_, 0.5, 13, ice)
        if w == "tied":
            fill(st, 0, X @ V3((-1.0, -2.6, 2.3)), X @ V3((0, 0, 1.5)), 1.0, 40, warm), fill(st, 1, X @ V3((1.8, -2.0, 1.4)), X @ V3((0, 0, 1.3)), 0.8, 24, ice)
        # ---- his flames
        c = {"ask1": V3((0, DY + 0.95, 1.95)), "hook": V3((0, DY + 1.0, 1.9)), "back": V3((0, DY + 0.8, 1.9)), "near": V3((0.05, -0.55, 1.70)), "rock": V3((chest.x, -10.4, chest.z + 0.4)), "run": V3((chest.x, -10.4, chest.z + 0.4)), "your": V3((0, DY + 1.1, 2.2)), "hug": V3((0, DY, 2.15)), "tied": chest + V3((0.4, -0.5, 0.75)),
             "fall": V3((0, DY + 0.9, 1.5)), "glee": V3((0, DY + 0.5, 2.0)), "match": V3((0, DY + 2.0, 0.95))}.get(w)
        if c is not None:
            r_ = {"near": 0.85, "hug": 1.7, "fall": 1.4, "tied": 1.15, "rock": 1.35, "run": 1.35, "glee": 1.5, "match": 1.0, "ask1": 1.15}.get(w, 1.15)
            on = 1.0
            if w == "run":
                on = ease(t, t1 - 0.80, t1 - 0.35)
            up = 0.0
            if w == "fall":
                q = max(0.0, t - T("fall") - 1.0)
                up = 0.55 * (1 - math.exp(-3 * q)) * S(PI * min(1, q / 1.1)) ** 0.5 if q > 0 else 0.0
            if w == "glee":
                up = 0.18 * abs(S(PI * (t - t0 - 0.15) / 0.62)) * (1 - ease(t, T("lets") - 0.25, T("lets") + 0.1))
            if w == "tied":
                on = 1.0
            need("flame").set(M.fires(c, t, r_, on, 1.15, 4, up), t, cam, {"near": 7, "tied": 16, "fall": 16}.get(w, 13))
    if w == "path":                                             # far away: four lights, no hands
        c = V3((float(M.px(1.0)), 1.6 - 2.6 * ease(t, T("lanterns") + 0.4, t1 + 0.4), 1.75))
        need("flame").set(M.fires(c, t, 1.0, 1.0, 1.25), t, cam, 14)
        st.hero = c
    if w == "near":
        st.hero = V3((0, -0.9, 1.6)).lerp(k_.eye, ease(t, T("werent") + 0.35, T("werent") + 0.9))
    if w == "run":
        st.hero = V3((-1.32, -9.4, 0.4)).lerp(V3((0, DY, 1.7)), 1 - ease(t, t0, t0 + 0.5))
        fill(st, 0, (cam.x - 0.6, cam.y + 1.5, 2.6), (-1.3, -9.4, 0.5), 1.2, 30, ice)
    # ------------------------------------------------ me
    if w == "back":
        q = need("me")
        q.pose(tr((0.66, -0.45, 0)) @ rot(PI - 0.24, 4, "Z"), dict(), nod=-0.10, hands=(("swing", 0.02), ("swing", -0.02)))
        fill(st, 2, (1.6, -2.0, 2.2), (0.3, -0.3, 1.2), 0.8, 9, ice)
    if w in ("hug", "fall"):
        q = need("me")
        if w == "hug":
            sw = 0.030 * S(2.4 * u) + 0.012 * S(5.1 * u)
            Xm, Xd = tr((-0.17 + sw, DY - 0.42, 0)) @ rot(PI, 4, "Z"), tr((0.17 + 0.3 * sw, DY + 0.42, 0))
            k_.g.pose(Xd, lean=0.62)                            # where his belt is when he bends down to me
            Td = k_.g.T.copy()
            q.g.pose(Xm, lean=0.60)
            Tm = q.g.T.copy()
            dh = (_belt(M, k_.g.hands[0], Tm @ V3((0.13, 0.155, 0.835)), Tm, -1, 1.3), _belt(M, k_.g.hands[1], Tm @ V3((-0.20, 0.05, 0.83)), Tm, 1, 1.3))
            mh = (_belt(M, q.g.hands[0], Td @ V3((0.18, 0.17, 0.875)), Td, -1, 1.0), _belt(M, q.g.hands[1], Td @ V3((-0.262, 0.02, 0.87)), Td, 1, 1.0))
            k_.pose(Xd, dict(nod=-0.30, smile=0.85, lids=0.85 * bk, yaw=0.45, gaze=(8, 6)), True, lean=0.62, drop=0.10, roll=0.4 * sw, feet=((-0.25, 0.10, 0, 0), (0.25, 0.24, 0, 0)), knees=(0.45, 0.45), hands=dh, hint=(0.9, 0.2, -0.5))
            q.pose(Xm, dict(nod=-0.35, lids=0.7, smile=0.0, yaw=0.5), True, lean=0.60, drop=0.03, roll=-0.5 * sw, feet=((-0.16, 0.16, 0, 0), (0.17, 0.42, 0.02, 0.25)), knees=(0.2, 0.2), hands=mh, hint=(0.9, 0.2, -0.5))
            st.hero = V3((0, DY, 1.3))
            fill(st, 0, cam + Dv(-1.4, 0.7, -0.2), (0, DY, 1.2), 1.0, 75, warm), fill(st, 1, cam + Dv(1.8, 0.2, -0.6), (0, DY, 1.1), 0.8, 45, ice)
        else:
            k = ease(t, T("fall") - 0.05, T("fall") + 0.45)
            z = ease(t, T("fall") + 0.60, T("fall") + 1.05)
            Xm = tr((-0.02, DY - 0.62 + 0.20 * k, 0)) @ rot(PI, 4, "Z")
            hs = [G(V3((s * 0.24, DY - 0.05 + 0.30 * k - 0.25 * z, 1.22 - 0.25 * z)), V3((0.1 * s, 0.95, 0.25 - 0.6 * z)), V3((-0.1 * s, 0.25, -0.95))) for s in (1, -1)]
            q.pose(Xm, dict(nod=-0.05 + 0.25 * z, lids=1.0, smile=0.1), True, lean=0.42 + 0.10 * k - 0.12 * z, drop=0.03 + 0.06 * z, feet=((-0.13, 0.30, 0.02, 0.2), (0.14, -0.10, 0, 0)), hands=tuple(hs))
            st.hero = V3((0, DY + 0.3 + 0.9 * ease(t, T("fall") + 0.4, T("fall") + 1.0), 0.9))
            fill(st, 0, (3.4, 0.4, 2.2), (0, DY + 1.0, 0.9), 1.0, 120, warm), fill(st, 1, (3.0, 4.6, 1.2), (0, DY + 1.0, 0.8), 0.9, 60, ice)
            a = T("fall") + 1.0
            need("chaff").set((0, DY + 1.9, 0.12), t - a, 4.2, 1.5, (0.35, 0.95, 0.06))
            pf = need("dust")
            for i in range(9):
                g_ = t - a
                y, s = DY + 0.7 + 0.28 * i, (1 if i % 2 else -1)
                if g_ <= 0:
                    pf.set(i, (0, 0, -300), cam, 0.1, 0.0, (0, 0, 0))
                else:
                    r_ = 0.30 + 0.75 * (1 - math.exp(-2.6 * g_))
                    pf.set(i, (0.30 * s + s * 0.7 * (1 - math.exp(-3 * g_)), y, 0.16 + 0.20 * g_), cam, r_, 0.95 * math.exp(-1.1 * g_) * ease(g_, 0, 0.08), (0.230, 0.245, 0.262), 0.4 * g_)
    if w in ("ask2", "wrong", "hook2"):                         # looking down: his two legs, my two feet
        q = need("me")
        a, side = (T("w2"), 1) if w == "wrong" else (T("left") - 0.30, -1)
        k = ease(t, a + 0.05, a + 0.42) if w != "ask2" else 0.0
        pull = ease(t, a + 0.42, a + 1.05) if w != "ask2" else 0.0
        me_y = DY - 1.26
        # my foot goes round the outside of his ankle and pulls it back to me
        ft = [[-0.13, -0.27, 0.0, 0.0], [0.13, -0.24, 0.0, 0.0]]    # my own frame: my right is -x
        i = 0 if side > 0 else 1
        tug = 0.02 * S(26 * u) * pull * (1 - ease(t, a + 1.0, a + 1.2)) if w == "wrong" else 0.0
        tgt = (-0.375 if side > 0 else 0.375, -1.07 + (0.34 * pull if w == "hook2" else 0) + tug, 0.055, 0.12)
        q0 = ft[i]
        ft[i] = [q0[j] + (tgt[j] - q0[j]) * k for j in range(4)]
        ft[i][2] += 0.07 * S(PI * k)
        q.pose(tr((0.0, me_y, 0)) @ rot(PI, 4, "Z"), None, True, False, False, lean=0.10, feet=tuple(tuple(v) for v in ft), hands=(None, None))
        for e in (q.g.root, q.g.head, *q.g.arms[0], *q.g.arms[1], *[h.root for h in q.g.hands]):
            e.matrix_world = M.FAR
        hs = {}
        for s, n_ in ((1, "hr"), (-1, "hl")):
            h = need(n_)
            at, outw = _girth(st, k_, s * 0.52)                 # where the belt really is
            at += outw * 0.016
            hs[s] = at
            h.set((0.98, 1.0, 1.03, 1.08), 0.75)
            ax = outw.cross(k_.g.T.to_3x3() @ V3((0, 0, 1))).normalized() * -1
            ax = ax if ax.x > 0 else -ax
            h.place(M.clench(h, at, ax * s, V3((0, 0.55, -0.80)), s, 1.0), M4 @ V3((s * 0.34, -0.42, 0.06)))
        st.hero = V3((0, DY - 0.05, 0.40))
        if w == "hook2" and pull > 0.05:
            need("chaff").set((-0.28, DY - 0.45, 0.14), t - a - 0.45, 1.5, 0.55, (0.08, 0.10, 0.05))
    if w == "red":
        h = need("hr")
        a = T("red")
        k, z = ease(t, t0, a - 0.02), ease(t, a + 0.16, a + 0.62)
        g0 = V3((-0.30, DY - 0.62, 1.42)) + V3((0, -0.02, -0.075))
        g1 = M4 @ V3((0.06, -0.20, -0.46))
        p_ = (M4 @ V3((0.30, -0.42, -0.36))).lerp(g0 + V3((0, 0, -0.02)), k).lerp(g1, z)
        c_ = 0.35 + 0.65 * ease(t, a - 0.12, a + 0.05)
        X_ = M.clench(h, p_, (0, 0.10, 1), Dv(-0.55, 0.10, -0.80), 1)
        h.set((1.0 * c_, 1.02 * c_, 1.05 * c_, 1.1 * c_), 0.8 * c_)
        h.place(X_, M4 @ V3((0.34, -0.50, 0.10)))
        b_ = V3((-0.30, DY - 0.64, 1.40)).lerp(p_ + V3((0, 0, -0.03)), ease(t, a - 0.02, a + 0.16))   # it hangs from his fist until mine has it
        need("redb").set(tuple(b_), (0.9, 0.35, 0), (0, -1, 0), 0.62, t)
        st.hero = p_
    if w == "blue" and t < T("blue") + 0.42:
        k = ease(t, t0 + 0.20, T("blue") + 0.40)
        need("blub")
        M.flat(st.got["blub"], (-0.10 - 0.42 * k, DY - 0.42 + 0.22 * k, 1.13), (0.10 + 0.42 * k, DY - 0.42 + 0.22 * k, 1.13), 0.16 * (1 - k) + 0.02, bow=0.02 + 0.13 * k)
    if w == "blue":
        st.hero = V3((0, DY - 0.35, 1.15))
    # ------------------------------------------------ the next morning
    if w in ("tied", "morn", "broom", "close"):
        need("band").set(1.16 if w == "tied" else 1.25, 0.70 if w == "tied" else 0.030)
    if w in ("morn", "broom", "close"):
        ax, ay = M.TREE
        a = 1.55 * PI
        r_ = M.trunk(1.25, a) + 0.040
        need("broom").set(tr((ax + C(a) * r_, ay + S(a) * r_, M.ngz(ax, ay) - 0.05 + 1.33)) @ rot(a + PI / 2 + 0.05, 4, "Z") @ rot(0.05, 4, "Y") @ rot(-0.05, 4, "X"))
        st.hero = st.got["broom"].root.matrix_world.translation + V3((0, 0, -0.15))
        if w == "morn":
            st.hero = V3((-0.4, 1.6, 0.0)).lerp(st.hero, ease(t, T("look") - 0.2, T("look") + 0.4))
        if w == "close":
            st.hero = st.got["broom"].root.matrix_world @ V3((0, -0.02, 0.10 - 0.42 * ease(t, t0 + 0.5, t1 - 0.6)))
            fill(st, 0, cam + V3((0.5, -0.3, 0.6)), st.hero, 0.5, 5, warm)
    if w == "sweep":                                            # it is a good broom
        q = need("broom")
        ph = 2 * PI * (u + 0.10) / 1.12
        x = 0.30 * S(ph)
        lift = 0.10 * max(0.0, -C(ph)) ** 1.5
        base = V3((0.02 + x, DY - 0.35 + 0.06 * C(ph), 0.0))
        top = M4 @ V3((0.02 + 0.05 * S(ph), -0.30, -0.40))
        d3 = (top - (base + V3((0, 0, 0.02 + lift)))).normalized()
        X_ = (V3((1, 0, 0)) - d3 * d3.x).normalized()
        Y_ = d3.cross(X_)
        R_ = Matrix((X_, Y_, d3)).transposed().to_4x4() @ rot(-0.35 * C(ph), 4, "Y")
        O_ = base + V3((0, 0, 0.015 + lift)) + d3 * 0.44
        q.set(tr(O_) @ R_)
        for s, n_, z in ((1, "hr", 0.292), (-1, "hl", 0.190)):
            h = need(n_)
            at = O_ + d3 * z
            h.place(M.clench(h, at, d3 * s, Dv(-s * 0.62, 0.62, -0.42), s, 1.0), M4 @ V3((s * 0.36, -0.44, 0.05)))
        st.hero = O_ + d3 * -0.1
        lf = _leaves(st, M, need)
        lf(u, DY)
    # ------------------------------------------------ my room
    if homes:
        r_ = need("room")
        sl = 0.0
        if w == "slide":
            sl = 0.78 * ease(t, t0 + 0.22, t0 + 1.02)
        r_.set(True, sl)
        X_ = HX
        k = ease(t, t0, t0 + 0.45) if w == "shade" else 1.0
        fk = 1 - 0.30 * max(0.0, S(23 * t) * S(7.7 * t)) * (1 - ease(t, t0 + 0.4, t0 + 0.8)) if w == "shade" else 1.0
        fill(st, 0, (X_ - 1.4, -1.2, 2.3), (X_, 1.4, 0.8), 1.2, 30 if w == "home" else 30 - 22 * k, (1.0, 0.78, 0.52))
        if w != "home":
            st.back.data.energy, st.back.location = 760 * k * fk * (1 + 0.07 * S(9 * t) + 0.04 * S(17 * t)), (X_ + 0.52, 6.7, 1.65)
        br_ = need("broom")
        if w == "home":
            fill(st, 1, (X_ + 0.2, -0.6, 1.9), (X_ + 1.2, 1.5, 0.5), 0.6, 13, (1.0, 0.82, 0.60))
            br_.set(tr((X_ + 1.24, 1.53, 0.485)) @ rot(-0.10, 4, "Y") @ rot(0.06, 4, "X"))
        st.hero = V3((X_ + 1.0, 1.5, 0.8)) if w == "home" else V3((X_, 1.6, 1.4))
        if w == "slide":
            st.hero = V3((X_, 1.6, 1.4)).lerp(k_.eye, ease(t, t0 + 0.4, t0 + 0.9))
            q = ease(t, t0 + 0.45, t0 + 1.05)
            fill(st, 1, k_.eye + V3((0.40, -0.20, -0.30)), k_.eye, 0.15, 1.6 * q, ice), fill(st, 2, k_.eye + V3((0.06, -0.24, 0.40)), k_.eye, 0.15, 1.7 * q, warm)
            need("flame").set(M.fires((X_ + 0.5, 3.9, 1.75), t, 0.85, 1.0, 1.0), t, cam, 5)
    # ------------------------------------------------ the lens
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * {"hook": 1.6, "ask1": 2.0, "path": 2.4, "ask2": 3.0, "wrong": 3.0, "hook2": 3.0, "bus": 2.4, "mount": 2.4, "doors": 2.4, "hug": 2.4, "fall": 2.4, "glee": 2.4, "shade": 2.4, "home": 2.0, "rock": 2.0, "sweep": 2.6, "red": 2.4, "blue": 2.4, "match": 2.0, "tied": 2.0, "morn": 2.2, "broom": 1.6, "close": 2.2, "run": 2.6}.get(w, 1.8)
    bpy.context.view_layer.update()
    st.cam_o.data.dof.focus_distance = focus(st, f)


def _girth(st, k_, a):
    """A point on the outside of his blue belt, at the angle a from the middle of his belly (+ = image-right when he faces us), and the way out from there."""
    import numpy as np
    from mathutils import Vector as V3
    if not hasattr(st, "ring_"):
        import bpy
        bpy.context.view_layer.update()                         # he has only just been posed: without this the belt is still where it was before
        T_ = k_.g.T.inverted()
        P = np.array([T_ @ (o.matrix_world @ v.co) for o in k_.sat if o.type == "MESH" for v in o.data.vertices])
        z = np.median(P[:, 2])
        st.ring_ = P[np.abs(P[:, 2] - z) < 0.05]
    P = st.ring_
    th = np.arctan2(P[:, 0], -P[:, 1])
    j = np.nonzero(np.abs(th - a) < 0.09)[0]
    r = np.hypot(P[j, 0], P[j, 1])
    c = P[j][r > np.quantile(r, 0.7)].mean(0)
    p, q = k_.g.T @ V3(c), k_.g.T @ V3(c * (1.10, 1.10, 1.0))
    return p, (q - p).normalized()


def _belt(M, h, at, T, i, k):
    """A fist that has hold of a belt from outside. T: the frame of whoever wears it."""
    R = T.to_3x3().normalized()
    from mathutils import Vector as V3
    p = T.inverted() @ at
    out = R @ V3((p.x, p.y, 0)).normalized()
    ax = R @ V3((-p.y, p.x, 0)).normalized()
    return M.clench(h, at + out * 0.02, ax * i, R @ V3((0, 0, -1)), i, k)


def _leaves(st, M, need):
    """Dry leaves on the path, and what the broom does to them."""
    import numpy as np
    if "leaf" not in st.got:
        st.got["leaf"] = M.Leaves("g_leaf", 90, st.m["leafx"], 8)
        st.make["leaf"] = lambda: st.got["leaf"]
        r = np.random.default_rng(3)
        st.lp = np.column_stack([r.uniform(-0.62, 0.62, 90), r.uniform(-0.55, 0.42, 90), np.full(90, 0.012)])
        st.lr = r.random((90, 3))
    lf = st.got["leaf"]

    def go(u, y0):
        P = st.lp.copy()
        P[:, 1] += y0 - 0.35
        for n in range(4):                                      # each stroke takes the ones in its way over to the right
            a = (n + 0.0) * 1.12 - 0.10 - 0.28
            for i in range(90):
                x0 = st.lp[i, 0]
                hit = a + 0.56 * (x0 + 0.30) / 0.60
                if abs(st.lp[i, 1]) < 0.20 and -0.34 < x0 < 0.34 and st.lr[i, 0] > 0.10 and n == 0 or (n == 1 and abs(st.lp[i, 1]) < 0.34 and -0.34 < x0 < 0.34):
                    q = max(0.0, u - hit)
                    if q > 0 and (n == 0 or abs(st.lp[i, 1]) >= 0.20):
                        s = 1 - math.exp(-3.2 * q)
                        P[i, 0] = max(P[i, 0], x0 + (0.55 + 0.75 * st.lr[i, 1]) * s)
                        P[i, 1] += (st.lr[i, 2] - 0.3) * 0.35 * s
                        P[i, 2] = 0.012 + 0.22 * st.lr[i, 1] * math.sin(PI * min(1, q / 0.7)) * (q < 0.7)
        lf.set(P, st.lp)
    return go


def focus(st, f):
    from mathutils import Vector as V3
    return max(0.12, -(f["cam"].inverted() @ V3(st.hero)).z)


PAIRS = [("dok", "me"), ("dok", "hand"), ("dok", "hand2"), ("me", "hand"), ("me", "hand2"), ("man", "bus"), ("dok", "room"), ("hand", "broom"), ("hand2", "broom"), ("me", "tree"), ("dok", "tree")]


def movers(st):
    import gogae as M
    for k in ("pas", "dok", "me", "man", "bus", "room", "broom", "hr", "hl"):
        if k not in st.got:
            st.got[k] = st.make[k]()
    g = st.got
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(dok=g["dok"].objs(), me=g["me"].objs(), man=g["man"].objs(), bus=mesh(g["bus"].root), room=mesh(g["room"].root), broom=g["broom"].objs(), hand=g["hr"].objs(), hand2=g["hl"].objs(), tree=mesh(g["pas"].tree)), \
        ("dk_", "na_", "gs_", "l_", "h_", "ghr", "ghl", "g_dseat", "g_wheel", "g_ground", "g_low", "g_grass", "g_boulder", "g_redb", "g_blub", "g_bound")


def _camera():
    X, H_ = BX, HX
    A1 = ((0.10, -0.42, 1.52), (0.0, DY, 1.70), 27)
    K2 = ((0.0, DY - 0.98, 1.60), (0.0, DY - 0.10, 0.42), 22)
    keys = dict(
        hook=[(0, (0.12, 0.42, 1.60), (0.0, DY, 1.98), 25), (0.35, (0.10, 0.44, 1.60), (0.0, DY - 0.2, 1.92), 25), (1, (0.06, 0.30, 1.60), (0.0, DY - 0.2, 1.86), 25)],
        back=[(0, (0.74, -2.75, 1.78), (0.10, DY, 1.42), 30), (1, (0.70, -2.55, 1.76), (0.10, DY, 1.44), 31)],
        bus=[(0, (X + 7.4, -6.4, 1.25), (X + 1.3, 0.0, 1.70), 24), (1, (X + 7.3, -6.3, 1.28), (X + 1.5, 0.0, 1.70), 25)],
        mount=[(0, (X + 7.55, -3.05, 1.30), (X + 7.05, 4.0, 2.55), 25), (1, (X + 7.50, -2.85, 1.34), (X + 7.05, 4.0, 3.05), 25)],
        driver=[(0, (X + 3.16, -1.72, 1.58), (X + 3.02, 0.45, 1.68), 37), (1, (X + 3.18, -1.56, 1.60), (X + 3.02, 0.45, 1.70), 40)],
        dont=[(0, (X + 3.44, -0.90, 1.66), (X + 3.01, 0.45, 1.76), 47), (1, (X + 3.42, -0.84, 1.67), (X + 3.01, 0.45, 1.76), 50)],
        knee=[(0, (X + 3.46, -0.86, 1.50), (X + 3.24, 0.36, 1.06), 46), (1, (X + 3.46, -0.82, 1.49), (X + 3.24, 0.36, 1.06), 47)],
        tie=[(0, (X + 3.28, -1.35, 1.60), (X + 3.04, 0.40, 1.64), 42), (1, (X + 3.28, -1.10, 1.63), (X + 3.04, 0.40, 1.67), 44)],
        doors=[(0, (X + 3.45, -3.25, 1.55), (X + 3.05, 0.0, 1.62), 34), (0.5, (X + 3.42, -3.30, 1.55), (X + 3.05, 0.0, 1.62), 34), (1, (X + 3.40, -3.40, 1.55), (X + 3.20, 0.0, 1.85), 32)],
        path=[(0, (0.0, -15.6, -0.25), (0.3, 0.0, 1.05), 27), (1, (0.1, -13.2, 0.10), (0.15, 0.0, 1.20), 28)],
        near=[(0, (0.10, -3.9, 1.42), (0.05, 0.4, 1.62), 28), (1, (0.08, -3.1, 1.44), (0.05, 0.5, 1.78), 28)],
        ask1=[("q1-0.25", *A1), ("c1", (0.10, -0.36, 1.52), (0.0, DY, 1.70), 27), ("w1-0.11", (0.09, -0.30, 1.52), (0.0, DY, 1.70), 27)],
        run=[(0, (0.09, -0.30, 1.52), (0.0, DY, 1.62), 24), (0.12, (0.05, -0.55, 1.56), (-3.0, -2.2, 1.40), 23), (0.21, (0.02, -0.95, 1.56), (-0.6, -7.0, 0.85), 23), (0.60, (-0.55, -3.70, 1.44), (-1.25, -10.0, 0.55), 23), (1, (-0.98, -6.55, 0.62), (-1.38, -10.0, 0.40), 24)],
        rock=[(0, (-1.02, -6.95, 0.42), (-1.32, -9.4, 0.32), 27), (0.32, (-1.03, -7.05, 0.42), (-1.32, -9.4, 0.36), 28), (0.62, (-1.05, -7.15, 0.62), (-1.32, -9.4, 0.62), 28), (1, (-1.10, -7.5, 1.70), (-1.6, -14.0, 6.4), 27)],
        glee=[(0, (0.95, -1.50, 0.62), (0.0, DY, 1.24), 28), (1, (0.85, -1.36, 0.66), (0.0, DY, 1.26), 28)],
        red=[(0, (0.04, DY - 1.80, 1.56), (-0.10, DY - 0.40, 1.42), 25), (1, (0.04, DY - 1.82, 1.56), (-0.06, DY - 0.40, 1.38), 25)],
        blue=[(0, (0.18, DY - 1.75, 1.32), (0.0, DY, 1.22), 27), (1, (0.16, DY - 1.70, 1.32), (0.0, DY, 1.24), 28)],
        hug=[(0, (3.0, DY - 1.5, 1.22), (0.0, DY + 0.05, 1.18), 32), (0.5, (3.3, DY - 0.2, 1.22), (0.0, DY + 0.05, 1.18), 32), (1, (3.15, DY + 1.0, 1.22), (0.0, DY + 0.05, 1.18), 32)],
        ask2=[("d4-0.15", *K2), ("c2", (0.0, DY - 0.97, 1.59), (0.0, DY - 0.10, 0.42), 22), ("w2-0.11", (0.0, DY - 0.96, 1.58), (0.0, DY - 0.10, 0.42), 22)],
        wrong=[(0, (0.0, DY - 0.96, 1.58), (0.02, DY - 0.12, 0.40), 23), (1, (0.02, DY - 0.94, 1.50), (0.06, DY - 0.14, 0.34), 24)],
        your=[(0, (0.0, DY - 1.42, 1.46), (0.0, DY - 0.30, 1.72), 26), (0.42, (0.0, DY - 1.36, 1.50), (0.0, DY - 0.34, 1.78), 27), (0.58, (0.0, DY - 1.34, 1.62), (0.0, DY - 0.34, 1.86), 27), (1, (0.02, DY - 1.10, 2.85), (0.8, DY + 4.0, 7.2), 25)],
        hook2=[(0, (0.0, DY - 0.96, 1.58), (-0.02, DY - 0.12, 0.40), 23), (1, (-0.02, DY - 0.94, 1.48), (-0.08, DY - 0.18, 0.32), 24)],
        fall=[(0, (4.6, DY + 0.25, 1.12), (0.0, DY + 0.35, 1.14), 28), (0.45, (4.6, DY + 0.55, 1.10), (0.0, DY + 0.90, 1.00), 26), (1, (4.6, DY + 1.05, 1.02), (0.0, DY + 1.34, 0.80), 25)],
        match=[(0, (0.62, DY + 1.55, 1.52), (0.0, DY + 2.32, 0.26), 27), (1, (0.55, DY + 1.60, 1.40), (0.0, DY + 2.32, 0.28), 29)],
        tied=[(0, (-1.85, 1.95, 1.62), (-2.98, 5.35, 1.78), 28), (1, (-1.35, 0.85, 1.62), (-2.90, 5.4, 1.90), 28)],
        morn=[(0, (0.35, -1.25, 1.42), (-0.45, 1.55, 0.05), 25), (0.45, (0.30, -0.85, 1.45), (-0.95, 2.6, 0.30), 25), (1, (0.10, 0.10, 1.52), (-3.0, 6.0, 1.45), 27)],
        broom=[(0, (-1.75, 3.35, 1.45), (-3.20, 5.60, 1.30), 34), (1, (-1.95, 3.65, 1.42), (-3.22, 5.60, 1.26), 37)],
        close=[(0, (-2.72, 4.62, 1.58), (-3.17, 5.52, 1.47), 42), (0.35, (-2.72, 4.62, 1.52), (-3.17, 5.52, 1.38), 42), (1, (-2.76, 4.74, 1.42), (-3.18, 5.52, 1.27), 41)],
        sweep=[(0, (0.02, DY - 1.12, 1.24), (0.04, DY - 0.36, 0.16), 21), (1, (0.02, DY - 1.08, 1.24), (0.08, DY - 0.34, 0.18), 21)],
        home=[(0, (H_ + 0.55, -1.45, 1.05), (H_ + 0.95, 1.6, 0.82), 31), (1, (H_ + 0.45, -1.70, 1.15), (H_ + 0.62, 1.6, 1.05), 30)],
        shade=[(0, (H_ + 0.45, -1.70, 1.15), (H_ + 0.52, 1.6, 1.20), 30), (1, (H_ + 0.45, -1.35, 1.24), (H_ + 0.50, 1.6, 1.32), 31)],
        slide=[(0, (H_ + 0.45, -1.35, 1.24), (H_ + 0.50, 1.6, 1.32), 31), (0.45, (H_ + 0.50, -0.80, 1.28), (H_ + 0.50, 1.9, 1.38), 30), (1, (H_ + 0.56, 0.55, 1.32), (H_ + 0.48, 2.3, 1.44), 27)],
    )
    out = []
    for a, b, n in SHOTS:
        for i, k in enumerate(keys[n]):
            s = k[0]
            if isinstance(s, str):
                if n in ("ask1", "ask2") and a.startswith("rw"):    # back at the question the picture stands still
                    if i < len(keys[n]) - 1:
                        continue
                    out += [(a, *look(*k[1:4], "cut")), (_at(b, -0.01), *look(*k[1:4]))]
                    continue
                out.append((s, *look(*k[1:4], *(("cut",) if i == 0 else ()))))
                continue
            out.append(((a, b, s), *look(*k[1:4], *(("cut",) if i == 0 else ()))))
    return out


def _at(a, d):
    """A mark a little earlier or later: "b1-0.15", -0.01 -> "b1-0.16"."""
    import re
    q = re.match(r"^(.*?)([+-]\d+\.?\d*)?$", a)
    return f"{q.group(1)}{float(q.group(2) or 0) + d:+.3f}"


def _timed(K):
    """Keys given as a part of a shot get their time in seconds (the narration is recorded, the marks stand)."""
    import dstage
    T = dstage.Clock(dict(slug="wrestle"))
    out = []
    for q in K:
        if isinstance(q[0], tuple):
            a, b, s = q[0]
            a = T(a)
            b = END if b.startswith("end") else T(b)
            q = (f"{a + (b - a - 0.012) * s:.3f}", *q[1:])
        out.append(q)
    return out


ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
CAPS = []


def one(name, at, long, vol, hit=0.0, **k):
    """One sound; `hit` is where in the file its first strike lies, so that `at` is what the eye sees."""
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


OUT = 0.26
MIX = [
    # hook: the pass, the cold flames, two belts
    ("pass_night", "0", "b1-0.15", OUT, LOOP), ("fire_wisp", "0", "b1-0.15", 0.15, LOOP), one("belt_take", "want-0.05", 1.0, 0.30, 0.55, start=0.30),
    # the last stop
    ("bus_in", "b1-0.15", "house-0.15", 0.46, dict(loop=False, fade=0.05, fadein=0.03)),
    ("pass_night", "house-0.15", "p1-0.20", 0.22, LOOP), ("bus_idle", "house-0.15", "p1-0.20", 0.16, dict(fade=0.05, fadein=0.03, lp=700)),
    ("bus_idle", "p1-0.20", "p2_e+0.10", 0.22, LOOP), one("hand_pats2", "leg+0.02", 0.30, 0.18, 0.02),
    ("pass_night", "p2_e+0.10", "b3-0.12", 0.18, LOOP), ("bus_idle", "p2_e+0.10", "didnt-0.10", 0.16, dict(fade=0.3, fadein=0.03, lp=900)), one("bus_out", "didnt-0.62", 2.9, 0.56, 0.02, fade=0.10),
    # halfway up
    ("pass_night", "b3-0.12", "q1-0.25", 0.30, LOOP), ("bus_out", "b3-0.12", "lanterns-0.10", 0.20, dict(loop=False, fade=0.8, fadein=0.05, start=3.55, lp=600)),
    ("fire_wisp", "b3-0.12", "werent-0.30", 0.07, dict(fade=0.05, fadein=0.03, lp=1200)), ("fire_wisp", "werent-0.30", "q1-0.25", 0.24, LOOP), one("fire_pop", "werent+0.20", 1.4, 0.40, 0.02),
    # question one
    ("pass_night", "q1-0.25", "w1-0.10", 0.24, LOOP), ("fire_wisp", "q1-0.25", "w1-0.10", 0.17, LOOP), one("big_stomps", "hey-0.02", 0.50, 0.48, 0.03, fade=0.15), one("belt_take", "q1_e+0.05", 0.60, 0.26, 0.55, start=0.40),
    # no thank you
    ("pass_night", "w1-0.10", "got1+1.60", 0.22, LOOP), ("pass_run", "w1-0.02", "q2-0.10", 0.44, dict(loop=False, fade=0.10, fadein=0.002)), one("breath_in", "q2-0.20", 1.2, 0.0),
    ("fire_wisp", "q2-0.22", "got1+1.60", 0.16, LOOP), one("big_grab", "got1+0.30", 1.35, 0.74, 0.02, fade=0.05),
    ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE),
    ("pass_night", "rw1", "d1-0.15", 0.24, LOOP), ("fire_wisp", "rw1", "d1-0.15", 0.17, LOOP),
    # he is so happy. Two belts
    ("pass_night", "d1-0.15", "d4-0.15", 0.17, LOOP), ("buk_beat", "d1+0.62", "c2-0.10", 0.30, dict(loop=False, fade=0.5, fadein=0.002)), one("big_stomps", "d1+0.62", 2.1, 0.44, 0.03, fade=0.1),
    one("belt_take", "red-0.02", 1.0, 0.44, 0.02), one("belt_snap", "blue+0.42", 1.1, 0.56, 0.05),
    # hold
    ("hold_strain", "d3-0.15", "w2-0.10", 0.26, LOOP), ("pass_night", "d4-0.15", "w2-0.10", 0.17, LOOP),
    # question two: his good leg; up we go again
    ("pass_night", "w2-0.10", "got2+1.60", 0.20, LOOP), one("hook_dull", "w2+0.42", 0.95, 0.66, 0.02), one("hold_strain", "w2+0.55", 0.9, 0.30, fade=0.1), ("fire_wisp", "q3-0.20", "got2+1.60", 0.16, LOOP),
    one("big_grab", "got2+0.12", 1.38, 0.74, 0.02, fade=0.05),
    ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE),
    ("pass_night", "rw2", "e1-0.15", 0.20, LOOP), ("hold_strain", "rw2", "left+0.10", 0.22, LOOP),
    # his right, my left
    ("pass_night", "e1-0.15", "f1-0.15", 0.20, LOOP), one("hook_straw", "left+0.12", 1.5, 0.58, 0.02, fade=0.1), ("straw_fall", "fall+0.44", "q4+0.90", 0.70, dict(loop=False, fade=0.6, fadein=0.05)),
    ("fire_wisp", "fall-0.05", "f1-0.15", 0.13, LOOP), one("belt_tie", "tied+0.55", 2.1, 0.40, 0.05),
    # morning
    ("pass_day", "f1-0.15", "g2-0.15", 0.26, LOOP), ("sweep_sand", "g1-0.15", "g2-0.15", 0.32, dict(loop=False, fade=0.05, fadein=0.03)),
    # home
    ("room_wood", "g2-0.15", "tip+0.30", 0.26, LOOP), ("fire_wisp", "q5-0.35", "end", 0.17, dict(fade=0.05, fadein=0.35)), one("fire_pop", "q5-0.30", 1.4, 0.24, 0.02),
    one("paper_slide", "tip+0.22", 1.55, 0.56, 0.033, rate=1.5), ("pass_night", "tip+0.25", "end", OUT, dict(fade=0.05, fadein=0.5)),
]
MIX = [q for q in MIX if q[3] > 0]
SOUND = dict(drone=[("0", 0.32), ("want", 0.36), ("b1-0.15", 0.06), ("p1-0.20", 0.10), ("p2-0.22", 0.30), ("leg-0.20", 0.14), ("tie-0.15", 0.30), ("didnt", 0.22), ("b3-0.12", 0.18), ("lanterns", 0.36), ("werent", 0.52), ("q1-0.25", 0.30),
                    ("c1", 0.42), ("w1", 0.22), ("q2-0.20", 0.34), ("got1", 0.48), ("rw1", 0.12), ("d1-0.15", 0.05), ("d4-0.15", 0.20), ("c2", 0.42), ("w2", 0.24), ("q3-0.20", 0.38), ("got2", 0.48), ("rw2", 0.12), ("e1-0.15", 0.24),
                    ("fall", 0.05), ("f1-0.15", 0.02), ("g2-0.15", 0.05), ("q5-0.35", 0.36), ("tip", 0.42)],
             booms=[("werent+0.10", 0.36), ("hey-0.05", 0.42), ("q2-0.18", 0.40), ("got1+0.34", 0.45), ("q3-0.18", 0.34), ("got2+0.16", 0.45), ("fall+1.0", 0.45), ("q5-0.30", 0.22)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[])

SAY = [
    dict(id="a1", text="Hey! ... You want to wrestle?", voice="dok", pre=0.35, post=0.50, marks={"want": "You"}),
    dict(id="a2", text="If he ever asks you that ... don't say no.", post=0.85, marks={"dont": "don't"}),
    dict(id="b1", text="The last bus stops here. My house is on the other side of the mountain.", post=0.50, marks={"house": "house"}),
    dict(id="p1", text="You're walking? ... Then listen. There's a big man up on the pass. He'll ask you to wrestle.", voice="driver", post=0.45, marks={"listen": "listen", "big": "big"}),
    dict(id="p2", text="Don't say no. ... His right leg is no good. ... And when you've won, tie him to the tree. ... And leave him there.", voice="driver", post=0.40, marks={"leg": "right", "tie": "tie", "leave": "leave"}),
    dict(id="b2", text="I laughed. ... He didn't.", post=0.65, marks={"didnt": "didn't"}),
    dict(id="b3", text="Halfway up, I saw blue lanterns. ... They weren't lanterns.", post=0.70, marks={"lanterns": "blue", "werent": "weren't"}),
    dict(id="q1", text="Hey! ... You want to wrestle?", voice="dok", pre=0.30, post=0.45, marks={"hey": "Hey"}),
    dict(id="c1", hold=6.0),
    dict(id="w1", text="Nope!", pre=0.1, post=0.25),
    dict(id="run", hold=3.0),
    dict(id="q2", text="Back already?", voice="dok2", post=0.30),
    dict(id="got1", hold=2.1),
    dict(id="rw1", hold=1.7),
    dict(id="d1", text="Okay. ... Okay. ... Let's wrestle.", pre=1.7, post=0.50, marks={"lets": "Let's"}),
    dict(id="d2", text="I get the red belt. He takes the blue one.", post=0.50, marks={"red": "red", "blue": "blue"}),
    dict(id="d3", text="It's like hugging a tree.", post=0.55, marks={"tree": "tree"}),
    dict(id="d4", text="His right leg is no good. ... His right leg.", post=0.35, marks={"good": "good"}),
    dict(id="c2", hold=6.0),
    dict(id="w2", text="The right one!", gain=0.72, pre=0.1, post=0.70),
    dict(id="q3", text="That's YOUR right.", voice="dok2", post=0.30),
    dict(id="got2", hold=2.1),
    dict(id="rw2", hold=1.7),
    dict(id="e1", text="His right. ... My left.", pre=1.7, post=0.35, marks={"left": "left"}),
    dict(id="fall", hold=2.3),
    dict(id="q4", text="Ha! ... Good match!", voice="dok", post=0.55, marks={"match": "Good"}),
    dict(id="e2", text="I tied him to the old tree, with his own belt.", post=0.85, marks={"tied": "tied", "belt": "belt"}),
    dict(id="f1", text="In the morning I went back to look.", post=0.55, marks={"look": "look"}),
    dict(id="f2", text="It was a broom. ... Just an old broom, tied to a tree.", post=0.70, marks={"broom": "broom", "just": "Just"}),
    dict(id="g1", text="And honestly ... it was a good broom.", post=0.60, marks={"honest": "honestly", "good2": "good"}),
    dict(id="g2", text="So I took it home.", post=1.40, marks={"home": "home"}),
    dict(id="q5", text="Best of three?", voice="dok2", post=0.20),
    dict(id="tip", hold=1.6),
]

EP = dict(
    slug="wrestle", look="dal", build=build, animate=animate, focus=focus, movers=movers, camera=_timed(_camera()), black_from=None, live=True, cap_y=CAPS,
    spoken={},
    black=[("got1+1.60", "rw1"), ("got2+1.60", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.75", "rw2")],
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="RUN", b="WRESTLE", wrong="a", rewind="rw1", again="d1-0.15"),
             dict(id="c2", title="WHICH LEG DO YOU HOOK?", a="THE ONE ON MY LEFT", b="THE ONE ON MY RIGHT", wrong="b", rewind="rw2", again="e1-0.15")],
    pairs=PAIRS,
    mix=MIX, sound=SOUND,
    say=SAY,
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
