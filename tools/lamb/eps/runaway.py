"""Little Lamb Stories EP140: the letter (Philemon 1:8-19). Slavery is called what it is, gently: one man told another "you belong to me"."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(road=("rkA", "ol"), house=("hf",), jail=("cll",), out=())
WHO = ("one", "phi", "pau", "pip")
THINGS = ("ltr", "opn", "tbl", "sck", "prs", "strs", "moonA", "warm", "gl", "blk", "heartA", "nmP", "lmp", "fl1")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["hf"]["vis"] > 0.5:
        st.P.housefront_pose(st.A["hf"]["root"], st.state["hf"]["ry"])
        st.A["hf"]["root"].rotation_euler = (0, 0, 0)


def road(t):
    return thing(t, "rkA", -1.35, 2.0, 0.4, 1.1) + thing(t, "ol", 1.30, 2.1, 0.0, 1.2)


def house(t, open_=0.0):
    """ry = how far the door stands open."""
    return thing(t, "hf", 0.0, 0.80, ry=open_)


def jail(t):
    return thing(t, "cll", 0.0, 0.0) + [(t, "warm", dict(vis=1.0), 0.04)]


EP = dict(
    slug="runaway", title="THE LETTER", ref="Philemon",
    verse=["\u201cNot now as a servant,", "but above a servant,", "a brother beloved\u2026\u201d"],
    verse_ref="PHILEMON 1:16 (KJV)",
    vo=dict(
        text=("He ran away. And now, he had to carry this letter back.\n"
              "His name was Onesimus. And he was a slave. That means, that another man said, \"You belong to me.\"\n"
              "So he ran. And far away, he met an old man in prison. And that was Paul. And Paul told him about Jesus. And he was like a son to him.\n"
              "But Paul knew the other man, too. So he wrote him a letter. And he gave it to Onesimus.\n"
              "Can you imagine that walk? And do you know what it said?\n"
              "\"Take him back. But not as a slave. As a brother.\"\n"
              "\"Open the door for him, the way that you'd open it for me.\"\n"
              "\"And if he owes you anything... I'll pay it. I'm writing this with my own hand. Paul.\"\n"
              "And the Bible never tells us what happened, when the door opened. But somebody kept that letter. And we can still read it.\n"
              "Who needs a letter like that... from you?"),
        beats=["He ran away. And", "His name was Onesimus.", "So he ran. And", "But Paul knew the", "Can you imagine that", "\"Take him back. But", "\"Open the door for", "\"And if he owes", "And the Bible never", "Who needs a letter"],
        marks={"now": "And now, he had", "slave": "And he was a slave", "belong": "\"You belong", "far": "And far away", "that": "And that was Paul", "son": "And he was like", "wrote": "So he wrote", "gave": "And he gave it", "what": "And do you know", "not": "But not as", "bro": "As a brother", "open": "\"Open the door", "pay": "I'll pay it", "hand": "with my own hand", "paul": "Paul.\"", "door": "when the door", "kept": "But somebody kept", "read": "And we can still", "from": "from you"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:bro"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:belong-0.12", "dusk", 0.04), ("b2-0.10", "night", 0.04), ("b4-0.10", "morning", 0.04), ("m:what-0.12", "story", 0.04), ("b8-0.10", "dusk", 0.04), ("m:kept-0.12", "story", 0.04)],
    labels=[("m:not+0.0", "m:bro-0.15", "NOT AS A SLAVE."), ("m:bro+0.0", "b6-0.25", "AS A BROTHER.")],
    clip_ok=[(n, "*") for n in THINGS + ("rkA", "ol", "hf", "cll")],
    touch=[("one", "pau"), ("one", "phi")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        one=dict(preset="man4", robe=(0.24, 0.42, 0.44), hair=(0.14, 0.09, 0.06), beard=False, brows=True, s=0.0), phi=dict(preset="man1", robe=(0.46, 0.18, 0.28), brows=True, s=0.0), pau=dict(preset="elder", robe=(0.34, 0.42, 0.50), cloth=None, brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rkA=dict(kind="rocks", vis=0.0), ol=dict(kind="olive", vis=0.0), hf=dict(kind="housefront", vis=0.0), cll=dict(kind="cell", vis=0.0), ltr=dict(kind="rolledletter", vis=0.0), opn=dict(kind="rolledletter", vis=0.0, args=dict(open_=True)), tbl=dict(kind="plaintable", vis=0.0), sck=dict(kind="sack", vis=0.0), prs=dict(kind="pouch", vis=0.0), strs=dict(kind="stars", vis=0.0), moonA=dict(kind="moon", vis=0.0), gl=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.5, count=44, size=0.4)), blk=dict(kind="block", vis=0.0), heartA=dict(kind="heart", vis=0.0), nmP=dict(kind="word", vis=0.0, args=dict(text="PAUL", size=0.32, col=(0.80, 0.50, 0.12), glow=0.15)), lmp=dict(kind="oillamp", vis=0.0), fl1=dict(kind="flame", vis=0.0, args=dict(power=8.0)),
        warm=dict(kind="glow", x=0.0, y=-1.5, z=1.75, vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.8)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he ran away; now he had to carry this letter back
        *place("0", "road", "one", things=("ltr",)), *road("0"), *who("0", "one", -1.5, 0.05, PI2 - 0.2, arms=(-1.4, 0.5), sad=0.4), ("0.05", "one", dict(x=-0.05), 1.0), ("0.01", "ltr", dict(vis=0.0), 0.01), ("1.2", "one", dict(face=0.0, arms="down"), 0.35), *held("m:now-0.1", "ltr", "one.robe", 0.0, -0.36, 0.58, 0.12), ("m:now-0.059", "ltr", dict(y=-0.36, z=0.60, s=1.5), 0.22), ("m:now-0.1", "one", dict(arms=(-1.05, -0.22), head=(0.28, 0, 0)), 0.3),
        # his name was Onesimus, and he was a slave
        *place("b1-0.10", "road", "one", things=("sck",)), *road("b1-0.10"), *who("b1-0.10", "one", -0.65, 0.0, PI2 - 0.45, arms="carry", sad=0.6, head=(0.12, 0, 0)), *held("b1-0.10", "sck", "one.robe", 0.0, -0.36, 0.42, 1.05), ("b1-0.05", "one", dict(x=0.20), 3.6), ("m:slave+0.0", "one", dict(head=(0.35, 0, 0)), 0.5),
        *place("m:belong-0.12", "house", "one", "phi"), *house("m:belong-0.12"), *who("m:belong-0.12", "phi", 0.46, 0.0, -PI2 + 0.55, armR=(-1.5, 0.05)), *who("m:belong-0.12", "one", -0.42, 0.0, PI2 - 0.6, sad=1.0, head=(0.35, 0, 0)),
        # so he ran, and he met an old man in prison
        *place("b2-0.10", "road", "one", things=("strs", "moonA", "warm")), *road("b2-0.10"), *thing("b2-0.10", "strs", 0.0, 6.0), *thing("b2-0.10", "moonA", -0.6, 4.4, 0.0, 1.1, 2.9), *who("b2-0.10", "one", -1.4, 0.0, PI2 - 0.3, arms=(-1.4, 0.5)), ("b2-0.05", "one", dict(x=1.5), 1.6),
        *place("m:far-0.12", "jail", "one", "pau"), *jail("m:far-0.12"), *who("m:far-0.12", "pau", 0.42, 0.25, -0.75, kneel=0.5), *who("m:far-0.12", "one", -1.35, 0.10, PI2 - 0.4), ("m:far-0.05", "one", dict(x=-0.46), 1.2), ("m:that-0.1", "pau", dict(armR=(-1.3, 0.3), joy=0.6), 0.35), ("m:that+0.9", "one", dict(kneel=0.5), 0.4), ("m:that+1.2", "pau", dict(armL=(-2.3, 0.2)), 0.35), ("m:son-0.1", "pau", dict(armR=(-1.25, 0.05), armL="down", x=0.34), 0.4), ("m:son+0.2", "one", dict(joy=1.0), 0.3),
        # so he wrote a letter
        *place("b3-0.10", "jail", "pau", things=("tbl", "lmp", "fl1", "opn")), *jail("b3-0.10"), *who("b3-0.10", "pau", 0.0, 0.55, 0.0), *thing("b3-0.10", "tbl", 0.0, -0.05, 0.0, 1.0), *thing("b3-0.10", "lmp", 0.52, -0.02, 0.0, 1.5, 0.498), *thing("b3-0.10", "fl1", 0.52, -0.18, 0.0, 1.2, 0.52), ("b3+0.2", "pau", dict(armL=(-2.05, -0.22)), 0.3),
        *thing("b3-0.10", "opn", -0.05, -0.08, 0.10, 0.80, 0.475, rx=-PI2), ("m:wrote-0.25", "pau", dict(armL=(-0.9, 0.1), armR=(-0.95, -0.15), head=(0.35, 0, 0), lean=0.12), 0.3), *[(f"m:wrote+{0.15 + 0.16 * i:.2f}", "pau", dict(armR=(-0.95 - 0.05 * (i % 2), -0.15 + 0.14 * (i % 2))), 0.14) for i in range(9)],
        *place("m:gave-0.12", "jail", "pau", "one", things=("ltr",)), *jail("m:gave-0.12"), *who("m:gave-0.12", "pau", 0.44, 0.05, -PI2 + 0.55, armR=(-1.45, 0.05)), *who("m:gave-0.12", "one", -0.44, 0.05, PI2 - 0.55, armL=(-0.9, 0.05)), *held("m:gave-0.12", "ltr", "pau.R", 0.0, -0.05, 0.03, 1.3), ("m:gave+0.3", "one", dict(armL=(-1.45, 0.05)), 0.35), ("m:gave+0.75", "ltr", dict(hold="one.L"), 0.04), ("m:gave+0.8", "one", dict(armL=(-1.0, 0.1)), 0.3), ("m:gave+0.8", "pau", dict(armR=(-0.7, 0.2)), 0.3),
        # can you imagine that walk?
        *place("b4-0.10", "road", "one", things=("ltr",)), *road("b4-0.10"), *who("b4-0.10", "one", -0.9, 0.10, PI2 - 0.35, arms=(-0.95, -0.12), sad=0.5, head=(0.22, 0, 0)), *held("b4-0.10", "ltr", "one.robe", 0.0, -0.36, 0.60, 1.4), ("b4-0.05", "one", dict(x=0.35), 3.0),
        *place("m:what-0.12", "road", "one", things=("ltr",)), *road("m:what-0.12"), *who("m:what-0.12", "one", 0.0, 0.0, 0.0, s=1.02, arms=(-1.05, -0.22), head=(0.28, 0, 0)), *held("m:what-0.12", "ltr", "one.robe", 0.0, -0.36, 0.66, 1.6), ("m:what+0.6", "one", dict(head=(0, 0, 0)), 0.3),
        # not as a slave. As a brother.
        *place("b5-0.10", "road", things=("opn",)), *road("b5-0.10"), *thing("b5-0.10", "opn", 0.0, -0.10, 0.0, 2.3, 0.78),
        ("m:not+0.0", "opn", dict(rz=0.05), 0.25), ("m:bro+0.0", "opn", dict(s=2.5, rz=0.0), 0.2), *thing("m:bro+0.05", "heartA", 0.0, -0.24, 0.0, 0.05, 0.50), ("m:bro+0.1", "heartA", dict(s=0.95), 0.25),
        # open the door for him
        *place("b6-0.10", "house", "phi", things=("opn",)), *house("b6-0.10", 0.0), *who("b6-0.10", "phi", 0.0, -0.10, 0.0, s=1.0, arms=(-1.10, -0.10), head=(0.25, 0, 0)), *held("b6-0.10", "opn", "phi.robe", 0.0, -0.40, 0.62, 1.0, rz=PI), ("m:open+0.1", "phi", dict(head=(0, 0, 0)), 0.3), ("m:open+0.8", "phi", dict(face=0.5, x=-0.42), 0.6), ("m:open+0.6", "hf", dict(ry=1.0), 1.0),
        # I'll pay it. Paul.
        *place("b7-0.10", "jail", "pau", things=("prs",)), *jail("b7-0.10"), *who("b7-0.10", "pau", 0.0, 0.05, 0.0, s=1.02, armL=(-1.3, 0.2)), *held("b7-0.10", "prs", "pau.L", 0.0, -0.05, 0.02, 1.5), ("m:pay-0.1", "pau", dict(armL=(-1.6, 0.35), armR=(-1.9, -0.32)), 0.3),
        *place("m:hand-0.75", "jail", "pau", things=("tbl", "opn", "lmp", "fl1")), *jail("m:hand-0.75"), *who("m:hand-0.75", "pau", 0.0, 0.55, 0.0, armL=(-0.9, 0.1), armR=(-0.95, -0.15), head=(0.35, 0, 0), lean=0.12), *thing("m:hand-0.75", "tbl", 0.0, -0.05, 0.0, 1.0), *thing("m:hand-0.75", "opn", -0.05, -0.08, 0.10, 0.80, 0.475, rx=-PI2), *thing("m:hand-0.75", "lmp", 0.52, -0.02, 0.0, 1.5, 0.498), *thing("m:hand-0.75", "fl1", 0.52, -0.18, 0.0, 1.2, 0.52), *[(f"m:hand+{-0.6 + 0.16 * i:.2f}", "pau", dict(armR=(-0.95 - 0.05 * (i % 2), -0.15 + 0.14 * (i % 2))), 0.14) for i in range(9)], *thing("m:paul-0.05", "nmP", -0.36, 0.20, 0.0, 0.05, 1.52), ("m:paul+0.0", "nmP", dict(s=1.0), 0.22), ("m:paul+0.0", "pau", dict(head=(0, 0, 0), arms="down", joy=0.6), 0.3),
        # the Bible never tells us what happened when the door opened
        *place("b8-0.10", "house", "one", things=("ltr",)), *house("b8-0.10", 0.0), *who("b8-0.10", "one", -0.10, -0.55, PI - 0.25, armR=(-0.9, 0.05)), *held("b8-0.10", "ltr", "one.R", 0.0, -0.05, 0.03, 1.3), ("b8+0.9", "one", dict(armL=(-1.9, 0.05)), 0.25), *[(f"b8+{1.2 + 0.24 * i:.2f}", "one", dict(armL=(-1.65 if i % 2 else -1.9, 0.05)), 0.11) for i in range(5)], ("m:door-0.1", "one", dict(armL="down"), 0.3), ("m:door+0.1", "hf", dict(ry=0.75), 1.0),
        *place("m:kept-0.12", "road", things=("opn", "gl")), *road("m:kept-0.12"), *thing("m:kept-0.12", "opn", 0.0, -0.10, 0.0, 2.1, 0.74), *thing("m:kept-0.12", "gl", 0.0, -0.35, 0.0, 0.0, 0.85), ("m:read-0.2", "gl", dict(s=1.0), 0.5),
        # who needs a letter like that from you?
        *place("b9-0.10", "road", "pip", things=("ltr",)), *road("b9-0.10"), *thing("b9-0.10", "ltr", -0.50, -0.42, 0.35, 1.9, 0.064), *pip("b9-0.10", 0.10, -0.30, -0.7, s=0.75), ("m:from-0.4", "pip", dict(face=0.0), 0.3), *nod("m:from+0.2", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.98), -90, 5, 4.2, 45, 0.06),
        ("m:belong-0.12", (0.0, 0.1, 0.90), -90, 6, 4.3, 45, 0.05),
        ("b2-0.10", (0.0, 0.0, 0.94), -90, 5, 4.2, 45, 0.05),
        ("m:far-0.12", (0.0, 0.1, 1.06), -90, 5, 4.8, 45, 0.03),
        ("b3-0.10", (0.0, 0.1, 0.88), -90, 6, 4.4, 45, 0.06),
        ("m:gave-0.12", (0.0, 0.2, 0.86), -90, 9, 4.3, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 0.92), -90, 5, 3.9, 45, 0.05),
        ("m:what-0.12", (0.0, 0.1, 1.04), -90, 6, 5.4, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.94), -90, 5, 3.6, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.92), -90, 5, 3.9, 45, 0.05),
        ("b7-0.10", (0.0, 0.1, 0.96), -90, 5, 4.4, 45, 0.05),
        ("m:hand-0.75", (0.0, 0.0, 0.92), -90, 5, 3.9, 45, 0.05),
        ("b8-0.10", (0.0, 0.2, 0.94), -90, 8, 4.3, 45, 0.05),
        ("m:kept-0.12", (0.0, 0.2, 0.94), -90, 5, 4.6, 45, 0.06),
        ("b9-0.10", (0.0, 0.0, 0.84), -90, 6, 4.0, 45, 0.06),
        (None, (0.0, 0.0, 0.62), -90, 8, 4.1, 45, 0.06),
    ],
    sfx=[("m:gave+0.75", "sparkle.wav", 0.04), ("m:bro+0.1", "sparkle.wav", 0.08), ("m:pay+0.0", "clink.wav", 0.06), ("m:paul+0.0", "ding.wav", 0.06), *[(f"b8+{1.2 + 0.48 * i:.2f}", "knock.wav", 0.05) for i in range(1)], ("m:read-0.1", "sparkle.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)
