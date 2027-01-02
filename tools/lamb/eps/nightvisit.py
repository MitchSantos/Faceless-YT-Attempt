"""Little Lamb Stories EP136: Nicodemus comes at night (John 3; 19:39). Family-friendly: three empty crosses on a hill far away, nothing else is shown."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(street=("hA", "hB", "strs"), room=("lft", "wl1"), roof=("ol", "strs"), hillA=("crs",), out=())
WHO = ("nic", "jes", "f1", "f2", "pip")
THINGS = ("lmp", "fl1", "qA", "wnd", "moonA", "heartA", "earth", "sckA", "warm", "gl")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["wnd"]["vis"] > 0.5:                     # the wind blows from left to right
        for o in st.family(st.A["wnd"]["root"]):
            if "ph" in o:
                u = (o["ph"] + t * o["v"] * 0.34) % 1.0
                o.location = (-3.0 + 6.0 * u, o["y"], o["z"] + 0.10 * math.sin(9 * u + 6 * o["ph"]))
                o.rotation_euler.y = o["s"] * 9.0 * t


def street(t):
    return thing(t, "hA", -1.05, 2.0, 0.28, 1.45) + thing(t, "hB", 1.35, 2.5, -0.30, 1.35) + thing(t, "strs", 0.0, 6.0) + [(t, "warm", dict(vis=1.0), 0.04)]


def room(t):
    return thing(t, "lft", 0.0, 0.3) + thing(t, "wl1", -1.02, 1.32, 0.0, 1.0, 1.28) + [(t, "warm", dict(vis=1.0), 0.04)]


def roof(t):
    return thing(t, "ol", 1.05, 1.6, 0.0, 1.35) + thing(t, "strs", 0.0, 6.0) + [(t, "warm", dict(vis=1.0), 0.04)]


def light(t, n):
    return held(t, "lmp", n, 0.0, -0.05, 0.03, 1.5) + held(t, "fl1", n, 0.0, -0.21, 0.09, 1.3)


EP = dict(
    slug="nightvisit", title="HE CAME AT NIGHT", ref="John 3",
    verse=["\u201cFor God so loved the world,", "that he gave his", "only begotten Son\u2026\u201d"],
    verse_ref="JOHN 3:16 (KJV)",
    vo=dict(
        text=("He waited until it was dark. And then, he went to see Jesus.\n"
              "His name was Nicodemus. And he was an important teacher. And maybe he didn't want anybody to see him.\n"
              "And Jesus told him, \"You have to be born again.\"\n"
              "\"What? But I'm old! How can I be born again? Do I climb back inside my mother?\" He really asked that.\n"
              "And Jesus said, \"Listen to the wind. You can hear it. But you can't see where it comes from, or where it goes.\"\n"
              "\"That's what it's like, when God makes somebody new.\"\n"
              "And that night, in the dark, he told him the words that the whole world knows now. \"God loved the world so much, that he gave his only Son.\"\n"
              "And later, on the day when all of Jesus' friends were afraid... Nicodemus came back.\n"
              "And this time, he didn't wait until it was dark.\n"
              "What would you ask him, if nobody was watching?"),
        beats=["He waited until it", "His name was Nicodemus.", "And Jesus told him,", "\"What? But I'm old!", "And Jesus said, \"Listen", "\"That's what it's like,", "And that night, in", "And later, on the", "And this time, he", "What would you ask"],
        marks={"went": "And then, he went", "teacher": "important teacher", "maybe": "And maybe", "born": "\"You have to be", "what": "\"What?", "old": "But I'm old", "how": "How can I", "climb": "Do I climb", "really": "He really asked", "wind": "\"Listen to", "hear": "You can hear", "where": "where it comes from", "goes": "or where it goes", "new": "makes somebody new", "words": "the words that", "world": "\"God loved", "gave": "that he gave", "afraid": "were afraid", "back": "Nicodemus came back", "this": "And this time", "wait": "he didn't wait", "ask": "What would you ask", "watch": "nobody was watching"},
        hold=3.6),
    music=dict(sad="b7", resolve="m:back"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "night", 0.04), ("b7-0.10", "dusk", 0.04), ("b8-0.10", "story", 0.04), ("b9-0.10", "night", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("hA", "hB", "strs", "lft", "wl1", "ol", "crs")],
    touch=[("nic", "jes"), ("f1", "f2")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        nic=dict(preset="elder", robe=(0.30, 0.16, 0.34), cloth=(0.84, 0.76, 0.60), beard_col=(0.52, 0.48, 0.44), sash=(0.80, 0.60, 0.24), brows=True, s=0.0), jes=dict(preset="jesus", s=0.0), f1=dict(preset="man3", brows=True, s=0.0), f2=dict(preset="man2", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), strs=dict(kind="stars", vis=0.0), lft=dict(kind="loft", vis=0.0), wl1=dict(kind="walllamp", vis=0.0, args=dict(power=11.0)), ol=dict(kind="olive", vis=0.0), crs=dict(kind="cross", vis=0.0), lmp=dict(kind="oillamp", vis=0.0), fl1=dict(kind="flame", vis=0.0, args=dict(power=9.0)), qA=dict(kind="word", vis=0.0, args=dict(text="???", size=0.46, col=(0.62, 0.08, 0.05), glow=0.12)), wnd=dict(kind="windbits", vis=0.0, args=dict(count=34)), moonA=dict(kind="moon", vis=0.0), heartA=dict(kind="heart", vis=0.0), earth=dict(kind="globe", vis=0.0), sckA=dict(kind="sack", vis=0.0),
        warm=dict(kind="glow", x=0.0, y=-1.5, z=1.75, vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.8)), gl=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.5, count=44, size=0.4)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he waited until it was dark
        *place("0", "street", "nic", things=("lmp", "fl1")), *street("0"), *who("0", "nic", -0.70, 0.0, PI2 - 0.55, armL=(-1.25, 0.12)), *light("0", "nic.L"), ("0.5", "nic", dict(head=(0, 0, -0.7)), 0.35), ("1.3", "nic", dict(head=(0, 0, 0.5)), 0.35), ("m:went-0.1", "nic", dict(x=0.75, head=(0.05, 0, 0)), 2.6),
        # an important teacher, and maybe he didn't want anybody to see him
        *place("b1-0.10", "street", "nic", things=("lmp", "fl1")), *street("b1-0.10"), *who("b1-0.10", "nic", 0.0, 0.0, 0.0, s=1.02, armL=(-1.25, 0.12)), *light("b1-0.10", "nic.L"), ("m:teacher-0.3", "nic", dict(proud=0.8, head=(-0.10, 0, 0)), 0.35), ("m:maybe-0.05", "nic", dict(proud=0.0, armR=(-2.05, -0.42), head=(0.05, 0, 0.5)), 0.35), ("m:maybe+1.3", "nic", dict(head=(0.05, 0, -0.5)), 0.35),
        # you have to be born again
        *place("b2-0.10", "room", "nic", "jes"), *room("b2-0.10"), *who("b2-0.10", "nic", -0.46, 0.10, PI2 - 0.55), *who("b2-0.10", "jes", 0.46, 0.05, -PI2 + 0.55, armR=(-0.8, 0.10)), ("m:born-0.05", "jes", dict(armR=(-1.35, 0.15), joy=0.4), 0.35),
        # what? but I'm old!
        *place("b3-0.10", "room", "nic", things=("qA",)), *room("b3-0.10"), *who("b3-0.10", "nic", 0.0, 0.0, 0.25, s=1.02), *thing("b3-0.10", "qA", 0.0, 0.10, 0.0, 0.0, 1.55), ("m:what-0.02", "nic", dict(arms=(-1.6, 0.8), head=(-0.12, 0, 0)), 0.18), ("m:what+0.1", "qA", dict(s=1.0), 0.25), ("m:old-0.05", "nic", dict(armL=(-2.0, -0.25), armR="down"), 0.3), ("m:how+0.0", "nic", dict(arms=(-0.75, 0.85)), 0.3), ("m:climb-0.05", "nic", dict(arms=(-2.2, 0.15)), 0.2), *[(f"m:climb+{0.25 + 0.25 * i:.2f}", "nic", dict(armL=(-2.6 if i % 2 else -1.7, 0.12), armR=(-1.7 if i % 2 else -2.6, 0.12)), 0.2) for i in range(5)],
        *place("m:really-0.12", "room", "nic", "jes"), *room("m:really-0.12"), *who("m:really-0.12", "nic", -0.46, 0.10, 0.10, arms=(-0.75, 0.75)), *who("m:really-0.12", "jes", 0.46, 0.05, -0.70, joy=0.8), ("m:really+0.3", "nic", dict(head=(0, 0.14, 0)), 0.3),
        # listen to the wind
        *place("b4-0.10", "roof", "nic", "jes", things=("wnd", "moonA")), *roof("b4-0.10"), *thing("b4-0.10", "wnd", 0.0, 0.0), *thing("b4-0.10", "moonA", -0.75, 4.2, 0.0, 1.1, 3.05), *who("b4-0.10", "nic", -0.50, 0.05, 0.35), *who("b4-0.10", "jes", 0.36, 0.0, -0.25, s=0.98), ("m:wind-0.1", "jes", dict(armL=(-2.35, 0.10), head=(0, -0.12, 0.2)), 0.35), ("m:hear+0.0", "nic", dict(armL=(-2.3, 0.05), head=(0, 0.14, 0)), 0.4), ("m:where-0.1", "jes", dict(armR=(-1.5, 0.75), armL="down", head=(0, 0, -0.4)), 0.35), ("m:goes-0.1", "jes", dict(armL=(-1.5, 0.75), armR="down", head=(0, 0, 0.5)), 0.35), ("m:goes+0.0", "nic", dict(head=(0, 0, 0.5)), 0.4),
        # somebody new
        *place("b5-0.10", "roof", "nic", things=("wnd", "gl")), *roof("b5-0.10"), *thing("b5-0.10", "wnd", 0.0, 0.0), *who("b5-0.10", "nic", 0.0, 0.0, 0.2, s=1.02), *thing("b5-0.10", "gl", 0.0, -0.10, 0.0, 0.0, 0.75), ("m:new-0.2", "gl", dict(s=1.0), 0.5), ("m:new-0.2", "nic", dict(armL=(-1.9, -0.32), head=(-0.15, 0, 0), joy=0.5), 0.4),
        # God loved the world so much
        *place("b6-0.10", "room", "nic", "jes"), *room("b6-0.10"), *who("b6-0.10", "nic", -0.46, 0.10, PI2 - 0.55), *who("b6-0.10", "jes", 0.46, 0.05, -PI2 + 0.60, armR=(-1.1, 0.10)),
        *place("m:world-0.12", "room", "jes", things=("earth",)), *room("m:world-0.12"), *who("m:world-0.12", "jes", 0.0, 0.20, 0.0, s=1.0, arms=(-1.15, 0.10)), *thing("m:world-0.12", "earth", 0.0, -0.34, 0.3, 0.0, 0.78), ("m:world+0.0", "earth", dict(s=1.0, rz=1.3), 0.4), ("m:world+0.45", "earth", dict(rz=2.8), 4.2), ("m:gave-0.1", "jes", dict(armL=(-1.9, -0.32), head=(0.06, 0, 0)), 0.45), ("m:gave-0.1", "earth", dict(z=0.62), 0.45),
        # on the day when all of his friends were afraid
        *place("b7-0.10", "hillA", "f1", "f2"), *thing("b7-0.10", "crs", 0.0, 4.6, 0.0, 1.0), *who("b7-0.10", "f1", -0.42, 0.0, 0.5, sad=1.0, head=(0.3, 0, 0)), *who("b7-0.10", "f2", 0.42, 0.10, -0.5, sad=1.0, arms=(-2.2, -0.34)), ("m:afraid-0.2", "f1", dict(x=-1.9, face=-PI2 + 0.2), 1.3), ("m:afraid+0.0", "f2", dict(x=1.9, face=PI2 - 0.2), 1.3),
        *place("m:back-0.12", "hillA", "nic", things=("sckA",)), *thing("m:back-0.12", "crs", 0.0, 4.6, 0.0, 1.0), *who("m:back-0.12", "nic", -0.10, 0.9, 0.15, arms="carry"), *held("m:back-0.12", "sckA", "nic.robe", 0.0, -0.34, 0.42, 0.80), ("m:back-0.05", "nic", dict(y=0.0), 1.4),
        # this time he didn't wait until it was dark
        *place("b8-0.10", "street", "nic", "f1", "f2", things=("sckA",)), *street("b8-0.10"), ("b8-0.09", "strs", dict(vis=0.0), 0.01), ("b8-0.09", "warm", dict(vis=0.0), 0.01), *who("b8-0.10", "nic", -0.30, 0.0, 0.25, s=1.02, arms="carry"), *held("b8-0.10", "sckA", "nic.robe", 0.0, -0.34, 0.42, 0.80), *who("b8-0.10", "f1", 0.62, 1.0, -0.7), *who("b8-0.10", "f2", 1.10, 1.25, -0.8), ("m:this+0.1", "nic", dict(head=(-0.12, 0, 0), proud=0.8), 0.35), ("m:wait-0.2", "nic", dict(x=0.05), 1.6),
        # what would you ask him, if nobody was watching?
        *place("b9-0.10", "roof", "pip", things=("lmp", "fl1", "moonA")), *roof("b9-0.10"), *thing("b9-0.10", "moonA", -0.55, 4.2, 0.0, 1.0, 2.35), *thing("b9-0.10", "lmp", -0.50, -0.30, 0.0, 1.9, 0.06), *thing("b9-0.10", "fl1", -0.50, -0.50, 0.0, 1.5, 0.10), *pip("b9-0.10", 0.05, -0.30, 0.0, s=0.75), ("m:watch-0.9", "pip", dict(face=0.8), 0.3), ("m:watch-0.3", "pip", dict(face=-0.8), 0.35), ("m:watch+0.3", "pip", dict(face=0.0), 0.3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 1.00), -90, 6, 4.8, 45, 0.06),
        ("b2-0.10", (0.0, 0.0, 0.96), -90, 4, 3.8, 45, 0.06),
        ("b3-0.10", (0.0, 0.1, 0.92), -90, 5, 4.2, 45, 0.05),
        ("m:really-0.12", (0.0, 0.0, 1.04), -90, 4, 4.0, 45, 0.05),
        ("b4-0.10", (0.0, 0.1, 0.92), -90, 5, 4.0, 45, 0.04),
        ("b5-0.10", (0.0, 0.1, 1.06), -90, 5, 4.7, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.94), -90, 5, 3.9, 45, 0.05),
        ("m:world-0.12", (0.0, 0.1, 0.92), -90, 5, 4.0, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.90), -90, 5, 3.8, 45, 0.06),
        ("m:back-0.12", (0.0, 0.4, 1.10), -90, 6, 5.2, 45, 0.05),
        ("b8-0.10", (0.0, 0.2, 0.94), -90, 6, 4.4, 45, 0.05),
        ("b9-0.10", (0.10, 0.2, 0.92), -90, 5, 4.4, 45, 0.05),
        (None, (0.0, 0.0, 0.72), -90, 7, 4.2, 45, 0.06),
    ],
    sfx=[("0.3", "crowd_walk.wav", 0.02), ("m:what+0.1", "boing.wav", 0.05), ("b4-0.05", "wind_mighty.wav", 0.10), ("m:new-0.2", "sparkle.wav", 0.07), ("m:world+0.0", "sparkle.wav", 0.05), ("m:back+0.0", "ding.wav", 0.03)],
)

if __name__ == "__main__":
    stage.main(EP)
