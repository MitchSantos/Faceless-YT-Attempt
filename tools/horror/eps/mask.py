"""Nightmare Minutes EP27: Both Answers Are Wrong. Decision video, no gore.
Folklore (docs/horror/SLATE.md, story 27): Kuchisake-onna, the woman behind the mask, Japan, the panic of 1979. She asks "Am I pretty?"; an answer like
"so-so" confuses her. The corner mirror, the walk, the kitchen and the coat are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

import math  # noqa: E402
import random  # noqa: E402


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if d[1] < 0 and y < 0 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def marks():
    import json
    return json.loads((HERE.parents[1] / "assets/horror/mask_vo.json").read_text())["marks"]


MK = marks()


def sec(x):
    """A moment like "a2-0.20" in seconds."""
    m, o = (x[:-5], float(x[-5:])) if x[-5:-4] in "+-" and len(x) > 5 else (x, 0.0)
    return (MK.get(m, 0.0) if not m.replace(".", "").isdigit() else float(m)) + o


def run(a, b, p0, p1, q0, q1, ln, bob=0.045, step=0.36, first=("cut",)):
    """The camera of somebody who runs: even speed, a dip at every step."""
    A, B_ = sec(a), sec(b)
    n = max(2, int(round((B_ - A) / (step / 2))))
    out = []
    for k in range(n + 1):
        u = k / n
        p, q = ([x + (y - x) * u for x, y in zip(*r)] for r in ((p0, p1), (q0, q1)))
        dz, dx = bob * (1 if k % 2 else -1), 0.35 * bob * math.sin(k * math.pi / 2)
        p[2] += dz
        p[0] += dx
        q[2] += dz * 0.4
        out.append((f"{a}+{u * (B_ - A):.3f}", *look(tuple(p), tuple(q), ln, *(first if k == 0 else ()))))
    return out


# (from, until, name of the shot, how far the evening is: 0 pink, 1 violet)
SHOTS = (("0", "a1-0.20", "hook", 0.30), ("a1-0.20", "both-0.25", "eyes", 0.30), ("both-0.25", "a2-0.20", "back", 0.30), ("a2-0.20", "because-0.20", "alone", 0.0), ("because-0.20", "teachers-0.30", "gap", 0.15),
         ("teachers-0.30", "a3-0.20", "group", 0.0), ("a3-0.20", "so-0.30", "own", 0.35), ("so-0.30", "never-0.35", "pov", 0.40), ("never-0.35", "w1b-0.20", "hat", 0.95), ("w1b-0.20", "q2-0.15", "yes", 0.40), ("q2-0.15", "rw1", "reveal", 0.40),
         ("rw1", "b1-0.15", "pov", 0.40), ("b1-0.15", "run-0.10", "near", 0.40), ("run-0.10", "look-0.15", "run", 0.45), ("look-0.15", "corner-0.60", "lookback", 0.50), ("corner-0.60", "already-0.20", "turn", 0.50), ("already-0.20", "rw2", "there", 0.55),
         ("rw2", "d1-0.15", "near", 0.40), ("d1-0.15", "say-0.20", "near2", 0.40), ("say-0.20", "d2-1.35", "say", 0.40), ("d2-1.35", "d2-0.15", "blink", 0.40), ("d2-0.15", "ever-0.35", "stops", 0.45), ("ever-0.35", "d3-0.15", "think", 0.45),
         ("d3-0.15", "dont-0.20", "away", 0.60), ("dont-0.20", "walk2-0.20", "feet", 0.62), ("walk2-0.20", "d4-0.15", "far", 0.65), ("d4-0.15", "lock-0.30", "door", 0.8), ("lock-0.30", "mom-0.40", "lock", 0.8), ("mom-0.40", "cold-0.30", "kit", 0.9),
         ("cold-0.30", "q3-0.07", "turns", 0.9), ("q3-0.07", "d5-0.10", "look3", 0.9), ("d5-0.10", "but-0.20", "almost", 0.9), ("but-0.20", "coat+0.75", "coat", 0.9), ("coat+0.75", "end+9", "last", 0.9))
HOME = ("door", "lock", "kit", "turns", "look3", "almost", "coat", "last")
S1 = 1.10                                                       # she is tall
LAMP = 2                                                        # the one she stands under
KX = 80.0


def shot(T, t):
    return next(((n, T(a), T(b), k) for a, b, n, k in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import eire as E
    import machi as MA
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.015, 900
    st.cam_o.data.dof.use_dof = True
    st.cam_o.data.dof.aperture_fstop = 7.0
    st.sky, st.sc = MA.Z.Sky(sc), sc
    m, sm = MA.mats(), MA.streetmats()
    st.m = m
    st.street, st.home = MA.Street(sc, sm), MA.Home(sc, m, sm)
    st.lady, st.mom = MA.Woman(m, "lady"), MA.Woman(m, "mom", "mom", 5)
    st.kid = MA.Pupil(m, "kid", 0.72, "bob", "kids1", "rand_r", 1)
    st.pals = [MA.Pupil(m, f"pal{i}", k, h, tp, bg, 11 + i) for i, (k, h, tp, bg) in enumerate(((0.70, "bowl", "kids3", "rand_k"), (0.66, "bob", "kids2", "rand_r"), (0.73, "bowl", "kids1", "rand_k"), (0.68, "bob", "kids3", "rand_r"), (0.71, "bowl", "kids2", "rand_k")))]
    st.teach = MA.Teacher(m)
    st.shears = MA.shears(m)
    st.hat = MA.H.empty("loosehat")
    MA.schoolhat("loose", m, st.hat, (0, 0, -0.022), 3)
    st.me = E.myhand("me", m, m["mine"], m["minen"], m["kids1"], 1, 0.080, 0.60, size=0.80)
    st.ladle = MA.H.empty("ladle")
    MA.D.tube("ladle_s", [MA.Vector((0, 0, 0.0)), MA.Vector((0, 0, 0.12)), MA.Vector((0, 0.0, 0.25))], 0.0065, st.home.m["wood"], st.ladle)
    st.area = []
    for k in range(3):
        li = bpy.data.lights.new(f"fill{k}", "AREA")
        o = bpy.data.objects.new(f"fill{k}", li)
        o.visible_camera, o.visible_glossy = False, k == 2       # the third one is the glint in an eye
        sc.collection.objects.link(o)
        st.area.append(o)
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    st.crowd = st.pals + [st.teach]
    st.hobs = [o for o in st.home.all]
    sc.view_settings.exposure = 0.72
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def flick(s, on):
    """A lamp that is not sure: 0 or 1 at s seconds, from a list of dark stretches."""
    return 0.0 if any(a <= s < b for a, b in on) else 1.0


def animate(st, f):
    import bengal as B
    import birch as BI
    import machi as MA
    from mathutils import Matrix, Vector
    T, t = st.T, f["t"]
    tr, rot = Matrix.Translation, Matrix.Rotation
    S, C, PI, V3 = math.sin, math.cos, math.pi, Vector
    w, t0, t1, dusk = shot(T, t)
    cam = f["cam"].translation
    home = w in HOME
    lady, mom, kid = st.lady, st.mom, st.kid
    breath = 0.006 * S(t * 1.5)
    if f.get("ice"):
        breath = 0.0
    # ---- the evening
    st.sky.set("tasogare", "yoi", dusk, drift=0.6 + 0.004 * t, east=0.5)
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 0.75 * (1 - 0.75 * dusk), (1.0, 0.42, 0.40), 0.10
    st.sun.matrix_world = V3((0.42, 1.0, -0.42)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    lamps = [1.0] * 5
    if w == "alone":
        lamps = [ease(t, T("home1+0.0") if "home1" in st.T.marks else t0 + 1.9, t0 + 1.95), flick(t - t0, ((0, 1.45), (1.52, 1.60))), 0, 0, 0]
    if w in ("gap", "group"):
        lamps = [1, 1, 0.9, 0.9, 0.9]
    if w == "own":
        lamps[LAMP] = flick(t - T("own"), ((-9, -0.10), (-0.02, 0.06), (0.14, 0.18)))
    if w == "pov" and t > T("c1_e") and t < T("rw1"):
        lamps[LAMP] = flick(t - T("no"), ((0.30, 0.37), (0.48, 0.52), (0.80, 9)))
    if w == "hat":
        lamps[LAMP] = 1.0
    if w == "near" and t < T("c2"):
        lamps[LAMP] = flick(t - T("closer"), ((-0.30, -0.10), (-0.04, 0.0)))
    if w == "lookback":
        lamps[LAMP] = flick(t - T("nobody"), ((0.55, 0.60), (0.70, 0.73)))
    if home:
        lamps = [0.0] * 5
    st.street.lights(lamps, cam)
    st.home.light("door" if w in ("door", "lock") else "kitchen" if home else None)
    MA.show(st.hobs, home)
    # ---- who is not in the picture
    lady.hide(), mom.hide(), kid.hide(), st.teach.hide(), st.me.place(), st.shears()
    for p in st.pals:
        p.hide()
    st.hat.matrix_world = B.FAR
    st.ladle.matrix_world = B.FAR
    lady.grin.set(0.0, False), lady.unmask(0.0), mom.grin.set(0.0, False), mom.unmask(0.0), lady.blow(t, 0.55)
    for k in range(3):
        fill(st, k, (0, 0, 200), (0, 0, 0), 1, 0, (1, 1, 1))
    X = tr((0.10, 3.0, 0))                                       # where she stands

    def behind(M, lean, twist=0.0, sway=0.0, snip=0.0):
        """Both hands on her back, and what she keeps there."""
        F = lady.frame(M, S1, lean, sway, twist)
        R3 = F.to_3x3().normalized()
        h0 = B.grip(F @ V3((-0.105, 0.205, 0.900)), R3 @ V3((0.72, 0.30, -0.62)), R3 @ V3((-0.20, 0.95, 0.10)))
        h1 = B.grip(F @ V3((0.120, 0.200, 0.950)), R3 @ V3((-0.80, 0.25, -0.45)), R3 @ V3((0.10, 0.95, 0.05)))
        lady.hands[0].set([0.62, 0.70, 0.72, 0.75], 0.65), lady.hands[1].set([0.45, 0.5, 0.5, 0.55], 0.4)
        g = F @ V3((-0.020, 0.262, 0.845))
        z = R3 @ V3((0.38, 0.10, -0.92))
        x = (R3 @ V3((0.90, 0.0, 0.37)))
        y = z.cross(x).normalized()
        st.shears(tr(g) @ Matrix((y.cross(z), y, z)).transposed().to_4x4() @ Matrix.Scale(1.15, 4), snip)
        return h0, h1

    def stand(M, lean=0.0, nod=0.0, turn=0.0, tilt=0.0, eyes=(0, 0, 1.0), hands=None, twist=0.0, sway=0.0, step=None, snip=0.0):
        hd = hands or behind(M, lean, twist, sway, snip)
        lady.stand(M, S1, lean + breath, nod, turn, tilt, hd, (0.34, 0.90, -0.30) if hands is None else (0.70, -0.05, -0.75), step, sway, twist)
        lady.look(*eyes)

    def pull(M, k, lean, nod, turn, tilt, up=1.0):
        """Her right hand at the edge of the mask, drawing it down. k: how far; up: the hand comes, 0..1."""
        F = lady.frame(M, S1, lean)
        R3 = F.to_3x3().normalized()
        E_ = tr(lady.head.location) @ MA.Matrix.LocRotScale(None, MA.Matrix.Rotation(0, 3, "X").to_quaternion(), None)
        import mathutils
        E_ = tr(lady.head.location) @ mathutils.Euler((nod, tilt, turn)).to_matrix().to_4x4()
        tip = F @ E_ @ (lady.skin.at(-0.80, -0.040 - 0.098 * k, 0.014 + 0.012 * S(PI * k)))
        fd, pn = R3 @ V3((0.50, 0.34, 0.80)), R3 @ V3((0.45, 0.80, -0.40))
        lady.hands[0].set([0.24, 0.34, 0.62, 0.70], 0.55), lady.hands[1].set([0.4] * 4, 0.4)
        wr = MA.touch(lady.hands[0], tip, fd, pn, 0, S1).translation
        wr = (F @ V3((-0.24, -0.16, 0.86))).lerp(wr, up)
        return B.grip(wr, (R3 @ V3((0.1, -0.3, -1))).lerp(fd, up), (R3 @ V3((0.9, 0.2, 0))).lerp(pn, up)), None

    def face_light(e=1.0, at=(-0.75, 1.35, 2.05), to=(0.08, 2.85, 1.55)):
        fill(st, 0, at, to, 0.7, 19.0 * e, (1.0, 0.74, 0.66)), fill(st, 2, (0.42, 1.55, 2.20), to, 0.16, 5.0 * e, (1.0, 0.80, 0.62))
    blink = lambda *a: max([max(0.0, 1 - abs(t - q) / 0.09) for q in a] + [0.0])    # noqa: E731

    def thinks(M, k=1.0):
        """She has honestly never been told that."""
        a = 0.24 * S((t - T("ever")) * 1.15 + 0.6)
        F = lady.frame(M, S1, 0.02)
        R3 = F.to_3x3().normalized()
        import mathutils
        E_ = tr(lady.head.location) @ mathutils.Euler((-0.05, a, 0.10)).to_matrix().to_4x4()
        tp = F @ E_ @ lady.skin.at(-0.62, -0.066, 0.012 + 0.008 * S(t * 7) ** 2)
        fd, pn = R3 @ V3((0.38, 0.12, 0.92)), R3 @ V3((0.62, 0.70, -0.20))
        lady.hands[0].set([0.04, 0.72, 0.80, 0.85], 0.55), lady.hands[1].set([0.72, 0.80, 0.80, 0.82], 0.7)
        h0 = MA.touch(lady.hands[0], tp, fd, pn, 0, S1)
        dn = B.grip(F @ V3((0.225, -0.020, 0.80)), R3 @ V3((0.02, -0.10, -1)), R3 @ V3((-1, 0, 0)))
        g = dn @ V3((0, -0.026, 0.088))
        z = R3 @ V3((0.05, -0.16, -1.0))
        x = R3 @ V3((0, 1, 0))
        y = z.cross(x).normalized()
        st.shears(tr(g) @ Matrix((y.cross(z), y, z.normalized())).transposed().to_4x4() @ Matrix.Scale(1.15, 4), 0.12)
        q = (t - T("ever")) * 0.8
        stand(M, 0.02, -0.05, 0.10, a, (14 * S(q), 13, 1.0 - blink(T("ever") + 0.9, T("think") + 0.5)), (h0, dn))

    if w == "hook":
        k = ease(t, T("pretty") - 0.25, T("pretty") + 0.55)
        stand(X, 0.25, -0.12, 0.0, 0.02 + 0.20 * k, (0, -10, 0.94 - blink(0.75) - 0.12 * k))
        face_light()
    if w == "eyes":
        stand(X, 0.25, -0.12, 0.0, 0.22, (0, -10, 0.90 - blink(t0 + 0.9)))
        face_light()
    if w == "back":
        q = t - T("both")
        stand(X, 0.25, -0.12, 0.0, 0.10, snip=0.85 * ease(q, 0.05, 0.45) * (1 - ease(q, 0.62, 0.70)) + 0.06)
        kid.stand(0.0, 1.85, PI, nod=-0.18), kid.look(0, 14, 1.0, 0, 0.12)
        fill(st, 0, (1.7, 4.6, 1.9), (0.1, 3.1, 1.0), 0.6, 34, (1.0, 0.66, 0.56)), fill(st, 1, (-0.8, 2.6, 1.6), (0, 1.85, 1.0), 0.5, 11, (1.0, 0.76, 0.60))
    if w == "alone":
        d = 1.0 * (t - t0) * (1 - 0.0)
        kid.stand(-0.12, -4.4 - d, 0, step=d / 0.72), kid.look()
    if w == "gap":
        q = ease(t, t0 + 0.05, t0 + 0.75)
        stand(tr((1.68, 4.12, 0)) @ rot(-0.35, 4, "Z"), 0.0, 0.0, 0.10, 0.10 + 0.16 * q, (10, 0, 0.95), sway=-0.06 - 0.14 * q)
        fill(st, 0, (-0.3, 1.8, 2.2), (1.4, 4.3, 1.5), 0.8, 26, (1.0, 0.66, 0.58))
    if w == "group":
        d = 0.95 * (t - t0)
        st.teach.walk(-0.50, 1.5 - d, d, t)
        for i, p in enumerate(st.pals + [kid]):
            x, y = (0.02, 0.62)[i % 2] + 0.04 * S(i * 2.1), 1.95 + 0.98 * (i // 2) + 0.24 * (i % 2) - d
            p.stand(x, y, 0.04 * S(i), step=d / p.k + 0.31 * (i * 0.7 % 2), nod=0.02, head=0.35 * S(t * 0.8 + i * 1.7)), p.look(20 * S(t * 0.8 + i * 1.7), 0, 1.0 - blink(t0 + 0.5 + 0.31 * i))
        fill(st, 0, (-0.6, -2.0 - d, 1.9), (0, 2.2 - d, 0.9), 1.2, 110, (1.0, 0.74, 0.66))
        stand(tr((-0.75, 12.0, MA.up(12.0))), 0.0, 0.0, 0.0, 0.18)
    if w == "own":
        d = 0.80 * min(t - t0, T("own") + 0.10 - t0)
        kid.stand(0.0, 1.2 - d, 0, step=d / 0.72 if t < T("own") + 0.10 else None, head=0.5 * ease(t, T("own") + 0.35, T("own") + 0.85)), kid.look(28 * ease(t, T("own") + 0.30, T("own") + 0.60), 0)
        if t >= T("own") - 0.10:
            stand(tr((0.35, 3.55, 0)), 0.0, 0.05, 0.0, 0.16, (0, -4, 0.9))
        fill(st, 0, (-1.3, -2.6, 2.2), (0, 0.4 , 0.9), 0.9, 22, (1.0, 0.70, 0.66))
    if w == "pov":
        k = ease(t, T("isshe") - 0.15, T("isshe") + 0.65)
        cold = ease(t, T("no") + 0.15, T("no") + 0.75) if T("c1_e") < t < T("rw1") else 0.0
        stand(X, 0.25 - 0.06 * cold, -0.12 + 0.10 * cold, 0.0, 0.02 + 0.20 * k - 0.22 * cold, (0, -10 - 5 * cold, 0.94 - 0.10 * k - 0.30 * cold - blink(T("so") + 0.55)))
        face_light(1.0 if lamps[LAMP] else 0.22)
    if w == "hat":
        q = t - t0
        a = 0.16 * math.exp(-1.5 * q) * S(9.0 * q)
        st.hat.matrix_world = tr((0.16, 0.42, 0.034 + 0.02 * abs(a))) @ rot(0.6 + 0.3 * math.exp(-1.4 * q), 4, "Z") @ rot(a + 0.02, 4, "X") @ rot(0.05, 4, "Y") @ Matrix.Diagonal((0.86, 0.80, 0.70, 1))
        d = 0.75 * q
        stand(tr((0.45, 3.1 + d, 0)) @ rot(PI, 4, "Z"), step=d / S1)
        fill(st, 0, (-0.8, -0.5, 1.5), (0.16, 0.42, 0.05), 0.5, 5, (1.0, 0.60, 0.48))
    if w == "yes":
        k = ease(t, T("yes") - 0.10, T("yes") + 0.55)
        stand(X, 0.25 + 0.05 * k, -0.12, 0.0, 0.22 - 0.34 * k, (0, -10, 0.90 - 0.30 * k))
        face_light(1.0 + 0.3 * k)
    if w == "reveal":
        k = ease(t, T("now") - 0.05, T("now") + 0.62)
        op = ease(t, T("got1") + 0.10, T("got1") + 0.62)
        lunge = ease(t, T("got1") + 0.70, T("got1") + 1.45) ** 1.5
        M = tr((0.10 - 0.05 * lunge, 3.0 - 0.33 * lunge, 0))
        lean, nod, tilt = 0.30 + 0.10 * lunge, -0.14, -0.12 + 0.10 * op
        gone = ease(t, T("got1") - 0.05, T("got1") + 0.45)
        up = ease(t, t0 - 0.05, T("now") - 0.05) * (1 - gone)
        lady.unmask(k), lady.grin.set(op)
        stand(M, lean, nod, 0.0, tilt, (0, -10, 0.62 + 0.38 * op), pull(M, k, lean, nod, 0.0, tilt, up))
        face_light(1.25)
    if w in ("near", "near2"):
        late = t >= T("closer") - 0.12 or w == "near2"
        k = ease(t, T("asks"), T("asks") + 0.6)
        ax = 0.32 if w == "near2" else 0.0
        if late:
            stand(tr((0.08, 2.66, 0)), 0.42, -0.26, 0.0, 0.22 - 0.05 * ax, (0, -8, 0.94 - blink(T("closer") + 0.62)))
            face_light(1.0, (-0.70, 1.30, 1.95), (0.06, 2.42, 1.52))
        else:
            stand(X, 0.25, -0.12, 0.0, 0.05 + 0.17 * k, (0, -10, 0.90))
            face_light(1.0 if lamps[LAMP] else 0.0)
        if late and not lamps[LAMP]:
            face_light(0.0)
    if w == "turn":
        stand(tr((-2.42, -14.10, 0)) @ rot(PI / 2 + 0.30, 4, "Z"), 0.0, 0.0, 0.0, 0.16)
        fill(st, 0, (-1.3, -13.3, 2.4), (-2.4, -14.1, 1.4), 0.6, 40, (1.0, 0.66, 0.60))
    if w == "there":
        op = ease(t, T("got2") - 0.05, T("got2") + 0.45)
        lunge = ease(t, T("got2") + 0.35, T("got2") + 1.25) ** 1.5
        M = tr((-2.42 + 0.30 * lunge, -14.25, 0)) @ rot(PI / 2, 4, "Z")
        lady.unmask(1.0), lady.grin.set(op)
        stand(M, 0.30 + 0.12 * lunge, -0.16, 0.0, 0.18 - 0.10 * op, (0, -10, 0.95))
        fill(st, 0, (-0.95, -13.55, 2.05), (-2.25, -14.25, 1.55), 0.6, 20, (1.0, 0.72, 0.64)), fill(st, 2, (-1.0, -14.7, 2.1), (-2.25, -14.25, 1.55), 0.16, 5.0, (1.0, 0.8, 0.62))
    if w == "say":
        j = BI.talk([(T("soso"), T("d1_e") - 0.05, 4)], t)
        stand(tr((0.08, 2.66, 0)), 0.42, -0.26, 0.0, 0.17, (0, -8, 0.94))
        kid.stand(0.0, 1.80, PI, nod=-0.36 + 0.02 * S(t * 2), tilt=0.10 * ease(t, T("soso"), T("soso") + 0.5)), kid.look(0, 13, 1.0 - blink(t0 + 0.35, T("soso") + 1.0), 0.0, 0.62 * j)
        fill(st, 0, (-0.80, 2.60, 1.45), (0.0, 1.80, 1.05), 0.5, 15, (1.0, 0.78, 0.66)), fill(st, 2, (0.62, 2.70, 1.35), (0, 1.8, 1.05), 0.14, 3.2, (1.0, 0.85, 0.7))
    if w == "blink":
        stand(tr((0.08, 2.66, 0)), 0.42, -0.26, 0.0, 0.17 - 0.12 * ease(t, t0 + 0.75, t0 + 1.15), (0, -8, 1.0 - blink(t0 + 0.28, t0 + 0.62)))
        face_light(1.05, (-0.70, 1.30, 1.95), (0.06, 2.42, 1.52))
    if w == "stops":
        k = ease(t, t0 + 0.25, t0 + 1.55)
        stand(tr((0.08, 2.66 + 0.10 * k, 0)), 0.42 * (1 - k), -0.26 * (1 - k), 0.0, 0.05 - 0.20 * ease(t, t0 + 1.1, t1), (0, -8 + 12 * k, 1.0))
        kid.stand(0.0, 1.62, PI, nod=-0.20), kid.look(0, 12, 1.0 - blink(t0 + 1.0))
        fill(st, 0, (-1.55, 0.7, 2.3), (0.05, 2.2, 1.1), 0.8, 32, (1.0, 0.72, 0.62))
    if w == "think":
        thinks(tr((0.10, 2.85, 0)))
        face_light(1.15)
    if w in ("away", "feet", "far"):
        d = 0.92 * (t - T("d3") + 0.15)
        y = {"away": 1.35, "feet": 0.9, "far": -3.2}[w] - d
        kid.stand(-0.12 if w != "feet" else 0.0, y, 0, step=d / 0.72, nod=0.02, head=0.0), kid.look(26 * S((t - t0) * 2.2) if w == "away" else 0, 0, 1.0 - blink(t0 + 1.3))
        if w != "feet":
            thinks(tr((0.10 if w == "away" else 0.35, 2.85, 0)))
        if w == "away":
            fill(st, 0, (-1.0, y - 1.7, 1.9), (0, y, 1.0), 0.6, 16, (1.0, 0.72, 0.62))
        if w == "feet":
            fill(st, 0, (-1.2, y - 0.6, 1.4), (0, y, 0.2), 0.6, 12, (1.0, 0.62, 0.5))
        if w == "far":
            fill(st, 0, (-1.2, y - 2.2, 2.6), (0, y, 0.9), 0.8, 34, (1.0, 0.68, 0.60))
    if home:
        at_home(st, T, t, w, t0, t1, cam)


def at_home(st, T, t, w, t0, t1, cam):
    import bengal as B
    import birch as BI
    import machi as MA
    import mathutils
    from mathutils import Matrix, Vector as V3
    tr, rot, S, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.pi
    h, mom, kid = st.home, st.mom, st.kid
    blink = lambda *a: max([max(0.0, 1 - abs(t - q) / 0.09) for q in a] + [0.0])    # noqa: E731
    shut = ease(t, t0 + 0.05, t0 + 0.55) if w == "door" else 1.0
    h.doors[1].location.x = 0.425 - 0.62 * (1 - shut)
    turn = 0.0
    if w == "lock":
        a = t - T("lock")
        turn = 0.62 * (ease(a, -0.05, 0.28) + ease(a, 0.50, 0.82))
        q = turn - 0.55                                         # two pushes with the finger on one end of the wing
        c = h.gat(0.045 + 0.012 * math.cos(turn) + 0.0115 * S(turn), 0.2935, 0.98 - 0.012 * S(turn) + 0.0115 * math.cos(turn))
        F = V3((-0.34, 0.92, 0.18))
        F = (F - V3((0, 0, 0))).normalized()
        P = V3((-0.80, -0.35, -0.25))
        R = rot(q, 3, "Y")
        F, P = R @ F, R @ P
        st.me.set([0.42, 0.62, 0.72, 0.80], 0.62)
        st.me.place(MA.touch(st.me, c, F, P))
    h.key.rotation_euler.y = turn
    MA.show([o for o in h.all if o in h.gset], w in ("door", "lock"))
    MA.show([o for o in h.all if o not in h.gset], w not in ("door", "lock"))
    MA.show(h.red, w not in ("kit",))
    for k in range(5):                                          # what comes off the soup
        q = (t * 0.42 + k / 5) % 1.0
        p = h.at(0, 0, 0) + h.pot + V3((0.03 * S(k * 2.3 + 3 * q), 0.02 * S(k * 1.7 + 2 * q), 0.10 + 0.42 * q))
        h.steam.set(k, p, cam, 0.050 + 0.10 * q, 0.16 * math.sin(math.pi * q) if w not in ("door", "lock") else 0.0, (0.95, 0.88, 0.80))
    lt = lambda e=1.0, at=(-0.35, -0.55, 1.75), to=(0.5, 0.8, 1.35): (fill(st, 0, h.at(*at), h.at(*to), 0.5, 7 * e, (1.0, 0.76, 0.52)), fill(st, 2, h.at(0.75, -0.1, 1.95), h.at(*to), 0.14, 1.6 * e, (1.0, 0.85, 0.65)))    # noqa: E731

    def stir(M, a):
        F = mom.frame(M, 1.06, 0.06)
        R3 = F.to_3x3().normalized()
        c = h.at(0, 0, 0) + h.pot + V3((0.045 * math.cos(a), 0.035 * S(a), 0.0))
        top = c + V3((-0.05, -0.10, 0.275))
        z = (c + V3((0, 0, 0.03)) - top).normalized()
        st.ladle.matrix_world = tr(top) @ z.to_track_quat("Z", "Y").to_matrix().to_4x4()
        fd = V3((0.50, 0.80, -0.10))
        g = B.grip(top + z * 0.045 - fd.normalized() * 0.082 - V3((-0.02, 0, 0)), fd, V3((0.75, -0.40, -0.45)))
        mom.hands[1 if (R3 @ V3((1, 0, 0))).x > 0 else 0].set([0.8] * 4, 0.6)
        return g
    if w == "kit":
        M = tr(h.at(0.50, 0.93, 0)) @ rot(PI, 4, "Z")
        g = stir(M, t * 3.2)
        mom.stand(M, 1.06, 0.06, 0.16, 0.0, 0.0, (g, None), (0.75, 0.10, -0.6))
        lt(0.9, (-0.2, -0.4, 2.0), (0.5, 0.9, 1.2))
    if w == "turns":
        k = ease(t, T("mask") - 0.75, T("mask") + 0.45)
        kh = ease(t, T("mask") - 0.95, T("mask") + 0.30)
        M = tr(h.at(0.50, 0.93 - 0.11 * k, 0)) @ rot(PI - (PI + 0.12) * k, 4, "Z")
        g = None
        if k < 0.02:
            g = stir(M, T("cold") * 3.2 + min(t, T("mask") - 0.75) * 0)
        mom.stand(M, 1.06, 0.06 * (1 - k), 0.16 * (1 - k), -0.55 * (kh - k), 0.02 * k, (g, None), (0.75, 0.10, -0.6))
        mom.look(0, -6 * k, 0.92)
        lt()
    if w in ("look3", "last"):
        M = tr(h.at(0.50, 0.82, 0)) @ rot(-0.12, 4, "Z")
        if w == "look3":
            k = ease(t, T("look3") - 0.35, T("look3") + 0.45)
            mom.stand(M, 1.06, 0.10 * k, -0.04, 0.0, 0.02 + 0.20 * k, (None, None))
            mom.look(0, -7, 0.92 - 0.10 * k - blink(T("q3_e") + 0.35))
            lt()
        else:
            up, k = ease(t, t0 + 0.05, t0 + 0.75), 0.34 * ease(t, t0 + 0.85, T("end"))
            lean, nod, tilt = 0.27, -0.12, 0.22
            F = mom.frame(M, 1.06, lean)
            R3 = F.to_3x3().normalized()
            E_ = tr(mom.head.location) @ mathutils.Euler((nod, tilt, 0)).to_matrix().to_4x4()
            tip = F @ E_ @ mom.skin.at(-0.80, -0.040 - 0.098 * k, 0.014)
            fd, pn = R3 @ V3((0.50, 0.34, 0.80)), R3 @ V3((0.45, 0.80, -0.40))
            mom.hands[0].set([0.24, 0.34, 0.62, 0.70], 0.55)
            wr = (F @ V3((-0.24, -0.16, 0.86))).lerp(MA.touch(mom.hands[0], tip, fd, pn, 0, 1.06).translation, up)
            mom.unmask(k), mom.grin.set(0.0)
            mom.stand(M, 1.06, lean, nod, 0.0, tilt, (B.grip(wr, (R3 @ V3((0.1, -0.3, -1))).lerp(fd, up), (R3 @ V3((0.9, 0.2, 0))).lerp(pn, up)), None), (0.70, -0.05, -0.75))
            mom.look(0, -10, 0.80)
            lt(1.0, (-0.35, -0.45, 1.85), (0.5, 0.65, 1.5))
    if w == "almost":
        W = BI.words("mask", ("d5",))
        j = BI.talk([q for q in W if T("beautiful") - 0.1 < q[0] < T("but") - 0.3], t)
        q = ease(t, T("but") - 0.75, T("but") - 0.45)
        kid.stand(KX + 0.30, -0.42, PI, nod=-0.30 + 0.12 * q, head=-0.42 * q, tilt=0.06), kid.look(-24 * q, 10 * (1 - q), 1.0 - blink(t0 + 0.5), 0.30 * (1 - q), 0.30 * j)
        fill(st, 0, h.at(-0.10, 0.70, 1.15), h.at(0.3, -0.4, 1.05), 0.5, 11, (1.0, 0.80, 0.60)), fill(st, 2, h.at(0.7, 0.5, 1.8), h.at(0.3, -0.4, 1.05), 0.14, 1.6, (1.0, 0.85, 0.65))
    if w == "coat":
        lt(0.9, (0.2, -1.2, 2.0), (1.6, -1.2, 1.2))
        z = V3((0.08, 0.30, -0.95)).normalized()
        x = V3((0, 0.95, 0.30))
        y = z.cross(x).normalized()
        st.shears(tr(h.at(h.X1 - 0.205, h.hy[0] + 0.105, 1.655 - 0.555)) @ Matrix((y.cross(z), y, z)).transposed().to_4x4() @ Matrix.Scale(1.1, 4), 0.05)


def focus(st, f):
    from mathutils import Vector
    w, *_ = shot(st.T, f["t"])
    c, T, t = f["cam"].translation, st.T, f["t"]
    P = {"hook": (0.08, 2.83, 1.55), "eyes": (0.08, 2.83, 1.55), "pov": (0.08, 2.83, 1.55), "yes": (0.08, 2.80, 1.55), "reveal": (0.08, 2.72, 1.53), "near": (0.07, 2.40, 1.53) if t > T("closer") - 0.12 else (0.08, 2.83, 1.55), "near2": (0.07, 2.40, 1.53), "blink": (0.07, 2.40, 1.53),
         "back": (0.1, 3.2, 1.0), "alone": (0, -6, 0.9), "gap": (1.5, 4.0, 1.5), "group": (0, 1.8 - 0.95 * (t - T("teachers") + 0.3), 1.2), "own": (0, 0.6, 0.9), "hat": (0.16, 0.42, 0.1), "lookback": (0, 3, 1), "turn": (1.36, -14.95, 2.4), "there": (-2.2, -14.25, 1.53), "say": (0, 1.75, 1.05),
         "stops": (0.05, 2.3, 1.2), "think": (0.1, 2.8, 1.6), "away": (-0.1, 1.35 - 0.92 * (t - T("d3") + 0.15), 1.0), "feet": (0, 0.9 - 0.92 * (t - T("d3") + 0.15), 0.1), "far": (0, -9, 0.9), "door": (KX + 12, 0.35, 1.1), "lock": (KX + 12.05, 0.3, 1.0),
         "kit": (KX + 0.5, 0.9, 1.2), "turns": (KX + 0.5, 0.85, 1.4), "look3": (KX + 0.5, 0.80, 1.5), "last": (KX + 0.5, 0.65, 1.5), "almost": (KX + 0.3, -0.36, 1.05), "coat": (KX + 1.55, -1.1, 1.2)}.get(w, (0, 2, 1.2))
    return max(0.15, (Vector(P) - c).length)


def movers(st):
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    mesh = lambda *r: [o for q in r for o in fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    noh = lambda q: [o for o in q if not any(k in o.name for k in ("hair", "bob", "bowl", "locks"))]    # noqa: E731
    out = {"lady": noh(st.lady.all()), "mom": noh(st.mom.all()), "kid": noh(st.kid.parts()), "me": mesh(st.me.root), "teach": noh(st.teach.parts()), "poles": [o for o in st.street.all if o.name.split(".")[0] in ("y_pole", "y_wall", "y_post", "y_mpost", "y_vbody", "y_pbox")],
           "kitchen": [o for o in st.home.all if o.name.split(".")[0] in ("o_cab", "o_top", "o_scab", "o_stop", "o_stove", "o_pot", "o_fr", "o_cloth", "o_seat", "o_cbackp", "o_wall")], "coats": st.home.red + st.home.mine, "door": mesh(st.home.gen)}
    for i, p in enumerate(st.pals):
        out[f"pal{i}"] = noh(p.parts())
    return out, ("y_bush", "y_potl")


def once(n, a, secs, g):
    b, d = (a.rsplit("+", 1) if "+" in a else (a.rsplit("-", 1)[0], "-" + a.rsplit("-", 1)[1]))
    return (n, a, f"{b}{float(d) + secs:+.3f}", g, dict(loop=False, fadein=0.002, fade=0.06))


KH = lambda x, y, z: (KX + x, y, z)    # noqa: E731
GH = lambda x, y, z: (KX + 12 + x, y, z)    # noqa: E731
POV = look((0.0, 1.98, 1.12), (0.115, 2.83, 1.540), 32)
NEAR = look((0.0, 1.92, 1.13), (0.115, 2.83, 1.555), 30)

EP = dict(
    slug="mask", look="tasogare", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True,
    choices=[dict(id="c1", title="AM I PRETTY?", a="YES", b="NO", wrong="ab", rewind="rw1", again="b1-0.15"), dict(id="c2", title="WHAT DO YOU DO?", a="RUN", b="SAY \"SO-SO\"", wrong="a", rewind="rw2", again="d1-0.15")],
    pairs=[("lady", "poles"), ("lady", "kid"), ("kid", "poles"), ("teach", "kid"), ("teach", "pal0"), ("teach", "pal1"), ("pal0", "pal1"), ("pal0", "pal2"), ("pal1", "pal3"), ("pal2", "pal3"), ("pal2", "pal4"), ("pal3", "kid"), ("pal4", "kid"), ("mom", "kitchen"), ("kid", "kitchen"), ("me", "door"), ("teach", "poles")],
    black=[("got1+1.50", "rw1"), ("got2+1.35", "rw2")], mute=[("got1+1.65", "rw1"), ("got2+1.50", "rw2")],
    camera=[
        (0, *look((0.0, 1.88, 1.10), (0.090, 2.83, 1.545), 32)), ("a1-0.20", *POV),
        ("a1-0.20", *look((0.02, 2.28, 1.36), (0.135, 2.83, 1.580), 38, "cut")), ("both-0.25", *look((0.03, 2.33, 1.38), (0.135, 2.83, 1.585), 40)),
        ("both-0.25", *look((0.86, 4.02, 1.02), (0.02, 2.75, 0.93), 25, "cut")), ("a2-0.20", *look((0.84, 3.95, 1.01), (0.02, 2.75, 0.93), 26)),
        ("a2-0.20", *look((-0.55, -1.7, 1.85), (0.05, -14.0, 1.30), 27, "cut")), ("because-0.20", *look((-0.50, -2.5, 1.80), (0.05, -14.0, 1.35), 28)),
        ("because-0.20", *look((-0.70, 0.9, 1.20), (1.50, 4.3, 1.32), 38, "cut")), ("teachers-0.30", *look((-0.62, 1.05, 1.20), (1.48, 4.3, 1.35), 40)),
        ("teachers-0.30", *look((0.75, -1.9, 0.78), (0.0, 1.8, 1.08), 26, "cut")), ("a3-0.20", *look((0.73, -4.1, 0.78), (0.0, -0.5, 1.08), 26)),
        ("a3-0.20", *look((-0.95, -3.9, 2.35), (0.05, 1.8, 1.05), 29, "cut")), ("so-0.30", *look((-0.70, -3.0, 1.75), (0.08, 1.8, 1.12), 31)),
        ("so-0.30", *look((0.0, 1.90, 1.10), (0.095, 2.83, 1.540), 32, "cut")), ("c1", *POV), ("never-0.35", *POV),
        ("never-0.35", *look((-0.42, -0.75, 0.30), (0.24, 1.6, 0.52), 29, "cut")), ("w1b-0.20", *look((-0.36, -0.55, 0.28), (0.24, 1.6, 0.54), 29)),
        ("w1b-0.20", *POV, "cut"), ("q2-0.15", *look((0.0, 2.02, 1.12), (0.075, 2.83, 1.545), 31)),
        ("q2-0.15", *look((0.01, 2.10, 1.20), (0.078, 2.80, 1.525), 33, "cut")), ("got1", *look((0.01, 2.13, 1.21), (0.078, 2.80, 1.510), 34)), ("rw1", *look((0.01, 2.10, 1.23), (0.060, 2.60, 1.495), 34)),
        ("rw1", "@c1", "cut"), ("b1-0.15", "@c1"),
        ("b1-0.15", *NEAR, "cut"), ("closer-0.12", *NEAR), ("c2", *look((0.0, 1.86, 1.13), (0.120, 2.42, 1.520), 30)), ("run-0.10", *look((0.0, 1.86, 1.13), (0.120, 2.42, 1.520), 30)),
        *run("run-0.10", "look-0.15", (0.0, 0.9, 1.08), (0.10, -4.6, 1.08), (0.25, -14.0, 1.30), (0.35, -16.0, 1.45), 23, 0.050),
        *run("look-0.15", "corner-0.60", (0.0, -5.3, 1.10), (-0.10, -10.8, 1.10), (0.10, 6.0, 1.55), (0.10, 6.0, 1.60), 27, 0.045),
        ("corner-0.60", *look((0.40, -10.9, 1.14), (1.20, -14.95, 2.20), 34, "cut")), ("corner-0.10", *look((0.42, -12.2, 1.20), (1.30, -14.95, 2.34), 44)), ("already-0.46", *look((0.30, -13.0, 1.18), (1.30, -14.95, 2.36), 44)), ("already-0.20", *look((-0.15, -13.6, 1.12), (0.10, -15.4, 1.70), 30)),
        ("already-0.20", *look((-1.28, -14.22, 1.12), (-2.25, -14.25, 1.535), 28, "cut")), ("got2", *look((-1.33, -14.22, 1.13), (-2.25, -14.25, 1.535), 29)), ("rw2", *look((-1.36, -14.22, 1.18), (-2.05, -14.25, 1.500), 30)),
        ("rw2", "@c2", "cut"), ("d1-0.15", "@c2"),
        ("d1-0.15", "@c2"), ("say-0.20", *look((0.0, 1.90, 1.16), (0.120, 2.42, 1.525), 32)),
        ("say-0.20", *look((0.70, 3.02, 1.52), (0.12, 1.80, 1.10), 33, "cut")), ("d2-1.35", *look((0.64, 2.92, 1.46), (0.10, 1.80, 1.09), 35)),
        ("d2-1.35", *look((0.01, 1.96, 1.24), (0.120, 2.42, 1.545), 36, "cut")), ("d2-0.15", *look((0.01, 1.96, 1.24), (0.120, 2.42, 1.545), 36)),
        ("d2-0.15", *look((-1.76, 1.75, 1.02), (0.05, 2.14, 1.05), 22, "cut")), ("ever-0.35", *look((-1.70, 1.74, 1.00), (0.05, 2.15, 1.10), 22)),
        ("ever-0.35", *look((-0.18, 1.52, 1.05), (0.10, 2.85, 1.42), 27, "cut")), ("d3-0.15", *look((-0.14, 1.66, 1.10), (0.10, 2.85, 1.47), 29)),
        ("d3-0.15", *look((0.42, -0.55, 0.92), (-0.02, 1.7, 1.12), 28, "cut")), ("dont-0.20", *look((0.44, -2.60, 0.92), (-0.02, 0.0, 1.16), 28)),
        ("dont-0.20", *look((-1.10, -1.42, 0.22), (0.02, -1.24, 0.17), 36, "cut")), ("walk2-0.20", *look((-1.10, -2.46, 0.22), (0.02, -2.28, 0.17), 36)),
        ("walk2-0.20", *look((-0.95, -13.3, 2.55), (0.12, -2.0, 1.15), 40, "cut")), ("d4-0.15", *look((-0.93, -13.5, 2.50), (0.12, -2.0, 1.20), 41)),
        ("d4-0.15", *look(GH(0.12, -1.35, 1.12), GH(0.02, 0.36, 1.08), 25, "cut")), ("lock-0.30", *look(GH(0.10, -1.10, 1.12), GH(0.03, 0.36, 1.05), 27)),
        ("lock-0.30", *look(GH(0.02, -0.12, 1.18), GH(0.055, 0.33, 1.035), 34, "cut")), ("mom-0.40", *look(GH(0.02, -0.10, 1.17), GH(0.055, 0.33, 1.035), 35)),
        ("mom-0.40", *look(KH(0.30, -2.75, 1.10), KH(0.12, 0.9, 1.16), 27, "cut")), ("cold-0.30", *look(KH(0.27, -1.95, 1.10), KH(0.16, 0.9, 1.18), 28)),
        ("cold-0.30", *look(KH(0.12, -0.72, 1.10), KH(0.44, 0.95, 1.30), 31, "cut")), ("q3-0.07", *look(KH(0.16, -0.50, 1.11), KH(0.46, 0.92, 1.34), 32)),
        ("q3-0.07", *look(KH(0.36, 0.02, 1.13), KH(0.49, 0.80, 1.475), 32, "cut")), ("d5-0.10", *look(KH(0.37, 0.06, 1.14), KH(0.49, 0.80, 1.485), 33)),
        ("d5-0.10", *look(KH(0.50, 0.42, 1.16), KH(0.28, -0.40, 1.04), 36, "cut")), ("but-0.20", *look(KH(0.49, 0.36, 1.15), KH(0.29, -0.40, 1.045), 38)),
        ("but-0.20", *look(KH(0.22, -0.95, 1.18), KH(1.60, -1.80, 1.22), 30, "cut")), ("own2-0.45", *look(KH(0.24, -0.98, 1.18), KH(1.60, -1.72, 1.22), 31)), ("coat-0.05", *look(KH(0.42, -1.00, 1.16), KH(1.60, -0.92, 1.18), 33)), ("coat+0.75", *look(KH(0.56, -1.00, 1.15), KH(1.60, -0.92, 1.18), 34)),
        ("coat+0.75", *look(KH(0.37, 0.00, 1.10), KH(0.49, 0.72, 1.495), 31, "cut")), ("end", *look(KH(0.38, 0.06, 1.12), KH(0.49, 0.72, 1.495), 32)),
    ],
    mix=[
        ("higurashi", 0, "a1-0.20", 0.34, dict(fade=0.05, fadein=0.05)), ("lamp_buzz", 0, "a1-0.20", 0.14, dict(fade=0.05, fadein=0.05)),
        ("higurashi", "a1-0.20", "a2-0.20", 0.26, dict(fade=0.05, fadein=0.05, start=2.0)), ("lamp_buzz", "a1-0.20", "a2-0.20", 0.13, dict(fade=0.05, fadein=0.05)), once("shears_slow", "both+0.20", 1.1, 0.75),
        ("higurashi", "a2-0.20", "a3-0.20", 0.38, dict(fade=0.05, fadein=0.05, start=5.0)), ("school_steps", "a2-0.20", "because-0.20", 0.36, dict(fade=0.05, fadein=0.03)), once("lamp_on", "a2+1.25", 0.9, 0.50), once("lamp_on", "a2+1.72", 0.9, 0.55),
        ("many_steps", "teachers-0.30", "a3-0.20", 0.38, dict(fade=0.05, fadein=0.05)),
        ("higurashi", "a3-0.20", "own-0.02", 0.44, dict(fade=0.10, fadein=0.05, start=8.0)), ("school_steps", "a3-0.20", "own+0.10", 0.49, dict(fade=0.03, fadein=0.03)), once("lamp_on", "own-0.22", 0.9, 0.95), ("lamp_buzz", "own+0.18", "so-0.30", 0.22, dict(fade=0.05, fadein=0.05)),
        ("lamp_buzz", "so-0.30", "no+0.78", 0.14, dict(fade=0.02, fadein=0.05)), ("higurashi", "so-0.30", "no+0.30", 0.24, dict(fade=0.4, fadein=0.05, start=3.0)), once("lamp_off", "no+0.28", 0.9, 0.55), once("lamp_off", "no+0.78", 0.9, 1.05),
        ("hollow_night", "no+0.80", "w1b-0.20", 0.40, dict(fade=0.05, fadein=0.3)), once("hat_drop", "never-0.33", 0.9, 0.95), ("steps_shingle", "never+0.10", "w1b-0.20", 0.24, dict(fade=0.25, fadein=0.05)), once("shears_fast", "never+0.52", 0.8, 0.40),
        ("lamp_buzz", "w1b-0.20", "got1-0.05", 0.15, dict(fade=0.06, fadein=0.05)), ("higurashi", "w1b-0.20", "q2-0.15", 0.26, dict(fade=0.3, fadein=0.05, start=6.0)), once("mask_cloth", "now-0.10", 1.0, 0.55),
        ("breath_in", "got1+0.05", "got1+1.2", 0.55, dict(loop=False, fadein=0.10, fade=0.1)), once("shears_fast", "got1+0.98", 0.8, 1.10),
        ("higurashi", "b1-0.15", "run-0.10", 0.26, dict(fade=0.05, fadein=0.05, start=1.0)), ("lamp_buzz", "b1-0.15", "closer-0.32", 0.15, dict(fade=0.02, fadein=0.05)), once("lamp_off", "closer-0.32", 0.9, 0.95), once("lamp_on", "closer-0.23", 0.9, 0.80), ("lamp_buzz", "closer", "run-0.10", 0.21, dict(fade=0.03, fadein=0.02)),
        ("child_run", "run-0.10", "corner-0.35", 0.68, dict(fade=0.10, fadein=0.02)), ("higurashi", "run-0.10", "corner-0.60", 0.24, dict(fade=0.5, fadein=0.05, start=9.0)), ("school_steps", "corner-0.40", "already-0.35", 0.59, dict(fade=0.05, fadein=0.05)),
        ("hollow_night", "corner-0.60", "got2+1.30", 0.40, dict(fade=0.03, fadein=0.5)), ("breath_in", "got2-0.10", "got2+0.95", 0.60, dict(loop=False, fadein=0.10, fade=0.1)), once("shears_fast", "got2+0.80", 0.8, 1.15),
        ("lamp_buzz", "d1-0.15", "d2-0.15", 0.17, dict(fade=0.05, fadein=0.05)), ("higurashi", "d1-0.15", "d2-0.15", 0.18, dict(fade=0.05, fadein=0.05, start=4.0)),
        ("lamp_buzz", "d2-0.15", "d3-0.15", 0.12, dict(fade=0.05, fadein=0.05)), ("higurashi", "d2-0.15", "d3-0.15", 0.42, dict(fade=0.05, fadein=0.8, start=7.0)), ("wool_coat", "d2+0.05", "d2+1.4", 0.50, dict(loop=False, fadein=0.05, fade=0.3)), ("wool_coat", "ever-0.33", "ever+0.8", 0.35, dict(loop=False, fadein=0.05, fade=0.3)),
        ("school_steps", "d3-0.15", "dont-0.20", 0.49, dict(fade=0.03, fadein=0.03)), ("school_steps", "dont-0.20", "walk2-0.20", 0.75, dict(fade=0.03, fadein=0.03)), ("school_steps", "walk2-0.20", "d4-0.15", 0.36, dict(fade=0.03, fadein=0.03)), ("higurashi", "d3-0.15", "d4-0.15", 0.40, dict(fade=0.05, fadein=0.05, start=2.5)),
        once("slide_door", "d4-0.18", 1.3, 1.05), ("higurashi", "d4-0.15", "d4+0.35", 0.28, dict(fade=0.2, fadein=0.05)), once("screw_lock", "lock-0.05", 1.5, 0.42),
        ("pot_simmer", "mom-0.40", "end", 0.42, dict(fade=0.02, fadein=0.05)), ("kitchen_clock", "mom-0.40", "end", 0.20, dict(fade=0.02, fadein=0.05)), ("sari_move", "mask-0.80", "mask+0.6", 0.45, dict(loop=False, fadein=0.05, fade=0.3)),
        once("shears_slow", "coat-0.42", 1.1, 0.30), once("mask_cloth", "end-1.00", 1.0, 0.75),
    ],
    sound=dict(drone=[(0, 0.45), ("both", 0.7), ("a2", 0.3), ("because", 0.6), ("teachers", 0.3), ("a3", 0.4), ("own", 1.1), ("so", 0.7), ("c1", 0.9), ("w1", 0.5), ("no+0.8", 1.0), ("never", 0.8), ("w1b", 0.5), ("now", 0.9), ("got1", 1.5), ("got1+1.40", 1.9), ("rw1", 0.1), ("b1", 0.4), ("closer", 1.2), ("c2", 0.9),
                      ("w2", 1.0), ("nobody", 0.5), ("already", 1.1), ("got2", 1.7), ("got2+1.25", 1.9), ("rw2", 0.1), ("d1", 0.6), ("d2", 0.3), ("ever", 0.2), ("d3", 0.4), ("walk2", 0.3), ("d4", 0.2), ("mom", 0.0), ("mask-0.4", 0.0), ("mask", 1.0), ("q3", 1.2), ("d5", 0.4), ("but", 0.9), ("coat", 1.3), ("end", 0.8)],
               booms=[("both+0.62", 0.40), ("own-0.02", 0.62), ("no+0.80", 0.50), ("got1+0.10", 0.62), ("closer-0.02", 0.60), ("already-0.18", 0.62), ("got2+0.05", 0.50), ("mask+0.02", 0.55), ("coat-0.05", 0.55)],
               heart=[("c1", "c1_e"), ("c2", "c2_e"), ("run", "corner"), ("d1", "d2-0.2")], sting=[]),
    say=[
        dict(id="q1", text="Am I... pretty?", voice="mask", pre=0.30, post=0.45, marks={"pretty": "pretty"}),
        dict(id="a1", text="Careful. There are two answers. And both of them are wrong.", post=0.55, marks={"two": "two", "both": "both"}),
        dict(id="a2", text="In nineteen seventy-nine, kids in Japan stopped walking home alone because of her. Their teachers walked them home in groups.", post=0.55, marks={"kids": "kids", "because": "because", "teachers": "teachers", "groups": "groups"}),
        dict(id="a3", text="But tonight, you're on your own. So. Is she?", post=0.25, marks={"tonight": "tonight", "own": "own", "so": "So", "isshe": "Is"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="Say no... and you never make it home.", post=0.45, marks={"no": "no", "never": "never"}),
        dict(id="w1b", text="But if you say yes...", post=0.75, marks={"yes": "yes"}),
        dict(id="q2", text="Even now?", voice="mask", post=0.10, marks={"now": "now"}),
        dict(id="got1", hold=2.0),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="She asks you again. And she's closer now.", pre=1.7, post=0.45, marks={"asks": "asks", "closer": "closer"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You run. You look back, and nobody's there. You turn the corner... and she's already there.", post=0.5, marks={"run": "run", "look": "look", "nobody": "nobody's", "corner": "corner", "already": "already"}),
        dict(id="got2", hold=1.9),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="So you look her in the eye, and you say... \"So-so.\"", pre=1.7, post=1.15, marks={"eye": "eye", "say": "say", "soso": "So-so"}),
        dict(id="d2", text="And she stops. Because nobody has ever told her that. She has to think about it.", post=0.5, marks={"stops": "stops", "ever": "ever", "think": "think"}),
        dict(id="d3", text="And while she's thinking... you walk away. You don't run. You walk.", post=0.7, marks={"thinking": "thinking", "away": "away", "dont": "don't", "walk2": "walk@2"}),
        dict(id="d4", text="You get home. You lock the door. And there's your mom, at the stove. She has a cold, so she's wearing a mask.", post=0.7, marks={"home": "home", "lock": "lock", "mom": "mom", "stove": "stove", "cold": "cold", "mask": "mask"}),
        dict(id="q3", text="How do I look?", voice="mom", post=0.7, marks={"look3": "look"}),
        dict(id="d5", text="You almost say it. Beautiful, Mom. But your mom... doesn't own a red coat.", post=2.0, marks={"almost": "almost", "beautiful": "Beautiful", "but": "But", "own2": "own", "coat": "coat"}),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
