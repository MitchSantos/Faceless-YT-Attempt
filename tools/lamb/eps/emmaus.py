"""Little Lamb Stories EP60: miles with a stranger (Luke 24:13-35). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(road=("lane", "wallL", "olvA", "olvB"), gate=("house", "olvA"), room=("inn",), out=())
WHO = ("cle", "fri", "strg", "jesus", "p1", "p2", "p3", "p4", "elder", "pip")
THINGS = ("table", "loaf", "hl", "hr", "st1", "st2", "st3", "gleam", "torch", "ark", "bow", "bushb", "tab", "lampn", "calv", "sunb", "starsk")
place = places(SETS, WHO, THINGS)
TY = -0.40                                   # the table at home
SEAT = dict(kneel=0.60, z=0.10)


def road(t):
    return thing(t, "lane", 0.0, 1.2) + thing(t, "wallL", -1.55, 1.4) + thing(t, "olvA", 1.65, 1.7, 0.0, 1.15) + thing(t, "olvB", -1.95, 3.0, 0.5, 1.2)


def walk(t, n, x, y0, y1, d, dx=0.0, **ch):
    """Towards us along the road, a step every quarter of a second."""
    k = int(d / 0.26)
    return who(t, n, x, y0, 0.0, **ch) + [(f"{t}+0.05", n, dict(y=y1, x=x + dx), d)] + [(f"{t}+{0.06 + 0.26 * i:.2f}", n, dict(z=0.045 if i % 2 == 0 else 0.0), 0.25) for i in range(k)]


def table(t, *up):
    q = thing(t, "table", 0.0, TY, 0.0, 1.0) + thing(t, "st1", 0.0, TY + 0.50) + thing(t, "st2", -0.72, TY + 0.44) + thing(t, "st3", 0.72, TY + 0.44)
    return q


def guests(t, **ch):
    return who(t, "cle", -0.70, TY + 0.42, 0.55, **{**SEAT, "arms": (-0.9, 0.05), **ch}) + who(t, "fri", 0.70, TY + 0.42, -0.55, **{**SEAT, "arms": (-0.9, 0.05), **ch})


EP = dict(
    slug="emmaus", title="MILES WITH A STRANGER", ref="Luke 24",
    verse=["\u201c\u2026Did not our heart burn", "within us, while he talked", "with us by the way\u2026\u201d"],
    verse_ref="LUKE 24:32 (KJV)",
    vo=dict(
        text=("They walked for miles next to Jesus. And they had no idea it was him.\n"
              "It was the Sunday after the cross. Two friends were going home. And they were so sad.\n"
              "A stranger caught up with them. \"What are you two talking about?\"\n"
              "They stopped. \"Are you the only one who hasn't heard? They took Jesus from us. And we had hoped... he was the one.\"\n"
              "So the stranger told them the whole story, from the very beginning. And the miles flew by.\n"
              "When they got home, he kept on walking. And they said, \"Stay with us. It's almost dark.\"\n"
              "So he sat down at their table. He took the bread. He thanked God. He broke it... and they knew!\n"
              "And his seat was empty.\n"
              "It was night. They were tired. And they got up, and went all the way back, to tell everybody. \"He's alive!\"\n"
              "So who's been walking next to you... and you didn't notice?"),
        beats=["They walked for miles", "It was the Sunday", "A stranger caught up", "They stopped. \"Are you", "So the stranger told", "When they got home,", "So he sat down", "And his seat was", "It was night. They", "So who's been walking"],
        marks={"had": "And they had", "two": "Two friends", "sad": "And they were", "what": "What are", "only": "Are you the", "took": "They took", "hoped": "And we had", "one": "he was the", "whole": "the whole", "begin": "from the very", "miles": "And the miles", "kept": "he kept", "stay": "Stay with", "dark": "It's almost", "bread": "He took", "thanked": "He thanked", "broke": "He broke", "knew": "and they knew", "tired": "They were tired", "up": "And they got", "tell": "to tell", "alive": "He's alive", "notice": "and you didn't"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:knew"),
    endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("b1-0.10", "dusk", 0.04), ("m:two-0.12", "dusk", 0.04), ("b2-0.10", "story", 0.04), ("m:hoped-0.12", "dusk", 0.04), ("b4-0.10", "story", 0.04), ("m:miles-0.12", "story", 0.04), ("m:miles+0.1", "dusk", 1.6), ("b5-0.10", "dusk", 0.04), ("b6-0.10", "story", 0.04), ("b8-0.10", "night", 0.04), ("m:alive-0.12", "story", 0.04), ("b9-0.10", "morning", 0.04)],
    tags=[("m:had+0.1", "b1-0.15", "strg", "JESUS", 64)],
    clip_ok=[(n, "*") for n in THINGS + ("lane", "wallL", "olvA", "olvB", "house", "inn")],
    set=dict(road=False, hills=8, stones=8, trees=[(-3.6, 2.6, 0.9), (3.6, 2.7, 0.9)], sun=None, clouds=[(-1.8, 4.2, 4.8, 0.8), (1.6, 4.2, 5.4, 0.7)], clear=[(-2.6, 2.6, -3.0, 3.4)]),
    cast=dict(
        cle=dict(preset="man2", robe=(0.34, 0.46, 0.56), cloth=(0.88, 0.80, 0.64), beard=True, brows=True, s=0.0), fri=dict(preset="man4", robe=(0.62, 0.42, 0.26), brows=True, s=0.0),
        strg=dict(preset="jesus", cloth=(0.62, 0.50, 0.38), s=0.0), jesus=dict(preset="jesus", s=0.0), p1=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), p2=dict(preset="man4", robe=(0.44, 0.52, 0.40), beard=False, s=0.0), p3=dict(preset="woman3", brows=True, s=0.0), p4=dict(preset="man1", s=0.0),
        elder=dict(preset="elder", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        lane=dict(kind="lane", vis=0.0, args=dict(w=1.9)), wallL=dict(kind="lowwall", vis=0.0), olvA=dict(kind="olive", vis=0.0), olvB=dict(kind="olive", vis=0.0), house=dict(kind="house", vis=0.0), inn=dict(kind="openhouse", x=0.0, y=0.70, vis=0.0, args=dict(w=3.1, d=2.2, h=1.80, hole=False)),
        table=dict(kind="feast", vis=0.0, args=dict(L=1.55, h=0.46, w=0.50)), loaf=dict(kind="loaf", vis=0.0), hl=dict(kind="halfloaf", vis=0.0, args=dict(side=-1)), hr=dict(kind="halfloaf", vis=0.0, args=dict(side=1)), **{f"st{i}": dict(kind="stool", vis=0.0) for i in (1, 2, 3)},
        gleam=dict(kind="glow", vis=0.0, args=dict(power=12.0, r=0.6, count=46, size=0.4)), torch=dict(kind="torch", vis=0.0), ark=dict(kind="ark", vis=0.0), bow=dict(kind="rainbow", vis=0.0), bushb=dict(kind="burnbush", vis=0.0), tab=dict(kind="tablet", vis=0.0), lampn=dict(kind="oillamp", vis=0.0), calv=dict(kind="cross", vis=0.0), sunb=dict(kind="sunball", vis=0.0, args=dict(r=0.30)), starsk=dict(kind="stars", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=13.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # miles, next to Jesus
        *place("0", "road", "cle", "fri", "strg"), *road("0"), *walk("0", "strg", 0.0, 1.15, 0.05, 6.2, joy=0.5), *walk("0", "cle", -0.68, 1.0, 0.10, 6.2, sad=0.3), *walk("0", "fri", 0.68, 1.05, 0.15, 6.2, sad=0.3), ("0.4", "strg", dict(armL=(-1.2, 0.45), head=(0, 0, 0.35)), 0.4), ("1.5", "strg", dict(armR=(-1.2, 0.45), armL=(-0.4, 0.2), head=(0, 0, -0.35)), 0.4),
        ("m:had+0.2", "cle", dict(head=(0, 0, 0.7)), 0.35), ("m:had+0.9", "cle", dict(head=(0, 0.1, 0.0), armR=(-2.1, -0.45)), 0.35), ("m:had+1.0", "fri", dict(armR=(-1.0, 0.7), armL=(-1.0, 0.7)), 0.3), ("m:had+0.5", "strg", dict(head=(0, 0, 0), joy=1.0, armR=(-0.3, 0.2)), 0.4),
        # the Sunday after the cross
        *place("b1-0.10", "out", things=("calv",)), *thing("b1-0.10", "calv", 0.0, 1.3, 0.0, 1.0),
        *place("m:two-0.12", "road", "cle", "fri"), *road("m:two-0.12"), *walk("m:two-0.12", "cle", -0.40, 0.75, -0.10, 4.6, sad=1.0, head=(0.35, 0, 0), lean=-0.10), *walk("m:two-0.12", "fri", 0.40, 0.85, 0.0, 4.6, sad=1.0, head=(0.30, 0, 0), lean=-0.10), ("m:sad+0.4", "fri", dict(armR=(-1.95, -0.50)), 0.4),
        # a stranger
        *place("b2-0.10", "road", "cle", "fri", "strg"), *road("b2-0.10"), *walk("b2-0.10", "cle", -0.74, 0.10, -0.20, 2.4, sad=0.8), *walk("b2-0.10", "fri", 0.74, 0.15, -0.15, 2.4, sad=0.8), *walk("b2-0.10", "strg", 0.0, 1.7, 0.0, 2.2, joy=0.4), ("m:what-0.1", "strg", dict(armL=(-1.1, 0.55), armR=(-1.1, 0.55)), 0.3), ("m:what+0.2", "cle", dict(face=0.55, head=(0, 0, 0.4)), 0.35), ("m:what+0.3", "fri", dict(face=-0.55, head=(0, 0, -0.4)), 0.35),
        # they stopped
        *place("b3-0.10", "road", "cle", "strg"), *road("b3-0.10"), *who("b3-0.10", "cle", -0.44, -0.30, PI2 - 0.60, sad=0.7), *who("b3-0.10", "strg", 0.44, -0.30, -PI2 + 0.60), ("m:only-0.1", "cle", dict(arms=(-1.2, 0.60), head=(0, 0.10, 0)), 0.25), ("m:only+0.8", "cle", dict(head=(0.05, -0.08, 0)), 0.3),
        ("m:took-0.1", "cle", dict(arms=(-0.4, 0.15), sad=1.0, head=(0.25, 0, 0)), 0.4), ("m:took+0.2", "strg", dict(head=(0.12, 0.08, 0)), 0.4),
        *place("m:hoped-0.12", "road", "fri"), *road("m:hoped-0.12"), *who("m:hoped-0.12", "fri", 0.0, -0.45, 0.0, sad=1.0, arms=(-1.05, -0.35), head=(0.05, 0, 0)), ("m:one-0.2", "fri", dict(head=(0.38, 0, 0), eyes=0.6), 0.7),
        # the whole story
        *place("b4-0.10", "road", "strg", "cle", "fri", things=("sunb",)), *road("b4-0.10"), *thing("b4-0.10", "sunb", vis=0.0, x=0.0, y=0.0), *walk("b4-0.10", "strg", 0.0, 0.10, -0.25, 2.2, joy=0.7, arms=(-1.3, 0.75)), *walk("b4-0.10", "cle", -0.76, 0.15, -0.20, 2.2, head=(0, 0, 0.45)), *walk("b4-0.10", "fri", 0.76, 0.20, -0.15, 2.2, head=(0, 0, -0.45)),
        *place("m:whole-0.12", "out", things=("ark", "bow")), *thing("m:whole-0.12", "ark", 0.0, 0.40, 0.0, 1.0), *thing("m:whole-0.12", "bow", 0.0, 1.6, 0.0, 1.0),
        *place("m:begin-0.12", "out", things=("bushb", "tab")), *thing("m:begin-0.12", "bushb", 0.0, 0.25, 0.0, 1.25), *thing("m:begin-0.12", "tab", vis=0.0, x=0.0, y=0.0),
        *place("m:miles-0.12", "road", "strg", "cle", "fri"), *road("m:miles-0.12"), *walk("m:miles-0.12", "strg", 0.0, 2.7, -0.05, 2.3, joy=0.7, arms=(-1.2, 0.6)), *walk("m:miles-0.12", "cle", -0.72, 2.5, -0.20, 2.3, joy=0.6, head=(0, 0, 0.4)), *walk("m:miles-0.12", "fri", 0.72, 2.6, -0.15, 2.3, joy=0.6, head=(0, 0, -0.4)),
        # stay with us
        *place("b5-0.10", "gate", "cle", "fri", "strg"), *thing("b5-0.10", "house", -0.95, 1.25, 0.12, 1.25), *thing("b5-0.10", "olvA", 1.65, 2.0, 0.0, 1.15), *who("b5-0.10", "cle", -0.72, 0.0, PI2 - 0.45, joy=0.3), *who("b5-0.10", "fri", -0.15, 0.42, PI2 - 0.55, joy=0.3), *who("b5-0.10", "strg", 0.05, -0.38, PI2 - 0.25), ("m:kept-0.1", "strg", dict(x=0.78), 2.2), *[(f"m:kept+{-0.05 + 0.26 * i:.2f}", "strg", dict(z=0.045 if i % 2 == 0 else 0.0), 0.25) for i in range(8)], ("m:kept+0.5", "cle", dict(armL=(-1.6, 0.25), sad=0.4), 0.3),
        *place("m:stay-0.12", "gate", "cle", "fri", "strg"), *thing("m:stay-0.12", "house", -0.95, 1.45, 0.12, 1.25), *thing("m:stay-0.12", "olvA", 1.55, 2.0, 0.0, 1.15), *who("m:stay-0.12", "strg", 0.54, -0.30, -PI2 + 0.70, joy=0.3), *who("m:stay-0.12", "cle", -0.28, -0.35, PI2 - 0.70, joy=0.4, arms=(-1.25, -0.20)), *who("m:stay-0.12", "fri", -0.78, 0.25, PI2 - 0.6, joy=0.4, armL=(-1.2, 0.5)), *hop("m:stay+0.1", "cle", 2, 0.05, 0.14), ("m:dark-0.1", "cle", dict(armR=(-2.3, 0.55), head=(-0.1, 0, 0)), 0.3), ("m:dark+0.6", "strg", dict(joy=0.9, head=(0.06, 0.08, 0)), 0.4),
        # the bread
        *place("b6-0.10", "room", "cle", "fri", "strg", things=("table", "loaf", "st1", "st2", "st3")), *table("b6-0.10"), *guests("b6-0.10", joy=0.4), *who("b6-0.10", "strg", 0.0, TY + 0.48, 0.0, joy=0.5, arms=(-0.9, 0.05)), ("b6+0.1", "strg", dict(**SEAT), 0.7), *thing("b6-0.10", "loaf", 0.0, TY - 0.05, 0.0, 1.5, 0.50),
        *place("m:bread-0.12", "room", "strg", things=("table", "hl", "hr", "st1")), *table("m:bread-0.12"), *thing("m:bread-0.12", "st2", vis=0.0, x=0.0, y=0.0), *thing("m:bread-0.12", "st3", vis=0.0, x=0.0, y=0.0), *who("m:bread-0.12", "strg", 0.0, TY + 0.48, 0.0, joy=0.4, head=(0.15, 0, 0), **{**SEAT, "arms": (-1.20, -0.24)}), *held("m:bread-0.12", "hl", "strg.L", 0.030, -0.05, 0.03, 1.25), *held("m:bread-0.12", "hr", "strg.R", -0.030, -0.05, 0.03, 1.25),
        ("m:thanked-0.1", "strg", dict(arms=(-1.60, -0.24), head=(-0.35, 0, 0), eyes=1.0), 0.5), ("m:broke-0.15", "strg", dict(arms=(-1.35, -0.24), head=(0.10, 0, 0), eyes=0.0), 0.35), ("m:broke+0.25", "strg", dict(arms=(-1.35, 0.20)), 0.20), ("m:broke+0.25", "hl", dict(rz=-0.95), 0.20), ("m:broke+0.25", "hr", dict(rz=0.95), 0.20),
        *place("m:knew-0.12", "room", "cle", "fri", "jesus", things=("table", "hl", "hr", "st1", "st2", "st3", "gleam")), *table("m:knew-0.12"), *guests("m:knew-0.12"), *who("m:knew-0.12", "jesus", 0.0, TY + 0.48, 0.0, joy=1.0, **{**SEAT, "arms": (-1.35, 0.35)}), *held("m:knew-0.12", "hl", "jesus.L", 0.0, -0.04, 0.03, 1.25, rz=-0.95), *held("m:knew-0.12", "hr", "jesus.R", 0.0, -0.04, 0.03, 1.25, rz=0.95), *thing("m:knew-0.12", "gleam", 0.0, 0.15, 0.0, 1.0, 1.15, lit=0.9), ("m:knew+0.02", "cle", dict(kneel=0.15, arms=(-2.3, 0.45), joy=1.0, z=0.0), 0.18), ("m:knew+0.08", "fri", dict(kneel=0.15, arms=(-2.3, 0.45), joy=1.0, z=0.0), 0.18),
        # empty
        *place("b7-0.10", "room", "cle", "fri", things=("table", "hl", "hr", "st1", "st2", "st3")), *table("b7-0.10"), *guests("b7-0.10", head=(0, 0, 0.3), kneel=0.15, z=0.0), *thing("b7-0.10", "hl", -0.16, TY - 0.05, -0.95, 1.25, 0.55), *thing("b7-0.10", "hr", 0.16, TY - 0.05, 0.95, 1.25, 0.55), ("b7+0.5", "cle", dict(head=(0, 0, 0.75)), 0.3), ("b7+0.55", "fri", dict(head=(0, 0, -0.75)), 0.3), ("b7+1.1", "cle", dict(arms=(-1.9, -0.50)), 0.3),
        # back they go
        *place("b8-0.10", "room", "cle", "fri", things=("table", "hl", "hr", "st1", "st2", "st3", "lampn")), *table("b8-0.10"), *guests("b8-0.10", lean=-0.10), *thing("b8-0.10", "hl", -0.16, TY - 0.05, -0.95, 1.25, 0.55), *thing("b8-0.10", "hr", 0.16, TY - 0.05, 0.95, 1.25, 0.55), *thing("b8-0.10", "lampn", 0.0, TY + 0.06, 0.0, 1.4, 0.52), ("m:tired-0.1", "cle", dict(head=(0.35, 0, 0), eyes=0.8), 0.5), ("m:tired+0.2", "fri", dict(head=(-0.35, 0, 0), eyes=1.0, armR=(-2.0, -0.4)), 0.4), ("m:up-0.35", "cle", dict(head=(0, 0, 0.7), eyes=0.0, joy=0.8), 0.2), ("m:up-0.30", "fri", dict(head=(0, 0, -0.7), eyes=0.0, joy=0.8, armR=(-0.9, 0.05)), 0.2), ("m:up+0.05", "cle", dict(kneel=0.0, z=0.0, lean=0.0), 0.2), ("m:up+0.10", "fri", dict(kneel=0.0, z=0.0, lean=0.0), 0.2),
        *place("m:up+0.55", "road", "cle", "fri", things=("torch", "starsk")), *road("m:up+0.55"), *thing("m:up+0.55", "starsk", 0.0, 4.3), *walk("m:up+0.55", "cle", -0.38, 2.2, -0.30, 2.9, joy=1.0, armR=(-0.8, 0.2), armL=(-2.2, 0.3), lean=-0.14), *walk("m:up+0.55", "fri", 0.42, 2.4, -0.15, 2.9, joy=1.0, arms=(-0.8, 0.35), lean=-0.14), *held("m:up+0.55", "torch", "cle.L", 0.0, 0.0, 0.05, 1.0),
        *place("m:alive-0.12", "room", "cle", "fri", "p1", "p2", "p3", "p4", things=("gleam",)), *who("m:alive-0.12", "cle", -0.41, -0.35, 0.15, joy=1.0, arms=(-2.45, 0.40)), *who("m:alive-0.12", "fri", 0.43, -0.35, -0.15, joy=1.0, arms=(-2.45, 0.40)), *who("m:alive-0.12", "p1", -0.98, 0.25, 0.5, arms=(-1.9, -0.45)), *who("m:alive-0.12", "p2", 0.98, 0.25, -0.5, joy=0.9), *who("m:alive-0.12", "p3", -0.34, 0.70, 0.1, joy=0.9, arms=(-1.1, -0.35)), *who("m:alive-0.12", "p4", 0.34, 0.70, -0.1, joy=0.9), *thing("m:alive-0.12", "gleam", 0.0, 0.0, 0.0, 1.4, 1.4, lit=0.6), *hop("m:alive-0.05", "cle", 5, 0.10, 0.14), *hop("m:alive+0.05", "fri", 5, 0.10, 0.14),
        # next to you
        *place("b9-0.10", "road", "strg", "pip"), *road("b9-0.10"), ("b9-0.10", "olvB", dict(x=1.30), 0.04), ("b9-0.10", "olvA", dict(vis=0.0), 0.04), *walk("b9-0.10", "strg", -0.42, 0.45, -0.05, 3.2, joy=0.6), *pip("b9-0.10", 0.38, 0.10, 0.0, s=0.66), ("b9-0.05", "pip", dict(y=-0.40), 3.2), *[(f"b9+{0.0 + 0.24 * i:.2f}", "pip", dict(z=0.035 if i % 2 == 0 else 0.0), 0.23) for i in range(12)], ("m:notice+0.3", "pip", dict(face=-0.75, look=-0.5), 0.35), ("m:notice+0.5", "strg", dict(head=(0.15, 0, 0.5), joy=1.0), 0.4), *hop("m:notice+0.75", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.2, 0.86), -90, 5, 4.8, 45, 0.10),
        ("m:two-0.12", (0.0, 0.8, 1.00), -90, 4, 5.4, 45, 0.18),
        ("b2-0.10", (0.0, 0.1, 0.84), -90, 5, 3.9, 45, 0.10),
        ("b3-0.10", (0.0, 0.1, 0.86), -90, 5, 4.5, 45, 0.10),
        ("m:hoped-0.12", (0.0, -0.3, 0.88), -90, 4, 3.5, 45, 0.12),
        ("b4-0.10", (0.0, -0.4, 0.96), -90, 3, 2.7, 46, 0.12),
        ("m:whole-0.12", (0.0, 0.0, 0.86), -90, 5, 4.6, 45, 0.08),
        ("m:begin-0.12", (0.0, 0.4, 0.86), -90, 6, 5.0, 45, 0.10),
        ("m:miles-0.12", (0.0, 0.2, 0.70), -90, 6, 3.9, 45, 0.10),
        ("b5-0.10", (0.0, 0.4, 0.88), -90, 5, 5.0, 45, 0.08),
        ("m:stay-0.12", (0.0, 0.1, 0.86), -90, 5, 4.8, 45, 0.08),
        ("b6-0.10", (0.0, -0.2, 0.88), -90, 4, 4.1, 45, 0.10),
        ("m:bread-0.12", (0.0, -0.1, 0.80), -90, 7, 4.5, 45, 0.12),
        ("m:knew-0.12", (0.0, -0.3, 0.90), -90, 5, 2.9, 46, 0.14),
        ("b7-0.10", (0.0, -0.1, 0.80), -90, 6, 4.4, 45, 0.08),
        ("b8-0.10", (0.0, -0.1, 0.76), -90, 8, 4.4, 45, 0.18),
        ("m:up+0.55", (0.0, -0.1, 0.80), -90, 6, 4.3, 45, 0.08),
        ("m:alive-0.12", (0.0, 0.2, 0.86), -90, 5, 4.7, 45, 0.08),
        ("b9-0.10", (0.0, -0.1, 0.94), -90, 3, 4.1, 45, 0.10),
        (None, (0.0, -0.1, 0.98), -90, 6, 4.0, 45, 0.08),
    ],
    sfx=[("b2+0.9", "clonk.wav", 0.04), ("m:broke+0.23", "clonk.wav", 0.07), ("m:knew-0.02", "sparkle.wav", 0.14), ("m:up+0.05", "stomp.wav", 0.06), ("m:alive-0.05", "ding.wav", 0.09)],
)

if __name__ == "__main__":
    stage.main(EP)
