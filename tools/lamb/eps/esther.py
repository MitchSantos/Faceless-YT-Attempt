"""Little Lamb Stories EP50: Esther walks through the door (Esther 2 to 8). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(door=("doors",), hall=("hall", "throne"), room=("hall",), feast=("hall", "table"), street=("house",), open=())
WHO = ("esther", "king", "haman", "mord", "g1", "g2", "f1", "f2", "f3", "f4", "pip")
THINGS = ("circ", "crown", "spL", "spR", "scepter", "decree", "letter", "loaf", "stool", "lampa", "gleam", "cup1", "cup2", "burst")
place = places(SETS, WHO, THINGS)
CZ = 1.185                                   # how high her crown sits
KY = 0.88                                    # the throne


def doors(t, u=0.0, y=0.75):
    return thing(t, "doors", 0.0, y, 0.0, 1.0, 0.0, look=u)


def beyond(t, folk=True):
    """The hall and the throne, small, seen through the open doors."""
    return thing(t, "hall", 0.0, 2.27, 0.0, 0.60, 0.0, sz=1.65, vis=1.0) + thing(t, "throne", 0.0, 3.05, 0.0, 0.8, 0.0, vis=1.0)


def back(t):
    return thing(t, "hall", 0.0, -0.55, 0.0, 1.0, 0.0, sz=1.0) + thing(t, "throne", 0.0, KY)


def queen(t, x, y, face, k=0.0, **ch):
    return who(t, "esther", x, y, face, kneel=k, **ch) + thing(t, "circ", 0.0, 0.03, 0.0, 1.0, CZ - 0.433 * k, hold="esther.robe")


def king(t, **ch):
    return who(t, "king", 0.0, KY + 0.05, 0.0, **dict(dict(kneel=0.62, z=0.18, arms=(-0.75, 0.22)), **ch)) + thing(t, "crown", 0.0, 0.05, 0.0, 1.0, 1.235 - 0.433 * 0.62, hold="king.robe")


def machinery(st, t):
    if st.state["doors"]["vis"] >= 0.5:
        st.P.palacedoor_pose(st.A["doors"]["root"], st.state["doors"]["look"])


EP = dict(
    slug="esther", title="THE QUEEN AND THE DOOR", ref="The Book of Esther",
    verse=["\u201c\u2026who knoweth whether thou art", "come to the kingdom", "for such a time as this?\u201d"],
    verse_ref="ESTHER 4:14 (KJV)",
    vo=dict(
        text=("If she walked through that door, she could die.\n"
              "Nobody came to the king without being called. Not even the queen.\n"
              "But Queen Esther had a secret. She was Jewish. And a man named Haman had tricked the king into making a law... to destroy all her people.\n"
              "Then her cousin Mordecai sent her a message. \"Maybe you became queen for a time just like this.\"\n"
              "Esther was scared. For three days, she didn't eat. And then she said, \"I will go to the king. And if I perish... I perish.\"\n"
              "She put on her royal robes. And she walked in.\n"
              "The whole room held its breath. And the king... held out his golden scepter. She was safe!\n"
              "\"What do you want, Queen Esther? You can have half of my kingdom!\"\n"
              "And at dinner, she told him everything. \"Please... save my people.\"\n"
              "And her people were saved.\n"
              "All because one woman was afraid... and went in anyway.\n"
              "What door are you scared to walk through?"),
        beats=["If she", "Nobody came", "But Queen", "Then her cousin", "Esther was scared", "She put on", "The whole room", "\"What do you", "And at dinner", "And her people", "All because", "What door"],
        marks={"die": "could die", "called": "being called", "queen": "Not even", "secret": "a secret", "jewish": "She was Jewish", "haman": "And a man", "law": "a law", "destroy": "to destroy", "mord": "Mordecai", "maybe": "Maybe", "time": "a time", "three": "three days", "eat": "eat.", "said": "And then she", "go": "I will go", "perish": "And if I", "robes": "royal robes", "walked": "And she walked", "breath": "its breath", "heldout": "held out", "scepter": "scepter", "safe": "She was safe",
               "want": "do you want", "half": "half of", "told": "told him", "please": "Please", "save": "save my", "saved": "were saved", "afraid": "was afraid", "went": "and went", "door": "What door", "through": "walk through?"},
        hold=3.6),
    music=dict(sad="0", resolve="m:heldout"),
    endcard_at="b11-0.1",
    push=False, hands=False,
    mood=[("0", "dusk", 0.04), ("m:secret-0.60", "story", 0.04), ("m:haman-0.15", "dusk", 0.04), ("b3-0.10", "story", 0.04), ("b4-0.10", "night", 0.04), ("m:said-0.20", "firstlight", 1.6), ("b5-0.10", "story", 0.04), ("m:walked-0.15", "dusk", 0.04), ("m:heldout+0.1", "firstlight", 0.9), ("b7-0.10", "story", 0.04), ("m:please-0.35", "dusk", 0.8), ("b9-0.10", "story", 0.04), ("b10-0.10", "firstlight", 0.04), ("b11-0.10", "story", 0.04)],
    tags=[("m:three+0.10", "m:three+0.75", "esther", "DAY 1", 44), ("m:three+0.80", "m:three+1.45", "esther", "DAY 2", 44), ("m:three+1.50", "m:said-0.25", "esther", "DAY 3", 44), ("m:law-0.30", "m:destroy+1.4", "decree", "THE LAW", 34), ("m:haman+0.35", "m:law-0.40", "haman", "HAMAN", 34), ("m:mord-0.25", "m:maybe-0.40", "mord", "MORDECAI", 34)],
    clip_ok=[(n, "*") for n in ("circ", "crown", "spL", "spR", "scepter", "decree", "letter", "loaf", "stool", "lampa", "gleam", "cup1", "cup2", "burst", "doors", "hall", "throne", "table")],
    set=dict(road=False, hills=6, stones=0, trees=[(-3.7, 2.9, 0.85), (3.8, 3.0, 0.85)], sun=None, clouds=[(-1.6, 4.2, 4.6, 0.7), (1.7, 4.2, 5.2, 0.7)], clear=[(-2.6, 2.6, -3.0, 3.0)]),
    cast=dict(
        esther=dict(preset="woman3", robe=(0.44, 0.24, 0.48), cloth=(0.92, 0.80, 0.62), hair=(0.12, 0.07, 0.05), brows=True, sash="gold", s=0.0),
        king=dict(preset="king", robe=(0.52, 0.16, 0.14), hair=(0.20, 0.13, 0.08), s=0.0), haman=dict(preset="rich", robe=(0.20, 0.24, 0.22), beard=True, brows=True, s=0.0), mord=dict(preset="elder", robe=(0.44, 0.36, 0.26), cloth=(0.78, 0.72, 0.58), brows=True, s=0.0),
        g1=dict(preset="soldier", s=0.0), g2=dict(preset="soldier", s=0.0), f1=dict(preset="man1", s=0.0), f2=dict(preset="woman2", s=0.0), f3=dict(preset="woman1", s=0.0), f4=dict(preset="man3", s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        doors=dict(kind="palacedoor", x=0.0, y=0.75, vis=0.0), hall=dict(kind="hall", x=0.0, y=-0.55, vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throne=dict(kind="throne", x=0.0, y=KY, vis=0.0), table=dict(kind="feast", x=0.0, y=-0.62, vis=0.0, args=dict(L=2.1)),
        house=dict(kind="wedhouse", x=-0.30, y=1.05, vis=0.0, args=dict(w=2.4, d=1.35, h=1.62, garland=False)),
        circ=dict(kind="circlet", vis=0.0, args=dict(r=0.204)), crown=dict(kind="crown", vis=0.0), spL=dict(kind="spear", vis=0.0), spR=dict(kind="spear", vis=0.0), scepter=dict(kind="scepter", vis=0.0), decree=dict(kind="decree", vis=0.0), letter=dict(kind="scroll", vis=0.0),
        loaf=dict(kind="loaf", vis=0.0), stool=dict(kind="stool", vis=0.0), lampa=dict(kind="oillamp", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=14.0, r=0.42, count=30, size=0.35)), burst=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.9, count=70, size=0.5)), cup1=dict(kind="goblet", vis=0.0), cup2=dict(kind="goblet", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=22.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the door
        *place("0", "door", "esther", things=("circ",)), *doors("0"), *queen("0", 0.0, -0.75, PI), ("0.2", "esther", dict(y=-0.45), 1.3), ("m:die-0.3", "esther", dict(head=(0.0, 0, 0.35), arms=(-1.2, -0.30)), 0.5),
        # nobody comes without being called
        *place("b1-0.10", "door", "g1", "g2", things=("spL", "spR")), *doors("b1-0.10"), *who("b1-0.10", "g1", -0.98, 0.30, 0.15), *who("b1-0.10", "g2", 0.98, 0.30, -0.15), *thing("b1-0.10", "spL", -0.68, 0.18, 0.0, 0.95, 0.92), *thing("b1-0.10", "spR", 0.68, 0.10, 0.0, 0.95, 0.92), ("m:called-0.45", "spL", dict(ry=0.62, x=-0.42), 0.22), ("m:called-0.45", "spR", dict(ry=-0.62, x=0.42), 0.22), ("m:called-0.5", "g1", dict(armL=(-1.25, 0.10)), 0.25), ("m:called-0.5", "g2", dict(armR=(-1.25, 0.10)), 0.25),
        ("m:queen-0.15", "g1", dict(head=(0, 0, -0.45)), 0.25), ("m:queen-0.15", "g2", dict(head=(0, 0, 0.45)), 0.25), *shake("m:queen+0.35", "g1", 4, 0.16, 0.15), *shake("m:queen+0.35", "g2", 4, 0.16, 0.15),
        # her secret
        *place("m:secret-0.60", "room", "esther", things=("circ",)), *queen("m:secret-0.60", 0.0, -0.50, 0.20, head=(0.05, 0, -0.3)), ("m:secret-0.1", "esther", dict(armL=(-2.05, -0.42), head=(0.08, 0, 0.2)), 0.35), ("m:jewish-0.1", "esther", dict(armL=(-1.0, -0.42), armR=(-1.0, -0.42), head=(0.0, 0, 0)), 0.4),
        # Haman and the law
        *place("m:haman-0.15", "hall", "king", "haman", things=("crown",)), *king("m:haman-0.15"), *who("m:haman-0.15", "haman", 0.62, 0.30, -PI2 - 0.45, arms=(-0.9, -0.42), lean=-0.05), ("m:haman+0.5", "haman", dict(lean=-0.22, armR=(-1.9, -0.25), head=(0.05, 0.10, 0)), 0.4), ("m:haman+0.7", "king", dict(head=(0.05, 0.10, 0.35)), 0.4), *nod("m:haman+1.6", "king", 3, 0.16),
        *place("m:law-0.35", "room", "haman", things=("decree",)), *who("m:law-0.35", "haman", -0.42, -0.35, 0.40, armL=(-1.5, 0.30), armR=(-0.9, -0.42), proud=0.8), *thing("m:law-0.35", "decree", 0.34, -0.66, -0.10, 0.6, 0.98), ("m:law-0.30", "decree", dict(s=1.35), 0.22), ("m:destroy-0.1", "haman", dict(head=(-0.05, 0.10, -0.2)), 0.4), ("m:destroy+0.2", "decree", dict(s=1.6, z=0.95), 1.2),
        # Mordecai
        *place("b3-0.10", "street", "mord", things=("letter",)), *who("b3-0.10", "mord", 0.0, -0.45, 0.25, arms=(-1.05, -0.12), sad=0.4), *thing("b3-0.10", "letter", 0.0, -0.37, 0.0, 0.9, 0.80, hold="mord.robe", rx=-0.35), ("m:mord+0.3", "mord", dict(head=(0.12, 0, 0)), 0.4),
        *place("m:maybe-0.30", "room", "esther", things=("circ", "letter")), *queen("m:maybe-0.30", 0.0, -0.50, 0.15, arms=(-1.05, -0.12), head=(0.26, 0, 0)), *thing("m:maybe-0.30", "letter", 0.0, -0.37, 0.0, 0.9, 0.72, hold="esther.robe", rx=-0.35), ("m:time-0.1", "esther", dict(head=(-0.06, 0, 0)), 0.6), ("m:time+0.2", "letter", dict(z=0.58), 0.6),
        # three days
        *place("b4-0.10", "room", "esther", things=("circ", "loaf", "stool", "lampa")), *queen("b4-0.10", -0.18, -0.40, 0.35, 0.8, sad=0.8, arms="pray", head=(0.25, 0, 0)), *thing("b4-0.10", "stool", 0.46, -0.42, 0.0, 1.0), *thing("b4-0.10", "loaf", 0.42, -0.45, 0.2, 0.85, 0.34), *thing("b4-0.10", "lampa", 0.55, -0.32, 0.3, 0.9, 0.315),
        ("m:three+0.6", "esther", dict(head=(-0.25, 0, 0), eyes=1.0), 0.3), ("m:three+1.3", "esther", dict(head=(0.22, 0.12, 0), eyes=0.0), 0.3), ("m:eat-0.1", "esther", dict(head=(0.12, 0, 0.5)), 0.3), ("m:eat+0.25", "esther", dict(head=(0.05, 0, -0.35)), 0.3),
        ("m:go-0.45", "esther", dict(kneel=0.0, arms="down", head=(0, 0, 0), sad=0.0, proud=0.8), 0.6), ("m:go-0.45", "circ", dict(z=CZ), 0.6), ("m:perish-0.1", "esther", dict(arms=(-1.1, -0.40), eyes=1.0, head=(0.12, 0, 0)), 0.4), ("m:perish+0.9", "esther", dict(eyes=0.0, head=(-0.05, 0, 0), arms="down"), 0.35),
        # she walked in
        *place("b5-0.10", "room", "esther", things=("circ", "gleam")), *queen("b5-0.10", 0.0, -0.50, PI, proud=0.6), *thing("b5-0.10", "gleam", 0.0, -0.2, 0.0, 1.0, 0.8), ("b5+0.0", "esther", dict(face=2 * PI), 0.9), ("m:robes-0.1", "esther", dict(arms=(-0.35, 0.45)), 0.35), ("m:robes+0.25", "circ", dict(s=1.25), 0.15), ("m:robes+0.40", "circ", dict(s=1.0), 0.15),
        *place("m:walked-0.15", "door", "esther", "king", things=("circ", "crown")), *doors("m:walked-0.15"), *beyond("m:walked-0.15"), *who("m:walked-0.15", "king", 0.0, 3.09, 0.0, s=0.74, kneel=0.62, z=0.145, arms=(-0.75, 0.22)), *thing("m:walked-0.15", "crown", 0.0, 0.05, 0.0, 1.0, 1.235 - 0.433 * 0.62, hold="king.robe"), *queen("m:walked-0.15", -0.12, -0.70, PI, proud=0.6), ("m:walked-0.10", "doors", dict(look=1.0), 0.8), ("m:walked+0.15", "esther", dict(y=0.55), 1.7),
        # the scepter
        *place("b6-0.10", "hall", "king", "esther", "g1", "g2", "haman", things=("crown", "circ")), *back("b6-0.10"), *king("b6-0.10", head=(0.05, 0, 0)), *queen("b6-0.10", -0.36, -0.95, PI - 0.25), *who("b6-0.10", "g1", -1.02, 0.10, PI2 - 0.35), *who("b6-0.10", "g2", 1.02, 0.10, -PI2 + 0.35), *who("b6-0.10", "haman", 0.98, -0.62, -PI2, arms=(-0.9, -0.42)), *thing("b6-0.10", "scepter", 0.0, 0.0, 0.0, 0.0),
        *place("m:heldout-0.75", "hall", "king", things=("crown", "scepter")), *king("m:heldout-0.75", armR=(-0.45, 0.20)), *held("m:heldout-0.75", "scepter", "king.R", 0.0, -0.02, 0.0, 0.95), ("m:heldout-0.10", "king", dict(armR=(-1.35, 0.05), joy=0.8), 0.45), ("m:heldout-0.10", "scepter", dict(rx=0.45), 0.45),
        *place("m:safe-0.40", "hall", "king", "esther", things=("crown", "circ", "scepter", "gleam")), *king("m:safe-0.40", armR=(-1.35, 0.05), joy=1.0, head=(0.05, 0, 0.2)), *held("m:safe-0.40", "scepter", "king.R", 0.0, -0.02, 0.0, 0.95, rx=0.75), *queen("m:safe-0.40", 0.60, -0.10, PI + 0.55, armL=(-0.5, 0.2)), ("m:safe-0.35", "esther", dict(armL=(-1.75, -0.05)), 0.35), *thing("m:safe-0.40", "gleam", 0.20, 0.35, 0.0, 0.7, 1.0), ("m:safe+0.2", "esther", dict(face=PI + 1.35, joy=1.0), 0.45),
        # half of my kingdom
        *place("b7-0.10", "hall", "king", things=("crown", "scepter")), *king("b7-0.10", armR=(-0.6, 0.30), joy=1.0, head=(0.05, 0, 0.2)), *held("b7-0.10", "scepter", "king.R", 0.0, -0.02, 0.0, 0.95), ("m:want+0.3", "king", dict(armL=(-1.4, 0.30)), 0.3), ("m:half-0.25", "king", dict(armL=(-1.5, 1.0), armR=(-1.5, 1.0), head=(-0.10, 0, 0)), 0.3), ("m:half-0.25", "scepter", dict(rx=0.0), 0.3), *shake("m:half+0.1", "king", 3, 0.1, 0.2),
        # at dinner
        *place("b8-0.10", "feast", "king", "esther", "haman", things=("crown", "circ", "cup1", "cup2")), *who("b8-0.10", "king", 0.0, 0.02, 0.0, kneel=0.45, arms=(-0.8, 0.10), joy=0.6), *thing("b8-0.10", "crown", 0.0, 0.05, 0.0, 1.0, 1.235 - 0.433 * 0.45, hold="king.robe"), *queen("b8-0.10", -0.68, -0.05, 0.45, 0.45, arms=(-0.8, 0.0)), *who("b8-0.10", "haman", 0.68, -0.05, -0.45, kneel=0.45, armL=(-0.8, 0.0), armR=(-1.5, 0.05), proud=0.8, joy=0.6), *held("b8-0.10", "cup1", "haman.R", 0.0, -0.03, 0.02, 1.0), *thing("b8-0.10", "cup2", 0.05, -0.66, 0.0, 1.0, 0.42), ("m:told-0.1", "esther", dict(armL=(-1.4, 0.2), head=(0, 0, 0.45)), 0.35), ("m:told+0.0", "king", dict(head=(0.05, 0, -0.5), joy=0.0), 0.4),
        *place("m:please-0.35", "room", "esther", things=("circ",)), *queen("m:please-0.35", 0.0, -0.48, 0.0, sad=1.0, arms="pray"), ("m:please-0.15", "esther", dict(arms=(-1.35, -0.34), head=(-0.10, 0, 0)), 0.3), ("m:save-0.05", "esther", dict(arms=(-1.0, 0.45), head=(-0.05, 0.08, 0)), 0.3), ("m:save+0.55", "esther", dict(arms=(-1.35, -0.34), eyes=1.0), 0.35),
        # saved
        *place("b9-0.10", "street", "f1", "f2", "f3", "f4", "mord", things=("burst",)), *who("b9-0.10", "mord", 0.0, 0.05, 0.0, arms=(-2.5, 0.35), joy=1.0), *who("b9-0.10", "f1", -0.76, -0.20, 0.25, arms=(-2.5, 0.4), joy=1.0), *who("b9-0.10", "f2", 0.76, -0.20, -0.25, arms=(-2.5, 0.4), joy=1.0), *who("b9-0.10", "f3", -0.40, -0.85, 0.15, arms=(-2.5, 0.4), joy=1.0), *who("b9-0.10", "f4", 0.40, -0.85, -0.15, arms=(-2.5, 0.4), joy=1.0), *thing("b9-0.10", "burst", 0.0, -0.3, 0.0, 1.0, 1.6, lit=0.6), *[k for i, n in enumerate(("mord", "f1", "f2", "f3", "f4")) for k in hop(f"b9+{0.02 + 0.07 * i:.2f}", n, 7, 0.10, 0.14)],
        # afraid, and went in anyway
        *place("b10-0.10", "door", "esther", things=("circ",)), *doors("b10-0.10"), *beyond("b10-0.10"), *queen("b10-0.10", 0.0, -0.75, PI, head=(0.10, 0, 0)), ("m:afraid-0.1", "esther", dict(arms=(-1.2, -0.30), lean=0.05), 0.35), ("m:went-0.35", "doors", dict(look=1.0), 0.9), ("m:went-0.05", "esther", dict(arms="down", lean=0.0, head=(-0.05, 0, 0), proud=0.8), 0.3), ("m:went+0.0", "esther", dict(y=0.85), 1.9), *thing("b10-0.10", "burst", 0.0, 2.0, 0.0, 0.8, 1.2, lit=0.0), ("m:went-0.35", "burst", dict(lit=1.0), 0.9),
        # which door?
        *place("b11-0.10", "door", "pip"), *doors("b11-0.10"), *pip("b11-0.10", 0.10, -0.62, PI - 0.35, s=0.62), ("m:door+0.2", "pip", dict(look=0.6), 0.5), ("m:through-0.3", "pip", dict(face=0.45, look=0.2), 0.6), *beyond("b11-0.10"), *thing("b11-0.10", "burst", 0.0, 2.0, 0.0, 0.8, 1.2, lit=0.0, vis=1.0), ("m:through+0.45", "burst", dict(lit=1.0), 0.9), ("m:through+0.45", "doors", dict(look=0.55), 1.3), ("m:through+0.75", "pip", dict(face=PI - 0.35, look=0.4), 0.5),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 0.98), -90, 3, 5.0, 42, 0.14),
        ("m:secret-0.60", (0.0, 0.1, 0.96), -90, 3, 4.9, 45, 0.08),
        ("m:haman-0.15", (0.0, -0.5, 0.86), -90, 3, 3.0, 46, 0.12),
        ("m:law-0.35", (0.22, 0.4, 0.94), -90, 4, 4.0, 46, 0.08),
        ("b3-0.10", (0.0, -0.4, 0.88), -90, 3, 3.5, 46, 0.10),
        ("m:maybe-0.30", (0.0, -0.4, 0.86), -90, 3, 3.3, 46, 0.08),
        ("b4-0.10", (0.0, -0.5, 0.88), -90, 3, 2.9, 47, 0.12),
        ("m:go-0.50", (0.10, -0.4, 0.60), -90, 6, 3.8, 45, 0.08),
        ("b5-0.10", (-0.05, -0.4, 0.86), -90, 3, 3.5, 46, 0.10),
        ("m:walked-0.15", (0.0, -0.5, 0.78), -90, 4, 3.6, 46, 0.08),
        ("b6-0.10", (0.0, 0.3, 0.98), -90, 3, 5.0, 42, 0.12),
        ("m:heldout-0.75", (0.0, 0.0, 0.86), -90, 6, 5.0, 45, 0.08),
        ("m:safe-0.40", (0.05, 0.7, 0.92), -90, 3, 3.0, 46, 0.10),
        ("b7-0.10", (0.10, 0.2, 0.92), -90, 4, 4.0, 45, 0.08),
        ("b8-0.10", (0.0, KY, 0.96), -90, 3, 3.3, 46, 0.10),
        ("m:please-0.35", (0.0, -0.2, 0.66), -90, 8, 4.6, 45, 0.08),
        ("b9-0.10", (0.0, -0.45, 0.88), -90, 3, 2.9, 47, 0.12),
        ("b10-0.10", (0.0, -0.3, 0.86), -90, 5, 4.9, 45, 0.06),
        ("b11-0.10", (0.0, 0.1, 0.98), -90, 3, 5.0, 42, 0.14),
        (None, (0.0, -0.1, 0.72), -90, 5, 4.7, 42, 0.08),
    ],
    sfx=[("m:called-0.32", "clink.wav", 0.14), ("m:law-0.30", "clonk_big.wav", 0.08), ("m:three+0.75", "ding.wav", 0.05), ("m:three+1.45", "ding.wav", 0.05), ("m:robes+0.1", "sparkle.wav", 0.10), ("m:walked-0.10", "squeak.wav", 0.05), ("m:walked+0.55", "clonk_big.wav", 0.06), ("m:heldout+0.2", "sparkle.wav", 0.12), ("m:half-0.1", "clink.wav", 0.08), ("b9+0.0", "crowd_shout.wav", 0.09), ("m:went-0.3", "squeak.wav", 0.05), ("m:went+0.3", "sparkle.wav", 0.10)],
    each=machinery,
)

if __name__ == "__main__":
    stage.main(EP)
