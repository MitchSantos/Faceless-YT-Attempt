"""Little Lamb Stories EP103: the pot that went wrong (Jeremiah 18:1-6). Family-friendly: clay, a wheel and patient hands."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(shop=("house", "wheel", "shelf"), road=("h1", "h2"), out=())
WHO = ("pot", "jer", "pip")
THINGS = ("staff", "stoolP", "beamA", "gleam", "pail", "lumpT", "crockA")
place = places(SETS, WHO, THINGS)
WX, WY = 0.0, 0.05                              # the wheel; its head is at z = 0.52


def machinery(st, t):
    c = st.state["wheel"]
    if c["vis"] > 0.5:
        T = st.T
        u, spin = c["look"], c["sad"]
        st.P.potwheel_pose(st.A["wheel"]["root"], u, t * 5.2 * spin, wob=c["lean"])
        if spin > 0.5 and st.state["pot"]["s"] > 0.1 and c["proud"] > 0.5:      # his hands follow the clay
            pass


def wheel(t, u, spin=1.0, wob=0.0):
    return thing(t, "wheel", WX, WY) + [(t, "wheel", dict(look=u, sad=spin, lean=wob), 0.04)]


def shop(t):
    return thing(t, "house", 0.0, 0.75) + thing(t, "shelf", 0.0, 1.60, 0.0, 1.0) + [(t, "fill", dict(lit=1.5), 0.04)]


def pot(t, **ch):
    """The potter sits behind his wheel, facing us."""
    return thing(t, "stoolP", 0.0, 0.62, 0.0, 1.0) + who(t, "pot", 0.0, 0.60, 0.0, **{**dict(kneel=0.55, z=0.16, arms=(-1.18, -0.24), head=(0.28, 0, 0)), **ch})


def jer(t, x, y, face, **ch):
    return who(t, "jer", x, y, face, **ch)


EP = dict(
    slug="potter", title="THE POT THAT WENT WRONG", ref="Jeremiah 18",
    verse=["\u201cAs the clay is in the potter\u2019s hand,", "so are ye in mine hand\u2026\u201d"],
    verse_ref="JEREMIAH 18:6 (KJV)",
    vo=dict(
        text=("God sent a man to watch somebody make a pot. And the pot went wrong.\n"
              "His name was Jeremiah. And God told him, \"Go down to the potter's house. I'll talk to you there.\"\n"
              "So he went. And there was the potter, with the clay on his wheel. Round, and round, and round.\n"
              "And it was going so well! It got taller, and taller... and then it fell in on itself.\n"
              "What would you do now? Throw it away? Get new clay?\n"
              "The potter didn't throw it away. He pushed it down. And he started again. With the same clay.\n"
              "And he made another pot. Just the way he wanted it.\n"
              "And then God talked to Jeremiah. \"Can't I do that with you?\" he said. \"You're like that clay. In my hand.\"\n"
              "So if something went all wrong... you're not finished. You're still on the wheel.\n"
              "What would you like God to make new?"),
        beats=["God sent a man", "His name was Jeremiah.", "So he went. And", "And it was going", "What would you do", "The potter didn't throw", "And he made another", "And then God talked", "So if something went", "What would you like"],
        marks={"wrong": "went wrong", "god": "And God told", "talk": "I'll talk to", "there": "And there was the", "round": "Round, and round", "well": "And it was going", "tall": "It got taller", "taller": "and taller...", "fell": "it fell in", "throw": "Throw it away?", "new": "Get new clay?", "push": "He pushed it", "again": "And he started", "same": "With the same", "just": "Just the way", "can": "\"Can't I do", "like": "\"You're like", "hand": "In my hand", "not": "you're not finished", "still": "You're still", "make": "make new?"},
        hold=3.6),
    music=dict(sad="b0", resolve="b5"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b1-0.10", "morning", 0.04), ("b2-0.10", "story", 0.04)],
    labels=[("m:same-0.05", "b6-0.20", "THE SAME CLAY")],
    clip_ok=[(n, "*") for n in THINGS + ("house", "wheel", "shelf", "h1", "h2")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        pot=dict(preset="man4", robe=(0.40, 0.48, 0.44), hair=(0.20, 0.12, 0.07), beard=True, sash=(0.74, 0.46, 0.24), brows=True, s=0.0),
        jer=dict(preset="elder", robe=(0.52, 0.44, 0.34), cloth=(0.80, 0.70, 0.54), beard_col=(0.50, 0.44, 0.38), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        house=dict(kind="openhouse", vis=0.0, args=dict(w=3.7, d=2.2, h=1.95, hole=False)), wheel=dict(kind="potwheel", vis=0.0), shelf=dict(kind="potshelf", vis=0.0, args=dict(w=2.6)), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0),
        staff=dict(kind="staff", vis=0.0), stoolP=dict(kind="stool", vis=0.0), beamA=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.46, r1=0.20, power=46.0, a=0.10)), gleam=dict(kind="glow", vis=0.0, args=dict(power=16.0, r=0.6, count=46, size=0.4)), pail=dict(kind="vessel", vis=0.0, args=dict(shape="round", h=0.32, col=(0.52, 0.36, 0.24))), lumpT=dict(kind="claylump", vis=0.0), crockA=dict(kind="vessel", vis=0.0, args=dict(shape="tall", h=0.42)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # watch somebody make a pot; and the pot went wrong
        *place("0", "shop", "pot", "jer", things=("stoolP",)), *shop("0"), *wheel("0", 1.2), *pot("0"), *jer("0", -0.88, 0.25, PI2 - 0.4, head=(0.15, 0, 0)), ("0.3", "wheel", dict(look=2.0), 2.6), ("m:wrong-1.0", "wheel", dict(lean=0.6), 0.8), ("m:wrong-0.15", "wheel", dict(look=3.0, lean=0.0), 0.35), ("m:wrong+0.0", "pot", dict(arms=(-1.4, 0.35), head=(0.2, 0, 0)), 0.2), ("m:wrong+0.1", "jer", dict(arms=(-1.6, 0.6), lean=0.12), 0.2),
        # his name was Jeremiah
        *place("b1-0.10", "road", "jer", things=("beamA",)), *thing("b1-0.10", "h1", -1.15, 2.7, 0.20, 1.35), *thing("b1-0.10", "h2", 1.25, 2.8, -0.25, 1.35), *jer("b1-0.10", 0.0, 0.0, 0.0, arms="hips"), *nod("b1+1.0", "jer", 2), *thing("b1-0.10", "beamA", 0.62, 0.45, 0.0, 0.02), ("m:god-0.05", "beamA", dict(s=1.0), 0.5), ("m:god+0.1", "jer", dict(head=(-0.30, 0, 0.6), arms=(-0.5, 0.6)), 0.4), ("m:talk+0.2", "jer", dict(arms=(-1.6, 0.7)), 0.4),
        # so he went; and there was the potter
        *place("b2-0.10", "shop", "pot", "jer", things=("stoolP", "staff", "pail")), *shop("b2-0.10"), *wheel("b2-0.10", 0.0), *pot("b2-0.10"), *thing("b2-0.10", "pail", 0.72, 0.10), *jer("b2-0.10", -1.55, 0.10, PI2 - 0.3), *held("b2-0.10", "staff", "jer.L", 0.0, -0.02, 0.0, 0.92), *run("b2+0.0", "jer", -1.55, 0.10, -0.88, 0.10, 1.2, 0.04, 0.22), ("m:there-0.1", "pot", dict(head=(0.05, 0, -0.5), joy=0.7), 0.3), ("m:there+1.2", "pot", dict(head=(0.28, 0, 0), joy=0.0), 0.3), ("m:there+1.0", "wheel", dict(look=0.6), 1.6),
        *place("m:round-0.12", "shop", "pot", things=("stoolP", "pail")), *shop("m:round-0.12"), *wheel("m:round-0.12", 0.6), *pot("m:round-0.12"), *thing("m:round-0.12", "pail", 0.72, 0.10), ("m:round+0.0", "wheel", dict(look=1.0), 3.2), ("m:round+0.4", "pot", dict(arms=(-1.22, -0.30)), 0.5),
        # taller, and taller... and then it fell in on itself
        *place("b3-0.10", "shop", "pot", "jer", things=("stoolP", "pail")), *shop("b3-0.10"), *wheel("b3-0.10", 1.0), *pot("b3-0.10", joy=0.6), *thing("b3-0.10", "pail", 0.72, 0.10), *jer("b3-0.10", -0.88, 0.35, PI2 - 0.45, joy=0.7, arms="pray", head=(0.1, 0, 0)), ("b3+0.2", "wheel", dict(look=1.35), 2.4),
        *place("m:tall-0.12", "shop", "pot", things=("stoolP",)), *shop("m:tall-0.12"), *wheel("m:tall-0.12", 1.35), *pot("m:tall-0.12", joy=0.6), ("m:tall+0.0", "wheel", dict(look=2.0), 2.2), ("m:tall+0.0", "pot", dict(arms=(-1.45, -0.26), head=(0.18, 0, 0)), 2.0), ("m:taller+0.2", "wheel", dict(lean=1.0), 1.4), ("m:fell-0.9", "pot", dict(joy=0.0, sad=0.5), 0.3), ("m:fell-0.05", "wheel", dict(look=3.0, lean=0.0), 0.55), ("m:fell+0.1", "pot", dict(arms=(-1.6, 0.55), head=(0.10, 0, 0), lean=0.10), 0.2), ("m:fell+0.6", "wheel", dict(sad=0.0), 0.04),
        # what would you do now?
        *place("b4-0.10", "shop", "pip", things=("stoolP",)), *shop("b4-0.10"), *wheel("b4-0.10", 3.0, 0.0), *thing("b4-0.10", "stoolP", 0.0, 0.62), *pip("b4-0.10", 0.52, -0.50, -PI2 + 0.5, s=0.72, head=(-0.1, 0, 0)), ("b4+0.5", "pip", dict(face=0.0, head=(0, 0, 0)), 0.3),
        *place("m:throw-0.12", "shop", "pot", "jer", things=("stoolP", "pail")), *shop("m:throw-0.12"), *wheel("m:throw-0.12", 3.0, 0.0), *pot("m:throw-0.12", head=(0.25, 0, 0), arms=(-0.9, 0.35)), *thing("m:throw-0.12", "pail", 0.72, 0.10), *jer("m:throw-0.12", -0.88, 0.35, PI2 - 0.45, sad=0.6, armL=(-1.7, 0.15)), ("m:throw+0.7", "jer", dict(armL=(-1.9, 0.9)), 0.25), ("m:new-0.1", "jer", dict(armL=(-1.35, 0.05), head=(0, 0, 0.2)), 0.3), ("m:new+0.6", "jer", dict(arms=(-0.8, 0.7)), 0.3),
        # he pushed it down, and started again
        *place("b5-0.10", "shop", "pot", "jer", things=("stoolP", "pail")), *shop("b5-0.10"), *wheel("b5-0.10", 3.0, 0.0), *pot("b5-0.10", arms=(-1.0, 0.25), head=(0.1, 0, -0.35)), *thing("b5-0.10", "pail", 0.72, 0.10), *jer("b5-0.10", -0.88, 0.35, PI2 - 0.45, arms="pray"), *shake("b5+0.5", "pot", 4, 0.22, 0.14), ("m:push-0.3", "pot", dict(head=(0.28, 0, 0), arms=(-1.35, -0.20)), 0.25),
        *place("m:push-0.12", "shop", "pot", things=("stoolP",)), *shop("m:push-0.12"), *wheel("m:push-0.12", 3.0, 0.3), *pot("m:push-0.12", arms=(-1.35, -0.20)), ("m:push+0.1", "wheel", dict(look=4.0), 0.9), ("m:push+0.1", "pot", dict(arms=(-1.02, -0.22), lean=-0.12), 0.9), ("m:again-0.05", "wheel", dict(sad=1.0), 0.04), ("m:again+0.1", "wheel", dict(look=4.7), 1.9), ("m:again+0.1", "pot", dict(arms=(-1.18, -0.28), lean=0.0, joy=0.5), 0.5),
        # another pot, just the way he wanted it
        *place("b6-0.10", "shop", "pot", "jer", things=("stoolP", "pail", "gleam")), *shop("b6-0.10"), *wheel("b6-0.10", 4.7), *pot("b6-0.10", joy=0.6), *thing("b6-0.10", "pail", 0.72, 0.10), *jer("b6-0.10", -0.88, 0.35, PI2 - 0.45, arms="pray", joy=0.5), ("b6+0.0", "wheel", dict(look=6.0), 1.9), ("b6+0.3", "pot", dict(arms=(-1.40, -0.24)), 1.5), *thing("b6-0.10", "gleam", WX, -0.30, 0.0, 0.02, 0.85), ("m:just+0.1", "gleam", dict(s=0.7), 0.5), ("m:just+0.2", "pot", dict(arms="open", joy=1.0, head=(0.05, 0, 0)), 0.35), ("m:just+0.3", "jer", dict(arms=(-2.4, 0.5), joy=1.0), 0.3),
        # and then God talked to Jeremiah
        *place("b7-0.10", "shop", "jer", things=("beamA",)), *shop("b7-0.10"), *wheel("b7-0.10", 6.0, 0.0), *jer("b7-0.10", -0.68, -0.10, PI2 - 0.55, head=(0.15, 0, 0)), *thing("b7-0.10", "beamA", 0.0, 0.10, 0.0, 0.02), ("b7+0.5", "beamA", dict(s=1.0), 0.7), ("b7+0.8", "jer", dict(head=(-0.40, 0, 0), arms=(-0.7, 0.6)), 0.4), ("m:can+0.5", "jer", dict(face=0.35, arms=(-1.0, -0.35)), 0.5),
        *place("m:like-0.12", "shop", "jer", things=("beamA", "lumpT")), *shop("m:like-0.12"), ("m:like-0.12", "wheel", dict(vis=0.0), 0.04), *jer("m:like-0.12", 0.0, 0.0, 0.0, arms=(-1.15, -0.28), head=(0.25, 0, 0)), *thing("m:like-0.12", "lumpT", 0.0, -0.42, 0.0, 1.0, 0.74), *thing("m:like-0.12", "beamA", 0.64, 0.45, 0.0, 1.0), ("m:hand-0.1", "jer", dict(head=(-0.25, 0, 0.45), joy=0.8), 0.4),
        # you're not finished; you're still on the wheel
        *place("b8-0.10", "shop", "jer", "pot", things=("stoolP", "pail")), *shop("b8-0.10"), *wheel("b8-0.10", 3.0, 0.4), *pot("b8-0.10", joy=0.4), *thing("b8-0.10", "pail", 0.72, 0.10), *jer("b8-0.10", -0.88, 0.35, PI2 - 0.45, arms="pray"), ("m:not-0.2", "wheel", dict(look=4.0), 0.9), ("m:still-0.2", "wheel", dict(sad=1.0), 0.04), ("m:still-0.1", "wheel", dict(look=5.0), 1.7), ("m:still-0.1", "pot", dict(joy=1.0), 0.4),
        # what would you like God to make new?
        *place("b9-0.10", "shop", "pip"), *shop("b9-0.10"), *wheel("b9-0.10", 5.0), ("b9+0.1", "wheel", dict(look=6.0), 2.4), *pip("b9-0.10", 0.50, -0.50, -PI2 + 0.5, s=0.72), ("b9+0.7", "pip", dict(face=-0.05), 0.4), *nod("m:make-0.05", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (-0.20, 0.2, 0.92), -90, 8, 4.7, 45, 0.10),
        ("b2-0.10", (0.0, 0.0, 0.98), -90, 3, 4.0, 45, 0.06),
        ("m:round-0.12", (-0.18, 0.3, 0.92), -90, 6, 4.8, 45, 0.06),
        ("b3-0.10", (0.0, 0.2, 0.74), -90, 10, 2.9, 45, 0.10),
        ("m:tall-0.12", (-0.20, 0.3, 0.92), -90, 6, 4.7, 45, 0.05),
        ("b4-0.10", (0.0, 0.2, 0.80), -90, 8, 2.9, 45, 0.08),
        ("m:throw-0.12", (0.18, 0.0, 0.62), -90, 8, 3.2, 45, 0.06),
        ("b5-0.10", (-0.20, 0.3, 0.92), -90, 7, 4.7, 45, 0.05),
        ("m:push-0.12", (-0.20, 0.3, 0.92), -90, 6, 4.7, 45, 0.05),
        ("b6-0.10", (0.0, 0.2, 0.74), -90, 11, 2.7, 45, 0.08),
        ("b7-0.10", (-0.20, 0.3, 0.92), -90, 7, 4.7, 45, 0.08),
        ("m:like-0.12", (-0.15, 0.1, 0.92), -90, 4, 3.9, 45, 0.06),
        ("b8-0.10", (0.0, 0.0, 0.92), -90, 3, 3.0, 45, 0.08),
        ("b9-0.10", (-0.20, 0.3, 0.92), -90, 7, 4.7, 45, 0.08),
        (None, (0.15, 0.0, 0.60), -90, 8, 3.9, 45, 0.08),
    ],
    sfx=[("m:wrong-0.1", "splash.wav", 0.06), ("m:god+0.0", "sparkle.wav", 0.06), ("m:fell-0.05", "squeak.wav", 0.05), ("m:fell+0.1", "splash.wav", 0.08), ("m:push+0.2", "squeak.wav", 0.05), ("m:just+0.1", "ding.wav", 0.08), ("b7+0.5", "sparkle.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)
