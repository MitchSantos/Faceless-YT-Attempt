"""Little Lamb Stories EP28: Shadrach, Meshach and Abednego in the fiery furnace (Daniel 3). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi
KY = 1.95                                 # the furnace stands here
TRIO = ("shad", "mesh", "abed")
CROWD = {"c1": (-1.42, 0.45), "c2": (-0.86, 0.78), "c3": (-0.05, 0.98), "c4": (0.78, 0.80), "c5": (1.40, 0.42), "c6": (-1.10, 1.45), "c7": (1.05, 1.50), "c8": (-0.42, 1.72), "c9": (0.48, 1.75)}
FIELD = {"c1": (-0.98, -0.72), "c2": (-0.33, -0.86), "c3": (0.33, -0.86), "c4": (0.98, -0.72), "c5": (-1.42, 0.10), "c6": (1.42, 0.10), "c7": (-0.92, 1.35), "c8": (0.0, 1.50), "c9": (0.92, 1.35)}
BOW = dict(kneel=1.0, lean=-1.05, head=(0.35, 0, 0), arms=(-1.65, 0.05), eyes=1.0)
UPR = dict(eyes=0.0, kneel=0.0, lean=0.0, head=(0, 0, 0), arms="down")


def place(t, names, **ch):
    return [(t, n, dict(ch), 0.04) for n in names]


def kiln(t, on=True, sz=1.0):
    return [(t, n, dict(vis=1.0 if on else 0.0, sz=sz), 0.04) if n != "kiln" else (t, n, dict(vis=1.0 if on else 0.0), 0.04) for n in ("kiln", "fback", "ffront", "ftop")]


def inside(t, names=TRIO, x0=-0.52, dx=0.46, y=1.22, s=0.70, face=0.0):
    return [(t, n, dict(x=x0 + dx * i, y=y + (0.06 if i % 2 else 0.0), s=s, face=face, arms="down", head=(0, 0, 0), joy=0.0, kneel=0.0, lean=0.0), 0.04) for i, n in enumerate(names)]


def crowd(t, on=True, y=0.0, face=0.0, spots=CROWD, **ch):
    return [(t, n, dict(x=x, y=b + y, s=0.88 if on else 0.0, face=face, **ch), 0.04) for n, (x, b) in spots.items()]


def bow(t, gap=0.07, dur=0.55):
    return [(f"{t}+{gap * i:.2f}", n, dict(BOW), dur) for i, n in enumerate(sorted(CROWD, key=lambda n: -abs(CROWD[n][0])))]


def tour(n, t0, x, y, r, ph, k=5, dt=0.75):
    """Somebody strolls about in the fire as if it were a garden."""
    o = []
    for i in range(k):
        a = ph + 1.15 * i
        o.append((f"{t0}+{dt * i:.2f}", n, dict(x=x + r * math.sin(a), y=y + 0.5 * r * math.cos(a), face=0.9 * math.sin(a + 1.4)), dt))
    return o


def flames(st, t):
    """The fire is never still."""
    if not hasattr(st, "fl"):
        st.fl = [(o, i, k) for k, n in enumerate(("fback", "ffront", "ftop")) for i, o in enumerate(x for x in st.family(st.A[n]["root"]) if "_t" in x.name and x.type == "MESH")]
    for o, i, k in st.fl:
        j = i // 2 + 7 * k
        q = math.sin(t * (6.3 + 0.7 * (j % 5)) + j * 1.9) * 0.55 + math.sin(t * (10.7 + 0.9 * (j % 3)) + j * 0.7) * 0.45
        o.scale = (1 - 0.06 * q, 1 - 0.06 * q, 1 + 0.17 * q)
        o.rotation_euler = (0.05 * math.sin(t * 5.1 + j), 0.10 * math.sin(t * (4.3 + 0.5 * (j % 4)) + j * 2.3), 0)


EP = dict(
    slug="furnace", title="FOUR MEN IN THE FIRE", ref="Daniel 3",
    verse=["\u201cLo, I see four men loose,", "walking in the midst of the fire,", "and they have no hurt.\u201d"],
    verse_ref="DANIEL 3:25 (KJV)",
    vo=dict(
        text=("The king threw three men into the fire. Then he counted... four.\n"
              "The king of Babylon had built a giant statue, all of gold. \"When the music plays,\" he said, \"everyone bows down to it.\"\n"
              "The music played. And everybody bowed. Everybody... except three.\n"
              "Shadrach, Meshach, and Abednego. They bowed to God, and nobody else.\n"
              "The king was furious. \"Bow down, or I'll throw you into the furnace! What god could save you then?\"\n"
              "They said, \"Our God can save us from the fire. But even if he doesn't... we will not bow.\"\n"
              "So the king made the furnace seven times hotter. And in they went.\n"
              "Then he jumped to his feet. \"Didn't we throw in three men? I see four! And they're walking around in there!\"\n"
              "\"Come out!\" he shouted. And out they came. Not one hair was burned. They didn't even smell like smoke.\n"
              "And the king said, \"No other god can save like this.\"\n"
              "So... when everybody else bows, will you stay standing?"),
        beats=["The king threw", "The king of", "The music", "Shadrach", "The king was", "They said", "So the king", "Then he jumped", "\"Come out", "And the king said", "So... when"],
        marks={"three": "three men", "fire": "the fire", "counted": "Then he counted", "four": "four.", "statue": "giant statue", "gold": "of gold", "music": "music plays", "bows": "bows down", "played": "played", "bowed": "everybody bowed", "except": "except three", "shad": "Shadrach", "mesh": "Meshach", "abed": "Abednego", "god": "to God", "furious": "furious", "bow5": "Bow down", "throw": "throw you", "save5": "What god", "our": "Our God", "even": "But even", "not": "we will not", "hotter": "seven times", "went": "And in they", "jumped": "jumped", "didnt": "Didn't we", "i4": "I see four", "walking": "And they're", "come": "Come out", "out": "And out they", "hair": "Not one hair", "smell": "didn't even", "smoke": "smoke", "no": "No other", "when": "when everybody", "stay": "will you stay"},
        ),
    music=dict(sad="b4", resolve="m:i4"),
    endcard_at="m:when-0.1",
    each=flames,
    mood=[("0", "dusk", 0.04), ("b1", "story", 0.04), ("m:hotter-0.45", "dusk", 0.04), ("b8+0.1", "story", 0.04)],
    labels=[("m:counted+0.35", "m:counted+0.80", "1"), ("m:counted+0.80", "m:counted+1.25", "2"), ("m:counted+1.25", "m:four-0.10", "3"), ("m:four-0.05", "b1-0.12", "4"), ("m:hotter-0.1", "m:went-0.3", "7 TIMES HOTTER")],
    tags=[("m:shad", "m:mesh-0.05", "shad", "SHADRACH"), ("m:mesh", "m:abed-0.05", "mesh", "MESHACH"), ("m:abed", "m:god-0.6", "abed", "ABEDNEGO")],
    clip_ok=[("kiln", "*"), ("fback", "*"), ("ffront", "*"), ("ftop", "*"), ("glow4", "*"), ("sky", "*")],
    push=False,
    flash=[("m:went+1.45", 0.35, 0.40, 0.85)],
    set=dict(road=False, hills=0, stones=0, trees=[], sun=(-1.9, 4.4, 3.5), clouds=[(-2.7, 4.1, 4.9, 0.9), (1.7, 4.1, 5.6, 0.8), (3.0, 4.1, 4.3, 0.7)],
             decor=[("palm", dict(at=(-3.25, 1.55, 0), s=1.0)), ("palm", dict(at=(3.25, 1.35, 0), s=0.9, rz=2.0)), ("palm", dict(at=(-2.75, 2.75, 0), s=1.15, rz=1.0)), ("palm", dict(at=(2.95, 2.65, 0), s=1.1, rz=3.0))]),
    cast=dict(
        shad=dict(preset="man4", robe=(0.26, 0.40, 0.62), sash="gold", brows=True, s=0.0),
        mesh=dict(preset="man2", robe=(0.36, 0.52, 0.34), cloth=(0.92, 0.88, 0.76), brows=True, s=0.0),
        abed=dict(preset="man3", robe=(0.44, 0.13, 0.11), cloth=(0.88, 0.80, 0.62), brows=True, s=0.0),
        fourth=dict(preset="man4", robe="shine", skin=(0.86, 0.66, 0.48), hair=(0.93, 0.88, 0.76), beard=False, sash="gold", s=0.0),
        king=dict(preset="king", s=0.0),
        g1=dict(preset="soldier", s=0.0), g2=dict(preset="soldier", robe=(0.44, 0.34, 0.26), s=0.0),
        m1=dict(preset="man2", robe=(0.60, 0.44, 0.62), s=0.0), m2=dict(preset="woman2", s=0.0), m3=dict(preset="man4", robe=(0.80, 0.60, 0.34), s=0.0),
        c1=dict(preset="man3", s=0.0), c2=dict(preset="woman2", s=0.0), c3=dict(preset="man2", s=0.0), c4=dict(preset="woman1", s=0.0), c5=dict(preset="man4", s=0.0), c6=dict(preset="man1", s=0.0), c7=dict(preset="woman3", s=0.0), c8=dict(preset="man4", robe=(0.42, 0.50, 0.46), s=0.0), c9=dict(preset="man2", robe=(0.50, 0.36, 0.44), s=0.0),
        pip=dict(kind="pip", x=0.0, y=-1.35, face=-0.2, s=0.0),
    ),
    props=dict(
        kiln=dict(kind="kiln", x=0.0, y=KY), ftop=dict(kind="fire", x=0.0, y=KY, z=2.30, args=dict(spots=((-0.16, 0.0, 0.62), (0.15, 0.05, 0.80), (0.0, -0.14, 0.50)))),
        fback=dict(kind="fire", x=0.0, y=KY, args=dict(spots=((-0.92, 0.12, 0.95), (-0.62, 0.42, 1.30), (-0.30, 0.22, 1.10), (0.02, 0.50, 1.52), (0.34, 0.22, 1.16), (0.64, 0.44, 1.38), (0.94, 0.10, 0.92)))),
        ffront=dict(kind="fire", x=0.0, y=KY, args=dict(spots=((-0.86, -1.02, 0.42), (-0.62, -1.18, 0.30), (-0.36, -1.24, 0.22), (0.12, -1.25, 0.20), (0.44, -1.22, 0.24), (0.68, -1.14, 0.34), (0.88, -1.00, 0.46)))),
        statue=dict(kind="colossus", x=0.0, y=3.0, s=1.28, vis=0.0), crown=dict(kind="crown", hold="king.robe", x=0.0, y=0.03, z=1.185),
        horn=dict(kind="horn", hold="m1.R", x=0.0, y=-0.015, z=0.035, s=0.80, rx=0.30, rz=0.20, vis=0.0), harp=dict(kind="harp", hold="m2.robe", x=-0.10, y=-0.33, z=0.62, vis=0.0), drum=dict(kind="drum", hold="m3.robe", x=0.0, y=-0.40, z=0.52, rx=0.35, vis=0.0),
        throne=dict(kind="throne", x=0.95, y=-0.10, rz=0.0, vis=0.0),
        glow4=dict(kind="glow", hold="fourth.robe", x=0.0, y=0.10, z=0.75, s=0.02, lit=0.0, args=dict(power=16.0, r=0.34, count=36)), sky=dict(kind="glow", x=0.0, y=0.6, z=2.25, s=0.02, lit=0.0, args=dict(power=60.0, r=0.42, count=60)),
    ),
    keys=[
        # the hook: three go in, and he counts four
        *inside("0"), ("0", "king", dict(s=1.0, x=-0.60, y=-0.98, face=PI - 0.35), 0.04), *[("0.1", n, dict(head=(-0.15, 0, h)), 0.8) for n, h in zip(TRIO, (0.35, -0.2, -0.4))],
        ("m:counted-0.1", "king", dict(armR=(-1.35, 0.25)), 0.3), *[(f"m:counted+{0.35 + 0.45 * i:.2f}", "king", dict(armR=(-1.62 if i % 2 else -1.40, 0.30 - 0.12 * i), head=(0, 0, 0.18 - 0.14 * i)), 0.2) for i in range(3)],
        ("m:four-0.65", "fourth", dict(s=0.74, x=1.30, y=1.52, face=-0.9), 0.04), ("m:four-0.62", "fourth", dict(x=0.80, y=1.24, face=-0.25), 0.75), ("m:four-0.65", "glow4", dict(s=1.0, lit=1.0), 0.5), ("m:four+0.05", "king", dict(arms=(-2.2, 0.75), z=0.07, head=(-0.12, 0, -0.2)), 0.16), ("m:four+0.21", "king", dict(z=0.0), 0.16),
        # the statue
        *place("b1", TRIO + ("fourth",), s=0.0), ("b1", "glow4", dict(s=0.02, lit=0.0), 0.04), *kiln("b1", False), ("b1", "statue", dict(vis=1.0), 0.04), ("b1", "king", dict(x=0.72, y=0.55, z=0.0, face=0.35, arms="down", head=(0, 0, 0), proud=1.0), 0.04), ("m:statue-0.1", "king", dict(armR=(-2.35, 0.45), face=0.75), 0.5),
        *place("m:music-0.45", ("king",), s=0.0), *[("m:music-0.45", n, dict(s=1.0, x=x, y=y, face=f, armR=r, armL=l), 0.04) for n, x, y, f, r, l in (("m1", -0.62, -0.30, 0.15, (-1.98, -0.42), "down"), ("m2", 0.02, -0.12, 0.0, (-1.15, -0.10), (-1.15, -0.30)), ("m3", 0.64, -0.30, -0.15, (-1.05, -0.05), (-0.95, -0.22)))],
        ("m:music-0.45", "horn", dict(vis=1.0), 0.04), ("m:music-0.45", "harp", dict(vis=1.0), 0.04), ("m:music-0.45", "drum", dict(vis=1.0), 0.04),
        *[(f"m:music+{0.28 * k - 0.2:.2f}", "m3", dict(armR=(-1.30 if k % 2 else -0.95, -0.05)), 0.24) for k in range(6)], *[(f"m:music+{0.35 * k - 0.2:.2f}", "m2", dict(armR=(-1.30 if k % 2 else -1.00, -0.02)), 0.3) for k in range(5)],
        *place("m:bows-0.75", ("m1", "m2", "m3"), s=0.0), *place("m:bows-0.75", ("horn", "harp", "drum"), vis=0.0), ("m:bows-0.75", "statue", dict(vis=0.0), 0.04), ("m:bows-0.75", "king", dict(s=1.0, x=0.0, y=-0.55, face=0.0, arms="down"), 0.04), ("m:bows-0.35", "king", dict(armR=(-0.75, 0.45), head=(0.15, 0, 0)), 0.35),
        # the music plays, and everybody bows
        *place("b2-0.05", ("king",), s=0.0, proud=0.0), ("b2-0.05", "statue", dict(vis=1.0), 0.04), *place("b2-0.05", ("m1", "m2", "m3"), s=1.0), *place("b2-0.05", ("horn", "harp", "drum"), vis=1.0), *[(f"b2+{0.28 * k:.2f}", "m3", dict(armR=(-1.30 if k % 2 else -0.95, -0.05)), 0.24) for k in range(6)], *[(f"b2+{0.35 * k:.2f}", "m2", dict(armR=(-1.30 if k % 2 else -1.00, -0.02)), 0.3) for k in range(5)],
        *place("m:bowed-0.45", ("m1", "m2", "m3"), s=0.0), *place("m:bowed-0.45", ("horn", "harp", "drum"), vis=0.0), ("m:bowed-0.45", "statue", dict(vis=0.0), 0.04), *crowd("m:bowed-0.45", spots=FIELD), *[("m:bowed-0.45", n, dict(x=x, y=0.25, s=1.0, face=0.0, arms="down", head=(0, 0, 0)), 0.04) for n, x in zip(TRIO, (-0.60, 0.0, 0.60))],
        *bow("m:bowed+0.05", 0.05, 0.6), ("m:except-0.9", "mesh", dict(head=(0, 0, 0.45)), 0.4), ("m:except-0.5", "shad", dict(head=(0, 0, 0.35)), 0.4), ("m:except-0.5", "abed", dict(head=(0, 0, -0.35)), 0.4), ("m:except+0.3", "mesh", dict(head=(0, 0, 0)), 0.3), ("m:except+0.3", "shad", dict(head=(0, 0, 0)), 0.3), ("m:except+0.3", "abed", dict(head=(0, 0, 0)), 0.3),
        # their names
        ("m:shad", "shad", dict(joy=0.6, head=(-0.08, 0, 0.1)), 0.3), ("m:mesh", "mesh", dict(joy=0.6, head=(-0.08, 0, -0.1)), 0.3), ("m:abed", "abed", dict(joy=0.6, head=(-0.08, 0, 0.1)), 0.3), ("m:god-0.4", "sky", dict(s=1.0, lit=0.6), 0.8), *[("m:god-0.4", n, dict(head=(-0.42, 0, 0), arms="pray"), 0.5) for n in TRIO],
        # the king is furious
        ("b4-0.08", "sky", dict(s=0.02, lit=0.0), 0.04), *kiln("b4-0.08"), *crowd("b4-0.08", False, **UPR), ("b4-0.08", "king", dict(s=1.0, x=0.0, y=-0.70, face=0.0, arms=(-1.9, 0.55), head=(0.12, 0, 0)), 0.04), *place("b4-0.08", TRIO, s=0.0), *[(f"b4+{0.22 * k:.2f}", "king", dict(arms=(-2.3 if k % 2 else -1.8, 0.55), head=(0.12, 0, 0.16 * (1 if k % 2 else -1)), z=0.03 if k % 2 else 0.0), 0.2) for k in range(9)],
        ("m:bow5", "king", dict(armR=(-0.70, 0.40), armL="hips", z=0.0, head=(0.2, 0, 0)), 0.25), ("m:throw-0.2", "king", dict(armR=(-1.15, 1.45), face=0.55, head=(0, 0, -0.35)), 0.35),
        *[("m:save5-0.55", n, dict(x=x, y=0.10, s=1.0, face=0.0, arms="down", head=(-0.05, 0, 0), joy=0.0), 0.04) for n, x in zip(TRIO, (-0.60, 0.0, 0.60))], ("m:save5-0.55", "king", dict(x=0.62, y=-1.02, face=PI + 0.3, arms="hips", head=(0, 0, 0)), 0.04), ("m:save5", "king", dict(armR=(-1.35, 0.35)), 0.3), ("m:save5+0.9", "king", dict(armR=(-1.6, 0.55)), 0.4),
        # their answer
        *place("b5-0.12", ("king",), s=0.0), *[("b5-0.12", n, dict(x=x, y=-0.52, s=1.0, face=0.0, arms="down"), 0.04) for n, x in zip(TRIO, (-0.60, 0.0, 0.60))], ("m:our-0.1", "shad", dict(armR=(-1.2, 0.55), head=(-0.20, 0, 0)), 0.45), ("m:even-0.4", "shad", dict(armR=(0.02, 0.36), armL=(0.02, 0.20), head=(0, 0, 0)), 0.45),
        ("m:even-0.2", "mesh", dict(armR=(0.02, 0.36), armL=(0.02, 0.36)), 0.45), ("m:even-0.2", "abed", dict(armL=(0.02, 0.36)), 0.45), ("m:not-0.15", "mesh", dict(head=(0.02, 0, 0.22)), 0.2), ("m:not+0.10", "mesh", dict(head=(0.02, 0, -0.22)), 0.24), ("m:not+0.38", "mesh", dict(head=(-0.06, 0, 0)), 0.24), ("m:not+0.1", "shad", dict(proud=0.8), 0.5), ("m:not+0.1", "abed", dict(proud=0.8), 0.5),
        # seven times hotter
        *place("m:hotter-0.45", TRIO, s=0.0, proud=0.0, arms="down", head=(0, 0, 0)), *[("m:hotter-0.15", n, dict(sz=1.55), 1.3) for n in ("fback", "ffront", "ftop")], *[("m:hotter-0.45", n, dict(s=1.0, x=x, y=-0.30, face=f, arms="down"), 0.04) for n, x, f in (("g1", -1.28, 0.7), ("g2", 1.28, -0.7))], *[("m:hotter+0.5", n, dict(armL=(-1.9, 0.3), armR=(-1.9, 0.3), lean=0.12), 0.4) for n in ("g1", "g2")],
        *[("m:went-0.35", n, dict(x=x, y=-1.05, s=0.92, face=PI, arms="down"), 0.04) for n, x in zip(TRIO, (-0.50, 0.0, 0.50))], *[("m:went-0.30", n, dict(x=x, y=0.72, s=0.74), 2.0) for n, x in zip(TRIO, (-0.44, 0.0, 0.44))],
        # he jumps to his feet
        *place("b7-0.05", ("g1", "g2"), s=0.0, lean=0.0), *place("b7-0.05", TRIO, s=0.0), *kiln("b7-0.05", False), ("b7-0.05", "throne", dict(vis=1.0, x=0.0, y=0.30), 0.04), ("b7-0.05", "king", dict(s=1.0, x=0.0, y=0.42, z=0.18, face=0.0, kneel=1.0, arms="hold", head=(0.05, 0, 0)), 0.04), ("b7-0.05", "crown", dict(z=0.76), 0.04), ("m:jumped", "crown", dict(z=1.185), 0.28),
        ("m:jumped-0.2", "king", dict(head=(-0.15, 0, 0.0)), 0.2), ("m:jumped", "king", dict(kneel=0.0, y=-0.22, z=0.24, arms=(-2.0, 0.7)), 0.28), ("m:jumped+0.28", "king", dict(z=0.10), 0.18), ("m:didnt-0.1", "king", dict(armR=(-1.55, 0.25), armL="down", head=(0, 0, 0.3)), 0.35), *[(f"m:didnt+{0.45 + 0.30 * i:.2f}", "king", dict(armR=(-1.75 if i % 2 == 0 else -1.40, 0.25), head=(0, 0, 0.3 - 0.2 * i)), 0.2) for i in range(4)],
        # four of them, out for a walk
        *place("m:i4-0.12", ("king",), s=0.0, z=0.0), ("m:i4-0.12", "throne", dict(vis=0.0), 0.04), *kiln("m:i4-0.12", True, 1.0), *inside("m:i4-0.12", TRIO + ("fourth",), -0.66, 0.44, 1.18), *place("m:i4-0.12", TRIO + ("fourth",), joy=1.0), ("m:i4-0.12", "glow4", dict(s=1.0, lit=1.0), 0.04),
        *tour("shad", "m:i4", -0.66, 1.22, 0.07, 0.0), *tour("mesh", "m:i4+0.1", -0.22, 1.24, 0.07, 1.5), *tour("abed", "m:i4+0.05", 0.22, 1.22, 0.07, 3.1), *tour("fourth", "m:i4+0.15", 0.66, 1.24, 0.06, 4.4),
        ("m:walking", "shad", dict(armR=(-1.9, 0.12)), 0.4), ("m:walking+0.4", "abed", dict(arms="up"), 0.4), ("m:walking+0.6", "fourth", dict(armL=(-1.9, 0.10)), 0.5), ("m:walking+0.3", "mesh", dict(armL=(-2.0, 0.12), armR="down"), 0.4),
        # come out
        ("b8-0.05", "king", dict(s=1.0, x=-0.98, y=-0.62, face=PI - 0.55, arms="down", kneel=0.0), 0.04), ("b8-0.05", "fourth", dict(s=0.0), 0.04), ("b8-0.05", "glow4", dict(s=0.02, lit=0.0), 0.04), *inside("b8-0.05", TRIO, -0.44, 0.44, 1.15), *[(f"b8+{0.05 + 0.3 * k:.2f}", "king", dict(armR=(-1.6 if k % 2 == 0 else -1.0, 0.45)), 0.26) for k in range(6)],
        *[(f"m:out+{-0.5 + 0.12 * i:.2f}", n, dict(x=x, y=-0.62, s=0.96, joy=1.0), 1.7) for i, (n, x) in enumerate(zip(("mesh", "shad", "abed"), (0.18, -0.36, 0.72)))], ("m:out+0.9", "king", dict(x=-1.18, arms=(-1.9, 0.6)), 0.4), ("m:out+1.1", "abed", dict(arms="up"), 0.35),
        ("m:hair-0.12", "king", dict(x=-0.62, y=-0.62, s=1.0, face=PI2 - 0.35, armR=(-1.80, 0.10), armL="down", head=(0.10, 0, 0.1)), 0.04), ("m:hair-0.12", "shad", dict(x=0.02, y=-0.62, s=0.96, face=-0.35, arms="down", head=(0.12, 0, -0.2)), 0.04), ("m:hair-0.12", "mesh", dict(x=0.62, y=-0.42, s=0.96, face=-0.3, arms="down"), 0.04), ("m:hair-0.12", "abed", dict(s=0.0, arms="down"), 0.04), ("m:hair+0.5", "king", dict(armR=(-2.05, 0.15)), 0.3), ("m:hair+1.1", "king", dict(armR=(-1.7, 0.1)), 0.3),
        ("m:smell-0.3", "king", dict(armR="down", lean=-0.30, head=(0.05, 0, 0)), 0.4), ("m:smell+0.3", "king", dict(lean=-0.40), 0.2), ("m:smell+0.55", "king", dict(lean=-0.28), 0.2), ("m:smell+0.8", "king", dict(lean=-0.40), 0.2), ("m:smoke+0.1", "king", dict(lean=0.0, face=0.05, arms="open", head=(-0.05, 0, 0), joy=0.8), 0.35), ("m:smoke+0.1", "shad", dict(head=(-0.08, 0, 0), face=0.0), 0.3),
        # no other god
        ("b9-0.05", "king", dict(x=0.0, y=-0.75, face=0.0, arms="down", joy=0.5), 0.04), *[("b9-0.05", n, dict(x=x, y=y, s=0.96, face=0.0, arms="down", joy=1.0, head=(0, 0, 0)), 0.04) for n, x, y in zip(TRIO, (-0.78, 0.0, 0.78), (0.05, 0.25, 0.05))], ("b9", "sky", dict(s=1.0, lit=1.0), 0.8), ("m:no-0.3", "king", dict(arms=(-2.6, 0.45), head=(-0.42, 0, 0)), 0.6), *[("m:no+0.5", n, dict(armL=(-2.5, 0.35), armR=(-2.5, 0.35), head=(-0.3, 0, 0)), 0.5) for n in TRIO],
        # will you stay standing?
        *place("b10-0.05", ("king",) + TRIO, s=0.0), ("b10-0.05", "sky", dict(s=0.02, lit=0.0), 0.04), *kiln("b10-0.05", False), *crowd("b10-0.05", y=-0.35, **UPR), ("b10-0.05", "pip", dict(s=0.95), 0.04), *bow("m:when", 0.06, 0.6), ("m:stay-0.2", "pip", dict(look=1.0), 0.4), ("m:stay+0.9", "pip", dict(face=0.15), 0.6),
    ],
    shots=[
        ("b1", [("0", (-0.10, 0.6, 0.80)), ("m:counted", (-0.10, 0.6, 0.80)), ("m:four", (0.10, 0.6, 0.80))], -90, 5, 5.3, 45, 0.10),
        ("m:gold+0.75", [("b1", (0.15, 1.6, 1.05)), ("m:gold+0.3", (0.10, 1.9, 2.55))], -92, -5, 5.7, 45, 0.04),
        ("m:music-0.45", (0.72, 0.4, 1.00), -84, 2, 2.6, 48, 0.05),
        ("m:bows-0.75", (0.0, -0.2, 0.82), -90, 4, 3.6, 46, 0.06),
        ("b2-0.05", (0.0, -0.55, 0.94), -90, 1, 3.1, 48, 0.05),
        ("m:bowed-0.45", (0.0, -0.2, 0.80), -90, 10, 4.9, 46, 0.05),
        ("m:except-0.95", (0.0, 0.2, 0.42), -90, 24, 6.0, 45, 0.06),
        ("b3", (0.0, 0.2, 0.86), -90, 7, 4.2, 46, 0.14),
        ("m:god-0.45", [("m:shad", (-0.60, 0.25, 1.00)), ("m:mesh-0.25", (-0.60, 0.25, 1.00)), ("m:mesh+0.1", (0.0, 0.25, 1.00)), ("m:abed-0.25", (0.0, 0.25, 1.00)), ("m:abed+0.1", (0.60, 0.25, 1.00))], -90, 4, 2.3, 50, 0.0),
        ("b4-0.08", (0.0, 0.25, 1.05), -90, 2, 4.3, 45, 0.06),
        ("m:throw-0.4", (0.0, -0.7, 0.96), -90, -2, 2.5, 47, 0.10),
        ("m:save5-0.55", (0.10, -0.2, 1.00), -96, 2, 3.9, 45, 0.05),
        ("b5-0.12", (0.05, -0.1, 0.92), -90, 4, 4.0, 46, 0.05),
        ("m:hotter-0.45", (0.0, -0.4, 0.86), -90, -4, 4.1, 46, 0.22),
        ("m:went-0.35", (0.0, 0.6, 1.30), -90, 1, 6.6, 45, 0.10),
        ("b7-0.05", (0.0, 0.5, 0.95), -90, 4, 5.4, 45, 0.16),
        ("m:didnt-0.15", (0.0, 0.1, 0.86), -88, 3, 3.6, 46, 0.06),
        ("m:i4-0.12", (0.0, 0.0, 1.10), -92, 2, 2.6, 47, 0.06),
        ("b8-0.05", (0.0, 1.0, 0.72), -90, 3, 4.6, 46, 0.12),
        ("m:hair-0.12", (-0.20, 0.0, 0.84), -90, 5, 5.0, 45, 0.06),
        ("b9-0.05", (-0.24, -0.6, 0.98), -90, 3, 3.5, 47, 0.06),
        ("b10-0.05", (0.0, -0.2, 1.20), -90, 0, 4.6, 45, 0.06),
        (None, (0.0, -0.5, 0.86), -90, 14, 5.0, 45, 0.08),
    ],
    sfx=[("m:four", "ding.wav", 0.14), ("m:gold", "sparkle.wav", 0.10), ("m:music-0.35", "shofar_short.wav", 0.12), ("m:played-0.15", "shofar_short.wav", 0.12), ("m:hotter-0.1", "fire_roar.wav", 0.40), ("m:went+0.9", "puff.wav", 0.10), ("m:jumped", "boing.wav", 0.06), ("m:i4", "sparkle.wav", 0.10), ("m:smoke+0.15", "ding.wav", 0.08), ("m:no", "sparkle.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)
