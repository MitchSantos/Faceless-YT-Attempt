"""Nightmare Minutes EP37, decision: Never Pick Up a Red Envelope From the Street (ghost marriage, Taiwan). No gore, nobody is hurt.
Folklore (docs/horror/SLATE.md, story 37): a red envelope with money, hair and a photograph is left on the street for a daughter who died before
she could marry, and whoever picks it up is asked to be her groom; the bride is made of bamboo and paper; what you burn reaches the dead; a red
thread ties two people who will marry. The knock, the broom and the thread around the ankle are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

MX, HX, DY = 40.0, 80.0, 5.0                                    # as in qilou.py
DXC = HX - 0.30
EX, EY = -0.05, 1.95                                            # where it lies
GX, GY = DXC + 0.10, 4.22                                       # and where it comes to rest in your home
BOWL = (HX + 0.70, 3.35, 0.46)
DRUM = (-1.02, 5.45)
SEAT = (1.42, 5.25, 0.852)                                      # your scooter


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


SHOTS = (("0", "a2-0.25", "hook"), ("a2-0.25", "this-0.25", "wide"), ("this-0.25", "a3-0.30", "cash"), ("a3-0.30", "a4-0.30", "old"), ("a4-0.30", "c1-0.35", "burnt"), ("c1-0.35", "w1-0.10", "ask1"),
         ("w1-0.10", "money+0.05", "pick"), ("money+0.05", "v1-0.30", "in"), ("v1-0.30", "got1-0.04", "thank"), ("got1-0.04", "rw1", "she1"),
         ("rw1", "good-0.30", "ask1"), ("good-0.30", "b2-0.30", "dowry"), ("b2-0.30", "b3-0.30", "both"), ("b3-0.30", "b4-0.35", "photo"), ("b4-0.35", "seat-0.45", "walk"), ("seat-0.45", "b6-0.30", "seat"), ("b6-0.30", "b5-0.30", "mail"),
         ("b5-0.30", "v2-0.30", "door"), ("v2-0.30", "c2-0.35", "gap"), ("c2-0.35", "w2-0.10", "ask2"),
         ("w2-0.10", "then_-0.30", "bowl"), ("then_-0.30", "sent-0.45", "send"), ("sent-0.45", "v3-0.25", "tilt"), ("v3-0.25", "got2-0.04", "dark"), ("got2-0.04", "rw2", "she2"),
         ("rw2", "push-0.30", "ask2"), ("push-0.30", "foot-0.05", "broom"), ("foot-0.05", "d2-0.35", "leave"), ("d2-0.35", "one-0.40", "day"), ("one-0.40", "d3-0.30", "line"), ("d3-0.30", "d4-0.45", "ankle"), ("d4-0.45", "end+9", "pull"))
STREET = ("hook", "wide", "cash", "old", "burnt", "ask1", "pick", "in", "thank", "she1", "dowry", "both", "photo", "walk", "seat", "send")
HOME = ("door", "gap", "ask2", "bowl", "tilt", "dark", "she2", "broom", "leave", "day", "line", "ankle", "pull")
DAY = ("day", "line", "ankle", "pull")
MINT, WARM, TEAL, SUN = (0.80, 1.0, 0.88), (1.0, 0.76, 0.50), (0.40, 0.92, 0.84), (0.92, 0.96, 1.0)


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import nstage
    import qilou as A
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
    st.street, st.drum = A.Arcade(m, random.Random(4)), A.Drum(m, sc)
    st.mail, st.room, st.broom = A.Mail(m), A.Room(m, random.Random(3)), A.Broom(m)
    st.env, st.thread, st.frame, st.feet = A.Envelope(m), A.Thread(m), A.Frame(m), A.Feet(m)
    st.bride = A.Bride(m)
    st.father, st.mother, st.keeper = A.people(m)
    st.bowlfire = A.Fire(m, 5, sc, 12)
    st.jp = A.V.grid("q_jpin", 10, 14, lambda u, v: ((u - 0.5) * 0.13, (v - 0.5) * 0.19, 0.006 * (2 * u - 1) ** 2), m["jossp"])
    st.hand = {k: A.E.myhand("me" + k, m, m["me"], m["men"], m["raincoat"], s, size=0.98) for k, s in (("l", -1), ("r", 1))}
    st.area = [A.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 16
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def hold(h, at, F, n, gap, k=1.0, rest=(0.62, 0.74, 0.84)):
    """Finger and thumb of a hand (scaled by k) on something thin. Returns the matrix of its wrist."""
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
    import qilou as A
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    cam = f["cam"].translation
    st.sky((0.030, 0.052, 0.058), (0.010, 0.020, 0.027), 1.0), BI.mist((0.0, 0.0, 0.0))
    st.sun.data.energy = 0.0
    st.sc.view_settings.exposure = 0.55 if w in STREET else 0.85 if w in DAY else 0.60
    st.cam_o.data.dof.aperture_fstop = 5.6
    for a in st.area:
        a.data.energy = 0.0
    # ---- places
    st.street.set(w in STREET, t, 1.0, 1.0), st.mail.set(w == "mail")
    st.drum.set(w in STREET, t, cam)
    feet = 0.0 if w in ("door", "gap", "ask2", "bowl") else None
    if w == "ask2" and t > T("rw2"):
        feet = 0.0
    if w == "broom":
        feet = 0.0
    if w == "leave":
        feet = -0.02 - 0.75 * max(0.0, (t - T("foot+0.35")) / 1.5) ** 1.4
        feet = feet if feet > -0.62 else None
    if w == "pull":
        feet = 0.0 if t > T("some-0.30") else None
    st.room.set(w in HOME, feet, 1.0 if w in DAY else 0.0)
    # ---- everybody is away unless the shot wants them
    st.father.hide(), st.mother.hide(), st.keeper.hide(), st.bride.set(), st.frame.set(), st.env.set(), st.thread.set(), st.feet.set(), st.broom.set()
    st.bowlfire.set([], t, cam)
    A.show([st.jp], False)
    for h in st.hand.values():
        h.place()
    if w in HOME and w not in ("broom",):
        st.broom.set(tr((HX + 0.52, DY - 0.255, 0.0)) @ rot(-0.185, 4, "X"))
    if w in STREET and w not in ("thank", "both", "photo", "she1"):          # far away, at the end
        br = 0.004 * S(1.3 * t)
        st.father.pose(tr((-0.40, 12.4, 0)), lean=0.02 + br, hands=(None, None))
        st.mother.pose(tr((0.16, 12.35, 0)), nod=0.02, hands=(None, None))
        st.father.look(0, 0, 0.92, 0.0), st.mother.look(0, 0, 0.92, 0.25)
    if w in STREET:                                                          # he feeds the fire
        ph = (t * 0.42) % 1.0
        u = ease(ph, 0.10, 0.38) * (1 - ease(ph, 0.55, 0.88))
        a, b = V3((-1.26, 5.86, 0.50)), V3((-1.09, 5.70, 0.76))
        p = a.lerp(b, u)
        st.keeper.hands[0].set((0.45, 0.52, 0.60, 0.68), 0.5)
        st.keeper.pose(tr((-1.10, 6.28, 0)) @ rot(-0.04, 4, "Z"), drop=0.40, lean=0.16 + 0.06 * u, feet=((-0.16, -0.36, 0, 0), (0.16, -0.36, 0, 0)), nod=0.30, turn=0.08 * S(0.4 * t), knees=(0.09, 0.09),
                       hands=(B.grip(p, V3((0.10, -0.85, -0.35)), V3((0.55, -0.1, -0.8))), None), hint=(0.8, 0.4, -0.5))
        st.keeper.look(0, -12, 0.80, 0.0)
        A.show([st.jp], ph < 0.52)
        fall = max(0.0, ph - 0.40) / 0.12
        st.jp.matrix_world = tr(p + V3((0.035, -0.115, -0.045)) + V3((0.02, -0.04, -0.22)) * fall ** 2) @ rot(0.4 + 0.8 * fall, 4, "Z") @ rot(0.35 + fall, 4, "X")
    # ---- the envelope and its thread
    lie = tr((EX, EY, 0.0086)) @ rot(-0.42, 4, "Z")
    tug = lambda q: 0.012 * math.exp(-((t - q) / 0.12) ** 2)    # noqa: E731
    if w in ("hook", "wide", "cash", "old", "burnt", "ask1", "dowry", "send", "pick"):
        st.env.set(lie)
        e = lie @ st.env.mouth
        d = tug(T("a1+1.0")) + tug(T("this+0.9")) if w in ("hook", "cash") else 0.0
        st.thread.set([e + V3((-0.002, -0.004, 0.001)), e + V3((0.030, 0.026, -0.002)), e + V3((0.075 - d, 0.020, -0.0085)), e + V3((0.120 - d, -0.045 + 2 * d, -0.0092)), e + V3((0.085, -0.115 + d, -0.0092)), e + V3((0.030, -0.150, -0.0092)), e + V3((0.065, -0.225, -0.0092)), e + V3((0.190, -0.300, -0.0092)), e + V3((0.36, -0.315, -0.0092))])
    # ---- shot by shot
    if w in ("hook", "cash", "dowry"):
        fill(st, 0, (0.65, 2.6, 0.95), (EX, EY, 0), 0.5, 7.5, MINT), fill(st, 1, (-0.70, 1.5, 0.80), (EX, EY, 0), 0.4, 4.0, WARM)
    if w == "wide":
        fill(st, 0, (0.9, 0.6, 2.4), (EX, EY, 0), 0.8, 14, MINT)
    if w == "old":
        fill(st, 0, (0.8, 11.0, 2.5), (-0.1, 12.4, 1.2), 0.6, 9, MINT)
    if w in ("burnt", "send"):
        fill(st, 0, (0.6, 4.3, 2.2), (-1.0, 5.9, 0.8), 0.6, 11, TEAL)
    if w == "ask1":
        fill(st, 0, (0.8, 1.2, 2.2), (EX, EY, 0), 0.6, 13, MINT), fill(st, 1, (0.8, 11.0, 2.5), (-0.1, 12.4, 1.2), 0.6, 7, MINT)
    if w == "pick":
        u = ease(t, t0 + 0.05, t1 - 0.42)
        up = ease(t, t1 - 0.40, t1 + 0.15)
        lift = tr((0.05 * up, -0.05 * up, 0.16 * up)) @ tr((EX, EY, 0)) @ rot(0.35 * up, 4, "X") @ tr((-EX, -EY, 0))
        st.env.set(lift @ lie)
        tip = lift @ lie @ V3((0.030, -0.045, 0.012)) + V3((0.16, -0.20, 0.17)) * (1 - u)
        F, n = V3((-0.42, 0.66, -0.62)).normalized(), V3((-0.30, -0.35, -0.90))
        st.hand["r"].set((0.34 - 0.10 * u, 0.42, 0.50, 0.58), 0.35 + 0.30 * up), st.hand["r"].place(B.grip(tip - F * 0.150 - V3(n).normalized() * 0.030, F, n))
        fill(st, 0, (0.65, 2.6, 0.95), (EX, EY, 0), 0.5, 7.5, MINT), fill(st, 1, (-0.70, 1.5, 0.80), (EX, EY, 0), 0.4, 4.0, WARM)
    if w == "in":                                                            # everything that was in it, on the floor in front of you
        M = tr((-0.115, 1.735, 0.0086)) @ rot(-0.62, 4, "Z")
        I = M.inverted()
        hair = I @ tr((0.055, 1.775, 0.0050)) @ rot(-0.95, 4, "Z")
        ph = I @ tr((0.075, 1.625, 0.0022)) @ rot(-0.13, 4, "Z")
        st.env.set(M, 1.0, 0.62, hair, ph)
        a = V3((0.055, 1.775, 0.006)) + rot(-0.95, 3, "Z") @ V3((0.004, 0.038, 0.001))
        st.thread.set([a, a + V3((0.030, 0.012, -0.0015)), a + V3((0.075, -0.010, -0.0048)), a + V3((0.085, -0.075, -0.0048)), a + V3((0.050, -0.130, -0.0048)), a + V3((0.075, -0.190, -0.0048)), a + V3((0.16, -0.24, -0.0048))])
        fill(st, 0, (0.60, 2.2, 0.95), (0, 1.70, 0), 0.5, 7.0, MINT), fill(st, 1, (-0.60, 1.25, 0.80), (0, 1.70, 0), 0.4, 4.5, WARM)
    if w in ("thank", "both", "photo"):
        mo, fa = tr((0.13, 3.45, 0)) @ rot(-0.04, 4, "Z"), tr((-0.40, 3.68, 0)) @ rot(0.16, 4, "Z")
        g = 1.0 if w != "thank" else ease(t, T("v1+0.2"), T("v1+0.9"))
        bl = 1 - 0.95 * math.exp(-((t - T({"thank": "v1+0.55", "both": "b2+1.6", "photo": "b3+1.0"}[w])) / 0.07) ** 2)
        br = 0.004 * S(1.5 * t)
        F_ = mo @ tr((0.0, -0.262, 1.000 + br)) @ rot(-0.38, 4, "X")
        st.frame.set(F_)
        R = F_.to_3x3()
        ha = [B.grip(F_ @ V3((s * 0.108, 0.030, -0.115)), R @ V3((-s * 0.42, -0.06, 0.90)), R @ V3((-s * 0.80, -0.55, 0.05))) for s in (-1, 1)]
        for h in st.mother.hands:
            h.set((0.36, 0.38, 0.42, 0.46), 0.20)
        st.mother.pose(mo, nod=0.10 + (0.16 if w == "photo" else 0.05 * (1 - g)), turn=0.02 * S(0.8 * t), tilt=0.05 * g, hands=ha, hint=(0.75, 0.40, -0.60))
        st.mother.look(0, -8 if w == "photo" else 0, 0.90 * bl, 0.45 + 0.35 * g)
        st.father.pose(fa, lean=0.03 + br, nod=0.10, turn=-0.05, hands=(None, None)), st.father.look(3, 0, 0.90 * bl, 0.10)
        fill(st, 0, (0.75, 2.35, 1.85), (0.05, 3.45, 1.35), 0.6, 13 if w != "photo" else 8, WARM), fill(st, 1, (-1.0, 2.7, 2.0), (-0.2, 3.5, 1.35), 0.5, 9, TEAL)
    if w == "she1":
        u = t - t0
        st.bride.set(tr((-0.03, -0.92 + 0.10 * ease(u, 0.0, 0.5), 0.0)) @ rot(PI, 4, "Z"), turn=0.03, nod=0.10 - 0.10 * ease(u, 0.0, 0.35), tilt=0.10 * ease(u, 0.12, 0.40), arms=((1.12, 0.16), (1.22, 0.18)), sway=0.015 * S(6 * u), t=t)
        fill(st, 0, (0.55, 0.10, 1.75), (0, -0.9, 1.4), 0.4, 10, WARM), fill(st, 1, (-0.9, -0.3, 1.5), (0, -0.9, 1.35), 0.4, 9, TEAL)
    if w == "walk":
        fill(st, 0, (0.2, 3.6, 2.4), (1.5, 5.6, 0.7), 0.8, 18, MINT)
    if w == "seat":
        M = tr((SEAT[0], SEAT[1], 0.8708)) @ rot(1.02, 4, "Z") @ rot(0.185, 4, "X") @ rot(0.080, 4, "Y")
        st.env.set(M)
        e = M @ st.env.mouth
        st.thread.set([e, e + V3((-0.020, 0.030, 0.002)), e + V3((-0.030, 0.085, -0.010)), e + V3((-0.030, 0.145, -0.070)), e + V3((-0.026 + 0.004 * S(2 * t), 0.150, -0.22)), e + V3((-0.030 + 0.008 * S(2 * t), 0.150, -0.36))])
        fill(st, 0, (0.55, 4.6, 1.75), SEAT, 0.5, 9, MINT), fill(st, 1, (0.9, 6.2, 1.5), SEAT, 0.4, 5, WARM)
    if w == "mail":
        M = tr(A.Mail.SLOT + V3((0, -0.048, -0.020))) @ rot(PI, 4, "Z") @ rot(-0.42, 4, "X") @ rot(PI, 4, "Z")
        st.env.set(M, cash=0.06)
        e = M @ V3((-0.030, -0.080, 0.004))
        st.thread.set([e, e + V3((-0.004, -0.010, -0.010)), e + V3((-0.006 + 0.003 * S(2 * t), -0.006, -0.09)), e + V3((-0.004 + 0.006 * S(2 * t), 0.0, -0.20))])
        fill(st, 0, (MX - 0.6, 0.0, 1.9), (MX + 0.1, 0.9, 1.45), 0.5, 6, WARM)
    if w in ("door", "gap", "ask2", "bowl", "tilt", "dark", "broom", "leave"):
        fill(st, 0, (HX - 1.35, 2.95, 1.7), (HX - 0.1, 4.7, 0.5), 0.8, 34, TEAL), fill(st, 1, (HX + 1.1, 1.2, 2.3), (HX, 4.4, 0.5), 0.7, 24, WARM)
    rest = tr((GX, GY, 0.0086)) @ rot(0.38, 4, "Z")
    trail = lambda M: [M @ st.env.mouth, M @ st.env.mouth + V3((0.010, 0.05, -0.006)), (M @ st.env.mouth).lerp(V3((DXC + 0.02, 4.95, 0.0015)), 0.45) * 1.0 + V3((0.050, 0, -0.0010)), V3((DXC + 0.02, 4.93, 0.0015)), V3((DXC, 5.25, 0.0015))]    # noqa: E731
    if w == "gap":
        u = ease(t, T("some2+0.55"), T("some2+1.35"))
        u = 1 - (1 - u) ** 1.6
        M = tr((GX - 0.07 * (1 - u), 5.20 + (GY - 5.20) * u, 0.0086)) @ rot(0.38 * u, 4, "Z")
        if u > 0:
            st.env.set(M, cash=0.05), st.thread.set(trail(M))
    if w == "ask2":
        st.env.set(rest), st.thread.set(trail(rest))
    if w in ("bowl", "tilt", "dark", "she2"):
        b = V3((BOWL[0] - 0.02, BOWL[1], BOWL[2] - 0.006))
        k = ease(t, T("w2"), T("then_-0.4"))
        k = 1.0 if w != "bowl" else k
        M = tr(b + V3((-0.004, 0.006, 0.050 - 0.012 * k))) @ rot(0.6, 4, "Z") @ rot(0.62 - 0.15 * k, 4, "X")
        st.env.set(M)
        st.env.body[0].data.materials[0] = st.env.body[1].data.materials[0] = st.m["redd" if w in ("tilt", "dark", "she2") else "red"]
        e = M @ st.env.mouth
        st.thread.set([e, e + V3((-0.03, 0.03, 0.012)), V3((BOWL[0] - 0.150, BOWL[1] + 0.03, BOWL[2] + 0.062)), V3((BOWL[0] - 0.215, BOWL[1] + 0.05, BOWL[2] - 0.08)), V3((BOWL[0] - 0.225, BOWL[1] + 0.06, 0.12)), V3((BOWL[0] - 0.28, BOWL[1] + 0.14, 0.0015)), V3((BOWL[0] - 0.55, 4.2, 0.0015)), V3((DXC + 0.02, 4.93, 0.0015)), V3((DXC, 5.25, 0.0015))])
        st.bowlfire.set([(b.x + 0.060 * C(a), b.y + 0.050 * S(a) + 0.02, b.z + 0.026, (0.40 + 0.10 * S(3 * a)) * (0.25 + 0.75 * k), 1.0) for a in (0.4, 2.0, 3.0)] + [(b.x + 0.01, b.y + 0.03, b.z + 0.030, 0.66 * (0.25 + 0.75 * k), 1.0)], t, cam, 7.0 * (0.3 + 0.7 * k), 0.30 * (0.3 + 0.7 * k))
    else:
        st.env.body[0].data.materials[0] = st.env.body[1].data.materials[0] = st.m["red"]
    if w == "she2":
        u = t - t0
        st.bride.set(tr((HX - 0.42, 3.98 - 0.08 * ease(u, 0.0, 0.5), 0.0)) @ rot(0.36, 4, "Z"), turn=0.05, nod=0.08 - 0.08 * ease(u, 0, 0.3), tilt=-0.12 * ease(u, 0.10, 0.40), arms=((1.20, 0.18), (1.10, 0.16)), sway=0.015 * S(6 * u), t=t)
        fill(st, 0, (HX + 0.55, 3.15, 0.95), (HX - 0.4, 3.95, 1.4), 0.25, 9 * (0.85 + 0.15 * S(17 * t) * S(5.3 * t)), (1.0, 0.55, 0.22)), fill(st, 1, (HX - 1.35, 3.2, 1.6), (HX - 0.4, 3.95, 1.4), 0.5, 9, TEAL)
    if w == "broom":
        a, b = T("push+0.0"), T("push+0.50")
        c, d = T("push+0.85"), T("push+1.30")
        u, v = ease(t, a, b), ease(t, c, d)
        y = GY + 0.42 * u + 0.66 * v
        M = tr((GX - 0.09 * u, y, 0.0086)) @ rot(0.38 - 0.30 * u - 0.08 * v, 4, "Z")
        by = GY - 0.125 + 0.42 * ease(t, a - 0.25, b) if t < b + 0.05 else GY - 0.125 + 0.42 - 0.16 * ease(t, b + 0.05, c - 0.05) * (1 - ease(t, c - 0.05, c + 0.15)) + 0.36 * v
        by = min(by, y - 0.125)
        lift = 0.030 * ease(t, b + 0.05, b + 0.25) * (1 - ease(t, c - 0.15, c)) + 0.05 * ease(t, d + 0.15, d + 0.6)
        st.broom.set(tr((GX - 0.05, by - 0.10 * (1 - ease(t, t0, a)), lift)) @ rot(0.12, 4, "Z") @ rot(0.62, 4, "X"))
        if y < 5.24:
            st.env.set(M), st.thread.set(trail(M) if y < 4.70 else [M @ st.env.mouth, M @ st.env.mouth + V3((0, 0.05, -0.006)), V3((DXC, 5.40, 0.0015))])
    if w in DAY:
        fill(st, 0, (HX - 1.38, 2.95, 1.6), (HX + 0.1, 4.3, 0.3), 1.0, 62, SUN), fill(st, 1, (HX + 1.0, 1.4, 2.4), (HX, 4.0, 0.4), 0.9, 12, (1.0, 0.90, 0.74))
        ank = V3((HX + 0.105, 2.36, 0.0))
        L_, R_ = tr((HX - 0.085, 2.40, 0)) @ rot(PI - 0.08, 4, "Z"), tr(ank) @ rot(PI + 0.10, 4, "Z")
        pull = ease(t, T("pulled-0.03"), T("pulled+0.09")) if w == "pull" else 0.0
        R_ = tr((-0.006 * pull, 0.030 * pull, 0.0)) @ R_
        if w in ("ankle", "pull"):
            st.feet.set([R_, L_])
        c = R_ @ V3((0, 0.0297, 0.112))
        r_ = 0.0262
        loops = [c + V3((r_ * S(q), r_ * C(q), 0.0024 * S(q + 1) + 0.0016 * q / PI)) for q in [2 * PI * i / 14 for i in range(28)]]
        qv = 0.010 * S(95 * (t - T("pulled"))) * math.exp(-5.5 * max(0, t - T("pulled+0.05"))) if pull > 0.99 else 0.0
        slack = [c + V3((0.0, 0.040, -0.006)), V3((HX + 0.130, 2.53, 0.030)), V3((HX + 0.110, 2.66, 0.0020)), V3((HX + 0.03, 2.86, 0.0016)), V3((HX - 0.20, 3.02, 0.0016)), V3((HX - 0.28, 3.28, 0.0016)), V3((HX - 0.10, 3.52, 0.0016)), V3((HX + 0.02, 3.82, 0.0016)), V3((HX - 0.16, 4.20, 0.0016)), V3((HX - 0.34, 4.55, 0.0016)), V3((DXC + 0.02, 4.96, 0.0016)), V3((DXC, 5.30, 0.0016))]
        n_ = len(slack)
        a_, b_ = slack[0], V3((DXC, 5.02, 0.010))
        taut = [a_.lerp(b_, i / (n_ - 2)) + V3((0, 0, qv * S(PI * i / (n_ - 2)) - 0.004 * S(PI * i / (n_ - 2)))) for i in range(n_ - 1)] + [slack[-1]]
        st.thread.set((loops if w in ("ankle", "pull") else []) + [p.lerp(q, pull) for p, q in zip(slack, taut)], 0.0014)
    else:
        st.thread.o.data.bevel_depth = 0.0012


FOCUS = dict(hook=(EX, EY - 0.02, 0.01), wide=(EX, EY + 1.2, 0.3), cash=(EX, EY + 0.03, 0.01), old=(-0.1, 12.3, 1.3), burnt=(-1.0, 5.6, 0.6), ask1=(EX, EY + 0.5, 0.1), pick=(EX, EY, 0.02), thank=(0.13, 3.32, 1.42), she1=(0.0, -0.76, 1.40), dowry=(EX, EY, 0.01),
             both=(0.05, 3.40, 1.40), photo=(0.13, 3.18, 1.0), walk=(1.3, 5.6, 0.8), seat=SEAT, mail=(MX + 0.165, 0.84, 1.48), door=(DXC, 4.9, 0.7), gap=(GX, 4.75, 0.02), ask2=(GX, 4.3, 0.1), bowl=(BOWL[0], BOWL[1], 0.52), send=(-1.0, 5.45, 0.75), tilt=(BOWL[0] - 0.1, BOWL[1] + 0.2, 0.5),
             dark=(DXC, 4.9, 0.6), she2=(HX - 0.45, 3.85, 1.40), broom=(GX, 4.75, 0.05), leave=(DXC, 4.95, 0.02), day=(DXC, 4.8, 0.6), line=(DXC + 0.05, 4.6, 0.0), ankle=(HX + 0.10, 2.38, 0.10), pull=(HX + 0.09, 2.42, 0.10))
FOCUS["in"] = (0.04, 1.70, 0.0)


def focus(st, f):
    from mathutils import Vector as V3
    w, t0, t1 = shot(st.T, f["t"])
    P = V3(FOCUS[w])
    if w == "ankle":                                            # from the ankle along the thread to the door
        P = P.lerp(V3((HX - 0.12, 4.30, 0.0)), ease(f["t"], st.T("goes-0.05"), st.T("goes+1.2")))
    return max(0.12, -(f["cam"].inverted() @ P).z)


def movers(st):
    import qilou as A
    mesh = lambda *r: [o for q in r for o in A.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(handl=mesh(st.hand["l"].root), handr=mesh(st.hand["r"].root), env=[o for o in st.env.obs if o.type == "MESH"], bride=[o for o in st.bride.obs if o.type == "MESH"], mother=st.mother.parts(), father=st.father.parts(), keeper=st.keeper.parts(), frame=st.frame.obs, broom=[o for o in st.broom.obs if o.type == "MESH"], feet=mesh(*st.feet.e)), ("moon", "cam")


HK = look((0.13, 1.50, 0.30), (EX + 0.02, EY + 0.02, 0.0), 40)
CAMERA = [
    ("0.0", *look((0.06, 1.46, 0.25), (EX - 0.010, EY + 0.10, 0.065), 36)), ("a2-0.25", *look((0.045, 1.53, 0.23), (EX - 0.005, EY + 0.06, 0.055), 39)),
    ("a2-0.25", *look((0.55, -0.30, 1.30), (0.00, 5.0, 0.82), 21, "cut")), ("this-0.25", *look((0.48, 0.10, 1.22), (0.00, 5.0, 0.76), 22)),
    ("this-0.25", *look((-0.03, 1.72, 0.40), (EX + 0.02, EY + 0.03, 0.0), 46, "cut")), ("a3-0.30", *look((-0.02, 1.78, 0.32), (EX + 0.02, EY + 0.04, 0.0), 50)),
    ("a3-0.30", *look((0.10, 3.2, 1.36), (-0.12, 12.4, 1.05), 62, "cut")), ("a4-0.30", *look((0.08, 3.9, 1.36), (-0.12, 12.4, 1.08), 68)),
    ("a4-0.30", *look((0.38, 3.65, 1.20), (-1.02, 5.75, 0.66), 29, "cut")), ("c1-0.35", *look((0.22, 3.88, 1.12), (-1.02, 5.75, 0.68), 31)),
    ("c1-0.35", *look((0.18, -0.38, 1.10), (-0.05, 4.0, -0.30), 24, "cut")), ("c1_e", *look((0.16, -0.31, 1.08), (-0.05, 4.0, -0.30), 24)),
    ("w1-0.10", *look((0.05, 1.45, 0.62), (EX + 0.03, EY + 0.01, 0.02), 36, "cut")), ("money+0.05", *look((0.05, 1.50, 0.58), (EX + 0.03, EY + 0.01, 0.02), 38)),
    ("money+0.05", *look((-0.045, 1.50, 0.300), (-0.055, 1.775, 0.0), 47, "cut")), ("money+0.75", *look((-0.040, 1.52, 0.290), (-0.045, 1.785, 0.0), 49)), ("hair-0.05", *look((0.060, 1.55, 0.250), (0.062, 1.770, 0.0), 52)), ("hair+0.80", *look((0.062, 1.555, 0.245), (0.062, 1.768, 0.0), 53)), ("pic-0.05", *look((0.074, 1.44, 0.215), (0.074, 1.630, 0.0), 50)), ("v1-0.30", *look((0.074, 1.465, 0.180), (0.074, 1.632, 0.0), 53)),
    ("v1-0.30", *look((0.12, 2.36, 1.42), (0.03, 3.50, 1.255), 32, "cut")), ("got1-0.04", *look((0.12, 2.50, 1.42), (0.05, 3.50, 1.28), 34)),
    ("got1-0.04", *look((0.02, -0.20, 1.44), (-0.02, -0.85, 1.375), 33, "cut")), ("got1+0.30", *look((0.02, -0.26, 1.44), (-0.02, -0.80, 1.385), 38)), ("rw1", *look((0.02, -0.28, 1.44), (-0.02, -0.80, 1.385), 39)),
    ("rw1", *look((0.16, -0.31, 1.08), (-0.05, 4.0, -0.30), 24, "cut")), ("good-0.30", *look((0.14, -0.20, 1.10), (-0.05, 4.0, -0.24), 24)),
    ("good-0.30", *look((-0.02, 1.66, 0.36), (EX, EY - 0.01, 0.0), 45, "cut")), ("b2-0.30", *look((-0.03, 1.72, 0.30), (EX, EY - 0.01, 0.0), 48)),
    ("b2-0.30", *look((0.02, 1.85, 1.40), (-0.12, 3.55, 1.22), 31, "cut")), ("b3-0.30", *look((0.03, 2.12, 1.40), (-0.08, 3.55, 1.24), 33)),
    ("b3-0.30", *look((0.10, 2.62, 1.36), (0.13, 3.22, 1.06), 38, "cut")), ("b4-0.35", *look((0.11, 2.76, 1.28), (0.13, 3.22, 1.03), 42)),
    ("b4-0.35", *look((-0.15, 3.15, 1.50), (1.45, 5.65, 0.72), 25, "cut")), ("seat-0.45", *look((0.10, 3.95, 1.46), (1.45, 5.70, 0.74), 27)),
    ("seat-0.45", *look((0.82, 4.82, 1.46), (1.44, 5.27, 0.845), 34, "cut")), ("b6-0.30", *look((0.90, 4.88, 1.38), (1.43, 5.26, 0.850), 37)),
    ("b6-0.30", *look((MX - 0.16, 0.02, 1.68), (MX + 0.10, 0.90, 1.44), 32, "cut")), ("b5-0.30", *look((MX - 0.02, 0.22, 1.66), (MX + 0.15, 0.90, 1.455), 36)),
    ("b5-0.30", *look((HX + 0.16, 1.80, 1.45), (HX - 0.10, 4.9, 0.92), 25, "cut")), ("v2-0.30", *look((HX + 0.10, 2.35, 1.38), (HX - 0.18, 4.9, 0.86), 27)),
    ("v2-0.30", *look((DXC + 0.26, 3.52, 0.34), (DXC + 0.05, 4.80, 0.10), 33, "cut")), ("c2-0.35", *look((DXC + 0.22, 3.42, 0.40), (DXC + 0.06, 4.70, 0.08), 33)),
    ("c2-0.35", *look((HX + 0.16, 2.02, 1.16), (HX + 0.02, 5.0, -0.02), 24, "cut")), ("c2_e", *look((HX + 0.15, 2.08, 1.14), (HX + 0.02, 5.0, -0.02), 24)),
    ("w2-0.10", *look((BOWL[0] - 0.22, BOWL[1] - 0.48, 0.94), (BOWL[0] - 0.02, BOWL[1], 0.54), 38, "cut")), ("then_-0.30", *look((BOWL[0] - 0.20, BOWL[1] - 0.43, 0.88), (BOWL[0] - 0.02, BOWL[1], 0.56), 41)),
    ("then_-0.30", *look((-0.52, 4.62, 1.02), (-1.00, 5.50, 0.72), 33, "cut")), ("sent-0.45", *look((-0.56, 4.72, 1.00), (-1.00, 5.50, 1.10), 33)),
    ("sent-0.45", *look((HX + 0.42, 2.46, 1.16), (HX + 0.56, 3.42, 0.60), 29, "cut")), ("sent+0.35", *look((HX + 0.40, 2.48, 1.18), (HX + 0.52, 3.46, 0.66), 29)), ("v3-0.25", *look((HX + 0.32, 2.52, 1.28), (HX + 0.06, 4.6, 0.86), 25)),
    ("v3-0.25", *look((HX + 0.10, 2.72, 1.30), (DXC, 4.95, 0.86), 27, "cut")), ("got2-0.04", *look((HX + 0.08, 2.82, 1.30), (DXC, 4.95, 0.88), 28)),
    ("got2-0.04", *look((HX - 0.18, 3.30, 1.44), (HX - 0.41, 3.94, 1.375), 32, "cut")), ("got2+0.30", *look((HX - 0.20, 3.37, 1.44), (HX - 0.43, 3.92, 1.385), 37)), ("rw2", *look((HX - 0.20, 3.38, 1.44), (HX - 0.43, 3.92, 1.385), 38)),
    ("rw2", *look((HX + 0.15, 2.08, 1.14), (HX + 0.02, 5.0, -0.02), 24, "cut")), ("push-0.30", *look((HX + 0.12, 2.22, 1.12), (HX + 0.00, 5.0, 0.02), 24)),
    ("push-0.30", *look((DXC - 0.42, 3.72, 0.40), (DXC + 0.10, 4.72, 0.07), 31, "cut")), ("foot-0.05", *look((DXC - 0.36, 3.84, 0.36), (DXC + 0.06, 4.85, 0.07), 33)),
    ("foot-0.05", *look((DXC + 0.10, 4.02, 0.20), (DXC - 0.04, 5.0, 0.090), 34, "cut")), ("d2-0.35", *look((DXC + 0.08, 4.12, 0.18), (DXC - 0.05, 5.0, 0.085), 35)),
    ("d2-0.35", *look((HX + 0.18, 1.90, 1.40), (HX - 0.02, 4.9, 0.80), 25, "cut")), ("one-0.40", *look((HX + 0.15, 2.20, 1.36), (HX - 0.05, 4.9, 0.74), 26)),
    ("one-0.40", *look((DXC + 0.30, 3.72, 0.44), (DXC + 0.12, 4.60, 0.03), 34, "cut")), ("d3-0.30", *look((DXC + 0.28, 3.62, 0.46), (DXC + 0.13, 4.42, 0.02), 34)),
    ("d3-0.30", *look((HX + 0.50, 2.06, 0.36), (HX + 0.085, 2.38, 0.105), 42, "cut")), ("goes-0.10", *look((HX + 0.47, 2.09, 0.34), (HX + 0.085, 2.38, 0.110), 44)), ("goes+1.3", *look((HX + 0.40, 2.62, 0.42), (HX - 0.12, 4.60, 0.06), 34)), ("d4-0.45", *look((HX + 0.36, 2.85, 0.42), (HX - 0.18, 4.75, 0.06), 35)),
    ("d4-0.45", *look((HX + 0.52, 1.72, 0.36), (HX - 0.04, 3.10, 0.13), 28, "cut")), ("end+0.1", *look((HX + 0.47, 1.80, 0.33), (HX - 0.05, 3.10, 0.13), 29)),
]
del HK

EP = dict(
    slug="envelope", look="qilou", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    black=[("got1+1.60", "rw1"), ("got2+1.60", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.75", "rw2")],
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="PICK IT UP", b="LEAVE IT THERE", wrong="a", rewind="rw1", again="b1-0.15"),
             dict(id="c2", title="IT'S IN YOUR HOME", a="BURN IT", b="PUSH IT BACK OUT", wrong="a", rewind="rw2", again="d1-0.15")],
    pairs=[("handl", "env"), ("handr", "env"), ("mother", "frame"), ("broom", "env")], sheets=((), (0, 0, 0)), trunks=(),
    mix=[
        ("rain_shop", "0", "got1+1.62", 0.28, dict(fade=0.05, fadein=0.03)), ("lamp_buzz", "0", "got1+1.62", 0.10, dict(fade=0.05, fadein=0.03)),
        ("hearth", "a4-0.30", "c1-0.35", 0.30, dict(fade=0.2, fadein=0.1)), ("paper_flutter", "burning-0.1", "c1", 0.28, dict(loop=False, fade=0.3, fadein=0.05)),
        ("env_slide", "w1+0.55", "money+0.2", 0.34, dict(loop=False, fade=0.1, fadein=0.01)), ("paper_flutter", "money+0.05", "hair", 0.30, dict(loop=False, fade=0.2, fadein=0.02)),
        ("paper_bride", "got1-0.06", "got1+1.60", 0.62, dict(loop=False, fade=0.05, fadein=0.01)),
        ("rain_shop", "rw1", "b6-0.30", 0.32, dict(fade=0.05, fadein=0.05)), ("lamp_buzz", "rw1", "b4-0.35", 0.10, dict(fade=0.05, fadein=0.05)),
        ("rain_out", "b4-0.35", "b6-0.30", 0.20, dict(fade=0.05, fadein=0.05)),
        ("rain_out", "b6-0.30", "got2+1.60", 0.14, dict(fade=0.05, fadein=0.05, lp=900)), ("latch_open", "b6-0.10", "b6+1.2", 0.22, dict(loop=False, fade=0.3, fadein=0.01, lp=2400)),
        ("steel_three", "b5_e+0.05", "c2", 0.70, dict(loop=False, fade=0.3, fadein=0.002)), ("env_slide", "some2+0.55", "c2", 0.50, dict(loop=False, fade=0.1, fadein=0.01)),
        ("candle_flare", "w2-0.05", "then_", 0.50, dict(loop=False, fade=0.2, fadein=0.01)), ("hearth", "w2", "got2+1.60", 0.30, dict(fade=0.05, fadein=0.2)),
        ("paper_bride", "got2-0.06", "got2+1.60", 0.66, dict(loop=False, fade=0.05, fadein=0.01)),
        ("rain_out", "rw2", "d2-0.35", 0.14, dict(fade=0.3, fadein=0.05, lp=900)), ("broom_tile", "push-0.08", "foot+0.2", 0.40, dict(loop=False, fade=0.3, fadein=0.01, rate=1.25)),
        ("bare_steps", "foot+0.35", "d2-0.2", 0.26, dict(loop=False, fade=0.6, fadein=0.05, lp=1400)),
        ("dawn", "d2-0.35", "pulled", 0.20, dict(fade=0.4, fadein=0.3)),
        ("thread_pull", "pulled-0.05", "end", 0.62, dict(loop=False, fade=0.4, fadein=0.005)), ("rain_shop", "end-0.9", "end", 0.16, dict(fade=0.02, fadein=0.8)),
    ],
    sound=dict(drone=[(0, 0.42), ("c1", 0.60), ("got1", 0.80), ("b1", 0.45), ("b5", 0.62), ("c2", 0.66), ("got2", 0.85), ("d1", 0.45), ("d2", 0.30), ("d3", 0.50), ("end", 0.55)], booms=[("got1-0.04", 0.9), ("got2-0.04", 1.0), ("pulled", 0.6)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[("got1-0.04", 0.55), ("got2-0.04", 0.6)]),
    say=[
        dict(id="a1", text="In Taiwan, you never pick up a red envelope from the street.", pre=0.35, post=0.55, marks={"never": "never", "red": "red"}),
        dict(id="a2", text="But it's late. It's raining. And this one is full of money.", post=0.55, marks={"late": "late", "this": "And", "full": "full"}),
        dict(id="a3", text="And down at the end, two old people are watching you.", post=0.5, marks={"two": "two", "watching": "watching"}),
        dict(id="a4", text="Next door, somebody's burning paper money. That's how you send things to the dead. You burn them.", post=0.55, marks={"burning": "burning", "dead": "dead", "you": "You@2"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You pick it up. There's money. There's a lock of hair. And there's a photo of a girl.", pre=0.1, post=0.6, marks={"money": "There's", "hair": "lock", "pic": "photo"}),
        dict(id="v1", text="Thank you. She's waited so long.", voice="amah", post=0.45),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="So you leave it there. Good. Because that money is a dowry.", pre=1.7, post=0.6, marks={"good": "Good", "dowry": "dowry"}),
        dict(id="b2", text="Their daughter died before she could get married. And whoever picks it up... is the groom.", post=0.6, marks={"who": "And", "groom": "groom"}),
        dict(id="b3", text="They're not bad people. They just don't want her to be alone.", post=0.7, marks={"alone": "alone"}),
        dict(id="b4", text="So you walk to your scooter. And it's on the seat.", post=0.5, marks={"seat": "And"}),
        dict(id="b6", text="You get home. And it's in your mailbox.", post=0.5, marks={"mailbox": "mailbox"}),
        dict(id="b5", text="And then... somebody knocks.", post=1.0, marks={"knocks": "knocks"}),
        dict(id="v2", text="You dropped something.", voice="bride", post=1.5, marks={"some2": "something"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You burn it. And then you remember how you send things to the dead. You just sent her your answer.", pre=0.1, post=0.7, marks={"then_": "And", "sent": "just", "answer": "answer"}),
        dict(id="v3", text="I do.", voice="bride", post=0.45),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="So you don't touch it. You push it back out, with a broom. And the footsteps go away.", pre=1.7, post=0.8, marks={"push": "You@2", "foot": "And"}),
        dict(id="d2", text="In the morning, it's all gone. Except for one red thread.", post=0.6, marks={"one": "Except", "thread": "thread"}),
        dict(id="d3", text="It's tied around your ankle. And it goes out, under the door.", post=0.6, marks={"goes": "And"}),
        dict(id="d4", text="And somebody just pulled.", post=1.3, marks={"some": "And", "pulled": "pulled"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
