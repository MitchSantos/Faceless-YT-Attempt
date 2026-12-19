"""CuboLab: "Quanto pesa uma nuvem?" (a clay landscape, one puffy clay cloud and a giant balance on the desk).

Facts shown: a typical fair-weather cumulus is about 1 km wide, long and tall (1 km3 = 1 billion m3) and holds
about 0.5 g of water per m3, so about 500 tonnes of water: roughly 100 elephants of 5 t each. It does not fall
because the water is spread into tiny droplets (about 0.02 mm across, sinking at about 1 cm/s) that rising warm
air holds up; when droplets merge into drops of about 2 mm they fall at more than 20 km/h: rain.
    python tools/explainer/nuvem.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 46.0
N = int(END * FPS)
V = kit.Vector

# ---- timing (keep in step with nuvem_overlay.py) ----
T_DIM = 3.4                              # the cloud is measured
T_ZOOM0, T_ZOOM1 = 7.4, 9.0              # push in under the cloud: droplets
T_SINK, T_AIR = 12.8, 15.2               # droplets sink very slowly; warm air lifts them back
T_MERGE0, T_MERGE1, T_RAIN = 17.6, 19.2, 19.5
T_PULL0, T_PULL1 = 21.2, 23.2            # pull out to the whole balance
T_SCALE, T_LAND = 21.9, 23.5             # the balance pops up; the cloud lands on the left pan
T_J0, T_J1 = 24.3, 25.1                  # the elephant jumps from the cloud to the right pan
T_BAL, T_LIFT, T_CARD = 34.5, 37.6, 41.0

# ---- layout ----
YF, YS = -1.15, 0.35                     # front plane (subject, floating cloud) and the plane of the balance
ZP, L, PT = 2.5, 2.55, 0.50              # pivot height, half beam, pan top above the beam end
THMAX = math.radians(13.9)
YOU = (-0.8, YF)
CLOUD_A = V((0.0, YF, 2.2))              # where the cloud floats over the subject (bottom centre)
CLOUD_H = 1.70
EL_ON = V((0.02, 0.0, 1.47))             # where the elephant stands on the cloud
ES = 1.3                                 # elephant size
BIG = 1.6                                # the one on the cloud is drawn bigger until it jumps to the pan
PX, PZ, ROWY, ROWX = 0.82, 0.585, 0.24, 0.14   # stack pitch; back row offset
CAM = {"hook": (V((0.0, 0, 2.67)), 8.6), "zoom": (V((0.13, 0, 1.25)), 5.4), "wide": (V((0.0, 0, 5.3)), 18.3)}


def _land_times():
    """Landing time of each of the 100 elephants: five singles, the row behind, then nine layers of ten."""
    tl = [T_J1, 25.9, 26.6, 27.2, 27.7] + [28.3 + 0.05 * j for j in range(5)]
    for k, t0 in enumerate((29.1, 29.8, 30.45, 31.05, 31.6, 32.15, 32.7, 33.25, 33.8)):
        tl += [t0 + 0.045 * j for j in range(10)]
    return tl


TL = _land_times()


def slot(k):
    """Offset of elephant k from the centre of the pan top: (dx, dy, dz, back row?)."""
    if k < 10:
        col, back, layer = k % 5, k >= 5, 0
    else:
        layer, j = k // 10, k % 10
        col, back = j % 5, j >= 5
    return ((col - 2) * PX + (ROWX if back else -ROWX), ROWY if back else -ROWY, layer * PZ, back)


def _droplets():
    rng = random.Random(5)
    centres = [(-0.10 + 0.38 * g, YF - 0.05 + 0.1 * (g % 2), 1.55 + 0.22 * math.sin(g * 2.3)) for g in range(5)]
    out = []
    for j in range(45):
        x = -0.3 + 1.75 * ((j * 0.618034) % 1.0)
        z = 0.50 + 1.45 * ((j + rng.random()) / 45.0)
        g = min(range(5), key=lambda q: abs(centres[q][0] - x))
        out.append(dict(home=(x, YF + rng.uniform(-0.14, 0.12), z), r=rng.uniform(0.75, 1.15), ph=rng.uniform(0, 6.28),
                        pop=T_ZOOM0 + 0.5 + 1.6 * rng.random(), g=g, lag=rng.uniform(0.0, 0.45)))
    return centres, out


DROP_C, DROPS = _droplets()


def _join(name, parts):
    """Bake the parts (bevels included) into one mesh object, so that copies of it are cheap."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    o.data.transform(o.matrix_world)            # put the object's origin back at the feet
    o.matrix_world = Matrix.Identity(4)
    bpy.ops.object.select_all(action="DESELECT")
    return o


def _elephant(name, M, body, ear):
    """A blocky clay elephant in profile, facing -x, feet at the origin (0.8 long, 0.6 tall)."""
    s = ES

    def b(n, loc, size, m, bev):
        return box(n, tuple(c * s for c in loc), tuple(c * s for c in size), m, bev * s)
    ps = [b("body", (0.05, 0, 0.29), (0.42, 0.30, 0.27), body, 0.07),
          b("head", (-0.215, 0, 0.335), (0.22, 0.25, 0.23), body, 0.06),
          b("trunk", (-0.325, 0, 0.17), (0.075, 0.08, 0.26), body, 0.03),
          b("tip", (-0.365, 0, 0.055), (0.11, 0.08, 0.06), body, 0.025),
          b("tail", (0.268, 0, 0.27), (0.03, 0.03, 0.15), body, 0.012)]
    for sy in (-1, 1):
        ps.append(b("ear", (-0.13, sy * 0.142, 0.34), (0.17, 0.035, 0.21), ear, 0.015))
        ps.append(b("tusk", (-0.30, sy * 0.085, 0.225), (0.10, 0.03, 0.035), M["white"], 0.012))
        ps.append(b("eye", (-0.268, sy * 0.127, 0.385), (0.035, 0.012, 0.045), M["eye"], 0.004))
        for sx in (-1, 1):
            ps.append(b("leg", (0.05 + sx * 0.13, sy * 0.09, 0.085), (0.115, 0.10, 0.18), body, 0.03))
    return _join(name, ps)


def _copy(o):
    c = o.copy()
    bpy.context.collection.objects.link(c)
    return c


def build():
    rng = random.Random(21)
    sc, M = kit.start("B")
    grass = mat("grass", (0.40, 0.53, 0.27))
    kit.slab(M, 9.8, 4.2, top=grass)
    box("backwall", (0, 4.6, 14), (90, 0.4, 44), mat("backwall", (0.22, 0.40, 0.56)), 0.0)
    # landscape: low hills, trees, a small house, bushes and flowers (all kept low, the sky stays calm)
    hillA, hillB = mat("hillA", (0.33, 0.47, 0.25)), mat("hillB", (0.45, 0.55, 0.28))
    for (x, y, sx, sy, sz, m) in ((-3.1, 1.75, 2.3, 0.6, 1.25, hillA), (1.2, 1.9, 3.1, 0.5, 0.85, hillB),
                                  (3.9, 1.7, 1.5, 0.6, 1.45, hillA), (-0.9, 1.95, 1.6, 0.4, 0.6, hillA)):
        h = kit.ball("hill", (x, y, 0.0), 1.0, m, 40)
        h.scale = (sx, sy, sz)
    for (x, y, s) in ((-4.25, 0.95, 1.0), (4.3, 0.9, 0.85), (-2.2, 1.3, 0.7), (2.25, 1.35, 0.6)):
        box("trunk", (x, y, 0.28 * s), (0.16 * s, 0.16 * s, 0.56 * s), M["shelf"], 0.04)
        for dz, w in ((0.72, 0.66), (1.02, 0.48), (1.26, 0.30)):
            box("leaf", (x, y, dz * s), (w * s, w * s, 0.32 * s), M["leaf"], 0.10 * s, rot=rng.uniform(0, 1))
    box("house", (3.2, 1.15, 0.36), (0.78, 0.66, 0.66), M["white"], 0.05)
    box("roof", (3.2, 1.15, 0.80), (0.94, 0.82, 0.26), M["red"], 0.08)
    box("door", (3.2, 0.81, 0.24), (0.2, 0.04, 0.38), M["shelf"], 0.02)
    for (x, y, w) in ((-4.3, -1.5, 0.5), (4.25, -1.55, 0.42), (-3.3, -1.75, 0.3), (2.6, -1.7, 0.34), (-2.4, 0.2, 0.3),
                      (4.4, -0.2, 0.36)):
        box("bush", (x, y, 0.03 + w * 0.32), (w, w * 0.8, w * 0.64), hillA if rng.random() < 0.5 else M["leaf"], w * 0.25)
    petal = [M["white"], M["shirt"][0], M["shirt"][6]]
    for k in range(16):
        x, y = rng.uniform(-4.6, 4.6), rng.choice((rng.uniform(-1.95, -1.55), rng.uniform(1.05, 1.35)))
        box("flower", (x, y, 0.09), (0.09, 0.09, 0.09), petal[k % 3], 0.03)

    # the balance: everything hangs from one root so that it can pop out of the ground
    wood_d, wood_l = M["baseA"], M["shelf"]
    gold = mat("gold", (0.86, 0.64, 0.24))
    fixed = [box("foot", (0, 0, 0.19), (2.3, 1.4, 0.32), wood_d, 0.09),
             box("foot2", (0, 0, 0.42), (1.3, 1.0, 0.2), wood_l, 0.06),
             box("pillar", (0, 0.06, ZP / 2 + 0.1), (0.56, 0.5, ZP - 0.1), wood_d, 0.07),
             box("mast", (0, 0.24, ZP + 0.62), (0.2, 0.14, 1.3), wood_d, 0.04),
             box("dial", (0, 0.20, ZP + 1.22), (1.0, 0.08, 0.42), M["trim"], 0.05),
             box("dialMark", (0, 0.15, ZP + 1.22), (0.07, 0.04, 0.30), M["dark"], 0.01)]
    beam = kit.group("beam", [box("beamBar", (0, 0, 0), (2 * L + 0.5, 0.34, 0.26), wood_l, 0.06),
                              box("needle", (0, -0.2, 0.66), (0.08, 0.05, 1.18), M["red"], 0.02),
                              kit.cyl("hub", (0, -0.03, 0), 0.30, 0.62, gold, 32, (math.pi / 2, 0, 0))], (0, 0, ZP))
    pans = []
    for sx in (-1, 1):
        ps = [box("panPost", (0, 0, 0.20), (0.30, 0.30, 0.40), wood_d, 0.05),
              box("panPlate", (0, 0, PT - 0.08), (4.66, 1.24, 0.16), M["trim"], 0.05),
              box("panLipF", (0, -0.60, PT - 0.03), (4.74, 0.10, 0.22), gold, 0.03),
              box("panLipB", (0, 0.60, PT - 0.03), (4.74, 0.10, 0.22), gold, 0.03)]
        for ex in (-1, 1):
            ps.append(box("panLipS", (ex * 2.34, 0, PT - 0.03), (0.10, 1.3, 0.22), gold, 0.03))
        pans.append(kit.group("pan", ps, (sx * L, 0, ZP)))
    balance = kit.group("balance", fixed + [beam] + pans, (0, YS, 0.03))

    # the cloud: opaque clay balls on a flat base (bottom centre at the root)
    cl, cl_sh = mat("cloud", (0.93, 0.92, 0.89)), mat("cloudShade", (0.78, 0.81, 0.86))
    lumps = [box("cloudBase", (0, 0, 0.30), (3.25, 1.06, 0.6), cl_sh, 0.27)]
    for (x, y, z, r) in ((0.0, 0.02, 0.88, 0.86), (-0.78, 0.0, 0.72, 0.68), (0.82, 0.05, 0.74, 0.70),
                         (-1.32, 0.0, 0.50, 0.48), (1.36, 0.0, 0.50, 0.45), (-0.30, 0.06, 1.12, 0.58),
                         (0.46, 0.0, 1.05, 0.56), (-0.95, -0.08, 0.98, 0.44), (-0.45, -0.36, 0.58, 0.50),
                         (0.42, -0.38, 0.62, 0.52), (1.02, -0.30, 0.47, 0.40), (-1.06, -0.30, 0.44, 0.38)):
        lumps.append(kit.ball("cloudLump", (x, y, z), r, cl, 40))
    cloud = kit.group("cloud", lumps)

    # 100 elephants: two baked meshes (front row lighter, back row darker), copied
    tplA = _elephant("elephantA", M, mat("eleA", (0.30, 0.29, 0.32)), mat("earA", (0.46, 0.34, 0.34)))
    tplB = _elephant("elephantB", M, mat("eleB", (0.20, 0.20, 0.24)), mat("earB", (0.33, 0.25, 0.27)))
    elephants = []
    for k in range(100):
        tpl = tplB if slot(k)[3] else tplA
        elephants.append(tpl if k in (0, 5) else _copy(tpl))

    # droplets, rain drops and the rising warm air
    dm, rm = mat("droplet", (0.42, 0.68, 0.90)), mat("raindrop", (0.30, 0.56, 0.84))
    droplets = [kit.ball("droplet", (0, 0, 0), 0.052, dm, 16) for _ in DROPS]
    rain = [kit.ball("rain", (0, 0, 0), 0.14, rm, 24) for _ in DROP_C]
    warm = mat("warm", (0.86, 0.47, 0.24))
    arrows = []
    for _ in range(3):
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.17, depth=0.22, location=(0, 0, 0.26),
                                        rotation=(0, 0, math.pi / 4))
        head = bpy.context.object
        head.data.materials.append(warm)
        arrows.append(kit.group("arrow", [box("arrowShaft", (0, 0, 0), (0.09, 0.07, 0.34), warm, 0.025), head]))

    you = kit.person(M, rng, you=True)
    you["size"] = 1.1
    head = you["parts"]["head"]
    for n in ("hair", "eyeL", "eyeR"):          # so that the head can tip back to look up
        c = you["parts"][n]
        c.parent = head
        c.location = c.location - head.location

    key = M["_key"]
    key.location = (-9, -13, 17)
    key.data.energy, key.data.size = 3400, 8.0
    key.rotation_euler = (V((0, 0, 4.2)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 700, (1.0, 0.9, 0.8), 5.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (3, -11, 1.4)
    o.rotation_euler = (V((0, 0, 2.2)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, balance=balance, beam=beam, pans=pans, cloud=cloud, elephants=elephants,
                    droplets=droplets, rain=rain, arrows=arrows)


def _step(tau, a=4.5, w=7.5):
    """A springy 0 -> 1 step (a little overshoot, then settles)."""
    return 0.0 if tau <= 0 else 1 - math.exp(-a * tau) * math.cos(w * tau)


def theta(t):
    """Beam angle: positive = the cloud's side is down."""
    if t < T_LAND:
        return 0.0
    frac = sum(kit.ramp(t, tl, tl + 0.6) for tl in TL) / 100.0
    th = THMAX * _step(t - T_LAND) * (1 - frac ** 2.5)
    if t > T_BAL:
        th += math.radians(1.3) * math.exp(-2.2 * (t - T_BAL)) * math.sin(6.0 * (t - T_BAL))
    return th - THMAX * _step(t - T_LIFT)


def track(keys, t):
    """Smooth interpolation through (time, value) keys."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            return kit.lerp(a, b, kit.ramp(t, t0, t1))
    return keys[-1][1]


def cloud_base(t, pan_l):
    """Bottom centre of the cloud: floats over the subject, flies to the left pan, and back at the end."""
    floating = 1 - kit.ramp(t, 22.9, T_LAND) + kit.ramp(t, T_LIFT, T_LIFT + 0.5)
    a = CLOUD_A + V((0.04 * math.sin(t * 0.9), 0, 0.06 * math.sin(t * 1.7))) * floating
    b, c = V((-L, YF, 4.3)), V((-L, YS, 4.3))
    p = a.lerp(b, kit.ramp(t, 21.3, 22.4)).lerp(c, kit.ramp(t, 22.3, 23.0))
    p = p.lerp(pan_l, min(max((t - 22.9) / (T_LAND - 22.9), 0.0), 1.0) ** 2)      # drops onto the pan
    if t > T_LIFT:
        p = p.lerp(c, kit.ramp(t, T_LIFT, T_LIFT + 0.8)).lerp(b, kit.ramp(t, T_LIFT + 0.6, T_LIFT + 1.4))
        p = p.lerp(a, kit.ramp(t, T_LIFT + 1.2, T_LIFT + 2.5))
    return p


def pose(sc, O, i):
    t = i / FPS
    M, you = O["M"], O["you"]
    th = theta(t)
    # the balance
    k = kit.pop(t, T_SCALE, 0.45)
    O["balance"].scale = (k, k, k)
    O["beam"].rotation_euler = (0, -th, 0)
    pan_top = []
    for sx, pan in zip((-1, 1), O["pans"]):
        pan.location = (sx * L * math.cos(th), 0, ZP + sx * L * math.sin(th))
        pan_top.append(V((pan.location.x, YS, 0.03 + pan.location.z + PT)))
    # the cloud
    cb = cloud_base(t, pan_top[0])
    tau = t - T_LAND
    sq = 1 - 0.10 * math.exp(-6 * tau) * math.cos(13 * tau) if tau > 0 else 1.0
    O["cloud"].location = cb
    O["cloud"].scale = (1 + (1 - sq) * 0.5, 1, sq)
    # elephants
    for n, e in enumerate(O["elephants"]):
        dx, dy, dz, _ = slot(n)
        home = pan_top[1] + V((dx, dy, dz))
        rot, s, sz = 0.0, 1.0, 1.0
        tau = t - TL[n]
        if tau > 0:
            p = home
            sz = 1 - 0.16 * math.exp(-10 * tau) * math.cos(20 * tau)
        elif n == 0:
            on = cb + V((EL_ON.x, EL_ON.y, EL_ON.z * sq))
            u = (t - T_J0) / (T_J1 - T_J0)
            if u <= 0:                                        # teetering on top of the cloud
                p, s = on, BIG
                rot = 0.10 * math.sin(t * 3.1) * (1 - kit.ramp(t, 21.0, 21.6)) + 0.14 * kit.ramp(t, T_J0 - 0.35, T_J0)
                sz = 1 - 0.14 * kit.ramp(t, T_J0 - 0.35, T_J0 - 0.05)
            else:                                             # one somersault over the needle
                p = on.lerp(home, u) + V((0, 0, 2.3 * math.sin(math.pi * u)))
                rot = 0.14 * (1 - u) - 2 * math.pi * kit.smooth(u)
                sz = 1 - 0.14 * (1 - kit.ramp(u, 0.0, 0.2))
                s = kit.lerp(BIG, 1.0, kit.smooth(u))
        else:
            u = 1 + tau / 0.42
            if u <= 0:
                e.scale = (0, 0, 0)
                continue
            p = home + V((0, 0, 1.8 * (1 - u * u)))
            s = kit.smooth(u / 0.3)
        e.location = p
        e.rotation_euler = (0, rot, 0)
        e.scale = (s * (1 + (1 - sz) * 0.5), s, s * sz)
    # droplets: pop in, bob, sink a little, get lifted back, then gather into drops that fall
    merge_all = kit.ramp(t, T_MERGE0, T_MERGE1 + 0.3)
    sink = -0.30 * kit.ramp(t, T_SINK, T_AIR + 0.3) + 0.30 * kit.ramp(t, T_AIR + 0.4, T_AIR + 2.2)
    arrived = [0.0] * len(DROP_C)
    count = [0] * len(DROP_C)
    for dd, o in zip(DROPS, O["droplets"]):
        hx, hy, hz = dd["home"]
        home = V((hx + 0.035 * math.sin(t * 0.9 + dd["ph"]), hy, hz + 0.045 * math.sin(t * 1.4 + dd["ph"] * 2) + sink))
        m = kit.ramp(t, T_MERGE0 + dd["lag"], T_MERGE1 - 0.45 + dd["lag"])
        s = kit.pop(t, dd["pop"], 0.3) * dd["r"] * (1 - kit.ramp(m, 0.75, 1.0))
        o.location = home.lerp(V(DROP_C[dd["g"]]), m)
        o.scale = (s, s, s)
        arrived[dd["g"]] += kit.ramp(m, 0.7, 1.0)
        count[dd["g"]] += 1
    drop_z = []
    for g, (c, o) in enumerate(zip(DROP_C, O["rain"])):
        s = (arrived[g] / max(count[g], 1)) ** (1 / 3.0)
        t0 = T_RAIN + 0.28 * ((g * 3) % 5)
        z0, z1 = c[2], 0.03 + 0.14
        fall = min(max((t - t0) / 0.55, 0.0), 1.0)
        z = kit.lerp(z0, z1, fall * fall) + 0.03 * math.sin(t * 3 + g) * (1 - fall)
        splash = kit.ramp(t, t0 + 0.55, t0 + 0.80)
        o.location = (c[0], c[1], kit.lerp(z, 0.07, splash))
        o.scale = (s * (1 + 1.2 * splash) * (1 - splash ** 3), s * (1 + 1.2 * splash) * (1 - splash ** 3),
                   s * (1.2 + 0.25 * fall) * (1 - 0.8 * splash) * (1 - splash ** 3))
        drop_z.append(z)
    air = kit.ramp(t, T_AIR, T_AIR + 0.4) * (1 - kit.ramp(t, T_MERGE1 - 0.3, T_MERGE1 + 0.3))
    for j, a in enumerate(O["arrows"]):
        ph = ((t - T_AIR) * 0.55 + j * 0.37) % 1.0
        s = 1.5 * air * math.sin(math.pi * ph) ** 0.6 if air > 0 else 0.0
        a.location = (0.0 + 0.62 * j, YF + 0.32, 0.25 + 1.75 * ph)
        a.scale = (s, s, s)
    # the subject: looks up at the cloud, watches the droplets, then the pans
    yaw = track([(0, 0.0), (7.6, 0.0), (8.8, 0.75), (20.9, 0.75), (21.9, -0.55), (24.2, -0.55), (25.0, 0.8),
                 (T_LIFT, 0.8), (T_LIFT + 0.9, -0.5), (T_LIFT + 2.2, 0.0)], t)
    look = track([(0, -0.42), (7.6, -0.42), (8.8, -0.05), (16.0, -0.05), (17.4, -0.22), (19.4, -0.22), (20.2, 0.12),
                  (21.0, 0.12), (21.9, -0.40), (T_LIFT + 1.2, -0.40), (T_LIFT + 2.2, -0.50)], t)
    joy = kit.ramp(t, T_BAL + 0.1, T_BAL + 0.3) * (1 - kit.ramp(t, T_BAL + 1.5, T_BAL + 1.7))
    hop = 0.22 * abs(math.sin((t - T_BAL) * 2 * math.pi * 1.4)) * joy
    flinch = 0.07 * math.exp(-5 * max(t - T_RAIN - 0.55, 0)) * (t > T_RAIN + 0.55)
    kit.pose_person(you, (YOU[0], YOU[1], 0.03 + hop + flinch), (math.sin(yaw), -math.cos(yaw)), False, t, 1.0,
                    tilt=(look * 0.25, 0.0))
    you["parts"]["head"].rotation_euler.x = look
    # camera: under the cloud, in for the droplets, then one pull-out to the whole balance
    k_hook = 1 - kit.ramp(t, T_PULL0, T_PULL1)
    k_zoom = kit.ramp(t, T_ZOOM0, T_ZOOM1) * k_hook
    tgt, h = CAM["wide"][0], math.log(CAM["wide"][1])
    tgt, h = tgt.lerp(CAM["hook"][0], k_hook), kit.lerp(h, math.log(CAM["hook"][1]), k_hook)
    tgt, h = tgt.lerp(CAM["zoom"][0], k_zoom), kit.lerp(h, math.log(CAM["zoom"][1]), k_zoom)
    fy = kit.lerp(-0.3, YF, k_hook)
    kit.aim(M, tgt, az=-90, el=6, dist=40.0, lens=40.0 * 36.0 / math.exp(h), focus=(tgt.x, fy, tgt.z))
    # numbers for the overlay
    n = sum(1 for tl in TL if t >= tl)
    vol = 10 ** (9 * kit.ramp(t, 4.6, 7.0) ** 0.8)
    mm = 0.02 * 100 ** kit.ramp(t, T_MERGE0 + 0.1, T_MERGE1 + 0.2)
    e0 = O["elephants"][0].location
    stack_top = pan_top[1].z + PZ * ((n + 9) // 10)
    return {"pts": {"you": (YOU[0], YOU[1], 2.12 + hop), "ele": (e0.x, e0.y, e0.z + 0.47 * ES * O["elephants"][0].scale.z),
                    "cloud": (cb.x, cb.y, cb.z + 0.95), "ctop": (cb.x - 0.3, cb.y, cb.z + CLOUD_H),
                    "bw0": (cb.x - 1.78, cb.y - 0.6, cb.z + 0.34), "bw1": (cb.x + 1.78, cb.y - 0.6, cb.z + 0.34),
                    "bh0": (cb.x - 2.02, cb.y, cb.z + 0.02), "bh1": (cb.x - 2.02, cb.y, cb.z + CLOUD_H),
                    "drops": (0.75, YF, 2.05 + sink), "rain": (DROP_C[2][0], YF, drop_z[2]),
                    "air": (0.62, YF, 0.45), "panR": tuple(pan_top[1]), "panL": tuple(pan_top[0]),
                    "stack": (pan_top[1].x, YS, stack_top)},
            "n": n, "vol": round(vol, 1), "mm": round(mm, 4), "theta": round(math.degrees(th), 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)
