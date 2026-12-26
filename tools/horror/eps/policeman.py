"""Nightmare Minutes EP52: They Let Me Go Because I Can't Breathe Fire. A told story, no gore; the young woman is not harmed.
Folklore (docs/horror/SLATE.md, story 52): Spring-heeled Jack, London, February 1838. The caller who says he is a policeman, the candle, the fire, the cloak that was found, the man who
had bragged in a pub and went free because he could not breathe fire: all of that is in the old accounts. Who came to fetch the cloak is ours.
Blue is his: his fire and the lining of his cloak. Nothing else in the picture is blue."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

GX, LX, CX, IX = 40.0, 80.0, 200.0, 260.0                       # as in soot.py
JX, JY, JZ = CX, 2.86, 2.27                                     # the judge's head
WX, WY, WZ = CX - 1.38, 0.95, 0.26                              # where the witness stands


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


SHOTS = (("0", "a3-0.20", "pub"), ("a3-0.20", "b1-0.20", "irons"), ("b1-0.20", "b2-0.15", "wall"), ("b2-0.15", "b3-0.20", "perch"), ("b3-0.20", "b4-0.15", "gate"), ("b4-0.15", "b5-0.12", "walk"),
         ("b5-0.12", "fire-0.30", "chin"), ("fire-0.30", "c1-0.12", "fire"), ("c1-0.12", "found-0.25", "slam"), ("found-0.25", "c2-0.12", "heap"), ("c2-0.12", "j1-0.12", "dock"), ("j1-0.12", "g1-0.35", "judge1"),
         ("g1-0.35", "j2-0.15", "jane"), ("j2-0.15", "c3-0.15", "judge2"), ("c3-0.15", "c4-0.12", "try"), ("c4-0.12", "c5-0.12", "free"), ("c5-0.12", "c6-0.12", "give"), ("c6-0.12", "d1-0.20", "mine"),
         ("d1-0.20", "d2-0.15", "home"), ("d2-0.15", "v2-0.25", "bell"), ("v2-0.25", "smart-0.12", "door"), ("smart-0.12", "own-0.06", "blow"), ("own-0.06", "v5-0.12", "own"), ("v5-0.12", "end", "last"))
GATE, COURT, LANE = ("gate", "walk", "chin", "fire", "slam", "heap", "door", "blow", "own", "last"), ("dock", "judge1", "jane", "judge2", "try", "free", "give", "mine"), ("irons", "wall", "perch", "home")
MINE = ("door", "blow", "own", "last")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)), (SHOTS[-1][2], T(SHOTS[-1][0]), T("end")))


def build(st):
    import bpy
    import birch as BI
    import nstage
    import soot as M
    sf = nstage.load_sf()
    rng = random.Random(4)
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
    lp, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.gate, st.lane, st.court, st.pub, st.ring = M.Gate(m, rng), M.Lane(m, random.Random(2)), M.Court(m, random.Random(3)), M.Pub(m, random.Random(4)), M.Ring(m)
    st.jack, st.cloak, st.jane, st.judge = M.Jack(m), M.Cloak(m), M.Jane(m), M.Judge(m)
    st.pc, st.men, st.me = M.people(m)
    st.gg, st.gl = M.Glow([st.gate.lamp]), M.Glow(st.lane.lamps)
    st.cn, st.cb, st.br, st.ir, st.moon = M.Candle(m), M.Candle(m, "cb", (0.16, 0.42, 1.0), (0.10, 0.32, 1.0), (0.18, 0.42, 1.0)), M.Breath(sc), M.Irons(m), M.Moon(m)
    st.heap, st.fold = M.cloth("hp", m, 1.30, 1.00, 0.21, 5, 0.26, 2.4), M.cloth("fd", m, 0.40, 0.29, 0.085, 3, 0.32)
    st.tug = M.Tug(m)
    st.tag = M.tag(m, ("Found at", "the gate"))
    st.hl, st.hr = M.sleeve("myl", m, -1), M.sleeve("myr", m, 1)
    st.smoke = M.E.Puffs("sm", 10, True)
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    slug = EP["slug"]
    st.jw = {k: BI.words(slug, ids) for k, ids in (("jack", ("v1", "v2", "v3", "v4", "v5")), ("judge", ("j1", "j2")), ("jane", ("g1",)))}
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transparent_max_bounces = 100
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import bpy
    import birch as BI
    import soot as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    M4 = f["cam"]
    CM, cam = M4.to_3x3(), tuple(M4.translation)
    L = lambda x, y, z: M4 @ V3((x, y, z))                      # a point before my eyes: right, up, back  # noqa: E731
    Dv = lambda x, y, z: CM @ V3((x, y, z))                     # noqa: E731
    at = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    blink = 1 - max(0.0, 1 - abs((t % 3.7) - 1.9) / 0.09)
    away = M.FAR
    # ------------------------------------------------ light
    warm, amber, pale, blue = (1.0, 0.72, 0.42), (1.0, 0.56, 0.24), (1.0, 0.90, 0.72), (0.16, 0.40, 1.0)
    if w in ("irons", "heap"):                                  # a brown morning
        st.sky((0.300, 0.245, 0.155), (0.170, 0.142, 0.096), 1.0), BI.mist((0.250, 0.205, 0.130))
        d, en, hue, ang, exp, amb = (-0.35, 0.45, -0.75), 2.0, (1.0, 0.88, 0.68), 0.25, 0.80, 2.2
    elif w in COURT:
        st.sky((0.10, 0.085, 0.055), (0.05, 0.042, 0.03), 0.6), BI.mist((0.040, 0.030, 0.018))
        d, en, hue, ang, exp, amb = (0, 0, -1), 0.0, (1, 1, 1), 0.1, 0.75, 1.0
    elif w in ("pub", "bell"):
        st.sky((0.10, 0.08, 0.05), (0.05, 0.04, 0.03), 0.5), BI.mist((0.045, 0.028, 0.014))
        d, en, hue, ang, exp, amb = (0, 0, -1), 0.0, (1, 1, 1), 0.1, 0.70, 1.0
    else:                                                       # night in the smoke
        k = 0.42 if w in MINE else 1.0
        if w in ("own", "last") or (w == "blow" and t > T("blew") + 0.30):
            k = 0.20
        st.sky(tuple(q * k for q in (0.115, 0.092, 0.055)), tuple(q * k for q in (0.040, 0.033, 0.022)), 1.0), BI.mist(tuple(q * k for q in (0.100, 0.080, 0.048)))
        d, en, hue, ang, exp, amb = (-0.35, 0.45, -0.75), 1.4 * k, (1.0, 0.86, 0.62), 0.04, 0.62, 1.6
        if w == "wall":
            d = (0.62, -0.30, -0.42)
    st.amb.default_value = amb
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = en, hue, ang
    st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = exp
    for k in range(4):
        fill(st, k, (0, 0, -300), (0, 0, -301), 1.0, 0.0, (1, 1, 1))

    def lit(p, off, size, e_, col, k=0):
        fill(st, k, tuple(V3(p) + V3(off)), p, size, e_, col)
    # ------------------------------------------------ everything away, then what this shot needs
    for q in (st.jack, st.jane, st.judge, st.pc, *st.men, st.me):
        q.hide()
    st.cloak.set(), st.cn.set(), st.cb.set(), st.br.set(), st.ir.set(), st.tug.set(), st.moon.set(cam), st.smoke.hide()
    st.heap.matrix_world = st.fold.matrix_world = st.tag.matrix_world = away
    st.hl.place(), st.hr.place()
    for q in st.pub.mugs:
        q.matrix_world = away
    M.show(st.court.obs, w in COURT), M.show(st.pub.obs, w == "pub")
    st.gg.set(cam, 1.0 if w in ("gate", "walk", "chin", "fire", "slam") else 0.0, 46.0, t)
    st.gl.set(cam, 1.0 if w in ("wall", "perch", "home") else 0.0, 46.0, t)
    bpy.context.view_layer.update()

    def under(p, F, n=(0, 0, 1), size=1.0):
        """The wrist of a hand that carries the dish of a candle standing at p, fingers along F, palm up."""
        F = V3(F).normalized()
        return G(V3(p) - F * 0.090 * size + V3((0, 0, -0.024)), F, V3(n))

    def carry(h):
        h.set((0.24, 0.26, 0.28, 0.32), 0.18)

    def puffs(p, d_, k, col=(0.42, 0.36, 0.27), a=0.16, spread=0.05, up=0.0):
        """My breath in the cold: k 0..1 how far it has got."""
        for i in range(5):
            v = max(0.0, k - 0.12 * i)
            st.smoke.set(i, tuple(V3(p) + V3(d_) * v + V3((spread * S(i * 2.4) * v, 0, spread * C(i * 1.7) * v + up * v))), cam, 0.034 + 0.13 * v, a * min(1, v * 6) * max(0.0, 1 - v) if v > 0 else 0.0, col, 0.8 * t + i)

    def wisp(p, s, a=0.30):
        """What a candle does after it went out."""
        for i in range(5):
            v = s * 0.16 - 0.030 * i
            if 0 < v:
                st.smoke.set(5 + i, (p[0] + 0.010 * S(9 * v * 6 + i), p[1] + 0.006 * C(7 * v * 5), p[2] + v), cam, 0.020 + 0.17 * v, a * max(0.0, 1 - v / 0.34) * min(1, v * 40), (0.46, 0.42, 0.34), 0.6 * t + i)
    talk = lambda k: BI.talk(st.jw[k], t)                       # noqa: E731
    # ------------------------------------------------ the shots
    if w == "pub":
        ha = ease(t, T("a2_e") + 0.02, T("a2_e") + 0.30)        # nobody breathes; then everybody laughs
        for k, (p, (x, y, a)) in enumerate(zip(st.men, ((-0.66, 1.42, 0.40), (0.10, 1.78, 0.0), (0.80, 1.46, -0.48), (1.62, 3.72, 0.32)))):
            b = abs(S(9.5 * t + 1.3 * k)) * ha
            p.pose(at(x, y, a), lean=-0.05 * ha + 0.05 * b, nod=-0.14 * ha + 0.06 * b, tilt=0.05 * S(3 * t + k) * ha, hands=(None, None))
            p.look(0, -4 + 4 * ha, (0.95 if k != 1 else 1.05) * blink * (1 - 0.35 * ha), 0.10 + 0.80 * ha * (0.55 + 0.45 * b))
        st.jack.pose(at(-0.70, 4.05, 0.16), sparks=0.75, face=dict(nod=0.24, smile=0.12, gaze=(0, 9), lids=0.9))      # and one who does not
        for k, (q, (x, y)) in enumerate(zip(st.pub.mugs, ((-0.50, 0.60), (0.50, 0.66), (0.12, 0.78), (-0.26, 0.76)))):
            q.matrix_world = tr((x, y, 0.77)) @ rot(k * 1.3 + 0.4, 4, "Z")
        q = ease(t, T("jack") - 0.42, T("jack") - 0.10)
        back = ease(t, T("a2") - 0.30, T("a2") + 0.25)
        tip = V3((0.055, 0.452, 0.790)) + V3((0.10, -0.10, 0.16)) * (1 - q) + V3((0.05, -0.16, 0.05)) * back + V3((0, 0, 0.018 * abs(S(10 * (t - T("jack")))) * (T("jack") < t < T("jack") + 0.63)))
        F = V3((-0.36, 0.80, -0.36)).normalized()
        st.hr.set((0.05, 1.00, 1.08, 1.14), 0.72)
        st.hr.place(G(tip - F * 0.158, F, V3((-0.10, -0.42, -0.90))))
        lit((0.10, 1.7, 0.3), (0, 0, 1.58), 0.25, 24, warm, 0), lit((0, 1.4, 1.0), (2.9, -1.2, 0.0), 1.0, 56, amber, 1), lit((0, 1.5, 1.3), (0, -2.0, 0.9), 0.8, 15, pale, 2), lit((-0.7, 4.0, 1.5), (0.5, -1.2, 0.7), 0.5, 8, warm, 3)
    if w == "irons":
        y = cam[1]
        st.pc.pose(at(LX + 0.05, y + 1.34, 0.05), lean=0.05, nod=0.10, hands=(G(L(-0.150, -0.205, -0.86), Dv(0.55, -0.15, 0.80), Dv(0.1, -0.9, 0.1)), None))
        st.pc.hands[0].set((0.95, 0.98, 1.0, 1.05), 0.8), st.pc.look(0, -6, 0.85 * blink, 0.0)
        up = ease(t, t0 + 0.05, T("arr") - 0.10)
        jerk = 0.030 * math.exp(-5 * max(0.0, t - T("arr"))) * S(22 * max(0.0, t - T("arr"))) - 0.05 * ease(t, T("arr"), T("arr") + 0.12)
        for h, s in ((st.hl, -1), (st.hr, 1)):
            h.set((0.98, 1.02, 1.06, 1.10), 0.80)
            h.place(G(L(s * 0.082, -0.300 + 0.135 * up, -0.400 + jerk), Dv(-s * 0.16, 0.42, -0.88), Dv(s * -0.35, -0.86, -0.30)))
        bpy.context.view_layer.update()
        st.ir.set(*(h.root.matrix_world.normalized() @ tr((0, 0, -0.022)) for h in (st.hl, st.hr)))
        lit((LX, y + 1.3, 1.6), (0.9, -1.3, 0.8), 0.9, 20, pale, 0), lit(tuple(L(0, -0.2, -0.45)), (0.3, -0.2, 0.7), 0.5, 5, pale, 1)
    if w == "wall":                                             # three bounds and he is over my head
        st.moon.set(cam, (-1, 0.44, 0.345), 0.100, 0.24)
        k = (t1 - t0) / 3.75
        P_ = ((0.0, -9.6, 6.2, 0.0), (1.12, -4.2, 3.9, 6.4), (2.30, 3.75, 0.95, 4.15), (2.72, 3.75, 0.95, 0.0), (3.65, 7.4, -2.2, 4.6))
        v = u / k
        for (a, xa, ya, _), (b, xb, yb, h) in zip(P_, P_[1:]):
            if a <= v < b or b == P_[-1][0]:
                e = min(1.0, max(0.0, (v - a) / (b - a)))
                z = 4 * h * e * (1 - e)
                x_, y_, fl = LX + xa + (xb - xa) * e, ya + (yb - ya) * e, min(1, h) * S(PI * e) ** 0.5
                sq = 0.0 if h else S(PI * e)
                break
        J = at(x_, y_, PI / 2 - 0.10, z) @ rot(-0.10 + 0.35 * fl, 4, "X")
        st.jack.pose(J, drop=0.34 * sq + 0.10 * fl, lean=0.10 + 0.25 * sq, feet=((-0.12, -0.18 * fl, 0.24 * fl, 0.4 * fl), (0.12, 0.26 * fl, 0.32 * fl, 0.9 * fl)), knees=(0.35, 0.35), hands=(("swing", 0.5 * fl), ("swing", 0.5 * fl)), face=dict(smile=1.0, nod=0.0))
        st.cloak.set(st.jack.wear(), st.jack.K, t, op=0.5 + 0.7 * fl, fly=0.80 * fl, wind=1.0, lift=(0.85 * fl, 0.85 * fl), low=-9.0 if fl > 0.05 else 0.02 + 0.34 * sq)
        lit((LX + 2.0, 1.6, 1.6), (4.0, -3.0, 1.4), 1.4, 260, amber, 0)
    if w == "perch":
        g = T("spr") + 0.32
        sq, go = ease(t, g - 0.30, g), max(0.0, t - g)
        z = M.WH + 0.075 + 7.5 * go
        J = at(LX - 1.88, 9.0, 0.95, z)
        fl = min(1.0, go * 7)
        st.jack.pose(J, drop=(0.44 + 0.07 * sq) * (1 - 0.7 * fl), lean=(0.55 + 0.12 * sq) * (1 - fl), feet=((-0.13, -0.02, 0, 0), (0.13, -0.02, 0, 0)) if fl < 0.05 else ((-0.09, 0.02, -0.10, -0.6), (0.09, 0.10, -0.06, -0.6)), knees=(0.75 * (1 - fl), 0.75 * (1 - fl)),
                     hands=(None, None) if fl > 0.05 else tuple(G(J @ V3((s * 0.10, -0.235, 0.115)), J.to_3x3() @ V3((-s * 0.10, -0.25, -0.96)), J.to_3x3() @ V3((0, 0.95, -0.20))) for s in (-1, 1)),
                     face=dict(nod=-0.42 * (1 - fl) + 0.05 * S(1.1 * t), smile=0.6 + 0.5 * sq, lids=blink, yaw=-0.10), sparks=1.0)
        st.cloak.set(st.jack.wear(), st.jack.K, t, op=1.05 - 0.2 * fl, fly=0.0, wind=0.6, low=-9.0, wall=(LX - 2.01, LX - 1.75, z) if fl < 0.05 else None)
        lit(tuple(st.jack.eye), (1.1, -0.9, 0.2), 0.5, 11, warm, 0)
    if w in ("gate", "walk"):
        s = t - T("rang") + 0.12
        st.gate.set(False, 0.0, max(0.0, s) if w == "gate" and s > 0 else None)
        rat = 0.012 * S(38 * t) * (ease(t, T("v1"), T("v1") + 0.1) * (1 - ease(t, T("v1_e") - 0.2, T("v1_e") + 0.1)))
        if w == "gate":
            st.gate.leaf.rotation_euler.z = -abs(rat)
            jw = talk("jack")
            H = at(GX - 0.02, 0.62, 0.0)
            st.jack.pose(H, lean=0.03, hands=(G(V3((GX - 0.19, 0.180, 1.36)), V3((0.12, -0.30, 0.94)), V3((0.55, -0.80, -0.05))), None), sparks=0.0, face=dict(nod=0.40 - 0.05 * jw, jaw=0.5 * jw, lids=0.5))
            st.jack.g.hands[0].set((1.0, 1.02, 1.05, 1.08), 0.8)
            st.cloak.set(st.jack.wear(), st.jack.K, t, op=0.05, wind=0.25, low=0.02)
            lit((GX, 0.2, 1.4), (-1.6, -3.0, 1.2), 1.0, 9, warm, 0)
        else:
            q = 0.86 * u
            y = -5.05 + q
            J = at(GX + 0.02 + 0.03 * S(2.6 * u), y, PI + 0.03 * S(5.2 * u), 0.035 + 0.014 * abs(S(5.2 * u)))
            c = J @ V3((0.075, -0.335, 1.115))
            st.jane.pose(J, (G(c + J.to_3x3() @ V3((-0.120, -0.040, 0.020)), J.to_3x3() @ V3((0.45, -0.55, 0.70)), J.to_3x3() @ V3((0.75, 0.62, 0.0))), under(c, J.to_3x3() @ V3((-0.10, -0.99, 0.05)))), (0.60, 0.35, -0.70), nod=0.05, yaw=0.0, lids=blink, gaze=(0, 2), smile=0.0)
            st.jane.g.hands[0].set((0.24, 0.24, 0.26, 0.30), 0.10), carry(st.jane.g.hands[1])
            st.cn.set(tr(c) @ rot(PI / 2, 4, "Z"), 1.0, t, cam, 5.0, (0.0, 0.16))
            lit(tuple(st.jane.eye), (0.25, 0.75, -0.35), 0.35, 4.0, warm, 0), lit(tuple(st.jane.eye), (-1.2, 1.4, 0.8), 0.8, 10, warm, 1)
    if w == "chin":
        st.gate.set(False, 1.50)
        q, sm, up = ease(t, t0 + 0.05, T("chin") - 0.02), ease(t, T("wasnt") - 0.05, T("wasnt") + 0.75), ease(t, T("chin") - 0.55, T("chin") + 0.20)
        H = at(GX, 0.30, 0.0)
        c = V3((GX - 0.030, 0.30 - 0.265, 1.02 + 0.335 * q))
        st.jack.pose(H, lean=0.04, hands=(under(c, (0.22, -0.97, 0.08)), None), sparks=0.25 + 0.85 * sm, face=dict(nod=0.50 - 0.46 * up - 0.05 * sm, smile=1.12 * sm, jaw=0.16 * sm, lids=0.55 + 0.40 * up + 0.12 * sm, gaze=(0, 4 * (1 - up))))
        carry(st.jack.g.hands[0])
        st.cloak.set(st.jack.wear(), st.jack.K, t, op=0.12 + 0.26 * sm, wind=0.25)
        st.cn.set(tr(c) @ rot(PI, 4, "Z"), 1.0, t, cam, 1.25, glow=0.22)
        lit(tuple(st.jack.eye), (0.5, -1.2, 0.1), 0.6, 1.6, warm, 0)
    if w == "fire":
        st.gate.set(False, 1.75)
        a = T("fire")
        k = ease(t, a - 0.12, a + 0.42) * (1 - ease(t, t1 - 0.30, t1 + 0.2))
        inh = ease(t, t0, a - 0.10) * (1 - ease(t, a - 0.12, a + 0.05))
        H = at(GX, -0.42, 0.0)
        st.jack.pose(H, lean=-0.10 * inh + 0.16 * k, hands=(("swing", -0.45 * k), ("swing", -0.45 * k)), sparks=1.1, face=dict(nod=-0.16 * inh - 0.02 * k, jaw=0.35 * inh + 0.95 * k, lids=1.05, smile=0.3))
        st.cloak.set(st.jack.wear(), st.jack.K, t, op=0.45 + 0.6 * k, fly=0.45 * k, wind=0.3 + 0.9 * k, lift=(0.6 * k, 0.6 * k))
        st.br.set(st.jack.mouth, (0.04, -0.965, 0.26), k, t, cam, L=1.45, w=0.50, e=2.0, up=0.22)
        duck = ease(t, a - 0.05, a + 0.40)
        J = at(GX - 0.06, -1.86 - 0.26 * duck, PI, 0.03)
        ar = lambda s: G(J @ V3((s * 0.17, -0.24, 1.10 + 0.22 * duck)), J.to_3x3() @ V3((-s * 0.25, -0.22, 0.94)), J.to_3x3() @ V3((s * 0.10, -0.97, -0.10)))    # noqa: E731
        st.jane.pose(J @ tr((0, 0, -0.10 * duck)) @ rot(-0.24 * duck, 4, "X"), (ar(-1), ar(1)), (0.75, 0.30, -0.60), nod=0.05 + 0.10 * duck, lids=1.10, jaw=0.45 * duck, gaze=(0, 6))
        for h in st.jane.g.hands:
            h.set((0.10, 0.08, 0.10, 0.16), 0.05)
        lit((GX, -1.2, 1.4), (2.6, -0.3, 1.2), 1.0, 20 * (1 - 0.5 * k), warm, 0)
    if w == "slam":
        s = T("shut") + 0.02
        g = 1.45 * (1 - ease(t, s - 0.42, s)) + 0.05 * abs(S(18 * (t - s))) * math.exp(-7 * max(0.0, t - s)) * (t > s)
        st.gate.set(False, g)
        J = at(GX + 0.16, -1.15 + 0.22 * ease(t, s - 0.45, s), PI + 0.10, 0.03)
        push = ease(t, s - 0.45, s)
        st.jane.pose(J @ rot(0.12 * push, 4, "X"), tuple(G(J @ V3((q * 0.15, -0.30 - 0.14 * push, 1.14)), J.to_3x3() @ V3((0, -0.30, 0.95)), J.to_3x3() @ V3((0, -0.95, -0.30))) for q in (-1, 1)), (0.80, 0.30, -0.55), nod=0.04 - 0.30 * ease(t, s + 0.25, s + 0.8), lids=1.0)
        for h in st.jane.g.hands:
            h.set((0.08, 0.06, 0.08, 0.14), 0.05)
        j = s + 0.22                                            # up and away, white, without his cloak
        go = max(0.0, t - j)
        sq = ease(t, j - 0.26, j)
        fl = min(1.0, go * 8)
        H = at(GX - 0.26, 1.55, 0.0, 7.0 * go)
        st.jack.pose(H, drop=0.42 * sq * (1 - fl), lean=0.35 * sq * (1 - fl), knees=(0.5 * sq, 0.5 * sq), feet=((-0.095, 0.02, 0, 0), (0.095, -0.03, 0, 0)) if fl < 0.05 else ((-0.08, 0.02, -0.08, -0.7), (0.08, 0.06, -0.08, -0.7)), sparks=1.1, face=dict(smile=1.0, nod=0.1))
        st.heap.matrix_world = tr((GX + 0.34, 1.30, 0.0)) @ rot(0.5, 4, "Z")
        lit((GX, 0.2, 1.3), (-1.3, -2.4, 1.3), 0.9, 15, warm, 0), lit((GX - 0.26, 1.5, 1.4), (1.4, 0.4, 1.2), 0.6, 10, amber, 1)
    if w == "heap":
        st.gate.set(False, 0.55)
        st.heap.matrix_world = tr((GX + 0.10, 1.35, 0.0)) @ rot(2.4, 4, "Z")
        st.pc.pose(at(GX - 0.52, 2.10, 0.55), lean=0.10, nod=0.4, hands=(None, None)), st.pc.look(0, -20, 0.8, 0.0)
        lit((GX + 0.1, 1.3, 0.1), (-0.9, -0.6, 1.2), 0.7, 34, pale, 0)
    if w in COURT:
        lit((CX + 0.2, 1.2, 1.2), (-3.5, -0.6, 2.2), 1.6, 130, pale, 0), lit((CX, 2.4, 1.9), (1.2, -3.8, 0.9), 0.9, 30, warm, 1)
        jl, jn = talk("judge"), talk("jane")
        # the judge
        lean, kw = 0.0, dict(nod=0.16, lids=0.78 * blink, jaw=0.8 * jl)
        desk = 1.680
        hands = [V3((JX + s * 0.20, 2.36, desk + 0.028)) for s in (-1, 1)]
        if w == "judge1":
            q = ease(t, T("j1_e") + 0.05, T("j1_e") + 0.45)
            kw.update(yaw=-0.62 * q + 0.04, nod=0.10 + 0.04 * q, gaze=(-8 * q, 0))
        if w == "judge2":
            lean = ease(t, t0, T("j2") + 0.5)
            kw.update(nod=0.30 * lean + 0.06, lids=0.95 * blink, gaze=(0, 14 * lean))
        R = tr((JX, JY - 0.24 * lean, JZ - 0.06 * lean)) @ rot(0.16 * lean, 4, "X")
        hm = [G(h + V3((0, 0.085, 0.012)), V3((-s * 0.30, -0.94, -0.10)), V3((0, 0.05, -1))) for h, s in zip(hands, (-1, 1))]
        for h in st.judge.hand:
            h.set((0.34, 0.38, 0.42, 0.48), 0.30)
        if w == "free":                                         # he would rather be somewhere else
            q = ease(t, t0 + 0.1, t0 + 0.7)
            kw.update(nod=0.40 * q, lids=0.05 + 0.6 * (1 - q))
            hm[0] = G(V3((JX - 0.030, JY - 0.225, JZ - 0.175)), V3((0.12, 0.42, 0.90)), V3((0.05, 0.92, -0.38)))
            st.judge.hand[0].set((0.42, 0.55, 0.75, 0.85), 0.35)
        st.judge.set(R, hm, **kw)
        # her
        J = at(WX, WY, 0.40, WZ)
        kw = dict(nod=0.02, lids=blink, yaw=0.0)
        if w == "jane":
            q = ease(t, t0 + 0.05, t0 + 0.75)
            kw = dict(nod=0.10 * (1 - q) + 0.02 * S(1.2 * t), yaw=-0.45 * (1 - q), gaze=(10 * (1 - q), 1), lids=(0.75 + 0.22 * q) * blink, jaw=0.75 * jn, smile=0.05 + 0.25 * ease(t, T("g1_e") - 0.1, T("g1_e") + 0.4))
        J3 = J.to_3x3()
        st.jane.pose(J, tuple(G(J @ V3((s * 0.15, -0.300, 1.075)), J3 @ V3((-s * 0.25, -0.96, -0.12)), J3 @ V3((0, 0.10, -1))) for s in (-1, 1)), (0.65, 0.35, -0.65), **kw)
        for h in st.jane.g.hands:
            h.set((0.45, 0.48, 0.52, 0.56), 0.35)
        # the policeman, the table
        if w in ("dock", "judge1", "jane", "judge2"):
            st.pc.pose(at(CX + 1.12, 0.10, -0.42)), st.pc.look(0, 0, 0.9 * blink, 0.0)
            st.fold.matrix_world, st.tag.matrix_world = tr((CX + 0.18, 0.72, 0.757)), tr((CX + 0.14, 0.66, 0.846)) @ rot(0.35, 4, "Z") @ rot(0.15, 4, "X")
        if w == "dock":                                         # a small wave, as far as the chain goes
            wv = ease(t, T("idiot") - 0.35, T("idiot") + 0.10) * (1 - ease(t, t1 - 0.45, t1 + 0.1))
            a = [L(-0.095, -0.215 + 0.02 * wv, -0.46), L(0.085 + 0.012 * S(11 * t) * wv, -0.205 + 0.075 * wv, -0.46)]
            st.hl.set((0.55, 0.60, 0.66, 0.72), 0.45), st.hl.place(G(a[0], Dv(0.10, 0.62, -0.78), Dv(0.45, -0.70, -0.45)))
            st.hr.set(tuple(0.60 - 0.52 * wv + 0.05 * k for k in range(4)), 0.45 - 0.35 * wv)
            st.hr.place(G(a[1], Dv(-0.10 + 0.16 * S(11 * t) * wv, 0.62 + 0.36 * wv, -0.78 + 0.62 * wv), Dv(-0.45 + 0.40 * wv, -0.70 + 0.45 * wv, -0.45 - 0.50 * wv)))
            bpy.context.view_layer.update()
            st.ir.set(*(h.root.matrix_world.normalized() @ tr((0, 0, -0.022)) for h in (st.hl, st.hr)))
            lit(tuple(L(0, -0.2, -0.45)), (-0.4, 0.3, 0.6), 0.4, 6.5, pale, 2)
        if w in ("judge1", "judge2"):
            lit((JX, JY, JZ - 0.05), (0.75, -1.25, 0.35), 0.5, 11, warm, 2), lit((JX, JY, JZ), (-1.0, -0.7, 0.6), 0.5, 7, pale, 3)
        if w == "jane":
            lit(tuple(st.jane.eye), (0.75, -1.1, 0.3), 0.6, 9, warm, 2)
        if w == "try":
            out = T("c3_e") + 0.62
            H = at(CX + 0.13, -1.02, -0.04)
            tilt = ease(t, out + 0.25, out + 0.65)
            c = V3((CX - 0.030, -1.52, 1.395))
            st.pc.pose(H, lean=0.06, nod=0.08 + 0.10 * tilt, hands=(under(c, (0.10, -0.98, 0.10)), None), tilt=0.0)
            carry(st.pc.hands[0])
            bl = 1 - max(0.0, 1 - abs(t - out - 0.95) / 0.09) if t > out else 1.0
            st.pc.look(0, -9 - 5 * tilt * (t < out + 0.8) + 9 * ease(t, out + 0.8, out + 1.0), 0.86 * bl, 0.0)
            on = 1 - ease(t, out - 0.05, out + 0.03)
            b = ease(t, T("c3_e") + 0.12, T("c3_e") + 0.55)
            st.cn.set(tr(c) @ rot(PI, 4, "Z"), on, t, cam, 2.6, (0.10 * S(20 * t) * b, 0.95 * b))
            if t > T("c3_e") + 0.12:
                puffs(L(0.0, -0.075, -0.16), tuple(st.cn.tip - L(0.0, -0.075, -0.16)) if on > 0 else tuple(c + V3((0, 0.05, 0.16)) - L(0, -0.075, -0.16)), min(1.6, (t - T("c3_e") - 0.12) / 0.55), a=0.20)
            if t > out:
                wisp(c + V3((0, 0, 0.118)), t - out, 0.42)
            lit((CX + 0.1, -1.0, 1.70), (-0.8, -0.9, 0.5), 0.5, 7, pale, 2), lit((CX, -1.3, 1.5), (0.6, -0.8, 0.5), 0.4, 3.0, warm, 3)
        if w == "free":
            q = ease(t, t0 + 0.05, t0 + 0.65)
            st.ir.set(tr((CX - 0.050, -1.722, 1.1125)) @ rot(0.4, 4, "Z"), tr((CX + 0.075, -1.700, 1.1125)) @ rot(-0.9, 4, "Z"))
            for h, s in ((st.hl, -1), (st.hr, 1)):
                h.set((0.18, 0.20, 0.24, 0.30), 0.12)
                h.place(G(V3((CX + s * (0.085 + 0.055 * q), -1.900 - 0.02 * q, 1.17 + 0.085 * q + 0.006 * S(9 * t + s))), V3((-s * 0.05, 0.82, 0.50 + 0.2 * q)), V3((-s * 0.25, 0.45, -0.85))))
            lit((CX, -1.75, 1.15), (0.5, -0.5, 0.8), 0.4, 4.5, warm, 2)
        if w in ("give", "mine"):
            tk = ease(t, T("back") - 0.35, T("back") + 0.10)    # his hands, then mine
            up = ease(t, T("back") + 0.15, T("back") + 0.75) if w == "give" else 1.0
            if w == "give":
                c = V3((CX, -1.36 - 0.10 * tk, 1.285 + 0.02 * up)) + (L(0.0, -0.200, -0.50) - V3((CX, -1.46, 1.305))) * 0.45 * up
                H = at(CX + 0.06, -0.92, -0.05)
                st.pc.pose(H, lean=0.10, nod=0.12, hands=tuple(G((c if up <= 0 else V3((CX, -1.36 - 0.10 * (1 - up), 1.27 - 0.05 * up))) + V3((s * 0.105, 0.125 + 0.05 * up, -0.050 - 0.02 * up)), V3((-s * 0.10, -0.99, 0.02)), V3((0, 0, 1))) for s in (-1, 1)))
                for h in st.pc.hands:
                    h.set((0.10, 0.10, 0.12, 0.16), 0.55)
                st.pc.look(0, -12, 0.85 * blink, 0.0)
                Fm = tr(c) @ rot(0.12, 4, "X")
            else:
                c = L(0.0, -0.110, -0.560)
                Fm = tr(c) @ (CM.to_4x4() @ rot(-1.02, 4, "X"))
            st.fold.matrix_world = Fm
            st.tag.matrix_world = Fm @ tr((-0.055, -0.045, 0.087)) @ rot(0.25, 4, "Z") @ rot(0.12, 4, "X")
            R3 = Fm.to_3x3()
            for h, s in ((st.hl, -1), (st.hr, 1)):
                off = (1 - tk) * 0.16 if w == "give" else 0.0
                h.set((0.10, 0.10, 0.12, 0.16), 0.10)
                M_ = G(Fm @ V3((s * 0.135, -0.185 - off, -0.032 - 0.5 * off)), R3 @ V3((-s * 0.12, 0.99, 0.04)), R3 @ V3((0, 0, 1)))
                if w == "mine" and s == 1:                      # a thumb over the blue
                    q = ease(t, t0 + 0.25, t0 + 0.9)
                    rub = 0.018 * S(4.2 * t) * q
                    M_ = G(Fm @ V3((0.215 - 0.03 * q, -0.170 + rub, 0.150 - 0.035 * q)), R3 @ V3((-0.62, 0.62, -0.42)), R3 @ V3((-0.30, 0.28, -0.90)))
                    h.set((0.18, 0.20, 0.24, 0.30), 0.18)
                h.place(M_)
            lit(tuple(c), (-0.35, -0.25, 0.75), 0.4, 4.2 if w == "give" else 6.0, pale, 2), lit((CX + 0.06, -0.95, 1.7), (-0.7, -0.9, 0.4), 0.5, 7 if w == "give" else 0, warm, 3)
    if w == "home":
        s = 1.05 * u
        y = 6.4 + s
        H = at(LX + 0.12, y, PI)
        st.me.walk(H, s, nod=0.0, swing=0.02)
        st.me.look(0, 0, 0.9, 0.0)
        for o in st.me.parts():                                 # his arms stay under the cloak
            if o.name.startswith(("h_sleeve", "h_arm", "me_hand")):
                o.hide_render = True
        st.cloak.set(H @ tr((0, 0.01 * S(5.4 * s), 0.010 * abs(S(2.7 * s)))) @ rot(0.012 * S(2.7 * s), 4, "Y"), 1.19, t, op=0.30, wind=0.55, fly=0.03, z0=1.248, hem=0.12)
        g = ease(t, T("warm") - 0.15, T("warm") + 0.25)
        J = at(LX - 1.88, 12.4, 0.30, M.WH + 0.075)             # he would like it back
        st.jack.pose(J, drop=0.46, lean=0.55, knees=(0.75, 0.75), feet=((-0.13, -0.02, 0, 0), (0.13, -0.02, 0, 0)), hands=tuple(G(J @ V3((q * 0.10, -0.235, 0.115)), J.to_3x3() @ V3((-q * 0.10, -0.25, -0.96)), J.to_3x3() @ V3((0, 0.95, -0.20))) for q in (-1, 1)),
                     face=dict(nod=-0.35, yaw=0.10, tilt=0.22 * g, smile=0.3 + 0.6 * g), sparks=1.2)
        lit((LX - 1.8, 12.3, 3.0), (1.4, -1.4, 0.4), 0.6, 16, warm, 0), lit((LX + 0.1, y, 1.2), (1.0, -2.0, 1.4), 0.7, 18, amber, 1)
    if w == "bell":
        s = t - T("rang2") + 0.06
        st.ring.set(max(0.0, s))
        fk = 1 + 0.06 * S(9 * t) + 0.04 * S(15 * t)
        fill(st, 0, (IX - 0.52, -0.62, 1.44), (IX + 0.1, 0, 1.86), 0.05, 4.6 * fk, warm)
    else:
        st.ring.set(None)
    if w in MINE:
        st.gate.set(True)
        cp = L(-0.105, -0.205, -0.500)                          # my candle
        if w == "blow":
            cp = L(0.0, -0.165, -0.400)
        if w == "last":
            cp = L(-0.080, -0.200, -0.430)
        out = T("blew") + 0.26
        my = tr(cp) @ rot(PI / 2, 4, "Z")
        st.hl.place(under(cp, Dv(0.35, 0.10, -0.92), Dv(0, 1, 0.05))), carry(st.hl)
        if w == "door":
            q = ease(t, T("d3") - 0.1, T("d3") + 0.6)
            H = at(GX + 0.03, 0.62, 0.0)
            st.jack.pose(H, lean=0.03, hands=tuple(G(V3((GX + 0.03 + s * 0.20, 0.215, 1.150)), V3((-s * 0.10, -0.90, -0.42)), V3((0, 0.42, -0.90))) for s in (-1, 1)), sparks=0.9 * q, face=dict(nod=0.42 - 0.30 * q, tilt=0.20 * q, jaw=0.5 * talk("jack"), lids=0.8))
            for h in st.jack.g.hands:
                h.set((0.62, 0.66, 0.70, 0.75), 0.4)
            st.cn.set(my, 1.0, t, cam, 2.6)
            lit((GX, 0.4, 1.4), (-1.0, -2.2, 0.8), 0.8, 26, warm, 0)
        if w == "blow":
            b = ease(t, out - 0.42, out - 0.02)
            on = 1 - ease(t, out - 0.04, out + 0.04)
            if t < out - 0.2:                                   # still there, far behind the flame
                st.jack.pose(at(GX + 0.03, 0.62, 0.0), sparks=0.9, face=dict(nod=0.12, tilt=0.20))
                lit((GX, 0.4, 1.4), (-1.0, -2.2, 0.8), 0.8, 26, warm, 0)
            st.cn.set(my, on, t, cam, 2.2, (0.08 * S(21 * t) * b, 0.95 * b))
            if t > out - 0.42:
                tip = cp + V3((0, 0, 0.118))
                puffs(L(0, -0.075, -0.13), tuple(tip - L(0, -0.075, -0.13)), min(1.6, (t - out + 0.42) / 0.45), a=0.18 * (1 if on > 0.1 else 0.35))
            if t > T("v3") - 0.5:                               # two sparks, much closer than the gate
                st.jack.pose(at(GX + 0.045, cam[1] + 0.80, 0.0, 0.03), lean=0.06, sparks=1.0 * ease(t, T("v3") - 0.35, T("v3") + 0.25), face=dict(nod=0.02, jaw=0.6 * talk("jack"), lids=1.0))
            if t > out:
                wisp(cp + V3((0, 0, 0.118)), t - out, 0.16)
                lit(tuple(cp), (0.3, -0.3, 0.6), 0.5, 0.25, warm, 1)
        if w in ("own", "last"):
            a = T("own") - 0.04
            k = ease(t, a, a + 0.22) * (1 - ease(t, a + 0.70, a + 1.05))
            cl = ease(t, a + 0.62, a + 0.95)                    # my candle burns again, and it burns blue
            sm = ease(t, a + 0.75, a + 1.15)
            H = at(GX + 0.045, cam[1] + 0.80, 0.0, 0.03)
            pull = ease(t, T("v5") - 0.02, T("v5") + 0.62) if w == "last" else 0.0
            hd = None
            if w == "last":
                back = ease(t, T("cloak2") - 0.04, T("cloak2") + 0.22)
                grab = L(0.034, -0.112, -0.330) * (1 - back) + L(0.030, -0.066, -0.430) * back        # the clasp, and where he takes it
                p1 = grab + Dv(0.045, 0.004, -0.085)
                p = V3((GX + 0.34, cam[1] + 0.62, 1.05)).lerp(p1, pull)
                hd = G(p, Dv(-0.45, 0.10, 0.88).lerp(Dv(-0.46, -0.05, 0.88), pull), Dv(-0.10, 0.95, 0.10).lerp(Dv(-0.10, -0.99, -0.10), pull))
                st.tug.set(L(0.020, -0.165, -0.150), grab, Dv(1, 0, 0), Dv(-0.05, 0.96, 0.26), w=0.13, slack=1 - back)
                gr = ease(t, T("v5") + 0.52, T("v5") + 0.78)
                st.jack.g.hands[1].set(tuple(0.15 + 0.85 * gr + 0.03 * j for j in range(4)), 0.10 + 0.70 * gr)
            st.jack.pose(H, lean=0.06 + 0.04 * pull, hands=(None, hd), sparks=0.9 + 0.4 * sm,
                         face=dict(nod=0.02, jaw=max(0.92 * k, 0.20 * sm + 0.45 * talk("jack") * (w == "last")), smile=0.20 + 0.85 * sm, lids=1.0, tilt=-0.10 * sm, yaw=-0.10 * k))
            st.br.set(st.jack.mouth, V3((-0.60, -0.62, 0.02)), k, t, cam, L=0.62, w=0.30, e=0.26, up=0.24, fwd=0.24)
            if cl > 0.02:
                st.cb.set(my, cl, t, cam, 2.6, glow=0.34)
            else:
                st.cn.set(my, 0.0, t, cam)
            lit(tuple(st.jack.eye), (-0.35, -0.75, -0.42), 0.35, 1.5 * max(0.55 * k, cl), blue, 0), lit(tuple(st.jack.eye), (0.9, 0.5, 0.3), 0.6, 2.2 * max(k, cl), blue, 1)
    bpy.context.view_layer.update()
    d = st.cam_o.data.dof
    d.focus_distance = focus(st, f)
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * (3.0 if w == "last" else 1.0)


FOCUS = dict(wall=(LX + 0.5, 2.0, 3.0), gate=(GX, 0.4, 1.5), fire=(GX, -0.6, 1.5), slam=(GX, 0.0, 1.3), heap=(GX + 0.1, 1.35, 0.1), judge1=(JX, JY - 0.08, JZ), judge2=(JX, JY - 0.30, JZ), dock=(JX, 2.4, 2.0), bell=(IX + 0.11, -0.12, 1.80), door=(GX, 0.5, 1.5))


def focus(st, f):
    from mathutils import Vector as V3
    w, t0, t1 = shot(st.T, f["t"])
    t, T = f["t"], st.T
    d = lambda P: max(0.12, -(f["cam"].inverted() @ V3(P)).z)   # noqa: E731
    if w == "pub":
        q = ease(t, T("jack") + 0.05, T("jack") + 0.75)
        return d((0.0, 0.42, 0.78)) * (1 - q) + d((0.10, 1.62, 1.6)) * q
    if w == "irons":
        q = ease(t, T("arr") + 0.05, T("arr") + 0.5)
        return 0.46 * (1 - q) + 1.25 * q
    if w in ("perch", "chin"):
        return d(st.jack.eye) if w == "perch" and t < T("spr") + 0.22 or w == "chin" else 4.0
    if w in ("walk", "jane"):
        return d(st.jane.eye)
    if w == "try":
        return d((CX, -1.40, 1.5))
    if w == "free":
        return d((CX, -1.72, 1.12))
    if w in ("give", "mine"):
        return d(st.fold.matrix_world.translation)
    if w == "home":
        q = ease(t, T("warm") - 0.35, T("warm") + 0.25)
        return 2.9 + 3.4 * q
    if w == "blow":
        return 0.44
    if w == "own":
        return d(st.jack.eye)
    if w == "last":
        return d(st.jack.eye) - 0.14
    return d(FOCUS[w])


def movers(st):
    import soot as M
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(jack=st.jack.parts(), cloak=[st.cloak.o], jane=st.jane.parts(), judge=mesh(st.judge.root, *[h.root for h in st.judge.hand]), pc=st.pc.parts(), men=[o for p in st.men for o in p.parts()], me=st.me.parts(), cn=mesh(st.cn.root), cb=mesh(st.cb.root),
                mine=mesh(st.hl.root, st.hr.root), irons=mesh(*st.ir.c), fold=mesh(st.fold), gate=mesh(st.gate.root), lane=mesh(st.lane.root), court=mesh(st.court.root), pub=mesh(st.pub.root), mugs=mesh(*st.pub.mugs)), ("gt_", "ln_", "ct_", "pb_", "w_", "t_", "br", "sm", "mo_", "jk_spark")


ONE, AIR = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.06, fadein=0.03)
EP = dict(
    slug="policeman", look="soot", build=build, animate=animate, focus=focus, movers=movers, live=True, bed_vol=0.92,
    pairs=[("jack", "gate"), ("jack", "lane"), ("jack", "jane"), ("jack", "cn"), ("jack", "cb"), ("jack", "mine"), ("jack", "pub"), ("jane", "cn"), ("jane", "gate"), ("jane", "court"), ("judge", "court"), ("pc", "court"), ("pc", "cn"), ("pc", "fold"), ("pc", "irons"), ("mine", "irons"), ("mine", "fold"),
           ("mine", "cn"), ("mine", "cb"), ("mine", "court"), ("mine", "mugs"), ("men", "pub"), ("men", "mugs"), ("pc", "gate"), ("me", "lane"), ("cloak", "gate"), ("cloak", "jane")],
    choices=[], black_from=None, cap_y=[("c5-0.12", "c6-0.12", 1000), ("v5-0.12", "end+1", 1545)],
    say=[
        dict(id="a1", text="I told the whole pub I was Spring-heeled Jack.", pre=0.45, post=0.35, marks={"jack": "Jack"}), dict(id="a2", text="I was lying.", post=1.00),
        dict(id="a3", text="The next morning, they arrested me.", post=0.60, marks={"arr": "arrested"}),
        dict(id="b1", text="London, 1838. Something was jumping over garden walls.", post=0.40, marks={"jump": "jumping"}),
        dict(id="b2", text="It had red eyes. And people said it had springs in its boots.", post=0.45, marks={"eyes": "eyes", "spr": "boots"}),
        dict(id="b3", text="Then one night, a policeman rang at a young woman's gate.", post=0.30, marks={"rang": "rang"}),
        dict(id="v1", text="Bring me a light! We've caught Spring-heeled Jack!", voice="spring", gain=1.15, post=0.45),
        dict(id="b4", text="So she brought him a candle.", post=0.60),
        dict(id="b5", text="He held it under his chin. And he wasn't a policeman.", post=0.65, marks={"chin": "chin", "wasnt": "wasn't"}),
        dict(id="b6", text="He breathed blue fire.", post=1.00, marks={"fire": "blue"}),
        dict(id="c1", text="She slammed the gate. And all they ever found was his cloak.", post=0.40, marks={"shut": "slammed", "found": "all"}),
        dict(id="c2", text="And an idiot in a pub, who said it was him.", post=0.60, marks={"idiot": "idiot"}),
        dict(id="j1", text="Is this the man?", voice="judge", post=0.70), dict(id="g1", text="The man I saw breathed fire.", voice="alsop", post=0.55), dict(id="j2", text="Can you breathe fire?", voice="judge", post=0.55),
        dict(id="c3", text="I tried.", post=1.95),
        dict(id="c4", text="So they let me go. Really. You can look it up.", post=0.35),
        dict(id="c5", text="They even gave me my cloak back. The one from her gate.", post=0.35, marks={"back": "back"}),
        dict(id="c6", text="I didn't tell them it wasn't mine.", post=1.05),
        dict(id="d1", text="It was a good cloak. It was still warm.", gain=1.18, post=0.95, marks={"warm": "still"}),
        dict(id="d2", text="That night, somebody rang at my gate.", gain=1.15, post=0.85, marks={"rang2": "rang"}),
        dict(id="v2", text="Bring me a light.", voice="spring", gain=1.55, post=0.55),
        dict(id="d3", text="I knew that line. All of London knew that line.", post=0.35),
        dict(id="d4", text="So I was smart. I blew out my candle.", post=1.45, marks={"smart": "So", "blew": "out"}),
        dict(id="v3", text="Never mind.", voice="spring2", post=0.55), dict(id="v4", text="I brought my own.", voice="spring2", post=1.35, marks={"own": "own"}),
        dict(id="v5", text="And that's my cloak.", voice="spring2", post=0.15, marks={"cloak2": "cloak"}),
        dict(id="k1", hold=0.75),
    ],
    spoken={},
    camera=[
        ("0", *look((0.02, -0.42, 1.44), (0.01, 0.42, 0.80), 31, "cut")), ("jack-0.02", *look((0.02, -0.40, 1.43), (0.01, 0.44, 0.82), 32)), ("a2-0.05", *look((0.02, -0.56, 1.50), (0.02, 1.60, 1.32), 28)), ("a3-0.20", *look((0.00, -0.48, 1.52), (-0.03, 1.60, 1.38), 29)),
        ("a3-0.20", *look((LX, 1.0, 1.62), (LX + 0.02, 2.3, 1.42), 30, "cut")), ("b1-0.20", *look((LX, 1.10, 1.62), (LX + 0.02, 2.4, 1.47), 30)),
        ("b1-0.20", *look((LX + 6.6, -0.6, 1.2), (LX - 6.0, 5.0, 4.2), 31, "cut")), ("jump+0.25", *look((LX + 6.6, -0.6, 1.2), (LX - 6.0, 5.0, 4.1), 30)), ("b2-0.15", *look((LX + 6.7, -0.65, 1.1), (LX - 6.0, 5.0, 3.6), 26)),
        ("b2-0.15", *look((LX + 0.95, 6.3, 1.35), (LX - 1.80, 9.0, 3.02), 40, "cut")), ("spr+0.17", *look((LX + 0.80, 6.5, 1.40), (LX - 1.80, 9.0, 3.06), 42)), ("b3-0.20", *look((LX + 0.80, 6.5, 1.38), (LX - 1.70, 9.0, 3.40), 38)),
        ("b3-0.20", *look((GX + 0.30, -5.0, 1.52), (GX, 0.3, 1.50), 33, "cut")), ("v1-0.12", *look((GX + 0.20, -3.7, 1.52), (GX, 0.3, 1.52), 35)),
        ("v1-0.12", *look((GX + 0.16, -1.55, 1.56), (GX - 0.02, 0.4, 1.62), 40, "cut")), ("b4-0.15", *look((GX + 0.12, -1.40, 1.56), (GX - 0.02, 0.4, 1.64), 42)),
        ("b4-0.15", *look((GX - 0.24, 0.02, 1.46), (GX + 0.0, -5, 1.28), 36, "cut")), ("b5-0.12", *look((GX - 0.24, 0.06, 1.48), (GX + 0.0, -4, 1.38), 38)),
        ("b5-0.12", *look((GX + 0.18, -1.15, 1.50), (GX, 0.25, 1.52), 40, "cut")), ("wasnt-0.05", *look((GX + 0.12, -0.95, 1.52), (GX, 0.25, 1.60), 44)), ("fire-0.30", *look((GX + 0.08, -0.80, 1.55), (GX, 0.25, 1.66), 46)),
        ("fire-0.30", *look((GX + 3.40, -1.62, 1.42), (GX, -1.40, 1.38), 26, "cut")), ("c1-0.12", *look((GX + 3.20, -1.66, 1.40), (GX, -1.42, 1.42), 26)),
        ("c1-0.12", *look((GX + 0.55, -3.6, 1.45), (GX, 0.2, 1.42), 31, "cut")), ("found-0.25", *look((GX + 0.45, -3.4, 1.42), (GX, 0.2, 1.62), 31)),
        ("found-0.25", *look((GX + 1.05, 2.85, 0.92), (GX - 0.11, 1.44, 0.18), 34, "cut")), ("c2-0.12", *look((GX + 0.92, 2.65, 0.80), (GX - 0.13, 1.475, 0.16), 36)),
        ("c2-0.12", *look((CX - 0.02, -2.30, 1.66), (CX - 0.02, 1.8, 1.70), 28, "cut")), ("j1-0.12", *look((CX - 0.02, -2.22, 1.66), (CX - 0.02, 1.8, 1.72), 30)),
        ("j1-0.12", *look((CX + 0.10, 0.90, 2.10), (JX, JY, JZ - 0.10), 50, "cut")), ("g1-0.35", *look((CX + 0.07, 1.00, 2.10), (JX, JY, JZ - 0.09), 51)),
        ("g1-0.35", *look((CX - 0.62, -0.75, 1.66), (WX, WY, WZ + 1.36), 48, "cut")), ("j2-0.15", *look((CX - 0.68, -0.60, 1.67), (WX, WY, WZ + 1.38), 50)),
        ("j2-0.15", *look((CX - 0.04, 1.10, 2.02), (JX, JY - 0.1, JZ - 0.08), 56, "cut")), ("c3-0.15", *look((CX - 0.03, 1.22, 2.02), (JX, JY - 0.2, JZ - 0.09), 58)),
        ("c3-0.15", *look((CX, -2.12, 1.63), (CX + 0.02, -1.2, 1.56), 34, "cut")), ("c4-0.12", *look((CX, -2.08, 1.63), (CX + 0.02, -1.2, 1.57), 35)),
        ("c4-0.12", *look((CX - 0.02, -2.42, 1.62), (CX, -1.10, 1.30), 34, "cut")), ("c5-0.12", *look((CX - 0.02, -2.36, 1.62), (CX, -1.10, 1.32), 35)),
        ("c5-0.12", *look((CX, -2.02, 1.70), (CX + 0.02, -1.15, 1.36), 31, "cut")), ("c6-0.12", *look((CX, -2.00, 1.70), (CX + 0.02, -1.15, 1.36), 32)),
        ("c6-0.12", *look((CX, -2.02, 1.70), (CX, -1.50, 1.30), 27, "cut")), ("d1-0.20", *look((CX, -2.00, 1.70), (CX, -1.50, 1.30), 29)),
        ("d1-0.20", *look((LX + 0.62, 3.6, 1.72), (LX - 0.25, 9.0, 1.72), 31, "cut")), ("d2-0.15", *look((LX + 0.62, 7.3, 1.76), (LX - 0.55, 12.4, 2.15), 33)),
        ("d2-0.15", *look((IX - 0.10, -0.94, 1.63), (IX + 0.115, 0, 1.800), 44, "cut")), ("v2-0.25", *look((IX - 0.06, -0.86, 1.65), (IX + 0.120, 0, 1.790), 46)),
        ("v2-0.25", *look((GX + 0.05, -4.50, 1.60), (GX, 0, 1.38), 34, "cut")), ("smart-0.12", *look((GX + 0.05, -4.25, 1.60), (GX, 0, 1.40), 37)),
        ("smart-0.12", *look((GX + 0.05, -4.50, 1.60), (GX, 0, 1.40), 40, "cut")), ("own-0.06", *look((GX + 0.05, -4.46, 1.60), (GX, 0, 1.40), 40)),
        ("own-0.06", *look((GX + 0.05, -4.46, 1.60), (GX + 0.03, -3.66, 1.63), 37, "cut")), ("v5-0.12", *look((GX + 0.05, -4.44, 1.60), (GX + 0.03, -3.66, 1.64), 39)),
        ("v5-0.12", *look((GX + 0.05, -4.42, 1.60), (GX + 0.04, -3.66, 1.65), 40, "cut")), ("cloak2-0.02", *look((GX + 0.05, -4.40, 1.60), (GX + 0.04, -3.66, 1.65), 41)), ("cloak2+0.16", *look((GX + 0.05, -4.28, 1.57), (GX + 0.04, -3.66, 1.66), 41)), ("end", *look((GX + 0.05, -4.25, 1.57), (GX + 0.04, -3.66, 1.67), 42)),
    ],
    mix=[
        ("hearth", "0", "a3-0.20", 0.20, AIR), ("crowd_low", "0", "jack+0.25", 0.16, dict(fade=0.35, fadein=0.02)), ("news_down", "jack-0.14", "jack+1.40", 0.34, ONE), ("pub_laugh", "a2_e+0.04", "a3-0.18", 0.46, dict(loop=False, fade=0.05, fadein=0.01)),
        ("smoke_night", "a3-0.20", "c2-0.12", 0.26, AIR), ("irons_shut", "arr-0.04", "arr+1.34", 0.38, ONE),
        ("cloak_leap", "b1-0.18", "b1+1.42", 0.30, ONE), ("cloak_leap", "b1+1.42", "b1+3.02", 0.46, ONE), ("ball_stone", "jump-0.02", "jump+1.10", 0.40, ONE), ("cloak_leap", "jump+0.58", "jump+2.0", 0.56, ONE),
        ("wool_coat", "b2-0.10", "b2+2.80", 0.16, ONE), ("spring_up", "spr+0.12", "spr+1.60", 0.34, ONE), ("cloak_leap", "spr+0.28", "spr+1.60", 0.42, ONE),
        ("gate_ring", "rang-0.14", "rang+2.84", 0.46, ONE), ("iron_touch", "v1-0.05", "v1+2.4", 0.20, ONE), ("walkway_steps", "b4-0.15", "b5-0.12", 0.22, AIR), ("candle_flare", "chin-0.35", "chin+1.60", 0.22, ONE), ("mask_cloth", "wasnt-0.10", "wasnt+0.90", 0.20, ONE),
        ("breath_in", "fire-0.85", "fire-0.05", 0.40, dict(loop=False, fade=0.08, fadein=0.05)), ("blue_fire", "fire-0.14", "c1-0.05", 0.78, ONE), ("gate_slam", "shut", "shut+1.70", 0.66, ONE), ("cloak_leap", "shut+0.22", "found-0.10", 0.34, ONE), ("church_bell", "found-0.30", "c2+0.4", 0.20, dict(loop=False, fade=0.8, fadein=0.05)),
        ("clock_room", "c2-0.12", "d1-0.20", 0.26, AIR), ("keys_small", "idiot-0.35", "idiot+1.10", 0.26, ONE), ("puff_out", "c3_e+0.20", "c3_e+1.50", 0.50, ONE), ("irons_shut", "c4-0.16", "c4+1.20", 0.42, ONE), ("wool_coat", "back-0.45", "back+2.4", 0.32, ONE), ("mask_cloth", "c6+0.35", "c6+1.35", 0.24, ONE), ("mask_cloth", "c6+1.20", "c6+2.10", 0.18, ONE),
        ("smoke_night", "d1-0.20", "d2-0.15", 0.30, AIR), ("cobble_walk", "d1-0.20", "d2-0.15", 0.44, dict(loop=False, fade=0.05, fadein=0.02)), ("wool_coat", "warm-0.10", "d2-0.15", 0.18, dict(loop=False, fade=0.1, fadein=0.05)),
        ("hearth", "d2-0.15", "v2-0.25", 0.16, AIR), ("wire_bell", "rang2-0.06", "v2-0.10", 0.56, dict(loop=False, fade=0.15, fadein=0.002)),
        ("smoke_night", "v2-0.25", "blew+0.26", 0.30, AIR), ("puff_out", "blew-0.16", "blew+1.10", 0.52, ONE), ("smoke_night", "blew+0.26", "own-0.10", 0.13, dict(fade=0.05, fadein=0.3)), ("breath_cold", "v3-1.10", "v3-0.05", 0.26, dict(loop=False, fade=0.2, fadein=0.2)), ("breath_in", "own-0.62", "own-0.04", 0.36, dict(loop=False, fade=0.05, fadein=0.05)),
        ("blue_fire", "own-0.06", "own+1.10", 0.74, dict(loop=False, fade=0.35, fadein=0.002)), ("blue_hiss", "own+0.60", "own+2.10", 0.34, ONE), ("wool_coat", "v5+0.30", "cloak2-0.05", 0.20, dict(loop=False, fade=0.1, fadein=0.05)), ("cloth_tilt", "cloak2-0.55", "end", 0.44, dict(loop=False, fade=0.02, fadein=0.02)),
    ],
    sound=dict(drone=[("0", 0.12), ("a2", 0.06), ("a2_e+0.05", 0.10), ("a3", 0.30), ("b1", 0.34), ("jump", 0.42), ("b2", 0.36), ("spr", 0.44), ("b3", 0.26), ("v1", 0.36), ("b4", 0.24), ("b5", 0.34), ("chin", 0.40), ("wasnt", 0.56), ("fire", 0.40), ("c1", 0.36), ("found", 0.24), ("c2", 0.10), ("c3", 0.05), ("c4", 0.10),
                      ("c6", 0.24), ("d1", 0.32), ("warm", 0.46), ("d2", 0.18), ("rang2", 0.26), ("v2", 0.44), ("d3", 0.38), ("d4", 0.34), ("blew+0.3", 0.30), ("v3-0.4", 0.52), ("v4", 0.58), ("own", 0.50), ("v5", 0.56), ("cloak2", 0.62), ("end", 0.30)],
               booms=[("jump", 0.30), ("wasnt+0.05", 0.34), ("warm", 0.26), ("v3-0.30", 0.34), ("own", 0.40), ("cloak2", 0.42)], heart=[("d4", "own-0.1")], sting=[]),
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
