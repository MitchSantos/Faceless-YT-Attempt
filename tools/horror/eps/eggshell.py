"""Nightmare Minutes EP44: My Baby Brother Laughed Like an Old Man. A told story, no gore, and nobody lays a hand on a child.
Folklore (docs/horror/SLATE.md, story 44): the third of the three tales the Grimms printed as KHM 39, "Die Wichtelmaenner": the elves have taken a child and left
another; boil water in two eggshells and the other one has to laugh, and when he laughs it is over. He says he is as old as the Westerwald.
The brother who tells it, the bread, the marks on the door frame and the boy who comes home are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

CX, CY = -0.45, 0.62                                            # the cradle, as in eier.py
EZ = 1.06                                                       # my eyes. I am not very tall.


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


SHOTS = (("0", "a2-0.20", "hook"), ("a2-0.20", "gone-0.35", "bread"), ("gone-0.35", "a4-0.20", "mice"), ("a4-0.20", "a5-0.15", "ash"), ("a5-0.15", "b1-0.20", "wink"), ("b1-0.20", "b2-0.10", "come"), ("b2-0.10", "b3-0.15", "tell"),
         ("b3-0.15", "b4-0.10", "weep"), ("b4-0.10", "c1-0.20", "rule"), ("c1-0.20", "c2-0.20", "iron"), ("c2-0.20", "d1-0.25", "marks"), ("d1-0.25", "shells-0.35", "crack"), ("shells-0.35", "d2-0.20", "pots"), ("d2-0.20", "d3-0.10", "sit"),
         ("d3-0.10", "d4-0.15", "talk"), ("d4-0.15", "e1-0.10", "laugh"), ("e1-0.10", "e2-0.15", "out"), ("e2-0.15", "e3-0.20", "back"), ("e3-0.20", "e4-0.15", "hold"), ("e4-0.15", "kn-0.05", "glass"), ("kn-0.05", "f1-0.20", "door"), ("f1-0.20", "end", "son"))
DAY = ("bread", "mice", "ash", "wink")
EMBER, MOON, SOFT, WINDOW = (1.0, 0.56, 0.26), (0.58, 0.72, 1.0), (1.0, 0.90, 0.78), (0.82, 0.91, 1.0)
MOM_T = (1.08, 0.42)                                            # where she stands behind the table


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)), (SHOTS[-1][2], T(SHOTS[-1][0]), T("end")))


def build(st):
    import bpy
    import birch as BI
    import nstage
    import eier as X
    sf = nstage.load_sf()
    rng = random.Random(5)
    sc = sf.build("cine", rng, bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 400
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = X.mats()
    st.room, st.crad, st.pots, st.crack = X.Kitchen(m, rng, sc), X.RG.Cradle(m), X.Pots(m), X.Crack(m)
    st.lit, st.mom, st.old, st.son, st.me = X.Little(m), X.Mother(m), X.Neighbour(m), X.Son(m), X.Me(m)
    st.cuts = X.RU.Shears(m)
    st.hand = {k: X.myhand("me" + k, m, s) for k, s in (("l", -1), ("r", 1))}
    st.puff = X.E.Puffs("e_smoke", 6, True)
    st.says, st.saysk, st.saysm = BI.words(EP["slug"], ("b2", "b4")), BI.words(EP["slug"], ("d3", "d5")), BI.words(EP["slug"], ("f1",))
    st.area = [X.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(5)]
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 28
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def hold(h, at, F, n, gap, k=1.0, rest=(0.62, 0.74, 0.84)):
    """Finger and thumb of a hand (scaled by k) on something small. Returns the matrix of its wrist."""
    import bengal as B
    import gloam as Z
    from mathutils import Vector as V3
    Z.pinch(h, at, F, n, gap, rest)
    key = (h.name if hasattr(h, "name") else id(h), round(gap, 4))
    R = B.grip(V3((0, 0, 0)), V3(F), V3(n))
    return B.grip(V3(at) - R.to_3x3() @ Z._PIN[key][3] * k, V3(F), V3(n))


def animate(st, f):
    import bengal as B
    import birch as BI
    import eier as X
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    M4 = f["cam"]
    cam, CM = M4.translation, M4.to_3x3()
    day = w in DAY
    L = lambda x, y, z: M4 @ V3((x, y, z))                      # a point before my eyes: right, up, back  # noqa: E731
    D3 = lambda x, y, z: CM @ V3((x, y, z))    # noqa: E731
    fl = 0.93 + 0.05 * S(8.3 * t) * S(5.1 * t + 1) + 0.04 * S(13.7 * t)    # the fire is never quiet
    # ---- light
    BI.mist((0, 0, 0))
    st.sky(*(((0.62, 0.68, 0.72), (0.40, 0.48, 0.56), 0.9) if day else ((0.110, 0.175, 0.250), (0.022, 0.038, 0.066), 0.55)))
    st.sun.data.energy = 0.0
    st.sc.view_settings.exposure = 0.75 if day else 0.50
    st.cam_o.data.dof.aperture_fstop = 5.6
    for a in st.area:
        a.data.energy = 0.0
    burn = 0.45 if day else 1.0
    dip = 1.0
    if w == "hook":                                             # the fire ducks, and it is another face
        q = T("lau-0.06")
        dip = 1 - 0.93 * max(0.0, 1 - abs(t - q) / 0.13)
    if w == "laugh":
        g = ease(t, T("d5_e-0.55"), T("d5_e+0.15"))
        dip = (1.0 + 0.45 * ease(t, T("d5-0.1"), T("d5+0.3")) * (0.8 + 0.2 * S(19 * t))) * (1 - 0.97 * g)
    if w == "out":
        dip = 0.0
    if w in ("back", "hold", "glass", "door", "son"):
        burn = 0.42 + 0.35 * ease(t, T("e2"), T("e3"))
    k = burn * dip * fl
    st.m["emberh"].inputs["Emission Strength"].default_value = 1.3 * (0.25 + 0.75 * min(1, burn * dip)) if w != "out" else 0.9 * (1 - 0.75 * ease(t, t0, t1))
    st.room.set(t, tuple(cam), max(0.0, burn * dip), 1.0, misty=0.0 if day else 1.0)
    if day:
        fill(st, 0, (-0.58, 1.95, 1.75), (0.35, -0.2, 0.7), 0.8, 26, WINDOW), fill(st, 1, (0.4, -2.0, 2.1), (0.0, 0.8, 0.8), 1.6, 42, WINDOW), fill(st, 2, (-1.25, 0.55, 0.80), (0.0, 0.4, 0.7), 0.5, 7 * k, EMBER)
    else:
        fill(st, 0, (-1.28, 0.50, 0.78), (0.0, 0.55, 0.85), 0.5, 34 * k, EMBER), fill(st, 1, (0.9, -1.7, 2.1), (-0.2, 0.9, 0.8), 1.5, 20 * (0.35 + 0.65 * min(1, dip)), MOON)
    # ---- everybody waits outside
    st.lit.hide(), st.mom.hide(), st.old.hide(), st.son.set(), st.me.set(), st.cuts.set(), st.crack.set(), st.pots.set(False)
    for h in st.hand.values():
        h.place()
    for q in range(6):
        st.puff.set(q, (0, 0, -300), tuple(cam), 0.05, 0.0, (0.5, 0.5, 0.5), 0.0)
    X.show(st.room.yolk, t > T("crack+0.75") and w in ("crack",))
    X.show([st.room.loaf] + [o for o in X.fam(st.room.loaf) if o.type != "EMPTY"], w not in ("crack",))
    X.show(st.room.prints, w == "ash")
    st.room.door.rotation_euler.z, st.room.latch.rotation_euler.y = 0.0, 0.0
    blink = 1 - max(0.0, 1 - abs((t % 3.7) - 1.9) / 0.09)
    br = 0.004 * S(1.6 * t)
    talk, talkk = BI.talk(st.says, t), BI.talk(st.saysk, t)
    at = lambda x, y, a=0.0: tr((x, y, br)) @ rot(a, 4, "Z")    # noqa: E731
    # ---- the cradle and who sits in it
    rk = 0.035 * S(1.5 * t) if w in ("come", "tell") else 0.0
    if w == "laugh":
        rk = 0.10 * S(7.4 * (t - t0)) * ease(t, T("d5"), T("d5+0.4")) * (1 - 0.7 * ease(t, T("d5_e-0.3"), T("d5_e+0.2")))
    if w == "back":
        rk = 0.075 * S(4.2 * t) * (1 - 0.6 * ease(t, t0, t1))
    MC = tr((CX, CY, 0.0))
    RM = MC @ tr((X.RG.Cradle.RR * rk, 0, X.RG.Cradle.RR)) @ rot(rk, 4, "Y") @ tr((0, 0, -X.RG.Cradle.RR))    # noqa: N806
    empty = w in ("hold", "glass", "door", "son")
    st.crad.set(MC, rk, 0.75)

    def rail(s, lift=0.0, y=-0.175):
        return B.grip(RM @ V3((s * 0.225, y, 0.505 + lift)), RM.to_3x3() @ V3((s * 0.75, -0.35, -0.45)), RM.to_3x3() @ V3((s * 0.10, -0.2, -0.95)))
    SEAT = RM @ tr((0, -0.05, 0.275))    # noqa: N806
    if not empty:
        kw = dict(old=False, hands=(rail(-1), rail(1)), curl=(0.55, 0.4), breath=0.010 * S(2.2 * t))
        if w == "hook":
            o = t > T("lau-0.06")
            g = ease(t, T("lau"), T("lau+0.35")) * o
            ha = S(2 * PI * 4.2 * t)
            kw.update(old=o, yaw=0.06 * S(0.8 * t), nod=0.06 - 0.10 * g + 0.030 * ha * g, tilt=0.05 * S(0.6 * t) + 0.10 * g, gaze=(0, 3), lids=blink * (0.98 + 0.06 * g), jaw=g * (0.55 + 0.30 * ha), smile=0.10 + 0.90 * g)
        if w == "ash":                                          # he watches me find them
            g = ease(t, T("back0-0.5"), T("back0+0.1"))
            kw.update(yaw=0.30 * (1 - g) + 0.10, nod=0.16, gaze=(6 * (1 - g), 2), lids=blink * 0.92, smile=0.15 + 0.35 * g)
        if w == "wink":
            g = ease(t, T("wink-0.10"), T("wink+0.06")) * (1 - ease(t, T("wink+0.42"), T("wink+0.62")))
            h = ease(t, T("wink-0.75"), T("wink-0.30"))
            kw.update(yaw=0.55 * (1 - h), nod=0.04 * (1 - h) - 0.02, tilt=0.10 * g, gaze=(12 * (1 - h), 0), lids=blink if g < 0.01 else 0.98, smile=0.18 + 0.50 * ease(t, T("wink-0.2"), T("wink+0.2")), wink=1.02 * g)
        if w in ("come", "tell"):
            kw.update(yaw=-0.35, nod=-0.16, gaze=(-8, -8), lids=blink * 0.95, smile=0.0)
        if w in ("weep", "rule", "iron"):
            kw.update(yaw=0.2, nod=-0.05, lids=blink, smile=0.0)
        if w == "sit":
            g = path(t, (t0 + 0.15, 0.0), (t0 + 1.25, 1.0))
            sway = 0.05 * math.exp(-3 * max(0, t - t0 - 1.25)) * S(9 * (t - t0 - 1.25)) if t > t0 + 1.25 else 0
            SEAT = RM @ tr((0, 0.030 - 0.080 * g, 0.285 - 0.010 * g)) @ rot(-1.32 * (1 - g) + sway, 4, "X")    # noqa: N806
            low = [B.grip(SEAT @ V3((s * 0.10, -0.115, 0.09)), SEAT.to_3x3() @ V3((-s * 0.45, -0.70, -0.45)), SEAT.to_3x3() @ V3((-s * 0.5, 0.2, -0.8))) for s in (-1, 1)]
            h = ease(t, t0 + 0.9, t0 + 1.5)
            hands = []
            for a, b in zip(low, (rail(-1), rail(1))):
                qa, qb = a.to_quaternion(), b.to_quaternion()
                hands.append(tr(a.translation.lerp(b.translation, h) + V3((0, 0, 0.05 * S(PI * h)))) @ qa.slerp(qb, h).to_matrix().to_4x4())
            z = ease(t, t0 + 1.35, t0 + 1.75)
            kw.update(old=True, hands=tuple(hands), yaw=-0.62 * z, nod=0.10 * (1 - g) + 0.04, gaze=(-10 * z, 0), lids=0.96 if t > t0 + 0.5 else 0.96 * ease(t, t0 + 0.05, t0 + 0.4), smile=0.0)
        if w == "talk":
            g = ease(t, T("never-0.35"), T("never+0.15"))
            kw.update(old=True, yaw=-0.52 * (1 - 0.85 * g) + 0.03 * S(1.7 * t), nod=0.03 + 0.05 * S(2.3 * t) * talkk, tilt=0.05 * S(1.1 * t), gaze=(-14 * (1 - g), -1), lids=blink * (0.80 + 0.20 * ease(t, T("shell0-0.3"), T("shell0"))), jaw=0.62 * talkk, smile=0.12 + 0.45 * ease(t, T("shell0"), T("d3_e")))
        if w == "laugh":
            g = ease(t, t0 + 0.05, T("d5"))
            ha = S(2 * PI * 4.3 * t)
            kw.update(old=True, yaw=0.05 * S(2.1 * t), nod=-0.10 * g + 0.035 * ha * g, tilt=0.08 * S(1.3 * t) * g, lids=blink * (0.92 + 0.10 * g), jaw=g * (0.60 + 0.34 * ha), smile=0.45 + 0.60 * g)
        if w in ("back",):
            q = 0.5 + 0.5 * S(2 * PI * 0.62 * (t - t0))
            wv = [B.grip(SEAT @ V3((s * (0.150 + 0.018 * S(6.1 * t + s)), -0.100, 0.245 + 0.030 * S(7.3 * t + 2 * s))), V3((s * 0.35, -0.25, 0.9)), V3((-s * 0.3, -0.9, -0.2))) for s in (-1, 1)]
            kw.update(hands=tuple(wv), curl=(0.75, 0.6), yaw=0.06 * S(2.3 * t), nod=-0.12 + 0.05 * q, tilt=0.06 * S(1.9 * t), lids=0.08 + 0.08 * (1 - q), jaw=0.85 + 0.55 * q, smile=-0.12)
        st.lit.pose(SEAT, **kw)
    # ---- shot by shot
    if w in ("hook", "sit", "talk", "laugh"):
        fill(st, 2, (0.35, -0.55, 1.15), (CX, CY - 0.05, 0.62), 0.6, 5.5 * (0.3 + 0.7 * min(1, dip)), SOFT)
    if w == "bread":
        fill(st, 3, (0.35, -1.25, 1.55), (0.92, -0.42, 0.78), 0.7, 8, WINDOW)
    if w == "ash":
        fill(st, 3, (0.7, 0.9, 1.9), (1.3, 0.3, 0.2), 0.8, 11, WINDOW)
    if w == "mice":
        g = ease(t, T("a3-0.35"), T("a3+0.15"))
        st.mom.pose(at(*MOM_T, 0.0), yaw=-0.30 * g - 0.10, nod=0.46 - 0.30 * g, tilt=0.05 * g, gaze=(-6 * g, -8 * (1 - g)), lids=blink * (0.80 + 0.16 * g), smile=0.05)
        fill(st, 3, (0.1, -0.7, 1.75), (1.0, 0.4, 1.45), 0.7, 3.5, WINDOW)
    if w == "wink":
        st.mom.pose(at(0.22, 1.72, PI + 0.15), nod=0.18)               # she has her back to us
        fill(st, 3, (0.25, -0.35, 1.15), (CX, CY, 0.65), 0.5, 3.5, WINDOW)
    if w in ("come", "tell", "rule"):
        if w == "come":
            st.area[0].data.energy *= 0.72
        lean = ease(t, t0 + 0.1, t0 + 1.1) if w == "come" else 1 - ease(t, t0 - 0.3, t0 + 0.7) if w == "tell" else 0.0
        M = tr((0.06, 1.24, br)) @ rot(-0.72 + 0.82 * (1 - lean) * (w != "come"), 4, "Z") @ rot(0.30 * lean, 4, "X")
        kw = dict(yaw=-0.25 * lean, nod=0.10 + 0.26 * lean, gaze=(0, -6 * lean), lids=blink * 0.92)
        hands = (None, None)
        if w == "tell":
            z = ease(t, T("forest-0.5"), T("forest"))           # over her shoulder, at the window
            kw.update(yaw=0.10 - 0.42 * z * (1 - ease(t, T("forest+0.9"), T("forest+1.4"))), jaw=0.62 * talk, smile=-0.10)
        if w == "rule":
            M = at(0.06, 1.24, 0.10)
            g = ease(t, T("just-0.35"), T("just+0.05")) * (1 - ease(t, T("home+0.3"), T("home+0.8")))
            kw.update(yaw=0.04 * S(0.9 * t), nod=0.12 - 0.05 * g, tilt=0.03 * S(0.7 * t), jaw=0.62 * talk, lids=blink * (0.80 + 0.15 * g), smile=0.22 * g)
            if g > 0:
                R3 = M.to_3x3()
                h = st.old.g.hands[0]
                h.set((0.02, 0.95, 1.0, 1.0), 0.7)
                p = M @ (V3((-0.20, -0.28, 0.95)).lerp(V3((-0.150, -0.235, 1.290)), g))
                hands = (B.grip(p, R3 @ V3((0.10, -0.10, 1.0)), R3 @ V3((0.45, -0.85, 0.0))), None)
        st.old.pose(M, hands, (0.55, 0.30, -0.80), **kw)
        fill(st, 3, (-0.30, 0.35, 1.55), (0.06, 1.2, 1.5), 0.5, 2.6 if w != "come" else 1.5, SOFT)
    if w == "weep":
        g = ease(t, t0, t0 + 0.7)
        M = at(0.35, 0.95, 0.10)
        R3 = M.to_3x3()
        h = st.mom.g.hands[1]
        h.set((0.14, 0.12, 0.14, 0.20), 0.25)
        p = M @ V3((0.082, -0.128, 1.292 + 0.012 * g))
        st.mom.pose(M, (None, B.grip(p, R3 @ V3((-0.80, -0.22, 0.52)), R3 @ V3((-0.18, 0.95, 0.12)))), (0.80, 0.15, -0.80), yaw=0.05, nod=0.10 + 0.10 * g, tilt=0.07 * g, lids=0.85 - 0.75 * g, smile=-0.25)
        fill(st, 3, (-0.45, 0.10, 1.65), (0.35, 0.9, 1.5), 0.5, 2.4, SOFT)
    if w == "iron":
        M = at(0.08, 0.62, 0.0)
        g = ease(t, T("sciss-0.55"), T("sciss+0.10"))
        z = ease(t, T("reach-0.1"), T("reach+0.6"))
        P = tr(L(0.022 + 0.010 * S(1.1 * t), -0.050 - 0.20 * (1 - g) + 0.004 * S(1.7 * t), -0.36)) @ M4.to_quaternion().to_matrix().to_4x4() @ rot(PI + 0.42, 4, "Z") @ rot(0.35, 4, "X")
        st.cuts.set(P, 0.05)
        q = P @ V3((0, 0.055, 0))
        wr = hold(st.mom.g.hands[0], q, D3(0.72, -0.30, 0.62), D3(-0.10, 0.88, 0.46), 0.0050)
        st.mom.pose(M, (wr, None), (0.75, 0.25, -0.70), yaw=0.0, nod=0.34 - 0.06 * z, tilt=-0.04, gaze=(0, -4), lids=blink * 0.85, smile=0.05)
        a = T("sciss+0.55")                                     # my hand goes out, and stops before it touches
        u = ease(t, a, a + 0.7) * (1 - ease(t, T("told-0.25"), T("told+0.25")))
        tremble = 0.0022 * S(23 * t) * u
        h = st.hand["l"]
        h.set((0.16 + 0.35 * (1 - u), 0.20 + 0.35 * (1 - u), 0.28 + 0.3 * (1 - u), 0.36 + 0.3 * (1 - u)), 0.20)
        if u > 0.001:
            h.place(B.grip(L(-0.085 - 0.06 * (1 - u) + tremble, -0.190 - 0.22 * (1 - u), -0.225), D3(0.42, 0.82, -0.40), D3(0.62, -0.10, -0.78)))
        fill(st, 3, (-0.45, 0.02, 1.35), (0.05, 0.45, 1.2), 0.4, 2.4, SOFT)
    if w == "marks":
        fill(st, 3, (-0.15, 1.45, 1.55), (0.53, 2.2, 1.15), 0.4, 6.5, EMBER)
        g = ease(t, t0 + 0.25, t0 + 1.0)
        a = ease(t, T("same-0.55"), T("same+0.95"))             # my finger, from five to ten
        x = X.POST[0] + 0.030 + 0.200 * a
        h = st.hand["r"]
        h.set((0.02, 0.92, 1.0, 1.0), 0.70)
        F, n = V3((-0.18, 0.80, 0.57)).normalized(), V3((-0.15, 0.55, -0.82)).normalized()
        tip = V3((x, X.FW - 0.080, X.MARK - 0.030)) + V3((0.16, -0.10, -0.32)) * (1 - g)
        h.place(B.grip(tip - F * 0.150, F, n))
    if w == "crack":
        M = at(1.20, 0.24, 0.0) @ rot(0.24, 4, "X")
        c = T("crack")
        b = st.room.bowl
        g = ease(t, c + 0.18, c + 0.50)
        tap = max(0.0, 1 - abs(t - c) / 0.09)
        o = V3((b.x - 0.015, b.y + 0.02, b.z + 0.165 - 0.082 * ease(t, c - 0.35, c) + 0.082 * ease(t, c + 0.02, c + 0.22) - 0.004 * tap))
        d = 0.0302 + 0.026 * g
        A_ = tr(o + V3((-d, 0, 0.010 * g))) @ rot(0.55 * g, 4, "Y") @ rot(PI / 2, 4, "Y")
        B_ = tr(o + V3((d, 0, 0.010 * g))) @ rot(-0.55 * g, 4, "Y") @ rot(-PI / 2, 4, "Y")
        dr = (t - c - 0.24) / 0.34
        st.crack.set(A_, B_, dr if 0 < dr < 1 else None, tuple(o + V3((0, 0, -0.012))), (b.x, b.y, b.z + 0.036))
        wr = []
        for s, Q_ in ((-1, A_), (1, B_)):
            h = st.mom.g.hands[0 if s < 0 else 1]
            q = Q_ @ V3((0, 0, 0.020))
            wr.append(hold(h, q, V3((-s * 0.42, -0.72, -0.55)), V3((-s * 0.80, 0.45, -0.35)), 0.0400, 1.0, (0.42, 0.50, 0.58)))
        st.mom.pose(M, tuple(wr), (0.85, 0.25, -0.55), yaw=0.0, nod=0.52, lids=0.7)
        fill(st, 3, (0.70, -1.15, 1.45), (b.x, b.y, b.z), 0.5, 6.0, EMBER), fill(st, 4, (1.6, -0.9, 1.6), (b.x, b.y, b.z), 0.6, 2.5, SOFT)
    if w in ("pots", "sit", "talk", "laugh", "out"):
        bo = ease(t, T("shells"), T("pots0")) if w == "pots" else 0.35 * (1 - ease(t, t0, t0 + 1.0)) if w == "out" else 1.0
        st.pots.set(True, bo, t, tuple(cam))
    if w == "pots":
        fill(st, 3, (-0.95, 0.20, 0.95), (-1.40, 0.46, 0.44), 0.25, 1.5, SOFT)
    if w == "out":
        fill(st, 3, (-0.95, 0.10, 1.00), (-1.45, 0.50, 0.44), 0.3, 0.8, MOON)
        for q in range(6):
            u = (0.42 * (t - t0) + q / 6) % 1.0
            st.puff.set(q, (-1.62 + 0.06 * S(2.1 * u + q), 0.60 + 0.07 * S(1.7 * u + 2 * q), 0.50 + 0.55 * u), tuple(cam), 0.05 + 0.13 * u, 0.30 * S(PI * u), (0.26, 0.28, 0.32), 0.2 * t + q)
    if w == "back":
        fill(st, 2, (0.35, -0.55, 1.15), (CX, CY - 0.05, 0.62), 0.6, 7.5, SOFT)
    if w in ("hold", "door"):                                   # he is on her arm
        if w == "hold":
            sway = 0.055 * S(1.35 * t)
            M = tr((0.10 + 0.03 * S(1.35 * t), 0.98, br)) @ rot(0.12 + sway, 4, "Z")
        else:
            g = ease(t, t0 + 0.75, t0 + 1.7)
            M = tr((0.80, 1.02 + 0.16 * g, br + 0.006 * S(8 * t) * g * (1 - g) * 4)) @ rot(PI - 0.10, 4, "Z")
        R3 = M.to_3x3()
        LM = M @ tr((0.085, -0.158, 1.060)) @ rot(PI - 0.30, 4, "Z") @ rot(-0.10, 4, "X")    # noqa: N806
        LR = LM.to_3x3()    # noqa: N806
        q = [B.grip(LM @ V3((s * 0.070, -0.100, 0.215)), LR @ V3((-s * 0.15, -0.75, 0.55)), LR @ V3((0, -0.6, -0.75))) for s in (-1, 1)]
        st.lit.pose(LM, hands=tuple(q), curl=(0.45, 0.3), breath=0.012 * S(1.8 * t), yaw=0.25 if w == "hold" else 0.0, nod=0.10 if w == "hold" else 0.02, tilt=0.12, lids=0.12 if w == "hold" else blink * 0.95, smile=0.10)
        hd = []
        for i, (p, F, n) in enumerate(((V3((0.035, -0.285, 1.215)), V3((0.86, -0.12, 0.42)), V3((0.10, 0.98, 0.0))), (V3((0.205, -0.225, 1.060)), V3((-0.90, -0.20, 0.05)), V3((0.0, 0.70, 0.70))))):
            h = st.mom.g.hands[i]
            h.set((0.16, 0.14, 0.16, 0.22), 0.25)
            hd.append(B.grip(M @ p, R3 @ F, R3 @ n))
        if w == "door":
            g2 = ease(t, t0 + 1.35, t0 + 2.1)
            h = st.mom.g.hands[0]
            pt = V3((0.785, X.FW - 0.075, 1.070))
            h.set((0.35, 0.40, 0.45, 0.50), 0.30)
            hd[0] = hd[0] if g2 <= 0 else B.grip((M @ V3((0.035, -0.285, 1.215))).lerp(pt - V3((-0.10, 0.95, 0.0)) * 0.150, g2), V3((-0.10, 0.95, 0.0)), V3((0.2, 0.0, -1.0)))
        kw = dict(yaw=-0.20, nod=0.20, tilt=-0.16 + 0.03 * S(1.35 * t), lids=0.10, smile=0.85) if w == "hold" else dict(yaw=-0.25 * (1 - ease(t, t0 + 0.2, t0 + 0.7)), nod=0.0, lids=blink)
        st.mom.pose(M, tuple(hd), (0.80, 0.20, -0.75), **kw)
        if w == "hold":
            fill(st, 3, (-0.55, 0.05, 1.60), (0.12, 0.9, 1.45), 0.5, 3.4, SOFT)
    if w == "glass":                                            # and there I am
        g = ease(t, T("notice-0.2"), T("notice+0.5"))
        ha = S(2 * PI * 4.0 * t) * g
        fw = D3(0, 0, -1)
        p = V3((cam.x, 2 * (X.FW + 0.115) - cam.y, cam.z))      # as far behind the pane as I am before it
        st.me.set(tr(p) @ rot(0.0, 4, "Z"), yaw=0.03 * S(1.3 * t), nod=0.02 + 0.03 * ha, tilt=0.05 * S(0.9 * t), gaze=(0, 0), lids=blink * (0.95 + 0.10 * g), jaw=g * (0.42 + 0.26 * ha), smile=0.12 + 0.95 * g)
        fill(st, 3, (p.x - 0.42, p.y - 0.62, p.z + 0.12), tuple(p), 0.3, 2.6, (1.0, 0.74, 0.50)), fill(st, 4, (p.x + 0.5, p.y - 0.5, p.z + 0.35), tuple(p), 0.3, 1.8, MOON)
    if w == "door":
        for a in (0.04, 0.35, 0.65):
            u = t - T("kn") - a
            if 0 <= u < 0.25:
                st.room.door.rotation_euler.z = 0.012 * math.exp(-u * 16) * C(60 * u)
                st.room.latch.rotation_euler.y = 0.10 * math.exp(-u * 14) * abs(S(50 * u))
        if t > t0 + 2.0:
            st.room.latch.rotation_euler.y = 0.30 * ease(t, t0 + 2.0, t0 + 2.3)
        fill(st, 3, (-0.2, 0.0, 1.9), (0.9, 2.1, 1.1), 0.6, 5.0, SOFT)
    if w == "son":
        st.room.door.rotation_euler.z = math.radians(108)
        g = ease(t, T("mom0-0.55"), T("mom0-0.05"))
        st.son.set(tr((1.07, 2.40 + 0.0, 0.012)) @ rot(0.0, 4, "Z"), yaw=0.42 * (1 - ease(t, T("calls-0.2"), T("calls+0.3"))) - 0.30 * ease(t, T("mom0+0.15"), T("mom0+0.7")), nod=0.02 + 0.06 * ease(t, T("mom0+0.15"), T("mom0+0.7")), gaze=(0, 0), lids=blink,
                   jaw=0.45 * max(0.0, 1 - abs(t - T("mom0+0.12")) / 0.20), smile=0.0)
        fill(st, 2, (1.6, 4.6, 2.9), (1.05, 2.4, 1.1), 1.2, 46, MOON), fill(st, 3, (0.02, 1.35, 1.60), (0.55, 2.2, 1.15), 0.4, 8.0, EMBER), fill(st, 4, (0.6, 0.6, 1.5), (1.05, 2.3, 1.3), 0.4, 2.2 + 2.0 * g, SOFT)


FACE = (CX, CY - 0.13, 0.61)
FOCUS = dict(hook=FACE, bread=(0.90, -0.46, 0.78), mice=(1.06, 0.31, 1.48), wink=FACE, come=(0.10, 1.12, 1.35), tell=(0.10, 1.12, 1.48), weep=(0.35, 0.86, 1.48), rule=(0.15, 1.14, 1.48), marks=(0.53, 2.12, 1.15), crack=(1.21, -0.34, 0.88),
             pots=(-1.40, 0.42, 0.445), sit=FACE, talk=FACE, laugh=FACE, out=(-1.45, 0.50, 0.45), back=FACE, hold=(0.12, 0.88, 1.45), door=(0.80, 1.35, 1.25), son=(1.05, 2.33, 1.25))


def focus(st, f):
    from mathutils import Vector as V3
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    z = lambda p: max(0.12, -(f["cam"].inverted() @ V3(p)).z)    # noqa: E731
    if w == "ash":
        return path(t, (T("back0-0.3"), 1.05), (T("back0+0.3"), z(FACE)))
    if w == "iron":
        return path(t, (T("sciss-0.3"), 0.75), (T("sciss+0.2"), 0.38))
    if w == "glass":                                            # what a window shows lies as far behind it as I am before it
        return path(t, (t0 + 0.5, 1.2), (t0 + 1.2, 2 * (2.2 + 0.115 - f["cam"].translation.y)))
    return z(FOCUS[w])


def movers(st):
    import eier as X
    mesh = lambda *r: [o for q in r for o in X.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(handl=mesh(st.hand["l"].root), handr=mesh(st.hand["r"].root), mom=st.mom.parts(), old=st.old.parts(), little=st.lit.parts(), son=st.son.obs, cradle=[o for o in st.crad.obs if o.name != "r_quilt"],
                shears=mesh(st.cuts.root)), ("moon", "cam", "e_mist", "e_steam", "e_smoke", "e_bub", "f_")


CAMERA = [
    ("0.0", *look((-0.36, -0.30, 1.01), (CX, 0.54, 0.62), 40)), ("lau-0.10", *look((-0.37, -0.22, 0.98), (CX, 0.54, 0.62), 41)), ("a2-0.20", *look((-0.40, -0.05, 0.88), (CX, 0.52, 0.615), 45)),
    ("a2-0.20", *look((0.52, -1.10, 1.02), (0.92, -0.42, 0.775), 40, "cut")), ("gone-0.35", *look((0.62, -0.98, 0.94), (0.92, -0.42, 0.775), 45)),
    ("gone-0.35", *look((0.62, -0.86, EZ + 0.02), (1.02, 0.34, 1.30), 32, "cut")), ("a4-0.20", *look((0.66, -0.76, EZ + 0.02), (1.02, 0.34, 1.33), 33)),
    ("a4-0.20", *look((-0.22, -0.72, EZ), (-0.40, -0.06, 0.02), 30, "cut")), ("pantry-0.55", *look((-0.16, -0.70, EZ), (-0.26, -0.18, 0.02), 30)), ("pantry+0.25", *look((0.05, -0.42, EZ), (1.62, 0.62, 0.42), 25)),
    ("back0-0.35", *look((0.05, -0.42, EZ), (1.55, 0.60, 0.42), 25)), ("back0+0.35", *look((-0.30, -0.62, EZ), (CX, 0.50, 0.56), 33)), ("a5-0.15", *look((-0.31, -0.58, EZ), (CX, 0.50, 0.57), 34)),
    ("a5-0.15", *look((-0.70, -0.42, 0.80), (-0.30, 0.60, 0.86), 31, "cut")), ("b1-0.20", *look((-0.66, -0.26, 0.80), (-0.33, 0.60, 0.80), 35)),
    ("b1-0.20", *look((-0.62, -0.62, EZ), (-0.18, 1.0, 1.02), 29, "cut")), ("b2-0.10", *look((-0.60, -0.50, EZ), (-0.18, 1.0, 1.04), 31)),
    ("b2-0.10", *look((-0.20, 0.12, 1.20), (0.05, 1.20, 1.47), 40, "cut")), ("b3-0.15", *look((-0.16, 0.26, 1.24), (0.05, 1.20, 1.48), 42)),
    ("b3-0.15", *look((0.12, 0.16, 1.16), (0.35, 0.88, 1.44), 40, "cut")), ("b4-0.10", *look((0.14, 0.24, 1.20), (0.35, 0.88, 1.45), 41)),
    ("b4-0.10", *look((0.02, 0.44, 1.32), (0.03, 1.16, 1.455), 40, "cut")), ("c1-0.20", *look((0.03, 0.54, 1.36), (0.03, 1.16, 1.47), 42)),
    ("c1-0.20", *look((0.06, -0.12, EZ), (0.08, 0.56, 1.28), 30, "cut")), ("sciss+0.10", *look((0.06, -0.10, EZ), (0.08, 0.56, 1.22), 30)), ("c2-0.20", *look((0.05, -0.16, EZ), (0.08, 0.56, 1.22), 30)),
    ("c2-0.20", *look((0.34, 1.52, 1.10), (0.52, 2.17, 1.150), 40, "cut")), ("d1-0.25", *look((0.46, 1.60, 1.12), (0.535, 2.17, 1.148), 40)),
    ("d1-0.25", *look((1.10, -1.00, 1.09), (1.215, -0.32, 0.875), 36, "cut")), ("shells-0.35", *look((1.14, -0.93, 1.07), (1.215, -0.32, 0.855), 38)),
    ("shells-0.35", *look((-1.08, 0.12, 0.80), (-1.405, 0.48, 0.440), 46, "cut")), ("d2-0.20", *look((-1.18, 0.23, 0.70), (-1.395, 0.462, 0.440), 52)),
    ("d2-0.20", *look((-0.34, -0.42, 1.04), (CX, 0.62, 0.60), 33, "cut")), ("d3-0.10", *look((-0.35, -0.34, 1.00), (CX, 0.58, 0.62), 35)),
    ("d3-0.10", *look((-0.40, 0.00, 0.70), (CX, 0.50, 0.615), 42, "cut")), ("d4-0.15", *look((-0.42, 0.06, 0.68), (CX, 0.50, 0.615), 46)),
    ("d4-0.15", *look((-0.36, -0.28, 0.86), (CX, 0.52, 0.62), 40, "cut")), ("e1-0.10", *look((-0.40, 0.02, 0.76), (CX, 0.50, 0.62), 45, roll=4)),
    ("e1-0.10", *look((-0.92, 0.02, 0.86), (-1.46, 0.52, 0.47), 36, "cut")), ("e2-0.15", *look((-0.94, 0.04, 0.84), (-1.46, 0.52, 0.47), 37)),
    ("e2-0.15", *look((-0.36, -0.30, 1.01), (CX, 0.54, 0.60), 40, "cut")), ("e3-0.20", *look((-0.38, -0.18, 0.96), (CX, 0.54, 0.61), 42)),
    ("e3-0.20", *look((-0.26, 0.02, 1.16), (0.13, 0.92, 1.36), 38, "cut")), ("e4-0.15", *look((-0.22, 0.08, 1.18), (0.13, 0.92, 1.37), 39)),
    ("e4-0.15", *look((-0.36, 1.12, 1.16), (-0.72, 2.31, 1.10), 34, "cut")), ("notice-0.35", *look((-0.37, 1.38, 1.150), (-0.385, 2.31, 1.135), 46)), ("kn-0.05", *look((-0.375, 1.66, 1.150), (-0.380, 2.31, 1.150), 64)),
    ("kn-0.05", *look((0.20, -0.42, EZ), (0.92, 1.90, 1.12), 29, "cut")), ("f1-0.20", *look((0.28, -0.24, EZ), (0.94, 1.90, 1.12), 30)),
    ("f1-0.20", *look((0.42, 0.38, EZ), (0.88, 2.25, 1.06), 26, "cut")), ("end", *look((0.54, 0.98, EZ + 0.02), (0.88, 2.25, 1.17), 31)),
]

AIR, ONE = dict(fade=0.06, fadein=0.03), dict(loop=False, fade=0.2, fadein=0.002)
EP = dict(
    slug="eggshell", look="tenebris", build=build, animate=animate, focus=focus, movers=movers,
    pairs=[("handl", "mom"), ("handl", "shears"), ("little", "cradle"), ("little", "mom"), ("little", "old"), ("mom", "cradle"), ("old", "cradle"), ("old", "mom")],
    black=[], black_from=None, live=True, mute=[], choices=[],
    say=[
        dict(id="a1", text="My baby brother is six months old. Last night, he laughed like an old man.", pre=0.35, post=1.70, marks={"lau": "laughed"}),
        dict(id="a2", text="It started with the bread. Every morning, half a loaf was gone.", post=0.25, marks={"gone": "half"}),
        dict(id="a3", text="I told Mom it was mice.", post=0.55),
        dict(id="a4", text="Then we found footprints in the ash. Tiny ones. From the cradle, to the pantry, and back.", post=0.45, marks={"pantry": "pantry", "back0": "back"}),
        dict(id="a5", text="And whenever Mom turned around, he winked at me.", post=0.75, marks={"wink": "winked"}),
        dict(id="b1", text="So Mom called the old woman next door. She took one look at him.", post=0.40),
        dict(id="b2", text="That's not your boy, dear. The ones in the forest took yours, and left you one of their own.", post=0.45, voice="muhme", marks={"forest": "forest"}),
        dict(id="b3", text="Mom started to cry.", post=0.40),
        dict(id="b4", text="Don't you hurt him. Don't even raise your voice. Just make him laugh. If they laugh, they have to go home.", post=0.55, voice="muhme", marks={"just": "just", "home": "home"}),
        dict(id="c1", text="Until then, we had to hang iron over the cradle. Mom gave me the scissors. I told her I couldn't reach.", post=0.50, marks={"sciss": "scissors", "told": "told", "reach": "reach"}),
        dict(id="c2", text="I'm small for my age. She marks the door frame every birthday. Same spot, every time.", post=0.60, marks={"same": "same"}),
        dict(id="d1", text="That night, Mom cracked two eggs and poured out the insides. She filled the shells with water, and set them on the fire. Like two tiny pots.", post=0.55, marks={"crack": "cracked", "shells": "filled", "pots0": "pots"}),
        dict(id="d2", text="My brother sat up.", post=0.95),
        dict(id="d3", text="I am as old as the forest! And I have never seen anybody cook in an eggshell!", post=0.25, voice="wechsel", marks={"never": "never", "shell0": "eggshell"}),
        dict(id="d4", text="And he laughed.", post=0.10),
        dict(id="d5", text="Hah! Ha ha ha ha ha ha!", post=0.55, voice="wechsel"),
        dict(id="e1", text="The fire went out.", post=0.55),
        dict(id="e2", text="And when it came back, there was a baby in the cradle. Her baby. Crying.", post=0.55),
        dict(id="e3", text="I have never seen Mom so happy.", post=0.45),
        dict(id="e4", text="She was so happy, she didn't notice that I'd laughed, too.", post=1.45, marks={"notice": "notice", "too": "too"}),
        dict(id="kn", hold=2.35),
        dict(id="f1", text="There's a boy at our door now. He's taller than me. And he's calling her Mom.", post=1.30, marks={"taller": "taller", "calls": "calling", "mom0": "Mom"}),
    ],
    spoken={}, camera=CAMERA, 
    mix=[
        ("hearth", 0, "a2-0.20", 0.34, AIR), ("wechsel_laugh", "a1_e+0.02", "a2-0.22", 0.62, dict(loop=False, fade=0.05, fadein=0.002, start=0.14)), ("candle_flare", "lau-0.20", "lau+0.7", 0.24, ONE),
        ("dawn", "a2-0.20", "b1-0.20", 0.13, AIR), ("kitchen_clock", "a2-0.20", "b1-0.20", 0.15, AIR), ("crust_bite", "gone-0.75", "gone+0.9", 0.40, ONE), ("scamper", "a3_e-0.15", "a4-0.10", 0.20, ONE),
        ("bare_steps", "a4+1.2", "back0-0.10", 0.30, dict(loop=False, fade=0.3, fadein=0.1)), ("cloth_tilt", "back0+0.1", "back0+1.0", 0.16, ONE),
        ("hearth", "b1-0.20", "d1-0.25", 0.24, AIR), ("snow_night", "b1-0.20", "d1-0.25", 0.13, AIR), ("cart_creak", "b1-0.20", "b2-0.10", 0.20, AIR), ("wool_coat", "b1+0.2", "b1+2.4", 0.22, ONE),
        ("wool_coat", "b4+0.1", "b4+1.6", 0.16, ONE), ("iron_touch", "sciss-0.25", "sciss+1.6", 0.34, ONE), ("breath_in", "told-0.35", "told+0.9", 0.26, ONE), ("chalk_three", "same-0.35", "same+1.2", 0.16, ONE),
        ("hearth", "d1-0.25", "d5_e+0.12", 0.32, AIR), ("snow_night", "d1-0.25", "kn-0.05", 0.13, AIR), ("clay_crack", "crack-0.02", "crack+0.9", 0.46, ONE), ("palm_wet", "crack+0.50", "crack+1.4", 0.26, ONE),
        ("pot_simmer", "shells-0.35", "d2-0.20", 0.38, AIR), ("pot_simmer", "d2-0.20", "d5_e+0.12", 0.17, AIR), ("cart_creak", "d2-0.20", "d3-0.10", 0.34, AIR), ("cloth_tilt", "d2-0.05", "d2+1.2", 0.28, ONE),
        ("cart_creak", "d4-0.15", "d5_e", 0.30, AIR), ("lamp_out", "d5_e-0.15", "d5_e+1.2", 0.55, ONE), ("candle_flare", "e2-0.15", "e2+1.4", 0.34, ONE),
        ("hearth", "e2-0.15", "end", 0.20, AIR), ("baby_woods", "e2+0.35", "e3-0.20", 0.30, dict(loop=False, fade=0.05, fadein=0.05)), ("cart_creak", "e2-0.15", "e3-0.20", 0.18, AIR), ("cloth_tilt", "e3-0.15", "e3+1.0", 0.16, ONE),
        ("wechsel_kid", "e4_e+0.05", "kn-0.06", 0.36, dict(loop=False, fade=0.10, fadein=0.01, start=0.16)),
        ("door_three", "kn", "kn+1.6", 0.62, ONE), ("latch_door", "kn+1.90", "f1+1.4", 0.46, dict(loop=False, fade=0.4, fadein=0.002)), ("hollow_night", "kn-0.05", "f1-0.20", 0.14, AIR), ("hollow_night", "f1-0.20", "end", 0.34, AIR),
    ],
    sound=dict(drone=[("0", 0.36), ("lau", 0.62), ("a2-0.20", 0.22), ("a5", 0.42), ("b1", 0.36), ("forest", 0.52), ("b4", 0.32), ("c1", 0.40), ("same", 0.55), ("d1", 0.34), ("d2-0.10", 0.60), ("d4", 0.44), ("d5_e", 0.0), ("e2", 0.14), ("e4", 0.36), ("notice", 0.62), ("kn-0.05", 0.0), ("f1-0.2", 0.50), ("taller", 0.60), ("end", 0.36)],
               booms=[("lau-0.06", 0.45), ("wink", 0.26), ("same", 0.24), ("d2", 0.30), ("d5_e+0.05", 0.60), ("e4_e+0.02", 0.36), ("f1-0.15", 0.42)], heart=[("d3-0.1", "d4-0.1"), ("notice", "kn-0.1")], sting=[]),
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
