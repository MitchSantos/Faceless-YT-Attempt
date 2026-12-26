"""EP71 I've Only Ever Seen Half of My Neighbor (Arabic folklore, the nasnas), decision video.

"If you only see one hand, keep walking."
Clues: there is no shadow of the other half behind the door; at the mirror seller's the watch, the patch and the parting are the
same on both sides; the strip of dark behind Mom's door is empty.
"""
from pathlib import Path
import math
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE)), sys.path.insert(0, str(HERE.parent / "explainer"))

SAY = [
    dict(id="a1", text="My neighbor waves at me every morning. ... I've only ever seen half of him.", pre=0.45, post=0.75, marks={"waves": "waves", "ever": "ever", "half1": "half"}),
    dict(id="b1", text="In our town, you say hello with both hands. The baker does it. The kids on the roof do it.", post=0.35, marks={"both1": "both", "baker": "baker", "kids": "kids"}),
    dict(id="b2", text="Nobody tells you why. They just tell you: if you only see one hand ... keep walking.", post=0.70, marks={"why": "why", "one1": "one", "walking": "walking"}),
    dict(id="d1", text="I was carrying the bread home. And there he was, at the corner.", post=0.40, marks={"bread": "bread", "corner": "corner"}),
    dict(id="s1", text="Excuse me! ... Could you give me a hand?", voice="halb", post=0.45, marks={"excuse": "Excuse", "hand1": "hand"}),
    dict(id="c1", hold=6.0),
    dict(id="w1", text="I gave him a hand. ... He kept it.", gain=1.25, pre=0.1, post=0.30, marks={"gave": "gave", "kept": "kept"}),
    dict(id="s2", text="Thank you. I needed a left one.", voice="halb", post=0.60, marks={"thank1": "Thank", "left": "left"}),
    dict(id="got1", hold=2.1),
    dict(id="rw1", hold=1.7),
    dict(id="e1", text="I put the bread down, and I held up both hands. ... He held up one.", pre=1.7, post=0.40, marks={"put": "put", "both2": "both", "one2": "one"}),
    dict(id="e2", text="And the other one? ... He smiled. With his half of it.", gain=1.28, post=0.50, marks={"other": "other", "smiled": "smiled", "his": "his"}),
    dict(id="e3", text="There was nothing behind the corner.", post=1.10, marks={"nothing": "nothing", "behind": "behind"}),
    dict(id="f1", text="I took the long way. Past the man who sells mirrors.", gain=1.35, post=0.40, marks={"long": "long", "mirrors": "mirrors"}),
    dict(id="s3", text="Good morning!", voice="halb", post=0.35, marks={"good": "Good"}),
    dict(id="f2", text="Two hands, this time.", post=0.45, marks={"two": "Two"}),
    dict(id="c2", hold=6.0),
    dict(id="w2", text="So I took them both. ... One was warm. And one was glass.", pre=0.1, post=0.75, marks={"took": "took", "warm": "warm", "glass": "glass"}),
    dict(id="got2", hold=2.1),
    dict(id="rw2", hold=1.7),
    dict(id="g1", text="I took one step to the side. ... Half a man. And a mirror.", pre=1.7, post=0.60, marks={"step": "step", "man": "man", "mirror": "mirror"}),
    dict(id="s4", text="Clever. ... Is your mother home?", voice="halb", post=0.70, marks={"clever": "Clever", "mother": "mother"}),
    dict(id="h1", text="I ran. I ran up all the stairs, and I held up both hands.", post=0.45, marks={"ran": "ran", "stairs": "stairs", "both3": "both"}),
    dict(id="h2", text="And Mom waved back.", post=1.10, marks={"mom": "Mom", "back": "back"}),
    dict(id="v1", text="There you are! ... Can you give me a hand with dinner?", voice="mum", post=0.30, marks={"there": "There", "hand2": "hand"}),
    dict(id="tip", hold=1.7),
]
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

LW, YD = 1.15, 9.0                                              # half the lane, his door
OX, MX, HX = 60.0, 100.0, 140.0                                 # the oven, the mirrors, our house
CX, CY = LW + 0.05, 0.15                                        # where he stands at the corner: the plane of the cut, and how far behind the wall


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -150 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


SHOTS = (("0", "b1-0.15", "hook"), ("b1-0.15", "baker-0.30", "both"), ("baker-0.30", "kids-0.40", "baker"), ("kids-0.40", "b2-0.15", "kids"), ("b2-0.15", "d1-0.20", "walk"), ("d1-0.20", "s1-0.20", "bread"),
         ("s1-0.20", "w1-0.10", "ask1"), ("w1-0.10", "s2-0.25", "gave"), ("s2-0.25", "rw1", "left"), ("rw1", "e1-0.15", "ask1b"), ("e1-0.15", "e2-0.15", "hands"), ("e2-0.15", "e3-0.20", "smile"), ("e3-0.20", "f1-0.15", "reveal"),
         ("f1-0.15", "mirrors-0.75", "long"), ("mirrors-0.75", "s3-0.20", "shop"), ("s3-0.20", "w2-0.10", "ask2"), ("w2-0.10", "glass-0.45", "took"), ("glass-0.45", "rw2", "glassy"), ("rw2", "g1-0.15", "ask2b"),
         ("g1-0.15", "s4-0.20", "side"), ("s4-0.20", "h1-0.15", "clever"), ("h1-0.15", "stairs-0.45", "run"), ("stairs-0.45", "both3-0.45", "stairs"), ("both3-0.45", "h2-0.10", "room"), ("h2-0.10", "v1-0.10", "mom"), ("v1-0.10", "end", "dont"))
LANE = ("hook", "both", "kids", "walk", "bread", "ask1", "ask1b", "gave", "left", "hands", "smile", "reveal", "long", "run")
SHOP = ("shop", "ask2", "ask2b", "took", "glassy", "side", "clever")
HOME = ("room", "mom", "dont")


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T("end")


# ---------------------------------------------------------------- the cameras
def _camera():
    import dstage
    T = dstage.Clock(dict(slug="halfway"))
    frame = lambda x, y: ((x - 0.10, y - 2.70, 1.35), (x - 0.05, y, 1.18), 29)    # noqa: E731  the first and the last picture
    A1, A2 = ((0.52, -2.12, 1.45), (0.88, 0.1, 1.16), 29), ((MX - 0.72, -2.50, 1.45), (MX - 0.02, 0, 1.16), 29.5)
    A = {
        "hook": (("0", *frame(0, YD)), ("0+0.5", *frame(0, YD)), ("half1+0.1", (-0.07, YD - 1.95, 1.44), (-0.06, YD + 0.1, 1.36), 31), ("1", (-0.07, YD - 1.90, 1.44), (-0.06, YD + 0.1, 1.37), 31)),
        "both": (("0", (-0.20, -7.6, 1.50), (0.10, -3.2, 1.26), 25), ("1", (-0.16, -7.1, 1.50), (0.12, -3.2, 1.28), 26)),
        "baker": (("0", (OX + 0.02, -1.75, 1.48), (OX - 0.12, 0.9, 1.34), 30), ("1", (OX - 0.02, -1.45, 1.50), (OX - 0.14, 0.9, 1.37), 31)),
        "kids": (("0", (0.86, 0.95, 1.45), (-1.36, 4.42, 4.95), 50), ("1", (0.86, 1.15, 1.45), (-1.36, 4.42, 5.08), 54)),
        "walk": (("0", (0.18, -8.35, 1.50), (0.02, 0.0, 1.45), 23), ("one1-0.9", (0.30, -6.85, 1.50), (-0.35, 0.0, 1.45), 24), ("one1+0.1", (0.34, -6.15, 1.50), (-LW + 0.05, -4.15, 1.34), 29), ("walking-0.1", (0.36, -5.85, 1.50), (-LW + 0.05, -4.15, 1.34), 29.5),
                 ("1", (0.42, -5.1, 1.50), (-0.35, -1.6, 1.42), 25)),
        "bread": (("0", (-0.10, -6.1, 1.48), (0.30, 0.0, 1.16), 24), ("corner-0.2", (0.10, -4.0, 1.48), (0.62, 0.05, 1.18), 26), ("1", (0.32, -3.00, 1.47), (0.93, 0.1, 1.14), 29)),
        "ask1": (("0", (0.44, -2.55, 1.46), (0.86, 0.1, 1.20), 29), ("c1", *A1), ("1", *A1)),
        "ask1b": (("0", *A1), ("1", *A1)),
        "gave": (("0", (0.56, -1.12, 1.52), (0.99, -0.22, 1.13), 25), ("kept-0.10", (0.58, -1.06, 1.51), (0.99, -0.22, 1.13), 25), ("kept+0.18", (0.66, -0.88, 1.44), (1.02, -0.14, 1.12), 25), ("1", (0.92, -0.58, 1.32), (1.14, 0.10, 1.18), 24)),
        "left": (("0", (0.54, -1.95, 1.46), (0.93, 0.1, 1.38), 37), ("1", (0.58, -1.70, 1.47), (0.95, 0.1, 1.41), 38)),
        "hands": (("0", (0.52, -2.10, 1.50), (0.82, 0.1, 1.02), 26), ("both2", (0.52, -2.05, 1.50), (0.80, 0.1, 1.17), 26), ("1", (0.54, -1.95, 1.50), (0.82, 0.1, 1.20), 27)),
        "smile": (("0", (0.78, -1.12, 1.60), (1.08, 0.10, 1.56), 46), ("1", (0.83, -0.90, 1.60), (1.09, 0.10, 1.57), 48)),
        "reveal": (("0", (4.10, 1.02, 1.42), (LW + 0.1, 0.30, 1.04), 28), ("nothing+0.3", (3.15, 0.86, 1.40), (LW + 0.1, 0.24, 1.08), 29), ("e3_e+0.05", (2.95, 0.84, 1.39), (LW + 0.1, 0.24, 1.08), 29), ("1", (3.10, 0.90, 1.38), (LW + 0.1, 0.80, 0.96), 28)),
        "long": (("0", (1.75, 1.00, 1.50), (6.6, 1.0, 1.22), 24), ("1", (3.55, 1.05, 1.50), (8.2, 1.15, 1.22), 24)),
        "shop": (("0", (MX - 2.05, -5.3, 1.58), (MX - 0.95, 0.6, 1.30), 25), ("1", (MX - 1.45, -3.7, 1.52), (MX - 0.55, 0.5, 1.30), 26)),
        "ask2": (("0", (MX - 0.80, -2.80, 1.46), (MX - 0.02, 0, 1.18), 29.5), ("c2", *A2), ("1", *A2)),
        "ask2b": (("0", *A2), ("1", *A2)),
        "took": (("0", (MX - 0.70, -1.52, 1.52), (MX - 0.03, -0.14, 1.12), 25), ("1", (MX - 0.66, -1.42, 1.52), (MX - 0.03, -0.14, 1.12), 26)),
        "glassy": (("0", (MX - 0.55, -1.30, 1.44), (MX - 0.01, -0.62, 1.20), 30), ("got2+0.55", (MX - 0.53, -1.24, 1.45), (MX - 0.01, -0.52, 1.26), 30), ("got2+1.10", (MX - 0.44, -1.10, 1.44), (MX + 0.02, -0.40, 1.28), 28), ("got2+1.60", (MX - 0.06, -0.72, 1.34), (MX + 0.35, -0.20, 1.22), 24), ("1", (MX - 0.06, -0.72, 1.34), (MX + 0.35, -0.20, 1.22), 24)),
        "side": (("0", *A2), ("step-0.15", *A2), ("man-0.25", (MX + 0.030, -2.56, 1.45), (MX - 0.02, 0, 1.18), 29.5), ("1", (MX + 0.034, -2.50, 1.45), (MX - 0.02, 0, 1.19), 30)),
        "clever": (("0", (MX - 1.22, -2.30, 1.50), (MX - 0.26, 0, 1.24), 30), ("1", (MX - 1.12, -1.95, 1.50), (MX - 0.26, 0, 1.34), 32)),
        "run": (("0", (0.10, -12.3, 1.46), (0.0, 0, 1.75), 21), ("1", (-0.10, -4.6, 1.46), (0.0, 9, 1.55), 21)),
        "stairs": (("0", (HX + 20, 0.25, 1.46), (HX + 20, 3.4, 2.75), 21), ("0+0.25", (HX + 20, 0.75, 1.55), (HX + 20, 3.9, 3.0), 21), ("1", (HX + 20, 3.75, 3.52), (HX + 20, 7.5, 3.75), 21)),
        "room": (("0", (HX - 0.12, -3.90, 1.45), (HX - 0.02, 0, 1.22), 23), ("0+0.7", (HX - 0.12, -3.25, 1.45), (HX - 0.02, 0, 1.24), 23), ("1", (HX - 0.12, -3.05, 1.45), (HX - 0.02, 0, 1.25), 24)),
        "mom": (("0", (HX - 0.12, -2.25, 1.45), (HX - 0.03, 0.2, 1.38), 31), ("h2_e-0.05", (HX - 0.12, -2.10, 1.45), (HX - 0.03, 0.2, 1.40), 32), ("1", (HX - 0.02, -1.75, 1.48), (HX + 0.20, 0.1, 1.50), 33)),
        "dont": (("0", (HX - 0.06, -1.95, 1.45), (HX - 0.05, 0.2, 1.42), 31), ("hand2", (HX - 0.07, -2.05, 1.44), (HX - 0.05, 0.1, 1.38), 31), ("tip+1.1", *frame(HX, 0)), ("1", *frame(HX, 0))),
    }
    roll = {"gave": {"1": 14.0, "kept+0.18": 3.0}, "glassy": {"got2+1.60": -12.0, "1": -12.0}}
    K = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        for i, (k, p, q, ln) in enumerate(A[w]):
            if k in ("0", "1"):
                x = t0 if k == "0" else t1 - 0.001
            elif k.startswith("0+"):
                x = t0 + float(k[2:])
            elif k.startswith("1-"):
                x = t1 - float(k[2:])
            else:
                x = T(k)
            K.append((f"{x:.4f}", *look(p, q, ln, *(("cut",) if i == 0 and t0 > 0 else ()), roll=roll.get(w, {}).get(k, 0.0))))
    return K


# ---------------------------------------------------------------- the set
def build(st):
    import bpy
    import birch as BI
    import nstage
    import wadi as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 1400
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it (in a mirror too), and the light it gives
    lp, mx, mr = (nt.nodes.new("ShaderNode" + q) for q in ("LightPath", "Math", "MapRange"))
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    nt.links.new(mx.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}
    kids = []

    def kid(i):
        if not kids:
            kids.extend(M.kinder(m))
        return kids[i]
    st.make = dict(lane=lambda: M.Lane(m), oven=lambda: M.Oven(m), shop=lambda: M.Shop(m), home=lambda: M.Home(m), nb=lambda: M.Nachbar(m), mom=lambda: M.Mutter(m), bak=lambda: M.baker(m), old=lambda: M.alter(m, "al", "vestm", 12, 1.04, "deacon", "hblk", M.BN.DadHead, (((0.050, -0.030, -0.030), (0.007, -0.004, 0.0), 0.050),)),
                   sell=lambda: M.alter(m, "se", "bshirt", 14, 0.97, "deacon", "hgry", None, (((0.052, -0.030, -0.050), (0.008, -0.004, -0.002), 0.050),)), ka=lambda: kid(0), kb=lambda: kid(1), my=lambda: M.myarm(m, "my", 1), myl=lambda: M.myarm(m, "myl", -1), ol=lambda: M.myarm(m, "ol", -1), bun=lambda: M.Bundle(m),
                   sand=lambda: M.Trickle(m), track=lambda: [M.step_print(m, [(LW - 0.05 + 0.02 * (k % 2), 0.16 + 0.50 * k, 0.05 * (k % 3 - 1))]) for k in range(4)])
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for a in st.area:
        a.visible_glossy = False
    st.says = {k: BI.words(EP["slug"], v) for k, v in dict(nb=("s1", "s2", "s3", "s4"), mom=("v1",)).items()}
    st.hero = V3((0, 0, 1.0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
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


GOLD, PALE, SHADE = (1.0, 0.84, 0.62), (1.0, 0.94, 0.86), (0.72, 0.84, 1.0)
FLAT, GIVE, SHUT, SOFT = ((0.05, 0.03, 0.04, 0.09), 0.10), ((0.16, 0.13, 0.15, 0.20), 0.14), ((0.62, 0.66, 0.70, 0.76), 0.62), ((0.30, 0.34, 0.38, 0.42), 0.25)


def animate(st, f):
    import bpy
    import birch as BI
    import wadi as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u, z01 = t - t0, (t - t0) / (t1 - t0)
    cam = f["cam"].translation.copy()
    cam3 = f["cam"].to_3x3()
    L = lambda x, y, z: f["cam"] @ V3((x, y, z))    # noqa: E731
    Dv = lambda x, y, z: cam3 @ V3((x, y, z))    # noqa: E731
    at = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.9) - 2.1) / 0.10)    # noqa: E731  1 = shut
    away = dict(lane=lambda q: q.set(False), oven=lambda q: q.set(False), shop=lambda q: q.set(False), home=lambda q: q.set(), sand=lambda q: q.set(), bun=lambda q: q.set(), track=lambda q: [setattr(o, "hide_render", True) for o in q],
                my=lambda q: q.place(), myl=lambda q: q.place(), ol=lambda q: q.place(), **{k: (lambda q: q.hide()) for k in ("nb", "mom", "bak", "old", "sell", "ka", "kb")})
    for k, q in st.got.items():
        away[k](q)

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            away[k](st.got[k])
            calm()
        return st.got[k]
    for a in st.area:
        a.data.energy = 0
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731

    def light(sun, d, amb, exp, soft=0.012, col=(1.0, 0.95, 0.86)):
        st.sky((0.62, 0.70, 0.74), (0.14, 0.30, 0.54), 1.0), BI.mist((0.55, 0.60, 0.60))
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = sun, col, soft
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, st.sc.view_settings.exposure = amb, exp

    hero, wide = V3((0, 0, 1.2)), 1.0
    says = {k: BI.talk(v, t) for k, v in st.says.items()}
    v = S(2 * PI * 0.95 * t)                                    # how all of them wave

    def up(M_, s, k=1.0, q=0.0, high=0.0):
        """One hand of a grown-up held up, waving. s = -1: the figure's own right one. k 0: it hangs at the side. q: how much it waves."""
        a = G(V3((s * (0.335 + 0.02 * v * q), -0.215, 1.375 + high)), V3((s * 0.10 + 0.24 * v * q, -0.14, 0.98)), V3((s * 0.05, -0.99, -0.12)))
        b = G(V3((s * 0.262, -0.03, 0.80)), V3((s * 0.05, -0.12, -0.99)), V3((-s * 0.98, 0.05, -0.05)))
        if k >= 1:
            return M_ @ a
        k = k * k * (3 - 2 * k)
        p = b.to_translation().lerp(a.to_translation(), k) + V3((0, -0.13 * S(PI * k), 0))
        return M_ @ (tr(p) @ b.to_quaternion().slerp(a.to_quaternion(), k).to_matrix().to_4x4())

    def nb(M_, hand=None, curl=FLAT, hint=(0.70, 0.25, -0.70), yaw=0.0, nod=0.0, tilt=0.0, smile=0.42, gaze=(0, 0), **kw):
        q = need("nb")
        q.g.hands[0].set(*curl)
        q.pose(M_, dict(yaw=yaw, nod=nod, tilt=tilt, gaze=gaze, lids=0.95 - 0.9 * blink(0.6), jaw=says["nb"], smile=smile), hands=(hand, None), hint=hint, **kw)
        return q

    def man(k, M_, yaw=0.0, both=1.0, curl=FLAT, q=0.7, smile=0.45, nod=0.0):
        p = need(k)
        for h in p.g.hands:
            h.set(*curl)
        p.pose(M_, dict(yaw=yaw, nod=nod, lids=0.92 - 0.9 * blink(len(k)), smile=smile), None, hands=(up(M_, -1, both, q), up(M_, 1, both, -q)), hint=(0.70, 0.25, -0.70))
        return p

    def mine(k, x=0.150, y=-0.085, far=0.55, q=0.0, kl=None):
        """Both my hands go up in front of me. k 0..1"""
        for s, n in ((1, "my"), (-1, "myl")):
            e = ease(k if s > 0 or kl is None else kl, 0, 1)
            if e <= 0.002:
                continue
            h = need(n)
            h.set(*FLAT)
            h.place(G(L(s * (x + 0.012 * v * q), y - 0.42 * (1 - e), -far + 0.10 * (1 - e)), Dv(s * (0.10 + 0.10 * v * q), 0.98, -0.16), Dv(s * 0.03, -0.14, -0.99)), L(s * 0.27, -0.52, -0.10), Dv(s * 0.6, -0.8, 0.1), 0.31)

    def carry(d=0.0, k=1.0):
        """The bread in front of me."""
        c = L(0, -0.325 + 0.006 * S(5.2 * t) - d, -0.62)
        a = math.atan2(cam3[1][0], cam3[0][0])
        need("bun").set(tr(c) @ rot(a, 4, "Z"))
        for s, n in ((1, "my"), (-1, "myl")):
            h = need(n)
            h.set(*SOFT)
            h.place(G(c + Dv(s * (0.158 + 0.10 * (1 - k)), -0.020, 0.052), Dv(-s * 0.42, 0.34, -0.84), Dv(-s * 0.72, 0.66, 0.10)), L(s * 0.30, -0.52 - d, -0.05), Dv(s * 0.6, -0.8, 0.1), 0.31)

    # ------------------------------------------------ the lane
    if w in LANE:
        ln = need("lane")
        ln.set(True, door=0.92 if w in ("hook",) else 0.0, gap=0.62 if w == "walk" else 0.0)
        light(5.2, (0.06, 0.80, -0.62), 1.55, 0.02)
        corner = at(CX, CY)
        if w == "hook":
            H_ = at(0, YD + 0.30, 0, 0.06)
            p = nb(H_, up(H_, -1, 1, 1), smile=0.38 + 0.12 * ease(t, T("half1") - 0.4, T("half1") + 0.5), yaw=-0.05)
            hero = p.eye
            F(0, (-0.9, YD - 1.9, 1.9), (0, YD, 1.3), 0.7, 14, PALE)
        if w == "both":
            H_ = at(0.16, -3.2, -0.10, 0.02)
            k = ease(t, T("both1") - 0.35, T("both1") + 0.20)
            man("old", H_, both=ease(t, T("both1") + 0.05, T("both1") + 0.60))
            mine(k, 0.155, -0.095, q=1.0)
            hero, wide = V3((0.16, -3.3, 1.5)), 1.0
            F(0, (-0.7, -5.4, 2.0), (0.1, -3.2, 1.3), 0.8, 11, PALE), F(1, L(0, 0.35, -0.10), L(0, -0.06, -0.55), 0.5, 2.6, PALE)
        if w == "kids":
            for i, n in enumerate(("ka", "kb")):
                x_, y_, z_, a_ = -LW - 0.34, 4.02 + 0.66 * i, 4.26 + 0.03 * abs(S(5 * t + i)), PI / 2 - 0.62
                H_ = at(x_, y_, a_, z_)
                h_ = 0.10 * S(2 * PI * 1.4 * t + i)
                need(n).stand(x_, y_, a_, z_, 0.24, 0.0, 0.10 * (1 - 2 * i), hands=tuple(H_ @ G(V3((s * 0.235, -0.13, 0.985)), V3((s * 0.16 + h_, -0.05, 0.98)), V3((0, -1, 0.05))) for s in (-1, 1)), hint=(0.8, 0.2, -0.6), face=dict(smile=0.75, lids=0.95 - 0.9 * blink(i)))
            hero, wide = V3((-LW - 0.3, 4.3, 5.1)), 1.6
            F(0, (0.4, 2.2, 5.0), (-1.4, 4.3, 5.0), 0.8, 60, GOLD)
        if w == "walk":
            H_ = at(-LW - 0.40, -3.95, PI / 2, 0.06)
            sl = S(2 * PI * 0.62 * t)
            k = ease(t, T("walking") + 0.25, T("walking") + 0.65)       # it stops waving and turns after me
            nb(H_, H_ @ G(V3((-0.165, -0.560, 1.375)), V3((-0.06 + 0.30 * sl * (1 - k), -0.10, 0.98)), V3((-0.72 + 1.5 * k, -0.68, 0.05))), hint=(0.4, 0.2, -0.9))
            hero = V3((-LW + 0.12, -4.12, 1.45)) if T("one1") - 0.6 < t < T("walking") + 0.2 else V3((-0.2, -2.0, 1.4))
            wide = 1.4
            F(0, (0.4, -5.6, 2.1), (-LW, -4.1, 1.35), 0.6, 18, PALE)
        if w == "bread":
            carry()
            nb(corner, corner @ G(V3((-0.262, -0.03, 0.80)), V3((-0.05, -0.12, -0.99)), V3((0.98, 0.05, -0.05))), smile=0.30, yaw=-0.10)
            hero, wide = V3((LW, 0, 1.4)), 2.4
            F(0, (0.2, -1.5, 2.0), (1.1, 0.1, 1.3), 0.7, 18, PALE), F(1, L(0, 0.40, -0.12), L(0, -0.2, -0.56), 0.5, 2.0, PALE)
        if w in ("ask1", "ask1b", "gave", "left", "hands", "smile"):
            F(0, (0.15, -1.35, 2.0), (1.1, 0.1, 1.35), 0.7, 17 if w != "smile" else 10, PALE)
            tm = min(t, T("c1")) if w == "ask1" else T("c1") if w == "ask1b" else t
            offer = lambda lift=0.0: corner @ G(V3((-0.185, -0.455, 1.035 + lift)), V3((0.02, -0.985, 0.12)), V3((0.10, 0.10, 0.98)))    # noqa: E731
            hang = corner @ G(V3((-0.262, -0.03, 0.80)), V3((-0.05, -0.12, -0.99)), V3((0.98, 0.05, -0.05)))
            if w in ("ask1", "ask1b"):
                k = ease(tm, T("excuse") + 0.55, T("excuse") + 1.25)
                a, b = hang, offer(0.010 * S(2.2 * tm))
                h_ = tr(a.to_translation().lerp(b.to_translation(), k)) @ a.to_quaternion().slerp(b.to_quaternion(), k).to_matrix().to_4x4()
                p = nb(corner, h_, GIVE, yaw=-0.17, tilt=0.05, smile=0.34, lean=0.05 * k)
                hero = p.eye
                need("bun").set(tr(L(0, -0.44, -0.62)) @ rot(math.atan2(cam3[1][0], cam3[0][0]), 4, "Z"))
            if w == "gave":
                g0 = ease(t, t0 - 0.10, T("gave") + 0.15)
                sh_ = ease(t, T("kept") - 0.12, T("kept") + 0.10)
                y_ = ease(t, T("kept") + 0.12, t1 + 0.1)
                H_ = at(CX + 0.10 * y_, CY + 0.20 * y_)
                o = H_ @ G(V3((-0.185, -0.455 + 0.10 * y_, 1.035)), V3((0.02, -0.985, 0.12)), V3((0.10, 0.10, 0.98)))
                nb(H_, o, tuple(tuple(a + (b - a) * sh_ for a, b in zip(p_, q_)) if isinstance(p_, tuple) else p_ + (q_ - p_) * sh_ for p_, q_ in zip(GIVE, SHUT)), yaw=-0.22, nod=0.10, smile=0.34 + 0.2 * sh_)
                pc = o @ V3((0, -0.030, 0.088))                 # my hand lies down in his
                Fm = V3((0.34, 0.92, -0.14)).normalized()
                wr = pc + V3((0.0, 0, 0.022)) - Fm * 0.092 + (L(-0.20, -0.42, -0.30) - pc) * (1 - g0)
                h = need("myl")
                h.set((0.16 + 0.35 * sh_,) * 4, 0.20 + 0.2 * sh_)
                h.place(G(wr, Fm, V3((0.05, -0.12, -0.99))), L(-0.24, -0.50, -0.06), Dv(-0.6, -0.8, 0.1), 0.31)
                hero = pc
                F(1, L(0.0, 0.40, -0.10), pc, 0.5, 5.0, PALE)
            if w == "left":
                p = nb(corner, up(corner, -1, 1, 1), yaw=-0.14, smile=0.42 + 0.12 * ease(t, T("left"), T("left") + 0.5))
                k = ease(t, T("left") - 0.75, T("left") - 0.10)         # and there is another one now, in my sleeve
                if k > 0:
                    h = need("ol")
                    h.set(*FLAT)
                    a = corner @ V3((0.16 - 0.275 * k, -0.02 - 0.42 * k, 1.17 + 0.12 * k))
                    h.place(G(a, corner.to_3x3() @ V3((-0.10 * (1 - k) - 0.26 * v * k, -0.15, 0.97)), V3((0.02, -0.99, -0.12))), corner @ V3((0.24, 0.10, 1.24)), V3((0.55, 0.10, -0.85)), 0.25)
                hero = p.eye
            if w == "hands":
                d = ease(t, T("put") - 0.05, T("put") + 0.60)
                k, kk = ease(t, T("both2") - 0.40, T("both2") + 0.15), ease(t, T("one2") - 0.30, T("one2") + 0.25)
                if k <= 0:
                    carry(0.75 * d)
                else:
                    mine(k, 0.165, -0.115)
                p = nb(corner, up(corner, -1, kk, ease(t, T("one2") + 0.2, T("one2") + 0.6)), yaw=-0.17, smile=0.30)
                hero = p.eye
                F(1, L(0, 0.40, -0.12), L(0, -0.12, -0.56), 0.5, 2.2, PALE)
            if w == "smile":
                k = ease(t, T("other") - 0.05, T("other") + 0.35) - ease(t, T("smiled") - 0.35, T("smiled") - 0.05)
                p = nb(corner, up(corner, -1, 1, 0.8), yaw=-0.24 + 0.12 * k, smile=0.18 + 0.62 * ease(t, T("smiled") - 0.05, T("smiled") + 0.65), gaze=(16 * k, -3 * k), tilt=0.04)
                hero = p.eye
        if w == "reveal":
            light(4.2, (-0.34, -0.08, -0.94), 1.55, 0.06)
            hp = max(0.0, t - (T("e3_e") + 0.10))                # he hops away, backwards, on one foot
            n = min(3.0, hp / 0.34)
            i, q = int(n), n - int(n)
            y_ = CY + 0.50 * (i + (q * q * (3 - 2 * q) if n < 3 else 0))
            z_ = 0.11 * 4 * q * (1 - q) if n < 3 else 0.0
            sq = 0.05 * max(0, 1 - abs(q - 0.02) / 0.16) if 0 < n < 3 else 0.0
            H_ = at(LW + 0.004, y_, 0, z_)
            nb(H_, up(H_, -1, 1, 0.7), smile=0.3, feet=((-0.060, 0.02, 0, 0), (0.095, -0.02, 0, 0)), drop=0.02 + sq)
            for k_, o in enumerate(need("track")):               # a print is there once he has stood on it and left
                o.hide_render = n < k_ + 0.35
            gr = 0.03 + 0.05 * ease(t, t0, t1)
            need("sand").set((LW + 0.030, CY + 0.02, 0.012), t, gr, 1.25, 0.55 * (1 - ease(t, T("e3_e") + 0.1, T("e3_e") + 0.45)))
            hero, wide = V3((LW + 0.1, y_, 1.2)), 1.2
            F(0, (4.0, 0.9, 2.6), (1.1, 0.35, 1.0), 0.8, 52, GOLD)
        if w == "long":
            light(4.8, (0.40, 0.02, -0.92), 1.55, 0.05)
            carry()
            hero, wide = V3((6.0, 1.0, 1.2)), 2.0
            F(1, L(0, 0.40, -0.12), L(0, -0.2, -0.56), 0.5, 2.0, PALE)
        if w == "run":
            hero, wide = V3((0, 0, 1.5)), 2.0
    # ------------------------------------------------ the baker
    if w == "baker":
        need("oven").set(True, t)
        light(4.6, (-0.25, 0.70, -0.66), 1.25, 0.0)
        H_ = at(OX - 0.20, 1.02, 0.08, 0.02 * abs(S(4 * t)))
        k = ease(t, T("baker") - 0.20, T("baker") + 0.25)
        p = man("bak", H_, both=0.45 + 0.55 * k, smile=0.55)
        hero = p.eye
        F(0, (OX - 0.5, -0.55, 1.95), (OX - 0.2, 1.0, 1.45), 0.6, 15, GOLD)
    # ------------------------------------------------ the mirrors
    if w in SHOP:
        need("shop").set(True)
        light(5.0, (0.30, 0.62, -0.72), 1.25, 0.0)
        glass = at(MX - 0.0008, 0)
        if w == "shop":
            H_ = at(MX - 1.95, 0.10, -0.12, 0.0)
            man("sell", H_, both=ease(t, t0 + 0.1, t0 + 0.6))
            hero, wide = V3((MX - 1.6, 0.1, 1.4)), 1.0
            F(0, (MX - 2.4, -2.0, 2.2), (MX - 1.9, 0.1, 1.3), 0.8, 26, PALE)
        if w in ("ask2", "ask2b", "side"):
            tm = min(t, T("c2")) if w == "ask2" else T("c2") if w == "ask2b" else t
            v = S(2 * PI * 0.95 * tm) if w != "side" else S(2 * PI * 0.95 * (T("c2") + (t - t0))) * (1 - ease(t, T("man") - 0.6, T("man")))
            k = ease(tm, T("two") - 0.35, T("two") + 0.15) if w == "ask2" else 1.0
            G_, kw = glass, {}
            if w == "side":                                      # once I see him from the side there is no point in standing there
                n = min(1.0, max(0.0, (t - T("man") + 0.30) / 0.40))
                n = n * n * (3 - 2 * n)
                G_ = at(MX - 0.0008 - 0.165 * n, 0.0, -0.06 * n, 0.07 * 4 * n * (1 - n))
                if n > 0:
                    kw = dict(feet=((-0.060, 0.02, 0, 0), (0.095, -0.02, 0, 0)))
            p = nb(G_, up(G_, -1, k, 1), smile=0.40, yaw=0.0 if w != "side" else -0.10 * n, **kw)
            hero = p.eye
            F(0, (MX - 1.3, -1.7, 2.1), (MX, 0, 1.3), 0.8, 14, PALE)
        if w in ("took", "glassy"):
            g_ = got = max(0.0, t - T("got2"))
            sh_ = ease(t, T("got2") + 0.35, T("got2") + 0.60)
            off = G(V3((-0.200, -0.430, 1.060)), V3((0.02, -0.985, 0.12)), V3((0.10, 0.10, 0.98)))
            o = glass @ off
            p = nb(glass, o, tuple(tuple(a + (b - a) * sh_ for a, b in zip(p_, q_)) if isinstance(p_, tuple) else p_ + (q_ - p_) * sh_ for p_, q_ in zip(GIVE, SHUT)), smile=0.36 + 0.34 * ease(t, T("glass") + 0.3, T("got2") + 0.6), nod=0.06)
            pc = o @ V3((0, -0.030, 0.088))
            Fm = V3((0.30, 0.94, -0.16)).normalized()
            k = ease(t, t0 - 0.05, T("took") + 0.35) if w == "took" else 1.0
            h = need("myl")
            h.set((0.16 + 0.35 * sh_,) * 4, 0.20 + 0.2 * sh_)
            h.place(G(pc + V3((0, 0, 0.022)) - Fm * 0.092 + (L(-0.20, -0.44, -0.30) - pc) * (1 - k), Fm, V3((0.05, -0.12, -0.99))), L(-0.24, -0.50, -0.06), Dv(-0.6, -0.8, 0.1), 0.31)
            tap = V3((MX - 0.0035, -0.680, 1.165))                # where his other hand seems to be, the glass is in the way
            kr = ease(t, T("took") + 0.10, T("took") + 0.85) if w == "took" else 1.0
            bump = 0.0 if w == "took" else 0.022 * max(0.0, S(2 * PI * 1.55 * (t - t0))) * (1 - ease(t, T("glass") + 0.35, T("glass") + 0.75))
            Fr = V3((0.80, 0.56, -0.20)).normalized()
            h = need("my")
            h.set((0.06, 0.05, 0.08, 0.14), 0.16)
            h.place(G(tap - Fr * (0.180 + bump) + (L(0.24, -0.46, -0.30) - tap) * (1 - kr), Fr, V3((0.22, -0.40, -0.88))), L(0.27, -0.50, -0.06), Dv(0.6, -0.8, 0.1), 0.31)
            hero = pc.lerp(tap, ease(t, T("warm") + 0.3, T("glass") - 0.3)) if w == "took" else tap.lerp(p.eye, ease(t, T("got2"), T("got2") + 0.5))
            F(0, (MX - 1.2, -1.3, 2.2), (MX - 0.1, -0.2, 1.2), 0.8, 11, PALE)
        if w == "clever":
            n = min(1.0, max(0.0, (t - t0 - 0.10) / 0.40))
            x_ = -0.166 - 0.30 * n * n * (3 - 2 * n)
            H_ = at(MX + x_, 0.0, -0.10, 0.09 * 4 * n * (1 - n))
            k = ease(t, T("mother") - 0.6, T("mother") + 0.2)
            p = nb(H_, up(H_, -1, 1 - ease(t, t0 + 0.2, t0 + 0.9), 0.4), feet=((-0.060, 0.02, 0, 0), (0.095, -0.02, 0, 0)), yaw=-0.42, nod=0.05 * k, tilt=0.05 + 0.07 * k, smile=0.40 + 0.25 * k, lean=0.05 + 0.07 * k)
            need("sand").set((MX + x_ + 0.02, 0.02, 0.012), t, 0.03 + 0.02 * z01, 1.25, 0.35 * ease(t, t0 + 0.5, t0 + 0.9))
            hero = p.eye
            F(0, (MX - 1.5, -1.5, 2.1), (MX - 0.4, 0, 1.3), 0.8, 15, PALE)
    # ------------------------------------------------ home
    if w == "stairs":
        need("home").set(stairs=True)
        light(3.0, (0.75, 0.35, -0.42), 1.25, 0.40)
        hero, wide = V3((HX + 20, 4.6, 3.2)), 2.0
        F(0, (HX + 20, 4.7, 4.3), (HX + 20, 3.0, 1.6), 0.6, 60, GOLD)
    if w in HOME:
        need("home").set(room=True)
        light(3.0, (0.75, 0.35, -0.42), 0.75, 0.20)
        F(0, (HX - 0.3, 1.7, 2.6), (HX, 0.8, 1.0), 1.6, 62, (1.0, 0.82, 0.58)), F(1, (HX - 0.6, -2.7, 2.4), (HX, 0, 1.2), 1.2, 40, (1.0, 0.88, 0.70))
        H_ = at(HX, 0.30, 0, 0.06)
        k = 0.0 if w == "room" else ease(t, T("back") - 0.35, T("back") + 0.15) if w == "mom" else 1.0
        if w == "dont":                                          # her last wave runs into his first
            v = S(2 * PI * 0.95 * (t - T("end")))
        p = need("mom")
        p.g.hands[0].set(*FLAT)
        p.pose(H_, dict(yaw=-0.05, lids=0.95 - 0.9 * blink(1.1), jaw=says["mom"], smile=0.36 + 0.10 * k), hands=(up(H_, -1, k, 1), None), hint=(0.70, 0.25, -0.70))
        hero = p.eye
        if w == "room":
            mine(ease(t, T("both3") - 0.30, T("both3") + 0.25), 0.170, -0.120, q=1.0)
            F(2, L(0, 0.40, -0.12), L(0, -0.12, -0.56), 0.5, 1.8, PALE)
            wide = 1.6
        if w == "mom":
            hero = p.eye.lerp(V3((HX + 0.26, 0.10, 1.5)), ease(t, T("h2_e"), T("h2_e") + 0.6))
    # ------------------------------------------------ the lens
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide * 1.5
    d.focus_distance = focus(st, f)


def focus(st, f):
    from mathutils import Vector as V3
    return max(0.10, -(f["cam"].inverted() @ V3(st.hero)).z)


CHOICES = [dict(id="c1", title="WHAT DO YOU DO?", a="HELP HIM", b="“BOTH HANDS, PLEASE”", wrong="a", rewind="rw1", again="e1-0.15"), dict(id="c2", title="IS ALL OF HIM THERE?", a="YES", b="NO", wrong="a", rewind="rw2", again="g1-0.15")]
BLACK = [("got1+1.60", "rw1"), ("got2+1.50", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+1.65", "rw2")]
PAIRS = [("nb", "lane"), ("nb", "shop"), ("mom", "home"), ("bak", "oven"), ("old", "lane"), ("sell", "shop"), ("kids", "lane"), ("hand", "nb"), ("hand", "shop"), ("hand", "bread"), ("ol", "nb"), ("ol", "lane"), ("hand", "lane")]


def movers(st):
    import bpy
    import wadi as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    man = lambda b: [o for o in M.fam(b.g.root) + M.fam(b.h.root) + [o for q in b.g.hands for o in M.fam(q.root)] + [o for q in list(b.g.arms) + list(b.g.leg) for e in q for o in M.fam(e)] if o.type in ("MESH", "CURVE")]    # noqa: E731
    kid = lambda b: mesh(b.g.root, b.h.root, *[q.root for q in b.g.hands])    # noqa: E731
    return dict(nb=man(g["nb"]), mom=man(g["mom"]), bak=man(g["bak"]), old=man(g["old"]), sell=man(g["sell"]), kids=kid(g["ka"]) + kid(g["kb"]), hand=g["my"].objs() + g["myl"].objs(), ol=g["ol"].objs(),
                bread=mesh(g["bun"].root), lane=mesh(g["lane"].root), shop=mesh(g["shop"].root), home=mesh(g["home"].root, g["home"].stairs), oven=mesh(g["oven"].root)), ("nb_", "mom_", "bk_", "al_", "se_", "ka_", "kb_", "my", "ol", "l_", "h_", "wd_")

CAPS = []
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(kind, at, to, vol, start=0.02, fade=0.35, fadein=0.01):
    """The little lute tune: whole when nobody is missing anything, with every second note gone when he is there."""
    return (f"oud_{kind}", at, to, vol, dict(loop=False, start=start, fade=fade, fadein=fadein))


STREET = lambda a, b, v=0.26, start=0.0: ("wadi_lane", a, b, v, dict(LOOP, start=start))    # noqa: E731
HOUSE = lambda a, b, v=0.22: ("home_mud", a, b, v, dict(LOOP))    # noqa: E731

MIX = [
    # the town, and the half that lives in it
    STREET("0", "baker-0.30", 0.26, 0.0), tune("half", "0", "b1-0.10", 0.30), tune("whole", "b1-0.10", "b2-0.10", 0.30, 0.02),
    ("oven_mud", "baker-0.30", "kids-0.40", 0.30, dict(LOOP)), STREET("kids-0.40", "got1+1.60", 0.26, 3.0), tune("half", "one1-0.10", "d1-0.20", 0.26, 0.02),
    # bread, a corner, a hand
    one("hop_one", "corner-0.32", 0.9, 0.16, 0.40), tune("half", "s1-0.10", "c1+0.40", 0.17, 7.70, 0.8), one("grip_pull", "kept", 1.5, 0.62, 0.10), one("sheet_throw", "left-0.55", 1.2, 0.15),
    ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE), STREET("rw1+1.5", "f1-0.15", 0.24, 6.0), one("bread_down", "put+0.42", 1.0, 0.50, 0.05),
    ("sand_run", "nothing-0.10", "e3_e+0.30", 0.34, dict(LOOP, fadein=0.5, fade=0.4)), one("hop_three", "e3_e+0.10", 1.7, 0.60),
    # the mirrors
    STREET("f1-0.15", "got2+1.50", 0.22, 9.0), tune("whole", "f1-0.05", "s3-0.20", 0.24, 0.02), tune("whole", "f2-0.10", "c2+0.40", 0.17, 7.70, 0.8), one("glass_tip", "glass-0.10", 1.6, 0.62, 0.05), one("grip_pull", "got2+0.42", 1.5, 0.62, 0.10),
    ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE), STREET("rw2+1.5", "h1-0.15", 0.22, 2.0), one("mirror_turn", "man-0.10", 3.4, 0.25, 1.00), ("sand_run", "man+0.2", "h1-0.15", 0.20, dict(LOOP, fadein=0.6, fade=0.1)), one("hop_one", "man+0.10", 0.9, 0.40, 0.40), one("hop_one", "s4+0.30", 0.9, 0.46, 0.40),
    # home
    STREET("h1-0.15", "stairs-0.45", 0.30, 5.0), one("run_mud", "h1-0.15", 1.72, 0.60), one("stairs_mud", "stairs-0.45", 1.42, 0.55), HOUSE("stairs-0.45", "end", 0.24),
    tune("whole", "h2-0.10", "v1+0.20", 0.26, 0.02, 0.5), tune("half", "hand2-0.10", "end", 0.26, 0.02, 0.05), ("wadi_lane", "end-1.6", "end", 0.16, dict(LOOP, fadein=1.4)),
]
SOUND = dict(drone=[("0", 0.05), ("one1", 0.16), ("d1", 0.08), ("s1", 0.20), ("c1", 0.34), ("w1", 0.30), ("got1+1.6", 0.0), ("rw1+1.6", 0.24), ("e3", 0.34), ("f1", 0.12), ("s3", 0.22), ("c2", 0.36), ("w2", 0.32), ("got2+1.5", 0.0), ("rw2+1.6", 0.26), ("man", 0.36), ("h1", 0.24), ("h2", 0.05), ("v1_e", 0.18), ("end", 0.05)],
             booms=[("kept", 0.30), ("left", 0.34), ("nothing", 0.30), ("glass", 0.26), ("got2+0.42", 0.32), ("man", 0.34), ("hand2", 0.20)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[])
EP = dict(
    slug="halfway", look="wadi", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=CHOICES,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    spoken={},
    say=SAY,
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
