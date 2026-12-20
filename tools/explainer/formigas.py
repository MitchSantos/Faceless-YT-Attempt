"""CuboLab: "Quantas formigas existem no mundo?" (a clay picnic, a seesaw and a globe on the desk).

Facts shown (Schultheiss et al., PNAS 2022, an estimate): about 20 quadrillion ants on Earth (20 x 10^15, a 20
followed by 15 zeros); about 2.5 million for each person (20 quadrillion / about 8 billion people); all ants
together weigh about 1/5 of all humans together (dry carbon mass, about 12 million tonnes for the ants); most of
them live in the tropics. The seesaw is symbolic: one pile is all the ants, five equal piles balance all humans.
Four sets sit side by side on the desk (picnic, seesaw, globe); the camera pans between them and cuts back to the
picnic for the close. Everything is a pure function of the frame index.
    python tools/explainer/formigas.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 46.0
N = int(END * FPS)
V = kit.Vector
bpy = kit.bpy
from mathutils import Matrix  # noqa: E402

# ---- timing (keep in step with formigas_overlay.py) ----
T_LINE = 3.0                              # the ant lines start coming out of the anthills; camera pulls back
T_PULL1 = 5.6
T_CNT0, T_LAND, T_ZEROS = 3.3, 12.0, 13.4
T_DIV, T_DIV1 = 15.0, 16.8                # camera in to VOCÊ
T_MOUND0, T_MOUND1 = 17.0, 20.4           # your share piles up
T_PAN1, T_PAN1B = 23.0, 25.0              # pan to the seesaw
T_CROWD, T_PILE1 = 24.7, 25.9
T_PILES = (28.6, 29.3, 30.0, 30.7)        # piles 2..5
T_LEVEL = 31.2
T_PAN2, T_PAN2B = 34.0, 35.8              # pan to the globe
T_GANTS0, T_GANTS1 = 35.3, 36.5
T_BACK = 38.4                             # cut back to the picnic
T_WAVE0, T_WAVE1 = 38.7, 39.9
T_GRAB, T_LEAVE = 40.0, 40.6
T_CARD = 41.0

# ---- layout ----
GR = 0.03                                 # top of the grass
BL_X0, BL_X1, BL_Y0, BL_Y1 = -1.6, 0.8, -0.5, 1.5
BL_TOP = GR + 0.035
YOU_P = (-0.7, 1.02)
PLATE = (-0.2, 0.38)
CRUMB0 = (0.16, 0.06)
HERO0 = (0.47, 0.33)
MOUND = (1.75, 1.35)
MR, MH = 0.82, 1.18
HOLES = [(1.95, -2.35), (-2.15, -2.35), (-2.25, 2.55)]
LINE_PTS = [
    [(1.95, -2.35), (1.75, -1.45), (1.05, -0.55), (0.32, 0.12)],
    [(-2.15, -2.35), (-1.85, -1.35), (-1.1, -0.55), (-0.55, 0.0)],
    [(-2.25, 2.55), (-2.05, 1.75), (-1.2, 1.05), (-0.55, 0.62)],
]
A_LINE, A_MOUND, A_PILE, A_GLOBE, A_HERO = 0.17, 0.13, 0.115, 0.115, 0.50
SPEED = 0.75
SX = 9.3                                 # seesaw set
GX, GY, GR_ = 17.0, 0.4, 1.85             # globe set, globe radius
GZ = 0.78 + GR_
PIV_Z = 0.98
TILT = math.radians(14.0)
PILE_XY = [(1.30, -0.38), (0.55, -0.38), (2.05, -0.38), (0.92, 0.40), (1.67, 0.40)]
PILE_R, PILE_H = 0.38, 0.46
TROP = math.radians(23.4)

# ---- the ant lines: each loop goes out to the plate and back on a parallel lane ----


def _loop(pts, off=0.13):
    out = [V((x, y, 0)) for x, y in pts]
    back = []
    for k in range(len(out)):
        a, b = out[max(k - 1, 0)], out[min(k + 1, len(out) - 1)]
        d = (b - a).normalized()
        nrm = V((-d.y, d.x, 0))
        back.append(out[k] + nrm * off)
    pl = out + back[::-1]
    seg = [(pl[k + 1] - pl[k]).length for k in range(len(pl) - 1)]
    return pl, seg


LOOPS = [_loop(p) for p in LINE_PTS]


def loop_at(li, s):
    """Point and heading at distance s along loop li (s in 0..length)."""
    pl, seg = LOOPS[li]
    for k, L in enumerate(seg):
        if s <= L or k == len(seg) - 1:
            u = min(max(s / L, 0.0), 1.0)
            p = pl[k].lerp(pl[k + 1], u)
            d = pl[k + 1] - pl[k]
            if k < len(seg) - 1 and s > L - 0.12:      # round the corners a little
                d2 = pl[k + 2] - pl[k + 1]
                w = (s - (L - 0.12)) / 0.24
                d = d.normalized().lerp(d2.normalized(), w)
            return p, math.atan2(d.y, d.x)
        s -= L
    return pl[-1], 0.0


LOOP_LEN = [sum(seg) for _, seg in LOOPS]


def _emits():
    out = []
    for li, L in enumerate(LOOP_LEN):
        win = L / SPEED - 0.9                                    # all emitted within one lap: no two meet
        start = T_LINE + 0.25 * li + (0.0 if li < 2 else 1.6)
        win2 = win - (start - T_LINE)
        n = int(win2 * 0.62 * SPEED / 0.20)
        ts = [start + win2 * (k / n) ** 0.62 for k in range(n)]
        out.append(ts)
    for ts in out:
        assert min(b - a for a, b in zip(ts, ts[1:])) * SPEED >= 0.19, "ants too close"
    return out


EMITS = _emits()


def fib_dome(n, zmin=0.12, seed=0):
    """n roughly even unit directions on the upper part of a sphere (z > zmin)."""
    out, k, g = [], 0, math.pi * (3 - math.sqrt(5))
    tot = int(n / (1 - zmin) * 1.0) + 2
    for i in range(tot):
        z = 1 - (i + 0.5) / tot * (1 - zmin) - 0.0
        r = math.sqrt(max(0.0, 1 - z * z))
        a = i * g + seed
        out.append(V((r * math.cos(a), r * math.sin(a), z)))
    return out[:n]


# ---- the globe's land: rough continents as clay patches (lat, lon, angular radius in degrees) ----
CAPS = [(-5, -62, 15), (-20, -52, 12), (-34, -64, 8), (7, -70, 7), (-12, -72, 8),
        (6, 20, 17), (-14, 26, 13), (20, 8, 13), (22, 30, 10), (-27, 25, 9), (12, 40, 7),
        (50, 15, 10), (56, 32, 11), (45, 2, 6), (62, 15, 6),
        (52, 80, 20), (38, 100, 16), (62, 110, 15), (24, 78, 9), (15, 103, 8), (32, 50, 10),
        (-2, 113, 6), (-5, 140, 6), (-25, 134, 12),
        (45, -100, 18), (60, -110, 15), (36, -86, 10), (20, -101, 8), (14, -88, 5), (66, -75, 9), (72, -40, 9)]


def sph(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return V((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)))


BUMP = 0.22                                # how far a land patch stands proud of the sea (times its radius)


def land_height(d):
    """Radius of the globe's surface in direction d (unit), counting the land patches."""
    best = GR_
    for lat, lon, rd in CAPS:
        c = sph(lat, lon)
        rc = GR_ * math.sin(math.radians(rd))
        a = math.acos(max(-1.0, min(1.0, d.dot(c))))
        lat_d = GR_ * math.sin(a)
        if a < math.pi / 2 and lat_d < rc:
            top = GR_ - 0.06 * rc + BUMP * rc * math.sqrt(1 - (lat_d / rc) ** 2) - GR_ * (1 - math.cos(a))
            best = max(best, top)
    return best


def _globe_ants():
    rng = random.Random(77)
    out = []
    while len(out) < 230:
        lat, lon, rd = CAPS[rng.randrange(len(CAPS))]
        c = sph(lat, lon)
        # a random point within 80% of the cap
        t1 = c.orthogonal().normalized()
        t2 = c.cross(t1)
        a = math.radians(rd) * 0.8 * math.sqrt(rng.random())
        b = rng.uniform(0, 2 * math.pi)
        d = (c * math.cos(a) + (t1 * math.cos(b) + t2 * math.sin(b)) * math.sin(a)).normalized()
        la = math.asin(d.z)
        if abs(la) > TROP and rng.random() > 0.13:
            continue
        if any((d - e).length < 0.045 for e, _, _ in out):
            continue
        out.append((d, land_height(d), rng.uniform(0, 2 * math.pi)))
    return out


GANTS = _globe_ants()


# ---- builders ----
def seg_cyl(name, a, b, r, m):
    a, b = V(a), V(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.name = name
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def blob(name, loc, radii, m, seg=24):
    o = kit.ball(name, loc, 1.0, m, seg)
    o.scale = radii
    return o


def ant_parts(body_m, eye_m, pupil_m):
    """A chunky, friendly ant about 1 unit long, head along +x, feet at z = 0. Returns (body parts, legs, hips)."""
    body = [blob("gaster", (-0.30, 0, 0.31), (0.25, 0.20, 0.19), body_m),
            blob("petiole", (-0.07, 0, 0.29), (0.06, 0.05, 0.05), body_m, 12),
            blob("thorax", (0.06, 0, 0.30), (0.14, 0.095, 0.09), body_m),
            blob("head", (0.31, 0, 0.38), (0.165, 0.16, 0.15), body_m)]
    for sy in (-1, 1):
        body.append(blob("eye", (0.40, sy * 0.075, 0.43), (0.06, 0.055, 0.06), eye_m, 16))
        body.append(blob("pupil", (0.448, sy * 0.078, 0.428), (0.022, 0.03, 0.036), pupil_m, 12))
        body.append(seg_cyl("antenna", (0.36, sy * 0.06, 0.50), (0.46, sy * 0.15, 0.70), 0.019, body_m))
        body.append(blob("antTip", (0.465, sy * 0.155, 0.71), (0.04, 0.04, 0.04), body_m, 12))
    legs, hips = [], []
    for dx in (-0.10, 0.0, 0.10):
        for sy in (-1, 1):
            hip = V((0.06 + dx * 0.6, sy * 0.06, 0.27))
            knee = V((0.06 + dx * 1.6, sy * 0.25, 0.36))
            foot = V((0.06 + dx * 2.6, sy * 0.34, 0.02))
            parts = [seg_cyl("legA", hip, knee, 0.026, body_m), seg_cyl("legB", knee, foot, 0.024, body_m),
                     blob("knee", knee, (0.03, 0.03, 0.03), body_m, 10)]
            legs.append(parts)
            hips.append(hip)
    return body, legs, hips


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    o.data.transform(o.matrix_basis)                     # bake the active part's transform into the mesh
    o.matrix_basis = Matrix.Identity(4)
    return o


def to_origin(o, origin):
    """Move an object's origin to `origin` (world), keeping the mesh where it is."""
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.data.transform(Matrix.Translation(-V(origin)))
    o.location = origin


def instances(me, n, name="ant"):
    out = []
    for _ in range(n):
        o = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(o)
        o.scale = (0, 0, 0)
        out.append(o)
    return out


def cone(name, loc, r1, r2, h, m, verts=32):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=h, location=loc)
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    bv = o.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = min(0.04, r1 * 0.3, h * 0.3), 3, "ANGLE"
    o.data.materials.append(m)
    return o


def land_mat(root):
    """Clay land: green inside the tropics, khaki outside (measured on the globe's own axis)."""
    m = mat("land", (1, 1, 1))
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.object = root
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    nt.links.new(sep.outputs["Z"], ab.inputs[0])
    dv = nt.nodes.new("ShaderNodeMath")
    dv.operation = "DIVIDE"
    dv.inputs[1].default_value = GR_ * 1.05
    nt.links.new(ab.outputs[0], dv.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e0, e1 = ramp.color_ramp.elements
    z = math.sin(TROP)
    e0.position, e0.color = z - 0.04, (0.20, 0.52, 0.18, 1)
    e1.position, e1.color = z + 0.04, (0.66, 0.60, 0.40, 1)
    nt.links.new(dv.outputs[0], ramp.inputs["Fac"])
    mix = next((n for n in nt.nodes if n.type == "MIX"), None)
    if mix:
        nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    else:
        nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def sit(you):
    """Seated on the blanket, legs forward. Call after kit.pose_person (which lowered nothing)."""
    p = you["parts"]
    for e, sx in (("legL", -1), ("legR", 1)):
        p[e].rotation_euler = (math.pi / 2, 0, 0)
        p[e].location = (sx * 0.085, -0.13, 0.235)


def build():
    rng = random.Random(31)
    sc, M = kit.start("B")
    box("backdrop", (14, 10.5, 9), (110, 0.4, 30), mat("backdrop", (0.25, 0.37, 0.38)), 0.0)
    grass = mat("grass", (0.36, 0.50, 0.26))
    grass2 = mat("grass2", (0.31, 0.45, 0.23))
    dirt = mat("dirt", (0.52, 0.36, 0.22))
    hole = mat("hole", (0.08, 0.05, 0.03), 0.9, clay=0)
    blanketA = mat("blanketA", (0.92, 0.86, 0.74))
    blanketB = mat("blanketB", (0.72, 0.28, 0.20))
    cookie = mat("cookie", (0.80, 0.56, 0.30))
    choc = mat("choc", (0.22, 0.12, 0.07))
    antm = mat("ant", (0.30, 0.10, 0.06))
    eye_m = mat("antEye", (0.96, 0.94, 0.90))
    pupil = M["eye"]
    pile_m = mat("pileDirt", (0.50, 0.32, 0.19))
    O = dict(M=M)

    # ======== set 1: the picnic ========
    box("base", (0, 0.1, -0.36), (6.0, 6.8, 0.5), M["baseA"], 0.08)
    box("rim", (0, 0.1, -0.07), (5.82, 6.62, 0.12), M["baseB"], 0.04)
    box("grass", (0, 0.1, 0.0), (5.7, 6.5, 0.06), grass, 0.03)
    trng = random.Random(8)
    for _ in range(46):                                   # little tufts of clay grass
        x, y = trng.uniform(-2.7, 2.7), trng.uniform(-3.0, 3.2)
        if BL_X0 - 0.2 < x < BL_X1 + 0.2 and BL_Y0 - 0.2 < y < BL_Y1 + 0.2:
            continue
        if any(math.dist((x, y), h) < 0.55 for h in HOLES) or math.dist((x, y), MOUND) < MR + 0.2:
            continue
        cone("tuft", (x, y, GR + 0.06), 0.07, 0.0, 0.14, grass2, 6).rotation_euler.z = trng.uniform(0, 6)
    nx, ny = 6, 5
    tw, td = (BL_X1 - BL_X0) / nx, (BL_Y1 - BL_Y0) / ny
    for i in range(nx):
        for j in range(ny):
            box("blanket", (BL_X0 + tw * (i + 0.5), BL_Y0 + td * (j + 0.5), GR + 0.012), (tw + 0.002, td + 0.002, 0.035),
                blanketA if (i + j) % 2 else blanketB, 0.006)
    kit.cyl("plate", (PLATE[0], PLATE[1], BL_TOP + 0.02), 0.34, 0.04, M["white"], 40)
    crng = random.Random(3)
    for k, (cx, cy) in enumerate(((-0.33, 0.45), (-0.08, 0.47), (-0.2, 0.27))):
        kit.cyl("cookie", (cx, cy, BL_TOP + 0.07 + 0.012 * k), 0.12, 0.05, cookie, 28)
        for _ in range(4):
            a, r = crng.uniform(0, 6.28), crng.uniform(0.02, 0.08)
            box("chip", (cx + r * math.cos(a), cy + r * math.sin(a), BL_TOP + 0.097 + 0.012 * k), (0.03, 0.03, 0.02), choc, 0.008)
    crumb = blob("crumb", (0, 0, 0), (0.065, 0.055, 0.04), cookie, 16)
    cchip = box("crumbChip", (0.015, -0.01, 0.035), (0.025, 0.025, 0.02), choc, 0.008)
    O["crumb"] = kit.group("crumbRoot", [crumb, cchip])
    # a basket and a cup behind
    box("basket", (-1.3, 1.62, 0.2), (0.62, 0.42, 0.36), M["shelf"], 0.06)
    box("basketLid", (-1.3, 1.62, 0.41), (0.66, 0.46, 0.06), dirt, 0.03)
    kit.cyl("cup", (0.25, 0.95, BL_TOP + 0.1), 0.08, 0.2, M["accent"], 20)
    # bushes at the back
    for bx, by, r in ((2.25, 2.85, 0.5), (1.6, 3.05, 0.38), (-1.2, 3.05, 0.42), (2.55, 2.2, 0.3)):
        kit.ball("bush", (bx, by, GR + r * 0.6), r, M["leaf"], 28)
    for hx, hy in HOLES:
        cone("anthill", (hx, hy, GR + 0.08), 0.36, 0.12, 0.16, dirt)
        kit.cyl("hole", (hx, hy, GR + 0.158), 0.085, 0.01, hole, 20)

    # VOCÊ, seated
    you = kit.person(M, rng, you=True)
    O["you"] = you

    # the mound (your share): a dome plus ants on it
    O["mound"] = blob("mound", (MOUND[0], MOUND[1], GR), (MR, MR, MH), pile_m, 40)

    # the ant mesh
    body, legs, hips = ant_parts(antm, eye_m, pupil)
    ant_me = join(body + [p for lg in legs for p in lg], "antSrc").data
    bpy.data.objects.remove(bpy.data.objects["antSrc"])
    # the hero ant: body, and six legs that can move
    body, legs, hips = ant_parts(antm, eye_m, pupil)
    hb = join(body, "heroBody")
    hl = []
    for lg, hip in zip(legs, hips):
        o = join(lg, "heroLeg")
        to_origin(o, hip)
        hl.append(o)
    O["hero"] = kit.group("hero", [hb] + hl)
    O["hero_legs"] = hl

    O["line"] = [instances(ant_me, 2 * len(ts)) for ts in EMITS]
    O["mound_dirs"] = fib_dome(260, 0.08, 0.3)
    O["mound_ants"] = instances(ant_me, len(O["mound_dirs"]))

    # ======== set 2: the seesaw ========
    box("base", (SX, 0.3, -0.36), (7.4, 3.6, 0.5), M["baseA"], 0.08)
    box("rim", (SX, 0.3, -0.07), (7.22, 3.42, 0.12), M["baseB"], 0.04)
    box("top", (SX, 0.3, 0.0), (7.1, 3.3, 0.06), M["floor"][0], 0.02)
    f = kit.cyl("fulcrum", (SX, 0.0, 0.48), 0.62, 1.0, M["shelf"], 3, (math.pi / 2, -math.pi / 2, 0))
    f.scale = (1.0, 0.85, 1.0)
    box("fulcrumFoot", (SX, 0.0, 0.08), (1.6, 1.2, 0.12), M["baseB"], 0.04)
    plank = bpy.data.objects.new("plank", None)
    bpy.context.collection.objects.link(plank)
    plank.location = (SX, 0.0, PIV_Z)
    box("plankBoard", (0, 0, 0.07), (5.0, 1.75, 0.14), M["wall"], 0.05).parent = plank
    for sx in (-1, 1):
        box("plankEnd", (sx * 2.46, 0, 0.22), (0.12, 1.75, 0.18), M["trim"], 0.04).parent = plank
        box("stop", (SX + sx * 2.2, 0.0, 0.1), (0.5, 0.9, 0.14), M["baseB"], 0.04)
    O["plank"] = plank
    crowd = []
    for r, y in enumerate((0.5, 0.0, -0.5)):
        for c in range(5):
            p = kit.person(M, rng)
            p["root"].parent = plank
            p["xy"] = (-2.2 + c * 0.42 + (0.12 if r == 1 else 0.0) + rng.uniform(-0.04, 0.04), y + rng.uniform(-0.05, 0.05))
            crowd.append(p)
    O["crowd"] = crowd
    piles = []
    pdirs = fib_dome(58, 0.1, 1.1)
    for k, (px, py) in enumerate(PILE_XY):
        e = bpy.data.objects.new("pile", None)
        bpy.context.collection.objects.link(e)
        e.parent = plank
        e.location = (px, py, 0.14)
        d = blob("pileDome", (0, 0, 0), (PILE_R, PILE_R, PILE_H), pile_m, 28)
        d.parent = e
        for j, dd in enumerate(pdirs):
            a = bpy.data.objects.new("ant", ant_me)
            bpy.context.collection.objects.link(a)
            a.parent = e
            a.matrix_basis = surface_matrix(V((0, 0, 0)), dd, PILE_R, PILE_H, A_PILE, j * 2.4)
        e.scale = (0, 0, 0)
        piles.append(e)
    O["piles"] = piles

    # ======== set 3: the globe ========
    box("base", (GX, GY, -0.36), (5.0, 3.6, 0.5), M["baseA"], 0.08)
    box("rim", (GX, GY, -0.07), (4.82, 3.42, 0.12), M["baseB"], 0.04)
    box("top", (GX, GY, 0.0), (4.7, 3.3, 0.06), M["floor"][1], 0.02)
    kit.cyl("globeFoot", (GX, GY, 0.15), 0.85, 0.24, M["shelf"], 40)
    kit.cyl("globePost", (GX, GY, 0.5), 0.11, 0.6, M["trim"], 20)
    groot = bpy.data.objects.new("globe", None)
    bpy.context.collection.objects.link(groot)
    groot.location = (GX, GY, GZ)
    sea = kit.ball("sea", (GX, GY, GZ), GR_, mat("sea", (0.26, 0.44, 0.58)), 64)
    sea.parent = groot
    sea.location = (0, 0, 0)
    lm = land_mat(groot)
    for lat, lon, rd in CAPS:
        c = sph(lat, lon)
        rc = GR_ * math.sin(math.radians(rd))
        o = kit.ball("land", (0, 0, 0), 1.0, lm, 32)
        o.parent = groot
        o.matrix_basis = Matrix.LocRotScale(c * (GR_ * math.cos(math.radians(rd)) - 0.06 * rc + 0.0),
                                            c.to_track_quat("Z", "Y"), V((rc, rc, BUMP * rc)))
    gants = []
    for d, h, hd in GANTS:
        a = bpy.data.objects.new("ant", ant_me)
        bpy.context.collection.objects.link(a)
        a.parent = groot
        a["base"] = [list(r) for r in surface_matrix_r(d, h, A_GLOBE, hd)]
        a.scale = (0, 0, 0)
        gants.append(a)
    O["globe"], O["gants"] = groot, gants

    # ---- light (follows the camera, see pose) ----
    key = M["_key"]
    key.data.energy, key.data.size = 2300, 7.5
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 560, (1.0, 0.9, 0.8), 6.0
    fill = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(fill)
    O["fill"] = fill
    return sc, O


def tangent_frame(n, heading):
    """Rotation whose z is n and whose x (the ant's forward) is at angle `heading` around n."""
    n = n.normalized()
    t1 = (V((0, 0, 1)).cross(n) if abs(n.z) < 0.95 else V((1, 0, 0)).cross(n)).normalized()
    t2 = n.cross(t1)
    x = t1 * math.cos(heading) + t2 * math.sin(heading)
    y = n.cross(x)
    m = Matrix((x, y, n)).transposed()
    return m.to_quaternion()


def surface_matrix(c, d, rx, rz, s, heading):
    """An ant standing on an ellipsoid dome (radii rx, rx, rz) centred at c, in direction d."""
    p = c + V((d.x * rx, d.y * rx, d.z * rz))
    n = V((d.x / rx, d.y / rx, d.z / rz)).normalized()
    return Matrix.LocRotScale(p - n * 0.01, tangent_frame(n, heading), V((s, s, s)))


def surface_matrix_r(d, h, s, heading):
    return Matrix.LocRotScale(d * (h - 0.006), tangent_frame(d, heading), V((s, s, s)))


def on_blanket(x, y):
    """Height of the ground under (x, y): grass, or the blanket (with a soft step at its edge)."""
    e = min(x - BL_X0, BL_X1 - x, y - BL_Y0, BL_Y1 - y)
    return GR + (BL_TOP - GR) * kit.smooth((e + 0.04) / 0.08)


def place_ant(o, x, y, ang, s, t, ph, z=None, bob=True):
    zz = on_blanket(x, y) if z is None else z
    w = math.sin(t * 15.0 + ph)
    o.location = (x, y, zz + (0.006 * abs(w) if bob else 0.0))
    o.rotation_euler = (0, 0, ang + (0.07 * w if bob else 0.0))
    o.scale = (s, s, s)


def hero_pos(t):
    """The hero ant: on the blanket by the crumb; at the end it takes the crumb back to the anthill."""
    pts = [V((HERO0[0], HERO0[1], 0)), V((0.75, -0.75, 0)), V((1.45, -1.35, 0)), V((1.75, -1.85, 0)), V((1.95, -2.35, 0))]
    face0 = math.atan2(CRUMB0[1] - HERO0[1], CRUMB0[0] - HERO0[0])
    if t < T_LEAVE:
        return pts[0], face0, False
    s = 0.42 * (t - T_LEAVE) - 0.42 * 0.3 * (1 - math.exp(-(t - T_LEAVE) / 0.3))     # eased start
    for a, b in zip(pts, pts[1:]):
        L = (b - a).length
        if s <= L:
            d = b - a
            ang = math.atan2(d.y, d.x)
            ang = face0 + ((ang - face0 + math.pi) % (2 * math.pi) - math.pi) * kit.ramp(t, T_LEAVE - 0.4, T_LEAVE + 0.3)
            return a.lerp(b, s / L), ang, True
        s -= L
    return pts[-1], math.atan2(-1, 0.4), True


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    back = t >= T_BACK

    # ---- VOCÊ ----
    you = O["you"]
    wow = kit.ramp(t, T_MOUND1, T_MOUND1 + 0.3) * (1 - kit.ramp(t, T_MOUND1 + 1.8, T_MOUND1 + 2.2))
    look_m = kit.ramp(t, T_MOUND0 - 0.3, T_MOUND0 + 0.4) * (1 - kit.ramp(t, T_PAN1 + 0.5, T_PAN1 + 1.2))
    look_a = kit.ramp(t, T_WAVE0 - 0.2, T_WAVE0 + 0.3)
    ang = math.radians(-90 + 38 * look_m - 25 * look_a) + 0.04 * math.sin(t * 1.1)
    hop = 0.08 * wow * abs(math.sin((t - T_MOUND1) * 7.0))
    kit.pose_person(you, (YOU_P[0], YOU_P[1], BL_TOP - 0.15 * you["size"] + hop), (math.cos(ang), math.sin(ang)),
                    False, t, 1.0, squint=False, arms_up=wow > 0.5)
    sit(you)
    if wow > 0.5:
        for e in ("eyeL", "eyeR"):
            you["parts"][e].scale.z = 1.35
    you["parts"]["arrow"].location.z = 1.55 + 0.04 * math.sin(t * 5.0)

    # ---- the hero ant and the crumb ----
    hp, ha, walking = hero_pos(t)
    hero = O["hero"]
    s = A_HERO
    turn = kit.ramp(t, T_WAVE0 - 0.35, T_WAVE0) * (1 - kit.ramp(t, T_WAVE1 - 0.1, T_GRAB))
    ha += (-math.pi / 2 - ha) * 0.8 * turn                # turns to the camera to wave
    zz = on_blanket(hp.x, hp.y)
    hero.location = (hp.x, hp.y, zz + (0.008 * abs(math.sin(t * 16)) if walking else 0.0))
    hero.rotation_euler = (0, 0, ha + (0.0 if walking else 0.08 * math.sin(t * 1.7)))
    hero.scale = (s, s, s)
    wave = kit.ramp(t, T_WAVE0, T_WAVE0 + 0.25) * (1 - kit.ramp(t, T_WAVE1 - 0.25, T_WAVE1))
    for k, lg in enumerate(O["hero_legs"]):
        tri = 1 if k in (0, 3, 4) else -1                     # tripod gait
        lg.rotation_euler = (0, 0, 0.38 * tri * math.sin(t * 16.0) if walking else 0.03 * math.sin(t * 2 + k))
        if k == 5 and wave > 0:                               # front leg on the camera side waves
            lg.rotation_euler = (2.0 * wave, 0, 0.45 * wave * math.sin((t - T_WAVE0) * 12.0))
    hero.rotation_euler.z += 0.0
    # the crumb: on the blanket, then held above the ant's head
    carry = kit.ramp(t, T_GRAB, T_GRAB + 0.45)
    fwd = V((math.cos(ha), math.sin(ha), 0))
    held = V((hp.x, hp.y, zz)) + fwd * (0.40 * s) + V((0, 0, 0.62 * s + 0.03 * math.sin(t * 16) * walking))
    rest = V((CRUMB0[0], CRUMB0[1], BL_TOP + 0.035))
    O["crumb"].location = rest.lerp(held, carry) + V((0, 0, 0.12 * math.sin(math.pi * carry)))
    O["crumb"].rotation_euler = (0, 0, ha * carry)

    # ---- the ant lines (two abreast) ----
    n_line = 0
    for li, (ts, objs) in enumerate(zip(EMITS, O["line"])):
        L = LOOP_LEN[li]
        for k, te in enumerate(ts):
            for side in (0, 1):
                o = objs[2 * k + side]
                te2 = te + 0.13 * side
                if t < te2:
                    o.scale = (0, 0, 0)
                    continue
                sd = ((t - te2) * SPEED) % L
                p, a = loop_at(li, sd)
                lat = (0.055 if side else -0.055) * min(1.0, sd / 0.5, (L - sd) / 0.5)
                p = p + V((-math.sin(a), math.cos(a), 0)) * lat
                n_line += 1
                up = min(1.0, sd / 0.18, (L - sd) / 0.18)            # come up out of the hole, go down into it
                z = None
                if sd < 0.45 or L - sd < 0.45:
                    w = min(sd, L - sd) / 0.45
                    z = GR + 0.155 * (1 - w) ** 1.5 - 0.03 * (1 - up)
                place_ant(o, p.x, p.y, a, A_LINE * max(up, 0.0), t, k * 1.7 + side, z)

    # ---- the mound: your share piles up ----
    g = kit.ease((t - T_MOUND0) / (T_MOUND1 - T_MOUND0)) if t > T_MOUND0 else 0.0
    gm = 0.08 + 0.92 * g if g > 0 else 0.0
    md = O["mound"]
    md.scale = (MR * gm, MR * gm, MH * gm) if gm > 0 else (0, 0, 0)
    c = V((MOUND[0], MOUND[1], GR))
    nm = len(O["mound_ants"])
    for j, (d, o) in enumerate(zip(O["mound_dirs"], O["mound_ants"])):
        appear = (j + 0.5) / nm
        sh = kit.ramp(g, appear * 0.85, appear * 0.85 + 0.12) if gm > 0 else 0.0
        if sh <= 0:
            o.scale = (0, 0, 0)
            continue
        hd = j * 2.39996 + 0.3 * math.sin(t * 2.0 + j)
        o.matrix_basis = surface_matrix(c, d, MR * gm, MH * gm, A_MOUND * sh, hd)

    # ---- the seesaw ----
    n_piles = 0
    for k, e in enumerate(O["piles"]):
        t0 = T_PILE1 if k == 0 else T_PILES[k - 1]
        sc_ = kit.pop(t, t0, 0.35)
        e.scale = (sc_,) * 3
        if t >= t0 + 0.15:
            n_piles += 1
    crowd_in = 0.0
    for k, p in enumerate(O["crowd"]):
        t0 = T_CROWD + 0.04 * k
        sc_ = kit.pop(t, t0, 0.3)
        crowd_in = max(crowd_in, kit.ramp(t, t0, t0 + 0.3) * (k + 1) / len(O["crowd"]))
        x, y = p["xy"]
        a = -math.pi / 2 + 0.06 * math.sin(t * 1.2 + k * 1.9)
        kit.pose_person(p, (x, y, 0.14), (math.cos(a), math.sin(a)), False, t, sc_)
    # tilt: humans down on the left until the piles add up to them
    heavy = kit.ramp(t, T_CROWD, T_CROWD + 0.9)
    lift = sum(0.25 * kit.ramp(t, tp + 0.1, tp + 0.7) for tp in T_PILES)
    settle = math.exp(-max(0.0, t - T_LEVEL) * 2.6) * math.sin(max(0.0, t - T_LEVEL) * 9.0) * kit.ramp(t, T_LEVEL - 0.05, T_LEVEL)
    tilt = -TILT * heavy * (1 - lift) + math.radians(2.0) * settle
    O["plank"].rotation_euler = (0, tilt, 0)

    # ---- the globe ----
    rot = math.radians(-72 + 11.0 * (t - T_PAN2))
    O["globe"].rotation_euler = (0, 0, rot)
    ng = len(O["gants"])
    for j, o in enumerate(O["gants"]):
        t0 = T_GANTS0 + (T_GANTS1 - T_GANTS0) * j / ng
        k = kit.pop(t, t0, 0.3)
        if k <= 0:
            o.scale = (0, 0, 0)
            continue
        mb = Matrix(o["base"])
        loc, q, sv = mb.decompose()
        o.matrix_basis = Matrix.LocRotScale(loc, q, sv * k)

    # ---- camera ----
    P_WIDE = (V((0.05, -0.15, 0.35)), 8.4, 34.0)
    P_HOOK = (V((-0.15, 0.45, 0.82)), 4.0, 30.0)
    P_YOU = (V((0.45, 1.1, 0.75)), 6.4, 26.0)
    P_SAW = (V((SX - 0.25, 0.1, 1.05)), 9.8, 22.0)
    P_GLOBE = (V((GX - 0.05, GY, 2.2)), 8.2, 14.0)
    P_END = (V((0.25, 0.3, 0.42)), 2.5, 28.0)
    if not back:
        tg, fh, el = P_HOOK
        hook_k = kit.ramp(t, 0, T_LINE) * 0.08                     # a slow creep in the hook
        fh *= 1 - hook_k * 0.5
        for (pt, f, e), (a, b) in ((P_WIDE, (T_LINE, T_PULL1)), (P_YOU, (T_DIV, T_DIV1)),
                                   (P_SAW, (T_PAN1, T_PAN1B)), (P_GLOBE, (T_PAN2, T_PAN2B))):
            k = kit.ramp(t, a, b)
            tg, fh, el = tg.lerp(pt, k), kit.lerp(fh, f, k), kit.lerp(el, e, k)
    else:
        tg, fh, el = P_END
        u = t - T_BACK
        fh *= 1 + 0.03 * kit.ramp(u, 0, 2.0)
        k = kit.ramp(t, T_LEAVE + 0.2, T_LEAVE + 2.6)                # follow the ant a bit, leave room for the card
        tg = tg.lerp(V((0.55, -0.45, 0.05)), k)
        fh = kit.lerp(fh, 4.6, k)
    dist = 40.0
    kit.aim(M, tg, az=-88, el=el, dist=dist, lens=36.0 * dist / fh,
            focus=tg)
    M["_cam"].data.dof.aperture_fstop = 2.2 if fh > 5 else 1.4
    key = M["_key"]
    key.location = tg + V((-8.5, -11.0, 13.0))
    key.rotation_euler = (tg + V((0, 0.3, 0)) - key.location).to_track_quat("-Z", "Y").to_euler()
    fl = O["fill"]
    fl.location = tg + V((7.0, -12.0, 5.0))
    fl.rotation_euler = (tg - fl.location).to_track_quat("-Z", "Y").to_euler()

    # ---- labels ----
    tilt_m = O["plank"].matrix_world
    pile_top = tilt_m @ V((1.30, -0.38, 0.14 + PILE_H + 0.15))
    crowd_top = tilt_m @ V((-1.35, -0.5, 1.45))
    gr = O["globe"].matrix_world
    belt = V((GX + GR_ * 1.03 * math.cos(math.radians(-118)), GY + GR_ * 1.03 * math.sin(math.radians(-118)), GZ + 0.0))
    return {"pts": {"you": (YOU_P[0], YOU_P[1], BL_TOP + 1.5), "ant": (hp.x, hp.y, zz + 0.55),
                    "mound": (MOUND[0], MOUND[1], GR + MH * max(gm, 0.3) + 0.25),
                    "pile": tuple(pile_top), "crowd": tuple(crowd_top), "belt": tuple(belt),
                    "globe": (GX, GY, GZ + GR_ + 0.3), "plate": (PLATE[0], PLATE[1], 0.3)},
            "line": n_line, "mound_k": round(g, 4), "piles": n_piles, "tilt": round(math.degrees(tilt), 3),
            "back": int(back)}


if __name__ == "__main__":
    kit.run(build, pose, N)
