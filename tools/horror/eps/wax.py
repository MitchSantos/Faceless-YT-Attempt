"""EP58, told: the Santa Compaña of Galicia. Somebody alive walks in front of the dead with a cross, and does not know it in the morning.
Warm is only wax and what burns on it. The dead are never seen, only their candles; standing water shows them. World: tools/horror/aldea.py."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

HX, YX, KX, GX, LX = 80.0, 120.0, 40.0, 160.0, 240.0            # the same places as in aldea.py
DX = 0.42                                                       # the door in both halls
EYE = (HX + 0.66, -4.40, 1.42)                                  # where the phone stands
STILL = [("c1-0.10", "d1-0.15")]


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            k = ease(t, a, b)
            return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return keys[-1][1]


SHOTS = (("0", "a2-0.12", "hook"), ("a2-0.12", "b1-0.15", "palm"), ("b1-0.15", "b2-0.15", "boots"), ("b2-0.15", "b3-0.15", "bake"), ("b3-0.15", "c1-0.10", "phone"),
         ("c1-0.10", "c2-0.15", "stairs"), ("c2-0.15", "c3-0.15", "door"), ("c3-0.15", "c4-0.10", "take"), ("c4-0.10", "d1-0.15", "go"),
         ("d1-0.15", "d2-0.15", "lane"), ("d2-0.15", "d3-0.15", "smell"), ("d3-0.15", "own-0.20", "front"), ("own-0.20", "d4-0.15", "pud"), ("d4-0.15", "e1-0.15", "offer"),
         ("e1-0.15", "e2-0.15", "write"), ("e2-0.15", "e3-0.15", "read"), ("e3-0.15", "e4-0.15", "shake"), ("e4-0.15", "f1-0.15", "dark"),
         ("f1-0.15", "f2-0.15", "write2"), ("f2-0.15", "f3-0.20", "you"), ("f3-0.20", "f4-0.25", "give"), ("f4-0.25", "end", "thanks"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T("end")


def steps():
    """His footholds from the dark at the top of the stairs to the phone (x, y, z, heading)."""
    P = []
    for k in range(8, -2, -1):
        P.append((-0.60, -1.88 + 0.265 * k, 0.185 * (k + 1), 0.0))
    for x, y, a in ((-0.46, -2.48, 0.22), (-0.20, -2.76, 0.40), (0.06, -3.00, 0.44), (0.28, -3.20, 0.36), (0.34, -3.26, 0.30)):
        P.append((x, y, 0.0, a))
    out = []
    for i, (x, y, z, a) in enumerate(P):
        s = -1 if i % 2 == 0 else 1                             # his right foot is at his own -X
        out.append((HX + x + s * 0.080 * math.cos(a), y + s * 0.080 * math.sin(a), z, a))
    return out


def build(st):
    import bpy
    import birch as BI
    import aldea as M
    import nstage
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
    nt = sc.world.node_tree                                     # the sky as I see it (and as the water shows it), and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    nt.links.new(mx.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    G = M.B.grip
    st.bed, st.bak, st.hall, st.far, st.lane, st.por = M.Bedroom(m), M.Bakery(m), M.Hall(m, HX, "old"), M.Hall(m, YX, "new"), M.Lane(m, random.Random(4)), M.Porta(m)
    st.led, st.mob, st.osd = M.Ledge(m, (HX + 0.60, -3.70, 1.16)), M.Mobile(m, M.picture("w_pic", "wax_phone.jpg", 0.85)), M.Osd(m)
    st.row = M.Row(m, 26, 7)
    st.cr, st.x, st.dead, st.ve, st.sp = M.Cross(m), M.Xan(m), M.Dead(m, 6), M.Vecina(m, "ve"), M.Spoons(m)
    # my hands: with wax on the back, with wax in the palm, to write with, in a coat; the baker's; and yours
    st.h = {}
    for s, k in ((-1, "l"), (1, "r")):
        h = st.h["b" + k] = M.myhand("wb" + k, m, s)
        h.set((0.30, 0.26, 0.28, 0.36), 0.30)
        M.waxed(h, m, "wx1" + k, [(1, ((-0.030 * s, 0.062), (-0.026 * s, 0.100), (-0.031 * s, 0.150), (-0.030 * s, 0.188)), 0.0085, 0.0052), (1, ((0.004 * s, 0.040), (0.006 * s, 0.090), (0.004 * s, 0.126)), 0.0080, 0.0050),
                                  (1, ((0.028 * s, 0.070), (0.030 * s, 0.118), (0.031 * s, 0.160)), 0.0072, 0.0046), (1, ((-0.040 * s, 0.076), (-0.010 * s, 0.082), (0.036 * s, 0.074)), 0.0125, 0.0048),
                                  (1, ((-0.012 * s, 0.030), (-0.016 * s, -0.030)), 0.0070, 0.0044)], 3 + s)
        h = st.h["p" + k] = M.myhand("wp" + k, m, s)
        h.set((0.34, 0.30, 0.32, 0.40), 0.30)
        M.waxed(h, m, "wx2" + k, [(-1, ((-0.045 * s, 0.060), (0.000, 0.066), (0.042 * s, 0.058)), 0.0150, 0.0056), (-1, ((-0.012 * s, 0.050), (-0.010 * s, 0.010), (-0.012 * s, -0.045)), 0.0070, 0.0046),
                                  (-1, ((0.022 * s, 0.050), (0.020 * s, 0.020)), 0.0062, 0.0044)], 5 + s)
    L = st.h["arm"] = M.myhand("wal", m, -1, bare=0.235)
    L.set((0.45, 0.42, 0.44, 0.50), 0.35)
    st.ink = [M.Ink(L, m, [("GIVE IT AWAY", -0.268, 0.62, 0.0225)]), M.Ink(L, m, [("THEY ALL SAY", -0.268, 0.10, 0.0190), ("I ALREADY HAVE ONE", -0.268, -0.38, 0.0190)]), M.Ink(L, m, [("THEN GO FARTHER", -0.268, -0.90, 0.0225)])]
    st.drip = [M.waxed(L, m, "wx3", [(-1, ((0.010, 0.020), (0.008, -0.010), (0.009, -0.034)), 0.0060, 0.0044), (-1, ((-0.016, 0.030), (-0.014, -0.012)), 0.0052, 0.0040), (-1, ((-0.030, 0.050), (0.004, 0.056), (0.030, 0.052)), 0.012, 0.0050)], 4)]
    st.h["pen"], st.h["coat"] = M.myhand("war", m, 1), M.myhand("wco", m, 1, sleeve="loden")
    st.h["baker"], st.h["you"] = M.myhand("wba", m, 1, sleeve="white_", skin="hands_", nail="handn"), M.myhand("wyo", m, -1, sleeve="pyjs", skin="hands_", nail="handn")
    st.pen = M.lathe("wpen", [(0.0001, 0.0), (0.0009, 0.002), (0.0032, 0.018), (0.0040, 0.030), (0.0040, 0.125), (0.0034, 0.140), (0.0001, 0.142)], m["penb"], None, n=24)
    st.way = steps()
    st.xobs = [o for o in st.x.parts() if o.type != "EMPTY"]
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.hero = V3((0, 0, 0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transparent_max_bounces = 40
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import bpy
    import birch as BI
    import aldea as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    M4 = f["cam"]
    CM, cam = M4.to_3x3(), tuple(M4.translation)
    at = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    row, h = st.row, st.h
    cold, pale, day = (0.60, 0.85, 0.95), (0.90, 0.96, 1.0), (0.80, 0.92, 1.0)
    # ------------------------------------------------ light
    vid = w in ("stairs", "door", "take", "go")
    lane = w in ("lane", "smell", "front", "pud", "dark")
    st.sky((0.055, 0.085, 0.095), (0.016, 0.028, 0.036), 1.0), BI.mist((0.050, 0.078, 0.086))
    d, en, hue, exp, amb = (0.35, 0.30, -0.85), 0.55, (0.62, 0.85, 0.95), 0.95, 1.5
    if w in ("hook", "palm", "boots"):
        st.sky((0.42, 0.50, 0.52), (0.30, 0.38, 0.42), 1.0), BI.mist((0.40, 0.48, 0.50))
        d, en, hue, exp, amb = (0.90, 0.15, -0.45), 0.9, (0.86, 0.95, 1.0), 0.35, 1.0
    elif w == "bake":
        en, exp, amb = 0.0, 0.35, 1.0
    elif w in ("write", "read", "write2"):
        en, exp, amb = 0.0, 0.45, 1.0
    elif vid or w == "phone":
        en, exp, amb = 0.45, 0.80, 1.2
    elif w in ("you", "give", "thanks"):
        en, exp, amb = 0.45, 0.80, 1.2
    elif w in ("offer", "shake"):
        en, exp, amb = 0.30, 0.80, 1.0
    elif w in ("lane", "dark", "smell"):
        exp = 1.15
    st.amb.default_value = amb
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = en, hue, 0.05
    st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = exp
    for k in range(4):
        fill(st, k, (0, 0, -300), (0, 0, -301), 1.0, 0.0, (1, 1, 1))
    # ------------------------------------------------ everything away, then what this shot needs
    for q in h.values():
        q.place()
    row.clear(), st.cr.set(), st.x.hide(), st.dead.hide(), st.ve.hide(), st.sp.set(), st.mob.set(), st.osd.set()
    st.pen.matrix_world = M.FAR
    st.bed.set(w in ("hook", "palm", "boots", "write", "read", "write2"), t, w == "boots"), st.bak.set(w == "bake"), st.led.set(w == "phone")
    st.hall.set(vid or w == "phone"), st.far.set(w in ("you", "give", "thanks")), st.por.set(w in ("offer", "shake"), 1.0), st.lane.set(lane, (0,) * 6, t)
    for k, q in enumerate(st.ink):
        q.show(0)
    fire = dict(t=t, cam=cam)
    x, g = st.x, st.x.g
    for o in st.xobs:                                           # in the puddle he is one of them
        o.visible_camera = o.visible_shadow = o.visible_diffuse = w != "pud"

    def carry(X, side=-0.35, fwd=-0.34, z=1.04, tilt=0.0, e=1.6, k=0, nod=0.03, sway=0.0, **kw):
        """He holds it in his right hand. X: where he stands. Returns the pose of that hand."""
        P = X @ V3((side, fwd, z))
        R = X.to_3x3().to_4x4() @ rot(tilt, 4, "Y") @ rot(sway, 4, "X")
        A = R.to_3x3() @ V3((0, 0, 1))
        st.cr.set(tr(P) @ R, row, k, e=e, **dict(fire, **kw))
        return M.fist(g.hands[0], P, A, X.to_3x3() @ V3((0.35, -0.94, 0)), g.hands[0].s)
    # ------------------------------------------------ morning: my hands
    if w in ("hook", "palm"):
        fill(st, 0, (-1.7, 0.8, 1.5), (0, 0.5, 0.9), 1.0, 34, day), fill(st, 1, (0.9, -0.3, 1.9), (0, 0.5, 0.9), 0.8, 5, pale)
        kk = "b" if w == "hook" else "p"
        up = 0.030 * ease(t, t0 - 0.4, t0 + 1.4) if w == "hook" else 0.0
        q = 0.10 * S(0.9 * u) if w == "hook" else 0.16 * S(1.1 * u + 0.3)
        for s, k in ((-1, "l"), (1, "r")):
            W_ = V3((s * (0.098 - 0.006 * u) * (1.0 if w == "hook" else 0.84), 0.300 + 0.02 * S(0.8 * u), (0.980 if w == "hook" else 1.010) + up + 0.006 * S(1.3 * u + s)))
            F = V3((-s * (0.12 + 0.05 * q), 0.80, 0.42 + 0.12 * q))
            n = V3((s * 0.10 * q, 0.48, -0.86)) if w == "hook" else V3((s * (0.12 + q), -0.50, 0.86))
            h[kk + k].place(G(W_, F, n))
    if w == "boots":
        fill(st, 0, (-1.7, 0.8, 1.6), (0.9, 1.9, 0.2), 1.0, 120, day), fill(st, 1, (1.9, 3.2, 2.3), (0.95, 1.8, 0.1), 0.8, 90, pale), fill(st, 2, (1.7, 0.7, 1.0), (0.95, 1.62, 0.2), 0.5, 14, pale)
    # ------------------------------------------------ the bakery
    if w == "bake":
        fill(st, 0, (KX - 1.4, -0.6, 2.3), (KX, 0.5, 1.0), 1.0, 60, pale), fill(st, 1, (KX + 1.0, 1.0, 2.4), (KX, 0.6, 1.0), 0.7, 22, pale)
        top = st.bak.TOP
        say, wt = T("thin"), T("wont")
        cy = path(t, (t0, 0.10), (t0 + 0.75, 0.30), (wt + 0.05, 0.30), (wt + 0.75, 0.115))
        ly = path(t, (say - 0.25, 0.50), (say + 0.65, 0.29))
        lx = path(t, (say - 0.25, 0.19), (say + 0.65, 0.02))
        st.bak.set(True, (lx, ly), (0.0, cy))
        out = ease(t, t0 + 0.80, t0 + 1.35)
        W_ = V3((KX + 0.052 + 0.10 * out, cy - 0.180 - 0.20 * out if t < wt else 0.120 - 0.20 * out, top + 0.086 + 0.05 * out))
        h["coat"].set((0.10 + 0.08 * out, 0.14 + 0.10 * out, 0.30 - 0.02 * out, 0.42 - 0.08 * out), 0.25)
        h["coat"].place(G(W_, V3((-0.26, 0.93, -0.30)), V3((-0.10, -0.30, -0.95))))
        come = ease(t, wt - 0.55, wt + 0.02)
        go = ease(t, wt + 0.85, say - 0.30) if say - 0.3 > wt + 0.9 else 0.0
        if t < say - 0.32:
            W_ = V3((KX - 0.055 - 0.05 * (1 - come) - 0.06 * go, cy + 0.185 + 0.40 * (1 - come) + 0.42 * go, top + 0.074 + 0.10 * (1 - come) + 0.08 * go))
            h["baker"].set((0.12, 0.14, 0.18, 0.28), 0.22)
            h["baker"].place(G(W_, V3((0.24, -0.93, -0.30)), V3((0.08, 0.30, -0.95))))
        else:                                                   # and then the bread too
            k = ease(t, say - 0.32, say - 0.18)
            W_ = V3((KX + lx - 0.03, ly + 0.212 + 0.10 * (1 - k), top + 0.088 + 0.02 * (1 - k)))
            h["baker"].set((0.10, 0.08, 0.10, 0.16), 0.30)
            h["baker"].place(G(W_, V3((0.05, -0.62, 0.78)), V3((0.0, -0.80, -0.60))))
    # ------------------------------------------------ the phone on the shelf
    if w == "phone":
        a = T("aim")
        k = ease(t, t0 - 0.3, a)
        p1 = st.led.at + V3((0, 0, 0.0005))
        R = rot(-0.22 - 0.10 * (1 - k), 4, "X") @ rot(0.25 * (1 - k), 4, "Y")
        P = p1 + V3((0.13, -0.10, 0.07)) * (1 - k)
        st.mob.set(tr(P) @ R, int(1.6 * t) % 2 == 0 and t > a)
        off = ease(t, a + 0.25, a + 0.95)
        E_ = tr(P) @ R @ V3((0.034, 0, 0.066)) + V3((0.16, -0.05, 0.03)) * off
        h["pen"].set((0.52, 0.62, 0.70, 0.78), 0.6)
        M.Z.pinch(h["pen"], E_, V3((-0.97, 0.10, 0.10)), V3((0.05, -0.96, 0.20)), 0.012 + 0.0 * off, (0.60, 0.70, 0.78))
        fill(st, 0, (HX + 0.1, -4.5, 2.2), (HX + 0.6, -3.7, 1.2), 0.5, 10, cold), fill(st, 1, (HX + 0.4, -2.4, 2.3), (HX + 0.1, -0.5, 0.8), 0.8, 26, cold)
        fill(st, 2, (HX + 0.42, 2.5, 2.6), (HX + 0.42, 0, 0.5), 0.8, 40, cold)
    # ------------------------------------------------ what the phone saw
    if vid:
        clock = {"stairs": 86396, "door": 41, "take": 58, "go": 71}[w] + u
        st.osd.set(M4, st.cam_o.data.lens, clock % 86400, int(1.4 * t) % 2 == 0)
        fill(st, 0, (HX + 0.4, -3.9, 2.3) if w != "stairs" else (HX + 0.7, -5.3, 2.4), (HX + 0.1, -1, 0.8), 0.8, 40 if w != "stairs" else 72, cold), fill(st, 1, (HX + 0.42, 2.5, 2.6), (HX + 0.42, 0, 0.5), 0.8, 60, cold)
        fill(st, 2, (HX - 0.62, -0.5, 4.2), (HX - 0.62, -1.0, 1.0), 0.6, 22, cold)
    if w == "stairs":
        q = 3.4 + (len(st.way) - 4.75) * min(1.0, (u + 0.25) / (t1 - t0 + 0.10))
        X, ft = M.treads(st.way, q)
        x.pose(X, feet=ft, hands=(("swing", 0.10 * S(PI * q)), ("swing", -0.10 * S(PI * q))), nod=0.05, turn=0.03 * S(PI * q), face=dict(nod=0.10, tilt=0.05))
        fill(st, 3, (HX + 0.9, -4.2, 1.9), (HX + 0.0, -3.2, 1.5), 0.4, 0.8 * ease(u, 1.5, 3.4), cold)
    if w == "door":
        a, b = T("open"), T("and")
        op = ease(t, a - 0.25, a + 1.15)
        st.hall.set(True, op)
        y = -0.66 - 0.62 * ease(t, a - 0.15, a + 0.75)
        X = at(HX + 0.24 + 0.02 * S(0.8 * t), y - 0.06, PI)
        th = 1.62 * op
        kn = V3((HX + DX - 0.474 + 0.845 * C(th) - 0.09 * S(th), 0.030 - 0.845 * S(th) - 0.09 * C(th), 1.125))
        rel = ease(t, a + 0.15, a + 0.55)
        rest = X @ V3((-0.28, -0.06, 0.80))
        g.hands[0].set((0.75, 0.80, 0.85, 0.90), 0.5)
        P = kn.lerp(rest, rel)
        F = V3((0.10, 0.93, 0.34)).lerp(V3((0.05, 0.15, -0.98)), rel)
        k = 0.5 + 0.5 * C(PI * min(1, max(0, (t - a + 0.15) / 0.9)))
        x.pose(X, hands=(G(P - F.normalized() * 0.085, F, V3((-0.45, 0.20, -0.85)).lerp(V3((-0.95, 0.0, 0.0)), rel)), ("swing", 0.0)), hint=(0.55, 0.45, -0.60),
               feet=((-0.085, 0.10 * S(9 * k) * (0 < k < 1), 0, 0), (0.085, -0.10 * S(9 * k) * (0 < k < 1), 0, 0)), nod=0.04)
        st.cr.set(tr((HX + 0.70, 1.42, 1.02 + 0.014 * S(1.7 * t))) @ rot(0.03 * S(1.1 * t), 4, "Y"), row, 0, e=3.4, glow=0.36, **fire)
    if w == "take":
        st.hall.set(True, 1.0)
        a = T("take")
        s = ease(t, t0 - 0.2, a - 0.10)
        X = at(HX + 0.24 + 0.10 * s, -1.34 + 1.68 * s, PI)
        hold = V3((HX + 0.70, 1.42, 1.02 + 0.014 * S(1.7 * t)))
        c = ease(t, a + 0.10, a + 0.75)
        near = X @ V3((-0.35, -0.34, 1.04))
        P = hold.lerp(near, c) if t > a else hold
        R = rot(0.03 * S(1.1 * t) * (1 - c), 4, "Y")
        st.cr.set(tr(P) @ R, row, 0, e=3.0, glow=0.34, **fire)
        reach = ease(t, a - 0.60, a - 0.05)
        grip = M.fist(g.hands[0], P, (0, 0, 1), (-0.10, 0.99, 0), g.hands[0].s, tuple(0.35 + 0.67 * ease(t, a - 0.12, a + 0.06) + 0.02 * i for i in range(4)))
        rest = G(X @ V3((-0.28, -0.06, 0.80)), V3((0.05, 0.15, -0.98)), V3((-0.95, 0, 0)))
        x.walk(X, 1.62 * s, nod=0.03, arms=(M.KH.blend(rest, grip, reach), ("swing", 0.0)))
    if w == "go":
        s = 0.95 * max(0.0, u - 0.05)
        a = T("last")
        turn = ease(s, 2.2, 5.0)
        X = at(HX + 0.34 + 2.4 * turn ** 1.5, 0.34 + s, PI - 0.75 * turn)
        hh = carry(X, e=2.4, glow=0.32, sway=0.03 * S(5.4 * s))
        x.walk(X, 1.62 + s, nod=0.03, arms=(hh, ("swing", 0.05)))
        if turn >= 1:                                           # long out of sight, before he meets the wall over the way
            x.hide(), st.cr.set(), row.clear()
        for k in range(16):                                     # they come from both sides of the house, two and two
            i, sd = k // 2, -1 if k % 2 else 1
            v = u - 0.9 - 0.62 * i - 0.10 * (k % 2)             # seconds since it came round the corner
            if k == 15:
                continue
            p = path(v, (0.0, (sd * 2.3, 1.35)), (1.25, (sd * 0.40, 1.75)), (6.0, (sd * 0.42 + 0.9, 7.2)), (8.0, (sd * 0.42 + 3.0, 9.4)))
            row.set(2 + k, tr((HX + DX + p[0], p[1], 1.00 + 0.02 * S(5.2 * v + k) + 0.05 * S(9.1 * k))), e=2.4, glow=0.30, on=ease(v, -0.05, 0.25), **fire)
        v = t - a                                               # the last one comes back to the door
        p = path(v, (-1.3, (-2.2, 1.45)), (-0.15, (0.10, 0.74)), (0.55, (0.12, 0.70)), (1.6, (0.12, 0.95)))
        row.set(17, tr((HX + DX + p[0], p[1], 1.02 + 0.014 * S(4 * v))), e=2.6, glow=0.32, on=ease(v, -1.3, -1.0), **fire)
        st.hall.set(True, 1 - ease(t, a + 0.35, T("d1") - 0.42) ** 1.4)
    # ------------------------------------------------ the lane
    if lane:
        st.lane.set(True, (1, 1, 0, 1, 0, 1), t)
        st.lane.pool.location.z = 0 if w == "pud" else -500
    if w == "lane":
        s = 0.62 * u
        X = at(LX + 0.02, 4.2 - s, 0.0, 0.045)
        x.walk(X, s, nod=0.03, arms=(carry(X, e=4.5, sway=0.03 * S(5.4 * s)), ("swing", 0.05)))
        for k in range(18):
            i, sd = k // 2, -1 if k % 2 else 1
            row.set(2 + k, tr((LX + sd * (0.60 + 0.05 * S(2.1 * k)), 5.7 + 1.02 * i + 0.25 * (k % 2) - s, 1.02 + 0.05 * S(9.1 * k) + 0.018 * S(5.4 * s + 1.3 * k))), e=6.0, glow=0.36, r=0.26, **fire)
        fill(st, 0, (LX + 1.6, 0.6 - s, 2.4), (LX, 4.0 - s, 1.2), 0.8, 60, cold)
    if w == "smell":
        s = 0.62 * (u + 3.0)
        for k in range(18):
            i, sd = k // 2, -1 if k % 2 else 1
            y = 13.2 + 0.95 * i + 0.22 * (k % 2) - 1.45 * s
            row.set(2 + k, tr((LX + 0.02 + sd * (0.46 + 0.04 * S(2.1 * k)), y, 1.12 + 0.05 * S(9.1 * k) + 0.020 * S(6.4 * s + 1.3 * k))), e=2.4, on=1.0 if y > cam[1] + 0.30 else 0.0, glow=0.28, **fire) if y > cam[1] + 0.12 else None
    if w == "front":
        s = 0.62 * u
        X = at(LX + 0.02, cam[1] + 1.36 - 0.16 * u / (t1 - t0), 0.0, 0.045)
        s = 7.2 - X.translation.y
        x.walk(X, s, nod=0.02, arms=(carry(X, e=1.8, glow=0.24, sway=0.03 * S(5.4 * s)), ("swing", 0.05)), face=dict(nod=0.06, tilt=0.05 + 0.02 * S(0.9 * t)))
        for k in range(14):
            i, sd = k // 2, -1 if k % 2 else 1
            row.set(2 + k, tr((LX + sd * (0.60 + 0.05 * S(2.1 * k)), 8.8 + 1.02 * i + 0.25 * (k % 2) - s, 1.02 + 0.05 * S(9.1 * k) + 0.018 * S(5.4 * s + 1.3 * k))), e=2.0, **fire)
        fill(st, 0, (LX + 0.9, cam[1] + 0.2, 1.9), tuple(x.eye), 0.5, 5.0, cold), fill(st, 1, (LX + 1.2, X.translation.y + 1.2, 2.2), tuple(x.eye), 0.5, 16, cold)
    if w == "pud":
        s = 0.16 * u
        P = [(LX + (-0.66 if k % 2 else 0.78), 5.85 + 1.15 * (k // 2) + 0.35 * (k % 2) - s, 0.12 if k % 2 else -0.10) for k in range(6)]
        a = T("cand")
        for k, q in enumerate(st.dead.set(P, t, s)):
            row.set(k, q, e=2.6, glow=0.24, **fire)
        lit = ease(t, a - 0.05, a + 0.35)
        X = at(LX + 0.10, 6.05 - s, 0.0)
        P = X @ V3((-0.02, -0.30, 0.96 + 0.006 * S(1.9 * t)))
        x.pose(X, hands=(M.fist(g.hands[0], P, (0, 0, 1), (0.50, -0.86, 0), g.hands[0].s), ("swing", 0.0)), nod=0.05, face=dict(nod=0.08))
        row.set(8, tr(P), e=2.6, on=lit, glow=0.30, **fire)
        fill(st, 0, (LX - 1.8, 4.2, 2.6), (LX, 6.0, 1.2), 0.9, 20, cold)
    if w == "dark":
        off = [T("e4") + 0.35, T("around") + 0.05, 0, T("around") + 0.75, 0, T("around") + 1.45]
        st.lane.set(True, [0 if k in (2, 4) or t > off[k] else 1 for k in range(6)], t)
        X = at(LX + 0.02, 3.0, 0.0, 0.045)
        x.pose(X, hands=(carry(X, e=5.0), ("swing", 0.0)), nod=0.05, turn=path(t, (t0 + 0.4, 0.0), (t0 + 1.4, 0.10), (t0 + 2.6, -0.08)))
        for k in range(12):
            i, sd = k // 2, -1 if k % 2 else 1
            row.set(2 + k, tr((LX + sd * (0.60 + 0.05 * S(2.1 * k)), 4.6 + 1.02 * i + 0.25 * (k % 2), 1.02 + 0.05 * S(9.1 * k) + 0.008 * S(1.4 * t + 1.3 * k))), e=5.0, glow=0.36, r=0.26, **fire)
        fill(st, 0, (LX + 1.6, 0.0, 2.4), (LX, 3.0, 1.2), 0.8, 50, cold)
    # ------------------------------------------------ the neighbour
    if w in ("offer", "shake"):
        V = tr((GX, 0.33, 0.08))
        k = ease(t, T("some") - 0.55, T("some") + 0.05) if w == "offer" else 1.0
        q = V3((GX - 0.02, -0.06, 1.24)) + V3((0.0, 0.05, -0.12)) * (1 - k)
        A = V3((0.55, 0, 0.84)).lerp(V3((0, 0, 1)), k).normalized()
        R = V3((0, 0, 1)).rotation_difference(A).to_matrix().to_4x4()
        a1, a2 = R.to_3x3() @ V3((0, 0, 1)), R.to_3x3() @ V3((1, 0, 0))
        hh = [M.fist(st.ve.g.hands[0], q - a1 * 0.13, a1, (0.45, -0.85, 0), 1), M.fist(st.ve.g.hands[1], q + a2 * 0.115 + V3((0, -0.0095, 0)), a2, (-0.2, -0.3, 0.9), -1)]
        st.sp.set(tr(q) @ R)
        no = 0.0 if w == "offer" else 0.24 * S(5.2 * (t - T("e3") - 0.1)) * ease(t, T("e3"), T("e3") + 0.3) * (1 - ease(t, T("e3") + 1.7, T("e3") + 2.4))
        st.ve.pose(V, hands=hh, nod=0.05, yaw=no, lids=0.92 * (1 - max(0.0, 1 - abs((t % 3.7) - 1.9) / 0.09)), smile=0.0, jaw=0.16 * max(0, S(11 * t)) * (T("one") - 0.1 < t < T("one") + 1.3) if w == "shake" else 0.0)
        X = at(GX - 0.32, -1.36, PI)
        x.pose(X, hands=(carry(X, side=-0.30, fwd=-0.46, z=1.10, e=2.2, glow=0.26) if w == "offer" else ("swing", 0.0), ("swing", 0.0)), nod=0.05)
        fill(st, 0, (GX + 0.8, -1.6, 2.4), (GX, 0.3, 1.3), 0.7, 14, cold), fill(st, 1, (GX + 0.6, 2.2, 2.0), (GX, 0.4, 1.2), 0.6, 20, cold)
        fill(st, 2, (GX - 0.30, -0.95, 1.50), (GX, 0.3, 1.35), 0.3, 3.4 if w == "offer" else 6.0, (1.0, 0.62, 0.30))
        if w == "offer":
            fill(st, 3, (GX + 0.4, -2.6, 2.1), (GX - 0.32, -1.3, 1.4), 0.5, 12, cold)
        for k in range(4):
            row.set(2 + k, tr((GX - 0.86, -1.10, 1.05)), e=2.0, **fire) if w == "offer" and k in (1,) else None
    # ------------------------------------------------ my arm
    if w in ("write", "read", "write2"):
        roll = {"write": 0.45, "read": 0.10, "write2": -0.55}[w]
        n = V3((-0.05, -0.85, 0.50))
        F = V3((0.97, 0.02, 0.22)).normalized()
        n = (Matrix.Rotation(roll, 3, F) @ n).normalized()
        L = h["arm"]
        L.place(G(V3((0.158, 0.300, 1.335 + 0.004 * S(1.6 * t))), F, n))
        i = {"write": 0, "read": 1, "write2": 2}[w]
        for k in range(i):
            st.ink[k].show(99)
        for o in st.drip:
            o.hide_render = o.hide_viewport = w == "write"
        if w == "read":
            st.ink[1].show(99)
            come = 1 - ease(t, t0 - 0.2, t0 + 0.9)              # I pull the sleeve out of the way: the light comes over it
            fill(st, 0, (-0.5, -0.1, 1.95), (0, 0.3, 1.3), 0.3, 5.5 * (1 - 0.8 * come), day), fill(st, 1, (0.8, 0.6, 1.7), (0, 0.3, 1.3), 0.4, 2.5, cold)
        else:
            a, b = (T("e1") + 0.25, T("give_x") + 0.85) if w == "write" else (T("f1") + 0.45, T("go_x") + 0.50)
            I = st.ink[i]
            v = max(0.0, min(0.9999, (t - a) / (b - a))) * I.n
            k = int(v)
            I.show(k + (v - k > 0.62) if t < b else I.n)
            LM = L.root.matrix_world
            p = LM @ I.p[min(k, I.n - 1)].lerp(I.p[min(k + 1, I.n - 1)], max(0, (v - k - 0.72) / 0.28))
            out = LM.to_3x3() @ V3((I.p[min(k, I.n - 1)].x, I.p[min(k, I.n - 1)].y, 0)).normalized()
            up = LM.to_3x3() @ V3((-1, 0, 0))
            wr = 1.0 if a < t < b else 0.0
            p += up * 0.006 * S(26 * t) * wr + F * 0.003 * S(39 * t) * wr
            lift = max(1 - ease(t, a - 0.45, a), ease(t, b + 0.05, b + 0.6))
            p += out * (0.002 + 0.055 * lift) + V3((0.05, -0.05, 0.03)) * lift
            D_ = (V3((0.42, -0.50, 0.72)).normalized() * 0.8 + out * 0.2).normalized()
            st.pen.matrix_world = tr(p) @ D_.to_track_quat("Z", "Y").to_matrix().to_4x4()
            M.Z.pinch(h["pen"], p + D_ * 0.034, V3((-0.62, 0.42, -0.45)), V3((-0.50, 0.10, -0.86)), 0.009, (0.80, 0.95, 1.0))
            fill(st, 0, (-0.7, 0.1, 1.9), (0, 0.3, 1.3), 0.3, 5.0, (1.0, 0.93, 0.80)), fill(st, 1, (0.8, 0.6, 1.7), (0, 0.3, 1.3), 0.4, 2.5, cold)
    # ------------------------------------------------ your door
    if w in ("you", "give", "thanks"):
        op = ease(t, t0 + 0.05, t0 + 1.25) if w == "you" else 1.0
        st.far.set(True, op)
        X = at(YX + DX + 0.10, 0.92, 0.0, -0.01)
        ho = ease(t, T("hold") - 0.35, T("hold") + 0.55) if w == "you" else 1.0
        side, fwd, z = -0.35 + 0.03 * ho, -0.32 - 0.22 * ho, 1.04 + 0.08 * ho
        a = T("say") + 0.15
        gr = ease(t, a - 0.75, a) if w != "you" else 0.0
        mine = 0.0 if w != "thanks" else 1.0
        if w != "thanks":
            hh = carry(X, side, fwd, z, e=1.5, glow=0.24)
            x.pose(X, hands=(hh, ("swing", 0.0)), nod=0.03, face=dict(nod=0.05, tilt=0.04, lids=0.0))
            P = X @ V3((side, fwd, z))
        else:                                                   # it is yours now
            P = V3((YX + 0.00, 0.56, 1.10))
            st.cr.set(tr(P) @ rot(0.02 * S(1.3 * t), 4, "Y"), row, 0, e=1.5, glow=0.24, **fire)
            o = ease(t, T("f4") - 0.15, T("f4") + 0.35)
            dn = ease(t, t0 - 0.1, t0 + 0.7)
            x.pose(X, hands=(("swing", 0.04 * (1 - dn)), ("swing", 0.0)), nod=0.02, face=dict(nod=0.05 - 0.05 * o, tilt=0.04, lids=1.05 * o * (1 - max(0.0, 1 - abs(t - T("f4_e") - 0.45) / 0.09)), smile=0.46 * ease(t, T("f4") + 0.2, T("f4") + 0.9), gaze=(0.0, 0.0)))
        if w != "you":
            q = P + V3((0, 0, 0.115))
            c = 0.30 + 0.72 * ease(t, a - 0.16, a + 0.02)
            H_ = M.fist(h["you"], q + V3((-0.16, -0.30, -0.16)) * (1 - gr), (0, 0, 1), (0.12, 0.99, 0.05), -1, (c, c + 0.02, c + 0.04, c + 0.06), 0.25 + 0.55 * ease(t, a - 0.12, a + 0.05))
            h["you"].place(H_)
        for k in range(14):
            i, sd = k // 2, -1 if k % 2 else 1
            row.set(2 + k, tr((YX + DX + 0.05 + sd * (0.52 + 0.05 * S(2.1 * k)), 2.5 + 0.95 * i + 0.25 * (k % 2), 0.92 + 0.05 * S(9.1 * k) + 0.010 * S(1.7 * t + 1.3 * k))), e=2.0, **fire)
        fill(st, 0, (YX + 0.4, -3.4, 2.3), (YX + 0.3, -1, 0.8), 0.8, 26 * op, cold), fill(st, 1, (YX + 1.5, 2.6, 2.6), (YX + 0.5, 0.9, 1.4), 0.7, 40, cold)
        fill(st, 2, (YX + 1.0, -0.6, 1.95), (YX + DX + 0.1, 0.9, 1.55), 0.4, 6.0, cold)
    row.done(cam)
    bpy.context.view_layer.update()
    dd = st.cam_o.data.dof
    dd.focus_distance = focus(st, f)
    st.f0 = st.f0 or dd.aperture_fstop
    dd.aperture_fstop = st.f0 * {"stairs": 9.0, "door": 9.0, "take": 9.0, "go": 9.0, "hook": 1.7, "palm": 1.7, "boots": 1.6, "bake": 1.8, "phone": 1.3, "lane": 1.8, "smell": 1.0, "pud": 2.6, "write": 1.8, "read": 1.8, "write2": 1.8, "you": 1.8, "dark": 1.8}.get(w, 1.3)


FOCUS = dict(hook=(0, 0.40, 1.02), palm=(0, 0.38, 1.0), boots=(0.95, 1.62, 0.15), bake=(KX, 0.32, 1.0), phone=(HX + 0.60, -3.70, 1.23), stairs=(HX - 0.3, -1.9, 1.2), door=(HX + 0.5, -0.8, 1.1), take=(HX + 0.5, 0.4, 1.2), go=(HX + 0.5, 1.0, 1.1),
             offer=(GX, -0.1, 1.4), shake=(GX, 0.20, 1.45), write=(0, 0.29, 1.33), read=(0, 0.29, 1.33), write2=(0, 0.29, 1.33), you=(YX + DX, 0.8, 1.4), give=(YX + DX - 0.05, 0.45, 1.15), thanks=(YX + DX + 0.1, 0.82, 1.6))


def focus(st, f):
    from mathutils import Vector as V3
    w, t0, t1 = shot(st.T, f["t"])
    d = lambda P: max(0.12, -(f["cam"].inverted() @ V3(P)).z)   # noqa: E731
    c = f["cam"].translation
    if w in ("lane", "dark"):
        return d((LX, 3.4, 1.2))
    if w == "smell":
        return d((LX, c.y + 1.7, 1.25))
    if w == "front":
        return d((LX, c.y + 1.24 - 0.16 * (f["t"] - t0) / (t1 - t0), 1.6))
    if w == "pud":
        return d((LX, 4.4, -1.0)) + 0.4
    return d(FOCUS[w])


def movers(st):
    import aldea as M
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(he=[o for o in st.x.parts() if o.type in ("MESH", "CURVE")], cross=mesh(st.cr.root), hall=mesh(st.hall.root), far=mesh(st.far.root), porta=mesh(st.por.root), she=[o for o in st.ve.objs() if o.type in ("MESH", "CURVE")],
                lane=[st.lane.ground] + [o for o in mesh(st.lane.root) if o.name.startswith("wl_ws")], bed=mesh(st.bed.root), bakery=mesh(st.bak.root), mine=mesh(*[q.root for k, q in st.h.items() if k not in ("baker", "you")]), baker=mesh(st.h["baker"].root),
                you=mesh(st.h["you"].root), phone=mesh(st.mob.root), ledge=mesh(st.led.root)), ("w_row", "wn_", "wpen", "ink", "wo_")


ONE, AIR = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.06, fadein=0.03)
EP = dict(
    slug="wax", look="cera", build=build, animate=animate, focus=focus, movers=movers, live=True, bed_vol=0.92, still=STILL,
    pairs=[("he", "hall"), ("he", "far"), ("he", "porta"), ("he", "lane"), ("he", "cross"), ("he", "she"), ("she", "porta"), ("cross", "hall"), ("cross", "far"), ("cross", "porta"), ("mine", "bed"), ("mine", "bakery"), ("mine", "baker"),
           ("baker", "bakery"), ("you", "he"), ("you", "far"), ("you", "cross"), ("phone", "ledge"), ("mine", "phone")],
    choices=[], black_from=None, cap_y=[("b1-0.15", "b3-0.15", 1570), ("e3-0.15", "e4-0.15", 1570)],
    say=[
        dict(id="a1", text="I wake up every morning with wax on my hands.", pre=0.45, post=0.55), dict(id="a2", text="There are no candles in my house.", post=0.60, gain=1.15),
        dict(id="b1", text="And my boots are wet. Every morning.", post=0.45),
        dict(id="b2", text="At the bakery, they won't let me pay anymore. They say I'm getting thinner.", post=0.60, marks={"wont": "won't", "thin": "they@2"}),
        dict(id="b3", text="So last night, I pointed my phone at the front door, and went to bed.", post=0.70, marks={"aim": "my"}),
        dict(id="c1", text="Midnight. I come down the stairs. With my eyes closed.", post=1.25),
        dict(id="c2", text="I open the door. And there's a cross, waiting for me.", post=0.55, marks={"open": "open", "and": "and"}),
        dict(id="c3", text="I take it. Like I do it every night.", post=0.60, marks={"take": "take"}),
        dict(id="c4", text="Then I walk away. And the candles follow me. Nobody is carrying them.", post=0.75),
        dict(id="c5", text="The last one closes the door.", post=1.25, marks={"last": "last"}),
        dict(id="d1", text="Here in Galicia, we call it the Santa Compaña. The parade of the dead.", post=0.60),
        dict(id="d2", text="You don't see them. You only smell the wax.", post=0.60),
        dict(id="d3", text="The one in front is always alive. He doesn't remember a thing. He just gets thinner. Until they give him a candle of his own.", post=1.00, marks={"own": "until", "cand": "candle"}),
        dict(id="d4", text="There's only one way out. Somebody else has to take the cross.", post=0.65, marks={"some": "somebody"}),
        dict(id="e1", text="So I wrote it on my arm. Give it away.", post=0.75, gain=1.15, marks={"give": "give", "give_x": "away"}),
        dict(id="e2", text="This morning, there was an answer. In my own handwriting.", post=0.60),
        dict(id="e3", text="They all say, I already have one.", post=0.65, marks={"one": "I"}),
        dict(id="e4", text="Of course they do. Around here, everybody knows what to say.", post=0.75, marks={"around": "around"}),
        dict(id="f1", text="So tonight, I wrote: Then go farther.", post=0.80, marks={"go": "then", "go_x": "farther"}),
        dict(id="f2", text="If I ever stand at your door, with my eyes closed, and hold out a cross,", post=0.40, marks={"hold": "hold"}),
        dict(id="f3", text="you know what to say.", post=0.95, gain=1.45, marks={"say": "what"}),
        dict(id="f4", text="Thank you.", post=0.0, gain=1.95), dict(id="k9", hold=1.15),
    ],
    spoken={"Santa Compaña": "Santa Compahnya"},
    camera=[
        ("0", *look((0, -0.10, 1.30), (0, 0.52, 0.98), 30, "cut")), ("a2-0.12", *look((0, -0.04, 1.27), (0, 0.50, 0.99), 32)),
        ("a2-0.12", *look((0, 0.02, 1.33), (0, 0.42, 0.98), 33, "cut")), ("b1-0.15", *look((0, 0.05, 1.29), (0, 0.42, 0.98), 35)),
        ("b1-0.15", *look((0.42, 0.62, 1.30), (1.06, 1.98, 0.14), 28, "cut")), ("b2-0.15", *look((0.52, 0.80, 1.02), (1.02, 1.86, 0.14), 29)),
        ("b2-0.15", *look((KX, -0.40, 1.56), (KX + 0.01, 0.36, 0.98), 31, "cut")), ("b3-0.15", *look((KX, -0.36, 1.50), (KX + 0.01, 0.34, 0.99), 32)),
        ("b3-0.15", *look((HX + 0.56, -4.18, 1.36), (HX + 0.605, -3.70, 1.235), 32, "cut")), ("c1-0.10", *look((HX + 0.575, -4.05, 1.32), (HX + 0.602, -3.70, 1.235), 35)),
        ("c1-0.10", *look(EYE, (HX + 0.02, 0, 1.04), 24, "cut")), ("c2-0.15", *look(EYE, (HX + 0.02, 0, 1.04), 24)),
        ("c2-0.15", *look(EYE, (HX + 0.02, 0, 1.04), 24, "cut")), ("c3-0.15", *look(EYE, (HX + 0.02, 0, 1.04), 24)),
        ("c3-0.15", *look(EYE, (HX + 0.40, 0, 1.12), 40, "cut")), ("c4-0.10", *look(EYE, (HX + 0.40, 0, 1.12), 40)),
        ("c4-0.10", *look(EYE, (HX + 0.36, 0, 1.08), 33, "cut")), ("d1-0.15", *look(EYE, (HX + 0.36, 0, 1.08), 33)),
        ("d1-0.15", *look((LX + 0.5, -4.6, 2.7), (LX - 0.1, 7, 1.0), 25, "cut")), ("d2-0.15", *look((LX + 0.42, -3.7, 2.3), (LX - 0.1, 7, 0.9), 27)),
        ("d2-0.15", *look((LX + 0.05, 8.0, 1.42), (LX - 0.02, 14, 1.30), 30, "cut")), ("d3-0.15", *look((LX + 0.02, 8.0, 1.38), (LX, 14, 1.34), 30)),
        ("d3-0.15", *look((LX + 0.26, 5.95, 1.56), (LX - 0.10, 7.2, 1.52), 33, "cut")), ("d3+1.75", *look((LX + 0.23, 4.94, 1.57), (LX - 0.09, 6.1, 1.53), 34)), ("d3+3.65", *look((LX + 0.20, 3.92, 1.58), (LX - 0.08, 5.0, 1.54), 35)), ("own-0.20", *look((LX + 0.18, 2.90, 1.58), (LX - 0.07, 4.0, 1.55), 37)),
        ("own-0.20", *look((LX + 0.05, 2.55, 1.52), (LX + 0.05, 5.05, 0.34), 34, "cut")), ("d4-0.15", *look((LX + 0.05, 2.70, 1.46), (LX + 0.05, 5.00, 0.30), 35)),
        ("d4-0.15", *look((GX + 0.80, -2.95, 1.70), (GX - 0.16, 0.0, 1.30), 33, "cut")), ("e1-0.15", *look((GX + 0.72, -2.65, 1.67), (GX - 0.12, 0.0, 1.34), 36)),
        ("e1-0.15", *look((-0.01, -0.01, 1.57), (0.0, 0.30, 1.31), 28, "cut")), ("e2-0.15", *look((-0.01, 0.01, 1.55), (0.0, 0.30, 1.31), 28)),
        ("e2-0.15", *look((-0.01, -0.02, 1.58), (0.0, 0.30, 1.31), 28, "cut")), ("e3-0.15", *look((-0.01, 0.015, 1.55), (0.0, 0.30, 1.31), 28.5)),
        ("e3-0.15", *look((GX + 0.10, -0.98, 1.52), (GX, 0.3, 1.40), 40, "cut")), ("e4-0.15", *look((GX + 0.06, -0.84, 1.52), (GX, 0.3, 1.42), 42)),
        ("e4-0.15", *look((LX + 0.25, -1.3, 1.45), (LX - 0.1, 8, 1.55), 31, "cut")), ("f1-0.15", *look((LX + 0.30, -2.9, 1.75), (LX - 0.1, 8, 1.40), 30)),
        ("f1-0.15", *look((-0.01, -0.01, 1.57), (0.0, 0.30, 1.31), 28, "cut")), ("f2-0.15", *look((-0.01, 0.01, 1.55), (0.0, 0.30, 1.31), 28)),
        ("f2-0.15", *look((YX + 0.40, -1.95, 1.52), (YX + 0.40, 1, 1.26), 29, "cut")), ("f3-0.20", *look((YX + 0.41, -1.30, 1.54), (YX + 0.38, 1, 1.32), 30)),
        ("f3-0.20", *look((YX + 0.40, -0.46, 1.56), (YX + 0.32, 0.75, 1.24), 30, "cut")), ("f4-0.25", *look((YX + 0.40, -0.40, 1.57), (YX + 0.32, 0.75, 1.30), 30)),
        ("f4-0.25", *look((YX + 0.44, -0.22, 1.60), (YX + 0.51, 0.90, 1.52), 38, "cut")), ("end", *look((YX + 0.45, -0.10, 1.60), (YX + 0.52, 0.90, 1.53), 40)),
    ],
    mix=[
        ("dawn", "0", "b2-0.15", 0.20, AIR), ("wax_crack", "0.12", "1.70", 0.55, ONE), ("wax_crack", "a2+0.30", "a2+1.90", 0.34, ONE), ("slow_drips", "b1-0.15", "b2-0.15", 0.36, AIR),
        ("shop_bell", "b2-0.15", "b2+1.60", 0.24, ONE), ("hearth", "b2-0.15", "b3-0.15", 0.20, AIR), ("coin_slide", "b2-0.10", "b2+0.70", 0.50, ONE), ("coins_back", "wont+0.05", "wont+1.35", 0.60, ONE), ("loaf_slide", "thin-0.25", "thin+0.95", 0.60, ONE),
        ("kitchen_clock", "b3-0.15", "d1-0.15", 0.26, AIR), ("phone_shelf", "aim-0.05", "aim+0.85", 0.62, ONE),
        ("midnight_bells", "c1-0.10", "c1+7.80", 0.26, dict(loop=False, fade=1.5, fadein=0.01, lp=1700)), ("boots_down", "c1-0.09", "c1+5.40", 0.55, ONE),
        ("latch_open", "open-0.30", "open+0.70", 0.55, ONE), ("home_door", "open-0.20", "open+2.25", 0.50, ONE), ("stone_lane", "open+0.10", "e1-0.15", 0.30, dict(fade=0.5, fadein=0.8)), ("candles_pass", "and-0.20", "d1-0.60", 0.24, dict(fade=0.4, fadein=0.6)),
        ("staff_take", "take-0.02", "take+1.45", 0.62, ONE), ("boots_stone", "c4-0.10", "c5+0.40", 0.36, dict(loop=False, fade=1.6, fadein=0.01)), ("door_alone", "last+0.36", "d1+0.35", 0.52, ONE),
        ("boots_lane", "d1-0.10", "d2-0.15", 0.30, AIR), ("hand_bell", "d1+0.10", "d1+2.40", 0.20, dict(loop=False, fade=0.6, fadein=0.002, lp=2600)), ("candles_pass", "d1-0.15", "d2-0.15", 0.20, AIR), ("candles_pass", "d2-0.15", "d3-0.15", 0.50, AIR),
        ("boots_lane", "d3-0.12", "own-0.20", 0.36, AIR), ("old_sleep", "d3-0.10", "d3+4.85", 0.26, dict(loop=False, fade=0.6, fadein=0.2)), ("candles_pass", "d3-0.15", "own-0.20", 0.18, AIR),
        ("slow_drips", "own-0.20", "d4-0.15", 0.30, AIR), ("wick_catch", "cand-0.10", "cand+1.45", 0.60, ONE), ("wax_drops", "own+0.10", "d4-0.15", 0.30, ONE),
        ("wool_coat", "some-0.70", "some+0.40", 0.22, ONE), ("spoons_cross", "some-0.02", "some+0.85", 0.62, ONE), ("pen_arm", "e1+0.25", "e1+2.70", 0.50, ONE), ("kitchen_clock", "e1-0.15", "e2-0.15", 0.20, AIR),
        ("dawn", "e2-0.15", "e3-0.15", 0.22, AIR), ("mask_cloth", "e2-0.12", "e2+0.88", 0.28, ONE), ("stone_lane", "e3-0.15", "f1-0.15", 0.32, AIR),
        ("shutter_shut", "e4-0.01", "e4+1.25", 0.46, ONE), ("shutter_shut", "around-0.31", "around+0.95", 0.42, ONE), ("shutter_shut", "around+0.39", "around+1.65", 0.34, ONE), ("shutter_shut", "around+1.09", "around+2.35", 0.26, ONE),
        ("pen_arm", "f1+0.45", "f1+2.90", 0.50, ONE), ("kitchen_clock", "f1-0.15", "f2-0.15", 0.20, AIR), ("suburb_night", "f2-0.15", "end", 0.24, AIR), ("latch_open", "f2-0.15", "f2+0.85", 0.50, ONE), ("home_door", "f2-0.10", "f2+2.35", 0.46, ONE),
        ("candles_pass", "f2+0.60", "end", 0.26, dict(fade=0.5, fadein=0.8)), ("mask_cloth", "hold-0.35", "hold+0.65", 0.30, ONE), ("staff_take", "say+0.13", "say+1.60", 0.60, ONE), ("breath_in", "f4-0.55", "f4+2.40", 0.26, dict(loop=False, fade=0.6, fadein=0.05)),
    ],
    sound=dict(drone=[("0", 0.26), ("b2", 0.16), ("c1", 0.34), ("take", 0.42), ("d1", 0.36), ("own", 0.46), ("d4", 0.30), ("e2", 0.20), ("e4", 0.34), ("f2", 0.40), ("f4", 0.20)], booms=[("take+0.05", 0.40), ("last+2.40", 0.45), ("cand", 0.40), ("say+0.17", 0.42)], heart=[], sting=[]),
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
