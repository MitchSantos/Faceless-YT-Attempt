"""CuboLab: "Explosão no espaço faz barulho?" (a clay space diorama and a clay sound lab on one desk).

Facts shown: sound is a vibration that needs something to travel through (air, water, solids). Space is almost
empty, so an explosion there makes no sound you could hear. Astronauts talk by radio. Sound in air goes about
343 m a second, in water about 1.500 m a second (more than 4x faster). Movies add the sound for drama.
Two sets on one desk:
  A (x = 0): a moon-ground diorama in front of a dark starry wall. Two empty clay ships stand on rods; ship B
     pops into clay puffs (hook: the "movie" version, loud; end: the replay, in true silence). VOCÊ and a
     second astronaut watch from the ground.
  B (x = HX): three open clay display columns on drums: ESPAÇO (almost empty), AR (clay balls) and ÁGUA (denser
     balls, a clay fish at the top). A mallet hits a drum and the push runs up the balls as a glowing band. Each
     column stands for 343 m; the waves run in slow motion (4x): 1 real second of air = 4 s on screen, water
     crosses the same 343 m in 343 / 1500 = 0,229 s (0,91 s on screen). In the empty column nothing moves.
Everything is a pure function of the frame index.
    python tools/explainer/som.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

bpy = kit.bpy
V = kit.Vector
END = 45.0
N = int(END * FPS)

# ---- timing (keep in step with som_overlay.py) ----
T_BOOM1 = -0.25                     # the movie boom (already going in frame 1)
T_Q0, T_Q1 = 2.4, 4.6               # push in on VOCÊ for the question
T_CUTB = 5.0                        # cut to the sound lab
T_HA = 6.8                          # air: the drum is hit
T_J1, T_J1B = 13.6, 14.4            # VOCÊ hops to the empty column (camera pans with)
T_HS = 15.6                         # space: the drum is hit
T_J2, T_J2B = 21.0, 21.8            # VOCÊ hops back (camera widens to air + water)
T_HR = 22.8                         # the race: both drums hit
T_CUTA = 29.6                       # cut back to the diorama
T_RW0, T_RW1 = 29.9, 31.1           # rewind: the puffs fly back into ship B
T_BOOM2 = 31.6                      # the real version: silent
T_RAD0, T_RAD1 = 33.0, 35.6         # radio between the astronauts
T_PUSH0, T_PUSH1 = 35.2, 39.6       # slow push in at the end
T_CARD = 40.0

SLOW = 4.0                          # slow motion factor of the lab
C_AIR, C_WATER = 343.0, 1500.0      # m/s
COL_M = 343.0                       # each column stands for 343 m
X_AIR = SLOW * COL_M / C_AIR        # 4,00 s on screen
X_WATER = SLOW * COL_M / C_WATER    # 0,915 s on screen
A_AIR1 = T_HA + X_AIR               # 10,8: the push reaches VOCÊ
A_WAT = T_HR + X_WATER              # 23,7: reaches the fish
A_AIR2 = T_HR + X_AIR               # 26,8: reaches VOCÊ

# ---- set A layout ----
YA = (-1.45, -1.0)                  # VOCÊ the astronaut
FA = (1.20, -0.75)                  # the other astronaut
SHIP_A = (0.95, 0.85, 3.45)
SHIP_B = (-0.55, 0.60, 2.85)
NPUFF, NCHUNK = 26, 10
TAU_HOLD = 6.0                      # everything in the burst has settled by this tau

# ---- set B layout ----
HX = 40.0
COLX = {"space": HX - 2.0, "air": HX, "water": HX + 2.0}
CW, CD = 1.0, 0.7
Z0, Z1 = 0.50, 3.30                 # inside of a column
ZTOP = Z1 + 0.12                    # standing height on a column's cap
FISH = (HX + 2.0, -0.05, 2.95)


# ------------------------------------------------------------------------------------------- precomputed
def _burst():
    rng = random.Random(5757)
    puffs, chunks = [], []
    for k in range(NPUFF):
        z = rng.uniform(-0.45, 0.95)
        a = rng.uniform(0, 2 * math.pi)
        r = math.sqrt(1 - z * z)
        d = V((r * math.cos(a), 0.45 * r * math.sin(a), z)).normalized()
        puffs.append(dict(d=d, dist=rng.uniform(0.55, 1.05), r=rng.uniform(0.13, 0.25), col=k % 4,
                          late=rng.uniform(0.0, 0.25)))
    for k in range(NCHUNK):
        a = 2 * math.pi * (k + rng.uniform(-0.3, 0.3)) / NCHUNK
        d = V((math.cos(a), rng.uniform(-0.3, 0.2), math.sin(a) * 0.8 + 0.1)).normalized()
        chunks.append(dict(d=d, dist=rng.uniform(0.9, 1.4), spin=V((rng.uniform(-2, 2), rng.uniform(-2, 2), rng.uniform(-2, 2))),
                           size=(rng.uniform(0.10, 0.2), rng.uniform(0.06, 0.12), rng.uniform(0.08, 0.16)), col=k % 3))
    return puffs, chunks


PUFFS, CHUNKS = _burst()


def _lattice(cx, nx, nz, seed, skip=None):
    rng = random.Random(seed)
    out = []
    for j in range(nz):
        for i in range(nx):
            for y in (-0.14, 0.16):
                x = cx - CW / 2 + CW * (i + 0.5) / nx + rng.uniform(-0.03, 0.03)
                z = Z0 + (Z1 - Z0) * (j + 0.5) / nz + rng.uniform(-0.03, 0.03)
                if skip and math.dist((x, z), skip) < 0.36:
                    continue
                out.append((x, y + rng.uniform(-0.04, 0.04), z, rng.uniform(0, 6.28), rng.uniform(0, 6.28)))
    return out


AIR = _lattice(COLX["air"], 4, 11, 343)
WATER = _lattice(COLX["water"], 7, 19, 1500, skip=(FISH[0], FISH[2]))
SPACE = [(COLX["space"] - 0.22, -0.05, 1.35, 0.3, 1.1), (COLX["space"] + 0.25, 0.10, 2.70, 2.0, 4.0)]


# ------------------------------------------------------------------------------------------- helpers
def glow_color_mat(name):
    """Clay material whose colour is the object's .color and whose glow is the object's colour alpha."""
    m = mat(name, (1, 1, 1))
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    mix = next((n for n in nt.nodes if n.type == "MIX"), None)
    nt.links.new(oi.outputs["Color"], mix.inputs["A"])
    nt.links.new(oi.outputs["Color"], b.inputs["Emission Color"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 3.0
    nt.links.new(oi.outputs["Alpha"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], b.inputs["Emission Strength"])
    return m


def light(sc, name, kind, pos, energy, col=(1.0, 0.9, 0.8), size=5.0, tgt=None):
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = energy, col
    if kind == "AREA":
        d.size = size
    else:
        d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = pos
    if tgt is not None:
        o.rotation_euler = (V(tgt) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def ship(M, body, band, name):
    """A stubby, empty clay ship lying along x, nose to -x, centre at the origin."""
    ps = [kit.cyl(name + "Body", (0, 0, 0), 0.27, 1.0, body, 32, rot=(0, math.pi / 2, 0)),
          kit.cyl(name + "Band", (0.12, 0, 0), 0.282, 0.14, band, 32, rot=(0, math.pi / 2, 0)),
          kit.cyl(name + "Nozzle", (0.56, 0, 0), 0.18, 0.16, M["dark"], 24, rot=(0, math.pi / 2, 0))]
    nose = kit.ball(name + "Nose", (-0.5, 0, 0), 0.27, body, 32)
    nose.scale = (1.5, 1.0, 1.0)
    ps.append(nose)
    for k in range(3):
        ps.append(kit.cyl(name + "Win", (-0.32 + 0.22 * k, -0.255, 0.05), 0.065, 0.04, M["eye"], 16, rot=(math.pi / 2, 0, 0)))
    for z, s in ((0.30, 1), (-0.30, -1)):
        f = box(name + "Fin", (0.40, 0, z), (0.36, 0.06, 0.24), band, 0.03)
        f.rotation_euler.y = -0.35 * s
        ps.append(f)
    ps.append(box(name + "FinS", (0.42, -0.30, 0), (0.32, 0.22, 0.06), band, 0.03))
    return kit.group(name, ps)


def astronaut(M, rng, you, trim):
    r = kit.person(M, rng, you=you, shirt=None if you else M["suit"])
    hel = M["helmet"]
    ps = [box("helTop", (0, 0.02, 1.155), (0.60, 0.56, 0.07), hel, 0.03),
          box("helBack", (0, 0.27, 0.89), (0.60, 0.06, 0.60), hel, 0.03),
          box("helL", (-0.275, 0.02, 0.89), (0.05, 0.56, 0.60), hel, 0.02),
          box("helR", (0.275, 0.02, 0.89), (0.05, 0.56, 0.60), hel, 0.02),
          box("helBrow", (0, -0.235, 1.10), (0.60, 0.05, 0.10), trim, 0.02),
          box("helChin", (0, -0.235, 0.655), (0.60, 0.05, 0.08), trim, 0.02),
          box("collar", (0, 0.02, 0.62), (0.62, 0.58, 0.07), hel, 0.03),
          box("pack", (0, 0.18, 0.47), (0.30, 0.13, 0.34), hel, 0.04),
          box("antenna", (0.20, 0.20, 1.33), (0.025, 0.025, 0.30), M["dark"], 0.008),
          kit.ball("antTip", (0.20, 0.20, 1.50), 0.045, M["accent_glow"] if you else M["white"], 12)]
    for p in ps:
        p.parent = r["root"]
    return r


def column(M, name, cx, panel, rng, stars=False):
    """An open-front display column on a drum, with a mallet in front. Returns (membrane, mallet pivot)."""
    side = mat(name + "Side", (0.88, 0.80, 0.66))
    box(name + "Back", (cx, 0.40, (0.48 + ZTOP) / 2), (CW + 0.16, 0.06, ZTOP - 0.48), panel, 0.02)
    for s in (-1, 1):
        box(name + "Wall", (cx + s * (CW / 2 + 0.04), 0.03, (0.48 + Z1) / 2), (0.08, CD + 0.1, Z1 - 0.48), side, 0.03)
    box(name + "Cap", (cx, 0.03, Z1 + 0.06), (CW + 0.34, CD + 0.26, 0.12), M["trim"], 0.04)
    if stars:
        star = M["star"]
        for k in range(9):
            o = box("star", (cx + rng.uniform(-0.42, 0.42), 0.36, rng.uniform(0.7, 3.1)), (0.05, 0.02, 0.05), star, 0.0)
            o.rotation_euler.y = math.pi / 4
    kit.cyl(name + "Drum", (cx, 0, 0.24), 0.68, 0.42, M["drum"], 40)
    kit.cyl(name + "DrumRim", (cx, 0, 0.44), 0.70, 0.06, M["trim"], 40)
    memb = kit.cyl(name + "Memb", (cx, 0, 0.465), 0.62, 0.03, M["white"], 40)
    # the mallet: pivot on a little stand in front of the drum; at 0 rad the head lands on the drum's front rim
    px, py, pz = cx + 0.42, -1.08, 0.22
    box(name + "Stand", (px, py, 0.12), (0.16, 0.16, 0.20), M["shelf"], 0.03)
    hd = V((0, 0.62, 0.31))
    handle = box(name + "Handle", tuple(hd * 0.5), (0.05, hd.length, 0.05), M["shelf"], 0.015)
    handle.rotation_euler.x = math.atan2(hd.z, hd.y)
    head = kit.ball(name + "Head", tuple(hd), 0.085, M["red"], 16)
    piv = kit.group(name + "Mallet", [handle, head], (px, py, pz))
    return memb, piv


def build():
    rng = random.Random(343)
    sc, M = kit.start("B")
    M["helmet"] = mat("helmet", (0.92, 0.90, 0.86))
    M["suit"] = mat("suit", (0.86, 0.84, 0.80))
    M["mustard"] = mat("mustard", (0.85, 0.62, 0.18))
    M["brown"] = mat("brown", (0.45, 0.28, 0.18))
    M["drum"] = mat("drum", (0.70, 0.30, 0.22))
    M["star"] = mat("star", (1.0, 0.95, 0.82), emit=(1.0, 0.93, 0.75), strength=0.8)
    O = dict(M=M)

    # ================= set A: the space diorama =================
    moon = mat("moon", (0.52, 0.50, 0.48))
    moon2 = mat("moon2", (0.40, 0.38, 0.37))
    box("baseA", (0, 0, -0.36), (7.9, 4.9, 0.5), M["baseA"], 0.08)
    box("rimA", (0, 0, -0.07), (7.72, 4.72, 0.12), M["baseB"], 0.04)
    box("moonTop", (0, 0, 0.0), (7.6, 4.6, 0.06), moon, 0.02)
    for (x, y, r) in ((0.2, -1.25, 0.45), (-2.6, 0.3, 0.38), (2.6, -1.5, 0.3), (0.6, 1.4, 0.5), (-0.2, -0.2, 0.26),
                      (3.0, 0.9, 0.35)):
        kit.cyl("craterRim", (x, y, 0.045), r, 0.05, moon2, 32).scale = (1, 0.8, 1)
        kit.cyl("craterIn", (x, y, 0.06), r * 0.78, 0.04, moon, 32).scale = (1, 0.8, 1)
    for k in range(14):
        x, y = rng.uniform(-3.5, 3.5), rng.uniform(-2.1, 2.1)
        if math.dist((x, y), YA) < 0.7 or math.dist((x, y), FA) < 0.7:
            continue
        box("pebble", (x, y, 0.06), (rng.uniform(0.1, 0.22), rng.uniform(0.1, 0.2), rng.uniform(0.06, 0.12)), moon2, 0.04,
            rot=rng.uniform(0, 1))
    box("space", (0, 2.75, 12), (80, 0.4, 34), mat("spaceWall", (0.030, 0.038, 0.075)), 0.0)
    for k in range(70):
        x, z = rng.uniform(-4.2, 4.2), rng.uniform(0.5, 6.4)
        s = rng.uniform(0.035, 0.075)
        o = box("star", (x, 2.53, z), (s, 0.03, s), M["star"], 0.0)
        o.rotation_euler.y = math.pi / 4
    planet = kit.ball("planet", (-2.9, 2.35, 4.0), 0.55, mat("planet", (0.72, 0.42, 0.28)), 40)
    planet.scale = (1, 0.6, 1)
    kit.cyl("planetBand", (-2.9, 2.3, 4.08), 0.565, 0.12, mat("planetBand", (0.82, 0.62, 0.42)), 40).scale = (1, 0.6, 1)
    kit.ball("moonlet", (2.85, 2.4, 4.75), 0.2, M["trim"], 24)
    # the ships on their rods (an empty rod is left when ship B pops)
    O["shipA"] = ship(M, M["white"], M["red"], "shipA")
    O["shipA"].location = SHIP_A
    O["shipA"].scale = (0.9, 0.9, 0.9)
    O["shipB"] = ship(M, M["mustard"], M["brown"], "shipB")
    O["shipB"].location = SHIP_B
    O["shipB"].scale = (0.9, 0.9, 0.9)
    for (x, y, z) in (SHIP_A, SHIP_B):
        kit.cyl("rod", (x, y, (z - 0.2) / 2 + 0.03), 0.025, z - 0.2, M["dark"], 12)
        kit.cyl("rodFoot", (x, y, 0.06), 0.14, 0.05, M["dark"], 20)
    # the burst
    pm = [mat("smoke", (0.50, 0.47, 0.45)), mat("fireO", (0.92, 0.36, 0.09), emit=(1.0, 0.30, 0.05), strength=0.35),
          mat("fireY", (0.95, 0.66, 0.13), emit=(1.0, 0.55, 0.08), strength=0.25), mat("fireR", (0.78, 0.18, 0.08))]
    cm = [M["mustard"], M["brown"], M["dark"]]
    O["puffs"] = [kit.ball("puff", (0, 0, -20), 1.0, pm[p["col"]], 20) for p in PUFFS]
    O["chunks"] = [box("chunk", (0, 0, -20), c["size"], cm[c["col"]], 0.025) for c in CHUNKS]
    O["core"] = kit.ball("core", (0, 0, -20), 1.0, mat("core", (1.0, 0.55, 0.15), emit=(1.0, 0.42, 0.08), strength=2.6, clay=0), 32)
    O["boomlight"] = light(sc, "boom", "POINT", (SHIP_B[0], SHIP_B[1] - 0.6, SHIP_B[2]), 0, (1.0, 0.62, 0.3), 0.6)
    # the astronauts
    O["you"] = astronaut(M, rng, True, M["accent"])
    O["friend"] = astronaut(M, rng, False, M["mustard"])
    O["ringA"] = kit.cyl("youRing", (YA[0], YA[1], 0.05), 0.55, 0.03, M["accent"], 40)

    # ================= set B: the sound lab =================
    box("baseB", (HX, 0, -0.36), (7.3, 2.9, 0.5), M["baseA"], 0.08)
    box("rimB", (HX, 0, -0.07), (7.12, 2.72, 0.12), M["baseB"], 0.04)
    box("topB", (HX, 0, 0.0), (7.0, 2.6, 0.06), M["floor"][0], 0.02)
    box("labWall", (HX, 3.0, 12), (80, 0.4, 34), mat("labWall", (0.60, 0.43, 0.31)), 0.0)
    panels = {"space": mat("pSpace", (0.035, 0.045, 0.09)), "air": mat("pAir", (0.42, 0.60, 0.78)),
              "water": mat("pWater", (0.12, 0.27, 0.48))}
    O["memb"], O["mallet"] = {}, {}
    for key, cx in COLX.items():
        O["memb"][key], O["mallet"][key] = column(M, key, cx, panels[key], rng, stars=key == "space")
    bm = glow_color_mat("ball")
    O["balls"] = {"air": [kit.ball("air", p[:3], 0.072, bm, 12) for p in AIR],
                  "water": [kit.ball("water", p[:3], 0.058, bm, 12) for p in WATER],
                  "space": [kit.ball("lone", p[:3], 0.072, bm, 16) for p in SPACE]}
    # the fish at the top of the water
    fo = mat("fish", (0.93, 0.50, 0.18))
    body = kit.ball("fishBody", (0, 0, 0), 0.2, fo, 32)
    body.scale = (1.35, 0.6, 0.95)
    tail = box("fishTail", (0.34, 0, 0), (0.16, 0.05, 0.26), fo, 0.03)
    fin = box("fishFin", (0.0, 0, 0.19), (0.16, 0.04, 0.08), fo, 0.02)
    eye = kit.ball("fishEye", (-0.15, -0.105, 0.05), 0.04, M["eye"], 12)
    O["fish"] = kit.group("fish", [body, tail, fin, eye], FISH)
    O["youB"] = kit.person(M, rng, you=True)

    # ---- lights ----
    key = M["_key"]
    key.location = (-7, -9, 11)
    key.data.energy, key.data.size = 1300, 6.0
    key.rotation_euler = (V((0, 0, 1.5)) - key.location).to_track_quat("-Z", "Y").to_euler()
    light(sc, "fillA", "AREA", (6, -10, 4.0), 300, (0.78, 0.84, 1.0), 6.0, (0, 0, 1.5))
    light(sc, "rimA", "AREA", (3, 1.8, 6.5), 140, (0.7, 0.8, 1.0), 4.0, (0, -1, 1.0))
    light(sc, "keyB", "AREA", (HX - 7, -9, 11), 1500, (1.0, 0.86, 0.7), 6.0, (HX, 0, 1.8))
    light(sc, "fillB", "AREA", (HX + 6, -10, 4.0), 420, (0.85, 0.88, 1.0), 6.0, (HX, 0, 1.8))
    return sc, O


# ------------------------------------------------------------------------------------------- state
def tau(t):
    """Time into ship B's burst; negative = the ship is whole. Rewinds before the silent replay."""
    if t < T_RW0:
        return t - T_BOOM1
    if t < T_RW1:
        return kit.lerp(TAU_HOLD, -0.05, kit.smooth((t - T_RW0) / (T_RW1 - T_RW0)))
    if t < T_BOOM2:
        return -0.05
    return t - T_BOOM2


def wave_front(t, t_hit, cross):
    """Height of the push in a column (None before the hit)."""
    if t < t_hit:
        return None
    return Z0 - 0.1 + (Z1 - Z0 + 0.1) * (t - t_hit) / cross


def hits(key):
    return {"air": [(T_HA, X_AIR), (T_HR, X_AIR)], "water": [(T_HR, X_WATER)], "space": [(T_HS, X_AIR)]}[key]


def mallet_angle(t, key):
    a = 0.95
    for th, _ in hits(key):
        dt = t - th
        if -0.55 <= dt < 0:
            a = kit.lerp(0.95, 1.25, kit.smooth((dt + 0.55) / 0.3)) if dt < -0.25 else kit.lerp(1.25, 0.0, ((dt + 0.25) / 0.25) ** 2)
        elif 0 <= dt < 0.6:
            a = kit.lerp(0.0, 0.95, kit.smooth(dt / 0.6)) + 0.12 * math.sin(math.pi * min(dt / 0.2, 1.0))
    return a


def membrane(t, key):
    w = 0.0
    for th, _ in hits(key):
        dt = t - th
        if 0 <= dt < 1.5:
            w += math.exp(-dt / 0.3) * math.sin(dt * 28.0)
    return w


def you_b_pos(t):
    """VOCÊ in the lab: on the air column, hops to the empty column and back."""
    a, b = (COLX["air"], 0.03), (COLX["space"], 0.03)

    def hop(p, q, t0, t1):
        k = kit.smooth((t - t0) / (t1 - t0))
        u = min(max((t - t0) / (t1 - t0), 0.0), 1.0)
        return kit.lerp(p[0], q[0], k), kit.lerp(p[1], q[1], k), 0.45 * math.sin(math.pi * u)
    if t < T_J1:
        return a[0], a[1], 0.0, 0.0
    if t < T_J1B:
        x, y, z = hop(a, b, T_J1, T_J1B)
        return x, y, z, 1.0
    if t < T_J2:
        return b[0], b[1], 0.0, 0.0
    if t < T_J2B:
        x, y, z = hop(b, a, T_J2, T_J2B)
        return x, y, z, 1.0
    return a[0], a[1], 0.0, 0.0


def hear_hop(t, arrivals):
    h = 0.0
    for a in arrivals:
        dt = t - a
        if 0 <= dt < 0.45:
            h = max(h, 0.22 * math.sin(math.pi * dt / 0.45))
    return h


# ------------------------------------------------------------------------------------------- camera
def cam_shot(t):
    """(target, frame height, elevation, focus) with chained blends inside each set."""
    def mix(s0, s1, k):
        return (s0[0].lerp(s1[0], k), kit.lerp(s0[1], s1[1], k), kit.lerp(s0[2], s1[2], k), s0[3].lerp(s1[3], k))
    if t < T_CUTB:
        wide = (V((-0.3, 0.0, 2.15)), 7.2, 9.0, V((-0.4, -0.6, 1.6)))
        close = (V((-1.0, -0.6, 1.95)), 5.0, 9.0, V((YA[0], YA[1], 1.0)))
        s = mix(wide, close, kit.ramp(t, T_Q0, T_Q1))
        if t < 2.0:                                      # the movie shake (only in the loud version)
            k = math.exp(-max(t + 0.12, 0.0) / 0.45)
            s = (s[0] + V((0.055 * k * math.sin(t * 38.0), 0, 0.045 * k * math.sin(t * 31.0 + 1.0))), s[1], s[2], s[3])
        return s
    if t < T_CUTA:
        air = (V((COLX["air"], 0.0, 2.75)), 10.0, 8.0, V((COLX["air"], -0.35, 2.0)))
        space = (V((COLX["space"], 0.0, 2.75)), 10.0, 8.0, V((COLX["space"], -0.35, 2.0)))
        race = (V((HX + 1.0, 0.0, 2.75)), 10.0, 8.0, V((HX + 1.0, -0.35, 2.0)))
        s = mix(air, space, kit.ramp(t, T_J1 - 0.2, T_J1B + 0.3))
        s = mix(s, race, kit.ramp(t, T_J2 - 0.2, T_J2B + 0.6))
        return s
    wide = (V((-0.3, 0.0, 2.15)), 7.2, 9.0, V((-0.4, -0.6, 1.6)))
    end = (V((-0.25, -0.3, 2.05)), 6.3, 9.0, V((-0.6, -0.8, 1.4)))
    return mix(wide, end, kit.ramp(t, T_PUSH0, T_PUSH1))


def hide(o):
    o.scale = (0, 0, 0)


# ------------------------------------------------------------------------------------------- posing
def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    pts = {}

    # ================= set A =================
    ta = tau(t)
    c = V(SHIP_B)
    O["shipB"].scale = (0.9, 0.9, 0.9) if ta < 0 else (0, 0, 0)
    O["shipB"].rotation_euler = (0.04 * math.sin(t * 1.1), 0, 0.03 * math.sin(t * 0.8))
    O["shipA"].rotation_euler = (0.04 * math.sin(t * 0.9 + 1), 0, 0.03 * math.sin(t * 0.7 + 2))
    tc = max(ta, 0.0)
    for p, o in zip(PUFFS, O["puffs"]):
        tt = tc - p["late"] * 0.4
        if ta < 0 or tt <= 0 or tt > 2.9:
            hide(o)
            continue
        rad = p["dist"] * kit.ease(tt / 0.9) + 0.18 * kit.smooth(tt / 3.0)
        o.location = c + p["d"] * rad
        s = p["r"] * kit.pop(tt, 0.0, 0.28) * (1 - kit.ramp(tt, 1.2, 2.8))
        o.scale = (s, s, s * 0.92)
    for ch, o in zip(CHUNKS, O["chunks"]):
        if ta < 0:
            hide(o)
            continue
        u = min(tc / TAU_HOLD, 1.0)
        rad = ch["dist"] * (0.55 * kit.ease(tc / 0.5) + 0.45 * (1 - (1 - u) ** 2))
        o.location = c + ch["d"] * rad
        spin = 3.0 * (1 - (1 - u) ** 2)
        o.rotation_euler = tuple(ch["spin"] * spin)
        o.scale = (1, 1, 1)
    burst_live = t < T_RW0 or t >= T_BOOM2                 # no flash while rewinding
    core = 0.0 if ta < 0 or not burst_live else 0.48 * kit.pop(ta, 0.0, 0.16) * (1 - kit.ramp(ta, 0.18, 0.75))
    O["core"].location = c
    O["core"].scale = (core, core, core) if core > 0.005 else (0, 0, 0)
    fl = math.exp(-ta / 0.3) if ta >= 0 and burst_live else 0.0
    O["boomlight"].data.energy = 1300 * fl
    O["boomlight"].hide_render = fl < 0.002
    pts["boom"] = tuple(c)
    pts["boomtop"] = tuple(c + V((0, 0, 0.9)))
    pts["shipA"] = (SHIP_A[0], SHIP_A[1], SHIP_A[2] + 0.4)

    # the astronauts: a startled hop at the movie boom only; at the silent replay nothing happens to them
    hop = 0.0
    if 0.0 <= t < 0.5:
        hop = 0.2 * math.sin(math.pi * t / 0.5)
    look_boom = V((SHIP_B[0] - YA[0], SHIP_B[1] - YA[1], 0)).normalized()
    to_cam = V((0, -1, 0))
    to_friend = V((FA[0] - YA[0], FA[1] - YA[1], 0)).normalized()
    k_cam = kit.ramp(t, T_Q0, T_Q1) if t < T_CUTB else 0.0
    h = look_boom.lerp(to_cam, 0.55 + 0.4 * k_cam)
    if t >= T_CUTA:
        h = look_boom.lerp(to_cam, 0.55)
        h = h.lerp(to_friend.lerp(to_cam, 0.5), kit.ramp(t, T_RAD0 - 0.4, T_RAD0 + 0.2) * (1 - kit.ramp(t, T_RAD1, T_RAD1 + 0.5)))
    kit.pose_person(O["you"], (YA[0], YA[1], 0.03 + hop), (h.x, h.y), False, t, 1.0, squint=0.0 <= t < 0.6)
    fh = V((SHIP_B[0] - FA[0], SHIP_B[1] - FA[1], 0)).normalized().lerp(to_cam, 0.35)
    if t >= T_CUTA:
        fh = fh.lerp(V((YA[0] - FA[0], YA[1] - FA[1], 0)).normalized().lerp(to_cam, 0.5),
                     kit.ramp(t, T_RAD0, T_RAD0 + 0.6) * (1 - kit.ramp(t, T_RAD1, T_RAD1 + 0.5)))
    kit.pose_person(O["friend"], (FA[0], FA[1], 0.03 + hop * 0.8), (fh.x, fh.y), False, t, 1.0, squint=0.0 <= t < 0.6)
    ky, kf = O["you"]["size"], O["friend"]["size"]
    pts["you"] = (YA[0], YA[1], 0.03 + hop + 1.95 * ky)
    pts["youhead"] = (YA[0] + 0.35, YA[1], 1.2 * ky + hop)
    pts["youant"] = (YA[0] + 0.20 * ky, YA[1], 0.03 + 1.50 * ky)
    pts["friend"] = (FA[0], FA[1], 0.03 + 1.6 * kf)
    pts["friendant"] = (FA[0] + 0.20 * kf, FA[1], 0.03 + 1.50 * kf)
    pts["youfeetA"] = (YA[0], YA[1], 0.0)

    # ================= set B =================
    fronts = {}
    for key, balls in O["balls"].items():
        src = AIR if key == "air" else WATER if key == "water" else SPACE
        fs = [wave_front(t, th, cr) for th, cr in hits(key)] if key != "space" else []
        fronts[key] = max([f for f in fs if f is not None], default=None)
        base = {"air": (0.93, 0.88, 0.78), "water": (0.66, 0.82, 0.94), "space": (0.93, 0.88, 0.78)}[key]
        amp = 0.022 if key != "water" else 0.012
        for p, b in zip(src, balls):
            push, g = 0.0, 0.0
            for f in fs:
                if f is None:
                    continue
                e = math.exp(-((p[2] - f) / 0.22) ** 2)
                push += 0.09 * e
                g = max(g, e)
            b.location = (p[0] + amp * math.sin(t * 2.3 + p[3]), p[1], p[2] + amp * math.sin(t * 1.9 + p[4]) + push)
            if key == "space":
                b.location = (p[0] + 0.05 * math.sin(t * 0.4 + p[3]), p[1], p[2] + 0.06 * math.sin(t * 0.35 + p[4]))
            tc_ = (0.20, 1.0, 0.90)
            b.color = (kit.lerp(base[0], tc_[0], g), kit.lerp(base[1], tc_[1], g), kit.lerp(base[2], tc_[2], g), 0.9 * g)
    for key, cx in COLX.items():
        w = membrane(t, key)
        O["memb"][key].scale = (1, 1, 1 + 2.5 * abs(w))
        O["memb"][key].location.z = 0.465 + 0.03 * w
        O["mallet"][key].rotation_euler.x = mallet_angle(t, key)
        pts[key + "base"] = (cx, -0.7, 0.25)
        pts[key + "bot"] = (cx - CW / 2 - 0.1, -0.35, Z0)
        pts[key + "top"] = (cx - CW / 2 - 0.1, -0.35, Z1)
        pts[key + "drum"] = (cx + 0.42, -0.55, 0.55)
        f = fronts.get(key)
        if f is not None and Z0 - 0.05 < f < Z1 + 0.05:
            pts[key + "front"] = (cx + CW / 2 + 0.1, -0.35, f)
    # the fish
    fwig = 0.15 * math.sin(t * 2.6)
    fh_ = hear_hop(t, [A_WAT])
    O["fish"].location = (FISH[0] + 0.04 * math.sin(t * 1.3), FISH[1], FISH[2] + fh_ * 0.7 + 0.03 * math.sin(t * 1.7))
    O["fish"].rotation_euler = (0, 0, fwig)
    pts["fish"] = (FISH[0], FISH[1], FISH[2] + 0.35)
    # VOCÊ in the lab
    x, y, z, moving = you_b_pos(t)
    hh = hear_hop(t, [A_AIR1, A_AIR2])
    kit.pose_person(O["youB"], (x, y, ZTOP + z + hh), (0.15, -1.0), False, t, 1.0,
                    squint=(A_AIR1 - 0.1 < t < A_AIR1 + 0.5) or (A_AIR2 - 0.1 < t < A_AIR2 + 0.5),
                    arms_up=(A_AIR1 < t < A_AIR1 + 1.0) or (A_AIR2 < t < A_AIR2 + 1.0) or 0 < moving and 0.15 < z)
    kb = O["youB"]["size"]
    pts["youB"] = (x, y, ZTOP + z + hh + 1.95 * kb)
    pts["youBhead"] = (x + 0.35, y, ZTOP + z + hh + 1.2 * kb)

    # ================= camera =================
    tgt, hf, el, foc = cam_shot(t)
    kit.aim(M, tgt, az=-90, el=el, dist=44.0, lens=36.0 * 44.0 / hf, focus=tuple(foc))
    M["_cam"].data.dof.aperture_fstop = 1.3

    # numbers for the overlay
    if t < T_CUTB:
        secs = max(t, 0.0)
    elif t < T_CUTA:
        secs = 0.0
    else:
        secs = max(t - T_BOOM2, 0.0)

    def real(t0, cap):
        return min(max((t - t0) / SLOW, 0.0), cap)
    if t < T_HS - 0.6:
        lab = real(T_HA, 10.0)
    elif t < T_HR - 0.6:
        lab = real(T_HS, 10.0)
    else:
        lab = real(T_HR, 10.0)
    return {"pts": pts, "secs": round(secs, 3), "lab": round(lab, 4), "tau": round(ta, 3)}


if __name__ == "__main__":
    print(f"[som] air balls {len(AIR)}, water balls {len(WATER)}, N={N}")
    kit.run(build, pose, N)
