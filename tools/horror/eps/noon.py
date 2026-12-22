"""Nightmare Minutes EP05: The Woman at Noon. Told story in full daylight, no gore.
Folklore: Psezpolnica / Lady Midday of the wheat fields (Lusatia, Poland): from noon to one she asks about flax, and whoever cannot
keep talking for the whole hour is lost; she always vanishes at one o'clock. Our turn: the bell that saved the boy does not exist."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

HY = -30.0                                # the front of the farmhouse; its kitchen lies behind it
TX, TY = 3.6, 15.0                        # the tree
CX, CY = -7.0, 128.0                      # the church
MX, MY = 1.75, 13.1                       # where the boy sleeps
LX, LY = 1.05, 14.55                      # where she stands when he wakes


def keep(x, y):
    """No wheat on the path, round the tree, in front of the house, or where the church stands."""
    return abs(x - 0.2) < 0.50 or ((x - TX + 0.6) / 3.3) ** 2 + ((y - TY + 0.6) / 3.3) ** 2 < 1 or y < HY + 6.5 or (abs(x - CX) < 9 and y > CY - 12)


def build(st):
    import bpy
    from mathutils import Vector
    import detail as D
    import nstage
    import wheat as Wh
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5))
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    nt = sc.world.node_tree
    bg = nt.nodes["Background"]
    tc, sx, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sx.inputs[0]), nt.links.new(sx.outputs["Z"], rp.inputs[0]), nt.links.new(rp.outputs[0], bg.inputs["Color"])
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.92, 0.80, 0.60, 1)
    e[1].position, e[1].color = 1.0, (0.20, 0.36, 0.56, 1)
    for q, c in ((0.06, (0.88, 0.80, 0.66, 1)), (0.22, (0.62, 0.68, 0.70, 1)), (0.55, (0.34, 0.49, 0.64, 1))):
        rp.color_ramp.elements.new(q).color = c
    st.bg = bg.inputs["Strength"]
    st.lady = Wh.Lady(sc)
    Wh.field(random.Random(3), keep)
    Wh.path(HY + 0.4, 100)
    st.tree = Wh.tree(TX, TY, random.Random(6))
    Wh.church(CX, CY)
    st.home = Wh.house(HY, random.Random(8), sc)
    # short dry grass under the tree and in the yard
    r = random.Random(10)
    g = [D.mat("dry1", (0.40, 0.33, 0.13), 0.8, (0.26, 0.27, 0.09), 3), D.mat("dry2", (0.50, 0.38, 0.17), 0.85, (0.36, 0.28, 0.12), 3)]
    for k in range(4):
        t = D.tuft(r, g[k % 2], 34, (0.10, 0.15, 0.08, 0.20)[k], 0.8)
        sp = []
        for _ in range(1500):
            x, y = (TX - 0.6 + r.uniform(-3.4, 3.4), TY - 0.6 + r.uniform(-3.4, 3.4)) if r.random() < 0.5 else (0.2 + r.choice((-1, 1)) * r.uniform(0.6, 9), r.uniform(HY + 0.3, HY + 7.5))
            if (keep(x, y) and abs(x - 0.2) > 0.62) and not (abs(x - 0.4) < 1 and y < HY + 0.8):
                sp.append((x, y, 0, r.uniform(0.6, 1.3), r.uniform(0, 6.3)))
        Wh.scatter("drygrass", t, sp)
    # a sun you can look at
    m = bpy.data.materials.new("sundisc")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (1.0, 0.95, 0.82, 1), 60
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=7.5)
    st.disc = bpy.context.object
    st.disc.name = "sundisc"
    st.disc.data.materials.append(m)
    st.disc.visible_shadow = st.disc.visible_diffuse = st.disc.visible_glossy = False
    sc.view_settings.exposure = 0.0
    st.cam_o.data.dof.use_dof = True
    st.sc = sc
    return sc


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lady_at(T, t):
    """x, y, heading, extras. heading 0 looks toward -Y (down the path to the house)."""
    if t < T("a2-0.25"):
        return 0.2, 21.0, 0, {}
    if t < T("tall-0.2"):                                       # crossing the field, from right to left
        u = t - T("a2-0.25")
        return 6.4 - 0.62 * u, 13.0, -90, dict(step=0.62 * u)
    if t < T("sickle-0.3"):
        u = t - T("tall-0.2")
        return -5.0 - 0.30 * u, 9.0, -35, dict(step=0.30 * u, nod=-0.05)
    if t < T("a3-0.25"):
        u = t - T("sickle-0.3")
        return -5.2 - 0.40 * u, 9.0, -90, dict(step=0.40 * u, arm=0.06)
    if t < T("b1-0.3"):                                         # from behind: she looks at the church
        return 0.2, 6.2, 180, dict(turn=0.10 * math.sin(t * 0.5))
    if t < T("b2-0.35"):
        return None
    if t < T("plant-0.6"):                                      # over him
        k = ease(t, T("l1-0.4"), T("l1+1.6"))
        return LX, LY, 28, dict(nod=0.42 + 0.20 * k, lean=0.10 * k, turn=-0.05 + 0.16 * k)
    if t < T("pull+0.9"):                                       # circling: only the hem and the feet
        u = t - T("plant-0.6")
        a = math.radians(205 - 21 * u)
        return MX + 1.25 * math.cos(a), MY + 0.3 + 1.25 * math.sin(a), math.degrees(a) - 180, dict(step=0.46 * u, arm=0.0)
    if t < T("throat-0.3"):
        u = t - T("pull+0.9")
        return MX - 0.62, MY + 1.30, 24, dict(nod=0.40, turn=0.10 * math.sin(u * 0.9), arm=0.10 + 0.10 * math.sin(u * 1.1))
    if t < T("c2-0.3"):
        u = t - T("throat-0.3")
        return MX - 0.42, MY + 1.02, 22, dict(nod=0.62, lean=0.16 + 0.02 * u, turn=0.12)
    if t < T("c3_e+0.35"):
        return None
    if t < T("walked-0.35"):
        return MX - 0.50, MY + 1.15, 24, dict(nod=0.30, turn=0.0, smile=ease(t, T("c4+0.05"), T("c4+1.35")), lean=0.04)
    if t < T("d1-0.3"):
        u = t - T("walked-0.35")
        return 0.6 - 0.62 * u, 17.5 + 1.0 * u, 148, dict(step=1.18 * u)
    if t > T("d4_e+0.9"):                                       # the doorway
        return 0.30, HY + 1.05 - 0.35 * ease(t, T("l2-0.3"), T("l2_e+0.6")), 0, dict(nod=0.10 + 0.10 * ease(t, T("l2"), T("l2_e")), smile=ease(t, T("l2_e-0.2"), T("l2_e+1.0")))
    return None


def animate(st, f):
    from mathutils import Matrix, Vector
    T, t = st.T, f["t"]
    indoors = T("told-0.35") <= t < T("church-0.6") or t >= T("d4-0.35")
    asleep = T("b1-0.3") <= t < T("opened-0.1")
    d = Vector((0.16, 0.34, -1.0)).normalized()                 # where the light goes
    st.sun.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 6.5, (1.0, 0.91, 0.74), 0.012
    st.bg.default_value = 0.95
    st.disc.location = Vector(f["pos"]) - d * 420
    st.sc.view_settings.exposure = 1.15 if indoors else 0.25 if asleep else 0.05
    st.home["light"].energy = 34 if indoors else 0
    for o in st.tree:                                           # there was no shade
        o.visible_shadow = t < T("opened-0.1")
    q = lady_at(T, t)
    if q is None:
        st.lady.pose(0, -400, 0)
    else:
        x, y, h, k = q
        st.lady.pose(x, y, h, z=0.035 if y < HY + 0.2 else 0.0, t=t, **k)
    sh, el = st.home["gm"]["arm"]
    k = 1 - ease(t, T("d2+0.15"), T("d2+1.05"))                 # the cup comes down
    sh.rotation_euler, el.rotation_euler = (-0.18 - 0.30 * k, 0, 0), (-0.02 - 0.86 * k, 0, 0)
    st.home["gm"]["cup"].rotation_euler = (0.20 * k + 1.16 * k, 0, 0)
    o = st.home["gm"]["other"]
    o[0].rotation_euler, o[1].rotation_euler = (-0.18, 0, 0), (-0.02, 0, 0)
    a = ease(t, T("d3-0.3"), T("d3+0.8"))
    st.home["gm"]["head"].rotation_euler = (0.10 + 0.06 * k - 0.05 * a, 0, -0.62 * a * (1 - ease(t, T("d4+0.4"), T("d4+1.6"))))
    st.home["pendulum"].rotation_euler = (0, 0.13 * math.sin(math.pi * t), 0)


def focus(st, f):
    T, t = st.T, f["t"]
    if t < T("a2-0.25"):
        return 9.0 + 6 * ease(t, 0.2, 1.4)
    if t < T("tall-0.2"):
        return 8.6
    if t < T("sickle-0.3"):
        return 2.6
    if t < T("a3-0.25"):
        return 1.5
    if t < T("b1-0.3"):
        return 2.6 + 30 * ease(t, T("bell-0.6"), T("bell+0.3"))
    if t < T("b2-0.35"):
        return 3.2
    if t < T("plant-0.6"):
        return 1.9
    if t < T("pull+0.9"):
        return 1.5
    if t < T("c2-0.3"):
        return 1.45
    if t < T("c3_e+0.35"):
        return 60.0
    if t < T("walked-0.35"):
        return 1.15
    if t < T("d1-0.3"):
        return 6.0
    if t < T("told-0.35"):
        return 9.0
    if t < T("church-0.6"):
        return 2.2 if t < T("d2-0.2") or t >= T("d3-0.3") else 1.25
    if t < T("d4-0.35"):
        return 6.0
    return 1.05 + 2.75 * ease(t, T("d4_e+0.2"), T("d4_e+1.1"))


def shimmer(T, t):
    if t < T("a2-0.25"):
        return 0.22, 0.62, 3.2
    if t < T("tall-0.2"):
        return 0.20, 0.60, 2.2
    if T("a3-0.25") <= t < T("b1-0.3"):
        return 0.25, 0.60, 2.4
    if T("c2-0.3") <= t < T("c3_e+0.35"):
        return 0.20, 0.70, 3.6
    if T("walked-0.35") <= t < T("told-0.35"):
        return 0.25, 0.60, 2.4
    return None


def movers(st):
    import bpy
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    return {"lady": st.lady.parts(), "cup": [o for o in fam(st.home["gm"]["cup"]) if o.type != "EMPTY"]}, \
        ("n_", "wheat", "carpet", "hedge", "ground", "road", "drygrass", "lleaf", "clods", "g_", "k_cloth", "sundisc", "Plane", "Cube", "h_fringe", "k_num", "k_min", "tree")


EP = dict(
    slug="noon", look="noon", choices=[], build=build, animate=animate, focus=focus, shimmer=shimmer, movers=movers, black_from="end-0.75",
    camera=[
        # the hook: someone is standing on the path
        (0, (0.18, 7.2, 1.16), 0, 2.0, 0, 34), ("a2-0.25", (0.20, 8.8, 1.17), 0, 2.2, 0, 38),
        ("a2-0.25", (3.4, 3.8, 1.20), 0, 3.0, 0, 34, "cut"), ("tall-0.2", (3.2, 4.0, 1.20), 6, 3.0, 0, 35),
        ("tall-0.2", (-4.35, 6.75, 0.60), 17, 27, 0, 26, "cut"), ("sickle-0.3", (-4.45, 6.70, 0.62), 17, 32, 0, 27),
        ("sickle-0.3", (-5.55, 7.45, 1.12), 8, -8, 0, 40, "cut"), ("a3-0.25", (-6.15, 7.45, 1.10), 6, -7, 0, 40),
        ("a3-0.25", (0.62, 3.9, 1.52), 7, 4, 0, 40, "cut"), ("b1-0.3", (0.58, 4.3, 1.56), 5, 5, 0, 52),
        # asleep in the shade; then no shade; then her
        ("b1-0.3", (MX, MY - 0.55, 0.20), -38, 7, 9, 25, "cut"), ("opened", (MX, MY - 0.55, 0.19), -37, 6, 10, 25), ("noshade+0.5", (MX, MY - 0.55, 0.22), -34, 8, 7, 25),
        ("b2-0.35", (MX, MY - 0.52, 0.24), -30, 9, 5, 25), ("standing", (MX, MY - 0.50, 0.27), 22, 32, 0, 24), ("b2_e", (MX, MY - 0.48, 0.28), 24, 38, 0, 25), ("l1-0.3", (MX, MY - 0.48, 0.29), 24, 39, 0, 26),
        ("l1_e", (MX, MY - 0.45, 0.31), 24, 41, 0, 34), ("plant-0.6", (MX, MY - 0.45, 0.31), 24, 41, 0, 35),
        # talking
        ("plant-0.6", (MX, MY - 0.25, 0.20), 52, 1, 0, 26, "cut"), ("pull+0.9", (MX, MY - 0.25, 0.20), 14, 1, 0, 26),
        ("pull+0.9", (MX, MY - 0.10, 0.52), 31, 13, 0, 30, "cut"), ("throat-0.3", (MX, MY - 0.10, 0.50), 28, 22, 0, 31),
        ("throat-0.3", (MX, MY - 0.12, 0.46), 24, 46, 0, 32, "cut"), ("c2-0.3", (MX, MY - 0.10, 0.44), 23, 50, 0, 40),
        # one
        ("c2-0.3", (0.9, 24.0, 1.30), 4.2, 1.6, 0, 70, "cut"), ("toll", (0.9, 24.2, 1.30), 4.2, 1.7, 0, 78), ("c3_e+0.35", (0.9, 25.0, 1.32), 4.2, 1.9, 0, 92),
        ("c3_e+0.35", (MX, MY - 0.02, 0.98), 24, 40, 0, 46, "cut"), ("walked-0.35", (MX, MY, 1.02), 24, 40, 0, 56),
        ("walked-0.35", (1.15, 13.6, 1.02), 8, 6, 0, 28, "cut"), ("d1-0.3", (1.10, 13.6, 1.04), 13, 5, 0, 30),
        # home
        ("d1-0.3", (0.22, -12.0, 1.14), 180, 2, 0, 24, "cut"), ("d1+0.45", (0.12, -17.2, 1.10), 179, 1, 2.5, 24), ("told-0.35", (0.26, -23.6, 1.14), 180.5, 2, -2, 24),
        ("told-0.35", (0.92, HY - 4.30, 1.30), 13, -3, 0, 24, "cut"), ("d2-0.2", (0.86, HY - 4.15, 1.30), 14, -3.5, 0, 25),
        ("d2-0.2", (0.36, HY - 3.40, 1.16), 47, -17, 0, 36, "cut"), ("d3-0.3", (0.34, HY - 3.36, 1.15), 47, -18, 0, 38),
        ("d3-0.3", (0.84, HY - 4.10, 1.32), 16, -2, 0, 26, "cut"), ("church-0.6", (0.80, HY - 4.00, 1.32), 17, -2, 0, 27),
        ("church-0.6", (CX + 3.9, CY - 7.6, 11.2), 26, -3, 0, 40, "cut"), ("d4-0.35", (CX + 3.3, CY - 7.1, 11.0), 25, -3, 0, 46),
        # twenty past twelve
        ("d4-0.35", (1.36, HY - 1.75, 1.60), 0, 2, 0, 33, "cut"), ("twenty", (1.42, HY - 1.30, 1.70), 0, 1, 0, 42), ("d4_e+0.15", (1.42, HY - 1.22, 1.71), 0, 1, 0, 44),
        ("d4_e+1.15", (1.10, HY - 2.05, 1.48), 16, 1, 0, 28), ("l2_e", (1.02, HY - 2.10, 1.45), 17, 3, 0, 30), ("end", (0.98, HY - 2.05, 1.45), 17, 4, 0, 32)],
    mix=[
        ("noon_field", 0, "b1-0.3", 0.55, dict(fade=0.1)), ("noon_field", "b1-0.3", "opened-0.1", 0.20, dict(fade=0.05, lp=1500)), ("noon_field", "opened-0.1", "c2-0.3", 0.62, dict(fade=0.8, fadein=0.02, start=3.0)),
        ("wheat_brush", "a2-0.2", "tall-0.2", 0.35, dict(fade=0.15)), ("wheat_brush", "tall-0.1", "a3-0.25", 0.50, dict(fade=0.15, start=2.0)), ("blade_drag", "sickle-0.1", "a3-0.25", 0.55, dict(loop=False, fadein=0.05)),
        ("wheat_brush", "plant-0.5", "pull+0.9", 0.30, dict(fade=0.3, start=1.0)), ("blade_drag", "pull+1.2", "throat-0.4", 0.42, dict(loop=False, fadein=0.05)),
        ("church_bell", "toll+0.02", "c4+2.2", 0.95, dict(loop=False, fadein=0.005, fade=1.5)),
        ("noon_field", "c4+0.2", "told-0.35", 0.42, dict(fade=0.1, fadein=1.5)), ("wheat_brush", "walked-0.3", "d1-0.3", 0.55, dict(fade=0.3)), ("child_run", "d1-0.3", "told-0.35", 0.55, dict(fade=0.05, fadein=0.05)),
        ("kitchen_clock", "told-0.35", "church-0.6", 0.40, dict(fade=0.05)), ("cup_down", "d2+0.93", "d3", 0.75, dict(loop=False, fadein=0.005)),
        ("noon_field", "church-0.6", "d4-0.35", 0.34, dict(fade=0.05, start=6.0)), ("kitchen_clock", "d4-0.35", "l2-0.12", 0.75, dict(fade=0.02))],
    sound=dict(drone=[(0, 0.45), ("a2", 0.35), ("a3", 0.5), ("b1", 0.2), ("opened", 0.55), ("b2", 0.95), ("l1", 0.7), ("c1", 0.75), ("throat", 1.1), ("c2", 0.7), ("toll", 0.05), ("c4", 0.25), ("d1", 0.15), ("d3", 0.25), ("church", 0.7),
                      ("d4", 0.6), ("twenty", 0.95), ("l2", 1.2), ("end", 1.5)],
               booms=[("opened-0.05", 0.35), ("standing", 0.42), ("twenty+0.45", 0.45), ("l2-0.15", 0.35)], heart=[("throat", "c2")], sting=[("d4_e+0.95", 0.10)]),
    say=[
        dict(id="a1", text="Never stay in the wheat past noon.", pre=0.35, post=0.6),
        dict(id="a2", text="My grandmother said a woman walks the fields in the hottest hour. Tall. All in white. With a sickle in her hand.", post=0.55, marks={"tall": "tall", "white": "white", "sickle": "sickle"}),
        dict(id="a3", text="She'll ask you a question. And you have to keep talking, until the bell strikes one.", post=0.8, marks={"keep": "keep", "bell": "bell"}),
        dict(id="b1", text="I was nine. I'd fallen asleep in the shade. When I opened my eyes... there was no shade.", post=0.6, marks={"asleep": "asleep", "opened": "opened", "noshade": "there"}),
        dict(id="b2", text="And she was standing over me.", post=0.7, marks={"standing": "standing"}),
        dict(id="l1", voice="lily", text="Tell me... about the flax.", post=0.9),
        dict(id="c1", text="So I talked. How you plant it. How you pull it, and soak it, and spin it. I talked until my throat was dust.", post=0.5, marks={"plant": "plant", "pull": "pull", "spin": "spin", "throat": "throat"}),
        dict(id="c2", text="And then...", post=0.25),
        dict(id="toll", hold=2.3),
        dict(id="c3", text="The church bell. One.", post=0.7),
        dict(id="c4", text="She smiled. And she walked back into the wheat.", post=0.6, marks={"walked": "walked"}),
        dict(id="d1", text="I ran home, and told my grandmother the bell had saved me.", post=0.6, marks={"told": "told"}),
        dict(id="d2", text="She put down her cup.", post=0.8),
        dict(id="d3", text="Child... that church hasn't had a bell since the war.", post=1.0, marks={"church": "church"}),
        dict(id="d4", text="And the clock on the wall said... twenty past twelve.", post=1.3, marks={"clock": "clock", "twenty": "twenty"}),
        dict(id="l2", voice="lily", text="You stopped talking.", post=1.9),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
