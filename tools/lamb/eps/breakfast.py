"""Little Lamb Stories EP39: breakfast on the beach (John 21:1-14). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2, PI = math.pi / 2, math.pi
C, SN = math.cos, math.sin
CREW = {"peter": (0.55, -0.20), "john": (0.04, -0.22), "andrew": (-0.72, -0.20), "james": (0.92, 0.15), "thomas": (0.28, 0.21), "nate": (-0.30, 0.20), "simon": (-1.02, 0.15)}      # who stands where in the boat
MEN = 0.72                                   # their size out there
BY = 1.15                                    # how far out the boat lies
FIRE = (-0.35, -0.80)                        # the little fire on the beach
RING = {"jesus": (-0.35, -0.12), "peter": (0.26, -0.26), "john": (-0.98, -0.26), "andrew": (-1.34, -0.80), "james": (0.66, -0.74), "thomas": (0.88, -0.16), "nate": (-1.62, -0.22), "simon": (1.24, -0.62)}
SETS = dict(tomb=("cave", "rolled"), sea=("open", "boat"), bay=("lake", "boat"), beach=("lake", "bfire", "breads", "steam"), shore=("lake",))
WHO = ("jesus", *CREW, "pip")


def arm(d, ch):
    """`arms` sets both; a single armL or armR wins over it."""
    a = ch.get("arms", d.pop("arms", "down"))
    q = dict(d, **ch)
    q.pop("arms", None)
    return dict(q, armL=ch.get("armL", a), armR=ch.get("armR", a))


def who(t, n, x, y, face=0.0, s=0.90, **ch):
    return [(t, n, arm(dict(x=x, y=y, z=0.0, s=s, face=face, kneel=0.0, lean=0.0, arms="down", head=(0, 0, 0), joy=0.0, sad=0.0, eyes=0.0, proud=0.0, wave=0.0), ch), 0.04)]


def place(t, on, *people, **more):
    """Cut to one of the places; everybody and everything that is not named goes."""
    up = set(SETS[on]) | set(more.get("things", ()))
    q = [(t, n, dict(vis=1.0 if n in up else 0.0), 0.04) for n in {n for v in SETS.values() for n in v} | {"net", "catch", "school", "splash", "ring", "coat", "bite", "bite2", "fish"}]
    return q + [(t, n, dict(s=0.0), 0.04) for n in WHO if n not in people] + [(t, "net", dict(hold=None), 0.04), (t, "coat", dict(hold=None), 0.04), (t, "bite", dict(hold=None), 0.04), (t, "bite2", dict(hold=None), 0.04), (t, "boat", dict(rx=0.0, ry=0.0, z=0.0), 0.04)]


def aboard(t, by=BY, bx=0.35, **poses):
    """All seven in the boat."""
    q = [(t, "boat", dict(vis=1.0, x=bx, y=by), 0.04)]
    for i, (n, (x, y)) in enumerate(CREW.items()):
        q += who(t, n, bx + x, by + y, **{**dict(s=MEN, z=0.10, face=0.25 * SN(2.1 * i)), **poses.get("all", {}), **poses.get(n, {})})
    return q


def ring(t, names=tuple(RING), **poses):
    """Sitting round the fire."""
    q = []
    for n in names:
        x, y = RING[n]
        q += who(t, n, x, y, **{**dict(s=0.82, face=math.atan2(FIRE[0] - x, y - FIRE[1]) * 0.75, kneel=0.75), **poses.get("all", {}), **poses.get(n, {})})
    return q


def shake(t, n, k=6, a=0.34, dt=0.13):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(0.03, 0, a if i % 2 == 0 else -a)), dt) for i in range(k)] + [(f"{t}+{dt * k:.2f}", n, dict(head=(0, 0, 0)), dt)]


def nod(t, n, k=6, a=0.20, dt=0.12):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(a if i % 2 == 0 else -0.05, 0, 0)), dt) for i in range(k)]


def hop(t, n, k=4, h=0.10, dt=0.16, z=0.0):
    return [(f"{t}+{dt * i:.2f}", n, dict(z=z + (h if i % 2 == 0 else 0.0)), dt) for i in range(2 * k)]


def each_of(names, fn):
    return [k for i, n in enumerate(names) for k in fn(i, n)]


def machinery(st, t):
    """The boat on the water with everybody in it, the net filling up, the fish looking out, the steam, and a fish that is turned over."""
    P, T, V = st.P, st.T, stage.Vector
    if not hasattr(st, "K"):
        fam = lambda n: st.family(st.A[n]["root"])    # noqa: E731
        st.K = dict(wisp=[o for o in fam("steam") if "_wisp" in o.name], fish=sorted((o for o in st.A["bfire"]["root"].children if "k_f" in o.name), key=lambda o: o.name))
    b = st.state["boat"]
    if b["vis"] > 0.5:
        w = 0.020 * SN(1.9 * t)
        ry, rx = b["ry"] + 0.022 * SN(1.5 * t + 1), b["rx"]
        r = st.A["boat"]["root"]
        r.location.z = b["z"] + w
        r.rotation_euler = (rx, ry, 0)
        for n, (x, y) in CREW.items():
            c = st.state[n]
            if c["s"] > 0.1 and abs(c["x"] - b["x"]) < 1.4 and abs(c["y"] - b["y"]) < 0.34 and c["z"] > 0.05:
                o = st.A[n]["root"]
                dx, dy = c["x"] - b["x"], c["y"] - b["y"]
                o.location.z += w + b["z"] - dx * SN(ry) + dy * SN(rx)
                o.rotation_euler.x += 0.8 * rx * C(c["face"])
                o.rotation_euler.y += 0.8 * ry
    P.net_pose(st.A["net"]["root"], st.state["net"]["look"], t)
    P.school_pose(st.A["school"]["root"], t, st.state["school"]["look"])
    for o in st.K["wisp"]:
        u = (0.42 * t + o["ph"]) % 1.0
        o.location = (1.6 * o["x"] + 0.035 * SN(5 * u + 9 * o["ph"]), o["y"], 0.02 + 0.50 * u)
        o.scale = (max(1e-3, (0.5 + 1.5 * u) * min(1.0, 6 * u) * (1 - u) ** 0.6),) * 3
    for i, o in enumerate(st.K["fish"]):                        # turned over in the air
        x, y, z = o["home"]
        h, a = 0.0, 0.0
        for k, t0 in FLIPS:
            u = (t - T(t0)) / 0.62
            if k == i and 0 < u < 1:
                h, a = 1.9 * u * (1 - u), 2 * PI * stage.smooth(u)
        o.location = (x, y, z + h)
        o.rotation_euler.x = PI2 - 0.10 + a


FLIPS = [(1, "m:breakfast-0.30"), (0, "m:fire+0.55"), (2, "m:fish+0.35")]


EP = dict(
    slug="breakfast", title="JESUS MADE BREAKFAST", ref="John 21:1-14",
    verse=["\u201cJesus saith unto them,", "Come and dine.\u201d"],
    verse_ref="JOHN 21:12 (KJV)",
    vo=dict(
        text=("After Jesus rose from the dead... he made breakfast.\n"
              "Seven of his friends had gone fishing. All night long. And they caught... nothing.\n"
              "At sunrise, a man called from the beach. \"Friends, did you catch any fish?\" \"No,\" they said.\n"
              "\"Throw your net on the right side of the boat.\"\n"
              "As if all the fish... were on the other side.\n"
              "But they did it. And suddenly, the net was so full they couldn't lift it!\n"
              "John looked at the man on the beach. \"It's the Lord!\"\n"
              "And Peter didn't wait for the boat. He put on his coat... and jumped in the water.\n"
              "They pulled the net ashore, and somebody counted. One hundred and fifty-three fish. And not one tear in the net.\n"
              "But on the beach, a fire was already burning. With fish on it. And warm bread.\n"
              "Jesus said, \"Come, and have breakfast.\"\n"
              "He didn't start with a speech. He started with their empty stomachs.\n"
              "If Jesus made you breakfast tomorrow... what would you ask him?"),
        beats=["After Jesus", "Seven of", "At sunrise", "\"Throw your", "As if", "But they", "John looked", "And Peter", "They pulled", "But on the", "Jesus said", "He didn't start", "If Jesus"],
        marks={"breakfast": "breakfast", "seven": "Seven", "night": "All night", "caught": "they caught", "nothing": "nothing", "sunrise": "sunrise", "man": "a man", "friends": "Friends", "no": "No", "throw": "Throw", "right": "right side", "all": "all the fish", "other": "other side", "did": "did it", "suddenly": "suddenly", "full": "so full", "lift": "lift it", "john": "John", "lord": "the Lord", "peter": "Peter",
               "coat": "his coat", "jumped": "jumped", "pulled": "pulled", "counted": "counted", "hundred": "One hundred", "tear": "one tear", "beach": "on the beach", "fire": "a fire", "fish": "With fish", "bread": "warm bread", "come": "Come", "have": "have breakfast", "speech": "speech", "empty": "empty", "made": "made you", "ask": "ask him"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:lord"),
    endcard_at="b12-0.1",
    each=machinery, push=False, hands=False,
    mood=[("0", "firstlight", 0.04), ("m:breakfast-0.75", "story", 0.04), ("b1-0.10", "night", 0.04), ("b2-0.10", "firstlight", 0.04), ("b3-0.10", "story", 0.04)],
    labels=[("m:counted+0.05", "m:counted+0.42", "1..."), ("m:counted+0.42", "m:counted+0.78", "2..."), ("m:counted+0.78", "m:hundred-0.02", "3..."), ("m:hundred+0.35", "m:tear-0.95", "153!"), ("m:empty-0.05", "m:empty+0.95", "GRRROWL")],
    clip_ok=[(n, "*") for n in ("net", "school", "splash", "ring", "catch", "coat", "bite", "bite2", "steam", "glowin", "fish")] + [("boat", n) for n in CREW] + [("cave", "jesus"), ("bfire", "bfire")],
    near={("jesus", "peter"): 0.40, **{(a, b): 0.36 for a in CREW for b in CREW if a < b}},
    set=dict(road=False, hills=8, stones=10, trees=[(-3.7, 2.6, 0.9), (3.8, 2.3, 0.9)], sun=(2.3, 4.4, 2.9), clouds=[(1.3, 4.1, 4.9, 0.8), (-1.7, 4.1, 5.2, 0.8)], clear=[(-3.4, 3.4, -1.6, 3.4)]),
    cast=dict(
        jesus=dict(preset="jesus"), peter=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True), john=dict(preset="man4", robe=(0.28, 0.46, 0.44), hair=(0.22, 0.13, 0.07), beard=False, brows=True),
        andrew=dict(preset="man2", beard=True), james=dict(preset="man1", brows=True), thomas=dict(preset="man4", brows=True), nate=dict(preset="man1", robe=(0.66, 0.42, 0.28), cloth=(0.46, 0.54, 0.62), beard=False), simon=dict(preset="man2", robe=(0.46, 0.30, 0.42), cloth=(0.88, 0.70, 0.42), beard=True),
        pip=dict(kind="pip", x=-1.35, y=-1.05, face=0.3, s=0.0),
    ),
    props=dict(
        open=dict(kind="lake", x=0.0, y=0.55, vis=0.0, args=dict(rx=4.1, ry=3.05)), lake=dict(kind="lake", x=0.0, y=1.85, args=dict(rx=4.0, ry=1.70)), boat=dict(kind="boat", x=0.35, y=BY, vis=0.0, args=dict(length=1.75, width=0.58, sail=False)),
        cave=dict(kind="cavemouth", x=0.0, y=0.55, vis=0.0, args=dict(hw=0.62, hh=1.45)), rolled=dict(kind="rollstone", x=1.28, y=0.16, vis=0.0, args=dict(r=0.66)), glowin=dict(kind="glow", x=0.0, y=1.25, z=0.7, vis=0.0, args=dict(power=60.0, r=0.32, count=40, size=0.4)),
        bfire=dict(kind="beachfire", x=FIRE[0], y=FIRE[1], vis=0.0), breads=dict(kind="breadstone", x=0.26, y=-1.06, vis=0.0), steam=dict(kind="steam", x=FIRE[0], y=FIRE[1], z=0.22, vis=0.0),
        net=dict(kind="fishnet", vis=0.0), catch=dict(kind="catch", vis=0.0), school=dict(kind="school", vis=0.0), splash=dict(kind="splash", vis=0.0), ring=dict(kind="ripple", vis=0.0), coat=dict(kind="cloak", vis=0.0, args=dict(col=(0.24, 0.34, 0.50))),
        bite=dict(kind="loaf", vis=0.0), bite2=dict(kind="loaf", vis=0.0), fish=dict(kind="tilapia", vis=0.0), stars=dict(kind="stars", x=0.0, y=4.1, z=0.0, vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=22.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the tomb is open, the light comes out of it...
        *place("0", "tomb", "jesus", things=("glowin",)), ("0", "glowin", dict(vis=1.0, lit=1.0), 0.04), *who("0", "jesus", 0.0, 0.30, 0.0, s=0.96, arms=(-0.35, 0.55), joy=0.6), ("0.05", "jesus", dict(y=-0.45, arms=(-0.7, 0.95), joy=1.0), 2.0),
        # ... and he makes breakfast
        *place("m:breakfast-0.75", "beach", "jesus"), ("m:breakfast-0.75", "glowin", dict(vis=0.0), 0.04), *who("m:breakfast-0.75", "jesus", FIRE[0], -0.18, 0.0, s=0.96, kneel=0.62, armR=(-1.05, 0.10), armL=(-0.6, 0.35), head=(0.22, 0, 0), joy=0.8), ("m:breakfast-0.36", "jesus", dict(armR=(-1.65, 0.10), head=(-0.18, 0, 0)), 0.2), ("m:breakfast+0.12", "jesus", dict(armR=(-1.0, 0.10), head=(0.18, 0, 0)), 0.3), ("m:breakfast+0.55", "jesus", dict(head=(-0.02, 0.08, 0), joy=1.0, armL=(-0.9, 0.75)), 0.35),
        # all night long
        *place("b1-0.10", "sea", *CREW), ("b1-0.10", "stars", dict(vis=1.0), 0.04), *aboard("b1-0.10", all=dict(eyes=0.0, head=(0.08, 0, 0))),
        *each_of(tuple(CREW), lambda i, n: [(f"m:seven+{0.10 + 0.13 * i:.2f}", n, dict(head=(-0.16, 0, 0), arms=(-0.5, 0.45)), 0.14), (f"m:seven+{0.30 + 0.13 * i:.2f}", n, dict(head=(0.05, 0, 0), arms="down"), 0.25)]),
        ("m:night-0.1", "andrew", dict(eyes=1.0, head=(0.30, 0.22, 0)), 0.6), ("m:night+0.1", "thomas", dict(eyes=1.0, head=(0.05, -0.30, 0)), 0.6), ("m:night+0.2", "simon", dict(head=(-0.25, 0, 0), armR=(-2.3, 0.1)), 0.5), ("m:night+0.3", "john", dict(sad=0.5, head=(0.25, 0, 0)), 0.5), ("m:night", "james", dict(lean=0.10, head=(0.2, 0, 0.4)), 0.6),
        ("m:caught-0.45", "net", dict(vis=1.0, x=0.35 + 0.33, y=BY - 0.70, z=0.05, look=0.0, s=0.85), 0.04), ("m:caught-0.40", "peter", dict(lean=0.18, armL=(-1.2, 0.1)), 0.25), ("m:caught-0.10", "net", dict(z=1.26, y=BY - 0.58), 0.75), ("m:caught-0.10", "peter", dict(armL=(-2.35, 0.05), lean=0.0, face=0.0, head=(-0.10, 0, 0)), 0.75), ("m:caught+0.2", "john", dict(face=PI2 * 0.7, head=(0, 0, 0)), 0.4), ("m:caught+0.2", "james", dict(face=-PI2 * 0.5, head=(0, 0, 0)), 0.4),
        ("m:caught+0.75", "net", dict(face=0.9), 0.5), ("m:caught+1.25", "net", dict(face=-0.6), 0.6), *each_of(("andrew", "thomas"), lambda i, n: [("m:caught+0.4", n, dict(eyes=0.0, head=(0, 0, 0.3)), 0.3)]),
        *each_of(tuple(CREW), lambda i, n: [(f"m:nothing+{0.05 + 0.04 * i:.2f}", n, dict(sad=1.0, head=(0.32, 0, 0), lean=0.12), 0.45)]), ("m:nothing+0.1", "net", dict(z=0.98), 0.6), ("m:nothing+0.1", "peter", dict(armL=(-1.6, 0.05)), 0.6),
        # somebody on the beach, at sunrise
        *place("b2-0.10", "bay", *CREW, "jesus"), ("b2-0.10", "stars", dict(vis=0.0), 0.04), *aboard("b2-0.10", by=2.35, bx=0.55, all=dict(sad=0.6, head=(0.25, 0, 0))), ("b2-0.10", "net", dict(vis=0.0), 0.04), *who("b2-0.10", "jesus", -1.55, -0.62, PI2 + 0.2, s=0.96), ("b2-0.06", "jesus", dict(x=-0.62, y=-0.55), 1.15), ("m:man-0.15", "jesus", dict(face=PI - 0.45), 0.4),
        ("m:man+0.25", "jesus", dict(armR=(-2.5, 0.35), wave=1.0), 0.35), *each_of(tuple(CREW), lambda i, n: [(f"m:man+{0.75 + 0.07 * i:.2f}", n, dict(head=(-0.05, 0, 0), sad=0.2, face=-0.55), 0.3)]), ("m:friends-0.2", "jesus", dict(wave=0.0, armR=(-1.9, 0.5), armL=(-1.9, 0.5)), 0.4), ("m:friends+1.5", "jesus", dict(arms=(-0.9, 0.8)), 0.4),
        # no
        *place("m:no-0.45", "sea", *CREW), *aboard("m:no-0.45", all=dict(face=-0.15), peter=dict(armL=(-1.7, 0.05))), ("m:no-0.45", "net", dict(vis=1.0, x=0.35 + 0.42, y=BY - 0.60, z=1.02, face=0.4, look=0.0, s=0.85), 0.04), *each_of(tuple(CREW), lambda i, n: shake("m:no-0.10", n, 8, 0.34, 0.12)),
        # the other side
        *place("b3-0.10", "beach", "jesus"), *who("b3-0.10", "jesus", -0.74, -0.30, 0.55, s=0.96, armL=(-1.3, 0.35), joy=0.7), ("b3-0.10", "breads", dict(vis=0.0), 0.04), ("m:throw+0.05", "jesus", dict(armL=(-2.3, 0.15)), 0.3), ("m:throw+0.45", "jesus", dict(armL=(-1.2, 0.25)), 0.22), ("m:right-0.1", "jesus", dict(armL=(-1.45, 0.65), head=(0, 0, 0.35)), 0.3), *nod("m:right+0.5", "jesus", 4, 0.14, 0.14),
        *place("b4-0.10", "sea", *CREW, things=("school",)), *aboard("b4-0.10", by=1.50, all=dict(face=0.0)), ("b4-0.10", "net", dict(vis=0.0), 0.04), ("b4-0.10", "school", dict(x=0.35, y=0.52, z=0.0, look=0.0), 0.04), *each_of(tuple(CREW), lambda i, n: [("b4-0.06", n, dict(face=PI + 0.3 * SN(i * 2.0)), 0.04), (f"m:all+{0.95 + 0.05 * i:.2f}", n, dict(face=0.10 * SN(i)), 0.40), (f"m:other+{0.45 + 0.03 * i:.2f}", n, dict(lean=-0.10, head=(0.12, 0, 0)), 0.2)]),
        ("m:all-0.10", "school", dict(look=1.0), 0.65), *[(f"m:other+{0.40 + 0.02 * i:.2f}", n, dict(arms=(-1.0, 0.9)), 0.2) for i, n in enumerate(("peter", "john"))], ("m:other+0.62", "school", dict(look=0.0), 0.28),
        # they did it
        *place("b5-0.10", "sea", *CREW, things=("net",)), *aboard("b5-0.10", peter=dict(armL=(-2.5, 0.2), armR=(-2.3, 0.2)), john=dict(armR=(-2.2, 0.2))), ("b5-0.10", "net", dict(vis=1.0, x=0.72, y=BY - 0.52, z=1.35, look=0.0, s=0.95, face=0.0), 0.04), ("m:did-0.12", "peter", dict(arms=(-1.0, 0.1), lean=0.22), 0.22), ("m:did-0.10", "net", dict(x=0.66, y=0.42), 0.55), ("m:did-0.10", "net", dict(z=1.55), 0.15), ("m:did+0.05", "net", dict(z=-0.10), 0.42),
        ("m:did+0.42", "splash", dict(vis=1.0, x=0.66, y=0.42, z=0.0, s=0.2), 0.04), ("m:did+0.44", "splash", dict(s=0.62), 0.2), ("m:did+0.66", "splash", dict(s=0.0), 0.3), ("m:did+0.5", "peter", dict(lean=0.0, arms="down", head=(0.25, 0, 0)), 0.3), ("m:did+0.4", "john", dict(armR="down", head=(0.2, 0, 0.2)), 0.3),
        *[(f"m:suddenly+{0.02 + 0.20 * i:.2f}", "ring", dict(vis=1.0, x=0.66 + 0.10 * (-1) ** i, y=0.40, z=0.03, s=1.6 if i % 2 else 0.7), 0.18) for i in range(16)], ("m:suddenly+0.10", "boat", dict(rx=-0.02, ry=0.05), 0.25), *each_of(tuple(CREW), lambda i, n: [(f"m:suddenly+{0.10 + 0.03 * i:.2f}", n, dict(face=0.0, arms=(-0.6, 0.9), head=(0.15, 0, 0)), 0.2)]),
        *each_of(("peter", "john", "andrew"), lambda i, n: [("m:suddenly+0.62", n, dict(arms=(-1.15, (0.10, -0.25, -0.35)[i]), lean=0.20, face=(0.0, 0.55, 0.95)[i]), 0.3)]), *each_of(("james", "thomas", "nate", "simon"), lambda i, n: [("m:suddenly+0.7", n, dict(face=0.3 * (1.5 - i), arms=(-1.1, 0.15)), 0.3)]),
        ("m:suddenly+0.72", "net", dict(look=1.0, z=0.10, x=0.66, y=0.36, s=1.05), 0.04), ("m:suddenly+0.80", "net", dict(z=0.74), 0.55), ("m:suddenly+0.80", "boat", dict(rx=0.10), 0.5), *[(f"m:full+{-0.10 + 0.22 * i:.2f}", "net", dict(z=0.74 if i % 2 else 0.62, rx=0.10 if i % 2 else -0.08), 0.2) for i in range(6)], *[(f"m:full+{-0.10 + 0.22 * i:.2f}", n, dict(lean=-0.22 if i % 2 else 0.12), 0.2) for i in range(6) for n in ("peter", "john", "andrew")],
        ("m:lift-0.05", "net", dict(z=0.30), 0.45), ("m:lift-0.05", "boat", dict(rx=0.16), 0.45), *each_of(tuple(CREW), lambda i, n: [("m:lift-0.02", n, dict(lean=0.30, head=(-0.15, 0, 0)), 0.35)]),
        # John looks again
        *place("b6-0.10", "sea", *CREW, things=()), *aboard("b6-0.10", john=dict(face=0.30, head=(0.15, 0, 0)), peter=dict(face=0.9, arms=(-1.1, 0.1), lean=0.2)), ("m:john+0.35", "john", dict(face=-0.55, head=(-0.05, 0, 0)), 0.45), ("m:john+0.5", "nate", dict(face=0.6), 0.4),
        *place("m:lord-1.95", "beach", "jesus"), *who("m:lord-1.95", "jesus", -0.74, -0.30, 0.35, s=0.96, joy=1.0, armR=(-2.4, 0.4), wave=1.0), ("m:lord-1.95", "breads", dict(vis=0.0), 0.04),
        *place("m:lord-0.62", "sea", *CREW, things=()), *aboard("m:lord-0.62", john=dict(face=-0.35, joy=1.0), peter=dict(face=0.5)), ("m:lord-0.30", "john", dict(armR=(-1.75, 0.45), lean=0.10), 0.2), *hop("m:lord-0.1", "john", 3, 0.10, 0.15, 0.10), ("m:lord+0.10", "peter", dict(face=-0.45, joy=1.0, arms=(-1.3, 0.15)), 0.25), *each_of(("andrew", "james", "thomas", "nate", "simon"), lambda i, n: [(f"m:lord+{0.18 + 0.06 * i:.2f}", n, dict(face=-0.5, joy=0.8, arms=(-1.2, 0.10)), 0.3)]),
        # Peter does not wait
        *place("b7-0.10", "sea", *CREW, things=()), *aboard("b7-0.10", all=dict(face=-0.3, joy=0.6), peter=dict(face=-0.2, joy=1.0)), *hop("m:peter+0.05", "peter", 5, 0.09, 0.15, 0.10), ("m:peter+0.3", "peter", dict(armR=(-1.7, 0.4)), 0.3), ("m:coat-0.60", "peter", dict(arms=(-2.6, 0.35)), 0.2),
        ("m:coat-0.42", "coat", dict(vis=1.0, hold="peter.robe", x=0.0, y=0.0, z=1.55, s=0.96), 0.04), ("m:coat-0.36", "coat", dict(z=0.88), 0.35), ("m:coat-0.02", "peter", dict(arms=(-0.35, 0.5), head=(-0.1, 0, 0)), 0.25), *each_of(("john", "james", "thomas"), lambda i, n: [("m:coat-0.1", n, dict(face=(1.2, -1.2, 0.9)[i], arms=(-1.2, 0.05), joy=0.0), 0.3)]),
        ("m:jumped-0.42", "peter", dict(lean=0.30, arms=(0.5, 0.3)), 0.2), ("m:jumped-0.20", "peter", dict(x=0.50, y=0.30, lean=0.10, arms=(-2.7, 0.5)), 0.72), ("m:jumped-0.20", "peter", dict(z=0.95), 0.34), ("m:jumped+0.14", "peter", dict(z=-0.62), 0.38), ("m:jumped+0.14", "boat", dict(ry=0.0, rx=-0.10), 0.3), ("m:jumped+0.55", "boat", dict(rx=0.03), 0.4),
        ("m:jumped+0.30", "splash", dict(vis=1.0, x=0.50, y=0.28, z=0.0, s=0.4), 0.04), ("m:jumped+0.32", "splash", dict(s=1.25), 0.22), ("m:jumped+0.60", "splash", dict(s=0.0), 0.4), *each_of(("john", "andrew", "james", "thomas", "nate", "simon"), lambda i, n: [("m:jumped+0.34", n, dict(lean=-0.12, arms=(-1.6, 0.05)), 0.2), ("m:jumped+0.95", n, dict(lean=0.0, arms="down", face=-0.5), 0.4)]),
        ("m:jumped+0.62", "peter", dict(z=-0.46, face=-PI2 + 0.35, head=(-0.25, 0, 0), lean=0.20), 0.3), ("m:jumped+0.75", "peter", dict(x=-0.75, y=0.30), 1.4), *[(f"m:jumped+{0.72 + 0.22 * i:.2f}", "peter", dict(armL=(-2.7, 0.2) if i % 2 else (-1.0, 0.2), armR=(-1.0, 0.2) if i % 2 else (-2.7, 0.2)), 0.22) for i in range(6)],
        # one hundred and fifty-three
        *place("b8-0.10", "shore", "andrew", "james", "john", "simon", things=("catch",)), ("b8-0.10", "catch", dict(x=-0.95, y=-0.12, z=-0.05, s=0.92, face=0.0), 0.04), ("b8-0.06", "catch", dict(x=-0.30, y=-0.55, z=0.0), "m:counted-0.55"), *each_of(("andrew", "james", "john", "simon"), lambda i, n: [*who("b8-0.10", n, 0.42 + 0.62 * i, -0.62 + 0.10 * (i % 2), -PI2 + 0.25, arms=(-1.1, 0.05), lean=-0.22), ("b8-0.06", n, dict(x=0.92 + 0.62 * i), "m:counted-0.55"), *[(f"b8+{0.05 + 0.24 * k:.2f}", n, dict(lean=-0.32 if k % 2 else -0.10), 0.22) for k in range(8)]]),
        *place("m:counted-0.45", "shore", "nate", "james", "thomas", "peter", things=("catch",)), ("m:counted-0.45", "catch", dict(x=0.10, y=-0.45, z=0.0, s=0.92, face=0.0), 0.04), *who("m:counted-0.45", "nate", -0.98, -0.62, PI2 - 0.45, kneel=0.45, armL=(-1.2, 0.0), head=(0.1, 0, 0)), *who("m:counted-0.45", "james", 1.12, -0.42, -PI2 + 0.55, arms=(-0.4, 0.4)), *who("m:counted-0.45", "thomas", 0.52, 0.32, 0.0, armR="hips"), *who("m:counted-0.45", "peter", -0.42, 0.34, 0.15, joy=0.8),
        ("m:counted-0.45", "coat", dict(vis=1.0, hold="peter.robe", x=0.0, y=0.0, z=0.88, s=0.96), 0.04), *[(f"m:counted+{0.02 + 0.36 * i:.2f}", "nate", dict(armL=(-1.45, 0.15 * (i - 1)), head=(0.16, 0, 0.15 * (i - 1))), 0.12) for i in range(3)], *[(f"m:counted+{0.20 + 0.36 * i:.2f}", "nate", dict(armL=(-1.1, 0.15 * (i - 1))), 0.14) for i in range(3)],
        ("m:hundred+0.25", "nate", dict(kneel=0.0, arms=(-2.7, 0.5), joy=1.0, face=0.25, head=(-0.15, 0, 0)), 0.3), *hop("m:hundred+0.55", "nate", 3, 0.10, 0.16), *each_of(("james", "thomas", "peter"), lambda i, n: [(f"m:hundred+{0.45 + 0.08 * i:.2f}", n, dict(arms=(-1.0, 0.95), joy=1.0, head=(-0.1, 0, 0)), 0.25)]), *hop("m:hundred+0.7", "peter", 3, 0.09, 0.17),
        ("m:tear-1.30", "thomas", dict(x=0.98, y=-0.92, face=-PI2 + 0.55, arms=(-0.8, 0.1), joy=0.0), 0.04), ("m:tear-1.30", "james", dict(s=0.0), 0.04), ("m:tear-1.26", "thomas", dict(lean=0.42, head=(0.18, 0, 0)), 0.4), ("m:tear-0.55", "thomas", dict(head=(0.18, 0.30, 0.2)), 0.35), ("m:tear+0.0", "thomas", dict(head=(0.18, -0.25, -0.15)), 0.35), ("m:tear+0.62", "thomas", dict(lean=0.0, head=(-0.05, 0, 0), arms=(-0.6, 1.0), face=-0.15), 0.35), *nod("m:tear+1.0", "thomas", 5),
        # a fire was already burning
        *place("b9-0.10", "beach", "jesus", "peter", "john", "andrew"), *who("b9-0.10", "jesus", FIRE[0] - 0.10, -0.12, 0.1, s=0.92, kneel=0.62, armR=(-0.9, 0.15), joy=0.8, head=(0.15, 0, 0)), *each_of(("peter", "john", "andrew"), lambda i, n: who("b9-0.10", n, 0.95 + 0.42 * i, -0.30 - 0.26 * (i % 2), 0.3, s=0.86)), ("b9-0.10", "coat", dict(vis=1.0, hold="peter.robe", x=0.0, y=0.0, z=0.88, s=0.96), 0.04),
        *each_of(("peter", "john", "andrew"), lambda i, n: [(f"m:beach+{0.10 + 0.12 * i:.2f}", n, dict(face=-PI2 + 0.45), 0.35), (f"m:fire+{0.05 + 0.10 * i:.2f}", n, dict(lean=0.20, head=(-0.22, 0, 0)), 0.4)]), ("m:fire+0.5", "jesus", dict(armR=(-1.6, 0.1)), 0.2), ("m:fire+0.9", "jesus", dict(armR=(-0.9, 0.15)), 0.3),
        ("m:fish-0.45", "jesus", dict(x=FIRE[0], head=(0.20, 0, 0)), 0.04), ("m:fish+0.3", "jesus", dict(armR=(-1.55, 0.10)), 0.2), ("m:fish+0.75", "jesus", dict(armR=(-0.9, 0.15)), 0.3), ("m:bread-0.35", "jesus", dict(armL=(-1.05, 0.55), head=(0.12, 0, 0.40)), 0.4),
        # come, and have breakfast
        *place("b10-0.10", "beach", "jesus"), *who("b10-0.10", "jesus", FIRE[0], -0.12, 0.25, s=0.96, joy=0.8), ("m:come-0.20", "jesus", dict(arms=(-1.25, 0.55), joy=1.0, head=(-0.05, 0, 0)), 0.35), ("m:come+0.25", "jesus", dict(arms=(-0.75, 0.95)), 0.35), ("m:have+0.30", "jesus", dict(arms=(-1.0, 0.35), head=(0.12, 0.08, 0)), 0.4),
        *who("m:have+0.05", "peter", 1.75, -0.30, -PI2 + 0.2, s=0.82), ("m:have+0.05", "coat", dict(vis=1.0, hold="peter.robe", x=0.0, y=0.0, z=0.88, s=0.96), 0.04), ("m:have+0.10", "peter", dict(x=0.55, y=-0.32, lean=0.22, arms=(-1.0, 0.6), joy=1.0), 0.9),
        # not a speech: bread
        *place("b11-0.10", "beach", "jesus", "peter", "john"), *ring("b11-0.10", ("jesus", "peter", "john"), jesus=dict(joy=0.7), peter=dict(head=(-0.05, 0, 0)), john=dict(head=(-0.05, 0, 0))), ("b11-0.10", "coat", dict(vis=1.0, hold="peter.robe", x=0.0, y=0.0, z=0.555, s=0.96), 0.04), ("m:speech-0.75", "jesus", dict(armR=(-1.9, 0.3), proud=0.6), 0.4), ("m:speech+0.05", "jesus", dict(armR="down", proud=0.0, joy=1.0), 0.4), *shake("m:speech+0.2", "jesus", 4, 0.20, 0.15),
        ("m:empty-0.05", "peter", dict(arms=(-0.75, -0.42), head=(0.40, 0, 0), sad=0.4), 0.2), *[(f"m:empty+{0.02 + 0.07 * i:.2f}", "peter", dict(ry=0.035 if i % 2 else -0.035), 0.07) for i in range(12)], ("m:empty+0.90", "peter", dict(ry=0.0), 0.06), ("m:empty+0.35", "john", dict(face=PI2 * 0.8, head=(0, 0, 0)), 0.3), ("m:empty+0.45", "jesus", dict(face=0.75), 0.3),
        ("m:empty-0.05", "bite", dict(vis=1.0, hold="jesus.L", x=0.0, y=-0.02, z=-0.05, s=0.85), 0.04), ("m:empty+0.55", "jesus", dict(armL=(-1.35, 0.10), lean=0.12), 0.35), ("m:empty+0.95", "peter", dict(arms=(-1.15, 0.0), head=(-0.05, 0, 0), sad=0.0, joy=1.0), 0.3),
        # what would you ask him?
        *place("b12-0.12", "beach", *RING, "pip"), *ring("b12-0.12", all=dict(joy=0.8, arms=(-1.0, 0.0)), jesus=dict(armL=(-1.0, 0.45), armR=(-1.0, 0.45), joy=1.0, face=0.0), nate=dict(kneel=0.1), thomas=dict(kneel=0.1), simon=dict(kneel=0.45)), ("b12-0.12", "coat", dict(vis=1.0, hold="peter.robe", x=0.0, y=0.0, z=0.555, s=0.96), 0.04),
        ("b12-0.12", "bite", dict(vis=1.0, hold="peter.L", x=0.0, y=-0.02, z=-0.05, s=0.8), 0.04), ("b12-0.12", "bite2", dict(vis=1.0, hold="john.R", x=0.0, y=-0.02, z=-0.05, s=0.8), 0.04), *[(f"b12+{0.35 + 0.62 * i:.2f}", n, dict(head=(0.24 if i % 2 else -0.04, 0, 0), arms=(-1.45 if i % 2 else -1.0, -0.12)), 0.3) for i in range(8) for n in ("peter", "john", "andrew")],
        ("m:made+0.3", "jesus", dict(armR=(-1.4, 0.2), armL=(-0.7, 0.35), head=(-0.05, 0, 0)), 0.5), ("m:ask-0.1", "jesus", dict(arms=(-1.0, 0.45), head=(0, 0.10, 0)), 0.5), ("b12-0.12", "pip", dict(s=0.62, x=-1.42, y=-1.40, face=PI2 + 0.1, look=0.1), 0.04), ("m:made-0.2", "pip", dict(x=-0.98, y=-1.32), 0.9), ("m:ask+0.2", "pip", dict(face=PI2 - 0.6, look=0.3), 0.4),
    ],
    shots=[
        ("m:breakfast-0.75", (0.0, 0.0, 0.80), -90, 5, 4.6, 45, 0.16),
        ("b1-0.10", (FIRE[0], -0.40, 0.52), -90, 9, 3.4, 47, 0.10),
        ("m:night-0.35", (0.35, BY, 0.95), -90, 6, 6.4, 45, 0.10),
        ("m:caught-0.45", (0.20, BY, 0.66), -90, 5, 3.9, 47, 0.08),
        ("m:nothing-0.15", (0.45, BY, 0.86), -90, 5, 4.4, 45, 0.08),
        ("b2-0.10", (0.38, BY, 0.74), -90, 5, 4.6, 47, 0.10),
        ("m:friends-0.15", (-0.10, 0.6, 0.76), -90, 7, 5.9, 45, 0.08),
        ("m:no-0.45", (-0.55, -0.5, 0.92), -52, 4, 2.7, 46, 0.08),
        ("b3-0.10", (0.38, BY, 0.76), -90, 4, 4.0, 47, 0.10),
        ("b4-0.10", (-0.40, -0.5, 0.84), -90, 4, 2.9, 46, 0.08),
        ("m:other+0.95", (0.35, 1.05, 0.46), -90, 21, 5.1, 45, 0.06),
        ("m:suddenly+0.60", (0.42, BY - 0.2, 0.72), -90, 6, 5.0, 45, 0.08),
        ("b6-0.10", (0.45, BY - 0.3, 0.60), -90, 6, 4.1, 46, 0.10),
        ("m:lord-1.95", (0.30, BY, 0.90), -90, 3, 2.5, 48, 0.12),
        ("m:lord-0.62", (-0.55, -0.5, 0.80), -90, 4, 3.6, 46, 0.06),
        ("b7-0.10", (0.38, BY, 0.86), -90, 3, 2.9, 47, 0.12),
        ("m:jumped-0.45", (0.62, BY, 0.82), -90, 4, 3.4, 46, 0.08),
        ("b8-0.10", (0.10, 0.8, 0.58), -90, 6, 5.0, 45, 0.06),
        ("m:counted-0.45", (0.45, -0.4, 0.62), -90, 7, 4.9, 45, 0.06),
        ("m:tear-1.30", (0.02, -0.4, 0.66), -90, 7, 4.7, 45, 0.10),
        ("b9-0.10", (0.62, -0.75, 0.62), -90, 7, 2.9, 46, 0.10),
        ("m:fish-0.45", (0.30, -0.4, 0.54), -90, 7, 4.9, 45, 0.08),
        ("b10-0.10", (-0.12, -0.80, 0.24), -90, 24, 2.3, 47, 0.12),
        ("b11-0.10", (-0.15, -0.35, 0.70), -90, 6, 3.9, 46, 0.10),
        ("b12-0.12", (-0.28, -0.35, 0.58), -90, 6, 3.4, 46, 0.12),
        (None, (-0.22, -0.55, 0.66), -90, 9, 5.6, 45, 0.10),
    ],
    sfx=[("m:breakfast-0.30", "puff.wav", 0.05), ("m:breakfast+0.32", "clonk.wav", 0.10), ("m:caught-0.10", "drip.wav", 0.30), ("m:caught+0.5", "drip.wav", 0.22), ("m:all-0.05", "splash.wav", 0.07), ("m:all+0.35", "drip.wav", 0.25), ("m:other+0.62", "splash.wav", 0.07), ("m:did+0.42", "splash.wav", 0.12), ("m:suddenly+0.82", "splash.wav", 0.10), ("m:lift-0.05", "splash.wav", 0.08),
         ("m:lord-0.05", "sparkle.wav", 0.10), ("m:coat-0.36", "zip-up.wav", 0.07), ("m:jumped-0.18", "boing.wav", 0.06), ("m:jumped+0.31", "splash.wav", 0.20), ("m:counted+0.04", "ding.wav", 0.05), ("m:counted+0.40", "ding.wav", 0.05), ("m:counted+0.76", "ding.wav", 0.05), ("m:hundred+0.35", "sparkle.wav", 0.12), ("m:fire+0.55", "puff.wav", 0.05), ("m:fish+0.35", "puff.wav", 0.05), ("m:empty-0.02", "slide-down.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)
