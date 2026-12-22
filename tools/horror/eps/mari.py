"""Nightmare Minutes EP21, told: Nothing Rhymes With It (the Mari Lwyd, Wales). No blood, nobody is hurt on screen.
Welsh midwinter custom: a horse's skull on a pole under a white sheet, carried from house to house; whoever is inside must answer its verses in rhyme,
or let it in. In the real custom she is welcome and brings luck. The two children, the late uncle and the last verse are ours."""
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

_V = HERE.parents[1] / "assets/horror/mari_vo.json"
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


# (from, until, name of the shot, inside or outside)
SHOTS = (("0", "dont-0.15", "hook", "out"), ("dont-0.15", "a2-0.30", "glass", "in"), ("a2-0.30", "real-0.45", "street", "out"), ("real-0.45", "pole-0.35", "bone", "out"), ("pole-0.35", "goes-0.35", "pole", "out"),
         ("goes-0.35", "sings-0.40", "houses", "out"), ("sings-0.40", "a3-0.35", "slot", "in"), ("a3-0.35", "run-0.65", "answer", "in"), ("run-0.65", "b1-0.35", "inside", "in"), ("b1-0.35", "sister-0.30", "uncle", "in"),
         ("sister-0.30", "b2-0.30", "wins", "in"), ("b2-0.30", "ran-0.25", "knock", "in"), ("ran-0.25", "v1-0.30", "ran", "in"), ("v1-0.30", "open-0.30", "sing", "in"), ("open-0.30", "k1-0.25", "song", "out"),
         ("k1-0.25", "v2-0.25", "shut", "in"), ("v2-0.25", "mother-0.55", "snow", "out"), ("mother-0.55", "b3-0.35", "eye", "in"), ("b3-0.35", "was-0.30", "phone", "in"), ("was-0.30", "b4-0.55", "late", "in"),
         ("b4-0.55", "b4+0.75", "face", "in"), ("b4+0.75", "k2-0.25", "hem", "out"), ("k2-0.25", "dog-0.30", "alone", "in"), ("dog-0.30", "go-0.35", "basket", "in"), ("go-0.35", "v3-0.35", "away", "in"),
         ("v3-0.35", "moon-0.35", "prints", "out"), ("moon-0.35", "b5-0.35", "moon", "out"), ("b5-0.35", "b6-0.40", "mouth", "in"), ("b6-0.40", "end+9", "last", "in"))
# low sky, high sky, strength, mist, moon light, its colour, exposure
LIGHT = {"out": ((0.090, 0.135, 0.215), (0.022, 0.040, 0.085), 1.0, (0.075, 0.110, 0.175), 0.9, (0.62, 0.76, 1.0), 0.55),
         "in": ((0.080, 0.120, 0.190), (0.020, 0.036, 0.076), 0.8, (0.065, 0.095, 0.150), 0.5, (0.62, 0.76, 1.0), 0.35)}
WARM, COLD, GREEN = (1.0, 0.78, 0.54), (0.60, 0.78, 1.0), (0.25, 1.0, 0.50)
PANE = 0.187                              # the middle of the pane at +x


def shot(T, t):
    return next(((n, T(a), T(b), k) for a, b, n, k in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import cymru as Z
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 500
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = Z.mats()
    st.hall, st.street, st.ml = Z.Hall(m, random.Random(3), sc), Z.Street(m, random.Random(4), sc), Z.Mari(m)
    st.si, st.bo = Z.children(m)
    st.un = Z.uncle(m)
    st.lamp = Z.W.Lantern(m, sc)
    st.glow = [Z.HU.halo("z_lh", (1.0, 0.66, 0.32)), Z.HU.halo("z_lh2", (1.0, 0.60, 0.26)), Z.HU.halo("z_lh3", (1.0, 0.40, 0.10))]
    st.mist = Z.W.Mist(random.Random(2), [(0.0, -9.0, 8, 2.2, 0.050), (7.0, -4.0, 5, 1.8, 0.050), (13.0, -3.6, 6, 2.6, 0.070), (-7.0, -4.0, 5, 1.8, 0.050), (2.0, -24.0, 22, 7.0, 0.090), (-10.0, -34.0, 30, 9.0, 0.10)])
    fl, _ = Z.V.emit("z_flake", (0.80, 0.89, 1.0), 0.42)
    st.flakes = Z.E.Specks("z_flakes", 900, fl, 0.0062, 5, 0.9)
    st.flakes.o.visible_shadow = False
    # two black cards in front of the lens: what you see through a letterbox
    k = Z.D.mat("z_blackcard", (0, 0, 0), 1.0)
    st.card = Z.E.solid("z_card", [(-1, 0.0165, 0), (1, 0.0165, 0), (1, 1, 0), (-1, 1, 0), (-1, -1, 0), (1, -1, 0), (1, -0.0165, 0), (-1, -0.0165, 0)], [(0, 1, 2, 3), (4, 5, 6, 7)], k, None, False)
    st.area = [Z.lamp(f"fill{k}", "AREA", (1, 1, 1), 0, 0.5) for k in range(4)]
    st.pt = [Z.lamp(f"point{k}", "POINT", (1, 0.6, 0.3), 0, 0.05) for k in range(2)]
    for q in bpy.data.materials:                                # the mist in the materials is not a lamp
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    st.said, st.kid = BI.words("mari", ("v1", "v2", "v3")), BI.words("mari", ("k1", "k2"))
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import bpy
    import birch as BI
    import cymru as Z
    import numpy as np
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1, lk = shot(T, t)
    cam = f["cam"].translation
    lo, hi, k, mi, se, scol, ex = LIGHT[lk]
    st.sky(lo, hi, k), BI.mist(mi)
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = se, scol, 0.06
    st.sun.matrix_world = V3((-0.50, 0.42, -0.62)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = ex
    st.mist.set(t, cam, tuple(min(1.0, a * 1.7) for a in mi), 5)
    for a in st.area + st.pt:
        a.data.energy = 0
    ml, si, bo, un = st.ml, st.si, st.bo, st.un
    ml.hide(), si.hide(), bo.hide(), un.hide(), st.lamp.set()
    st.card.matrix_world = Z.FAR
    for g in st.glow:
        g((0, 0, -400), cam, 1, 0)
    # falling snow, in the street only
    r = st.flakes.r
    seen = lk == "out" or w in ("inside", "last")
    if seen:
        c = cam + f["cam"].to_3x3() @ V3((0, 0, -2.6)) if lk == "out" else V3((0, -1.8, 1.2))
        b = np.array((3.0, 3.0, 2.2) if lk == "out" else (1.4, 1.2, 1.4))
        q = np.stack([r[:, 0] + 0.020 * t, r[:, 1] + 0.012 * t, r[:, 2] - 0.120 * t], 1) + 0.012 * np.sin(t * 0.9 + r[:, 3:4] * 20)
        P = ((q - np.array(tuple(c)) / (2 * b)) % 1.0 - 0.5) * 2 * b + np.array(tuple(c))
        P[:, 1] = np.where(P[:, 1] > -0.42, -400, P[:, 1])
        P[:, 2] = np.maximum(P[:, 2], -0.10)
        st.flakes.set(P, t * 0.4)
    else:
        st.flakes.set()
    blink = lambda *ks: min([1.0] + [abs(t - T(a)) / 0.09 for a in ks])    # noqa: E731
    br = 0.008 * S(1.5 * t)
    sing, tk = BI.talk(st.said, t), BI.talk(st.kid, t)
    hall = dict(k=1.0, fairy=1.0)
    street = dict()
    gz = lambda x: float(Z.ground(x))    # noqa: E731

    def girl(x, y, yaw=0.0, z=0.0, nod=0.0, turn=0.0, tilt=0.0, hands=None, step=None, curl=0.3, crown=0.0, **kw):
        M = tr((x, y, z)) @ rot(yaw, 4, "Z")
        hs = (None, None) if hands is None else (Z.hips(si, M) if hands == "hips" else hands(M))
        Z.DN.kid_pose(si, M, nod=nod + br, head=turn, tilt=tilt, hands=hs, step=step)
        for h in si.hands:
            h.set((curl, curl + 0.04, curl + 0.08, curl + 0.12), 0.25)
        Z.DN.kid_face(si, kw.get("yawe", 0), kw.get("pitch", 0), kw.get("lids", 1.0) * blink(*kw.get("blinks", ())), kw.get("mouth", 0.2), kw.get("jaw", 0.0))
        si.crown.rotation_euler = (0.06 + 0.35 * crown, 0.10 + 0.10 * crown, 0)
        si.crown.location = si.hc + V3((0, 0.012 - 0.016 * crown, 0.088 - 0.016 * crown))
        return M

    def boy(x, y, yaw=0.0, nod=0.0, turn=0.0, tilt=0.0, hands=(None, None), step=None, **kw):
        M = tr((x, y, 0)) @ rot(yaw, 4, "Z")
        Z.DN.kid_pose(bo, M, nod=nod + br, head=turn, tilt=tilt, hands=hands, step=step)
        for h in bo.hands:
            h.set((0.3, 0.34, 0.38, 0.42), 0.25)
        Z.DN.kid_face(bo, kw.get("yawe", 0), kw.get("pitch", 0), kw.get("lids", 1.0) * blink(*kw.get("blinks", ())), kw.get("mouth", 0.0), kw.get("jaw", 0.0))
        return M

    def behind(x=PANE, y=-1.02, z=1.40, jaw=0.0, eyes=2.2, e=1.0, turn=0.0, tilt=0.0, pitch=0.12, **kw):
        """It stands behind the glass of the door, lit by the street."""
        ml.stand(x, y, PI, lift=z, pitch=pitch, jaw=jaw, eyes=eyes, t=t, turn=turn, tilt=tilt, z=gz(0) + 0.10, **kw)
        fill(st, 2, (x - 0.9, -0.50, 2.7), (x, y + 0.5, z), 0.5, 24 * e, COLD), fill(st, 3, (x + 0.9, -0.45, 0.6), (x, y + 0.5, z), 0.4, 7 * e, (0.55, 1.0, 0.75))

    # ---------------------------------------------------------------- shots
    if w == "hook":                                             # we are the door
        kn = [T("knocks") + 0.27 * i for i in range(3)]
        hit = max(max(0.0, 1 - abs(t - a) / 0.12) for a in kn)
        go = lerp(t, (0.0, 0.0), (T("knocks-0.15"), 0.22))
        ml.stand(0.02 * S(1.3 * t), -1.46 + go + 0.15 * hit, PI, lift=1.62, pitch=0.34 - 0.14 * hit, turn=0.10 * S(1.1 * t + 0.6), tilt=0.10 * S(0.9 * t), jaw=16 * hit + lerp(t, (0.0, 13.0), (0.45, 2.0)), eyes=2.0, t=t, z=gz(0))
        fill(st, 0, (0.55, -0.12, 1.75), (0, -0.9, 1.5), 0.35, 9, WARM), fill(st, 1, (-1.5, -1.6, 2.9), (0, -1.0, 1.6), 0.6, 42, COLD)
        hall.update(open_=100.0, k=0.6)
    elif w == "glass":
        behind(0.02, -0.98, 1.50, eyes=2.6, e=2.2, jaw=9 * max(0.0, S(7.5 * (t - T("rhyme")))) * ease(t, T("rhyme"), T("rhyme+0.1")), tilt=0.16 * S(1.4 * t))
        girl(0.36, 1.50, nod=-0.10, turn=0.16)
        boy(-0.38, 1.72, nod=-0.08, turn=-0.16)
        fill(st, 0, (0.3, 3.4, 2.2), (0, 1.2, 0.9), 0.7, 20, WARM)
        hall.update(k=0.8)
    elif w == "street":
        v = 0.62
        x = 5.7 - v * (t - t0)
        ml.stand(x, -3.35 + 0.02 * S(2.1 * t), -PI / 2, z=gz(x), lift=1.98, bob=0.018 * abs(S(2.6 * t)), hem=-0.07, tilt=0.09 * S(2.6 * t), turn=0.18 * S(0.9 * t), jaw=9 * max(0.0, S(5.2 * t)), t=t, wind=(0.07, 0.02), eyes=1.6)
        xu, yu = x - 0.75, -2.55
        gone = v * (t - t0)
        M = tr((xu, yu, gz(xu))) @ rot(-PI / 2, 4, "Z")
        ph = gone / 0.36 * PI
        hand = M @ V3((-0.30, -0.36, 1.16 + 0.010 * S(ph)))
        un.pose(M, feet=tuple((s * 0.085, -0.20 * S(ph + q), 0.07 * max(0.0, C(ph + q)), 0.0) for s, q in ((-1, 0.0), (1, PI))), drop=0.03 + 0.012 * C(2 * ph), hands=(Z.U.fist(hand, M.to_3x3() @ V3((0, 1, 0)), (0, 0, -1), -1), None), nod=0.04)
        un.look(0, 0, blink("call+0.5", "call+2.0"), 0.5)
        L = tr(hand - V3((0, 0, 0.045))) @ rot(0.12 * S(2.6 * t), 4, "Y") @ rot(0.08 * S(2.2 * t), 4, "X") @ tr((0, -0.045, -0.327))
        st.lamp.set(L, 34, t)
        at = L @ V3((0, 0, 0.10))
        st.glow[0](at + (cam - at).normalized() * 0.12, cam, 0.55, 0.30)
        fill(st, 0, (x - 1.8, -5.2, 2.7), (x, -3.3, 1.5), 0.8, 34, COLD)
    elif w == "bone":
        q = ease(t, t0 - 0.3, T("real+0.95"))
        a = ease(t, T("real+0.70"), T("real+0.86")) - ease(t, T("real+0.98"), T("real+1.08"))
        ml.stand(1.6, -3.2, -PI / 2, z=gz(1.6), lift=1.93, turn=0.95 * q - 0.25, pitch=0.42 - 0.10 * a, tilt=0.06 * S(1.2 * t), jaw=3 + 19 * a, t=t, eyes=1.6)
        fill(st, 0, (0.4, -4.8, 2.7), (1.2, -3.2, 1.9), 0.45, 26, WARM), fill(st, 1, (2.6, -2.0, 2.9), (1.2, -3.2, 1.9), 0.5, 38, COLD)
    elif w == "pole":
        x, y, z = 0.55, -2.9, gz(0.55)
        fall = ease(t, T("sheet-0.22"), T("sheet+0.45"))
        H_ = ml.stand(x, y, 0.0, z=z, lift=2.06, ahead=0.44, pitch=0.42, tilt=0.05 * S(1.5 * t), turn=0.12 * S(0.9 * t), jaw=2 + 10 * max(0.0, S(6 * t)) * ease(t, T("sheet+0.45"), T("sheet+0.6")), t=t, drop=0.24 + 0.76 * fall, wide=1.42 - 0.12 * ease(t, T("sheet+0.45"), t1), sheet=t > T("sheet-0.22"), pole=2.0 if fall < 0.97 else None, eyes=1.4)
        pb = H_ @ V3((0, 0.115, -0.045))
        if fall < 0.97:
            M = tr((x, y + 0.02, z)) @ rot(0.0, 4, "Z")
            un.pose(M, hands=(Z.U.fist(V3((pb.x, pb.y, z + 1.30)), (0, 0, -1), (0, -1, 0), -1), Z.U.fist(V3((pb.x, pb.y, z + 1.08)), (0, 0, -1), (0, -1, 0), 1)), nod=-0.04, hint=(0.75, 0.25, -0.75))
            for h in un.hands:
                h.set((0.86, 0.88, 0.90, 0.92), 0.7)
            un.look(0, 4, blink("pole+0.35"), 0.8)
        fill(st, 0, (-0.5, -4.7, 2.3), (x, y, 1.6), 0.5, 34, WARM), fill(st, 1, (1.9, -1.7, 3.0), (x, y, 1.7), 0.6, 34, COLD)
    elif w == "houses":
        v = 0.75
        x = 8.4 - v * (t - t0)
        ml.stand(x, -1.75, -PI / 2, z=gz(x), lift=1.96, bob=0.018 * abs(S(2.6 * t)), hem=-0.10, tilt=0.08 * S(2.6 * t), turn=lerp(t, (T("goes+0.2"), 0.0), (T("goes+1.3"), 0.75)), jaw=8 * max(0.0, S(5.5 * t)), t=t, wind=(0.07, 0.0), eyes=1.7)
        fill(st, 0, (x - 1.5, -3.6, 2.5), (x, -1.8, 1.5), 0.6, 24, COLD)
    elif w == "slot":
        q = ease(t, T("sings-0.25"), T("sings+0.15"))
        a = max(0.0, S(6.6 * (t - T("sings"))))
        ml.pose(tr((0.004 * S(3 * t), -0.500 + 0.040 * q, 1.040 - 0.004 * a)) @ rot(PI, 4, "Z") @ rot(0.03, 4, "X"), (0, -1.05, gz(0)), PI, jaw=1.0 + 7.0 * a * q, eyes=2.2, t=t)
        fill(st, 2, (0.45, -0.60, 1.45), (0, -0.20, 0.94), 0.25, 9 * q, COLD), fill(st, 3, (-0.32, -0.42, 0.62), (0, -0.20, 0.94), 0.2, 4.0 * q, GREEN), fill(st, 0, (0.25, 0.75, 1.12), (0, -0.1, 0.95), 0.25, 3.2, WARM)
        hall.update(flap=q, k=0.5)
    elif w == "answer":
        girl(0.0, 1.45, nod=-0.10, turn=lerp(t, (t0, 0.35), (T("answer"), 0.0)), tilt=0.07 * S(1.3 * t), hands="hips", mouth=0.85, blinks=("answer+0.7",))
        fill(st, 0, (0.45, 0.35, 1.60), (0, 1.4, 1.1), 0.4, 11, WARM), fill(st, 1, (-0.6, 0.35, 1.5), (0, 1.4, 1.1), 0.4, 3.0, COLD)
    elif w == "inside":
        q = lerp(t, (T("run-0.3"), 0.0), (T("inside-0.35"), 0.55), (T("inside+0.35"), 1.0))
        op = lerp(t, (T("run-0.45"), 4.0), (T("inside-0.4"), 78.0))
        ml.pose(tr((0.14, -0.95 + 1.42 * q, 1.66 - 0.08 * q)) @ rot(PI + lerp(t, (T("inside-0.2"), 0.0), (T("inside+0.7"), 0.28)), 4, "Z") @ rot(0.30 + 0.10 * q, 4, "X") @ rot(0.10 * S(1.1 * t), 4, "Y"), (0.06, -1.40 + 0.62 * q, gz(0)), PI, wide=0.90, jaw=2 + 16 * (ease(t, T("inside+0.55"), T("inside+0.80")) - ease(t, T("inside+0.98"), T("inside+1.06"))), eyes=3.2, t=t)
        fill(st, 0, (0.75, 1.1, 2.25), (0.1, 0.4, 1.6), 0.4, 13 * q + 3, WARM), fill(st, 1, (0.9, -1.4, 2.7), (0, -0.8, 1.4), 0.6, 26, COLD)
        hall.update(open_=op, k=0.45, fairy=0.9)
    elif w == "uncle":
        M = tr((0.12, 1.72, 0))
        pb = V3((-0.20, 1.38, 0))
        H_ = tr((pb.x, pb.y - 0.09, 1.66 + 0.01 * S(2 * t))) @ rot(0.34 + 0.05 * S(2.2 * t), 4, "Z") @ rot(0.38, 4, "X")
        ml.pose(H_, (0, 0, 0), 0.0, jaw=3 + 10 * max(0.0, S(7 * (t - T("uncle")))), eyes=0.9, t=t, sheet=False, pole=1.62, flap=1.4)
        a = H_ @ V3((0, 0.115, -0.045))
        un.pose(M, hands=(Z.U.fist(V3((a.x, a.y, 1.12)), (0, 0, -1), (0, -1, 0), -1), None), nod=0.02, turn=lerp(t, (t0, 0.25), (T("uncle+0.5"), -0.12)), tilt=0.07)
        un.hands[0].set((0.86, 0.88, 0.90, 0.92), 0.7)
        un.look(0, 0, 1.0 * blink("uncle+0.75"), 1.0)
        fill(st, 0, (0.6, 0.35, 1.75), (0.1, 1.6, 1.55), 0.45, 19, WARM), fill(st, 1, (-0.7, 0.4, 1.8), (0, 1.6, 1.5), 0.4, 5, COLD)
    elif w == "wins":
        j = abs(S(6.4 * (t - T("wins-0.1")))) * ease(t, T("wins-0.12"), T("wins+0.02"))
        girl(0.0, 1.62, z=0.085 * j, nod=-0.12, tilt=0.10 * S(3.2 * t), hands=lambda M: Z.cheer(si, M, lerp(t, (t0, 0.0), (T("wins"), 1.0)) + 0.10 * j), mouth=1.0, jaw=0.45 * ease(t, T("wins-0.1"), T("wins+0.1")), curl=0.75)
        fill(st, 0, (0.55, 0.45, 1.85), (0, 1.5, 1.2), 0.4, 9, WARM), fill(st, 1, (-0.6, 0.35, 1.5), (0, 1.5, 1.1), 0.4, 3.0, COLD)
    elif w == "knock":
        kn = [T("knocked-0.05") + 0.24 * i for i in range(3)]
        hit = max(max(0.0, 1 - abs(t - a) / 0.09) for a in kn)
        behind(0.02, -1.10 + 0.05 * hit, 1.42, eyes=2.4 * ease(t, T("knocked-0.5"), T("knocked")), e=2.4 * ease(t, T("knocked-0.6"), T("knocked-0.1")))
        fill(st, 0, (0.0, 3.6, 2.3), (0, 1.0, 0.8), 0.7, 22, WARM)
        hall.update(shake=-0.45 * hit, k=0.95)
    elif w == "ran":
        behind(0.02, -1.02, 1.48, eyes=2.4, e=2.2)
        y = 3.70 - 1.95 * max(0.0, t - t0 - 0.05)
        yb = y + 0.72
        sw = lambda M, g, ph: [Z.B.grip(M @ (V3((s * 0.215, -0.10 + 0.17 * S(ph) * s, 0.98 + 0.05 * abs(S(ph)))) * g.k), M.to_3x3() @ V3((0, -0.95, 0.30)), M.to_3x3() @ V3((-s, 0, 0))) for s in (-1, 1)]    # noqa: E731
        ys, ybs = max(1.10, y), max(1.62, yb)
        for g, x_, y_, fn in ((si, 0.10, ys, girl), (bo, -0.24, ybs, boy)):
            wk = (3.7 - y_) * 0.80
            M = tr((x_, y_, 0))
            if fn is girl:
                girl(x_, y_, step=wk, nod=-0.05, hands=lambda M: sw(M, si, wk / 0.31 * PI / 2), curl=0.7)
            else:
                boy(x_, y_, step=wk + 0.2, nod=-0.05, hands=sw(M, bo, (wk + 0.2) / 0.31 * PI / 2))
        fill(st, 0, (0.0, 4.4, 2.3), (0, 1.6, 0.7), 0.7, 28, WARM)
        hall.update(k=1.0)
    elif w == "sing":
        behind(PANE, -0.985, 1.36, jaw=2 + 17 * sing, eyes=2.6, tilt=0.07 * S(1.2 * t), e=0.9, pitch=0.02)
        fill(st, 0, (-0.6, 1.4, 1.9), (0, 0, 1.3), 0.5, 3.0, WARM)
        hall.update(k=0.22, fairy=0.9)
    elif w == "song":
        ml.stand(0.02, -1.30, PI, lift=1.66, z=gz(0), pitch=0.30 + 0.05 * S(1.6 * t), jaw=2 + 17 * sing, tilt=0.06 * S(1.1 * t), t=t, eyes=2.0, wind=(-0.03, 0.0))
        fill(st, 0, (0.10, -0.14, 1.75), (0, -0.7, 1.5), 0.3, 3.4, WARM), fill(st, 1, (0.9, -2.4, 2.8), (0, -1.0, 1.5), 0.6, 26, COLD)
    elif w == "shut":
        girl(0.0, 1.45, nod=-0.10 + 0.05 * S(5.2 * t), turn=0.12 * S(2.6 * (t - t0)), tilt=0.10 * S(2.6 * (t - t0) + 0.8), hands="hips", mouth=0.75, jaw=0.85 * tk, blinks=("k1+1.2", "k1+3.0", "k1_e+0.2"))
        fill(st, 0, (0.45, 0.35, 1.60), (0, 1.4, 1.1), 0.4, 11, WARM), fill(st, 1, (-0.6, 0.35, 1.5), (0, 1.4, 1.1), 0.4, 3.0, COLD)
    elif w == "snow":
        ml.stand(0.02, -1.34, PI, lift=1.70, z=gz(0), pitch=0.30, jaw=2 + 17 * sing, tilt=0.05 * S(1.1 * t), turn=lerp(t, (T("v2+0.5"), -0.55), (T("mother-1.75"), -1.45)), t=t, eyes=2.0, hem=0.13, wind=(0.04, -0.02))
        fill(st, 0, (-2.6, -3.0, 3.4), (0, -1.6, 0.6), 0.8, 60, COLD)
    elif w == "eye":
        q = lerp(t, (t0, 0.56), (T("all-0.55"), 0.70), (T("all+0.10"), 1.0))
        R3 = rot(PI / 2 + 0.10 - 0.5 * (1 - q), 4, "Z") @ rot(0.10, 4, "X") @ rot(0.05 * S(0.9 * t), 4, "Y")
        e = V3((PANE + 0.02 - 0.16 * (1 - q), -0.150 - 0.30 * (1 - q), 1.500))
        H_ = tr(e - R3 @ V3((0.084, 0.068, 0.021))) @ R3
        ml.pose(H_, (H_.translation.x + 0.42, H_.translation.y - 0.16, gz(0)), PI / 2, jaw=2 + 15 * sing, eyes=1.35, t=t, wide=0.80)
        fill(st, 2, (PANE - 0.8, -0.35, 2.5), (PANE, -0.4, 1.5), 0.4, 16, COLD), fill(st, 3, (PANE + 0.1, -0.30, 0.7), (PANE, -0.3, 1.5), 0.3, 0.9, GREEN)
        fill(st, 0, (-0.6, 1.4, 1.9), (0, 0, 1.3), 0.5, 1.6, WARM)
        hall.update(k=0.12, fairy=0.8)
    elif w == "phone":
        fill(st, 0, (0.3, 1.5, 1.9), (-0.66, 2.35, 0.9), 0.4, 13, WARM), fill(st, 1, (-0.2, 3.1, 1.5), (-0.66, 2.35, 0.9), 0.4, 6, COLD)
        hall.update(k=1.0)
    elif w == "late":
        lt = T("couldnt+0.10")
        behind(0.02, -1.06, 1.42, eyes=lerp(t, (lt, 1.6), (lt + 0.9, 3.6)), e=1.0)
        up = ease(t, T("skull-0.2"), T("skull+0.5"))
        x, y = -0.02, 2.22
        M = boy(x, y, PI - 0.20, nod=0.05, turn=0.0, lids=1.0, yawe=0.0, blinks=("was+0.8", "late+0.3"), mouth=lerp(t, (T("late"), 0.3), (T("skull"), 0.0)), jaw=0.18 * up)
        bpy.context.view_layer.update()
        hw = bo.head.matrix_world.copy()
        ear, mouth_ = hw @ (bo.hc + V3((0.084, 0.004, -0.004))), hw @ (bo.hc + V3((0.040, -0.110, -0.075)))
        yy = (hw.to_3x3() @ V3((-1, 0, 0))).normalized()         # towards his head
        zz = (ear - mouth_)
        zz = (zz - yy * zz.dot(yy)).normalized()
        c = ear - yy * 0.063 - zz * 0.088
        Rr = Matrix((yy.cross(zz), yy, zz)).transposed().to_4x4()
        X = tr(c) @ Rr
        hall.update(tel=X, k=0.9)
        fist = Z.U.fist(c - yy * 0.004, -zz, hw.to_3x3() @ V3((0, -1, 0)), 1)
        Z.DN.kid_pose(bo, M, nod=0.05 + br, head=0.0, hands=(None, fist))
        bo.hands[1].set((0.70, 0.74, 0.78, 0.82), 0.6)
        fill(st, 0, (0.60, 3.2, 1.7), (x, y, 1.2), 0.4, 13, WARM), fill(st, 1, (-0.8, 3.1, 1.6), (x, y, 1.2), 0.4, 5, COLD)
    elif w == "face":                                           # light through the letterbox on her eyes
        girl(0.0, 0.62, z=-0.215, nod=0.06, lids=1.15, mouth=lerp(t, (t0, 0.15), (T("laughing"), 0.0)), jaw=0.05, blinks=("b4-0.10",), yawe=0, pitch=lerp(t, (t0, 0.0), (t0 + 0.8, 3.0)))
        st.pt[0].location, st.pt[0].data.energy, st.pt[0].data.color, st.pt[0].data.shadow_soft_size = (0.0, -0.62, SLOT_ + 0.005), 26, (0.62, 0.86, 1.0), 0.010
        fill(st, 0, (0.75, 0.9, 1.7), (0, 0.6, 1.0), 0.4, 3.2, WARM)
        hall.update(flap=1.0, k=0.25, fairy=0.8)
    elif w == "hem":                                            # no feet, no prints
        ml.stand(0.02, -1.42, PI, lift=1.75, z=gz(0), pitch=0.30, t=t, hem=0.17 + 0.010 * S(1.6 * t), eyes=1.6, wind=(0.02 * S(1.1 * t), 0.02), flap=1.2)
        st.card.matrix_world = f["cam"] @ tr((0, 0, -0.060))
        fill(st, 0, (-1.1, -0.5, 0.9), (0, -1.4, -0.1), 0.4, 18, COLD), fill(st, 1, (0.5, -3.0, 0.7), (0, -1.6, -0.1), 0.4, 26, WARM)
    elif w in ("alone", "away"):
        bk = 0.0 if w == "alone" else lerp(t, (t0, 0.12), (T("come"), 0.34))
        girl(0.0, 1.30 + bk, nod=0.02 - 0.06 * ease(t, T("come"), T("come+0.4")), turn=lerp(t, (T("k2"), 0.0), (T("k2+0.45"), 0.30), (T("k2+0.95"), 0.0)) if w == "alone" else 0.05 * S(3 * t), tilt=0.03 * S(2.0 * t), mouth=0.0, jaw=0.75 * tk, lids=1.16, blinks=("k2+0.30", "go+0.55", "come+0.7"), hands=lambda M: [Z.B.grip(M @ (V3((s * 0.055, -0.185, 1.03)) * si.k), M.to_3x3() @ V3((-s * 0.72, -0.10, 0.66)), M.to_3x3() @ V3((0, 1, 0.1))) for s in (-1, 1)], curl=0.55)
        fill(st, 0, (0.45, 0.45, 1.65), (0, 1.3, 1.1), 0.35, 6.0, WARM), fill(st, 1, (-0.45, 0.30, 1.35), (0, 1.3, 1.1), 0.4, 6.0, COLD)
        hall.update(k=0.45, fairy=0.9)
    elif w == "basket":
        fill(st, 0, (0.0, 1.3, 1.7), (0.6, 0.6, 0.1), 0.4, 15, WARM), fill(st, 1, (0.2, 0.15, 1.5), (0.6, 0.6, 0.1), 0.3, 7.0, COLD)
        hall.update(k=0.45, fairy=0.8)
    elif w == "prints":
        fill(st, 0, (-1.6, -2.4, 0.75), (0.5, -2.8, -0.1), 0.35, 12, COLD), fill(st, 1, (1.8, -0.7, 1.4), (0.3, -1.8, -0.1), 0.4, 7, WARM)
        street.update(paws=True, moon=True)
    elif w == "moon":
        q = lerp(t, (T("moon-0.1"), 0.0), (T("moon+1.05"), 1.0))
        ml.stand(-1.55 + 0.62 * q, -4.55, PI / 2 - 0.05, z=gz(0), lift=1.86, pitch=0.34, turn=lerp(t, (T("moon+0.9"), 0.0), (T("moon+1.75"), 0.95)), jaw=2 + 17 * sing + 14 * (ease(t, T("v3_e+0.30"), T("v3_e+0.42")) - ease(t, T("v3_e+0.50"), T("v3_e+0.56"))), eyes=1.7, t=t, tilt=0.05 * S(1.3 * t))
        fill(st, 0, (0.7, -3.0, 2.2), (-0.7, -4.5, 1.8), 0.4, 9, COLD), fill(st, 1, (0.4, -6.4, 3.0), (-0.8, -4.5, 1.8), 0.6, 34, (1.0, 0.44, 0.12))
        street.update(moon=True, paws=True, lamp_=0.5)
        d = (V3((9.0, -215.0, 78.0)) - cam).normalized()
        st.glow[2](cam + d * 120, cam, 26, 0.34)
    elif w == "mouth":
        op = ease(t, T("opened+0.25"), T("opened+0.75"))
        tr_ = 0.10 * S(17 * t) * ease(t, T("nothing"), T("nothing+0.3")) * (1 - ease(t, T("nothing+1.0"), t1))
        girl(0.0, 1.45, nod=0.02 - 0.05 * op, mouth=0.0, jaw=(0.62 + tr_) * op * (1 - 0.35 * ease(t, T("nothing+0.9"), t1)), lids=1.0 + 0.2 * op, blinks=("b5-0.05", "nothing+0.75"), yawe=lerp(t, (T("nothing"), 0.0), (T("nothing+0.35"), 5.0), (T("nothing+0.8"), -5.0), (T("nothing+1.2"), 0.0)), crown=ease(t, T("nothing-0.1"), T("nothing+0.6")))
        off = 1 - ease(t, T("nothing-0.02"), T("nothing+0.06"))
        fill(st, 0, (0.40, 0.75, 1.55), (0, 1.4, 1.12), 0.3, 2.0 * off, WARM), fill(st, 1, (-0.30, 0.55, 1.30), (0, 1.4, 1.10), 0.35, 3.0, COLD), fill(st, 2, (0.42, 0.60, 1.25), (0, 1.4, 1.1), 0.30, 2.2 * (1 - off), (1.0, 0.48, 0.16))
        hall.update(k=0.30 * off, fairy=0.85 * off)
    elif w == "last":
        te = T("b6_e")
        op = lerp(t, (te + 0.45, 0.0), (te + 1.45, 97.0))
        lu = ease(t, te + 2.36, te + 2.68)
        go = lerp(t, (te + 0.75, 0.0), (te + 2.20, 0.50)) + 1.72 * lu
        H_ = tr((0.02 - 0.09 * lu, -0.90 + go, 1.50 - 0.13 * lu)) @ rot(PI + 0.05 * S(1.3 * t), 4, "Z") @ rot(0.22 - 0.10 * lu, 4, "X") @ rot(0.14 * S(1.0 * t), 4, "Y")
        ml.pose(H_, (0.02, -1.34 + min(go, 0.45), gz(0) + 0.05), PI, jaw=2 + 24 * ease(t, te + 2.30, te + 2.56), eyes=lerp(t, (t0, 2.0), (te + 1.0, 3.8)), t=t, wide=0.86, hem=0.13)
        girl(0.26, 1.28 + 0.16 * ease(t, te + 0.8, te + 1.6), nod=-0.10, crown=1.0, step=None)
        fill(st, 2, (-0.75, -0.55, 2.6), (0, -0.7, 1.4), 0.5, 34, (1.0, 0.44, 0.12)), fill(st, 3, (0.95, -0.50, 1.9), (0, -0.8, 1.4), 0.4, 20, COLD), fill(st, 0, (0.7, 2.9, 2.3), (0, 0.8, 1.2), 0.7, 22, COLD), fill(st, 1, (-0.6, 0.3, 2.3), (0.2, 1.3, 1.0), 0.4, 14, (1.0, 0.44, 0.12))
        hall.update(k=0.0, fairy=0.0, open_=op, latch=ease(t, te + 0.12, te + 0.32))
        street.update(moon=True)
        if t > te + 2.71:
            st.sc.view_settings.exposure = -10
    if lk == "out" and w not in ("hem", "prints", "moon"):
        a = st.street.at
        st.glow[1](a + (cam - a).normalized() * 0.3, cam, 1.5, 0.40)
    st.street.set(t, **street)
    st.hall.set(t, **hall)
    if w == "phone":                                            # it rings
        a = 0.5 + 0.5 * S(2 * PI * 0.55 * (t - T("phone-0.35")))
        j = 0.0035 * S(140 * t) * (1 if a > 0.35 else 0)
        st.hall.rec.matrix_world = tr((j, j * 0.5, abs(j))) @ st.hall.rec.matrix_world


SLOT_ = 0.935


def focus(st, f):
    from mathutils import Vector
    T, t = st.T, f["t"]
    w, t0, t1, _ = shot(T, t)
    c = f["cam"].translation
    sk = tuple(st.ml.root.matrix_world.translation)
    P = dict(glass=(0, 1.0, 1.2), slot=(0, -0.12, 0.93), answer=(0, 1.33, 1.1), uncle=(0, 1.45, 1.6), wins=(0, 1.5, 1.2), knock=(0, 0, 1.3), ran=(0, 1.6, 1.1), sing=(0.18, -0.12, 1.45), shut=(0, 1.33, 1.1), snow=(0, -1.6, 0.8), eye=(0.187, -0.12, 1.48),
             phone=(-0.66, 2.35, 0.9), face=(0, 0.50, 0.95), hem=(0, -1.03, 0.06), alone=(0, 1.18, 1.1), basket=(0.6, 0.62, 0.08), away=(0, 1.32, 1.1), prints=(0.3, -2.4, -0.1), mouth=(0, 1.33, 1.1), last=(0.05, 0.7, 1.3)).get(w, sk)
    if w == "late":
        a, b = (Vector((-0.20, 2.35, 1.2)) - c).length, (Vector((0, -0.1, 1.4)) - c).length
        return a + (b - a) * ease(t, T("couldnt+0.05"), T("skull+0.05"))
    st.cam_o.data.dof.aperture_fstop = dict(hook=4.0, glass=5.6, street=4.0, bone=3.4, pole=4.0, houses=4.0, slot=4.0, inside=4.0, knock=5.6, ran=4.0, snow=5.6, hem=4.0, prints=4.0, moon=5.6, last=5.6, eye=4.0, sing=4.0, song=3.4, mouth=3.4).get(w, 3.4)
    return max(0.2, (Vector(P) - c).length)


def movers(st):
    import cymru as Z
    mesh = lambda *r: [o for q in r for o in Z.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    ml, h = st.ml, st.hall
    out = dict(skull=[o for o in mesh(ml.root) if not o.name.startswith(("ml_band", "ml_ros", "ml_bell"))], sheet=[ml.sheet], pole=[ml.pole], door=[o for o in mesh(h.d) if not o.name.startswith("do_flap")],
               girl=mesh(st.si.root), g0=[st.si.hands[0].ob], g1=[st.si.hands[1].ob], boy=mesh(st.bo.root), b0=[st.bo.hands[0].ob], b1=[st.bo.hands[1].ob], uncle=mesh(st.un.root), u0=[st.un.hands[0].ob], u1=[st.un.hands[1].ob], rec=mesh(h.rec), lamp=mesh(st.lamp.root))
    return out, ("b_mist", "z_flakes", "z_lh", "z_card", "h_", "ha_pane", "ha_matp", "do_flap", "ct_needles", "ml_rib", "ml_band", "ml_ros", "ml_bell", "dn_cord", "w_", "cr_", "o_glass")


CAMERA = [
    ("0.0", *look((0.10, -0.06, 1.46), (0.02, -1.1, 1.52), 33)), ("dont-0.15", *look((0.06, -0.10, 1.47), (0.01, -1.1, 1.53), 35)),
    ("dont-0.15", *look((-0.16, 3.55, 1.34), (0.01, 0.0, 1.26), 35, "cut")), ("a2-0.30", *look((-0.10, 3.05, 1.32), (0.01, 0.0, 1.28), 36)),
    *ride("a2-0.30", "real-0.45", (0.2, -4.4, 0.80), (0.5, -4.35, 0.85), (5.2, -2.95, 1.30), (3.6, -2.95, 1.40), 30),
    ("real-0.45", *look((0.42, -4.05, 1.72), (1.16, -3.22, 1.80), 42, "cut")), ("pole-0.35", *look((0.46, -4.02, 1.74), (1.18, -3.26, 1.79), 45)),
    ("pole-0.35", *look((0.20, -5.35, 1.30), (0.55, -3.1, 1.95), 38, "cut")), ("pole+0.75", *look((0.20, -5.45, 1.25), (0.55, -3.1, 1.42), 34)), ("goes-0.35", *look((0.20, -5.60, 1.20), (0.55, -3.1, 1.22), 32)),
    *ride("goes-0.35", "sings-0.40", (6.6, -4.75, 0.95), (4.9, -4.75, 0.90), (8.0, -1.75, 1.45), (6.2, -1.75, 1.45), 30),
    ("sings-0.40", *look((0.10, 0.50, 0.97), (0.0, -0.10, 0.99), 44, "cut")), ("a3-0.35", *look((0.03, 0.34, 0.95), (0.0, -0.10, 0.975), 44)),
    ("a3-0.35", *look((0.10, 0.36, 1.12), (0.0, 1.42, 1.04), 38, "cut")), ("run-0.65", *look((0.08, 0.44, 1.12), (0.0, 1.42, 1.05), 40)),
    ("run-0.65", *look((0.36, 2.55, 1.10), (0.06, 0.0, 1.32), 33, "cut")), ("b1-0.35", *look((0.24, 1.72, 1.24), (0.10, 0.2, 1.46), 34)),
    ("b1-0.35", *look((0.12, 0.28, 1.52), (-0.05, 1.7, 1.50), 34, "cut")), ("sister-0.30", *look((0.10, 0.34, 1.52), (-0.05, 1.7, 1.51), 35)),
    ("sister-0.30", *look((0.05, 0.30, 0.92), (0.0, 1.6, 1.12), 31, "cut")), ("b2-0.30", *look((0.02, 0.38, 0.94), (0.0, 1.6, 1.14), 32)),
    ("b2-0.30", *look((-0.10, 4.55, 1.30), (0.0, 0.0, 1.22), 38, "cut")), ("ran-0.25", *look((-0.08, 4.30, 1.28), (0.0, 0.0, 1.24), 39)),
    ("ran-0.25", *look((-0.16, 4.85, 1.18), (0.0, 0.0, 1.14), 32, "cut")), ("v1-0.30", *look((-0.12, 3.15, 1.24), (0.0, 0.0, 1.22), 33)),
    ("v1-0.30", *look((-0.10, 1.35, 1.40), (0.10, -0.1, 1.42), 36, "cut")), ("open-0.30", *look((0.02, 0.95, 1.42), (0.15, -0.1, 1.44), 39)),
    ("open-0.30", *look((1.40, -1.68, 1.50), (0.02, -0.80, 1.51), 36, "cut")), ("k1-0.25", *look((1.30, -1.68, 1.50), (0.02, -0.80, 1.52), 39)),
    ("k1-0.25", *look((0.10, 0.36, 1.12), (0.0, 1.42, 1.04), 38, "cut")), ("v2-0.25", *look((0.04, 0.46, 1.12), (0.0, 1.42, 1.06), 40)),
    ("v2-0.25", *look((2.1, -5.9, 2.05), (0.05, -1.3, 0.95), 35, "cut")), ("mother-0.55", *look((1.7, -5.1, 1.75), (0.05, -1.4, 0.72), 37)),
    ("mother-0.55", *look((0.06, 0.86, 1.46), (0.16, -0.1, 1.48), 40, "cut")), ("b3-0.35", *look((0.15, 0.34, 1.49), (0.187, -0.1, 1.497), 43)),
    ("b3-0.35", *look((-0.02, 1.72, 1.16), (-0.66, 2.36, 0.88), 40, "cut")), ("was-0.30", *look((-0.08, 1.78, 1.13), (-0.66, 2.36, 0.89), 42)),
    ("was-0.30", *look((0.40, 3.50, 1.20), (-0.10, 1.6, 1.18), 35, "cut")), ("b4-0.55", *look((0.38, 3.34, 1.22), (-0.10, 1.6, 1.21), 36)),
    ("b4-0.55", *look((0.05, 0.06, 0.985), (0.0, 0.55, 0.955), 38, "cut")), ("b4+0.75", *look((0.03, 0.08, 0.98), (0.0, 0.55, 0.955), 40)),
    ("b4+0.75", *look((0.02, -0.16, 0.62), (0.02, -1.15, 0.06), 32, "cut")), ("k2-0.25", *look((0.02, -0.18, 0.56), (0.02, -1.15, 0.04), 32)),
    ("k2-0.25", *look((0.06, 0.44, 1.13), (0.0, 1.30, 1.06), 40, "cut")), ("dog-0.30", *look((0.05, 0.47, 1.13), (0.0, 1.30, 1.06), 41)),
    ("dog-0.30", *look((0.02, 1.42, 0.92), (0.58, 0.62, 0.08), 38, "cut")), ("go-0.35", *look((0.08, 1.34, 0.84), (0.58, 0.62, 0.08), 40)),
    ("go-0.35", *look((0.05, 0.46, 1.13), (0.0, 1.45, 1.06), 40, "cut")), ("v3-0.35", *look((0.03, 0.56, 1.13), (0.0, 1.55, 1.06), 42)),
    *ride("v3-0.35", "moon-0.35", (0.05, -0.75, 1.30), (0.25, -1.75, 1.20), (0.34, -1.75, -0.12), (0.75, -3.5, -0.12), 32),
    ("moon-0.35", *look((-0.15, -2.30, 1.35), (-0.05, -5.0, 1.75), 38, "cut")), ("b5-0.35", *look((-0.18, -2.45, 1.40), (-0.10, -5.0, 1.95), 40)),
    ("b5-0.35", *look((0.05, 0.62, 1.12), (0.0, 1.42, 1.08), 42, "cut")), ("b6-0.40", *look((0.02, 0.84, 1.10), (0.0, 1.42, 1.08), 45)),
    ("b6-0.40", *look((-0.14, 3.05, 1.24), (0.0, 0.0, 1.24), 35, "cut")), ("b6_e+0.4", *look((-0.12, 2.75, 1.24), (0.0, 0.0, 1.26), 35)), ("end", *look((-0.10, 2.35, 1.26), (0.0, 0.0, 1.30), 34)),
]

EP = dict(
    slug="mari", look="holly", choices=[], build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    spoken={"Mari": "Mah-ree", "Lwyd": "Loo-id"},
    pairs=[("skull", "door"), ("sheet", "door"), ("skull", "girl"), ("sheet", "uncle"), ("sheet", "u0"), ("sheet", "u1"), ("skull", "uncle"), ("skull", "u0"), ("skull", "sheet"), ("pole", "uncle"), ("sheet", "lamp"), ("lamp", "uncle"), ("u0", "u1"), ("g0", "g1"), ("g0", "girl"), ("g1", "girl"),
           ("b0", "boy"), ("b1", "boy"), ("rec", "boy"), ("girl", "boy"), ("girl", "door")],
    mix=[
        ("snow_night", 0, "dont-0.15", 0.55, dict(fade=0.05, fadein=0.02)), ("shoe_bells", 0, "knocks+0.2", 0.40, dict(loop=False, fade=0.3, fadein=0.02)), ("horse_teeth", "knocks-0.05", "knocks+0.85", 1.15, dict(loop=False, fade=0.10, fadein=0.01, start=0.18)),
        ("inn_night", "dont-0.15", "a2-0.30", 0.35, dict(fade=0.05, fadein=0.03)), ("horse_teeth", "rhyme-0.02", "rhyme+0.7", 0.45, dict(loop=False, fade=0.15, fadein=0.01, start=0.18, lp=1800)),
        ("snow_night", "a2-0.30", "sings-0.40", 0.55, dict(fade=0.05, fadein=0.03, start=2.0)), ("snow_steps", "a2-0.30", "real-0.45", 0.60, dict(fade=0.05, fadein=0.03)), ("shoe_bells", "a2-0.30", "real-0.45", 0.42, dict(fade=0.05, fadein=0.03)),
        ("horse_teeth", "real+0.68", "real+1.45", 0.95, dict(loop=False, fade=0.12, fadein=0.01, start=0.18)), ("shoe_bells", "real-0.35", "pole-0.35", 0.25, dict(loop=False, fade=0.1)), ("sheet_throw", "sheet-0.30", "sheet+1.1", 0.85, dict(loop=False, fade=0.3)),
        ("shoe_bells", "sheet+0.30", "goes-0.35", 0.35, dict(loop=False, fade=0.1)), ("snow_steps", "goes-0.35", "sings-0.40", 0.70, dict(fade=0.05, fadein=0.03, start=1.0)), ("shoe_bells", "goes-0.35", "sings-0.40", 0.45, dict(fade=0.05, fadein=0.03, start=0.4)),
        ("inn_night", "sings-0.40", "run-0.65", 0.35, dict(fade=0.05, fadein=0.03)), ("lid_lift", "sings-0.30", "sings+0.6", 0.60, dict(loop=False, fade=0.2, rate=1.25)), ("horse_teeth", "sings+0.10", "a3-0.45", 0.55, dict(loop=False, fade=0.25, fadein=0.03, start=0.18)),
        ("arctic_wind", "run-0.45", "b1-0.35", 0.34, dict(fade=0.05, fadein=0.6)), ("home_door", "run-0.50", "inside", 0.55, dict(loop=False, fade=0.5)), ("horse_teeth", "inside+0.72", "b1-0.35", 0.95, dict(loop=False, fade=0.08, fadein=0.01, start=0.18)), ("shoe_bells", "inside-0.4", "inside+0.8", 0.28, dict(loop=False, fade=0.3)),
        ("inn_night", "b1-0.35", "v1-0.30", 0.35, dict(fade=0.05, fadein=0.03)), ("shoe_bells", "b1-0.25", "sister-0.30", 0.38, dict(loop=False, fade=0.1)), ("child_run", "wins-0.10", "wins+0.9", 0.40, dict(loop=False, fade=0.2)),
        ("bone_knock", "knocked-0.10", "knocked+0.95", 1.00, dict(loop=False, fade=0.2, fadein=0.01, start=0.48, lp=3200)), ("child_run", "ran-0.25", "v1-0.20", 0.85, dict(loop=False, fade=0.25, fadein=0.03)),
        ("inn_night", "v1-0.30", "open-0.30", 0.26, dict(fade=0.05, fadein=0.03)), ("horse_breath", "v1-0.25", "v1+0.9", 0.30, dict(loop=False, fade=0.4, lp=1500)), ("snow_night", "open-0.30", "k1-0.25", 0.50, dict(fade=0.05, fadein=0.03)), ("shoe_bells", "open-0.20", "k1-0.25", 0.22, dict(loop=False, fade=0.2)),
        ("inn_night", "k1-0.25", "v2-0.25", 0.32, dict(fade=0.05, fadein=0.03)), ("snow_night", "v2-0.25", "mother-0.55", 0.55, dict(fade=0.05, fadein=0.03, start=1.0)), ("arctic_wind", "v2-0.25", "mother-0.55", 0.22, dict(fade=0.05, fadein=0.3)),
        ("wool_coat", "all-0.75", "all+0.4", 0.35, dict(loop=False, lp=2200)), ("horse_breath", "v2_e+0.10", "b3-0.35", 0.45, dict(loop=False, fade=0.05, lp=1800)),
        ("phone_ring", "b3-0.38", "was-0.30", 1.00, dict(loop=False, fade=0.05, fadein=0.01)), ("inn_night", "b3-0.35", "b4-0.55", 0.30, dict(fade=0.05, fadein=0.03)), ("old_radio", "was+0.1", "skull", 0.10, dict(fade=0.3, fadein=0.3, lp=1500)),
        ("lid_lift", "b4-0.60", "b4+0.2", 0.50, dict(loop=False, fade=0.2, rate=1.25)), ("arctic_wind", "b4-0.50", "k2-0.25", 0.45, dict(fade=0.05, fadein=0.2, start=2.0)), ("snow_night", "b4+0.75", "k2-0.25", 0.40, dict(fade=0.05, fadein=0.03)),
        ("inn_night", "k2-0.25", "v3-0.35", 0.30, dict(fade=0.05, fadein=0.03)), ("snow_night", "v3-0.35", "b5-0.35", 0.55, dict(fade=0.05, fadein=0.03, start=2.0)), ("dog_bark", "v3+1.25", "v3+3.2", 0.22, dict(loop=False, fade=0.6, lp=1100)),
        ("shoe_bells", "moon+0.7", "b5-0.35", 0.30, dict(loop=False, fade=0.3)), ("horse_teeth", "v3_e+0.38", "b5-0.35", 0.90, dict(loop=False, fade=0.05, fadein=0.01, start=0.18)),
        ("lights_out", "nothing-0.06", "nothing+1.2", 0.85, dict(loop=False, fade=0.4)), ("breath_in", "opened+0.2", "nothing+0.4", 0.30, dict(loop=False, fade=0.2)), ("arctic_wind", "nothing", "b6_e+0.45", 0.18, dict(fade=0.3, fadein=0.6, lp=1200)),
        ("latch_door", "b6_e+0.00", "b6_e+1.2", 0.95, dict(loop=False, fade=0.3, fadein=0.02, start=0.55)), ("home_door", "b6_e+0.45", "b6_e+1.75", 0.80, dict(loop=False, fade=0.3, fadein=0.05)), ("arctic_wind", "b6_e+0.45", "b6_e+2.72", 0.60, dict(fade=0.03, fadein=0.6, start=3.0)),
        ("shoe_bells", "b6_e+1.3", "b6_e+2.70", 0.45, dict(loop=False, fade=0.05, start=0.2)), ("horse_teeth", "b6_e+2.50", "end", 1.25, dict(loop=False, fade=0.10, fadein=0.01, start=0.18)),
    ],
    sound=dict(drone=[(0, 1.0), ("dont", 0.9), ("rhyme", 1.1), ("a2-0.3", 0.5), ("real", 0.6), ("goes", 0.6), ("sings", 0.9), ("a3", 0.5), ("run-0.4", 1.0), ("inside+0.5", 1.6), ("b1-0.35", 0.15), ("wins", 0.12), ("knocked-0.3", 0.35), ("ran", 0.4), ("v1", 0.7), ("k1-0.2", 0.2), ("v2-0.2", 0.8), ("mother", 1.0),
                      ("all", 1.4), ("b3-0.4", 0.25), ("late", 0.35), ("couldnt", 0.8), ("skull+0.3", 1.6), ("b4", 1.1), ("b4+0.8", 1.4), ("k2", 0.7), ("dog", 0.9), ("go", 0.8), ("v3", 1.0), ("moon", 1.2), ("v3_e+0.5", 1.7), ("b5", 0.6), ("nothing", 0.9), ("nothing+0.6", 0.15), ("b6", 0.2), ("orange", 0.9), ("b6_e+0.5", 1.4), ("b6_e+2.3", 1.7), ("b6_e+2.6", 2.0), ("b6_e+2.74", 0.1), ("end", 0.1)],
               booms=[("knocks+0.02", 0.40), ("inside+0.10", 0.50), ("all+0.05", 0.50), ("skull+0.12", 0.62), ("b4+0.76", 0.52), ("v3_e+0.42", 0.45), ("nothing-0.02", 0.45), ("b6_e+0.20", 0.40), ("b6_e+2.52", 0.75)], heart=[("skull+0.3", "k2-0.3"), ("nothing+0.2", "b6_e+0.4")]),
    say=[
        dict(id="a1", text="If a dead horse knocks on your door at New Year's, don't let it in. Rhyme with it.", pre=0.35, post=0.6, marks={"dead": "dead", "knocks": "knocks", "dont": "don't", "rhyme": "Rhyme"}),
        dict(id="a2", text="We call it the Mari Lwyd. It's a real horse's skull, on a pole, under a white sheet. It goes from house to house, and sings at you through the door.", post=0.55, marks={"call": "call", "real": "real", "pole": "pole", "sheet": "sheet", "goes": "goes", "sings": "sings"}),
        dict(id="a3", text="And you have to answer in rhyme. Because if you run out of rhymes... it comes inside.", post=0.8, marks={"answer": "answer", "run": "run", "inside": "inside"}),
        dict(id="b1", text="It's always my uncle under the sheet. And my sister always wins.", post=0.6, marks={"uncle": "uncle", "sister": "sister", "wins": "wins"}),
        dict(id="b2", text="So last night, when it knocked, we ran to the door.", post=0.6, marks={"last": "last", "knocked": "knocked", "ran": "ran"}),
        dict(id="v1", text="The night is cold. The road is long. Open the door... or sing me a song.", voice="mari", post=0.45, marks={"open": "Open"}),
        dict(id="k1", text="The door is shut! The fire is hot! You want to come in? Well, you may not!", voice="sis", post=0.6),
        dict(id="v2", text="I walked through snow. I walked on stone. Your mother is out. You're all alone.", voice="mari", post=0.7, marks={"mother": "mother", "all": "all"}),
        dict(id="b3", text="Then the phone rang. It was my uncle. He said he'd be late. He couldn't find the skull.", post=1.2, marks={"phone": "phone", "was": "uncle", "late": "late", "couldnt": "couldn't", "skull": "skull"}),
        dict(id="b4", text="My sister wasn't laughing anymore.", post=0.4, marks={"laughing": "laughing"}),
        dict(id="k2", text="We're not alone. The dog is here. So go away... and come next year.", voice="sis2", post=0.9, marks={"dog": "dog", "go": "go", "come": "come"}),
        dict(id="v3", text="The dog ran off. The moon is orange.", voice="mari", post=1.0, marks={"moon": "moon"}),
        dict(id="b5", text="She opened her mouth. And nothing came out.", post=0.7, marks={"opened": "opened", "nothing": "nothing"}),
        dict(id="b6", text="Because nothing rhymes with orange.", post=3.2, marks={"because": "Because", "orange": "orange"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
