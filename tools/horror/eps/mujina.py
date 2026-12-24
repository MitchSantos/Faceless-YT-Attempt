"""Nightmare Minutes EP40: My Phone Doesn't Recognize My Face Anymore. A told story, no gore.
Folklore (docs/horror/SLATE.md, story 40): the faceless ones of the hill of Kii in Tokyo, "Mujina" in Lafcadio Hearn's Kwaidan (1904): a woman who weeps by the
moat and strokes her face away, and a noodle seller at the top who asks "anything like this?" The phone, the hot towel and what is on it are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

HX, LX, LY, BX, BY = 80.0, -2.18, 8.3, 0.55, 41.0               # as in kii.py: home, the woman, the cart
SX, SY, SZ = HX + 1.02, 1.00, 0.92                              # the shelf


def up(y):
    return 0.070 * y


LZ, BZ_ = up(LY) + 0.11, up(BY)


def look(p, q, ln, *cut):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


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


SHOTS = (("0", "a2-0.20", "hook"), ("a2-0.20", "a3-0.30", "still"), ("a3-0.30", "b1-0.35", "old"), ("b1-0.35", "b2-0.30", "far"), ("b2-0.30", "turned-0.30", "ask"), ("turned-0.30", "b4-0.15", "wipe"), ("b4-0.15", "b5-0.35", "blank"),
         ("b5-0.35", "light-0.30", "run"), ("light-0.30", "b6-0.35", "top"), ("b6-0.35", "took-0.30", "cart"), ("took-0.30", "b7-0.35", "man"), ("b7-0.35", "v2-0.30", "towel"), ("v2-0.30", "just-0.25", "same"), ("just-0.25", "c2-0.30", "door"),
         ("c2-0.30", "c3-0.30", "no1"), ("c3-0.30", "c4-0.35", "no2"), ("c4-0.35", "his-0.30", "pocket"), ("his-0.30", "c5-0.35", "warm"), ("c5-0.35", "c6-0.35", "fold"), ("c6-0.35", "v5_e+0.12", "shelf"), ("v5_e+0.12", "end", "final"))
HOME = ("hook", "door", "no1", "no2", "pocket", "warm", "fold", "shelf", "final")
SOFT = (1.0, 0.90, 0.76)
STALL = ("top", "cart", "man", "towel", "same")
MOON, WARM, GREEN, COOL, RED = (0.55, 0.80, 0.86), (1.0, 0.72, 0.42), (0.72, 1.0, 0.84), (0.55, 0.78, 1.0), (1.0, 0.42, 0.34)


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)), (SHOTS[-1][2], T(SHOTS[-1][0]), T("end")))


def build(st):
    import bpy
    import birch as BI
    import kii as A
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 400
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = A.mats()
    st.hill, st.cart, st.home = A.Hill(m, random.Random(3)), A.Cart(m, random.Random(4)), A.Home(m)
    st.lady = A.Lady(m)
    st.lady.dressed("wife")
    st.so, st.me = A.soba(m), A.me(m)
    st.me.blank.set(-2.0)
    st.ph, st.roll, st.mask = A.Phone(m), A.Roll(m), A.Mask(m)
    st.tow, st.tws = A.Towel(m), A.Towel(m, "k_tws", 31, 31, 0.24, 0.20)
    st.hand = {k: A.E.myhand("me" + k, m, m["meskin"], m["menail"], m["jacket"], s, size=1.0) for k, s in (("l", -1), ("r", 1))}
    st.steam = A.E.Puffs("k_hot", 5, True)
    st.says = BI.words(EP["slug"], ("v1", "v2"))
    st.area = [A.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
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


def phone(st, P, on, k=1.0):
    """The phone at P (its screen looks to -Y) in my right hand."""
    import bengal as B
    from mathutils import Vector as V3
    st.ph.set(P, on, k)
    R = P.to_3x3()
    h = st.hand["r"]
    h.set((0.10, 0.10, 0.12, 0.16), 0.42)
    h.place(B.grip(P @ V3((0.034, 0.034, -0.128)), R @ V3((-0.26, 0.06, 1.0)), R @ V3((-0.05, -1, 0.0))))


def hot(st, t, at, cam, k=1.0):
    """Steam off the towel."""
    S = math.sin
    for i in range(5):
        u = (t * 0.55 + i / 5) % 1.0
        p = (at[0] + 0.050 * S(i * 2.4 + 1) + 0.012 * S(3 * t + i), at[1] + 0.010 * S(i * 5), at[2] + 0.020 + 0.150 * u)
        st.steam.set(i, p if k > 0 else (0, 0, -90), cam, 0.026 + 0.050 * u, float(0.30 * k * S(math.pi * u) ** 0.8), (0.60, 0.55, 0.46), 0.6 * t + i)


def animate(st, f):
    import bengal as B
    import birch as BI
    import kii as A
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    home = w in HOME
    cam, CM = f["cam"].translation, f["cam"].to_3x3()
    st.sky((0.030, 0.062, 0.062), (0.008, 0.018, 0.022), 1.0), BI.mist((0.010, 0.022, 0.022) if not home else (0, 0, 0))
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 0.0 if home else 1.1, MOON, 0.03
    st.sun.matrix_world = V3((0.55, 0.35, -0.75)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = 0.55
    st.cam_o.data.dof.aperture_fstop = 5.6
    for a in st.area:
        a.data.energy = 0.0
    # ---- places
    dim = 1.0
    if w == "same":                                             # his lamps go out: two breaths, then nothing
        a = T("v2_e")
        dim = 1.0 if t < a + 0.55 else 0.25 if t < a + 0.65 else 0.8 if t < a + 0.77 else max(0.0, 0.5 * (1 - (t - a - 0.77) / 0.25))
    st.hill.set(not home, (620, 620, 620) if w not in ("man", "towel", "same") else (620, 620, 260 * dim))
    st.cart.set(w in STALL or w == "run", dim, t, tuple(cam), 0.08 if w in ("man", "towel", "same") else 1.0)
    lamp = ease(t, T("lit-0.05"), T("lit+0.10")) if w == "no2" else 1.0 if w in ("pocket", "warm", "fold", "shelf", "final") else 0.0
    st.home.set(home, lamp, PI / 2 * ease(t, T("lock-0.02"), T("lock+0.26")) if w == "door" else PI / 2)
    # ---- everybody is away unless the shot wants them
    st.lady.gone(), st.so.hide(), st.me.hide(), st.ph.set(), st.roll.set(), st.tow.set(), st.tws.set()
    st.mask.root.matrix_world = A.FAR
    hot(st, t, (0, 0, 0), tuple(cam), 0.0)
    for h in st.hand.values():
        h.place()
    face = CM.copy()                                            # something held up to the lens: x right, -y towards me, z up
    face = Matrix((tuple(CM @ V3((1, 0, 0))), tuple(CM @ V3((0, 0, -1))), tuple(CM @ V3((0, 1, 0))))).transposed().to_4x4()
    M4 = f["cam"]
    L = (LX, LY, LZ)
    # ---- shot by shot
    if w in ("hook", "no1", "no2"):
        if w == "hook":
            on = "scan" if T("know+0.05") <= t < T("face+0.10") else "no"
            q = max(0.0, 1 - abs(t - T("face+0.25")) / 0.15) + max(0.0, 1 - t / 0.4) * 0.6
            at, ry = (HX + 0.004, 1.07, 1.322), 0.0
        elif w == "no1":
            on = "scan" if t < T("v3-0.12") else "no"
            q = max(0.0, 1 - abs(t - T("v3+0.05")) / 0.17)
            at, ry = (HX + 0.004, 1.07, 1.322 - 0.30 * (1 - ease(t, t0 - 0.15, t0 + 0.55))), 0.10 * (1 - ease(t, t0, t0 + 0.7))
        else:
            on = "no" if t < T("lit+0.55") else "scan" if t < T("v4-0.12") else "no"
            q = max(0.0, 1 - abs(t - T("v4+0.05")) / 0.17)
            at, ry = (HX - 0.05, 1.07, 1.322), 0.05
        P = tr((at[0] + 0.0035 * q * S(70 * t), at[1], at[2])) @ rot(ry, 4, "Y") @ rot(-0.30, 4, "X")
        phone(st, P, on)
        if w == "no2" and t < T("lit-0.10"):                    # my other sleeve wipes the glass
            a, b = T("clean-0.10"), T("clean+0.90")
            k = ease(t, a - 0.30, a) * (1 - ease(t, b, b + 0.40))
            h = st.hand["l"]
            h.set((0.10, 0.12, 0.16, 0.24), 0.30)
            R3 = P.to_3x3()
            c = P @ V3((0.008 + 0.012 * S(13 * t) - 0.16 * (1 - k), -0.018 - 0.05 * (1 - k), 0.004 + 0.026 * C(13 * t) - 0.10 * (1 - k)))
            fw = V3((0.93, 0.05, 0.36)).normalized()
            h.place(B.grip(c - R3 @ fw * 0.172, R3 @ fw, R3 @ V3((0.0, 1.0, -0.05))))
        cc = dict(no=RED, scan=COOL).get(on, GREEN)
        fill(st, 0, (HX, 1.02, 1.34), (HX, 0.7, 1.50), 0.08, 0.5, cc), fill(st, 1, (HX - 0.6, 0.45, 2.1), (HX, 1.1, 1.3), 0.4, 6.0, COOL), fill(st, 2, (HX - 0.8, 1.2, 2.2), (HX + 0.35, 2.2, 1.2), 0.5, 7.0, MOON)
        if lamp:
            fill(st, 3, (HX + 0.85, 0.55, 1.45), (HX, 1.07, 1.3), 0.25, 5.0 * lamp, WARM)
    if w == "still":
        q = ease(t, T("walk-0.30"), T("walk+0.35"))
        sw = 0.006 * S(5.2 * t)
        P = M4 @ tr((0.004 + 0.02 * q + sw * 0.4, -0.006 - 0.44 * q + 0.004 * S(10.4 * t), -0.30 + 0.06 * q))
        P = tr(P.translation) @ face @ rot(-0.06 - 0.5 * q, 4, "X") @ rot(0.03, 4, "Y")
        phone(st, P, "scan2" if t < T("know2-0.05") else "ok2")
        fill(st, 0, tuple(M4 @ V3((0, -0.02, -0.26))), tuple(M4 @ V3((0, 0.05, 0.1))), 0.08, 0.35 * (1 - q), COOL), fill(st, 1, tuple(M4 @ V3((-0.7, 0.8, 0.1))), tuple(M4 @ V3((0, -0.05, -0.3))), 0.4, 2.4, GREEN)
    if w in ("old", "far", "ask"):
        sob = 0.5 + 0.5 * S(3.1 * t)
        if w == "ask":
            sob *= 1 - ease(t, T("okay-0.2"), T("okay+0.2"))
        jerk = 0.006 * sob * S(17 * t)
        st.lady.wipe(0.03 + 0.02 * sob, (L[0], L[1], L[2] + jerk), -PI / 2, t, False, 0.16 + 0.05 * sob, 0.0, 0.3, lean=0.07 + 0.02 * sob)
        if w == "far":
            fill(st, 0, (-0.9, LY - 1.6, LZ + 2.4), (LX, LY, LZ + 1.0), 0.8, 16, GREEN)
        if w == "ask":
            fill(st, 0, (-0.6, LY - 1.8, LZ + 2.1), (LX, LY, LZ + 1.1), 0.6, 15, GREEN), fill(st, 1, (-3.6, LY + 0.6, LZ + 1.9), (LX, LY, LZ + 1.4), 0.4, 6, MOON)
    if w in ("wipe", "blank"):
        a = T("wiped-0.10")
        q = path(t, (a, 0.27), (a + 0.40, 0.0), (T("eyes+0.05"), 0.0), (T("eyes+0.60"), 0.27), (T("nose-0.10"), 0.27), (T("nose+0.45"), 0.41), (T("mouth-0.10"), 0.41), (T("mouth+0.50"), 0.60), (T("b4-0.15"), 0.60), (T("b4+1.10"), 1.75))
        fc = path(t, (T("turned-0.20"), -PI / 2), (T("turned+0.75"), 0.24)) if w == "wipe" else 0.24
        st.lady.wipe(q, L, fc, t, t >= a + 0.40, 0.05 + 0.05 * (1 - ease(t, T("turned+0.3"), T("turned+1.0"))), 0.10 * ease(t, T("left-0.2"), T("left+1.4")) if w == "blank" else 0.0, 0.62, 2.0)
        fill(st, 0, (-0.9, LY - 1.6, LZ + 1.9), (LX, LY, LZ + 1.45), 0.5, 10, GREEN), fill(st, 1, (-3.6, LY - 0.6, LZ + 1.9), (LX, LY, LZ + 1.45), 0.4, 5, MOON)
    if w in STALL:
        k = st.so.k
        G = tr((BX, BY + 0.66, BZ_))
        hands, hint, nod, turn, lean = [None, None], (0.75, 0.55, -0.55), 0.0, 0.0, 0.0
        jaw = BI.talk(st.says, t)
        st.so.blank.set(None)
        if w in ("top", "cart"):
            nod, turn = 0.24 + 0.03 * S(2.0 * t), -0.30 + 0.06 * S(1.1 * t)
            st.so.pose(G, 0.0, 0.05, nod=nod, turn=turn), st.so.look(0, 0, 0.55, 0.3)
        if w == "man":
            u = ease(t, T("took-0.05"), T("took+0.55"))
            nod, turn = 0.24 * (1 - u) + 0.03 + 0.03 * jaw, -0.30 * (1 - u)
            g = ease(t, T("here-0.45"), T("here+0.20"))
            hh = st.so.hands[0]
            hh.set((0.30, 0.30, 0.32, 0.36), 0.30)
            at = V3((BX - 0.03 - 0.10 * (1 - g), BY + 0.28 + 0.10 * (1 - g), BZ_ + 1.290 - 0.36 * (1 - g)))
            fw = V3((0.20, -0.96, 0.10))
            wr = B.grip(at - fw * 0.092 + V3((0, 0, -0.036)), fw, V3((0.05, 0.10, 1.0)))
            st.so.pose(G, 0.0, 0.03 + 0.05 * g, nod=nod, turn=turn, hands=(wr if g > 0 else None, None), hint=(0.8, 0.35, -0.6))
            st.so.look(0, 0, 0.85, 0.35 + 0.35 * g, 0.75 * jaw)
            if g > 0:
                st.roll.set(tr(at) @ rot(0.16, 4, "Z"))
                hot(st, t, tuple(at), tuple(cam), 0.55 * g)
            fill(st, 0, (BX - 0.6, BY - 0.45, BZ_ + 1.90), (BX, BY + 0.6, BZ_ + 1.45), 0.40, 17.0, SOFT)
        if w == "towel":
            st.so.pose(G, 0.0, 0.05, nod=0.05 + 0.03 * S(1.7 * t), turn=0.0, tilt=0.06), st.so.look(0, 0, 0.85, 0.45)
            a, b = T("b7+0.30"), T("told-0.10")
            y, z = path(t, (t0 - 0.05, (-0.330, -0.300)), (a, (-0.02, -0.175)), (a + 0.25, (0.0, -0.115)), (b - 0.35, (0.0, -0.110)), (b, (-0.02, -0.170)), (b + 0.65, (-0.40, -0.300)))
            pr = ease(t, a, a + 0.25) * (1 - ease(t, b - 0.35, b))
            P = tr(M4 @ V3((0.004 * S(9 * t) * pr, y + 0.010 * S(9 * t) * pr, z))) @ face
            Q = st.tow.hang(t, 0.012, 0.0)
            Q[..., 1] -= pr * 0.020 * (1 - (Q[..., 0] / 0.15) ** 2)
            st.tow.set(Q, P)
            R3 = P.to_3x3()
            for s, h in ((-1, st.hand["l"]), (1, st.hand["r"])):
                h.place(hold(h, P @ V3((s * 0.098, 0.0, 0.198)), R3 @ V3((-s * 0.46, 0.66, 0.58)), R3 @ V3((-s * 0.62, -0.62, 0.26)), 0.0060))
            hot(st, t, tuple(P @ V3((0, 0.02, 0.05))), tuple(cam), 0.0)
            fill(st, 0, (BX - 0.6, BY - 0.45, BZ_ + 1.90), (BX, BY + 0.6, BZ_ + 1.45), 0.40, 17.0, SOFT), fill(st, 1, tuple(M4 @ V3((0.35, 0.45, 0.15))), tuple(P.translation), 0.4, 0.75, WARM)
        if w == "same":
            a, b = T("did-0.10"), T("this-0.05")
            ln = path(t, (t0 + 0.25, -3.6), (a, 0.95), (a + 0.12, 0.95), (b, -1.20), (b + 0.45, -3.4))
            hc = st.so.hc
            nod = 0.02 * (1 - ease(t, b, b + 0.5))
            st.so.pose(G, 0.0, 0.04, nod=nod), st.so.look(0, 0, 0.9, 0.5, 0.75 * jaw)
            import bpy
            import numpy as np
            bpy.context.view_layer.update()
            F = st.so.head.matrix_world @ tr(hc)
            if ln > -3.55:
                zz = 0.122 * ln
                Q = st.tws.flat()
                x = Q[..., 0]
                zl = zz + 0.055 - (0.10 - Q[..., 2])
                r = np.clip(1 - (x / 0.100) ** 2 - (np.minimum(0.0, zl) / 0.150) ** 2 - (np.maximum(0, zl) / 0.150) ** 2, 0.02, 1)
                far = ease(-ln, 0.85, 1.30)                       # off the chin it hangs in front of his chest
                yy = -0.108 * np.sqrt(r) - 0.020 - 0.02 * (1 - r) ** 2
                far_ = np.maximum(far, np.clip((-zl - 0.115) / 0.045, 0, 1))    # below the chin it stays in front of his collar
                Q[..., 1] = yy * (1 - far_) + far_ * (-0.192 + 0.010 * np.sin(x * 30)) + 0.004 * np.sin(x * 60 + zl * 20)
                Q[..., 2] = zl
                st.tws.set(Q, F)
                R3 = F.to_3x3()
                HA = B.grip(F @ V3((-0.115, -0.150 - 0.064 * far, zz - 0.030)), R3 @ V3((1.0, -0.02, 0.10)), R3 @ V3((0.05, 1, 0)))
                st.so.hands[0].set((0.16, 0.14, 0.14, 0.18), 0.2)
                st.so.pose(G, 0.0, 0.04, nod=nod, hands=(HA, None), hint=(0.9, 0.3, -0.35))
            st.so.blank.set(None if t < a + 0.12 else max(-2.0, ln))
            fill(st, 0, (BX - 0.75, BY - 0.55, BZ_ + 1.95), (BX, BY + 0.6, BZ_ + 1.45), 0.45, 15.0 * dim, SOFT)
    if w == "door":
        ang = PI / 2 * ease(t, T("lock-0.02"), T("lock+0.26"))
        c = V3((HX + 0.385, 2.142, 1.235))
        RY = rot(ang, 3, "Y")
        h = st.hand["r"]
        g = ease(t, t0 - 0.2, t0 + 0.35) 
        h.place(hold(h, c + V3((0.05, -0.20, -0.16)) * (1 - g), RY @ V3((-0.30, 0.90, 0.32)), RY @ V3((-0.94, -0.26, 0.05)), 0.0140))
        fill(st, 0, (HX - 0.7, 0.9, 2.1), (HX + 0.3, 2.2, 1.2), 0.4, 14, MOON), fill(st, 1, (HX + 0.9, 1.3, 1.9), (HX + 0.4, 2.2, 1.2), 0.3, 4, COOL)
    if w == "pocket":                                           # me from outside, for the first time: only as far up as the collar
        st.me.pose(tr((HX, 1.10, 0.0)), lean=0.0, nod=0.0, hands=(None, None), twist=0.02 * S(1.2 * t)), st.me.blank.set(-2.0)
        hot(st, t, (HX + 0.092, 0.915, 1.155), tuple(cam), ease(t, T("some-0.6"), T("some+0.3")))
        fill(st, 0, (HX - 0.55, 0.35, 1.9), (HX + 0.05, 0.95, 1.1), 0.4, 15.0, WARM), fill(st, 1, (HX + 0.7, 0.5, 1.4), (HX + 0.05, 0.95, 1.1), 0.3, 2.5, COOL)
    if w == "warm":
        g = ease(t, t0 - 0.35, t0 + 0.40)
        at = V3((HX + 0.02 + 0.16 * (1 - g), 1.05 - 0.10 * (1 - g), 1.19 - 0.42 * (1 - g)))
        fw = V3((-0.62, 0.78, 0.04))
        h = st.hand["r"]
        h.set((0.26, 0.26, 0.28, 0.32), 0.25)
        h.place(B.grip(at - fw * 0.092 + V3((0, 0, -0.036)), fw, V3((0.0, -0.16, 1.0))))
        st.roll.set(tr(at) @ rot(-0.30, 4, "Z") @ rot(0.03 * S(1.3 * t), 4, "X"))
        hot(st, t, tuple(at), tuple(cam), g * 0.9)
        fill(st, 0, (HX - 0.4, 0.55, 1.95), (HX, 1.05, 1.18), 0.35, 5.5, WARM), fill(st, 1, (HX + 0.4, 1.0, 2.2), (HX + 0.1, 1.9, 0.6), 0.5, 9.0, WARM)
    if w == "fold":
        a = T("c5+0.15")
        u = 0.16 + 0.84 * ease(t, a, T("unf+0.55"))
        P = tr((HX, 1.20, 1.185 - 0.10 * (1 - ease(t, t0 - 0.3, t0 + 0.4)))) @ rot(0.03 * S(1.1 * t), 4, "Z") @ rot(-0.10, 4, "X")
        st.tow.set(st.tow.spread(u, t), P)
        v = ease(u, 0.80, 0.99)
        if v > 0:
            st.mask.root.matrix_world = P @ tr((0, 0.024 * (1 - v) - 0.004, 0)) @ Matrix.Diagonal((max(0.2, u), 1, 1, 1))
            st.mask.look(0, 0, 0.0, 0.3)
        R3 = P.to_3x3()
        for s, h in ((-1, st.hand["l"]), (1, st.hand["r"])):
            h.place(hold(h, P @ V3((s * 0.140 * u, 0.0, 0.200)), R3 @ V3((-s * 0.46, 0.66, 0.58)), R3 @ V3((-s * 0.62, -0.62, 0.26)), 0.0060))
        fill(st, 0, (HX - 0.35, 0.55, 1.95), (HX, 1.2, 1.2), 0.35, 5.0, WARM)
    if w in ("shelf", "final"):
        on = "scan" if t < T("v5-0.30") else "ok"
        st.ph.set(tr((SX + 0.045, SY, SZ + 0.080)) @ rot(-PI / 2, 4, "Z") @ rot(-0.26, 4, "X"), on, 1.0)
        if w == "shelf":
            g = ease(t, t0 - 0.25, t0 + 0.75)
            P = tr((HX + 0.70, 1.0, 0.90 - 0.16 * (1 - g))) @ rot(PI / 2, 4, "Z")
            open_ = 0.0
        else:
            d = ease(t, T("v5_e+1.75"), T("v5_e+2.95"))
            P = tr((HX + 0.54 - 0.03 * d, 1.0, 1.14 - 0.46 * d)) @ rot(PI / 2, 4, "Z") @ rot(0.10 * d, 4, "X")
            open_ = ease(t, T("v5_e+0.62"), T("v5_e+0.80"))
            R3 = P.to_3x3()
            wr = []
            for i, s in enumerate((1, -1)):                     # his side -1 is on the towel's right as the phone sees it from behind
                h = st.me.hands[i]
                wr.append(hold(h, P @ V3((-s * 0.143, 0.0, 0.196)), R3 @ V3((s * 0.34, -0.72, 0.52)), R3 @ V3((s * 0.60, 0.70, 0.30)), 0.0060, st.me.k))
            st.me.pose(tr((HX + 0.06, 1.0, 0.0)) @ rot(PI / 2, 4, "Z"), lean=0.0, nod=0.06 * ease(t, T("v5_e+2.7"), T("v5_e+3.3")), tilt=0.10 * ease(t, T("v5_e+2.7"), T("v5_e+3.4")), hands=tuple(wr))
            st.me.look(0, 0, 0.0, 0.0), st.me.blank.set(-2.0)
        st.tow.set(st.tow.hang(t, face=0.45 if w == "shelf" else 1.0), P)
        if w == "final":                                        # from behind there is only cloth to see
            st.mask.root.matrix_world = P @ tr((0, -0.004, 0))
        st.mask.look(0, 0, open_, 0.3)
        if w == "shelf":
            fill(st, 0, (HX - 0.2, 0.4, 2.1), (HX + 0.7, 1.0, 0.95), 0.5, 9, WARM)
        else:
            fill(st, 0, (SX, 1.0, 1.03), (HX + 0.5, 1, 1.15), 0.15, 0.9, GREEN), fill(st, 1, (HX + 0.9, 0.2, 2.0), (HX + 0.3, 1, 1.3), 0.4, 9 + 5 * ease(t, T("v5_e+1.9"), T("v5_e+2.9")), WARM)


FOCUS = dict(hook=(HX, 1.05, 1.32), old=(-1.4, 12.0, 1.6), far=(LX, LY, LZ + 1.2), ask=(LX + 0.1, LY, LZ + 1.3), wipe=(LX + 0.05, LY - 0.16, LZ + 1.42), blank=(LX + 0.03, LY - 0.10, LZ + 1.45), run=(0.0, 38.0, 4.0), top=(BX, BY, BZ_ + 1.3), cart=(BX, BY + 0.4, BZ_ + 1.4),
             man=(BX, BY + 0.50, BZ_ + 1.42), towel=(BX, BY + 0.50, BZ_ + 1.42), same=(BX, BY + 0.53, BZ_ + 1.42), door=(HX + 0.37, 2.15, 1.22), pocket=(HX + 0.09, 0.92, 1.21), no1=(HX, 1.05, 1.32), no2=(HX - 0.05, 1.05, 1.32), warm=(HX, 1.05, 1.20), fold=(HX, 1.19, 1.20), shelf=(SX, SY, SZ + 0.09), final=(HX + 0.555, 1.0, 1.12))


def focus(st, f):
    from mathutils import Vector as V3
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    z = lambda p: max(0.10, -(f["cam"].inverted() @ V3(p)).z)    # noqa: E731
    if w == "still":
        u = ease(t, T("walk-0.10"), T("walk+0.45"))
        return 0.30 * (12.0 / 0.30) ** u
    if w == "final":
        u = ease(t, T("v5_e+2.2"), T("v5_e+2.9"))
        return z(FOCUS[w]) * (1 - u) + z((HX + 0.18, 1.0, 1.50)) * u
    return z(FOCUS[w])


def movers(st):
    import kii as A
    mesh = lambda *r: [o for q in r for o in A.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(handl=mesh(st.hand["l"].root), handr=mesh(st.hand["r"].root), lady=st.lady.parts() + st.lady.long_, soba=st.so.parts(), me=st.me.parts(), phone=mesh(st.ph.root), roll=mesh(st.roll.root), mask=st.mask.parts(), towel=[st.tow.o], cloth=[st.tws.o]), (
        "moon", "cam", "k_crop", "k_brow", "k_hot", "k_steam")


def running():
    """Uphill as fast as I can: the camera bounces with every step."""
    keys = []
    for k in range(15):
        s = 0.18 * k
        y = 12.5 + 3.9 * s
        b = 0.050 if k % 2 else -0.035
        x = 0.10 + 0.05 * math.sin(k * math.pi / 2)
        keys.append((f"b5{-0.35 + s:+.2f}", *look((x, y, up(y) + 1.52 + b), (x * 0.3 + 0.10, y + 14, up(y + 14) + 1.40 + 1.6 * b), 21, *(("cut",) if k == 0 else ()))))
    return keys


CAMERA = [
    ("0.0", *look((HX - 0.025, 0.775, 1.405), (HX + 0.004, 1.07, 1.290), 34)), ("a2-0.20", *look((HX - 0.018, 0.815, 1.392), (HX + 0.004, 1.07, 1.296), 35)),
    ("a2-0.20", *look((0.38, -2.2, 1.56 + up(-2.2)), (-0.30, 20, 1.75 + up(20)), 23, "cut")), ("a3-0.30", *look((0.36, 1.8, 1.56 + up(1.8)), (-0.34, 23, 1.85 + up(23)), 23)),
    ("a3-0.30", *look((1.05, 27.6, up(27.6) + 3.3), (-1.55, 9, up(9) + 0.55), 23, "cut")), ("b1-0.35", *look((0.80, 25.4, up(25.4) + 3.0), (-1.65, 8.6, up(8.6) + 0.6), 25)),
    ("b1-0.35", *look((-0.55, LY - 5.9, up(LY - 5.9) + 1.55), (LX + 0.42, LY, LZ + 1.05), 29, "cut")), ("b2-0.30", *look((-0.75, LY - 4.3, up(LY - 4.3) + 1.55), (LX + 0.32, LY, LZ + 1.05), 30)),
    ("b2-0.30", *look((-1.02, LY - 1.95, LZ + 1.50), (LX + 0.06, LY, LZ + 1.22), 32, "cut")), ("turned-0.30", *look((-1.14, LY - 1.75, LZ + 1.50), (LX + 0.04, LY, LZ + 1.25), 33)),
    ("turned-0.30", *look((-1.74, LY - 1.42, LZ + 1.50), (LX, LY, LZ + 1.39), 46, "cut")), ("b4-0.15", *look((-1.82, LY - 1.24, LZ + 1.49), (LX, LY, LZ + 1.40), 49)),
    ("b4-0.15", *look((-1.96, LY - 0.98, LZ + 1.47), (LX, LY, LZ + 1.40), 45, "cut")), ("b5-0.35", *look((-1.99, LY - 0.76, LZ + 1.46), (LX, LY, LZ + 1.42), 47)),
    *running(),
    ("light-0.30", *look((0.02, 26.6, up(26.6) + 1.50), (0.40, 41, up(41) + 1.45), 25, "cut")), ("b6-0.35", *look((0.12, 31.4, up(31.4) + 1.52), (0.46, 41, up(41) + 1.40), 26)),
    ("b6-0.35", *look((0.22, BY - 3.1, up(BY - 3.1) + 1.62), (BX - 0.02, BY, BZ_ + 1.33), 25, "cut")), ("took-0.30", *look((0.32, BY - 2.2, up(BY - 2.2) + 1.58), (BX, BY, BZ_ + 1.36), 25)),
    ("took-0.30", *look((BX - 0.02, BY - 0.62, BZ_ + 1.46), (BX, BY + 0.6, BZ_ + 1.37), 33, "cut")), ("b7-0.35", *look((BX - 0.02, BY - 0.54, BZ_ + 1.46), (BX, BY + 0.6, BZ_ + 1.36), 33)),
    ("b7-0.35", *look((BX - 0.02, BY - 0.62, BZ_ + 1.46), (BX, BY + 0.6, BZ_ + 1.38), 32, "cut")), ("v2-0.30", *look((BX - 0.01, BY - 0.52, BZ_ + 1.45), (BX, BY + 0.6, BZ_ + 1.39), 33)),
    ("v2-0.30", *look((BX + 0.08, BY - 0.50, BZ_ + 1.45), (BX, BY + 0.6, BZ_ + 1.385), 38, "cut")), ("just-0.25", *look((BX + 0.06, BY - 0.26, BZ_ + 1.44), (BX, BY + 0.6, BZ_ + 1.395), 40)),
    ("just-0.25", *look((HX + 0.10, 1.22, 1.44), (HX + 0.35, 2.2, 1.18), 33, "cut")), ("c2-0.30", *look((HX + 0.12, 1.32, 1.42), (HX + 0.35, 2.2, 1.19), 34)),
    ("c2-0.30", *look((HX - 0.045, 0.755, 1.415), (HX + 0.004, 1.07, 1.290), 33, "cut")), ("c3-0.30", *look((HX - 0.030, 0.800, 1.398), (HX + 0.004, 1.07, 1.294), 35)),
    ("c3-0.30", *look((HX - 0.010, 0.770, 1.420), (HX - 0.045, 1.07, 1.288), 32, "cut")), ("c4-0.35", *look((HX - 0.020, 0.800, 1.405), (HX - 0.045, 1.07, 1.292), 34)),
    ("c4-0.35", *look((HX + 0.03, 0.20, 1.17), (HX + 0.050, 1.10, 1.075), 54, "cut")), ("his-0.30", *look((HX + 0.05, 0.34, 1.18), (HX + 0.065, 1.10, 1.085), 54)),
    ("his-0.30", *look((HX - 0.02, 0.720, 1.50), (HX + 0.02, 1.07, 1.13), 31, "cut")), ("c5-0.35", *look((HX - 0.01, 0.755, 1.47), (HX + 0.02, 1.07, 1.14), 33)),
    ("c5-0.35", *look((HX - 0.02, 0.660, 1.36), (HX, 1.20, 1.165), 29, "cut")), ("c6-0.35", *look((HX - 0.01, 0.710, 1.34), (HX, 1.20, 1.168), 30)),
    ("c6-0.35", *look((HX + 0.20, 0.90, 1.37), (SX + 0.02, SY, 0.965), 38, "cut")), ("v5_e+0.12", *look((HX + 0.24, 0.92, 1.35), (SX + 0.02, SY, 0.970), 41)),
    ("v5_e+0.12", *look((SX + 0.02, 1.0, SZ + 0.150), (HX + 0.30, 1.0, 1.255), 30, "cut")), ("end", *look((SX - 0.03, 1.0, SZ + 0.165), (HX + 0.30, 1.0, 1.285), 30)),
]

ONE, AIR = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
EP = dict(
    slug="mujina", look="yatai", choices=[], build=build, animate=animate, focus=focus, movers=movers, black=[("v2_e+1.05", "just-0.25")], black_from=None, live=True, camera=CAMERA,
    pairs=[("handr", "phone"), ("soba", "roll"), ("me", "towel")],
    mix=[
        ("phone_deny", 0.0, 0.7, 0.5, ONE), ("phone_deny", "face+0.12", "face+0.9", 0.5, ONE),
        ("lamp_buzz", 0, "a2-0.20", 0.07, dict(fade=0.05, fadein=0.03, lp=1200)),
        ("suburb_night", "a2-0.20", "b1-0.35", 0.26, AIR), ("walkway_steps", "a2-0.10", "a3-0.40", 0.24, dict(fade=0.1, fadein=0.05, lp=2600)),
        ("phone_open", "know2-0.06", "know2+0.9", 0.42, ONE),
        ("curtain_wind", "a3-0.30", "b1-0.35", 0.20, AIR),
        ("night_bamboo", "b1-0.35", "b5-0.35", 0.22, AIR), ("sob_moat", "b1-0.20", "okay+0.1", 0.40, dict(loop=False, fade=0.4, fadein=0.05)),
        ("cloth_tilt", "turned-0.10", "turned+1.2", 0.26, ONE), ("face_wipe", "eyes+0.02", "eyes+0.85", 0.46, ONE), ("face_wipe", "nose-0.10", "nose+0.7", 0.46, dict(ONE, rate=0.94)), ("face_wipe", "mouth-0.10", "mouth+0.7", 0.48, dict(ONE, rate=0.88)),
        ("hall_run", "b5-0.35", "light-0.20", 0.50, dict(loop=False, fade=0.15, fadein=0.01)), ("breath_in", "b5-0.10", "light-0.30", 0.28, ONE),
        ("suburb_night", "light-0.30", "b7-0.35", 0.16, dict(fade=0.05, fadein=0.03, start=2.0)), ("pot_simmer", "b6-0.35", "b7-0.35", 0.26, AIR),
        ("mask_cloth", "b7+0.10", "told-0.30", 0.42, ONE), ("cloth_tilt", "told-0.20", "told+0.9", 0.26, ONE), ("pot_simmer", "told-0.10", "v2_e+0.55", 0.24, dict(fade=0.05, fadein=0.2, start=1.0)),
        ("face_wipe", "did+0.05", "this+0.2", 0.55, dict(ONE, rate=0.78)), ("lanterns_out", "v2_e+0.52", "just-0.30", 0.5, ONE),
        ("iron_bolt", "lock-0.06", "lock+1.4", 0.55, ONE), ("ward_quiet", "just-0.25", "end", 0.14, AIR),
        ("phone_deny", "v3-0.12", "v3+0.6", 0.5, ONE), ("sponge_rub", "clean-0.15", "clean+0.95", 0.24, ONE), ("lamp_on", "lit-0.08", "lit+0.6", 0.55, ONE), ("phone_deny", "v4-0.12", "v4+0.6", 0.5, ONE),
        ("wool_coat", "some-0.20", "some+1.3", 0.30, ONE), ("mask_cloth", "c5+0.10", "unf+0.9", 0.34, ONE), ("phone_open", "v5-0.32", "v5+0.7", 0.48, ONE), ("cloth_tilt", "v5_e+1.65", "v5_e+3.2", 0.30, ONE),
    ],
    sound=dict(drone=[("0", 0.42), ("a2", 0.20), ("a3", 0.34), ("b1", 0.40), ("turned", 0.50), ("nose", 0.62), ("b4", 0.72), ("b5", 0.62), ("b6", 0.22), ("v2", 0.40), ("this", 0.75), ("just", 0.30), ("c3", 0.45), ("c4", 0.36), ("c5", 0.56), ("v5", 0.40), ("v5_e", 0.70), ("end", 0.55)],
               booms=[("eyes+0.30", 0.40), ("mouth+0.2", 0.42), ("this", 0.55), ("v3", 0.24), ("unf+0.3", 0.36), ("v5_e+0.62", 0.50), ("v5_e+2.4", 0.55)], heart=[("b4", "b6"), ("c4", "v5")], sting=[]),
    say=[
        dict(id="a1", text="My phone doesn't know my face anymore.", pre=0.55, post=0.75, marks={"know": "know", "face": "anymore"}),
        dict(id="a2", text="Last night, it still did. I was walking home, up an old hill in Tokyo.", post=0.6, marks={"know2": "still", "walk": "I"}),
        dict(id="a3", text="People used to go miles out of their way, just to stay off it after dark.", post=0.75),
        dict(id="b1", text="And there was a woman by the water, crying into her sleeve.", post=0.7),
        dict(id="b2", text="I asked her if she was okay. So she turned around. ... And she wiped her eyes.", post=0.85, marks={"okay": "okay", "turned": "turned", "wiped": "wiped", "eyes": "eyes"}),
        dict(id="b3", text="And her nose. ... And her mouth.", post=0.85, marks={"nose": "nose", "mouth": "mouth"}),
        dict(id="b4", text="And then there was nothing left to wipe.", post=0.95, marks={"left": "left"}),
        dict(id="b5", text="I ran. All the way up the hill. And at the top, there was a light.", post=0.7, marks={"light": "And"}),
        dict(id="b6", text="An old man, with a noodle cart. He took one look at me.", post=0.45, marks={"took": "He"}),
        dict(id="v1", text="You're white as a sheet. ... Here. Wipe your face.", post=0.7, voice="soba", marks={"here": "Here"}),
        dict(id="b7", text="So I did. ... And I told him what I saw.", post=0.7, marks={"told": "And"}),
        dict(id="v2", text="Oh? ... Did she look like this?", post=1.6, voice="soba", marks={"did": "Did", "this": "this"}),
        dict(id="c1", text="I don't remember getting home. I just remember locking the door.", post=0.7, marks={"just": "I@2", "lock": "locking"}),
        dict(id="c2", text="And picking up my phone.", post=0.45),
        dict(id="v3", text="Face not recognized.", post=0.65, voice="phonev"),
        dict(id="c3", text="I cleaned the screen. I turned on the light.", post=0.95, marks={"clean": "cleaned", "lit": "light"}),
        dict(id="v4", text="Face not recognized.", post=0.8, voice="phonev"),
        dict(id="c4", text="And then I felt something warm in my pocket. ... His towel.", post=0.8, marks={"some": "something", "his": "His"}),
        dict(id="c5", text="So I unfolded it.", post=1.75, marks={"unf": "unfolded"}),
        dict(id="c6", text="And I held it up to my phone.", post=1.15),
        dict(id="v5", text="Welcome back.", post=4.3, voice="phonev"),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
