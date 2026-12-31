"""Little Lamb Stories EP88: the sea opens (Exodus 14). Family-friendly: the army is only seen coming, then gone."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(shore=("lake",), path=("lake", "sp"), inside=("sp",), sand=(), palace=("hallP", "throneP"), out=())
WHO = ("moses", "m1", "w1", "gran", "mum", "kid", "king", "pip")
THINGS = ("staffM", "grp", "guests", "army", "teamA", "teamB", "teamC", "cloudA", "cloudB", "wind", "crownK", "babyM", "shp", "fA", "fB", "fC", "splA", "splB", "gleam", "starsP", "moonP")
place = places(SETS, WHO, THINGS)
MOSES = dict(armL=(-1.0, 0.12))


def machinery(st, t):
    P = st.P
    if not hasattr(st, "K"):
        st.K = [o for o in st.family(st.A["wind"]["root"]) if "_bit" in o.name]
    on = st.state["wind"]["vis"] > 0.5
    for o in st.K:
        u = (o["ph"] + t * o["v"] * 0.95) % 1.0
        o.location = (-3.4 + 6.8 * u, o["y"], o["z"] + 0.10 * math.sin(9 * u + 20 * o["ph"])) if on else (0, 0, -6)
        o.rotation_euler = (0, 12 * u * o["s"], 0.10 * math.sin(9 * o["ph"]))
    c = st.state["sp"]
    if c["vis"] > 0.5:
        r, u = st.A["sp"]["root"], c["look"]
        P.seapath_pose(r, u)
        k, q = u * u * (3 - 2 * u), min(1.0, u / 0.35)
        r.location.z -= 0.28 * (1 - q * q * (3 - 2 * q))          # the walls come up out of the lake
        for o in r.children:
            if o.name.split(".")[0].endswith("_path"):
                o.scale.x = min(1.0, (0.25 + 0.62 * k) / 0.87)          # the dry path is as wide as the gap
            if u < 0.02:                                                 # closed = only the lake
                o.hide_render = True
            elif "_folk" not in o.name:
                o.hide_render = False
    c = st.state["army"]
    if c["vis"] > 0.5:
        P.legion_pose(st.A["army"]["root"], t, c["look"])
    c = st.state["grp"]
    if c["vis"] > 0.5:
        P.eldergroup_pose(st.A["grp"]["root"], t, c["look"], math.pi * c["lean"])
        st.A["grp"]["root"].rotation_euler.x = 0.0
    c = st.state["guests"]
    if c["vis"] > 0.5:
        P.guests_pose(st.A["guests"]["root"], t, c["look"])
    for i, n in enumerate(("teamA", "teamB", "teamC")):
        if st.state[n]["vis"] > 0.5 and st.state[n]["look"] > 0:
            st.A[n]["root"].location.z += 0.05 * abs(math.sin(8.0 * t + 1.1 * i))


def moses(t, x, y, face, **ch):
    return who(t, "moses", x, y, face, **{**MOSES, **ch}) + held(t, "staffM", "moses.L", 0.0, -0.03, 0.0, 0.9)


def water(t, y=2.35):
    return thing(t, "lake", 0.0, y)


def sea(t, u, y=1.35):
    return water(t, y + 1.25) + thing(t, "sp", 0.0, y, 0.0, 1.0, 0.03, look=u)


EP = dict(
    slug="redsea", title="THE SEA STOOD UP", ref="Exodus 14",
    verse=["\u201cFear ye not, stand still, and see", "the salvation of the LORD.\u201d"],
    verse_ref="EXODUS 14:13 (KJV)",
    vo=dict(
        text=("In front of them was the sea. And behind them came an army.\n"
              "Moses had led them out of Egypt. Thousands of families. And now the king wanted his slaves back.\n"
              "\"We're going to die here!\" the people yelled. And Moses said, \"Don't be afraid. Stand still... and watch.\"\n"
              "And God put a big cloud between them and the army. It was dark on that side. And on this side, it was light.\n"
              "And Moses held out his hand over the sea. And the wind blew. All night long.\n"
              "And the water opened! It stood up like a wall. On the right. And on the left. And in the middle... dry ground.\n"
              "So they walked. The grandpas. The babies. The sheep. Right through the middle of the sea.\n"
              "And in the morning, when they were all across, Moses held out his hand again. And the sea closed. And nobody was chasing them anymore.\n"
              "The same sea that stopped them... was the way out.\n"
              "So what's standing in front of you?"),
        beats=["In front of them", "Moses had led them", "\"We're going to die", "And God put a", "And Moses held out", "And the water opened!", "So they walked. The", "And in the morning,", "The same sea that", "So what's standing in"],
        marks={"army": "And behind them", "led": "Moses had led", "fam": "Thousands of", "king": "And now the king", "die": "We're going to", "said": "And Moses said", "afraid": "Don't be", "still": "Stand still", "watch": "and watch", "cloud": "And God put", "dark": "It was dark", "light": "And on this side", "hand": "And Moses held", "wind": "And the wind", "night": "All night", "open": "And the water", "wall": "It stood up", "right": "On the right", "left": "And on the left", "dry": "And in the middle", "walked": "So they walked", "gran": "The grandpas", "babies": "The babies", "sheep": "The sheep", "through": "Right through", "morning": "And in the morning", "again": "Moses held out", "close": "And the sea closed", "nobody": "And nobody", "same": "The same sea", "out": "was the way", "what": "So what's"},
        hold=3.6),
    music=dict(sad="m:king", resolve="m:open"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:army-0.12", "dusk", 0.04), ("m:led-0.12", "story", 0.04), ("m:king-0.12", "dusk", 0.04), ("m:afraid-0.12", "story", 0.04), ("m:dark-0.12", "night", 0.04), ("m:light-0.12", "story", 0.04), ("m:hand-0.12", "dusk", 0.04), ("m:night-0.12", "night", 0.04), ("m:open-0.12", "firstlight", 0.04), ("m:walked-0.12", "story", 0.04), ("m:same-0.12", "dusk", 0.04), ("m:out-0.10", "story", 0.5)],
    labels=[("m:fam-0.05", "m:king-0.15", "THOUSANDS"), ("m:right-0.05", "m:right+0.75", "RIGHT"), ("m:left-0.05", "m:left+0.75", "LEFT")],
    clip_ok=[(n, "*") for n in THINGS + ("lake", "sp", "hallP", "throneP")],
    set=dict(desert=True, road=False, hills=0, stones=5, trees=[], sun=None, clouds=[(-1.6, 5.0, 4.3, 0.8), (1.7, 5.1, 4.9, 0.7)], clear=[(-2.9, 2.9, -3.0, 4.6)],
             decor=[("mound", dict(at=(-2.2, 5.0), w=2.6, d=0.7, h=0.45)), ("mound", dict(at=(0.2, 5.1), w=2.3, d=0.6, h=0.32)), ("mound", dict(at=(2.4, 5.0), w=2.5, d=0.7, h=0.50))]),
    cast=dict(
        moses=dict(preset="elder", robe=(0.52, 0.33, 0.22), cloth=(0.80, 0.70, 0.52), skin=(0.60, 0.41, 0.27), beard_col=(0.86, 0.83, 0.77), sash=(0.30, 0.18, 0.11), brows=True, s=0.0), m1=dict(preset="man1", robe=(0.36, 0.44, 0.58), brows=True, s=0.0), w1=dict(preset="woman1", robe=(0.62, 0.36, 0.30), brows=True, s=0.0), gran=dict(preset="elder", robe=(0.46, 0.50, 0.40), cloth=(0.92, 0.86, 0.74), brows=True, s=0.0), mum=dict(preset="woman2", robe=(0.56, 0.42, 0.60), brows=True, s=0.0), kid=dict(preset="boy", brows=True, s=0.0),
        king=dict(preset="king", robe=(0.16, 0.36, 0.50), beard=False, brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        lake=dict(kind="lake", vis=0.0, args=dict(rx=4.2, ry=1.90)), sp=dict(kind="seapath", vis=0.0, args=dict(folk=False)), hallP=dict(kind="hall", vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throneP=dict(kind="throne", vis=0.0), crownK=dict(kind="crown", vis=0.0),
        staffM=dict(kind="staff", vis=0.0), grp=dict(kind="eldergroup", vis=0.0), guests=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6), (0.88, 6)), s=0.80, gap=0.52)), army=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 6), (0.46, 7), (0.92, 8), (1.38, 9)))),
        teamA=dict(kind="warteam", vis=0.0), teamB=dict(kind="warteam", vis=0.0, args=dict(coat="grey")), teamC=dict(kind="warteam", vis=0.0, args=dict(coat="black")), cloudA=dict(kind="cloudwall", vis=0.0), cloudB=dict(kind="cloudwall", vis=0.0, args=dict(dark=True)), wind=dict(kind="windbits", vis=0.0),
        babyM=dict(kind="baby", vis=0.0), shp=dict(kind="sheep", vis=0.0), fA=dict(kind="fishy", vis=0.0), fB=dict(kind="fishy", vis=0.0), fC=dict(kind="fishy", vis=0.0), splA=dict(kind="splash", vis=0.0), splB=dict(kind="splash", vis=0.0), starsP=dict(kind="stars", vis=0.0), moonP=dict(kind="moon", vis=0.0),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the sea in front, an army behind
        *place("0", "shore", "moses", "m1", "w1", "kid", things=("staffM",)), *water("0"), *moses("0", -0.15, 0.05, PI - 0.5), *who("0", "m1", -0.80, -0.10, PI - 0.3), *who("0", "w1", 0.55, 0.0, PI + 0.3, s=0.86), *who("0", "kid", 0.90, -0.30, PI + 0.4, s=0.66), ("m:army-0.75", "m1", dict(face=0.3), 0.3), ("m:army-0.65", "w1", dict(face=-0.3), 0.3), ("m:army-0.55", "moses", dict(face=0.2), 0.35), ("m:army-0.6", "kid", dict(face=-0.2), 0.25),
        *place("m:army-0.12", "sand", things=("army", "teamA", "teamB", "teamC")), *thing("m:army-0.12", "army", 0.0, 1.9, look=1.0), *thing("m:army-0.12", "teamA", 0.0, 0.0, 0.05, 1.0, look=1.0), *thing("m:army-0.12", "teamB", -1.0, 0.45, 0.12, 0.95, look=1.0), *thing("m:army-0.12", "teamC", 1.0, 0.50, -0.12, 0.95, look=1.0), ("m:army-0.05", "teamA", dict(y=-0.55), 2.4), ("m:army-0.05", "teamB", dict(y=-0.10), 2.4), ("m:army-0.05", "teamC", dict(y=-0.05), 2.4),
        # out of Egypt
        *place("m:led-0.12", "sand", "moses", things=("staffM", "grp")), *thing("m:led-0.12", "grp", 0.0, 0.95, look=1.0), *moses("m:led-0.12", 0.0, 0.0, 0.10), *run("m:led-0.05", "moses", 0.0, 0.0, 0.0, -0.45, 4.2, 0.04, 0.26), ("m:led-0.05", "grp", dict(y=0.50), 4.2),
        *place("m:king-0.12", "palace", "king", things=("crownK",)), *thing("m:king-0.12", "hallP", 0.0, -0.55), *thing("m:king-0.12", "throneP", 0.0, 0.88), *who("m:king-0.12", "king", 0.0, 0.93, 0.0, kneel=0.62, z=0.18, arms=(-0.95, 0.12), sad=-0.4), *held("m:king-0.12", "crownK", "king.robe", 0.0, 0.0, 0.97, 1.0), ("m:king+0.4", "king", dict(armR=(-1.7, 0.10), lean=-0.10), 0.22), *shake("m:king+1.0", "king", 4, 0.12, 0.13),
        # we're going to die here!
        *place("b2-0.10", "sand", "m1", "w1", "kid", things=("guests",)), *thing("b2-0.10", "guests", 0.0, 0.75, look=1.0), *who("b2-0.10", "m1", -0.55, -0.10, 0.25, arms=(-2.5, 0.35), sad=1.0), *who("b2-0.10", "w1", 0.42, -0.05, -0.25, s=0.86, arms=(-2.4, -0.35), sad=1.0), *who("b2-0.10", "kid", 0.90, -0.35, -0.5, s=0.66, sad=1.0), *hop("b2-0.05", "m1", 9, 0.07, 0.13), *shake("b2+0.1", "w1", 9, 0.25, 0.16),
        *place("m:said-0.12", "shore", "moses", things=("staffM",)), *water("m:said-0.12"), *moses("m:said-0.12", 0.0, -0.20, 0.05), ("m:afraid-0.1", "moses", dict(armR=(-1.5, 0.45)), 0.35), ("m:still-0.1", "moses", dict(armR=(-1.0, 0.7), head=(0.05, 0, 0)), 0.35), ("m:watch-0.25", "moses", dict(face=0.55, armR=(-1.7, 0.9), head=(0, 0, -0.5)), 0.4),
        # the cloud between them
        *place("m:cloud-0.12", "sand", "m1", "kid", things=("cloudA", "army")), *thing("m:cloud-0.12", "army", 0.0, 2.55), ("m:cloud-0.12", "cloudA", dict(vis=1.0, x=0.0, y=1.15, z=-0.1, s=0.05), 0.04), ("m:cloud+0.1", "cloudA", dict(s=1.0), 1.1), *who("m:cloud-0.12", "m1", -0.45, -0.25, PI - 0.4), *who("m:cloud-0.12", "kid", 0.35, -0.35, PI + 0.3, s=0.66), ("m:cloud+0.7", "m1", dict(arms=(-1.0, 0.7), lean=0.10), 0.3), ("m:cloud+0.8", "kid", dict(arms=(-1.4, 0.7)), 0.3),
        *place("m:dark-0.12", "sand", things=("cloudB", "army")), *thing("m:dark-0.12", "cloudB", 0.0, 1.9, 0.0, 1.0, -0.1), *thing("m:dark-0.12", "army", 0.0, 0.05),
        *place("m:light-0.12", "sand", "w1", "kid", "gran", things=("cloudA", "gleam")), *thing("m:light-0.12", "cloudA", 0.0, 1.35, 0.0, 1.0, -0.1), *thing("m:light-0.12", "gleam", 0.0, 0.0, 0.0, 1.2, 1.2, lit=0.4), *who("m:light-0.12", "gran", -0.62, 0.05, 0.30, joy=0.6), *who("m:light-0.12", "w1", 0.10, -0.05, -0.10, s=0.86, joy=0.6), *who("m:light-0.12", "kid", 0.68, -0.20, -0.30, s=0.66, joy=1.0, arms=(-2.3, 0.4)),
        # he held out his hand, and the wind blew
        *place("m:hand-0.12", "shore", "moses", things=("staffM", "wind")), *water("m:hand-0.12"), ("m:hand-0.12", "wind", dict(vis=0.0), 0.04), *moses("m:hand-0.12", 0.0, -0.10, PI - 0.75), ("m:hand+0.4", "moses", dict(armR=(-1.65, 0.10)), 0.5), ("m:wind-0.15", "wind", dict(vis=1.0, x=0.0, y=0.0, z=0.0), 0.04), ("m:wind+0.0", "moses", dict(lean=0.10), 0.3), *[(f"m:wind+{0.3 + 0.4 * i:.2f}", "moses", dict(rz=0.03 if i % 2 else -0.03), 0.38) for i in range(4)],
        *place("m:night-0.12", "shore", "moses", things=("staffM", "wind", "starsP", "moonP")), *water("m:night-0.12"), *thing("m:night-0.12", "starsP", 0.0, 4.3), *thing("m:night-0.12", "moonP", 0.85, 4.0, 0.0, 0.8, 2.7), *moses("m:night-0.12", -0.15, 0.10, PI, s=0.90, armR=(-1.65, 0.45)), ("m:night-0.12", "wind", dict(vis=1.0, x=0.0, y=0.0, z=0.0), 0.04), ("m:night+0.0", "moonP", dict(x=0.2, z=2.95), 2.2),
        # the water opened
        *place("m:open-0.12", "path", "moses", things=("staffM", "splA", "splB")), *sea("m:open-0.12", 0.0), ("m:open-0.12", "splA", dict(s=0.0), 0.04), ("m:open-0.12", "splB", dict(s=0.0), 0.04), *moses("m:open-0.12", -0.62, -0.35, PI - 0.25, s=0.86, armR=(-1.75, 0.35)), ("m:open+0.05", "sp", dict(look=1.0), 1.55), ("m:open+0.1", "splA", dict(x=-0.35, y=0.45, z=0.25, s=1.0), 0.35), ("m:open+0.1", "splB", dict(x=0.35, y=0.45, z=0.25, s=1.0), 0.35), ("m:open+0.7", "splA", dict(s=0.0), 0.5), ("m:open+0.7", "splB", dict(s=0.0), 0.5), ("m:open+0.6", "moses", dict(lean=0.10, armL=(-1.2, 0.5)), 0.4),
        *place("m:right-0.12", "path", "kid"), *sea("m:right-0.12", 1.0, y=0.35), *who("m:right-0.12", "kid", 0.0, -1.0, PI2 - 0.2, s=0.66, head=(-0.35, 0, 0), arms=(-0.9, 0.6)), ("m:left-0.15", "kid", dict(face=-PI2 + 0.2), 0.3), ("m:dry-0.2", "kid", dict(face=0.0, head=(0.35, 0, 0)), 0.3), *hop("m:dry+0.5", "kid", 3, 0.08, 0.15),
        # so they walked
        *place("m:walked-0.12", "path", things=("grp",)), *sea("m:walked-0.12", 1.0), ("m:walked-0.12", "grp", dict(vis=1.0, x=0.0, y=-0.55, z=0.05, s=0.55, look=1.0, lean=1.0, rz=0.0), 0.04), ("m:walked-0.05", "grp", dict(y=0.55, s=0.42), 1.6),
        *place("m:gran-0.12", "inside", "gran", "mum", "kid", things=("babyM", "shp", "fA", "fB", "fC")), *thing("m:gran-0.12", "sp", 0.0, -1.2, 0.0, 1.0, 0.0, look=1.0), *who("m:gran-0.12", "gran", -0.22, 0.10, 0.10, s=0.86), *who("m:gran-0.12", "mum", 0.26, 0.65, -0.05, s=0.84, armL=(-1.0, -0.42), armR=(-1.0, -0.42)), *held("m:gran-0.12", "babyM", "mum.robe", 0.0, -0.30, 0.66, 0.72), *who("m:gran-0.12", "kid", -0.24, 1.25, 0.1, s=0.64, head=(-0.2, 0, 0.6)), *thing("m:gran-0.12", "shp", 0.24, 1.40, 0.0, 0.62), *run("m:gran-0.05", "gran", -0.22, 0.10, -0.22, -1.45, 3.6, 0.04, 0.27), *run("m:gran-0.05", "mum", 0.26, 0.65, 0.24, -0.95, 4.2, 0.04, 0.27), *run("m:gran-0.05", "kid", -0.24, 1.25, -0.20, -0.45, 4.6, 0.06, 0.19), *run("m:gran-0.05", "shp", 0.24, 1.40, 0.22, -0.45, 4.6, 0.05, 0.17), *[("m:gran-0.12", n, dict(vis=0.0), 0.04) for n in ("fA", "fB", "fC")],
        *place("m:through-0.12", "path", "kid", things=("fA", "fB", "shp")), *sea("m:through-0.12", 1.0, y=0.35), *who("m:through-0.12", "kid", -0.05, -1.0, PI2 - 0.3, s=0.66, joy=1.0, head=(-0.15, 0, 0), armL=(-1.6, 0.1)), *thing("m:through-0.12", "shp", -0.36, -0.55, 0.5, 0.55), *thing("m:through-0.12", "fA", 0.72, -0.46, PI, 0.75, 0.75), *thing("m:through-0.12", "fB", -0.95, -0.46, 0.0, 0.75, 1.25), ("m:through-0.05", "fA", dict(x=0.86, z=0.85), 1.8), ("m:through-0.05", "fB", dict(x=-0.78, z=1.15), 1.8),
        # and in the morning
        *place("m:morning-0.12", "path", "moses", things=("staffM", "splA", "splB")), *sea("m:morning-0.12", 1.0), ("m:morning-0.12", "splA", dict(s=0.0), 0.04), ("m:morning-0.12", "splB", dict(s=0.0), 0.04), *moses("m:morning-0.12", 0.62, -0.35, PI + 0.25, s=0.86), ("m:again-0.1", "moses", dict(armR=(-1.75, 0.35)), 0.45), ("m:close+0.0", "sp", dict(look=0.0), 0.75), ("m:close+0.35", "splA", dict(x=-0.15, y=0.45, z=0.35, s=1.3), 0.3), ("m:close+0.45", "splB", dict(x=0.25, y=0.45, z=0.30, s=1.2), 0.3), ("m:close+0.9", "splA", dict(s=0.0), 0.5), ("m:close+0.95", "splB", dict(s=0.0), 0.5), ("m:close+0.6", "moses", dict(armR=(-0.4, 0.2)), 0.4),
        *place("m:nobody-0.12", "shore", "m1", "w1", "kid", things=("guests",)), *water("m:nobody-0.12", 2.9), *thing("m:nobody-0.12", "guests", 0.0, 0.15, look=1.0, s=0.9), *who("m:nobody-0.12", "m1", -0.50, -0.45, 0.2, joy=1.0, arms=(-2.5, 0.4)), *who("m:nobody-0.12", "w1", 0.48, -0.45, -0.2, s=0.86, joy=1.0, arms=(-2.5, 0.4)), *who("m:nobody-0.12", "kid", 0.0, -0.70, 0.0, s=0.66, joy=1.0, arms=(-2.5, 0.4)), *hop("m:nobody+0.0", "m1", 9, 0.08, 0.13), *hop("m:nobody+0.05", "w1", 9, 0.08, 0.13), *hop("m:nobody+0.1", "kid", 9, 0.12, 0.13),
        # the way out
        *place("m:same-0.12", "path", "moses", things=("staffM", "gleam")), *sea("m:same-0.12", 0.0, y=1.05), ("m:same-0.12", "gleam", dict(s=0.0), 0.04), *moses("m:same-0.12", 0.0, -0.75, PI, s=0.80), ("m:out-0.25", "sp", dict(look=1.0), 1.1), ("m:out-0.1", "gleam", dict(x=0.0, y=1.4, z=0.9, s=1.0, lit=0.8), 0.5),
        # what's standing in front of you?
        *place("b9-0.10", "shore", "pip"), *water("b9-0.10", 2.2), *pip("b9-0.10", 0.0, -0.30, PI, s=0.72), ("b9+1.0", "pip", dict(face=0.10, look=0.2), 0.5), *hop("b9+1.7", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("m:army-0.12", (0.0, 0.1, 0.86), -90, 9, 4.6, 45, 0.08),
        ("m:led-0.12", (0.0, 0.2, 0.84), -90, 8, 5.2, 45, 0.10),
        ("m:king-0.12", (0.0, 0.2, 0.84), -90, 9, 4.8, 45, 0.08),
        ("b2-0.10", (0.0, 0.8, 1.00), -90, 4, 4.2, 45, 0.08),
        ("m:said-0.12", (0.0, 0.0, 0.92), -90, 4, 4.0, 45, 0.05),
        ("m:cloud-0.12", (0.0, 0.0, 0.92), -90, 5, 3.6, 45, 0.08),
        ("m:dark-0.12", (0.0, 0.4, 1.10), -90, 5, 5.4, 45, 0.06),
        ("m:light-0.12", (0.0, 0.2, 0.92), -90, 5, 4.4, 45, 0.05),
        ("m:hand-0.12", (0.0, 0.0, 0.88), -90, 4, 4.0, 45, 0.05),
        ("m:night-0.12", (0.0, 0.1, 0.92), -90, 5, 3.9, 45, 0.06),
        ("m:open-0.12", (0.0, 0.3, 1.02), -90, 5, 4.8, 45, 0.05),
        ("m:right-0.12", (0.0, 0.6, 1.02), -90, 10, 5.8, 45, 0.10),
        ("m:walked-0.12", (0.0, 0.0, 0.92), -90, 5, 4.4, 45, 0.08),
        ("m:gran-0.12", (0.0, 0.6, 0.98), -90, 12, 5.4, 45, 0.08),
        ("m:through-0.12", (0.0, 0.0, 0.84), -90, 7, 4.4, 45, 0.03),
        ("m:morning-0.12", (0.0, -0.3, 0.80), -90, 5, 3.6, 45, 0.06),
        ("m:nobody-0.12", (0.0, 0.6, 1.02), -90, 10, 5.6, 45, 0.08),
        ("m:same-0.12", (0.0, 0.0, 0.92), -90, 7, 4.8, 45, 0.05),
        ("b9-0.10", (0.0, 0.6, 1.02), -90, 10, 5.8, 45, 0.10),
        (None, (0.02, 0.0, 0.56), -90, 9, 4.2, 45, 0.08),
    ],
    sfx=[("m:army-0.05", "crowd_walk.wav", 0.12), ("b2+0.0", "crowd_shout.wav", 0.05), ("m:cloud+0.1", "puff.wav", 0.08), ("m:wind-0.1", "wind_mighty.wav", 0.12), ("m:open+0.0", "quake.wav", 0.10), ("m:open+0.2", "splash.wav", 0.12), ("m:close+0.1", "splash.wav", 0.14), ("m:nobody+0.0", "crowd_shout.wav", 0.05), ("m:out-0.2", "sparkle.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)
