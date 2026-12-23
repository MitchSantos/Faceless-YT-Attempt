"""Little Lamb Stories EP41: Moses and the burning bush (Exodus 3 and 4). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2, PI = math.pi / 2, math.pi
BX, BY = 0.55, 0.55                          # the bush
MX, MY = -0.52, -0.42                        # where Moses ends up, in front of it
SETS = dict(desert=("sinai", "bush"), sand=("sinai",), hall=("hall",), egypt=("pyrA", "pyrB"), rock=("sinai", "boulder"))
WHO = ("moses", "prince", "king", "e1", "e2", "sl1", "sl2", "sl3", "mum", "kid", "pip")
FLOCK = ("sh1", "sh2", "sh3", "sh4")
THINGS = (*FLOCK, "staff", "sandals", "holy", "light", "sledge", "circlet", "crown")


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
    return [(t, "pip", dict(dict(s=s, x=x, y=y, z=0.0, face=face, look=0.0), **ch), 0.04)]


def place(t, where, *people, **more):
    """Cut to one of the places; everybody and everything that is not named goes."""
    up = set(SETS[where]) | set(more.get("things", ()))
    q = [(t, n, dict(vis=1.0 if n in up else 0.0), 0.04) for n in {n for v in SETS.values() for n in v} | set(THINGS)]
    q += [(t, n, dict(s=0.0), 0.04) for n in WHO if n not in people]
    return q + ([(t, "staff", dict(vis=1.0, hold="moses.R", x=0.0, y=-0.02, z=0.0, s=1.0), 0.04)] if more.get("staff") else []) + [(t, "light", dict(vis=1.0 if "bush" in up else 0.0), 0.04)]


def shake(t, n, k=6, a=0.30, dt=0.13):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(0.03, 0, a if i % 2 == 0 else -a)), dt) for i in range(k)] + [(f"{t}+{dt * k:.2f}", n, dict(head=(0, 0, 0)), dt)]


def wag(t, face, k=6, a=0.22, dt=0.12):
    """Pip says no."""
    return [(f"{t}+{dt * i:.2f}", "pip", dict(face=face + (a if i % 2 == 0 else -a)), dt) for i in range(k)] + [(f"{t}+{dt * k:.2f}", "pip", dict(face=face), dt)]


def nod(t, n, k=6, a=0.20, dt=0.12):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(a if i % 2 == 0 else -0.05, 0, 0)), dt) for i in range(k)]


def hop(t, n, k=4, h=0.10, dt=0.16, z=0.0):
    return [(f"{t}+{dt * i:.2f}", n, dict(z=z + (h if i % 2 == 0 else 0.0)), dt) for i in range(2 * k)]


def each_of(names, fn):
    return [k for i, n in enumerate(names) for k in fn(i, n)]


def flock(t, spots, s=0.60):
    return [k for n, (x, y, rz) in zip(FLOCK, spots) for k in thing(t, n, x, y, rz, s)]


def machinery(st, t):
    """The flames dance; the leaves stay green. The light of the fire flickers a little."""
    if not hasattr(st, "K"):
        st.K = dict(fam=[o for o in st.family(st.A["bush"]["root"]) if "i" in o])
    if st.state["bush"]["vis"] > 0.5:
        st.P.burn_pose(st.K["fam"], t, 1.0 + 0.25 * st.state["bush"]["look"])
        for o, e in st.lamps.get("light", ()):
            o.data.energy *= 1 + 0.10 * math.sin(7.3 * t) + 0.06 * math.sin(12.1 * t + 1)


EP = dict(
    slug="bush", title="WHO, ME?", ref="Exodus 3 and 4",
    verse=["\u201cCertainly I will be with thee.\u201d"],
    verse_ref="EXODUS 3:12 (KJV)",
    vo=dict(
        text=("A bush was on fire... and it didn't burn up.\n"
              "Moses used to be a prince. Now he was eighty years old, hiding in the desert, taking care of somebody else's sheep.\n"
              "Then he saw it. A bush, full of flames. But every single leaf was still green.\n"
              "So he went closer. And the bush called his name. \"Moses! Moses!\"\n"
              "\"Here I am,\" he said. \"Take off your sandals,\" said God. \"You're standing on holy ground.\"\n"
              "Then God gave him a job. \"My people are slaves in Egypt. I've heard them crying. Go... and set them free.\"\n"
              "And Moses said... \"Me?\"\n"
              "\"Who am I? What if they don't believe me? I'm not good at talking. Please... send somebody else.\"\n"
              "Moses had five excuses. God had one answer. \"I will be with you.\"\n"
              "So the old shepherd put his sandals back on... and walked to Egypt.\n"
              "What is God asking you to do... that you keep saying \"not me\" to?"),
        beats=["A bush was", "Moses used", "Then he saw", "So he went", "\"Here I am", "Then God", "And Moses said", "\"Who am I", "Moses had", "So the old", "What is God"],
        marks={"fire": "on fire", "burn": "burn up", "prince": "a prince", "eighty": "eighty", "hiding": "hiding", "sheep": "sheep.", "saw": "saw it", "flames": "flames", "leaf": "every single", "green": "green", "closer": "closer", "called": "called", "moses1": "\"Moses! Moses", "here": "Here I", "sandals": "Take off", "holy": "holy", "job": "a job", "slaves": "slaves", "crying": "crying", "go": "Go...", "free": "free.",
               "me": "\"Me?", "who": "Who am", "believe": "believe", "talking": "talking", "please": "Please", "else": "somebody else.", "five": "five", "one": "one answer", "with": "I will", "old": "old shepherd", "back": "back on", "walked": "walked", "asking": "asking", "notme": "\"not me"},
        hold=3.6),
    music=dict(sad="m:slaves-0.5", resolve="m:with-0.3"),
    endcard_at="b10-0.1",
    each=machinery, push=False, hands=False,
    mood=[("0", "dusk", 0.04), ("b1-0.10", "story", 0.04), ("b2-0.10", "dusk", 0.04), ("m:slaves-1.05", "story", 0.04), ("m:go-0.25", "dusk", 0.04), ("m:believe-1.05", "story", 0.04), ("m:talking-0.95", "dusk", 0.04), ("b9-0.10", "firstlight", 0.04), ("b10-0.10", "dusk", 0.04)],
    labels=[("m:who+0.05", "m:who+1.05", "EXCUSE 1"), ("m:believe-0.75", "m:believe+0.55", "EXCUSE 3"), ("m:talking-0.70", "m:talking+0.50", "EXCUSE 4"), ("m:please-0.05", "m:else+0.55", "EXCUSE 5"), ("m:five+0.05", "m:five+1.30", "EXCUSES: 5"), ("m:one+0.05", "m:with-0.25", "ANSWERS: 1")],
    clip_ok=[("bush", "light"), ("light", "*"), ("holy", "*"), ("staff", "moses"), ("sandals", "moses"), ("circlet", "prince"), ("crown", "king"), ("sledge", "sl1"), ("sledge", "sl2"), ("sledge", "sl3"), ("bush", "bush")],
    set=dict(road=False, desert=True, hills=6, stones=12, trees=[], sun=(-1.7, 4.4, 3.6), clear=[(-2.2, 2.0, -4.4, 2.4)]),
    cast=dict(
        moses=dict(preset="elder", robe=(0.52, 0.33, 0.22), cloth=(0.80, 0.70, 0.52), skin=(0.60, 0.41, 0.27), beard_col=(0.86, 0.83, 0.77), sash=(0.30, 0.18, 0.11), brows=True),
        prince=dict(preset="man4", robe=(0.92, 0.88, 0.78), hair=(0.06, 0.05, 0.05), skin=(0.60, 0.41, 0.27), beard=False, brows=True, sash="gold", necklace="gold", s=0.0),
        king=dict(preset="king", robe=(0.20, 0.34, 0.46), hair=(0.06, 0.05, 0.05), beard=False, s=0.0), e1=dict(preset="man4", robe=(0.90, 0.84, 0.70), hair=(0.06, 0.05, 0.05), beard=False, brows=True, sash=(0.24, 0.42, 0.52), s=0.0), e2=dict(preset="man4", robe=(0.88, 0.80, 0.64), hair=(0.06, 0.05, 0.05), skin=(0.52, 0.34, 0.22), beard=False, brows=True, sash=(0.62, 0.24, 0.16), s=0.0),
        sl1=dict(preset="man1", robe=(0.60, 0.50, 0.38), s=0.0), sl2=dict(preset="man3", robe=(0.52, 0.42, 0.32), cloth=None, hair=(0.14, 0.09, 0.06), s=0.0), sl3=dict(preset="man2", robe=(0.56, 0.46, 0.36), beard=True, s=0.0),
        mum=dict(preset="woman1", s=0.0), kid=dict(preset="boy", brows=True, s=0.0),
        pip=dict(kind="pip", x=-0.4, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        sinai=dict(kind="sinai", x=0.45, y=3.3, vis=0.0), bush=dict(kind="burnbush", x=BX, y=BY, vis=0.0), light=dict(kind="glow", x=BX, y=BY - 0.62, z=0.85, vis=0.0, args=dict(power=26.0, r=0.42, count=22, size=0.45)),
        holy=dict(kind="glow", x=-0.1, y=-0.35, z=0.12, vis=0.0, args=dict(power=30.0, r=0.75, count=54, size=0.7)), hall=dict(kind="hall", x=0.0, y=0.95, vis=0.0), boulder=dict(kind="boulder", x=0.42, y=-0.25, z=0.42, vis=0.0, args=dict(r=0.62)),
        pyrA=dict(kind="pyramid", x=-0.95, y=3.0, s=1.35, vis=0.0), pyrB=dict(kind="pyramid", x=1.25, y=3.3, s=1.0, vis=0.0), sledge=dict(kind="sledge", vis=0.0),
        staff=dict(kind="staff", vis=0.0, args=dict(top=0.45, bottom=-0.75)), sandals=dict(kind="sandals", vis=0.0), circlet=dict(kind="circlet", hold="prince.robe", x=0.0, y=0.03, z=1.185), crown=dict(kind="crown", hold="king.robe", x=0.0, y=0.03, z=1.185),
        **{n: dict(kind="sheep", vis=0.0) for n in FLOCK}, fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=20.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the hook: it burns, and it does not burn up
        *place("0", "desert", "pip"), *pip("0", -0.34, -0.78, PI - 0.55), ("0.25", "pip", dict(x=-0.14, y=-0.52, look=0.4), 0.9), *hop("m:fire+0.25", "pip", 1, 0.10, 0.14), ("m:fire+0.3", "pip", dict(x=-0.30, y=-0.74), 0.3), ("m:fire+1.2", "pip", dict(x=-0.16, y=-0.56, look=0.6), 0.6),
        # he used to be a prince
        *place("b1-0.10", "hall", "prince", "e1", "e2", things=("circlet",)), *who("b1-0.10", "prince", 0.0, 0.0, 0.0, arms="hips", proud=1.0, joy=0.5), *who("b1-0.10", "e1", -0.72, 0.35, 0.45, head=(0.35, 0, 0)), *who("b1-0.10", "e2", 0.72, 0.35, -0.45, head=(0.35, 0, 0)), ("m:prince-0.1", "prince", dict(armR=(-2.2, 0.45), head=(-0.08, 0, 0.25)), 0.4), ("m:prince+0.75", "prince", dict(armR=(0.35, 0.5), head=(-0.08, 0, -0.2)), 0.4),
        # now he is eighty
        *place("m:eighty-0.60", "sand", "moses", staff=True), *who("m:eighty-0.60", "moses", 0.0, -0.45, 0.10, armR=(-0.85, 0.15), lean=-0.12, sad=0.4, head=(0.15, 0, 0)), ("m:eighty+0.2", "moses", dict(armL="back", head=(0.05, 0, 0.2)), 0.5), ("m:eighty+0.85", "moses", dict(head=(0.05, 0.10, -0.2)), 0.5),
        *place("m:hiding-0.25", "rock", "moses"), *who("m:hiding-0.25", "moses", 0.55, 0.78, 0.0, arms=(-0.45, 0.05)), ("m:hiding+0.10", "moses", dict(x=-0.32, face=0.15, head=(0.05, 0.12, 0.35)), 0.55), ("m:hiding+0.80", "moses", dict(head=(0.05, 0.12, -0.45)), 0.4), ("m:hiding+1.30", "moses", dict(x=0.50, head=(0, 0, 0)), 0.28),
        *place("m:sheep-1.95", "sand", "moses", "pip", things=FLOCK, staff=True), *who("m:sheep-1.95", "moses", 0.0, -0.10, 0.0, armR=(-0.85, 0.20), armL="hips"), *flock("m:sheep-1.95", ((-0.62, -0.35, 0.8), (0.70, -0.42, -0.9), (-0.95, 0.45, 0.3), (0.95, 0.50, -0.2))), *pip("m:sheep-1.95", 0.12, -0.85, 0.2),
        *hop("m:sheep-1.5", "sh1", 2, 0.05, 0.14), *hop("m:sheep-0.9", "sh2", 2, 0.05, 0.14), *hop("m:sheep-0.2", "sh3", 2, 0.05, 0.14), ("m:sheep-1.2", "moses", dict(head=(0.25, 0, -0.45)), 0.35), ("m:sheep-0.55", "moses", dict(head=(0.25, 0, 0.45)), 0.35), ("m:sheep+0.05", "moses", dict(head=(-0.10, 0, 0), sad=0.6), 0.3), ("m:sheep-0.9", "pip", dict(look=0.6), 0.4),
        # then he saw it
        *place("b2-0.10", "sand", "moses", staff=True), *who("b2-0.10", "moses", -0.05, -0.45, -0.35, armR=(-0.85, 0.15), head=(0.10, 0, -0.2)), *thing("b2-0.10", "light", 0.95, -0.95, 0.0, 0.4, 1.0), ("m:saw-0.10", "moses", dict(face=0.45, head=(-0.05, 0, 0.30)), 0.3), ("m:saw+0.35", "moses", dict(head=(-0.05, 0, 0.45), lean=-0.16), 0.3),
        *place("m:saw+0.85", "desert", "moses", things=FLOCK[:2], staff=True), *who("m:saw+0.85", "moses", -0.72, -0.62, PI - 0.85, armR=(-0.85, 0.20)), *flock("m:saw+0.85", ((-1.25, -0.05, 1.6), (-0.12, -1.05, 2.4))), *thing("m:saw+0.85", "light", BX, BY - 0.62, 0.0, 1.0, 0.85), ("m:flames+0.1", "moses", dict(armL=(-1.7, 0.5)), 0.4),
        *place("m:leaf-0.55", "desert", "moses"), *who("m:leaf-0.55", "moses", -0.62, -0.18, PI2 + 0.30, lean=-0.10, arms=(-0.4, 0.2)), ("m:leaf+0.0", "moses", dict(x=-0.46, y=-0.06, lean=-0.26, head=(0.05, 0.10, 0)), 0.7), ("m:green+0.15", "moses", dict(lean=-0.05, head=(0.0, 0, -0.95), face=PI2 - 0.45), 0.3),
        # closer; and it called his name
        *place("b3-0.10", "desert", "moses", "pip", staff=True), *who("b3-0.10", "moses", -1.15, -0.62, PI2 + 0.25, armR=(-0.85, 0.20)), ("b3+0.2", "moses", dict(x=MX, y=MY), 2.4), *pip("b3-0.10", -1.55, -0.95, PI2 + 0.2), ("b3+0.6", "pip", dict(x=-1.02, y=-0.95), 2.0), ("m:called+0.1", "moses", dict(lean=-0.14, armL=(-1.1, 0.4)), 0.4),
        ("m:moses1-0.02", "moses", dict(lean=0.12, arms=(-1.9, 0.6), z=0.12, head=(0, 0, 0)), 0.14), ("m:moses1+0.12", "moses", dict(z=0.0), 0.16), ("m:moses1+0.02", "staff", dict(vis=0.0), 0.04), ("m:moses1+0.70", "moses", dict(lean=0.0, face=-0.75, arms=(-0.5, 0.3), head=(0.25, 0, -0.35)), 0.3), *wag("m:moses1+1.15", PI2 + 0.2), ("m:moses1+2.05", "moses", dict(armL=(-1.5, 0.05)), 0.25), ("m:moses1+2.55", "moses", dict(face=PI2 + 0.25, armL="down", head=(0, 0, 0)), 0.35),
        # here I am. Take off your sandals
        *place("b4-0.10", "desert", "moses", "pip"), *who("b4-0.10", "moses", MX, MY, PI2 - 0.10, head=(-0.05, 0, 0)), *pip("b4-0.10", -1.12, -0.72, PI2), ("m:here+0.05", "moses", dict(armL=(-2.5, 0.25), lean=0.06), 0.3), ("m:here+1.1", "moses", dict(armL="down", lean=0.0), 0.35),
        *place("m:sandals-0.35", "desert", "moses", things=("sandals",)), *who("m:sandals-0.35", "moses", MX, MY, 0.35), *thing("m:sandals-0.35", "sandals", MX + 0.05, MY - 0.08, 0.35, 1.25, 0.0), ("m:sandals+0.35", "moses", dict(head=(0.42, 0, 0), lean=-0.12), 0.35), ("m:sandals+0.90", "moses", dict(z=0.14), 0.13), ("m:sandals+1.03", "moses", dict(z=0.0, x=MX + 0.02, y=MY + 0.05), 0.15), ("m:sandals+0.92", "sandals", dict(z=0.16, x=MX - 0.16, y=MY - 0.42), 0.18), ("m:sandals+1.10", "sandals", dict(z=0.0, x=MX - 0.24, y=MY - 0.52, rz=0.62), 0.18), ("m:sandals+1.4", "moses", dict(lean=0.0, head=(0.05, 0, 0.2), joy=0.3), 0.3),
        *place("m:holy-0.95", "desert", "moses", "pip", things=("sandals",)), *who("m:holy-0.95", "moses", MX, MY, PI2 - 0.15), *thing("m:holy-0.95", "sandals", MX - 0.24, MY - 0.52, 0.62, 1.25), *pip("m:holy-0.95", -1.18, -0.62, PI2), *thing("m:holy-0.40", "holy", -0.05, -0.35, 0.0, 0.2, 0.05), ("m:holy-0.35", "holy", dict(s=1.35, z=0.16), 1.1), ("m:holy-0.35", "bush", dict(look=1.0), 0.8),
        ("m:holy+0.10", "moses", dict(kneel=1.0, head=(0.45, 0, 0), arms=(-2.3, -0.35), eyes=1.0), 0.6), ("m:holy+0.6", "pip", dict(look=-0.5), 0.5),
        # my people are slaves in Egypt
        *place("b5-0.10", "desert", "moses"), ("b5-0.10", "bush", dict(look=0.0), 0.04), *who("b5-0.10", "moses", MX, MY, PI2 - 0.35, kneel=0.7, head=(0.10, 0, 0), arms="pray"), ("m:job-0.1", "moses", dict(head=(-0.12, 0, 0), arms=(-0.5, 0.1)), 0.5),
        *place("m:slaves-1.05", "egypt", "sl1", "sl2", "sl3", things=("sledge",)), *thing("m:slaves-1.05", "sledge", -1.00, -0.25, 0.0, 1.0), *each_of(("sl1", "sl2", "sl3"), lambda i, n: [*who("m:slaves-1.05", n, 0.10 + 0.56 * i, -0.25 + (0.16 if i % 2 else -0.02), PI2, s=0.88, arms=(-0.7, -0.05), lean=-0.26, sad=0.8), ("m:slaves-1.01", n, dict(x=0.42 + 0.56 * i), 3.0), *[(f"m:slaves+{-0.95 + 0.42 * k:.2f}", n, dict(lean=-0.38 if k % 2 else -0.18), 0.4) for k in range(7)]]), ("m:slaves-1.01", "sledge", dict(x=-0.68), 3.0),
        *place("m:crying-0.95", "egypt", "mum", "kid"), *who("m:crying-0.95", "mum", -0.18, -0.25, 0.35, sad=1.0, armL=(-0.9, -0.35), armR=(-0.9, 0.1), head=(0.32, 0, 0.35)), *who("m:crying-0.95", "kid", 0.40, -0.42, -0.45, s=0.95, sad=1.0, arms=(-2.2, -0.30), head=(0.30, 0, 0)), *[(f"m:crying+{-0.85 + 0.17 * k:.2f}", "kid", dict(z=0.018 if k % 2 else 0.0), 0.16) for k in range(12)],
        *place("m:go-0.25", "desert", "moses"), *who("m:go-0.25", "moses", MX, MY, PI2 - 0.30, head=(-0.12, 0, 0)), ("m:go-0.1", "bush", dict(look=1.0), 0.3), ("m:free-0.1", "moses", dict(head=(0.25, 0, 0)), 0.4), ("m:free+0.6", "moses", dict(head=(-0.05, 0, -0.55), face=0.55), 0.35),
        # me?
        *place("b6-0.10", "desert", "moses", "pip"), ("b6-0.10", "bush", dict(look=0.0), 0.04), *who("b6-0.10", "moses", MX, MY, 0.15), *pip("b6-0.10", -1.12, -0.55, 0.55), ("b6+0.25", "moses", dict(head=(0, 0, -0.85)), 0.3), ("b6+0.85", "moses", dict(head=(0, 0, 0.75)), 0.35), ("m:me-0.35", "moses", dict(head=(0.05, 0, 0)), 0.25), ("m:me-0.05", "moses", dict(armR=(-1.15, -0.85), armL=(-0.6, 0.6), head=(-0.08, 0.14, 0)), 0.22), ("m:me+0.4", "pip", dict(look=0.7), 0.3),
        # five excuses
        *place("b7-0.10", "desert", "moses", "pip"), *who("b7-0.10", "moses", MX, MY, 0.45, arms=(-1.1, 0.75), head=(0, 0.12, 0)), *pip("b7-0.10", -1.12, -0.55, 0.55), *shake("m:who+0.15", "moses", 5, 0.22, 0.13),
        *place("m:believe-1.05", "hall", "moses", "king", "e1", "e2", things=("crown",)), *who("m:believe-1.05", "king", 0.42, 0.30, -0.55, arms="hips", proud=0.8), *who("m:believe-1.05", "e1", 1.05, 0.55, -0.65, arms=(-0.9, -0.40)), *who("m:believe-1.05", "e2", -0.12, 0.72, -0.25, arms=(-0.9, -0.40)), *who("m:believe-1.05", "moses", -0.62, -0.35, PI2 + 0.35, s=0.86, arms=(-1.0, 0.7)), *shake("m:believe-0.55", "king", 8, 0.30, 0.14), *shake("m:believe-0.45", "e1", 8, 0.30, 0.14), *shake("m:believe-0.35", "e2", 8, 0.30, 0.14),
        *place("m:talking-0.95", "desert", "moses", "pip"), *who("m:talking-0.95", "moses", MX, MY, 0.25, arms=(-0.6, 0.4), head=(0.10, 0, 0)), *pip("m:talking-0.95", -1.12, -0.55, 0.55), ("m:talking-0.25", "moses", dict(armL=(-2.15, -0.45), armR=(-2.15, -0.45), head=(0.15, 0, 0)), 0.25), *shake("m:talking+0.10", "moses", 4, 0.20, 0.13),
        ("m:please-0.10", "moses", dict(face=PI2 - 0.45, arms="pray", kneel=0.5, head=(-0.15, 0, 0)), 0.3), ("m:else-0.75", "moses", dict(face=-0.35, kneel=0.0, arms=(-0.6, 0.2), head=(0.15, 0, -0.45)), 0.3), ("m:else-0.45", "pip", dict(x=-0.60, y=-1.02, face=0.35, look=0.0), 0.4), ("m:else-0.30", "moses", dict(face=-0.05, arms=(-1.05, 0.10), lean=-0.20, head=(0.05, 0, 0.0), joy=1.0), 0.3), ("m:else+0.15", "pip", dict(look=0.7), 0.15), *wag("m:else+0.45", 0.35, 8, 0.26, 0.11),
        # five excuses, one answer
        *place("b8-0.10", "desert", "moses", "pip"), *who("b8-0.10", "moses", MX, MY, 0.15, armR=(-2.5, 0.25), armL=(-0.8, 0.5), head=(0.05, 0.08, 0)), *pip("b8-0.10", -1.12, -0.72, 0.55), ("m:five+0.95", "moses", dict(armR="down", armL="down", head=(0.10, 0, 0.35)), 0.35),
        ("m:one-0.25", "moses", dict(face=PI2 - 0.20, head=(-0.10, 0, 0), sad=0.0), 0.4), *thing("m:one+0.2", "holy", -0.05, -0.45, 0.0, 0.3, 0.10), ("m:one+0.25", "holy", dict(s=1.4, z=0.35), 2.0), ("m:one+0.2", "bush", dict(look=1.0), 1.0), ("m:with-0.1", "moses", dict(arms=(-0.7, 0.55), joy=0.6, head=(-0.16, 0, 0)), 0.8), ("m:with+0.4", "pip", dict(x=-1.08, y=-0.95, face=PI2 + 0.35, look=0.4), 0.8),
        # sandals back on
        *place("b9-0.10", "desert", "moses", things=("sandals",)), ("b9-0.10", "bush", dict(look=0.0), 0.04), *who("b9-0.10", "moses", MX, MY, 0.35, head=(0.35, 0, 0)), *thing("b9-0.10", "sandals", MX - 0.24, MY - 0.52, 0.62, 1.25), ("m:old+0.45", "moses", dict(z=0.16, x=MX - 0.20, y=MY - 0.42), 0.18), ("m:old+0.63", "moses", dict(z=0.0), 0.15), ("m:old+0.45", "sandals", dict(x=MX - 0.16, y=MY - 0.50, rz=0.35), 0.3), *hop("m:back-0.05", "moses", 2, 0.05, 0.13), ("m:back+0.1", "moses", dict(head=(0.0, 0, 0), joy=0.8, proud=0.4), 0.3),
        *place("m:walked-0.45", "egypt", "moses", "pip", staff=True), *who("m:walked-0.45", "moses", 0.10, -1.00, PI, armR=(-0.85, 0.20)), ("m:walked-0.40", "moses", dict(x=-0.05, y=0.70), 2.5), *pip("m:walked-0.45", 0.62, -1.35, PI), ("m:walked-0.30", "pip", dict(x=0.42, y=0.30), 2.4),
        # what is he asking you?
        *place("b10-0.10", "desert", "moses", "pip", things=("sandals",), staff=True), *who("b10-0.10", "moses", -0.55, -0.35, 0.15, armR=(-0.85, 0.25), joy=0.8), *thing("b10-0.10", "sandals", -0.52, -0.42, 0.15, 1.25), *pip("b10-0.10", 0.02, -0.78, 0.20), ("m:asking+0.1", "moses", dict(head=(0.0, 0.10, 0.10), armL=(-1.0, 0.45)), 0.45), ("m:notme-0.35", "moses", dict(armL=(-1.15, -0.55), head=(-0.05, -0.10, 0)), 0.35), ("m:notme+0.7", "moses", dict(armL=(-0.9, 0.35), head=(0.0, 0, 0)), 0.5), ("m:notme+0.0", "pip", dict(look=0.6), 0.4),
    ],
    shots=[
        ("m:burn-0.55", (0.28, 0.2, 0.74), -90, 5, 4.6, 45, 0.18),
        ("b1-0.10", (BX - 0.02, BY - 0.3, 0.92), -90, 4, 2.2, 47, 0.12),
        ("m:eighty-0.60", (0.0, 0.1, 0.80), -90, 4, 4.2, 45, 0.10),
        ("m:hiding-0.25", (0.05, -0.45, 0.74), -90, 4, 3.4, 47, 0.10),
        ("m:sheep-1.95", (0.02, -0.1, 0.62), -90, 5, 4.0, 46, 0.06),
        ("b2-0.10", (0.02, -0.2, 0.58), -90, 7, 5.0, 45, 0.08),
        ("m:saw+0.85", (0.0, -0.45, 0.92), -90, 2, 2.5, 48, 0.14),
        ("m:leaf-0.55", (-0.08, 0.0, 0.70), -90, 6, 5.8, 45, 0.14),
        ("b3-0.10", (-0.02, 0.1, 0.92), -90, 3, 3.3, 47, 0.10),
        ("m:called-0.40", (-0.20, 0.0, 0.66), -90, 6, 5.4, 45, 0.10),
        ("b4-0.10", (-0.32, -0.35, 0.68), -90, 5, 4.3, 46, 0.06),
        ("m:sandals-0.35", (-0.12, -0.2, 0.80), -90, 4, 4.2, 46, 0.08),
        ("m:holy-0.95", (-0.42, -0.55, 0.42), -90, 12, 3.1, 46, 0.08),
        ("b5-0.10", (-0.10, -0.1, 0.62), -90, 7, 4.9, 45, 0.14),
        ("m:slaves-1.05", (-0.06, 0.0, 0.72), -90, 4, 4.0, 46, 0.12),
        ("m:crying-0.95", (0.30, 0.0, 0.66), -90, 5, 6.2, 45, 0.08),
        ("m:go-0.25", (0.06, -0.3, 0.60), -90, 3, 3.0, 47, 0.10),
        ("b6-0.10", (-0.10, 0.0, 0.76), -90, 4, 4.3, 46, 0.12),
        ("b7-0.10", (-0.50, -0.4, 0.86), -90, 3, 3.1, 47, 0.12),
        ("m:believe-1.05", (-0.30, -0.3, 0.78), -90, 4, 3.8, 46, 0.08),
        ("m:talking-0.95", (0.02, 0.1, 0.80), -90, 4, 5.5, 45, 0.08),
        ("m:please-0.15", (-0.50, -0.4, 0.86), -90, 3, 3.0, 47, 0.08),
        ("b8-0.10", (-0.35, -0.55, 0.64), -90, 5, 4.4, 46, 0.08),
        ("m:one-0.35", (-0.44, -0.4, 0.78), -90, 4, 4.2, 46, 0.06),
        ("b9-0.10", (-0.12, 0.0, 0.74), -90, 5, 5.2, 45, 0.18),
        ("m:walked-0.45", (-0.48, -0.65, 0.46), -90, 10, 3.2, 46, 0.08),
        ("b10-0.10", (0.05, 0.4, 0.72), -90, 6, 5.4, 45, 0.10),
        (None, (0.02, -0.2, 0.68), -90, 8, 5.4, 45, 0.10),
    ],
    sfx=[("0.0", "fire_roar.wav", 0.05), ("m:saw+0.85", "fire_roar.wav", 0.05), ("m:holy-0.6", "fire_roar.wav", 0.05), ("m:one+0.0", "fire_roar.wav", 0.05), ("m:hiding+0.10", "slide-down.wav", 0.05), ("m:saw-0.05", "ding.wav", 0.05), ("m:moses1-0.02", "boing.wav", 0.07), ("m:sandals+0.92", "boing.wav", 0.06), ("m:sandals+1.26", "clonk.wav", 0.08), ("m:holy-0.35", "sparkle.wav", 0.12), ("m:me-0.05", "ding.wav", 0.06), ("m:believe-0.55", "slide-down.wav", 0.06), ("m:else-0.30", "slide-up.wav", 0.06), ("m:one+0.25", "sparkle.wav", 0.12), ("m:old+0.62", "clonk.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)
