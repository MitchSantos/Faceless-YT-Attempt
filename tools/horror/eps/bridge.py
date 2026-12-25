"""Nightmare Minutes EP66, told: There's a New Bridge in Our Village. Nobody Wants to Go First (after the Devil's Bridge legends of the Alps). No gore.
Clue for the eyes: everybody stands with his back to the village, and the goat is the only one who looks the other way."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

BX, KX, PX, BARN = 120.0, 160.0, 215.0, -35.0                   # the barn from inside, Grandpa's table, the paper, the barn door
GX, GY = 0.04, -2.30                                            # where Toni stands in the first picture
EYE = 1.004                                                     # how high his eyes are


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            k = ease(t, a, b)
            return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return keys[-1][1]


SHOTS = (("0", "b1-0.40", "hook"), ("b1-0.40", "told-0.15", "old"), ("told-0.15", "b2-0.20", "sign"), ("b2-0.20", "b3-0.35", "night"), ("b3-0.35", "prints-0.95", "who"), ("prints-0.95", "g1-0.35", "prints"),
         ("g1-0.35", "says-0.25", "opa"), ("says-0.25", "g2-0.12", "frame"), ("g2-0.12", "build-0.62", "green"), ("build-0.62", "soul-1.15", "build"), ("soul-1.15", "g3-0.35", "soul"), ("g3-0.35", "laughed-0.92", "goat"),
         ("laughed-0.92", "eight-0.15", "laugh"), ("eight-0.15", "didnt-0.20", "years"), ("didnt-0.20", "n1-0.45", "didnt"), ("n1-0.45", "even-0.55", "nobody"), ("even-0.55", "n2-0.40", "ribbon"), ("n2-0.40", "s1-0.35", "school"),
         ("s1-0.35", "tracks-0.60", "snowed"), ("tracks-0.60", "shoe1-0.28", "bridge"), ("shoe1-0.28", "s3-0.22", "steps"), ("s3-0.22", "s4-0.30", "toni"), ("s4-0.30", "s5-0.32", "feet"), ("s5-0.32", "e1-0.42", "oneway"),
         ("e1-0.42", "e2-0.35", "over"), ("e2-0.35", "bakery-0.75", "church"), ("bakery-0.75", "barn-1.25", "bakery"), ("barn-1.25", "m1-0.50", "barn"), ("m1-0.50", "end", "end"))
STEP = 0.62


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T("end")


def deckz(y):
    return 1.05 * math.sin(math.pi * max(0.0, min(1.0, y / 16.0))) ** 1.35


def trackx(y):
    return 0.10 * math.sin(y * 0.42 + 0.5) + 0.06 * math.sin(y * 1.1) - 0.02


# ---------------------------------------------------------------- the cameras
def _camera():
    import dstage
    T = dstage.Clock(dict(slug="bridge"))
    face = lambda x, y, z=EYE: ((x + 0.015, y - 0.92, z + 0.045), (x + 0.005, y + 0.10, z - 0.105), 36)    # noqa: E731  his face, the same in the first and the last picture
    P = lambda x, z, w: ((PX + x, -2.222 * w, z), (PX + x, 0.0, z), 45)    # noqa: E731  the paper, w metres of it
    pr = lambda k: (trackx(k * STEP) + (-0.092 if k % 2 else 0.092), k * STEP, deckz(k * STEP))    # noqa: E731

    def over(k, u=0.0):
        x, y, z = pr(k)
        return (x + 0.10, y - 0.56 + u, z + 0.92), (x, y + 0.02 + u * 0.3, z), 38
    A = {
        "hook": (("0", *face(GX, GY - 0.45)), ("0+0.55", *face(GX, GY - 0.45)), ("nobody+0.35", (0.40, -5.95, 2.35), (0.30, 0.2, 0.98), 30), ("1", (0.42, -6.20, 2.42), (0.36, 0.2, 1.02), 30)),
        "old": (("0", (-8.9, -4.9, 4.7), (0.6, 8.5, 0.0), 23), ("1", (-8.5, -4.3, 4.5), (0.7, 8.4, -0.1), 24)),
        "sign": (("0", (0.75, -4.05, 1.95), (0.06, -1.1, 0.96), 29), ("1", (0.55, -3.65, 1.98), (0.05, -1.1, 0.98), 30)),
        "night": (("0", (-8.5, -4.3, 4.5), (0.7, 8.4, -0.1), 24), ("1", (-8.3, -4.0, 4.45), (0.8, 8.3, 0.0), 24.5)),
        "who": (("0", (-0.55, -0.9, 1.75), (0.35, 8.0, 1.70), 25), ("1", (-0.55, 1.5, 1.95), (0.60, 8.0, 1.75), 26)),
        "prints": (("0", (-0.30, 4.80, 2.10), (1.56, 6.05, 1.26), 24), ("prints+0.10", (0.60, 5.45, 1.98), (1.58, 6.02, 1.28), 22), ("1", (0.76, 5.56, 1.93), (1.58, 6.01, 1.28), 22)),
        "opa": (("0", (KX + 0.22, -0.55, 1.36), (KX + 0.03, 1.5, 1.16), 30), ("1", (KX + 0.12, -0.18, 1.32), (KX + 0.02, 1.5, 1.12), 32)),
        "frame": (("0", (KX + 0.24, 1.02, 1.84), (KX + 0.29, 2.4, 1.86), 34), ("1", (KX + 0.40, 1.62, 1.90), (KX + 0.42, 2.4, 1.90), 38)),
        "green": (("0", *P(0.80, 0.80, 0.86)), ("0.45", *P(0.66, 0.44, 0.80)), ("1", *P(0.34, 0.02, 0.78))),
        "build": (("0", *P(0.02, -0.06, 0.98)), ("1", *P(0.01, -0.05, 0.90))),
        "soul": (("0", *P(0.00, -0.03, 0.88)), ("1", *P(-0.01, -0.03, 0.84))),
        "goat": (("0", *P(-0.02, -0.02, 0.74)), ("1", *P(0.10, 0.00, 0.62))),
        "laugh": (("0", *P(-0.42, 0.07, 0.62)), ("1", *P(-0.42, 0.065, 0.58))),
        "years": (("0", *P(-0.68, 0.14, 0.96)), ("1", *P(-0.64, 0.14, 0.94))),
        "didnt": (("0", *P(0.24, 0.02, 0.50)), ("didnt+0.45", *P(0.28, 0.02, 0.44)), ("1", *P(0.285, 0.045, 0.27))),
        "nobody": (("0", (0.95, 0.75, 1.62), (0.78, -1.15, 1.34), 33), ("mayor+0.30", (0.80, 0.62, 1.60), (0.70, -1.15, 1.34), 34), ("mailman-0.05", (0.00, 0.62, 1.60), (-0.32, -1.15, 1.34), 34), ("1", (-0.05, 0.55, 1.60), (-0.34, -1.15, 1.34), 35)),
        "ribbon": (("0", (-0.28, 0.50, 0.78), (-0.40, -1.2, 0.60), 29), ("1", (-0.31, 0.32, 0.76), (-0.40, -1.2, 0.60), 30)),
        "school": (("0", (3.15, -4.10, 1.42), (4.05, 2.0, 1.60), 29), ("1", (3.18, -3.80, 1.40), (4.02, 2.0, 1.56), 30)),
        "snowed": (("0", (-8.9, -4.9, 4.9), (0.5, 8.3, 0.2), 24), ("1", (-7.7, -4.1, 4.6), (0.3, 7.0, 0.5), 26)),
        "bridge": (("0", (0.35, -1.75, 2.55), (0.0, 6.0, 0.70), 25), ("1", (0.25, -0.20, 2.45), (0.0, 6.2, 0.55), 26)),
        "steps": (("0", *over(3)), ("shoe1+0.62", *over(3, 0.02)), ("hoof1+0.02", *over(4)), ("hoof1+0.90", *over(4, 0.02)), ("shoe2+0.02", *over(5)), ("shoe2+1.10", *over(5, 0.02)), ("hoof2+0.02", *over(6)), ("1", *over(6, 0.03))),
        "toni": (("0", (0.30, -5.62, 1.10), (0.22, -4.40, 0.96), 34), ("1", (0.27, -5.46, 1.08), (0.22, -4.40, 0.97), 35)),
        "feet": (("0", (-1.05, -5.40, 0.72), (0.45, -5.25, 0.50), 27), ("four+0.25", (-0.98, -5.50, 0.46), (0.45, -5.32, 0.20), 27), ("noshoes-0.45", (-0.92, -5.56, 0.46), (0.45, -5.42, 0.18), 28), ("1", (-0.74, -5.62, 0.46), (0.45, -5.52, 0.12), 29)),
        "oneway": (("0", (0.10, -0.55, 0.62), (0.0, 3.6, 0.62), 25), ("1", (0.12, -1.75, 0.58), (0.0, 2.6, 0.55), 25)),
        "over": (("0", (0.25, -2.95, 2.25), (0.05, 6.0, 1.05), 27), ("asked-0.35", (0.25, -3.20, 2.35), (0.05, 6.0, 0.90), 27), ("back-0.10", (0.20, -4.75, 2.35), (0.0, -1.9, 0.28), 27), ("1", (0.18, -5.00, 2.30), (0.0, -2.2, 0.18), 27)),
        "church": (("0", (-2.75, -8.7, 1.00), (5.6, -13.9, 3.6), 18), ("1", (-2.75, -9.9, 0.98), (5.6, -14.1, 3.6), 18)),
        "bakery": (("0", (1.45, -16.4, 1.00), (-1.95, -21.9, 1.15), 23), ("1", (1.35, -17.7, 0.98), (-2.05, -22.6, 1.15), 23)),
        "barn": (("0", (-0.25, -29.4, 1.25), (0.16, BARN, 0.92), 25), ("1", (-0.05, -31.7, 1.30), (0.24, BARN, 0.98), 26)),
        "end": (("0", (BX + 0.14, -2.45, 1.62), (BX - 0.06, 0.9, 0.98), 29), ("good+0.10", (BX + 0.13, -2.10, 1.62), (BX - 0.06, 0.9, 0.98), 29), ("about+0.35", (BX + 0.12, -1.55, 1.52), (BX - 0.02, 0.9, 0.94), 30), ("tip+0.95", *face(BX + GX, 0.17)), ("1", *face(BX + GX, 0.17))),
    }
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        for j, (s, p, q, ln) in enumerate(A[w]):
            s = t0 if s == "0" else t1 if s == "1" else t0 + float(s[2:]) if s.startswith("0+") else t0 + (t1 - t0) * float(s) if s[:2] == "0." else T(s)
            out.append((round(s, 4), *look(p, q, ln, *(("cut",) if j == 0 else ()))))
    return out


# ---------------------------------------------------------------- building
def build(st):
    import bpy
    import birch as BI
    import gott as M
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 3000
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives
    lp, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.last_mats(M.folk_mats(M.land_mats(M.mats())))
    st.got = {}
    st.make = dict(gorge=lambda: M.Gorge(m, random.Random(3)), village=lambda: M.Village(m, random.Random(4)), deck=lambda: _carpet(m, 0), lane=lambda: _carpet(m, 1), folk=lambda: M.Village_folk(m), lena=lambda: M.lena(m), toni=lambda: _toni(m),
                   rope=lambda: M.Rope(m), band=lambda: M.Band(m), paper=lambda: M.Paper(m), stube=lambda: _stube(m), snips=lambda: M.RU.Shears(m), leaf=lambda: M.Leaf_cut(m), stall=lambda: M.Stall(m, random.Random(5)), hat=lambda: M.green_hat(m),
                   mine=lambda: M.Sleeve_arm("mh", m, 1), his=lambda: M.Green_arm("gh", m, 1), flakes=lambda: M.CN.Snow(900, 4), rocks=lambda: _rocks(m))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.says = BI.words(EP["slug"], ("m1",))
    st.hero = V3((0, 0, 1.0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 32
    calm()
    return sc


def _carpet(m, k):
    import gott as M
    if k == 0:
        return M.carpet("cp_deck", m["snow_"], -0.46, 16.5, 1.62, lambda x, y: M.deck(y), (1.1, 4.7))
    return M.carpet("cp_lane", m["snow_"], -35.3, -0.40, 2.45, lambda x, y: 0 * x, (-6.0, -4.6))


def _toni(m):
    import gott as M
    g = M.Goat(m)
    g.snow = M.powder(m, g)
    return g


def _stube(m):
    import gott as M
    return M.Stube(m, random.Random(6))


def _rocks(m):
    """What still falls from the old bridge."""
    import bpy
    import gott as M
    out = []
    for i in range(5):
        o = bpy.data.objects.new("rk_fall", M.D.rock_mesh(random.Random(40 + i), m["ringo"], 0.7))
        bpy.context.scene.collection.objects.link(o)
        o.scale = [(0.42, 0.30, 0.36, 0.22, 0.26)[i]] * 3
        out.append(o)
    return out


def calm():
    import bpy
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


WARM, PALE, BLUE, CREAM, LAMP = (1.0, 0.84, 0.66), (0.88, 0.94, 1.0), (0.55, 0.74, 1.0), (1.0, 0.91, 0.76), (1.0, 0.66, 0.34)


def animate(st, f):
    import bpy
    import birch as BI
    import gott as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u, M4 = t - t0, f["cam"]
    k1 = u / (t1 - t0)
    CM, cam = M4.to_3x3(), M4.translation.copy()
    L, Dv = (lambda x, y, z: M4 @ V3((x, y, z))), (lambda x, y, z: CM @ V3((x, y, z)))    # noqa: E731
    at = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.9) - 2.1) / 0.10)    # noqa: E731  1 = shut
    away = dict(gorge=lambda q: q.set(on=False), village=lambda q: q.set(False), deck=lambda q: M.show([q], False), lane=lambda q: M.show([q], False), folk=lambda q: q.hide(), lena=lambda q: q.hide(), toni=lambda q: q.hide(), rope=lambda q: q.set(),
                band=lambda q: q.set(), paper=lambda q: q.set(False), stube=lambda q: q.set(False), snips=lambda q: q.set(), leaf=lambda q: q.set(), stall=lambda q: q.set(False), hat=lambda q: setattr(q, "matrix_world", M.FAR), mine=lambda q: q.place(),
                his=lambda q: q.place(), flakes=lambda q: q.set(0.0), rocks=lambda q: M.show(q, False))
    for k, q in st.got.items():
        away[k](q)

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            away[k](st.got[k])
            calm()
        return st.got[k]
    for a in st.area:
        a.data.energy = 0
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731
    m = st.m

    def light(sun, col, d, amb, exp, lo, hi, mist, soft=0.06):
        st.sky(lo, hi, 1.0), BI.mist(mist)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = sun, col, soft
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, st.sc.view_settings.exposure = amb, exp
    grey = lambda exp=0.32, amb=1.35, d=(-0.62, 0.30, -0.46), sun=2.0: light(sun, (1.0, 0.90, 0.78), d, amb, exp, (0.42, 0.45, 0.48), (0.22, 0.28, 0.36), (0.42, 0.46, 0.50), 0.10)    # noqa: E731
    white = lambda exp=0.10, amb=1.15, d=(-0.80, 0.34, -0.25), sun=2.3: light(sun, (1.0, 0.78, 0.60), d, amb, exp, (0.50, 0.46, 0.47), (0.20, 0.28, 0.41), (0.44, 0.47, 0.52), 0.02)    # noqa: E731
    room = lambda exp, amb, col=(0.4, 0.42, 0.45): light(0.0, (1, 1, 1), (0, 0, -1), amb, exp, col, col, col)    # noqa: E731
    hero, wide = V3((0, 0, 1)), 1.0
    snowk = 1.0 if w in ("snowed", "bridge", "steps", "toni", "feet", "oneway", "over", "church", "bakery", "barn") else 0.0
    if w in ("hook", "old", "sign", "night", "who", "prints", "nobody", "ribbon", "school") or snowk:
        go = need("gorge")
        dark = 0.0
        if w == "night":                                        # a whole night in one breath
            dark = path(t, (t0, 0.0), (t0 + 0.30, 1.0), (T("onen") - 0.02, 1.0), (T("onen") + 0.50, 0.0))
        br = "old" if w in ("old", "sign") or (w == "night" and t < T("onen") - 0.05) else "new"
        fog = {"hook": 0.55, "old": 0.85, "sign": 0.35, "who": 0.55, "prints": 0.4, "snowed": 0.42, "school": 0.45}.get(w, 0.40)
        if w == "night":
            fog = path(t, (t0, 0.85), (T("onen") - 0.22, 1.35), (T("onen") + 0.12, 1.35), (T("onen") + 0.95, 0.50))
        col = tuple(a + (b - a) * dark for a, b in zip((0.60, 0.60, 0.64) if snowk else (0.50, 0.55, 0.60), (0.055, 0.075, 0.115)))
        go.set(t * (6.0 if w == "night" else 1.0), True, snowk, br, fog, cam, w in ("old", "sign") or (w == "night" and br == "old"), col)
        if w in ("church", "bakery", "barn", "nobody", "ribbon", "toni", "feet", "over", "hook"):
            need("village").set(True, snowk, 0.0 if w != "barn" else -0.24 - 0.10 * ease(t, t0 + 0.9, t1))
        if snowk:
            M.show([need("deck")], True), M.show([need("lane")], True)
            white()
        else:
            grey()
        if dark > 0:
            light(2.0 * (1 - dark) + 0.65 * dark, (1.0 - 0.35 * dark, 0.90 - 0.12 * dark, 0.78 + 0.22 * dark), (-0.62, 0.30, -0.46), 1.35, 0.32, *(tuple(a + (b - a) * dark for a, b in zip(p, q)) for p, q in
                  (((0.42, 0.45, 0.48), (0.048, 0.070, 0.112)), ((0.22, 0.28, 0.36), (0.012, 0.021, 0.046)), ((0.42, 0.46, 0.50), (0.046, 0.066, 0.102)))), 0.10)

    def crowd(gap=0.0):
        """Everybody looks across."""
        fo = need("folk")
        b = lambda i: 0.012 * S(0.9 * t + 1.7 * i)    # noqa: E731
        fo.stand("mayor", -0.98, -1.05, PI + 0.06, face=dict(lids=0.9 - 0.8 * blink(0.3)), lean=b(1))
        fo.stand("opa", -0.52 - gap, -0.52, PI - 0.05, face=dict(lids=0.8), lean=0.03 + b(2))
        fo.stand("baker", 0.55 + gap, -0.55, PI + 0.05, face=dict(lids=0.9), lean=b(3))
        fo.stand("post", 1.12, -1.00, PI - 0.10, face=dict(lids=0.9), lean=b(4), nod=0.02)
        fo.stand("f1", -1.62, -0.95, PI + 0.16, lean=b(5))
        fo.stand("f2", 1.72, -1.20, PI - 0.20, lean=b(6))
        return fo

    def girl(x, y, a, hands=(None, None), z=0.0, **kw):
        q = need("lena")
        q.stand(x, y, a, z=z, hands=hands, **kw)
        return q

    # ------------------------------------------------------------ everybody looks across, except Toni
    if w == "hook":
        grey(0.36, 1.4)
        crowd()
        g = need("toni")
        g.pose(at(GX, GY, 0.0), yaw=0.02, pitch=0.02, chew=0.0, lids=blink(-0.35), ears=(0.2, 0.2), breath=S(1.8 * t))
        for o in g.snow:
            o.hide_render = True
        sh = V3((0.66, -1.62, 0.80))
        h = G(sh, V3((-0.35, -0.75, -0.55)), V3((-0.80, 0.55, -0.2)))
        q = girl(0.60, -1.52, PI + 0.10, hands=(None, None), head=0.0, face=dict(lids=0.9), step=0.0)
        need("rope").set(V3((0.42, -1.55, 0.62)), g.strap.matrix_world.translation + V3((0.07, 0.05, 0.0)), 0.10)
        a = ease(t, 0.5, 2.6)
        F(0, (GX - 1.0, GY - 2.0, 1.7), (GX, GY - 0.3, 0.95), 0.8, 34 * (1 - a) + 20 * a, PALE), F(1, (GX + 1.3, GY - 1.2, 1.5), (GX, GY - 0.3, 0.9), 0.7, 22, WARM), F(2, (0.0, -6.0, 3.6), (0, -1.0, 1.2), 2.0, 130 * a, PALE)
        hero = g.eye.lerp(V3((0, -1.2, 1.2)), a)
        wide = 1.0 + 4.0 * a
    # ------------------------------------------------------------ what is left of the old one; the board; one night
    elif w in ("old", "night"):
        if w == "old":
            for i, o in enumerate(need("rocks")):
                d = t - T("fell") - (0.0, 0.10, 0.22, 0.34, 0.52)[i]
                o.hide_render = False
                y, z = (4.05, 3.8, 12.35, 4.0, 3.7)[i], (0.55, 0.60, 0.45, 0.62, 0.55)[i]
                if d > 0:
                    z, y = z - 4.9 * d * d, y + 0.55 * d * (1 if i != 2 else -1)
                o.location, o.rotation_euler = ((-1.0, 0.4, -0.6, 1.2, -1.6)[i], y, z), (2.4 * max(0, d) + i, 1.7 * max(0, d), i)
                o.hide_render = z < -28
        hero, wide = V3((0, 8, 0.5)), 6.0
    elif w == "sign":
        F(0, (1.6, -4.2, 2.6), (0, -1.1, 0.9), 1.2, 60, PALE)
        hero, wide = V3((0, -1.15, 0.95)), 2.0
    elif w == "who":
        hero, wide = V3((0.4, 7, 1.4)), 5.0
    elif w == "prints":
        # four fingertips in the wall, each as big as my arm is long
        F(0, (0.10, 3.9, 2.75), (1.6, 6.2, 1.3), 0.35, 58, WARM), F(1, (-0.6, 7.6, 2.5), (1.6, 6.2, 1.3), 0.9, 14, BLUE)
        tip = go.new.tips[1]
        k = ease(t, T("prints") - 0.05, T("prints") + 0.45)
        h = need("mine")
        h.set((0.05, 0.03, 0.04, 0.08), 0.10)
        p = V3(L(0.24, -0.66, -0.36)).lerp(tip + V3((0.012, -0.06, -0.13)), k)
        if k > 0.01:
            fg, pm = Dv(-0.10, 0.66, -0.74).lerp(V3((0.05, 0.22, 0.97)), k).normalized(), Dv(0.05, -0.74, -0.66).lerp(V3((0.99, 0.05, -0.06)), k).normalized()
            h.place(G(p, fg, pm), L(0.25, -0.34, -0.02), tuple(Dv(0.55, -0.80, 0.1)), 0.33)
        hero, wide = tip, 1.6
    # ------------------------------------------------------------ Grandpa isn't surprised
    elif w in ("opa", "frame"):
        room(0.05, 0.55)
        need("stube").set(True)
        F(0, (KX - 1.15, 1.15, 1.80), (KX, 1.2, 1.05), 0.7, 30, PALE), F(1, (KX + 0.95, -0.55, 1.75), (KX, 1.2, 1.1), 0.5, 20, WARM), F(2, (KX + 0.2, 0.7, 2.45), (KX + 0.3, 2.4, 1.7), 0.8, 13, CREAM)
        snip = 0.5 + 0.5 * S(2 * PI * 1.7 * (t - T("g1")))
        up = ease(t, T("grandpa") + 1.15, T("grandpa") + 1.60)
        c = V3((KX + 0.015, 0.86, 0.955))
        sh = tr(c) @ rot(1.95, 4, "Z") @ rot(0.12, 4, "X") @ tr((0, -0.040, 0))
        lp_ = tr(c + V3((-0.070, -0.012 + 0.004 * snip, 0.015))) @ rot(0.95, 4, "X") @ rot(0.10 * S(1.1 * t), 4, "Z")
        need("leaf").set(lp_)
        need("snips").set(sh, 0.06 + 0.26 * snip * (1 - up))
        a = (G(lp_ @ V3((-0.185, -0.070, 0.026)), V3((0.80, -0.22, 0.55)), V3((0.22, 0.90, 0.05))), G(sh @ V3((0.0, -0.215, 0.030)), sh.to_3x3() @ V3((0.02, 0.98, -0.10)), sh.to_3x3() @ V3((0.55, -0.08, -0.80))))
        fo = need("folk")
        fo.stand("opa", KX, 1.40, 0.0, -0.36, face=dict(nod=0.30 - 0.26 * up, lids=0.50 + 0.38 * up - 0.8 * blink(0.8), smile=0.18 + 0.22 * up, gaze=(0, -4 * up)), hands=a, hint=(0.75, 0.35, -0.55), lean=0.10)
        h = fo.opa.g.hands
        h[0].set((0.30, 0.42, 0.52, 0.60), 0.55), h[1].set((0.62, 0.72, 0.86, 0.95), 0.60)
        hero, wide = (fo.opa.eye.copy(), 1.5) if w == "opa" else (V3((KX + 0.35, 2.38, 1.88)), 1.2)
    # ------------------------------------------------------------ the old story, in paper
    elif w in ("green", "build", "soul", "goat", "laugh", "years", "didnt"):
        a = ease(t, t0, t0 + 0.9) if w == "didnt" else 0.0
        room(0.02 - 0.42 * a, 0.62, (0.48, 0.46, 0.42))
        need("paper").set(True, t, T)
        p = cam.copy()
        F(0, (p.x - 0.75, -1.25, p.z + 1.45), (p.x, 0, p.z), 0.28, 26 * (1 - 0.55 * a), CREAM)
        hero, wide = V3((cam.x, 0, cam.z)), 1.6
    # ------------------------------------------------------------ nobody goes first
    elif w in ("nobody", "ribbon"):
        grey(0.34, 1.5)
        fo = need("folk")
        k = ease(t, T("mayor") - 0.30, T("mayor") + 0.15) * (1 - ease(t, T("mayor") + 0.45, T("mayor") + 0.8))
        # the mayor holds the scissors out to somebody else; the postman has a look at his letters
        cut_ = V3((0.60, -0.70, 1.10))
        s1 = at(0.72, -1.22, PI) if w == "nobody" else at(0.42, -2.70, PI)
        a1 = G(s1 @ V3((-0.250, -0.285, 1.030 + 0.03 * k)), s1.to_3x3() @ V3((0.20, -0.95, 0.10)), s1.to_3x3() @ V3((0.92, 0.18, -0.15)))
        fo.stand("mayor", *((0.72, -1.22) if w == "nobody" else (0.42, -2.70)), PI, face=dict(lids=0.92 - 0.85 * blink(0.6), smile=0.28 + 0.2 * k, yaw=-0.42 * k, gaze=(-9 * k, 0), nod=0.04), hands=(a1, None), twist=0.0)
        fo.mayor.g.hands[0].set((0.62, 0.74, 0.88, 0.98), 0.55)
        need("snips").set(a1 @ tr((0.0, -0.034, 0.145)) @ rot(PI / 2, 4, "X") @ rot(PI, 4, "Z") @ tr((0, 0.0, 0)) @ Matrix.Scale(1.7, 4) if False else tr(a1 @ V3((0.0, -0.036, 0.205))) @ (s1.to_3x3() @ V3((0.18, -0.96, 0.14))).to_track_quat("Y", "Z").to_matrix().to_4x4() @ Matrix.Scale(1.55, 4), 0.20)
        k = ease(t, T("mailman") - 0.45, T("mailman") + 0.05)
        s2 = at(-0.36, -1.18, PI) if w == "nobody" else at(-1.12, -2.55, PI)
        a2 = G(s2 @ V3((-0.120, -0.300, 1.070)), s2.to_3x3() @ V3((0.55, -0.80, 0.18)), s2.to_3x3() @ V3((0.60, 0.55, 0.56)))
        rib = w == "ribbon"
        fo.stand("post", *((-0.36, -1.18) if not rib else (-1.12, -2.55)), PI, face=dict(lids=0.92 - 0.85 * blink(1.9), smile=0.05, nod=0.32 - 0.30 * k, yaw=0.55 * k * (1 - ease(t, T("mailman") + 0.7, T("mailman") + 1.1)), gaze=(10 * k, 0)), hands=(a2, None))
        fo.post.g.hands[0].set((0.35, 0.42, 0.50, 0.58), 0.45)
        fo.stand("baker", *((1.42, -1.75) if not rib else (-0.36, -3.1)), PI + 0.15, face=dict(lids=0.9)), fo.stand("f1", *((-1.15, -1.95) if not rib else (1.25, -3.0)), PI - 0.2), fo.stand("f2", *((0.22, -2.15) if not rib else (-1.9, -3.2)), PI + 0.05)
        g = need("toni")
        for o in g.snow:
            o.hide_render = True
        ch = S(2 * PI * 1.35 * t)
        g.pose(at(-0.42, -0.95 if w == "ribbon" else -40, PI - 0.10), lie=1.0, yaw=0.08 * S(0.6 * t), pitch=-0.10, jaw=0.35 + 0.35 * S(2 * PI * 1.35 * t + 1.2), chew=ch, lids=blink(-0.2), ears=(0.2 + 0.4 * M.path_(t, (T("even") + 0.7, 0), (T("even") + 0.8, 1), (T("even") + 1.0, 0)), 0.1), breath=S(1.8 * t))
        if w == "nobody":
            need("band").set(((-1.60, -0.42, 1.06), (-0.8, -0.50, 0.90), (0.8, -0.50, 0.90), (1.60, -0.42, 1.06)), t)
        else:
            nm = g.H @ V3((0.012, -0.215, -0.062))
            pull = 0.10 * ease(t, T("even") - 0.2, t1)
            need("band").set(((1.60, -0.42, 1.0), (0.95 - pull, -0.44, 0.26 + pull), (nm.x + 0.30, nm.y + 0.10, nm.z - 0.10 + pull), tuple(nm), (nm.x - 0.07, nm.y + 0.02, nm.z - 0.05), (nm.x - 0.10, nm.y + 0.03, nm.z - 0.24 + 0.05 * pull)), t)
        F(0, (1.0, 1.9, 2.3), (0.3, -1.1, 1.2), 1.0, 58, WARM), F(1, (-1.4, 1.4, 2.0), (-0.3, -1.1, 1.0), 0.9, 40, PALE)
        if w == "ribbon":
            F(0, (0.6, 0.9, 1.3), tuple(g.eye), 0.6, 26, WARM), F(1, (-1.4, 0.6, 1.2), tuple(g.eye), 0.6, 20, PALE)
            hero, wide = g.eye.copy(), 1.4
        else:
            hero, wide = fo.mayor.eye.lerp(fo.post.eye, ease(t, T("mayor") + 0.5, T("mailman") - 0.1)), 1.7
    # ------------------------------------------------------------ and honestly, that's fine
    elif w == "school":
        grey(0.34, 1.45)
        k = ease(t, T("school") - 0.10, T("school") + 0.40) * (1 - ease(t, T("honestly") - 0.55, T("honestly") - 0.05))
        sm = 0.25 + 0.55 * ease(t, T("honestly") + 0.05, T("honestly") + 0.7)
        B_ = at(3.12, -2.42, 0.10)
        sg = ease(t, T("honestly") + 0.02, T("honestly") + 0.36) * (1 - 0.85 * ease(t, T("honestly") + 1.05, T("honestly") + 1.6))
        hs = tuple(G(B_ @ V3((s * 0.112, -0.112, 0.742)), B_.to_3x3() @ V3((-s * 0.80, -0.10, -0.42)), B_.to_3x3() @ V3((-s * 0.10, 0.98, 0.0))).lerp(G(B_ @ V3((s * 0.262, -0.205, 0.800)), B_.to_3x3() @ V3((s * 0.62, -0.66, 0.30)), B_.to_3x3() @ V3((-s * 0.10, 0.36, 0.92))), sg) for s in (-1, 1))
        q = girl(3.12, -2.42, 0.10, hands=hs, head=-1.05 * k, nod=0.03 - 0.06 * k, tilt=0.10 * ease(t, T("honestly"), T("honestly") + 0.5), face=dict(lids=0.95 - 0.9 * blink(0.9), smile=sm, jaw=0.04, gaze=(-12 * k, 2 * k)), lean=0.02 * S(0.8 * t))
        F(0, (2.0, -4.3, 2.0), (3.15, -2.4, 1.2), 0.7, 30, WARM), F(1, (4.4, -3.8, 1.8), (3.15, -2.4, 1.2), 0.7, 16, PALE)
        hero, wide = q.h.root.matrix_world.translation.copy(), 3.0
        hero = hero.lerp(V3((5.6, 12, 2)), 0.25 * k)
    # ------------------------------------------------------------ the first snow
    elif w == "snowed":
        need("flakes").set(t, cam, (0.5, -0.2, -0.9), (12, 14, 10), 2.2)
        hero, wide = V3((0, 6, 0.8)), 6.0
    elif w in ("bridge", "oneway"):
        hero, wide = (V3((0, 2.4, 0.7)), 3.0) if w == "bridge" else (V3((0, cam.y + 2.1, 0.2)), 1.6)
        need("flakes").set(t, cam, (0.3, -0.2, -0.7), (8, 10, 7), 1.6)
    elif w == "steps":
        white(0.06, 0.80)
        y = cam.y + 0.56
        z = deckz(y)
        F(0, (-1.30, y + 0.75, z + 0.42), (0.10, y, z), 0.12, 17, WARM)
        hero, wide = V3((trackx(y), y, z)), 1.2
    elif w in ("toni", "feet"):
        g = need("toni")
        for o in g.snow:
            o.hide_render = False
        if w == "toni":
            ch = S(2 * PI * 1.5 * t)
            hd = 0.22 * ease(t, T("toni") + 0.1, T("toni") + 0.55) * (1 - 0.0)
            g.pose(at(0.22, -4.40, 0.0), yaw=0.06, roll=hd, pitch=-0.02, jaw=0.32 + 0.32 * S(2 * PI * 1.5 * t + 1.2), chew=ch, lids=max(blink(0.4), M.path_(t, (T("stupid") + 0.35, 0), (T("stupid") + 0.45, 1), (T("stupid") + 0.60, 0))), ears=(0.1 + 0.5 * M.path_(t, (T("toni") - 0.05, 0), (T("toni") + 0.08, 1), (T("toni") + 0.6, 0.4)), 0.1), breath=S(1.8 * t), swing=0.05 * S(3 * t))
            F(0, (-0.9, -5.9, 1.5), tuple(g.eye), 0.6, 20, WARM), F(1, (1.4, -5.6, 1.4), tuple(g.eye), 0.6, 13, PALE)
            hero, wide = g.eye.copy(), 1.1
        else:
            up = M.path_(t, (T("noshoes") - 0.30, 0.0), (T("noshoes") + 0.05, 0.85), (T("noshoes") + 0.75, 0.85), (T("noshoes") + 1.05, 0.0))
            g.pose(at(0.45, -5.28, 0.0), yaw=-0.55, pitch=0.30, lift=up, ears=(0.2, 0.2), breath=S(1.8 * t), lids=blink(0.4))
            F(0, (-1.3, -6.7, 0.9), (0.4, -5.3, 0.3), 0.4, 15, WARM), F(1, (-1.6, -4.3, 1.0), (0.4, -5.3, 0.4), 0.5, 9, PALE)
            hero, wide = V3((0.30, cam.y, 0.20)), 1.8
    # ------------------------------------------------------------ they look the wrong way
    elif w == "over":
        crowd(0.10)
        q = girl(1.18, -1.95, PI + 0.12, face=dict(lids=0.9), step=0.0)
        F(0, (-1.5, -5.4, 3.2), (0, -1.2, 0.9), 1.4, 70, PALE)
        a = ease(t, T("asked") - 0.35, T("back") - 0.10)
        hero, wide = V3((0, -0.9, 1.4)).lerp(V3((0, -2.4, 0.05)), a), 3.0
    elif w in ("church", "bakery", "barn"):
        hero = {"church": V3((1.5, cam.y - 3.0, 0.6)), "bakery": V3((-1.0, cam.y - 4.2, 0.8)), "barn": V3((0.25, BARN, 1.0))}[w]
        wide = 4.0 if w != "barn" else 2.5
        if w == "barn":
            F(0, (1.6, -31.6, 2.6), (0.2, BARN, 1.1), 0.8, 60, PALE)
    # ------------------------------------------------------------ good morning
    elif w == "end":
        room(0.42, 0.55, (0.03, 0.04, 0.06))
        o = need("stall")
        o.set(True)
        g = need("toni")
        for q in g.snow:
            q.hide_render = False
        g.pose(at(BX + GX, 0.62, 0.0), yaw=0.02, pitch=0.02 - 0.10 * (1 - ease(t, T("about"), T("tip") + 0.7)), lids=blink(1.15) if t < T("tip") + 0.6 else 0.0, ears=(0.2, 0.2), breath=S(1.8 * t))
        still = ease(t, T("good") - 0.02, T("good") + 0.16)
        k = ease(t, T("about") + 0.15, T("about") + 0.70)
        rub = 0.022 * S(2 * PI * 0.9 * t) * (1 - still)
        q = need("lena")
        q.stand(BX - 0.40, 0.46, 1.05, z=-0.27, nod=0.10 - 0.06 * still, head=0.22 - 1.05 * k, hands=(G(V3((BX - 0.120, 0.27, 0.62 + rub)), V3((0.62, 0.52, 0.58)), V3((0.74, 0.18, -0.64))), G(V3((BX - 0.125, 0.86 - rub, 0.770)), V3((0.94, 0.05, 0.20)), V3((0.20, 0.10, -0.97)))),
                face=dict(lids=0.86 + 0.44 * still - 0.8 * blink(2.2) * (1 - still), smile=0.55 * (1 - 0.95 * still), jaw=0.10 * still, gaze=(-16 * still * (1 - k), 0)), lean=0.02 * S(1.1 * t) * (1 - still))
        F(0, tuple(o.lamp + V3((0.05, -0.12, 0.0))), (BX, 0.6, 0.8), 0.10, 30, LAMP), F(1, (BX + 0.55, -2.9, 2.15), (BX, 0.6, 0.8), 0.7, 74, PALE), F(2, tuple(L(0.25, 0.30, 0.35)), tuple(g.eye), 0.5, 9 + 13 * ease(t, T("about"), T("tip") + 0.9), PALE)
        # he takes his hat off
        k = ease(t, T("good") - 0.22, T("good") + 0.45)
        out = ease(t, T("tip") - 0.35, T("tip") + 0.35)
        if k > 0.001 and out < 0.999:
            c = (0.20 * (1 - k) - 0.075, 0.55 - 0.945 * k - 0.40 * out, -0.80 - 0.08 * S(PI * k))
            H_ = M4 @ tr(c) @ rot(-0.95 + 0.7 * (1 - k), 4, "X") @ rot(2.55, 4, "Z")
            need("hat").matrix_world = H_
            R = (M4 @ rot(-0.95 + 0.7 * (1 - k), 4, "X")).to_3x3()
            hd = need("his")
            hd.set((0.42, 0.46, 0.50, 0.56), 0.35)
            hd.place(G(H_ @ V3((0, 0, 0.0)) + R @ V3((0.225, -0.020, 0.012)), R @ V3((-0.88, 0.44, 0.08)), R @ V3((-0.40, -0.35, -0.85))), L(0.40, -0.60, -0.05), tuple(Dv(0.8, -0.5, 0.1)), 0.34)
        hero = g.eye.copy()
        wide = 1.0 + 1.0 * (1 - ease(t, T("about"), T("tip") + 0.8))
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide
    bpy.context.view_layer.update()
    d.focus_distance = focus(st, f)


def focus(st, f):
    from mathutils import Vector as V3
    return max(0.12, -(f["cam"].inverted() @ V3(st.hero)).z)


def movers(st):
    import gott as M
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    g = st.got
    fo = g["folk"].list
    who = {k: [o for o in (q.objs() if hasattr(q, "objs") else q.parts()) if o.type != "EMPTY"] for k, q in fo.items()}
    return dict(toni=[o for o in g["toni"].objs() if o.name.startswith(("gt_body", "gt_face", "gt_horn"))], lena=g["lena"].objs(), hat=mesh(g["hat"]), mine=mesh(g["mine"].root) + [g["mine"].o], his=mesh(g["his"].root) + [g["his"].o], **who), ("go_", "br_", "sg_", "sc_", "vi_", "ch_", "ba_", "bn_", "bi_", "st_", "pa_", "cp_")


PAIRS = [("mayor", "opa"), ("mayor", "f1"), ("baker", "post"), ("post", "f2"), ("opa", "baker"), ("toni", "lena"), ("toni", "mayor"), ("toni", "post"), ("lena", "post"), ("lena", "f2"), ("mayor", "post"), ("baker", "mayor"), ("f1", "post"), ("f2", "mayor"), ("hat", "toni"), ("hat", "lena")]
BLACK = []

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
CAPS = []


def one(name, at, long, vol, hit=0.0, **k):
    """One sound; `hit` is where in the file its first strike lies, so that `at` is what the eye sees."""
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(name, at, to, vol, **k):
    return (name, at, to, vol, dict(dict(loop=False, fade=0.5, fadein=0.002), **k))


MIX = [
    # everybody looks across, except him
    ("gorge_day", "0", "b1-0.40", 0.30, LOOP), one("toni_bell", "0+0.12", 2.0, 0.34, 0.02), one("toni_bell", "nobody-0.40", 1.4, 0.18, 0.02),
    # the old one; the board; one night
    ("gorge_day", "b1-0.40", "b2-0.20", 0.38, dict(fade=0.05, fadein=0.03, start=5.0)), one("bridge_fall", "fell+0.02", 3.4, 0.50, 0.02, fade=0.8),
    ("mountain_night", "b2-0.20", "onen+0.05", 0.30, dict(fade=0.15, fadein=0.05)), one("one_night", "onen+0.06", 2.8, 0.70, 0.62, fade=0.8), ("gorge_day", "onen+0.10", "b3-0.35", 0.26, dict(fade=0.05, fadein=0.3, start=2.0)),
    # who built it
    ("gorge_day", "b3-0.35", "g1-0.35", 0.28, dict(fade=0.05, fadein=0.03, start=7.0)), one("groove_hand", "prints+0.42", 1.2, 0.50, 0.02),
    # Grandpa
    ("room_wood", "g1-0.35", "g2-0.12", 0.30, LOOP), one("shears_snip", "g1-0.30", 2.2, 0.36, 0.0, fade=0.3),
    # the old story, in paper
    tune("hackbrett", "didnt-17.47", "didnt+1.30", 0.27, fade=0.7), one("card_steps", "g2-0.10", 3.2, 0.34, 0.02, fade=0.1), one("card_bridge", "build-0.21", 2.1, 0.46, 0.02), one("card_back", "soul+0.32", 0.7, 0.44, 0.02),
    one("card_goat", "sent-0.08", 1.5, 0.40, 0.02), one("all_laugh", "laughed-0.50", 2.3, 0.22, 0.05, fade=0.4, lp=2600), one("card_town", "eight+0.17", 0.85, 0.42, 0.02), one("card_town", "eight+0.87", 0.85, 0.27, 0.02),
    # nobody goes first
    ("gorge_day", "n1-0.45", "n2-0.40", 0.25, dict(fade=0.05, fadein=0.03, start=1.0)), one("paper_flutter", "mailman-0.40", 1.2, 0.16, fade=0.4), ("goat_chew", "even-0.55", "n2-0.40", 0.46, dict(fade=0.05, fadein=0.02)), one("satin_slip", "even-0.45", 1.6, 0.20, fade=0.4),
    # that's fine
    ("gorge_day", "n2-0.40", "s1-0.35", 0.25, dict(fade=0.05, fadein=0.03, start=8.0)), one("school_bell", "school-0.10", 3.2, 0.12, 0.05, fade=1.2, lp=2400),
    # it snowed
    ("snow_hush", "s1-0.35", "shoe1-0.28", 0.34, LOOP), ("snow_hush", "shoe1-0.28", "s3-0.22", 0.20, dict(fade=0.05, fadein=0.03, start=5.0)),
    one("print_shoe", "shoe1-0.17", 0.95, 0.60, 0.02), one("print_hoof", "hoof1-0.14", 0.95, 0.60, 0.02), one("print_shoe", "shoe2-0.14", 0.95, 0.62, 0.02), one("print_hoof", "hoof2-0.14", 0.95, 0.64, 0.02),
    # Toni
    ("snow_hush", "s3-0.22", "s5-0.32", 0.26, dict(fade=0.05, fadein=0.03, start=1.0)), ("goat_chew", "s3-0.22", "s4-0.62", 0.36, dict(fade=0.05, fadein=0.02)), one("goat_bleat", "s4-0.56", 0.98, 0.44, 0.48, fade=0.25), one("print_hoof", "noshoes+0.86", 0.8, 0.28, 0.02),
    # this way
    ("snow_hush", "s5-0.32", "e1-0.42", 0.24, dict(fade=0.05, fadein=0.03, start=6.0)), ("odd_walk", "this-0.30", "e1-0.42", 0.20, dict(loop=False, fade=0.05, fadein=0.3, lp=900)),
    # they look the wrong way
    ("snow_hush", "e1-0.42", "e2-0.35", 0.28, LOOP), ("odd_walk", "asked+0.05", "e2-0.35", 0.16, dict(loop=False, fade=0.05, fadein=0.4, lp=700)),
    # past the church, past the bakery
    ("odd_walk", "e2-0.35", "barn+0.12", 0.42, dict(fade=0.04, fadein=0.03, lp=2600)), ("snow_hush", "e2-0.35", "m1-0.50", 0.22, dict(fade=0.05, fadein=0.03, start=3.0)), one("church_bell", "church-0.20", 3.0, 0.16, 0.30, fade=1.2, lp=2200), one("door_creep", "barn+0.30", 0.95, 0.40, 0.02, fade=0.2),
    # good morning
    ("snow_hush", "m1-0.50", "end", 0.13, dict(fade=0.05, fadein=0.03, lp=1500, start=2.0)), one("straw_pick", "m1-0.45", 0.55, 0.26, fade=0.15), one("felt_off", "good-0.20", 1.2, 0.42, 0.02), one("toni_bell", "tip+0.62", 1.35, 0.26, 0.02, fade=0.4),
]
SOUND = dict(drone=[("0", 0.12), ("nobody", 0.24), ("b1", 0.08), ("b2-0.2", 0.30), ("onen+0.06", 0.42), ("b3", 0.16), ("prints", 0.36), ("g1-0.35", 0.08), ("g2", 0.10), ("green", 0.26), ("build", 0.18), ("soul", 0.38), ("g3", 0.20), ("laughed", 0.10), ("eight", 0.10),
                    ("didnt-0.2", 0.46), ("n1-0.45", 0.06), ("even", 0.04), ("n2", 0.05), ("s1", 0.12), ("tracks", 0.34), ("shoe1", 0.30), ("hoof2", 0.36), ("s3-0.2", 0.06), ("four", 0.14), ("noshoes", 0.30), ("oneway", 0.34), ("this", 0.48), ("e1", 0.22), ("asked", 0.34),
                    ("back", 0.40), ("e2", 0.42), ("barn", 0.42), ("m1-0.5", 0.14), ("good", 0.40), ("about", 0.50), ("tip", 0.46), ("tip+1.7", 0.20)],
             booms=[("prints+0.05", 0.30), ("soul+0.05", 0.22), ("didnt-0.18", 0.34), ("tracks-0.02", 0.26), ("hoof2-0.1", 0.14), ("this-0.02", 0.30), ("back-0.02", 0.23), ("barn+0.12", 0.17), ("good-0.24", 0.36), ("tip+0.95", 0.22)], heart=[("e2-0.3", "barn+0.1")], sting=[])
EP = dict(
    slug="bridge", look="gott", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=[],
    spoken={},
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", voice="lena", text="There's a new bridge in our village. ... Nobody wants to go first.", pre=0.40, post=0.75, marks={"new": "new", "nobody": "Nobody", "first": "first"}),
        dict(id="b1", voice="lena", text="The old one fell down in the spring. They told us a new one would take two years.", post=0.45, marks={"old": "old", "fell": "fell", "told": "They", "two": "two"}),
        dict(id="b2", voice="lena", text="It took one night.", post=0.80, marks={"onen": "one"}),
        dict(id="b3", voice="lena", text="Nobody saw who built it. ... But there are fingerprints in the stone.", post=0.75, marks={"saw": "saw", "prints": "fingerprints"}),
        dict(id="g1", voice="lena", text="Grandpa wasn't even surprised. He says that's how we got the old one.", post=0.60, marks={"grandpa": "Grandpa", "says": "says"}),
        dict(id="g2", voice="lena", text="A long time ago, a man in green came down the mountain. He'd build them a bridge. ... And all he wanted was the first soul to cross it.", post=0.60, marks={"long": "long", "green": "green", "build": "build", "soul": "soul"}),
        dict(id="g3", voice="lena", text="So they sent a goat.", post=1.15, marks={"sent": "sent", "goat1": "goat"}),
        dict(id="g4", voice="lena", text="The whole village laughed about that. For eight hundred years. ... He didn't.", post=0.95, marks={"laughed": "laughed", "eight": "eight", "didnt": "He"}),
        dict(id="n1", voice="lena", text="So this time, nobody goes first. Not the mayor. Not the mailman. ... Not even my goat.", post=0.60, marks={"mayor": "mayor", "mailman": "mailman", "even": "even"}),
        dict(id="n2", voice="lena", text="My school is on the other side. ... So honestly? I'm fine with it.", post=0.80, marks={"school": "school", "honestly": "honestly"}),
        dict(id="s1", voice="lena", text="But last night, it snowed. And this morning, there were tracks on the bridge.", post=0.60, marks={"snowed": "snowed", "tracks": "tracks"}),
        dict(id="s2", voice="lena", text="A shoe. ... A hoof. ... A shoe. ... A hoof.", post=0.55, marks={"shoe1": "shoe", "hoof1": "hoof", "shoe2": "shoe@2", "hoof2": "hoof@2"}),
        dict(id="s3", voice="lena", text="And I thought, Toni! You stupid, stupid goat.", post=0.55, marks={"toni": "Toni", "stupid": "stupid"}),
        dict(id="s4", voice="lena", text="But Toni has four hooves. ... And no shoes.", post=0.65, marks={"four": "four", "noshoes": "no"}),
        dict(id="s5", voice="lena", text="And the tracks only go one way. ... This way.", post=0.85, marks={"oneway": "one", "this": "This"}),
        dict(id="e1", voice="lena", text="We were so busy watching who would go over. ... Nobody asked who might come back.", post=0.70, marks={"busy": "busy", "asked": "asked", "back": "back"}),
        dict(id="e2", voice="lena", text="They go past the church. Past the bakery. ... And they stop at our barn.", post=1.10, marks={"church": "church", "bakery": "bakery", "barn": "barn"}),
        dict(id="m1", voice="green", text="Good morning. ... I'm here about the goat.", post=0.55, marks={"good": "Good", "about": "about"}),
        dict(id="tip", hold=2.0),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
