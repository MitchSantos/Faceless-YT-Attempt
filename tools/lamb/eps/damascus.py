"""Little Lamb Stories EP71: the man who hated them (Acts 9; 26:12-14). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(road=("lane", "olvA", "city"), room=("house", "stoolA"), town=("h1", "h2"), anan=("house",), out=())
WHO = ("saul", "m1", "m2", "ana", "f1", "f2", "pip")
THINGS = ("chain", "beamA", "gleam", "flL", "flR", "staff", "loafA", "cupA", "roomL", "scrollA", "nl", "lampA")
place = places(SETS, WHO, THINGS)


def road(t):
    return thing(t, "lane", 0.0, 1.2) + thing(t, "olvA", -1.45, 2.0, 0.0, 1.3) + thing(t, "city", 0.15, 3.3, 0.0, 0.62)


def room(t, lit=0.45):
    return thing(t, "house", 0.0, 0.70) + thing(t, "stoolA", 0.0, 0.10) + [(t, "roomL", dict(vis=1.0, lit=lit), 0.04)]


def men(t, y=0.0, **ch):
    return who(t, "m1", -0.80, y + 0.35, 0.10, **ch) + who(t, "m2", 0.82, y + 0.45, -0.10, **ch)


SITS = dict(kneel=0.41, z=0.0)

EP = dict(
    slug="damascus", title="HE HATED THEM", ref="Acts 9",
    verse=["\u201cBrother Saul,", "receive thy sight.\u201d"],
    verse_ref="ACTS 22:13 (KJV)",
    vo=dict(
        text=("He hated Christians. And God picked him.\n"
              "His name was Saul. He was on his way to Damascus, to find the people who followed Jesus, and take them away in chains.\n"
              "And then... a light! Brighter than the sun. And he fell to the ground.\n"
              "\"Saul, Saul! Why are you hurting me?\" \"Who are you?\" \"I'm Jesus.\"\n"
              "He got up. He opened his eyes. And he couldn't see a thing. They had to lead him by the hand.\n"
              "For three days he sat in the dark. He didn't eat. He just prayed.\n"
              "And God told a man named Ananias, \"Go and help him.\" \"Him? But Lord... he came here to arrest us!\" \"Go. I picked him.\"\n"
              "So Ananias walked in. He put his hands on the man that everybody was afraid of. And the first thing he called him was... \"Brother.\"\n"
              "And right then, he could see!\n"
              "You know him by his other name. Paul.\n"
              "What's the biggest change you ever saw in a person?"),
        beats=["He hated Christians. And", "His name was Saul.", "And then... a light!", "\"Saul, Saul! Why are", "He got up. He", "For three days he", "And God told a", "So Ananias walked in.", "And right then, he", "You know him by", "What's the biggest change"],
        marks={"picked": "And God picked him.", "way": "He was on", "chains": "and take them", "light": "a light!", "fell": "And he fell", "whyare": "Why are you", "whoare": "Who are you", "imj": "I'm Jesus", "opened": "He opened", "couldnt": "And he couldn't", "lead": "They had to", "eat": "He didn't eat", "pray": "He just prayed", "go1": "\"Go and help", "him": "Him? But", "arrest": "to arrest us", "go2": "\"Go. I picked", "hands": "He put his", "first": "And the first", "brother": "Brother.", "see": "he could see", "paul": "Paul.", "change": "biggest change"},
        hold=3.6),
    music=dict(sad="b2", resolve="b8"),
    endcard_at="b10-0.1",
    push=False, hands=False,
    flash=[("m:light", 0.12, 0.8, 0.85), ("m:see-0.05", 0.10, 0.6, 0.55)],
    mood=[("0", "dusk", 0.04), ("b1-0.10", "story", 0.04), ("m:light-0.05", "storm", 0.3), ("b4-0.10", "story", 0.04), ("b5-0.10", "void", 0.04), ("b6-0.10", "night", 0.04), ("b7-0.10", "dusk", 0.04), ("m:see-0.02", "firstlight", 0.25), ("b9-0.10", "story", 0.04)],
    labels=[("m:pray-0.8", "b6-0.20", "3 DAYS")],
    clip_ok=[(n, "*") for n in THINGS + ("lane", "olvA", "city", "house", "stoolA", "h1", "h2")],
    touch=[("ana", "saul")],
    set=dict(road=False, hills=0, stones=6, trees=[(-3.6, 2.9, 0.9), (3.6, 3.0, 0.9)], sun=None, clouds=[], clear=[(-2.8, 2.8, -3.0, 2.8)],
             decor=[("mound", dict(at=(-2.2, 3.75), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(2.3, 3.7), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        saul=dict(preset="man4", robe=(0.34, 0.42, 0.50), beard=True, brows=True, s=0.0), m1=dict(preset="man4", robe=(0.46, 0.30, 0.22), brows=True, s=0.0), m2=dict(preset="man3", robe=(0.40, 0.36, 0.28), brows=True, s=0.0),
        ana=dict(preset="man2", robe=(0.62, 0.46, 0.24), cloth=(0.88, 0.84, 0.74), beard=True, brows=True, s=0.0), f1=dict(preset="woman2", s=0.0), f2=dict(preset="boy", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        lane=dict(kind="lane", vis=0.0, args=dict(w=1.5)), olvA=dict(kind="olive", vis=0.0), city=dict(kind="jericho", vis=0.0), house=dict(kind="openhouse", vis=0.0, args=dict(w=3.1, d=2.15, h=1.78, hole=False)), stoolA=dict(kind="stool", vis=0.0), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0),
        chain=dict(kind="ironchain", vis=0.0, args=dict(L=0.46)), beamA=dict(kind="beam", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=16.0, r=0.6, count=46, size=0.4)), flL=dict(kind="flakes", vis=0.0), flR=dict(kind="flakes", vis=0.0), staff=dict(kind="staff", vis=0.0),
        loafA=dict(kind="loaf", vis=0.0), cupA=dict(kind="goblet", vis=0.0), scrollA=dict(kind="scroll", vis=0.0), lampA=dict(kind="torch", vis=0.0, args=dict(power=8.0)),
        roomL=dict(kind="glow", x=-0.60, y=-0.9, z=1.35, vis=0.0, args=dict(power=20.0, r=0.01, count=0, size=0.5)), nl=dict(kind="glow", x=0.6, y=-2.0, z=2.2, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.9)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=10.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he hated them
        *place("0", "road", "saul", "m1", "m2", things=("chain",)), *road("0"), *who("0", "saul", 0.0, -0.45, 0.15, armR=(-1.35, 0.15), armL="hips", sad=0.15, head=(0.06, 0, 0)), *men("0", -0.05, arms="hips"), *held("0", "chain", "saul.R", 0.0, -0.02, 0.0, 1.0), ("0.7", "saul", dict(armR=(-1.65, 0.15)), 0.14), ("0.88", "saul", dict(armR=(-1.35, 0.15)), 0.14), ("1.05", "saul", dict(armR=(-1.65, 0.15)), 0.14),
        ("m:picked+0.0", "beamA", dict(vis=1.0, x=0.0, y=0.62, z=0.0, s=1.0, lit=0.5), 0.04), ("m:picked+0.1", "saul", dict(head=(-0.30, 0, 0.1), armR=(-1.15, 0.2)), 0.35), ("m:picked+0.25", "m1", dict(head=(-0.1, 0, 0.5)), 0.3), ("m:picked+0.3", "m2", dict(head=(-0.1, 0, -0.5)), 0.3),
        # on his way to Damascus
        *place("b1-0.10", "road", "saul", "m1", "m2", things=("chain",)), *road("b1-0.10"), *who("b1-0.10", "saul", 0.0, 1.05, 0.0, armR=(-1.2, 0.1), lean=-0.08), *who("b1-0.10", "m1", -0.66, 1.55, 0.0, lean=-0.08), *who("b1-0.10", "m2", 0.66, 1.65, 0.0, lean=-0.08), *held("b1-0.10", "chain", "saul.R", 0.0, -0.02, 0.0, 1.0), ("b1-0.05", "saul", dict(y=-0.45), 5.6), ("b1-0.05", "m1", dict(y=0.05), 5.6), ("b1-0.05", "m2", dict(y=0.15), 5.6),
        *place("m:chains-1.55", "town", "f1", "f2", "saul", things=("chain",)), *thing("m:chains-1.55", "h1", -1.05, 1.5, 0.20, 1.35), *thing("m:chains-1.55", "h2", 1.35, 2.3, -0.25, 1.3), *who("m:chains-1.55", "f1", -0.62, -0.10, PI2 - 0.45, joy=0.4), *who("m:chains-1.55", "f2", -0.20, -0.42, PI2 - 0.35, s=0.72, joy=0.4), *who("m:chains-1.55", "saul", 2.0, -0.20, -PI2 + 0.40, armL=(-1.4, 0.1)), *held("m:chains-1.55", "chain", "saul.L", 0.0, -0.02, 0.0, 1.0), ("m:chains-0.3", "saul", dict(x=0.78), 0.9), ("m:chains+0.4", "f1", dict(joy=0.0, sad=1.0, arms=(-1.9, -0.4), lean=0.1), 0.25), ("m:chains+0.45", "f2", dict(joy=0.0, sad=1.0, face=-PI2, x=-0.24), 0.3),
        # a light
        *place("b2-0.10", "road", "saul", "m1", "m2", things=("chain",)), *road("b2-0.10"), *who("b2-0.10", "saul", 0.0, 0.10, 0.0, armR=(-1.2, 0.1)), *who("b2-0.10", "m1", -0.86, 0.55, 0.0), *who("b2-0.10", "m2", 0.90, 0.65, 0.0), *held("b2-0.10", "chain", "saul.R", 0.0, -0.02, 0.0, 1.0), ("b2-0.05", "saul", dict(y=-0.25), 1.3), ("b2-0.05", "m1", dict(y=0.25), 1.3), ("b2-0.05", "m2", dict(y=0.35), 1.3),
        ("m:light+0.0", "beamA", dict(vis=1.0, x=0.0, y=0.80, z=0.0, s=1.15, lit=1.6), 0.04), ("m:light+0.05", "saul", dict(arms=(-2.3, 0.05), lean=0.12, head=(0.15, 0, 0)), 0.2), ("m:light+0.1", "m1", dict(arms=(-2.2, 0.0), face=-0.5, lean=0.12), 0.25), ("m:light+0.15", "m2", dict(arms=(-2.2, 0.0), face=0.5, lean=0.12), 0.25), ("m:fell-0.05", "chain", dict(hold=None, x=0.36, y=-0.62, z=0.10, s=0.9), 0.04), ("m:fell-0.09", "chain", dict(rx=1.45), 0.14), ("m:fell+0.0", "saul", dict(kneel=0.92), 0.35), ("m:fell+0.35", "saul", dict(lean=-0.95, arms=(-1.9, 0.15), head=(0.30, 0, 0)), 0.45),
        # Saul, Saul
        *place("b3-0.10", "road", "saul", things=("beamA", "gleam", "chain")), *road("b3-0.10"), *thing("b3-0.10", "beamA", 0.0, 0.80, 0.0, 1.15, lit=1.2), *thing("b3-0.10", "gleam", 0.0, -0.2, 0.0, 1.2, 1.7, lit=0.5), *thing("b3-0.10", "chain", 0.52, -0.62, 0.3, 0.9, 0.10, rx=1.45), *who("b3-0.10", "saul", 0.0, -0.25, 0.35, kneel=0.92, lean=-0.95, arms=(-1.9, 0.15), head=(0.30, 0, 0)), ("b3+1.0", "saul", dict(lean=-0.45, head=(-0.15, 0, 0)), 0.6), ("m:whyare+0.2", "beamA", dict(lit=1.5), 0.4), ("m:whyare+0.9", "beamA", dict(lit=1.1), 0.4), ("m:whoare-0.15", "saul", dict(lean=0.05, head=(-0.40, 0, 0), arms=(-1.0, 0.6)), 0.4), ("m:imj+0.0", "gleam", dict(lit=1.2), 0.5), ("m:imj+0.3", "saul", dict(arms=(-0.4, 0.3), sad=0.8), 0.5),
        # and he couldn't see a thing
        *place("b4-0.10", "road", "saul", "m1"), *road("b4-0.10"), *who("b4-0.10", "saul", 0.0, -0.35, 0.10, kneel=0.92, eyes=1.0, sad=0.3), *who("b4-0.10", "m1", -0.90, 0.10, PI2 - 0.5), ("b4+0.1", "saul", dict(kneel=0.0), 0.7), ("m:opened+0.35", "saul", dict(eyes=0.0), 0.15), ("m:opened+0.9", "saul", dict(armR=(-1.65, -0.25)), 0.35), *[(f"m:couldnt+{-0.1 + 0.2 * i:.2f}", "saul", dict(armR=(-1.65, -0.42 if i % 2 == 0 else -0.05)), 0.19) for i in range(7)], ("m:couldnt+1.2", "m1", dict(face=PI2 - 0.35, x=-0.64, y=-0.35, armL=(-1.75, 0.10)), 0.45),
        *place("m:lead-0.12", "road", "saul", "m1", "m2"), *road("m:lead-0.12"), *who("m:lead-0.12", "m1", 0.42, -0.30, PI2 - 0.25, armR=(0.55, 0.05), armL=(0.55, 0.05)), *who("m:lead-0.12", "saul", -0.34, -0.28, PI2 - 0.30, armR=(-0.95, 0.0), armL=(-0.95, 0.35), sad=0.7, head=(0.05, 0, -0.1)), *who("m:lead-0.12", "m2", -1.05, 0.15, PI2 - 0.25, sad=0.3), ("m:lead-0.08", "m1", dict(x=0.86), 2.3), ("m:lead-0.08", "saul", dict(x=0.10), 2.3), ("m:lead-0.08", "m2", dict(x=-0.60), 2.3),
        # three days in the dark
        *place("b5-0.10", "room", "saul", things=("roomL", "loafA", "cupA")), *room("b5-0.10", 0.12), ("b5-0.10", "fill", dict(lit=0.0), 0.04), ("b6-0.10", "fill", dict(lit=1.0), 0.04), *thing("b5-0.10", "stoolA", 0.62, -0.10), *who("b5-0.10", "saul", -0.10, 0.10, 0.20, sad=0.7, head=(0.25, 0, 0), arms=(-0.6, 0.0), **SITS), *thing("b5-0.10", "loafA", 0.60, -0.12, 0.0, 1.3, 0.29), *thing("b5-0.10", "cupA", 0.72, -0.04, 0.0, 1.0, 0.29), ("m:eat+0.1", "saul", dict(head=(0.25, 0, -0.4)), 0.4), ("m:pray-0.15", "saul", dict(head=(-0.10, 0, 0), arms=(-1.45, -0.42), eyes=1.0), 0.5),
        # him?
        *place("b6-0.10", "anan", "ana", things=("beamA", "roomL", "lampA")), *room("b6-0.10", 0.6), *thing("b6-0.10", "stoolA", vis=0.0, x=0.0, y=0.0), *thing("b6-0.10", "lampA", -1.05, 1.62, 0.0, 0.9, 0.70), *thing("b6-0.10", "beamA", 0.42, 0.25, 0.0, 0.70, lit=0.7), *who("b6-0.10", "ana", -0.20, -0.20, 0.35, head=(-0.20, 0, 0.3), arms=(-0.5, 0.2)), ("b6+1.0", "ana", dict(joy=0.5), 0.4), *nod("m:go1+0.3", "ana", 5),
        ("m:him-0.05", "ana", dict(joy=0.0, face=0.05, arms=(-1.25, 0.70), head=(0.0, 0, 0)), 0.18), *hop("m:him+0.0", "ana", 1, 0.09, 0.13), ("m:him+0.75", "ana", dict(armL=(-2.0, -0.45), armR=(-1.1, 0.6), sad=0.6, head=(-0.15, 0, 0.2)), 0.35), ("m:arrest-0.9", "ana", dict(armL=(-1.4, 0.7), armR=(-1.4, 0.7)), 0.3), ("m:arrest+0.0", "ana", dict(armL=(-1.35, -0.38), armR=(-1.35, -0.38), sad=1.0), 0.3), ("m:go2-0.05", "beamA", dict(lit=1.3), 0.3), ("m:go2+0.4", "ana", dict(arms=(-0.4, 0.2), sad=0.2, head=(-0.25, 0, 0.2)), 0.4), *nod("m:go2+1.1", "ana", 2, 0.25, 0.25),
        # Ananias walked in
        *place("b7-0.10", "room", "saul", "ana", things=("roomL",)), *room("b7-0.10", 0.7), *thing("b7-0.10", "stoolA", 0.10, 0.12), *who("b7-0.10", "saul", 0.10, 0.08, -0.35, sad=0.6, head=(0.15, 0, 0), **SITS), *who("b7-0.10", "ana", -1.75, -0.25, PI2 - 0.40, sad=0.5), ("b7-0.05", "ana", dict(x=-0.98), 1.3), ("m:hands-0.35", "ana", dict(x=-0.56, y=-0.12, face=PI2 - 0.20), 0.55), ("m:hands+0.1", "ana", dict(armL=(-1.32, 0.0), armR=(-1.32, 0.0), sad=0.0), 0.5), ("m:hands+0.7", "saul", dict(head=(-0.05, 0, -0.35)), 0.5), ("m:first+0.4", "ana", dict(joy=0.5), 0.5), ("m:brother-0.1", "ana", dict(joy=0.9, head=(0.05, 0, 0)), 0.35), ("m:brother+0.3", "saul", dict(sad=0.2, head=(-0.12, 0, -0.35)), 0.5),
        # he could see
        *place("b8-0.10", "room", "saul", things=("roomL", "flL", "flR", "gleam")), *room("b8-0.10", 0.8), *thing("b8-0.10", "stoolA", 0.0, 0.12), *who("b8-0.10", "saul", 0.0, 0.08, 0.0, eyes=1.0, **SITS), *thing("b8-0.10", "gleam", 0.0, -0.1, 0.0, 1.0, 1.3, lit=0.3), *thing("b8-0.10", "flL", -0.055, -0.115, 0.0, 1.0, 0.862), *thing("b8-0.10", "flR", 0.055, -0.115, 0.0, 1.0, 0.862), ("m:see-0.35", "flL", dict(z=0.03, x=-0.16, y=-0.42, rx=1.4), 0.5), ("m:see-0.28", "flR", dict(z=0.03, x=0.18, y=-0.45, rx=1.4), 0.5), ("m:see-0.05", "saul", dict(eyes=0.0, joy=0.9, head=(-0.1, 0, 0)), 0.12), ("m:see+0.3", "saul", dict(arms=(-1.5, 0.35)), 0.3), ("m:see+0.4", "gleam", dict(lit=0.9), 0.4), ("m:see+0.7", "saul", dict(head=(0.1, 0, 0.35)), 0.25), ("m:see+1.1", "saul", dict(head=(0.1, 0, -0.35)), 0.25),
        # Paul
        *place("b9-0.10", "town", "saul", "f1", "f2", "ana", things=("scrollA",)), *thing("b9-0.10", "h1", -1.15, 2.0, 0.20, 1.35), *thing("b9-0.10", "h2", 1.35, 2.3, -0.25, 1.3), *who("b9-0.10", "saul", 0.0, 0.05, 0.0, joy=0.8, armL=(-1.2, 0.0), armR=(-1.0, 0.6)), *held("b9-0.10", "scrollA", "saul.L", 0.0, -0.02, 0.02, 0.95), *who("b9-0.10", "f1", -0.70, -0.48, PI - 0.70, joy=0.6), *who("b9-0.10", "f2", 0.58, -0.62, PI + 0.60, s=0.72, joy=0.6), *who("b9-0.10", "ana", 0.98, -0.10, -PI2 - 0.2, joy=0.6), ("m:paul-0.1", "saul", dict(armR=(-2.4, 0.45), joy=1.0), 0.25), *hop("m:paul+0.05", "f2", 4, 0.08, 0.13),
        # the biggest change
        *place("b10-0.10", "road", "pip", things=("chain",)), *road("b10-0.10"), *thing("b10-0.10", "chain", -0.30, -0.38, 0.4, 1.0, 0.075, rx=PI2), *pip("b10-0.10", 0.30, -0.40, -0.75, s=0.74), ("m:change-0.1", "pip", dict(face=0.05, look=0.2), 0.45), *hop("m:change+1.6", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("b1-0.10", (0.05, -0.1, 0.94), -90, 3, 3.8, 45, 0.10),
        ("m:chains-1.55", (0.0, 0.2, 0.90), -90, 5, 5.0, 45, 0.10),
        ("b2-0.10", (0.05, 0.0, 0.78), -90, 5, 5.0, 45, 0.06),
        ("b3-0.10", (0.0, 0.0, 1.00), -90, 5, 5.4, 45, 0.06),
        ("m:whoare-0.35", (0.05, -0.1, 0.72), -90, 6, 4.2, 45, 0.08),
        ("b4-0.10", (0.0, -0.2, 0.66), -90, 4, 3.2, 45, 0.10),
        ("m:lead-0.12", (-0.26, -0.2, 0.90), -90, 4, 4.3, 45, 0.08),
        ("b5-0.10", (0.10, 0.0, 0.80), -90, 5, 5.0, 45, 0.06),
        ("b6-0.10", (0.18, 0.0, 0.80), -90, 3, 3.3, 45, 0.14),
        ("m:him-0.12", (0.0, 0.1, 0.96), -90, 5, 4.8, 45, 0.06),
        ("m:go2-0.12", (-0.18, -0.1, 0.94), -90, 3, 2.8, 45, 0.06),
        ("b7-0.10", (0.0, 0.1, 0.96), -90, 5, 4.8, 45, 0.06),
        ("m:first-0.10", (-0.30, 0.0, 0.80), -90, 6, 4.9, 45, 0.10),
        ("b8-0.10", (-0.22, 0.0, 0.80), -90, 4, 3.2, 45, 0.10),
        ("b9-0.10", (0.0, 0.0, 0.72), -90, 3, 2.6, 45, 0.06),
        ("b10-0.10", (0.10, 0.0, 0.84), -90, 5, 5.9, 45, 0.08),
        (None, (0.0, -0.2, 0.44), -90, 9, 3.3, 45, 0.08),
    ],
    sfx=[("0.7", "chains_fall.wav", 0.09), ("m:picked+0.0", "sparkle.wav", 0.10), ("b1+0.1", "crowd_walk.wav", 0.05), ("m:chains+0.1", "chains_fall.wav", 0.07), ("m:light+0.0", "sparkle.wav", 0.13), ("m:fell+0.1", "chains_fall.wav", 0.10), ("m:him-0.02", "boing.wav", 0.07), ("m:brother+0.0", "sparkle.wav", 0.09), ("m:see-0.1", "sparkle.wav", 0.12)],
)

if __name__ == "__main__":
    stage.main(EP)
