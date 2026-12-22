"""Nightmare Minutes EP03: The Tracks Into the Loch. Told story, no gore.
Folklore: the Scottish kelpie, a water spirit in the shape of a horse; reversed hooves and an ever-wet mane are its signs.
Story card: hoofprints lead into the loch and stop. The hooves of a kelpie are on backwards: it did not go in. It came out."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402


def G(x, y):
    """Height of the shore (the same curve as loch.shore, without Blender)."""
    e = y + 0.55 * math.sin(x * 0.23 + 1) + 0.25 * math.sin(x * 0.71)
    h = -e * 0.062 + 0.0035 * max(-e - 6, 0) ** 1.6 if e < 0 else -e * 0.09
    return h + 0.012 * math.sin(x * 1.9 + y * 1.1) * math.sin(y * 1.7 - x * 0.6)


WX, WY = 34.0, -21.0                       # the window, seen from inside
WZ = G(WX, WY) + 1.42
FX, FY, FZ = 60.0, -32.0, 8.0              # the fireside
DX, DY = 72.0, -32.0                       # the door
E = lambda x, y, h: (x, y, G(x, y) + h)    # noqa: E731


def build(st):
    import bpy
    import detail as D
    import horse
    import loch as Lo
    import nstage
    import village as V
    sf = nstage.load_sf()
    sc = sf.build("dusk", random.Random(5))
    for o in list(bpy.data.objects):
        mt = o.data.materials[0].name if o.type == "MESH" and o.data.materials else ""
        if not (o.name in ("moon", "cam") or mt.startswith("fog")):
            bpy.data.objects.remove(o)
    st.cam_o, st.moon, st.bg = sc.camera, bpy.data.objects["moon"], sc.world.node_tree.nodes["Background"].inputs
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.location, o.scale = (0, 85, 19), (235, 150, 20)
            st.fog = o.data.materials[0].node_tree.nodes["Principled Volume"].inputs
    st.horse = horse.Horse(sc)
    st.gf = Lo.fireside(FX, FY, FZ, random.Random(33))
    st.door = Lo.bolted_door(DX, DY, FZ, random.Random(35))
    dk = D.mat("room", (0.035, 0.028, 0.022), 1.0)

    def room(x, y0, y1, z0, w=3.4, h=2.75):
        c, d = (y0 + y1) / 2, y1 - y0
        for p, q in (((x, y0, z0 + h / 2), (2 * w, 0.1, h)), ((x - w, c, z0 + h / 2), (0.1, d, h)), ((x + w, c, z0 + h / 2), (0.1, d, h)),
                     ((x, c, z0 + h), (2 * w, d, 0.1)), ((x, c, z0 - 0.09), (2 * w, d, 0.1))):
            V.box("room", p, q, dk)
    room(FX, FY - 4.3, FY + 0.7, FZ, 2.9)
    room(DX, DY - 3.2, DY + 0.2, FZ, 2.2, 2.4)
    r = random.Random(12)
    pr = []
    for k in range(21):
        s = 1 if k % 2 else -1
        pr.append((0.05 + 0.115 * s + r.gauss(0, 0.012), -8.1 + 0.425 * k + r.gauss(0, 0.02), r.gauss(0, 4), 0))
    Lo.beach(random.Random(3), pr)
    w = Lo.water()
    st.ripple = Lo.ripple(1.6, 11.5, w.data.materials[0])
    Lo.hills(random.Random(8))
    Lo.reeds(random.Random(6), [(-3.3, 0.55, 90, 0.5), (-4.6, 0.9, 130, 0.7), (4.4, 0.4, 100, 0.55), (6.2, 0.8, 150, 0.8), (-7.5, 0.7, 160, 0.9), (9.5, 0.9, 150, 0.9), (2.9, 1.9, 34, 0.30)])
    Lo.cottage(2.2, -19.5, math.pi - 0.16, random.Random(15))
    g = D.mat("lgrass", (0.075, 0.072, 0.034), 0.9, (0.110, 0.092, 0.050), 3)
    T = [D.tuft(r, g, 40, h, l) for h, l in ((0.26, 0.7), (0.38, 0.6), (0.18, 0.9))]
    for k, t in enumerate(T):
        sp = []
        for _ in range(2600):
            x, y = r.uniform(-24, 24), -10.0 - abs(r.gauss(0, 9)) - 0.6 * math.sin(r.random() * 0.1 + k)
            if abs(x - 2.2) < 4.9 and -22.5 < y < -16.8:
                continue
            sp.append((x, y, G(x, y) - 0.01, r.uniform(0.7, 1.5), r.uniform(0, 6.3), 0))
        D.merged("lgrass", t, sp)
    st.candle = Lo.inside(WX, WY, WZ, random.Random(17))
    for c, q in (((WX, WY - 3.4, WZ), (7, 0.1, 5)), ((WX - 3.4, WY - 1.7, WZ), (0.1, 3.6, 5)), ((WX + 3.4, WY - 1.7, WZ), (0.1, 3.6, 5)), ((WX, WY - 1.7, WZ + 2.0), (7, 3.6, 0.1)),
                 ((WX, WY - 1.7, WZ - 1.45), (7, 3.6, 0.1))):
        V.box("room", c, q, dk)
    st.breath = Lo.breath(WX + 0.125, WY + 0.478, WZ - 0.10)
    st.flame = [o for o in bpy.data.objects if o.name.startswith("flame_c")][0]
    # drops falling from the mane: each one lets go, falls, and starts again
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    o = bpy.context.object
    dm = o.data
    dm.materials.append(bpy.data.materials["drops"])
    bpy.data.objects.remove(o)
    st.drops = []
    for k in range(40):
        q = D.put(dm, 0, 0, -50, (0.0034, 0.0034, 0.008), 0)
        q.name = "falling"
        st.drops.append((q, r.uniform(-0.17, 0.17), -0.36 - 0.55 * r.random(), 0.72 + 0.42 * r.random(), r.uniform(0.9, 2.4), r.random()))
    sc.view_settings.exposure = 0.0
    sc.cycles.volume_step_rate, sc.cycles.volume_max_steps = 6.0, 64
    st.cam_o.data.dof.use_dof = True
    st.sc = sc
    return sc


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def where(T, t):
    """(place, horse) at time t. horse: x, y, heading, neck, nod, yaw, height or None for the ground."""
    if t < T("mane-0.1"):
        return "day", (0.30, 0.75, 78, 8 - 2 * ease(t, 0.7, 2.6), 6, -14 - 50 * ease(t, 0.9, 3.0), None)
    if t < T("b1-0.2"):
        return "day", (0.30, 0.75, 78, 6, 6, -50, None)
    if t < T("c1-0.2"):
        return "day", None
    if t < T("c2-0.2"):
        return "fire", None
    if t < T("c4-0.3"):
        return "day", None
    if t < T("d1-0.2"):
        return "door", None
    if t < T("except-0.12"):
        return "day", (-0.55, -1.55, 66, 12 - 4 * ease(t, T("d1"), T("d1+2.4")), 5, -20 - 14 * ease(t, T("d1+0.4"), T("d1+2.4")), None)
    if t < T("d2-0.3"):
        return "day", (0.90, -1.45, 270, 6, 6, 14, None)
    if t < T("e1-0.25"):
        return "late", (-0.62, -15.15, 42, 10, 8, 0, None)
    n = ease(t, T("e3-0.25"), T("e3+1.6"))
    return "window", (WX + 0.125, WY + 2.03, 0, -5 + 17 * n, 4 - 10 * n, 3 * math.sin(t * 0.7), WZ - 1.48)


def focus(st, f):
    T, t = st.T, f["t"]
    if t < T("mane-0.1"):
        return 6.4
    if t < T("b1-0.2"):
        return 2.95
    if t < T("c1-0.2"):
        return 5.0 if t < T("b2-0.2") else 9.0
    if t < T("c2-0.2"):
        return 1.85
    if t < T("c4-0.3"):
        return 0.85 + 3.0 * ease(t, T("c3"), T("c3+1.1"))
    if t < T("d1-0.2"):
        return 0.90
    if t < T("except-0.12"):
        return 3.9
    if t < T("hooves-0.35"):
        return 2.1
    if t < T("d2-0.3"):
        return 1.28
    if t < T("e1-0.25"):
        return 3.0 + 6.0 * ease(t, T("d2"), T("d3+0.8"))
    return 1.20 + 0.62 * ease(t, T("window-0.15"), T("window+0.95"))


def animate(st, f):
    from mathutils import Matrix, Vector
    T, t = st.T, f["t"]
    place, h = where(T, t)
    day = place == "day"
    r = random.Random(int(t * 11))
    st.bg["Color"].default_value = (0.225, 0.315, 0.395, 1) if day else (0.105, 0.155, 0.215, 1)
    st.bg["Strength"].default_value = {"day": 2.5, "late": 2.3, "window": 3.0}.get(place, 1.0)
    st.fog["Density"].default_value = {"day": 0.0125, "late": 0.016, "window": 0.075}.get(place, 0.02)
    st.fog["Color"].default_value = (0.80, 0.82, 0.84, 1)
    st.fog["Anisotropy"].default_value = 0.72 if day else 0.3
    st.moon.data.color = (1.0, 0.63, 0.38) if day else (0.62, 0.74, 0.95)
    st.moon.data.energy = {"day": 3.4, "late": 1.5, "window": 0.3}.get(place, 0.0)
    st.moon.data.angle = 0.85
    st.moon.visible_glossy = False                          # the water mirrors the lit fog, not the edge of a lamp
    st.moon.rotation_euler = Vector((0.10, -0.95, -0.33) if day else (0.75, 0.35, -0.55)).to_track_quat("-Z", "Y").to_euler()
    st.cam_o.data.dof.aperture_fstop = {"window": 0.85, "door": 2.4, "fire": 2.2}.get(place, 3.2 if t < T("d1-0.2") or place == "late" else 2.6)
    if h:
        x, y, hd, neck, nod, yaw, z = h
        z = max(-0.10, G(x, y)) if z is None else z
        st.horse.pose(x, y, hd, neck=neck, nod=nod, yaw=yaw, t=t, z=z)
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(hd), 4, "Z")
        for o, a, b, top, per, ph in st.drops:                 # free fall from the ends of the mane
            u = ((t / per + ph) % 1.0) * per - (per - 0.48)
            o.location = M @ Vector((a, b, top - 4.9 * u * u)) if u > 0 and top - 4.9 * u * u > 0.01 else Vector((0, 0, -50))
    else:
        st.horse.root.matrix_world = Matrix.Translation((0, -300, 0))
        for o, *_ in st.drops:
            o.location = (0, 0, -50)
    # one ring on the water that nobody mentions
    a = t - T("b2+0.55")
    if 0 < a < 6:
        st.ripple.scale = (0.12 + 0.62 * a, 0.12 + 0.62 * a, 0.030 * min(1, a / 0.3) * math.exp(-a * 0.42))
    else:
        st.ripple.scale = (0.001, 0.001, 0.00001)
    # the fire, the old man's head, the bolt
    k = 0.86 + 0.24 * r.random() + 0.06 * math.sin(t * 7)
    st.gf["fire"].data.energy = 26 * k if place == "fire" else 0
    st.gf["room"].data.energy = 58 * k if place == "fire" else 0
    st.gf["cool"].data.energy = 9 if place == "fire" else 0
    for i, (e, ph) in enumerate(st.gf["flames"]):
        e.scale = (1 + 0.12 * math.sin(t * 9 + ph), 1, 0.85 + 0.30 * abs(math.sin(t * 5.3 + ph * 2)))
        e.rotation_euler = (0, 0.10 * math.sin(t * 6.1 + ph), t * 1.3 + ph)
    st.gf["head"].rotation_euler = (0.10 - 0.14 * ease(t, T("pale-0.2"), T("pale+0.9")), 0, math.pi - 1.38 * ease(t, T("pale-0.25"), T("pale+1.0")))
    st.door["light"].data.energy = 62 * k if place == "door" else 0
    st.door["bolt"].location.x = st.door["x"] - 0.150 + 0.262 * ease(t, T("locked-0.12"), T("locked+0.40")) ** 1.3
    # the candle, then the breath on the glass, then no candle
    out = t >= T("e3+4.65")
    gut = 0.55 if T("e3+4.40") < t < T("e3+4.65") else 1.0
    fl = 0.0 if out else gut * (0.90 + 0.14 * r.random())
    st.candle.data.energy = 5.0 * fl if place == "window" else 0
    st.flame.scale = (1, 1, 1) if fl else (0, 0, 0)
    b1, b2 = ease(t, T("e3+1.75"), T("e3+2.55")) * (1 - 0.45 * ease(t, T("e3+2.6"), T("e3+3.5"))), ease(t, T("e3+3.5"), T("e3+4.3"))
    st.breath.default_value = 0.88 * max(b1, b2) if place == "window" else 0.0


def movers(st):
    """For the clipping test: what moves, and what it may touch (water, sand, small stones, grass, its own hooves)."""
    import bpy
    return {"horse": [st.horse.ob]}, ("water", "beach", "land", "trackbed", "pebbles", "lgrass", "hill", "fog", "ripple", "falling", "hoof", "horse", "breath", "glass", "drops",
                                      "waterdrops", "reed", "weed", "flame", "gf_", "bolt")


EP = dict(
    slug="kelpie", look="loch", choices=[], build=build, movers=movers, animate=animate, focus=focus, black_from="end-0.85",
    camera=[
        (0, E(-0.30, -5.9, 1.35), 5.5, -1.0, 0, 40), ("mane-0.1", E(-0.24, -5.25, 1.38), 5.8, -0.8, 0, 42),
        ("mane-0.1", E(0.15, -2.6, 1.55), 20.5, 0.0, 0, 52, "cut"), ("b1-0.2", E(0.20, -2.45, 1.52), 20.5, -1.0, 0, 56),
        # along the tracks, to where they stop
        ("b1-0.2", E(0.45, -8.3, 1.62), -4.5, -24, 0, 25, "cut"), ("led", E(0.42, -5.4, 1.60), -4.0, -23, 0, 25), ("stopped+0.5", E(0.36, -2.5, 1.55), -3.0, -24, 0, 26),
        ("b2-0.2", E(0.35, -2.3, 1.52), -3.0, -22, 0, 26),
        ("b2-0.2", (-0.55, 0.35, 0.52), 9.0, -2.5, 0, 38, "cut"), ("c1-0.2", (-0.55, 0.45, 0.50), 9.4, -2.2, 0, 42),
        # the fireside
        ("c1-0.2", (FX + 0.98, FY - 3.10, FZ + 1.34), -26.5, -4.0, 0, 34, "cut"), ("c2-0.2", (FX + 0.84, FY - 2.72, FZ + 1.32), -28.5, -2.5, 0, 38),
        # which way
        ("c2-0.2", E(0.40, -4.10, 0.60), -14, -52, 0, 32, "cut"), ("c3-0.1", E(0.36, -4.00, 0.52), -14, -52, 0, 34), ("c3+1.2", E(0.30, -3.85, 0.62), -5, -20, 0, 30),
        ("c4-0.3", E(0.30, -3.80, 0.63), -4.5, -18, 0, 30),
        ("c4-0.3", (DX - 0.24, DY - 0.96, FZ + 1.21), 6, -5, 0, 42, "cut"), ("d1-0.2", (DX - 0.20, DY - 0.90, FZ + 1.20), 6, -5, 0, 44),
        # what it is
        ("d1-0.2", E(-1.35, -6.2, 1.10), 16, 1.5, 0, 38, "cut"), ("except-0.12", E(-1.25, -5.8, 1.12), 16.5, 1.8, 0, 40),
        ("except-0.12", E(0.10, -3.75, 1.38), -2, 0.5, 0, 56, "cut"), ("hooves-0.35", E(0.08, -3.55, 1.30), -2, -2.5, 0, 60),
        ("hooves-0.35", E(0.40, -2.85, 0.27), 3, -5, 0, 48, "cut"), ("d2-0.3", E(0.42, -2.75, 0.25), 2, -5.5, 0, 52),
        # the same tracks, read the right way: up from the water
        ("d2-0.3", (0.32, 0.55, 0.72), 181, -24, 0, 27, "cut"), ("d2_e", E(0.30, -1.6, 0.90), 181, -21, 0, 27), ("d3+0.2", E(0.25, -5.4, 1.15), 180, -8, 0, 28),
        ("d3+1.5", E(0.20, -7.7, 1.35), 179, 1.5, 0, 30), ("e1-0.25", E(0.20, -8.2, 1.38), 179, 2.0, 0, 32),
        # the window
        ("e1-0.25", (WX - 0.27, WY - 0.98, WZ - 0.25), -2.0, -1.0, 0, 52, "cut"), ("window-0.25", (WX - 0.25, WY - 0.96, WZ - 0.24), -1.5, -0.8, 0, 52),
        ("window+1.0", (WX - 0.02, WY - 1.06, WZ - 0.06), 2.0, 0.0, 0, 42), ("e3+1.0", (WX + 0.02, WY - 1.00, WZ - 0.03), 1.5, 0.5, 0, 42), ("end", (WX + 0.05, WY - 0.86, WZ - 0.01), 1.5, 0.5, 0, 44)],
    mix=[
        ("loch_shore", 0, "c1-0.2", 0.42, dict(fade=0.15)), ("steps_shingle", "b1-0.1", "stopped+0.6", 0.20, dict(fade=0.2)),
        ("slow_drips", "mane-0.1", "b1-0.2", 0.50, dict(fade=0.15)), ("water_out", "b2+0.45", "b2+2.2", 0.10, dict(fade=0.8, start=1.0)),
        ("hearth", "c1-0.2", "c2-0.2", 0.55, dict(fade=0.1)), ("loch_shore", "c2-0.2", "c4-0.3", 0.36, dict(fade=0.1, start=4.0)),
        ("hearth", "c4-0.3", "d1-0.2", 0.40, dict(fade=0.1, start=5.0)), ("iron_bolt", "locked-0.12", "locked+1.1", 1.0, dict(loop=False, fadein=0.01, fade=0.3, start=0.42)), ("loch_shore", "d1-0.2", "e1-0.25", 0.40, dict(fade=0.2, start=2.0)),
        ("horse_breath", "d1+0.5", "except-0.2", 0.22, dict(loop=False)), ("slow_drips", "except-0.12", "hooves-0.3", 0.55, dict(fade=0.1, start=3.0)),
        ("water_out", "d2+0.2", "e1-0.25", 0.42, dict(fade=0.4, fadein=1.2)), ("hearth", "e1-0.25", "e3+4.6", 0.16, dict(fade=0.3)),
        ("slow_drips", "e1-0.1", "end", 0.75, dict(fadein=0.6)), ("horse_breath", "e3+1.7", "e3+3.2", 0.60, dict(loop=False, fadein=0.15)),
        ("horse_breath", "e3+3.4", "e3+5.0", 0.85, dict(loop=False, fadein=0.1))],
    sound=dict(drone=[(0, 0.7), ("b1", 0.35), ("stopped", 0.6), ("c1", 0.35), ("c4", 0.6), ("d1", 0.4), ("d2", 0.6), ("d3", 1.1), ("e1", 0.3), ("window", 0.8), ("end", 1.4)],
               booms=[("locked+0.36", 0.30), ("d3_e+0.15", 0.42), ("e3+4.65", 0.40)], heart=[("e3+0.4", "e3+4.4")], sting=[]),
    say=[
        dict(id="a1", text="If you ever find a lost horse, standing by a loch... look at its mane first.", pre=0.35, post=0.7, marks={"look": "look", "mane": "mane"}),
        dict(id="b1", text="We found hoofprints on the shore that evening. They led straight into the water, and stopped.", post=0.6, marks={"led": "led", "stopped": "stopped"}),
        dict(id="b2", text="My brother said the poor thing must have drowned.", post=0.8),
        dict(id="c1", text="But my grandfather went pale. He asked me one question.", post=0.45, marks={"pale": "pale"}),
        dict(id="c2", text="Which way were the hooves pointing?", post=0.7),
        dict(id="c3", text="Into the water, I said.", post=0.6),
        dict(id="c4", text="And he locked the door.", post=1.3, marks={"locked": "locked"}),
        dict(id="d1", text="He told us a kelpie looks just like a horse. Except its mane never dries... and its hooves are on backwards.", post=0.9,
             marks={"except": "except", "hooves": "hooves"}),
        dict(id="d2", text="It didn't walk into the loch.", post=0.9),
        dict(id="d3", text="It walked out.", post=1.7),
        dict(id="e1", text="And that's when we heard it.", post=1.0),
        dict(id="e2", text="Right outside the window...", post=0.8, marks={"window": "window"}),
        dict(id="e3", text="Something, dripping.", post=5.2),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
