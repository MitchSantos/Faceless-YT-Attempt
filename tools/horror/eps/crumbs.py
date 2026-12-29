"""Nightmare Minutes EP116, told: a trail of breadcrumbs that nobody of us has laid, and what our grandpa does with birds. No gore, nobody is hurt.
Rule for the pictures: SCARLET belongs only to the rings: mine, my sister's, Grandpa's, and the ones on the birds."""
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


SHOTS = (("0", "trail1-0.45", "bag"), ("trail1-0.45", "a2-0.20", "trail"), ("a2-0.20", "b1-0.20", "corner"),
         ("b1-0.20", "story1-1.35", "sis"), ("story1-1.35", "nobirds1-0.25", "story"), ("nobirds1-0.25", "quiet1-0.55", "wide"), ("quiet1-0.55", "b2-0.20", "quiet"), ("b2-0.20", "c1-0.20", "hop"),
         ("c1-0.20", "line1-0.50", "counts"), ("line1-0.50", "box1-0.45", "line"), ("box1-0.45", "string1-0.45", "box"), ("string1-0.45", "waits1-0.45", "string"), ("waits1-0.45", "c2-0.20", "waits"),
         ("c2-0.20", "pulls1-0.25", "walks"), ("pulls1-0.25", "weighs1-0.30", "pulls"), ("weighs1-0.30", "measures1-0.30", "weighs"), ("measures1-0.30", "ring1-0.70", "measures"),
         ("ring1-0.70", "number1-0.35", "ring"), ("number1-0.35", "lets1-0.60", "number"), ("lets1-0.60", "c3-0.20", "lets"), ("c3-0.20", "why1-1.00", "hurt"), ("why1-1.00", "d1-0.25", "why"),
         ("d1-0.25", "ended1-0.60", "known"), ("ended1-0.60", "d2-0.20", "ended"), ("d2-0.20", "card1-0.40", "wasnt"), ("card1-0.40", "d3-0.20", "card"), ("d3-0.20", "d3_e-0.30", "follow"),
         ("d3_e-0.30", "d3_e+1.05", "row"), ("d3_e+1.05", "e1-0.20", "fall"),
         ("e1-0.20", "measured1-0.30", "weighed"), ("measured1-0.30", "prof1-1.35", "measured"), ("prof1-1.35", "e2-0.20", "prof"), ("e2-0.20", "ring2-0.45", "boot"), ("ring2-0.45", "stopped1-0.45", "ringb"),
         ("stopped1-0.45", "leaned1-0.50", "stop"), ("leaned1-0.50", "e3-0.25", "lean"), ("e3-0.25", "e4-0.25", "one"), ("e4-0.25", "lookup1-0.45", "read"), ("lookup1-0.45", "lookme1-0.75", "lookup"),
         ("lookme1-0.75", "grandpa2-0.40", "me"), ("grandpa2-0.40", "back1-0.55", "gramps"), ("back1-0.55", "f1-0.20", "back"),
         ("f1-0.20", "too1-1.10", "free"), ("too1-1.10", "s1-0.12", "too"), ("s1-0.12", "f2-0.15", "four"), ("f2-0.15", "g1-0.25", "tells"),
         ("g1-0.25", "didnt1-0.40", "asked"), ("didnt1-0.40", "rolled1-0.75", "didnt"), ("rolled1-0.75", "g2-0.10", "sock"), ("g2-0.10", "end", "seven"))

SX, SY = 60.0, 0.0                                              # the clearing where they work
GX = 120.0                                                      # the garden
BEN = (GX - 3.30, 0.62)                                         # the bench there, and which way it looks
BT = 1.90
TAB = (GX + 2.35, 3.60, 0.742)                                  # the table
TIE = (7.0, 25.33, 0.98)                                        # the knot on the big stick
BEAKW = (-3.05, 20.20, 2.12)                                    # where the white one holds the string
P0 = (SX + 0.3, SY - 3.0)                                       # the stump I sit on


def seat(x, y=0.0, z=0.0):
    """A point of the bench: x along it (+ to the left of somebody who sits there), y backward."""
    return (BEN[0] + math.cos(BT) * x - math.sin(BT) * y, BEN[1] + math.sin(BT) * x + math.cos(BT) * y, z)


def rope(u):
    """The big string: from the stick (0) along the ground to the beak (1)."""
    pts = (TIE, (5.4, 24.7, 0.34), (3.5, 23.9, 0.09), (1.0, 22.6, 0.07), (-1.1, 21.4, 0.36), (-2.3, 20.7, 1.20), BEAKW)
    s = u * (len(pts) - 1)
    i = min(len(pts) - 2, int(s))
    k = s - i
    a, b, c, d = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
    return tuple(0.5 * (2 * q + (r - p) * k + (2 * p - 5 * q + 4 * r - w) * k * k + (3 * q - p - 3 * r + w) * k ** 3) for p, q, r, w in zip(a, b, c, d))


def shot(T, t):
    for a, b, n in SHOTS:
        if t < T(b) - 1e-6:
            return n, T(a), T(b)
    a, b, n = SHOTS[-1]
    return n, T(a), T(b)


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="crumbs"))
    c = lambda x, y, z: (SX + x, SY + y, z)    # noqa: E731
    g = lambda x, y, z: (GX + x, y, z)    # noqa: E731
    b = lambda x, y, z: tuple(p + q for p, q in zip(TAB, (x, y, z)))    # noqa: E731
    p0 = lambda x, y, z: (P0[0] + x, P0[1] + y, z)    # noqa: E731
    fl = []                                                     # along the string
    for i in range(19):
        q = i / 18
        u = 0.02 + 0.66 * q ** 1.25
        a, e = rope(u), rope(min(1.0, u + 0.20 + 0.10 * q))
        lift = 0.26 + 0.75 * math.sin(math.pi * q) * 0.35
        fl.append((f"%{q:.4f}", (a[0] + 0.62, a[1] - 0.50 + 0.25 * q, a[2] + lift), (e[0], e[1], e[2] + 0.02 + 0.9 * q ** 3), 27))
    A = dict(
        bag=[("%0", (0.10, -5.55, 0.86), (0.04, -3.2, 0.80), 33), ("%1", (0.08, -5.25, 0.92), (0.04, -3.2, 0.84), 36)],
        trail=[("%0", (0.10, -5.75, 1.50), (0.0, 2.2, 0.46), 25), ("%1", (0.04, -4.95, 1.42), (0.0, 3.2, 0.42), 25)],
        corner=[("%0", (-2.5, 5.0, 3.9), (1.5, 8.3, 0.1), 24), ("%1", (-1.9, 5.4, 3.5), (1.9, 8.5, 0.1), 25)],
        sis=[("%0", (2.72, 6.35, 0.90), (2.94, 8.40, 0.82), 37), ("%1", (2.76, 6.50, 0.91), (2.92, 8.40, 0.84), 40)],
        story=[("%0", (2.45, 7.10, 0.90), (2.60, 8.36, 0.88), 50), ("%1", (2.50, 7.22, 0.90), (2.60, 8.36, 0.89), 55)],
        wide=[("%0", (7.5, 9.3, 1.42), (6.2, 17.0, 1.25), 25), ("%1", (7.45, 9.55, 1.42), (6.2, 17.0, 1.25), 25)],
        quiet=[("%0", (7.42, 9.70, 1.42), (6.2, 17.0, 1.25), 25), ("%1", (7.37, 9.95, 1.42), (6.2, 17.0, 1.25), 25)],
        hop=[("%0", (7.75, 17.35, 0.34), (6.86, 14.2, 0.46), 29), ("%1", (7.70, 17.75, 0.34), (6.86, 14.8, 0.46), 31)],
        counts=[("%0", seat(0.25, -2.45, 0.98), seat(0.05, 0.0, 0.80), 30), ("%1", seat(0.12, -2.10, 1.00), seat(0.02, 0.0, 0.84), 32)],
        line=[("%0", g(0.42, -1.05, 0.21), g(0.0, -0.18, 0.045), 38), ("%1", g(0.44, -1.15, 0.22), g(0.0, -0.36, 0.045), 38)],
        box=[("%0", g(0.62, 0.62, 0.17), g(0.0, 1.86, 0.17), 38), ("%1", g(0.50, 0.55, 0.15), g(0.0, 1.88, 0.16), 41)],
        string=[("%0", g(0.36, 1.28, 0.150), g(-0.02, 1.80, 0.105), 34), ("%0.16", g(0.33, 1.27, 0.150), g(-0.06, 1.79, 0.100), 34), ("%0.42", g(-0.55, 0.62, 0.24), g(-1.10, 1.28, 0.10), 32), ("%0.72", g(-1.62, -0.22, 0.58), g(-2.62, 0.46, 0.60), 33), ("%1", g(-1.72, -0.34, 0.70), g(-2.74, 0.42, 0.78), 34)],
        waits=[("%0", seat(-0.20, -2.05, 0.92), seat(-0.12, 0.0, 0.88), 38), ("%1", seat(-0.18, -1.80, 0.94), seat(-0.12, 0.0, 0.92), 41)],
        walks=[("%0", g(0.20, 0.20, 0.10), g(0.0, 1.55, 0.115), 38), ("%1", g(0.15, 0.62, 0.10), g(0.0, 1.95, 0.115), 38)],
        pulls=[("%0", g(1.02, 1.05, 0.20), g(0.0, 1.95, 0.15), 38), ("%1", g(0.96, 1.05, 0.20), g(0.0, 1.95, 0.14), 40)],
        weighs=[("%0", b(-0.02, -1.02, 0.28), b(-0.30, 0.20, 0.36), 32), ("%1", b(-0.06, -0.90, 0.27), b(-0.30, 0.20, 0.34), 34)],
        measures=[("%0", b(0.30, -0.62, 0.16), b(0.04, -0.02, 0.115), 44), ("%1", b(0.27, -0.55, 0.15), b(0.04, -0.02, 0.105), 46)],
        ring=[("%0", b(0.20, -0.30, 0.060), b(0.035, -0.05, 0.030), 54), ("%1", b(0.18, -0.25, 0.055), b(0.035, -0.05, 0.026), 60)],
        number=[("%0", b(0.30, -0.36, 0.42), b(0.23, 0.02, 0.0), 40), ("%1", b(0.27, -0.33, 0.38), b(0.215, 0.0, 0.0), 44)],
        lets=[("%0", g(1.55, -1.70, 0.92), g(0.42, 0.20, 1.44), 34), ("%1", g(1.55, -1.70, 0.92), g(0.36, 0.20, 1.56), 33)],
        hurt=[("%0", seat(-0.50, -0.85, 0.98), seat(-0.42, 0.20, 0.88), 56), ("%1", seat(-0.48, -0.74, 0.97), seat(-0.42, 0.20, 0.885), 60)],
        why=[("%0", seat(0.52, -1.28, 0.17), seat(0.02, -0.42, 0.150), 40), ("%1", seat(0.48, -1.16, 0.165), seat(0.02, -0.42, 0.142), 43)],
        known=[("%0", (7.00, 23.2, 0.98), (6.80, 20.6, 0.90), 36), ("%1", (7.00, 23.6, 0.98), (6.80, 21.2, 0.90), 38)],
        ended=[("%0", (7.30, 28.55, 0.42), (6.98, 25.0, 0.98), 23), ("%1", (7.25, 28.45, 0.46), (6.98, 25.0, 1.02), 24)],
        wasnt=[("%0", (6.80, 24.45, 0.62), (7.0, 27.2, 1.92), 23), ("%1", (6.80, 24.25, 0.58), (7.0, 27.0, 2.05), 23)],
        card=[("%0", (4.55, 20.9, 1.10), (6.85, 26.0, 1.62), 27), ("%1", (3.35, 18.2, 1.45), (6.85, 26.0, 1.62), 26)],
        follow=fl,
        row=[("%0", (3.0, 19.6, 0.95), (-4.4, 20.25, 1.95), 25), ("%1", (2.4, 19.7, 1.00), (-4.4, 20.25, 2.00), 26)],
        fall=[("%0", (7.15, 28.45, 0.75), (6.95, 25.0, 0.85), 23), ("%1", (7.15, 28.45, 0.75), (6.95, 25.0, 0.72), 23)],
        weighed=[("%0", c(1.2, -5.6, 1.10), c(-1.30, 0.6, 1.95), 25), ("%1", c(1.0, -5.3, 1.15), c(-1.30, 0.6, 1.98), 26)],
        measured=[("%0", c(1.9, -3.1, 0.92), c(2.62, 0.4, 1.30), 26), ("%1", c(2.0, -2.8, 0.94), c(2.62, 0.4, 1.32), 27)],
        prof=[("%0", c(-1.15, -4.9, 0.90), c(-0.25, -1.4, 1.22), 27), ("%1", c(-1.00, -4.6, 0.92), c(-0.25, -1.4, 1.24), 29)],
        boot=[("%0", p0(-1.55, -2.75, 0.98), p0(0.30, -0.25, 0.86), 28), ("%1", p0(-1.40, -2.60, 0.98), p0(0.32, -0.25, 0.84), 29)],
        ringb=[("%0", p0(-0.62, -0.40, 0.92), p0(-1.55, -1.75, 1.36), 33), ("%1", p0(-0.56, -0.36, 0.90), p0(-1.20, -1.40, 1.10), 35)],
        stop=[("%0", p0(1.35, 0.9, 1.45), p0(-0.35, -2.2, 1.62), 25), ("%1", p0(1.30, 0.8, 1.45), p0(-0.35, -2.2, 1.64), 26)],
        lean=[("%0", p0(0.05, -1.02, 0.30), p0(0.02, -1.10, 2.6), 17), ("%1", p0(0.05, -1.02, 0.30), p0(0.02, -1.12, 2.6), 17)],
        one=[("%0", p0(0.38, -1.35, 0.34), p0(0.075, -0.32, 0.135), 40), ("%1", p0(0.30, -1.02, 0.27), p0(0.075, -0.31, 0.115), 48)],
        read=[("%0", p0(-0.66, -0.66, 0.20), p0(0.50, -0.31, 0.27), 30), ("%1", p0(-0.60, -0.64, 0.19), p0(0.50, -0.31, 0.26), 32)],
        lookup=[("%0", c(0.22, -2.10, 1.90), c(-0.05, -0.47, 0.40), 34), ("%1", c(0.14, -1.90, 1.72), c(-0.08, -0.47, 0.40), 37)],
        me=[("%0", p0(0.05, -0.25, 1.05), p0(0.10, -2.2, 1.94), 20), ("%1", p0(0.02, -0.30, 1.08), p0(-0.16, -2.2, 1.90), 20)],
        gramps=[("%0", g(0.55, -1.30, 1.42), g(0.35, 0.18, 1.45), 38), ("%1", g(0.53, -1.20, 1.43), g(0.35, 0.18, 1.46), 40)],
        back=[("%0", p0(0.02, -0.34, 1.10), p0(-0.18, -2.2, 1.88), 20.5), ("%1", p0(0.02, -0.46, 1.12), p0(-0.20, -2.2, 1.86), 22)],
        free=[("%0", (7.0, 25.4, 0.95), (7.0, 19.0, 0.95), 24), ("%1", (7.0, 26.0, 1.05), (7.0, 18.6, 0.95), 24)],
        too=[("%0", (0.26, -5.02, 0.22), (0.04, -4.0, 0.150), 40), ("%1", (0.22, -4.94, 0.20), (0.07, -4.0, 0.140), 45)],
        four=[("%0", g(0.62, -2.30, 1.02), g(0.42, -0.62, 0.63), 36), ("%1", g(0.60, -2.10, 1.02), g(0.42, -0.62, 0.64), 38)],
        tells=[("%0", g(0.20, -2.45, 0.50), g(0.08, -0.92, 0.46), 34), ("%1", g(0.14, -2.30, 0.48), g(0.05, -0.92, 0.45), 36)],
        asked=[("%0", seat(1.10, -2.55, 0.98), seat(0.10, -0.45, 0.80), 30), ("%1", seat(1.02, -2.35, 0.99), seat(0.08, -0.45, 0.82), 32)],
        didnt=[("%0", seat(-0.02, -1.40, 1.06), seat(-0.35, 0.0, 1.08), 40), ("%1", seat(-0.05, -1.25, 1.06), seat(-0.35, 0.0, 1.09), 44)],
        sock=[("%0", seat(-0.02, -1.22, 0.30), seat(-0.23, -0.40, 0.175), 40), ("%1", seat(-0.06, -1.06, 0.25), seat(-0.23, -0.40, 0.140), 44)],
        seven=[("%0", seat(-0.08, -1.10, 0.17), seat(-0.27, -0.30, 0.36), 27), ("%1", seat(-0.06, -1.30, 0.15), seat(-0.30, -0.20, 0.50), 24)],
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


def build(st):
    import bpy
    import birch as BI
    import nstage
    import thicket as M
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
    pal = ("white", "tit", "nut", "wren", "tit")
    st.make = dict(wd=lambda: M.Wood(m), cr=lambda: M.Crumbs(m), gd=lambda: M.Garden(m), me=lambda: M.me_(m), si=lambda: M.sis_(m), op=lambda: M.opa_(m),
                   bd=lambda: [M.Bird(m, p, f"th_b{i}") for i, p in enumerate(pal)],
                   ct=lambda: M.Carton(m, M.BW, M.BD, M.BH), cs=lambda: M.Carton(m, M.GW, M.GD, M.GH, 0.0060, "th_cs"),
                   sk=lambda: M.stick_(m, 2.13, 0.075), ss=lambda: M.stick_(m, 0.2035, 0.0068, "th_ss", 5), sr=lambda: M.String(m, "th_st"), sg=lambda: M.String(m, "th_sg", 60),
                   sa=lambda: M.Scale(m), rl=lambda: M.ruler_(m), bk=lambda: M.Book(m, "book_birds", "th_nb"), bo=lambda: M.Book(m, "book_kids", "th_no"), pc=lambda: M.pencil_(m),
                   fo=lambda: M.Shin(m, "th_fo", 1, "bz_sk", "bz_nl", 1.02, "th_gtr", "th_sockk", "th_shoe", "r7", 0.058), rg=lambda: M.band_(m, "r367", 0.0345, 0.0250, "th_rf"),
                   hl=lambda: M.oldhand(m, "th_hl", -1), hr=lambda: M.oldhand(m, "th_hr", 1), wy=lambda: M.welly(m, k=0.86), bg=lambda: M.bag_(m), su=lambda: M.stump_(m), s2=lambda: M.stump_(m, 0.17, 0.24, "th_sv", 8),
                   co=lambda: [M.MC.put("th_co", M.crumb_mesh(m, 21 + i), M.FAR, None) for i in range(3)])
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(5)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.3))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 20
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
    import gloam as GM
    import thicket as M
    from mathutils import Matrix, Vector as V3
    PI, S, C, G2 = math.pi, math.sin, math.cos, math.pi / 2
    tr, rot, B, TG = Matrix.Translation, Matrix.Rotation, M.B, M.TG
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
        st.says = BI.words("crumbs", ("s1",))
    g = st.got
    wd, cr, gd, me, si, op, bd, ct, cs, sk, ss, sr, sg, sa, rl, bk, bo, pc, fo, rg, hl, hr, wy, bg, su, s2, co = (g[k] for k in ("wd", "cr", "gd", "me", "si", "op", "bd", "ct", "cs", "sk", "ss", "sr", "sg", "sa", "rl", "bk", "bo", "pc", "fo", "rg", "hl", "hr", "wy", "bg", "su", "s2", "co"))
    WHITE, TIT, NUT, WREN, TIT2 = bd
    KB, KS = M.BIG, 0.28
    # ---- everything away
    me.hide(), si.hide(), op.pose(M.FAR, {}, None), M.show(op.low, True)
    for q in bd:
        q.set(), q.ring(True)
    for q in (ct, cs, sr, sg, sa, bk, bo, fo):
        q.set()
    for q in (sk, ss, rl, pc, rg, wy, bg, su, s2, *co):
        q.matrix_world = M.FAR
    hl.place(), hr.place()
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.3) - 1.7) / 0.085)    # noqa: E731
    mix = lambda a, b, k: a + (b - a) * k    # noqa: E731
    mix3 = lambda a, b, k: tuple(mix(p, q, k) for p, q in zip(a, b))    # noqa: E731
    pt = lambda a, dx=0.0, dy=0.0, z=0.0: V3((a[0] + dx, a[1] + dy, z))    # noqa: E731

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

    def wood(x=0.0, am=1.0, crumbs=True):
        light((0.36, 0.45, 0.45), (0.20, 0.28, 0.30), (0.26, 0.33, 0.33), 2.6, (1.0, 0.96, 0.88), (0.42, 0.30, -0.86), 0.62 + x, 2.1 * am, 0.08)
        gd.set(False), wd.set(True), cr.set(crumbs)

    def garden(late=0.0, n=None, x=0.0):
        """The garden in the morning (0) or in the evening (1); n: how many crumbs he has laid so far."""
        light(mix3((0.95, 0.80, 0.58), (0.98, 0.66, 0.40), late), mix3((0.42, 0.52, 0.60), (0.36, 0.42, 0.54), late), mix3((0.72, 0.66, 0.52), (0.72, 0.55, 0.38), late), mix(3.6, 3.0, late),
              mix3((1.0, 0.84, 0.62), (1.0, 0.70, 0.42), late), mix3((0.62, 0.42, -0.52), (0.66, 0.52, -0.34), late), 0.25 + x, mix(1.2, 1.1, late), 0.03)
        wd.set(False), cr.set(False), gd.set(True)
        for i, o in enumerate(gd.crumbs):
            M.show([o], late < 0.5 and (n is None or i <= n))

    def key(k, q, e, side=0.7, up=0.5, dist=1.4, size=0.6, col=PALE):
        """A lamp beside the camera: side in radians (+ to the camera's right)."""
        q = V3(q)
        d = V3((cam.x - q.x, cam.y - q.y, 0)).normalized()
        s_ = V3((-d.y, d.x, 0))
        F(k, q + (d * C(side) + s_ * S(side)) * dist + V3((0, 0, up)), q, size, e, col)

    # ---- hands and people
    def own(L):
        """Hands in somebody's own frame, own right first: (wrist, fingers, palm)."""
        def put(X):
            R = X.to_3x3().normalized()
            return tuple(None if q is None else q if isinstance(q, Matrix) else B.grip(X @ V3(q[0]), (R @ V3(q[1])).normalized(), (R @ V3(q[2])).normalized()) for q in L)
        return put

    mir = lambda q: tuple((-p[0], p[1], p[2]) for p in q)    # noqa: E731
    both = lambda q: (q, mir(q))    # noqa: E731
    mixh = lambda A_, B_, k: tuple(tuple(tuple(V3(p).lerp(V3(q), k)) for p, q in zip(a, b)) for a, b in zip(A_, B_))    # noqa: E731
    to = lambda a, b: math.atan2(b[0] - a[0], a[1] - b[1])    # noqa: E731  (which way to turn to look from a to b)
    HANG = both(((-0.262, -0.03, 0.800), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)))
    OUT = both(((-0.430, -0.090, 1.020), (-0.86, -0.16, 0.10), (0.05, -0.12, -0.99)))
    KNEES = both(((-0.085, -0.330, 0.765), (0.10, -0.93, -0.30), (0, 0.30, -0.95)))
    HOLDON = both(((-0.215, 0.020, 0.720), (0.10, -0.55, -0.80), (0.92, 0.10, 0.10)))
    FOLD = (((-0.105, -0.262, 1.055), (0.92, -0.22, 0.06), (0.10, 0.98, -0.10)), ((0.115, -0.300, 1.085), (-0.92, -0.18, 0.08), (-0.10, 0.98, -0.10)))
    FINGER = ((-0.168, -0.330, 1.250), (0.10, -0.10, 0.98), (0.25, -0.96, -0.06))
    SHH = ((-0.030, -0.205, 1.215), (0.14, 0.02, 0.99), (0.98, 0.10, -0.12))

    def kid(p, x, y, turn=0.0, z=0.0, hands=HANG, signs=("rest", "rest"), how="stand", face=None, lean=0.0, blinks=0.0, bare=False, two=False, leg=0.0, **kw):
        for h, q in zip(p.g.hands, signs):
            h.sign(*(q if isinstance(q, tuple) else (q,)))
        kw.setdefault("hint", (0.55, 0.35, -0.60))
        X = tr((x, y, z + (p.off if how == "sit" else 0.0))) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)
        kw["hands"] = own(hands(X) if callable(hands) else hands)(X)
        fc = dict(lids=1 - blink(blinks), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(face or {})
        getattr(p, how)(x, y, turn, z=z, face=fc, lean=lean, **kw)
        M.foot_(p, bare, True, two)
        if leg:                                                 # the leg with the ring, out in front
            p.g.legs[1].rotation_euler.x = -leg
        return X

    def grown(x, y, turn=0.0, z=0.0, hands=HANG, lean=0.0, face=None, curls=None, sit=False, **kw):
        """Grandpa. curls: one set for both hands, or one each."""
        X = tr((x, y, z)) @ rot(turn, 4, "Z")
        fc = dict(lids=0.92 * (1 - blink(1.1)), smile=0.0, jaw=0.0, nod=0.0, yaw=0.0)
        fc.update(face or {})
        c_ = curls or ((0.30, 0.34, 0.38, 0.42), 0.35)
        for h, q in zip(op.g.hands, c_ if isinstance(c_[0][0], tuple) else (c_, c_)):
            h.set(*q)
        if sit:
            kw.setdefault("drop", 0.37), kw.setdefault("feet", ((-0.12, -0.38, 0, 0), (0.12, -0.38, 0, 0)))
        kw.update(hands=own(hands)(X), lean=lean)
        op.pose(X, fc, None, **kw)
        return X

    FIST = ((1.02, 1.05, 1.08, 1.12), 0.85)
    LAPS = both(((-0.108, -0.262, 0.566), (0.12, -0.98, -0.12), (0.02, 0.14, -0.99)))
    GS, MS, SS_ = seat(-0.42), seat(0.16), seat(0.60)            # where the three of us sit

    def stringhand(X):
        """His right hand with the end of the string: the place of the string in the world."""
        return X @ V3((-0.120, -0.470, 0.700))

    def trap(a=0.50, stick=True, hand=None, tight=False, push=(0, 0)):
        """The small box, its stick and its string."""
        cs.set(tr(V3((GX, 0, 0)) + M.GBOX), a)
        h_, back = cs.front(0.50)
        fy = M.GBOX.y - M.GD / 2 + back + 0.004
        if stick:
            ss.matrix_world = tr((GX + push[0], fy + push[1], 0.0))
        if hand is not None:
            a_ = V3((GX + push[0], fy + push[1] - 0.004, 0.095))
            b_ = V3(hand)
            P = [a_] + [a_.lerp(b_, q) + V3((0, 0, (0.0 if tight else -min(a_.lerp(b_, q).z - 0.016, 1.3 * q * (1 - q) ** 0.6)))) for q in (0.08, 0.2, 0.4, 0.6, 0.8, 0.92)] + [b_]
            sg.set(P, 0.0022, (a_ + V3((0, 0.004, 0)), 0.0078))
        return fy

    def big(a=0.50, stick=True, rope_=True):
        ct.set(tr(M.BOX), a)
        if stick:
            sk.matrix_world = tr((TIE[0], TIE[1], -0.01))
        if rope_:
            sr.set([rope(i / 40) for i in range(41)], 0.018, (V3(TIE), 0.082))

    def bird(b, x, y, turn, k=KB, z=0.0, **kw):
        Mb = tr((x, y, z)) @ rot(turn, 4, "Z") @ Matrix.Scale(k, 4)
        b.set(Mb, lids=kw.pop("lids", 1 - blink(0.9 * bd.index(b))), **kw)
        return Mb

    def flutter(k, lo=0.0):
        return 0.35 + 0.95 * S(2 * PI * 10.5 * t + k) if lo == 0 else lo

    crumb = lambda i, p, s, a=0.0: setattr(co[i], "matrix_world", tr(p) @ rot(a, 4, "Y") @ Matrix.Scale(s, 4))    # noqa: E731
    hero, wide = (0, 0, 1), 1.0
    late = 1.0 if w in ("asked", "didnt", "sock", "seven") else 0.0
    # ================================================================ the wood, an hour after the last crumb
    if w == "bag":
        wood()
        q = max(0.0, min(1.0, 4 * (t - 0.2))) * (1 - ease(t, 1.7, 2.1))
        sh = 0.016 * S(24 * t) * q
        X = kid(me, -0.30, -3.20, 0.10, hands=(((-0.195, -0.262, 1.085 + sh), (0.52, -0.82, -0.16), (0.10, 0.04, -0.99)), ((0.150, -0.330, 0.860), (-0.66, -0.74, 0.05), (0.05, 0.10, 0.99))), signs=(("open", "fist", 0.45), "hang"),
                nod=mix(0.30, 0.04, ease(t, 1.75, 2.15)), face=dict(smile=-0.12, gaze=(0.0, mix(-0.6, 0.0, ease(t, 1.75, 2.0)))), blinks=0.4)
        bg.matrix_world = X @ tr((-0.095, -0.385, 1.062 + sh)) @ rot(0.10 * S(24 * t + 1) * q, 4, "Y") @ rot(0.05, 4, "X")
        a0 = T("ran1") + 0.02
        if a0 < t:                                              # the last one
            z = X @ V3((-0.095, -0.385, 0.84))
            u = min(1.0, (t - a0) / 0.40)
            crumb(0, (z.x, z.y, max(0.012, z.z * (1 - u * u))), 0.014, 3 * u)
        kid(si, 0.36, -3.30, -0.30, head=-0.30, nod=0.10 + 0.25 * ease(t, a0, a0 + 0.35), face=dict(smile=-0.05, gaze=(-0.3, -0.5)))
        key(2, (0.0, -3.2, 1.05), 26, 0.6, 0.7, 1.7, 0.8, COOL)
        hero, wide = (0.0, -3.35, 1.0), 0.8
    elif w == "trail":
        wood()
        d = 0.55 * (t - t0) * ease(t, t0 + 0.1, t0 + 0.7)
        X = kid(me, -0.50, -2.75 + d, PI - 0.06, step=d, hands=(HANG[0], HANG[1]), nod=0.06)
        bg.matrix_world = tr(X @ V3((-0.262, -0.050, 0.715))) @ rot(PI, 4, "Z") @ Matrix.Scale(0.86, 4)
        kid(si, 0.50, -2.62 + d, PI + 0.10, step=d + 0.2, hands=(((-0.225, -0.420, 1.190), (0.10, -0.98, 0.05), (0.90, 0.10, 0.10)), HANG[1]), signs=("point", "rest"), head=0.10)
        key(2, (0.0, -2.6, 0.9), 16, 0.9, 1.2, 2.2, 1.0, COOL)
        hero, wide = (0.0, -1.2, 0.6), 1.5
    elif w == "corner":
        wood()
        d = 0.62 * (t - t0)
        kid(me, -0.56, 5.55 + d, PI, step=d, nod=0.30, head=0.35 * e_)
        kid(si, -0.12, 4.85 + d, PI, step=d + 0.3, nod=0.25)
        key(2, (0.2, 6.6, 0.6), 30, 0.5, 1.0, 2.6, 1.2, COOL)
        hero, wide = (0.6, 7.6, 0.3), 1.3
    elif w in ("sis", "story"):
        wood(0.05)
        far = w == "story"
        up = mix(0.0, 0.035 * S(9 * t), float(far)) * (1 - ease(t, T("story1") + 0.5, T("story1") + 0.7))
        X = kid(si, 2.58, 8.42, 0.02, hands=((FINGER[0][0], FINGER[0][1], FINGER[0][2] + up),) and (((FINGER[0][0], FINGER[0][1], FINGER[0][2] + up), FINGER[1], FINGER[2]) if far else ((-0.150, -0.345, 1.120), (0.25, -0.62, 0.75), (0.75, 0.55, 0.20)), HANG[1]),
                signs=("point" if far else ("open", "fist", 0.62), "rest"), head=0.42 - 0.40 * float(far), nod=0.05 - 0.05 * float(far) + 0.10 * abs(S(3.1 * t)) * float(far), tilt=0.06, face=dict(smile=0.42, jaw=0.0, gaze=(0.25 * (1 - far), 0.10)))
        if not far:
            q = X @ V3((-0.108, -0.440, 1.215))
            crumb(0, tuple(q), 0.018)
        kid(me, 3.30, 8.62, -0.42, head=-0.35, nod=0.16, face=dict(smile=-0.06, gaze=(-0.4, -0.35)), blinks=1.2)
        key(2, (2.75, 8.35, 0.95), 22, -0.6, 0.6, 1.5, 0.7, PALE)
        hero, wide = (2.58, 8.30, 0.98), 0.8
    elif w in ("wide", "quiet"):
        wood(0.10)
        L = (((TIT, 3.2, 15.4, 0.3), (NUT, 10.5, 19.75, -0.9), (WREN, 2.4, 20.8, 0.2)) if w == "wide" else ((TIT, 5.55, 14.6, -0.25), (NUT, 7.62, 15.95, 0.10), (TIT2, 6.9, 20.9, 0.1), (WREN, 2.3, 18.6, 0.25)))
        for b, x, y, a in L:                                    # what one takes for stones
            bird(b, x, y, PI + a, z=-0.10, squat=1.0, nod=0.85, lean=0.10, lids=0.0)
            b.ring(False, False)
        q = 1.0 if w == "wide" else -1.0
        kid(me, 6.52, 12.15, PI - 0.05, head=q * mix(0.2, 0.75, ease(t, t0 + 0.1, t0 + 0.8)), nod=-0.10)
        kid(si, 7.28, 12.0, PI + 0.05, head=-q * mix(0.1, 0.65, ease(t, t0 + 0.2, t0 + 0.9)), nod=-0.12)
        key(2, (6.9, 12.1, 0.9), 14, 0.8, 1.0, 2.0, 1.0, COOL)
        hero, wide = (6.9, 13.4, 1.0), 1.6
    elif w == "hop":
        wood(0.05)
        y, z = 13.90, 0.0
        air = 0.0
        for a0 in (T("every1") + 0.70, T("hop1") - 0.22, T("hop1") + 1.05):
            u = max(0.0, min(1.0, (t - a0) / 0.36))
            y, z = y + 0.45 * u, max(z, 0.17 * 4 * u * (1 - u))
            air = max(air, 4 * u * (1 - u))
        kid(si, 7.10, y, PI, z=z, hands=mixh(HANG, OUT, 0.35 + 0.65 * air), signs=("open", "open"), nod=0.42, lean=0.06 + 0.06 * (1 - air), face=dict(smile=0.35, gaze=(0, -0.4)), head=0.28)
        kid(me, 6.15, 14.55, G2 + 0.5, head=mix(-0.1, 0.25, e_), nod=0.30, face=dict(gaze=(0.0, -0.4), smile=-0.05), blinks=0.8)
        key(2, (6.9, y, 0.6), 24, 0.5, 0.8, 1.9, 0.8, COOL)
        hero, wide = (7.1, y + 0.05, 0.45), 1.2
    # ================================================================ our grandpa's garden
    elif w in ("counts", "waits"):
        garden()
        sh = w == "waits"
        q = ease(t, T("grandpa1") + 0.2, T("grandpa1") + 0.7) * (1 - ease(t, T("grandpa1") + 1.7, T("grandpa1") + 2.1)) if not sh else 0.0
        X = grown(GS[0], GS[1], BT, hands=(((-0.110, -0.385, 0.690), (0.05, -0.96, -0.10), (0.75, 0.0, -0.55)), ((0.034, -0.215, 0.925), (-0.10, 0.02, 0.99), (-0.98, -0.18, -0.09)) if sh else LAPS[1]), curls=(FIST, ((0.03, 1.30, 1.36, 1.42), 0.75) if sh else ((0.30, 0.34, 0.38, 0.42), 0.35)),
                  sit=True, face=dict(smile=0.35 + 0.35 * q, yaw=0.55 * q, nod=0.06 + 0.10 * q, gaze=(0.0, -0.1)))
        trap(hand=stringhand(X))
        z = M.SEAT_ - 0.365
        kid(me, MS[0], MS[1], BT, z=z, how="sit", hands=KNEES, signs=("hang", "hang"), bare=True, two=True, head=-0.45 * (1 - 0.8 * sh) - 0.0, nod=0.05, face=dict(smile=0.15, gaze=(-0.25 * (1 - sh), 0.0)))
        kid(si, SS_[0], SS_[1], BT, z=z, how="sit", hands=(SHH, KNEES[1]) if sh else KNEES, signs=("point", "hang") if sh else ("hang", "hang"), head=-0.40 * (1 - sh), nod=0.02, face=dict(smile=0.25, lids=1.0 - blink(0.5), gaze=(0.0, 0.0)))
        key(2, seat(0.0, 0.0, 1.0), 26, -0.5, 0.5, 1.7, 0.8, PALE)
        hero, wide = seat(-0.05, -0.05, 1.0), 0.9
    elif w == "line":
        u = (t - t0 + 0.12) / 0.27
        i = 14 + int(u)
        k = u - int(u)
        y = 2.02 - 0.135 * (i + ease(k, 0.35, 1.0))
        z = 0.022 + 0.045 * max(0.0, S(PI * max(0.0, (k - 0.25) / 0.75)))
        garden(n=i if k > 0.0 else i - 1)
        at_ = V3((GX + 0.004, y, z))
        Fd, n_ = V3((0.50, -0.22, -0.84)).normalized(), V3((0.15, -0.94, 0.33)).normalized()
        GM.pinch(hr.h, at_, Fd, n_, 0.012)
        hr.place(hr.h.root.matrix_world.copy(), at_ + V3((-0.42, 0.20, 0.52)), (-0.3, 0.6, 0.4), 0.27)
        if k > 0.30:
            crumb(0, (at_.x, at_.y, at_.z - 0.002), 0.0095, 5 * i)
        key(2, (GX, y, 0.05), 3.0, 0.6, 0.5, 0.8, 0.3, PALE)
        hero, wide = (GX, y + 0.05, 0.03), 0.8
    elif w == "box":
        garden()
        k = ease(t, t0 + 0.05, T("box1") + 0.18)
        a = mix(0.10, 0.53, k) - 0.03 * ease(t, T("stick0") if "stick0" in getattr(st, "marks", {}) else T("box1") + 0.55, T("box1") + 0.75)
        fy = trap(a, stick=False)
        q = ease(t, T("box1") + 0.10, T("box1") + 0.62)
        ss.matrix_world = tr((GX, fy - 0.10 * (1 - q), 0.0)) @ rot(-1.05 * (1 - q), 4, "Y") @ tr((0, 0, -0.0))
        edge = V3((GX + 0.10, M.GBOX.y + M.GD / 2 - M.GD * C(a) + M.GH * S(a), M.GD * S(a) + M.GH * C(a)))
        gone = ease(t, T("box1") + 0.80, T("box1") + 1.25)
        Fd, n_ = V3((-0.30, -0.86, -0.40)).normalized(), V3((0.0, 0.42, -0.90)).normalized()
        hl.h.set((0.55, 0.58, 0.62, 0.68), 0.5)
        Mh = B.grip(edge + V3((0.030 + 0.5 * gone, 0.095 + 0.2 * gone, 0.050 + 0.35 * gone)), Fd, n_)
        hl.place(Mh, edge + V3((0.42, 0.36, 0.38)) + V3((0.5, 0.2, 0.35)) * gone, (0.5, 0.3, 0.6), 0.27)
        key(2, (GX, 1.85, 0.15), 5.0, 0.7, 0.6, 1.1, 0.4, PALE)
        hero, wide = (GX, 1.80, 0.12), 0.9
    elif w == "string":
        garden()
        X = grown(GS[0], GS[1], BT, hands=(((-0.110, -0.385, 0.690), (0.05, -0.96, -0.10), (0.75, 0.0, -0.55)), LAPS[1]), curls=(FIST, ((0.30, 0.34, 0.38, 0.42), 0.35)), sit=True, face=dict(smile=0.30, nod=0.10, gaze=(0.0, -0.1)))
        trap(hand=stringhand(X))
        z = M.SEAT_ - 0.365
        kid(me, MS[0], MS[1], BT, z=z, how="sit", hands=KNEES, signs=("hang", "hang"), bare=True, two=True, face=dict(smile=0.1))
        kid(si, SS_[0], SS_[1], BT, z=z, how="sit", hands=KNEES, signs=("hang", "hang"), face=dict(smile=0.2))
        k = ease(t, t0 + 0.16 * (t1 - t0), t0 + 0.75 * (t1 - t0))
        hero, wide = mix3((GX, 1.80, 0.10), stringhand(X), k), 0.8
        key(2, hero, mix(1.8, 7.0, k), 0.6, 0.5, mix(0.7, 1.2, k), 0.4, PALE)
    elif w in ("walks", "pulls"):
        garden()
        tp = T("pulls1") + 0.02
        TIT.ring(False)
        hand = V3(seat(-0.42, -0.47, 0.70))
        if w == "walks":
            u = max(0.0, (t - t0 + 0.05) / 0.205)
            i, k = int(u), u - int(u)
            y = 0.98 + M.GHOP * (i + ease(k, 0.0, 0.62))
            z = 0.034 * max(0.0, 4 * (k / 0.62) * (1 - k / 0.62)) if k < 0.62 else 0.0
            trap(hand=hand)
            bird(TIT, GX + 0.012, y, PI, KS, z=z + 0.004, nod=0.25 * (k > 0.62), yaw=0.5 * S(1.7 * i), lean=-0.10 * (z > 0), squat=0.5 * (k > 0.62) * (1 - k))
            hero, wide = (GX, y, 0.08), 0.9
        else:
            q = max(0.0, t - tp)
            a = 0.50 * (1 - min(1.0, q / 0.15) ** 2)
            if q > 0.15:
                a = 0.055 * max(0.0, S(PI * (q - 0.15) / 0.13)) if q < 0.28 else 0.0
            j = min(1.0, q / 0.30)
            fy = trap(a, stick=False, hand=hand if q == 0 else hand + V3((-0.25, 0, 0.12)) * min(1.0, q / 0.12), tight=q > 0, push=(-0.75 * j ** 0.8, -0.15 * j))
            ss.matrix_world = tr((GX - 0.75 * j ** 0.8, fy - 0.15 * j, 0.03 * S(PI * j) + 0.007 * j)) @ rot(-1.50 * min(1.0, q / 0.14), 4, "Y")
            bird(TIT, GX + 0.012, 1.985, PI - 0.9, KS, z=0.004, nod=0.45 if q == 0 else -0.30, yaw=-0.3, tilt=0.2)
            hero, wide = (GX, 1.90, 0.15), 1.0
        key(2, (GX, 1.7, 0.12), 3.5, 0.7, 0.6, 1.0, 0.4, PALE)
    elif w in ("weighs", "measures", "ring", "number"):
        garden()
        tb = V3(TAB)
        TIT.ring(w == "number")
        if w == "weighs":
            q = t - T("weighs1") + 0.25
            kg = 0.12 * (1 - math.exp(-6 * max(0, q)) * C(16 * max(0, q)))
            pan = tb + V3((-0.30, 0.06, 0.0))
            sa.set(tr(pan), kg, 0.6)
            bird(TIT, pan.x, pan.y, 0.42, KS, z=pan.z + sa.PAN + 0.008 - 0.0084, yaw=0.5 * S(3.0 * t), tilt=0.25, nod=0.05)
            bk.set(tr(tb + V3((0.34, -0.03, 0))) @ rot(-0.12, 4, "Z"))
            rl.matrix_world = tr(tb + V3((0.02, -0.16, 0.004))) @ rot(-1.25, 4, "Z") @ rot(-G2, 4, "X")
            grown(tb.x - 0.26, tb.y + 0.64, 0.02, lean=0.14, hands=both(((-0.275, -0.340, 0.835), (0.20, -0.95, -0.12), (0.05, 0.10, -0.99))), face=dict(smile=0.45, nod=0.34, gaze=(0.0, -0.35)))
            key(2, tb + V3((-0.28, 0.2, 0.45)), 14, -0.6, 0.5, 1.2, 0.6, PALE)
            hero, wide = tuple(pan + V3((0, -0.05, 0.27))), 0.8
        elif w == "measures":
            p = tb + V3((0.045, -0.02, 0.0))
            rl.matrix_world = tr(tb + V3((0.040, 0.055, 0.0)))
            bird(TIT, p.x, p.y, 0.55, KS, z=p.z + 0.001, yaw=mix(-0.3, 0.35, ease(t, t0 + 0.4, t0 + 0.6)), nod=-0.12, tilt=0.12, squat=-0.10)
            at_ = tb + V3((0.0605, 0.057, 0.205))
            Fd, n_ = V3((-0.80, 0.10, -0.42)).normalized(), V3((-0.25, 0.80, 0.55)).normalized()
            GM.pinch(hr.h, at_, Fd, n_, 0.0045)
            hr.place(hr.h.root.matrix_world.copy(), at_ + V3((0.42, 0.42, 0.22)), (0.5, 0.4, -0.5), 0.27)
            sa.set(tr(tb + V3((-0.42, 0.14, 0.0))), 0.0)
            key(2, p + V3((0, 0, 0.1)), 4.5, -0.6, 0.5, 0.9, 0.35, PALE)
            hero, wide = tuple(p + V3((0, -0.03, 0.09))), 0.8
        elif w == "ring":
            p = tb + V3((0.020, -0.045, 0.0))
            Mb = bird(TIT, p.x, p.y, 0.20, KS, z=p.z + 0.001, nod=0.75, yaw=0.30, lean=0.10, tilt=-0.1)
            leg = Mb @ V3((0.052, 0.0135, 0.046))
            a0 = T("ring1") + 0.42
            on = t >= a0
            TIT.ring(on)
            k = ease(t, t0 - 0.1, a0 - 0.05) if not on else 1 - ease(t, a0 + 0.12, a0 + 0.70)
            at_ = leg + V3((0.062, -0.028, 0.030)) * (1 - k) + V3((0.0045, -0.0015, 0.0))
            Fd, n_ = V3((-0.90, 0.34, -0.26)).normalized(), V3((0.10, 0.42, -0.90)).normalized()
            GM.pinch(hr.h, at_ + V3((0.0035, 0, 0)), Fd, n_, 0.0085)
            hr.place(hr.h.root.matrix_world.copy(), at_ + V3((0.45, -0.10, 0.26)), (0.5, -0.4, 0.4), 0.27)
            if not on:
                rg.matrix_world = tr(at_ - V3((0.0045, 0, 0))) @ rot(0.2, 4, "Z") @ Matrix.Scale(0.0948, 4)
            key(2, leg, 0.9, -0.6, 0.25, 0.45, 0.16, PALE)
            hero, wide = tuple(leg), 0.9
        else:
            Mb = tr(tb + V3((0.28, -0.03, 0))) @ rot(-0.10, 4, "Z")
            bk.set(Mb)
            q = mix(0.255, 0.348, ease(t, t0 - 0.2, t1 - 0.3))
            P_ = Mb @ V3((-0.150 + 0.300 * q, -0.105 + 0.232 * 0.210 + 0.0022 * S(26 * t), 0.0150))
            d = V3((0.52, -0.34, 0.78)).normalized()
            pc.matrix_world = tr(P_) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
            a = V3((-0.10, -0.465, -0.88)).normalized()
            b = (V3((1, 0, 0)) - a * a.x).normalized()
            A_ = Matrix((a, b, a.cross(b)))
            q_ = V3((-0.55, 0.10, 0.83))
            q_ = (q_ - d * q_.dot(d)).normalized()
            R = Matrix((d, q_, d.cross(q_))).transposed() @ A_
            Fd, n_ = R @ V3((0, 0, 1)), R @ V3((0, -1, 0))
            at_ = P_ + d * 0.032
            GM.pinch(hr.h, at_, Fd, n_, 0.008)
            hr.place(hr.h.root.matrix_world.copy(), at_ + V3((0.34, -0.36, 0.34)), (0.8, -0.45, -0.3), 0.27)
            key(2, P_, 2.6, -0.8, 0.5, 0.7, 0.3, PALE)
            hero, wide = tuple(P_), 0.9
    elif w == "lets":
        garden()
        a0 = T("lets1") + 0.06
        W0 = V3((GX + 0.56, 0.06, 1.330 + 0.025 * ease(t, a0 - 0.30, a0)))
        Fd, n_ = V3((-0.86, 0.48, 0.14)).normalized(), V3((0.12, -0.08, 0.99)).normalized()
        hr.h.set((0.10, 0.10, 0.12, 0.16), 0.10)
        hr.place(B.grip(W0, Fd, n_), W0 + V3((0.40, -0.12, -0.22)), (0.4, 0.2, -0.6), 0.27)
        p = W0 + Fd * 0.074 + n_ * 0.0215
        q = max(0.0, t - a0)
        fly = V3((-0.55 * q, 0.55 * q, 0.62 * q + 1.05 * q * q))
        bird(TIT, p.x + fly.x, p.y + fly.y, 2.4, KS, z=p.z + fly.z, wing=ease(t, a0 - 0.10, a0 + 0.03), lift=flutter(0.0) if q > 0 else 0.2 * ease(t, a0 - 0.1, a0), lean=-0.35 * ease(t, a0 - 0.15, a0 + 0.15), nod=-0.15, squat=0.6 * ease(t, a0 - 0.22, a0 - 0.05) * (q == 0), yaw=0.25)
        key(2, (GX + 0.42, 0.2, 1.42), 9, -0.7, 0.4, 1.2, 0.5, PALE)
        hero, wide = tuple(p + fly * 0.8 + V3((0, 0, 0.06))), 0.9
    elif w == "hurt":
        garden()
        p = V3(seat(-0.42, 0.182, 0.8135))
        k = ease(t, t0 + 0.25, t0 + 0.50) * (1 - ease(t, t1 - 0.55, t1 - 0.30))
        bird(TIT, p.x, p.y, BT + 0.15, KS, z=p.z, nod=1.00 * k, yaw=0.45 * k - 0.15 * (1 - k), lean=0.12 * k, tilt=-0.15 * k, leg=0.75 * ease(t, t0 + 0.45, t0 + 0.65) * (1 - ease(t, t1 - 0.70, t1 - 0.50)) * (0.8 + 0.2 * S(30 * t)))
        key(2, p + V3((0, 0, 0.08)), 4.0, -0.6, 0.3, 0.8, 0.3, PALE)
        hero, wide = tuple(p + V3((0, 0, 0.09))), 0.9
    elif w == "why":
        garden()
        kid(me, MS[0], MS[1], BT, z=M.SEAT_ - 0.365, how="sit", hands=KNEES, signs=("hang", "hang"), bare=True, two=True, nod=0.35, face=dict(smile=0.2, gaze=(-0.2, -0.4)))
        p = seat(-0.10, -0.46)
        k = ease(t, T("why1") - 0.10, T("why1") + 0.14)
        bird(TIT, p[0], p[1], BT + G2 - 0.10, KS, z=0.002, yaw=mix(0.15, -0.95, k), nod=mix(0.30, -0.05, k), tilt=mix(0.0, 0.42, ease(t, T("why1") + 0.12, T("why1") + 0.36)))
        key(2, seat(0.05, -0.45, 0.10), 3.6, 0.5, 0.4, 0.9, 0.3, PALE)
        hero, wide = seat(-0.10, -0.46, 0.09), 0.9
    # ================================================================ where the trail ends
    elif w == "known":
        wood(0.05)
        d = 0.42 * (t - t0)
        kid(me, 6.62, 20.35 + d, PI - 0.05, step=d, face=dict(smile=-0.14, gaze=(0.0, 0.05)), nod=0.06, blinks=0.6)
        kid(si, 7.30, 19.75 + d, PI + 0.05, step=d + 0.35, head=0.25, face=dict(smile=0.1))
        key(2, (6.8, 20.8, 1.0), 26, 0.6, 0.6, 1.8, 0.8, COOL)
        hero, wide = (6.62, 20.55 + d, 1.12), 0.8
    elif w == "ended":
        wood(0.25)
        big()
        d = 0.72 * (t - t0)
        q = ease(t, T("roof1") - 0.25, T("roof1") + 0.25)
        kid(me, 6.42, 24.55 + d, PI, step=d, nod=mix(0.22, -0.42, q), face=dict(gaze=(0.0, mix(-0.4, 0.5, q))))
        kid(si, 7.62, 24.40 + d, PI, step=d + 0.3, nod=mix(0.22, -0.46, q), face=dict(gaze=(0.0, mix(-0.4, 0.5, q))))
        F(2, (7.0, 28.3, 1.2), (7.0, 25.6, 0.8), 1.0, 34, COOL)
        hero, wide = (6.9, 25.6, 0.9), 1.1
    elif w == "wasnt":
        wood(0.30)
        big()
        kid(me, 6.55, 26.30, 0.10, nod=-0.40, head=0.10 * S(1.3 * t), face=dict(gaze=(0.0, 0.5), jaw=0.10), hands=((((-0.215, -0.150, 1.600), (0.05, -0.05, 0.99), (0.10, -0.98, 0.05))), HANG[1]), signs=("open", "rest"))
        kid(si, 7.48, 26.20, -0.12, nod=-0.45, face=dict(gaze=(0.0, 0.5), jaw=0.15))
        F(2, (6.9, 24.9, 0.5), (7.0, 27.2, 1.9), 1.0, 17, PALE)
        hero, wide = (7.0, 26.4, 1.3), 1.4
    elif w in ("card", "follow"):
        wood(0.05)
        big()
        kid(me, 6.55, 26.30, 0.10, nod=-0.40, face=dict(gaze=(0.0, 0.5)))
        kid(si, 7.48, 26.20, -0.12, nod=-0.45, face=dict(gaze=(0.0, 0.5)))
        F(2, (5.2, 21.2, 2.4), (7.0, 25.4, 1.8), 1.6, 110, COOL)
        if w == "card":
            hero, wide = (6.9, 25.4, 1.6), 1.8
        else:
            u = 0.02 + 0.66 * e_ ** 1.25
            hero, wide = rope(min(1.0, u + 0.05)), 1.0
            for b, y, a in ((TIT, 15.5, 0.0), (NUT, 17.85, 0.05), (WHITE, 20.2, 0.0), (WREN, 22.55, -0.04), (TIT2, 24.9, 0.0)):
                if b is WHITE:
                    b.peck(BEAKW, G2, KB, 0.10, z=wd.LOG)
                else:
                    bird(b, -4.75, y, G2 + a, z=wd.LOG)
    elif w == "row":
        wood(0.12)
        k = ease(t, T("d3_e") + 0.05, T("d3_e") + 0.32)
        pull = ease(t, T("d3_e") + 0.80, T("d3_e") + 1.0)
        for i, (b, y, a) in enumerate(((TIT, 15.5, 0.0), (NUT, 17.85, 0.05), (WHITE, 20.2, 0.0), (WREN, 22.55, -0.04), (TIT2, 24.9, 0.0))):
            if b is WHITE:
                q = V3(BEAKW) + V3((-0.42, 0.0, 0.22)) * pull
                b.peck(q, G2, KB, 0.10 - 0.14 * pull, z=wd.LOG, tilt=0.0)
            else:
                bird(b, -4.75, y, G2 + a, z=wd.LOG, yaw=0.28 * (20.2 - y) / 4.7 * 0.0 + 0.15 * S(i), tilt=0.42 * k * (1 if i % 2 else -1), nod=0.10)
        P = [rope(i / 40) for i in range(41)]
        P[-1] = tuple(V3(BEAKW) + V3((-0.42, 0.0, 0.22)) * pull)
        P = [mix3(p, mix3(TIE, P[-1], i / 40), 0.9 * pull) for i, p in enumerate(P)]
        sr.set(P, 0.018)
        F(2, (1.4, 17.6, 3.6), (-4.4, 20.2, 2.0), 2.0, 260, COOL)
        hero, wide = (-3.9, 20.2, 2.2), 1.4
    elif w == "fall":
        a0 = T("d3_e") + 1.22
        q = max(0.0, t - a0)
        a = 0.50 * (1 - min(1.0, q / 0.22) ** 2)
        wood(0.25)
        big(a, stick=False, rope_=False)
        j = min(1.0, max(0.0, t - a0 + 0.10) / 0.35)
        sk.matrix_world = tr((TIE[0] - 3.4 * j, TIE[1] - 1.5 * j, 0.10 * j)) @ rot(-1.5 * min(1.0, j / 0.5), 4, "Y")
        kid(me, 6.45, 26.55, 0.05, head=-0.1, hands=mixh(HANG, OUT, ease(t, a0, a0 + 0.12)), signs=("open", "open"))
        kid(si, 7.35, 26.45, -0.05, hands=mixh(HANG, OUT, ease(t, a0, a0 + 0.12)), signs=("open", "open"))
        hero, wide = (6.9, 26.5, 0.9), 1.3
    # ================================================================ very professional
    elif w == "weighed":
        wood(0.12, crumbs=False)
        sp = V3((SX - 1.30, SY + 0.60, 0.0))
        q = t - T("weighed1") + 0.30
        kg = 0.46 * (1 - math.exp(-3.2 * max(0, q)) * C(9 * max(0, q)))
        sa.set(tr(sp) @ Matrix.Scale(9.5, 4), kg, 0.9)
        z = (sa.PAN + 0.008 - 0.0126) * 9.5
        kid(me, sp.x + 0.30, sp.y + 0.10, 0.12, z=z, hands=OUT, signs=("open", "open"), nod=0.30, face=dict(gaze=(0.0, -0.5), jaw=0.1))
        kid(si, sp.x - 0.34, sp.y - 0.02, -0.05, z=z, hands=mixh(OUT, HANG, 0.4), signs=("open", "open"), nod=0.12, face=dict(smile=0.5))
        bird(WHITE, SX - 3.75, SY - 1.15, 1.95, nod=0.42, tilt=0.18, yaw=0.10, lean=0.10)
        bird(TIT, SX + 1.65, SY + 2.10, -0.85, nod=0.05, yaw=0.15)
        key(2, sp + V3((0, -0.2, 2.6)), 90, 0.6, 0.6, 2.8, 1.2, COOL)
        F(3, (SX - 0.6, SY - 3.6, 2.4), (SX - 2.9, SY - 0.6, 2.2), 1.2, 60, COOL)
        hero, wide = tuple(sp + V3((0, -0.4, 2.2))), 1.4
    elif w == "measured":
        wood(0.12, crumbs=False)
        p = V3((SX + 2.62, SY + 0.20, 0.0))
        rl.matrix_world = tr(p + V3((0, 0.205, 0))) @ Matrix.Scale(4.7, 4)
        dn = 0.030 * (1 - ease(t, T("measured1") - 0.05, T("measured1") + 0.15))
        kid(me, p.x, p.y, 0.0, hands=HANG, nod=0.0, face=dict(gaze=(0.0, 0.75), smile=-0.10, lids=1.05))
        NUT.peck(p + V3((0.0, 0.02, 1.415 + 8 * dn)), 0.0, KB, 0.42)
        kid(si, p.x - 0.78, p.y - 0.30, 0.75, head=0.2, nod=-0.10, face=dict(smile=0.5))
        key(2, p + V3((0, 0, 1.3)), 42, 0.6, 0.6, 2.0, 0.9, COOL)
        hero, wide = tuple(p + V3((0, -0.12, 1.15))), 1.2
    elif w == "prof":
        wood(0.12, crumbs=False)
        q = ease(t, T("prof1") - 0.10, T("prof1") + 0.12) * (1 - ease(t, T("prof1") + 0.35, T("prof1") + 0.60)) + 0.8 * ease(t, T("prof1") + 0.65, T("prof1") + 0.85) * (1 - ease(t, T("prof1") + 1.0, T("prof1") + 1.25))
        kid(si, SX - 0.62, SY - 2.35, 0.02, hands=FOLD, signs=("hang", "hang"), hint=(0.80, 0.10, -0.55), nod=0.30 * q, face=dict(smile=0.35, lids=0.80 * (1 - blink(0.2)) * (1 - 0.5 * q)))
        Mb = tr((SX + 0.62, SY - 0.35, 0.30)) @ rot(0.40, 4, "X") @ Matrix.Scale(8.0, 4)
        bo.set(Mb)
        P_ = Mb @ V3((0.070 + 0.022 * S(5.3 * t), -0.030 + 0.012 * S(8.1 * t), 0.0145))
        d = V3((0.10, 0.52, 0.85)).normalized()
        pc.matrix_world = tr(P_) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(8.0, 4)
        WREN.peck(P_ + d * 1.10, 0.0, KB, 0.35)
        bird(WHITE, SX - 2.9, SY + 2.2, 0.55, nod=0.15, tilt=0.12)
        key(2, (SX - 0.62, SY - 2.4, 0.95), 20, 0.6, 0.6, 1.6, 0.7, COOL)
        F(3, (SX - 0.4, SY - 2.0, 3.2), (SX + 0.6, SY + 0.6, 1.8), 1.2, 70, COOL)
        hero, wide = (SX - 0.62, SY - 2.45, 0.90), 1.1
    elif w in ("boot", "ringb", "stop", "lean", "one", "read", "me", "back"):
        wood(0.12, crumbs=False)
        x, y = P0
        su.matrix_world = tr((x, y + 0.17, 0.0)) @ rot(0.7, 4, "Z")
        off = w != "boot" or t > T("boot1") - 0.10
        look_ = dict(boot=(0.30, -0.4), ringb=(0.25, -0.1), stop=(0.28, -0.4), one=(0.42, -0.5)).get(w, (-0.10, 0.2))
        if w not in ("me", "back", "lean"):
            kid(me, x, y, 0.0, how="sit", hands=HOLDON, signs=("hang", "hang"), nod=look_[0], bare=off, face=dict(gaze=(0.0, look_[1]), jaw=0.12 * (w == "boot"), lids=1.05 - blink(0.3)), hint=(0.70, 0.55, -0.40))
        if w in ("boot", "ringb", "stop"):
            kid(si, x - 0.86, y + 0.30, -0.10 + 0.4, head=0.35, nod=0.10, face=dict(smile=0.35, gaze=(0.2, -0.2)))
        foot = V3((x + 0.0705, y - 0.286, 0.0))
        near = dict(WHITE=(0.05, -2.95), TIT=(-2.35, -2.25), NUT=(2.45, -2.20), WREN=(1.4, 2.9))
        if w == "boot":
            a0 = T("boot1") - 0.10
            k = ease(t, a0, a0 + 0.55)
            q = foot + V3((0.0, 0.012, 0.236)) + V3((0.80, -0.55, 0.62)) * k + V3((0.0, 0.0, 0.0))
            NUT.peck(q, -2.30, KB, mix(0.95, 0.45, k))
            wy.matrix_world = (tr(foot) if t < a0 else tr(q) @ rot(-2.30, 4, "Z") @ rot(0.35 * k, 4, "X") @ rot(2.30, 4, "Z") @ tr((0.0, -0.012, -0.236))) @ Matrix.Scale(0.86 * 1.02, 4) if t >= a0 else M.FAR
            bird(WREN, x + 1.5, y + 2.9, -0.35, nod=0.25)
            bird(WHITE, x - 2.6, y + 2.6, 0.65, nod=0.15)
            hero = (x + 0.25, y - 0.35, 0.75)
        elif w == "ringb":
            k = ease(t, t0, t1 + 0.1)
            q = V3((x, y, 0)) + V3(mix3((-1.55, -1.85, 1.55), (-1.02, -1.35, 1.02), k))
            TIT.peck(q, 2.25, KB, mix(0.25, 0.55, k), yaw=0.0)
            rg.matrix_world = tr(q + V3((0.012, 0.012, -0.030))) @ rot(2.35 + PI / 2 + 0.9, 4, "Z") @ rot(G2 * 0.0, 4, "X") @ Matrix.Scale(1.25, 4)
            bird(WHITE, x + 0.2, y - 3.6, PI, nod=0.2)
            hero = tuple(q)
        elif w == "stop":
            j = 1 - ease(t, T("stopped1") - 0.08, T("stopped1") + 0.02)          # everything stops
            for b, a, h_ in ((WHITE, near["WHITE"], 0.42), (TIT, near["TIT"], 0.50), (NUT, near["NUT"], 0.46)):
                i = bd.index(b)
                bird(b, x + a[0], y + a[1], to(a, (0.07, -0.29)), nod=h_ + 0.10 * j * S(9 * t + i), yaw=0.25 * j * S(5 * t + 2 * i), lids=1.0)
            hero = (x - 0.1, y - 2.1, 1.9)
        elif w == "lean":
            cx, cy = x + 0.05, y - 1.06
            k = ease(t, t0 - 0.10, T("leaned1") + 0.75)
            for b, a in ((WHITE, 0.62), (TIT, 2.35), (NUT, -0.85), (WREN, -2.45)):
                q = V3((cx + mix(0.95, 0.30, k) * C(a), cy + mix(0.95, 0.42, k) * S(a), mix(2.35, 1.62, k)))
                b.peck(q, math.atan2(-C(a), S(a)), KB, mix(0.15, 0.62, k), tilt=0.10 * S(a), lids=1.0)
            F(2, (cx + 0.2, cy - 0.1, 0.25), (cx, cy, 2.4), 0.8, 46, COOL)
            hero = (cx, cy, 1.95)
        elif w == "one":
            hero = (x + 0.0705, y - 0.30, 0.092)
        elif w == "read":
            k = ease(t, t0, t0 + 0.8)
            WHITE.peck((x + 0.88, y - 0.37, 0.43), PI + 0.05, KB, 1.12, p=(0.079, -0.049, 0.020), squat=0.60, tilt=mix(-0.12, 0.10, k), lids=1.0 - blink(-0.2))
            F(3, (x - 0.35, y - 0.75, 0.75), (x + 0.9, y - 0.4, 0.45), 0.5, 7, COOL)
            hero = tuple(mix3((x + 0.07, y - 0.28, 0.10), (x + 0.86, y - 0.37, 0.43), ease(t, t0 + 0.15, t0 + 0.65)))
        else:
            c0 = T("lookme1") + 0.10
            k = ease(t, c0, c0 + 0.55)
            far = 0.0 if w == "me" else 1.0
            for b, a, s in ((WHITE, (0.05, -2.25), 1), (TIT, (-1.62, -2.75), 1), (NUT, (1.72, -2.85), -1)):
                q = (x + a[0], y + a[1], 1.86 if b is WHITE else 1.98)
                b.peck(q, to(a, (0.05, 0.0)), KB, 0.30, p=(0, 0, 0), nod=0.22, squat=0.55 if b is WHITE else 0.35, tilt=0.50 * k * s, yaw=mix(0.20, 0.50, k) * (1 if b is WHITE else -0.5 * s), lids=(1 - 0.14 * k) * (1 - blink(0.5 * s) * far))
            F(2, (x + 0.4, y - 0.3, 2.3), (x, y - 2.3, 1.9), 0.9, 34, PALE)
            hero = (x + 0.05, y - 1.75, 1.92)
        if w in ("boot", "one"):
            key(2, hero, dict(boot=26, one=2.2)[w], 0.6, 0.5, dict(boot=1.7, one=0.8)[w], dict(boot=0.8, one=0.3)[w], COOL)
        if w in ("ringb", "stop"):
            F(2, (x + 0.4, y + 0.2, 2.6), hero, 1.0, 46, COOL)
        wide = dict(one=0.8, read=1.3, ringb=0.9).get(w, 1.3)
    elif w == "lookup":
        wood(0.12, crumbs=False)
        Mb = tr((SX + 0.62, SY - 0.35, 0.30)) @ rot(0.40, 4, "X") @ Matrix.Scale(8.0, 4)
        bo.set(Mb)
        v = mix(0.86, 0.485, ease(t, t0 - 0.1, T("lookup1") + 0.45))
        P_ = Mb @ V3((-0.024, -0.105 + 0.210 * v, 0.0170))
        WREN.peck(P_, 0.12, KB, 0.80, lids=1.0)
        F(2, (SX + 0.4, SY - 2.2, 2.8), (SX, SY - 0.4, 0.4), 0.9, 40, PALE)
        hero, wide = tuple(Mb @ V3((-0.09, 0.0, 0.015))), 1.0
    elif w == "gramps":
        garden(x=0.05)
        k = 1.0
        X = grown(GX + 0.35, 0.22, 0.10, hands=both(((-0.066, -0.285, 1.085), (0.34, -0.90, 0.20), (0.42, 0.20, 0.88))), curls=((0.34, 0.36, 0.40, 0.46), 0.25), hint=(0.75, 0.30, -0.50), face=dict(smile=0.75, tilt=0.30, nod=0.30, lids=0.72, gaze=(0.0, -0.35)))
        p = X @ V3((0.0, -0.368, 1.118))
        TIT.ring(True)
        bird(TIT, p.x, p.y, 0.55, KS, z=p.z, nod=-0.35, yaw=0.9, tilt=-0.2)
        key(2, X @ V3((0, -0.1, 1.5)), 13, -0.6, 0.4, 1.3, 0.6, PALE)
        hero, wide = tuple(X @ V3((0, -0.12, 1.50))), 0.9
    # ================================================================ they let us go
    elif w == "free":
        wood(0.12)
        d = 0.85 * (t - t0)
        kid(me, 6.62, 20.9 - d, 0.02, step=d, bare=True, head=0.0)
        kid(si, 7.28, 21.2 - d, -0.02, step=1.4 * d, bare=True, z=0.05 * abs(S(6.5 * t)), hands=mixh(HANG, OUT, 0.5), signs=("open", "open"))
        bird(NUT, 4.45, 22.5, 0.62, yaw=0.15, tilt=0.2, nod=0.10)
        bird(TIT, 8.95, 20.9, -0.30, yaw=-0.42, tilt=-0.2, nod=0.10)
        bird(WHITE, 4.75, 19.5, 1.0, yaw=0.2, nod=0.15)
        key(2, (7.0, 20.4, 0.9), 40, 0.4, 1.2, 3.0, 1.2, COOL)
        F(3, (7.0, 25.8, 3.2), (6.9, 22.4, 1.8), 1.4, 70, COOL)
        hero, wide = (6.95, 20.9 - d, 0.9), 1.6
    elif w == "too":
        wood(0.10)
        kid(me, -0.225, -4.0, 0.0, bare=True, face=dict(smile=0.2))
        q = ease(t, T("too1") - 0.35, T("too1") - 0.10) * (1 - ease(t, T("too1") + 0.55, T("too1") + 0.75))
        kid(si, 0.175, -4.0, 0.0, bare=True, face=dict(smile=0.6), leg=0.30 * q * (0.85 + 0.15 * S(16 * t)) + 1e-6)
        key(2, (0.0, -4.0, 0.12), 3.4, -0.6, 0.5, 0.9, 0.35, PALE)
        hero, wide = (0.05, -4.05, 0.11), 1.0
    elif w == "four":
        garden()
        jaw = BI.talk(st.says, t)
        k = ease(t, T("four1") - 0.18, T("four1") + 0.10)
        kid(si, GX + 0.42, -0.62, 0.10, hands=mixh(HANG, OUT, 0.35 + 0.65 * k), signs=("open", "open"), bare=True, two=True, lean=-0.10 * k, leg=1.02 * k + 1e-6, nod=0.10, face=dict(smile=0.75, jaw=0.75 * jaw, lids=1.0 - blink(1.0)))
        key(2, (GX + 0.42, -0.75, 0.75), 12, -0.6, 0.6, 1.4, 0.6, PALE)
        hero, wide = (GX + 0.44, -0.80, 0.70), 1.2
    elif w == "tells":
        garden()
        s2.matrix_world = tr((GX - 0.24, -0.92, 0.0))
        k = ease(t, t0 + 0.15, t0 + 0.45)
        kid(si, GX + 0.44, -0.92, -G2 + 0.12, hands=mixh(HANG, OUT, 0.6), signs=("open", "open"), bare=True, two=True, leg=0.80 * k + 1e-6, lean=-0.05, nod=0.35, head=0.15, face=dict(smile=0.7, gaze=(0.0, -0.4), jaw=0.18 * abs(S(11 * t))))
        a0 = T("tells1") + 0.42
        q = ease(t, a0, a0 + 0.16)
        bird(TIT, GX - 0.22, -0.92, G2 - 0.35, KS * 1.15, z=0.242, nod=mix(0.40, -0.10, q), yaw=mix(0.0, -0.35, q), tilt=0.25 * (1 - q), leg=0.9 * q)
        key(2, (GX + 0.05, -0.95, 0.5), 9, 0.6, 0.5, 1.3, 0.5, PALE)
        hero, wide = (GX + 0.0, -0.95, 0.42), 1.1
    # ================================================================ the same evening
    else:
        garden(1.0)
        GQ = seat(-0.35)
        mp = seat(0.40, -0.92)
        z = 0.0
        if w == "asked":
            X = grown(GQ[0], GQ[1], BT, hands=LAPS, sit=True, lean=0.10, face=dict(smile=0.15 * (1 - e_), yaw=0.42, nod=0.42, gaze=(0.0, -0.3)))
            kid(me, mp[0], mp[1], to(mp, seat(-0.20, -0.1)), hands=(((-0.060, -0.390, 0.860), (0.15, -0.72, -0.66), (0.85, 0.20, 0.10)), HANG[1]), signs=("point", "rest"), bare=True, two=True, leg=0.42, nod=0.25, face=dict(gaze=(0.0, 0.15), jaw=0.16 * abs(S(9 * t)) * (1 - ease(t, T("asked1") + 0.9, T("asked1") + 1.1))), blinks=0.3)
            key(2, seat(0.0, -0.45, 0.95), 14, 0.5, 0.5, 1.7, 0.8, WARM)
            hero, wide = seat(0.0, -0.4, 0.95), 1.1
        elif w == "didnt":
            q = ease(t, T("didnt1") + 0.35, T("didnt1") + 0.85)
            X = grown(GQ[0], GQ[1], BT, hands=LAPS, sit=True, lean=mix(0.10, 0.03, q), face=dict(smile=0.0 + 0.10 * q, yaw=mix(0.42, 0.22, q), nod=mix(0.45, 0.02, q), gaze=(0.10, mix(-0.4, 0.0, q)), lids=mix(0.65, 0.95, q) * (1 - blink(0.75))))
            key(2, seat(-0.35, -0.1, 1.15), 9, 0.5, 0.35, 1.2, 0.6, WARM)
            hero, wide = seat(-0.33, -0.10, 1.18), 0.9
        else:
            a0, a1 = T("rolled1") - 0.05, T("sock1") + 0.45
            u = 1.0 if w == "seven" else 0.55 * ease(t, a0, a0 + 0.40) + 0.45 * ease(t, a1 - 0.42, a1)
            q = ease(t, T("seven1") - 0.1, T("seven1") + 0.5) if w == "seven" else 0.0
            X = grown(GQ[0], GQ[1], BT, hands=LAPS, sit=True, lean=0.05 if w == "seven" else -0.25, face=dict(smile=0.35 + 0.45 * q, yaw=0.14, nod=0.30, gaze=(0.10, -0.2)))
            M.show(op.low, False)
            Mf = tr(seat(-0.35 + 0.12, -0.38, 0.0)) @ rot(BT + 0.10, 4, "Z")
            fo.set(Mf, u, True, True, 0.075)
            crumb(0, seat(-0.02, -0.66, 0.012), 0.013, 0.4)
            if w == "sock":
                go = ease(t, a1 + 0.10, a1 + 0.55)
                zt = (0.236 - 0.158 * u) * 1.02
                R = Mf.to_3x3()
                for h, s in ((hr, -1), (hl, 1)):                # his right hand is on the left of the picture
                    at_ = Mf @ V3((s * (0.047 + 0.006 * u), 0.022, zt - 0.004)) + R @ V3((s * 0.16, 0.02, 0.20)) * go + V3((0, 0, 0.012 * S(40 * t) * 0.0))
                    Fd = (R @ V3((-s * 0.22, -0.52, -0.82))).normalized()
                    n_ = (R @ V3((-s * 0.95, 0.10, 0.20))).normalized()
                    GM.pinch(h.h, at_, Fd, n_, 0.012)
                    h.place(h.h.root.matrix_world.copy(), Mf @ V3((s * 0.26, -0.02, 0.62)), tuple(R @ V3((s * 0.7, 0.2, 0.2))), 0.27)
                key(2, Mf @ V3((0, 0, 0.14)), 4.0, 0.5, 0.35, 0.9, 0.35, WARM)
                hero, wide = tuple(Mf @ V3((0, -0.02, 0.12))), 0.9
            else:
                TIT.ring(True)
                p = V3(seat(-0.86, 0.182, 0.8135))
                bird(TIT, p.x, p.y, BT + 0.5, KS, z=p.z, tilt=0.35 * q, yaw=0.2, nod=0.15)
                key(2, Mf @ V3((0, 0, 0.14)), 2.6, 0.6, 0.35, 0.9, 0.35, WARM)
                F(3, seat(0.35, -1.25, 1.25), seat(-0.35, -0.1, 1.15), 0.6, 9, WARM)
                k = ease(t, T("seven1") + 0.45, T("seven1") + 1.05)
                hero, wide = mix3(tuple(Mf @ V3((0, -0.02, 0.10))), seat(-0.33, -0.10, 1.12), k), 0.9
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
    import thicket as M
    g = st.got
    fam = lambda o: [q for q in M.fam(o) if q.type != "EMPTY"]    # noqa: E731
    d = dict(me=list(g["me"].objs()), sis=list(g["si"].objs()), opa=list(g["op"].objs()), foot=list(g["fo"].obs), scale=fam(g["sa"].e), boot=fam(g["wy"]), bag=fam(g["bg"]), pencil=fam(g["pc"]), ruler=fam(g["rl"]),
             hand0=[g["hl"].o, g["hl"].h.ob], hand1=[g["hr"].o, g["hr"].h.ob], book0=fam(g["bk"].e), book1=fam(g["bo"].e), stick=fam(g["sk"]), stick1=fam(g["ss"]))
    for i, b in enumerate(g["bd"]):
        d[f"bird{i}"] = list(b.obs)
    return d, ("moon", "cam", "th_crumb", "th_gcr", "th_co", "th_gr", "th_fern", "th_twigs")

CAPS = [("number1-0.52", "lets1-0.22", 1700), ("lookup1-0.30", "lookme1-0.02", 1710), ("tells1-0.20", "g1-0.20", 1700)]
RIDE, STILL = [("trail1-0.45", "b1-0.20", 0.6), ("d1-0.25", "d2-0.20", 0.7)], []
BLACK = []
PAIRS = [("me", "sis"), ("me", "opa"), ("sis", "opa"), ("me", "bird0"), ("me", "bird1"), ("me", "bird2"), ("me", "bird3"), ("sis", "bird0"), ("sis", "bird1"), ("sis", "bird2"), ("sis", "bird3"), ("bird0", "bird1"), ("bird0", "bird2"), ("bird1", "bird2"), ("bird1", "bird3"), ("bird0", "bird3"), ("bird0", "bird4"), ("bird3", "bird4"),
         ("hand0", "foot"), ("hand1", "foot"), ("hand1", "ruler"), ("hand1", "bird1"), ("ruler", "bird1"), ("me", "ruler"), ("me", "bag"), ("boot", "bird2"), ("me", "scale"), ("sis", "scale"), ("scale", "bird1"), ("opa", "bird1"), ("book1", "bird3"), ("pencil", "bird3")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.3, fadein=0.01, **k):
    """Hop, hop, wait: bars 0..11 of 1.6 s."""
    return ("tune116", at, to, vol, dict(loop=False, start=0.02 + 1.6 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.5, fadein=0.05, **k):
    """The forest when nothing sings in it, bars 0..3 of 3.8 s."""
    return ("low116", at, to, vol, dict(loop=False, start=0.02 + 3.8 * bar, fade=fade, fadein=fadein, **k))


AIR = lambda n, a, b, v, start=0.0, **k: (n, a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MIX = [
    # an hour after the last crumb
    AIR("wood116", "0", "c1-0.20", 0.22), one("bag116", "0+0.20", 1.5, 0.42, 0.0), one("crumb116", "ran1+0.42", 0.45, 0.42, 0.02), low("0", "trail1-0.45", 0.14, 0), AIR("boots116", "trail1-0.45", "b1-0.20", 0.30), low("trail1-0.45", "b1-0.20", 0.24, 1),
    one("crumb116", "corner1+0.05", 0.45, 0.36, 0.02), tune("b1-0.20", "nobirds1-0.25", 0.15, 0), low("nobirds1-0.25", "b2-0.20", 0.26, 2, 0.05), tune("b2-0.20", "c1-0.20", 0.18, 4, 0.1),
    one("hop116", "every1+0.70", 0.6, 0.55), one("hop116", "hop1-0.22", 0.6, 0.55), one("hop116", "hop1+1.05", 0.6, 0.50),
    # our grandpa counts birds
    AIR("garden116", "c1-0.20", "d1-0.25", 0.26), tune("c1-0.20", "waits1-0.45", 0.20, 0, 0.1),
    one("crumb116", "line1-0.27", 0.4, 0.46, 0.02), one("crumb116", "line1+0.00", 0.4, 0.46, 0.02), one("crumb116", "line1+0.27", 0.4, 0.46, 0.02), one("crumb116", "line1+0.54", 0.4, 0.46, 0.02), one("crumb116", "line1+0.81", 0.4, 0.40, 0.02),
    one("lift116", "box1-0.36", 1.25, 0.50, 0.0), one("tie116", "string1+0.12", 0.8, 0.40),
    one("hops116", "c2-0.20", 0.85, 0.48, 0.0), one("trap116", "pulls1+0.02", 1.4, 0.75, 0.0), one("scale116", "weighs1-0.10", 1.2, 0.42), one("tap116", "measures1+0.30", 0.7, 0.30, 0.06), one("ring116", "ring1+0.42", 1.4, 0.55, 0.05),
    one("pencil116", "number1-0.20", 1.8, 0.46), one("flyoff116", "lets1+0.06", 1.9, 0.60, 0.08), tune("c2-0.20", "lets1-0.60", 0.15, 8, 0.2), tune("lets1-0.60", "why1-1.00", 0.16, 0, 0.4), low("why1-1.00", "d1-0.25", 0.15, 3),
    # where the trail ends
    AIR("wood116", "d1-0.25", "d3_e+1.22", 0.24, 4.0), AIR("boots116", "d1-0.25", "ended1+0.40", 0.30, 1.0, fade=0.3), low("d1-0.25", "d2-0.20", 0.24, 0), one("crumb116", "ended1+0.15", 0.45, 0.36, 0.02), low("d2-0.20", "d3-0.20", 0.24, 2), low("d3-0.20", "d3_e+1.05", 0.30, 1, 0.1),
    one("tie116", "d3-0.20", 0.8, 0.22, 0.20, rate=0.6), one("tilt116", "d3_e+0.10", 1.0, 0.70, 0.02), one("tie116", "d3_e+0.82", 0.7, 0.50, 0.20, rate=0.5), one("bigbox116", "d3_e+1.22", 2.3, 1.00, 0.02, fade=0.5),
    # very professional
    AIR("wood116", "e1-0.30", "f1-0.20", 0.18, 2.0, lp=2600), one("bigscale116", "weighed1-0.30", 1.5, 0.52, 0.02, fade=0.3), tune("e1-0.20", "e2-0.20", 0.18, 4, 0.2), one("tap116", "measured1+0.14", 0.7, 0.60, 0.06), one("bigpencil116", "prof1-1.30", 2.1, 0.46),
    low("e2-0.20", "stopped1-0.10", 0.20, 0, 0.05), one("boot116", "boot1-0.10", 1.1, 0.75, 0.13), one("still116", "stopped1", 1.2, 0.50, 0.08), one("feathers116", "leaned1-0.45", 1.75, 0.65), low("leaned1-0.50", "e3-0.25", 0.22, 3),
    one("ring116", "e3-0.20", 1.5, 0.50, 0.05), low("e3-0.25", "lookup1-0.45", 0.24, 1), one("feathers116", "read1-0.30", 1.2, 0.34), one("bigpage116", "lookup1-0.50", 1.45, 0.60, 0.10), low("lookup1-0.45", "lookme1-0.75", 0.20, 2),
    one("tilt116", "lookme1+0.10", 1.1, 0.55, 0.02), one("coo116", "lookme1+0.42", 1.5, 0.30, 0.03), AIR("garden116", "grandpa2-0.40", "back1-0.55", 0.20, 5.0), tune("grandpa2-0.40", "back1-0.55", 0.16, 0, 0.1), one("coo116", "back1+0.10", 1.8, 0.42, 0.03), low("back1-0.55", "f1-0.20", 0.18, 3),
    # they let us go
    AIR("wood116", "f1-0.20", "s1-0.12", 0.20, 7.0), AIR("boots116", "f1-0.20", "too1-1.10", 0.24, 2.0), tune("f1-0.20", "g1-0.25", 0.20, 8, 0.4), one("ring116", "too1-0.10", 1.3, 0.34, 0.05), AIR("garden116", "s1-0.12", "g1-0.25", 0.24, 2.0),
    # the same evening
    AIR("evening116", "g1-0.25", "end", 0.26), low("g1-0.25", "rolled1-0.75", 0.13, 0), one("sock116", "rolled1-0.05", 0.55, 0.60, 0.05, fade=0.12), one("sock116", "sock1+0.03", 0.60, 0.60, 0.05, fade=0.12), low("rolled1-0.75", "g2-0.10", 0.16, 2),
    one("seven116", "seven1+0.02", 1.9, 0.62, 0.04, fade=0.25), one("flyoff116", "end-0.36", 0.33, 0.22, 1.42, start=1.40),
]
SOUND = dict(drone=[("0", 0.05), ("trail1", 0.08), ("b1", 0.04), ("nobirds1", 0.09), ("b2", 0.05), ("c1", 0.0), ("why1", 0.03), ("d1", 0.07), ("d3", 0.10), ("e1", 0.05), ("stopped1", 0.10), ("e3", 0.09), ("lookme1", 0.05), ("f1", 0.0), ("g1", 0.03), ("seven1", 0.07)],
             booms=[("trail1+0.05", 0.18), ("corner1+0.05", 0.14), ("nobirds1+0.05", 0.18), ("card1+0.05", 0.20), ("string2+0.10", 0.22), ("d3_e+1.24", 0.36), ("stopped1", 0.18), ("one1-0.10", 0.22), ("back1+0.10", 0.16), ("seven1+0.05", 0.20)], heart=[("d3-0.20", "d3_e+1.10")], sting=[])
EP = dict(
    slug="crumbs", look="epicea", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[], still=STILL,
    gap=0.55,
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="We ran out of breadcrumbs an hour ago. ... The trail keeps going.", pre=0.30, post=0.45, marks={"ran1": "ran", "hour1": "hour", "trail1": "trail", "going1": "going"}),
        dict(id="a2", text="And now, it's going around corners.", post=0.55, marks={"corner1": "corners"}),
        dict(id="b1", text="My sister says the birds eat them. That's how it goes in the story. ... But there are no birds. It's completely quiet.", post=0.50,
             marks={"sister1": "sister", "eat1": "eat", "story1": "story", "nobirds1": "But", "quiet1": "quiet"}),
        dict(id="b2", text="And every crumb is exactly one hop away from the last one.", post=0.60, marks={"every1": "every", "hop1": "hop"}),
        dict(id="c1", text="I know about crumbs. Our grandpa counts birds. He puts down crumbs, in a line. He puts up a box, on a stick. He ties a string to the stick. And then, he waits.", post=0.45,
             marks={"grandpa1": "grandpa", "line1": "line", "box1": "box", "string1": "string", "waits1": "waits"}),
        dict(id="c2", text="And when a bird walks in, he pulls. He weighs it. He measures it. He puts a little ring on its leg, with a number. And then, he lets it go.", post=0.50,
             marks={"walks1": "walks", "pulls1": "pulls", "weighs1": "weighs", "measures1": "measures", "ring1": "ring", "number1": "number", "lets1": "lets"}),
        dict(id="c3", text="It doesn't hurt. ... It just never knows why.", post=0.75, marks={"hurt1": "hurt", "why1": "why"}),
        dict(id="d1", text="So I should have known. When the trail ended, under a roof.", post=0.50, marks={"should1": "should", "ended1": "ended", "roof1": "roof"}),
        dict(id="d2", text="It wasn't a roof. ... It was cardboard.", post=0.60, marks={"wasnt1": "wasn't", "card1": "cardboard"}),
        dict(id="d3", text="And then, I saw the string.", post=2.10, marks={"saw1": "saw", "string2": "string"}),
        dict(id="e1", text="They weighed us. They measured us. My sister says they were very professional.", post=0.50, marks={"weighed1": "weighed", "measured1": "measured", "prof1": "professional"}),
        dict(id="e2", text="And then, they took off my boot, for the ring. ... And they stopped. And they all leaned in.", post=0.60, marks={"boot1": "boot", "ring2": "ring", "stopped1": "stopped", "leaned1": "leaned"}),
        dict(id="e3", text="Because I already had one.", post=0.90, marks={"already1": "already", "one1": "one"}),
        dict(id="e4", text="They read the number. They looked it up. ... And then they looked at me, the way Grandpa does, when one comes back.", post=0.85,
             marks={"read1": "read", "lookup1": "looked", "lookme1": "looked@2", "grandpa2": "Grandpa", "back1": "back"}),
        dict(id="f1", text="They let us go. And my sister has a number, too.", post=0.25, marks={"letgo1": "let", "too1": "too"}),
        dict(id="s1", voice="sis116", text="Four hundred and twelve!", post=0.35, marks={"four1": "Four"}),
        dict(id="f2", text="She tells everybody.", post=0.60, marks={"tells1": "tells"}),
        dict(id="g1", text="So I asked Grandpa about mine. He didn't say anything. ... He just rolled down his sock.", post=0.75, marks={"asked1": "asked", "didnt1": "didn't", "rolled1": "rolled", "sock1": "sock"}),
        dict(id="g2", text="He's number seven.", post=1.20, marks={"seven1": "seven"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
