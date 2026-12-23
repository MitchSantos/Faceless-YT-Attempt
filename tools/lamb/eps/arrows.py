"""Little Lamb Stories EP98: the secret arrows of David and Jonathan (1 Samuel 20). Family-friendly: two friends, a rock and a code."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(field=("rk", "ta", "tb", "bsA"), hall=("hall", "thr"), road=("pa", "pb"), out=())
WHO = ("jon", "dav", "boy", "saul", "pip")
THINGS = ("bow", "arA",  "spS", "crS", "crT", "tL", "tR", "uL", "uR", "bagD", "gleam")
place = places(SETS, WHO, THINGS)
RX, RY = 0.92, 0.75                         # the big rock; David hides behind it


def machinery(st, t):
    P = st.P
    if st.state["bow"]["vis"] > 0.5:
        k = st.state["bow"]["look"]
        P.bow_pose(st.A["bow"]["root"], max(0.0, k), 1.0 if k > 0.01 else 0.0)
    if st.state["crS"]["vis"] > 0.5:
        st.A["crS"]["root"].matrix_world = st.A["saul"]["head"].matrix_world @ P.stage_matrix().Translation((0, 0, 0.215))
    for n, w, sd in (("tL", "jon", -1), ("tR", "jon", 1), ("uL", "dav", -1), ("uR", "dav", 1)):
        P.tear_pose(st, t, n, w, sd, st.T("m:cried") - 0.1 + (0.5 if sd > 0 else 0.0))


def field(t, rx=RX, ry=RY, s=1.12):
    return thing(t, "rk", rx, ry, 0.4, s, 0.40) + thing(t, "ta", -1.25, 1.5, 0.0, 1.3) + thing(t, "tb", 0.15, 1.9, 0.5, 1.2) + thing(t, "bsA", -0.55, 2.4, 0.0, 1.1)


def shoot(t0, y=0.0, x0=-0.85):
    """Jonathan at the left with his bow, drawing from t0 on; the arrow leaves at t0+0.75."""
    return [(t0, "bow", dict(look=0.05), 0.04), (f"{t0}+0.10", "bow", dict(look=0.95), 0.5), (f"{t0}+0.10", "jon", dict(armR=(-1.45, -0.45)), 0.5), (f"{t0}+0.75", "bow", dict(look=0.0), 0.05), (f"{t0}+0.78", "jon", dict(armR=(-1.45, 0.55)), 0.15)]


def fly(t0, x0, x1, y, z0, top, z1, d, n="arA"):
    """An arrow in a flat arc that ends stuck in the ground."""
    k = [(t0, n, dict(vis=1.0, x=x0, y=y, z=z0, s=1.0, rz=0.0, ry=-0.25), 0.04)]
    for i in range(1, 9):
        u = i / 8
        z = (1 - u) ** 2 * z0 + 2 * u * (1 - u) * top + u * u * z1
        dz = 2 * (1 - u) * (top - z0) + 2 * u * (z1 - top)
        k.append((f"{t0}+{d * (i - 1) / 8:.3f}", n, dict(x=x0 + (x1 - x0) * u, z=z, ry=-math.atan2(dz, x1 - x0) if i < 8 else 0.95), d / 8))
    return k


EP = dict(
    slug="arrows", title="THE SECRET ARROWS", ref="1 Samuel 20",
    verse=["\u201cThe LORD be between me and thee,", "and between my seed and thy seed for ever.\u201d"],
    verse_ref="1 SAMUEL 20:42 (KJV)",
    vo=dict(
        text=("The boy thought it was just a game. But those arrows were a secret code.\n"
              "King Saul wanted to kill David. And David's best friend was... the king's own son. Jonathan.\n"
              "So they made a plan. \"Hide behind the big rock. In three days, I'll come out, and I'll shoot some arrows.\"\n"
              "\"If I yell, they're right here, then come home. You're safe. But if I yell, they're far away... then run.\"\n"
              "And three days later, Jonathan came to the field, with his bow. And with a boy, to pick up the arrows.\n"
              "And he shot. And the arrow went right over the boy's head. And Jonathan yelled, \"It's far away! Hurry! Don't stop!\"\n"
              "The boy just ran to get it. But behind the rock... David knew.\n"
              "So Jonathan sent the boy home. And David came out. And they hugged. And they both cried.\n"
              "Jonathan was supposed to be the next king. And he saved the one who would take his place.\n"
              "Who's the friend who tells you the truth, even when it hurts?"),
        beats=["The boy thought it", "King Saul wanted to", "So they made a", "\"If I yell, they're", "And three days later,", "And he shot. And", "The boy just ran", "So Jonathan sent the", "Jonathan was supposed to", "Who's the friend who"],
        marks={"but": "But those", "saul": "King Saul", "best": "And David's best", "son": "the king's own", "plan": "So they made", "hide": "Hide behind", "three": "In three days", "ill": "I'll come out", "shoot": "and I'll shoot", "yell": "If I yell", "here": "they're right here", "safe": "You're safe", "far": "But if I yell", "away": "they're far", "run": "then run", "later": "And three days", "bow": "with his bow", "boy": "And with a boy", "shot": "And he shot", "over": "And the arrow", "yelled": "And Jonathan yelled", "its": "It's far", "just": "The boy just", "behind": "But behind", "knew": "David knew", "home": "So Jonathan sent", "out": "And David came", "hug": "And they hugged", "cried": "And they both", "next": "Jonathan was", "saved": "And he saved", "who": "Who's the", "truth": "who tells"},
        hold=3.6),
    music=dict(sad="m:behind", resolve="m:saved"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "morning", 0.04), ("m:saul-0.12", "dusk", 0.04), ("m:best-0.12", "story", 0.04), ("m:later-0.12", "morning", 0.04), ("m:next-0.12", "story", 0.04), ("m:saved-0.12", "dusk", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:here+0.1", "m:far-0.20", "RIGHT HERE = SAFE"), ("m:away+0.1", "m:later-0.20", "FAR AWAY = RUN"), ("m:its+0.0", "m:just-0.20", "FAR AWAY!")],
    clip_ok=[(n, "*") for n in THINGS + ("rk", "ta", "tb", "bsA", "hall", "thr", "pa", "pb")] + [("jon", "dav")],
    set=dict(road=False, hills=0, stones=3, trees=[], sun=None, clouds=[(-1.6, 4.4, 4.6, 0.8), (1.7, 4.5, 5.1, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jon=dict(preset="man4", robe=(0.24, 0.36, 0.56), hair=(0.18, 0.11, 0.06), sash="gold", brows=True, s=0.0), dav=dict(preset="man4", robe=(0.44, 0.52, 0.32), hair=(0.42, 0.20, 0.09), beard=False, sash=(0.62, 0.22, 0.16), brows=True, s=0.0),
        boy=dict(preset="boy", robe=(0.80, 0.50, 0.28), brows=True, s=0.0), saul=dict(preset="king", robe=(0.48, 0.18, 0.22), hair=(0.20, 0.13, 0.09), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rk=dict(kind="boulder", vis=0.0), ta=dict(kind="grasstuft", vis=0.0), tb=dict(kind="grasstuft", vis=0.0), bsA=dict(kind="bush", vis=0.0), hall=dict(kind="hall", vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), thr=dict(kind="throne", vis=0.0), pa=dict(kind="olive", vis=0.0), pb=dict(kind="bush", vis=0.0),
        bow=dict(kind="bow", vis=0.0, args=dict(H=0.85)), arA=dict(kind="arrow", vis=0.0, args=dict(L=0.62, big=True)), spS=dict(kind="spear", vis=0.0), crS=dict(kind="crown", vis=0.0), crT=dict(kind="crown", vis=0.0), tL=dict(kind="tear", vis=0.0), tR=dict(kind="tear", vis=0.0), uL=dict(kind="tear", vis=0.0), uR=dict(kind="tear", vis=0.0), bagD=dict(kind="sack", vis=0.0),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=18.0, r=0.4, count=36, size=0.3)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # just a game
        *place("0", "field", "boy", things=("arA",)), *field("0"), ("0", "arA", dict(vis=0.0), 0.04), *who("0", "boy", -0.95, -0.25, PI2 - 0.3, s=0.80, joy=1.0), *run("0.05", "boy", -0.95, -0.25, 0.18, -0.25, 1.5, 0.08, 0.14), *fly("0.25", -1.6, 0.62, -0.30, 1.35, 1.75, 0.20, 0.8), ("1.6", "boy", dict(kneel=0.35, armR=(-1.0, 0.1), lean=-0.10), 0.3), ("2.05", "boy", dict(kneel=0.0, lean=0.0, armR=(-2.5, 0.5), armL=(-2.3, 0.5), face=0.0), 0.3), ("2.0", "arA", dict(hold="boy.R", x=0.0, y=0.0, z=0.0, ry=-0.6), 0.04), *hop("2.3", "boy", 2, 0.09, 0.15),
        *place("m:but-0.12", "field", "dav", things=("arA",)), *field("m:but-0.12"), ("m:but-0.12", "arA", dict(vis=1.0, hold=None, x=0.05, y=-0.55, z=0.20, s=1.2, ry=0.95, rz=0.25), 0.04), *who("m:but-0.12", "dav", RX - 0.12, RY + 0.75, -0.55, s=0.88, kneel=0.75), ("m:but+0.4", "dav", dict(kneel=0.35, x=RX - 0.42), 0.5),
        # King Saul, and Jonathan
        *place("m:saul-0.12", "hall", "saul", things=("spS", "crS")), *thing("m:saul-0.12", "hall", 0.0, -0.55), *thing("m:saul-0.12", "thr", 0.0, 0.88), *who("m:saul-0.12", "saul", 0.0, 0.93, 0.0, kneel=0.62, z=0.18, armL=(-0.95, 0.12), armR=(-1.25, 0.25), sad=0.4, head=(0.12, 0, 0)), *held("m:saul-0.12", "spS", "saul.R", 0.0, 0.0, -0.55, 0.85), *shake("m:saul+0.4", "saul", 4, 0.22, 0.2),
        *place("m:best-0.12", "field", "dav", "jon"), *field("m:best-0.12", 1.25, 1.5), *who("m:best-0.12", "dav", -0.36, -0.05, 0.12, s=0.92, joy=0.8, armR=(-0.4, 0.3)), *who("m:best-0.12", "jon", 0.36, -0.05, -0.12, s=0.92, joy=0.8, armL=(-0.4, 0.3)), ("m:best+0.7", "jon", dict(armR=(-2.3, 0.5)), 0.3), *[(f"m:best+{1.0 + 0.22 * i:.2f}", "jon", dict(armR=(-2.3, 0.75 if i % 2 else 0.35)), 0.2) for i in range(5)], ("m:son-0.1", "jon", dict(armR=(-0.3, 0.2), joy=0.2, head=(0, 0, 0.5)), 0.3), ("m:son+0.2", "dav", dict(joy=0.0, head=(0, 0, -0.5)), 0.3),
        # the plan
        *place("m:plan-0.12", "field", "dav", "jon"), *field("m:plan-0.12"), *who("m:plan-0.12", "jon", -0.62, -0.10, PI2 - 0.45, s=0.92, arms=(-1.1, 0.2)), *who("m:plan-0.12", "dav", 0.16, -0.20, -PI2 + 0.45, s=0.92), ("m:hide-0.05", "jon", dict(armL=(-0.4, 0.2), armR=(-1.6, 0.15)), 0.25), ("m:hide+0.4", "dav", dict(face=PI2 + 0.7), 0.3),
        *place("m:three-0.12", "field", "jon", things=("bow", "arA")), *field("m:three-0.12", 1.35, 1.2), ("m:three-0.12", "arA", dict(vis=0.0), 0.04), *who("m:three-0.12", "jon", 0.0, -0.15, 0.10, s=0.92, armR=(-2.2, 0.45), armL=(-0.3, 0.2)), ("m:three-0.12", "bow", dict(vis=0.0, look=0.0), 0.04), ("m:ill-0.05", "jon", dict(face=PI2 - 0.45, armL=(-1.55, 0.02), armR=(-1.25, -0.40)), 0.3), ("m:ill+0.1", "bow", dict(vis=1.0, hold="jon.L", x=0.0, y=-0.02, z=0.0, s=1.0, rz=-0.45, look=0.05), 0.04), ("m:shoot-0.1", "bow", dict(look=0.9), 0.5), ("m:shoot+0.55", "bow", dict(look=0.0), 0.05),
        # right here = safe; far away = run
        *place("m:yell-0.12", "field", "dav", "boy", things=("arA", "bow")), ("m:yell-0.12", "bow", dict(vis=0.0, hold=None), 0.04), *field("m:yell-0.12"), ("m:yell-0.12", "arA", dict(vis=0.0), 0.04), *who("m:yell-0.12", "boy", -0.15, -0.35, -PI2 + 0.6, s=0.80), *who("m:yell-0.12", "dav", RX - 0.42, RY + 0.75, -0.55, s=0.90, kneel=0.45), *fly("m:here-0.35", -1.7, -0.62, -0.35, 1.2, 1.5, 0.20, 0.5), ("m:here+0.3", "boy", dict(armL=(-1.4, 0.2)), 0.25), ("m:safe-0.3", "dav", dict(kneel=0.0, joy=1.0, x=0.28, y=RY + 0.20, face=-0.2, arms=(-2.4, 0.5)), 0.4), *hop("m:safe+0.15", "dav", 3, 0.08, 0.14),
        *place("m:far-0.12", "field", "dav", "boy", things=("arA",)), *field("m:far-0.12"), ("m:far-0.12", "arA", dict(vis=0.0), 0.04), *who("m:far-0.12", "boy", -0.15, -0.35, -PI2 + 0.6, s=0.80), *who("m:far-0.12", "dav", RX - 0.42, RY + 0.75, -0.55, s=0.90, kneel=0.45), *fly("m:away-0.30", -1.6, 2.2, -0.35, 1.35, 1.9, 0.5, 0.7), ("m:away-0.05", "boy", dict(face=PI2 - 0.4), 0.4), ("m:run-0.15", "dav", dict(kneel=0.0, sad=0.8, face=-PI2 + 0.2), 0.25), *run("m:run+0.05", "dav", RX - 0.42, RY + 0.75, -1.9, RY + 0.55, 1.2, 0.09, 0.13),
        # three days later
        *place("m:later-0.12", "field", "jon", "boy", "dav", things=("bow",)), *field("m:later-0.12"), *who("m:later-0.12", "jon", -1.10, -0.10, PI2 - 0.2, s=0.92, armL=(-1.0, 0.1)), *held("m:later-0.12", "bow", "jon.L", 0.0, -0.02, 0.0, 1.0, rz=-0.2), *who("m:later-0.12", "boy", -2.0, -0.66, PI2 - 0.2, s=0.80, joy=0.8), *run("m:later-0.05", "jon", -1.10, -0.10, -0.45, -0.10, 1.8, 0.02, 0.3), *run("m:later+0.05", "boy", -2.0, -0.66, 0.22, -0.66, 3.0, 0.07, 0.16), *who("m:later-0.12", "dav", RX - 0.12, RY + 0.80, -0.55, s=0.88, kneel=0.80), ("m:boy+0.3", "dav", dict(kneel=0.40, x=RX - 0.42), 0.4), ("m:boy+0.2", "jon", dict(face=0.35, head=(0, 0, 0)), 0.3),
        # he shot
        *place("m:shot-0.12", "field", "jon", "boy", things=("bow", "arA")), *field("m:shot-0.12", 1.6, 1.3), ("m:shot-0.12", "arA", dict(vis=0.0), 0.04), *who("m:shot-0.12", "jon", -0.62, -0.05, PI2 - 0.30, s=0.92, armL=(-1.55, 0.02), armR=(-1.30, -0.35)), *held("m:shot-0.12", "bow", "jon.L", 0.0, -0.02, 0.0, 1.0, rz=0.0, look=0.05), *who("m:shot-0.12", "boy", 0.72, -0.10, PI2 - 0.4, s=0.80), *shoot("m:shot-0.05"), *fly("m:over-0.05", -0.05, 2.6, -0.08, 1.05, 2.05, 1.3, 0.75), *run("m:shot+0.3", "boy", 0.72, -0.10, 0.90, -0.10, 0.6, 0.05, 0.14), ("m:over+0.15", "boy", dict(head=(-0.4, 0, 0), arms=(-2.2, 0.4)), 0.2),
        *place("m:yelled-0.12", "field", "jon", things=("bow",)), *field("m:yelled-0.12", -1.3, 1.6), ("m:yelled-0.12", "bow", dict(vis=0.0, hold=None), 0.04), *who("m:yelled-0.12", "jon", 0.0, -0.10, 0.35, s=0.94, arms=(-1.85, -0.36), head=(-0.12, 0, 0)), *[(f"m:its+{0.0 + 0.30 * i:.2f}", "jon", dict(lean=-0.10 if i % 2 == 0 else 0.0), 0.2) for i in range(9)],
        # the boy just ran
        *place("m:just-0.12", "field", "boy", things=("arA",)), *field("m:just-0.12", -1.4, 1.5), *thing("m:just-0.12", "arA", 0.62, -0.30, 0.0, 1.0, 0.20, ry=0.95), *who("m:just-0.12", "boy", -1.25, -0.30, PI2 - 0.3, s=0.80, joy=1.0), *run("m:just-0.05", "boy", -1.25, -0.30, 0.18, -0.30, 1.5, 0.09, 0.13), ("m:just+1.55", "boy", dict(kneel=0.35, armR=(-1.0, 0.1), lean=-0.10), 0.3),
        *place("m:behind-0.12", "field", "dav", things=()), *field("m:behind-0.12", 0.42, 0.55, 1.15), *who("m:behind-0.12", "dav", -0.42, 0.55, 0.45, s=0.92, kneel=0.90, sad=0.4), ("m:knew-0.1", "dav", dict(sad=1.0, head=(0.35, 0, 0.15), face=0.25), 0.6),
        # they hugged
        *place("m:home-0.12", "field", "jon", "boy", things=("bow",)), *field("m:home-0.12"), *who("m:home-0.12", "jon", 0.05, -0.10, -PI2 + 0.45, s=0.92), *who("m:home-0.12", "boy", -0.55, -0.20, -PI2 + 0.2, s=0.80, armL=(-1.3, 0.1)), *held("m:home-0.12", "bow", "boy.L", 0.0, -0.02, 0.0, 0.8, rz=PI, look=0.0), *run("m:home+0.2", "boy", -0.55, -0.20, -1.8, -0.20, 1.6, 0.05, 0.16), ("m:home+0.3", "jon", dict(armL=(-2.2, 0.5)), 0.3),
        *place("m:out-0.12", "field", "jon", "dav", things=("tL", "tR", "uL", "uR", "bow")), ("m:out-0.12", "bow", dict(vis=0.0, hold=None), 0.04), *field("m:out-0.12"), *who("m:out-0.12", "jon", -0.62, -0.10, PI2 - 0.10, s=0.92, arms=(-0.5, 0.2), sad=0.5), *who("m:out-0.12", "dav", 0.20, 0.55, -PI2 + 0.3, s=0.92, sad=0.8), *run("m:out-0.05", "dav", 0.55, 0.60, -0.05, -0.10, 0.9, 0.06, 0.15), ("m:hug-0.12", "jon", dict(x=-0.42, lean=-0.10, face=PI2 - 0.22, arms=(-1.55, -0.30), eyes=1.0, sad=0.6, head=(0.10, 0, 0.10)), 0.25), ("m:hug-0.08", "dav", dict(x=0.05, y=-0.10, lean=-0.10, face=-PI2 + 0.22, arms=(-1.45, -0.30), eyes=1.0, sad=0.6, head=(0.10, 0, -0.10)), 0.25), *[(f"m:cried+{0.1 + 0.28 * i:.2f}", n, dict(rz=0.03 if i % 2 else -0.03), 0.26) for i in range(5) for n in ("jon", "dav")],
        # the one who would take his place
        *place("m:next-0.12", "hall", "jon", things=("crT",)), *thing("m:next-0.12", "hall", 0.0, -0.55), *thing("m:next-0.12", "thr", 0.0, 0.88), ("m:next-0.12", "crT", dict(vis=1.0, x=0.0, y=0.80, z=0.42, s=1.15, rz=0.0), 0.04), *who("m:next-0.12", "jon", -0.66, 0.0, PI - 0.6, s=0.92), ("m:next+0.9", "jon", dict(face=0.25, head=(0, 0, 0)), 0.5), ("m:next+1.5", "jon", dict(armL=(-1.2, 0.7)), 0.35),
        *place("m:saved-0.12", "road", "jon", "dav", things=("bagD",)), *thing("m:saved-0.12", "pa", 1.35, 1.7, 0.0, 1.0), *thing("m:saved-0.12", "pb", -1.3, 2.2, 0.0, 1.1), *who("m:saved-0.12", "jon", -0.55, -0.45, PI2 + 0.6, s=0.94, armL=(-0.3, 0.2), armR=(-2.4, 0.5)), *who("m:saved-0.12", "dav", 0.45, 0.70, PI2 + 0.7, s=0.88), ("m:saved-0.12", "bagD", dict(vis=0.0), 0.04), *run("m:saved+0.0", "dav", 0.20, 0.50, 0.62, 1.35, 2.4, 0.03, 0.22), ("m:saved+2.3", "dav", dict(face=-0.45, armL=(-2.4, 0.5)), 0.3), *[(f"m:saved+{0.2 + 0.26 * i:.2f}", "jon", dict(armR=(-2.4, 0.75 if i % 2 else 0.35)), 0.24) for i in range(16)],
        # who's the friend?
        *place("b9-0.10", "field", "pip", things=("arA",)), *field("b9-0.10", 1.2, 1.2), ("b9-0.10", "arA", dict(vis=1.0, hold=None, x=0.42, y=-0.42, z=0.20, s=1.1, ry=0.95, rz=0.2), 0.04), *pip("b9-0.10", -0.28, -0.42, PI2 - 0.35, s=0.72, head=(0.1, 0, 0)), ("b9+1.0", "pip", dict(face=0.10, look=0.2, head=(0, 0, 0)), 0.45),
    ],
    shots=[
        ("m:but-0.12", (-0.05, 0.1, 0.84), -90, 6, 4.2, 45, 0.08),
        ("m:saul-0.12", (0.22, 0.2, 0.60), -90, 7, 3.9, 45, 0.08),
        ("m:best-0.12", (0.0, 0.8, 0.98), -90, 2, 4.0, 45, 0.08),
        ("m:plan-0.12", (0.0, 0.0, 0.92), -90, 4, 3.8, 45, 0.08),
        ("m:three-0.12", (0.05, 0.2, 0.88), -90, 6, 4.8, 45, 0.05),
        ("m:yell-0.12", (0.10, 0.0, 0.96), -90, 4, 4.0, 45, 0.06),
        ("m:far-0.12", (0.0, 0.2, 0.86), -90, 7, 4.7, 45, 0.05),
        ("m:later-0.12", (0.0, 0.2, 0.90), -90, 7, 4.9, 45, 0.05),
        ("m:shot-0.12", (0.05, 0.2, 0.90), -90, 6, 5.0, 45, 0.06),
        ("m:yelled-0.12", (0.10, 0.0, 1.06), -90, 3, 4.8, 45, 0.05),
        ("m:just-0.12", (0.0, 0.0, 0.98), -90, 4, 3.5, 45, 0.10),
        ("m:behind-0.12", (0.0, 0.0, 0.80), -90, 6, 4.4, 45, 0.05),
        ("m:home-0.12", (-0.10, 0.4, 0.70), -90, 6, 3.8, 45, 0.12),
        ("m:out-0.12", (-0.20, 0.2, 0.92), -90, 5, 4.8, 45, 0.05),
        ("m:next-0.12", (-0.18, 0.0, 0.92), -90, 4, 3.9, 45, 0.10),
        ("m:saved-0.12", (-0.10, 0.3, 0.98), -90, 4, 4.8, 45, 0.08),
        ("b9-0.10", (0.05, 0.3, 0.96), -90, 5, 4.9, 45, 0.10),
        (None, (0.06, 0.0, 0.58), -90, 9, 4.0, 45, 0.08),
    ],
    sfx=[("0.25", "zip-up.wav", 0.05), ("m:here-0.35", "zip-up.wav", 0.05), ("m:here+0.1", "knock.wav", 0.06), ("m:away-0.30", "zip-up.wav", 0.06), ("m:over-0.05", "zip-up.wav", 0.07), ("m:saved+0.1", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)
