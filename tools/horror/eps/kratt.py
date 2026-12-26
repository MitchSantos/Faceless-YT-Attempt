"""Nightmare Minutes EP55, decision: It Does Everything I Say. I've Run Out of Things to Say (after the kratt of Estonia). No gore.
Folklore (docs/horror/SLATE.md, story 55): a servant built from old farm tools, woken with three drops of blood, that must always have work or it turns on
its master; people got rid of it with a job that cannot be done, such as a ladder of bread, and it caught fire. The forest, the snow, the sieve that works
because everything freezes, and the ending are ours. The first and the last picture are the same view from the same pillow. Red is only its fire."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

LF, SZ, QX, KY = 2.50, 0.30, 200.0, 0.92                        # as in rehe.py
BED, AT = (0.0, 3.32, LF + 1.10), (0.0, 0.0, LF + 1.22)         # from my pillow
BED2, ASK = (0.0, 3.26, LF + 1.11), (0.0, 0.0, LF + 1.80)       # the same, with room for the countdown above it
WIN = (-0.225, 0.44, LF + 1.13)                                 # through one pane
TOP = (0.0, -0.16, LF + 0.95)                                   # where the ladder ends
RX, RY, RR = 0.0, -7.4, 1.75                                    # the ring


def look(p, q, ln, *cut, roll=0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            u = ease(t, a, b)
            return tuple(x + (y - x) * u for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * u
    return keys[-1][1]


def tick(t, s=0.0, rate=1.25, snap=0.12):
    """It never moves smoothly: it holds still, and then it is somewhere else."""
    q = t * rate + s
    n, u = math.floor(q), q % 1
    h = lambda k: ((math.sin(k * 12.9898 + s * 78.233) * 43758.5453) % 1) * 2 - 1    # noqa: E731
    return h(n - 1) + (h(n) - h(n - 1)) * ease(u, 0, snap)


SHOTS = (("0", "b1-0.15", "hook"), ("b1-0.15", "pot-0.34", "yoke"), ("pot-0.34", "broom-0.20", "pot"), ("broom-0.20", "rake+0.14", "broom"), ("rake+0.14", "b2-0.15", "rake"), ("b2-0.15", "b3-0.15", "drops"), ("b3-0.15", "b4-0.15", "rule"),
         ("b4-0.15", "b5-0.15", "face"), ("b5-0.15", "b6-0.15", "wood"), ("b6-0.15", "b7-0.15", "stumps"), ("b7-0.15", "b8-0.15", "fly"), ("b8-0.15", "b9-0.15", "sacks"), ("b9-0.15", "w1-0.10", "ask1"), ("w1-0.10", "rw1", "rest"),
         ("rw1", "d1-0.10", "ask1"), ("d1-0.10", "d2-0.15", "shovel"), ("d2-0.15", "d3-0.15", "sleep"), ("d3-0.15", "d4-0.15", "quiet"), ("d4-0.15", "k3-0.20", "cup"), ("k3-0.20", "w2-0.10", "ask2"), ("w2-0.10", "k4-0.20", "sieve"),
         ("k4-0.20", "rw2", "flip"), ("rw2", "e1-0.10", "ask2"), ("e1-0.10", "e2-0.15", "bread"), ("e2-0.15", "over-0.10", "climb"), ("over-0.10", "e3-0.15", "again"), ("e3-0.15", "e4-0.15", "fire"), ("e4-0.15", "f1-0.15", "ring"),
         ("f1-0.15", "f3-0.15", "stone"), ("f3-0.15", "k7-0.20", "toast"), ("k7-0.20", "end+9", "last"))
BEDS = ("hook", "ask1", "rest", "sleep", "ask2", "flip", "bread", "stone", "last")
DOWN = (2.95, 0.10, 0.75, 0.45, 1.15, 1.45, 1.75)                # when each tree starts to go
CROSS = ("yoke", "pot", "broom", "rake", "drops")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import eire as E
    import nstage
    import rehe as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 1200
    st.cam_o.data.dof.use_dof = True
    st.cam_o.data.dof.aperture_fstop = 5.6
    st.sky = BI.sky(sc)
    m = st.m = M.mats()
    rng = random.Random(5)
    st.loft, st.kr, st.yard, st.ladder, st.sieve, st.cup = M.Loft(m), M.Kratt(m), M.Yard(m, rng), M.Ladder(m), M.Sieve(m), M.Cup(m)
    st.sacks, st.well, st.cross, st.snow, st.ring = M.Sacks(m), M.Well(m), M.Cross(m, rng), M.Flakes(), M.Ring(m)
    st.one = bpy.data.objects.new("onesack", M.sack_mesh(m, "r_onesack"))
    sc.collection.objects.link(st.one)
    st.lump = []
    for k in range(5):
        o = bpy.data.objects.new(f"lump{k}", M.D.rock_mesh(rng, m["snowc"], 0.7))
        sc.collection.objects.link(o)
        big = max(v.co.length for v in o.data.vertices)
        for v in o.data.vertices:
            v.co = v.co / big
        st.lump.append(o)
    st.my = {k: M.SO.sleeve("me_" + k, m, s, "wool_") for k, s in (("l", -1), ("r", 1))}
    st.puff = E.Puffs("puff", 14, 0.9)
    st.stars, st.moonv = M.CN.stars(3, 420), M.CN.Moon(m)
    w = sc.world.node_tree
    bg = next(n for n in w.nodes if n.type == "BACKGROUND")
    ray, mr = w.nodes.new("ShaderNodeLightPath"), w.nodes.new("ShaderNodeMapRange")
    w.links.new(ray.outputs["Is Camera Ray"], mr.inputs["Value"]), w.links.new(mr.outputs["Result"], bg.inputs["Strength"])
    mr.inputs["To Max"].default_value = 1.0
    st.amb = mr.inputs["To Min"]
    st.says = BI.words(EP["slug"], tuple(q["id"] for q in EP["say"] if q.get("voice") == "kratt"))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.blaze = M.BZ.lamp("blaze", "POINT", (1.0, 0.36, 0.08), 0.0, 0.25)
    st.hero = V3((0, 0, 0))
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transparent_max_bounces = 48
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector as V3
    o = st.area[k]
    o.data.energy, o.data.size, o.data.color = e, size, col
    o.matrix_world = Matrix.Translation(p) @ (V3(q) - V3(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


BLUE, PALE, TEAL = (0.42, 0.60, 1.0), (0.55, 0.72, 1.0), (0.50, 0.70, 1.0)


def animate(st, f):
    import bpy
    import birch as BI
    import rehe as M
    from mathutils import Matrix, Vector as V3
    T, t, cam = st.T, f["t"], f["cam"]
    name, a, b = shot(T, t)
    c = tuple(cam.translation)
    S, C, PI, tr, rot, B = math.sin, math.cos, math.pi, M.tr, M.rot, M.HO and __import__("bengal")
    Dv = lambda *p: cam.to_3x3() @ V3(p)    # noqa: E731
    L = lambda *p: cam @ V3(p)    # noqa: E731
    kr, view, Y = st.kr, st.sc.view_settings, st.yard

    def sun(d, e, col, ang=0.03):
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, col, ang
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    for k in range(4):
        st.area[k].data.energy = 0.0
    st.blaze.data.energy = 0.0
    for q in (kr, ):
        q.hide()
    st.ladder.set(), st.sieve.set(), st.cup.set(), st.sacks.set(), st.well.set(False), st.cross.set(), st.ring.set(False)
    st.one.matrix_world = M.FAR
    for o in st.lump:
        o.matrix_world = M.FAR
    for h in st.my.values():
        h.place()
    for i in range(14):
        st.puff.set(i, (0, 0, -300), c, 0.1, 0.0, (1, 1, 1), 0.0)
    jaw = BI.talk(st.says, t)
    snowfall, moon, starry = 0.0, None, False
    in_ = name in BEDS

    # ---- the hour
    st.sky((0.16, 0.24, 0.42), (0.03, 0.055, 0.12), 1.0), BI.mist((0.07, 0.11, 0.20))
    sun((0.35, 0.30, -0.85), 0.62 if not in_ else 0.9, (0.55, 0.68, 1.0))
    view.exposure, st.amb.default_value = 0.92 if in_ or name in ("face", "cup") else 0.62, 1.0
    if name in ("stumps", "ring"):
        st.sky((0.50, 0.57, 0.68), (0.22, 0.34, 0.55), 1.0), BI.mist((0.42, 0.49, 0.60))
        sun((0.62, 0.42, -0.42), 1.9, (1.0, 0.90, 0.78))
        view.exposure, st.amb.default_value = 0.16, 1.2
    elif name in CROSS:
        st.sky((0.24, 0.33, 0.50), (0.05, 0.09, 0.19), 1.0), BI.mist((0.12, 0.17, 0.27))
        view.exposure, st.amb.default_value = 0.52, 1.1
    st.loft.set(on=name not in CROSS and name not in ("wood", "fly", "sacks", "sieve"))
    st.well.set(name in ("rule", "shovel", "quiet", "sieve", "again"))

    # ---- how the farm looks by now
    late = t >= T("b6-0.15")
    farm = dict(snow=True, forest=not late, pile="big" if late else "small", full=t >= T("b8-0.15"), doors=1.9 if t >= T("b7-0.15") else 0.0)
    if name == "hook":
        farm.update(forest=False, pile="big", full=True, doors=1.9)
    if name in ("quiet", "cup", "ask2", "sieve", "flip", "bread"):
        farm["snow"] = False
    if name == "wood":
        farm["falls"] = [min(1.0, max(0.0, (t - T("b5") - DOWN[k]) / 0.95)) for k in range(7)]
    if name in ("sieve",):
        farm["snow"] = True
    Y.set(on=name not in CROSS and name != "cup", **farm)

    def bed_light(k=1.0):
        fill(st, 0, (-1.9, 2.7, LF + 1.9), (0, 0.95, LF + 1.4), 1.0, 190 * k, BLUE)
        fill(st, 1, (0, -0.9, LF + 1.9), (0, 2.4, LF + 0.6), 0.9, 150 * k, TEAL)
        fill(st, 2, (1.5, 0.30, LF + 2.4), (0.0, 0.95, LF + 1.9), 0.5, 170 * k, PALE)

    def kratt(M_, **k):
        q = dict(cam=c, jaw=jaw)
        q.update(k)
        kr.pose(M_, **q)
        st.hero = kr.eye.copy()

    def waits(lean=0.10, y=KY, tap=1.0, **k):
        """At the foot of my bed, its hands on the board. When nobody speaks, the rake drums."""
        n = (t * 1.0) % 1.0
        d = sum(max(0.0, 1 - abs(n - q) / 0.055) for q in (0.12, 0.27, 0.42)) * 0.030 * tap
        rk = V3((0.300, 1.235, LF + 0.835 + d))
        fk = V3((-0.330, 1.250, LF + 0.880))
        q = dict(lean=lean, head=(0.10 * tick(t, 0.3), 0.33 + 0.05 * tick(t, 1.7), 0.14 * tick(t, 2.9)), hands=((rk, (0, 0.86, -0.50), (0, -0.50, -0.86)), (fk, (0.05, 0.62, -0.78), (0, -0.78, -0.62))),
                 hint=(V3((0.8, -0.5, 0.1)), V3((-0.8, -0.5, 0.1))), feet=((0.12, y - 0.02, LF), (-0.13, y + 0.04, LF)))
        q.update(k)
        kratt(tr((0, y, LF)) @ rot(PI, 4, "Z"), **q)

    def lunge(t1):
        """Over the board, at the camera."""
        u = ease(t, t1 + 0.10, t1 + 0.60)
        v = ease(t, t1 + 0.60, t1 + 1.55)
        y = KY + 0.24 * u
        hp = V3(c) + V3((0, -0.30 - 0.55 * (1 - v), 0.02 - 0.10 * (1 - v)))
        r0, r1 = V3((0.300, 1.235, LF + 0.865)), V3((0.250, 2.05, LF + 1.62))
        l0, l1 = V3((-0.330, 1.250, LF + 0.880)), V3((-0.270, 2.10, LF + 1.55))
        rk, fk = r0.lerp(r1, u).lerp(hp + V3((0.17, 0.02, 0.06)), v), l0.lerp(l1, u).lerp(hp + V3((-0.17, 0.0, 0.03)), v)
        waits(lean=0.10 + 0.62 * u + 0.16 * v, y=y, head=(0.0, 0.33 - 0.50 * u, 0.10 * tick(t, 2.9, 5)), jaw=max(jaw, 0.72 * u), coal=1.0 + 0.7 * u,
              hands=((rk, (-0.10 * u, 0.86 + 0.1 * u, -0.50 + 0.36 * u), (0, -0.50, -0.86)), (fk, (0.10 * u, 0.62 + 0.3 * u, -0.78 + 0.62 * u), (0, -0.78, -0.62))))

    # ---------------------------------------------------------------- from the pillow
    if in_:
        bed_light()
        snowfall = 1.0 if name in ("hook", "ask1", "rest", "sleep") else 0.0
    if name == "hook":
        waits(lean=0.10 + 0.05 * ease(t, a, b))
    elif name == "ask1":
        waits(tap=0.0 if jaw > 0.02 or t > T("c1") - 0.4 else 1.0)
    elif name == "rest":
        if t < T("got1"):
            u = ease(t, T("k2") - 0.9, T("k2") - 0.6)
            waits(tap=0.0, head=(0.0, 0.33 - 0.03 * u, 0.42 * u - 0.55 * u * ease(t, T("start") - 0.25, T("start"))), coal=1.0 + 0.4 * ease(t, T("start"), T("start") + 0.3))
        else:
            lunge(T("got1"))
    elif name == "ask2":
        waits(tap=0.0 if jaw > 0.02 or t > T("c2") - 0.4 else 1.0)
    elif name == "bread":
        u = ease(t, T("k5") - 0.45, T("k5") - 0.05)
        waits(tap=0.0, head=(0.0, 0.33, -0.46 * u), lean=0.10 - 0.06 * u)
    elif name == "flip":                                        # it shows me the sieve, and turns it upside down
        g = T("got2")
        u = ease(t, T("k4_e") - 1.15, T("k4_e") - 0.75)
        p = V3((0.0, 1.42, LF + 1.36)) + V3((0, 0, 0.05 * S(3 * t)))
        if t < g:
            turn = PI * ease(t, a + 0.25, a + 0.80)
            G = tr(p) @ rot(0.45, 4, "X") @ rot(turn, 4, "Y")
            st.sieve.set(G)
            n = G.to_3x3() @ V3((0, 0, 1))
            waits(tap=0.0, lean=0.06, head=(0.0, 0.40 - 0.10 * u, 0.12 * tick(t, 2.0)),
                  hands=((G @ V3((0.33 * C(turn), 0, 0.02)), (G.to_3x3() @ V3((-C(turn), 0, 0))), n * -1), (G @ V3((-0.40 * C(turn), 0, 0.02)), (G.to_3x3() @ V3((C(turn), 0, 0))), n)))
        else:
            d = t - g
            st.sieve.set(tr(p + V3((1.5 * d, 0.2 * d, 0.6 * d - 4.9 * d * d))) @ rot(6 * d, 4, "Y") if p.z + 0.6 * d - 4.9 * d * d > LF + 0.12 else None)
            lunge(g)
    elif name == "sleep":                                       # it throws the snow past my window
        for k in range(5):
            per = 0.95
            q = (t - a + 0.19 * k * (k % 2) + 0.5) % per + 0.0
            n = int((t - a + 0.19 * k * (k % 2) + 0.5) / per)
            r = random.Random(n * 7 + k)
            z0, v0 = LF - 0.9, 7.4
            st.lump[k].matrix_world = tr((-0.6 + 0.5 * r.random() + (1.0 + r.random()) * q, -0.9 - 0.8 * r.random(), z0 + v0 * q - 4.9 * q * q * 1.4)) @ rot(9 * q + k, 4, "X") @ rot(5 * q, 4, "Z") @ Matrix.Scale(0.085 + 0.12 * r.random(), 4)
        view.exposure -= 7.0 * ease(t, T("slept") + 0.9, b - 0.05)
    elif name == "stone":
        moon, starry = (0.10, -1.0, 0.115), True
        bed_light(0.92)
        st.area[1].data.energy = 24.0
        k0 = T("knocked")
        view.exposure -= 2.6 * ease(t, a + 1.0, T("f1_e") + 0.1) * (1 - ease(t, k0 + 0.02, k0 + 0.20))
        if t > T("f1_e"):
            st.ladder.set(on_wall(M, V3), None, True)
        if t > k0 - 0.8:
            u = ease(t, k0 + 0.75, k0 + 2.1)
            hit = [k0 + q for q in (0.0, 0.32, 0.64)]
            d = max([max(0.0, 1 - abs(t - q) / 0.09) for q in hit])
            kr.char(True)
            up = -0.62 + 0.62 * u
            kratt(tr((-0.215, -0.86, LF - 0.80 + up)) @ rot(PI, 4, "Z"), lean=0.12, head=(0.0, 0.02, 0.05 * tick(t, 1.0) + 0.10 * u), coal=2.4,
                  hands=((V3((0.215, -0.27 - 0.07 * (1 - d) - 0.30 * ease(t, k0 + 0.8, k0 + 1.1), LF + 1.02 - 0.5 * ease(t, k0 + 0.8, k0 + 1.2))), (0.0, 0.35, 0.93), (0, 0.93, -0.35)), None), feet=((-0.1, -1.15, LF - 1.0), (-0.3, -1.15, LF - 1.2)))
    elif name == "last":
        st.loft.set(1.75, 1.65)
        kr.char(True)
        st.ladder.set(on_wall(M, V3), None, True)
        waits(tap=0.0 if jaw > 0.02 else 1.0, coal=1.25, lean=0.10 + 0.05 * ease(t, a, b))
        for i in range(9):                                      # it still smokes
            q = (t * 0.42 + i / 9) % 1
            p = kr.head @ V3((0.05 * S(i * 2.3), 0.04 * C(i * 1.7), 0.20)) if i % 3 else kr.sh(i // 3 % 2)
            st.puff.set(i, tuple(p + V3((0.10 * S(1.3 * t + i) * q, -0.10 * q, 0.95 * q))), c, 0.13 + 0.30 * q, 0.085 * ease(q, 0, 0.25) * (1 - ease(q, 0.4, 1.0)), (0.35, 0.44, 0.62), i + 0.6 * q)

    # ---------------------------------------------------------------- how I made it
    elif name in CROSS:
        E0 = tr((QX, 0.60, 0.0))
        fill(st, 0, (QX - 1.7, -1.6, 2.7), (QX, 0.5, 1.6), 0.9, 48, PALE)
        fill(st, 1, (QX + 1.5, 1.9, 2.6), (QX, 0.6, 1.7), 0.6, 40, BLUE)
        rest = ((V3((QX - 0.36, 0.42, 0.62)), (0, -0.2, -1), (0, -1, 0.2)), (V3((QX + 0.36, 0.42, 0.62)), (0, -0.2, -1), (0, -1, 0.2)))
        dead = dict(coal=0.0, glow=0.0, light=0.0, jaw=0.0, head=(0.0, 0.10, 0.0), hands=rest)
        st.cross.set(t, () if name != "drops" else (T("drops") + 0.12, T("drops") + 0.62, T("drops") + 1.12))
        if name == "yoke":                                      # a barrel on two legs, and nothing on its neck yet
            kratt(E0, pot=3.0, broom=0.0, tool="none", **dead)
        elif name == "pot":
            u = ease(t, a + 0.02, a + 0.62)
            away = ease(t, a + 0.72, b + 0.2)
            kratt(E0, pot=0.40 * (1 - u), broom=3.0, tool="none", **dead)
            bpy.context.view_layer.update()
            for k, s in (("l", -1), ("r", 1)):
                h = st.my[k]
                h.set(0.36, 0.40, 0.44, 0.48) if False else h.set((0.36, 0.40, 0.44, 0.48), 0.25)
                h.place(B.grip(kr.head @ V3((s * (0.196 + 0.10 * away), -0.115 - 0.10 * away, -0.055 - 0.16 * away)), Dv(-s * 0.16, 0.30, -0.94), Dv(-s * 0.97, 0.05, 0.10)))
        elif name == "broom":
            u = ease(t, a + 0.02, a + 0.55)
            kratt(E0, broom=0.42 * (1 - u), tool="none", **dead)
            bpy.context.view_layer.update()
            h = st.my["r"]
            h.set((0.92, 0.95, 0.98, 1.02), 0.55)
            h.place(B.grip(kr.br.matrix_world @ V3((0.105, -0.115, 0.205)), Dv(-0.62, 0.24, -0.74), Dv(-0.60, -0.10, -0.78)))
        elif name == "rake":
            u = ease(t, a + 0.02, a + 0.55)
            w = V3((QX - 0.40, 0.10, 1.10))
            F = V3((0.06, -0.97, 0.22)).normalized()
            kratt(E0, rake=0.34 * (1 - u), **{**dead, "hands": ((w, F, (0, -0.22, -0.97)), rest[1])})
            h = st.my["r"]
            h.set((0.98, 1.0, 1.02, 1.05), 0.60)
            g = w + F * (0.205 + 0.34 * (1 - u)) + V3((0.075, 0, 0))
            h.place(B.grip(g + Dv(0.020, -0.075, 0.075), Dv(-0.10, 0.55, -0.82), Dv(0.0, -0.84, -0.54)))
        else:
            on = ease(t, T("opened") - 0.05, T("opened") + 0.18)
            u = ease(t, T("opened") + 0.75, T("opened") + 0.95)
            kratt(tr((QX - 1.42, -0.52, 0.16)) @ rot(-PI / 2, 4, "Z") @ rot(-PI / 2, 4, "X"), coal=on * (1.5 - 0.4 * ease(t, T("opened") + 0.2, T("opened") + 0.7)), jaw=0.0, head=(0.45 + 0.28 * u, 0.0, 0.0))
            fill(st, 0, (QX - 0.9, -2.1, 2.0), (QX + 0.5, -0.5, 0.1), 0.8, 42, PALE)

    # ---------------------------------------------------------------- through the window
    elif name == "rule":
        snowfall = 0.55
        fill(st, 0, (-3.6, -5.5, 4.0), (0, -8.0, 1.2), 1.0, 110, PALE)
        q = t - a
        x = 1.75 * S(1.9 * q + 0.5)
        dx = C(1.9 * q + 0.5)
        y = -7.0 - 0.55 * q
        kratt(tr((x - 0.3, y, 0.13)) @ rot(math.copysign(1.15, dx) if abs(dx) > 0.2 else 1.15 * dx / 0.2, 4, "Z"), step=1.9 * q, stride=0.32, lean=0.34, head=(0, 0.2, 0.0), tool="spade",
              hands=((V3((x - 0.3 + 0.55 * math.copysign(1, dx), y - 0.32, 0.78)), (0.55 * dx, -0.2, -0.8), (dx, 0, 0.3)), None))
    elif name == "face":
        u = ease(t, a, b)
        fill(st, 0, (-1.7, 3.0, LF + 1.75), (0, 1.8, LF + 1.45), 0.8, 26, BLUE)
        fill(st, 1, (0, -0.9, LF + 1.9), (0, 2.4, LF + 0.6), 0.9, 150, TEAL)
        fill(st, 2, (1.5, 0.9, LF + 2.1), (0.0, 1.7, LF + 1.6), 0.5, 40, PALE)
        snowfall = 1.0
        waits(tap=0.0, y=1.16, lean=0.60 + 0.12 * u, head=(0.05 * tick(t, 3.0), 0.02, 0.10 + 0.26 * ease(t, T("starts") - 0.1, T("starts") + 0.05)), jaw=0.75 * ease(t, T("starts") + 0.05, T("starts") + 0.35), coal=1.0 + 0.4 * u)
    elif name == "stumps":
        kratt(tr((-0.95, -9.0, 0.12)) @ rot(PI - 0.05, 4, "Z"), tool="axe", head=(0.0, -0.30, 0.16 * tick(t, 1.0)), hands=((V3((-0.65, -8.75, 0.95)), (0.12, 0.45, 0.9), (0, 0.9, -0.45)), None))
        fill(st, 0, (-3.5, -7.0, 3.0), (-1.0, -9.2, 1.3), 1.0, 60, (1.0, 0.95, 0.88))
    elif name == "shovel":
        snowfall = 1.0
        fill(st, 0, (-3.6, -5.5, 4.0), (0, -8.0, 1.2), 1.0, 110, PALE)
        q = t - a
        per = 0.52                                              # one shovelful
        n, u = int(q / per), (q % per) / per
        x, y = -1.1 + 0.34 * (n + ease(u, 0.6, 1.0)), -7.4 + 0.10 * n
        up = ease(u, 0.30, 0.62) * (1 - ease(u, 0.75, 1.0))
        kratt(tr((x, y, 0.10)) @ rot(1.25, 4, "Z"), tool="spade", lean=0.52 - 0.34 * up, twist=-0.25 + 0.7 * up, crouch=0.10 - 0.08 * up, head=(0, 0.1, 0.1),
              hands=((V3((x + 0.48 - 0.10 * up, y - 0.30 + 0.42 * up, 0.52 + 0.75 * up)), (0.80, -0.20 + 0.2 * up, -0.55 + 1.05 * up), (0.4, 0.1, 0.9)), (V3((x + 0.36, y - 0.02, 0.70 + 0.45 * up)), (0.8, -0.3, -0.4), (0.3, 0, 0.9))), step=None)
        for k in range(5):                                      # and the snow flies towards the house
            t0 = (n - k) * per + 0.60 * per
            d = q - t0
            if d > 0 and n - k >= 0:
                xx = -1.1 + 0.34 * (n - k) + 1.1
                p = V3((xx - 0.5 * d, -7.3 + 6.2 * d, 1.55 + 5.4 * d - 4.9 * d * d))
                if p.z > 0.2 and p.y < -0.9:
                    st.lump[k].matrix_world = tr(p) @ rot(8 * d + k, 4, "X") @ Matrix.Scale(0.17, 4)
                    st.puff.set(k, tuple(p + V3((0, -0.12, -0.05))), c, 0.30 + 0.5 * d, 0.30, (0.62, 0.74, 0.95), k + d)
    elif name == "quiet":
        view.exposure -= 5.0 * (1 - ease(t, a, a + 0.55))
        fill(st, 0, (-3.6, -4.5, 4.5), (0, -8.0, 0.8), 1.2, 240, PALE)
        moon, starry = None, True
        kratt(tr((-0.55, -7.2, 0.0)) @ rot(PI - 0.02, 4, "Z"), tool="spade", head=(0.0, -0.12 - 0.30 * ease(t, T("stopped") - 0.2, T("stopped") - 0.02), 0.0))
    elif name == "cup":                                         # I turn it over, and nothing comes out
        fill(st, 0, (0.05, 1.5, LF + 1.7), (0.93, 2.55, LF + 0.6), 0.5, 40, PALE)
        fill(st, 1, (1.7, 3.0, LF + 1.5), (0.93, 2.5, LF + 0.7), 0.5, 11, BLUE)
        up = ease(t, a + 0.35, a + 1.05)
        tu = PI * ease(t, T("frozen") - 0.45, T("frozen") + 0.15)
        p0 = V3((0.93, 2.55, LF + 0.453))
        g = 1 - ease(t, a - 0.1, a + 0.33)
        ax = V3((-0.58, -0.62, 0.20)).normalized()              # along my arm, from the right
        pl = V3((-0.80, 0.60, 0.0))
        pl = (pl - ax * pl.dot(ax)).normalized()
        ce = p0 + V3((0, 0, 0.045))                             # the middle of the cup: everything turns about it
        lift = V3((-0.05, 0.06, 0.20)) * up
        R_ = tr(ce + lift) @ Matrix.Rotation(-tu, 4, ax) @ tr(-ce)
        st.cup.set(R_ @ tr(p0) @ rot(2.6, 4, "Z"))
        h = st.my["r"]
        h.set((0.70, 0.74, 0.78, 0.82), 0.42)
        w = ce - pl * (0.075 + 0.10 * g) - ax * (0.085 + 0.14 * g)
        h.place(R_ @ B.grip(w, ax, pl))

    # ---------------------------------------------------------------- out in the yard
    elif name == "wood":
        fill(st, 0, (-5.0, -8.0, 3.6), (-1.7, -11.9, 1.4), 1.0, 230, PALE)
        u = ((t - a) * 2.6) % 1
        k = ease(u, 0.0, 0.42) * (1 - ease(u, 0.42, 0.60))      # 1: raised
        P, hd = V3((-1.72, -11.85, 0.12)), 0.71
        d, le = V3((S(hd), -C(hd), 0)), V3((C(hd), S(hd), 0))
        c1 = P + d * 0.52 - le * 0.10 + V3((0, 0, 0.98))
        c0 = P + d * 0.05 - le * 0.62 + V3((0, 0, 1.62))
        F1, F0 = d * 0.75 + le * 0.62 + V3((0, 0, -0.10)), -d * 0.35 - le * 0.45 + V3((0, 0, 0.85))
        kratt(tr(P) @ rot(hd, 4, "Z"), tool="axe", twist=0.40 - 0.95 * k, lean=0.16, head=(-0.3 + 0.8 * k, 0.05, 0.0), hands=((c1.lerp(c0, k), F1.lerp(F0, k), (le * 0.8 + d * 0.3).lerp(le, k)), None), feet=((P.x - 0.30, P.y + 0.10, 0.12), (P.x + 0.18, P.y - 0.05, 0.12)))
        for j, q in enumerate(farm["falls"]):                   # snow leaps up where they land
            x, y = Y.fall[j][1:3]
            dt = t - (T("b5") + DOWN[j] + 0.90)
            if dt > 0 and j < 7:
                r = Y.fall[j][3]
                st.puff.set(j, (x + 4.5 * C(r), y + 4.5 * S(r), 0.6 + 0.9 * dt), c, 1.2 + 2.6 * dt ** 0.6, 0.34 * (1 - ease(dt, 0.2, 1.6)), (0.42, 0.52, 0.74), j + dt)
        st.puff.set(9, tuple(P + d * 1.05 + V3((0, 0, 1.0))), c, 0.25 + 0.3 * u, 0.22 * (1 - k), (0.55, 0.62, 0.78), u)
    elif name == "fly":
        starry, moon = True, (-0.52, -1.0, 0.52)
        u = (t - a) / (b - a)
        A_, B_, C_ = V3((9, -62, 13)), V3((4.4, -22, 18)), V3((3.9, -11.5, 2.7))
        at = lambda s: A_ * (1 - s) ** 2 + B_ * 2 * s * (1 - s) + C_ * s * s    # noqa: E731
        s = min(1.0, 0.10 + 0.88 * u ** 0.9)
        p, d = at(s), (at(min(1, s + 0.01)) - at(s - 0.01)).normalized()
        hd = math.atan2(d.x, -d.y)
        pit = math.asin(max(-1, min(1, d.z)))
        G = tr(p) @ rot(hd, 4, "Z") @ rot(1.40 - pit * 0.8, 4, "X") @ rot(0.12 * S(5 * t), 4, "Z") @ tr((0, 0, -1.2))
        q = p + V3((0, 0, -0.62))
        st.one.matrix_world = tr(q - V3((0, 0, 0.80))) @ rot(hd + 0.2, 4, "Z") @ rot(0.25, 4, "X")
        sd = V3((C(hd), S(hd), 0))
        kratt(G, head=(0, -0.95, 0), hands=((q - sd * 0.10, (0.2 * sd.x, 0.2 * sd.y, -1), d), (q + sd * 0.10, (-0.2 * sd.x, -0.2 * sd.y, -1), d)), coal=1.4)
        kr.burn(t, c, 0.9, [p - d * (1.0 + 0.40 * j) + V3((0.09 * S(9 * t + j), 0, 0.09 * C(7 * t + 2 * j))) for j in range(10)], body=False)
        st.blaze.location, st.blaze.data.energy = p - d * 1.3, 420.0
        fill(st, 0, (-4.5, -6.0, 5.0), (2.0, -14.0, 1.5), 1.4, 380, PALE)
    elif name == "sacks":
        st.sacks.set(tr((4.05, -12.3, SZ + 0.03)) @ rot(PI, 4, "Z"))
        fill(st, 0, (1.9, -10.0, 2.7), (4.05, -12.6, 1.0), 0.8, 66, PALE)
        st.hero = V3((4.05, -12.0, 1.0))
    elif name == "sieve":
        P = V3((-3.05, -6.25, 0.14))
        fill(st, 0, (-1.5, -4.0, 2.7), (-3.0, -6.0, 1.5), 0.8, 52, PALE)
        fill(st, 1, (-4.8, -8.4, 3.0), (-3.0, -6.2, 1.6), 0.6, 60, BLUE)
        z0 = T("cold")
        fr = ease(t, z0 - 0.10, z0 + 0.55)
        up = ease(t, a + 0.15, a + 0.95)
        p = P + V3((-0.12 * (1 - up), 0.62, 0.92 + 0.38 * up))
        G = tr(p) @ rot(-0.32, 4, "X") @ rot(0.25 * (1 - up), 4, "Y")
        st.sieve.set(G, fr > 0.02)
        for o in st.sieve.ice[1:]:
            o.scale = (1, 1, max(0.02, fr))
        st.sieve.ice[0].scale = (0.2 + 0.8 * fr, 0.2 + 0.8 * fr, 1)
        if fr < 0.9:                                            # what runs out of it, until it cannot any more
            for k in range(14):
                q = ((t * 2.3 + k / 14) % 1)
                an = k * 2.4
                r = 0.14 * math.sqrt((k + 0.5) / 14)
                st.puff.set(k, tuple(G @ V3((r * C(an), r * S(an), 0)) + V3((0, 0, -0.75 * q * q - 0.02))), c, 0.012 + 0.018 * q, 0.55 * (1 - fr) * up, (0.62, 0.76, 0.98), 0.0)
        kratt(tr(P) @ rot(PI, 4, "Z"), head=(0.0, 0.30 - 0.34 * ease(t, z0 + 0.70, z0 + 0.85), 0.10 * tick(t, 0.5)), jaw=0.0, lean=0.05,
              hands=((G @ V3((0.33, 0, 0.02)), (-1, 0, 0), (0, 0.3, 1)), (G @ V3((-0.40, 0, 0.02)), (1, 0, 0), (0, 0, 1))))
        st.hero = p

    # ---------------------------------------------------------------- the ladder of bread
    elif name in ("climb", "again", "toast"):
        LD = on_wall(M, V3)
        fill(st, 0, (-1.5, -1.4, LF + 2.3), (0, -1.5, 1.9), 0.7, 55, TEAL)
        if name != "toast":
            snowfall = 0.45

        def climbs(s, drop=0.0, shake=0.0, **k):
            """s: how many steps up its feet are (a real number)."""
            lo = math.floor(s)
            q = s - lo
            ft = lambda n, side: st.ladder.step(max(-0.3, n)) + V3((side * 0.105, 0.0, 0.022))    # noqa: E731
            e = ease(q, 0.0, 0.5), ease(q, 0.5, 1.0)
            even = lo % 2 == 0
            fa = lo + (1 if False else 0)
            one, two = fa - 1 + 2 * e[0], float(fa)             # the lower foot passes the other one
            if q >= 1:
                one, two = fa + 1.0, float(fa)
            hi = V3((0, -0.10, 0.06)) * 4 * e[0] * (1 - e[0])
            fr, fl = (one, two) if even else (two, one)
            dz = V3((0, -0.25 * drop, -drop))
            body = st.ladder.step(s + 1.75) + V3((shake * 0.05, -0.44, 0.02)) + dz
            hr, hl = (one, two) if even else (two, one)
            ha = lambda n, side: st.ladder.step(n + 5.35) + V3((side * 0.13, -0.10, 0.075)) + dz * 0.8    # noqa: E731
            kratt(tr(body - V3((0, 0, M.Kratt.HZ))) @ rot(PI, 4, "Z"), **{**dict(lean=0.42, head=(0.0, -0.62, 0.10 * tick(t, 1.3)), jaw=max(jaw, 0.25), feet=(ft(fr, 1) + dz + (hi if even else V3((0, 0, 0))), ft(fl, -1) + dz + (hi if not even else V3((0, 0, 0)))),
                  hands=((ha(hl, 1), (0, 0.55, -0.55), (0, -0.55, -0.80)), (ha(hr, -1), (0, 0.6, -0.4), (0, -0.4, -0.85))), hint=(V3((0.8, -0.6, 0.0)), V3((-0.8, -0.6, 0.0)))), **k})
        if name == "climb":
            br = T("broke")
            s = 2.35 + 1.64 * min(1.0, max(0.0, (t - a) / (br - a)))
            st.ladder.set(LD, {4: t - br, 3: t - br - 0.16, 2: t - br - 0.27, 1: t - br - 0.36} if t > br else None)
            d = max(0.0, t - br - 0.04)
            if t < br + 0.62:
                climbs(min(s, 3.99), drop=4.9 * d * d, jaw=0.25 + 0.6 * ease(t, br, br + 0.15), head=(0.0, -0.62 - 0.12 * ease(t, br, br + 0.2), 0.0))
            else:                                               # it gets up out of the snow, and looks at me
                u = ease(t, br + 0.70, br + 1.15)
                kratt(tr((0.0, -3.05, 0.10 - 0.55 * (1 - u))) @ rot(PI, 4, "Z"), lean=0.55 - 0.40 * u, head=(0.0, -0.10 - 0.80 * ease(t, br + 1.05, br + 1.25), 0.10 * tick(t, 1.3)), jaw=0.15, coal=1.0 + 0.6 * ease(t, br + 1.05, br + 1.25),
                      hands=((V3((0.27, -2.55, 0.95)), (0, 0.6, 0.4), (0, 0.4, -0.6)), (V3((-0.27, -2.60, 0.75)), (0, 0.6, 0.4), (0, 0.4, -0.6))))
            for i in range(12):                                 # where it landed, the snow jumps up
                g = t - br - 0.50
                an = i * 2.4
                if g > 0:
                    st.puff.set(i, (0.75 * S(an) * g ** 0.5 + 0.2 * S(an), -2.75 + 0.6 * C(an) * g ** 0.5, 0.45 + 0.9 * g ** 0.6 * (0.5 + 0.5 * abs(S(i * 1.7)))), c, 0.40 + 0.7 * g ** 0.5, 0.46 * (1 - ease(g, 0.12, 1.1)), (0.58, 0.68, 0.88), i + g)
        elif name == "again":                                   # faster, and faster
            ts, per, k = a, 1.10, 0
            while t >= ts + per:
                ts, per, k = ts + per, max(0.34, per * 0.80), k + 1
            q = (t - ts) / per
            tops = (4, 3, 5, 4, 3, 5, 4)
            n, was = tops[k % 7], tops[(k - 1) % 7]
            d = max(0.0, q - 0.72) * per
            w = max(0.0, (q - 0.72) / 0.28)                     # and down it goes, to the lowest step
            s = min(n - 0.01, 0.1 + (n - 0.1) * min(1.0, q / 0.70)) - (n - 0.11) * w * w
            gone = {n: d + 1e-4, n - 1: max(0.0, d - 0.05)} if d > 0 else {}
            if k and d <= 0 and s < was - 1.0:                  # a new step where the old one was, but only when it gets there
                gone = {was: per + 0.3, was - 1: per + 0.3}
            st.ladder.set(LD, gone or None)
            hot = ease(t, a, b)
            climbs(s, coal=1.0 + 1.6 * hot)
            fill(st, 1, (-3.4, -3.4, 2.8), (0, -1.6, 1.8), 1.0, 70, PALE)
            for i in range(8):
                g = (t * 0.9 + i / 8) % 1
                st.puff.set(i, tuple(kr.sh(i % 2) + V3((0.1 * S(i + t), 0, 0.9 * g))), c, 0.10 + 0.25 * g, 0.34 * hot * (1 - g) * ease(g, 0, 0.15), (0.30, 0.34, 0.44), i + g)
        else:
            kr.char(True)
            st.ladder.set(LD, None, True)
            s = 0.6 + 4.75 * ease(t, a - 0.6, T("k6") - 0.15)
            climbs(min(s, 5.3), coal=1.25, head=(0.0, -0.62 - 0.10 * ease(t, T("k6") - 0.5, T("k6")), 0.10 * tick(t, 1.3)))
    elif name == "fire":
        snowfall = 0.25
        an = 7.2 * (t - a) + 0.9
        p = V3((RX + RR * C(an), RY + RR * S(an), 0.20))
        d = V3((-S(an), C(an), 0))
        hd = math.atan2(d.x, -d.y)
        up = 0.5 * abs(S(3.1 * an))
        kr.char(True)
        kratt(tr(p) @ rot(hd, 4, "Z"), step=3.4 * (t - a), stride=0.42, lift=0.24, lean=0.32, jaw=0.9, coal=2.0, head=(0.5, -0.2, 0.3 * S(11 * t)),
              hands=((p + V3((0.25 * S(9 * t), 0.2, 2.05 + 0.2 * up)), (0.2, 0, 1), d), (p + V3((-0.3, 0.1 * S(8 * t), 2.0)), (-0.2, 0, 1), d)))
        kr.burn(t, c, 1.0, [V3((RX + RR * C(an - 0.15 * (j + 1)), RY + RR * S(an - 0.15 * (j + 1)), 1.05 - 0.09 * j)) for j in range(7)], power=16.0)
        st.blaze.location, st.blaze.data.energy = p + V3((0, 0, 1.9)), 130.0 * (0.85 + 0.15 * S(31 * t) * S(17 * t))
        for i in range(12):                                     # smoke
            g = (t * 0.6 + i / 12) % 1
            aa = an - 7.2 * 0.6 * g
            st.puff.set(i, (RX + RR * C(aa), RY + RR * S(aa), 1.9 + 2.2 * g), c, 0.35 + 0.9 * g, 0.20 * (1 - g), (0.24, 0.22, 0.26), i + g)
    elif name == "ring":
        st.ring.set(True)
        x, y = V3((0.80, 0.58, 0.06)).normalized(), V3((0, 0, 1))
        z = x.cross(y).normalized()
        st.ladder.set(tr((-3.3, -4.55, SZ + 0.12)) @ Matrix((z, V3((0, 0, 1)), x)).transposed().to_4x4(), None, True)
        st.hero = V3((RX, RY, SZ))
    if name in ("wood", ):
        st.hero = V3((-1.7, -11.9, 1.3))
    if name in ("hook", "yoke", "pot", "broom", "rake", "drops", "rule", "face", "wood", "stumps", "fly", "ask1", "rest", "shovel", "quiet", "ask2", "sieve", "flip", "bread", "climb", "again"):
        kr.char(False)
    st.snow.set(t, snowfall, drop=(157,))
    st.stars.location = c
    st.stars.hide_render = not starry
    st.moonv.set(c, moon, 0.045, 0.22)
    bpy.context.view_layer.update()
    st.cam_o.data.dof.focus_distance = focus(st, f)


def on_wall(M, V3):
    """The ladder, leaning under my window."""
    from mathutils import Matrix
    B_ = V3(TOP)
    A = V3((0, -2.36, 0.10))
    d = (B_ - A).normalized()
    x = V3((1, 0, 0))
    return M.tr(A) @ Matrix((x, d.cross(x), d)).transposed().to_4x4()


FOCUS = dict(sleep=(0, 0.3, LF + 1.1), cup=(0.90, 2.58, LF + 0.62), ring=(0, -7.4, 0.3), rule=(0, -7.4, 1.0), shovel=(0, -7.4, 1.0), quiet=(-0.5, -7.2, 1.2), stumps=(-0.95, -9.0, 1.2), fire=(0, -7.4, 1.0), rake=(QX - 0.40, -0.05, 1.12), yoke=(QX, 0.55, 1.5), drops=(QX + 0.52, -0.75, 0.10), wood=(-1.7, -11.9, 1.3))


def focus(st, f):
    from mathutils import Vector as V3
    T, t = st.T, f["t"]
    name, a, b = shot(T, t)
    P = V3(FOCUS[name]) if name in FOCUS else st.hero
    if name == "stone":
        P = V3((0, 0.0, LF + 1.1))
    return max(0.25, -(f["cam"].inverted() @ V3(P)).z)


def movers(st):
    import rehe as M
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    k = st.kr
    arm = lambda i: [o for q in k.a[i] for o in mesh(q)]    # noqa: E731
    leg = lambda i: [o for q in k.l[i] for o in mesh(q)]    # noqa: E731
    d = dict(head=mesh(k.h), trunk=mesh(k.t), armr=arm(0), arml=arm(1), legr=leg(0), legl=leg(1), bed=[o for o in st.loft.obs if o.name.startswith(("lf_b", "lf_q", "lf_ms"))], ladder=[o for o in st.ladder.obs], sieve=mesh(st.sieve.root), cup=mesh(st.cup.root),
             myl=mesh(st.my["l"].root), myr=mesh(st.my["r"].root), one=[st.one])
    return d, ("kr_", "ya_", "bn_", "lf_", "puff", "gm", "gl", "r_f", "c_", "ld_c", "q_", "lump", "cr_", "rg_")


CAMERA = [
    ("0", *look(BED, AT, 25, "cut")), ("b1-0.15", *look((0.0, 3.16, LF + 1.12), (0, 0, LF + 1.32), 27)),
    ("b1-0.15", *look((QX + 0.55, -2.05, 1.35), (QX, 0.6, 1.12), 27, "cut")), ("pot-0.34", *look((QX + 0.45, -1.80, 1.42), (QX, 0.6, 1.20), 28)),
    ("pot-0.34", *look((QX + 0.10, -0.92, 2.06), (QX, 0.60, 1.80), 29, "cut")), ("broom-0.20", *look((QX + 0.08, -0.88, 2.05), (QX, 0.60, 1.80), 29)),
    ("broom-0.20", *look((QX - 0.18, -0.98, 2.22), (QX, 0.60, 2.08), 27, "cut")), ("rake+0.14", *look((QX - 0.16, -0.94, 2.21), (QX, 0.60, 2.07), 27)),
    ("rake+0.14", *look((QX - 0.28, -0.86, 1.62), (QX - 0.40, 0.02, 1.08), 27, "cut")), ("b2-0.15", *look((QX - 0.29, -0.82, 1.60), (QX - 0.40, 0.04, 1.08), 27)),
    ("b2-0.15", *look((QX + 1.15, -1.95, 0.80), (QX + 0.47, -0.62, 0.16), 31, "cut")), ("b3-0.15", *look((QX + 1.00, -1.72, 0.66), (QX + 0.44, -0.58, 0.16), 33)),
    ("b3-0.15", *look(WIN, (-0.45, -9.0, 0.60), 24, "cut")), ("b4-0.15", *look((-0.225, 0.40, LF + 1.13), (-0.45, -9.0, 0.60), 25)),
    ("b4-0.15", *look((0.02, 3.06, LF + 1.12), (0.0, 1.6, LF + 1.52), 30, "cut")), ("b5-0.15", *look((0.02, 2.90, LF + 1.14), (0.0, 1.6, LF + 1.50), 33)),
    ("b5-0.15", *look((-2.7, -7.4, 1.20), (-2.35, -13.0, 2.85), 25, "cut")), ("b6-0.15", *look((-2.9, -6.7, 1.25), (-2.75, -13.0, 2.85), 24)),
    ("b6-0.15", *look(WIN, (-0.85, -9.0, 0.95), 24, "cut")), ("b7-0.15", *look((-0.225, 0.38, LF + 1.14), (-0.85, -9.0, 0.98), 25)),
    ("b7-0.15", *look((-1.4, -4.8, 1.25), (2.6, -14.0, 5.0), 23, "cut")), ("b8-0.15", *look((-1.2, -5.0, 1.25), (2.9, -14.0, 4.3), 24)),
    ("b8-0.15", *look((4.55, -9.35, 1.30), (4.35, -12.4, 0.98), 31, "cut")), ("b9-0.15", *look((3.60, -9.45, 1.26), (3.80, -12.4, 1.00), 32)),
    ("b9-0.15", *look(BED, ASK, 25, "cut")), ("c1_e", *look(BED2, ASK, 26)),
    ("w1-0.10", *look((0.0, 3.26, LF + 1.11), (0, 0, LF + 1.26), 26, "cut")), ("rw1", *look((0.0, 3.30, LF + 1.08), (0, 0, LF + 1.36), 26)),
    ("rw1", *look(BED2, ASK, 26, "cut")), ("d1-0.10", *look(BED2, ASK, 26)),
    ("d1-0.10", *look(WIN, (-0.30, -9.0, 0.60), 25, "cut")), ("d2-0.15", *look((-0.225, 0.40, LF + 1.13), (-0.30, -9.0, 0.60), 26)),
    ("d2-0.15", *look((0.0, 3.36, LF + 1.02), (0, 0, LF + 1.12), 27, "cut")), ("d3-0.15", *look((0.0, 3.38, LF + 0.98), (0, 0, LF + 1.10), 27)),
    ("d3-0.15", *look(WIN, (-0.40, -9.0, 0.75), 23, "cut")), ("d4-0.15", *look((-0.225, 0.36, LF + 1.14), (-0.42, -9.0, 0.78), 25)),
    ("d4-0.15", *look((0.60, 3.16, LF + 1.04), (0.92, 2.52, LF + 0.60), 31, "cut")), ("k3-0.20", *look((0.62, 3.12, LF + 1.02), (0.91, 2.54, LF + 0.64), 33)),
    ("k3-0.20", *look(BED, ASK, 25, "cut")), ("c2_e", *look(BED2, ASK, 26)),
    ("w2-0.10", *look((-2.95, -3.9, 1.72), (-3.05, -6.2, 1.45), 29, "cut")), ("k4-0.20", *look((-3.00, -4.25, 1.70), (-3.05, -6.2, 1.44), 30)),
    ("k4-0.20", *look((0.0, 3.26, LF + 1.11), (0, 0, LF + 1.26), 26, "cut")), ("rw2", *look((0.0, 3.30, LF + 1.08), (0, 0, LF + 1.36), 26)),
    ("rw2", *look(BED2, ASK, 26, "cut")), ("e1-0.10", *look(BED2, ASK, 26)),
    ("e1-0.10", *look((0.0, 3.20, LF + 1.12), (0, 0, LF + 1.32), 27, "cut")), ("e2-0.15", *look((0.0, 3.05, LF + 1.14), (0, 0, LF + 1.42), 29)),
    ("e2-0.15", *look((0.10, -0.10, LF + 1.78), (0.0, -1.80, 1.62), 24, "cut")), ("over-0.10", *look((0.09, -0.10, LF + 1.74), (0.0, -1.80, 1.50), 24)),
    ("over-0.10", *look((3.5, -4.5, 1.55), (0.0, -1.55, 1.85), 28, "cut")), ("e3-0.15", *look((3.2, -4.3, 1.60), (0.0, -1.55, 1.90), 31)),
    ("e3-0.15", *look(WIN, (-0.15, -9.0, 0.55), 25, "cut")), ("e4-0.15", *look((-0.225, 0.38, LF + 1.13), (-0.15, -9.0, 0.55), 26)),
    ("e4-0.15", *look(WIN, (-0.30, -9.0, 0.40), 23, "cut")), ("f1-0.15", *look((-0.225, 0.36, LF + 1.14), (-0.25, -9.0, 0.40), 25)),
    ("f1-0.15", *look((0.0, 3.36, LF + 1.02), (0, 0, LF + 1.14), 27, "cut")), ("knocked", *look((0.0, 3.36, LF + 1.02), (0, 0, LF + 1.14), 28)), ("f3-0.15", *look((0.0, 3.00, LF + 1.10), (0, 0, LF + 1.18), 34)),
    ("f3-0.15", *look((0.10, -0.10, LF + 1.78), (0.0, -1.80, 1.62), 24, "cut")), ("k7-0.20", *look((0.08, -0.08, LF + 1.72), (0.0, -1.60, 2.05), 25)),
    ("k7-0.20", *look(BED, AT, 25, "cut")), ("end", *look((0.0, 3.26, LF + 1.11), (0, 0, LF + 1.26), 26)),
]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)

EP = dict(
    slug="kratt", look="rehe", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA, cap_y=[("b2-0.15", "b3-0.15", 430)],
    spoken={},
    black=[("got1+1.60", "rw1"), ("got2+1.60", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.75", "rw2")],
    choices=[dict(id="c1", title="WHAT DO YOU SAY?", a="TAKE THE NIGHT OFF", b="SHOVEL THE SNOW", wrong="a", rewind="rw1", again="d1-0.15"),
             dict(id="c2", title="WHAT DO YOU SAY?", a="FETCH WATER IN A SIEVE", b="BUILD A LADDER OF BREAD", wrong="a", rewind="rw2", again="e1-0.15")],
    pairs=[("head", "bed"), ("trunk", "bed"), ("armr", "bed"), ("arml", "bed"), ("legr", "bed"), ("legl", "bed"), ("head", "armr"), ("head", "arml"), ("trunk", "armr"), ("trunk", "arml"), ("armr", "arml"), ("head", "ladder"), ("trunk", "ladder"), ("legr", "ladder"), ("legl", "ladder"),
           ("sieve", "head"), ("sieve", "trunk"), ("sieve", "armr"), ("sieve", "arml"), ("sieve", "bed"), ("cup", "myr"), ("head", "myl"), ("head", "myr"), ("one", "trunk"), ("one", "legr"), ("legr", "legl"), ("legr", "armr"), ("legl", "arml")],
    mix=[
        # from the pillow
        ("snow_night", "0", "b1-0.15", 0.24, LOOP), *[("rake_tap", f"{n}.12", f"{n}.88", 0.34, ONE) for n in range(5)], ("pot_tilt", "a2-0.40", "a2+0.40", 0.24, ONE),
        # how I made it
        ("arctic_wind", "b1-0.15", "b3-0.15", 0.20, LOOP), ("pot_set", "pot-0.30", "pot+1.20", 0.62, ONE), ("broom_in", "broom-0.18", "broom+0.82", 0.58, ONE), ("rake_in", "rake+0.14", "rake+1.40", 0.62, ONE),
        *[("snow_drop", f"drops+{x:.2f}", f"drops+{x + 0.48:.2f}", 0.62, ONE) for x in (0.12, 0.62, 1.12)], ("coal_wake", "opened-0.18", "opened+2.20", 0.62, ONE), ("pot_tilt", "opened+0.72", "opened+1.60", 0.40, ONE),
        # it works, and it stops working
        ("snow_night", "b3-0.15", "b5-0.15", 0.26, dict(fade=0.05, fadein=0.03, start=3.0)), ("shovel_row", "b3-0.10", "b4-0.15", 0.26, dict(fade=0.05, fadein=0.05, lp=2400)),
        ("bed_creak", "b4-0.10", "b4+2.40", 0.34, ONE), ("coal_wake", "starts-0.14", "starts+1.60", 0.44, dict(loop=False, fade=0.3, fadein=0.01)),
        # the wood, the barn
        ("snow_night", "b5-0.15", "b6-0.15", 0.16, dict(fade=0.05, fadein=0.03, start=6.0)), ("axe_row", "b5-0.15", "b6-0.15", 0.50, dict(loop=False, fade=0.04, fadein=0.002)), *[("tree_down", f"b5+{x:.2f}", "b6-0.15", 0.44, dict(loop=False, fade=0.05, fadein=0.002)) for x in (0.10, 0.45, 0.75, 1.15, 1.45, 1.75)], ("tree_cry", "b5+2.95", "b6-0.15", 0.46, dict(loop=False, fade=0.04, fadein=0.01)),
        ("arctic_wind", "b6-0.15", "b7-0.15", 0.34, dict(fade=0.05, fadein=0.05, start=5.0)), ("snow_night", "b7-0.15", "b8-0.15", 0.16, dict(fade=0.05, fadein=0.03, start=2.0)), ("fire_fly", "b7-0.15", "b8-0.15", 0.62, dict(loop=False, fade=0.08, fadein=0.05)),
        ("arctic_wind", "b8-0.15", "b9-0.15", 0.20, dict(fade=0.05, fadein=0.05, start=9.0)), ("body_fall", "b8-0.10", "b8+1.60", 0.40, ONE),
        # the first question
        ("snow_night", "b9-0.15", "w1-0.10", 0.22, dict(fade=0.05, fadein=0.03, start=4.0)), ("rake_tap", "36.12", "36.88", 0.24, ONE), ("rake_tap", "37.12", "37.88", 0.24, ONE), ("pot_tilt", "k1-0.42", "k1+0.40", 0.34, ONE),
        ("snow_night", "w1-0.10", "got1+0.10", 0.22, dict(fade=0.05, fadein=0.03, start=7.0)), ("pot_tilt", "k2-0.92", "k2-0.06", 0.50, ONE), ("pot_tilt", "start-0.28", "start+0.58", 0.50, ONE), ("kratt_come", "got1", "got1+2.08", 0.78, dict(loop=False, fade=0.05, fadein=0.01)),
        ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE), ("snow_night", "rw1+1.6", "d1-0.10", 0.22, dict(fade=0.05, fadein=0.2, start=4.0)),
        # the snow
        ("snow_night", "d1-0.10", "d2-0.15", 0.24, dict(fade=0.05, fadein=0.03, start=1.0)), ("shovel_row", "d1-0.10", "d2-0.15", 0.50, dict(fade=0.04, fadein=0.002)), ("shovel_in", "d2-0.15", "d3-0.15", 0.31, dict(fade=1.4, fadein=0.03)), ("old_sleep", "slept+0.10", "d3-0.15", 0.30, dict(loop=False, fade=0.8, fadein=0.3)),
        ("hollow_night", "d3-0.05", "d4-0.15", 0.14, dict(fade=0.05, fadein=0.5)), ("pot_tilt", "stopped-0.18", "stopped+0.70", 0.42, ONE),
        ("curtain_wind", "d4-0.15", "k3-0.20", 0.12, dict(fade=0.05, fadein=0.05)), ("cup_down", "d4+0.30", "d4+1.10", 0.24, dict(loop=False, fade=0.2, fadein=0.01)), ("ice_take", "frozen-0.10", "frozen+1.60", 0.40, dict(loop=False, fade=0.4, fadein=0.02)),
        # the second question
        ("hollow_night", "k3-0.20", "w2-0.10", 0.16, dict(fade=0.05, fadein=0.05, start=5.0)), ("pot_tilt", "k3-0.30", "k3+0.50", 0.30, ONE),
        ("arctic_wind", "w2-0.10", "k4-0.20", 0.20, dict(fade=0.05, fadein=0.05, start=3.0)), ("water_out", "w2+0.10", "w2+0.95", 0.26, dict(loop=False, fade=0.3, fadein=0.05)), ("sieve_pour", "w2+0.90", "w2+4.10", 0.44, dict(loop=False, fade=0.3, fadein=0.05)),
        ("sieve_pour", "w2+3.60", "cold+0.45", 0.30, dict(loop=False, fade=0.5, fadein=0.2, rate=1.1)), ("ice_take", "cold-0.10", "cold+1.88", 0.62, ONE), ("pot_tilt", "cold+0.66", "cold+1.50", 0.40, ONE),
        ("hollow_night", "k4-0.20", "got2+0.10", 0.18, dict(fade=0.05, fadein=0.05, start=2.0)), ("cloth_tilt", "k4-0.10", "k4+0.90", 0.26, dict(loop=False, fade=0.3, fadein=0.02)), ("kratt_come", "got2", "got2+2.08", 0.80, dict(loop=False, fade=0.05, fadein=0.01)), ("pot_set", "got2-0.10", "got2+1.30", 0.30, ONE),
        ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE), ("hollow_night", "rw2+1.6", "e2-0.15", 0.17, dict(fade=0.05, fadein=0.2, start=6.0)), ("pot_tilt", "k5-0.46", "k5+0.40", 0.50, ONE),
        # the ladder
        ("snow_night", "e2-0.15", "e3-0.15", 0.22, dict(fade=0.05, fadein=0.03, start=5.0)), ("crust_steps", "e2-0.15", "broke", 0.46, dict(loop=False, fade=0.03, fadein=0.002)), ("crust_snap", "broke", "broke+1.78", 0.66, ONE), ("snow_steps", "broke+0.95", "over-0.10", 0.24, dict(loop=False, fade=0.1, fadein=0.05)),
        ("crust_steps", "over-0.10", "e3-0.15", 0.40, dict(fade=0.05, fadein=0.002, rate=1.6)), *[("crust_snap", f"over{x - 0.10:+.2f}", f"over{x - 0.10 + n:+.2f}", g, dict(loop=False, fade=0.08, fadein=0.002)) for x, n, g in ((0.79, 1.09, 0.62), (1.73, 0.89, 0.60), (2.49, 0.73, 0.58), (3.09, 0.61, 0.56), (3.57, 0.51, 0.54), (3.96, 0.42, 0.52), (4.30, 0.42, 0.50), (4.64, 0.42, 0.48))],
        ("burn_run", "e3-0.15", "e4-0.15", 0.66, dict(loop=False, fade=0.10, fadein=0.01)), ("coal_wake", "e3-0.30", "e3+1.80", 0.46, dict(loop=False, fade=0.4, fadein=0.02)),
        # free
        ("arctic_wind", "e4-0.15", "f1-0.15", 0.24, dict(fade=0.05, fadein=0.05, start=7.0)), ("flakes_melt", "e4+0.10", "f1-0.15", 0.16, dict(loop=False, fade=0.4, fadein=0.3)),
        ("hollow_night", "f1-0.15", "f3-0.15", 0.15, dict(fade=0.05, fadein=0.05, start=1.0)), ("old_sleep", "f1+0.20", "knocked-0.05", 0.32, dict(loop=False, fade=0.05, fadein=0.3)), ("rake_glass", "knocked", "knocked+1.55", 0.66, ONE), ("breath_in", "knocked+1.40", "knocked+2.90", 0.22, dict(loop=False, fade=0.5, fadein=0.1)),
        ("crust_steps", "f3-0.15", "k6-0.15", 0.50, dict(loop=False, fade=0.08, fadein=0.002)), ("hollow_night", "f3-0.15", "k7-0.20", 0.18, dict(fade=0.05, fadein=0.05, start=8.0)), ("crust_bite", "k6-0.20", "k6+0.60", 0.30, dict(loop=False, fade=0.3, fadein=0.01)),
        ("snow_night", "k7-0.20", "end", 0.26, dict(fade=0.05, fadein=0.03, start=2.0)), ("hearth", "k7-0.20", "end", 0.14, dict(fade=0.05, fadein=0.05, lp=2600)), *[("rake_tap", f"{n}.12", f"{n}.88", 0.36, ONE) for n in (139, 140, 141, 142)],
    ],
    sound=dict(drone=[("0", 0.34), ("b1-0.15", 0.16), ("b3-0.15", 0.30), ("b5-0.15", 0.20), ("b9-0.15", 0.40), ("w1-0.10", 0.50), ("rw1", 0.24), ("d2-0.15", 0.18), ("d3-0.15", 0.34), ("k3-0.20", 0.42), ("w2-0.10", 0.30), ("k4-0.20", 0.52), ("rw2", 0.24), ("e3-0.15", 0.44), ("e4-0.15", 0.10), ("f1_e", 0.12), ("knocked", 0.44), ("end", 0.42)],
               booms=[("opened", 0.40), ("starts", 0.40), ("b9-0.15", 0.30), ("got1+0.55", 0.50), ("got2+0.55", 0.50), ("e3-0.15", 0.44), ("knocked+1.40", 0.36), ("k7-0.20", 0.40)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[]),
    say=[
        dict(id="a1", text="It does everything I say.", pre=0.45, post=0.40),
        dict(id="a2", text="The trouble is, I've run out of things to say.", post=0.70),
        dict(id="b1", text="I built it out of old farm tools. A pot. A broom. A rake.", post=0.55, marks={"pot": "pot", "broom": "broom", "rake": "rake"}),
        dict(id="b2", text="Three drops of blood at the crossroads, and it opened its eyes.", post=0.95, marks={"drops": "Three", "opened": "opened"}),
        dict(id="b3", text="Everybody here knows the rule. It must never run out of work.", post=0.35),
        dict(id="b4", text="Because then, it starts on you.", post=0.55, marks={"starts": "starts"}),
        dict(id="b5", text="The first night I said, chop the wood.", post=1.00),
        dict(id="b6", text="In the morning, there was no forest.", post=0.75),
        dict(id="b7", text="The second night I said, fill the barn.", post=0.55),
        dict(id="b8", text="I never asked whose it was.", post=0.75),
        dict(id="b9", text="The third night, I had nothing left.", post=0.60),
        dict(id="k1", text="What is my work?", voice="kratt", post=0.50),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="Rest, I said. Take the night off.", pre=0.1, post=0.90),
        dict(id="k2", text="No work. ... Then I start on you.", voice="kratt", post=0.10, marks={"start": "Then"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="d1", text="Shovel the snow, I said. And it was still snowing.", pre=1.7, post=0.60),
        dict(id="d2", text="So it shoveled all night. And I slept. For the first time in a week.", post=0.50, marks={"slept": "slept"}, gain=1.25),
        dict(id="d3", text="Then it got quiet. The snow had stopped.", post=0.60, marks={"stopped": "stopped"}),
        dict(id="d4", text="It was so cold, the water had frozen in my cup.", post=0.95, marks={"frozen": "frozen"}),
        dict(id="k3", text="Done. ... What is my work?", voice="kratt", post=0.50),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="Water, I said. In a sieve. Nobody can do that. ... Unless it's cold enough.", pre=0.1, post=0.80, marks={"cold": "Unless"}, gain=1.75),
        dict(id="k4", text="Done. ... Now you.", voice="kratt", pre=0.35, post=0.10),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="e1", text="A ladder, I said. Made of bread.", pre=1.7, post=0.55, gain=1.7),
        dict(id="k5", text="Bread?", voice="kratt", post=0.70),
        dict(id="e2", text="Every step broke. So it started over. And over. Faster, and faster.", post=0.35, marks={"broke": "broke", "over": "over"}),
        dict(id="e3", text="Until it caught fire.", post=1.30),
        dict(id="e4", text="In the morning, there was a black ring in the snow. And I was free.", post=0.75, marks={"free": "free"}),
        dict(id="f1", text="That night, I slept like a stone.", post=0.90),
        dict(id="f2", text="Until something knocked. ... At my window. Upstairs.", post=1.10, marks={"knocked": "knocked"}),
        dict(id="f3", text="The fire had toasted the bread.", post=0.80),
        dict(id="k6", text="Done.", voice="kratt", post=0.70),
        dict(id="k7", text="What is my work?", voice="kratt", pre=0.2, post=0.45),
        dict(id="f4", text="Quick. Give me a job that never ends.", post=2.00),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
