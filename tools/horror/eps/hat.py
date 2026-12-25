"""Nightmare Minutes EP60, told: He Won't Take Off His Hat. It Isn't a Hat (after the boto of the Amazon). No gore."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

PEND = 12.35                                                    # where the two of them stop on the pier


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            k = ease(t, a, b)
            return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return keys[-1][1]


SHOTS = (("0", "a2-0.12", "hook"), ("a2-0.12", "b1-0.15", "brim"), ("b1-0.15", "b2-0.15", "river"), ("b2-0.15", "b3-0.15", "lift"), ("b3-0.15", "c1-0.15", "uncle"),
         ("c1-0.15", "boat-0.15", "late"), ("boat-0.15", "c2-0.15", "wet"), ("c2-0.15", "c3-0.15", "dance"), ("c3-0.15", "two-0.15", "one"), ("two-0.15", "three-0.15", "two"), ("three-0.15", "d1-0.15", "three"),
         ("d1-0.15", "d2-0.15", "belt"), ("d2-0.15", "d3-0.15", "shoes"), ("d3-0.15", "e1-0.15", "dark"), ("e1-0.15", "e2-0.15", "pull"), ("e2-0.15", "ray-0.15", "held"), ("ray-0.15", "e3-0.15", "leap"),
         ("e3-0.15", "e4-0.15", "hole"), ("e4-0.15", "gone-0.15", "bow"), ("gone-0.15", "u1-0.15", "gone"), ("u1-0.15", "f1-0.15", "got"), ("f1-0.15", "all-0.12", "sis"), ("all-0.12", "f2-0.15", "laugh"),
         ("f2-0.15", "f3-0.15", "music"), ("f3-0.15", "f4-0.15", "box"), ("f4-0.15", "tip-0.15", "next"), ("tip-0.15", "end", "band"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T("end")


# ---------------------------------------------------------------- the cameras
def _camera():
    A = {
        "hook": (((-0.30, -6.05, 1.64), (0.02, -0.70, 1.42), 36), ((-0.05, -4.25, 1.60), (0.02, -0.75, 1.50), 38)),
        "brim": (((-0.42, -1.72, 1.66), (0.02, -0.80, 1.765), 46), ((-0.24, -1.52, 1.70), (0.02, -0.80, 1.790), 52)),
        "river": (((-12.5, 15.0, 3.4), (0.4, -3.2, 1.3), 42), ((-8.6, 12.4, 2.6), (0.4, -3.2, 1.2), 42)),
        "lift": (((-0.22, -2.95, 1.78), (0.02, -0.75, 1.46), 36), ((-0.12, -2.50, 2.02), (0.02, -0.75, 1.44), 38)),
        "uncle": (((0.30, -4.35, 1.58), (-0.10, -1.60, 1.30), 40), ((0.22, -3.35, 1.62), (-0.02, -1.60, 1.46), 44)),
        "late": (((0.16, -1.30, 1.62), (0.0, 11.0, 1.05), 56), ((0.05, 0.90, 1.60), (0.0, 11.0, 1.15), 60)),
        "wet": (((0.62, 14.7, 1.55), (0.02, 9.6, -0.05), 34), ((0.42, 14.2, 1.40), (0.0, 8.8, 0.15), 34)),
        "one": (((-1.9, -5.6, 1.60), (0.05, -3.0, 1.18), 32), ((-1.45, -5.5, 1.60), (0.05, -3.0, 1.22), 33)),
        "two": (((1.70, -4.35, 1.56), (0.02, -3.0, 1.36), 38), ((1.62, -4.20, 1.56), (0.02, -3.0, 1.38), 39)),
        "three": (((0.78, -2.12, 1.70), (0.0, -3.12, 1.56), 40), ((0.66, -2.18, 1.70), (0.0, -3.12, 1.58), 44)),
        "belt": (((-0.20, -3.72, 1.22), (0.0, -2.78, 1.12), 40), ((-0.02, -3.24, 1.06), (0.030, -2.77, 1.015), 50)),
        "shoes": (((0.42, -3.62, 0.42), (0.0, -2.68, 0.10), 38), ((0.30, -3.32, 0.24), (0.02, -2.70, 0.07), 44)),
        "dark": (((0.22, -1.90, 1.62), (0.0, 6.0, 1.10), 40), ((0.12, 0.95, 1.60), (0.0, 9.5, 1.10), 44)),
        "held": (((0.10, 11.05, 1.60), (0.10, 11.62, 0.86), 27), ((0.10, 11.08, 1.57), (0.10, 11.62, 0.86), 29)),
        "leap": (((-0.30, 11.10, 1.62), (0.40, 11.70, 1.02), 28), ((-0.30, 11.15, 1.62), (1.62, 12.60, -0.75), 33)),
        "hole": (((0.02, PEND - 0.66, 2.16), (0.13, PEND - 0.02, 1.76), 40), ((0.06, PEND - 0.50, 2.14), (0.13, PEND - 0.02, 1.77), 48)),
        "bow": (((-0.95, 8.95, 1.58), (-0.05, 12.4, 1.05), 36), ((-0.80, 9.30, 1.56), (0.02, 12.6, 0.95), 37)),
        "gone": (((0.10, 12.1, 1.72), (0.35, 16.4, -0.70), 30), ((0.10, 12.3, 1.70), (0.35, 16.4, -0.75), 31)),
        "got": (((0.18, 11.6, 1.60), (-0.05, 6.0, 1.38), 38), ((0.12, 11.3, 1.60), (-0.05, 8.7, 1.50), 40)),
        "sis": (((0.25, 10.05, 1.52), (-0.28, 11.55, 1.42), 44), ((0.20, 10.20, 1.52), (-0.28, 11.55, 1.44), 47)),
        "laugh": (((-0.85, 11.95, 1.56), (0.06, 9.45, 1.42), 36), ((-0.74, 11.75, 1.56), (0.06, 9.45, 1.43), 37)),
        "music": (((0.02, 10.55, 1.52), (-0.28, 11.55, 1.45), 52), ((-0.02, 10.68, 1.52), (-0.28, 11.55, 1.46), 56)),
        "box": (((-0.42, 10.95, 1.44), (0.10, 9.0, 1.22), 40), ((-0.36, 10.60, 1.42), (0.08, 9.0, 1.24), 44)),
        "next": (((-0.66, 8.50, 1.57), (0.20, 9.13, 1.50), 38), ((-0.56, 8.55, 1.58), (0.20, 9.12, 1.53), 42)),
        "band": (((0.25, -1.55, 1.60), (-0.30, -7.5, 1.55), 34), ((-0.36, -5.05, 1.72), (-0.42, -7.5, 1.77), 42)),
    }
    out = []
    for a, b, n in SHOTS:
        if n == "dance":                                        # round the two of them, against their turn
            for k in range(5):
                u = k / 4
                g = -0.95 + 1.30 * u
                p = (2.75 * math.sin(g), -3.1 - 2.75 * math.cos(g), 1.60 - 0.10 * u)
                out.append((f"c2{-0.15 + 5.15 * u:+.3f}", *look(p, (0.0, -3.1, 1.24), 33, *(() if k else ("cut",)))))
        elif n == "pull":
            out += [("e1-0.15", *look((0.30, 8.60, 1.63), (0.05, PEND, 1.45), 36, "cut")), ("came+0.30", *look((0.24, 11.02, 1.64), (0.12, PEND, 1.66), 38)), ("pulled-0.05", *look((0.22, 11.36, 1.66), (0.14, PEND, 1.72), 40)), ("e2-0.15", *look((0.20, 11.28, 1.66), (0.13, PEND, 1.68), 40))]
        elif n == "leap":
            p, q = A[n]
            out += [(a, *look(*p, "cut")), ("ray+0.45", *look((-0.30, 11.12, 1.62), (0.95, 12.10, 0.70), 29)), ("ray+1.15", *look((-0.30, 11.14, 1.62), (1.60, 12.58, -0.70), 32)), (b, *look(*q))]
        else:
            p, q = A[n]
            out += [(a, *look(*p, "cut")), (b, *look(*q))]
    return out


def build(st):
    import bpy
    import birch as BI
    import boto as M
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 900
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it (and as the river shows it), and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    nt.links.new(mx.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.vil = M.Aldeia(m, random.Random(4))
    st.luz = M.Luz(m, sc, st.vil.fire_at)
    st.got, st.make = {}, dict(                                 # the people are only made when a shot shows them
        bo=lambda: M.Boto(m), mo=lambda: M.Moca(m), ti=lambda: M.Tio(m), band=lambda: M.Band(m), povo=lambda: M.Povo(m, 4), men=lambda: M.homens(m),
        hl=lambda: M.myhand("hl", m, -1), hr=lambda: M.myhand("hr", m, 1), boil=lambda: M.Boil(m), dorso=lambda: M.Dorso(m), sopro=lambda: M.Sopro(m))
    st.way = [(0.10 * s, PEND + 0.50 - 0.58 * i, math.pi + 0.10 * s, s, 1.12 - 0.045 * i) for i, s in enumerate((1, -1) * 7)]
    st.ras = M.Rastro(m, st.way)
    st.marks = sorted([o for o in bpy.data.objects if o.name.startswith("b_mark")], key=lambda o: -o.location.y)
    st.dr = M.E.Specks("b_drip", 60, m["dropw"] if "dropw" in m else m.setdefault("dropw", M.Q.gloss(M.D.mat("b_dropw", (0.340, 0.400, 0.440), 0.05), 0.05, 0.9)), 0.0042, 3, 1.0)
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.hero = V3((0, 0, 1.5))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 48
    calm()
    return sc


def calm():
    import bpy
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


WARM, MOON, TEAL = (1.0, 0.70, 0.40), (0.60, 0.76, 1.0), (0.42, 0.72, 0.86)


def animate(st, f):
    import bpy
    import birch as BI
    import boto as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u, M4 = t - t0, f["cam"]
    CM, cam = M4.to_3x3(), M4.translation.copy()
    L, Dv = (lambda x, y, z: M4 @ V3((x, y, z))), (lambda x, y, z: CM @ V3((x, y, z)))    # noqa: E731
    at = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    blink = 1 - max(0.0, 1 - abs((t % 3.9) - 2.1) / 0.09)
    away = {"bo": lambda q: q.hide(), "mo": lambda q: [setattr(q.root, "matrix_world", M.FAR)] + [a.hide() for a in q.arms], "ti": lambda q: q.hide(), "band": lambda q: q.hide(), "povo": lambda q: q.hide(), "men": lambda q: [a.hide() for a in q], "hl": lambda q: q.place(), "hr": lambda q: q.place(),
            "boil": lambda q: q.set(None), "dorso": lambda q: q.set(), "sopro": lambda q: q.set()}
    for k, q in st.got.items():
        away[k](q)

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            away[k](st.got[k])
            calm()
        return st.got[k]
    for a in st.area:
        a.data.energy = 0
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731
    st.dr.set(None)
    for o in st.marks:
        o.hide_render = True
        for c in o.children:
            c.hide_render = True
    # a warm night in June: the moon over the river, the party under the lamps
    onpier = w in ("late", "wet", "dark", "pull", "held", "leap", "hole", "bow", "gone", "got", "sis", "laugh", "music", "box", "next")
    st.sky((0.030, 0.052, 0.078), (0.008, 0.015, 0.032), 1.0), BI.mist((0.030, 0.045, 0.055))
    st.sun.data.energy, st.sun.data.color = (1.05, MOON) if onpier else (0.35, MOON)
    st.sun.matrix_world = V3((-0.28, -0.75, -0.58)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.amb.default_value, st.sc.view_settings.exposure = (1.7, 0.95) if onpier else (1.6, 0.80)
    st.vil.set(t, M4, 0.55, stars=0.8)
    st.luz.set(t, cam, 1.0, 1.0)
    hero = V3((0, -3, 1.5))

    def party(spots, on=True, tip=0.0, look=None, eyes=0.0, ripple=0.35):
        """Couples who turn slowly under the flags, and the six men on the stage behind them."""
        p = need("povo")
        for i, (x, y, a, ph) in enumerate(spots):
            p.couple(i, x, y, a + 0.30 * t * (1 if i % 2 else -1), ph, t)
        if on:
            b = need("band")
            b.set(t, True, tip, 2, ripple, look)
            if eyes > 0:
                for i, q in enumerate(b.men):
                    k = ease(eyes, 0.10 * i, 0.10 * i + 0.30)
                    q.hat.set(q.crown(), t + 0.37 * i, 1.0, ripple, k, 0.25 * k)
    if w in ("hook", "brim"):
        party(((-0.98, -2.15, 0.4, 0.0), (1.05, -2.50, 2.0, 0.6), (-1.75, -3.9, 3.7, 1.1), (1.95, -4.3, 5.0, 0.3)) if w == "hook" else (), on=False)
        b = need("bo")
        X = at(0.02 + 0.012 * S(0.9 * t), -0.78, 0.05 * S(0.7 * t))
        op = ease(t, T("isnt+0.05"), T("isnt+0.55")) if w == "brim" else 0.0
        b.pose(X, t, ripple=0.75, face=dict(nod=0.02, yaw=0.0, lids=0.86 * blink, smile=0.30), hands=(("swing", 0.03 * S(t)), ("swing", -0.03 * S(t))), nod=0.05)
        b.hat.set(b.crown(), t, 1.0, 0.75 if w == "hook" else 1.0, op, 0.45 * op, gaze=(0.35 * op, 0.0))
        hero = b.eye + V3((0, 0, 0.08 if w == "brim" else 0.0))
        F(0, (-1.3, -2.6, 2.1), (0, -0.78, 1.4), 0.9, 30 if w == "hook" else 17, WARM)
        F(1, (1.2, 0.8, 2.2), (0, -0.78, 1.5), 0.7, 36, MOON)
        if w == "brim":
            F(2, (0.55, -1.9, 1.75), (0, -0.80, 1.78), 0.5, 5.0, (1.0, 0.82, 0.60))
    elif w == "river":
        party(((-1.5, -2.2, 0.5, 0.0), (1.3, -2.9, 2.2, 0.7), (-1.0, -4.6, 3.9, 1.2), (1.9, -4.9, 5.2, 0.3)))
        st.sc.view_settings.exposure = 1.25
        st.luz.set(t, cam, 1.7, 1.0)
        hero = V3((0.2, -2.5, 1.0))
    elif w == "lift":
        for i, (x, y, a) in enumerate(((0.02, -0.75, 0.0), (-0.66, 0.10, 0.10), (0.70, 0.35, -0.12))):
            g = need("men")[i]
            k0, k1 = ((T("lift-0.35"), T("lift+0.35")), (T("lift+0.55"), T("lift+1.25")), (T("b2_e+0.05"), T("b2_e+0.8")))[i]
            up = ease(t, k0, k1)
            if i == 0:
                up *= 1 - ease(t, T("b2_e-0.05"), T("b2_e+0.55"))
            bow = ease(t, T("top-0.45"), T("top+0.10")) * (1 - ease(t, T("b2_e-0.25"), T("b2_e+0.25"))) if i == 0 else 0.55 * ease(t, k1 - 0.2, k1 + 0.4)
            X = at(x, y, a)
            kw = dict(face=dict(nod=0.62 * bow, lids=0.90 * blink - 0.4 * bow, smile=(0.85, 0.6, 0.5)[i], yaw=(0.0, 0.18, -0.14)[i]), nod=0.40 * bow, lean=0.26 * bow)
            g.pose(X, hands=(None, ("swing", 0.0)), **kw)
            on = g.crown()
            off = X @ tr((-0.345, -0.300, 1.500)) @ rot(-0.35, 4, "Y") @ rot(-0.55, 4, "X")
            q0, q1 = on.to_quaternion(), off.to_quaternion()
            H = tr(on.translation.lerp(off.translation, up) + V3((0, 0, 0.10 * S(PI * up)))) @ q0.slerp(q1, up).to_matrix().to_4x4()
            R = H.to_3x3().normalized()
            grab = ease(t, k0 - 0.55, k0 - 0.05)
            hold = G(H @ V3((-0.198, -0.062, -0.040)), R @ V3((0.93, 0.12, 0.30)), R @ V3((0.25, 0.05, -0.97)) * -1)
            hang = X @ G(V3((-0.265, -0.030, 0.83)), V3((0.04, -0.12, -1)), V3((1, 0.0, 0)))
            g.g.hands[0].set((0.55, 0.60, 0.64, 0.70), 0.35)
            g.pose(X, hat=H, hands=(M.KH.blend(hang, hold, grab), ("swing", 0.0)), **kw)
        hero = V3((0.02, -0.85, 1.55))
        F(0, (-1.2, -2.9, 2.2), (0, -0.7, 1.5), 0.9, 34, WARM), F(1, (1.3, 0.9, 2.3), (0, -0.4, 1.5), 0.7, 34, MOON), F(2, (0.9, -2.3, 2.6), (0, -0.7, 1.6), 0.7, 12, (1.0, 0.84, 0.62))
    elif w == "uncle":
        party(((1.35, -0.75, 2.2, 0.7),), on=False)
        g = need("ti")
        k = ease(t, T("uncle-0.15"), T("uncle+0.45"))
        tap = ease(t, T("uncle+0.05"), T("uncle+0.55"))
        X = at(-0.12, -1.60, 0.98)
        g.pose(X, hands=(None, ("swing", 0.03)))
        c = g.h.head.matrix_world @ V3((-0.020, -0.012, 0.118))
        R = X.to_3x3()
        beat = 0.030 * abs(S(PI * (t - T("uncle+0.55")) / 0.34)) if T("uncle+0.55") < t < T("uncle+1.57") else 0.0
        up = G(c + V3((0, 0, 0.012 + beat)) + R @ V3((-0.135, -0.040, 0.030)), R @ V3((0.93, 0.18, 0.06)), R @ V3((0.05, 0.06, -1.0)))
        hang = X @ G(V3((-0.255, -0.030, 0.80)), V3((0.04, -0.12, -1)), V3((1, 0.0, 0)))
        g.g.hands[0].set(tuple(a * (1 - tap) + b * tap for a, b in zip((0.30, 0.34, 0.38, 0.44), (0.16, 0.20, 0.26, 0.34))), 0.25)
        g.pose(X, face=dict(yaw=-0.85 * k, nod=0.04 + 0.05 * k, lids=0.92 * blink, smile=0.15 + 0.10 * k), turn=-0.10 * k, hands=(M.KH.blend(hang, up, tap), ("swing", 0.03)), nod=0.04, hint=(0.98, 0.25, -0.05 - 0.4 * (1 - tap)))
        hero = g.eye.copy()
        F(0, (0.6, -3.6, 2.2), (-0.1, -1.6, 1.4), 0.9, 30, WARM), F(1, (-1.4, -0.2, 2.2), (-0.1, -1.6, 1.4), 0.7, 34, MOON), F(2, (0.9, -2.6, 1.6), (-0.1, -1.6, 1.6), 0.5, 6, (1.0, 0.84, 0.62))
    elif w in ("late", "wet"):
        b = need("bo")
        s = 1.05 * (t - T("c1-0.15"))
        y = 12.1 - s if w == "late" else 10.35 - 1.05 * u
        X = at(0.02, y, 0.0)
        b.pose(X, t, ripple=0.8, walk=s + 0.3, nod=0.10, face=dict(lids=0.85, smile=0.28))
        hero = V3((0.02, y, 1.4 if w == "late" else 0.6))
        for o in st.marks:                                      # what his shoes have left behind him
            if o.location.y > y + 0.16:
                o.hide_render = False
                for c in o.children:
                    c.hide_render = False
        if w == "late":
            F(0, (-1.2, y - 1.8, 2.0), (0, y, 1.3), 0.9, 15, WARM), F(1, (1.0, y + 1.6, 2.5), (0, y, 1.4), 0.7, 60, MOON)
        else:
            party(((-1.2, -2.6, 0.5, 0.0), (1.3, -2.2, 2.2, 0.7)), on=False)
            F(0, (0.9, y + 2.4, 2.6), (0, y + 1.0, 0.2), 0.8, 34, MOON), F(1, (-1.4, 13.2, 1.9), (0, 11.0, 0.0), 0.7, 16, TEAL)
    elif w in ("dance", "one", "two", "three"):
        b = need("bo")
        a = {"dance": -0.9 + 0.42 * u, "one": -1.35 + 0.30 * u, "two": 0.25 + 0.30 * u, "three": 0.62 + PI + 0.16 * u}[w]
        X = at(0.0, -3.1, a)
        rip = {"dance": 0.8, "one": 0.7, "two": 0.9, "three": 1.0}[w]
        his = dict(nod=0.10, yaw=0.06 * S(0.8 * t), lids=0.80 * blink, smile=0.32)
        if w == "dance":
            p = need("povo")
            party(((-1.75, -1.75, 0.5, 0.0), (1.80, -2.1, 2.2, 0.7), (2.75, -4.3, 3.9, 1.2)), on=False)
            M.lead(b, p.lad[3], X, t, ripple=rip, his=his, hers=dict(yaw=0.10, nod=-0.05, lids=0.95, smile=0.45), lady=True)
        else:
            s = need("mo")
            s.tread(None)
            party({"one": ((-1.6, -1.6, 0.5, 0.0), (1.75, -1.9, 2.2, 0.7), (1.9, -4.6, 3.9, 1.2)), "two": ((-1.7, -2.0, 0.5, 0.0), (-1.1, -4.9, 2.2, 0.7)), "three": ((-1.0, -5.1, 2.2, 0.7),)}[w], on=False)
            M.lead(b, s, X, t, gap=0.195 if w != "three" else 0.225, ripple=rip, his=his, hers=dict(yaw=-0.42 if w != "three" else -0.10, nod=-0.06, lids=0.98, smile=0.42 if w != "three" else 0.20, gaze=(0, 6 if w != "three" else 12)))
        st.luz.set(t, cam, {"dance": 1.0, "one": 1.0, "two": 0.85, "three": 0.65}[w], {"dance": 1.0, "one": 1.0, "two": 0.75, "three": 0.5}[w])
        hero = V3((0, -3.1, 1.45)) if w != "three" else need("mo").eye.copy()
        F(0, tuple(cam + Dv(-0.7, 0.55, 0.0)), (0, -3.1, 1.35), 0.9, 22 if w != "three" else 5.5, WARM), F(1, (0.6, -0.6, 2.4), (0, -3.1, 1.5), 0.7, 26, MOON)
    elif w in ("belt", "shoes"):
        b, s = need("bo"), need("mo")
        party(((-1.7, -1.2, 0.5, 0.0), (1.6, -1.0, 2.2, 0.7)), on=False)
        ey = ease(t, T("back-0.10"), T("back+0.22")) * (1 - 0.9 * (abs(t - T("back+0.95")) < 0.07)) if w == "belt" else 0.0
        br = 0.0
        if w == "shoes":                                        # the covers open and close, first one shoe, then both
            q = t - T("breath-0.50")
            br = max(0.0, S(2 * PI * q / 1.25)) ** 1.3 if q > 0 else 0.0
        X = at(0.0, -2.65, 0.02)
        hj = V3((-0.330, -2.70, 0.92))
        b.g.hands[0].set((0.42, 0.45, 0.48, 0.55), 0.35), b.g.hands[1].set((0.26, 0.30, 0.34, 0.40), 0.25)
        d = b.ee.matrix_world.translation if hasattr(b, "ee") else V3((0, 0, 0))
        b.pose(X, t, ripple=0.8, belt=(ey, 0.0), gill=br, face=dict(lids=0.85, smile=0.3), hands=(G(hj + V3((0.030, 0.0, 0.075)), V3((-0.12, -0.05, -1)), V3((-1, 0.05, 0.12))), ("swing", 0.02)))
        d = cam - b.ee.matrix_world.translation                 # it looks straight at me
        b.eb.rotation_euler = (math.atan2(d.z, math.hypot(d.x, d.y)) * -0.8 * ey, 0.0, math.atan2(d.x, -d.y) * ey + 0.35 * (1 - ey))
        s.tread(None)
        s.pose(at(-0.66, -2.62, -0.10), sit=False, hands=(None, G(hj + V3((-0.030, 0.0, 0.080)), V3((0.12, -0.05, -1)), V3((1, 0.05, 0.12)))), yaw=0.5, lids=0.95, smile=0.4)
        hero = V3((0.03, -2.78, 1.0)) if w == "belt" else V3((0.10, -2.78, 0.06))
        if w == "belt":
            F(0, (-0.75, -3.9, 1.75), (0.0, -2.75, 1.05), 0.6, 10, WARM), F(1, (0.7, -3.6, 1.3), (0.02, -2.75, 1.0), 0.4, 3.0, TEAL)
        else:
            F(0, (-0.7, -3.7, 1.2), (0.0, -2.7, 0.05), 0.6, 11, WARM), F(1, (0.9, -3.3, 0.6), (0.05, -2.7, 0.05), 0.4, 3.5, TEAL)
    elif w == "dark":
        b, s = need("bo"), need("mo")
        v = 0.92
        y = 2.0 + v * u
        for q, x, i, n in ((b, 0.30, 1, -1), (s, -0.30, 0, 1)):
            pass
        j = V3((0.0, y + 0.03, 0.90))
        for q in b.g.hands:
            q.set((0.45, 0.48, 0.52, 0.58), 0.35)
        s.arms[0].h.set((0.45, 0.48, 0.52, 0.58), 0.35)
        kw = M.stride(v * u, b.K)
        sw = kw.pop("hands")
        b.pose(at(0.30, y, PI), t, ripple=0.8, face=dict(yaw=0.20, lids=0.9), hands=(sw[0], G(j + V3((0.026, 0.0, 0.070)), V3((-0.10, 0.08, -1)), V3((-1, 0, 0.10)))), **kw)
        s.tread(v * u)
        s.pose(at(-0.30, y, PI, 0.012 * abs(S(2 * PI * v * u / 0.86))), sit=False, hands=(G(j + V3((-0.026, 0.0, 0.074)), V3((0.10, 0.08, -1)), V3((1, 0, 0.10))), None), yaw=-0.35, lids=0.95, smile=0.35)
        hero = V3((0, y, 1.4))
        g = max(0.0, 1 - ease(t, T("nolight-1.2"), T("nolight+0.9")))
        F(0, (-0.3, y - 2.6, 2.3), (0, y, 1.2), 0.9, 26 * g + 3, WARM), F(1, (1.0, y + 1.8, 2.6), (0, y, 1.4), 0.7, 34, MOON)
    elif w in ("pull", "hole", "bow"):
        b, s = need("bo"), need("mo")
        x = 0.13
        if w == "bow":
            tn = ease(t, t0, T("e4+0.75"))                      # he turns to her, bows, takes one step back
            bw = ease(t, T("bowed-0.40"), T("bowed+0.25")) * (1 - ease(t, T("bowed+0.85"), T("stepped-0.25")))
            go = T("stepped+0.05")
            k = ease(t, go - 0.35, go + 0.10)
            fall = max(0.0, t - go)
            z = -4.9 * fall * fall
            X = at(x + 0.02 * k, PEND + 0.10 + 0.62 * k, PI + (PI - 0.42) * tn, z)
            R = X.to_3x3()
            hang = X @ G(V3((-0.265, -0.030, 0.83)), V3((0.04, -0.12, -1)), V3((1, 0.0, 0)))
            b.g.hands[0].set((0.16, 0.18, 0.20, 0.26), 0.25)
            q = max(bw, 0.0)
            if z > -3.2:
                b.g.pose(X, lean=0.62 * bw)                     # the hand lies on his heart, also while he bends
                Tb = b.g.T.copy()
                Rb = Tb.to_3x3().normalized()
                chest = G(Tb @ V3((-0.075, -0.205, 1.085)), Rb @ V3((0.88, 0.02, 0.40)), Rb @ V3((0.10, 0.99, 0.0)))
                b.pose(X, t, hat=False, lean=0.62 * bw, nod=0.05 + 0.25 * bw, hands=(M.KH.blend(hang, chest, ease(q, 0, 0.6)) if q < 1 else chest, ("swing", 0.05)), face=dict(lids=0.85 - 0.4 * bw, smile=0.34),
                       feet=((-0.095, 0.01, 0, 0), (0.095, -0.02 + 0.10 * S(PI * k), 0.09 * S(PI * k) if k < 1 else 0.0, 0)))
            s.tread(None)
            s.pose(at(-0.60, PEND - 0.30, PI - 0.95), sit=False, yaw=-0.12, nod=0.02 + 0.10 * bw, lids=1.0, smile=0.10)
            hero = V3((0.0, PEND, 1.3))
            bo_ = need("boil")
            bo_.set(t - go - 0.62, (x + 0.05, PEND + 0.80), 0.55, 0.0)
            F(0, (-1.4, 9.4, 2.4), (0, PEND, 1.2), 0.9, 40, WARM), F(1, (1.3, 14.2, 2.7), (0, PEND, 1.3), 0.7, 62, MOON), F(2, (0.45, 10.75, 1.95), (0.12, PEND + 0.3, 1.45), 0.6, 21, (1.0, 0.84, 0.68))
        else:
            X = at(x, PEND, PI)
            ln_ = 0.0 if w == "pull" else 0.10
            on = w == "pull"
            b.pose(X, t, hat=on, ripple=0.9, lean=ln_, face=dict(yaw=0.0, lids=0.85), hands=(("swing", 0.02), ("swing", -0.02)))
            s.tread(None)
            s.pose(at(-0.52, PEND + 0.06, PI), sit=False, yaw=-0.55 if on else -0.75, nod=0.02, lids=0.98, smile=0.35 if on else 0.0)
            hero = b.eye + V3((0, 0, 0.1))
            if on:
                tp = T("pulled+0.02")
                cr = b.crown()
                h = need("hr")
                kk = ease(t, tp, tp + 0.42)                     # it holds on for a moment, then lets go
                off = ease(t, tp + 0.34, tp + 0.78)
                stick = cr @ tr((0, 0.020 * kk, 0.004 * kk)) @ rot(-0.34 * kk, 4, "X")
                free = tr(L(0.030, -0.135, -0.480)) @ (CM.to_4x4() @ rot(-0.55, 4, "X") @ rot(PI, 4, "Y") @ rot(PI, 4, "Z"))
                q0, q1 = stick.to_quaternion(), free.to_quaternion()
                if q0.dot(q1) < 0:
                    q1.negate()
                H = tr(stick.translation.lerp(free.translation, off) + V3((0, 0, 0.05 * S(PI * off)))) @ q0.slerp(q1, off).to_matrix().to_4x4()
                b.hat.set(H, t, 1.0, 0.9 - 0.4 * kk, 0.0, 0.15 + 0.85 * ease(t, tp, tp + 0.5))
                R = H.to_3x3()
                grip = G(H @ V3((-0.040, 0.292, -0.030)), R @ V3((0.05, -0.97, 0.22)), R @ V3((0.0, -0.20, -0.98)) * -1)
                far = G(L(0.24, -0.46, -0.42), Dv(-0.25, 0.55, -0.80), Dv(-0.20, -0.82, -0.52))
                a = ease(t, T("came+0.25"), T("pulled-0.05"))
                h.set(tuple(0.26 + (c - 0.26) * ease(t, T("pulled-0.40"), T("pulled-0.02")) for c in (0.62, 0.66, 0.70, 0.76)), 0.40)
                h.place(M.KH.blend(far, grip, a) if a < 1 else grip)
                F(2, tuple(cam + Dv(-0.4, 0.5, 0.1)), tuple(b.eye), 0.5, 5.0, WARM)
            else:
                k = ease(t, T("opened-0.06"), T("opened+0.20")) * (1 - ease(t, T("closed-0.10"), T("closed+0.10")))
                b.hole.set(k)
                hp = b.h.head.matrix_world @ V3(b.hole.c.tolist())
                nn = (b.h.head.matrix_world.to_3x3() @ V3(b.hole.n.tolist())).normalized()
                need("sopro").set(tuple(cam), hp, nn + V3((0.35, 0.25, 0.2)), t - T("opened+0.06"))
                hero = hp
                F(2, (-0.9, PEND - 0.9, 2.7), tuple(hp), 0.5, 6.5, (1.0, 0.80, 0.58))
            F(0, (-1.3, PEND - 2.4, 2.3), (0, PEND, 1.4), 0.9, 24, WARM), F(1, (1.2, PEND + 1.6, 2.7), (0, PEND, 1.5), 0.7, 56 if on else 40, MOON)
    elif w in ("held", "leap"):
        b = need("bo")                                          # only the hat of him
        lp = T("ray+0.02")
        heavy = ease(t, T("heavy-0.10"), T("heavy+0.35"))
        mv = ease(t, T("moved-0.05"), T("moved+0.75"))
        go = max(0.0, t - lp)
        beat = 0.012 * S(9 * t) * mv
        c = L(0.0, -0.075 - 0.045 * heavy + beat, -0.60)
        flat = CM.to_4x4() @ rot(0.95 if w == "held" else 0.60, 4, "X") @ rot(PI, 4, "Z")
        H = tr(c) @ flat
        hs = [need("hl"), need("hr")]
        if w == "held":
            b.hat.set(H @ rot(0.05 * S(6 * t) * mv, 4, "Y"), t, 1 - 0.55 * mv, 0.4 + 0.5 * mv, ease(t, T("moved+0.10"), T("moved+0.45")), 1.0, 0.45 * mv, gaze=(0.0, -0.25))
            P = []
            for i in range(60):                                 # it drips
                q = (t * 1.15 + i * 0.377) % 1.0
                a = i * 2.4
                e = H @ V3((0.178 * C(a), 0.19 * S(a), 0.0))
                P.append((e.x, e.y, e.z - 4.9 * (q * 0.55) ** 2 if q < 0.99 else -300))
            import numpy as np
            st.dr.set(np.array(P), 0.0)
        else:
            k = min(1.0, go / 1.02)
            p0, p1 = c, V3((2.05, 12.80, M.WZ))
            p = p0.lerp(p1, k)
            p.z = p0.z + (p1.z - p0.z) * k + 1.35 * k * (1 - k) * 1.9
            d = p1 - p0
            yaw = math.atan2(d.x, -d.y)
            fly = tr(p) @ rot(yaw, 4, "Z") @ rot(-0.62 + 0.42 * k, 4, "X") @ rot(0.16 * S(5.2 * go), 4, "Y")
            big = 1 + 0.85 * ease(go, 0.05, 0.65)
            q0, q1 = H.to_quaternion(), fly.to_quaternion()
            if q0.dot(q1) < 0:
                q1.negate()
            e = ease(go, 0.0, 0.28)
            X = tr(fly.translation) @ q0.slerp(q1, e).to_matrix().to_4x4() @ Matrix.Scale(big, 4)
            b.hat.set(X if k < 1 else None, t, 0.45 * (1 - ease(go, 0.0, 0.25)), 0.5, 1.0, 1.0, 0.45 + 0.85 * e)
            need("boil").set(go - 1.0 if go > 1.0 else None, (2.05, 12.80), 1.0, 1.0)
            c = L(0.0, -0.105 - 0.05 * ease(go, 0, 0.4), -0.60)
        for h, s in zip(hs, (-1, 1)):                            # one hand on each side of the brim
            up = ease(go, 0.0, 0.30)
            wr = c + Dv(s * (0.196 + 0.05 * up), -0.075, 0.085)
            h.set((0.42 - 0.20 * up, 0.46 - 0.2 * up, 0.50 - 0.2 * up, 0.56 - 0.2 * up), 0.30)
            h.place(G(wr, Dv(-s * 0.42, 0.48, -0.77), Dv(-s * 0.72, 0.42, 0.55)))
        hero = c.copy() if w == "held" or go < 0.2 else V3((1.7, 12.5, -0.5))
        F(0, tuple(cam + Dv(-0.55, 0.65, 0.05)), tuple(c), 0.5, 5.5, WARM), F(1, tuple(cam + Dv(0.8, 0.8, -1.4)), tuple(c), 0.5, 13, MOON)
        if w == "leap":
            F(2, (3.3, 14.8, 2.6), (1.8, 12.7, -0.8), 0.9, 110, MOON)
    elif w == "gone":
        need("boil").set(u + 0.50, (0.18, PEND + 3.0), 0.8, 0.0)
        q = (t - T("gone+0.35")) / 1.45
        need("dorso").set((0.55, 16.6), 1.95, q)
        hero = V3((0.4, 16.2, M.WZ))
        F(0, (-2.2, 18.8, 2.4), (0.4, 16.4, -1.0), 0.9, 120, MOON), F(1, (-1.6, 12.5, 2.3), (0.4, 16.4, -1.0), 0.8, 60, (1.0, 0.78, 0.62))
    elif w == "got":
        g = need("ti")
        party(((-1.2, -2.6, 0.5, 0.0), (1.3, -2.2, 2.2, 0.7)), on=False)
        v = 2.8
        stop = T("u1+1.35")
        d = v * (u if t < stop - 0.5 else (stop - 0.5 - t0) + 0.5 * ease(t, stop - 0.5, stop + 0.35) * 0.9)
        y = 5.55 + d
        m_ = 1 - ease(t, stop - 0.35, stop + 0.25)
        kw = M.stride(d, 1.05, long=1.30, swing=2.2)
        sw = kw.pop("hands")
        X = at(-0.06, y, PI, 0.03 * abs(S(2 * PI * d / 1.30)) * m_)
        R = X.to_3x3()
        jaw = BI.talk(BI.words("hat", ("u1",)), t)
        if m_ < 1:
            for k in ("drop", "lean", "twist"):
                kw[k] *= m_
            kw["feet"] = tuple(tuple(a * m_ + b * (1 - m_) for a, b in zip(p, q)) for p, q in zip(kw["feet"], ((-0.10, 0.02, 0, 0), (0.10, -0.05, 0, 0))))
        up = ease(t, T("u1-0.05"), T("u1+0.35")) * (1 - ease(t, T("u1+1.30"), T("u1+1.95")))
        hands = []
        for i, s in enumerate((-1, 1)):
            hang = X @ G(V3((s * 0.275, -0.12 - 0.10 * m_ * s * S(2 * PI * d / 1.30), 0.90)), V3((-s * 0.04, -0.45, -0.9)), V3((-s, 0.0, 0)))
            hi = X @ G(V3((s * 0.335, -0.150, 1.80)), V3((s * 0.10, -0.12, 0.98)), V3((0, -0.99, -0.10)))
            hands.append(M.KH.blend(hang, hi, up))
            g.g.hands[i].set((0.12, 0.14, 0.16, 0.22) if up > 0.3 else (0.45, 0.5, 0.55, 0.6), 0.25)
        g.pose(X, face=dict(jaw=jaw * 0.9, smile=0.45, lids=0.95 * blink, nod=0.02), hands=tuple(hands), nod=0.04 - 0.05 * up, **kw)
        hero = g.eye.copy()
        F(0, tuple(cam + Dv(-0.7, 0.8, 0.2)), tuple(g.eye), 0.8, 11 + 5 * (cam - g.eye).length, (1.0, 0.92, 0.84)), F(1, (0.9, y - 1.8, 2.3), (0, y, 1.5), 0.7, 40, WARM)
    elif w in ("sis", "laugh", "music"):
        s = need("mo")
        s.tread(None)
        ha = 0.5 + 0.5 * S(2 * PI * t * 3.1)
        lf = {"sis": ease(t, T("f1-0.05"), T("f1+0.35")), "laugh": 1.0, "music": 1 - ease(t, T("f2-0.10"), T("f2+0.75"))}[w]
        X = at(-0.28, 11.55, 0.10)
        a = V3((0, 0, 0.012 * ha * lf))
        ht = X @ G(V3((-0.085, -0.255, 1.235)), V3((0.62, 0.40, 0.66)), V3((0.55, 0.70, -0.45)))
        s.arms[0].h.set((0.20, 0.24, 0.28, 0.34), 0.25)
        tn = ease(t, T("f2+0.55"), T("f2+1.15")) if w == "music" else 0.0
        s.pose(X @ tr(a), sit=False, lean=0.05 * lf + 0.02 * ha * lf, hands=(None if w == "music" else ht, None), yaw=0.12 - 0.05 * tn, nod=0.02 - 0.06 * lf * ha, tilt=0.06 * lf, lids=(0.72 + 0.28 * (1 - lf)) * blink if lf > 0.4 else 1.08, jaw=(0.62 + 0.38 * ha) * lf,
               smile=0.50 * lf, gaze=(-16 * tn, 0))
        hero = s.eye.copy()
        F(0, (0.9, 9.6, 2.0), tuple(s.eye), 0.6, 17, WARM), F(1, (-1.5, 13.2, 2.5), tuple(s.eye), 0.7, 44, MOON), F(2, tuple(cam + Dv(0.35, 0.2, 0)), tuple(s.eye), 0.4, 3.0, (1.0, 0.86, 0.70))
        if w == "laugh":
            g = need("ti")
            X = at(0.40, 9.20, PI + 0.52)
            party(((-1.2, -2.6, 0.5, 0.0), (1.3, -2.2, 2.2, 0.7)), on=False)
            g.pose(X, lean=-0.05 + 0.06 * ha, face=dict(jaw=0.50 + 0.45 * ha, smile=0.50, lids=0.70, nod=-0.06 - 0.12 * ha, yaw=0.10), hands=(("swing", 0.02), ("swing", 0.02)))
            s.pose(at(-0.36, 9.82, PI - 0.06) @ tr(a), sit=False, lean=0.05 + 0.03 * ha, hands=(None, None), yaw=0.10, nod=-0.08 * ha, lids=0.72, jaw=0.6 + 0.4 * ha, smile=0.48)
            hero = g.eye.copy()
            F(0, tuple(cam + Dv(-0.6, 1.1, 0.2)), tuple(g.eye.lerp(s.eye, 0.5) + V3((0, 0, 0.12))), 0.8, 21, (1.0, 0.78, 0.52)), F(1, (0.9, 7.4, 2.3), tuple(g.eye), 0.7, 40, WARM), F(2, (0, 0, 9), (0, 0, 0), 1, 0, WARM)
    elif w in ("box", "next"):
        g = need("ti")
        X = at(0.22, 9.15, 0.05 if w == "box" else -0.10)
        tn = ease(t, T("next-0.10"), T("next+0.95")) if w == "next" else 0.0
        fade = 1 - ease(t, T("f4+0.20"), T("next+0.40")) if w == "next" else 0.4
        g.pose(X, face=dict(yaw=(-0.72 + 0.62 * tn if w == "next" else 0.0), nod=0.02, lids=0.95 * blink + 0.12 * tn, smile=0.40 * fade, gaze=(0, 0)), hands=(("swing", 0.0), ("swing", 0.0)), nod=0.03)
        if w == "box":
            party(((-1.5, -2.4, 0.5, 0.0), (1.6, -2.2, 2.2, 0.7), (1.9, -4.7, 1.2, 0.2)))
            st.luz.set(t, cam, 1.7, 1.0)
            pull = ease(t, T("plays+0.35"), T("plays+1.15"))
            q = g.sa.root.matrix_world.translation
            d0, d1 = (q - cam).length, 17.0
            hero = cam + (M4.to_3x3() @ V3((0, 0, -1))) * (1 / ((1 - pull) / d0 + pull / d1))
            F(0, tuple(cam + Dv(-0.8, 0.8, 0.3)), tuple(q), 0.6, 9, (0.92, 0.90, 1.0)), F(1, (0.9, 7.6, 2.2), (0.2, 9.1, 1.3), 0.7, 30, WARM)
        else:
            hero = g.eye.copy()
            F(0, (0.5, 7.3, 2.0), tuple(g.eye), 0.6, 24, WARM), F(1, (0.9, 11.2, 2.4), tuple(g.eye), 0.7, 34, MOON), F(2, tuple(cam + Dv(-0.35, 0.4, 0.1)), tuple(g.eye), 0.5, 5.5, (1.0, 0.86, 0.74))
    else:                                                       # the stage
        tip = ease(t, T("tip+0.75"), T("tip+1.30"))
        ey = max(0.0, t - T("tip+1.95")) / 1.0
        party(((-1.45, -3.2, 0.5, 0.0), (1.25, -3.0, 2.2, 0.7), (-1.75, -5.2, 3.9, 1.2), (1.75, -5.4, 5.2, 0.3)), tip=tip, look=tuple(cam), eyes=ey, ripple=0.55)
        hero = V3((-0.42, -7.5, 1.7))
        F(0, (-0.9, -5.2, 2.6), (-0.4, -7.5, 1.5), 0.9, 26, WARM), F(1, (1.2, -5.3, 2.4), (0.6, -7.5, 1.5), 0.8, 14, (1.0, 0.8, 0.6))
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * {"brim": 1.6, "belt": 2.2, "shoes": 2.0, "hole": 2.4, "held": 2.0, "three": 1.3, "music": 1.3, "river": 4.0, "band": 1.6}.get(w, 1.0)
    bpy.context.view_layer.update()
    d.focus_distance = focus(st, f)


def focus(st, f):
    from mathutils import Vector as V3
    return max(0.16, -(f["cam"].inverted() @ V3(st.hero)).z)


def movers(st):
    import boto as M
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    g = st.got
    d = dict(him=g["bo"].parts(), hat=g["bo"].hat.objs(), sister=g["mo"].objs(), uncle=g["ti"].g.parts(), box=mesh(g["ti"].sa.root), my=mesh(g["hl"].root, g["hr"].root))
    return d, ("b_water", "b_river", "bo_r", "b_drip", "b_mk", "b_fire", "u_f")


ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
TUNE = 16.64                                                    # the tune goes round once in this time, and the dancers step with it
# from, how loud the accordion, how loud the others, everything above this is gone (behind walls of night)
MUSIC = (("0", 0.21, 0.22, None), ("a2-0.12", 0.14, 0.12, 2600), ("b1-0.15", 0.13, 0.10, 1700), ("b2-0.15", 0.16, 0.15, 4000), ("b3-0.15", 0.14, 0.12, 3000), ("c1-0.15", 0.10, 0.08, 900), ("c2-0.15", 0.21, 0.21, None), ("c3-0.15", 0.22, 0.22, None),
         ("two-0.15", 0.19, 0.18, 2800), ("three-0.15", 0.13, 0.11, 1300), ("d1-0.15", 0.10, 0.08, 900), ("d2-0.15", 0.08, 0.07, 750), ("d3-0.15", 0.10, 0.07, 900), ("e1-0.15", 0.06, 0.05, 700), ("e2-0.15", 0.045, 0.035, 600), ("e4-0.15", 0.055, 0.04, 700),
         ("u1-0.15", 0.08, 0.06, 1100), ("f2-0.15", 0.17, 0.10, 2300), ("f3-0.15", 0.27, 0.02, 6000), ("f4-0.15", 0.20, 0.0, 3400), ("tip-0.15", 0.30, 0.22, None), ("end", 0, 0, None))


def tune():
    """The tune runs through the whole film without ever missing a step; only the distance changes."""
    import dstage
    T = dstage.Clock(dict(slug="hat"))
    out = []
    for (a, f, g, lp), (b, *_) in zip(MUSIC, MUSIC[1:]):
        x, y = max(0.0, T(a) - 0.05), min(T("end"), T(b) + 0.05)
        t = x
        while t < y - 0.01:
            k = int(t / TUNE + 1e-6)
            z = min(y, (k + 1) * TUNE)
            for name, v in (("fole", f), ("forro", g)):
                if v:
                    out.append((name, f"{t:.4f}", f"{z:.4f}", v, dict(loop=False, start=max(0.0, t - k * TUNE), fadein=0.10 if t == x and t > 0 else 0.0, fade=0.10 if z == y else 0.0, **(dict(lp=lp) if lp else {}))))
            t = z
    return out


CAPS = [("a2-0.20", "b1-0.20", 1650), ("boat-0.15", "c2-0.15", 1130), ("d2-0.15", "d3-0.15", 1600), ("e2-0.15", "ray-0.15", 640), ("f3-0.15", "f4-0.15", 1560), ("f4-0.15", "tip-0.15", 1500)]
MIX = [
    ("party_feet", "0", "a2-0.12", 0.11, LOOP), ("crowd_low", "0", "a2-0.12", 0.07, LOOP), ("stove_fire", "0", "a2-0.12", 0.06, LOOP), ("brim_wave", "0.9", "3.3", 0.20, ONE),
    ("brim_wave", "a2-0.10", "a2+2.25", 0.26, ONE), ("eye_wet", "isnt+0.03", "isnt+0.70", 0.55, ONE), ("crowd_low", "a2-0.12", "b1-0.15", 0.05, LOOP),
    ("canal_night", "b1-0.15", "b2-0.15", 0.14, LOOP), ("stove_fire", "b1-0.15", "b2-0.15", 0.05, LOOP),
    ("crowd_low", "b2-0.15", "c1-0.15", 0.07, LOOP), ("mask_cloth", "lift-0.40", "lift+0.60", 0.30, ONE), ("mask_cloth", "lift+0.45", "lift+1.45", 0.22, ONE), ("wool_coat", "top-0.55", "top+1.40", 0.20, ONE),
    ("dust_pat", "uncle+0.58", "uncle+1.15", 0.20, ONE), ("dust_pat", "uncle+0.92", "uncle+1.49", 0.20, ONE), ("dust_pat", "uncle+1.26", "c1-0.15", 0.20, ONE),
    ("canal_night", "c1-0.15", "c2-0.15", 0.30, LOOP), ("wet_steps", "c1-0.10", "boat-0.15", 0.16, dict(loop=False, fade=0.1, fadein=0.05, lp=2400)), ("wet_steps", "boat-0.15", "c2-0.15", 0.30, dict(loop=False, fade=0.1, fadein=0.03)), ("hat_drip", "boat-0.15", "c2-0.15", 0.08, LOOP),
    ("party_feet", "c2-0.15", "three-0.15", 0.15, LOOP), ("crowd_low", "c2-0.15", "three-0.15", 0.07, LOOP), ("stove_fire", "c2-0.15", "d3-0.15", 0.05, LOOP), ("brim_wave", "three-0.10", "d1-0.10", 0.26, ONE), ("breath_in", "three+0.10", "d1-0.10", 0.10, dict(loop=False, fade=0.4, fadein=0.3)),
    ("satin_slip", "back-0.75", "back+0.30", 0.16, dict(loop=False, fade=0.3, fadein=0.1, lp=1800)), ("eye_wet", "back-0.10", "back+0.58", 0.62, ONE), ("eye_wet", "back+0.88", "d2-0.15", 0.25, ONE),
    ("gill_breath", "breath-0.50", "d3-0.15", 0.55, dict(loop=False, fade=0.1, fadein=0.01)),
    ("canal_night", "d3-0.15", "f3-0.15", 0.30, LOOP), ("walkway_steps", "d3-0.15", "e1-0.15", 0.16, dict(loop=False, fade=0.2, fadein=0.1)),
    ("walkway_steps", "e1+0.55", "came+0.40", 0.14, dict(loop=False, fade=0.3, fadein=0.1, lp=1500)), ("breath_in", "came+0.75", "pulled+0.10", 0.20, dict(loop=False, fade=0.3, fadein=0.3)), ("hat_peel", "pulled+0.02", "e2+0.10", 0.72, ONE),
    ("hat_drip", "e2-0.15", "ray-0.10", 0.17, LOOP), ("hat_alive", "moved-0.05", "ray+0.02", 0.58, dict(loop=False, fade=0.05, fadein=0.002)), ("eye_wet", "moved+0.10", "moved+0.78", 0.50, ONE), ("ray_leap", "ray+0.02", "e3+0.30", 0.70, dict(loop=False, fade=0.6, fadein=0.002)),
    ("hole_blow", "opened-0.04", "opened+1.00", 0.70, ONE), ("hole_shut", "closed-0.04", "closed+0.55", 0.60, ONE),
    ("wool_coat", "bowed-0.40", "bowed+1.20", 0.18, ONE), ("pier_step", "stepped+0.05", "gone+0.80", 0.62, dict(loop=False, fade=0.8, fadein=0.002)), ("dorso_roll", "gone+0.40", "u1-0.05", 0.55, dict(loop=False, fade=0.3, fadein=0.05)),
    ("box_run", "u1-0.15", "u1+1.95", 0.34, ONE), ("sis_laugh", "f1-0.12", "f1+3.2", 0.30, dict(loop=False, fade=0.8, fadein=0.03)), ("all_laugh", "all-0.12", "f2+0.60", 0.30, dict(loop=False, fade=1.0, fadein=0.05)),
    ("canal_night", "f3-0.15", "tip-0.15", 0.18, LOOP), ("breath_in", "next+0.05", "tip-0.05", 0.16, dict(loop=False, fade=0.4, fadein=0.3)),
    ("party_feet", "tip-0.15", "end", 0.12, LOOP), ("crowd_low", "tip-0.15", "end", 0.06, LOOP), ("brim_wave", "tip+0.70", "end", 0.24, ONE), ("eye_wet", "tip+1.98", "tip+2.65", 0.34, ONE), ("eye_wet", "tip+2.20", "tip+2.87", 0.30, ONE), ("eye_wet", "tip+2.42", "end", 0.30, ONE),
]
SOUND = dict(drone=[("0", 0.10), ("a2", 0.30), ("b1", 0.06), ("b3", 0.12), ("uncle", 0.24), ("c1", 0.30), ("c2", 0.08), ("two", 0.16), ("three", 0.38), ("back", 0.46), ("d3", 0.36), ("nolight", 0.46), ("pulled", 0.52), ("e2", 0.40), ("moved", 0.50), ("e3", 0.34), ("e4", 0.30), ("gone", 0.16), ("u1", 0.06), ("f1", 0.04), ("f2", 0.22), ("f3", 0.36), ("next", 0.42), ("tip", 0.38), ("end", 0.30)],
             booms=[("isnt+0.06", 0.32), ("back-0.04", 0.36), ("pulled+0.42", 0.40), ("next+0.75", 0.24)], heart=[], sting=[])
EP = dict(
    slug="hat", look="boto", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=[],
    spoken={},
    pairs=[("him", "sister"), ("him", "my"), ("hat", "my"), ("uncle", "box"), ("sister", "uncle")],
    mix=tune() + MIX, sound=SOUND,
    say=[
        dict(id="a1", text="There's a man at our party who won't take off his hat.", pre=0.55, post=0.40, marks={"man": "man"}),
        dict(id="a2", text="My uncle says that's because it isn't a hat.", post=0.80, marks={"isnt": "isn't"}),
        dict(id="b1", text="Every June, we light a fire by the river, and the whole village dances till morning.", post=0.55),
        dict(id="b2", text="And every man who comes in has to lift his hat, and show us the top of his head.", post=0.45, marks={"lift": "lift", "top": "top"}),
        dict(id="b3", text="It's an old rule. Nobody remembers why. ... My uncle remembers.", post=0.75, marks={"uncle": "uncle"}),
        dict(id="c1", text="The stranger came late. ... No boat. ... Wet shoes.", post=0.50, marks={"boat": "boat", "wet": "Wet"}),
        dict(id="c2", text="But nobody asks questions when a man can dance like that.", post=0.50),
        dict(id="c3", text="One song with my sister. ... Two songs. ... Three.", post=0.70, marks={"two": "Two", "three": "Three"}),
        dict(id="d1", text="So I looked at his belt. ... It looked back.", post=0.65, marks={"back": "back"}),
        dict(id="d2", text="I looked at his shoes. ... They were breathing.", post=0.70, marks={"breath": "breathing"}),
        dict(id="d3", text="And he was walking her to the end of the pier. Where there's no light.", post=0.65, marks={"nolight": "Where"}),
        dict(id="e1", text="So I did what my uncle told me. ... I came up behind him. ... And I pulled.", post=0.60, marks={"came": "came", "pulled": "pulled"}),
        dict(id="e2", text="It was wet. ... It was heavy. ... And it moved.", post=0.30, marks={"heavy": "heavy", "moved": "moved"}),
        dict(id="ray", hold=2.1),
        dict(id="e3", text="There was a hole in the top of his head. ... It opened. ... It closed.", post=0.70, marks={"opened": "opened", "closed": "closed"}),
        dict(id="e4", text="He wasn't angry. He bowed to my sister. ... And he stepped off the pier.", post=0.20, marks={"bowed": "bowed", "stepped": "stepped"}),
        dict(id="gone", hold=2.0),
        dict(id="u1", voice="tio", text="You got him! ... Good. ... That's good.", post=0.45),
        dict(id="f1", text="My sister laughed first. Then all of us.", post=0.90, marks={"all": "Then"}),
        dict(id="f2", text="The music was still playing.", post=0.90),
        dict(id="f3", text="My uncle is the one who plays the accordion.", post=0.55, marks={"plays": "plays"}),
        dict(id="f4", text="And my uncle was standing right next to me.", post=1.10, marks={"next": "next"}),
        dict(id="tip", hold=3.2),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
