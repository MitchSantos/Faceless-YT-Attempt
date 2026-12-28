"""Nightmare Minutes EP110, told: the man who told a giant that his name was Nobody, and never got his own name back.
Rule for the pictures: SEA GREEN belongs to whoever is Nobody (his sweater, the light in his windows). Everything else is brick, apricot, cream and brown."""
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


SHOTS = (("0", "a2-0.20", "hook"), ("a2-0.20", "b1-0.15", "name"), ("b1-0.15", "claps1-0.35", "trump"), ("claps1-0.35", "b2-0.20", "claps"), ("b2-0.20", "three1-0.25", "party"), ("three1-0.25", "o1-0.30", "cake"),
         ("o1-0.30", "long1-0.10", "jar0"), ("long1-0.10", "asked1-0.45", "p_cave"), ("asked1-0.45", "n1-0.15", "p_ask"), ("n1-0.15", "o2-0.20", "p_name"), ("o2-0.20", "yelled1-0.35", "p_gone"), ("yelled1-0.35", "others1-0.15", "p_yell"),
         ("others1-0.15", "n2-0.15", "p_come"), ("n2-0.15", "o3-0.15", "p_roar"), ("o3-0.15", "o4-0.25", "p_bed"), ("o4-0.25", "home1-0.55", "p_ship"), ("home1-0.55", "n3-0.20", "p_knock"), ("n3-0.20", "o5-0.35", "p_shut"),
         ("o5-0.35", "d1-0.25", "real"), ("d1-0.25", "v1-0.20", "cup"), ("v1-0.20", "d2-0.20", "dad"), ("d2-0.20", "nobody1+0.85", "isaid"), ("nobody1+0.85", "d3-0.10", "lights"), ("d3-0.10", "then1-0.60", "think"), ("then1-0.60", "e1-0.20", "then"),
         ("e1-0.20", "e2-0.20", "left"), ("e2-0.20", "looked1-0.50", "plates"), ("looked1-0.50", "sit1+0.12", "look"), ("sit1+0.12", "v3-0.22", "sit"), ("v3-0.22", "f1-0.20", "dadno"),
         ("f1-0.20", "bed2-1.60", "nextdoor"), ("bed2-1.60", "misses1-0.60", "jump"), ("misses1-0.60", "every1-0.40", "misses"), ("every1-0.40", "g1-0.20", "every"), ("g1-0.20", "backw1-0.70", "gotit"), ("backw1-0.70", "ran1-0.55", "p_back"),
         ("ran1-0.55", "knock2-0.20", "ran"), ("knock2-0.20", "g2-0.20", "whos"), ("g2-0.20", "v5-0.15", "me"), ("v5-0.15", "h1-0.25", "there"), ("h1-0.25", "really1-0.15", "empty"), ("really1-0.15", "sister1-0.85", "card"), ("sister1-0.85", "v6-0.15", "sister"), ("v6-0.15", "end", "who"))

CX, GZ = 5.1, -0.36
TX, TY = -5.35, 2.55                                            # our table
JX, JY = 5.50, -1.22                                            # where the jar stands on his porch
PZ, PY = 0.247, -1.22 - 0.168                                   # the middle of its picture


def shot(T, t):
    for a, b, n in SHOTS:
        if t < T(b) - 1e-6:
            return n, T(a), T(b)
    a, b, n = SHOTS[-1]
    return n, T(a), T(b)


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="nobody"))

    def jar(dx=0.0, dz=0.0, a=42.0, b=45.0, sx=0.05, sz=0.02):
        """In front of the picture: from a little to one side to the other, a little closer."""
        return [("0", (JX + dx - sx, PY - 0.64, PZ + 0.03 + dz + sz), (JX + dx, PY, PZ + dz), a), ("1", (JX + dx + sx, PY - 0.64, PZ + 0.03 + dz - sz), (JX + dx, PY, PZ + dz), b)]
    A = dict(
        hook=[("0", (-4.95, 2.58, 1.56), (3.0, 2.44, 1.30), 26), ("waved1-0.45", (-4.38, 2.62, 1.55), (3.0, 2.56, 1.40), 46), ("1", (-4.20, 2.63, 1.55), (3.0, 2.57, 1.42), 62)],
        name=[("0", (5.10, -8.35, 0.62), (5.50, -6.05, 0.62), 32), ("1", (5.28, -7.95, 0.58), (5.50, -6.05, 0.56), 34)],
        trump=[("0", (-1.95, -4.75, 0.62), (-1.05, -2.6, 0.58), 34), ("1", (-1.80, -4.45, 0.64), (-1.05, -2.6, 0.62), 36)],
        claps=[("0", (-1.75, -3.55, 0.98), (0.42, -2.28, 1.02), 34), ("1", (-1.60, -3.45, 0.98), (0.42, -2.28, 1.04), 37)],
        party=[("0", (-3.35, -8.2, 0.95), (-3.85, -3.0, 0.52), 27), ("1", (-3.55, -7.1, 0.92), (-3.88, -3.0, 0.50), 30)],
        cake=[("0", (-3.15, -5.35, 0.92), (-3.42, -2.75, 0.62), 32), ("1", (-3.22, -5.10, 0.90), (-3.42, -2.75, 0.64), 34)],
        jar0=[("0", (5.30, -5.05, 0.80), (5.50, -1.2, 0.56), 34), ("1", (5.42, -4.35, 0.70), (5.50, -1.2, 0.54), 36)],
        p_cave=jar(0, 0.0, 38, 42), p_ask=jar(0.01, 0.01, 42, 46, -0.05), p_name=jar(-0.01, 0.0, 42, 47, 0.03), p_gone=jar(0, 0, 42, 44, -0.04), p_yell=jar(0, 0.01, 46, 50, 0.02), p_come=jar(0, 0.02, 41, 44, 0.04), p_roar=jar(0, 0.0, 50, 44, 0.02),
        p_bed=jar(0, 0, 41, 43, -0.04), p_ship=jar(0, 0, 41, 44, 0.06), p_knock=jar(0.0, 0, 41, 45, -0.04), p_shut=jar(0.0, 0.0, 43, 50, 0.02),
        real=[("0", (5.36, -4.50, 0.92), (5.50, -1.2, 0.66), 37), ("take1-0.30", (5.36, -4.36, 0.92), (5.51, -1.2, 0.66), 38), ("1", (5.36, -4.30, 0.92), (5.51, -1.2, 0.66), 38.5)],
        cup=[("0", (-4.02, 0.78, 0.86), (-4.72, 2.14, 0.80), 36), ("broke1-0.45", (-3.98, 0.80, 0.70), (-4.69, 2.10, 0.72), 34), ("broke1+0.10", (-3.94, 0.74, 0.46), (-4.55, 1.86, 0.16), 34), ("cup1-0.45", (-4.02, 0.84, 0.44), (-4.52, 1.80, 0.06), 38), ("1", (-4.10, 0.98, 0.38), (-4.52, 1.78, 0.04), 44)],
        dad=[("0", (-6.12, 1.70, 1.46), (-6.40, 4.7, 1.38), 38), ("1", (-6.16, 1.95, 1.47), (-6.40, 4.7, 1.42), 44)],
        isaid=[("0", (-5.50, 3.05, 1.24), (-5.12, 1.5, 1.00), 34), ("1", (-5.44, 2.80, 1.22), (-5.12, 1.5, 1.04), 38)],
        lights=[("0", (1.9, -9.0, 0.7), (4.75, 0.0, 1.55), 30), ("1", (2.1, -8.6, 0.7), (4.75, 0.0, 1.55), 31)],
        think=[("0", (-5.35, 2.42, 1.20), (-3.7, 2.33, 1.03), 33), ("then1-0.60", (-5.10, 2.40, 1.18), (-3.7, 2.33, 1.05), 36)],
        then=[("0", (-5.02, 2.44, 0.98), (-3.7, 2.33, 0.86), 28), ("1", (-4.85, 2.42, 1.08), (-3.7, 2.33, 0.98), 33)],
        left=[("0", (-0.75, -10.4, 0.58), (2.35, -7.2, 0.92), 32), ("1", (-1.55, -10.2, 0.60), (-0.10, -7.2, 0.95), 34)],
        plates=[("0", (TX + 0.32, TY - 0.02, 3.72), (TX + 0.06, TY - 0.02, 0.75), 25), ("1", (TX + 0.30, TY - 0.02, 3.52), (TX + 0.06, TY - 0.02, 0.75), 25.5)],
        look=[("0", (TX + 0.03, TY - 0.62, 1.20), (TX, TY + 0.75, 1.14), 29), ("1", (TX + 0.01, TY - 0.50, 1.20), (TX, TY + 0.75, 1.17), 33)],
        sit=[("0", (TX + 0.32, TY + 0.86, 1.30), (TX - 0.02, TY - 0.78, 0.99), 31), ("1", (TX + 0.28, TY + 0.80, 1.28), (TX - 0.02, TY - 0.78, 1.01), 33)],
        dadno=[("0", (TX + 0.60, TY - 0.10, 1.20), (TX - 1.05, TY + 0.02, 1.10), 33), ("1", (TX + 0.52, TY - 0.08, 1.20), (TX - 1.05, TY + 0.02, 1.12), 36)],
        nextdoor=[("0", (4.75, -4.3, 0.95), (4.08, 0.2, 1.26), 38), ("1", (4.42, -3.1, 1.08), (4.08, 0.2, 1.22), 47)],
        jump=[("0", (4.35, 1.25, 0.88), (6.20, 3.45, 1.12), 20), ("1", (4.60, 1.50, 0.92), (6.25, 3.50, 1.05), 22)],
        misses=[("0", (4.75, 2.10, 1.50), (-2.8, 2.36, 1.26), 32), ("1", (4.62, 2.12, 1.50), (-2.8, 2.36, 1.32), 41)],
        every=[("0", (0.0, -13.4, 1.7), (0.0, 0.0, 1.55), 25), ("1", (1.1, -12.2, 1.6), (1.5, 0.0, 1.55), 26)],
        gotit=[("0", (2.98, 2.55, 1.10), (4.05, 3.72, 0.98), 25), ("1", (3.02, 2.68, 1.10), (4.02, 3.72, 1.02), 28)],
        p_back=[("0", (3.62, 3.10, 0.92), (3.36, 3.60, 0.82), 32), ("1", (3.60, 3.14, 0.90), (3.36, 3.60, 0.81), 35)],
        ran=[("0", (0.9, -10.3, 0.40), (1.5, -7.2, 0.50), 33), ("1", (-0.6, -10.3, 0.40), (-1.5, -7.2, 0.50), 33)],
        whos=[("0", (-5.35, -2.45, 1.02), (-6.45, 0.0, 0.98), 30), ("1", (-5.48, -2.15, 1.04), (-6.46, 0.0, 1.00), 32)],
        me=[("0", (-6.28, -0.02, 1.16), (-6.46, -0.98, 0.72), 21), ("1", (-6.30, -0.08, 1.12), (-6.46, -0.98, 0.76), 23)],
        there=[("0", (-5.70, -2.75, 0.80), (-6.46, 0.2, 0.98), 30), ("1", (-5.88, -2.35, 0.82), (-6.46, 0.2, 0.98), 32)],
        empty=[("0", (3.05, -10.3, 0.72), (4.75, -2.0, 1.05), 28), ("1", (3.35, -9.6, 0.72), (4.75, -2.0, 1.05), 30)],
        card=[("0", (TX - 0.02, TY - 0.86, 1.22), (TX - 0.02, TY - 0.32, 0.75), 38), ("1", (TX - 0.02, TY - 0.83, 1.18), (TX - 0.02, TY - 0.32, 0.75), 41)],
        sister=[("0", (-6.15, 1.95, 0.98), (-4.62, 0.86, 0.46), 27), ("1", (-6.00, 1.85, 0.96), (-4.62, 0.86, 0.50), 30)],
        who=[("0", (-4.38, 0.20, 0.68), (-5.62, 1.55, 1.10), 21), ("1", (-4.44, 0.26, 0.70), (-5.64, 1.53, 1.06), 23.5)],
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
    import ithaka as M
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 260
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.jarmats(M.mats())
    st.got = {}
    st.make = dict(street=lambda: M.Street(m), ours=lambda: M.House(m, -1), his=lambda: M.House(m, 1), kit=lambda: M.Kitchen(m), bare=lambda: M.Bare(m), jar=lambda: M.Jar(m), party=lambda: M.Party(m), me=lambda: M.me_(m), nob=lambda: M.nob_(m),
                   mom=lambda: M.mom_(m), dad=lambda: M.dad_(m), sis=lambda: M.sis_(m), cup=lambda: M.cup(m), lamp=lambda: M.lamp_(m), trp=lambda: M.trumpet(m), suit=lambda: M.suitcase(m), card=lambda: M.card_(m), rent=lambda: M.rent(m),
                   fork=lambda: [M.fork(m, f"it_frk{i}") for i in range(2)], eaten=lambda: M.eaten(m))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.3))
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


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


WARM, PALE, COLD, GREEN = (1.0, 0.78, 0.54), (1.0, 0.90, 0.78), (0.80, 0.80, 1.0), (0.10, 1.0, 0.70)
HIS_CUP = (-4.71, 2.20, 0.7492)                                 # where the cup stands before it doesn't
FLOOR_AT = (-4.55, 1.86, 0.010)                                 # and where it lands


def animate(st, f):
    import birch as BI
    import gogae as GO
    import ithaka as M
    from mathutils import Matrix, Vector as V3
    PI, S, C, G2 = math.pi, math.sin, math.cos, math.pi / 2
    tr, rot, B, TG = Matrix.Translation, Matrix.Rotation, M.B, M.TG
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    u = t - t0 if t >= 0 else t
    cam = V3(f["cam"].translation)
    sc = st.sc
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
    if not hasattr(st, "says"):
        calm()
        st.says = {k: BI.words("nobody", [k]) for k in ("d2", "o5", "g2", "v1", "v2", "v3", "v4", "v5", "v6")}
    g, m = st.got, st.m
    sr, ou, hi, kt, ba, jr, pa, me, nb, mo, da, si, cu, (lc, ls), tp, su, cd, re, fk, ea = (g[k] for k in ("street", "ours", "his", "kit", "bare", "jar", "party", "me", "nob", "mom", "dad", "sis", "cup", "lamp", "trp", "suit", "card", "rent", "fork", "eaten"))
    lips = lambda k: BI.talk(st.says[k], t)    # noqa: E731
    # ---- everything away
    ON = dict(lids=1, smile=0, jaw=0)
    me.hide(), si.hide()
    nb.pose(M.FAR, ON, True), da.pose(M.FAR, ON, None), mo.pose(M.FAR, dict(ON, gaze=(0, 0)))
    cu.set(), lc.set(), jr.set()
    for q in (ls, tp, su, cd, re, *fk, *ea.values()):
        q.matrix_world = M.FAR
    M.mine(m, -50.0), M.his(m, 0.0)
    me.party.scale = nb.party.scale = (1e-4,) * 3
    panel = w.startswith("p_")
    inside = w in ("cup", "dad", "isaid", "plates", "look", "sit", "dadno", "card", "sister", "who")
    pa.set(w in ("party", "cake"), 3 if w == "cake" else 0, 1.0, t)
    kt.set(not panel, plates=(), chairs=("mom", "dad", "sis", "me"), bowl=False)
    ba.set(not inside, 0.0, bed=not panel)
    ou.set(not panel), hi.set(True)
    sr.set(not inside)
    m["_shade"].default_value = 0.10
    ou.lid(w != "plates")
    for o in (kt.dome, kt.globe, kt.cord):
        o.hide_render = o.hide_viewport = w == "plates"
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.3) - 1.7) / 0.085)    # noqa: E731

    # ---- light
    def haze(c):
        if st.__dict__.get("fog") != c:
            st.fog = c
            BI.mist(c)

    def sun(e, col, d, big=0.04):
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, col, big
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def day(x=0.20, d=(-0.55, 0.62, -0.52), e=4.4, a=1.0):
        """A warm autumn day."""
        st.sky((0.80, 0.58, 0.40), (0.42, 0.40, 0.42), 1.0)
        st.amb.default_value = a
        sun(e, (1.0, 0.84, 0.62), d)
        sc.view_settings.exposure = x
        haze((0.60, 0.46, 0.34))

    def dusk(x=0.35):
        """The sun is just above the road."""
        st.sky((0.86, 0.46, 0.24), (0.30, 0.26, 0.32), 1.0)
        st.amb.default_value = 0.9
        sun(3.2, (1.0, 0.66, 0.38), (-0.45, 0.80, -0.26), 0.05)
        sc.view_settings.exposure = x
        haze((0.55, 0.34, 0.22))

    def night(x=0.70, a=1.5):
        st.sky((0.110, 0.075, 0.105), (0.040, 0.032, 0.066), 1.0)
        st.amb.default_value = a
        sun(0.5, (0.72, 0.70, 1.0), (0.35, 0.55, -0.75), 0.06)
        sc.view_settings.exposure = x
        haze((0.10, 0.075, 0.09))

    def home(lamp=44.0, x=0.45, door=0.0, at=None, dark=True):
        """Our room with the lamp on; outside it is evening."""
        night(x) if dark else day(x)
        ou.set(True, door, 1.0 if dark else 0.0, lamp, at)
        m["_shade"].default_value = 1.6 if lamp else 0.1

    def green(lamp=42.0, attic=0.0, door=0.0, at=None):
        hi.set(True, door, attic, lamp, at)
        ba.set(True, 1.6 if lamp else 0.0)

    def key(k, q, e, side=0.7, up=0.7, dist=1.9, size=0.7, col=PALE):
        """A lamp beside the camera: side in radians (+ to the camera's right)."""
        q = V3(q)
        d = V3((cam.x - q.x, cam.y - q.y, 0)).normalized()
        s = V3((-d.y, d.x, 0))
        F(k, q + (d * C(side) + s * S(side)) * dist + V3((0, 0, up)), q, size, e, col)

    # ---- hands and people
    def own(L):
        """Hands in somebody's own frame, own right first: (wrist, fingers, palm) or a matrix."""
        def put(X):
            R = X.to_3x3().normalized()
            return tuple(None if q is None else X @ q if isinstance(q, Matrix) else B.grip(X @ V3(q[0]), (R @ V3(q[1])).normalized(), (R @ V3(q[2])).normalized()) for q in L)
        return put

    mix3 = lambda a, b, k: tuple(tuple(V3(p).lerp(V3(q), k)) for p, q in zip(a, b))    # noqa: E731
    fist = lambda i, at, along, out: TG.fist(i, tuple(at), tuple(along), tuple(out), 1.0)    # noqa: E731
    face_to = lambda x, y, p: math.atan2(p[0] - x, y - p[1])    # noqa: E731
    HANG = (((-0.235, -0.060, 0.80), (0.05, -0.16, -0.98), (0.98, 0.05, 0.05)), ((0.235, -0.060, 0.80), (-0.05, -0.16, -0.98), (-0.98, 0.05, 0.05)))
    BIGH = (((-0.262, -0.050, 0.86), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)), ((0.262, -0.050, 0.86), (-0.05, -0.12, -0.99), (-0.98, 0.05, -0.05)))
    HIPS = (((-0.235, -0.030, 1.020), (0.55, -0.72, -0.25), (0.72, 0.60, -0.10)), ((0.235, -0.030, 1.020), (-0.55, -0.72, -0.25), (-0.72, 0.60, -0.10)))

    def frame(p, x, y, turn, z, lean=0.0, how="stand"):
        return tr((x, y, z + (p.off if how == "sit" else 0.0))) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)

    def kid(p, x, y, turn=0.0, z=0.0, hands=None, signs=("rest", "rest"), how="stand", ground=0.0, **kw):
        fc = dict(lids=1 - blink(0.0 if p is me else 1.3), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(kw.pop("face", {}))
        for h, q in zip(p.g.hands, signs):
            h.sign(*(q if isinstance(q, tuple) else (q,)))
        kw.setdefault("hint", (0.55, 0.35, -0.60))
        X = frame(p, x, y, turn, z, kw.get("lean", 0.0), how)
        if hands:
            kw["hands"] = own(hands)(X)
        (p.sit if how == "sit" else p.stand)(x, y, turn, z=z, face=fc, **kw)
        if how == "sit":
            for lg in p.g.legs:
                lg.location.z += ground / p.k
        return X

    SIZE = {id(da): 1.02, id(nb): 1.05, id(mo): 1.0}

    def big(who, x, y, ang=0.0, z=0.0, hands=None, walk=None, **kw):
        k = SIZE[id(who)]
        X = tr((x, y, z)) @ rot(ang, 4, "Z")
        fc = dict(lids=1 - blink({id(da): 1.1, id(nb): 2.2}.get(id(who), 0.4)), smile=0.1, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(kw.pop("face", {}))
        if walk is not None:
            kw = dict(M.BT.stride(walk, 1.0), **kw)
        for h, c in zip(who.g.hands if hasattr(who, "g") else who.hands, kw.pop("curl", (None, None))):
            h.set(*(c or ((0.22, 0.26, 0.30, 0.36), 0.25)))
        kw["hands"] = own(hands)(X @ Matrix.Scale(k, 4)) if hands else kw.get("hands", (None, None))
        who.pose(X, fc, **kw) if who is mo else who.pose(X, fc, True if who is nb else None, **kw)
        return X @ Matrix.Scale(k, 4)

    SEAT = dict(drop=0.38, feet=((-0.12, -0.38, 0, 0), (0.12, -0.38, 0, 0)))
    GRIP = ((1.02, 1.05, 1.08, 1.12), 0.85)
    dn = V3((0, 0, -1))

    def lie(p, away, face_up=0.0, seed=0):
        """The matrix for a piece of the cup that lies on the floor, its outer side up, its writing upright for somebody who looks along `away`."""
        i, at = p
        c = cu.home[i].translation
        o = V3((c.x, c.y, 0)).normalized() if i < cu.n - 1 else V3((0, -1, 0))
        q1 = o.rotation_difference(V3((0, 0, 1))).to_matrix().to_4x4()
        up = q1.to_3x3() @ V3((0, 0, 1))
        a = math.atan2(away[1], away[0]) - math.atan2(up.y, up.x)
        return tr(at) @ rot(a + 0.5 * S(5.3 * i + seed), 4, "Z") @ rot(0.16 * S(3.1 * i + 1), 4, "X") @ q1

    def dinner(eat=1.0, t_=None):
        """Mom, Dad and my sister at the table. eat: how busy the forks are."""
        q = t if t_ is None else t_
        kt.set(True, plates=("mom", "dad", "sis"), chairs=("mom", "dad", "sis", "me"))
        a = 0.5 + 0.5 * S(2.6 * q)
        big(da, TX - 1.06, TY, G2, hands=(((-0.17, -0.40, 0.80 + 0.05 * a * eat), (0.35, -0.90, -0.10), (0.25, 0.05, -0.95)), ((0.24, -0.42, 0.785), (-0.45, -0.88, -0.05), (0.05, 0.05, -0.99))), curl=(((0.9, 1.0, 1.05, 1.1), 0.8), None), nod=0.18, **SEAT)
        b = 0.5 + 0.5 * S(2.1 * q + 1.0)
        big(mo, TX, TY + 0.76, 0.0, hands=(((-0.18, -0.40, 0.82 + 0.05 * b * eat), (0.35, -0.90, -0.10), (0.25, 0.05, -0.95)), ((0.22, -0.42, 0.80), (-0.45, -0.88, -0.05), (0.05, 0.05, -0.99))), curl=(((0.9, 1.0, 1.05, 1.1), 0.8), None), nod=0.16, **SEAT)
        kid(si, TX + 1.04, TY + 0.02, -G2, 0.13, hands=(((-0.13, -0.36, 1.27), (0.30, -0.94, -0.05), (0.1, 0.05, -0.98)), ((0.14, -0.36, 1.27), (-0.30, -0.94, -0.05), (-0.1, 0.05, -0.98))), signs=("fist", "rest"), how="sit", nod=0.14)

    def mechair(hands=None, **kw):
        return kid(me, TX, TY - 0.78, PI, 0.097, hands=hands or (((-0.15, -0.35, 0.905), (0.25, -0.95, -0.05), (0.1, 0.05, -0.98)), ((0.15, -0.35, 0.905), (-0.25, -0.95, -0.05), (-0.1, 0.05, -0.98))), how="sit", **kw)

    hero, wide = (0, 0, 1.2), 2.0
    # ================================================================ he waves
    if w == "hook":
        day(0.42, (0.66, 0.42, -0.50), 4.2)
        a = T("waved1") - 0.30
        pop = ease(t, a, a + 0.38)
        green(26 * ease(t, a - 0.10, a + 0.25))
        q = max(0.0, t - a - 0.30)
        if t > a - 0.05:
            v = S(11.5 * q)
            wv = mix3(BIGH[0], ((-0.300, -0.240, 1.52), (-0.08 + 0.30 * v, -0.14, 0.98), (-0.05, -0.99, -0.12)), ease(t, a, a + 0.36))
            big(nb, 3.12, 2.53, -G2, -1.35 * (1 - pop) - 0.02, hands=(wv, BIGH[1]), curl=(((0.04, 0.03, 0.04, 0.06), 0.15), None), hint=(0.70, 0.20, -0.70), tilt=0.06 * v * min(1, q * 3), face=dict(smile=0.85, jaw=0.18, lids=1.05))
        b = T("waved1") + 0.30
        k = ease(t, b, b + 0.35)
        rest = (((-0.17, -0.33, 1.105), (0.12, -0.99, -0.05), (0, 0.05, -1)), ((0.17, -0.33, 1.105), (-0.12, -0.99, -0.05), (0, 0.05, -1)))
        kid(me, -3.62, 3.10, G2, hands=(rest[0], mix3(rest[1], ((0.20, -0.20, 1.36), (0.05 + 0.10 * S(9 * t) * k, -0.10, 0.98), (-0.10, -0.98, -0.10)), k)), signs=("rest", "open" if k > 0.5 else "rest"), head=-0.10 + 0.10 * S(0.9 * t), nod=0.05, tilt=-0.10 * k, hint=(0.60, 0.30, -0.65))
        F(0, (-5.2, 1.5, 2.2), (-3.4, 2.5, 1.1), 0.9, 26, WARM), F(1, (0.9, 1.5, 2.5), (3.1, 2.35, 1.45), 0.7, 60 * pop, PALE)
        hero, wide = (3.0, 2.60, 1.45), 2.2

    # ================================================================ NOBODY
    elif w == "name":
        day(0.16)
        F(0, (4.3, -8.2, 1.7), (5.5, -6.05, 0.5), 0.8, 26, PALE)
        hero, wide = (5.52, -6.2, 0.45), 1.6

    # ================================================================ the trumpet
    elif w == "trump":
        day(0.18)
        notes = (6.35, 6.62, 6.98, 7.42, 7.80)
        p = max(1 - abs(t - a_ - 0.10) / 0.20 for a_ in notes)
        p = max(0.0, p)
        a = face_to(-1.05, -2.6, cam) - 0.34
        tl = -0.10 - 0.30 * p
        X = kid(me, -1.05, -2.6, a, GZ, hands=(((-0.052, -0.300, 1.285 + 0.06 * p), (0.34, -0.20, 0.92), (0.95, 0.05, -0.25)), ((0.056, -0.335, 1.275 + 0.07 * p), (-0.30, -0.20, 0.93), (-0.95, 0.05, -0.20))), signs=("hang", "hang"),
                hint=(0.80, 0.10, -0.50), lean=0.16 * p, nod=-0.05, face=dict(lids=0.30 * (1 - p), smile=-0.10, jaw=0.05))
        tp.matrix_world = X @ tr((0, -0.112, 1.386)) @ rot(tl, 4, "X") @ Matrix.Scale(1.05, 4)
        key(0, (-1.05, -2.8, 0.8), 34, -0.5, 0.9, 2.0, 0.8)
        hero, wide = (-1.1, -2.85, 0.80), 2.4
    elif w == "claps":
        day(0.18)
        c = max(0.0, S(2 * PI * (t - T("claps1")) / 0.27)) if t > T("claps1") - 0.10 else 0.6
        d = 0.012 + 0.115 * c
        a = face_to(0.50, -2.28, cam)
        big(nb, 0.50, -2.28, a, GZ, hands=[((s * d, -0.365, 1.130 + 0.02 * c), (s * 0.10, -0.42, 0.90), (-s, -0.05, 0.05)) for s in (-1, 1)], curl=(((0.05, 0.05, 0.06, 0.08), 0.15),) * 2, hint=(0.75, 0.10, -0.60), tilt=0.10 * S(3.4 * u), nod=0.04 * c,
            face=dict(lids=0.12, smile=1.0, jaw=0.28))
        key(0, (0.45, -2.4, 1.1), 40, 0.5, 0.8, 2.0, 0.8)
        hero, wide = (0.42, -2.40, 1.15), 2.0

    # ================================================================ the birthday
    elif w in ("party", "cake"):
        dusk(0.30)
        c = pa.at
        gd = GZ + 0.02
        me.party.scale = nb.party.scale = (1, 1, 1)
        hd = (((-0.15, -0.375, 0.985), (0.25, -0.95, -0.05), (0.1, 0.05, -0.98)), ((0.15, -0.375, 0.985), (-0.25, -0.95, -0.05), (-0.1, 0.05, -0.98)))
        if w == "party":
            a = T("birth1") - 0.35
            y = -0.55 * ease(t, t0 + 0.15, t0 + 0.65) + 1.10 * ease(t, a, a + 0.55) - 0.55 * ease(t, a + 0.85, a + 1.2)
            sg = ease(t, a + 1.0, a + 1.4)
            kid(me, c.x, c.y + 0.72, 0.0, gd + 0.09, hands=hd, how="sit", ground=gd, head=y, nod=0.05 + 0.16 * sg, face=dict(smile=-0.45, gaze=(0.5 * y, -0.2 * sg), lids=1 - blink() - 0.15 * sg))
            key(0, (c.x, c.y + 0.5, 0.75), 46, -0.4, 1.0, 2.6, 0.9)
            hero, wide = (c.x, c.y + 0.6, 0.72), 2.4
        else:
            q = (t - t0) * 1.05
            ph = q % 1.0
            k = ease(ph, 0.10, 0.38) * (1 - ease(ph, 0.55, 0.85))
            chew = 0.30 * abs(S(13 * t)) * (0 if 0.22 < ph < 0.46 else 1) + (0.55 if 0.26 < ph < 0.44 else 0.0)
            hx, hy = c.x + 0.85, c.y + 0.70
            X = tr((hx, hy, gd)) @ Matrix.Scale(1.05, 4)
            tip = V3((hx - 0.05, c.y + 0.24, gd + 0.77)).lerp(V3((hx - 0.004, hy - 0.185, gd + 1.05 * 1.560 - 0.40)), k)
            dv = V3((0.25, -0.35, -0.90)).lerp(V3((0.42, 0.80, 0.30)), k).normalized()
            grip = tip - dv * 0.112
            f_ = GO.clench(nb.g.hands[0], grip, -dv, V3((0.35, -0.90, 0.10)), -1)
            hs = (f_, own((((0, 0, 0), (0, 0, 1), (0, 1, 0)), ((0.23, -0.40, 0.735), (-0.45, -0.88, -0.05), (0.05, 0.05, -0.99))))(X)[1])
            for h, cc in zip(nb.g.hands, (GRIP, ((0.22, 0.26, 0.30, 0.36), 0.25))):
                h.set(*cc)
            nb.pose(tr((hx, hy, gd)), dict(lids=1 - blink(2.2) if not 0.2 < ph < 0.5 else 0.6, smile=0.5, jaw=chew, gaze=(0, -0.2)), True, hands=hs, hint=(0.75, 0.30, -0.55), nod=0.05 + 0.05 * k, **SEAT)
            z_ = dv
            y_ = V3((0, 0, 1)) - z_ * z_.z
            y_.normalize()
            R = Matrix((z_.cross(y_) * -1, -z_, y_)).transposed().to_4x4()
            fk[0].matrix_world = tr(grip) @ R
            if ph < 0.42:
                ea["bite"].matrix_world = tr(tip - dv * 0.006 + V3((0, 0, 0.012))) @ R
            ea["pile"].matrix_world = tr((hx - 0.02, c.y + 0.22, gd + 0.742))
            lk = ease(t, t0 + 0.05, t0 + 0.40)
            kid(me, c.x, c.y + 0.72, 0.0, gd + 0.09, hands=hd, how="sit", ground=gd, head=0.85 * lk, nod=0.02, tilt=-0.08 * lk, face=dict(smile=0.75 * lk - 0.2 * (1 - lk), gaze=(0.45 * lk, 0.15), lids=1.05 - blink()))
            key(0, (hx - 0.4, hy - 0.2, 0.85), 40, -0.4, 0.9, 2.3, 0.8)
            hero, wide = (hx - 0.1, hy - 0.2, 0.85), 2.2

    # ================================================================ the porch and the jar
    elif w in ("jar0", "real"):
        dusk(0.36)
        big_y, me_x, hx = -1.27, 4.98, 6.06
        su_ = dict(drop=0.50, feet=((-0.12, -0.44, 0, 0), (0.12, -0.44, 0, 0)))
        if w == "jar0":
            a = ease(t, T("told1") + 0.05, t1 - 0.15)
            jr.set(tr((JX, JY, -0.019)) @ rot(-2.7 * (1 - a), 4, "Z"), "cave", 0.0, 0.0)
            c_ = 0.30 * S(9 * a)
            h0 = B.grip(V3((JX + 0.215, JY - 0.045 + 0.05 * c_, 0.40)), V3((-0.86, -0.30 + 0.3 * c_, 0.10)).normalized(), V3((-0.35, -0.10, -0.92)).normalized())
            for h, cc in zip(nb.g.hands, (((0.35, 0.40, 0.45, 0.50), 0.25), ((0.30, 0.34, 0.38, 0.44), 0.3))):
                h.set(*cc)
            X = tr((hx, big_y, GZ)) @ Matrix.Scale(1.05, 4)
            h1 = own((None, ((0.17, -0.42, 0.62), (-0.10, -0.92, -0.30), (0, 0.30, -0.95))))(X)[1]
            nb.pose(tr((hx, big_y, GZ)), dict(lids=1 - blink(2.2), smile=0.45, jaw=0.0, gaze=(-0.3, -0.35)), True, hands=(h0, h1), hint=(0.75, 0.30, -0.55), turn=-0.45, nod=0.16, **su_)
            kid(me, me_x, big_y, 0.0, GZ - 0.022, hands=(((-0.085, -0.330, 0.765), (0.10, -0.93, -0.30), (0, 0.30, -0.95)), ((0.085, -0.330, 0.765), (-0.10, -0.93, -0.30), (0, 0.30, -0.95))), how="sit", ground=GZ, lean=0.10 + 0.08 * a, head=0.62, nod=0.18, tilt=0.06,
                face=dict(gaze=(0.45, -0.35), smile=0.15, lids=1.06 - blink()))
            hero, wide = (JX, PY, 0.30), 2.4
        else:
            jr.set(tr((JX, JY, -0.019)), "shut", 1.0, 0.0)
            a = ease(t, T("somebody1") - 0.35, T("somebody1") + 0.15)
            for h in nb.g.hands:
                h.set((0.30, 0.34, 0.38, 0.44), 0.3)
            X = tr((hx, big_y, GZ)) @ Matrix.Scale(1.05, 4)
            hs = own((((-0.16, -0.42, 0.62), (0.10, -0.92, -0.30), (0, 0.30, -0.95)), ((0.17, -0.42, 0.62), (-0.10, -0.92, -0.30), (0, 0.30, -0.95))))(X)
            nb.pose(tr((hx, big_y, GZ)), dict(lids=1 - blink(2.2), smile=0.05 + 0.20 * a, jaw=lips("o5"), gaze=(-0.55 * a, -0.30 + 0.25 * a)), True, hands=hs, hint=(0.75, 0.30, -0.55), turn=-0.10 - 0.62 * a, nod=0.20 - 0.10 * a, **su_)
            b = ease(t, T("take1") + 0.02, T("take1") + 0.35)
            c = ease(t, t0 + 0.30, t0 + 0.75)
            kid(me, me_x, big_y, 0.0, GZ - 0.022, hands=(((-0.085, -0.330, 0.765), (0.10, -0.93, -0.30), (0, 0.30, -0.95)), ((0.085, -0.330, 0.765), (-0.10, -0.93, -0.30), (0, 0.30, -0.95))), how="sit", ground=GZ, head=0.70 - 0.60 * b, nod=0.20 - 0.24 * c + 0.03 * b, tilt=0.05 * (1 - b),
                face=dict(gaze=(0.50 * (1 - b), -0.35 + 0.45 * c - 0.10 * b), smile=-0.12 * b, lids=1.0 + 0.14 * b - blink()))
            hero, wide = (5.45, -1.45, 0.72), 2.6
        key(0, (5.5, -1.3, 0.6), 36, -0.6, 0.9, 2.2, 0.8), F(1, (6.6, -2.6, 1.0), (5.5, -1.4, 0.3), 0.5, 8, PALE)
    elif panel and w != "p_back":
        dusk(0.34)
        k = u / max(1e-3, t1 - t0)
        jr.set(tr((JX, JY, -0.019)) @ rot(0.05 * S(0.9 * u + len(w)), 4, "Z"), w[2:], min(1.0, k), u)
        F(0, (JX - 0.75, PY - 0.95, 0.95), (JX, PY, 0.25), 0.55, 8.5, PALE), F(1, (JX + 0.85, PY - 0.65, 0.35), (JX + 0.05, PY, 0.25), 0.5, 2.6, WARM)
        hero, wide = (JX, PY, PZ), 1.0

    # ================================================================ Dad's favorite cup
    elif w == "cup":
        home(46, 0.45)
        kt.set(True, plates=(), chairs=("mom", "sis"), bowl=True)
        hit, off, land = T("broke1") - 0.56, T("broke1") - 0.39, T("broke1") - 0.02
        a = 3.45 - 1.45 * ease(t, t0 + 0.10, T("broke1") + 0.18)
        p0, p1, p2 = V3(HIS_CUP), V3((-4.640, 2.080, 0.7492)), V3(FLOOR_AT)
        X = kid(me, -5.07, 1.74, a, hands=(((-0.205, -0.300, 1.030), (0.05, -0.85, -0.50), (0.80, 0.10, -0.55)), HANG[1]), signs=("fist", "rest"), hint=(0.70, 0.45, -0.50), step=0.45 * ease(t, t0, t0 + 1.2),
                head=-0.45 * ease(t, off, off + 0.25), nod=0.05 + 0.30 * ease(t, off, land), face=dict(smile=0.55 * (1 - ease(t, hit, off)) - 0.4 * ease(t, off, land), jaw=0.45 * ease(t, off, land), lids=1.05 + 0.15 * ease(t, off, land)))
        tp.matrix_world = X @ tr((-0.200, -0.110, 1.020)) @ Matrix.Scale(1.0, 4)
        if t < land:
            if t < hit:
                cu.set(tr(p0) @ rot(-0.62, 4, "Z"))
            elif t < off:
                q = (t - hit) / (off - hit)
                cu.set(tr(p0.lerp(p1, q)) @ rot(-0.62 - 0.5 * q, 4, "Z") @ rot(0.10 * q, 4, "X"))
            else:
                q = (t - off) / (land - off)
                e = p1.lerp(p2, q)
                e.z = p1.z + (p2.z - p1.z) * q * q
                cu.set(tr(e) @ rot(-1.12 - 0.8 * q, 4, "Z") @ rot(0.10 + 2.0 * q, 4, "X"))
        else:
            away = V3((p2.x - (-4.10), p2.y - 0.98))
            L = []
            for i in range(cu.n):
                q = min(1.0, (t - land) / (0.42 + 0.05 * (i % 4)))
                an = 2.399 * i + 0.4
                r = (0.055 + 0.030 * i) * (1 - (1 - q) ** 2.2)
                hop = 0.16 * (0.6 + 0.4 * S(3.3 * i)) * 4 * q * (1 - q) * (1 if q < 1 else 0)
                at = V3((p2.x + r * C(an), p2.y + 0.85 * r * S(an) - 0.03 * q, 0.022 + hop))
                end = lie((i, at), away)
                spin = (1 - q) * (2.5 + 1.2 * S(7 * i))
                L.append(tr(at) @ rot(spin, 4, V3((C(an), S(an), 0.4)).normalized()) @ tr(-at) @ end)
            cu.lay(L)
        F(0, (-4.0, 0.60, 1.9), (-4.65, 1.95, 0.4), 0.7, 24, PALE), F(1, (-5.9, 0.7, 2.1), (-4.9, 1.9, 0.9), 0.6, 10, WARM)
        hero, wide = tuple(p0 + V3((0, 0, 0.04))) if t < off else tuple(p0.lerp(p2, ease(t, off, land))), 1.6
    elif w == "dad":
        home(44, 0.45)
        kt.set(True, plates=(), chairs=("mom", "sis"), bowl=True)
        q = ease(t, t0 - 0.35, t0 + 0.55)
        s = 0.95 * q
        tn = ease(t, t0 + 0.30, t0 + 0.65)
        big(da, -6.40, 5.55 - 0.80 * q, 0.0, hands=(mix3(BIGH[0], HIPS[0], tn), mix3(BIGH[1], HIPS[1], tn)), walk=s if q < 0.995 else None, hint=(0.92, -0.30, -0.25), nod=0.06, tilt=0.05 * tn, face=dict(jaw=lips("v1"), smile=-0.35, gaze=(0.0, -0.10), lids=1.0 - blink(1.1)))
        F(0, (-5.4, 2.6, 2.1), (-6.4, 4.6, 1.4), 0.7, 34, PALE)
        hero, wide = (-6.4, 4.6, 1.5), 2.0
    elif w == "isaid":
        home(44, 0.45)
        kt.set(True, plates=(), chairs=("mom", "sis"), bowl=True)
        a = T("nobody1")
        sg = ease(t, a - 0.10, a + 0.12) * (1 - ease(t, a + 0.55, a + 0.80))
        sd = S(6.0 * (t - t0)) * (1 - ease(t, a - 0.35, a - 0.1))
        kid(me, -5.12, 1.50, face_to(-5.12, 1.50, (-5.62, 3.4)), hands=(((-0.085, 0.165, 0.90), (0.80, 0.25, -0.50), (0.1, 0.95, 0.2)), ((0.085, 0.165, 0.86), (-0.80, 0.25, -0.50), (-0.1, 0.95, 0.2))), hint=(0.80, 0.55, -0.35),
            head=0.05 + 0.12 * sd, nod=-0.03 - 0.02 * sg, tilt=0.10 * sg, face=dict(gaze=(0.60 * sd + 0.05, 0.20), smile=0.70 * sg - 0.25 * (1 - sg), jaw=lips("d2") if t > a - 0.06 else 0.0, lids=1.10 - 0.05 * sg - blink(1.3)))
        F(0, (-6.0, 3.0, 2.0), (-5.12, 1.45, 1.05), 0.7, 24, PALE)
        hero, wide = (-5.12, 1.62, 1.18), 1.7
    elif w == "lights":
        night(0.62)
        a = t0 + 0.10
        on = lambda q: ease(t, q, q + 0.05) * (1 - 0.45 * max(0, 1 - abs(t - q - 0.11) / 0.03))    # noqa: E731
        ou.set(True, 0.0, 0.8, 30), hi.set(True, 0.0, 1.5 * on(a + 0.42), 85 * on(a))
        ba.set(True, 1.6 * on(a))
        sr.set(True, 34)
        if t > a:
            big(nb, 4.06, 0.62, 0.0, face=dict(smile=0.6, lids=1.0))
        F(0, (2.6, -7.5, 1.6), (4.6, 0, 1.4), 1.2, 70, COLD), F(1, (4.9, 0.20, 1.5), (4.06, 0.6, 1.45), 0.3, 7 * on(a), PALE)
        hero, wide = (4.6, 0.0, 1.4), 3.0

    # ================================================================ I did it, and Nobody did it
    elif w in ("think", "then"):
        home(34, 0.45)
        kt.set(True, plates=(), chairs=("mom",), bowl=True)
        green(80, 1.5)
        x_, y_ = -3.72, 2.33
        if w == "think":
            a, b = ease(t, T("ifi1") - 0.12, T("ifi1") + 0.12), ease(t, T("nodid1") - 0.62, T("nodid1") - 0.36)
            j = ease(t, T("nodid1") + 0.35, T("nodid1") + 0.90)
            one_ = lambda s: ((s * (0.195 - 0.140 * j), -0.345 - 0.05 * j, 1.290 - 0.115 * j), (s * -0.05, -0.12, 0.99), (0.0 - s * 0.10, -0.96, -0.05))    # noqa: E731
            k0 = ease(t, T("idid1") - 0.10, T("idid1") + 0.15) * (1 - ease(t, T("idid1") + 0.70, T("idid1") + 1.0))
            chest = ((-0.06, -0.235, 1.09), (0.62, 0.05, 0.40), (0.05, 0.99, -0.05))
            r_ = mix3(mix3(HANG[0], chest, k0), one_(-1), a)
            gz_ = -0.35 * a * (1 - b) + 0.38 * b * (1 - j)
            kid(me, x_, y_, -G2, hands=(r_, mix3(HANG[1], one_(1), b)), signs=("point" if a > 0.4 else "rest", "point" if b > 0.4 else "rest"), hint=(0.60, 0.25, -0.65), head=0.6 * gz_, nod=0.10 * j, tilt=0.06 * S(1.4 * u),
                face=dict(gaze=(0.9 * gz_, -0.15 * j), smile=-0.10, lids=1.0 - blink() - 0.10 * a + 0.22 * j))
            hero, wide = (x_ - 0.12, y_, 1.15), 1.7
        else:
            a = T("then1")
            lv = 0.30 + 0.98 * max(0.0, min(1.0, (t - a - 0.10) / 1.15))
            M.mine(m, lv if t > a + 0.10 else -50.0)
            dw = ease(t, t0 + 0.05, t0 + 0.40)
            upk = ease(t, a + 1.05, a + 1.35)
            wv = 0.03 * S(17 * t) * (1 - upk)
            hd = [((s * (0.265 + 0.03 * dw), -0.170 - 0.03 * dw, 0.905 + 0.05 * dw + s * wv), (s * 0.25, -0.75, -0.55), (-s * 0.30, -0.55, 0.75)) for s in (-1, 1)]
            kid(me, x_, y_, -G2, hands=hd, signs=("open", "open"), hint=(0.70, 0.30, -0.55), nod=0.42 * dw * (1 - upk) + 0.02, face=dict(gaze=(0.0, -0.55 * dw * (1 - upk)), jaw=0.45 * upk + 0.10 * dw, smile=-0.25 * upk, lids=1.05 + 0.15 * upk - 0.1 * dw))
            F(3, (-4.6, 1.5, 0.45), (x_, y_, 0.95), 0.5, 7.0 * ease(t, a + 0.1, a + 1.2), GREEN)
            hero, wide = (x_ - 0.15, y_, 1.0), 1.9
        F(0, (-4.9, 1.35, 1.9), (x_, y_, 1.0), 0.7, 21, PALE), F(1, (-2.2, 2.35, 1.75), (x_, y_, 1.15), 0.5, 26, GREEN)

    # ================================================================ he goes home
    elif w == "left":
        night(0.68)
        M.his(m, 1.0)
        ou.set(True, 0.0, 0.8, 34), hi.set(True)
        sr.set(True, 85)
        x = 2.55 - 1.05 * u
        s = 1.05 * u
        hop = 0.075 * abs(S(PI * s / 0.58))
        q = 0.5 + 0.5 * S(2 * PI * s / 1.16)
        a = -G2 + 0.42
        X = tr((x, -7.18, GZ + 0.034 + hop)) @ rot(a, 4, "Z") @ Matrix.Scale(1.05, 4)
        hd0 = own((((-0.40, -0.10 + 0.08 * q, 1.42 + 0.10 * q), (-0.55, -0.15, 0.80), (0.2, -0.95, 0.1)), None))(X)[0]
        hx = X @ V3((0.30, -0.03 + 0.05 * S(2 * PI * s / 1.16), 0.80))
        for h, cc in zip(nb.g.hands, (((0.05, 0.05, 0.06, 0.08), 0.15), GRIP)):
            h.set(*cc)
        ax = (rot(a, 3, "Z") @ V3((0, -1, 0)))
        hd1 = GO.clench(nb.g.hands[1], hx, ax, dn, 1)
        kw = {k: v for k, v in M.BT.stride(s, 1.0, 1.16, 1.0).items() if k not in ("hands", "hint", "nod", "turn", "tilt")}
        nb.pose(tr((x, -7.18, GZ + 0.034 + hop)) @ rot(a, 4, "Z"), dict(lids=0.35 + 0.65 * abs(S(2.1 * t)), smile=0.9, jaw=0.18 + 0.30 * abs(S(7.5 * t)), gaze=(0, 0.1)), True, hands=(hd0, hd1), hint=(0.75, 0.30, -0.55), tilt=0.10 * S(PI * s / 0.58), nod=-0.08, turn=0.25, **kw)
        su.matrix_world = tr(hx) @ rot(a + G2, 4, "Z") @ rot(0.10 * S(2 * PI * s / 1.16), 4, "Y")
        F(0, (x - 1.6, -10.4, 1.6), (x, -7.2, 0.9), 0.9, 62, WARM)
        hero, wide = (x, -7.3, 0.95), 2.4

    # ================================================================ three plates
    elif w == "plates":
        home(52, 0.36)
        M.mine(m, 50.0)
        dinner()
        mechair(head=0.55 * S(1.5 * u + 0.4), nod=0.12)
        F(0, (TX + 1.2, TY - 1.2, 2.2), (TX, TY, 0.75), 0.9, 26, PALE)
        hero, wide = (TX, TY, 0.80), 3.0
    elif w == "look":
        home(46, 0.45)
        dinner(0.3)
        a = ease(t, t0 + 0.10, t0 + 0.55)
        b = ease(t, T("sit1") - 0.70, T("sit1") - 0.40)
        big(mo, TX, TY + 0.76, 0.0, hands=(((-0.18, -0.40, 0.82), (0.35, -0.90, -0.10), (0.25, 0.05, -0.95)), ((0.22, -0.42, 0.80), (-0.45, -0.88, -0.05), (0.05, 0.05, -0.99))), curl=(((0.9, 1.0, 1.05, 1.1), 0.8), None),
            nod=0.20 * (1 - a) - 0.02, tilt=0.12 * b, turn=0.05 * S(1.3 * u) * b, face=dict(lids=1.0 - blink(0.4), jaw=lips("v2"), smile=-0.05, gaze=(0.10 * S(3.2 * u) * b, -0.35 * (1 - a) + 0.02)), **SEAT)
        F(0, (TX - 0.75, TY - 0.55, 1.95), (TX, TY + 0.70, 1.15), 0.7, 17, PALE)
        hero, wide = (TX, TY + 0.62, 1.18), 1.8
    elif w == "sit":
        home(46, 0.45)
        M.mine(m, 50.0)
        kt.set(True, plates=("mom", "dad", "sis"))
        v = S(17 * t)
        hd = [((s * 0.300, -0.150, 1.40), (s * 0.05 + 0.30 * v, -0.14, 0.98), (-s * 0.05, -0.99, -0.12)) for s in (-1, 1)]
        mechair(hd, signs=("open", "open"), hint=(0.70, 0.25, -0.70), nod=-0.05, tilt=0.05 * v, face=dict(jaw=0.5, smile=0.05, lids=1.15, gaze=(0, 0.1)))
        F(0, (TX + 0.9, TY + 0.55, 2.0), (TX, TY - 0.7, 1.1), 0.7, 20, PALE)
        hero, wide = (TX, TY - 0.62, 1.15), 1.8
    elif w == "dadno":
        home(46, 0.45)
        M.mine(m, 50.0)
        kt.set(True, plates=("mom", "dad", "sis"))
        a = ease(t, t0 - 0.05, t0 + 0.25) * (1 - ease(t, T("dadno1") + 0.55, T("dadno1") + 0.85))
        e = ease(t, T("dadno1") + 0.75, T("dadno1") + 1.05)
        big(da, TX - 1.06, TY, G2, hands=(((-0.17, -0.40, 0.80 + 0.10 * e), (0.35, -0.90, 0.10), (0.25, 0.05, -0.95)), ((0.24, -0.42, 0.785), (-0.45, -0.88, -0.05), (0.05, 0.05, -0.99))), curl=(((0.9, 1.0, 1.05, 1.1), 0.8), None), nod=0.04 + 0.16 * e, turn=-0.42 * a,
            face=dict(jaw=lips("v3") + 0.25 * e * abs(S(12 * t)), smile=0.05, lids=1.0 - blink(1.1), gaze=(-0.35 * a, -0.25 * (1 - a))), **SEAT)
        v = S(15 * t)
        mechair((((-0.20, -0.33, 0.93), (0.25, -0.95, -0.05), (0.1, 0.05, -0.98)), ((0.20, -0.30, 1.36), (0.15 + 0.35 * v, -0.30, 0.92), (0.95, -0.10, 0.1))), signs=("rest", "open"), lean=0.20, hint=(0.60, 0.25, -0.65))
        F(0, (TX + 0.35, TY + 0.85, 1.95), (TX - 1.0, TY, 1.15), 0.7, 18, PALE)
        hero, wide = (TX - 0.98, TY, 1.18), 1.8

    # ================================================================ now I live next door
    elif w == "nextdoor":
        night(0.68)
        M.mine(m, 50.0)
        ou.set(True, 0.0, 0.0, 30), green(62, 1.2, at=(4.4, 2.0, 2.15))
        lk = ease(t, T("live2") - 0.2, T("live2") + 0.3)
        kid(me, 4.06, 0.52, 0.0, hands=(((-0.215, -0.350, 1.29), (-0.05, -0.10, 0.99), (0, -0.99, -0.10)), ((0.215, -0.350, 1.27), (0.05, -0.10, 0.99), (0, -0.99, -0.10))), signs=("open", "open"), hint=(0.75, 0.20, -0.60), head=-0.45 + 0.45 * lk, nod=0.02, face=dict(gaze=(-0.4 * (1 - lk), 0), smile=-0.15, lids=1.02 - blink()))
        F(0, (3.0, -2.5, 1.9), (4.06, 0.4, 1.1), 0.7, 34, PALE)
        hero, wide = (4.06, 0.38, 1.18), 2.2
    elif w == "jump":
        night(0.62)
        M.mine(m, 50.0)
        green(50, 1.2, at=(5.1, 2.4, 2.18))
        stop = T("bed2") + 0.78
        P_ = 0.62
        n = math.floor((stop - t0 + 0.05) / P_)
        e_ = t0 - 0.05 + n * P_
        q = ((t - t0 + 0.05) % P_) / P_
        h = 0.40 * 4 * q * (1 - q) if t < e_ else 0.0
        k = 1.0 if t < e_ else 1 - ease(t, e_, e_ + 0.45)
        sq = 0.10 * max(0.0, 1 - min(q, 1 - q) / 0.14) if t < e_ else 0.0
        a = face_to(6.30, 3.45, cam)
        up_ = [((s * (0.255 + 0.05 * k), -0.06, 0.80 + 0.76 * k + 0.05 * S(PI * q) * k), (s * (0.05 + 0.10 * k), -0.05, -0.98 + 1.97 * k), (-s * 0.1, -0.98 * k, 0.02)) for s in (-1, 1)]
        kid(me, 6.30, 3.45, a + 0.25 * S(2.2 * u) * k, 0.213 + h, hands=up_, signs=("open", "open") if k > 0.5 else ("rest", "rest"), hint=(0.65, 0.30, -0.55), lean=0.6 * sq, head=0.50 * ease(t, e_ + 0.25, e_ + 0.55), nod=0.10 * (1 - k), face=dict(smile=0.95 * k - 0.35 * (1 - k), jaw=0.45 * k, lids=1.0 - 0.35 * k * (1 - 2 * abs(q - 0.5))))
        F(0, (4.7, 1.0, 2.0), (6.2, 3.4, 1.2), 0.8, 30, PALE)
        hero, wide = (6.25, 3.35, 1.25), 2.4
    elif w == "misses":
        night(0.66)
        M.mine(m, 50.0)
        ou.set(True, 0.0, 0.8, 52, (-4.3, 2.4, 2.1)), green(9)
        m["_shade"].default_value = 1.6
        kt.set(True, plates=(), chairs=("mom", "sis", "me"), bowl=True)
        kid(me, 3.20, 2.50, -G2, hands=(HANG[0], ((0.225, -0.335, 1.33), (0.10, -0.08, 0.99), (0.0, -0.99, -0.08))), signs=("rest", "open"), hint=(0.65, 0.25, -0.65), head=0.12, nod=0.03, tilt=0.05 * ease(t, T("misses1"), T("misses1") + 0.8))
        a = ease(t, T("misses1") + 0.55, T("misses1") + 1.0)
        c = 5.2 * t
        d0 = V3((-3.24, 2.30, 1.02))
        X = big(mo, -3.70, 2.33, G2, hands=(((-0.02 + 0.045 * C(c), -0.44 + 0.0, 1.05 + 0.045 * S(c)), (0.55, -0.80, 0.20), (0.55, 0.80, -0.1)), ((0.155, -0.40, 0.985), (-0.45, -0.80, 0.35), (-0.40, 0.30, 0.85))), nod=0.26 * (1 - a) - 0.02 * a, tilt=0.08 * a, face=dict(smile=-0.18, gaze=(0, -0.3 * (1 - a)), lids=1 - blink(0.4)))
        ea["dish"].matrix_world = X @ tr((0.055, -0.505, 1.045)) @ rot(G2 - 0.35, 4, "X") @ Matrix.Scale(0.95, 4)
        F(0, (-2.95, 1.9, 2.0), (-3.68, 2.33, 1.45), 0.4, 13, WARM), F(1, (4.9, 3.2, 1.9), (3.2, 2.6, 1.1), 0.6, 9, PALE)
        hero, wide = (-2.6, 2.34, 1.4), 1.6
    elif w == "every":
        night(0.66)
        M.mine(m, 50.0)
        o = 1 - ease(t, T("every1") + 0.18, T("every1") + 0.24)
        o2 = 1 - ease(t, T("every1") + 0.62, T("every1") + 0.68)
        ou.set(True, 0.0, 0.9 * o2, 46 * o), hi.set(True, 0.0, 0.0, 30, (4.3, 1.9, 2.1))
        ba.set(True, 1.6)
        sr.set(True, 0.0)
        kid(me, 4.06, 0.52, 0.0, hands=(((-0.215, -0.350, 1.29), (-0.05, -0.10, 0.99), (0, -0.99, -0.10)), HANG[1]), signs=("open", "rest"), hint=(0.75, 0.20, -0.60), head=-0.5, nod=0.05)
        F(0, (0.0, -13.0, 5.0), (0.0, 0, 1.6), 3.0, 150, COLD)
        hero, wide = (3.0, 0.0, 1.5), 3.4

    # ================================================================ the same trick, only backwards
    elif w in ("gotit", "p_back"):
        night(0.62)
        M.mine(m, 50.0)
        green(34 if w == "gotit" else 10, 1.2, at=(5.4, 2.0, 2.18))
        b = ba.cr + V3((0, 0, ba.top))
        if w == "gotit":
            a = T("gotit1")
            k = ease(t, a - 0.05, a + 0.20)
            jr.set(tr(b) @ rot(0.52, 4, "Z"), "shut", 0.90, 0.0)
            kid(me, 4.02, 3.40, face_to(4.02, 3.40, (3.32, 3.62)) + 0.35 * k, hands=(HANG[0], mix3(HANG[1], ((0.255, -0.290, 1.27), (0.06, -0.12, 0.99), (-0.10, -0.96, -0.05)), k)), signs=("rest", "point" if k > 0.4 else "rest"),
                hint=(0.60, 0.25, -0.65), lean=0.16 * (1 - k), head=0.25 * k, nod=0.20 - 0.22 * k, face=dict(gaze=(0.10, -0.25 * (1 - k)), lids=0.92 + 0.24 * k - blink(), smile=-0.10 + 0.75 * k, jaw=0.22 * k))
            F(0, (3.3, 1.9, 1.9), (4.0, 3.3, 1.1), 0.7, 22, PALE)
            hero, wide = (3.98, 3.28, 1.16), 1.7
        else:
            k = u / (t1 - t0)
            jr.set(tr(b) @ rot(0.52, 4, "Z"), "shut", 0.80 - 0.80 * k, 3.0 - u)
            F(0, (3.05, 2.45, 1.45), (3.4, 3.55, 0.82), 0.5, 8.0, PALE), F(1, (4.3, 2.9, 1.0), (3.4, 3.55, 0.82), 0.4, 2.2, GREEN)
            hero, wide = (3.40, 3.49, 0.82), 1.0
    elif w == "ran":
        night(0.68)
        M.mine(m, 50.0)
        ou.set(True, 0.0, 0.8, 36), hi.set(True, 0.0, 1.2, 44)
        sr.set(True, 85)
        ba.set(True, 1.6)
        x = 1.75 - 3.4 * u
        s = 3.4 * u
        ph = S(2 * PI * s / 1.24)
        kid(me, x, -7.22, -G2, GZ + 0.036 + 0.05 * abs(C(2 * PI * s / 1.24)), hands=[((sd * 0.225, -0.10 - 0.15 * ph * sd, 0.98 + 0.10 * ph * sd), (-sd * 0.15, -0.75, 0.55), (-sd * 0.95, 0.05, 0.1)) for sd in (-1, 1)], signs=("fist", "fist"), hint=(0.18, 0.80, -0.55), step=s, lean=0.16, head=0.25, face=dict(smile=0.4, jaw=0.35, lids=1.05))
        F(0, (x - 1.2, -10.2, 1.4), (x, -7.2, 0.5), 0.9, 48, PALE)
        hero, wide = (x, -7.3, 0.6), 2.6

    # ================================================================ who's there
    elif w == "whos":
        night(0.66)
        M.mine(m, 50.0)
        ou.set(True, 0.0, 0.8, 40), hi.set(True, 0.0, 0.0, 30)
        kn = [T("knock2") + 0.17 * i for i in range(3)]
        p = max(max(0.0, 1 - abs(t - q) / 0.085) for q in kn)
        b = ease(t, kn[-1] + 0.15, kn[-1] + 0.55)
        up_ = ease(t, T("whos1") + 0.05, T("whos1") + 0.35)
        r_ = mix3(((-0.110, -0.245 - 0.075 * p, 1.255), (0.02, -0.55, 0.83), (0.10, -0.80, -0.55)), HANG[0], b)
        kid(me, -6.46, -0.315 - 0.10 * b, PI, 0.026, hands=(r_, HANG[1]), signs=("fist" if b < 0.5 else "rest", "rest"), hint=(0.60, 0.25, -0.65), nod=-0.05 - 0.16 * up_, tilt=-0.05 * up_)
        F(0, (-6.48, -0.75, 2.30), (-6.46, -0.10, 1.0), 0.25, 13, WARM), F(1, (-4.6, -2.6, 1.7), (-6.4, -0.3, 0.9), 0.7, 26, PALE)
        hero, wide = (-6.44, -0.30, 1.05), 2.0
    elif w == "me":
        night(0.62)
        ou.set(True, 0.0, 0.8, 40), hi.set(True, 0.0, 0.0, 30)
        a = T("broke2")
        M.mine(m, 50.0 if t < a - 0.30 else 1.15 - 1.75 * max(0.0, min(1.0, (t - a + 0.30) / 1.05)))
        k = ease(t, T("me1") - 0.12, T("me1") + 0.25)
        q = ease(t, a - 0.45, a - 0.05)
        c = V3((0, -0.300 - 0.03 * q, 0.95 + 0.10 * q))
        hd = [((s * 0.066, c.y + 0.090, c.z - 0.030), (-s * 0.30, -0.90, 0.22), (-s * 0.42, 0.20, 0.88)) for s in (-1, 1)]
        X = kid(me, -6.46, -0.93, PI, -0.154, hands=hd, signs=("hang", "hang"), hint=(0.78, 0.28, -0.48), nod=-0.05 + 0.18 * q * (1 - ease(t, a + 0.35, a + 0.65)) - 0.12 * k * (1 - q), face=dict(jaw=lips("g2"), smile=-0.35 + 0.15 * ease(t, a + 0.7, a + 1.0), gaze=(0, 0.30 - 0.6 * q * (1 - ease(t, a + 0.35, a + 0.65))), lids=1.06 - blink()))
        L = []
        for i in range(cu.n):
            an = 2.399 * i
            r = 0.011 * math.sqrt(i) * 1.5
            at = X @ (c + V3((r * C(an) * 1.25, r * S(an) * 0.9, 0.012 + 0.0065 * i)))
            L.append(lie((i, at), (0, -1), 0, 2) if i % 3 else tr(at) @ rot(0.9 * i, 4, "Z") @ rot(1.1 + 0.2 * i, 4, "X"))
        cu.lay(L)
        F(0, (-6.0, -0.10, 2.0), (-6.46, -0.95, 0.75), 0.4, 11, WARM), F(1, (-7.3, -0.4, 0.9), (-6.46, -0.9, 0.8), 0.5, 5, PALE)
        hero, wide = tuple((X @ V3((0, -0.20, 1.20))).lerp(X @ c, 0.35)), 1.5
    elif w == "there":
        op = ease(t, t0 + 0.02, t0 + 0.42)
        night(0.60)
        ou.set(True, 1.75 * op, 0.8, 70, (-6.0, 1.8, 2.05)), hi.set(True)
        kt.set(True, plates=(), chairs=("mom", "sis"))
        m["_shade"].default_value = 1.6
        cr = ease(t, t0 + 0.30, t0 + 0.75)
        run = max(0.0, min(1.0, (t - T("youare1") - 0.55) / 0.55))
        s = 0.62 * run
        y = -0.93 + s
        z = -0.154 + 0.18 * ease(y, -0.78, -0.55)
        hug = ease(t, T("youare1") + 0.45, T("youare1") + 0.80)
        arms = [((s_ * (0.40 - 0.16 * hug), -0.33 - 0.06 * hug, 1.22 - 0.02 * hug), (s_ * (0.35 - 0.95 * hug), -0.88, 0.15), (-s_ * 0.55, -0.45, 0.65)) for s_ in (-1, 1)]
        arms = [mix3(BIGH[i], arms[i], cr) for i in (0, 1)]
        big(da, -6.46, 0.52, 0.0, 0.0, hands=arms, curl=(((0.10, 0.10, 0.12, 0.15), 0.15),) * 2, drop=0.40 * cr, lean=0.24 * cr, feet=((-0.13, 0.02 - 0.20 * cr, 0, 0), (0.13, 0.03, 0, 0)), nod=0.10 - 0.25 * cr, hint=(0.75, 0.20, -0.60), face=dict(jaw=lips("v5"), smile=0.90, lids=1.05 - blink(1.1)))
        up_ = ease(t, T("youare1") + 0.45, T("youare1") + 0.80)
        hd = [mix3(HANG[i], ((s_ * 0.25, -0.26, 1.33), (s_ * 0.08, -0.85, 0.50), (-s_ * 0.5, -0.4, 0.5)), up_) for i, s_ in ((0, -1), (1, 1))]
        kid(me, -6.46, y, PI, z, hands=hd, signs=("open", "open"), hint=(0.65, 0.25, -0.60), step=s, nod=-0.10)
        F(0, (-4.7, -2.6, 1.8), (-6.4, -0.2, 1.0), 0.7, 26, PALE), F(1, (-6.46, -0.9, 2.3), (-6.46, 0.5, 1.2), 0.35, 11, WARM)
        hero, wide = (-6.46, 0.40, 1.15), 2.4

    # ================================================================ empty, really empty
    elif w == "empty":
        day(0.18)
        sr.set(True, 0.0, True, False)
        re.matrix_world = tr((4.25, -5.15, GZ)) @ rot(-0.12, 4, "Z") @ rot(0.03, 4, "Y")
        F(0, (3.3, -8.6, 1.7), (4.3, -5.2, 0.6), 0.9, 30, PALE)
        hero, wide = (4.25, -5.2, 0.66), 2.0
    elif w == "card":
        home(20, 0.36, dark=False)
        cd.matrix_world = tr((TX - 0.02, TY - 0.30, 0.7505)) @ rot(0.05, 4, "Z") @ Matrix.Scale(1.42, 4)
        kt.set(True, plates=(), chairs=("mom", "sis"), bowl=True)
        F(0, (TX - 0.9, TY - 0.9, 1.9), (TX, TY - 0.3, 0.75), 0.6, 15, PALE)
        hero, wide = (TX, TY - 0.30, 0.75), 1.0

    # ================================================================ and now she
    elif w in ("sister", "who"):
        home(44, 0.45)
        kt.set(True, plates=(), chairs=("mom", "sis"), bowl=True)
        P0 = V3((-4.78, 1.10, 0.012))
        L = []
        for i in range(lc.n):
            an = 2.399 * i + 1.0
            r = 0.075 + 0.036 * i
            c = lc.home[i].translation
            o = V3((c.x, c.y, 0)).normalized()
            q1 = o.rotation_difference(V3((0, 0, 1))).to_matrix().to_4x4()
            L.append(tr((P0.x + r * C(an), P0.y + 0.8 * r * S(an), 0.050 if i % 2 else 0.036)) @ rot(1.7 * i, 4, "Z") @ rot(0.25 * S(3 * i), 4, "X") @ q1)
        lc.lay(L)
        ls.matrix_world = tr((-5.22, 1.02, 0.170)) @ rot(0.6, 4, "Z") @ rot(G2 + 0.50, 4, "X") @ tr((0, 0, -0.10))
        behind = (((-0.085, 0.175, 0.92), (0.80, 0.25, -0.50), (0.1, 0.95, 0.2)), ((0.085, 0.175, 0.88), (-0.80, 0.25, -0.50), (-0.1, 0.95, 0.2)))
        if w == "sister":
            a = T("lamp1")
            x_, y_ = -4.66, 0.62
            k = ease(t, a - 0.12, a + 0.15)
            kid(si, x_, y_, face_to(x_, y_, cam), hands=behind, hint=(0.80, 0.55, -0.35), head=0.10 * S(2.6 * u), nod=0.24 - 0.26 * k, tilt=0.10 * k, face=dict(gaze=(0.0, -0.45 + 0.55 * k), smile=-0.15 + 0.65 * k, lids=1.0 + 0.10 * k - blink(1.3)))
            F(0, (-6.0, 0.9, 1.9), (-4.7, 0.8, 0.5), 0.7, 22, PALE)
            hero, wide = (x_ - 0.08, y_ + 0.08, 0.85), 2.2
        else:
            big(mo, -5.46, 1.72, face_to(-5.46, 1.72, (-4.85, 0.6)), hands=(HIPS[0], HIPS[1]), hint=(0.92, -0.30, -0.25), nod=0.20, tilt=0.04, face=dict(jaw=lips("v6"), smile=-0.35, gaze=(0, -0.25), lids=1 - blink(0.4)))
            k = ease(t, T("who2") + 0.62, T("who2") + 0.86)
            x_, y_ = -5.02, 0.70
            kid(si, x_, y_, 2.30 - 0.85 * k, hands=behind, hint=(0.80, 0.55, -0.35), head=0.95 - 1.25 * k, nod=-0.16 + 0.10 * k, face=dict(gaze=(0.4 - 0.75 * k, 0.15), smile=-0.10 + 0.55 * k, jaw=0.45 * ease(t, T("who2") + 0.92, T("who2") + 1.06), lids=1.10 - blink(1.3)))
            F(0, (-4.3, 1.0, 2.1), (-5.6, 1.7, 1.4), 0.6, 18, PALE), F(1, (-3.9, 0.9, 1.3), (-4.95, 0.72, 0.85), 0.5, 7, WARM)
            hero, wide = (-5.45, 1.35, 1.15), 2.8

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
    import belfry as BF
    import ithaka as M
    q = st.got
    mesh = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    tree = lambda e: mesh(M.fam(e))    # noqa: E731
    return dict(me=mesh(q["me"].objs()), sis=mesh(q["sis"].objs()), nob=mesh(q["nob"].objs()), dad=mesh(q["dad"].objs()), mom=mesh(BF.objs_(q["mom"])), jar=tree(q["jar"].root), cup=q["cup"].ob, lamp=q["lamp"][0].ob + tree(q["lamp"][1]), trp=tree(q["trp"]),
                suit=tree(q["suit"]), card=tree(q["card"]), fork=[o for e in q["fork"] for o in tree(e)], left=[o for e in q["eaten"].values() for o in tree(e)], rent=tree(q["rent"]), chairs=[o for e in q["kit"].ch.values() for o in tree(e)]), \
        ("fill", "it_lamp", "it_post", "it_gr")

CAPS = [("long1-0.10", "o5-0.35", 1640), ("e2-0.20", "looked1-0.50", 1640), ("bed2-1.64", "misses1-0.60", 1640), ("sister1-0.85", "v6-0.15", 380)]
RIDE, STILL = [], []
BLACK = []
PAIRS = [("me", "jar"), ("me", "cup"), ("me", "trp"), ("me", "nob"), ("me", "dad"), ("nob", "jar"), ("nob", "suit"), ("nob", "fork"), ("sis", "lamp"), ("mom", "lamp"), ("mom", "sis"), ("me", "chairs"), ("trp", "cup")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.4, fadein=0.01, **k):
    """A gut lyre and a horn that leaves the last note out, bars 0..9 of 1.52 s."""
    return ("tune110", at, to, vol, dict(loop=False, start=0.02 + 1.52 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.6, fadein=0.05, **k):
    """The empty house hums, bars 0..3 of 3.8 s."""
    return ("low110", at, to, vol, dict(loop=False, start=0.02 + 3.8 * bar, fade=fade, fadein=fadein, **k))


AIR = lambda n, a, b, v, start=0.0, **k: (n, a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MIX = [
    # he waves
    AIR("room110", "0", "a2-0.20", 0.16), tune("0", "b1-0.20", 0.22, 0, 0.3), one("pop110", "waved1-0.33", 0.75, 0.50), AIR("day110", "a2-0.20", "o1-0.30", 0.22), one("sign110", "a2-0.10", 1.8, 0.24),
    # the trumpet
    one("horn110", "b1+0.18", 2.5, 0.50, 0.0, fade=0.3), one("claps110", "claps1+0.115", 1.75, 0.56, 0.0, fade=0.1),
    # the birthday
    tune("b2-0.20", "o1-0.30", 0.18, 4, 0.4), one("chair110", "birth1+0.25", 1.3, 0.34), one("cake110", "three1-0.18", 1.55, 0.40),
    # the jar
    AIR("day110", "o1-0.30", "long1-0.10", 0.18, 4.0), one("turn110", "told1+0.03", 1.95, 0.52), AIR("cave110", "long1-0.10", "o5-0.35", 0.26), one("wake110", "long1-0.16", 1.55, 0.44), low("long1+0.10", "asked1-0.40", 0.24, 0, 0.4),
    one("who110", "asked1-0.30", 0.85, 0.50), one("wheel110", "o2-0.12", 1.6, 0.48), tune("o2-0.20", "yelled1-0.38", 0.18, 6, 0.10), one("yell110", "yelled1-0.27", 1.05, 0.66), one("heads110", "others1+0.10", 1.45, 0.52),
    one("snore110", "o3-0.10", 1.85, 0.44, 0.0, fade=0.3), tune("o4-0.22", "knock1-0.02", 0.20, 0, 0.2), one("ship110", "o4-0.18", 2.2, 0.44, 0.0, fade=0.3), one("knockc110", "0+36.68", 1.35, 0.60), low("knock1+0.95", "o5-0.30", 0.22, 1, 0.3), one("shut110", "0+40.00", 1.25, 0.80, 0.0, fade=0.3),
    # somebody has to take it
    AIR("day110", "o5-0.35", "d1-0.25", 0.18, 7.0), low("o5+0.10", "d1-0.25", 0.26, 2, 0.4),
    # the cup
    AIR("room110", "d1-0.25", "nobody1+0.85", 0.17, 2.0), one("smash110", "broke1-0.58", 2.35, 1.00), one("dadstep110", "v1-0.28", 1.25, 0.46), low("d2-0.20", "nobody1+0.80", 0.16, 3, 0.2),
    one("lit110", "nobody1+0.90", 1.95, 0.70), AIR("night110", "nobody1+0.85", "d3-0.10", 0.22),
    # I did it, and Nobody did it
    AIR("room110", "d3-0.10", "e1-0.20", 0.15, 5.0), low("d3+0.40", "then1-0.30", 0.22, 0, 0.3), one("one110", "ifi1-0.10", 0.85, 0.40), one("two110", "nodid1-0.55", 0.85, 0.40), one("green110", "then1-0.28", 2.35, 0.86, 0.0, fade=0.4),
    # he goes home
    AIR("night110", "e1-0.20", "e2-0.20", 0.24, 3.0), one("sailor110", "e1-0.18", 2.65, 0.46, 0.0, fade=0.3),
    # three plates
    AIR("room110", "e2-0.20", "f1-0.20", 0.18, 1.0), AIR("dinner110", "e2-0.18", "looked1-0.35", 0.30), low("e2-0.10", "looked1+0.30", 0.22, 0, 0.5), low("v2-0.20", "f1-0.25", 0.18, 2, 0.4), AIR("dinner110", "dadno1+0.72", "f1-0.20", 0.30, 0.9),
    # next door
    AIR("night110", "f1-0.20", "bed2-1.64", 0.20, 6.0), AIR("empty110", "bed2-1.64", "misses1-0.62", 0.24), tune("f1-0.15", "bed2+0.24", 0.24, 0, 0.12), *[one("bounce110", f"0+{q}", 0.60, 0.56, 0.0, fade=0.05) for q in (74.95, 75.57, 76.19)],
    AIR("empty110", "misses1-0.62", "every1-0.45", 0.18, 4.0), AIR("wash110", "misses1-0.55", "every1-0.45", 0.20), low("misses1-0.50", "g1-0.20", 0.26, 3, 0.4), AIR("night110", "every1-0.45", "g1-0.20", 0.22, 8.0), one("off110", "every1+0.13", 1.15, 0.52),
    # only backwards
    AIR("empty110", "g1-0.20", "ran1-0.55", 0.20, 2.0), one("got110", "gotit1-0.06", 1.25, 0.54), tune("gotit1+0.10", "knock2-0.18", 0.20, 5, 0.12), one("back110", "backw1-0.68", 1.65, 0.50, 0.0, fade=0.15),
    AIR("night110", "ran1-0.55", "v5-0.15", 0.22, 1.0), AIR("run110", "ran1-0.50", "knock2-0.20", 0.40, 0.0, rate=1.7), one("door110", "knock2-0.02", 0.95, 0.86),
    # it's me
    low("v4-0.05", "broke2-0.30", 0.14, 0, 0.3), one("red110", "broke2-0.28", 1.65, 0.66, 0.0, fade=0.35), AIR("room110", "v5-0.15", "h1-0.25", 0.18, 3.0), one("home110", "v5-0.17", 1.95, 0.62, 0.0, fade=0.4),
    # really empty; and now she
    AIR("day110", "h1-0.25", "really1-0.15", 0.20, 9.0), tune("end-7.600", "end", 0.20, 5, 0.03, 0.05), one("sign110", "h1-0.10", 1.8, 0.24), one("card110", "really1-0.13", 0.85, 0.44), AIR("room110", "really1-0.15", "end", 0.16, 6.0), one("lampb110", "sister1-0.80", 2.15, 0.44),
]
SOUND = dict(drone=[("0", 0.0), ("long1", 0.04), ("o5", 0.06), ("d1", 0.0), ("nobody1+0.9", 0.07), ("e1", 0.03), ("e2", 0.06), ("f1", 0.05), ("bed2+0.8", 0.07), ("g1", 0.0), ("v4", 0.04), ("broke2", 0.0)],
             booms=[("0+30.30", 0.22), ("nobody1+0.93", 0.20), ("then1+0.10", 0.22), ("sit1+0.12", 0.12), ("bed2+0.78", 0.10)], heart=[], sting=[])
EP = dict(
    slug="nobody", look="kaki", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[], still=STILL,
    gap=0.55,
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="Nobody lives in the house next door. ... He waved at me this morning.", pre=0.30, post=0.35, marks={"lives1": "lives", "house1": "house", "next1": "door", "waved1": "waved"}),
        dict(id="a2", text="That's his name.", post=0.55, marks={"name1": "name"}),
        dict(id="b1", text="Nobody likes my trumpet. ... He claps.", post=0.45, marks={"likes1": "likes", "trump1": "trumpet", "claps1": "claps"}),
        dict(id="b2", text="Nobody came to my birthday. ... He had three pieces of cake.", post=0.60, marks={"came1": "came", "birth1": "birthday", "three1": "three", "cake1": "cake"}),
        dict(id="o1", text="He told me how he got that name. A long time ago, he was stuck in a cave, with a giant. And the giant asked him who he was.", post=0.25,
             marks={"told1": "told", "long1": "long", "cave1": "cave", "giant1": "giant", "asked1": "asked"}),
        dict(id="n1", voice="nob110", text="Nobody.", post=0.40, marks={"said1": "Nobody"}),
        dict(id="o2", text="So when all the giant's cheese was gone, and he yelled, and the other giants came running, and asked him who took it,", post=0.20,
             marks={"cheese1": "cheese", "yelled1": "yelled", "others1": "other", "took1": "took"}),
        dict(id="n2", voice="gia110", text="NOBODY!", post=0.35, marks={"roar1": "NOBODY"}),
        dict(id="o3", text="they went back to bed.", post=0.55, marks={"bed1": "bed"}),
        dict(id="o4", text="Best trick in the world. ... But then he got home. And he knocked. And they asked him who was there.", post=0.40,
             marks={"trick1": "trick", "home1": "home", "knock1": "knocked", "there1": "there"}),
        dict(id="n3", voice="nob110", text="Nobody.", post=1.25, marks={"said2": "Nobody"}),
        dict(id="o5", text="He says you can't give a name like that back. Somebody has to take it.", post=0.60, marks={"back1": "back", "somebody1": "Somebody", "take1": "take"}),
        dict(id="d1", text="Then, last week, I broke my dad's favorite cup.", post=0.40, marks={"broke1": "broke", "cup1": "cup"}),
        dict(id="v1", voice="dad110", text="Who did this?", post=0.35, marks={"who1": "Who"}),
        dict(id="d2", text="And I said, ... Nobody.", post=1.00, marks={"isaid1": "said", "nobody1": "Nobody"}),
        dict(id="d3", text="But I did it. So if I did it, and Nobody did it, ... then", post=1.00, marks={"idid1": "did", "ifi1": "did@2", "nodid1": "Nobody", "then1": "then"}),
        dict(id="e1", text="He left that same night. ... He was singing.", post=0.50, marks={"left1": "left", "sing1": "singing"}),
        dict(id="e2", text="And at dinner, there were only three plates. My mom looked right at me, and said,", post=0.25, marks={"dinner1": "dinner", "plates1": "plates", "looked1": "looked"}),
        dict(id="v2", voice="mom110", text="Is somebody sitting there?", post=0.35, marks={"sit1": "sitting"}),
        dict(id="v3", voice="dad110", text="Nobody.", post=0.80, marks={"dadno1": "Nobody"}),
        dict(id="f1", text="So now I live next door. Nobody tells me when to go to bed. ... Nobody misses my mom. ... Every night.", post=0.80,
             marks={"live2": "live", "bed2": "bed", "misses1": "misses", "every1": "Every"}),
        dict(id="g1", text="And then I got it. It's the same trick, only backwards. So I ran home, and I knocked.", post=0.30, marks={"gotit1": "got", "backw1": "backwards", "ran1": "ran", "knock2": "knocked"}),
        dict(id="v4", voice="dad110", text="Who's there?", post=0.30, marks={"whos1": "Who's"}),
        dict(id="g2", text="It's me. ... I broke the cup.", post=0.40, marks={"me1": "me", "broke2": "broke"}),
        dict(id="v5", voice="dad110", text="There you are!", post=0.70, marks={"youare1": "There"}),
        dict(id="h1", text="So now the house next door is empty. Really empty. ... But my little sister just broke the lamp.", post=0.35,
             marks={"empty1": "empty", "really1": "Really", "sister1": "sister", "lamp1": "lamp"}),
        dict(id="v6", voice="mom110", text="Who did this?", post=0.10, marks={"who2": "Who"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
