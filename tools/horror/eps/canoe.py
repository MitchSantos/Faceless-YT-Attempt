"""Nightmare Minutes EP41, decision: Eight Men Got Into the Canoe. I Count Nine (the chasse-galerie of Quebec). No gore, nobody is hurt on screen.
Folklore (docs/horror/SLATE.md, story 41): lumberjacks far from home on New Year's Eve make a deal for a canoe that flies; they may not swear or say a holy
name, they may not touch the cross of a church, and they have to be back before six. In one version the other party steers, and tries to break the rules.
The counting, the man in the red hat and who is telling this are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

STERN, WX = -3.62, 300.0                                        # as in canot.py
EYE = (0.0, STERN + 0.10, 1.90)
VILLAGE, CAMP = (0.0, 260.0), (0.0, -300.0)


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at. A number in cut is the roll."""
    d = [b - a for a, b in zip(p, q)]
    r = next((c for c in cut if not isinstance(c, str)), 0)
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), r, ln, *[c for c in cut if isinstance(c, str)])


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            return p + (q - p) * ease(t, a, b)
    return keys[-1][1]


SHOTS = (("0", "a2-0.30", "hook"), ("a2-0.30", "a3-0.30", "camp"), ("a3-0.30", "v1-0.30", "rise"), ("v1-0.30", "a4-0.30", "rules"), ("a4-0.30", "a5-0.30", "dance"), ("a5-0.30", "v2-0.30", "count0"), ("v2-0.30", "a6-0.25", "nine"),
         ("a6-0.25", "w1-0.10", "ask1"), ("w1-0.10", "rule-0.20", "push"), ("rule-0.20", "rw1", "turn1"),
         ("rw1", "b1-0.10", "ask1"), ("b1-0.10", "b2-0.25", "lean"), ("b2-0.25", "still-0.25", "wake"), ("still-0.25", "b3-0.30", "backs"), ("b3-0.30", "w2-0.10", "red"),
         ("w2-0.10", "neph-0.25", "throw"), ("neph-0.25", "rw2", "turn2"),
         ("rw2", "d1-0.10", "red"), ("d1-0.10", "d2-0.30", "tally"), ("d2-0.30", "d3-0.30", "me"), ("d3-0.30", "none-0.25", "white"), ("none-0.25", "d4-0.30", "black"), ("d4-0.30", "end+9", "home"))
AIR = ("hook", "rise", "rules", "count0", "nine", "ask1", "push", "turn1", "lean", "wake", "backs", "red", "throw", "turn2", "tally", "me", "white", "black", "home")
MOONL, WARM, BLUE = (0.60, 0.76, 1.0), (1.0, 0.66, 0.34), (0.34, 0.50, 0.90)


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import canot as A
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 900
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = A.mats()
    st.boat, st.men, st.gent = A.Canoe(m), [A.Man(m, i) for i in range(8)], A.Gent(m)
    st.land, st.pane, st.snow, st.stars, st.moon, st.num = A.Land(m), A.Pane(m), A.Snow(), A.stars(), A.Moon(m), A.Count(m)
    st.lantern = A.TI.Lantern(m, sc)
    st.W = BI.words(EP["slug"], ("v1", "v2"))
    st.near = A.cross(m, None, (0, 0, -300))                    # the same cross once more, for close by
    st.pad = A.Paddle(m, "my_pad", 2.35, True)
    st.hand = {k: A.myhand("me" + k, m, s) for k, s in (("l", -1), ("r", 1))}
    st.breath, st.steam = A.E.Puffs("c_br", 8, True), A.E.Puffs("c_st", 6, True)
    st.smoke = A.E.Puffs("c_smk", 7, True)
    st.halo, st.glow = A.HU.halo("c_lh", (1.0, 0.62, 0.28)), A.HU.halo("c_wh", (1.0, 0.60, 0.26))
    st.area = [A.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 32
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def over(t, w, T, t0):
    """Where the canoe is above the land: x, y, height, heading (radians)."""
    if w == "hook":
        return 34.0, -120 + 11 * t, 46.0, 0.0
    if w in ("rules", "count0", "nine"):
        return 24.0, 40 + 11 * (t - t0), 44.0, 0.0
    if w == "ask1":
        a, b = T("a6-0.25"), T("c1")
        k = min(1.0, max(0.0, (t - a) / (b - a)))
        return -0.15, VILLAGE[1] - (9.6 + 84 * (1 - k) ** 1.5), 24.45, 0.0
    if w == "push":
        return -60.0, 150 + 4 * (t - t0), 25.0, 0.0             # the near cross plays here, the church is out of the picture
    if w == "lean":
        k = (t - T("b1-0.10")) / (T("by+3.2") - T("b1-0.10"))
        return 2.15 * ease(t, T("b1-0.1"), T("lean+0.4")), VILLAGE[1] - 9.6 + 21 * max(0.0, k) ** 1.4, 24.45, 0.0
    if w == "turn1":
        f = max(0.0, t - T("got1+0.95"))
        return 26.0, -40 + 2.0 * (t - t0), 44.0 - 30 * f * f, 0.0
    if w == "home":
        a = T("steer-0.25")
        g = ease(t, a, T("end-0.6"))
        return CAMP[0] - 42.0, CAMP[1] - 80 + 2.4 * (t - t0), 31.0 + 8 * g, -0.95 * g
    return 24.0, 60 + 11 * (t - t0), 44.0, 0.0


def animate(st, f):
    import bpy
    import canot as A
    import bengal as B
    import birch as BI
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    CM = f["cam"]
    cam = tuple(CM.translation)
    aim = lambda d: V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()    # noqa: E731
    talk = BI.talk(st.W, t) if w in ("rules", "nine") else 0.0
    # ---- night
    front = w in ("me", "rules", "count0", "nine")
    st.sky((0.070, 0.112, 0.215), (0.012, 0.022, 0.062), 1.0)
    BI.mist((0.056, 0.092, 0.180))
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 3.4, MOONL, 0.02
    st.sun.matrix_world = aim((0.55, 0.62, -0.56) if w == "dance" else (-MOON[0], -MOON[1], -MOON[2]) if w in ("camp", "rise") else (-0.38, -0.80, -0.46))
    st.sc.view_settings.exposure = 0.55
    st.cam_o.data.dof.aperture_fstop = 5.6
    for a in st.area:
        a.data.energy = 0.0
    st.moon.set(cam, *(((-0.24, 1.0, 0.27),) if w in ("hook", "tally", "backs", "ask1", "lean", "home", "turn1") else (MOON, 0.085) if w in ("camp", "rise") else (None,)))
    st.stars.hide_render = st.stars.hide_viewport = w == "dance"
    st.stars.location = cam
    st.snow.set(t, cam if w not in ("dance",) else cam, (0, -6.5, -1.1) if w not in ("camp", "dance", "rise") else (0.25, 0.1, -0.75))
    # ---- the canoe
    sway = tr((0.02 * S(0.9 * t), 0, 0.035 * S(1.3 * t))) @ rot(0.018 * S(0.8 * t + 1), 4, "Y") @ rot(0.012 * S(1.1 * t), 4, "X")
    G = sway
    if w == "lean":
        k = ease(t, T("lean-0.25"), T("lean+0.30")) * (1 - 0.85 * ease(t, T("b1_e+0.1"), T("b2-0.1")))
        G = sway @ rot(0.50 * k, 4, "Y")
    if w == "home":
        G = sway @ rot(-0.24 * ease(t, T("steer-0.25"), T("steer+0.8")), 4, "Y")
    if w == "turn1":
        fall = max(0.0, t - T("got1+0.95"))
        G = sway @ tr((0, STERN, 1.0)) @ rot(-0.40 * min(1.0, fall * 1.5) ** 1.5, 4, "X") @ tr((0, -STERN, -1.0))    # the bow drops away
    if w == "rise":
        a = T("fly-0.55")
        u = min(1.0, max(0.0, (t - a) / 2.9))
        k = u * u * (3 - 2 * u)
        q = max(0.0, t - a - 1.4)
        p = V3(DOCK) + (V3(PEAK) - V3(DOCK)) * k + V3((0.42 * q * q, 0, -1.6 * S(PI * u) * (1 - u) * u))
        G = tr(p) @ rot(-PI / 2 - 0.25 * (1 - k), 4, "Z") @ rot(0.30 * S(PI * min(1.0, 1.15 * u)) + 0.07 * k, 4, "X") @ rot(0.03 * S(2 * t) * u, 4, "Y")
    if w == "camp":
        G = tr(DOCK) @ rot(-PI / 2 - 0.25, 4, "Z")
    if w == "dance":
        G = tr((WX + 0.5, -3.42, -0.02)) @ rot(PI / 2 + 0.04, 4, "Z")
    st.boat.set(G)
    # ---- the land
    if w in ("camp", "rise"):
        st.land.set(tr((-CAMP[0], -CAMP[1], 0)))
    elif w == "dance":
        st.land.set(None)
    else:
        x, y, h, yaw = over(t, w, T, t0)
        st.land.set(rot(yaw, 4, "Z") @ tr((-x, -y, -h)))
    st.pane.set(w == "dance", t, ease(t, T("kiss-0.2"), T("kiss+0.4")) if w == "dance" else 0.0)
    for i in range(7):
        if w in ("camp", "rise", "home"):
            q = (0.10 * t + i / 7) % 1
            p = V3((3.2 - 2.2, 9.8, 4.6)) + V3((0.5 * q + 0.15 * S(t + i), 0.2 * q, 3.4 * q * (2.2 if w == "home" else 1)))
            if w == "home":
                p = st.land.root.matrix_world @ (p + V3((*CAMP, 0)))
            st.smoke.set(i, tuple(p), cam, (0.22 + 0.75 * q) * (2.4 if w == "home" else 1), 0.34 * S(PI * q), (0.20, 0.25, 0.36), 0.05 * t)
        else:
            st.smoke.set(i, (0, 0, -300), (0, 0, 0), 0.1, 0.0, (1, 1, 1))
    # ---- away with everything that has no part in this shot
    st.gent.away(), st.pad.set(), st.lantern.set(None)
    st.near.location = (0, 0, -300)
    st.halo((0, 0, -300), cam, 1, 0)
    for h in st.hand.values():
        h.place()
    for i in range(8):
        st.breath.set(i, (0, 0, -300), (0, 0, 0), 0.1, 0.0, (1, 1, 1)), st.num.set(i)
    for i in range(6):
        st.steam.set(i, (0, 0, -300), (0, 0, 0), 0.1, 0.0, (1, 1, 1))
    # ---- the crew
    aboard = w not in ("camp", "dance")
    lamp_at = G @ V3((0.0, 3.15, 0.665))
    for i, p in enumerate(st.men):
        if not aboard:
            p.away()
            continue
        if w in ("rules", "count0", "nine") and i in (4, 5):    # the picture is taken from their bench
            p.away()
            continue
        if i == 7:                                              # he makes room for the cook
            p.x = 0.30 if w in ("rules", "count0", "nine") else p.x0
        kw = dict(row=1.0, nod=0.05 + 0.03 * S(t + i), turn=0.05 * S(0.7 * t + 2 * i))
        if w in ("turn1", "turn2"):                             # they have put the paddles down and turned round
            a = t0 + 0.0
            if w == "turn2" and i == 1:
                p.away()
                continue
            kw = dict(aft=True, nod=-0.16 - 0.02 * (3 - p.b), turn=-0.16 * p.side * (0.4 + 0.3 * p.b), look=(0, -0.06, 1.0, 0.0), lean_=0.02)
        if w == "home":
            k = ease(t, T("d5_e+0.05") + 0.12 * ((i * 3) % 8), T("d5_e+0.55") + 0.12 * ((i * 3) % 8))
            kw = dict(row=1.0 - k, nod=0.05 - 0.10 * k, hint=(0.70 - 0.45 * k, 0.45 - 0.20 * k, -0.60 - 0.30 * k), round_=0.88 * p.side * k, turn=(1.42 * p.side) * k + 0.05 * S(0.7 * t + 2 * i) * (1 - k), look=(0.32 * p.side * k, 0, 1.0, 0.0))
        if w == "red" and i == 1:
            k = ease(t, T("never-0.10"), T("never+0.50"))
            kw = dict(row=1.0, nod=0.04, turn=0.62 * k)
        if w == "me":
            kw["look"] = (0, 0, 1.0, 0.25)
        if i == 6 and w in ("rules", "count0", "nine"):
            R3 = G.to_3x3()
            fing = max(ease(t, T(a) - 0.25, T(a) + 0.05) - ease(t, T(a) + 0.65, T(a) + 0.95) for a in ("r1", "r2", "r3")) if w == "rules" else 0.0
            wag = 0.05 * S(9 * t) * fing
            if w == "rules":
                hp = V3((p.x + 0.27 + wag, p.y - 0.30, 0.92 + 0.20 * fing + RISE_COOK))
            else:                                               # he points at one after the other
                n = (t - T("starts")) / 0.36
                j = max(0, math.floor(n))
                hp = V3((p.x + 0.28 + 0.07 * (1 if j % 2 else -1) * (1 if w == "count0" else 0), p.y - 0.36, 1.05 + 0.03 * abs(S(PI * n)) + RISE_COOK))
            h = p.hands[1]
            h.set((0.02, 0.95, 1.0, 1.0), 0.7)
            fw = R3 @ (V3((wag, -0.12, 1.0)) if w == "rules" else V3((0.10, -1.0, 0.10)))
            right = B.grip(G @ hp, fw.normalized(), R3 @ (V3((-0.2, -1.0, 0.0)) if w == "rules" else V3((0.0, -0.1, -1.0))))
            lift = V3((p.x - 0.19, p.y - 0.33, 0.93 + RISE_COOK + 0.02 * S(1.7 * t)))
            Lm = G @ tr(lift - V3((0, 0, 0.325)))
            lamp_at = Lm.translation
            p.hands[0].set((0.95, 1.0, 1.0, 1.0), 0.8)
            left = B.grip(G @ (lift + V3((0.0, 0.085, 0.030))), (R3 @ V3((0.0, -1.0, -0.12))).normalized(), R3 @ V3((0.0, 0.12, -1.0)))
            wide = ease(t, T("v2-0.25"), T("v2+0.1")) if w == "nine" else 0.0
            up = ease(t, T("nine-0.35"), T("nine+0.05")) if w == "nine" else 0.0
            kw = dict(aft=True, hold=(left, right), hint=(0.16, 0.30, -0.95), nod=-0.03 - 0.10 * up + 0.03 * talk, turn=(0.10 * S(1.1 * t) if w == "rules" else 0.10 * (1 if math.floor((t - T("starts")) / 0.36) % 2 else -1) * (1 - wide) if w == "count0" else 0.0),
                      look=(0.0, 0.10 * up, 1.0 + 0.25 * up, 0.15 if w == "rules" else 0.0), lean_=0.06)
        if w == "throw" and i == 1:
            u = max(0.0, t - T("throw+0.10"))
            H0 = G @ tr((0.55, p.y, 0.62)) @ rot(min(2.3, 3.6 * u * u + 0.6 * u), 4, "Y") @ tr((-0.55, -p.y, -0.62))
            if u > 0.62:
                q = u - 0.62
                H0 = tr((0.9 * q + 0.2, -3.0 * q, -0.4 * q - 4.9 * q * q)) @ H0 @ tr((p.x, p.y, 0.8)) @ rot(2.2 * q, 4, "X") @ tr((-p.x, -p.y, -0.8))
            p.sit(H0, t, row=0.0, nod=-0.1, hold=(("swing", 0.5), ("swing", 0.6)))
            if u > 0:
                p.lap.matrix_world = A.FAR if u > 0.35 else p.lap.matrix_world
            continue
        p.sit(G, t, w=2.6 if w in ("ask1", "home") else 2.2, **kw)
        if w == "nine" and i == 6 or w == "rules" and i == 6:
            p.look(0.0, 0.10 * (ease(t, T("nine-0.35"), T("nine+0.05")) if w == "nine" else 0), 1.0, 0.0, 0.8 * talk)
    bpy.context.view_layer.update()                             # so that the heads are where they are now
    if aboard and w not in ("throw", "rise"):                          # warm breath in the cold: eight little clouds
        for i, p in enumerate(st.men):
            if w == "turn2" and i == 1 or w in ("rules", "count0", "nine") and i in (4, 5):
                continue
            q = ((t * 0.42 + i * 0.37) % 1.0) / 0.55
            if q < 1:
                fw = (p.head.matrix_world.to_3x3() @ V3((0, -1, 0))).normalized()
                at = p.mouth() + fw * (0.04 + 0.26 * q) + V3((0, -0.35 * q, 0.06 * q))
                st.breath.set(i, tuple(at), cam, 0.05 + 0.13 * q, 0.42 * S(PI * min(1, q)) * (0.45 if w in ("rules", "nine", "count0") else 1), (0.42, 0.50, 0.66), 0.3 * t)
    # ---- the lantern
    if w not in ("dance", "camp"):
        st.lantern.set(tr(lamp_at) @ G.to_3x3().to_4x4(), 6.0 if w in ("rules", "count0", "nine", "me") else 26.0, t)
        st.halo(tuple(lamp_at + V3((0, 0, 0.11))), cam, 0.55, 0.16)
    # ---- me: gloves, a black sleeve, the long paddle
    if w in ("rise", "me", "wake"):
        st.gent.stand(G, t, nod=0.10 if w == "me" else 0.0, drop=0.42 if w == "rise" else 0.0)
        st.gent.look(0, 0, 1.0, 0.55)
    def mine(at, d, k1=0.10, k2=0.62):
        """Both hands on the long paddle, as I see them."""
        R3 = G.to_3x3()
        P, d_ = G @ V3(at), (R3 @ V3(d)).normalized()
        st.pad.set(P, d_, R3 @ V3((0.8, 0.5, 0)))
        for k, s, q in (("l", -1, k1), ("r", 1, k2)):
            h = st.hand[k]
            h.set((1.02, 1.05, 1.08, 1.12), 0.85)
            fw = (R3 @ V3((-0.22 * s, 0.86, 0.10))).normalized()
            pn = (R3 @ V3((-s * 0.80, 0.05, -0.45))).normalized()
            h.place(B.grip(P + d_ * q - fw * 0.074 - pn * 0.030, fw, pn))
    if w in ("hook", "ask1", "backs", "tally", "home", "lean"):
        k = ease(t, T("steer-0.30"), T("steer+0.55")) if w == "home" else 0.0
        mine((0.28 - 0.06 * k, STERN + 0.56, 1.36), (0.56 + 0.12 * k, -0.04, -0.82), 0.06, 0.46)
    if w == "push":
        hit = T("push+0.55")
        y = 0.62 - 0.55 * ease(t, t0, hit) + (0.0 if t < hit else -0.0)
        st.near.location = (1.42, STERN + 1.55 + y, 0.62)
        st.near.rotation_euler.z = 0.55
        g = ease(t, t0 + 0.10, hit)
        tip = V3((0.88, STERN + 1.27, 2.01)) * g + V3((0.80, STERN + 1.15, 0.95)) * (1 - g)
        A0 = V3((0.10, STERN + 0.18, 1.28))
        d = (tip - A0).normalized()
        st.pad.set(G @ (tip - d * 2.35), G.to_3x3() @ d, G.to_3x3() @ V3((0.6, -0.6, 0.6)))
        for k, s, q in (("r", 1, 1.62), ("l", -1, 1.02)):
            h = st.hand[k]
            h.set((1.02, 1.05, 1.08, 1.12), 0.85)
            at = G @ (tip - d * (2.35 - q))
            fw = V3((-0.35 * s, 0.55, 0.62)).normalized()
            pn = V3((-s * 0.75, 0.20, -0.45)).normalized()
            h.place(B.grip(at - fw * 0.074 - pn * 0.030, fw, pn))
        for i in range(4):
            q = (t - hit - 0.05 * i) / 0.9
            if 0 < q < 1:
                st.steam.set(i, tuple(tip + V3((0.04 * i - 0.06, 0, 0.05 + 0.35 * q))), cam, 0.06 + 0.22 * q, 0.5 * S(PI * q), (0.95, 0.50, 0.22), t)
    if w == "throw":
        g = ease(t, t0 + 0.05, T("throw+0.10")) * (1 - ease(t, T("throw+0.40"), T("throw+0.95")))
        for k, s in (("l", -1), ("r", 1)):
            h = st.hand[k]
            h.set((0.18, 0.12, 0.14, 0.22), 0.25)
            back = ease(t, T("throw+0.40"), T("throw+0.95"))
            at = V3((0.26 + 0.10 * s + 0.12 * g, -2.42 + 0.26 * g - 1.3 * back, 0.84 - 0.12 * (1 - g) + 0.14 * back))
            h.place(B.grip(G @ at, V3((0.10 - 0.06 * s, 0.80, 0.62)).normalized(), V3((0.05, 0.62, -0.78)).normalized()))
    if w == "black":                                            # not one flake: they melt before they land
        A0 = (0.16, STERN + 0.62, 1.10)
        mine(A0, (0.55, 0.05, -0.62), 0.07, 0.40)
        for i in range(6):
            q = (t * 0.8 + i / 6) % 1
            j = math.floor(t * 0.8 + i / 6) + i * 3
            p = V3((0.10 + 0.34 * ((j * 0.37) % 1), STERN + 0.36 + 0.34 * ((j * 0.61) % 1), 1.10 + 0.20 * q))
            st.steam.set(i, tuple(G @ p), cam, 0.025 + 0.055 * q, 0.34 * S(PI * q), (0.55, 0.62, 0.76), 0.3 * t)
    if w == "dance":
        h = st.hand["r"]
        q = [0.30 + 0.16 * max(0.0, S(7.5 * t - 0.75 * k)) * (1 if t > T("wait-0.4") else 0.3) for k in range(4)]
        h.set(tuple(q), 0.35)
        h.place(B.grip(V3((WX + 0.24, -4.36, 0.715)), V3((-0.40, 0.86, 0.02)), V3((0.0, 0.0, -1.0))))
    if w == "home":                                             # a warm window, far down
        st.glow(tuple(st.land.root.matrix_world @ V3((CAMP[0] + 5.2, CAMP[1] + 5.4, 1.4))), cam, 8.0, 0.55)
    else:
        st.glow((0, 0, -300), cam, 1, 0)
    # ---- the numbers
    if w == "tally":
        for k, i in enumerate((0, 1, 2, 3, 4, 5, 6, 7)):
            a = T(f"n{k + 1}")
            if t > a - 0.06:
                p = st.men[i].head.matrix_world @ (st.men[i].hc + V3((0, 0, 0.29)))
                d = (p - V3(cam)).length
                q = min(1.0, (t - a + 0.06) / 0.12)
                st.num.set(k, tuple(p), cam, 0.125 * d ** 0.80 * (1.35 - 0.35 * q) * q ** 0.5)
    # ---- light
    if w in ("hook", "ask1", "backs", "tally", "home", "lean", "red", "throw"):
        fill(st, 0, (-1.6, STERN - 1.2, 3.4), (0, 0, 0.9), 1.6, 95, BLUE), fill(st, 1, (1.5, -2.4, 2.6), (0.1, -0.4, 1.0), 0.9, 20, MOONL)
    if w in ("turn1", "turn2"):
        fill(st, 0, (0.7, STERN - 0.3, 2.5), (0, -0.4, 1.0), 0.8, 70, MOONL)
    if w in ("rules", "count0", "nine"):
        fill(st, 0, (-0.55, 1.15, 1.35), (-0.22, 2.1, 1.22), 0.3, 7.5, WARM), fill(st, 1, (0.9, 0.9, 1.9), (-0.2, 2.1, 1.2), 0.6, 11.0, MOONL)
    if w == "me":
        fill(st, 0, (0.8, 5.0, 2.4), (0, -1.0, 1.0), 1.2, 55, MOONL), fill(st, 1, (-0.5, STERN + 0.8, 1.6), (0, STERN, 1.70), 0.4, 3.0, MOONL)
    if w == "white":
        fill(st, 0, (-1.8, -2.2, 2.6), (0, -0.9, 1.0), 1.0, 60, MOONL)
    if w == "black":
        fill(st, 0, (-0.7, STERN + 0.4, 2.3), (0.3, STERN + 0.6, 1.0), 0.5, 26, MOONL)
    if w == "push":
        fill(st, 0, (0.2, STERN + 0.4, 2.7), (1.3, STERN + 1.6, 1.9), 0.6, 34, MOONL)
    if w == "wake":
        fill(st, 0, (2.6, STERN - 2.6, 2.0), (0.2, STERN, 0.8), 1.0, 120, MOONL)
    if w == "camp":
        fill(st, 0, (3.2 + 2.0, 5.4, 1.5), (4.6, 0.0, 0.0), 1.0, 60, WARM), fill(st, 1, (-9, -12, 7), (0, 6, 1.2), 5.0, 1500, BLUE)
    if w == "rise":
        fill(st, 0, (3.2 + 2.0, 5.4, 1.5), (4.6, 0.0, 0.0), 1.0, 60, WARM), fill(st, 1, (-9, -12, 7), (0, 6, 1.2), 5.0, 1200, BLUE)
    if w == "dance":
        fill(st, 0, (WX, -0.20, 1.7), (WX, -3.4, 0.4), 1.2, 34, WARM), fill(st, 1, (WX - 2.8, -5.4, 3.6), (WX, -1.0, 1.3), 1.6, 90, BLUE), fill(st, 2, (WX - 0.5, -3.7, 1.5), (WX + 0.25, -4.3, 0.7), 0.4, 5.0, WARM)


RISE_COOK = 0.10
DOCK, PEAK, WATCH, MOON = (-3.0, 3.4, 0.10), (-0.1, 7.4, 11.6), (-2.0, -10.5, 1.5), (0.16, 1.0, 0.62)    # on the snow, before the moon, where I film from, where the moon is
FOCUS = dict(hook=(0, -0.5, 1.1), camp=(2.5, 6.4, 1.5), rise=(-0.5, 7.0, 6.0), rules=(-0.24, 2.05, 1.25), dance=(WX, 0, 1.6), count0=(-0.24, 2.05, 1.25), nine=(-0.24, 2.05, 1.25), ask1=(0, 4.5, 1.9), push=(1.1, STERN + 1.5, 1.95), turn1=(0, -0.8, 1.1), lean=(-1.0, 1.0, 1.9),
             wake=(0.4, STERN - 0.4, 0.4), backs=(0, -0.5, 1.1), red=(0.3, -1.9, 1.1), throw=(0.5, -1.9, 0.9), turn2=(0, -0.8, 1.1), tally=(0, 0.4, 1.1), me=None, white=(-0.2, -0.6, 1.2), black=(0.25, STERN + 0.6, 1.0), home=(0, 1.0, 1.1))


def focus(st, f):
    from mathutils import Vector as V3
    T, t = st.T, f["t"]
    w, _, _ = shot(T, t)
    p = FOCUS[w]
    if w == "me":
        k = ease(t, T("d2-0.05"), T("d2+0.45"))
        p = (0, 0.8 * (1 - k) + STERN * k, 1.3 + 0.3 * k)
    return max(0.12, -(f["cam"].inverted() @ V3(p)).z)


def movers(st):
    import canot as A
    mesh = lambda *r: [o for q in r for o in A.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    d = {f"man{i}": [o for o in p.parts() if not o.name.startswith("w_lap")] for i, p in enumerate(st.men)}
    d.update({f"pad{i}": mesh(p.pad.root) for i, p in enumerate(st.men)})
    d.update(gent=st.gent.parts(), handl=mesh(st.hand["l"].root), handr=mesh(st.hand["r"].root), mypad=mesh(st.pad.root), cross=mesh(st.near), lantern=mesh(st.lantern.root))
    return d, ("c_lap", "c_br", "c_st", "c_smk", "c_flake", "c_ground", "c_moon", "c_n", "w_lap", "p_ground", "c_drift", "c_bench", "c_deck")


POV = [look(EYE, (0.0, 3.6, 0.95), 29), look((0.0, STERN + 0.22, 1.90), (0.0, 3.6, 0.97), 30)]
ASK1 = [look(EYE, (0.0, 6.0, 1.62), 31), look((0.0, STERN + 0.16, 1.90), (0.0, 6.0, 1.66), 34)]
ASK2 = [look((0.02, STERN + 0.22, 1.74), (0.26, -1.9, 1.16), 33), look((0.04, STERN + 0.34, 1.70), (0.28, -1.9, 1.14), 36)]
CAMERA = [
    ("0.0", *POV[0]), ("a2-0.30", *POV[1]),
    ("a2-0.30", *look((-6.4, -10.4, 1.75), (0.0, 7.0, 3.0), 25, "cut")), ("a3-0.30", *look((-4.6, -9.6, 1.65), (0.4, 7.0, 3.0), 26)),
    ("a3-0.30", *look(WATCH, (-1.5, 6.0, 3.3), 22, "cut")), ("fly-0.35", *look(WATCH, (-1.5, 6.0, 3.6), 22)), ("fly+2.10", *look(WATCH, (1.3, 6.0, 9.6), 24)), ("v1-0.30", *look(WATCH, (1.4, 6.0, 9.9), 25)),
    ("v1-0.30", *look((0.16, 1.02, 1.36), (-0.22, 2.1, 1.20), 25, "cut")), ("a4-0.30", *look((0.12, 1.10, 1.36), (-0.22, 2.1, 1.22), 28)),
    ("a4-0.30", *look((WX + 0.06, -5.78, 1.42), (WX + 0.04, 0, 1.14), 27, "cut")), ("a5-0.30", *look((WX + 0.08, -5.62, 1.42), (WX + 0.06, 0, 1.14), 28)),
    ("a5-0.30", *look((0.10, 0.92, 1.40), (-0.20, 2.1, 1.20), 25, "cut")), ("v2-0.30", *look((0.08, 0.98, 1.40), (-0.21, 2.1, 1.21), 26)),
    ("v2-0.30", *look((-0.06, 1.12, 1.36), (-0.23, 2.1, 1.25), 34, "cut")), ("a6-0.25", *look((-0.08, 1.22, 1.36), (-0.23, 2.1, 1.26), 38)),
    ("a6-0.25", *look(EYE, (0.0, 6.0, 1.45), 28, "cut")), ("c1-0.35", *ASK1[0]), ("c1_e", *ASK1[1]),
    ("w1-0.10", *look((0.02, STERN + 0.02, 1.92), (1.16, STERN + 1.56, 1.84), 26, "cut")), ("rule-0.20", *look((0.06, STERN + 0.10, 1.92), (1.16, STERN + 1.56, 1.88), 28)),
    ("rule-0.20", *look((0.0, STERN + 0.05, 1.88), (0.0, 1.0, 1.06), 29, "cut")), ("got1+0.95", *look((0.0, STERN + 0.18, 1.86), (0.0, 1.0, 1.06), 31)), ("rw1", *look((0.0, STERN + 0.24, 1.86), (0.0, 1.0, -0.30), 30)),
    ("rw1", *ASK1[1], "cut"), ("b1-0.10", *ASK1[1]),
    ("b1-0.10", *ASK1[1]), ("lean+0.35", *look((0.30, STERN + 0.20, 1.80), (0.0, 6.0, 1.55), 27, 20)), ("by+0.55", *look((0.34, STERN + 0.22, 1.80), (-0.9, 5.0, 1.75), 26, 22)), ("b2-0.25", *look((0.05, STERN + 0.20, 1.88), (0.0, 6.0, 1.4), 27, 4)),
    ("b2-0.25", *look((2.9, STERN - 2.1, -0.10), (0.86, STERN + 0.35, -0.20), 40, "cut")), ("still-0.25", *look((2.7, STERN - 1.9, -0.10), (0.86, STERN + 0.32, -0.16), 42)),
    ("still-0.25", *POV[0], "cut"), ("b3-0.30", *look((0.0, STERN + 0.30, 1.88), (0.06, 3.0, 0.97), 33)),
    ("b3-0.30", *look((0.0, STERN + 0.10, 1.80), (0.22, -1.9, 1.18), 31, "cut")), ("c2-0.35", *ASK2[0]), ("c2_e", *ASK2[1]),
    ("w2-0.10", *look((0.0, STERN + 0.42, 1.78), (0.34, -1.9, 0.98), 25, "cut")), ("throw+0.50", *look((0.10, STERN + 0.60, 1.80), (0.80, -1.9, 0.75), 25)), ("neph-0.25", *look((0.42, STERN + 0.95, 1.80), (2.6, -2.2, -6.0), 24)),
    ("neph-0.25", *look((0.0, STERN + 0.05, 1.88), (0.0, 1.0, 1.06), 29, "cut")), ("got2+0.40", *look((0.0, STERN + 0.12, 1.87), (0.0, 1.0, 1.08), 31)), ("rw2", *look((0.0, STERN + 0.42, 1.84), (0.0, 1.0, 1.10), 36)),
    ("rw2", *ASK2[1], "cut"), ("d1-0.10", *look((0.0, STERN + 0.20, 1.86), (0.1, 0.0, 1.04), 30)),
    ("d1-0.10", *look((0.0, STERN + 0.05, 1.96), (0.0, 1.6, 0.98), 29, "cut")), ("d2-0.30", *look((0.0, STERN + 0.62, 2.08), (0.0, 2.2, 1.02), 35)),
    ("d2-0.30", *look((0.10, 4.55, 1.86), (0.0, -0.8, 1.22), 26, "cut")), ("d2+0.05", *look((0.10, 4.50, 1.86), (0.0, -0.9, 1.24), 26)), ("d2+0.75", *look((0.06, 4.30, 1.92), (0.0, STERN, 1.62), 92)), ("d3-0.30", *look((0.05, 4.26, 1.92), (0.0, STERN, 1.66), 112)),
    ("d3-0.30", *look((-1.55, -2.55, 1.86), (0.05, -0.55, 1.06), 33, "cut")), ("none-0.25", *look((-1.55, -1.35, 1.86), (0.05, 0.60, 1.10), 33)),
    ("none-0.25", *look((0.0, STERN + 0.04, 1.80), (0.26, STERN + 0.62, 0.98), 33, "cut")), ("d4-0.30", *look((0.02, STERN + 0.10, 1.76), (0.27, STERN + 0.62, 0.98), 36)),
    ("d4-0.30", *look((0.12, STERN + 0.10, 1.96), (3.45, 6.0, -0.60), 29, "cut")), ("steer-0.25", *look((0.10, STERN + 0.16, 1.95), (3.95, 6.0, -0.75), 30)), ("steer+1.50", *look((0.02, STERN + 0.18, 1.92), (0.5, 6.0, 0.90), 30)), ("end+0.1", *look((0.0, STERN + 0.22, 1.90), (0.0, 6.0, 0.95), 30, -6)),
]

EP = dict(
    slug="canoe", look="galerie", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    black=[("got1+1.60", "rw1"), ("got2+1.60", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.75", "rw2")],
    choices=[dict(id="c1", title="A CROSS, DEAD AHEAD", a="PUSH OFF WITH THE PADDLE", b="LEAN, ALL TOGETHER", wrong="a", rewind="rw1", again="b1-0.15"),
             dict(id="c2", title="WHO IS NUMBER NINE?", a="COUNT AGAIN", b="THROW HIM OUT", wrong="b", rewind="rw2", again="d1-0.15")],
    pairs=[("man0", "man1"), ("man2", "man3"), ("man4", "man5"), ("man6", "man7"), ("gent", "man0"), ("gent", "man1"), ("pad0", "man2"), ("pad1", "man3"), ("pad2", "man4"), ("pad3", "man5"), ("pad4", "man6"), ("pad5", "man7"), ("pad0", "man0"), ("pad1", "man1"), ("handl", "man1"), ("handr", "man1"), ("mypad", "man1"), ("mypad", "man0"), ("handr", "mypad"), ("cross", "pad0"), ("cross", "pad2"), ("lantern", "man6")], sheets=((), (0, 0, 0)), trunks=(),
    mix=[
        ("arctic_wind", "0", "a2-0.30", 0.22, dict(fade=0.05, fadein=0.02)), ("air_row", "0", "a2-0.30", 0.30, dict(fade=0.05, fadein=0.02)),
        ("snow_night", "a2-0.30", "v1-0.30", 0.26, dict(fade=0.05, fadein=0.04)), ("trunk_creak", "fly-0.75", "fly+2.0", 0.44, dict(loop=False, fade=0.4, fadein=0.02)),
        ("curtain_wind", "fly-0.45", "v1-0.28", 0.40, dict(loop=False, fade=0.1, fadein=0.5)), ("air_row", "fly-0.20", "v1-0.28", 0.26, dict(fade=0.1, fadein=0.4)),
        ("arctic_wind", "v1-0.30", "a4-0.30", 0.14, dict(fade=0.05, fadein=0.05)), ("air_row", "v1-0.30", "a4-0.30", 0.13, dict(fade=0.05, fadein=0.05)),
        ("reel_far", "a4-0.30", "a5-0.30", 0.46, dict(loop=False, fade=0.05, fadein=0.03)), ("snow_night", "a4-0.30", "a5-0.30", 0.14, dict(fade=0.05, fadein=0.04)),
        ("arctic_wind", "a5-0.30", "a6-0.25", 0.14, dict(fade=0.05, fadein=0.05)), ("air_row", "a5-0.30", "v2-0.05", 0.15, dict(fade=0.3, fadein=0.05)),
        ("arctic_wind", "a6-0.25", "w1-0.10", 0.24, dict(fade=0.05, fadein=0.05)), ("air_row", "a6-0.25", "c1", 0.24, dict(fade=0.1, fadein=0.05)), ("church_bell", "steep-0.05", "c1+4.6", 0.52, dict(loop=False, fade=0.8, fadein=0.004)),
        ("arctic_wind", "w1-0.10", "got1", 0.18, dict(fade=0.1, fadein=0.05)), ("iron_touch", "push+0.52", "got1+0.9", 0.75, dict(loop=False, fade=0.3, fadein=0.002)), ("bow_drops", "got1+0.90", "got1+1.62", 0.80, dict(loop=False, fade=0.02, fadein=0.05, start=1.1)),
        ("arctic_wind", "rw1", "b2-0.25", 0.24, dict(fade=0.05, fadein=0.05)), ("trunk_creak", "lean-0.30", "by+1.6", 0.52, dict(loop=False, fade=0.4, fadein=0.02)), ("bow_drops", "by-0.30", "by+2.0", 0.34, dict(loop=False, fade=0.5, fadein=0.2)), ("iron_touch", "by+0.75", "b2", 0.10, dict(loop=False, fade=0.4, fadein=0.02)),
        ("arctic_wind", "b2-0.25", "w2-0.10", 0.17, dict(fade=0.1, fadein=0.05)), ("air_row", "b2-0.25", "c2", 0.22, dict(fade=0.1, fadein=0.05)),
        ("wool_coat", "throw-0.05", "neph", 0.62, dict(loop=False, fade=0.2, fadein=0.005)), ("bow_drops", "throw+0.45", "neph-0.02", 0.34, dict(loop=False, fade=0.2, fadein=0.1, start=0.8)), ("arctic_wind", "w2-0.10", "got2+1.62", 0.12, dict(fade=0.05, fadein=0.05)),
        ("arctic_wind", "rw2", "d2-0.10", 0.14, dict(fade=0.08, fadein=0.05)), ("air_row", "rw2", "d2-0.12", 0.15, dict(fade=0.06, fadein=0.05)),
        ("arctic_wind", "d2-0.05", "d4-0.30", 0.09, dict(fade=0.1, fadein=0.2)), ("flakes_melt", "none-0.25", "d4-0.10", 0.40, dict(loop=False, fade=0.3, fadein=0.05)),
        ("arctic_wind", "d4-0.30", "end", 0.22, dict(fade=0.05, fadein=0.10)), ("air_row", "d4-0.30", "d5_e+0.45", 0.20, dict(fade=0.4, fadein=0.10)), ("trunk_creak", "steer-0.35", "d5_e+1.5", 0.48, dict(loop=False, fade=0.5, fadein=0.02)),
    ],
    sound=dict(drone=[(0, 0.50), ("a2", 0.26), ("a3", 0.40), ("a4", 0.24), ("a5", 0.44), ("nine", 0.66), ("c1", 0.72), ("got1", 0.85), ("b1", 0.62), ("b2", 0.54), ("c2", 0.66), ("got2", 0.85), ("d1", 0.50), ("d2", 0.80), ("d3", 0.56), ("d4", 0.40), ("steer", 0.66), ("end", 0.70)],
               booms=[("got1-0.04", 0.9), ("got2-0.04", 0.9), ("d2-0.05", 0.9)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[]),
    say=[
        dict(id="a1", text="Eight men got into this canoe. ... I count nine.", pre=0.40, post=0.75, marks={"count": "I"}),
        dict(id="a2", text="New Year's Eve, deep in the woods of Quebec. The men miss home.", post=0.55, marks={"miss": "The"}),
        dict(id="a3", text="So they make a deal. One night, in a canoe that flies.", post=0.95, marks={"fly": "One"}),
        dict(id="v1", text="Three rules, boys. Nobody swears. Nobody touches a church cross. And we're back by six. ... Or he keeps us.", voice="cook", post=0.6, marks={"r1": "Nobody", "r2": "Nobody@2", "r3": "And", "keeps": "Or"}),
        dict(id="a4", text="One dance. One kiss. ... I wait with the canoe.", post=0.6, marks={"kiss": "One@2", "wait": "I"}),
        dict(id="a5", text="At four, they climb back in. And the cook starts to count.", post=0.75, marks={"starts": "starts"}),
        dict(id="v2", text="Hold on. ... There's nine of us.", voice="cook", post=0.75, marks={"nine": "There's"}),
        dict(id="a6", text="And then somebody screams. A steeple. Dead ahead.", post=0.5, marks={"steep": "A"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="So I push us off. ... And there goes rule number two.", pre=0.1, post=0.45, marks={"push": "push", "rule": "And"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="So everybody leans. And the cross goes by, this close.", pre=1.7, post=0.65, marks={"lean": "leans", "by": "And"}),
        dict(id="b2", text="But somebody steered straight at it. ... And he's still in here.", post=0.65, marks={"still": "And"}),
        dict(id="b3", text="And the man in the red hat? ... I've never seen him before.", post=0.5, marks={"never": "I've"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="So I throw him out. ... And the cook says, that was my nephew.", pre=0.1, post=0.35, marks={"throw": "throw", "neph": "And"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="So I count again. One. Two. ... Three. Four. ... Five. Six. ... Seven. Eight.", pre=1.7, post=0.65, marks={"n1": "One", "n2": "Two", "n3": "Three", "n4": "Four", "n5": "Five", "n6": "Six", "n7": "Seven", "n8": "Eight"}),
        dict(id="d2", text="And me.", post=1.35),
        dict(id="d3", text="There's snow on every one of them. ... There's none on me.", post=0.95, marks={"none": "There's@2"}),
        dict(id="d4", text="Ten minutes to six. I can see the camp.", post=0.6, marks={"camp_": "I"}),
        dict(id="d5", text="But the man in the back does the steering.", post=2.6, marks={"steer": "does"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
