"""Nightmare Minutes EP114, told: my brother touched the golden goose, and nobody who wants him back can let go. No gore, nobody is hurt.
Rule for the pictures: GOLD belongs only to the goose: her feathers, her light, her one loose feather."""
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


SHOTS = (("0", "dont1-0.22", "hook"), ("dont1-0.22", "a2-0.20", "line"), ("a2-0.20", "go1-0.70", "feather"), ("go1-0.70", "b1-0.20", "cantgo"),
         ("b1-0.20", "mom2-0.72", "mom"), ("mom2-0.72", "b2-0.20", "stuck"), ("b2-0.20", "mail1-0.20", "dad"), ("mail1-0.20", "swim1-0.20", "mail"), ("swim1-0.20", "c1-0.20", "swim"),
         ("c1-0.20", "kept1-0.55", "mile"), ("kept1-0.55", "c2-0.20", "kept"), ("c2-0.20", "soup1-0.30", "next"), ("soup1-0.30", "never1-0.25", "soup"), ("never1-0.25", "s1-0.16", "never"),
         ("s1-0.16", "d1-0.20", "come"), ("d1-0.20", "badly1-0.16", "want"), ("badly1-0.16", "saw1-0.45", "badly"), ("saw1-0.45", "d2-0.20", "saw"),
         ("d2-0.20", "mwant1-0.34", "bw"), ("mwant1-0.34", "dwant1-0.26", "mw"), ("dwant1-0.26", "d3-0.20", "dw"), ("d3-0.20", "stick1-0.62", "hold"), ("stick1-0.62", "d4-0.20", "stick"),
         ("d4-0.20", "could1-0.62", "back"), ("could1-0.62", "e1-0.30", "alone"), ("e1-0.30", "laughed1-0.86", "sunday"), ("laughed1-0.86", "e2-0.20", "girl"),
         ("e2-0.20", "pajama1-1.20", "down"), ("pajama1-1.20", "behind1-0.20", "over"), ("behind1-0.20", "e3-0.25", "goosey"), ("e3-0.25", "f1-0.20", "laugh"),
         ("f1-0.20", "dad2-0.30", "maill"), ("dad2-0.30", "mom3-0.30", "dadl"), ("mom3-0.30", "way1-0.45", "moml"), ("way1-0.45", "f2-0.20", "wave"), ("f2-0.20", "f3-0.20", "cant"), ("f3-0.20", "g1-0.20", "letgo"),
         ("g1-0.20", "empty1-0.20", "fell"), ("empty1-0.20", "h1-0.30", "empty"), ("h1-0.30", "h2-0.25", "week"), ("h2-0.25", "yard1-0.35", "ido"), ("yard1-0.35", "beaut1-0.30", "yard"),
         ("beaut1-0.30", "h3-0.20", "beaut"), ("h3-0.20", "one1-0.35", "want2"), ("one1-0.35", "end", "one"))

WALK = 0.72                                                     # metres a second
# where the goose is when a shot begins (metres of road from our house), and how fast she goes
GO = dict(hook=(11.0, 1), line=(9.0, 1), feather=(4.0, 0), cantgo=(6.2, 0.8), mom=(5.0, 0.45), stuck=(4.0, 0.45), dad=(4.2, 0.6), mail=(4.7, 1), swim=(3.4, 1), mile=(-6.6, 1), kept=(3.1, 1),
          next=(9.6, 1), soup=(8.4, 1), never=(7.6, 1), come=(6.4, 0.8), want=(4.4, 0.8), badly=(5.6, 0.8), saw=(3.6, 0.8), bw=(8.2, 0.8), mw=(6.6, 0.8), dw=(5.0, 0.8), hold=(9.4, 1), stick=(7.2, 1),
          back=(5.2, 1), alone=(3.0, 1), sunday=(-118.2, 1), girl=(-121.0, 1), down=(-121.6, 1), over=(-120.0, 1), goosey=(-120.4, 1), laugh=(-123.6, 0),
          maill=(-123.6, 0), dadl=(-123.6, 0), moml=(-123.6, 0), wave=(-123.6, 0), cant=(-123.6, 0), letgo=(-123.6, 0), fell=(-123.6, 0), empty=(-128.0, 1))
GAP = 0.66                                                      # how far apart they walk
YARD = (4.55, 9.10)                                             # where she sits now
_RY = (-142, -134, -130, -126, -122, -118, -114, -110, -106, -102, -20, -16, -12, -8, -4, 0, 4, 8, 12, 16, 20, 24, 28)
_RX = (-0.201, 0.112, 0.326, 0.584, 0.876, 1.182, 1.472, 1.712, 1.873, 1.929, -0.283, -0.344, -0.339, -0.270, -0.149, 0.0, 0.149, 0.270, 0.339, 0.344, 0.283, 0.168, 0.058)
_RZ = (-0.513, -0.375, -0.312, -0.253, -0.201, -0.156, -0.118, -0.090, -0.071, -0.062, -0.334, -0.287, -0.234, -0.178, -0.120, -0.061, 0.002, 0.075, 0.163, 0.269, 0.398, 0.552, 0.759)


def road(y):
    """Where the road is at y: x, height (the world module knows it exactly, this is for the cameras)."""
    import numpy as np
    return float(np.interp(y, _RY, _RX)), float(np.interp(y, _RY, _RZ))


def shot(T, t):
    for a, b, n in SHOTS:
        if t < T(b) - 1e-6:
            return n, T(a), T(b)
    a, b, n = SHOTS[-1]
    return n, T(a), T(b)


def goes(w, u):
    """How far along the road she is, u seconds into shot w."""
    s, v = GO.get(w, (0.0, 0.0))
    return s - WALK * v * u


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="onefeather"))
    dur = {n: T(b) - T(a) for a, b, n in SHOTS}

    def by(w, *keys):
        """Keys that walk along with her: (when 0..1, (x, y, z) from the goose, the same for the target, lens[, roll])."""
        out = []
        for k, p, q, ln, *r in keys:
            y = goes(w, k * dur[w])
            f = lambda c: (road(y + c[1])[0] * 0.5 + road(y)[0] * 0.5 + c[0], y + c[1], road(y)[1] + c[2])    # noqa: E731
            out.append((f"%{k}", f(p), f(q), ln, *r))
        return out

    def at(w, *keys):
        """The camera stays with the place where the shot begins."""
        y = GO[w][0]
        x, z = road(y)
        f = lambda c: (x + c[0], y + c[1], z + c[2])    # noqa: E731
        return [(f"%{k}", f(p), f(q), ln, *r) for k, p, q, ln, *r in keys]
    WX, WY = -5.37, -122.0                                      # the girl at her window
    YX, YY = YARD
    A = dict(
        hook=by("hook", (0, (-0.62, -1.55, 0.40), (0.06, 0.60, 0.66), 25), (1, (-0.86, -1.32, 0.52), (0.06, 0.72, 0.70), 27)),
        line=by("line", (0, (-1.45, -2.10, 1.55), (0.16, 3.0, 0.88), 25), (1, (-1.95, -2.70, 2.35), (0.20, 4.2, 0.72), 24)),
        feather=at("feather", (0, (-0.72, 0.50, 0.92), (0.05, 0.62, 0.72), 40), (1, (-0.60, 0.50, 0.86), (0.07, 0.56, 0.70), 48)),
        cantgo=by("cantgo", (0, (-2.25, 0.15, 0.92), (0.08, 0.66, 0.74), 30), (1, (-2.05, 0.35, 0.98), (0.08, 0.78, 0.78), 33)),
        mom=by("mom", (0, (-2.75, 0.80, 1.15), (0.10, 1.22, 0.88), 28), (1, (-2.45, 1.00, 1.18), (0.08, 1.40, 0.92), 30)),
        stuck=by("stuck", (0, (-1.42, 0.62, 1.46), (0.03, 1.16, 1.16), 33), (1, (-1.26, 0.70, 1.48), (0.02, 1.18, 1.19), 37)),
        dad=by("dad", (0, (-2.75, 1.23, 1.35), (0.08, 1.78, 1.02), 27), (1, (-2.45, 1.33, 1.38), (0.06, 1.80, 1.06), 30)),
        mail=at("mail", (0, (-2.35, 0.90, 1.32), (0.55, 2.10, 1.02), 27), (1, (-2.05, 0.50, 1.36), (0.35, 1.70, 1.04), 29)),
        swim=by("swim", (0, (-1.75, 1.98, 1.42), (0.18, 4.83, 1.10), 28), (1, (-1.50, 2.48, 1.48), (0.18, 5.33, 1.14), 30)),
        mile=at("mile", (0, (-1.9, -5.2, 1.7), (1.6, 40, 4.4), 25), (1, (-3.0, -9.6, 5.8), (3.6, 40, 2.4), 25)),
        kept=at("kept", (0, (-0.98, -1.35, 0.17), (0.12, -0.62, 0.21), 27), (1, (-1.02, -1.42, 0.18), (0.10, -0.72, 0.22), 27)),
        next=by("next", (0, (-1.10, -1.78, 1.12), (-0.72, 0.97, 0.94), 27), (1, (-1.02, -1.52, 1.16), (-0.74, 0.97, 0.96), 29)),
        soup=by("soup", (0, (0.62, -0.45, 1.32), (-0.20, 0.77, 1.02), 32), (1, (0.55, -0.35, 1.30), (-0.16, 0.77, 1.03), 35)),
        never=by("never", (0, (-0.98, -1.62, 1.18), (-0.82, 1.27, 0.96), 27), (1, (-0.96, -1.40, 1.20), (-0.84, 1.27, 0.97), 28)),
        come=by("come", (0, (-1.06, -0.42, 1.14), (-0.14, 0.73, 1.00), 33), (1, (-0.96, -0.30, 1.13), (-0.12, 0.73, 1.02), 37)),
        want=by("want", (0, (-0.62, -0.11, 1.10), (-1.32, 0.79, 1.10), 44), (1, (-0.70, -0.01, 1.10), (-1.32, 0.79, 1.11), 50)),
        badly=by("badly", (0, (-0.68, -0.05, 1.10), (-0.62, 0.72, 0.89), 60), (1, (-0.66, 0.03, 1.06), (-0.62, 0.72, 0.89), 74)),
        saw=by("saw", (0, (-0.70, 0.09, 1.12), (-1.32, 0.81, 1.12), 50), (1, (-0.78, 0.17, 1.12), (-1.32, 0.81, 1.12), 58)),
        bw=by("bw", (0, (-0.50, 0.24, 0.94), (0.09, 0.58, 0.68), 44), (1, (-0.42, 0.28, 0.90), (0.09, 0.57, 0.68), 52)),
        mw=by("mw", (0, (-0.86, 0.69, 1.46), (0.02, 1.39, 1.19), 38), (1, (-0.76, 0.75, 1.45), (0.02, 1.41, 1.21), 43)),
        dw=by("dw", (0, (-0.94, 1.13, 1.62), (0.02, 1.85, 1.40), 36), (1, (-0.82, 1.19, 1.62), (0.02, 1.87, 1.42), 41)),
        hold=by("hold", (0, (0.42, -1.28, 0.72), (0.02, 0.30, 0.76), 30), (1, (0.34, -1.10, 0.76), (0.01, 0.30, 0.80), 34)),
        stick=by("stick", (0, (-0.98, -0.42, 0.92), (0.01, 0.10, 0.70), 44), (1, (-0.86, -0.36, 0.90), (0.01, 0.06, 0.70), 52)),
        back=by("back", (0, (-0.72, -1.55, 1.10), (-0.70, 0.87, 0.94), 30), (1, (-0.74, -1.28, 1.12), (-0.70, 0.87, 0.96), 32)),
        alone=by("alone", (0, (-5.0, 0.30, 1.52), (-0.8, 2.3, 0.96), 28), (1, (-6.2, 0.10, 1.90), (-0.8, 2.6, 0.96), 27)),
        sunday=[("%0", (4.9, -129.4, 1.35), (-4.4, -121.2, 2.9), 23), ("%1", (4.1, -128.3, 1.65), (-4.7, -121.6, 3.4), 26)],
        girl=[("%0", (-2.1, WY - 0.35, 4.06), (WX, WY, 3.98), 44), ("%1", (-3.1, WY - 0.20, 4.08), (WX, WY, 4.00), 56)],
        down=[("%0", (-3.35, WY - 0.42, 3.78), (WX, WY, 3.90), 52), ("%1", (-3.45, WY - 0.40, 3.78), (WX, WY, 3.92), 57)],
        over=[("%0", (-4.62, WY - 0.05, 4.42), (0.75, WY + 13.0, 0.15), 21), ("%1", (-4.55, WY + 0.02, 4.40), (0.70, WY + 9.0, 0.10), 22)],
        goosey=by("goosey", (0, (-2.3, -0.75, 3.0), (0.02, 0.24, 0.62), 40), (1, (-2.0, -0.75, 2.8), (0.02, 0.12, 0.66), 46)),
        laugh=[("%0", (-3.55, WY - 0.28, 4.02), (WX, WY, 3.96), 52), ("laughed2+0.05", (-3.55, WY - 0.28, 4.02), (WX, WY, 3.96), 53), ("laughed2+0.40", (-3.10, WY - 0.28, 4.02), (WX, WY, 4.02), 47), ("%1", (-2.95, WY - 0.24, 4.02), (WX, WY, 4.02), 48)],
        maill=by("maill", (0, (-1.12, 1.05, 1.52), (0.02, 2.46, 1.44), 38), (1, (-1.06, 0.92, 1.42), (0.02, 2.46, 1.36), 36)),
        dadl=by("dadl", (0, (-1.05, 0.40, 1.58), (0.0, 1.78, 1.47), 39), (1, (-1.02, 0.30, 1.54), (0.0, 1.78, 1.45), 38)),
        moml=by("moml", (0, (-1.02, -0.05, 1.44), (0.0, 1.27, 1.36), 38), (1, (-1.00, -0.14, 1.42), (0.0, 1.27, 1.35), 38)),
        wave=by("wave", (0, (-1.35, 0.40, 2.45), (0.45, 11.50, 0.95), 26), (1, (-1.75, 0.00, 3.25), (0.50, 13.50, 0.75), 25)),
        cant=by("cant", (0, (-0.86, 0.43, 1.40), (0.03, 1.17, 1.16), 40), (1, (-0.84, 0.39, 1.42), (0.03, 1.19, 1.18), 38)),
        letgo=by("letgo", (0, (-2.35, -1.55, 1.9), (0.25, 3.15, 0.72), 25), (1, (-2.65, -1.95, 2.3), (0.25, 3.45, 0.62), 25)),
        fell=by("fell", (0, (-2.45, 0.70, 0.80), (0.08, 0.96, 0.66), 27), (1, (-2.30, 1.20, 0.76), (0.08, 1.46, 0.50), 28)),
        empty=[("%0", (0.60, -123.93, 0.62), (0.88, -122.46, 0.38), 33), ("%1", (0.46, -124.08, 0.66), (0.74, -122.46, 0.42), 33)],
        week=[("%0", (1.15, -113.4, 0.86), (0.72, -119.6, -0.10), 27), ("%1", (0.95, -114.6, 0.74), (0.55, -121.8, -0.06), 27)],
        ido=[("%0", (4.90, 4.66, 1.30), (6.12, 5.00, 1.33), 40), ("%1", (5.05, 4.72, 1.31), (6.12, 5.00, 1.34), 45)],
        yard=[("%0", (5.9, 4.6, 1.55), (YX - 0.10, YY, 0.52), 27), ("%1", (5.6, 5.3, 1.40), (YX - 0.05, YY, 0.54), 31)],
        beaut=[("%0", (YX + 0.62, YY - 1.05, 0.86), (YX, YY + 0.10, 0.80), 40), ("%1", (YX + 0.50, YY - 0.86, 0.90), (YX, YY + 0.16, 0.86), 48)],
        want2=[("%0", (YX - 0.95, YY + 1.55, 0.62), (YX + 0.42, YY - 1.6, 0.72), 28), ("%1", (YX - 0.85, YY + 1.35, 0.66), (YX + 0.36, YY - 1.4, 0.76), 30)],
        one=[("%0", (YX - 0.60, YY - 0.90, 0.90), (YX - 0.04, YY - 0.60, 0.70), 40), ("%1", (YX - 0.48, YY - 0.80, 0.85), (YX - 0.05, YY - 0.555, 0.675), 50)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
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
    import gaggle as M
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
    st.make = dict(la=lambda: M.Land(m), go=lambda: M.Goose(m), me=lambda: M.me_(m), mp=lambda: M.me_(m, False), bro=lambda: M.bro_(m), mom=lambda: M.mom_(m), dad=lambda: M.dad_(m), girl=lambda: M.girl_(m), fk=lambda: M.Folk(m), sp=lambda: M.Sparrow(m),
                   fl=lambda: M.flask_(m), po=lambda: M.pole_(m), le=lambda: M.Letters(m), pr=lambda: M.prints_(m), sl=lambda: M.slipper_(m), gl=lambda: M.SA.Glint(m))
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


WARM, PALE, COOL, COLD = (1.0, 0.76, 0.50), (1.0, 0.90, 0.76), (0.80, 0.88, 1.0), (0.62, 0.76, 1.0)


def animate(st, f):
    import birch as BI
    import gaggle as M
    from mathutils import Matrix, Vector as V3
    PI, S, C, G2 = math.pi, math.sin, math.cos, math.pi / 2
    tr, rot, B, I4 = Matrix.Translation, Matrix.Rotation, M.B, Matrix.Identity(4)
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    u = t - t0 if t >= 0 else t
    cam = V3(f["cam"].translation)
    sc = st.sc
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
        calm()
    g = st.got
    la, go, me, mp, br, mo, da, gi, fk, sp, fl, po, le, pr, sl, gl = (g[k] for k in ("la", "go", "me", "mp", "bro", "mom", "dad", "girl", "fk", "sp", "fl", "po", "le", "pr", "sl", "gl"))
    if not hasattr(st, "says"):
        st.says = {k: BI.words("onefeather", [k]) for k in ("s1",)}
    lips = lambda k: BI.talk(st.says[k], t)    # noqa: E731
    # ---- everything away
    for q in (me, mp, br, gi, go):
        q.hide()
    for q in (mo, da):
        M.pose_(q, "both", M.FREE, M.FAR)
    sp.set(), le.set(), gl.set()
    fl.matrix_world = po.matrix_world = sl.matrix_world = M.FAR
    fk.fresh = False
    M.show([pr], w == "week")
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.3) - 1.7) / 0.085)    # noqa: E731
    mix = lambda a, b, k: a + (b - a) * k    # noqa: E731

    # ---- light
    def haze(c):
        if st.__dict__.get("fog") != c:
            st.fog = c
            BI.mist(c)

    def sky(lo, hi, fog, e, col, d, amb, x, big=0.06, near="home"):
        st.sky(lo, hi, 1.0)
        haze(fog)
        st.amb.default_value = amb
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, col, big
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        sc.view_settings.exposure = x
        la.set(True, near)

    day = lambda x=0.16, near="home": sky((0.47, 0.54, 0.60), (0.24, 0.34, 0.46), (0.47, 0.54, 0.60), 2.6, (1.0, 0.95, 0.90), (0.50, 0.55, -0.62), 0.85, x, near=near)    # noqa: E731
    dawn = lambda x=0.24: sky((0.46, 0.44, 0.50), (0.20, 0.25, 0.36), (0.42, 0.42, 0.49), 1.5, (1.0, 0.88, 0.86), (0.62, -0.30, -0.42), 0.75, x)    # noqa: E731
    dusk = lambda x=0.42, near="home": sky((0.200, 0.235, 0.330), (0.070, 0.095, 0.170), (0.150, 0.180, 0.260), 0.55, (0.72, 0.82, 1.0), (0.35, 0.45, -0.75), 1.35, x, near=near)    # noqa: E731
    night = lambda x=0.55: sky((0.040, 0.055, 0.100), (0.010, 0.016, 0.040), (0.030, 0.040, 0.072), 0.85, (0.60, 0.72, 1.0), (-0.45, 0.35, -0.75), 2.6, x)    # noqa: E731

    def key(k, q, e, side=0.7, up=0.5, dist=1.9, size=0.7, col=PALE):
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

    def mixm(a, b, k):
        if k <= 0 or k >= 1:
            return a if k <= 0 else b
        return tr(a.translation.lerp(b.translation, k)) @ a.to_quaternion().slerp(b.to_quaternion(), k).to_matrix().to_4x4()

    mir = lambda q: tuple((-p[0], p[1], p[2]) for p in q)    # noqa: E731
    both = lambda q: (q, mir(q))    # noqa: E731
    HANG_ = both(((-0.255, -0.03, 0.80), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)))
    face_ = lambda dx, dy: math.atan2(dx, -dy)    # noqa: E731

    def looks(s_, face):
        fc = dict(lids=1 - blink(s_), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(face or {})
        return fc

    def kid(p, x, y, turn=0.0, z=0.0, hands=None, signs=("rest", "rest"), how="stand", face=None, lean=0.0, straight=None, legs=0.0, **kw):
        for h, q in zip(p.g.hands, signs):
            h.sign(*(q if isinstance(q, tuple) else (q,)))
        kw.setdefault("hint", (0.55, 0.35, -0.60))
        k = p.k
        X = tr((x, y, z - (0.248 * k if how == "kneel" else 0.0))) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(k, 4)
        if hands:
            kw["hands"] = own(hands)(X)
        fc = looks({"br114": 1.3, "gi114": 2.1}.get(p.nm, 0.0), face)
        if how == "kneel":
            p.kneel(x, y, turn, z=z, face=fc, lean=lean, **kw)
        else:
            p.stand(x, y, turn, z=z, face=fc, lean=lean, **kw)
        if straight is not None:                                # this hand goes on where the forearm points
            i, n = straight
            at_ = p.g.hands[i].root.matrix_world.translation.copy()
            f_ = (at_ - p.g.arms[i][1].matrix_world.translation).normalized()
            kw["hands"] = [B.grip(at_, f_, (X.to_3x3().normalized() @ V3(n)).normalized()) if j == i else q for j, q in enumerate(kw["hands"])]
            p.stand(x, y, turn, z=z, face=fc, lean=lean, **kw)
        if legs:                                                # sitting on the ground, legs out in front
            for j, lg in enumerate(p.g.legs):
                lg.rotation_euler.x = -legs + 0.06 * j
        return X

    def finger(X, s_, tip, fac=0.88, dip=0.0):
        """A child's hand whose first finger ends at tip. s_ -1: own right, 1: own left."""
        sh = X @ V3((s_ * 0.146, 0.004, 1.250))
        d = (V3(tip) - sh)
        d.z -= dip
        d.normalize()
        n = V3((0, 0, -1))
        n = (n - d * n.dot(d)).normalized()
        at = V3(tip) - (d * 0.176 + d.cross(n) * (0.0285 * -s_)) * fac
        return B.grip(at, d, n)

    # ---- the goose and the ones behind her
    s = goes(w, u)
    G0, v = GO.get(w, (0.0, 0.0))                               # (she stands in our yard at the end)
    ph = 5.0 + G0 - s                                     # metres walked in this shot, for all of them
    y_ = lambda q: float(M.onroad(q)[1])    # noqa: E731

    def goose(**kw):
        a = dict(walk=ph, step=1.0 if v else 0.0, t=t, glow=1.0, power=0.6)
        a.update(kw)
        go.set(M.place(a.pop("s", s)), **a)
        return go

    D = {}

    def chain(lb=0.30, lm=0.22, ld=0.15):
        """How far behind her each of them walks: as far as an arm reaches, when they lean by lb, lm, ld."""
        zb = 1.250 * br.k
        D["bro"] = 0.526 + math.sqrt(max(0.0, 0.555 ** 2 - (zb * C(lb) - 0.638) ** 2)) + zb * S(lb)
        D["mom"] = D["bro"] - 1.272 * br.k * S(lb) + 0.420 + 1.290 * mo.k * S(lm)
        D["dad"] = D["mom"] - 1.292 * mo.k * S(lm) + 0.480 + 1.300 * da.k * S(ld)
        D["row"] = D["dad"] + GAP
        D["lm"], D["ld"] = lm, ld
    chain()

    def towed(lean=0.30, back=0.0, free=None, sign="rest", face=None, tip=None, stuck=True, side=0.0, dz=0.0, **kw):
        """My brother, one finger on the feather."""
        x, y, a = M.onroad(s + D["bro"] + back, side)
        z = M.hz1(x, y) + dz
        X = tr((x, y, z)) @ rot(a, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(br.k, 4)
        H = [HANG_[0] if free is None else free, finger(X, 1, tip if tip is not None else go.tip - go.quill * 0.012) if stuck else HANG_[1]]
        kw.setdefault("step", ph if v else 0.0)
        return kid(br, x, y, a, z, H, (sign, "point" if stuck else "open"), face=dict(dict(smile=-0.15), **(face or {})), lean=lean, **kw)

    def onto(X, w_, z, lift=0.022, near=0.03):
        """Both hands on somebody's shoulders."""
        out = []
        R = X.to_3x3().normalized()
        for s_ in (-1, 1):
            F_ = (R @ V3((-s_ * 0.10, -0.90, -0.36))).normalized()
            n = (R @ V3((-s_ * 0.06, 0.36, -0.93))).normalized()
            out.append(B.grip(X @ V3((s_ * w_, near, z)) - F_ * 0.075 + V3((0, 0, lift)), F_, n))
        return out

    def grown(p, at, hands=None, laugh=0.0, lean=None, curls=None, q=None, **face):
        """Mom or Dad: they walk with the line; laugh 0..1: standing, their heads thrown back, still holding on."""
        fc = dict(lids=0.95 * (1 - blink(0.4 if p is mo else 2.2)), smile=0.0, jaw=0.0, nod=0.06, yaw=0.0, gaze=(0.0, -0.1))
        fc.update(face)
        if laugh > 0:
            j = 0.5 + 0.5 * S(2 * PI * 3.7 * t + (0.9 if p is da else 0))
            for k, q_ in dict(lids=0.14, smile=0.85, jaw=0.66 + 0.30 * j, nod=-0.22 + 0.05 * j, yaw=-0.34).items():
                fc[k] = mix(fc[k], q_, laugh)
            at = tr((0, 0, 0.010 * j * laugh)) @ at
        mo_ = dict(lean=mix(D["lm" if p is mo else "ld"] + 0.04 * laugh, 0.02, laugh) if lean is None else lean)
        if not v:
            a_, b_ = ((-0.100, 0.02, 0, 0), (0.100, -0.04, 0, 0)), ((-0.120, 0.04, 0, 0), (0.120, -0.03, 0, 0))
            mo_.update(feet=tuple(tuple(mix(c, d, laugh) for c, d in zip(e, f_)) for e, f_ in zip(a_, b_)), drop=0.01, twist=0.0)
        M.pose_(p, "both", q, at, ph, hands=hands, curls=curls, more=mo_, **fc)
        return at @ Matrix.Scale(p.k, 4)

    SHO = dict(bro=(0.128, 1.272), mom=(0.140, 1.292))
    WOBBLE = [0.045 * S(2.4 * j) for j in range(1400)]

    def row(n, q=None, k=lambda j: 0.0, q0=None, first=0):
        """The line behind Dad."""
        R = []
        for j in range(first, n):
            kk = k(j)
            m_ = M.place(s + D["row"] + GAP * j, WOBBLE[j])
            if q is not None and kk > 0:
                m_ = tr((0, 0, 0.012 * kk * (0.5 + 0.5 * S(2 * PI * 3.7 * t + 1.7 * j)))) @ m_
            R.append((M.ROW[j], m_, q, kk, q0))
        return R

    CU = (((0.30, 0.34, 0.40, 0.46), 0.35),) * 2
    WORRY = dict(smile=-0.20, lids=1.0)
    hero, wide = (0.0, 0.0, 1.0), 2.0

    def family(n=14, bf=None, lean=0.30, mf=None, df=None, **kw):
        """The whole line, on its way."""
        chain(lean)
        X = towed(lean + 0.03 * S(2 * PI * ph / 0.96), face=bf, **kw)
        Y = grown(mo, M.place(s + D["mom"]), onto(X, *SHO["bro"]), curls=CU, **(mf or dict(smile=-0.15)))
        grown(da, M.place(s + D["dad"]), onto(Y, *SHO["mom"]), curls=CU, **(df or dict(smile=-0.10)))
        if n:
            fk.set(ph, row(n))
        return X, Y

    # ================================================================ don't touch him
    if w in ("hook", "line"):
        day()
        goose(aim=None, neck=0.10, power=0.5)
        q = ease(t, T("dont1") - 0.1, T("dont1") + 0.3)
        family(50, bf=dict(smile=-0.25, lids=1.05, gaze=(0, 0.1)), nod=mix(0.30, 0.05, ease(t, 1.7, 2.2)), head=-0.30 * ease(t, 1.7, 2.2) if w == "hook" else -0.35)
        key(0, (road(y_(s + 0.8))[0], y_(s + 0.8), 0.95), 46 if w == "hook" else 90, 0.5, 0.9, 2.4 if w == "hook" else 4.0, 1.2, PALE)
        if w == "line":
            key(1, (0.2, y_(s + 3.4), 1.3), 90, -0.5, 1.2, 4.5, 1.4, PALE)
            del q
        hero, wide = ((0.05, y_(s + (0.35 if w == "hook" else 1.6)), 0.75), 1.6 if w == "hook" else 3.4)
    elif w == "feather":
        dawn()
        e = ease(t, T("feather1") - 0.35, T("feather1") + 0.28)
        hit = T("feather1") + 0.28
        goose(neck=0.05 - 0.05 * ease(t, hit, hit + 0.2), power=0.9, fluff=0.5 * ease(t, hit, hit + 0.15))
        tip = go.tip - go.quill * 0.012 + V3((-0.03, 0.17, 0.07)) * (1 - e)
        chain(0.26)
        towed(0.26, 0.0, tip=tip, face=dict(smile=0.45, lids=1.0, gaze=(0.1, -0.5)), nod=0.42, head=0.10, step=0.0)
        if 0 < t - hit < 0.6:
            q = t - hit
            gl.set(go.tip, cam, 0.10 * S(PI * min(1, q / 0.6)), 1.2 * q)
        key(0, (0.1, y_(s + 0.8), 0.9), 26, 0.5, 0.6, 1.8, 0.8, PALE)
        hero, wide = tuple(go.tip), 0.9
    elif w == "cantgo":
        dawn(0.20)
        tug = 0.5 + 0.5 * S(2 * PI * 1.1 * u)
        goose(power=0.8, neck=0.25)
        chain(0.16)
        towed(0.16 + 0.08 * tug, 0.0, free=((-0.330, 0.050, 1.12 + 0.06 * tug), (-0.62, 0.20, 0.72), (0.10, -0.95, 0.20)), sign="open", face=dict(smile=-0.35, jaw=0.25 * tug, lids=1.10, gaze=(0, -0.3)), nod=0.06, head=-0.62 - 0.12 * tug)
        key(0, (0.1, y_(s + 0.9), 0.9), 60, 0.4, 0.9, 2.6, 1.0, PALE)
        hero, wide = (0.05, y_(s + 0.9), 0.85), 2.2
    # ================================================================ and then, and then, and then
    elif w in ("mom", "stuck"):
        dawn(0.20)
        goose(power=0.8, neck=0.20)
        if w == "mom":
            e = ease(t, t0 - 0.25, T("mom1") + 0.42)
            pull = ease(t, T("pulled1") + 0.05, T("pulled1") + 0.35) * (0.8 + 0.2 * S(9 * t))
            chain(0.14)
            X = towed(0.24 - 0.10 * pull, 0.0, free=((-0.330, 0.02, 1.10), (-0.70, 0.10, 0.62), (0.10, -0.95, 0.20)), sign="open", face=dict(smile=-0.30, lids=1.1, jaw=0.2 * pull), nod=0.05, head=-0.60)
            H = onto(X, *SHO["bro"])
            M0 = M.place(s + D["mom"] + 1.55 * (1 - e) + 0.05 * pull)
            rest = own(both(((-0.200, -0.380, 1.230), (0.10, -0.90, 0.35), (0.25, -0.10, -0.95))))(M0)
            k = ease(t, T("mom1") + 0.10, T("mom1") + 0.42)
            grown(mo, M0, [mixm(a, b, k) for a, b in zip(rest, H)], lean=mix(0.22, 0.06, pull), curls=CU, smile=-0.25, lids=1.05, jaw=0.15 * pull)
        else:
            j = ease(t, T("mom2") - 0.30, T("mom2") + 0.05) - ease(t, T("mom2") + 0.35, T("mom2") + 0.55) + 0.7 * (ease(t, T("mom2") + 0.75, T("mom2") + 0.95) - ease(t, T("mom2") + 1.15, T("mom2") + 1.35))
            chain(0.14, 0.12)
            X = towed(0.17 - 0.03 * j, 0.0, dz=0.030 * j, face=dict(smile=-0.25, lids=1.1), nod=0.05, head=-0.30)
            grown(mo, M.place(s + D["mom"]), onto(X, *SHO["bro"]), lean=0.14 - 0.08 * j, curls=CU, smile=-0.20, lids=mix(0.9, 1.12, ease(t, T("mom2") + 0.1, T("mom2") + 0.5)) * (1 - blink(0.4)), jaw=0.35 * ease(t, T("mom2") + 0.35, T("mom2") + 0.65), nod=0.26 - 0.20 * ease(t, T("mom2") + 0.55, T("mom2") + 0.85), yaw=-0.25 * ease(t, T("mom2") + 0.55, T("mom2") + 0.85))
        key(0, (0.1, y_(s + 1.5), 1.2), 60 if w == "mom" else 16, 0.45, 0.8, 2.7 if w == "mom" else 1.5, 1.0 if w == "mom" else 0.6, PALE)
        hero, wide = ((0.05, y_(s + 1.6), 1.1), 2.3) if w == "mom" else ((0.02, y_(s + 1.75), 1.25), 1.2)
    elif w == "dad":
        dawn(0.22)
        goose(power=0.8, neck=0.20)
        e = ease(t, t0 - 0.30, T("dad1") + 0.22)
        chain(0.22, 0.20, 0.08)
        X = towed(0.22, face=dict(smile=-0.25), nod=0.10)
        Y = grown(mo, M.place(s + D["mom"]), onto(X, *SHO["bro"]), curls=CU, smile=-0.2, yaw=-0.5 * ease(t, T("dad1") + 0.3, T("dad1") + 0.6))
        k = ease(t, T("dad1") - 0.06, T("dad1") + 0.22)
        pull = ease(t, T("dad1") + 0.35, T("dad1") + 0.55)
        M0 = M.place(s + D["dad"] + 1.7 * (1 - e))
        rest = own(both(((-0.200, -0.380, 1.230), (0.10, -0.90, 0.35), (0.25, -0.10, -0.95))))(M0 @ Matrix.Scale(da.k, 4))
        grown(da, M0, [mixm(a, b, k) for a, b in zip(rest, onto(Y, *SHO["mom"]))], lean=0.14 - 0.12 * pull * (0.8 + 0.2 * S(10 * t)), curls=CU, smile=-0.1, jaw=0.25 * pull, lids=1.05)
        key(0, (0.1, y_(s + 2.2), 1.3), 66, 0.45, 0.8, 2.7, 1.0, PALE)
        hero, wide = (0.05, y_(s + 2.2), 1.2), 2.3
    elif w == "mail":
        day(0.14)
        goose(power=0.5)
        e = ease(t, t0 - 0.1, T("mail1") + 0.10)
        family(0, bf=dict(smile=-0.2))
        x, y, a = M.onroad(s + D["row"], 1.15 * (1 - e))
        P0 = tr((x, y, M.hz1(x, y))) @ rot(a, 4, "Z")
        fk.set(ph, [(0, P0, None, 0.0)])
        le.set(t - T("mail1") - 0.02 if t > T("mail1") + 0.02 else None, tuple(P0 @ V3((0.17, -0.42, 1.08))), M.hz1(x, y))
        key(0, (0.2, y_(s + 2.45), 1.3), 70, 0.45, 0.9, 3.0, 1.2, PALE)
        hero, wide = (0.10, y_(s + 2.45), 1.2), 2.4
    elif w == "swim":
        day(0.14)
        goose(power=0.5)
        family(30, bf=dict(smile=-0.2))
        key(0, (0.2, y_(s + 4.5), 1.3), 70, 0.6, 0.9, 2.8, 1.2, PALE)
        hero, wide = (0.10, y_(s + 4.5), 1.35), 1.9
    elif w == "mile":
        day(0.10)
        goose(power=1.0, glow=1.6)
        family(1090)
        key(0, (0.0, y_(s + 1.5), 1.0), 60, 0.5, 1.0, 4.0, 1.6, PALE)
        hero, wide = (0.6, 14.0, 2.0), 9.0
    elif w == "kept":
        day(0.12)
        goose(power=0.8)
        family(14, bf=dict(smile=-0.2))
        F(0, (cam.x - 0.5, cam.y - 0.4, 0.75), (0.1, cam.y + 0.7, 0.15), 0.6, 9, PALE)
        hero, wide = (0.05, cam.y + 0.72, 0.15), 0.9
    # ================================================================ me
    elif w in ("next", "soup", "never"):
        sky((0.33, 0.37, 0.45), (0.14, 0.19, 0.29), (0.30, 0.34, 0.42), 1.3, (0.95, 0.92, 0.95), (0.55, 0.42, -0.55), 1.0, 0.30)
        goose(power=0.8)
        if w == "soup":
            m_ = ease(t, T("soup1") - 0.10, T("soup1") + 0.25)
            family(20, bf=dict(smile=0.05, jaw=0.62 * m_, lids=1.0, gaze=(-0.5, -0.2)), head=-0.62, nod=-0.02, lean=0.24)
            x, y, a = M.onroad(s + 0.53, -2.15)
            z = M.hz1(x, y)
            X = tr((x, y, z)) @ rot(a, 4, "Z") @ Matrix.Scale(me.k, 4)
            bpy_update()
            mo_ = br.h.head.matrix_world @ V3((0.0, -0.118, -0.052))
            hp = X @ V3((0.10, -0.30, 1.02))
            d = (mo_ - hp).normalized()
            org = mo_ - d * (po["tip"] - 0.012)
            Q = d.to_track_quat("-Y", "Z").to_matrix().to_4x4()
            po.matrix_world = tr(org) @ Q
            fist = lambda i, at: M.TG.fist(i, at, d if i == 0 else -d, V3((0.1, -0.35, -0.9)), me.k)    # noqa: E731
            kid(me, x, y, a, z, (fist(0, hp - d * 0.20), fist(1, hp + d * 0.14)), ("fist", "fist"), step=ph, head=0.80, nod=0.02, face=dict(smile=0.15, gaze=(0.4, 0.1)))
            key(0, tuple(mo_), 24, 0.3, 0.5, 1.6, 0.8, PALE)
            hero, wide = tuple(mo_), 1.5
        else:
            family(26, bf=dict(smile=-0.05), head=-0.35 if w == "next" else 0.0, nod=0.10)
            x, y, a = M.onroad(s + 0.85, -1.32 - (0.12 * ease(t, T("never1") - 0.1, T("never1") + 0.4) if w == "never" else 0.0))
            z = M.hz1(x, y)
            if w == "next":
                c = V3((0.0, -0.250, 1.02))
                L = both(((-(0.046 / me.k + 0.020), -0.250 + 0.066, 1.03), (-0.10, -0.96, 0.10), (0.94, 0.05, 0.02)))
                X = kid(me, x, y, a, z, L, ("hang", "hang"), step=ph, head=0.55 * ease(t, T("next1") - 0.1, T("next1") + 0.4), nod=0.02, face=dict(smile=0.10), hint=(0.75, 0.25, -0.50))
                fl.matrix_world = tr(X @ V3((c.x, c.y - 0.005, c.z - 0.13 / me.k))) @ rot(a, 4, "Z")
            else:
                q = ease(t, T("never1") - 0.1, T("never1") + 0.4)
                L = both(((-0.210 - 0.02 * q, -0.250, 0.90 + 0.33 * q), (-0.12, -0.20, mix(-0.4, 0.97, q)), (0.30, -0.93 * q - 0.2, -0.10)))
                kid(me, x, y, a, z, L, ("open", "open"), step=ph, head=0.35 + 0.30 * S(5.5 * (t - T("never1"))) * q, nod=0.02, face=dict(smile=-0.10, lids=1.05), hint=(0.75, 0.15, -0.60))
            key(0, (-0.7, y_(s + 0.87), 1.05), 34, 0.4, 0.8, 2.3, 1.0, PALE)
            hero, wide = (x, y, 1.05), 1.9
    # ================================================================ one time
    elif w in ("come", "want", "badly", "saw"):
        dusk(0.42)
        goose(power=1.5, glow=1.25)
        x, y, a = M.onroad(s + 0.79, -1.32)
        z = M.hz1(x, y)
        if w == "come":
            family(8, bf=dict(smile=0.12 + 0.2 * ease(t, T("time1") - 0.1, T("time1") + 0.3), jaw=lips("s1"), lids=1.02 * (1 - blink(1.3)), gaze=(-0.25, 0.05)), free=((-0.565, -0.215, 1.10 + 0.03 * ease(t, T("pull1") - 0.1, T("pull1") + 0.2)), (-0.93, -0.28, 0.20), (0.20, 0.03, 0.98)), sign="open", straight=(0, (0.10, 0.10, 0.98)), lean=0.14, head=-0.95, nod=-0.05, tilt=-0.08)
            kid(me, x, y, a, z, HANG_, step=ph, head=1.0)
            bpy_update()
            e = br.h.head.matrix_world.translation
            key(0, tuple(e), 7.5, 0.5, 0.35, 1.2, 0.5, PALE), F(1, (e.x + 0.5, e.y - 0.9, e.z - 0.35), tuple(e), 0.4, 5, WARM)
            hero, wide = tuple(e + V3((-0.05, -0.05, 0))), 0.9
        else:
            near = ease(t, T("badly1") - 0.2, T("badly1") + 0.4)
            fam = dict(smile=0.1, lids=1.0, gaze=(-0.3, -0.2))
            tr_ = 0.004 * S(31 * t) + 0.003 * S(47 * t)
            G = V3((road(y_(s + 0.71))[0] - 0.62, y_(s + 0.71), 0.90 + road(y_(s + 0.71))[1]))
            if w == "badly":
                X0 = None
                gap = mix(0.090, 0.042, near) / 2
                lean = 0.14
                chain(lean)
                xb, yb, ab = M.onroad(s + D["bro"])
                X0 = tr((xb, yb, M.hz1(xb, yb))) @ rot(ab, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(br.k, 4)
                hb = finger(X0, -1, G + V3((gap, 0, 0.004)), 0.88)
                family(8, bf=fam, free=hb, sign="point", lean=lean - 0.03 * S(2 * PI * ph / 0.96), head=-0.9, nod=0.05)
                X1 = tr((x, y, z)) @ rot(a, 4, "Z") @ Matrix.Scale(me.k, 4)
                kid(me, x, y, a, z, (HANG_[0], finger(X1, 1, G - V3((gap, 0, tr_)), 0.82)), ("rest", "point"), step=ph, head=0.9, nod=0.10, face=dict(smile=-0.1, gaze=(0.2, -0.5)))
                F(0, tuple(G + V3((0.35, -0.8, 0.55))), tuple(G), 0.4, 4.5, PALE)
                hero, wide = tuple(G), 0.8
            else:
                see = ease(t, T("saw1") - 0.05, T("saw1") + 0.35) if w == "saw" else 0.0
                family(8, bf=fam, head=-0.9)
                k = ease(t, T("saw1") - 0.40, T("saw1") + 0.10) if w == "saw" else 0.0
                fc = dict(smile=-0.28 if w == "want" else -0.12, lids=mix(0.92 * (1 - blink(0.0)), 1.14, see), jaw=0.14 * see, gaze=(mix(0.15, 0.40, k) - 0.5 * ease(t, T("saw1") + 0.55, T("saw1") + 0.95) * (w == "saw"), mix(-0.30, 0.02, k)))
                kid(me, x, y, a, z, HANG_, step=ph, head=0.55 + 0.22 * k, nod=mix(0.16, -0.02, k), face=fc)
                bpy_update()
                e = me.h.head.matrix_world.translation
                key(0, tuple(e), 6.5, -0.5, 0.35, 1.1, 0.5, PALE), F(1, (e.x + 0.9, e.y - 0.5, e.z - 0.2), tuple(e), 0.5, 7, WARM)
                hero, wide = tuple(e + V3((0.04, -0.05, 0))), 0.9
    # ================================================================ who wants what
    elif w in ("bw", "mw", "dw"):
        dusk(0.42)
        goose(power=1.5, glow=1.25)
        love = ease(t, T({"bw": "bwant1", "mw": "mwant1", "dw": "dwant1"}[w]) + 0.2, T({"bw": "bwant1", "mw": "mwant1", "dw": "dwant1"}[w]) + 0.9)
        family(8, bf=dict(smile=0.25, lids=0.95, gaze=(0.1, -0.5)), nod=0.38 if w == "bw" else 0.10, lean=0.20,
               mf=dict(nod=0.20 + 0.06 * love, smile=0.05 + 0.30 * love, lids=(0.95 - 0.25 * love) * (1 - blink(0.4)), gaze=(0.0, -0.5)), df=dict(nod=0.16 + 0.05 * love, smile=0.10 + 0.32 * love, lids=(0.95 - 0.22 * love) * (1 - blink(2.2)), gaze=(0.0, -0.4)))
        q = {"bw": go.tip, "mw": V3((0.0, y_(s + 1.34), 1.36)), "dw": V3((0.0, y_(s + 1.84), 1.50))}[w]
        key(0, tuple(q), {"bw": 3.5, "mw": 9, "dw": 9}[w], 0.4, 0.4, 1.3, 0.5, PALE), F(1, (q.x - 0.35, q.y - 1.1, q.z - 0.15), tuple(q), 0.4, {"bw": 0.0, "mw": 5, "dw": 5}[w], WARM)
        hero, wide = tuple(q), 0.8 if w == "bw" else 1.2
    elif w == "hold":
        dusk(0.42)
        q = ease(t, T("hold1") - 0.55, T("hold1") - 0.05) - ease(t, T("hold1") + 1.15, T("hold1") + 1.65)
        goose(power=1.4, glow=1.25, turn=2.45 * q, neck=0.0, fluff=0.25 * q, lids=1 - 0.8 * blink(0.9), wing=0.0)
        family(16, bf=dict(smile=-0.05, gaze=(0.0, -0.3)), nod=0.10, lean=0.24)
        key(0, (0.0, y_(s + 0.2), 0.85), 14, 0.5, 0.6, 1.6, 0.8, PALE)
        hero, wide = (0.02, y_(s + 0.05), 0.82), 1.7
    elif w == "stick":
        dusk(0.42)
        a0, a1 = T("stick1") - 0.10, T("some1") + 0.02          # it sits down, it leaves
        goose(power=1.4, glow=1.25, turn=1.7 * (ease(t, a0 + 0.1, a0 + 0.4) - ease(t, a1 + 0.1, a1 + 0.5)), neck=0.0)
        family(12, bf=dict(smile=0.0, gaze=(-0.1, -0.1)), nod=0.05, lean=0.24)
        X = M.place(s) @ tr((0.010, 0.030, 0.598 + 0.010 * abs(S(2 * PI * ph / 0.30))))
        if t < a0:
            q = max(0.0, 1 - (a0 - t) / 0.75)
            P = X @ (V3((-1.15, -0.55, 0.75)).lerp(V3((0, 0, 0)), M.sm(q)) + V3((0, 0, 0.16 * S(PI * q))))
            sp.set(tr(P) @ rot(face_(1.0, 0.5) * (1 - 0.0 * q), 4, "Z") @ rot(-0.35 * (1 - q), 4, "X"), flap=t * 62)
        elif t < a1:
            hop = abs(S(PI * min(1.0, (t - a0 - 0.55) / 0.20))) if a0 + 0.55 < t < a0 + 0.75 else 0.0
            sp.set(X @ tr((0, 0, 0.022 * hop)) @ rot(face_(1.0, 0.5) - 0.9 * ease(t, a0 + 0.55, a0 + 0.75), 4, "Z"), None, 0.7 * ease(t, a0 + 0.25, a0 + 0.32) - 1.3 * ease(t, a0 + 0.95, a0 + 1.02))
        else:
            q = t - a1
            P = X @ V3((-0.55 * q - 0.9 * q * q, -0.5 * q, 0.75 * q + 0.55 * q * q))
            sp.set(tr(P) @ rot(face_(-1.0, -0.6), 4, "Z") @ rot(-0.5, 4, "X"), flap=t * 62)
        key(0, (0.0, y_(s + 0.1), 0.8), 9, 0.4, 0.5, 1.5, 0.6, PALE)
        hero, wide = (0.0, y_(s + 0.05), 0.72), 1.2
    elif w == "back":
        dusk(0.40)
        goose(power=1.4, glow=1.25)
        k = ease(t, T("back1") - 0.1, T("back1") + 0.5)
        family(18, bf=dict(smile=0.02, lids=1.0 * (1 - blink(1.3)), gaze=(-0.2 * k, 0.0)), head=-0.75 * k, nod=0.04, lean=0.18)
        x, y, a = M.onroad(s + 0.91, -1.28)
        kid(me, x, y, a, M.hz1(x, y), HANG_, step=ph, head=0.62 * k - 0.62 * ease(t, T("more1") + 0.55, T("more1") + 1.05), nod=0.05 + 0.18 * ease(t, T("more1") + 0.55, T("more1") + 1.05), face=dict(smile=-0.20, gaze=(0.25 * k, 0.0)))
        key(0, (-0.62, y_(s + 0.87), 1.05), 22, 0.35, 0.7, 2.0, 0.9, PALE), F(1, (0.1, y_(s - 0.2), 0.8), (-0.7, y_(s + 0.87), 1.0), 0.6, 10, WARM)
        hero, wide = (-0.62, y_(s + 0.87), 1.05), 1.8
    elif w == "alone":
        dusk(0.34)
        goose(power=1.7, glow=1.5)
        family(40, bf=dict(smile=-0.1), lean=0.24)
        x, y, a = M.onroad(s + 1.6, -2.55)
        kid(me, x, y, a, M.hz1(x, y), (((-0.085, 0.175, 0.92), (0.80, 0.25, -0.50), (0.1, 0.95, 0.2)), mir(((-0.085, 0.175, 0.92), (0.80, 0.25, -0.50), (0.1, 0.95, 0.2)))), step=ph, head=0.45, nod=0.20, face=dict(smile=-0.25), hint=(0.80, 0.55, -0.35))
        key(0, (x, y, 1.0), 40, 0.6, 0.9, 3.2, 1.2, COOL)
        hero, wide = (x, y, 1.0), 3.2
    # ================================================================ Sunday
    elif w in ("sunday", "girl", "down", "over", "goosey", "laugh"):
        day(0.16, "girl")
        W = la.tall.at
        goose(power=0.7, aim=tuple(W + V3((0.4, 0, 1.3))) if w in ("goosey", "laugh") else None)
        HL = 0.0
        if w == "laugh":
            HL = ease(t, T("laughed2") - 0.02, T("laughed2") + 0.20)
        family(420 if w == "over" else 46 if w != "goosey" else 10, bf=dict(smile=-0.1, lids=1.0, gaze=(-0.3, 0.3) if w == "goosey" else (0, 0)), head=-0.4, lean=0.22)
        x, y, a = M.onroad(s + 1.2, -1.32)
        kid(me, x, y, a, M.hz1(x, y), HANG_, step=ph, head=-0.5, nod=-0.10, face=dict(smile=0.0))
        SILL = both(((-0.165, -0.300, 0.948), (0.05, -0.99, -0.06), (0.0, -0.06, -0.99)))
        BELLY = both(((-0.150, -0.215, 0.99), (0.93, -0.15, -0.05), (0.0, 0.98, 0.10)))
        j = 0.5 + 0.5 * S(2 * PI * 4.1 * t)
        if w == "laugh":
            pre = ease(t, t0 + 0.05, T("laughed2") - 0.12) * (1 - HL)
            fc = dict(smile=mix(-0.25, 0.10, pre) * (1 - HL) + 0.95 * HL, jaw=(0.62 + 0.30 * j) * HL * (1 - 0.35 * ease(t, t1 - 0.8, t1)), lids=mix(1.05, 0.14, HL), gaze=(0.0, -0.45 * (1 - HL)))
            Hs = tuple(tuple(tuple(V3(p).lerp(V3(q), HL)) for p, q in zip(a_, b_)) for a_, b_ in zip(SILL, BELLY))
            kid(gi, W.x, W.y, G2, W.z + 0.014 * j * HL, Hs, face=fc, nod=mix(0.38, -0.32 + 0.10 * j, HL), head=mix(0.16, 0.05, HL), lean=mix(0.05, -0.04, HL), tilt=0.10 * HL * S(2.2 * t))
        else:
            dn = ease(t, T("down1") - 0.12, T("down1") + 0.35) if w == "down" else 1.0 if w in ("over", "goosey") else 0.0
            wd = ease(t, T("down1") + 0.35, T("down1") + 0.60) if w == "down" else 0.0
            kid(gi, W.x, W.y, G2, W.z, SILL, face=dict(smile=-0.42, lids=(mix(0.78, 0.95, dn) + 0.2 * wd) * (1 - blink(2.1)), gaze=(0.10 * S(0.6 * t), -0.45 * dn)), nod=mix(0.06, 0.38, dn), head=0.16 * dn + 0.05 * S(0.5 * t) * (1 - dn), lean=0.05 * dn)
        gi.hang()
        if w in ("girl", "down", "laugh"):
            F(0, (W.x + 2.1, W.y - 0.7, 4.75), (W.x, W.y, 4.05), 0.7, 62, PALE), F(1, (W.x + 1.7, W.y + 0.9, 3.9), (W.x, W.y, 4.0), 0.6, 18, COOL), F(2, (W.x - 0.55, W.y - 0.9, 5.35), (W.x - 1.0, W.y + 0.3, 4.2), 0.4, 16, PALE)
        elif w == "over":
            F(0, (W.x - 1.0, W.y - 0.9, 5.25), (W.x + 0.2, W.y, 4.0), 0.5, 10, PALE)
        else:
            key(0, (0.6, y_(s + 1.4), 1.1), 90, 0.4, 1.4, 4.5, 1.6, PALE)
            F(1, (W.x + 2.1, W.y - 0.9, 5.0), (W.x, W.y, 4.05), 0.8, 26, PALE)
        hero, wide = {"sunday": ((-3.6, -121.8, 3.0), 5.0), "girl": (tuple(W + V3((0.10, 0, 1.33))), 1.6), "down": (tuple(W + V3((0.10, 0, 1.30))), 1.2), "over": ((0.6, y_(s + 1.0), 0.8), 6.0), "goosey": (tuple(go.eye), 2.6),
                      "laugh": (tuple(W + V3((0.10, 0, 1.33))), 1.4)}[w]
    # ================================================================ all the way down the line
    elif w in ("maill", "dadl", "moml", "wave", "cant", "letgo"):
        day(0.15, "girl")
        goose(power=0.7, turn=2.2 * ease(t, T("mail2"), T("mail2") + 0.5), s=s)
        up = lambda a, b=0.32: ease(t, a, a + b)    # noqa: E731
        lm, ld_, lo = up(T("mail2") - 0.05), up(T("dad2") - 0.05), up(T("mom3") - 0.05)
        lb = up(T("mom3") + 0.45)
        off = up(T("cant1") + 0.55, 0.45) if w in ("cant", "letgo") else 0.0
        free = up(T("let1") - 0.12, 0.40) if w == "letgo" else 0.0
        chain(0.08, 0.08, 0.08)
        X = towed(mix(0.17, 0.08, lb), face=dict(smile=mix(-0.1, 0.85, lb), jaw=(0.60 + 0.3 * S(23 * t)) * lb * 0.8, lids=mix(1.0, 0.2, lb)), nod=mix(0.05, -0.25, lb), head=-0.3 * lb, dz=0.010 * lb * (0.5 + 0.5 * S(24 * t)))
        H = onto(X, *SHO["bro"])
        A0 = M.place(s + D["mom"])
        Af = M.place(s + D["mom"] + 0.28 * free, -0.25 * free)
        UP = own(both(((-0.300, -0.250, 1.240), (-0.35, -0.45, 0.80), (0.20, -0.90, -0.30))))(Af)
        AIRY = [tr((0, 0.02, 0.10)) @ q for q in H]
        k2 = mix(off, 1.0, free)
        Y = grown(mo, Af, [mixm(mixm(a, b, off), c, free) for a, b, c in zip(H, AIRY, UP)], laugh=lo, curls=CU if k2 < 0.5 else (((0.12, 0.14, 0.18, 0.24), 0.15),) * 2)
        Bf = M.place(s + D["dad"] + 0.35 * free, 0.30 * free)
        KN = own(both(((-0.165, -0.205, 1.000), (0.93, -0.15, -0.05), (0.0, 0.98, 0.10))))(Bf @ rot(0.35, 4, "X") @ Matrix.Scale(da.k, 4))
        HD = onto(Y if not free else A0 @ Matrix.Scale(mo.k, 4), *SHO["mom"])
        grown(da, Bf, [mixm(a, b, free) for a, b in zip(HD, KN)], laugh=ld_, lean=mix(mix(0.12, 0.02, ld_), 0.35, free), curls=CU)
        if w == "letgo":
            def one_(j):
                q = (M.LAUGH2, M.LAUGH1, M.LAUGH2, M.SITS, M.LAUGH1, M.LAUGH2, M.SITS)[j % 7]
                a = T("let1") - 0.05 + 0.045 * j
                k = ease(t, a, a + 0.45)
                sd = (WOBBLE[j] + k * (0.55 + 0.75 * (q == M.SITS)) * (-1) ** j)
                m_ = tr((0, 0, 0.012 * (0.5 + 0.5 * S(2 * PI * 3.7 * t + 1.7 * j)) * (q != M.SITS))) @ M.place(s + D["row"] + GAP * j, sd) @ rot(0.5 * (-1) ** j * k, 4, "Z")
                return (M.ROW[j], m_, q, k, M.HOLDS)
            fk.set(ph, [one_(j) for j in range(40)])
        else:
            spread = T("way1") - 0.45
            kf = lambda j: lm if j == 0 else ease(t, spread + 0.075 * j, spread + 0.075 * j + 0.30)    # noqa: E731
            fk.set(ph, row(60, M.HOLDS, kf))
        xm, ym, am = M.onroad(s + 1.0, -1.45)
        kid(me, xm, ym, face_(1.0, 0.35), M.hz1(xm, ym), HANG_, head=0.0, face=dict(smile=0.25 + 0.5 * lb, lids=mix(1.0, 0.5, lb), jaw=0.3 * lb))
        yy = {"maill": D["row"], "dadl": D["dad"], "moml": D["mom"], "wave": 5.0, "cant": 1.2, "letgo": 2.7}[w]
        if w in ("maill", "dadl", "moml", "cant"):
            zf = {"maill": 1.45, "dadl": 1.50, "moml": 1.40, "cant": 1.20}[w]
            key(0, (road(y_(s))[0], y_(s + yy), zf), 13, 0.45, 0.5, 1.5, 0.7, PALE)
            hero, wide = (road(y_(s))[0], y_(s + yy), zf), 1.3
        else:
            key(0, (road(y_(s))[0], y_(s + yy), 1.2), 95, 0.4, 1.2, 4.2, 1.5, PALE)
            hero, wide = (road(y_(s))[0], y_(s + yy), 1.2), 4.0
    elif w in ("fell", "empty"):
        day(0.15, "girl")
        a0 = T("fell1") - 0.34
        chain(0.08, 0.08, 0.08)
        k = 0.0 if t < a0 else min(1.0, ((t - a0) / 0.42)) ** 1.7
        rec = math.exp(-7 * max(0.0, t - a0 - 0.42)) * S(16 * max(0.0, t - a0 - 0.42)) if t > a0 + 0.42 else 0.0
        off = max(0.0, t - a0)
        if w == "fell":
            sg = GO["fell"][0] - 0.85 * max(0.0, off - 0.25)
            goose(power=0.7, s=sg, walk=0.85 * max(0.0, off - 0.25), step=1.0 if off > 0.25 else 0.0, turn=2.2 * (1 - ease(t, a0 + 0.05, a0 + 0.40)))
        x, y, a = M.onroad(GO["fell"][0] + D["bro"] + 0.34 * k)
        z = M.hz1(x, y)
        lean = mix(0.06, -0.30, k) - 0.06 * rec
        sit = mix(0.0, -0.615, k)
        ARMS = both(((-0.340, -0.330, 1.330), (-0.35, -0.55, 0.75), (0.10, -0.75, -0.62)))
        X = tr((x, y, z + sit * br.k)) @ rot(a, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(br.k, 4)
        if w == "fell":
            if t < a0:
                HB = (HANG_[0], finger(X, 1, go.tip - go.quill * 0.012))
            else:
                e = min(1.0, off / 0.22)
                st0 = finger(tr((road(y_(GO["fell"][0] + D["bro"]))[0], y_(GO["fell"][0] + D["bro"]), z)) @ rot(a, 4, "Z") @ rot(0.06, 4, "X") @ Matrix.Scale(br.k, 4), 1, (0.95, y_(GO["fell"][0] + 0.60), 0.55))
                L = own(ARMS)(X)
                HB = (mixm(own(HANG_)(X)[0], L[0], e), mixm(st0, L[1], e))
            kid(br, x, y, a, z + sit * br.k, HB, ("open", "point" if t < a0 else "open"), lean=lean, legs=(1.36 + lean) * k, nod=-0.10 - 0.15 * k, face=dict(smile=0.8, jaw=0.55 + 0.2 * S(23 * t), lids=mix(0.25, 1.10, ease(t, a0, a0 + 0.12)) if t < a0 + 0.6 else 1.0))
        else:
            q = ease(t, T("empty1") - 0.15, T("empty1") + 0.30)
            hug = ease(t, T("empty1") + 0.62, T("empty1") + 1.02)
            PALMS = both(((-0.125, -0.330, 1.020), (-0.06, -0.86, 0.50), (-0.05, 0.46, 0.88)))
            kid(br, x, y, a, z + sit * br.k, PALMS, ("open", "open"), lean=lean + 0.12, legs=1.36 + lean + 0.12, nod=0.42 - 0.40 * hug, head=-0.35 * hug, face=dict(smile=mix(0.1, 0.75, hug), lids=1.0 * (1 - blink(1.3)) * (1 - 0.55 * hug), gaze=(0.0, -0.4 * (1 - hug))), hint=(0.75, 0.30, -0.50))
            xm = x - 1.05 + 0.57 * hug
            KX = lambda p: V3(p)    # noqa: E731
            HUG = (((-0.120, -0.330, 1.10), (0.10, -0.96, 0.20), (0.30, 0.30, -0.90)), ((0.180, -0.330, 1.08), (-0.10, -0.96, 0.15), (-0.55, 0.30, -0.80)))
            kid(me, xm, y + 0.10, face_(1.0, -0.10), z, HUG, ("hang", "hang"), "kneel", lean=0.10 + 0.10 * hug, nod=0.02, head=0.20 * hug, tilt=0.30 * hug, face=dict(smile=0.7, lids=mix(1.0, 0.12, hug)), hint=(0.85, 0.20, -0.40))
            del q, KX
        BF_ = M.place(GO["fell"][0] + 2.6, -0.9)
        M.pose_(mo, "both", M.LAUGH1, BF_, 0.0, lids=0.18, jaw=0.55 + 0.25 * S(23 * t))
        M.pose_(da, "both", M.LAUGH2, M.place(GO["fell"][0] + 3.1, 0.55), 0.0, jaw=0.6 + 0.25 * S(21 * t))

        def rest_(j):
            q = (M.LAUGH2, M.LAUGH1, M.LAUGH2, M.SITS, M.LAUGH1, M.LAUGH2, M.SITS)[j % 7]
            m_ = tr((0, 0, 0.012 * (0.5 + 0.5 * S(2 * PI * 3.7 * t + 1.7 * j)) * (q != M.SITS))) @ M.place(GO["fell"][0] + D["row"] + 0.9 + GAP * j, WOBBLE[j] + (0.55 + 0.75 * (q == M.SITS)) * (-1) ** j) @ rot(0.5 * (-1) ** j, 4, "Z")
            return (M.ROW[j], m_, q, 1.0, M.HOLDS)
        fk.set(ph, [rest_(j) for j in range(40)])
        key(0, (x, y, 0.8), 34 if w == "fell" else 26, 0.4, 0.8 if w == "fell" else 0.25, 2.4 if w == "fell" else 1.5, 0.9, PALE)
        hero, wide = ((x, y - 0.1, 0.75), 2.2) if w == "fell" else ((x - 0.05, y - 0.15, 0.62), 1.3)
    # ================================================================ a week ago
    elif w == "week":
        sky((0.50, 0.55, 0.62), (0.26, 0.34, 0.46), (0.48, 0.53, 0.60), 1.7, (1.0, 0.92, 0.88), (0.65, 0.20, -0.36), 0.85, 0.18, near="girl")
        x = road(-117.2)[0] - 0.62
        sl.matrix_world = tr((x, -117.2, M.hz1(x, -117.2) + 0.004)) @ rot(0.9, 4, "Z")
        F(0, (cam.x - 1.2, cam.y - 0.5, 1.8), (cam.x - 0.3, cam.y - 4.0, 0.0), 1.2, 40, PALE)
        hero, wide = (0.95, -118.4, -0.12), 3.0
    # ================================================================ it's in our yard
    else:
        night()
        gz = M.hz1(*YARD)
        Y = tr((YARD[0], YARD[1], gz)) @ rot(PI, 4, "Z")
        lk = {"ido": 0.0, "yard": ease(t, T("yard1") + 0.2, T("yard1") + 0.9), "beaut": 1.0, "want2": 0.0, "one": 0.0}[w]
        aim = None
        turn = 0.0
        if w == "beaut":
            aim, turn = tuple(cam + V3((0.0, 0.0, 0.05))), 2.55
        elif w == "yard":
            turn = 2.5 * lk
        go.set(Y, walk=0.0, step=0.0, neck=0.0, turn=turn, aim=aim, t=t, glow=1.75, power=1.5, fluff=0.35, lids=1 - blink(0.9), pull=None, roll=0.85 * (w == "one"))
        if w == "ido":
            k = ease(t, T("do1") - 0.15, T("do1") + 0.20)
            kid(mp, 6.12, 5.00, face_(-1.0, 0.10), 0.185, HANG_, head=-0.20 + 0.36 * k, nod=0.05 - 0.05 * k, face=dict(smile=-0.05 + 0.32 * k, lids=1.0 * (1 - blink(0.0)), gaze=(0.35 - 0.40 * k, 0.0)))
            F(0, (4.7, 6.6, 0.95), (6.1, 5.0, 1.32), 0.5, 13, WARM), key(1, (6.1, 5.0, 1.32), 6.5, 0.4, 0.3, 1.2, 0.5, PALE)
            hero, wide = (6.05, 5.0, 1.34), 1.1
        elif w == "want2":
            e = (t - t0) / (t1 - t0)
            p = V3((5.15, 5.85, 0)).lerp(V3((4.72, 7.30, 0)), e)
            kid(mp, p.x, p.y, face_(-0.28, 1.0), M.hz1(p.x, p.y), HANG_, step=1.55 * e, head=0.0, nod=0.12, face=dict(smile=0.05, lids=1.05 * (1 - blink(0.0)), gaze=(0, -0.3)))
            F(0, (4.3, 8.6, 0.9), (4.95, 6.6, 0.95), 0.4, 11, WARM), F(1, (6.4, 8.0, 1.8), (4.8, 6.8, 0.9), 0.8, 9, COLD)
            hero, wide = (p.x, p.y, 0.95), 2.0
        elif w == "one":
            e = ease(t, t0 - 0.2, t1 + 0.25)
            tip = go.tip + V3((0.004, -0.20 * (1 - e) - 0.006, 0.035 * (1 - e)))
            x, y, a = 4.80, 8.12, PI
            z = M.hz1(x, y)
            lean = 0.33
            X = tr((x, y, z)) @ rot(a, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(mp.k, 4)
            kid(mp, x, y, a, z, (HANG_[0], finger(X, 1, tip, 0.82)), ("rest", "point"), lean=lean, nod=0.30, face=dict(smile=0.10, lids=1.05, gaze=(0.0, -0.4)))
            F(0, (3.6, 7.9, 1.5), (4.6, 8.4, 0.75), 0.5, 5, COLD)
            hero, wide = tuple(go.tip), 0.8
        else:
            F(0, (3.6, 6.8, 2.2), (4.5, 9.0, 0.3), 1.0, 12, COLD)
            hero, wide = ((YARD[0], YARD[1], 0.55), 3.0) if w == "yard" else (tuple(go.eye), 0.9)
    if not fk.fresh:                                            # nobody in the road where nobody belongs
        fk.set(0, [])
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * 1.7 / wide
    d.focus_distance = focus(st, f)


def bpy_update():
    import bpy
    bpy.context.view_layer.update()


def movers(st):
    """Who may not go through whom."""
    for k in st.make:                                           # everything has to be there before the test looks round
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy_update()
    q = st.got
    import gaggle as M
    import belfry as BF
    mesh = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    ob = lambda e: mesh(M.fam(e))    # noqa: E731
    return dict(me=mesh(q["me"].objs()), mine=mesh(q["mp"].objs()), bro=mesh(q["bro"].objs()), mom=mesh(BF.objs_(q["mom"])), dad=mesh(BF.objs_(q["dad"])), girl=mesh(q["girl"].objs()), goose=mesh(q["go"].objs()), sparrow=q["sp"].obs, flask=ob(q["fl"]),
                pole=ob(q["po"]), line=q["fk"].o[:14]), ("fill", "ga_wn", "ga_pl", "sa_gl", "ga_prt", "ga_sl", "ga_pc", "ga_loose")



CAPS = []
RIDE, STILL = [], []
BLACK = []
PAIRS = [("me", "bro"), ("me", "goose"), ("bro", "goose"), ("bro", "mom"), ("mom", "dad"), ("me", "mom"), ("me", "dad"), ("bro", "dad"), ("me", "line"), ("dad", "line"), ("mine", "goose"), ("mom", "goose"), ("sparrow", "bro"), ("pole", "bro"), ("pole", "mom")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.3, fadein=0.01, **k):
    """The march of the slippers, bars 0..11 of 1.333 s."""
    return ("tune114", at, to, vol, dict(loop=False, start=0.02 + 4 / 3 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.5, fadein=0.05, **k):
    """What the feather wants, bars 0..3 of 3.8 s."""
    return ("low114", at, to, vol, dict(loop=False, start=0.02 + 3.8 * bar, fade=fade, fadein=fadein, **k))


AIR = lambda n, a, b, v, start=0.0, **k: (n, a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MIX = [
    # don't touch my brother
    AIR("day114", "0", "a2-0.20", 0.18), AIR("shuffle114", "0", "a2-0.20", 0.26), AIR("webbed114", "0", "dont1-0.22", 0.26), tune("0", "dont1-0.26", 0.20), one("honk114", "goose1+0.62", 0.80, 0.42, 0.02), low("dont1-0.16", "a2-0.20", 0.20, 0),
    # one feather
    AIR("day114", "a2-0.20", "b2-0.20", 0.15, 5.0), AIR("hum114", "a2-0.20", "go1-0.62", 0.20), one("ting114", "feather1+0.28", 2.0, 0.55, 0.04), one("tug114", "go1-0.36", 1.4, 0.42), low("go1-0.60", "b1-0.20", 0.18, 1),
    # and then, and then, and then
    one("runup114", "b1-0.36", 1.2, 0.42), one("grab114", "mom1+0.40", 0.8, 0.55, 0.04), one("tug114", "pulled1+0.10", 1.3, 0.50), one("tug114", "mom2-0.28", 0.55, 0.34), one("ting114", "mom2+0.42", 1.6, 0.34, 0.04), low("mom2-0.66", "b2-0.20", 0.18, 2),
    one("runup114", "b2-0.62", 1.2, 0.40), one("grab114", "dad1+0.20", 0.8, 0.55, 0.04), one("tug114", "dad1+0.42", 0.60, 0.42), tune("mail1-0.20", "c1-0.20", 0.19, 4, 0.1), AIR("day114", "b2-0.20", "s1-0.16", 0.18, 1.0),
    AIR("few114", "mail1-0.20", "swim1-0.20", 0.26), one("grab114", "mail1+0.08", 0.8, 0.50, 0.04), one("letters114", "mail1+0.10", 2.0, 0.50), AIR("shuffle114", "swim1-0.20", "c1-0.20", 0.34, 2.0),
    # a mile
    AIR("shuffle114", "c1-0.20", "c2-0.20", 0.40, 4.0), tune("c1-0.20", "c2-0.20", 0.24, 0), AIR("webbed114", "kept1-0.55", "c2-0.20", 0.46, 1.0),
    AIR("shuffle114", "c2-0.20", "s1-0.16", 0.26, 7.0), tune("c2-0.20", "never1-0.25", 0.15, 4), one("sip114", "soup1+0.22", 1.0, 0.52, 0.05), low("never1-0.25", "s1-0.16", 0.16, 3),
    # just one time
    AIR("dusk114", "s1-0.16", "e1-0.30", 0.26), AIR("shuffle114", "s1-0.16", "e1-0.30", 0.13, 2.0, lp=1700), AIR("hum114", "s1-0.16", "d1-0.20", 0.10), AIR("hum114", "d1-0.20", "saw1-0.42", 0.19, 2.0, fadein=0.8), low("d1-0.16", "saw1-0.42", 0.18, 0, 0.12),
    one("ting114", "saw1+0.10", 1.2, 0.22, 0.04), low("d2-0.20", "d3-0.20", 0.18, 2), AIR("hum114", "d2-0.20", "mwant1-0.34", 0.14, 4.0),
    one("rustle114", "hold1-0.52", 1.1, 0.40), one("mutter114", "hold1+1.15", 1.5, 0.40), one("lands114", "stick1-0.10", 1.5, 0.55, 0.75), one("leaves114", "some1+0.02", 1.3, 0.50, 0.03),
    low("d4-0.20", "could1-0.62", 0.19, 0, 0.2), low("could1-0.62", "e1-0.30", 0.25, 1),
    # the girl in the window
    AIR("day114", "e1-0.30", "h1-0.30", 0.18, 3.0), AIR("shuffle114", "e1-0.30", "laughed1-0.86", 0.24, 1.0), tune("e1-0.30", "laughed1-0.86", 0.17, 8), low("laughed1-0.80", "e2-0.20", 0.14, 3), AIR("shuffle114", "laughed1-0.86", "pajama1-1.20", 0.10, 3.0, lp=1500),
    AIR("shuffle114", "pajama1-1.20", "e3-0.25", 0.30, 5.0), tune("pajama1-1.20", "behind1-0.20", 0.20, 0, 0.1), AIR("webbed114", "behind1-0.20", "e3-0.25", 0.44, 3.0), one("honk114", "behind1+1.12", 0.42, 0.46, 0.02, fade=0.08),
    one("bubble114", "e3-0.26", 0.92, 0.38, 0.0, start=0.34), one("girl_giggle", "laughed2+0.22", 2.6, 1.10, 0.0, fade=0.4),
    # all the way down
    one("post114", "mail2+0.46", 1.9, 0.52), one("dadl114", "dad2+0.22", 1.8, 0.46), one("moml114", "mom3+0.20", 1.8, 0.46), ("all_laugh", "way1-0.30", "let1+1.00", 0.72, dict(ONE, fade=0.8, fadein=0.6)), ("pub_laugh", "f2-0.40", "let1+0.30", 0.46, dict(ONE, fade=0.6, fadein=0.4)),
    one("letgo114", "let1-0.10", 2.2, 0.72, 0.05), tune("let1+0.06", "g1-0.20", 0.18, 6), ("gran_laugh", "let1+0.30", "fell1+0.60", 0.34, dict(ONE, fade=0.8, fadein=0.3)),
    one("plop114", "fell1+0.08", 1.0, 0.74, 0.05), ("webbed114", "fell1-0.05", "empty1-0.20", 0.30, dict(LOOP, fade=0.9)), one("mutter114", "fell1+0.72", 1.4, 0.34), tune("empty1-0.20", "h1-0.36", 0.16, 8, 0.7), one("hug113", "empty1+0.90", 1.1, 0.40),
    # a week ago
    low("h1-0.20", "h2-0.25", 0.15, 3), AIR("dusk114", "h1-0.30", "h2-0.25", 0.16, 6.0), AIR("night114", "h2-0.25", "end", 0.24), AIR("hum114", "h2-0.25", "yard1-0.35", 0.10), AIR("hum114", "yard1-0.35", "one1-0.35", 0.19, 3.0, fadein=0.5), AIR("hum114", "one1-0.35", "end", 0.32, 1.0),
    low("yard1-0.35", "h3-0.20", 0.17, 0), one("mutter114", "yard1+0.66", 1.4, 0.40), one("rustle114", "beaut1-0.24", 1.1, 0.30), one("bare114", "h3-0.16", 2.4, 0.42), low("one1-0.30", "end", 0.22, 2, 0.05),
]
SOUND = dict(drone=[("0", 0.0), ("dont1", 0.05), ("a2", 0.03), ("go1", 0.07), ("mail1", 0.0), ("never1", 0.04), ("s1", 0.05), ("badly1", 0.08), ("saw1", 0.03), ("d4", 0.06), ("could1", 0.09), ("e1", 0.0), ("laughed1", 0.05), ("pajama1", 0.0), ("h2", 0.05), ("one1", 0.09)],
             booms=[("dont1+0.02", 0.20), ("feather1+0.30", 0.18), ("mom2+0.42", 0.16), ("saw1+0.10", 0.20), ("back1+0.05", 0.16), ("could1+0.05", 0.22), ("yard1+0.05", 0.20), ("one1+0.40", 0.20)], heart=[("badly1-0.16", "saw1-0.45"), ("one1-0.35", "end")], sting=[])
EP = dict(
    slug="onefeather", look="gosling", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[], still=STILL,
    gap=0.55,
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", gain=1.25, text="My brother touched the golden goose. ... Don't touch my brother.", pre=0.30, post=0.45, marks={"touched1": "touched", "goose1": "goose", "dont1": "Don't"}),
        dict(id="a2", text="He only wanted one feather. And now, he can't let go.", post=0.50, marks={"only1": "only", "feather1": "feather", "go1": "go"}),
        dict(id="b1", text="So Mom pulled him. ... And then, Mom couldn't let go.", post=0.45, marks={"mom1": "Mom", "pulled1": "pulled", "mom2": "Mom@2"}),
        dict(id="b2", text="Then Dad. Then the mailman. Then the whole swim team.", post=0.55, marks={"dad1": "Dad", "mail1": "mailman", "swim1": "swim"}),
        dict(id="c1", text="By Friday, the line was a mile long. And the goose just kept walking.", post=0.55, marks={"friday1": "Friday", "mile1": "mile", "kept1": "kept"}),
        dict(id="c2", text="I walked next to them. I brought them soup. And I never touched anyone.", post=0.50, marks={"next1": "next", "soup1": "soup", "never1": "never"}),
        dict(id="s1", voice="bro114", text="Come on. Just pull me. One time.", post=0.55, marks={"come1": "Come", "pull1": "pull", "time1": "time"}),
        dict(id="d1", text="And I wanted to. So badly. ... And that's when I saw it.", post=0.45, marks={"want1": "wanted", "badly1": "badly", "saw1": "saw"}),
        dict(id="d2", text="My brother wanted the feather. Mom wanted my brother. Dad wanted Mom.", post=0.45, marks={"bwant1": "brother", "mwant1": "Mom", "dwant1": "Dad"}),
        dict(id="d3", text="The goose wasn't holding anybody. ... You only stick if you want something.", post=0.55, marks={"hold1": "holding", "stick1": "stick", "some1": "something"}),
        dict(id="d4", text="And I wanted my brother back. More than anything. ... So I could never touch him.", post=0.75, marks={"back1": "back", "more1": "More", "could1": "could"}),
        dict(id="e1", text="On Sunday, we came past a house with a girl in the window. ... She had never laughed. Not once in her life.", post=0.45,
             marks={"sunday1": "Sunday", "girl1": "girl", "laughed1": "laughed", "once1": "once"}),
        dict(id="e2", text="And she looked down. At a mile of people in pajamas. ... Behind a goose.", post=0.60, marks={"down1": "down", "pajama1": "pajamas", "behind1": "Behind"}),
        dict(id="e3", gain=1.15, text="And she laughed.", post=1.30, marks={"laughed2": "laughed"}),
        dict(id="f1", text="And then, the mailman laughed. And Dad. And Mom. All the way down the line.", post=0.50, marks={"mail2": "mailman", "dad2": "Dad", "mom3": "Mom", "way1": "way"}),
        dict(id="f2", text="And you can't want anything while you're laughing.", post=0.70, marks={"cant1": "can't", "while1": "while"}),
        dict(id="f3", text="They let go.", post=1.00, marks={"let1": "let"}),
        dict(id="g1", text="And my brother fell over backwards. With empty hands.", post=1.10, marks={"fell1": "fell", "empty1": "empty"}),
        dict(id="h1", gain=1.25, text="That was a week ago. Nobody knows where the goose went.", post=0.45, marks={"week1": "week", "nobody1": "Nobody"}),
        dict(id="h2", gain=1.55, text="I do. ... It's in our yard. And it really is beautiful.", post=0.60, marks={"do1": "do", "yard1": "yard", "beaut1": "beautiful"}),
        dict(id="h3", text="I don't want the goose. ... I only want one feather.", post=0.75, marks={"want2": "want", "one1": "one"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
