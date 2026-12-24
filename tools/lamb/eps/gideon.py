"""Little Lamb Stories EP38: Gideon's three hundred (Judges 7). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(hill=("ridge", "crowd"), bare=("ridge",), valley=("ridge", "camp"), herd=("ridge", "herd"), water=("ridge", "lake", "reeds", "reeds2"), tent=("ridge", "mytent"))
WHO = ("gideon", "s1", "s2", "s3", "s4", "s5", "e1", "e2", "e3", "boy", "pip")
THINGS = ("glow", "rockL", "rockR", "crown1", "crown2", "crown3", "horn1", "horn2", "horn3", "horn4", "jar1", "jar2", "jar3", "jar4", "torch1", "torch2", "torch3", "torch4", "shards1", "shards2", "shards3", "shards4", "lights", "runtent", "camel", "zz", "helmet", "sq", "warm", "drops", "ring1", "ring2", "ring3")


def arm(d, ch):
    """`arms` sets both; a single armL or armR wins over it."""
    a = ch.get("arms", d.pop("arms", "down"))
    q = dict(d, **ch)
    q.pop("arms", None)
    return dict(q, armL=ch.get("armL", a), armR=ch.get("armR", a))


def who(t, n, x, y, face=0.0, s=0.96, **ch):
    return [(t, n, arm(dict(x=x, y=y, z=0.0, s=s, face=face, kneel=0.0, lean=0.0, arms="down", head=(0, 0, 0), joy=0.0, sad=0.0, eyes=0.0, proud=0.0, hold=None), ch), 0.04)]


def thing(t, n, x, y, rz=0.0, s=1.0, z=0.0, **ch):
    return [(t, n, dict(dict(vis=1.0, x=x, y=y, z=z, rz=rz, s=s, hold=None, look=0.0, wave=0.0), **ch), 0.04)]


def place(t, on, *people, **more):
    """Cut to one of the places; everybody and everything that is not named goes."""
    up = set(SETS[on]) | set(more.get("things", ()))
    q = [(t, n, dict(vis=1.0 if n in up else 0.0), 0.04) for n in {n for v in SETS.values() for n in v} | set(THINGS)]
    return q + [(t, n, dict(s=0.0, hold=None), 0.04) for n in WHO if n not in people]


def shake(t, n, k=5, w=0.16, dt=0.13, head=(0.0, 0, 0)):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(head[0], 0, w * (-1) ** i) if i < k - 1 else head), dt) for i in range(k)]


def nod(t, n, k=6, a=0.20, dt=0.12):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(a if i % 2 == 0 else -0.05, 0, 0)), dt) for i in range(k)]


def hop(t, n, k=4, h=0.10, dt=0.16):
    return [(f"{t}+{dt * i:.2f}", n, dict(z=h if i % 2 == 0 else 0.0), dt) for i in range(2 * k)]


def tiptoe(t, n, k=6, dt=0.36):
    """Creeping along: high careful steps."""
    return [(f"{t}+{dt * i:.2f}", n, dict(lean=-0.14 if i % 2 else -0.04, head=(0.05, 0.08 * (-1) ** i, 0)), dt) for i in range(k)]


def tremble(t, n, k=12, x=0.0, dt=0.07):
    return [(f"{t}+{dt * i:.2f}", n, dict(x=x + 0.014 * (-1) ** i), dt) for i in range(k)]


def burst(t, i, x, y, z=1.02):
    """Jar number i breaks at time t, and the torch that was hidden in it blazes up."""
    return [(t, f"jar{i}", dict(vis=0.0), 0.04), (t, f"shards{i}", dict(vis=1.0, x=x, y=y, z=z, s=1.0, look=0.0), 0.04), (f"{t}+0.04", f"shards{i}", dict(look=1.0), 1.0), (f"{t}+1.05", f"shards{i}", dict(vis=0.0), 0.04), (t, f"torch{i}", dict(vis=1.0, lit=2.2), 0.04), (f"{t}+0.25", f"torch{i}", dict(lit=1.0), 0.6)]


def machinery(st, t):
    P, c = st.P, st.state
    r = lambda n: st.A[n]["root"]     # noqa: E731
    P.crowd_pose(r("crowd"), t, leave=c["crowd"]["look"], cheer=c["crowd"]["wave"])
    P.herd_pose(r("herd"), t, c["herd"]["look"])
    P.camp_pose(r("camp"), t, run=c["camp"]["look"], shake=c["camp"]["wave"])
    P.host_pose(r("lights"), t, c["lights"]["look"])
    P.runtent_pose(r("runtent"), t)
    for i in (1, 2, 3, 4):
        P.shards_pose(r(f"shards{i}"), c[f"shards{i}"]["look"])


EP = dict(
    slug="gideon", title="TOO MANY SOLDIERS", ref="Judges 7",
    verse=['“The people that are with thee', 'are too many.”'],
    verse_ref="JUDGES 7:2 (KJV)",
    vo=dict(
        text=("God looked at Gideon's army, and he said... \"That's too many soldiers.\"\n"
              "Too many? The enemy filled the whole valley. They had so many camels, nobody could count them!\n"
              "But God said, \"If you win like this, you'll think you did it all by yourselves. So whoever is afraid... let him go home.\"\n"
              "And twenty-two thousand men went home.\n"
              "\"Still too many,\" said God. \"Take them down to the water.\"\n"
              "Most of them got down on their knees to drink. But three hundred drank from their hands. \"Those,\" said God. \"Just those.\"\n"
              "Three hundred men. And what did Gideon give them? A horn. A clay jar. And a torch, hidden inside.\n"
              "In the middle of the night, they crept up around the camp. Nobody made a sound. And then...\n"
              "Smash! Three hundred jars! Three hundred lights! Three hundred horns, all at once!\n"
              "And the whole enemy army ran away.\n"
              "So do you feel too small today? With God... that might be just the right size."),
        beats=['God looked', 'Too many?', 'But God', 'And twenty', '"Still', 'Most of', 'Three hundred men', 'In the middle', 'Smash', 'And the whole', 'So do you'],
        marks={'army': "Gideon's army", 'toomany': "That's too", 'enemy': 'The enemy', 'valley': 'valley', 'camels': 'so many camels', 'count': 'count them', 'win': 'If you win', 'think': 'think', 'whoever': 'whoever', 'home': 'go home', 'twenty': 'twenty-two', 'went': 'went home', 'still': 'Still', 'water': 'the water', 'most': 'Most', 'knees': 'their knees', 'three': 'But three', 'hands': 'their hands', 'those': 'Those', 'just': 'Just those', 'men': 'Three hundred men', 'what': 'And what', 'horn': 'A horn', 'jar': 'A clay', 'torch': 'a torch', 'inside': 'hidden', 'night': 'the night', 'crept': 'crept', 'sound': 'Nobody', 'then': 'And then', 'smash': 'Smash', 'jars': 'hundred jars', 'lights': 'hundred lights', 'horns': 'hundred horns', 'once': 'all at once', 'ran': 'ran away', 'small': 'too small', 'god': 'With God', 'size': 'right size'},
        hold=3.6),
    music=dict(sad="b1", resolve="m:smash"),
    endcard_at="b10-0.1",
    each=machinery, push=False, hands=False,
    mood=[("0", "story", 0.04), ("b2-0.10", "dusk", 0.04), ("m:whoever-0.12", "story", 0.04), ("m:horn-1.2", "dusk", 0.9), ("b7-0.10", "night", 0.04), ("b10-0.10", "firstlight", 0.04), ("m:god-0.12", "dusk", 0.04)],
    labels=[("m:toomany-1.2", "b1-0.15", "32,000 MEN"), ("m:went+0.55", "b4-0.10", "10,000 LEFT"), ("m:just-0.10", "m:what-0.15", "300 LEFT")],
    clip_ok=[(n, "*") for n in ("glow", "warm", "shards1", "shards2", "shards3", "shards4", "horn1", "horn2", "horn3", "horn4", "torch1", "torch2", "torch3", "torch4", "crown1", "crown2", "crown3", "helmet", "lights", "drops", "zz", "ring1", "ring2", "ring3", "ridge")] + [("jar4", "gideon"), ("jar1", "s1"), ("jar2", "s2"), ("jar3", "s3"), ("lake", "reeds"), ("lake", "reeds2")],
    set=dict(road=False, hills=0, stones=7, trees=[], sun=(-2.3, 4.55, 4.7), clouds=[(1.5, 4.5, 5.0, 0.8), (-0.4, 4.6, 5.9, 0.8)], clear=[(-3.0, 3.4, -2.6, 2.0)]),
    cast=dict(
        gideon=dict(preset="man4", robe=(0.78, 0.54, 0.20), skin=(0.60, 0.41, 0.27), hair=(0.17, 0.10, 0.06), beard=True, brows=True, sash=(0.24, 0.34, 0.52), s=0.0),
        s1=dict(preset="man1", brows=True, s=0.0), s2=dict(preset="man2", robe=(0.42, 0.52, 0.34), cloth=(0.90, 0.84, 0.70), brows=True, s=0.0), s3=dict(preset="man3", robe=(0.60, 0.34, 0.28), brows=True, s=0.0),
        s4=dict(preset="shepherd", brows=False, s=0.0), s5=dict(preset="man1", robe=(0.34, 0.50, 0.52), cloth=(0.82, 0.66, 0.46), s=0.0),
        e1=dict(preset="soldier", robe=(0.30, 0.13, 0.15), cloth=(0.72, 0.20, 0.14), s=0.0), e2=dict(preset="soldier", robe=(0.22, 0.19, 0.28), cloth=(0.80, 0.58, 0.22), beard=False, s=0.0), e3=dict(preset="soldier", robe=(0.36, 0.22, 0.12), cloth=(0.72, 0.20, 0.14), s=0.0),
        boy=dict(preset="boy", robe=(0.30, 0.44, 0.60), brows=True, s=0.0), pip=dict(kind="pip", x=1.0, y=-0.8, s=0.0),
    ),
    props=dict(
        ridge=dict(kind="ridge"), crowd=dict(kind="crowd"), camp=dict(kind="camp", vis=0.0), herd=dict(kind="herd", vis=0.0), lights=dict(kind="hilllights", vis=0.0), mytent=dict(kind="tent", x=-1.05, y=0.75, vis=0.0, s=1.55),
        lake=dict(kind="lake", x=0.0, y=0.10, vis=0.0, args=dict(rx=2.6, ry=0.85)), reeds=dict(kind="reeds", x=-1.55, y=-0.72, vis=0.0), reeds2=dict(kind="reeds", x=1.62, y=-0.62, s=1.1, vis=0.0), rockL=dict(kind="rocks", vis=0.0, args=dict(r=0.42, count=5)), rockR=dict(kind="rocks", vis=0.0, args=dict(r=0.42, count=5)),
        **{f"crown{i}": dict(kind="crown", hold=f"s{i}.robe", x=0.0, y=0.05, z=1.235, vis=0.0) for i in (1, 2, 3)}, **{f"horn{i}": dict(kind="horn", vis=0.0) for i in (1, 2, 3, 4)}, **{f"jar{i}": dict(kind="vessel", vis=0.0, args=dict(shape="round", h=0.40)) for i in (1, 2, 3, 4)},
        **{f"torch{i}": dict(kind="torch", vis=0.0, args=dict(power=15.0)) for i in (1, 2, 3, 4)}, **{f"shards{i}": dict(kind="shards", vis=0.0) for i in (1, 2, 3, 4)}, **{f"ring{i}": dict(kind="ripple", vis=0.0) for i in (1, 2, 3)},
        runtent=dict(kind="runtent", vis=0.0), camel=dict(kind="camel", vis=0.0), zz=dict(kind="zzz", vis=0.0), helmet=dict(kind="helmet", vis=0.0), sq=dict(kind="squad", vis=0.0, args=dict(count=5, gap=0.56)), drops=dict(kind="splash", vis=0.0),
        glow=dict(kind="glow", vis=0.0, args=dict(power=20.0, r=0.22, count=30, size=0.25)), warm=dict(kind="glow", vis=0.0, args=dict(power=60.0, r=0.01, count=0, size=0.8)),
    ),
    keys=[
        # the hook: a mountain of soldiers, and it is too many
        *place("0", "hill", "gideon", things=("glow",)), ("0", "crowd", dict(look=0.0, wave=1.0), 0.04), ("1.9", "crowd", dict(wave=0.0), 0.5), *who("0", "gideon", 0.0, -0.95, 0.0, arms="hips", proud=1.0, joy=1.0), *thing("0", "glow", 0.0, -1.0, 0.0, 0.05, 2.6, lit=0.0), ("1.7", "glow", dict(s=1.0, z=1.95, lit=1.0), 1.0),
        ("2.2", "gideon", dict(head=(-0.35, 0, 0.0), proud=0.0), 0.5), ("m:toomany-0.12", "gideon", dict(arms="down", x=0.0, y=-0.95), 0.04), ("m:toomany+0.4", "gideon", dict(joy=0.0, head=(-0.25, 0.20, 0.0)), 0.4), ("m:toomany+1.0", "gideon", dict(head=(0.0, 0, 0.9), face=0.5), 0.45),
        # too many?
        ("b1-0.10", "gideon", dict(face=0.0, head=(-0.12, 0, 0.0), arms=(-0.75, 0.75), sad=0.4), 0.25), ("b1+0.6", "gideon", dict(head=(-0.12, 0.22, 0.0)), 0.3),
        *place("m:enemy-0.12", "valley", "gideon", "s2", things=("rockL", "rockR")), *who("m:enemy-0.12", "gideon", -0.30, -1.62, PI + 0.12, kneel=0.35, armR=(-1.5, 0.4)), *who("m:enemy-0.12", "s2", 0.40, -1.58, PI - 0.15, kneel=0.35), *thing("m:enemy-0.12", "rockL", -0.66, -0.74, 0.3, 1.0), *thing("m:enemy-0.12", "rockR", 0.60, -0.72, 1.7, 1.0),
        ("m:valley-0.2", "gideon", dict(head=(0, 0, 0.7)), 0.4), ("m:valley+0.2", "s2", dict(head=(0, 0, -0.7)), 0.4),
        *place("m:camels-0.12", "herd", "s2"), ("m:camels-0.12", "herd", dict(look=0.10), 0.04), ("m:camels-0.08", "herd", dict(look=1.0), 1.5), *who("m:camels-0.12", "s2", -0.10, -1.05, PI - 0.6, armR=(-1.4, 0.2)), *[(f"m:camels+{0.22 * i:.2f}", "s2", dict(armR=(-1.4 if i % 2 else -1.15, 0.45 - 0.13 * i), head=(0.12 if i % 2 else -0.05, 0, 0.35 - 0.10 * i)), 0.18) for i in range(9)],
        ("m:count-0.05", "s2", dict(face=0.0, armR=(-2.35, -0.12), head=(0.05, 0.22, 0), sad=1.0), 0.40), *shake("m:count+0.45", "s2", 5, 0.22, 0.14),
        # you'll think you did it all by yourselves
        *place("b2-0.10", "tent", "gideon", things=("glow",)), *who("b2-0.10", "gideon", 0.25, -0.55, -0.15, arms="pray", head=(-0.30, 0, 0.25)), *thing("b2-0.10", "glow", 0.52, -0.62, 0.0, 0.2, 2.05), ("b2-0.05", "glow", dict(s=1.0, z=1.78), 0.7), ("m:win-0.1", "gideon", dict(arms=(-0.7, 0.35)), 0.4), ("m:win+0.9", "gideon", dict(head=(-0.20, 0.15, 0.25)), 0.5),
        *place("m:think-0.45", "bare", "s1", "s2", "s3", things=("crown1", "crown2", "crown3")), *who("m:think-0.45", "s1", -0.72, -0.35, 0.10, arms=(-2.35, 0.75), joy=1.0, proud=1.0), *who("m:think-0.45", "s2", 0.0, -0.55, 0.0, arms="hips", joy=1.0, proud=1.0), *who("m:think-0.45", "s3", 0.72, -0.35, -0.10, arms=(-2.35, 0.75), joy=1.0, proud=1.0),
        *[k for i, n in enumerate(("s1", "s3")) for q in range(6) for k in ((f"m:think+{0.40 * q + 0.1 * i:.2f}", n, dict(arms=(-2.75 if q % 2 else -2.05, 0.65), face=(0.35 if q % 2 else -0.15) * (1 - 2 * i)), 0.32),)], *hop("m:think+0.2", "s2", 6, 0.08, 0.17), ("m:think+0.5", "s2", dict(armR=(-2.8, 0.25)), 0.3), ("m:think+1.4", "s2", dict(armR=(-1.0, -0.45), armL=(-1.0, -0.45)), 0.35),
        # whoever is afraid, let him go home
        *place("m:whoever-0.12", "hill", "s1", "s2", "s3"), ("m:whoever-0.12", "crowd", dict(look=0.0, wave=0.0), 0.04), *who("m:whoever-0.12", "s1", -0.66, -0.62, 0.10, armL="hips"), *who("m:whoever-0.12", "s2", 0.02, -0.70, 0.0, sad=1.0, arms="hug"), *who("m:whoever-0.12", "s3", 0.70, -0.60, -0.10, sad=0.6),
        *tremble("m:whoever+0.1", "s2", 34, 0.02), *tremble("m:whoever+0.9", "s3", 24, 0.70), ("m:whoever+0.7", "s1", dict(head=(0, 0, 0.7)), 0.4), ("m:whoever+1.5", "s3", dict(head=(0, 0, -0.6)), 0.4), ("m:home-0.05", "s2", dict(armL="down", armR=(-2.75, 0.20), head=(0.10, 0, -0.45)), 0.55), ("m:home+0.55", "s3", dict(armL=(-2.75, 0.20)), 0.40), ("m:home+0.85", "s1", dict(armL=(-2.75, 0.20), sad=1.0), 0.35),
        # and twenty-two thousand men went home
        *place("b3-0.10", "hill", "gideon"), *who("b3-0.10", "gideon", 0.0, -1.10, PI - 0.3, arms="down"), ("b3+0.05", "crowd", dict(look=1.0), 2.5), ("b3+0.35", "gideon", dict(armR=(-1.4, 0.55), armL=(-1.4, 0.55)), 0.4), ("m:went+0.05", "gideon", dict(face=0.0, arms="down", sad=1.0, head=(0.0, 0, 0)), 0.55),
        # still too many
        *place("b4-0.10", "hill", "gideon", things=("glow",)), ("b4-0.10", "crowd", dict(look=1.0, wave=0.0), 0.04), *who("b4-0.10", "gideon", 0.0, -0.95, 0.0, sad=0.4, head=(-0.30, 0, 0)), *thing("b4-0.10", "glow", 0.32, -1.05, 0.0, 1.0, 1.85), ("m:still+0.15", "gideon", dict(armL=(-2.15, -0.15), armR=(-2.15, -0.15), head=(-0.05, 0, 0), sad=1.0), 0.35), ("m:still+1.2", "gideon", dict(arms="down", head=(-0.25, 0, 0.2)), 0.5),
        *place("m:water-1.75", "water", "gideon", "s1", "s2", "s3"), *who("m:water-1.75", "gideon", 0.05, 1.42, PI2 - 0.5, armL=(-1.3, 0.3), joy=0.4), *[k for i, n in enumerate(("s1", "s2", "s3")) for k in who("m:water-1.75", n, -1.05 - 0.62 * i, 1.30 + 0.05 * (i % 2), PI2 - 0.2)], ("m:water-1.70", "gideon", dict(x=0.95), 1.7), *[("m:water-1.70", n, dict(x=0.35 - 0.62 * i), 1.75) for i, n in enumerate(("s1", "s2", "s3"))],
        # most of them drank on their knees
        *place("b5-0.10", "water", "s4", "s5", "e3", "s1"), *[k for n, x, f in (("s4", -0.72, 0.1), ("s5", 0.02, 0.0), ("s1", 0.74, -0.1)) for k in who("b5-0.10", n, x, 1.32, f, arms=(-0.7, 0.15))], ("b5-0.10", "e3", dict(s=0.0), 0.04), *[("m:knees-0.55", n, dict(kneel=1.0), 0.45) for n in ("s4", "s5", "s1")], *[(f"m:knees+{0.05 + 0.10 * i:.2f}", n, dict(lean=-1.05, arms=(-1.5, 0.22), head=(-0.15, 0, 0)), 0.35) for i, n in enumerate(("s4", "s5", "s1"))],
        *[(f"m:knees+{0.35 + 0.1 * i:.2f}", f"ring{i + 1}", dict(vis=1.0, x=x, y=0.62, z=0.035, s=0.3), 0.04) for i, x in enumerate((-0.72, 0.02, 0.74))], *[(f"m:knees+{0.40 + 0.1 * i:.2f}", f"ring{i + 1}", dict(s=1.1), 0.9) for i in range(3)], *[(f"m:knees+{0.7 + 0.22 * q + 0.07 * i:.2f}", n, dict(head=(0.05 if q % 2 else -0.15, 0, 0)), 0.2) for q in range(5) for i, n in enumerate(("s4", "s5", "s1"))],
        # but three hundred drank from their hands
        *place("m:three-0.12", "water", "s1", "s2", "s3", things=("glow",)), *[k for n, x, f in (("s1", -0.70, 0.12), ("s2", 0.0, 0.0), ("s3", 0.70, -0.12)) for k in who("m:three-0.12", n, x, 1.30, f, kneel=0.45, lean=-0.42, arms=(-0.75, -0.18), head=(0, 0, 0))], ("m:three-0.12", "glow", dict(vis=0.0), 0.04), *[(f"m:three-0.12", f"ring{i}", dict(vis=0.0), 0.04) for i in (1, 2, 3)],
        *[(f"m:hands-{0.75 - 0.12 * i:.2f}", n, dict(lean=-0.05, arms=(-1.92, -0.30), head=(0.10, 0, 0)), 0.45) for i, n in enumerate(("s1", "s2", "s3"))], *[(f"m:hands+{0.15 + 0.42 * q + 0.10 * i:.2f}", n, dict(head=(0.02, 0, 0.55 * (-1) ** (q + i))), 0.25) for q in range(4) for i, n in enumerate(("s1", "s2", "s3"))],
        *thing("m:those-0.25", "glow", 0.0, 1.10, 0.0, 0.1, 2.5, lit=1.4), ("m:those-0.20", "glow", dict(s=1.3, z=1.85), 0.6), *[(f"m:those+{0.15 + 0.12 * i:.2f}", n, dict(arms="down", head=(-0.32, 0, 0), kneel=0.0, lean=0.0), 0.5) for i, n in enumerate(("s1", "s2", "s3"))], *[(f"m:just+{0.15 + 0.1 * i:.2f}", n, dict(joy=1.0, head=(0.0, 0, (0.5, 0.0, -0.5)[i])), 0.4) for i, n in enumerate(("s1", "s2", "s3"))], ("m:just+0.6", "s2", dict(armR=(-1.0, -0.45)), 0.4),
        # three hundred men, and what did Gideon give them?
        *place("b6-0.10", "bare", "gideon", "s1", "s2", "s3"), *who("b6-0.10", "s1", -0.90, 0.05, 0.10, armR="down", proud=0.8), *who("b6-0.10", "s2", -0.28, 0.12, 0.05, proud=0.8), *who("b6-0.10", "s3", 0.34, 0.05, 0.0, proud=0.8), *who("b6-0.10", "gideon", 0.95, -0.42, -PI2 + 0.45, arms="down"), *[(f"b6+{0.55 + 0.13 * i:.2f}", n, dict(armR=(-2.05, 0.35)), 0.2) for i, n in enumerate(("s1", "s2", "s3"))],
        ("m:what-0.2", "gideon", dict(face=0.0, head=(0, 0, -0.35), joy=1.0), 0.4), *[(f"m:what+{0.5 + 0.15 * i:.2f}", n, dict(arms=(-1.05, 0.12), joy=1.0, proud=0.0, head=(0.05, 0, 0.35)), 0.35) for i, n in enumerate(("s1", "s2", "s3"))],
        *place("m:horn-0.22", "bare", "s1", "gideon", things=("horn1",)), *who("m:horn-0.22", "s1", -0.22, -0.40, 0.25, armR=(-1.35, 0.05), armL="down", head=(0.12, 0, 0.1)), *who("m:horn-0.22", "gideon", 0.62, -0.30, -PI2 + 0.45, armR=(-1.15, 0.0), joy=1.0), *thing("m:horn-0.22", "horn1", 0.0, -0.05, 0.6, 1.15, 0.03, hold="s1.R"), ("m:horn+0.35", "s1", dict(head=(0.05, 0.28, 0.1)), 0.3),
        *place("m:jar-0.35", "bare", "s2", "s3", things=("jar2",)), *who("m:jar-0.35", "s2", -0.05, -0.45, 0.10, arms=(-1.05, -0.02), head=(0.35, 0, 0)), *who("m:jar-0.35", "s3", 0.72, -0.15, -0.55, arms="down", head=(0.1, 0, 0)), *thing("m:jar-0.35", "jar2", 0.0, -0.46, 0.0, 1.0, 0.46, hold="s2.robe"), ("m:jar+0.50", "s2", dict(lean=-0.30, head=(0.55, 0, 0)), 0.35), ("m:jar+1.15", "s2", dict(lean=0.0, head=(0.0, 0, 0.75), sad=0.5), 0.35), ("m:jar+1.2", "s3", dict(arms=(-0.6, 0.75), head=(0, 0.15, 0)), 0.3),
        *place("m:torch-0.30", "bare", "gideon", things=("jar4", "torch4")), *who("m:torch-0.30", "gideon", 0.0, -0.45, 0.0, armL=(-0.95, -0.05), armR=(-1.62, 0.12), joy=0.6), *thing("m:torch-0.30", "jar4", 0.02, -0.44, 0.0, 1.0, 0.40, hold="gideon.robe"), *thing("m:torch-0.30", "torch4", 0.27, -0.44, 0.0, 0.55, 1.00, hold="gideon.robe", lit=1.0),
        ("m:inside-0.50", "torch4", dict(x=0.02), 0.30), ("m:inside-0.25", "torch4", dict(z=0.55), 0.55), ("m:inside-0.25", "gideon", dict(armR=(-1.05, -0.10), head=(0.30, 0, 0)), 0.55), ("m:inside+0.22", "torch4", dict(s=0.38, z=0.52), 0.12), ("m:inside+0.30", "torch4", dict(vis=0.0), 0.04), ("m:inside+0.55", "gideon", dict(head=(0.0, 0, 0.0), joy=1.0, armR=(-1.95, -0.32)), 0.35),
        # they crept up around the camp
        *place("b7-0.10", "valley", "gideon", "s1", "s2", things=("jar4", "jar1", "jar2", "zz")), ("b7-0.10", "camp", dict(look=0.0, wave=0.0), 0.04), *[k for i, (n, x) in enumerate((("gideon", -0.30), ("s1", -1.26), ("s2", -2.22))) for k in who("b7-0.10", n, x, -0.95 + 0.06 * (i % 2), PI2 - 0.15, arms=(-1.05, -0.02), lean=-0.10)], *[("b7-0.05", n, dict(x=x), 2.9) for n, x in (("gideon", 1.02), ("s1", 0.06), ("s2", -0.90))],
        *tiptoe("b7", "gideon", 9), *tiptoe("b7+0.1", "s1", 9), *tiptoe("b7+0.2", "s2", 9), *[k for i, n in ((4, "gideon"), (1, "s1"), (2, "s2")) for k in thing("b7-0.10", f"jar{i}", 0.0, -0.46, 0.0, 0.95, 0.46, hold=n + ".robe")], *thing("b7-0.10", "zz", 0.25, 0.10, 0.0, 1.3, 0.75), ("b7+0.2", "zz", dict(z=0.95, s=1.6), 1.4), ("b7+1.6", "zz", dict(s=0.6, z=0.75), 0.04), ("b7+1.65", "zz", dict(z=0.95, s=1.6), 1.4),
        *place("m:sound-0.25", "valley", "gideon", "s2", "pip", things=("jar2",)), *who("m:sound-0.25", "gideon", -0.45, -0.95, PI2 - 0.55, armR=(-1.95, -0.32), armL="down", head=(0.05, 0, 0)), *who("m:sound-0.25", "s2", 0.55, -0.80, -0.35, arms=(-1.05, -0.02), sad=0.0), ("m:sound-0.25", "pip", dict(x=0.10, y=-1.30, face=-PI2 + 0.9, s=0.62, look=0.0, vis=1.0, z=0.0), 0.04), *thing("m:sound-0.25", "jar2", 0.0, -0.46, 0.0, 0.95, 0.46, hold="s2.robe"),
        ("m:sound+0.25", "pip", dict(z=0.05), 0.12), ("m:sound+0.40", "pip", dict(z=0.0), 0.12), ("m:sound+0.45", "gideon", dict(face=0.55, head=(0.35, 0, 0)), 0.22), ("m:sound+0.55", "s2", dict(head=(0.25, 0, 0.35)), 0.25), ("m:sound+1.05", "pip", dict(look=-0.5), 0.3), ("m:sound+1.1", "gideon", dict(head=(0.0, 0, -0.2)), 0.4),
        *place("m:then-0.15", "valley", "gideon", things=("jar4", "horn4")), *who("m:then-0.15", "gideon", 0.0, -1.00, 0.0, armL=(-1.05, -0.02), armR="down", head=(0.10, 0, 0)), *thing("m:then-0.15", "jar4", 0.02, -0.44, 0.0, 1.0, 0.50, hold="gideon.robe"), ("m:then-0.15", "horn4", dict(vis=0.0), 0.04), ("m:then+0.35", "gideon", dict(armL=(-2.72, -0.10), armR=(-2.72, -0.10), head=(-0.10, 0, 0)), 0.8), ("m:then+0.35", "jar4", dict(z=1.285, y=-0.24), 0.8),
        # smash!
        ("m:smash-0.12", "gideon", dict(armL=(-1.35, 0.02), armR=(-1.35, 0.02), lean=-0.10), 0.12), ("m:smash-0.12", "jar4", dict(z=0.80, y=-0.46), 0.12), *thing("m:smash-0.02", "torch4", 0.0, 0.0, 0.0, 1.0, 0.12, hold="gideon.R", lit=0.0), ("m:smash-0.02", "torch4", dict(vis=0.0), 0.04), *burst("m:smash+0.02", 4, 0.0, -1.45, 0.78), ("m:smash+0.12", "gideon", dict(armR=(-2.65, 0.22), armL=(-0.9, 0.5), lean=0.05, joy=1.0, head=(-0.10, 0, 0)), 0.25),
        *place("m:jars-0.35", "valley", "s1", "s2", "s3", things=("jar1", "jar2", "jar3")), *[k for i, (n, x) in enumerate((("s1", -0.70), ("s2", 0.0), ("s3", 0.70))) for k in who("m:jars-0.35", n, x, -0.75, 0.10 * (1 - i), arms=(-2.72, -0.10), head=(-0.1, 0, 0))], *[k for i in (1, 2, 3) for k in thing("m:jars-0.35", f"jar{i}", 0.0, -0.24, 0.0, 1.0, 1.285, hold=f"s{i}.robe")],
        *[k for i, (n, x) in enumerate((("s1", -0.70), ("s2", 0.0), ("s3", 0.70))) for k in ((f"m:jars+{0.28 * i - 0.12:.2f}", n, dict(arms=(-1.35, 0.02), lean=-0.10), 0.12), (f"m:jars+{0.28 * i - 0.12:.2f}", f"jar{i + 1}", dict(z=0.80, y=-0.46), 0.12), *thing(f"m:jars+{0.28 * i - 0.02:.2f}", f"torch{i + 1}", 0.0, 0.0, 0.0, 1.0, 0.12, hold=f"{n}.R", lit=0.0), (f"m:jars+{0.28 * i - 0.02:.2f}", f"torch{i + 1}", dict(vis=0.0), 0.04), *burst(f"m:jars+{0.28 * i + 0.02:.2f}", i + 1, x, -1.20, 0.78), (f"m:jars+{0.28 * i + 0.12:.2f}", n, dict(armR=(-2.65, 0.22), armL=(-0.9, 0.5), lean=0.05, joy=1.0), 0.25))],
        *place("m:lights-0.35", "valley", "gideon", "s1", things=("lights", "torch4", "torch1")), ("m:lights-0.35", "lights", dict(look=0.0), 0.04), ("m:lights-0.25", "lights", dict(look=1.0), 1.7), *who("m:lights-0.35", "gideon", -0.42, -1.75, PI + 0.10, armR=(-2.75, 0.15)), *who("m:lights-0.35", "s1", 0.40, -1.72, PI - 0.10, armR=(-2.75, 0.15)), *thing("m:lights-0.35", "torch4", 0.0, 0.0, 0.0, 1.0, 0.12, hold="gideon.R", lit=1.0), *thing("m:lights-0.35", "torch1", 0.0, 0.0, 0.0, 1.0, 0.12, hold="s1.R", lit=1.0), ("m:lights+0.8", "camp", dict(wave=0.5), 0.3),
        *place("m:horns-0.20", "valley", "gideon", "s1", "s2", things=("lights", "horn4", "horn1", "horn2", "torch4", "torch1", "torch2")), ("m:horns-0.20", "lights", dict(look=1.0), 0.04), ("m:horns-0.20", "camp", dict(wave=1.0), 0.04), *[k for n, i, x, y, f in (("gideon", 4, 0.0, -1.05, 0.55), ("s1", 1, -0.74, -0.66, 0.50), ("s2", 2, 0.74, -0.66, -0.55)) for k in (*who("m:horns-0.20", n, x, y, f, armR=(-2.6, 0.45), armL=(-1.72, -0.22), head=(-0.18, 0, 0)), *thing("m:horns-0.20", f"torch{i}", 0.0, 0.0, 0.0, 1.0, 0.12, hold=f"{n}.R", lit=1.0), *thing("m:horns-0.20", f"horn{i}", 0.0, -0.24, 0.0, 1.0, 0.985, hold=f"{n}.robe"))],
        *[(f"m:horns+{0.05 + 0.30 * q:.2f}", n, dict(lean=0.14 if q % 2 == 0 else 0.0), 0.28) for q in range(9) for n in ("gideon", "s1", "s2")],
        # and the whole enemy army ran away
        *place("b9-0.10", "valley", "e1", "e2", "e3", things=("lights", "runtent", "camel", "warm")), *thing("b9-0.10", "warm", 0.2, -2.6, 0.0, 1.0, 1.9, lit=0.75), ("b9-0.10", "lights", dict(look=1.0), 0.04), ("b9-0.10", "camp", dict(wave=1.0, look=0.0), 0.04), ("b9-0.05", "camp", dict(look=1.0), 2.6), *[k for n, x, y in (("e1", -0.45, -0.75), ("e2", -1.15, -0.45), ("e3", -1.75, -0.85)) for k in who("b9-0.10", n, x, y, PI2 - 0.15, arms=(-2.6, 0.55), sad=1.0, lean=-0.18, walk=1.0)], *[("b9-0.08", n, dict(x=x), 2.6) for n, x in (("e1", 2.9), ("e2", 2.2), ("e3", 1.6))],
        *thing("b9-0.10", "camel", -2.3, -0.38, PI2, 0.85), ("b9+0.1", "camel", dict(x=1.2), 2.6), *thing("b9-0.10", "runtent", -2.9, -1.35, PI2 - 0.4, 0.95), ("b9+0.35", "runtent", dict(x=0.75), 2.4), *[k for i in range(12) for k in ((f"b9+{0.2 * i:.2f}", "camel", dict(z=0.09 if i % 2 == 0 else 0.0), 0.2), (f"b9+{0.2 * i:.2f}", "runtent", dict(z=0.05 if i % 2 == 0 else 0.0), 0.2))],
        # do you feel too small today?
        *place("b10-0.10", "bare", "boy", things=("sq", "helmet")), *thing("b10-0.10", "sq", 0.0, 0.30, 0.0, 1.12), *who("b10-0.10", "boy", 0.0, -0.75, 0.0, s=1.0, sad=1.0, arms="down"), *thing("b10-0.10", "helmet", 0.0, 0.0, 0.0, 1.32, 0.93, hold="boy.robe"), ("b10-0.10", "helmet", dict(rx=-0.10), 0.04), ("m:small-0.6", "helmet", dict(z=0.735, rx=0.0), 0.14), ("m:small+0.1", "boy", dict(arms=(-2.45, 0.30), head=(-0.05, 0, 0)), 0.3), ("m:small+0.35", "helmet", dict(z=0.94, rx=-0.12), 0.3), ("m:small+0.9", "boy", dict(head=(0.0, 0, 0.40)), 0.4),
        *place("m:god-0.12", "bare", "boy", "gideon", things=("lights", "torch1", "glow")), *who("m:god-0.12", "gideon", 0.62, -0.80, -0.5, joy=1.0, armR=(-0.95, 0.10), s=0.0), ("m:god-0.12", "lights", dict(look=0.0), 0.04), ("m:god+0.3", "lights", dict(look=1.0), 2.8), *who("m:god-0.12", "boy", 0.0, -1.10, 0.0, s=1.0, armR=(-1.5, 0.35), head=(0.0, 0, -0.35)), *thing("m:god-0.12", "torch1", 0.0, 0.0, 0.0, 0.85, 0.12, hold="boy.R", lit=1.0), *thing("m:god-0.12", "glow", 0.0, -1.10, 0.0, 0.1, 2.0, lit=0.5), ("m:god", "glow", dict(s=1.0, z=1.45), 1.2),
        ("m:god+0.6", "boy", dict(head=(-0.30, 0, 0)), 0.5), ("m:god+1.7", "boy", dict(joy=1.0, head=(-0.05, 0, 0), armR=(-2.75, 0.30)), 0.5), ("m:size+0.2", "boy", dict(proud=1.0, armL="hips"), 0.4), ("m:size+1.3", "boy", dict(head=(-0.05, 0, 0.45)), 0.6), ("m:size+2.6", "boy", dict(head=(-0.05, 0, 0.0)), 0.6),
    ],
    shots=[
        ("m:toomany-0.12", (0.0, 0.0, 1.10), -90, 6, 6.6, 45, 0.14),
        ("m:enemy-0.12", (0.0, -0.9, 0.96), -88, 3, 2.7, 47, 0.12),
        ("m:camels-0.12", (0.0, 0.2, 0.98), -90, 13, 6.6, 45, 0.08),
        ("b2-0.10", (0.0, 0.0, 1.10), -90, 7, 5.4, 45, 0.06),
        ("m:think-0.45", (0.0, -0.3, 1.00), -90, 5, 4.2, 45, 0.08),
        ("m:whoever-0.12", (0.0, -0.3, 0.86), -90, 3, 4.4, 45, 0.08),
        ("b3-0.10", (0.0, -0.4, 0.84), -90, 5, 4.2, 45, 0.10),
        ("b4-0.10", (0.0, 0.0, 1.10), -90, 6, 6.4, 45, 0.04),
        ("m:water-1.75", (0.08, -0.9, 1.02), -92, 3, 3.0, 47, 0.12),
        ("b5-0.10", (0.0, 0.8, 0.76), -90, 9, 5.4, 45, 0.06),
        ("m:three-0.12", (0.0, 0.9, 0.60), -90, 8, 4.7, 45, 0.10),
        ("m:those-0.30", (0.0, 1.1, 0.78), -90, 7, 4.2, 45, 0.12),
        ("b6-0.10", (0.0, 1.0, 1.02), -90, 6, 4.9, 45, 0.06),
        ("m:horn-0.22", (0.10, 0.0, 0.80), -90, 5, 5.8, 45, 0.08),
        ("m:jar-0.35", (0.24, -0.4, 0.92), -90, 4, 3.5, 47, 0.08),
        ("m:torch-0.30", (0.22, -0.4, 0.86), -90, 6, 3.5, 47, 0.08),
        ("b7-0.10", (0.02, -0.5, 0.98), -90, 7, 2.9, 47, 0.14),
        ("m:sound-0.25", (0.0, -0.3, 0.80), -90, 8, 5.5, 45, 0.06),
        ("m:then-0.15", (0.05, -0.9, 0.76), -90, 6, 3.6, 46, 0.10),
        ("m:jars-0.35", (0.0, -0.9, 1.10), -90, 3, 3.3, 46, 0.12),
        ("m:lights-0.35", (0.0, -0.7, 0.98), -90, 4, 4.4, 45, 0.06),
        ("m:horns-0.20", (0.0, 0.8, 1.36), -90, 8, 6.9, 45, 0.06),
        ("b9-0.10", (0.0, -0.7, 1.04), -90, 2, 4.0, 45, 0.10),
        ("b10-0.10", (0.0, -0.2, 0.92), -90, 8, 5.0, 45, 0.04),
        ("m:god-0.12", (0.0, -0.4, 0.86), -90, 4, 4.1, 45, 0.10),
        (None, (0.0, 0.2, 1.26), -90, 6, 6.2, 45, 0.10),
    ],
    sfx=[("0.05", "crowd_shout.wav", 0.10), ("1.8", "sparkle.wav", 0.08), ("m:think", "ding.wav", 0.05), ("b3+0.1", "crowd_walk.wav", 0.16), ("m:knees+0.3", "splash.wav", 0.08), ("m:those-0.2", "sparkle.wav", 0.10), ("m:horn-0.1", "squeak.wav", 0.05), ("m:sound+0.27", "ding.wav", 0.10),
         ("m:smash+0.02", "clonk_big.wav", 0.35), ("m:jars+0.02", "clonk_big.wav", 0.25), ("m:jars+0.30", "clonk.wav", 0.30), ("m:jars+0.58", "clonk_big.wav", 0.25), ("m:lights-0.2", "fire_roar.wav", 0.12), ("m:horns-0.05", "shofar.wav", 0.30), ("b9", "crowd_shout.wav", 0.14), ("b9+0.1", "crowd_walk.wav", 0.20), ("m:small-0.5", "clonk.wav", 0.10), ("m:god+0.3", "fire_roar.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)
