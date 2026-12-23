"""Little Lamb Stories EP68: the hand that wrote on the wall (Daniel 5). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(hall=("hall", "panel"), throne=("hall", "throne"), out=())
WHO = ("king", "pale", "g1", "g2", "w1", "w2", "w3", "dan", "boy", "newk", "pip")
THINGS = ("table", "hand", "crown", "cupK", "cup1", "cup2", "cup3", "chain", "guests", "scale", "gleam", "nl", "fall")
place = places(SETS, WHO, THINGS)
KY, PY = 0.88, 1.62


def machinery(st, t):
    """The letters come one after the other, and the hand writes them; the crown sits where his head is."""
    M, T = stage.Matrix, st.T
    a0, a1, b0, b1 = T("m:start") + 0.25, T("b1-0.12"), T("m:fingers"), T("m:white-0.15")
    pn = st.A["panel"]["root"]
    if t < T("b1-0.10"):
        u = 5.0 * min(1.0, max(0.0, (t - a0) / (a1 - a0)))
    elif t < T("b2-0.10"):
        u = 0.0
    else:
        u = 18.0 * min(1.0, max(0.0, (t - b0) / (b1 - b0)))
    st.P.write_pose(pn, u)
    c = st.state["hand"]
    if c["vis"] >= 0.5:
        x, z = st.P.letter_at(pn, min(17.9, u))
        w = 1.0 if 0 < u < 18 else 0.0
        st.A["hand"]["root"].matrix_world = M.Translation((x + c["x"], PY - 0.06 - (1 - w) * 0.05, z + c["z"] + 0.02 * math.sin(t * 2.2) * (1 - w))) @ M.Scale(max(1e-4, c["s"]), 4)
    c = st.state["crown"]
    if c["vis"] >= 0.5 and c["look"] >= 0.5:
        w = next((n for n in ("king", "pale", "newk") if st.state[n]["s"] > 0.1), None)
        if w:
            st.A["crown"]["root"].matrix_world = st.A[w]["head"].matrix_world @ M.Translation((0, 0.03, 0.262))
    c = st.state["scale"]
    if c["vis"] >= 0.5:
        a = c["look"]
        st.P.balance_pose(st.A["scale"]["root"], a)
        s = c["s"]
        r = st.A["king"]["root"]
        r.location = (c["x"] + s * 0.52 * math.cos(a), c["y"] - 0.035 * s, c["z"] + s * (1.25 - 0.52 * math.sin(a) - 0.545))


def hall(t, **k):
    return thing(t, "hall", 0.0, -0.55) + thing(t, "panel", 0.0, PY)


def court(t):
    return thing(t, "hall", 0.0, -0.55) + thing(t, "throne", 0.0, KY)


def crown(t):
    return thing(t, "crown", 0.0, 0.0, look=1.0)


def cup(t, n, who_, side="R"):
    return held(t, n, f"{who_}.{side}", 0.0, -0.03, 0.03, 1.0)


def knock(t, n, k=16, dt=0.09, a=0.020):
    return [(f"{t}+{dt * i:.2f}", n, dict(rz=0.05 if i % 2 == 0 else -0.05, kneel=0.10 if i % 2 == 0 else 0.03, head=(0.0, 0.05 if i % 2 else -0.05, 0)), dt) for i in range(k)]


EP = dict(
    slug="writing", title="THE WRITING ON THE WALL", ref="Daniel 5",
    verse=["\u201c\u2026weighed in the balances,", "and art found wanting.\u201d"],
    verse_ref="DANIEL 5:27 (KJV)",
    vo=dict(
        text=("In the middle of the party, a hand showed up. Just a hand. And it started writing on the wall.\n"
              "King Belshazzar had a thousand guests. And he was showing off. \"Bring me the gold cups from God's temple!\" And they drank out of them, and cheered for their gods of gold and silver.\n"
              "And then... the fingers. The king's face went white. His knees were knocking together.\n"
              "\"Who can read this? I'll give you a gold chain! I'll make you a ruler!\" Nobody could.\n"
              "So they went and got Daniel. \"Keep your presents,\" he said. \"I'll read it to you anyway. God gives you every breath you take. And you never once thanked him.\"\n"
              "\"It says: Numbered. Weighed. Divided. Your days are numbered. God put you on the scale... and you came up short. And your kingdom goes to somebody else.\"\n"
              "And that very same night, there was a new king.\n"
              "What's one thing you never thanked God for?"),
        beats=["In the middle of", "King Belshazzar had a", "And then... the fingers.", "\"Who can read this?", "So they went and", "\"It says: Numbered. Weighed.", "And that very same", "What's one thing you"],
        marks={"showed": "a hand showed", "just": "Just a hand", "start": "And it started", "show": "And he was showing", "bring": "Bring me", "drank": "And they drank", "cheer": "and cheered", "fingers": "the fingers", "white": "The king's face", "knees": "His knees", "chain": "I'll give you", "ruler": "I'll make you", "nobody": "Nobody could", "keep": "\"Keep your", "read": "I'll read it", "breath": "God gives you", "never": "And you never", "num": "Numbered.", "wei": "Weighed.", "div": "Divided.", "days": "Your days", "scale": "God put you", "short": "and you came", "else": "And your kingdom", "thing": "thing you"},
        hold=3.6),
    music=dict(sad="0", resolve="b7"),
    endcard_at="b7-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "dusk", 0.04), ("m:scale-0.12", "void", 0.04), ("m:else-0.12", "dusk", 0.04), ("b6-0.10", "night", 0.04), ("b7-0.10", "story", 0.04)],
    labels=[("m:num-0.05", "m:wei-0.08", "NUMBERED"), ("m:wei-0.05", "m:div-0.08", "WEIGHED"), ("m:div-0.05", "m:days-0.15", "DIVIDED")],
    clip_ok=[(n, "*") for n in THINGS + ("hall", "panel", "throne")],
    set=dict(road=False, hills=0, stones=0, trees=[], sun=None, clouds=[], clear=[(-2.8, 2.8, -3.0, 3.0)]),
    cast=dict(
        king=dict(preset="king", s=0.0), pale=dict(preset="king", skin=(0.93, 0.90, 0.85), brows=True, s=0.0), newk=dict(preset="king", robe=(0.22, 0.36, 0.30), hair=(0.62, 0.60, 0.56), s=0.0),
        g1=dict(preset="man4", robe=(0.52, 0.30, 0.50), brows=True, s=0.0), g2=dict(preset="woman3", robe=(0.72, 0.44, 0.22), s=0.0), w1=dict(preset="elder", robe=(0.30, 0.26, 0.46), cloth=(0.62, 0.40, 0.56), s=0.0), w2=dict(preset="man3", robe=(0.24, 0.42, 0.46), brows=True, s=0.0), w3=dict(preset="man2", robe=(0.56, 0.44, 0.20), cloth=(0.40, 0.24, 0.40), brows=True, s=0.0),
        dan=dict(preset="elder", robe=(0.88, 0.80, 0.62), cloth=(0.70, 0.60, 0.44), sash=(0.62, 0.22, 0.16), brows=True, s=0.0), boy=dict(preset="boy", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hall=dict(kind="hall", vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throne=dict(kind="throne", vis=0.0), panel=dict(kind="wallpanel", vis=0.0, args=dict(w=2.86, h=1.55, z0=1.04)), hand=dict(kind="lighthand", vis=0.0), table=dict(kind="feast", vis=0.0), crown=dict(kind="crown", vis=0.0),
        cupK=dict(kind="goldcup", vis=0.0), cup1=dict(kind="goldcup", vis=0.0), cup2=dict(kind="goldcup", vis=0.0), cup3=dict(kind="goldcup", vis=0.0), chain=dict(kind="neckchain", vis=0.0), guests=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.42, 7), (0.84, 6)), s=0.70, gap=0.48)), scale=dict(kind="balance", vis=0.0), fall=dict(kind="goldcup", vis=0.0),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), nl=dict(kind="glow", x=0.2, y=-1.3, z=2.2, vis=0.0, args=dict(power=34.0, r=0.01, count=0, size=0.8)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=16.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # a hand shows up
        *place("0", "hall", "king", "g1", "g2", things=("table", "crown", "cup1", "cupK")), *hall("0"), *crown("0"), *thing("0", "table", 0.0, -0.62, 0.0, 0.95), *who("0", "king", 0.0, -0.05, 0.0, joy=0.9, armR=(-1.7, 0.25)), *who("0", "g1", -0.78, 0.0, 0.25, joy=0.9, armL=(-1.6, 0.2)), *who("0", "g2", 0.78, 0.0, -0.25, joy=0.9), *cup("0", "cupK", "king"), *cup("0", "cup1", "g1", "L"),
        *thing("0", "hand", 0.0, 0.0, 0.0, 0.0), *hop("0.05", "g1", 4, 0.06, 0.15), *hop("0.12", "g2", 4, 0.06, 0.15), ("m:showed-0.25", "hand", dict(s=1.35), 0.35), ("m:showed+0.55", "g1", dict(face=PI - 0.35, armL=(-0.4, 0.3), joy=0.0), 0.35), ("m:showed+0.8", "g2", dict(face=PI + 0.35, joy=0.0), 0.35), ("m:just-0.1", "king", dict(face=PI + 0.10, armR=(-0.5, 0.5), joy=0.0), 0.4), ("m:just+0.6", "g2", dict(arms=(-2.2, 0.0)), 0.25),
        # he was showing off
        *place("b1-0.10", "throne", "king", things=("guests", "crown")), *court("b1-0.10"), *thing("b1-0.10", "throne", vis=0.0, x=0.0, y=KY), *crown("b1-0.10"), *thing("b1-0.10", "guests", 0.0, 0.0), *who("b1-0.10", "king", 0.0, -1.10, 0.0, proud=0.8, arms="hips"), ("b1+1.0", "king", dict(arms=(-1.4, 0.85)), 0.35), ("m:show-0.05", "king", dict(arms=(-0.4, 0.55), head=(-0.15, 0, 0.5)), 0.4), ("m:show+0.7", "king", dict(head=(-0.15, 0, -0.5)), 0.4), ("m:show+1.4", "king", dict(arms="hips", head=(-0.18, 0, 0)), 0.3),
        *place("m:bring-0.12", "throne", "king", "boy", things=("crown", "cup1", "cup2")), *court("m:bring-0.12"), *crown("m:bring-0.12"), *who("m:bring-0.12", "king", 0.0, KY + 0.05, 0.0, kneel=0.62, z=0.18, armR=(-1.5, 0.35), armL=(-0.95, 0.12), proud=0.6), *who("m:bring-0.12", "boy", 1.9, -0.10, -PI2 + 0.25, s=0.78, arms=(-1.2, 0.05)), *held("m:bring-0.12", "cup1", "boy.L", 0.0, 0.0, 0.05, 1.05), *held("m:bring-0.12", "cup2", "boy.R", 0.0, 0.0, 0.05, 1.05), ("m:bring+0.45", "king", dict(armR=(-1.15, 0.35)), 0.15), ("m:bring+0.60", "king", dict(armR=(-1.5, 0.35)), 0.15), ("m:bring+0.9", "boy", dict(x=0.55, y=-0.15), 1.5),
        *place("m:drank-0.12", "hall", "king", "g1", "g2", things=("table", "crown", "cup1", "cup2", "cupK")), *hall("m:drank-0.12"), *crown("m:drank-0.12"), *thing("m:drank-0.12", "table", 0.0, -0.62, 0.0, 0.95), *who("m:drank-0.12", "king", 0.0, -0.05, 0.0, armR=(-1.3, 0.05), joy=0.6), *who("m:drank-0.12", "g1", -0.78, 0.0, 0.25, armR=(-1.3, 0.05), joy=0.6), *who("m:drank-0.12", "g2", 0.78, 0.0, -0.25, armL=(-1.3, 0.05), joy=0.6), *cup("m:drank-0.12", "cupK", "king"), *cup("m:drank-0.12", "cup1", "g1"), *cup("m:drank-0.12", "cup2", "g2", "L"),
        ("m:drank+0.0", "king", dict(armR=(-2.05, -0.40), head=(-0.18, 0, 0)), 0.35), ("m:drank+0.1", "g1", dict(armR=(-2.05, -0.40), head=(-0.18, 0, 0)), 0.35), ("m:drank+0.2", "g2", dict(armL=(-2.05, -0.40), head=(-0.18, 0, 0)), 0.35), *[(f"m:cheer+{-0.1 + 0.03 * i:.2f}", n, {ch: (-2.65, 0.30), "head": (0, 0, 0), "joy": 1.0}, 0.25) for i, (n, ch) in enumerate((("king", "armR"), ("g1", "armR"), ("g2", "armL")))], *[k for i, n in enumerate(("king", "g1", "g2")) for k in hop(f"m:cheer+{0.15 + 0.05 * i:.2f}", n, 7, 0.07, 0.14)],
        # the fingers
        *place("b2-0.10", "hall", things=("hand",)), *hall("b2-0.10"), *thing("b2-0.10", "hand", 0.0, 0.0, 0.0, 1.45),
        # his face went white, his knees
        *place("m:white-0.12", "hall", "king", things=("crown", "cupK")), *hall("m:white-0.12"), *crown("m:white-0.12"), *who("m:white-0.12", "king", 0.0, -0.45, 0.0, armR=(-1.35, 0.15), sad=0.4), *cup("m:white-0.12", "cupK", "king"), ("m:white+0.75", "king", dict(s=0.0), 0.04), *who("m:white+0.75", "pale", 0.0, -0.45, 0.0, armR=(-1.35, 0.15), sad=0.9), ("m:white+0.75", "cupK", dict(hold="pale.R"), 0.04),
        *place("m:knees-0.12", "hall", "pale", things=("crown", "fall")), *hall("m:knees-0.12"), *crown("m:knees-0.12"), *who("m:knees-0.12", "pale", 0.0, -0.45, 0.0, arms=(-1.75, -0.40), sad=1.0), *thing("m:knees-0.12", "fall", 0.26, -0.80, 0.0, 1.0, 0.75), ("m:knees-0.05", "fall", dict(z=0.08, x=0.42, ry=1.6), 0.35), *knock("m:knees+0.0", "pale", 22),
        # who can read this?
        *place("b3-0.10", "hall", "pale", "w1", "w2", "w3", things=("crown", "chain")), *hall("b3-0.10"), *crown("b3-0.10"), *who("b3-0.10", "pale", -0.92, -0.75, PI2 + 0.45, armR=(-0.6, 0.2), armL=(-1.9, 0.35), sad=0.5), *who("b3-0.10", "w1", 0.10, 0.10, PI - 0.15), *who("b3-0.10", "w2", 0.74, 0.05, PI + 0.1, armR=(-2.35, 0.05)), *who("b3-0.10", "w3", 1.28, -0.30, PI + 0.3), *held("b3-0.10", "chain", "pale.L", vis=0.0), ("b3+0.6", "w1", dict(head=(-0.1, 0.3, 0)), 0.4), ("b3+0.9", "w3", dict(head=(-0.1, -0.3, 0)), 0.4),
        *place("m:chain-0.12", "hall", "pale", things=("crown", "chain")), *hall("m:chain-0.12"), *crown("m:chain-0.12"), *who("m:chain-0.12", "pale", 0.0, -0.45, 0.10, armR=(-1.65, 0.20), armL=(-0.6, 0.3), sad=0.4), *held("m:chain-0.12", "chain", "pale.R", 0.0, -0.05, -0.22, 1.05), ("m:chain+0.5", "pale", dict(armR=(-1.95, 0.20)), 0.25), ("m:chain+0.9", "pale", dict(armR=(-1.65, 0.20)), 0.25), ("m:ruler-0.05", "pale", dict(armL=(-1.6, 0.75), head=(0, 0, 0.2)), 0.3), *hop("m:ruler+0.2", "pale", 2, 0.05, 0.13),
        *place("m:nobody-0.12", "hall", "w1", "w2", "w3", things=("crown",)), *hall("m:nobody-0.12"), ("m:nobody-0.12", "crown", dict(vis=0.0), 0.04), *who("m:nobody-0.12", "w1", -0.70, -0.40, 0.25, sad=0.3), *who("m:nobody-0.12", "w2", 0.0, -0.30, 0.0, sad=0.3), *who("m:nobody-0.12", "w3", 0.70, -0.40, -0.25, sad=0.3), *[k for i, n in enumerate(("w1", "w2", "w3")) for k in ((f"m:nobody+{0.12 * i:.2f}", n, dict(arms=(-0.95, 0.80), head=(0, 0.28 if i % 2 == 0 else -0.28, 0), z=0.03), 0.22), (f"m:nobody+{0.55 + 0.1 * i:.2f}", n, dict(arms=(-0.3, 0.3), z=0.0), 0.3))],
        # Daniel
        *place("b4-0.10", "hall", "dan", "pale", things=("crown", "chain")), *hall("b4-0.10"), *crown("b4-0.10"), *who("b4-0.10", "pale", -0.62, -0.40, PI2 - 0.40, sad=0.5), *who("b4-0.10", "dan", 1.75, -0.35, -PI2 + 0.40), ("b4-0.02", "dan", dict(x=0.62), 1.6), *held("b4-0.10", "chain", "pale.L", 0.0, -0.05, -0.20, 1.0), ("m:keep-0.7", "pale", dict(armL=(-1.55, 0.05)), 0.4), ("m:keep-0.05", "dan", dict(armR=(-1.20, 0.10)), 0.25), *shake("m:keep+0.2", "dan", 5, 0.22, 0.13), ("m:keep+1.0", "pale", dict(armL=(-0.6, 0.1)), 0.4), ("m:read-0.1", "dan", dict(armR=(-0.3, 0.2), armL=(-0.3, 0.2)), 0.35),
        *place("m:breath-0.12", "hall", "dan"), *hall("m:breath-0.12"), *who("m:breath-0.12", "dan", 0.0, -0.45, -0.30, arms=(-0.7, 0.35)), ("m:breath+0.1", "dan", dict(armR=(-2.5, 0.25), head=(-0.12, 0, 0)), 0.45), ("m:breath+1.4", "dan", dict(armR=(-1.55, -0.45), head=(0, 0, 0)), 0.4), ("m:never+0.1", "dan", dict(armR=(-1.35, 0.30), sad=0.35), 0.35), *shake("m:never+0.5", "dan", 4, 0.20, 0.16),
        # numbered, weighed, divided
        *place("b5-0.10", "hall", "dan", "pale", things=("crown",)), *hall("b5-0.10"), *crown("b5-0.10"), *who("b5-0.10", "dan", 0.74, -0.10, PI + 0.35, armR=(-2.30, 0.30)), *who("b5-0.10", "pale", -0.80, -0.15, PI - 0.35, sad=0.6), ("m:wei-0.1", "dan", dict(armR=(-2.05, 0.30)), 0.25), ("m:div-0.1", "dan", dict(armR=(-1.80, 0.30)), 0.25), ("m:days-0.1", "dan", dict(face=-PI2 + 0.2, armR=(-0.4, 0.2)), 0.4), ("m:days+0.3", "pale", dict(face=PI2 - 0.4, arms=(-1.6, -0.4)), 0.4),
        *place("m:scale-0.12", "out", "king", things=("scale", "crown", "nl")), *thing("m:scale-0.12", "scale", 0.0, -0.20, 0.0, 1.05, look=0.30), *crown("m:scale-0.12"), ("m:scale-0.12", "nl", dict(vis=1.0, lit=1.4), 0.04), *who("m:scale-0.12", "king", 0.5, -0.2, -0.25, s=0.34, z=0.5, joy=0.4), ("m:short-0.25", "scale", dict(look=-0.42), 0.7), ("m:short+0.35", "scale", dict(look=-0.34), 0.25), ("m:short+0.0", "king", dict(arms=(-1.7, 0.8), joy=0.0, sad=0.8), 0.25),
        *place("m:else-0.12", "hall", "pale", things=("crown",)), *hall("m:else-0.12"), *who("m:else-0.12", "pale", 0.0, -0.45, 0.0, sad=0.8, arms=(-0.4, 0.3)), *thing("m:else-0.12", "crown", 0.0, -0.42, 0.0, 0.92, 1.135), ("m:else+0.55", "crown", dict(z=1.62, x=0.10), 0.5), ("m:else+0.6", "pale", dict(head=(-0.35, 0, 0), arms=(-2.2, 0.35)), 0.35), ("m:else+1.1", "crown", dict(x=1.7, z=1.95), 0.8), ("m:else+1.2", "pale", dict(head=(-0.2, 0, 0.6)), 0.4),
        # a new king
        *place("b6-0.10", "throne", "newk", "g1", "g2", things=("crown", "nl")), *court("b6-0.10"), ("b6-0.10", "nl", dict(vis=1.0, lit=1.0), 0.04), *crown("b6-0.10"), *who("b6-0.10", "newk", 0.0, KY + 0.05, 0.0, kneel=0.62, z=0.18, arms=(-0.95, 0.12)), *who("b6-0.10", "g1", -0.80, -0.05, PI - 0.45), *who("b6-0.10", "g2", 0.80, -0.05, PI + 0.45), ("b6+0.9", "g1", dict(lean=-0.5), 0.5), ("b6+1.0", "g2", dict(lean=-0.5), 0.5),
        # what's one thing you never thanked God for?
        *place("b7-0.10", "hall", "pip", things=("gleam",)), *hall("b7-0.10"), *pip("b7-0.10", 0.0, -0.45, PI - 0.55, s=0.74), *thing("b7-0.10", "gleam", 0.0, 0.2, 0.0, 1.2, 1.5, lit=0.5), ("m:thing-0.2", "pip", dict(face=0.10, look=0.2), 0.5), *hop("m:thing+1.6", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 1.32), -90, 4, 6.0, 45, 0.14),
        ("m:bring-0.12", (0.0, -0.2, 0.92), -90, 9, 5.2, 45, 0.12),
        ("m:drank-0.12", (0.22, 0.2, 0.92), -90, 6, 5.2, 45, 0.08),
        ("b2-0.10", (0.0, -0.1, 0.92), -90, 7, 4.8, 45, 0.10),
        ("m:white-0.12", (0.02, 1.0, 1.80), -90, 2, 4.2, 45, 0.12),
        ("m:knees-0.12", (0.02, -0.3, 1.10), -90, 3, 2.5, 45, 0.08),
        ("b3-0.10", (0.05, -0.3, 0.62), -90, 6, 3.7, 45, 0.06),
        ("m:chain-0.12", (0.05, 0.0, 1.32), -90, 4, 6.0, 45, 0.10),
        ("m:nobody-0.12", (0.05, -0.3, 0.92), -90, 4, 3.5, 45, 0.06),
        ("b4-0.10", (0.0, -0.2, 0.90), -90, 5, 4.6, 45, 0.05),
        ("m:breath-0.12", (0.0, -0.2, 0.92), -90, 5, 4.4, 45, 0.10),
        ("b5-0.10", (0.0, -0.3, 0.98), -90, 3, 3.0, 45, 0.12),
        ("m:scale-0.12", (0.0, 0.2, 1.36), -90, 4, 5.0, 45, 0.10),
        ("m:else-0.12", (0.05, -0.1, 0.86), -90, 4, 4.0, 45, 0.08),
        ("b6-0.10", (0.05, -0.2, 1.10), -90, 3, 3.4, 45, 0.06),
        ("b7-0.10", (0.0, 0.3, 0.98), -90, 5, 5.4, 45, 0.14),
        (None, (0.0, 0.2, 1.05), -90, 4, 5.2, 45, 0.08),
    ],
    sfx=[("m:showed-0.25", "sparkle.wav", 0.12), ("m:start+0.2", "drip.wav", 0.05), ("m:bring+0.45", "stomp.wav", 0.06), ("m:cheer-0.05", "crowd_shout.wav", 0.09), ("m:cheer+0.1", "clink.wav", 0.10), ("m:fingers+0.0", "sparkle.wav", 0.10), ("m:white+0.72", "boing.wav", 0.07), ("m:knees+0.0", "knock.wav", 0.10), ("m:knees+0.28", "clonk.wav", 0.09), ("m:chain+0.0", "ding.wav", 0.05), ("m:nobody+0.0", "boing.wav", 0.05), ("m:num+0.0", "clonk_big.wav", 0.07), ("m:wei+0.0", "clonk_big.wav", 0.07), ("m:div+0.0", "clonk_big.wav", 0.07), ("m:short-0.2", "slide-down.wav", 0.06), ("m:else+0.55", "zip-up.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)
