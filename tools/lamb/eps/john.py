"""Little Lamb Stories EP99: Zechariah, the angel and the name on the board (Luke 1:5-25, 57-64). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(shrine=("sh", "ls", "alt"), court=("ct",), room=("loft", "lamp", "bed"), out=())
WHO = ("zec", "eli", "ang", "n1", "n2", "n3", "pip")
THINGS = ("lipsZ", "wingsA", "aura", "lgl", "roomL", "crd", "bab", "gleam", "gst", "brd", "stoolZ", "smoke")
place = places(SETS, WHO, THINGS)
SX = 1.25


def machinery(st, t):
    M, P = st.P.stage_matrix(), st.P
    c = st.state["lipsZ"]
    if c["vis"] > 0.5 and st.state["zec"]["s"] > 0.1:
        k = 0.30 + 0.70 * abs(math.sin(7.0 * t)) * (0.6 + 0.4 * math.sin(2.3 * t))
        st.A["lipsZ"]["root"].matrix_world = st.A["zec"]["head"].matrix_world @ M.Translation((0, -0.186, 0.040)) @ M.Diagonal((1.15, 1.0, max(0.12, k) * 1.15, 1.0))
    if st.state["brd"]["vis"] > 0.5:
        P.board_pose(st.A["brd"]["root"], st.state["brd"]["look"])
    if st.state["gst"]["vis"] > 0.5:
        P.guests_pose(st.A["gst"]["root"], t, st.state["gst"]["look"])


def shrine(t, k=0.55):
    return thing(t, "sh", SX, 0.0) + thing(t, "ls", SX - 1.98, 0.95) + thing(t, "alt", 0.0, 0.42, 0.0, 0.92, 0.02) + [(t, "lgl", dict(vis=1.0, x=SX - 1.50, y=0.25, z=1.15, lit=k), 0.04)]


def temple(t):
    return thing(t, "ct", 0.0, 0.55)


def room(t, k=0.7):
    return thing(t, "loft", 0.0, 0.62) + thing(t, "lamp", 1.24, 1.10, 0.0, 1.0, 0.95) + [(t, "roomL", dict(vis=1.0, lit=k), 0.04), (t, "bed", dict(vis=0.0), 0.04)]


def lips(t):
    return [(t, "lipsZ", dict(vis=1.0, s=1.0), 0.04)]


def zec(t, x, y, face, **ch):
    return who(t, "zec", x, y, face, **{**dict(s=0.90), **ch})


def angel(t, x, y, face, **ch):
    return who(t, "ang", x, y, face, **{**dict(s=0.98), **ch}) + held(t, "wingsA", "ang.robe", 0.0, 0.10, 0.02, 1.0) + held(t, "aura", "ang.robe", 0.0, 0.40, 0.95, 1.0)


EP = dict(
    slug="john", title="MONTHS OF SILENCE", ref="Luke 1",
    verse=["\u201cAnd he asked for a writing table, and wrote,", "saying, His name is John.\u201d"],
    verse_ref="LUKE 1:63 (KJV)",
    vo=dict(
        text=("He asked an angel for proof. And then he couldn't talk for months.\n"
              "Zechariah was old. And his wife was old. And they never had any children.\n"
              "And then one day, in the temple, there was an angel! \"Don't be afraid. God heard your prayer. You're going to have a son. And you'll call him John.\"\n"
              "And Zechariah said, \"How can I be sure? I'm an old man!\"\n"
              "\"I'm Gabriel,\" said the angel. \"I stand in front of God. And you didn't believe me. So you won't say a word, until the day it happens.\"\n"
              "And he came out. And everybody was waiting. And he opened his mouth... and nothing.\n"
              "And then the baby came! And everybody said, \"Call him Zechariah, like his dad!\" \"No,\" said his mom. \"John.\" \"But nobody in your family is called John!\"\n"
              "So they asked his dad. And he got something to write on. And he wrote, his name is John.\n"
              "And right then, he could talk again! And the first thing he did with his voice... was thank God.\n"
              "If you couldn't talk for months, what would you say first?"),
        beats=["He asked an angel", "Zechariah was old. And", "And then one day,", "And Zechariah said, \"How", "\"I'm Gabriel,\" said the", "And he came out.", "And then the baby", "So they asked his", "And right then, he", "If you couldn't talk"],
        marks={"then": "And then he couldn't", "old": "Zechariah was old", "wife": "And his wife", "never": "And they never", "day": "And then one day", "angel": "there was an angel", "dont": "Don't be", "son": "You're going to", "call": "And you'll call", "how": "How can I", "man": "I'm an old", "gab": "I'm Gabriel", "stand": "I stand", "believe": "And you didn't", "word": "So you won't", "until": "until the day", "came": "And he came", "wait": "And everybody was", "open": "And he opened", "nothing": "and nothing", "baby": "And then the baby", "named": "Call him", "no": "No,", "nobody": "But nobody", "asked": "So they asked", "got": "And he got", "wrote": "And he wrote", "right": "And right then", "first": "And the first", "thank": "was thank", "if": "If you couldn't", "say": "what would you"},
        hold=3.6),
    music=dict(sad="m:came", resolve="m:right"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:then-0.12", "morning", 0.04), ("m:old-0.12", "dusk", 0.04), ("m:day-0.12", "story", 0.04), ("m:came-0.12", "morning", 0.04), ("m:baby-0.12", "story", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:nothing+0.2", "m:baby-0.20", ". . .")],
    flash=[("m:angel-0.05", 0.10, 0.6, 0.35)],
    clip_ok=[(n, "*") for n in THINGS + ("sh", "ls", "alt", "ct", "loft", "lamp", "bed")],
    set=dict(road=False, hills=0, stones=3, trees=[], sun=None, clouds=[(-1.6, 4.4, 4.7, 0.8), (1.7, 4.5, 5.2, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        zec=dict(preset="elder", robe=(0.90, 0.88, 0.80), cloth=(0.94, 0.92, 0.86), sash=(0.24, 0.38, 0.66), beard_col=(0.84, 0.82, 0.78), brows=True, s=0.0), eli=dict(preset="woman1", robe=(0.50, 0.38, 0.54), cloth=(0.88, 0.84, 0.76), hair=(0.62, 0.60, 0.58), brows=True, s=0.0),
        ang=dict(preset="man4", robe=(0.96, 0.94, 0.88), skin=(0.76, 0.56, 0.40), hair=(0.62, 0.44, 0.22), beard=False, sash=(0.92, 0.76, 0.36), brows=True, s=0.0),
        n1=dict(preset="woman3", robe=(0.72, 0.46, 0.30), brows=True, s=0.0), n2=dict(preset="man2", robe=(0.36, 0.48, 0.46), brows=True, s=0.0), n3=dict(preset="woman2", robe=(0.60, 0.34, 0.36), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        sh=dict(kind="shiloh", vis=0.0), ls=dict(kind="lampstand", vis=0.0), alt=dict(kind="incense", vis=0.0), ct=dict(kind="court", vis=0.0), loft=dict(kind="loft", vis=0.0), lamp=dict(kind="torch", vis=0.0, args=dict(power=9.0)), bed=dict(kind="lowbed", vis=0.0),
        lgl=dict(kind="glow", vis=0.0, args=dict(power=40.0, r=0.01, count=0, size=0.35)), roomL=dict(kind="glow", x=-0.60, y=-1.2, z=1.55, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.5)),
        lipsZ=dict(kind="lips", vis=0.0), wingsA=dict(kind="wings", vis=0.0), aura=dict(kind="glow", vis=0.0, args=dict(power=16.0, r=0.42, count=40, size=0.3)), crd=dict(kind="cradle", vis=0.0), bab=dict(kind="baby", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=18.0, r=0.4, count=40, size=0.3)),
        gst=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6), (0.88, 7)), s=0.86, gap=0.50)), brd=dict(kind="nameboard", vis=0.0), stoolZ=dict(kind="stool", vis=0.0), smoke=dict(kind="steam", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he asked for proof
        *place("0", "shrine", "zec", "ang", things=("lgl", "wingsA", "aura")), *shrine("0"), *zec("0", -0.58, -0.10, PI2 - 0.45, arms=(-1.2, 0.7), head=(-0.08, 0, 0)), *angel("0", 0.52, 0.05, -PI2 + 0.55), ("1.0", "zec", dict(arms=(-1.6, 0.8)), 0.3),
        *place("m:then-0.12", "court", "zec", things=("lipsZ",)), *temple("m:then-0.12"), *zec("m:then-0.12", 0.0, -0.45, 0.05), *lips("m:then-0.12"), ("m:then+0.5", "zec", dict(arms=(-1.9, 0.6), head=(-0.08, 0, 0)), 0.3), *[(f"m:then+{0.9 + 0.3 * i:.1f}", "zec", dict(arms=(-1.9, 0.75 if i % 2 else 0.45)), 0.28) for i in range(5)],
        # old, and no children
        *place("m:old-0.12", "room", "zec", "eli", things=("roomL", "stoolZ", "crd")), *room("m:old-0.12", 0.55), *thing("m:old-0.12", "stoolZ", -0.50, 0.05), *zec("m:old-0.12", -0.50, 0.0, 0.25, kneel=0.365, z=0.0, arms=(-0.8, 0.0)), *who("m:old-0.12", "eli", 0.52, 0.0, -0.25, s=0.88, arms=(-0.95, -0.32)), ("m:old-0.12", "crd", dict(vis=0.0), 0.04), ("m:wife+0.1", "eli", dict(head=(0.1, 0, 0.3)), 0.4),
        *place("m:never-0.12", "room", "zec", "eli", things=("roomL", "crd", "stoolZ")), *room("m:never-0.12", 0.5), *thing("m:never-0.12", "stoolZ", -0.66, 0.25), *thing("m:never-0.12", "crd", 0.0, -0.40, 0.2, 1.0, 0.06), *zec("m:never-0.12", -0.66, 0.20, 0.50, kneel=0.365, z=0.0, sad=0.8, head=(0.25, 0, 0)), *who("m:never-0.12", "eli", 0.62, 0.20, -0.55, s=0.88, sad=0.8, arms=(-0.95, -0.32), head=(0.25, 0, 0)),
        # there was an angel
        *place("m:day-0.12", "shrine", "zec", things=("lgl", "smoke")), *shrine("m:day-0.12"), ("m:day-0.12", "smoke", dict(vis=1.0, x=0.0, y=0.42, z=0.60, s=0.8), 0.04), *zec("m:day-0.12", -0.52, -0.05, PI2 + 0.35, arms=(-1.4, 0.1), head=(0.1, 0, 0)),
        *angel("m:angel-0.05", 0.60, 0.10, -PI2 + 0.45), ("m:angel-0.05", "ang", dict(vis=1.0), 0.04), ("m:angel+0.1", "zec", dict(face=PI2 - 0.3, x=-0.62, lean=0.12, arms=(-1.8, 0.7), head=(-0.1, 0, 0)), 0.2), *hop("m:angel+0.1", "zec", 1, 0.09, 0.15),
        ("m:dont-0.05", "ang", dict(armR=(-1.5, 0.2), armL=(-0.4, 0.2)), 0.35), ("m:dont+0.4", "zec", dict(lean=0.0, arms=(-0.6, 0.1)), 0.5),
        *place("m:son-0.12", "shrine", "zec", "ang", things=("lgl", "wingsA", "aura", "bab", "gleam")), *shrine("m:son-0.12"), *angel("m:son-0.12", 0.62, 0.10, -PI2 + 0.50, armR=(-1.5, 0.1), armL=(-1.2, 0.2)), *zec("m:son-0.12", -0.64, 0.05, PI2 - 0.50, joy=0.5, arms=(-0.9, 0.3)), *thing("m:son-0.12", "gleam", 0.0, -0.25, 0.0, 0.7, 1.15, lit=0.5), ("m:son-0.12", "bab", dict(vis=1.0, x=0.0, y=-0.25, z=1.02, s=0.02), 0.04), ("m:son+0.5", "bab", dict(s=1.5), 0.35), ("m:son+0.9", "bab", dict(z=1.08), 0.7), ("m:son+1.6", "bab", dict(z=1.02), 0.7), ("m:call+0.2", "zec", dict(head=(-0.05, 0, 0.3)), 0.4),
        # how can I be sure?
        *place("m:how-0.12", "shrine", "zec", things=("lgl",)), *shrine("m:how-0.12"), *zec("m:how-0.12", 0.0, -0.30, 0.30, arms=(-1.2, 0.8), head=(-0.05, 0.12, 0)), ("m:man-0.1", "zec", dict(armR=(-1.9, -0.36), armL=(-0.8, 0.6), head=(0.05, -0.10, 0)), 0.3), *shake("m:how+0.3", "zec", 4, 0.2, 0.2),
        # Gabriel
        *place("m:gab-0.12", "shrine", "ang", things=("lgl", "wingsA", "aura")), *shrine("m:gab-0.12", 0.75), *angel("m:gab-0.12", 0.0, -0.20, 0.0, arms=(-0.6, 0.5)), ("m:gab-0.12", "aura", dict(lit=1.0), 0.04), ("m:stand-0.1", "ang", dict(armR=(-2.7, 0.35)), 0.4), ("m:stand-0.1", "aura", dict(lit=1.6), 0.5),
        *place("m:believe-0.12", "shrine", "ang", "zec", things=("lgl", "wingsA", "aura")), *shrine("m:believe-0.12"), ("m:believe-0.12", "aura", dict(lit=1.0), 0.04), *angel("m:believe-0.12", 0.56, 0.05, -PI2 + 0.50, armR=(-1.5, 0.1)), *zec("m:believe-0.12", -0.60, -0.05, PI2 - 0.50, sad=0.6, head=(0.15, 0, 0)), ("m:word-0.1", "ang", dict(armL=(-1.95, -0.38), armR=(-0.4, 0.2)), 0.3), ("m:word+0.7", "zec", dict(arms=(-1.85, -0.36), head=(-0.05, 0, 0), sad=0.8), 0.25),
        # and nothing
        *place("m:came-0.12", "court", "zec", things=("gst",)), *temple("m:came-0.12"), *thing("m:came-0.12", "gst", 0.10, 0.10, look=0.0), *zec("m:came-0.12", -1.35, -0.55, PI2 - 0.2), *run("m:came-0.05", "zec", -1.35, -0.55, -0.55, -0.55, 1.4, 0.02, 0.3), ("m:wait-0.1", "gst", dict(look=0.35), 0.2), ("m:wait+0.6", "gst", dict(look=0.0), 0.2),
        *place("m:open-0.12", "court", "zec", things=("lipsZ",)), *temple("m:open-0.12"), *zec("m:open-0.12", 0.0, -0.45, 0.0, arms=(-1.4, 0.5)), *lips("m:open-0.12"), ("m:nothing-0.1", "zec", dict(arms=(-1.0, 0.9), head=(0, 0.15, 0)), 0.3), ("m:nothing+0.7", "zec", dict(armR=(-1.95, -0.36), sad=0.6, head=(0.1, -0.1, 0)), 0.3),
        # the baby came
        *place("m:baby-0.12", "room", "eli", "zec", "n1", "n2", "n3", things=("roomL", "bab")), *room("m:baby-0.12", 0.7), *who("m:baby-0.12", "eli", 0.0, -0.10, 0.0, s=0.88, joy=1.0, arms=(-1.05, -0.40), head=(0.15, 0, 0)), *held("m:baby-0.12", "bab", "eli.robe", 0.0, -0.37, 0.64, 1.25), *who("m:baby-0.12", "n1", -0.66, 0.10, 0.60, s=0.86, joy=1.0, arms=(-1.6, 0.2)), *who("m:baby-0.12", "n2", 0.70, 0.10, -0.60, s=0.90, joy=1.0), *who("m:baby-0.12", "n3", -0.34, 0.78, 0.15, s=0.86, joy=1.0), *zec("m:baby-0.12", 0.38, 0.80, -0.15, joy=1.0), *hop("m:baby+0.2", "n1", 3, 0.06, 0.14), ("m:named-0.05", "n2", dict(armL=(-1.9, 0.5), head=(0, 0, 0)), 0.3), ("m:no-0.05", "eli", dict(joy=0.0, head=(0, 0, 0)), 0.12), *shake("m:no+0.05", "eli", 4, 0.3, 0.16), ("m:nobody-0.05", "n1", dict(joy=0.0, arms=(-1.2, 0.8)), 0.3), ("m:nobody+0.1", "n2", dict(joy=0.0, arms=(-1.2, 0.8)), 0.3), ("m:nobody+0.2", "n3", dict(joy=0.0, head=(0, 0.2, 0)), 0.3),
        # his name is John
        *place("m:asked-0.12", "room", "zec", "eli", "n1", "n2", things=("roomL", "bab", "brd")), *room("m:asked-0.12", 0.7), ("m:asked-0.12", "brd", dict(vis=0.0, look=0.0), 0.04), *zec("m:asked-0.12", 0.0, -0.15, 0.0), *who("m:asked-0.12", "eli", 0.68, 0.25, -0.65, s=0.88, arms=(-1.05, -0.40)), *held("m:asked-0.12", "bab", "eli.robe", 0.0, -0.37, 0.64, 1.25), *who("m:asked-0.12", "n1", -0.70, 0.20, 0.75, s=0.86, arms=(-1.2, 0.3)), *who("m:asked-0.12", "n2", -0.40, 0.85, 0.3, s=0.90), ("m:got-0.1", "zec", dict(arms=(-1.15, -0.10)), 0.3), ("m:got+0.1", "brd", dict(vis=1.0, hold="zec.robe", x=0.0, y=-0.40, z=0.58, s=0.08, rx=0.0, rz=0.0), 0.001), ("m:got+0.11", "brd", dict(y=-0.42, z=0.62, s=0.9), 0.22), ("m:got+0.4", "zec", dict(head=(0.3, 0, 0)), 0.3), ("m:got+0.5", "brd", dict(rx=-0.15), 0.3),
        ("m:wrote-0.5", "zec", dict(head=(0.3, 0, 0)), 0.04), ("m:wrote-0.12", "brd", dict(s=1.25, z=0.66, y=-0.50, look=0.0), 0.04), ("m:wrote-0.12", "n2", dict(s=0.0), 0.04), ("m:wrote-0.05", "brd", dict(look=1.0), 2.0), *[(f"m:wrote+{0.0 + 0.18 * i:.2f}", "zec", dict(armR=(-1.15, -0.10 if i % 2 else -0.02)), 0.17) for i in range(11)], ("m:wrote+2.1", "zec", dict(head=(-0.05, 0, 0), joy=0.8), 0.3),
        # he could talk again
        *place("m:right-0.12", "room", "zec", "eli", "n1", "n2", things=("roomL", "lipsZ", "bab", "gleam")), ("m:right-0.12", "brd", dict(vis=0.0, hold=None), 0.04), *room("m:right-0.12", 0.8), *zec("m:right-0.12", 0.0, -0.15, 0.0, joy=1.0, arms=(-2.2, 0.6)), *lips("m:right-0.12"), *thing("m:right-0.12", "gleam", 0.0, 0.1, 0.0, 1.0, 1.35, lit=0.2), *who("m:right-0.12", "eli", 0.72, 0.25, -0.65, s=0.88, joy=1.0, arms=(-1.05, -0.40)), *held("m:right-0.12", "bab", "eli.robe", 0.0, -0.37, 0.64, 1.25), *who("m:right-0.12", "n1", -0.74, 0.20, 0.75, s=0.86, joy=1.0, arms=(-1.8, 0.6)), *who("m:right-0.12", "n2", -0.40, 0.85, 0.3, s=0.90, joy=1.0), *hop("m:right+0.0", "zec", 6, 0.08, 0.15),
        *place("m:first-0.12", "room", "zec", things=("roomL", "lipsZ", "bab", "gleam")), *room("m:first-0.12", 0.7), *zec("m:first-0.12", 0.0, -0.15, 0.0, arms=(-1.05, -0.40), joy=1.0, head=(0.15, 0, 0)), *held("m:first-0.12", "bab", "zec.robe", 0.0, -0.38, 0.64, 1.25), *lips("m:first-0.12"), *thing("m:first-0.12", "gleam", 0.0, 0.1, 0.0, 1.0, 1.45, lit=0.4), ("m:thank-0.3", "zec", dict(head=(-0.28, 0, 0), eyes=0.6), 0.5), ("m:thank-0.3", "gleam", dict(lit=1.3), 0.8),
        # what would you say first?
        *place("b9-0.10", "room", "pip", things=("roomL", "brd")), *room("b9-0.10", 0.7), ("b9-0.10", "brd", dict(vis=1.0, hold=None, x=0.46, y=-0.20, z=0.165, s=0.95, rx=-0.18, rz=-0.12, look=1.0), 0.04), *pip("b9-0.10", -0.32, -0.42, PI2 - 0.35, s=0.72, head=(0.05, 0, 0)), ("b9+1.0", "pip", dict(face=0.10, look=0.2, head=(0, 0, 0)), 0.45),
    ],
    shots=[
        ("m:then-0.12", (0.0, 0.0, 0.92), -90, 5, 4.8, 45, 0.08),
        ("m:old-0.12", (0.0, 0.0, 0.98), -90, 3, 3.8, 45, 0.06),
        ("m:never-0.12", (0.0, 0.0, 0.84), -90, 6, 4.5, 45, 0.05),
        ("m:day-0.12", (0.0, 0.0, 0.68), -90, 9, 4.5, 45, 0.05),
        ("m:dont-0.12", (0.0, 0.1, 0.90), -90, 5, 4.9, 45, 0.05),
        ("m:son-0.12", (0.05, 0.0, 0.98), -90, 4, 4.4, 45, 0.05),
        ("m:how-0.12", (0.0, 0.0, 0.98), -90, 4, 4.4, 45, 0.05),
        ("m:gab-0.12", (0.0, 0.0, 0.94), -90, 4, 3.8, 45, 0.06),
        ("m:believe-0.12", (0.0, 0.0, 1.02), -90, 1, 4.2, 45, 0.05),
        ("m:came-0.12", (0.0, 0.0, 0.94), -90, 5, 4.6, 45, 0.05),
        ("m:open-0.12", (0.0, 0.0, 0.90), -90, 7, 5.0, 45, 0.05),
        ("m:baby-0.12", (0.0, 0.0, 1.00), -90, 3, 3.4, 45, 0.08),
        ("m:no-0.12", (0.02, 0.1, 0.86), -90, 7, 4.8, 45, 0.06),
        ("m:nobody-0.12", (0.0, 0.0, 0.94), -90, 3, 3.2, 45, 0.08),
        ("m:asked-0.12", (0.02, 0.1, 0.86), -90, 7, 4.6, 45, 0.05),
        ("m:wrote-0.12", (0.0, 0.0, 0.90), -90, 5, 4.7, 45, 0.05),
        ("m:right-0.12", (0.0, 0.0, 0.80), -90, 3, 3.3, 45, 0.10),
        ("m:first-0.12", (0.0, 0.0, 0.94), -90, 4, 4.7, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 0.92), -90, 5, 3.9, 45, 0.08),
        (None, (0.06, 0.0, 0.58), -90, 9, 4.0, 45, 0.08),
    ],
    sfx=[("m:angel-0.05", "sparkle.wav", 0.08), ("m:nothing+0.2", "drip.wav", 0.06), ("m:baby-0.05", "ding.wav", 0.07), ("m:wrote+1.9", "ding.wav", 0.06), ("m:right-0.05", "sparkle.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)
