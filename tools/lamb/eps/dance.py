"""Little Lamb Stories EP138: the king dances in the street (2 Samuel 6:12-22). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(street=("hA", "hB"), wide=("hA", "wh"), win=("wh",), door=("hf",), out=())
WHO = ("dav", "mic", "b1", "b2", "t1", "t2", "p1", "p2", "p3", "pip")
THINGS = ("crn", "ark", "hn1", "hn2", "folk", "bsk", "lf1", "lf2", "lf3", "beamL", "gl", "warm")
place = places(SETS, WHO, THINGS)
WX, WY = 0.62, 1.25


def machinery(st, t):
    if st.state["folk"]["vis"] > 0.5:
        st.P.guests_pose(st.A["folk"]["root"], t, st.state["folk"]["look"])


def street(t):
    return thing(t, "hA", -1.30, 2.5, 0.25, 1.40) + thing(t, "hB", 1.40, 2.7, -0.28, 1.40)


def wide(t):
    return thing(t, "hA", -1.15, 2.3, 0.25, 1.35) + thing(t, "wh", WX, WY, -0.10, 1.0)


def dav(t, x, y, face, crown=True, **ch):
    return who(t, "dav", x, y, face, **ch) + (held(t, "crn", "dav.robe", 0.0, 0.05, 1.235, 1.0) if crown else [])


def dance(t, k, n="dav", dt=0.24, turn=0):
    """He hops from one foot to the other, arms high, and now and then he spins."""
    q = []
    for i in range(k):
        s = 1 if i % 2 == 0 else -1
        q += [(f"{t}+{dt * i:.2f}", n, dict(z=0.10, armL=(-2.6 if s > 0 else -1.5, 0.45), armR=(-1.5 if s > 0 else -2.6, 0.45), head=(0, 0.16 * s, 0)), dt * 0.48), (f"{t}+{dt * (i + 0.5):.2f}", n, dict(z=0.0), dt * 0.45)]
    return q + [(f"{t}+{dt * a:.2f}", n, dict(face=6.283 * (j + 1)), dt * 3) for j, a in enumerate(range(2, 2 + 6 * turn, 6))]


EP = dict(
    slug="dance", title="THE KING DANCED", ref="2 Samuel 6",
    verse=["\u201cAnd David danced", "before the LORD", "with all his might.\u201d"],
    verse_ref="2 SAMUEL 6:14 (KJV)",
    vo=dict(
        text=("The king was dancing in the street. And his wife was watching from the window.\n"
              "David was bringing home the ark. That was the golden box, that meant that God was with them.\n"
              "And there was shouting! And there were trumpets! And David danced, as hard as he could!\n"
              "And Michal looked out of the window. And she was so embarrassed. A king! Dancing like that!\n"
              "And David gave bread to everybody. And he went home, happy.\n"
              "And she met him at the door. \"Oh, the king looked so wonderful today.\" And she didn't mean it.\n"
              "And David said, \"I wasn't dancing for them. I was dancing for God.\"\n"
              "\"And I'll look even sillier than that.\"\n"
              "Would you have danced? Or would you have watched from the window?"),
        beats=["The king was dancing", "David was bringing home", "And there was shouting!", "And Michal looked out", "And David gave bread", "And she met him", "And David said, \"I", "\"And I'll look even", "Would you have danced?"],
        marks={"wife": "And his wife", "box": "That was the golden", "with": "God was with", "trump": "And there were trumpets", "danced": "And David danced", "hard": "as hard as", "emb": "And she was so", "king": "A king!", "like": "Dancing like that", "home": "And he went home", "oh": "\"Oh, the king", "wonder": "wonderful", "didnt": "And she didn't", "them": "I wasn't dancing", "god": "I was dancing for", "silly": "even sillier", "or": "Or would you"},
        hold=3.6),
    music=dict(sad="m:didnt", resolve="m:god"),
    endcard_at="b8-0.1", card_y=165,
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b2-0.10", "morning", 0.04), ("b3-0.10", "story", 0.04), ("b5-0.10", "dusk", 0.04), ("b7-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("hA", "hB", "wh", "hf")],
    touch=[("p1", "p2"), ("p2", "p3"), ("b1", "b2")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        dav=dict(preset="man4", robe=(0.88, 0.84, 0.74), hair=(0.42, 0.20, 0.09), beard=True, sash="gold", brows=True, s=0.0), mic=dict(preset="woman3", robe=(0.36, 0.14, 0.34), cloth=(0.82, 0.66, 0.44), brows=True, s=0.0), b1=dict(preset="man3", robe=(0.22, 0.34, 0.56), s=0.0), b2=dict(preset="man2", robe=(0.22, 0.34, 0.56), s=0.0), t1=dict(preset="man1", robe=(0.60, 0.22, 0.16), s=0.0), t2=dict(preset="man4", robe=(0.26, 0.42, 0.28), s=0.0), p1=dict(preset="woman1", s=0.0), p2=dict(preset="man2", s=0.0), p3=dict(preset="boy", h=0.72, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), wh=dict(kind="wallhouse", vis=0.0), hf=dict(kind="housefront", vis=0.0), crn=dict(kind="crown", vis=0.0), ark=dict(kind="covenant", vis=0.0), hn1=dict(kind="horn", vis=0.0), hn2=dict(kind="horn", vis=0.0), folk=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6)), s=0.76, gap=0.50)), bsk=dict(kind="basket", vis=0.0, args=dict(loaves=7, fish=0)), lf1=dict(kind="loaf", vis=0.0), lf2=dict(kind="loaf", vis=0.0), lf3=dict(kind="loaf", vis=0.0), warm=dict(kind="glow", vis=0.0, args=dict(power=16.0, r=0.01, count=0, size=0.5)),
        beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.62, r1=0.26, power=46.0, a=0.10)), gl=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.55, count=44, size=0.4)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the king was dancing in the street, and his wife was watching from the window
        *place("0", "wide", "dav", "mic", things=("crn",)), *wide("0"), *dav("0", -0.32, -0.25, 0.0, joy=1.0), *dance("0.05", 11, turn=1), *who("0", "mic", WX - 0.03, WY + 0.32, -0.2, z=0.42), ("m:wife+0.0", "mic", dict(face=-0.75, head=(0.18, 0, 0)), 0.35),
        *place("m:wife-0.12", "win", "mic", things=("warm",)), *thing("m:wife-0.12", "warm", -0.3, -0.75, 0.0, 1.0, 1.55), *thing("m:wife-0.12", "wh", 0.0, 0.4), *who("m:wife-0.12", "mic", 0.0, 0.72, -0.35, z=0.42, head=(0.12, 0, 0)), ("m:wife+0.7", "mic", dict(head=(0.12, 0.14, -0.2)), 0.3),
        # he was bringing home the ark
        *place("b1-0.10", "street", "b1", "b2", things=("ark",)), *street("b1-0.10"), *thing("b1-0.10", "ark", -1.4, 0.10, PI2, 1.0, 0.0), *who("b1-0.10", "b1", -2.18, 0.10, PI2, arms=(-2.0, 0.55)), *who("b1-0.10", "b2", -0.62, 0.10, PI2, arms=(-2.0, 0.55)), *[("b1-0.05", n, dict(x=x), 3.4) for n, x in (("ark", 0.0), ("b1", -0.78), ("b2", 0.78))],
        *place("m:box-0.12", "street", "b1", "b2", things=("ark", "gl")), *street("m:box-0.12"), *thing("m:box-0.12", "ark", 0.0, 0.10, PI2, 1.0, 0.0), *who("m:box-0.12", "b1", -0.78, 0.10, 0.25, arms=(-2.0, 0.55)), *who("m:box-0.12", "b2", 0.78, 0.10, -0.25, arms=(-2.0, 0.55)), *thing("m:box-0.12", "gl", 0.0, -0.25, 0.0, 0.3, 1.02), ("m:with-0.2", "gl", dict(s=1.0), 0.6),
        # shouting, and trumpets, and David danced as hard as he could
        *place("b2-0.10", "street", "t1", "t2", things=("folk", "hn1", "hn2")), *street("b2-0.10"), *thing("b2-0.10", "folk", 0.0, 0.95, look=1.0), *who("b2-0.10", "t1", -0.52, 0.0, 0.85, arms=(-2.5, 0.4), joy=1.0), *who("b2-0.10", "t2", 0.52, 0.0, -0.85, arms=(-2.5, 0.4), joy=1.0), ("m:trump-0.15", "t1", dict(armR=(-1.75, -0.12), armL="down", head=(-0.15, 0, 0)), 0.2), ("m:trump-0.15", "t2", dict(armL=(-1.75, -0.12), armR="down", head=(-0.15, 0, 0)), 0.2), *held("b2-0.10", "hn1", "t1.R", 0.0, -0.02, 0.03, 1.25), *held("b2-0.10", "hn2", "t2.L", 0.0, -0.02, 0.03, 1.25),
        *place("m:danced-0.12", "street", "dav", things=("folk", "crn")), *street("m:danced-0.12"), *thing("m:danced-0.12", "folk", 0.0, 1.05, look=1.0), *dav("m:danced-0.12", 0.0, -0.15, 0.0, joy=1.0, s=1.0), *dance("m:danced-0.05", 15, turn=2),
        # she was so embarrassed
        *place("b3-0.10", "win", "mic", things=("warm",)), *thing("b3-0.10", "warm", -0.3, -0.75, 0.0, 1.0, 1.55), *thing("b3-0.10", "wh", 0.0, 0.4), *who("b3-0.10", "mic", 0.0, 0.72, 0.25, z=0.42, head=(0.15, 0, 0)), ("m:emb-0.1", "mic", dict(arms=(-2.2, -0.34), head=(0.22, 0, 0), eyes=1.0), 0.35), ("m:king-0.05", "mic", dict(eyes=0.0, arms=(-1.3, 0.35), head=(0, 0, 0)), 0.25), *shake("m:king+0.2", "mic", 3, 0.22, 0.14),
        *place("m:like-0.12", "street", "dav", things=("crn",)), *street("m:like-0.12"), *dav("m:like-0.12", 0.0, 0.0, 0.0, joy=1.0, s=1.04), *dance("m:like-0.05", 7, dt=0.20, turn=1),
        # he gave bread to everybody
        *place("b4-0.10", "street", "dav", "p1", "p2", "p3", things=("crn", "bsk", "lf1", "lf2", "lf3")), *street("b4-0.10"), *dav("b4-0.10", -0.52, 0.10, PI2 - 0.55, joy=0.8, armR=(-0.9, 0.0)), *thing("b4-0.10", "bsk", -0.30, -0.42, 0.0, 1.35), *who("b4-0.10", "p1", 0.36, 0.42, -0.7, armL=(-1.2, 0.1), joy=0.6), *who("b4-0.10", "p2", 0.88, 0.30, -0.8, armL=(-1.2, 0.1), joy=0.6), *who("b4-0.10", "p3", 0.34, -0.20, -0.75, arms=(-1.4, 0.0), joy=1.0), *held("b4-0.10", "lf1", "p1.L", 0.0, -0.05, 0.03, 1.1), *held("b4-0.10", "lf2", "p2.L", 0.0, -0.05, 0.03, 1.1), *held("b4-0.10", "lf3", "dav.L", 0.0, -0.05, 0.03, 1.1), ("b4+0.3", "dav", dict(armL=(-1.45, 0.05)), 0.35), ("b4+0.8", "lf3", dict(hold="p3.L"), 0.04), *hop("b4+0.9", "p3", 3, 0.09, 0.16),
        *place("m:home-0.12", "street", "dav", things=("crn",)), *street("m:home-0.12"), *dav("m:home-0.12", -0.75, 0.0, PI2 - 0.5, joy=1.0, arms=(-0.6, 0.4)), ("m:home-0.05", "dav", dict(x=0.50), 2.8), *hop("m:home+0.1", "dav", 6, 0.07, 0.20),
        # she met him at the door
        *place("b5-0.10", "door", "dav", "mic", things=("crn",)), *thing("b5-0.10", "hf", 0.0, 0.85), *who("b5-0.10", "mic", -0.42, 0.20, PI2 - 0.55, arms="hips"), *dav("b5-0.10", 1.35, 0.05, -PI2 + 0.35, joy=1.0), ("b5-0.05", "dav", dict(x=0.46), 1.0), ("m:oh-0.05", "mic", dict(arms=(-1.3, 0.8), head=(0, 0.16, 0), joy=0.6), 0.3), ("m:wonder-0.1", "mic", dict(arms=(-2.4, 0.5), head=(0, -0.16, 0)), 0.3), ("m:didnt-0.1", "mic", dict(arms=(-1.2, -0.30), head=(0.05, 0, 0.6), joy=0.0, sad=0.5), 0.3), ("m:didnt+0.2", "dav", dict(joy=0.0, sad=0.4, head=(0.1, 0, 0)), 0.3),
        # I was dancing for God
        *place("b6-0.10", "door", "dav", things=("crn", "beamL")), *thing("b6-0.10", "hf", 0.0, 0.85), *dav("b6-0.10", 0.0, 0.0, -0.45), ("m:them-0.05", "dav", dict(armL=(-1.4, 0.7)), 0.3), *shake("m:them+0.3", "dav", 3, 0.24, 0.14), *thing("b6-0.10", "beamL", 0.0, 0.40, 0.0, 0.0), ("m:god-0.25", "beamL", dict(s=1.0), 0.4), ("m:god-0.1", "dav", dict(face=0.0, head=(-0.28, 0, 0), arms=(-1.5, 0.7), joy=0.8), 0.4),
        # and I'll look even sillier than that
        *place("b7-0.10", "street", "dav", things=("crn",)), *street("b7-0.10"), *dav("b7-0.10", 0.0, -0.10, 0.0, joy=1.0, s=1.04), *dance("b7+0.0", 13, dt=0.21, turn=2), ("m:silly+0.1", "crn", dict(z=1.15, rx=0.20, ry=0.30), 0.2), ("m:silly+0.7", "crn", dict(z=1.17, y=0.02, rx=0.16, ry=-0.34), 0.2),
        # would you have danced?
        *place("b8-0.10", "wide", "pip", "mic"), *wide("b8-0.10"), *who("b8-0.10", "mic", WX - 0.03, WY + 0.32, -0.3, z=0.42, head=(0.12, 0, 0)), *pip("b8-0.10", -0.30, -0.35, 0.0, s=0.75), *hop("b8+0.1", "pip", 6, 0.12, 0.18), ("b8+0.3", "pip", dict(face=6.283), 0.9), ("m:or+0.1", "pip", dict(face=6.283 + 0.7), 0.3), ("m:or+1.1", "pip", dict(face=6.283), 0.3),
    ],
    shots=[
        ("m:wife-0.12", (0.0, 0.1, 1.24), -90, 5, 5.6, 45, 0.06),
        ("b1-0.10", (0.0, 0.3, 1.34), -90, 2, 3.3, 45, 0.05),
        ("m:box-0.12", (0.0, 0.0, 0.94), -90, 5, 5.4, 45, 0.05),
        ("b2-0.10", (0.0, 0.1, 0.96), -90, 6, 4.8, 45, 0.06),
        ("m:danced-0.12", (0.0, 0.2, 1.00), -90, 7, 4.8, 45, 0.05),
        ("b3-0.10", (0.0, 0.1, 0.98), -90, 6, 4.6, 45, 0.05),
        ("m:like-0.12", (0.0, 0.3, 1.34), -90, 2, 3.1, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 0.96), -90, 5, 4.4, 45, 0.04),
        ("m:home-0.12", (0.12, 0.1, 0.92), -90, 7, 5.2, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.94), -90, 5, 4.6, 45, 0.05),
        ("b6-0.10", (0.05, 0.0, 0.96), -90, 5, 4.2, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.98), -90, 4, 4.2, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.94), -90, 5, 4.3, 45, 0.05),
        (None, (0.05, 0.0, 1.02), -90, 6, 5.2, 45, 0.06),
    ],
    sfx=[("m:trump-0.05", "shofar_short.wav", 0.08), ("b2+0.0", "crowd_shout.wav", 0.05), ("m:danced+0.0", "crowd_shout.wav", 0.04), ("m:god-0.2", "sparkle.wav", 0.07), ("m:silly+0.1", "boing.wav", 0.06), ("b8+0.1", "boing.wav", 0.04)],
)

if __name__ == "__main__":
    stage.main(EP)
