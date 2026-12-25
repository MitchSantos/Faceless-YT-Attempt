"""Nightmare Minutes EP56: The Queen of the Sea Knocked. A told story, no gore; nobody is hurt on screen.
Folklore (docs/horror/SLATE.md, story 56): Nyai Roro Kidul, the Queen of the Southern Sea, Java. Green is her colour, visitors are asked not to wear it on the beach, and a hotel on that coast keeps a room for her.
The manager and what he answers are ours. She is a queen, not a monster: she is only seen from behind, and she knocks.
Green is whatever is hers."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

SX, LX, WX, FX = 60.0, 100.0, 150.0, 220.0                      # as in kidul.py
BX0, BT, YM = -1.42, 0.60, 3.15
HY = 2.79                                                       # the pillow he takes
PRESS = (-0.42, 2.84)                                           # where my hand presses the sheet
KNOCK = (0.150, 1.415)                                          # where she knocks


def look(p, q, ln, *cut, roll=0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def path(t, *keys):
    """keys: (time, value or tuple), eased between."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t < b:
            u = ease(t, a, b)
            return tuple(p + (q - p) * u for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * u
    return keys[-1][1]


SHOTS = (("0", "a2-0.15", "hook"), ("a2-0.15", "a3-0.15", "room"), ("a3-0.15", "a4-0.15", "smooth"), ("a4-0.15", "a5-0.15", "wet"), ("a5-0.15", "two-0.35", "keys"), ("two-0.35", "a6-0.15", "sign"), ("a6-0.15", "b1-0.20", "wave"),
         ("b1-0.20", "b3-0.15", "rack"), ("b3-0.15", "so-0.15", "none"), ("so-0.15", "b4-0.20", "wear"), ("b4-0.20", "prove-0.20", "sleep"), ("prove-0.20", "b5-0.20", "smug"), ("b5-0.20", "b6-0.20", "sea"),
         ("b6-0.20", "b7-0.20", "stairs"), ("b7-0.20", "and-0.15", "queen"), ("and-0.15", "occ-0.20", "knock"), ("occ-0.20", "k1", "occ"), ("k1", "k2", "hair"), ("k2", "c1-0.10", "deep"),
         ("c1-0.10", "c2-0.15", "morn"), ("c2-0.15", "c3-0.20", "tag"), ("c3-0.20", "c4-0.20", "front"), ("c4-0.20", "end", "last"))
HITS = (0.04, 0.35, 0.65)                                       # door_three


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)), (SHOTS[-1][2], T(SHOTS[-1][0]), T("end")))


def rap(t, t0):
    """How far the knuckles are from the door (0 .. 1) while somebody knocks three times from t0 on."""
    d = 1.0
    for h in HITS:
        q = t - (t0 + h)
        d = min(d, 0.0 if 0 <= q < 0.03 else (min(1.0, -q / 0.11) if q < 0 else min(1.0, (q - 0.03) / 0.13)))
    return d * d * (3 - 2 * d)


def build(st):
    import bpy
    import birch as BI
    import kidul as M
    import nstage
    sf = nstage.load_sf()
    rng = random.Random(4)
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 2600
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it (and as the water shows it), and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    nt.links.new(mx.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.co, st.rm, st.sea, st.sta, st.lob, st.wav, st.fr = M.Corridor(m), M.Room(m), M.Sea(m, rng), M.Stairs(m), M.Lobby(m), M.Wave(m), M.Front(m)
    st.lob.rack.location.x = 0.72
    st.qn, st.tr, st.bs, st.dp, st.cr = M.Queen(m), M.Train(m), M.Boss(m), M.Deep(m), M.Creep(m)
    st.caus, st.causW = M.caustic(sc)
    st.hl, st.hr = M.myhand("myl", m, -1), M.myhand("myr", m, 1)
    st.soak = M.Film("soak", m, BX0 + 0.25, 0.55, 2.38, 3.55, BT + 0.0265, 0.010, "soak")
    st.floor = M.Film("rmfilm", m, -1.52, 1.68, 0.2, 4.95, 0.004, 0.022)
    st.shells = []
    for k, (x, y, a, s, key) in enumerate(((-0.10, 2.74, 0.6, 0.034, "shellm"), (-0.72, 3.12, 2.4, 0.026, "shellm"), (-0.02, 3.18, 4.0, 0.020, "gld"))):
        e = M.H.empty("sh", None, (x, y, BT + 0.026))
        e.rotation_euler = (0.06, 0.05, a)
        M.scallop(f"sh{k}", m[key], e, s)
        st.shells.append((e, (x, y, BT + 0.026)))
    st.tag = M.nametag(m, "tg")
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.words = BI.words(EP["slug"], ("occ",))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transparent_max_bounces = 48
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import bpy
    import birch as BI
    import kidul as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    M4 = f["cam"]
    CM, cam = M4.to_3x3(), tuple(M4.translation)
    Dv = lambda x, y, z: CM @ V3((x, y, z))                     # noqa: E731
    at = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    blink = 1 - max(0.0, 1 - abs((t % 3.7) - 1.9) / 0.09)
    jaw = BI.talk(st.words, t)
    warm, pale, teal, green = (1.0, 0.76, 0.50), (1.0, 0.90, 0.74), (0.35, 0.78, 0.85), (0.34, 1.0, 0.62)
    # ------------------------------------------------ light
    day = w in ("room", "smooth", "wet", "morn", "tag")
    lob = w in ("keys", "sign", "rack", "none", "wear")
    if day:
        st.sky((0.55, 0.72, 0.78), (0.18, 0.34, 0.52), 1.0), BI.mist((0.50, 0.60, 0.62))
        d, en, hue, exp, amb = (-0.30, -0.75, -0.42), 5.0, (1.0, 0.86, 0.66), 0.32, 1.0
    else:
        st.sky((0.040, 0.092, 0.118), (0.010, 0.022, 0.044), 1.0), BI.mist((0.045, 0.095, 0.120))
        d, en, hue, exp, amb = (-0.10, -1, -0.24), 0.0, (0.60, 0.78, 1.0), 0.45, 1.0
        if w == "wave":
            d, en, exp, amb = (-0.3, -1, -0.55), 3.0, 0.9, 1.4
        elif w == "sea":
            en, exp, amb = 1.3, 0.95, 1.4
        elif w == "front":
            d, en, exp, amb = (0.5, 0.75, -0.55), 0.9, 0.9, 1.5
        elif w in ("sleep", "smug", "occ"):
            d, en, exp = (-0.30, -0.75, -0.42), 0.7, 0.62
        elif w == "deep":
            exp = 0.95
        elif lob:
            exp = 0.35
    st.amb.default_value = amb
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = en, hue, 0.03
    st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = exp
    for k in range(4):
        fill(st, k, (0, 0, -300), (0, 0, -301), 1.0, 0.0, (1, 1, 1))
    st.caus.data.energy = 0.0
    # ------------------------------------------------ everything away, then what this shot needs
    st.qn.hide(), st.bs.hide(), st.tr.set(), st.cr.set(), st.dp.set(on=False), st.hl.place(), st.hr.place(), st.soak.set(), st.floor.set(), st.co.film.set(), st.wav.set()
    st.tag.matrix_world = M.FAR
    for e, p in st.shells:
        e.location = p if w == "wet" else (0, 0, -300)
    still = 0.0 if w in ("smug", "occ", "deep") else (1 - ease(t, T("stop") - 0.10, T("stop") + 0.55) if w == "sea" else 1.0)
    inroom = day or w in ("sleep", "smug", "occ", "deep")
    st.sea.set(t, still, cam, None, not day, inroom or w == "sea")
    st.sea.stars.location = cam if w in ("wave", "sea", "front") else (0, 0, -900)
    if w in ("wave", "sea", "front"):
        st.sea.moon.set(cam, {"wave": (0.10, 1, 0.42), "sea": (0.10, 1, 0.24), "front": (-0.30, 1, 0.545)}[w], {"wave": 0.050, "sea": 0.034, "front": 0.030}[w], 0.38)
    st.rm.bed.set("open" if w == "wet" else "made")
    st.rm.set(t, {"smug": 0.10, "occ": 0.0, "deep": 0.7}.get(w, 1.0), {"sleep": 9.0, "smug": 9.0, "occ": 9.0}.get(w, 0.0), 1.0 if day else 0.0, cam)
    st.sta.lamp.data.energy = 0.0
    lamp, strip, col = 0.0, 0.0, (1.0, 0.66, 0.34)
    if w in ("hook", "last"):
        lamp, strip, col = 24.0, 0.9, (0.30, 1.0, 0.62)
    elif w in ("queen", "knock"):
        lamp, strip = 5.0, 1.0
    elif w == "hair":
        q = ease(t, t0 + 0.25, t0 + 1.0)
        lamp, strip, col = 5.0 * (1 - q), 1.0 + 0.5 * q, tuple(a + (b - a) * q for a, b in zip((1.0, 0.66, 0.34), (0.20, 1.0, 0.60)))
    st.co.set(t, lamp, 0.0, strip, col)
    if lob or w in ("stairs", "sleep", "smug", "occ"):
        st.m["opalk"].inputs["Emission Strength"].default_value = 2.0
    # ------------------------------------------------ the corridor
    if w in ("hook", "last"):
        fill(st, 0, (0.2, -3.0, 2.3), (0, 0, 0.9), 0.8, 9, (1.0, 0.82, 0.58)), fill(st, 1, (0.5, -1.1, 0.5), (0, 0, 0.25), 0.4, 1.6, green)
        dd = 0.55 + 0.50 * u if w == "hook" else path(t, (T("wo") - 0.1, 0.02), (T("end"), 0.55))
        st.co.film.set(lambda x, y, n: (dd - abs(y) + 0.35 * n - 0.45 * x * x) / 0.12 if w == "hook" or t > T("wo") - 0.1 else 0 * x - 1, t)
    if w == "last":
        k0 = T("kn")
        q = ease(t, t0 + 0.05, k0 - 0.12) * (1 - ease(t, k0 + 0.75, k0 + 1.25))
        away = rap(t, k0)
        p = V3((KNOCK[0] + 0.01, -0.112 - 0.062 * away, 1.330)).lerp(V3((0.46, -0.62, 0.90)), 1 - q)
        st.hr.set((0.98, 1.02, 1.05, 1.08), 0.80)
        st.hr.place(G(p, V3((-0.30, 0.88, 0.36 + 0.16 * away)), V3((-0.30, 0.28, -0.90))))
        fill(st, 2, (0.55, -0.85, 1.75), (0.1, -0.05, 1.35), 0.3, 2.6, pale)
    # ------------------------------------------------ her room by day
    if day:
        dim = {"wet": 0.60, "tag": 0.42}.get(w, 1.0)
        fill(st, 0, (0.1, 4.7, 1.5), (-0.4, 2.5, 0.8), 1.8, 70 * dim, (0.85, 0.95, 1.0)), fill(st, 1, (0.4, 0.6, 2.5), (-0.4, 3.2, 0.6), 1.4, 40 * dim, (1.0, 0.92, 0.80))
    if w == "smooth":                                           # my hands stroke the cover flat
        k = 0.5 - 0.5 * C(min(PI * 2, max(0.0, u - 0.05) / (t1 - t0) * 2.6 * PI))
        for h, s, a in ((st.hl, -1, 0.0), (st.hr, 1, 1.0)):
            p = V3((-0.36 + s * (0.150 + 0.20 * k), 2.70 + 0.05 * S(PI * k), BT + 0.026 + 0.019))
            h.set((0.10, 0.07, 0.08, 0.13), 0.18)
            h.place(G(p, V3((s * (0.10 + 0.25 * k), 0.95, -0.030)), V3((0, -0.03, -1))))
    if w == "wet":
        pr = ease(t, T("wetw") - 0.55, T("wetw") - 0.10)
        r = 0.26 * ease(t, T("wetw") - 0.14, T("wetw") + 0.75)
        X, Y = PRESS
        st.soak.set(lambda x, y, n: (0.055 + r - ((x - X) ** 2 + (y - Y) ** 2) ** 0.5 + 0.10 * n) / 0.05, 0.0, 0.86)
        up = 1 - pr
        p = V3((X + 0.02, Y - 0.105, BT + 0.049 + 0.17 * up))
        st.hr.set((0.06 + 0.2 * up, 0.04 + 0.2 * up, 0.05 + 0.2 * up, 0.09 + 0.2 * up), 0.16)
        st.hr.place(G(p + V3((0.06, -0.12, 0)) * up, V3((-0.10, 0.99, -0.05 - 0.25 * up)), V3((0, -0.05 - 0.25 * up, -1))))
    if w in ("morn", "tag"):
        st.floor.set(lambda x, y, n: (0.55 + 1.0 * n - 0.35 * abs(x - 0.6) - 0.10 * abs(y - 2.0)) / 0.10, 0.15 * t, 0.70)
    if w == "tag":
        px, py, pz = BX0 + 0.33, YM - 0.36, BT + 0.075 + 0.077
        st.tag.matrix_world = tr((px, py, pz + 0.004)) @ rot(0.72, 4, "Z") @ rot(-PI / 2 + 0.10, 4, "X")
        e = st.shells[1][0]
        e.location, e.rotation_euler = (px - 0.085, py - 0.045, pz + 0.004), (0.05, -0.05, 1.0)
        lit = V3((px, py, pz))
        fill(st, 2, tuple(lit + V3((0.35, -0.55, 0.55))), tuple(lit), 0.4, 4, pale)
    # ------------------------------------------------ the lobby
    if lob:
        fill(st, 0, (LX - 1.0, -0.6, 2.6), (LX, 1.0, 1.3), 1.0, 70, pale), fill(st, 1, (LX + 1.4, 0.9, 2.4), (LX, 2.4, 1.6), 0.8, 34, (1.0, 0.86, 0.66))
        a = T("col") - 0.30
        q = 0.0 if w == "rack" and t < a else (min(1.0, ((t - a) / 0.75) ** 1.7) if w == "rack" else 1.0)
        st.lob.set(q)
        for k, j in enumerate(st.lob.jk):                       # they swing when the cover is gone
            s = max(0.0, t - a - 0.35) if w == "rack" else 9.0
            j.matrix_local = tr((-0.42 + 0.168 * k, 0, 1.690)) @ rot(-0.98 + 0.03 * S(5 * k), 4, "Z") @ rot(0.10 * S(6.0 * s + 0.5 * k) * math.exp(-1.3 * s) * (s > 0), 4, "X")
    if w == "rack":
        st.bs.wear(False), st.bs.tie(t)
        q = ease(t, T("uni") - 0.35, T("uni") + 0.15)
        dn = ease(t, T("col") - 0.32, T("col") + 0.02)          # he takes the cover by its edge, pulls, and shows what was under it
        p = ease(t, T("col") + 0.10, T("col") + 0.55)
        h1 = V3((LX - 0.13, 0.50, 0.86)).lerp(V3((LX - 0.072, 0.345, 1.43)), q).lerp(V3((LX - 0.10, 0.30, 1.16)), dn).lerp(V3((LX + 0.12, 0.22, 1.06)), p)
        st.bs.g.hands[1].set(tuple(x + 0.75 * q for x in (0.20, 0.24, 0.28, 0.32)) if p < 0.5 else (0.25, 0.28, 0.32, 0.36), 0.25)
        F = V3((0.10, -0.25, -0.95)).lerp(V3((0.93, -0.12, 0.30)), q).lerp(V3((0.86, -0.30, -0.10)), dn).lerp(V3((0.80, -0.58, -0.05)), p)
        st.bs.g.pose(at(LX - 0.36, 0.62, 0.06), hint=(0.10, 0.30, -0.95), hands=(("swing", 0.0), G(h1, F, V3((-0.90, 0.20, 0.0)).lerp(V3((0.06, 0.98, 0.05)), q).lerp(V3((-0.10, -0.55, 0.80)), p))), nod=-0.03, turn=0.10 + 0.32 * q * (1 - p), tilt=0.05 * p)
        st.bs.g.look(0.12 * q * (1 - p), 0.0, 0.92 * blink, 0.0)
        fill(st, 2, (LX - 0.83, -0.55, 1.75), (LX - 0.36, 0.62, 1.5), 0.5, 13, pale)
    if w == "wear":
        st.bs.wear(True), st.bs.tie(t)
        q = ease(t, t0 + 0.25, t0 + 0.75)
        lp_ = lambda s: V3((LX - 0.26 + s * (0.110 + 0.012 * S(7 * u)), 0.62 - 0.168, 1.175 - 0.02 * S(7 * u) * (1 - q)))    # noqa: E731
        st.bs.g.hands[0].set((0.75, 0.80, 0.85, 0.9), 0.55), st.bs.g.hands[1].set((0.75, 0.80, 0.85, 0.9), 0.55)
        hh = [G(lp_(s) + V3((s * 0.070, -0.006, -0.040)), V3((-s * 0.80, -0.30, 0.42)), V3((-s * 0.30, 0.94, 0.08))) for s in (-1, 1)]
        st.bs.g.pose(at(LX - 0.26, 0.62, 0.04), hands=hh, nod=-0.06 * q, turn=-0.05 + 0.10 * q, tilt=-0.03)
        st.bs.g.look(0.05, 0.02, (0.92 - 0.18 * q) * blink, 0.0)
        fill(st, 2, (LX - 0.72, -0.45, 1.75), (LX - 0.26, 0.62, 1.5), 0.5, 13, pale)
    # ------------------------------------------------ a wave
    if w == "wave":
        st.wav.set(t, 0.35 + 0.65 * ease(t, t0 - 0.3, t1 + 0.1))
        fill(st, 0, (WX - 3, -3, 2.6), (WX, 0, 0.8), 1.5, 90, (0.5, 0.95, 0.90))
    # ------------------------------------------------ he sleeps in her bed
    if w in ("sleep", "smug", "occ"):
        br = 0.006 * S(1.6 * t)
        st.bs.wear(True), st.bs.tie(t)
        LY = st.bs.lying()
        for s, h in ((-1, st.bs.g.hands[0]), (1, st.bs.g.hands[1])):
            h.set((0.32, 0.30, 0.32, 0.36), 0.30)
        hh = [G(V3((-0.44 + 0.03 * s, HY + s * 0.140, BT + 0.372 + 0.012 * s + br)), V3((0.18, -s * 0.96, -0.12)), V3((0.05, -s * 0.12, -0.99))) for s in (-1, 1)]
        one = ease(t, T("occ") - 0.35, T("occ") - 0.12) if w == "occ" else 0.0
        st.bs.g.pose(LY, hands=hh, hint=(0.95, 0.10, -0.25), feet=((-0.085, 0.070, 0.0, 0.12), (0.095, 0.070, 0.0, 0.05)), nod=0.26, turn=(0.30 if w != "sleep" else 0.0) + 0.10 * one)
        st.bs.g.look(0.25 * one, 0.0, {"sleep": 0.06, "smug": path(t, (T("prove") + 0.9, 0.50), (T("prove") + 1.4, 0.10)), "occ": 0.06 + 0.70 * one}[w], 0.62 * jaw)
        fill(st, 0, (0.1, 4.7, 1.7), (-0.4, 2.5, 0.8), 1.8, 34, teal), fill(st, 1, (1.1, 4.2, 1.9), (-0.8, 3.1, 0.7), 0.8, 26, (1.0, 0.72, 0.42))
        fill(st, 2, (-0.35, 1.95, 1.75), (-1.05, HY, 0.92), 0.5, 7.0 if w != "sleep" else 5.0, pale)
        if w == "sleep":
            fill(st, 3, (0.6, 0.6, 2.5), (-0.2, 2.8, 0.7), 1.2, 16, warm)
    # ------------------------------------------------ the terrace
    if w == "sea":
        fill(st, 0, (0.1, 4.6, 2.4), (0, 6.9, 0.9), 0.6, 9, (1.0, 0.74, 0.46))
    # ------------------------------------------------ the stairs
    if w == "stairs":
        s = 2.5 + 0.86 * u + 0.16 * S(2.6 * u)                  # it comes up in small pulls
        st.sta.lamp.data.energy = 26
        st.tr.set(st.sta.path, min(12.6, s + 4.9), s, (0.34, 0.42), t), st.cr.set(st.sta.wpath, 0.0, s + 0.9, 0.72, t)
        fill(st, 0, (SX - 0.3, -1.8, 2.3), (SX, 1.2, 0.6), 0.8, 24, (0.55, 0.95, 0.85))
    # ------------------------------------------------ the queen
    if w in ("queen", "knock", "hair"):
        y = -0.74 - 1.75 * (1 - ease(t, t0 - 0.9, t1 - 0.05)) if w == "queen" else -0.74
        X = at(0.0, y, PI, 0.0)
        fl = 0.0 if w != "hair" else ease(t, t0 + 0.30, t1 + 0.3)
        kn = T("knk")
        hh = None
        if w == "knock":
            q = ease(t, t0 - 0.2, kn - 0.14) * (1 - ease(t, kn + 0.95, kn + 1.90))
            away = rap(t, kn)
            p = V3((0.27, y + 0.02, 0.86)).lerp(V3((KNOCK[0], -0.110 - 0.060 * away, KNOCK[1])), q)
            st.qn.arms[0].h.set((0.95, 1.0, 1.04, 1.08), 0.75)
            hh = G(p, V3((0.05, 0.30, -0.95)).lerp(V3((-0.12, 0.94, 0.30 + 0.15 * away)), q), V3((-1, 0, 0)).lerp(V3((-0.25, 0.28, -0.93)), q))
        st.qn.pose(X, False, hands=(hh, None))
        st.qn.flow(X, t, 0.85 * fl)
        st.tr.set(M.straight(0, y - 0.20, -6.0), 0.0, 3.2, (0.30, 0.52), t, 0.05 + 0.10 * fl)
        dd = 4.2 + 0.4 * u
        st.co.film.set(lambda x, yy, n: (dd - abs(yy) + 0.35 * n - 0.4 * x * x) / 0.2, t)
        fill(st, 0, (-0.6, -2.4, 2.3), (0, y, 1.0), 0.7, 17 + 22 * fl, (0.45, 0.95, 0.80)), fill(st, 1, (0.85, y + 0.40, 2.0), (0, y, 1.4), 0.4, 7 * (1 - fl), (1.0, 0.78, 0.50))
        if w == "knock":
            fill(st, 2, (0.75, -0.75, 1.75), (0.15, -0.05, 1.40), 0.3, 3.0, pale)
        if w == "hair":
            fill(st, 2, (0, -0.12, 0.10), (0, -2.0, 0.6), 0.6, 16 * fl, green), fill(st, 3, (0, -0.16, 2.0), (0, -1.6, 1.2), 0.7, 12 * fl, green)
    # ------------------------------------------------ the room under the sea
    if w == "deep":
        k = ease(t, t0 - 0.3, t0 + 0.9)
        st.bs.wear(True), st.bs.tie(t, 1.0)
        for h in st.bs.g.hands:
            h.set((0.20, 0.18, 0.20, 0.26), 0.25)
        X = at(-0.86, HY + 0.10, PI / 2, 0.135 + 0.04 * k + 0.02 * S(1.3 * t))
        hh = [G(V3((-0.45 + 0.05 * S(1.4 * t + s), HY + 0.10 + s * 0.42, 1.35 + 0.06 * S(1.7 * t + 2 * s) + 0.03 * k)), V3((0.80, s * 0.50, 0.34)), V3((0, 0.1 * s, -1))) for s in (-1, 1)]
        st.bs.g.pose(X, hands=hh, nod=-0.06, turn=path(t, (t0 + 0.2, 0.35), (t0 + 1.5, -0.45)), tilt=0.05 * S(1.4 * t), feet=((-0.085, -0.70, 0.40, 0.0), (0.085, -0.70, 0.40, 0.0)), drop=0.0)
        st.bs.g.look(path(t, (t0 + 0.1, 0.2), (t0 + 1.2, -0.3)), 0.06, 1.25, 0.10 * k)
        st.dp.set(t, M4)
        s = 1.2 + 1.55 * u
        st.tr.set(M.ribbonway(t), s + 1.6, max(0.0, s - 1.6), (0.18, 0.40), t, 0.07)
        st.causW.default_value = 0.9 * t
        st.caus.matrix_world = tr((0.2, 3.6, 2.75)) @ V3((-0.25, -0.15, -1)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.caus.data.energy = 420
        fill(st, 0, (0.4, 4.8, 2.0), (-0.6, 3.0, 0.7), 1.6, 95, (0.30, 0.95, 0.75)), fill(st, 1, (1.2, 0.6, 2.2), (-0.6, 3.0, 0.9), 1.0, 42, (0.5, 1.0, 0.8))
        fill(st, 2, (0.0, 2.0, 1.15), (-0.86, HY + 0.10, 1.80), 0.35, 6.5, (0.75, 1.0, 0.82))
    # ------------------------------------------------ the house in the water
    st.fr.set(t, w == "front")
    bpy.context.view_layer.update()
    d = st.cam_o.data.dof
    d.focus_distance = focus(st, f)
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * {"hook": 1.6, "last": 1.6, "keys": 1.6, "sign": 1.6, "tag": 1.5, "wave": 2.0, "rack": 1.6, "stairs": 2.0, "room": 2.0, "morn": 2.0, "deep": 2.0}.get(w, 1.0)


FOCUS = dict(hook=(0, 0, 1.1), last=(0.1, -0.05, 1.35), room=(-0.6, 2.9, 0.7), smooth=(-0.36, 2.78, 0.64), wet=(PRESS[0], PRESS[1], 0.63), keys=(LX - 0.036, 2.50, 1.64), sign=(LX + 0.62, 2.54, 1.86), wave=(WX, -0.3, 1.4), rack=(LX - 0.1, 0.5, 1.4), none=(LX + 0.4, 0.6, 1.3),
             wear=(LX - 0.26, 0.48, 1.6), sleep=(-0.7, 3.0, 0.8), smug=(-1.06, HY, 0.96), occ=(-1.06, HY, 0.96), stairs=(SX, 1.6, 0.9), deep=(-0.85, HY + 0.1, 1.45), morn=(-0.6, 2.9, 0.7), tag=(BX0 + 0.33, YM - 0.36, BT + 0.155))


def focus(st, f):
    from mathutils import Vector as V3
    w, t0, t1 = shot(st.T, f["t"])
    d = lambda P: max(0.12, -(f["cam"].inverted() @ V3(P)).z)   # noqa: E731
    if w in ("queen", "hair"):
        return d((0, -0.62, 1.3))
    if w == "knock":
        return d((0.15, -0.10, 1.42))
    if w == "sea":
        return 28.0
    if w == "front":
        return 46.0
    return d(FOCUS[w])


def movers(st):
    import kidul as M
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(queen=[o for o in st.qn.objs() if "_long" not in o.name], hall=mesh(st.co.root), bed=mesh(st.rm.bed.root), boss=[o for o in st.bs.g.parts() if o.type in ("MESH", "CURVE")], lobby=mesh(st.lob.root), mine=mesh(st.hl.root, st.hr.root), room=mesh(st.rm.root)), ("co_f", "soak", "rmfilm", "dp_", "qt", "qc", "qn_", "sh")


ONE, AIR = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.06, fadein=0.03)
EP = dict(
    slug="occupied", look="kidul", build=build, animate=animate, focus=focus, movers=movers, live=True, bed_vol=0.92,
    pairs=[("queen", "hall"), ("mine", "hall"), ("mine", "bed"), ("boss", "lobby"), ("boss", "bed")],
    choices=[], black_from=None, cap_y=[("c3-0.20", "c4-0.20", 300)],
    say=[
        dict(id="a1", text="There's one room in our hotel you can't book.", pre=0.45, post=0.45), dict(id="a2", text="It belongs to the Queen of the Southern Sea.", post=0.50),
        dict(id="a3", text="I've made her bed every morning for nine years.", post=0.40), dict(id="a4", text="Nobody has ever slept in it. But every morning, the sheets are wet.", post=0.60, marks={"wetw": "wet"}),
        dict(id="a5", text="We have two rules. Nobody rents her room. And nobody wears green.", post=0.40, marks={"two": "nobody@2"}), dict(id="a6", text="Green is hers.", gain=1.12, post=0.75),
        dict(id="b1", text="Then we got a new manager. He ordered new uniforms.", post=0.35, marks={"uni": "ordered"}), dict(id="b2", text="Guess what color.", post=1.10, marks={"col": "color"}),
        dict(id="b3", text="Nobody would put one on. So he did.", gain=1.2, post=0.65, marks={"so": "so"}),
        dict(id="b4", text="And that night, he slept in her bed. To prove it was just a story.", gain=1.25, post=0.75, marks={"prove": "to"}),
        dict(id="b5", text="At midnight, the waves stopped.", post=1.05, marks={"stop": "stopped"}),
        dict(id="b6", text="Then I heard it on the stairs. Like a long, wet dress.", gain=1.12, post=0.75), dict(id="b7", text="She went to her own door. And she knocked.", post=0.12, marks={"and": "and"}),
        dict(id="knk", hold=1.35),
        dict(id="occ", text="Occupied.", voice="boss", post=0.55),
        dict(id="k1", hold=1.75), dict(id="k2", hold=2.45),
        dict(id="c1", text="In the morning, the room was empty. The bed was made.", post=0.55), dict(id="c2", text="I didn't make it.", post=0.85),
        dict(id="c3", text="They say the people she takes aren't dead. They just work for her.", post=0.80, marks={"just": "just"}),
        dict(id="c4", text="So now, I knock first.", post=0.15), dict(id="kn", hold=1.30),
        dict(id="wo", text="Occupied.", voice="boss2", gain=0.66, post=0.10), dict(id="k9", hold=0.45),
    ],
    spoken={},
    camera=[
        ("0", *look((0.10, -4.30, 1.18), (0, 0, 1.00), 27, "cut")), ("a2-0.15", *look((0.06, -3.45, 1.02), (0, 0, 0.96), 27)),
        ("a2-0.15", *look((1.10, 0.35, 1.66), (-0.72, 4.1, 0.98), 19, "cut")), ("a3-0.15", *look((0.95, 0.62, 1.60), (-0.72, 4.1, 0.95), 20)),
        ("a3-0.15", *look((-0.32, 1.92, 1.46), (-0.38, 3.05, 0.56), 26, "cut")), ("a4-0.15", *look((-0.32, 2.00, 1.42), (-0.38, 3.05, 0.56), 27)),
        ("a4-0.15", *look((-0.20, 2.02, 1.30), (-0.38, 2.93, 0.58), 30, "cut")), ("a5-0.15", *look((-0.24, 2.18, 1.14), (-0.38, 2.92, 0.60), 32)),
        ("a5-0.15", *look((LX - 0.30, 1.42, 1.78), (LX - 0.20, 2.55, 1.74), 30, "cut")), ("two-0.35", *look((LX - 0.08, 1.85, 1.68), (LX - 0.040, 2.55, 1.645), 36)),
        ("two-0.35", *look((LX + 0.50, 1.15, 1.80), (LX + 0.62, 2.55, 1.84), 34, "cut")), ("a6-0.15", *look((LX + 0.54, 1.42, 1.82), (LX + 0.62, 2.55, 1.85), 36)),
        ("a6-0.15", *look((WX + 0.3, -4.9, 0.72), (WX + 0.1, 0.6, 1.10), 28, "cut")), ("b1-0.20", *look((WX + 0.2, -4.2, 0.74), (WX + 0.1, 0.6, 1.25), 28)),
        ("b1-0.20", *look((LX + 0.08, -1.78, 1.42), (LX + 0.12, 1.0, 1.20), 30, "cut")), ("b3-0.15", *look((LX + 0.10, -1.50, 1.42), (LX + 0.14, 1.0, 1.20), 30)),
        ("b3-0.15", *look((LX - 0.28, -0.75, 1.45), (LX + 0.69, 0.95, 1.18), 28, "cut")), ("so-0.15", *look((LX - 0.20, -0.60, 1.45), (LX + 0.69, 0.95, 1.20), 29)),
        ("so-0.15", *look((LX - 0.10, -0.62, 1.50), (LX - 0.25, 0.62, 1.40), 34, "cut")), ("b4-0.20", *look((LX - 0.12, -0.40, 1.52), (LX - 0.25, 0.62, 1.43), 36)),
        ("b4-0.20", *look((1.00, 0.55, 1.62), (-0.72, 3.5, 0.92), 21, "cut")), ("prove-0.20", *look((0.80, 0.85, 1.55), (-0.76, 3.4, 0.90), 22)),
        ("prove-0.20", *look((-0.02, HY - 0.16, 1.86), (-0.94, HY, 0.92), 33, "cut")), ("b5-0.20", *look((-0.10, HY - 0.14, 1.84), (-0.96, HY, 0.92), 35)),
        ("b5-0.20", *look((-0.50, 5.55, 1.70), (0.6, 30, -4.6), 23, "cut")), ("b6-0.20", *look((-0.45, 6.05, 1.68), (0.8, 30, -4.4), 23)),
        ("b6-0.20", *look((SX + 0.12, -2.6, 1.30), (SX, 1.6, 0.95), 24, "cut")), ("b7-0.20", *look((SX + 0.08, -2.0, 1.45), (SX, 1.6, 1.25), 24)),
        ("b7-0.20", *look((0.34, -4.6, 1.42), (0.0, 0, 1.02), 28, "cut")), ("and-0.15", *look((0.30, -3.3, 1.38), (0.0, 0, 1.08), 29)),
        ("and-0.15", *look((0.60, -1.62, 1.60), (0.06, -0.15, 1.43), 33, "cut")), ("occ-0.20", *look((0.56, -1.52, 1.58), (0.07, -0.15, 1.44), 34)),
        ("occ-0.20", *look((-0.30, HY - 0.10, 1.78), (-1.00, HY, 0.92), 38, "cut")), ("k1", *look((-0.34, HY - 0.08, 1.76), (-1.01, HY, 0.92), 40)),
        ("k1", *look((0.10, -3.15, 1.30), (0.0, 0, 1.12), 29, "cut")), ("k2", *look((0.06, -2.75, 1.28), (0.0, 0, 1.15), 29)),
        ("k2", *look((0.95, 1.25, 1.36), (-0.75, 3.25, 1.10), 24, "cut")), ("c1-0.10", *look((0.80, 1.45, 1.42), (-0.75, 3.25, 1.14), 25)),
        ("c1-0.10", *look((1.10, 0.35, 1.66), (-0.72, 4.1, 0.98), 19, "cut")), ("c2-0.15", *look((0.88, 0.75, 1.56), (-0.74, 4.0, 0.92), 21)),
        ("c2-0.15", *look((-0.76, 2.40, 1.05), (-1.07, 2.80, 0.750), 40, "cut")), ("c3-0.20", *look((-0.82, 2.48, 0.99), (-1.08, 2.80, 0.752), 42)),
        ("c3-0.20", *look((FX, -47, 2.2), (FX, 0, 4.6), 36, "cut")), ("just-0.35", *look((FX, -45, 2.2), (FX, 0, 1.6), 38)), ("c4-0.20", *look((FX, -40, 2.2), (FX, 0, -1.2), 40)),
        ("c4-0.20", *look((-0.26, -1.36, 1.56), (0.06, 0, 1.34), 30, "cut")), ("kn+0.95", *look((-0.22, -1.28, 1.55), (0.06, 0, 1.32), 30)), ("end", *look((0.14, -1.72, 1.36), (0.0, 0, 0.86), 27)),
    ],
    mix=[
        ("hollow_night", "0", "a2-0.15", 0.16, AIR), ("door_seep", "0.05", "3.05", 0.36, ONE), ("lamp_buzz", "0", "a2-0.15", 0.07, AIR),
        ("bay_day", "a2-0.15", "a5-0.15", 0.30, AIR), ("curtain_wind", "a2-0.10", "a3-0.15", 0.12, AIR), ("silk_smooth", "a3+0.05", "a3+2.85", 0.34, ONE), ("sheet_soak", "wetw-0.24", "wetw+1.56", 0.55, ONE),
        ("fan_hum", "a5-0.15", "a6-0.15", 0.16, AIR), ("keys_small", "a5+0.55", "a5+1.75", 0.26, ONE),
        ("bay_night", "a6-0.15", "b1-0.20", 0.26, AIR), ("wave_silk", "a6-0.15", "b1-0.20", 0.46, dict(loop=False, fade=0.10, fadein=0.05)),
        ("fan_hum", "b1-0.20", "b4-0.20", 0.18, AIR), ("cover_off", "col-0.32", "col+2.28", 0.62, ONE), ("desk_bell", "so-0.18", "so+2.2", 0.26, ONE),
        ("bay_night", "b4-0.20", "b5-0.20", 0.18, AIR), ("bed_creak", "b4-0.05", "b4+2.9", 0.20, ONE), ("old_sleep", "prove-0.20", "b5-0.20", 0.16, AIR),
        ("bay_night", "b5-0.20", "stop-0.10", 0.50, dict(fade=0.12, fadein=0.05)), ("sea_stops", "stop-0.45", "stop+2.3", 0.52, ONE),
        ("wet_dress", "b6-0.10", "b6+5.40", 0.44, ONE), ("lamp_buzz", "b6-0.20", "b7-0.20", 0.08, AIR),
        ("wet_dress", "b7-0.25", "and-0.05", 0.26, dict(loop=False, fade=0.25, fadein=0.02, start=0.6)), ("bangles", "and-0.05", "and+1.2", 0.16, ONE), ("queen_knock", "knk", "knk+3.2", 0.54, dict(loop=False, fade=0.5, fadein=0.002)),
        ("bed_creak", "occ-0.30", "k1", 0.12, ONE),
        ("air_thick", "k1-0.05", "k1+2.35", 0.62, dict(loop=False, fade=0.3, fadein=0.05)), ("under_room", "k2-0.02", "c1-0.10", 0.56, dict(fade=0.05, fadein=0.02)), ("pull_under", "k2-0.32", "k2+2.0", 0.34, ONE),
        ("bay_day", "c1-0.10", "c3-0.20", 0.26, AIR), ("slow_drips", "c1-0.10", "c3-0.20", 0.24, AIR),
        ("hotel_below", "c3-0.20", "c4-0.20", 0.46, dict(fade=0.10, fadein=0.35)),
        ("hollow_night", "c4-0.20", "end", 0.16, AIR), ("lamp_buzz", "c4-0.20", "end", 0.07, AIR), ("door_three", "kn", "kn+2.0", 0.52, ONE), ("under_room", "wo-0.25", "wo+1.35", 0.26, dict(fade=0.4, fadein=0.2)), ("door_seep", "wo-0.05", "end", 0.34, dict(loop=False, fade=0.05, fadein=0.05)),
    ],
    sound=dict(drone=[("0", 0.32), ("a2-0.2", 0.06), ("wetw", 0.30), ("a5-0.1", 0.12), ("a6", 0.26), ("b1-0.2", 0.06), ("b4", 0.24), ("stop", 0.12), ("b6", 0.40), ("b7", 0.46), ("knk", 0.10), ("k1", 0.30), ("k2", 0.42), ("c1-0.1", 0.06), ("c2", 0.24), ("c3", 0.30), ("c4", 0.28), ("wo", 0.42), ("end", 0.32)],
               booms=[("knk+0.04", 0.36), ("k2", 0.42), ("wo", 0.30)], heart=[], sting=[]),
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
