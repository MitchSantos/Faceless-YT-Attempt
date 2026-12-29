"""Nightmare Minutes EP118, told: our hairdresser is very good, and you may only look at her in the mirror. No gore, nobody is hurt in the pictures.
Rule for the pictures: YELLOW belongs only to what lives in her curlers."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))


def look(p, q, ln, roll=0.0, *cut):
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


SHOTS = (("0", "only1-0.45", "look"), ("only1-0.45", "a2-0.15", "only"), ("a2-0.15", "b1-0.15", "door"), ("b1-0.15", "nobody1-0.30", "street"), ("nobody1-0.30", "b2-0.15", "nobody"),
         ("b2-0.15", "curlers1-1.30", "glasses"), ("curlers1-1.30", "b3-0.15", "curlers"), ("b3-0.15", "stone1-0.75", "pigeon"), ("stone1-0.75", "c1-0.20", "stone"),
         ("c1-0.20", "brother1-0.85", "turn"), ("brother1-0.85", "c2-0.15", "brother"), ("c2-0.15", "spin1-0.55", "chairs"), ("spin1-0.55", "d1-0.15", "spin"),
         ("d1-0.15", "d2-0.15", "front"), ("d2-0.15", "school1-0.55", "mirror"), ("school1-0.55", "yawned1-1.05", "school"), ("yawned1-1.05", "e1-0.15", "yawned"),
         ("e1-0.15", "around1-0.45", "spins"), ("around1-0.45", "had1-0.60", "past"), ("had1-0.60", "e2-0.15", "had"), ("e2-0.15", "hot1-0.90", "rinse"), ("hot1-0.90", "fogged1-0.95", "hot"), ("fogged1-0.95", "e3-0.10", "fogged"),
         ("e3-0.10", "e4-0.10", "off"), ("e4-0.10", "f1-0.10", "still"), ("f1-0.10", "capes1-0.75", "hands"), ("capes1-0.75", "foot1-1.05", "capes"), ("foot1-1.05", "s1-0.08", "foot"), ("s1-0.08", "g1-0.12", "again"),
         ("g1-0.12", "d3-0.12", "back"), ("d3-0.12", "last1-0.55", "close"), ("last1-0.55", "h1-0.15", "coats"), ("h1-0.15", "myhair1-1.00", "done"), ("myhair1-1.00", "hers1-0.95", "myhair"), ("hers1-0.95", "h2-0.08", "hers"),
         ("h2-0.08", "i1-0.15", "waved"), ("i1-0.15", "sword1-0.35", "statue"), ("sword1-0.35", "shield1-0.30", "sword"), ("shield1-0.30", "haircut1-0.75", "shield"), ("haircut1-0.75", "i2-0.12", "haircut"),
         ("i2-0.12", "complained1-0.95", "says"), ("complained1-0.95", "i3-0.12", "complained"), ("i3-0.12", "wrong1-0.75", "own"), ("wrong1-0.75", "end", "wrong"))

YM = 2.266                                                      # the glass of the big mirrors
MEX, BRX, CY = 0.56, -0.56, 1.02
HX, HY = 0.62, 0.40                                             # where she stands and works
ROOM = 40.0                                                     # (nothing else is built; kept for the lamps)


def vm(p):
    """The place of a point in the mirror."""
    return (p[0], 2 * YM - p[1], p[2])


HZ = 0.080                                                      # her heels, behind our chairs
HEADW = (HX, HY + 0.02, 1.680)                                  # her head while she works
HEADC = (0.56, 1.60, 1.600)                                     # her head when she stands at the basin
EYES = (MEX, 1.045, 1.290)                                      # mine
BEYE = (BRX, 1.040, 1.235)                                      # my brother's


def shot(T, t):
    for a, b, n in SHOTS:
        if t < T(b) - 1e-6:
            return n, T(a), T(b)
    a, b, n = SHOTS[-1]
    return n, T(a), T(b)


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="curlers"))
    v = vm
    whirl = []                                                  # what my brother sees: the mirror, me, and then ...
    for i in range(21):
        u = i / 20
        y = math.radians(-196 + 286 * (u ** 1.06))
        whirl.append((f"%{u:.4f}", (BEYE[0] + 0.05 * math.sin(y), BEYE[1] + 0.05 * math.cos(y) - 0.02, 1.24), (BEYE[0] + 2 * math.sin(y), BEYE[1] + 2 * math.cos(y), 1.30), 21))
    A = dict(
        look=[("%0", (0.17, 1.00, 1.62), v((0.555, 1.62, 1.500)), 64), ("%1", (0.18, 1.06, 1.62), v((0.555, 1.62, 1.510)), 70)],
        only=[("%0", (0.02, 0.35, 1.62), v((0.44, 1.62, 1.58)), 44), ("%1", (-0.22, -0.55, 1.62), v((0.30, 1.62, 1.50)), 36)],
        door=[("%0", (4.30, -1.95, 1.50), (2.66, -1.60, 1.42), 38), ("%1", (3.90, -1.85, 1.48), (2.66, -1.60, 1.43), 42)],
        street=[("%0", (10.6, -1.6, 1.55), (2.7, -0.10, 1.80), 31), ("%1", (9.6, -1.4, 1.55), (2.7, -0.08, 1.72), 34)],
        nobody=[("%0", (0.85, 0.35, 1.50), (-1.35, -1.55, 1.18), 29), ("%1", (0.55, 0.10, 1.52), (-1.35, -1.55, 1.24), 32)],
        glasses=[("%0", (0.17, 1.00, 1.58), v((0.555, 1.62, 1.50)), 60), ("%1", (0.18, 1.08, 1.60), v((0.555, 1.62, 1.515)), 68)],
        curlers=[("%0", (0.92, 0.62, 1.86), (0.565, 1.62, 1.640), 46), ("%1", (0.88, 0.78, 1.83), (0.560, 1.62, 1.650), 50)],
        pigeon=[("%0", (-1.70, -1.04, 1.41), (-2.80, -0.60, 1.165), 44), ("%1", (-2.06, -0.98, 1.32), (-2.80, -0.592, 1.160), 54)],
        stone=[("%0", (-2.30, -0.98, 1.25), (-2.80, -0.585, 1.158), 45), ("%1", (-2.34, -0.96, 1.25), (-2.80, -0.580, 1.164), 51)],
        turn=[("%0", (0.10, -1.35, 1.22), (2.60, -1.60, 0.98), 27), ("%1", (0.35, -1.38, 1.18), (2.60, -1.60, 0.98), 29)],
        brother=[("%0", (0.42, -1.62, 0.99), (1.80, -1.73, 0.90), 32), ("%1", (0.52, -1.64, 0.98), (1.80, -1.75, 0.91), 34)],
        chairs=[("%0", (-0.95, -1.45, 1.45), (-0.30, 1.05, 0.98), 29), ("%1", (-0.80, -1.15, 1.42), (-0.32, 1.05, 1.00), 31)],
        spin=[("%0", (-0.56, 0.72, 2.80), (-0.56, 1.03, 0.90), 24), ("%1", (-0.56, 0.74, 2.60), (-0.56, 1.03, 0.90), 25)],
        front=[("%0", (0.02, -0.15, 1.50), v((0.54, 0.80, 1.41)), 60), ("%1", (0.04, -0.02, 1.50), v((0.55, 0.80, 1.43)), 66)],
        mirror=[("%0", EYES, v((0.585, 0.70, 1.44)), 62), ("%1", (EYES[0], EYES[1] + 0.05, EYES[2]), v((0.590, 0.62, 1.46)), 70)],
        school=[("%0", (0.10, 0.10, 1.46), v((0.545, 0.96, 1.33)), 66), ("%1", (0.12, 0.18, 1.46), v((0.545, 0.96, 1.34)), 72)],
        yawned=[("%0", (0.40, 1.60, 1.66), v((0.60, HY + 0.05, 1.735)), 120), ("%1", (0.41, 1.66, 1.67), v((0.605, HY + 0.05, 1.765)), 168)],
        spins=[("%0", (-1.45, -0.72, 1.62), (-0.20, 1.02, 1.02), 27), ("%1", (-1.30, -0.62, 1.58), (-0.16, 1.02, 1.04), 28)],
        past=[("%0", (1.18, -0.20, 1.80), (-0.42, 0.98, 1.22), 34), ("%1", (1.13, -0.14, 1.78), (-0.44, 0.98, 1.22), 37)],
        had=[("%0", (EYES[0] - 0.06, EYES[1] + 0.05, 1.42), v((HX, HY, 1.655)), 86), ("%1", (EYES[0] - 0.06, EYES[1] + 0.12, 1.43), v((HX, HY, 1.665)), 102)],
        rinse=[("%0", (0.38, 1.02, 2.02), (0.47, 1.60, 1.12), 28), ("%1", (0.40, 1.08, 1.98), (0.48, 1.60, 1.12), 29)],
        hot=[("%0", (0.10, 0.30, 1.70), v((0.60, 1.00, 1.50)), 52), ("%1", (0.12, 0.40, 1.70), v((0.60, 1.00, 1.52)), 58)],
        fogged=[("%0", (0.10, 0.62, 1.60), v((0.66, 0.80, 1.665)), 92), ("%1", (0.12, 0.70, 1.60), v((0.66, 0.80, 1.670)), 108)],
        off=[("%0", (0.08, 0.50, 1.58), v((0.63, 0.80, 1.600)), 74), ("%1", (0.10, 0.62, 1.59), v((0.66, 0.80, 1.660)), 100)],
        still=whirl,
        hands=[("%0", (0.40, 2.14, 1.40), (0.555, 1.00, 1.075), 49), ("%1", (0.42, 2.10, 1.39), (0.555, 1.00, 1.060), 52)],
        capes=[("%0", (0.22, 2.08, 1.36), (0.560, 1.14, 1.030), 36), ("%1", (0.24, 2.04, 1.34), (0.560, 1.14, 1.000), 38)],
        foot=[("%0", (0.20, 1.72, 1.42), (0.24, 1.12, 0.36), 25), ("%1", (0.02, 1.72, 1.32), (0.02, 1.14, 0.36), 26)],
        again=[("%0", (-0.70, 2.06, 1.52), (-0.56, 1.02, 1.12), 27), ("%1", (-0.70, 2.04, 1.52), (-0.56, 1.02, 1.12), 28)],
        back=[("%0", (0.10, 0.60, 1.62), v((0.60, HY, 1.600)), 74), ("%1", (0.12, 0.72, 1.63), v((0.61, HY, 1.635)), 96)],
        close=[("%0", EYES, v((0.59, 0.62, 1.46)), 66), ("%1", (EYES[0], EYES[1] + 0.05, EYES[2]), v((0.60, 0.52, 1.53)), 82)],
        coats=[("%0", (-0.35, 0.05, 1.45), (-1.35, -1.55, 1.12), 32), ("%0.55", (-0.55, -0.20, 1.46), (-1.35, -1.55, 1.24), 36), ("%1", (-0.75, -0.52, 1.50), (-1.35, -1.55, 1.42), 46)],
        done=[("%0", (0.10, -0.10, 1.52), v((0.52, 0.80, 1.40)), 46), ("%1", (0.12, 0.02, 1.52), v((0.52, 0.80, 1.42)), 48)],
        myhair=[("%0", (0.20, 1.16, 1.42), v((0.62, 0.76, 1.455)), 74), ("%1", (0.20, 1.22, 1.42), v((0.66, 0.76, 1.450)), 88)],
        hers=[("%0", (0.18, 1.10, 1.56), v((0.72, 0.30, 1.750)), 84), ("%1", (0.18, 1.18, 1.56), v((0.74, 0.30, 1.765)), 98)],
        waved=[("%0", (0.68, -0.42, 1.94), (0.62, 0.42, 1.745), 46), ("%1", (0.67, -0.34, 1.92), (0.62, 0.42, 1.750), 49)],
        statue=[("%0", (6.6, 1.55, 1.30), (2.6, 0.12, 1.42), 28), ("%1", (6.0, 1.40, 1.30), (2.6, 0.14, 1.44), 29)],
        sword=[("%0", (3.55, -0.42, 1.90), (2.30, 0.04, 2.06), 34), ("%1", (3.50, -0.38, 1.94), (2.32, 0.04, 2.10), 36)],
        shield=[("%0", (4.10, 0.95, 1.50), (2.70, 0.42, 1.32), 36), ("%1", (3.92, 0.90, 1.48), (2.70, 0.42, 1.32), 40)],
        haircut=[("%0", (3.30, 0.46, 1.80), (2.32, 0.19, 1.80), 46), ("%1", (3.16, 0.40, 1.80), (2.32, 0.19, 1.80), 56)],
        says=[("%0", (0.00, 0.30, 1.60), v((0.46, 1.20, 1.45)), 54), ("%1", (0.04, 0.42, 1.60), v((0.46, 1.20, 1.48)), 60)],
        complained=[("%0", (3.12, 0.52, 1.72), (2.40, 0.20, 1.725), 56), ("%1", (3.04, 0.48, 1.72), (2.40, 0.20, 1.725), 66)],
        own=[("%0", (3.95, 0.78, 1.42), (2.72, 0.44, 1.31), 42), ("%1", (3.55, 0.66, 1.38), (2.72, 0.44, 1.31), 52)],
        wrong=[("%0", (3.50, 0.60, 1.38), (2.72, 0.44, 1.31), 54), ("%1", (3.36, 0.56, 1.37), (2.72, 0.46, 1.32), 66)],
    )
    out = []
    for a, b_, w in SHOTS:
        t0, t1 = T(a), T(b_)
        n0 = len(out)
        for i, (k, p, q_, ln, *r) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k[1:]) if k[0] == "%" else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(r or (0.0,)), *(("cut",) if i == 0 and t0 > 0 else ()))))
        for i in range(n0 + 1, len(out)):                       # inside a shot the camera turns the short way round
            k, p, y, *z = out[i]
            out[i] = (k, p, y - 360 * round((y - out[i - 1][2]) / 360), *z)
    return out


def glows():
    """Two eyes in the steam."""
    import hunan as HU
    L = [HU.halo(f"sl_hl{i}", (1.0, 0.70, 0.06)) for i in range(2)]
    return [lambda at, cam=(0, 0, 0), r=0.03, k=0.0, h=h: h((0, 0, -300) if at is None else at, cam, r, k) for h in L]


def build(st):
    import bpy
    import birch as BI
    import nstage
    import salon as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 2400
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}
    st.make = dict(sh=lambda: M.Shop(m), me=lambda: M.Boy(m, "me118", 0.84, "sl_jump", "sl_jumpd", "sl_cape", "sl_hairk"), br=lambda: M.Boy(m, "br118", 0.64, "sl_rust", "sl_rustd", "sl_cape2", "sl_hairb"),
                   he=lambda: M.Her(m), co=lambda: M.coats_(m), hr=lambda: M.Hero(m), pg=lambda: M.pigeon_(m), fl=lambda: M.fly_(m), hm=lambda: M.handmirror_(m), cb=lambda: M.comb_(m), sc=lambda: M.Shears(m),
                   ho=lambda: M.Hose(m), pf=lambda: M.E.Puffs("sl_steam", 7, True), hl=lambda: glows())
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(5)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.3))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces, sc.cycles.max_bounces = 1, 6, 9
    sc.cycles.transparent_max_bounces = 24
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


WARM, PALE, COOL, COLD = (1.0, 0.76, 0.50), (1.0, 0.92, 0.80), (0.82, 0.92, 1.0), (0.66, 0.82, 0.92)


def animate(st, f):
    import birch as BI
    import salon as M
    from mathutils import Matrix, Vector as V3
    PI, S, C, G2 = math.pi, math.sin, math.cos, math.pi / 2
    tr, rot, B = Matrix.Translation, Matrix.Rotation, M.B
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    e_ = max(0.0, min(1.0, (t - t0) / (t1 - t0)))
    CM = f["cam"]
    cam = V3(CM.translation)
    sc, m = st.sc, st.m
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
        calm()
    if not hasattr(st, "says"):
        st.says = {k: BI.words("curlers", (k,)) for k in ("d1", "s1", "d3")}
    g = st.got
    sh, me, br, he, co, hr, pg, fl, hm, cb, sx, ho, pf = (g[k] for k in ("sh", "me", "br", "he", "co", "hr", "pg", "fl", "hm", "cb", "sc", "ho", "pf"))
    hl = g["hl"]
    for h in hl:
        h(None)
    # ---- everything away
    me.hide(), br.hide(), he.hide()
    for q in (co, pg, fl, hm, cb, hr.e):
        q.matrix_world = M.FAR
    sx.set(), ho.set(), pf.hide()
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    m["_fog"].default_value = m["_fog2"].default_value = m["_wet"].default_value = 0.0
    m["_iris"].default_value = 0.55
    sh.door.rotation_euler.z = 0.0
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.3) - 1.7) / 0.085)    # noqa: E731
    mix = lambda a, b, k: a + (b - a) * k    # noqa: E731
    mix3 = lambda a, b, k: tuple(mix(p, q, k) for p, q in zip(a, b))    # noqa: E731
    lips = lambda k: BI.talk(st.says[k], t)    # noqa: E731

    # ---- light
    def haze(c):
        c = tuple(round(q, 3) for q in c)
        if st.__dict__.get("fog") != c:
            st.fog = c
            BI.mist(c)

    def light(lo, hi, fog, e, col, d, x, am, big=0.05):
        st.sky(lo, hi, 1.0), haze(fog)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, col, big
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        sc.view_settings.exposure, st.amb.default_value = x, am

    def shop(x=0.0, k=1.0, statue=True, warm=0.0):
        """Inside, on a bright Saturday."""
        light((0.62, 0.66, 0.66), (0.42, 0.52, 0.60), (0.55, 0.58, 0.58), 3.4, (1.0, 0.93, 0.82), (-0.62, 0.30, -0.62), 0.42 + x, 0.85)
        F(0, (0.0, 1.80, 2.72), (0.0, 0.7, 1.1), 1.5, 46 * k, (1.0, 0.89, 0.79)), F(1, (0.0, -0.9, 2.82), (0.0, -0.3, 0.0), 2.4, 60 * k, (1.0, 0.94, 0.87))
        m["_bulb"].default_value = 3.2
        if statue:
            hr.e.matrix_world = tr((2.30, 0.20, 0.31)) @ rot(G2, 4, "Z")
        co.matrix_world = tr((-1.35, -1.55, 0)) @ rot(PI - 0.62, 4, "Z")
        sh.hood.location = (1.90, -1.35, 0)
        pg.matrix_world = tr((-2.815, -0.60, 1.0460)) @ rot(G2 + 0.35, 4, "Z")

    def street(x=0.0):
        light((0.66, 0.70, 0.68), (0.36, 0.48, 0.60), (0.60, 0.62, 0.58), 4.2, (1.0, 0.92, 0.80), (-0.70, 0.34, -0.62), 0.22 + x, 0.95)
        F(1, (0.0, -0.9, 2.82), (0.0, -0.3, 0.0), 2.4, 60, (1.0, 0.94, 0.87)), F(0, (0.0, 1.80, 2.72), (0.0, 0.7, 1.1), 1.5, 46, (1.0, 0.89, 0.79))
        m["_bulb"].default_value = 3.2
        hr.e.matrix_world = tr((2.30, 0.20, 0.31)) @ rot(G2, 4, "Z")
        co.matrix_world = tr((-1.35, -1.55, 0)) @ rot(PI - 0.62, 4, "Z")

    def key(k, q, e, side=0.7, up=0.5, dist=1.4, size=0.6, col=PALE):
        """A lamp beside the camera: side in radians (+ to the camera's right)."""
        q = V3(q)
        d = V3((cam.x - q.x, cam.y - q.y, 0)).normalized()
        s_ = V3((-d.y, d.x, 0))
        F(k, q + (d * C(side) + s_ * S(side)) * dist + V3((0, 0, up)), q, size, e, col)

    def front(e=16, z=1.45, x=0.60, y=1.95, col=PALE, to=0.55):
        """Light from the mirror's side on whoever looks into it."""
        F(2, (x, y, z + 0.35), (x, to, z), 0.8, e, col)

    # ---- hands and people
    def own(L):
        def put(X):
            R = X.to_3x3().normalized()
            return tuple(None if q is None else q if isinstance(q, Matrix) else B.grip(X @ V3(q[0]), (R @ V3(q[1])).normalized(), (R @ V3(q[2])).normalized()) for q in L)
        return put

    mir = lambda q: tuple((-p[0], p[1], p[2]) for p in q)    # noqa: E731
    both = lambda q: (q, mir(q))    # noqa: E731
    mixh = lambda A_, B_, k: tuple(tuple(tuple(V3(p).lerp(V3(q), k)) for p, q in zip(a, b)) for a, b in zip(A_, B_))    # noqa: E731
    HANG = both(((-0.250, -0.03, 0.800), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)))
    FOLD = (((-0.105, -0.262, 1.055), (0.92, -0.22, 0.06), (0.10, 0.98, -0.10)), ((0.115, -0.300, 1.085), (-0.92, -0.18, 0.08), (-0.10, 0.98, -0.10)))
    SOFT = ((0.30, 0.34, 0.38, 0.42), 0.35)
    FLAT = ((0.10, 0.12, 0.14, 0.18), 0.25)
    PINCH = ((0.72, 0.95, 1.10, 1.20), 0.80)
    FIST = ((1.02, 1.05, 1.08, 1.12), 0.85)

    def hair(x, y, z, s=1.0, a=0.0):
        """Her two hands at a head at (x, y, z), from behind: the world matrices, own right (picture +X) first."""
        d = 0.012 * S(2.3 * t + a)
        return (B.grip(V3((x + 0.150, y - 0.135 + d, z + 0.020)), V3((-0.42, 0.88, 0.16)), V3((-0.88, -0.40, -0.22))), B.grip(V3((x - 0.150, y - 0.135 - d, z + 0.005)), V3((0.42, 0.88, 0.16)), V3((0.88, -0.40, -0.22))))

    def her(x, y, turn=PI, hands=HANG, lean=0.0, face=None, curls=SOFT, z=None, **kw):
        """She. hands: her own frame or world matrices; curls: one set for both or one each."""
        z = (HZ if w not in ("look", "only", "glasses", "curlers", "says", "wrong") else 0.0) if z is None else z
        X = tr((x, y, z)) @ rot(turn, 4, "Z")
        fc = dict(lids=0.92 * (1 - blink(0.7)), smile=0.35, jaw=0.0, nod=0.0, yaw=0.0)
        fc.update(face or {})
        for h, q in zip(he.p.g.hands, curls if isinstance(curls[0][0], tuple) else (curls, curls)):
            h.set(*q)
        kw.setdefault("hint", (0.75, 0.45, -0.55))
        he.pose(X, fc, t=t, lean=lean, hands=own(hands)(X), **kw)
        return X

    def comb():
        """The comb: at the side of my head, its end between her right finger and thumb."""
        cb.matrix_world = tr((0.678, 0.980 + 0.012 * S(2.3 * t), 1.392)) @ rot(G2 - 0.10, 4, "Y")

    def boy(p, spin=0.0, face=None, blinks=0.0, **kw):
        fc = dict(lids=1 - blink(blinks), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(face or {})
        p.sit(kw.pop("x", MEX if p is me else BRX), kw.pop("y", CY), spin, face=fc, **kw)

    def walk(p, x, y, turn, d=None, hands=HANG, signs=("rest", "rest"), face=None, blinks=0.0, **kw):
        q = p.p
        for h, s_ in zip(q.g.hands, signs):
            h.sign(*(s_ if isinstance(s_, tuple) else (s_,)))
        X = tr((x, y, 0)) @ rot(turn, 4, "Z") @ Matrix.Scale(q.k, 4)
        fc = dict(lids=1 - blink(blinks), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(face or {})
        kw.setdefault("hint", (0.55, 0.35, -0.60))
        p.stand(x, y, turn, hands=own(hands)(X), step=d, face=fc, **kw)
        return X

    def steam(P, r, a, seed=0.0):
        """White steam that rises from P."""
        for i in range(7):
            u = (0.42 * t + i / 7 + seed) % 1.0
            p = V3(P) + V3((0.10 * S(2.1 * i + 1.2 * t) * (0.4 + u), 0.06 * C(1.7 * i + t), 0.62 * u))
            pf.set(i, p, cam, r * (0.5 + 0.9 * u), a * S(PI * u) ** 0.8, (0.80, 0.82, 0.82), 0.35 * t + i)

    def aim(p, seen, eye):
        """The hand mirror at p, turned so that the eye sees what is at 'seen' in it."""
        p = V3(p)
        n = ((V3(seen) - p).normalized() + (V3(eye) - p).normalized()).normalized()
        q = (-n).to_track_quat("Y", "Z").to_matrix().to_4x4()
        q.translation = p
        return q

    def holdmirror(X):
        """Her right hand round the handle of the mirror X."""
        a = (X.to_3x3() @ V3((0, 0, 1))).normalized()
        n = (X.to_3x3() @ V3((0, 1, 0))).normalized()           # the back of the mirror
        x_ = a.cross(n).normalized()
        return a, n, x_

    hero, wide = (0, 0, 1), 1.0
    v = lambda p: vm(tuple(p))    # noqa: E731
    HEAD = lambda dz=0.0: v(V3(he.p.h.head.matrix_world.translation) + V3((0, 0, dz)))    # noqa: E731
    # ================================================================ the rule of the house
    if w in ("look", "only", "glasses", "curlers"):
        shop()
        q = ease(t, 0.25, 0.9) if w == "look" else 1.0
        if w == "glasses":                                      # she pushes them up with one finger
            k = ease(t, T("glasses1") - 0.45, T("glasses1") - 0.05) * (1 - ease(t, T("glasses1") + 0.75, T("glasses1") + 1.2))
            H1 = mixh(FOLD, (((-0.089, -0.212, 1.462), (0.62, 0.28, 0.73), (-0.35, 0.93, -0.06)), FOLD[1]), k)
            her(0.555, 1.56, PI, hands=H1, face=dict(smile=0.30, yaw=0.06, nod=0.05 - 0.05 * k), curls=(((0.04, 1.25, 1.35, 1.40), 0.9) if k > 0.3 else SOFT, SOFT))
            he.glasses("on", down=0.55 * (1 - k) if t < T("glasses1") + 0.3 else 0.0)
        else:
            her(0.555, 1.56, PI, hands=FOLD, face=dict(smile=0.20 + 0.28 * q, yaw=0.10 * S(0.8 * t), nod=0.04 - 0.05 * q, tilt=0.05 * q), tails=0.0)
            he.glasses("on")
        if w == "curlers":                                      # one of them turns over in its sleep
            k = ease(t, T("curlers1") - 0.25, T("curlers1") + 0.35) * (1 - ease(t, T("curlers1") + 0.95, T("curlers1") + 1.35))
            if k > 0.02:
                he.tail(3, k, t), he.tail(9, 0.6 * k, t + 0.8)
            F(3, (1.5, 0.3, 2.5), (0.56, 1.6, 1.65), 0.7, 12, PALE)
            hero, wide = (0.560, 1.50, 1.66), 0.8
        else:
            front(7, 1.55, 0.35, 2.10, PALE, 1.5)
            hero, wide = HEAD(0.02), 0.9 if w != "only" else 1.2
    elif w in ("door", "street"):
        street(0.0 if w == "door" else -0.05)
        if w == "door":
            F(3, (5.0, -2.6, 2.2), (2.66, -1.6, 1.4), 1.0, 60, PALE)
            hero, wide = (2.68, -1.6, 1.44), 1.0
        else:
            F(3, (6.5, 1.8, 2.6), (2.5, 0.0, 1.5), 1.8, 150, PALE)
            hero, wide = (2.7, 0.0, 1.8), 1.6
    elif w == "nobody":
        shop(0.05)
        F(3, (0.9, -0.2, 2.2), (-1.35, -1.55, 1.4), 0.8, 26, PALE)
        hero, wide = (-1.30, -1.45, 1.4), 1.1
    elif w in ("pigeon", "stone"):
        shop(0.0)
        fl.matrix_world = pg.matrix_world @ tr((0.004, 0.048, 0.1755)) @ rot(-0.10, 4, "X") @ rot(0.5, 4, "Z") @ Matrix.Scale(1.9, 4)
        F(3, (-1.9, -1.7, 2.0), (-2.80, -0.60, 1.15), 0.6, 15 if w == "stone" else 13, PALE)
        hero, wide = (-2.75, -0.62, 1.19), 0.9 if w == "stone" else 1.2
    # ================================================================ our turn
    elif w in ("turn", "brother"):
        shop(0.0)
        k = ease(t, T("c1") - 0.35, T("c1") + 0.55)
        sh.door.rotation_euler.z = -1.62 * k                    # outward: nobody may stand in its way
        d = min(max(0.0, 0.88 * (t - T("c1") - 0.20)), 1.95)
        ahead = 0.44 * (1 - ease(t, T("brother1") - 0.95, T("brother1") + 0.95))      # one after the other through the door, then side by side
        sh.hood.location = (1.46, -0.72, 0)                     # out of the way
        walk(me, 3.75 - d, -1.50 + 0.20 * ease(d, 1.40, 1.95), -G2 + 0.06, d, face=dict(gaze=(0.15 * S(1.7 * t), 0.15), smile=0.05), head=0.20 * S(1.1 * t), nod=-0.03)
        hop = 0.045 * abs(S(7.5 * t)) if w == "brother" else 0.0
        walk(br, 3.78 + ahead - d, -1.64 - 0.20 * ease(d - ahead, 1.10, 1.70), -G2 - 0.06, d + 0.50 - ahead, face=dict(smile=0.75, jaw=0.25 if w == "brother" else 0.0, gaze=(0.0, 0.1)), z=hop, blinks=0.9, nod=-0.05)
        F(3, (0.3, -1.0, 2.1), (2.0, -1.7, 0.95), 0.8, 24, PALE)
        hero, wide = ((max(1.7, 3.3 - d), -1.6, 1.1), 1.4) if w == "turn" else ((1.80, -1.85, 0.92), 0.9)
    elif w in ("chairs", "spin"):
        shop(0.05)
        if w == "chairs":                                       # he tries it out: a little to the left, a little to the right
            s_ = 0.42 * S(2.6 * (t - t0)) + PI * 0.92
            boy(me, 0.0, face=dict(gaze=(0.0, 0.0)), head=0.0)
            boy(br, s_, face=dict(smile=0.72, gaze=(0.25 * S(2.6 * (t - t0)), -0.1), jaw=0.10), nod=0.10, blinks=0.6)
            F(3, (-1.6, -0.9, 2.1), (-0.5, 1.0, 1.05), 0.8, 24, PALE)
            hero, wide = (-0.52, 0.85, 1.15), 1.1
        else:
            s_ = -7.2 * ease(t, t0 - 0.1, t0 + 1.2) * (t - t0)
            boy(me, 0.0, face=dict(smile=0.0), head=0.55)
            boy(br, s_ + PI, face=dict(smile=0.85, jaw=0.55), nod=-0.55)
            hero, wide = (-0.56, 1.0, 1.25), 1.2
    # ================================================================ eyes front
    elif w in ("front", "mirror", "school", "yawned", "had", "close"):
        shop(0.05)
        front(12, 1.50, 0.35, 2.12, PALE, 0.9)
        if w == "front":
            k = 1 - ease(t, T("front1") + 0.05, T("front1") + 0.75)
            hd = (MEX, CY - 0.035, 1.290)
            a = 0.85 * k
            R = rot(-a, 3, "Z")
            hs = []
            for s_ in (1, -1):
                hs.append(B.grip(V3(hd) + R @ V3((s_ * 0.142, -0.100, 0.000)), R @ V3((-s_ * 0.10, 0.93, 0.34)), R @ V3((-s_ * 0.98, -0.10, 0.0))))
            her(HX - 0.04, HY + 0.02, PI, hands=tuple(hs), curls=FLAT, face=dict(smile=0.32, jaw=lips("d1"), nod=0.10), lean=0.05)
            boy(me, 0.0, face=dict(gaze=(0.5 * k, 0.0), smile=-0.05), head=0.85 * k)
            hero, wide = v((0.56, 0.75, 1.40)), 1.0
        else:
            yaw = {"school": 0.05}.get(w, 0.0)
            j = 0.0
            if w == "close":
                j = lips("d3")
            elif w in ("mirror", "school") and t > T("nice1") - 0.1:
                j = max(0.0, 0.32 * S(9.5 * t) * S(3.1 * t + 0.6))
            sm_ = {"mirror": 0.40, "school": 0.45, "yawned": 0.30, "had": 0.35, "close": 0.22 + 0.25 * ease(t, T("close1") + 0.4, T("close1") + 1.0)}[w]
            her(HX, HY, PI, hands=hair(MEX, CY - 0.05, 1.415), curls=((0.55, 0.70, 0.85, 0.95), 0.55), lean=0.02 if w != "close" else 0.10, face=dict(smile=sm_, jaw=j, nod=0.06 if w != "close" else 0.02, yaw=yaw, tilt=0.06 * S(0.9 * t)))
            boy(me, 0.0, face=dict(smile=0.35 if w == "school" else -0.05 if w == "close" else 0.0, jaw=max(0.0, 0.25 * S(8 * t)) if w == "school" and t > T("school1") + 0.6 else 0.0, gaze=(0.0, 0.25 if w in ("yawned", "had") else 0.1)), nod=0.02)
            comb()
            if w == "yawned":
                a = T("yawned1")
                k = ease(t, a - 0.85, a - 0.35)
                y = ease(t, a - 0.25, a + 0.25) * (1 - ease(t, a + 0.75, a + 1.10))
                he.snek(0, 1, k, yaw=-G2 + 0.55 + 0.15 * S(0.9 * t), nod=0.10 - 0.16 * y, t=t, k=2.3, jaw=y, lids=0.0 if t < a - 0.30 or y > 0.35 else 1.0, tongue=0.0 if y < 0.6 else (y - 0.6) * 2)
                hero, wide = v(V3(he.sn[0].e.matrix_world.translation)), 0.7
            else:
                hero, wide = HEAD(0.02), 0.9
            if w in ("mirror", "close"):                        # through my own eyes: I am only in the mirror
                st.blind = True
    # ================================================================ he spins
    elif w == "spins":
        shop(0.05)
        her(HX, HY, PI, hands=hair(MEX, CY - 0.05, 1.415), curls=((0.55, 0.70, 0.85, 0.95), 0.55), lean=0.03, face=dict(nod=0.10))
        comb()
        boy(me, 0.0)
        boy(br, -5.6 * (t - t0) + 1.0, face=dict(smile=0.85, jaw=0.45), nod=-0.06)
        F(3, (-1.9, -0.4, 2.2), (-0.5, 1.0, 1.15), 0.8, 24, PALE)
        hero, wide = (-0.45, 0.9, 1.15), 1.2
    elif w == "past":                                           # over her shoulder: here he comes
        shop(0.05)
        her(HX, HY, PI, hands=hair(MEX, CY - 0.05, 1.415), curls=((0.55, 0.70, 0.85, 0.95), 0.55), lean=0.03, face=dict(nod=0.10))
        boy(me, 0.0)
        boy(br, -2.08 - 4.6 * (t - T("past1") - 0.20), face=dict(smile=0.85, jaw=0.35, gaze=(0.0, 0.1)), nod=-0.08)
        F(3, (0.5, -0.9, 2.2), (-0.5, 1.0, 1.2), 0.8, 26, PALE)
        hero, wide = (-0.42, 0.90, 1.22), 1.0
    # ================================================================ hot water
    elif w == "rinse":
        shop(0.08)
        boy(me, 0.0, y=1.30, lean=0.30, nod=0.62, face=dict(lids=0.0, smile=0.05))
        hd = me.p.h.head.matrix_world @ V3((0, 0.01, 0.10))
        nz = tr(hd + V3((0.035, 0.050, 0.150))) @ rot(0.30, 4, "Y") @ rot(-0.30, 4, "X")
        a = S(5.2 * t)
        nx = nz.to_3x3()
        hr_ = B.grip(nz @ V3((0.105, 0.004, 0.062)), nx @ V3((-0.97, 0.10, -0.12)), nx @ V3((-0.10, -0.98, 0.10)))
        hl_ = B.grip(hd + V3((0.125 + 0.016 * a, -0.115 + 0.020 * C(5.2 * t), 0.060)), V3((-0.84, 0.42, 0.10)), V3((-0.12, -0.02, -0.99)))
        her(0.97, 1.40, -1.80, hands=(hr_, hl_), curls=(((0.95, 1.05, 1.10, 1.15), 0.75), ((0.50, 0.55, 0.60, 0.70), 0.4)), lean=0.06, face=dict(nod=0.35), z=0.0)
        ho.set(nz, t, True, fall=0.095)
        m["_wet"].default_value = ease(t, t0, t0 + 1.0)
        m["_fog"].default_value = 0.25 * e_
        steam((0.56, 1.80, 1.02), 0.13, 0.20 + 0.25 * e_)
        key(3, hd, 12, 0.5, 0.5, 1.0, 0.5, PALE)
        hero, wide = tuple(hd), 0.9
    elif w in ("hot", "fogged", "off", "back"):
        shop(0.05)
        front(11, 1.55, 0.35, 2.12, PALE, 0.9)
        a = T("fogged1")
        fogm = {"hot": 0.25 + 0.20 * e_, "fogged": 0.24, "off": mix(0.24, 0.15, e_), "back": mix(0.15, 0.03, e_)}[w]
        m["_fog"].default_value = fogm
        fog = 0.0 if w == "hot" else ease(t, a - 0.55, a + 0.55) if w == "fogged" else 1.0 if w == "off" else mix(0.45, 0.0, e_)
        hx, hy = (0.66, 0.78) if w != "back" else (HX, HY)
        boy(me, 0.0, y=1.30 if w != "back" else CY, lean=0.22 if w != "back" else 0.0, nod=0.55 if w != "back" else 0.0, face=dict(lids=0.0 if w != "back" else 1.0))
        m["_wet"].default_value = 1.0
        fc = dict(smile={"hot": 0.30, "fogged": mix(0.30, 0.05, fog), "off": 0.02, "back": 0.10 + 0.20 * ease(t, t1 - 0.8, t1)}[w], nod=0.10, lids=1.0)
        if w in ("off", "back"):
            u = ease(t, T("off1") - 0.45, T("off1") + 0.55) if w == "off" else 1 - ease(t, T("slowly1") - 0.65, T("slowly1") + 0.55)
            r_ = tr((hx, hy, HZ)) @ rot(PI, 4, "Z")
            G0 = r_ @ V3((0.0, -0.150, 1.612))                  # the glasses on her nose
            G1 = r_ @ V3((-0.135, -0.330, 1.400))               # and in front of her chest
            c = G0.lerp(G1, u)
            hand = c + V3((0.112, -0.075, -0.075 + 0.02 * u))
            hr_ = B.grip(hand, V3((-0.52, 0.55, 0.62)), V3((-0.74, -0.05, -0.66)))
            fc["nod"] = 0.10 - 0.06 * u
            fc["gaze"] = (0.0, 0.0)
            her(hx, hy, PI, hands=(hr_, own((None, HANG[1]))(r_)[1]), curls=(PINCH, SOFT), face=fc)
            Gh = he.p.h.head.matrix_world @ tr((0, -0.1085, 0.0070))
            Q = rot(PI + 0.55 * u, 4, "Z") @ rot(-0.35 * u, 4, "X")
            Q.translation = V3(Gh.translation).lerp(G1, u)
            A_ = Gh.to_quaternion().slerp(Q.to_quaternion(), u).to_matrix().to_4x4()
            A_.translation = Q.translation
            he.glasses(A_, fog=fog)
            m["_iris"].default_value = mix(0.55, 2.4, u)
            for s_, h in zip((-1, 1), hl):                     # two lights in the steam
                q_ = V3(v(V3(he.p.h.head.matrix_world @ V3((s_ * 0.031, -0.090, 0.007)))))
                p_ = cam.lerp(q_, (YM - 0.020 - cam.y) / (q_.y - cam.y))
                h(p_, cam, 0.030, 0.55 * u * (1 - 0.35 * blink(0.7)))
        else:
            her(hx, hy, PI, hands=hair(0.56, 1.24, 1.27), curls=((0.45, 0.55, 0.65, 0.75), 0.45), face=fc, lean=0.08)
            he.glasses("on", fog=fog)
        steam((0.56, 1.75, 1.00), 0.16, {"hot": 0.40, "fogged": 0.22, "off": 0.10, "back": 0.04}[w], 0.3)
        hero, wide = HEAD(0.02), 0.9
    # ================================================================ and he is still spinning
    elif w == "still":
        shop(0.05)
        r_ = tr((HX, HY - 0.05, 0)) @ rot(PI, 4, "Z")
        her(HX, HY - 0.05, PI, hands=FOLD, face=dict(nod=0.30, smile=0.0))
        he.glasses(None)
        boy(me, 0.0, face=dict(gaze=(0.0, 0.0), smile=-0.12), head=0.0)
        hero, wide = tuple(cam + CM.to_3x3() @ V3((0, 0, -1.6))), 2.4
    elif w in ("hands", "capes", "foot"):
        shop(0.05)
        her(HX + 0.10, HY - 0.12, PI + 0.25, z=0.15, hands=(((-0.060, -0.300, 1.060 + 0.008 * S(8 * t)), (0.80, -0.50, 0.20), (0.10, 0.10, -0.98)), ((0.105, -0.285, 1.050), (-0.85, -0.40, 0.10), (-0.10, 0.10, 0.98))), face=dict(nod=0.0, smile=0.0), curls=PINCH)
        he.glasses(tr((0.72, 0.02 + 0.0, 1.09)) @ rot(PI + 0.4, 4, "Z") @ rot(1.1, 4, "X"), fog=0.6)
        a, b_ = T("hands1"), T("capes1")
        k1 = ease(t, a - 0.35, a - 0.05) * (0.75 + 0.25 * S(13 * t))
        k2 = ease(t, a + 0.15, a + 0.45) * (0.75 + 0.25 * S(11 * t + 1))
        if w == "foot":
            k1, k2 = 0.25, 0.25
        bp = ((0.150 + 0.02 * S(9 * t), 0.900 + 0.05 * S(6 * t), 0.135 * k1), (-0.140 + 0.02 * S(8 * t + 2), 0.880 + 0.05 * S(5 * t + 1), 0.135 * k2))
        tk = T("foot1") + 0.42
        turn_ = 1.32 * ease(t, tk - 1.00, tk - 0.40) if w == "foot" else 0.0
        kc = (0.24 * ease(t, tk - 0.70, tk - 0.20) + 0.17 * ease(t, tk - 0.16, tk) + 0.24 * ease(t, tk + 0.03, tk + 0.25)) * (1 - 0.55 * ease(t, tk + 0.40, tk + 0.95)) if w == "foot" else 0.0
        boy(me, turn_, bumps=bp, kick=kc, out=-0.15 * ease(t, tk - 0.7, tk - 0.2), side=1, head=-0.85 * turn_ / 1.32 if w == "foot" else 0.0, nod=0.0,
            face=dict(gaze=(mix(-0.7, 0.0, 0.5 + 0.5 * S(2.2 * t)) if w == "hands" else 0.0, -0.5 if w == "capes" else 0.0), smile=-0.14, lids=1.12, jaw=0.10 if w == "hands" else 0.0))
        if w == "foot":
            s_ = -1.53 + 2.6 * (tk - t) if t < tk else -1.53 + 9.5 * (t - tk)
            boy(br, s_, face=dict(smile=0.7, jaw=0.3 + 0.4 * ease(t, tk, tk + 0.2), gaze=(0.0, 0.0)), nod=0.0)
            F(3, (-0.3, 2.1, 1.5), (0.0, 1.0, 0.4), 0.7, 20, PALE)
            hero, wide = (-0.02, 1.15, 0.35), 1.1
        else:
            F(3, (-0.10, 1.75, 1.55), (0.56, 1.0, 1.05), 0.35, 9, PALE)
            hero, wide = ((0.56, 1.05, 1.27), 0.9) if w == "hands" else ((0.56, 1.40, 0.95), 0.8)
    elif w == "again":
        shop(0.05)
        a = T("again1")
        s_ = 3.4 * (t - a - 0.28) - 0.9 * (t - a - 0.28) ** 2
        boy(br, s_, face=dict(smile=0.95, jaw=max(0.40, lips("s1")), gaze=(0.0, 0.1)), nod=-0.12)
        F(3, (-1.3, 2.05, 2.0), (-0.56, 1.0, 1.2), 0.7, 14, PALE)
        hero, wide = (-0.56, 1.10, 1.22), 1.1
    elif w == "coats":
        shop(0.05)
        F(3, (0.1, -0.5, 2.2), (-1.35, -1.55, 1.4), 0.8, 26, PALE)
        k = ease(t, t0 + 1.2, t1)
        hero, wide = mix3((-1.30, -1.35, 1.2), (-1.30, -1.42, 1.60), k), 1.0
    # ================================================================ the back of my hair
    elif w in ("done", "myhair", "hers", "waved"):
        shop(0.05)
        front(11, 1.50, 0.30, 2.12, PALE, 0.9)
        eye = V3(v(tuple(cam)))
        if w in ("done", "myhair"):
            hx, hy = 0.54, 0.42
            P1 = V3((0.800, 0.745, 1.400))
            P0_ = V3((0.92, 0.62, 1.12))
            k = ease(t, T("little1") - 0.55, T("little1") + 0.25) if w == "done" else 1.0
            X = aim(P0_.lerp(P1, k), (0.56, 0.875, 1.33), eye if w == "myhair" else V3(v((0.20, 1.18, 1.42))))
            boy(me, 0.0, face=dict(smile=0.30, gaze=(0.0, 0.05)), nod=0.02)
        else:
            hx, hy = 0.62, 0.44
            P1 = V3((0.865, 0.175, 1.800))
            X = aim(P1, (0.63, 0.35, 1.735), eye if w == "hers" else V3(v((0.18, 1.16, 1.56))))
            boy(me, 0.0, face=dict(smile=0.20))
        a, n, x_ = holdmirror(X)
        at = X @ V3((0, 0, -0.185))
        hr_ = B.grip(at - n * 0.026 * -1 - x_ * 0.070, (x_ * 0.96 + a * 0.25).normalized(), (-n))
        hl_ = own((None, ((0.140, -0.300, 1.080), (-0.80, -0.50, 0.10), (-0.10, 0.10, -0.98))))(tr((hx, hy, HZ)) @ rot(PI, 4, "Z"))[1]
        tl = 0.0 if w != "waved" else ease(t, T("waved1") - 0.45, T("waved1") + 0.10)
        if w == "hers":
            tl = 0.35 * ease(t, T("hers1") + 0.05, T("hers1") + 0.45)
        her(hx, hy, PI, hands=(hr_, hl_), curls=(((1.05, 1.10, 1.15, 1.20), 0.85), SOFT), face=dict(smile=0.45, nod=0.02, yaw=0.05), tails=tl)
        hm.matrix_world = X
        if w in ("waved", "hers") and tl > 0.05:
            he.snek(0, 4, min(1.0, tl * 1.2), yaw=-G2 + 0.3, nod=0.05, t=t, k=1.65)
        if w == "waved":
            F(3, (1.3, -0.9, 2.4), (0.62, 0.42, 1.74), 0.6, 13, PALE)
            hero, wide = (0.62, 0.32, 1.74), 0.8
        elif w == "hers":
            hero, wide = v(tuple(X.translation)), 1.0
        else:
            hero, wide = v((0.66, 0.80, 1.42)), 1.0
    # ================================================================ the one who complained
    elif w in ("statue", "sword", "shield", "haircut", "complained", "own", "wrong"):
        street()
        F(3, (5.6, -1.8, 2.7), (2.3, 0.2, 1.5), 1.2, 95, PALE)
        if w in ("statue", "own", "wrong", "shield"):
            if w == "statue":
                d = 0.8 * (t - t0)
                xm, xb, y0 = 3.75, 3.95, 1.55 - d
                if d > 1.0:
                    y0, d = 0.55, 1.0
                look_ = ease(t, T("statue1") - 0.1, T("statue1") + 0.5)
                walk(me, xm, y0, mix(0.0, -G2, look_) , d, head=0.0, nod=-0.10 * look_, face=dict(gaze=(0.0, 0.25 * look_)))
                walk(br, xb, y0 - 0.42, mix(0.0, -G2, look_), d + 0.25, nod=-0.16 * look_, face=dict(smile=0.4, gaze=(0.0, 0.3 * look_)), blinks=0.8)
                hero, wide = (3.2, 0.4, 1.3), 1.5
            else:
                walk(me, 3.66, 0.80, -G2 + 0.10, None, nod=0.02, face=dict(gaze=(0.0, 0.0), smile=0.0))
                walk(br, 3.62, 0.36, -G2 - 0.12, None, nod=-0.05, face=dict(smile=0.4), blinks=0.8)
                hero, wide = ((2.60, 0.44, 1.31), 1.0) if w == "shield" else ((2.32, 0.40, 1.31), 5.0)
                if w == "wrong":                                # somebody has come to the door behind us
                    k = ease(t, T("wrong1") + 0.15, T("wrong1") + 0.75)
                    wv = 0.16 * S(9.0 * t) * k
                    her(4.85, 0.40, -G2, hands=mixh((HANG[0], HANG[1]), (((-0.300, -0.220, 1.420), (-0.10 + wv, -0.14, 0.98), (0.05, -0.99, -0.12)), HANG[1]), k), curls=FLAT, face=dict(smile=0.50, nod=0.02), tails=ease(t, T("wrong1") + 0.6, T("wrong1") + 1.1))
                    he.glasses("on")
        else:
            F(4, (3.6, 0.9, 1.5), (2.3, 0.2, 1.75), 0.7, 12, PALE)
            hero, wide = {"sword": ((2.45, 0.1, 1.95), 1.2), "haircut": ((2.42, 0.2, 1.80), 1.0), "complained": ((2.44, 0.2, 1.72), 0.9)}[w]
    elif w == "says":
        shop(0.05)
        front(12, 1.55, 0.30, 2.12, PALE, 0.9)
        k = ease(t, T("says1") + 0.2, T("says1") + 0.8)
        SHRUG = both(((-0.330, -0.210, 1.130), (-0.75, -0.55, 0.30), (0.15, 0.30, 0.94)))
        her(0.46, 1.18, PI, hands=mixh(FOLD, SHRUG, k), curls=((0.20, 0.24, 0.28, 0.34), 0.25), face=dict(smile=0.45, jaw=max(0.0, 0.30 * S(9.0 * t) * S(2.9 * t + 0.4)), tilt=0.14 * k, nod=0.02))
        he.glasses("on")
        hero, wide = HEAD(0.0), 1.0
    if w not in ("off", "back", "still", "hands", "capes", "foot", "look", "only", "glasses", "curlers", "hot", "fogged", "wrong", "says") and he.Hd is not None and he.p.g.root.matrix_world.translation.z > -100:
        he.glasses("on")
    see = w not in ("mirror", "close")                          # through my own eyes I am only in the mirror
    if st.__dict__.get("see") != see:
        st.see = see
        for o in me.p.objs():
            o.visible_camera = see
        for o in M.fam(me.ch.e):
            o.visible_camera = see
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * 1.7 / wide
    d.focus_distance = focus(st, f)


def movers(st):
    import bpy
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    import salon as M
    g = st.got
    fam = lambda o: [q for q in M.fam(o) if q.type != "EMPTY"]    # noqa: E731
    d = dict(me=list(g["me"].p.objs()), bro=list(g["br"].p.objs()), chair0=fam(g["me"].ch.e), chair1=fam(g["br"].ch.e), her=list(g["he"].fam_), glasses=fam(g["he"].gl), comb=fam(g["cb"]), hand=fam(g["hm"]),
             nozzle=[g["ho"].nz])
    return d, ("moon", "cam", "sl_steam", "sl_wt", "sl_hl")

CAPS = [("curlers1-1.30", "c1-0.20", 1690), ("yawned1-1.05", "e1-0.15", 400), ("g1-0.12", "d3-0.12", 400), ("d3-0.12", "last1-0.55", 1640), ("myhair1-1.00", "hers1-0.95", 1700), ("hers1-0.95", "h2-0.08", 400),
        ("h2-0.08", "i1-0.15", 1700), ("complained1-0.95", "i3-0.12", 1700), ("i3-0.12", "wrong1-0.75", 1740), ("wrong1-0.75", "end", 400)]
RIDE, STILL = [("chairs1-0.30", "end", 0.5)], []
BLACK = []
PAIRS = [("her", "me"), ("her", "bro"), ("me", "bro"), ("her", "chair0"), ("comb", "me"), ("hand", "me"), ("me", "chair1"), ("nozzle", "me")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.3, fadein=0.01, **k):
    """The radio in the shop: bars 0..11 of 1.6 s."""
    return ("tune118", at, to, vol, dict(loop=False, start=0.02 + 1.6 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.5, fadein=0.05, **k):
    """When nobody says that something is wrong, bars 0..3 of 3.8 s."""
    return ("low118", at, to, vol, dict(loop=False, start=0.02 + 3.8 * bar, fade=fade, fadein=fadein, **k))


AIR = lambda n, a, b, v, start=0.0, **k: (n, a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MIX = [
    # the rule of the house
    AIR("room118", "0", "a2-0.15", 0.24), low("0", "a2-0.15", 0.18, 0), one("glint118", "mirror1-0.10", 1.4, 0.34, 0.05), one("bell118", "door1-0.45", 1.5, 0.34, 0.05, fade=0.5),
    AIR("street118", "a2-0.15", "nobody1-0.30", 0.28, 1.0), tune("a2-0.15", "nobody1-0.30", 0.20, 0, 0.1), AIR("room118", "nobody1-0.30", "c1-0.20", 0.24, 4.0), low("nobody1-0.30", "b2-0.15", 0.22, 1, 0.2), one("stone118", "nobody1+0.10", 1.9, 0.30, 0.9, start=0.5, lp=2600),
    tune("b2-0.15", "pigeon1-0.45", 0.18, 4, 0.2), one("on118", "glasses1-0.10", 1.0, 0.34, 1.30, start=1.0), one("slither118", "curlers1-0.10", 1.5, 0.62, 0.05),
    tune("pigeon1-0.45", "stone1-0.75", 0.18, 8, 0.05), one("tap118", "stone1+0.42", 1.1, 0.62, 0.05), low("stone1-0.60", "c1-0.20", 0.24, 2, 0.2),
    # our turn
    AIR("room118", "c1-0.20", "c2-0.15", 0.24, 1.0), one("bell118", "c1-0.05", 2.4, 0.55, 0.05), tune("c1-0.05", "d1-0.15", 0.20, 0, 0.1), AIR("room118", "c2-0.15", "e2-0.15", 0.22, 6.0),
    one("spin118", "chairs1-0.10", 1.1, 0.30, 0.1, start=0.0), AIR("spin118", "spin1-0.45", "d1-0.15", 0.46, 0.2, fade=0.15),
    # eyes front
    low("d1-0.15", "nice1-0.15", 0.24, 0, 0.3), one("comb118", "looked1+0.10", 1.4, 0.36, 0.05), tune("nice1-0.15", "yawned1-1.05", 0.19, 4, 0.2), one("comb118", "school1+0.65", 1.4, 0.28, 0.05),
    one("slither118", "yawned1-1.00", 1.0, 0.44, 0.05), one("yawn118", "yawned1-0.20", 2.1, 0.75, 0.25), low("yawned1-1.05", "e1-0.15", 0.16, 1, 0.3),
    # he goes round
    AIR("spin118", "e1-0.15", "had1-0.60", 0.36, 0.1, fade=0.3), tune("e1-0.15", "past1-0.55", 0.18, 0, 0.1), low("past1-0.55", "had1-0.30", 0.28, 2, 0.1), tune("had1-0.30", "e2-0.15", 0.18, 4, 0.2), one("glint118", "had1+0.05", 1.4, 0.40, 0.05),
    # hot water
    AIR("room118", "e2-0.15", "e4-0.10", 0.20, 3.0), one("water118", "e2-0.10", 4.4, 0.40, 0.0, fade=0.8), one("fog118", "hot1+0.15", 2.3, 0.34, 0.5), low("hot1-0.20", "off1-0.80", 0.26, 1, 0.1), one("fog118", "fogged1-0.45", 2.0, 0.55, 0.6),
    low("off1-0.80", "still1-0.95", 0.20, 3, 0.2), one("off118", "off1+0.10", 2.3, 0.70, 0.45),
    AIR("spin118", "still1-0.95", "f1-0.10", 0.72, 0.2, rate=1.18, fade=0.1), low("still1-0.95", "foot1-0.70", 0.24, 2, 0.2),
    # a kick
    AIR("room118", "f1-0.10", "d3-0.15", 0.20, 5.0), one("cape118", "hands1-0.40", 2.5, 0.60, 0.05, fade=0.3), AIR("spin118", "foot1-0.75", "foot1+0.42", 0.34, 0.2, fade=0.05), one("whirl118", "foot1+0.42", 3.0, 0.95, 0.06, fade=0.6),
    tune("foot1+0.46", "g1-0.10", 0.22, 8, 0.1), one("on118", "slowly1+0.42", 2.3, 0.72, 1.30), low("g1-0.10", "slowly1+0.42", 0.24, 0, 0.1),
    low("d3-0.15", "coats1-0.30", 0.22, 1, 0.2), AIR("room118", "d3-0.15", "i1-0.15", 0.22, 2.0), one("stone118", "coats1+0.35", 3.0, 0.62, 1.10, fade=0.6), low("coats1-0.30", "h1-0.15", 0.16, 2, 0.2),
    # the back of hers
    one("snip118", "h1-0.15", 1.0, 0.42, 0.05, fade=0.1), tune("h1-0.15", "hers1-0.95", 0.20, 0, 0.1), one("glint118", "little1+0.10", 1.5, 0.40, 0.05), low("hers1-0.95", "h2-0.10", 0.24, 1, 0.1), one("slither118", "hers1+0.10", 1.1, 0.50, 0.05),
    one("wave118", "waved1-0.30", 1.9, 0.80, 0.0, fade=0.3), tune("h2-0.10", "i1-0.15", 0.16, 8, 0.2),
    # the only customer who ever complained
    AIR("street118", "i1-0.15", "i2-0.12", 0.26, 5.0), tune("i1-0.15", "haircut1-0.75", 0.18, 0, 0.1), one("sword118", "sword1-0.05", 1.6, 0.46, 0.04, fade=0.5), one("shield118", "shield1-0.02", 1.4, 0.55, 0.04), one("hair118", "i1_e+0.02", 0.75, 0.40, 0.05, start=0.0, fade=0.1),
    AIR("room118", "i2-0.12", "says1+1.24", 0.20, 1.0), tune("i2-0.12", "i3-0.12", 0.18, 4, 0.1), AIR("street118", "says1+1.24", "end", 0.24, 8.0), one("stone118", "complained1+0.55", 2.2, 0.30, 1.10, start=0.6, lp=3000),
    low("i3-0.12", "end", 0.20, 0, 0.2), one("wrong118", "wrong1+0.30", 2.0, 0.55, 1.30, start=1.0, fade=0.4), one("glint118", "own1+0.15", 1.6, 0.36, 0.05),
]
SOUND = dict(drone=[("0", 0.06), ("a2", 0.02), ("nobody1", 0.08), ("b2", 0.03), ("stone1", 0.08), ("c1", 0.0), ("d1", 0.05), ("nice1", 0.02), ("yawned1", 0.07), ("e1", 0.02), ("past1-0.5", 0.10), ("had1", 0.02), ("hot1", 0.08), ("off1", 0.11), ("foot1+0.42", 0.0), ("g1", 0.08), ("coats1", 0.09), ("h1", 0.0), ("hers1", 0.07), ("h2", 0.0), ("i3", 0.05), ("end", 0.06)],
             booms=[("nobody1+0.10", 0.18), ("stone1+0.45", 0.16), ("past1+0.20", 0.20), ("fogged1", 0.18), ("off1+0.10", 0.32), ("still1-0.95", 0.24), ("foot1+0.42", 0.30), ("coats1+0.35", 0.26), ("hers1", 0.18), ("wrong1+0.30", 0.16)],
             heart=[("still1-0.95", "foot1+0.35")], sting=[])
EP = dict(
    slug="curlers", look="pomade", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[], still=STILL,
    gap=0.55,
    pairs=PAIRS, black=BLACK, steady=60.0,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="You can look at our hairdresser. ... But only in the mirror.", pre=0.30, post=0.40, marks={"look1": "look", "only1": "only", "mirror1": "mirror"}),
        dict(id="a2", text="It says so on the door.", post=0.55, marks={"door1": "door"}),
        dict(id="b1", text="She's new in town. And nobody has ever complained.", post=0.45, marks={"new1": "new", "nobody1": "nobody"}),
        dict(id="b2", text="She wears sunglasses, indoors. And she never takes out her curlers.", post=0.45, marks={"glasses1": "sunglasses", "curlers1": "curlers"}),
        dict(id="b3", text="And there's a pigeon on her windowsill, that hasn't moved since Tuesday. ... It's made of stone.", post=0.65, marks={"pigeon1": "pigeon", "tuesday1": "Tuesday", "stone1": "stone"}),
        dict(id="c1", text="On Saturday, it was our turn. Me, and my little brother.", post=0.40, marks={"turn1": "turn", "brother1": "brother"}),
        dict(id="c2", text="And if you know anything about hairdressers' chairs, you know that they spin.", post=0.50, marks={"chairs1": "chairs", "spin1": "spin"}),
        dict(id="d1", voice="med118", text="Eyes front, sweetheart.", post=0.50, marks={"front1": "front"}),
        dict(id="d2", text="So I looked at her in the mirror. She was nice. She asked about school. ... And then, one of her curlers yawned.", post=0.65,
             marks={"looked1": "looked", "nice1": "nice", "school1": "school", "yawned1": "yawned"}),
        dict(id="e1", text="My brother was spinning. Every time he came around, he went right past her face. But she had her glasses on.", post=0.50,
             marks={"spinning1": "spinning", "around1": "around", "past1": "past", "had1": "had"}),
        dict(id="e2", text="Then, she rinsed my hair. The water was really hot. ... And her glasses fogged up.", post=0.55, marks={"rinsed1": "rinsed", "hot1": "hot", "fogged1": "fogged"}),
        dict(id="e3", text="So she took them off.", post=0.70, marks={"off1": "off"}),
        dict(id="e4", text="And my brother, was still spinning.", post=0.55, marks={"still1": "still"}),
        dict(id="f1", text="I couldn't use my hands. You know those capes. ... So I used my foot.", post=0.90, marks={"hands1": "hands", "capes1": "capes", "foot1": "foot"}),
        dict(id="s1", voice="bro118", text="Again!", post=0.60, marks={"again1": "Again"}),
        dict(id="g1", text="She put her glasses back on. Very slowly.", post=0.35, marks={"back1": "back", "slowly1": "slowly"}),
        dict(id="d3", voice="med118", text="That was close, honey. ... The last one who turned around, is holding your coats.", post=0.95, marks={"close1": "close", "last1": "last", "coats1": "coats"}),
        dict(id="h1", text="When she was done, she held up a little mirror behind me. So I could see the back of my hair. ... And the back of hers.", post=0.35,
             marks={"done1": "done", "little1": "little", "myhair1": "my", "hers1": "hers"}),
        dict(id="h2", text="They all waved.", post=0.70, marks={"waved1": "waved"}),
        dict(id="i1", text="There's a statue in her front window. He's got a sword, and a shield, and the worst haircut I've ever seen.", post=0.40, gain=1.3,
             marks={"statue1": "statue", "sword1": "sword", "shield1": "shield", "haircut1": "haircut"}),
        dict(id="i2", text="She says, he's the only customer who ever complained.", post=0.60, marks={"says1": "says", "complained1": "complained"}),
        dict(id="i3", text="He even brought his own mirror. ... He just held it, the wrong way around.", post=1.10, marks={"own1": "own", "wrong1": "wrong"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
