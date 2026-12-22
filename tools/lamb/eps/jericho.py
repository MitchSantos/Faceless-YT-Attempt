"""Little Lamb Stories EP27: the walls of Jericho (Joshua 6; Hebrews 11:30). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi
CY = 0.35                                 # the middle of the city, seen from above
BIG = (0.0, 4.45, 3.0)                    # and when people stand in front of its wall: x, y, size
FALL = "m:down-0.35"
RX, RY = 1.07 * math.cos(math.radians(-52.6)), CY + 1.07 * math.sin(math.radians(-52.6))      # Rahab's house on the wall
ROW = [f"p{i}" for i in range(1, 8)]
CROWD = ("c1", "c2", "c3", "c4", "c5", "c6")
SPOTS = {"c1": (-1.02, 0.18), "c2": (-0.60, -0.30), "c3": (1.02, 0.14), "c4": (0.60, -0.34), "c5": (-1.45, -0.24), "c6": (1.45, -0.30)}


def place(t, names, **ch):
    return [(t, n, dict(ch), 0.04) for n in names]


def city(t, big=False, **ch):
    """Small, as the marchers see it from above, or huge, right behind somebody."""
    x, y, s = BIG if big else (0.0, CY, 1.0)
    return [(t, "city", dict(x=x, y=y, s=s, **ch), 0.04), (t, "parade", dict(vis=0.0 if big else 1.0), 0.04)]


def lap(t, a0, a1, dur):
    return [(t, "parade", dict(rz=a0), 0.04), (f"{t}+0.05", "parade", dict(rz=a1), dur)]


def watch(t, on=True, big=False):
    """Two bored watchmen on top of the wall, left of the gate."""
    x, y, s = BIG if big else (0.0, CY, 1.0)
    o = []
    for n, a in (("g1", -119.0), ("g2", -131.0)):
        o.append((t, n, dict(x=x + 1.075 * s * math.cos(math.radians(a)), y=y + 1.075 * s * math.sin(math.radians(a)), z=0.802 * s, s=0.27 * s if on else 0.0, face=math.radians(a + 90) * 0.6), 0.04))
    return o


def row(t, s=0.72):
    return [(t, n, dict(x=-1.11 + 0.37 * i, y=0.16 if i % 2 else -0.22, s=s, face=0.0, armR=(-0.9, -0.1), armL="down", head=(0, 0, 0), joy=0.0), 0.04) for i, n in enumerate(ROW)] + [(t, "h" + n[1:], dict(vis=1.0), 0.04) for n in ROW]


def blow(t, gap=0.09, dur=0.35):
    return [(f"{t}+{gap * i:.2f}", n, dict(armR=(-1.98, -0.42), head=(-0.16, 0, 0)), dur) for i, n in enumerate(ROW)]


def crowd(t, on=True):
    return [(t, n, dict(x=x, y=y, s=(0.62 if n in ("c4",) else 0.92) if on else 0.0, face=PI - 0.9 * x, arms="down", joy=0.0), 0.04) for n, (x, y) in SPOTS.items()]


def shout(t):
    o = []
    for i, n in enumerate(CROWD + ("joshua",)):
        o.append((f"{t}+{0.05 * i:.2f}", n, dict(arms=(-2.75, 0.32), joy=1.0, head=(-0.25, 0, 0)), 0.22))
        o += [(f"{t}+{0.05 * i + 0.25 * k:.2f}", n, dict(z=0.09 if k % 2 == 0 else 0.0), 0.25) for k in range(6)]
    return o


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def machinery(st, t):
    """The marchers' steps, the gate, the fall of the wall (stored by jcity.py) and its dust."""
    import bpy
    import jcity as J
    import numpy as np
    from mathutils import Matrix, Quaternion, Vector
    if not hasattr(st, "J"):
        q = np.load(J.BAKE)
        kids = st.family(st.A["city"]["root"])
        st.J = dict(L=q["loc"].astype(float), Q=q["quat"].astype(float), C=J.chunks(), obs=sorted((o for o in kids if "_chunk" in o.name), key=lambda o: o.name),
                    fig=[(o, o.location.copy(), o.rotation_euler.z) for o in st.family(st.A["parade"]["root"]) if "_fig" in o.name], puff=[o for o in st.family(st.A["dust"]["root"]) if "_puff" in o.name])
        for o in st.J["obs"]:
            o.rotation_mode = "QUATERNION"
    A = st.J
    f = (t - st.T(FALL)) * 24
    n = len(A["L"])
    gate = st.state["city"]["wave"]
    if st.state["city"]["proud"] > 0.5:                # a look back: the wall as it was
        f = -1.0
    for k, o in enumerate(A["obs"]):
        if f <= 0:
            o.location, o.rotation_quaternion = A["L"][0][k], (1, 0, 0, 0)
            if A["C"][k][0] == "door" and gate > 0:
                sd = A["C"][k][1]
                (hx, hy, _), _ = J.door_box(sd)
                M = Matrix.Translation((hx, hy, 0)) @ Matrix.Rotation(-sd * 1.45 * gate, 4, "Z") @ Matrix.Translation((-hx, -hy, 0)) @ Matrix.Translation(Vector(A["L"][0][k]))
                o.location, o.rotation_quaternion = M.to_translation(), M.to_quaternion()
        else:
            i = min(n - 1, int(f))
            j, u = min(n - 1, i + 1), min(1.0, f - int(f)) if f < n - 1 else 0.0
            o.location = A["L"][i][k] * (1 - u) + A["L"][j][k] * u
            o.rotation_quaternion = Quaternion(A["Q"][i][k]).slerp(Quaternion(A["Q"][j][k]), u)
    for o in A["puff"]:
        u = (t - st.T(FALL) - 0.45 - 0.5 * o["d"]) / 2.6
        if u <= 0 or u >= 1:
            o.scale, o.location = (1e-4,) * 3, (0, 0, -5)
        else:
            g = ease(u / 0.22) * (1 - ease((u - 0.30) / 0.70))
            r = o["r"] + 0.30 * ease(u / 0.6)
            o.location = (r * math.cos(o["a"]), r * math.sin(o["a"]), o["z"] + 0.30 * u)
            o.scale, o.rotation_euler.z = (max(1e-4, o["s"] * g),) * 3, 1.2 * u + 7 * o["a"]
    tr = st.tracks["parade"]
    keep = lambda v, tt: v    # noqa: E731
    v = min(1.0, abs(tr.at(t, keep)["rz"] - tr.at(max(0.0, t - 0.05), keep)["rz"]) / 0.05 / 0.25)
    v = v if v < 1 or abs(tr.at(t, keep)["rz"] - tr.at(max(0.0, t - 0.05), keep)["rz"]) < 0.4 else 0.0
    back = 1.33 if st.T("b8") <= t < st.T("b10") else 1.0        # they stand well back when it falls
    for o, p, rz in A["fig"]:
        a = 2 * math.pi * (1.7 * t + o["ph"])
        o.location = p * back + Vector((0, 0, 0.020 * abs(math.sin(a)) * v))
        o.rotation_euler = (0, 0.055 * math.sin(a) * v, rz)


EP = dict(
    slug="jericho", title="THE STRANGEST BATTLE PLAN", ref="Joshua 6",
    verse=["\u201cBy faith the walls of Jericho", "fell down, after they were", "compassed about seven days.\u201d"],
    verse_ref="HEBREWS 11:30 (KJV)",
    vo=dict(
        text=("It was the strangest battle plan ever. Walk. And don't say a word.\n"
              "The walls of Jericho were huge, and the gates were shut tight. Nobody could get in. Nobody could get out.\n"
              "But God told Joshua what to do. \"March around the city once a day, for six days. And carry seven trumpets.\"\n"
              "Day one. All the way around, without a word. And nothing happened.\n"
              "Day two. Nothing. Day three. Day four. Day five. Nothing.\n"
              "Day six. And not one stone had moved.\n"
              "On the seventh day, they got up at dawn. This time they went around once... twice... seven times.\n"
              "Then the trumpets blew. And Joshua said, \"Now... shout!\"\n"
              "And the walls... came down.\n"
              "But Rahab, who had helped them, was kept safe, with her whole family.\n"
              "For six days, it looked like nothing was working. So... what if they had stopped on day six?"),
        beats=["It was", "The walls of", "But God", "Day one", "Day two", "Day six. And", "On the seventh", "Then the", "And the walls", "But Rahab", "For six days"],
        marks={"walk": "Walk. And", "word": "say a word", "huge": "were huge", "shut": "shut tight", "in": "get in", "out": "get out", "joshua": "told Joshua", "march": "March around", "once": "once a day", "six": "for six days", "seven": "seven trumpets", "day1": "Day one", "sound": "without a word", "nothing1": "And nothing", "day2": "Day two", "nothing2": "Nothing. Day", "day3": "Day three", "day4": "Day four", "day5": "Day five", "nothing5": "Nothing.\nDay", "day6": "Day six. And", "stone": "not one stone", "moved": "had moved", "seventh": "the seventh", "dawn": "at dawn", "lap1": "around once", "lap2": "twice", "lap7": "seven times", "blew": "trumpets blew", "now": "Now...", "shout": "shout!", "down": "came down", "rahab": "Rahab", "safe": "kept safe", "family": "whole family", "looked": "looked like", "stopped": "stopped on"},
        ),
    music=dict(sad="b4", resolve="m:down"),
    endcard_at="m:stopped-0.55",
    each=machinery,
    mood=[("0", "story", 0.04), ("b2", "dusk", 0.04), ("m:march-0.3", "story", 0.04), ("m:nothing1-0.2", "story", 0.04), ("m:day2-0.1", "dusk", 0.04), ("m:day3-0.1", "story", 0.04), ("m:day4-0.1", "dusk", 0.04), ("m:day5-0.1", "story", 0.04), ("b5-0.1", "dusk", 0.04), ("b6-0.05", "firstlight", 0.04), ("m:lap2", "story", 3.0)],
    labels=[("b3", "m:nothing1-0.2", "DAY 1"), ("m:day2-0.1", "m:day3-0.1", "DAY 2"), ("m:day3-0.1", "m:day4-0.1", "DAY 3"), ("m:day4-0.1", "m:day5-0.1", "DAY 4"), ("m:day5-0.1", "b5-0.1", "DAY 5"), ("b5-0.1", "b6-0.05", "DAY 6"), ("m:seventh-0.1", "m:lap1-0.15", "DAY 7"), ("m:lap1-0.1", "m:lap2-0.1", "ONCE"), ("m:lap2-0.1", "m:lap7-0.15", "TWICE"), ("m:lap7-0.1", "b7-0.1", "SEVEN TIMES")],
    clip_ok=[("city", "*"), ("dust", "*"), ("parade", "*"), ("g1", "*"), ("g2", "*")],
    push=False,
    set=dict(road=False, hills=0, stones=0, trees=[], sun=(-1.9, 4.4, 3.5), clouds=[(-2.7, 4.1, 4.9, 0.9), (1.7, 4.1, 5.6, 0.8), (3.0, 4.1, 4.3, 0.7)],
             decor=[("palm", dict(at=(-3.35, 1.55, 0), s=1.0)), ("palm", dict(at=(3.25, 1.35, 0), s=0.9, rz=2.0)), ("palm", dict(at=(-3.0, 2.45, 0), s=1.15, rz=1.0)), ("palm", dict(at=(2.95, 2.55, 0), s=1.1, rz=3.0)), ("palm", dict(at=(-3.45, -0.35, 0), s=0.72, rz=4.0)), ("palm", dict(at=(3.40, -0.75, 0), s=0.75, rz=5.0))]),
    cast=dict(
        joshua=dict(preset="man1", robe=(0.24, 0.40, 0.38), cloth=(0.93, 0.89, 0.78), sash="gold", brows=True, x=0.0, y=-0.75, s=0.0),
        **{n: dict(preset="man2" if i % 2 else "man3", robe=(0.95, 0.93, 0.87), cloth=(0.96, 0.94, 0.88), sash=(0.22, 0.34, 0.62), beard=i % 2 == 0, s=0.0) for i, n in enumerate(ROW)},
        c1=dict(preset="man3", s=0.0), c2=dict(preset="woman2", s=0.0), c3=dict(preset="man2", s=0.0), c4=dict(preset="boy", h=0.85, s=0.0), c5=dict(preset="woman3", s=0.0), c6=dict(preset="man4", s=0.0),
        g1=dict(preset="soldier", s=0.0), g2=dict(preset="soldier", robe=(0.44, 0.34, 0.26), s=0.0),
        rahab=dict(preset="woman3", cloth=(0.80, 0.20, 0.16), s=0.0), father=dict(preset="elder", s=0.0), mother=dict(preset="woman1", s=0.0), kid=dict(preset="girl", s=0.0),
        pip=dict(kind="pip", x=0.10, y=-2.42, face=-0.35, s=0.0),
    ),
    props=dict(
        city=dict(kind="jericho", x=0.0, y=CY), dust=dict(kind="dust", x=0.0, y=CY), parade=dict(kind="parade", x=0.0, y=CY),
        **{f"h{i}": dict(kind="horn", hold=f"p{i}.R", x=0.0, y=-0.015, z=0.035, s=0.80, rx=0.30, rz=(0.75 if i % 2 else 0.20) * (1 if i >= 4 else -1), vis=0.0) for i in range(1, 8)}, hush=dict(kind="finger", hold="joshua.R", vis=0.0),
        light=dict(kind="glow", x=0.85, y=-0.35, z=1.95, s=0.02, vis=1.0, args=dict(power=52.0, r=0.40, count=60)),
    ),
    keys=[
        ("0", "light", dict(s=0.02, lit=0.0), 0.04),
        # the hook: they walk, and nobody says a word
        *city("0"), ("0", "parade", dict(rz=-0.35), 0.04), ("0.05", "parade", dict(rz=1.05), 4.4),
        *city("m:word-0.45", True), ("m:word-0.45", "joshua", dict(s=1.0, x=0.0, y=-0.55, face=0.0, armR=(-0.6, 0.0)), 0.04), ("m:word-0.45", "hush", dict(vis=1.0), 0.04), ("b1", "hush", dict(vis=0.0), 0.04), ("m:word-0.35", "joshua", dict(armR=(-2.10, -0.50), head=(0.10, 0, 0)), 0.4), ("m:word+0.5", "joshua", dict(head=(0.08, 0, 0.25)), 0.4), ("m:word+0.95", "joshua", dict(head=(0.08, 0, -0.2)), 0.4),
        # the walls and the gate
        *watch("b1", True, True), ("b1", "city", dict(wave=1.0), 0.04), ("b1", "joshua", dict(x=-0.35, y=-0.75, face=PI - 0.25, armR="down", head=(-0.30, 0, 0)), 0.04), ("m:huge", "joshua", dict(head=(-0.55, 0, 0)), 0.9), ("m:shut-0.35", "city", dict(wave=0.0), 0.45), ("m:shut-0.1", "joshua", dict(head=(-0.1, 0, 0)), 0.3), ("m:in-0.1", "joshua", dict(face=0.35, arms=(-0.75, 0.9)), 0.5), ("m:out-0.2", "g1", dict(armR=(-1.3, 0.5), head=(0.3, 0, 0)), 0.4), ("m:out", "joshua", dict(arms="down"), 0.5),
        # the plan
        *watch("b2", False), ("b2", "joshua", dict(x=-0.45, y=-0.35, face=0.75, kneel=1.0, arms="pray", head=(-0.25, 0, 0)), 0.04), ("b2", "light", dict(s=1.0, lit=1.0), 0.8), ("m:joshua+0.3", "joshua", dict(head=(-0.42, 0, 0), joy=0.6), 0.6),
        *city("m:march-0.3"), ("m:march-0.3", "light", dict(s=0.02, lit=0.0), 0.04), ("m:march-0.3", "joshua", dict(s=0.0, kneel=0.0, arms="down", joy=0.0), 0.04), *lap("m:march-0.3", 0.2, 2.6, 4.3),
        *city("m:seven-0.55", True), *row("m:seven-0.55"), *blow("m:seven-0.30", 0.10, 0.32),
        # day one
        *place("b3", ROW, s=0.0), *place("b3", [f"h{i}" for i in range(1, 8)], vis=0.0), *city("b3"), *lap("b3", 0.0, 2.9, 4.5), *watch("m:nothing1-0.2"), ("m:nothing1+0.1", "g1", dict(head=(0.1, 0, 0.75)), 0.35), ("m:nothing1+0.5", "g1", dict(arms=(-0.7, 0.95)), 0.35), ("m:nothing1+1.0", "g1", dict(arms="down"), 0.3), ("m:nothing1+0.2", "g2", dict(head=(0.1, 0, -0.6)), 0.4),
        # and the next, and the next
        *watch("m:day2-0.1", False), *lap("m:day2-0.1", 1.1, 2.5, 2.2), *lap("m:day3-0.1", 2.9, 3.8, 1.3), *lap("m:day4-0.1", 4.3, 5.2, 1.3), *lap("m:day5-0.1", 0.3, 1.3, 1.5),
        *watch("m:nothing5-0.2"), ("m:nothing5-0.2", "g1", dict(eyes=1.0, head=(0.42, 0.15, 0.2)), 0.04), ("m:nothing5-0.2", "g2", dict(eyes=1.0, head=(0.42, -0.18, -0.1)), 0.04), ("m:nothing5+0.3", "g1", dict(head=(0.30, 0.10, 0.2)), 0.6),
        # day six
        *watch("b5-0.1", False), *lap("b5-0.1", 3.3, 4.3, 1.8),
        *city("m:stone-0.35", True), ("m:stone-0.35", "joshua", dict(s=1.0, x=-0.92, y=0.40, face=PI - 0.12, armR="down", armL="down", head=(0, 0, 0)), 0.04), ("m:stone-0.1", "joshua", dict(armL=(-1.45, 0.0), lean=0.12), 0.4), ("m:stone+0.55", "joshua", dict(lean=0.02), 0.2), ("m:stone+0.8", "joshua", dict(lean=0.15), 0.25), ("m:moved", "joshua", dict(lean=0.0, armL="down"), 0.4), ("m:moved+0.2", "joshua", dict(face=0.5, arms=(-0.6, 0.85), head=(0.15, 0, 0), sad=0.5), 0.5),
        # the seventh day
        ("b6-0.05", "joshua", dict(s=0.0, sad=0.0, arms="down"), 0.04), *city("b6-0.05"), ("b6-0.05", "parade", dict(rz=-0.5), 0.04), ("b6", "parade", dict(rz=0.7), 4.2), *lap("m:lap1-0.1", 0.9, 1.9, 1.5), *lap("m:lap2-0.1", 2.4, 3.4, 1.35), *lap("m:lap7-0.1", 0.0, 3.6, 2.0),
        # the horns, and the shout
        *city("b7-0.1", True), *row("b7-0.1"), *blow("m:blew-0.45", 0.03, 0.35), *[(f"m:blew+{0.1 + 0.22 * k:.2f}", n, dict(z=0.018 if k % 2 == 0 else 0.0), 0.2) for n in ROW for k in range(12)],
        *place("m:now-0.35", ROW, s=0.0), *place("m:now-0.35", [f"h{i}" for i in range(1, 8)], vis=0.0), *crowd("m:now-0.35"), ("m:now-0.35", "joshua", dict(s=1.0, x=0.0, y=-0.62, z=0.0, face=0.0, armR=(-2.7, 0.10), armL="down", head=(0, 0, 0)), 0.04), ("m:shout-0.35", "joshua", dict(face=PI), 0.25), *shout("m:shout"),
        # and down it comes
        *crowd("b8", False), ("b8", "joshua", dict(s=0.0), 0.04), *city("b8"), ("b8", "parade", dict(rz=0.62), 0.04),
        # Rahab's house still stands
        *[("b9-0.05", n, dict(x=RX + dx, y=RY + dy, z=1.102, s=q, face=f, joy=1.0), 0.04) for n, dx, dy, q, f in (("rahab", 0.060, -0.075, 0.255, 0.5), ("father", -0.090, 0.050, 0.255, 0.65), ("mother", 0.085, 0.095, 0.245, 0.4), ("kid", -0.080, -0.110, 0.28, 0.7))], ("m:safe-0.3", "rahab", dict(armR=(-2.6, 0.5), wave=1.0), 0.4), ("m:family", "kid", dict(arms="up"), 0.3), ("m:family+0.3", "father", dict(armL=(-2.4, 0.5)), 0.4),
        # what if they had stopped?
        ("b10", "city", dict(proud=1.0), 0.04), ("m:stopped-0.6", "city", dict(proud=0.0), 0.04), ("b10", "parade", dict(rz=0.5), 0.04), ("b10+0.05", "parade", dict(rz=2.2), 5.4), ("m:stopped-0.6", "parade", dict(vis=0.0), 0.04), *place("b10", ("rahab", "father", "mother", "kid"), s=0.0), ("m:stopped-0.6", "pip", dict(s=0.62), 0.04), ("m:stopped+0.2", "pip", dict(look=1.0, face=-0.15), 0.8),
    ],
    shots=[
        ("m:walk-0.15", (0.0, 0.1, 0.30), -90, 27, 8.6, 45, 0.12),
        ("m:word-0.45", (0.0, -1.75, 0.34), -84, 9, 2.8, 46, 0.05),
        ("b1", (0.0, -0.35, 0.92), -90, 3, 2.9, 48, 0.08),
        ("m:shut-0.6", (-0.10, 0.6, 1.30), -90, -3, 5.6, 45, 0.06),
        ("m:out-0.35", (0.0, 0.8, 0.95), -90, 3, 4.6, 45, 0.06),
        ("b2", (-1.45, 1.6, 2.45), -90, -4, 4.4, 46, 0.05),
        ("m:march-0.3", (0.0, 0.1, 1.00), -90, 3, 4.2, 45, 0.08),
        ("m:seven-0.55", (0.0, 0.25, 0.25), -92, 38, 8.2, 45, 0.10),
        ("b3", (0.0, 0.0, 0.78), -90, 5, 4.9, 45, 0.06),
        ("m:nothing1-0.2", (0.0, 0.1, 0.30), -92, 24, 8.0, 45, 0.10),
        ("m:day2-0.1", (-0.62, -0.62, 0.92), -92, 6, 1.9, 46, 0.05),
        ("m:day3-0.1", (0.0, -1.2, 0.36), -112, 10, 4.2, 45, 0.06),
        ("m:day4-0.1", (0.0, 0.1, 0.30), -70, 24, 7.6, 45, 0.06),
        ("m:day5-0.1", (0.0, -1.7, 0.30), -90, 6, 2.6, 46, 0.05),
        ("m:nothing5-0.2", (0.0, 0.2, 0.25), -106, 34, 7.6, 45, 0.06),
        ("b5-0.1", (-0.62, -0.62, 0.92), -92, 6, 1.8, 46, 0.05),
        ("m:stone-0.35", (0.0, -1.2, 0.36), -76, 12, 4.6, 45, 0.06),
        ("b6-0.05", (-0.80, 0.5, 0.92), -90, 4, 3.4, 47, 0.08),
        ("m:lap1-0.1", (0.0, 0.0, 0.42), -90, 14, 7.8, 45, 0.10),
        ("m:lap2-0.1", (0.0, -1.2, 0.36), -108, 9, 4.0, 45, 0.04),
        ("m:lap7-0.1", (0.0, -1.2, 0.36), -72, 9, 4.0, 45, 0.04),
        ("b7-0.1", (0.0, 0.25, 0.25), -90, 42, 8.0, 45, 0.10),
        ("m:now-0.35", (0.0, 0.0, 0.80), -90, 3, 4.6, 45, 0.10),
        ("m:shout-0.12", (0.0, -0.3, 0.86), -90, 4, 3.9, 46, 0.06),
        ("b8", (0.0, 0.0, 0.90), -90, 5, 4.7, 45, 0.05),
        ("b9-0.05", (0.0, -0.1, 0.40), -90, 17, 7.4, 45, 0.06),
        ("b10", (RX, RY - 0.1, 1.02), -70, 8, 2.15, 46, 0.12),
        ("m:stopped-0.6", (0.0, -1.5, 0.34), -96, 9, 3.6, 45, 0.06),
        (None, (0.0, -0.7, 0.66), -90, 11, 4.9, 45, 0.08),
    ],
    sfx=[("m:shut+0.05", "puff.wav", 0.10), ("m:seven-0.25", "shofar_short.wav", 0.10), ("m:blew-0.25", "shofar.wav", 0.32), ("m:shout+0.02", "crowd_shout.wav", 0.22), (FALL + "+0.1", "wall_fall.wav", 0.55), ("m:safe", "sparkle.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)
