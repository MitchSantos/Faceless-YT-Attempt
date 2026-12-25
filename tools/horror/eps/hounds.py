"""Nightmare Minutes EP57, decision: There Are Dogs Barking Above the Trees. One of Them Is My Brother (after the Wild Hunt of Mecklenburg). No gore.
Folklore (docs/horror/SLATE.md, story 57): whoever meets the hunt keeps to the middle of the road; one lies down and lets it pass; a farmer won a pulling match
against the hunter in the clouds by winding the chain round an oak; the dogs of the hunt were people once. The brother, the scarf, the hundred and the trade are ours.
The first line belongs to one brother and then to the other. The last picture is the first one. Red is only the scarf."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

HOOK = ((0.25, -10.2, 1.5), (0.0, 4.0, 11.0), 24)               # the first and the last picture
ASK = ((0.05, -11.0, 1.45), (0.0, 0.0, 3.1), 22)
FACE = (-0.75, -1.25, -0.15)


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


SHOTS = (("0", "b1-0.15", "hook"), ("b1-0.15", "one-0.12", "hunt"), ("one-0.12", "hundred-0.12", "horn"), ("hundred-0.12", "b2-0.15", "pack"), ("b2-0.15", "b3-0.15", "line"), ("b3-0.15", "b4-0.15", "poster"),
         ("b4-0.15", "b5-0.15", "oak"), ("b5-0.15", "k0-0.15", "call"), ("k0-0.15", "w1", "ask1"), ("w1", "got1", "woods"), ("got1", "rw1", "paws1"), ("rw1", "d1-0.15", "ask1"), ("d1-0.15", "d2-0.15", "lie"),
         ("d2-0.15", "h1-0.15", "pass"), ("h1-0.15", "d3-0.15", "ground"), ("d3-0.15", "h2-0.15", "bro"), ("h2-0.15", "d4-0.15", "deal"), ("d4-0.15", "took-0.12", "fall"), ("took-0.12", "k1-0.15", "rise"), ("k1-0.15", "w2", "ask2"),
         ("w2", "rw2", "held"), ("rw2", "e1-0.15", "ask2"), ("e1-0.15", "three-0.10", "wind1"), ("three-0.10", "times+0.25", "wind2"), ("times+0.25", "mid-0.55", "wind3"), ("mid-0.55", "e2-0.15", "middle"),
         ("e2-0.15", "again-0.12", "pull1"), ("again-0.12", "third-0.12", "pull2"), ("third-0.12", "e3-0.15", "pull3"), ("e3-0.15", "h3-0.15", "feet"), ("h3-0.15", "f1-0.15", "prize"), ("f1-0.15", "f2-0.10", "dog"), ("f2-0.10", "h4-0.15", "boy"),
         ("h4-0.15", "h5-0.15", "left"), ("h5-0.15", "f3-0.15", "paws"), ("f3-0.15", "f4-0.15", "tie"), ("f4-0.15", "f5-0.12", "above"), ("f5-0.12", "f6-0.15", "among"), ("f6-0.15", "end+9", "last"))
SKY = ("hunt", "horn", "pack", "above", "among")                # high above the trees


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import allee as M
    import birch as BI
    import eire as E
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 900
    st.cam_o.data.dof.use_dof = True
    st.cam_o.data.dof.aperture_fstop = 5.6
    st.storm = M.Storm(sc)
    m = st.m = M.mats()
    rng = random.Random(5)
    st.land, st.oak, st.poster, st.blow = M.Allee(m, rng), M.Oak(m), M.poster(m), M.Blow(m)
    st.pack, st.dog, st.scarf = M.Pack(sc, m, 60), M.Hound(sc, m, 42000, 4, eye="broeye", name="bro"), M.Scarf("ds", m)
    st.wode, st.chain, st.boy, st.torch, st.paws = M.Wode(sc, m), M.Chain(m, 260), M.Boy(m), M.Torch(sc, m), M.Paws(sc, m)
    st.pw = [o.matrix_world.copy() for o in st.poster]
    st.my = {k: M.myhand("my_" + k, m, s) for k, s in (("l", -1), ("r", 1))}
    st.me = M.me(m)
    st.roll, st.tie = M.Scarf("ns", m), [M.Strip(f"nt{k}", m["knitr"], 0.5, 0.10) for k in range(2)]
    st.puff, st.spark = E.Puffs("puff", 18, 0.9), E.Specks("spark", 90, m["spark"], 0.010, 7, 0.25)
    w = sc.world.node_tree
    bg = next(n for n in w.nodes if n.type == "BACKGROUND")
    ray, mr = w.nodes.new("ShaderNodeLightPath"), w.nodes.new("ShaderNodeMapRange")
    w.links.new(ray.outputs["Is Camera Ray"], mr.inputs["Value"]), w.links.new(mr.outputs["Result"], bg.inputs["Strength"])
    mr.inputs["To Max"].default_value = 1.0
    st.amb = mr.inputs["To Min"]
    st.says = BI.words(EP["slug"], tuple(q["id"] for q in EP["say"] if q.get("voice") == "wode"))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.hero = V3((0, 0, 0))
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 48
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector as V3
    o = st.area[k]
    o.data.energy, o.data.size, o.data.color = e, size, col
    o.matrix_world = Matrix.Translation(p) @ (V3(q) - V3(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


ICE, WARM = (0.62, 0.77, 1.0), (1.0, 0.88, 0.72)
FLASH = (("a2-0.55", 0.5), ("horn+0.30", 0.9), ("k0-1.30", 0.6), ("got1", 0.7), ("landed", 0.5), ("got2+0.20", 0.8), ("again+0.25", 0.7), ("third+0.70", 1.0), ("f2-0.10", 1.5), ("five", 1.5), ("f5+0.4", 0.6))


def animate(st, f):
    import bpy
    import numpy as np
    import allee as M
    import birch as BI
    import bengal as B
    from mathutils import Matrix, Vector as V3
    T, t, cam = st.T, f["t"], f["cam"]
    name, a, b = shot(T, t)
    c = tuple(cam.translation)
    S, C, PI, tr, rot = math.sin, math.cos, math.pi, M.tr, M.rot
    g = math.radians
    Dv = lambda *p: cam.to_3x3() @ V3(p)    # noqa: E731
    L = lambda *p: cam @ V3(p)    # noqa: E731
    dog, wo, boy, view = st.dog, st.wode, st.boy, st.sc.view_settings
    end = T("end")
    clock = t - end if name == "last" else t                    # the last picture runs into the first one
    u = t - a

    def oak(*q):
        st.oak.pull(*q)
        for o, W in zip(st.poster, st.pw):
            o.matrix_world = st.oak.M @ W

    # ---- everything away
    for k in range(4):
        st.area[k].data.energy = 0.0
    dog.hide(), st.scarf.hide(), wo.hide(), boy.hide(), st.chain.set(), st.torch.set(), st.paws.set(), st.pack.set(), st.roll.hide(), st.spark.set(None), oak(0.0)
    for q in st.tie:
        q.hide()
    for h in st.my.values():
        h.place()
    st.me.hide()
    for i in range(18):
        st.puff.set(i, (0, 0, -300), c, 0.1, 0.0, (1, 1, 1), 0.0)
    st.cam_o.data.dof.aperture_fstop = 5.6

    # ---- the weather
    fl = sum(k * max(0.0, 1 - (t - T(m_)) / 0.42) ** 1.5 * (0.55 + 0.45 * (int((t - T(m_)) * 24) % 5 != 2)) for m_, k in FLASH if T(m_) <= t < T(m_) + 0.42)
    st.storm.set(clock, flash=0.30 * fl)
    st.amb.default_value = 2.0 + 2.2 * fl
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 1.0 + 1.6 * fl, (0.66, 0.78, 1.0), 0.05
    st.sun.matrix_world = (-M.MOON * V3((1, 1, 1.3))).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    view.exposure = 0.92
    st.blow.set(clock, c, 0.0 if name in SKY or name in ("deal", "left", "wind1", "wind2", "wind3", "poster", "held") else 0.75, box=(7.0, 9.0, 4.2) if name != "hook" else (9, 12, 9))

    # ---- helpers
    def runner(i, x, y, z, head, d, s=1.0, tip=0.0, roll=0.0):
        return tr((x, y, z)) @ rot(g(head), 4, "Z") @ rot(tip, 4, "X") @ rot(roll, 4, "Y") @ Matrix.Scale(s, 4), d + i * 0.733

    rr = [((i * 0.6180) % 1, (i * 0.7549) % 1, (i * 0.3345) % 1) for i in range(60)]

    def stream(q):
        """Across the sky above the oak, from right to left. q: seconds since the first picture."""
        out = []
        for i in range(56):
            p, s, w = rr[i]
            o = -3.4 + 10.4 * (i + 0.5 * p) / 56
            x = 12.0 - 7.6 * (q - o)
            if -16 < x < 15:
                out.append(runner(i, x, -2.2 + 4.0 * s, 14.3 + 4.6 * w + 0.22 * S(3 * q + i), 270 + 8 * S(i), 7.6 * q, 1.35, 0.0))
        return out

    def with_scarf(x, y, z, head, d, s=1.35, wind=0.9, fly=(1, 0, 0.12), look_=(0, 0), low=0.35, jaw=0.25):
        dog.pose(x, y, head, dist=d, gait="run", low=low, jaw=jaw, look=look_, s=s, t=t, z=z)
        st.scarf.on_dog(dog, clock, fly, wind)

    def boots(x, y, turn, steps=None, lift=0.0, sway=0.0):
        """My own legs under me. steps: ((from x, from y, start, stop) for each foot)."""
        X_ = tr((x, y, M.gz(x, y) + lift)) @ rot(turn, 4, "Z")
        feet = [(-0.10, -0.02, 0.0, 0.0), (0.10, -0.02, 0.0, 0.0)]
        if steps:
            I = X_.inverted()
            for i, (x0, y0, x1, y1, s0, s1) in enumerate(steps):
                k = ease(t, s0, s1)
                q = I @ V3((x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, M.gz(x, y)))
                feet[i] = (q.x / st.me.k, q.y / st.me.k, 0.10 * S(PI * k), 0.35 * S(PI * k))
        if lift > 0:
            feet = [(-0.09, 0.10 * S(2.3 * t) * sway, 0.05, 0.5), (0.09, -0.12 * S(2.3 * t + 1) * sway, 0.08, 0.6)]
        st.me.pose(X_, feet=tuple(feet), hands=(("swing", 0.1), ("swing", -0.1)))

    def fist(h, G, A, out, s):
        """A fist round something that runs along A, the forearm pointing from me along out."""
        A, out = V3(A).normalized(), V3(out)
        F = (out - A * out.dot(A)).normalized()
        n = A.cross(F) * s
        h.set((1.02, 1.05, 1.08, 1.12), 0.85)
        h.place(B.grip(V3(G) - F * 0.066 - n * 0.022, F, n))

    def sparks(P, q, n=70, v=2.6, seed=1):
        """q seconds after something struck the ground or the bark at P."""
        if not 0 <= q < 0.8:
            return
        r = np.random.default_rng(seed)
        d = r.normal(size=(90, 3)) * (1, 1, 0.8)
        d[:, 2] = np.abs(d[:, 2]) + 0.3
        d *= v * r.uniform(0.3, 1, (90, 1)) / np.linalg.norm(d, axis=1)[:, None]
        p = np.array(tuple(P)) + d * q + np.array((0, 0, -4.9)) * q * q
        p[(r.random(90) * 0.8 < q) | (np.arange(90) >= n) | (p[:, 2] < 0.01)] = (0, 0, -300)
        st.spark.set(p, 0.0)

    def smoke(P, q, k=1.0, up=0.5, side=(0.3, 0.1, 0)):
        for i in range(12):
            w = q - 0.09 * i
            if w > 0:
                r = rr[i]
                p = V3(P) + V3(((r[0] - 0.5) * 0.7, -0.10 - 0.12 * r[1], (r[2] - 0.5) * 0.25)) + V3(side) * w + V3((0, 0, up * w))
                st.puff.set(i, p, c, 0.14 + 0.36 * min(w, 1.6), float(0.050 * k * ease(w, 0, 0.25) * (1 - ease(w, 0.7, 2.2))), (0.30, 0.36, 0.46), 0.6)

    jaw = BI.talk(st.says, t)
    hold = (-0.36, -0.34, 1.75)

    # ---- the shots
    if name in ("hook", "last"):
        st.pack.set(stream(clock))
        x = 4.4 * (3.9 - clock)                                 # he runs a little apart from the others
        if -16 < x < 16:
            with_scarf(x, -3.5, 12.6 + 0.15 * S(3 * clock), 270, 7.6 * clock, 2.3, fly=(1, 0.05, 0.10))
            fill(st, 1, (x - 0.8, -10.5, 18.5), (x, -3.5, 14.3), 1.0, 1000, ICE)
        if name == "last":                                      # he stands under the oak and listens
            boy.up(0.10, -7.7, PI, t=t, wind=0.3, fly=(0.8, 0.2, 0), head=0.0, nod=-0.10 * ease(t, b - 20, b), face=dict(lids=1, smile=0.0))
            boy.sc.hide()
            st.torch.set((0.42, -7.5, 0.62), (0.15, -1.0, 0.8), 70, 50)
            fill(st, 0, (1.4, -9.4, 2.2), (0.1, -7.7, 0.8), 0.8, 7, ICE)
        elif t < T("a1") + 9:
            st.torch.set((0.5, -10.0, 1.1), (0.0, -0.5, 1.5), 90, 60)
    elif name in ("hunt", "horn", "pack"):
        y0 = 62 - 9.0 * u - {"hunt": 0, "horn": 30, "pack": 44}[name]
        z0 = 21.0 + 0.25 * S(1.7 * t)
        if name != "pack":
            wo.ride(x=0.0, y=y0, z=z0, heading=0, dist=9.0 * t, run=1.0, wind=0.9, t=t, neck=4)
            if name == "horn":
                wo.sit(cam=c, t=t, wind=0.9, hold=(-0.02, -0.345, 2.155), side=-1, look=(4, -12), thing="horn")
                e = wo.eye
                fill(st, 0, e + V3((-2.2, -2.6, 0.3)), e, 1.0, 70, ICE)
            else:
                wo.sit(cam=c, t=t, wind=0.9, hold=hold, side=-1)
        out = []
        for i in range(60):
            p, s, w = rr[i]
            sd = -1 if i % 2 else 1
            if name == "hunt":
                X_, Y_, Z_ = sd * (1.5 + 6.5 * p) + 0.8 * S(i), 5.0 - 13 * s, 18.4 + 2.6 * w - 0.9 * s
            elif name == "horn":
                X_, Y_, Z_ = sd * (1.7 + 5.5 * p), 7.0 - 7.5 * s, 18.6 + 2.8 * w
            else:                                               # they overtake the camera
                X_, Y_, Z_ = sd * (0.75 + 4.6 * p), 26 * ((s + 0.0) % 1) - 2.0 - 5.5 * u, 19.6 + 2.9 * w + 0.5 * p
            if name == "pack" and Y_ < -12.4 + 0.6:
                continue
            out.append(runner(i, X_, y0 + Y_ + 0.3 * S(2 * t + i), Z_ + 0.18 * S(4 * t + 2 * i), 4 * S(i), 9.0 * t, 1.1))
        st.pack.set(out)
        if name == "pack":
            d = 6.5 - 5.0 * (t - T("always") + 0.9)
            with_scarf(-0.62, y0 + d, 20.75, -4, 9.0 * t, 1.1, fly=(0.1, 1, 0.15))
            fill(st, 0, (c[0] + 1.2, c[1] - 0.4, c[2] + 0.6), (-0.5, y0 + d - 0.6, 21.4), 0.8, 42, ICE)
        view.exposure = 1.0
    elif name == "line":
        k0, k1 = T("mid0") - 0.95, T("mid0") + 0.05
        x = path(t, (k0, 0.62), (k1 + 0.15, 0.0))
        boots(x, -22.32, PI, ((0.72, -21.98, 0.10, -21.98, k0 + 0.45, k1 + 0.05), (0.52, -21.98, -0.10, -21.98, k0, k0 + 0.55)))
        st.torch.set((x + 0.22, -21.95, 1.12), (x * 0.6, -20.7, 0.0), 24, 62)
        q = t - T("only") + 0.55
        if q > 0:                                               # what flies over me: only shadows
            out = []
            for i in range(22):
                p, s, w = rr[i]
                y = -19 + 15 * s + 9 - 8.0 * q * 1.6
                P = V3((-2.6 + 5.0 * p, y, 0)) + M.MOON * V3((1, 1, 1.3)) * (7.0 + 2.0 * w)
                out.append(runner(i, P.x, P.y, P.z, 0, 8 * t, 1.2))
            st.pack.set(out)
    elif name == "poster":
        s = 0.05 * S(1.3 * t)
        st.torch.set((c[0] + 0.32, c[1] - 0.15, c[2] - 0.32), (0.02 + s, -0.8, 1.72 + 0.4 * s), 26, 58)
        st.hero = V3((0, -0.88, 1.74))
    elif name == "oak":
        s = 0.35 * S(0.9 * t)
        st.torch.set((c[0] + 0.25, c[1], 1.12), (s, -0.8, 1.45), 170, 40)
        st.hero = V3((0, -1, 1.6))
    elif name in ("call", "ask1", "ground", "bro"):
        if name in ("call", "ask1"):
            h0, q = T("k0") - 1.35, min(t, T("c1"))             # they come down out of the clouds, over the oak and round it
            if t >= T("rw1"):
                q = T("c1")
            q = q - h0
            out = []
            for i in range(60):
                p, s, w = rr[i]
                sd = -1 if i % 2 else 1
                y = 9.0 + 30 * (i / 60) - 7.4 * q
                y = max(y, -30)
                X_ = sd * (0.75 + 2.3 * p + 1.15 * math.exp(-((y - 0.5) / 3.2) ** 2))
                z = max(M.gz(X_, y), 0.55 * max(0, y - 1.5 + 1.5 * w) ** 1.05 + M.gz(X_, y))
                if y > -9.8:
                    out.append(runner(i, X_, y, z, 6 * S(i), 7.4 * q, 1.0, 0.28 * min(1, max(0, y - 1) / 4)))
            st.pack.set(out)
            y = 27.0 - 7.4 * q
            wo.ride(x=-1.15, y=y + 11, z=0.55 * max(0, y + 7) + 3.6, heading=0, dist=7.4 * q, run=1.0, wind=0.9, t=t)
            wo.sit(cam=c, t=t, wind=0.9, hold=hold, side=-1)
            s = 0.2 * S(1.4 * t)
            st.torch.set((c[0] + 0.25, c[1], 1.10), (s, -2.0, 0.6), 150, 66)
            fill(st, 0, (-3.4, -7.5, 2.6), (-2.0, -2.0, 0.6), 1.4, 95, ICE)
            fill(st, 1, (3.4, -7.5, 2.6), (2.0, -2.0, 0.6), 1.4, 95, ICE)
            view.exposure = 1.12
            st.hero = V3((0, -2, 1.6))
        else:
            wo.ride(x=-0.25, y=-6.6, heading=-8, amp=0, wind=0.45, t=t, neck=6 + 3 * S(0.8 * t), nod=3)
            wo.sit(cam=c, t=t, wind=0.45, hold=hold, side=-1, look=(4, 16), jaw=jaw)
            dog.pose(0.66, -7.75, -10, gait="stand", look=(-6, 4), t=t)
            st.scarf.on_dog(dog, t, (0.8, 0.3, 0.05), 0.25)
            fill(st, 0, (1.9, -10.4, 2.6), (-0.1, -6.8, 2.1), 1.2, 75, ICE)
            fill(st, 1, (0.0, -9.9, 1.4), (0.64, -8.5, 0.85), 0.5, 24, ICE)
            st.hero = V3(dog.head) if name == "bro" else wo.eye
            st.torch.set((0.95, -10.3, 0.026), (0.7, -8.2, 0.55), 22, 58, True)
    elif name == "woods":
        s = 0.12 * S(9.5 * t) * (1 - ease(t, T("so") - 0.9, T("so") - 0.4))
        st.torch.set(L(0.22, -0.30, -0.10), L(s + 0.1, -0.10 - 0.6 * abs(s), -5), 75 * (1 - 0.72 * ease(t, T("so") - 0.35, T("so") - 0.05)), 48)
        out = []
        for i, (x, y, h) in enumerate(EYES):                    # they have been standing here for some time
            out.append((tr((x, y, M.gz(x, y))) @ rot(math.atan2(c[0] * 0 + DEN[0] - x, -(DEN[1] - y)), 4, "Z") @ Matrix.Scale(h, 4), 0.95))
        st.pack.set(out)
        st.hero = V3((-19.5, -4.5, 1.0))
        fill(st, 0, (DEN[0] + 0.4, DEN[1] - 0.3, 2.2), (-18.4, -4.6, 0.8), 0.8, 20 * ease(t, T("so") - 0.35, T("so") + 0.1), ICE)
    elif name in ("paws1", "paws"):
        first = name == "paws1"
        X0, Y0, tn = (DEN[0], DEN[1], math.atan2(-(-19.5 - DEN[0]), -4.5 - DEN[1])) if first else (0.0, -7.05, 0.0)
        R = tr((X0, Y0, M.gz(X0, Y0))) @ rot(tn, 4, "Z")
        k = 0.05 * ease(t, a + 0.9, a + 1.25)
        five = first or t >= T("five")
        if five:
            st.paws.set(R @ tr((-0.105, 0.44, 0.012)) @ rot(PI + 0.05, 4, "Z"), R @ tr((0.105, 0.50 + k, 0.012 + 0.6 * k * S(PI * ease(t, a + 0.9, a + 1.25)))) @ rot(PI - 0.05, 4, "Z"))
        else:
            for h, s in ((st.my["l"], -1), (st.my["r"], 1)):
                q = 0.012 * S(23 * t + s)
                h.set((0.16, 0.12, 0.14, 0.20), 0.15)
                h.place(B.grip(L(s * 0.105 + q, -0.120, -0.44), Dv(-s * 0.14, 0.86, -0.42), Dv(0.0, 0.42, 0.90)))
        st.hero = R @ V3((0, 0.40, 0.08)) if five else L(0, 0, -0.46)
        fill(st, 0, R @ V3((0.55, 0.75, 1.15)), R @ V3((0, 0.5, 0.1)), 0.6, 8 if five else 3.5, ICE)
        st.torch.set(R @ V3((0.9, 0.1, 0.05 if first else 0.026)), R @ V3((-0.4, 0.9, 0.12)), 16, 64, not first)
    elif name == "lie":
        k0, k1 = a + 0.10, a + 1.25
        for h, s, d in ((st.my["l"], -1, 0.0), (st.my["r"], 1, 0.10)):
            q = ease(t, k0 + d, k0 + 0.75 + d)
            P = V3((s * 0.135, -10.42 + 0.02 * s, 0.034))
            F, n = V3((-s * 0.14, 1, 0.0)), V3((0, 0, -1))
            W1 = B.grip(P, F, n)
            W0 = B.grip(L(s * 0.17, -0.34, -0.42), Dv(-s * 0.1, 0.55, -0.80), Dv(0, -0.8, -0.55))
            h.set((0.05, 0.03, 0.04, 0.08), 0.10)
            h.place(W0.lerp(W1, q) if q < 1 else W1)
        r = ease(t, k0, k0 + 0.6)
        st.torch.set(V3((0.40, -10.7, 1.0)).lerp(V3((0.80, -10.15, 0.026)), r), V3((0.0, -9.0, 0.0)).lerp(V3((-0.9, -9.35, 0.06)), ease(t, k0 + 0.4, k1 + 0.5)), 30, 62, r >= 1)
        fill(st, 0, (0.0, -10.75, 0.75), (0.0, -10.35, 0.0), 0.35, 0.7 + 3.0 * (1 - r), ICE)
        st.hero = V3((0, -10.45, 0.02))
    elif name == "pass":
        s0 = T("stop0") - 0.55
        q = t - a
        out = []
        for i in range(60):
            p, s, w = rr[i]
            sd = -1 if i % 2 else 1
            y = 4.0 + 8.2 * (T("stop0") - 0.35 - a) * (i / 60) * 1.0 - 9.2 * q
            X_ = sd * (0.62 + 1.7 * p + 0.9 * math.exp(-(y / 3.0) ** 2))
            if -12.5 < y < 14:
                out.append(runner(i, X_, y, M.gz(X_, y), 5 * S(i), 9.2 * t, 1.0))
        st.pack.set(out)
        y = path(t, (s0 - 0.75, -0.6), (s0 + 0.55, -8.72))
        k = ease(t, s0 + 0.75, s0 + 1.55)
        if t > s0 - 0.75:
            v = 1 - ease(t, s0 + 0.2, s0 + 0.55)
            dog.pose(0.30 + 1.45 * math.exp(-(y / 3.0) ** 2), y, 5, dist=(y + 8.72) * -1.0, gait="run" if v > 0.5 else ("walk" if v > 0 else "stand"), look=(-14 * k, -30 * k), crouch=0.16 * k, t=t)
            st.scarf.on_dog(dog, t, (0.2, 1, 0.1), 0.15 + 0.6 * v)
        fill(st, 0, (1.3, -10.9, 1.0), (0.3, -9.0, 0.55), 0.6, 30, ICE)
        fill(st, 1, (-1.0, -10.6, 0.7), (0.3, -9.2, 0.6), 0.5, 9, WARM)
        st.torch.set((0.80, -10.15, 0.026), (-0.9, -9.35, 0.06), 30, 62, True)
        st.hero = V3(dog.head) if t > s0 else V3((0.3, -8.0, 0.4))
    elif name in ("deal", "left"):
        X_ = (0, -6.6, -35) if name == "deal" else (0.55, -9.4, 145)
        wo.ride(x=X_[0], y=X_[1], heading=X_[2], amp=0, wind=0.5, t=t, neck=10 + 2 * S(0.8 * t))
        wo.sit(cam=c, t=t, wind=0.5, hold=hold, side=-1, look=(10, 8 + 3 * jaw), tilt=0.05 * S(0.7 * t), jaw=jaw, lids=0.32 * ease(t, T("h2") + 0.2, T("h2") + 0.8) if name == "deal" else 0.0)
        e = wo.eye
        fill(st, 0, V3(c) + Dv(-0.9, 0.55, 0.0), e, 0.7, 17, ICE)
        fill(st, 1, V3(c) + Dv(1.3, -0.2, -0.6), e, 0.6, 7, WARM)
        st.hero = V3(e)
        st.cam_o.data.dof.aperture_fstop = 3.4
    elif name in ("fall", "rise"):
        G0 = V3((0.10, -9.15, 0.086))
        if name == "fall":
            wo.ride(x=-0.6, y=-6.2, heading=-4, amp=0, wind=0.5, t=t, neck=8)
            k = ease(t, T("landed") - 0.55, T("landed") - 0.25)
            wo.sit(cam=c, t=t, wind=0.5, hold=(0.42, -0.30 - 0.22 * S(PI * k), 1.72 + 0.34 * S(PI * k)), side=1, look=(6, 12))
            q = min(1.0, max(0.0, (t - T("landed") + 0.42) / 0.42))
            if t > T("landed") - 0.42:
                e = wo.G.lerp(G0, q) + V3((0, 0, 0.9 * S(PI * q)))
                n = [wo.G, wo.G.lerp(e, 0.35) + V3((0.16 * q, 0, -0.25 * q + 0.35 * S(PI * q))), wo.G.lerp(e, 0.72) + V3((0.16 * q, 0, -0.75 * q + 0.5 * S(PI * q))), e]
                if q >= 1:
                    n = [wo.G, V3((0.08, -7.3, 1.05)), V3((0.02, -8.0, 0.16)), V3((0.12, -8.5, 0.035)), V3((-0.08, -8.85, 0.035)), G0]
                P = M.D.bez([V3(p) for p in n], 60) if q < 1 else M.D.bez([V3(p) for p in n[:3]], 40) + [n[3], n[4], n[5]]
                st.chain.set([V3((p.x, p.y, max(p.z, M.gz(p.x, p.y) + 0.036))) for p in P][::-1], s=1.12)
            sparks(G0, t - T("landed"), 60, 3.0)
            fill(st, 0, (1.9, -9.4, 2.7), (-0.45, -6.4, 2.1), 1.0, 170, ICE)
            fill(st, 1, (1.5, -10.6, 1.2), (0.0, -8.4, 0.5), 0.7, 30, WARM)
            st.hero = G0
        else:
            q = u
            wo.ride(x=0.45, y=-8.8 - 4.6 * q, z=0.3 + 1.9 * q + 0.62 * q * q, heading=0, dist=7 * t, run=1.0, wind=0.9, rear=0.25, t=t)
            wo.sit(cam=c, t=t, wind=0.9, hold=(0.40, -0.20, 1.85), side=1)
            G = wo.G
            n = [V3((0.06, -5.3, 0.03)), V3((0.12, -5.9, 0.03)), V3((0.02, -6.6, 0.04 + 0.10 * q)), G.lerp(V3((0.02, -6.6, 0.05)), 0.45) + V3((0, 0, -0.9 / (1 + q))), G]
            P = M.D.bez([V3(p) for p in n], 90)
            st.chain.set([V3((p.x, p.y, max(p.z, M.gz(p.x, p.y) + 0.036))) for p in P], s=1.12)
            out = []
            for i in range(26):
                p, s, w = rr[i]
                sd = -1 if i % 2 else 1
                out.append(runner(i, 0.3 + sd * (1.5 + 2.6 * p), -15 - 9 * s - 5.0 * q, 3.4 + 0.42 * 9 * s + 1.6 * w + 2.9 * q, 0, 7 * t, 1.0, 0.35))
            st.pack.set(out)
            fill(st, 0, tuple(G + V3((-2.2, 3.6, 0.6))), tuple(G), 1.2, 120, ICE)
            st.hero = G
    elif name == "ask2":
        q = min(t, T("c2")) if t < T("rw2") else T("c2")
        tug = 0.02 * S(9 * q) + 0.012 * S(23 * q)
        A0, A1 = L(-0.10, -0.185 + tug * 0.4, -0.40), L(0.075, -0.115 + tug, -0.57)
        A_ = (A1 - A0).normalized()
        n = [A0 - A_ * 0.30 + V3((0, 0, -0.30)), A0 - A_ * 0.16 + V3((0, 0, -0.06)), A0, A1, A1 + A_ * 0.5 + V3((0, 0, 0.02)), V3((1.45, -2.4, 2.25 + 3 * tug)), V3((4.2, 0.5, 7.5)), V3((9.0, 4, 18))]
        P = [n[0], n[1], n[2], n[3], n[4]] + M.D.bez([V3(p) for p in n[4:]], 120)[1:]
        st.chain.set(P)
        fist(st.my["l"], A0, A_, Dv(0.62, 0.55, -0.50), 1)
        fist(st.my["r"], A1, A_, Dv(-0.62, 0.62, -0.50), -1)
        fill(st, 0, L(0.5, 0.35, 0.1), L(0, -0.15, -0.5), 0.3, 1.6, ICE)
        st.torch.set((0.55, -4.9, 0.026), (0.1, -0.9, 1.1), 170, 62, True)
        fill(st, 1, (1.7, -5.6, 2.5), (0.0, -0.8, 1.5), 0.8, 85, WARM)
        view.exposure = 1.05
        st.hero = V3((0, -1.4, 1.3))
        st.cam_o.data.dof.aperture_fstop = 9.0
    elif name == "held":
        z = c[2] - 1.63
        boots(c[0] * 1.0, c[1] - 0.24, PI, lift=max(0.0, z), sway=1.0)
        h = L(0.10, 0.30, -0.15)
        st.chain.set([h + V3((0.05, 0.1, -0.9)), h, h + V3((0.5, 0.9, 1.8)), h + V3((3, 5, 11))])
        out = []
        for i in range(44):                                     # the others are waiting up there
            p, s, w = rr[i]
            an = 2 * PI * p + 0.9 * t
            r = 2.6 + 4.0 * s
            out.append(runner(i, r * C(an), -10.6 + r * S(an), 13.0 + 3.4 * w, math.degrees(an) + 180, 8 * t, 1.0))
        st.pack.set(out if z > 3 else ())
        st.torch.set((0.55, -4.9, 0.026), (0.1, -0.9, 1.1), 170, 62, True)
        fill(st, 1, (1.7, -5.6, 2.5), (0.0, -0.8, 1.5), 0.8, 85, WARM)
        view.exposure = 1.05
        st.hero = V3((c[0], c[1], z + 0.2))
        view.exposure = 1.0
    elif name.startswith("wind"):
        i = int(name[-1]) - 1
        th = WIND[i][0] + (WIND[i][1] - WIND[i][0]) * u / (b - a)
        done = (th - WIND[0][0]) / (2 * PI) + 0.42 + (i > 0) * 0.0
        G = L(0.17, -0.17 + 0.012 * S(9 * t), -0.46)
        a0 = 1.37 - 2 * PI
        way = M.wound(max(0.05, (math.atan2(G.y, G.x) - 1.12 - a0) / (2 * PI) + TURN[i]), a0=a0)
        A_ = (G - way[-1]).normalized()
        st.chain.set(([V3((9.0, -1.0, 20)), way[0] + V3((2.6, -0.30, 3.3)), way[0] + V3((0.55, -0.10, 0.42))] + way + [G - A_ * 0.05, G + A_ * 0.05, G + A_ * 0.10 + V3((0, 0, -0.10)), G + A_ * 0.10 + V3((0, 0, -0.42))])[::-1])
        fist(st.my["r"], G, A_, Dv(-0.45, 0.66, -0.60), -1)
        st.torch.set(L(-0.25, -0.15, 0.05), V3((0.35 * c[0], 0.35 * c[1], 1.15)), 48, 60)
        st.hero = V3((0.4 * c[0], 0.4 * c[1], 1.15))
        _ = done
    elif name in ("middle", "pull1", "pull2", "pull3"):
        P1, P2, P3 = T("e2") + 0.75, T("again") + 0.25, T("third") + 0.70
        jerk = lambda x: ease(t, x, x + 0.16) - 0.25 * S(PI * ease(t, x + 0.16, x + 0.5))    # noqa: E731
        k = 0.0 if t < P1 else 0.10 * jerk(P1)
        if t >= P2:
            k = 0.10 + 0.62 * jerk(P2)
        if t >= P3:
            k = 0.72 + 0.55 * jerk(P3)
        oak(max(0.0, k), 1.0 * (P1 < t < P1 + 0.8 or P2 < t < P2 + 0.9 or P3 < t < P3 + 1.4), t)
        tight = ease(t, P1, P1 + 0.12)
        off = 0.044 - 0.016 * tight
        run = -(0.10 * jerk(P1) if t >= P1 else 0) - (0.12 * jerk(P2) if t >= P2 else 0) - (0.12 * jerk(P3) if t >= P3 else 0)
        way = [st.oak.M @ V3(p) for p in M.wound(2.56, a0=1.37, off=off)]
        sky = [V3((9.0, -1.0, 20)), way[0] + V3((2.6 + 0.15 * tight, -0.30, 3.3 + 0.5 * tight)), way[0] + V3((0.55, -0.10, 0.42 + 0.20 * tight))]
        e = way[-1]
        tail = [e + V3((0.10, -0.10, -0.08)), e + V3((0.10, -0.22, -0.60)), V3((e.x + 0.12, e.y - 0.45, 0.05)), V3((0.55, -1.75, 0.03)), V3((0.42, -2.35, 0.03)), V3((0.62, -2.9, 0.03))]
        st.chain.set((sky + way + tail)[::-1], shift=max(0.0, 1.0 + run))
        if name == "middle":
            st.torch.set((c[0] + 0.45, c[1], 1.15), (0, -0.8, 1.25), 300, 42)
            st.hero = V3((0, -0.9, 1.2))
        elif name == "pull1":
            q = V3((0.30, -0.84, 1.24))
            sparks(q, t - P1, 80, 2.0, 3)
            smoke((0.05, -0.80, 1.25), t - P1, 1.0)
            st.torch.set((c[0] + 0.45, c[1] - 0.2, c[2] + 0.1), (0.05, -0.8, 1.2), 130, 62)
            st.hero = V3((0.1, -0.85, 1.2))
        elif name == "pull2":
            smoke((0.2, -1.0, 0.25), t - P2, 0.8, 0.25)
            st.torch.set((c[0] + 0.3, c[1], c[2] + 0.4), (0.1, -1.2, 0.25), 190, 62)
            st.hero = V3((0.1, -1.4, 0.3))
        else:
            smoke((0.1, -0.9, 1.2), t - P3, 0.8)
            st.torch.set((c[0] - 0.6, c[1], 1.0), (0, -0.8, 1.6), 520, 46)
            st.hero = V3((0, -1, 2.0))
    elif name == "feet":
        oak(0.30)
        boots(0.0, -4.76, PI, ((0.10, -4.44, 0.10, -4.44, 0, 1), (-0.10, -4.42, -0.10, -4.42, 0, 1)))
        q = t - T("e3_e") + 0.60                                # the chain comes down
        n = [V3((0.55 + 0.16 * S(j * 1.1), -3.95 + 0.055 * j, 0.03)) for j in range(20)]
        st.chain.set([V3((p.x, p.y, max(M.gz(p.x, p.y) + 0.036, 2.6 + 0.12 * j - 4.9 * q * abs(q) if q > 0 else 2.6 + 0.12 * j))) for j, p in enumerate(n)] if q > 0 else None, s=1.1)
        st.torch.set((0.30, -4.4, 1.05), (0.05, -3.7, 0.0), 24, 66)
        fill(st, 0, (-0.9, -3.4, 1.5), (0.0, -4.35, 0.1), 0.6, 26, ICE)
        st.hero = V3((0, -4.2, 0.1))
    elif name in ("prize", "dog"):
        wo.ride(x=0.62, y=-9.6, heading=172, amp=0, wind=0.4, t=t, neck=6 + 2 * S(0.8 * t))
        k = ease(t, T("gold") - 0.55, T("gold") + 0.05)
        wo.sit(cam=c, t=t, wind=0.4, hold=(-0.36 + 0.02 * k, -0.34 - 0.24 * k, 1.75 + 0.06 * k), side=-1, look=(6, 12), jaw=jaw, thing="purse")
        hx, hy = DOG
        dog.pose(hx, hy, 180 - 12, gait="stand", look=(5, -6 if name == "dog" else 0), t=t, sit=0.0)
        st.scarf.on_dog(dog, t, (-0.8, 0.2, 0.05), 0.20)
        if name == "prize":
            fill(st, 0, (-0.9, -6.4, 2.6), (0.6, -9.2, 2.0), 1.0, 60, ICE)
            fill(st, 1, (0.1, -7.9, 1.75), tuple(wo.G), 0.4, 6, WARM)
            fill(st, 2, (-0.6, -7.2, 1.3), (hx, hy + 0.6, 0.85), 0.5, 9, ICE)
            st.hero = V3((wo.G + V3((0, 0, 0)))).lerp(V3(dog.head), ease(t, T("ordog") - 0.35, T("ordog") + 0.15))
        else:
            hands_on(st, B, V3, dog, t, a)
            fill(st, 0, (hx + 0.5, hy + 1.7, 1.45), (hx, hy + 0.7, 0.9), 0.5, 9, ICE)
            fill(st, 1, (hx - 0.6, hy + 1.5, 0.8), (hx, hy + 0.7, 0.8), 0.4, 3, WARM)
            st.hero = V3(dog.head) + V3((0, -0.12, 0.05))
            st.cam_o.data.dof.aperture_fstop = 4.0
    elif name == "boy":
        hx, hy = DOG
        k = ease(t, T("still") + 0.1, T("still") + 0.9)
        boy.up(hx, hy + 0.55, PI, t=t, fly=(-0.8, 0.2, 0.05), wind=0.12, nod=0.05, head=0.10 * S(1.1 * t), tilt=0.06, face=dict(lids=0.95 - 0.95 * max(0.0, 1 - abs((u % 2.1) - 1.1) / 0.09), smile=0.15 + 0.55 * k, gaze=(0, 6)))
        fill(st, 0, (hx + 0.5, hy + 1.9, 1.6), (hx, hy + 0.5, 1.0), 0.5, 9, ICE)
        fill(st, 1, (hx - 0.7, hy + 1.6, 1.0), (hx, hy + 0.5, 1.0), 0.4, 4.5, WARM)
        st.hero = V3((hx, hy + 0.63, 1.12))
        st.cam_o.data.dof.aperture_fstop = 4.0
    elif name == "tie":                                         # he kneels in front of me and winds it round my neck
        s0 = 0.03 * S(5.2 * t)
        fists = []
        for i, s in enumerate((-1, 1)):                         # his right hand is on my left
            w = L(s * (0.135 - 0.05 * ease(t, T("so1") - 0.4, T("so1") + 0.3)) + s0 * 0.4, -0.150 + s * s0, -0.50)
            fists.append((w, Dv(s * 0.10, -0.10, 1.0), Dv(-s * 0.85, 0.1, -0.2)))
        hm = tuple(B.grip(V3(w) - V3(F).normalized() * 0.05, V3(F), V3(n)) for w, F, n in fists)
        boy.up(0.02, -6.22, 0.0, t=t, z=-0.20, nod=0.10, head=0.0, tilt=0.05 * S(0.9 * t), hands=hm, hint=(0.7, 0.2, -0.7), lean=0.08, face=dict(lids=0.92 - 0.9 * max(0.0, 1 - abs((u % 2.6) - 1.7) / 0.09), smile=0.60, gaze=(0, 3)))
        boy.sc.hide()
        st.roll.ring(L(0, -0.300, -0.30), Dv(0, 1, 0.30), Dv(0, 0.3, -1), lambda q: 0.150, t, 0.045, 0.024)
        for q in st.roll.e:
            q.hide()
        for i, s in enumerate((-1, 1)):
            w = fists[i][0]
            st.tie[i].set(w + V3((0, 0, 0.0)), Dv(-s * 0.18, -0.40, 0.8), Dv(1, 0, 0.2), t, 1, 0.92, 0.72, i * 2.0)
        fill(st, 0, L(0.55, 0.45, -0.1), (0.02, -6.3, 0.85), 0.5, 7.5, ICE)
        fill(st, 1, L(-0.7, 0.1, -0.2), (0.02, -6.3, 0.85), 0.4, 3.5, WARM)
        st.hero = V3((0.02, -6.35, 0.92))
        st.cam_o.data.dof.aperture_fstop = 5.0
    elif name == "above":
        boy.up(0.10, -7.7, PI, t=t, wind=0.3, fly=(0.8, 0.2, 0))
        boy.sc.hide()
        st.torch.set((0.42, -7.5, 0.62), (0.4 + 1.2 * S(1.1 * t), -3.0, 0.0), 420, 52)
        out = []
        for i in range(48):
            p, s, w = rr[i]
            x = 9 + 16 * s - 7.0 * u
            out.append(runner(i, x, -21 + 13 * p, 14.0 + 3.6 * w, 262, 8 * t, 1.1))
        st.pack.set(out)
        fill(st, 0, (3, -9, 6), (0.1, -7.7, 0.5), 1.5, 160, ICE)
        st.hero = V3((0, -8, 6))
        view.exposure = 1.05
    elif name == "among":
        y0, z0 = -30.0, 24.0
        with_scarf(0.0, y0, z0 + 0.10 * S(3 * t), 270 + 6, 8.6 * t, 1.0, fly=(1, 0.1, 0.12), look_=(-8, 22 * ease(t, a + 0.5, a + 1.3)), jaw=0.10, low=0.25)
        out = []
        for i in range(44):
            p, s, w = rr[i]
            out.append(runner(i, -7 + 16 * s + 0.9 * S(0.9 * t + i), y0 + 2.2 + 9 * p, z0 - 1.6 + 4.6 * w, 270 + 6 * S(i), 8.6 * t, 1.0))
        st.pack.set(out)
        fill(st, 0, (-1.6, y0 - 2.4, z0 + 1.6), (-0.4, y0, z0 + 0.75), 0.8, 34, ICE)
        fill(st, 1, (1.2, y0 - 2.0, z0 + 0.4), (0.1, y0, z0 + 0.7), 0.8, 14, ICE)
        st.hero = V3((-0.6, y0, z0 + 0.8))
        view.exposure = 1.0
    bpy.context.view_layer.update()
    st.cam_o.data.dof.focus_distance = focus(st, f)


DOG = (-1.05, -9.0)
DEN = (-14.6, -7.6)                                             # where I stop in the woods
EYES = [(-18.2, -4.3, 1.0), (-19.6, -6.4, 1.05), (-17.2, -2.4, 0.95), (-21.5, -3.5, 1.0), (-20.2, -8.6, 1.0), (-22.8, -6.6, 1.05), (-19.0, -0.9, 1.0), (-24.5, -4.7, 1.1), (-23.0, -9.8, 1.0), (-16.9, -8.9, 0.9), (-25.8, -8.0, 1.1), (-21.2, 0.6, 1.0)]
WIND = ((-1.95, -0.35), (0.25, 1.95), (2.75, 4.30))             # where I am when I run round it: from, to (radians)
TURN = (0.0, 1.0, 2.0)


def hands_on(st, B, V3, dog, t, a):
    """My hands on both sides of its neck."""
    _, at, _ = dog.bone("head")
    k = ease(t, a - 0.1, a + 0.55)
    cam = st.cam_o.matrix_world
    c = V3(dog.head)
    for h, s in ((st.my["l"], -1), (st.my["r"], 1)):
        side = cam.to_3x3() @ V3((s, 0, 0))
        w = c + V3((0, -0.02, -0.12)) + side * (0.185 + 0.10 * (1 - k)) + V3((0, 0.24 * (1 - k) + 0.10, -0.10 * (1 - k)))
        h.set((0.20, 0.24, 0.28, 0.34), 0.15)
        h.place(B.grip(w, V3((0, -0.75, 0.62)) - side * 0.12, -side + V3((0, -0.25, 0.1))))


FOCUS = {"hook": (0, 3, 12), "last": (0.1, -7.7, 1.0), "hunt": (0, 0, 0), "horn": (0, 0, 0), "pack": (0, 0, 0), "line": (0, -21.9, 0.1)}


def focus(st, f):
    from mathutils import Vector as V3
    T, t = st.T, f["t"]
    name, a, b = shot(T, t)
    if name in ("hunt", "horn", "pack"):
        return {"hunt": 13.5, "horn": 4.6, "pack": 5.0}[name]
    P = V3(FOCUS[name]) if name in FOCUS else V3(st.hero)
    if name == "last":
        P = P.lerp(V3((0, 3, 12)), ease(t, T("f6") + 0.6, T("f6") + 1.8))
    return max(0.16, -(f["cam"].inverted() @ P).z)


def movers(st):
    import allee as M
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    d = dict(oak=mesh(st.oak.root), wolf=[st.dog.ob], mount=[o for o in M.fam(st.wode.horse.root) if o.type == "MESH"], myl=mesh(st.my["l"].root), myr=mesh(st.my["r"].root), boy=mesh(st.boy.g.root), me=mesh(st.me.root))
    return d, ("al_", "packdog", "packeye", "bro_", "ds_", "ns_", "nt", "puff", "spark", "wo_", "du_", "tk_", "horse", "mypaw", "poster")


def _sky(d, p, q, ln, *cut):
    """A camera that flies in front of the rider: d = the shot's own start of y0."""
    return look((p[0], d + p[1], p[2]), (q[0], d + q[1], q[2]), ln, *cut)


def _circle(th, r=2.05, z=1.62):
    p = (r * math.cos(th), r * math.sin(th), z)
    q = (0.80 * math.cos(th - 0.42), 0.80 * math.sin(th - 0.42), 1.17)
    y = math.degrees(math.atan2(q[0] - p[0], q[1] - p[1]))
    return p, q, y


def _orbit(i, last=False):
    """Two or more keys whose headings do not jump."""
    a, b = WIND[i]
    out, was = [], None
    for k in range(5):
        th = a + (b - a) * k / 4
        p, q, y = _circle(th)
        while was is not None and y - was > 180:
            y -= 360
        while was is not None and y - was < -180:
            y += 360
        was = y
        d = [v - w for v, w in zip(q, p)]
        out.append((k / 4, (p, y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, 24, *(("cut",) if k == 0 else ()))))
    return out


_CAM = [
    ("hook", look(*HOOK, "cut"), look((0.25, -10.2, 1.5), (-0.4, 4.0, 11.2), 24)),
    ("hunt", ("sky", 62, (2.6, -13.5, 17.6), (0, 0, 20.9), 30), ("sky", 62, (2.0, -12.0, 17.9), (0, 0, 21.0), 32)),
    ("horn", ("sky", 32, (-1.55, -4.3, 22.6), (-0.1, 0, 23.05), 40), ("sky", 32, (-1.35, -3.9, 22.7), (-0.1, 0, 23.05), 42)),
    ("pack", ("sky", 18, (0.2, -7.0, 21.0), (-0.2, 0, 21.5), 26), ("sky", 18, (0.2, -7.0, 21.0), (-0.25, 0, 21.45), 27)),
    ("line", None),
    ("poster", look((-0.25, -2.55, 1.66), (0.03, -0.86, 1.71), 29, "cut"), look((-0.10, -1.95, 1.70), (0.0, -0.86, 1.71), 31)),
    ("oak", look((0.0, -19.0, 1.58), (0, 0, 3.0), 26, "cut"), look((0.0, -13.2, 1.58), (0, 0, 3.4), 25)),
    ("call", look((0.0, -11.6, 1.50), (0.0, 0, 3.0), 23, "cut"), look((0.02, -11.3, 1.48), (-0.3, 5.0, 8.4), 22)),
    ("ask1", look(ASK[0], ASK[1], 22, "cut"), look((0.05, -11.08, 1.45), ASK[1], 22)),
    ("woods", None), ("paws1", None), ("ask1", look(ASK[0], ASK[1], 22, "cut"), look((0.05, -11.08, 1.45), ASK[1], 22)), ("lie", None), ("pass", None),
    ("ground", look((0.15, -10.7, 0.34), (0.05, -6.8, 1.72), 25, "cut"), look((0.15, -10.55, 0.42), (0.02, -6.8, 1.76), 26)),
    ("bro", look((0.30, -10.35, 0.86), (0.60, -8.60, 0.86), 40, "cut"), look((0.36, -10.15, 0.88), (0.60, -8.60, 0.87), 42)),
    ("deal", ("eye", 0, (-0.80, -1.40, -0.20), (0.03, 0, -0.08), 46), ("eye", 0, (-0.72, -1.12, -0.18), (0.03, 0, -0.05), 50)),
    ("fall", look((0.75, -10.75, 0.55), (-0.12, -7.6, 0.98), 25, "cut"), look((0.70, -10.60, 0.52), (-0.10, -7.6, 0.92), 26)),
    ("rise", look((-0.55, -4.0, 1.25), (0.15, -9.6, 1.9), 26, "cut"), look((-0.55, -4.0, 1.25), (0.25, -22, 11.0), 26)),
    ("ask2", look((0.0, -5.9, 1.56), (0.12, 0, 2.05), 23, "cut"), look((0.0, -5.85, 1.56), (0.12, 0, 2.07), 23)),
    ("held", None), ("ask2", look((0.0, -5.9, 1.56), (0.12, 0, 2.05), 23, "cut"), look((0.0, -5.85, 1.56), (0.12, 0, 2.07), 23)),
    ("wind1", 0), ("wind2", 1), ("wind3", 2),
    ("middle", look((0.0, -5.2, 1.42), (0, 0, 1.52), 27, "cut"), look((0.0, -5.7, 1.46), (0, 0, 1.62), 26)),
    ("pull1", look((1.05, -2.35, 1.46), (0.10, -0.8, 1.22), 33, "cut"), look((0.98, -2.22, 1.44), (0.10, -0.8, 1.22), 34)),
    ("pull2", look((1.85, -4.1, 0.72), (0.12, -1.0, 0.45), 30, "cut"), look((1.80, -3.95, 0.70), (0.12, -1.0, 0.50), 30)),
    ("pull3", look((1.2, -9.4, 0.62), (0.2, 0, 3.3), 24, "cut"), look((1.15, -9.0, 0.62), (0.25, 0, 3.7), 24)),
    ("feet", look((0.0, -4.62, 1.60), (0.10, -3.98, 0.0), 24, "cut"), look((0.0, -4.60, 1.52), (0.08, -3.98, 0.0), 25)),
    ("prize", None), ("dog", look((DOG[0] + 0.12, DOG[1] + 1.78, 1.14), (DOG[0] + 0.05, DOG[1] + 0.7, 0.86), 34, "cut"), look((DOG[0] + 0.11, DOG[1] + 1.72, 1.13), (DOG[0] + 0.05, DOG[1] + 0.7, 0.87), 34)),
    ("boy", look((DOG[0] + 0.11, DOG[1] + 1.95, 1.17), (DOG[0] + 0.02, DOG[1] + 0.55, 0.98), 34, "cut"), look((DOG[0] + 0.08, DOG[1] + 1.80, 1.16), (DOG[0] + 0.01, DOG[1] + 0.55, 1.01), 36)),
    ("left", ("eye2", 0, (0.72, 1.10, -0.16), (-0.03, 0, -0.05), 48), ("eye2", 0, (0.68, 1.00, -0.15), (-0.03, 0, -0.04), 50)),
    ("paws", None),
    ("tie", look((0.0, -7.12, 0.80), (0.02, -6.3, 0.80), 25, "cut"), look((0.0, -7.10, 0.81), (0.02, -6.3, 0.83), 26)),
    ("above", look((2.6, -27.5, 23.5), (0.2, -7.0, 0.5), 30, "cut"), look((1.6, -26.6, 23.2), (0.1, -7.2, 0.5), 32)),
    ("among", look((-1.10, -33.1, 24.95), (-0.55, -30, 24.76), 36, "cut"), look((-1.25, -32.9, 24.90), (-0.60, -30, 24.80), 37)),
    ("last", None),
]


def _keys():
    """The camera of every shot, from the table above; the special ones are written out here."""
    eye = {"eye": (-0.03, -6.75, 2.24), "eye2": (0.60, -9.28, 2.24)}
    out = []
    for (a, b, n), row in zip(SHOTS, _CAM):
        assert n == row[0], (n, row[0])
        if n == "line":
            p = lambda x, y=0.0: (x, -22.04, 1.60)    # noqa: E731
            out += [(a, *look(p(0.62), (0.44, -21.45, 0.0), 23, "cut")), ("mid0-0.95", *look(p(0.62), (0.44, -21.45, 0.0), 23)), ("mid0+0.20", *look(p(0.0), (0.0, -21.40, 0.0), 23)), ("only-0.45", *look(p(0.0), (0.0, -21.35, 0.0), 23)),
                    ("only+0.75", *look(p(0.0), (0.0, -20.30, 0.0), 23)), (b, *look(p(0.0), (0.0, -20.25, 0.0), 23))]
        elif n == "woods":
            s = "so-0.45"
            out += [(a, *look((-6.4, -11.0, 1.50), (-10.6, -9.3, 1.35), 24, "cut")), ("w1+0.55", *look((-9.0, -10.0, 1.46), (-13.4, -8.0, 1.25), 24)), (s, *look((DEN[0], DEN[1], 1.48), (-19.5, -4.9, 1.15), 25)),
                    ("got1", *look((DEN[0] - 0.05, DEN[1] + 0.03, 1.46), (-19.5, -4.7, 1.02), 28))]
        elif n in ("paws1", "paws"):
            if n == "paws1":
                y = math.atan2(-19.5 - DEN[0], -4.5 - DEN[1])
                at = lambda f, z: (DEN[0] + math.sin(y) * f, DEN[1] + math.cos(y) * f, z)    # noqa: E731
                out += [(a, *look(at(-0.30, 0.86), at(0.75, 0.42), 24, "cut")), ("got1+0.45", *look(at(-0.28, 0.76), at(0.46, 0.02), 25)), (b, *look(at(-0.28, 0.74), at(0.46, 0.02), 25))]
            else:
                out += [(a, *look((0, -7.15, 1.36), (0, -6.50, 0.05), 25, "cut")), ("five-0.03", *look((0, -7.15, 1.34), (0, -6.50, 0.05), 25)), ("five", *look((0, -7.35, 0.78), (0, -6.60, 0.02), 25, "cut")), (b, *look((0, -7.34, 0.75), (0, -6.60, 0.02), 25))]
        elif n == "lie":
            out += [(a, *look((0.03, -11.0, 1.45), (0.0, -9.6, 0.10), 24, "cut")), ("d1+0.35", *look((0.03, -11.0, 0.85), (0.0, -10.15, 0.04), 24)), ("d1+1.10", *look((0.03, -10.98, 0.30), (0.0, -10.36, 0.02), 24)),
                    (b, *look((0.03, -10.90, 0.17), (0.0, -10.50, 0.02), 24))]
        elif n == "pass":
            out += [(a, *look((0.06, -10.95, 0.13), (0.05, -8.0, 0.36), 24, "cut", roll=0)), ("stop0-0.40", *look((0.06, -10.95, 0.13), (0.08, -8.0, 0.36), 24)), ("stop0+0.70", *look((0.04, -11.0, 0.14), (0.20, -9.3, 0.60), 24)),
                    (b, *look((0.04, -10.98, 0.16), (0.22, -9.4, 0.58), 25))]
        elif n == "held":
            out += [(a, *look((0.0, -5.9, 1.62), (0.0, -5.15, 0.0), 22, "cut")), ("w2+0.75", *look((0.0, -5.9, 1.64), (0.0, -5.25, 0.0), 22)), ("w2+1.60", *look((0.1, -8.2, 3.6), (0.0, -7.0, 0.0), 21)),
                    ("got2", *look((0.3, -10.2, 11.0), (0.0, -7.6, 0.0), 21)), (b, *look((0.5, -11.0, 27.0), (0.0, -7.0, 0.0), 21))]
        elif n == "prize":
            p = (-0.10, -6.35, 1.66)
            out += [(a, *look(p, (0.42, -9.3, 1.95), 27, "cut")), ("gold+0.25", *look(p, (0.36, -9.1, 1.86), 28)), ("ordog-0.30", *look(p, (0.34, -9.1, 1.84), 28)), ("ordog+0.40", *look((-0.16, -6.5, 1.55), (DOG[0] + 0.02, DOG[1] + 0.4, 0.98), 29)),
                    (b, *look((-0.18, -6.6, 1.52), (DOG[0] + 0.02, DOG[1] + 0.4, 0.97), 30))]
        elif n == "last":
            out += [(a, *look((0.25, -10.2, 1.5), (0.12, -7.0, 1.42), 24, "cut")), ("f6+0.90", *look((0.25, -10.2, 1.5), (0.12, -6.0, 1.9), 24)), ("f6+2.60", *look(*HOOK)), ("end", *look(*HOOK))]
        elif n.startswith("wind"):
            for q, k in _orbit(row[1]):
                out.append(((a, b, q), *k))
        else:
            for t_, k in zip((a, b), row[1:]):
                if k[0] == "sky":
                    _, y0, p, q, ln = k
                    out.append((t_, "sky", y0, p, q, ln, t_ == a))
                elif k[0] in eye:
                    e = eye[k[0]]
                    out.append((t_, *look(tuple(x + y for x, y in zip(e, k[2])), tuple(x + y for x, y in zip(e, k[3])), k[4], *(("cut",) if t_ == a else ()))))
                else:
                    out.append((t_, *k))
    return out


def _camera():
    """Keys that depend on how long a shot is need the clock, so they are worked out when the voice is known."""
    import dstage
    T = dstage.Clock(dict(EP, camera=[]))
    out = []
    for k in _keys():
        if isinstance(k[0], tuple):
            a, b, q = k[0]
            out.append((f"{T(a) + (T(b) - T(a)) * q:.4f}" if 0 < q < 1 else (a if q == 0 else b), *k[1:]))
        elif len(k) > 1 and k[1] == "sky":
            t_, _, y0, p, q, ln, first = k
            a, b = next((a, b) for a, b, n in SHOTS if t_ == (a if first else b) and n in ("hunt", "horn", "pack"))
            d = y0 - 9.0 * (0.0 if first else T(b) - T(a))
            out.append((t_, *look((p[0], d + p[1], p[2]), (q[0], d + q[1], q[2]), ln, *(("cut",) if first else ()))))
        else:
            out.append(k)
    return out


ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
EP = dict(
    slug="hounds", look="wode", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=[], cap_y=[],
    spoken={},
    black=[("got1+1.60", "rw1"), ("got2+1.60", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.75", "rw2")],
    choices=[dict(id="c1", title="WHERE DO YOU GO?", a="HIDE IN THE WOODS", b="LIE DOWN ON THE LINE", wrong="a", rewind="rw1", again="d1-0.15"),
             dict(id="c2", title="WHAT DO YOU DO?", a="HOLD ON WITH BOTH HANDS", b="WRAP IT AROUND THE OAK", wrong="a", rewind="rw2", again="e1-0.15")],
    pairs=[("wolf", "oak"), ("wolf", "mount"), ("boy", "oak"), ("boy", "mount"), ("mount", "oak"), ("myl", "oak"), ("myr", "oak"), ("myl", "wolf"), ("myr", "wolf"), ("myl", "myr"), ("myl", "boy"), ("myr", "boy"), ("me", "oak"), ("me", "mount"), ("me", "wolf")],
    mix=[
        # above the trees
        ("storm_oak", "0", "b1-0.15", 0.26, LOOP), ("pack_sky", "0", "b1-0.15", 0.46, dict(fade=0.05, fadein=0.03)),
        ("storm_oak", "b1-0.15", "b2-0.15", 0.24, dict(fade=0.05, fadein=0.03, start=5.0)), ("pack_sky", "b1-0.15", "one-0.15", 0.32, dict(fade=0.05, fadein=0.03, start=2.4)),
        ("horse_breath", "one-0.10", "hundred-0.15", 0.40, dict(loop=False, fade=0.1, fadein=0.03)), ("pack_run", "hundred-0.15", "b2-0.15", 0.36, dict(fade=0.05, fadein=0.05)),
        # the line, the poster, the oak
        ("storm_oak", "b2-0.15", "b4-0.15", 0.26, dict(fade=0.05, fadein=0.03, start=9.0)), ("wet_steps", "mid0-0.95", "mid0+1.20", 0.32, dict(loop=False, fade=0.3, fadein=0.02)),
        ("paper_flutter", "b3-0.10", "b3+2.80", 0.30, dict(loop=False, fade=0.3, fadein=0.05)), ("storm_oak", "b4-0.15", "k0-0.15", 0.28, dict(fade=0.05, fadein=0.03, start=2.0)),
        ("wet_steps", "b4-0.10", "b4+2.80", 0.24, dict(loop=False, fade=0.3, fadein=0.02)), ("trunk_creak", "b4+1.60", "b4+5.00", 0.24, dict(loop=False, fade=0.4, fadein=0.1)),
        ("wild_horn", "horn+0.28", "horn+4.60", 0.62, dict(loop=False, fade=0.6, fadein=0.01)),
        # the first question
        ("storm_oak", "k0-0.15", "w1", 0.26, dict(fade=0.05, fadein=0.03, start=6.0)), ("pack_sky", "k0-0.15", "w1", 0.40, dict(fade=0.05, fadein=0.30)), ("pack_run", "k0+1.40", "w1", 0.24, dict(fade=0.05, fadein=1.6)),
        ("run_leaves", "w1", "so-0.40", 0.50, dict(loop=False, fade=0.10, fadein=0.02)), ("hollow_night", "w1", "got1", 0.18, dict(fade=0.05, fadein=0.03, start=3.0)), ("wolf_growl", "so-0.30", "got1+0.10", 0.30, dict(loop=False, fade=0.2, fadein=0.3, lp=1500)),
        ("claw_step", "got1+0.85", "got1+1.60", 0.46, dict(loop=False, fade=0.1, fadein=0.01)), ("hound_whine", "got1+0.02", "got1+1.60", 0.42, dict(loop=False, fade=0.1, fadein=0.01, start=0.3)),
        ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE), ("storm_oak", "rw1+1.6", "d1-0.15", 0.26, dict(fade=0.05, fadein=0.2, start=6.0)), ("pack_sky", "rw1+1.6", "d1-0.15", 0.36, dict(fade=0.05, fadein=0.2, start=3.0)),
        # face down
        ("coat_road", "d1-0.06", "d1+1.74", 0.56, ONE), ("storm_oak", "d1-0.15", "h1-0.15", 0.18, dict(fade=0.05, fadein=0.03, start=1.0, lp=1600)), ("pack_run", "d1+1.60", "d2-0.15", 0.34, dict(fade=0.05, fadein=2.0, lp=900)),
        ("pack_run", "d2-0.15", "stop0-0.10", 0.46, dict(fade=0.7, fadein=0.03, start=2.0)), ("claw_step", "stop0-0.05", "stop0+1.40", 0.52, dict(loop=False, fade=0.2, fadein=0.01)), ("dog_nod", "stop0+0.70", "h1-0.15", 0.30, dict(loop=False, fade=0.1, fadein=0.2)),
        # he who hunts
        ("storm_oak", "h1-0.15", "d4-0.15", 0.18, dict(fade=0.05, fadein=0.03, start=8.0)), ("hoof_click", "h1-0.12", "h1+0.80", 0.44, ONE), ("hound_whine", "d3_e-0.30", "h2-0.10", 0.40, dict(loop=False, fade=0.1, fadein=0.03, start=0.3)),
        ("horse_breath", "h2+1.10", "h2+4.20", 0.26, dict(loop=False, fade=0.4, fadein=0.1)),
        ("storm_oak", "d4-0.15", "k1-0.15", 0.22, dict(fade=0.05, fadein=0.03, start=3.0)), ("chain_down", "landed-0.02", "took+0.40", 0.74, dict(loop=False, fade=0.5, fadein=0.002)),
        ("chain_up", "took-0.12", "k1+1.60", 0.56, dict(loop=False, fade=0.8, fadein=0.02)), ("hooves_run", "took-0.12", "k1-0.15", 0.30, dict(loop=False, fade=0.4, fadein=0.02, start=1.4)), ("pack_sky", "took-0.12", "k1-0.15", 0.30, dict(fade=0.05, fadein=0.1, start=1.0)),
        # the second question
        ("storm_oak", "k1-0.15", "w2", 0.32, dict(fade=0.05, fadein=0.03, start=7.0)), ("pack_sky", "k1-0.15", "w2", 0.18, dict(fade=0.05, fadein=0.05, start=4.0, lp=1300)),
        ("arctic_wind", "w2", "got2+1.60", 0.46, dict(fade=0.05, fadein=0.5)), ("chain_tug", "w2+0.62", "w2+2.60", 0.60, dict(loop=False, fade=0.4, fadein=0.002)), ("pack_sky", "w2+1.50", "got2+1.60", 0.44, dict(fade=0.05, fadein=0.4)),
        ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE), ("storm_oak", "rw2+1.6", "e2-0.15", 0.28, dict(fade=0.05, fadein=0.2, start=7.0)),
        # three times round, three pulls
        ("chain_wind", "e1-0.15", "mid-0.45", 0.62, dict(loop=False, fade=0.2, fadein=0.01)), ("trunk_creak", "mid-0.40", "e2-0.05", 0.20, dict(loop=False, fade=0.2, fadein=0.1)),
        ("storm_oak", "e2-0.15", "e3-0.15", 0.30, dict(fade=0.05, fadein=0.03, start=10.0)), ("chain_tug", "e2+0.73", "again-0.10", 0.72, ONE),
        ("chain_tug", "again+0.23", "again+1.90", 0.70, dict(loop=False, fade=0.4, fadein=0.002)), ("root_crack", "again+0.40", "again+1.95", 0.50, dict(loop=False, fade=0.5, fadein=0.002)),
        ("chain_tug", "third+0.68", "e3-0.15", 0.80, dict(loop=False, fade=0.3, fadein=0.002)), ("root_crack", "third+0.84", "e3+0.40", 0.70, dict(loop=False, fade=0.8, fadein=0.002)),
        ("hollow_night", "e3-0.15", "h3-0.15", 0.16, dict(fade=0.05, fadein=0.05)), ("chain_slack", "e3_e-0.27", "h3+1.20", 0.66, dict(loop=False, fade=0.8, fadein=0.002)),
        # gold, or a dog
        ("storm_oak", "h3-0.15", "f2-0.10", 0.16, dict(fade=0.05, fadein=0.03, start=4.0)), ("horse_breath", "h3+0.80", "gold-0.50", 0.24, dict(loop=False, fade=0.3, fadein=0.1)), ("gold_down", "gold-0.42", "gold+1.50", 0.40, ONE),
        ("hound_whine", "ordog+0.45", "f1-0.15", 0.36, dict(loop=False, fade=0.2, fadein=0.05)), ("dog_gone", "f2-1.30", "f2+2.40", 0.60, dict(loop=False, fade=0.5, fadein=0.02)),
        ("hollow_night", "f2-0.10", "h4-0.15", 0.16, dict(fade=0.05, fadein=0.05, start=4.0)),
        # always a hundred
        ("storm_oak", "h4-0.15", "f3-0.15", 0.16, dict(fade=0.05, fadein=0.03, start=2.0)), ("hoof_click", "h4-0.10", "h4+0.80", 0.36, ONE), ("dog_gone", "five-1.22", "five+0.02", 0.50, dict(loop=False, fade=0.02, fadein=0.02)),
        ("claw_step", "five+0.75", "f3-0.15", 0.50, dict(loop=False, fade=0.1, fadein=0.01)),
        ("hollow_night", "f3-0.15", "f4-0.15", 0.16, dict(fade=0.05, fadein=0.05, start=7.0)), ("wool_coat", "f3+0.10", "f3+2.90", 0.36, dict(loop=False, fade=0.3, fadein=0.03)), ("dog_nod", "f3+2.20", "f4-0.15", 0.24, dict(loop=False, fade=0.2, fadein=0.2)),
        ("storm_oak", "f4-0.15", "end", 0.26, dict(fade=0.05, fadein=0.03, start=5.0)), ("pack_sky", "f4-0.15", "f6-0.10", 0.48, dict(fade=0.4, fadein=0.03, start=0.6)), ("pack_sky", "f6-0.10", "end", 0.30, dict(fade=0.05, fadein=0.4, start=4.4)),
    ],
    sound=dict(drone=[("0", 0.32), ("b1-0.15", 0.22), ("b2-0.15", 0.16), ("k0-0.15", 0.42), ("w1", 0.50), ("rw1", 0.26), ("d2-0.15", 0.36), ("h1-0.15", 0.20), ("k1-0.15", 0.42), ("w2", 0.50), ("rw2", 0.26), ("e2-0.15", 0.40),
                      ("e3-0.15", 0.12), ("f2-0.10", 0.10), ("h4-0.15", 0.24), ("five", 0.40), ("f4-0.15", 0.30)],
               booms=[("k0-0.15", 0.30), ("got1+0.05", 0.46), ("landed", 0.36), ("got2+0.55", 0.46), ("e2+0.75", 0.40), ("again+0.25", 0.46), ("third+0.70", 0.56), ("f2-0.10", 0.30), ("five", 0.44)],
               heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[]),
    say=[
        dict(id="a1", text="There are dogs barking above the trees.", pre=0.60, post=0.35),
        dict(id="a2", text="One of them is my brother.", post=0.75),
        dict(id="b1", text="On stormy nights, the Wild Hunt rides over our forest. ... One hunter. ... A hundred dogs. ... Always a hundred.", post=0.60, gain=1.30, marks={"one": "One", "hundred": "hundred", "always": "Always"}),
        dict(id="b2", text="If you hear them, stay in the middle of the road. Right on the line.", post=0.60, marks={"mid0": "middle", "only": "Right"}),
        dict(id="b3", text="Last winter, my little brother didn't come home. He was wearing a red scarf.", post=0.70),
        dict(id="b4", text="So tonight, I went to the old oak. It stands right in the middle of the road.", post=0.60, gain=1.30),
        dict(id="b5", text="And then I heard the horn.", post=1.45, marks={"horn": "horn"}),
        dict(id="k0", text="They're coming. Where do you go?", post=0.30),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="I ran into the woods. ... So did my brother.", pre=0.1, post=0.35, marks={"so": "So"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="d1", text="I lay down on the line. Face down. I didn't look.", pre=1.7, post=0.55, gain=1.25),
        dict(id="d2", text="Ninety-nine of them ran past. ... One of them stopped.", post=1.10, marks={"stop0": "One"}),
        dict(id="h1", text="That one knows you.", voice="wode", post=0.55),
        dict(id="d3", text="He's my brother, I said.", post=0.55),
        dict(id="h2", text="Then win him. ... Three pulls. Stay on the ground, and you choose your prize.", voice="wode", post=0.60),
        dict(id="d4", text="He threw me one end of a chain. And took the other up into the clouds.", post=0.75, marks={"landed": "chain", "took": "took"}),
        dict(id="k1", text="He's about to pull. What do you do?", post=0.30),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="I held on tight. ... That was the problem.", pre=0.1, post=0.25, gain=1.15),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="e1", text="Around the oak. ... Three times.", pre=1.7, post=0.30, marks={"three": "Three", "times": "times"}),
        dict(id="e1b", text="The oak is in the middle, too.", pre=0.75, post=0.55, marks={"mid": "middle"}),
        dict(id="e2", text="He pulled. The bark smoked. ... He pulled again. The roots cracked. ... And again.", post=1.10, marks={"again": "again", "third": "And"}),
        dict(id="e3", text="And I was still standing on the line.", post=0.85),
        dict(id="h3", text="Well pulled. ... Gold? ... Or a dog?", voice="wode", post=0.70, marks={"gold": "Gold", "ordog": "Or"}),
        dict(id="f1", text="I took the dog.", post=0.55),
        dict(id="f2", text="And there he was. Still wearing the scarf.", post=0.80, marks={"still": "Still"}),
        dict(id="h4", text="That leaves ninety-nine.", voice="wode", post=0.45),
        dict(id="h5", text="It's always a hundred.", voice="wode", post=0.95, marks={"five": "hundred"}),
        dict(id="f3", text="He tied his scarf around my neck. So he'd know me.", post=0.60, marks={"so1": "So"}),
        dict(id="f4", text="There are dogs barking above the trees.", post=0.25),
        dict(id="f5", text="One of them is me.", post=0.60),
        dict(id="f6", text="He'll come for me. I told him about the oak.", post=2.30),
    ],
)


def _ready():
    """The camera needs the times of the voice; without a recording (say.py) there is nothing to work out yet."""
    try:
        EP["camera"] = _camera()
    except (FileNotFoundError, KeyError, ValueError):
        pass


_ready()

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
