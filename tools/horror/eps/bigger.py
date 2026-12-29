"""Nightmare Minutes EP113, decision video: a covered bridge, a troll, and a sentence that every child has said for two hundred years. No gore, nobody is eaten, nobody is hurt.
Rule for the pictures: TURQUOISE belongs only to whoever our words have called: the eyes, the bell and the breath of Somebody Bigger."""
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


SHOTS = (("0", "across1-1.00", "hook"), ("across1-1.00", "a2-0.20", "mouth"), ("a2-0.20", "dont1-0.22", "middle"), ("dont1-0.22", "b1-0.22", "say"),
         ("b1-0.22", "never1-0.40", "lets"), ("never1-0.40", "b2-0.20", "never"),
         ("b2-0.20", "grandpa1-0.42", "mom"), ("grandpa1-0.42", "years1-0.95", "gpa"), ("years1-0.95", "years1+0.55", "old1"), ("years1+0.55", "b3-0.16", "old2"), ("b3-0.16", "o1-0.20", "ever"),
         ("o1-0.20", "step1-0.62", "night"), ("step1-0.62", "behind2-0.22", "step"), ("behind2-0.22", "c1-0.26", "behind"),
         ("c1-0.26", "w1-0.10", "ask1"), ("w1-0.10", "forty1-0.50", "ran"), ("forty1-0.50", "one1-0.62", "forty"), ("one1-0.62", "got1-0.10", "one"),
         ("got1-0.10", "rw1", "got1"), ("rw1", "e1-0.10", "ask1b"),
         ("e1-0.10", "hid1-0.30", "climb"), ("hid1-0.30", "next1-0.48", "hid"), ("next1-0.48", "e2-0.14", "next"), ("e2-0.14", "v1-0.16", "hiding"),
         ("v1-0.16", "v2-0.16", "yousaid"), ("v2-0.16", "where1-0.42", "all"), ("where1-0.42", "f1-0.18", "where"),
         ("f1-0.18", "above1-0.36", "stopped"), ("above1-0.36", "v3-0.16", "above"), ("v3-0.16", "my1-0.30", "who"), ("my1-0.30", "c2-0.26", "myb"),
         ("c2-0.26", "w2-0.10", "ask2"), ("w2-0.10", "bigger2-0.34", "take2"), ("bigger2-0.34", "then1-0.30", "palm"), ("then1-0.30", "got2-0.10", "two2"),
         ("got2-0.10", "rw2", "got2"), ("rw2", "g1-0.10", "ask2b"),
         ("g1-0.10", "smaller1-0.55", "dont3"), ("smaller1-0.55", "g2-0.20", "smaller"), ("g2-0.20", "trip1-0.30", "quieter"), ("trip1-0.30", "g3-0.22", "trip"),
         ("g3-0.22", "edge1+1.02", "looked"), ("edge1+1.02", "h1-0.20", "react"),
         ("h1-0.20", "h2-0.20", "only"), ("h2-0.20", "because1-0.36", "eaten"), ("because1-0.36", "i1-0.20", "because"),
         ("i1-0.20", "dont4-0.28", "now"), ("dont4-0.28", "sand1-0.80", "say2"), ("sand1-0.80", "i2-0.20", "sand"), ("i2-0.20", "j1-0.22", "always"),
         ("j1-0.22", "himself1-0.90", "across"), ("himself1-0.90", "asked1-0.40", "morning"), ("asked1-0.40", "v4-0.20", "asked"), ("v4-0.20", "end", "dragon"))
DUSK = ("hook", "mouth", "middle", "say", "lets", "never", "mom", "gpa", "old1", "old2", "ever")
GOLD = ("now", "say2", "sand", "always", "across", "morning", "asked", "dragon")
UNDER = ("hid", "next", "hiding", "yousaid", "all", "where", "stopped", "above", "who", "myb", "ask2", "ask2b", "take2", "palm", "got2", "dont3", "smaller", "eaten", "because")
IN = 2.75                                                       # how big he is inside the bridge: his horns touch the beams
OUT = 12.0                                                      # and how big outside
STEPS = ((26.94, -8.0), (27.62, -6.9), (28.30, -5.6), (29.10, -4.6),      # when he puts a foot down, and where he is then
         (48.45, -3.2), (50.85, -2.0), (53.05, -0.9), (55.65, 0.2), (58.30, 1.4), (60.95, 2.6), (63.10, 3.8), (64.95, 4.7))
MOUTH = (0.0, 2.55, 1.10)                                       # the same picture for two hundred years
A1 = ((0.10, 2.46, 0.90), (0.02, -1.2, 1.62), 25)
A2 = ((-1.30, 1.70, -1.86), (2.30, 3.60, -1.52), 24)
HEAD2 = (3.95, 2.75, -1.46)                                     # where his eye is when he looks under the bridge


def shot(T, t):
    for a, b, k in SHOTS:
        if t < T(b) or k == SHOTS[-1][2]:
            return k, T(a), T(b)


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="bigger"))
    M0 = [("0", MOUTH, (0.0, 0.0, 1.12), 27), ("1", MOUTH, (0.0, 0.0, 1.12), 27)]
    A = dict(
        hook=[("0", (8.9, 4.4, 0.14), (0.0, 4.86, -0.16), 43), ("1", (8.3, 4.5, 0.04), (0.0, 4.86, -0.24), 44)],
        mouth=[("0", (0.50, -15.2, 1.22), (0.0, -7.5, 1.75), 26), ("1", (0.36, -14.2, 1.24), (0.0, -7.5, 1.75), 26)],
        middle=[("0", (0.62, 3.20, 1.04), (0.0, -0.4, 1.08), 26), ("1", (0.46, 2.75, 1.05), (0.0, -0.3, 1.08), 27)],
        say=[("0", (0.30, 1.95, 1.12), (0.0, -0.1, 1.10), 28), ("behind1-0.40", (0.24, 1.75, 1.14), (0.0, -0.1, 1.12), 30), ("1", (0.52, 1.35, 1.20), (-0.10, -1.6, 1.30), 31)],
        lets=[("0", (-0.90, 3.72, 1.32), (2.10, 4.92, 1.00), 25), ("1", (-0.80, 3.78, 1.30), (2.10, 4.88, 1.02), 26)],
        never=[("0", (-0.10, 3.60, 1.18), (0.02, 9.0, 1.94), 26), ("1", (-0.06, 4.30, 1.18), (0.02, 9.0, 2.02), 26)],
        mom=M0, gpa=M0, old1=M0, old2=M0,
        ever=[("0", (0.30, 2.60, 0.62), (0.0, -8.0, 1.55), 27), ("1", (0.22, 1.90, 0.62), (0.0, -8.0, 1.60), 28)],
        night=[("0", (-0.42, 2.60, 1.08), (0.02, 0.0, 1.10), 27), ("1", (-0.32, 2.05, 1.10), (0.02, 0.0, 1.12), 29)],
        step=[("0", (0.55, -5.00, 0.30), (0.0, -8.4, 0.72), 27), ("1", (0.50, -4.80, 0.30), (0.0, -8.0, 0.78), 27)],
        behind=[("0", (0.18, 2.10, 0.98), (0.02, -1.2, 1.44), 27), ("1", (0.12, 2.36, 0.92), (0.02, -1.2, 1.58), 25.5)],
        ask1=[("0", *A1), ("1", *A1)], ask1b=[("0", *A1), ("1", *A1)],
        ran=[("0", (0.34, 3.10, 1.00), (-0.12, 0.2, 1.22), 26), ("1", (0.34, 8.60, 1.00), (-0.12, 5.7, 1.22), 26)],
        forty=[("0", (0.80, 5.80, 0.22), (-0.30, 3.9, 0.62), 25), ("1", (0.80, 9.95, 0.22), (-0.30, 8.0, 0.62), 25)],
        one=[("0", (0.10, 4.95, 1.16), (0.0, 11.0, 1.56), 25), ("one1+0.16", (0.08, 5.30, 1.14), (0.0, 11.0, 1.56), 25), ("one1+0.24", (0.08, 5.32, 1.21), (0.0, 11.0, 1.60), 25), ("one1+0.36", (0.08, 5.34, 1.10), (0.0, 11.0, 1.54), 25), ("1", (0.08, 5.45, 1.14), (0.0, 11.0, 1.62), 25)],
        got1=[("0", (0.04, 5.20, 0.94), (0.02, 11.0, 1.62), 22), ("got1+1.55", (0.04, 5.80, 0.96), (0.04, 11.0, 1.72), 22.5), ("1", (0.04, 5.82, 0.96), (0.04, 11.0, 1.72), 22.5)],
        climb=[("0", (5.80, 3.00, 0.42), (2.25, 4.92, 1.00), 31), ("1", (5.50, 3.10, 0.12), (2.40, 4.92, 0.62), 31)],
        hid=[("0", (0.95, 0.30, -1.72), (0.95, 4.70, -1.78), 26), ("1", (0.92, 0.85, -1.74), (0.85, 4.70, -1.80), 27)],
        next=[("0", (1.02, 1.80, -1.84), (0.76, 4.60, -1.72), 30), ("1", (0.98, 2.15, -1.80), (0.74, 4.60, -1.66), 31)],
        hiding=[("0", (0.10, 2.05, -1.62), (0.42, 4.60, -1.56), 29), ("1", (0.12, 2.25, -1.60), (0.40, 4.60, -1.52), 30)],
        yousaid=[("0", (0.92, 1.75, -1.56), (0.66, 4.40, -1.50), 28), ("1", (0.90, 1.95, -1.54), (0.66, 4.40, -1.48), 28)],
        all=[("0", (-0.95, 3.10, -1.60), (-1.75, 6.30, -1.72), 25), ("two1-0.20", (-1.10, 3.30, -1.60), (-1.55, 6.30, -1.70), 26), ("two1+1.50", (-0.62, 2.10, -1.52), (0.16, 4.70, -1.42), 28), ("1", (-0.50, 2.20, -1.50), (0.24, 4.60, -1.38), 30)],
        where=[("0", (0.80, 1.70, -2.10), (0.76, 4.60, -1.52), 28), ("1", (0.80, 1.95, -2.20), (0.76, 4.60, -1.46), 29)],
        stopped=[("0", (0.50, 1.10, -2.30), (0.05, 4.30, -0.30), 25), ("1", (0.46, 1.60, -2.30), (0.05, 4.70, -0.30), 26)],
        above=[("0", (0.82, 1.95, -2.22), (0.76, 4.60, -1.50), 30), ("1", (0.80, 2.10, -2.22), (0.76, 4.60, -1.48), 31)],
        who=[("0", (-1.55, 1.45, -1.90), (2.30, 3.60, -1.50), 23), ("1", (-1.36, 1.64, -1.88), (2.30, 3.60, -1.52), 24)],
        myb=[("0", (1.40, 2.20, -1.52), (3.95, 2.72, -1.44), 27), ("1", (1.62, 2.25, -1.50), (3.95, 2.72, -1.44), 28)],
        ask2=[("0", *A2), ("1", *A2)], ask2b=[("0", *A2), ("1", *A2)],
        take2=[("0", (2.05, 1.95, -1.52), (0.86, 4.55, -1.66), 28), ("1", (1.95, 2.10, -1.52), (0.84, 4.55, -1.64), 29)],
        palm=[("0", (0.90, 1.75, -1.52), (0.72, 4.50, -1.56), 28), ("1", (0.88, 1.95, -1.50), (0.70, 4.50, -1.52), 28.5)],
        two2=[("0", (-10.2, 0.9, 4.2), (8.0, 1.0, 6.40), 19), ("1", (-11.0, 0.9, 4.6), (8.0, 1.3, 9.40), 18)],
        got2=[("0", (-1.10, 0.90, -1.88), (1.90, 3.72, -1.34), 19), ("got2+1.55", (-1.00, 1.00, -1.88), (1.92, 3.74, -1.26), 20), ("1", (-1.00, 1.01, -1.88), (1.92, 3.74, -1.26), 20)],
        dont3=[("0", (0.02, 2.40, -1.58), (2.60, 3.60, -1.62), 25), ("1", (0.14, 2.50, -1.58), (2.60, 3.60, -1.60), 26)],
        smaller=[("0", (1.62, 2.25, -1.50), (3.95, 2.72, -1.44), 28), ("1", (1.36, 2.15, -1.52), (3.95, 2.72, -1.44), 27)],
        quieter=[("0", (0.34, 2.75, 0.46), (0.0, -3.0, 1.62), 25), ("g2+2.30", (0.32, 2.85, 0.36), (0.0, 0.9, 0.44), 29), ("1", (0.30, 2.80, 0.34), (0.0, 1.1, 0.36), 30)],
        trip=[("0", (0.95, 5.95, 0.10), (0.02, 4.62, 0.20), 40), ("1", (1.00, 7.12, 0.11), (0.02, 5.98, 0.24), 40)],
        looked=[("0", (4.05, 4.42, -0.35), (2.18, 4.92, 1.00), 36), ("1", (3.85, 4.48, -0.12), (2.22, 4.92, 1.02), 40)],
        react=[("0", (2.55, 4.30, 0.42), (4.62, 4.48, -1.46), 26), ("1", (2.62, 4.30, 0.30), (4.62, 4.48, -1.46), 26)],
        only=[("0", (0.55, -14.30, 0.92), (-0.90, -12.55, 0.04), 36), ("1", (0.35, -14.05, 0.84), (-0.90, -12.55, 0.08), 40)],
        eaten=[("0", (0.85, 2.35, -1.36), (0.24, 4.10, -1.80), 31), ("1", (0.78, 2.50, -1.34), (0.24, 4.10, -1.74), 33)],
        because=[("0", (0.70, 0.95, -1.76), (0.50, 4.60, -1.82), 25), ("1", (0.68, 1.30, -1.76), (0.50, 4.60, -1.80), 25.5)],
        now=[("0", (0.62, 4.10, 1.02), (0.0, -0.6, 1.10), 26), ("1", (0.46, 3.20, 1.04), (0.0, -0.4, 1.08), 27)],
        say2=[("0", (0.28, 1.95, 1.12), (0.0, -0.1, 1.10), 28), ("1", (0.24, 1.72, 1.14), (0.0, -0.1, 1.12), 30)],
        sand=[("0", (0.24, 1.72, 1.12), (0.0, -0.2, 1.08), 29), ("sand1-0.10", (0.30, 2.05, 1.06), (0.20, -0.9, 0.92), 27), ("1", (0.32, 1.98, 1.02), (0.22, -0.9, 0.88), 28)],
        always=[("0", (-0.62, 3.55, 1.24), (1.95, 4.90, 0.92), 27), ("1", (-0.52, 3.62, 1.22), (1.95, 4.90, 0.92), 28)],
        across=[("0", (8.6, 4.3, 0.08), (0.0, 4.9, -0.32), 45), ("1", (8.0, 4.4, 0.0), (0.0, 4.9, -0.36), 46)],
        morning=[("0", (0.95, 16.2, 0.92), (0.0, 9.9, 1.50), 27), ("1", (0.70, 15.4, 0.90), (0.0, 10.4, 1.34), 27)],
        asked=[("0", (-1.95, 13.25, 0.96), (0.33, 11.42, 0.74), 27), ("1", (-1.75, 13.12, 0.96), (0.33, 11.42, 0.76), 27.5)],
        dragon=[("0", (0.16, 13.35, 1.16), (0.02, 10.6, 1.08), 27), ("dragon1+0.60", (0.14, 13.30, 1.18), (0.02, 9.8, 1.30), 26), ("1", (0.10, 13.75, 1.22), (0.02, 9.6, 1.42), 25)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        n0 = len(out)
        for i, (k, p, q_, ln, *r) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") else T(k)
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
    import maple as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 400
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
    st.make = dict(la=lambda: M.Land(m), br=lambda: M.Bridge(m), tr=lambda: M.Troll(m), g1=lambda: M.Goat(m, 0.9, 3), g2=lambda: M.Goat(m, 0.45, 5), kids=lambda: {k: f(m) for k, f in M.KIDS.items()},
                   ln=lambda: M.Lantern(m), sw=lambda: M.sandwich(m), s2=lambda: M.sandwich(m, "mp_sx"), bo=lambda: M.bowl(m), du=lambda: M.Dust(m), dr=lambda: M.Dragon(m), fa=lambda: M.Falling(m), pu=lambda: M.leafburst(m),
                   tq=lambda: M.BZ.lamp("mp_tq", "POINT", M.TURQ, 0.0, 0.12))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(5)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.3))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 32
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


AMBER, PALE, MOON = (1.0, 0.72, 0.42), (1.0, 0.88, 0.72), (0.72, 0.76, 1.0)
def animate(st, f):
    import birch as BI
    import maple as M
    import numpy as np
    from mathutils import Matrix, Vector as V3
    PI, S, C, G2 = math.pi, math.sin, math.cos, math.pi / 2
    tr, rot, B = Matrix.Translation, Matrix.Rotation, M.B
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    if w in ("ask1", "ask1b"):
        t = min(t, T("c1")) if w == "ask1" else T("c1")         # the picture stands still while we think
    if w in ("ask2", "ask2b"):
        t = min(t, T("c2")) if w == "ask2" else T("c2")
    u = t - t0 if t >= 0 else t
    if w in ("ask1b", "ask2b"):
        u = 1.0
    cam = V3(f["cam"].translation)
    sc, m = st.sc, st.m
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
        calm()
    g = st.got
    la, br, tl, g1, g2, ln, sw, s2, bo, du, dr, fa, pu, tq = (g[k] for k in ("la", "br", "tr", "g1", "g2", "ln", "sw", "s2", "bo", "du", "dr", "fa", "pu", "tq"))
    me, bro, mom, gpa, old1, old2 = (g["kids"][k] for k in ("me", "bro", "mom", "gpa", "old1", "old2"))
    if not hasattr(st, "says"):
        st.says = {k: BI.words("bigger", [k]) for k in ("a2", "o1", "w2", "g1", "i1", "v1", "v2", "v3", "v4")}
    lips = lambda k, a=None: BI.talk(st.says[k], t) if a is None or t > T(a) - 0.05 else 0.0    # noqa: E731
    # ---- everything away
    for q in g["kids"].values():
        q.hide()
    tl.hide(), g1.hide(), g2.hide(), ln.set(), dr.set(), fa.set(), pu.set(), du.set()
    sw.matrix_world = s2.matrix_world = bo.matrix_world = M.FAR
    tq.location, tq.data.energy = (0, 0, -300), 0.0
    la.set(True, w not in DUSK + GOLD), br.set(True), br.sag()
    la.ww.default_value = 0.35 * t
    m["_treye"].default_value, m["_bgeye"].default_value, m["_flame"].default_value = 0.05, 1.0, 6.0 + 1.5 * S(11 * t) * S(7.3 * t)
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.3) - 1.7) / 0.085)    # noqa: E731

    # ---- light
    def haze(c):
        if st.__dict__.get("fog") != c:
            st.fog = c
            BI.mist(c)

    def sun(e, col, d, big=0.03):
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, col, big
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def dusk(d=(0.72, 0.42, -0.42), e=3.4, x=0.55, a=1.6):
        """Late in the afternoon, late in October."""
        st.sky((0.26, 0.135, 0.080), (0.100, 0.085, 0.150), 1.0)
        haze((0.40, 0.26, 0.21)), sun(e, (1.0, 0.68, 0.38), d)
        sc.view_settings.exposure, st.amb.default_value = x, a * 1.7

    def gold(d=(0.72, 0.42, -0.50), e=4.4, x=0.55, a=1.9):
        """The next morning."""
        st.sky((0.42, 0.34, 0.24), (0.15, 0.23, 0.34), 1.0)
        haze((0.62, 0.48, 0.34)), sun(e, (1.0, 0.86, 0.62), d)
        sc.view_settings.exposure, st.amb.default_value = x, a * 1.4

    def night(x=0.75, a=3.0, e=1.6, d=(-0.62, 0.30, -0.62)):
        st.sky((0.075, 0.070, 0.100), (0.020, 0.019, 0.036), 1.0)
        haze((0.055, 0.052, 0.075)), sun(e, MOON, d)
        sc.view_settings.exposure, st.amb.default_value = x, a

    def key(k, q, e, side=0.7, up=0.7, dist=1.9, size=0.7, col=PALE):
        """A lamp beside the camera: side in radians (+ to the camera's right)."""
        q = V3(q)
        d = V3((cam.x - q.x, cam.y - q.y, 0)).normalized()
        s = V3((-d.y, d.x, 0))
        F(k, q + (d * C(side) + s * S(side)) * dist + V3((0, 0, up)), q, size, e, col)

    def inlight(e=60.0, col=(1.0, 0.76, 0.52), back=1.0):
        """What comes in at the two ends of the bridge."""
        e *= 7.0
        F(2, (0, 9.3, 2.2), (0, 2.0, 0.9), 2.4, e, col), F(3, (0, -9.3, 2.2), (0, -2.0, 1.1), 2.4, e * back, col)

    # ---- hands and people
    def own(L):
        """Hands in somebody's own frame, own right first: (wrist, fingers, palm)."""
        def put(X):
            R = X.to_3x3().normalized()
            return tuple(None if q is None else q if isinstance(q, Matrix) else B.grip(X @ V3(q[0]), (R @ V3(q[1])).normalized(), (R @ V3(q[2])).normalized()) for q in L)
        return put

    mir = lambda q: tuple((-p[0], p[1], p[2]) for p in q)    # noqa: E731
    both = lambda q: (q, mir(q))    # noqa: E731
    mix3 = lambda a, b, k: tuple(tuple(V3(p).lerp(V3(q), k)) for p, q in zip(a, b))    # noqa: E731
    face_ = lambda dx, dy: math.atan2(dx, -dy)    # noqa: E731
    HANG = both(((-0.250, -0.03, 0.80), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)))
    LAN = ((0.275, -0.165, 0.800), (-0.04, -0.62, -0.78), (0.02, 0.78, -0.62))      # my left hand with the lantern
    HIGH = ((0.250, -0.330, 1.120), (0.02, -0.92, 0.10), (0.0, -0.12, -0.99))
    BACK = ((-0.500, 0.130, 1.215), (-0.82, 0.52, 0.14), (0.22, 0.10, -0.95))       # over there, behind me
    CHEST = ((-0.110, -0.215, 1.050), (0.80, -0.22, 0.45), (0.25, 0.95, 0.0))
    CLUTCH = both(((-0.105, -0.235, 1.105), (0.62, -0.20, 0.74), (0.25, 0.95, -0.05)))

    def kid(p, x, y, turn=0.0, z=0.0, hands=HANG, signs=("rest", "rest"), how="stand", face=None, lean=0.0, **kw):
        for h, q in zip(p.g.hands, signs):
            h.sign(*(q if isinstance(q, tuple) else (q,)))
        kw.setdefault("hint", (0.55, 0.35, -0.60))
        dz = p.off if how == "sit" else -0.248 * p.k if how == "kneel" else 0.0
        X = tr((x, y, z + dz)) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)
        kw["hands"] = p.H_ = own(hands)(X)
        fc = dict(lids=1 - blink(0.0 if p is me else 1.3), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(face or {})
        getattr(p, dict(stand="stand", sit="sit", kneel="kneel")[how])(x, y, turn, z=z, face=fc, lean=lean, **kw)
        if how == "sit":                                        # the legs hang down
            for lg in p.g.legs:
                lg.location.z += z / p.k
        return X

    def walkers(dist, sway=1.0):
        """Hands of somebody who walks."""
        q = 0.10 * S(dist / 0.31 * G2) * sway
        return (((-0.250, -0.03 + q, 0.81), (0.05, -0.12 + q, -0.99), (0.98, 0.05, -0.05)), ((0.250, -0.03 - q, 0.81), (-0.05, -0.12 - q, -0.99), (-0.98, 0.05, -0.05)))

    def runners(dist, lamp=False):
        q = S(dist / 0.31 * G2)
        a, b = (((sd * 0.225, -0.10 - 0.15 * q * sd, 0.98 + 0.10 * q * sd), (-sd * 0.10, -0.80, 0.55), (-sd * 0.96, 0.10, -0.10)) for sd in (-1, 1))
        return (a, ((0.285, -0.20 - 0.05 * q, 0.92 + 0.03 * q), (0.05, -0.80, -0.55), (0.02, 0.55, -0.80))) if lamp else (a, b)

    def lamp(p, i=1, e=26.0, swing=0.0, to=None):
        """The lantern hangs under a hand."""
        W = p.H_[i]
        ln.set(tr(W @ V3((0, -0.030, 0.070))) @ rot(swing, 4, "X"), e, to)

    def ground(x, y):
        return float(M.hills(x, y))

    def troll(at=None, turn=0.0, **kw):
        kw.setdefault("lids", 1.0 - blink(2.1))
        kw["lids"] = min(kw["lids"], kw["lids"] * (1 - blink(2.1)) + 0.0)
        kw.setdefault("breath", S(1.8 * t))
        tl.M = tr(at if at is not None else M.TROLL) @ rot(turn, 4, "Z")
        if kw.get("hands") == "gag":                            # both hands over the mouth, wherever it is just now
            kw["hands"] = (None, None)
            tl.pose(tl.M, **kw)
            p, Y = tl.M.inverted() @ tl.mouth, rot(kw.get("yaw", 0.0), 3, "Z")
            kw["hands"] = tuple((p + Y @ V3(a), Y @ V3(b), Y @ V3(c)) for a, b, c in (((-0.300, -0.100, -0.075), (0.90, -0.06, 0.24), (0.06, 0.98, 0.0)), ((0.310, -0.190, -0.135), (-0.90, -0.06, 0.26), (-0.06, 0.98, 0.0))))
            kw["curls"], kw["elbow"] = (((0.16, 0.18, 0.20, 0.24), 0.2),) * 2, ((-0.75, 0.05, -0.35), (0.75, 0.05, -0.35))
        if "hands" in kw:
            kw["hands"] = tuple(q if q is None or isinstance(q, Matrix) else B.grip(V3(q[0]), V3(q[1]).normalized(), square(q[1], q[2])) for q in kw["hands"])
        tl.pose(tl.M, **kw)
        return tl.M

    def square(F_, n_):
        """The palm, made square to the fingers."""
        F_, n_ = V3(F_).normalized(), V3(n_)
        return (n_ - F_ * n_.dot(F_)).normalized()

    def world(M_, at, F_, n_):
        """A hand of the troll, given where it is in the world."""
        return M_.inverted() @ B.grip(V3(at), V3(F_).normalized(), V3(n_).normalized())

    GAG = (((-0.300, -0.820, 1.190), (0.90, -0.06, 0.24), (0.06, 0.98, 0.0)), ((0.310, -0.900, 1.130), (-0.90, -0.06, 0.26), (-0.06, 0.98, 0.0)))
    OPEN = ((0.10, 0.08, 0.10, 0.14), 0.15)
    SOFT = ((0.35, 0.40, 0.45, 0.50), 0.4)
    ONE_ = ((0.06, 1.30, 1.35, 1.40), 0.90)
    # somebody bigger: every step he takes on the planks above us
    gone_by = [(a, y) for a, y in STEPS if a <= t]
    last, gy = gone_by[-1] if gone_by else (-9.0, -9.5)
    nxt = next(((a, y) for a, y in STEPS if a > t), (999.0, gy))
    gy_ = gy + (nxt[1] - gy) * ease(t, nxt[0] - 0.55, nxt[0])
    thump = math.exp(-5.5 * (t - last)) * abs(C(17 * (t - last))) if gone_by else 0.0

    def big(y, s=IN, ph=0.0, **kw):
        """In the bridge, behind me."""
        kw.setdefault("neck", -0.55)
        kw.setdefault("lids", 0.0)
        g1.walk(tr((0, y, 0)) @ rot(PI, 4, "Z") @ Matrix.Scale(s, 4), ph, **kw)
        return g1.eye

    def peer(goat, eye, s=OUT, side=-1, pitch=1.18, roll=0.0, yaw=0.0, **kw):
        """A head comes down beside the bridge from above, nose first; one eye looks in. side -1: its own right eye."""
        R = rot(yaw, 4, "Z") @ rot(pitch, 4, "X") @ rot(roll, 4, "Y") @ Matrix.Scale(s, 4)
        goat.only(tr(V3(eye) - R @ V3((side * 0.047, -0.080, 0.013))) @ R, **kw)

    def eyeglow(e, at, k=1.0):
        tq.location, tq.data.energy = V3(at), e
        m["_bgeye"].default_value = k

    MK = (1.42, 4.62)                                           # where I kneel, under the bridge
    LG = (1.02, 3.86)                                           # where I put the lantern
    mz = ground(*MK)

    def underlight(x=0.85, e=26.0, a=3.4):
        """Under the bridge: my lantern, and a little of the night."""
        night(x, a, 1.4, (0.25, 0.62, -0.60))
        z = ground(*LG) + 0.285
        ln.set(tr((*LG, z)), e, (LG[0], LG[1] - 0.10, z - 0.05))
        F(0, (cam.x - 0.7, cam.y - 0.5, cam.z + 0.35), (0.55, 4.6, -1.55), 1.3, 20, AMBER), F(1, (-4.2, 2.4, -0.4), (0.0, 5.0, -1.6), 1.6, 34, MOON), F(4, (4.6, 2.6, 0.2), (1.2, 4.9, -1.5), 1.6, 26, MOON)

    def us(hands=CLUTCH, signs=("rest", "rest"), nod=0.0, yaw=-0.55, face=None, turn=-0.25, **kw):
        return kid(me, *MK, turn, mz, hands, signs, "kneel", dict(dict(gaze=(-0.25, 0.10)), **(face or {})), nod=nod, head=yaw, **kw)

    hero, wide = (0, 0, 1.2), 1.0
    # ================================================================ how we do it
    if w in ("hook", "across"):
        day = w == "across"
        (gold if day else dusk)((-0.62, 0.40, -0.44), 4.2 if day else 3.0, 0.60, 1.7)
        y = 3.55 + 0.80 * t if not day else 3.45 + 0.78 * u
        p = bro if day else me
        kid(p, 1.45, y, PI, 0.13 * abs(S(4.6 * u)) if day else 0.0, walkers(0.8 * u), step=0.8 * u, head=0.0 if day else -0.15, face=dict(smile=0.6 if day else 0.0))
        if day:                                                 # he has something to eat
            j = 0.5 + 0.5 * S(7 * t)
            q = B.grip(V3((-0.10, -0.92, 1.30)), V3((0.55, 0.10, 0.80)), V3((0.30, 0.92, 0.0)))
            up = (0.5 + 0.5 * S(1.5 * t)) * 0.10
            Mt = troll(turn=1.15, jaw=0.35 * j, brow=0.8, lids=1.0, gaze=(0.0, 0.25), hands=(((-0.62, -0.62, 0.90), (0.35, -0.60, 0.42), (0.25, 0.10, 0.95)), ((0.74, -0.42, 1.55 + up), (0.12, -0.10, 0.98), (-0.10, 0.98, 0.10))), curls=(SOFT, OPEN))
            sw.matrix_world = Mt @ tr((-0.52, -0.80, 0.98)) @ rot(0.5, 4, "Z") @ rot(1.1, 4, "X") @ Matrix.Scale(1.5, 4)

            m["_treye"].default_value = 0.10
            del q
        else:
            o = ease(t, T("troll1") - 0.05, T("troll1") + 0.35)
            troll(turn=1.15, lids=1.12 * o, gaze=(0.10 + 0.35 * ease(t, 1.4, 2.4), 0.45 * ease(t, 1.1, 1.7)), brow=0.3 * o, jaw=0.0)
            m["_treye"].default_value = 0.42
        F(0, (6.5, 5.4, 2.8), (1.4, 4.9, 1.1), 1.0, 230, PALE), F(4, (0.2, 4.9, 2.9), (0.6, 4.9, 0.6), 1.2, 60, AMBER), F(1, (5.6, 2.6, -1.2), (0.3, 4.9, -1.6), 1.4, 95 if day else 34, (1.0, 0.84, 0.62) if day else AMBER)
        fa.set(t + 3, (4.6, 4.6, -3.0), (-0.2, 0.25), -2.95)
        hero, wide = (1.0, 4.9, -0.6), 2.4
    elif w == "mouth":
        dusk((0.66, 0.52, -0.42), 4.0, 0.65, 1.8)
        y = -12.5 + 0.85 * u
        kid(me, 0.02, y, PI, ground(0.02, y), walkers(0.85 * u), step=0.85 * u)
        inlight(70), key(0, (0, -8.8, 2.4), 260, -0.5, 1.6, 5.0, 2.0, AMBER)
        fa.set(t, (0, -11.0, 0.0), (0.3, 0.2), 0.02)
        hero, wide = (0, -11.2, 1.0), 2.4
    elif w in ("middle", "now"):
        day = w == "now"
        (gold if day else dusk)((0.62, 0.62, -0.42), 4.0, 0.80, 2.4)
        s = 1.0 * min(u, 1.35) if not day else 0.95 * min(u, 1.55)
        y = (-1.35 if not day else -1.47) + s
        go = 1 - ease(u, 1.25, 1.5)
        kid(me, 0.0, y, PI, 0.0, walkers(s, go), step=s, face=dict(smile=0.55 if day else 0.0, gaze=(0.0, 0.05)), nod=-0.04 if day else 0.02)
        inlight(90 if day else 62), key(0, (0, 0, 1.1), 40 if day else 30, 0.6, 0.8, 2.2, 1.0)
        fa.set(t, (0.0, -10.5, 0.0), (0.3, 0.6), 0.02)
        hero, wide = me.h.head.matrix_world @ V3((0, -0.08, 0)), 2.0
    elif w in ("say", "say2", "sand"):
        day = w != "say"
        (gold if day else dusk)((0.62, 0.62, -0.42), 4.0, 0.80, 2.4)
        k = ease(t, T("somebody1") - 0.35, T("somebody1") + 0.10) if not day else ease(t, T("sand1") - 0.95, T("sand1") - 0.55) if w == "sand" else 0.0
        c = ease(t, T("behind1") - 0.2, T("behind1") + 0.3) if not day else 0.0
        hd = [mix3(HANG[0], BACK, k), HANG[1]]
        kid(me, 0.0, 0.0, PI, 0.0, hd, ("point" if k > 0.35 else "rest", "rest"), nod=0.02 - 0.05 * k, tilt=0.05 * k, head=-0.18 * k * (1 - c),
            face=dict(smile=(0.65 if day else 0.0), jaw=lips("a2", "dont1") if not day else lips("i1", "dont4"), gaze=(-0.35 * c, 0.0), lids=(1.0 + 0.12 * c) * (1 - blink())))
        if w == "sand":                                         # and there he comes
            s = 1.55 * min(u, 2.05)
            H_ = (((-0.095, -0.300, 1.120), (0.55, -0.55, 0.62), (0.62, 0.30, 0.72)), ((0.095, -0.300, 1.120), (-0.55, -0.55, 0.62), (-0.62, 0.30, 0.72)))
            X = kid(bro, 0.56, -4.55 + s, PI - 0.06, 0.03 * abs(S(s / 0.31 * G2)) * (u < 2.05), H_, ("open", "open"), step=s, face=dict(smile=0.85, lids=1.05 * (1 - blink(1.3))), nod=-0.10)
            sw.matrix_world = X @ tr((0, -0.395, 1.215)) @ rot(0.95, 4, "X") @ Matrix.Scale(1.55, 4)
        inlight(90 if day else 62), key(0, (0, 0, 1.1), 40 if day else 30, 0.6, 0.8, 2.0, 1.0)
        if w == "sand":
            F(1, (0.9, 0.0, 1.7), (0.56, -1.6, 0.8), 0.7, 26, PALE)
        fa.set(t, (0.0, -10.5, 0.0), (0.3, 0.6), 0.02)
        hero, wide = me.h.head.matrix_world @ V3((0, -0.08, 0)), 1.6 if w != "sand" else 2.6
    elif w == "lets":
        dusk((-0.70, 0.40, -0.40), 3.4, 0.85, 2.4)
        y = 4.85 + 0.66 * u
        kid(me, 0.95, y, PI, 0.0, walkers(0.66 * u), step=0.66 * u, head=0.55 * ease(u, 0.0, 0.3) * (1 - ease(t, T("lets1") + 1.1, T("lets1") + 1.5)), face=dict(gaze=(0.35, 0.0)))
        Mt = troll((3.35, 4.60, -1.95), -G2, lids=1.0)
        a = ease(t, T("lets1") - 0.12, T("lets1") + 0.14)      # go on, go on
        b = ease(t, T("lets1") + 1.35, T("lets1") + 1.75)
        fl = 0.45 * S(9.0 * (t - T("lets1"))) * a * (1 - b)
        P0 = V3((2.26, 4.62, 0.835)).lerp(V3((2.26, 4.62, 0.93)), a * (1 - b)) + V3((0.25, 0, -0.75)) * b
        Fh = V3((-0.90, 0.06, -0.34)).lerp(V3((-0.42, 0.10 + 1.1 * fl, 0.86)), a * (1 - b))
        nh = V3((-0.34, 0.0, -0.92)).lerp(V3((-0.30, 0.95, 0.10)), a * (1 - b))
        nh = (nh - Fh * nh.dot(Fh) / Fh.length_squared).normalized()
        hd = (world(Mt, P0, Fh, nh), None)
        k_ = a * (1 - b)
        tl.pose(Mt, hands=hd, curls=(((0.55 - 0.40 * k_, 0.60 - 0.42 * k_, 0.62 - 0.42 * k_, 0.66 - 0.40 * k_), 0.35 - 0.1 * k_), SOFT), elbow=((0.5, 0.1, -0.9), (0.55, -0.10, -0.55)))
        inlight(60), F(0, (-0.5, 3.6, 2.3), (2.2, 4.8, 1.0), 0.9, 70, PALE), F(1, (4.4, 3.4, 2.3), (2.4, 4.7, 0.9), 0.9, 110, AMBER)
        hero, wide = (2.1, 4.8, 1.0), 2.2
    elif w == "never":
        dusk((-0.50, -0.70, -0.36), 3.4, 0.80, 2.2)
        y = 5.90 + 0.95 * u
        q = ease(t, T("turn1") + 0.02, T("turn1") + 0.30) - ease(t, T("turn1") + 0.52, T("turn1") + 0.72)      # nearly
        kid(me, 0.05, y, PI, 0.0, walkers(0.95 * u), step=0.95 * u, head=0.75 * q)
        inlight(56), F(0, (-0.4, 5.4, 1.5), (0.0, 8.4, 2.9), 1.2, 30, AMBER)
        hero, wide = (0, 8.3, 2.7), 2.6
    elif w in ("mom", "gpa", "old1", "old2"):                   # and all the time he comes nearer, a little with every one of us
        dusk((0.62, 0.62, -0.42), 2.6, 0.80, 2.2)
        p = dict(mom=mom, gpa=gpa, old1=old1, old2=old2)[w]
        k = ease(u, 0.10, 0.40)
        kid(p, 0.0, 0.0, PI, 0.0, [mix3(HANG[0], BACK, 0.35 + 0.65 * k), HANG[1]], ("point", "rest"), nod=-0.02, tilt=0.05, head=-0.15, face=dict(jaw=0.42 * max(0.0, S(9.5 * u + 0.4)) * (u < 1.25), smile=0.0, lids=1 - 0.0 * u))
        far = dict(mom=(-19.0, 7.0), gpa=(-33.0, 8.0), old1=(-52.0, 8.0)).get(w)
        if far:
            y, s = far
            g1.only(tr((2.2 if w == "mom" else 3.4 if w == "gpa" else 5.2, y, 2.3 if w == "mom" else 3.2 if w == "gpa" else 4.4)) @ rot(PI, 4, "Z") @ rot(0.35, 4, "X") @ Matrix.Scale(s, 4), lids=0.0)
            m["_bgeye"].default_value = 1.4
        inlight(56), key(0, (0, 0, 1.1), 30, 0.6, 0.8, 2.2, 1.0)
        fa.set(t, (0.0, -10.5, 0.0), (0.3, 0.6), 0.02)
        hero, wide = p.h.head.matrix_world @ V3((0, -0.08, 0)), 2.4
    elif w == "ever":
        dusk((0.62, 0.62, -0.42), 2.6, 0.80, 2.2)
        inlight(56)
        fa.set(t, (0.0, -6.5, 0.0), (0.2, 1.5), 0.02)
        hero, wide = (0, -5.0, 0.5), 2.4
    # ================================================================ last night
    elif w == "night":
        night()
        kid(me, 0.0, 0.0, PI, 0.0, (mix3(HANG[0], CHEST, 0.0), LAN), ("rest", "fist"), nod=0.02, face=dict(jaw=lips("o1", "night1"), gaze=(0.10 * S(1.3 * t), 0.02)))
        lamp(me, 1, 24, 0.10 * S(2.2 * t))
        inlight(14, MOON), key(0, (0, 0, 1.15), 30, -0.35, 0.5, 1.9, 0.9, AMBER)
        hero, wide = me.h.head.matrix_world @ V3((0, -0.08, 0)), 1.6
    elif w == "step":
        night(0.85)
        ph = 0.25 + 0.5 * ease(t, 26.45, 26.94) + 0.5 * ease(t, 27.12, 27.62)
        y = -9.35 + 0.75 * ease(t, 26.45, 27.0) + 1.05 * ease(t, 27.12, 27.72)
        big(y, IN, ph, lids=1.0)
        m["_bgeye"].default_value = 0.5
        sg = max((0.055 * math.exp(-4.5 * (t - a)) * abs(C(15 * (t - a))) + 0.012 for a, _ in STEPS[:2] if t >= a), default=0.0)
        br.sag(gy, sg, 1.1)
        pu.set(t - 26.94 if t >= 26.94 else None, (0.1, -8.1, 0.0), 1.0)
        inlight(24, MOON, 2.0), F(0, (1.2, -5.0, 1.8), (0.0, -8.4, 0.8), 1.0, 26, AMBER), F(1, (0.0, -11.0, 1.4), (0.0, -8.0, 0.8), 1.5, 40, MOON)
        eyeglow(6, (0, y + 1.3, 0.95), 0.5)
        hero, wide = (0, -8.2, 0.5), 2.2
    elif w in ("behind", "ask1", "ask1b"):
        night(0.80)
        o = ease(t, T("behind2") + 0.10, T("behind2") + 0.75)
        q = ease(t, T("behind2") - 0.1, T("behind2") + 0.3)
        y = -5.6 + 1.5 * ease(t, 28.45, 29.10)
        big(y, IN, 0.0 + 0.5 * ease(t, 28.45, 29.10), lids=1 - o, pitch=0.10, breath=S(1.6 * t))
        kid(me, 0.0, 0.0, PI, 0.0, (mix3(HANG[0], CHEST, q), LAN), ("rest", "fist"), nod=-0.02, face=dict(lids=(1.0 + 0.22 * q) * (1 - blink()) if w == "behind" else 1.2, gaze=(-0.75 * q * (0.6 + 0.4 * S(2.5 * t)), 0.10 * q), jaw=0.10 * q))
        lamp(me, 1, 24, 0.06 * S(2.2 * t))
        br.sag(gy, 0.030 * thump, 1.1)
        inlight(14, MOON), key(0, (0, 0, 1.15), 30, -0.35, 0.5, 1.9, 0.9, AMBER), F(1, (1.5, -2.6, 0.6), (0, y + 1.2, 2.2), 0.9, 16, AMBER)
        eyeglow(24 * o, (0.0, y + 2.2, 2.35), 1.6 * o)
        hero, wide = (0, -0.6, 1.4), 2.8
    # ================================================================ run
    elif w in ("ran", "forty"):
        night(0.80)
        v = 3.25
        y = (0.2 if w == "ran" else 3.85) + v * u * (0.6 + 0.4 * min(1.0, u / 0.5)) if w == "ran" else 3.85 + 2.32 * u
        d = y * 1.0
        kid(me, -0.38, y, PI, 0.045 * abs(S(d / 0.44 * G2)), runners(d * 0.70, True), ("fist", "fist"), step=d * 0.70, lean=0.16, hint=(0.18, 0.80, -0.55), nod=-0.12, face=dict(lids=1.15 * (1 - blink()), jaw=0.35, gaze=(0.0, 0.05)))
        lamp(me, 1, 24, 0.35 * S(d * 5))
        if w == "ran":
            big(-4.1, IN, 0.0, pitch=0.10)
            eyeglow(22, (0.0, -2.0, 2.3), 1.6)
        inlight(14, MOON), key(0, (-0.38, y, 1.1), 30, -0.35, 0.5, 2.0, 0.9, AMBER)
        hero, wide = (-0.38, y, 1.1 if w == "ran" else 0.5), 1.8
    elif w == "one":
        night(0.95, 3.6, 2.0, (0.35, -0.45, -0.60))
        L = T("one1") + 0.16
        y = 7.35 + 2.3 * min(u, 0.70) * (1 - 0.35 * min(u, 0.70))
        back = 0.55 * ease(t, L + 0.05, L + 0.55)
        d = y
        run_ = t < L - 0.02
        kid(me, -0.40, y - back, PI, 0.0, runners(d * 0.7, True) if run_ else (((-0.40, -0.10, 1.12), (-0.65, -0.55, 0.52), (0.35, -0.75, -0.50)), LAN), ("fist" if run_ else "open", "fist"), step=d * 0.7 if run_ else 0.0, lean=0.14 if run_ else -0.10 * ease(t, L, L + 0.2), hint=(0.18, 0.80, -0.55) if run_ else (0.55, 0.35, -0.60), nod=-0.25 * ease(t, L + 0.3, L + 0.9))
        lamp(me, 1, 24, 0.2 * S(5 * t) * (1 if run_ else 0.4))
        z = 5.2 * (1 - ease(t, L - 0.34, L + 0.02)) ** 1.0
        gz = ground(0.0, 12.0)
        g1.walk(tr((1.262, 14.35, gz + z)) @ Matrix.Scale(OUT, 4), 0.25, 0.0, 0.0, lids=1.0)
        pu.set(t - L if t >= L else None, (0.35, 11.9, gz), 2.6)
        inlight(18, MOON), F(0, (-2.6, 9.6, 2.6), (0.0, 12.0, 1.0), 1.2, 150, MOON), F(1, (0.6, y - 1.6, 1.9), (0, y, 1.0), 0.7, 12, AMBER)
        hero, wide = (0, 11.0, 1.0), 2.8
    elif w == "got1":
        night(0.95, 3.4, 2.0, (0.35, -0.45, -0.60))
        a = ease(u, 0.0, 1.15)
        kid(me, -0.44, 8.05 - 0.30 * ease(u, 0.2, 1.0), PI, 0.0, (((-0.40, -0.10, 1.12), (-0.65, -0.55, 0.52), (0.35, -0.75, -0.50)), LAN), ("open", "fist"), lean=-0.10, nod=-0.25)
        lamp(me, 1, 24)
        g1.only(tr((0.42, 11.9, 8.6 - 5.55 * a)) @ rot(0.62 + 0.10 * a, 4, "X") @ Matrix.Scale(OUT, 4), lids=0.35 * (1 - ease(u, 0.8, 1.3)), ears=(0.2, 0.2), jaw=0.10 * a)
        inlight(14, MOON), F(0, (-1.2, 8.6, 1.0), (0.0, 11.4, 2.0), 1.2, 60, AMBER), F(1, (0.6, 6.5, 1.9), (0, 8.0, 1.0), 0.7, 10, AMBER), F(4, (1.4, 8.8, 0.6), (0.0, 11.4, 2.2), 1.2, 44, MOON)
        eyeglow(90 * a, (0.4, 9.9, 2.2), 0.9)
        hero, wide = (0, 10.4, 1.9), 2.4
    # ================================================================ under the bridge
    elif w == "climb":
        night(0.95, 3.6, 2.2, (-0.60, 0.40, -0.55))
        k = ease(t, T("climbed1") + 0.28, T("climbed1") + 0.86)
        x, z = 2.20 + 0.42 * ease(k, 0.0, 0.5), 0.72 - 0.365 - 2.35 * k * k
        arm = (((-0.215, 0.030, 0.660), (-0.05, -0.90, -0.30), (0.0, 0.30, -0.95)), HIGH)
        arm = (mix3(arm[0], ((-0.36, -0.10, 1.30), (-0.45, -0.30, 0.85), (0.10, -0.94, -0.30)), k), arm[1])
        kid(me, x, 4.92, G2, z, arm, ("open", "fist"), "sit", nod=0.32 - 0.1 * k, face=dict(gaze=(0.0, -0.4), lids=1.05))
        lamp(me, 1, 26, 0.25 * k)
        F(0, (5.6, 5.6, 2.6), (2.3, 4.9, 0.8), 1.0, 70, MOON), F(1, (5.2, 2.6, 0.2), (2.2, 4.9, 0.9), 1.0, 34, AMBER)
        fa.set(t, (4.4, 4.6, -3.0), (-0.2, 0.25), -2.95)
        hero, wide = (2.4, 4.9, 0.9), 2.0
    elif w == "hid":
        a = ease(t, T("hid1") - 0.30, T("hid1") + 0.75)
        k = ease(t, T("hid1") + 0.70, T("hid1") + 1.05)
        underlight(1.45, 26.0 * (k > 0.55), 5.4)
        troll(lids=0.0, breath=0.6 * S(1.8 * t), duck=0.6)
        x, y = 3.55 + (MK[0] - 3.55) * a, 4.05 + (MK[1] - 4.05) * a
        if k < 0.55:
            s = 2.2 * a
            kid(me, x, y, face_(-0.9, 0.05) * (1 - k) - 0.25 * k, ground(x, y), (((-0.20, -0.32, 0.98), (0.10, -0.95, 0.25), (0.30, -0.10, -0.95)), HIGH), ("open", "fist"), step=s * 1.4, lean=0.20, nod=0.05, face=dict(lids=1.1))
            lamp(me, 1, 26)
        else:
            us(CLUTCH, nod=0.0, yaw=0.45, face=dict(gaze=(0.4, 0.2), lids=1.1))
        br.sag(gy, 0.020 * thump, 1.1), du.set(t, last, gy, w=0.9)
        eyeglow(1200, (0.0, gy_, 1.5), 1.0)
        hero, wide = (0.9, 4.5, -1.8), 2.6
    elif w == "next":
        underlight()
        o = ease(t, T("next1") + 0.02, T("next1") + 0.22)
        q = ease(t, T("next1") + 0.75, T("next1") + 1.25)
        troll(lids=1.18 * o, yaw=0.55 * ease(t, T("next1") + 0.45, T("next1") + 0.95), gaze=(0.45 * q, 0.0), duck=0.6, brow=0.7 * o, jaw=0.0)
        us(CLUTCH, nod=-0.02 - 0.08 * q, yaw=0.45 - 1.05 * q, face=dict(gaze=(0.4 - 0.8 * q, 0.2), lids=1.1 + 0.15 * q, jaw=0.45 * ease(t, T("next1") + 1.25, T("next1") + 1.45)))
        m["_treye"].default_value = 0.20
        br.sag(gy, 0.020 * thump, 1.1), du.set(t, last, gy, w=0.9)
        eyeglow(1200, (0.0, gy_, 1.5), 1.0)
        hero, wide = (0.8, 4.35, -1.55), 2.2
    elif w in ("hiding", "yousaid", "all", "where", "stopped", "above"):
        underlight()
        m["_treye"].default_value = 0.14
        br.sag(gy, 0.020 * thump, 1.1), du.set(t, last, gy, w=0.9)
        eyeglow(1800, (0.0, gy_, 1.5), 1.0)
        if w == "hiding":
            sh = 0.012 * S(31 * t)
            troll(yaw=0.10, gaze=(0.10, 0.75), lids=1.22, duck=1.0, shake=sh, brow=1.0, hands="gag")
            us(CLUTCH, yaw=-0.62, face=dict(gaze=(-0.4, 0.2), lids=1.05))
            hero = (0.3, 4.2, -1.4)
        elif w == "yousaid":
            k = ease(u, 0.05, 0.40)
            H1 = mix3(GAG[1], ((0.46, -0.86, 1.04), (0.78, -0.50, 0.20), (0.45, 0.35, -0.80)), k)
            H0 = mix3(GAG[0], ((-0.60, -0.66, 0.80), (0.10, -0.90, -0.42), (-0.10, 0.40, -0.90)), k)
            troll(yaw=0.42 * k + 0.1, gaze=(0.55 * k, 0.0), lids=1.0, duck=0.7 - 0.3 * k, brow=0.9, jaw=1.15 * lips("v1"), hands=(H0, H1), curls=(SOFT, (tuple(a + (b - a) * k for a, b in zip((0.25, 0.28, 0.32, 0.36), ONE_[0])), 0.3 + 0.6 * k)))
            us(CLUTCH, yaw=-0.70, face=dict(gaze=(-0.4, 0.2)))
            hero = (0.3, 4.1, -1.35)
        elif w == "all":
            k = ease(t, T("two1") + 0.1, T("two1") + 0.9)
            nd = 0.10 * S(3.1 * t) * k
            H0 = mix3(((-1.02, 0.42, 1.20), (-0.55, 0.80, 0.10), (0.30, 0.20, -0.93)), ((-0.66, -0.68, 0.98), (-0.45, -0.62, 0.62), (0.45, -0.55, 0.70)), k)
            troll(yaw=-0.55 * (1 - k) + 0.40 * k, gaze=(-0.5 + 1.0 * k, 0.05), lids=0.92, nod=nd, duck=0.3, brow=0.7, jaw=1.15 * lips("v2"), hands=(H0, None), curls=((tuple(a + (b - a) * k for a, b in zip(ONE_[0], OPEN[0])), 0.9 - 0.7 * k), SOFT), elbow=((-0.75, 0.05, -0.35), (0.55, -0.10, -0.55)))
            us(CLUTCH, yaw=-0.60, face=dict(gaze=(-0.4, 0.2)))
            F(4, (-0.9, 3.4, -1.0), (-1.4, 6.3, -1.7), 1.0, 34, AMBER)
            hero = V3((-1.6, 6.2, -1.7)).lerp(V3((0.25, 4.2, -1.4)), k)
        else:
            k = ease(t, T("come1") - 0.35, T("come1") + 0.30) if w == "where" else 1.0
            ja = 1.15 * lips("v2") if w == "where" else 0.0
            shut = ease(t, T("above1") + 0.05, T("above1") + 0.35) if w == "above" else 0.0
            troll(yaw=0.42 * (1 - k), nod=-0.42 * k, gaze=(0.45 * (1 - k), 0.38 * k), lids=1.15 - 0.35 * (1 - k) - 1.0 * shut, duck=0.25 + 0.6 * shut, brow=0.8 + 0.2 * k, jaw=ja, hands="gag" if w == "above" else (None, None))
            q = ease(t, T("come1") - 0.05, T("come1") + 0.50) if w == "where" else 1.0
            us(CLUTCH, nod=-0.40 * q, yaw=-0.60 * (1 - q), face=dict(gaze=(-0.4 * (1 - q), 0.2 + 0.5 * q), lids=1.05 + 0.1 * q, jaw=0.2 * q))
            hero = (0.8, 4.35, -1.5) if w != "stopped" else (0.05, 4.4, -0.6)
        wide = 2.2
    # ================================================================ he looks
    elif w in ("who", "myb", "ask2", "ask2b", "take2", "palm", "dont3", "smaller", "got2"):
        underlight(0.90, 22, 3.2)
        a = ease(u, 0.0, 0.95) if w == "who" else 1.0
        bl = max(0.0, 1 - abs(((t + 0.7) % 2.7) - 1.3) / 0.10) if w not in ("ask2", "ask2b") else 0.0
        mj = lips("v3")
        puz = ease(t, T("smaller1") + 0.25, T("smaller1") + 0.75)
        eye = V3(HEAD2) + V3((0, 0, 4.6 * (1 - a) + 0.015 * S(1.7 * t)))
        peer(g1, eye, roll=0.16 * puz, lids=bl, jaw=0.9 * mj, ears=(0.1, 0.1))
        g1.eyes[0].matrix_world = g1.eyes[0].matrix_world @ rot(0.14 * S(1.1 * t), 4, "Z")
        F(2, (3.0, 1.1, 0.8), HEAD2, 1.3, 85, MOON), F(3, (2.4, 1.6, -2.4), HEAD2, 0.9, 26, AMBER)
        eyeglow(46 * a, (3.05, 2.9, -1.5), 0.72)
        F(4, (0, 0, 0), (0, 0, 1), 1.0, 0.0)
        ELB = ((-0.75, 0.05, -0.35), (0.75, 0.05, -0.35))
        TW = -0.93                                              # I turn to him
        look_ = dict(turn=0.55, yaw=0.38)
        if w in ("who", "myb", "ask2", "ask2b"):
            troll(yaw=0.75, gaze=(0.6, 0.0), lids=1.2, duck=1.0, shake=0.010 * S(31 * t), brow=1.0, hands="gag", elbow=ELB)
            us(CLUTCH, face=dict(gaze=(0.35, 0.0), lids=1.2, jaw=0.15), **look_)
            hero = (0.9, 4.4, -1.5) if w != "myb" else (3.3, 2.7, -1.45)
        elif w == "take2":
            q = ease(t, T("take2") - 0.75, T("take2") - 0.35)
            no = ease(t, T("take2") + 0.25, T("take2") + 0.5)
            us(mirrored(CHEST, q, mix3, both, HANG), ("open", "open"), face=dict(gaze=(0.3, 0.0), lids=1.1, jaw=lips("w2", "take2")), **look_)
            wv = 0.10 * S(13 * t) * no
            H = both(((-0.420, -0.850, 1.080), (0.10, -0.25, 0.96), (0.05, -0.96, -0.26)))
            H = tuple(((p[0] + wv, p[1], p[2]), F_, n_) for p, F_, n_ in H)
            troll(yaw=0.45 + 0.35 * S(11 * t) * no, gaze=(0.5, 0.0), lids=1.2, duck=0.7, brow=1.0, jaw=0.25 * no, hands=H if no > 0.02 else "gag", curls=(OPEN, OPEN), elbow=ELB)
            hero = (0.9, 4.3, -1.5)
        elif w == "palm":
            q = ease(t, T("bigger2") + 0.10, T("bigger2") + 0.45)
            H = both(((-0.420, -0.850, 1.080), (0.10, -0.25, 0.96), (0.05, -0.96, -0.26)))
            FACE = ((-0.150, -1.020, 1.420), (0.88, -0.02, 0.36), (0.02, 0.99, 0.0))
            troll(yaw=0.45 * (1 - q), nod=0.34 * q, gaze=(0.5 * (1 - q), 0.0), lids=1.2 * (1 - q) + 0.05, duck=0.5, brow=-0.4 * q + 0.6, jaw=0.15 * (1 - q), hands=(mix3(H[0], FACE, q), mix3(H[1], ((0.60, -0.64, 0.80), (-0.10, -0.90, -0.42), (0.10, 0.40, -0.90)), q)), curls=(((0.12, 0.10, 0.12, 0.16), 0.2), SOFT), elbow=ELB)
            us(mirrored(CHEST, 1.0, mix3, both, HANG), ("open", "open"), face=dict(gaze=(0.3, 0.0), lids=1.05, jaw=lips("w2", "take2"), smile=0.3), **look_)
            hero = (0.4, 4.15, -1.35)
        elif w == "dont3":
            q = ease(t, T("dont3") - 0.75, T("dont3") - 0.35)
            us(mirrored(CHEST, q, mix3, both, HANG), ("open", "open"), face=dict(gaze=(0.3, 0.0), lids=1.1, jaw=lips("g1", "dont3")), **look_)
            troll(yaw=0.62, gaze=(0.5, 0.0), lids=1.1, duck=0.8, brow=1.0, hands="gag", elbow=ELB)
            hero = (2.2, 3.6, -1.5)
        elif w == "smaller":
            us(CLUTCH, face=dict(gaze=(0.3, 0.0), lids=1.1, jaw=lips("g1", "dont3")), **look_)
            m["_bgeye"].default_value = 0.72 * (1 - 0.45 * puz * (0.5 + 0.5 * S(9 * t)))
            hero = (3.3, 2.7, -1.45)
        else:                                                   # got2: one on each side
            q = ease(u, 0.05, 0.75)
            EYE2 = V3((6.3, 6.4, 0.55))
            peer(g2, EYE2 + V3((0, 0, 7.0 * (1 - q))), 24.0, yaw=0.55, lids=0.0)
            us(HUG(), ("rest", "rest"), turn=-0.62, yaw=0.20, face=dict(gaze=(-0.3 + 0.6 * S(5 * t), 0.0), lids=1.25, jaw=0.4), tilt=-0.18)
            troll(yaw=0.12 + 0.35 * S(5 * t), gaze=(0.5 * S(5 * t), 0.0), lids=1.25, duck=0.9, shake=0.012 * S(31 * t), brow=1.0, jaw=0.35, hands=(((-0.36, -0.74, 0.98), (0.80, -0.30, 0.20), (0.30, 0.95, 0.0)), ((0.86, -0.62, 1.00), (0.55, -0.72, -0.10), (0.55, 0.60, -0.35))), curls=(SOFT, SOFT), elbow=((-0.75, 0.05, -0.35), (0.85, 0.15, -0.10)))
            F(2, (3.0, 1.1, 0.8), HEAD2, 1.3, 85, MOON), F(3, (4.4, 3.4, 1.6), EYE2, 1.6, 260, MOON)
            eyeglow(60, (3.0, 3.2, -1.3), 0.72)
            hero, wide = (1.6, 4.0, -1.5), 3.6
        wide = max(wide, 2.2)
    elif w == "two2":
        night(1.05, 4.0, 2.4, (0.70, 0.35, -0.50))
        q = ease(t, T("then1") + 0.10, T("two2") + 0.15)
        g1.walk(tr((8.4, 0.6, -3.0)) @ rot(-G2, 4, "Z") @ Matrix.Scale(OUT, 4), 0.0, 0.0, 0.0, neck=-0.6, pitch=0.25, lids=0.0)
        g2.walk(tr((25.0, 2.4, -6.0 - 14.0 * (1 - q))) @ rot(-1.50, 4, "Z") @ Matrix.Scale(30.0, 4), 0.0, 0.0, 0.0, neck=-0.3, pitch=0.35, lids=0.0)
        m["_bgeye"].default_value = 3.0
        ln.set(tr((*LG, ground(*LG) + 0.285)), 60, (LG[0], LG[1] - 0.1, ground(*LG) + 0.25))
        F(0, (-9.0, -7.0, 6.0), (-2.0, 1.0, 1.0), 3.0, 420, MOON), F(1, (-1.0, -7.0, 15.0), (10.0, 0.6, 9.0), 4.0, 2400, MOON)
        troll(lids=1.2, brow=1.0, yaw=0.6), us(CLUTCH, turn=0.6, yaw=0.3)
        hero, wide = (0, 0, 2.0), 4.0
    # ================================================================ smaller
    elif w == "quieter":
        night(0.90)
        n, k = 0.0, 0.0
        BEAT = [T("g2-0.20") + 0.42 * i for i in range(7)]
        for i, a in enumerate(BEAT):
            k += ease(t, a, a + 0.34) / 7
        s = IN * (0.45 / IN) ** min(1.0, k * 1.02)
        y = -3.0 + 4.1 * k
        nq = -0.55 * (1 - k)
        g1.walk(tr((0, y, 0)) @ rot(PI, 4, "Z") @ Matrix.Scale(s, 4), 3.5 * k, neck=nq, pitch=0.12 * (1 - k), lids=0.0)
        last_ = max([a + 0.34 for a in BEAT if a + 0.34 <= t], default=-9)
        br.sag(y, 0.050 * (s / IN) * math.exp(-6 * (t - last_)), 1.0)
        inlight(14, MOON), key(0, (0, y + 0.4 * s, 0.8 * s), 26 + 60 * (s / IN), -0.5, 0.5 * s, 1.0 + 0.9 * s, 0.7, AMBER), key(1, (0, y, 0.5 * s), 20 + 40 * (s / IN), 0.8, 0.4 * s, 1.1 + 0.9 * s, 0.7, MOON)
        eyeglow(24 * (s / IN) ** 2, g1.eye + V3((0, 0.5 * s, 0)), 0.9)
        hero, wide = (0, y + 0.3 * s, 0.7 * s), 2.4
        del n
    elif w == "trip":
        night(0.80)
        s = 0.62 * u
        g1.walk(tr((0.03, 4.10 + 0.55 * u, 0)) @ rot(PI - 0.12, 4, "Z") @ Matrix.Scale(0.45, 4), 2.35 * u, 0.085, 0.10, neck=0.25, yaw=0.10 * S(2 * t), lids=0.0)
        inlight(12, MOON), F(0, (0.80, 5.15 + 0.55 * u, 0.66), (0.0, 4.5 + 0.55 * u, 0.40), 0.35, 11, AMBER), F(1, (-0.75, 5.0 + 0.55 * u, 0.8), (0.0, 4.5 + 0.55 * u, 0.4), 0.4, 9, MOON)
        eyeglow(0.6, g1.eye + V3((0, 0.25, 0.05)), 0.6)
        hero, wide = (0.03, 4.4 + 0.55 * u, 0.2), 1.6
        del s
    elif w == "looked":
        night(0.85, 3.6, 2.2, (-0.60, 0.40, -0.55))
        q = ease(t, T("looked1") - 0.10, T("looked1") + 0.45)
        b = ease(t, T("edge1") + 0.10, T("edge1") + 0.40) - ease(t, T("edge1") + 0.70, T("edge1") + 1.0)
        g1.pose(tr((2.135, 4.92, 0.72)) @ rot(G2, 4, "Z") @ Matrix.Scale(0.45, 4), neck=-1.0 * q, pitch=0.75 * q, roll=0.30 * b, lids=max(0.0, 1 - abs(t - T("edge1") - 0.05) / 0.09), ears=(0.4 * b, -0.3 * b), jaw=0.0)
        F(0, (3.05, 4.55, 1.45), (2.15, 4.92, 1.08), 0.35, 11, AMBER), F(1, (3.0, 5.45, 1.35), (2.15, 4.92, 1.05), 0.35, 9, MOON), F(3, (0.6, 4.9, 1.6), (2.2, 4.9, 1.0), 0.8, 14, AMBER), F(4, (6.0, 3.0, 1.5), (2.2, 4.9, 0.7), 1.2, 40, MOON)
        eyeglow(1.2, (2.85, 4.9, 0.95), 0.6)
        hero, wide = (2.45, 4.9, 1.02), 1.5
    elif w == "react":
        night(1.0, 3.6, 2.2, (-0.40, 0.20, -0.75))
        q = ease(t, T("h1") - 1.05, T("h1") - 0.65)
        zt, zm = ground(4.75, 5.00), ground(4.62, 3.86)
        Mt = troll((4.75, 5.00, zt), -1.45, nod=-0.42, yaw=0.10 - 0.40 * q, gaze=(-0.1 - 0.45 * q, 0.45 * (1 - q)), lids=1.25, brow=0.9, jaw=0.32 * (1 - q), duck=0.0)
        kid(me, 4.62, 3.86, -1.75, zm, (HANG[0], LAN), ("rest", "fist"), nod=-0.52, head=0.0 + 0.35 * q, face=dict(lids=1.15 * (1 - blink()), jaw=0.32 * (1 - q), gaze=(0.45 * q, 0.35 * (1 - q)), smile=0.2 * q))
        lamp(me, 1, 10)
        F(0, (2.9, 4.0, 0.6), (4.6, 4.5, -1.5), 0.9, 52, AMBER), F(1, (5.6, 2.6, 0.6), (4.6, 4.6, -1.6), 1.2, 60, MOON)
        hero, wide = (4.4, 4.4, -1.4), 2.6
        del Mt
    elif w == "only":
        night(1.0, 3.6, 2.6, (0.55, 0.45, -0.60))
        x, y = M.PRINTS[0]
        g1.walk(tr((x, y + 0.03, ground(x, y) - 0.205)) @ rot(0.75, 4, "Z") @ Matrix.Scale(0.45, 4), 0.0, 0.0, 0.0, neck=0.35 * ease(t, T("only1"), T("only1") + 0.5), yaw=0.45 * S(1.7 * u + 0.6), pitch=0.10, lids=blink(0.4), ears=(0.25 * S(5 * t), 0.0))
        F(0, (0.9, -14.3, 1.5), (x, y, 0.1), 0.8, 66, AMBER), F(4, (x + 0.55, y - 1.0, 0.75), (x, y, 0.25), 0.35, 7, PALE), F(1, (-2.8, -11.6, 1.9), (x, y, 0.2), 0.8, 120, MOON)
        eyeglow(0.8, (x + 0.35, y - 0.40, 0.35), 0.6)
        fa.set(t, (0, -12.0, 0.0), (0.2, 0.2), 0.02)
        hero, wide = (x, y, 0.15), 1.8
    # ================================================================ hungry
    elif w in ("eaten", "because"):
        underlight(0.95, 26, 3.6)
        m["_treye"].default_value = 0.10
        br.sag()
        up = ease(t, T("eaten1") - 0.75, T("eaten1") + 0.05)
        BW = V3((0.0, -0.900, 0.800))
        H = both(((-0.265, -0.770, 0.800 - 0.012), (0.72, -0.58, -0.08), (0.10, 0.02, 0.99)))
        if w == "eaten":
            tip = 0.62 * up
            Mt = troll(yaw=0.10, nod=0.20 - 0.16 * up, gaze=(0.25 * up, -0.55 * (1 - up)), lids=0.92, brow=0.8, duck=0.2, jaw=0.10, hands=H, curls=(((0.50, 0.55, 0.60, 0.65), 0.3),) * 2, elbow=((-0.75, 0.05, -0.35), (0.75, 0.05, -0.35)))
            bo.matrix_world = Mt @ tr(BW) @ tr((0, 0.0, 0.06)) @ rot(tip, 4, "X") @ tr((0, 0, -0.06)) @ Matrix.Scale(1.25, 4)
            us(CLUTCH, yaw=-0.55, face=dict(gaze=(-0.4, -0.1)))
            F(4, (1.0, 2.7, -0.7), Mt @ BW, 0.5, 12, PALE)
            hero, wide = Mt @ BW, 2.0
        else:
            q = ease(t, T("because1") + 0.55, T("because1") + 1.05)
            Mt = troll(yaw=0.20 + 0.32 * q, nod=0.12, gaze=(0.10 + 0.4 * q, -0.3 * (1 - q)), lids=0.80, brow=1.0, duck=0.35, hands=H, curls=(((0.50, 0.55, 0.60, 0.65), 0.3),) * 2, elbow=((-0.75, 0.05, -0.35), (0.75, 0.05, -0.35)))
            bo.matrix_world = Mt @ tr(BW) @ Matrix.Scale(1.25, 4)
            us(((-0.150, -0.230, 0.840), (0.55, -0.55, -0.60), (0.40, 0.65, -0.62)) and both(((-0.130, -0.245, 0.900), (0.60, -0.55, -0.45), (0.10, 0.75, -0.60))), yaw=-0.15 - 0.45 * q, nod=0.20 - 0.18 * q, face=dict(gaze=(-0.1 - 0.35 * q, -0.4 * (1 - q)), smile=0.0, lids=0.92 * (1 - blink())), turn=-0.05)
            g1.pose(tr((0.26, 3.56, ground(0.26, 3.56))) @ rot(-1.75, 4, "Z") @ Matrix.Scale(0.45, 4), neck=0.35 * q, yaw=0.15, chew=S(9 * t), jaw=0.12 + 0.10 * S(9 * t), lids=blink(0.4))
            eyeglow(0.8, (0.0, 3.2, -2.45), 0.6)
            hero, wide = (0.9, 4.3, -1.7), 2.6
    # ================================================================ so now we say it like this
    elif w == "always":
        gold((-0.70, 0.40, -0.44), 4.2, 0.80, 2.4)
        gv = ease(t, T("i2") + 0.15, T("always1") - 0.05)       # he reaches in
        go = ease(t, T("always1") + 0.02, T("always1") + 0.65)  # and has it
        H_ = (((-0.095, -0.310, 1.060 + 0.13 * gv), (0.55, -0.55, 0.62), (0.62, 0.30, 0.72)), ((0.095, -0.310, 1.060 + 0.13 * gv), (-0.55, -0.55, 0.62), (-0.62, 0.30, 0.72)))
        X = kid(bro, 1.18, 4.86, G2, 0.0, H_, ("open", "open"), face=dict(smile=0.85, lids=1.05 * (1 - blink(1.3)), gaze=(0.0, 0.2)), nod=-0.16)
        kid(me, 0.35, 5.95, 0.85, 0.0, HANG, face=dict(smile=0.7, gaze=(0.2, 0.0)), nod=0.10, head=0.1)
        A_ = X @ tr((0, -0.400, 1.185 + 0.13 * gv)) @ rot(0.55, 4, "X") @ Matrix.Scale(1.55, 4)
        Mt = tr((3.20, 4.92, -0.86 - 0.10 * (1 - gv))) @ rot(-G2, 4, "Z")
        P = A_.translation + V3((0.10, 0.0, 0.015))
        rest_ = V3((2.36, 5.36, 0.84))
        P1 = rest_.lerp(P + V3((0.30, 0.0, 0.03)), gv).lerp(V3((2.44, 5.02, 1.00)), go)
        Fh, nh = V3((-0.92, -0.10 * gv, -0.22)), V3((-0.18, -0.55 * gv, -0.90))
        nh = (nh - Fh * nh.dot(Fh) / Fh.length_squared).normalized()
        W0 = B.grip(P1, Fh.normalized(), nh)
        W1 = B.grip(rest_.lerp(P + V3((0.30, 0.0, 0.03)), 1.0), Fh.normalized(), nh)
        cl = 0.30 + 0.45 * ease(t, T("always1") - 0.10, T("always1") + 0.05)
        tl.M = Mt
        tl.pose(Mt, nod=0.02, gaze=(0.0, 0.10 * (1 - go)), lids=1.15 * (1 - blink(2.1)), brow=1.0, breath=S(1.8 * t), hands=(world(Mt, P1, Fh, nh), world(Mt, (2.30, 4.42, 0.80), (-0.92, 0.0, -0.34), (-0.34, 0.0, -0.92))), curls=(((cl, cl + 0.05, cl + 0.08, cl + 0.12), 0.45), ((0.60, 0.64, 0.68, 0.72), 0.35)), elbow=((-0.75, 0.05, -0.2), (0.75, 0.05, -0.2)))
        sw.matrix_world = A_ if go <= 0 else W0 @ W1.inverted() @ A_
        m["_treye"].default_value = 0.10
        inlight(90), F(0, (-0.4, 3.6, 2.4), (1.9, 4.9, 1.0), 1.0, 60, PALE), F(1, (4.6, 3.6, 2.2), (2.6, 4.9, 0.9), 0.9, 60, (1.0, 0.86, 0.64))
        hero, wide = (1.7, 4.9, 1.0), 2.4
    elif w in ("morning", "asked", "dragon"):
        gold((0.30, -0.74, -0.44), 4.0, 0.62, 1.8)
        if w == "morning":
            s = 1.02 * u
            y = 9.9 + s
            kid(bro, 0.0, y, PI, ground(0, y) if y > 9.3 else 0.0, runners(s * 0.8), ("fist", "fist"), step=s, nod=-0.10, face=dict(smile=0.95, lids=1.0 - blink(1.3)))
            hero, wide = (0, y, 0.8), 2.4
        else:
            q = ease(t, T("asked1") - 0.10, T("asked1") + 0.3)
            y = 11.05
            H_ = (((-0.250, -0.05, 0.86), (0.10, -0.20, -0.97), (0.98, 0.05, -0.05)), ((0.250, -0.05, 0.86), (-0.10, -0.20, -0.97), (-0.98, 0.05, -0.05)))
            pr = ease(t, T("dragon1") - 0.12, T("dragon1") + 0.20) if w == "dragon" else 0.0
            UP = both(((-0.360, -0.150, 1.260), (-0.35, -0.35, 0.86), (-0.10, -0.92, -0.35)))
            kid(bro, 0.0, y, PI - (0.55 if w == "asked" else 0.0), ground(0, y), [mix3(a, b, pr) for a, b in zip(H_, UP)], ("open", "open") if pr > 0.3 else ("rest", "rest"), nod=-0.12, head=-0.0, face=dict(smile=0.75 + 0.25 * pr, jaw=lips("v4") * 1.1, lids=1.0 - blink(1.3) + 0.1 * pr, gaze=(0.0, 0.10)))
            if w == "asked":
                kid(me, 0.64, 11.92, face_(-0.64, -0.87), ground(0.64, 11.92), (((-0.215, -0.300, 0.900), (0.10, -0.86, 0.42), (0.30, 0.30, 0.90)), HANG[1]), ("open", "rest"), "kneel", nod=0.06, head=-0.35 + 0.0 * q, face=dict(smile=0.35, jaw=0.35 * max(0.0, S(10 * u)) * (T("asked1") + 0.2 < t < T("asked1") + 1.4), gaze=(-0.1, 0.0)))
            hero, wide = bro.h.head.matrix_world @ V3((0, -0.08, 0)), 1.8 if w == "asked" else 3.0
            if w == "dragon":
                o = ease(t, T("dragon1") + 0.52, T("dragon1") + 1.05)
                dr.set(tr((0.0, 4.9, 2.05)) @ rot(PI, 4, "Z") if t > T("dragon1") + 0.30 else None, o)
                eyeglow(260 * o, (0.0, 6.0, 1.9), 6.5 * o)
                hero, wide = V3(hero).lerp(V3((0.0, 7.6, 1.6)), ease(o, 0.0, 0.8)), 3.0 + 3.0 * o
        key(0, (0, 11.0, 1.0), 60, 0.6, 1.2, 3.0, 1.4), key(1, (0, 9.4, 3.4), 160, -0.4, 1.0, 5.0, 2.0, (1.0, 0.86, 0.66))
        fa.set(t, (0, 12.4, 0.0), (0.3, 0.2), 0.02)
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * 1.7 / wide
    d.focus_distance = focus(st, f)


def mirrored(A, k, mix3, both, H):
    """Two open hands in front of the chest: wait, listen."""
    P = both(((-0.215, -0.330, 1.080), (0.06, -0.46, 0.88), (0.10, -0.88, -0.46)))
    Q = both(((-0.105, -0.235, 1.105), (0.62, -0.20, 0.74), (0.25, 0.95, -0.05)))
    return tuple(mix3(a, b, k) for a, b in zip(Q, P))


def HUG():
    """I hold on to the first thing that is there, and it is him."""
    return ((-0.330, -0.230, 1.080), (-0.72, -0.62, 0.20), (-0.55, 0.70, 0.10)), ((0.090, -0.300, 1.060), (-0.90, -0.35, 0.25), (-0.30, 0.90, 0.10))


def movers(st):
    """Who may not go through whom."""
    import bpy
    for k in st.make:                                           # everything has to be there before the test looks round
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    q = st.got
    import maple as M
    mesh = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    ob = lambda e: mesh(M.fam(e))    # noqa: E731
    tl = q["tr"]
    return dict(**{k: mesh(p.objs()) for k, p in q["kids"].items()}, troll=mesh(tl.all) + [o for h in tl.hand for o in mesh([h.ob])] + [a.o for a in tl.arm], goat=mesh(q["g1"].objs()), goat2=mesh(q["g2"].objs()), lantern=ob(q["ln"].root), sandwich=ob(q["sw"]), bowl=ob(q["bo"]),
                dragon=ob(q["dr"].root)), ("fill", "mp_fall", "mp_dust", "mp_puff", "mp_lie", "mp_blown", "mp_leaf", "mp_tal", "mp_far")



CAPS = [("0", "0+2.70", 960), ("one1-0.45", "got1-0.10", 1640), ("h2-0.16", "because1-0.20", 1660)]
RIDE = [("w1-0.10", "one1-0.62", 0.35), ("j1-0.22", "asked1-0.40", 0.5)]
CHOICES = [dict(id="c1", title="WHAT DO YOU DO?", a="RUN ACROSS", b="HIDE UNDER THE BRIDGE", wrong="a", rewind="rw1", again="e1-0.10"),
           dict(id="c2", title="WHAT DO YOU SAY?", a="SOMEBODY BIGGER IS COMING", b="SOMEBODY SMALLER IS COMING", wrong="a", rewind="rw2", again="g1-0.10")]
BLACK = [("got1+1.60", "rw1"), ("got2+1.60", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+1.75", "rw2")]
PAIRS = [("me", "goat"), ("me", "goat2"), ("me", "troll"), ("me", "bro"), ("me", "lantern"), ("bro", "troll"), ("goat", "troll"), ("bro", "sandwich"), ("troll", "bowl"), ("goat", "goat2"), ("goat", "lantern")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.4, fadein=0.01, **k):
    """Trip, trap: bars 0..11 of 1.2 s."""
    return ("tune113", at, to, vol, dict(loop=False, start=0.02 + 1.20 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.6, fadein=0.05, **k):
    """What we said, bars 0..3 of 3.8 s."""
    return ("low113", at, to, vol, dict(loop=False, start=0.02 + 3.8 * bar, fade=fade, fadein=fadein, **k))


AIR = lambda n, a, b, v, start=0.0, **k: (n, a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
ABOVE = [one("hoofu113", f"0+{t:.2f}", 2.4, v, 0.10) for t, v in ((48.45, 0.50), (50.85, 0.54), (53.05, 0.58), (55.65, 0.62), (58.30, 0.56), (60.95, 0.60), (63.10, 0.66), (64.95, 0.86))]
MIX = [
    # how we do it
    AIR("day113", "0", "a2-0.20", 0.24), tune("0", "a2-0.20", 0.20, 0, 0.2), AIR("walk113", "0", "across1-1.00", 0.22, 0.30, lp=2200), one("blink113", "troll1-0.10", 0.85, 0.42), AIR("walk_leaves", "across1-1.00", "a2-0.20", 0.26, 1.0),
    AIR("in113", "a2-0.20", "o1-0.20", 0.20), AIR("walk113", "a2-0.20", "a2+1.16", 0.34, 0.60), tune("a2-0.20", "somebody1-0.40", 0.17, 5, 0.3), low("somebody1-0.30", "b1-0.22", 0.18, 0, 0.4, 0.3),
    AIR("walk113", "b1-0.22", "turn1-0.02", 0.26, 1.3), one("moss113", "lets1-0.16", 1.2, 0.36), one("reach113", "lets1-0.10", 0.80, 0.40, 0.05, fade=0.2), tune("b1-0.20", "turn1-0.02", 0.17, 8, 0.05), low("turn1+0.02", "b2-0.20", 0.24, 1, 0.3, 0.02),
    tune("b2-0.20", "coming1+0.30", 0.17, 0, 0.6), one("hoof113", "mom1+0.55", 1.2, 0.30, 0.10, lp=420, fade=0.5), one("hoof113", "grandpa1+0.55", 1.2, 0.20, 0.10, lp=360, fade=0.5), one("hoof113", "years1-0.35", 1.0, 0.13, 0.10, lp=300, fade=0.5),
    # last night
    AIR("night113", "o1-0.20", "hid1-0.30", 0.17), AIR("in113", "o1-0.20", "c1-0.26", 0.13, 4.0), low("night1-0.20", "step1-0.40", 0.17, 2, 0.4, 0.4),
    one("hoof113", "0+26.94", 2.4, 0.98, 0.10), one("hoof113", "0+27.62", 2.4, 0.84, 0.10), one("hoof113", "0+28.30", 2.4, 0.62, 0.10), one("hoof113", "0+29.10", 2.4, 0.62, 0.10), one("bell113", "step1+0.32", 2.2, 0.36, 0.05, fade=0.5),
    low("behind2-0.20", "c1-0.28", 0.26, 3, 0.2, 0.1), one("eyes113", "behind2+0.16", 2.1, 0.56, 0.10, fade=0.4),
    AIR("in113", "c1-0.26", "w1-0.10", 0.15, 7.0), tune("c1-0.28", "w1-0.10", 0.24, 4, 0.1), low("c1-0.10", "w1-0.20", 0.12, 1, 0.3, 0.4),
    # forty steps, and one
    AIR("in113", "w1-0.10", "got1-0.10", 0.12, 1.0), AIR("run113", "w1-0.10", "one1+0.14", 0.29), tune("w1-0.10", "one1+0.10", 0.20, 0, 0.05, rate=1.32), one("hoof113", "ran1+0.55", 1.6, 0.34, 0.10, lp=900, fade=0.5),
    one("slam113", "one1+0.18", 3.0, 1.05, 0.10, fade=0.6), one("body_fall", "one1+0.20", 1.0, 0.16, 0.0, fade=0.5),
    one("face113", "got1-0.10", 1.80, 0.66, 0.0, fade=0.05), low("got1-0.08", "rw1", 0.36, 1, 0.1), one("eyes113", "got1+0.72", 0.95, 0.50, 0.10, fade=0.06), one("vhs_rewind", "rw1", 1.6, 0.5),
    # next to the troll
    AIR("in113", "rw1", "e1-0.10", 0.10, 3.0), one("climb113", "climbed1+0.86", 2.3, 0.60, 0.92), AIR("under113", "hid1-0.30", "c2-0.26", 0.25), *ABOVE, low("hid1-0.10", "next1-0.30", 0.15, 2, 0.3, 0.3),
    one("blink113", "next1+0.02", 0.85, 0.66, 0.06), tune("next1+0.75", "v1-0.10", 0.13, 5, 0.5, 0.3, lp=1800), one("teeth113", "e2-0.10", 1.55, 0.34, 0.0, fade=0.2), one("moss113", "v1-0.05", 1.2, 0.34), one("moss113", "two1-0.10", 1.2, 0.30, 0.0, rate=0.9),
    low("v2-0.10", "where1-0.30", 0.13, 0, 0.5, 0.4), low("where1-0.10", "f1+0.40", 0.17, 3, 0.4, 0.3), one("dust113", "stopped1+0.10", 2.1, 0.60), low("above1-0.20", "v3-0.10", 0.24, 1, 0.3, 0.3),
    one("face113", "v3-0.22", 2.9, 0.44, 0.0, fade=0.5), one("bell113", "v3-0.42", 2.3, 0.34, 0.78, fade=0.4), low("v3-0.10", "c2-0.28", 0.22, 2, 0.3, 0.1), one("eyes113", "v3+0.70", 2.0, 0.30, 0.10, fade=0.4),
    AIR("under113", "c2-0.26", "w2-0.10", 0.16, 5.0), tune("c2-0.28", "w2-0.10", 0.24, 4, 0.1), low("c2-0.10", "w2-0.20", 0.12, 3, 0.3, 0.4),
    # bigger
    AIR("under113", "w2-0.10", "then1-0.30", 0.22, 2.0), one("no113", "take2+0.26", 1.2, 0.50), one("palm113", "bigger2+0.42", 0.95, 0.86, 0.05), low("w2-0.05", "then1-0.10", 0.14, 0, 0.3, 0.3),
    AIR("night113", "then1-0.30", "got2-0.10", 0.15, 3.0), one("two113", "then1+0.10", 3.1, 1.0, 0.10, fade=0.6), one("hug113", "got2+0.02", 1.1, 0.56), low("got2-0.08", "rw2", 0.36, 1, 0.1), one("eyes113", "got2+0.50", 1.2, 0.56, 0.10, fade=0.06), one("vhs_rewind", "rw2", 1.6, 0.5),
    # smaller
    AIR("under113", "rw2", "g2-0.20", 0.16, 7.0), low("g1-0.05", "smaller1-0.10", 0.16, 2, 0.3, 0.3), one("bell113", "smaller1+0.42", 1.6, 0.26, 0.05, rate=1.12, fade=0.5),
    AIR("in113", "g2-0.20", "g3-0.22", 0.16, 2.0), one("shrink113", "g2-0.20", 2.95, 0.94, 0.0, fade=0.3), one("trip113", "trip1-0.30", 3.05, 0.50, 0.0, fade=0.1), AIR("night113", "g3-0.22", "h2-0.20", 0.16, 6.0),
    one("ting113", "looked1+0.02", 1.2, 0.46, 0.03), one("ting113", "edge1+0.14", 1.2, 0.40, 0.03), one("goat_bleat", "edge1+0.66", 1.5, 0.50, 0.0, rate=1.28, fade=0.3), tune("h1-0.20", "h2-0.30", 0.13, 8, 0.6, 0.3), one("ting113", "only1-0.05", 1.2, 0.26, 0.03),
    # two hundred years
    AIR("under113", "h2-0.20", "i1-0.20", 0.24, 1.0), one("bowl113", "eaten1-0.06", 1.3, 0.52), one("belly113", "0+106.35", 1.25, 0.54, 0.0, fade=0.3), one("goat_chew", "because1+0.30", 1.5, 0.24, 0.0, fade=0.3),
    # and now we say it like this
    AIR("in113", "i1-0.20", "j1-0.22", 0.13, 5.0), AIR("day113", "i1-0.20", "end", 0.20, 3.0), tune("i1-0.20", "i2-0.20", 0.20, 0, 0.3), AIR("walk113", "i1-0.20", "i1+1.36", 0.32, 0.60), AIR("walk113", "sand1-0.80", "sand1+1.20", 0.22, 2.0, rate=1.2),
    tune("i2-0.20", "j1-0.22", 0.20, 10, 0.3), one("reach113", "always1+0.02", 1.55, 0.56, 0.95),
    one("skip113", "j1-0.20", 2.76, 0.50, 0.03, fade=0.1), one("crust_bite", "brother1+0.35", 1.2, 0.34), tune("j1-0.22", "asked1-0.40", 0.17, 0, 0.6), AIR("walk_leaves", "himself1-0.90", "asked1-0.40", 0.26, 2.0),
    low("dragon1-0.10", "end", 0.18, 1, 0.05, 0.4), one("wings113", "dragon1+0.52", 1.55, 0.72, 0.10, fade=0.06),
]
SOUND = dict(drone=[("0", 0.0), ("turn1", 0.05), ("b2", 0.02), ("b3", 0.05), ("step1", 0.09), ("w1", 0.05), ("got1", 0.10), ("e1", 0.05), ("stopped1", 0.10), ("w2", 0.06), ("got2", 0.10), ("g1", 0.05), ("g2", 0.02), ("g3", 0.0), ("dragon1", 0.06)],
             booms=[("0+26.94", 0.30), ("0+29.10", 0.18), ("one1+0.18", 0.36), ("0+64.95", 0.28), ("two2+0.06", 0.36), ("dragon1+0.60", 0.16)], heart=[("c1", "w1-0.10"), ("c2", "w2-0.10")], sting=[])
EP = dict(
    slug="bigger", look="ahorn", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=CHOICES,
    gap=0.55,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="There's a troll under our bridge. ... And there's only one way to get across.", pre=0.30, post=0.45, marks={"troll1": "troll", "bridge1": "bridge", "across1": "across"}),
        dict(id="a2", text="You stop in the middle. And you say, don't take me. Somebody bigger is coming behind me.", post=0.55,
             marks={"middle1": "middle", "dont1": "don't", "somebody1": "Somebody", "behind1": "behind"}),
        dict(id="b1", text="And he lets you go. ... But you never turn around.", post=0.50, marks={"lets1": "lets", "never1": "never", "turn1": "turn"}),
        dict(id="b2", text="My mom said it. My grandpa said it. For two hundred years, somebody bigger was coming.", post=0.45,
             marks={"mom1": "mom", "grandpa1": "grandpa", "years1": "years", "coming1": "coming"}),
        dict(id="b3", text="Nobody ever came.", post=0.60, marks={"ever1": "ever"}),
        dict(id="o1", text="Last night, I said it. ... And something stepped onto the bridge. Behind me.", post=0.55, marks={"night1": "night", "said1": "said", "step1": "stepped", "behind2": "Behind"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="So I ran. ... It took me forty steps. ... It took him one.", pre=0.1, post=0.50, marks={"ran1": "ran", "forty1": "forty", "one1": "one"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="So I climbed over the side, and hid under the bridge. ... Next to the troll.", post=0.45, marks={"climbed1": "climbed", "hid1": "hid", "next1": "Next"}),
        dict(id="e2", text="He was hiding, too.", post=0.55, marks={"hiding1": "hiding"}),
        dict(id="v1", voice="tro113", text="You said it.", post=0.45, marks={"yousaid1": "You"}),
        dict(id="v2", voice="tro113", text="All of you said it. Two hundred years of somebody bigger. ... Where did you think he would come from?", post=0.50,
             marks={"all1": "All", "two1": "Two", "where1": "Where", "come1": "come"}),
        dict(id="f1", text="And then it stopped. Right above us.", post=0.45, marks={"stopped1": "stopped", "above1": "above"}),
        dict(id="v3", voice="big113", text="Who's that, hiding under my bridge?", post=0.55, marks={"who1": "Who's", "my1": "my"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="So I said, don't take us. Somebody bigger is coming behind us. ... And then there were two.", pre=0.1, post=0.55,
             marks={"take2": "take", "bigger2": "bigger", "then1": "then", "two2": "two"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="g1", text="So I said, don't take us. Somebody smaller is coming.", post=0.45, marks={"dont3": "don't", "smaller1": "smaller"}),
        dict(id="g2", text="And the steps got quieter. ... And quieter. ... Trip, trap. Trip, trap.", post=0.55, marks={"quieter1": "quieter", "quieter2": "quieter@2", "trip1": "Trip", "trip2": "Trip@2"}),
        dict(id="g3", text="And he looked over the edge.", post=1.70, marks={"looked1": "looked", "edge1": "edge"}),
        dict(id="h1", text="He was only ever as big as we said he was.", post=0.55, marks={"only1": "only", "big1": "big"}),
        dict(id="h2", text="And the troll hadn't eaten in two hundred years. ... Because of us.", post=0.50, marks={"eaten1": "eaten", "because1": "Because"}),
        dict(id="i1", text="So now, we say it like this. Don't take me. ... Somebody with a sandwich is coming behind me.", post=0.45,
             marks={"now1": "now", "dont4": "Don't", "sand1": "sandwich"}),
        dict(id="i2", text="And somebody always is.", post=0.55, marks={"always1": "always"}),
        dict(id="j1", text="This morning, my little brother went across, all by himself. ... I asked him what he said.", post=0.35, marks={"morning1": "morning", "brother1": "brother", "himself1": "himself", "asked1": "asked"}),
        dict(id="v4", voice="bro113", text="A dragon.", post=1.15, marks={"dragon1": "dragon"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
