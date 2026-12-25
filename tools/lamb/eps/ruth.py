"""Little Lamb Stories EP49: Ruth, who would not leave (Ruth 1 to 4). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(road=("lane",), home=("house",), field=("wheat", "stub"), feast=("canopy",), plain=(), throne=("hall",))
WHO = ("ruth", "naomi", "boaz", "h1", "h2", "david", "n1", "n2", "pip")
THINGS = ("sign", "purse", "stick", "bundle", "big", "e1", "e2", "e3", "e4", "hb1", "hb2", "drop1", "drop2", "wreath", "baby", "crown", "harp", "gleam", "bag")
place = places(SETS, WHO, THINGS)


def field(t, y=1.05):
    return thing(t, "wheat", 0.0, y) + thing(t, "stub", 0.0, -0.45)


def lying(t, n, x, y, rz=0.0, s=1.0):
    """A few ears of grain on the ground."""
    return thing(t, n, x, y, rz, s, 0.03, rx=PI2 - 0.06)


def armful(t, n="ruth", s=0.85):
    return thing(t, "bundle", 0.10, -0.24, 0.0, s, 0.52, hold=n + ".robe", ry=0.45)


HOLD = (-1.02, -0.30)

EP = dict(
    slug="ruth", title="THE GIRL WHO WOULD NOT LEAVE", ref="The Book of Ruth",
    verse=["\u201c\u2026whither thou goest, I will go\u2026", "thy people shall be my people,", "and thy God my God.\u201d"],
    verse_ref="RUTH 1:16 (KJV)",
    vo=dict(
        text=("She had every reason to leave. And nobody would have blamed her.\n"
              "Ruth's husband had died. And her mother-in-law, Naomi, had lost everything too.\n"
              "\"Go home,\" Naomi told her. \"I have nothing left to give you.\"\n"
              "But Ruth held on tight. \"Where you go, I will go. Your people will be my people. And your God will be my God.\"\n"
              "So the two of them walked all the way to Bethlehem. No money. No plan.\n"
              "Ruth went out to the fields, and picked up the grain the workers left behind. All day long, in the hot sun.\n"
              "And somebody noticed. His name was Boaz, and it was his field. He told his workers, \"Drop some extra for her. On purpose.\"\n"
              "That night, she carried home so much grain... Naomi couldn't believe her eyes.\n"
              "Boaz married Ruth. And they had a little boy.\n"
              "And that little boy's grandson... was King David.\n"
              "She thought she was picking up leftovers. But God was building a family of kings.\n"
              "Who would you follow anywhere?"),
        beats=["She had every", "Ruth's husband", "\"Go home", "But Ruth", "So the two", "Ruth went out", "And somebody", "That night", "Boaz married", "And that little", "She thought", "Who would"],
        marks={"leave": "to leave", "blamed": "blamed", "died": "had died", "naomi": "Naomi", "lost": "lost everything", "gohome": "Go home", "nothing": "nothing left", "held": "held on", "where": "Where you", "people": "Your people", "god": "And your God", "walked": "walked", "money": "No money", "plan": "No plan", "fields": "the fields", "picked": "picked up", "allday": "All day", "sun": "hot sun",
               "noticed": "noticed", "boaz": "Boaz", "drop": "Drop some", "purpose": "On purpose", "carried": "carried home", "much": "so much", "believe": "believe", "married": "married", "boy": "a little boy", "grandson": "grandson", "david": "King David", "leftovers": "leftovers", "building": "But God", "kings": "of kings", "follow": "follow"},
        hold=3.6),
    music=dict(sad="b0", resolve="m:held"),
    endcard_at="b11-0.1", card_y=160,
    push=False, hands=False,
    near={("ruth", "naomi"): 0.46},
    mood=[("0", "dusk", 0.04), ("m:where-0.35", "story", 1.4), ("b4-0.10", "firstlight", 0.04), ("b5-0.10", "story", 0.04), ("m:allday-0.10", "firstlight", 0.6), ("b6-0.10", "story", 0.04), ("b7-0.10", "dusk", 0.04), ("b8-0.10", "story", 0.04), ("b10-0.10", "firstlight", 0.04), ("b11-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in ("sign", "purse", "stick", "bundle", "big", "e1", "e2", "e3", "e4", "hb1", "hb2", "drop1", "drop2", "wreath", "baby", "crown", "harp", "gleam", "bag", "wheat", "stub", "canopy", "lane")] + [("ruth", "naomi")],
    set=dict(road=False, hills=8, stones=7, trees=[(-3.7, 2.9, 0.85), (3.8, 3.0, 0.85)], sun=None, clouds=[(1.5, 4.2, 5.0, 0.8), (-1.9, 4.2, 5.6, 0.7)], clear=[(-2.6, 2.6, -2.6, 2.4)], decor=[("mound", dict(at=(-2.0, 3.55), w=2.3, d=0.85, h=0.55)), ("mound", dict(at=(0.1, 3.75), w=2.0, d=0.8, h=0.42)), ("mound", dict(at=(2.1, 3.5), w=2.2, d=0.85, h=0.60))]),
    cast=dict(
        ruth=dict(preset="woman3", robe=(0.72, 0.42, 0.26), cloth=(0.95, 0.86, 0.66), brows=True), naomi=dict(preset="woman1", robe=(0.36, 0.33, 0.44), cloth=(0.70, 0.68, 0.70), brows=True, s=0.0),
        boaz=dict(preset="man1", robe=(0.24, 0.42, 0.34), cloth=(0.93, 0.88, 0.76), sash=(0.82, 0.62, 0.28), brows=True, s=0.0), h1=dict(preset="man2", beard=True, brows=True, s=0.0), h2=dict(preset="man3", s=0.0),
        david=dict(preset="man4", robe=(0.50, 0.20, 0.24), hair=(0.42, 0.20, 0.09), brows=True, sash="gold", s=0.0), n1=dict(preset="woman2", s=0.0), n2=dict(preset="man2", s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        lane=dict(kind="lane", x=0.0, y=0.4, vis=0.0, args=dict(w=1.15, L=7.0)), house=dict(kind="wedhouse", x=-0.30, y=1.05, vis=0.0, args=dict(w=2.4, d=1.35, h=1.62, garland=False)),
        wheat=dict(kind="field", y=1.05, vis=0.0, args=dict(w=3.6, d=1.0, count=430, h=0.62)), stub=dict(kind="field", y=-0.45, vis=0.0, args=dict(w=3.4, d=1.7, count=230, h=0.055)),
        canopy=dict(kind="canopy", x=0.0, y=0.35, vis=0.0, args=dict(w=2.0, d=0.9, h=1.78)), hall=dict(kind="hall", x=0.0, y=-0.55, vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)),
        sign=dict(kind="signpost", vis=0.0, args=dict(text="HOME", size=0.155)), purse=dict(kind="purse", vis=0.0), stick=dict(kind="staff", vis=0.0, args=dict(top=0.55, bottom=-0.55)), bag=dict(kind="sack", vis=0.0),
        bundle=dict(kind="sheaf", vis=0.0, args=dict(h=0.52, count=20)), big=dict(kind="sheaf", vis=0.0, args=dict(h=0.95, count=70)),
        **{f"e{i}": dict(kind="sheaf", vis=0.0, args=dict(h=0.36, count=4)) for i in (1, 2, 3, 4)}, hb1=dict(kind="sheaf", vis=0.0), hb2=dict(kind="sheaf", vis=0.0), drop1=dict(kind="sheaf", vis=0.0, args=dict(h=0.40, count=9)), drop2=dict(kind="sheaf", vis=0.0, args=dict(h=0.40, count=9)),
        wreath=dict(kind="wreath", vis=0.0), baby=dict(kind="baby", vis=0.0), crown=dict(kind="crown", vis=0.0), harp=dict(kind="harp", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=14.0, r=0.42, count=30, size=0.35)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=20.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # every reason to leave
        *place("0", "road", "ruth", "naomi", things=("sign", "stick")), *thing("0", "lane", 0.35, 0.4), *thing("0", "sign", -0.62, 0.15, 0.25, 1.15), *who("0", "ruth", 0.02, -0.55, 0.0, sad=0.6, arms=(-0.1, 0.12)), *who("0", "naomi", 0.55, 0.35, PI, s=0.92, lean=-0.10), *held("0", "stick", "naomi.L", 0.0, -0.02, 0.0), ("0.05", "naomi", dict(y=1.9), 5.4), ("0.4", "ruth", dict(head=(0.05, 0, -0.75)), 0.4), ("m:leave-0.1", "ruth", dict(head=(0.05, 0, 0.75)), 0.4), ("m:blamed-0.6", "ruth", dict(head=(0.10, 0, 0.0)), 0.4), ("m:blamed+0.1", "ruth", dict(face=PI - 0.4, sad=0.4), 0.5),
        # they had lost everything
        *place("b1-0.10", "home", "ruth", "naomi"), *who("b1-0.10", "ruth", 0.42, -0.45, -0.35, sad=1.0, arms="pray", head=(0.25, 0, 0)), *who("b1-0.10", "naomi", -0.42, -0.40, 0.35, sad=1.0, arms=(-0.1, 0.1), head=(0.25, 0, 0)), ("m:naomi-0.2", "ruth", dict(head=(0.12, 0, -0.55)), 0.5), ("m:lost-0.1", "naomi", dict(arms=(-2.35, -0.25), lean=-0.10), 0.5),
        # go home, I have nothing
        *place("b2-0.10", "home", "ruth", "naomi", things=("purse",)), *who("b2-0.10", "naomi", -0.42, -0.45, PI2 - 0.55, sad=0.8, armL=(-1.4, 0.35)), *who("b2-0.10", "ruth", 0.45, -0.45, -PI2 + 0.55, sad=0.8), *held("b2-0.10", "purse", "naomi.R", 0.0, -0.02, -0.06, 0.0), ("m:gohome+0.0", "naomi", dict(armL=(-1.6, 0.75), head=(0, 0, 0.4)), 0.3), ("m:nothing-0.45", "naomi", dict(armL=(-0.95, -0.05), armR=(-0.95, -0.05), head=(0.25, 0, 0)), 0.35), ("m:nothing-0.40", "purse", dict(s=1.1, x=0.0, z=0.02, rx=PI), 0.25), *[(f"m:nothing+{0.0 + 0.14 * i:.2f}", "purse", dict(z=0.06 if i % 2 else -0.04), 0.12) for i in range(6)],
        # but she held on
        *place("b3-0.10", "home", "ruth", "naomi"), *who("b3-0.10", "naomi", -0.40, -0.45, -PI2 + 0.7, sad=0.8, head=(0.2, 0, 0)), *who("b3-0.10", "ruth", 0.55, -0.45, -PI2 + 0.25, sad=0.4, arms=(-0.5, 0.3)), ("m:held-0.45", "ruth", dict(x=0.09, arms=(-1.35, 0.02), head=(0.16, 0.12, 0)), 0.40), ("m:held+0.0", "ruth", dict(eyes=1.0, joy=0.6), 0.2), ("m:held+0.2", "naomi", dict(head=(-0.05, 0, 0.55), sad=0.3), 0.4),
        *place("m:where-0.35", "home", "ruth", "naomi"), *who("m:where-0.35", "ruth", 0.30, -0.48, -PI2 + 0.55, joy=0.6, armR=(-0.9, 0.05), armL=(-0.5, 0.1)), *who("m:where-0.35", "naomi", -0.36, -0.42, PI2 - 0.55, sad=0.6, armL=(-0.9, 0.05)), ("m:where+0.5", "ruth", dict(armR=(-1.5, 0.35), head=(0, 0, -0.1)), 0.35), ("m:people-0.1", "ruth", dict(armR=(-0.9, -0.50)), 0.35), ("m:people+0.6", "naomi", dict(arms=(-1.9, -0.25), sad=0.0, joy=0.7), 0.4),
        *place("m:god-0.30", "home", "ruth"), *who("m:god-0.30", "ruth", 0.0, -0.50, 0.12, joy=0.8, arms="pray", head=(-0.05, 0, 0)), ("m:god+0.4", "ruth", dict(head=(-0.38, 0, 0.1)), 0.5),
        # all the way to Bethlehem
        *place("b4-0.10", "road", "ruth", "naomi", things=("stick", "bag")), *thing("b4-0.10", "lane", 0.0, 0.4), *who("b4-0.10", "naomi", 0.28, 1.55, 0.0, s=0.92), *who("b4-0.10", "ruth", -0.34, 1.50, 0.0, joy=0.5), *held("b4-0.10", "stick", "naomi.R", 0.0, -0.02, 0.0), *held("b4-0.10", "bag", "ruth.robe", 0.0, 0.31, 0.50, 0.6), ("b4-0.05", "naomi", dict(y=-0.55), 5.2), ("b4-0.05", "ruth", dict(y=-0.60), 5.2),
        *place("m:money-0.35", "road", "ruth", "naomi", things=("stick", "bag")), *thing("m:money-0.35", "lane", 0.0, 0.4), *who("m:money-0.35", "naomi", 0.36, -0.45, -0.35), *who("m:money-0.35", "ruth", -0.34, -0.48, 0.30, joy=0.6), *held("m:money-0.35", "stick", "naomi.R", 0.0, -0.02, 0.0), *held("m:money-0.35", "bag", "ruth.robe", 0.0, 0.31, 0.50, 0.6), ("m:money-0.05", "ruth", dict(arms=(-0.7, 0.75), head=(0, 0, 0.35)), 0.25), ("m:plan-0.05", "naomi", dict(armL=(-0.7, 0.75), head=(0, 0, -0.35)), 0.25), ("m:plan+0.10", "ruth", dict(head=(-0.05, 0.12, 0.35), joy=1.0), 0.3),
        # she picks up what is left behind
        *place("b5-0.10", "field", "ruth", "h1", "h2", things=("e1", "e2", "e3", "bundle", "hb1", "hb2")), *field("b5-0.10"), *who("b5-0.10", "h1", -0.20, 0.36, -PI2 + 0.2, arms=(-1.1, -0.15), lean=-0.15), *held("b5-0.10", "hb1", "h1.robe", 0.0, -0.30, 0.52, 0.95), *who("b5-0.10", "h2", 0.62, 0.42, -PI2 + 0.2, arms=(-1.1, -0.15), lean=-0.15), *held("b5-0.10", "hb2", "h2.robe", 0.0, -0.30, 0.52, 0.95), ("b5-0.05", "h1", dict(x=-2.3), 4.6), ("b5-0.05", "h2", dict(x=-1.35), 5.2), *who("b5-0.10", "ruth", 0.62, -0.50, -PI2 + 0.45, armL=(-0.8, -0.2)), *armful("b5-0.10", s=0.55), *lying("b5-0.10", "e1", 0.02, -0.72, 0.6), *lying("b5-0.10", "e2", -0.52, -0.55, -0.5), *lying("b5-0.10", "e3", 0.45, -0.85, 1.6), ("b5+0.3", "ruth", dict(x=0.30), 1.0),
        ("m:picked-0.20", "ruth", dict(kneel=0.8, lean=-0.35, armR=(-0.95, 0.10), head=(0.2, 0, 0)), 0.35), ("m:picked-0.20", "bundle", dict(z=0.19), 0.35), ("m:picked+0.20", "e1", dict(vis=0.0), 0.04), ("m:picked+0.25", "ruth", dict(kneel=0.0, lean=0.0, armR=(-1.0, -0.1), head=(0, 0, 0)), 0.35), ("m:picked+0.25", "bundle", dict(s=0.68, z=0.52), 0.35), ("m:picked+0.8", "ruth", dict(x=-0.18), 0.7), ("m:picked+1.5", "ruth", dict(kneel=0.8, lean=-0.35, armR=(-0.95, 0.10), head=(0.2, 0, 0)), 0.3), ("m:picked+1.5", "bundle", dict(z=0.19), 0.3), ("m:picked+1.8", "e2", dict(vis=0.0), 0.04), ("m:picked+1.85", "ruth", dict(kneel=0.0, lean=0.0, armR=(-1.0, -0.1), head=(0, 0, 0)), 0.3), ("m:picked+1.85", "bundle", dict(s=0.80, z=0.52), 0.3),
        *place("m:allday-0.10", "field", "ruth", things=("bundle",)), *field("m:allday-0.10"), *who("m:allday-0.10", "ruth", 0.0, -0.55, 0.15, armR=(-0.9, -0.2), armL=(-0.3, 0.1), sad=0.3), *armful("m:allday-0.10", s=0.80), ("m:sun-0.5", "ruth", dict(armL=(-2.45, -0.20), head=(-0.10, 0.10, 0), eyes=1.0), 0.4),
        # somebody noticed
        *place("b6-0.10", "field", "boaz", "ruth", things=("bundle",)), *field("b6-0.10"), *who("b6-0.10", "boaz", -0.45, -0.60, PI - 0.7, armR="hips"), *who("b6-0.10", "ruth", 0.65, 0.10, PI2 - 0.4, armR=(-0.9, -0.2)), *armful("b6-0.10", s=0.70), ("m:noticed-0.05", "boaz", dict(head=(-0.05, 0, 0.3), lean=0.05), 0.2),
        *place("m:boaz-0.55", "field", "boaz"), *field("m:boaz-0.55"), *who("m:boaz-0.55", "boaz", 0.0, -0.50, 0.25, joy=0.7, arms="hips"), ("m:boaz+0.7", "boaz", dict(armL=(-1.5, 0.75), head=(0, 0, -0.35)), 0.35),
        *place("m:drop-0.45", "field", "boaz", "h1", things=("hb1",)), *field("m:drop-0.45"), *who("m:drop-0.45", "boaz", -0.40, -0.50, PI2 - 0.45, joy=0.6, armL=(-1.7, -0.30), lean=-0.10), *who("m:drop-0.45", "h1", 0.40, -0.45, -PI2 + 0.55, arms=(-1.1, -0.15), head=(0, 0.14, 0)), *held("m:drop-0.45", "hb1", "h1.robe", 0.0, -0.30, 0.52, 0.95), *nod("m:drop+0.6", "h1", 4, 0.16),
        *place("m:purpose-0.25", "field", "h1", "ruth", things=("hb1", "drop1", "drop2", "bundle")), *field("m:purpose-0.25"), *who("m:purpose-0.25", "h1", -0.15, -0.30, -PI2 + 0.25, arms=(-1.1, -0.15), joy=0.8, head=(-0.15, 0, 0)), *held("m:purpose-0.25", "hb1", "h1.robe", 0.0, -0.30, 0.52, 0.95), ("m:purpose-0.2", "h1", dict(x=-0.75), 1.8), *thing("m:purpose-0.25", "drop1", 0.05, -0.62, 0.4, 0.9, 0.55, rx=0.3), ("m:purpose-0.10", "drop1", dict(z=0.04, rx=PI2 - 0.08), 0.28), *thing("m:purpose+0.35", "drop2", -0.40, -0.72, -0.5, 0.9, 0.55, rx=0.3), ("m:purpose+0.38", "drop2", dict(z=0.04, rx=PI2 - 0.08), 0.28), *who("m:purpose-0.25", "ruth", 0.72, -0.35, -PI2 + 0.45, armR=(-0.9, -0.2), joy=0.5), *armful("m:purpose-0.25", s=0.80), ("m:purpose+0.3", "ruth", dict(head=(0.2, 0, 0.1), armL=(-1.4, 0.5), joy=1.0), 0.3),
        # so much grain
        *place("b7-0.10", "home", "ruth", "naomi", things=("big",)), *who("b7-0.10", "naomi", -0.62, -0.35, PI2 - 0.45), *who("b7-0.10", "ruth", 1.55, -0.50, -PI2 + 0.25, arms=(-0.9, -0.05), lean=0.10, joy=1.0), *held("b7-0.10", "big", "ruth.robe", 0.0, -0.40, 0.28, 1.15), ("m:carried-0.4", "ruth", dict(x=0.45), 1.2), ("m:much+0.1", "naomi", dict(arms=(-1.9, 0.6), lean=0.12, head=(-0.1, 0, 0), joy=1.0), 0.25), *hop("m:much+0.1", "naomi", 1, 0.08, 0.1), ("m:believe-0.2", "naomi", dict(arms=(-2.45, -0.22), lean=0.0), 0.3), *shake("m:believe+0.1", "naomi", 5, 0.2, 0.13),
        # Boaz married Ruth
        *place("b8-0.10", "feast", "ruth", "boaz", "naomi", "n2", things=("wreath",)), *who("b8-0.10", "ruth", 0.34, -0.05, -PI2 + 0.75, joy=1.0, armR=(-0.75, -0.05)), *held("b8-0.10", "wreath", "ruth.robe", 0.0, 0.045, 1.225), *who("b8-0.10", "boaz", -0.34, -0.05, PI2 - 0.75, joy=1.0, armL=(-0.75, -0.05)), *who("b8-0.10", "naomi", -0.98, -0.55, PI - 0.9, arms=(-2.4, 0.4), joy=1.0), *who("b8-0.10", "n2", 0.98, -0.55, PI + 0.9, arms=(-2.4, 0.4)), *hop("b8+0.1", "naomi", 5, 0.09, 0.15), *hop("b8+0.2", "n2", 5, 0.09, 0.15),
        *place("m:boy-0.45", "home", "ruth", "boaz", "naomi", things=("baby",)), *who("m:boy-0.45", "ruth", 0.0, -0.45, 0.0, joy=1.0, arms=HOLD, head=(0.22, 0, 0)), *thing("m:boy-0.45", "baby", 0.0, -0.285, 0.0, 1.30, 0.60, hold="ruth.robe"), *who("m:boy-0.45", "boaz", 0.64, -0.10, -0.55, joy=1.0, head=(0.15, 0, 0)), *who("m:boy-0.45", "naomi", -0.64, -0.10, 0.55, joy=1.0, arms="pray", head=(0.15, 0, 0)),
        # King David
        *place("b9-0.10", "home", "ruth", things=("baby",)), *who("b9-0.10", "ruth", 0.0, -0.45, 0.0, joy=1.0, arms=HOLD, head=(0.22, 0, 0)), *thing("b9-0.10", "baby", 0.0, -0.285, 0.0, 1.30, 0.60, hold="ruth.robe"), *[(f"b9+{0.2 + 0.4 * i:.2f}", "baby", dict(rz=0.25 if i % 2 else -0.25), 0.35) for i in range(4)],
        *place("m:david-0.55", "throne", "david", things=("crown", "harp", "gleam")), *who("m:david-0.55", "david", 0.0, -0.40, 0.0, proud=0.6, joy=0.7, arms=(-0.7, 0.35)), *thing("m:david-0.55", "crown", 0.0, 0.045, 0.0, 1.0, 1.9, hold="david.robe"), ("m:david-0.15", "crown", dict(z=1.235), 0.35), *thing("m:david-0.55", "gleam", 0.0, 0.2, 0.0, 0.9, 0.9), ("m:david+0.25", "david", dict(arms=(-1.6, 0.8), head=(-0.05, 0, 0)), 0.35),
        # leftovers, and a family of kings
        *place("b10-0.10", "field", "ruth", things=("bundle", "e1")), *field("b10-0.10"), *who("b10-0.10", "ruth", 0.32, -0.45, -PI2 + 0.55, armL=(-0.8, -0.2)), *armful("b10-0.10", s=0.75), *lying("b10-0.10", "e1", -0.10, -0.72, 0.6), ("m:leftovers-0.5", "ruth", dict(kneel=0.8, lean=-0.32, armR=(-0.95, 0.10), head=(0.2, 0, 0)), 0.4), ("m:leftovers-0.5", "bundle", dict(z=0.19), 0.4),
        *place("m:building-0.15", "field", "ruth", things=("bundle", "crown", "gleam")), *field("m:building-0.15"), *who("m:building-0.15", "ruth", 0.42, -0.45, -PI2 + 0.55, kneel=0.8, armR=(-1.25, 0.05), head=(0.0, 0, 0)), *thing("m:building-0.15", "bundle", 0.80, -0.35, 0.3, 0.8, 0.0), *thing("m:building-0.15", "crown", -0.28, -0.62, 0.0, 0.05, 0.05), *thing("m:building-0.15", "gleam", -0.28, -0.60, 0.0, 0.1, 0.35, lit=0.2), ("m:building+0.2", "crown", dict(z=0.62, s=1.25), 0.9), ("m:building+0.2", "gleam", dict(z=0.62, s=0.8, lit=1.0), 0.9), ("m:building+0.4", "crown", dict(rz=1.6), 2.6), ("m:building+0.5", "ruth", dict(arms=(-1.6, 0.4), joy=1.0, head=(-0.08, 0, 0)), 0.4),
        # who would you follow?
        *place("b11-0.10", "road", "ruth", "naomi", "pip", things=("stick",)), *thing("b11-0.10", "lane", 0.0, 0.4), *who("b11-0.10", "naomi", 0.36, 0.05, -0.10, joy=0.8), *who("b11-0.10", "ruth", -0.34, 0.02, 0.10, joy=1.0, armL=(-0.4, 0.3)), *held("b11-0.10", "stick", "naomi.R", 0.0, -0.02, 0.0), *pip("b11-0.10", 1.25, -0.80, -PI2 + 0.3), ("b11+0.2", "pip", dict(x=0.05, y=-0.85), 1.1), ("m:follow+0.2", "pip", dict(face=0.1, look=0.4), 0.4),
    ],
    shots=[
        ("b1-0.10", (0.05, 0.0, 0.78), -90, 6, 4.4, 45, 0.10),
        ("b2-0.10", (0.0, -0.3, 0.80), -90, 4, 3.9, 45, 0.10),
        ("b3-0.10", (0.02, -0.3, 0.78), -90, 4, 3.8, 45, 0.08),
        ("m:where-0.35", (-0.12, -0.4, 0.80), -90, 4, 3.6, 46, 0.12),
        ("m:god-0.30", (0.0, -0.4, 0.82), -90, 3, 3.5, 46, 0.10),
        ("b4-0.10", (0.0, -0.5, 0.90), -90, 2, 2.8, 47, 0.10),
        ("m:money-0.35", (0.0, 0.0, 0.70), -90, 7, 5.4, 45, 0.04),
        ("b5-0.10", (0.0, -0.4, 0.80), -90, 4, 3.8, 45, 0.08),
        ("m:allday-0.10", (0.0, -0.2, 0.58), -90, 8, 4.5, 45, 0.06),
        ("b6-0.10", (0.0, -0.4, 0.84), -90, 3, 3.3, 46, 0.08),
        ("m:boaz-0.55", (0.05, -0.2, 0.76), -90, 5, 4.5, 45, 0.06),
        ("m:drop-0.45", (0.0, -0.4, 0.86), -90, 3, 3.3, 46, 0.08),
        ("m:purpose-0.25", (0.0, -0.4, 0.78), -90, 5, 3.9, 45, 0.06),
        ("b7-0.10", (0.05, -0.4, 0.62), -90, 7, 4.3, 45, 0.06),
        ("b8-0.10", (0.0, -0.3, 0.78), -90, 5, 4.4, 45, 0.08),
        ("m:boy-0.45", (0.0, -0.1, 0.84), -90, 5, 5.0, 45, 0.08),
        ("b9-0.10", (0.0, -0.3, 0.78), -90, 4, 4.0, 45, 0.08),
        ("m:david-0.55", (0.0, -0.5, 0.80), -90, 4, 2.6, 47, 0.12),
        ("b10-0.10", (0.0, -0.4, 0.84), -90, 2, 3.6, 46, 0.10),
        ("m:building-0.15", (0.0, -0.4, 0.58), -90, 7, 4.0, 45, 0.08),
        ("b11-0.10", (0.04, -0.4, 0.56), -90, 6, 3.7, 46, 0.10),
        (None, (0.05, -0.1, 0.62), -90, 8, 5.0, 45, 0.10),
    ],
    sfx=[("m:nothing-0.1", "squeak.wav", 0.05), ("m:held-0.05", "boing.wav", 0.05), ("m:where-0.3", "sparkle.wav", 0.07), ("b4+0.0", "crowd_walk.wav", 0.05), ("m:purpose+0.12", "puff.wav", 0.08), ("m:purpose+0.60", "puff.wav", 0.08), ("m:carried-0.3", "stomp.wav", 0.08), ("m:much+0.1", "boing.wav", 0.07), ("b8+0.0", "crowd_shout.wav", 0.05), ("m:david+0.15", "clink.wav", 0.10), ("m:david+0.2", "sparkle.wav", 0.12), ("m:building+0.2", "sparkle.wav", 0.12)],
)

if __name__ == "__main__":
    stage.main(EP)
