"""CuboLab: "Teletransporte: boa ideia?" (two clay teleport booths, A and B, on a lab table).

Facts shown: an adult body has about 7 octillion atoms (7 x 10^27, a 7 followed by 27 zeros; Brazilian short
scale: octilhão = 10^27). A teleporter of this kind would have to scan where every atom is, send that list as
data, and build a new body from material already at B. Your own atoms do not travel: the body in A is taken apart,
and the one in B is an exact copy made of other atoms. If A failed to take you apart, there would be two of you.
The beads are a cartoon: each bead stands for a huge number of atoms, not for one.
The whole timeline is a pure function of the frame (bead paths and timings are planned once at import, seeded).
    python tools/explainer/teleporte.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
import style_frames as sf  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 46.0
N = int(END * FPS)
V = kit.Vector
bpy = kit.bpy

# ---- timing (keep in step with teleporte_overlay.py) ----
T_FLASH, T_ARR, T_REW = 0.62, 1.6, 3.0          # hook: gone from A, out in B (1 s later), cut back to the start
T_SCAN, T_CONV0, T_CONV1 = 4.3, 6.2, 9.6        # scan sweeps; then the slow pass that turns the body into beads
T_LAND = 12.5                                   # the atom count lands
T_SEND, T_SEND1 = 16.2, 22.8                    # the data stream along the cable
T_B0, T_B1 = 18.4, 22.4                         # B builds a body, bead by bead
T_SOLB0, T_SOLB1 = 22.8, 23.6                   # ...and it turns solid
T_CATCH, T_DIS = 24.4, 26.0                     # the catch; A is taken apart
T_COPY, T_EXACT = 28.4, 29.8
T_GLITCH, T_RW0, T_RW1, T_SOLA1 = 31.2, 31.6, 32.5, 33.1   # what if it fails: the pile rebuilds into you
T_OUT, T_POINT, T_WHO = 33.3, 34.7, 36.3
T_CLOSE, T_ASK, T_CARD = 38.5, 39.7, 41.0

# ---- layout (x across the screen, z up, the camera looks along +y) ----
A_X, B_X, BY = -1.6, 1.45, 0.25                 # booth centres
FZ = 0.22                                       # booth floor
CAP_Z0, CAP_H = 2.62, 0.30
CAB_Z = CAP_Z0 + CAP_H / 2                      # cable height
CAB_X0, CAB_X1 = A_X + 0.80, B_X - 0.80
PS = 1.25                                       # people size
BIN = (2.47, -0.78)
BIN_TOP = 0.50
STOCK = (0.55, 0.52, 0.48)                      # B's raw material, before it takes its place

# ---- the bead body (person-local coordinates, same parts as kit.person) ----
PARTS = [("legL", (-0.085, 0, 0.15), (0.14, 0.17, 0.30), "pants"), ("legR", (0.085, 0, 0.15), (0.14, 0.17, 0.30), "pants"),
         ("torso", (0, 0, 0.48), (0.36, 0.22, 0.38), "shirt"), ("armL", (-0.235, 0, 0.47), (0.10, 0.14, 0.34), "shirt"),
         ("armR", (0.235, 0, 0.47), (0.10, 0.14, 0.34), "shirt"), ("head", (0, 0, 0.86), (0.44, 0.40, 0.38), "skin"),
         ("hair", (0, 0.02, 1.06), (0.46, 0.43, 0.11), "hair")]
COLS = {"pants": (0.16, 0.20, 0.32), "shirt": sf.STYLES["B"]["accent"], "skin": sf.SKIN[1], "hair": sf.HAIR[0],
        "eye": (0.02, 0.02, 0.025)}
SP, BR = 0.1, 0.062                             # bead spacing and radius (person units)


def _bead_body():
    out = []                                    # (x, y, z, colour key, radius scale)
    for _n, c, s, key in PARTS:
        n = [max(1, round(s[a] / SP)) for a in range(3)]
        for i in range(n[0]):
            for j in range(n[1]):
                for k in range(n[2]):
                    if 0 < i < n[0] - 1 and 0 < j < n[1] - 1 and 0 < k < n[2] - 1:
                        continue                # only the shell shows
                    p = [c[a] + ((idx + 0.5) / n[a] - 0.5) * (s[a] - SP * 0.6) for a, idx in enumerate((i, j, k))]
                    out.append((p[0], p[1], p[2], key, 1.0))
    for sx in (-1, 1):                          # the eyes, on the face
        out.append((sx * 0.10, -0.215, 0.87, "eye", 0.75))
    return out


BODY = _bead_body()
NB = len(BODY)
ZMIN, ZMAX = min(b[2] for b in BODY), max(b[2] for b in BODY)


def _pile():
    """Where each of A's beads lands when the body is taken apart, and when it starts to fall."""
    rng = random.Random(7)
    slots = []
    for i in range(NB):
        r = 0.56 * math.sqrt((i + 0.5) / NB)
        a = i * 2.39996 + rng.uniform(-0.2, 0.2)
        h = 0.40 * (1 - (r / 0.62) ** 2) + rng.uniform(-0.03, 0.03)
        slots.append((r * math.cos(a), r * math.sin(a) * 0.8, FZ + BR * PS + max(0.0, h)))
    slots.sort(key=lambda s: s[2])
    order = sorted(range(NB), key=lambda k: BODY[k][2] + rng.uniform(-0.15, 0.15))
    plan = [None] * NB
    for slot, k in zip(slots, order):
        hx, hy, hz = A_X + BODY[k][0] * PS, BY + BODY[k][1] * PS, FZ + BODY[k][2] * PS
        tx, ty, tz = A_X + slot[0], BY + slot[1], slot[2]
        start = 0.15 + 1.1 * (1 - (BODY[k][2] - ZMIN) / (ZMAX - ZMIN)) * 0.5 + rng.uniform(0.0, 0.9)
        dur = 0.30 + 0.22 * math.sqrt(max(hz - tz, 0.0))
        plan[k] = ((hx, hy, hz), (tx, ty, tz), start, dur)
    return plan


PILE = _pile()
DIS_END = max(p[2] + p[3] + 0.35 for p in PILE)


def _build_plan():
    """B's beads: each leaves the material bin and flies to its place, bottom to top."""
    rng = random.Random(9)
    plan = []
    for k, b in enumerate(BODY):
        frac = (b[2] - ZMIN) / (ZMAX - ZMIN)
        t0 = T_B0 + frac * (T_B1 - T_B0 - 0.6) + rng.uniform(-0.12, 0.12)
        src = (BIN[0] + rng.uniform(-0.22, 0.22), BIN[1] + rng.uniform(-0.12, 0.12), BIN_TOP + 0.02)
        dst = (B_X + b[0] * PS, BY + b[1] * PS, FZ + b[2] * PS)
        plan.append((src, dst, t0, 0.55))
    return plan


BPLAN = _build_plan()


def smile(name, m):
    """A small U for a smiling mouth."""
    import bmesh
    bpy.ops.mesh.primitive_torus_add(major_radius=0.055, minor_radius=0.016, major_segments=24, minor_segments=8)
    o = bpy.context.object
    o.name = name
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 0.004], context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True
    o.rotation_euler = (math.pi / 2, 0, 0)
    o.data.materials.append(m)
    return o


def booth(M, x, letter, shell, cap):
    """A clay booth: round base, a curved back made of slats, two front posts, a cap with a lamp ring."""
    rot = (0, 0, 0)
    kit.cyl("boothBase", (x, BY, FZ / 2), 0.86, FZ, M["baseB"], 48, rot)
    kit.cyl("boothPad", (x, BY, FZ + 0.01), 0.66, 0.03, M["trim"], 48, rot)
    h = CAP_Z0 - FZ
    for k in range(9):
        a = math.radians(-18 + k * 27)
        r = 0.74
        box("slat", (x + r * math.cos(a), BY + r * math.sin(a), FZ + h / 2), (0.13, 0.30, h), shell, 0.05,
            rot=a)
    kit.cyl("boothCap", (x, BY, CAP_Z0 + CAP_H / 2), 0.84, CAP_H, cap, 48, rot)
    kit.cyl("boothCapTop", (x, BY, CAP_Z0 + CAP_H + 0.04), 0.66, 0.08, shell, 48, rot)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.035, major_segments=48, minor_segments=8,
                                     location=(x, BY, CAP_Z0 - 0.03))
    bpy.context.object.data.materials.append(M["glow"])
    kit.text(letter, (x, BY - 0.86, CAP_Z0 + CAP_H / 2), 0.30, M["dark"], extrude=0.015)
    lamp = kit.ball("lamp", (x, BY, CAP_Z0 + CAP_H + 0.14), 0.11, M["glow"], 20)
    return lamp


def build():
    rng = random.Random(21)
    sc, M = kit.start("B")
    box("base", (0, 0.2, -0.36), (7.4, 3.6, 0.5), M["baseA"], 0.08)
    box("rim", (0, 0.2, -0.07), (7.22, 3.42, 0.12), M["baseB"], 0.04)
    box("top", (0, 0.2, 0.0), (7.1, 3.3, 0.06), mat("labtop", (0.80, 0.76, 0.68)), 0.02)
    box("backwall", (0, 6.0, 9), (70, 0.4, 30), mat("backwall", (0.25, 0.37, 0.38)), 0.0)
    shell, cap = mat("shell", (0.84, 0.78, 0.66)), mat("cap", (0.66, 0.33, 0.24))
    lampA = booth(M, A_X, "A", shell, cap)
    booth(M, B_X, "B", shell, cap)
    err = kit.ball("errLamp", (A_X, BY, CAP_Z0 + CAP_H + 0.14), 0.13, M["red_glow"], 20)
    err.scale = (0, 0, 0)
    # the cable between the caps, with its two clamps
    kit.cyl("cable", ((CAB_X0 + CAB_X1) / 2, BY, CAB_Z), 0.085, CAB_X1 - CAB_X0 + 0.2, M["dark"], 24, (0, math.pi / 2, 0))
    for x in (CAB_X0 + 0.03, CAB_X1 - 0.03):
        kit.cyl("clamp", (x, BY, CAB_Z), 0.13, 0.12, M["trim"], 24, (0, math.pi / 2, 0))
    # B's material bin
    bx, byy = BIN
    box("bin", (bx, byy, 0.24), (0.78, 0.56, 0.42), mat("bin", (0.40, 0.48, 0.58)), 0.06)
    box("binRim", (bx, byy, 0.46), (0.84, 0.62, 0.06), M["trim"], 0.03)
    stock_m = mat("stock", STOCK)
    stock = box("stock", (bx, byy, BIN_TOP - 0.04), (0.70, 0.48, 0.08), stock_m, 0.03)
    srng = random.Random(3)
    mound = [kit.ball("stockBead", (bx + srng.uniform(-0.28, 0.28), byy + srng.uniform(-0.17, 0.17),
                                    BIN_TOP + srng.uniform(0.0, 0.08)), BR * PS, stock_m, 16) for _ in range(22)]
    # small lab things so the table is not bare
    box("panel", (-3.05, -0.35, 0.32), (0.62, 0.48, 0.58), mat("panel", (0.48, 0.56, 0.44)), 0.06)
    for k, m in enumerate((M["glow"], M["trim"], M["dark"])):
        kit.ball("knob", (-3.22 + k * 0.17, -0.60, 0.48), 0.055, m, 16)
    box("screen", (-3.05, -0.60, 0.28), (0.40, 0.03, 0.18), M["dark"], 0.02)
    kit.cyl("jar", (-2.95, 1.25, 0.30), 0.20, 0.55, mat("jar", (0.70, 0.62, 0.44)), 32)
    kit.cyl("jarLid", (-2.95, 1.25, 0.61), 0.22, 0.08, M["dark"], 32)
    # the beads (one sphere mesh shared by all, coloured per object)
    plain, glowy = kit.color_mat("beadMat"), kit.color_mat("beadMatShirt", emission=0.3)
    src = kit.ball("beadSrc", (0, 0, 0), 1.0, plain, 16)
    me_p = src.data
    bpy.data.objects.remove(src)
    src = kit.ball("beadSrc2", (0, 0, 0), 1.0, glowy, 16)
    me_g = src.data
    bpy.data.objects.remove(src)

    def beads(tag):
        out = []
        for b in BODY:
            o = bpy.data.objects.new(tag, me_g if b[3] == "shirt" else me_p)
            bpy.context.collection.objects.link(o)
            o.color = (*COLS[b[3]], 1)
            o.scale = (0, 0, 0)
            out.append(o)
        return out
    beadsA, beadsB = beads("beadA"), beads("beadB")
    data = []
    for _ in range(12):
        o = kit.ball("data", (0, 0, 0), 0.075, M["accent_glow"], 16)
        o.scale = (0, 0, 0)
        data.append(o)
    # scan rings and the flash column, one per booth
    rings, cols = [], []
    for x in (A_X, B_X):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.58, minor_radius=0.045, major_segments=48, minor_segments=10,
                                         location=(x, BY, 1.0))
        r = bpy.context.object
        r.data.materials.append(M["accent_glow"])
        r.scale = (0, 0, 0)
        rings.append(r)
        c = kit.cyl("flash", (x, BY, 0), 0.55, 1.0, M["accent_glow"], 32)
        c.scale = (0, 0, 0)
        cols.append(c)
    # VOCÊ and the copy: same colours, same marker
    people = []
    for _ in range(2):
        p = kit.person(M, rng, you=True)
        p["size"] = PS
        for leg in ("legL", "legR"):
            p["parts"][leg].data.materials[0] = M["pants"][0]
        sm = smile("smile", M["eye"])
        sm.parent = p["root"]
        sm.location = (0, -0.205, 0.775)
        p["parts"]["smile"] = sm
        people.append(p)
    key = M["_key"]
    key.location = (-9, -13, 16)
    key.data.energy, key.data.size = 3000, 8.0
    key.rotation_euler = (V((0, 0, 1.2)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 700, (1.0, 0.9, 0.8), 5.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (5.0, -12, 1.5)
    o.rotation_euler = (V((0.3, 0, 1.0)) - o.location).to_track_quat("-Z", "Y").to_euler()
    for x in (A_X, B_X):                        # a soft lamp inside each booth so faces read under the cap
        d = bpy.data.lights.new("boothLamp", "AREA")
        d.energy, d.color, d.size = 45, (1.0, 0.88, 0.7), 0.8
        o = bpy.data.objects.new("boothLamp", d)
        sc.collection.objects.link(o)
        o.location = (x, BY - 0.3, CAP_Z0 - 0.15)
    return sc, dict(M=M, you=people[0], copy=people[1], beadsA=beadsA, beadsB=beadsB, data=data, rings=rings,
                    cols=cols, err=err, lampA=lampA, stock=stock, mound=mound)


# ---- per-frame helpers ----
def clamp(x):
    return min(max(x, 0.0), 1.0)


def hide(o):
    o.scale = (0, 0, 0)


def set_bead(o, p, s=1.0, squash=1.0, rs=1.0):
    if s <= 0.01:
        hide(o)
        return
    r = BR * PS * s * rs
    o.location = p
    o.scale = (r, r, r * squash * (1.4 if rs < 1 else 1.0))


def home(bx, b):
    return (bx + b[0] * PS, BY + b[1] * PS, FZ + b[2] * PS)


def part_z(name):
    return {"legL": 0.15, "legR": 0.15, "torso": 0.48, "armL": 0.47, "armR": 0.47, "head": 0.86, "hair": 1.06,
            "eyeL": 0.87, "eyeR": 0.87, "smile": 0.775, "arrow": 1.6}[name]


def morph(person, beads, bx, rz, down):
    """The ring at person-local height rz turns solid into beads (down=True, above the ring) or beads into solid
    (down=False, below the ring)."""
    for n, o in person["parts"].items():
        z = part_z(n)
        k = kit.smooth((z - rz) / 0.12 + 0.5) if down else kit.smooth((rz - z) / 0.12 + 0.5)
        s = (1 - k) if down else k
        o.scale = (s, s, s) if n != "arrow" else (s, s, s)
    for b, o in zip(BODY, beads):
        k = kit.smooth((b[2] - rz) / 0.08 + 0.5) if down else 1 - kit.smooth((rz - b[2]) / 0.08 + 0.5)
        set_bead(o, home(bx, b), k, rs=b[4])


def solid(person):
    for n, o in person["parts"].items():
        o.scale = (1, 1, 1)


def fall(plan, tau):
    """Position of a bead tau seconds after the body in A starts to come apart."""
    (hx, hy, hz), (tx, ty, tz), st, du = plan
    u = (tau - st) / du
    if u <= 0:
        return (hx, hy, hz), 1.0
    if u < 1:
        k = kit.smooth(u)
        return (kit.lerp(hx, tx, k), kit.lerp(hy, ty, k), kit.lerp(hz, tz, u * u)), 1.0 + 0.25 * u
    b = (tau - st - du) / 0.32
    hop = 0.07 * math.sin(math.pi * min(b, 1.0)) if b < 1 else 0.0
    sq = 1.0 - 0.3 * math.sin(math.pi * min(b * 3, 1.0)) if b < 0.33 else 1.0
    return (tx, ty, tz + hop), sq


def ring(r, bx, z, s=1.0):
    if s <= 0.01:
        hide(r)
        return
    r.location = (bx, BY, z)
    r.scale = (s, s, s)


def column(c, bx, k):
    """The flash: a bright column that grows over the booth floor (k 0..1..0)."""
    if k <= 0.01:
        hide(c)
        return
    h = (CAP_Z0 - FZ) * min(1.0, k * 1.6)
    w = 0.25 + 0.85 * k
    c.location = (bx, BY, FZ + h / 2)
    c.scale = (w, w, h)


def stream(O, t, t0, t1, v, dt):
    """Teal data beads along the cable, from A to B."""
    L = CAB_X1 - CAB_X0 - 0.16
    out = []
    if t0 <= t:
        m1 = int((t - t0) / dt)
        m0 = max(0, int((t - t0 - L / v) / dt))
        for m in range(m0, m1 + 1):
            te = t0 + m * dt
            if te > t1:
                break
            x = (t - te) * v
            if 0 <= x <= L:
                out.append((m, CAB_X0 + 0.08 + x))
    for o in O["data"]:
        hide(o)
    for m, x in out:
        o = O["data"][m % len(O["data"])]
        o.location = (x, BY - 0.07, CAB_Z + 0.02 * math.sin(m * 1.7))
        o.scale = (1, 1, 1)
    return len(out)


def arm_point(person, side, k):
    """Raise one arm forward to point (k 0..1)."""
    a = person["parts"]["armL" if side < 0 else "armR"]
    ang = math.radians(88) * k
    a.rotation_euler = (ang, 0, 0)
    a.location = (side * 0.235, -0.17 * math.sin(ang), 0.47 + 0.17 * (1 - math.cos(ang)) + 0.0 * k)


def reset_arms(person):
    for a in ("armL", "armR"):
        person["parts"][a].rotation_euler = (0, 0, 0)


def arms(person, k):
    """Eased arm raise (0 down, 1 up), both arms."""
    if k <= 0:
        return
    for a, sx in (("armL", -1), ("armR", 1)):
        person["parts"][a].location = (sx * kit.lerp(0.235, 0.27, k), 0, kit.lerp(0.47, 0.78, k))


def eyes(person, k):
    """Eased squint (0 open, 1 narrowed)."""
    for e in ("eyeL", "eyeR"):
        person["parts"][e].scale.z *= 1 - 0.65 * k


def pose(sc, O, i):
    t = i / FPS
    M, you, cp = O["M"], O["you"], O["copy"]
    for p in (you, cp):
        reset_arms(p)
        solid(p)
        p["parts"]["smile"].scale = (1, 1, 1)
    for o in O["beadsA"] + O["beadsB"]:
        hide(o)
    for r in O["rings"]:
        hide(r)
    for o in O["data"]:
        hide(o)
    for c in O["cols"]:
        hide(c)
    rA, rB = O["rings"]
    you_show = cp_show = False
    you_loc, you_head, you_mov, you_tilt, you_s = (A_X, BY, FZ), (0.0, -1.0), False, (0.0, 0.0), 1.0
    cp_loc, cp_head, cp_mov, cp_tilt = (B_X, BY, FZ), (0.0, -1.0), False, (0.0, 0.0)
    squint_y = squint_c = 0.0
    arms_y = arms_c = 0.0
    stretch_y = stretch_c = None
    ndata = 0

    # ---------------- hook: into A, a flash, out in B ----------------
    if t < T_REW:
        if t < T_FLASH + 0.15:
            you_show = True
            k = clamp((t + 0.5) / 0.85)                         # the last step in (already moving on frame 1)
            you_loc = (A_X, kit.lerp(BY - 0.55, BY, kit.smooth(k)), FZ + 0.10 * math.sin(math.pi * k))
            you_mov = k < 0.97
            ring(rA, A_X, FZ + (0.15 + 1.3 * (0.5 - 0.5 * math.cos(t * 9.0))) * PS, 1.0)
            v = kit.ramp(t, T_FLASH - 0.08, T_FLASH + 0.12)
            stretch_y = v
        column(O["cols"][0], A_X, max(0.0, 1 - abs(t - T_FLASH) / 0.22))
        ndata = stream(O, t, T_FLASH, T_ARR - 0.35, 4.2, 0.06)
        column(O["cols"][1], B_X, max(0.0, 1 - abs(t - T_ARR) / 0.22))
        if t >= T_ARR - 0.12:
            cp_show = True
            stretch_c = 1 - kit.ramp(t, T_ARR - 0.12, T_ARR + 0.12)
            if t < T_ARR + 0.5:
                ring(rB, B_X, FZ + (0.1 + 1.3 * kit.smooth((t - T_ARR + 0.1) / 0.55)) * PS, 1 - kit.ramp(t, T_ARR + 0.35, T_ARR + 0.5))
            up = kit.ramp(t, T_ARR + 0.3, T_ARR + 0.55) * (1 - kit.ramp(t, T_REW - 0.35, T_REW - 0.1))
            hop = 0.18 * abs(math.sin((t - T_ARR - 0.3) * 6.0)) * up
            cp_loc = (B_X, BY, FZ + hop)
            arms_c = up
    # ---------------- the explanation ----------------
    elif t < T_CLOSE:
        # A: you, scanned, turned to beads, taken apart; or (if it fails) rebuilt and walking out
        if t < T_CONV0:
            you_show = True
            if t >= T_SCAN:
                u = (t - T_SCAN) * 1.6
                rz = 0.12 + 1.1 * (0.5 - 0.5 * math.cos(u * math.pi))
                ring(rA, A_X, FZ + rz * PS, kit.ramp(t, T_SCAN, T_SCAN + 0.25))
        elif t < T_CONV1 + 0.3:
            u = kit.smooth((t - T_CONV0) / (T_CONV1 - T_CONV0))
            rz = 1.22 - 1.32 * u
            morph(you, O["beadsA"], A_X, rz, True)
            you_show = True
            ring(rA, A_X, FZ + max(rz, 0.0) * PS, 1 - kit.ramp(t, T_CONV1, T_CONV1 + 0.3))
        elif t < T_RW1:
            if t < T_DIS:
                tau = 0.0
            elif t < T_RW0:
                tau = t - T_DIS
            else:
                tau = min(DIS_END, T_RW0 - T_DIS) * (1 - kit.smooth((t - T_RW0) / (T_RW1 - T_RW0)))
            wob = 0.0
            if T_CATCH + 0.4 <= t < T_DIS:                 # it trembles a little before it goes
                wob = 0.012 * math.sin(t * 40.0) * kit.ramp(t, T_CATCH + 0.4, T_DIS)
            for b, o, pl in zip(BODY, O["beadsA"], PILE):
                p, sq = fall(pl, tau)
                set_bead(o, (p[0] + wob, p[1], p[2]), 1.0, sq, rs=b[4])
        else:
            u = kit.smooth((t - T_RW1) / (T_SOLA1 - T_RW1))
            if u < 1:
                rz = -0.1 + 1.35 * u
                morph(you, O["beadsA"], A_X, rz, False)
                ring(rA, A_X, FZ + rz * PS, 1 - kit.ramp(t, T_SOLA1 - 0.15, T_SOLA1))
            you_show = True
        # B: built bead by bead, turns solid
        if T_B0 - 0.2 <= t < T_SOLB0:
            for b, o, (src, dst, t0, du) in zip(BODY, O["beadsB"], BPLAN):
                u = (t - t0) / du
                if u <= 0:
                    continue
                k = kit.smooth(min(u, 1.0))
                p = (kit.lerp(src[0], dst[0], k), kit.lerp(src[1], dst[1], k),
                     kit.lerp(src[2], dst[2], k) + 0.9 * math.sin(math.pi * min(u, 1.0)))
                c = kit.smooth((u - 0.75) / 0.25)
                col = tuple(kit.lerp(STOCK[j], COLS[b[3]][j], c) for j in range(3))
                o.color = (*col, 1)
                set_bead(o, p, kit.smooth(u / 0.15) if u < 0.15 else 1.0, rs=b[4])
        elif T_SOLB0 <= t < T_SOLB1:
            for b, o in zip(BODY, O["beadsB"]):
                o.color = (*COLS[b[3]], 1)
            rz = -0.1 + 1.35 * kit.smooth((t - T_SOLB0) / (T_SOLB1 - T_SOLB0))
            morph(cp, O["beadsB"], B_X, rz, False)
            ring(rB, B_X, FZ + rz * PS, 1 - kit.ramp(t, T_SOLB1 - 0.15, T_SOLB1))
            cp_show = True
        elif t >= T_SOLB1:
            cp_show = True
            if T_SOLB1 + 0.3 <= t < T_GLITCH:              # the copy is happy, waves
                w = kit.ramp(t, T_SOLB1 + 0.3, T_SOLB1 + 0.6) * (1 - kit.ramp(t, T_CATCH + 0.6, T_CATCH + 1.0))
                cp_loc = (B_X, BY, FZ + 0.12 * abs(math.sin((t - T_SOLB1) * 6.0)) * w)
                arms_c = w
        ndata = stream(O, t, T_SEND, T_SEND1 - 0.9, 1.5, 0.12)
        # the two of you step out and argue
        if t >= T_OUT:
            k = kit.smooth((t - T_OUT) / 1.3)
            mv = 0.0 < (t - T_OUT) < 1.3
            ya, yb = (A_X, BY), (-0.82, -0.85)
            down = lambda k, a, b: kit.lerp(FZ + 0.02, 0.03, kit.smooth((k * math.dist(a, b) - 1.02) / 0.22))    # noqa: E731  (only past the rim)
            you_loc = (kit.lerp(ya[0], yb[0], k), kit.lerp(ya[1], yb[1], k), down(k, ya, yb))
            ca, cb = (B_X, BY), (0.82, -0.85)
            cp_loc = (kit.lerp(ca[0], cb[0], k), kit.lerp(ca[1], cb[1], k), down(k, ca, cb))
            you_mov = cp_mov = mv
            turn = kit.ramp(t, T_OUT + 1.0, T_OUT + 1.5)
            you_head = (kit.lerp(0.9, 1.0, turn), kit.lerp(-0.5, -0.55, turn)) if mv else (kit.lerp(0.0, 1.0, turn), kit.lerp(-1.0, -0.55, turn))
            cp_head = (-you_head[0], you_head[1])
            pk = kit.ramp(t, T_POINT, T_POINT + 0.25)
            pk2 = kit.ramp(t, T_POINT + 0.6, T_POINT + 0.85)
            arm_point(you, -1, pk)
            arm_point(cp, 1, pk2)
            squint_y, squint_c = pk, pk2
            # small angry bounces on each "EU SOU O ORIGINAL!"
            for t0, who in ((T_POINT, 0), (T_POINT + 0.6, 1), (T_WHO - 0.2, 0), (T_WHO + 0.2, 1), (T_WHO + 0.9, 0), (T_WHO + 1.2, 1)):
                if t0 <= t < t0 + 0.35:
                    h = 0.12 * math.sin(math.pi * (t - t0) / 0.35)
                    if who == 0:
                        you_loc = (you_loc[0], you_loc[1], you_loc[2] + h)
                    else:
                        cp_loc = (cp_loc[0], cp_loc[1], cp_loc[2] + h)
            if t >= T_WHO:                                  # look at the camera: which one?
                lk = kit.ramp(t, T_WHO + 0.3, T_WHO + 0.8)
                you_head = (kit.lerp(you_head[0], 0.25, lk), kit.lerp(you_head[1], -1.0, lk))
                cp_head = (-you_head[0], you_head[1])
                you_tilt = (0.0, 0.10 * lk)
                cp_tilt = (0.0, -0.10 * lk)
    # ---------------- close: one of you, backing away from booth A ----------------
    else:
        you_show = True
        k = kit.smooth((t - T_CLOSE - 0.5) / 2.2)
        x = kit.lerp(-0.55, 0.45, k)
        you_mov = 0.02 < k < 0.98
        shake = math.sin((t - T_CLOSE) * 9.0) * 0.5 * kit.ramp(t, T_ASK, T_ASK + 0.3) * (1 - kit.ramp(t, T_CARD - 0.2, T_CARD + 0.4))
        you_loc = (x, -0.55, 0.03)
        you_head = (-1.0 + 0.4 * shake, -0.45)
        ring(rA, A_X, FZ + (0.15 + 1.1 * (0.5 - 0.5 * math.cos((t - T_CLOSE) * 3.0))) * PS, 1.0)
        arms_y = 0.75 * kit.ramp(t, T_ASK - 0.4, T_ASK)

    # ---- the people ----
    if you_show:
        kit.pose_person(you, you_loc, you_head, you_mov, t, 1.0, tilt=you_tilt)
        arms(you, arms_y)
        eyes(you, squint_y)
        if stretch_y is not None and stretch_y > 0:
            k = stretch_y
            if k >= 0.98:
                hide(you["root"])
            else:
                s = you["size"]
                you["root"].scale = (s * (1 - k), s * (1 - k), s * (1 + 0.8 * k))
    else:
        hide(you["root"])
    if cp_show:
        kit.pose_person(cp, cp_loc, cp_head, cp_mov, t, 1.0, tilt=cp_tilt)
        arms(cp, arms_c)
        eyes(cp, squint_c)
        if stretch_c is not None and stretch_c > 0:
            k = stretch_c
            if k >= 0.98:
                hide(cp["root"])
            else:
                s = cp["size"]
                cp["root"].scale = (s * (1 - k), s * (1 - k), s * (1 + 0.8 * k))
    else:
        hide(cp["root"])
    if T_OUT <= t < T_CLOSE:
        m = 1 - kit.ramp(t, T_OUT + 0.2, T_OUT + 0.7)
        for p in (you, cp):
            a = p["parts"]["arrow"]
            a.scale = (a.scale.x * m, a.scale.y * m, a.scale.z * m)
    for p, sq in ((you, squint_y), (cp, squint_c)):
        k = max(sq, 1.0 if (p is you and t >= T_CLOSE) else 0.0)
        if k > 0:
            s = p["parts"]["smile"].scale.x * (1 - k)
            p["parts"]["smile"].scale = (s, s, s)

    # ---- the bin (it empties as B builds), the error lamp ----
    used = clamp((t - T_B0) / (T_B1 - T_B0)) if T_REW <= t < T_CLOSE else 0.0
    O["stock"].scale = (1, 1, 1 - 0.6 * used)
    for j, o in enumerate(O["mound"]):
        s = 1 - kit.smooth(used * 1.3 - j / len(O["mound"]) * 0.9)
        o.scale = (s, s, s) if s > 0.01 else (0, 0, 0)
    if T_GLITCH <= t < T_CLOSE:
        s = kit.pop(t, T_GLITCH, 0.3) * (1 + 0.12 * math.sin((t - T_GLITCH) * 12.0))
        O["err"].scale = (s, s, s)
        O["lampA"].scale = (0, 0, 0)
    else:
        hide(O["err"])
        O["lampA"].scale = (1, 1, 1)

    # ---- camera: one move at a time, chained ----
    tgt, fh = V((0.18, 0.0, 1.40)), 9.5
    if t < T_CLOSE:
        k = kit.ramp(t, T_SCAN + 0.1, T_SCAN + 1.9) * (1 - kit.ramp(t, T_SEND - 0.8, T_SEND + 1.0))
        tgt, fh = tgt.lerp(V((A_X, 0, 0.92)), k), kit.lerp(fh, 4.1, k)
        k = kit.ramp(t, T_B0 - 0.4, T_B0 + 1.2) * (1 - kit.ramp(t, T_SOLB1 + 0.1, T_CATCH + 0.2))
        tgt, fh = tgt.lerp(V((1.05, 0, 1.30)), k), kit.lerp(fh, 7.6, k)
        k = kit.ramp(t, T_CATCH + 0.2, T_DIS) * (1 - kit.ramp(t, T_COPY - 0.4, T_COPY + 1.0))
        tgt, fh = tgt.lerp(V((A_X + 0.35, 0, 1.05)), k), kit.lerp(fh, 6.0, k)
        k = kit.ramp(t, T_OUT + 0.2, T_OUT + 1.6)
        tgt, fh = tgt.lerp(V((0.0, 0, 1.15)), k), kit.lerp(fh, 7.4, k)
    else:
        tgt, fh = V((-0.45, 0, 1.2)), 6.8
        k = kit.ramp(t, T_CARD - 0.6, T_CARD + 1.0)
        tgt, fh = tgt.lerp(V((-0.40, 0, 0.62)), k), kit.lerp(fh, 8.2, k)
    kit.aim(M, tgt, az=-90, el=8, dist=40.0, lens=36.0 * 40.0 / fh, focus=(tgt.x, -0.3, tgt.z))
    M["_cam"].data.dof.aperture_fstop = 1.0

    yl, cl = you["root"].location, cp["root"].location
    return {"pts": {"you": (yl.x, yl.y, yl.z + 2.35), "copy": (cl.x, cl.y, cl.z + 2.35),
                    "youH": (yl.x, yl.y, yl.z + 1.5 * PS), "copyH": (cl.x, cl.y, cl.z + 1.5 * PS),
                    "capA": (A_X, BY - 0.9, CAP_Z0 + CAP_H + 0.55), "capB": (B_X, BY - 0.9, CAP_Z0 + CAP_H + 0.55),
                    "cable": ((CAB_X0 + CAB_X1) / 2, BY, CAB_Z + 0.35), "bin": (BIN[0], BIN[1] - 0.3, 0.05),
                    "pile": (A_X, BY - 0.9, FZ + 0.62), "baseA": (A_X, BY - 0.9, 0.05), "baseB": (B_X, BY - 0.9, 0.05)},
            "you_on": bool(you_show), "copy_on": bool(cp_show), "data": ndata}


if __name__ == "__main__":
    kit.run(build, pose, N)
