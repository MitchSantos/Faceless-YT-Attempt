"""Little Lamb Stories EP80: the net that nearly sank two boats (Luke 5:1-11). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(sea=("open", "boat"), pair=("open", "boat", "boat2"), shore=("lake", "boat"), out=())
WHO = ("jesus", "peter", "andrew", "john", "james", "pip")
THINGS = ("net", "net2", "heap", "heap2", "catch", "f1", "f2", "f3", "f4", "splash", "ring", "stars", "stool", "nl", "gleam")
place = places(SETS, WHO, THINGS)
MEN = 0.72
CARGO = {"heap": ("boat", (0.10, 0.0, 0.27)), "heap2": ("boat2", (-0.10, 0.0, 0.27))}
SN = math.sin


def machinery(st, t):
    """Boats rock and carry whoever and whatever is in them; the net swings and fills."""
    M = stage.Matrix
    for k, b in enumerate(("boat", "boat2")):
        c = st.state[b]
        if c["vis"] < 0.5:
            continue
        q = c["wave"]                                          # 1 afloat, 0 on the sand
        rx, ry, z = c["rx"] + 0.018 * q * SN(1.7 * t + k), c["ry"] + 0.024 * q * SN(1.5 * t + 1 + 2 * k), c["z"] + 0.018 * q * SN(1.9 * t + k)
        B = M.Translation((c["x"], c["y"], z)) @ M.Rotation(ry, 4, "Y") @ M.Rotation(rx, 4, "X")
        st.A[b]["root"].matrix_world = B
        for n in WHO:
            s = st.state[n]
            if s["s"] > 0.1 and s["hold"] is None and abs(s["x"] - c["x"]) < 1.05 and abs(s["y"] - c["y"]) < 0.36 and s["z"] > 0.05:
                o = st.A[n]["root"]
                o.matrix_world = B @ M.Translation((-c["x"], -c["y"], 0)) @ o.matrix_basis
        for h, (w, at) in CARGO.items():
            if w == b and st.state[h]["vis"] > 0.5:
                e = st.state[h]
                st.A[h]["root"].matrix_world = B @ M.Translation(at) @ M.Diagonal((e["s"], e["s"], e["s"] * e["sz"], 1))
    for n in ("net", "net2"):
        if st.state[n]["vis"] > 0.5:
            st.P.net_pose(st.A[n]["root"], st.state[n]["look"], t)


def boats(t, x=-0.10, y=0.70, z=0.0, second=None, **ch):
    q = thing(t, "boat", x, y, 0.0, 1.0, z, wave=1.0, **ch)
    return q + (thing(t, "boat2", second[0], second[1], 0.0, 1.0, z, wave=1.0) if second else [])


def aboard(t, n, bx, by, dx, dy=0.0, face=0.0, **ch):
    return who(t, n, bx + dx, by + dy, face, **{**dict(s=MEN, z=0.10), **ch})


def leap(t, n, x0, y0, x1, y1, z0, z1, h=0.75, d=0.8, a=0.0):
    """A fish that jumps."""
    return [(t, n, dict(vis=1.0, x=x0, y=y0, z=z0, s=0.62, rz=a, ry=-0.9), 0.04), (f"{t}+0.05", n, dict(x=x1, y=y1), d), (f"{t}+0.06", n, dict(z=max(z0, z1) + h), d * 0.45), (f"{t}+{0.06 + d * 0.45:.2f}", n, dict(z=z1), d * 0.5), (f"{t}+0.07", n, dict(ry=0.9), d), (f"{t}+{d + 0.06:.2f}", n, dict(vis=0.0), 0.03)]


def shoal(t, x, y, k=6, dt=0.42, z0=0.0, z1=0.45):
    """One fish after the other, out of the water and into the boat."""
    q = []
    for i in range(k):
        s = 1 if i % 2 else -1
        q += leap(f"{t}+{dt * i:.2f}", f"f{i % 4 + 1}", x + s * (0.75 + 0.1 * (i % 3)), y - 0.55, x + s * 0.15 * (i % 3), y, z0, z1, 0.55 + 0.1 * (i % 3), 0.85, 0.0 if s < 0 else PI)
    return q


EP = dict(
    slug="nets", title="TOO MANY FISH", ref="Luke 5",
    verse=["\u201c\u2026at thy word", "I will let down the net.\u201d"],
    verse_ref="LUKE 5:5 (KJV)",
    vo=dict(
        text=("They caught so many fish, two boats almost sank.\n"
              "But that was the morning. The night before? Nothing. Peter and his friends fished all night long, and they didn't catch one fish.\n"
              "So they were washing their nets. They were tired. They were done.\n"
              "And Jesus climbed into Peter's boat. \"Go back out,\" he said, \"where it's deep. And let down your nets.\"\n"
              "Now, Peter was the fisherman. Jesus was the carpenter. And Peter said, \"We worked all night, and we got nothing... But because you say so, I will.\"\n"
              "And the net got heavy. And it got heavier. And it started to rip! \"Help! Come over here!\"\n"
              "The other boat came. And they filled them both. Fish everywhere! And the boats started to sink.\n"
              "And Peter got down on his knees, right there in the fish. \"Go away from me, Lord. I'm not a good man.\"\n"
              "And Jesus didn't go away. \"Don't be afraid,\" he said. \"From now on, you'll catch people.\"\n"
              "It was the biggest catch of their lives. And they left it on the beach... and went with him.\n"
              "What would you try one more time, if he asked you?"),
        beats=["They caught so many", "But that was the", "So they were washing", "And Jesus climbed into", "Now, Peter was the", "And the net got", "The other boat came.", "And Peter got down", "And Jesus didn't go", "It was the biggest", "What would you try"],
        marks={"many": "so many fish", "sank": "almost sank", "night": "The night before", "nothing": "Nothing", "all": "all night long", "one": "catch one fish", "tired": "They were tired", "done": "They were done", "climbed": "climbed into", "back": "Go back out", "deep": "where it's deep", "let": "let down", "fisher": "the fisherman", "jesus": "Jesus was the", "carp": "the carpenter", "worked": "We worked", "got": "we got nothing", "but": "But because", "will": "I will", "heavy": "got heavy", "heavier": "got heavier", "rip": "started to rip", "help": "Help!", "other": "The other boat", "filled": "they filled them", "every": "Fish everywhere", "sink": "started to sink", "knees": "on his knees", "away": "Go away", "good": "I'm not a good", "didnt": "didn't go away", "afraid": "Don't be afraid", "now": "From now on", "people": "catch people", "left": "And they left it", "went": "and went with"},
        hold=3.6),
    music=dict(sad="m:night", resolve="m:every"),
    endcard_at="b10-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:night-0.12", "night", 0.04), ("b2-0.10", "firstlight", 0.04), ("b4-0.10", "story", 0.04)],
    labels=[("m:fisher-0.10", "m:jesus-0.15", "FISHERMAN"), ("m:carp-0.10", "m:worked-0.35", "CARPENTER")],
    clip_ok=[(n, "*") for n in THINGS + ("open", "lake", "boat", "boat2")] + [("peter", "jesus")],
    near={(a, b): 0.36 for a in WHO for b in WHO if a < b},
    set=dict(road=False, hills=0, stones=8, trees=[], sun=None, clouds=[(-1.6, 4.1, 4.5, 0.8), (1.6, 4.2, 5.0, 0.8)], clear=[(-3.4, 3.4, -1.8, 3.6)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.7, h=0.55)), ("mound", dict(at=(0.3, 4.1), w=2.0, d=0.7, h=0.42)), ("mound", dict(at=(2.2, 3.9), w=2.2, d=0.7, h=0.60))]),
    cast=dict(
        jesus=dict(preset="jesus", s=0.0), peter=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), andrew=dict(preset="man2", beard=True, brows=True, s=0.0), john=dict(preset="man4", robe=(0.36, 0.50, 0.40), brows=True, s=0.0), james=dict(preset="man1", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        open=dict(kind="lake", x=0.0, y=0.90, vis=0.0, args=dict(rx=4.1, ry=3.35)), lake=dict(kind="lake", x=0.0, y=2.05, vis=0.0, args=dict(rx=4.0, ry=1.85)), boat=dict(kind="boat", vis=0.0, args=dict(length=1.32, width=0.52, sail=False)), boat2=dict(kind="boat", vis=0.0, args=dict(length=1.32, width=0.52, sail=False)),
        net=dict(kind="fishnet", vis=0.0), net2=dict(kind="fishnet", vis=0.0), heap=dict(kind="fishheap", vis=0.0, args=dict(count=21, w=0.62)), heap2=dict(kind="fishheap", vis=0.0, args=dict(count=21, w=0.62)), catch=dict(kind="catch", vis=0.0), f1=dict(kind="tilapia", vis=0.0), f2=dict(kind="tilapia", vis=0.0), f3=dict(kind="tilapia", vis=0.0), f4=dict(kind="tilapia", vis=0.0),
        splash=dict(kind="splash", vis=0.0), ring=dict(kind="ripple", vis=0.0), stars=dict(kind="stars", x=0.0, y=4.2, z=0.0, vis=0.0), stool=dict(kind="stool", vis=0.0), nl=dict(kind="glow", x=0.4, y=-1.8, z=2.4, vis=0.0, args=dict(power=34.0, r=0.01, count=0, size=0.9)), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=18.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # two boats, almost under
        *place("0", "pair", "peter", "andrew", "john", "james", things=("heap", "heap2")), *boats("0", 0.05, 0.45, -0.06, second=(-0.12, 1.75)), *thing("0", "heap", 0, 0, 0.0, 0.92), *thing("0", "heap2", 0, 0, 0.0, 0.92), *aboard("0", "peter", 0.05, 0.45, -0.62, 0.0, 0.35, z=0.12, arms=(-2.3, 0.4), joy=1.0), *aboard("0", "andrew", 0.05, 0.45, 0.76, 0.0, -0.35, z=0.12, arms=(-1.3, 0.8)), *aboard("0", "john", -0.12, 1.75, 0.55, 0.0, 0.0, z=0.12, arms=(-2.4, 0.4)), *aboard("0", "james", -0.12, 1.75, -0.78, 0.0, 0.2, z=0.12, arms=(-1.4, 0.8)), *shoal("0.15", 0.05, 0.45, 9, 0.42), *hop("0.3", "peter", 5, 0.05, 0.14, 0.12), ("m:sank-0.75", "boat", dict(z=-0.22), 1.3), ("m:sank-0.65", "boat2", dict(z=-0.24), 1.3), ("m:sank-0.5", "peter", dict(arms=(-1.7, 0.7), joy=0.0, head=(0.35, 0, 0)), 0.3), ("m:sank-0.4", "andrew", dict(arms=(-2.0, -0.4), head=(0.35, 0, 0)), 0.3),
        # the night before: nothing
        *place("m:night-0.12", "sea", "peter", "andrew", things=("stars", "nl", "net")), *boats("m:night-0.12"), ("m:night-0.12", "nl", dict(vis=1.0, lit=0.55), 0.04), *aboard("m:night-0.12", "peter", -0.10, 0.70, 0.24, -0.05, 0.10, armR=(-1.2, 0.1), sad=0.3), *aboard("m:night-0.12", "andrew", -0.10, 0.70, -0.55, 0.0, 0.5, head=(0.1, 0, 0)), *thing("m:night-0.12", "net", 0.52, 0.05, 0.4, 0.85, 0.20, look=0.0), ("m:nothing-0.45", "net", dict(z=1.16), 0.5), ("m:nothing-0.45", "peter", dict(armR=(-2.0, 0.55)), 0.5), ("m:nothing+0.2", "andrew", dict(sad=1.0, head=(0.3, 0, 0)), 0.4), ("m:nothing+0.2", "peter", dict(sad=1.0, head=(0.15, 0, -0.2)), 0.4), ("m:nothing+0.5", "net", dict(rz=-0.6), 0.8),
        ("m:all-0.6", "net", dict(vis=0.0), 0.04), ("m:all-0.6", "peter", dict(armR=(-0.3, 0.1), head=(0.1, 0, 0)), 0.3), ("m:all+0.1", "andrew", dict(eyes=1.0, head=(0.30, 0.25, 0)), 0.6), ("m:all+0.8", "andrew", dict(head=(0.42, 0.30, 0)), 0.8), ("m:one-0.4", "net", dict(vis=1.0, x=0.52, y=0.05, z=0.30, rz=0.2, look=0.0), 0.04), ("m:one-0.36", "net", dict(z=1.16), 0.4), ("m:one-0.36", "peter", dict(armR=(-2.0, 0.55)), 0.4), *shake("m:one+0.3", "peter", 5, 0.25, 0.16),
        # washing the nets
        *place("b2-0.10", "shore", "peter", "andrew", things=("net",)), *thing("b2-0.10", "boat", 0.45, 1.35, 0.10, 1.0, 0.02, wave=0.0), *who("b2-0.10", "peter", -0.36, 0.0, 0.35, kneel=0.75, arms=(-1.1, 0.0), lean=-0.12), *who("b2-0.10", "andrew", 0.62, 0.0, -0.45, kneel=0.75, arms=(-1.0, 0.05)), *thing("b2-0.10", "net", -0.16, -0.52, 0.0, 0.80, 0.56, look=0.0), *[(f"b2+{0.05 + 0.24 * i:.2f}", "net", dict(z=0.52 if i % 2 == 0 else 0.62), 0.22) for i in range(8)], *[(f"b2+{0.05 + 0.24 * i:.2f}", "peter", dict(arms=(-0.95 if i % 2 == 0 else -1.25, 0.0)), 0.22) for i in range(8)], ("m:tired-0.1", "andrew", dict(eyes=1.0, head=(0.35, 0.25, 0), arms=(-0.3, 0.1)), 0.5), ("m:tired+0.1", "peter", dict(sad=0.8, head=(0.30, 0, 0)), 0.4), ("m:done-0.15", "net", dict(z=0.40), 0.18), ("m:done-0.15", "peter", dict(arms=(-0.2, 0.3), head=(-0.2, 0, 0), lean=0.12), 0.25),
        # he climbed into the boat
        *place("b3-0.10", "shore", "jesus", "peter"), *thing("b3-0.10", "boat", 0.10, 0.95, 0.0, 1.0, 0.0, wave=0.6), *who("b3-0.10", "peter", -0.86, 0.05, PI2 + 0.3, arms=(-0.4, 0.2)), *who("b3-0.10", "jesus", 0.95, 0.15, -PI2 - 0.5, s=0.80), ("b3+0.0", "jesus", dict(x=0.62, y=0.30), 0.6), ("m:climbed-0.1", "jesus", dict(x=0.42, y=0.93), 0.65), ("m:climbed-0.1", "jesus", dict(z=0.62), 0.32), ("m:climbed+0.24", "jesus", dict(z=0.12, s=0.76), 0.33), ("m:climbed+0.5", "boat", dict(z=-0.03), 0.2), ("m:climbed+0.75", "boat", dict(z=0.0), 0.35), ("m:climbed+0.7", "jesus", dict(face=0.0), 0.4), ("m:climbed+0.4", "peter", dict(head=(-0.05, 0, 0.3), arms=(-0.9, 0.7)), 0.35),
        ("m:back-0.1", "jesus", dict(armL=(-1.7, 0.75), joy=0.6), 0.35), ("m:deep-0.1", "jesus", dict(face=PI2 + 0.7, armL=(-1.6, 0.15)), 0.4), ("m:let-0.6", "jesus", dict(face=0.0, arms=(-1.6, 0.35)), 0.35), ("m:let+0.1", "jesus", dict(arms=(-0.7, 0.45)), 0.35),
        # one is the fisherman, the other one the carpenter
        *place("b4-0.10", "sea", "peter", things=("net",)), *boats("b4-0.10"), *aboard("b4-0.10", "peter", -0.10, 0.70, 0.12, 0.0, 0.0, armL="hips", armR=(-1.9, 0.60), proud=0.8), *thing("b4-0.10", "net", 0.38, 0.45, 0.3, 0.80, 1.06, look=0.0), ("m:fisher+0.2", "peter", dict(head=(-0.12, 0, 0.2)), 0.3),
        *place("m:jesus-0.12", "sea", "jesus", things=("stool",)), *boats("m:jesus-0.12"), *aboard("m:jesus-0.12", "jesus", -0.10, 0.70, 0.12, 0.0, 0.0, s=0.76, arms=(-1.15, -0.05)), *thing("m:jesus-0.12", "stool", 0.02, 0.34, 0.0, 0.85, 0.50), ("m:carp+0.0", "stool", dict(rz=1.2), 0.9), ("m:carp+0.1", "jesus", dict(joy=1.0, head=(0.05, 0.12, 0)), 0.4),
        *place("m:worked-0.12", "sea", "jesus", "peter", things=("net",)), *boats("m:worked-0.12"), *aboard("m:worked-0.12", "jesus", -0.10, 0.70, -0.55, 0.0, PI2 - 0.55, s=0.76), *aboard("m:worked-0.12", "peter", -0.10, 0.70, 0.45, -0.02, -PI2 + 0.65, sad=0.5, arms=(-0.9, 0.7)), *thing("m:worked-0.12", "net", 0.98, 0.30, 0.3, 0.72, 0.62, look=0.0), ("m:got-0.1", "peter", dict(arms=(-1.2, 0.9), head=(0, 0.2, 0)), 0.3), *shake("m:got+0.1", "peter", 5, 0.22, 0.15), ("m:but-0.2", "peter", dict(arms=(-0.3, 0.2), head=(0.25, 0, 0), sad=0.2), 0.5), ("m:but+0.6", "peter", dict(head=(-0.05, 0, 0)), 0.5), ("m:will-0.1", "peter", dict(face=0.25, arms=(-1.3, 0.1)), 0.25), *nod("m:will+0.2", "peter", 3), ("m:will+0.1", "jesus", dict(joy=1.0), 0.3),
        # over the side; and it got heavy
        *place("b5-0.10", "sea", "jesus", "peter", "andrew", things=("net", "ring", "splash")), *boats("b5-0.10"), *aboard("b5-0.10", "jesus", -0.10, 0.70, -0.68, 0.05, 0.6, s=0.74), *aboard("b5-0.10", "peter", -0.10, 0.70, 0.05, -0.12, 0.0, arms=(-1.05, 0.05), lean=-0.15, head=(0.2, 0, 0)), *aboard("b5-0.10", "andrew", -0.10, 0.70, 0.62, -0.08, -0.25, arms=(-1.05, 0.05), lean=-0.12), *thing("b5-0.10", "net", 0.18, 0.06, 0.0, 0.95, 0.10, look=0.4), ("b5-0.10", "splash", dict(s=0.0), 0.04), *[(f"b5+{0.02 + 0.22 * i:.2f}", "ring", dict(vis=1.0, x=0.18, y=0.02, z=0.03, s=1.5 if i % 2 else 0.7), 0.20) for i in range(20)], *[(f"m:heavy+{0.24 * i:.2f}", n, dict(lean=0.10 if i % 2 else -0.22), 0.22) for i in range(14) for n in ("peter", "andrew")], ("m:heavy-0.1", "net", dict(look=0.75, z=0.42), 0.5), ("m:heavy+0.1", "boat", dict(rx=0.07), 0.6), ("m:heavier-0.1", "net", dict(look=1.0, z=0.55, s=1.10), 0.5), ("m:heavier+0.1", "boat", dict(rx=0.13), 0.6), ("m:heavier+0.2", "jesus", dict(joy=1.0, arms=(-0.9, 0.6)), 0.4), *[(f"m:rip+{0.12 * i:.2f}", "net", dict(rz=0.22 if i % 2 else -0.22), 0.11) for i in range(8)], ("m:rip+0.1", "peter", dict(head=(-0.2, 0, 0), arms=(-1.3, 0.3)), 0.25),
        ("m:help-0.15", "peter", dict(face=-0.35, armR=(-2.6, 0.40), armL=(-1.1, 0.1), lean=0.0, wave=1.0), 0.2), *hop("m:help+0.1", "peter", 6, 0.06, 0.13, 0.10),
        # the other boat
        *place("b6-0.10", "pair", "peter", "andrew", "john", "james", things=("heap",)), *boats("b6-0.10", 0.05, 0.45, 0.0, second=(2.9, 1.65)), ("b6-0.05", "boat2", dict(x=-0.05), 1.6), *thing("b6-0.10", "heap", 0, 0, 0.0, 0.4), ("b6+0.2", "heap", dict(s=0.90), 3.2), *aboard("b6-0.10", "peter", 0.05, 0.45, -0.62, 0.0, 0.6, arms=(-1.2, 0.2)), *aboard("b6-0.10", "andrew", 0.05, 0.45, 0.78, 0.0, -0.6, arms=(-1.2, 0.2)), *aboard("b6-0.10", "john", 2.9, 1.65, 0.55, 0.0, 0.0, armR=(-2.4, 0.4)), *aboard("b6-0.10", "james", 2.9, 1.65, -0.70, 0.0, -0.2, arms=(-1.0, 0.3)), ("b6-0.05", "john", dict(x=0.50), 1.6), ("b6-0.05", "james", dict(x=-0.75), 1.6), ("m:filled-0.12", "heap2", dict(vis=1.0, s=0.3), 0.04), ("m:filled+0.0", "heap2", dict(s=0.90), 1.8), *shoal("b6+0.3", 0.05, 0.45, 14, 0.40), ("m:every-0.1", "peter", dict(arms=(-2.5, 0.45), joy=1.0, face=0.0), 0.25), ("m:every-0.05", "andrew", dict(arms=(-2.5, 0.45), joy=1.0, face=0.0), 0.25), ("m:every+0.0", "john", dict(arms=(-2.5, 0.45), joy=1.0), 0.25), ("m:every+0.05", "james", dict(arms=(-2.5, 0.45), joy=1.0), 0.25), *hop("m:every+0.1", "john", 5, 0.05, 0.13, 0.10), *hop("m:every+0.05", "andrew", 5, 0.05, 0.13, 0.10),
        ("m:sink-0.55", "boat", dict(z=-0.20, ry=0.03), 1.3), ("m:sink-0.45", "boat2", dict(z=-0.22, ry=-0.03), 1.3), *[(f"m:sink+{0.05 * i:.2f}", n, dict(arms=(-1.7, 0.7), joy=0.0, head=(0.35, 0, 0)), 0.25) for i, n in enumerate(("peter", "john", "andrew", "james"))],
        # on his knees, in the fish
        *place("b7-0.10", "sea", "jesus", "peter", things=("heap",)), *boats("b7-0.10", z=-0.10), *thing("b7-0.10", "heap", 0, 0, 0.0, 0.88, sz=0.62), *aboard("b7-0.10", "jesus", -0.10, 0.70, -0.62, 0.05, PI2 - 0.55, s=0.78, z=0.14), *aboard("b7-0.10", "peter", -0.10, 0.70, 0.62, -0.05, -PI2 + 0.50, z=0.14), ("m:knees-0.35", "peter", dict(kneel=0.85, x=0.46, head=(0.40, 0, 0), sad=1.0), 0.55), ("m:away-0.1", "peter", dict(arms=(-1.6, 0.25), head=(0.15, 0, -0.3)), 0.35), ("m:good-0.1", "peter", dict(arms=(-2.2, -0.42), head=(0.40, 0, 0)), 0.4),
        # he didn't go away
        *place("b8-0.10", "sea", "jesus", "peter", things=("heap",)), *boats("b8-0.10", z=-0.10), *thing("b8-0.10", "heap", 0, 0, 0.0, 0.88, sz=0.62), *aboard("b8-0.10", "jesus", -0.10, 0.70, -0.62, 0.05, PI2 - 0.55, s=0.78, z=0.14), *aboard("b8-0.10", "peter", -0.10, 0.70, 0.56, -0.05, -PI2 + 0.50, z=0.14, kneel=0.85, head=(0.40, 0, 0), sad=1.0), ("m:didnt-0.2", "jesus", dict(x=-0.30, kneel=0.35), 0.7), ("m:didnt+0.3", "jesus", dict(armL=(-1.35, 0.0), head=(0.1, 0, 0)), 0.4), ("m:afraid-0.1", "peter", dict(head=(-0.05, 0, 0), sad=0.4), 0.5), ("m:now-0.1", "jesus", dict(kneel=0.0, armL=(-1.5, 0.8), face=0.2, joy=0.8), 0.4), ("m:people-0.1", "jesus", dict(arms=(-1.7, 0.75), joy=1.0), 0.3), ("m:people+0.0", "peter", dict(kneel=0.3, sad=0.0, joy=0.7, face=-0.4), 0.5),
        # they left it on the beach
        *place("b9-0.10", "shore", "peter", "andrew", "john", "james", things=("catch",)), *thing("b9-0.10", "boat", 0.75, 1.65, 0.12, 1.0, 0.02, wave=0.0), *thing("b9-0.10", "catch", -0.05, -0.35, 0.0, 0.95), *who("b9-0.10", "peter", -0.78, 0.10, 0.45, s=0.86, joy=0.7), *who("b9-0.10", "andrew", -0.25, 0.52, 0.10, s=0.86, joy=0.8, arms=(-1.0, 0.8)), *who("b9-0.10", "john", 0.38, 0.55, -0.10, s=0.86, joy=0.8, arms=(-1.0, 0.8)), *who("b9-0.10", "james", 0.94, 0.12, -0.45, s=0.86, joy=0.8),
        *place("m:left-0.12", "shore", "jesus", "peter", "andrew", "john", "james", things=("catch",)), *thing("m:left-0.12", "boat", -1.10, 1.75, 0.12, 1.0, 0.02, wave=0.0), *thing("m:left-0.12", "catch", -0.62, -0.85, 0.0, 0.80), *each_of(("jesus", "peter", "andrew", "john", "james"), lambda i, n: who("m:left-0.12", n, (0.62, 0.05, 0.75, 0.10, 0.80)[i] - 0.25, (0.55, 0.10, -0.05, -0.55, -0.62)[i], PI2 + 0.45, s=0.84) + [("m:left-0.05", n, dict(x=(0.62, 0.05, 0.75, 0.10, 0.80)[i] + 0.35, y=(0.55, 0.10, -0.05, -0.55, -0.62)[i] + 0.45), 4.6)] + [(f"m:left+{0.24 * j + 0.06 * i:.2f}", n, dict(z=0.05 if j % 2 == 0 else 0.0), 0.22) for j in range(18)]), ("m:left+0.9", "peter", dict(head=(0, 0, -0.9)), 0.35), ("m:left+1.8", "peter", dict(head=(0, 0, 0)), 0.35),
        # one more time
        *place("b10-0.10", "shore", "pip", things=("net",)), *thing("b10-0.10", "boat", 0.35, 1.35, 0.08, 1.0, 0.0, wave=0.6), *thing("b10-0.10", "net", 0.50, -0.30, 0.2, 0.75, 0.56, look=0.0), *pip("b10-0.10", -0.25, -0.40, PI2 - 0.5, s=0.72), ("b10+1.6", "pip", dict(face=0.10, look=0.2), 0.45), *hop("b10+2.3", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("m:night-0.12", (0.0, 0.7, 0.62), -90, 13, 5.6, 45, 0.10),
        ("m:all-0.65", (0.02, 0.4, 0.72), -90, 6, 4.4, 45, 0.06),
        ("m:one-0.45", (-0.55, 0.6, 0.72), -90, 5, 2.9, 45, 0.06),
        ("b2-0.10", (0.20, 0.4, 0.80), -90, 5, 3.4, 45, 0.05),
        ("b3-0.10", (0.12, 0.0, 0.62), -90, 8, 4.6, 45, 0.06),
        ("m:back-0.12", (0.0, 0.5, 0.78), -90, 8, 5.4, 45, 0.06),
        ("b4-0.10", (0.38, 0.9, 0.82), -90, 5, 3.3, 45, 0.05),
        ("m:jesus-0.12", (0.10, 0.5, 0.82), -90, 5, 3.4, 45, 0.05),
        ("m:worked-0.12", (0.02, 0.5, 0.84), -90, 5, 3.3, 45, 0.05),
        ("b5-0.10", (0.0, 0.6, 0.82), -90, 6, 4.2, 45, 0.08),
        ("m:help-0.15", (0.02, 0.3, 0.66), -90, 8, 5.0, 45, 0.10),
        ("b6-0.10", (0.0, 0.5, 0.92), -90, 5, 3.1, 45, 0.05),
        ("m:every-0.12", (0.0, 0.8, 0.62), -90, 13, 6.4, 45, 0.08),
        ("b7-0.10", (0.0, 0.8, 0.60), -90, 11, 5.6, 45, 0.10),
        ("b8-0.10", (-0.14, 0.6, 0.72), -90, 7, 4.4, 45, 0.08),
        ("m:now-0.12", (-0.08, 0.6, 0.72), -90, 6, 3.9, 45, 0.05),
        ("b9-0.10", (-0.02, 0.6, 0.76), -90, 5, 4.0, 45, 0.05),
        ("m:left-0.12", (0.05, 0.0, 0.62), -90, 9, 5.4, 45, 0.06),
        ("b10-0.10", (0.10, -0.2, 0.62), -90, 9, 5.4, 45, 0.06),
        (None, (0.06, -0.2, 0.52), -90, 9, 3.9, 45, 0.08),
    ],
    sfx=[("0.2", "splash.wav", 0.07), ("m:sank-0.6", "slide-down.wav", 0.07), ("m:nothing-0.1", "drip.wav", 0.09), ("b2+0.2", "drip.wav", 0.08), ("m:done-0.1", "splash.wav", 0.05), ("m:climbed+0.2", "stomp.wav", 0.06), ("m:heavy-0.1", "splash.wav", 0.07), ("m:rip+0.0", "zip-up.wav", 0.07), ("m:help-0.1", "boing.wav", 0.06), ("m:every-0.1", "sparkle.wav", 0.08), ("m:every+0.3", "splash.wav", 0.07), ("m:sink-0.5", "slide-down.wav", 0.07), ("m:people-0.1", "sparkle.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)
