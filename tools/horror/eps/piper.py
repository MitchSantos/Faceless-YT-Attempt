"""Nightmare Minutes EP46: 130 Kids Followed Him. I Didn't. A told story, no gore, nobody is hurt on screen.
Folklore (docs/horror/SLATE.md, story 46): the Pied Piper of Hamelin. June 26, 1284, 130 children, the Koppen, the street where no music is played, and, in some of the old
versions, a deaf child who stayed behind. He tells it here: nothing he remembers has a sound. The step, the sister, her shoe and last night are ours.
The only colours of red and yellow in the film are the piper's."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

N, NR = 130, 330                                                # children, rats
IX, QX, BX, HX = 200.0, 300.0, 400.0, 500.0                     # as in hameln.py
SEAT = (-2.62, -0.50, 0.33)                                     # the step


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


SHOTS = (("0", "a2-0.20", "hook"), ("a2-0.20", "b1-0.20", "tonight"), ("b1-0.20", "b2-0.20", "bread"), ("b2-0.20", "shake-0.30", "coat"), ("shake-0.30", "b3-0.20", "shake"), ("b3-0.20", "river-0.15", "play"), ("river-0.15", "b4-0.20", "river"),
         ("b4-0.20", "mad-0.10", "purse"), ("mad-0.10", "kids-0.20", "eyes"), ("kids-0.20", "c0-0.20", "kids"), ("c0-0.20", "came-0.25", "bell"), ("came-0.25", "c1-0.20", "back"), ("c1-0.20", "saw1-0.25", "step"), ("saw1-0.25", "saw2-0.30", "fing"),
         ("saw2-0.30", "c2-0.15", "stop"), ("c2-0.15", "sis-0.20", "line"), ("sis-0.20", "c3-0.15", "sis"), ("c3-0.15", "smile-0.20", "run"), ("smile-0.20", "c4-0.15", "smile"), ("c4-0.15", "up-0.20", "gate"), ("up-0.20", "c5-0.10", "hill"),
         ("c5-0.10", "d1-0.20", "shut"), ("d1-0.20", "tried-0.10", "ask"), ("tried-0.10", "finger-0.25", "front"), ("finger-0.25", "d2-0.20", "fing2"), ("d2-0.20", "d3-0.15", "boy"), ("d3-0.15", "d4-0.15", "old"), ("d4-0.15", "fl+1.55", "until"), ("fl+1.55", "end", "end"))
NIGHT = ("hook", "tonight", "ask", "old", "until", "end")
STREET = ("hook", "tonight", "coat", "shake", "play", "purse", "eyes", "kids", "back", "step", "fing", "stop", "line", "sis", "run", "smile", "gate", "ask", "front", "fing2", "boy", "old", "until", "end")
PLAYERS = ((0.55, 1.35, 200, 1), (1.45, 0.55, 150, 1), (0.05, 2.35, 230, 0), (1.55, 2.25, 160, 0), (-0.75, 3.35, 100, 1), (0.85, 3.55, 190, 1), (1.75, 3.95, 240, 0), (-0.10, 4.75, 20, 1), (1.05, 5.25, 330, 0), (0.25, -0.05, 170, 0), (1.80, -0.85, 120, 1))


def sister(T, t, w, u, cy):
    """How far along the street she is."""
    if w == "sis":
        return -2.1 + 1.15 * u
    if w == "smile":
        return cy - 1.08
    return cy + path(t, (T("c3") - 0.15, 1.95), (T("pull") - 0.05, 0.86), (T("smile"), 0.82))


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)), (SHOTS[-1][2], T(SHOTS[-1][0]), T("end")))


def build(st):
    import bpy
    import birch as BI
    import nstage
    import hameln as M
    sf = nstage.load_sf()
    rng = random.Random(4)
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 900
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives into a narrow street
    lp, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.town, st.bell, st.table, st.river, st.hill = M.Town(m, rng, sc), M.Bell(m), M.Table(m, random.Random(2)), M.River(m, random.Random(2)), M.Hill(m, random.Random(2))
    st.pip, st.may = M.Piper(m), M.Mayor(m)
    st.kids, st.sis, st.rats = M.Kids(m, N), M.Sister(m), M.Rats(m, NR)
    st.boy = M.Sitter(m, "me", False, "mid", (0.150, 0.180, 0.125), 0.86, 0.17)
    st.near = M.Sitter(m, "nb", False, "dk", (0.240, 0.250, 0.250), 0.86, 0.17)
    st.old = M.Sitter(m, "od", True, k=1.24, foot=0.17)
    st.shoe, st.whis = M.small_shoe(m), M.whistle(m)
    st.ho = M.RU.myhand("oldh", m, 1)
    st.hb = M.X.myhand("myh", m, 1)
    tun = M.D.mat("tun_me", (0.165, 0.200, 0.135), 0.9, (0.120, 0.148, 0.100), 40, 0.2)
    for o in M.fam(st.hb.root):                                 # my sleeve is the tunic I wear on the step
        for k in range(len(o.data.materials) if o.type == "MESH" else 0):
            if o.data.materials[k] == m["linen"] and "_sleeve" in o.name:
                o.data.materials[k] = tun
    st.hoop = M.B.torus("s_hoop", 0.30, 0.012, 0.0, m["pipe"], None, 1.0)
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transparent_max_bounces = 16
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import birch as BI
    import hameln as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u, e = t - t0, (t - t0) / max(0.01, t1 - t0)
    M4 = f["cam"]
    cam, CM = M4.translation, M4.to_3x3()
    L = lambda x, y, z: M4 @ V3((x, y, z))                      # a point before my eyes: right, up, back  # noqa: E731
    Dv = lambda x, y, z: CM @ V3((x, y, z))                     # noqa: E731
    night = w in NIGHT
    face = lambda x, y, h, z=0.0: tr((x, y, z)) @ rot(math.radians(h), 4, "Z")    # noqa: E731
    P, Y, K, R = st.pip, st.may, st.kids, st.rats
    blink = 1 - max(0.0, 1 - abs((t % 3.9) - 2.1) / 0.09)
    away = tr((0, 0, -90))
    # ------------------------------------------------ light
    hue, exp = (1.0, 0.95, 0.86), 0.45
    if night:
        st.sky((0.050, 0.080, 0.135), (0.010, 0.018, 0.045), 1.0), BI.mist((0.04, 0.06, 0.10))
        d, en, hue, ang, exp = (0.30, 0.34, -0.85), 2.1, (0.55, 0.70, 1.0), 0.02, 0.62
    else:
        st.sky((0.74, 0.82, 0.84), (0.26, 0.45, 0.68), 1.0), BI.mist((0.44, 0.57, 0.64))
        d, en, ang = (-0.34, 0.24, -0.91), 6.0, 0.03
        if w == "bell":
            st.sky((0.36, 0.52, 0.64), (0.20, 0.38, 0.60), 1.0), BI.mist((0.24, 0.38, 0.50))
        if w == "river":
            d, en, exp = (-0.35, 0.35, -0.80), 5.2, 0.10
        elif w in ("hill", "shut"):
            d, en, exp = (-0.38, 0.45, -0.75), 5.4, 0.12
        elif w == "bread":
            en, exp = 0.2, 0.32
        elif w == "bell":
            d, en, exp = (0.35, 0.55, -0.75), 4.4, -0.05
        elif w == "purse":                                      # another morning: grey, no sun in the street
            en, exp = 1.2, 0.55
        elif w == "eyes":
            en, exp = 1.2, 0.55
        elif w == "kids":
            en, exp = 2.4, 0.55
    st.amb.default_value = 1.6 if night else 1.2 if w in ("river", "hill", "shut", "bell", "bread") else 2.1
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = en, hue, ang
    st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = exp
    for k in range(4):
        fill(st, k, (0, 0, -300), (0, 0, -301), 1.0, 0.0, (1, 1, 1))
    st.town.set(w in STREET, night, (75, 60, 60) if night else (0, 0, 0))
    st.m["paneh"].inputs["Emission Strength"].default_value = 2.0 if night else 0.04
    warm, cool = (1.0, 0.80, 0.56), (0.66, 0.80, 1.0)

    def lit(p, off, size, e_, col, k=0):
        fill(st, k, tuple(V3(p) + V3(off)), p, size, e_, col)
    # ------------------------------------------------ places
    st.bell.set(w == "bell", t - T("c0") + 0.3)
    st.table.set(w == "bread", S(31 * t) * (0.5 + 0.5 * S(4.7 * t)) if w == "bread" else 0)
    st.river.show(w == "river", t)
    gap = 0.0
    if w == "hill":
        gap = 1.75 * ease(t, T("opened") - 0.50, T("opened") + 0.70)
    elif w == "shut":
        gap = 1.45 * (1 - ease(t, T("closed") - 0.30, T("closed") + 0.85))
    st.hill.show(w in ("hill", "shut"), gap)
    P.hide(), Y.hide(), st.boy.hide(), st.near.hide(), st.old.hide(), st.sis.hide()
    K.hide(), R.hide()
    st.shoe.matrix_world = st.whis.matrix_world = st.hoop.matrix_world = M.FAR
    st.ho.place(), st.hb.place()
    # ------------------------------------------------ the crowd
    def column(lead, tt, first=2.1, n=N, dance=1.0, xc=lambda y: 0.0, row=0.66, z=0.0, skip=None, x0=0.0):
        """The children behind him, four in a row, walking to +Y; the first row 2.1 m behind lead."""
        for i in range(n):
            q = K.f[i]
            y = lead - first - row * (i // 4) - 0.32 * q["q"]
            x = -1.32 + 0.88 * (i % 4) + 0.30 * (q["ph"] - 0.5) + 0.08 * S(1.7 * tt + 9 * q["q"])
            if skip is not None and skip(x + xc(y), y):
                continue
            K.pose(i, x + xc(y) + x0, y, 180 + 6 * S(1.3 * tt + i), tt, dance * q["w"], 1.25 * tt + 5 * q["q"], z=z)
    old_M = tr(SEAT) @ rot(PI / 2, 4, "Z")
    if w == "hook":                                             # tonight: a child, a whistle, my hand
        q = ease(t, T("nobody") - 0.35, T("nobody") + 0.55)
        base = tr((0.22, 1.25, 0.575))
        g = base @ V3((0, -0.128, 0.500 + 0.0))
        lip = g + V3((0, 0.0, 0.0 - 0.070 * q))
        ax = V3((0, -0.62 + 0.25 * q, -0.78)).normalized()
        W = Matrix((V3((1, 0, 0)), -V3((1, 0, 0)).cross(ax) * -1, -ax)).transposed().to_4x4()
        W.translation = lip
        st.whis.matrix_world = W
        hh = []
        for s in (-1, 1):
            c = lip + ax * (0.075 if s > 0 else 0.108)
            Fg = V3((-s * 0.80, -0.10, 0.60))
            hh.append(G(c - Fg.normalized() * 0.074 + V3((0, -0.012, -0.010)), Fg, V3((-s * 0.35, 0.75, -0.35))))
        st.near.pose(base, tuple(hh), ((0.55, 0.6, 0.65, 0.7), 0.45), yaw=0.03 * S(1.1 * t), nod=0.10 - 0.16 * q, gaze=(0, 3 + 9 * q), lids=(0.86 + 0.14 * q) * blink, smile=0.35 - 0.25 * q, jaw=0.0)
        c = lip + ax * 0.055
        F_ = V3((-0.62, 0.62, 0.42)).normalized()
        n_ = V3((-0.20, 0.42, -0.90))
        st.ho.set(tuple(0.18 + (0.70 + 0.04 * j) * q for j in range(4)), 0.15 + 0.55 * q)
        st.ho.place(G(c - F_ * (0.094 + 0.30 * (1 - ease(t, 0.15, T("nobody") + 0.25)) ** 1.0) + V3((0.0, -0.030, 0.034)), F_, n_))
        lit((0.22, 1.12, 1.12), (0.75, -0.75, 0.35), 0.5, 11, warm, 0), lit((0.22, 1.25, 1.2), (-0.9, 0.9, 0.7), 0.5, 26, cool, 1)
    if w in ("tonight", "ask", "old", "until"):
        nod, yaw, gz, lids = 0.12, 0.0, (0, -4), 0.80 * blink
        hold = old_M @ V3((0.0, -0.42, 0.44))
        up = 0.0
        if w == "ask":
            nod, gz = 0.16, (0, -8)
        elif w == "old":
            q = ease(t, T("years") - 1.25, T("years") + 0.1)
            nod, gz, lids = 0.20 - 0.14 * q, (0, -12 + 12 * q), (0.60 + 0.28 * q) * blink
        elif w == "until":
            q = ease(t, T("fl") + 0.10, T("fl") + 0.45)
            q2 = ease(t, T("fl") + 0.45, T("fl") + 1.35)
            nod, yaw, gz, lids = 0.06 - 0.06 * q2, 0.95 * q2, (24 * q * (1 - 0.6 * q2), 2), min(1.18, 0.88 + 0.30 * q) * (blink if t < T("fl") - 0.3 else 1.0)
        Rm = old_M.to_3x3()
        st.shoe.matrix_world = tr(hold) @ rot(PI / 2 + 0.25, 4, "Z") @ rot(0.10, 4, "X")
        hh = (G(hold + Rm @ V3((-0.092, 0.050, -0.020)), Rm @ V3((0.62, -0.66, -0.10)), Rm @ V3((0.45, 0.20, 0.86))), G(hold + Rm @ V3((0.092, 0.050, -0.020)), Rm @ V3((-0.62, -0.66, -0.10)), Rm @ V3((-0.45, 0.20, 0.86))))
        st.old.pose(old_M, hh, ((0.42, 0.46, 0.50, 0.55), 0.35), 0.02, 0.004 * S(1.9 * t), yaw=yaw, nod=nod, gaze=gz, lids=lids, smile=0.10)
        h_ = old_M @ V3((0, -0.05, 1.24 * 0.64))
        lit(tuple(h_), (0.95, -0.80, 0.22), 0.6, 13 if w != "tonight" else 20, warm, 0), lit(tuple(h_), (0.75, 1.10, 0.55), 0.6, 24, cool, 1)
        if w == "old":
            lit(tuple(hold), (0.55, -0.35, 0.35), 0.4, 3.5, warm, 2)
    if w == "bread":
        k = 0.5 + 0.5 * S(9 * t)
        o = 0.028 * ease(t, t0 + 0.15, t0 + 0.75) + 0.006 * k
        R.put(0, (st.table.at.x, st.table.at.y + 0.060 - o, st.table.at.z - 0.047), 8 * S(5 * t), 0, 0, 1.0)
        R.put(1, (IX + 0.42, 0.08, 0.874), 60 + 30 * S(1.3 * t), 0, 0), R.put(2, (IX - 0.30 + 0.25 * e, -0.20 + 0.04 * e, 0.78), 75, t, 1), R.put(3, (IX + 0.27, -0.24, 0.78), 200 + 12 * S(3 * t), 0, 0)
        R.put(4, (IX - 0.75 + 0.9 * e, 1.60, 1.438), 90, t, 1), R.put(5, (IX - 0.45, 0.10, 0.80), 160, 0, 0), R.put(6, (IX + 0.62, -0.05 - 0.2 * e, 0.78), 10, t, 1)
        lit((IX, 0, 0.85), (-1.8, -0.9, 1.2), 1.4, 54, (1, 0.96, 0.88), 0), lit((IX, 0, 0.85), (1.5, -1.6, 0.6), 1.4, 10, (0.8, 0.9, 1.0), 1), lit((IX, 1.6, 1.2), (-1.2, -1.4, 0.8), 1.2, 22, (1, 0.96, 0.9), 2)
    if w in ("coat", "play"):                                   # he comes down the street; they run from him, and then after him
        if w == "coat":
            y = 10.6 - 1.05 * u
            P.pose(face(0.10, y, 0), t, walk=1.05 * u + 0.4, hands=(None, None), pipe=away, nod=0.02, lids=0.86 * blink, smile=0.42, gaze=(0, 0))
            for i in range(120):
                r_ = R.r[i]
                sp = 1.6 + 1.2 * r_[0]
                yy = 9.8 - sp * u - 6.5 * r_[1]
                xx = -2.3 + 4.6 * r_[2] + 0.10 * S(4 * t + 9 * r_[3])
                R.put(i, (xx, yy, 0.01), 10 * S(3 * t + i), t, 1, 1.0)
        else:
            y = 3.6 - 0.85 * u
            P.pose(face(0.05, y, 0), t, walk=0.85 * u, nod=0.12, tilt=0.05 * S(2.6 * t), lids=0.70 * blink, smile=0.30)
            for i in range(NR):                                 # round his boots, out of every door
                r_ = R.r[i]
                yy = y + 5.6 - 6.4 * ((r_[1] + 0.05 * u) % 1.0)
                xx = -2.1 + 4.2 * r_[2] + 0.06 * S(5 * t + 9 * r_[3])
                dx, dy = xx - 0.05, yy - y
                dd = math.hypot(dx, dy)
                if dd < 0.42:                                   # they leave him room to walk
                    xx, yy = 0.05 + dx / max(dd, 1e-3) * 0.42, y + dy / max(dd, 1e-3) * 0.42
                R.put(i, (xx, yy, 0.01), 14 * S(4 * t + i), t, 1, 1.05)
        lit((0.1, y - 0.2, 1.6), (0.9, -1.7, 0.1), 1.2, 34, (1, 0.96, 0.90), 0)
    if w == "shake":
        sh = 0.018 * S(2 * PI * 1.9 * u) * ease(t, t0 + 0.2, t0 + 0.5) * (1 - ease(t, t1 - 0.6, t1))
        yy, q = 3.0, 0.055 * (1 - ease(t, t0 - 0.2, t0 + 0.35))
        a = G(V3((-0.052 - q, yy - 0.013, 1.12 + sh)), V3((1, 0.06, -0.05)), V3((0, 1, 0.10)))
        b = G(V3((0.052 + q, yy + 0.013, 1.12 + sh)), V3((-1, -0.06, -0.05)), V3((0, -1, 0.10)))
        P.pose(face(-0.60, yy + 0.16, 90), t, hands=(a, None), pipe=away, nod=0.05, smile=0.45)
        P.g.hands[0].set((0.52, 0.56, 0.60, 0.66), 0.42), P.g.hands[0].place(a)
        Y.pose(face(0.60, yy - 0.16, -90), hands=(b, None), curl=(((0.52, 0.56, 0.60, 0.66), 0.42), ((0.4, 0.4, 0.45, 0.5), 0.3)))
        lit((0, yy, 1.12), (0.3, -1.2, 0.7), 0.9, 16, (1, 0.96, 0.9), 0)
    if w == "river":
        P.pose(face(QX - 1.55, -0.62, 100, 0.22), t, nod=0.12, tilt=0.05 * S(2.6 * t), lids=0.72, smile=0.3)
        for i in range(NR):
            r_ = R.r[i]
            v = (r_[1] + 0.105 * u) % 1.0
            yy = -9.0 + 11.4 * v
            xx = QX + 0.2 - 0.95 + 1.9 * r_[2] + 0.05 * S(4 * t + 9 * r_[3])
            import numpy as np
            z = float(st.river.h(np.array([xx - QX]), np.array([yy]))[0]) + 0.012
            if z < -0.13:                                       # they swim, and then they do not
                z = -0.125 - 0.16 * ease(yy, 0.35 + 0.8 * r_[4], 1.35 + 0.8 * r_[4])
                if z < -0.24:
                    R.o[i].matrix_world = M.FAR
                    continue
            R.put(i, (xx, yy, z), 180 + 8 * S(3 * t + i), t, 1, 1.0, 0.0)
    if w == "purse":
        q = ease(t, T("pay") - 0.45, T("pay") + 0.15)
        p_ = V3((0.02 + 0.02 * q, 3.0 - 0.46 + 0.17 * q, 1.12 + 0.05 * q))
        a = G(p_ + V3((-0.040, 0.090, 0.090)), V3((0.38, -0.72, -0.55)), V3((0.55, -0.05, -0.80)))
        b = G(p_ + V3((0.105 - 0.02 * q, 0.030, -0.085)), V3((-0.86, -0.46, 0.10)), V3((-0.20, 0.55, 0.80)))
        Y.pose(face(0, 3.0, 0), hands=(a, b), purse=tr(p_) @ rot(0.05 * S(9 * u) * (1 - q), 4, "Y"), curl=(((0.62, 0.68, 0.74, 0.80), 0.60), ((0.42, 0.45, 0.50, 0.55), 0.30)), twist=-0.16 * q)
        lit(tuple(p_), (0.8, -1.2, 0.5), 0.9, 18, (0.94, 0.97, 1.0), 0)
    if w in ("eyes", "kids"):
        q = ease(t, T("looked") - 0.15, T("looked") + 0.65)
        if w == "eyes":
            P.pose(face(0, 3.0, -14), t, hands=(None, None), pipe=away, yaw=-0.42 + 0.68 * q, nod=0.04 + 0.03 * q, gaze=(-9 + 10 * q, 0), lids=(0.84 - 0.10 * q) * (blink if q < 0.05 else 1.0), smile=0.18 + 0.30 * q)
            lit((0, 2.86, 1.62), (0.95, -1.15, 0.15), 0.7, 13, (1.0, 0.97, 0.93), 0)
        else:
            for i, (x, y, h, _) in enumerate(((-0.55, 5.2, 0, 0), (0.02, 4.95, 4, 0), (0.62, 5.25, -4, 0), (-0.98, 5.95, 8, 0), (0.98, 6.0, -8, 0), (0.30, 6.15, 0, 0))):
                K.pose(i, x, y, h, t, 0.0, look=(0.0, 0.03 + 0.02 * S(t + i)), s=0.80 + 0.13 * K.f[i]["q"])
            st.sis.pose(-0.30, 5.75, 0, t, 0.0, arms=((-0.15, 0.10, 0), (-0.2, -0.10, 0)), face=dict(smile=0.25, lids=blink, gaze=(0, 2)))
            lit((0, 5.2, 1.0), (0.9, -2.0, 0.6), 1.4, 46, (1, 0.96, 0.92), 0)
    if w in ("back", "step", "fing", "stop"):                   # June 26
        frz = ease(t, T("saw2") + 0.35, T("saw2") + 0.60)
        py = 11.4 - 0.85 * (t - T("came")) if w == "back" else 8.2
        if w != "step":
            P.pose(face(0.05 if w == "back" else -0.35, py, 0), t, walk=0.85 * u if w == "back" else None, nod=0.10, tilt=0.04 * S(2.6 * t), lids=0.70 * blink, smile=0.30, hands=(None, None) if w == "back" and u < 1.0 else None, pipe=away if w == "back" and u < 1.0 else None)
        for i, (x, y, h, g_) in enumerate(PLAYERS):
            q = K.f[i]
            if w == "back" and i in (0, 2, 4, 7, 8, 9):
                continue
            aim = math.degrees(math.atan2(-0.35 - x, -(8.2 - y)))
            hd = h + 24 * S(1.1 * t + 3 * i) * (1 - frz)
            dl = (aim - hd + 180) % 360 - 180
            if w == "stop":
                turn = ease(t, T("saw2") + 0.40 + 0.03 * (i % 4), T("saw2") + 0.85 + 0.03 * (i % 4))
                K.pose(i, x, y, hd + dl * 0.62 * turn, t if t < T("saw2") + 0.55 else T("saw2") + 0.55, (1 - frz) * (1.0 if g_ else 0.45), look=(math.radians(max(-55, min(55, dl * 0.38))) * turn, -0.04 * turn))
            else:
                K.pose(i, x, y, hd, t, 1.0 if g_ else 0.45)
        if w == "stop":                                         # the hoop runs on alone, and falls
            a = u - (T("saw2") - t0)
            hx, hy = -1.15, -1.2 + 1.35 * min(a + 0.6, 1.9)
            fall = ease(a, 1.15, 1.75) ** 1.6
            st.hoop.matrix_world = tr((hx - 0.312 * S(fall * PI / 2) * 0.5, hy, 0.02 + 0.312 * C(fall * PI / 2))) @ rot(PI / 2 * (1 - fall), 4, "Y") @ rot(-4.3 * min(a + 0.6, 1.9), 4, "Z")
            lit((0.6, 1.8, 1.0), (-1.8, -2.6, 0.7), 1.6, 90, (1, 0.97, 0.94), 0)
        if w == "step":
            q = ease(t, T("saw1") - 1.0, T("saw1") - 0.35)
            st.boy.pose(old_M, yaw=0.30 * S(0.9 * u) * (1 - q) + 0.75 * q, nod=0.02, gaze=(6 * S(1.4 * u) * (1 - q) + 8 * q, 0), lids=blink, smile=0.42 - 0.17 * q, breath=0.004 * S(2.2 * t))
            lit((-2.45, -0.5, 0.9), (1.3, -0.9, 0.35), 0.8, 12, (1, 0.96, 0.92), 0)
        if w == "fing":
            lit((-0.35, 7.9, 1.45), (0.5, -1.0, 0.45), 0.6, 9, (1, 0.96, 0.92), 0)
    if w in ("line", "gate"):
        lead = cam.y - 3.7 if w == "line" else 24.5 + 1.25 * u
        P.pose(face(0.0, lead, 180), t, walk=lead, nod=0.10, tilt=0.06 * S(2.6 * t), lids=0.72 * blink, smile=0.34)
        column(lead, t, 1.5)
        if w == "line":
            lit((0, lead, 1.4), (0.9, 2.2, 0.4), 1.4, 46, (1, 0.96, 0.9), 0)
    if w in ("sis", "run", "smile"):
        sy, sx = sister(T, t, w, u, cam.y), -0.95 if w == "sis" else -0.30
        near = (lambda x, y: x < -0.55 and abs(y - sy) < 2.6) if w == "sis" else (lambda x, y: abs(x - sx) < 0.74 and -2.4 < y - sy < 0.95) if w == "run" else (lambda x, y: abs(x - sx) < 0.74 and -0.75 < y - sy < 2.3)
        column(sy + {"sis": 6.4, "run": 9.4, "smile": 3.2}[w] + 2.1, t, skip=near, n=60 if w == "sis" else 90)
        pl = ease(t, T("pull") - 0.10, T("pull") + 0.25) if w != "sis" else 0.0
        tug = pl * (0.6 + 0.4 * S(2 * PI * 1.7 * (t - T("pull"))))
        ar = ((0.42 * tug + 0.20, 0.42 + 0.10 * tug, 0), (-1.0 + 0.25 * S(6 * t), -0.35, 0)) if w != "sis" else None
        st.sis.pose(sx, sy, 180, t, 1.0 - 0.45 * pl, sy, arms=ar, face=dict(smile=0.95, lids=0.90, gaze=(0, 3), yaw=0.05 * S(2 * t), nod=-0.05, jaw=0.10))
        if w != "sis":                                          # my hand on her sleeve
            A_ = st.sis.wrist(0)
            c = A_ @ V3((0.0, -0.045, -0.330))
            if w == "run":
                far = 1 - ease(t, T("pull") - 0.75, T("pull") - 0.02)
                F_ = V3((-0.10, 0.95, 0.22)).normalized()
                st.hb.set(tuple(0.12 + 0.74 * (1 - far) for _ in range(4)), 0.15 + 0.55 * (1 - far))
                at = (c - F_ * 0.075 + V3((0.034, 0, 0))).lerp(L(0.24, -0.78, -0.42), far)
                st.hb.place(G(at, F_, V3((-0.92, -0.08, -0.18))) if far < 0.97 else None)
            else:
                F_ = V3((-0.20, 0.90, 0.35)).normalized()
                st.hb.set((0.86, 0.88, 0.90, 0.92), 0.70)
                st.hb.place(G(c - F_ * 0.075 + V3((0.034, 0, 0)), F_, V3((-0.92, -0.08, -0.18))))
        if w == "smile":
            lit((sx, sy + 0.1, 1.15), (0.7, 1.4, 0.35), 0.9, 15, (1, 0.96, 0.92), 0)
        elif w == "run":
            lit((sx, sy, 0.9), (0.9, -1.5, 0.7), 1.0, 26, (1, 0.97, 0.94), 0)
        elif w == "sis":
            lit((sx, sy, 1.0), (-1.4, 0.5, 0.5), 1.1, 30, (1, 0.97, 0.94), 0)
    if w == "hill":
        lead = 3.4 + 1.9 * u
        hc = lambda y: float(M.Hill.px(y))                      # noqa: E731
        if lead < 14:
            P.pose(face(HX + hc(lead), lead, 180, 0.10), t, walk=1.9 * u, nod=0.10, lids=0.8, smile=0.3)
        for i in range(N):
            q = K.f[i]
            y = lead - 1.6 - 0.60 * (i // 4) - 0.30 * q["q"]
            if y > 13.5:
                continue
            wd = 1.0 if y < 6.5 else max(0.62, 1.0 - 0.38 * (y - 6.5) / 1.5)
            x = (-1.14 + 0.76 * (i % 4) + 0.24 * (q["ph"] - 0.5)) * wd
            K.pose(i, HX + hc(y) + x, y, 180 - 14 * C((y - 9) * 0.16) * (y < 9), t, q["w"], 1.9 * u + 5 * q["q"], z=0.10)
    if w == "shut":
        st.shoe.matrix_world = tr((HX + 0.10, 6.05, 0.112)) @ rot(2.4, 4, "Z")
        lit((HX + 0.1, 6.05, 0.15), (0.7, -0.9, 0.7), 0.5, 5, (1, 0.96, 0.9), 0)
    if w in ("front", "fing2", "boy"):                          # he stops, only for me
        q = ease(t, T("front") - 0.75, T("front") + 0.75) if w == "front" else 1.0
        px, pyy = (-0.30 - 1.02 * ease(t, t0 - 0.3, T("front") + 0.1), -0.50) if w == "front" else (-1.32, -0.50)
        if w != "boy":
            P.pose(face(px, pyy, -90), t, lean=0.62 * q, drop=0.10 * q, twist=0.0, feet=((-0.110, 0.10, 0, 0), (0.110, -0.12, 0, 0)), nod=-0.16 * q + 0.10, gaze=(0, -5), lids=0.78 * (blink if w != "fing2" else 1), smile=0.34, yaw=0.03 * S(1.1 * t), notes=1.15 * t)
        for i, (x, y) in enumerate(((0.35, -1.85), (0.55, -1.05), (0.80, -0.30), (0.50, 0.55), (0.80, 1.30), (1.45, -1.50), (1.60, -0.65), (1.65, 0.25), (1.45, 1.05), (0.10, 1.75), (0.20, -2.65), (2.05, -1.10), (2.10, 0.70))):
            K.pose(i, x + 0.25, y, 180, t, 0.9)
        if w == "boy":
            q = ease(t, T("d2") + 0.5, T("d2_e") - 0.2)
            st.boy.pose(old_M, yaw=0.0, nod=-0.10, gaze=(3 * S(2.3 * t), 5 + 3 * S(3.1 * t)), lids=blink, smile=0.30, breath=0.004 * S(2.2 * t))
            lit((-2.50, -0.5, 0.95), (0.95, -1.0, 0.45), 0.6, 9, (1, 0.96, 0.92), 0)
        else:
            lit((-1.75, -0.5, 1.35), (-0.55, -0.95, -0.05), 0.7, 10, (1, 0.96, 0.92), 0)
    if w == "end":                                              # she has not grown
        y = 13.5 - 0.55 * u
        P.pose(face(-0.55, y, 0), t, walk=0.55 * u, nod=0.10, tilt=0.05 * S(2.6 * t), lids=0.8, smile=0.34, notes=0.9 * t)
        for i in range(N):
            q = K.f[i]
            K.pose(i, -1.95 + 0.78 * (i % 6) + 0.25 * (q["ph"] - 0.5), y + 1.2 + 0.66 * (i // 6) + 0.3 * q["q"], 0, t, 0.0, 0.55 * u + 5 * q["q"], look=(0, 0.0))
        a = ease(t, T("d5") - 0.55, T("d5") + 0.35)
        sy = 3.9 - 1.95 * min(1.0, ease(t, t0 - 0.8, T("d5") + 0.1))
        wk = 3.9 - sy
        st.sis.pose(0.10, sy, 0, t, 0.0, wk if t < T("d5") + 0.05 else 0.0, arms=((-0.05, 0.10, 0), (-0.10 - 0.95 * a, -0.05, 0)), face=dict(smile=0.55 + 0.30 * a, lids=blink, gaze=(0, 7), nod=-0.06), lost=True)
        lit((0.10, sy, 1.05), (0.9, -1.1, 0.35), 0.6, 10, warm, 0), lit((0.10, sy, 1.1), (-0.8, 1.0, 0.6), 0.6, 22, cool, 1), lit((-0.55, y, 1.5), (1.2, -2.2, 1.0), 1.0, 46, warm, 2)


FOCUS = dict(hook=(0.22, 1.12, 1.10), tonight=(-2.4, -0.4, 0.9), bread=(IX - 0.03, -0.20, 0.84), shake=(0, 3.0, 1.12), purse=(0, 2.6, 1.15), eyes=(0, 2.86, 1.66), kids=(0, 5.1, 1.0), bell=(BX, 1.3, 1.6), back=(0.3, 4.0, 1.0),
             step=(-2.45, -0.5, 0.9), fing=(-0.35, 7.88, 1.45), stop=(0.7, 1.8, 1.0), gate=(0, 16, 1), hill=(HX, 5, 1), shut=(HX + 0.1, 6.0, 0.15), ask=(-2.4, -0.5, 1.0), front=(-1.75, -0.5, 1.4), fing2=(-1.80, -0.5, 1.15), boy=(-2.46, -0.5, 0.93),
             old=(-2.3, -0.5, 0.95), until=(-2.46, -0.5, 1.15))


def focus(st, f):
    from mathutils import Vector as V3
    w, t0, t1 = shot(st.T, f["t"])
    u = f["t"] - t0
    d = lambda P: max(0.12, -(f["cam"].inverted() @ V3(P)).z)   # noqa: E731
    if w == "coat":
        return d((0.1, 10.5 - 1.05 * u, 1.5))
    if w == "play":
        return d((0.05, 3.4 - 0.85 * u, 1.3))
    if w == "river":
        return d((QX - 0.3, -1.0, 0.2))
    if w == "line":
        return d((0, f["cam"].translation.y - 3.85, 1.4))
    if w in ("sis", "run", "smile"):
        return d((-0.95 if w == "sis" else -0.30, sister(st.T, f["t"], w, u, f["cam"].translation.y), 1.05))
    if w == "end":
        return d((0.10, 3.9 - 1.95 * ease(f["t"], t0 - 0.8, st.T("d5") + 0.1) - 0.1, 1.1))
    if w == "old":
        q = ease(f["t"], st.T("years") - 1.25, st.T("years"))
        return d((-2.15, -0.5, 0.87)) * (1 - q) + d((-2.44, -0.5, 1.15)) * q
    return d(FOCUS[w])


def movers(st):
    import hameln as M
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(piper=st.pip.parts(), mayor=st.may.g.parts() + mesh(st.may.purse), sister=st.sis.obs, boy=st.boy.obs, child=st.near.obs, old=st.old.obs, handold=mesh(st.ho.root), handmy=mesh(st.hb.root),
                kids=[o for f in st.kids.f for o in f["obs"]]), ("moon", "cam", "e_mist", "r_rat", "v_", "i_", "f_")


_ey, _ez = SEAT[0] + 0.14, 0.90                                 # my eyes, when I was seven
CAMERA = [
    ("0.0", *look((0.18, 0.30, 1.36), (0.22, 1.18, 1.115), 36)), ("a2-0.20", *look((0.19, 0.42, 1.31), (0.22, 1.18, 1.10), 38)),
    ("a2-0.20", *look((0.75, -5.9, 1.50), (-0.95, 0.5, 1.62), 26, "cut")), ("b1-0.20", *look((0.55, -5.2, 1.46), (-1.05, 0.5, 1.55), 27)),
    ("b1-0.20", *look((IX + 0.14, -1.02, 1.05), (IX, 0.0, 0.87), 37, "cut")), ("b2-0.20", *look((IX + 0.06, -0.74, 0.95), (IX - 0.02, -0.05, 0.86), 42)),
    ("b2-0.20", *look((-0.55, 0.15, 0.30), (0.05, 6.0, 1.15), 27, "cut")), ("shake-0.30", *look((-0.45, 0.30, 0.95), (0.08, 4.0, 1.28), 30)),
    ("shake-0.30", *look((0.08, 2.02, 1.26), (0.0, 3.0, 1.12), 42, "cut")), ("b3-0.20", *look((0.04, 2.16, 1.22), (0.0, 3.0, 1.12), 44)),
    ("b3-0.20", *look((0.75, 0.25, 0.42), (0.02, 3.4, 1.05), 26, "cut")), ("river-0.15", *look((0.62, -0.35, 0.46), (0.02, 2.0, 1.08), 27)),
    ("river-0.15", *look((QX + 2.4, -5.4, 5.4), (QX - 0.45, -0.9, 0.0), 29, "cut")), ("b4-0.20", *look((QX + 1.7, -4.6, 6.2), (QX - 0.45, -0.5, 0.0), 29)),
    ("b4-0.20", *look((0.16, 1.70, 1.22), (0.01, 2.70, 1.015), 58, "cut")), ("mad-0.10", *look((0.13, 1.78, 1.22), (0.02, 2.70, 1.035), 58)),
    ("mad-0.10", *look((0.12, 1.85, 1.60), (0.0, 2.95, 1.655), 48, "cut")), ("kids-0.20", *look((0.06, 2.06, 1.62), (0.0, 2.95, 1.665), 52)),
    ("kids-0.20", *look((0.10, 2.9, 1.42), (0.02, 5.4, 0.92), 30, "cut")), ("c0-0.20", *look((0.06, 3.2, 1.34), (0.02, 5.4, 0.94), 31)),
    ("c0-0.20", *look((BX + 0.55, -3.6, 0.55), (BX, 1.0, 1.72), 27, "cut")), ("came-0.25", *look((BX + 0.35, -3.2, 0.62), (BX, 1.0, 1.75), 28)),
    ("came-0.25", *look((-0.95, -0.9, 1.15), (0.15, 12.0, 1.45), 28, "cut")), ("c1-0.20", *look((-0.80, 0.2, 1.18), (0.15, 12.0, 1.45), 34)),
    ("c1-0.20", *look((-0.95, -1.55, 1.02), (-2.42, -0.45, 0.78), 35, "cut")), ("saw1-0.25", *look((-1.25, -1.32, 0.98), (-2.42, -0.46, 0.84), 38)),
    ("saw1-0.25", *look((-0.10, 7.20, 1.52), (-0.36, 7.88, 1.44), 50, "cut")), ("saw2-0.30", *look((-0.14, 7.28, 1.52), (-0.36, 7.88, 1.435), 53)),
    ("saw2-0.30", *look((-2.05, -0.75, 1.00), (0.75, 1.75, 0.92), 27, "cut")), ("c2-0.15", *look((-1.90, -0.62, 1.00), (0.75, 1.95, 0.94), 29)),
    ("c2-0.15", *look((0.75, 8.6, 1.05), (-0.02, 4.6, 1.16), 27, "cut")), ("sis-0.20", *look((0.72, 13.6, 1.15), (-0.02, 9.6, 1.18), 27)),
    ("sis-0.20", *look((_ey, -0.50, 0.96), (-0.80, -1.75, 0.92), 32, "cut")), ("sis+0.90", *look((_ey, -0.50, 0.96), (-0.90, -0.74, 0.94), 32)), ("c3-0.15", *look((_ey, -0.50, 0.96), (-0.85, 0.62, 0.96), 32)),
    ("c3-0.15", *look((0.04, 4.4, 1.16), (-0.14, 6.3, 0.98), 29, "cut")), ("smile-0.20", *look((0.10, 9.6, 1.14), (-0.10, 10.5, 1.00), 28)),
    ("smile-0.20", *look((-0.12, 11.0, 1.17), (-0.27, 9.95, 1.09), 40, "cut")), ("c4-0.15", *look((-0.12, 15.0, 1.17), (-0.28, 13.95, 1.10), 43)),
    ("c4-0.15", *look((0.9, 2.6, 3.9), (0.0, 19.0, 1.6), 28, "cut")), ("up-0.20", *look((0.7, 4.4, 3.6), (0.0, 21.0, 1.6), 30)),
    ("up-0.20", *look((HX + 3.0, -13.5, 4.6), (HX + 0.2, 9.0, 2.6), 25, "cut")), ("c5-0.10", *look((HX + 2.0, -9.0, 4.0), (HX + 0.1, 11.0, 3.1), 27)),
    ("c5-0.10", *look((HX + 0.32, 4.75, 0.46), (HX + 0.04, 9.2, 1.25), 27, "cut")), ("d1-0.20", *look((HX + 0.26, 5.10, 0.40), (HX + 0.08, 8.2, 0.75), 29)),
    ("d1-0.20", *look((-0.95, -1.35, 1.18), (-2.40, -0.45, 0.98), 35, "cut")), ("tried-0.10", *look((-1.15, -1.20, 1.16), (-2.40, -0.46, 1.00), 38)),
    ("tried-0.10", *look((_ey, -0.50, _ez), (-0.9, -0.50, 1.45), 26, "cut")), ("front+0.30", *look((_ey, -0.50, _ez), (-1.70, -0.50, 1.40), 29)), ("finger-0.25", *look((_ey, -0.50, _ez), (-1.70, -0.50, 1.36), 31)),
    ("finger-0.25", *look((_ey, -0.50, _ez), (-1.70, -0.50, 1.165), 56, "cut")), ("d2-0.20", *look((_ey, -0.50, _ez), (-1.70, -0.50, 1.150), 64)),
    ("d2-0.20", *look((-1.72, -0.92, 1.00), (-2.46, -0.50, 0.925), 52, "cut")), ("d3-0.15", *look((-1.90, -1.06, 0.96), (-2.50, -0.52, 0.930), 62)),
    ("d3-0.15", *look((-1.66, -0.86, 1.18), (-2.14, -0.50, 0.87), 50, "cut")), ("years-1.25", *look((-1.68, -0.86, 1.16), (-2.16, -0.50, 0.88), 50)), ("years+0.10", *look((-1.72, -0.92, 1.18), (-2.44, -0.50, 1.130), 50)), ("d4-0.15", *look((-1.74, -0.92, 1.18), (-2.44, -0.50, 1.135), 51)),
    ("d4-0.15", *look((-1.62, -0.42, 1.18), (-2.44, -0.48, 1.150), 50, "cut")), ("fl+1.55", *look((-1.76, -0.36, 1.18), (-2.44, -0.46, 1.155), 54)),
    ("fl+1.55", *look((-0.10, -0.10, 1.30), (0.02, 4.0, 1.12), 29, "cut")), ("d5+0.4", *look((-0.06, 0.22, 1.30), (0.05, 2.2, 1.06), 32)), ("end", *look((-0.03, 0.42, 1.28), (0.08, 2.0, 1.07), 35)),
]

AIR, ONE = dict(fade=0.06, fadein=0.03), dict(loop=False, fade=0.2, fadein=0.002)
EP = dict(
    slug="piper", look="hameln", build=build, animate=animate, focus=focus, movers=movers,
    pairs=[("piper", "mayor"), ("piper", "kids"), ("sister", "kids"), ("piper", "boy"), ("handmy", "sister"), ("handold", "child")],
    black=[], black_from=None, live=True, mute=[], choices=[],
    say=[
        dict(id="a1", text="In my town, there's one street where nobody is allowed to play music.", pre=0.30, post=0.35, marks={"nobody": "nobody"}),
        dict(id="a2", text="Everybody thinks they know why.", post=0.45),
        dict(id="b1", text="It started with the rats.", post=0.45),
        dict(id="b2", text="Then a man showed up, in a coat of red and yellow. He said he could get rid of them. And the mayor shook his hand.", post=0.40, marks={"shake": "And@2"}),
        dict(id="b3", text="He played one song. And every rat in town walked into the river.", post=0.60, marks={"river": "every"}),
        dict(id="b4", text="The next morning, nobody would pay him. He wasn't even mad. He just looked at us. The kids.", post=0.65, marks={"pay": "nobody", "mad": "He", "looked": "looked", "kids": "The@2"}),
        dict(id="c0", text="On June 26th, while the grown-ups were in church, he came back.", post=0.55, marks={"came": "he"}),
        dict(id="c1", text="I was seven. I was sitting right there, on that step. I saw his fingers move. And I saw every kid on the street stop what they were doing.", post=0.45, marks={"saw1": "saw", "saw2": "saw@2"}),
        dict(id="c2", text="They got in line behind him. They were dancing. My sister, too.", post=0.50, marks={"sis": "My"}),
        dict(id="c3", text="I ran after her. I pulled on her sleeve. She was smiling. She didn't even look at me.", post=0.45, marks={"pull": "pulled", "smile": "She"}),
        dict(id="c4", text="A hundred and thirty kids walked out of the gate and up the hill. And the hill opened.", post=1.75, marks={"up": "up", "opened": "opened"}),
        dict(id="c5", text="And then it closed.", post=1.25, marks={"closed": "closed"}),
        dict(id="d1", text="People always ask me why he didn't take me, too. He tried. He stopped right in front of me. He played it just for me. And I watched his fingers.", post=0.60, marks={"tried": "He@2", "front": "stopped", "finger": "And"}),
        dict(id="d2", text="I've been deaf since the day I was born.", post=0.75),
        dict(id="d3", text="I never heard a single note. Not in seventy years.", post=0.60, marks={"years": "Not"}),
        dict(id="d4", text="Until last night.", post=0.65),
        dict(id="fl", hold=3.0),
        dict(id="d5", text="My sister is still nine years old.", post=3.1),
    ],
    spoken={"26th": "twenty-sixth"}, camera=CAMERA,
    # nothing in this film has a sound, because he never heard one: only what comes up through a step, a floor, a hand. And then, last night, a pipe.
    mix=[
        ("felt_rats", "b1-0.20", "b2-0.20", 0.20, AIR), ("felt_rats", "b2-0.20", "shake-0.30", 0.12, AIR), ("felt_rats", "b3-0.20", "river-0.15", 0.30, AIR), ("felt_rats", "river-0.15", "b4-0.20", 0.42, dict(fade=1.4, fadein=0.03)),
        ("felt_bell", "c0-0.20", "came-0.25", 0.55, dict(loop=False, fade=0.8, fadein=0.05)),
        ("felt_crowd", "came-0.25", "saw1-0.25", 0.16, AIR), ("felt_crowd", "saw1-0.25", "saw2+0.42", 0.20, dict(fade=0.02, fadein=0.03)),
        ("felt_crowd", "c2-0.15", "c3-0.15", 0.40, AIR), ("felt_crowd", "c3-0.15", "c4-0.15", 0.32, AIR), ("felt_crowd", "c4-0.15", "c4_e+1.3", 0.36, dict(fade=1.2, fadein=0.03)),
        ("felt_hill", "opened-0.50", "c5-0.10", 0.62, dict(loop=False, fade=0.3, fadein=0.05)), ("felt_hill", "c5-0.10", "d1-0.60", 0.50, dict(loop=False, fade=0.8, fadein=0.03, start=0.8)),
        ("felt_crowd", "tried-0.10", "front", 0.16, dict(fade=0.9, fadein=0.05)),
        ("piper_song", "fl+0.08", "d5-0.10", 0.66, dict(loop=False, fade=0.10, fadein=0.002)), ("piper_song", "d5-0.10", "d5_e+0.10", 0.24, dict(loop=False, fade=0.10, fadein=0.10, start=2.82)), ("piper_song", "d5_e+0.05", "end", 0.52, dict(loop=False, fade=0.05, fadein=0.12, start=4.69)),
    ],
    sound=dict(drone=[("0", 0.34), ("a2", 0.26), ("b1", 0.34), ("b2", 0.28), ("b3", 0.42), ("river+1", 0.55), ("b4", 0.26), ("looked", 0.58), ("c0", 0.34), ("came", 0.50), ("c1", 0.28), ("saw2", 0.44), ("saw2+0.5", 0.10), ("c2", 0.40), ("c3", 0.52), ("smile", 0.60), ("c4", 0.44), ("opened", 0.66), ("closed", 0.40),
                      ("d1", 0.30), ("front", 0.50), ("finger", 0.40), ("d2-0.10", 0.12), ("d3", 0.10), ("d4", 0.06), ("d4_e", 0.0), ("d5", 0.10), ("d5_e", 0.44), ("end", 0.34)],
               booms=[("nobody", 0.22), ("looked", 0.40), ("saw2+0.45", 0.46), ("closed+0.80", 0.62), ("front", 0.34), ("d5_e+0.10", 0.36)], heart=[("saw2+0.5", "c2-0.2"), ("c3", "smile"), ("front", "d2-0.3")], sting=[]),
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
