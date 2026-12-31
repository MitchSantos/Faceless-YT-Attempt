"""Little Lamb Stories EP93: Simeon holds the baby he waited for (Luke 2:25-32). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(court=("ct",), yard=("h1", "h2"), out=())
WHO = ("sim", "sim0", "mary", "jo", "w1", "w2", "w3", "w4", "k1", "pip")
THINGS = ("bab", "babS", "dA", "dB", "cageP", "gleam", "rays", "guests", "starsP", "staffS", "seat", "lambP")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["guests"]["vis"] > 0.5:
        st.P.guests_pose(st.A["guests"]["root"], t, st.state["guests"]["look"])


def temple(t):
    return thing(t, "ct", 0.0, 0.55)


def sim(t, x, y, face, **ch):
    return who(t, "sim", x, y, face, **{**dict(s=0.90), **ch})


def rock_(t0, n, k, a=0.05, dt=0.55):
    """Rocking a baby."""
    return [(f"{t0}+{dt * i:.2f}", n, dict(rz=a if i % 2 else -a), dt * 0.95) for i in range(k)]


EP = dict(
    slug="simeon", title="HE WAITED HIS WHOLE LIFE", ref="Luke 2",
    verse=["\u201cFor mine eyes have seen", "thy salvation.\u201d"],
    verse_ref="LUKE 2:30 (KJV)",
    vo=dict(
        text=("God made him a promise. \"You won't die, until you've seen him.\"\n"
              "So Simeon waited. And he got old. And he kept on waiting.\n"
              "Every day, he looked at the faces. Is it him? Is it him?\n"
              "And one day, God's Spirit brought him to the temple. Right now.\n"
              "And a mom and a dad came in. They weren't rich. They brought two little birds, because a lamb cost too much.\n"
              "And they had a baby. And everybody walked right by.\n"
              "But Simeon saw him. And he held out his arms.\n"
              "\"Lord,\" he said, \"now I can go in peace. Because I've seen him. With my own eyes.\"\n"
              "He'd waited his whole life for a king. And the king fell asleep in his arms.\n"
              "What are you still waiting for?"),
        beats=["God made him a", "So Simeon waited. And", "Every day, he looked", "And one day, God's", "And a mom and", "And they had a", "But Simeon saw him.", "\"Lord,\" he said, \"now", "He'd waited his whole", "What are you still"],
        marks={"wont": "You won't die", "waited": "So Simeon", "old": "And he got old", "kept": "And he kept", "faces": "Every day", "him1": "Is it him", "one": "And one day", "now": "Right now", "mom": "And a mom", "rich": "They weren't", "birds": "They brought", "lamb": "because a lamb", "baby": "And they had", "walked": "And everybody", "saw": "But Simeon", "held": "And he held", "lord": "Lord", "peace": "now I can", "seen": "Because I've", "eyes": "With my own", "whole": "He'd waited", "king": "And the king fell", "what": "What are you"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:saw"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "night", 0.04), ("m:waited-0.12", "story", 0.04), ("m:old-0.12", "dusk", 0.04), ("m:faces-0.12", "story", 0.04), ("m:one-0.12", "morning", 0.04), ("m:mom-0.12", "story", 0.04), ("m:lord-0.12", "dusk", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:kept+0.0", "m:faces-0.15", "STILL WAITING")],
    clip_ok=[(n, "*") for n in THINGS + ("ct", "h1", "h2")] + [("sim", "mary")],
    touch=[("sim", "mary")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.4, 1.0), (3.8, 3.5, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.5, 0.8), (1.7, 4.5, 5.0, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        sim=dict(preset="elder", robe=(0.36, 0.44, 0.56), cloth=(0.92, 0.88, 0.80), beard_col=(0.90, 0.88, 0.84), hair=(0.88, 0.86, 0.82), sash=(0.70, 0.52, 0.26), brows=True, s=0.0), sim0=dict(preset="man4", robe=(0.36, 0.44, 0.56), hair=(0.20, 0.13, 0.08), beard=True, sash=(0.70, 0.52, 0.26), brows=True, s=0.0),
        mary=dict(preset="woman2", robe=(0.34, 0.48, 0.66), cloth=(0.86, 0.80, 0.86), brows=True, s=0.0), jo=dict(preset="man1", robe=(0.52, 0.40, 0.28), brows=True, s=0.0), w1=dict(preset="man2", robe=(0.60, 0.34, 0.26), brows=True, s=0.0), w2=dict(preset="woman1", robe=(0.62, 0.50, 0.28), brows=True, s=0.0), w3=dict(preset="rich", brows=True, s=0.0), w4=dict(preset="woman3", brows=True, s=0.0), k1=dict(preset="boy", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        ct=dict(kind="court", vis=0.0), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), bab=dict(kind="baby", vis=0.0), babS=dict(kind="baby", vis=0.0, args=dict(asleep=True)), dA=dict(kind="bird", vis=0.0, args=dict(col=(0.62, 0.62, 0.66), breast=(0.80, 0.74, 0.76))), dB=dict(kind="bird", vis=0.0, args=dict(col=(0.70, 0.68, 0.70), breast=(0.84, 0.78, 0.78))), cageP=dict(kind="openbasket", vis=0.0), lambP=dict(kind="sheep", vis=0.0),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), rays=dict(kind="glow", vis=0.0, args=dict(power=22.0, r=0.25, count=36, size=0.3)), guests=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7), (0.88, 6)), s=0.84, gap=0.50)), starsP=dict(kind="stars", vis=0.0), staffS=dict(kind="staff", vis=0.0), seat=dict(kind="stool", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # a promise
        *place("0", "yard", "sim0", things=("rays", "starsP")), *thing("0", "h1", -1.20, 2.2, 0.20, 1.35), *thing("0", "h2", 1.30, 2.5, -0.25, 1.35), *thing("0", "starsP", 0.0, 3.8), *who("0", "sim0", 0.0, -0.05, 0.25, kneel=0.75, arms=(-1.75, -0.32), head=(-0.25, 0, 0)), *thing("0", "rays", -0.55, -0.35, 0.0, 1.0, 1.75, lit=0.35), ("0.3", "rays", dict(lit=0.9), 0.8), ("m:wont-0.1", "sim0", dict(arms=(-1.3, 0.55), joy=0.8), 0.4),
        # he waited, he got old, he kept on waiting
        *place("m:waited-0.12", "court", "sim0"), *temple("m:waited-0.12"), *who("m:waited-0.12", "sim0", 0.0, -0.35, 0.30), ("m:waited+0.5", "sim0", dict(head=(0, 0, -0.6)), 0.3),
        *place("m:old-0.12", "court", "sim", things=("staffS",)), *temple("m:old-0.12"), *sim("m:old-0.12", 0.0, -0.35, 0.30), *held("m:old-0.12", "staffS", "sim.R", 0.0, -0.03, 0.0, 0.85), ("m:old-0.12", "sim", dict(armR=(-0.95, 0.20)), 0.04), ("m:old+0.6", "sim", dict(head=(0, 0, 0.5)), 0.4),
        *place("m:kept-0.12", "court", "sim", things=("staffS", "seat")), *temple("m:kept-0.12"), *thing("m:kept-0.12", "seat", 0.0, -0.15), *sim("m:kept-0.12", 0.0, -0.20, 0.15, kneel=0.365, z=0.0, armR=(-1.1, 0.25)), *held("m:kept-0.12", "staffS", "sim.R", 0.0, -0.03, 0.0, 0.85), ("m:kept+0.4", "sim", dict(head=(0.42, 0, 0), eyes=1.0), 0.5), ("m:kept+1.5", "sim", dict(head=(0, 0, 0), eyes=0.0), 0.15),
        # is it him?
        *place("m:faces-0.12", "court", "sim", "w1", "w3", "k1", things=("guests",)), *temple("m:faces-0.12"), *thing("m:faces-0.12", "guests", 0.0, 1.40), *sim("m:faces-0.12", -0.42, -0.20, 0.35), *who("m:faces-0.12", "w1", 0.95, -0.15, -PI2, s=0.90), *run("m:faces+0.1", "w1", 0.95, -0.15, 0.36, -0.15, 1.2, 0.03, 0.2), ("m:faces+0.5", "sim", dict(face=PI2 - 0.45), 0.3), ("m:him1-0.1", "sim", dict(lean=-0.16, armL=(-1.4, 0.10)), 0.25),
        *place("m:him1+1.20", "court", "sim", "w3", "k1", things=("guests",)), *temple("m:him1+1.20"), *thing("m:him1+1.20", "guests", 0.0, 1.40), *sim("m:him1+1.20", -0.40, -0.20, PI2 - 0.45, lean=-0.16, armL=(-1.4, 0.10)), *who("m:him1+1.20", "w3", 0.36, -0.15, -PI2 + 0.4, s=0.90, sad=-0.5), *shake("m:him1+1.45", "w3", 4, 0.22, 0.16), ("m:him1+2.0", "sim", dict(lean=0.0, head=(0.28, 0, 0), sad=0.7, armL=(-0.3, 0.1)), 0.4),
        # one day, right now
        *place("m:one-0.12", "yard", "sim", things=("rays",)), *thing("m:one-0.12", "h1", -1.20, 2.2, 0.20, 1.35), *thing("m:one-0.12", "h2", 1.30, 2.5, -0.25, 1.35), *sim("m:one-0.12", 0.0, -0.10, -0.35), *thing("m:one-0.12", "rays", 0.55, -0.35, 0.0, 1.0, 1.70, lit=0.0), ("m:one+0.3", "rays", dict(lit=0.9), 0.6), ("m:one+0.7", "sim", dict(face=0.45, head=(-0.25, 0, 0)), 0.3), ("m:now-0.2", "sim", dict(face=PI2, head=(0, 0, 0), joy=0.8), 0.25), *run("m:now+0.05", "sim", 0.0, -0.10, 1.35, -0.10, 1.4, 0.06, 0.14),
        # a mom and a dad
        *place("m:mom-0.12", "court", "mary", "jo", things=("bab", "cageP", "dA", "dB")), *temple("m:mom-0.12"), *who("m:mom-0.12", "mary", -0.75, -0.30, PI2 - 0.55, s=0.88, arms=(-1.0, -0.42), head=(0.2, 0, 0)), *held("m:mom-0.12", "bab", "mary.robe", 0.0, -0.30, 0.66, 0.90), *who("m:mom-0.12", "jo", -1.40, -0.10, PI2 - 0.55, arms=(-1.15, -0.32)), *held("m:mom-0.12", "cageP", "jo.robe", 0.0, -0.34, 0.60, 0.62), *held("m:mom-0.12", "dA", "jo.robe", -0.06, -0.36, 0.70, 0.62), *held("m:mom-0.12", "dB", "jo.robe", 0.07, -0.33, 0.70, 0.62), *run("m:mom-0.05", "mary", -0.75, -0.30, 0.34, -0.30, 2.6, 0.03, 0.26), *run("m:mom-0.05", "jo", -1.40, -0.10, -0.38, -0.10, 2.6, 0.03, 0.26), ("m:rich-0.05", "mary", dict(face=0.25), 0.3), ("m:rich-0.05", "jo", dict(face=0.15), 0.3),
        *place("m:birds-0.12", "court", "jo", things=("cageP", "dA", "dB")), *temple("m:birds-0.12"), *who("m:birds-0.12", "jo", 0.0, 0.0, 0.0, arms=(-1.15, -0.32), head=(0.25, 0, 0)), *held("m:birds-0.12", "cageP", "jo.robe", 0.0, -0.34, 0.60, 0.72), *held("m:birds-0.12", "dA", "jo.robe", -0.07, -0.37, 0.71, 0.74), *held("m:birds-0.12", "dB", "jo.robe", 0.08, -0.34, 0.71, 0.74), *[(f"m:birds+{0.3 + 0.5 * i:.2f}", "dA", dict(rz=0.6 if i % 2 else -0.3), 0.12) for i in range(6)], *[(f"m:birds+{0.5 + 0.55 * i:.2f}", "dB", dict(rz=-0.6 if i % 2 else 0.3), 0.12) for i in range(6)], ("m:lamb+0.0", "jo", dict(head=(-0.05, 0, 0.4), sad=0.4), 0.4),
        # everybody walked right by
        *place("m:baby-0.12", "court", "mary", "jo", "w1", "w2", "w3", "w4", things=("bab",)), *temple("m:baby-0.12"), *who("m:baby-0.12", "jo", -0.40, 0.30, 0.25), *who("m:baby-0.12", "mary", 0.14, 0.10, 0.05, s=0.88, arms=(-1.0, -0.42), head=(0.3, 0, 0)), *held("m:baby-0.12", "bab", "mary.robe", 0.0, -0.30, 0.66, 0.90), *who("m:baby-0.12", "w1", -1.45, -0.72, PI2, s=0.92), *who("m:baby-0.12", "w2", -2.15, -0.72, PI2, s=0.88), *who("m:baby-0.12", "w3", 1.55, 0.95, -PI2, s=0.94), *who("m:baby-0.12", "w4", 2.25, 0.95, -PI2, s=0.88), *run("m:walked-0.4", "w1", -1.45, -0.72, 2.0, -0.72, 2.7, 0.03, 0.2), *run("m:walked-0.4", "w2", -2.15, -0.72, 1.3, -0.72, 2.7, 0.03, 0.2), *run("m:walked-0.4", "w3", 1.55, 0.95, -1.6, 0.95, 2.6, 0.03, 0.2), *run("m:walked-0.4", "w4", 2.25, 0.95, -0.9, 0.95, 2.6, 0.03, 0.2), ("m:walked+0.9", "mary", dict(head=(0, 0, 0.5)), 0.4),
        # he held out his arms
        *place("m:saw-0.12", "court", "sim"), *temple("m:saw-0.12"), *sim("m:saw-0.12", 0.0, -0.20, 0.45), ("m:saw+0.0", "sim", dict(face=0.05, head=(-0.05, 0, 0), joy=0.6), 0.25), *hop("m:saw+0.1", "sim", 1, 0.07, 0.14),
        *place("m:held-0.12", "court", "sim", "mary", "jo", things=("bab",)), *temple("m:held-0.12"), *who("m:held-0.12", "jo", 1.02, 0.35, -PI2 + 0.6), *who("m:held-0.12", "mary", 0.44, -0.05, -PI2 + 0.45, s=0.88, arms=(-1.0, -0.42)), *held("m:held-0.12", "bab", "mary.robe", 0.0, -0.30, 0.66, 0.90), *sim("m:held-0.12", -0.62, -0.10, PI2 - 0.45, joy=1.0), ("m:held+0.15", "sim", dict(arms=(-1.35, 0.15)), 0.45), ("m:held+1.0", "mary", dict(lean=-0.15, joy=0.8), 0.4),
        # now I can go in peace
        *place("m:lord-0.12", "court", "sim", things=("bab", "gleam")), *temple("m:lord-0.12"), *thing("m:lord-0.12", "gleam", 0.0, -0.1, 0.0, 1.0, 1.2, lit=0.35), *sim("m:lord-0.12", 0.0, -0.15, 0.12, arms=(-1.0, -0.42), joy=0.8, head=(-0.28, 0, 0)), *held("m:lord-0.12", "bab", "sim.robe", 0.0, -0.32, 0.66, 0.95), *rock_("m:lord", "sim", 8), ("m:seen-0.1", "sim", dict(head=(0.32, 0, 0)), 0.5), ("m:eyes+0.6", "sim", dict(head=(0.20, 0, 0)), 0.4),
        # asleep in his arms
        *place("m:whole-0.12", "court", "sim", "mary", "jo", things=("bab", "gleam")), *temple("m:whole-0.12"), *thing("m:whole-0.12", "gleam", 0.0, -0.1, 0.0, 1.0, 1.1, lit=0.3), *sim("m:whole-0.12", 0.0, -0.20, 0.0, arms=(-1.0, -0.42), joy=1.0, head=(0.30, 0, 0)), *held("m:whole-0.12", "bab", "sim.robe", 0.0, -0.32, 0.66, 0.95), *held("m:whole-0.12", "babS", "sim.robe", 0.0, -0.32, 0.66, 0.95, vis=0.0), ("m:king+0.75", "bab", dict(vis=0.0), 0.04), ("m:king+0.75", "babS", dict(vis=1.0), 0.04), *who("m:whole-0.12", "mary", 0.68, 0.25, -0.75, s=0.88, joy=1.0, head=(0.15, 0, 0)), *who("m:whole-0.12", "jo", -0.70, 0.30, 0.75, joy=1.0, head=(0.15, 0, 0)), *rock_("m:whole", "sim", 9, 0.045, 0.62),
        # still waiting for?
        *place("b9-0.10", "court", "pip", things=("dA", "dB")), *temple("b9-0.10"), *pip("b9-0.10", -0.15, -0.55, 0.35, s=0.72), *thing("b9-0.10", "dA", 0.42, -0.62, -0.9, 0.95), *thing("b9-0.10", "dB", 0.68, -0.42, -1.3, 0.95), ("b9+0.4", "pip", dict(face=0.0, look=0.2), 0.4), ("b9+1.4", "dA", dict(rz=0.0), 0.2),
    ],
    shots=[
        ("m:waited-0.12", (0.0, 0.0, 0.92), -90, 5, 4.0, 45, 0.10),
        ("m:old-0.12", (0.0, 0.0, 0.92), -90, 4, 4.2, 45, 0.04),
        ("m:kept-0.12", (0.0, 0.0, 0.92), -90, 4, 4.0, 45, 0.04),
        ("m:faces-0.12", (0.0, 0.0, 0.80), -90, 4, 3.8, 45, 0.04),
        ("m:him1+1.20", (0.0, 0.0, 0.90), -90, 4, 3.6, 45, 0.05),
        ("m:one-0.12", (0.0, 0.0, 0.90), -90, 4, 3.4, 45, 0.05),
        ("m:mom-0.12", (0.10, 0.0, 0.90), -90, 5, 4.4, 45, 0.06),
        ("m:birds-0.12", (0.0, 0.0, 0.88), -90, 5, 4.3, 45, 0.06),
        ("m:baby-0.12", (0.0, 0.0, 0.88), -90, 7, 2.8, 45, 0.08),
        ("m:saw-0.12", (0.0, 0.0, 0.88), -90, 6, 4.8, 45, 0.06),
        ("m:held-0.12", (0.0, 0.0, 0.96), -90, 3, 3.0, 45, 0.08),
        ("m:lord-0.12", (0.05, 0.0, 0.88), -90, 5, 4.4, 45, 0.06),
        ("m:whole-0.12", (0.0, 0.0, 0.92), -90, 4, 3.0, 45, 0.10),
        ("b9-0.10", (0.0, 0.0, 0.88), -90, 5, 4.4, 45, 0.12),
        (None, (0.10, 0.0, 0.56), -90, 9, 4.0, 45, 0.08),
    ],
    sfx=[("0.1", "sparkle.wav", 0.07), ("m:one+0.25", "sparkle.wav", 0.06), ("m:now+0.0", "zip-up.wav", 0.04), ("m:saw-0.02", "ding.wav", 0.07), ("m:lord-0.1", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)
