"""Little Lamb Stories EP34: the widow's oil (2 Kings 4:1-7). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi
HX, HY = -1.35, 0.55                         # the widow's room, open at the front (y = -0.52); its doorway is in the right wall
P = (-1.10, -0.04)                           # where a pot stands while she fills it
LJ = 0.75                                    # the size of the little jar
CLAY, STONE, SAND, DARK, OLIVE, ROSE, CREAM = (0.74, 0.42, 0.26), (0.80, 0.74, 0.64), (0.86, 0.68, 0.46), (0.46, 0.27, 0.19), (0.52, 0.52, 0.34), (0.76, 0.50, 0.42), (0.92, 0.86, 0.74)
POTS = dict(  # what the neighbours lent them: shape, height, colour, stripe
    v1=("round", 0.42, CLAY, CREAM), v2=("tall", 0.54, STONE, (0.62, 0.30, 0.20)), v3=("crock", 0.36, OLIVE, CREAM), v4=("bowl", 0.17, SAND, None), v5=("round", 0.30, DARK, SAND), v6=("tall", 0.62, CLAY, None),
    v7=("crock", 0.44, SAND, (0.34, 0.46, 0.56)), v8=("round", 0.46, ROSE, CREAM), v9=("cup", 0.17, STONE, CLAY), v10=("cup", 0.085, (0.74, 0.24, 0.18), CREAM), v11=("bowl", 0.20, DARK, None), v12=("tall", 0.46, OLIVE, None), big=("giant", 1.12, SAND, (0.62, 0.30, 0.20)))
BACK = dict(v6=(-2.38, 0.98), v7=(-1.92, 1.22), v12=(-1.52, 1.30), v8=(-0.36, 1.10), v3=(-0.80, 1.28), v5=(-2.36, 0.40))       # along the walls
EMPTY = dict({k: v for k, v in BACK.items() if k not in ("v8", "v3")}, v3=(-1.12, 1.34), v1=(-0.30, 0.42), v2=(-2.02, 0.68), v4=(-1.98, -0.24), v9=(-0.98, -0.32), v11=(-2.40, -0.08), v10=(-0.34, -0.20), big=(-0.66, 0.98))
FULL = {**{k: "m:tenth-0.36" for k in ("v3", "v4", "v5", "v6", "v7", "v8", "v9", "v11", "v12")}}      # these are full when we see them again


def arm(d, ch):
    """`arms` sets both; a single armL or armR wins over it."""
    a = ch.get("arms", d.pop("arms", "down"))
    q = dict(d, **ch)
    q.pop("arms", None)
    return dict(q, armL=ch.get("armL", a), armR=ch.get("armR", a))


def who(t, n, x, y, s, **ch):
    return [(t, n, arm(dict(x=x, y=y, z=0.0, s=s, face=0.0, kneel=0.0, lean=0.0, arms="down", head=(0, 0, 0), joy=0.0, sad=0.0, eyes=0.0), ch), 0.04)]


def mom(t, x, y, face=0.0, **ch):
    return who(t, "mom", x, y, 0.95, face=face, **ch)


def b1(t, x, y, face=0.0, **ch):
    return who(t, "b1", x, y, 0.96, face=face, **ch)


def b2(t, x, y, face=0.0, **ch):
    return who(t, "b2", x, y, 0.78, face=face, **ch)


def off(t, *names):
    return [(t, n, dict(s=0.0), 0.04) for n in names]


def room(t, spots=None, **more):
    """Only these pots are about, each at its spot."""
    q = dict(spots or {}, **more)
    return [(t, n, dict(vis=1.0, hold=None, x=q[n][0], y=q[n][1], z=q[n][2] if len(q[n]) > 2 else 0.0, rx=0.0, ry=0.0) if n in q else dict(vis=0.0, hold=None), 0.04) for n in POTS]


def shake(t, n, k=5, w=0.12, dt=0.10, head=(0.0, 0, 0)):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(head[0], 0, w * (-1) ** i) if i < k - 1 else head), dt) for i in range(k)]


def jar(t, where, **ch):
    """The little jar: in her hand ("mom.L"), in front of her ("mom.robe"), on the stool, or put away (None)."""
    if where is None:
        return [(t, "lj", dict(vis=0.0), 0.04)]
    d = dict(vis=1.0, rx=0.0, ry=0.0, rz=0.0)
    if where == "stool":
        d.update(hold=None, x=ch.pop("x", HX), y=ch.pop("y", 0.06) + 0.056, z=ch.pop("z", 0.4175) + 0.20 * LJ)
    else:
        d.update(hold=where, x=0.0, y=0.0, z=0.0)
    return [(t, "lj", dict(d, **ch), 0.04)]


POUR = [("v1", "m:poured+0.05", "m:second-0.45"), ("v2", "m:second-0.36", "m:tenth-0.40"), ("v10", "m:tenth-0.10", "m:tenth+0.95"), ("big", "b8-0.06", "m:stopped+0.02")]


def oil(st, t):
    """Every pot fills while she pours; the oil falls from the lip of the little jar, wherever that is."""
    T, V, bpy = st.T, stage.Vector, stage.bpy
    if not hasattr(st, "O"):
        st.O = {n: next(o for o in st.family(st.A[n]["root"]) if "_oil" in o.name) for n in POTS}
        st.home = next(o for o in bpy.data.objects if o.name.startswith("openhouse") and o.parent is None)
    st.home.scale.z = 1.12 if T("b8-0.08") <= t < T("b9-0.10") or T("b10-0.10") <= t < T("b11-0.12") else 1.0     # she is up on the stool: room for her head
    lvl, on = {n: 0.0 for n in POTS}, None
    for n, a in FULL.items():
        lvl[n] = 1.0 if t >= T(a) else 0.0
    for n, a, b in POUR:
        a, b = T(a), T(b)
        lo = 0.55 if n == "big" else 0.0
        lvl[n] = max(lvl[n], lo + (1 - lo) * min(1.0, max(0.0, (t - a - 0.12) / (b - a - 0.12)))) if t >= a else lvl[n]
        if a <= t < b:
            on = (n, a, b)
    if t < T("b5"):
        lvl = {n: 0.0 for n in POTS}
    top = {n: st.P.oil_level(st.O[n], u) for n, u in lvl.items()}
    th, dr, lj = st.A["thread"]["root"], st.A["drop"]["root"], st.A["lj"]["root"]
    bpy.context.view_layer.update()
    lip = lj.matrix_world @ V(st.P.LIP)
    th.scale = dr.scale = (0, 0, 0)
    if on:
        n, a, b = on
        r = st.A[n]["root"].matrix_world.to_translation()
        z = r.z + max(top[n], 0.05 * st.O[n]["h"])
        q = min(1.0, (t - a) / 0.12)                                       # it reaches the pot in three frames
        th.location, th.scale = lip, (1, 1, max(0.01, (lip.z - z) * q))
        if st.ep.get("debug"):
            print("POUR", round(t, 2), n, "off", round(lip.x - r.x, 3), round(lip.y - r.y, 3), "lip", round(lip.z, 3), "mouth", round(r.z + st.O[n]["h"], 3))
    a = T("m:stopped") + 0.02                                              # the last drop swells, and lets go
    if a <= t < a + 1.5:
        r = st.A["big"]["root"].matrix_world.to_translation()
        z1, g = r.z + top["big"], max(0.0, t - a - 0.75)
        z = lip.z - 0.012 - 3.2 * g * g
        if z > z1:
            k = min(1.0, (t - a) / 0.6) if g == 0 else 1.0
            dr.location, dr.scale = (lip.x, lip.y, z), (k, k, k)



EP = dict(
    slug="oil", title="ONE LITTLE JAR", ref="2 Kings 4:1-7",
    verse=["\u201cEmpty vessels;", "borrow not a few.\u201d"],
    verse_ref="2 KINGS 4:3 (KJV)",
    vo=dict(
        text=("All she had left... was one little jar of oil.\n"
              "Her husband had died. She owed a lot of money. And tomorrow, a man was coming to take her two boys away.\n"
              "So she ran to God's prophet, Elisha. And he asked her a funny question. \"What do you have in your house?\"\n"
              "\"Nothing!\" she said. \"Nothing at all. Except... a little oil.\"\n"
              "And Elisha smiled. \"Go borrow some jars from your neighbors. Empty ones. And not just a few!\"\n"
              "So the boys knocked on every door. They got big jars. Tiny jars. And one jar bigger than both of them.\n"
              "Then she shut the door, and she picked up that one little jar... and she poured.\n"
              "It filled the first one. And the second. And the tenth! And the little jar... was still full.\n"
              "\"Bring me another one!\" she said.\n"
              "\"Mom... there aren't any more.\"\n"
              "And right then, the oil stopped.\n"
              "So she sold the oil. She paid the man. And she kept her boys.\n"
              "She said she had nothing. But God can do a lot... with a little.\n"
              "So today, whatever you've got left, bring it to him. And bring a lot of jars."),
        beats=["All she", "Her husband", "So she ran", "\"Nothing!\"", "And Elisha", "So the boys", "Then she", "It filled", "\"Bring me", "\"Mom", "And right then", "So she sold", "She said she", "So today"],
        marks={"jar": "one little jar", "died": "had died", "owed": "owed", "tomorrow": "tomorrow", "take": "take her", "elisha": "Elisha", "funny": "funny", "what": "What do", "nothing": "Nothing!", "all": "Nothing at all", "except": "Except",
               "smiled": "smiled", "go": "Go borrow", "empty": "Empty", "few": "not just", "knocked": "knocked", "big": "big jars", "tiny": "Tiny", "bigger": "one jar bigger", "both": "both of them", "shut": "shut", "picked": "picked", "poured": "she poured",
               "first": "the first", "second": "the second", "tenth": "the tenth", "little": "the little jar", "full": "still full", "another": "another", "mom": "Mom", "more": "any more", "stopped": "stopped", "sold": "sold", "paid": "paid", "kept": "kept", "god": "God can",
               "alittle": "with a little", "today": "today", "bring": "bring it", "lot": "bring a lot", "jars": "of jars"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:poured"),
    endcard_at="b13-0.1",
    each=oil,
    labels=[("m:tenth-0.05", "m:little-0.30", "10!"), ("m:stopped-0.05", "b11-0.12", "...PLIP.")],
    clip_ok=[("v1", "nb"), ("v1", "mom"), ("lj", "mom"), ("lj", "b1"), ("lj", "b2"), ("thread", "*"), ("drop", "*"), ("bill", "man"), ("roll", "man"), ("purse", "man"), ("purse", "mom"), ("glow", "*")],
    near={("mom", "b1"): 0.42, ("mom", "b2"): 0.42, ("b1", "b2"): 0.44},
    set=dict(road=False, hills=8, stones=8, trees=[(-3.7, 2.4, 1.0), (3.7, 2.2, 0.9)], sun=(2.9, 4.4, 3.5), clouds=[(1.3, 4.1, 4.9, 0.8), (-1.6, 4.1, 5.2, 0.8)], clear=[(-3.0, 3.6, -1.2, 2.0)],
             decor=[("openhouse", dict(at=(HX, HY), w=2.9, d=2.15, h=1.78, hole=False, jamb=0.50)), ("house", dict(at=(1.55, 1.98), s=1.45)), ("house", dict(at=(3.45, 2.05), s=1.25, wall="wall2")), ("bush", dict(at=(0.72, 1.55), thorns=False, r=0.26))]),
    cast=dict(
        mom=dict(preset="woman2", robe=(0.36, 0.44, 0.60), cloth=(0.88, 0.80, 0.66), sash=(0.78, 0.44, 0.30), brows=True),
        b1=dict(preset="boy", robe=(0.66, 0.42, 0.24)), b2=dict(preset="boy", robe=(0.44, 0.54, 0.38), hair=(0.26, 0.15, 0.08)),
        elisha=dict(preset="elder", robe=(0.56, 0.40, 0.27), cloth=(0.90, 0.84, 0.72), sash=(0.38, 0.24, 0.15), s=0.0),
        man=dict(preset="rich", robe=(0.30, 0.24, 0.36), hair=(0.12, 0.08, 0.05), beard=True, s=0.0),
        nb=dict(preset="woman3", s=0.0), nb2=dict(preset="man4", s=0.0),
        pip=dict(kind="pip", x=-0.55, y=-0.70, face=0.3, s=0.0),
    ),
    props=dict(
        **{n: dict(kind="vessel", vis=0.0, args=dict(shape=a, h=h, col=c, band=b)) for n, (a, h, c, b) in POTS.items()},
        lj=dict(kind="oiljar", s=LJ), stool=dict(kind="stool", x=HX, y=0.06, args=dict(h=0.40)), step=dict(kind="stool", x=0.0, y=0.0, s=1.6, vis=0.0, args=dict(h=0.38)),
        door=dict(kind="doorleaf", x=0.045, y=0.745, rz=-PI2 - 1.0, vis=0.0, args=dict(w=0.76, h=1.56)), bill=dict(kind="bill", vis=0.0), roll=dict(kind="billroll", vis=0.0), purse=dict(kind="purse", vis=0.0),
        fill=dict(kind="glow", x=1.35, y=-2.3, z=1.9, args=dict(power=30.0, r=0.01, count=0, size=0.9)), thread=dict(kind="oilthread"), drop=dict(kind="oildrop"), glow=dict(kind="glow", x=HX, y=0.10, z=0.9, s=0.02, lit=0.0, args=dict(power=20.0, r=0.34, count=40, size=0.30)),
    ),
    mood=[("0", "story", 0.04), ("b1-0.10", "dusk", 0.04), ("b2-0.06", "story", 0.04)],
    keys=[
        # a bare room, and one little jar
        *room("0"), *jar("0", "stool"), *mom("0", HX, 0.60, sad=0.8, head=(0.16, 0, 0), arms="pray"), *b1("0", HX - 0.62, 0.36, 0.7, sad=0.6, head=(0.10, 0, 0)), *b2("0", HX + 0.58, 0.32, -0.7, sad=0.6, head=(0.05, 0, 0)), ("0.6", "b2", dict(head=(-0.25, 0, -0.5)), 0.5),
        *mom("m:jar-0.35", HX, 0.50, sad=0.5, kneel=0.62, head=(0.10, 0, 0.0), arms=(-0.9, 0.0)), *off("m:jar-0.35", "b1", "b2"), ("m:jar+0.35", "mom", dict(head=(0.16, 0.22, 0.0)), 0.5), *b2("m:jar+0.55", HX + 0.62, 0.40, -0.75, sad=0.2, head=(0.0, 0, 0)), ("m:jar+0.60", "b2", dict(x=HX + 0.42), 0.55),
        # why
        *jar("b1-0.10", None), *mom("b1-0.10", HX - 0.10, 0.62, sad=1.0, kneel=0.55, head=(0.22, 0, 0), arms=(-0.62, 0.26)), *b1("b1-0.10", HX - 0.52, 0.42, 1.05, sad=1.0, head=(0.18, 0, 0)), *b2("b1-0.10", HX + 0.34, 0.40, -0.95, sad=1.0, head=(0.16, 0, 0)), ("b1-0.10", "stool", dict(x=HX + 0.92, y=0.55), 0.04),
        *off("m:owed-0.35", "mom", "b1", "b2"), ("m:owed-0.35", "stool", dict(vis=0.0), 0.04), *who("m:owed-0.35", "man", -0.62, 0.10, 1.0, arms=(-1.22, -0.12), head=(0.12, 0, 0)), ("m:owed-0.35", "bill", dict(vis=1.0, hold="man.robe", x=0.0, y=-0.435, z=0.79, sz=0.10), 0.04), ("m:owed-0.35", "roll", dict(vis=1.0, hold="man.robe", x=0.0, y=-0.435, z=0.69), 0.04),
        ("m:owed-0.02", "bill", dict(sz=0.755), 0.95), ("m:owed-0.02", "roll", dict(z=0.030), 0.95), ("m:owed+1.0", "man", dict(head=(0.30, 0, 0.1)), 0.4), ("m:owed+1.45", "man", dict(head=(0.02, 0, 0.0)), 0.4),
        *off("m:tomorrow-0.30", "man"), *mom("m:tomorrow-0.30", HX, 0.30, sad=0.9, arms=(-0.62, 0.30), head=(0.10, 0, 0.0)), *b1("m:tomorrow-0.30", HX - 0.52, 0.10, 0.55, sad=0.7), *b2("m:tomorrow-0.30", HX + 0.50, 0.08, -0.55, sad=0.7), ("m:tomorrow+0.4", "mom", dict(head=(0.05, 0, 0.65)), 0.6),
        ("m:take-0.45", "stool", dict(vis=0.0), 0.04), *who("m:take-0.45", "man", -0.40, -0.18, 1.0, face=-PI2 + 0.40, armL="hips", armR=(-1.45, 0.05), proud=0.6), ("m:take-0.45", "bill", dict(vis=0.0), 0.04), ("m:take-0.45", "roll", dict(vis=0.0), 0.04), *mom("m:take-0.45", -1.42, 0.02, PI2 - 0.45, sad=1.0, arms=(-0.35, 0.75)), *b1("m:take-0.45", -1.96, -0.26, PI2 - 0.4, sad=1.0), *b2("m:take-0.45", -1.96, 0.30, PI2 - 0.4, sad=1.0),
        ("m:take+0.3", "b1", dict(x=-1.90, head=(0, 0, -0.35)), 0.5), ("m:take+0.9", "man", dict(armR=(-1.05, 0.05)), 0.3), ("m:take+1.2", "man", dict(armR=(-1.5, 0.05)), 0.3),
        # she runs to Elisha
        *off("b2-0.06", "man", "b1", "b2"), *mom("b2-0.06", 0.42, -0.30, PI2 - 0.30, sad=0.8, arms=(-0.9, 0.35), lean=-0.22), ("b2-0.02", "mom", dict(x=1.66), 2.0), ("b2+2.0", "mom", dict(lean=0.0, arms="pray"), 0.4), *who("b2-0.06", "elisha", 2.44, -0.20, 1.0, face=-PI2 + 0.55, armR=(-0.75, 0.30)), ("b2+0.8", "elisha", dict(armL=(-1.2, 0.3)), 0.4),
        ("m:funny-0.65", "elisha", dict(armL=(-1.95, -0.38), armR=(-0.75, 0.30), head=(0.0, 0.0, 0.0)), 0.04), ("m:funny-0.3", "elisha", dict(head=(-0.05, 0.28, 0.15)), 0.5), ("m:what-0.15", "elisha", dict(head=(0.05, -0.10, 0.0), armL=(-1.35, 0.35), joy=0.4), 0.35), ("m:what+0.8", "elisha", dict(armL=(-1.0, 0.55)), 0.4), ("m:what+1.35", "elisha", dict(armL=(-1.4, 0.2)), 0.4),
        # nothing. except...
        ("b3-0.10", "elisha", dict(armL="down"), 0.04), *mom("b3-0.10", 1.62, -0.30, PI2 - 0.62, sad=1.0, arms=(-1.2, 0.75), head=(-0.15, 0, 0)), ("m:all-0.15", "mom", dict(arms=(-0.75, 0.95), head=(0.05, 0, 0)), 0.3), *shake("m:all+0.05", "mom", 7, 0.30, 0.15, (0.05, 0, 0)), *jar("b3-0.10", None),
        *jar("m:except-0.05", "mom.L", rz=PI2 - 0.62), ("m:except-0.05", "mom", dict(armR="down", armL=(-0.35, -0.10), sad=0.6, head=(0.20, 0, 0.0)), 0.04), ("m:except+0.45", "mom", dict(armL=(-1.62, 0.02), sad=0.3), 0.7), ("m:except+1.5", "mom", dict(head=(0.0, 0, 0.0)), 0.4),
        # go and borrow
        ("m:smiled-0.55", "elisha", dict(joy=1.0, arms="down", head=(0.05, 0, 0.12)), 0.04), ("m:smiled-0.1", "elisha", dict(head=(-0.05, 0, -0.10)), 0.5), *b1("m:go-0.45", 1.18, -0.02, PI2, joy=0.5), *b2("m:go-0.45", 1.42, 0.30, PI2, joy=0.5), ("m:go-0.45", "mom", dict(x=1.56, y=-0.42, armL=(-1.0, 0.0)), 0.04), ("m:go-0.2", "elisha", dict(armR=(-1.5, 0.6)), 0.4), ("m:go+0.8", "elisha", dict(armR=(-1.2, 1.0)), 0.5),
        ("m:empty-0.1", "elisha", dict(arms=(-1.05, 0.10)), 0.35), ("m:few-0.1", "elisha", dict(arms=(-1.20, 1.25), head=(-0.15, 0, 0)), 0.45), *[(f"m:few+{0.1 + 0.2 * i:.2f}", n, dict(z=0.10 if i % 2 == 0 else 0.0), 0.2) for i in range(6) for n in ("b1", "b2")],
        # door after door
        *off("b5-0.10", "mom", "elisha"), *jar("b5-0.10", None), *b1("b5-0.10", 1.66, 0.84, PI, armR=(-1.6, 0.05)), *b2("b5-0.10", 2.12, 0.86, PI + 0.2, head=(-0.1, 0, 0)), *[(f"m:knocked+{-0.55 + 0.13 * i:.2f}", "b1", dict(armR=(-1.85 if i % 2 else -1.35, 0.05)), 0.13) for i in range(9)],
        *room("m:big-0.40"), ("m:big-0.40", "v8", dict(vis=1.0, hold="b1.robe", x=0.0, y=-0.47, z=0.22), 0.04), *b1("m:big-0.40", 1.05, -0.10, PI2 - 0.25, arms=(-1.35, 0.38), lean=0.20), ("m:big-0.36", "b1", dict(x=1.95), 1.35), *off("m:big-0.40", "b2"),
        *off("m:tiny-0.28", "b1"), *b2("m:tiny-0.28", 1.66, -0.12, 0.0, joy=1.0, arms=(-1.05, -0.30)), ("m:tiny-0.28", "v8", dict(vis=0.0, hold=None), 0.04), ("m:tiny-0.28", "v10", dict(vis=1.0, hold="b2.robe", x=0.0, y=-0.37, z=0.40), 0.04), ("m:tiny+0.05", "b2", dict(arms=(-1.45, -0.34)), 0.35), ("m:tiny+0.05", "v10", dict(z=0.52, y=-0.44), 0.35),
        *room("m:bigger-0.42", big=(1.30, -0.05)), *b1("m:bigger-0.42", 1.16, 0.66, 0.0, joy=0.6), *b2("m:bigger-0.42", 1.72, 0.66, 0.0, joy=0.6), *[(f"m:bigger+{-0.40 + 0.22 * i:.2f}", "big", dict(z=0.07 if i % 2 == 0 else 0.0, x=1.30 + 0.09 * (i + 1), ry=0.05 * (1 if i % 4 < 2 else -1) if i % 2 == 0 else 0.0), 0.22) for i in range(8)], ("m:bigger-0.40", "b1", dict(x=1.77), 1.7), ("m:bigger-0.40", "b2", dict(x=2.33), 1.7),
        ("m:both-0.10", "b1", dict(x=1.50, y=0.62), 0.35), ("m:both-0.02", "b2", dict(x=2.54, y=0.60), 0.35), ("m:both+0.45", "b1", dict(head=(0, 0, 0.35)), 0.3), ("m:both+0.55", "b2", dict(head=(0, 0, -0.35)), 0.3),
        # the door shut, the pots waiting
        *room("b6-0.08", v6=(-2.38, 0.98), v7=(-1.92, 1.22), v12=(-1.52, 1.30), v5=(-2.36, 0.40), v2=(-2.02, 0.62), v4=(-1.98, -0.20), big=(-1.42, 0.62), v1=(-1.75, 0.12)), *mom("b6-0.08", -0.56, 0.80, 0.57, arms=(-1.35, 0.0)), ("b6+0.05", "mom", dict(x=-0.42, y=0.38, face=PI2), 0.95), ("b6-0.08", "door", dict(vis=1.0), 0.04), ("b6+0.05", "door", dict(rz=-PI2), 0.95), *off("b6-0.08", "b1", "b2"), ("m:picked-0.42", "stool", dict(vis=1.0, x=HX, y=0.06), 0.04), *jar("m:picked-0.42", "stool"),
        *room("m:picked-0.42", EMPTY), *mom("m:picked-0.42", HX, 0.58, arms=(-0.95, -0.05), head=(0.18, 0, 0)), *b1("m:picked-0.42", -2.06, 0.18, 0.6), *b2("m:picked-0.42", -0.70, 0.12, -0.6), *jar("m:picked+0.10", "mom.robe", y=-0.40, z=0.52), ("m:picked+0.14", "lj", dict(z=0.82), 0.7), ("m:picked+0.14", "mom", dict(arms=(-1.55, -0.10), head=(0.02, 0, 0)), 0.7), ("m:picked+1.3", "mom", dict(eyes=1.0), 0.3), ("m:picked+2.0", "mom", dict(eyes=0.0), 0.2),
        # she pours
        *room("m:poured-0.30", BACK, v1=P, v9=(-2.20, -0.10), v11=(-1.98, -0.36)), ("m:poured-0.30", "stool", dict(vis=0.0), 0.04), *mom("m:poured-0.30", P[0] - 0.50, P[1] + 0.21, PI2, armL=(-1.55, 0.02), armR=(-0.5, 0.2), head=(0.24, 0, 0)), *jar("m:poured-0.30", "mom.L", rz=PI2, rx=0.35), ("m:poured-0.24", "lj", dict(rx=1.45), 0.32), *b1("m:poured-0.30", -0.46, 0.24, -1.1, head=(0.15, 0, 0)), *b2("m:poured-0.30", -0.92, 0.62, -0.3, head=(0.10, 0, 0)),
        ("m:poured+0.6", "mom", dict(joy=0.6), 0.6), ("m:first+0.3", "b1", dict(joy=1.0, arms=(-1.0, 0.5)), 0.4), ("m:first+0.4", "b2", dict(joy=1.0, z=0.0, arms=(-1.6, 0.5)), 0.4),
        *room("m:second-0.42", BACK, v2=P, v1=(-0.50, -0.20), v9=(-2.40, -0.05), v11=(-2.08, -0.30)), *mom("m:second-0.42", P[0] - 0.50, P[1] + 0.21, PI2, armL=(-1.68, 0.02), armR=(-0.5, 0.4), head=(0.20, 0, 0), joy=0.9), ("m:second-0.42", "lj", dict(rx=1.45), 0.04), *b1("m:second-0.42", -0.42, 0.24, -1.1, head=(0.15, 0, 0), joy=1.0), *b2("m:second-0.42", -0.86, 0.66, -0.3, head=(0.10, 0, 0), joy=1.0),
        *room("m:tenth-0.36", BACK, v10=(P[0], P[1], 0.4175), v1=(-0.42, -0.16), v2=(-0.28, 0.60), v9=(-2.30, -0.34), v11=(-2.42, 0.0), v4=(-0.80, -0.36)), ("m:tenth-0.36", "stool", dict(vis=1.0, x=P[0], y=P[1]), 0.04), *mom("m:tenth-0.36", P[0] - 0.50, P[1] + 0.21, PI2, armL=(-1.60, 0.02), armR=(-0.9, 0.7), head=(0.20, 0, 0), joy=1.0), ("m:tenth-0.36", "lj", dict(rx=0.6), 0.04), ("m:tenth-0.30", "lj", dict(rx=1.45), 0.2), ("m:tenth+0.92", "lj", dict(rx=0.4), 0.2), *b1("m:tenth-0.36", -0.70, 0.36, -0.8, head=(0.12, 0, 0), joy=1.0), *b2("m:tenth-0.36", -1.12, 0.74, 0.0, joy=1.0),
        # still full
        ("m:little-0.32", "stool", dict(vis=0.0), 0.04), *mom("m:little-0.32", HX, 0.40, arms=(-1.18, -0.16), head=(0.34, 0, 0), joy=0.3), *jar("m:little-0.32", "mom.robe", y=-0.40, z=0.66), *b1("m:little-0.32", HX - 0.55, 0.12, 0.9, head=(0.15, 0, 0)), *b2("m:little-0.32", HX + 0.50, 0.10, -0.9, head=(0.0, 0, 0)), ("m:little-0.32", "glow", dict(x=HX, y=0.15, z=0.98, s=0.8, lit=0.10), 1.0), ("m:full-0.1", "mom", dict(joy=1.0, head=(0.05, 0, 0)), 0.45), ("m:full+0.1", "b1", dict(joy=1.0), 0.4), ("m:full+0.2", "b2", dict(joy=1.0, head=(-0.15, 0, 0)), 0.4),
        # another one!
        ("b8-0.08", "glow", dict(s=0.02, lit=0.0), 0.04), *room("b8-0.08", BACK, big=(-0.765, 0.36), v1=(-0.30, -0.10), v2=(-0.62, -0.34), v11=(-1.90, 0.62)), ("b8-0.08", "step", dict(vis=1.0, x=-1.41, y=0.14), 0.04), ("b8-0.08", "big", dict(rz=1.05), 0.04), *mom("b8-0.08", -1.41, 0.14, PI2, z=0.636, armR=(-1.68, 0.02), armL=(-0.3, 0.2), head=(0.20, 0, 0), joy=1.0), *jar("b8-0.08", "mom.R", rz=PI2, rx=1.45), ("m:another-0.35", "mom", dict(armL=(1.20, 0.32), head=(0.05, 0, -1.05)), 0.35), ("m:another+0.35", "mom", dict(armL=(0.80, 0.36)), 0.2), ("m:another+0.6", "mom", dict(armL=(1.20, 0.32)), 0.2), ("m:another+0.8", "mom", dict(armL=(0.80, 0.36)), 0.2),
        *b1("b8-0.08", -2.02, -0.30, 0.6, head=(-0.1, 0, 0.3)), *off("b8-0.08", "b2"), ("m:another+0.5", "b1", dict(head=(0, 0, 0.9)), 0.4),
        # there aren't any more
        *b1("b9-0.10", -2.04, -0.22, 0.35, sad=0.5, head=(-0.12, 0, 0.35)), *b2("b9-0.10", -1.50, -0.22, 0.10, sad=0.5, head=(-0.10, 0, 0.5)), *room("b9-0.10", v6=(-2.40, 0.62), v7=(-1.94, 0.72), v12=(-1.52, 0.70), v5=(-1.14, 0.50), v9=(-2.42, 0.06), v1=(-0.96, -0.06), v4=(-2.48, -0.40), v11=(-1.12, -0.42)), *off("b9-0.10", "mom"), ("b9-0.10", "step", dict(vis=0.0), 0.04), *jar("b9-0.10", None), ("m:mom+0.45", "b1", dict(head=(0.05, 0, -0.6)), 0.4), ("m:mom+0.95", "b1", dict(head=(-0.05, 0, 0.35)), 0.4), ("m:more-0.55", "b1", dict(arms=(-0.75, 0.90)), 0.35), ("m:more-0.40", "b2", dict(arms=(-0.75, 0.90), head=(-0.05, 0, 0.1)), 0.35),
        # plip
        *off("b10-0.10", "b1", "b2"), *room("b10-0.10", BACK, big=(-0.765, 0.36), v1=(-0.30, -0.10), v2=(-0.62, -0.34), v11=(-1.90, 0.62)), ("b10-0.10", "step", dict(vis=1.0), 0.04), *mom("b10-0.10", -1.41, 0.14, PI2, z=0.636, armR=(-1.68, 0.02), armL=(-0.2, 0.1), head=(0.20, 0, 0), joy=0.4), *jar("b10-0.10", "mom.R", rz=PI2, rx=1.45), ("m:stopped+0.45", "mom", dict(head=(0.32, 0, 0), joy=0.0), 0.3),
        ("b11-0.12", "big", dict(rz=0.0), 0.04),
        # sold, paid, kept
        *off("b11-0.12", "b1", "b2"), ("b11-0.12", "door", dict(vis=0.0), 0.04), ("b11-0.12", "step", dict(vis=0.0), 0.04), *jar("b11-0.12", None), *room("b11-0.12", v7=(1.02, 0.12), v5=(1.36, 0.36), v6=(0.78, 0.42)), ("b11-0.12", "v1", dict(vis=1.0, hold="mom.robe", x=0.0, y=-0.50, z=0.40), 0.04), *mom("b11-0.12", 1.36, -0.30, PI2, joy=1.0, arms=(-1.10, 0.18)), *who("b11-0.12", "nb", 2.42, -0.28, 0.95, face=-PI2, joy=1.0, arms=(-0.4, 0.2)), *who("b11-0.12", "nb2", 2.72, 0.30, 0.95, face=-PI2 + 0.4, joy=0.6), ("m:sold-0.1", "nb", dict(arms=(-1.10, 0.18)), 0.4), ("m:sold+0.25", "v1", dict(hold="nb.robe", x=0.0, y=-0.50, z=0.40), 0.04), ("m:sold-0.1", "mom", dict(x=1.42), 0.35), ("m:sold+0.5", "mom", dict(arms=(-0.5, 0.2)), 0.3),
        *off("m:paid-0.42", "nb", "nb2"), *room("m:paid-0.42"), *mom("m:paid-0.42", 1.40, -0.20, PI2 - 0.30, joy=0.6, arms=(-1.15, -0.30)), *who("m:paid-0.42", "man", 2.30, -0.20, 1.0, face=-PI2 + 0.35, arms=(-1.15, -0.30)), ("m:paid-0.42", "purse", dict(vis=1.0, hold="mom.robe", x=0.0, y=-0.385, z=0.665), 0.04), ("m:paid-0.05", "purse", dict(hold="man.robe", x=0.0, y=-0.385, z=0.665), 0.04), ("m:paid-0.30", "mom", dict(x=1.50), 0.25), ("m:paid+0.15", "mom", dict(arms="down", x=1.42), 0.35), ("m:paid+0.15", "man", dict(head=(0.30, 0, 0)), 0.3), ("m:paid+0.75", "man", dict(head=(-0.05, 0, 0), joy=0.8), 0.4),
        *off("m:kept-0.42", "man"), ("m:kept-0.42", "purse", dict(vis=0.0), 0.04), *mom("m:kept-0.42", 1.50, 0.02, 0.0, joy=1.0, kneel=0.75, arms=(-0.75, 0.55), head=(0.05, 0, 0)), *b1("m:kept-0.42", 0.72, -0.10, PI2 - 0.4, joy=1.0, arms=(-1.2, 0.35)), *b2("m:kept-0.42", 2.28, -0.12, -PI2 + 0.4, joy=1.0, arms=(-1.2, 0.35)), ("m:kept-0.38", "b1", dict(x=0.98, y=-0.18), 0.45), ("m:kept-0.38", "b2", dict(x=2.02, y=-0.18), 0.45), ("m:kept+0.05", "mom", dict(arms=(-0.55, 0.62), eyes=1.0, head=(0.05, 0.12, 0)), 0.4),
        # a lot, with a little
        *room("b12-0.10", {k: v for k, v in BACK.items() if k not in ("v5", "v8", "v3")}, v3=(-1.10, 1.32), v1=(-0.30, 0.12), v2=(-2.32, 0.56), v4=(-1.98, -0.20), v9=(-0.72, -0.18), v11=(-2.42, 0.02), v10=(-0.34, -0.26), big=(-0.50, 0.90)), ("b12-0.10", "stool", dict(vis=1.0, x=HX, y=0.0), 0.04), *jar("b12-0.10", "stool", y=0.0), *mom("b12-0.10", HX, 0.74, joy=0.5, arms="pray", head=(0.15, 0, 0)), *b1("b12-0.10", HX - 0.52, 0.46, 0.45, joy=1.0, head=(0.05, 0, 0)), *b2("b12-0.10", HX + 0.40, 0.36, -0.40, joy=1.0), ("m:god-0.2", "glow", dict(x=HX, y=0.05, z=0.95, s=0.9, lit=0.6), 1.2), ("m:god+0.2", "mom", dict(head=(-0.28, 0, 0), joy=1.0), 0.7),
        # bring a lot of jars
        ("b13-0.10", "glow", dict(s=0.3, lit=0.2), 0.04), *b1("b13-0.10", -1.92, -0.28, 0.62, joy=1.0, arms=(-1.35, 0.38)), ("b13-0.10", "v4", dict(vis=0.0), 0.04), ("b13-0.10", "v8", dict(vis=1.0, hold="b1.robe", x=0.0, y=-0.47, z=0.22), 0.04), ("b13-0.10", "pip", dict(s=0.80, x=-0.62, y=-0.62, face=-0.55, look=0.2), 0.04), ("b13-0.10", "v9", dict(vis=0.0), 0.04), ("b13-0.10", "v10", dict(x=-1.02, y=-0.78), 0.04), ("m:bring", "mom", dict(arms="open", head=(-0.05, 0, 0)), 0.7), ("m:lot-0.1", "pip", dict(face=0.05, look=0.9), 0.6), ("m:jars+0.3", "b2", dict(arms="up"), 0.4),
    ],
    shots=[
        ("m:jar-0.35", (HX, 0.3, 0.80), -90, 6, 4.3, 45, 0.12),
        ("b1-0.10", (HX, 0.0, 0.66), -90, 5, 1.95, 47, 0.12),
        ("m:owed-0.35", (HX + 0.02, 0.4, 0.62), -90, 8, 3.2, 46, 0.08),
        ("m:tomorrow-0.30", (-0.62, 0.0, 0.62), -90, 5, 3.0, 46, 0.06),
        ("m:take-0.45", (HX, 0.2, 0.80), -90, 5, 2.7, 47, 0.10),
        ("b2-0.06", (-1.08, 0.0, 0.74), -90, 6, 4.4, 45, 0.06),
        ("m:funny-0.65", [("b2", (0.80, -0.1, 0.78)), ("b2+1.9", (2.04, -0.1, 0.78))], -90, 5, 3.9, 46, 0.05),
        ("b3-0.10", (2.32, -0.2, 0.98), -98, 3, 2.3, 48, 0.10),
        ("m:smiled-0.55", (1.68, -0.3, 0.88), -76, 3, 2.3, 48, 0.12),
        ("m:go-0.45", (2.38, -0.2, 1.04), -96, 3, 1.9, 48, 0.08),
        ("b5-0.10", (1.90, 0.0, 0.78), -90, 6, 4.4, 45, 0.06),
        ("m:big-0.40", (1.96, 0.8, 0.62), -46, 8, 3.2, 46, 0.08),
        ("m:tiny-0.28", [("m:big-0.36", (1.20, 0, 0.52)), ("m:big+0.95", (2.05, 0, 0.52))], -90, 6, 2.9, 46, 0.04),
        ("m:bigger-0.42", (1.66, -0.1, 0.66), -90, 5, 1.9, 48, 0.10),
        ("b6-0.08", [("m:bigger-0.40", (1.50, 0, 0.62)), ("m:bigger+1.3", (2.02, 0, 0.62))], -90, 6, 3.3, 46, 0.04),
        ("m:picked-0.42", (-0.42, 0.0, 0.80), -122, 9, 3.6, 45, 0.06),
        ("m:poured-0.30", (HX, 0.2, 0.72), -90, 14, 3.9, 45, 0.18),
        ("m:second-0.42", (P[0] - 0.14, 0.0, 0.62), -90, 17, 2.7, 47, 0.12),
        ("m:tenth-0.36", (P[0] - 0.06, 0.0, 0.62), -78, 24, 2.1, 48, 0.08),
        ("m:little-0.32", (P[0] - 0.12, 0.0, 0.66), -92, 13, 2.8, 47, 0.10),
        ("b8-0.08", (HX, 0.0, 0.80), -90, 50, 1.45, 50, 0.20),
        ("b9-0.10", (-1.36, 0.1, 0.94), -90, 7, 4.3, 45, 0.06),
        ("b10-0.10", (-1.74, 0.0, 0.50), -90, 22, 2.9, 47, 0.10),
        ("b11-0.12", (-1.06, 0.15, 1.24), -84, 13, 1.8, 48, 0.10),
        ("m:paid-0.42", (1.88, -0.2, 0.74), -90, 6, 3.5, 46, 0.06),
        ("m:kept-0.42", (1.90, -0.2, 0.86), -90, 5, 2.6, 47, 0.08),
        ("b12-0.10", (1.50, 0.0, 0.58), -90, 5, 2.6, 47, 0.12),
        ("b13-0.10", [("b12", (HX, 0.0, 0.62)), ("m:god+0.8", (HX, 0.1, 0.74))], -90, 14, 2.1, 46, -1.05),
        (None, (HX + 0.08, 0.0, 0.80), -90, 8, 5.4, 45, 0.06),
    ],
    sfx=[("m:owed-0.02", "zip-up.wav", 0.10), ("m:funny-0.2", "boing.wav", 0.05), ("m:except+0.5", "ding.wav", 0.08), ("m:knocked-0.45", "knock.wav", 0.35), ("m:tiny+0.1", "squeak.wav", 0.07), *[(f"m:bigger+{-0.40 + 0.44 * i + 0.22:.2f}", "clonk.wav", 0.22) for i in range(4)], ("b6+0.95", "clonk.wav", 0.30),
         ("m:poured+0.10", "pour_oil.wav", 0.30), ("m:second-0.30", "pour_oil.wav", 0.24), ("m:tenth-0.05", "clink.wav", 0.12), ("m:little-0.1", "sparkle.wav", 0.10), ("b8", "pour_oil.wav", 0.24), ("m:more-0.5", "slide-down.wav", 0.04), ("m:stopped+1.02", "drip.wav", 0.35), ("m:paid-0.05", "clink.wav", 0.16), ("m:kept", "sparkle.wav", 0.08), ("m:god", "sparkle.wav", 0.08)],
)

if __name__ == "__main__":
    if "--debug" in sys.argv:
        sys.argv.remove("--debug")
        EP["debug"] = True
    stage.main(EP)
