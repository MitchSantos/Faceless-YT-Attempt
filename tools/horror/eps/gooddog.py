"""Nightmare Minutes EP106, told: the boy who cried wolf, except that she wasn't lying, and that there is a dog. No gore, no sheep is ever hurt.
Rule for the pictures: PINK is one flower. Whoever wears it is the same animal."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


# The dog is in every picture with her, except in the ones where there is a wolf. Then his place in the grass is empty.
SHOTS = (("0", "lying1-0.55", "hook"), ("lying1-0.55", "b1-0.25", "faces"), ("b1-0.25", "hill1-1.30", "above"), ("hill1-1.30", "good1-0.45", "night"), ("good1-0.45", "kevin1-1.35", "flock"),
         ("kevin1-1.35", "b2-0.25", "kevin"), ("b2-0.25", "big1-0.15", "ridge"), ("big1-0.15", "wasnt1-0.45", "big"), ("wasnt1-0.45", "me1-0.70", "over"), ("me1-0.70", "y1-0.15", "atme"),
         ("y1-0.15", "y1+0.82", "yell1"), ("y1+0.82", "b3-0.10", "wake"), ("b3-0.10", "brooms1-0.42", "run"), ("brooms1-0.42", "pans1-0.45", "brooms"), ("pans1-0.45", "tennis1-0.85", "pans"), ("tennis1-0.85", "b4-0.20", "tennis"),
         ("b4-0.20", "just1-0.45", "nowolf"), ("just1-0.45", "sheep1-0.30", "just"), ("sheep1-0.30", "dog1-0.18", "stare"), ("dog1-0.18", "c1-0.25", "dog"),
         ("c1-0.25", "y2-0.12", "second"), ("y2-0.12", "c2-0.10", "yell2"), ("c2-0.10", "nowolf2-0.55", "half"), ("nowolf2-0.55", "gave1-0.45", "tired"), ("gave1-0.45", "little1-0.45", "sausage"), ("little1-0.45", "d1-0.25", "flower"),
         ("d1-0.25", "y3-0.12", "third"), ("y3-0.12", "y3+0.58", "yell3a"), ("y3+0.58", "y3+1.22", "yell3b"), ("y3+1.22", "d2-0.12", "yell3c"), ("d2-0.12", "baker1-0.55", "nobody"), ("baker1-0.55", "e1-0.20", "baker"),
         ("e1-0.20", "cloth1-1.45", "think"), ("cloth1-1.45", "thought1-0.30", "cloth"), ("thought1-0.30", "e2-0.30", "check"), ("e2-0.30", "k1-0.25", "just2"), ("k1-0.25", "never1-0.75", "funny"), ("never1-0.75", "k2-0.15", "single"),
         ("k2-0.15", "e3-0.20", "good"), ("e3-0.20", "yours1-0.75", "mine"), ("yours1-0.75", "still+0.10", "yours"), ("still+0.10", "f1-0.15", "still"), ("f1-0.15", "f2-0.20", "barked"),
         ("f2-0.20", "yell4-1.15", "wanted"), ("yell4-1.15", "again1-0.12", "lure"), ("again1-0.12", "again1+0.62", "path0"), ("again1+0.62", "again1+1.32", "path1"), ("again1+1.32", "until1-0.12", "path2"), ("until1-0.12", "k3-0.25", "path3"),
         ("k3-0.25", "dont1-0.30", "others"), ("dont1-0.30", "g1-0.25", "word"), ("g1-0.25", "good3-1.10", "sit"), ("good3-1.10", "wags1-0.60", "pat"), ("wags1-0.60", "g2-0.20", "wags"), ("g2-0.20", "h1-0.25", "isdog"),
         ("h1-0.25", "k4-0.15", "down"), ("k4-0.15", "h2-0.15", "street"), ("h2-0.15", "h2_e+0.10", "doors"), ("h2_e+0.10", "end", "last"))
TX, TY, TZ = 2.0, -92.0, -27.0                                  # as in fold.py
SEAT, DOG, KEV = (-0.20, 1.08), (0.38, 1.02), (-1.55, 4.10)
STAND = (-0.52, 0.66)                                           # where she jumps up
HOOK = ((0.12, -1.95, 1.06), (0.09, 1.0, 1.00), 47)
RUNV = 2.7


def shot(T, t):
    for a, b, w in SHOTS:
        if t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T(SHOTS[-1][1])


def wx(y):
    q = min(1.0, max(0.0, (-y - 2.0) / 60.0))
    return 1.5 + 3.6 * math.sin(0.115 * (y + 2.0)) * min(1.0, max(0.0, (-y - 2) / 8.0)) * (1 - 0.75 * q)


def zz(x, y):
    """The ground (as in fold.py)."""
    z = 0.030 * math.sin(0.8 * x + 0.5 * y) * math.sin(0.6 * y - 0.7 * x + 1.0)
    z += 3.9 * math.exp(-((y - 20.5 - 0.012 * x * x) / 6.2) ** 2) * (1 + 0.10 * math.sin(0.21 * x + 0.6)) - 0.10 * min(60.0, max(0.0, y - 27)) ** 1.1
    d = min(1.0, max(0.0, (-y - 3.0) / 46.0))
    z += TZ * (d * d * (3 - 2 * d))
    s = min(1.0, max(0.0, (abs(x) - 11.0) / 60.0))
    return z - 16.0 * s ** 1.4 * (1 - d)


def W_(x, y, h):
    return (x, y, zz(x, y) + h)


def P_(y, dx, h):
    """Beside the path."""
    return W_(wx(y) + dx, y, h)


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="gooddog"))
    R_ = (1.4, 20.0)
    zr = zz(*R_)
    dur = lambda w: next(T(b) - T(a) for a, b, k in SHOTS if k == w)    # noqa: E731
    yb0, yp0 = -11.0, -10.0
    yb1, yp1 = yb0 + RUNV * dur("brooms"), yp0 + RUNV * dur("pans")
    PATH = [("0", P_(-2.2, 0.30, 1.75), P_(-9.5, 0.2, 0.55), 33), ("1", P_(-2.4, 0.28, 1.70), P_(-9.5, 0.2, 0.60), 34)]
    A = dict(
        hook=[("0", *HOOK), ("1", (0.11, -1.72, 1.06), (0.09, 1.0, 1.00), 48)],
        faces=[("0", (0.06, -1.80, 1.12), (0.02, 1.0, 1.02), 61), ("1", (0.04, -1.70, 1.11), (0.00, 1.0, 1.02), 65)],
        above=[("0", (0.55, 5.3, 2.7), (0.75, -26.0, -7.4), 31), ("1", (0.75, 7.4, 5.3), (0.95, -30.0, -9.4), 30)],
        night=[("0", (2.55, -2.05, 1.10), (-1.15, 2.5, 1.35), 31), ("1", (2.30, -2.15, 1.18), (-1.15, 2.5, 1.38), 32)],
        flock=[("0", W_(0.02, 3.55, 1.02), W_(0.0, 7.0, 0.72), 39), ("1", W_(0.0, 3.85, 1.00), W_(0.0, 7.0, 0.74), 40)],
        kevin=[("0", W_(-1.02, 1.75, 1.06), W_(-1.46, 3.7, 0.80), 45), ("1", W_(-1.22, 2.30, 0.98), W_(-1.46, 3.65, 0.80), 50)],
        ridge=[("0", (0.50, -3.45, 1.62), (0.58, 8.0, 2.02), 38), ("1", (0.54, -2.95, 1.56), (0.66, 8.0, 2.08), 39)],
        big=[("0", W_(0.55, 9.3, 1.9), (1.38, 20.0, zr + 0.74), 96), ("1", W_(0.60, 9.9, 1.9), (1.38, 20.0, zr + 0.76), 112)],
        over=[("0", W_(-0.10, 4.15, 1.30), (0.75, 13.0, 2.65), 41), ("1", W_(0.02, 4.45, 1.36), (0.85, 13.0, 2.75), 43)],
        atme=[("0", (1.10, 16.3, zr + 0.55), (1.40, 19.5, zr + 0.82), 68), ("1", (1.16, 16.9, zr + 0.62), (1.40, 19.5, zr + 0.83), 88)],
        yell1=[("0", (-0.05, -1.75, 0.92), (-0.42, 0.62, 1.20), 50), ("1", (-0.10, -1.55, 0.92), (-0.43, 0.62, 1.22), 52)],
        wake=[("0", (-0.25, 3.1, 2.25), (1.2, -40, -11.6), 40), ("1", (-0.22, 2.9, 2.35), (1.2, -40, -11.6), 43)],
        run=PATH,
        brooms=[("0", P_(yb0 + 2.55, 1.05, 1.20), P_(yb0 + 0.1, 0.12, 1.28), 41), ("1", P_(yb1 + 2.55, 1.05, 1.20), P_(yb1 + 0.1, 0.12, 1.28), 41)],
        pans=[("0", P_(yp0 + 2.45, -1.15, 1.10), P_(yp0, 0.10, 1.16), 38), ("1", P_(yp1 + 2.45, -1.15, 1.10), P_(yp1, 0.10, 1.16), 38)],
        tennis=[("0", W_(1.05, 0.95, 1.20), W_(1.55, -1.75, 1.18), 38), ("1", W_(1.10, 0.55, 1.28), W_(1.55, -1.75, 1.34), 41)],
        nowolf=[("0", W_(0.35, -4.1, 2.35), (0.95, 14.0, 2.45), 37), ("1", W_(0.45, -3.8, 2.30), (1.0, 14.0, 2.50), 38)],
        just=[("0", (-0.25, -1.75, 1.10), (-0.45, 0.66, 1.05), 50), ("1", (-0.28, -1.55, 1.10), (-0.45, 0.66, 1.06), 52)],
        stare=[("0", W_(0.0, 4.35, 0.92), W_(0.0, 7.0, 0.76), 45), ("1", W_(0.0, 4.42, 0.92), W_(0.0, 7.0, 0.76), 45)],
        dog=[("0", (0.95, -1.45, 0.92), (0.46, 1.02, 0.70), 47), ("1", (0.90, -1.15, 0.90), (0.46, 1.02, 0.72), 50)],
        second=[("0", (0.52, 4.25, 1.66), (0.27, -3.5, 0.55), 38), ("1", (0.48, 3.75, 1.58), (0.27, -3.5, 0.60), 42)],
        yell2=[("0", (-0.02, -1.35, 1.10), (-0.20, 0.98, 1.06), 66), ("1", (-0.04, -1.20, 1.10), (-0.20, 0.98, 1.07), 68)],
        half=PATH,
        tired=[("0", (0.10, 1.35, 1.42), W_(0.72, -2.1, 1.20), 33), ("1", (0.02, 1.15, 1.42), W_(0.78, -2.1, 1.22), 34)],
        sausage=[("0", (1.05, -0.62, 0.98), (0.42, 0.92, 0.86), 52), ("1", (0.95, -0.50, 0.97), (0.41, 0.92, 0.87), 55)],
        flower=[("0", (0.60, -1.25, 0.98), (0.56, 0.92, 0.87), 54), ("flower1-0.2", (0.58, -1.05, 0.97), (0.53, 0.92, 0.88), 56), ("1", (0.52, -0.95, 0.96), (0.46, 0.92, 0.89), 64)],
        third=[("0", W_(-3.05, 1.70, 1.00), W_(-2.95, 4.0, 0.80), 41), ("1", W_(-0.90, 1.66, 1.00), W_(-0.90, 4.0, 0.82), 36)],
        yell3a=[("0", (-0.30, -0.42, 1.22), (-0.52, 0.62, 1.22), 48), ("1", (-0.31, -0.40, 1.22), (-0.52, 0.62, 1.23), 48)],
        yell3b=[("0", (1.75, -2.35, 0.70), (-0.42, 0.70, 1.15), 44), ("1", (1.72, -2.32, 0.70), (-0.42, 0.70, 1.15), 44)],
        yell3c=[("0", W_(0.4, 12.6, 3.3), (0.5, -26.0, -7.0), 36), ("1", W_(0.3, 13.2, 3.7), (0.5, -26.0, -7.2), 34)],
        nobody=PATH,
        baker=[("0", P_(-1.9, 0.62, 1.42), P_(-7.0, 0.1, 0.95), 47), ("1", P_(-0.6, 0.50, 1.52), P_(-3.4, 0.1, 1.28), 47)],
        think=[("0", (0.10, -1.75, 1.22), (-0.32, 0.66, 1.14), 52), ("1", (0.02, -1.50, 1.20), (-0.34, 0.66, 1.15), 55)],
        cloth=[("0", W_(-1.12, 1.95, 1.12), W_(-1.30, 4.3, 1.04), 33), ("1", W_(-1.20, 2.10, 1.10), W_(-1.32, 4.3, 1.04), 34)],
        check=[("0", W_(-1.48, 0.95, 1.22), W_(-1.48, 3.6, 0.98), 35), ("1", W_(-1.49, 1.25, 1.16), W_(-1.49, 3.6, 0.96), 37)],
        just2=[("0", W_(-1.20, 1.95, 0.96), W_(-1.52, 3.65, 0.84), 46), ("1", W_(-1.30, 2.35, 0.92), W_(-1.52, 3.65, 0.83), 54)],
        funny=[("0", (0.15, -1.75, 1.28), (0.84, 1.15, 1.24), 45), ("1", (0.20, -1.55, 1.30), (0.86, 1.15, 1.27), 47)],
        single=[("0", (0.86, -0.72, 1.12), (0.18, 4.6, 0.92), 40), ("1", (0.82, -0.62, 1.12), (0.16, 4.6, 0.92), 42)],
        good=[("0", (0.40, -1.90, 1.22), (0.72, 1.10, 1.04), 44), ("1", (0.42, -1.70, 1.18), (0.68, 1.08, 1.02), 47)],
        mine=[("0", (0.28, -1.05, 1.06), (-0.19, 1.0, 1.04), 66), ("1", (0.24, -0.92, 1.06), (-0.19, 1.0, 1.05), 70)],
        yours=[("0", (0.42, -2.45, 1.18), (0.42, 1.08, 1.10), 42), ("1", (0.42, -2.30, 1.18), (0.42, 1.08, 1.09), 43)],
        still=[("0", (0.44, -2.35, 1.16), (0.44, 1.08, 1.08), 39), ("1", (0.44, -2.05, 1.12), (0.44, 1.08, 1.05), 41)],
        barked=[("0", (0.55, -0.80, 1.00), (0.38, 0.80, 0.90), 60), ("1", (0.50, -0.55, 0.98), (0.38, 0.80, 0.91), 68)],
        wanted=[("0", W_(-0.4, 9.2, 1.9), (1.20, 20.0, zr + 0.66), 84), ("1", W_(-0.2, 9.6, 1.9), (1.25, 20.0, zr + 0.68), 94)],
        lure=[("0", (1.92, 21.75, zr + 1.42), (0.55, 5.0, 1.35), 40), ("1", (1.84, 21.60, zr + 1.36), (0.50, 5.0, 1.30), 45)],
        path0=PATH, path1=PATH, path2=PATH, path3=[PATH[0], ("1", P_(-2.9, 0.22, 1.60), P_(-9.5, 0.2, 0.62), 35)],
        others=[("0", (-0.16, -1.85, 1.24), (-0.36, 1.05, 1.17), 46), ("1", (-0.18, -1.65, 1.22), (-0.38, 1.05, 1.17), 48)],
        word=[("0", (-0.55, -0.95, 1.30), W_(-0.86, 1.75, 1.46), 50), ("1", (-0.58, -0.70, 1.32), W_(-0.90, 1.95, 1.50), 54)],
        sit=[("0", (0.30, 4.3, 2.35), (0.95, -22, -7.4), 36), ("1", (0.26, 4.0, 2.25), (0.95, -22, -7.2), 38)],
        pat=[("0", (0.10, -1.70, 1.10), (0.13, 1.0, 1.01), 50), ("1", (0.12, -1.55, 1.09), (0.15, 1.0, 1.01), 52)],
        wags=[("0", (1.25, 3.10, 0.78), (0.20, 1.20, 0.56), 37), ("1", (1.18, 2.95, 0.74), (0.21, 1.20, 0.54), 39)],
        isdog=[("0", (0.62, -0.70, 1.02), (0.36, 0.84, 0.95), 58), ("1", (0.56, -0.52, 1.01), (0.36, 0.84, 0.96), 62)],
        down=[("0", (0.12, 3.9, 2.35), (1.35, -44, -13.6), 42), ("1", (0.12, 3.6, 2.30), (1.55, -44, -13.4), 48)],
        street=[("0", (TX + 1.15, TY + 17.3, TZ + 1.50), (TX - 1.2, TY + 9.0, TZ + 1.55), 34), ("1", (TX + 1.15, TY + 16.3, TZ + 1.50), (TX - 0.5, TY + 8.0, TZ + 1.60), 34)],
        doors=[("0", (TX + 0.6, TY + 26.0, TZ + 5.6), (TX, TY + 4.0, TZ + 0.9), 36), ("1", (TX + 0.6, TY + 28.5, TZ + 7.4), (TX, TY + 4.0, TZ + 1.0), 34)],
        last=[("0", (0.13, -2.10, 1.06), HOOK[1], 46), ("1", *HOOK)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        n0 = len(out)
        for i, (k, p, q_, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") or k.startswith("0.") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
        for i in range(n0 + 1, len(out)):                       # inside a shot the camera turns the short way round
            k, p, y, *z = out[i]
            y0 = out[i - 1][2]
            while y - y0 > 180:
                y -= 360
            while y - y0 < -180:
                y += 360
            out[i] = (k, p, y, *z)
    return out


def build(st):
    import bpy
    import birch as BI
    import fold as M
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
    st.make = dict(hill=lambda: M.Hill(m, sc), town=lambda: M.Town(m), stars=lambda: M.CN.stars(5, 700), moon=lambda: M.CN.Moon(m), dog=lambda: M.Rex(sc, m), me=lambda: M.me_(m), wee=lambda: M.wee_(m), bak=lambda: M.baker_(m),
                   fm=lambda: M.flockmeshes(m), kev=lambda: M.Sheep(m, "fo_kev", st.got["fm"][2], True), sheep=lambda: [M.Sheep(m, f"fo_s{i}", st.got["fm"][(0, 1, 2, 0, 1, 0, 2, 1, 0)[i]]) for i in range(9)], folk=lambda: M.Folk(m, 26),
                   lan=lambda: M.lantern(m), pin=lambda: M.rolling(m), saus=lambda: M.sausage(m), blm=lambda: M.bloom(m), arm=lambda: M.sleeve(m, "fo_arm", 1), glint=lambda: M.SA.Glint(m))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.pt = M.BZ.lamp("lant0", "POINT", (1.0, 0.60, 0.24), 0.0, 0.05)
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.3))
    st.says = {k: BI.words("gooddog", [k]) for k in ("y1", "y2", "y3", "k1", "k2", "k3", "k4")}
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


WARM, PALE, COLD = (1.0, 0.72, 0.42), (1.0, 0.92, 0.82), (0.62, 0.76, 1.0)
def animate(st, f):
    import birch as BI
    import boto as BT
    import fold as M
    from mathutils import Matrix, Vector as V3
    PI, S, C = math.pi, math.sin, math.cos
    tr, rot, B = Matrix.Translation, Matrix.Rotation, M.B
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = V3(f["cam"].translation)
    sc, m = st.sc, st.m
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
        calm()
    g = st.got
    hill, town, dg, me, wee, bak, kev, folk = g["hill"], g["town"], g["dog"], g["me"], g["wee"], g["bak"], g["kev"], g["folk"]
    # ---- everything away
    me.hide(), wee.hide(), bak.hide(), dg.set(), folk.set(), kev.set()
    for q in g["sheep"]:
        q.set()
    for q in ("lan", "pin", "saus", "blm"):
        g[q].matrix_world = M.FAR
    g["arm"].place(), g["glint"].set(), g["moon"].set(cam)
    down = w in ("street", "doors")
    hill.set(True, 1.0, t, cam), town.set(True, 0.0)
    for q in st.area:
        q.data.energy = 0.0
    st.pt.data.energy, st.pt.location = 0.0, (0, 0, -300)
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.3) - 1.7) / 0.085)    # noqa: E731
    lips = lambda k: BI.talk(st.says[k], t) if T(k) - 0.05 <= t <= T(k + "_e") + 0.10 else 0.0    # noqa: E731

    # ---- light: one moon, one fire
    def night(x=0.62, moon=(0.10, 1.0, 0.33), size=0.075, glow=0.26, d=(0.30, -0.75, -0.60), e=1.5, k=1.3):
        st.sky((0.070, 0.105, 0.190), (0.012, 0.016, 0.060), 1.0)
        if st.__dict__.get("fog") != 1:
            st.fog = 1
            BI.mist((0.055, 0.080, 0.150))
        st.amb.default_value = k
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, (0.55, 0.68, 1.0), 0.03
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        sc.view_settings.exposure = x
        g["moon"].set(cam, moon, size, glow)

    def key(k, q, e, side=0.7, up=0.7, dist=1.9, size=0.7, col=PALE):
        """A lamp beside the camera: side in radians (+ to the camera's right)."""
        q = V3(q)
        d = V3((cam.x - q.x, cam.y - q.y, 0)).normalized()
        s = V3((-d.y, d.x, 0))
        F(k, q + (d * C(side) + s * S(side)) * dist + V3((0, 0, up)), q, size, e, col)

    def rim(k, q, e, off=(-0.9, 1.7, 1.3), col=COLD, size=0.6):
        F(k, V3(q) + V3(off), q, size, e, col)

    # ---- she
    def hand(X, p, F_, n):
        R = X.to_3x3().normalized()
        return B.grip(X @ V3(p), (R @ V3(F_)).normalized(), (R @ V3(n)).normalized())

    def frame(x, y, turn, z=0.0, lean=0.0, k=None):
        return tr((x, y, z)) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(k or me.k, 4)

    def fc(**kw):
        d = dict(lids=1 - blink(), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        d.update(kw)
        return d

    def sit(nod=0.0, head=0.0, lean=0.05, hands=None, hint=(0.55, 0.45, -0.60), signs=("open", "open"), turn=0.0, tilt=0.0, **face):
        """On the log. hands(X): the two matrices, None = on the knees."""
        X = frame(*SEAT, turn, M.SEAT.z + me.off, lean)
        H_ = [hand(X, (s * 0.085, -0.330, 0.770), (-s * 0.10, -0.93, -0.30), (0, 0.30, -0.95)) for s in (-1, 1)]
        if hands:
            H_ = [a or b for a, b in zip(hands(X), H_)]
        me.sit(*SEAT, turn, M.SEAT.z, nod=nod, head=head, lean=lean, tilt=tilt, hands=tuple(H_), hint=hint, face=fc(**face))
        for q, k in zip(me.g.hands, signs):
            q.sign(k)
        return X

    def up_(x=STAND[0], y=STAND[1], turn=0.0, hands=None, signs=("rest", "rest"), hint=(0.55, 0.45, -0.60), lean=0.0, step=None, nod=0.0, head=0.0, **face):
        z = M.gz1(x, y)
        X = frame(x, y, turn, z, lean)
        me.stand(x, y, turn, z, nod=nod, head=head, lean=lean, step=step, hands=hands(X) if hands else (None, None), hint=hint, face=fc(**face))
        for q, k in zip(me.g.hands, signs):
            q.sign(k)
        return X
    cup = lambda X: tuple(hand(X, (s * 0.118, -0.300, 1.245), (-s * 0.50, -0.30, 0.80), (-s * 0.60, 0.62, -0.30)) for s in (-1, 1))    # noqa: E731

    def yell(k, **kw):
        j = lips(k)
        return dict(jaw=min(1.0, 1.25 * j), lids=1.12 - 0.35 * j, smile=-0.25, **kw)

    # ---- the dog
    def dog(wag=0.55, rate=13.0, flower=True, x=DOG[0], y=DOG[1], turn=0.0, sit_=1.0, **kw):
        kw.setdefault("look", (4 * S(0.9 * t), 2 * S(1.3 * t)))
        dg.set(x, y, turn, z=M.gz1(x, y), sit=sit_, wag=(wag, rate), t=t, flower=flower, **kw)

    def wolf(x, y, turn, flower=False, **kw):
        kw.setdefault("eyes", 1.5)
        dg.set(x, y, turn, dog=0.0, z=M.gz1(x, y), flower=flower, t=t, tongue=False, **kw)

    def petting(X, dz=0.0):
        """Her left hand between his ears."""
        P = dg.at((0.515, -0.030, 1.028)) + V3((0, 0, 0.030 + dz))
        return B.grip(P + V3((-0.105, 0.075, 0.030)), V3((0.80, -0.55, -0.14)), V3((-0.10, 0.05, -0.99)))

    # ---- the sheep
    def flock(look_at=None, skip=(), put=None):
        """Where they usually stand: as far from the dog as they can."""
        for i, (x, y, a, gr) in enumerate(put or ((-2.4, 6.6, 0.5, 1), (-0.9, 7.0, -0.4, 0), (0.5, 7.7, 1.9, 1), (1.9, 6.7, -0.8, 1), (3.1, 8.0, 0.3, 0), (-0.2, 9.4, -2.0, 1), (2.2, 9.6, 1.1, 1), (4.5, 6.9, -1.5, 1), (-3.3, 9.0, 0.9, 0))):
            if i in skip:
                continue
            if look_at is not None:
                a = math.atan2(look_at[0] - x, y - look_at[1])
                gr = 0
            gr = gr * (0.90 + 0.06 * S(0.8 * t + i))
            g["sheep"][i].set(x, y, a, M.gz1(x, y), graze=gr, look=(0.15 * S(0.5 * t + 2 * i) * (look_at is None), 0.0), chew=S(6.5 * t + 1.7 * i) * (0.5 if look_at is None else 0.0), ears=(0.2 * S(1.1 * t + i), 0.2 * S(1.3 * t + i)))

    def three(chew, y=7.0, dx=0.66):
        for i, x in enumerate((-dx, 0.0, dx)):
            g["sheep"][i].set(x, y + (0.0, 0.12, 0.05)[i], (0.10, 0.0, -0.10)[i], M.gz1(x, y), chew=chew * S(7.0 * t + 0.35 * i), look=(0.0, 0.05), tilt=0.05 * S(0.9 * t + 2 * i), ears=(0.3 * S(0.8 * t + i), 0.3 * S(0.7 * t + 2 * i)))

    def kevin(x=KEV[0], y=KEV[1], a=0.12, chew=1.0, **kw):
        roll = 0.35 * S(0.8 * t)
        kw.setdefault("eyes", ((-0.55 + 0.15 * S(0.7 * t), 0.62 + roll * 0.4), (0.75 + 0.2 * S(0.55 * t + 1), -0.55 - roll * 0.5)))
        kev.set(x, y, a, M.gz1(x, y), chew=chew * S(5.2 * t), tilt=0.10 * S(0.65 * t), ears=(0.35 * S(0.9 * t), 0.35 * S(1.2 * t + 1)), **kw)

    # ---- the town on its feet
    def coming(who, lead, v, gap=1.0):
        """People on the path: the first one is `lead` metres of y from the top."""
        L = []
        for i, a in enumerate(who):
            y = lead - 0.92 * gap * (i // 2) - 0.35 * gap * (i % 2) - 0.2 * S(3.1 * i)
            x = wx(y) + (-0.52, 0.50)[i % 2] + 0.16 * S(2.3 * i)
            ph = (abs(v) * t * 1.05 + 0.37 * i) % 1.0
            L.append((a, int(ph * 6) % 6, tr((x, y, zz(x, y) + 0.030 * abs(S(2 * PI * ph)))) @ rot(PI - 0.30 * C(0.115 * (y + 2)) * 0.9, 4, "Z")))
        return L

    def standing(L, q=6):
        return [(a, (q if isinstance(q, int) else q[i]), tr((x, y, zz(x, y))) @ rot(tn, 4, "Z")) for i, (a, x, y, tn) in enumerate(L)]

    # ---- the baker and his lantern
    def lamp(at, e=9.0, sw=0.0, dz=0.0):
        g["lan"].matrix_world = tr(at) @ rot(sw, 4, "X")
        st.pt.location, st.pt.data.energy = V3(at) + V3((0, 0, -0.16 + dz)), e

    def baker(x, y, turn, walked=None, lean=0.0, drop=0.0, face=None, right="lamp", left=None, hint=(0.75, 0.35, -0.55), pin=True, **kw):
        """right: 'lamp' (he carries it), a matrix, or None. left: a function of his frame, 'pin' or None."""
        z = zz(x, y)
        X = tr((x, y, z)) @ rot(turn, 4, "Z")
        Xk = X @ Matrix.Scale(bak.k, 4)
        ws = BT.stride(walked, bak.k) if walked is not None else {}
        ws.pop("hands", None), ws.pop("hint", None)
        drop, lean = drop + ws.pop("drop", 0.0), lean + ws.pop("lean", 0.0)
        hs = [None, None]
        if right == "lamp":
            P = Xk @ V3((-0.250, -0.300, 1.10 + (0.012 * S(5 * walked) if walked is not None else 0.0)))
            R = X.to_3x3()
            hs[0] = M.GO.clench(bak.g.hands[0], P, R @ V3((0.10, -1.0, 0.0)), R @ V3((0.05, 0.0, -1.0)), -1, bak.k)
            sw = 0.10 * S(5.4 * walked) if walked is not None else 0.03 * S(2 * t)
            g["lan"].matrix_world = tr(P) @ rot(turn, 4, "Z") @ rot(sw, 4, "X")
            st.pt.location, st.pt.data.energy = P + V3((0, 0, -0.16)) + (cam - P).normalized() * 0.10, 5.0
        elif right is not None:
            hs[0] = right(Xk)
        if left == "pin":
            P, R = Xk @ V3((0.300, -0.05, 0.86)), X.to_3x3()
            al = R @ V3((0.05, -0.75, -0.55))
            hs[1] = M.GO.clench(bak.g.hands[1], P, al, R @ V3((0.1, -0.35, -0.9)), 1, bak.k)
            g["pin"].matrix_world = tr(P) @ al.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
        elif left is not None:
            hs[1] = left(Xk)
        kw = dict(ws, **kw)
        if walked is None and drop:
            kw.setdefault("feet", ((-0.10, 0.06, 0, 0), (0.10, -0.20, 0, 0)))
        bak.pose(X, dict(lids=0.95 - blink(1.1), smile=0.2, jaw=0.0, gaze=(0, 0)) | (face or {}), lean=lean, drop=drop, hands=tuple(hs), hint=hint, **kw)
        for i, h in enumerate(bak.g.hands):
            if hs[i] is None:
                h.set((0.35, 0.40, 0.46, 0.52), 0.25)
        return Xk
    hero, wide = (0.1, 1.0, 1.0), 1.0
    wag1 = 0.55

    # ================================================================ three times
    if w in ("hook", "last"):
        night(0.66, (-0.085, 1.0, 0.335), 0.080, 0.24)
        up = ease(t, 0.12, 0.42) if w == "hook" else 1 - ease(t, t1 - 0.62, t1 - 0.30)      # 1: a dog
        wg = ease(t, 0.35, 0.70) if w == "hook" else 1 - ease(t, t1 - 1.00, t1 - 0.72)
        dog(0.55 * wg, 13.0, True, dog=up, eyes=0.5 * (1 - up), tongue=up > 0.6, jaw=0.20 * up, look=(-3 * (1 - up), 0), gaze=(0.0, 0.05))
        if w == "hook":
            sit(nod=-0.02, head=0.0, lids=1.0 - blink(0.9), smile=-0.12, gaze=(0.0, 0.05))
        else:
            q = ease(t, t0 + 0.05, t0 + 0.35) - ease(t, t1 - 0.45, t1 - 0.12)
            sit(nod=-0.02 + 0.06 * q, head=0.55 * q, lids=1.0 - blink(0.9), smile=-0.12 + 0.05 * q, gaze=(0.55 * q, -0.1 * q + 0.05))
        key(0, (0.1, 1.0, 1.1), 26, 0.6, 0.6, 2.0), flock(skip=(1, 2))
        hero, wide = (0.1, 0.85, 1.05), 1.4
    elif w == "faces":
        night(0.66, (-0.085, 1.0, 0.335), 0.080, 0.24)
        dog(0.55, look=(6 * S(1.6 * u), 0), gaze=(0.0, 0.0))
        q = ease(t, T("lying1") - 0.35, T("lying1") - 0.1) * (1 - ease(t, T("once1") + 0.45, T("once1") + 0.8))
        sit(nod=0.0, head=0.26 * S(9.5 * (t - T("lying1") + 0.35)) * q, lids=1.05 - blink(1.7), smile=-0.35, gaze=(-0.26 * S(9.5 * (t - T("lying1") + 0.35)) * q, 0.0))
        key(0, (0.1, 1.0, 1.1), 26, 0.6, 0.6, 2.0), flock(skip=(1, 2))
        hero, wide = (0.05, 0.92, 1.05), 1.1
    elif w == "above":
        night(0.80, None, 0.0, 0.0, (0.25, 0.70, -0.62), 1.8, 1.45)
        town.set(True, 0.34), dog(0.5), sit(), flock(put=((-1.55, -2.2, 1.4, 1), (-2.4, -3.9, -1.2, 1), (3.35, -2.4, 1.9, 1), (3.0, -4.2, -1.6, 0), (-0.6, -4.3, 2.4, 1), (4.0, -5.4, 1.4, 1), (-3.2, -6.0, 0.6, 1)))
        rim(1, (0.1, 1.1, 1.0), 30, (0.4, 2.6, 2.6))
        hero, wide = (0.1, 1.0, 0.9), 4.0
    elif w == "night":
        night(0.72, (-0.62, 1.0, 0.42), 0.055, 0.24)
        dog(0.45, look=(-12, 4)), sit(nod=-0.18, head=-0.30, gaze=(-0.2, 0.3), smile=0.05), flock(), kevin()
        key(0, (0.1, 1.0, 1.0), 40, 0.5, 0.8, 2.4)
        hero, wide = (0.1, 1.0, 0.9), 2.5
    elif w in ("flock", "stare"):
        night(0.72, (0.25, 1.0, 0.42), 0.055, 0.22)
        three(1.0 if w == "flock" else 0.0)
        key(0, (0, 6.7, 0.9), 62, 0.55, 0.8, 2.2, 0.8, WARM), rim(1, (0, 7.0, 0.8), 30)
        hero, wide = (0, 6.5, 0.85), 1.2
    elif w == "kevin":
        night(0.72, (-0.5, 1.0, 0.40), 0.055, 0.22)
        kevin(chew=ease(t, t0, t0 + 0.4)), flock(skip=(0, 1))
        key(0, (-1.5, 3.7, 0.85), 40, 0.6, 0.7, 1.8, 0.7, WARM), rim(1, (-1.5, 4.0, 0.8), 26)
        hero, wide = (-1.48, 3.55, 0.85), 1.0
    # ================================================================ the first night
    elif w == "ridge":
        R = M.RIDGE
        night(0.70, V3((R.x, R.y, R.z + 0.75)) - cam, 0.085, 0.30)
        up_(turn=PI + 0.16, nod=-0.10, signs=("rest", "rest")), wolf(R.x, R.y, -PI / 2, look=(-55 * ease(t, t0, t0 + 1.2), 0), gait="stand", s=1.45)
        flock(skip=(3,))
        rim(1, (-0.5, 0.7, 1.0), 16, (0.9, -1.6, 1.0), WARM), F(2, (1.2, -0.6, 1.6), (0.38, 1.0, 0.0), 0.5, 18, PALE)
        hero, wide = (0.0, 0.9, 0.6), 8.0
    elif w in ("big", "atme", "wanted"):
        R = M.RIDGE
        q = ease(t, t0 + 0.2, t0 + 1.5)
        head = V3((R.x, R.y, R.z + 0.86))
        night(0.62, head - cam + V3((0.25 if w == "atme" else 0.0, 0, 0.35)), 0.080, 0.28)
        if w == "big":
            wolf(R.x, R.y, -PI / 2, look=(-60 * q, -3 * q), low=0.10, gait="stand")
        elif w == "atme":
            wolf(R.x, R.y, 0.06, look=(5 - 5 * q, -4), low=0.15 + 0.25 * q, gait="stand", eyes=1.4 + 0.5 * q)
        else:                                                   # he sits among them, and nobody minds: he isn't even looking
            wolf(R.x - 0.1, R.y, 0.10, sit=1.0, look=(0, -4), gait="stand", eyes=1.6)
            for i, (x, y, a) in enumerate(((0.05, 19.7, 0.9), (2.25, 19.9, -0.7), (3.4, 20.6, 1.4))):
                g["sheep"][i].set(x, y, a, M.gz1(x, y), graze=0.92, chew=S(6 * t + i))
        key(0, head, (22 if w == "big" else 60) if w != "atme" else 34, 0.5, 0.9, 3.2 if w != "atme" else 2.0, 0.9, COLD)
        hero, wide = tuple(head), 1.2
    elif w == "over":
        R = M.RIDGE
        night(0.74, V3((R.x, R.y, R.z + 0.75)) - cam, 0.085, 0.28)
        wolf(R.x, R.y, 0.0, look=(0, -3), gait="stand", eyes=1.7)
        for i, (x, y, a) in enumerate(((-0.95, 6.9, 1.2), (0.75, 7.3, -1.0), (1.9, 8.6, 0.6), (-0.2, 9.3, 2.2))):
            g["sheep"][i].set(x, y, a, M.gz1(x, y), graze=0.92 + 0.05 * S(0.9 * t + i), chew=S(6 * t + i))
        key(0, (0.2, 7.2, 0.7), 70, 0.6, 1.0, 2.8, 0.9, WARM)
        hero, wide = (0.3, 7.4, 0.8), 6.0
    elif w == "yell1":
        night(0.66, (-0.35, 1.0, 0.36), 0.07, 0.24)
        up_(hands=cup, signs=("open", "open"), hint=(0.75, 0.1, -0.6), nod=-0.12, lean=-0.03 + 0.05 * lips("y1"), **yell("y1", gaze=(0.1, 0.1))), flock(look_at=STAND)
        key(0, (-0.5, 0.6, 1.2), 26, 0.6, 0.5, 1.9)
        hero, wide = (-0.5, 0.52, 1.22), 1.0
    elif w == "wake":
        night(0.80, None, 0.0, 0.0, (0.25, 0.70, -0.62), 1.8, 1.45)
        town.set(True, 1.0 * ease(t, t0 + 0.10, t0 + 0.60))
        up_(hands=cup, signs=("open", "open"), hint=(0.75, 0.1, -0.6), nod=-0.12)
        rim(1, (-0.5, 0.7, 1.0), 20, (0.6, 2.2, 2.0))
        hero, wide = (-0.4, 0.7, 1.0), 6.0
    elif w in ("run", "brooms", "pans", "half", "nobody", "path0", "path1", "path2", "path3"):
        night(0.86, None, 0.0, 0.0, (0.35, 0.55, -0.72), 1.7, 1.5)
        lit = dict(run=1.0, brooms=1.0, pans=1.0, half=0.67, path0=1.0, path1=0.67, path2=0.0).get(w, 0.0)
        town.set(True, lit)
        if w in ("run", "path0"):
            L = coming((3, 0, 1, 2, 4, 6, 5, 0, 1, 3, 2, 4, 0, 6, 1, 5, 3, 2, 0, 4), -8.8 + (0 if w == "run" else 2.3) + RUNV * u, RUNV)
        elif w == "brooms":
            L = coming((0, 5, 0, 6, 1, 3, 5, 2), -11.0 + RUNV * u, RUNV)
        elif w == "pans":
            L = coming((1, 4, 3, 1, 0, 4, 6), -10.0 + RUNV * u, RUNV)
        elif w in ("half", "path1"):
            L = coming((3, 1, 4, 0, 2, 5, 6, 1), -8.4 + (0 if w == "half" else 1.6) + 1.35 * u, 1.35, 1.25)
        else:
            L = []
        folk.set(L)
        if w == "path2":
            y = -6.4 + 0.95 * u
            baker(wx(y), y, PI - 0.25, walked=0.95 * u, left="pin")
        y = {"brooms": -11.0 + RUNV * u, "pans": -10.0 + RUNV * u}.get(w, -6.5)
        c = V3((wx(y), y, zz(wx(y), y) + 1.2))
        if L or w == "path2":
            key(0, c, 95 if w not in ("brooms", "pans") else 60, 0.5, 1.0, 2.8 if w not in ("brooms", "pans") else 2.2, 0.9, WARM)
        hero, wide = tuple(c), 3.0 if w not in ("brooms", "pans") else 1.4
        if w in ("nobody", "path3"):
            key(0, P_(-4.5, 0.2, 0.3), 40, 0.4, 1.4, 2.5, 1.2, COLD)
    elif w == "tennis":
        night(0.86, None, 0.0, 0.0, (0.35, 0.55, -0.72), 1.7, 1.5)
        town.set(True, 1.0)
        q = min(1.0, u / 1.35)                                  # he is a little late
        y = -3.75 + 2.0 * (1.6 * q - 0.6 * q ** 3)
        folk.set([(2, int(2.6 * y * 1.2 % 6) if q < 1 else 1, tr((1.55, y, zz(1.55, y))) @ rot(PI + 0.05, 4, "Z"))] + standing(((1, 0.80, -1.95, PI - 1.1), (6, 2.42, -1.95, PI + 1.0), (0, 1.12, -3.0, PI - 0.5), (4, 2.02, -3.0, PI + 0.6), (3, 0.30, -3.2, PI - 0.7), (5, 2.95, -2.9, PI + 0.8)), 6))
        key(0, (1.55, -1.75, 1.3), 60, 0.6, 0.7, 2.2, 0.8, WARM)
        hero, wide = (1.55, -1.85, 1.5), 1.4
    elif w == "nowolf":
        R = M.RIDGE
        night(0.80, V3((R.x + 0.4, R.y, R.z + 1.6)) - cam, 0.085, 0.28)
        folk.set(standing(((0, -0.50, -0.35, PI + 0.1), (3, 0.22, -1.05, PI - 0.05), (2, 0.98, -0.45, PI), (1, 1.62, -1.10, PI + 0.1), (6, 2.30, -0.30, PI - 0.15), (4, -1.05, -1.0, PI - 0.1), (5, 0.62, -1.75, PI), (0, 2.0, -1.9, PI)), 6))
        flock(skip=(1, 2))
        key(0, (0.7, -0.9, 1.2), 60, 0.7, 1.2, 2.4, 0.9, WARM)
        hero, wide = (0.7, -0.6, 1.3), 9.0
    elif w == "just":
        night(0.66, (-0.30, 1.0, 0.36), 0.07, 0.24)
        q = ease(t, t0 + 0.25, t0 + 0.55) * (1 - ease(t, t1 - 0.25, t1))
        up_(hands=lambda X: tuple(hand(X, (s * (0.235 + 0.045 * q), -0.05 - 0.20 * q, 0.80 + 0.23 * q), (s * 0.55 * q, -0.55 * q - 0.12, -1 + 1.0 * q), (-s * 0.6 * (1 - q), -0.1, 0.9 * q + 0.05)) for s in (-1, 1)), signs=("open", "open"), hint=(0.55, 0.60, -0.55),
            head=0.10 * S(2.2 * u), smile=-0.35 + 0.25 * q, gaze=(0.35 * S(3.0 * u), 0.15), lids=1.0 - blink(0.4))
        folk.set(standing(((1, 0.75, 1.75, 1.0), (2, -1.45, 1.55, -0.9), (0, -0.05, 2.45, 0.1), (3, -0.95, 2.6, -0.3), (6, 0.62, 2.9, 0.4)), 6))
        key(0, (-0.5, 0.6, 1.1), 26, 0.6, 0.5, 1.9)
        hero, wide = (-0.5, 0.55, 1.15), 1.2
    elif w == "dog":
        night(0.66, (-0.20, 1.0, 0.36), 0.07, 0.24)
        dog(0.62, 14.0, False, look=(-12 * ease(t, t0 + 0.4, t0 + 1.0) + 24 * ease(t, t0 + 1.7, t0 + 2.4), 4))
        wee.stand(0.84, 1.14, -1.40, M.gz1(0.84, 1.14), nod=0.05, hands=(None, B.grip(dg.root.matrix_world @ V3((0.075, 0.235, 0.70)) + V3((0.10, 0.02, 0.05 + 0.012 * S(8 * t))), V3((-0.75, -0.35, -0.55)), V3((-0.45, 0.10, -0.88)))), hint=(0.55, 0.35, -0.6), face=dict(lids=1 - blink(1.0), smile=0.8, jaw=0.2))
        for h in wee.g.hands:
            h.sign("open")
        folk.set(standing(((1, -0.42, 1.95, 0.4), (2, 1.45, 2.05, -0.5), (3, 0.42, 2.45, 0.0), (0, 2.1, 1.6, -0.9)), 6))
        key(0, (0.45, 0.9, 0.85), 30, 0.6, 0.6, 1.9)
        hero, wide = (0.40, 0.75, 0.90), 1.0
    # ================================================================ the second night
    elif w == "second":
        night(0.86, None, 0.0, 0.0, (0.25, 0.70, -0.62), 1.6, 1.35)
        q = ease(t, t0 + 0.3, t0 + 1.7)
        y = -3.25 + 1.25 * q
        wolf(0.62, y, PI - 0.05, look=(-4, -4), low=0.30, gait="walk" if q < 1 else "stand", dist=1.25 * q / dg.S_)
        sit(nod=-0.02, head=0.12, lids=1.1, lean=0.02)
        F(0, (1.3, -0.5, 1.5), (0.62, y, 0.7), 0.6, 60, WARM), F(2, (1.0, 2.3, 1.5), (0.38, 1.0, 0.0), 0.5, 14, PALE), rim(1, (-0.2, 1.1, 1.1), 12, (-0.8, 1.6, 1.0))
        hero, wide = (0.62, y + 0.5, 0.8), 2.5
    elif w == "yell2":
        night(0.66, (-0.30, 1.0, 0.36), 0.07, 0.24)
        sit(hands=lambda X: tuple(hand(X, (s * 0.118, -0.300, 1.245), (-s * 0.50, -0.30, 0.80), (-s * 0.60, 0.62, -0.30)) for s in (-1, 1)), hint=(0.75, 0.1, -0.6), nod=-0.10, lean=-0.04 + 0.05 * lips("y2"), **yell("y2")), flock(look_at=SEAT)
        key(0, (-0.2, 1.0, 1.1), 24, 0.6, 0.5, 1.9)
        hero, wide = (-0.2, 0.95, 1.08), 1.0
    elif w == "tired":
        night(0.86, None, 0.0, 0.0, (0.35, 0.55, -0.72), 1.7, 1.5)
        town.set(True, 0.67)
        folk.set(standing(((1, 0.02, -1.75, PI + 0.15), (3, 0.72, -2.25, PI), (4, 1.28, -1.55, PI - 0.1), (0, 1.62, -2.6, PI - 0.1), (5, 0.42, -1.45, PI + 0.05)), (7, 6, 7, 7, 7)))
        key(0, (0.8, -1.9, 1.2), 62, 0.5, 0.8, 2.6, 0.9, WARM)
        hero, wide = (0.7, -1.9, 1.3), 2.0
    elif w == "sausage":
        night(0.66, (-0.40, 1.0, 0.36), 0.07, 0.24)
        a, b = T("sausage1") - 0.10, T("sausage1") + 0.25        # he takes it, very politely
        q, r = ease(t, t0, a), ease(t, b + 0.02, b + 0.30)
        nib = 0.10 * abs(S(9.0 * (t - b))) if t > b + 0.1 else 0.0
        dog(0.62, 14.0, False, look=(14 * (1 - 0.4 * r), 2 + 4 * S(9 * (t - b)) * (t > b)), jaw=0.36 * ease(t, a - 0.45, a) * (1 - 0.72 * ease(t, b - 0.12, b)) + nib, tongue=t < a - 0.5, gaze=(0.35, 0.0))
        mouth = dg.at((0.835, 0.0, 0.862))
        side = (dg.root.matrix_world.to_3x3() @ V3((1, 0, 0))).normalized()
        G = mouth + V3((0.22, -0.16, 0.10)) * (1 - q) + side * 0.055 + V3((0.30, -0.26, 0.04)) * r
        Y = V3((-0.95, 0.10, 0.10))
        at = mouth + V3((0.22, -0.16, 0.10)) * (1 - q)
        g["saus"].matrix_world = tr(at) @ side.to_track_quat("Z", "Y").to_matrix().to_4x4()
        h = g["arm"].h
        h.set((0.55, 0.62, 0.70, 0.78), 0.55)
        g["arm"].place(B.grip(G + V3((0.125, -0.055, 0.050)), V3((-0.86, 0.30, -0.42)), V3((-0.35, 0.10, -0.92))), G + V3((0.62, -0.42, 0.42)), V3((0.3, -0.2, -0.9)), 0.30)
        flock(skip=(0, 1)), key(0, (0.5, 0.8, 0.95), 26, 0.6, 0.6, 1.8)
        hero, wide = tuple(mouth), 1.0
    elif w == "flower":
        night(0.66, (-0.20, 1.0, 0.36), 0.07, 0.24)
        a = T("flower1") + 0.05
        q, r = ease(t, t0 + 0.1, a), ease(t, a + 0.10, a + 0.65)
        dog(0.62, 14.0, t >= a, look=(6 * (1 - r), -2), gaze=(0.45 * (1 - r), 0.0))
        P = dg.at((0.612, 0.098, 1.012))
        N_ = (dg.root.matrix_world @ M.CB @ Matrix(dg.M["head"].tolist())).to_3x3() @ V3((0.86, 0.42, 0.40))
        N_.normalize()
        at = P + V3((0.13, -0.10, -0.10)) * (1 - q)
        if t < a:
            g["blm"].matrix_world = tr(at) @ N_.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(1.22 * dg.S_, 4)
        hp = at - N_ * 0.045 + V3((0.16, -0.12, -0.10)) * r
        x, y = 0.80, 0.70
        H_ = B.grip(hp + V3((0.085, -0.050, -0.030)), V3((-0.84, 0.48, 0.25)), V3((-0.25, 0.10, -0.95)))
        wee.stand(x, y, -2.05 + 0.65 * r, M.gz1(x, y) + 0.0, nod=-0.05, head=-0.1 * r, lean=0.10 * (1 - r), hands=(None, H_) if r < 0.98 else (None, None), hint=(0.65, 0.15, -0.7), face=dict(lids=1 - blink(1.0), smile=0.55 + 0.45 * r, jaw=0.15 * r))
        for h in wee.g.hands:
            h.sign("hang")
        flock(skip=(0, 1, 2)), key(0, (0.5, 0.8, 0.95), 28, 0.6, 0.6, 1.8)
        hero, wide = tuple(P), 1.0
    # ================================================================ the third night
    elif w == "third":
        night(0.72, (0.25, 1.0, 0.42), 0.055, 0.22)
        for i, x in enumerate((-3.75, -2.95, -2.15)):
            g["sheep"][(0, 1, 3)[i]].set(x, 4.15 + 0.08 * i, 0.05, M.gz1(x, 4.15), chew=S(6.5 * t + i), ears=(0.2 * S(t + i), 0.2 * S(1.3 * t + i)))
        kevin(-1.34, 4.15, 0.04)
        wolf(-0.62, 4.20, -0.02, True, low=0.18, look=(0, -3), gait="stand", eyes=1.5)
        q = cam.x
        F(0, (q + 0.75, 1.9, 1.75), (q, 4.0, 0.8), 0.6, 40, WARM), rim(1, (q, 4.2, 0.8), 26)
        hero, wide = (q, 3.75, 0.85), 1.0
    elif w in ("yell3a", "yell3b"):
        night(0.66, (-0.35, 1.0, 0.36) if w == "yell3a" else (-0.75, 1.0, 0.40), 0.07, 0.24)
        up_(hands=cup if w == "yell3a" else (lambda X: tuple(hand(X, (s * 0.30, -0.20, 1.02), (s * 0.35, -0.55, 0.75), (-s * 0.75, 0.0, 0.5)) for s in (-1, 1))), signs=("open", "open") if w == "yell3a" else ("fist", "fist"), hint=(0.75, 0.1, -0.6), nod=-0.14, lean=0.05 * lips("y3"),
            **yell("y3", gaze=(0.0, 0.1))), flock(look_at=STAND)
        key(0, (-0.5, 0.6, 1.2), 24, 0.6, 0.4, 1.7)
        hero, wide = (-0.5, 0.52, 1.22), 1.0
    elif w == "yell3c":
        night(0.90, None, 0.0, 0.0, (0.25, 0.70, -0.62), 1.9, 1.5)
        up_(hands=cup, signs=("open", "open"), hint=(0.75, 0.1, -0.6), nod=-0.12), flock(skip=(5, 6))
        rim(1, (-0.5, 0.7, 1.0), 30, (0.6, 2.6, 2.4))
        hero, wide = (-0.4, 0.8, 1.0), 10.0
    elif w == "baker":
        night(0.80, None, 0.0, 0.0, (0.35, 0.55, -0.72), 1.7, 1.5)
        v = 0.98
        s = v * u
        y = -7.6 + s * 0.98
        yawn = ease(t, T("up1") + 0.10, T("up1") + 0.55) * (1 - ease(t, T("up1") + 1.10, T("up1") + 1.6))
        X = baker(wx(y), y, PI - 0.18 * C(0.115 * (y + 2)), walked=s, left="pin", face=dict(lids=(0.80 - blink(1.1)) * (1 - 0.75 * yawn), smile=0.10 - 0.2 * yawn, jaw=0.85 * yawn, nod=0.05 - 0.15 * yawn))
        key(0, X @ V3((0, 0, 1.45)), 40, 0.6, 0.5, 2.0, 0.7, PALE)
        hero, wide = tuple(X @ V3((0, -0.1, 1.5))), 1.3
    # ================================================================ that's just Kevin
    elif w == "think":
        night(0.66, (-0.40, 1.0, 0.36), 0.07, 0.24)
        q = ease(t, T("now1") + 0.10, T("now1") + 0.45)
        up_(hands=lambda X: (None, hand(X, (0.175, -0.335, 1.00 + 0.23 * q), (-0.12, -0.12, 0.97), (-0.25, -0.95, -0.05))), signs=("rest", "point"), hint=(0.60, 0.30, -0.70), nod=0.02, head=0.03, lids=0.92 - blink(1.7), smile=0.10, gaze=(0.12, 0.05))
        baker(0.62, 1.55, 0.35, face=dict(smile=0.05, gaze=(-0.4, 0.0), yaw=0.35), left="pin"), flock(skip=(2, 3))
        key(0, (-0.4, 0.6, 1.15), 28, 0.6, 0.5, 1.9)
        hero, wide = (-0.5, 0.55, 1.18), 1.2
    elif w == "cloth":
        night(0.72, (-0.5, 1.0, 0.42), 0.06, 0.24)
        q = ease(t, T("cloth1") - 0.75, T("cloth1") - 0.20)
        kevin(-1.36, 4.05, 0.05)
        up_(-2.02, 5.00, 0.42, head=0.55 * q - 0.35 * (1 - q), nod=0.24 * q, lids=1.0 - 0.45 * q - blink(0.6), smile=-0.3, gaze=(0.3 * q, -0.45 * q))
        baker(-0.62, 5.15, -0.42, face=dict(yaw=-0.55 * q + 0.35 * (1 - q), nod=0.36 * q, lids=0.98 - 0.40 * q - blink(1.5), smile=-0.2, gaze=(-0.3 * q, -0.35 * q)), left="pin")
        key(0, (-1.35, 4.4, 1.1), 48, 0.55, 0.8, 2.4, 0.8, WARM), rim(1, (-1.3, 4.8, 1.2), 26)
        hero, wide = (-1.36, 3.62, 0.85), 1.6
    elif w == "check":
        night(0.72, (-0.5, 1.0, 0.42), 0.06, 0.24)
        k0 = T("checked1")
        tap = max(0.0, S(2 * PI * 2.6 * (t - k0 + 0.10))) if k0 - 0.10 < t < k0 + 0.65 else 0.0
        kevin(-1.50, 4.10, 0.05, chew=0.0 if t > k0 - 0.35 else 1.0, jaw=0.30 * ease(t, k0 - 0.40, k0 - 0.15), look=(0.0, -0.08), eyes=((0.75, 0.1), (-0.65, 0.2)))
        M.bpy.context.view_layer.update()
        tooth = kev.jaw.matrix_world @ V3((-0.013, -0.170, 0.026))
        a = 1.05
        F_, n_ = V3((0.80, 0.46, -0.38)).normalized(), V3((-0.32, -0.18, -0.93)).normalized()
        W = tooth + V3((-0.004, -0.010, 0.002)) - F_ * 0.030 * (1 - tap)
        Hm = B.grip(W - F_ * 0.150 - F_.cross(n_) * 0.020, F_, n_)
        up_(-2.12, 3.30, a, hands=lambda X: (None, Hm), signs=("rest", "point"), hint=(0.6, 0.3, -0.7), lean=0.16, nod=0.10, lids=0.80 - blink(0.6), smile=-0.05, gaze=(0.1, -0.35))
        baker(-0.72, 3.30, -1.02, lean=0.42, drop=0.06, face=dict(nod=0.12, lids=0.95 - blink(1.5), smile=-0.05, gaze=(0.0, -0.4)))
        F(0, (-0.6, 2.2, 1.7), (-1.45, 3.6, 0.9), 0.7, 42, WARM), rim(1, (-1.45, 3.8, 1.0), 24)
        hero, wide = tuple(tooth), 1.4
    elif w == "just2":
        night(0.72, (-0.5, 1.0, 0.42), 0.06, 0.24)
        kevin(a=0.10, chew=ease(t, T("just2") - 0.3, T("just2")), look=(0.0, -0.04)), flock(skip=(0, 1))
        key(0, (-1.5, 3.7, 0.85), 40, 0.6, 0.7, 1.8, 0.7, WARM), rim(1, (-1.5, 4.0, 0.8), 26)
        hero, wide = (-1.5, 3.55, 0.85), 1.0
    # ================================================================ whose dog
    elif w in ("funny", "good", "yours", "still"):
        night(0.66, (-0.22, 1.0, 0.36), 0.075, 0.24)
        jaw = max(lips("k1"), lips("k2"))
        if w == "funny":
            baker(1.10, 1.32, -0.42, face=dict(jaw=jaw, smile=0.15, yaw=0.10 * S(1.2 * u), nod=0.03 + 0.05 * S(2.3 * u), gaze=(0.1, -0.1)), left="pin")
            dog(0.55, look=(24, 14), gaze=(0.3, 0.3)), sit(head=0.62, nod=-0.18, gaze=(0.4, 0.2), smile=-0.1)
        elif w == "good":
            q = ease(t, T("well1") + 0.35, T("least1") + 0.20)
            dog(0.62, 14.0, look=(10, 8 - 5 * q), gaze=(0.2, 0.3))
            top = dg.at((0.52, 0.0, 1.035)) + V3((0.0, 0.0, 0.030 + 0.015 * S(8.5 * t) * q))
            G = lambda X: B.grip(top + V3((0.125, 0.045, 0.045)) + V3((0.05, -0.05, 0.22)) * (1 - q), V3((-0.90, -0.30, -0.25)), V3((-0.22, 0.05, -0.97)))    # noqa: E731
            baker(1.02, 1.20, -0.75, lean=0.44 * q, drop=0.04 * q, right=G, face=dict(jaw=jaw, smile=0.65, nod=0.15, gaze=(0.0, -0.3)), hint=(0.55, 0.3, -0.7))
            bak.g.hands[0].set((0.12, 0.10, 0.12, 0.16), 0.15)
            sit(head=0.55, nod=-0.02, gaze=(0.3, 0.0), smile=0.0)
        else:
            q = ease(t, T("still") + 0.35, T("still") + 0.95)   # both of them look down
            z = ease(t, T("still") + 0.90, T("still") + 1.25)
            stop = 1 - ease(t, T("still") + 1.35, T("still") + 1.55)
            dog(0.62 * stop, 14.0, look=(-22 * ease(t, t0 + 0.2, t0 + 0.6) * (1 - z) + 22 * ease(t, t0 + 1.0, t0 + 1.4) * (1 - z) if w == "yours" else 20 * (1 - z), 10 - 8 * z), gaze=(0.0, 0.2 - 0.2 * z), tongue=stop > 0.5)
            baker(1.05, 1.28, -0.62, face=dict(smile=0.25 - 0.45 * q, yaw=-0.20 + 0.10 * q, nod=0.10 + 0.40 * q, gaze=(-0.2, -0.2 - 0.3 * q), lids=1.0 + 0.1 * z - blink(1.1)), left="pin")
            sit(head=0.72 - 0.10 * q, nod=-0.18 + 0.42 * q, gaze=(0.35, 0.25 - 0.55 * q), smile=-0.1 - 0.2 * q, lids=1.0 + 0.12 * z - blink())
        flock(look_at=DOG, skip=(1, 2)), key(0, (0.5, 1.0, 1.3), 34, 0.6, 0.6, 2.2)
        hero, wide = ((0.95, 1.2, 1.5) if w == "funny" else (0.45, 0.9, 1.05)), 1.4
    elif w == "single":
        night(0.76, (-0.30, 1.0, 0.36), 0.065, 0.24)
        dog(0.55, look=(8, 0), gaze=(0.1, 0.0))
        for i, (x, y) in enumerate(((-1.35, 5.3), (-0.72, 5.0), (-0.10, 5.25), (0.55, 5.05), (-1.05, 6.1), (-0.40, 5.95), (0.28, 6.1), (0.95, 5.95), (-0.05, 6.8))):
            g["sheep"][i].set(x, y, math.atan2(DOG[0] - x, y - DOG[1]), M.gz1(x, y), ears=(0.6, 0.6), look=(0.0, 0.05 * S(t + i)))
        kevin(-2.0, 5.0, 0.45)
        key(0, (0.5, 0.8, 0.9), 14, 0.7, 0.5, 1.7), F(1, (0.9, 1.9, 2.0), (-0.2, 5.3, 0.7), 0.9, 90, WARM)
        hero, wide = (0.0, 4.6, 0.9), 5.0
    elif w == "mine":
        night(0.66, (-0.30, 1.0, 0.36), 0.075, 0.24)
        q = ease(t, T("not1") - 0.15, T("not1") + 0.05) * (1 - ease(t, T("not1") + 0.8, T("not1") + 1.1))
        dog(0.55), sit(nod=-0.16, head=0.42 + 0.22 * S(9.0 * (t - T("not1") + 0.15)) * q, gaze=(0.35, 0.35), smile=-0.12, lids=1.0 - blink(1.2)), flock(skip=(1, 2))
        key(0, (-0.2, 1.0, 1.1), 24, 0.6, 0.5, 1.9)
        hero, wide = (-0.2, 0.95, 1.08), 1.0
    elif w == "barked":
        night(0.64, (-0.30, 1.0, 0.36), 0.075, 0.24)
        q = ease(t, T("once2") + 0.15, T("once2") + 0.45)
        dog(0.30 * (1 - q), 9.0, tongue=t < T("barked1") - 0.10, jaw=0.0 if t > T("barked1") - 0.10 else 0.20, look=(-14 * ease(t, t0 + 0.5, t0 + 0.9) + 14 * q, 0), gaze=(-0.4 * ease(t, t0 + 0.3, t0 + 0.6) + 0.4 * q, 0.0), ears=(0.35 * q, 0.35 * q))
        sit(head=0.6, nod=0.1), flock(skip=(1, 2, 3))
        key(0, (0.4, 0.8, 0.95), 17, 0.7, 0.6, 1.6)
        hero, wide = tuple(dg.at((0.72, 0.0, 0.94))), 1.0
    elif w == "lure":
        R = M.RIDGE
        night(0.95, None, 0.0, 0.0, (0.15, 0.75, -0.62), 1.8, 1.5)
        wolf(R.x, R.y, 0.02, look=(3 * S(1.2 * u), -6), low=0.05, gait="stand", ears=1.0)
        up_(turn=PI, hands=cup, signs=("open", "open"), hint=(0.75, 0.1, -0.6), nod=-0.2, **{k: v for k, v in dict(jaw=0.7 * abs(S(4.0 * u)), lids=1.1).items()})
        flock()
        F(1, (R.x + 1.4, R.y + 1.8, R.z + 2.6), (R.x, R.y, R.z + 0.8), 0.7, 42, COLD), F(0, (0.6, 2.3, 1.5), (-0.5, 0.7, 1.1), 0.5, 30, WARM)
        hero, wide = (0.4, 6.0, 1.2), 14.0
    # ================================================================ don't say the word
    elif w == "others":
        night(0.66, (-0.40, 1.0, 0.36), 0.075, 0.24)
        a = ease(t, t0, t0 + 0.5)
        dog(0.45, look=(-16, 4), gaze=(-0.4, 0.1))
        baker(-0.96, 1.42, 0.92, lean=0.46 * a + 0.06, drop=0.04, right=None, left=None, face=dict(jaw=0.75 * lips("k3"), smile=-0.1, nod=0.02, yaw=0.10, gaze=(0.25, -0.1), lids=1.06 - blink(1.1)))
        sit(head=-0.10, nod=0.02, gaze=(-0.45 + 0.9 * ease(t, T("others1") + 0.2, T("others1") + 0.5), 0.0), lids=1.10 - blink(), smile=-0.25), flock(look_at=DOG, skip=(0, 1, 2))
        lamp(V3((-1.35, 1.05, 0.255 + M.gz1(-1.35, 1.05))), 5.0)
        key(0, (-0.4, 1.0, 1.25), 30, 0.6, 0.5, 2.0)
        hero, wide = (-0.40, 1.02, 1.15), 1.2
    elif w == "word":
        night(0.70, (-0.45, 1.0, 0.36), 0.075, 0.24)
        q = ease(t, T("dont1") - 0.05, T("dont1") + 0.30)
        s = 0.9 * max(0.0, t - T("word1") - 0.15)
        y = 1.62 + 0.55 * s
        x = -0.90 - 0.10 * s
        fin = lambda X: hand(X, (0.024 + 0.14 * (1 - q), -0.200 - 0.09 * (1 - q), 1.300 - 0.22 * (1 - q)), (-0.10, 0.03, 0.99), (-0.98, -0.18, -0.09))    # noqa: E731
        baker(x, y, 0.12, walked=-s if s > 0 else None, left=fin, hint=(0.60, 0.20, -0.78), face=dict(jaw=0.6 * lips("k3"), smile=-0.15, nod=0.06, gaze=(0.15, -0.05), lids=1.10 - blink(1.1)))
        bak.g.hands[1].set((0.03, 1.15, 1.25, 1.30), 0.75)
        flock(skip=(0, 1, 8)), key(0, (x, y, 1.45), 26, 0.6, 0.4, 1.9)
        hero, wide = (x, y - 0.1, 1.5), 1.1
    elif w == "sit":
        night(0.90, None, 0.0, 0.0, (0.25, 0.70, -0.62), 1.8, 1.45)
        dog(0.35), sit()
        y = -3.4 - 1.1 * u
        baker(wx(y), y, 0.35, walked=1.1 * u, left="pin")
        F(2, (wx(y) + 1.0, y + 2.2, 1.9), (wx(y), y, 1.0), 0.6, 45, WARM)
        rim(1, (0.1, 1.1, 1.0), 26, (0.5, 2.4, 2.2))
        hero, wide = (0.1, 1.0, 0.9), 5.0
    elif w in ("pat", "isdog"):
        night(0.66, (-0.18, 1.0, 0.350), 0.085, 0.24)
        say = T("good3") if w == "pat" else T("long1") + 0.55
        q = ease(t, say - 0.15, say + 0.20)                     # what the word does
        ea = 0.0 if w == "pat" else 1 - q
        dog(0.62 * (q if w == "pat" else 0.25 + 0.75 * q), 14.0, look=(3 * S(1.4 * t), 2), ears=(0.95 * ea, 0.55 * ea), tongue=q > 0.5, jaw=0.20 * q, gaze=(0.0, 0.0), eyes=0.35 * ea)
        r = 0.018 * S(8.0 * t) * q
        sit(hands=lambda X: (None, petting(X, r)), hint=(0.60, 0.35, -0.60), head=0.50, nod=0.02, gaze=(0.45, -0.05), smile=0.45 if w == "pat" else 0.30, lids=1.02 - blink())
        me.g.hands[1].sign("open")
        flock(skip=(1, 2)), key(0, (0.1, 1.0, 1.1), 26, 0.6, 0.6, 2.0)
        hero, wide = ((0.1, 0.85, 1.05) if w == "pat" else tuple(dg.at((0.72, 0.0, 0.94)))), 1.2
    elif w == "wags":
        night(0.72, (0.5, -1.0, 0.36), 0.0, 0.0, (0.25, -0.70, -0.62))
        dog(0.80, 14.5), sit()
        F(0, (1.2, 2.9, 1.3), (0.4, 1.4, 0.2), 0.6, 30, PALE)
        hero, wide = (0.40, 1.42, 0.20), 1.2
    elif w == "down":
        night(0.92, None, 0.0, 0.0, (0.25, 0.70, -0.62), 1.8, 1.45)
        dog(0.30, look=(0, -4)), sit(nod=0.10, head=0.05)
        q = ease(t, t0 + 0.6, t0 + 2.6)
        x, y = TX + 1.0 * S(2.2 * u), TY + 20 - 7 * q
        g["glint"].set(V3((x, y, TZ + 1.4)), cam, 0.42, 0.3 * u)
        rim(1, (0.1, 1.1, 1.0), 24, (0.5, 2.4, 2.2))
        hero, wide = (0.1, 1.0, 0.9), 12.0
    elif down:
        night(0.95, None, 0.0, 0.0, (0.55, 0.30, -0.78), 2.0, 1.6)
        hill.lamp.data.energy = 0.0
        if w == "street":                                       # from door to door
            q = ease(t, T("k4") + 0.75, T("k4") + 1.30)
            x = TX - 1.75 + 1.9 * q
            y = TY + 10.6 - 1.6 * q
            j = lips("k4")
            baker(x, y, 0.55 + PI * 0.86 * (1 - q) * 0.55, walked=1.6 * q if 0 < q < 1 else None, face=dict(jaw=min(1.0, 1.2 * j), lids=1.1, smile=-0.35, nod=-0.10), pin=False,
                  left=lambda X: hand(X, (0.120, -0.300, 1.36), (-0.55, -0.30, 0.78), (-0.60, 0.60, -0.35)), hint=(0.75, 0.15, -0.6))
            bak.g.hands[1].set((0.15, 0.15, 0.18, 0.22), 0.2)
            key(0, (x, y, 1.4 + TZ), 60, 0.6, 0.6, 2.4, 0.8, PALE)
            hero, wide = (x, y, TZ + 1.5), 2.0
        else:
            a = 0.9 * u
            x, y = TX + 0.35 * S(a), TY + 6.0
            baker(x, y, PI + 1.5 * S(0.9 * u + 0.3), face=dict(lids=1.1, smile=-0.4, nod=-0.05))
            st.pt.data.energy = 26.0
            hero, wide = (x, y, TZ + 1.2), 8.0

    d = sc.camera.data.dof
    st.hero = V3(hero)
    d.focus_distance = focus(st, f)
    d.aperture_fstop = 2.2 * wide


def movers(st):
    import bpy
    import fold as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    ok = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    fam = lambda q: ok(M.fam(q))    # noqa: E731
    out = dict(me=ok(g["me"].objs()), wee=ok(g["wee"].objs()), bak=ok(g["bak"].objs()), dog=[o for o in ok(g["dog"].objs()) if "spk" not in o.name], kev=ok(g["kev"].objs()), lan=fam(g["lan"]), pin=fam(g["pin"]), saus=fam(g["saus"]), blm=fam(g["blm"]),
               arm=fam(g["arm"].h.root) + [g["arm"].o])
    for i, q in enumerate(g["sheep"]):
        out[f"s{i}"] = ok(q.objs())
    return out, ("fill", "lant", "sa_glint", "c_star", "c_moon", "f_halo", "f_fire", "fo_wn", "fo_gr", "fo_flat", "fo_lag")

CAPS, RIDE = [], []
BLACK = []
PAIRS = [("me", "dog"), ("bak", "dog"), ("wee", "dog"), ("bak", "me"), ("bak", "kev"), ("me", "kev"), ("arm", "dog")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.4, fadein=0.01, **k):
    """A clarinet and a tail, bars 0..7 of 1.933 s."""
    return ("tune106", at, to, vol, dict(loop=False, start=0.02 + 4 * 0.4833 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.6, fadein=0.05, **k):
    """Nobody keeps time, bars 0..3 of 3.6 s."""
    return ("low106", at, to, vol, dict(loop=False, start=0.02 + 3.6 * bar, fade=fade, fadein=fadein, **k))


HILL = lambda a, b, v=0.22, start=0.0, **k: ("night106", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
FIRE = lambda a, b, v=0.16, start=0.0, **k: ("hearth", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
TAIL = lambda a, b, v=0.22, start=0.0, **k: ("tail106", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
FEET = lambda n, a, b, v, start=0.0, **k: (n, a, b, v, dict(LOOP, start=start, **k))    # noqa: E731

_ALL = [
    # three times
    HILL("0", "b1-0.25", 0.22), FIRE("0", "b1-0.25", 0.20), one("ear106", "0.06", 0.6, 0.40, 0.0), TAIL("0+0.45", "b1-0.25", 0.22), tune("0+0.50", "b1-0.35", 0.20, 0),
    # the sheep of the whole town
    HILL("b1-0.25", "good1-0.45", 0.26, 3.0), FIRE("b1-0.25", "good1-0.45", 0.10, 4.0), tune("b1-0.20", "kevin1-1.40", 0.18, 2), HILL("good1-0.45", "b2-0.25", 0.18, 9.0), FEET("goat_chew", "good1-0.45", "b2-0.25", 0.30, 0.1), one("goat_bleat", "kevin1+0.55", 1.5, 0.22, 0.0, rate=0.82),
    # the first night
    HILL("b2-0.25", "y1-0.15", 0.24, 1.0), FIRE("b2-0.25", "big1-0.15", 0.10, 2.0), low("ridge1-0.45", "y1-0.20", 0.24, 0, 0.3), one("wolf106", "big1-0.05", 2.7, 0.34, 0.0), one("wolf106", "me1-0.35", 1.75, 0.48, 0.0, fade=0.15),
    # Wolf!
    HILL("y1-0.15", "b3-0.10", 0.14, 5.0), one("light106", "y1+0.90", 1.05, 0.54, 0.0), FEET("crowd106", "b3-0.35", "b4-0.55", 0.44, 0.3, fade=0.5, fadein=0.3), tune("b3-0.10", "b4-0.45", 0.24, 0, 0.35),
    one("broom106", "brooms1-0.12", 0.85, 0.42, 0.0), one("pan106", "pans1-0.05", 1.3, 0.46, 0.0), one("pan106", "pans1+0.70", 1.2, 0.36, 0.0, rate=1.16), one("racket106", "tennis1+0.72", 1.0, 0.54, 0.0),
    # but there was no wolf
    HILL("b4-0.20", "dog1-0.20", 0.26, 0.5), FEET("goat_chew", "sheep1-0.30", "dog1-0.20", 0.0, 0.1), one("goat_bleat", "sheep1+0.10", 0.42, 0.0, 0.0), HILL("dog1-0.20", "c1-0.25", 0.16, 6.0), TAIL("dog1-0.18", "c1-0.25", 0.40), FEET("pant106", "dog1-0.10", "c1-0.30", 0.22), tune("dog1-0.05", "c1-0.35", 0.18, 4, 0.3),
    # closer
    HILL("c1-0.25", "y2-0.12", 0.22, 4.0), FIRE("c1-0.25", "y2-0.12", 0.18, 5.0), low("c1-0.15", "y2-0.12", 0.24, 1, 0.2), one("wolf106", "closer1-0.30", 1.35, 0.40, 0.0, fade=0.1), HILL("y2-0.12", "c2-0.10", 0.12, 8.0),
    FEET("crowd106", "c2-0.20", "nowolf2-0.55", 0.24, 2.0, fade=0.3), tune("c2-0.10", "nowolf2-0.60", 0.20, 4, 0.3, rate=0.86), HILL("c2-0.10", "gave1-0.45", 0.18, 9.0), one("yawn102", "nowolf2+0.62", 0.9, 0.0, 0.0),
    # a sausage, and a flower
    HILL("gave1-0.45", "d1-0.25", 0.14, 1.0), TAIL("gave1-0.45", "d1-0.25", 0.32), FEET("pant106", "gave1-0.45", "sausage1-0.15", 0.20), one("bite106", "sausage1+0.10", 0.88, 0.62, 0.0), tune("gave1-0.40", "d1-0.35", 0.19, 0, 0.4), one("flower106", "flower1+0.05", 1.8, 0.44, 0.0),
    # the third night
    HILL("d1-0.25", "y3-0.12", 0.22, 6.0), FEET("goat_chew", "d1-0.25", "next1-0.10", 0.24, 0.1), low("d1-0.10", "y3-0.12", 0.26, 0, 0.15), one("wolf106", "next1+0.15", 1.35, 0.44, 0.0, fade=0.1), HILL("y3-0.12", "d2-0.12", 0.12, 2.0),
    # nobody came
    HILL("d2-0.12", "baker1-0.55", 0.34, 0.8), HILL("baker1-0.55", "e1-0.20", 0.20, 7.0), FEET("baker106", "baker1-0.60", "e1-0.20", 0.50, 0.0, fadein=0.3), tune("baker1-0.30", "e1-0.30", 0.13, 5, 0.4, rate=0.80),
    # a wolf, in sheep's clothing
    HILL("e1-0.20", "k1-0.25", 0.18, 3.0), FIRE("e1-0.20", "cloth1-1.45", 0.14, 1.0), low("cloth1-0.70", "thought1-0.30", 0.26, 3, 0.2), tune("thought1-0.25", "checked1-0.20", 0.16, 6, 0.1), one("tap106", "checked1-0.004", 0.7, 0.62, 0.02),
    FEET("goat_chew", "just2-0.20", "k1-0.25", 0.34, 0.1), one("goat_bleat", "just2+0.62", 1.0, 0.20, 0.0, rate=0.82),
    # a good dog
    HILL("k1-0.25", "e3-0.20", 0.18, 5.0), FIRE("k1-0.25", "still-0.05", 0.13, 3.0), TAIL("k1-0.25", "never1-0.75", 0.16), one("sheep106", "never1-0.55", 2.6, 0.34, 0.0), low("never1-0.60", "k2-0.20", 0.18, 2, 0.3),
    TAIL("k2-0.15", "e3-0.20", 0.34), FEET("pat106", "least1+0.10", "e3-0.20", 0.28), FEET("pant106", "k2-0.10", "e3-0.20", 0.18), tune("k2-0.10", "said1+0.10", 0.20, 0, 0.3),
    HILL("e3-0.20", "f1-0.15", 0.18, 8.0), TAIL("e3-0.20", "still+1.42", 0.30, fade=0.02), tune("yours1-0.70", "still-0.05", 0.14, 3, 0.25), one("stop106", "still+1.45", 2.3, 0.62, 0.0), low("still+1.50", "f1-0.10", 0.10, 0, 0.2, fadein=0.5),
    # not once
    HILL("f1-0.15", "f2-0.20", 0.10, 1.0), low("f1-0.10", "f2-0.25", 0.22, 1, 0.3), TAIL("f1-0.10", "once2+0.20", 0.12, fade=0.15), one("ear106", "once2+0.24", 0.6, 0.42, 0.0),
    # it just wanted me to yell
    HILL("f2-0.20", "again1-0.12", 0.24, 4.0), low("f2-0.10", "again1-0.12", 0.26, 3, 0.2), one("wolf106", "yell4-0.95", 2.0, 0.40, 0.0),
    FEET("crowd106", "again1-0.12", "again1+0.62", 0.62, 0.4, fade=0.03), tune("again1-0.12", "again1+0.62", 0.26, 0, 0.03), FEET("crowd106", "again1+0.62", "again1+1.32", 0.36, 3.0, fade=0.03), tune("again1+0.62", "again1+1.32", 0.20, 4, 0.03, rate=0.86),
    FEET("baker106", "again1+1.32", "until1-0.12", 0.56, 0.4, fade=0.03), HILL("until1-0.12", "k3-0.25", 0.34, 0.8), low("until1+0.15", "k3-0.30", 0.14, 0, 0.4, fadein=0.4),
    # don't say the word
    HILL("k3-0.25", "g1-0.25", 0.14, 3.0), FIRE("k3-0.25", "g1-0.25", 0.12, 6.0), TAIL("k3-0.25", "dont1-0.30", 0.16), low("k3-0.10", "g1-0.30", 0.18, 2, 0.3), FEET("baker106", "word1+0.15", "g1-0.25", 0.30, 0.0),
    # and I say, good dog
    HILL("g1-0.25", "h1-0.25", 0.20, 6.0), FIRE("g1-0.25", "h1-0.25", 0.16, 2.0), one("ear106", "good3-1.05", 0.6, 0.26, 0.0), TAIL("good3+0.05", "g2-0.10", 0.40, fade=0.12), FEET("pat106", "good3+0.10", "wags1-0.60", 0.34), tune("good3+0.05", "g2-0.10", 0.17, 0, 0.12),
    one("ear106", "g2-0.12", 0.6, 0.46, 0.0), low("g2-0.05", "long1+0.45", 0.24, 3, 0.1), TAIL("long1+0.50", "h1-0.25", 0.34, fade=0.1), tune("long1+0.50", "h1-0.30", 0.17, 3, 0.2),
    # nobody opens a door
    HILL("h1-0.25", "k4-0.15", 0.28, 2.0), FIRE("h1-0.25", "k4-0.15", 0.10, 0.5), TAIL("h1-0.25", "k4-0.15", 0.10), low("h1-0.15", "h2-0.20", 0.20, 0, 0.4), one("door_three", "hear1-0.20", 1.8, 0.16, 0.0, lp=700), one("door_three", "k4+0.80", 1.9, 0.0, 0.0),
    HILL("k4-0.15", "h2_e+0.10", 0.16, 7.0, lp=2600), one("latch_shut", "nobody2+0.10", 0.9, 0.34, 0.0, lp=2400), low("h2-0.15", "end-0.30", 0.22, 3, 0.4),
    # the first picture again
    HILL("h2_e+0.10", "end", 0.22, 11.0), FIRE("h2_e+0.10", "end", 0.20, 8.0), TAIL("h2_e+0.10", "end-0.72", 0.24, fade=0.04), one("ear106", "end-0.66", 0.55, 0.46, 0.0),
]
MIX = [q for q in _ALL if q[3] > 0]
SOUND = dict(drone=[("0", 0.04), ("b1", 0.0), ("ridge1", 0.08), ("me1", 0.11), ("y1", 0.05), ("b3", 0.0), ("c1", 0.09), ("y2", 0.05), ("c2", 0.0), ("d1", 0.08), ("next1", 0.12), ("d2", 0.06), ("baker1", 0.0), ("cloth1-0.6", 0.08), ("thought1", 0.0), ("never1", 0.05), ("k2", 0.0), ("still+1.4", 0.12), ("f2", 0.09), ("again1", 0.0), ("until1", 0.10), ("g1", 0.05), ("good3", 0.0),
                    ("g2", 0.07), ("isdog1", 0.0), ("h1", 0.07), ("nobody2", 0.11)],
             booms=[("big1", 0.16), ("me1", 0.24), ("closer1", 0.22), ("next1+0.05", 0.28), ("nobody1", 0.18), ("still+1.45", 0.26), ("yell4", 0.20), ("until1", 0.20), ("door1", 0.20)], heart=[], sting=[])
EP = dict(
    slug="gooddog", look="merino", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[],
    gap=0.50,
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="I've cried wolf three times. ... And I wasn't lying once.", pre=0.40, post=0.48, marks={"cried1": "cried", "three1": "three", "lying1": "lying", "once1": "once"}),
        dict(id="b1", text="I watch the sheep for our whole town. All night long, up on the hill. ... They're good sheep. And then there's Kevin.", post=0.48, marks={"watch1": "watch", "town1": "town", "hill1": "hill", "good1": "good", "kevin1": "Kevin"}),
        dict(id="b2", text="The first night, it was standing up on the ridge. Big. And grey. ... And it wasn't looking at the sheep. It was looking at me.", post=0.28, marks={"first1": "first", "ridge1": "ridge", "big1": "Big", "wasnt1": "wasn't", "me1": "me"}),
        dict(id="y1", voice="yel106", text="Wolf! ... Wolf!", post=0.25, marks={"yell1": "Wolf"}),
        dict(id="b3", text="And the whole town came running! With brooms, and frying pans. Somebody brought a tennis racket.", post=0.33, marks={"whole1": "whole", "brooms1": "brooms", "pans1": "pans", "tennis1": "tennis"}),
        dict(id="b4", text="But there was no wolf. ... There was just me, and the sheep, and the dog, wagging his tail.", post=0.48, marks={"nowolf1": "no", "just1": "just", "sheep1": "sheep", "dog1": "dog", "wag1": "wagging"}),
        dict(id="c1", text="The second night, it came closer.", post=0.25, marks={"second1": "second", "closer1": "closer"}),
        dict(id="y2", voice="yel106", text="Wolf!", post=0.25, marks={"yell2": "Wolf"}),
        dict(id="c2", text="And half the town came. And there was no wolf. ... So they gave the dog a sausage. And a little girl put a flower behind his ear.", post=0.48, marks={"half1": "half", "nowolf2": "no", "gave1": "gave", "sausage1": "sausage", "little1": "little", "flower1": "flower"}),
        dict(id="d1", text="The third night, it was standing right next to Kevin.", post=0.25, marks={"third1": "third", "next1": "next", "kevin2": "Kevin"}),
        dict(id="y3", voice="yel106", text="Wolf! Wolf! ... Wolf!", post=0.33, marks={"yell3": "Wolf"}),
        dict(id="d2", text="And nobody came. ... Only the baker. He's up all night anyway.", post=0.43, marks={"nobody1": "nobody", "baker1": "baker", "up1": "up"}),
        dict(id="e1", gain=1.2, text="Now, I know what you're thinking. A wolf, in sheep's clothing. ... I thought so too. So we checked.", post=0.63, marks={"now1": "Now", "cloth1": "clothing", "thought1": "thought", "checked1": "checked"}),
        dict(id="e2", text="No. ... That's just Kevin.", post=0.48, marks={"no3": "No", "just2": "just"}),
        dict(id="k1", voice="bak106", text="Funny kind of wolf. Comes three nights in a row. And never takes a single sheep.", post=0.33, marks={"funny1": "Funny", "never1": "never"}),
        dict(id="k2", voice="bak106", text="Well. At least you've got a good dog.", post=0.38, marks={"well1": "Well", "least1": "least", "good2": "good"}),
        dict(id="e3", gain=1.2, text="And I said, he's not mine. ... I thought he was yours.", post=0.25, marks={"said1": "said", "not1": "not", "yours1": "yours"}),
        dict(id="still", hold=2.2),
        dict(id="f1", text="He had never barked. Not once.", post=0.38, marks={"barked1": "barked", "once2": "once"}),
        dict(id="f2", text="And the wolf never wanted the sheep. It just wanted me to yell. Again, and again. ... Until nobody comes.", post=0.43, marks={"wanted1": "wanted", "yell4": "yell", "again1": "Again", "until1": "Until"}),
        dict(id="k3", voice="bak106w", text="I'll get the others. ... Just don't say the word.", post=0.43, marks={"others1": "others", "dont1": "don't", "word1": "word"}),
        dict(id="g1", gain=1.5, text="So now I'm sitting here. And I say, good dog. ... And he wags his tail.", post=0.33, marks={"sit1": "sitting", "good3": "good", "wags1": "wags"}),
        dict(id="g2", text="As long as I say it, he's a dog.", post=0.53, marks={"long1": "long", "isdog1": "dog"}),
        dict(id="h1", text="And down in the town, I can hear the baker.", post=0.25, marks={"down1": "down", "hear1": "hear"}),
        dict(id="k4", voice="bak106f", text="Wolf! ... Wolf!", post=0.25, marks={"yell5": "Wolf"}),
        dict(id="h2", text="And nobody's opening a door.", post=1.30, marks={"nobody2": "nobody's", "door1": "door"}),
        dict(id="tip", hold=0.08),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
