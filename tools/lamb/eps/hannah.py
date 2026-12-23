"""Little Lamb Stories EP90: Hannah prays without a sound (1 Samuel 1). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(shrine=("sh", "ls", "lgl"), home=("loft", "lamp", "bed"), yard=("h1", "h2"), out=())
WHO = ("han", "pen", "eli", "elk", "k1", "k2", "k3", "sam", "pip")
THINGS = ("lipsH", "chairE", "roomL", "pill", "bab", "bab2", "coatS", "coatH", "gleam", "heart", "jugW", "bread", "tL", "tR", "broomS", "tbl")
place = places(SETS, WHO, THINGS)
SX = 1.25                                    # the holy place of the shrine stands in the middle


def machinery(st, t):
    M = st.P.stage_matrix()
    c = st.state["lipsH"]
    if c["vis"] > 0.5 and st.state["han"]["s"] > 0.1:
        k = 0.35 + 0.65 * abs(math.sin(9.0 * t)) * (0.6 + 0.4 * math.sin(2.3 * t))
        st.A["lipsH"]["root"].matrix_world = st.A["han"]["head"].matrix_world @ M.Translation((0, -0.166, 0.045)) @ M.Diagonal((1.0, 1.0, max(0.12, k), 1.0))
    for n, sd in (("tL", -1), ("tR", 1)):
        st.P.tear_pose(st, t, n, "han", sd, st.T("m:sad") + (0.5 if sd > 0 else 0.0))


def shrine(t, k=0.5):
    return thing(t, "sh", SX, 0.0) + thing(t, "ls", SX - 1.98, 0.86) + [(t, "lgl", dict(vis=1.0, x=SX - 1.50, y=0.25, z=1.15, lit=k), 0.04)]


def lips(t):
    return [(t, "lipsH", dict(vis=1.0, s=1.0), 0.04)]


def han(t, x, y, face, **ch):
    return who(t, "han", x, y, face, **{**dict(s=0.88), **ch})


def eli(t, x, y, face, **ch):
    return who(t, "eli", x, y, face, **{**dict(kneel=0.60, z=0.10), **ch}) + thing(t, "chairE", x + 0.08 * (1 if face < 0 else -1), y + 0.07, face, 1.0)


def room(t, k=0.7):
    return thing(t, "loft", 0.0, 0.62) + thing(t, "lamp", 1.24, 1.10, 0.0, 1.0, 0.95) + [(t, "roomL", dict(vis=1.0, lit=k), 0.04), (t, "bed", dict(vis=0.0), 0.04)]


EP = dict(
    slug="hannah", title="SHE PRAYED WITH NO SOUND", ref="1 Samuel 1",
    verse=["\u201cFor this child I prayed; and the LORD", "hath given me my petition.\u201d"],
    verse_ref="1 SAMUEL 1:27 (KJV)",
    vo=dict(
        text=("Her lips were moving. But there was no sound.\n"
              "Hannah wanted a baby, more than anything. And year after year, there was no baby. And somebody at home teased her about it.\n"
              "So she went to God's house. And she was so sad, that she couldn't say it out loud. So she said it inside.\n"
              "And old Eli, the priest, was watching her. And he thought she'd had too much wine!\n"
              "\"No, sir,\" she said. \"I'm just very sad. I was pouring out my heart to God.\"\n"
              "And Eli's face changed. \"Then go in peace,\" he said. \"And may God give you what you asked him for.\"\n"
              "So she went, and she ate something. And she wasn't sad anymore. And nothing had even happened yet!\n"
              "And then... a baby boy. She named him Samuel. \"Because I asked God for him,\" she said.\n"
              "And when he was older, he worked in God's house. And every year, his mom made him a new little coat.\n"
              "What do you tell God, when you can't say it out loud?"),
        beats=["Her lips were moving.", "Hannah wanted a baby,", "So she went to", "And old Eli, the", "\"No, sir,\" she said.", "And Eli's face changed.", "So she went, and", "And then... a baby", "And when he was", "What do you tell"],
        marks={"no": "But there was no", "han": "Hannah wanted", "year": "And year after", "teased": "And somebody", "house": "So she went", "sad": "And she was so", "inside": "So she said", "eli": "And old Eli", "wine": "And he thought", "nosir": "No, sir", "pour": "I was pouring", "face": "And Eli's", "go": "Then go in", "give": "And may God", "ate": "and she ate", "not": "And she wasn't", "yet": "And nothing had", "boy": "a baby boy", "name": "She named", "asked": "Because I asked", "older": "And when he", "every": "And every year", "coat": "his mom made", "what": "What do you"},
        hold=3.6),
    music=dict(sad="m:year", resolve="m:not"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "dusk", 0.04), ("m:han-0.12", "story", 0.04), ("m:house-0.12", "dusk", 0.04), ("b6-0.10", "story", 0.04), ("b7-0.10", "morning", 0.04), ("b8-0.10", "story", 0.04)],
    labels=[("m:year+0.1", "m:year+0.8", "1 YEAR"), ("m:year+0.8", "m:year+1.5", "2 YEARS"), ("m:year+1.5", "m:teased-0.15", "3 YEARS"), ("m:every+0.0", "m:every+0.65", "AGE 5"), ("m:every+0.65", "m:every+1.3", "AGE 6"), ("m:every+1.3", "m:every+1.95", "AGE 7")],
    clip_ok=[(n, "*") for n in THINGS + ("sh", "ls", "lgl", "loft", "lamp", "bed", "h1", "h2")],
    set=dict(road=False, hills=0, stones=4, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.0, 4.3, 0.8), (1.7, 4.1, 4.9, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.85), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.05), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.8), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        han=dict(preset="woman2", robe=(0.44, 0.30, 0.46), cloth=(0.95, 0.86, 0.70), brows=True, s=0.0), pen=dict(preset="woman3", robe=(0.72, 0.30, 0.22), cloth=(0.94, 0.72, 0.36), brows=True, s=0.0), eli=dict(preset="elder", robe=(0.70, 0.56, 0.40), brows=True, s=0.0), elk=dict(preset="man2", robe=(0.36, 0.46, 0.40), brows=True, s=0.0),
        k1=dict(preset="boy", robe=(0.76, 0.52, 0.24), brows=True, s=0.0), k2=dict(preset="girl", brows=True, s=0.0), k3=dict(preset="boy", robe=(0.40, 0.50, 0.60), hair=(0.20, 0.12, 0.07), brows=True, s=0.0), sam=dict(preset="boy", robe=(0.94, 0.92, 0.86), sash=(0.24, 0.36, 0.66), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        sh=dict(kind="shiloh", vis=0.0), ls=dict(kind="lampstand", vis=0.0), lgl=dict(kind="glow", vis=0.0, args=dict(power=40.0, r=0.01, count=0, size=0.35)), loft=dict(kind="loft", vis=0.0), lamp=dict(kind="torch", vis=0.0, args=dict(power=9.0)), bed=dict(kind="lowbed", vis=0.0), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0),
        lipsH=dict(kind="lips", vis=0.0), chairE=dict(kind="chair", vis=0.0), pill=dict(kind="pillow", vis=0.0), bab=dict(kind="baby", vis=0.0), bab2=dict(kind="baby", vis=0.0), coatS=dict(kind="cloak", vis=0.0, args=dict(col=(0.24, 0.40, 0.62))), coatH=dict(kind="motley", vis=0.0), heart=dict(kind="glow", vis=0.0, args=dict(power=5.0, r=0.16, count=26, size=0.15)), jugW=dict(kind="jug", vis=0.0), bread=dict(kind="bunheap", vis=0.0), tbl=dict(kind="plaintable", vis=0.0), broomS=dict(kind="besom", vis=0.0),
        tL=dict(kind="tear", vis=0.0), tR=dict(kind="tear", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), roomL=dict(kind="glow", x=-0.60, y=-1.2, z=1.55, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.5)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # no sound
        *place("0", "shrine", "han", things=("lipsH",)), *shrine("0", 0.6), *han("0", 0.0, 0.0, 0.10, eyes=1.0, sad=0.7, arms=(-1.75, -0.32)), *lips("0"), *[(f"{0.3 + 0.55 * i:.2f}", "han", dict(head=(0.06 if i % 2 else 0.14, 0, 0)), 0.5) for i in range(7)],
        # a baby, more than anything
        *place("m:han-0.12", "yard", "han", "pen", things=("bab2",)), *thing("m:han-0.12", "h1", -1.10, 2.0, 0.20, 1.35), *thing("m:han-0.12", "h2", 1.25, 2.3, -0.25, 1.35), *han("m:han-0.12", -0.45, 0.0, PI2 - 0.45, sad=0.5, head=(0.1, 0, 0)), *who("m:han-0.12", "pen", 0.45, 0.05, -0.15, s=0.88, arms=(-1.0, -0.42), joy=0.6, head=(0.2, 0, 0)), *held("m:han-0.12", "bab2", "pen.robe", 0.0, -0.30, 0.66, 0.85), *[(f"m:han+{0.3 + 0.5 * i:.2f}", "pen", dict(rz=0.05 if i % 2 else -0.05), 0.48) for i in range(6)], ("m:han+0.8", "han", dict(armL=(-1.4, 0.0)), 0.4), ("m:han+2.0", "han", dict(armL=(-0.3, 0.1), head=(0.3, 0, 0)), 0.5),
        *place("m:year-0.12", "home", "han", things=("roomL", "tbl", "pill")), *room("m:year-0.12", 0.6), ("m:year-0.12", "tbl", dict(vis=0.0), 0.04), *thing("m:year-0.12", "pill", 0.0, 0.0, 0.0, 0.001), *han("m:year-0.12", 0.0, -0.05, 0.0, sad=0.9, arms=(-1.35, -0.42), head=(0.35, 0, 0)), *[(f"m:year+{0.75 * i:.2f}", "han", dict(face=0.30 if i % 2 == 0 else -0.30, head=(0.30 + 0.06 * i, 0, 0)), 0.3) for i in range(4)],
        *place("m:teased-0.12", "yard", "han", "pen", "k1", "k2", "k3"), *thing("m:teased-0.12", "h1", -1.10, 2.0, 0.20, 1.35), *thing("m:teased-0.12", "h2", 1.25, 2.3, -0.25, 1.35), *han("m:teased-0.12", -0.62, -0.10, -0.35, sad=1.0, head=(0.3, 0, 0)), *who("m:teased-0.12", "pen", 0.28, 0.10, -PI2 + 0.35, s=0.88, joy=0.8, armR=(-1.55, 0.05), armL="hips"), *who("m:teased-0.12", "k1", 0.72, -0.20, -0.5, s=0.62, joy=1.0), *who("m:teased-0.12", "k2", 0.95, 0.30, -0.5, s=0.68, joy=1.0), *who("m:teased-0.12", "k3", 0.62, 0.65, -0.4, s=0.74, joy=1.0), *hop("m:teased+0.2", "pen", 6, 0.04, 0.14), *hop("m:teased+0.3", "k1", 5, 0.06, 0.13), *hop("m:teased+0.4", "k2", 5, 0.06, 0.13), ("m:teased+0.8", "han", dict(face=-PI2 + 0.2), 0.4),
        # she couldn't say it out loud
        *place("m:house-0.12", "shrine", "han"), *shrine("m:house-0.12", 0.45), *han("m:house-0.12", 0.90, -0.45, -PI2 + 0.55, sad=0.9, head=(0.2, 0, 0)), *run("m:house-0.05", "han", 0.90, -0.45, 0.05, -0.10, 1.7, 0.03, 0.27), ("m:sad-0.35", "han", dict(face=0.10), 0.3),
        *place("m:sad-0.12", "shrine", "han", things=("lipsH", "tL", "tR", "heart")), *shrine("m:sad-0.12", 0.55), *han("m:sad-0.12", 0.0, -0.05, 0.05, kneel=0.80, sad=1.0, head=(-0.10, 0, 0), arms=(-1.2, -0.35)), *lips("m:sad-0.12"), ("m:sad-0.12", "heart", dict(s=0.0), 0.04), ("m:sad+0.6", "lipsH", dict(vis=0.0), 0.04), ("m:sad+0.9", "han", dict(armR=(-2.1, -0.42), head=(0.2, 0, 0)), 0.4), ("m:inside-0.1", "han", dict(arms=(-1.75, -0.32), eyes=1.0, head=(0.08, 0, 0)), 0.4), ("m:inside+0.0", "lipsH", dict(vis=1.0), 0.04), ("m:inside+0.1", "heart", dict(x=0.0, y=-0.42, z=0.62, s=1.0, lit=0.6), 0.6),
        # old Eli
        *place("b3-0.10", "shrine", "eli", "han", things=("chairE", "lipsH")), *shrine("b3-0.10", 0.6), *eli("b3-0.10", 0.50, 0.10, -PI2 + 0.55), *han("b3-0.10", -0.55, -0.15, 0.35, kneel=0.80, eyes=1.0, sad=0.8, arms=(-1.75, -0.32)), *lips("b3-0.10"), ("b3+0.6", "eli", dict(lean=-0.14, head=(0.05, 0, 0.1)), 0.5), ("b3+1.6", "eli", dict(head=(0.05, 0.2, 0.1)), 0.4), ("b3+2.4", "eli", dict(head=(0.05, -0.2, 0.1)), 0.4),
        *place("m:wine-0.12", "shrine", "eli", things=("chairE",)), *shrine("m:wine-0.12", 0.6), *eli("m:wine-0.12", 0.0, 0.05, -0.25), ("m:wine+0.1", "eli", dict(armR=(-1.3, 0.05), sad=-0.6, lean=-0.08), 0.25), *[(f"m:wine+{0.3 + 0.18 * i:.2f}", "eli", dict(armR=(-1.5 if i % 2 else -1.15, 0.05)), 0.16) for i in range(6)], *shake("m:wine+1.5", "eli", 5, 0.22, 0.16),
        # no, sir
        *place("b4-0.10", "shrine", "eli", "han", things=("chairE",)), *shrine("b4-0.10", 0.65), *eli("b4-0.10", 0.52, 0.15, -PI2 + 0.55, sad=-0.4), *han("b4-0.10", -0.48, -0.10, PI2 - 0.55, sad=0.8, kneel=0.0), *shake("m:nosir+0.0", "han", 5, 0.22, 0.17), ("m:nosir+1.0", "han", dict(arms=(-1.3, 0.35)), 0.35), ("m:pour-0.15", "han", dict(armL=(-1.35, -0.42), armR=(-0.6, 0.2), head=(0.18, 0, 0)), 0.35), ("m:pour+0.9", "han", dict(armL=(-1.9, 0.4), armR=(-1.9, 0.4), head=(-0.2, 0, 0)), 0.5), ("m:pour+0.8", "eli", dict(sad=0.5), 0.6),
        # his face changed
        *place("m:face-0.12", "shrine", "eli", things=("chairE",)), *shrine("m:face-0.12", 0.75), *eli("m:face-0.12", 0.0, 0.05, -0.30, sad=-0.4), ("m:face+0.4", "eli", dict(sad=0.6, head=(0.05, 0, 0)), 0.5), ("m:go-0.1", "eli", dict(armR=(-1.6, 0.30), sad=0.0, joy=0.6), 0.4),
        *place("m:give-0.12", "shrine", "eli", "han", things=("chairE", "gleam")), *shrine("m:give-0.12", 0.8), *eli("m:give-0.12", 0.52, 0.15, -PI2 + 0.55, joy=0.6, armR=(-2.0, 0.25), armL=(-1.6, 0.25)), *han("m:give-0.12", -0.48, -0.10, PI2 - 0.55, arms=(-1.75, -0.32), head=(0.3, 0, 0), eyes=1.0), *thing("m:give-0.12", "gleam", 0.0, 0.0, 0.0, 1.2, 1.2, lit=0.3), ("m:give+1.4", "han", dict(head=(-0.05, 0, 0), eyes=0.0, joy=0.6), 0.4),
        # she ate something
        *place("b6-0.10", "home", "han", "elk", things=("roomL", "tbl", "bread")), *room("b6-0.10", 0.85), *thing("b6-0.10", "tbl", 0.0, -0.35, 0.0, 1.0), *thing("b6-0.10", "bread", 0.05, -0.35, 0.0, 0.7, 0.45), *han("b6-0.10", -0.38, 0.15, 0.25, kneel=0.60, z=0.06, arms=(-1.0, 0.0)), *who("b6-0.10", "elk", 0.42, 0.18, -0.35, s=0.92, kneel=0.60, z=0.06, arms=(-0.9, 0.1)), ("m:ate-0.1", "han", dict(armR=(-1.75, -0.35), head=(0.12, 0, 0)), 0.25), *nod("m:ate+0.2", "han", 5), ("m:not-0.15", "han", dict(armR=(-0.9, 0.1), head=(-0.05, 0, 0), joy=1.0), 0.35), ("m:not+0.2", "elk", dict(head=(0, 0, 0.6)), 0.4), ("m:yet+0.0", "elk", dict(arms=(-1.1, 0.7), head=(0, 0.2, 0.4)), 0.3),
        # a baby boy
        *place("b7-0.10", "home", "han", "elk", things=("roomL", "bab", "gleam")), *room("b7-0.10", 0.9), *thing("b7-0.10", "gleam", 0.0, 0.0, 0.0, 1.2, 1.3, lit=0.4), *han("b7-0.10", -0.10, -0.15, 0.10, arms=(-1.0, -0.42), joy=1.0, head=(0.32, 0, 0)), *held("b7-0.10", "bab", "han.robe", 0.0, -0.30, 0.66, 0.95), ("b7-0.10", "bab", dict(s=0.0), 0.04), ("m:boy-0.15", "bab", dict(s=0.95), 0.3), *who("b7-0.10", "elk", 0.62, 0.25, -0.70, joy=1.0), *hop("m:boy+0.1", "elk", 3, 0.07, 0.14), *[(f"m:name+{0.55 * i:.2f}", "han", dict(rz=0.05 if i % 2 else -0.05), 0.52) for i in range(6)], ("m:asked-0.1", "han", dict(head=(-0.05, 0, 0)), 0.4),
        # a new little coat, every year
        *place("b8-0.10", "shrine", "sam", "eli", things=("chairE", "broomS")), *shrine("b8-0.10", 0.7), *eli("b8-0.10", 0.62, 0.30, -PI2 + 0.75, joy=0.5), *who("b8-0.10", "sam", -0.25, -0.20, 0.25, s=0.66, arms=(-1.2, -0.10)), *held("b8-0.10", "broomS", "sam.L", 0.0, -0.05, 0.0, 0.62), *[(f"b8+{0.1 + 0.4 * i:.2f}", "sam", dict(face=0.55 if i % 2 else -0.05), 0.38) for i in range(9)],
        *place("m:every-0.12", "shrine", "sam", "han", things=("coatS",)), *shrine("m:every-0.12", 0.8), *han("m:every-0.12", -0.60, 0.05, PI2 - 0.55, joy=1.0, arms=(-1.45, 0.05)), *who("m:every-0.12", "sam", 0.32, -0.10, 0.0, s=0.60, joy=1.0, arms=(-1.1, 0.75)), *held("m:every-0.12", "coatS", "sam.robe", 0.0, 0.0, 0.70, 1.0), *[(f"m:every+{0.65 * i - 0.06:.2f}", "sam", dict(s=0.60 + 0.09 * i), 0.10) for i in (1, 2)], *hop("m:every+0.02", "sam", 1, 0.08, 0.14), *hop("m:every+0.67", "sam", 1, 0.08, 0.14), *hop("m:every+1.32", "sam", 1, 0.08, 0.14), ("m:coat+0.9", "sam", dict(face=-PI2 + 0.5), 0.3),
        # when you can't say it out loud
        *place("b9-0.10", "shrine", "pip"), *shrine("b9-0.10", 0.7), *pip("b9-0.10", 0.0, -0.35, 0.25, s=0.72), ("b9+0.3", "pip", dict(head=(0.30, 0, 0), eyes=1.0), 0.5), ("b9+2.3", "pip", dict(head=(0, 0, 0), eyes=0.0, look=0.2, face=0.05), 0.4),
    ],
    shots=[
        ("m:han-0.12", (0.0, 0.0, 1.00), -90, 3, 2.1, 45, 0.14),
        ("m:year-0.12", (0.0, 0.1, 0.86), -90, 5, 4.2, 45, 0.06),
        ("m:teased-0.12", (0.0, 0.0, 0.92), -90, 4, 3.4, 45, 0.05),
        ("b2-0.10", (0.10, 0.0, 0.84), -90, 6, 4.6, 45, 0.06),
        ("m:sad-0.12", (0.10, 0.0, 0.92), -90, 5, 4.4, 45, 0.06),
        ("b3-0.10", (0.0, 0.0, 0.74), -90, 4, 2.6, 45, 0.08),
        ("m:wine-0.12", (0.0, 0.0, 0.80), -90, 6, 4.4, 45, 0.06),
        ("b4-0.10", (0.0, 0.0, 0.86), -90, 4, 3.1, 45, 0.06),
        ("m:face-0.12", (0.0, 0.0, 0.84), -90, 5, 4.2, 45, 0.06),
        ("m:give-0.12", (0.0, 0.0, 0.86), -90, 4, 3.0, 45, 0.08),
        ("b6-0.10", (0.0, 0.0, 0.84), -90, 5, 4.3, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.72), -90, 9, 4.0, 45, 0.08),
        ("b8-0.10", (0.10, 0.0, 0.86), -90, 5, 3.9, 45, 0.08),
        ("m:every-0.12", (0.10, 0.0, 0.76), -90, 7, 4.2, 45, 0.05),
        ("b9-0.10", (-0.10, 0.0, 0.76), -90, 6, 3.9, 45, 0.06),
        (None, (0.0, 0.0, 0.58), -90, 8, 4.2, 45, 0.08),
    ],
    sfx=[("m:year+0.1", "clonk.wav", 0.05), ("m:year+0.8", "clonk.wav", 0.05), ("m:year+1.5", "clonk.wav", 0.05), ("m:wine+0.1", "boing.wav", 0.06), ("m:give-0.05", "sparkle.wav", 0.05), ("m:boy-0.15", "sparkle.wav", 0.09), ("m:every-0.05", "ding.wav", 0.06), ("m:every+0.60", "ding.wav", 0.06), ("m:every+1.25", "ding.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)
