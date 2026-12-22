"""Little Lamb Stories EP23: the ten lamps (Matthew 25:1-13). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi
OFF, ON = dict(vis=0.0), dict(vis=1.0)


def everyone(t, who, dur=0.04, **ch):
    return [(t, n, dict(ch), dur) for n in who]


READY, UNREADY = tuple(f"g{i}" for i in range(1, 6)), tuple(f"u{i}" for i in range(1, 6))
FRONT = ("g1", "g2", "g3", "g4", "u1", "u2", "u3", "u4")
ALL = ("g1", "g2", "g3", "g4", "g5", "u1", "u2", "u3", "u4", "u5")
HOLD, LOW = (-0.95, 0.02), (-0.42, 0.04)      # LOW: the back row, so that no lamp touches the girl in front
# the five who are ready wear blues and greens, the other five pinks and reds, so you can always tell them apart
GIRLS = [(f"g{i + 1}", p, *xyf, r, c) for i, (p, xyf, r, c) in enumerate([
    ("woman1", (-0.28, 0.05, 0.05), (0.34, 0.52, 0.62), (0.92, 0.88, 0.76)), ("woman2", (-0.82, 0.00, 0.15), (0.42, 0.60, 0.50), (0.93, 0.89, 0.78)), ("woman3", (-0.55, 0.80, 0.05), (0.42, 0.46, 0.70), (0.90, 0.86, 0.78)),
    ("woman2", (-1.14, 0.78, 0.15), (0.32, 0.56, 0.56), (0.94, 0.90, 0.80)), ("woman1", (-0.25, 1.24, 0.0), (0.52, 0.62, 0.72), (0.90, 0.88, 0.80))])]
GIRLS += [(f"u{i + 1}", p, *xyf, r, c) for i, (p, xyf, r, c) in enumerate([
    ("woman3", (0.30, 0.03, -0.05), (0.80, 0.42, 0.40), (0.95, 0.84, 0.70)), ("woman1", (0.84, 0.00, -0.15), (0.88, 0.58, 0.42), (0.95, 0.86, 0.72)), ("woman2", (0.56, 0.80, -0.05), (0.76, 0.40, 0.52), (0.94, 0.84, 0.76)),
    ("woman3", (1.14, 0.77, -0.15), (0.86, 0.50, 0.50), (0.95, 0.88, 0.74)), ("woman1", (0.27, 1.26, 0.0), (0.82, 0.48, 0.34), (0.94, 0.84, 0.70))])]
HOME = {g[0]: (g[2], g[3], g[4]) for g in GIRLS}
SEATS = {"g1": (-0.45, -0.05, 0.25), "g2": (-1.00, -0.02, 0.35), "g3": (-0.72, 0.52, 0.2), "g4": (-1.28, 0.56, 0.35), "g5": (-0.74, 1.10, 0.15), "u1": (0.45, -0.05, -0.25), "u2": (1.00, -0.02, -0.35), "u3": (0.72, 0.52, -0.2), "u4": (1.28, 0.56, -0.35), "u5": (0.74, 1.10, -0.15)}
DOOR = {"u1": (0.0, 1.20, PI), "u2": (-0.48, 1.02, PI - 0.5), "u3": (0.50, 1.00, PI + 0.5), "u4": (-0.28, 0.48, PI - 0.25), "u5": (0.32, 0.45, PI + 0.25)}


def put(t, spots, **ch):
    return [(t, n, dict(x=x, y=y, z=0.0, face=f, **ch), 0.04) for n, (x, y, f) in spots.items()]


def lights(t, who, s):
    return [(t, "fl_" + n, dict(s=s, lit=1.0, vis=1.0), 0.04) for n in who]


def hop(t, who, gap, base):
    return [(f"{t}+{gap * i + 0.5 * k:.2f}", n, dict(z=0.05 if k % 2 == 0 else 0.0, joy=0.9), 0.24) for i, n in enumerate(who) for k in range(2)]


def raise_(t, who, gap, arm, **ch):
    return [(f"{t}+{gap * i:.2f}", n, dict(ch, **({"armR": arm} if arm else {})), 0.45) for i, n in enumerate(who)]


def outside(t, z=0):
    """The five who came too late, in the dark before the shut door."""
    if z < 0:            # they come running up instead
        return [(t, n, dict(x=x + 1.7, y=y - 0.75, z=0.0, face=PI + 0.75, armR=HOLD, armL="down", sad=1.0, joy=0.0, lean=0.1, head=(0, 0, 0)), 0.04) for n, (x, y, f) in DOOR.items()] + lights(t, UNREADY, 0.01)
    return put(t, DOOR, s=0.86, armR=HOLD, armL="down", sad=1.0, joy=0.0) + [(t, "fl_" + n, dict(s=0.01, lit=0.0), 0.04) for n in UNREADY]


def late(t):
    return [(f"{t}+{0.06 * i:.2f}", n, dict(x=x, y=y), 0.95) for i, (n, (x, y, f)) in enumerate(DOOR.items())] + [(f"{t}+{0.06 * i + 0.8:.2f}", n, dict(face=f), 0.25) for i, (n, (x, y, f)) in enumerate(DOOR.items())]


def knock(t, n):
    return [(f"{t}+{0.22 * i:.2f}", "u1", dict(armL=(-1.75 if i % 2 == 0 else -1.35, 0.05)), 0.18) for i in range(2 * n)]


def lineup(t):
    return put(t, HOME, s=0.86, armR=HOLD, armL="down", sad=0.0, joy=0.6, lean=0.0, head=(0, 0, 0)) + [(t, n, dict(armR=LOW), 0.04) for n in ("g5", "u5")]


def seats(t):
    return put(t, SEATS, kneel=0.75, armR=(-0.85, 0.02), armL=(-0.35, 0.10), head=(0, 0, 0))


def closeup(t):
    """The five fading lamps, all in one row."""
    q = {"u1": (0.35, -0.20, -0.1), "u2": (0.80, -0.16, -0.3), "u3": (-0.10, -0.12, 0.1), "u4": (0.10, 0.38, 0.0), "u5": (0.62, 0.38, -0.1), "g1": (-0.95, 0.20, 0.3), "g2": (-1.35, 0.0, 0.35), "g3": (-0.60, 0.72, 0.2), "g4": (-1.35, 0.90, 0.3), "g5": (1.45, 0.62, -0.3)}
    return put(t, q, kneel=0.0, armR=(-1.05, -0.02), armL="down")


def flicker(t):
    return [(f"{t}+{0.16 * i + 0.05 * k:.2f}", "fl_" + n, dict(s=(0.75 if i % 2 else 0.42) * (1 - i / 14) + 0.10), 0.14) for k, n in enumerate(UNREADY) for i in range(12)] + [(f"m:out+{0.45 + 0.05 * k:.2f}", "fl_" + n, dict(s=0.22), 0.3) for k, n in enumerate(UNREADY)]


def facing(t):
    """The ready on the left, the others begging on the right."""
    q = {"g1": (-0.36, -0.12, PI2 - 0.55), "g2": (-1.00, -0.02, PI2 - 0.60), "g3": (-0.60, 0.48, PI2 - 0.6), "g4": (-1.26, 0.60, PI2 - 0.6), "g5": (-0.32, 1.14, PI2 - 0.7), "u1": (0.40, -0.12, -PI2 + 0.55), "u2": (1.02, -0.04, -PI2 + 0.55), "u3": (0.64, 0.46, -PI2 + 0.6), "u4": (1.28, 0.58, -PI2 + 0.6), "u5": (0.42, 1.16, -PI2 + 0.7)}
    return put(t, q, kneel=0.0, armR=HOLD, armL="down", lean=0.0, head=(0, 0, 0))


def shake(t, who, n):
    return [(f"{t}+{0.24 * i + 0.05 * k:.2f}", w, dict(head=(0, 0, 0.32 if i % 2 else -0.32) if i < n - 1 else (0, 0, 0)), 0.24) for k, w in enumerate(who) for i in range(n)]


def rows(t):
    """The five ready girls line the way to the door."""
    q = {"g1": (0.45, 0.02, -PI2 + 0.35), "g2": (0.95, 0.10, -PI2 + 0.35), "g3": (0.50, 0.62, -PI2 + 0.4), "g4": (1.02, 0.68, -PI2 + 0.4), "g5": (1.42, 0.35, -PI2 + 0.4)}
    return put(t, q, armR=HOLD, armL="down", joy=1.0, sad=0.0, lean=0.0, head=(0, 0, 0))


def walkin(t):
    """Two by two behind the groom, through the door."""
    q = {"g1": (0.0, -0.32), "g2": (0.0, -0.94), "g3": (0.0, -1.56), "g4": (-0.75, -0.35), "g5": (0.78, -0.35)}
    o = [(t, n, dict(x=x, y=y, face=PI, armR=(-1.5, 0.10), joy=1.0), 0.04) for n, (x, y) in q.items()]
    for n, d, y, x, f in (("g1", 2.0, 2.72, -0.85, 0.5), ("g2", 2.2, 2.62, 0.88, -0.5), ("g3", 2.5, 2.75, 0.0, 0.0)):
        o += [(f"{t}+0.05", n, dict(y=y), d), (f"{t}+{d + 0.02:.2f}", n, dict(x=x, face=f, armR=(-0.6, 0.02)), 0.45)]
        o += [(f"{t}+{d + 0.5:.2f}", n, dict(s=0.0), 0.04)] if x else []         # out of sight inside: make room for the next
    return o + [(f"{t}+1.15", "g4", dict(x=0.0, y=0.72), 0.95), (f"{t}+2.1", "g4", dict(y=2.12), 0.75), (f"{t}+2.85", "g4", dict(x=0.80, armR=(-0.6, 0.02)), 0.33), (f"{t}+3.19", "g4", dict(s=0.0), 0.04), (f"{t}+1.5", "g5", dict(x=0.03, y=0.36), 0.95), (f"{t}+2.45", "g5", dict(y=2.12), 0.75), (f"{t}+3.2", "g5", dict(x=0.80, armR=(-0.6, 0.02)), 0.33)]


EP = dict(
    slug="lamps", title="AT MIDNIGHT, A SHOUT", ref="Matthew 25",
    verse=["\u201cWatch therefore,", "for ye know neither the day", "nor the hour.\u201d"],
    verse_ref="MATTHEW 25:13 (KJV)",
    vo=dict(
        text=("Ten girls waited for a wedding. Only five got in.\n"
              "They were bridesmaids, and they had one job: to light the way with their lamps when the groom arrived.\n"
              "Five of them brought extra oil. Five of them didn't.\n"
              "But the groom was late. They waited... and waited... until every one of them fell asleep.\n"
              "Then, at midnight, somebody shouted. \"He's coming! Go out and meet him!\"\n"
              "They all jumped up. But five of the lamps were going out.\n"
              "\"Give us some of your oil!\" they begged. \"There isn't enough for all of us,\" the others said. \"Run and buy some!\"\n"
              "And while they were gone... he came. The five who were ready walked in with him, to the wedding. And the door was shut.\n"
              "Jesus told this story because nobody knows the day or the hour. \"So stay awake,\" he said. Be ready.\n"
              "If he came tonight... would your lamp be burning?"),
        beats=["Ten girls", "They were", "Five of them brought", "But the groom", "Then, at", "They all", "\"Give us", "And while", "Jesus told", "If he came"],
        marks={"ten": "Ten girls", "five": "Only five", "job": "one job", "light": "light the way", "groom": "groom arrived", "extra": "extra oil", "didnt": "didn't.", "late": "was late", "waited": "They waited", "waited2": "and waited", "asleep": "fell asleep", "midnight": "midnight", "coming": "He's coming", "meet": "meet him", "jumped": "jumped up", "out": "going out", "give": "Give us", "enough": "isn't enough", "buy": "Run and buy", "gone": "were gone", "came": "he came. The", "ready": "who were ready", "in": "walked in", "shut": "was shut", "nobody": "nobody knows", "awake": "stay awake", "ready2": "Be ready", "burning": "be burning"}),
    music=dict(sad="b3", resolve="b7"),
    endcard_at="b9-0.2",
    mood=[("0", "night", 0.04), ("b1-0.02", "dusk", 0.04), ("m:waited-0.6", "night", 5.0), ("b8", "dusk", 0.04), ("b9-0.1", "night", 0.04)],
    set=dict(road=False, hills=7, stones=9, trees=[(-2.7, 2.9, 1.0), (2.75, 2.7, 1.1)], sun=(1.5, 4.3, 3.35), clouds=[(-2.6, 4.0, 4.4, 0.8)], clear=[(-2.6, 2.6, -0.9, 3.4)]),
    cast=dict(
        **{n: dict(preset=p, x=x, y=y, face=f, s=0.86, robe=r, cloth=c, armR=HOLD, armL="down") for n, p, x, y, f, r, c in GIRLS},
        groom=dict(preset="man1", robe=(0.95, 0.91, 0.82), cloth=(0.70, 0.18, 0.16), sash="gold", x=-3.4, y=0.30, face=PI2 - 0.4, s=0.0, joy=0.8), fr1=dict(preset="man2", x=-3.9, y=0.55, face=PI2 - 0.4, s=0.0, joy=0.6), fr2=dict(preset="man3", x=-3.9, y=0.0, face=PI2 - 0.4, s=0.0, joy=0.6),
        crier=dict(preset="boy", robe=(0.50, 0.58, 0.70), x=-0.95, y=0.05, face=0.3, s=0.0),
        jesus=dict(preset="jesus", x=0.0, y=0.62, face=0.0, s=0.0),
        l1=dict(preset="woman2", x=-0.92, y=0.42, face=PI2 - 0.45, s=0.0), l2=dict(preset="man3", x=0.95, y=0.45, face=-PI2 + 0.45, s=0.0), l3=dict(preset="boy", x=0.66, y=-0.10, face=-PI2 - 0.25, kneel=0.5, s=0.0), l4=dict(preset="girl", x=-0.62, y=-0.12, face=PI2 + 0.25, kneel=0.5, s=0.0),
        pip=dict(kind="pip", x=0.25, y=-0.95, face=-0.4, s=0.0),
    ),
    props=dict(
        house=dict(kind="wedhouse", x=0.0, y=1.55), door=dict(kind="doorleaf", x=-0.34, y=1.55, z=0.016, rz=1.45),
        **{f"lamp_{n}": dict(kind="oillamp", hold=f"{n}.R", x=0.0, y=-0.03, z=0.035) for n in ALL}, **{f"fl_{n}": dict(kind="flame", hold=f"{n}.R", x=0.0, y=-0.12, z=0.058, args=dict(power=2.2)) for n in ALL}, **{f"oil_{n}": dict(kind="flask", hold=f"{n}.L", x=0.0, y=-0.01, z=0.0) for n in READY},
        t1=dict(kind="torch", hold="fr1.R", x=0.0, y=-0.02, vis=0.0), t2=dict(kind="torch", hold="fr2.L", x=0.0, y=-0.02, vis=0.0), t3=dict(kind="torch", hold="crier.R", x=0.0, y=-0.02, vis=0.0), wr=dict(kind="wreath", hold="groom.robe", x=0.0, y=0.02, z=1.115, vis=0.0),
        jl=dict(kind="oillamp", hold="jesus.R", x=0.0, y=-0.03, z=0.035, vis=0.0), jf=dict(kind="flame", hold="jesus.R", x=0.0, y=-0.12, z=0.058, vis=0.0, args=dict(power=5.0)),
        pl=dict(kind="oillamp", x=-0.10, y=-1.18, z=0.035, s=1.7, vis=0.0), pf=dict(kind="flame", x=-0.10, y=-1.33, z=0.075, s=1.7, vis=0.0, args=dict(power=5.0)),
    ),
    keys=[
        # the hook: ten lamps, and then a shut door
        *[("0", n, dict(armR=LOW), 0.04) for n in ("g5", "u5")], *hop("0.25", ALL, 0.05, 0.0), *everyone("m:five-0.12", READY + UNREADY, s=0.0), *everyone("m:five-0.12", ("door",), rz=0.0), *everyone("m:five-0.12", ("house",), lit=0.0), *outside("m:five-0.12"), *knock("m:five+0.1", 3),
        # ten bridesmaids and their one job
        *lineup("b1"), *everyone("b1", ("door",), rz=1.45), *everyone("b1", ("house",), lit=1.0), *lights("b1", ALL, 1.0), *hop("b1+0.3", ALL, 0.06, 0.05), *raise_("m:light-0.3", FRONT, 0.07, (-1.9, 0.25)), *raise_("m:groom+0.4", FRONT, 0.04, HOLD),
        # five brought oil, and five did not
        *[(f"m:extra-0.3+{0.10 * i:.2f}", n, dict(armL=(-1.75, 0.25), joy=1.0), 0.4) for i, n in enumerate(READY)], *[(f"m:didnt-0.9+{0.08 * i:.2f}", n, dict(armL=(-0.7, 0.85), head=(0, 0.18, 0)), 0.35) for i, n in enumerate(UNREADY)], *[(f"m:didnt+0.15+{0.08 * i:.2f}", n, dict(head=(0, -0.18, 0)), 0.35) for i, n in enumerate(UNREADY)],
        # the groom is late
        *seats("b3"), *everyone("b3", ALL, joy=0.0, sad=0.0), *[(f"m:late+{0.10 * i:.2f}", n, dict(head=(0, 0, -0.6)), 0.5) for i, n in enumerate(ALL)], *[(f"m:waited+{0.13 * i:.2f}", n, dict(head=(0.05, 0, 0.35)), 0.6) for i, n in enumerate(ALL)], *[(f"m:waited2-0.3+{0.30 * i:.2f}", n, dict(eyes=1.0, head=(0.34, 0.12 if i % 2 else -0.12, 0.15), lean=0.12), 0.9) for i, n in enumerate(("u2", "g1", "u4", "g3", "u1", "g5", "u3", "g2", "u5", "g4"))],
        *[(f"m:waited2+{0.10 * i:.2f}", "fl_" + n, dict(s=0.62), 2.0) for i, n in enumerate(UNREADY)],
        # at midnight
        ("m:midnight-0.2", "crier", dict(s=0.95, x=-1.70, y=-0.78, face=PI2 - 0.2, armR=(-1.3, 0.2)), 0.04), ("m:midnight-0.2", "t3", ON, 0.04), ("m:midnight-0.15", "crier", dict(x=0.0, y=-0.66), 1.4), ("m:midnight+1.35", "crier", dict(face=0.35, arms="up"), 0.35), *[(f"m:coming-0.1+{0.22 * i:.2f}", "crier", dict(z=0.07 if i % 2 == 0 else 0.0, joy=1.0), 0.22) for i in range(12)],
        # they all jump up, but five lamps are going out
        ("b5", "crier", dict(s=0.0), 0.04), ("b5", "t3", OFF, 0.04), *[(f"b5+{0.08 + 0.05 * i:.2f}", n, dict(eyes=0.0, head=(0, 0, 0), lean=0.0), 0.2) for i, n in enumerate(ALL)], *[(f"m:jumped-0.25+{0.05 * i:.2f}", n, dict(kneel=0.0, z=0.09), 0.22) for i, n in enumerate(ALL)], *[(f"m:jumped-0.03+{0.05 * i:.2f}", n, dict(z=0.0), 0.2) for i, n in enumerate(ALL)],
        *closeup("m:out-1.75"), *flicker("m:out-1.6"), *[(f"m:out-0.5+{0.06 * i:.2f}", n, dict(head=(0.3, 0, 0), sad=0.7), 0.4) for i, n in enumerate(UNREADY)],
        # give us some of your oil
        *facing("b6"), *[(f"m:give-0.1+{0.08 * i:.2f}", n, dict(armL=(-1.05, 0.05), lean=0.10), 0.35) for i, n in enumerate(UNREADY)], *shake("m:enough-0.5", READY, 5), *raise_("m:buy-0.35", ("g1", "g2"), 0.1, None, armL=(-1.35, 0.55)), *[(f"m:buy+{0.35 + 0.09 * i:.2f}", n, dict(face=PI2 - 0.2, armL="down", lean=0.12, head=(0, 0, 0)), 0.3) for i, n in enumerate(UNREADY)], *[(f"m:buy+{0.6 + 0.10 * i:.2f}", n, dict(x=3.6 + 0.3 * i), 2.6) for i, n in enumerate(UNREADY)],
        # and he comes
        *everyone("b7", UNREADY, s=0.0), *rows("b7"), *everyone("b7", ("groom", "fr1", "fr2"), s=0.96), *everyone("b7", ("t1", "t2", "wr"), vis=1.0), ("b7", "fr1", dict(armR=(-1.2, 0.15)), 0.04), ("b7", "fr2", dict(armL=(-1.2, 0.15)), 0.04), ("b7", "groom", dict(x=-2.0, y=0.10), 0.04), ("b7", "fr1", dict(x=-2.55, y=0.45), 0.04), ("b7", "fr2", dict(x=-2.65, y=-0.25), 0.04),
        ("b7+0.1", "groom", dict(x=-0.30), 2.6), ("b7+0.1", "fr1", dict(x=-0.95), 2.6), ("b7+0.1", "fr2", dict(x=-0.95), 2.7), ("m:came+0.6", "groom", dict(face=0.0, arms="open", joy=1.0), 0.5), *raise_("m:came+0.1", READY, 0.08, (-1.9, 0.25)),
        # they walk in together
        *everyone("m:in-0.75", ("fr1", "fr2"), s=0.0), *everyone("m:in-0.75", ("t1", "t2"), vis=0.0), ("m:in-0.75", "groom", dict(x=0.0, y=0.35, face=PI, arms="down"), 0.04), ("m:in-0.7", "groom", dict(y=2.35), 1.5), ("m:in+0.75", "groom", dict(x=0.75, y=2.45, face=PI2), 0.55), ("m:in+1.32", "groom", dict(s=0.0), 0.04), *walkin("m:in-0.75"),
        ("m:shut-0.35", "door", dict(rz=0.0), 0.5), ("m:shut+0.10", "house", dict(lit=0.12), 0.1), *everyone("m:shut+0.16", READY + ("groom",), s=0.0), *everyone("m:shut+0.2", UNREADY, s=0.86), *outside("m:shut+0.2", z=-1), *late("m:shut+0.25"),
        # who told this story
        *everyone("b8", UNREADY, s=0.0), *everyone("b8", ("house", "door"), vis=0.0), *everyone("b8", ("jesus", "l1", "l2", "l3", "l4"), s=1.0), *everyone("b8", ("jl", "jf"), vis=1.0), ("b8", "jesus", dict(armR=(-0.95, 0.05), armL="open"), 0.04), ("m:nobody-0.3", "jesus", dict(armL=(-1.6, 0.6), head=(-0.1, 0, 0)), 0.5), ("m:awake-0.3", "jesus", dict(armL="down", armR=(-1.55, 0.30), joy=0.5, head=(0, 0, 0)), 0.5), ("m:awake", "l3", dict(joy=1.0), 0.4), ("m:ready2-0.35", "jesus", dict(armR=(-1.05, 0.05), head=(0.2, 0, 0)), 0.5),
        # and yours?
        *everyone("b9-0.1", ("jesus", "l1", "l2", "l3", "l4"), s=0.0), *everyone("b9-0.1", ("jl", "jf"), vis=0.0), *everyone("b9-0.1", ("house", "door"), vis=1.0), ("b9-0.1", "house", dict(lit=1.0), 0.04), ("b9-0.1", "door", dict(rz=1.45), 0.04), *everyone("b9-0.1", ("pl", "pf"), vis=1.0), ("b9-0.1", "pip", dict(s=0.62), 0.04), ("b9+0.5", "pip", dict(look=1.0, face=-0.2), 0.8),
    ],
    shots=[
        ("m:five-0.12", (0.0, 0.5, 0.72), -90, 9, 5.3, 45, 0.08),
        ("b1", (0.0, 0.9, 0.72), -90, 8, 4.7, 45, 0.06),
        ("m:light-0.45", (0.0, 0.5, 0.68), -90, 8, 5.2, 45, 0.06),
        ("b2", (-0.55, 0.0, 0.70), -90, 6, 3.0, 48, 0.06),
        ("m:didnt-1.0", (-0.72, 0.0, 0.62), -90, 6, 3.3, 47, 0.05),
        ("b3", (0.72, 0.0, 0.62), -90, 6, 3.3, 47, 0.05),
        ("m:waited2-0.4", (0.0, 0.5, 0.60), -90, 10, 5.3, 45, 0.05),
        ("m:asleep-0.5", (-0.60, 0.2, 0.46), -90, 8, 3.2, 47, 0.06),
        ("b4", (0.0, 0.6, 0.66), -90, 9, 5.2, 45, 0.08),
        ("m:coming-0.25", (-0.05, 0.3, 0.60), -90, 8, 5.0, 45, 0.05),
        ("b5", (0.0, 0.0, 0.62), -90, 7, 3.9, 46, 0.08),
        ("m:out-1.75", (0.0, 0.5, 0.60), -90, 9, 5.2, 45, 0.05),
        ("b6", (0.35, -0.2, 0.62), -90, 10, 2.8, 48, 0.08),
        ("m:enough-0.55", (0.08, -0.1, 0.66), -90, 6, 3.9, 46, 0.05),
        ("m:buy-0.4", (-0.42, -0.1, 0.70), -90, 6, 3.3, 47, 0.05),
        ("b7", (0.40, 0.0, 0.66), -90, 7, 4.9, 45, 0.05),
        ("m:in-0.75", (0.0, 0.5, 0.74), -90, 7, 5.2, 45, 0.06),
        ("m:shut-0.65", (0.0, 1.0, 0.80), -90, 12, 5.0, 45, 0.06),
        ("b8", (0.0, 1.0, 0.70), -90, 7, 4.2, 46, 0.10),
        ("m:awake-0.45", (0.0, 0.35, 0.74), -90, 6, 4.5, 46, 0.06),
        ("b9-0.1", (0.04, 0.3, 0.82), -90, 5, 2.9, 49, 0.10),
        (None, "@pip", -92, 6, 2.7, 58, 0.12),
    ],
    sfx=[("m:five+0.0", "clink.wav", 0.05), ("m:jumped-0.2", "boing.wav", 0.06), ("m:out-0.1", "puff.wav", 0.05), ("m:came-0.2", "sparkle.wav", 0.09), ("m:shut+0.08", "puff.wav", 0.13), ("m:ready2", "ding.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)
