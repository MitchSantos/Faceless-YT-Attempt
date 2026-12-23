"""Little Lamb Stories EP82: the captain who said "just say the word" (Luke 7:1-10, Matthew 8:5-13). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(street=("h1",), town=("h1", "h2"), room=("loft", "lamp", "bed"), yard=(), out=())
WHO = ("jesus", "cap", "f1", "f2", "sick", "sol", "peter", "john", "pip")
THINGS = ("roomL", "pill", "blk", "blkF", "helmC", "helmS", "spearS", "squad", "guests", "gleam", "broomH", "snk", "flag")
place = places(SETS, WHO, THINGS)


def room(t, k=0.6, bed=True):
    return thing(t, "loft", 0.0, 0.62) + thing(t, "lamp", 1.24, 1.10, 0.0, 1.0, 0.95) + [(t, "roomL", dict(vis=1.0, lit=k), 0.04)] + (thing(t, "bed", 0.0, 0.05, 0.0, 1.0) + thing(t, "pill", -0.49, 0.05, 0.0, 1.0, 0.27) if bed else [(t, "bed", dict(vis=0.0), 0.04), (t, "pill", dict(vis=0.0), 0.04)])


def sickbed(t, **ch):
    return who(t, "sick", 0.42, 0.05, PI2, s=0.84, lie=1.0, z=0.325, **{**dict(eyes=1.0, sad=1.0), **ch}) + thing(t, "blk", 0.14, 0.05, 0.0, 1.0, 0.255)


def cap(t, x, y, face, **ch):
    return who(t, "cap", x, y, face, **ch) + held(t, "helmC", "cap.robe", 0.0, 0.0, 1.205, 1.0)


def sol(t, x, y, face, **ch):
    return who(t, "sol", x, y, face, **{**dict(s=0.88), **ch}) + held(t, "helmS", "sol.robe", 0.0, 0.0, 1.205, 1.0) + held(t, "spearS", "sol.R", 0.0, -0.03, 0.0, 0.85)


def door(t, x=0.45, y=1.25, s=1.65):
    return thing(t, "h1", x, y, -0.12, s)


EP = dict(
    slug="word", title="JUST SAY THE WORD", ref="Matthew 8",
    verse=["\u201c\u2026but speak the word only, and my", "servant shall be healed.\u201d"],
    verse_ref="MATTHEW 8:8 (KJV)",
    vo=dict(
        text=("Jesus was almost at the door. And the man said, \"Stop. You don't have to come in.\"\n"
              "He was a Roman captain. He had a hundred soldiers. And at home, his servant was very sick.\n"
              "So he asked for Jesus. And Jesus was on his way.\n"
              "But the captain sent his friends outside. \"Lord, I'm not good enough to have you in my house. Just say the word.\"\n"
              "\"I know how it works,\" he said. \"I tell a soldier, go! And he goes. I say, come! And he comes. So you just say it... and it'll happen.\"\n"
              "And Jesus stopped. And he was amazed. That almost never happens in the Bible. Jesus... was amazed.\n"
              "He turned around to all the people. \"I haven't found faith like this anywhere!\"\n"
              "And the friends went back to the house. And the servant was up. He was fine!\n"
              "And Jesus never even touched the door.\n"
              "Who needs you to ask for them today?"),
        beats=["Jesus was almost at", "He was a Roman", "So he asked for", "But the captain sent", "\"I know how it", "And Jesus stopped. And", "He turned around to", "And the friends went", "And Jesus never even", "Who needs you to"],
        marks={"man": "And the man said", "stop": "Stop", "dont": "You don't have", "hundred": "He had a hundred", "home": "And at home", "sick": "was very sick", "way": "And Jesus was on", "friends": "sent his friends", "good": "I'm not good", "just": "Just say", "know": "I know how", "tell": "I tell a soldier", "go": "go!", "goes": "And he goes", "come": "come!", "comes": "And he comes", "you": "So you just", "happen": "it'll happen", "amazed": "And he was amazed", "almost": "That almost never", "jesus": "Jesus... was", "faith": "I haven't found", "up": "was up", "fine": "He was fine", "never": "never even", "who": "Who needs"},
        hold=3.6),
    music=dict(sad="m:home", resolve="m:up"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=None,
    mood=[("0", "story", 0.04), ("m:home-0.12", "dusk", 0.04), ("b2-0.10", "story", 0.04)],
    labels=[("m:hundred-0.05", "m:home-0.15", "100 SOLDIERS"), ("m:go-0.05", "m:go+0.75", "GO!"), ("m:come-0.05", "m:come+0.75", "COME!"), ("m:jesus-0.05", "b6-0.15", "AMAZED")],
    clip_ok=[(n, "*") for n in THINGS + ("loft", "lamp", "bed", "h1", "h2")],
    set=dict(road=False, hills=0, stones=4, trees=[(-3.7, 3.0, 1.0), (3.8, 3.1, 1.0)], sun=None, clouds=[(-1.6, 4.0, 4.3, 0.8), (1.7, 4.1, 4.9, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.0)],
             decor=[("mound", dict(at=(-2.0, 3.75), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 3.95), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.7), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jesus=dict(preset="jesus", s=0.0), cap=dict(preset="man4", robe=(0.62, 0.16, 0.13), beard=False, brows=True, s=0.0), f1=dict(preset="man1", robe=(0.36, 0.42, 0.58), cloth=(0.94, 0.88, 0.74), brows=True, s=0.0), f2=dict(preset="man2", robe=(0.56, 0.44, 0.28), brows=True, s=0.0), sick=dict(preset="man3", robe=(0.90, 0.82, 0.62), beard=False, brows=True, s=0.0), sol=dict(preset="man4", robe=(0.46, 0.26, 0.20), beard=False, brows=True, s=0.0),
        peter=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), john=dict(preset="man4", robe=(0.36, 0.50, 0.40), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), loft=dict(kind="loft", vis=0.0), lamp=dict(kind="torch", vis=0.0, args=dict(power=9.0)), bed=dict(kind="lowbed", vis=0.0), pill=dict(kind="pillow", vis=0.0), blk=dict(kind="blanket", vis=0.0, args=dict(L=0.72, w=0.32, h=0.37, col=(0.52, 0.32, 0.26))), blkF=dict(kind="blanket", vis=0.0, args=dict(L=0.42, w=0.24, flat=True, col=(0.52, 0.32, 0.26))),
        helmC=dict(kind="helmet", vis=0.0), helmS=dict(kind="helmet", vis=0.0), spearS=dict(kind="spear", vis=0.0), squad=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 5), (0.46, 6), (0.92, 7), (1.38, 8), (1.84, 9)))), guests=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7), (0.88, 6)), s=0.84, gap=0.50)), broomH=dict(kind="besom", vis=0.0), snk=dict(kind="snack", vis=0.0), flag=dict(kind="stool", vis=0.0),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), roomL=dict(kind="glow", x=-0.60, y=-1.2, z=1.55, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.5)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # almost at the door
        *place("0", "street", "jesus", "f1"), *door("0"), *who("0", "jesus", -0.80, -0.10, PI2 - 0.30), *who("0", "f1", 0.62, -0.05, -PI2 + 0.40), *run("0.05", "jesus", -0.80, -0.10, -0.30, -0.05, 1.5, 0.05, 0.25), ("m:man-0.1", "f1", dict(armR=(-1.55, 0.25)), 0.3), ("m:stop-0.1", "f1", dict(arms=(-1.65, 0.20)), 0.2), ("m:stop+0.0", "jesus", dict(head=(0, 0, 0), arms=(-0.5, 0.4)), 0.25), *shake("m:dont+0.2", "f1", 5, 0.20, 0.17),
        # a captain with a hundred soldiers
        *place("b1-0.10", "yard", "cap", things=("helmC", "squad")), *cap("b1-0.10", 0.0, -0.40, 0.0, armL="hips", armR="hips", proud=0.6), *thing("b1-0.10", "squad", 0.0, 0.85), ("m:hundred-0.05", "cap", dict(armL=(-1.4, 0.95)), 0.35), ("m:hundred+0.9", "cap", dict(armL=(-0.3, 0.2)), 0.35),
        *place("m:home-0.12", "room", "sick", "cap", things=("roomL", "pill", "blk")), *room("m:home-0.12", 0.45), *sickbed("m:home-0.12"), *who("m:home-0.12", "cap", 0.52, 0.80, -0.35, sad=1.0, head=(0.35, 0, 0), arms=(-1.2, -0.30)), *[(f"m:home+{0.4 + 0.5 * i:.2f}", "sick", dict(head=(0.0, 0.0, 0.18 if i % 2 else -0.18)), 0.45) for i in range(6)], *shake("m:sick+0.1", "cap", 5, 0.18, 0.2),
        # Jesus was on his way
        *place("b2-0.10", "town", "f1", "f2", "jesus"), *thing("b2-0.10", "h1", -1.10, 2.0, 0.20, 1.35), *thing("b2-0.10", "h2", 1.25, 2.3, -0.25, 1.35), *who("b2-0.10", "jesus", 0.45, -0.05, -PI2 + 0.55), *who("b2-0.10", "f1", -0.40, -0.10, PI2 - 0.45, arms=(-1.6, 0.25), sad=0.5), *who("b2-0.10", "f2", -0.98, 0.35, PI2 - 0.45, arms=(-1.7, -0.32), sad=0.5), *nod("b2+1.0", "jesus", 4), ("m:way-0.15", "jesus", dict(face=0.55, joy=0.5), 0.3), *[k for i, (n, x) in enumerate((("jesus", 0.45), ("f1", -0.40), ("f2", -0.98))) for k in [(f"m:way+{0.10 * i:.2f}", n, dict(face=PI2 - 0.30, arms=(-0.4, 0.2)), 0.3)] + run(f"m:way+{0.15 + 0.10 * i:.2f}", n, x, (-0.05, -0.10, 0.35)[i], x + 0.55, (-0.05, -0.10, 0.35)[i], 1.6, 0.05, 0.22)],
        # but the captain sent his friends outside
        *place("b3-0.10", "room", "cap", "f1", "f2", things=("roomL",)), *room("b3-0.10", 0.6, bed=False), *who("b3-0.10", "cap", -0.45, 0.15, PI2 - 0.45, sad=0.5), *who("b3-0.10", "f1", 0.35, 0.05, -PI2 + 0.45), *who("b3-0.10", "f2", 0.92, 0.45, -PI2 + 0.45), ("b3+0.5", "cap", dict(armL=(-1.6, 0.35)), 0.3), ("m:friends+0.2", "f1", dict(face=PI2), 0.3), *run("m:friends+0.45", "f1", 0.35, 0.05, 1.35, 0.0, 0.9, 0.06, 0.16), ("m:friends+0.1", "f2", dict(face=PI2), 0.3), *run("m:friends+0.3", "f2", 0.92, 0.45, 1.75, 0.40, 0.8, 0.06, 0.16),
        *place("m:good-0.75", "street", "jesus", "f1", "f2", "peter"), *door("m:good-0.75"), *who("m:good-0.75", "jesus", -0.55, -0.05, PI2 - 0.50), *who("m:good-0.75", "peter", -1.05, 0.55, PI2 - 0.55), *who("m:good-0.75", "f1", 0.35, -0.12, -PI2 + 0.55, arms=(-1.3, 0.35)), *who("m:good-0.75", "f2", 0.92, 0.25, -PI2 + 0.45), ("m:good-0.05", "f1", dict(arms=(-2.1, -0.35), head=(0.30, 0, 0), sad=0.4), 0.35), *shake("m:good+0.6", "f1", 5, 0.2, 0.17), ("m:just-0.15", "f1", dict(arms=(-1.3, 0.75), head=(-0.05, 0, 0), sad=0.0), 0.3), ("m:just+0.4", "jesus", dict(head=(0, 0.2, 0)), 0.4),
        # go, and he goes; come, and he comes
        *place("b4-0.10", "yard", "cap", things=("helmC", "squad")), *cap("b4-0.10", 0.0, -0.30, 0.0), *thing("b4-0.10", "squad", 0.0, 1.25), ("b4+0.5", "cap", dict(armR=(-2.2, 0.25), head=(0, 0.1, 0)), 0.3), ("b4+1.6", "cap", dict(armR=(-0.4, 0.2)), 0.3),
        *place("m:tell-0.12", "yard", "cap", "sol", things=("helmC", "helmS", "spearS", "squad")), *thing("m:tell-0.12", "squad", 0.0, 1.55), *cap("m:tell-0.12", -0.62, -0.15, PI2 - 0.50), *sol("m:tell-0.12", 0.42, -0.15, -PI2 + 0.45, armR=(-1.0, 0.25)), ("m:go-0.08", "cap", dict(armL=(-1.6, 0.25)), 0.12), ("m:goes-0.35", "sol", dict(face=PI2), 0.2), *run("m:goes-0.15", "sol", 0.42, -0.15, 2.0, -0.10, 0.75, 0.10, 0.12), ("m:goes+0.8", "cap", dict(armL=(-0.4, 0.2)), 0.3), ("m:come-0.08", "cap", dict(armL=(-2.4, 0.15)), 0.12), ("m:come+0.15", "cap", dict(armL=(-1.3, 0.0)), 0.18), ("m:comes-0.35", "sol", dict(face=-PI2), 0.05), *run("m:comes-0.30", "sol", 2.0, -0.10, 0.42, -0.15, 0.75, 0.10, 0.12), ("m:comes+0.55", "sol", dict(face=-PI2 + 0.45, armL=(-2.75, -0.15)), 0.2), ("m:comes+1.1", "cap", dict(armL=(-0.3, 0.1)), 0.3),
        *[("m:you-0.20", n, dict(vis=0.0), 0.04) for n in ("helmS", "spearS")], ("m:you-0.20", "sol", dict(s=0.0), 0.04), ("m:you-0.15", "cap", dict(face=0.10, arms=(-1.2, 0.80)), 0.35), ("m:happen-0.7", "cap", dict(arms=(-0.5, 0.3), head=(0.15, 0, 0)), 0.4), *nod("m:happen+0.0", "cap", 4),
        # and Jesus was amazed
        *place("b5-0.10", "street", "jesus", "peter", "john", "f1"), *door("b5-0.10", 0.75, 1.65), *who("b5-0.10", "jesus", 0.0, -0.20, 0.35), *who("b5-0.10", "peter", -0.88, 0.40, 0.45), *who("b5-0.10", "john", -0.45, 0.95, 0.30), *who("b5-0.10", "f1", 0.92, 0.10, -PI2 + 0.55), ("b5+0.5", "jesus", dict(face=0.0), 0.4), ("m:amazed-0.1", "jesus", dict(arms=(-1.0, 0.80), head=(-0.10, 0, 0), joy=0.5), 0.3), ("m:almost-0.1", "peter", dict(head=(0, 0, 0.5), arms=(-1.0, 0.4)), 0.35), ("m:almost+0.3", "john", dict(head=(0, 0, -0.5)), 0.35),
        ("m:jesus-0.15", "jesus", dict(arms=(-1.9, 0.80), joy=1.0, head=(-0.12, 0.10, 0)), 0.3), *hop("m:jesus+0.9", "jesus", 2, 0.05, 0.14),
        # nobody has faith like this
        *place("b6-0.10", "town", "jesus", "f1", "peter", things=("guests",)), *thing("b6-0.10", "h1", -1.10, 2.6, 0.20, 1.35), *thing("b6-0.10", "h2", 1.25, 2.8, -0.25, 1.35), *thing("b6-0.10", "guests", 0.0, 0.85), *who("b6-0.10", "jesus", 0.0, -0.45, PI2 * 0.8, joy=0.8), *who("b6-0.10", "f1", 0.92, 0.05, -0.65), *who("b6-0.10", "peter", -0.92, 0.05, 0.65), ("b6+0.0", "jesus", dict(face=0.0), 0.6), ("m:faith-0.1", "jesus", dict(arms=(-1.7, 0.70)), 0.3), *shake("m:faith+0.4", "jesus", 5, 0.2, 0.18), ("m:faith+1.4", "jesus", dict(arms=(-0.6, 0.4)), 0.4),
        # he was fine!
        *place("b7-0.10", "room", "f1", "f2", things=("roomL", "pill", "blkF")), *room("b7-0.10", 0.7), *thing("b7-0.10", "blkF", 0.40, 0.05, 0.0, 1.0, 0.255), *who("b7-0.10", "f1", 1.20, -0.38, -PI2 + 0.2), *who("b7-0.10", "f2", 2.2, 0.55, -PI2 + 0.2), *run("b7-0.08", "f1", 1.20, -0.38, 0.62, -0.42, 0.7, 0.06, 0.16), *run("b7+0.2", "f2", 2.2, 0.55, 1.05, 0.62, 1.0, 0.06, 0.16), ("m:up-0.75", "f1", dict(arms=(-1.8, 0.55), head=(-0.1, 0, 0)), 0.2), ("m:up-0.70", "f2", dict(arms=(-1.8, 0.55), head=(-0.1, 0, 0)), 0.2),
        *place("m:up-0.30", "room", "sick", "cap", things=("roomL", "pill", "blkF", "gleam", "broomH")), *room("m:up-0.30", 0.8), *thing("m:up-0.30", "blkF", 0.40, 0.05, 0.0, 1.0, 0.255), *thing("m:up-0.30", "gleam", 0.0, 0.0, 0.0, 1.2, 1.2, lit=0.4), *who("m:up-0.30", "sick", -0.05, 0.02, 0.0, s=0.84, z=0.29, joy=1.0, arms=(-2.5, 0.45)), *who("m:up-0.30", "cap", 0.85, 0.60, -0.55, joy=1.0, arms=(-2.3, 0.40)), *hop("m:up-0.20", "sick", 9, 0.13, 0.13, 0.29), *hop("m:up+0.0", "cap", 7, 0.06, 0.14), *[(f"m:up+{0.26 * i:.2f}", "sick", dict(face=0.45 if i % 2 else -0.45), 0.24) for i in range(8)],
        # he never even touched the door
        *place("b8-0.10", "street", "jesus", "peter", "john"), *door("b8-0.10", 0.62, 1.30, 1.65), *who("b8-0.10", "jesus", 0.05, -0.30, -PI2 + 0.35, joy=0.8), *who("b8-0.10", "peter", -0.62, 0.05, -PI2 + 0.35), *who("b8-0.10", "john", -0.95, -0.55, -PI2 + 0.35), *[k for i, (n, x, y) in enumerate((("jesus", 0.05, -0.30), ("peter", -0.62, 0.05), ("john", -0.95, -0.55))) for k in run(f"b8+{0.0 + 0.06 * i:.2f}", n, x, y, x - 0.75, y, 3.2, 0.05, 0.24)],
        # who needs you to ask for them today?
        *place("b9-0.10", "street", "pip"), *door("b9-0.10", 0.50, 1.05, 1.45), *pip("b9-0.10", -0.25, -0.40, PI2 + 0.55, s=0.72), ("b9+1.3", "pip", dict(face=0.10, look=0.2), 0.45), *hop("b9+2.0", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.88), -90, 4, 4.4, 45, 0.10),
        ("m:home-0.12", (0.0, 0.2, 0.92), -90, 7, 5.0, 45, 0.12),
        ("b2-0.10", (0.05, 0.2, 0.74), -90, 7, 4.3, 45, 0.08),
        ("b3-0.10", (-0.12, 0.1, 0.88), -90, 4, 5.0, 45, 0.06),
        ("m:good-0.75", (0.10, 0.2, 0.86), -90, 4, 4.4, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 0.88), -90, 4, 4.2, 45, 0.08),
        ("m:tell-0.12", (0.0, -0.2, 0.98), -90, 3, 3.4, 45, 0.08),
        ("m:you-0.20", (0.0, 0.0, 0.84), -90, 5, 4.6, 45, 0.05),
        ("b5-0.10", (-0.45, -0.1, 0.96), -90, 3, 3.2, 45, 0.06),
        ("m:jesus-0.20", (0.0, 0.1, 0.92), -90, 4, 4.4, 45, 0.06),
        ("b6-0.10", (0.0, -0.2, 0.96), -90, 3, 3.1, 45, 0.10),
        ("b7-0.10", (0.0, 0.0, 0.90), -90, 6, 4.4, 45, 0.06),
        ("m:up-0.35", (0.35, 0.1, 0.84), -90, 5, 4.6, 45, 0.05),
        ("b8-0.10", (0.05, 0.1, 0.92), -90, 5, 4.4, 45, 0.08),
        ("b9-0.10", (0.05, 0.2, 0.84), -90, 5, 4.8, 45, 0.06),
        (None, (0.02, -0.1, 0.52), -90, 9, 4.0, 45, 0.08),
    ],
    sfx=[("m:stop-0.05", "stomp.wav", 0.05), ("b1+0.0", "crowd_walk.wav", 0.05), ("m:go-0.05", "boing.wav", 0.05), ("m:goes-0.1", "zip-up.wav", 0.06), ("m:come-0.05", "boing.wav", 0.05), ("m:comes-0.3", "slide-down.wav", 0.05), ("m:jesus-0.1", "sparkle.wav", 0.07), ("m:up-0.25", "sparkle.wav", 0.09), ("m:up+0.2", "boing.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)
