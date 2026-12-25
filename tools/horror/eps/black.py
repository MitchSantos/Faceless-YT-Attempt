"""Nightmare Minutes EP59, decision: If It Asks You a Question, Say the Word BLACK (after the Karakoncolos of Turkey). No gore.
Folklore (docs/horror/SLATE.md, story 59): in the hardest weeks of winter it stands on corners and asks ordinary questions; every answer needs the word black in it,
or it strikes with its wool comb. The tea carrier, the snowmen, the handful of snow and the voice behind the door are ours.
It has no face: two glints behind frozen fleece. The night is blue and grey, only tea is red. The last question is for whoever is watching."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

TX, FX = 60.0, 100.0                                            # inside the tea house, in front of it (zemheri.py)
K1, K2 = (0.72, 9.0), (-0.45, 23.35)                            # where it stands
MEN = dict(taxi=(-1.25, 14.2, 0.45), baker=(1.25, 15.9, -0.40), guard=(-1.20, 17.7, 0.50), taxi2=(1.32, 19.3, -0.55), baker2=(-1.34, 20.0, 0.30))


def look(p, q, ln, *cut, roll=0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def P(x, y, z):
    """A place in the street, z over the snow (the street goes downhill)."""
    return (x, y, z - 0.045 * y)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            u = ease(t, a, b)
            return tuple(x + (y - x) * u for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * u
    return keys[-1][1]


SHOTS = (("0", "a2-0.15", "hook"), ("a2-0.15", "b1-0.15", "eyes"), ("b1-0.15", "b2-0.15", "walk"), ("b2-0.15", "b3-0.20", "last"), ("b3-0.20", "b4-0.15", "glass"), ("b4-0.15", "take-0.15", "cold"), ("take-0.15", "b5-0.10", "coat"),
         ("b5-0.10", "u3-0.12", "cups"), ("u3-0.12", "b6-0.20", "rule"), ("b6-0.20", "year+0.45", "men"), ("year+0.45", "nokids-0.12", "hand"), ("nokids-0.12", "k0-0.75", "face"), ("k0-0.75", "w1", "ask1"), ("w1", "rw1", "comb"), ("rw1", "d1-0.15", "ask1"),
         ("d1-0.15", "lets-0.15", "think"), ("lets-0.15", "d3-0.20", "pass"), ("d3-0.20", "d4-0.15", "back"), ("d4-0.15", "k1-0.30", "again"), ("k1-0.30", "k2-0.30", "lean"), ("k2-0.30", "w2", "ask2"), ("w2", "rw2", "white"), ("rw2", "e1-0.15", "ask2"),
         ("e1-0.15", "gone-0.15", "close"), ("gone-0.15", "f1-0.20", "empty"), ("f1-0.20", "u4-0.20", "run"), ("u4-0.20", "f3-0.10", "door"), ("f3-0.10", "u5_e+1.35", "pane"), ("u5_e+1.35", "end+9", "dawn"))
STREET = ("hook", "eyes", "walk", "last", "men", "hand", "face", "ask1", "comb", "think", "pass", "back", "again", "lean", "ask2", "white", "close", "empty", "dawn")
MINE = ("hook", "walk", "pass", "back", "again", "lean")        # where my hand carries the tray through the picture


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import zemheri as M
    import birch as BI
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 1200
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    nt.links.new(mx.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.street, st.tea, st.front = M.Street(m), M.Tea(m), M.Front(m)
    st.k, st.comb, st.tray, st.u, st.frost = M.Kara(m), M.Comb(m), M.Tray(m), M.Usta(m), M.Frost(m)
    st.men = {}
    for i, (n, (x, y, a)) in enumerate(MEN.items()):
        f = st.men[n] = M.Frozen(m, n.rstrip("2"), 3 + 8 * i)
        f.M = M.tr((x, y, M.h(x, y) - 0.03)) @ M.rot(a, 4, "Z")
    st.men["tea"] = M.Frozen(m, "tea", 31)
    st.my = M.myhand("bmy", m, 1)
    st.got = M.myhand("bgo", m, 1)
    st.lump = M.handful(m)
    st.crumb = M.E.Specks("bk_crumb", 260, m["snowk"], 0.0040, 4, 0.8)
    st.snow = M.CN.Snow(1000, 6)
    st.rk = [M.rakes(m, -0.55, 22.1, 3, 0.15), M.rakes(m, FX - 0.95, -0.95, 3, 0.1, 0.8, 0.045)]
    st.heap = M.heap("bk_heap", m, None, (-0.10, 21.55, M.h(-0.10, 21.55) - 0.005), (0.10, 0.09, 0.05), 3)
    st.shade = M.Shape()                                        # somebody behind the steamed glass
    st.glint = [M.HU.halo(f"bk_glint{k}", (0.45, 0.75, 1.0)) for k in range(2)]
    st.says = BI.words(EP["slug"], ("k0", "k1", "k2", "g1", "g2"))
    st.talks = BI.words(EP["slug"], ("u1", "u2", "u3"))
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


def animate(st, f):
    import bpy
    import birch as BI
    import zemheri as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    M4 = f["cam"]
    CM, cam = M4.to_3x3(), tuple(M4.translation)
    L = lambda x, y, z: M4 @ V3((x, y, z))                      # noqa: E731
    Dv = lambda x, y, z: CM @ V3((x, y, z))                     # noqa: E731
    k, m = st.k, st.m
    ice, pale = (0.60, 0.78, 1.0), (0.72, 0.86, 1.0)
    out = w in STREET
    # ------------------------------------------------ light
    st.sky((0.070, 0.100, 0.135), (0.018, 0.030, 0.046), 1.0), BI.mist((0.060, 0.088, 0.120))
    d, en, hue, exp, amb = (0.35, 0.30, -0.85), 0.45, (0.58, 0.72, 1.0), 1.05, 2.2
    if w == "dawn":
        st.sky((0.34, 0.42, 0.50), (0.17, 0.25, 0.35), 1.0), BI.mist((0.25, 0.32, 0.39))
        en, hue, exp, amb = 0.7, (0.80, 0.90, 1.0), 0.62, 1.6
    elif not out and w not in ("run", "door", "pane"):
        en, exp, amb = 0.0, 0.42, 1.0
    st.amb.default_value = amb
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = en, hue, 0.06
    st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = exp
    for q in range(4):
        fill(st, q, (0, 0, -300), (0, 0, -301), 1.0, 0.0, (1, 1, 1))
    # ------------------------------------------------ everything away, then what this shot needs
    k.hide(), st.comb.set(), st.tray.set(), st.u.hide(), st.frost.set(), st.my.place(), st.got.place(), st.shade.set(), st.crumb.set(None)
    st.lump.matrix_world = M.FAR
    for g in st.glint:
        g((0, 0, -300), cam, 1, 0)
    for q in st.rk:
        q.location.z = -500
    st.heap.location.z = -500
    on2 = 1.0
    if w == "again":                                            # the lamp comes on, and there it is
        a = T("there") - 0.10
        on2 = 0.0 if t < a else max(0.0, min(1.0, ease(t, a, a + 0.10) - 0.75 * ease(t, a + 0.16, a + 0.26) + 0.75 * ease(t, a + 0.34, a + 0.50)))
    st.street.set(out, cam, 0.0 if w == "dawn" else 1.0, 0.0 if w == "dawn" else on2)
    st.tea.set(w in ("glass", "cold", "coat", "cups", "rule"), t, cam)
    st.front.set(w in ("run", "door", "pane"), 0, 0, 0, cam)
    for n, q in st.men.items():
        q.set(q.M if out and n != "tea" else None)
    m["teaW"].default_value = 0.42
    if out:
        st.snow.set(t, cam, (0.35, -0.25, -0.75 if w == "dawn" else -1.05), (8.0, 10.0, 7.0), 0.9)
    elif w in ("run", "door", "pane"):
        st.snow.set(t, cam, (0.25, 0.05, -1.05), (8.0, 10.0, 7.0), 0.7 if w == "run" else 9.0)
    else:
        st.snow.set(t)
    talk = BI.talk(st.says, t)
    blink = 1 - max(0.0, 1 - abs((t % 4.7) - 2.6) / 0.10)
    eyes = (0.86 + 0.40 * talk) * blink

    def it(x, y, lean=0.22, a=None, at=None, hands=(None, None), tilt=0.0, nod=0.0, z=0.0, turn=None, **kw):
        """It stands at x, y and looks at `at` (the camera if nothing is said): the body turns by a, the head does the rest."""
        c = V3(at or cam)
        full = math.atan2(c.x - x, -(c.y - y))
        a = full if a is None else a
        X = tr((x, y, M.h(x, y) - 0.02 + z)) @ rot(a, 4, "Z")
        tu = max(-1.15, min(1.15, math.remainder(full - a, 2 * PI))) if turn is None else turn
        hs = [h_(X) if callable(h_) else h_ for h_ in hands]
        k.pose(X, t, lean=lean, turn=tu, nod=nod, tilt=tilt, hands=hs, cam=cam, **dict(dict(eyes=eyes), **kw))
        return X

    def rake(at, up=(0.25, -0.20, 0.94), teeth=(0, -1, 0)):
        """The comb in its right paw (on the left in the picture); at and up in its own space. Returns what pose() wants for that paw."""
        def f_(X):
            R = X.to_3x3()
            g, A, tt = X @ V3(at), (R @ V3(up)).normalized(), R @ V3(teeth)
            return comb(g, A, tt)
        return f_

    def comb(g, A, tt):
        A = V3(A).normalized()
        y = -(V3(tt) - A * V3(tt).dot(A)).normalized()
        x = y.cross(A)
        R = Matrix((x, y, A)).transposed().to_4x4()
        st.comb.set(tr(g) @ R)
        return (g, A, tt)

    def carry(ring=(-0.05, 0.02, -0.62), swing=0.05, heat=1.0, lamp=1.0, full=(1,) * 6):
        """The tray hangs from my right hand."""
        s = f["step"] if isinstance(f.get("step"), (int, float)) else 0.0
        R0 = L(*ring)
        A = Dv(-0.72, 0.0, 0.62)
        A = V3((A.x, A.y, 0)).normalized() * 0.96 + V3((0, 0, 0.10))
        X = tr(R0) @ rot(math.atan2(-A.y, -A.x), 4, "Z") @ rot(swing * S(2.3 * t + 0.4 * s), 4, "X") @ rot(0.6 * swing * S(1.9 * t + 1), 4, "Y")
        st.tray.set(X, full, t, cam, heat, lamp)
        st.my.place(M.AL.fist(st.my, R0 + V3((0, 0, 0.020)), A, Dv(-0.55, 0.62, -0.62), 1, (1.02, 1.04, 1.07, 1.12), 0.8))
        st.my.place(M.AL.fist(st.my, R0 + V3((0, 0, 0.020)), A, Dv(-0.55, 0.62, -0.62), 1, (1.02, 1.04, 1.07, 1.12), 0.8))
        fill(st, 3, L(-0.55, 0.45, 0.10), R0 + V3((0, 0, -0.15)), 0.5, 2.6, pale)

    rest = rake((-0.60, -0.55, 1.30))
    # ------------------------------------------------ the corner
    if w in ("hook", "eyes", "ask1", "comb", "think"):
        fill(st, 0, P(-1.1, 6.3, 2.7), P(0.5, 8.6, 1.5), 1.0, 34 if w != "eyes" else 24, ice)
        tilt = {"hook": 0.10 * S(0.9 * t), "eyes": 0.06 + 0.10 * S(0.8 * u), "ask1": 0.16 * S(0.75 * (t - T("k0"))) * ease(t, T("k0") - 0.4, T("k0") + 0.6)}.get(w, 0.0)
        if w == "ask1":
            tilt *= 1 - ease(t, T("c1_e") - 0.2, T("c1_e")) if t < T("w1") else 0.0
        x, y, le, hs, nd = *K1, 0.22, (rest, None), 0.0
        if w == "comb":
            a, b = T("w1"), T("got1") + 0.10
            up, dn = ease(t, a + 0.15, a + 1.05), ease(t, b, b + 0.34) ** 1.5
            y -= 0.62 * dn

            def strike(X):
                R = X.to_3x3()
                g = (X @ V3((-0.60, -0.55, 1.30))).lerp(X @ V3((-0.42, -0.72, 2.16)), up).lerp(L(0.02, 0.055 - 0.05 * ease(t, b + 0.3, b + 1.3), -0.60), dn)
                A = (R @ V3((0.25, -0.20, 0.94))).lerp(R @ V3((0.15, 0.35, 0.92)), up).lerp(Dv(-0.42, 0.88, 0.20), dn)
                tt = (R @ V3((0, -1, 0))).lerp(Dv(-0.05, -0.22, 0.97), dn)
                return comb(g, A, tt)
            hs, le, nd = (strike, None), 0.22 + 0.10 * dn, 0.10 * dn
            fr = ease(t, b + 0.30, b + 1.55)
            st.frost.set(M4, st.cam_o.data.lens, 0.92 * fr)
        if w == "think":
            c = T("d1_e")
            tilt = 0.42 * ease(t, c + 0.35, c + 1.15) * (1 - ease(t, T("lets") - 0.45, T("lets") + 0.05))
            eyes *= 1 - 0.55 * ease(t, c + 0.30, c + 0.9) * (1 - ease(t, T("lets") - 0.60, T("lets") - 0.25))
            hs = (rake((-0.60, -0.55, 1.30 - 0.28 * ease(t, T("lets") - 0.6, T("lets")))), None)
        it(x, y, le, hands=hs, tilt=tilt, nod=nd, sway=0.35, eyes=eyes)
        st.hero = k.eye
        if w == "hook":
            carry()
    if w == "pass":
        fill(st, 0, P(-1.6, 7.0, 2.6), P(0.8, 9.0, 1.5), 1.0, 34, ice)
        a = ease(t, t0 - 0.2, t0 + 0.9)
        it(K1[0] + 0.36 * a, K1[1], 0.22, a=0.90 * math.atan2(cam[0] - K1[0] - 0.36 * a, K1[1] - cam[1]), hands=(rake((-0.52, -0.42, 1.02)), None), tilt=0.05, sway=0.4)
        st.hero = k.eye
        carry(ring=(0.02, -0.03, -0.62))
    if w == "back":
        fill(st, 0, P(-1.2, 11.6, 2.6), P(0.7, 9.0, 1.5), 1.0, 30, ice)
        it(1.02, K1[1], 0.20, hands=(rake((-0.50, -0.42, 1.02)), None), tilt=0.10 * S(0.8 * u), sway=0.3)
        st.hero = k.eye
    if w == "walk":
        carry(ring=(-0.05, 0.05, -0.62), swing=0.09)
        st.hero = L(-0.05, -0.25, -0.62)
    if w == "last":                                             # it crosses the street under the far lamp
        s = 0.62 * (t - t0)
        x = 2.55 - s
        z = 0.02 * abs(S(PI * s / 0.55))
        tn = ease(t, T("b2_e") - 0.75, T("b2_e") - 0.05)
        full = math.atan2(cam[0] - x, -(cam[1] - 24.0))
        it(x, 24.0, 0.30, a=-PI / 2 + 0.25, turn=(full + PI / 2 - 0.25) * tn * 0.8, hands=(rake((-0.46, -0.45, 0.98), (0.1, -0.5, 0.85)), None), z=z, step=s / 0.55, sway=1.0)
        fill(st, 0, P(-1.4, 21.4, 2.8), P(0.6, 24.0, 1.3), 1.0, 60, ice)
        st.hero = k.eye
    # ------------------------------------------------ the tea house
    if not out and w not in ("run", "door", "pane"):
        warm = (1.0, 0.94, 0.86)
        fill(st, 0, (TX + 0.55, -0.70, 2.0), (TX, 1.4, 1.4), 0.9, 15, warm), fill(st, 1, (TX - 1.3, 0.7, 1.9), (TX, 1.4, 1.5), 0.7, 5, pale)
        g, usta = st.u.g, st.u
        jaw = 0.62 * BI.talk(st.talks, t)
        X = tr((TX + 0.06, 1.44, 0))
        ring = V3((TX - 0.05, 0.84, M.Tea.TOP + 0.347))
        bk = 1 - max(0.0, 1 - abs((t % 3.9) - 1.7) / 0.09)
        st.tray.set(tr(ring), (1,) * 6, t, cam, 1.0, 0.6)
        face = dict(gaze=(0.0, -3.0), lids=0.92 * bk, jaw=jaw)
        arms = (("swing", 0.05), ("swing", 0.05))
        kw = dict(nod=0.04, lean=0.04)
        glass = st.tray.g[2]
        for o in glass:
            o.location = (0, 0, 0)
        if w == "glass":                                        # the sixth glass
            a = T("u1")
            dn, off = ease(t, t0 - 0.1, a - 0.10), ease(t, a + 0.35, a + 1.0)
            dz = V3((-0.05, 0.13, 0.17)) * (1 - dn)
            for o in glass:
                o.location = dz
            a2 = 2 * PI * 2 / 6 + 0.12
            rim = ring + V3((0.106 * C(a2), 0.106 * S(a2), -0.3375 + 0.086)) + dz
            F, n = V3((0.34, -0.52, -0.78)).normalized(), V3((0.62, -0.42, 0.55))
            HM = hold(g.hands[0], rim + V3((-0.02, 0.10, 0.10)) * off, F, n, 0.050)
            if off > 0:
                g.hands[0].set(tuple(c * (1 - 0.40 * off) for c in (M.Z._PIN[(id(g.hands[0]), 0.05)][1], 0.62, 0.74, 0.84)), 0.6 - 0.2 * off)
            arms = (HM, ("swing", 0.05))
            lk = 1 - ease(t, a - 0.25, a + 0.05)
            face.update(nod=0.30 * lk, gaze=(0.0, -3 - 14 * lk))
            kw.update(lean=0.10)
        elif w == "cold":
            tn = ease(t, T("take") - 0.75, T("take") - 0.2)
            face.update(yaw=0.42 * tn, gaze=(10 * tn, -2), nod=0.02)
        elif w == "rule":
            o = ease(t, T("only") - 0.55, T("only") - 0.10) * (1 - ease(t, T("only") + 1.5, T("only") + 2.1))
            face.update(nod=0.05 + 0.05 * S(1.1 * u), lids=0.86 * bk, gaze=(0, 0), tilt=0.03)
            kw.update(lean=0.12)
            if o > 0:
                g.hands[0].set((0.03, 0.96, 1.02, 1.05), 0.75)
                arms = (G(V3((TX - 0.115, 1.19, 1.05 + 0.31 * o)), V3((0.06, -0.10, 1.0)), V3((0.25, -0.95, 0.0))), ("swing", 0.05))
        if w != "coat":
            usta.pose(X, hands=arms, face=face, **kw)
            st.hero = usta.eye
        if w == "cups":
            st.hero = ring + V3((-0.08, -0.05, -0.29))
        if w == "coat":
            a = t0 + 0.35
            r, go = ease(t, t0 - 0.35, a + 0.10), ease(t, a + 0.18, a + 0.95)
            p0 = V3((TX + 1.10, 2.10, 1.62))
            mv = V3((-0.16, -0.20, 0.03)) * go + V3((0, 0, 0.05)) * ease(t, a + 0.10, a + 0.30)
            st.tea.coat.location = p0 + mv
            c = p0 + mv + V3((-0.02, -0.085, -0.055))
            st.got.set(tuple(0.30 + 0.72 * ease(t, a - 0.15, a + 0.10) + 0.02 * i for i in range(4)), 0.7)
            st.got.place(G(c + V3((0.03, -0.095, -0.06)) + V3((0.05, -0.55, -0.35)) * (1 - r), V3((-0.22, 0.86, 0.46)), V3((-0.10, 0.45, -0.88))))
            fill(st, 2, (TX + 0.5, 0.7, 2.1), c, 0.6, 9, pale)
            st.hero = c
        else:
            st.tea.coat.location = (TX + 1.10, 2.10, 1.62)
    # ------------------------------------------------ the snowmen
    if w in ("men", "hand", "face"):
        a, b = {"men": (P(0.0, 12.4, 3.0), P(-0.2, 15.5, 1.0)), "hand": (P(0.2, 14.4, 2.2), P(1.0, 15.7, 0.9)), "face": (P(0.3, 16.0, 2.3), P(-1.0, 17.5, 1.5))}[w]
        fill(st, 0, a, b, 1.0, {"men": 85, "hand": 13, "face": 11}[w], pale)
        st.hero = V3(_men_at({"men": "taxi", "hand": "baker", "face": "guard"}[w], {"men": (0, -0.1, 1.1), "hand": (-0.39, -0.11, 0.70), "face": (0, -0.16, 1.58)}[w]))
    # ------------------------------------------------ the second corner
    if w in ("again", "lean", "ask2", "white", "close", "empty"):
        fill(st, 0, P(1.3, 20.6, 2.7), P(-0.4, 23.0, 1.5), 1.0, 34 * on2, ice)
    if w == "again":
        if on2 > 0.02 or t > T("there"):
            it(*K2, 0.22, hands=(rest, None), tilt=0.12 * S(1.1 * (t - T("there"))), sway=0.35, eyes=1.7 * eyes)
        carry()
        st.hero = V3(P(K2[0], K2[1] - 0.8, 1.5))
    if w == "lean":
        a = ease(t, t0, T("k1") + 0.9)
        it(K2[0] + 0.10, K2[1] - 0.10 - 0.30 * a, 0.22 + 0.17 * a, hands=(rake((-0.62, -0.40, 1.22)), None), tilt=0.14 * S(1.0 * u), nod=0.10 * a, sway=0.35)
        carry(ring=(-0.03, 0.03, -0.60), swing=0.03, lamp=2.4)
        st.hero = k.eye
    if w in ("ask2", "white", "close"):
        cl = ease(t, T("e2") + 0.10, T("e2") + 0.95) if w == "close" else 0.0
        bk_ = ease(t, T("e2") + 1.15, T("gone")) if w == "close" else 0.0
        come = ease(t, t0 - 0.1, T("k2") + 0.5) if w == "ask2" and t < T("c2") else 1.0
        to = ease(t, T("w2") + 0.55, T("got2") + 0.25) ** 1.6 if w == "white" else 0.0
        bob = 0.004 * S(1.7 * t)
        c = L(0.03, -0.095 + bob - 0.30 * (1 - come) - 0.10 * bk_, -0.60 - 0.16 * (1 - come) - 0.16 * bk_).lerp(L(0.0, -0.035, -0.17), to)    # the middle of its palm
        up = V3((0, 0, 1)).lerp(Dv(0, 0.25, 0.97), to).normalized()
        F = (Dv(-0.10, 0.06, 1.0).lerp(Dv(0.0, -0.95, 0.24), to)).normalized()
        n = (up - F * up.dot(F)).normalized()
        q = k.arm[1]["h"]
        q.set(tuple(0.13 + 0.05 * i + (0.92 - 0.02 * i) * cl for i in range(4)), 0.22 + 0.60 * cl)
        HM = G(c - F * 0.118 - n * 0.030, F, n)
        it(K2[0] + 0.10, K2[1] + 0.02, 0.22 - 0.05 * bk_ + 0.08 * to, hands=(rake((-0.58, -0.42, 1.12)), HM), tilt=0.10 * S(0.8 * (t - T("k2"))) if w == "ask2" and t < T("c2") else 0.0, hint=(0.75, 0.30, -0.55), sway=0.35)
        sq = 1 - 0.42 * cl
        st.lump.matrix_world = tr(c - F * 0.022 + n * (0.026 - 0.012 * cl)) @ Matrix((F.cross(n), F, n)).transposed().to_4x4() @ Matrix.Diagonal((0.62 * sq * (1 + 0.5 * to), 0.66 * sq * (1 + 0.5 * to), 0.80 * (1 - 0.35 * cl), 1))
        if cl > 0.05:                                           # it runs out between its fingers
            import numpy as np
            r = np.random.default_rng(8)
            s0 = T("e2") + 0.25 + 0.95 * r.random(260)
            v = t - s0
            PP = np.array(c)[None] + np.stack([r.normal(size=260) * 0.036, r.normal(size=260) * 0.030, -0.035 - 1.6 * np.clip(v, 0, None) ** 2], 1)
            PP[v < 0] = (0, 0, -300)
            st.crumb.set(PP, 0.0)
        fill(st, 1, L(-0.45, 0.42, -0.10), c, 0.4, 2.2 * (1 - to), pale)
        st.hero = c.lerp(k.eye, 0.45) if w != "white" else c
        if w == "white":
            a = T("got2")
            st.frost.set(M4, st.cam_o.data.lens, ease(t, a - 0.05, a + 1.35))
    if w == "empty":
        st.rk[0].location.z = st.heap.location.z = 0
        st.hero = V3(P(-0.5, 22.3, 0.4))
    # ------------------------------------------------ home
    if w in ("run", "door", "pane"):
        st.rk[1].location.z = 0
        off = 1 - ease(t, T("u5_e") + 0.02, T("u5_e") + 0.30)
        st.front.set(True, off, 0.72 * off + 0.02, 0.0, cam)
        fill(st, 0, (FX + 1.6, -4.5, 3.0), (FX - 0.4, 0, 1.0), 1.4, 16, ice)
        st.hero = V3((FX - 0.90, -0.18, 1.45))
        if w != "run":
            near = ease(t, T("u4") - 0.2, T("did") + 0.4)
            sx = FX - 0.95 + 0.30 * (1 - near) + 0.02 * S(0.9 * t)
            st.shade.set(near, sx - FX + 0.95, t)
            gl = ease(t, T("u5") - 0.05, T("u5") + 0.35)
            for s, g in zip((-1, 1), st.glint):
                g((sx + s * 0.062, -0.225, 1.545), cam, 0.030, 0.95 * gl)
        if w == "door" or (w == "pane" and t < t0 + 1.4):       # my hand goes to the handle, and stops
            r = ease(t, T("did") + 0.8, T("f2") + 0.35)
            b = ease(t, T("f3") + 0.05, T("f3") + 1.1)
            kn = V3((FX - 0.56, -0.235, 1.03))
            st.got.set((0.52, 0.54, 0.58, 0.64), 0.45)
            st.got.place(G(kn + V3((0.045, -0.105, 0.045)) + V3((0.10, -0.75, -0.42)) * (1 - r) + V3((0.10, -0.60, -0.40)) * b, V3((-0.34, 0.86, -0.12)), V3((-0.30, 0.10, -0.95))))
        if w == "pane":
            st.frost.set(M4, st.cam_o.data.lens, 0.62 * ease(t, T("u5_e") - 0.1, T("u5_e") + 1.35))
    # ------------------------------------------------ the morning
    if w == "dawn":
        q = st.men["tea"]
        q.set(tr((0.50, 9.1, M.h(0.50, 9.1) - 0.03)) @ rot(-0.10, 4, "Z"))
        st.tray.set(q.root.matrix_world @ tr(q.ring), (1,) * 6, t, cam, 0.0, 0.0)
        m["teaW"].default_value = 0.02
        a = ease(t, T("g1") - 0.95, T("g1") + 0.15)
        it(-1.95 + 1.00 * a, 8.05, 0.26 + 0.08 * a, a=0.62, tilt=0.30 - 0.18 * ease(t, T("g2") - 0.4, T("g2") + 0.6), sway=0.4 + 0.5 * (1 - a), nod=0.0)
        fill(st, 0, P(0.9, 5.6, 2.4), tuple(k.eye), 0.8, 12, pale)
        st.hero = V3(P(0.50, 8.9, 1.3)).lerp(k.eye, ease(t, T("g1") - 0.5, T("g1") + 0.3))
    bpy.context.view_layer.update()
    dof = st.cam_o.data.dof
    st.f0 = st.f0 or dof.aperture_fstop
    dof.aperture_fstop = st.f0 * {"hook": 2.2, "ask1": 2.0, "comb": 2.6, "lean": 3.0, "again": 2.2, "ask2": 3.2, "close": 3.2, "white": 3.2, "men": 2.2, "dawn": 2.4, "glass": 2.0, "pass": 2.0, "back": 2.0, "walk": 2.4}.get(w, 1.4)
    dof.focus_distance = focus(st, f)


def hold(h, at, F, n, gap, k=1.0, rest=(0.62, 0.74, 0.84)):
    """Thumb and first finger hold something at `at`."""
    import gloam as Z
    import bengal as B
    from mathutils import Vector as V3
    Z.pinch(h, at, F, n, gap, rest)
    key = (h.name if hasattr(h, "name") else id(h), round(gap, 4))
    R = B.grip(V3((0, 0, 0)), V3(F), V3(n))
    return B.grip(V3(at) - R.to_3x3() @ Z._PIN[key][3] * k, V3(F), V3(n))


def focus(st, f):
    from mathutils import Vector as V3
    return max(0.16, -(f["cam"].inverted() @ V3(st.hero)).z)


def movers(st):
    import zemheri as M
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    k = st.k
    d = dict(it=[o for o in k.objs() if o.name.startswith(("k_core", "k_corehead", "k_armcore", "k_paw", "k_bell"))], comb=mesh(st.comb.root), tray=mesh(st.tray.root), my=mesh(st.my.root), got=mesh(st.got.root), usta=[o for o in st.u.g.parts() if o.type != "EMPTY"], teaman=mesh(st.men["tea"].root))
    return d, ("k_fur", "k_rope", "k_kice", "k_eye", "k_ground", "bk_", "c_flake", "k_frost", "us_")


def _men_at(n, p):
    """A place on one of the snowmen, in the world."""
    x, y, a = MEN[n]
    c, s = math.cos(a), math.sin(a)
    q = (x + c * p[0] - s * p[1], y + s * p[0] + c * p[1])
    return P(q[0], q[1], p[2] + (0.10 if abs(q[0]) > 1.1 else 0.0))


def _camera():
    out = []
    hb, hg = _men_at("baker", (-0.385, -0.10, 0.70)), _men_at("guard", (0, -0.16, 1.585))
    A1 = (P(-0.10, 6.62, 1.58), P(0.36, 8.12, 1.74), 28)
    A2 = (P(0.12, 21.05, 1.60), P(-0.24, 22.45, 1.66), 28)
    keys = dict(
        hook=((P(-0.12, 5.95, 1.56), P(0.34, 8.12, 1.42), 26), (P(-0.10, 6.40, 1.56), P(0.36, 8.12, 1.45), 26)),
        eyes=((P(0.10, 6.95, 1.60), P(0.40, 8.12, 1.86), 36), (P(0.16, 7.15, 1.62), P(0.40, 8.12, 1.88), 38)),
        walk=((P(-0.15, -2.6, 1.56), P(0.05, 2.4, 0.95), 24), (P(0.05, 2.2, 1.56), P(0.10, 7.2, 1.00), 24)),
        last=((P(0.35, 18.6, 0.85), P(0.20, 24.0, 1.25), 30), (P(0.35, 18.9, 0.90), P(0.10, 24.0, 1.25), 31)),
        glass=(((TX + 0.16, -0.36, 1.60), (TX - 0.01, 1.20, 1.27), 27), ((TX + 0.14, -0.26, 1.58), (TX - 0.01, 1.20, 1.27), 28)),
        cold=(((TX + 0.26, 0.20, 1.60), (TX + 0.07, 1.42, 1.57), 40), ((TX + 0.24, 0.26, 1.60), (TX + 0.08, 1.42, 1.57), 41)),
        coat=(((TX + 0.55, 0.85, 1.42), (TX + 1.04, 2.05, 1.33), 28), ((TX + 0.56, 0.90, 1.42), (TX + 1.00, 2.00, 1.33), 29)),
        cups=(((TX - 0.52, 0.22, 1.36), (TX - 0.03, 0.84, 1.10), 42), ((TX - 0.40, 0.18, 1.34), (TX - 0.03, 0.84, 1.10), 44)),
        rule=(((TX + 0.10, 0.34, 1.58), (TX + 0.05, 1.40, 1.53), 40), ((TX + 0.08, 0.50, 1.58), (TX + 0.05, 1.40, 1.54), 42)),
        men=((P(0.25, 10.3, 1.58), P(0.0, 15.5, 0.98), 27), (P(0.20, 11.0, 1.56), P(0.0, 15.7, 0.98), 27)),
        hand=(((hb[0] - 0.50, hb[1] - 0.62, hb[2] + 0.12), (hb[0], hb[1], hb[2] - 0.06), 44), ((hb[0] - 0.44, hb[1] - 0.56, hb[2] + 0.10), (hb[0], hb[1], hb[2] - 0.06), 45)),
        face=(((hg[0] + 0.52, hg[1] - 0.86, hg[2] - 0.02), (hg[0], hg[1], hg[2] - 0.17), 40), ((hg[0] + 0.40, hg[1] - 0.62, hg[2]), (hg[0], hg[1], hg[2] - 0.16), 42)),
        ask1=(A1, A1),
        comb=(A1, A1),
        think=((P(-0.04, 6.85, 1.60), P(0.38, 8.12, 1.84), 36), (P(0.0, 6.97, 1.61), P(0.38, 8.12, 1.85), 37)),
        **{"pass": ((P(-0.40, 6.9, 1.57), P(0.42, 8.3, 1.45), 27), (P(-1.10, 8.35, 1.57), P(0.55, 8.75, 1.55), 25))},
        back=((P(-0.35, 13.3, 1.58), P(0.90, 9.0, 1.40), 34), (P(-0.38, 13.5, 1.58), P(0.90, 9.0, 1.40), 35)),
        again=((P(0.20, 17.9, 1.56), P(-0.25, 23.0, 1.28), 27), (P(0.10, 20.0, 1.56), P(-0.35, 23.0, 1.36), 27)),
        lean=((P(0.16, 20.95, 1.58), P(-0.18, 22.3, 1.30), 27), (P(0.14, 21.05, 1.58), P(-0.18, 22.3, 1.26), 27)),
        ask2=(A2, A2),
        white=(A2, A2),
        close=(A2, A2),
        empty=((P(0.10, 20.0, 1.56), P(-0.35, 23.0, 1.10), 27), (P(0.08, 20.3, 1.56), P(-0.40, 23.0, 0.98), 27)),
        run=(((FX + 0.75, -7.2, 1.52), (FX - 0.10, 0, 1.75), 24), ((FX - 0.45, -2.9, 1.54), (FX - 0.62, 0, 1.55), 25)),
        door=(((FX - 0.70, -1.95, 1.54), (FX - 0.84, 0, 1.42), 27), ((FX - 0.72, -1.72, 1.54), (FX - 0.84, 0, 1.40), 27)),
        pane=(((FX - 0.78, -1.42, 1.54), (FX - 0.92, 0, 1.47), 32), ((FX - 0.84, -1.18, 1.54), (FX - 0.94, 0, 1.50), 34)),
    )
    for a, b, n in SHOTS[:-1]:
        p, q = keys[n]
        out.append((a, *look(*p, "cut"))), out.append((b, *look(*q)))
    a = SHOTS[-1][0]
    out += [(a, *look(P(0.04, 5.60, 1.56), P(0.40, 8.9, 1.22), 27, "cut")), ("g1-0.8", *look(P(0.04, 5.85, 1.56), P(0.36, 8.9, 1.24), 27)), ("g2-0.1", *look(P(0.04, 5.95, 1.58), P(-0.06, 7.2, 1.70), 28)), ("end", *look(P(0.0, 6.14, 1.60), P(-0.18, 7.2, 1.80), 33))]
    return out


ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
EP = dict(
    slug="black", look="kar", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=[], cap_y=[("0", "a2-0.15", 1130), ("b1-0.15", "b2-0.15", 1130), ("b3-0.20", "b4-0.15", 1520), ("b5-0.10", "u3-0.12", 1500), ("year+0.45", "nokids-0.12", 1500), ("lets-0.15", "d3-0.20", 1120), ("d4-0.15", "k2-0.30", 1120), ("u5_e+1.35", "end", 1570)],
    spoken={},
    black=[("got1+1.60", "rw1"), ("got2+1.60", "rw2"), ("u5_e+1.20", "u5_e+1.35")], mute=[("got1+1.75", "rw1"), ("got2+1.75", "rw2")],
    choices=[dict(id="c1", title="WHERE ARE YOU COMING FROM?", a="FROM WORK", b="FROM THE BLACK SEA", wrong="a", rewind="rw1", again="d1-0.15"),
             dict(id="c2", title="WHAT COLOR IS THIS?", a="WHITE", b="NOT BLACK", wrong="a", rewind="rw2", again="e1-0.15")],
    pairs=[("it", "comb"), ("it", "tray"), ("it", "my"), ("comb", "tray"), ("comb", "my"), ("tray", "my"), ("usta", "tray"), ("it", "teaman"), ("tray", "teaman")],
    mix=[
        ("snow_night", "0", "b1-0.15", 0.16, LOOP), ("brass_sway", "0", "b1-0.15", 0.30, LOOP), ("fleece_breath", "0", "b1-0.15", 0.30, LOOP), ("tray_shake", "0.05", "1.6", 0.22, ONE),
        ("snow_night", "b1-0.15", "b3-0.20", 0.17, LOOP), ("snow_steps", "b1-0.15", "b2-0.15", 0.30, LOOP), ("tray_walk", "b1-0.15", "b2-0.15", 0.30, LOOP),
        ("arctic_wind", "b2-0.15", "b3-0.20", 0.12, LOOP), ("brass_step", "b2+0.05", "b2+2.2", 0.26, dict(loop=False, fade=0.3, fadein=0.002, lp=1500)), ("brass_step", "b2+1.83", "b2+4.0", 0.24, dict(loop=False, fade=0.3, fadein=0.002, lp=1500)),
        ("brass_step", "walks+0.10", "walks+1.65", 0.28, dict(loop=False, fade=0.3, fadein=0.002, lp=1500)),
        ("pot_simmer", "b3-0.20", "b6-0.20", 0.20, LOOP), ("kitchen_clock", "b3-0.20", "b6-0.20", 0.08, LOOP), ("glass_six", "u1-0.12", "u1+0.75", 0.50, ONE), ("wool_coat", "take+0.30", "b5-0.10", 0.40, ONE), ("tray_shake", "b5+0.15", "b5+1.7", 0.16, ONE),
        ("home_door", "b6-0.30", "b6+2.1", 0.34, ONE), ("snow_night", "b6-0.20", "w1", 0.17, LOOP), ("arctic_wind", "b6-0.20", "k0-0.75", 0.14, LOOP), ("ice_knock", "year+0.50", "year+1.5", 0.34, ONE), ("ice_groan", "nokids-0.10", "k0-0.75", 0.34, dict(loop=False, fade=0.4, fadein=0.05, start=1.4)),
        ("brass_step", "k0-0.75", "k0+1.4", 0.55, ONE), ("brass_sway", "k0-0.75", "w1", 0.32, LOOP), ("fleece_breath", "k0-0.75", "w1", 0.34, LOOP),
        ("snow_night", "w1", "got1+1.70", 0.14, LOOP), ("comb_up", "w1+0.20", "w1+1.35", 0.40, ONE), ("comb_down", "got1+0.04", "got1+1.70", 0.72, ONE), ("frost_creep", "got1+0.42", "got1+1.70", 0.42, dict(loop=False, fade=0.05, fadein=0.05, start=1.0)),
        ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE),
        ("snow_night", "d1-0.15", "f1-0.20", 0.17, LOOP), ("brass_sway", "d1-0.15", "lets-0.15", 0.20, LOOP), ("fleece_breath", "d1-0.15", "lets-0.15", 0.34, dict(fade=0.2, fadein=0.05, start=3.2)),
        ("brass_step", "lets-0.20", "lets+1.9", 0.30, ONE), ("snow_steps", "lets-0.10", "d3-0.20", 0.34, LOOP), ("tray_walk", "lets-0.10", "d3-0.20", 0.30, LOOP), ("brass_sway", "d3-0.20", "d4-0.15", 0.16, dict(fade=0.05, fadein=0.03, lp=1800)),
        ("snow_steps", "d4-0.15", "there-0.10", 0.34, LOOP), ("tray_walk", "d4-0.15", "there-0.05", 0.30, LOOP), ("lamp_catch", "there-0.12", "there+2.2", 0.50, ONE), ("brass_step", "there+0.12", "k1-0.05", 0.46, ONE), ("tray_shake", "there+0.35", "there+1.9", 0.40, ONE),
        ("brass_sway", "k1-0.30", "w2", 0.32, LOOP), ("fleece_breath", "k1-0.30", "w2", 0.36, LOOP), ("tray_shake", "k1_e+0.05", "d5+0.2", 0.22, ONE), ("snow_offer", "k2-0.35", "k2+0.6", 0.30, ONE),
        ("snow_press", "got2+0.02", "got2+1.70", 0.72, ONE), ("frost_creep", "got2+0.30", "got2+1.70", 0.40, dict(loop=False, fade=0.05, fadein=0.05, start=1.0)),
        ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE),
        ("fleece_breath", "e1-0.15", "gone-0.15", 0.30, LOOP), ("snow_fist", "e2+0.10", "gone-0.15", 0.50, ONE), ("brass_step", "gone-0.15", "gone+1.7", 0.20, dict(loop=False, fade=0.4, fadein=0.002, lp=1100)), ("arctic_wind", "gone-0.15", "f1-0.20", 0.14, LOOP),
        ("snow_run", "f1-0.20", "u4-0.20", 0.50, LOOP), ("tray_walk", "f1-0.20", "u4-0.20", 0.40, dict(fade=0.05, fadein=0.03, rate=1.5)), ("snow_night", "f1-0.20", "u5_e+1.20", 0.15, LOOP), ("lamp_buzz", "f1+0.60", "u5_e+0.05", 0.10, LOOP),
        ("pot_simmer", "u4-0.20", "u5_e+0.05", 0.12, dict(fade=0.1, fadein=0.05, lp=900)), ("tray_shake", "f3+0.10", "f3+1.6", 0.26, ONE), ("ice_groan", "u5-0.20", "u5_e+1.20", 0.30, dict(loop=False, fade=0.1, fadein=0.05, start=1.4)),
        ("sign_out", "u5_e+0.02", "u5_e+1.20", 0.62, ONE), ("frost_creep", "u5_e+0.05", "u5_e+1.20", 0.36, dict(loop=False, fade=0.03, fadein=0.05, start=1.2)),
        ("dawn", "u5_e+1.35", "end", 0.16, LOOP), ("snow_night", "u5_e+1.35", "end", 0.10, LOOP), ("ice_knock", "u5_e+1.85", "u5_e+2.85", 0.26, ONE), ("brass_step", "g1-0.95", "g1+1.2", 0.42, ONE), ("brass_sway", "g1-0.60", "end", 0.30, LOOP), ("fleece_breath", "g1-0.30", "end", 0.34, LOOP),
    ],
    sound=dict(drone=[("0", 0.36), ("b1-0.15", 0.18), ("b2-0.15", 0.30), ("b3-0.20", 0.10), ("u3-0.10", 0.22), ("b6-0.20", 0.30), ("k0-0.75", 0.42), ("w1", 0.50), ("rw1", 0.26), ("d2", 0.38), ("lets-0.15", 0.22), ("d4-0.15", 0.18), ("there-0.10", 0.42), ("w2", 0.50), ("rw2", 0.26),
                      ("e2", 0.36), ("gone-0.15", 0.14), ("f1-0.20", 0.20), ("f3-0.10", 0.34), ("you", 0.46), ("u5_e+1.35", 0.12), ("g1-0.9", 0.38)],
               booms=[("0.02", 0.26), ("nokids-0.12", 0.34), ("k0-0.75", 0.28), ("got1+0.44", 0.40), ("there-0.02", 0.40), ("got2+0.12", 0.36), ("you+0.10", 0.40), ("u5_e+0.28", 0.36), ("g1-0.30", 0.26)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[]),
    say=[
        dict(id="a1", text="If it asks you a question, your answer needs the word black.", pre=0.55, post=0.45, marks={"word": "word"}),
        dict(id="a2", text="Any answer. ... It doesn't have to be true.", gain=1.18, post=0.80),
        dict(id="b1", text="I carry tea. At night, through the old streets of Istanbul. To the baker. ... The guard. ... The taxi stand.", post=0.65),
        dict(id="b2", text="And tonight is January twentieth. ... The last night it walks.", post=0.75, marks={"walks": "last"}),
        dict(id="b3", text="How many glasses, boss?", post=0.35),
        dict(id="u1", text="Six. ... Black.", voice="usta", post=0.45),
        dict(id="b4", text="Is it cold out there?", gain=1.18, post=0.35),
        dict(id="u2", text="Black cold. ... Take the black coat.", voice="usta", post=0.45, marks={"take": "Take"}),
        dict(id="b5", text="He talks like that all winter.", post=0.45),
        dict(id="u3", text="And if somebody on a corner asks you something ... black answers only. Till the sun is up.", voice="usta", post=0.75, marks={"only": "only"}),
        dict(id="b6", text="There are a lot of snowmen in our street this year. ... There are no kids in our street.", gain=1.30, post=0.90, marks={"year": "year", "nokids": "There@2"}),
        dict(id="k0", text="Where are you coming from?", voice="kara", pre=0.70, post=0.35),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="From work.", pre=0.1, post=0.35),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="d1", text="From the Black Sea.", pre=1.7, post=0.55),
        dict(id="d2", text="It thinks about it. ... And it lets me pass.", gain=1.15, post=0.90, marks={"lets": "And"}),
        dict(id="d3", text="I've never even been there.", post=0.70),
        dict(id="d4", text="Next corner. ... There it is again.", post=0.60, marks={"there": "There"}),
        dict(id="k1", text="What are you carrying?", voice="kara", post=0.35),
        dict(id="d5", text="Black tea.", post=0.80),
        dict(id="k2", text="What color is this?", voice="kara", post=0.35),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="White.", pre=0.1, post=0.35),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="e1", text="Not black.", gain=1.55, pre=1.7, post=0.60),
        dict(id="e2", text="It closes its hand. ... And the corner is empty.", gain=1.28, post=0.95, marks={"gone": "And"}),
        dict(id="f1", text="I run. ... The light is still on in the tea house.", gain=1.18, post=0.70),
        dict(id="u4", text="Come in, come in. ... Did everybody get their tea?", voice="usta2", post=0.40, marks={"did": "Did"}),
        dict(id="f2", text="Yes.", gain=1.95, post=1.00),
        dict(id="f3", text="Boss? ... You didn't say black.", post=1.10, marks={"you": "You"}),
        dict(id="u5", text="Neither did you.", voice="usta2", post=2.60),
        dict(id="g1", text="And you?", voice="kara", post=0.80),
        dict(id="g2", text="What are you watching?", voice="kara", post=1.30),
    ],
)

EP["camera"] = _camera()

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
