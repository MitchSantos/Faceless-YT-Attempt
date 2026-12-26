"""Nightmare Minutes EP78, told: I Always Eat the Last Slice (after the Pisadeira of southeastern Brazil). No gore.
Clue for the eyes: moonlight comes through the gaps between the roof tiles. Where it goes out, she is standing.
The crumbs lead from the empty plate to the other bedroom."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

RZ = 3.70                                                       # the top of the ridge: her floor
TT = 0.763                                                      # the top of the oilcloth
EYE = (-5.70, 1.33, 1.02)                                       # my eyes, in bed
SIT = (2.30, -0.66, 1.22)                                       # my eyes, at the table


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -150 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            k = ease(t, a, b)
            return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return keys[-1][1]


SHOTS = (("0", "leave-0.12", "hook"), ("leave-0.12", "cant-0.35", "mom"), ("cant-0.35", "listen-0.35", "cant"), ("listen-0.35", "her-0.45", "listen"), ("her-0.45", "nails-0.60", "roof"),
         ("nails-0.60", "walks-0.35", "claws"), ("walks-0.35", "wake-0.65", "doll"), ("wake-0.65", "bite-0.50", "wake"), ("bite-0.50", "stands-0.30", "above"), ("stands-0.30", "first-0.25", "wide"),
         ("first-0.25", "morning-0.30", "party"), ("morning-0.30", "now-0.25", "holes"), ("now-0.25", "rice-0.30", "last"), ("rice-0.30", "beans-0.30", "rice"), ("beans-0.30", "every-0.25", "beans"),
         ("every-0.25", "stops-0.45", "every"), ("stops-0.45", "tonight-0.25", "stops"), ("tonight-0.25", "wasnt-0.25", "empty"), ("wasnt-0.25", "ohno-0.30", "trail"), ("ohno-0.30", "walked-0.45", "bia"),
         ("walked-0.45", "kitchen-0.55", "past"), ("kitchen-0.55", "come1-0.25", "eat"), ("come1-0.25", "there-1.35", "come"), ("there-1.35", "end", "over"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b) or w == "over":
            return w, T(a), T(b)


def walk(t, keys):
    """Where she is on the ridge. keys: (time of a footfall, x). Between two of them she takes one step."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t < b:
            return x + (y - x) * ease(t, a + 0.10 * (b - a), b)
    return keys[-1][1]


def steps(t, keys, turn, side=0.055, lift=0.085):
    """Her two feet and her middle at time t. Feet go by turns; each lands on its time. In her own frame (she looks to -Y): x, y, z, pitch."""
    n = len(keys)
    d = 1 if turn > 0 else -1
    pos = []
    for s in (0, 1):
        F = [(a - 9, x) for a, x in keys[:1]] + [(a, x) for i, (a, x) in enumerate(keys) if i % 2 == s]
        x, z, p = F[-1][1], 0.0, 0.0
        for (a, x0), (b, x1) in zip(F, F[1:]):
            if a <= t < b:
                g0 = max(a, b - 0.86 * min(b - a, 1.2))
                k = ease(t, g0, b)
                x, z, p = x0 + (x1 - x0) * k, lift * math.sin(math.pi * k) * (abs(x1 - x0) > 0.01), 0.55 * math.sin(math.pi * min(1, 1.25 * k)) * (1 - k) * (abs(x1 - x0) > 0.01)
                break
            if t < a:
                x = x0
                break
        pos.append([x, z, p])
    mid = (pos[0][0] + pos[1][0]) / 2
    return mid, [((-1 if s == 0 else 1) * side, -(x - mid) * d, z, p) for s, (x, z, p) in enumerate(pos)]


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="lastslice"))
    A = dict(
        hook=[("0", SIT, (2.30, 0.30, 0.83), 25), ("1", (2.30, -0.60, 1.20), (2.30, 0.30, 0.84), 27)],
        mom=[("0", (2.30, -0.40, 1.40), (1.90, 1.02, 1.34), 29), ("1", (2.26, -0.20, 1.42), (1.88, 1.02, 1.37), 31)],
        cant=[("0", (2.30, -0.66, 1.22), (2.30, 0.30, 0.86), 27), ("1", (2.30, -0.58, 1.18), (2.30, 0.32, 0.88), 29)],
        listen=[("0", EYE, (-4.75, 1.05, 2.55), 19), ("1", EYE, (-4.45, 0.75, 2.70), 20)],
        roof=[("0", (-3.0, 11.6, 1.30), (-2.6, 0.0, 4.35), 41), ("1", (-2.6, 10.2, 1.45), (-1.6, 0.0, 4.42), 44)],
        claws=[("0", (-1.02, 0.44, RZ + 0.33), (-1.85, 0.0, RZ + 0.10), 27), ("1", (-0.98, 0.40, RZ + 0.27), (-1.45, 0.0, RZ + 0.07), 31)],
        doll=[("0", (-1.70, -7.6, 2.75), (-1.70, 0.0, 2.75), 25), ("finds+0.55", (-4.20, -7.0, 2.65), (-4.35, 0.0, 2.60), 25), ("1", (-4.45, -5.9, 2.45), (-4.75, 0.2, 2.40), 26)],
        wake=[("0", EYE, (-4.95, 1.33, 2.25), 19), ("move+0.35", EYE, (-4.92, 1.33, 2.12), 19), ("because+0.05", EYE, (-4.92, 1.33, 2.02), 19), ("standing-0.10", (-5.86, 1.33, 1.34), (-5.18, 1.33, 0.78), 22), ("1", (-5.84, 1.33, 1.36), (-5.18, 1.33, 0.82), 23)],
        above=[("0", (-5.92, 1.26, 1.10), (-5.22, 1.34, 1.45), 20), ("bite+0.85", (-5.92, 1.26, 1.06), (-5.24, 1.34, 2.02), 20), ("1", (-5.92, 1.26, 1.06), (-5.24, 1.34, 2.08), 22)],
        wide=[("0", (-3.75, -0.95, 1.42), (-5.22, 1.33, 1.46), 21.5), ("1", (-3.88, -0.72, 1.40), (-5.22, 1.33, 1.46), 23)],
        party=[("0", (2.30, -0.78, 1.24), (2.30, 0.40, 1.00), 27), ("1", (2.30, -0.66, 1.20), (2.30, 0.40, 1.00), 29)],
        holes=[("0", (-1.30, -1.02, 1.06), (-1.30, 0.0, 0.96), 27), ("holes+0.75", (-1.30, -0.86, 1.02), (-1.30, 0.0, 0.93), 31), ("1", (-1.30, -0.90, 1.12), (-1.30, 0.0, 1.05), 29)],
        last=[("0", (2.30, -0.36, 1.50), (2.30, 0.02, TT), 26), ("1", (2.30, -0.34, 1.46), (2.30, 0.02, TT), 27)],
        rice=[("0", (2.30, -0.36, 1.50), (2.30, 0.02, TT), 26), ("1", (2.30, -0.35, 1.48), (2.30, 0.02, TT), 26.5)],
        beans=[("0", (2.30, -0.36, 1.50), (2.30, 0.02, TT), 26), ("1", (2.30, -0.35, 1.48), (2.30, 0.02, TT), 26.5)],
        every=[("0", (2.30, -0.92, 1.36), (2.30, -0.36, 0.80), 21), ("1", (2.30, -0.90, 1.33), (2.30, -0.38, 0.80), 22)],
        stops=[("0", EYE, (-4.55, 0.85, 2.65), 19), ("mybed+0.10", EYE, (-4.98, 1.00, 2.60), 19), ("1", EYE, (-5.00, 1.02, 2.62), 21)],
        empty=[("0", (2.10, -1.12, 1.52), (2.30, 0.0, 0.92), 24), ("1", (2.24, -0.52, 1.18), (2.30, -0.10, TT), 29)],
        trail=[("0", (2.20, -0.60, 1.20), (1.86, -0.18, TT), 25), ("0+0.80", (1.75, -0.80, 1.22), (1.10, -0.62, 0.10), 24), ("1-0.25", (1.32, -0.93, 1.14), (0.10, -0.62, 0.80), 24), ("1", (1.28, -0.93, 1.13), (0.10, -0.62, 0.80), 24.5)],
        bia=[("0", (-1.80, 0.70, 1.66), (-2.30, 1.22, 0.70), 25), ("bia", (-2.06, 0.88, 1.52), (-2.38, 1.25, 0.76), 30), ("1", (-2.10, 0.91, 1.48), (-2.40, 1.26, 0.77), 33)],
        past=[("0", (-0.50, -0.95, 1.50), (-4.30, 0.95, 2.75), 21), ("walked+0.95", (-0.50, -0.95, 1.50), (-3.40, 1.00, 2.75), 21), ("1", (-0.55, -0.85, 1.52), (-2.25, 1.05, 2.70), 22)],
        eat=[("0", (2.30, -0.86, 1.30), (2.30, 0.02, 0.86), 21), ("1", (2.30, -0.82, 1.27), (2.30, 0.02, 0.86), 22)],
        come=[("0", (1.95, -0.62, 1.42), (-0.95, 0.72, 2.75), 22), ("come2+0.45", (1.95, -0.62, 1.42), (-0.80, 0.72, 2.80), 24), ("1", (1.95, -0.62, 1.42), (0.55, 0.62, 3.00), 22)],
        over=[("0", (2.84, -0.62, 1.42), (1.75, 0.42, 2.95), 21), ("there-0.45", (2.86, -0.52, 1.46), (2.36, 0.42, 3.10), 24), ("go", (2.80, -0.30, 1.74), (2.36, 0.40, 3.16), 32), ("1", (2.76, -0.18, 1.92), (2.36, 0.40, 3.17), 40)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        for i, (k, p, q, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") else t1 - float(k[2:]) if k.startswith("1-") else t0 + float(k[2:]) if k.startswith("0+") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
    return out


def build(st):
    import bpy
    import birch as BI
    import nstage
    import telhado as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 1500
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.melt = M.melt(m)
    st.got = {}
    P = (2.30, -0.16)
    st.make = dict(
        house=lambda: M.House(m), roof=lambda: M.Roof(m), kit=lambda: M.Kitchen(m), out=lambda: M.Out(m, random.Random(4)), bed0=lambda: M.Cot(m, 0), bed1=lambda: M.Cot(m, 1), her=lambda: M.Ela(m), foot=lambda: M.clawfoot(None, 1, m, "el_top"),
        bia=lambda: M.bia(m), hat=lambda: M.partyhat(m, need_(st, "bia").h.head), sleep=lambda: M.Sleeper(m), boy=lambda: M.Boy(m), mom=lambda: _mom(m), right=lambda: M.myarm(m, "rt_", 1), left=lambda: M.myarm(m, "lf_", -1),
        plate=lambda: M.plate(m, None, (*P, TT)), slice0=lambda: M.wedge(m, None, (0, 0, 0)), slice1=lambda: M.wedge(m, None, (0, 0, 0), bite=0.36), slice2=lambda: M.wedge(m, None, (0, 0, 0), bite=0.66), left_=lambda: _leftover(m), fork=lambda: M.cutlery(m, "fork"), spoon=lambda: M.cutlery(m, "spoon"),
        lump=lambda: _lump(m), scoop=lambda: _scoop(m), bscoop=lambda: _scoop(m, True), rice=lambda: _pot(m, "rice"), beans=lambda: _pot(m, "beans"), belly=lambda: M.Belly(m), cake=lambda: M.birthday(m, None, (0, 0, 0)), flames=lambda: M.Flames(m), bunt=lambda: M.bunting(m), smoke=lambda: M.E.Puffs("te_smoke", 9, True),
        blanket=lambda: M.Holes(m), glow=lambda: _glow(m), trail=lambda: _trail(m), feast=lambda: _feast(m), bun0=lambda: M.bread(m, None, 0), bun1=lambda: M.bread(m, None, 1), bun2=lambda: M.bread(m, None, 2), ban=lambda: M.bananas(m, None, (0, 0, 0), 1), dust=lambda: M.E.Specks("te_dust", 260, _dusty(m), 0.0034, 5, 0.8),
        moon=lambda: M.CN.Moon(m), stars=lambda: M.CN.stars(5, 900), lids=lambda: M.PA.Lids(m), empt=lambda: _empties(m))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in st.area:
        q.visible_glossy = False
    st.says = dict(mom=BI.words(EP["slug"], ("a2",)))
    st.hero = V3((0, 0, 1.0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 40
    calm()
    return sc


def need_(st, k):
    if k not in st.got:
        st.got[k] = st.make[k]()
    return st.got[k]


def _mom(m):
    import telhado as M
    import boskop as BK
    q = BK.Mama(dict(m, boyskin=m["te_bia"], nnail=m["te_nail"], knitm=m["te_bpr"], hairc=m["te_bhair"], iris=m["te_biris"], aprn=m["te_sheet"], jeans=m["te_blue"], work=m["te_bia"], steel=m["te_alu"], sock=m["te_bia"], ivory=m["te_plate"]))
    e = q.stir = M.H.empty("te_stir")                           # her wooden spoon
    M.lathe("te_stirh", [(0.0, -0.10), (0.0065, -0.098), (0.0055, 0.0), (0.0060, 0.16), (0.0, 0.165)], m["te_beam"], e, (0, 0, 0), 20)
    o = M.lathe("te_stirb", [(0.0, -0.036), (0.012, -0.032), (0.023, -0.012), (0.026, 0.008), (0.020, 0.026), (0.009, 0.034), (0.0, 0.036)], m["te_beam"], e, (0, 0, 0), 32)
    o.scale, o.location = (1.0, 0.34, 1.0), (0, 0, 0.185)
    return q


class _Curl:
    """Stands in for a hand when only the grip is asked for."""

    def set(self, *a):
        pass


def _dusty(m):
    """Clay dust that catches what little light there is."""
    import telhado as M
    q = m["te_dusty"] = M.V.emit("te_dusty", (0.62, 0.58, 0.55), 0.62)[0]
    return q


def _leftover(m):
    """What is left on a plate: crumbs and a smear of icing."""
    import telhado as M
    e = M.H.empty("te_left")
    r = random.Random(6)
    sp = []
    for _ in range(46):
        a, d = r.uniform(0, 6.3), 0.075 * math.sqrt(r.random())
        sp.append((d * math.cos(a), d * math.sin(a) + 0.01, 0.0078, r.uniform(0.0012, 0.0042) if r.random() < 0.85 else 0.0065))
    M.crumbs(m, e, sp, 4)
    vs, fs, n = [(0, 0.0, 0.0080)], [], 40
    for i in range(n):
        a = 2 * math.pi * i / n
        q = 0.030 * (1 + 0.35 * math.sin(3 * a) + 0.22 * math.sin(5 * a + 1))
        vs.append((0.02 + q * 1.5 * math.cos(a), 0.012 + q * 0.7 * math.sin(a), 0.0068))
        fs.append((0, 1 + i, 1 + (i + 1) % n))
    M.E.solid("te_leftm", vs, fs, m["te_ice"], e, True)
    return e


def _lump(m):
    import telhado as M
    e = M.H.empty("te_lump")
    M.crumbs(m, e, [(0, 0, 0, 0.018), (0.012, 0.006, 0.004, 0.011), (-0.010, 0.004, 0.002, 0.010)], 8)
    M.crumbs(m, e, [(0.002, -0.004, 0.013, 0.012)], 9, "te_ice")
    return e


def _scoop(m, beans=False):
    import telhado as M
    e = M.H.empty("te_scoop")
    if beans:
        M.grains("te_scb", m["te_bean"], e, 0.017, 0.004, 26, 0.0050, 1.45, 6, 0.006, m["te_broth"])
    else:
        M.grains("te_scr", m["te_rice"], e, 0.018, 0.006, 190, 0.0021, 2.6, 5, 0.010)
    return e


def _pot(m, kind):
    import telhado as M
    e = M.H.empty("te_p_" + kind)
    p = M.pot(m, e, (0, 0, 0), 0.118, 0.095, key="te_alu" if kind == "rice" else "te_black")
    if kind == "rice":
        M.grains("te_rg", m["te_rice"], p, 0.112, 0.078, 2300, 0.0022, 2.6, 3)
    else:
        M.grains("te_bg", m["te_bean"], p, 0.112, 0.074, 420, 0.0050, 1.45, 4, 0.003, m["te_broth"])
    return e


def _glow(m):
    """The morning behind the blanket."""
    import telhado as M
    mt, k = M.V.emit("te_morn", (1.0, 0.80, 0.48), 5.0)
    o = M.E.solid("te_morno", [(-0.30, 0, -0.07), (0.30, 0, -0.07), (0.30, 0, 0.07), (-0.30, 0, 0.07)], [(0, 1, 2, 3)], mt, None, False)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o


def _trail(m):
    """Crumbs from the plate over the edge of the table to my sister's door, and one small hand on the wall."""
    import telhado as M
    e = M.H.empty("te_trail")
    r = random.Random(12)
    P = [(2.22, -0.15), (2.00, -0.20), (1.80, -0.22), (1.67, -0.24), (1.45, -0.45), (1.15, -0.62), (0.80, -0.80), (0.45, -0.90), (0.10, -0.92), (-0.30, -0.80), (-0.90, -0.10)]
    sp = []
    for i in range(210):
        u = r.random() * (len(P) - 1.001)
        k = int(u)
        x, y = (P[k][j] + (P[k + 1][j] - P[k][j]) * (u - k) + r.gauss(0, 0.030) for j in (0, 1))
        s = r.choice((0.003, 0.004, 0.005, 0.0055, 0.009, 0.012))
        sp.append((x, y, TT if x > 1.665 else 0.0, s * (1.0 if x > 1.665 else 1.5)))
    M.crumbs(m, e, sp, 7)
    h = M.handprint(m, e)
    h.matrix_local = M.tr((M.X2 + 0.0665, -0.375, 0.86)) @ M.rot(math.pi / 2, 4, "Z") @ M.rot(0.22, 4, "Y")
    h = M.handprint(m, e, 3)
    h.matrix_local = M.tr((M.X2 + 0.0885, -0.495, 0.70)) @ M.rot(math.pi / 2, 4, "Z") @ M.rot(-0.5, 4, "Y") @ M.Matrix.Scale(0.9, 4)
    return e


def _feast(m):
    """Everything we have."""
    import telhado as M
    e = M.H.empty("te_feast")
    z = TT
    _pot(m, "rice").parent, q = e, None
    e.children[-1].location = (1.99, -0.05, z)
    q = _pot(m, "beans")
    q.parent, q.location = e, (2.60, 0.13, z)
    b = M.bananas(m, e, (2.29, -0.13, z), 5, 0.3)
    b.rotation_euler = (0, 0, 2.6)
    for i, (x, y, a) in enumerate(((2.17, 0.17, 0.7), (2.74, -0.12, -0.5), (2.82, -0.04, 0.3))):
        w = M.bread(m, e, 0, i + 2)
        w.matrix_local = M.tr((x, y, z)) @ M.rot(a, 4, "Z")
    vs = [(0, 0, 0), (0.15, 0.02, 0), (0.14, 0.09, 0), (0, 0, 0.055), (0.15, 0.02, 0.055), (0.14, 0.09, 0.055)]
    c = M.E.solid("te_chs", vs, [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], m["te_cheese"], e, False)
    c.location, c.rotation_euler = (2.33, 0.17, z + 0.004), (0, 0, 0.5)
    M.lathe("te_milkg", [(0.0, 0.004), (0.028, 0.004), (0.033, 0.112), (0.034, 0.113), (0.030, 0.0), (0.0, 0.0)], m["glass_"], e, (2.52, -0.05, z), 40, False)
    M.lathe("te_milk", [(0.0, 0.0055), (0.0265, 0.0055), (0.0305, 0.078), (0.0, 0.079)], m["te_milk"], e, (2.52, -0.05, z), 40)
    for i, (x, y) in enumerate(((2.84, 0.30), (2.77, 0.34), (2.84, 0.38), (1.80, 0.33), (1.78, -0.06))):
        M.lathe("te_orng", [(0.0, 0.002), (0.016, 0.004), (0.031, 0.018), (0.036, 0.036), (0.031, 0.054), (0.014, 0.068), (0.0, 0.069)], m["te_org"], e, (x, y, z), 32)
    j = M.H.empty("te_jamj", e, (2.10, 0.36, z))
    M.lathe("te_jamg", [(0.0, 0.0), (0.036, 0.002), (0.038, 0.070), (0.030, 0.082), (0.030, 0.086), (0.0, 0.086)], m["te_jam"], j, (0, 0, 0), 40)
    M.lathe("te_jaml", [(0.0, 0.0), (0.033, 0.0), (0.034, 0.012), (0.0, 0.014)], m["te_plate"], j, (0.062, 0.02, 0), 40)
    r = random.Random(9)
    M.crumbs(m, e, [(2.30 + r.gauss(0, 0.24), -0.10 + r.gauss(0, 0.13), z, r.choice((0.002, 0.003, 0.004))) for _ in range(130)], 5, "te_soft")
    return e


def _empties(m):
    """The table afterwards: an empty pot, an empty plate, a spoon."""
    import telhado as M
    e = M.H.empty("te_empt")
    M.pot(m, e, (2.02, 0.16, TT), 0.118, 0.095), M.pot(m, e, (2.58, 0.18, TT), 0.118, 0.095, key="te_black")
    for i in range(3):
        M.plate(m, e, (2.30, 0.17, TT + 0.0085 * i), 0.125)
    q = M.plate(m, e, (2.30, -0.12, TT))
    w = _leftover(m)
    w.parent = q
    r = random.Random(3)
    M.crumbs(m, e, [(2.30 + r.gauss(0, 0.22), -0.12 + r.gauss(0, 0.12), TT, r.choice((0.002, 0.003, 0.0045))) for _ in range(90)], 5, "te_soft")
    return e


def calm():
    import bpy
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


WARM, PALE, BLUE, GOLD, TEAL = (1.0, 0.80, 0.56), (0.88, 0.94, 1.0), (0.45, 0.66, 1.0), (1.0, 0.70, 0.38), (0.36, 0.68, 0.92)


def animate(st, f):
    import bpy
    import birch as BI
    import numpy as np
    import telhado as M
    from mathutils import Matrix, Vector as V3
    T, t, m = st.T, f["t"], st.m
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = f["cam"].translation.copy()
    c3 = f["cam"].to_3x3()
    L = lambda x, y, z: f["cam"] @ V3((x, y, z))    # noqa: E731
    Dv = lambda x, y, z: c3 @ V3((x, y, z))    # noqa: E731
    at = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.9) - 2.1) / 0.10)    # noqa: E731
    fam = lambda q: [o for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    gone = lambda q: M.show(fam(q), False)    # noqa: E731
    off_ = lambda q: q.set(False)    # noqa: E731
    nil = lambda q: q.set()    # noqa: E731
    away = dict(house=off_, roof=off_, kit=off_, out=off_, bed0=off_, bed1=off_, her=lambda q: q.hide(), foot=lambda q: gone(q[0]), bia=lambda q: M.show(q.objs(), False), hat=gone, sleep=lambda q: q.hide(), boy=lambda q: q.lie(False), mom=lambda q: (q.hide(), gone(q.stir)),
                right=lambda q: q.place(), left=lambda q: q.place(), plate=gone, left_=gone, cake=lambda q: gone(q[0]), flames=nil, bunt=gone, smoke=lambda q: q.hide(), blanket=nil, glow=lambda q: M.show([q], False), belly=nil,
                dust=lambda q: q.set(None), moon=lambda q: q.set((0, 0, 0)), stars=lambda q: M.show([q], False), lids=nil)
    for k, q in st.got.items():
        away.get(k, gone)(q)

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            away.get(k, gone)(st.got[k])
            calm()
        if k in ("bia", "mom"):                                 # their hands start every frame from the same place
            for h_ in st.got[k].g.hands:
                h_.set((0.16, 0.20, 0.26, 0.32), 0.20)
        return st.got[k]

    def put(k, M_, sc=None):
        q = need(k)
        q.matrix_world = M_ if sc is None else M_ @ Matrix.Scale(sc, 4)
        M.show(fam(q), True)
        return q
    for a in st.area:
        a.data.energy = 0
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731
    mix = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b))    # noqa: E731
    st.melt(0.0)

    def light(sun, d, col, amb, exp, lo, hi, mist=(0.04, 0.07, 0.12), soft=0.012):
        st.sky(lo, hi, 1.0), BI.mist(mist)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = sun, col, soft
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, st.sc.view_settings.exposure = amb, exp

    def night(exp=0.60, e=7.0, amb=0.35, d=None):
        light(e, d or M.MOON, (0.50, 0.70, 1.0), amb, exp, (0.050, 0.090, 0.170), (0.010, 0.020, 0.055))

    def inside(lamp=0.0, front=True, sway=0.0, table=0.35, **k):
        """The three rooms and the roof over them. k goes to Roof.light."""
        need("house").set(True, front), need("roof").set(True, front, True), need("kit").set(True, lamp, cam, sway, table)
        need("roof").light(cam, t, **k)

    def trickle(K, y0=0.42, still=0.10):
        """Every step shakes a little dust out of the tiles under it. K: her footfalls."""
        r = np.random.default_rng(12)
        P = np.full((260, 3), (0.0, 0.0, -300.0))
        now = [(a, x, i) for i, (a, x) in enumerate(K) if a + 0.10 < t < a + 1.35][-5:]
        for a, x, i in now:
            n, j = 52, (i % 5) * 52
            rr = np.random.default_rng(40 + i)
            y = y0 + (0.07 if i % 2 else -0.07)
            b = rr.random(n) ** 1.6 * 0.34
            v = np.maximum(0, t - a - 0.10 - b)
            q = np.stack([x + rr.normal(size=n) * 0.040 + 0.05 * v * rr.normal(size=n), y + rr.normal(size=n) * 0.045 + 0.05 * v * rr.normal(size=n), M.under(y) - 0.03 - 1.05 * v ** 1.7 * rr.uniform(0.55, 1.1, n)], 1)
            q[v <= 0] = (0, 0, -300)
            P[j:j + n] = q
        need("dust").set(P, 0.0)

    def onroof(x, d, feet, bow=0.30, **k):
        """She on the ridge at x, looking along d (+1 or -1)."""
        return need("her").pose(at(x, 0.0, d * PI / 2, RZ), feet, bow, t=t, **k)

    def tool(q, tip, A, k=1.0):
        """A fork or spoon with its working end at tip and its handle along -A."""
        A = V3(A).normalized()
        Q_ = A.to_track_quat("Y", "Z").to_matrix().to_4x4()
        q.matrix_world = tr(V3(tip) - A * 0.100) @ Q_
        M.show(fam(q), True)
        return V3(tip) - A * 0.150                               # where the hand holds it

    def eats(h, H_, A, sh, hint=(0.7, -0.5, 0.1), L_=0.27, up=(0, 0, 1)):
        """My right hand round the handle at H_; A the way the handle points to the food."""
        A = V3(A).normalized()
        F_ = (V3(Dv(-0.62, 0.46, -0.30)) + A * 0.25).normalized()
        n_ = Dv(-0.30, -0.42, -0.86)
        n_ = (n_ - F_ * n_.dot(F_)).normalized()
        h.set((0.60, 0.72, 0.92, 1.05), 0.55)
        h.place(G(V3(H_) - F_ * 0.072 - n_ * 0.030, F_, n_), sh, hint, L_)
    hero, wide = V3((2.30, 0.0, 0.85)), 1.0
    PL = V3((2.30, -0.14, TT))                                  # the plate on the table

    # ------------------------------------------------------------ the last slice, my sister, my mother
    if w in ("hook", "mom", "cant"):
        night(0.30)
        inside(1.0)
        pull = 0.13 * ease(t, 0.62, 1.55) if w == "hook" else 0.13
        p = PL + V3((0, 0.055 - pull, 0))
        put("plate", tr(p))
        b = need("bia")
        if w != "mom":
            if w == "hook":
                put("slice0", tr(p + V3((0, -0.062, 0.0085))) @ rot(0.10, 4, "Z"))
            else:
                put("left_", tr(p))
            sad = 0.0 if w == "hook" else 1.0
            M.show(b.objs(), True)
            b.stand(2.30, 0.665 - 0.02 * ease(t, 0.7, 1.4) * (w == "hook"), 0.0, -0.035 + 0.006 * S(1.6 * t), 0.16 + 0.05 * sad, 0.0, 0.06 * S(0.8 * t) + 0.10 * sad,
                    face=dict(nod=0.10 + 0.05 * sad, gaze=(0, -26 + 8 * sad), lids=(0.92 - 0.16 * sad) * (1 - blink(0.3)), smile=0.10 * (1 - sad) - 0.55 * sad, jaw=0.05 * (1 - sad)))
        else:
            M.show(b.objs(), True)
            b.stand(2.62, 0.68, 0.35, -0.02, 0.05, face=dict(nod=0.0, gaze=(10, 6), lids=0.9, smile=0.0))
        q = need("mom")
        turn = PI if w == "hook" else PI * (1 - 0.905 * ease(t, T("leave") - 0.10, T("leave") + 0.55)) if w == "mom" else PI
        jw = BI.talk(st.says["mom"], t) if w == "mom" else 0.0
        MM, hands = at(1.84, 1.02, turn), (None, None)
        if w == "mom":                                          # the wooden spoon says it, too
            up = ease(t, T("leave") - 0.05, T("leave") + 0.55)
            wag = 0.16 * S(11 * (t - T("sister"))) * ease(t, T("sister") - 0.25, T("sister")) * (1 - ease(t, T("a2_e") - 0.15, T("a2_e") + 0.15))
            Gp = V3((-0.215, -0.330 - 0.03 * up, 1.03 + 0.17 * up))
            A_ = V3((0.16 + wag, -0.42 - 0.10 * up, 0.86)).normalized()
            pose_ = M.GO.clench(_Curl(), MM @ Gp, MM.to_3x3() @ A_, MM.to_3x3() @ V3((0.55, -0.60, -0.10)), 1)
            hands = (pose_, None)
            q.stir.matrix_world = tr(MM @ Gp) @ (MM.to_3x3() @ A_).to_track_quat("Z", "Y").to_matrix().to_4x4()
            M.show(fam(q.stir), True)
        q.pose(MM, dict(yaw=0.10 * S(0.9 * t) if w != "mom" else 0.02, nod=0.10 if w != "mom" else 0.03 + 0.04 * S(5 * t) * jw, lids=0.95 * (1 - blink(1.1)), smile=0.46, jaw=jw), hands=hands, hint=(0.75, 0.25, -0.70))
        q.g.hands[0].set((1.02, 1.05, 1.08, 1.12), 0.85) if w == "mom" else None
        h = need("right")
        if w == "hook":                                         # three fingers on the rim, and it slides to me
            k = ease(t, 0.05, 0.55)
            c = p + V3((0.118, -0.030, 0.026))
            F_, n_ = V3((-0.70, 0.62, -0.36)).normalized(), V3((-0.25, 0.20, -0.95))
            n_ = (n_ - F_ * n_.dot(F_)).normalized()
            h.set((0.42, 0.46, 0.52, 0.60), 0.30)
            h.place(G(c - F_ * 0.112 - n_ * 0.030 + V3((0.10, -0.16, 0.07)) * (1 - k), F_, n_), L(0.24, -0.46, -0.05), Dv(0.8, -0.5, 0.1), 0.25)
            hero, wide = p + V3((0, 0.02, 0.06)), 1.2
        elif w == "cant":                                       # the fork goes down on the empty plate
            k = ease(t, t0 + 0.15, t0 + 0.55)
            tip = p + V3((-0.012, 0.050, 0.030 + 0.10 * (1 - k)))
            A = V3((-0.62, 0.70, -0.30 * (1 - 0.6 * k)))
            H_ = tool(need("fork"), tip, A)
            back = ease(t, t0 + 0.75, t0 + 1.20)
            eats(h, H_ + V3((0.10, -0.14, 0.05)) * back, A, L(0.24, -0.46, -0.05), Dv(0.8, -0.5, 0.1), 0.25)
            hero, wide = V3((2.30, 0.56, 0.95)), 1.0
        else:
            hero, wide = V3((1.84, 0.94, 1.48)), 1.4
        F(0, (1.45, -0.95, 1.75), (2.25, 0.6, 1.0), 0.6, 6.0, WARM)
        F(1, (1.2, 0.0, 1.9), (1.85, 1.1, 1.45), 0.6, 9.0 if w == "mom" else 5.0, WARM)

    # ------------------------------------------------------------ click, click, click
    elif w in ("listen", "stops"):
        night(0.72)
        if w == "listen":
            K = [(t0 - 0.2, -6.9), (T("listen") + 0.62, -6.25), (T("listen") + 1.12, -5.70), (T("listen") + 1.62, -5.15), (T("listen") + 2.12, -4.60)]
        else:
            K = [(t0 - 0.2, -2.70), (t0 + 0.10, -3.15), (t0 + 0.52, -3.65), (t0 + 0.94, -4.15), (T("mybed") - 0.02, -4.65), (T("mybed") + 0.46, -5.02)]
        x = walk(t, K)
        inside(0.0, her=x, w=0.62, shaft=0.070, k=6.0)
        need("bed0").set(True, 1.0, 1.64)
        F(0, (x if False else -4.6, -0.9, 0.9), (-4.7, 0.7, 3.0), 1.5, 24, BLUE)
        F(1, (-4.2, -1.2, 1.6), (-3.2, 1.4, 1.2), 1.0, 5, BLUE)
        if not (w == "stops" and t > T("mybed") + 0.44):
            trickle(K, 0.55 if w == "listen" else 0.75)
        else:
            d = t - T("mybed") - 0.44
            q = need("dust")
            r = np.random.default_rng(4)
            n = 260
            a = r.random(n) * 0.55
            v = np.maximum(0, d - a)
            P = np.stack([-5.0 + r.normal(size=n) * 0.13 + 0.05 * v * r.normal(size=n), 0.92 + r.normal(size=n) * 0.10 + 0.05 * v * r.normal(size=n), 2.92 - 0.02 * r.random(n) - 1.35 * v ** 1.6 * r.uniform(0.6, 1.1, n)], 1)
            P[d < a] = (0, 0, -300)
            q.set(P, 0.0)
        hero, wide = V3((-4.8, 0.9, 2.85)), 2.0

    # ------------------------------------------------------------ on our roof
    elif w == "roof":
        light(3.0, M.MOON, (0.50, 0.70, 1.0), 1.15, 0.72, (0.075, 0.130, 0.225), (0.012, 0.024, 0.062))
        need("house").set(True), need("roof").set(True, True, False), need("out").set(True)
        K = [(t0 - 0.35, -3.55), (t0 + 0.15, -3.15), (t0 + 0.75, -2.70), (t0 + 1.35, -2.25), (t0 + 1.95, -1.80), (t0 + 2.55, -1.35), (t0 + 3.15, -0.90)]
        x, ft = steps(t, K, 1)
        onroof(x, 1, ft, 0.34, wind=(0.15, 0.55 + 0.2 * S(1.3 * t)), hem=0.40)
        need("moon").set(cam, V3((x + 0.30, 0.0, 4.95)) - cam, 0.092, 0.26)
        M.show([need("stars")], True)
        need("stars").location = cam
        F(0, (x + 1.2, 5.0, 4.6), (x, 0, 4.4), 1.5, 16, BLUE)
        hero, wide = V3((x, 0, 4.4)), 3.0

    # ------------------------------------------------------------ her nails
    elif w == "claws":
        light(3.0, (-0.45, -0.50, -0.74), (0.55, 0.74, 1.0), 1.1, 0.70, (0.060, 0.105, 0.190), (0.012, 0.024, 0.062))
        need("house").set(True), need("roof").set(True, True, False), need("out").set(True)
        K = [(t0 - 0.5, -2.62), (t0 + 0.02, -2.30), (t0 + 0.72, -1.98), (t0 + 1.42, -1.66), (t0 + 2.12, -1.36)]
        x, ft = steps(t, K, 1, 0.052, 0.075)
        onroof(x, 1, ft, 0.30, wind=(0.0, 0.25 * S(1.6 * t)), hem=0.44)
        F(0, (-0.5, 1.0, RZ + 0.7), (-1.7, 0, RZ + 0.1), 0.6, 9.0, PALE)
        F(1, (-2.2, -1.2, RZ + 0.6), (-1.7, 0, RZ + 0.1), 0.5, 9.0, TEAL)
        hero, wide = V3((max(-1.75, x + 0.15), 0, RZ + 0.06)), 1.3

    # ------------------------------------------------------------ the whole house, cut open
    elif w == "doll":
        light(6.0, M.MOON, (0.50, 0.70, 1.0), 0.55, 0.62, (0.075, 0.135, 0.235), (0.014, 0.028, 0.070))
        a0 = T("walks") - 0.15
        K = [(a0 - 0.6, -0.75), (a0, -1.20), (a0 + 0.36, -1.65), (a0 + 0.72, -2.10), (a0 + 1.08, -2.55), (a0 + 1.44, -3.00), (a0 + 1.80, -3.45), (a0 + 2.16, -3.90), (a0 + 2.52, -4.35), (a0 + 2.94, -4.72), (a0 + 3.30, -4.72)]
        x, ft = steps(t, K, -1)
        lo = ease(t, T("fullest") - 0.05, T("fullest") + 0.75)
        inside(0.0, front=False, her=x, w=0.42, shaft=0.085)
        need("out").set(True)
        onroof(x, -1, ft, 0.30 + 0.20 * lo, wind=(0.0, 0.2))
        need("bed0").set(True, 1.0, 1.66, S(1.5 * t), belly=1.0), need("bed1").set(True, 0.9, 1.66, S(1.7 * t))
        need("boy").lie(True, 0.0), need("sleep").lie(0.3, 0.2, 0.0, 0.0, False)
        M.show([need("stars")], True)
        need("stars").location = cam
        F(0, (-1.4, -3.4, 2.2), (-1.4, 1.5, 0.9), 2.2, 26, BLUE), F(1, (-4.6, -3.4, 2.2), (-4.6, 1.5, 0.9), 2.2, 30, BLUE), F(2, (x - 0.6, -3.2, 5.2), (x, 0, 4.4), 1.5, 34, PALE)
        hero, wide = V3((x, 0.4, 2.6)), 4.0

    # ------------------------------------------------------------ she is standing on me
    elif w in ("wake", "above", "wide"):
        k = ease(t, T("sun") - 0.25, T("sun") + 1.45) if w == "wide" else 0.0          # the morning
        night(0.62)
        if k > 0:
            light(7.0, M.MOON, mix((0.50, 0.70, 1.0), (1.0, 0.72, 0.40), k), 0.35 + 0.45 * k, 0.62 - 0.10 * k, mix((0.050, 0.090, 0.170), (0.62, 0.50, 0.34), k), mix((0.010, 0.020, 0.055), (0.24, 0.32, 0.44), k))
        inside(0.0, front=True, her=-5.15 if k < 0.5 else None, w=0.44 * (1 - k), sun=k, foot=None, dust=1.0 + 1.0 * k)
        FX = -5.12                                              # her heels; her nails reach to my collar
        br = 0.25 * S(1.5 * t)
        need("bed0").set(True, 1.0, 1.64, br, feet=((-0.075, 1.27, 0.060 * (1 - k)), (0.085, 1.31, 0.060 * (1 - k))))
        cz = need("bed0").surf(0.075, 1.29)[2]
        if k < 0.995:
            st.melt(k)
            hr = need("her")
            st.hw = getattr(st, "hw", None) if getattr(st, "hw", None) is not None else hr.hw.copy()
            hr.hw = st.hw * max(0.02, 1 - 1.5 * k)              # her hair thins out
            sway = 0.012 * S(0.9 * t)
            tilt = 0.10 * ease(t, T("talk") - 0.1, T("talk") + 1.2) if w != "wake" else 0.0
            need("her").pose(at(FX, 1.335, -PI / 2, float(cz) - 0.006), ((-0.080, 0.02, 0, 0), (0.080, -0.02, 0, 0)), 0.30 + (0.12 if w == "above" else 0.0) + 0.3 * tilt, sway=sway + tilt * 0.4, t=t, hem=0.42, top=1.56, hair=k < 0.62)
        if w == "wide":
            need("boy").lie(True, 0.95 * (1 - blink(0.4)), 0.10, (0, 8))
            F(0, (-3.6, -0.7, 1.9), (-5.0, 1.3, 1.2), 1.1, 14 + 8 * k, mix(BLUE, GOLD, k)), F(1, (-5.9, -1.3, 1.6), (-5.0, 1.3, 1.6), 0.9, 7, mix(TEAL, WARM, k)), F(2, (-4.6, -0.6, 1.0), (-4.7, 0.8, 3.0), 1.4, 14, mix(BLUE, GOLD, k))
            hero, wide = V3((-5.2, 1.3, 1.3)), 2.4
        else:
            for nm, s, sx in (("right", 1, -0.215), ("left", -1, 0.215)):      # my hands lie on the blanket and do not obey
                c = need("bed0").surf(sx * 1.0, 1.02, 0.012)
                P = need("bed0").X @ V3((float(c[0]), 1.02, float(c[2])))
                tw = 0.05 * abs(S(19 * t)) * ease(t, T("move") - 0.35, T("move")) * (1 - ease(t, T("move") + 0.5, T("move") + 0.9)) if s > 0 else 0.0
                h = need(nm)
                h.set((0.22 - tw, 0.26 - 2 * tw, 0.30, 0.36), 0.12)
                Fd = V3((0.985, 0.10 * s, -0.02))
                h.place(G(P - Fd * 0.09 + V3((0, 0, 0.020)), Fd, (0, 0, -1)), P - Fd * 0.52 + V3((-0.02, -0.05 * s, 0.03)), (0, -0.6 * s, 0.5), 0.24)
            if w == "wake":
                a = T("wake")
                z = 1 - 0.55 * ease(t, a - 0.20, a + 0.06) + 0.40 * ease(t, a + 0.16, a + 0.34) - 0.85 * ease(t, a + 0.42, a + 0.72)
                for e in (0.55, 1.05):
                    z = max(z, ease(t, T("move") + e - 1.85, T("move") + e - 1.75) * (1 - ease(t, T("move") + e - 1.68, T("move") + e - 1.55)))
                need("lids").set(f["cam"], max(0.0, min(1.0, z)))
                g = ease(t, T("because") - 0.05, T("standing"))
                F(0, (-5.6, 0.55, 1.35), (-5.28, 1.33, 0.80), 0.35, 0.4 + 2.6 * g, PALE), F(1, (-4.4, 0.2, 1.3), (-5.0, 1.3, 1.0), 0.6, 1.5 + 5.0 * g, TEAL), F(2, (-4.6, -0.6, 0.9), (-4.7, 0.7, 3.0), 1.4, 20, BLUE)
                hero, wide = (V3((-5.32, 1.33, 0.82)) if g > 0.35 else V3((-4.8, 1.3, 2.6))), 1.8
            else:
                F(0, (-5.75, 0.45, 1.4), (-5.25, 1.33, 1.9), 0.5, 6.0, TEAL), F(1, (-4.3, 0.5, 2.0), (-5.15, 1.3, 2.0), 0.7, 24.0, BLUE), F(3, (-5.3, 1.75, 2.35), (-5.17, 1.33, 1.9), 0.5, 10.0, PALE), F(2, (-4.4, -0.6, 0.9), (-4.6, 0.7, 3.0), 1.4, 18, BLUE)
                hero, wide = V3((-5.25, 1.33, 1.9)), 1.6

    # ------------------------------------------------------------ her birthday
    elif w == "party":
        blow = ease(t, T("birthday") - 0.05, T("birthday") + 0.35)
        out = ease(t, T("birthday") + 0.42, T("birthday") + 0.66)
        night(0.34)
        inside(0.16)
        cp = V3((2.30, 0.03, TT + 0.002))
        q, wk = need("cake")
        q.matrix_world = tr(cp)
        M.show(fam(q), True)
        if out < 1:
            need("flames").set([cp + v for v in wk], t, cam, 1 - out, 3.4, lean=0.75 * blow * (1 - 0.3 * out))
        else:
            d = t - T("birthday") - 0.6
            s_ = need("smoke")
            for i, v in enumerate(wk):
                z = 0.10 * d + 0.02
                s_.set(i, tuple(cp + v + V3((0.012 * S(3 * d + i), -0.02 * d, z))), cam, 0.012 + 0.05 * d, 0.20 * max(0, 1 - d / 1.1), (0.60, 0.55, 0.50), 0.35)
        M.show(fam(need("bunt")), True)
        b = need("bia")
        M.show(b.objs(), True)
        b.stand(2.30, 0.62 - 0.045 * blow * (1 - out), 0.0, 0.015 + 0.010 * abs(S(5.2 * t)) * (1 - blow), 0.10 + 0.10 * blow * (1 - out), 0.0, 0.07 * S(2.6 * t) * (1 - blow),
                face=dict(nod=0.02 + 0.10 * blow * (1 - out), gaze=(0, -14 * blow * (1 - out)), lids=0.95 * (1 - blink(1.6)) * (1 - 0.35 * blow * (1 - out)), smile=0.95 * (1 - blow) + 0.95 * out - 0.35 * blow * (1 - out), jaw=0.42 * (1 - blow) + 0.10 * blow * (1 - out) + 0.45 * out))
        M.show(fam(need("hat")), True)
        F(0, (1.5, -0.9, 1.8), (2.3, 0.6, 1.05), 0.6, 4.6, WARM), F(1, (3.2, 0.2, 1.9), (2.3, 1.8, 1.7), 0.8, 8.0, GOLD)
        hero, wide = V3((2.30, 0.50, 1.04)), 1.6

    # ------------------------------------------------------------ ten little holes
    elif w == "holes":
        light(0.0, M.MOON, (1.0, 0.74, 0.44), 0.95, 0.22, (0.70, 0.60, 0.42), (0.30, 0.42, 0.55))
        inside(0.0, sun=1.0, k=4.0, shaft=0.05)
        need("bed1").set(True, 0.0, 1.30)
        dn = 0.205 * ease(t, T("holes") + 0.95, T("holes") + 1.45)
        X_, Y_, Z_ = -1.30, 0.02, 1.205 - dn
        bl = need("blanket")
        bl.set(tr((X_, Y_, Z_)), t)
        gl = need("glow")
        gl.matrix_world = tr((X_, Y_ + 0.050, Z_ - 0.335))
        M.show([gl], True)
        b = need("bia")
        M.show(b.objs(), True)
        M.show(fam(need("hat")), True)
        pk = 0.0
        ho_ = bl.at(6, t)                                        # my sister's finger comes through one of them
        wob = 0.10 * S(11 * t) * pk
        Fp = V3((0.05 + wob, -0.995, 0.10)).normalized()
        pw = ho_ + V3((0.010 + 0.06 * wob, 0.069 + 0.080 * (1 - pk), -0.005))
        top = lambda x: V3((X_ + x, Y_ + float(bl.wave(np.array(x), np.array(0.0), t)), Z_))    # noqa: E731
        p1 = top(-0.17)
        g1 = G(p1 + V3((0.0, 0.040, -0.052)), (0.05, -0.42, 0.91), (0.0, -0.91, -0.42))
        b.stand(X_, 0.215, 0.0, 0.12, 0.0, 0.0, 0.0, hands=(g1, G(pw, Fp, (0.0, -0.1, -1.0))) if pk > 0.01 else (g1, None), face=dict(nod=0.04, gaze=(0, -3), lids=0.95 * (1 - blink(2.0)), smile=0.6))
        b.g.hands[1].set((0.04, 0.95, 1.0, 1.05), 0.85) if pk > 0.01 else None
        b.g.hands[0].set((0.95, 1.0, 1.02, 1.05), 0.4)
        F(0, (-0.8, -1.3, 1.7), (-1.3, 0, 1.0), 0.8, 10, WARM), F(1, (-2.0, 1.0, 1.9), (-1.3, 0.2, 1.1), 0.6, 12, GOLD)
        hero, wide = V3((X_, -0.01, Z_ - 0.3)), 1.4

    # ------------------------------------------------------------ and the cold rice, and the beans
    elif w in ("last", "rice", "beans"):
        night(0.26)
        inside(1.0)
        h, sh = need("right"), L(0.26, -0.56, -0.16)
        if w == "last":
            p = PL + V3((0, 0.05, 0))
            put("plate", tr(p))
            a1, a2, a3 = T("now") + 0.42, T("now") + 1.30, T("now") + 2.18            # three forkfuls
            n = (t > a1) + (t > a2) + (t > a3)
            if n < 3:
                put(f"slice{n}", tr(p + V3((0, -0.062, 0.0085))) @ rot(0.10, 4, "Z"))
            if n:
                put("left_", tr(p + V3((0, -0.02, 0.0))))
            i = min(2, int(t > a1 + 0.42) + int(t > a2 + 0.42))
            ta = (a1, a2, a3)[i]
            q = ease(t, ta - 0.36, ta) * (1 - ease(t, ta + 0.04, ta + 0.42))           # down to the cake, back to my mouth
            r_ = (0.030, 0.075, 0.115)[i]
            tip = (p + V3((0.0, -0.062 + r_, 0.050))) * q + (L(0.02, -0.33, -0.30)) * (1 - q)
            A = V3((-0.36, 0.62, -0.70)) * q + V3(Dv(-0.45, 0.80, 0.10)) * (1 - q)
            H_ = tool(need("fork"), tip, A)
            if ta < t < ta + 0.42:
                put("lump", tr(tip + V3((0, 0, 0.006))))
        else:
            pot_ = "rice" if w == "rice" else "beans"
            p = V3((2.30, -0.02, TT))
            put(pot_, tr(p))
            ta = T(w) + (0.02 if w == "rice" else 0.05)
            q = ease(t, ta - 0.36, ta) * (1 - ease(t, ta + 0.18, ta + 0.62))
            d = ease(t, ta, ta + 0.20)
            tip = (p + V3((0.01 - 0.035 * d, -0.035 + 0.050 * d, 0.082 + 0.028 * d))) * q + L(0.02, -0.33, -0.30) * (1 - q)
            A = V3((-0.30, 0.62, -0.72 + 0.62 * d)) * q + V3(Dv(-0.45, 0.80, 0.10)) * (1 - q)
            H_ = tool(need("spoon"), tip, A)
            if t > ta + 0.10:
                put("scoop" if w == "rice" else "bscoop", tr(V3(tip) - V3(A).normalized() * 0.022 + V3((0, 0, 0.0005))) @ V3(A).normalized().to_track_quat("Y", "Z").to_matrix().to_4x4())
        eats(h, H_, A, sh, Dv(0.8, -0.5, 0.1), 0.26)
        F(0, (1.6, -0.9, 1.7), (2.3, 0, TT), 0.6, 4.0, WARM)
        hero, wide = p + V3((0, 0, 0.05)), 1.6

    # ------------------------------------------------------------ every single night
    elif w == "every":
        night(0.26)
        inside(1.0)
        M.show(fam(need("empt")), True)
        pat = [T("every") + 0.55, T("every") + 0.95]
        hit = sum(math.exp(-((t - a) / 0.075) ** 2) for a in pat)
        jig = sum(0.05 * math.exp(-5 * (t - a)) * S(30 * (t - a)) for a in pat if t > a)
        bm = tr((2.30, -0.80, 0.63))
        need("belly").set(bm, 1.0 + jig)
        h = need("right")
        k = ease(t, T("every") + 0.02, T("every") + 0.40)
        bp = lambda a, z: bm @ V3(need("belly")._p(np.array(float(a)), float(z), 1.0 + jig).tolist())    # noqa: E731
        c = bp(0.30, 0.235)
        ex, ez = (bp(0.40, 0.235) - bp(0.20, 0.235)).normalized(), (bp(0.30, 0.255) - bp(0.30, 0.215)).normalized()
        out = ex.cross(ez).normalized()
        out = out if out.z > 0 else -out
        F_ = (-ex * 0.80 - ez * 0.60).normalized()
        up_ = 0.024 + 0.060 * (1 - min(1, hit)) * (pat[0] - 0.20 < t < pat[1] + 0.02) + 0.12 * (1 - k)
        h.set((0.20, 0.22, 0.26, 0.32), 0.20)
        h.place(G(c - F_ * 0.075 + out * up_ + V3((0.10, -0.02, 0.0)) * (1 - k), F_, -out), V3((2.60, -1.02, 1.10)), (0.9, -0.1, -0.2), 0.25)
        F(0, (1.7, -1.3, 1.8), (2.3, -0.6, 0.85), 0.6, 5.0, WARM)
        hero, wide = V3((2.30, -0.55, 0.86)), 1.6

    # ------------------------------------------------------------ the empty plate
    elif w in ("empty", "trail"):
        on = 1.0 if w == "trail" else ease(t, T("tonight") + 0.24, T("tonight") + 0.30) * (0.80 + 0.20 * ease(t, T("tonight") + 0.30, T("tonight") + 0.6))
        night(0.64 - 0.34 * on)
        inside(on, sway=0.02 * S(2.0 * (t - T("tonight"))) * on)
        put("plate", tr(PL)), put("left_", tr(PL))
        tool(need("fork"), PL + V3((0.145, 0.075, 0.006)), (0.12, 1.0, -0.03))
        M.show(fam(need("trail")), True)
        F(0, (1.5, -1.3, 1.7), (2.2, 0, 0.9), 0.8, 1.5 + 4.0 * on, mix(BLUE, WARM, on))
        if w == "trail":
            F(1, (1.3, -1.5, 1.9), (0.9, -0.6, 0.0), 0.7, 24.0, WARM), F(2, (-1.4, -1.2, 2.0), (-1.4, 1.2, 1.0), 1.2, 9.0, BLUE)
            need("bed1").set(True, 0.9, 1.38)
            hero, wide = V3((path(t, (t0, 1.86), (t0 + 0.8, 1.2), (t1, 0.3)), -0.5, 0.6)), 2.2
        else:
            hero, wide = PL + V3((0, 0, 0.02)), 1.5

    # ------------------------------------------------------------ oh, no
    elif w == "bia":
        night(0.50)
        inside(0.8)
        need("bed1").set(True, 1.0, 1.62, 0.8 * S(1.6 * t), belly=0.85)
        s_ = ease(t, T("bia") + 0.15, T("bia") + 0.75)
        need("sleep").lie(0.42 + 0.05 * s_, 0.30 + 0.30 * s_, 0.0, 0.05 * ease(t, T("bia") - 0.6, T("bia") - 0.3) * (1 - s_))
        F(0, (-1.2, 0.0, 1.85), (-2.35, 1.3, 0.8), 0.45, 9.0, GOLD), F(1, (-2.2, -0.2, 2.0), (-2.4, 1.4, 0.8), 0.7, 4.5, BLUE)
        hero, wide = V3((-2.44, 1.29, 0.83)), 1.3

    # ------------------------------------------------------------ past my room
    elif w == "past":
        night(0.66)
        K = [(t0 - 0.2, -4.95), (t0 + 0.12, -4.60), (t0 + 0.50, -4.15), (t0 + 0.88, -3.70), (t0 + 1.26, -3.25), (t0 + 1.64, -2.80), (t0 + 2.02, -2.35), (t0 + 2.40, -2.05)]
        x = walk(t, K)
        inside(0.18, her=x, w=0.72, shaft=0.066, k=7.0)
        need("bed1").set(True, 1.0, 1.62), need("sleep").lie(0.42, 0.8)
        trickle(K, 0.62)
        F(0, (-2.0, -1.2, 0.9), (-2.4, 0.7, 3.0), 1.6, 20, BLUE), F(1, (-4.8, -1.2, 1.0), (-4.8, 0.7, 3.0), 1.6, 20, BLUE), F(2, (-0.7, -1.4, 1.7), (-2.7, 0.9, 1.0), 0.6, 4, GOLD)
        hero, wide = V3((-2.9, 0.9, 2.6)), 2.4

    # ------------------------------------------------------------ everything
    elif w == "eat":
        night(0.26)
        inside(1.0)
        M.show(fam(need("feast")), True)
        r, l = need("right"), need("left")
        a1, a2 = T("kitchen") + 0.22, T("eating") + 0.10         # one bite, a second one
        E_ = T("everything")
        n = (t > a1) + (t > a2)
        mouth = L(0.045, -0.165, -0.235)
        rest = V3((2.45, -0.43, TT + 0.155))
        sh = lambda s: cam + V3((0.175 * s, -0.03, -0.275))    # noqa: E731
        q = max(ease(t, a1 - 0.34, a1 - 0.02) * (1 - ease(t, a1 + 0.12, a1 + 0.40)), ease(t, a2 - 0.36, a2 - 0.02) * (1 - ease(t, a2 + 0.12, a2 + 0.40)))
        q = max(q, ease(t, E_ + 0.45, E_ + 0.80))
        c = rest * (1 - q) + mouth * q
        A = (V3((-0.93, 0.22, 0.20)) * (1 - q) + V3(Dv(-0.62, 0.05, 0.62)) * q).normalized()       # its bitten end looks at my mouth
        put(f"bun{n}", tr(c) @ A.to_track_quat("Y", "Z").to_matrix().to_4x4() @ tr((0, 0.020, -0.021)))
        o_ = Dv(-0.30, 0.90, -0.10)
        F_ = (o_ - A * o_.dot(A)).normalized()
        n_ = Dv(-0.80, -0.25, 0.10)
        n_ = (n_ - F_ * n_.dot(F_)).normalized()
        r.set((0.62, 0.66, 0.70, 0.76), 0.55)
        r.place(G(c - F_ * 0.080 - n_ * 0.050, F_, n_), sh(1), V3((0.75, 0.0, -0.65)), 0.27)
        # the left hand has a spoon in the rice, then goes for a banana
        b1 = T("kitchen") + 0.78
        k = ease(t, b1 - 0.40, b1 - 0.08) * (1 - ease(t, b1 + 0.16, b1 + 0.56))
        go = ease(t, E_ - 0.10, E_ + 0.20)
        back = ease(t, E_ + 0.34, E_ + 0.72)
        dish, m2 = V3((1.99, -0.06, TT + 0.092)), L(-0.05, -0.20, -0.25)
        if go < 0.5:
            tip = dish * k + (m2 if t > b1 + 0.1 else V3((2.10, -0.30, TT + 0.17))) * (1 - k)
            A = V3((-0.05, 0.74, -0.62)) * k + V3(Dv(0.45, 0.80, 0.12)) * (1 - k)
            H_ = tool(need("spoon"), tip, A)
            if t > b1 + 0.04 and t < b1 + 0.62:
                put("scoop", tr(V3(tip) - V3(A).normalized() * 0.022) @ V3(A).normalized().to_track_quat("Y", "Z").to_matrix().to_4x4())
        else:
            H_ = V3((2.23, -0.25, TT + 0.10)) * (1 - back) + L(-0.10, -0.16, -0.30) * back
            put("ban", tr(H_ + Dv(0.01, 0.02, -0.03)) @ rot(0.4 - 0.9 * back, 4, "Z") @ rot(1.0 * back, 4, "X") @ tr((0, -0.09, -0.04)))
        F2 = Dv(0.55, 0.60, -0.30).normalized()
        n2 = Dv(0.42, -0.35, -0.80)
        n2 = (n2 - F2 * n2.dot(F2)).normalized()
        l.set((0.62, 0.72, 0.88, 1.0), 0.55)
        l.place(G(H_ - F2 * 0.074 - n2 * 0.032, F2, n2), sh(-1), V3((-0.75, 0.0, -0.65)), 0.27)
        F(0, (1.6, -1.1, 1.8), (2.3, 0, 0.85), 0.6, 5.0, WARM)
        hero, wide = V3((2.30, -0.02, 0.86)), 2.0

    # ------------------------------------------------------------ come on
    elif w == "come":
        night(0.52)
        g = T("come2") + 0.62
        K = [(t0 - 0.2, -2.05), (g, -2.05), (g + 0.34, -1.55), (g + 0.66, -1.05), (g + 0.98, -0.55), (g + 1.30, -0.05), (g + 1.62, 0.45), (g + 1.94, 0.95)]
        x = walk(t, K)
        inside(0.45, her=x, w=0.72, shaft=0.060, k=7.0)
        trickle(K, 0.55)
        F(0, (-0.9, -1.2, 0.9), (-1.2, 0.7, 3.0), 1.6, 30, BLUE), F(1, (1.0, -1.2, 1.4), (0.6, 0.7, 3.0), 1.2, 9, GOLD), F(2, (1.4, -1.3, 1.6), (0.2, 0.6, 1.4), 0.8, 5, WARM)
        hero, wide = V3((-0.9, 0.7, 2.7)), 2.6

    # ------------------------------------------------------------ there you go
    else:
        night(0.40)
        K = [(t0 - 0.35, 0.95), (t0 + 0.02, 1.45), (t0 + 0.40, 1.95), (t0 + 0.78, 2.36)]
        x = walk(t, K)
        sl = ease(t, T("there") - 0.42, T("there") - 0.06)
        inside(0.85, her=x, w=0.46, foot=None, table=1.0)
        need("roof").slide(sl)
        dr = ease(t, T("there") + 0.05, T("there") + 0.50)       # and there they are
        tap = 0.010 * sum(max(0.0, 1 - abs(t - (T("go") + 0.62 + 0.16 * i)) / 0.06) for i in range(3))
        e, tips = need("foot")
        Yh, Zh = M.LOOSE[1], M.under(M.LOOSE[1])
        if dr > 0.001:
            M.show(fam(e), True)
            e.matrix_world = tr((M.LOOSE[0] + 0.030, Yh + 0.135, Zh + 0.250 - 0.250 * dr + tap)) @ rot(PI, 4, "Z") @ rot(0.62 + 0.55 * dr, 4, "X") @ Matrix.Scale(1.35, 4) @ tr((0, 0.215, -0.020))
        need("lids")
        if t > T("there") - 0.42:                                # old dust from under the tile
            d = t - T("there") + 0.42
            r = np.random.default_rng(8)
            n = 260
            a = r.random(n) * 0.50
            v = np.maximum(0, d - a)
            P = np.stack([M.LOOSE[0] + r.normal(size=n) * 0.07 + 0.05 * v * r.normal(size=n), Yh + r.normal(size=n) * 0.09 + 0.05 * v * r.normal(size=n), Zh - 0.03 - 1.25 * v ** 1.6 * r.uniform(0.6, 1.1, n)], 1)
            P[d < a] = (0, 0, -300)
            need("dust").set(P, 0.0)
        F(0, (1.7, -0.9, 1.5), (2.2, 0.5, 3.0), 0.8, 12.0, GOLD), F(1, (2.44, 0.36, 2.0), (2.38, 0.50, 3.5), 0.25, 9.0 * dr + 1.0, WARM), F(2, (2.95, -0.25, 4.25), (2.42, 0.64, 3.66), 0.30, 26.0 * dr, BLUE)
        hero, wide = V3((M.LOOSE[0], Yh, Zh)), 2.2
    if "hat" in st.got and w not in ("party", "holes"):         # it hangs on her head, but only on her birthday
        gone(st.got["hat"])
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide * 1.5
    d.focus_distance = focus(st, f)


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


def movers(st):
    import bpy
    import telhado as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(right=g["right"].objs(), left=g["left"].objs(), her=[o for o in g["her"].objs() if o.name != "el_hairo"], bia=g["bia"].objs(), sleep=g["sleep"].objs(), boy=g["boy"].objs(), mom=mesh(g["mom"].g.root, g["mom"].h.root), claw=mesh(g["foot"][0]), blanket=[g["blanket"].o],
                belly=mesh(g["belly"].root), fork=mesh(g["fork"]), spoon=mesh(g["spoon"]), bed0=g["bed0"].all, bed1=g["bed1"].all), ("te_shaft", "te_chink", "te_mask", "te_dust", "te_smoke", "te_lhalo", "te_flh", "te_morn", "te_crumb", "c_moon", "ld_", "te_tufts")


PAIRS = (("right", "belly"), ("right", "blanket"), ("right", "left"), ("her", "bed0"), ("right", "bed0"), ("left", "bed0"), ("bia", "blanket"), ("sleep", "bed1"), ("boy", "bed0"), ("right", "fork"), ("right", "spoon"))
BLACK = []

CAPS = [("0", "a2-0.06", 940), ("a3-0.06", "b1-0.06", 940), ("d1-0.06", "d2-0.06", 1690), ("e1-0.06", "rice-0.30", 1590)]

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def feet(m, times, vol, near=False):
    """Her steps: one sound for each footfall, the nails a little before the weight."""
    n = ("near78a", "near78b") if near else ("step78a", "step78b", "step78c")
    return [one(n[i % len(n)], f"{m}{t:+.3f}", 0.62, vol * (0.92 + 0.08 * (i % 2)), 0.02, fade=0.12) for i, t in enumerate(times)]


MIX = [
    # the last slice
    ("kitchen78", "0", "listen-0.35", 0.20, LOOP), one("plate78", "0+0.60", 1.4, 0.50, 0.04), one("tiptoe78", "0+0.02", 4.8, 0.30, 0.02, fade=0.5), ("kitchen_tap", "0", "leave-0.05", 0.10, dict(LOOP, fade=0.15)),
    one("munch78", "a2_e-0.05", 1.05, 0.26, fade=0.3), one("fork78", "cant+0.18", 0.85, 0.42, 0.03),
    # click, click, click
    ("bed78", "listen-0.35", "her-0.45", 0.26, dict(LOOP, fadein=0.10)), *feet("listen", (0.62, 1.12, 1.62, 2.12), 0.62),
    # on our roof
    ("ridge78", "her-0.45", "walks-0.35", 0.24, LOOP), *[one("near78a" if i % 2 else "near78b", f"her{-0.45 + a:+.3f}", 0.62, 0.36, 0.02, fade=0.12) for i, a in enumerate((0.15, 0.75, 1.35, 1.95, 2.55))],
    *[one("near78a" if i % 2 else "near78b", f"nails{-0.60 + a:+.3f}", 0.72, 0.58, 0.02, fade=0.12) for i, a in enumerate((0.02, 0.72, 1.42, 2.12))],
    # the whole house
    ("ridge78", "walks-0.35", "wake-0.65", 0.17, dict(LOOP, start=5.0)), *feet("walks", (-0.15, 0.21, 0.57, 0.93, 1.29, 1.65, 2.01, 2.37, 2.79, 3.15), 0.40), one("tiptoe78", "walks-0.33", 4.3, 0.26, 0.02, start=8.32, fade=0.6),
    # she is standing on me
    ("bed78", "wake-0.65", "first-0.25", 0.19, dict(LOOP, start=4.0)), one("press78", "because-0.95", 4.6, 0.46, 0.0, fade=0.9), one("bed_creak", "move-0.30", 1.4, 0.20, fade=0.5), one("cloth_tilt", "standing-0.55", 1.0, 0.20, fade=0.4),
    ("old_sleep", "talk-0.40", "stands-0.30", 0.14, dict(LOOP, lp=1400, fadein=0.4)), one("sunup78", "sun-0.35", 3.0, 0.42, 0.2, fade=0.5),
    # her birthday
    ("kitchen78", "first-0.25", "morning-0.30", 0.14, dict(LOOP, start=5.0)), one("toot78", "first+0.32", 1.2, 0.26, 0.03), one("tiptoe78", "little-0.30", 2.7, 0.24, 0.02, start=8.32, fade=0.5), one("blow78", "birthday-0.45", 1.55, 0.50),
    # ten little holes
    ("spring_day", "morning-0.30", "now-0.25", 0.20, LOOP), one("sheet_throw", "morning-0.28", 1.5, 0.28, fade=0.4), one("mask_cloth", "holes-0.05", 0.9, 0.26, fade=0.3), one("mask_cloth", "holes+0.95", 0.9, 0.24, fade=0.3),
    # every single night
    ("kitchen78", "now-0.25", "stops-0.45", 0.17, LOOP), one("tiptoe78", "now-0.25", 8.4, 0.32, 0.02, fade=0.3), one("fork78", "now+0.42", 0.7, 0.26, 0.03), one("fork78", "now+1.30", 0.7, 0.24, 0.03), one("fork78", "now+2.18", 0.7, 0.24, 0.03),
    one("munch78", "now+0.80", 0.75, 0.20), one("munch78", "now+1.72", 0.75, 0.18), one("rice78", "rice+0.02", 1.1, 0.52, 0.02), one("beans78", "beans+0.05", 1.1, 0.52, 0.02), one("belly78", "every+0.55", 1.65, 0.60, 0.05),
    # right over my bed
    ("bed78", "stops-0.45", "tonight-0.25", 0.24, dict(LOOP, start=7.0)), *feet("stops", (-0.35, 0.07, 0.49, 0.83, 1.31), 0.60), one("grit78", "mybed+0.46", 1.6, 0.40, 0.05, fade=0.4),
    # the empty plate
    ("kitchen78", "tonight-0.25", "ohno-0.30", 0.17, dict(LOOP, start=2.0)), one("lamp_on", "tonight+0.24", 0.9, 0.34), one("gone76", "empty-1.20", 1.9, 0.26, fade=0.5),
    ("bed78", "ohno-0.30", "walked-0.45", 0.16, dict(LOOP, start=1.0)), one("sleep78", "ohno+0.22", 3.1, 0.40, 0.1, fade=0.6), one("tiptoe78", "wasnt-0.22", 2.2, 0.26, 0.02, fade=0.4),
    # past my room
    ("bed78", "walked-0.45", "kitchen-0.55", 0.22, dict(LOOP, start=9.0)), *feet("walked", (-0.33, 0.05, 0.43, 0.81, 1.19, 1.57, 1.95), 0.64),
    # everything
    ("kitchen78", "kitchen-0.55", "come1-0.25", 0.16, LOOP), one("feast78", "kitchen-0.10", 3.6, 0.52, 0.0, fade=0.3), one("tiptoe78", "kitchen-0.55", 4.1, 0.34, 0.02, start=8.32, fade=0.3),
    # come on
    ("bed78", "come1-0.25", "end", 0.20, LOOP), *feet("come2", (0.62, 0.96, 1.28, 1.60, 1.92, 2.24, 2.56), 0.60), one("slide78", "there-0.42", 2.0, 0.60, 0.10, fade=0.5), one("grit78", "there-0.30", 1.7, 0.34, 0.05, fade=0.5),
    one("hook78", "there+0.32", 1.0, 0.62, 0.03), one("tap78", "go+0.62", 0.8, 0.60, 0.02),
]
SOUND = dict(drone=[("0", 0.10), ("listen-0.35", 0.34), ("walks", 0.26), ("wake", 0.40), ("standing", 0.56), ("sun", 0.20), ("first-0.25", 0.04), ("morning", 0.12), ("ten", 0.30), ("now-0.25", 0.04), ("stops-0.45", 0.38), ("tonight-0.25", 0.16), ("me", 0.30), ("ohno", 0.12),
                    ("walked-0.45", 0.42), ("kitchen-0.55", 0.08), ("come1-0.25", 0.30), ("go", 0.46)],
             booms=[("standing+0.02", 0.26), ("mybed+0.44", 0.22), ("me+0.10", 0.18), ("there+0.34", 0.24)], heart=[("because-0.6", "bite-0.4"), ("walked-0.45", "kitchen-0.6"), ("come1", "there-0.5")], sting=[])
EP = dict(
    slug="lastslice", look="telha", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=[],
    spoken={"Bia": "Beeah"},
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="I always eat the last slice.", pre=0.40, post=0.12, marks={"always": "always", "slice": "slice"}),
        dict(id="a2", voice="mama", text="Leave some for your sister!", post=0.40, marks={"leave": "Leave", "sister": "sister"}),
        dict(id="a3", gain=1.45, text="I can't.", post=0.70, marks={"cant": "can't"}),
        dict(id="b1", gain=1.32, text="Listen.", post=1.55, marks={"listen": "Listen"}),
        dict(id="b2", text="That's her. ... On our roof.", post=0.55, marks={"her": "her", "roof": "roof"}),
        dict(id="b3", text="Those are her toenails.", post=0.80, marks={"nails": "toenails"}),
        dict(id="c1", text="She walks up and down, until she finds whoever went to bed the fullest.", post=0.65, marks={"walks": "walks", "finds": "finds", "fullest": "fullest"}),
        dict(id="c2", text="And then you wake up. ... And you can't move. ... Because she's standing on you.", post=0.90, marks={"wake": "wake", "move": "move", "because": "Because", "standing": "standing"}),
        dict(id="c3", text="She doesn't bite. ... She doesn't talk. ... She just stands there. ... Until the sun comes up.", post=0.70, marks={"bite": "bite", "talk": "talk", "stands": "stands", "until": "Until", "sun": "sun"}),
        dict(id="d1", text="The first time, it was my little sister. ... It was her birthday.", post=0.50, marks={"first": "first", "little": "little", "birthday": "birthday"}),
        dict(id="d2", gain=1.18, text="In the morning, there were ten little holes in her blanket.", post=0.85, marks={"morning": "morning", "ten": "ten", "holes": "holes"}),
        dict(id="e1", text="So now I eat the last slice. ... And the cold rice. ... And the beans. ... Every single night.", post=0.45, marks={"now": "now", "rice": "rice", "beans": "beans", "every": "Every"}),
        dict(id="e2", text="And she always stops right over my bed.", post=0.95, marks={"stops": "stops", "mybed": "bed"}),
        dict(id="f1", text="But tonight, the plate was already empty.", post=0.45, marks={"tonight": "tonight", "empty": "empty"}),
        dict(id="f2", text="And it wasn't me.", post=1.10, marks={"wasnt": "wasn't", "me": "me"}),
        dict(id="f3", gain=1.12, text="Oh, no. ... Bia.", post=0.90, marks={"ohno": "Oh", "bia": "Bia"}),
        dict(id="g1", text="And she just walked right past my room.", post=0.55, marks={"walked": "walked", "past": "past"}),
        dict(id="g2", text="So I'm in the kitchen. ... And I'm eating. ... Everything.", post=0.60, marks={"kitchen": "kitchen", "eating": "eating", "everything": "Everything"}),
        dict(id="g3", gain=1.35, text="Come on. ... Come on.", post=2.60, marks={"come1": "Come", "come2": "Come@2"}),
        dict(id="g4", gain=1.45, text="There you go.", post=0.30, marks={"there": "There", "go": "go"}),
        dict(id="tip", hold=0.9),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
