"""Nightmare Minutes EP14: The Silver Comb (the banshee). Decision video, no gore.
Folklore (docs/horror/SLATE.md, story 14): the comb that must not be picked up, her crying at the window for it, handing it out in iron tongs that
come back ruined, and that she cries before a death in the family she belongs to, but never causes it. The roof and the reason are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

X = 300.0                                  # the room
WX = X - 0.42                              # she stands here, outside the window
SHE = (0.35, 19.3)                         # and here, in the lane by the cottage
FALL = "roof-0.42"                         # the roof gives way
DROP = "go+0.45"                           # she lets the comb go


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if d[1] < 0 and y < 0 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# (from, until, name of the shot)
SHOTS = (("0", "a2-0.30", "hook"), ("a2-0.30", "silver-0.22", "pick"), ("silver-0.22", "a3-0.35", "pretty"), ("a3-0.35", "asleep-0.35", "cottage"), ("asleep-0.35", "a4-0.50", "asleep"), ("a4-0.50", "a5-0.30", "turn"),
         ("a5-0.30", "wants-0.26", "woman"), ("wants-0.26", "w1", "ask1"), ("w1", "got1", "offer"), ("got1", "rw1", "grab"), ("rw1", "b1-0.15", "ask1"), ("b1-0.15", "pass-0.40", "tongs"), ("pass-0.40", "b2-0.15", "pass"),
         ("b2-0.15", "b3-0.30", "takes"), ("b3-0.30", "b4-0.30", "ruin"), ("b4-0.30", "b5-0.30", "combing"), ("b5-0.30", "somebody-0.25", "reason"), ("somebody-0.25", "w2", "ask2"), ("w2", "stay-0.12", "lock"),
         ("stay-0.12", "got2", "stay"), ("got2", "rw2", "crack"), ("rw2", "d1-0.15", "ask2"), ("d1-0.15", "d2-0.32", "out"), ("d2-0.32", "d3-0.35", "behind"), ("d3-0.35", "d4-0.35", "scare"), ("d4-0.35", "nobody-0.33", "leave"),
         ("nobody-0.33", "d5-0.35", "passby"), ("d5-0.35", DROP + "+0.23", "gone"), (DROP + "+0.23", "end+9", "drop"))
IN = ("asleep", "turn", "woman", "ask1", "offer", "grab", "tongs", "pass", "takes", "ruin", "combing", "reason", "ask2", "lock", "stay", "crack")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import bengal as B
    import birch as BI
    import detail as D
    import eire as E
    import hunan as HU
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 700
    st.cam_o.data.dof.use_dof = True
    st.sky, st.sc = BI.sky(sc), sc
    m = st.m = E.mats()
    have = set(bpy.data.objects)
    new = lambda: [o for o in bpy.data.objects if o not in have and o.type != "EMPTY" and not o.name.endswith("_one")]    # noqa: E731
    E.outdoors(m, random.Random(3))
    st.cot = E.Cottage(m, random.Random(5), E.EX, E.EY)
    st.mist = E.cards(random.Random(4), [(0, 5.6, 7, 0.55, 0.050), (0, 8.2, 9, 1.0, 0.085), (-0.5, 11.5, 11, 1.5, 0.10), (-1, 15.5, 13, 1.8, 0.10), (-1, 21.0, 15, 1.6, 0.06), (0, 31, 22, 3.0, 0.13), (0, -6, 10, 0.9, 0.07), (0, -11, 14, 1.6, 0.11)])
    st.out = [o for o in new() if not o.name.startswith(("cot_dust", "cot_debris"))]
    have = set(bpy.data.objects)
    st.room = E.Room(m, random.Random(5), sc)
    st.rmist = E.cards(random.Random(9), [(X, 6.0, 7, 1.5, 0.07), (X, 9.0, 10, 2.2, 0.11), (X, 15, 16, 3.2, 0.14)])
    st.inn = new()
    st.moon = E.moon(sc)
    st.ban, st.gf, st.gw = E.Ban(m), E.Grandda(m, "gf", True), E.Grandda(m, "gw", False)
    sk = D.mat("e_mine", (0.50, 0.325, 0.240), 0.5, (0.405, 0.245, 0.178), 34, 0.08)
    st.me = E.myhand("me", m, sk, m["nail"], m["aran"])
    st.bh = E.myhand("bh", m, st.ban.mm["skin"], st.ban.mm["nail"], st.ban.mm["dress"], cuff=0.070, size=0.94, thin=0.94)
    st.comb, st.tongs = E.comb(m), E.Tongs(m)
    st.smoke = E.Puffs("e_smoke", 7)
    st.grit = E.Specks("e_grit", 150, m["strand"], 0.011, 9, 0.30)
    st.glint = HU.halo("e_glint", (0.80, 1.0, 0.96))
    st.area = []
    for k in range(2):
        li = bpy.data.lights.new(f"fill{k}", "AREA")
        o = bpy.data.objects.new(f"fill{k}", li)
        o.visible_camera = o.visible_glossy = False
        sc.collection.objects.link(o)
        st.area.append(o)
    st.area[0].visible_glossy = True                           # this one may shine on silver
    st.was = None
    sc.view_settings.exposure = 0.45
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import bengal as B
    import birch as BI
    import eire as E
    from mathutils import Matrix, Vector
    T, t = st.T, f["t"]
    tr, rot = Matrix.Translation, Matrix.Rotation
    S, C, PI = math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    u = (t - t0) / (t1 - t0)
    inn = w in IN
    cam = f["cam"].translation
    if inn != st.was:
        st.was = inn
        for o in st.inn:
            o.hide_render = not inn
        for o in st.out:
            o.hide_render = inn
    V3 = Vector
    HC = tr((0.060, -0.026, 0.060)) @ rot(PI, 4, "Z")          # the comb in a fist
    REST = tr((*E.COMB, 0.060)) @ rot(0.32, 4, "Z") @ rot(math.radians(-62), 4, "X")
    for g in (st.ban, st.gf, st.gw):
        g.hide()
    me = bh = comb = tg = None
    curl, thumb, bcurl = [0.62, 0.66, 0.70, 0.74], 0.80, [0.62, 0.66, 0.70, 0.74]
    st.comb.scale = (1, 1, 1)
    # ---- weather, moon, mist
    moon_d, moon_k = (-0.30, 1.0, 0.36), 1.0
    for q in (st.mist, st.rmist):
        for o, loc, sp, sock, a, l0 in q:
            loc.default_value[0] = l0 + sp * t
            sock.default_value = a
    st.cot.fall(0.0), st.cot.clouds(0.0, cam)
    st.cot.door.rotation_euler.z = 0
    glow = 1 + 0.06 * S(t * 7) + 0.05 * S(t * 12.3 + 1)
    st.grit.set(None)
    # ---- the light of every shot: moonlight (direction, strength), two soft lamps
    sun = ((0.32, -0.80, -0.42), 2.6)
    L0 = L1 = None
    cool, warm = (0.66, 0.88, 1.0), (1.0, 0.60, 0.30)
    if w in ("hook", "drop", "pick", "leave"):
        L0, L1 = ((-0.55, 1.75, 0.95), (0.10, 2.30, 0.05), 0.30, 3.4, cool), ((0.55, 3.10, 0.60), (0.10, 2.30, 0.05), 0.35, 1.6, (0.55, 0.95, 0.85))
    elif w == "pretty":
        c = cam
        L0, L1 = ((c.x - 0.55, c.y - 0.05, c.z + 0.45), (c.x, c.y + 0.36, c.z - 0.08), 0.35, 3.6, cool), ((c.x + 0.55, c.y + 0.85, c.z + 0.20), (c.x, c.y + 0.36, c.z - 0.08), 0.35, 3.0, (0.55, 0.95, 0.85))
    elif w in ("cottage", "behind"):
        sun = ((0.80, 0.42, -0.46), 3.4)
        moon_d = (0.42, 1.0, 0.62) if w == "behind" else (-0.42, 1.0, 0.55)
        L0 = ((cam.x - 2.4, cam.y - 0.5, 3.2), (0.9, 18.9, 1.2), 1.2, 60, cool) if w == "behind" else None
    elif w in ("out", "scare"):
        sun, moon_d, moon_k = ((-0.42, 0.62, -0.50), 3.0), (0.25, -1.0, 0.42), 1.0
        L0 = ((SHE[0] + 1.35, SHE[1] + 1.05, 2.05), (SHE[0], SHE[1], 1.40), 0.7, 26 if w == "out" else 20, (1.0, 0.80, 0.62) if w == "out" else (0.92, 0.92, 0.90))
        L1 = ((cam.x + 1.6, cam.y + 1.3, 2.3), (cam.x - 0.4, cam.y - 0.6, 1.2), 0.9, 34, (1.0, 0.62, 0.34)) if w == "out" else ((SHE[0] - 1.0, SHE[1] + 0.9, 1.7), (SHE[0], SHE[1], 1.40), 0.8, 9, cool)
    elif w in ("passby", "gone"):
        sun = ((0.45, -0.72, -0.50), 3.2)
        L0 = ((0.3, -1.6, 2.3), (-1.2, -2.4, 1.2), 0.9, 34, cool) if w == "passby" and t < T("nobody+1.9") else ((-0.5, 1.6, 1.0), (0.10, 2.30, 0.05), 0.30, 3.8, cool) if w == "passby" else ((-1.3, cam.y + 0.3, 2.4), (0.1, cam.y + 2.0, 1.1), 1.0, 30, cool)
        L1 = ((0.55, 3.10, 0.60), (0.10, 2.30, 0.05), 0.35, 1.6, (0.55, 0.95, 0.85)) if w == "passby" else None
    else:
        sun, moon_k = ((-0.20, -0.80, -0.42), 2.6), 1.0
        moon_d = (-0.22, 1.0, 0.33)
        L0 = ((X - 1.75, -0.95, 1.75), (X - 0.6, 1.4, 1.2), 0.8, 26 * glow, (1.0, 0.58, 0.26))     # the fire as the whole room gets it
        L1 = None
        if w in ("woman", "ask1", "offer", "grab", "pass", "takes", "reason", "combing"):
            far = w == "combing"
            L1 = ((WX - 0.50, 1.70 if not far else 2.6, 1.70), (WX, 2.80 if not far else 4.0, 1.42), 0.40, (7.5 if not far else 22) * glow, (1.0, 0.86, 0.72))
        elif w in ("asleep", "stay"):
            L1 = ((X - 2.05, -0.35, 0.95), (X - 1.3, 0.55, 1.15), 0.45, 9 * glow, (1.0, 0.55, 0.24))
        elif w == "ask2":
            L0 = ((X - 1.75, -0.95, 1.75), (X - 0.6, 1.4, 1.2), 0.8, 34 * glow, (1.0, 0.58, 0.26))
            L1 = ((X - 1.95, -0.55, 1.0), (X - 1.3, 0.55, 1.15), 0.45, 9 * glow, (1.0, 0.55, 0.24))
        elif w == "lock":
            L1 = ((X + 0.70, 0.95, 1.75), (X + 1.6, 2.1, 1.1), 0.45, 11 * glow, (1.0, 0.62, 0.32))
        elif w == "crack":
            L1 = ((X - 1.75, -0.35, 0.8), (X - 1.15, 0.4, 2.2), 0.6, 34 * glow, (1.0, 0.56, 0.26))
        elif w in ("tongs", "ruin"):
            L1 = ((X - 1.25, -1.45, 1.65), (X - 2.3, -0.6, 1.0), 0.45, 11 * glow, (1.0, 0.68, 0.42))
    st.sun.rotation_euler = Vector(sun[0]).to_track_quat("-Z", "Y").to_euler()
    st.sun.data.energy, st.sun.data.color = sun[1], (0.74, 0.90, 1.0)
    for k, q in enumerate((L0, L1)):
        if q:
            fill(st, k, *q)
        else:
            st.area[k].data.energy = 0
    st.sky((0.050, 0.086, 0.078), (0.011, 0.022, 0.026), 1.0)
    BI.mist((0.050, 0.084, 0.076) if not inn else (0.018, 0.026, 0.025))
    st.moon(moon_d, cam, moon_k)
    # ---- the cottage from outside
    burnt = 0.0
    if w in ("behind", "scare"):
        v = t - T(FALL)
        burnt = ease(t, T(FALL) + 0.35, T(FALL) + 0.75)
        st.cot.fall(max(0.0, v)), st.cot.clouds(v, cam, (0.30, 0.365, 0.350))
    if w in ("behind", "scare", "out"):
        st.cot.door.rotation_euler.z = math.radians(78)
    st.cot.glow.default_value = 2.2 * glow * (1 - burnt)
    st.cot.spill.data.energy, st.cot.inside.data.energy = 14 * glow * (1 - burnt), (60 if w in ("behind", "scare", "out") else 0) * glow * (1 - burnt) + 9 * burnt
    if not inn and burnt < 0.02:
        for k in range(7):                                     # peat smoke from the chimney
            q = ((t * 0.16 + k / 7) % 1.0)
            st.smoke.set(k, (E.EX + 2.70 + 1.9 * q + 0.15 * S(k * 2), E.EY + 0.3 * S(k), 4.80 + 2.2 * q ** 0.8), cam, 0.20 + 0.75 * q, 0.42 * min(1, q * 6) * (1 - q) ** 1.4, (0.13, 0.17, 0.165), 0.5 * q)
    else:
        st.smoke.hide()
    # ---- the room
    if inn:
        opened = ease(t, T("outside+0.20"), T("outside+1.05")) if w == "turn" else 0.0 if w == "asleep" else 1.0
        if w == "turn":
            opened = max(0.0, opened + 0.05 * S((t - T("outside")) * 9) * math.exp(-max(0, t - T("outside+1.0")) * 4) * (opened > 0.9))
        crack = t - T("got2+0.26") if w == "crack" else 0.0
        st.room.set(opened, ease(t, T("lock+0.10"), T("lock+0.62")) if w == "lock" else 1.0 if w in ("stay", "crack") else 0.0, max(0.0, crack))
        st.room.flicker(t, 1.0, t < T("outside+0.42"))
        dust = {"asleep": T("asleep+1.55"), "ask2": T("somebody+0.75"), "stay": T("stops+0.95"), "crack": T("got2-1.0")}.get(w)
        if w == "ask2" and t >= T("rw2"):
            dust = T("rw2") - 1.4
        if dust is not None:                                   # the beam lets go of a little dust, long before it breaks
            r = st.grit.r
            q = np_clip(t - dust - 2.2 * r[:, 0] * (0.6 if w != "crack" else 0.3))
            z = 2.14 - 0.55 * q - 1.0 * q ** 2 * (0.5 + r[:, 1])
            import numpy as np
            P = np.stack([X - 1.15 + (r[:, 2] - 0.5) * 0.30 + 0.05 * np.sin(q * 3 + r[:, 3] * 9), 0.42 + (r[:, 3] - 0.5) * 0.75, z], 1)
            P[(q <= 0) | (z < 0.02)] = (X, 0, -30)
            st.grit.set(P, t)
    # ---- your grandfather
    if inn:
        br = S(t * 1.7)
        wake = ease(t, T("stops+1.15"), T("stops+1.60")) if w == "stay" else 0.0
        M = st.room.CH @ tr((0, 0.03, 0.455)) @ rot(0.010 * br, 4, "X")
        R3 = M.to_3x3()
        hands = [B.grip(M @ V3((s * 0.262, -0.165, 0.270)), R3 @ V3((-s * 0.10, -1, -0.12)), R3 @ V3((0, 0, -1))) for s in (-1, 1)]
        for h in st.gf.hands:
            h.set([0.22, 0.25, 0.28, 0.32], 0.25)
        st.gf.pose(M, 0.30 + 0.022 * br - 0.42 * wake, 0.16 - 0.10 * wake, 0.10 * (1 - wake), hands)
        st.gf.look(0, 4 - 24 * wake, 0.92 * wake)
    if w in ("out", "behind", "scare"):
        if w == "out":
            y, p = f["yaw"], f["pos"]
            h = V3((S(math.radians(y)), C(math.radians(y)), 0))
            r_ = V3((h.y, -h.x, 0))
            P = V3((p[0], p[1], 0)) + h * 0.74 + r_ * 0.36
            st.gw.pose(tr((P.x, P.y, float(E.height(P.x, P.y)))) @ rot(math.pi - math.radians(y), 4, "Z") @ rot(0.05, 4, "X"), 0.10, 0.10 + 0.06 * S(t), 0.04, step=0.74 * (t - t0))
        else:
            st.gw.pose(tr((0.98 if w == "behind" else 0.5, 19.05 if w == "behind" else 22.6, float(E.height(0.98, 19.05)))) @ rot(PI - 0.30, 4, "Z"), -0.10 * ease(t, T("roof-0.3"), T("roof+0.3")), 0.0, 0.0, step=None)
        for h in st.gw.hands:
            h.set([0.3] * 4, 0.3)
        st.gw.look(0, 0, 0.85)
    # ---- the woman
    ban, sob = None, 0.5 + 0.5 * S(t * 5.1) * S(t * 1.3)
    nod, turn, tilt, yaw, pitch, lids, mouth, sad, wind, step = 0.06, 0.0, 0.05, 0, 4, 0.72, 0.10 + 0.10 * sob, 1.0, 0.35, None
    H2, hint = [None, None], (0.55, 0.45, -0.60)
    rest = lambda M, i: None    # noqa: E731
    if w == "woman":
        d = 1.30 * ease(t, T("woman-0.45"), T("woman+1.05"))
        ban, step = tr((WX, 4.14 - d, 0)), d
        nod, pitch = 0.12 - 0.05 * u, 6
    elif w == "ask1":
        ban = tr((WX, 2.84, 0))
        k = ease(t, T("wants+0.10"), T("wants+0.75"))
        nod, pitch, tilt = 0.07 + 0.07 * k, 4 + 15 * k, 0.05 + 0.03 * S(t * 0.7)
    elif w in ("offer", "grab"):
        k, g = ease(t, T("isnt-0.30"), T("isnt+0.35")), ease(t, T("got1"), T("got1+0.45"))
        ban = tr((WX, 2.84 - 0.13 * g, 0)) @ rot(-0.14 * g, 4, "X")
        nod, pitch, tilt, lids = 0.14 - 0.10 * k - 0.10 * g, 19 - 19 * k, 0.05 + 0.07 * k, 0.72 + 0.28 * k
        mouth, wind = 0.15 * (1 - k) + 0.95 * g, 0.35 + 0.9 * g
    elif w in ("pass", "takes"):
        ban = tr((WX, 2.84, 0))
        k = ease(t, T("b2+0.70"), T("b2+1.00"))
        nod, pitch, lids, mouth = 0.16 - 0.06 * k, 20 - 16 * k, 0.75 + 0.2 * k, 0.15 + 0.35 * k * (t < T("b2_e+1.2"))
    elif w == "combing":
        ban = tr((X - 0.28, 4.25, 0)) @ rot(0.34, 4, "Z")
        nod, turn, tilt, pitch, lids, wind = 0.17, -0.16, 0.12, 10, 0.60, 0.25
    elif w == "reason":
        ban = tr((WX, 2.84, 0))
        k = ease(t, T("reason+0.30"), T("reason+0.80"))
        turn, yaw, pitch, nod, lids = -0.20 * k, -20 * k, 3 + 9 * k, 0.05 + 0.03 * k, 0.80
    elif w in ("out", "scare"):
        ban = tr((*SHE, 0)) @ rot(PI - 0.45, 4, "Z")
        if w == "out":
            nod, pitch, sad = 0.08, 2, 0.8
        else:                                                  # she has stopped crying
            k, b_ = ease(t, T("get-0.3"), T("get+0.5")), ease(t, T("get+0.75"), T("get+1.15"))
            nod, pitch, tilt, lids, mouth, sad, wind = 0.03 + 0.10 * b_, 2 + 5 * b_, 0.03 + 0.05 * k, 0.82 - 0.35 * b_, 0.03, 0.75 - 0.85 * k, 0.30
    elif w == "leave":
        q = ease(t, T("leftit+0.10"), T("leftit+1.6"))
        ban, step, wind = tr((0.62 - 0.30 * q, 2.95 + 0.80 * q, 0)) @ rot(-0.5 + 3.3 * ease(t, T("leftit-0.1"), T("leftit+0.7")), 4, "Z"), 0.80 * q, 0.3
    elif w == "passby":
        ban = tr((-1.22, -2.45, 0)) @ rot(PI / 2 - 0.25, 4, "Z")
        nod, lids, pitch, wind = 0.42 + 0.03 * sob, 0.15, 12, 0.5
        k = ease(t, T("nobody+0.55"), T("nobody+1.15"))        # she looks up at whoever does not stop
        nod, turn, lids, pitch = nod - 0.36 * k, 0.45 * k, 0.15 + 0.6 * k, 12 - 10 * k
        for i, s in enumerate((-1, 1)):
            a = ban @ V3((s * (0.085 + 0.03 * k), -0.185 - 0.02 * k, 1.300 - 0.13 * k))
            H2[i] = B.grip(a, ban.to_3x3() @ V3((-s * 0.28, 0.10, 0.95)), ban.to_3x3() @ V3((-s * 0.10, 1, -0.1)))
        hint = (0.75, -0.30, -0.60)
    elif w in ("gone", "drop", "hook"):
        tt = t - T(DROP) if w != "hook" else t + T("end") - T(DROP)
        y = 2.60 + 0.95 * tt
        ban, step, wind = tr((-0.02 + 0.10 * S(y * 0.6), y, 0)) @ rot(PI, 4, "Z"), 0.95 * tt + 20, 0.9
        nod = 0.10
    if ban is not None and not inn:                            # she stands on the ground, wherever it is
        ban = tr((0, 0, float(E.height(ban.translation.x, ban.translation.y)))) @ ban
        H2 = [tr((0, 0, float(E.height(-1.22, -2.45)))) @ q if q is not None else None for q in H2]
    if ban is not None:
        ha = [[0.30, 0.33, 0.36, 0.40], [0.30, 0.33, 0.36, 0.40]]
        th = [0.35, 0.35]
        R3 = ban.to_3x3()
        if w in ("offer", "grab"):                             # her right hand comes up, slowly, and it is not for the comb
            g = ease(t, T("got1-0.02"), T("got1+0.10"))
            k = ease(t, T("w1+0.55"), T("got1-0.25"))
            wr, fd = MY(T, t, w)
            fa = -fd
            up = V3((WX - 0.24 + 0.02 * k, 2.72 - 0.42 * k, 0.86 + 0.24 * k))
            open_ = B.grip(up, V3((0.15, -0.90, 0.35 * k + 0.05)), V3((0.80, 0.1, -0.35)))
            G = wr + fa * 0.062
            fist = E.clasp(ban, 0, st.ban.zs, st.ban.A, G, V3((0.35, 0.25, 0.9)).lerp(fd, 0.75), (1, 0, 0), 0.074, 0.040, (0.9, 0.10, -0.30))
            H2[0] = mixm(open_, fist, g)
            c_ = 0.18 * (1 - k) + 0.10 * k
            ha[0] = [c_ + (q_ - c_) * g for q_ in (0.52, 0.55, 0.58, 0.62)]
            th[0] = 0.15 + 0.50 * g
            hint = (0.9, 0.10, -0.30)
        if w in ("pass", "takes"):
            CP = COMBP(T, t)
            k = ease(t, T("b2-0.10"), T("b2+0.28"))
            back = ease(t, T("b2+0.42"), T("b2+0.95"))
            away = V3((WX - 0.27, 2.60, 1.00))
            ta = B.grip(away.lerp(CP + V3((-0.115, 0.045, -0.050)), k).lerp(V3((WX - 0.17, 2.56, 1.18)), back), V3((0.35, -0.55, 0.75)), V3((0.25, -0.75, -0.60)))
            H2[0] = ta
            c_ = 0.12 + 0.52 * ease(t, T("b2+0.16"), T("b2+0.34"))
            ha[0], th[0] = [c_, c_ + 0.04, c_ + 0.08, c_ + 0.12], 0.10 + 0.70 * ease(t, T("b2+0.16"), T("b2+0.34"))
            g = ease(t, T("b2+0.30"), T("b2+0.70"))            # and the other one closes on the iron
            off = ease(t, T("b2_e+0.95"), T("b2_e+1.45"))
            tip = TIP(T, t)
            ax = V3((0, 0.92, 0.39)).normalized()
            fist = E.clasp(ban, 1, st.ban.zs, st.ban.A, tip - ax * 0.045 + V3((0, 0, 0.0)), ax, (-1, 0, 0), 0.066, 0.030, (0.9, 0.1, -0.3))
            low = B.grip(V3((WX + 0.24, 2.62, 0.92)), V3((-0.1, -0.8, 0.45)), V3((-0.8, 0, -0.4)))
            H2[1] = mixm(low, fist, g * (1 - off))
            c2 = 0.15 + 0.60 * ease(t, T("b2+0.62"), T("b2+0.74")) * (1 - ease(t, T("b2_e+0.90"), T("b2_e+1.05")))
            ha[1], th[1] = [c2, c2 + 0.03, c2 + 0.05, c2 + 0.07], c2 + 0.10
            hint = (0.9, 0.10, -0.30)
            if t > T("b2+0.30"):
                comb = ("ban", 0)
        if w == "combing":                                     # slow strokes down the fall of hair on her right
            q = ((t - t0) / 2.30 + 0.05) % 1.0
            dn = ease(q, 0.0, 0.66) if q < 0.66 else 1 - ease(q, 0.70, 1.0)
            aw = S(PI * min(1, max(0, (q - 0.64) / 0.36)))
            a = ban @ V3((-0.205 - 0.02 * aw, -0.215 - 0.045 * aw, 1.235 - 0.30 * dn))
            H2[0] = B.grip(a, R3 @ V3((0.30, 0.02, 0.95)), R3 @ V3((0.10, -0.98, 0.0)))
            ha[0], th[0], comb = bcurl, 0.80, ("ban", 0)
            hint = (0.85, 0.25, -0.50)
        if w in ("gone", "drop", "hook"):
            g = 1 - ease(t, T(DROP) - 0.05, T(DROP) + 0.12) if w == "gone" else 0.0
            ha[0], th[0] = [0.25 + 0.42 * g] * 4, 0.25 + 0.55 * g
        for h, c_, q_ in zip(st.ban.hands, ha, th):
            h.set(c_, q_)
        st.ban.pose(ban, nod, turn, tilt, H2, hint, step)
        st.ban.look(yaw, pitch, lids, mouth)
        st.ban.sad.value = sad
        st.ban.blow(t, wind)
        st.bpy.context.view_layer.update() if hasattr(st, "bpy") else None
    # ---- what is in your hand, or hers
    if w == "pick":
        W0, _ = reach(REST, (-0.245, 0.74, -0.66), (0, -0.66, -0.74))
        k, c_, up = ease(t, t0 - 0.15, T("a2+0.45")), ease(t, T("a2+0.32"), T("a2+0.62")), ease(t, T("a2+0.66"), t1 + 0.15)
        me = tr(V3((0.05, -0.30, 0.16)) * (1 - k) + V3((0.02, -0.10, 0.20)) * up) @ W0
        curl, thumb = [0.16 + (q_ - 0.16) * c_ for q_ in curl], 0.10 + 0.70 * c_
        comb = me @ W0.inverted() @ REST if up > 0 else REST
    elif w == "pretty":
        k = ease(t, t0 - 0.4, T("silver+0.35"))
        sway = 0.012 * S(t * 2.2)
        yw = math.radians(f["yaw"])
        base = tr(cam) @ rot(-yw, 4, "Z")
        me = base @ tr((-0.060 + sway, 0.335, -0.205 - 0.10 * (1 - k) + 0.006 * S(t * 4.4))) @ rot(0.30 * S((t - t0) * 1.15 - 0.6), 4, "Z") @ rot(0.10, 4, "X")
        comb = "me"
    elif w in ("ask1", "offer", "grab"):
        if w != "ask1" or t > T("wants+0.05"):
            wr, fd = MY(T, t, w)
            me = B.grip(wr, fd, V3((-0.10, -0.83, 0.55)))
            comb = "me"
    elif w == "tongs":
        T0 = Matrix(((0, -1, 0), (0, 0, 1), (-1, 0, 0))).to_4x4()      # hanging: +X down, their flat side to the room
        k, c_ = ease(t, t0 - 0.2, T("tongs-0.25")), ease(t, T("tongs-0.32"), T("tongs+0.02"))
        up, aw = ease(t, T("tongs+0.10"), T("tongs+0.55")), ease(t, T("tongs+0.45"), T("pass-0.35"))
        tg = tr(st.room.hook + V3((0.020, 0, -0.112)) + V3((0, 0, 0.055)) * up + V3((0.46, 0.05, 0.10)) * aw) @ rot(0.55 * aw, 4, "X") @ T0
        G = tg @ V3((-0.020, 0, 0))
        F_ = V3((-0.86, -0.04, 0.50)).normalized()                 # the arm comes from below, not out of your eye
        me = B.grip(G - F_ * 0.066 + V3((0, 0.030, 0)) + V3((0.40, 0.02, -0.16)) * (1 - k), F_, V3((0, -1, 0)))
        curl, thumb = [0.14 + (q_ - 0.14) * c_ for q_ in (0.70, 0.73, 0.77, 0.81)], 0.10 + 0.80 * c_
        st.tongs.set(0.0, 0.25)
    elif w in ("pass", "takes"):
        k = ruin(T, t)
        tg = TG(T, t)
        me = B.grip(tg @ V3((-0.020, 0, 0)) - V3((-0.62, 0.70, 0.30)).normalized() * 0.066 + V3((0.30, 0.45, -0.80)).normalized() * 0.032, V3((-0.62, 0.70, 0.30)), V3((-0.30, -0.45, 0.80)))
        curl, thumb = [0.70, 0.73, 0.77, 0.81], 0.90
        st.tongs.set(round(k, 3), 0.02 + 0.5 * ease(t, T("b2+0.30"), T("b2+0.45")))
        if comb is None:
            comb = CM(T, t)
    elif w == "ruin":
        a = 0.16 * S((t - t0) * 1.5) + 0.9 - 0.9 * ease(t, t0, T("left"))
        tg = tr((X - 1.92, -0.40, 0.90 + 0.01 * S(t * 2))) @ rot(a, 4, "Z") @ Matrix(((0, -1, 0), (0, 0, -1), (1, 0, 0))).to_4x4()
        R3 = tg.to_3x3()
        me = B.grip(tg @ V3((-0.020, 0, 0)) - R3 @ V3((0.10, 1, 0)) * 0.066 - R3 @ V3((0, 0, 1)) * 0.030, R3 @ V3((0.10, 1, 0)), R3 @ V3((0, 0, 1)))
        curl, thumb = [0.70, 0.73, 0.77, 0.81], 0.90
        st.tongs.set(1.0, 0.5)
    elif w == "lock":
        b_ = 0.105 * ease(t, T("lock+0.10"), T("lock+0.62"))
        kn = V3((X + E.DOOR[0] + E.DOOR[1] - 0.351 + b_, E.HD + 0.096, st.room.bz))
        k = ease(t, t0 - 0.35, T("lock+0.05"))
        F_ = V3((0.12, 0.90, 0.42)).normalized()
        me = B.grip(kn - F_ * 0.072 + V3((-0.016, -0.012, 0.030)) + V3((-0.05, -0.14, -0.05)) * (1 - k), F_, V3((0.62, 0.32, -0.72)))
        curl, thumb = [0.34 + 0.10 * k, 0.38 + 0.10 * k, 0.42 + 0.10 * k, 0.46 + 0.10 * k], 0.45
    elif w == "stay":
        M = st.room.CH @ tr((0, 0.03, 0.455))
        R3 = M.to_3x3()
        k = ease(t, t0 - 0.2, T("stay+0.55"))
        F_ = (R3 @ V3((-0.62, -0.62, -0.10))).normalized()
        me = B.grip(M @ V3((0.300, -0.185, 0.310)) + V3((0.10, -0.10, 0.10)) * (1 - k), F_, R3 @ V3((0, 0, -1)))
        curl, thumb = [0.20, 0.22, 0.25, 0.30], 0.20
    elif w == "leave":
        W0, _ = reach(REST, (-0.30, -0.35, -0.89), (-0.217, 0.665, -0.383))
        dn, op, aw = ease(t, t0 - 0.2, T("never+1.15")), ease(t, T("never+1.35"), T("never+1.75")), ease(t, T("never+1.70"), T("never+2.70"))
        bh = tr(V3((0.05, 0.12, 0.34)) * (1 - dn) + V3((0.14, 0.18, 0.50)) * aw) @ W0
        c_ = 1 - op
        bcurl = [0.18 + (q_ - 0.18) * c_ for q_ in bcurl]
        comb = bh @ W0.inverted() @ REST if op <= 0 else REST
    elif w in ("hook", "passby"):
        comb = REST
    elif w == "gone":
        comb = ("ban", 0)
    elif w == "drop":
        v = t - T(DROP) - 0.30
        z = max(0.0, 0.42 * (1 - min(1, max(0, v) / 0.22) ** 2)) + 0.030 * abs(S(PI * min(1, max(0, (v - 0.22) / 0.16)))) * (v > 0.22)
        q = min(1, max(0, v) / 0.22)
        comb = tr((0, 0, z)) @ REST @ rot(1.1 * (1 - q), 4, "X") @ rot(0.5 * (1 - q), 4, "Y")
    if w not in ("pass", "takes", "ruin", "tongs"):
        st.tongs.set(0.0, 0.25)
    st.me.set(curl, thumb), st.bh.set(bcurl, 0.10 + 0.70 * (bcurl[0] - 0.18) / 0.44)
    st.me.place(me), st.bh.place(bh)
    st.tongs.root.matrix_world = tg if tg is not None else (HANG(st) if inn and w in ("asleep", "ask2", "stay") else B.FAR)
    H1 = tr((0.060, -0.026, 0.060))
    if comb == "me":
        cm = me @ HC
    elif comb == "bh":
        cm = bh @ HC
    elif isinstance(comb, tuple):
        st.sc.view_layers[0].update()
        cm = st.ban.hands[comb[1]].root.matrix_world @ (H1 if w != "gone" else HC)
        if w == "gone" and t > T(DROP):
            v = t - T(DROP)
            cm = tr((0, 0, -4.9 * v * v)) @ cm
    else:
        cm = comb if comb is not None else B.FAR
    st.comb.matrix_world = cm
    # ---- silver catches the moon
    pulse = {"hook": T("comb+0.05"), "pretty": T("silver+0.12"), "drop": T(DROP) + 0.75, "passby": T("everybody+0.55"), "leave": T("leftit+0.35")}.get(w)
    k = 0.0
    if pulse is not None:
        k = (0.40 if w == "pretty" else 0.58) * math.exp(-((t - pulse) / 0.20) ** 2)
        if w == "passby":
            k += 0.16 * ease(t, T("nobody+1.6"), T("everybody"))
        if w == "hook":
            k += 0.45 * math.exp(-((t - 2.45) / 0.22) ** 2)
    P = cm @ V3((0.012, 0, 0.020))
    st.glint(P + (cam - P).normalized() * 0.02, cam, 0.085 if w != "passby" else 0.16, k)


def np_clip(a):
    import numpy as np
    return np.clip(a, 0, None)


def reach(at, fingers, palm):
    """A hand round something that lies at a place: its matrix."""
    import bengal as B
    from mathutils import Vector
    F, P = Vector(fingers).normalized(), Vector(palm)
    P = (P - F * P.dot(F)).normalized()
    return B.grip(at.translation - F * 0.066 - P * 0.030, F, P), None


def mixm(a, b, k):
    """Between two places of a hand."""
    from mathutils import Matrix
    la, qa, _ = a.decompose()
    lb, qb, _ = b.decompose()
    return Matrix.Translation(la.lerp(lb, k)) @ qa.slerp(qb, k).to_matrix().to_4x4()


def MY(T, t, w):
    """Your wrist and where your fingers point while you hold the comb out."""
    from mathutils import Vector
    k = ease(t, T("wants+0.05"), T("wants+0.95")) if w == "ask1" else 1.0
    o = ease(t, T("w1+0.05"), T("got1-0.35")) if w != "ask1" else 0.0
    g = ease(t, T("got1+0.10"), T("got1+0.55")) if w == "grab" else 0.0
    j = math.exp(-max(0, t - T("got1+0.06")) * 5) * math.sin(max(0, t - T("got1+0.06")) * 34) * 0.018 * (w == "grab")
    a = Vector((WX + 0.085, 1.44, 1.215)) - Vector((-0.03, 0.10, 0.36)) * (1 - k)
    p = a + Vector((-0.01, 0.62, -0.02)) * o + Vector((-0.03, 0.15, 0.06)) * g + Vector((j, 0, 0.6 * j))
    if w == "ask1":
        p += Vector((0.003 * math.sin(t * 1.3), 0, 0.004 * math.sin(t * 1.7)))
    return p, Vector((-0.05, 0.30 + 0.50 * o, 0.94 - 0.32 * o)).normalized()


def TG(T, t):
    """The tongs in your hand, held out through the window. They are nearly pulled out of it."""
    from mathutils import Matrix, Vector
    o = ease(t, T("pass-0.40"), T("b1_e-0.05"))
    a, b = T("b2+0.95"), T("b2_e+1.05")
    j = 0.014 * math.sin(t * 47) * ease(t, a, a + 0.1) * (1 - ease(t, b - 0.2, b))
    pull = 0.07 * ease(t, a, a + 0.25) * (1 - ease(t, b, b + 0.35)) - 0.28 * ease(t, T("b2_e+1.10"), T("b2_e+1.75"))
    ax = Vector((0, 0.92, 0.39)).normalized()
    root = Vector((WX + 0.03 + j, 1.30 + 0.41 * o + pull, 1.00 - 0.10 * (1 - o) + 0.6 * j))
    z = Vector((0, -0.39, 0.92)).normalized()
    y = z.cross(ax)
    return Matrix.Translation(root) @ Matrix((ax, y, z)).transposed().to_4x4()


def TIP(T, t):
    from mathutils import Vector
    return TG(T, t) @ Vector((0.588, 0, 0))


def ruin(T, t):
    return ease(t, T("b2+1.02"), T("b2_e+0.95"))


def CM(T, t):
    """The comb between the tips: its flat side up to you, teeth to her."""
    from mathutils import Matrix, Vector
    M = TG(T, t)
    R = Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0))).to_4x4()    # comb X -> -Y, comb Y -> +Z, comb Z (its back) -> -X
    return M @ Matrix.Translation(Vector((0.592 + 0.004, 0, 0))) @ R @ Matrix.Translation((0, 0, -0.012))


def COMBP(T, t):
    from mathutils import Vector
    return CM(T, min(t, T("b2+0.42"))) @ Vector((0, 0, -0.01))


def HANG(st):
    from mathutils import Matrix, Vector
    return Matrix.Translation(st.room.hook + Vector((0.020, 0, -0.112))) @ Matrix(((0, -1, 0), (0, 0, 1), (-1, 0, 0))).to_4x4()


def focus(st, f):
    from mathutils import Vector
    w, *_ = shot(st.T, f["t"])
    c, T, t = f["cam"].translation, st.T, f["t"]
    P = {"hook": (0.10, 2.30, 0.06), "drop": (0.10, 2.30, 0.06), "pick": (0.10, 2.30, 0.10), "leave": (0.10, 2.30, 0.08), "cottage": (3.2, 23.4, 1.6), "behind": (3.0, 23.6, 2.4), "asleep": (X - 1.3, 0.5, 1.2), "ask2": (X - 1.2, 0.6, 1.1),
         "stay": (X - 1.27, 0.45, 1.05), "crack": (X - 1.15, 0.4, 2.1), "turn": (X - 0.45, 2.3, 1.3), "tongs": (X - 2.35, -0.92, 1.0), "ruin": (X - 1.92, -0.40, 1.1), "combing": (X - 0.28, 4.15, 1.3), "lock": (X + 1.5, 2.0, 1.1),
         "out": (*SHE, 1.4), "scare": (SHE[0], SHE[1] + 0.05, 1.42), "gone": (0, c.y + 2.0, 1.1)}.get(w)
    if w == "pretty":
        return 0.335 + 5.0 * ease(t, T("took"), T("took+0.5"))
    if w == "passby":
        k = ease(t, T("nobody+1.2"), T("nobody+1.8"))
        return max(0.3, (Vector((-1.2, -2.4, 1.4)) - c).length * (1 - k) + (Vector((0.10, 2.30, 0.06)) - c).length * k)
    if w == "ask1":                                            # both of them matter: the comb in your hand and her
        return 1.40
    if P is None:
        P = (WX, 2.76, 1.45)
    return max(0.22, (Vector(P) - c).length)


def movers(st):
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    mesh = lambda *r: [o for q in r for o in fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    out = {k: [o for o in g.parts() if not o.name.startswith(("ban_hair", "gf_hair"))] for k, g in (("ban", st.ban), ("gf", st.gf), ("gw", st.gw))}
    out.update(me=mesh(st.me.root), bh=mesh(st.bh.root), comb=mesh(st.comb), tongs=mesh(st.tongs.root))
    return out, ("e_tufts", "e_near", "e_dews", "e_ground", "e_lane", "e_yardp", "e_pebbles", "e_mist", "b_mist", "ban_hair", "gf_hair", "e_smoke", "cot_dust", "cot_debris", "cot_straw", "e_grit", "e_glint", "e_halo", "e_moon", "room_yard", "room_tufts", "room_hill", "e_hill", "e_flame", "flamet")


HOOK = look((0.03, 1.90, 0.235), (0.13, 2.95, 0.135), 23)
ASK1 = look((WX + 0.03, 0.76, 1.53), (WX, 2.60, 1.19), 29)
ASK2 = look((X + 0.12, -1.52, 1.46), (X - 0.94, 0.95, 1.36), 21)
OUT = (1.22, 21.05, 1.52)


EP = dict(
    slug="banshee", look="peat", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True,
    black=[("got1+1.05", "rw1"), ("got2+1.10", "rw2")], mute=[("got1+1.30", "rw1"), ("got2+1.45", "rw2")],
    camera=[
        (0, *HOOK), ("a2-0.30", *look((0.05, 1.98, 0.215), (0.12, 2.60, 0.075), 27)),
        ("a2-0.30", *look((-0.08, 1.74, 0.62), (0.12, 2.32, 0.09), 27, "cut")), ("silver-0.22", *look((-0.04, 1.72, 0.66), (0.11, 2.30, 0.20), 28)),
        ("silver-0.22", *look((0.05, 0.30, 1.50), (-0.05, 6.0, 1.10), 27, "cut")), ("took", *look((0.05, 0.40, 1.50), (0.0, 7.0, 1.15), 28)), ("a3-0.35", *look((0.0, 1.55, 1.50), (0.6, 14.0, 1.45), 28)),
        ("a3-0.35", *look((-0.75, 15.6, 1.55), (2.7, 25.0, 2.30), 24, "cut")), ("asleep-0.35", *look((-0.45, 17.2, 1.55), (2.9, 25.0, 2.25), 25)),
        ("asleep-0.35", *look((X - 0.78, -1.10, 1.34), (X - 1.26, 0.62, 1.14), 29, "cut")), ("a4-0.50", *look((X - 0.90, -0.72, 1.30), (X - 1.28, 0.62, 1.16), 31)),
        ("a4-0.50", *look((X - 0.22, -0.70, 1.48), (X - 0.44, 2.4, 1.32), 28, "cut")), ("a5-0.30", *look((X - 0.36, 0.20, 1.47), (X - 0.44, 2.4, 1.30), 30)),
        ("a5-0.30", *look((WX + 0.02, 0.62, 1.50), (WX, 2.7, 1.20), 29, "cut")), ("wants-0.26", *look((WX + 0.02, 0.96, 1.49), (WX, 2.7, 1.27), 31)),
        ("wants-0.26", *look((WX + 0.03, 0.58, 1.53), (WX, 2.60, 1.17), 28, "cut")), ("c1", *ASK1), ("w1", *ASK1),
        ("w1", *look((WX + 0.03, 0.78, 1.53), (WX, 2.60, 1.20), 29)), ("got1-0.02", *look((WX + 0.03, 1.12, 1.52), (WX - 0.01, 2.70, 1.27), 30)), ("got1+0.30", *look((WX + 0.01, 1.34, 1.50), (WX, 2.75, 1.33), 30)), ("rw1", *look((WX, 1.74, 1.49), (WX, 2.70, 1.42), 33)),
        ("rw1", "@c1", "cut"), ("b1-0.15", "@c1"),
        ("b1-0.15", *look((X - 1.42, -1.02, 1.34), (X - 2.40, -0.78, 0.98), 25, "cut")), ("tongs+0.3", *look((X - 1.46, -1.00, 1.34), (X - 2.38, -0.80, 1.00), 26)), ("pass-0.40", *look((X - 1.30, -0.96, 1.38), (X - 2.20, -0.72, 1.02), 26)),
        ("pass-0.40", *look((WX + 0.16, 0.92, 1.60), (WX - 0.01, 2.60, 1.20), 29, "cut")), ("b2-0.15", *look((WX + 0.16, 1.04, 1.59), (WX - 0.01, 2.60, 1.21), 30)),
        ("b2-0.15", *look((WX + 0.19, 1.22, 1.56), (WX - 0.02, 2.58, 1.21), 30, "cut")), ("b2+1.0", *look((WX + 0.19, 1.26, 1.56), (WX - 0.01, 2.58, 1.27), 32)), ("b2+1.3", *look((WX + 0.18, 1.33, 1.55), (WX + 0.02, 2.58, 1.27), 32)), ("b3-0.30", *look((WX + 0.18, 1.14, 1.55), (WX, 2.60, 1.29), 31)),
        ("b3-0.30", *look((X - 1.12, -0.44, 1.30), (X - 2.10, -0.46, 1.08), 30, "cut")), ("b4-0.30", *look((X - 1.24, -0.44, 1.30), (X - 2.10, -0.47, 1.10), 32)),
        ("b4-0.30", *look((X - 0.44, 1.30, 1.50), (X - 0.36, 4.2, 1.10), 30, "cut")), ("b5-0.30", *look((X - 0.42, 1.72, 1.49), (X - 0.34, 4.2, 1.14), 33)),
        ("b5-0.30", *look((WX + 0.06, 1.86, 1.50), (WX, 2.78, 1.42), 36, "cut")), ("somebody-0.25", *look((WX + 0.05, 1.94, 1.50), (WX, 2.78, 1.43), 38)),
        ("somebody-0.25", *look((X - 0.62, -1.05, 1.36), (X - 1.24, 0.62, 1.20), 27, "cut")), ("b5_e+0.45", *ASK2), ("c2", *ASK2), ("w2", *ASK2),
        ("w2", *look((X + 1.22, 1.12, 1.36), (X + 1.50, 2.08, 1.11), 30, "cut")), ("stay-0.12", *look((X + 1.26, 1.20, 1.34), (X + 1.52, 2.08, 1.11), 31)),
        ("stay-0.12", *look((X - 0.72, -0.62, 1.30), (X - 1.24, 0.52, 1.02), 30, "cut")), ("got2", *look((X - 0.80, -0.46, 1.27), (X - 1.26, 0.52, 1.08), 32)),
        ("got2", *look((X - 0.80, -0.42, 1.30), (X - 1.15, 0.42, 2.20), 21, "cut")), ("got2+0.55", *look((X - 0.80, -0.46, 1.27), (X - 1.15, 0.40, 2.14), 20)), ("rw2", *look((X - 0.78, -0.62, 1.12), (X - 1.15, 0.30, 1.95), 19)),
        ("rw2", "@c2", "cut"), ("d1-0.15", "@c2"),
        ("d1-0.15", *look((2.20, 23.05, 1.52), (*SHE, 1.34), 25, "cut")), ("d2-0.32", *look(OUT, (*SHE, 1.36), 27)),
        ("d2-0.32", *look((-0.15, 17.35, 1.55), (2.7, 25.0, 2.35), 22, "cut")), ("roof-0.45", *look((-0.15, 17.35, 1.55), (2.8, 25.0, 2.45), 22)), ("d3-0.35", *look((-0.30, 17.0, 1.55), (2.7, 25.0, 2.45), 22)),
        ("d3-0.35", *look((1.02, 20.55, 1.50), (*SHE, 1.41), 40, "cut")), ("d4-0.35", *look((0.92, 20.38, 1.49), (*SHE, 1.42), 43)),
        ("d4-0.35", *look((-0.22, 1.86, 0.30), (0.14, 2.42, 0.13), 26, "cut")), ("leftit", *look((-0.17, 1.88, 0.27), (0.14, 2.42, 0.12), 27)), ("nobody-0.33", *look((-0.10, 1.90, 0.25), (0.13, 2.60, 0.13), 26)),
        ("nobody-0.33", *look((0.42, -5.10, 1.52), (-1.05, -2.4, 1.32), 27, "cut")), ("nobody+0.6", *look((0.36, -4.25, 1.52), (-1.10, -2.4, 1.36), 27)), ("nobody+1.15", *look((0.32, -3.40, 1.52), (-0.35, -0.6, 1.25), 26)), ("everybody", *look((0.22, -1.2, 1.50), (0.10, 2.1, 0.45), 27)),
        ("everybody+0.75", *look((0.10, 0.75, 1.20), (0.10, 2.32, 0.10), 30)), ("d5-0.35", *look((0.08, 1.40, 0.82), (0.10, 2.34, 0.06), 34)),
        ("d5-0.35", *look((0.42, -2.10, 1.18), (-0.02, 1.2, 1.02), 27, "cut")), (DROP + "+0.23", *look((0.34, 0.35, 1.05), (0.0, 3.2, 0.80), 27)),
        (DROP + "+0.23", *HOOK, "cut"), ("end", *HOOK),
    ],
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="HAND IT TO HER", b="USE THE TONGS", wrong="a", rewind="rw1", again="b1-0.15"),
             dict(id="c2", title="WHAT DO YOU DO?", a="LOCK THE DOOR", b="GO OUT TO HER", wrong="a", rewind="rw2", again="d1-0.15")],
    mix=[
        ("night_road", 0, "a3-0.35", 0.50, dict(fade=0.10)), ("comb_pick", "a2+0.25", "a2+1.5", 0.60, dict(loop=False, fadein=0.01)), ("walk_leaves", "took-0.05", "a3-0.35", 0.30, dict(fade=0.1)),
        ("night_road", "a3-0.35", "asleep-0.35", 0.45, dict(fade=0.15, start=2.0)), ("hearth", "asleep-0.35", "outside+0.45", 0.40, dict(fade=0.3)), ("old_sleep", "asleep-0.30", "a4-0.55", 0.55, dict(loop=False)),
        ("keen_far", "a4-1.20", "a5-0.10", 0.70, dict(loop=False, fadein=0.25, fade=0.4, lp=1800)), ("window_open", "outside+0.15", "a5+0.6", 0.58, dict(loop=False, fadein=0.02)), ("lamp_out", "outside+0.36", "a5+0.3", 0.45, dict(loop=False, fadein=0.01)),
        ("keen_near", "a5-0.30", "w1", 0.42, dict(fade=0.05, fadein=0.3)), ("night_road", "a5-0.30", "w1", 0.30, dict(fade=0.1)), ("hearth", "a5-0.30", "got1", 0.20, dict(fade=0.05)),
        ("keen_near", "w1", "isnt-0.15", 0.45, dict(fade=0.15, start=1.0)), ("breath_in", "isnt+0.55", "got1+0.02", 0.45, dict(loop=False, fadein=0.05)), ("keen_far", "got1+0.02", "rw1", 1.35, dict(loop=False, fadein=0.004, start=1.2)), ("latch_door", "got1-0.02", "rw1", 0.50, dict(loop=False, fadein=0.004)),
        ("hearth", "b1-0.15", "pass-0.40", 0.50, dict(fade=0.1)), ("keen_near", "b1-0.15", "pass-0.40", 0.16, dict(fade=0.1, lp=900)), ("tongs_take", "tongs-0.10", "pass-0.3", 0.80, dict(loop=False, fadein=0.005)),
        ("keen_near", "pass-0.40", "b2+0.9", 0.42, dict(fade=0.2, start=2.0)), ("night_road", "pass-0.40", "b3-0.30", 0.28, dict(fade=0.1)), ("comb_pick", "b2+0.10", "b2+1.0", 0.40, dict(loop=False, fadein=0.01, start=0.3)),
        ("tongs_twist", "b2+0.92", "b3-0.10", 1.15, dict(loop=False, fadein=0.004)), ("latch_door", "b2+0.92", "b2+1.8", 0.40, dict(loop=False, fadein=0.004)),
        ("hearth", "b3-0.30", "b4-0.30", 0.50, dict(fade=0.1)), ("tongs_take", "b3-0.10", "b3+1.0", 0.35, dict(loop=False, start=0.1, rate=0.9)),
        ("comb_hair", "b4-0.25", "b5-0.3", 0.60, dict(fade=0.1)), ("keen_near", "b4-0.30", "somebody-0.25", 0.44, dict(fade=0.1, start=1.5)), ("night_road", "b4-0.30", "somebody-0.25", 0.30, dict(fade=0.1, start=3.0)),
        ("hearth", "somebody-0.25", "w2", 0.44, dict(fade=0.05)), ("old_sleep", "somebody-0.20", "w2", 0.42, dict(fade=0.05)), ("keen_near", "somebody-0.25", "w2", 0.18, dict(fade=0.05, lp=900)), ("beam_crack", "somebody+0.70", "c2-0.05", 0.16, dict(loop=False, fadein=0.05, lp=1400)),
        ("iron_bolt", "lock+0.10", "lock+1.6", 0.90, dict(loop=False, fadein=0.01)), ("hearth", "w2", "got2", 0.42, dict(fade=0.05)), ("keen_near", "w2", "stops+0.02", 0.24, dict(fade=0.04, lp=1000)), ("old_sleep", "stay", "stops+0.9", 0.40, dict(fade=0.2)),
        ("beam_crack", "got2+0.16", "rw2", 1.40, dict(loop=False, fadein=0.003)), ("roof_fall", "got2+0.62", "rw2", 1.10, dict(loop=False, fadein=0.01)),
        ("latch_door", "d1-0.12", "d1+1.2", 0.60, dict(loop=False, fadein=0.01)), ("night_road", "d1-0.15", "d2-0.32", 0.42, dict(fade=0.1)), ("walk_leaves", "d1+0.25", "d2-0.45", 0.36, dict(fade=0.2)), ("keen_near", "d1-0.15", "d2-0.32", 0.34, dict(fade=0.15, start=0.5)),
        ("night_road", "d2-0.32", "d4-0.35", 0.36, dict(fade=0.2, start=2.0)), ("beam_crack", "roof-0.62", "roof+1.2", 0.85, dict(loop=False, fadein=0.004)), ("roof_fall", "roof-0.18", "d3+2.2", 1.12, dict(loop=False, fadein=0.01, fade=1.0)),
        ("night_road", "d4-0.35", "d5-0.35", 0.46, dict(fade=0.1)), ("comb_pick", "never+1.10", "never+2.2", 0.45, dict(loop=False, fadein=0.01)), ("keen_near", "nobody-0.33", "nobody+1.7", 0.55, dict(fade=0.7, start=1.0)), ("walk_leaves", "nobody-0.33", "everybody+0.55", 0.34, dict(fade=0.3)),
        ("night_road", "d5-0.35", "end", 0.50, dict(fade=0.03, start=1.0)), ("walk_leaves", "d5-0.30", DROP + "+0.2", 0.24, dict(fade=0.1)), ("comb_pick", DROP + "+0.42", DROP + "+1.6", 0.70, dict(loop=False, fadein=0.004, start=0.25)),
    ],
    sound=dict(drone=[(0, 0.6), ("a2", 0.4), ("a3", 0.3), ("a4-1.0", 0.8), ("outside", 1.1), ("woman", 1.0), ("c1", 0.9), ("w1", 0.7), ("isnt", 1.3), ("got1", 1.8), ("rw1", 0.1), ("b1", 0.4), ("pass", 0.7), ("b2", 1.0), ("b2+0.95", 1.6), ("b3", 0.7), ("b4", 0.6), ("b5", 0.7), ("somebody", 1.0),
                      ("c2", 0.9), ("w2", 0.5), ("stops", 0.10), ("got2-0.1", 0.10), ("got2+0.2", 1.8), ("rw2", 0.1), ("d1", 0.5), ("d2", 0.6), ("roof-0.4", 1.6), ("d3", 0.4), ("d3+0.5", 0.2), ("d4", 0.3), ("nobody", 0.5), ("everybody", 0.7), ("d5", 0.5), ("end", 0.6)],
               booms=[("woman-0.05", 0.40), ("isnt+0.10", 0.34), ("b2+0.95", 0.45), ("wont-0.05", 0.36), ("roof-0.10", 0.62), ("never-0.05", 0.30), ("go+0.75", 0.30)], heart=[("c1", "c1_e"), ("c2", "c2_e"), ("stops+0.3", "got2")], sting=[]),
    say=[
        dict(id="a1", text="If you find a comb on the road at night... don't pick it up.", pre=0.15, post=0.6, marks={"comb": "comb", "dont": "don't"}),
        dict(id="a2", text="You didn't know that. It was silver, and it was pretty. So you took it home.", post=0.6, marks={"silver": "silver", "took": "took"}),
        dict(id="a3", text="Home is your grandfather's cottage, in Ireland. He's asleep by the fire.", post=1.1, marks={"cottage": "cottage", "asleep": "asleep"}),
        dict(id="a4", text="And then somebody starts crying. Right outside.", pre=1.2, post=1.0, marks={"crying": "crying", "outside": "outside"}),
        dict(id="a5", text="There's a woman at the window. And she wants her comb back.", post=0.9, marks={"woman": "woman", "wants": "wants"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You hold it out to her. But she isn't looking at the comb.", post=0.5, marks={"hold1": "hold", "isnt": "isn't"}),
        dict(id="got1", hold=1.9),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="So you take the iron tongs from the fireplace. And you pass it out to her with those.", pre=1.7, post=0.4, marks={"take": "take", "tongs": "tongs", "pass": "pass"}),
        dict(id="b2", text="She takes it.", post=2.0),
        dict(id="b3", text="And this... is what's left of the tongs.", post=1.0, marks={"left": "left"}),
        dict(id="b4", text="So she has her comb. But she's still crying.", post=0.7, marks={"still": "still"}),
        dict(id="b5", text="A banshee only cries for one reason. Somebody in this house won't live till morning.", post=0.9, marks={"reason": "reason", "somebody": "somebody", "wont": "won't"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You lock the door, and you stay close to him. And the crying stops.", post=1.3, marks={"lock": "lock", "stay": "stay", "stops": "stops"}),
        dict(id="got2", hold=1.9),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="So you take your grandfather by the arm, and you walk out. Right up to her.", pre=1.7, post=0.7, marks={"walk": "walk", "right": "right"}),
        dict(id="d2", text="And behind you... the whole roof comes down.", post=1.6, marks={"behind": "behind", "roof": "roof"}),
        dict(id="d3", text="She wasn't trying to scare you. She was trying to get you out.", post=0.7, marks={"scare": "scare", "get": "get"}),
        dict(id="d4", text="And she never lost that comb. She left it for you. Nobody stops for crying... but everybody stops for silver.", post=0.7, marks={"never": "never", "leftit": "left", "nobody": "nobody", "everybody": "everybody"}),
        dict(id="d5", text="So if you ever do find one... go home. And wake everybody up.", post=1.3, marks={"find": "find", "go": "go", "wake": "wake"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
