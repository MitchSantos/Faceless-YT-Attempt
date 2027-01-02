"""CuboLab EP118: "Por que o papel corta tanto?" (0.065 mm is the worst thickness). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_AI, T_LAB, T_THIN, T_THICK, T_BAD, T_DOWN, T_SLIDE, T_ASK, T_CARD = 1.4, 5.4, 8.0, 12.4, 16.6, 22.4, 26.2, 31.4, 36.8


TOP = 1.09                                                    # top of the jelly block


def reach(bend, h=1.05, n=22):
    """How far below its clamp the lowest point of a bowed sheet hangs."""
    z = low = 0.0
    for i in range(n + 1):
        z += h / n * math.cos(bend * max(0.0, (i / n - 0.25) / 0.75) ** 1.6) * (i < n)
        low = max(low, z)
    return low


def bow(room):
    """The bend with which a sheet fits between its clamp and the jelly."""
    a, b = 0.0, 2.4
    for _ in range(24):
        m = (a + b) / 2
        a, b = (m, b) if reach(m) > room else (a, m)
    return b if b > 0.02 else 0.0


def halves(o, m):
    """The block cut along its middle: two meshes with exactly the outside of the whole block."""
    import bmesh
    out = []
    for sy in (-1, 1):
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bm = bmesh.new()
        bm.from_mesh(me)
        g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, -sy, 0), clear_outer=True)
        for f in bmesh.ops.holes_fill(bm, edges=[e for e in g["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])["faces"]:
            f.material_index = 1                                  # the cut faces: clear at first, they fade in while the halves part
        me.materials.append(m)
        bm.to_mesh(me)
        bm.free()
        h = bpy.data.objects.new("ha", me)
        bpy.context.collection.objects.link(h)
        out.append(h)
    return out


class Sheet:
    """A sheet of paper that hangs from its top edge and can bow."""
    N = 22

    def __init__(self, name, w, h, th, m):
        self.w, self.h, self.th = w, h, th
        n = self.N + 1
        vs = [(0, 0, 0)] * (4 * n)
        fs = []
        for k in range(self.N):
            a, b = 4 * k, 4 * k + 4
            fs += [(a, a + 1, b + 1, b), (a + 3, b + 3, b + 2, a + 2), (a, b, b + 3, a + 3)[::1] if False else (a + 1, a + 2, b + 2, b + 1), (a, b, b + 3, a + 3)]
        fs += [(3, 2, 1, 0), (4 * self.N, 4 * self.N + 1, 4 * self.N + 2, 4 * self.N + 3)]
        self.o = mesh(name, vs, fs, m, False)

    def set(self, top, bend=0.0, k=1.0):
        """top: middle of the top edge. bend: how far (radians) the bottom is turned away."""
        if k <= 1e-3:
            show(self.o, False)
            return
        show(self.o, True)
        x, z, y, vs = 0.0, 0.0, 0.0, []
        L = self.h / self.N
        for i in range(self.N + 1):
            u = i / self.N
            a = bend * max(0.0, (u - 0.25) / 0.75) ** 1.6
            nx, nz = math.cos(a), math.sin(a)                   # across the sheet
            t = self.th / 2
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                vs += [top[0] + sx * self.w / 2, top[1] + y + sy * t * nx, top[2] + z + sy * t * nz]
            y += L * math.sin(a)
            z -= L * math.cos(a)
        self.o.data.vertices.foreach_set("co", vs)
        self.o.data.update()


def build(st):
    M = st.M
    O = {}
    pap = mat("paper", (0.97, 0.96, 0.92), 0.8)
    # ---- it only wanted to turn the page
    st.set("mesa", 5.6, 4.4, (0.66, 0.46, 0.32), (0.44, 0.66, 0.72))
    wd = mat("tab", (0.80, 0.58, 0.36), 0.6)
    box("t0", (0, -0.55, 0.78), (2.7, 1.0, 0.10), wd, 0.03)
    for x in (-1.2, 1.2):
        box("t1", (x, -0.55, 0.39), (0.12, 0.8, 0.72), wd, 0.02)
    for k in range(6):
        b = box("pp", (0.72, -0.55, 0.845 + 0.022 * k), (0.74, 0.62, 0.018), pap, 0.0)
        b.rotation_euler = (0, 0, 0.04 * math.sin(k * 2.2))
    O["you"] = Boneco(M, you=True, s=1.75)
    O["sh"] = join("sh", [box("s0", (0, 0, 0), (0.62, 0.012, 0.80), pap, 0.0), *[box("s1", (-0.02, -0.008, 0.26 - 0.10 * k), (0.44, 0.003, 0.022), mat("ink", (0.42, 0.44, 0.52)), 0.0) for k in range(6)]])
    O["bo"] = [prism("bo", [((0.17 if k % 2 else 0.07) * math.sin(k * PI / 5), (0.17 if k % 2 else 0.07) * math.cos(k * PI / 5)) for k in range(10)], 0.04, mat("ouch", (0.96, 0.32, 0.22), 0.4, emit=(1, 0.2, 0.1), strength=0.4), bevel=0.005) for _ in range(4)]
    ba = mat("band", (0.93, 0.72, 0.52), 0.8)
    O["bd"] = join("bd", [box("b0", (0, 0, 0), (0.155, 0.185, 0.070), ba, 0.03), box("b1", (0, -0.094, 0), (0.07, 0.012, 0.055), M["white"], 0.005)])
    # ---- three sheets and a block of jelly
    st.set("gelatina", 5.8, 4.6, (0.66, 0.64, 0.68), (0.34, 0.42, 0.58))
    je = glass("jelly", (0.98, 0.34, 0.30), 0.66)
    lathe("pl", [(0.0, 0.0), (1.06, 0.0), (1.18, 0.07), (1.12, 0.08), (0.98, 0.04), (0.0, 0.04)], M["white"], (0, 0, 0.03), 64)
    O["je"] = box("je", (0, 0, 0), (1.16, 1.05, 1.0), je, 0.10)
    O["ha"] = halves(O["je"], glass("jellyin", (0.98, 0.34, 0.30), 0.0))
    O["cl"] = join("cl", [box("c0", (0, 0, 0), (1.10, 0.16, 0.16), M["dark"], 0.03), cyl("c1", (0, 0, 0.85), 0.05, 1.6, M["white"], 20)])
    O["pa"] = [Sheet("pa0", 0.90, 1.05, 0.010, mat("tis", (0.98, 0.84, 0.48), 0.9)), Sheet("pa1", 0.90, 1.05, 0.110, mat("card", (0.36, 0.62, 0.78), 0.8)), Sheet("pa2", 0.90, 1.05, 0.026, pap)]
    # ---- the same block, side on: pressed or slid
    st.set("jeito", 5.8, 4.6, (0.86, 0.76, 0.60), (0.92, 0.62, 0.42))
    O["bl"] = []
    for x in (-0.78, 0.78):
        lathe("pl", [(0.0, 0.0), (0.70, 0.0), (0.76, 0.06), (0.73, 0.07), (0.66, 0.035), (0.0, 0.035)], M["white"], (x, 0, 0.03), 48)
    O["b1"] = box("b1", (-0.78, 0, 0.45), (1.0, 0.8, 0.78), je, 0.10)
    O["b2"] = box("b2", (0.78, 0, 0.45), (1.0, 0.8, 0.78), je, 0.10)
    O["cut"] = mesh("ct", [(0, 0, 0)] * 12, [tuple(range(6)), tuple(range(11, 5, -1))], mat("cutm", (0.52, 0.06, 0.08), 0.6), False)
    O["s1"], O["s2"] = box("k1", (0, 0, 0), (0.026, 0.86, 0.95), pap, 0.0), box("k2", (0, 0, 0), (0.026, 0.86, 0.95), pap, 0.0)
    ar = mat("arrr", (0.98, 0.74, 0.20), 0.35)
    A = [(-0.055, 0.0), (0.055, 0.0), (0.055, 0.34), (0.16, 0.34), (0.0, 0.58), (-0.16, 0.34), (-0.055, 0.34)]
    O["a1"] = prism("a1", [(x, -z) for x, z in A][::-1], 0.07, ar, bevel=0.012)
    O["a2"] = prism("a2", [(x, -z) for x, z in A][::-1], 0.07, ar, bevel=0.012)
    # ---- and yours?
    st.set("fim", 5.6, 4.4, (0.66, 0.46, 0.32), (0.44, 0.66, 0.72))
    O["y3"] = Boneco(M, you=True, s=1.95)
    O["bd3"] = join("bd3", [box("b0", (0, 0, 0), (0.155, 0.185, 0.070), ba, 0.03), box("b1", (0, -0.094, 0), (0.07, 0.012, 0.055), M["white"], 0.005)])
    O["fly"] = [box("fl", (0, 0, 0), (0.42, 0.010, 0.56), pap, 0.0) for _ in range(5)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "mesa":
        a = t - T_AI
        hurt = a > 0
        k = smooth((a - 2.0) / 0.4)
        Y = O["you"].set((0, 0.42, 0.03 + (0.16 * S(PI * min(1.0, a / 0.35)) if 0 < a < 0.35 else 0)), 0.0, armL=(1.45, -0.05) if not hurt else (1.95 + 0.10 * S(t * 22) * (a < 1.6), 0.15), armR=(1.35, 0.0) if not hurt else (0.9, 0.0), look=(0.15, -0.20) if not hurt else (0.18, 0.02), mouth="smile" if not hurt else ("o" if a < 1.8 else "sad"), brow=0.0 if not hurt else 1.0, eyes=1.0 if not hurt else 1.2 if a < 1.8 else 0.9, t=t, arrow=1.9 < t < 4.6)
        h = Y.hand(1).translation
        if not hurt:
            p = V((h.x - 0.36 + 0.10 * S(PI * t / T_AI), h.y - 0.16, h.z + 0.02 + 0.08 * smooth(t / T_AI)))
            q = (0.0, 0.10, 0.0)
            P = p
        else:
            p0 = V((-0.30, -0.55, 1.75))
            u = min(a, 1.5)
            P = p0 + V((-0.36 * u, -0.04 * u, 0.55 * u - 0.95 * u * u + 0.10 * S(5 * u)))
            P = V((h.x - 0.36, h.y - 0.16, h.z + 0.10)).lerp(P, smooth(a / 0.22))             # it flies out of the hand
            P.z = max(0.842, P.z)                                        # it lands flat on the table, lines up
            q = (-PI / 2 * smooth(a / 1.1), (0.10 + 0.5 * S(4 * u)) * (1 - smooth(a / 1.3)), 0.3 * smooth(a))
        put(O["sh"], P, q, 0.80)                                         # small enough to leave his eyes free
        for i, o in enumerate(O["bo"]):
            b = 0.6 + i * 0.75
            r = 0.20 + 0.28 * smooth(a / 0.3)
            put(o, (h.x + r * C(b), h.y - 0.20, h.z + 0.08 + r * S(b)), (0, a * 2, 0), pop(a, 0.0, 0.15) * (1 - smooth((a - 1.0) / 0.35)) if hurt else 0.0)
        O["bd"].matrix_basis = Y.M @ Y.B @ (Y.arm[1].matrix_basis if hasattr(Y, "arm") else T((0, 0, 0))) @ T((0, 0, -0.300)) @ cena.Matrix.Scale(max(1e-4, k), 4)
        show(O["bd"], k > 0)
        return {"pts": {"h": (h.x + 0.15, h.y - 0.4, h.z + 0.62)}, "a": a}
    if w == "gelatina":
        a = t - T_LAB
        i = 0 if t < T_THICK else 1 if t < T_BAD else 2
        b = t - (T_THIN, T_THICK, T_BAD)[i]
        press = smooth((b - 0.6) / 0.9) if t >= T_THIN else 0.0
        up = smooth((b - (3.5, 3.4, 5.0)[i]) / 0.45) if t >= T_THIN else 0.0
        wb = 0.02 * S(t * 13) * math.exp(-1.6 * max(0.0, b - 1.2)) * (press > 0.4)
        away = 2.5 * up + (2.5 * (1 - smooth(b / 0.45)) if i else 0.0)             # up out of the picture, and the next one comes down
        dent = 0.15 * smooth((b - 1.0) / 0.5) * (1 - smooth((b - 3.4) / 0.2)) if i == 1 else 0.0
        top = TOP - dent - wb
        x, bend = 0.0, 0.0
        if i == 0:                                                # the thin one meets the jelly and bows, its edge stays on top of it
            zt = 2.46 - 0.56 * press
            bend = bow(zt - TOP - 0.008) if t >= T_THIN else 0.0
            zt += away
        elif i == 1:                                              # the thick one pushes the block flat
            zt = 1.05 + lerp(1.41, top + 0.004, smooth((b - 0.6) / 0.42)) + away
        else:                                                     # the right one saws its way down
            x = 0.15 * S((b - 1.2) * 4.2) * smooth((b - 1.2) / 0.3) * (1 - smooth((b - 2.9) / 0.5))
            cutd = smooth((b - 1.2) / 1.45)
            zt = 1.05 + lerp(1.41, TOP + 0.01, smooth((b - 0.6) / 0.6)) - 0.90 * cutd + away
        put(O["cl"], (x, 0, zt + 0.06))
        for j, p in enumerate(O["pa"]):
            p.set((x, 0, zt), bend, 1.0 if j == i else 0.0)
        sp = i == 2 and b > 2.66
        k = smooth((b - 2.75) / 0.6) if sp else 0.0
        show(O["je"], not sp)
        O["ha"][0].data.materials[-1].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.66 * k
        sz = 1 - dent - wb
        O["je"].matrix_basis = T((0, 0, 0.09 + 0.5 * sz)) @ cena.Matrix.Diagonal((1 + 0.5 * dent + 0.5 * wb, 1 + 0.5 * dent + 0.5 * wb, sz, 1))
        for sy, o in zip((-1, 1), O["ha"]):                       # the halves lean away over their outer edges
            o.matrix_basis = T((0, sy * (0.525 + 0.07 * k), 0.09)) @ R(sy * -0.13 * k, 4, "X") @ T((0, sy * -0.525, 0.5))
            show(o, sp)
        return {"pts": {"p": (0.80, -0.1, zt - 0.20)}, "i": i, "b": b, "pre": t < T_THIN, "press": press, "sp": sp}
    if w == "jeito":
        a, b = t - T_DOWN, t - T_SLIDE
        p1 = 0.5 - 0.5 * C(PI * min(1.0, max(0.0, a - 0.5) / 0.8))
        bounce = p1 * (1 + 0.12 * S(t * 6) * (a > 1.3))
        B1, B2 = [T((x, 0, 0)) @ R(0.80, 4, "Z") for x in (-0.78, 0.78)]
        D_ = cena.Matrix.Diagonal
        O["b1"].matrix_basis = B1 @ T((0, 0, 0.45 - 0.39 * 0.14 * bounce)) @ D_((1 + 0.08 * bounce, 1 + 0.08 * bounce, 1 - 0.14 * bounce, 1))
        O["s1"].matrix_basis = B1 @ T((0, 0, 1.75 - 0.52 * bounce))
        put(O["a1"], (-1.29, -0.62, 1.95 + 0.10 * S(t * 5)), None, 0.72 * pop(a, 0.3, 0.3))
        k = smooth((b - 0.4) / 1.6)
        O["b2"].matrix_basis = B2 @ T((0, 0, 0.45))
        O["s2"].matrix_basis = B2 @ T((0, lerp(0.80, -0.22, k), lerp(1.90, 1.00, k))) @ R(0.50, 4, "X")
        o = O["cut"]
        zl = lerp(1.90, 1.00, k) - 0.66                           # a little below the lowest corner of the sheet
        show(o, zl < 0.72)
        vs = []
        for sx in (-0.007, 0.007):
            for y, z in ((-0.398, 0.74), (-0.37, 0.81), (-0.30, 0.835), (0.30, 0.835), (0.34, 0.80), (-0.398, min(0.72, zl))):
                vs += [sx, y, z]
        o.data.vertices.foreach_set("co", vs)
        o.data.update()
        o.matrix_basis = B2
        put(O["a2"], (1.26, -0.62, 2.10 + 0.08 * S(t * 5)), (0, 0.80, 0), 0.72 * pop(b, 0.2, 0.3))
        return {"pts": {"a": (-0.78, -0.6, 2.62), "b": (0.78, -0.6, 2.62)}, "a": a, "b": b}
    if w == "fim":
        a = t - T_ASK
        Y = O["y3"].set((0, 0.15, 0.03), 0.0, armL=(1.95 + 0.06 * S(t * 3), 0.30), armR=(0.3, 0.2), look=(0.22, 0.02), mouth="flat" if a < 2.0 else "smile", brow=0.8 if a < 2.0 else 0.3, t=t, arrow=False)
        O["bd3"].matrix_basis = Y.M @ Y.B @ Y.arm[1].matrix_basis @ T((0, 0, -0.300))
        show(O["bd3"], True)
        for i, o in enumerate(O["fly"]):
            u = (t * 0.16 + i / 5) % 1
            put(o, ((-1.25, -0.75, 0.35, 0.95, 1.35)[i] + 0.22 * S(4 * u * PI + i), 0.95, 3.4 - 3.3 * u), (0.9 * S(3 * PI * u + i), 0.5 * C(3 * PI * u), 0.4 * i), min(1.0, 8 * u, 10 * (1 - u)))
        h = Y.hand(1).translation
        return {"pts": {"h": (h.x + 0.05, h.y - 0.4, h.z + 0.42)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "mesa":
        return ("SÓ UMA FOLHINHA…", None) if row["a"] < 0 else ("COMO?! É SÓ PAPEL!", None, RED, CREAM, 56)
    if w == "gelatina":
        if row["pre"]:
            return ("3 FOLHAS × 1 GELATINA", None, CREAM, INK, 54)
        i, b = row["i"], row["b"]
        if i == 0:
            return ("FINO DEMAIS", None) if b < 1.4 else ("DOBROU, NÃO CORTOU", None, CREAM, INK, 56)
        if i == 1:
            return ("GROSSO DEMAIS", None) if b < 1.4 else ("SÓ AMASSOU", None, CREAM, INK)
        return ("0,065 mm", "A PIOR ESPESSURA", RED, CREAM)
    if w == "jeito":
        return ("SÓ APERTAR: NADA", None, CREAM, INK, 56) if row["b"] < 0.8 else ("DESLIZAR: CORTA", None, RED, CREAM, 56)
    return ("QUAL FOI O SEU PIOR?", None, GOLD, INK, 56)


EP = dict(
    end=END, title=("POR QUE O PAPEL", "CORTA TANTO?"), counter=counter, fstop=3.2,
    shots=[(0, "mesa", (0, 0, 1.40), 5.0, -4, 9), (T_AI, "mesa", (0.02, 0, 1.42), 4.8, -1, 9), (T_LAB, "mesa", (0.05, 0, 1.45), 4.4, 4, 8), (T_LAB, "gelatina", (0, 0, 1.40), 5.3, 26, 9, "cut"), (T_THICK, "gelatina", (0, 0, 1.38), 5.0, 34, 9), (T_BAD, "gelatina", (0, 0, 1.38), 5.0, 26, 9), (T_DOWN, "gelatina", (0, 0, 1.15), 4.6, 36, 12),
           (T_DOWN, "jeito", (0, 0, 1.40), 5.8, -8, 10, "cut"), (T_ASK, "jeito", (0, 0, 1.38), 5.4, 6, 10), (T_ASK, "fim", (0, 0, 1.45), 5.0, -4, 5, "cut"), (T_CARD - 0.1, "fim", (0, 0, 1.45), 4.8, 4, 5), (T_CARD + 1.2, "fim", (0, 0, 0.95), 8.0, 4, 5)],
    caps=[(0.0, "ERA SÓ VIRAR UMA PÁGINA"), (T_AI + 0.2, "AI!", RED, CREAM), (T_AI + 2.2, "COMO UM PAPEL CONSEGUE ISSO?"), (T_LAB, "TESTARAM EM GELATINA, É SÉRIO"), (T_THIN, "PAPEL MUITO FINO: DOBRA"), (T_THICK, "PAPEL GROSSO: SÓ EMPURRA"), (T_BAD, "MAS NO MEIO DO CAMINHO…"), (T_BAD + 2.8, "CORTA!", RED, CREAM), (T_DOWN, "E TEM UM TRUQUE NO JEITO"), (T_DOWN + 1.8, "APERTAR RETO NÃO FAZ NADA"), (T_SLIDE, "O PERIGO É DESLIZAR DE LADO", GOLD, INK), (T_ASK, "PAPEL, ENVELOPE OU CAIXA?"), (T_ASK + 2.2, "QUAL DÓI MAIS?", GOLD, INK)],
    tags=[(T_AI + 0.05, T_AI + 1.4, "h", "AI!", RED, CREAM, 0, 44), (T_THIN + 0.2, T_THIN + 3.5, "p", "FINO", GOLD, INK, 0, 32), (T_THICK + 0.4, T_THICK + 3.4, "p", "GROSSO", TEAL, CREAM, 0, 32), (T_BAD + 0.4, T_BAD + 5.0, "p", "NO PONTO", CREAM, INK, 0, 30), (T_DOWN + 0.4, T_ASK, "a", "RETO", CREAM, INK, 0, 32), (T_SLIDE + 0.2, T_ASK, "b", "DE LADO", RED, CREAM, 0, 32)],
    card=(T_CARD, [(TEAL, "FINO DOBRA", "e grosso só empurra"), (RED, "0,065 mm É O PIOR", "cerca de: fino e firme"), (GOLD, "NÃO DEIXE DESLIZAR", "é de lado que ele corta")], "PRÓXIMO: POR QUE NINGUÉM LEMBRA DE QUANDO ERA BEBÊ?"),
    cues=[(0.1, "puff.wav", 0.25), (T_AI, "zip-up.wav", 0.45), (T_AI + 0.1, "squeak.wav", 0.5), (T_AI + 2.0, "clonk.wav", 0.3), (T_LAB, "boing.wav", 0.35), (T_THIN + 0.8, "slide-down.wav", 0.3), (T_THIN + 3.5, "puff.wav", 0.2), (T_THICK + 1.2, "boing.wav", 0.4), (T_BAD, "ding.wav", 0.35), *[(T_BAD + 1.4 + 0.75 * i, "zip-up.wav", 0.35) for i in range(3)], (T_BAD + 2.8, "splash.wav", 0.35), (T_DOWN + 1.0, "boing.wav", 0.35), (T_SLIDE + 0.5, "zip-up.wav", 0.45), (T_SLIDE + 1.6, "splash.wav", 0.3), (T_ASK, "puff.wav", 0.25), (T_ASK + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)
