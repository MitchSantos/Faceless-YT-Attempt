"""Pause game, test episode: three rooms, one safe way through each. 29.5 s at 30 frames a second; the end runs into the beginning.

    python tools/pause/eps/three.py OUT --still 1,90 --res 360x640 --samples 16
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent / "explainer")]
FPS = 30
END = 29.5
N = int(END * FPS)
S, PI = math.sin, math.pi
# ---- when things happen
A = dict(stop=3.1, watch=3.25, flash=(4.25, 4.70), ask=(5.0, 7.5), go=7.5, out=8.95)
B = dict(t0=8.95, stop=10.15, flash=(10.55, 11.05), ask=(11.3, 13.8), fall=15.36, rw=(16.15, 17.05), back=14.64, out=19.40)
C = dict(t0=19.40, ask=(20.95, 24.95), out=26.56)
D = dict(t0=26.56)
SAFE1 = 2                                                       # right door
PATH = (1, 2, 1, 0, 0)                                          # the safe tile in each row; row 2 is first tried wrong
WRONG_ROW, WRONG = 2, 2
SAFE3 = 0                                                       # left door
HOP = 0.42
DX = 2.12
R2, R3 = 300.0, 600.0                                           # the rooms stand far apart
YD1, YD3 = 24.6, 13.2


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lin(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def out(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def back(x):
    """Arrives a little too far and settles."""
    x = min(1.0, max(0.0, x))
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


V0 = 7.2                                                        # metres a second
GAPS = (4.1, 11.3)                                              # where the path has a hole and you jump


def path_y(t):
    """Room 1: full speed from the first frame, then you stop in front of the doors."""
    t1 = A["stop"]
    d = 0.75
    y0 = -4.0
    if t < t1 - d:
        return y0 + V0 * t
    k = min(1.0, (t - t1 + d) / d)
    return y0 + V0 * (t1 - d) + V0 * d * (k - 0.5 * k * k)


STOP1 = path_y(A["stop"])


def jump(y):
    for g in GAPS:
        k = (y - (g - 1.5)) / 3.0
        if 0 < k < 1:
            return 0.95 * 4 * k * (1 - k), k
    return 0.0, 0.0


def tile_xy(r, c):
    return (c - 1) * 1.78, 6.35 + 1.78 * r


def glance(r, t, ask, side=1.0, zoom=3.2):
    """While the clock runs you look from door to door and lean closer; near the end the floor starts to shake."""
    a, b = ask
    if not a - 0.1 < t < b + 0.35:
        return r
    u = lin(t, a, b)
    q = ease(lin(t, a - 0.1, a + 0.3)) * (1 - ease(lin(t, b, b + 0.35)))
    r["yaw"] += 6.5 * side * S(2 * PI * u) * q
    r["pitch"] += 1.2 * S(4 * PI * u) * q
    r["lens"] += zoom * ease(u) * q
    r["shake"] = lin(u, 0.45, 1.0) * (t < b)
    return r


def runner(t):
    r = runner_(t)
    return glance(r, t, A["ask"], -1.0) if t < A["out"] else glance(r, t, B["ask"], 0.7) if t < B["out"] else glance(r, t, C["ask"], -0.8, 1.2) if t < C["out"] else r


def runner_(t):
    """Where you are: room, position of the feet, yaw, pitch, roll, lens, how fast (for the bob), in the air 0..1, falling."""
    if t < A["out"]:
        y, x, yaw, pitch = path_y(t), 0.0, 0.0, -3.0
        z, k = jump(y)
        v = 1.0 if t < A["stop"] - 0.35 else 1 - lin(t, A["stop"] - 0.35, A["stop"])
        pitch += 5 * ease(lin(t, A["stop"] - 0.3, A["stop"] + 0.4))
        if t > A["go"]:
            u = t - A["go"] - 0.12
            if u > 0:
                s = min(V0 * u, 0.5 * 26 * u * u) if u < 0.28 else V0 * u - 1.0
                y = STOP1 + max(0.0, s)
                k_ = ease(lin(y, STOP1, YD1 - 1.4))
                x = DX * k_
                yaw = 17 * S(PI * lin(y, STOP1, YD1 - 1.4))
                v = lin(u, 0, 0.2)
                pitch = 2 - 5 * lin(u, 0, 0.3)
        return dict(room="1", x=x, y=y, z=z, yaw=yaw, pitch=pitch, v=v, air=k, lens=21 - 1.5 * v)
    if t < C["t0"]:
        if t >= B["rw"][0]:                                     # the tape runs back in the finish; after it you go on from row 1
            t = B["back"] + max(0.0, t - B["rw"][1])
            again = True
        else:
            again = False
        k = ease(lin(t, B["t0"], B["stop"]))
        x, y, z, v, air = 0.0, 0.2 + 3.35 * k, 0.0, S(PI * k), 0.0
        pitch = -4 - 14 * ease(lin(t, B["stop"] - 0.4, B["stop"] + 0.3))
        yaw = 0.0
        h0 = B["ask"][1] + 0.05
        P = [(0.0, y)] + [tile_xy(r, PATH[r] if again or r != WRONG_ROW else WRONG) for r in range(5)] + [(0.0, 16.4)]
        n = (t - h0) / HOP
        fall = 0.0
        if n > 0:
            i = min(int(n), len(P) - 2)
            q = min(1.0, n - i)
            last = 6 if again else 3
            if i >= last:
                i, q = last - 1, 1.0
            a, b = P[i], P[i + 1]
            u = ease(min(1, q / 0.82))
            x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            z = (0.62 if i < 5 else 0.8) * 4 * min(1, q / 0.82) * (1 - min(1, q / 0.82))
            z -= 0.10 * S(PI * lin(q, 0.82, 1.0))
            air = min(1, q / 0.82) if q < 0.82 else 0.0
            pitch = -20 + 3 * S(PI * q)
            yaw = -7 * (b[0] - a[0]) * S(PI * min(1, q / 0.82)) * -1
            v = 0.25
            if not again and t > B["fall"]:
                f = t - B["fall"]
                z = -0.5 * 21 * f * f
                pitch = -20 - 62 * ease(f / 0.7)
                air, fall = 0.5, f
            if again and n > 6:                                 # on the far side: run through the door
                w = t - h0 - 6 * HOP
                y = 16.4 + 6.4 * max(0, w - 0.05)
                pitch = -8 + 6 * lin(w, 0, 0.4)
                v = lin(w, 0, 0.15)
                z = 0
        return dict(room="2", x=x, y=y, z=z, yaw=yaw, pitch=pitch, v=v, air=air, fall=fall, lens=20, again=again, tt=t)
    if t < D["t0"]:
        k = ease(lin(t, C["t0"], 20.75))
        y, x, yaw, v = 0.2 + 4.6 * k, 0.0, 0.0, 0.7 * S(PI * k)
        pitch = -3 - 12 * ease(lin(t, 20.3, 22.3))
        u = t - C["ask"][1] - 0.18
        if u > 0:
            y += max(0.0, 0.5 * 20 * u * u if u < 0.33 else 6.6 * u - 1.09)
            x = -DX * ease(lin(y, 4.8, YD3 - 1.4))
            yaw = -19 * S(PI * lin(y, 4.8, YD3 - 1.4))
            v = lin(u, 0, 0.25)
            pitch = -15 + 12 * lin(u, 0, 0.5)
        return dict(room="3", x=x, y=y, z=0.0, yaw=yaw, pitch=pitch, v=v, air=0.0, lens=20)
    y = -4.0 - V0 * (END - t)                                   # and on into the first picture
    return dict(room="1", x=0.0, y=y, z=0.0, yaw=0.0, pitch=-3.0, v=1.0, air=0.0, lens=19.5, tail=True)


def build():
    import bpy
    import world as W
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cd.sensor_fit, cd.sensor_height, cd.clip_start, cd.clip_end = "VERTICAL", 36, 0.03, 900
    cd.dof.use_dof, cd.dof.aperture_fstop = True, 9.0
    W.air_group()
    K = W.Kit(sc)
    G = dict(sc=sc, cam=cam, K=K, W=W, sky=W.sky(sc))
    m = G["m"] = dict(
        body=W.mat("body", "#2B2F4A", 0.45), cap=W.mat("cap", "#F3F1EA", 0.32), cap2=W.mat("cap2", "#FFC21A", 0.30), coral=W.mat("coral", "#FF4B3E", 0.28), frame=W.mat("frame", "#F3F1EA", 0.3),
        cloud=W.mat("cloud", "#FFFFFF", 0.8, 0.0, emit=0.10), dark=W.mat("dark", "#0B0C14", 0.7, 0.0), ink=W.mat("ink", "#0A0A0E", 0.55, 0.15), eye=W.mat("eye", "#FFFFFF", 0.4, 0.2, emit=1.3), gold=W.mat("gold", "#FFC21A", 0.3, emit=0.25),
        sleeve=W.mat("sleeve", "#6B3BFF", 0.75, 0.0), cuff=W.mat("cuff", "#5128D6", 0.8, 0.0), glove=W.mat("glove", "#F6F4EE", 0.5, 0.15), sign=W.mat("sign", "#FFFFFF", 0.4, 0.2, emit=0.55), tv=W.mat("tv", "#10131F", 0.18, 0.8),
        go=W.mat("go", "#10E07A", 0.4, 0.2, emit=0.9), no=W.mat("no", "#FF2A40", 0.4, 0.2, emit=0.8), white=W.mat("white", "#FFFFFF", 0.4, 0.2, emit=1.2), glass=W.mat("glass", (1, 1, 1), 0.10, 1.0, obj=True, alpha=0.86), lava=W.mat("lava", "#FF4A08", 0.6, 0, emit=1.05),
        crust=W.mat("crust", "#3A1430", 0.8, 0.0), slate=W.mat("slate", "#2A2150", 0.42), slatecap=W.mat("slatecap", "#8F7BFF", 0.32), teal=W.mat("teal", "#19C8E6", 0.3), night=W.mat("night", "#12132B", 0.35), nightcap=W.mat("nightcap", "#1D2050", 0.25),
        neon=W.mat("neon", "#18CFFF", 0.4, 0.0, emit=1.3), neon2=W.mat("neon2", "#FF2BC8", 0.4, 0.0, emit=1.3), warm=W.mat("warm", "#FFC860", 0.5, 0.0, emit=1.2), red=W.mat("red", "#FF1A1A", 0.4, 0.0, emit=1.6), tooth=W.mat("tooth", "#F1E9D8", 0.4, emit=0.25))
    # the mirror floor of room 3: mostly see-through, because what it "reflects" is a second set below it
    mir = m["mirror"] = bpy.data.materials.new("mirror")
    mir.use_nodes = True
    n, l = mir.node_tree.nodes, mir.node_tree.links
    tp, gl, mx = n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeBsdfPrincipled"), n.new("ShaderNodeMixShader")
    tp.inputs[0].default_value, gl.inputs["Base Color"].default_value, gl.inputs["Roughness"].default_value = (0.30, 0.33, 0.50, 1), (0.01, 0.012, 0.03, 1), 0.08
    mx.inputs[0].default_value = 0.16
    l.new(tp.outputs[0], mx.inputs[1]), l.new(gl.outputs[0], mx.inputs[2]), l.new(mx.outputs[0], n["Material Output"].inputs[0])
    lv = m["lava"].node_tree                                    # lava: hot yellow veins that drift
    nz, cr, tcx = lv.nodes.new("ShaderNodeTexNoise"), lv.nodes.new("ShaderNodeValToRGB"), lv.nodes.new("ShaderNodeTexCoord")
    mp = lv.nodes.new("ShaderNodeMapping")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Distortion"].default_value = 0.16, 3, 1.6
    e_ = cr.color_ramp.elements
    e_[0].position, e_[0].color, e_[1].position, e_[1].color = 0.38, (*W.srgb("#E02A04"), 1), 0.66, (*W.srgb("#FFB020"), 1)
    lv.links.new(tcx.outputs["Object"], mp.inputs[0]), lv.links.new(mp.outputs[0], nz.inputs["Vector"]), lv.links.new(nz.outputs["Fac"], cr.inputs[0])
    lv.links.new(cr.outputs[0], lv.nodes["Principled BSDF"].inputs["Emission Color"])
    G["lava"] = mp.inputs["Location"]
    rng = random.Random(4)
    sd = bpy.data.lights.new("sun", "SUN")
    G["sun"] = bpy.data.objects.new("sun", sd)
    sc.collection.objects.link(G["sun"])
    G["area"] = []
    for k in range(3):
        ld = bpy.data.lights.new("fill", "AREA")
        o = bpy.data.objects.new("fill", ld)
        sc.collection.objects.link(o)
        G["area"].append(o)
    # ---- you, and him
    G["arm"] = [W.Arm(K, s, m["sleeve"], m["cuff"], m["glove"]) for s in (-1, 1)]
    G["blip"] = W.Blip(K, m)
    room1(G, K, W, m, rng), room2(G, K, W, m, rng), room3(G, K, W, m, rng)
    sc.view_settings.view_transform = "Khronos PBR Neutral"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces, sc.cycles.transparent_max_bounces = 2, 2, 12
    return sc, G


def room1(G, K, W, m, rng):
    K.cur = "1"
    G["steps"] = []
    y = -34.0
    k = 0
    edges = [-60.0] + list(GAPS) + [99]
    while y < STOP1 - 2.0:                                      # slabs of the path, 1.5 m long, that come flying in as you run
        if not any(abs(y + 0.75 - g) < 1.25 for g in GAPS):
            o = W.step(K, 3.0 + 0.5 * (k % 3 == 0), 1.44, 0.7 + 0.5 * rng.random(), m["body"], m["cap2"] if k % 5 == 2 else m["cap"], (0, y + 0.75, 0))
            G["steps"].append((o, y + 0.75, rng.choice((-1, 1)), rng.uniform(-1, 1)))
        y += 1.5
        k += 1
    _ = edges
    G["plaza"] = K.empty((0, 0, 0))
    W.step(K, 8.4, 5.2, 1.6, m["body"], m["cap"], (0, STOP1 + 0.75, 0), G["plaza"])
    G["lanes"] = []
    for c in range(3):                                          # the floor in front of each door is its own block
        o = W.step(K, 2.02, YD1 - STOP1 - 2.75, 1.2, m["body"], m["cap"], ((c - 1) * DX, (STOP1 + 3.38 + YD1 + 0.62) / 2, 0), G["plaza"])
        G["lanes"].append(o)
    G["wall"] = w = K.empty((0, YD1, 0))
    W.step(K, 8.6, 1.5, 1.6, m["body"], m["cap"], (0, 0.95, 0), w)
    G["doors1"] = []
    for c, sh in enumerate(("star", "bolt", "moon")):
        d = W.Door(K, ((c - 1) * DX, 0, 0), m["frame"], m["coral"], m["dark"], parent=w)
        K.add(W.poly("sh", W.shape(sh, 0.34), 0.06, 0.008), m["sign"], d.hinge, (d.w / 2 - 0.02, -0.09, 1.72))
        G["doors1"].append(d)
    for x in (-3.55, 3.55):
        K.add(W.slab(0.42, 0.42, 6.1, 0.07), m["body"], w, (x, 0.05, 6.1))
    # the screen
    G["tv"] = tv = K.empty((0, 0.02, 4.72), w)
    K.add(W.slab(6.7, 0.42, 2.15, 0.12), m["body"], tv, (0, 0.12, 1.075))
    K.add(W.slab(6.3, 0.10, 1.80, 0.09), m["tv"], tv, (0, -0.10, 0.90))
    G["say"] = {}
    a = G["say"]["watch"] = K.empty((0, -0.18, 0), tv)
    K.text("WATCH", 1.02, m["white"], (0, 0, 0), a)
    a = G["say"]["safe"] = K.empty((0, -0.18, 0), tv)
    for c, sh in enumerate(("star", "bolt", "moon")):
        x = (c - 1) * 2.0
        K.add(W.poly("s", W.shape(sh, 0.40), 0.05, 0.008), m["go"] if c == SAFE1 else m["white"], a, (x, 0, 0.18 if c != SAFE1 else 0.10))
        if c == SAFE1:
            K.text("SAFE", 0.36, m["go"], (x, 0, -0.60), a)
        else:
            K.add(W.poly("x", W.shape("cross", 0.25), 0.05), m["no"], a, (x, 0, -0.58))
    a = G["say"]["ask"] = K.empty((0, -0.18, 0), tv)
    K.text("?", 1.35, m["white"], (0, 0, 0), a)
    for _ in range(9):
        y, x = rng.uniform(4, 95), rng.uniform(9, 40) * rng.choice((-1, 1))
        W.cloud(K, rng, m["cloud"], (x, y, rng.uniform(-13, 9)), rng.uniform(1.0, 2.3), 9)
    for x, y, z, s in ((-15, 44, 4, 1.0), (17, 52, 9, 1.2), (-26, 78, 13, 1.7), (30, 86, 0, 1.6), (13, 24, -5, 0.7)):
        g = K.empty((x, y, z))                                  # other courses far away
        for j in range(3):
            W.step(K, 4.6 * s, 4.2 * s, (2.5 + 2 * rng.random()) * s, m["body"], (m["cap"], m["coral"], m["cap2"])[j], ((j - 1) * 5.4 * s, 2.2 * j * s, 2.1 * j * s), g)
        if s > 1.1:
            d = W.Door(K, (5.4 * s, 4.4 * s, 4.2 * s), m["frame"], m["coral"], m["dark"], parent=g)
            d.g.scale = (s, s, s)


def room2(G, K, W, m, rng):
    K.cur = "2"
    o = K.empty((R2, 0, 0))
    G["o2"] = o
    W.step(K, 6.6, 5.6, 1.4, m["slate"], m["slatecap"], (0, 1.9, 0), o)
    K.add(W.slab(2.6, 0.5, 4.6, 0.08), m["slate"], o, (0, -1.6, 4.0))
    G["tiles"], G["bits"] = {}, []
    for r in range(5):
        for c in range(3):
            x, y = tile_xy(r, c)
            G["tiles"][r, c] = K.add(W.slab(1.56, 1.56, 0.17, 0.06), m["glass"], o, (x, y, 0), name=f"tile{r}{c}", color=(0.30, 0.62, 0.95, 0.05))
    for x in (-2.95, 2.95):                                     # rails that carry the tiles
        K.add(W.slab(0.22, 10.4, 0.26, 0.05), m["slatecap"], o, (x, 9.9, -0.02))
    for r in range(6):
        K.add(W.slab(5.9, 0.12, 0.16, 0.03), m["slate"], o, (0, 5.46 + 1.78 * r, -0.16))
    x0, y0 = tile_xy(WRONG_ROW, WRONG)
    for i in range(5):                                          # the pieces of the tile that breaks
        for j in range(5):
            b = K.add(W.slab(0.30, 0.30, 0.15, 0.03, 2), m["glass"], o, (0, 0, -90), color=(0.30, 0.62, 0.95, 0.05))
            G["bits"].append((b, x0 + (i - 2) * 0.31, y0 + (j - 2) * 0.31, rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.0, 0.10), rng.uniform(-6, 6)))
    W.step(K, 6.6, 6.4, 1.4, m["slate"], m["slatecap"], (0, 17.9, 0), o)
    G["door2"] = d = W.Door(K, (0, 19.6, 0), m["frame"], m["teal"], m["dark"], w=1.9, h=2.9, parent=o)
    K.add(W.slab(1.9, 0.04, 2.9, 0.01, 1), m["white"], d.g, (0, 0.52, 2.9))
    for x in (-3.0, 3.0):
        K.add(W.slab(0.7, 0.7, 5.4, 0.09), m["slate"], o, (x, 20.2, 5.4)), K.add(W.slab(0.95, 0.95, 0.4, 0.09), m["cap2"], o, (x, 20.2, 5.8))
    W.step(K, 1.5, 1.5, 9.0, m["slate"], m["slatecap"], (4.55, 16.4, -0.55), o)  # his column
    # lava with dark plates on it
    K.add(W.slab(160, 160, 0.4, 0.05, 1), m["lava"], o, (0, 40, -15.5))
    for _ in range(170):
        s = rng.uniform(1.5, 5.5)
        q = K.add(W.slab(1, 1, 1, 0.10, 2), m["crust"], o, (rng.uniform(-42, 42), rng.uniform(-14, 95), -15.4))
        q.scale = (s, s * rng.uniform(0.6, 1.3), 0.5)
    for _ in range(46):                                         # columns out of the lava
        x, y = rng.uniform(5.5, 40) * rng.choice((-1, 1)), rng.uniform(4, 95)
        h = rng.uniform(4, 20)
        s = rng.uniform(1.4, 4.0)
        q = K.add(W.slab(1, 1, 1, 0.06, 2), m["slate"], o, (x, y, -16 + h))
        q.scale = (s, s, h)
        q = K.add(W.slab(1, 1, 1, 0.06, 2), m["slatecap"], o, (x, y, -16 + h + 0.25))
        q.scale = (s * 1.08, s * 1.08, 0.3)


def room3(G, K, W, m, rng):
    K.cur = "3"
    G["o3"] = o = K.empty((R3, 0, 0))
    K.add(W.slab(16, 24, 0.04, 0.01, 1), m["mirror"], o, (0, 7.5, 0.0))
    for k in range(9):                                          # seams, so that one sees it is a floor
        K.add(W.slab(8.6, 0.022, 0.012, 0.004, 1), m["nightcap"], o, (0, -1.0 + 1.75 * k, 0.012))
    for x in (-2.55, -0.85, 0.85, 2.55):
        K.add(W.slab(0.022, 17, 0.012, 0.004, 1), m["nightcap"], o, (x, 6.4, 0.012))
    K.add(W.slab(8.6, 0.05, 0.02, 0.006, 1), m["neon2"], o, (0, YD3 - 0.36, 0.022))      # where the floor ends
    G["doors3"] = {}
    G["eyes"] = []
    for up in (1, -1):                                          # the room, and the room under the floor
        g = K.empty((0, 0, 0), o)
        g.scale.z = up
        for x in (-4.35, 4.35):
            K.add(W.slab(0.5, 17.5, 5.6, 0.05), m["night"], g, (x, 6.4, 5.6))
            for k in range(5):
                K.add(W.slab(0.10, 2.9, 0.10, 0.03, 2), m["neon"] if k % 2 else m["neon2"], g, (x * 0.935, -0.4 + 3.2 * k, 4.3 if k % 2 else 1.0))
        K.add(W.slab(9.2, 0.5, 5.6, 0.05), m["night"], g, (0, YD3 + 0.95, 5.6))
        K.add(W.slab(9.2, 17.5, 0.4, 0.05), m["nightcap"], g, (0, 6.4, 6.0))
        for y in (1.2, 5.2, 9.2):
            K.add(W.slab(5.2, 0.14, 0.10, 0.03, 2), m["white"], g, (0, y, 5.58))
        for c in range(3):
            d = W.Door(K, ((c - 1) * DX, YD3 - 0.05, 0), m["neon"], m["nightcap"], m["dark"], parent=g)
            G["doors3"][up, c] = d
            if c != SAFE3:                                      # what waits behind the wrong ones; in the real doors one sees it too late
                e = K.empty((0, 0.30, 0), d.g)
                for s in (-1, 1):
                    K.add(W.poly("eye", [(q[0] * 1.0, q[1] * 0.55 + 0.10 * s * q[0]) for q in W.shape("circle", 0.17)], 0.05), m["red"], e, (s * 0.30, 0, 1.72))
                for k in range(6):
                    x = -0.50 + 0.20 * k
                    K.add(W.poly("t", [(-0.09, 0.0), (0.0, -0.26), (0.09, 0.0)][::-1], 0.06), m["tooth"], e, (x, 0, 1.22)), K.add(W.poly("t", [(-0.09, 0.0), (0.0, 0.24), (0.09, 0.0)], 0.06), m["tooth"], e, (x + 0.05 * (k < 5), 0.02, 0.70))
                G["eyes"].append((up, c, e))
            else:
                q = K.add(W.slab(1.44, 0.03, 2.55, 0.01, 1), m["warm"], d.g, (0, 0.50, 2.57))
                G.setdefault("warm", []).append((up, q))
    G["blip2"] = W.Blip(K, m, up=1)


def pose(sc, G, i):
    from mathutils import Euler, Matrix, Vector as V3
    t = i / FPS
    W, K, m = G["W"], G["K"], G["m"]
    tr, rot = Matrix.Translation, Matrix.Rotation
    r = runner(t)
    K.show(r["room"])
    ox = {"1": 0.0, "2": R2, "3": R3}[r["room"]]
    # ---- light and air of the room
    sun, area = G["sun"], G["area"]
    for a in area:
        a.data.energy = 0
    if r["room"] == "1":
        G["sky"]("#8FD6FF", "#E2F5FF", "#55BDFF", "#1560EE", 0.85)
        d, e, c = (0.55, -0.62, 0.85), 4.2, (1.0, 0.90, 0.74)
        W.AIR["near"].default_value, W.AIR["far"].default_value = 26, 170
    elif r["room"] == "2":
        G["sky"]("#FF5A1E", "#FF7A3C", "#8433C9", "#1A1050", 0.60)
        d, e, c = (-0.5, -0.45, 0.8), 2.4, (0.80, 0.74, 1.0)
        W.AIR["near"].default_value, W.AIR["far"].default_value = 24, 120
        light(area[0], V3((ox, 10.5, -7.5)), V3((ox, 10.5, 0)), 14, 1500, (1.0, 0.36, 0.10))
    else:
        G["sky"]("#05060F", "#0A0C20", "#080A1C", "#05060F", 0.6)
        d, e, c = (0.2, -1, 0.6), 0.0, (1, 1, 1)
        W.AIR["near"].default_value, W.AIR["far"].default_value = 40, 200
        light(area[0], V3((ox, 5.0, 5.3)), V3((ox, 6.5, 0)), 4.5, 300, (0.72, 0.82, 1.0))
        light(area[1], V3((ox - 3.6, 9.5, 3.2)), V3((ox, 13, 1.4)), 1.6, 90, (1.0, 0.30, 0.85)), light(area[2], V3((ox + 3.6, 9.5, 3.2)), V3((ox, 13, 1.4)), 1.6, 90, (0.25, 0.85, 1.0))
    sun.data.energy, sun.data.color, sun.data.angle = e, c, 0.05
    sun.matrix_world = (-V3(d)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    # ---- your head
    ph = G.setdefault("ph", phases())[i]
    v, air = r["v"], r["air"]
    grd = 1.0 if air <= 0 else 0.15
    bob = 0.055 * v * grd * abs(S(ph)) - 0.03 * v
    side = 0.030 * v * grd * S(ph)
    breath = 0.006 * S(t * 2.1)
    sh = r.get("shake", 0.0)
    eye = V3((ox + r["x"] + side + 0.006 * sh * S(t * 71), r["y"], r["z"] + 1.58 + bob + breath + 0.007 * sh * S(t * 83 + 1)))
    M = tr(eye) @ (Euler((math.radians(90 + r["pitch"] + 0.7 * v * S(2 * ph) + 0.3 * S(t * 1.3)), 0, math.radians(-r["yaw"] + 0.5 * S(t * 0.9))), "XYZ").to_matrix() @ rot(math.radians(1.3 * v * S(ph) - 0.10 * r["yaw"]), 3, "Z")).to_4x4()
    cam = G["cam"]
    cam.matrix_world, cam.data.lens = M, r["lens"]
    foc = 7.0
    # ---- your arms
    c3 = M.to_3x3()
    see = lambda x, y, d_: M @ V3((x, y, -d_))    # noqa: E731
    reach = 0.0
    if r["room"] == "1" and t > A["go"]:
        reach = ease(lin(YD1 - r["y"], 2.6, 1.0))
    elif r["room"] == "2" and r.get("again") and r["y"] > 16.5:
        reach = ease(lin(19.6 - r["y"], 2.6, 1.0))
    elif r["room"] == "3" and t > C["ask"][1]:
        reach = ease(lin(YD3 - r["y"], 2.6, 1.0))
    for k, s in enumerate((-1, 1)):
        q = S(ph + (0 if s < 0 else PI))
        up = S(PI * air) if air else 0.0
        x, y, z = s * (0.200 - 0.035 * v * max(0, q)), -0.360 + v * (0.050 + 0.120 * q) + 0.15 * up, 0.50 + 0.10 * v * q
        F = V3((-s * 0.30, 0.80 + 0.20 * v * q + 0.4 * up, -0.55 + 0.2 * up))
        N_ = V3((-s * 0.45, -0.45, -0.80))
        curl = 0.18 + 0.72 * v + (0.16 * S(t * 9 + 1.7 * k) * (1 - v) if r.get("shake") is not None else 0.0)     # the fingers cannot keep still
        z, y = z + 0.012 * S(t * 2.3 + k) * (1 - v), y + 0.010 * S(t * 3.1 + 2 * k) * (1 - v)
        if r.get("fall"):
            f = r["fall"]
            x, y, z = s * (0.21 + 0.03 * S(t * 23 + k)), -0.13 + 0.05 * S(t * 19 + 2 * k), 0.50
            F, curl = V3((-s * 0.10, 0.95, -0.35)), 0.05
        if reach and s == 1:
            x, y, z = x + (0.07 - x) * reach, y + (-0.12 - y) * reach, z + (0.60 - z) * reach
            F = F.lerp(V3((-0.05, 0.98, -0.25)), reach)
            N_ = N_.lerp(V3((0.0, -0.15, -1.0)), reach)
            curl *= 1 - reach
        F = (c3 @ F).normalized()
        Z = -(c3 @ N_).normalized()                             # the back of the hand
        X = F.cross(Z).normalized()
        Z = X.cross(F)
        R = Matrix((X, F, Z)).transposed().to_4x4()
        G["arm"][k].place(tr(see(x, y, z)) @ R, curl)
    # ---- the rooms
    far = V3((0, 0, -300))
    b, b2 = G["blip"], G["blip2"]
    b.pose(far), b2.pose(far)
    blink = 1.0 if (t % 2.7) < 0.10 else 0.0
    if r["room"] == "1":
        y = r["y"]
        ahead = y + 15.5
        for o, y_, sd_, w_ in G["steps"]:
            k = lin(ahead - y_, 0, 5.5)
            if r.get("tail") and y_ > -8:
                k = lin(ahead - y_, 0, 5.5)
            o.location = (sd_ * 5.0 * (1 - out(k)), y_, -9.0 * (1 - back(k)) if k < 1 else 0.0)
            o.rotation_euler = (0.9 * w_ * (1 - out(k)), 1.1 * sd_ * (1 - out(k)), 0)
        on = lin(t, 0.55, 1.75) if not r.get("tail") else 0.0
        G["plaza"].location = (0, 0, -22 * (1 - out(on)))
        w = lin(t, 1.05, 2.15) if not r.get("tail") else 0.0
        G["wall"].location = (0, YD1, (300 if w <= 0 else 34) * (1 - w) ** 2 + 0.35 * abs(S(PI * lin(t, 2.15, 2.45))) * (t < 2.45) if w < 1 or t < 2.45 else 0)
        say = "watch" if A["watch"] - 0.2 <= t < A["flash"][0] else "safe" if A["flash"][0] <= t < A["flash"][1] else "ask"
        for k, o in G["say"].items():
            o.location = (0, -0.18, 0.0) if k == say else (0, 3.0, -400)
        G["say"][say].scale = [1 + 0.25 * (1 - out(lin(t, *{"watch": (3.05, 3.3), "safe": (4.25, 4.33), "ask": (4.70, 4.9)}[say])))] * 3
        for c, o in enumerate(G["lanes"]):                      # time is up: the floor before the wrong doors lets go
            f = max(0.0, t - A["go"] - 0.10 * abs(c - 1)) if c != SAFE1 and t < 20 else 0.0
            o.location.z = -0.5 * 20 * f * f + 0.016 * sh * S(t * 64 + 2.1 * c)
            o.rotation_euler = (0.9 * f, (0.8 if c else -0.8) * f, 0)
        for c, d_ in enumerate(G["doors1"]):
            d_.open(ease(lin(YD1 - r["y"], 1.75, 0.35)) if c == SAFE1 and t < 20 else 0.0)
        if r.get("tail"):                                       # there he is: right in front of you, and gone over your head
            j = lin(t, 28.22, 28.80)
            b.pose(V3((0.35 * j, -9.7, 3.9 * out(j) + 0.12 * abs(S(t * 9)) * (t < 28.05))), 0, 1.35, blink, 0.6 * S(PI * lin(t, 28.05, 28.30)), roll=5.0 * j)
        else:                                                   # behind the left post, looking out twice
            u = ease(lin(t, 5.4, 5.65)) * (1 - ease(lin(t, 6.7, 6.9)))
            b.pose(V3((-2.0, YD1 + 0.62, 5.30 + 0.62 * u)) if t > 3.2 else far, 0.12, 1.25, blink, look=(0.6 * S(t * 2), -0.6))
        foc = max(1.2, YD1 - r["y"]) if t < A["out"] else 8
    elif r["room"] == "2":
        tt = r["tt"]
        G["lava"].default_value = (0.35 * t, 0.2 * t, 0.12 * t)
        lit = B["flash"][0] <= tt < B["flash"][1]
        for (r_, c), o in G["tiles"].items():
            on = lit and PATH[r_] == c and tt > B["flash"][0] + 0.03 * r_
            x, y = tile_xy(r_, c)
            here = abs(r["x"] - x) < 0.5 and abs(r["y"] - y) < 0.6 and r["z"] < 0.02 and not r.get("fall")
            o.color = (0.02, 0.85, 0.26, 1.1) if on else (0.05, 0.80, 0.30, 0.6) if here and PATH[r_] == c else (0.95, 0.05, 0.07, 0.8) if here else (0.30, 0.62, 0.95, 0.05)
            broken = (r_, c) == (WRONG_ROW, WRONG) and not r["again"] and tt > B["fall"]
            sink = (-0.05 if here else 0.0) + 0.014 * sh * S(t * 58 + 1.3 * r_ + 2.2 * c)
            o.location = (x, y, sink) if not broken else (0, 0, -90)
        f = tt - B["fall"] if not r["again"] else -1
        for o, x, y, vx, vy, dt, sp in G["bits"]:
            if f > 0:
                g = max(0, f - dt)
                o.location = (x + vx * 0.9 * f, y + vy * 0.9 * f, -0.5 * 20 * g * g - 0.02)
                o.rotation_euler = (sp * f, sp * 0.7 * f, 0)
                o.color = (0.95, 0.25, 0.20, 0.8)
            else:
                o.location = (0, 0, -90)
        G["door2"].open(ease(lin(19.6 - r["y"], 1.9, 0.4)))
        u = ease(lin(t, 12.0, 12.3)) * (1 - ease(lin(t, 13.2, 13.4)))    # he stands on a column out on the right while you look at the tiles
        b.pose(V3((ox + 4.55, 16.4, -0.55 - 0.9 * (1 - u))), 0.45, 1.15, blink)
        foc = 5.5 if not r.get("fall") else 9
    else:
        go = t - C["ask"][1]
        for (up, c), d_ in G["doors3"].items():
            wrong = c != SAFE3
            if up == 1:
                d_.open(ease(lin(YD3 - r["y"], 1.75, 0.35)) if not wrong else 0.62 * out(lin(go, 0.05, 0.35)))
            else:
                d_.open(1.0)               # below the floor they already stand open
        for up, c, e in G["eyes"]:
            e.scale = (1 + 0.04 * S(t * 5 + c),) * 3                # they breathe; they never blink, or a pause at that moment would lie
        # he only exists in the floor: upside down, on the underside, near the right wall
        u = ease(lin(t, 22.3, 22.6)) * (1 - ease(lin(t, 24.0, 24.2)))
        q = tr(V3((ox + 1.75 + 1.9 * (1 - u), 9.7, 0))) @ Matrix.Diagonal((1, 1, -1, 1)) @ rot(0.25, 4, "Z")
        b2.pose(V3((0, 0, 0)), 0, 1.0, blink)
        b2.g.matrix_world = q
        foc = max(1.2, YD3 - r["y"])
    cam.data.dof.focus_distance = foc
    return {}


def phases():
    """The steps you take, added up, so that the bob never jumps."""
    p, o = 0.0, []
    for i in range(N + 1):
        r = runner(i / FPS)
        p += 2 * PI * 1.42 * (1 / FPS) * (0.25 + 0.75 * r["v"]) * (0.35 if r["air"] else 1)
        o.append(p)
    d = (round(p / (2 * PI)) * 2 * PI - p) / N                  # a whole number of steps: the end meets the beginning
    return [x + d * k for k, x in enumerate(o)]


def light(o, p, q, size, e, col):
    from mathutils import Matrix
    o.data.energy, o.data.color, o.data.size = e, col, size
    o.matrix_world = Matrix.Translation(p) @ (q - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def finish_frame(h, i, t):
    """One finished picture: h is hud.py."""
    import numpy as np
    from PIL import Image
    a0, a1 = B["rw"]
    rw = a0 <= t < a1
    a = h.rewind(i, t, a0, a1, a0 - 1 / FPS, B["back"]) if rw else h.pic(i)
    if a is None:
        return None
    if B["fall"] <= t < a0:                                     # falling: the edges go red
        k = lin(t, B["fall"], B["fall"] + 0.25)
        y, x = np.mgrid[0:h.H, 0:h.W].astype(np.float32)
        v = np.clip(np.hypot((x - h.W / 2) / h.W, (y - h.H / 2) / h.H) - 0.25, 0, 1) * 1.6 * k
        a = a * (1 - v[..., None]) + np.array((0.75, 0.02, 0.05), np.float32) * v[..., None]
    for o in (A["out"], B["out"], C["out"]):                     # through a door: white, and out of it
        k = max(ease(lin(t, o - 0.20, o)) if t < o else 0, 1 - out(lin(t, o, o + 0.35)) if t >= o else 0)
        if k > 0:
            a = a * (1 - k) + k
    f0, f1 = A["flash"]
    if f0 <= t < f0 + 0.12:
        a = a + 0.10 * (1 - (t - f0) / 0.12)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    w = h.word
    room = 0 if t < A["out"] else 1 if t < B["out"] else 2
    tail = t >= D["t0"]
    if not tail and t > 0.3:
        h.pips(im, room, t, room)
    if t < 2.95:
        w(im, "YOU CAN'T BEAT THIS", 268, 84, h.WHT, t + 0.1, 0.0)
        if t > 0.75:
            w(im, "WITHOUT PAUSING", 372, 92, h.YEL, t, 0.75, 0)
    elif t < A["flash"][0] - 0.02:
        w(im, "GET READY TO PAUSE", 290, 82, h.YEL, t, 3.02)
    elif A["ask"][0] <= t < A["ask"][1]:
        w(im, "WHICH DOOR?", 268, 98, h.WHT, t, A["ask"][0])
        h.timer(im, 1 - lin(t, *A["ask"]))
    elif A["go"] <= t < A["out"] - 0.15:
        w(im, "MOON!", 290, 124, h.GRN, t, A["go"], 0)
    elif 9.25 <= t < B["flash"][0] - 0.05:
        w(im, "FIND THE PATH", 290, 96, h.YEL, t, 9.25)
    elif B["ask"][0] <= t < B["ask"][1]:
        w(im, "WHICH TILES?", 268, 98, h.WHT, t, B["ask"][0])
        h.timer(im, 1 - lin(t, *B["ask"]))
    elif B["fall"] - 0.12 <= t < a0:
        w(im, "WRONG TILE!", 330, 116, h.WHT, t, B["fall"] - 0.12, 4)
    elif rw:
        w(im, "REWIND", 330, 116, h.WHT)
    elif a1 <= t < 18.55:
        w(im, "GO LEFT!", 290, 116, h.GRN, t, a1)
    elif C["t0"] + 0.25 <= t < C["ask"][0]:
        w(im, "NO FLASH THIS TIME", 290, 84, h.YEL, t, C["t0"] + 0.25)
    elif C["ask"][0] <= t < C["ask"][1]:
        w(im, "WHICH DOOR?", 268, 98, h.WHT, t, C["ask"][0])
        h.timer(im, 1 - lin(t, *C["ask"]))
    elif C["ask"][1] + 0.05 <= t < C["out"] - 0.15:
        w(im, "THE FLOOR KNEW", 290, 96, h.GRN, t, C["ask"][1] + 0.05)
    elif D["t0"] + 0.25 <= t < 28.1:
        w(im, "DID YOU SEE HIM?", 290, 94, h.WHT, t, D["t0"] + 0.25)
    elif 28.52 <= t < 29.44:
        w(im, "HE WAS IN ALL 3 ROOMS", 290, 84, h.YEL, t, 28.52)
    return im


EP = dict(slug="three", fps=FPS, end=END, A=A, B=B, C=C, D=D)

if __name__ == "__main__":
    import pstage
    pstage.main(sys.modules[__name__])
