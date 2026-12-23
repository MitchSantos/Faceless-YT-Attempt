"""Little Lamb Stories EP43: the bread that fell from the sky (Exodus 16). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2, PI = math.pi / 2, math.pi
HX, HY = 0.0, 1.25                           # the tent of the man who hides a little
SETS = dict(sand=("sinai",), camp=("t1", "t2", "t3"), white=("t1", "t2", "t3", "ground"), home=("hut", "ground"), dry=("hut",), inside=("room", "bed", "pillow"))
WHO = ("moses", "ben", "n1", "n2", "n3", "girl", "lass", "gran", "boy", "pip")
THINGS = ("fall", "staff", "flk", "f1", "f2", "f3", "bask", "heap", "bask2", "heap2", "crock", "lid", "worms", "stink", "cover", "lamp", "flame", "glow", "weed", "stars")


def arm(d, ch):
    """`arms` sets both; a single armL or armR wins over it."""
    a = ch.get("arms", d.pop("arms", "down"))
    q = dict(d, **ch)
    q.pop("arms", None)
    return dict(q, armL=ch.get("armL", a), armR=ch.get("armR", a))


def who(t, n, x, y, face=0.0, s=0.92, **ch):
    return [(t, n, arm(dict(x=x, y=y, z=0.0, s=s, face=face, kneel=0.0, lean=0.0, arms="down", head=(0, 0, 0), joy=0.0, sad=0.0, eyes=0.0, proud=0.0, wave=0.0, hold=None), ch), 0.04)]


def thing(t, n, x, y, rz=0.0, s=1.0, z=0.0, **ch):
    return [(t, n, {**dict(vis=1.0, x=x, y=y, z=z, rz=rz, rx=0.0, ry=0.0, s=s, hold=None), **ch}, 0.04)]


def pip(t, x, y, face=0.0, s=0.62, **ch):
    return [(t, "pip", dict(dict(s=s, x=x, y=y, z=0.0, face=face, look=0.0, lie=0.0), **ch), 0.04)]


def place(t, where, *people, **more):
    """Cut to one of the places; everybody and everything that is not named goes."""
    up = set(SETS[where]) | set(more.get("things", ()))
    q = [(t, n, dict(vis=1.0 if n in up else 0.0), 0.04) for n in {n for v in SETS.values() for n in v} | set(THINGS)]
    q += [(t, n, dict(s=0.0), 0.04) for n in WHO if n not in people]
    return q + ([(t, "staff", dict(vis=1.0, hold="moses.R", x=0.0, y=-0.02, z=0.0, s=1.0), 0.04)] if more.get("staff") else [])


def shake(t, n, k=6, a=0.30, dt=0.13):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(0.03, 0, a if i % 2 == 0 else -a)), dt) for i in range(k)] + [(f"{t}+{dt * k:.2f}", n, dict(head=(0, 0, 0)), dt)]


def nod(t, n, k=6, a=0.20, dt=0.12):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(a if i % 2 == 0 else -0.05, 0, 0)), dt) for i in range(k)]


def hop(t, n, k=4, h=0.10, dt=0.16, z=0.0):
    return [(f"{t}+{dt * i:.2f}", n, dict(z=z + (h if i % 2 == 0 else 0.0)), dt) for i in range(2 * k)]


def each_of(names, fn):
    return [k for i, n in enumerate(names) for k in fn(i, n)]


def machinery(st, t):
    """The worms look about, the smell rises, the dry bush rolls."""
    if st.state["worms"]["vis"] > 0.5:
        st.P.worms_pose(st.A["worms"]["root"], t, st.state["worms"]["look"])
    if st.state["stink"]["vis"] > 0.5:
        st.P.stink_pose(st.A["stink"]["root"], t)


def jar(t, hold=None, x=0.0, y=0.0, z=0.0, lid=True):
    """The pot with its lid: in somebody's arms, or put down."""
    if hold:
        q = [(t, "crock", dict(vis=1.0, hold=f"{hold}.robe", x=0.0, y=-0.37, z=0.50, s=1.0), 0.04)]
        return q + [(t, "lid", dict(vis=1.0 if lid else 0.0, hold=f"{hold}.robe", x=0.0, y=-0.37, z=0.722, rx=0.0, s=1.0), 0.04)]
    return thing(t, "crock", x, y, 0.0, 1.0, z) + thing(t, "lid", x, y, 0.0, 1.0, z + 0.222, **({} if lid else dict(vis=0.0)))


def basket(t, k, x, y, z=0.0, full=1.0, hold=None):
    """Basket k ("" or "2") with its heap."""
    q = dict(hold=f"{hold}.robe", x=0.0, y=-0.36, z=0.44) if hold else dict(hold=None, x=x, y=y, z=z)
    return [(t, "bask" + k, dict(vis=1.0, s=1.0, rx=0.0, ry=0.0, **q), 0.04), (t, "heap" + k, dict(vis=1.0 if full else 0.0, s=max(full, 0.05), **dict(q, z=q["z"] + 0.045 + 0.060 * full)), 0.04)]


EP = dict(
    slug="manna", title="THIS IS NOT SNOW", ref="Exodus 16",
    verse=["\u201cGive us this day", "our daily bread.\u201d"],
    verse_ref="MATTHEW 6:11 (KJV)",
    vo=dict(
        text=("Every morning... bread fell from the sky.\n"
              "God's people were out in the desert. No food. No stores. And a whole lot of complaining.\n"
              "So God said, \"I will rain bread from heaven for you.\"\n"
              "And the next morning, the ground was white. Little flakes, as sweet as honey.\n"
              "\"What is it?\" they asked. And that became its name. Manna.\n"
              "There was just one rule. Take enough for today. And don't save any for tomorrow.\n"
              "But some of them hid a little. You know... just in case.\n"
              "And in the morning... worms. And oh, the smell!\n"
              "God wasn't being stingy. He wanted them to trust him again tomorrow.\n"
              "And the bread kept coming. For forty years.\n"
              "What are you holding on to... just in case God doesn't show up tomorrow?"),
        beats=["Every", "God's people", "So God said", "And the next", "\"What is it", "There was just", "But some", "And in the", "God wasn't", "And the bread", "What are you"],
        marks={"bread": "bread fell", "sky": "sky.", "desert": "desert", "food": "No food", "stores": "No stores", "whole": "whole lot", "complain": "complaining", "rain": "I will rain", "heaven": "heaven", "ground": "ground", "white": "white", "flakes": "Little flakes", "sweet": "sweet", "honey": "honey",
               "what": "\"What is", "asked": "asked", "name": "its name", "manna": "Manna", "rule": "one rule", "today": "today", "save": "save any", "tomorrow": "tomorrow", "hid": "hid", "know": "You know", "just": "just in", "worms": "worms", "smell": "smell", "stingy": "stingy", "trust": "trust", "again": "again",
               "coming": "coming", "forty": "forty", "years": "years", "holding": "holding", "just2": "just in", "show": "show up", "tomorrow2": "tomorrow?"},
        hold=3.6),
    music=dict(sad="b7", resolve="m:trust-0.3"),
    endcard_at="b10-0.1",
    each=machinery, push=False, hands=False,
    mood=[("0", "morning", 0.04), ("b1-0.10", "story", 0.04), ("b2-0.10", "dusk", 0.04), ("b3-0.10", "morning", 0.04), ("b5-0.10", "story", 0.04), ("b6-0.10", "night", 0.04), ("b7-0.10", "firstlight", 0.04), ("m:smell-1.25", "story", 0.04), ("b8-0.10", "dusk", 0.04), ("m:trust+0.2", "morning", 1.6)],
    labels=[("m:food-0.05", "m:food+1.00", "NO FOOD"), ("m:stores-0.05", "m:stores+1.05", "NO STORES"), ("m:manna-0.10", "b5-0.15", "= \u201cWHAT IS IT?\u201d"), ("m:today-0.35", "m:today+1.00", "ENOUGH FOR TODAY"), ("m:forty-1.55", "m:forty-0.62", "YEAR 1"), ("m:forty-0.55", "m:forty+0.28", "YEAR 20"), ("m:forty+0.35", "b10-0.15", "YEAR 40")],
    clip_ok=[(n, "*") for n in ("ground", "fall", "flk", "f1", "f2", "f3", "heap", "heap2", "lid", "worms", "stink", "glow", "flame", "cover")] + [("crock", "ben"), ("bask", "*"), ("bask2", "*"), ("staff", "moses"), ("staff", "gran")],
    set=dict(road=False, desert=True, hills=6, stones=8, trees=[], sun=(-1.7, 4.4, 3.4), clear=[(-2.6, 2.6, -4.4, 2.6)]),
    cast=dict(
        moses=dict(preset="elder", robe=(0.52, 0.33, 0.22), cloth=(0.80, 0.70, 0.52), skin=(0.60, 0.41, 0.27), beard_col=(0.86, 0.83, 0.77), sash=(0.30, 0.18, 0.11), brows=True, s=0.0),
        ben=dict(preset="man4", robe=(0.27, 0.43, 0.52), hair=(0.12, 0.08, 0.06), skin=(0.62, 0.42, 0.28), beard=True, brows=True, sash=(0.80, 0.52, 0.22), s=0.0),
        n1=dict(preset="woman1", robe=(0.56, 0.32, 0.36), brows=True, s=0.0), n2=dict(preset="man1", robe=(0.46, 0.50, 0.32), brows=True, s=0.0), n3=dict(preset="man2", robe=(0.52, 0.42, 0.58), beard=True, brows=True, s=0.0),
        girl=dict(preset="girl", brows=True), lass=dict(preset="woman3", robe=(0.70, 0.42, 0.40), skin=(0.60, 0.40, 0.26), cloth=None, hair=(0.18, 0.11, 0.06), brows=True, s=0.0),
        gran=dict(preset="woman3", robe=(0.70, 0.42, 0.40), skin=(0.60, 0.40, 0.26), cloth=None, hair=(0.86, 0.85, 0.84), brows=True, sash=(0.52, 0.30, 0.28), s=0.0), boy=dict(preset="boy", brows=True, s=0.0),
        pip=dict(kind="pip", x=0.5, y=-0.6, face=0.0),
    ),
    props=dict(
        sinai=dict(kind="sinai", x=0.45, y=3.3, vis=0.0), t1=dict(kind="camptent", x=-1.25, y=1.55, rz=0.30, s=0.95, args=dict(col=(0.42, 0.28, 0.20))), t2=dict(kind="camptent", x=1.25, y=1.75, rz=-0.35, s=0.95, args=dict(col=(0.60, 0.33, 0.24), stripe=(0.90, 0.80, 0.60))),
        t3=dict(kind="camptent", x=0.02, y=3.30, s=0.80, args=dict(col=(0.34, 0.36, 0.42), stripe=(0.84, 0.72, 0.52), shut=True)), hut=dict(kind="camptent", x=HX, y=HY, s=1.18, vis=0.0, args=dict(col=(0.24, 0.35, 0.42), stripe=(0.88, 0.76, 0.55))),
        ground=dict(kind="mannaground"), fall=dict(kind="mannafall", loop=(0, -1.0, 1.9)), flk=dict(kind="flake", vis=0.0), f1=dict(kind="flake", vis=0.0), f2=dict(kind="flake", vis=0.0), f3=dict(kind="flake", vis=0.0),
        bask=dict(kind="openbasket", vis=0.0), heap=dict(kind="mannaheap", vis=0.0), bask2=dict(kind="openbasket", vis=0.0), heap2=dict(kind="mannaheap", vis=0.0), crock=dict(kind="crock", vis=0.0, args=dict(lid=False)), lid=dict(kind="crocklid", vis=0.0), worms=dict(kind="worms", vis=0.0), stink=dict(kind="stink", vis=0.0),
        room=dict(kind="warlord", x=0.0, y=0.55, vis=0.0, args=dict(cols=((0.24, 0.35, 0.42), (0.88, 0.76, 0.55)), rug=(0.52, 0.30, 0.22), key="b")), bed=dict(kind="lowbed", x=0.40, y=0.35, vis=0.0), pillow=dict(kind="pillow", x=0.98, y=0.35, z=0.262, vis=0.0), cover=dict(kind="blanket", vis=0.0, args=dict(L=0.60, w=0.27, h=0.36, col=(0.66, 0.30, 0.20))),
        lamp=dict(kind="oillamp", vis=0.0), flame=dict(kind="flame", vis=0.0, args=dict(power=24.0)), staff=dict(kind="staff", vis=0.0, args=dict(top=0.45, bottom=-0.75)), glow=dict(kind="glow", vis=0.0, args=dict(power=34.0, r=0.55, count=60, size=0.6)), weed=dict(kind="tumbleweed", vis=0.0), stars=dict(kind="stars", x=0.0, y=3.6, vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=20.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the hook: something white falls on the desert, and it is not snow
        *place("0", "white", "girl", "pip", things=("fall",)), *who("0", "girl", -0.18, -0.35, 0.0, arms=(-1.6, 0.75), head=(-0.30, 0, 0)), *pip("0", 0.52, -0.52, -0.5, look=0.8), ("0.5", "girl", dict(arms=(-1.9, 0.55), joy=0.7), 0.5), *hop("m:bread-0.35", "girl", 2, 0.06, 0.15),
        *place("m:bread+0.45", "white", "girl", "pip", things=("fall",)), *who("m:bread+0.45", "girl", -0.18, -0.35, 0.20, arms=(-1.15, -0.25), joy=0.6, head=(-0.25, 0, 0)), *pip("m:bread+0.45", 0.42, -0.62, -0.35, look=0.5), *thing("m:bread+0.45", "flk", 0.42, -0.72, 0.0, 1.0, 1.75), ("m:bread+0.50", "flk", dict(x=0.13, z=0.60), 0.66), ("m:bread+1.16", "flk", dict(x=-0.14, z=0.50), 0.20), ("m:sky+0.10", "girl", dict(head=(0.25, 0, 0), joy=1.0), 0.3), ("m:sky+0.55", "girl", dict(head=(-0.05, 0.10, 0.1)), 0.3),
        # the desert: no food, no stores
        *place("b1-0.10", "sand", "moses", "n2", "n1", "boy", staff=True), *who("b1-0.10", "moses", 0.10, -0.55, PI2 - 0.25, armR=(-0.85, 0.15), lean=-0.10), *who("b1-0.10", "n1", -0.58, -0.10, PI2 - 0.25, lean=-0.14, sad=0.7, arms=(-0.1, 0.1)), *who("b1-0.10", "n2", -1.30, -0.30, PI2 - 0.25, lean=-0.16, sad=0.7, arms=(-0.1, 0.1)), *who("b1-0.10", "boy", -0.98, -0.78, PI2 - 0.25, s=0.95, lean=-0.14, sad=0.8), *[("b1-0.05", n, dict(x=x), 2.3) for n, x in (("moses", 0.78), ("n1", 0.10), ("n2", -0.62), ("boy", -0.28))],
        *place("m:food-0.42", "sand", "ben"), *who("m:food-0.42", "ben", 0.0, -0.40, 0.0, arms=(-1.35, -0.12), head=(0.10, 0, 0), sad=0.7), ("m:food-0.42", "bask", dict(vis=1.0, hold="ben.robe", x=0.0, y=-0.36, z=0.50, rx=0.35, ry=0.0, s=1.0), 0.04), ("m:food-0.10", "bask", dict(rx=1.30, z=0.60), 0.28), *[(f"m:food+{0.22 + 0.11 * i:.2f}", "bask", dict(z=0.625 if i % 2 == 0 else 0.60), 0.10) for i in range(4)], ("m:food+0.45", "ben", dict(head=(-0.05, 0.14, 0.0)), 0.25),
        *place("m:stores-0.42", "sand", "ben"), *who("m:stores-0.42", "ben", 0.0, -0.40, -0.55, armR=(-2.30, -0.42), armL="hips", lean=-0.10), ("m:stores+0.15", "ben", dict(face=0.65), 0.5), *thing("m:stores-0.42", "weed", 1.6, 0.35, 0.0, 1.0, 0.20), ("m:stores-0.38", "weed", dict(x=-1.6, ry=-9.0), 2.0),
        *place("m:whole-0.35", "sand", "moses", "ben", "n1", "n2", "n3"), *who("m:whole-0.35", "moses", 0.0, -0.10, 0.0, sad=0.6), *who("m:whole-0.35", "ben", -0.72, -0.42, PI2 + 0.25, arms=(-2.2, 0.35), sad=0.6), *who("m:whole-0.35", "n1", 0.72, -0.42, -PI2 - 0.25, arms=(-1.5, 0.45), sad=0.6), *who("m:whole-0.35", "n2", -0.62, 0.55, 0.75, arms=(-2.3, 0.35), sad=0.6), *who("m:whole-0.35", "n3", 0.62, 0.55, -0.75, arms=(-2.0, 0.4), sad=0.6),
        *[(f"m:whole+{-0.25 + 0.2 * i + 0.05 * k:.2f}", n, dict(arms=(-2.5, 0.35) if (i + k) % 2 else (-1.4, 0.45)), 0.18) for i in range(11) for k, n in enumerate(("ben", "n1", "n2", "n3"))], ("m:whole+0.10", "moses", dict(head=(0, 0, -0.5)), 0.25), ("m:whole+0.45", "moses", dict(head=(0, 0, 0.5)), 0.25), ("m:complain-0.05", "moses", dict(arms=(-2.45, -0.20), head=(0.22, 0, 0), eyes=1.0), 0.3),
        # so God said
        *place("b2-0.10", "sand", "moses", "pip", staff=True), *who("b2-0.10", "moses", 0.0, -0.40, 0.25, armR=(-0.85, 0.20), sad=0.5, head=(0.20, 0, 0)), *pip("b2-0.10", 0.62, -0.72, -0.4), *thing("b2-0.10", "glow", 0.55, -0.60, 0.0, 0.3, 3.4), ("b2+0.45", "glow", dict(z=1.95, s=1.0), 1.6), ("b2+0.50", "moses", dict(head=(-0.28, 0, 0.35), sad=0.0), 0.5), ("m:rain-0.1", "moses", dict(armL=(-1.4, 0.65), joy=0.5), 0.6), ("b2+0.7", "pip", dict(look=0.9), 0.5),
        *place("m:heaven-0.55", "camp", "moses", "girl", "n1", staff=True), *who("m:heaven-0.55", "moses", -0.05, -0.40, PI - 0.10, armR=(-0.85, 0.20), armL=(-2.4, 0.45), head=(-0.30, 0, 0)), *who("m:heaven-0.55", "girl", 0.55, -0.55, PI + 0.15, head=(-0.30, 0, 0)), *who("m:heaven-0.55", "n1", -0.72, -0.15, PI - 0.25, head=(-0.30, 0, 0)), *thing("m:heaven-0.55", "glow", 0.0, 1.6, 0.0, 1.4, 2.75), ("m:heaven-0.50", "glow", dict(z=2.45, s=2.0), 1.8), *hop("m:heaven+0.5", "girl", 2, 0.06, 0.15),
        # the next morning the ground was white
        *place("b3-0.10", "home", "ben"), *who("b3-0.10", "ben", HX, 0.62, 0.0, arms=(-0.3, 0.1), eyes=1.0), ("b3-0.05", "ben", dict(y=-0.10), 0.95), ("b3+0.55", "ben", dict(arms=(-2.75, 0.50), head=(-0.25, 0, 0)), 0.45), ("m:ground-0.15", "ben", dict(eyes=0.0, head=(0.30, 0, 0)), 0.2), ("m:ground+0.10", "ben", dict(arms=(-0.9, 0.95), lean=0.10, z=0.10), 0.16), ("m:ground+0.26", "ben", dict(z=0.0), 0.16), ("m:white-0.05", "ben", dict(head=(0.25, 0, 0.55)), 0.25), ("m:white+0.35", "ben", dict(head=(0.25, 0, -0.55)), 0.35), ("m:white+0.80", "ben", dict(head=(-0.05, 0, 0), joy=1.0, arms=(-1.2, 0.85)), 0.25),
        *place("m:flakes-0.20", "white", "girl", "pip"), *who("m:flakes-0.20", "girl", -0.12, -0.30, 0.25, kneel=0.8, armL=(-0.9, 0.0), head=(0.30, 0, 0)), *pip("m:flakes-0.20", 0.58, -0.48, -0.75, look=-0.6), ("m:flakes-0.20", "flk", dict(vis=1.0, hold="girl.L", x=0.0, y=-0.03, z=0.0, s=1.0), 0.04), ("m:flakes+0.55", "girl", dict(kneel=0.0, armL=(-1.35, -0.10), head=(0.05, 0, 0)), 0.45), ("m:sweet-0.45", "girl", dict(armL=(-2.05, -0.62)), 0.35), ("m:sweet-0.05", "flk", dict(vis=0.0), 0.04), ("m:sweet+0.15", "girl", dict(armL=(-0.5, 0.2), eyes=1.0), 0.3), *nod("m:sweet+0.2", "girl", 4, 0.10), ("m:honey-0.05", "girl", dict(eyes=0.0, joy=1.0, arms=(-2.3, 0.45)), 0.2), *hop("m:honey+0.0", "girl", 3, 0.10, 0.15), *hop("m:honey+0.2", "pip", 2, 0.08, 0.15),
        # what is it?
        *place("b4-0.10", "white", "n1", "ben", "n3"), *who("b4-0.10", "n1", -0.64, -0.35, 0.10, arms=(-1.0, -0.12), head=(0.30, 0, 0)), *who("b4-0.10", "ben", 0.0, -0.45, 0.0, arms=(-1.0, -0.12), head=(0.30, 0, 0)), *who("b4-0.10", "n3", 0.64, -0.35, -0.10, arms=(-1.0, -0.12), head=(0.30, 0, 0)), *[k for i, n in enumerate(("n1", "ben", "n3")) for k in [("b4-0.10", f"f{i + 1}", dict(vis=1.0, hold=f"{n}.robe", x=0.0, y=-0.36, z=0.66, s=1.3), 0.04)]],
        ("m:what+0.10", "n1", dict(head=(0.05, 0.10, 0.75)), 0.25), ("m:what+0.55", "ben", dict(head=(0.05, 0.10, 0.75)), 0.25), ("m:what+1.00", "n3", dict(head=(0.0, 0.14, 0.0), arms=(-0.95, 0.70)), 0.25), ("m:what+1.00", "f3", dict(vis=0.0), 0.04), *shake("m:what+1.35", "n3", 5, 0.20, 0.13), ("m:asked+0.95", "n1", dict(head=(-0.05, -0.12, 0.0)), 0.3), ("m:asked+1.10", "ben", dict(head=(-0.05, 0.12, 0.0)), 0.3),
        *place("m:name-0.45", "white", "ben", "girl", "pip"), *who("m:name-0.45", "ben", -0.32, -0.40, 0.15, arms=(-0.95, -0.12), joy=1.0), *who("m:name-0.45", "girl", 0.42, -0.45, -0.25, arms=(-1.1, 0.3), joy=0.6), *pip("m:name-0.45", 0.95, -0.80, -0.6), *basket("m:name-0.45", "", 0, 0, 0, 1.0, "ben"), ("m:manna-0.15", "ben", dict(z=0.08, head=(-0.12, 0.10, 0)), 0.15), ("m:manna+0.0", "ben", dict(z=0.0), 0.15), *hop("m:manna+0.15", "girl", 3, 0.08, 0.15), ("m:manna-0.1", "girl", dict(arms=(-2.3, 0.45), joy=1.0), 0.2),
        # one rule
        *place("b5-0.10", "white", "moses", "ben", "n1", staff=True), *who("b5-0.10", "moses", 0.0, 0.30, 0.0, armR=(-0.85, 0.20)), *who("b5-0.10", "ben", -0.62, -0.50, PI - 0.85, armL="down"), *who("b5-0.10", "n1", 0.62, -0.50, PI + 0.85), ("m:rule-0.25", "moses", dict(armL=(-2.55, 0.40), head=(-0.05, 0, 0)), 0.3), ("m:rule+0.5", "moses", dict(head=(0.08, 0, -0.35)), 0.3), ("m:rule+1.0", "moses", dict(head=(0.08, 0, 0.35)), 0.35), *nod("m:rule+0.7", "ben", 8, 0.18, 0.12),
        *place("m:today-0.65", "white", "moses", "n1"), *who("m:today-0.65", "moses", -0.46, -0.22, PI2 - 0.55, armL=(-0.6, 0.15)), *who("m:today-0.65", "n1", 0.42, -0.10, -PI2 + 0.80, arms=(-0.6, 0.0), head=(0.20, 0, 0)), *basket("m:today-0.65", "", 0.08, -0.72, 0.0, 0.3), ("m:today-0.60", "heap", dict(s=1.0, z=0.105), 0.6), ("m:today+0.05", "moses", dict(armL=(-1.35, -0.10), head=(0.05, 0, 0)), 0.2), ("m:today+0.15", "n1", dict(arms=(-0.9, 0.7), z=0.0, lean=0.06), 0.2), *nod("m:today+0.45", "n1", 4, 0.18),
        *place("m:save-0.32", "white", "moses", "ben"), *who("m:save-0.32", "moses", 0.52, -0.10, -PI2 + 0.40, armR=(-1.75, 0.10)), *[(f"m:save+{0.0 + 0.16 * i:.2f}", "moses", dict(armR=(-1.75, 0.42 if i % 2 == 0 else -0.05)), 0.15) for i in range(7)], *who("m:save-0.32", "ben", -0.36, -0.42, PI2 - 0.15, armL=(0.62, 0.05), head=(0, 0, 0)), ("m:save-0.32", "crock", dict(vis=1.0, hold="ben.robe", x=0.06, y=0.40, z=0.36, s=0.85), 0.04), ("m:save-0.32", "lid", dict(vis=1.0, hold="ben.robe", x=0.06, y=0.40, z=0.549, rx=0.0, s=0.85), 0.04), *shake("m:save+0.0", "moses", 7, 0.26, 0.14), *nod("m:tomorrow+0.10", "ben", 6, 0.20, 0.10), ("m:tomorrow+0.85", "ben", dict(head=(0.0, 0.05, -0.95), joy=0.4), 0.22),
        # but some of them hid a little
        *place("b6-0.10", "inside", "ben", things=("lamp", "flame")), *thing("b6-0.10", "lamp", 0.10, -0.62, 0.0, 1.0, 0.03), *thing("b6-0.10", "flame", 0.10, -0.70, 0.0, 1.0, 0.06), *who("b6-0.10", "ben", -1.05, -0.35, PI2 - 0.30, arms=(-0.95, -0.15), lean=-0.12), *jar("b6-0.10", "ben"), ("b6+0.0", "ben", dict(x=-0.52, y=-0.40, walk=0.0), 1.9), *[(f"b6+{0.0 + 0.32 * i:.2f}", "ben", dict(z=0.07 if i % 2 == 0 else 0.0), 0.30) for i in range(6)], ("m:hid+0.35", "ben", dict(head=(0, 0, -0.9)), 0.25), ("m:hid+0.85", "ben", dict(head=(0, 0, 0.8)), 0.3),
        *place("m:know-0.25", "inside", "ben", things=("lamp", "flame", "cover")), *thing("m:know-0.25", "lamp", 0.22, -0.62, 0.0, 1.0, 0.03), *thing("m:know-0.25", "flame", 0.22, -0.70, 0.0, 1.0, 0.06), *jar("m:know-0.25", None, 0.42, 0.33, 0.262), *who("m:know-0.25", "ben", -0.28, -0.28, PI2 + 0.05, arms=(-1.35, -0.05), lean=-0.10), *thing("m:know-0.25", "cover", 0.44, 0.33, 0.0, 1.0, 0.95), ("m:know-0.15", "cover", dict(z=0.262), 0.55), ("m:know+0.60", "ben", dict(face=0.10, lean=0.0, arms=(-0.4, 0.1), head=(0, 0, 0)), 0.35), ("m:just-0.15", "ben", dict(armL=(-2.05, -0.62), head=(0.08, 0.10, 0), joy=0.6), 0.3), ("m:just+0.85", "ben", dict(armL=(-0.6, 0.3), head=(0.0, 0, 0.6)), 0.3),
        # and in the morning... worms
        *place("b7-0.10", "inside", "ben"), *jar("b7-0.10", None, 0.42, 0.30, 0.262), *who("b7-0.10", "ben", -0.32, -0.32, 0.25, arms=(-2.75, 0.45), head=(-0.15, 0, 0), eyes=1.0), ("b7+0.55", "ben", dict(arms=(-0.4, 0.15), eyes=0.0, head=(0, 0, 0), face=PI2 - 0.55, joy=0.6), 0.35), *[(f"m:worms+{-0.80 + 0.07 * i:.2f}", "lid", dict(z=0.262 + 0.222 + (0.028 if i % 2 == 0 else 0.0), ry=0.14 if i % 4 == 0 else (-0.14 if i % 4 == 2 else 0.0)), 0.06) for i in range(10)], ("m:worms-0.55", "ben", dict(lean=-0.18, head=(0.22, 0, 0.2)), 0.3),
        *thing("m:worms-0.10", "worms", 0.42, 0.30, 0.0, 1.0, 0.262 + 0.20, look=0.0), ("m:worms-0.06", "worms", dict(look=1.0), 0.45), ("m:worms-0.10", "lid", dict(z=1.25, x=0.80, ry=2.4), 0.26), ("m:worms+0.16", "lid", dict(z=0.31, x=0.98, y=0.30, ry=2 * PI), 0.26), ("m:worms+0.02", "ben", dict(z=0.24, x=-0.52, lean=0.20, arms=(-2.3, 0.75), joy=0.0, head=(-0.1, 0, 0.2)), 0.20), ("m:worms+0.22", "ben", dict(z=0.0), 0.18), *[(f"m:worms+{0.50 + 0.08 * i:.2f}", "ben", dict(x=-0.535 if i % 2 == 0 else -0.505), 0.08) for i in range(14)], ("m:worms+1.2", "ben", dict(armL=(-2.0, -0.45), armR=(-0.6, 0.4), head=(0.0, 0.0, -0.45)), 0.3),
        *place("m:smell-1.25", "dry", "ben", "n1", "n3", "pip", things=("stink",)), *who("m:smell-1.25", "ben", 0.0, -0.10, 0.0, arms=(-1.0, -0.12), lean=0.14, head=(-0.12, 0, 0.60), sad=0.8), *jar("m:smell-1.25", "ben", lid=False), ("m:smell-1.25", "crock", dict(y=-0.50, z=0.36), 0.04), ("m:smell-1.25", "worms", dict(vis=1.0, hold="ben.robe", x=0.0, y=-0.50, z=0.56, s=1.0, look=1.0), 0.04), ("m:smell-1.25", "stink", dict(vis=1.0, hold="ben.robe", x=0.0, y=-0.52, z=0.78, s=1.15), 0.04), *who("m:smell-1.25", "n1", -0.80, -0.55, PI2 - 0.55, armL=(-2.05, -0.62), lean=0.10, sad=0.5), *who("m:smell-1.25", "n3", 0.80, -0.55, -PI2 + 0.55, armR=(-2.05, -0.62), lean=0.10, sad=0.5), *pip("m:smell-1.25", -0.42, -1.02, 0.5), ("m:smell-0.45", "pip", dict(look=0.7), 0.3), ("m:smell+0.05", "pip", dict(lie=1.0, x=-0.40, z=0.10), 0.25), *shake("m:smell-0.6", "n1", 8, 0.16, 0.14), ("m:smell+0.15", "n3", dict(face=PI2 - 0.4, head=(0.1, 0, 0)), 0.4),
        # he was not being stingy
        *place("b8-0.10", "dry", "moses", "ben"), *who("b8-0.10", "moses", 0.36, -0.40, -0.35, armR=(-0.55, 0.30)), *who("b8-0.10", "ben", -0.36, -0.42, 0.25, sad=0.9, head=(0.30, 0, 0), arms=(-0.5, -0.05)), ("b8+0.35", "moses", dict(armL=(-0.75, 0.95), head=(0.05, 0, -0.45)), 0.4), *shake("m:stingy-0.2", "moses", 5, 0.18, 0.14), ("m:stingy+0.5", "ben", dict(head=(0.05, 0, 0.5), sad=0.4), 0.5),
        *place("m:trust-0.85", "dry", "moses", "ben"), *who("m:trust-0.85", "moses", 0.36, -0.30, PI + 0.35, armL=(-2.30, 0.80), head=(-0.25, 0, 0)), *who("m:trust-0.85", "ben", -0.36, -0.32, PI - 0.20, sad=0.2, head=(-0.05, 0, 0), arms=(-0.3, 0.05)), ("m:trust+0.0", "ben", dict(head=(-0.30, 0, 0)), 0.5), *thing("m:again-0.1", "fall", 0.0, 0.0), ("m:again+0.35", "ben", dict(arms=(-1.7, 0.70)), 0.5),
        # forty years
        *place("b9-0.10", "white", "girl", "pip", things=("fall",)), *who("b9-0.10", "girl", 0.0, -0.35, 0.15, s=0.95, arms=(-0.95, -0.12), joy=1.0), ("b9-0.10", "bask", dict(vis=1.0, hold="girl.robe", x=0.0, y=-0.31, z=0.24, s=0.85), 0.04), ("b9-0.10", "heap", dict(vis=1.0, hold="girl.robe", x=0.0, y=-0.31, z=0.33, s=0.82), 0.04), *pip("b9-0.10", 0.62, -0.62, -0.5), *hop("b9+0.2", "girl", 3, 0.06, 0.16),
        *place("m:forty-0.58", "white", "lass", things=("fall",)), *who("m:forty-0.58", "lass", 0.0, -0.35, 0.15, arms=(-0.95, -0.12), joy=1.0), *basket("m:forty-0.58", "", 0, 0, 0, 1.0, "lass"), ("m:forty-0.4", "lass", dict(head=(-0.05, 0.12, 0)), 0.3),
        *place("m:forty+0.32", "white", "gran", "boy", things=("fall",)), *who("m:forty+0.32", "gran", -0.10, -0.35, 0.20, s=0.86, arms=(-0.95, -0.12), joy=1.0, lean=-0.10, head=(0.05, 0, 0.1)), *basket("m:forty+0.32", "", 0, 0, 0, 1.0, "gran"), *who("m:forty+0.32", "boy", 0.68, -0.48, -0.55, s=0.95, arms=(-2.0, 0.55), joy=1.0, head=(-0.25, 0, 0)), *hop("m:years+0.0", "boy", 3, 0.09, 0.15), ("m:years+0.5", "gran", dict(head=(0.12, 0.10, 0.55)), 0.35),
        # what are you holding on to?
        *place("b10-0.10", "home", "ben", "pip"), *who("b10-0.10", "ben", 0.0, -0.20, 0.0, arms=(-1.05, -0.30), head=(0.15, 0, 0)), *jar("b10-0.10", "ben", lid=False), *pip("b10-0.10", 0.62, -0.62, -0.5), ("m:holding+0.1", "ben", dict(head=(0.05, 0.10, 0)), 0.4), ("m:just2-0.1", "ben", dict(head=(0.25, 0, -0.15)), 0.35), ("m:show-0.15", "ben", dict(head=(-0.05, 0, 0.0)), 0.3), ("m:tomorrow2+0.25", "crock", dict(rx=PI, z=0.70), 0.45), ("m:tomorrow2+0.85", "crock", dict(rx=PI, z=0.64), 0.12), ("m:tomorrow2+0.97", "crock", dict(z=0.70), 0.12), *thing("m:tomorrow2+1.35", "fall", 0.0, 0.0), ("m:tomorrow2+1.45", "crock", dict(vis=0.0), 0.04), ("m:tomorrow2+1.40", "ben", dict(arms=(-1.35, 0.70), head=(-0.30, 0, 0), joy=1.0), 0.45), ("m:tomorrow2+1.6", "pip", dict(look=0.9), 0.4),
    ],
    shots=[
        ("m:bread+0.45", (0.02, 0.0, 0.92), -90, 6, 5.4, 45, 0.16),
        ("b1-0.10", (0.06, -0.3, 0.62), -90, 5, 3.4, 46, 0.10),
        ("m:food-0.42", (0.02, -0.2, 0.86), -90, 4, 5.0, 45, 0.08),
        ("m:stores-0.42", (0.0, -0.3, 0.88), -90, 4, 3.6, 46, 0.08),
        ("m:whole-0.35", (0.0, -0.1, 0.72), -90, 4, 5.0, 45, 0.06),
        ("b2-0.10", (0.0, -0.1, 0.78), -90, 5, 4.9, 45, 0.12),
        ("m:heaven-0.55", (0.18, -0.3, 0.98), -90, 0, 4.2, 45, 0.10),
        ("b3-0.10", (0.0, 0.3, 1.30), -90, -1, 5.6, 42, 0.10),
        ("m:flakes-0.20", (0.0, 0.1, 0.80), -90, 7, 5.0, 45, 0.12),
        ("b4-0.10", (0.12, -0.3, 0.50), -90, 7, 3.4, 46, 0.12),
        ("m:name-0.45", (0.0, -0.3, 0.84), -90, 4, 4.5, 45, 0.08),
        ("b5-0.10", (0.12, -0.3, 0.72), -90, 5, 4.4, 45, 0.10),
        ("m:today-0.65", (0.0, 0.0, 0.84), -90, 6, 4.8, 45, 0.10),
        ("m:save-0.32", (0.0, -0.4, 0.58), -90, 8, 4.2, 45, 0.10),
        ("b6-0.10", (0.02, -0.2, 0.78), -90, 4, 4.4, 45, 0.08),
        ("m:know-0.25", (-0.22, 0.0, 0.66), -90, 5, 4.2, 45, 0.08),
        ("b7-0.10", (0.04, 0.0, 0.68), -90, 5, 3.8, 46, 0.12),
        ("m:worms+0.36", (0.06, 0.0, 0.68), -90, 5, 3.9, 46, 0.12),
        ("m:smell-1.25", (0.42, 0.28, 0.50), -90, 6, 1.75, 46, 0.14),
        ("b8-0.10", (0.02, -0.4, 0.62), -90, 5, 5.0, 45, 0.08),
        ("m:trust-0.85", (0.0, -0.3, 0.74), -90, 4, 4.0, 46, 0.08),
        ("b9-0.10", (0.0, -0.1, 1.05), -90, 0, 5.0, 45, 0.12),
        ("m:forty-0.58", (0.05, -0.3, 0.72), -90, 5, 4.2, 46, 0.06),
        ("m:forty+0.32", (0.05, -0.3, 0.72), -90, 5, 4.2, 46, 0.06),
        ("b10-0.10", (0.10, -0.3, 0.72), -90, 5, 4.2, 46, 0.06),
        (None, (0.05, -0.1, 0.86), -90, 5, 4.6, 45, 0.12),
    ],
    sfx=[("0.05", "sparkle.wav", 0.10), ("m:sky+0.05", "ding.wav", 0.06), ("m:food-0.30", "knock.wav", 0.06), ("m:stores-0.35", "wind_mighty.wav", 0.05), ("b2+0.45", "sparkle.wav", 0.10), ("m:ground+0.10", "boing.wav", 0.06), ("m:honey-0.05", "ding.wav", 0.07), ("m:manna-0.10", "sparkle.wav", 0.09), ("m:rule-0.25", "ding.wav", 0.06), ("m:worms-0.80", "knock.wav", 0.05), ("m:worms-0.10", "puff.wav", 0.12), ("m:worms-0.02", "boing.wav", 0.09), ("m:worms+0.42", "clonk.wav", 0.09), ("m:smell+0.08", "slide-down.wav", 0.07), ("m:smell+0.30", "clonk.wav", 0.06),
         ("m:again-0.10", "sparkle.wav", 0.10), ("m:forty-0.58", "ding.wav", 0.05), ("m:forty+0.32", "ding.wav", 0.05), ("m:tomorrow2+0.85", "clonk.wav", 0.05), ("m:tomorrow2+1.40", "sparkle.wav", 0.09)],
)

if __name__ == "__main__":
    stage.main(EP)
