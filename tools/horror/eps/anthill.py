"""EP67 There's a Light On in That Anthill (Philippines, the nuno sa punso), decision video.

Say excuse me when you walk past somebody's house, however small it is. Somebody may be walking past yours.
Clues: two pairs of slippers in front of the smallest door, a boy in a photo with the same blue ones, "to whoever's home".
"""
from pathlib import Path
import math
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE)), sys.path.insert(0, str(HERE.parent / "explainer"))

SAY = [
    dict(id="a1", text="There's a light on in that anthill.", pre=0.40, post=0.55, marks={"light": "light", "ant": "anthill"}),
    dict(id="a2", text="So before you walk past it ... you say excuse me.", post=0.75, marks={"past": "past", "excuse": "excuse"}),
    dict(id="b1", text="I'm staying with my cousin for the summer. It's so hot, she sends me out for ice.", post=0.45, marks={"cousin": "cousin", "hot": "hot", "ice1": "ice"}),
    dict(id="t1", text="On the way back, there's a mound. Say: tabi tabi po. ... It means excuse me.", voice="tala", post=0.45, marks={"way": "way", "mound1": "mound", "tabi1": "tabi tabi po", "means": "means"}),
    dict(id="b2", text="To an anthill?", post=0.40, marks={"to": "To"}),
    dict(id="t2", text="To whoever's home.", voice="tala", post=0.80, marks={"home": "home"}),
    dict(id="b3", text="Now it's dark. The ice is melting. ... And there's the mound. Right in the middle of the path.", post=0.45, marks={"dark": "dark", "melting": "melting", "mound2": "mound", "middle": "middle"}),
    dict(id="c1", hold=6.0),
    dict(id="w1", text="I just step over it. ... See? Nothing happens.", pre=0.1, post=1.10, marks={"step": "step", "see": "See", "nothing": "Nothing"}),
    dict(id="g1", text="Oh. ... Is this a house?", voice="nuno2", post=0.30, marks={"oh": "Oh", "house": "house"}),
    dict(id="got1", hold=2.1),
    dict(id="rw1", hold=1.7),
    dict(id="d1", text="Tabi tabi po. ... Excuse me.", pre=1.7, post=0.70, marks={"tabi2": "Tabi tabi po", "ex2": "Excuse"}),
    dict(id="n1", text="Finally! ... Somebody with manners.", voice="nuno", gain=1.35, post=0.50, marks={"finally": "Finally", "manners": "manners"}),
    dict(id="d2", text="He's as tall as my flip-flop. ... And he's made dinner.", post=0.45, marks={"tall": "tall", "dinner": "dinner"}),
    dict(id="n2", text="Sit! Sit! ... Have some rice.", voice="nuno", post=0.45, marks={"sit": "Sit", "rice": "rice"}),
    dict(id="d3", text="The rice is black. ... And he looks so happy.", post=0.45, marks={"black": "black", "happy": "happy"}),
    dict(id="c2", hold=6.0),
    dict(id="w2", text="Just one bite. ... Is the grass getting taller?", pre=0.1, post=0.60, marks={"bite": "bite", "grass": "grass", "taller": "taller"}),
    dict(id="t3", text="Hello? ... Where are you?", voice="tala2", post=0.30, marks={"hello": "Hello", "where": "Where"}),
    dict(id="got2", hold=2.1),
    dict(id="rw2", hold=1.7),
    dict(id="e1", text="No, thank you. ... But I have ice.", pre=1.7, post=0.40, marks={"no": "No", "have": "have"}),
    dict(id="n3", text="Ice? ... ICE!", voice="nuno", gain=0.80, post=0.60, marks={"ice2": "Ice", "ice3": "ice@2"}),
    dict(id="e2", text="He puts it in front of his door. ... And they sit down next to it.", post=0.95, marks={"puts": "puts", "they": "they", "next": "next"}),
    dict(id="t4", text="Did he offer you rice?", voice="tala", post=0.35, marks={"offer": "offer"}),
    dict(id="f1", text="I said no, thank you.", post=0.55, marks={"said": "said"}),
    dict(id="t5", text="Good. ... My brother said yes.", voice="tala", post=1.40, marks={"good": "Good", "brother": "brother", "yes": "yes"}),
    dict(id="f2", text="I'm in bed when the moon goes out.", post=0.75, marks={"bed": "bed", "moon": "moon", "out": "out"}),
    dict(id="v1", text="Tabi tabi po.", voice="tall", post=0.55, marks={"tabi3": "Tabi tabi po"}),
    dict(id="v2", text="Careful. ... There's a light on.", voice="tall", post=0.25, marks={"careful": "Careful", "light2": "light"}),
    dict(id="tip", hold=1.8),
]
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

PI, S, C = math.pi, math.sin, math.cos
END = 110.77
F, G = 7.0, 16.0                                                # one of my metres in the nuno's; one of the giant's in mine
SX, BX = 60.0, 120.0                                            # the ice window, my bed
FL = 1.0
TA = (1.75, -4.75)                                              # the little table
HK = ((0.45, -14.2, 12.0), (0.05, -0.2, 1.2), 27)               # the first picture, and (1.17 times as large) the last


def look(p, q, ln, *cut, roll=0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


SHOTS = (("0", "a2-0.15", "hook"), ("a2-0.15", "b1-0.15", "tiny"), ("b1-0.15", "hot+0.50", "cousin"), ("hot+0.50", "t1-0.15", "ice"), ("t1-0.15", "means-0.20", "way"), ("means-0.20", "t2-0.15", "mean"), ("t2-0.15", "b3-0.15", "whoever"),
         ("b3-0.15", "mound2-0.45", "dark"), ("mound2-0.45", "w1-0.10", "ask1"), ("w1-0.10", "see-0.12", "step"), ("see-0.12", "oh-0.75", "nothing"), ("oh-0.75", "got1-0.10", "roof"), ("got1-0.10", "rw1", "sole"), ("rw1", "d1-0.15", "ask1"),
         ("d1-0.15", "finally-0.60", "crouch"), ("finally-0.60", "d2-0.15", "open"), ("d2-0.15", "dinner-0.65", "tall"), ("dinner-0.65", "n2-0.15", "dinner"), ("n2-0.15", "d3-0.15", "sit"), ("d3-0.15", "happy-0.60", "black"), ("happy-0.60", "w2-0.10", "ask2"),
         ("w2-0.10", "grass-0.35", "bite"), ("grass-0.35", "t3-0.15", "grass"), ("t3-0.15", "got2-0.08", "hello"), ("got2-0.08", "rw2", "foot"), ("rw2", "e1-0.15", "ask2"), ("e1-0.15", "have-0.45", "no"), ("have-0.45", "e2-0.15", "ice2"),
         ("e2-0.15", "they-0.25", "puts"), ("they-0.25", "t4-0.15", "both"), ("t4-0.15", "f1-0.15", "offer"), ("f1-0.15", "t5-0.15", "said"), ("t5-0.15", "brother+0.15", "good"), ("brother+0.15", "f2-0.25", "photo"),
         ("f2-0.25", "v1-0.15", "bed"), ("v1-0.15", "v2-0.15", "leg"), ("v2-0.15", "end+9", "top"))
PATH = ("hook", "tiny", "mean", "dark", "ask1", "step", "nothing", "crouch", "open", "tall", "dinner", "sit", "black", "ask2", "bite", "grass", "hello", "foot", "no", "ice2", "puts", "both")
HOUSE = ("cousin", "way", "whoever", "roof", "sole", "offer", "said", "good", "photo", "leg", "top")
DAY = ("cousin", "ice", "way", "mean", "whoever")
OUT = ("open", "tall", "dinner", "sit", "black", "ask2", "bite", "no", "ice2", "puts", "both")       # he has come out


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import punso as M
    import birch as BI
    import nstage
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
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives
    lp, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.moon, st.stars = M.CN.Moon(m), M.CN.stars(5, 900)
    leg = lambda nm, s=1, *a, **k: (lambda: M.Leg(m, nm, s, *a, **k))                                                        # noqa: E731
    st.make = dict(field=lambda: M.Field(m, random.Random(3)), mound=lambda: M.Punso(m, random.Random(3)), house=lambda: M.Barrio(m, random.Random(3)), store=lambda: M.Store(m, random.Random(3)), bed=lambda: M.Bed(m, random.Random(3)),
                   nuno=lambda: M.Nuno(m), boy=lambda: M.boy(m), tala=lambda: M.Tala(m), table=lambda: M.Table(m, random.Random(4)), seats=lambda: M.stools(m), pb=lambda: M.pair(m, "rbrown", 1.0, (-0.27, -3.42, 0.03), PI - 0.12), pk=lambda: M.pair(m, "rblue", 0.66, (0.26, -3.36, 0.03), PI + 0.20),
                   legr=leg("legr", 1), legl=leg("legl", -1), her=leg("her", 1, col="rgreen", sole="tredb"), big=leg("big", 1, "oldsk", "menail", "rbrown", "tredb", "greyt"), flip=lambda: M.slipper(m, "flip", None, 1, foot=False)[0],
                   ar=lambda: M.myarm(m, "ar", 1), al=lambda: M.myarm(m, "al", -1), nb=lambda: M.neighbour(m), bag=lambda: M.Bag(m), fan=lambda: M.fan(m), torch=lambda: M.torch(m), bowl=lambda: M.dish(m), cube=lambda: M.lump("cu", m, None, 0.19, 5), drops=lambda: M.Drops(m), steam=lambda: M.E.Puffs("steam", 9, True), dust=lambda: M.E.Puffs("dust", 12, True))
    st.got = {}
    st.says = {k: BI.words(EP["slug"], v) for k, v in dict(tala=("t1", "t2", "t4", "t5"), big=("t3",), nuno=("n1", "n2", "n3")).items()}
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.hero = V3((0, 0, 0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 40
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def pinch(h, at, F_, n, gap, k=1.0, rest=(0.62, 0.74, 0.84)):
    """Finger and thumb hold something of that thickness at a place: the matrix of the hand."""
    import punso as M
    from mathutils import Vector as V3
    Z = M.KH.Z
    Z.pinch(h, at, F_, n, gap, rest)
    key = (h.name if hasattr(h, "name") else id(h), round(gap, 4))
    R = M.B.grip(V3((0, 0, 0)), V3(F_), V3(n))
    return M.B.grip(V3(at) - R.to_3x3() @ Z._PIN[key][3] * k, V3(F_), V3(n))


def fist(at, A, out, s, k=1.0):
    """A fist round something that runs along A."""
    import punso as M
    from mathutils import Vector as V3
    A, out = V3(A).normalized(), V3(out)
    f = (out - A * A.dot(out)).normalized()
    n = A.cross(f) * s
    return M.B.grip(V3(at) - f * 0.066 * k - n * 0.022 * k, f, n)


def animate(st, f):
    import bpy
    import birch as BI
    import punso as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, G_, scl = Matrix.Translation, Matrix.Rotation, M.B.grip, M.scl
    w, t0, t1 = shot(T, t)
    u = (t - t0) / (t1 - t0)
    M4 = f["cam"]
    CM, cam = M4.to_3x3(), M4.translation.copy()
    path, house, day = w in PATH, w in HOUSE, w in DAY
    k7 = F if path else 1.0
    W_ = M4 @ scl(k7)                                           # my own metres, seen from my eyes
    L_ = lambda x, y, z: W_ @ V3((x, y, z))                     # noqa: E731
    dn = CM.inverted() @ V3((0, 0, -1))
    m = st.m
    ice, warm, gold = (0.50, 0.74, 1.0), (1.0, 0.80, 0.55), (1.0, 0.64, 0.30)
    away = dict(field=lambda q: q.set(False), mound=lambda q: (setattr(q.root, "matrix_world", tr((0, 0, -900))), q.set(False, 0, 0, 0, t)), house=lambda q: q.set(False), store=lambda q: q.set(False), bed=lambda q: q.set(False), nuno=lambda q: q.hide(), boy=lambda q: q.hide(), tala=lambda q: q.hide(), table=lambda q: q.set(),
                seats=lambda q: M.show(q, False), pb=lambda q: setattr(q, "matrix_world", M.FAR), pk=lambda q: setattr(q, "matrix_world", M.FAR), legr=lambda q: q.set(), legl=lambda q: q.set(), her=lambda q: q.set(), big=lambda q: q.set(), flip=lambda q: setattr(q, "matrix_world", M.FAR), ar=lambda q: q.hide(), al=lambda q: q.hide(),
                nb=lambda q: q.hide(), bag=lambda q: q.set(), fan=lambda q: setattr(q, "matrix_world", M.FAR), torch=lambda q: (setattr(q[0], "matrix_world", M.FAR), setattr(q[1].data, "energy", 0.0)), bowl=lambda q: setattr(q, "matrix_world", M.FAR), cube=lambda q: setattr(q, "matrix_world", M.FAR), drops=lambda q: q.set(), steam=lambda q: q.hide(), dust=lambda q: q.hide())

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            for q in bpy.data.materials:
                q.cycles.emission_sampling = "NONE"
            if k in ("pb", "pk"):
                bpy.context.view_layer.update()
                st.got[k + "_"] = st.got[k].matrix_world.copy()
                away[k + "_"] = lambda q: None
            away[k](st.got[k])
        return st.got[k]
    away["pb_"] = away["pk_"] = lambda q: None
    st.m["homedk"].default_value = 0.9                          # lit windows far away; the house itself sets it again
    # ------------------------------------------------ light
    if day:
        st.sky((0.66, 0.70, 0.66), (0.22, 0.40, 0.56), 1.0), BI.mist((0.58, 0.62, 0.56))
        en, col, d_, exp, amb = 5.0, (1.0, 0.90, 0.72), (0.55, 0.45, -0.70), 0.0, 1.1
        if house:
            d_, amb, exp = (0.62, 0.55, -0.56), 1.3, 0.12
    else:
        st.sky((0.050, 0.095, 0.120), (0.012, 0.022, 0.046), 1.0), BI.mist((0.040, 0.075, 0.085))
        en, col, d_, exp, amb = 1.5, (0.60, 0.78, 1.0), (0.42, 0.50, -0.66), 0.9, 1.6
        if w in ("hook", "top"):
            en, amb, exp = (2.3, 2.2, 1.0) if w == "hook" else (1.7, 1.7, 0.95)
        if w in ("offer", "said", "good", "photo"):
            en, exp, amb = 0.8, 0.45, 1.0
        if w == "bed":
            en, exp, amb = 2.4, 0.95, 1.5
        if w in ("roof", "sole", "leg"):
            en, amb, exp, d_ = 2.0, 2.0, 1.0, (-0.45, 0.42, -0.62)
    st.amb.default_value = amb
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = en, col, 0.02
    st.sun.matrix_world = V3(d_).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = exp
    for q in range(4):
        fill(st, q, (0, 0, -300), (0, 0, -301), 1.0, 0.0, (1, 1, 1))
    for k in list(st.got):
        away[k](st.got[k])
    st.moon.set(cam, None, 1, 0)
    st.stars.location = cam
    st.stars.hide_render = day
    blink = 1 - max(0.0, 1 - abs((t % 3.7) - 1.9) / 0.09)
    says = {k: BI.talk(q, t) for k, q in st.says.items()}
    # ------------------------------------------------ places
    out = w in OUT
    dr = 0.0
    if path:
        lit = 1.0 - ease(t, T("nothing") + 0.45, T("nothing") + 0.53) if w == "nothing" else 1.0
        who = 0.0
        if w == "tiny":
            who = ease(t, T("excuse") - 0.2, T("excuse") + 0.5)
        elif w in ("ask1", "crouch", "step"):
            who = 1.0
        elif w == "sit":
            who = 0.55 + 0.45 * ease(u, 0.2, 0.5)
        dr = ease(t, T("finally") - 0.50, T("finally") + 0.05) if w == "open" else float(out or w in ("grass", "hello", "foot"))
        need("field").set(True, day, t)
        need("mound").root.matrix_world = tr((0, 0, 0))
        st.got["mound"].set(day, dr, lit, who, t)
        if not day:
            for k, on in (("pb", not out), ("pk", w != "both")):
                need(k)
                if on:
                    st.got[k].matrix_world = st.got[k + "_"]
            M.show(need("seats"), True)
            for o in st.got["seats"]:
                o.hide_render = o.hide_viewport = False
        if out:
            need("table").set(tr((TA[0], TA[1], M.lz(*TA))))
            for o in M.fam(st.got["table"].cups[0]):
                if o.type != "EMPTY":
                    o.hide_render = o.hide_viewport = w in ("black", "ask2", "bite", "no")
    if house:
        need("house").set(True, day, 0.42 if w in ("offer", "said", "good", "photo") else 1.0, t, cam)
    if w == "ice":
        need("store").set(True)
    if w == "bed":
        need("bed").set(True)

    # ------------------------------------------------ people and hands
    def arm(nm, H_, sh, hint, W=None):
        """My arm: hand matrix, shoulder and elbow side in my own metres in front of my eyes."""
        a = need(nm)
        a.bend(V3(sh), H_, V3(hint), 0.275)
        M.mine(a, W or W_)
        return a

    def old(at, turn=0.0, face=None, hands=(None, None), hint=(0.6, 0.35, -0.6), curl=(0.24, 0.30, 0.36, 0.42), **kw):
        n = need("nuno")
        for h in n.g.hands:
            h.set(curl, 0.25)
        X = tr(at) @ rot(turn, 4, "Z")
        R = X.to_3x3()
        H_ = tuple(None if h is None else (h if isinstance(h, Matrix) else G_(X @ V3(h[0]), R @ V3(h[1]), R @ V3(h[2]))) for h in hands)
        n.pose(X, dict(dict(lids=0.92 * blink, smile=0.35, jaw=1.0 * says["nuno"]), **(face or {})), hands=H_, hint=hint, **kw)
        return n

    def cousin(at, turn, sit, face=None, fan=None, hands=(None, None), **kw):
        a = need("tala")
        X = tr(at) @ rot(turn, 4, "Z")
        for q in a.arms:                                        # after a picture in which she is a giant
            q.o.matrix_world = q.cap.matrix_world = Matrix.Identity(4)
        R = X.to_3x3()
        H_ = list(hands)
        if fan is not None:
            p, A, tw = fan
            A = V3(A).normalized()
            q = tr(V3(p)) @ A.to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(tw, 4, "Z")
            need("fan").matrix_world = X @ q
            a.arms[0].h.set((1.02, 1.05, 1.08, 1.12), 0.85)
            H_[0] = X @ fist(p, A, (0.75, -0.55, 0.1), 1)
        a.pose(X, sit=sit, hands=tuple(H_), **dict(kw, **dict(dict(lids=0.95 * blink, smile=0.22, jaw=0.9 * says["tala"]), **(face or {}))))
        return a

    if w in ("hook", "ask1"):
        st.hero = V3((0, -1.0, 1.6))
        fill(st, 0, (0.0, -4.6, 3.0), (0, -4.2, 0), 1.6, 60, gold)
    if w in ("tiny", "nothing"):
        st.hero = V3((0.1, -2.4, 1.2))
        fill(st, 0, (-3.0, -7.5, 4.5), (-0.6, -2.5, 0.8), 1.5, 90, ice), fill(st, 1, (0.2, -4.9, 2.6), (-0.4, -2.9, 0.2), 0.8, 34 * (lit if w == "nothing" else 1), gold)
    if w == "tiny":                                             # my foot comes down beside the door
        k = ease(t, T("past") - 0.45, T("past") + 0.02)
        need("legr").set(tr((-1.95, -4.05 + 0.9 * (k - 1), 7.5 * (1 - k) ** 1.4 + 0.04)) @ rot(PI + 0.10, 4, "Z") @ rot(-0.32 * (1 - k), 4, "X") @ scl(F), (0.16 - 0.10 * k, 0.03))
        pf = need("dust")
        v = t - T("past") - 0.02
        for i in range(12):
            a_ = 2 * PI * i / 12
            q = min(1.0, max(0.0, v / 0.9))
            pf.set(i, V3((-1.95 + C(a_) * (0.7 + 0.9 * q ** 0.5), -3.7 + S(a_) * (1.2 + 0.9 * q ** 0.5), 0.10 + 0.35 * q)), cam, 0.30 + 0.5 * q, 0.16 * (1 - q) * (v > 0), (0.42, 0.32, 0.22), i)
        fill(st, 2, (-0.6, -8.0, 2.8), (-2.2, -4.0, 1.2), 1.2, 80, warm)
    if w in ("cousin", "way", "whoever"):
        fw = {"cousin": 0.50, "way": 0.16, "whoever": 0.10}[w]
        up = {"cousin": 1.0, "way": 0.55, "whoever": 0.4}[w]
        a_ = fw * S((7.4 if w == "cousin" else 3.4) * t)
        P_ = V3((0.95, -1.02, FL + 0.012))
        fc = dict(yaw=0.05, nod=0.04, smile=0.25)
        if w == "cousin":
            fc = dict(yaw=-0.12, nod=0.02 + 0.03 * S(1.7 * t), tilt=0.08, smile=0.20, lids=(0.62 + 0.2 * S(1.1 * t)) * blink)
        if w == "way":
            k = ease(t, T("tabi1") - 0.35, T("tabi1"))
            fc = dict(yaw=0.06, nod=0.03 + 0.10 * k, tilt=-0.05 * k, smile=0.22 - 0.14 * k, lids=(0.92 + 0.10 * k) * blink)
        if w == "whoever":
            k = ease(t, T("home_") if False else T("home") + 0.35, T("home") + 0.95)
            fc = dict(yaw=0.24 - 0.62 * k, nod=0.02 + 0.05 * k, tilt=0.03, smile=0.18 - 0.12 * k, lids=0.90 * blink, gaze=(-10 * k, 0))
        a = cousin(P_, 0.08, True, fc, fan=((-0.235, -0.250, 0.30 + 0.16 * up), (0.34, 0.08, 0.95), -0.35 + a_), lean=0.05 + (0.08 * ease(t, T("tabi1") - 0.4, T("tabi1")) if w == "way" else 0))
        e_ = a.eye
        st.hero = e_ + V3((0, -0.02, 0))
        fill(st, 0, e_ + V3((-1.0, -1.7, 0.35)), e_, 0.9, 46, (1.0, 0.90, 0.76)), fill(st, 1, e_ + V3((1.3, -0.9, 0.5)), e_, 0.6, 14, (0.80, 0.92, 1.0))
    if w == "ice":                                              # a hand from the window, a bag of ice, my hand
        k = ease(t, T("ice1") - 0.10, T("ice1") + 0.35)
        g = ease(t, T("ice1") + 0.42, T("ice1") + 0.50)
        pull = ease(t, T("ice1") + 0.55, T("ice1") + 1.15)
        p0 = V3((SX + 0.17 - 0.03 * k + 0.008 * S(3 * t), 0.06 - 0.30 * k, 1.37 + 0.04 * S(PI * k)))
        p1 = L_(0.13, -0.13, -0.42)
        p = p0.lerp(p1, pull)
        need("bag").set(tr(p) @ rot(0.10 * S(4.0 * t) * (1 - 0.6 * k) + 0.05 * S(5 * t), 4, "Y"), 8)
        nb = need("nb")
        h_ = nb.g.hands[1]
        h0 = pinch(h_, p0 + V3((0, 0, 0.012)), V3((-0.16, -0.90, -0.40)), V3((-0.72, 0.30, -0.62)), 0.020)
        if g > 0.5:
            h_.set((0.30, 0.42, 0.55, 0.66), 0.30)
        h0 = tr(V3((0.02 * pull, 0.16 * pull, 0.05 * pull + 0.02 * g))) @ h0
        nb.pose(tr((SX - 0.02, 0.44, 0.0)) @ rot(0.06, 4, "Z"), dict(lids=0.92 * blink, smile=0.55 + 0.40 * g, jaw=0.10 + 0.12 * g, nod=0.02 + 0.16 * S(PI * ease(t, T("ice1") + 0.55, T("ice1") + 1.05)), yaw=0.04), None, hands=(None, h0), hint=(0.75, 0.30, -0.60), lean=0.10 * k)
        q = V3((0.13, -0.13, -0.42))
        pl = M4.inverted() @ p
        r_ = ease(t, T("ice1") - 0.15, T("ice1") + 0.42)
        a = need("ar")
        H_ = pinch(a.h, pl + dn * -0.004, V3((-0.36, 0.42, -0.83)), V3((-0.80, -0.55, 0.10)), 0.024)
        if g < 0.5:
            a.h.set((0.22, 0.30, 0.40, 0.50), 0.20)
        H_ = tr(V3((0.16, -0.30, 0.10)) * (1 - r_)) @ H_
        arm("ar", H_, (0.26, -0.34, -0.02), (0.75, -0.65, 0.1))
        st.hero = p + V3((0, 0, -0.12))
        fill(st, 0, (SX - 0.7, -1.7, 1.9), (SX, 0, 1.3), 0.7, 18, (1.0, 0.92, 0.80)), fill(st, 2, (SX - 0.12, -0.70, 1.46), (SX, 0.4, 1.55), 0.5, 13, (1.0, 0.92, 0.80)), fill(st, 1, L_(0.1, 0.3, 0.1), p, 0.4, 2.2, (1, 0.94, 0.86))
    if w == "mean":
        st.hero = V3((0, -1, 2.0))
    if w in ("dark", "ask1"):
        st.hero = V3((0, -1.5, 1.6))
    if w == "dark":                                             # home along the path, the bag drips
        st.moon.set(cam, V3((-0.36, 1.0, 0.50)), 0.028, 0.50)
        p = V3((0.150, -0.125 + 0.006 * S(5.1 * t), -0.50))
        sw = 0.10 * S(5.1 * t + 0.6)
        B_ = tr(L_(*p)) @ rot(sw, 4, "Y") @ rot(0.05 * S(4.3 * t), 4, "X")
        need("bag").set(B_ @ scl(F), 8)
        a = need("ar")
        H_ = pinch(a.h, p - dn * 0.012, V3((-0.30, -0.30, -0.90)), V3((-0.80, -0.55, 0.22)), 0.024)
        arm("ar", H_, (0.24, -0.36, 0.0), (0.8, -0.6, 0.1))
        need("drops").set(B_ @ V3((0, 0, -0.232 * F)), t, 0.0045 * F, 9.8 * F, 0.8)
        fill(st, 0, L_(-0.25, 0.20, 0.05), L_(*p), 1.5, 90, ice), fill(st, 1, L_(0.35, 0.1, -0.2), L_(0.14, -0.2, -0.5), 1.0, 50, warm), fill(st, 2, (0.0, -4.6, 3.0), (0, -4.2, 0), 1.6, 60, gold)
        st.hero = B_ @ V3((0, 0, -0.10 * F))
        st.hero = st.hero.lerp(V3((0, -1.5, 1.6)), ease(t, T("melting") + 0.5, T("melting") + 1.1))
    if w == "step":                                             # over it, like over a puddle
        k = (t - t0) / (t1 - t0)
        q = ease(k, 0.05, 0.80)
        y = -7.5 + 15.0 * q
        z = 0.03 + 5.1 * S(PI * min(1, max(0, (y + 7.5) / 15.0))) ** 0.85
        need("legr").set(tr((-0.15, y, z)) @ rot(PI, 4, "Z") @ rot(0.55 * S(2 * PI * q) , 4, "X") @ scl(F), (0.45 * C(PI * q), 0.05))
        st.hero = V3((0, -1.8, 2.2))
        fill(st, 0, (-5.0, -8.5, 6.0), (0, -1, 4.0), 2.0, 300, ice), fill(st, 1, (0.2, -4.9, 2.6), (-0.4, -2.9, 0.2), 0.8, 34, gold)
        pf = need("dust")
        for i in range(12):
            v = min(1.0, max(0.0, (k - 0.42) / 0.5))
            a_ = 2 * PI * i / 12
            pf.set(i, V3((C(a_) * (0.4 + 1.3 * v), -0.6 + S(a_) * 1.2, 4.6 - 3.0 * v * v)), cam, 0.25 + 0.5 * v, 0.14 * S(PI * v), (0.42, 0.32, 0.22), i)
    if w == "roof":
        H0 = V3((0.9, 1.0, 7.2))
        k = ease(t, t0 + 0.25, T("oh") + 1.0)
        d = 0.05 * S(1.1 * t)
        need("big").set(tr(H0 + V3((9.0 * (1 - k), 1.0, 15.0 * (1 - k) ** 1.3 + d))) @ rot(-0.25, 4, "Z") @ rot(-0.12 - 0.35 * (1 - k), 4, "X") @ scl(G), (0.10, -0.06))
        st.hero = V3((0.5, -1.0, 3.2))
        fill(st, 0, (-7.5, -9.0, 5.5), (0.8, 1.0, 8.5), 3.0, 620, ice), fill(st, 1, (0.6, -4.5, 2.4), (0.8, 0, 7.5), 1.5, 160, gold)
    if w == "sole":
        k = min(1.0, max(0.0, (t - T("got1") + 0.05) / 1.25))
        need("big").set(tr((0.75, -2.2, 15.0 - 12.6 * k ** 1.7)) @ rot(-0.12, 4, "Z") @ rot(-0.10 * (1 - k), 4, "X") @ scl(G), (0.05, 0.0))
        st.hero = V3((0.75, -2.6, 9.0 - 5.5 * k))
        fill(st, 0, (-1.4, -4.8, 1.2), (0.8, -2.4, 9), 1.5, 380, gold), fill(st, 1, (3.8, -5.2, 2.0), (0.8, -2.4, 9), 1.5, 260, ice)
    if w == "crouch":
        st.hero = V3((0, -2.6, 1.0))
        fill(st, 0, (-3.0, -7.5, 4.5), (-0.6, -2.5, 0.8), 1.5, 90, ice), fill(st, 1, (0.2, -4.9, 2.6), (-0.4, -2.9, 0.2), 0.8, 34, gold)
    # ------------------------------------------------ he is out
    if w in ("open", "tall", "sit", "black", "ask2", "bite", "no", "ice2", "puts", "both", "dinner"):
        z = lambda x, y: M.lz(x, y)                             # noqa: E731
        N_ = V3((0.0, -3.75, z(0, -3.75)))
        n = None
        if w == "open":
            q = ease(t, T("finally") - 0.42, T("finally") + 0.62)
            y = -1.35 - 2.40 * q
            duck = 1 - ease(y, -2.9, -3.5) if False else ease(y, -3.5, -2.9)
            up = ease(t, T("finally") + 0.20, T("finally") + 0.55) * (1 - ease(t, T("manners") - 0.55, T("manners") - 0.10))
            hs = tuple(((s * (0.27 + 0.13 * up), -0.10 - 0.05 * up, 0.86 + 0.78 * up + 0.03 * S(17 * t) * up), (s * 0.22 * up, -0.15, -1 + 1.95 * up), (-s * (1 - up), -0.8 * up - 0.1, 0.1)) for s in (-1, 1))
            nd = ease(t, T("manners") - 0.1, T("manners") + 0.12) * (1 - ease(t, T("manners") + 0.25, T("manners") + 0.5))
            go, ft = ease(q, 0.72, 1.0), []                     # and he comes to a stop on both feet
            for a_, s in zip(M.BT.stride(2.40 * q, 1.0)["feet"], (-1, 1)):
                ft.append(tuple(p_ + (r_ - p_) * go for p_, r_ in zip(a_, (0.088 * s, 0.03 * s, 0.0, 0.0))))
            n = old((0, y, z(0, min(-2.9, y)) + 0.03 * (1 - q)), 0.0, dict(smile=0.25 + 0.70 * q, nod=-0.16 + 0.35 * duck + 0.22 * nd), hs, curl=(0.10, 0.12, 0.14, 0.18) if up > 0.3 else (0.24, 0.30, 0.36, 0.42), lean=0.50 * duck, drop=0.10 * duck, feet=ft)
        if w == "tall":
            N_ = V3((-0.40, -3.75, z(-0.4, -3.75)))
            k = ease(t, T("tall") - 0.55, T("tall") - 0.05)
            tip = ease(t, T("tall") - 0.75, T("tall") - 0.35) * 0.07
            n = old(N_ + V3((0, 0, tip)), 0.10, dict(smile=0.80, nod=-0.14, yaw=0.30 * k, lids=0.96 * blink, gaze=(8 * k, 3)), (((-0.235, -0.09, 0.93), (0.72, -0.35, -0.55), (0.35, 0.90, -0.1)), ((0.17 + 0.26 * k, -0.13, 1.66 - 0.02 * k), (0.70, -0.55, 0.10), (0.05, 0.10, -1))), curl=(0.06, 0.08, 0.10, 0.14), lean=-0.05, feet=((-0.085, 0, -0.0, 0.22 * tip / 0.07), (0.085, 0, -0.0, 0.22 * tip / 0.07)))
            FP = V3((0.72, -3.80, z(0.72, -3.8)))
            need("flip").matrix_world = tr(FP + V3((0, 0, 0.098 * F))) @ rot(0.12, 4, "Z") @ rot(PI, 4, "Z") @ rot(-PI / 2 - 0.05, 4, "X") @ scl(F)
            top = W_.inverted() @ (FP + V3((0.02, 0.05, 0.262 * F)))
            a = need("ar")
            H_ = pinch(a.h, top, V3((-0.34, -0.72, -0.60)), V3((-0.72, 0.36, 0.30)), 0.020)
            arm("ar", H_, (0.30, 0.10, -0.06), (0.75, -0.35, 0.3))
        if w == "sit":
            N_ = V3((TA[0] - 0.42, TA[1] + 1.02, z(TA[0] - 0.42, TA[1] + 1.02)))
            pat = max(0.0, S(2 * PI * (t - T("sit")) / 0.62)) * (T("sit") - 0.05 < t < T("sit") + 1.0)
            k = ease(t, T("rice") - 0.75, T("rice") - 0.25)
            a0, a1 = V3((-0.44, -0.40, 0.74 - 0.10 * pat)), V3((-0.24, -0.10, 0.84))
            b0, b1 = V3((0.24, -0.08, 0.86)), V3((0.34, -0.46, 0.80))
            n = old(N_, -0.22 + 0.05 * k, dict(smile=1.0, nod=-0.06, yaw=-0.12 * (1 - k) + 0.10 * k, lids=0.95 * blink), ((tuple(a0.lerp(a1, k)), (-0.45, -0.80, -0.30), (0.05, -0.30, 1) if k < 0.5 else (0.9, 0.2, 0.1)), (tuple(b0.lerp(b1, k)), (0.30 * k, -0.45 * k - 0.05, -0.35 - 0.65 * (1 - k)), (-1 + k, -0.2 * k, 0.05 + k))), curl=(0.10, 0.13, 0.17, 0.22), lean=0.12 + 0.05 * pat)
        if w in ("black", "ask2", "bite", "no", "ice2"):
            give = {"black": 1.0, "ask2": 1.0, "bite": 1.0, "no": 1.0 - ease(t, T("no") + 0.25, T("no") + 0.95)}.get(w, 0.0)
            wob = 0.006 * S(2.3 * t)
            c = V3((0.0, -0.34 - 0.10 * give, 0.92 + 0.22 * give + wob))
            hs = tuple(((s * 0.150, c.y + 0.115, c.z - 0.030), (-s * 0.32, -0.94, 0.16), (-s * 0.62, 0.02, 0.78)) for s in (-1, 1))
            fc = dict(smile=1.0, nod=-0.10 + 0.02 * S(1.6 * t), tilt=0.05 * S(0.9 * t), lids=0.90 * blink, jaw=0.34)
            lean = 0.06
            if w == "no":
                k = ease(t, T("no") + 0.15, T("no") + 0.75)
                fc = dict(smile=1.0 - 1.0 * k, nod=-0.10 + 0.30 * k, tilt=0.10 * k, lids=(0.90 - 0.22 * k) * blink, jaw=0.34 * (1 - k), gaze=(0, -8 * k))
            if w == "ice2":
                k, hug = ease(t, T("ice2") - 0.10, T("ice2") + 0.15), ease(t, T("ice3") - 0.18, T("ice3") + 0.08)
                hop = abs(S(2 * PI * (t - T("ice3")) / 0.62)) * 0.10 * (t > T("ice3")) * (t < T("ice3") + 1.24)
                fc = dict(smile=0.05 + 0.25 * k + 0.70 * hug, nod=0.12 - 0.26 * k + 0.04 * hug, lids=(0.80 + 0.28 * k) * blink, jaw=max(1.0 * says["nuno"], 0.35 * hug), yaw=0.10 * (1 - hug), tilt=0.10 * hug)
                cu0 = N_ + V3((0.10, -0.62, 1.10))
                cu1 = N_ + V3((0.0, -0.430, 0.98 + hop))
                cu = cu0.lerp(cu1, hug)
                need("cube").matrix_world = tr(cu) @ rot(0.35 - 0.2 * hug, 4, "Z") @ rot(0.12, 4, "X")
                lo = [V3((s * 0.27, -0.12, 0.84)) for s in (-1, 1)]
                hs = tuple((tuple(l_.lerp(V3((s * 0.222, -0.350, 0.965 + 0.03 * s + hop * 0)), hug)), tuple(V3((0, -0.2, -1)).lerp(V3((-s * 0.05, -0.99, 0.10)), hug)), tuple(V3((-s, 0, 0)).lerp(V3((-s * 0.99, 0.05, 0.0)), hug))) for l_, s in zip(lo, (-1, 1)))
                a = need("ar")
                H_ = pinch(a.h, W_.inverted() @ (cu0 + V3((0, 0, 0.06))), V3((-0.42, -0.62, -0.66)), V3((-0.62, 0.45, 0.0)), 0.050)
                of = ease(t, T("ice3") - 0.10, T("ice3") + 0.45)
                if of > 0.02:
                    a.h.set((0.30, 0.36, 0.44, 0.52), 0.15)
                arm("ar", tr(V3((0.10, 0.16, 0.10)) * of) @ H_, (0.30, 0.06, -0.10), (0.75, -0.35, 0.3))
                N_ = N_ + V3((0, 0, hop))
            n = old(N_, 0.0, fc, hs, curl=(0.05, 0.07, 0.09, 0.12) if w == "ice2" else (0.30, 0.34, 0.38, 0.42), lean=lean)
            if w in ("black", "ask2", "no"):
                need("bowl").matrix_world = tr(N_ + c) @ rot(0.10 * give, 4, "X")
            if w == "bite":                                     # my own hand takes it, and up it comes
                k = ease(t, t0 + 0.05, T("bite") + 0.12)
                k2 = ease(t, T("bite") + 0.05, T("bite") + 0.42)
                p0 = W_.inverted() @ (N_ + c)
                p = p0.lerp(V3((0.004, -0.045, -0.215)), k).lerp(V3((0.0, -0.105, -0.060)), k2)
                X = W_ @ tr(p)
                need("bowl").matrix_world = tr(X.translation) @ rot(0.5 * k2 - 0.15, 4, "X")
                a = need("ar")
                H_ = pinch(a.h, p + V3((0.0, 0.001, 0.0)), V3((-0.62, 0.44, -0.64)), V3((-0.52, -0.28, 0.80)), 0.030)
                arm("ar", H_, (0.22, -0.30, 0.02), (0.75, -0.65, 0.1))
                st.hero = X.translation.lerp(n.eye, ease(t, T("bite") + 0.36, T("bite") + 0.60))
                fill(st, 2, L_(-0.10, 0.12, -0.02), X.translation, 0.8, 24, warm)
        if w == "puts":                                         # he sets it down before his door
            k = ease(t, T("puts") - 0.10, T("puts") + 0.42)
            of = ease(t, T("puts") + 0.62, T("puts") + 1.05)
            N_ = V3((0.0, -3.50, z(0, -3.50)))
            cu = V3((0.0, -4.10, z(0, -4.10) + 0.185 + 0.42 * (1 - k)))
            need("cube").matrix_world = tr(cu) @ rot(0.15, 4, "Z")
            X = N_
            hs = tuple((tuple(V3((s * (0.228 + 0.05 * of), cu.y - X.y + 0.10 + 0.16 * of, cu.z - X.z + 0.06 + 0.42 * of)), ), (-s * 0.03, -0.90, -0.40 - 0.5 * of), (-s * 0.99, 0.03, 0.05)) for s in (-1, 1))
            hs = tuple((h[0][0], h[1], h[2]) if isinstance(h[0][0], (tuple, V3)) else h for h in hs)
            n = old(N_, 0.0, dict(smile=0.55, nod=0.25 - 0.55 * of, lids=0.90 * blink, gaze=(0, -10 * (1 - of))), hs, curl=(0.05, 0.07, 0.09, 0.12), lean=0.62 - 0.10 * (1 - k) - 0.45 * of, drop=0.30 - 0.18 * of, knees=(0.35, 0.35))
        if w == "both":
            k = ease(t, t0 + 0.05, t0 + 0.70)
            sz = z(-0.8, -3.62)
            look_ = ease(t, T("next") + 0.75, T("next") + 1.20)
            n = old((-0.86, -3.44, sz), 0.45, dict(smile=0.85, nod=0.10, yaw=0.30 - 0.42 * look_, lids=0.90 * blink), (((-0.17, -0.40, 0.62), (0.10, -0.75, -0.55), (0.35, 0.1, -1)), ((0.17, -0.40, 0.62), (-0.10, -0.75, -0.55), (-0.35, 0.1, -1))), curl=(0.20, 0.26, 0.32, 0.40), drop=0.44 * k, feet=((-0.13, -0.44 * k, 0, 0), (0.13, -0.44 * k, 0, 0)), knees=(0.30 * k, 0.30 * k), lean=0.10 * k + 0.15 * S(PI * k))
            need("cube").matrix_world = tr((0.0, -4.10, z(0, -4.10) + 0.185)) @ rot(0.15, 4, "Z")
            b = need("boy")
            r_, s_ = ease(t, t0 + 0.10, T("they") + 0.55), ease(t, T("they") + 0.50, T("next") + 0.05)
            x, y = 0.05 + 0.79 * r_, -2.30 - 1.14 * r_
            pt = ease(t, T("next") + 0.1, T("next") + 0.35) * (1 - ease(t, T("next") + 0.60, T("next") + 0.85))
            tn = 0.75 - 1.30 * s_
            fc = dict(lids=0.98 * blink, smile=0.45, yaw=-0.25 * (1 - look_) + 0.30 * look_, nod=0.10 - 0.08 * look_)
            sz = z(0.78, -3.56)
            b.stand(x, y, tn, sz - 0.115 * s_ * 0 + 0.0 - 0.245 * s_ + 0.02, step=1.6 * r_ if r_ < 1 else None, face=fc, hands=(None, None))
            M.seated(b, s_)
            fill(st, 2, (2.0, -5.4, 1.5), (1.10, -3.6, 0.7), 0.5, 14, warm)
        if n is not None:
            e_ = n.eye
            if w != "bite":
                st.hero = e_
            fill(st, 0, e_ + (V3((-0.9, -1.5, -0.05)) if w == "sit" else V3((-1.3, -1.5, 0.35))), e_, 0.6, 30 if w == "sit" else 26, warm), fill(st, 1, e_ + V3((1.5, -1.0, 0.7)), e_, 0.6, 16, ice)
        fill(st, 3, (0.2, -5.4, 2.9), (0.0, -3.6, 0.2), 0.8, 26, gold)
        if w == "tall":
            fill(st, 2, (1.5, -6.6, 2.4), (0.72, -3.8, 1.2), 0.8, 11, warm)
        if w == "black":
            st.hero = N_ + V3((0, -0.44, 1.16))
        if w == "puts":
            st.hero = V3((0, -4.2, 0.45))
        if w == "both":
            st.hero = V3((0, -4.0, 0.8))
        if w in ("dinner", "sit"):
            D0 = V3((TA[0], TA[1], z(*TA) + 0.42))
            if w == "dinner":
                st.hero = D0
                fill(st, 0, D0 + V3((-1.3, -0.9, 1.6)), D0, 0.5, 34, warm), fill(st, 1, D0 + V3((1.4, 0.4, 1.4)), D0, 0.5, 22, ice)
            pf = need("steam")
            for i in range(9):
                v = (0.22 * t + i / 9) % 1.0
                b_ = D0 + V3(((-0.24, -0.06, 0.06), (0.06, 0.10, 0.06), (0.27, -0.10, 0.06))[i % 3])
                pf.set(i, b_ + V3((0.03 * S(5 * v + i), 0.02 * C(4 * v + i), 0.45 * v)), cam, 0.05 + 0.10 * v, 0.10 * S(PI * v) ** 1.4, (0.72, 0.68, 0.62), v * 2 + i)
    # ------------------------------------------------ the grass grows
    if w == "grass":
        st.hero = V3((0.4, -4.0, 2.0))
        st.moon.set(cam, V3((-0.30, 1.0, 0.72)), 0.028, 0.45)
    if w in ("hello", "foot"):
        a = need("tala")
        s = 1.25 * (t - T("t3")) if w == "hello" else 2.2
        q = 0.12 * S(2.4 * t)
        X = tr((-0.4, 19.5 - 2.3 * s, M.lz(-0.4, 17.0))) @ rot(0.12, 4, "Z") @ scl(F)
        if w == "hello":
            to, li = need("torch")
            hm = V3((-0.250, -0.300, 1.000))
            A = V3((0.20 + 0.45 * S(1.9 * t), -0.80, -0.36)).normalized()
            Y = tr(hm) @ (-A).to_track_quat("Y", "Z").to_matrix().to_4x4()
            a.arms[0].h.set((1.02, 1.05, 1.08, 1.12), 0.85)
            a.pose(Matrix.Identity(4), sit=False, hands=(fist(hm, A, (0.6, 0.1, 0.5), 1), None), hint=((-0.7, 0.45, -0.5), (0.7, 0.35, -0.6)), yaw=0.30 * S(1.3 * t), nod=0.16, smile=0.0, lids=1.0 * blink, jaw=0.9 * says["big"])
            a.big(X)
            bpy.context.view_layer.update()
            to.matrix_world = X @ Y
            li.data.energy = 9000
            e_ = X @ V3((0, -0.1, 1.50))
            st.hero = e_
            fill(st, 0, X @ V3((0.15, -0.85, 0.75)), e_, 2.0, 420, warm), fill(st, 1, X @ V3((-0.9, -0.5, 1.9)), e_, 2.0, 420, ice)
        else:
            k = min(1.0, max(0.0, (t - T("got2") + 0.08) / 1.05))
            need("her").set(tr((cam.x + 0.05, cam.y + 0.55, 10.5 - 8.95 * k ** 1.6)) @ rot(0.08, 4, "Z") @ rot(-0.22 * (1 - k), 4, "X") @ scl(F), (0.08, 0.0))
            st.hero = V3((cam.x, cam.y + 0.5, 9.0 - 6.6 * k))
            fill(st, 0, cam + V3((-2.2, 1.6, 0.0)), cam + V3((0, 0.6, 6)), 1.0, 190, warm), fill(st, 1, cam + V3((2.2, 1.0, 0.2)), cam + V3((0, 0.6, 6)), 1.0, 130, ice)
    # ------------------------------------------------ home
    if w in ("offer", "said", "good", "photo"):
        P_ = V3((0.66, -0.62, FL + 0.012))
        k = ease(t, T("good") + 0.55, T("brother") - 0.02)
        fc = dict(yaw=0.02, nod=0.10, smile=0.06, lids=1.0 * blink)
        if w == "good":
            fc = dict(yaw=0.02 - 0.85 * k, nod=0.14 - 0.06 * k, smile=0.16 - 0.10 * k, lids=(0.95 - 0.10 * k) * blink, gaze=(-12 * k, 0))
        if w == "photo":
            fc = dict(yaw=-0.95, nod=0.08, smile=0.05, lids=0.85 * blink, gaze=(-12, 0))
        fc["yaw"] += 0.42
        if w != "photo":
            a = cousin(P_, -0.10, False, fc)
            e_ = a.eye
            st.hero = e_
            fill(st, 0, e_ + V3((-0.75, -0.85, 0.30)), e_, 0.35, 11.0, warm), fill(st, 1, e_ + V3((0.9, -0.5, 0.1)), e_, 0.3, 3.0, ice)
        PH = V3((0.05, -0.03, FL + 1.42))
        if w == "photo":
            st.hero = PH
            fill(st, 0, PH + V3((0.45, -0.8, 0.35)), PH, 0.4, 7, warm), fill(st, 1, PH + V3((-0.6, -0.7, 0.1)), PH, 0.3, 2.0, ice)
        if w == "said":                                         # one lump is missing
            p = V3((0.030, -0.030 + 0.03 * (1 - ease(u, 0, 0.35)), -0.46))
            B_ = tr(L_(*p)) @ rot(0.06 * S(3.0 * t), 4, "Y")
            need("bag").set(B_, 5)
            h = need("ar")
            H_ = pinch(h.h, p - dn * 0.012, V3((-0.36, 0.34, -0.87)), V3((-0.80, -0.55, 0.12)), 0.024)
            arm("ar", H_, (0.24, -0.34, 0.0), (0.8, -0.6, 0.1))
            need("drops").set(B_ @ V3((0, 0, -0.232)), t, 0.0045, 9.8, 0.8, FL)
            st.hero = B_ @ V3((0, 0, -0.10))
            fill(st, 2, L_(-0.25, 0.20, -0.05), st.hero, 0.3, 1.5, ice), fill(st, 3, L_(0.30, 0.10, -0.15), st.hero, 0.3, 0.6, warm)
    if w == "bed":                                              # something stands in front of the moon
        k = ease(t, T("out") - 0.45, T("out") + 0.20)
        md = V3((0.02, 1.0, 0.20)).normalized()
        st.moon.set(cam, md, 0.030, 1.0 - 0.93 * k)
        c = cam + md * (17.0 / md.y)
        need("big").set(tr((c.x + 7.0 * (1 - k) + 0.06 * S(0.8 * t), c.y, -4.0)) @ rot(-PI / 2, 4, "Z") @ scl(G), (0.05, 0.0))
        fill(st, 0, (BX - 0.8, 2.2, 1.7), (BX, 0.2, 0.6), 0.5, 12 - 9.5 * k, ice)
        st.sun.data.energy = 2.4 - 1.9 * k
        st.hero = V3((BX, 2.7, 1.4))
    if w == "leg":                                              # over the house he goes, and he takes care
        q = ease(u, -0.25, 1.15)
        st.moon.set(cam, V3((0.30, 1.0, 0.74)), 0.034, 0.7)
        need("big").set(tr((8.5 - 13.5 * q, 1.0, 5.2 + 3.9 * S(PI * (0.18 + 0.62 * q)))) @ rot(-PI / 2, 4, "Z") @ rot(0.30 - 0.55 * q, 4, "X") @ scl(G), (-0.22 + 0.40 * q, 0.0))
        st.hero = V3((0.5, -1.0, 4.0))
        fill(st, 0, (-9.0, -9.0, 5.0), (0.8, 1.0, 9.0), 3.0, 700, ice), fill(st, 1, (0.6, -4.5, 2.4), (0.8, 0, 9.5), 1.5, 170, gold)
    if w == "top":
        st.hero = V3((0, 0, 2.5))
        fill(st, 0, (0.3, -4.9, 4.2), (0.3, -4.0, 0), 1.6, 90, gold)
    # ------------------------------------------------ the lens
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * {"hook": 0.30, "tiny": 0.55, "mean": 0.30, "dark": 0.45, "ask1": 0.30, "step": 0.9, "nothing": 0.55, "crouch": 0.45, "open": 0.55, "tall": 0.7, "dinner": 0.7, "sit": 0.6, "black": 0.9, "ask2": 0.7, "bite": 0.9, "grass": 0.6, "hello": 0.8, "foot": 1.0, "no": 0.7, "ice2": 0.7,
                                "puts": 0.7, "both": 0.6, "cousin": 1.6, "ice": 2.2, "way": 1.6, "whoever": 1.3, "roof": 2.0, "sole": 2.5, "offer": 1.6, "said": 2.0, "good": 1.7, "photo": 1.8, "bed": 3.0, "leg": 2.0, "top": 0.35}.get(w, 1.5)
    bpy.context.view_layer.update()
    st.cam_o.data.dof.focus_distance = focus(st, f)


def focus(st, f):
    from mathutils import Vector as V3
    return max(0.10, -(f["cam"].inverted() @ V3(st.hero)).z)


CHOICES = [dict(id="c1", title="WHAT DO YOU DO?", a="STEP OVER IT", b="SAY EXCUSE ME", wrong="a", rewind="rw1", again="d1-0.15"), dict(id="c2", title="HE MADE IT FOR YOU", a="JUST ONE BITE", b="NO, THANK YOU", wrong="a", rewind="rw2", again="e1-0.15")]
BLACK = [("got1+1.22", "rw1"), ("got2+1.00", "rw2")]
MUTE = [("got1+1.55", "rw1"), ("got2+1.40", "rw2")]
PAIRS = [("nuno", "mound"), ("nuno", "table"), ("nuno", "bowl"), ("nuno", "cube"), ("nuno", "seats"), ("boy", "mound"), ("boy", "nuno"), ("boy", "seats"), ("boy", "cube"), ("hand", "nuno"), ("hand", "bag"), ("tala", "house"), ("tala", "fan"), ("legs", "mound"), ("big", "house"), ("nb", "store"), ("hand", "store")]


def movers(st):
    import bpy
    import punso as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
            if k in ("pb", "pk"):
                bpy.context.view_layer.update()
                st.got[k + "_"] = st.got[k].matrix_world.copy()
    g = st.got
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    b = g["boy"]
    boy = [o for o in M.fam(b.g.root) + M.fam(b.h.root) + [o for q in b.g.hands for o in M.fam(q.root)] + [o for q in b.g.arms for e in q for o in M.fam(e)] if o.type in ("MESH", "CURVE")]
    return dict(nuno=g["nuno"].objs(), boy=boy, tala=g["tala"].objs(), mound=mesh(g["mound"].root), table=mesh(g["table"].root), seats=list(g["seats"]), bowl=mesh(g["bowl"]), cube=mesh(g["cube"]), bag=mesh(g["bag"].root), fan=mesh(g["fan"]), house=mesh(g["house"].h), store=mesh(g["store"].root),
                hand=g["ar"].objs(), nb=g["nb"].objs(), legs=g["legr"].objs() + g["legl"].objs(), big=g["big"].objs()), \
        ("nu_", "l_", "h_", "tl_", "bo", "ar", "nb", "pu_", "fi_", "ba_", "so_", "bd_", "leg", "big", "ta_", "cp_", "bg_", "cu", "fn_", "st_s", "pr_")


def _camera():
    X, S_ = BX, SX
    up = lambda q: tuple(1.17 * v + d for v, d in zip(q, (0, 1.0, 0)))                                                        # noqa: E731
    Q1 = ((0.45, -13.6, 8.9), (0.10, 0, 1.75), 27)
    Q2 = ((0.16, -5.95, 1.72), (0.01, -3.8, 1.33), 34)
    GR = ((1.7, 5.6, 1.05), (0.0, 14.5, 6.6), 20)
    keys = dict(
        hook=[(0, *HK), (1, (0.25, -9.4, 6.3), (0.0, -1.2, 1.5), 27)],
        tiny=[(0, (0.45, -8.4, 1.55), (-0.72, -3.0, 1.20), 23), (1, (0.30, -7.7, 1.45), (-0.74, -3.0, 1.12), 24)],
        cousin=[(0, (0.55, -4.0, 1.60), (0.86, -1.0, 1.52), 29), (1, (0.62, -3.6, 1.62), (0.88, -1.0, 1.56), 30)],
        ice=[(0, (S_ - 0.08, -1.62, 1.50), (S_ - 0.14, 0, 1.37), 26), (1, (S_ - 0.06, -1.50, 1.50), (S_ - 0.06, 0, 1.33), 27)],
        way=[(0, (0.86, -2.55, 1.76), (0.93, -1.0, 1.66), 36), (1, (0.88, -2.35, 1.76), (0.93, -1.0, 1.67), 38)],
        mean=[(0, (0.7, -14.5, 8.8), (0.15, 0, 1.7), 26), (1, (0.5, -12.6, 8.4), (0.10, 0, 1.6), 27)],
        whoever=[(0, (1.42, -2.25, 1.46), (0.74, -1.0, 1.83), 34), (1, (1.38, -2.15, 1.46), (0.72, -1.0, 1.84), 35)],
        dark=[(0, (0.2, -41.0, 9.1), (0.3, 8.0, 5.0), 23), (1, (0.4, -29.0, 9.1), (0.2, 8.0, 4.4), 23)],
        ask1=[("mound2-0.45", (0.6, -16.5, 9.1), (0.12, 0, 1.9), 26), ("middle+0.3", *Q1), ("c1", (0.44, -13.4, 8.85), (0.10, 0, 1.75), 27), ("w1-0.11", (0.44, -13.2, 8.80), (0.10, 0, 1.72), 27)],
        step=[(0, (-3.9, -8.9, 1.2), (0.2, 0, 3.0), 21), (1, (-3.7, -8.6, 1.2), (0.2, 0.3, 3.0), 21)],
        nothing=[(0, (-0.9, -8.6, 1.30), (0.55, 0, 2.55), 22), (1, (-0.8, -8.0, 1.25), (0.45, 0, 2.35), 23)],
        roof=[(0, (-6.2, -11.8, 1.1), (0.7, 1.0, 6.0), 19), (1, (-5.7, -11.0, 1.1), (0.7, 1.0, 6.2), 19)],
        sole=[(0, (0.9, -4.6, 1.15), (0.8, -2.0, 7.2), 18), (1, (0.9, -4.5, 1.05), (0.8, -2.4, 7.2), 18)],
        crouch=[(0, (0.44, -13.0, 8.7), (0.10, 0, 1.70), 27), (0.75, (0.30, -8.6, 2.3), (0.02, -2.4, 1.10), 27), (1, (0.28, -8.3, 2.15), (0.02, -2.4, 1.08), 27)],
        open=[(0, (0.30, -7.3, 1.50), (-0.02, -2.6, 1.05), 27), (0.45, (0.26, -6.9, 1.52), (-0.02, -3.2, 1.10), 28), (1, (0.20, -6.0, 1.55), (-0.02, -3.7, 1.32), 32)],
        tall=[(0, (0.18, -6.9, 1.50), (0.14, -3.8, 1.06), 27), (1, (0.18, -6.6, 1.50), (0.14, -3.8, 1.08), 28)],
        dinner=[(0, (TA[0] - 0.55, TA[1] - 2.0, 2.05), (TA[0], TA[1] + 0.02, 0.45), 30), (1, (TA[0] - 0.30, TA[1] - 1.7, 1.85), (TA[0], TA[1] + 0.02, 0.46), 32)],
        sit=[(0, (TA[0] - 0.62, TA[1] - 2.75, 1.70), (TA[0] - 0.24, TA[1] + 1.0, 0.98), 26), (1, (TA[0] - 0.60, TA[1] - 2.35, 1.66), (TA[0] - 0.24, TA[1] + 1.0, 1.00), 27)],
        black=[(0, (0.16, -5.25, 1.95), (0.0, -4.15, 1.14), 34), (1, (0.12, -5.10, 1.85), (0.0, -4.15, 1.15), 37)],
        ask2=[("happy-0.60", (0.20, -6.25, 1.74), (0.01, -3.8, 1.34), 33), ("c2", *Q2), ("w2-0.11", (0.15, -5.85, 1.72), (0.01, -3.8, 1.33), 34)],
        bite=[(0, (0.15, -6.10, 1.85), (0.01, -3.8, 1.30), 28), (1, (0.15, -6.20, 1.95), (0.01, -3.8, 1.36), 29)],
        grass=[(0, (3.9, -18.2, 8.9), (1.4, 0, 2.4), 22), ("grass+0.15", (3.9, -18.1, 8.2), (1.4, 0, 2.6), 22), ("taller+0.55", (4.0, -17.3, 1.10), (1.9, 0, 4.4), 22), (1, (4.0, -17.2, 0.92), (1.9, 0, 4.6), 22)],
        hello=[(0, *GR), (1, (1.7, 5.7, 1.0), (0.0, 13.6, 7.4), 20)],
        foot=[(0, (1.7, 5.7, 1.0), (1.3, 7.6, 6.2), 19), (1, (1.7, 5.7, 0.95), (1.5, 7.2, 6.6), 19)],
        no=[(0, (0.15, -5.80, 1.70), (0.01, -3.8, 1.36), 35), (1, (0.15, -5.55, 1.68), (0.01, -3.8, 1.36), 36)],
        ice2=[(0, (0.25, -7.3, 1.75), (0.04, -3.8, 1.26), 29), (0.6, (0.22, -6.9, 1.72), (0.02, -3.8, 1.26), 29), (1, (0.20, -6.7, 1.70), (0.01, -3.8, 1.27), 30)],
        puts=[(0, (0.55, -7.3, 1.30), (0.0, -4.0, 0.72), 30), (1, (0.50, -7.0, 1.30), (0.0, -4.0, 0.80), 30)],
        both=[(0, (0.28, -7.8, 1.55), (0.0, -3.6, 0.86), 28), (1, (0.18, -6.9, 1.40), (0.0, -3.6, 0.78), 29)],
        offer=[(0, (0.96, -1.60, 2.36), (0.56, -0.62, 2.45), 31), (1, (0.95, -1.54, 2.37), (0.57, -0.62, 2.46), 33)],
        said=[(0, (0.96, -1.62, 2.36), (0.72, -0.62, 2.16), 27), (1, (0.96, -1.60, 2.36), (0.72, -0.62, 2.20), 27)],
        good=[(0, (0.94, -1.52, 2.38), (0.50, -0.62, 2.46), 33), (1, (0.92, -1.50, 2.38), (0.45, -0.62, 2.46), 33)],
        photo=[(0, (0.52, -1.02, 2.39), (0.13, -0.03, 2.42), 34), (0.55, (0.24, -0.62, 2.41), (0.05, -0.03, 2.42), 34), (1, (0.21, -0.56, 2.41), (0.05, -0.03, 2.42), 35)],
        bed=[(0, (X + 0.05, -0.62, 1.02), (X + 0.08, 2.7, 1.34), 24), (1, (X + 0.05, -0.58, 1.03), (X + 0.08, 2.7, 1.36), 25)],
        leg=[(0, (-7.4, -15.0, 1.2), (0.4, 1.0, 6.3), 18), (1, (-7.0, -14.4, 1.2), (0.2, 1.0, 6.3), 18)],
        top=[("v2-0.15", (0.9, -21.0, 25.0), (0.05, 1.0, 1.8), 27), ("v2_e+0.6", up(HK[0]), up(HK[1]), 27), ("end+0.3", up(HK[0]), up(HK[1]), 27)],
    )
    out = []
    for a, b, n in SHOTS:
        for i, k in enumerate(keys[n]):
            s = k[0]
            cut = ("cut",) if i == 0 else ()
            if isinstance(s, str):
                if n in ("ask1", "ask2") and a.startswith("rw"):    # back at the question the picture stands still
                    if i < len(keys[n]) - 1:
                        continue
                    out += [(a, *look(*k[1:4], "cut")), (_at(b, -0.01), *look(*k[1:4]))]
                    continue
                out.append((s, *look(*k[1:4], *cut)))
                continue
            out.append(((a, b, s), *look(*k[1:4], *cut)))
    return out


def _at(a, d):
    """A mark a little earlier or later: "b1-0.15", -0.01 -> "b1-0.16"."""
    import re
    q = re.match(r"^(.*?)([+-]\d+\.?\d*)?$", a)
    return f"{q.group(1)}{float(q.group(2) or 0) + d:+.3f}"


def _timed(K):
    """Keys given as a part of a shot get their time in seconds (the narration is recorded, the marks stand)."""
    import dstage
    T = dstage.Clock(dict(slug="anthill"))
    out = []
    for q in K:
        if isinstance(q[0], tuple):
            a, b, s = q[0]
            a = T(a)
            b = END if b.startswith("end") else T(b)
            q = (f"{a + (b - a - 0.012) * s:.3f}", *q[1:])
        out.append(q)
    return out


CAPS = []

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    """One sound; `hit` is where in the file its first strike lies, so that `at` is what the eye sees."""
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(name, at, to, vol, **k):
    return (name, at, to, vol, dict(dict(loop=False, fade=0.3, fadein=0.02), **k))


MIX = [
    # hook: a small light, a small tune
    ("path_night", "0", "b1-0.15", 0.28, LOOP), tune("tiny_tune", "0", "b1-0.15", 0.30, fade=0.10), ("flop_walk", "0", "past-0.60", 0.24, LOOP), one("flop_walk", "past", 0.42, 0.50, 0.02, fade=0.1),
    # by day: my cousin, the ice, the mound
    ("barrio_day", "b1-0.15", "b3-0.15", 0.24, LOOP), ("fan_leaf", "b1-0.15", "ice1-0.45", 0.26, dict(LOOP, rate=0.942, start=0.241)), ("fan_leaf", "t1-0.15", "mound1-0.10", 0.24, dict(LOOP, rate=0.433, start=0.293)), ("fan_leaf", "t2-0.15", "b3-0.15", 0.20, dict(LOOP, rate=0.433, start=0.236)), one("ice_knock", "ice1+0.48", 1.0, 0.46, 0.02),
    one("ice_knock", "ice1+1.05", 0.9, 0.26, 0.02, rate=1.12),
    # dark
    ("path_night", "b3-0.15", "w1-0.10", 0.28, LOOP), ("flop_walk", "b3-0.15", "mound2-0.45", 0.30, dict(LOOP, rate=0.909)), ("slow_drips", "melting-0.60", "mound2-0.30", 0.34, LOOP), tune("tiny_tune", "mound2-0.40", "c1_e", 0.19, fade=0.4, fadein=0.5),
    # over it
    ("path_night", "w1-0.10", "nothing+0.50", 0.24, LOOP), tune("tiny_tune", "w1-0.10", "nothing+0.49", 0.24, start=2.48, fade=0.02), one("over_air", "w1+0.52", 1.75, 0.30, 1.05, rate=1.30, fade=0.4), one("giant_down", "see-0.38", 1.6, 0.34, 0.04, rate=1.35, fade=0.5),
    ("path_night", "nothing+0.50", "got1+1.22", 0.10, dict(fade=0.05, fadein=0.03, lp=700)), one("latch_shut", "nothing+0.49", 0.5, 0.18),
    one("over_air", "oh-0.05", 2.9, 0.50, 1.35, fade=0.5), one("over_air", "got1+0.80", 1.8, 0.60, 1.35, fade=0.05), one("giant_down", "got1+1.20", 0.42, 0.72, 0.04, fade=0.05),
    ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE),
    # tabi tabi po
    ("path_night", "rw1", "c2_e", 0.26, LOOP), tune("tiny_tune", "d1-0.15", "finally-0.65", 0.24, fade=0.05), one("tiny_door", "finally+0.04", 1.45, 0.50, 0.80), tune("tiny_tune", "finally+0.05", "c2", 0.21, start=2.48, fade=1.5, fadein=0.3),
    one("flop_walk", "tall-0.08", 0.42, 0.44, 0.02, fade=0.1), one("cap_ring", "rice-0.28", 0.9, 0.20, 0.02),
    # one bite
    ("path_night", "w2-0.10", "grass", 0.24, LOOP), one("rice_bite", "bite+0.42", 0.85, 0.62, 0.05), ("path_night", "grass", "got2+1.00", 0.28, dict(fade=0.05, fadein=0.5, rate=0.62)), one("grass_up", "grass-0.05", 2.7, 0.56, 0.35, rate=1.25),
    one("giant_down", "t3-0.22", 1.8, 0.36, 0.04, rate=1.10, fade=0.6), one("over_air", "got2+0.62", 1.9, 0.62, 1.35, fade=0.05), one("giant_down", "got2+0.99", 0.46, 0.74, 0.04, fade=0.05),
    ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE),
    # ice
    ("path_night", "rw2", "t4-0.15", 0.26, LOOP), one("ice_knock", "have+0.45", 1.0, 0.36, 0.02), one("ice_down", "puts+0.42", 1.9, 0.56, 0.05), tune("tiny_tune", "ice3-0.05", "t4-0.15", 0.25, fade=0.12, fadein=0.1), one("bare_pats", "they-0.10", 1.35, 0.26),
    # home
    ("path_night", "t4-0.15", "f2-0.25", 0.15, dict(LOOP, lp=2400)), one("board_drop", "t4-0.12", 0.8, 0.12, 0.02), ("slow_drips", "f1-0.15", "t5-0.15", 0.30, LOOP),
    # somebody comes along the path
    ("path_night", "f2-0.25", "out-0.40", 0.20, dict(LOOP, lp=1500)), ("path_night", "out-0.40", "v1-0.15", 0.08, dict(LOOP, lp=500)), one("moon_out", "out-0.15", 2.2, 0.30, 0.90, fade=0.5), one("bed_creak", "f2+0.10", 1.6, 0.16),
    ("path_night", "v1-0.15", "end", 0.22, LOOP), one("over_air", "v1+1.15", 2.9, 0.56, 1.35, fade=0.6), one("giant_down", "v2-0.13", 2.8, 0.40, 0.04, fade=1.0), tune("big_tune", "v1-0.05", "end", 0.30, fade=0.05, fadein=0.3),
]
SOUND = dict(drone=[("0", 0.10), ("b1-0.15", 0.03), ("b3-0.15", 0.08), ("mound2", 0.20), ("c1", 0.40), ("w1", 0.16), ("nothing", 0.12), ("nothing+0.55", 0.34), ("house", 0.42), ("got1", 0.48), ("rw1", 0.10), ("d1-0.15", 0.12), ("finally-0.4", 0.05),
                    ("black", 0.20), ("happy", 0.24), ("c2", 0.40), ("w2", 0.24), ("grass", 0.36), ("got2", 0.48), ("rw2", 0.12), ("ice2", 0.05), ("t4-0.15", 0.10), ("good", 0.14), ("brother", 0.30), ("yes", 0.40), ("f2-0.25", 0.22), ("out", 0.44), ("v1", 0.26),
                    ("v2", 0.16), ("tip", 0.10)],
             booms=[("nothing+0.50", 0.30), ("oh", 0.34), ("got1+1.20", 0.34), ("black", 0.16), ("grass", 0.28), ("t3", 0.22), ("got2+0.99", 0.34), ("yes", 0.36), ("out", 0.22), ("v2-0.10", 0.20)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[])
EP = dict(
    slug="anthill", look="bukid", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_timed(_camera()), cap_y=CAPS, choices=CHOICES,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    spoken={"tabi tabi po": "tah-bee tah-bee poh", "Tabi tabi po": "Tah-bee tah-bee poh"},
    say=SAY,
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
