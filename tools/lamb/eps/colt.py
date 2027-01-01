"""Little Lamb Stories EP100: the king on a borrowed donkey (Luke 19:28-40; the palm branches: John 12:13). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(road=("pa", "pb", "h1", "h2"), village=("hA", "hB", "post"), far=("gt",), out=())
WHO = ("jesus", "p1", "p2", "own", "kng", "f1", "f2", "c1", "c2", "pip")
THINGS = ("jenny", "legJ", "horse", "legK", "crK", "crw", "coats", "r1", "r2", "r3", "co1", "co2")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    P = st.P
    c = st.state["jenny"]
    if c["vis"] > 0.5:
        P.jenny_pose(st.A["jenny"]["root"], c, t, mouth=0.0, wide=c["look"], lids=c["eyes"])
        bare = t < st.T("m:this-0.13")                # nobody ever rode it: no saddle cloth yet
        for o in st.family(st.A["jenny"]["root"]):
            if any(k in o.name for k in ("blanket", "saddle", "tassel")):
                o.hide_render = o.hide_viewport = bare
    if st.state["horse"]["vis"] > 0.5:
        P.horse_pose(st.A["horse"]["root"], t, 0.35)
    if st.state["crw"]["vis"] > 0.5:
        P.palmcrowd_pose(st.A["crw"]["root"], t, st.state["crw"]["look"])
    for i, n in enumerate(("r1", "r2", "r3")):
        c = st.state[n]
        if c["vis"] > 0.5:
            P.rock_pose(st.A[n]["root"], c["look"] * abs(math.sin(5.0 * t + 1.1 * i)) ** 0.7)


def jen(t, x, y, face, **ch):
    return [(t, "jenny", {**dict(vis=1.0, s=0.97, x=x, y=y, z=0.0, face=face, kneel=0.0, head=(0.0, 0.0, 0.0), walk=0.0, joy=0.3, sad=0.0, look=0.0, eyes=0.0), **ch}, 0.04)]


def ride(t, **ch):
    d = dict(vis=1.0, hold="jenny.robe", x=0.0, y=0.10, z=0.655, s=0.95, kneel=0.8, face=0.0, rz=0.0, lean=0.0, arms=(-0.75, 0.12), head=(0.0, 0.0, 0.0), eyes=0.0, joy=0.3, sad=0.0)
    d.update(ch)
    return [(t, "jesus", d, 0.04), (t, "legJ", dict(vis=1.0), 0.04)]


def road(t):
    return thing(t, "h1", -1.75, 3.0, 0.20, 1.35) + thing(t, "h2", 1.85, 3.1, -0.25, 1.35) + thing(t, "pa", -1.25, 2.3, 0.0, 1.05) + thing(t, "pb", 1.35, 2.2, 0.8, 1.05)


def rocks(t, look=0.0, y=-0.35):
    return [k for n, x, dy, s in (("r1", -0.62, 0.05, 1.05), ("r2", 0.02, -0.12, 1.30), ("r3", 0.66, 0.06, 0.95)) for k in thing(t, n, x, y + dy, 0.0, s, look=look)]


def bob(t, n, k, dt=0.3):
    return [(f"{t}+{dt * i:.2f}", n, dict(z=0.03 if i % 2 == 0 else 0.0), dt * 0.95) for i in range(k)]


EP = dict(
    slug="colt", title="THE KING ON A DONKEY", ref="Luke 19",
    verse=["\u201cIf these should hold their peace, the", "stones would immediately cry out.\u201d"],
    verse_ref="LUKE 19:40 (KJV)",
    vo=dict(
        text=("\"If these people stop singing,\" Jesus said, \"the rocks will start.\"\n"
              "He was on his way to Jerusalem. And he told two friends, \"Go to that village. You'll find a young donkey, that nobody ever rode. Untie it, and bring it here.\"\n"
              "\"And if somebody asks you why... just say, the Lord needs it.\"\n"
              "And there it was. And somebody asked. \"Hey! What are you doing?\" \"The Lord needs it.\" And they let them go.\n"
              "Other kings came on a war horse. This king came on a borrowed donkey.\n"
              "And the people were so happy! They threw their coats on the road. They waved palm branches. \"Hosanna! Here comes the king!\"\n"
              "And some men got angry. \"Teacher! Tell them to be quiet!\"\n"
              "And Jesus said, \"If they're quiet... the stones will shout.\"\n"
              "So would you sing? Or would you let a rock do it for you?"),
        beats=["\"If these people stop", "He was on his", "\"And if somebody asks", "And there it was.", "Other kings came on", "And the people were", "And some men got", "And Jesus said, \"If", "So would you sing?"],
        marks={"rocks": "the rocks will", "way": "He was on his", "told": "And he told", "go": "Go to that", "find": "You'll find", "never": "that nobody", "untie": "Untie it", "ask": "And if somebody", "say": "just say", "there": "And there it was", "some": "And somebody asked", "hey": "Hey!", "lord": "The Lord needs it.", "let": "And they let", "other": "Other kings", "this": "This king", "happy": "And the people", "coats": "They threw", "waved": "They waved", "hos": "Hosanna", "angry": "And some men", "quiet": "Tell them to", "said": "And Jesus said", "stones": "the stones will", "sing": "So would you", "let2": "Or would you"},
        hold=3.6),
    music=dict(sad="m:angry", resolve="m:said"),
    endcard_at="b8-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:there-0.12", "morning", 0.04), ("m:other-0.12", "dusk", 0.04), ("m:this-0.12", "story", 0.04), ("m:said-0.12", "morning", 0.04), ("b8-0.10", "story", 0.04)],
    labels=[("m:hos-0.05", "m:angry-0.20", "HOSANNA!")],
    clip_ok=[(n, "*") for n in THINGS + ("pa", "pb", "h1", "h2", "hA", "hB", "post", "gt")],
    set=dict(road=False, hills=0, stones=3, trees=[], sun=None, clouds=[(-1.6, 4.4, 4.7, 0.8), (1.7, 4.5, 5.2, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jesus=dict(preset="jesus", s=0.0), p1=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), p2=dict(preset="man4", robe=(0.36, 0.50, 0.40), brows=True, s=0.0), own=dict(preset="man2", robe=(0.60, 0.44, 0.24), brows=True, s=0.0), kng=dict(preset="king", robe=(0.44, 0.14, 0.18), hair=(0.18, 0.12, 0.09), brows=True, s=0.0),
        f1=dict(preset="elder", robe=(0.22, 0.24, 0.36), cloth=(0.90, 0.88, 0.82), sash=(0.70, 0.56, 0.26), brows=True, s=0.0), f2=dict(preset="man1", robe=(0.30, 0.22, 0.32), brows=True, s=0.0), c1=dict(preset="woman3", robe=(0.76, 0.48, 0.28), brows=True, s=0.0), c2=dict(preset="boy", robe=(0.30, 0.50, 0.62), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        pa=dict(kind="palm", vis=0.0), pb=dict(kind="palm", vis=0.0), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), post=dict(kind="hitchpost", vis=0.0), gt=dict(kind="citygate", vis=0.0),
        jenny=dict(kind="jenny", vis=0.0), legJ=dict(kind="riderlegs", hold="jenny.robe", vis=0.0, args=dict(robe=(0.86, 0.80, 0.70))), horse=dict(kind="horse", vis=0.0), legK=dict(kind="riderlegs", vis=0.0, args=dict(robe=(0.44, 0.14, 0.18))), crK=dict(kind="crown", vis=0.0),
        crw=dict(kind="palmcrowd", vis=0.0), coats=dict(kind="coatroad", vis=0.0), r1=dict(kind="singrock", vis=0.0), r2=dict(kind="singrock", vis=0.0, args=dict(col=(0.56, 0.54, 0.52))), r3=dict(kind="singrock", vis=0.0, args=dict(col=(0.66, 0.52, 0.42))),
        co1=dict(kind="blanket", vis=0.0, args=dict(L=0.60, w=0.44, h=0.03, col=(0.66, 0.24, 0.20))), co2=dict(kind="blanket", vis=0.0, args=dict(L=0.60, w=0.44, h=0.03, col=(0.24, 0.42, 0.58))),
       
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the rocks will start
        *place("0", "road", "jesus", things=("r1", "r2", "r3")), *road("0"), *rocks("0"), *who("0", "jesus", 0.10, 0.62, 0.05, s=0.98, arms=(-0.6, 0.3)), ("1.6", "jesus", dict(armR=(-1.1, 0.5), head=(0.2, 0, 0.1)), 0.4), ("m:rocks-0.05", "r2", dict(look=1.0), 0.15), ("m:rocks+0.35", "r1", dict(look=1.0), 0.15), ("m:rocks+0.6", "r3", dict(look=1.0), 0.15), *[(f"m:rocks+{0.2 * i:.1f}", n, dict(z=0.05 if (i + j) % 2 else 0.0), 0.18) for i in range(9) for j, n in enumerate(("r1", "r2", "r3"))],
        # on his way
        *place("m:way-0.12", "road", "jesus", "p1", "p2"), *road("m:way-0.12"), *who("m:way-0.12", "jesus", -1.10, -0.15, PI2 - 0.45, s=0.98), *who("m:way-0.12", "p1", 0.42, -0.05, -PI2 + 0.55, s=0.94), *who("m:way-0.12", "p2", 0.86, 0.50, -PI2 + 0.45, s=0.92), *run("m:way-0.05", "jesus", -1.10, -0.15, -0.55, -0.15, 1.5, 0.02, 0.3), ("m:go-0.05", "jesus", dict(armR=(-1.6, 0.45), armL=(-0.4, 0.2)), 0.3), ("m:go+0.3", "p1", dict(head=(0, 0, 0.8)), 0.4),
        *place("m:find-0.12", "village", things=("jenny",)), *thing("m:find-0.12", "hA", -1.10, 2.0, 0.20, 1.35), *thing("m:find-0.12", "hB", 1.25, 2.3, -0.25, 1.35), *thing("m:find-0.12", "post", 0.62, -0.02), *jen("m:find-0.12", -0.35, 0.15, PI2 - 0.45, head=(0.05, 0, -0.3)), ("m:never-0.1", "jenny", dict(head=(-0.10, 0.12, -0.7), joy=1.0), 0.4), ("m:untie-0.1", "jenny", dict(head=(0.05, -0.1, -0.2)), 0.4),
        *place("m:ask-0.12", "road", "jesus", "p1"), *road("m:ask-0.12"), *who("m:ask-0.12", "jesus", -0.42, -0.10, PI2 - 0.65, s=0.98, arms=(-1.2, 0.5)), *who("m:ask-0.12", "p1", 0.48, -0.05, -PI2 + 0.60, s=0.94, armR=(-1.9, -0.36)), ("m:say-0.1", "jesus", dict(armR=(-1.5, 0.2), armL=(-0.4, 0.2)), 0.3), *nod("m:say+1.0", "p1", 2, 0.22, 0.22),
        # there it was
        *place("m:there-0.12", "village", "p1", "p2", things=("jenny",)), *thing("m:there-0.12", "hA", -1.10, 2.0, 0.20, 1.35), *thing("m:there-0.12", "hB", 1.25, 2.3, -0.25, 1.35), *thing("m:there-0.12", "post", 0.72, 0.18), *jen("m:there-0.12", -0.10, 0.35, PI2 - 0.45), *who("m:there-0.12", "p1", -1.25, -0.40, PI2 - 0.3, s=0.92), *who("m:there-0.12", "p2", 0.95, -0.35, -PI2 - 0.5, s=0.90, arms=(-1.3, 0.0)), *run("m:there-0.05", "p1", -1.25, -0.40, -0.78, -0.40, 1.0, 0.03, 0.25),
        *place("m:hey-0.12", "village", "p1", "own", things=("jenny",)), *thing("m:hey-0.12", "hA", -1.10, 2.0, 0.20, 1.35), *thing("m:hey-0.12", "hB", 1.25, 2.3, -0.25, 1.35), *thing("m:hey-0.12", "post", 1.6, 1.2), *jen("m:hey-0.12", 0.05, 0.85, PI2 - 0.5), *who("m:hey-0.12", "own", 0.58, -0.15, -PI2 + 0.55, s=0.94, sad=0.3, arms=(-1.6, 0.7)), *who("m:hey-0.12", "p1", -0.55, -0.15, PI2 - 0.55, s=0.92, arms=(-1.2, 0.5)), ("m:lord-0.05", "p1", dict(armR=(-0.4, 0.2), armL=(-1.4, 0.2), joy=0.5), 0.3), ("m:lord+0.5", "own", dict(arms=(-0.5, 0.2), sad=0.0, joy=0.6), 0.4), ("m:let-0.05", "own", dict(armL=(-1.4, 0.7), joy=1.0, face=-0.3), 0.3),
        # a war horse, a borrowed donkey
        *place("m:other-0.12", "far", "kng", things=("horse", "legK", "crK")), *thing("m:other-0.12", "gt", 0.0, 2.2, 0.0, 1.25), *thing("m:other-0.12", "horse", -0.95, 0.0, PI2 - 0.25, 1.0), ("m:other-0.12", "kng", dict(vis=1.0, hold="horse.robe", x=0.0, y=0.10, z=0.80, s=0.95, kneel=0.8, face=0.0, arms=(-0.75, 0.12), armL=(-2.6, 0.35), head=(-0.10, 0, 0)), 0.04), *held("m:other-0.12", "legK", "horse.robe", 0.0, 0.10, 0.14, 1.0), *held("m:other-0.12", "crK", "kng.robe", 0.0, 0.0, 0.89, 1.0), ("m:other-0.08", "horse", dict(x=0.15), 2.4),
        *place("m:this-0.12", "road", "jesus", things=("jenny", "legJ")), *road("m:this-0.12"), ("m:this-0.12", "kng", dict(hold=None, z=0.0, s=0.0, kneel=0.0), 0.04), *jen("m:this-0.12", -0.55, 0.0, PI2 - 0.35, walk=1.0), *ride("m:this-0.12"), ("m:this-0.08", "jenny", dict(x=0.05, y=-0.05), 2.6), *bob("m:this+0.0", "jenny", 9),
        # the people were so happy
        *place("m:happy-0.12", "road", "c1", "c2", things=("crw",)), *road("m:happy-0.12"), *thing("m:happy-0.12", "crw", 0.0, 0.45, look=1.0), *who("m:happy-0.12", "c1", 0.42, -0.25, -0.15, s=0.90, joy=1.0, arms=(-2.5, 0.5)), *who("m:happy-0.12", "c2", -0.38, -0.30, 0.15, s=0.80, joy=1.0, arms=(-2.5, 0.5)), *hop("m:happy-0.05", "c2", 7, 0.10, 0.14), *hop("m:happy+0.1", "c1", 6, 0.08, 0.15),
        *place("m:coats-0.12", "road", "c1", "c2", things=("coats", "co1", "co2", "crw")), *road("m:coats-0.12"), *thing("m:coats-0.12", "crw", 0.0, 1.10, look=0.8), *thing("m:coats-0.12", "coats", 0.0, -0.45), *who("m:coats-0.12", "c1", 0.55, 0.45, -0.2, s=0.90, joy=1.0, arms=(-2.2, 0.1)), *who("m:coats-0.12", "c2", -0.48, 0.42, 0.2, s=0.80, joy=1.0, arms=(-2.2, 0.1)), ("m:coats-0.12", "co1", dict(vis=1.0, x=0.50, y=0.12, z=0.95, s=1.0, rx=0.9), 0.04), ("m:coats-0.12", "co2", dict(vis=1.0, x=-0.48, y=0.10, z=0.80, s=1.0, rx=0.9), 0.04), ("m:coats+0.35", "co1", dict(y=-0.40, z=0.045, rx=0.0, rz=0.2), 0.45), ("m:coats+0.35", "c1", dict(arms=(-1.0, 0.1), lean=-0.12), 0.4), ("m:coats+0.75", "co2", dict(y=-0.45, z=0.045, rx=0.0, rz=-0.25), 0.45), ("m:coats+0.75", "c2", dict(arms=(-1.0, 0.1), lean=-0.12), 0.4),
        *place("m:waved-0.12", "road", "jesus", things=("jenny", "legJ", "crw", "coats")), *road("m:waved-0.12"), *thing("m:waved-0.12", "crw", 0.0, 0.85, look=1.0), *thing("m:waved-0.12", "coats", 0.0, -0.30, 0.0, 1.05), *jen("m:waved-0.12", -1.05, -0.28, PI2 - 0.20, walk=1.0), *ride("m:waved-0.12", joy=0.5), ("m:waved-0.08", "jenny", dict(x=0.32), "m:angry-0.12"), *bob("m:waved+0.0", "jenny", 21), ("m:hos+0.2", "jesus", dict(armL=(-2.0, 0.6)), 0.4),
        # tell them to be quiet
        *place("m:angry-0.12", "road", "f1", "f2", things=("crw",)), *road("m:angry-0.12"), *thing("m:angry-0.12", "crw", 0.0, 1.45, look=1.0), *who("m:angry-0.12", "f1", -0.40, -0.15, 0.35, s=0.94, sad=0.0, armL="hips", armR="hips"), *who("m:angry-0.12", "f2", 0.42, -0.10, -0.10, s=0.94, armL="hips", armR="hips"), *shake("m:angry+0.3", "f2", 5, 0.25, 0.18), ("m:quiet-0.7", "f1", dict(armR=(-1.8, 0.4), armL=(-0.4, 0.2)), 0.25), *[(f"m:quiet+{-0.4 + 0.22 * i:.2f}", "f1", dict(armR=(-2.1 if i % 2 else -1.6, 0.4)), 0.2) for i in range(9)], ("m:quiet+0.1", "f2", dict(armL=(-1.95, -0.36), armR=(-0.4, 0.2)), 0.3),
        # the stones will shout
        *place("m:said-0.12", "road", "jesus", things=("jenny", "legJ", "r1", "r2", "r3")), *road("m:said-0.12"), *jen("m:said-0.12", 0.0, 0.35, PI2 - 0.55), *ride("m:said-0.12", joy=0.6, head=(0.05, 0, -0.55)), *rocks("m:said-0.12", 0.0, -0.95), ("m:said+0.8", "jesus", dict(armL=(-1.1, 0.4), head=(0.25, 0, -0.55)), 0.4), ("m:stones-0.05", "r1", dict(look=1.0), 0.15), ("m:stones-0.05", "r2", dict(look=1.0), 0.15), ("m:stones-0.05", "r3", dict(look=1.0), 0.15), *[(f"m:stones+{0.2 * i:.1f}", n, dict(z=0.05 if (i + j) % 2 else 0.0), 0.18) for i in range(9) for j, n in enumerate(("r1", "r2", "r3"))], ("m:stones-0.05", "jenny", dict(look=1.0, joy=1.0, head=(0.35, 0, -0.5)), 0.3),
        # would you sing?
        *place("b8-0.10", "road", "pip", things=("r2",)), ("b8-0.10", "jesus", dict(hold=None, z=0.0, s=0.0, kneel=0.0), 0.04), *road("b8-0.10"), *thing("b8-0.10", "r2", 0.40, -0.42, -0.25, 1.05, look=0.0), *pip("b8-0.10", -0.30, -0.42, PI2 - 0.35, s=0.72, head=(0.05, 0, 0)), ("b8+0.7", "pip", dict(face=0.10, look=0.2, head=(0, 0, 0)), 0.4), ("m:let2+0.2", "r2", dict(look=1.0), 0.15), *[(f"m:let2+{0.2 + 0.2 * i:.1f}", "r2", dict(z=0.05 if i % 2 else 0.0), 0.18) for i in range(8)], ("m:let2+1.9", "r2", dict(look=0.0, z=0.0), 0.15), ("m:let2+0.5", "pip", dict(face=0.55), 0.3), ("m:let2+1.9", "pip", dict(face=0.10), 0.3),
    ],
    shots=[
        ("m:way-0.12", (0.02, 0.0, 0.72), -90, 7, 4.3, 45, 0.12),
        ("m:find-0.12", (0.0, 0.1, 0.96), -90, 4, 4.9, 45, 0.06),
        ("m:ask-0.12", (0.05, 0.1, 0.72), -90, 6, 4.4, 45, 0.10),
        ("m:there-0.12", (0.03, 0.0, 1.00), -90, 4, 4.1, 45, 0.05),
        ("m:hey-0.12", (0.0, 0.1, 0.86), -90, 6, 4.9, 45, 0.05),
        ("m:other-0.12", (0.0, 0.1, 0.96), -90, 4, 4.5, 45, 0.06),
        ("m:this-0.12", (0.05, 0.0, 1.10), -90, -2, 5.0, 45, 0.05),
        ("m:happy-0.12", (0.0, 0.0, 0.92), -90, 5, 4.7, 45, 0.06),
        ("m:coats-0.12", (0.0, 0.2, 0.92), -90, 6, 4.8, 45, 0.05),
        ("m:waved-0.12", (0.0, 0.1, 0.74), -90, 13, 4.9, 45, 0.06),
        ("m:angry-0.12", (0.0, 0.2, 0.94), -90, 7, 5.1, 45, 0.05),
        ("m:said-0.12", (0.02, 0.0, 0.98), -90, 4, 4.4, 45, 0.06),
        ("b8-0.10", (0.0, -0.2, 0.84), -90, 9, 5.0, 45, 0.08),
        (None, (0.04, 0.0, 0.58), -90, 9, 4.0, 45, 0.08),
    ],
    sfx=[("m:rocks+0.0", "crowd_shout.wav", 0.05), ("m:hey-0.1", "boing.wav", 0.05), ("m:happy-0.05", "crowd_shout.wav", 0.10), ("m:hos-0.1", "crowd_shout.wav", 0.09), ("m:stones-0.05", "crowd_shout.wav", 0.07), ("m:let2+0.2", "squeak.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)
