"""Nightmare Minutes EP75, decision: There's Nothing on This Road (after the nurikabe of Kyushu, Japan: at night the road turns into a wall, and a stick tapped at its foot makes it go). No gore.
It is only ever seen where the rain runs down it. Clues for the first question: ten toes at the bottom. For the second: it stepped BACK, toward us, so it has its back to us; and it is shaking."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

HX = 160.0                                                      # the practice hall
YA = 0.80                                                       # where it stands before it steps back; after that: 0
ST = (-1.42, -0.55, 0.05)                                       # the flat stone for the rice ball


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -150 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


SHOTS = (("0", "b1-0.15", "hook"), ("b1-0.15", "drum-0.15", "walk"), ("drum-0.15", "b2-0.12", "drum"), ("b2-0.12", "rude-0.20", "teach"), ("rude-0.20", "b4-0.15", "tell"), ("b4-0.15", "c0-0.15", "hover"), ("c0-0.15", "w1-0.10", "ask1"),
         ("w1-0.10", "leaned-0.35", "high"), ("leaned-0.35", "rw1", "lean"), ("rw1", "d1-0.15", "ask1b"), ("d1-0.15", "jumped-0.12", "low"), ("jumped-0.12", "d2-0.10", "jump"), ("d2-0.10", "back-0.25", "still"), ("back-0.25", "e1-0.15", "step"),
         ("e1-0.15", "e2-0.15", "hand"), ("e2-0.15", "e3-0.15", "knock"), ("e3-0.15", "one2+0.75", "lamps"), ("one2+0.75", "w2-0.10", "ask2"), ("w2-0.10", "free-0.15", "tap2"), ("free-0.15", "rw2", "free"), ("rw2", "f1-0.15", "ask2b"),
         ("f1-0.15", "stopped-0.35", "sit"), ("stopped-0.35", "f2-0.15", "calm"), ("f2-0.15", "isnt-0.40", "night"), ("isnt-0.40", "g1-0.15", "none"), ("g1-0.15", "toes-0.30", "prints"), ("toes-0.30", "g2-0.15", "toes"),
         ("g2-0.15", "h1-0.15", "front"), ("h1-0.15", "gone-0.55", "rice"), ("gone-0.55", "h2-0.15", "gone"), ("h2-0.15", "tonight-0.25", "soggy"), ("tonight-0.25", "end", "again"))
ROOM = ("drum", "teach", "tell")
FAR_ = ("walk", "hook", "again")                                # shots that stand somewhere else on the road


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T("end")


# ---------------------------------------------------------------- the cameras
def _camera():
    import dstage
    T = dstage.Clock(dict(slug="thinair"))
    A1 = ((0.10, -2.95, 1.25), (0.02, 1.05, 0.60), 20)
    A2 = ((0.06, -2.75, 1.18), (0.04, 1.25, 0.55), 21)
    A = {
        "hook": (("0", (0.05, -3.55, 1.30), (0.05, 6.0, 1.42), 21), ("cant-0.10", (0.05, -0.02, 1.30), (0.05, 9.0, 1.42), 21), ("cant+0.10", (0.06, 0.05, 1.28), (0.05, 9.0, 1.50), 21), ("cant+0.42", (0.03, -0.10, 1.29), (0.04, 9.0, 1.40), 21), ("1", (0.03, -0.12, 1.29), (0.05, 9.0, 1.40), 22)),
        "walk": (("0", (1.00, -22.5, 1.02), (-0.02, -19.2, 0.98), 27), ("1", (0.95, -20.3, 1.00), (-0.02, -16.8, 0.98), 28)),
        "drum": (("0", (HX + 0.02, -0.62, 1.42), (HX, 0.46, 1.10), 24), ("1", (HX + 0.02, -0.56, 1.41), (HX, 0.46, 1.10), 25)),
        "teach": (("0", (HX - 0.25, -2.10, 1.36), (HX - 0.62, 0.20, 1.22), 28), ("1", (HX - 0.34, -1.55, 1.38), (HX - 0.68, 0.20, 1.30), 29)),
        "tell": (("0", (HX - 0.20, -1.42, 1.40), (HX - 0.66, 0.30, 1.30), 28), ("tap0-0.35", (HX - 0.18, -1.36, 1.40), (HX - 0.60, 0.30, 1.28), 28), ("1", (HX - 0.18, -1.26, 1.40), (HX - 0.58, 0.30, 1.28), 28)),
        "hover": (("0", (0.0, -0.30, 1.28), (0.05, 1.0, 1.30), 24), ("1", (0.0, -0.36, 1.28), (0.05, 1.0, 1.24), 24)),
        "ask1": (("0", (0.10, -2.55, 1.20), (0.0, 0.85, 3.00), 22), ("rain+0.30", (0.10, -2.60, 1.20), (0.0, 0.85, 2.95), 22), ("c1-0.15", *A1), ("1", *A1)),
        "ask1b": (("0", *A1), ("1", *A1)),
        "high": (("0", (0.02, -0.55, 1.28), (0.06, 0.80, 1.78), 24), ("1", (0.0, -0.62, 1.27), (0.06, 0.80, 1.95), 23)),
        "lean": (("0", (0.0, -2.05, 1.12), (0.0, 0.8, 2.30), 21), ("who", (0.0, -2.10, 1.06), (0.0, 0.7, 1.95), 21), ("got1", (0.0, -2.05, 1.05), (0.0, 0.7, 1.88), 22), ("1", (0.0, -2.05, 1.04), (0.0, 0.7, 1.92), 24)),
        "low": (("0", (0.20, -0.70, 1.02), (0.62, 0.72, 0.22), 25), ("1", (0.22, -0.66, 0.98), (0.64, 0.74, 0.20), 26)),
        "jump": (("0", (0.12, -4.55, 0.55), (-0.10, 0.6, 1.02), 21), ("1", (0.12, -4.40, 0.55), (-0.10, 0.6, 1.00), 21)),
        "still": (("0", (0.35, 3.05, 1.05), (-0.05, -1.0, 0.92), 27), ("1", (0.28, 2.75, 1.05), (-0.05, -1.0, 0.92), 28)),
        "step": (("0", (-2.05, -2.75, 0.58), (0.28, 0.05, 0.66), 22), ("1", (-2.10, -2.95, 0.58), (0.22, -0.25, 0.66), 22)),
        "hand": (("0", (0.78, -1.02, 0.86), (-0.28, -0.14, 0.86), 31), ("1", (0.74, -0.98, 0.86), (-0.30, -0.16, 0.85), 33)),
        "knock": (("0", (-0.22, -1.90, 1.22), (0.10, 0.3, 1.62), 25), ("other-0.10", (-0.20, -1.85, 1.22), (0.12, 0.3, 1.60), 25), ("1", (-0.16, -1.55, 1.24), (0.24, 1.6, 1.72), 26)),
        "lamps": (("0", (-0.35, -2.30, 1.40), (0.75, 20.0, 2.5), 33), ("1", (-0.30, -2.10, 1.38), (0.75, 20.0, 2.4), 36)),
        "ask2": (("0", (0.06, -2.95, 1.20), (0.04, 1.25, 0.72), 21), ("c2-0.10", *A2), ("1", *A2)),
        "ask2b": (("0", *A2), ("1", *A2)),
        "tap2": (("0", (0.10, -1.65, 1.10), (0.50, 0.10, 0.42), 23), ("more+0.35", (0.10, -1.65, 1.10), (0.50, 0.10, 0.42), 23), ("1", (0.06, -1.75, 1.16), (0.12, 1.5, 0.95), 22)),
        "free": (("0", (0.0, -1.60, 1.24), (0.06, 6.0, 1.38), 23), ("everybody", (0.0, -1.62, 1.24), (0.06, 6.0, 1.45), 24), ("1", (0.0, -1.66, 1.22), (0.06, 4.0, 1.75), 24)),
        "sit": (("0", (0.25, -3.10, 0.98), (0.0, 0.0, 0.98), 27), ("sat", (0.22, -3.00, 0.92), (0.0, 0.0, 0.88), 27), ("1", (0.18, -2.80, 0.80), (0.0, 0.0, 0.76), 27)),
        "calm": (("0", (0.10, -1.95, 0.72), (0.0, -0.1, 0.72), 28), ("1", (0.08, -1.80, 0.72), (0.0, -0.1, 0.74), 29)),
        "night": (("0", (0.14, -2.75, 0.92), (0.0, 0.2, 1.24), 23), ("1", (0.02, -2.60, 0.92), (0.0, 0.2, 1.26), 23)),
        "none": (("0", (-6.8, -10.4, 6.4), (2.6, 9.0, 0.5), 25), ("1", (-7.6, -11.8, 7.4), (3.4, 10.0, 0.5), 24)),
        "prints": (("0", (0.35, -5.6, 1.70), (0.05, 5.0, 0.85), 23), ("prints", (0.30, -4.4, 1.80), (0.03, 2.0, 0.42), 23), ("1", (0.18, -3.05, 1.92), (0.0, 0.65, 0.05), 24)),
        "toes": (("0", (0.20, -1.80, 1.70), (-0.74, 0.25, 0.22), 25), ("toes+0.25", (0.24, -1.30, 1.70), (-0.76, 0.62, 0.18), 25), ("1", (0.26, -0.95, 1.68), (-0.78, 0.82, 0.14), 25)),
        "front": (("0", (-0.95, 5.70, 1.55), (0.10, 0.0, 1.25), 26), ("front-0.40", (-0.70, 5.10, 1.45), (0.05, 0.0, 1.15), 26), ("1", (-0.12, 3.15, 1.15), (0.0, -0.6, 0.86), 27)),
        "rice": (("0", (ST[0] + 0.40, ST[1] - 0.86, 0.66), (ST[0] + 0.02, ST[1] + 0.03, 0.12), 30), ("1", (ST[0] + 0.36, ST[1] - 0.80, 0.62), (ST[0] + 0.02, ST[1] + 0.03, 0.12), 31)),
        "gone": (("0", (ST[0] + 0.36, ST[1] - 0.80, 0.62), (ST[0] + 0.02, ST[1] + 0.03, 0.12), 31), ("1", (ST[0] + 0.35, ST[1] - 0.78, 0.61), (ST[0] + 0.02, ST[1] + 0.03, 0.12), 31)),
        "soggy": (("0", (ST[0] + 0.42, ST[1] - 0.92, 0.46), (ST[0] + 0.02, ST[1] + 0.10, 0.17), 30), ("1", (ST[0] + 0.40, ST[1] - 0.86, 0.44), (ST[0] + 0.02, ST[1] + 0.10, 0.18), 31)),
        "again": (("0", (0.05, -7.60, 1.30), (0.05, 2.0, 1.40), 21), ("tip", (0.05, -4.60, 1.30), (0.05, 5.0, 1.42), 21), ("1", (0.05, -3.60, 1.30), (0.05, 6.0, 1.42), 21)),
    }
    K = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        for i, (k, p, q, ln) in enumerate(A[w]):
            x = t0 if k == "0" else t1 - 0.001 if k == "1" else T(k)
            K.append((f"{x:.4f}", *look(p, q, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
    return K


# ---------------------------------------------------------------- the set
def build(st):
    import bpy
    import birch as BI
    import nstage
    import tambo as M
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
    nt = sc.world.node_tree                                     # the sky as I see it (in the water too), and the light it gives
    lp, mx, mr = (nt.nodes.new("ShaderNode" + q) for q in ("LightPath", "Math", "MapRange"))
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    nt.links.new(mx.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}
    st.make = dict(road=lambda: M.Road(m, random.Random(3)), wall=lambda: M.Wall(m), rain=lambda: M.SL.Regen(4200, ((-9, 9), (-6, 26), (0, 8))), spl=lambda: M.Splash(m), burst=lambda: M.Burst(m), oth=lambda: M.Other(m),
                   hall=lambda: M.Hall(m, sc), sen=lambda: M.Sensei(m), mio=lambda: M.mio(m), ich=lambda: M.Ich(m), bro=lambda: M.Brolly(m), b1=lambda: M.Bachi(m, "tb_b1"), b2=lambda: M.Bachi(m, "tb_b2"), oni=lambda: M.Onigiri(m),
                   my=lambda: M.myarm(m), hr=lambda: M.myarm(m, "hr_", 1, "tb_indigo", "tb_white"), hl=lambda: M.myarm(m, "hl_", -1, "tb_indigo", "tb_white"), mi=lambda: M.mioarm(m), ml=lambda: M.myarm(m, "ml_", -1))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for a in st.area:
        a.visible_glossy = False
    st.says = {k: BI.words(EP["slug"], v) for k, v in dict(taiko=("b3",), mio=("k1",)).items()}
    st.hero = V3((0, 0, 1.0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 40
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


GOLD, PALE, TEAL = (1.0, 0.74, 0.42), (1.0, 0.92, 0.80), (0.55, 0.86, 0.95)
FLAT = ((0.05, 0.03, 0.04, 0.09), 0.10)


def animate(st, f):
    import tambo as M
    import birch as BI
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
    off = dict(road=lambda q: q.set(False), wall=lambda q: q.set(), rain=lambda q: q.set(), spl=lambda q: q.set(), burst=lambda q: q.set(), oth=lambda q: q.hide(), hall=lambda q: q.set(False), sen=lambda q: q.hide(), mio=lambda q: q.hide(),
               ich=lambda q: q.hide(), bro=lambda q: q.set(), b1=lambda q: q.set(), b2=lambda q: q.set(), oni=lambda q: q.set(), my=lambda q: q.place(), hr=lambda q: q.place(), hl=lambda q: q.place(), mi=lambda q: q.place(), ml=lambda q: q.place())
    for k, q in st.got.items():
        off[k](q)

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            off[k](st.got[k])
            calm()
        return st.got[k]
    for a in st.area:
        a.data.energy = 0
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731

    def light(sun, d, col, amb, exp, lo, hi, mist, soft=0.05):
        st.sky(lo, hi, 1.0), BI.mist(mist)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = sun, col, soft
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, st.sc.view_settings.exposure = amb, exp

    def dusk(k=1.0, exp=0.85):
        """Rain. k: how much of the evening is left in the sky."""
        g = 0.45 + 0.55 * k
        light(0.45 * g, (0.25, 0.55, -0.8), (0.55, 0.80, 0.90), 1.5, exp, tuple(q * g for q in (0.060, 0.110, 0.120)), tuple(q * g for q in (0.020, 0.040, 0.052)), tuple(q * g for q in (0.045, 0.082, 0.090)))

    hero, wide = V3((0, 0, 1.2)), 1.0
    ON = (1,) * 7

    def out(lamps=ON, k=1.0, exp=0.85, vend=1.0, rain=0.30, back=False, prints=0.0, wet=1.0, box=None, leaf=False, homes=1.0, beam=1.6, e=260.0):
        """The road in the rain. back: we look the way we came."""
        r = need("road")
        dusk(k, exp)
        r.set(True, t, cam, lamps, vend, prints, 1.0, e=e, homes=homes, leaf=leaf)
        q = need("rain")
        y = (cam.y - 26, cam.y + 1.5) if back else (cam.y - 1.5, cam.y + 26)
        q.b = M.np.array([(cam.x - 8, cam.x + 8), y, (0, 8)] if box is None else box, float)
        q.set(t, cam, rain, beam, [l_[3] for l_, on in zip(r.lamps, lamps) if on > 0.5 and abs(l_[3].y - cam.y) < 45])
        need("spl").set(t, cam, ((-1.7, 1.7), (cam.y - 8, cam.y - 0.6)) if back else ((-1.7, 1.7), (cam.y + 0.6, cam.y + 9)), 0.50)

    def fist(q, tip, A_, sh, hint, L_=0.30, s=1, out_=(-0.35, 0.45, -0.85), stick="b1", long=0.29):
        """My hand with a stick: where its tip is and which way it points (away from my hand)."""
        A_ = V3(A_).normalized()
        g = V3(tip) - A_ * long
        Mh = M.GO.clench(q.h, g, A_, V3(out_), s, 1.0, (0.98, 1.02, 1.05, 1.09), 0.80)
        q.place(Mh, V3(sh), V3(hint), L_)
        need(stick).set(tr(g) @ A_.to_track_quat("Z", "Y").to_matrix().to_4x4())

    def shaft(top, ax):
        """My left hand round the handle of the umbrella."""
        q = need("ml")
        q.place(M.GO.clench(q.h, top - ax.normalized() * 0.685, ax, Dv(0.25, 0.0, -1.0), -1, 1.0, (0.98, 1.02, 1.05, 1.09), 0.80), L(-0.34, -0.72, -0.08), Dv(-0.8, -0.6, 0.0), 0.34)

    def kidhand(p, i, g, A_, out_):
        """A child's fist round the shaft of the umbrella."""
        return M.GO.clench(p.g.hands[i], g, A_, V3(out_), 1 if i == 0 else -1, p.k * 1.12, (1.0, 1.03, 1.06, 1.10), 0.82)

    def flat(p, i, wr, F_, n_, curl=FLAT):
        p.g.hands[i].set(*curl)
        return G(V3(wr), V3(F_), V3(n_))

    # -------------------------------------------------------------- how it moves
    shake = 0.0
    if w in ("step", "hand", "knock", "lamps", "ask2", "ask2b", "sit"):
        shake = 0.0085 * ease(t, T("d2_e") - 0.4, T("d2_e") + 0.3)
    if w in ("calm",):
        shake = 0.0085 * (1 - ease(t, T("stopped") - 0.15, T("stopped") + 0.75))
    if w == "hook":
        out()
        bump = T("cant") - 0.02
        need("wall").set(t, cam, YA, 0.42 * ease(t, bump, bump + 0.5) if t > bump else 0.0, knocks=[(0.02, 1.50, t - bump), (0.22, 1.16, t - T("cant") - 0.62)])
        top = L(-0.03, 0.43, -0.44)
        ax = Dv(0.10, 0.985, 0.03)
        need("bro").set(tr(top) @ ax.to_track_quat("Z", "Y").to_matrix().to_4x4(), YA - 0.015, t, cam)
        shaft(top, ax)
        k = ease(t, T("cant") + 0.12, T("cant") + 0.60)          # my palm against nothing
        q = need("my")
        q.h.set((0.10 - 0.07 * k, 0.07 - 0.05 * k, 0.09 - 0.06 * k, 0.15 - 0.08 * k), 0.12)
        goal = V3((0.200, YA - 0.045, 1.085))
        frm = L(0.26, -0.62, -0.42)
        fF, fn = V3((-0.10, 0.62, 0.78)).lerp(V3((0.02, 0.06, 1.0)), k), V3((-0.20, 0.72, -0.66)).lerp(V3((0.0, 1.0, -0.06)), k)
        q.place(G(frm.lerp(goal, k), fF.normalized(), fn.normalized()), L(0.30, -0.62, -0.10), Dv(0.7, -0.7, 0.1), 0.34)
        F(0, cam + V3((0.4, -0.2, 0.5)), (0.15, YA, 1.15), 0.5, 3.4, PALE), F(1, cam + V3((-0.5, -0.1, 0.1)), (0.0, YA - 0.2, 1.7), 0.5, 3.0, GOLD)
        hero, wide = V3((0.1, max(cam.y + 0.75, 4.0 * (1 - k) + 0.8 * k), 1.2)), 2.2
    if w == "again":
        ko = lambda m_, d: 1.0 if t < T(m_) + d else 0.0    # noqa: E731
        out((1, 1, 1, 1, ko("tip", 0.55), ko("nothing2", 1.02), ko("nothing2", 0.10)))
        top = L(-0.03, 0.43, -0.44)
        need("bro").set(tr(top) @ Dv(0.10, 0.985, 0.03).to_track_quat("Z", "Y").to_matrix().to_4x4(), None, t, cam)
        shaft(top, Dv(0.10, 0.985, 0.03))
        k = ease(t, T("tonight") + 0.10, T("tonight") + 0.70) * (1 - ease(t, T("nothing2") + 0.75, T("tip") + 0.45))
        q = need("my")
        q.h.set((0.10 + 0.12 * (1 - k), 0.08 + 0.10 * (1 - k), 0.10, 0.16), 0.14)
        a = 0.055 * S(2.3 * (t - T("tonight")))
        p = L(0.26, -0.62, -0.42).lerp(L(0.135 + a, -0.20, -0.66), k)
        q.place(G(p, (Dv(-0.08, 0.60, -0.78)).lerp(Dv(0.02, 0.985, -0.10), k).normalized(), Dv(-0.20, -0.62, -0.74).lerp(Dv(0.0, -0.06, -1.0), k).normalized()), L(0.30, -0.62, -0.10), Dv(0.7, -0.7, 0.1), 0.34)
        F(0, cam + V3((0.4, -0.2, 0.5)), L(0.12, -0.1, -0.75), 0.5, 3.4, PALE), F(1, cam + V3((-0.5, -0.1, 0.1)), L(0, 0.4, -0.8), 0.5, 3.0, GOLD)
        hero, wide = cam + V3((0.1, 1.0 + 3.0 * (1 - k), 0)), 2.2

    def two(y, turn=PI, walk=None, um=True, x0=-0.20, x1=0.24, mio=None, ich=None, look_=0.0, lean=0.0, sit=None, z=0.0, bend=None):
        """My sister and me side by side; I hold the umbrella over both of us. y: where we stand; turn: PI = looking along the road."""
        a, b = need("mio"), need("ich")
        c, s = C(turn), S(turn)
        W_ = lambda x, yy, zz: V3((x * c - yy * s, x * s + yy * c, zz))    # noqa: E731   own frame (y negative = in front) -> world
        zb = 0.0 if sit is None else (-0.575 * b.k * sit)
        za = 0.0 if sit is None else (-0.575 * a.k * sit)
        side = 1 if abs(turn) < 1.6 else -1                       # which of my hands is on her side
        i = 0 if side > 0 else 1                                 # she stands at x0 < x1: my hand on her side holds the shaft
        base = V3((x1, y, z + zb)) + W_((-0.115 if i == 0 else 0.115), -0.205, 0.930)
        ax = V3(((x0 - x1) * 0.42, 0, 1.0)).normalized()
        hs = [None, None]
        hn = (0.55, 0.45, -0.60)
        if um:
            hs[i] = kidhand(b, i, base, ax, W_(-0.2 if i == 0 else 0.2, -0.9, 0.1))
        kb = dict(nod=0.0, head=0.0, tilt=0.0, face=dict(lids=0.95 * (1 - blink(0.4)) + 0.02, smile=0.1), hands=tuple(hs), hint=hn, step=walk, lean=lean, sit=sit)
        kb.update(ich or {})
        ka = dict(nod=0.0, head=0.0, tilt=0.0, face=dict(lids=0.98 * (1 - blink(1.7)) + 0.02, smile=0.15), hands=(None, None), step=None if walk is None else walk * 1.18 + 0.2, lean=lean, sit=sit)
        ka.update(mio or {})
        b.stand(x1, y, turn, z + zb + M.g1(x1, y), mask=False, **kb)
        a.stand(x0, y + (0.03 if turn else -0.03), turn, z + za + M.g1(x0, y), mask=False, **ka)
        b.bag.hide_render = sit is not None
        for o in M.fam(b.g.root):
            if o.name.startswith("ich_stk"):
                o.hide_render = sit is not None
        if um:
            need("bro").set(tr(base + ax * 0.60) @ ax.to_track_quat("Z", "Y").to_matrix().to_4x4(), bend, t, cam)
        return a, b

    if w == "walk":
        out()
        s = 1.05 * u
        two(-19.6 + s, PI, walk=s, x0=-0.32, x1=0.22, mio=dict(head=0.75 * ease(t, T("sister") - 0.2, T("sister") + 0.3), nod=-0.10, face=dict(lids=0.95, smile=0.55)), ich=dict(head=-0.42 * ease(t, T("sister"), T("sister") + 0.4), face=dict(lids=0.95, smile=0.3)))
        c = V3((-0.05, -19.6 + s, 0.9))
        F(0, c + V3((1.9, -2.2, 1.6)), c, 0.8, 34, GOLD), F(1, c + V3((-1.8, -1.6, 0.8)), c, 0.8, 16, TEAL)
        hero, wide = c, 1.4

    # -------------------------------------------------------------- the practice hall
    if w in ROOM:
        light(0.1, (0, 0.3, -1), (1, 1, 1), 0.55, 0.28, (0.2, 0.2, 0.2), (0.1, 0.1, 0.1), (0.1, 0.1, 0.1))
        h = need("hall")
        sk = 0.446                                               # where the skin of the drum is
        if w == "drum":
            BE = [T("drum") + 0.02 + 0.30 * j for j in range(7)]
            hits = [max(0.0, 1 - abs(t - a) / 0.135) ** 1.3 for a in BE]
            h.set(True, max((math.exp(-14 * (t - a)) * C(60 * (t - a)) for a in BE if t >= a), default=0.0))
            for i, (nm, s) in enumerate((("hr", 1), ("hl", -1))):
                k = max(hits[i::2])
                tip = V3((HX + s * 0.065, sk - 0.008 - 0.17 * (1 - k), 1.10 + 0.20 * (1 - k)))
                A_ = V3((-s * 0.34, 0.84, 0.20)).lerp(V3((-s * 0.30, 0.42, 0.86)), 1 - k)
                fist(need(nm), tip, A_, L(s * 0.36, -0.66, -0.10), Dv(s * 0.8, -0.7, 0.0), 0.32, s, (-s * 0.35, 0.45, -0.85), "b1" if i == 0 else "b2")
            hero, wide = V3((HX, sk, 1.1)), 1.2
            F(0, (HX - 0.7, -1.0, 2.2), (HX, sk, 1.1), 0.8, 13, GOLD), F(1, (HX + 1.0, -0.8, 1.2), (HX, 0.2, 1.1), 0.7, 5, PALE)
        else:
            q = need("sen")
            jaw = BI.talk(st.says["taiko"], t)
            K_ = [T("tap0") + 0.02, T("tap0") + 0.36]
            hit = max((max(0.0, 1 - abs(t - a) / 0.15) ** 1.4 for a in K_), default=0.0)
            up = ease(t, T("tap0") - 0.75, T("tap0") - 0.20) if w == "tell" else 0.0
            h.set(True, max((0.35 * math.exp(-14 * (t - a)) * C(60 * (t - a)) for a in K_ if t >= a), default=0.0))
            X, Y, a = (HX - 0.90, 0.10, 0.28) if w == "teach" else (HX - 0.80, 0.04, 0.95)
            Mq = at(X, Y, a)
            # the stick in her right hand: upright in front of her, then against the skin of the drum
            hit_ = V3((HX - 0.33, sk - 0.008 - 0.12 * (1 - hit), 1.17 + 0.06 * (1 - hit)))
            A_ = V3((0.62, 0.76, 0.16)).lerp(Mq.to_3x3() @ V3((0.30, -0.10, 0.95)), 1 - up).normalized()
            g = (hit_ - V3((0.62, 0.76, 0.16)).normalized() * 0.29).lerp(Mq @ V3((-0.17, -0.32, 1.02)), 1 - up)
            Mh = M.GO.clench(q.g.hands[0], g, A_, Mq.to_3x3() @ V3((0.35, -0.90, 0.12)), 1, 1.0, (0.98, 1.02, 1.05, 1.09), 0.80)
            need("b1").set(tr(g) @ A_.to_track_quat("Z", "Y").to_matrix().to_4x4())
            q.g.hands[1].set((0.30, 0.34, 0.38, 0.42), 0.25)
            hip = Mq @ G(V3((0.262, -0.03, 0.80)), V3((-0.05, -0.12, -0.99)), V3((-0.98, 0.05, -0.05)))
            no = 0.10 * S(9 * (t - T("rude"))) * ease(t, T("rude") - 0.05, T("rude") + 0.1) * (1 - ease(t, T("rude") + 0.55, T("rude") + 0.8))
            to = ease(t, T("tap0") - 0.55, T("tap0") - 0.20) * (1 - ease(t, T("tap0") + 0.55, T("tap0") + 0.95)) if w == "tell" else 0.0
            q.pose(Mq, dict(yaw=(-0.20 if w == "teach" else -0.92) + no + 0.95 * to, nod=0.03 + 0.10 * to + 0.05 * jaw, tilt=0.05, lids=0.94 * (1 - blink(0.9)) + 0.02, jaw=jaw, smile=0.30, gaze=(0, 0)), hands=(Mh, hip), hint=(0.75, 0.55, -0.55))
            hero, wide = q.eye.copy(), 1.2
            F(0, (HX - 0.3, -1.5, 2.1), (X, Y, 1.35), 0.7, 18, (1.0, 0.84, 0.62)), F(1, (HX - 2.2, -0.9, 1.6), (X, Y, 1.35), 0.7, 7, TEAL)

    # -------------------------------------------------------------- the first question
    if w == "hover":
        out()
        need("wall").set(t, cam, YA, 0.55 + 0.25 * z01)
        y = 1.50 + 0.17 * S(1.0 + 3.4 * u) - 0.05 * u
        tip = V3((0.13 + 0.03 * S(2.1 * u), YA - 0.075, y))
        fist(need("my"), tip, V3((-0.22, 0.78, 0.58)), L(0.32, -0.60, -0.10), Dv(0.8, -0.6, 0.0), 0.34)
        F(0, cam + V3((0.5, -0.2, 0.5)), tip, 0.5, 3.6, PALE), F(1, cam + V3((-0.6, 0.1, 0.0)), tip, 0.5, 2.0, GOLD)
        hero, wide = tip, 1.4
    if w in ("ask1", "ask1b"):
        out()
        need("wall").set(t, cam, YA, 0.45 + 0.65 * ease(t, t0, T("closely")) if w == "ask1" else 1.1)
        hero, wide = V3((0.0, YA, 1.2)), 3.0
    if w == "high":
        out()
        a = T("high") + 0.02
        hits = max(max(0.0, 1 - abs(t - q) / 0.13) ** 1.4 for q in (a, a + 0.30))
        need("wall").set(t, cam, YA, 1.0, lean=0.25 * ease(t, a + 0.35, t1 + 0.3), knocks=[(0.13, 1.93, t - a), (0.13, 1.93, t - a - 0.30)])
        up = ease(t, t0 - 0.2, a - 0.15)
        tip = V3((0.24, YA - 0.32, 1.42)).lerp(V3((0.13, YA - 0.045 - 0.13 * (1 - hits), 1.93 - 0.02 * (1 - hits))), up)
        fist(need("my"), tip, V3((-0.16, 0.52, 0.84)), L(0.33, -0.58, -0.12), Dv(0.8, -0.6, 0.0), 0.36)
        F(0, cam + V3((0.5, -0.2, 0.6)), tip, 0.5, 3.6, PALE), F(1, cam + V3((-0.6, 0.1, 0.1)), tip, 0.5, 2.0, GOLD)
        hero, wide = tip, 1.6
    if w == "lean":
        out()
        k = ease(t, t0 - 0.35, T("who") + 0.55)
        e = ease(t, T("who") - 0.05, T("who") + 0.40) * (1 - max(0.0, 1 - abs(t - T("got1") - 0.45) / 0.12))     # it blinks once
        near = ease(t, T("got1") + 0.95, T("got1") + 1.62) ** 1.5
        need("wall").set(t, cam, YA - 1.10 * near, 1.0, lean=0.25 + 2.62 * k, eyes=e, bright=0.30 + 0.05 * near)
        hero, wide = V3((0.0, YA - 1.4 * k - 1.10 * near, 1.9)), 2.4
    if w == "low":
        out()
        a = T("low") + 0.02
        hits = max(max(0.0, 1 - abs(t - q) / 0.13) ** 1.4 for q in (a, a + 0.30))
        need("wall").set(t, cam, YA, 1.1)
        tip = V3((0.70, YA - 0.195 - 0.12 * (1 - hits), 0.21 + 0.05 * (1 - hits)))
        up = ease(t, t0 - 0.3, a - 0.12)
        tip = tip.lerp(tip + V3((0.0, -0.18, 0.28)), 1 - up)
        fist(need("my"), tip, V3((0.22, 0.60, -0.62)), L(0.33, -0.42, 0.10), Dv(0.85, -0.5, 0.1), 0.36, out_=(-0.3, 0.1, -0.95))
        F(0, cam + V3((0.5, -0.2, 0.7)), tip, 0.5, 4.2, PALE), F(1, cam + V3((-0.8, 0.2, 0.1)), tip, 0.5, 2.4, TEAL)
        hero, wide = V3((0.72, YA - 0.1, 0.2)), 1.7
    if w == "jump":
        out()
        a = T("jumped") - 0.02
        up = M.hop(t, a, 0.62, 0.44)
        land = a + 0.44
        thud = math.exp(-9 * max(0, t - land)) * abs(S(26 * (t - land))) * (t > land)
        need("wall").set(t, cam, YA, 1.1, up=up, shake=0.03 * thud)
        need("burst").set(cam, [(s * M.FX_, YA, 0.0, t - land, 1.5) for s in (-1, 1)])
        h2 = M.hop(t, land + 0.03, 0.16, 0.30)
        two(-1.15, PI, x0=-1.26, x1=-0.74, z=h2, mio=dict(nod=-0.25), ich=dict(nod=-0.20))
        c = V3((-1.0, -1.15, 0.8))
        F(0, c + V3((1.6, -2.2, 1.7)), c, 0.8, 26, GOLD), F(1, c + V3((-1.8, -1.2, 0.8)), c, 0.8, 13, TEAL)
        hero, wide = V3((0, -0.6, 0.8)), 2.6
    if w == "still":
        out(back=True)
        need("wall").set(t, cam, YA, 0.62)
        a, b = two(-0.55, PI, x0=-0.30, x1=0.24, mio=dict(nod=-0.16 - 0.05 * S(1.4 * t), head=0.05, face=dict(lids=1.0, smile=0.0, gaze=(0, 8))), ich=dict(nod=-0.10, head=-0.50 * ease(t, T("go") + 0.2, T("go") + 0.6), face=dict(lids=1.0, smile=0.0)))
        c = V3((0, -0.55, 0.95))
        F(0, c + V3((1.0, 1.25, 0.75)), c, 0.7, 15, TEAL), F(1, c + V3((-1.3, 0.9, 0.5)), c, 0.7, 10, GOLD)
        hero, wide = c, 1.5
    if w == "step":                                             # one step back: the left foot, then the right one
        out()
        T1, T2 = T("back") - 0.05, T("back") + 0.62
        s1, s2 = ease(t, T1, T1 + 0.52), ease(t, T2, T2 + 0.52)
        yf = YA * (1 - 0.5 * (s1 + s2))
        fy = ((1 - s1) * YA - yf, 0.30 * S(PI * s1)), ((1 - s2) * YA - yf, 0.30 * S(PI * s2))
        thud = max((math.exp(-9 * (t - a)) for a in (T1 + 0.52, T2 + 0.52) if t > a), default=0.0)
        need("wall").set(t, cam, yf, 1.1, up=0.03 * S(PI * s1) + 0.03 * S(PI * s2), feet=fy, shake=shake + 0.02 * thud)
        need("burst").set(cam, [(-M.FX_, 0.0, 0.0, t - T1 - 0.50, 1.15), (M.FX_, 0.0, 0.0, t - T2 - 0.50, 1.15)])
        g = ease(t, T1 + 0.15, T2 + 0.25)
        two(-0.95 - 0.55 * g, PI, walk=-0.55 * g if 0 < g < 1 else None, x0=-0.34, x1=0.20, mio=dict(nod=-0.22), ich=dict(nod=-0.16))
        c = V3((0, -1.2, 0.75))
        F(0, c + V3((-0.6, -2.4, 1.6)), c, 0.8, 24, GOLD), F(1, c + V3((-2.0, -0.6, 0.6)), c + V3((0.4, 0.8, 0)), 0.8, 15, TEAL)
        hero, wide = V3((-0.1, -0.5, 0.6)), 2.4

    # -------------------------------------------------------------- it is afraid
    if w == "hand":
        out()
        need("wall").set(t, cam, 0.0, 1.05, shake=shake)
        k = ease(t, T("hand") - 0.45, T("hand") + 0.10)
        jaw = BI.talk(st.says["mio"], t)
        to = ease(t, T("k1") - 0.35, T("k1") + 0.05)
        a = need("mio")
        x, y = -0.36, -0.315
        jit = 0.004 * S(61 * t) * k
        wr = V3((-0.255, -0.042 - 0.12 * (1 - k) + jit, 0.800 - 0.10 * (1 - k)))
        hnd = flat(a, 0, wr, (0.02, 0.05 + 0.5 * (1 - k), 1.0), (0.0, 1.0, -0.05))
        # she looks along +Y: her right hand (hands[0]) is on our side
        hs = (hnd, None)
        a.stand(x, y, PI, M.g1(x, y), nod=-0.04 + 0.06 * jaw, head=-0.10 - 0.98 * to, tilt=0.04, hands=hs, hint=(0.35, 0.10, -0.95), lean=0.03, face=dict(lids=1.0 * (1 - blink(0.6)) + 0.02, smile=0.0, jaw=jaw * 0.9), mask=False)
        F(0, (0.55, -1.35, 1.5), (x, y, 0.85), 0.6, 8.5, GOLD), F(1, (-0.1, -1.7, 0.7), (x, y, 0.8), 0.6, 4.5, TEAL)
        hero, wide = a.eye.copy(), 1.2
    if w == "knock":
        kn = [T("knocked") + 0.02 + 0.33 * j for j in range(3)]
        P = [(0.30, 1.88, t - kn[0]), (0.26, 1.92, t - kn[1]), (0.31, 1.86, t - kn[2])]
        out((1, 1, 1, 1, 1, 1, 1))
        jolt = sum(math.exp(-16 * (t - a)) * C(40 * (t - a)) for a in kn if t > a)
        need("wall").set(t, cam, -0.035 * jolt, 1.0, shake=shake, knocks=P)
        k = ease(t, T("other") - 0.15, T("other") + 0.55)
        need("oth").pose(at(0.42, 3.3 - 0.9 * k, 0.05))
        hero, wide = V3((0.28, 0.0, 1.7)).lerp(V3((0.4, 2.6, 1.8)), k), 2.0
    if w in ("lamps", "ask2", "ask2b", "tap2", "free", "sit", "calm", "night"):
        tm = (T("lights") + 0.10, T("lights") + 0.75, T("one1") + 0.02, T("one1") + 0.72, T("one2") + 0.02)
        g = [1.0 if t < q else max(0.0, 1 - (t - q) / 0.10) for q in tm]
        if w != "lamps":
            g = [0.0] * 5
        vend = 1.0 if t < T("one2") + 0.42 else 0.0
        Lm = (1, 1, g[4], g[3], g[2], g[1], g[0])
        hm = 1 - 0.9 * ease(t, T("lights"), T("one2") + 0.4)
    if w == "lamps":
        out(Lm, 1 - 0.25 * z01, vend=vend, homes=hm)
        need("wall").set(t, cam, 0.0, 0.62, shake=shake, dim=0.35)
        n_ = sum(1 for q in tm if t > q)
        ys = (74.0, 56.0, 38.0, 20.0, 9.0, 5.2)
        o = need("oth")
        o.pose(at(0.95 - 0.35 * (n_ >= 4), ys[n_], 0.0))          # it is always just this side of the last light
        hero, wide = V3((0.8, 14.0, 2.0)), 1.6
    if w in ("ask2", "ask2b"):
        out(Lm, 0.62, vend=0.0, homes=0.1)
        need("wall").set(t, cam, 0.0, 1.1, shake=shake)
        need("oth").pose(at(0.10, 2.9, 0.0))
        tip = L(0.150 + 0.004 * S(23 * t), -0.300 + 0.004 * S(19 * t), -0.86)
        fist(need("my"), tip, Dv(-0.22, 0.48, -0.85), L(0.34, -0.62, -0.02), Dv(0.8, -0.6, 0.0), 0.36, out_=Dv(-0.35, -0.80, -0.50))
        F(0, cam + V3((0.5, -0.2, 0.6)), tip, 0.5, 3.6, PALE), F(1, cam + V3((-0.8, 0.0, 0.1)), tip, 0.5, 2.2, TEAL)
        hero, wide = V3((0.0, 0.0, 0.9)), 3.0
    if w == "tap2":
        a = T("more") + 0.10
        hits = max(0.0, 1 - abs(t - a) / 0.14) ** 1.4
        go = T("more") + 0.95
        out(Lm, 0.62, vend=0.0, homes=0.1)
        need("wall").set(t, cam, 0.0, 1.1, shake=shake * (t < go), fall=max(0.0, t - go) if t > go else None)
        need("burst").set(cam, [(-0.76, 0.0, 0.0, t - go - 0.32, 0.9), (0.76, 0.0, 0.0, t - go - 0.32, 0.9)])
        tip = V3((0.68, -0.195 - 0.12 * (1 - hits), 0.22 + 0.05 * (1 - hits)))
        aw = ease(t, a + 0.25, a + 0.75)
        tip = tip.lerp(L(0.20, -0.42, -0.70), aw)
        fist(need("my"), tip, V3((0.18, 0.62, -0.60)), L(0.33, -0.42, 0.10), Dv(0.85, -0.5, 0.1), 0.38, out_=(-0.3, 0.1, -0.95))
        need("oth").pose(at(0.10, 5.0, 0.0))
        F(0, cam + V3((0.5, -0.2, 0.7)), tip, 0.5, 4.0, PALE), F(1, cam + V3((-0.8, 0.2, 0.1)), tip, 0.5, 2.4, TEAL)
        hero, wide = tip.lerp(V3((0.1, 3, 1.0)), ease(t, go - 0.1, go + 0.4)), 1.8
    if w == "free":
        out(Lm, 0.60, vend=0.0, homes=0.1)
        o = need("oth")
        k = ease(t, T("everybody") + 0.10, T("got2") + 1.52) ** 1.25
        y = 5.2 + (cam.y + 0.82 - 5.2) * k
        near = ease(t, T("got2") + 0.55, T("got2") + 1.45)
        o.pose(at(0.06, y + 0.35 * near, 0.0) @ rot(0.16 * k, 4, "X"), arms=near < 0.05)
        if near >= 0.05:                                        # its hands come up to our face
            for i, s in enumerate((1, -1)):
                p = V3((cam.x + 0.02, 0, 0)) + V3((s * (0.30 - 0.12 * near), y - 0.30 - 0.05 * near, 0.72 + 0.32 * near))
                o.palm(i, p, -s * 0.18, 0.25 * near, to=(cam.x + s * 0.62, y + 0.25, 0.55 + 0.4 * near))
        F(0, cam + V3((-0.5, -0.3, 0.7)), (0.0, y, 1.6), 0.6, 5.0 - 2.0 * near, TEAL)
        hero, wide = V3((0.05, max(cam.y + 0.55, y - 0.2), 1.6)), 1.8

    # -------------------------------------------------------------- we lean on it
    if w in ("sit", "calm", "night"):
        k = ease(t, T("sat") - 0.45, T("sat") + 0.35) if w == "sit" else 1.0
        out(Lm, 0.60 if w != "night" else 0.40, vend=0.0, homes=0.1 if w != "night" else 0.0)
        need("wall").set(t, cam, 0.0, 1.05 if w != "night" else 0.92, shake=shake, bright=0.30 if w != "night" else 0.19)
        sl = ease(t, T("away") - 0.1, T("away") + 0.5) if w == "sit" else 1.0
        zz = w == "night"
        lid = 0.06 if zz else None
        turned = PI * (1 - ease(t, t0 + 0.35, T("sat") - 0.55)) if w == "sit" else 0.0
        hd = dict(nod=0.02 + 0.16 * (1 - k) if not zz else 0.30, head=-0.35, tilt=-0.16 * k - (0.10 if w != "sit" else 0) , face=dict(lids=lid or 0.92 * (1 - blink(1.1)) + 0.02, smile=0.12 if w != "sit" else 0.0))
        me = dict(nod=0.05 + (0.22 if zz else 0.0), head=0.22 * (1 - (0.6 if zz else 0)), tilt=0.10 * k, face=dict(lids=0.05 if zz else 0.92 * (1 - blink(2.6)) + 0.02, smile=0.10 if w == "calm" else 0.0))
        two(-0.235, turned, x0=-0.20 - 0.10 * (1 - k), x1=0.20, sit=k if k > 0.001 else None, mio=hd, ich=me)
        if w == "sit":                                          # the sticks, down beside me
            for i in range(2):
                p0, p1 = V3((0.46 + 0.02 * i, -0.52, 0.78 - 0.04 * i)), V3((0.44 + 0.055 * i, -0.62, 0.030))
                need("b1" if i == 0 else "b2").set(tr(p0.lerp(p1, sl)) @ rot(0.5 - 0.35 * i + 0.6 * sl, 4, "Z") @ rot(PI / 2 * (0.5 + 0.5 * sl), 4, "X"))
        else:
            for i in range(2):
                need("b1" if i == 0 else "b2").set(tr((0.44 + 0.055 * i, -0.62, 0.030)) @ rot(1.1 - 0.35 * i, 4, "Z") @ rot(PI / 2, 4, "X"))
        c = V3((0, -0.25, 0.62 + 0.30 * (1 - k)))
        e = 1.0 if w != "night" else 0.55
        F(0, c + V3((-1.1, -1.7, 1.2)), c, 0.7, 15 * e, GOLD), F(1, c + V3((1.4, -1.4, 0.5)), c, 0.7, 9 * e, TEAL)
        hero, wide = c + V3((0, -0.1, 0)), 1.5
        if zz:                                                  # palms on the other side, one after the other, from right to left
            o = need("oth")
            v = (u / (t1 - t0)) * 7.6
            for i in range(2):
                n_, fr = divmod(v + i, 2.0)
                mv = ease(fr, 0.0, 0.62)
                x = 1.80 - 0.50 * (2 * (n_ + mv) - i) * 0.72
                o.palm(i, (x, 1.16, (1.66 if i == 0 else 1.52) + 0.08 * S(3 * n_ + i) + 0.10 * S(PI * mv) * (mv < 1)), 0.16 * (1 if i else -1) + 0.10 * S(5 * n_), 0.9 * S(PI * mv))
            xb = 0.10 + (1.80 - 0.36 * v - 0.10) * 1.26 + 0.06      # right behind its own palms: pale on black
            o.pose(at(xb, 2.25, 0.0) @ rot(0.05, 4, "Y"), arms=False)
            F(2, (1.80 - 0.36 * v, 0.22, 2.35), (1.80 - 0.36 * v, 1.2, 1.55), 0.5, 11, (0.80, 0.94, 1.0))   # behind the wall: only for the palms
            wide = 2.2
    if w == "none":
        out((1, 1, 0, 0, 0, 0, 0), 0.62, vend=0.0, homes=0.0, box=((-14, 16), (-12, 26), (0, 11)), e=420, rain=0.24)
        need("wall").set(t, cam, 0.0, 1.35, bright=0.42)
        two(-0.235, 0.0, x0=-0.20, x1=0.20, sit=1.0, mio=dict(tilt=-0.2, face=dict(lids=0.05)), ich=dict(face=dict(lids=0.05)))
        o = need("oth")
        o.pose(at(8.2 + 0.45 * u, 2.3, 0.25, M.PADDY) @ rot(0.03 * S(4 * t), 4, "Y"))
        F(0, (0.4, -2.6, 3.4), (0, -0.2, 0.5), 0.8, 60, GOLD)
        hero, wide = V3((0, 0, 0.6)), 4.0

    # -------------------------------------------------------------- morning
    def morning(prints=1.0, leaf=False):
        light(4.4, (-0.72, -0.30, -0.34), (1.0, 0.86, 0.66), 1.0, -0.15, (0.72, 0.74, 0.66), (0.20, 0.42, 0.60), (0.62, 0.70, 0.68), 0.02)
        need("road").set(True, 0.0, cam, (0,) * 7, 0.6, prints, 0.0, homes=0.0, leaf=leaf)
    if w == "prints":
        morning()
        a = need("mio")
        a.stand(-0.95, 2.35, PI * 0.92, M.g1(-0.95, 2.35), nod=0.45, head=0.2, mask=False, face=dict(lids=0.8, smile=0.3))
        hero, wide = V3((0, 0.6, 0.0)), 2.4
    if w == "toes":                                             # she tries one of them on
        morning()
        a = need("mio")
        y = 0.02 + 0.16 * ease(t, T("toes") + 0.6, T("toes") + 1.1)
        a.stand(-M.FX_ + 0.01, y, PI, -0.085, nod=0.55, head=0.12 * S(1.6 * t), mask=False, face=dict(lids=0.7, smile=0.4), hands=(None, None))
        hero, wide = V3((-M.FX_, 0.9, 0.05)), 2.2
        F(0, (0.8, -0.8, 1.8), (-0.7, 0.7, 0.4), 0.9, 24, PALE)
    if w == "front":                                            # the same night, from the other side
        out((1, 1, 0, 0, 0, 0, 0), 0.72, vend=0.0, homes=0.1, back=True, e=340)
        need("wall").set(t, cam, 0.0, 1.15)
        k = ease(t, t0 - 0.2, T("front") + 0.3)
        o = need("oth")
        o.pose(at(0.42 + 0.62 * k, 2.75 + 0.35 * k, 0.12) @ rot(0.07 * k, 4, "Y"))
        two(-0.62, PI, x0=-0.27, x1=0.22, mio=dict(nod=-0.10, face=dict(lids=1.0, smile=0.25)), ich=dict(nod=-0.05, face=dict(lids=0.98, smile=0.2)))
        c = V3((0, -0.6, 0.85))
        F(0, c + V3((0.9, 0.4, 1.0)), c, 0.6, 15, GOLD), F(1, c + V3((-1.1, 0.7, 0.4)), c, 0.6, 7, TEAL)
        hero, wide = V3((0, -0.2, 0.9)), 2.6

    # -------------------------------------------------------------- the rice ball
    R0 = V3((ST[0], ST[1], need("road").rest + 0.0085)) if w in ("rice", "gone", "soggy") else V3(ST)
    if w == "rice":
        light(4.0, (0.70, -0.50, -0.22), (1.0, 0.62, 0.32), 1.0, -0.10, (0.92, 0.56, 0.36), (0.24, 0.34, 0.50), (0.62, 0.46, 0.38), 0.02)
        need("road").set(True, 0.0, cam, (0,) * 7, 0.8, 0.0, 0.0, homes=0.6, leaf=True)
        k = ease(t, t0 - 0.10, T("rice") + 0.05)
        aw = ease(t, T("rice") + 0.45, T("rice") + 1.25)
        o = R0 + V3((0.05, -0.05, 0.16)) * (1 - k)
        need("oni").set(tr(o) @ rot(0.5, 4, "Z") @ rot(0.10 * (1 - k), 4, "X"))
        for nm, s in (("my", 1), ("mi", -1)):                    # both of us set it down
            q = need(nm)
            c = o + V3((0, 0, 0.040))
            sd = rot(0.5, 3, "Z") @ V3((s, 0, 0))
            q.h.set((0.34, 0.38, 0.42, 0.46), 0.28)
            Fg = (V3((-sd.x * 0.30, 0.62, -0.62)) - sd * 0.0).normalized()
            n = (-sd * 0.96 + V3((0, 0.05, -0.12))).normalized()
            wr = c + sd * (0.060 if s > 0 else 0.056) - Fg * 0.120 + (sd * 0.16 + V3((0, -0.30, 0.12))) * aw
            sh = V3((ST[0] + (0.50 if s > 0 else -0.30), ST[1] - (0.36 if s > 0 else 0.52), 0.42))
            Mw = G(wr, Fg, n)
            q.place(Mw @ Matrix.Scale(0.92 if s > 0 else 0.80, 4), sh, Dv(s * 0.8, -0.6, 0.1), 0.34)
        F(0, cam + V3((0.3, 0.0, 0.6)), tuple(R0), 0.5, 5.0, PALE)
        hero, wide = R0 + V3((0, 0, 0.03)), 1.4
    if w == "gone":
        morning(0.0, True)
        F(0, cam + V3((0.3, 0.0, 0.6)), tuple(R0), 0.5, 4.0, PALE)
        hero, wide = R0, 1.4
    if w == "soggy":
        light(1.0, (0.3, 0.4, -0.85), (0.80, 0.90, 0.95), 1.0, 0.25, (0.30, 0.37, 0.38), (0.13, 0.18, 0.21), (0.24, 0.30, 0.31), 0.4)
        need("road").set(True, t, cam, (0,) * 7, 0.9, 0.0, 1.0, homes=0.4, leaf=True)
        q = need("rain")
        q.b = M.np.array([(cam.x - 8, cam.x + 8), (cam.y - 1.5, cam.y + 26), (0, 8)], float)
        q.set(t, cam, 0.55, 0.0, ())
        need("spl").set(t, cam, ((ST[0] - 0.25, ST[0] + 1.4), (ST[1] - 0.3, ST[1] + 2.4)), 0.55)
        need("oni").set(tr(R0) @ rot(0.5, 4, "Z") @ rot(0.05, 4, "X") @ Matrix.Diagonal((1.05, 1.06, 0.93, 1)))
        F(0, cam + V3((0.3, 0.0, 0.6)), tuple(R0), 0.5, 3.0, PALE)
        hero, wide = R0 + V3((0, 0, 0.03)), 1.3
    # ------------------------------------------------ the lens
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide * 1.5
    d.focus_distance = focus(st, f)


def focus(st, f):
    from mathutils import Vector as V3
    return max(0.10, -(f["cam"].inverted() @ V3(st.hero)).z)


CHOICES = [dict(id="c1", title="WHERE DO YOU TAP IT?", a="UP HIGH", b="DOWN LOW", wrong="a", rewind="rw1", again="d1-0.15"), dict(id="c2", title="TAP IT AGAIN?", a="ONE MORE TAP", b="LEAVE IT ALONE", wrong="a", rewind="rw2", again="f1-0.15")]
BLACK = [("got1+1.60", "rw1"), ("got2+1.50", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+1.65", "rw2")]
PAIRS = [("mio", "ich"), ("mio", "bro"), ("ich", "bro"), ("mio", "road"), ("ich", "road"), ("sen", "hall"), ("my", "road"), ("mi", "road"), ("hr", "hall"), ("hl", "hall"), ("my", "bro"), ("ml", "bro"), ("oth", "mio"), ("oth", "ich")]


def movers(st):
    import bpy
    import tambo as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    ok = lambda obs: [o for o in obs if o.type in ("MESH", "CURVE")]    # noqa: E731
    man = lambda b: ok([o for o in M.fam(b.g.root) + M.fam(b.h.root) + [o for q in b.g.hands for o in M.fam(q.root)] + [o for q in list(b.g.arms) + list(b.g.leg) for e in q for o in M.fam(e)]])    # noqa: E731
    return dict(mio=ok(g["mio"].objs()), ich=ok(g["ich"].p.objs()), bro=g["bro"].objs(), sen=man(g["sen"]), road=[g["road"].g, g["road"].stone] + ok([o for o in M.fam(g["road"].root) if o.name.startswith(("tb_polec", "tb_vb"))]),
                hall=ok(M.fam(g["hall"].drum)) + ok([o for o in M.fam(g["hall"].root) if o.name.startswith("tb_st")]), my=g["my"].objs(), mi=g["mi"].objs(), ml=g["ml"].objs(), hr=g["hr"].objs(), hl=g["hl"].objs(), oth=g["oth"].objs()), ("sk_rain", "tb_b1_", "tb_b2_", "tb_br_", "tb_burst", "tb_spl", "tb_spray", "tb_knock", "tb_puds", "tb_body", "tb_head", "tb_foot", "tb_oth", "tb_oh", "tb_ofa", "tb_rice", "tb_tufts", "mio", "ich", "my_", "ml_", "mi_", "hr_", "hl_", "ss_", "mom_", "l_", "h_")

CAPS = [("sat-0.15", "isnt-0.40", 1690)]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, start=0.02, fade=0.5, fadein=0.01, **k):
    """The flute, and the big drum a long way behind it."""
    return ("fue75", at, to, vol, dict(loop=False, start=start, fade=fade, fadein=fadein, **k))


RAIN = lambda a, b, v=0.27, start=0.0, **k: ("rain75", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
CLOTH = lambda a, b, v=0.24, start=0.0, **k: ("brolly75", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
SKIN = lambda a, b, v=0.24, start=0.0, **k: ("skin75", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
FEAR = lambda a, b, v=0.24, start=0.0, **k: ("tremble75", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
DARK = lambda a, b, v=0.26, start=0.0, **k: ("dark75", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731

MIX = [
    # nothing on this road
    RAIN("0", "b1-0.15", 0.24), CLOTH("0", "b1-0.15", 0.27), one("crust_steps", "0", 2.35, 0.10, fade=0.05), one("bump75", "cant", 1.5, 0.66, 0.06), ("skin75", "cant+0.10", "b1-0.15", 0.16, dict(fade=0.05, fadein=0.5)), one("soft75", "cant+0.62", 0.32, 0.30, 0.02, fade=0.1),
    # Thursday
    RAIN("b1-0.15", "drum-0.15", 0.25, 5.0), CLOTH("b1-0.15", "drum-0.15", 0.16, 3.0), tune("b1-0.10", "drum-0.10", 0.22, 0.02, 0.2), one("taiko75", "drum+0.02", 3.4, 0.46, 0.02, fade=0.9),
    # the teacher and her rule
    RAIN("drum-0.15", "b4-0.15", 0.08, 2.0, lp=900), tune("b2+0.10", "rude-0.30", 0.13, 5.14, 0.6, 0.3), one("two75", "tap0+0.02", 1.8, 0.62, 0.02),
    # where?
    RAIN("b4-0.15", "w1-0.10", 0.26, 8.0), CLOTH("b4-0.15", "c0-0.15", 0.20, 1.0), SKIN("b4-0.15", "c0-0.15", 0.14, 2.0), ("skin75", "c0-0.15", "w1-0.10", 0.30, dict(fade=0.05, fadein=1.2, start=4.0)),
    # up high
    RAIN("w1-0.10", "got1+1.65", 0.25, 1.0), SKIN("w1-0.10", "leaned-0.30", 0.20, 1.0), one("soft75", "high+0.02", 1.4, 0.62, 0.02), one("lean75", "leaned-0.62", 3.4, 0.56, fade=0.6), one("eyes75", "who+0.04", 1.0, 0.56, 0.05), one("eyes75", "got1+0.34", 0.8, 0.30, 0.05), ("rush75", "got1+0.10", "got1+1.70", 0.52, dict(loop=False, start=0.18, fade=0.04, fadein=0.2)),
    ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE),
    # down low
    RAIN("rw1+1.5", "d1-0.15", 0.26, 3.0), RAIN("d1-0.15", "e1-0.15", 0.25, 6.0), SKIN("d1-0.15", "jumped-0.12", 0.20, 3.0), one("low75", "low+0.02", 1.4, 0.70, 0.02), one("hop75", "jumped-0.02", 2.6, 0.72, 0.04), one("frog_jump", "jumped+0.74", 0.5, 0.18),
    # one step back
    SKIN("d2-0.10", "back-0.25", 0.22, 5.0), CLOTH("d2-0.10", "back-0.25", 0.16, 2.0), one("step75", "back+0.47", 1.5, 0.62, 0.30, fade=0.3), one("step75", "back+1.14", 2.0, 0.72, 0.30, fade=0.5),
    # it is shaking
    ("tremble75", "d2_e-0.10", "k1-0.05", 0.22, dict(fade=0.4, fadein=0.8)), FEAR("k1-0.05", "e2-0.15", 0.34, 2.0), RAIN("e1-0.15", "e2-0.15", 0.17, 1.0), one("soft75", "hand+0.08", 0.30, 0.26, 0.02, fade=0.1),
    # three knocks
    RAIN("e2-0.15", "one2+0.75", 0.18, 4.0), FEAR("e2-0.15", "e3-0.15", 0.20, 0.5), one("other75", "knocked+0.02", 0.9, 0.74, 0.02), one("other75", "knocked+0.35", 0.9, 0.66, 0.02), one("other75", "knocked+0.68", 1.6, 0.78, 0.02), ("dark75", "other-0.10", "e3-0.15", 0.22, dict(fade=0.05, fadein=0.8)),
    # the lamps
    ("buzz75", "e3-0.15", "lights+0.12", 0.14, dict(LOOP)), one("lampout75", "lights+0.10", 1.2, 0.30, 0.03, lp=1200), one("lampout75", "lights+0.75", 1.2, 0.36, 0.03, lp=1700), one("lampout75", "one1+0.02", 1.2, 0.44, 0.03, lp=2600), one("lampout75", "one1+0.72", 1.2, 0.54, 0.03), one("lampout75", "one2+0.02", 1.2, 0.62, 0.03), one("lampout75", "one2+0.42", 1.3, 0.70, 0.03),
    DARK("e3-0.15", "one2+0.75", 0.18, 2.0), FEAR("one2+0.75", "w2-0.10", 0.28, 1.0), DARK("one2+0.75", "w2-0.10", 0.22, 4.0), RAIN("one2+0.75", "w2-0.10", 0.17, 7.0),
    # one more tap
    RAIN("w2-0.10", "got2+1.60", 0.18, 2.0), FEAR("w2-0.10", "more+0.95", 0.28, 3.0), one("low75", "more+0.10", 0.30, 0.66, 0.02, fade=0.1), one("fall75", "more+0.95", 2.7, 0.60, 0.02, fade=0.8), ("dark75", "free-0.10", "got2+0.30", 0.28, dict(fade=0.4, fadein=0.6, start=1.0)), ("reach75", "got2+0.02", "got2+1.60", 0.56, dict(loop=False, start=0.04, fade=0.04, fadein=0.3)),
    ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE),
    # we lean on it
    RAIN("rw2+1.5", "f2-0.15", 0.19, 9.0), ("tremble75", "f1-0.15", "stopped+0.70", 0.24, dict(fade=1.0, fadein=0.05, start=0.4)), one("cup_down", "away+0.42", 0.9, 0.24), one("cushion", "sat+0.10", 1.8, 0.24), CLOTH("sat-0.2", "f2-0.15", 0.16, 4.0), ("skin75", "stopped", "f2-0.15", 0.22, dict(fade=0.05, fadein=0.8, start=2.4)), tune("stopped+0.10", "f2-0.10", 0.15, 0.02, 0.5, 0.3),
    # all night
    RAIN("f2-0.15", "isnt-0.40", 0.15, 3.0), CLOTH("f2-0.15", "isnt-0.40", 0.13, 1.0), SKIN("f2-0.15", "isnt-0.40", 0.16, 4.0), ("palms75", "f2+0.05", "isnt-0.40", 0.44, dict(loop=False, start=0.05, fade=0.1, fadein=0.1)), DARK("f2-0.15", "isnt-0.40", 0.20, 0.0), RAIN("isnt-0.40", "g1-0.15", 0.22, 6.0), ("dark75", "isnt-0.40", "g1-0.15", 0.12, dict(LOOP, lp=900)),
    # morning
    ("field75", "g1-0.15", "g2-0.15", 0.30, dict(LOOP)), tune("g1+0.10", "g2-0.25", 0.22, 10.26, 0.6, 0.2), one("crust_snap", "toes+0.95", 1.2, 0.10),
    # it stood in front of us
    RAIN("g2-0.15", "h1-0.15", 0.22, 1.0), SKIN("g2-0.15", "h1-0.15", 0.22, 6.0), ("dark75", "g2-0.15", "front+0.30", 0.22, dict(fade=0.6, fadein=0.05, start=3.0)), one("lean75", "front-0.55", 2.4, 0.20, fade=1.0, lp=900),
    # a rice ball
    ("field75", "h1-0.15", "gone-0.55", 0.20, dict(LOOP, start=8.0)), one("rice75", "rice+0.02", 1.0, 0.56, 0.06), tune("h1", "gone-0.60", 0.22, 0.02, 0.4), ("field75", "gone-0.55", "h2-0.15", 0.32, dict(LOOP, start=1.2)),
    RAIN("h2-0.15", "tonight-0.25", 0.27, 5.0),
    # there's nothing on this road
    RAIN("tonight-0.25", "end", 0.24, 0.0), CLOTH("tonight-0.25", "end", 0.26, 2.0), ("fue75", "tonight-0.20", "nothing2+0.60", 0.12, dict(loop=False, start=5.14, fade=0.8, fadein=0.3)), ("buzz75", "tonight-0.25", "nothing2+1.0", 0.10, dict(LOOP)),
    one("lampout75", "nothing2+0.10", 1.1, 0.40, 0.03, lp=1500), one("lampout75", "nothing2+1.02", 0.9, 0.54, 0.03, lp=2600), one("lampout75", "tip+0.55", 0.95, 0.72, 0.03, fade=0.1),
]
SOUND = dict(drone=[("0", 0.08), ("cant", 0.24), ("b1", 0.03), ("b2", 0.03), ("wall", 0.10), ("b4", 0.18), ("c0", 0.22), ("c1", 0.34), ("w1", 0.26), ("leaned", 0.36), ("got1+1.6", 0.0), ("rw1+1.6", 0.22), ("d1", 0.20), ("jumped", 0.26), ("d2", 0.22), ("back", 0.30), ("e1", 0.14), ("e2", 0.20), ("knocked", 0.34), ("lights", 0.36), ("c2", 0.42), ("w2", 0.34), ("free", 0.40), ("got2+1.5", 0.0), ("rw2+1.6", 0.26), ("f1", 0.24),
                    ("stopped", 0.05), ("f2", 0.22), ("isnt", 0.10), ("g1", 0.0), ("g2", 0.14), ("front", 0.06), ("h1", 0.0), ("still", 0.14), ("tonight", 0.22), ("nothing2", 0.34), ("tip", 0.38), ("end", 0.26)],
             booms=[("cant", 0.20), ("leaned", 0.24), ("jumped+0.42", 0.24), ("back+0.47", 0.22), ("back+1.14", 0.26), ("other", 0.22), ("one2+0.42", 0.24), ("more+1.29", 0.22)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[])
EP = dict(
    slug="thinair", look="thinair", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=CHOICES,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    spoken={},
    say=[
        dict(id="a1", text="There's nothing on this road. ... And I can't get past it.", pre=0.45, post=0.95, marks={"nothing": "nothing", "cant": "can't", "past": "past"}),
        dict(id="b1", text="Every Thursday, my little sister and I walk home from drum practice.", post=0.55, marks={"thursday": "Thursday", "sister": "sister", "drum": "drum"}),
        dict(id="b2", text="Our teacher had warned us.", post=0.30, marks={"teacher": "teacher"}),
        dict(id="b3", voice="taiko", text="Some nights, the road turns into a wall. ... Don't be rude. ... Just tap it, and it goes.", post=0.45, marks={"wall": "wall", "rude": "rude", "tap0": "tap"}),
        dict(id="b4", text="She didn't say where.", post=0.55, marks={"where": "where"}),
        dict(id="c0", text="But the rain runs down it. ... So look closely.", post=0.75, marks={"rain": "rain", "closely": "closely"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="I tapped it up high. ... It leaned down to see who that was.", pre=0.1, post=0.10, marks={"high": "high", "leaned": "leaned", "who": "who"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="d1", text="I tapped it down low. ... And the whole road jumped.", post=0.70, marks={"low": "low", "jumped": "jumped"}),
        dict(id="d2", text="But it didn't go. ... It took one step back. ... Toward us.", post=0.85, marks={"go": "go", "back": "back", "toward": "Toward"}),
        dict(id="e1", text="My sister put her hand on it.", post=0.35, marks={"hand": "hand"}),
        dict(id="k1", voice="mio", text="It's shaking.", post=0.75, marks={"shaking": "shaking"}),
        dict(id="e2", text="And then somebody knocked. ... From the other side.", post=0.75, marks={"knocked": "knocked", "other": "other"}),
        dict(id="e3", text="Down the road, the lights went out. ... One. ... By one.", post=0.80, marks={"lights": "lights", "one1": "One", "one2": "one@2"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="One more tap. ... And the road was free. ... For everybody.", pre=0.1, post=0.10, marks={"more": "more", "free": "free", "everybody": "everybody"}),
        dict(id="got2", hold=2.0),
        dict(id="rw2", hold=1.7),
        dict(id="f1", text="I put the sticks away. ... We sat down and leaned against it. ... And it stopped shaking.", post=0.80, marks={"away": "away", "sat": "sat", "stopped": "stopped"}),
        dict(id="f2", text="All night, something felt its way along the wall ... looking for the end. ... There isn't one.", post=1.00, marks={"night": "night", "felt": "felt", "end1": "end", "isnt": "isn't"}),
        dict(id="g1", gain=1.35, text="In the morning, its footprints were still there. ... And the toes pointed away from us.", post=0.90, marks={"morning": "morning", "prints": "footprints", "toes": "toes"}),
        dict(id="g2", text="It never stood in our way. ... It stood in front of us.", post=1.10, marks={"never": "never", "front": "front"}),
        dict(id="h1", text="Now we leave it a rice ball every Thursday. ... And in the morning, it's gone.", post=0.70, marks={"rice": "rice", "gone": "gone"}),
        dict(id="h2", text="But last week, the rice ball was still there. ... And tonight ... there's nothing on this road.", post=0.10, marks={"last": "last", "still": "still", "tonight": "tonight", "nothing2": "nothing"}),
        dict(id="tip", hold=1.5),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
