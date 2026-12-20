"""CuboLab: "Dá pra ver a Muralha da China do espaço?" (a clay rocket hovers over a clay map with the wall on it).

Facts shown: the wall is long (about 21 mil km with all its branches) but only about 5 to 9 m wide and close in colour to
the land around it. From the space station (about 400 km up) astronauts say it is very hard to see with the naked eye,
at best; from the Moon (about 384 mil km) it is impossible. Cities at night, big roads and airports are much easier.

Act 1-2: VOCÊ in the rocket's porthole over the map. The map is the slab's top shader, drawn in km: as the rocket climbs,
the map zooms out (field width F = 0,3 km x (h / 0,2 km)^0,432, about 8 km at 400 km). The wall is drawn 7 m wide in
the shader, so it really thins below a pixel and vanishes, while a highway (40 m), an airport's runways (60 m) and the
city (km) stay. Near the ground a 3D clay wall with towers and trees sits on top of the shader wall and sinks away once
it is a few pixels wide. Clouds pass, the sky darkens, a station drifts by at 400 km, then night falls on the map.
Act 3 (after a cut): the rocket at the Moon, the Earth a small ball far behind it.
    python tools/explainer/muralha.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N] [--labels-only]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402
from mathutils import Matrix  # noqa: E402

bpy = kit.bpy
V = kit.Vector
END = 46.0
N = int(END * FPS)

# ---- timing (keep in step with muralha_overlay.py) ----
T_UP0, T_UP1 = 6.6, 25.0               # the climb (altitude on a log scale)
T_ST0, T_ST1 = 24.2, 30.6              # the space station drifts by
T_NIGHT = 27.8                         # night falls on the map (1.4 s)
T_GO, T_CUT, T_MOON = 31.0, 32.2, 34.8  # the rocket leaves / cut to the Moon / the counter arrives at 384.000 km
T_CARD = 41.0

# ---- the map ----
MW, MD = 10.0, 9.0                     # slab top size (model units)
H0 = 0.2                               # km: reference altitude, field 0,3 km
P_ZOOM = math.log(8.0 / 0.3) / math.log(400.0 / H0)
S0 = 0.3 / MW                          # km per unit at H0
WALL_W = 0.007                         # km (7 m)
WAVES = [(0.03, 0.05, 0.0), (0.10, 0.21, 1.0), (0.30, 0.85, 2.0), (0.70, 2.9, 0.5)]   # (amplitude, length, phase) km
C0 = sum(a * math.sin(ph) for a, L, ph in WAVES)
CITY = (1.9, -1.7)                     # km
AIR = (-2.3, -1.65)                    # km
AIR_ANG = math.radians(18)
HW_A = ((-6.0, -1.15), (6.0, -2.35))   # highway across the front (km)
HW_B = ((1.55, -6.0), (2.35, 6.0))     # highway through the city, crossing the wall

# ---- the rocket ----
SHIP = V((0.0, 3.0, 3.6))            # where it hovers over the map
X3 = 120.0                             # the Moon set stands far to the right


def wall_y(x):
    return sum(a * math.sin(x / L + ph) for a, L, ph in WAVES) - C0


def wall_dy(x):
    return sum(a / L * math.cos(x / L + ph) for a, L, ph in WAVES)


# altitude keys: (time, log10 km); piecewise linear in log, then a 1 s moving average
KEYS = [(-2.0, math.log10(0.10)), (0.0, math.log10(0.12)), (T_UP0, math.log10(0.30)), (11.5, math.log10(2.5)),
        (16.5, math.log10(25.0)), (21.5, math.log10(190.0)), (T_UP1, math.log10(400.0)), (T_GO, math.log10(400.0))]


def _lraw(t):
    if t >= T_GO:
        k = kit.ramp(t, T_GO, T_MOON)
        k = k ** 1.6 if k < 1 else 1.0
        return kit.lerp(math.log10(400.0), math.log10(384000.0), k)
    for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            return a + (b - a) * (t - t0) / (t1 - t0)
    return KEYS[-1][1]


def _alts():
    out = []
    for i in range(N):
        t = i / FPS
        if t >= T_GO - 0.6:
            out.append(10 ** _lraw(t) if t >= T_GO else None)
            continue
        w = [_lraw((i + j) / FPS) for j in range(-12, 13)]
        out.append(10 ** (sum(w) / len(w)))
    # blend the smoothed climb into the hold before T_GO
    for i in range(N):
        if out[i] is None:
            out[i] = 400.0 if i / FPS < T_GO else 10 ** _lraw(i / FPS)
    return out


ALT = _alts()


def field(h):
    """Width of the map (km) shown across the slab at altitude h (km)."""
    return 0.3 * (min(h, 400.0) / H0) ** P_ZOOM


# ---------------------------------------------------------------- shader helper
class NB:
    def __init__(self, nt):
        self.nt, self.y = nt, 0

    def node(self, kind, **kw):
        n = self.nt.nodes.new(kind)
        n.location = (-300, self.y)
        self.y -= 40
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def _in(self, sock, v):
        if isinstance(v, (int, float)):
            sock.default_value = v
        elif isinstance(v, (tuple, list)):
            sock.default_value = tuple(v)
        else:
            self.nt.links.new(v, sock)

    def m(self, op, a, b=0.0, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self._in(n.inputs[0], a)
        self._in(n.inputs[1], b)
        return n.outputs[0]

    def value(self, name, v):
        n = self.node("ShaderNodeValue")
        n.name = name
        n.outputs[0].default_value = v
        return n.outputs[0]

    def mix(self, fac, a, b):
        n = self.node("ShaderNodeMix", data_type="RGBA")
        ins = [s for s in n.inputs if s.type == "RGBA"]
        self._in(n.inputs[0], fac)
        self._in(ins[0], tuple(a) + (1,) if isinstance(a, tuple) and len(a) == 3 else a)
        self._in(ins[1], tuple(b) + (1,) if isinstance(b, tuple) and len(b) == 3 else b)
        return [s for s in n.outputs if s.type == "RGBA"][0]

    def vec(self, x, y):
        n = self.node("ShaderNodeCombineXYZ")
        self._in(n.inputs[0], x)
        self._in(n.inputs[1], y)
        return n.outputs[0]

    def noise(self, v, scale, detail=3.0):
        n = self.node("ShaderNodeTexNoise")
        self._in(n.inputs["Vector"], v)
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        return n.outputs["Fac"]

    def lerpf(self, k, a, b):
        return self.m("ADD", a, self.m("MULTIPLY", k, self.m("SUBTRACT", b, a)))

    def band(self, x, lo, hi):
        """1 where lo < x < hi."""
        return self.m("MULTIPLY", self.m("GREATER_THAN", x, lo), self.m("LESS_THAN", x, hi))

    def seg_mask(self, qx, qy, a, b, half_w):
        """1 inside a straight strip from a to b (km), half_w wide on each side."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        rx, ry = self.m("SUBTRACT", qx, a[0]), self.m("SUBTRACT", qy, a[1])
        along = self.m("ADD", self.m("MULTIPLY", rx, ux), self.m("MULTIPLY", ry, uy))
        across = self.m("ABSOLUTE", self.m("SUBTRACT", self.m("MULTIPLY", ry, ux), self.m("MULTIPLY", rx, uy)))
        return self.m("MULTIPLY", self.m("LESS_THAN", across, half_w), self.band(along, 0.0, L))


def map_mat():
    """The map on the slab: terrain, the wall (7 m), a city, an airport and two highways; all in km."""
    m = bpy.data.materials.new("map")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    h = NB(nt)
    s = h.value("s", S0)
    night = h.value("night", 0.0)
    geo = h.node("ShaderNodeNewGeometry")
    sep = h.node("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    qx, qy = h.m("MULTIPLY", sep.outputs[0], s), h.m("MULTIPLY", sep.outputs[1], s)
    q = h.vec(qx, qy)
    # terrain: three scales of noise so every zoom level has some variation
    n_fine = h.noise(q, 1 / 0.04, 4.0)
    n_mid = h.noise(q, 1 / 0.6, 4.0)
    n_big = h.noise(q, 1 / 5.0, 3.0)
    olive, ochre, brown, sage = (0.30, 0.38, 0.18), (0.68, 0.52, 0.30), (0.40, 0.28, 0.17), (0.46, 0.50, 0.28)
    col = h.mix(h.m("MULTIPLY", h.m("SUBTRACT", n_big, 0.40), 4.0, clamp=True), olive, ochre)
    col = h.mix(h.m("MULTIPLY", h.m("SUBTRACT", n_mid, 0.50), 4.0, clamp=True), col, brown)
    col = h.mix(h.m("MULTIPLY", h.m("SUBTRACT", n_fine, 0.5), 2.5, clamp=True), col, sage)
    # the city: a lumpy disc of grey blocks
    dcx, dcy = h.m("SUBTRACT", qx, CITY[0]), h.m("SUBTRACT", qy, CITY[1])
    dc = h.m("SQRT", h.m("ADD", h.m("MULTIPLY", dcx, dcx), h.m("MULTIPLY", dcy, dcy)))
    dc = h.m("ADD", dc, h.m("MULTIPLY", h.m("SUBTRACT", h.noise(q, 1 / 0.7, 2.0), 0.5), 1.1))
    city = h.m("SUBTRACT", 1.0, h.m("MULTIPLY", h.m("SUBTRACT", dc, 1.1), 1.6, clamp=True))
    city = h.m("MULTIPLY", city, 1.0, clamp=True)
    vor = h.node("ShaderNodeTexVoronoi")
    h._in(vor.inputs["Vector"], q)
    vor.inputs["Scale"].default_value = 1 / 0.12
    blocks = h.mix(h.m("GREATER_THAN", vor.outputs["Distance"], 0.32), (0.50, 0.47, 0.43), (0.64, 0.60, 0.54))
    col = h.mix(city, col, blocks)
    # roads and the airport
    hw = h.m("MAXIMUM", h.seg_mask(qx, qy, *HW_A, 0.02), h.seg_mask(qx, qy, *HW_B, 0.02))
    ca, sa = math.cos(AIR_ANG), math.sin(AIR_ANG)
    rw = None
    for off in (-0.2, 0.2):
        cx, cy = AIR[0] - sa * off, AIR[1] + ca * off
        a, bb = (cx - 1.5 * ca, cy - 1.5 * sa), (cx + 1.5 * ca, cy + 1.5 * sa)
        k = h.seg_mask(qx, qy, a, bb, 0.03)
        rw = k if rw is None else h.m("MAXIMUM", rw, k)
    apron = h.seg_mask(qx, qy, (AIR[0] - 0.5 * ca - 0.55 * sa, AIR[1] - 0.5 * sa + 0.55 * ca),
                       (AIR[0] + 0.5 * ca - 0.55 * sa, AIR[1] + 0.5 * sa + 0.55 * ca), 0.13)
    col = h.mix(hw, col, (0.22, 0.21, 0.20))
    col = h.mix(apron, col, (0.60, 0.58, 0.55))
    col = h.mix(rw, col, (0.76, 0.74, 0.70))
    # the wall: 7 m wide along y = f(x), a stone colour close to the land's
    fy, fd = None, None
    for a, L, ph in WAVES:
        arg = h.m("ADD", h.m("MULTIPLY", qx, 1 / L), ph)
        t1 = h.m("MULTIPLY", h.m("SINE", arg), a)
        t2 = h.m("MULTIPLY", h.m("COSINE", arg), a / L)
        fy = t1 if fy is None else h.m("ADD", fy, t1)
        fd = t2 if fd is None else h.m("ADD", fd, t2)
    dy = h.m("ABSOLUTE", h.m("SUBTRACT", qy, h.m("SUBTRACT", fy, C0)))
    dw = h.m("DIVIDE", dy, h.m("SQRT", h.m("ADD", h.m("MULTIPLY", fd, fd), 1.0)))
    wall = h.m("LESS_THAN", dw, WALL_W / 2)
    col = h.mix(wall, col, (0.64, 0.56, 0.42))
    # night: the land goes dark, the city, roads and runways light up
    dark = h.mix(h.m("MULTIPLY", night, 0.93), col, (0.010, 0.014, 0.030))
    nt.links.new(dark, b.inputs["Base Color"])
    vor2 = h.node("ShaderNodeTexVoronoi")
    h._in(vor2.inputs["Vector"], q)
    vor2.inputs["Scale"].default_value = 1 / 0.10
    dots = h.m("LESS_THAN", vor2.outputs["Distance"], 0.24)
    core = h.m("SUBTRACT", 1.0, h.m("MULTIPLY", h.m("SUBTRACT", dc, 0.2), 0.8, clamp=True))
    lights = h.m("ADD", h.m("MULTIPLY", dots, h.m("MULTIPLY", city, 2.6)), h.m("MULTIPLY", core, 0.35))
    lights = h.m("ADD", lights, h.m("MULTIPLY", hw, 1.6))
    lights = h.m("ADD", lights, h.m("MULTIPLY", h.m("MAXIMUM", rw, apron), 1.3))
    b.inputs["Emission Color"].default_value = (1.0, 0.68, 0.30, 1)
    nt.links.new(h.m("MULTIPLY", lights, h.m("MULTIPLY", night, night)), b.inputs["Emission Strength"])
    # relief: soft hills
    bump = h.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.05
    nt.links.new(h.m("ADD", h.m("MULTIPLY", n_mid, 0.6), h.m("MULTIPLY", n_big, 0.4)), bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def earth_mat():
    m = bpy.data.materials.new("earth")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.8
    h = NB(nt)
    tc = h.node("ShaderNodeTexCoord")
    n1 = h.noise(tc.outputs["Object"], 2.2, 4.0)
    n2 = h.noise(tc.outputs["Object"], 5.0, 3.0)
    land = h.m("GREATER_THAN", n1, 0.53)
    col = h.mix(land, (0.10, 0.28, 0.55), h.mix(n2, (0.36, 0.50, 0.26), (0.62, 0.52, 0.34)))
    sep = h.node("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ice = h.m("GREATER_THAN", h.m("ABSOLUTE", sep.outputs[2]), 0.86)
    cloud = h.m("GREATER_THAN", h.noise(tc.outputs["Object"], 3.5, 5.0), 0.62)
    col = h.mix(h.m("MAXIMUM", ice, cloud), col, (0.92, 0.92, 0.90))
    nt.links.new(col, b.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- models
def _rocket(M, rng):
    """A rounded clay rocket with a big porthole on its -Y face; VOCÊ sits inside. Root at the base centre."""
    hull, trim = mat("hull", (0.90, 0.86, 0.78)), mat("rtrim", (0.70, 0.33, 0.22))
    ps = [box("rBody", (0, 0, 1.35), (2.2, 2.0, 2.7), hull, 0.48),
          box("rBand", (0, 0, 0.30), (2.28, 2.08, 0.30), trim, 0.12),
          box("rNozzle", (0, 0, -0.12), (1.0, 1.0, 0.36), M["dark"], 0.10)]
    nose = kit.ball("rNose", (0, 0, 2.50), 1.0, trim, 40)
    nose.scale = (1.0, 0.92, 0.95)
    ps.append(nose)
    ps.append(kit.ball("rTip", (0, 0, 3.47), 0.14, hull, 20))
    for sx in (-1, 1):
        f = box("rFin", (sx * 1.22, 0.0, 0.42), (0.36, 1.0, 1.1), trim, 0.12)
        f.rotation_euler.y = sx * 0.25
        ps.append(f)
    # porthole: dark recess, a chunky frame and rivets
    rot = (math.pi / 2, 0, 0)
    ps.append(kit.cyl("rWin", (0, -1.01, 1.55), 0.80, 0.05, M["eye"], 48, rot))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.85, minor_radius=0.10, major_segments=48, minor_segments=12,
                                     location=(0, -1.03, 1.55), rotation=rot)
    fr = bpy.context.object
    for p in fr.data.polygons:
        p.use_smooth = True
    fr.data.materials.append(M["trim"])
    ps.append(fr)
    for k in range(10):
        a = 2 * math.pi * k / 10 + 0.3
        ps.append(kit.ball("rivet", (1.03 * math.cos(a), -1.0, 1.55 + 1.03 * math.sin(a)), 0.05, M["trim"], 12))
    root = kit.group("rocket", ps)
    you = kit.person(M, rng, you=True, marker=False)
    you["size"] = 1.3
    for n in ("legL", "legR"):
        you["parts"][n].scale = (0, 0, 0)
    you["parts"]["torso"].scale.z = 0.45
    you["parts"]["torso"].location.z = 0.585
    you["root"].parent = root
    fmat = mat("flame", (1.0, 0.42, 0.10), emit=(1.0, 0.36, 0.06), strength=0.55, clay=0)
    flame = [kit.ball("flame", (0, 0, 0), 1.0, fmat, 24),
             kit.ball("flameCore", (0, 0, 0), 1.0, mat("flameCore", (1.0, 0.80, 0.35), emit=(1, 0.75, 0.25),
                                                         strength=1.2, clay=0), 20)]
    for f in flame:
        f.parent = root
        f.visible_shadow = False
    for o in ps:
        o.visible_shadow = False
    for o in you["parts"].values():
        o.visible_shadow = False
    return root, you, flame


def _station(M):
    panel, gold = mat("panel", (0.10, 0.16, 0.36)), mat("panelEdge", (0.80, 0.60, 0.22))
    ps = [box("stTruss", (0, 0, 0), (2.5, 0.09, 0.09), M["trim"], 0.02),
          box("stCore", (0, 0, -0.02), (0.34, 0.34, 0.95), M["white"], 0.08),
          box("stNode", (0, 0, 0.30), (0.78, 0.26, 0.24), M["white"], 0.07),
          box("stLab", (0, 0, -0.34), (0.60, 0.24, 0.22), M["trim"], 0.06)]
    for sx in (-1, 1):
        for k in (0, 1):
            x = sx * (0.72 + 0.44 * k)
            ps.append(box("stPanel", (x, 0, 0), (0.34, 0.04, 1.30), panel, 0.015))
            ps.append(box("stEdge", (x, -0.005, 0), (0.05, 0.05, 1.30), gold, 0.01))
    g = kit.group("station", ps)
    for o in ps:
        o.visible_shadow = False
    return g


def _cloud(M, w):
    ps = [kit.ball("cloud", (0, 0, 0), 0.5 * w, M["white"], 24),
          kit.ball("cloud", (-0.42 * w, 0.05 * w, -0.06 * w), 0.34 * w, M["white"], 20),
          kit.ball("cloud", (0.40 * w, -0.04 * w, -0.05 * w), 0.38 * w, M["white"], 20),
          kit.ball("cloud", (0.1 * w, 0.25 * w, 0.08 * w), 0.36 * w, M["white"], 20)]
    for o in ps:
        o.scale = (1.0, 0.8, 0.55)
    return kit.group("cloud", ps)


def build():
    rng = random.Random(51)
    sc, M = kit.start("B")
    sc.render.film_transparent = False
    kit.slab(M, MW, MD, top=map_mat())
    O = dict(M=M)
    O["map"] = bpy.data.materials["map"].node_tree.nodes
    sky = kit.color_mat("sky", emission=0.0)
    O["sky"] = box("backwall", (0, 7.5, 9), (70, 0.4, 30), sky, 0.0)
    star = mat("star", (1.0, 0.95, 0.82), emit=(1.0, 0.93, 0.75), strength=1.2, clay=0)
    O["stars"] = []
    for k in range(60):
        x, z = rng.uniform(-7.5, 7.5), rng.uniform(3.0, 16.0)
        r = rng.uniform(0.05, 0.10)
        o = box("star", (x, 7.28, z), (r, 0.03, r), star, 0.01)
        o.rotation_euler.y = math.pi / 4
        O["stars"].append((o, r, rng.uniform(0, 1)))
    # ---- 3D wall, towers and trees (built at the reference scale S0, grouped so one scale zooms them)
    stone, stone2 = mat("stone", (0.66, 0.58, 0.44)), mat("stone2", (0.56, 0.49, 0.37))
    ground = []
    u = 1.0 / S0                                       # units per km at the reference scale
    wh = 0.0075                                        # wall height (km)
    x = -0.42
    seg = 0.010
    k = 0
    while x < 0.42:
        xm = x + seg / 2
        y, ang = wall_y(xm), math.atan(wall_dy(xm))
        L = seg * math.sqrt(1 + wall_dy(xm) ** 2) * u + 0.03
        b = box("wall", (xm * u, y * u, wh * u / 2), (L, WALL_W * u, wh * u), stone, 0.04, rot=ang)
        ground.append(b)
        nx, ny = -math.sin(ang), math.cos(ang)
        for side in (-1, 1):
            if k % 2 == 0 or side == 1:
                mz = box("merlon", (xm * u + side * nx * WALL_W * u * 0.38, y * u + side * ny * WALL_W * u * 0.38,
                                    wh * u + 0.06), (L * 0.42, 0.06, 0.12), stone2, 0.02, rot=ang)
                ground.append(mz)
        x += seg
        k += 1
    for xt in (-0.36, -0.24, -0.12, 0.0, 0.12, 0.24, 0.36):
        xt += 0.045
        y = wall_y(xt)
        ang = math.atan(wall_dy(xt))
        ground.append(box("tower", (xt * u, y * u, 0.011 * u / 2), (0.011 * u, 0.011 * u, 0.011 * u), stone, 0.05,
                          rot=ang))
        ground.append(box("towerTop", (xt * u, y * u, 0.011 * u + 0.08), (0.012 * u, 0.012 * u, 0.16), stone2, 0.04,
                          rot=ang))
        ground.append(box("towerDoor", (xt * u - 0.0056 * u * math.sin(-ang) * 0, y * u - 0.0056 * u, 0.004 * u),
                          (0.12, 0.02, 0.2), M["eye"], 0.01, rot=0))
    leaf2 = mat("leaf2", (0.36, 0.44, 0.22))
    for j in range(34):
        for _ in range(30):
            tx, ty = rng.uniform(-0.15, 0.15), rng.uniform(-0.105, 0.09)
            if abs(ty - wall_y(tx)) > 0.016:
                break
        s = rng.uniform(1.1, 1.6)
        ps = [box("trunk", (tx * u, ty * u, 0.07 * s), (0.05 * s, 0.05 * s, 0.14 * s), M["shelf"], 0.015),
              kit.ball("crown", (tx * u, ty * u, 0.20 * s), 0.11 * s, M["leaf"] if j % 3 else leaf2, 16)]
        ground += ps
    zt = 0.03 + 0.001
    O["ground"] = kit.group("ground", ground, (0, 0, zt))
    O["gkids"] = [(o, V(o.location)) for o in ground]
    O["wallpt"] = []
    # clouds: (x km, y km, altitude km, width km)
    O["clouds"] = []
    for cx, cy, ca, cw in ((-0.20, -0.25, 1.6, 0.20), (0.35, 0.10, 2.4, 0.30), (-0.45, 0.30, 3.4, 0.42),
                           (0.55, -0.45, 4.6, 0.50), (-0.9, -0.55, 6.0, 0.7)):
        O["clouds"].append((_cloud(M, 1.0), cx, cy, ca, cw))
    # ---- the rocket
    O["rocket"], O["you"], O["flame"] = _rocket(M, rng)
    O["puffs"] = [kit.ball("puff", (0, 0, 0), 0.16, M["white"], 16) for _ in range(6)]
    for p in O["puffs"]:
        p.visible_shadow = False
    O["station"] = _station(M)
    # ---- the Moon set
    kit_slab_at(M, X3)
    moon = mat("moon", (0.62, 0.60, 0.56))
    MC, MR = V((X3 + 1.6, 0.8, 2.75)), 2.7
    O["moon"] = kit.ball("moon", tuple(MC), MR, moon, 64)
    crater = mat("crater", (0.46, 0.45, 0.42))
    for k in range(9):
        th, ph = rng.uniform(-1.0, 1.0), rng.uniform(-0.6, 1.1)
        d = V((math.sin(th) * math.cos(ph), -math.cos(th) * math.cos(ph), math.sin(ph)))
        r = rng.uniform(0.22, 0.48)
        c = kit.ball("crater", tuple(MC + d * (MR - 0.06)), r, crater, 24)
        c.scale = (1, 1, 0.28)
        c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for sx in (-1, 1):
        box("cradle", (MC.x + sx * 1.1, MC.y, 0.18), (0.6, 1.4, 0.5), M["baseA"], 0.08)
    O["earth"] = kit.ball("earth", (X3 + 2.3, 5.5, 8.3), 0.55, earth_mat(), 48)
    nsky = mat("nsky", (0.018, 0.024, 0.055), clay=0)
    box("moonwall", (X3, 7.2, 9), (40, 0.4, 30), nsky, 0.0)
    for k in range(70):
        x, z = rng.uniform(-8, 8), rng.uniform(2.5, 17)
        r = rng.uniform(0.05, 0.10)
        o = box("star", (X3 + x, 6.98, z), (r, 0.03, r), star, 0.01)
        o.rotation_euler.y = math.pi / 4
    # ---- light
    key = M["_key"]
    key.data.energy, key.data.size = 2600, 7.0
    O["key"] = key
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 500, (1.0, 0.9, 0.8), 5.0
    fill = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(fill)
    O["fill"] = fill
    sp = bpy.data.lights.new("shipLight", "SPOT")
    sp.energy, sp.color, sp.spot_size, sp.spot_blend, sp.shadow_soft_size = 0.0, (1.0, 0.86, 0.7), 0.7, 0.6, 1.5
    spot = bpy.data.objects.new("shipLight", sp)
    sc.collection.objects.link(spot)
    O["spot"] = spot
    return sc, O


def kit_slab_at(M, x0):
    """A dark slab for the Moon set (kit.slab only builds at the origin)."""
    box("base", (x0, 0, -0.36), (10.3, 7.3, 0.5), M["baseA"], 0.08)
    box("rim", (x0, 0, -0.07), (10.12, 7.12, 0.12), M["baseB"], 0.04)
    box("top", (x0, 0, 0), (10, 7, 0.06), mat("moonTop", (0.12, 0.12, 0.15)), 0.02)


def _aim_light(o, pos, tgt):
    o.location = pos
    o.rotation_euler = (V(tgt) - V(pos)).to_track_quat("-Z", "Y").to_euler()


def pose(sc, O, i):
    t = i / FPS
    M, you = O["M"], O["you"]
    h = ALT[i]
    moon_act = t >= T_CUT
    # ---- map zoom
    F = field(h)
    s = F / MW
    O["map"]["s"].outputs[0].default_value = s
    nk = kit.ramp(t, T_NIGHT, T_NIGHT + 1.4)
    O["map"]["night"].outputs[0].default_value = nk
    g = S0 / s
    sink = 1 - kit.ramp(t, 11.6, 13.4)                  # the 3D wall sinks once it is a few pixels wide
    O["ground"].scale = (g, g, g)
    O["ground"].location.z = 0.031 - (1 - sink) * 0.02 / S0 * g      # sinks into the map
    for o, b in O["gkids"]:
        o.hide_render = sink <= 0.001 or abs(b.x * g) > MW / 2 - 0.12 or abs(b.y * g) > MD / 2 - 0.12
    # ---- sky: warm blue -> deep blue -> almost black, stars come out
    ks = kit.ramp(math.log10(h), math.log10(3.0), math.log10(150.0))
    c0, c1, c2 = V((0.48, 0.66, 0.80)), V((0.12, 0.22, 0.45)), V((0.020, 0.028, 0.065))
    c = c0.lerp(c1, min(ks * 2, 1.0)).lerp(c2, max(ks * 2 - 1, 0.0))
    O["sky"].color = (c.x, c.y, c.z, 1)
    for o, r, ph in O["stars"]:
        k = kit.ramp(ks, 0.55 + 0.3 * ph, 0.65 + 0.3 * ph) * (0.8 + 0.2 * math.sin(t * 3 + ph * 20))
        o.scale = (k, 1, k)
    # ---- clouds: they pass the rocket and sink towards the map as it climbs
    for cobj, cx, cy, ca, cw in O["clouds"]:
        if h < ca * 0.9 or moon_act:
            cobj.scale = (0, 0, 0)
            continue
        z = SHIP.z * 0.95 * ca / h
        k = 0.8 * cw / s * kit.ramp(h, ca * 0.9, ca * 1.15) * min(1.0, 1.0 / max(1e-3, (h / ca) ** 0.35))
        k *= 1 - kit.ramp(h, 90.0, 200.0)
        cobj.location = ((cx + 0.02 * math.sin(t * 0.4 + cx * 9)) / s, cy / s, 0.04 + z)
        cobj.scale = (k, k, k)
    # ---- rocket and VOCÊ
    rk = O["rocket"]
    climb = kit.ramp(t, T_UP0 - 0.6, T_UP0) * (1 - kit.ramp(t, T_UP1, T_UP1 + 1.2))
    go = kit.ramp(t, T_GO, T_CUT) ** 2
    bob = 0.06 * math.sin(t * 2.2)
    shake = 0.015 * math.sin(t * 37.0) * (climb + go)
    if not moon_act:
        pos = SHIP + V((shake, 0, bob + 9.0 * go - 1.6 * (1 - kit.ramp(t, 4.8, 8.4))))
        tilt = -0.22
        yaw = 0.0
    else:
        land = kit.ramp(t, T_CUT, T_CUT + 1.4)
        pos = V((X3 - 1.5, -1.0, 5.3)) + V((0, 0, bob + 6.0 * (1 - land) ** 2))
        tilt = 0.12
        yaw = -0.12
    rk.location = pos
    rk.rotation_euler = (tilt, 0.02 * math.sin(t * 1.3), yaw)
    S = 1.7
    rk.scale = (S, S, S)
    # flame: a small hover flame, long during the climb and the departure
    fl = (0.55 + 0.9 * climb + 1.6 * go) if not moon_act else 0.3 + 0.6 * (1 - kit.ramp(t, T_CUT, T_CUT + 1.4))
    fl *= 1 + 0.08 * math.sin(t * 41.0) + 0.05 * math.sin(t * 23.0)
    O["flame"][0].location = (0, 0, -0.30 - 0.55 * fl)
    O["flame"][0].scale = (0.36, 0.36, 0.62 * fl)
    O["flame"][1].location = (0, 0, -0.28 - 0.35 * fl)
    O["flame"][1].scale = (0.2, 0.2, 0.36 * fl)
    for j, b in enumerate(O["puffs"]):
        ph = (t * 1.1 + j / 6) % 1.0
        r = min(ph / 0.15, 1.0) * (1 - ph) * (0.9 + 0.2 * (j % 3)) * (climb + go) * (0.0 if moon_act else 1.0)
        b.location = pos + V((0.35 * math.sin(j * 2.3), 0.15 * math.cos(j * 1.7), -0.9 - ph * 2.4))
        b.scale = (r * (1 + ph), r * (1 + ph), r * (1 + ph))
    # VOCÊ: peers down at the map, cheers at 400 km, looks for the wall, at the Moon turns to the Earth
    peer = 0.30 if not moon_act else 0.0
    look = 0.0
    arms = False
    if 25.0 < t < 26.6:
        arms = math.sin(t * 9.0) > -0.3
    if 26.8 < t < T_NIGHT:
        look = 0.35 * math.sin((t - 26.8) * 2.6)            # looking left and right for the wall
    if moon_act:
        look = 0.45 * kit.ramp(t, 34.2, 35.2)
        peer = -0.15 * kit.ramp(t, 34.2, 35.2)
    kit.pose_person(you, (0.0, -1.18, 0.51), (math.sin(look), -math.cos(look)), False, t, 1.0,
                    squint=(30.2 < t < 31.0) or (37.2 < t < 38.2), arms_up=arms, tilt=(peer, 0.0))
    for n in ("armL", "armR"):
        you["parts"][n].scale = (1, 1, 1) if arms else (0, 0, 0)
    # ---- the space station drifts by behind the rocket
    st = O["station"]
    if T_ST0 <= t <= T_ST1 and not moon_act:
        k = (t - T_ST0) / (T_ST1 - T_ST0)
        st.location = (kit.lerp(-6.5, 6.5, k), 3.6, 7.2 + 0.4 * math.sin(k * 3))
        st.rotation_euler = (0.25, 0.15 * math.sin(t * 0.7), 0.25 + 0.3 * k)
        st.scale = (0.95, 0.95, 0.95)
    else:
        st.scale = (0, 0, 0)
    # ---- camera and light
    cam = M["_cam"]
    if not moon_act:
        k_in = 1 - kit.ramp(t, 4.6, 8.2)                    # starts close on the rocket and the wall
        tgt = V((0.0, 0.9, 4.3)).lerp(V((0.2, 0.8, 3.75)), k_in)
        lens = 1.0 / kit.lerp(1 / 48.0, 1 / 56.0, k_in)
        kit.aim(M, tgt, az=-90, el=kit.lerp(38.0, 40.0, k_in), dist=30.0, lens=lens, focus=tuple(pos + V((0, -1, 1.5))))
        cam.data.dof.aperture_fstop = 5.0
        _aim_light(O["key"], (-9, -11, 16), (0, 0, 1))
        _aim_light(O["fill"], (6, -12, 4), (0, 0, 1.5))
        O["key"].data.energy = kit.lerp(2600, 1700, nk)
        O["fill"].data.energy = kit.lerp(500, 260, nk)
        sp = O["spot"]
        _aim_light(sp, tuple(pos + V((-2.0, -5.0, 3.5))), tuple(pos + V((0, 0, 1.4))))
        sp.data.energy = 700 * nk
    else:
        k = kit.ramp(t, T_CUT, 40.0)
        tgt = V((X3 + 0.1, 0.0, 5.9)).lerp(V((X3 - 0.1, 0.0, 6.0)), k)
        kit.aim(M, tgt, az=-90, el=12.0, dist=30.0, lens=kit.lerp(52.0, 57.0, k),
                focus=tuple(pos + V((0, -1, 1.5))))
        cam.data.dof.aperture_fstop = 2.2
        _aim_light(O["key"], (X3 - 10, -12, 13), (X3, 0, 3))
        _aim_light(O["fill"], (X3 + 7, -12, 5), (X3, 0, 4))
        O["key"].data.energy, O["fill"].data.energy = 2400, 420
        O["spot"].data.energy = 0.0
    # ---- points for the overlay
    head = pos + (Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(tilt, 3, "X")) @ (V((0.0, -1.1, 2.55)) * S)
    wx = 0.06
    wy = wall_y(wx)
    ang = math.atan(wall_dy(wx))
    nx, ny = -math.sin(ang), math.cos(ang)
    wa = V(((wx + nx * WALL_W * 0.5) / s, (wy + ny * WALL_W * 0.5) / s, 0.035 + 0.0075 / s * max(sink, 0)))
    wb = V(((wx - nx * WALL_W * 0.5) / s, (wy - ny * WALL_W * 0.5) / s, wa.z))
    # a point on the wall that stays in view while zooming: along the curve at a fixed screen offset
    xv = -0.30 * F
    wall_pt = (xv / s, wall_y(xv) / s, 0.04)
    city_pt = (CITY[0] / s, CITY[1] / s, 0.04)
    air_pt = (AIR[0] / s, AIR[1] / s, 0.04)
    hy = 2.5
    hw_pt = ((HW_B[0][0] + (HW_B[1][0] - HW_B[0][0]) * (hy - HW_B[0][1]) / (HW_B[1][1] - HW_B[0][1])) / s, hy / s, 0.04)
    return {"pts": {"you": tuple(head), "wa": tuple(wa), "wb": tuple(wb), "wall": wall_pt, "city": city_pt,
                    "air": air_pt, "hw": hw_pt, "st": tuple(st.location + V((0, 0, 0.9))),
                    "earth": tuple(O["earth"].location), "moon": (X3 + 1.6, 0.8 - 2.7, 3.4)},
            "alt": round(h, 4), "field": round(F, 4), "wallpx": round(WALL_W / F * MW, 6), "night": round(nk, 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)
