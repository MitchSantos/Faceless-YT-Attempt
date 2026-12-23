"""Little Lamb Stories EP40: Naaman, the general who was told to take a bath (2 Kings 5:1-14). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2, PI = math.pi / 2, math.pi
NX, NY = -0.62, 0.45                         # Elisha's house: the middle of its doorway
HINGE = (NX - 0.34, NY - 0.02)
SHUT, OPEN = 0.0, -1.95
RY = 0.55                                    # the middle of the river
NR = 0.18                                    # where he stands in it
SETS = dict(home=("hall",), city=("gate",), door=("house", "leaf"), jordan=("jordan", "ra", "rb", "rc"), blue=("river", "pa", "pb", "pc"), open=())
WHO = ("naaman", "girl", "wife", "elisha", "helper", "s1", "s2", "doc1", "doc2", "pip")
THINGS = ("frog", "splash", "ring", "towel", "boulder", "sack1", "sack2", "h1", "h2", "h3", "cart", "sq1", "sq2", "steamL", "steamR", "glow", "jar1", "jar2")
KIT = dict(plate=0.0, helmet=1.205, cape=0.88)   # what he wears, by height


def arm(d, ch):
    """`arms` sets both; a single armL or armR wins over it."""
    a = ch.get("arms", d.pop("arms", "down"))
    q = dict(d, **ch)
    q.pop("arms", None)
    return dict(q, armL=ch.get("armL", a), armR=ch.get("armR", a))


def who(t, n, x, y, face=0.0, s=0.94, **ch):
    return [(t, n, arm(dict(x=x, y=y, z=0.0, s=s, face=face, kneel=0.0, lean=0.0, arms="down", head=(0, 0, 0), joy=0.0, sad=0.0, eyes=0.0, proud=0.0, wave=0.0, hold=None), ch), 0.04)]


def thing(t, n, x, y, rz=0.0, s=1.0, z=0.0, **ch):
    return [(t, n, {**dict(vis=1.0, x=x, y=y, z=z, rz=rz, rx=0.0, ry=0.0, s=s, hold=None, look=0.0, wave=0.0), **ch}, 0.04)]


def suit(t, *on):
    """What Naaman is wearing: plate, helmet, cape."""
    return [(t, k, dict(vis=1.0 if k in on else 0.0, hold="naaman.robe", x=0.0, y=0.02 if k == "helmet" else 0.0, z=z, rx=0.0, ry=0.0, s=1.0), 0.04) for k, z in KIT.items()]


def place(t, where, *people, **more):
    """Cut to one of the places; everybody and everything that is not named goes."""
    up = set(SETS[where]) | set(more.get("things", ()))
    q = [(t, n, dict(vis=1.0 if n in up else 0.0), 0.04) for n in {n for v in SETS.values() for n in v} | set(THINGS)]
    q += [(t, n, dict(s=0.0, hold=None), 0.04) for n in WHO if n not in people] + [(t, "leaf", dict(rz=SHUT), 0.04)]
    return q + suit(t, *(more.get("on", ("plate", "helmet", "cape")) if "naaman" in people else ()))


def shake(t, n, k=6, a=0.30, dt=0.13):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(0.03, 0, a if i % 2 == 0 else -a)), dt) for i in range(k)] + [(f"{t}+{dt * k:.2f}", n, dict(head=(0, 0, 0)), dt)]


def nod(t, n, k=6, a=0.20, dt=0.12):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(a if i % 2 == 0 else -0.05, 0, 0)), dt) for i in range(k)]


def hop(t, n, k=4, h=0.10, dt=0.16, z=0.0):
    return [(f"{t}+{dt * i:.2f}", n, dict(z=z + (h if i % 2 == 0 else 0.0)), dt) for i in range(2 * k)]


def each_of(names, fn):
    return [k for i, n in enumerate(names) for k in fn(i, n)]


def fume(t, until):
    """Steam out of both ears."""
    return [(t, n, dict(vis=1.0, hold="naaman.robe", x=sx * 0.27, y=0.03, z=1.10, s=1.0), 0.04) for n, sx in (("steamL", -1), ("steamR", 1))] + [(until, n, dict(vis=0.0), 0.04) for n in ("steamL", "steamR")]


def dip(m, up=0.42, z=-0.52, down=0.20, lift=0.16, **ch):
    """Down into the mud and up again."""
    q = [(f"{m}-0.14", "naaman", dict(z=-1.42, arms=(-0.4, 0.1), eyes=1.0), down), (f"{m}+0.00", "splash", dict(vis=1.0, x=0.0, y=NR, z=0.03, s=0.25), 0.04), (f"{m}+0.02", "splash", dict(s=0.85), 0.16), (f"{m}+0.20", "splash", dict(s=0.0), 0.20)]
    q += [(f"{m}+{up:.2f}", "naaman", dict(z=z, eyes=1.0), lift), (f"{m}+{up + 0.03:.2f}", "splash", dict(vis=1.0, s=0.2), 0.04), (f"{m}+{up + 0.05:.2f}", "splash", dict(s=0.62), 0.14), (f"{m}+{up + 0.20:.2f}", "splash", dict(s=0.0), 0.18)]
    return q + ([(f"{m}+{up + 0.16:.2f}", "naaman", dict(dict(eyes=0.0), **ch), 0.16)] if ch or True else [])


def ripples(t, n, dt=0.24):
    return [(f"{t}+{dt * i:.2f}", "ring", dict(vis=1.0, x=0.0, y=NR, z=0.035, s=0.95 if i % 2 else 1.22), dt) for i in range(n)]


def machinery(st, t):
    """The patches on his skin, legs that trot, wheels that turn, the steam, and the frog's throat."""
    P = st.P
    if not hasattr(st, "K"):
        st.K = dict(sores=P.wear_sores(st.A["sores"]["root"], st.A["naaman"], stage.W), wisp={n: [o for o in st.family(st.A[n]["root"]) if "_wisp" in o.name] for n in ("steamL", "steamR")}, throat=next(o for o in st.family(st.A["frog"]["root"]) if "_throat" in o.name))
        st.K["th"] = tuple(st.K["throat"].scale)
    u = max(1e-3, st.state["sores"]["look"])
    for o in st.K["sores"]:
        o.scale = [q * u for q in o["s"]]
    for i, n in enumerate(("h1", "h2", "h3")):
        c = st.state[n]
        P.horse_pose(st.A[n]["root"], t, run=c["walk"], nod=c["look"], rear=0.0, ph=i * 2.1)
    c = st.state["h1"]
    f = c["rz"] + c["face"]
    P.roll_wheels(st.A["cart"]["root"], (c["x"] * math.sin(f) - c["y"] * math.cos(f)) / max(0.2, c["s"]))
    for n, sx in (("steamL", -1), ("steamR", 1)):
        for o in st.K["wisp"][n]:
            u = (1.5 * t + o["ph"]) % 1.0
            o.location = (sx * 0.42 * u, o["y"] * u, 0.02 + 0.5 * o["x"] * u + 0.14 * u * u)
            o.scale = (max(1e-3, (0.45 + 1.0 * u) * min(1.0, 6 * u) * (1 - u) ** 0.6),) * 3
    b = 1 + 0.22 * max(0.0, math.sin(5.2 * t)) ** 2
    st.K["throat"].scale = [q * b for q in st.K["th"]]


ALL = ("plate", "helmet", "cape")
EP = dict(
    slug="naaman", title="SEVEN BATHS", ref="2 Kings 5:1-14",
    verse=["\u201cWash, and be clean.\u201d"],
    verse_ref="2 KINGS 5:13 (KJV)",
    vo=dict(
        text=("A great general was told to take a bath... and he was furious.\n"
              "His name was Naaman. He won every battle. But under his armor, he was sick. A skin disease nobody could heal.\n"
              "Then a little servant girl spoke up. \"There's a prophet in Israel. He could help.\"\n"
              "So Naaman went, with horses and chariots and bags of silver, and stopped at Elisha's door.\n"
              "Elisha didn't even come out. He just sent a message. \"Go wash in the Jordan River. Seven times.\"\n"
              "\"That muddy little river?\" said Naaman. \"We have better rivers at home!\" And he stormed off.\n"
              "But his servants said, \"Sir... if he had asked you to do something hard, you would have done it.\"\n"
              "So the great general took off his armor, and walked into the mud.\n"
              "One. Two. Three. Four. Five... Six.\n"
              "Nothing.\n"
              "Seven.\n"
              "And his skin was as smooth as a child's.\n"
              "He almost missed his miracle... because it looked too easy.\n"
              "Would you have gone in the seventh time?"),
        beats=["A great", "His name", "Then a", "So Naaman", "Elisha didn't", "\"That muddy", "But his", "So the", "One.", "Nothing.", "Seven.", "And his skin", "He almost", "Would you"],
        marks={"bath": "a bath", "furious": "furious", "naaman": "Naaman", "won": "He won", "under": "under", "sick": "sick", "skin0": "A skin", "nobody": "nobody", "girl": "servant girl", "prophet": "a prophet", "help": "could help", "horses": "horses", "bags": "bags", "stopped": "stopped", "door": "door", "even": "even", "message": "a message", "go": "Go wash", "seven0": "Seven times", "muddy": "muddy",
               "better": "better", "stormed": "stormed", "servants": "servants", "sir": "Sir", "hard": "something hard", "done": "done it", "took": "took off", "walked": "walked", "one": "One.", "two": "Two.", "three": "Three.", "four": "Four.", "five": "Five", "six": "Six", "nothing": "Nothing", "seven": "Seven.", "smooth": "smooth", "child": "child's", "missed": "missed", "easy": "too easy", "seventh": "seventh"},
        hold=3.6),
    music=dict(sad="m:under", resolve="b11"),
    endcard_at="b13-0.1",
    each=machinery, push=False, hands=False,
    mood=[("0", "story", 0.04), ("m:under-0.15", "dusk", 0.04), ("b3-0.10", "story", 0.04), ("m:nothing-0.1", "dusk", 0.7), ("m:seven+0.75", "story", 0.6)],
    labels=[("m:won+0.25", "m:won+1.55", "BATTLES LOST: 0"), ("m:seven0-0.05", "m:seven0+1.05", "7x"), *[(f"m:{w}-0.05", f"m:{w}+0.62", str(i + 1)) for i, w in enumerate(("one", "two", "three", "four", "five", "six"))], ("m:seven-0.05", "m:seven+0.95", "7")],
    clip_ok=[(n, "*") for n in ("plate", "helmet", "cape", "sores", "splash", "ring", "steamL", "steamR", "glow", "towel", "jordan", "river", "cart", "frog", "jar1", "jar2")] + [("house", "leaf")],
    set=dict(road=False, hills=8, stones=8, trees=[(-3.7, 2.8, 0.9), (3.8, 2.5, 0.9)], sun=(2.3, 4.4, 3.1), clouds=[(1.3, 4.1, 4.9, 0.8), (-1.7, 4.1, 5.2, 0.8)], clear=[(-3.4, 3.4, -2.4, 3.0)]),
    cast=dict(
        naaman=dict(preset="man4", robe=(0.84, 0.77, 0.64), skin=(0.60, 0.40, 0.26), hair=(0.13, 0.09, 0.06), beard=True, brows=True),
        girl=dict(preset="girl", robe=(0.36, 0.54, 0.52), brows=True, s=0.0), wife=dict(preset="woman2", s=0.0), elisha=dict(preset="elder", robe=(0.56, 0.40, 0.27), cloth=(0.90, 0.84, 0.72), sash=(0.38, 0.24, 0.15), s=0.0),
        helper=dict(preset="man4", robe=(0.28, 0.46, 0.44), hair=(0.15, 0.09, 0.05), beard=False, brows=True, sash=(0.82, 0.62, 0.30), s=0.0),
        s1=dict(preset="man4", robe=(0.60, 0.34, 0.24), hair=(0.20, 0.12, 0.07), beard=False, brows=True, sash=(0.82, 0.62, 0.30), s=0.0), s2=dict(preset="man1", robe=(0.60, 0.34, 0.24), cloth=(0.86, 0.72, 0.46), brows=True, s=0.0),
        doc1=dict(preset="elder", robe=(0.40, 0.44, 0.60), cloth=(0.84, 0.78, 0.62), s=0.0), doc2=dict(preset="man2", robe=(0.56, 0.36, 0.50), cloth=(0.86, 0.66, 0.40), beard=True, s=0.0),
        pip=dict(kind="pip", x=1.05, y=-1.25, face=-0.5, s=0.0),
    ),
    props=dict(
        hall=dict(kind="hall", x=0.0, y=0.95, vis=0.0), gate=dict(kind="gate", x=0.0, y=0.95, vis=0.0), house=dict(kind="wedhouse", x=NX, y=NY, vis=0.0, args=dict(w=2.4, d=1.35, h=1.62, garland=False)), leaf=dict(kind="doorleaf", x=HINGE[0], y=HINGE[1], vis=0.0, args=dict(w=0.68, h=1.28)),
        jordan=dict(kind="jordan", x=0.0, y=RY, vis=0.0), ra=dict(kind="reeds", x=-1.55, y=1.72, vis=0.0), rb=dict(kind="reeds", x=1.45, y=1.80, vis=0.0, args=dict(count=12, h=0.95)), rc=dict(kind="reeds", x=-0.55, y=1.95, vis=0.0, args=dict(count=7, h=0.7)),
        river=dict(kind="river", x=0.0, y=0.95, vis=0.0), pa=dict(kind="palm", x=-1.35, y=2.25, vis=0.0), pb=dict(kind="palm", x=1.40, y=2.30, s=1.1, vis=0.0), pc=dict(kind="palm", x=2.55, y=2.1, s=0.85, vis=0.0),
        plate=dict(kind="plate", hold="naaman.robe"), helmet=dict(kind="helmet", hold="naaman.robe", y=0.02, z=1.205), cape=dict(kind="cloak", hold="naaman.robe", z=0.88, args=dict(col=(0.62, 0.13, 0.11))), sores=dict(kind="sores", look=0.0),
        h1=dict(kind="horse", vis=0.0), h2=dict(kind="horse", vis=0.0, args=dict(coat="grey")), h3=dict(kind="horse", vis=0.0, args=dict(coat="black")), cart=dict(kind="chariot", vis=0.0),
        sq1=dict(kind="squad", vis=0.0, args=dict(count=5, gap=0.52)), sq2=dict(kind="squad", vis=0.0, args=dict(count=6, gap=0.52)), sack1=dict(kind="sack", vis=0.0), sack2=dict(kind="sack", vis=0.0),
        frog=dict(kind="frog", vis=0.0), splash=dict(kind="mudsplash", vis=0.0), ring=dict(kind="mudring", vis=0.0), towel=dict(kind="towel", vis=0.0), boulder=dict(kind="boulder", vis=0.0, args=dict(r=0.52)), steamL=dict(kind="fume", vis=0.0), steamR=dict(kind="fume", vis=0.0),
        glow=dict(kind="glow", vis=0.0, args=dict(power=26.0, r=0.42, count=34, size=0.35)), jar1=dict(kind="oiljar", vis=0.0), jar2=dict(kind="oiljar", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=22.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        ("0", "sores", dict(look=0.0), 0.04),
        # the hook: a general... a bath... furious
        *place("0", "door", "naaman", things=("sq1", "sq2")), *who("0", "naaman", 0.20, -0.55, 0.0, arms="hips", proud=1.0), *thing("0", "sq1", 0.95, 0.62, 0.0, 0.92), *thing("0", "sq2", 0.72, 1.25, 0.0, 0.92), ("0.25", "naaman", dict(head=(-0.05, 0, 0.35)), 0.5), ("0.85", "naaman", dict(head=(-0.05, 0, -0.35)), 0.6),
        ("m:bath-0.55", "helper", arm(dict(x=NX - 0.10, y=NY - 0.75, z=0.0, s=0.90, face=PI2 - 0.35, lean=0.0, head=(0, 0, 0), joy=1.0), dict(arms=(-1.15, 0.05))), 0.04), ("m:bath-0.60", "leaf", dict(rz=OPEN), 0.04), ("m:bath-0.50", "helper", dict(x=-0.42, y=-0.62), 0.45), *[("m:bath-0.55", "towel", dict(vis=1.0, hold="helper.robe", x=0.0, y=-0.44, z=0.72, face=0.0, s=1.0), 0.04)],
        ("m:bath+0.10", "naaman", dict(face=-PI2 + 0.55, head=(0.22, 0, 0), proud=0.0), 0.30), *nod("m:bath+0.45", "helper", 5, 0.22),
        ("m:furious-0.35", "helper", dict(s=0.0), 0.04), ("m:furious-0.35", "towel", dict(vis=0.0), 0.04), *who("m:furious-0.35", "naaman", 0.20, -0.55, 0.0, arms=(-0.35, 0.55), head=(0.16, 0, 0)), *fume("m:furious-0.05", "b1-0.10"), *[(f"m:furious+{-0.05 + 0.08 * i:.2f}", "naaman", dict(rz=0.0, x=0.20 + (0.012 if i % 2 else -0.012)), 0.08) for i in range(18)], ("m:furious-0.05", "naaman", dict(arms=(-1.9, 0.55)), 0.18),
        # he won every battle
        *place("b1-0.10", "city", "naaman", "s1", things=("h1", "cart", "sq2")), *thing("b1-0.10", "h1", 0.05, -1.05, PI2 - 0.12, 0.92, walk=0.6), *thing("b1-0.10", "cart", 0.0, 0.0, 0.0, 1.0, hold="h1.robe"), *who("b1-0.10", "naaman", 0.0, 1.10, 0.0, z=0.455, s=0.96, armL="hips", armR=(-2.4, 0.3), joy=1.0, wave=0.6, hold="h1.robe"), ("b1-0.06", "h1", dict(x=1.62, y=-1.24), 2.6), *thing("b1-0.10", "sq2", -0.05, 0.05, 0.0, 0.92),
        *place("m:won-0.10", "open", "naaman", things=("sq1", "sq2")), *who("m:won-0.10", "naaman", 0.0, -0.55, 0.0, arms="hips", proud=1.0, joy=0.6), *thing("m:won-0.10", "sq1", -0.02, 0.30, 0.0, 0.92), *thing("m:won-0.10", "sq2", 0.03, 0.95, 0.0, 0.92), ("m:won+0.35", "naaman", dict(armR=(-2.8, 0.25), joy=1.0), 0.25), *hop("m:won+0.45", "sq1", 4, 0.06, 0.16), *hop("m:won+0.53", "sq2", 4, 0.06, 0.16),
        # but under his armour...
        *place("m:under-0.15", "home", "naaman"), ("m:under-0.15", "sores", dict(look=1.0), 0.04), *who("m:under-0.15", "naaman", 0.0, 0.05, 0.0, arms=(-0.2, 0.05), sad=0.4), ("m:under+0.05", "naaman", dict(arms=(-2.75, 0.10)), 0.4), ("m:under+0.50", "helmet", dict(z=1.44, y=0.0), 0.35), ("m:under+0.50", "naaman", dict(arms=(-3.0, 0.12)), 0.35), ("m:under+0.92", "helmet", dict(vis=0.0), 0.04), ("m:under+0.92", "cape", dict(vis=0.0), 0.04), ("m:under+0.92", "plate", dict(vis=0.0), 0.04),
        ("m:under+0.92", "naaman", dict(arms=(-0.9, -0.05), head=(0.30, 0, 0), sad=1.0), 0.04), ("m:sick+0.1", "naaman", dict(armL=(-1.35, -0.10), head=(0.24, 0, -0.35)), 0.5),
        *place("m:skin0-0.12", "home", "naaman", "doc1", "doc2", on=()), *who("m:skin0-0.12", "naaman", 0.0, 0.02, 0.0, armL=(-1.35, 0.55), armR=(-0.35, 0.2), sad=1.0, head=(0.05, 0, 0.0)), *who("m:skin0-0.12", "doc1", -0.86, -0.10, PI2 - 0.50, lean=0.16, armL=(-0.9, 0.1), head=(0.10, 0, 0)), *who("m:skin0-0.12", "doc2", 0.86, 0.06, -PI2 + 0.50, armR=(-1.1, 0.0)), *shake("m:nobody-0.10", "doc1", 7, 0.32, 0.15), *shake("m:nobody+0.05", "doc2", 7, 0.32, 0.15), ("m:nobody+0.2", "naaman", dict(head=(0.40, 0, 0), armL="down"), 0.5),
        # a little servant girl
        *place("b2-0.10", "home", "naaman", "girl", "wife", on=()), *who("b2-0.10", "naaman", -0.55, 0.30, 0.35, kneel=0.75, sad=1.0, head=(0.35, 0, 0), arms=(-0.5, -0.1)), *who("b2-0.10", "wife", -1.02, 0.45, 0.55, sad=0.8, armL=(-1.0, -0.15)), *who("b2-0.10", "girl", 1.15, -0.35, -PI2 + 0.3, s=0.98, arms=(-0.9, -0.1)), ("b2+0.10", "girl", dict(x=0.42, y=-0.32), 1.1), ("m:girl+0.65", "girl", dict(face=-0.75, arms="down", head=(-0.12, 0, 0)), 0.35), ("m:girl+1.0", "girl", dict(armL=(-2.4, 0.25)), 0.25),
        ("m:prophet-0.45", "girl", dict(armL=(-0.8, 0.35), joy=1.0), 0.3), ("m:prophet-0.1", "naaman", dict(head=(-0.05, 0, 0.25), sad=0.3), 0.4), ("m:prophet+0.05", "wife", dict(head=(0.12, 0, 0.35), sad=0.0), 0.4), ("m:prophet+0.75", "girl", dict(armR=(-1.65, 0.70), face=-0.30), 0.35), ("m:help-0.05", "girl", dict(armR="down", armL=(-0.8, 0.2), face=-0.80), 0.35), *nod("m:help+0.2", "girl", 6, 0.20), ("m:help+0.45", "naaman", dict(joy=0.6, sad=0.0, arms=(-0.8, 0.3)), 0.4),
        # horses and chariots and bags of silver
        ("b3-0.10", "sores", dict(look=1.0), 0.04), *place("b3-0.10", "open", "naaman", "s1", "s2", things=("h1", "h2", "h3", "cart")), *thing("b3-0.10", "h1", -1.35, -0.70, PI2, 0.92, walk=1.0), *thing("b3-0.10", "cart", 0.0, 0.0, 0.0, 1.0, hold="h1.robe"), *who("b3-0.10", "naaman", 0.0, 1.10, 0.0, z=0.455, s=0.96, armL=(-1.0, -0.05), armR=(-1.7, 0.1), hold="h1.robe"), ("b3-0.06", "h1", dict(x=0.95), 3.3), *thing("b3-0.10", "h2", -1.95, 0.35, PI2, 0.90, walk=1.0), ("b3-0.06", "h2", dict(x=0.35), 3.3), *thing("b3-0.10", "h3", -3.10, 0.42, PI2, 0.90, walk=1.0), ("b3-0.06", "h3", dict(x=-0.80), 3.3),
        *place("m:bags-0.30", "open", "s1", "s2", things=("sack1", "sack2")), *who("m:bags-0.30", "s1", -0.55, -0.45, PI2 - 0.25, arms=(-1.12, -0.18), lean=-0.10, walk=0.25), *who("m:bags-0.30", "s2", -1.45, -0.40, PI2 - 0.25, arms=(-1.12, -0.18), lean=-0.10, walk=0.25), *[("m:bags-0.30", f"sack{i}", dict(vis=1.0, hold=f"s{i}.robe", x=0.0, y=-0.43, z=0.58, s=1.05), 0.04) for i in (1, 2)], ("m:bags-0.26", "s1", dict(x=0.62, y=-0.62), 1.75), ("m:bags-0.26", "s2", dict(x=-0.28, y=-0.57), 1.75),
        *place("m:stopped-0.35", "door", "naaman", things=("h1", "cart", "sq1")), *thing("m:stopped-0.35", "h1", 1.75, -0.10, -PI2 + 0.30, 0.92), *who("m:stopped-0.35", "naaman", 0.95, -0.62, -PI2 + 0.35, proud=0.6, walk=1.0), *thing("m:stopped-0.35", "sq1", 1.75, 0.95, -0.5, 0.92), ("m:stopped-0.31", "naaman", dict(x=0.02, y=-0.42), 1.0), ("m:stopped+0.70", "naaman", dict(walk=0.0, arms="hips", face=-PI2 - 0.45, proud=1.0), 0.3),
        ("m:door+0.05", "naaman", dict(armL=(-1.55, 0.05)), 0.25), *[(f"m:door+{0.30 + 0.14 * i:.2f}", "naaman", dict(armL=(-1.75 if i % 2 else -1.45, 0.05)), 0.12) for i in range(5)],
        # Elisha did not even come out
        *place("b4-0.10", "door", "naaman", "elisha"), *who("b4-0.10", "naaman", 0.20, -0.62, -PI2 - 0.35, arms="hips", proud=0.6), *who("b4-0.10", "elisha", NX, NY + 0.62, 0.15, joy=0.8), ("m:even-0.55", "leaf", dict(rz=OPEN), 0.45), ("m:even+0.25", "elisha", dict(armL=(-2.3, 0.2), wave=1.0), 0.3), ("m:even+0.45", "naaman", dict(proud=0.0, head=(0.05, 0.12, 0)), 0.4), ("m:even+1.35", "elisha", dict(wave=0.0, armL="down"), 0.2), ("m:even+1.45", "leaf", dict(rz=SHUT), 0.30),
        *place("m:message-0.55", "door", "naaman", "helper"), ("m:message-0.55", "leaf", dict(rz=OPEN), 0.04), *who("m:message-0.55", "helper", NX, NY - 0.30, 0.4, s=0.90, joy=0.8), ("m:message-0.50", "helper", dict(x=-0.62, y=-0.55, face=PI2 - 0.45), 0.75), *who("m:message-0.55", "naaman", 0.32, -0.62, -PI2 + 0.45, arms="hips"), ("m:message+0.45", "helper", dict(lean=-0.30), 0.3), ("m:message+0.85", "helper", dict(lean=0.0), 0.3),
        ("m:go-0.05", "helper", dict(armR=(-1.55, 0.55), head=(0, 0, 0)), 0.3), ("m:go+0.55", "helper", dict(armR=(-1.55, 0.95), armL="down", head=(0, 0, 0.35), face=0.45), 0.4), ("m:go+0.75", "naaman", dict(head=(0, 0, 0.55)), 0.4), ("m:seven0-0.15", "helper", dict(face=0.40, head=(0, 0, 0), arms=(-2.45, 0.30), joy=1.0), 0.3), ("m:seven0+0.15", "naaman", dict(head=(-0.05, 0.12, 0), face=0.15), 0.3), *shake("m:seven0+0.50", "naaman", 7, 0.22, 0.10),
        # that muddy little river?
        *place("b5-0.10", "jordan", things=("frog",)), *thing("b5-0.10", "frog", 0.05, -0.48, 0.25, 1.15, 0.03), *[(f"m:muddy+{0.05 + 0.32 * i:.2f}", "frog", dict(z=0.12 if i % 2 == 0 else 0.03), 0.14) for i in range(4)],
        *place("m:muddy+0.95", "door", "naaman"), *who("m:muddy+0.95", "naaman", 0.10, -0.60, 0.15, armR=(-1.55, 0.60), head=(0.0, 0, 0.3)), ("m:muddy+1.35", "naaman", dict(armR=(-1.35, 0.20), head=(-0.08, 0, -0.1)), 0.3), *shake("m:muddy+1.6", "naaman", 6, 0.26, 0.13), ("m:better-0.75", "naaman", dict(arms=(-1.2, 0.75), head=(0, 0, 0)), 0.25),
        *place("m:better-0.12", "blue", "naaman", things=("glow",)), *who("m:better-0.12", "naaman", -0.05, -0.45, 0.0, armL="hips", armR=(-1.5, 0.85), proud=1.0, joy=1.0), *thing("m:better-0.12", "glow", 0.55, 0.45, 0.0, 1.3, 0.35), ("m:better+0.6", "naaman", dict(armR=(-1.8, 0.60), head=(-0.1, 0, 0.25)), 0.4),
        *place("m:stormed-0.45", "door", "naaman", "s1", "s2"), *who("m:stormed-0.45", "naaman", -0.55, -0.75, PI2 - 0.15, arms=(-0.5, 0.2), lean=-0.10, walk=1.0, head=(0.12, 0, 0)), *fume("m:stormed-0.45", "b6-0.12"), ("m:stormed-0.41", "naaman", dict(x=1.05, y=-0.95), 1.55), *who("m:stormed-0.45", "s1", -1.30, -0.35, PI2 - 0.15, s=0.88, walk=1.0, arms=(-1.2, 0.3)), ("m:stormed-0.20", "s1", dict(x=0.22, y=-0.45), 1.45), *who("m:stormed-0.45", "s2", -1.95, -0.30, PI2 - 0.15, s=0.88, walk=1.0, arms=(-1.2, 0.3)), ("m:stormed-0.10", "s2", dict(x=-0.52, y=-0.35), 1.45),
        # sir... if he had asked you to do something hard
        *place("b6-0.10", "open", "naaman", "s1", "s2"), *who("b6-0.10", "naaman", 0.52, -0.38, PI2 - 0.55, armL=(-0.95, -0.45), armR=(-0.95, -0.45), head=(-0.05, 0, 0.2)), *who("b6-0.10", "s1", -0.30, -0.42, PI2 - 0.55, s=0.88, arms=(-1.0, -0.2), sad=0.3), *who("b6-0.10", "s2", -0.95, -0.22, PI2 - 0.50, s=0.88, sad=0.3, arms=(-0.6, -0.1)), ("m:sir-0.15", "s1", dict(armL=(-2.2, 0.15), sad=0.0), 0.3), ("m:sir+0.35", "naaman", dict(head=(0, 0, -0.75)), 0.35), ("m:sir+0.55", "s1", dict(armL=(-1.1, 0.35)), 0.35), ("m:sir+1.5", "s1", dict(arms=(-1.2, 0.45)), 0.3),
        *place("m:hard-0.12", "open", "naaman", "s2", things=("boulder",)), *who("m:hard-0.12", "naaman", 0.0, -0.40, 0.0, arms=(-2.95, 0.30), head=(-0.06, 0, 0), joy=0.4), *thing("m:hard-0.12", "boulder", 0.0, -0.42, 0.0, 1.0, 1.82), *[(f"m:hard+{0.00 + 0.10 * i:.2f}", "boulder", dict(x=0.02 if i % 2 else -0.02, ry=0.03 if i % 2 else -0.03), 0.10) for i in range(16)], *[(f"m:hard+{0.00 + 0.10 * i:.2f}", "naaman", dict(x=0.010 if i % 2 else -0.010), 0.10) for i in range(16)],
        *place("m:done-0.62", "open", "naaman", "s1", "s2"), *who("m:done-0.62", "naaman", 0.42, -0.40, -0.45, arms="down", head=(0.05, 0, -0.25)), *who("m:done-0.62", "s1", -0.72, -0.42, PI2 - 0.45, s=0.88, arms=(-0.9, 0.5)), *who("m:done-0.62", "s2", -1.38, -0.18, PI2 - 0.50, s=0.88), ("m:done-0.05", "naaman", dict(head=(0.32, 0, 0.0), face=-0.15), 0.5), ("m:done+0.60", "naaman", dict(head=(-0.02, 0, -0.25)), 0.35),
        # off comes the armour
        *place("b7-0.10", "jordan", "naaman", "s1"), *who("b7-0.10", "naaman", 0.05, -0.92, 0.0, arms=(-2.6, 0.12)), *who("b7-0.10", "s1", 0.92, -0.98, -PI2 + 0.55, s=0.88, arms=(-1.2, 0.1)), ("m:took-0.35", "naaman", dict(arms=(-2.95, 0.12)), 0.25), ("m:took-0.35", "helmet", dict(z=1.40), 0.25), ("m:took-0.08", "helmet", dict(hold="s1.robe", z=1.60, y=0.02, s=1.25), 0.04), ("m:took-0.02", "helmet", dict(z=1.10), 0.22), ("m:took+0.05", "s1", dict(head=(0.12, 0, 0)), 0.15),
        ("m:took+0.25", "naaman", dict(arms=(-1.2, -0.1)), 0.2), ("m:took+0.50", "cape", dict(vis=0.0), 0.04), ("m:took+0.50", "plate", dict(hold=None, x=-0.72, y=-1.02, z=0.02), 0.04), ("m:took+0.50", "naaman", dict(arms="down", sad=0.4, head=(0.15, 0, 0)), 0.3),
        *place("m:walked-0.42", "jordan", "naaman", "s1", "s2", on=()), *who("m:walked-0.42", "naaman", 0.0, -0.60, PI, z=0.0, arms=(-0.4, 0.55)), *who("m:walked-0.42", "s1", 1.05, -0.95, PI - 0.45, s=0.88), *who("m:walked-0.42", "s2", -1.12, -0.95, PI + 0.45, s=0.88), ("m:walked-0.42", "helmet", dict(vis=1.0, hold="s1.robe", z=1.10, y=0.02, s=1.25), 0.04), ("m:walked-0.30", "naaman", dict(y=NR), 1.35), ("m:walked-0.05", "naaman", dict(z=-0.50), 1.15), *[(f"m:walked+{-0.20 + 0.22 * i:.2f}", "naaman", dict(lean=0.06 if i % 2 else -0.06), 0.2) for i in range(6)], ("m:walked+0.2", "ring", dict(vis=1.0, x=0.0, y=0.0, z=0.035, s=1.0), 0.04), ("m:walked+0.24", "ring", dict(y=NR), 0.8), ("m:walked+1.15", "naaman", dict(face=0.25, lean=0.0), 0.35),
        # one to six
        *place("b8-0.16", "jordan", "naaman", "s1", "s2", things=("ring", "frog"), on=()), *who("b8-0.16", "naaman", 0.0, NR, 0.0, z=-0.50, arms=(-1.0, 0.1), sad=0.5), *who("b8-0.16", "s1", -0.84, -0.92, PI2 - 0.05, s=0.86, arms=(-0.9, 0.1)), *who("b8-0.16", "s2", 0.86, -0.92, -PI2 + 0.05, s=0.86, arms=(-0.9, 0.1)), ("b8-0.16", "helmet", dict(vis=1.0, hold="s1.robe", z=1.10, y=0.02, s=1.25), 0.04), *thing("b8-0.16", "frog", 0.40, -0.66, -0.35, 1.0, 0.03), *ripples("b8-0.10", 30),
        *dip("m:one", 0.40, sad=0.6, arms=(-0.5, 0.7), head=(0.10, 0, 0)), *dip("m:two", 0.46, sad=0.4, arms=(-0.5, 0.7), head=(-0.05, 0.12, 0)), *dip("m:three", 0.46, sad=0.6, arms=(-1.6, 0.05), head=(0.10, 0, 0)), *dip("m:four", 0.46, sad=0.4, arms=(-0.5, 0.7), head=(0, -0.12, 0)), *dip("m:five", 0.50, sad=0.4, arms=(-0.9, 0.6), head=(0.0, 0, 0)), *dip("m:six", 0.52, sad=0.6, arms=(-1.35, -0.05), head=(0.25, 0, 0)),
        *[(f"m:{w}+0.05", s, dict(armR=(-2.4, 0.2)), 0.16) for w in ("one", "two", "three", "four", "five", "six") for s in ("s1", "s2")], *[(f"m:{w}+0.62", s, dict(armR=(-0.9, 0.1)), 0.2) for w in ("one", "two", "three", "four", "five", "six") for s in ("s1", "s2")],
        ("m:five+0.10", "frog", dict(vis=1.0, hold="naaman.robe", x=0.0, y=0.0, z=1.31, face=0.35, s=1.0), 0.04), ("m:five+1.05", "naaman", dict(eyes=0.0, head=(-0.12, 0, 0)), 0.2), ("m:six-0.16", "frog", dict(hold=None, x=0.40, y=-0.66, z=0.03, s=1.0), 0.04),
        # nothing
        ("m:nothing-0.05", "naaman", dict(armL=(-1.35, 0.35), armR=(-1.35, 0.35), head=(0.20, 0, 0.30), sad=1.0), 0.25), ("m:nothing+0.45", "naaman", dict(head=(0.0, 0.10, 0.0)), 0.3), ("m:nothing+0.2", "s1", dict(head=(0.3, 0, 0), sad=1.0), 0.3), ("m:nothing+0.2", "s2", dict(head=(0.3, 0, 0), sad=1.0), 0.3), ("m:nothing+0.85", "naaman", dict(arms=(-0.4, 0.15), head=(0.05, 0, 0)), 0.25),
        # seven
        ("m:seven-0.05", "naaman", dict(z=-1.42, eyes=1.0), 0.35), ("m:seven+0.10", "splash", dict(vis=1.0, s=0.2), 0.04), ("m:seven+0.12", "splash", dict(s=0.7), 0.2), ("m:seven+0.34", "splash", dict(s=0.0), 0.25), ("m:seven+0.35", "sores", dict(look=0.0), 0.04), ("m:seven+0.45", "frog", dict(face=0.55), 0.3), ("m:seven+0.40", "s1", dict(lean=0.16, sad=0.0, head=(0.1, 0, 0)), 0.4), ("m:seven+0.40", "s2", dict(lean=0.16, sad=0.0, head=(0.1, 0, 0)), 0.4),
        *thing("m:seven+0.70", "glow", 0.0, NR, 0.0, 0.3, 0.20), ("m:seven+0.72", "glow", dict(s=1.25, z=0.75), 0.7), ("m:seven+1.05", "naaman", dict(z=-0.46), 0.30), ("m:seven+1.08", "splash", dict(vis=1.0, s=0.3), 0.04), ("m:seven+1.10", "splash", dict(s=1.05), 0.22), ("m:seven+1.36", "splash", dict(s=0.0), 0.3), ("m:seven+1.12", "naaman", dict(arms=(-2.6, 0.55), sad=0.0, head=(-0.2, 0, 0)), 0.25), ("m:seven+1.55", "naaman", dict(eyes=0.0, head=(0, 0, 0)), 0.2),
        ("m:smooth-0.45", "naaman", dict(armL=(-1.35, 0.30), armR=(-1.35, 0.30), head=(0.20, 0, 0.30)), 0.3), ("m:smooth+0.05", "naaman", dict(head=(0.20, 0, -0.30), joy=0.6), 0.3), ("m:child-0.05", "naaman", dict(arms=(-2.5, 0.60), joy=1.0, head=(-0.12, 0, 0)), 0.22), *hop("m:child+0.05", "naaman", 4, 0.10, 0.14, -0.46), *hop("m:smooth-0.6", "s1", 9, 0.09, 0.14), *hop("m:smooth-0.5", "s2", 9, 0.09, 0.14), *[("m:smooth-0.65", s, dict(lean=0.0, arms=(-2.6, 0.4), joy=1.0, head=(-0.1, 0, 0)), 0.2) for s in ("s1", "s2")],
        # he almost missed it
        *place("b12-0.10", "home", "naaman", "girl", "wife", on=()), *who("b12-0.10", "naaman", -0.30, -0.10, PI2 - 0.55, kneel=0.75, joy=1.0, armL=(-0.9, 0.1), armR=(-1.25, 0.10)), *who("b12-0.10", "girl", 0.42, -0.22, -PI2 + 0.50, s=0.98, joy=1.0, arms=(-1.1, 0.0)), *who("b12-0.10", "wife", -1.00, 0.28, 0.55, joy=1.0, arms="pray"), ("m:missed-0.1", "naaman", dict(head=(0.12, 0, 0.0)), 0.3), *shake("m:missed+0.3", "naaman", 5, 0.20, 0.16), ("m:missed+0.6", "girl", dict(armL=(-1.35, 0.05), lean=-0.10), 0.35), ("m:easy-0.45", "girl", dict(arms=(-2.5, 0.35), lean=0.0), 0.25), *hop("m:easy-0.35", "girl", 5, 0.09, 0.15), ("m:easy-0.3", "naaman", dict(arms=(-1.2, 0.45), head=(-0.08, 0, 0)), 0.35),
        # would you?
        *place("b13-0.12", "jordan", "naaman", "s1", "s2", "pip", things=("ring", "frog"), on=()), *who("b13-0.12", "naaman", 0.0, NR, 0.0, z=-0.46, joy=1.0, arms=(-0.8, 0.8)), *who("b13-0.12", "s1", -1.10, -0.72, 0.35, s=0.86, joy=0.8), *who("b13-0.12", "s2", 1.16, -0.68, -0.35, s=0.86, joy=0.8), ("b13-0.12", "helmet", dict(vis=1.0, hold="s1.robe", z=1.10, y=0.02, s=1.25), 0.04), *thing("b13-0.12", "frog", -0.42, -0.72, 0.15, 1.0, 0.03), ("b13-0.12", "ring", dict(x=0.0, y=NR, z=0.035), 0.04), *ripples("b13-0.05", 28),
        ("b13-0.12", "pip", dict(s=0.62, x=0.95, y=-1.28, face=-PI2 + 0.2, look=0.0), 0.04), ("b13+0.3", "pip", dict(x=0.50, y=-1.02, face=PI - 0.45), 1.0), ("m:seventh-0.1", "pip", dict(face=-0.45, look=0.3), 0.45), ("b13+0.55", "naaman", dict(armL=(-1.6, 0.25), armR=(-0.8, 0.8)), 0.4), ("m:seventh+0.1", "naaman", dict(arms=(-0.9, 0.7), head=(0, 0.10, 0)), 0.4),
    ],
    shots=[
        ("m:furious-0.35", (0.10, -0.2, 0.74), -90, 5, 4.9, 45, 0.12),
        ("b1-0.10", (0.20, -0.55, 1.00), -90, 2, 2.35, 48, 0.16),
        ("m:won-0.10", (-0.25, -0.9, 0.78), -90, 6, 4.9, 45, 0.10),
        ("m:under-0.15", (0.0, -0.4, 0.88), -90, 2, 4.4, 45, 0.16),
        ("m:skin0-0.12", (0.0, 0.0, 0.98), -90, 3, 2.7, 47, 0.10),
        ("b2-0.10", (0.0, 0.0, 0.80), -90, 5, 4.0, 46, 0.10),
        ("m:prophet-0.45", (-0.12, 0.0, 0.62), -90, 5, 4.3, 46, 0.08),
        ("b3-0.10", (-0.06, -0.1, 0.56), -90, 4, 3.7, 47, 0.10),
        ("m:bags-0.30", (-0.30, -0.4, 0.66), -90, 6, 5.0, 45, 0.08),
        ("m:stopped-0.35", (-0.30, -0.4, 0.64), -90, 5, 3.7, 46, 0.08),
        ("b4-0.10", (0.35, 0.0, 0.72), -90, 7, 5.6, 45, 0.10),
        ("m:message-0.55", (-0.32, 0.1, 0.74), -90, 5, 4.2, 45, 0.10),
        ("b5-0.10", (-0.15, -0.4, 0.76), -90, 5, 3.7, 46, 0.10),
        ("m:muddy+0.95", (0.05, 0.0, 0.32), -90, 13, 3.0, 46, 0.12),
        ("m:better-0.12", (0.10, -0.6, 0.90), -90, 3, 2.9, 47, 0.10),
        ("m:stormed-0.45", (0.10, 0.0, 0.86), -90, 6, 5.0, 45, 0.08),
        ("b6-0.10", (0.10, -0.6, 0.72), -90, 6, 4.9, 45, 0.08),
        ("m:hard-0.12", (-0.12, -0.35, 0.74), -90, 5, 4.0, 46, 0.10),
        ("m:done-0.62", (0.0, -0.4, 1.02), -90, 1, 5.0, 45, 0.06),
        ("b7-0.10", (-0.10, -0.35, 0.78), -90, 4, 4.1, 47, 0.08),
        ("m:walked-0.42", (0.12, -0.9, 0.76), -90, 5, 4.2, 45, 0.08),
        ("b8-0.16", (0.0, -0.1, 0.52), -90, 9, 4.6, 45, 0.10),
        ("m:three-0.16", (0.0, -0.1, 0.44), -90, 9, 5.2, 45, 0.06),
        ("m:four-0.16", (0.0, NR, 0.56), -90, 5, 3.0, 47, 0.06),
        ("m:five-0.16", (0.0, -0.1, 0.44), -90, 9, 5.2, 45, 0.06),
        ("m:six-0.16", (0.0, NR, 0.62), -90, 5, 3.0, 47, 0.06),
        ("m:seven-0.10", (0.0, NR, 0.54), -90, 5, 3.0, 47, 0.10),
        ("m:smooth-0.55", (0.0, -0.1, 0.48), -90, 8, 5.0, 45, 0.16),
        ("b12-0.10", (0.0, NR, 0.62), -90, 4, 3.0, 47, 0.10),
        ("b13-0.12", (-0.12, -0.1, 0.60), -90, 5, 3.5, 46, 0.12),
        (None, (0.0, -0.3, 0.62), -90, 9, 5.8, 45, 0.10),
    ],
    sfx=[("m:furious-0.05", "puff.wav", 0.08), ("m:won+0.30", "crowd_shout.wav", 0.10), ("m:under+0.92", "clonk.wav", 0.12), ("m:horses-0.4", "crowd_walk.wav", 0.10), ("m:door+0.30", "clonk.wav", 0.10), ("m:door+0.58", "clonk.wav", 0.10), ("m:even+1.70", "clonk.wav", 0.12), ("m:muddy+0.05", "splash.wav", 0.05), ("m:better-0.10", "sparkle.wav", 0.12), ("m:stormed-0.40", "puff.wav", 0.06), ("m:hard-0.10", "clonk.wav", 0.10), ("m:took+0.10", "clonk.wav", 0.12), ("m:walked+0.1", "splash.wav", 0.10),
         *[(f"m:{w}-0.02", "splash.wav", 0.17) for w in ("one", "two", "three", "four", "five", "six")], *[(f"m:{w}+0.42", "splash.wav", 0.07) for w in ("one", "two", "three", "four", "five", "six")], ("m:five+0.55", "boing.wav", 0.06), ("m:nothing+0.05", "slide-down.wav", 0.09), ("m:seven+0.05", "splash.wav", 0.14), ("m:seven+1.05", "sparkle.wav", 0.16), ("m:seven+1.08", "splash.wav", 0.16), ("m:easy-0.35", "sparkle.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)
