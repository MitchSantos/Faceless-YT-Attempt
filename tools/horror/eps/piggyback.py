"""EP65 There's a Man on My Back (Hildesheim, the Huckup), decision video.

One apple from the old tree behind the church, and somebody jumps on my back. He doesn't get heavier from the walking.
Clues: the basket in Mom's kitchen, the peel in her hand, the low branches that somebody has picked before me.
"""
from pathlib import Path
import math
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE)), sys.path.insert(0, str(HERE.parent / "explainer"))

SAY = [
    dict(id="a1", text="There's a man on my back.", gain=1.75, pre=0.40, post=0.45, marks={"man": "man"}),
    dict(id="a2", text="And he's getting heavier.", gain=1.28, post=0.80, marks={"heavier": "heavier"}),
    dict(id="b1", text="It started with an apple.", post=0.50, marks={"apple": "apple"}),
    dict(id="b2", text="The old tree behind the church has a sign on it. ... I can read. ... I just wanted one.", post=0.55, marks={"sign": "sign", "read": "read", "one": "one"}),
    dict(id="b3", text="Nobody saw me. ... And then something jumped on my back.", post=0.95, marks={"nobody": "Nobody", "jumped": "jumped"}),
    dict(id="h1", text="Evening, boy. ... What's in your pocket?", voice="huck", post=0.45, marks={"evening": "Evening", "pocket": "pocket"}),
    dict(id="c1", hold=6.0),
    dict(id="w1", text="Nothing!", gain=1.3, pre=0.1, post=0.40),
    dict(id="h2", text="Nothing? ... Oh, that's a heavy one.", voice="huck", post=0.35, marks={"heavy": "heavy"}),
    dict(id="got1", hold=2.1),
    dict(id="rw1", hold=1.7),
    dict(id="d1", text="An apple. ... I stole it.", pre=1.7, post=0.45, marks={"stole": "stole"}),
    dict(id="h3", text="There. ... That wasn't so hard.", voice="huck", post=0.45, marks={"there": "There", "hard": "hard"}),
    dict(id="d2", text="He got lighter. ... But he didn't get off.", post=0.60, marks={"lighter": "lighter", "off": "off"}),
    dict(id="d3", text="So I walked home. With him.", post=0.55, marks={"walked": "walked", "him": "him"}),
    dict(id="h4", text="Who broke the school window?", voice="huck", post=0.35, marks={"window": "window"}),
    dict(id="d4", text="Me.", post=0.55, marks={"me1": "Me"}),
    dict(id="h5", text="Who ate your sister's chocolate?", voice="huck", post=0.35, marks={"chocolate": "chocolate"}),
    dict(id="d5", text="Also me.", post=0.60, marks={"me2": "me"}),
    dict(id="d6", text="By the time we got to my house, he weighed almost nothing.", gain=1.25, post=0.50, marks={"house": "house", "almost": "almost"}),
    dict(id="m1", text="There you are! ... Is everything all right?", voice="mama", post=0.45, marks={"are": "are", "right": "right"}),
    dict(id="c2", hold=6.0),
    dict(id="w2", text="I'm fine.", gain=1.5, pre=0.1, post=0.45),
    dict(id="h6", text="Ohhh, boy.", voice="huck", post=0.30),
    dict(id="got2", hold=2.1),
    dict(id="rw2", hold=1.7),
    dict(id="e1", text="Mom? ... There's a man on my back.", pre=1.7, post=1.00, marks={"mom": "Mom", "theres": "There's"}),
    dict(id="m2", text="I know. ... He used to sit on mine.", voice="mama", post=0.70, marks={"know": "know", "mine": "mine"}),
    dict(id="e2", text="So I put the apple back. ... And he got off.", post=0.75, marks={"put": "put", "gotoff": "off"}),
    dict(id="f1", text="When I came home, there was apple cake. ... Still warm.", post=0.50, marks={"cake": "cake", "warm": "warm"}),
    dict(id="f2", text="Mom? ... Where did you get the apples?", post=0.55, marks={"where": "Where", "apples": "apples"}),
    dict(id="m3", text="The apples? ... I bought them.", voice="mama", post=1.25, marks={"bought": "bought"}),
    dict(id="h7", text="Evening, Anna.", voice="huck", post=0.15, marks={"anna": "Anna"}),
    dict(id="tip", hold=1.7),
]
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

PI, S, C = math.pi, math.sin, math.cos
END = 111.53
OX, HX = 90.0, 180.0                                            # the tree, my house
FL = 0.32                                                       # the kitchen floor
SIT = (0.16, 3.26)                                              # where Mom sits


def look(p, q, ln, *cut, roll=0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


SHOTS = (("0", "a2-0.15", "hook"), ("a2-0.15", "b1-0.15", "back"), ("b1-0.15", "b2-0.15", "red"), ("b2-0.15", "read-1.10", "tree"), ("read-1.10", "one-0.55", "sign"), ("one-0.55", "b3-0.15", "pick"),
         ("b3-0.15", "nobody+1.75", "nobody"), ("nobody+1.75", "jumped-0.22", "stash"), ("jumped-0.22", "h1-0.15", "jump"), ("h1-0.15", "w1-0.10", "ask1"), ("w1-0.10", "heavy-0.20", "grin"), ("heavy-0.20", "rw1", "sink"),
         ("rw1", "d1-0.15", "ask1"), ("d1-0.15", "h3-0.15", "show"), ("h3-0.15", "d2-0.15", "there"), ("d2-0.15", "d3-0.15", "shake"), ("d3-0.15", "h4-0.15", "walk"), ("h4-0.15", "h5-0.15", "wall1"), ("h5-0.15", "d5-0.15", "peek"),
         ("d5-0.15", "d6-0.15", "wall2"), ("d6-0.15", "m1-0.15", "house"), ("m1-0.15", "w2-0.10", "ask2"), ("w2-0.10", "h6-0.15", "fine"), ("h6-0.15", "got2-0.05", "ohboy"), ("got2-0.05", "rw2", "under"), ("rw2", "e1-0.15", "ask2"),
         ("e1-0.15", "m2-0.15", "truth"), ("m2-0.15", "e2-0.15", "know"), ("e2-0.15", "gotoff-0.20", "back2"), ("gotoff-0.20", "f1-0.15", "gone"), ("f1-0.15", "f2-0.15", "cake"), ("f2-0.15", "m3-0.15", "where"), ("m3-0.15", "h7-0.45", "bought"), ("h7-0.45", "end+9", "anna"))
ORCH = ("red", "tree", "sign", "pick", "nobody", "stash", "jump", "ask1", "grin", "sink", "show", "there", "back2", "gone")
LANE = ("hook", "back", "shake", "walk", "wall1", "peek", "wall2")
FRONT = ("house", "ask2", "fine", "ohboy", "under", "truth", "know")
TABLE = ("cake", "where", "bought", "anna")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def coming(T, t):
    """How far behind the doorstep Mom still is: the door has to swing past her first."""
    return 0.85 * (1 - ease(t, T("m1") - 0.10, T("m1") + 1.10))


def size(T, t):
    """How big he is: a lie makes him grow, the truth makes him shrink."""
    s = 1.0
    for k, a, b in (("stole", 1.0, 0.86), ("me1", 0.86, 0.64), ("me2", 0.64, 0.46)):
        s = s + (b - a) * ease(t, T(k) + 0.10, T(k) + 0.40)
    return s


def build(st):
    import bpy
    import boskop as M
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
    st.make = dict(orch=lambda: M.Orchard(m, random.Random(3), sc), lane=lambda: M.Lane(m, random.Random(3), sc), haus=lambda: M.Haus(m, random.Random(3), sc), glow=lambda: M.SO.Glow(st.got["lane"].lit),
                   puph=lambda: M.Puppet(m, "puph", False), pups=lambda: M.Puppet(m, "pups", True), glow2=lambda: M.SO.Glow([st.got["haus"].street]), huck=lambda: M.Huckup(m), bub=lambda: M.bub(m), mom=lambda: M.Mama(m), gr=lambda: M.Griff("gr", m, 1), gl=lambda: M.Griff("gl", m, -1), hr=lambda: M.Arm("hr", m, 1), hl=lambda: M.Arm("hl", m, -1),
                   ap=lambda: M.apple(m, None, 0.040, "my", True), steam=lambda: M.E.Puffs("steam", 9, True), dust=lambda: M.E.Puffs("bk_dust", 10, True))
    st.got = {}
    st.says = {k: BI.words(EP["slug"], v) for k, v in dict(huck=("h1", "h2", "h3", "h4", "h5", "h6", "h7"), mom=("m1", "m2", "m3")).items()}
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.bulb = M.BZ.lamp("bulb", "POINT", (1.0, 0.66, 0.34), 0.0, 0.07)
    li = bpy.data.lights.new("beam", "SPOT")                     # what throws our shadow
    st.beam = bpy.data.objects.new("beam", li)
    bpy.context.scene.collection.objects.link(st.beam)
    li.spot_size, li.spot_blend, li.shadow_soft_size, li.color = 1.25, 0.55, 0.016, (1.0, 0.80, 0.54)
    st.hero = V3((0, 0, 0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def thud(t, a, k=1.0):
    """Something heavy lands at a: down fast, up slowly."""
    u = t - a
    return 0.0 if u <= 0 else k * (min(1.0, u / 0.10) ** 0.6) * math.exp(-2.6 * max(0.0, u - 0.10))


def animate(st, f):
    import bpy
    import birch as BI
    import boskop as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, G = Matrix.Translation, Matrix.Rotation, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    M4 = f["cam"]
    CM, cam = M4.to_3x3(), M4.translation.copy()
    Dv = lambda x, y, z: CM @ V3((x, y, z))                     # noqa: E731
    L_ = lambda x, y, z: M4 @ V3((x, y, z))                     # noqa: E731
    m = st.m
    ice, warm, gold = (0.48, 0.68, 1.0), (1.0, 0.80, 0.55), (1.0, 0.66, 0.34)
    orch, lane, front, table = w in ORCH, w in LANE, w in FRONT, w in TABLE
    away = dict(orch=lambda q: q.set(False), lane=lambda q: q.set(False), haus=lambda q: q.set(False), glow=lambda q: q.set(cam), glow2=lambda q: q.set(cam), puph=lambda q: q.set(), pups=lambda q: q.set(), huck=lambda q: q.hide(), bub=lambda q: q.hide(), mom=lambda q: q.hide(), gr=lambda q: q.place(), gl=lambda q: q.place(),
                hr=lambda q: q.place(), hl=lambda q: q.place(), ap=lambda q: setattr(q, "matrix_world", M.FAR), steam=lambda q: q.hide(), dust=lambda q: q.hide())

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            for q in bpy.data.materials:
                q.cycles.emission_sampling = "NONE"
            away[k](st.got[k])
        return st.got[k]
    # ------------------------------------------------ light
    st.sky((0.080, 0.122, 0.160), (0.016, 0.031, 0.056), 1.0), BI.mist((0.058, 0.090, 0.112))
    en, exp, amb, d_ = 1.7, 0.72, 2.0, (0.42, 0.50, -0.66)
    if lane:
        en, exp, amb = 1.0, 1.05, 2.0
    if w in ("wall1", "wall2"):
        en, exp, amb = 0.0, 0.70, 1.3
    if w == "hook":
        en, exp, amb = 0.0, 0.80, 1.6
    if front:
        en, exp, amb = 0.8, 0.55, 2.0
    if table:
        en, exp, amb = 0.0, 0.48, 0.8
    if w in ("nobody", "ask1", "grin", "there"):
        d_ = (-0.55, 0.30, -0.70)
    st.amb.default_value = amb
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = en, (0.62, 0.78, 1.0), 0.02
    st.sun.matrix_world = V3(d_).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = exp
    for q in range(4):
        fill(st, q, (0, 0, -300), (0, 0, -301), 1.0, 0.0, (1, 1, 1))
    st.bulb.data.energy, st.beam.data.energy = 0.0, 0.0
    for k in st.got:
        away[k](st.got[k])
    st.moon.set(cam, None, 1, 0)
    st.stars.location = cam
    st.stars.hide_render = table
    if w in ("tree", "nobody"):
        st.moon.set(cam, V3((0.42, 1.0, 0.62)) if w == "tree" else V3((-0.10, 1.0, 0.42)), 0.030, 0.55)
    # ------------------------------------------------ places
    taken = t >= T("one") + 0.62 and not (T("rw1") > t and False)
    if orch:
        need("orch").set(True, hero=not taken)
    if lane:
        need("lane").set(True)
        st.got["lane"].gaps.hide_render = w not in ("wall1", "wall2")
        need("glow").set(cam, 1.0, 90 if w not in ("wall1", "wall2") else 30, t)
    if front or table:
        h_ = need("haus")
        open_ = ease(t, T("m1") - 0.75, T("m1") - 0.05) if w == "house" else 1.0
        h_.set(True, "cut" if table else "none", open_)
        st.bulb.data.energy, st.bulb.location = 46, V3((HX, 0, 0)) + h_.TAB + V3((0, 0.02, 0.90))
        if front:
            st.bulb.data.energy = 60
        if w == "know":
            need("glow2").set(cam, 1.0, 110, t)
    says = BI.talk(st.says["huck"], t)
    mum = BI.talk(st.says["mom"], t)
    blink = 1 - max(0.0, 1 - abs((t % 3.7) - 1.9) / 0.09)
    big = size(T, t)
    # ------------------------------------------------ the two of us from outside
    def duo(X, s, walk=None, stoop=0.0, me=None, him=None, reach=0.0, only=False, stem=1.0):
        b = need("bub")
        b.headless(False)
        P = X.translation
        a = math.atan2(X[1][0], X[0][0])
        b.stand(P.x, P.y, a, P.z, step=walk, lean=stoop, face=dict(dict(lids=0.95 * blink, smile=0.0), **(me or {})))
        Y = tr(P) @ rot(a, 4, "Z") @ rot(stoop, 4, "X")
        bob = 0.012 * abs(S((walk or 0) / 0.31 * PI / 2))
        bubs = [o for o in M.fam(b.g.root) + M.fam(b.h.root) + [b.hd] + [o for q in b.g.hands for o in M.fam(q.root)] + [o for q in b.g.arms for e in q for o in M.fam(e)] if o.type != "EMPTY"]
        M.ghostly(bubs, only)
        if only:
            need(only).set(tr(P + V3((0, 0, bob))), s, (0.10 * stoop if only == "pups" else 0) + 0.03 * S(1.9 * t))
            return b, None
        h = need("huck")
        MR = Y @ tr((0, 0.205 - 0.055 * (1 - s), 0.44 + 0.62 * (1 - s) + bob))
        for a_ in h.arm:
            a_.set((0.18, 0.24, 0.30, 0.36), 0.2)
        R_ = Y.to_3x3()
        z = 0.86 + 0.10 * (1 - s) - reach
        hs = [G(Y @ V3((q * (0.060 + 0.05 * (1 - s)), -0.165 - 0.030 * s, z)), R_ @ V3((-q * 0.10, -0.10, -1)), R_ @ V3((-q * 0.35, 0.9, 0.0))) for q in (-1, 1)]
        h.pose(MR, dict(dict(smile=0.7, lids=0.95, nod=0.06, jaw=0.9 * says), **(him or {})), tuple(hs), ((-0.35, 0.5, 0.75), (0.35, 0.5, 0.75)), 0.30, s, lean=0.10, feet=((-0.24, -0.32, 0.24, 0.2), (0.24, -0.32, 0.24, 0.2)), knees=(0.35, 0.35))
        M.ghostly(h.objs(), False)
        return b, h
    # ------------------------------------------------ his face beside mine
    def beside(at, s, him=None, yaw=0.45, lean=0.35):
        h = need("huck")
        M.ghostly(h.objs(), False)
        fw = -(CM @ V3((0, 0, 1)))
        rt = CM @ V3((1, 0, 0))                                 # he leans in from the right, half turned to me
        fw = -rt * 0.86 - fw * 0.50
        R_ = rot(math.atan2(fw.x, -fw.y), 4, "Z")
        kw = dict(lean=lean, feet=((-0.2, 0.3, 0.2, 0), (0.2, 0.3, 0.2, 0)))
        fc = dict(dict(yaw=yaw, nod=-0.12, tilt=0.0, lids=0.95 * blink, smile=0.45, jaw=0.95 * says, gaze=(6, 2)), **(him or {}))
        h.pose(R_, fc, (None, None), s=s, **kw)
        h.pose(tr(V3(at) - h.eye) @ R_, fc, (None, None), s=s, **kw)
        return h
    # ------------------------------------------------ his hands over my shoulders. k: 0 away behind me .. 1 there
    def paws(k=1.0, s=1.0, at=((-0.105, -0.235, -0.385), (0.105, -0.245, -0.375)), F=(0.10, -0.55, -0.83), n=(0.25, -0.62, 0.74), curl=(0.22, 0.28, 0.34, 0.40), side=(1, 1), pat=0.0, sway=True):
        for i, (nm, q) in enumerate((("gl", -1), ("gr", 1))):
            if not side[i]:
                continue
            h = need(nm)
            z = k if not isinstance(k, tuple) else k[i]
            if z <= 0.01:
                continue
            a = V3(at[i]) + (V3((0.004 * S(2.1 * t + 2 * i), 0.006 * S(1.7 * t + i), 0)) if sway else V3((0, 0, 0)))
            a = V3((q * 0.23, 0.13, -0.06)).lerp(a, z) + V3((0, 0.05 * S(PI * z), -0.04 * S(PI * z)))
            wv = 0.05 * S(2.6 * t + 1.3 * i)
            h.h.set(tuple(c + wv - (pat if i else 0) * 0.2 for c in curl), 0.18)
            X_ = G(L_(*a), Dv(-q * F[0], F[1], F[2]), Dv(-q * n[0], n[1], n[2]))
            h.place(X_ @ Matrix.Scale(s, 4), L_(q * 0.17, 0.02, 0.16), Dv(q * 0.8, 0.45, 0.2), 0.30, s)
    # ------------------------------------------------ me, looking down at myself. back: from the lens to the neck
    def body(z=0.0, walk=None, a=None, back=0.215, lean=0.0):
        b = need("bub")
        fw = CM @ V3((0, 1, 0)) if CM[2][2] > 0.75 else -(CM @ V3((0, 0, 1)))
        a = math.atan2(fw.x, -fw.y) if a is None else a
        b.stand(cam.x - S(a) * back, cam.y + C(a) * back, a, z, step=walk, lean=lean)
        b.headless(True)
        M.ghostly([o for o in M.fam(b.g.root) if o.type != "EMPTY"], False)
        return tr((cam.x - S(a) * back, cam.y + C(a) * back, z)) @ rot(a, 4, "Z")
    st.ghost = []
    # ================================================ the shots
    if w == "hook":
        y = cam.y
        X = tr((0.0, y - 0.16, 0)) @ rot(PI, 4, "Z")
        dip = ease(t, T("man"), T("man") + 0.5)
        duo(X, 1.0, f["step"] * 0.62, 0.16 + 0.06 * dip, only="puph")
        st.beam.location, st.beam.data.energy = (0.22, y - 2.80, 3.72), 2300
        st.beam.matrix_world = tr(st.beam.location) @ (V3((0.0, y + 1.6, 0.0)) - st.beam.location).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        paws(1.0, 1.0, at=((-0.100, -0.150 - 0.03 * dip, -0.42), (0.112, -0.170 - 0.03 * dip, -0.40)), F=(0.06, -0.80, -0.45))
        fill(st, 0, L_(0.0, 0.34, 0.06), L_(0, -0.14, -0.38), 0.45, 3.0, warm), fill(st, 1, L_(-0.5, 0.3, -0.1), L_(0, -0.14, -0.40), 0.2, 2.4, ice)
        st.hero = V3((0.0, y + 1.5, 0.0))
    if w == "back":                                             # what it looks like: a boy, and something on his back, against the lamp
        k = ease(t, T("heavier") - 0.05, T("heavier") + 0.35)
        s_ = 0.42 * u
        X = tr((0.0, 3.4 - s_, -0.0))
        duo(X, 1.0 + 0.10 * k, s_ * 0.8 + 0.3, 0.20 + 0.16 * k, me=dict(smile=-0.1, lids=0.8 * blink, nod=0.10), him=dict(yaw=0.15 * S(0.9 * t), gaze=(0, -6)), reach=0.03 * k)
        fill(st, 0, (-0.9, 6.2, 2.6), (0, 3.0, 1.3), 0.4, 190, gold), fill(st, 1, (1.2, 5.6, 1.8), (0, 3.0, 1.2), 0.5, 70, ice)
        fill(st, 2, (cam.x + 0.8, cam.y - 0.1, 1.0), (0, 3.0, 1.1), 0.6, 9, warm)
        st.hero = V3((0, 3.2 - s_, 1.4))
    if w in ("red", "tree", "sign", "pick", "nobody"):
        A_ = V3((OX, 0, 0)) + need("orch").AP
        if w == "red":
            fill(st, 0, A_ + V3((-0.5, -0.7, 0.3)), A_, 0.3, 7, warm), fill(st, 1, A_ + V3((0.7, 0.3, 0.3)), A_, 0.3, 9, ice)
            st.hero = A_
        if w == "tree":
            fill(st, 0, (OX - 2.2, 0.2, 2.6), (OX, 3.0, 1.6), 1.2, 95, ice), fill(st, 1, (OX + 1.6, 0.6, 1.6), (OX, 2.8, 1.4), 0.8, 26, warm)
            st.hero = V3((OX, 2.8, 1.4))
        if w == "sign":
            fill(st, 0, (OX - 1.0, 0.9, 1.9), (OX, 2.6, 1.05), 0.7, 24, ice), fill(st, 1, (OX + 0.8, 1.0, 1.4), (OX, 2.6, 1.0), 0.6, 13, warm)
            st.hero = V3((OX, 2.58, 1.02))
        if w == "pick":
            a = T("one") + 0.35                                 # my hand has it
            k, z = ease(t, t0 + 0.05, a), ease(t, a + 0.22, a + 0.75)
            got = A_ + V3((0, 0, -0.030 * ease(t, a, a + 0.20)))
            g1 = L_(0.02, -0.16, -0.36)
            p_ = got.lerp(g1, z)
            F_, n_ = (Dv(-0.30, 0.55, -0.78).lerp(Dv(-0.55, 0.62, -0.50), z)).normalized(), Dv(-0.45, 0.62, 0.62).lerp(Dv(-0.10, 0.72, 0.68), z).normalized()
            h = need("hr")
            c_ = 0.10 + 0.42 * ease(t, a - 0.22, a)
            h.set((c_, c_ + 0.03, c_ + 0.06, c_ + 0.10), 0.10 + 0.5 * ease(t, a - 0.22, a))
            X_ = G(V3((0, 0, 0)), F_, n_)
            wr = p_ - X_.to_3x3() @ V3((0.0, -0.045, 0.092))
            st0 = L_(0.22, -0.40, -0.25)
            h.place(G(st0.lerp(wr, k), F_, n_), L_(0.26, -0.52, 0.10), Dv(0.7, -0.6, 0.1), 0.33)
            need("ap").matrix_world = tr(p_) if t >= a else M.FAR
            need("orch").set(True, hero=t < a)
            fill(st, 0, A_ + V3((-0.6, -0.8, 0.35)), A_, 0.3, 8, warm), fill(st, 1, A_ + V3((0.7, 0.2, 0.4)), A_, 0.3, 9, ice)
            st.hero = p_
        if w == "nobody":
            fill(st, 0, L_(-1.0, 1.2, -1.0), L_(0, -0.5, -5.0), 1.2, 60, ice)
            st.hero = L_(0, 0, -7.0)
    if w in ("stash", "jump", "show"):                          # down at myself
        X = body(0.0, None, None, 0.225)
        R_ = X.to_3x3()
        pk = X @ V3((0.0, -0.150, 0.735))
        fill(st, 0, cam + V3((-0.5, 0.1, 0.35)), pk, 0.4, 5.0, warm), fill(st, 1, cam + V3((0.6, 0.3, 0.1)), pk, 0.4, 6.5, ice)
        st.hero = pk
        ap = need("ap")
        F_, n_ = R_ @ V3((0.38, -0.36, -0.84)), R_ @ V3((0.34, 0.90, -0.20))
        X_ = G(V3((0, 0, 0)), F_, n_)
        hold = X_.to_3x3() @ V3((0.0, -0.045, 0.092))
        far = X @ V3((-0.30, -0.10, 0.98))
        if w == "stash":
            h = need("hr")
            a = t1 - 0.62
            k, z = ease(t, t0 - 0.05, a), ease(t, a + 0.10, t1 - 0.02)
            h.set((0.50, 0.53, 0.56, 0.60), 0.55 - 0.3 * z)
            p_ = (X @ V3((-0.06, -0.24, 0.93))).lerp(pk, k)
            ap.matrix_world = tr(p_)
            h.place(G((p_ - hold).lerp(far, z), F_, n_), X @ V3((-0.30, 0.10, 1.02)), R_ @ V3((-0.9, 0.2, 0.2)), 0.30)
        elif w == "jump":
            ap.matrix_world = tr(pk)
            a = T("jumped")
            paws((ease(t, a - 0.02, a + 0.16), ease(t, a + 0.03, a + 0.21)), 1.0, at=((-0.095, -0.060, -0.395), (0.105, -0.075, -0.385)), F=(0.30, 0.90, -0.30), n=(-0.10, -0.32, -0.94), curl=tuple(0.16 + 0.20 * ease(t, a + 0.5, a + 1.1) - 0.13 * max(0.0, S(PI * (t - a - 0.95 - 0.09 * i) / 0.22)) * (a + 0.95 + 0.09 * i < t < a + 1.17 + 0.09 * i) for i in range(4)))
        else:
            h = need("hr")
            a = T("d1") + 0.30
            k, z = ease(t, t0 + 0.02, a), ease(t, a + 0.12, a + 0.62)
            up = X @ V3((-0.035, -0.235, 0.925))
            p_ = pk.lerp(up, z)
            F2, n2 = R_ @ V3((0.55, -0.62, 0.20)), R_ @ V3((0.10, 0.22, 0.97))
            Fz, nz = F_.lerp(F2, z).normalized(), n_.lerp(n2, z).normalized()
            Xz = G(V3((0, 0, 0)), Fz, nz)
            off = Xz.to_3x3() @ V3((0.0, -0.045, 0.092))
            h.set(tuple((0.50 + 0.03 * j) * (1 - 0.15 * z) for j in range(4)), 0.55 - 0.15 * z)
            ap.matrix_world = tr(p_) @ rot(0.4 * z, 4, "X")
            h.place(G(far.lerp(p_ - off, k), Fz, nz), X @ V3((-0.30, 0.10, 1.00)), R_ @ V3((-0.9, 0.2, 0.1)), 0.30)
            paws(1.0, big, at=((-0.120, -0.010, -0.36), (0.150, -0.020, -0.37)), F=(0.22, 0.92, -0.30), n=(-0.10, -0.32, -0.94))
            st.hero = p_
    if w in ("ask1", "grin", "there", "peek", "ohboy"):
        if w == "ask1":
            k = ease(t, T("h1") - 0.12, T("h1") + 0.45)
            at = V3((0.30, 0.05, -0.36)).lerp(V3((0.052, 0.010, -0.345)), k)
            h = beside(L_(*at), 1.0, dict(tilt=-0.12, smile=0.35 + 0.35 * ease(t, T("h1_e"), T("h1_e") + 0.5), gaze=(6, 2 - 14 * ease(t, T("pocket") - 0.9, T("pocket")) * (1 - ease(t, T("h1_e"), T("h1_e") + 0.4)))))
            paws((1.0, 0.0), 1.0, at=((-0.125, -0.250, -0.36), (0, 0, 0)))
        elif w == "grin":
            z = ease(t, T("h2") - 0.1, T("h2") + 0.5)
            h = beside(L_(0.040 - 0.012 * z, 0.0, -0.305 + 0.020 * z), 1.0 + 0.08 * z, dict(tilt=-0.12 - 0.10 * z, smile=0.4 + 0.5 * z, lids=(0.95 + 0.15 * z) * blink, gaze=(6, 2)))
            paws((1.0, 0.0), 1.08, at=((-0.115, -0.215, -0.34), (0, 0, 0)))
        elif w == "there":
            pat = max(0.0, S(PI * min(1, max(0, (t - T("hard") + 0.15) / 0.30)))) + max(0.0, S(PI * min(1, max(0, (t - T("hard") - 0.25) / 0.30))))
            h = beside(L_(0.066, 0.004, -0.36), 0.86, dict(tilt=-0.10, smile=0.75, lids=0.80 * blink, gaze=(6, 2)))
            paws((1.0, 0.0), 0.86, at=((-0.105, -0.180 - 0.020 * pat, -0.33), (0, 0, 0)), pat=pat)
        elif w == "peek":
            k = ease(t, t0 - 0.05, t0 + 0.45)
            h = beside(L_(0.24 - 0.185 * k, 0.012, -0.30), 0.64, dict(tilt=-0.14, smile=0.6, gaze=(6, 2)))
            paws((1.0, 0.0), 0.64, at=((-0.085, -0.150, -0.29), (0, 0, 0)))
        else:
            k = ease(t, t0 - 0.02, t0 + 0.35)
            g_ = ease(t, T("h6"), t1 + 0.3)
            h = beside(L_(0.30 - 0.245 * k, 0.0, -0.34 + 0.02 * g_), 0.80 + 0.40 * g_, dict(tilt=-0.12, smile=0.95, lids=1.05 * blink, gaze=(6, 2)))
            paws((1.0, 0.0), 0.8 + 0.4 * g_, at=((-0.120, -0.235, -0.36), (0, 0, 0)))
        e_ = h.eye
        fill(st, 0, L_(-0.42, 0.22, 0.02), e_, 0.25, 2.6, warm), fill(st, 1, L_(0.55, 0.30, -0.75), e_, 0.25, 4.2, ice), fill(st, 2, L_(0.10, -0.42, -0.10), L_(0, -0.2, -0.36), 0.2, 0.7, warm)
        st.hero = e_
        if w == "ask1":
            st.hero = L_(0, 0, -6).lerp(e_, ease(t, T("h1") - 0.05, T("h1") + 0.35))
    if w == "sink":
        a = T("heavy") - 0.05
        g_ = ease(t, a, T("got1") + 1.2)
        s_ = 1.08 + 0.75 * g_
        paws(1.0, s_, at=((-0.130, -0.05 + 0.03 * g_, -0.42 + 0.06 * g_), (0.140, -0.07 + 0.03 * g_, -0.41 + 0.06 * g_)), F=(0.22, 0.80, -0.55), n=(-0.10, -0.52, -0.84))
        for q, n_ in ((1, "hr"), (-1, "hl")):                   # I catch myself with both hands
            k = ease(t, a + 0.15, a + 0.55)
            h = need(n_)
            gd = V3((cam.x + q * 0.17, 0, 0)) + V3((0, cam.y + 0.42, 0.034 - 0.022 * ease(t, T("got1"), T("got1") + 1.4)))
            h.set((0.06, 0.04, 0.05, 0.09), 0.05)
            h.place(G(L_(q * 0.34, -0.45, -0.20).lerp(gd, k), V3((-q * 0.12, 0.98, -0.02)), V3((0, -0.05, -1))), L_(q * 0.24, -0.40, 0.12), Dv(q * 0.9, -0.2, 0.2), 0.30)
        fill(st, 0, cam + V3((-0.6, 0.0, 0.5)), cam + V3((0, 0.6, -0.8)), 0.4, 6, warm), fill(st, 1, cam + V3((0.7, 0.4, 0.4)), cam + V3((0, 0.6, -0.8)), 0.4, 8, ice)
        st.hero = L_(0, -0.1, -0.55)
    if w == "shake":                                            # I hop. He stays where he is
        X = body(0.0, None, None, 0.225)
        up = max(0.0, S(PI * min(1, max(0, (t - T("lighter")) / 0.42)))) + max(0.0, S(PI * min(1, max(0, (t - T("lighter") - 0.50) / 0.42))))
        b = st.got["bub"]
        X = body(0.13 * up, None, None, 0.225)
        tw = ease(t, T("off") - 0.35, T("off"))
        paws(1.0, 0.86, at=((-0.095, -0.050 - 0.03 * up, -0.385), (0.105, -0.065 - 0.03 * up, -0.375)), F=(0.30, 0.90, -0.30), n=(-0.10, -0.32, -0.94), curl=(0.20 + 0.35 * tw,) * 4)
        fill(st, 0, cam + V3((-0.6, 0.1, 0.5)), X @ V3((0, -0.2, 0.6)), 0.4, 7, warm), fill(st, 1, cam + V3((0.7, 0.4, 0.2)), X @ V3((0, -0.2, 0.6)), 0.4, 8, ice)
        need("ap").matrix_world = M.FAR
        st.hero = L_(0, -0.05, -0.40)
    if w == "walk":                                             # the two of us on the way home
        s_ = 0.75 * u
        X = tr((0.10, 6.4 - s_, 0.0))
        duo(X, 0.86, s_ + 0.1, 0.13, me=dict(smile=-0.1, lids=0.75 * blink, gaze=(0, 8)), him=dict(smile=0.9, yaw=0.45 * S(1.1 * u), gaze=(0, 0), tilt=0.10 * S(2.2 * u)))
        e_ = X @ V3((0, 0, 1.3))
        fill(st, 0, e_ + V3((-1.0, -1.5, 0.7)), e_, 0.6, 22, warm), fill(st, 1, e_ + V3((1.4, -0.7, 0.4)), e_, 0.6, 17, ice), fill(st, 2, e_ + V3((0.3, 2.2, 1.4)), e_, 0.4, 60, gold)
        st.hero = e_ + V3((0, -0.15, 0))
    if w in ("wall1", "wall2"):                                 # a lamp, a wall, and the truth
        y = cam.y
        X = tr((-1.72, y, 0)) @ rot(PI, 4, "Z")
        a = T("me1") if w == "wall1" else T("me2")
        hop = 0.05 * max(0.0, S(PI * min(1, max(0, (t - a - 0.10) / 0.35))))
        X = X @ tr((0, 0, hop))
        duo(X, big, f["step"] * 0.40 + 0.2, 0.16 * big + 0.02, only="pups")
        st.beam.location, st.beam.data.energy = (1.55, y + 0.1, 1.15), 620
        st.beam.matrix_world = tr(st.beam.location) @ (V3((-2.95, y, 1.42)) - st.beam.location).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.hero = V3((-2.95, y, 1.4))
    if w == "house":
        paws(1.0, 0.46, at=((-0.115, -0.170, -0.30), (0.120, -0.175, -0.30)), F=(0.10, -0.30, -0.95))
        st.hero = V3((HX, 0, 1.5))
        fill(st, 0, L_(0.3, 0.2, 0.2), L_(0, -0.15, -0.3), 0.2, 0.8, warm), fill(st, 1, (HX - 2.0, -3.0, 2.8), (HX, 0, 1.4), 1.0, 60, ice)
        if t > T("m1") - 0.9:
            mo = need("mom")
            mo.pose(tr((HX - 0.04, 0.72 + coming(T, t), FL)), dict(smile=0.2, lids=0.9 * blink))
            e_ = mo.eye.copy()
            fill(st, 2, e_ + V3((0.65, -1.05, -0.10)), e_, 0.6, 14 * ease(t, T("m1") - 0.62, T("m1") - 0.20), warm)
    # ------------------------------------------------ Mom at the door
    if w in ("ask2", "fine", "ohboy", "under", "truth", "know"):
        mo = need("mom")
        fc = dict(smile=0.12, lids=0.92 * blink, jaw=0.75 * mum, nod=0.12)
        kw = dict()
        if w == "ask2":
            k = ease(t, T("are") - 0.1, T("are") + 0.4)
            fc.update(smile=0.50 - 0.22 * k, tilt=0.10 * k, nod=0.14)
        if w in ("fine", "ohboy", "under"):
            fc.update(smile=0.0, tilt=0.10, nod=0.12 + 0.05 * ease(t, t0, t1))
        if w == "truth":
            k = ease(t, T("theres") + 0.55, T("theres") + 0.95)
            fc.update(smile=0.05 + 0.30 * ease(t, T("d1") if False else T("theres") + 1.0, T("theres") + 1.6), gaze=(-7 * k, 9 * k), nod=0.12 - 0.12 * k, yaw=-0.10 * k)
        if w == "know":
            fc.update(smile=0.3, yaw=0.0)
        fc["nod"] += 0.17
        fc.setdefault("gaze", (0, -7))
        go = coming(T, t)
        if go > 0:                                              # she comes to the door
            n_ = ease(t, T("m1") - 0.10, T("m1") + 0.10) * (1 - ease(t, T("m1") + 0.72, T("m1") + 1.08))
            sd = M.BT.stride(0.85 - go, 1.0, long=0.55)         # small steps, under the apron
            kw = dict(drop=0.0, lean=0.3 * sd["lean"] * n_, twist=sd["twist"] * n_, feet=[(x, 0.55 * y * n_, 0.12 * z * n_, 0.2 * r * n_) for x, y, z, r in sd["feet"]])
        mo.pose(tr((HX - 0.04, 0.72 + go, FL)), fc, hands=(None, None), **kw)
        e_ = mo.eye.copy()
        if w == "know":
            mo.hide()
        if w == "know":
            X = tr((HX + 0.06, -0.62, FL - 0.0)) @ rot(PI, 4, "Z") @ tr((0, 0, -0.16))
            k = ease(t, T("mine") - 0.15, T("mine") + 0.25)
            duo(X, 0.80, None, 0.03, me=dict(smile=0.0, lids=1.0 * blink, nod=-0.22, gaze=(0, 6), yaw=0.0), him=dict(smile=0.25 + 0.55 * k, lids=0.95 * blink, nod=0.10 - 0.18 * k, tilt=0.22 * k, gaze=(0, 4)))
            q = X @ V3((0, -0.1, 1.25))
            fill(st, 0, q + V3((-0.7, 1.4, 0.5)), q, 0.5, 34, warm), fill(st, 1, q + V3((1.3, -0.9, 0.7)), q, 0.4, 60, gold), fill(st, 2, q + V3((1.2, 1.0, 0.2)), q, 0.5, 14, ice)
            st.hero = q
        else:
            fill(st, 0, e_ + V3((0.65, -1.05, -0.10)), e_, 0.6, 14, warm), fill(st, 1, e_ + V3((-0.9, -0.9, 0.0)), e_, 0.5, 10, ice)
            if w in ("ask2", "fine", "truth"):
                s_ = 0.46 + 0.10 * ease(t, T("w2") + 0.1, T("w2") + 1.2) * (w == "fine")
                paws(1.0, s_, at=((-0.120, -0.205, -0.31), (0.124, -0.210, -0.31)), F=(0.10, -0.35, -0.93))
                fill(st, 2, L_(0.0, 0.35, -0.05), L_(0, -0.2, -0.3), 0.2, 0.5, warm)
                st.hero = e_
            if w == "under":
                s_ = 1.2 + 0.7 * ease(t, t0, t1)
                paws(1.0, s_, at=((-0.150, -0.20, -0.44), (0.158, -0.22, -0.43)), F=(0.14, -0.50, -0.85))
                st.hero = V3((HX, 0.55, FL + 0.5))
                a = T("got2") + 0.02
                df = need("dust")
                for i in range(10):                              # the step gives way
                    g_ = t - a - 0.02 * i
                    if g_ > 0:
                        q = V3((HX - 0.6 + 0.13 * i, -0.62 - 0.10 * (i % 3), FL + 0.02 + 0.35 * (1 - math.exp(-2.5 * g_)) * (0.5 + 0.5 * ((i * 7) % 5) / 4)))
                        df.set(i, q, cam, 0.10 + 0.32 * (1 - math.exp(-3 * g_)), 0.5 * math.exp(-1.6 * g_), (0.20, 0.19, 0.17), g_)
                    else:
                        df.set(i, (0, 0, -300), cam, 0.1, 0.0, (0, 0, 0))
    if w in ("back2", "gone"):                                  # where it belongs
        at = V3((OX + 0.36, 2.52, 0.115))
        at.z = float(need("orch").gz(M.np.array([at.x - OX]), M.np.array([at.y]))[0]) + 0.036
        if w == "back2":
            a = T("put") + 0.45
            k, z = ease(t, t0 - 0.2, a), ease(t, a + 0.22, a + 0.95)
            p_ = L_(0.06, -0.24, -0.44).lerp(at, k)
            F_, n_ = V3((-0.28, 0.72, -0.62)).normalized(), V3((-0.30, 0.52, -0.80)).normalized()
            X_ = G(V3((0, 0, 0)), F_, n_)
            c_ = 0.52 - 0.36 * ease(t, a, a + 0.22)
            h = need("hr")
            h.set((c_, c_ + 0.03, c_ + 0.06, c_ + 0.10), 0.12 + c_ * 0.85)
            wr = p_ - X_.to_3x3() @ V3((0.0, -0.045, 0.092))
            h.place(G(wr.lerp(L_(0.30, -0.45, -0.20), z), F_, n_), L_(0.26, -0.42, 0.06), Dv(0.8, -0.3, 0.2), 0.32)
            paws(1.0, 0.46, at=((-0.115, -0.120, -0.30), (0.125, -0.050, -0.30)), F=(0.10, 0.10, -0.98))
        else:
            a = T("gotoff")
            paws((1 - ease(t, a + 0.02, a + 0.55), 1 - ease(t, a + 0.16, a + 0.70)), 0.46, at=((-0.095, -0.115, -0.28), (0.095, -0.120, -0.28)), F=(0.10, -0.10, -0.98))
        need("ap").matrix_world = tr(at) if w == "gone" or t >= T("put") + 0.45 else tr(p_)
        fill(st, 0, (OX - 0.6, 1.3, 1.5), at, 0.5, 11, ice), fill(st, 1, (OX + 1.1, 1.4, 0.9), at, 0.4, 7, warm), fill(st, 2, L_(0.1, 0.35, -0.05), L_(0, -0.1, -0.3), 0.2, 0.4, warm)
        st.hero = at if w == "back2" else V3((OX + 0.1, 2.6, 0.8))
    if table:
        h_ = need("haus")
        X = V3((HX, 0, 0))
        C_ = X + h_.plate
        mo = need("mom")
        fc = dict(smile=0.50, lids=0.90 * blink, jaw=0.75 * mum, nod=0.10)
        if w == "where":
            k = ease(t, T("where") - 0.1, T("where") + 0.5)
            fc.update(smile=0.50 - 0.40 * ease(t, T("apples") + 0.2, T("apples") + 0.7), nod=0.12)
        sag = 0.0
        if w in ("bought", "anna"):
            k = ease(t, T("bought") - 0.65, T("bought") - 0.25) * (1 - ease(t, T("bought") + 0.75, T("bought") + 1.2))
            fc.update(smile=0.12 + 0.36 * ease(t, T("bought"), T("bought") + 0.4) * (1 - ease(t, T("h7") - 0.4, T("h7"))), gaze=(-13 * k, -9 * k), yaw=-0.22 * k, nod=0.10 + 0.05 * k)
            c = ease(t, T("h7") - 0.42, T("h7") + 0.02) * (w == "anna")
            fc.update(lids=(0.90 + 0.22 * c) * (blink if c < 0.5 else 1.0))
            sag = 0.045 * ease(t, T("tip") + 0.10, T("tip") + 0.28) + 0.03 * ease(t, T("tip") + 0.8, T("tip") + 1.0)
        mo.pose(tr((HX + SIT[0], SIT[1], FL - 0.26 - sag)), fc, drop=0.262, feet=((-0.1, -0.38, sag, 0), (0.1, -0.38, sag, 0)))
        e_ = mo.eye
        fill(st, 0, e_ + V3((-0.8, -1.3, 0.15)), e_, 0.5, 4.6, warm), fill(st, 1, e_ + V3((1.1, -0.5, 0.2)), e_, 0.4, 3.4, ice)
        st.hero = e_
        if w == "cake":
            st.hero = X + h_.TAB + V3((-0.02, 0.0, 0.03))
            q = ease(t, T("warm") - 0.5, T("warm") + 0.2)
            st.hero = st.hero.lerp(C_ + V3((0, 0.04, 0.02)), q)
            pf = need("steam")
            for i in range(9):
                v = (0.16 * t + i / 9) % 1.0
                b_ = C_ + V3((0.0, 0.05, 0.05)) if i % 2 else X + h_.TAB + V3((-0.02, 0.08, 0.06))
                pf.set(i, b_ + V3((0.018 * S(5 * v + i), 0.012 * C(4 * v + i), 0.20 * v)), cam, 0.020 + 0.050 * v, 0.10 * S(PI * v) ** 1.4, (0.75, 0.70, 0.62), v * 2 + i)
        if w == "anna":
            c = ease(t, T("h7") - 0.36, T("h7") + 0.16)
            hk = need("huck")
            if True:
                M.ghostly(hk.objs(), False)
                want = e_ + V3((0.165, 0.135, 0.030 - 0.46 * (1 - c)))
                fcs = dict(yaw=0.42, tilt=-0.10, nod=-0.05, smile=0.45 + 0.45 * ease(t, T("h7_e"), T("h7_e") + 0.5), lids=0.95 * blink, jaw=0.95 * says, gaze=(6 - 6 * ease(t, T("tip") + 0.2, T("tip") + 0.5), 0))
                sh = mo.g.T.to_3x3()
                r0, r1 = ease(t, T("h7") - 0.50, T("h7") - 0.08), ease(t, T("h7") - 0.34, T("h7") + 0.08)
                hs = []
                for q, k in ((-1, r0), (1, r1)):
                    p0, p1 = e_ + V3((q * 0.17, 0.26, -0.30)), e_ + V3((q * 0.128, -0.128, -0.232))
                    p_ = p0.lerp(p1, k) + V3((0, 0, 0.13 * S(PI * min(1, k)) ** 0.8))
                    hs.append(G(p_, V3((-q * 0.20, -0.16, -0.96)), V3((-q * 0.20, 0.96, -0.12))))
                for a_ in hk.arm:
                    a_.set((0.20, 0.26, 0.32, 0.38), 0.2)
                kw = dict(lean=0.12)
                hint = ((-0.35, 0.45, 0.8), (0.35, 0.45, 0.8))
                hk.pose(tr((0, 0, 0)), fcs, tuple(hs), hint, 0.30, 1.0, **kw)
                hk.pose(tr(want - hk.eye), fcs, tuple(hs), hint, 0.30, 1.0, **kw)
                fill(st, 2, want + V3((0.35, -0.55, 0.20)), want, 0.25, 3.0 * c, warm)
    # ------------------------------------------------ the lens
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * {"hook": 3.0, "back": 2.0, "red": 1.6, "tree": 2.4, "sign": 1.8, "pick": 2.0, "nobody": 3.0, "stash": 2.2, "jump": 2.4, "show": 2.2, "ask1": 2.0, "grin": 2.2, "there": 2.2, "peek": 2.2, "ohboy": 2.2, "sink": 3.0, "shake": 3.0, "walk": 2.0,
                                "wall1": 3.0, "wall2": 3.0, "house": 3.0, "ask2": 2.4, "fine": 2.4, "truth": 2.4, "under": 3.0, "know": 2.2, "back2": 2.2, "gone": 2.6, "cake": 1.8, "where": 2.0, "bought": 2.2, "anna": 2.4}.get(w, 2.0)
    bpy.context.view_layer.update()
    st.cam_o.data.dof.focus_distance = focus(st, f)


def focus(st, f):
    from mathutils import Vector as V3
    return max(0.10, -(f["cam"].inverted() @ V3(st.hero)).z)


CHOICES = [dict(id="c1", title="WHAT DO YOU SAY?", a="NOTHING", b="AN APPLE", wrong="a", rewind="rw1", again="d1-0.15"), dict(id="c2", title="WHAT DO YOU TELL HER?", a="I'M FINE", b="THE TRUTH", wrong="a", rewind="rw2", again="e1-0.15")]
BLACK = [("got1+1.60", "rw1"), ("got2+1.60", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+1.75", "rw2")]
PAIRS = [("huck", "bub"), ("huck", "mom"), ("mom", "haus"), ("huck", "haus"), ("bub", "haus"), ("hand", "bub"), ("hand", "orch"), ("paw", "bub"), ("bub", "lane"), ("huck", "lane")]


def movers(st):
    import boskop as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    g = st.got
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    b = g["bub"]
    bub = [o for o in M.fam(b.g.root) + M.fam(b.h.root) + [b.hd] + [o for q in b.g.hands for o in M.fam(q.root)] + [o for q in b.g.arms for e in q for o in M.fam(e)] if o.type in ("MESH", "CURVE")]
    return dict(huck=g["huck"].objs(), bub=bub, mom=g["mom"].objs(), haus=mesh(g["haus"].root), orch=mesh(g["orch"].root), lane=mesh(g["lane"].root), hand=g["hr"].objs() + g["hl"].objs(), paw=g["gr"].objs() + g["gl"].objs()), \
        ("hk_", "mom_", "l_", "h_", "gr", "gl", "hr", "hl", "bub", "ob_gr", "ob_tf", "ln_gr", "hs_gr", "hs_fl", "ob_lf", "ob_tw")


def _camera():
    O, X = OX, HX
    Q1 = ((O + 1.95, 5.30, 1.24), (O - 3.8, 20.0, 1.70), 25)
    Q2 = ((X + 0.05, -0.62, 1.40), (X - 0.03, 0.72, 1.66), 26)
    out = []
    keys = dict(
        hook=[(0, (0.0, 0.0, 1.25), (0.0, 1.36, 0.0), 24), (0.30, (0.0, 0.34, 1.24), (0.0, 1.70, 0.0), 24), (0.36, (0.0, 0.41, 1.17), (0.0, 1.74, 0.0), 24), (0.65, (0.0, 0.74, 1.22), (0.0, 2.10, 0.0), 24), (0.71, (0.0, 0.80, 1.13), (0.0, 2.12, 0.0), 24), (1, (0.0, 1.08, 1.17), (0.0, 2.42, 0.0), 24)],
        back=[(0, (0.55, 0.55, 0.42), (0.02, 3.2, 1.08), 27), (1, (0.50, 0.35, 0.40), (0.0, 2.6, 1.00), 27)],
        red=[(0, (O + 0.14, 0.86, 1.52), (O + 0.34, 1.62, 1.625), 42), (1, (O + 0.18, 1.02, 1.55), (O + 0.34, 1.62, 1.625), 46)],
        tree=[(0, (O - 0.75, -3.9, 1.22), (O + 0.05, 3.2, 1.95), 25), (1, (O - 0.55, -2.9, 1.24), (O + 0.02, 3.2, 1.80), 26)],
        sign=[(0, (O - 0.08, 1.05, 1.22), (O - 0.01, 2.6, 1.04), 28), (1, (O - 0.04, 1.50, 1.18), (O + 0.0, 2.6, 1.03), 32)],
        pick=[(0, (O + 0.12, 0.88, 1.38), (O + 0.30, 1.62, 1.62), 27), (0.55, (O + 0.13, 0.90, 1.38), (O + 0.31, 1.62, 1.60), 27), (1, (O + 0.12, 0.86, 1.36), (O + 0.16, 1.62, 1.22), 27)],
        nobody=[(0, (O + 1.0, 3.6, 1.24), (O - 6.5, 9.0, 1.7), 24), (0.35, (O + 1.05, 3.6, 1.24), (O - 6.0, 11.0, 1.8), 24), (1, (O + 1.2, 3.6, 1.24), (O + 4.2, 10.0, 1.45), 24)],
        stash=[(0, (O + 1.9, 4.60, 1.25), (O + 1.9, 4.71, 0.62), 25), (1, (O + 1.9, 4.62, 1.25), (O + 1.9, 4.73, 0.62), 25)],
        jump=[("jumped-0.22", (O + 1.9, 4.62, 1.25), (O + 1.9, 4.73, 0.62), 25), ("jumped", (O + 1.9, 4.62, 1.25), (O + 1.9, 4.73, 0.62), 25), ("jumped+0.12", (O + 1.9, 4.66, 1.10), (O + 1.9, 4.83, 0.62), 25), ("jumped+0.55", (O + 1.9, 4.64, 1.17), (O + 1.9, 4.76, 0.62), 25), ("h1-0.16", (O + 1.9, 4.64, 1.18), (O + 1.9, 4.77, 0.62), 26)],
        ask1=[("h1-0.15", *Q1), ("c1", (O + 1.94, 5.34, 1.235), (O - 3.8, 20.0, 1.65), 26), ("w1-0.11", (O + 1.93, 5.37, 1.235), (O - 3.8, 20.0, 1.62), 26)],
        grin=[(0, (O + 1.93, 5.37, 1.235), (O - 3.8, 20.0, 1.62), 28), (1, (O + 1.92, 5.40, 1.20), (O - 3.8, 20.0, 1.55), 30)],
        sink=[(0, (O + 1.92, 5.40, 1.18), (O + 1.90, 6.05, 0.35), 24), (0.10, (O + 1.92, 5.52, 0.92), (O + 1.90, 6.00, 0.10), 24), (0.16, (O + 1.92, 5.60, 0.62), (O + 1.90, 5.98, 0.0), 23), (0.45, (O + 1.92, 5.62, 0.56), (O + 1.90, 6.02, 0.0), 23), (1, (O + 1.92, 5.66, 0.45), (O + 1.90, 6.02, -0.05), 22)],
        show=[(0, (O + 1.9, 4.62, 1.20), (O + 1.9, 4.75, 0.62), 25), (1, (O + 1.9, 4.62, 1.245), (O + 1.9, 4.75, 0.62), 27)],
        there=[(0, (O + 1.93, 5.37, 1.235), (O - 3.8, 20.0, 1.62), 27), (1, (O + 1.94, 5.34, 1.275), (O - 3.8, 20.0, 1.66), 28)],
        shake=[(0, (0.4, 2.0, 1.22), (0.4, 2.12, 0.60), 25), ("lighter", (0.4, 2.0, 1.21), (0.4, 2.12, 0.60), 25), ("lighter+0.21", (0.4, 2.03, 1.38), (0.4, 2.15, 0.72), 25), ("lighter+0.45", (0.4, 2.05, 1.19), (0.4, 2.17, 0.58), 25), ("lighter+0.71", (0.4, 2.08, 1.38), (0.4, 2.20, 0.72), 25), ("lighter+0.96", (0.4, 2.10, 1.20), (0.4, 2.22, 0.58), 25),
               ("off-0.30", (0.4, 2.10, 1.22), (0.4, 2.22, 0.60), 25), ("off-0.10", (0.43, 2.10, 1.22), (0.40, 2.22, 0.60), 25), ("off+0.06", (0.37, 2.10, 1.22), (0.40, 2.22, 0.60), 25), ("d3-0.16", (0.4, 2.10, 1.22), (0.4, 2.22, 0.60), 25)],
        walk=[(0, (0.62, 3.70, 1.16), (0.08, 6.2, 1.16), 30), (1, (0.55, 1.75, 1.16), (0.04, 4.0, 1.18), 30)],
        wall1=[(0, (0.75, 2.6, 1.30), (-2.95, 2.6, 1.36), 31), (1, (0.75, 5.0, 1.30), (-2.95, 5.0, 1.36), 31)],
        peek=[(0, (0.0, 7.2, 1.26), (0.35, 20.0, 1.9), 26), (1, (0.0, 8.6, 1.27), (0.2, 21.0, 1.9), 27)],
        wall2=[(0, (0.75, 5.8, 1.32), (-2.95, 5.8, 1.40), 33), (1, (0.75, 7.4, 1.32), (-2.95, 7.4, 1.40), 34)],
        house=[(0, (X + 0.95, -5.4, 1.26), (X + 0.05, 0.0, 1.62), 25), (0.70, (X + 0.35, -2.2, 1.28), (X + 0.0, 0.0, 1.60), 26), (1, (X + 0.12, -1.15, 1.36), (X - 0.02, 0.6, 1.64), 26)],
        ask2=[("m1-0.15", (X + 0.10, -1.00, 1.37), (X - 0.02, 0.72, 1.65), 26), ("m1+0.6", *Q2), ("c2", (X + 0.05, -0.60, 1.40), (X - 0.03, 0.72, 1.67), 27), ("w2-0.11", (X + 0.05, -0.57, 1.40), (X - 0.03, 0.72, 1.67), 27)],
        fine=[(0, (X + 0.05, -0.57, 1.40), (X - 0.03, 0.72, 1.70), 32), (1, (X + 0.05, -0.55, 1.38), (X - 0.03, 0.72, 1.72), 33)],
        ohboy=[(0, (X + 0.05, -0.57, 1.36), (X - 0.25, 0.72, 1.55), 27), (1, (X + 0.05, -0.57, 1.30), (X - 0.25, 0.72, 1.45), 28)],
        under=[("got2-0.05", (X + 0.05, -0.60, 1.28), (X - 0.02, 0.72, 1.35), 24), ("got2", (X + 0.05, -0.60, 1.28), (X - 0.02, 0.72, 1.35), 24), ("got2+0.16", (X + 0.05, -0.62, 0.86), (X - 0.02, 0.72, 1.20), 24), ("got2+0.50", (X + 0.05, -0.62, 0.90), (X - 0.02, 0.72, 1.30), 24), ("got2+0.75", (X + 0.05, -0.62, 0.52), (X - 0.02, 0.72, 1.25), 23), ("rw2-0.01", (X + 0.05, -0.62, 0.36), (X - 0.02, 0.72, 1.40), 23)],
        truth=[(0, (X + 0.05, -0.55, 1.41), (X - 0.03, 0.72, 1.68), 30), (1, (X + 0.05, -0.42, 1.43), (X - 0.03, 0.72, 1.70), 33)],
        know=[(0, (X - 0.02, 0.46, 1.60), (X + 0.06, -0.62, 1.44), 25), (1, (X - 0.01, 0.34, 1.60), (X + 0.06, -0.62, 1.47), 26)],
        back2=[(0, (O + 0.10, 1.72, 0.98), (O + 0.28, 2.50, 0.22), 25), (1, (O + 0.12, 1.80, 0.90), (O + 0.30, 2.52, 0.14), 27)],
        gone=[(0, (O + 0.10, 1.40, 1.16), (O + 0.12, 2.60, 0.76), 24), (1, (O + 0.10, 1.34, 1.27), (O + 0.12, 2.60, 0.80), 24)],
        cake=[(0, (X + 0.12, 1.74, 1.66), (X + 0.13, 2.85, 1.06), 24), (0.45, (X + 0.10, 1.76, 1.62), (X + 0.10, 2.70, 1.05), 25), (1, (X + 0.03, 1.80, 1.44), (X + 0.0, 2.20, 1.07), 28)],
        where=[(0, (X + 0.10, 1.42, 1.46), (X + 0.16, 3.2, 1.24), 28), (1, (X + 0.11, 1.52, 1.45), (X + 0.16, 3.2, 1.25), 29)],
        bought=[(0, (X - 0.16, 1.62, 1.42), (X + 0.30, 3.2, 1.24), 27), (1, (X - 0.12, 1.72, 1.41), (X + 0.30, 3.2, 1.25), 28)],
        anna=[("h7-0.45", (X + 0.17, 2.36, 1.38), (X + 0.18, 3.2, 1.28), 23), ("tip", (X + 0.20, 2.42, 1.37), (X + 0.22, 3.2, 1.28), 24), ("end+0.3", (X + 0.21, 2.46, 1.36), (X + 0.23, 3.2, 1.26), 24)],
    )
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
    T = dstage.Clock(dict(slug="piggyback"))
    out = []
    for q in K:
        if isinstance(q[0], tuple):
            a, b, s = q[0]
            a = T(a)
            b = END if b.startswith("end") else T(b)
            q = (f"{a + (b - a - 0.012) * s:.3f}", *q[1:])
        out.append(q)
    return out

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
CAPS = [("f1-0.15", "f2-0.15", 1690), ("f2-0.15", "m3-0.15", 1700), ("m3-0.15", "h7-0.45", 1575)]


def one(name, at, long, vol, hit=0.0, **k):
    """One sound; `hit` is where in the file its first strike lies, so that `at` is what the eye sees."""
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


MIX = [
    # hook: a lane, steps that carry two
    ("lane_night", "0", "b1-0.15", 0.24, LOOP), ("heavy_walk", "0", "b1-0.15", 0.50, LOOP), ("leier", "0", "b1-0.10", 0.17, dict(loop=False, fade=0.25, fadein=0.01)), one("grow", "heavier-0.05", 0.9, 0.24, fade=0.3),
    # the tree
    ("orchard_night", "b1-0.15", "w1-0.10", 0.27, LOOP), one("apple_pick", "one+0.35", 1.45, 0.60, 0.35), one("pouch_in", "jumped-0.84", 0.95, 0.44, 0.42), one("back_thud", "jumped-0.01", 1.6, 0.74, 0.02),
    # nothing
    ("orchard_night", "w1-0.10", "got1+1.60", 0.22, LOOP), one("grow", "h2_e-3.0", 2.5, 0.20, fade=0.4), one("knees_down", "heavy+0.10", 3.35, 0.66, 0.15, fade=0.1), one("grow", "got1-0.10", 1.75, 0.50, fade=0.05),
    ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE),
    # an apple
    ("orchard_night", "rw1", "d2-0.15", 0.27, LOOP), one("pouch_in", "d1+0.30", 0.9, 0.34, 0.42), one("shrink", "stole+0.10", 1.1, 0.42, 0.02), one("wool_pats", "hard", 0.95, 0.52, 0.02), one("hop_two", "lighter", 1.6, 0.62),
    # home
    ("lane_night", "d2-0.15", "m1-0.15", 0.22, LOOP), ("leier", "d3-0.10", "m1-0.95", 0.26, dict(loop=False, fade=0.8, fadein=0.01)), ("light_walk", "d3-0.15", "h4-0.15", 0.34, LOOP), ("light_walk", "h4-0.15", "h5-0.15", 0.26, LOOP), ("light_walk", "d5-0.15", "m1-0.85", 0.26, LOOP),
    one("shrink", "me1+0.12", 1.1, 0.36, 0.02), one("shrink", "me2+0.16", 1.1, 0.27, 0.02, rate=1.18), one("home_door", "m1-0.78", 1.6, 0.36, fade=0.5),
    # Mom
    ("hearth", "m1-0.60", "got2-0.05", 0.15, dict(fade=0.05, fadein=0.4)), ("lane_night", "m1-0.15", "got2+1.60", 0.14, LOOP), one("grow", "h6-0.10", 1.7, 0.22, fade=0.1), one("step_crack", "got2", 1.62, 0.60, 0.02, fade=0.05),
    ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE),
    ("hearth", "rw2", "m2-0.15", 0.15, LOOP), ("lane_night", "rw2", "e2-0.15", 0.16, LOOP),
    # back under the tree
    ("orchard_night", "e2-0.15", "f1-0.15", 0.28, LOOP), one("apple_set", "put+0.45", 0.6, 0.46, 0.02), one("hands_off", "gotoff+0.04", 1.7, 0.52, 0.10),
    # apple cake
    ("hearth", "f1-0.15", "end", 0.22, LOOP), ("kitchen_clock", "f1-0.15", "end", 0.16, LOOP), one("wool_pats", "h7-0.12", 0.36, 0.40, 0.02, fade=0.08), one("chair_load", "tip+0.12", 1.55, 0.50, 0.10, fade=0.05),
    ("leier", "h7_e+0.10", "end", 0.15, dict(loop=False, fade=0.05, fadein=0.1)),
]
SOUND = dict(drone=[("0", 0.30), ("heavier", 0.40), ("b1-0.15", 0.05), ("b2", 0.12), ("one", 0.18), ("nobody+1.0", 0.28), ("jumped-0.05", 0.10), ("h1", 0.32), ("c1", 0.42), ("w1", 0.24), ("h2", 0.36), ("got1", 0.48), ("rw1", 0.12), ("d1-0.15", 0.08), ("d2-0.15", 0.04),
                    ("m1-0.15", 0.05), ("are", 0.16), ("c2", 0.42), ("w2", 0.26), ("h6-0.10", 0.40), ("got2", 0.48), ("rw2", 0.12), ("e1-0.15", 0.14), ("m2-0.15", 0.06), ("e2-0.15", 0.05), ("f1-0.15", 0.02), ("f2", 0.08), ("bought", 0.22), ("h7-0.45", 0.38), ("tip", 0.46)],
             booms=[("jumped", 0.45), ("heavy", 0.40), ("got1+0.30", 0.40), ("h6-0.05", 0.24), ("got2+0.02", 0.32), ("mine", 0.18), ("h7-0.10", 0.30), ("tip+0.10", 0.22)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[])
EP = dict(
    slug="piggyback", look="boskop", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_timed(_camera()), cap_y=CAPS, choices=CHOICES,
    spoken={},
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    say=SAY,
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
