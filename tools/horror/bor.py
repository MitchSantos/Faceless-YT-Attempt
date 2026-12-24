"""An old pine wood in Slavic country, late in the day (Nightmare Minutes EP35): moss, red trunks, shafts of low sun, one crooked tree with a red scarf on
it, a fire with two men who look the same, the edge of the wood above a village, and somebody who is as tall as the pines when he wants to be.
The trail runs along Y. The crooked tree stands at TREE, the fire at (FX, 0), the edge of the wood at (VX, 0)."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import birch as BI  # noqa: E402
import detail as D  # noqa: E402
import eire as E  # noqa: E402
import hag as H  # noqa: E402
import hunan as HU  # noqa: E402
import machi as MA  # noqa: E402
import timber as TI  # noqa: E402
import umi as U  # noqa: E402
import village as V  # noqa: E402

C, S, PI = math.cos, math.sin, math.pi
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, 0, -400))
AIR = 0.034
TREE = Vector((0.62, 3.0, 0))
RING, RR = Vector((-3.05, 3.0, 0)), 3.0                          # where you walked: round and round
LANE = 15.0                                                      # the giant steps across the trail here
FX, VX = 120.0, 240.0
STUB = Vector((-0.93, -0.36, 0.10)).normalized()                 # the way the broken branch points
STUBZ = 1.60


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def trail(y):
    return 0.42 * S((y - 3.0) * 0.16) - 0.18


def height(x, y):
    q = 0.42 * noise.noise((x * 0.12, y * 0.12, 5.3)) + 0.15 * noise.noise((x * 0.50, y * 0.50, 2.1)) + 0.05 * noise.noise((x * 1.5, y * 1.5, 7.7))
    k = ease((abs(x - trail(y)) - 0.45) / 2.6)
    k = min(k, ease((math.hypot(x - TREE.x, y - TREE.y) - 0.8) / 3.0))
    k = min(k, max(0.12, ease((abs(math.hypot(x - RING.x, y - RING.y) - RR) - 0.4) / 1.6)))
    if abs(y - LANE) < 4:
        k = min(k, ease((abs(y - LANE) - 1.6) / 2.2))
    if y > 19:
        k = min(k, ease((abs(x - trail(y)) - 1.6) / 2.6))
    return q * k


def fireground(x, y):
    q = 0.40 * noise.noise((x * 0.13, y * 0.13, 1.3)) + 0.14 * noise.noise((x * 0.5, y * 0.5, 4.1))
    return q * ease((math.hypot(x, (y - 4.0) * 0.8) - 2.6) / 3.0)


def edge(x, y):
    """The wood ends, the land falls away to the village."""
    d = 0.16 * noise.noise((x * 0.3, y * 0.3, 1.0)) * ease((abs(x) - 0.4) / 1.5)
    return d - 7.5 * ease((y - 9.0) / 44.0) + 0.9 * noise.noise((x * 0.03, y * 0.03, 3.0)) * ease((y - 14) / 20)


# ---------------------------------------------------------------- materials
def mats():
    m = TI.mats()
    a = lambda q, k=AIR: BI.air(q, k)    # noqa: E731
    N = TI._needles
    m.update(
        bark=a(TI._bark("b_pine", (0.250, 0.128, 0.078), (0.092, 0.058, 0.046), 15, 1.0, 0.03)), pine=a(TI._bark("b_old", (0.190, 0.118, 0.084), (0.074, 0.054, 0.046), 12, 1.0, 0.04)),
        twig=a(D.mat("b_twig", (0.066, 0.050, 0.042), 0.95, (0.036, 0.030, 0.026), 20)), gold=a(N(D.mat("b_need", (0.070, 0.120, 0.036), 0.6, (0.036, 0.072, 0.026), 2.2), 0.05), 0.026),
        gold2=a(N(D.mat("b_need2", (0.110, 0.150, 0.040), 0.6, (0.055, 0.092, 0.030), 2.2), 0.05), 0.026),
        ground=a(D.mat("b_ground", (0.110, 0.135, 0.030), 1.0, (0.040, 0.058, 0.018), 2.4, 1.0)), path=a(D.mat("b_path", (0.170, 0.104, 0.058), 1.0, (0.082, 0.054, 0.034), 7, 0.9)),
        printm=a(D.mat("b_printm", (0.045, 0.030, 0.020), 1.0, (0.030, 0.020, 0.014), 9, 0.3)), moss=a(D.mat("b_moss", (0.150, 0.190, 0.036), 1.0, (0.070, 0.100, 0.022), 5, 0.8)), mossb=a(N(D.mat("b_mossb", (0.190, 0.235, 0.044), 0.9, (0.090, 0.130, 0.028), 3.0))),
        leaf=a(N(D.mat("b_leaf", (0.085, 0.130, 0.042), 0.5, (0.110, 0.060, 0.030), 2.0))), fern=a(N(D.mat("b_fern", (0.150, 0.190, 0.044), 0.8, (0.200, 0.120, 0.034), 1.6))),
        litter=a(D.mat("b_litter", (0.300, 0.160, 0.070), 0.85, (0.170, 0.086, 0.042), 2.0)), rock=a(D.mat("b_rock", (0.165, 0.170, 0.160), 0.95, (0.066, 0.086, 0.030), 2.3, 1.0)),
        scarf=D.mat("b_scarf", (0.640, 0.018, 0.020), 0.95, (0.430, 0.010, 0.014), 240, 0.8), cream=D.mat("b_cream", (0.70, 0.62, 0.48), 0.95, (0.56, 0.49, 0.37), 240, 0.8),
        coat=D.mat("b_coat", (0.052, 0.078, 0.110), 0.62, (0.036, 0.056, 0.082), 60, 0.10), lining=a(TI.plaid("b_lining", (0.660, 0.570, 0.420), (0.330, 0.105, 0.040), 0.026), 0.026), lin2=D.mat("b_lin2", (0.360, 0.130, 0.050), 0.82, (0.300, 0.105, 0.042), 90, 0.15),
        myskin=D.mat("b_skin", (0.56, 0.385, 0.300), 0.48, (0.480, 0.310, 0.232), 34, 0.08), mynail=D.mat("b_nail", (0.66, 0.48, 0.40), 0.32),
        cloth=a(D.mat("b_cloth", (0.235, 0.170, 0.108), 1.0, (0.160, 0.112, 0.070), 150, 0.6), 0.026), clothp=a(D.mat("b_clothp", (0.105, 0.088, 0.070), 0.95, (0.070, 0.058, 0.046), 130, 0.4), 0.026),
        legbark=a(TI._bark("b_legs", (0.200, 0.108, 0.068), (0.078, 0.050, 0.040), 15, 1.0, 0.03), 0.026), hatb=a(D.mat("b_hat", (0.078, 0.060, 0.044), 1.0, (0.048, 0.037, 0.028), 60, 0.5), 0.026),
        leather=a(D.mat("b_leather", (0.165, 0.092, 0.050), 0.42, (0.100, 0.056, 0.032), 26, 0.35), 0.026), strap=a(D.mat("b_strap", (0.050, 0.030, 0.022), 0.4), 0.026), welt=a(D.mat("b_welt", (0.360, 0.235, 0.125), 0.8, (0.270, 0.170, 0.088), 40), 0.026), buckle=BI._metal(D.mat("b_buckle", (0.66, 0.58, 0.40), 0.3), 0.9),
        horn=a(D.mat("b_horn", (0.62, 0.53, 0.38), 0.4), 0.026), bearded=a(D.mat("b_beardmoss", (0.105, 0.115, 0.058), 0.9, (0.058, 0.068, 0.036), 40), 0.026), greyb=a(D.mat("b_greyb", (0.260, 0.215, 0.165), 0.6, (0.170, 0.135, 0.100), 60), 0.026),
        old_=a(TI._bark("b_oldskin", (0.330, 0.255, 0.185), (0.150, 0.110, 0.078), 44, 0.5, 0.02), 0.026),
        jacket=a(D.mat("b_jacket", (0.72, 0.330, 0.040), 0.7, (0.60, 0.260, 0.030), 60, 0.1), 0.026),
        logd=a(D.mat("b_logd", (0.105, 0.070, 0.048), 0.95, (0.060, 0.042, 0.032), 6, 0.4), 0.016), roofd=a(D.mat("b_roofd", (0.070, 0.066, 0.064), 0.95, (0.045, 0.043, 0.043), 4, 0.3), 0.016),
        field=a(D.mat("b_field", (0.120, 0.120, 0.050), 1.0, (0.070, 0.076, 0.034), 0.6, 0.4), 0.016), hillf=a(D.mat("b_hillf", (0.040, 0.052, 0.034), 1.0, (0.026, 0.036, 0.026), 0.5), 0.016))
    m["win"], m["wink"] = V.emit("b_win", (1.0, 0.58, 0.20), 3.0)
    m["coal"], m["coalk"] = V.emit("b_coal", (1.0, 0.22, 0.03), 6.0)
    m["pip"], m["pipk"] = V.emit("b_pip", (0.62, 1.0, 0.36), 1.4)
    for k, c in (("old1", (0.42, 0.40, 0.37)), ("old2", (0.33, 0.36, 0.25)), ("old3", (0.24, 0.30, 0.37)), ("old4", (0.46, 0.36, 0.22)), ("old5", (0.30, 0.22, 0.30)), ("old6", (0.52, 0.49, 0.43)), ("old7", (0.20, 0.19, 0.18))):
        m[k] = D.mat("b_" + k, c, 1.0, tuple(q * 0.62 for q in c), 14, 0.7)
    f = m["fire"] = U._fire()
    f.name = "b_fire"
    rp = next(n for n in f.node_tree.nodes if n.type == "VALTORGB")
    for e, c in zip(rp.color_ramp.elements, ((1.0, 0.30, 0.04, 1), (1.0, 0.72, 0.26, 1), (1.0, 0.42, 0.06, 1), (0.9, 0.16, 0.01, 1))):
        e.color = c
    next(n for n in f.node_tree.nodes if n.type == "EMISSION").inputs["Strength"].default_value = 3.2
    return m


# ---------------------------------------------------------------- trees
def pines(rng, m, n=7, k=1.0):
    """Tall pines: a long bare trunk, the crown high above."""
    return [TI.larch_mesh(rng, m, rng.uniform(20, 27), rng.uniform(0.17, 0.33), rng.uniform(10.0, 13.0), 0.05, 0, int(2300 * k), 0.34, 2.5, 0.40) for _ in range(n)]


def spruces(rng, m, n=5):
    return [TI.larch_mesh(rng, m, rng.uniform(2.2, 5.5), rng.uniform(0.020, 0.045), 0.18, 0.02, 0, 3000, 0.08, rng.uniform(0.8, 1.2), 0.2) for _ in range(n)]


def crooked(m):
    """The tree you know: it grew, lay down, changed its mind and grew again. Its trunk swings to the left and back."""
    me = TI.larch_mesh(random.Random(4), m, 19, 0.235, 10.0, 0.09, 1, 2600, 0.0, 2.6, 0.55)
    n = len(me.vertices)
    v = np.empty(n * 3)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    z = v[:, 2]
    v[:, 0] += bendx(z)
    v[:, 1] += bendy(z)
    me.vertices.foreach_set("co", v.ravel())
    me.update()
    o = D.put(me, TREE.x, TREE.y, -0.03, 1, 0)
    o.name = "b_key_tree"
    HO_log("b_stub", stub(0.0) - STUB * 0.10, stub(0.62), 0.043, m["pine"], 3, m["cutw"], 0.030)
    for k, (z, a, L, r) in enumerate(((2.02, 0.4, 0.72, 0.026), (2.62, 3.3, 0.95, 0.032), (2.95, 5.2, 0.60, 0.022), (3.5, 1.9, 1.1, 0.030), (4.1, 4.0, 1.2, 0.034), (1.15, 2.6, 0.30, 0.020), (4.7, 0.2, 0.9, 0.028))):
        p, d = axis(z), Vector((C(a), S(a), 0.22 + 0.1 * (k % 3))).normalized()
        HO_log("b_limb", p, p + d * (L + 0.2), r, m["pine"], 11 + k, m["cutw"], r * 0.55)
    return o


def bendx(z):
    z = np.asarray(z, float)
    return -0.46 * np.exp(-((z - 2.25) / 0.80) ** 2) + 0.16 * np.exp(-((z - 0.75) / 0.55) ** 2) + 0.10 * np.sin(np.clip(z - 3.5, 0, 20) * 0.35)


def bendy(z):
    z = np.asarray(z, float)
    return 0.10 * np.exp(-((z - 1.7) / 0.7) ** 2)


def axis(z):
    """The middle of the crooked trunk at this height."""
    return TREE + Vector((float(bendx(z)), float(bendy(z)), z - 0.03))


def stub(s):
    """A point on the broken branch, s metres out from the middle of the trunk."""
    return axis(STUBZ) + STUB * s


def HO_log(name, a, b, r, m, seed, ends, r1=None):
    import hollow as HO
    o = HO.log(name, Vector(a), Vector(b), r, m, seed, None, ends)
    return o


def wood(rng, m, sc):
    """Everything on the ground for the three places. Returns {place: objects}."""
    sets = {}

    def group(k, f):
        before = set(bpy.data.objects)
        f()
        sets[k] = [o for o in bpy.data.objects if o not in before]
    pine, spru = pines(rng, m), spruces(rng, m)
    r = np.random.default_rng(3)
    grass = [D.tuft(rng, m["mossb"], 26, rng.uniform(0.045, 0.075), 0.7) for _ in range(3)]
    tall = [D.tuft(rng, m["fern"], 14, rng.uniform(0.16, 0.26), 0.7) for _ in range(2)]
    ferns = [D.fern(rng, m["fern"]) for _ in range(2)]
    berry = [MA.bush(rng, m, 150, (0.17, 0.17, 0.12)) for _ in range(3)]
    rocks = [D.rock_mesh(rng, m["rock"], 0.6) for _ in range(3)]
    needle = _heap(r, m["litter"])
    cone = _cone(m)

    def plant(x0, spots_, hot, far, h, keep, keepy, n, box, seed):
        """trees: pines and little spruces; floor: moss, berries, ferns, needles near the hot places."""
        q = random.Random(seed)
        spots = list(spots_)
        for kind, ks, w, sc_, cnt in (("p", pine, 0.6, (0.88, 1.15), n[0]), ("s", spru, 0.0, (0.6, 1.25), n[1])):
            k = tries = 0
            while k < cnt and tries < 60000:
                tries += 1
                x, y = q.uniform(box[0], box[1]), q.uniform(box[2], box[3])
                if keep(x, y, kind) or any((x - a) ** 2 + (y - b) ** 2 < ((2.0 if w else 0.9) if g > 0 else 0.9) ** 2 for a, b, g in spots):
                    continue
                spots.append((x, y, w))
                o = D.put(q.choice(ks), x0 + x, y, h(x, y) - 0.05, q.uniform(*sc_), q.uniform(0, 6.283), q.gauss(0, 0.012))
                o.name = "b_pine" if w else "b_spruce"
                o.visible_shadow = not w or k % 5 < 2                 # most crowns let the sun by
                k += 1
        trunks = [(a, b) for a, b, g in spots if g > 0]

        def near(cnt, gap, spread=1.0):
            out = []
            while len(out) < cnt:
                cx, cy, sx, sy = hot[r.integers(0, len(hot))]
                x, y = cx + r.normal() * sx * spread, cy + r.normal() * sy * spread
                if keepy(x, y) < gap or any((x - a) ** 2 + (y - b) ** 2 < 0.10 for a, b in trunks):
                    continue
                out.append((x, y))
            return out
        Z = lambda x, y, dz=0.0: h(x, y) + dz    # noqa: E731
        for me in grass:
            D.merged("b_mossy", me, [(x0 + x, y, Z(x, y, -0.006), r.uniform(0.7, 1.7), r.uniform(0, 6.3), 0) for x, y in near(6200, 0.29)])
        for me in tall:
            D.merged("b_tall", me, [(x0 + x, y, Z(x, y, -0.01), r.uniform(0.6, 1.3), r.uniform(0, 6.3), 0) for x, y in near(420, 0.42)])
        for me in berry:
            TI_scatter("b_berry", me, [(x0 + x, y, Z(x, y, 0.075), r.uniform(0.7, 1.5), r.uniform(0, 6.3)) for x, y in near(420, 0.55)])
        for me in ferns:
            D.merged("b_fernm", me, [(x0 + x, y, Z(x, y, -0.02), r.uniform(0.6, 1.25), r.uniform(0, 6.3), 0) for x, y in near(70, 1.15)])
        D.merged("b_litterm", needle, [(x0 + x, y, Z(x, y, 0.006), r.uniform(0.8, 1.6), r.uniform(0, 6.3), 0) for x, y in near(4200, 0.0)])
        D.merged("b_cones", cone, [(x0 + x, y, Z(x, y, 0.018), r.uniform(0.8, 1.3), r.uniform(0, 6.3), 1.4) for x, y in near(170, 0.0)])
        for k, (x, y) in enumerate(near(16, 1.4, 1.3)):
            o = D.put(rocks[k % 3], x0 + x, y, Z(x, y, -0.05), r.uniform(0.12, 0.34), r.uniform(0, 6))
            o.name = "b_rock"

    def a_():
        g = V.grid("b_ground", 230, 330, lambda u, v: (-30 + 60 * u, -16 + 86 * v, np.vectorize(height)(-30 + 60 * u, -16 + 86 * v)), m["ground"])
        g.name = "b_floor"
        _path(m, -14, 62)
        crooked(m)

        def keep(x, y, kind):
            d = abs(x - trail(y))
            big = kind == "p"
            if d < (1.15 if big else 0.95) or math.hypot(x - TREE.x, y - TREE.y) < (2.1 if big else 1.6):
                return True
            if abs(math.hypot(x - RING.x, y - RING.y) - RR) < (0.75 if big else 0.95):
                return True
            if abs(y - LANE) < (3.1 if big else 2.0) and -13 < x < 12:
                return True
            if math.hypot(x + 3.9, y - LANE - 4.4) < (3.8 if big else 3.0):  # and here he only stands
                return True
            if 21 < y < 60 and d < (4.7 if big else 4.0):
                return True
            if 5.5 < y < 12.5 and -6.2 < x < 3.4 and big:                   # he bends over the tree from here
                return True
            if 0 < y < 15.5 and abs(x + 0.1 + 4.5 * (y - 0.6) / 14.0) < (1.0 if big else 1.25):   # from here you can see him wave
                return True
            return -4 < y < 3 and -2.6 < x < 2.4 or y < -4 and d < 1.6
        plant(0.0, [(TREE.x, TREE.y, 1.0), (-6.9, 0.4, 1.0), (-3.4, 7.4, 1.0)], ((0.0, 1.0, 1.8, 3.2), (0.2, 3.0, 1.0, 1.0), (-3.0, 3.0, 2.8, 2.6), (0.0, 8.5, 2.6, 4.0), (0.0, 22.0, 2.4, 6.0), (0.0, 24.6, 0.55, 2.0), (0.0, 25.0, 0.8, 2.4)), None, height, keep,
              lambda x, y: min(abs(x - trail(y)), abs(math.hypot(x - RING.x, y - RING.y) - RR) + 0.12), (300, 230), (-29, 29, -13, 68), 5)
        for x, y in ((-6.9, 0.4), (-3.4, 7.4)):
            D.put(pine[1], x, y, height(x, y) - 0.05, 1.0, 1.0).name = "b_pine"
    group("a", a_)

    def b_():
        V.grid("b_floorb", 170, 170, lambda u, v: (FX - 16 + 32 * u, -8 + 36 * v, np.vectorize(fireground)(-16 + 32 * u, -8 + 36 * v)), m["ground"])
        for s in (-1, 1):                                           # the way divides behind the fire
            V.grid("b_pathb", 12, 90, lambda u, v, s=s: (FX + fork(s, 1.5 + 17 * v) + (u - 0.5) * 0.62, 1.5 + 17 * v, np.vectorize(fireground)(fork(s, 1.5 + 17 * v) + (u - 0.5) * 0.62, 1.5 + 17 * v) + 0.014 - 0.10 * np.clip(np.abs(u * 2 - 1) - 0.72, 0, 1)), m["path"])

        def d(x, y):
            return min(abs(x - fork(-1, y)), abs(x - fork(1, y))) if y > 1 else abs(x) * 0.8

        def keep(x, y, kind):
            return math.hypot(x, (y - 3.6) * 0.85) < (4.4 if kind == "p" else 3.6) or d(x, y) < 1.1 or y < 3 and abs(x) < 2.4
        plant(FX, [], ((0.0, 3.5, 2.4, 2.4), (0.0, 7.5, 3.2, 2.6)), None, fireground, keep, lambda x, y: min(math.hypot(x, y - 4.05) - 0.35, d(x, y) if y > 5 else 0.30), (120, 90), (-15, 15, -7, 27), 8)
        for k, (p, q_, w) in enumerate((((-0.34, 3.98, 0.05), (0.30, 4.16, 0.09), 0.050), ((-0.22, 4.30, 0.06), (0.26, 3.86, 0.13), 0.046), ((0.02, 3.72, 0.05), (-0.04, 4.40, 0.17), 0.042), ((-0.30, 4.16, 0.17), (0.24, 4.00, 0.06), 0.036))):
            HO_log("b_fuel", (FX + p[0] * 0.86, p[1] - 0.21, p[2]), (FX + q_[0] * 0.86, q_[1] - 0.21, q_[2]), w, m["logd"], 5 + k, m["logd"])
        for k in range(12):
            t = 2 * PI * k / 12
            D.put(rocks[k % 3], FX + 0.38 * C(t), 3.84 + 0.38 * S(t), 0.02, 0.078 + 0.02 * (k % 3), k * 1.7).name = "b_hearth"
        for k in range(16):
            o = D.put(rocks[k % 3], FX + r.normal() * 0.13, 3.84 + r.normal() * 0.11, 0.03, r.uniform(0.025, 0.05), k)
            o.name = "b_ember"
            o.material_slots[0].link = "OBJECT"
            o.material_slots[0].material = m["coal"]
    group("b", b_)

    def v_():
        V.grid("b_floorv", 120, 200, lambda u, v: (VX - 60 + 120 * u, -10 + 130 * v ** 1.6, np.vectorize(edge)(-60 + 120 * u, -10 + 130 * v ** 1.6)), m["field"])
        V.grid("b_hillv", 90, 12, lambda u, v: (VX - 130 + 260 * u, 118 + 20 * v, -9 + v * (15 + 6 * V.nz(u * 9, u * 0, 1.0, 3) + 2.0 * V.nz(u * 60, u * 0, 1.0, 5))), m["hillf"])

        def keep(x, y, kind):
            return abs(x - 0.1 * S(y)) < (1.35 if kind == "p" else 1.5) or y > 8.0 + 1.0 * S(x * 1.3) or kind == "s" and y > 5
        plant(VX, [], ((0.0, 3.0, 1.8, 3.2), (0.0, 7.0, 3.0, 3.0)), None, edge, keep, lambda x, y: abs(x) + 0.05, (52, 24), (-13, 13, -7, 10), 6)
        q = random.Random(12)
        for x, y, w, a in ((-5.6, 27, 6.0, 0.30), (5.4, 30, 5.6, -0.35), (-13.0, 34, 6.4, 0.15), (12.8, 38, 6.0, -0.2), (-1.2, 42, 5.8, 0.1), (20.5, 44, 6.4, -0.5), (-20.0, 46, 6.0, 0.5), (6.8, 51, 6.2, 0.25), (-9.0, 54, 6.0, -0.1), (14.8, 58, 6.0, 0.3)):
            hut(m, VX + x, y, edge(x, y), w, a, q)
        for k in range(34):                                        # a fence along the lane
            x = -17 + 1.0 * k
            if abs(x) < 1.3:
                continue
            y = 20.5 + 0.6 * S(k * 0.4)
            MA.bx("b_fence", (VX + x, y, edge(x, y) + 0.45), (0.07, 0.03, 1.1 + 0.08 * (k % 3)), m["logd"], None, 0.004)
        for k in range(26):
            x, y = q.uniform(-32, 32), q.uniform(34, 84)
            o = D.put(spru[k % len(spru)], VX + x, y, edge(x, y) - 0.1, q.uniform(0.9, 1.6), k)
            o.name = "b_spruce"
    group("v", v_)
    return sets


def fork(s, y):
    return s * (0.35 + 2.4 * ease((y - 2.5) / 7.0) + 0.10 * max(0.0, float(np.max(y)) - 9)) if np.isscalar(y) else np.array([fork(s, float(q)) for q in y])


def TI_scatter(name, me, spots):
    import wheat as W
    return W.scatter(name, me, spots)


def _heap(r, m):
    bm = bmesh.new()
    for _ in range(26):
        a, p, L = r.uniform(0, 6.283), r.normal(size=2) * 0.060, r.uniform(0.022, 0.042)
        d, s = Vector((C(a), S(a), r.normal() * 0.18)) * L, Vector((-S(a), C(a), 0)) * 0.0016
        q = Vector((*p, 0.004 + 0.008 * r.random()))
        bm.faces.new([bm.verts.new(v) for v in (q - d - s, q + d - s, q + d + s, q - d + s)])
    me = bpy.data.meshes.new("b_heap")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    return me


def _cone(m):
    rows = [[(C(a) * w * (1 + 0.14 * S(5 * a + 9 * z / 0.02)), S(a) * w * (1 + 0.14 * S(5 * a + 9 * z / 0.02)), z) for a in [2 * PI * i / 14 for i in range(14)]] for z, w in ((0, 0.006), (0.006, 0.017), (0.018, 0.021), (0.034, 0.017), (0.050, 0.009), (0.058, 0.002))]
    o = D.loft("b_cone", rows, m["pine"], None)
    me = o.data
    bpy.data.objects.remove(o)
    return me


def _path(m, y0, y1):
    def f(u, v):
        y = y0 + (y1 - y0) * v
        w = 0.36 * (1 + 0.22 * V.nz(y, np.sign(u - 0.5) * 7, 0.9))
        c = np.array([trail(q) for q in y])
        x = c + (u * 2 - 1) * w
        k = np.abs(u * 2 - 1)
        return x, y, np.array([height(a, b) for a, b in zip(x, y)]) + 0.014 + 0.010 * V.nz(x, y, 5.0, 2.0) - 0.10 * np.clip((k - 0.70) / 0.30, 0, 1) ** 2
    return V.grid("b_path", 14, 460, f, m["path"])


def hut(m, x, y, z, w, a, q):
    """A log house with lit windows, small and far away."""
    r = H.empty("b_hut", None, (x, y, z - 0.3))
    r.rotation_euler.z = a
    d, h = w * 0.72, 2.7
    bx = MA.bx
    bx("b_hutw", (0, 0, h / 2), (w, d, h), m["logd"], r, 0.02)
    top = h + 0.42 * d
    for s in (-1, 1):
        E.solid("b_hutr", np.array([(-w / 2 - 0.5, s * (d / 2 + 0.45), h - 0.35), (w / 2 + 0.5, s * (d / 2 + 0.45), h - 0.35), (w / 2 + 0.5, 0, top + 0.1), (-w / 2 - 0.5, 0, top + 0.1)]), [(0, 1, 2, 3)], m["roofd"], r, False)
        E.solid("b_hutg", np.array([(s * w / 2, -d / 2, h), (s * w / 2, d / 2, h), (s * w / 2, 0, top)]), [(0, 1, 2)], m["logd"], r, False)
    for k in (-1, 0, 1):
        if q.random() < 0.80:
            bx("b_hutlit", (k * w * 0.29, -d / 2 - 0.02, 1.45), (0.85, 0.05, 1.0), m["win"], r, 0.01)
            bx("b_hutbar", (k * w * 0.29, -d / 2 - 0.05, 1.45), (0.07, 0.05, 1.0), m["logd"], r, 0.004), bx("b_hutbar", (k * w * 0.29, -d / 2 - 0.05, 1.55), (0.85, 0.05, 0.06), m["logd"], r, 0.004)
    bx("b_chim", (w * 0.22, 0.3, top + 0.35), (0.6, 0.6, 1.5), m["rock"], r, 0.02)
    return r


# ---------------------------------------------------------------- cloth on a branch
class Tie:
    """A strip of cloth tied round a branch: a flat ring, a knot, two tails with a fringe. set(t, wind, pull) moves the tails."""

    def __init__(self, name, m, at, along, R, mat, w=0.15, L=(0.52, 0.40), band=None, seed=1, fringe=True, down=None):
        rng = random.Random(seed)
        self.at, self.ph = Vector(at), rng.uniform(0, 6)
        A = Vector(along).normalized()
        up = (Vector((0, 0, 1)) - A * A.z)
        up = up.normalized() if up.length > 0.05 else Vector((0, -1, 0))
        sd = A.cross(up)
        self.A, self.w, self.L = A, w, L
        rows = []
        for i in range(49):                                      # the ring: two loose turns, wrinkled
            a = 2 * PI * i / 48
            n = up * C(a) + sd * S(a)
            row = []
            for j in range(17):
                u = j / 16 * 2 - 1
                q = 1 + 0.10 * noise.noise((C(a) * 2, S(a) * 2, u * 3 + seed))
                r_ = R + w * 0.10 * (1 - u ** 4) * q + w * 0.030 * S(u * 7 + 2 * a) * (1 - abs(u))
                row.append(tuple(self.at + A * (u * w * 0.40 * (1 + 0.16 * S(a + seed))) + n * r_))
            rows.append(row)
        self.ring = D.loft(name + "_wrap", rows, mat, None, cap=False, closed=False)
        f = Vector((0, -1, 0)) - A * A.y if abs(A.y) < 0.9 else sd
        f = f.normalized() if f.length > 0.05 else sd
        if A.z ** 2 > 0.5:                                       # round a trunk: the knot sits in front
            f = Vector((0, -1, 0))
        self.f = f
        k = self.at + (f * 0.80 + Vector((0, 0, -0.60 if A.z ** 2 < 0.5 else -0.1))).normalized() * (R + w * 0.12)
        self.k = k
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
        for v in bm.verts:
            p = v.co.copy()
            g = 1 + 0.20 * noise.noise(p * 1.7 + Vector((seed, 0, 0))) + 0.07 * S(p.x * 6 + p.z * 4)
            v.co = Vector((p.x * 0.30, p.y * 0.21, p.z * 0.26)) * w * g
        self.knot = D.obj(name + "_knot", bm, mat, None, True)
        self.knot.location = k
        self.knot.rotation_euler = (0.2, 0.3, math.atan2(f.x, -f.y))
        self.tails, self.fr = [], fringe
        self.NX, self.NY = 26, 34
        idx, mi = [], []
        for j in range(self.NY - 1):
            for i in range(self.NX - 1):
                if fringe and j >= self.NY - 5 and i % 2:
                    continue
                b = j * self.NX + i
                idx.append((b, b + 1, b + 1 + self.NX, b + self.NX))
                mi.append(1 if band and j in band else 0)
        for s in (0, 1):
            o = E.solid(f"{name}_tail{s}", np.zeros((self.NX * self.NY, 3)), idx, mat, None)
            if band:
                o.data.materials.append(self.bandm)
                o.data.polygons.foreach_set("material_index", mi)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
            self.tails.append(o)
        self.side = [f.cross(Vector((0, 0, 1))).normalized() * q for q in (1, -1)]
        self.set(0.0, 0.0)

    def parts(self):
        return [self.ring, self.knot, *self.tails]

    def show(self, on):
        for o in self.parts():
            o.hide_render = o.hide_viewport = not on

    def set(self, t, wind=0.0, pull=(None, None), blow=(1.0, 0.0, 0.0)):
        """pull: where a fist holds each tail (a point), or None."""
        u = np.linspace(-1, 1, self.NX)[None, :, None]
        v = np.linspace(0, 1, self.NY)[:, None, None]
        f, z = np.array(self.f), np.array((0, 0, 1.0))
        for s, o in enumerate(self.tails):
            sd = np.array(self.side[s])
            L, w, k = self.L[s], self.w * 0.5, np.array(self.k)
            wd = w * (0.34 + 0.62 * np.clip(v / 0.45, 0, 1) ** 0.8)
            tw = 0.35 * (1 if s else -1) + 0.5 * v * (1 if s else -1)
            dr = sd * np.cos(tw) + f * np.sin(tw)
            if pull[s] is None:
                p = k + f * (0.012 + 0.030 * np.sin(v * 2.2)) + sd * (0.055 * np.minimum(1, v * 2.4) + 0.03 * v) - z * L * v
                sw = wind * v ** 1.6 * (0.55 + 0.45 * np.sin(1.7 * t + self.ph - 2.2 * v)) * L
                p = p + np.array(blow)[None, None, :] * sw * 0.62 + z * sw ** 2 * 0.7 / L
            else:
                h = np.array(pull[s])
                a = np.clip(v / 0.62, 0, 1)
                p = k + (h - k) * a - z * 0.03 * np.sin(math.pi * a) - z * np.clip(v - 0.62, 0, 1) * L * 0.9 + f * 0.02 * np.clip(v - 0.62, 0, 1)
                wd = w * (0.34 + 0.40 * np.sin(math.pi * a) + 0.85 * np.clip((v - 0.66) / 0.2, 0, 1) * (v > 0.62))
            fold = 0.020 * np.sin(u * 5.0 + 1.3 * s + self.ph + 2 * v) * (0.35 + 0.65 * v) + 0.008 * np.sin(u * 11 + 5 * v)
            nrm = np.cross(dr, z)
            q = p + dr * u * wd + nrm * fold * (self.w / 0.15)
            o.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
            o.data.update()


def tied(name, m, at, along, R, key, **kw):
    if kw.get("band"):
        Tie.bandm = m["cream"]
    return Tie(name, m, at, along, R, m[key], **kw)


def others(m, seed=3):
    """What the others tied to it, over the years."""
    rng, out = random.Random(seed), []
    keys = ["old1", "old2", "old3", "old4", "old5", "old6", "old7"]
    n = 0
    for z in np.linspace(0.75, 4.4, 17):                          # round the trunk
        r = 0.235 * (1 - 0.90 * z / 19) * (1 + 0.55 * math.exp(-z * 4.5)) + 0.018
        d = (axis(z + 0.1) - axis(z - 0.1)).normalized()
        if abs(z - STUBZ) < 0.16:
            continue
        out.append(tied(f"b_old{n}", m, axis(z), d, r, keys[n % 7], w=rng.uniform(0.06, 0.12), L=(rng.uniform(0.22, 0.55), rng.uniform(0.15, 0.40)), seed=20 + n, fringe=n % 3 == 0))
        n += 1
    for z, a, L, r in ((2.02, 0.4, 0.72, 0.026), (2.62, 3.3, 0.95, 0.032), (2.95, 5.2, 0.60, 0.022), (3.5, 1.9, 1.1, 0.030), (4.1, 4.0, 1.2, 0.034), (4.7, 0.2, 0.9, 0.028)):
        d = Vector((C(a), S(a), 0.32)).normalized()
        for q in range(3):
            s = 0.36 + 0.24 * q
            if s > L:
                continue
            out.append(tied(f"b_old{n}", m, axis(z) + d * s, d, r * 1.05, keys[(n * 3) % 7], w=rng.uniform(0.06, 0.13), L=(rng.uniform(0.25, 0.65), rng.uniform(0.20, 0.45)), seed=20 + n, fringe=n % 3 == 0))
            n += 1
    out.append(tied("b_oldz", m, stub(0.52), STUB, 0.044, "old6", w=0.09, L=(0.40, 0.28), seed=77))
    return out


# ---------------------------------------------------------------- light that you can see
class Rays:
    """Shafts of low sun between the trunks. set(sun direction, camera, colour, strength)."""

    def __init__(self, spots, L=17.0):
        m = bpy.data.materials.new("b_ray")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        N, ln = (lambda k: nt.nodes.new(k)), nt.links.new
        co, sx, oi, tp, em, ad, ou = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeObjectInfo"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission"), N("ShaderNodeAddShader"), N("ShaderNodeOutputMaterial")

        def ma(op, a, b=None):
            q = N("ShaderNodeMath")
            q.operation = op
            for i, x in enumerate((a, b)):
                if x is None:
                    continue
                if isinstance(x, (int, float)):
                    q.inputs[i].default_value = x
                else:
                    ln(x, q.inputs[i])
            return q.outputs[0]
        ln(co.outputs["Object"], sx.inputs[0])
        side = ma("POWER", ma("SUBTRACT", 1.0, ma("MINIMUM", ma("ABSOLUTE", sx.outputs["X"]), 1.0)), 1.7)
        along = ma("MULTIPLY", ma("MINIMUM", ma("MULTIPLY", sx.outputs["Y"], 5.0), 1.0), ma("MINIMUM", ma("MULTIPLY", ma("SUBTRACT", 1.0, sx.outputs["Y"]), 2.2), 1.0))
        no = N("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value = 2.0
        ln(co.outputs["Object"], no.inputs["Vector"])
        self.k = N("ShaderNodeValue")
        ln(ma("MULTIPLY", ma("MULTIPLY", ma("MULTIPLY", side, along), ma("ADD", no.outputs["Fac"], 0.35)), self.k.outputs[0]), em.inputs["Strength"])
        ln(oi.outputs["Color"], em.inputs["Color"]), ln(tp.outputs[0], ad.inputs[0]), ln(em.outputs[0], ad.inputs[1]), ln(ad.outputs[0], ou.inputs["Surface"])
        self.o = []
        for k, (x, y, w) in enumerate(spots):
            o = V.grid("b_rayq", 2, 2, lambda u, v: (u * 2 - 1, v, 0 * u), m)
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
            self.o.append((o, Vector((x, y, 0)), w))
        self.L = L

    def set(self, d, cam, col, k=1.0):
        self.k.outputs[0].default_value = k
        d = Vector(d).normalized()
        for o, p, w in self.o:
            o.hide_render = o.hide_viewport = k < 0.001
            y = -d
            mid = p + y * 3.0
            x = y.cross(Vector(cam) - mid)
            x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0))
            z = x.cross(y)
            o.matrix_world = tr(p) @ Matrix((x * w, y * self.L, z)).transposed().to_4x4()
            o.color = (*col, 1)


# ---------------------------------------------------------------- the men
class Woodsman(TI.Logger):
    """A man in a felt hat and a long brown coat. wrong=True: his shoes are on the wrong feet and his coat is buttoned from the wrong side."""

    def __init__(self, m, name, k=1.12, wrong=False, coat="cloth", pants="clothp", hat="felt", hatm="hatb", hair="greyb", beard=1.0, seed=3, hairs=9000, skin=None):
        mm = dict(m, boot=m["leather"], sole=m["welt"])
        if skin:
            mm["skinm"] = m[skin]
        super().__init__(mm, name, k, coat, pants, hat, hatm, hair, beard, seed, hairs)
        q = 1 if wrong else -1
        for i, (th, sh, ft) in enumerate(self.leg):              # a shoe curves in towards the other shoe. These two do, or they don't
            s = (-1, 1)[i]
            for o in TI.fam(ft):
                if o.type != "MESH":
                    continue
                for v in o.data.vertices:
                    if o.name.startswith("l_sole"):
                        v.co.x *= 0.86
                    u = max(0.0, (-v.co.y - 0.02) / 0.175)
                    out = v.co.x * s                             # how far outside
                    v.co.x += s * q * 0.066 * u ** 1.6
                    v.co.x += s * q * 0.012 * max(0, 1 - abs(u - 0.55) / 0.5) * (1 if out * -q > 0 else 0.0)
                    v.co.x *= 1.20
                    v.co.y *= 1.24
                o.data.update()
            # a strap with a buckle, on the side that should be outside
            b = -q * s * 0.054
            D.tube("l_strap", [Vector((x * 1.20, -0.066, -TI.FT + z)) for x, z in ((-0.043, 0.052), (-0.026, 0.086), (0.0, 0.096), (0.026, 0.086), (0.043, 0.052))], 0.0075, m["strap"], ft)
            MA.bx("l_buckle", (b * 0.80, -0.072, -TI.FT + 0.074), (0.012, 0.026, 0.026), m["buckle"], ft, 0.003)
        side = -1 if wrong else 1
        r = self.root
        for o in [o for o in r.children if o.name.startswith("l_button")]:
            o.location.x = side * 0.040
            o.data.materials.clear()
            o.data.materials.append(m["horn"])
        prof = [(0.80, 0.130), (0.83, 0.138), (0.92, 0.137), (1.02, 0.136), (1.12, 0.136), (1.20, 0.130), (1.26, 0.112)]
        rows = []
        for z in np.linspace(0.803, 1.255, 26):
            d = float(np.interp(z, *zip(*prof)))
            rows.append([(side * x, -d * (1 - 0.42 * abs(x / 0.195) ** 2.6) - h * min(1.0, (1.262 - z) / 0.05, 0.25 + (z - 0.803) / 0.04) + 0.016 * max(0.0, (z - 1.21) / 0.045), z) for x, h in ((-0.030, 0.0), (0.020, 0.010), (0.064, 0.012), (0.070, 0.006), (0.071, -0.010))])
        o = D.loft("l_placket", rows, m[coat], r, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        self.wrong = wrong

    def pose(self, M, drop=0.0, lean=0.0, feet=((-0.085, 0.0, 0.0, 0.0), (0.085, 0.0, 0.0, 0.0)), **kw):
        """His shoes are longer than the logger's: when the heel comes up, the toe must not go into the ground."""
        super().pose(M, drop, lean, tuple((x, y, z + 0.018 + 0.062 * max(0.0, S(p)) + 0.022 * max(0.0, -S(p)), p) for x, y, z, p in feet), **kw)

    def shadowless(self):
        for o in self.parts():
            o.visible_shadow = False

    def stride(self, M, ph, **kw):
        """Like walk(), but in his own measure, whatever size he is. ph: strides."""
        ST, K = 1.16, 1.12
        ft = []
        for i in (0, 1):
            p = (ph + 0.5 * i) % 1.0
            a = 0.30 / K * ST
            if p < 0.60:
                u = p / 0.60
                y = -a + 2 * a * u
                z, r = 0.050 * max(0, (u - 0.62) / 0.38) ** 1.5, -0.22 * max(0, 1 - u / 0.16) + 0.60 * max(0, (u - 0.62) / 0.38) ** 1.4
            else:
                u = (p - 0.60) / 0.40
                e = u * u * (3 - 2 * u)
                y = a - 2 * a * e
                z, r = 0.050 * (1 - u) ** 2 + 0.105 * S(PI * u) ** 1.2, 0.60 * (1 - u) ** 1.6 - 0.22 * u ** 2
            ft.append(((-0.075, 0.075)[i], y, z, r))
        q = 2 * PI * ph
        sw = 0.17 * S(q + PI / 2)
        d = dict(drop=0.038 + 0.020 * C(2 * q), lean=0.055, nod=0.02, turn=0.05 * S(q), twist=0.05 * S(q + PI / 2), feet=ft, hands=(("swing", sw), ("swing", -sw)))
        d.update(kw)
        self.pose(M @ tr((0.012 * S(q) * self.k, 0, 0)), **d)


# ---------------------------------------------------------------- your sleeve, and its inside
class Sleeve:
    """Your forearm in a dark blue coat; the striped lining comes over it from the wrist up. turn(q): 0 the right way out, 1 inside out."""
    N, A = 40, 64

    def __init__(self, m, name, s, length=0.60):
        self.h = E.myhand(name, m, m["myskin"], m["mynail"], m["coat"], s, 0.088, length, size=1.0)
        n, a = self.N, self.A
        f = [(j * a + i, j * a + (i + 1) % a, (j + 1) * a + (i + 1) % a, (j + 1) * a + i) for j in range(n - 1) for i in range(a)]
        o = self.o = E.solid(name + "_lining", np.zeros((n * a, 3)), f, m["lining"], self.h.root)
        self.seam = D.loft(name + "_seam", [[(C(q) * 0.0032, S(q) * 0.0032, z) for q in [2 * PI * i / 10 for i in range(10)]] for z in np.linspace(0, 1, 40)], m["lin2"], self.h.root)
        self.len = length

    def edge(self, q):
        """How far from the wrist the fold is."""
        return 0.086 + (self.len - 0.02) * q

    def turn(self, q):
        self.o.hide_render = self.o.hide_viewport = self.seam.hide_render = q < 0.004
        L = self.edge(q) - 0.080
        n, a = self.N, self.A
        u = np.linspace(0, 1, n)
        z = -0.080 - L * u
        t = np.clip((-z - 0.088) / 0.60, 0, 1)
        r = 0.0370 + 0.016 * np.minimum(1, t * 12) + 0.014 * t + 0.0062
        end = np.clip((z + 0.080 + L) / 0.030, 0, 1)              # the roll at the fold
        r = r + (0.0125 * np.sqrt(np.clip(1 - (2 * end - 1) ** 2, 0, 1)) if q < 0.985 else 0) - 0.004 * (end < 0.02)
        ang = 2 * np.pi * np.arange(a) / a
        wr = 1 + 0.030 * np.sin(z[:, None] * 95 + 2.0 * np.sin(ang)) * np.cos(ang * 1.0 + 1) + 0.018 * np.sin(ang * 3 + z[:, None] * 40)
        v = np.stack([np.cos(ang) * r[:, None] * wr, np.sin(ang) * r[:, None] * 0.90 * wr, np.repeat(z[:, None], a, 1)], -1)
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.o.data.update()
        self.seam.matrix_local = tr((0.0, -0.0405 - 0.006, -0.080)) @ rot(-0.030, 4, "X") @ Matrix.Diagonal((1, 1, -L, 1))

    def place(self, M=None):
        self.h.place(M) if M is not None else self.h.place()


class Fire(U.Fires):
    """An ordinary fire: orange. set(spots, t, camera, power)."""

    def __init__(self, m, n, sc, seed=4):
        h, HU.halo = HU.halo, (lambda name, col, f=HU.halo: f(name, (1.0, 0.36, 0.07)))
        try:
            super().__init__(m, n, sc, 2, seed)
        finally:
            HU.halo = h
        for o in self.l:
            o.data.color, o.data.shadow_soft_size = (1.0, 0.46, 0.14), 0.09


def prints(m, name="b_print"):
    """Boot prints all the way round, pressed into the moss."""
    a = [2 * PI * i / 26 for i in range(26)]
    v = [(0.045 * C(t) + 0.004, 0.045 + 0.085 * S(t), 0) for t in a] + [(0.034 * C(t), -0.098 + 0.044 * S(t), 0) for t in a]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], [tuple(range(26)), tuple(range(26, 52))])
    me.materials.append(m["printm"])
    q = random.Random(2)
    spots = []
    for lap in range(3):
        n = 25
        for k in range(n):
            t = 2 * PI * (k + 0.3 * lap) / n
            s = 1 if k % 2 else -1
            r_ = RR + 0.10 * s + q.gauss(0, 0.09)
            x, y = RING.x + C(t) * r_, RING.y + S(t) * r_
            spots.append((x, y, height(x, y) + 0.050 + 0.002 * lap, 1.12, t, 0))
    def f(u, v):                                                # and the moss is worn through
        t = 2 * PI * v
        w = 0.25 * (1 + 0.25 * V.nz(np.cos(t) * 3, np.sin(t) * 3, 1.1))
        q_ = RR + (u * 2 - 1) * w + 0.05 * V.nz(np.cos(t) * 2, np.sin(t) * 2, 1.7)
        x, y = RING.x + np.cos(t) * q_, RING.y + np.sin(t) * q_
        return x, y, np.array([height(a, b) for a, b in zip(x, y)]) + 0.028 + 0.012 * V.nz(x, y, 5.0, 2.0) - 0.07 * np.clip((np.abs(u * 2 - 1) - 0.62) / 0.38, 0, 1) ** 2
    ring = V.grid("b_print_way", 12, 260, f, m["path"])
    return [D.merged(name, me, spots), ring]
