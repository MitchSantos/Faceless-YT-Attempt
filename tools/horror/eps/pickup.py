"""Nightmare Minutes EP104, told: a boy sells all of his teeth to the tooth mouse, and pickup is on Friday. No gore, no tooth is ever pulled, nobody is hurt.
Rule for the pictures: ivory white belongs to teeth. Nothing else is white: paper is brown, sheets are blue, the piping is honey."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


SHOTS = (("0", "paid1-0.35", "hook"), ("paid1-0.35", "b1-0.25", "paid"), ("b1-0.25", "b2-0.22", "fairy"), ("b2-0.22", "morn1-0.25", "put"), ("morn1-0.25", "wanted-0.50", "morn"), ("wanted-0.50", "wrote1-0.25", "want"),
         ("wrote1-0.25", "b4-0.65", "note"), ("b4-0.65", "bike2-0.50", "rich"), ("bike2-0.50", "c1-0.45", "bike"), ("c1-0.45", "small1-0.90", "tiny"), ("small1-0.90", "m1-0.42", "peer"), ("m1-0.42", "teeth1-0.25", "lens"),
         ("teeth1-0.25", "pick1-0.18", "mine"), ("pick1-0.18", "c2-0.30", "lens2"), ("c2-0.30", "thu1-0.30", "wob"), ("thu1-0.30", "d1-0.30", "wave"), ("d1-0.30", "m2-0.25", "push"), ("m2-0.25", "d2-0.30", "sales"),
         ("d2-0.30", "looked1-0.35", "light"), ("looked1-0.35", "d3-0.30", "eye"), ("d3-0.30", "tower1-0.35", "palace"), ("tower1-0.35", "waiting1-0.35", "tower"), ("waiting1-0.35", "e1-0.50", "stare"), ("e1-0.50", "e2-0.35", "march"),
         ("e2-0.35", "e3-0.35", "quilt"), ("e3-0.35", "never1-0.30", "saw"), ("never1-0.30", "f1-0.45", "whose"), ("f1-0.45", "combs1-0.25", "show"), ("combs1-0.25", "saw3-0.35", "comb"), ("saw3-0.35", "rake1-0.35", "sawn"),
         ("rake1-0.35", "zip1-0.90", "rake"), ("zip1-0.90", "f3-0.25", "zip"), ("f3-0.25", "shook1-0.70", "cart"), ("shook1-0.70", "g1-0.35", "shake"), ("g1-0.35", "gp1-0.45", "break"), ("gp1-0.45", "h1-0.40", "opa"),
         ("h1-0.40", "asked2-0.90", "again"), ("asked2-0.90", "m3-0.35", "didnt"), ("m3-0.35", "much3-0.15", "lens3"), ("much3-0.15", "tip-0.55", "tape"), ("tip-0.55", "end", "loop"))
WX, SX, KX = 400.0, 800.0, 1200.0
W_ = lambda x, y, z: (WX + x, y, z)    # noqa: E731
X_ = lambda x, y, z: (SX + x, y, z)    # noqa: E731
K_ = lambda x, y, z: (KX + x, y, z)    # noqa: E731
HOOK = ((0.395, 1.745, 1.200), (0.236, 1.628, 0.945), 38)
HOOK2 = ((0.365, 1.745, 1.165), (0.236, 1.628, 0.945), 41)
TELL = ((0.285, 1.170, 1.235), (0.235, 0.960, 1.045), 41)       # the reading glass, seen from my pillow


def shot(T, t):
    for a, b, w in SHOTS:
        if t < T(b) - 1e-6:
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T(SHOTS[-1][1])


def _camera():
    from dstage import Clock
    T = Clock(dict(slug="pickup"))
    A = dict(
        hook=[("0", *HOOK), ("1", *HOOK2)],
        paid=[("0", (1.40, 0.02, 0.175), (1.90, 0.345, 0.072), 29), ("1", (1.30, -0.05, 0.215), (1.84, 0.33, 0.052), 27)],
        fairy=[("0", (1.18, 0.30, 0.88), (1.95, 0.36, 0.86), 40), ("mouse1-0.62", (1.24, 0.31, 0.84), (1.95, 0.36, 0.85), 43), ("mouse1-0.10", (1.36, 0.27, 0.19), (1.93, 0.36, 0.085), 44), ("1", (1.42, 0.27, 0.155), (1.92, 0.36, 0.080), 46)],
        put=[("0", (0.92, 1.30, 0.93), (0.36, 1.64, 0.68), 36), ("1", (0.88, 1.32, 0.91), (0.35, 1.66, 0.67), 38)],
        morn=[("0", (0.90, 1.32, 0.96), (0.34, 1.68, 0.67), 37), ("1", (0.76, 1.40, 0.90), (0.35, 1.67, 0.63), 43)],
        want=[("0", (0.88, 1.52, 1.44), (0.66, 2.42, 1.47), 33), ("1", (0.86, 1.62, 1.45), (0.65, 2.42, 1.49), 36)],
        note=[("0", (1.50, 0.22, 0.300), (1.835, 0.352, 0.030), 45), ("1", (1.53, 0.23, 0.270), (1.850, 0.355, 0.032), 45)],
        rich=[("0", (0.40, -0.42, 1.62), (0.27, 1.20, 0.86), 27), ("1", (0.34, 0.10, 1.42), (0.25, 1.38, 0.96), 30)],
        bike=[("0", (1.62, -0.10, 1.52), (0.52, 1.36, 0.66), 27), ("1", (1.46, 0.10, 1.44), (0.50, 1.42, 0.70), 30)],
        tiny=[("0", (-0.60, 1.58, 0.690), (-0.775, 1.885, 0.590), 47), ("1", (-0.64, 1.64, 0.660), (-0.775, 1.885, 0.582), 56)],
        peer=[("0", (-0.690, 2.12, 0.650), (-0.740, 1.60, 0.770), 27), ("1", (-0.692, 2.09, 0.645), (-0.740, 1.60, 0.775), 28)],
        lens=[("0", *TELL), ("1", TELL[0], TELL[1], 43)],
        mine=[("0", (0.30, 1.04, 0.990), (0.24, 1.58, 0.918), 58), ("1", (0.29, 1.08, 0.980), (0.24, 1.58, 0.914), 64)],
        lens2=[("0", TELL[0], TELL[1], 43), ("1", TELL[0], TELL[1], 46)],
        wob=[("0", (0.275, 1.17, 0.925), (0.240, 1.565, 0.902), 86), ("1", (0.270, 1.19, 0.922), (0.240, 1.565, 0.900), 100)],
        wave=[("0", (0.225, 1.16, 0.925), (0.240, 1.565, 0.906), 76), ("1", (0.235, 1.08, 0.965), (0.240, 1.58, 0.928), 54)],
        push=[("0", (1.33, 0.30, 0.475), (1.86, 0.36, 0.070), 27), ("1", (1.36, 0.31, 0.440), (1.88, 0.36, 0.070), 29)],
        sales=[("0", (1.47, 0.20, 0.150), (1.92, 0.36, 0.075), 38), ("1", (1.53, 0.22, 0.140), (1.92, 0.36, 0.078), 41)],
        light=[("0", (-0.12, 2.30, 1.52), (1.06, 0.62, 0.42), 22), ("1", (-0.06, 2.24, 1.48), (1.10, 0.62, 0.40), 23.5)],
        eye=[("0", (2.172, 0.360, 0.108), (1.85, 0.360, 0.086), 33), ("1", (2.150, 0.360, 0.106), (1.85, 0.360, 0.087), 37)],
        palace=[("0", W_(-0.5, -2.6, 0.55), W_(0.1, 6.0, 1.7), 24), ("palace1+0.9", W_(-0.35, -2.9, 1.3), W_(0.1, 6.5, 5.0), 22), ("every1", W_(-0.2, -2.6, 2.6), W_(0.0, 6.5, 5.2), 22), ("1", W_(0.6, 0.4, 3.0), W_(0.2, 6.6, 4.3), 24)],
        tower=[("0", W_(1.55, 0.85, 2.15), W_(2.85, 4.5, 2.35), 26), ("1", W_(1.85, 1.25, 2.45), W_(2.88, 4.4, 2.60), 29)],
        stare=[("0", W_(2.45, 1.75, 2.95), W_(2.90, 4.1, 2.80), 30), ("1", W_(2.52, 2.05, 2.96), W_(2.90, 4.1, 2.82), 32)],
        march=[("0", (1.36, 0.02, 0.085), (1.92, 0.355, 0.088), 30), ("1", (1.20, -0.02, 0.115), (1.74, 0.30, 0.080), 27)],
        quilt=[("0", (0.275, 1.46, 1.065), (0.232, 0.98, 0.815), 31), ("1", (0.262, 1.38, 1.030), (0.232, 0.98, 0.812), 34)],
        saw=[("0", (0.335, 1.00, 0.985), (0.240, 1.60, 0.925), 37), ("1", (0.315, 1.06, 0.980), (0.240, 1.60, 0.928), 41)],
        whose=[("0", (0.290, 1.14, 0.960), (0.240, 1.60, 0.928), 46), ("1", (0.275, 1.20, 0.955), (0.240, 1.60, 0.928), 53)],
        show=[("0", (0.440, 0.50, 0.945), (0.195, 1.30, 0.960), 25), ("1", (0.400, 0.56, 0.940), (0.190, 1.30, 0.965), 27)],
        comb=[("0", (-0.70, 1.50, 0.760), (-0.795, 1.885, 0.588), 45), ("1", (-0.72, 1.55, 0.735), (-0.795, 1.885, 0.590), 48)],
        sawn=[("0", X_(-0.25, -0.74, 1.395), X_(-0.07, -0.04, 1.372), 33), ("1", X_(-0.17, -0.70, 1.385), X_(-0.02, -0.04, 1.370), 34)],
        rake=[("0", X_(0.16, -0.80, 1.74), X_(-0.02, -0.07, 1.935), 34), ("1", X_(0.12, -0.76, 1.75), X_(0.01, -0.07, 1.935), 35)],
        zip=[("0", X_(0.93, -0.90, 1.44), X_(0.84, -0.12, 1.435), 41), ("1", X_(0.90, -0.80, 1.40), X_(0.84, -0.12, 1.400), 41)],
        cart=[("0", (1.03, -0.06, 0.150), (1.23, 0.36, 0.072), 27), ("1", (1.38, -0.05, 0.135), (1.60, 0.36, 0.072), 28)],
        shake=[("0", (0.86, 0.22, 0.190), (1.50, 0.105, 0.120), 28), ("1", (0.93, 0.22, 0.175), (1.50, 0.120, 0.115), 31)],
        **{"break": [("0", K_(0.36, -1.12, 1.16), K_(0.08, 0.30, 0.89), 25.5), ("1", K_(0.33, -1.04, 1.13), K_(0.08, 0.30, 0.90), 26.5)]},
        opa=[("0", K_(0.10, -0.98, 1.13), K_(0.00, 0.56, 1.01), 26), ("1", K_(0.07, -0.88, 1.12), K_(-0.01, 0.56, 1.03), 27)],
        again=[("0", (0.330, 1.03, 1.015), (0.245, 1.52, 0.930), 37), ("1", (0.315, 1.07, 1.005), (0.245, 1.52, 0.930), 41)],
        didnt=[("0", (0.245, 1.05, 1.010), (0.240, 1.60, 0.922), 41), ("1", (0.245, 1.12, 1.000), (0.240, 1.60, 0.925), 48)],
        lens3=[("0", *TELL), ("1", TELL[0], TELL[1], 45)],
        tape=[("0", (0.98, 0.66, 1.42), (0.22, 1.10, 0.83), 26), ("1", (0.86, 0.82, 1.34), (0.22, 1.18, 0.85), 27)],
        loop=[("0", HOOK[0], HOOK[1], HOOK[2] - 0.4), ("1", *HOOK)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        n0 = len(out)
        for i, (k, p, q_, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") or k.startswith("0.") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
        for i in range(n0 + 1, len(out)):                       # inside a shot the camera turns the short way round
            k, p, y, *z = out[i]
            y0 = out[i - 1][2]
            while y - y0 > 180:
                y -= 360
            while y - y0 < -180:
                y += 360
            out[i] = (k, p, y, *z)
    return out


def build(st):
    import bpy
    import souris as M
    import birch as BI
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.01, 200
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as it is seen, and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}
    coin = M.coin(m)
    st.make = dict(room=lambda: M.Room(m), bed=lambda: M.bed_(m), me=lambda: M.me_(m), c=lambda: M.Mouse(m, "clk", 0, True), m2=lambda: M.Mouse(m, "mtw", 1), m3=lambda: M.Mouse(m, "mth", 2), la=lambda: M.Lantern(m, "laa"), lb=lambda: M.Lantern(m, "lab"),
                   crowd=lambda: M.Crowd(m, 26), pal=lambda: M.Palace(m), shed=lambda: M.Shed(m), kit=lambda: M.Kitchen(m), opa=lambda: M.opa_(m), cart=lambda: M.Cart(m), comb=lambda: M.comb(m), saw=lambda: M.saw(m), rake=lambda: M.rake(m),
                   zip=lambda: M.Zipper(m), hoard=lambda: M.Hoard(m, coin), flow=lambda: M.Swarm("ra_flow", coin, 420), bike=lambda: M.bike(m, sc), pad=lambda: M.pad(m), lens=lambda: M.Lens(m), loupe=lambda: M.Loupe(m),
                   note=lambda: M.Sheet(m, "ra_note", "ra_p_note", 0.1155, 0.077), ti1=lambda: M.Sheet(m, "ra_ti1", "ra_p_l1", 0.024, 0.024, 0.0002), ti2=lambda: M.Sheet(m, "ra_ti2", "ra_p_l2", 0.024, 0.024, 0.0002),
                   tape=lambda: M.Tape(m), ro1=lambda: M.SA.Line(dict(sa_rope=m["ra_rope"]), "ra_ro1", 24, 0.0012), ro2=lambda: M.SA.Line(dict(sa_rope=m["ra_rope"]), "ra_ro2", 24, 0.0012), milk=lambda: M.Swarm("ra_milk", M.tooth(m, "i", 2, 0.5), 4),
                   arm=lambda: M.sleeve(m, "ra_arm", 1), arm2=lambda: M.sleeve(m, "ra_arl", -1), glint=lambda: M.SA.Glint(m))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.pt = [M.BZ.lamp(f"lant{k}", "POINT", (1.0, 0.60, 0.26), 0.0, 0.012) for k in range(5)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0.2, 1.6, 1.0))
    st.says = {k: BI.words("pickup", [k]) for k in ("m2", "gp1")}
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    calm()
    return sc


def calm():
    import bpy
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"


def fill(st, k, p, q, size, e, col=(1, 1, 1)):
    from mathutils import Matrix, Vector as V3
    o = st.area[k]
    o.data.energy, o.data.size, o.data.color = e, size, col
    o.matrix_world = Matrix.Translation(V3(p)) @ (V3(q) - V3(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.05, -p.z)


WARM, PALE, COLD, MOON = (1.0, 0.70, 0.40), (1.0, 0.92, 0.82), (0.62, 0.76, 1.0), (0.42, 0.58, 1.0)


def animate(st, f):
    import bpy
    import gloam as GM
    import birch as BI
    import numpy as np
    import souris as M
    from mathutils import Matrix, Vector as V3
    PI, S, C = math.pi, math.sin, math.cos
    G2 = PI / 2
    tr, rot = Matrix.Translation, Matrix.Rotation
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    if w == "loop":                                             # the last pictures run into the first one
        t, w = t - T("end"), "hook"
    u = t - t0
    cam = V3(f["cam"].translation)
    sc, m, B, TG = st.sc, st.m, M.B, M.TG
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
        calm()
    g = st.got
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    where = "wall" if w in ("palace", "tower", "stare") else "shed" if w in ("sawn", "rake", "zip") else "kit" if w in ("break", "opa") else "room"

    # ---- everything back into its box
    g["me"].hide(), g["me"].grin.set(0, None, False)
    g["opa"].pose(M.FAR, dict(lids=1, smile=0, jaw=0, gaze=(0, 0)), None)
    for k in ("c", "m2", "m3", "la", "lb", "crowd", "cart", "comb", "saw", "rake", "zip", "flow", "lens", "loupe", "note", "ti1", "ti2", "tape", "ro1", "ro2", "milk", "glint"):
        g[k].set()
    g["hoard"].set(False), g["bike"].hide()
    g["pad"].matrix_world = M.FAR
    for k in ("arm", "arm2"):
        g[k].place()
        g[k].h.set((0.35, 0.40, 0.46, 0.52), 0.25)
    for q in st.area + st.pt:
        q.data.energy = 0.0
    g["room"].lt.data.energy = g["room"].li.data.energy = 0.0   # its lamps burn only when a picture asks for them
    g["pal"].set(where == "wall"), g["shed"].set(where == "shed"), g["kit"].set(where == "kit")
    m["_glow"].default_value = 5.0
    blink = lambda s=0.0, per=3.3: max(0.0, 1 - abs(((t + s) % per) - 1.6) / 0.085)    # noqa: E731
    lips = lambda k: BI.talk(st.says[k], t)    # noqa: E731
    w_ = lambda x, y, z: V3((WX + x, y, z))    # noqa: E731
    x_ = lambda x, y, z: V3((SX + x, y, z))    # noqa: E731
    k_ = lambda x, y, z: V3((KX + x, y, z))    # noqa: E731
    top = lambda x, y, full=1.0: float(M.BC.cover(np.array(x), np.array(y), full))    # noqa: E731

    # ---- the light
    def light(low, high, amb, x, sun=0.0, d=(0, 0, -1), col=(1, 1, 1)):
        st.sky(low, high, 1.0)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = sun, col, 0.03
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, sc.view_settings.exposure = amb, x

    def night(lamp=0.0, x=0.85, amb=0.12, moon=1.0, door=0.0, glow=0.0, full=1.0, flat=False):
        light((0.020, 0.018, 0.040), (0.040, 0.050, 0.110), amb, x)
        g["room"].set(True, 0.55, (0.10, 0.17, 0.40), lamp, door, glow)
        g["bed"].put(0.0, 0.0 if flat else full, 1.40)
        F(3, (-0.70, 2.30, 1.85), (0.5, 0.9, 0.4), 0.60, 13.0 * moon, MOON)

    def morning(x=0.55, amb=0.34, full=1.0, door=0.0, warm=1.0):
        light((0.70, 0.60, 0.50), (0.45, 0.50, 0.62), amb, x)
        g["room"].set(True, 2.3, (0.95, 0.86, 0.66), 0.0, door, 0.0)
        g["bed"].put(0.0, full, 1.40)
        F(3, (-0.70, 2.30, 1.90), (0.5, 0.9, 0.4), 0.70, 46.0 * warm, (1.0, 0.84, 0.60))
        F(2, (0.3, -1.9, 2.35), (0.4, 0.9, 0.5), 1.4, 17.0, PALE)

    # ---- people
    def hand(Mk, p, F_, n):
        R = Mk.to_3x3().normalized()
        return B.grip(Mk @ V3(p), (R @ V3(F_)).normalized(), (R @ V3(n)).normalized())

    def grip(p, F_, n):
        return B.grip(V3(p), V3(F_).normalized(), V3(n).normalized())

    def tip(h, at, F_, n, curl=(0.03, 0.98, 1.02, 1.05), thumb=0.72):
        """The hand points: the end of its first finger is at that place."""
        h.set(curl, thumb)
        P = np.zeros(len(h.me.vertices) * 3)
        h.me.vertices.foreach_get("co", P)
        P = P.reshape(-1, 3)[:336]
        q = V3(P[P[:, 2].argmax()].tolist())
        X = grip((0, 0, 0), F_, n)
        return tr(V3(at) - X.to_3x3() @ q) @ X

    def kid(x, y, a, z=0.0, hands=None, signs=("rest", "rest"), lean=0.0, how="stand", wob=None, **kw):
        p = g["me"]
        off = p.off if how == "sit" else -0.248 * p.k if how == "kneel" else 0.0
        Mk = tr((x, y, z + off)) @ rot(a, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)
        for h, q in zip(p.g.hands, signs):
            h.sign(q)
        H_ = tuple(None if q is None else q if isinstance(q, Matrix) else hand(Mk, *q) for q in (hands or (None, None)))
        fc = dict(lids=1 - blink(0.4), smile=0.15, jaw=0.0, gaze=(0, 0))
        fc.update(kw.pop("face", {}))
        getattr(p, how)(x, y, a, z=z, hands=H_, face=fc, lean=lean, **kw)
        p.grin.set(fc["jaw"], wob, True)
        return Mk
    QU = (grip((0.045, 1.165, top(0.045, 1.165) + 0.034), (0.42, -0.90, -0.06), (0.05, -0.05, -1)), grip((0.425, 1.185, top(0.425, 1.185) + 0.034), (-0.42, -0.90, -0.06), (-0.05, -0.05, -1)))

    def lie(face=None, nod=0.45, yaw=0.0, tilt=0.0, hands=QU, signs=("hang", "hang"), up=0.0, wob=None, **kw):
        p = g["me"]
        for h, q in zip(p.g.hands, signs):
            h.sign(q)
        fc = dict(lids=1 - blink(0.4), smile=0.2, jaw=0.0, gaze=(0, 0))
        fc.update(face or {})
        X = M.BC.lie(p, 0.0, fc, nod, yaw, tilt, hands, up, **kw)
        p.grin.set(fc["jaw"], wob, True)
        return X

    # ---- mice. s: 0.1 in the room, 1 inside the wall
    def mouse(k, x, y, z, a, s=0.1, tip_=0.0, **kw):
        X = tr((x, y, z)) @ rot(a, 4, "Z") @ rot(tip_, 4, "X") @ Matrix.Scale(s, 4)
        g[k].set(X, **kw)
        return X

    def lantern(k, j, P, s=0.1, e=0.10, swing=0.0):
        """Its ring at P; lamp j burns in it."""
        g[k].set(tr(V3(P)) @ Matrix.Scale(s, 4), swing)
        st.pt[j].location, st.pt[j].data.energy, st.pt[j].data.shadow_soft_size = V3(P) + V3((0, 0, -0.15 * s)), e, 0.035 * s
    HOLD = lambda s_, y=-0.235, z=0.690: ((s_ * 0.185, y, z), (-s_ * 0.10, -0.80, 0.60), (-s_ * 0.9, 0.2, 0.3), 1)    # noqa: E731

    def aim(x, y, z, a, at, s=0.1):
        """How a mouse there has to turn its head to look at that place: yaw, nod."""
        d = V3(at) - V3((x, y, z + 0.80 * s))
        q = (math.atan2(d.x, -d.y) - a + PI) % (2 * PI) - PI
        return max(-1.25, min(1.25, q)), max(-0.75, min(0.6, -math.atan2(d.z, math.hypot(d.x, d.y))))

    def host(L, e=0.05, s=0.1):
        """The crowd: (kind, x, y, z, a, metres walked, look at | None); the first four lanterns really burn."""
        out = []
        for kind, x, y, z, a, way, at in L:
            X = tr((x, y, z)) @ rot(a, 4, "Z") @ Matrix.Scale(s, 4)
            yaw, nod = aim(x, y, z, a, at, s) if at is not None else (0.10 * S(1.3 * t + 9 * x), 0.05 * S(1.7 * t + 7 * y))
            out.append((kind, int(way / (0.1045 * s)) % 4, X, yaw, nod))
        g["crowd"].set(out)
        for q, p in zip(st.pt, g["crowd"].lamps):
            q.location, q.data.energy, q.data.shadow_soft_size = p, e, 0.035 * s

    # ---- papers, coins
    def flat(P, a=0.0, lift=0.0):
        """A sheet that lies: its upper edge points to (sin a, cos a) seen from above."""
        return tr(V3(P)) @ rot(-a, 4, "Z") @ rot(-G2 + lift, 4, "X")

    def flood(q, n=300, seed=4):
        """Gold runs out of the small door: q seconds since the first piece. Every coin goes its own way and lies down."""
        r, L = random.Random(seed), []
        for i in range(n):
            s0, far, a = 1.15 * (i / n) ** 1.15, r.uniform(0.10, 0.92) * (0.55 + 0.45 * r.random()), r.gauss(0, 0.42)
            tw, ax, fl = r.uniform(5, 13), r.uniform(0, 2 * PI), r.uniform(-0.28, 0.28)
            v = q - s0
            if v < 0:
                continue
            k = (1 - math.exp(-2.6 * v)) / (1 - math.exp(-2.6 * 1.5))
            k = min(1.0, k)
            x, y = 1.985 - far * C(a) * k, 0.36 + far * S(a) * k * k - 0.05 * far * k
            pile = 0.040 * math.exp(-((1.90 - x) / 0.16) ** 2) * (i / n)
            z = 0.0028 + pile + 0.006 * r.random() * k + 0.060 * (1 - k) * abs(S(9 * v + i)) * math.exp(-1.2 * v) + 0.050 * max(0, 1 - 6 * k)
            wild = (1 - k) ** 0.7
            L.append(tr((x, y, z)) @ rot(ax, 4, "Z") @ rot(fl * 0.5 + tw * wild, 4, "X"))
        return L

    hero, wide = (0.22, 1.6, 0.95), 1.0

    # ================================================================ how much for all of them
    if w == "hook":
        night(0.0, 0.95, 0.12, 1.2)
        lie(dict(lids=0.0, smile=0.0, jaw=1.90), nod=-0.02, up=-0.25, hands=(None, None))
        k = (t * 1.35) % 1.0                                    # it counts: a small nod for every one
        n = int(t * 1.35) % 4
        X = mouse("c", 0.236, 1.600, 0.925, PI, lean=0.30 + 0.04 * S(PI * k), nod=0.52 + 0.10 * S(PI * k), yaw=0.10 * (n - 1.5) / 1.5, lids=1 - blink(1.0), sway=0.3 * S(1.1 * t),
                  hands=(((-0.060 + 0.030 * n, -0.330, 0.600 - 0.035 * S(PI * k)), (0.10, -0.92, -0.25), (0.1, 0.3, -0.95), 0), HOLD(1, -0.27, 0.740)), feet=((-0.10, 0, 0, 0.1), (0.10, 0, 0, 0.1)))
        lantern("la", 0, X @ g["c"].b.matrix_basis @ V3((0.175, -0.315, 0.765)), e=0.085, swing=0.12 * S(2.1 * t))
        F(0, (0.95, 1.50, 1.75), (0.22, 1.58, 0.95), 0.35, 4.5, MOON)
        F(1, (0.55, 1.35, 1.35), (0.23, 1.62, 0.95), 0.25, 2.2, PALE)
        hero, wide = (0.236, 1.61, 0.95), 0.9

    # ================================================================ and it paid
    elif w == "paid":
        q = t - T("paid1") + 0.20
        op = ease(q, 0.0, 0.16)
        night(0.0, 0.95, 0.12, 0.9, 1.95 * op + 0.10 * S(9 * q) * math.exp(-3 * max(0, q)) * (q > 0.1), 1.0)
        m["_glow"].default_value = 1.0 + 7.0 * op
        g["flow"].set(flood(q - 0.10))
        F(0, (1.1, -0.7, 0.9), (1.75, 0.3, 0.03), 0.5, 13.0, PALE)
        if q > 0.4:
            g["glint"].set((1.62, 0.30, 0.02), cam, 0.030 * S(PI * ease(q, 0.4, 1.1)), 0.5 * q)
        hero, wide = (1.76, 0.33, 0.03), 0.7

    # ================================================================ it isn't a fairy, it's a mouse
    elif w == "fairy":
        q = t - T("mouse1")
        op = ease(q, -0.10, 0.45)
        night(0.75, 0.80, 0.16, 0.9, 1.75 * op, 0.9 * ease(q, -0.25, 0.3))
        m["_glow"].default_value = 0.5 + 4.5 * op
        F(0, (0.75, -0.75, 1.55), (1.95, 0.36, 0.55), 0.6, 15.0, PALE)
        F(1, (1.25, -0.35, 0.55), (1.92, 0.36, 0.06), 0.3, 1.5 * op, (1.0, 0.86, 0.70))
        k = ease(q, 0.05, 0.85)
        x = 2.10 - 0.225 * k
        X = mouse("c", x, 0.352, 0.002, -G2 - 0.45 * ease(q, 0.55, 1.0), feet=M.steps((2.10 - x) / 0.023) if k < 0.98 else ((-0.088, 0, 0, 0), (0.088, 0, 0, 0)), yaw=-0.15 * ease(q, 0.7, 1.1), nod=-0.12 * ease(q, 0.7, 1.1), lids=1 - blink(T("mouse1") * -1 + 0.45, 9),
                  hands=(HOLD(-1), None), sway=0.3 * S(5 * q))
        if q > -0.2:
            lantern("la", 0, X @ g["c"].b.matrix_basis @ V3((-0.175, -0.280, 0.710)), e=0.030, swing=0.15 * S(6 * q) * (1 - 0.6 * k))
        hero, wide = ((1.95, 0.36, 0.86) if q < -0.36 else (1.88, 0.35, 0.08)), 0.7

    # ================================================================ a tooth under the pillow, a coin in the morning
    elif w in ("put", "morn"):
        g["me"].hide()
        PL, away_ = V3((0.365, 1.650, 0.600)), 0.0
        if w == "put":
            night(1.0, 0.72, 0.16, 0.8, flat=True)
            k = ease(t, T("put1") - 0.05, T("pillow1") - 0.05)
            back = ease(t, T("pillow1") + 0.32, T("pillow1") + 1.0)
            P = V3((0.53, 1.52, 0.735)).lerp(PL + V3((0, 0, 0.012)), k).lerp(V3((0.62, 1.40, 0.76)), back)
            lft = 0.22 * S(PI * min(1, max(0, k * 0.85 + 0.15 - back)))
            Fd, n = V3((-0.62, 0.66, -0.42)), V3((0.35, 0.10, -0.93))
            GM.pinch(g["arm"].h, P, Fd, n, 0.010)
            g["arm"].place(g["arm"].h.root.matrix_world.copy(), (0.92, 1.16, 1.02), (0.7, -0.5, -0.5), 0.27)
            hold = P if back < 0.05 else PL + V3((0, 0, 0.004))
            g["milk"].set([M.place(hold + V3((-0.006, 0.006, -0.010)), (0.15, -0.25, 0.95) if back < 0.05 else (0.1, -0.95, 0.12), (1, 0.2, 0), 0.155)])
            F(0, (1.15, 0.95, 1.75), (0.36, 1.66, 0.62), 0.4, 11.0, PALE)
            F(1, (0.85, 0.85, 1.05), (0.50, 1.52, 0.72), 0.3, 3.0, PALE)
        else:
            k = ease(t, t0 + 0.02, T("coin1") - 0.10)
            morning(0.50, 0.30, 0.0)
            lft, away_ = 0.16 * k, k
            Fd, n = V3((-0.80, 0.52, 0.10)), V3((-0.12, 0.05, -0.99))
            E_ = V3((0.360, 1.715, 0.690)) + V3((-0.10, 0.155, 0.085)) * k
            GM.pinch(g["arm"].h, E_, Fd, n, 0.024)
            g["arm"].place(g["arm"].h.root.matrix_world.copy(), (0.82, 1.66, 0.98), (0.5, 0.5, -0.5), 0.29)
            g["flow"].set([tr(PL + V3((-0.02, 0.0, -0.030))) @ rot(0.5, 4, "Z") @ rot(0.16, 4, "X") @ Matrix.Scale(1.30, 4)])
            g["glint"].set(PL + V3((-0.012, -0.006, -0.025)), cam, 0.026 * S(PI * ease(t, T("coin1") - 0.10, T("coin1") + 0.85)), 0.6 * u)
            F(0, (0.95, 0.90, 1.70), (0.36, 1.66, 0.62), 0.5, 12, PALE)
        p1 = g["bed"].pil[1]
        st.pl = getattr(st, "pl", None) or p1.matrix_local.copy()
        p1.matrix_local = tr(V3((-0.115, 0.150, 0.070)) * away_) @ tr((0.05, 2.06, 0.80)) @ rot(-lft, 4, "X") @ rot(0.25 * lft, 4, "Y") @ tr((-0.05, -2.06, -0.80)) @ st.pl
        hero, wide = PL, 0.7

    # ================================================================ one coin, and a bike for 129 dollars
    elif w == "want":
        morning(0.45, 0.34, 0.0)
        g["me"].hide()
        P = cam + (V3((0.60, 2.42, 1.265)) - cam).normalized() * 0.46
        P.z += 0.004 * S(2.2 * t)
        Fd, n = V3((-0.60, 0.76, 0.22)), V3((-0.62, -0.60, 0.50))
        GM.pinch(g["arm"].h, P, Fd, n, 0.004)
        g["arm"].place(g["arm"].h.root.matrix_world.copy(), cam + V3((0.24, 0.02, -0.46)), (0.8, -0.3, -0.5), 0.27)
        d = (V3(cam) - P).normalized()
        g["flow"].set([M.place(P + V3((-0.010, 0.0, 0.010)), d + V3((0.25, 0, 0.1)), (1, 0, 0.2), 1.0)])
        F(0, (0.9, 0.9, 2.1), (0.62, 2.42, 1.5), 0.6, 17, PALE)
        hero, wide = (0.62, 2.42, 1.5), 0.45

    # ================================================================ so I wrote it a note
    elif w == "note":
        q = t - T("note1")
        op = ease(q, 0.62, 0.90)
        pull = ease(q, 1.02, 1.62)
        night(0.8, 0.85, 0.16, 0.7, 1.95 * op, 1.0 * op)
        m["_glow"].default_value = 0.4 + 4.6 * op
        x = 1.810 + 0.30 * pull
        g["note"].set(tr((x, 0.360, 0.0030 + 0.004 * pull)) @ rot(-G2, 4, "Z") @ rot(-G2 + 0.03 + 0.10 * op, 4, "X"), 0.0, 0.0)
        if q > 0.7:
            a = ease(q, 0.75, 1.0)
            X = mouse("c", x + 0.118 - 0.034 * a, 0.360, 0.002, -G2, lean=0.55, drop=0.03, nod=-0.35, hands=(((-0.13, -0.41, 0.235), (0.1, -0.9, -0.42), (0.1, 0.4, -0.9), 1), ((0.13, -0.41, 0.235), (-0.1, -0.9, -0.42), (-0.1, 0.4, -0.9), 1)), feet=M.steps(9 * pull))
            del X
        F(0, (1.05, -0.35, 1.15), (1.82, 0.36, 0.02), 0.4, 6.0, PALE)
        hero, wide = (1.82, 0.36, 0.02), 0.6

    # ================================================================ in the morning I was rich
    elif w == "rich":
        q = t - T("rich1")
        morning(0.50, 0.30, 1.0)
        g["hoard"].set(True)
        k = ease(t, T("morn2") + 0.25, T("rich1") + 0.10)
        kk = ease(q, 0.05, 0.45)
        Mk = tr((0.24, 1.60 - 1.028 * S(1.15 - 0.80 * k), 0.830 - 1.028 * C(-1.15 + 0.80 * k))) @ rot(-1.15 + 0.80 * k, 4, "X") @ Matrix.Scale(0.80, 4)
        hh = lambda s_: hand(Mk, (s_ * (0.20 + 0.06 * kk), -0.270, 0.985 + 0.250 * kk + 0.02 * S(9 * q) * kk), (s_ * 0.12, -0.80, 0.55), (-s_ * 0.05, 0.45, 0.88))    # noqa: E731
        lie(dict(lids=ease(t, t0 + 0.35, t0 + 0.75) * (1 - 0.55 * kk) * (1 - blink(0.9)), smile=0.2 + 0.7 * k, jaw=0.85 * kk + 0.10 * S(11 * q) * kk), nod=0.35 - 0.45 * kk, yaw=0.10 * S(2.6 * q) * kk, up=0.80 * k, hands=(hh(-1), hh(1)), signs=("hang", "hang"))
        r, L = random.Random(8), []
        for i in range(90):                                     # it runs through my fingers
            s0, s_ = 0.02 * i + 0.10, -1 if i % 2 else 1
            v = (q - s0)
            if v < 0:
                continue
            h = hh(s_).translation + V3((r.gauss(0, 0.025), -0.075 + r.gauss(0, 0.02), 0.03))
            z = h.z + 0.6 * r.random() * v - 4.9 * v * v
            x, y = h.x + s_ * 0.22 * r.random() * v, h.y - 0.35 * r.random() * v
            if z < float(M.Hoard.z(x, y)) + 0.004:
                continue
            L.append(tr((x, y, z)) @ rot(9 * v + i, 4, "X") @ rot(7 * v, 4, "Y"))
        g["flow"].set(L)
        for j, (p, ph) in enumerate((((0.44, 0.92, 0.90), 0.0), ((0.05, 0.70, 0.86), 0.5))):
            if j == int(2.2 * u) % 2:
                g["glint"].set(p, cam, 0.045 * S(PI * ((2.2 * u) % 1.0)), 0.7 * u + ph)
        F(0, (0.9, -0.9, 1.9), (0.24, 1.3, 0.8), 0.7, 22, PALE)
        hero, wide = (0.24, 1.40, 0.95), 0.9

    # ================================================================ one whole day
    elif w == "bike":
        night(0.8, 0.72, 0.18, 1.1)
        g["bike"].set(tr((0.885, 1.20, 0.050)) @ Matrix.Scale(0.72, 4), 0.0, 0.0, 0.0, cam, kick=True)
        g["pad"].matrix_world = tr((0.885, 1.20 + 0.62 * 0.72, 0.052))
        P, A_ = g["bike"].grip[0]
        W = tr((0.885, 1.20, 0.050)) @ Matrix.Scale(0.72, 4)
        P, A_ = W @ V3(P), V3(A_).normalized()
        lie(dict(lids=0.0, smile=0.62 + 0.06 * S(1.6 * t), jaw=0.06), nod=0.15, yaw=0.45, tilt=0.10, hands=(QU[0], TG.fist(1, P, A_, (0.55, -0.35, -0.75), 0.80)), signs=("hang", "fist"), hint=(0.35, -0.55, 0.45))
        F(0, (1.5, -0.7, 2.0), (0.6, 1.3, 0.6), 0.7, 17, PALE)
        k = S(PI * ease(t, T("bike2") + 0.05, T("bike2") + 0.95))
        g["glint"].set(W @ V3((0.0, 0.56, 0.92)), cam, 0.055 * k, 0.6 * u)
        hero, wide = (0.60, 1.42, 0.75), 0.9

    # ================================================================ a very, very small note
    elif w == "tiny":
        morning(0.42, 0.30, 0.0)
        at = V3((-0.785, 1.905, 0.5725))
        g["ti1"].set(tr(at) @ rot(0.10, 4, "Z") @ rot(-0.22, 4, "X"), 0.0016)
        k = ease(t, T("another1") - 0.10, T("another1") + 0.75)
        P = at + V3((0.0165, -0.010, 0.001)) + V3((0.13, -0.17, 0.10)) * (1 - k) + V3((0.0008 * S(3 * t), 0, 0.0008 * S(2.3 * t)))
        Fd, n = V3((-0.72, 0.62, -0.30)), V3((-0.35, 0.02, -0.93))
        g["arm"].place(tip(g["arm"].h, P, Fd, n), (-0.30, 1.42, 0.86), (0.6, -0.6, -0.4), 0.27)
        g["comb"].set(tr((-0.900, 1.860, 0.5635)) @ rot(0.5, 4, "Z") @ rot(-G2, 4, "X"), lambda i: 0.0)
        F(0, (-0.35, 1.05, 1.35), (-0.78, 1.9, 0.57), 0.35, 5.0, PALE)
        F(1, (-1.25, 1.30, 0.95), (-0.78, 1.9, 0.57), 0.3, 1.5, (1.0, 0.86, 0.66))
        hero, wide = at, 0.9
    elif w == "peer":
        morning(0.42, 0.34, 0.0)
        at = V3((-0.725, 1.905, 0.5725))
        g["ti1"].set(tr(at) @ rot(0.05, 4, "Z") @ rot(-0.22, 4, "X"), 0.0016)
        k = ease(t, t0 + 0.05, T("small1") + 0.35)
        sq = ease(t, T("small1") + 0.45, T("small1") + 0.80)
        kid(-0.745, 1.255 - 0.055 * (1 - k), PI, 0.0, how="kneel", lean=0.06 + 0.16 * k, nod=0.42 * k, head=0.05 * S(1.3 * u), tilt=0.12 * sq, face=dict(lids=(1.0 - 0.62 * sq) * (1 - blink(0.2)), smile=-0.10, jaw=0.18 * k, gaze=(-0.10, -0.55 * k)), hands=(None, None))
        g["comb"].set(tr((-0.900, 1.900, 0.5635)) @ rot(0.5, 4, "Z") @ rot(-G2, 4, "X"), lambda i: 0.0)
        F(0, (-0.35, 2.20, 1.25), (-0.74, 1.56, 0.92), 0.4, 7.0, PALE)
        F(1, (-1.20, 1.95, 0.85), (-0.74, 1.56, 0.92), 0.3, 2.6, (1.0, 0.84, 0.62))
        hero, wide = (-0.745, 1.60, 0.90), 0.55

    # ================================================================ the reading glass
    elif w in ("lens", "lens2", "lens3"):
        morning(0.42, 0.34, 1.0)
        R = f["cam"].to_3x3()
        X_c, U_c, Z_c = R.col[0].normalized(), R.col[1].normalized(), -R.col[2].normalized()
        q0 = 1 - ease(t, t0 - 0.05, t0 + 0.42) if w != "lens2" else 0.0
        L_ = cam + Z_c * 0.200 + U_c * (0.004 + 0.0012 * S(1.7 * t) - 0.055 * q0) + X_c * (0.0012 * S(1.1 * t) + 0.050 * q0)
        G = Matrix((X_c, Z_c, U_c)).transposed().to_4x4()       # x right, y away from me, z up
        G = tr(L_) @ G @ rot(0.05 + 0.02 * S(1.3 * t) + 0.25 * q0, 4, "Y")
        g["lens"].set(G)
        key = "l2" if w == "lens3" else "l1"
        g["loupe"].set(G @ tr((0, 0.0030, 0)), key)
        P = G @ V3((0, 0, -0.112))
        g["arm"].h.set((1.10, 1.15, 1.20, 1.25), 0.95)
        g["arm"].place(TG.fist(0, P, G.to_3x3().col[2], -X_c * 0.8 + Z_c * 0.5, 1.0), cam + X_c * 0.20 - U_c * 0.30 + Z_c * 0.02, (0.8, -0.3, -0.6), 0.27)
        F(0, cam + V3((-0.35, -0.30, 0.55)), L_, 0.35, 2.6, PALE)
        hero, wide = L_, 0.9

    # ================================================================ my teeth
    elif w == "mine":
        morning(0.42, 0.34, 1.0)
        k = ease(t, T("teeth1") + 0.05, T("teeth1") + 0.55)
        sh = ease(t, T("teeth1") + 0.75, T("teeth1") + 1.10)
        lie(dict(lids=1.0 * (1 - blink(-0.2)), smile=0.75 * k * (1 - sh) - 0.35 * sh, jaw=0.55 * k * (1 - sh), gaze=(0.0, -0.30 * k)), nod=0.30, up=0.75, tilt=0.05 * S(1.5 * u))
        F(0, (0.80, 0.80, 1.60), (0.24, 1.6, 0.92), 0.4, 6.5, PALE)
        F(1, (-0.25, 0.95, 1.05), (0.24, 1.6, 0.90), 0.3, 2.0, (1.0, 0.86, 0.66))
        hero, wide = (0.24, 1.575, 0.91), 0.8

    # ================================================================ Wednesday, Thursday
    elif w in ("wob", "wave"):
        if w == "wob":
            morning(0.40, 0.34, 1.0)
            q = t - T("first1")
            A1 = 0.30 * ease(q, 0.05, 0.9)
            wb = lambda i, low, s_: (A1 * S(13 * q), 0.45 * A1 * S(9 * q + 1)) if (i == 0 and not low and s_ == 1) else (0.0, 0.0)    # noqa: E731
            g["glint"].set((0.2438, 1.556, 0.902), cam, 0.0075 * S(PI * ease(q, 0.10, 0.75)), 0.6 * u)
            gz_ = (0.0, -0.75 * ease(q, 0.1, 0.5))
        else:
            night(0.9, 0.80, 0.18, 0.8)
            q = t - T("thu1")

            def wb(i, low, s_):
                j = s_ * (i + 0.5) + 3.5                        # like the keys of a piano, from one side to the other and back
                k = 0.34 * ease(q, -0.1, 0.7)
                return k * S(8.5 * q - 0.85 * j + 1.4 * low), 0.55 * k * S(8.5 * q - 0.85 * j + 1.2)
            gz_ = (0.35 * S(8.5 * q * 0.5), -0.55)
        lie(dict(lids=1.0 * (1 - blink(0.5)), smile=0.85, jaw=0.62, gaze=gz_), nod=0.30, up=0.75, wob=wb)
        F(0, (0.75, 0.75, 1.50), (0.24, 1.6, 0.90), 0.35, 6.0 if w == "wob" else 5.0, PALE)
        F(1, (-0.20, 0.90, 0.95), (0.24, 1.6, 0.90), 0.3, 2.2, (1.0, 0.86, 0.66))
        hero, wide = (0.24, 1.563, 0.90), 0.9

    # ================================================================ all sales are final
    elif w == "push":
        q = t - T("tried")
        night(0.9, 0.85, 0.16, 0.8, 1.95, 0.9)
        go = 0.30 * ease(t, T("tried") - 0.15, T("back1") + 0.45)
        xh = 1.585 + go
        r, L = random.Random(21), []
        for i in range(150):
            x0, y0, a = 1.62 + 0.24 * r.random() ** 0.8, 0.36 + r.gauss(0, 0.075), r.uniform(0, 6)
            x = max(x0, xh + 0.035 + 0.10 * r.random())
            pr = (x - x0)
            y = 0.36 + (y0 - 0.36) * (1 - 0.72 * ease(x, 1.72, 1.93))
            z = 0.003 + 0.030 * r.random() * (0.35 + 1.2 * min(1, go / 0.2)) * math.exp(-((y - 0.36) / 0.09) ** 2)
            L.append(tr((min(x, 2.10), y, z)) @ rot(a, 4, "Z") @ rot(r.gauss(0, 0.25) + 14 * pr * r.random(), 4, "X"))
        g["flow"].set(L)
        for k, s_ in (("arm", 1), ("arm2", -1)):
            g[k].h.set((0.22, 0.24, 0.27, 0.30), 0.10)
            Fd, n = V3((0.34, s_ * 0.72, -0.60)), V3((0.92, -s_ * 0.24, 0.30))
            g[k].place(grip((xh - 0.060, 0.36 - s_ * 0.150, 0.118), Fd, n), cam + V3((-0.02, -s_ * 0.24, -0.10)), (0.1, -s_ * 0.8, -0.2), 0.27)
        F(0, (1.15, -0.45, 1.05), (1.75, 0.36, 0.03), 0.4, 5.0, PALE)
        hero, wide = (1.76, 0.36, 0.04), 0.7
    elif w == "sales":
        q = t - T("m2")
        night(0.9, 0.85, 0.16, 0.8, 1.95 - 1.92 * ease(t, T("m2_e") + 0.12, T("m2_e") + 0.40), 1.0)
        L, r = [], random.Random(5)
        for i in range(16):                                     # they roll back on their edges
            v = u - 0.02 - 0.075 * i
            if v < 0:
                continue
            a, y0 = r.uniform(-0.55, 0.35), 0.36 + r.uniform(-0.040, 0.040)
            s_ = 0.62 * v
            fall = ease(s_, 0.38 + 0.25 * r.random(), 0.62 + 0.25 * r.random())
            s_ = min(s_, 0.60 + 0.2 * r.random())
            L.append(tr((1.99 - s_ * C(a), y0 + s_ * S(a), 0.0129 * C(1.45 * fall) + 0.002 * fall)) @ rot(-a, 4, "Z") @ rot(G2 - 1.50 * fall, 4, "X") @ rot(-s_ / 0.0125, 4, "Z"))
        g["flow"].set(L)
        j = lips("m2")
        k = ease(q, 0.55, 0.85)
        X = mouse("c", 1.945, 0.356, 0.002, -G2 - 0.10, jaw=1.1 * j, nod=0.02 + 0.06 * S(4 * q) * k, yaw=-0.20, lids=0.80 * (1 - blink(0.2)), lean=0.05,
                  hands=(((-0.150, -0.300, 0.620 + 0.05 * k), (0.15, -0.45, 0.88), (0.10, -0.90, -0.42), 0), HOLD(1)), sway=0.2 * S(2 * t))
        if t < T("m2_e") + 0.42:
            lantern("la", 0, X @ g["c"].b.matrix_basis @ V3((0.175, -0.280, 0.710)), e=0.016, swing=0.05 * S(2 * t))
        else:
            g["c"].set()
        F(0, (1.15, -0.30, 0.75), (1.90, 0.36, 0.08), 0.3, 3.4, PALE)
        hero, wide = (1.93, 0.356, 0.085), 0.8

    # ================================================================ a light in the wall
    elif w == "light":
        k = ease(t, T("saw1") - 0.25, T("light1") + 0.10)
        night(0.0, 1.05, 0.10, 1.1, 0.95 * k, 2.6 * k)
        m["_glow"].default_value = 0.2 + 8.0 * k
        lie(dict(lids=1.0 * (1 - blink(0.1)), smile=-0.15, jaw=0.15 * k), nod=0.10, yaw=0.95 * ease(t, T("light1") - 0.15, T("light1") + 0.30), up=0.60 + 0.15 * k)
        F(0, (-0.9, 0.2, 2.2), (0.5, 0.9, 0.5), 0.8, 5.0, MOON)
        hero, wide = (0.9, 0.9, 0.5), 0.5
    elif w == "eye":
        light((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), 0.06, 0.95)
        g["room"].set(True, 0.4, (0.10, 0.17, 0.40), 0.0, 2.6, 0.0)
        g["bed"].off()
        g["room"].back.hide_render = True
        k = ease(t, t0 - 0.1, t0 + 0.45)
        M_k = tr((1.795 + 0.050 * k - 0.0, 0.330, 0.112))
        # only my head is needed: I lie on the floor on my belly
        x = M_k.translation.x
        kid(x - 1.146 - 0.012, 0.336, G2, 0.0400, lean=G2 - 0.02, nod=-1.42, head=0.0, face=dict(lids=1.0 * (1 - blink(-t0 - 0.9 + 1.6, 50)) * (0.78 + 0.22 * ease(t, T("looked1") + 0.3, T("looked1") + 0.6)), smile=0.0, jaw=0.0, gaze=(0.30 * S(1.8 * u), -0.05)))
        for k_, y, dn in (("c", 0.410, 0.0), ("m3", 0.312, 0.9)):
            yaw, nod = aim(2.035, y, 0.002, G2 + PI, (1.90, 0.36, 0.095))
            mouse(k_, 2.035, y, 0.002, -G2, yaw=yaw * 0.9, nod=nod * 0.8, lids=1.0, sway=0.3 * S(1.7 * t + dn), hands=((None, None) if k_ == "c" else (None, None)))
        F(0, (2.15, 0.37, 0.150), (1.80, 0.345, 0.09), 0.03, 0.20, WARM)
        F(1, (1.55, -0.55, 0.75), (1.70, 0.30, 0.10), 0.3, 1.2, MOON)
        hero, wide = (1.895, 0.36, 0.09), 0.8

    # ================================================================ a palace
    elif w in ("palace", "tower", "stare"):
        light((0, 0, 0), (0, 0, 0), 0.05, 0.72)
        g["pal"].set(True, 1.0)
        F(0, w_(-3.5, -2.5, 7.5), w_(0.3, 7.0, 4.0), 2.6, 330, (0.56, 0.68, 1.0))
        F(1, w_(3.8, 2.2, 7.0), w_(2.0, 11.0, 7.0), 2.2, 260, (0.62, 0.44, 0.90))
        ux, uy, ur, uh = 2.95, 5.3, 0.98, 3.05
        L = []
        look_ = None
        if w == "palace":
            z0 = M.gz
            for i in range(9):                                  # a line to the gate, one behind the other
                s_ = ((0.90 * t + 0.95 * i) % 8.6) - 0.6
                x, y = -0.9 + 0.11 * s_ + 0.25 * S(1.1 * i), -1.4 + s_ * 0.86
                y = min(y, 6.1)
                stp = max(0.0, min(0.25, 0.25 - 0.21 * (5.10 - y))) if y > 4.4 else z0(x, y)
                L.append((("lamp", "clip", "rope", "lamp", "idle", "lamp", "clip", "ladder", "lamp")[i], WX + x * (1 - ease(y, 2.0, 5.0)), y, stp, PI - 0.12, 0.90 * t, None))
            for i, (x, y, a) in enumerate(((-2.35, 2.85, 2.3), (-1.25, 2.75, 3.6), (-0.95, 3.75, 4.4), (1.6, 3.3, 2.4), (2.2, 2.9, 3.4))):
                L.append((("idle", "clip", "lamp", "rope", "idle")[i], WX + x, y, z0(x, y), a, 0.0, None))
        for i, j in enumerate((0, 1, 2, 3, 4)):                 # on the scaffold
            a = -PI + PI / 10 + j * PI / 5
            for dk in (0, 1):
                if (i + dk) % 2 and w == "palace":
                    continue
                x, y = ux + 1.19 * C(a), uy + 1.19 * S(a)
                face_ = a + G2 + PI                             # to the tower
                L.append((("clip", "idle", "lamp", "rope", "idle")[(i + 2 * dk) % 5], WX + x, y, g["pal"].dk[dk], face_, 0.0, look_))
        if w != "palace":
            q = t - T("waiting1")
            tn = ease(q, -0.10, 0.45) if w == "stare" else 0.0
            out = []
            for i, (kind, x, y, z, a, way, _) in enumerate(L):
                k = ease(q, -0.12 + 0.05 * i, 0.22 + 0.05 * i) if w == "stare" else 0.0
                yaw, nod = aim(x, y, z, a + (PI - 0.35 * (1 if i % 2 else -1)) * k, cam, 1.0)
                out.append((kind, 0, tr((x, y, z)) @ rot(a + (PI - 0.35 * (1 if i % 2 else -1)) * k, 4, "Z"), yaw * k + 0.12 * S(1.2 * t + i) * (1 - k), nod * k))
            g["crowd"].set(out)
            for q_, p in zip(st.pt, g["crowd"].lamps):
                q_.location, q_.data.energy, q_.data.shadow_soft_size = p, 9.0, 0.05
            # one of them has a tooth in its paws and a place for it
            a = -G2 + 0.02
            dz = g["pal"].dk[1]
            back = ease(q, 0.0, 0.40) if w == "stare" else 0.0
            P = w_(ux - 0.33, uy - 1.17, dz)
            X = mouse("m2", *P, PI - 0.25 + (PI - 0.1) * back, 1.0, hands=(((-0.055, -0.270, 0.640), (0.25, -0.75, 0.60), (0.95, 0.1, 0.1), 0), ((0.055, -0.270, 0.640), (-0.25, -0.75, 0.60), (-0.95, 0.1, 0.1), 0)), nod=0.25 * (1 - back) - 0.10 * back, lids=1 - blink(0.7), yaw=0.0)
            g["milk"].set([X @ g["m2"].b.matrix_basis @ M.place((0, -0.335, 0.665), (0, -0.35, 0.94), (1, 0, 0), 1.35)])
            Y = mouse("c", *w_(ux + 0.38, uy - 1.17, dz), PI + 0.35 + (-PI - 0.45) * back, 1.0, hands=(((-0.13, -0.29, 0.66), (0.1, -0.75, 0.6), (0.2, 0.5, -0.8), 0), HOLD(1)), nod=-0.05, lids=1 - blink(1.9))
            lantern("la", 4, Y @ g["c"].b.matrix_basis @ V3((0.175, -0.280, 0.710)), 1.0, 11.0, 0.05 * S(2 * t))
            F(2, w_(1.4, 1.2, 4.0), w_(2.9, 4.2, 2.8), 0.9, 34, PALE)
            hero, wide = w_(2.9, 4.1, 2.9), 0.7
            del a, tn
        else:
            host(L, 9.0, 1.0)
            hero, wide = w_(0, 5.8, 3.0), 0.4

    # ================================================================ on Friday night they came
    elif w == "march":
        q = t - T("came1")
        night(0.0, 1.00, 0.12, 1.2, 2.05 * ease(t, t0 + 0.05, t0 + 0.42), 1.6)
        m["_glow"].default_value = 7.0
        L = []
        head = 0.40 * (t - t0 - 0.30)                    # how far the first one has come
        for i in range(24):
            s_ = head - 0.088 * i
            if s_ < 0:
                continue
            x, y = 2.08 - s_, 0.36 + (0.030 if i % 2 else -0.030) * (1 + 1.4 * ease(s_, 0.25, 0.55))
            tu = ease(s_, 0.35, 0.95)
            y -= 0.18 * tu * max(0, s_ - 0.35)
            kind = ("lamp", "clip", "rope", "lamp", "idle", "ladder", "lamp", "pull", "lamp", "rope", "idle", "clip")[i % 12]
            L.append((kind, x, y, 0.002, -G2 + 0.10 * tu, s_, None))
        host(L, 0.028)
        F(0, (0.95, -0.65, 0.85), (1.6, 0.3, 0.05), 0.4, 7.0, MOON)
        F(1, (0.95, 0.35, 0.45), (1.65, 0.33, 0.06), 0.25, 2.2, PALE)
        hero, wide = (1.62, 0.32, 0.07), 0.6

    # ================================================================ they had my note with them
    elif w in ("quilt", "saw", "whose", "show"):
        night(0.0, 1.00, 0.13, 1.1)
        r = random.Random(3)
        at = None
        k = 0.0
        if w == "show":                                         # everything that has teeth
            q = t - T("things1")
            sx = 0.105 * S(2.35 * (q + 0.55))
            Pc = V3((0.150 + sx, 1.290, 1.090 + 0.012 * S(3 * q)))
            Mc = tr(Pc) @ rot(0.10 + 0.10 * S(2.35 * (q + 0.35)), 4, "Y")
            g["comb"].set(Mc, lambda i: 0.0)
            hd_ = TG.fist(0, Mc @ V3((-0.066, 0, 0.012)), Mc.to_3x3() @ V3((1, 0, 0)), (0.10, -0.25, 0.95), 0.80)
            lie(dict(lids=1 - blink(0.4), smile=0.80, jaw=0.22 + 0.10 * S(5 * q), gaze=(0.2 * S(2.35 * (q + 0.5)), 0.05)), nod=0.05, up=0.75, tilt=0.08, hands=(hd_, QU[1]), signs=("fist", "hang"))
            at = Mc @ V3((0.02, 0, -0.01))
            F(1, (-0.15, 0.95, 1.35), (0.2, 1.50, 0.98), 0.3, 4.2, (1.0, 0.84, 0.62))
            F(2, (0.75, 0.30, 1.45), (0.25, 0.9, 0.85), 0.35, 4.0, PALE)
        elif w in ("saw", "whose"):
            q = t - T("saw2")
            if w == "saw":
                k = ease(q, 0.05, 0.5)
                lie(dict(lids=1.0 * (1 - blink(0.6)), smile=-0.45 * (1 - 0.6 * k), jaw=0.30 * (1 - k), gaze=(0.35 * S(3.1 * u) * (1 - k), -0.45)), nod=0.32, up=0.75, tilt=0.08 * k)
            else:
                k = ease(t, T("whose1") + 0.05, T("whose1") + 1.05)
                lie(dict(lids=(1.0 - 0.38 * k) * (1 - blink(0.9)), smile=0.05 + 0.90 * k, jaw=0.20 * k, gaze=(0.0, -0.42 + 0.35 * k)), nod=0.28 - 0.10 * k, up=0.75, tilt=0.08 + 0.06 * k)
            F(1, (0.24, 1.02, 0.80), (0.24, 1.6, 0.93), 0.22, 1.25, WARM)
            F(2, (-0.30, 1.05, 1.15), (0.24, 1.6, 0.95), 0.3, 1.1, PALE)
        full = w in ("quilt", "show")
        if full:
            a0 = PI
            L = []
            for i, (x, y, kind) in enumerate(((-0.10, 0.90, "lamp"), (0.55, 0.92, "lamp"), (0.02, 0.80, "rope"), (0.43, 0.80, "clip"), (0.20, 0.74, "lamp"), (-0.16, 0.70, "idle"), (0.33, 0.66, "ladder"), (0.10, 0.62, "pull"), (0.55, 0.70, "lamp"), (-0.03, 0.52, "clip"), (0.24, 0.50, "idle"), (0.44, 0.50, "rope"))):
                x = min(x, 0.44) if x > 0.44 else x
                if w == "show":
                    y -= 0.02
                L.append((kind, x, y, top(x, y) + 0.004, a0 + 0.5 * (0.24 - x), 0.0, at if at is not None else V3((0.24, 1.55, 1.05))))
            host(L, 0.045)
            ny = 1.02
            if w == "quilt":
                zq = top(0.24, ny)
                rise = ease(t, T("had1") - 0.15, T("had1") + 0.40)
                Mn = tr((0.24, ny, zq + 0.058 + 0.022 * rise)) @ rot(PI, 4, "Z") @ rot(-0.10, 4, "X")
                g["note"].set(Mn, 0.004)
                for k_n, s_ in (("m2", -1), ("m3", 1)):
                    x = 0.24 + s_ * 0.0745
                    hz_ = (Mn @ V3((-s_ * 0.0560, 0, 0.004))).z
                    zf = top(x, ny - 0.012) + 0.003
                    own = lambda dz: ((-s_ * -1 * 0.150, -0.170, (hz_ - zf) * 10 + dz), (s_ * 0.85, -0.45, 0.25), (0, -0.4, -0.9), 1)    # noqa: E731,B023
                    H_ = (own(0.09), own(-0.12)) if s_ < 0 else (own(-0.12), own(0.09))
                    yaw, nod = aim(x, ny - 0.012, zf, PI, cam)
                    mouse(k_n, x, ny - 0.012, zf, PI, hands=H_, yaw=0.6 * yaw, nod=nod, lids=1 - blink(0.5 + s_), sway=0.25 * S(1.6 * t + s_))
                x, y = 0.115, 1.085
                zf = top(x, y) + 0.004
                a = PI - 0.35
                tp = 0.03 * S(PI * 2 * max(0, t - T("much1")))
                yaw, nod = aim(x, y, zf, a, cam)
                X = mouse("c", x, y, zf, a, yaw=yaw * 0.9, nod=nod, lids=1 - blink(1.1), hands=(HOLD(-1), ((0.255, -0.090 + tp, 0.560), (0.93, -0.10, 0.25), (0.1, 0.2, -0.95), 0)))
                lantern("la", 4, X @ g["c"].b.matrix_basis @ V3((-0.175, -0.280, 0.710)), e=0.030, swing=0.05 * S(2 * t))
                F(0, (0.45, 1.45, 1.55), (0.24, 0.95, 0.80), 0.3, 4.6, PALE)
                F(1, (-0.55, 0.35, 1.45), (0.24, 0.80, 0.80), 0.4, 7.0, MOON)
                hero, wide = (0.24, 1.02, 0.80), 0.7
            else:
                hero, wide = (0.18, 1.42, 1.02), 0.55
        else:
            hero, wide = (0.24, 1.57, 0.93), 0.8

    # ================================================================ the combs, the saw, the rake, every single zipper
    elif w == "comb":
        night(1.0, 0.70, 0.18, 0.6)
        q = t - T("combs1") + 0.10
        front = 40.0 * ease(q, 0.0, 1.05)
        X = tr((-0.800, 1.880, 0.5635)) @ rot(-0.06, 4, "Z") @ rot(-G2, 4, "X")
        g["comb"].set(X, lambda i: 0.0 if i >= front else max(0.0001, q - 1.05 * (i / 40.0) ** 0.8), (0.0, -0.32, 0.0))
        x = -0.885 + 0.158 * min(1.0, front / 40.0)
        Y = mouse("m2", x, 1.822, 0.5605, PI - 0.35, feet=M.steps(q * 9), lean=0.42, nod=0.35, hands=(((-0.075, -0.300, 0.300 + 0.05 * S(26 * q)), (0.05, -0.75, -0.65), (0.3, 0.5, -0.8), 1), ((0.085, -0.290, 0.360 - 0.05 * S(26 * q)), (-0.05, -0.75, -0.65), (-0.3, 0.5, -0.8), 1)), lids=1.0)
        del Y
        F(0, (-0.45, 1.15, 1.25), (-0.80, 1.88, 0.57), 0.3, 3.4, PALE)
        hero, wide = (-0.80, 1.85, 0.59), 0.9
    elif w in ("sawn", "rake", "zip"):
        light((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), 0.10, 0.80)
        F(0, x_(-1.2, -1.9, 2.4), x_(0, 0, 1.45), 0.7, 42, MOON)
        F(1, x_(0.7, -1.2, 1.9), x_(0.0, 0, 1.50), 0.4, 24, (1.0, 0.82, 0.58))
        if w == "sawn":
            q = t - T("saw3") + 0.18
            front = 41.0 * ease(q, 0.0, 0.95)
            g["saw"].set(tr(x_(-0.02, -0.062, 1.420)), lambda i: 0.0 if i >= front else max(0.0001, q - 0.95 * (i / 41.0) ** 0.8), (0.0, -0.20, 0.0))
            x = -0.300 + 0.50 * min(1.0, front / 41.0)
            X = mouse("m2", *x_(x, -0.052, 1.3135), G2 - 0.30, feet=M.steps(q * 11), nod=-0.55, hands=(((-0.110, -0.150, 0.900), (0.05, -0.20, 0.97), (0.3, -0.9, 0), 1), ((0.110, -0.150, 0.880), (-0.05, -0.20, 0.97), (-0.3, -0.9, 0), 0)))
            Y = mouse("c", *x_(x - 0.15, -0.050, 1.3135), G2 - 0.45, feet=M.steps(q * 11 + 1), nod=-0.30, hands=(HOLD(-1), None))
            lantern("la", 4, Y @ g["c"].b.matrix_basis @ V3((-0.175, -0.280, 0.710)), e=0.045, swing=0.1 * S(6 * q))
            del X
            hero, wide = x_(-0.02, -0.06, 1.40), 0.8
        elif w == "rake":
            q = t - T("rake1") + 0.15
            front = 12.6 * ease(q, 0.0, 0.85)
            g["rake"].set(tr(x_(0, -0.060, 1.980)), lambda i: 0.0 if i >= front else max(0.0001, q - 0.85 * (i / 12.6) ** 0.8), (0.0, -0.12, 0.0))
            x = -0.180 + 0.335 * min(1.0, front / 12.0)
            mouse("m2", *x_(x, -0.060, 1.9955), 0.25, lean=0.62, nod=0.42, drop=0.04, hands=(((-0.090, -0.330, 0.180), (0.05, -0.55, -0.83), (0.3, 0.6, -0.6), 1), ((0.090, -0.330, 0.180), (-0.05, -0.55, -0.83), (-0.3, 0.6, -0.6), 1)), feet=M.steps(q * 8))
            hero, wide = x_(0, -0.09, 1.97), 0.8
        else:
            q = t - T("zip1") + 0.22
            k = min(1.0, max(0.0, q / 1.10)) ** 1.25 * 0.97
            Z = tr(x_(0.84, -0.115, 1.275))
            g["zip"].set(Z, k)
            zs = 1.275 + 0.340 - 0.330 * k
            kick = S(17 * q) * (0.0 < q < 1.15)
            mouse("m2", *x_(0.84, -0.156, zs - 0.112), PI, lean=-0.10, tip_=0.04 * S(9 * q), nod=-0.10, yaw=0.95 * (1 - 0.0 * k), lids=1.0, hands=(((-0.028, -0.155, 0.830), (0.05, -0.35, 0.93), (0.4, -0.9, 0), 1), ((0.028, -0.160, 0.800), (-0.05, -0.35, 0.93), (-0.4, -0.9, 0), 1)),
                  feet=((-0.10 - 0.03 * kick, -0.03 + 0.06 * kick, 0.02, 0.6), (0.10 - 0.03 * kick, -0.03 - 0.06 * kick, 0.02, 0.6)), sway=0.5 * kick)
            F(2, x_(0.55, -1.3, 1.6), x_(0.84, -0.1, 1.42), 0.4, 9, PALE)
            hero, wide = x_(0.84, -0.12, 1.44), 0.8

    # ================================================================ they took everything
    elif w == "cart":
        night(0.0, 0.95, 0.13, 1.1, 2.05, 1.7)
        m["_glow"].default_value = 7.0
        s_ = 0.17 * u
        xc = 1.16 + s_
        ck = max(0.0, S(7.5 * t)) ** 2
        g["cart"].set(tr((xc, 0.36, 0.0)) @ rot(G2, 4, "Z") @ Matrix.Scale(0.62, 4), s_ / 0.62, 0.55 * ck)
        L = [("pull", xc + 0.225, 0.325, 0.002, G2, s_, None), ("pull", xc + 0.225, 0.395, 0.002, G2, s_ + 0.02, None), ("lamp", xc + 0.40, 0.36, 0.002, G2, s_, None), ("lamp", xc - 0.20, 0.315, 0.002, G2, s_, None), ("rope", xc - 0.20, 0.405, 0.002, G2, s_ + 0.02, None), ("clip", xc - 0.33, 0.36, 0.002, G2, s_, None)]
        host(L, 0.035)
        for k_r, y in (("ro1", 0.325), ("ro2", 0.395)):
            g[k_r].set([(xc + 0.104, 0.36 + (y - 0.36) * 0.7, 0.038), (xc + 0.160, y, 0.046), (xc + 0.222, y, 0.056), (xc + 0.252, y, 0.052)])
        F(0, (xc - 0.25, -0.45, 0.62), (xc, 0.36, 0.06), 0.3, 6.5, PALE)
        hero, wide = (xc, 0.36, 0.08), 0.7

    # ================================================================ and then they shook my hand
    elif w == "shake":
        q = t - T("shook1")
        night(0.0, 0.95, 0.14, 1.1, 1.95, 1.3)
        m["_glow"].default_value = 6.0
        k = ease(q, -0.55, -0.12)
        b_ = 0.0085 * S(2 * PI * 2.1 * max(0.0, q)) * (1 - ease(q, 1.15, 1.5))
        P = V3((1.488, 0.232, 0.066 + b_)) + V3((-0.02, -0.07, -0.015)) * (1 - k)
        Fd = V3((0.10, 0.97, 0.10 + 6 * b_))
        n = V3((0.10, 0.08, -0.98))
        F_h = grip((0, 0, 0), Fd, n)
        off = V3((0.0285 * 0.8, 0.0, 0.158 * 0.8))
        hd_ = tr(P - F_h.to_3x3() @ off) @ F_h
        Mk = kid(1.515, -1.215, PI, 0.105, lean=G2 - 0.06, nod=-0.95, tilt=0.10, head=-0.10, face=dict(lids=1 - blink(0.3), smile=0.55, jaw=0.12, gaze=(0.10, 0.0)), hands=(None, hd_), signs=("rest", "point"), hint=(0.70, 0.30, -0.30))
        del Mk
        zp = (P.z - 0.002) * 10
        X = mouse("c", 1.492, 0.262, 0.002, 0.0, nod=-0.16, yaw=-0.12, lids=1 - blink(1.2), lean=0.10, jaw=0.0, hands=(((-0.045, -0.262, zp + 0.05), (0.10, -0.92, 0.10), (0.75, 0.2, -0.6), 1), ((0.060, -0.250, zp - 0.06), (-0.15, -0.92, 0.15), (-0.75, 0.2, 0.6), 1)))
        lantern("la", 0, (1.62, 0.245, 0.0238), e=0.028)
        L = [("lamp", 1.60, 0.37, 0.002, -0.15, 0.0, (1.5, 0.0, 0.18)), ("clip", 1.40, 0.36, 0.002, 0.25, 0.0, (1.5, 0.0, 0.18)), ("idle", 1.52, 0.43, 0.002, 0.0, 0.0, (1.5, 0.0, 0.18)), ("rope", 1.69, 0.46, 0.002, -0.3, 0.0, (1.5, 0.0, 0.18))]
        L = [q_ for q_ in L]
        out = []
        for kind, x, y, z, a, way, at in L:
            yaw, nod = aim(x, y, z, a, at)
            out.append((kind, 0, tr((x, y, z)) @ rot(a, 4, "Z") @ Matrix.Scale(0.1, 4), yaw, nod))
        g["crowd"].set(out)
        for q_, p in zip(st.pt[1:], g["crowd"].lamps):
            q_.location, q_.data.energy, q_.data.shadow_soft_size = p, 0.030, 0.0035
        del X
        F(0, (0.85, 0.05, 0.80), (1.50, 0.08, 0.10), 0.3, 3.2, PALE)
        F(1, (1.15, 0.62, 0.45), (1.50, 0.02, 0.14), 0.25, 1.2, WARM)
        hero, wide = (1.49, 0.20, 0.09), 0.8

    # ================================================================ nothing in our house has teeth any more
    elif w in ("break", "opa"):
        light((0.62, 0.66, 0.70), (0.40, 0.50, 0.66), 0.30, 0.42)
        m["_sky"].default_value, m["_skyc"].default_value = 1.9, (0.80, 0.88, 1.0, 1)
        F(0, k_(0.0, 1.55, 1.95), k_(0, 0.1, 0.75), 0.9, 34, (1.0, 0.90, 0.74))
        F(1, k_(-0.9, -1.8, 2.1), k_(0, 0.4, 0.95), 0.9, 30, PALE)
        F(2, k_(1.2, -1.2, 1.3), k_(0.1, 0.5, 0.95), 0.6, 7, (1.0, 0.84, 0.62))
        KX_, KY_ = KX + 0.36, 0.60
        fk = None
        if w == "break":
            q = t - T("nothing1")
            pk = 1 - abs(S(4.6 * max(0, q))) if q < 1.70 else 0.0
            up = ease(q, 1.55, 1.95)
            tp = k_(0.352 - 0.020 * S(2 * q), -0.075, 0.7285 + 0.045 * (1 - pk) * (1 - up)).lerp(k_(0.262, 0.215, 0.965), up)
            dr = V3((-0.36, 0.72, 0.60)).lerp(V3((-0.12, 0.22, -0.97)), up).normalized()
            if up > 0:
                dr = V3((-0.36 + 0.30 * up, 0.72 - 0.45 * up, 0.60 - 1.55 * up)).normalized()
            fk = M.place(tp, dr, (1, 0.2, 0))
            hd_ = TG.fist(0, tp + dr * 0.112, dr if up < 0.5 else dr, V3((0.15, -0.70, 0.30)), 0.80)
            kid(KX_, KY_, 0.0, how="sit", nod=0.32 - 0.22 * up, head=-0.05 - 0.10 * up, face=dict(lids=1 - blink(0.2), smile=-0.05 + 0.25 * up, jaw=0.0, gaze=(-0.15 * up, -0.35 + 0.30 * up)), hands=(hd_, ((0.150, -0.330, 1.075), (-0.10, -0.95, -0.12), (0, 0.10, -0.99))), signs=("fist", "hang"))
            gl = tr(k_(-0.225, 0.090, 0.7030))
            g["opa"].pose(tr(k_(-0.34, 0.62, 0)), dict(lids=0.9 * (1 - blink(1.0)), smile=0.1, jaw=0.06, gaze=(0.1, -0.4)), None, drop=0.36, nod=0.15, feet=((-0.12, -0.36, 0.0, 0), (0.12, -0.36, 0.0, 0)))
            hero = k_(0.33, 0.35, 0.90)
        else:
            q = t - T("gp1")
            j = lips("gp1")
            lk = ease(q, -0.35, 0.05)
            sh_ = ease(t, T("teesh1") + 0.25, T("teesh1") + 0.65)
            Pg = k_(-0.33, 0.170, 0.905 + 0.004 * S(2 * t))
            gl = tr(Pg + V3((0, 0, -0.052))) @ rot(0.10 * S(1.5 * t), 4, "Y")
            hd_ = M.B.grip(V3((0, 0, 0)), V3((0, 0, 1)), V3((0, -1, 0)))
            out_ = V3((0.55, -0.80, 0.05))
            hd_ = TG.fist(0, Pg, (0, 0, 1), out_, 1.28)
            g["opa"].g.hands[0].set((0.70, 0.72, 0.75, 0.80), 0.55)
            g["opa"].pose(tr(k_(-0.34, 0.62, 0)), dict(lids=1.0 * (1 - blink(0.8)), smile=-0.10, jaw=1.0 * j, gaze=(0.10 + 0.35 * sh_, -0.55 * lk * (1 - sh_))), None, drop=0.36, nod=0.20 * lk - 0.12 * sh_, turn=0.10 + 0.45 * sh_, tilt=0.06 * S(3 * q) * (j > 0.05), hands=(hd_, None), hint=(0.75, 0.45, -0.50), feet=((-0.12, -0.36, 0.0, 0), (0.12, -0.36, 0.0, 0)))
            aw = ease(t, T("teesh1") + 0.10, T("teesh1") + 0.55)
            kid(KX_, KY_, 0.0, how="sit", nod=0.02, head=-0.35 * (1 - aw) * lk + 0.75 * aw, tilt=0.06 * aw, face=dict(lids=1.0 * (1 - blink(0.1)), smile=0.0 - 0.25 * aw, jaw=0.0, gaze=(0.45 * aw, 0.25 * aw)), hands=(((-0.150, -0.330, 1.075), (0.10, -0.95, -0.12), (0, 0.10, -0.99)), ((0.150, -0.330, 1.075), (-0.10, -0.95, -0.12), (0, 0.10, -0.99))), signs=("hang", "hang"))
            hero = k_(-0.12, 0.45, 1.03)
        g["kit"].set(True, fk, gl)
        wide = 0.8

    # ================================================================ and I hadn't even asked
    elif w == "again":
        morning(0.42, 0.34, 1.0)
        at = V3((0.262, 1.345, top(0.262, 1.345) + 0.0365))
        g["ti2"].set(tr(at) @ rot(0.0, 4, "Z") @ rot(-0.20, 4, "X"), 0.0016)
        k = ease(t, T("morn3") - 0.10, T("morn3") + 0.30)
        lie(dict(lids=(0.0 + 1.0 * k) * (1 - blink(-0.9)), smile=0.12 - 0.35 * ease(t, T("another2"), T("another2") + 0.5), jaw=0.0, gaze=(0.0, -0.75 * ease(t, T("another2") - 0.25, T("another2") + 0.1))), nod=0.62 + 0.12 * ease(t, T("another2") - 0.2, T("another2") + 0.2), up=0.10, hands=(None, None))
        g["glint"].set(at, cam, 0.016 * S(PI * ease(t, T("another2") - 0.05, T("another2") + 0.65)), 0.6 * u)
        F(0, (0.85, 0.80, 1.60), (0.24, 1.6, 0.92), 0.4, 6.5, PALE)
        hero, wide = (0.25, 1.45, 0.92), 0.55
    elif w == "didnt":
        morning(0.42, 0.34, 1.0)
        k = ease(t, T("asked2"), T("asked2") + 0.45)
        lie(dict(lids=1.0 * (1 - blink(0.3)), smile=-0.30 - 0.15 * k, jaw=0.22 * k, gaze=(0.45 * S(2.6 * u) * (1 - k), -0.25 + 0.20 * k)), nod=0.22, up=0.75, tilt=0.06)
        F(0, (0.80, 0.80, 1.55), (0.24, 1.6, 0.92), 0.4, 6.5, PALE)
        F(1, (-0.25, 0.95, 1.05), (0.24, 1.6, 0.90), 0.3, 1.6, (1.0, 0.86, 0.66))
        hero, wide = (0.24, 1.57, 0.93), 0.8

    # ================================================================ the rest of me
    elif w == "tape":
        q = t - T("much3")
        night(0.0, 1.00, 0.14, 1.3)
        lie(dict(lids=0.0, smile=0.05, jaw=0.10 + 0.05 * S(1.7 * t)), nod=0.05, up=-0.25, hands=(None, None))
        pullt = 0.012 * S(5.5 * q)
        A_ = V3((0.240, 0.435, top(0.24, 0.435) + 0.004))
        B_ = V3((0.240, 1.775, 0.956))
        mouse("m3", *A_, PI, lean=-0.18, hands=(((-0.045, -0.220, 0.440), (0.25, -0.75, 0.55), (0.4, 0.6, 0.2), 1), ((0.050, -0.215, 0.360), (-0.25, -0.75, 0.55), (-0.4, 0.6, 0.2), 1)), nod=-0.12, lids=1 - blink(0.6))
        X = mouse("m2", *B_, 0.0, lean=0.30, hands=(((-0.045, -0.240, 0.300), (0.25, -0.75, 0.25), (0.4, 0.6, 0.2), 1), ((0.050, -0.235, 0.230), (-0.25, -0.75, 0.25), (-0.4, 0.6, 0.2), 1)), nod=0.30, lids=1 - blink(1.7))
        P0, P1 = A_ + V3((0, 0.0225, 0.040)), X @ g["m2"].b.matrix_basis @ V3((0, -0.250, 0.265))
        pts = [P0]
        for y in (0.62, 0.85, 1.08, 1.30, 1.48):
            pts.append(V3((0.24 + 0.004 * S(3 * y), y, max(top(0.24, y) if y < 1.40 else 0.915, 0.0) + 0.010 + (0.014 + pullt) * S(PI * (y - 0.45) / 1.2))))
        pts.append(V3((0.24, 1.60, 0.945)))
        g["tape"].set(pts + [P1], (1, 0, 0.05), 0.017)
        L = [("clip", 0.40, 0.98, top(0.40, 0.98) + 0.004, PI + 0.9, 0.0, (0.24, 1.0, 0.75)), ("lamp", 0.06, 1.12, top(0.06, 1.12) + 0.004, PI - 0.6, 0.0, (0.24, 1.6, 0.95)), ("lamp", 0.40, 0.66, top(0.40, 0.66) + 0.004, PI + 0.4, 0.0, (0.24, 1.6, 0.95)), ("idle", 0.08, 0.80, top(0.08, 0.80) + 0.004, PI - 0.4, 0.0, (0.24, 1.6, 0.95))]
        host(L, 0.060)
        y = 1.36
        X = mouse("c", 0.36, y, top(0.36, y) + 0.006, PI - 0.55, nod=0.25, lids=1 - blink(1.1), hands=(HOLD(-1), ((0.10, -0.26, 0.42), (-0.1, -0.8, -0.5), (-0.3, 0.4, -0.85), 0)))
        lantern("la", 4, X @ g["c"].b.matrix_basis @ V3((-0.175, -0.280, 0.710)), e=0.060, swing=0.05 * S(2 * t))
        F(0, (1.35, 0.25, 1.95), (0.24, 1.15, 0.80), 0.5, 11.0, MOON)
        F(1, (0.95, 1.35, 1.55), (0.24, 1.25, 0.85), 0.3, 4.0, PALE)
        hero, wide = (0.24, 1.25, 0.86), 0.7
    if w not in ("put", "morn") and getattr(st, "pl", None):
        g["bed"].pil[1].matrix_local = st.pl
    if w != "eye":
        g["room"].back.hide_render = where != "room"
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * 2.6 / wide
    d.focus_distance = focus(st, f)
    bpy.context.view_layer.update()


def movers(st):
    import bpy
    import souris as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    ok = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    fam = lambda q: ok(M.fam(q))    # noqa: E731
    return dict(me=ok(g["me"].objs()), opa=ok(g["opa"].objs()), clk=ok(g["c"].obs), mtw=ok(g["m2"].obs), mth=ok(g["m3"].obs), arm=fam(g["arm"].h.root) + [g["arm"].o], arl=fam(g["arm2"].h.root) + [g["arm2"].o], cart=ok(g["cart"].obs), bike=fam(g["bike"].root),
                lens=ok(g["lens"].obs), fork=ok(g["kit"].fobs), glass=ok(g["kit"].gobs)), ("fill", "lant", "sa_glint", "ra_flow", "ra_milk", "ra_hoard", "ra_comb_s", "ra_saw_s", "ra_rake_s", "ra_zs", "ra_crowd", "ca_l", "bk_halo", "bk_cone")

CAPS = [("wrote1-0.25", "b4-0.50", 1650), ("h1-0.40", "much3-0.15", 1650)]
RIDE = []
BLACK = []
PAIRS = (("me", "clk"), ("me", "mtw"), ("me", "bike"), ("me", "fork"), ("opa", "glass"), ("me", "opa"), ("arm", "lens"))

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.4, fadein=0.01, **k):
    """Teeth for a xylophone, bars 0..7 of 1.8 s."""
    return ("tune104", at, to, vol, dict(loop=False, start=0.02 + 1.8 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.6, fadein=0.05, **k):
    """The same steps inside the wall, bars 0..3 of 3.6 s."""
    return ("low104", at, to, vol, dict(loop=False, start=0.02 + 3.6 * bar, fade=fade, fadein=fadein, **k))


DARK = lambda a, b, v=0.22, start=0.0, **k: ("night104", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MORN = lambda a, b, v=0.22, start=0.0, **k: ("morn104", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
WALL = lambda a, b, v=0.34, start=0.0, **k: ("wall104", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
FEET = lambda a, b, v=0.34, start=0.0, **k: ("feet104", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731

MIX = [
    # how much for all of them
    DARK("0", "b1-0.25", 0.22, 0.0), *[one("count104", f"0+{0.37 + i / 1.35:.3f}", 0.55, 0.50, 0.0) for i in range(4)], tune("0+0.05", "paid1-0.40", 0.16, 0, 0.2), one("flood104", "paid1-0.22", 1.95, 0.85, 0.0, fade=0.5),
    # it isn't a fairy
    DARK("b1-0.25", "morn1-0.25", 0.18, 3.0), tune("b1-0.10", "mouse1-0.40", 0.16, 0, 0.25), one("door104", "mouse1-0.12", 0.9, 0.56, 0.0), one("trot104", "mouse1+0.05", 0.85, 0.40, 0.0), tune("mouse1+0.70", "morn1-0.35", 0.15, 1, 0.3),
    one("satin_slip", "pillow1-0.15", 1.2, 0.26, 0.0),
    # and in the morning there's a coin
    MORN("morn1-0.25", "wrote1-0.25", 0.26, 1.0), one("ting104", "coin1-0.05", 1.4, 0.50, 0.0), tune("coin1+0.60", "wrote1-0.30", 0.14, 4, 0.3),
    # so I wrote it a note
    DARK("wrote1-0.25", "b4-0.65", 0.18, 5.0), one("pen103", "wrote1-0.10", 0.7, 0.30, 0.0), one("door104", "note1+0.55", 0.9, 0.54, 0.0), one("pull104", "note1+0.92", 0.85, 0.62, 0.0), one("shut104", "note1+1.62", 0.5, 0.30, 0.0),
    # rich
    MORN("b4-0.65", "bike2-0.50", 0.22, 4.0), tune("b4-0.30", "bike2-0.55", 0.17, 4, 0.3), one("spill104", "rich1-0.05", 1.45, 0.62, 0.0, fade=0.3),
    DARK("bike2-0.50", "c1-0.45", 0.18, 6.0), one("dad_snore", "whole1-0.10", 1.1, 0.10, 0.0), tune("bike2-0.35", "c1-0.60", 0.13, 6, 0.4),
    # a very, very small note
    MORN("c1-0.45", "c2-0.30", 0.16, 6.0), low("another1-0.20", "small1-0.80", 0.14, 0, 0.4), one("ting104", "another1+0.55", 1.2, 0.18, 0.0, rate=1.15), tune("m1-0.35", "c2-0.35", 0.12, 1, 0.4), low("pick1-0.10", "c2-0.20", 0.18, 3, 0.5),
    # it started to wobble
    MORN("c2-0.30", "thu1-0.30", 0.12, 2.0), one("wob104", "first1+0.02", 1.3, 0.62, 0.0), one("keys104", "all2-0.45", 2.85, 0.74, 0.0, fade=0.3), DARK("thu1-0.30", "d1-0.30", 0.16, 2.0), low("all2+0.10", "d1-0.30", 0.12, 1, 0.3),
    # all sales are final
    DARK("d1-0.30", "d2-0.30", 0.16, 4.0), one("push104", "tried-0.45", 1.75, 0.66, 0.0, fade=0.25), one("roll104", "m2-0.20", 2.1, 0.52, 0.0), one("shut104", "m2_e+0.36", 0.6, 0.62, 0.0),
    # a light in the wall
    DARK("d2-0.30", "looked1-0.35", 0.24, 7.0), low("d2-0.10", "looked1-0.40", 0.20, 0, 0.3), one("glow102", "saw1-0.10", 2.4, 0.30, 0.05), WALL("saw1+0.10", "looked1-0.35", 0.10, 2.0, lp=900, fadein=0.8), WALL("looked1-0.35", "e1-0.50", 0.34, 3.0, fade=0.25),
    # a palace
    ("palace104", "palace1-0.55", "palace1+5.60", 0.36, dict(loop=False, fade=0.8, fadein=0.02)), tune("lost1+0.60", "waiting1-0.40", 0.16, 2, 0.3), one("count104", "tower1+0.55", 0.5, 0.40, 0.0), one("count104", "tower1+0.95", 0.5, 0.34, 0.0, rate=1.1), one("count104", "tower1+1.35", 0.5, 0.40, 0.0),
    one("turn104", "waiting1-0.12", 1.2, 0.80, 0.0), low("waiting1+0.20", "e1-0.55", 0.20, 3, 0.3),
    # on Friday night they came
    DARK("e1-0.50", "e2-0.35", 0.20, 1.0), one("door104", "e1-0.46", 0.9, 0.52, 0.0), FEET("e1-0.10", "e2-0.35", 0.42, 0.5, fadein=0.5), tune("came1-0.25", "e2-0.40", 0.20, 0, 0.3), one("trot104", "came1+0.30", 1.2, 0.30, 0.0),
    # they had my note with them
    DARK("e2-0.35", "f1-0.45", 0.20, 4.0), low("had1-0.10", "saw2-0.20", 0.18, 1, 0.4), one("pull104", "had1-0.10", 0.7, 0.36, 0.0), one("count104", "much1+0.02", 0.5, 0.30, 0.0), low("e3-0.10", "never1-0.10", 0.14, 2, 0.4), one("ting104", "saw2+0.05", 1.4, 0.34, 0.0),
    tune("whose1+0.25", "f1-0.40", 0.24, 0, 0.3),
    # everything in a house that has teeth
    tune("f1-0.35", "f2-0.20", 0.17, 0, 0.3), DARK("f1-0.45", "f3-0.25", 0.12, 8.0), FEET("f1-0.45", "f2-0.25", 0.10, 1.0),
    one("comb104", "combs1-0.10", 1.35, 0.66, 0.0, fade=0.3), one("saw104", "saw3-0.18", 1.35, 0.60, 0.0, fade=0.35), one("rake104", "rake1-0.15", 1.05, 0.72, 0.0, fade=0.2), one("zip104", "zip1-0.24", 1.70, 0.74, 0.0, fade=0.3),
    # they took everything
    DARK("f3-0.25", "g1-0.35", 0.16, 2.0), ("cart104", "f3-0.25", "shook1-0.70", 0.58, dict(LOOP, start=0.3, fade=0.12)), tune("f3-0.15", "shook1-0.70", 0.18, 4, 0.2), one("shake104", "shook1+0.02", 1.3, 0.62, 0.0), tune("hand1+0.55", "g1-0.35", 0.14, 7, 0.3),
    # nothing has teeth any more
    ("kitch102", "g1-0.35", "h1-0.40", 0.10, dict(LOOP, start=1.0)), MORN("g1-0.35", "h1-0.40", 0.14, 3.0), *[one("fork104", f"nothing1+{0.341 + 0.683 * i:.3f}", 0.65, 0.50, 0.0) for i in range(3)], low("gp1_e+0.05", "h1-0.45", 0.10, 0, 0.3),
    # and I hadn't even asked
    MORN("h1-0.40", "much3-0.15", 0.16, 0.5), low("another2-0.15", "m3-0.40", 0.18, 0, 0.4), one("ting104", "another2-0.05", 1.2, 0.20, 0.0, rate=1.15), low("m3-0.30", "much3-0.20", 0.18, 3, 0.3),
    # the rest of me
    DARK("much3-0.15", "end", 0.22, 9.0), one("tape104", "much3-0.05", 1.0, 0.60, 0.0), low("much3-0.05", "end-0.55", 0.22, 1, 0.3), ("draw103", "rest3+0.10", "rest3+1.10", 0.24, dict(ONE, fade=0.15)), one("count104", "end-0.37", 0.36, 0.40, 0.0, fade=0.05),
]
SOUND = dict(drone=[("0", 0.05), ("paid1-0.3", 0.0), ("b1", 0.03), ("another1", 0.07), ("m1", 0.04), ("pick1", 0.09), ("c2", 0.03), ("all2", 0.07), ("d1", 0.03), ("saw1", 0.10), ("looked1", 0.06), ("palace1", 0.0), ("tower1", 0.05), ("waiting1", 0.12), ("e1", 0.07), ("e2", 0.09), ("saw2", 0.05), ("whose1", 0.0),
                    ("f3", 0.04), ("g1-0.35", 0.0), ("another2", 0.07), ("m3", 0.10), ("much3", 0.12)],
             booms=[("friday1", 0.20), ("m2_e+0.40", 0.18), ("palace1-0.30", 0.26), ("waiting1+0.02", 0.24), ("rest3+0.05", 0.26)], heart=[], sting=[])
EP = dict(
    slug="pickup", look="nacre", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[],
    gap=0.66,
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="I asked the tooth mouse how much it would pay for all of them. ... And it paid.", pre=0.40, post=0.60, marks={"asked1": "asked", "all1": "all", "paid1": "paid"}),
        dict(id="b1", text="In our house, it isn't a fairy. ... It's a mouse.", post=0.45, marks={"fairy1": "fairy", "mouse1": "mouse"}),
        dict(id="b2", text="You put your tooth under the pillow. ... And in the morning, there's a coin.", post=0.45, marks={"put1": "put", "pillow1": "pillow", "morn1": "morning", "coin1": "coin"}),
        dict(id="b3", text="But I wanted a bike. ... So I wrote it a note.", post=1.35, marks={"wanted": "wanted", "bike1": "bike", "wrote1": "wrote", "note1": "note"}),
        dict(id="b4", text="And in the morning, I was rich.", post=0.75, marks={"morn2": "morning", "rich1": "rich"}),
        dict(id="b5", text="I had that bike for one whole day.", post=0.55, marks={"bike2": "bike", "whole1": "whole", "day1": "day"}),
        dict(id="c1", text="Then there was another note. ... It was very, very small.", post=0.45, marks={"another1": "another", "small1": "small"}),
        dict(id="m1", voice="mouse104", text="Dear Sir. Thank you for your teeth. ... We will pick them up on Friday.", post=0.60, marks={"dear1": "Dear", "teeth1": "teeth", "pick1": "pick", "friday1": "Friday"}),
        dict(id="c2", text="On Wednesday, the first one started to wobble. ... On Thursday, they all did.", post=1.25, marks={"wed1": "Wednesday", "first1": "first", "wobble1": "wobble", "thu1": "Thursday", "all2": "all"}),
        dict(id="d1", text="I tried to give the money back.", post=0.35, marks={"tried": "tried", "back1": "back"}),
        dict(id="m2", voice="mouse104", text="All sales are final.", post=0.60, marks={"sales1": "sales", "final1": "final"}),
        dict(id="d2", text="And then I saw a light in the wall. ... So I looked.", post=0.55, marks={"saw1": "saw", "light1": "light", "looked1": "looked"}),
        dict(id="d3", text="It was a palace. ... And it was made of every tooth that anybody ever lost.", post=0.50, marks={"palace1": "palace", "every1": "every", "lost1": "lost"}),
        dict(id="d4", text="Only one tower wasn't finished. ... They were waiting for me.", post=0.85, marks={"tower1": "tower", "waiting1": "waiting", "me1": "me"}),
        dict(id="e1", text="And on Friday night, they came.", post=1.10, marks={"friday2": "Friday", "came1": "came"}),
        dict(id="e2", text="They had my note with them. ... How much for all of them?", post=0.60, marks={"had1": "had", "note2": "note", "much1": "much", "all3": "all"}),
        dict(id="e3", text="And then I saw it. ... I never wrote whose.", post=0.80, marks={"saw2": "saw", "never1": "never", "whose1": "whose"}),
        dict(id="f1", text="Do you know how many things in a house have teeth?", post=0.40, marks={"things1": "things", "teeth2": "teeth"}),
        dict(id="f2", text="The combs. ... The saw. ... The rake. ... Every single zipper.", post=0.55, marks={"combs1": "combs", "saw3": "saw", "rake1": "rake", "zip1": "zipper"}),
        dict(id="f3", text="They took everything. ... And then they shook my hand.", post=0.75, marks={"took1": "took", "shook1": "shook", "hand1": "hand"}),
        dict(id="g1", text="Nothing in our house has teeth any more.", post=0.50, marks={"nothing1": "Nothing", "more1": "more"}),
        dict(id="gp1", voice="gramp104", text="Hash anybody sheen my teesh?", post=0.95, marks={"sheen1": "sheen", "teesh1": "teesh"}),
        dict(id="h1", text="And this morning, there was another note. ... And I hadn't even asked.", post=0.50, marks={"morn3": "morning", "another2": "another", "asked2": "asked"}),
        dict(id="m3", voice="mouse104", text="Dear Sir. ... How much for the rest of you?", post=0.95, marks={"dear3": "Dear", "much3": "much", "rest3": "rest"}),
        dict(id="tip", hold=0.08),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
