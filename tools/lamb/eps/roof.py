"""Little Lamb Stories EP17: the four friends who opened a roof (Mark 2:1-12)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
CX, CY, RZ = -0.55, 1.45, 1.64       # middle of the hole; top of the roof
OUT_L, OUT_R = (-0.12, 1.02), (-0.12, 1.02)
F = ["f0", "f1", "f2", "f3"]
SIDE = dict(f0=(0.50, 0.62), f1=(-0.50, 0.62), f2=(0.50, -0.62), f3=(-0.50, -0.62))      # round the mat, all walking to -X
TOP = dict(f2=(1.16, 0.10), f3=(-1.16, 0.10), f0=(0.52, 0.80), f1=(-0.52, 0.80))         # round the hole
MZ = 0.38                            # the mat, carried


def carry(t, x, y, dur, z=None, ch=None):
    """The mat, the man on it and his four friends, all together."""
    v = {} if z is None else dict(z=z)
    k = [(t, "mat", dict(x=x, y=y, **({} if z is None else dict(z=z + MZ))), dur),
         (t, "man", dict(x=x + 0.62, y=y, **({} if z is None else dict(z=z + MZ + 0.13))), dur)]
    return k + [(t, f, dict(x=x + SIDE[f][0], y=y + SIDE[f][1], **v, **(ch or {})), dur) for f in F]


def side_arms(t, on=True):
    out = [(t, f, dict(armR=(-0.10, 0.34)) if SIDE[f][1] > 0 else dict(armL=(-0.10, 0.34)), 0.3) for f in F]
    return out if on else [(t, f, dict(arms="down"), 0.3) for f in F]


CROWD = dict(c0=("man1", -0.62, 0.62), c1=("woman2", -0.20, 0.30), c2=("man4", 1.10, 0.10), c3=("woman1", -0.05, -0.12), c4=("man2", 0.55, -0.25), c5=("woman3", -0.35, -0.72))
BACK = dict(c0=(-0.98, 0.70), c1=(-0.38, 0.71), c2=(1.16, 0.04), c3=(-1.22, -0.72), c4=(1.20, -0.80), c5=(-0.62, -0.95))
LID = [(-0.608 + 0.304 * i) for i in range(5)]
ROPE0 = dict(z=RZ + 0.06, sz=0.72)   # tops of the ropes stay in the friends' hands

EP = dict(
    slug="roof", title="THEY OPENED A ROOF", ref="Mark 2",
    verse=["\u201cWhen Jesus saw their faith,", "he said unto the sick of the palsy,", "Son, thy sins be forgiven thee.\u201d"],
    verse_ref="MARK 2:5 (KJV)",
    vo=dict(
        text=("Four men tore a hole in a roof... just to get their friend to Jesus.\n"
              "Their friend couldn't walk. He couldn't go anywhere on his own.\n"
              "Then they heard that Jesus was in town! So they picked him up, mat and all, and carried him there.\n"
              "But the house was packed. They couldn't even get near the door.\n"
              "Most people would have turned around and gone home. They climbed up on the roof!\n"
              "Piece by piece, they pulled it open. And they lowered their friend down on ropes... right in front of Jesus.\n"
              "Jesus looked up, and saw their faith. He smiled and said, \"Son, your sins are forgiven.\"\n"
              "Some of the teachers frowned. \"Only God can forgive sins!\"\n"
              "So Jesus turned to the man. \"Get up. Take your mat, and go home.\"\n"
              "And he stood up! He rolled up his mat, and walked right out in front of everyone!\n"
              "He didn't get there on his own. He had friends who wouldn't give up on him.\n"
              "Who could you bring to Jesus?"),
        beats=["Four men", "Their friend", "Then they heard", "But the house", "Most people", "Piece by piece", "Jesus looked", "Some of the", "So Jesus",
               "And he stood", "He didn't get", "Who could"],
        marks={"hole": "hole", "own": "on his own.", "town": "in town", "picked": "picked him", "carried": "carried him", "packed": "packed", "door": "the door", "home": "gone home",
               "climbed": "climbed", "piece": "Piece by", "open": "it open", "lowered": "lowered", "right": "right in", "looked": "looked up", "faith": "their faith", "smiled": "smiled",
               "son": "Son,", "forgiven": "are forgiven", "frowned": "frowned", "only": "Only God", "turned": "turned to", "getup": "Get up", "take": "Take your", "stood": "stood up",
               "rolled": "rolled", "walked": "walked right", "everyone": "everyone", "friends": "had friends", "giveup": "give up"}),
    music=dict(sad="b1", resolve="b9"),
    endcard_at="w:Who-0.2",
    set=dict(road=(-0.75, 0.85), hills=9, stones=10, sun=(2.3, 4.4, 3.0),
             trees=[(2.9, 2.6, 1.0), (-3.0, 2.4, 0.95), (3.7, 1.7, 0.8)],
             decor=[("openhouse", dict(at=(CX, CY))), ("house", dict(at=(-3.1, 0.75), w=0.9, d=0.8, h=0.8)), ("bush", dict(at=(-2.7, -1.5), thorns=False, r=0.3))]),
    cast=dict(
        jesus=dict(preset="jesus", x=CX - 1.12, y=CY - 0.20, face=PI2 - 0.3, joy=0.6, head=(-0.42, 0, 0)),
        man=dict(preset="man2", x=CX + 0.62, y=CY, z=0.86 + 0.13, face=PI2, lie=1.0, joy=0.2, cloth=(0.72, 0.60, 0.42), robe=(0.44, 0.50, 0.58)),
        t0=dict(preset="elder", x=CX + 1.02, y=CY + 0.70, face=-0.5, head=(-0.3, 0, 0)),
        t1=dict(preset="man1", x=CX + 0.32, y=CY + 0.71, face=-0.4, head=(-0.3, 0, 0), cloth=(0.32, 0.36, 0.58), robe=(0.80, 0.76, 0.68)),
        d0=dict(preset="man3", x=CX + 1.95, y=CY - 0.55, face=-PI2, s=0.0), d1=dict(preset="woman1", x=CX + 1.98, y=CY + 0.12, face=-PI2 + 0.3, s=0.0),
        d2=dict(preset="man4", x=CX + 1.86, y=CY - 1.20, face=-PI2 - 0.4, s=0.0),
        **{n: dict(preset=v[0], x=CX + BACK[n][0], y=CY + BACK[n][1], face=0.2, head=(-0.35, 0, 0)) for n, v in CROWD.items() if n in ("c0", "c1", "c2")},
        **{n: dict(preset=v[0], x=CX + BACK[n][0], y=CY + BACK[n][1], face=PI2, head=(-0.35, 0, 0), s=0.0) for n, v in CROWD.items() if n not in ("c0", "c1", "c2")},
        **{f: dict(preset=p, x=CX + TOP[f][0], y=CY + TOP[f][1], z=RZ, face="@man", lean=0.22, joy=0.3, arms="reach", **kw)
           for f, p, kw in zip(F, ("man3", "shepherd", "man4", "man1"), ({}, {}, {}, dict(robe=(0.60, 0.30, 0.24))))},
        pip=dict(kind="pip", x=2.74, y=-1.72, face=-0.3, s=0.0),
    ),
    props={"mat": dict(kind="mat", x=CX, y=CY, z=0.86), "ropes": dict(kind="ropes", x=CX, y=CY, z=0.88, sz=RZ + 0.78 - 0.88), "roll": dict(kind="matroll", hold="man.back", vis=0.0),
           **{f"lid{i}": dict(kind="roofpiece", x=CX + 1.12, y=CY - 0.72, z=RZ + 0.06 + 0.10 * i, rz=PI2) for i in range(5)}},
    keys=[
        # the hook: he is on his way down
        ("0", "mat", dict(z=0.40), "b1"), ("0", "man", dict(z=0.53), "b1"), ("0", "ropes", dict(z=0.42, sz=RZ + 0.78 - 0.42), "b1"),
        # (cut) outside, on his mat, alone
        ("b1", "mat", dict(x=2.0, y=-0.75, z=0.0), 0.04), ("b1", "man", dict(x=2.62, y=-0.75, z=0.13, joy=0.0, sad=0.9), 0.04), ("b1", "ropes", dict(vis=0.0), 0.04),
        *[("b1", f"lid{i}", dict(x=CX + LID[i], y=CY, z=RZ - 0.045, rz=0.0), 0.04) for i in range(5)],
        *[("b1", n, dict(x=CX + v[1], y=CY + v[2], s=1.0, face="@jesus", head=(0, 0, 0)), 0.04) for n, v in CROWD.items()],
        ("b1", "jesus", dict(head=(0, 0, 0), joy=0.3), 0.04), ("b1", "t0", dict(head=(0, 0, 0), face="@jesus"), 0.04), ("b1", "t1", dict(head=(0, 0, 0), face="@jesus"), 0.04),
        *[("m:carried-0.15", d, dict(s=1.0), 0.04) for d in ("d0", "d1", "d2")],
        *[("b1", f, dict(x=2.0 + SIDE[f][0] + 1.9, y=-0.75 + SIDE[f][1] * 1.1, z=0.0, face=-PI2, lean=0.0, arms="down", joy=0.0, s=0.0), 0.04) for f in F],
        # they hear the news, run to him, and pick him up
        *[("b2-0.35", f, dict(s=1.0, joy=0.8), 0.3) for f in F],
        *[("b2-0.3", f, dict(x=2.0 + SIDE[f][0], y=-0.75 + SIDE[f][1]), "m:picked-0.35") for f in F],
        ("m:town", "man", dict(sad=0.0, joy=0.5), 0.5),
        *[("m:picked-0.3", f, dict(lean=0.35), 0.3) for f in F], *side_arms("m:picked-0.3"),
        *[("m:picked+0.1", f, dict(lean=0.0), 0.5) for f in F],
        ("m:picked+0.1", "mat", dict(z=MZ), 0.5), ("m:picked+0.1", "man", dict(z=MZ + 0.13), 0.5),
        # to the house: no way in
        *carry("m:carried-0.2", 2.62, 0.55, "m:packed+0.2"),
        *[("m:packed+0.1", d, dict(head=(0, 0, 0.5)), 0.5) for d in ("d0", "d1")],
        ("m:door-0.2", "man", dict(sad=0.6, joy=0.0), 0.5), *[("m:door-0.1", f, dict(joy=0.0, sad=0.5, head=(0.1, 0, 0.3)), 0.4) for f in F],
        # up they go, behind the house, and over the edge
        *carry("m:climbed-0.55", CX, CY + 2.05, 0.04, z=0.25, ch=dict(sad=0.0, joy=0.9, head=(0, 0, 0))), ("m:climbed-0.55", "man", dict(sad=0.0, joy=0.6), 0.04),
        *carry("m:climbed-0.5", CX, CY + 2.05, 0.95, z=RZ), *carry("m:climbed+0.45", CX, CY + 0.62, "b5-0.1", z=RZ),
        # the mat rests at the back; piece by piece the roof comes off
        ("b5-0.05", "mat", dict(z=RZ + 0.01, y=CY + 0.78), 0.04), ("b5-0.05", "man", dict(z=RZ + 0.14, y=CY + 0.78), 0.04), *side_arms("b5-0.05", False),
        ("b5-0.05", "f2", dict(x=CX + 1.16, y=CY + 0.10, face="@lid4"), 0.04), ("b5-0.05", "f3", dict(x=CX - 1.16, y=CY + 0.10, face="@lid0"), 0.04),
        ("b5-0.05", "f0", dict(x=CX + 1.28, y=CY + 0.80, face="@lid4"), 0.04), ("b5-0.05", "f1", dict(x=CX - 1.28, y=CY + 0.80, face="@lid0"), 0.04),
        ("b5+0.1", "f2", dict(arms="reach", lean=0.3), 0.3), ("b5+0.1", "f3", dict(arms="reach", lean=0.3), 0.3),
        *[k for j, i in enumerate((4, 3, 2, 1, 0)) for k in [
            (f"b5+{0.15 + 0.30 * j:.2f}", f"lid{i}", dict(z=RZ + 0.62), 0.22),
            (f"b5+{0.37 + 0.30 * j:.2f}", f"lid{i}", dict(x=CX + 1.12, y=CY - 0.72, rz=PI2), 0.28),
            (f"b5+{0.65 + 0.30 * j:.2f}", f"lid{i}", dict(z=RZ + 0.06 + 0.10 * j), 0.15)]],
        # over the hole, and down
        ("m:lowered-1.10", "mat", dict(y=CY, z=RZ + 0.10), 0.55), ("m:lowered-1.10", "man", dict(y=CY, z=RZ + 0.23), 0.55),
        *[("m:lowered-0.60", f, dict(x=CX + TOP[f][0], y=CY + TOP[f][1], face="@mat", arms="reach", lean=0.22), 0.4) for f in F],
        ("m:lowered-0.75", "ropes", dict(x=CX, y=CY, z=RZ + 0.12, sz=0.66), 0.04), ("m:lowered-0.25", "ropes", dict(vis=1.0), 0.04),
        ("m:lowered-0.1", "mat", dict(z=0.0), "b6-0.1"), ("m:lowered-0.1", "man", dict(z=0.13), "b6-0.1"), ("m:lowered-0.1", "ropes", dict(z=0.02, sz=RZ + 0.76), "b6-0.1"),
        *[("m:open-0.2", n, dict(head=(-0.40, 0, 0)), 0.4) for n in ("jesus", "t0", "t1", "c0", "c1", "c2", "c3", "c4", "c5")],
        *[("m:open-0.1", n, dict(x=CX + BACK[n][0], y=CY + BACK[n][1]), 0.9) for n in ("c0", "c1", "c2")], *[("m:open+0.5", n, dict(s=0.0), 0.3) for n in ("c3", "c4", "c5")],
        *[(f"m:lowered+{0.6 + 0.1 * i:.1f}", n, dict(face="@man"), 0.4) for i, n in enumerate(("jesus", "t0", "t1", "c0", "c1", "c2"))],
        # "son, your sins are forgiven"
        ("b6", "ropes", dict(vis=0.0), 0.04), ("m:looked-0.1", "jesus", dict(head=(-0.55, 0, 0), face="@f1"), 0.4), ("m:faith", "f0", dict(joy=1.0), 0.3),
        *[("b6", f, dict(lean=0.30, arms="down", joy=0.8), 0.4) for f in F],
        ("m:smiled-0.2", "jesus", dict(joy=1.0, face="@man"), 0.4), ("m:son-0.2", "jesus", dict(head=(0.35, 0, 0), armR="reach"), 0.4),
        *[(f"m:son+{0.1 * i:.1f}", n, dict(head=(0.15, 0, 0)), 0.4) for i, n in enumerate(("c0", "c1", "c2", "t0", "t1"))],
        ("m:forgiven", "man", dict(joy=0.9), 0.5), ("m:forgiven+0.6", "jesus", dict(armR="down"), 0.4),
        # the teachers do not like it
        ("m:frowned-0.3", "t0", dict(sad=0.9, face=-0.7, armL="point"), 0.4), ("m:frowned-0.2", "t1", dict(sad=0.9, arms="hips"), 0.4), ("b8", "t0", dict(armL="down", face="@man"), 0.4),
        # "get up"
        ("m:turned", "jesus", dict(face="@man", joy=0.7), 0.4), ("m:getup-0.25", "jesus", dict(armR="up"), 0.35), ("m:take", "jesus", dict(armR="reach"), 0.4),
        ("b9-0.15", "man", dict(z=0.0, lie=0.0, joy=1.0), 0.8), ("m:stood+0.2", "man", dict(arms="up"), 0.4), ("m:stood+0.3", "jesus", dict(armR="down", head=(0, 0, 0)), 0.4),
        *[(f"m:stood+{0.05 * i:.2f}", n, dict(arms="up", joy=1.0, head=(0, 0, 0)), 0.35) for i, n in enumerate(("c0", "c1", "c2"))],
        *[(f"m:stood+{0.05 * i:.2f}", f, dict(arms="up", joy=1.0, lean=0.05), 0.35) for i, f in enumerate(F)], ("m:stood+0.3", "t0", dict(sad=0.0), 0.5), ("m:stood+0.4", "t1", dict(sad=0.0, arms="down"), 0.5),
        # he rolls up his mat and walks out
        ("m:rolled-0.1", "man", dict(arms="reach", lean=0.4), 0.3), ("m:rolled+0.35", "mat", dict(vis=0.0), 0.04), ("m:rolled+0.35", "roll", dict(vis=1.0), 0.04),
        ("m:rolled+0.35", "man", dict(lean=0.0, arms="shoulder"), 0.4),
        ("b9", "d0", dict(x=CX + 2.05, y=CY + 0.70, face=-0.6, joy=1.0), 0.8), ("b9", "d1", dict(x=CX + 2.70, y=CY + 0.72, face=-0.7, joy=1.0), 0.8), ("b9", "d2", dict(x=CX + 3.30, y=CY + 0.62, face=-0.8, joy=1.0), 0.9),
        ("m:rolled+0.3", "c2", dict(x=CX + 1.12, y=CY + 0.22), 0.5),
        ("m:walked-0.2", "man", dict(x=CX + 1.55, y=CY - 0.62, face=PI2), 1.1), ("m:walked+0.9", "man", dict(x=CX + 2.75, y=CY - 1.05), "b10-0.1"),
        *[("m:walked", n, dict(face="@man"), 0.4) for n in ("jesus", "d0", "d1", "d2")],
        # outside, with his four friends
        *[("b10", f, dict(x=2.15 + x, y=-0.75 + y, z=0.0, face=fa, arms="down", lean=0.0, joy=1.0), 0.04) for f, x, y, fa in
          (("f0", 0.98, 0.16, -0.5), ("f1", -0.98, 0.16, 0.5), ("f2", 0.52, 0.62, -0.2), ("f3", -0.52, 0.62, 0.2))],
        ("b10", "man", dict(x=2.15, y=-0.85, face=0.05, armL="down", armR="shoulder"), 0.04), ("b10", "pip", dict(s=0.62), 0.04), *[("b10", d, dict(s=0.0), 0.04) for d in ("d0", "d1", "d2")],
        *[(f"m:friends+{0.12 * i:.2f}", f, dict(arms="up"), 0.35) for i, f in enumerate(F)], *[(f"m:giveup+{0.5 + 0.1 * i:.2f}", f, dict(arms="down"), 0.5) for i, f in enumerate(F)],
        ("b11+0.5", "pip", dict(look=1.0, face=-0.5), 0.8),
    ],
    shots=[
        ("b1", (CX, CY, 1.28), -90, 5, 7.4, 42, 0.12),
        ("m:own+0.1", "@man", -80, 26, 2.9, 48, 0.06),
        ("m:carried-0.1", (2.1, -0.7, 0.42), -90, 30, 5.2, 42, 0.05),
        ("b4-0.1", (1.50, 0.75, 0.55), -48, 30, 6.0, 42, 0.05),
        ("b5-0.05", (CX, CY, 1.45), -90, 14, 7.2, 42, 0.05),
        ("m:lowered-0.35", (CX, CY, RZ + 0.35), -84, 27, 4.4, 44, 0.05),
        ("b6-0.1", (CX, CY, 1.25), -90, 5, 7.0, 42, 0.07),
        ("m:smiled-0.2", (CX, CY + 0.2, RZ + 0.55), -90, 7, 5.6, 46, 0.05),
        ("b7", "@jesus|man", -56, 12, 3.4, 46, 0.05),
        ("b8", "@t0|t1", -106, 5, 2.9, 50, 0.05),
        ("b9-0.25", "@jesus", -44, 5, 2.7, 50, 0.05),
        ("m:walked-0.3", (CX, CY, 1.22), -90, 5, 7.0, 42, 0.05),
        ("b10", (CX + 1.7, CY - 0.7, 0.66), -76, 10, 5.0, 44, 0.05),
        ("end-5.2", (2.15, -0.6, 0.70), -91, 9, 4.6, 46, 0.05),
        (None, "@pip", -95, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:packed", "b4", "d1", "NO ROOM"), ("m:stood", "b10", "man", "HE CAN WALK!")],
    sfx=[("m:stood", "sparkle.wav", 0.12)],
)

if __name__ == "__main__":
    stage.main(EP)
