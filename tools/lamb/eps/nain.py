"""Little Lamb Stories EP114: two crowds at one gate (Luke 7:11-17). Family-friendly: a sad walk that turns around."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(gateS=("cg",), out=("oli", "olj"))
WHO = ("jesus", "mom", "son", "p1", "p2", "f1", "f2", "pip")
THINGS = ("glad", "sadc", "all1", "bierA", "blk", "gleam", "tL", "tR")
place = places(SETS, WHO, THINGS)
BZ = 0.62           # how high the stretcher is carried


def machinery(st, t):
    P = st.P
    for n in ("glad", "sadc", "all1"):
        c = st.state[n]
        if c["vis"] > 0.5:
            P.guests_pose(st.A[n]["root"], t, c["look"])
    for n, sd in (("tL", -1), ("tR", 1)):
        P.tear_pose(st, t, n, "mom", sd, st.T("m:son") - 0.2 + (0.5 if sd > 0 else 0.0))


def gate(t, y=1.45):
    return thing(t, "cg", 0.0, y, 0.0, 1.05)


def field(t):
    return thing(t, "oli", -1.15, 2.1, 0.0, 1.35) + thing(t, "olj", 1.40, 2.8, 0.8, 1.25)


def jesus(t, x, y, face, **ch):
    return who(t, "jesus", x, y, face, **ch)


def mom(t, x, y, face, **ch):
    return who(t, "mom", x, y, face, **dict(dict(sad=0.9, head=(0.22, 0, 0)), **ch))


def bier(t, x=0.0, y=0.0, lying=True):
    """The stretcher along X with the two who carry it; the young man lies on it, his head on the left."""
    k = thing(t, "bierA", x, y, 0.0, 0.92, BZ) + who(t, "p1", x - 0.92, y, PI2, s=0.90, arms=(-0.75, 0.02)) + who(t, "p2", x + 0.92, y, PI2, s=0.90, arms=(0.75, 0.02))
    if lying:
        k += who(t, "son", x + 0.50, y, PI2, s=0.90, lie=1.0, z=BZ + 0.115, eyes=1.0) + thing(t, "blk", x + 0.16, y, 0.0, 1.0, BZ + 0.045)
    return k


EP = dict(
    slug="nain", title="TWO CROWDS AT ONE GATE", ref="Luke 7",
    verse=["\u201cAnd he that was dead sat up,", "and began to speak. And he delivered", "him to his mother.\u201d"],
    verse_ref="LUKE 7:15 (KJV)",
    vo=dict(
        text=("Two crowds met at a gate. One was walking with Jesus. And the other one was crying.\n"
              "Jesus came to a little town, called Nain. His friends were with him. And lots and lots of people.\n"
              "And out of the gate came a mom. Her husband was gone. And now her only son had died, too.\n"
              "And the whole town was walking with her. And Jesus saw her. And his heart hurt for her. \"Don't cry,\" he said.\n"
              "Nobody asked him for anything. He just walked over. And he put his hand on the stretcher. And everybody stopped.\n"
              "\"Young man,\" he said, \"I'm telling you. Get up.\"\n"
              "And he sat up! And he started talking!\n"
              "And Jesus gave him back to his mom.\n"
              "And now there was only one crowd. And all of them were thanking God.\n"
              "Who do you know, that needs a hug today?"),
        beats=["Two crowds met at", "Jesus came to a", "And out of the", "And the whole town", "Nobody asked him for", "\"Young man,\" he said,", "And he sat up!", "And Jesus gave him", "And now there was", "Who do you know,"],
        marks={"with": "One was walking", "cry0": "And the other one", "friends": "His friends", "lots": "And lots", "gate": "And out of", "husband": "Her husband", "son": "And now her only", "town": "And the whole", "saw": "And Jesus saw", "heart": "And his heart", "dont": "\"Don't cry", "asked": "Nobody asked", "over": "He just walked", "hand": "And he put", "stop": "And everybody", "young": "\"Young man", "get": "Get up", "sat": "And he sat", "talk": "And he started", "back": "back to his", "one": "And now there", "thank": "And all of", "hug": "needs a hug"},
        hold=3.6),
    music=dict(sad="b2", resolve="b6"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:cry0-0.12", "dusk", 0.04), ("b1-0.10", "story", 0.04), ("b2-0.10", "dusk", 0.04), ("b4-0.10", "story", 0.04), ("b6-0.10", "morning", 0.04), ("b9-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("cg", "oli", "olj")] + [("son", "*"), ("jesus", "mom")],
    touch=[("jesus", "mom"), ("mom", "son"), ("jesus", "son"), ("p1", "son"), ("p2", "son")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jesus=dict(preset="jesus", s=0.0), mom=dict(preset="woman2", robe=(0.34, 0.36, 0.46), cloth=(0.78, 0.76, 0.78), brows=True, s=0.0), son=dict(preset="man4", robe=(0.92, 0.88, 0.78), hair=(0.18, 0.11, 0.07), beard=False, brows=True, s=0.0),
        p1=dict(preset="man1", robe=(0.46, 0.36, 0.28), brows=True, s=0.0), p2=dict(preset="man3", robe=(0.40, 0.42, 0.34), brows=True, s=0.0), f1=dict(preset="man3", robe=(0.60, 0.42, 0.26), s=0.0), f2=dict(preset="man4", robe=(0.36, 0.50, 0.40), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        cg=dict(kind="citygate", vis=0.0), oli=dict(kind="olive", vis=0.0), olj=dict(kind="olive", vis=0.0), bierA=dict(kind="bier", vis=0.0), blk=dict(kind="blanket", vis=0.0, args=dict(L=0.76, w=0.34, h=0.38, col=(0.86, 0.82, 0.72))),
        glad=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 4), (0.44, 5), (0.88, 6)), s=0.82, gap=0.48)), sadc=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 3), (0.44, 4), (0.88, 4)), s=0.82, gap=0.46)), all1=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7), (0.88, 8)), s=0.82, gap=0.46)),
        tL=dict(kind="tear", vis=0.0), tR=dict(kind="tear", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=14.0, r=0.5, count=40, size=0.4)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # two crowds met at a gate
        *place("0", "gateS", "jesus", "mom", things=("glad", "sadc")), *gate("0", 1.95), *thing("0", "sadc", 0.10, 1.95, 0.0, 0.80), ("0", "sadc", dict(look=0.0), 0.04), ("0.0", "sadc", dict(y=1.45), 2.2), *mom("0", 0.12, 1.45, 0.0, s=0.82), ("0.0", "mom", dict(y=0.98), 2.2), ("0", "glad", dict(vis=0.0), 0.04), *jesus("0", -0.50, -0.55, PI - 0.35), ("0.0", "jesus", dict(y=-0.25), 2.2), *who("0", "f1", 0.10, -0.80, PI - 0.1, s=0.92), *who("0", "f2", 0.66, -0.55, PI + 0.3, s=0.92),
        *place("m:with-0.12", "out", "jesus", things=("glad",)), *field("m:with-0.12"), *thing("m:with-0.12", "glad", 0.0, 0.65), ("m:with-0.12", "glad", dict(look=0.7), 0.04), *jesus("m:with-0.12", 0.0, -0.05, 0.0, joy=0.6, armR=(-0.8, 0.5), walk=1.0),
        *place("m:cry0-0.12", "gateS", "mom", things=("sadc",)), *gate("m:cry0-0.12", 2.1), *thing("m:cry0-0.12", "sadc", 0.0, 0.75), ("m:cry0-0.12", "sadc", dict(look=0.0), 0.04), *mom("m:cry0-0.12", 0.0, 0.0, 0.0, arms=(-2.0, -0.48)), *[(f"m:cry0+{0.1 + 0.2 * i:.2f}", "mom", dict(lean=-0.10 if i % 2 else -0.04), 0.18) for i in range(8)],
        # Jesus came to a little town
        *place("b1-0.10", "gateS", "jesus", "f1", "f2"), *gate("b1-0.10", 2.6), *jesus("b1-0.10", 0.0, -0.55, PI, walk=1.0), *who("b1-0.10", "f1", -0.62, -0.75, PI, walk=1.0), *who("b1-0.10", "f2", 0.62, -0.75, PI, walk=1.0), *[("b1+0.0", k, dict(y=y), 3.3) for k, y in (("jesus", 0.25), ("f1", 0.05), ("f2", 0.05))],
        *place("m:friends-0.12", "out", "jesus", "f1", "f2", things=("glad",)), *field("m:friends-0.12"), *jesus("m:friends-0.12", 0.0, 0.0, 0.0, joy=0.5, walk=1.0), *who("m:friends-0.12", "f1", -0.66, 0.15, 0.05, walk=1.0, joy=0.5), *who("m:friends-0.12", "f2", 0.66, 0.15, -0.05, walk=1.0, joy=0.5), *thing("m:friends-0.12", "glad", 0.0, 0.85, 0.0, 0.0), ("m:lots-0.1", "glad", dict(s=1.0, look=0.7), 0.25),
        # and out of the gate came a mom
        *place("b2-0.10", "gateS", "mom"), *gate("b2-0.10"), *mom("b2-0.10", 0.0, 1.35, 0.0), ("b2+0.0", "mom", dict(y=0.05), 2.4),
        *place("m:husband-0.12", "gateS", "mom"), *gate("m:husband-0.12"), *mom("m:husband-0.12", 0.0, 0.0, 0.0, arms=(-1.2, -0.35)),
        *place("m:son-0.12", "gateS", "mom", "son", "p1", "p2", things=("bierA", "blk", "tL", "tR")), *gate("m:son-0.12", 2.0), *bier("m:son-0.12", 0.0, 0.55), *mom("m:son-0.12", 0.0, -0.25, 0.0, arms=(-1.2, -0.35), s=0.90),
        # the whole town was walking with her
        *place("b3-0.10", "gateS", "mom", things=("sadc",)), *gate("b3-0.10", 2.3), *thing("b3-0.10", "sadc", 0.0, 0.70), *mom("b3-0.10", 0.0, 0.0, 0.0, arms=(-1.2, -0.35), walk=1.0),
        *place("m:saw-0.12", "out", "jesus"), *field("m:saw-0.12"), *jesus("m:saw-0.12", 0.0, 0.0, 0.55, armL=(-0.5, 0.2)), ("m:saw+0.4", "jesus", dict(face=0.15, sad=0.5), 0.5), ("m:heart-0.1", "jesus", dict(armR=(-1.42, -0.45), sad=0.8, head=(0.10, 0.10, 0)), 0.45), *nod("m:heart+0.9", "jesus", 1),
        *place("m:dont-0.12", "gateS", "jesus", "mom"), *gate("m:dont-0.12", 2.1), *jesus("m:dont-0.12", -0.42, 0.0, PI2 - 0.5), *mom("m:dont-0.12", 0.42, 0.0, -PI2 + 0.5, arms=(-1.6, -0.40)), ("m:dont+0.0", "jesus", dict(armL=(-1.45, 0.02), head=(0.10, 0.08, 0)), 0.4), ("m:dont+0.8", "mom", dict(head=(-0.05, 0, 0), arms=(-0.8, -0.1)), 0.5),
        # he just walked over, and put his hand on the stretcher
        *place("b4-0.10", "gateS", "mom", things=("sadc",)), *gate("b4-0.10", 2.3), *thing("b4-0.10", "sadc", 0.0, 0.70), *mom("b4-0.10", 0.0, 0.0, 0.0, arms=(-1.2, -0.35)), *shake("b4+0.4", "mom", 3, 0.16, 0.2),
        *place("m:over-0.12", "gateS", "jesus", "son", "p1", "p2", things=("bierA", "blk")), *gate("m:over-0.12", 2.1), *bier("m:over-0.12", 0.0, 0.45), *jesus("m:over-0.12", -0.95, -0.55, PI2 + 0.3), *run("m:over+0.0", "jesus", -0.95, -0.55, 0.36, -0.18, 1.5, 0.03, 0.2), ("m:over+1.4", "jesus", dict(face=PI + 0.35), 0.3), ("m:hand+0.1", "jesus", dict(armL=(-1.25, 0.10)), 0.4), ("m:stop+0.0", "p1", dict(lean=0.06, head=(0, 0, 0.3)), 0.2), ("m:stop+0.0", "p2", dict(lean=-0.06, head=(0, 0, -0.5)), 0.2),
        # young man, get up
        *place("b5-0.10", "gateS", "jesus", "son", "p1", "p2", things=("bierA", "blk", "gleam")), *gate("b5-0.10", 2.1), *bier("b5-0.10", 0.10, 0.0), *jesus("b5-0.10", -0.25, 0.62, 0.05, armR=(-0.8, 0.1), armL=(-0.8, 0.3), head=(0.30, 0, 0)), *thing("b5-0.10", "gleam", -0.35, -0.10, 0.0, 0.02, 0.85), ("m:get-0.1", "jesus", dict(armL=(-2.1, 0.35), head=(0.15, 0, 0)), 0.35), ("m:get+0.0", "gleam", dict(s=0.9), 0.4), ("m:get+0.4", "son", dict(eyes=0.0), 0.15),
        # and he sat up!
        *place("b6-0.10", "gateS", "jesus", "son", "p1", "p2", things=("bierA", "blk")), *gate("b6-0.10", 2.1), *bier("b6-0.10", 0.0, 0.0, False), *jesus("b6-0.10", -0.50, 0.66, 0.35, joy=0.8, arms=(-1.0, 0.6)), *who("b6-0.10", "son", 0.12, 0.0, 0.0, kneel=0.92, z=BZ - 0.02, s=0.90, joy=0.6, lean=0.35), ("b6+0.0", "son", dict(lean=0.0), 0.3), *thing("b6-0.10", "blk", 0.12, -0.02, 0.0, 0.62, BZ - 0.02), ("b6+0.3", "p1", dict(head=(-0.1, 0, 0), lean=0.10), 0.2), ("b6+0.35", "p2", dict(face=-PI2, armL=(-0.75, 0.02), armR=(-0.75, 0.02)), 0.04), ("m:talk+0.0", "son", dict(armL=(-1.05, 0.55)), 0.25), ("m:talk+0.4", "son", dict(armL=(-0.75, 0.3), armR=(-1.5, 0.6)), 0.25), ("m:talk+0.8", "son", dict(armL=(-1.05, 0.65), armR=(-1.1, 0.3)), 0.25), *nod("m:talk+0.1", "son", 4),
        # he gave him back to his mom
        *place("b7-0.10", "gateS", "jesus", "mom", "son"), *gate("b7-0.10", 2.1), *who("b7-0.10", "son", -0.50, 0.0, PI2 - 0.4, joy=1.0, arms=(-1.4, 0.4)), *mom("b7-0.10", 0.62, 0.0, -PI2 + 0.4, sad=0.0, joy=1.0, head=(0, 0, 0), arms=(-1.4, 0.4)), *jesus("b7-0.10", 0.02, 0.85, 0.0, joy=0.8, s=0.90), ("b7+0.7", "son", dict(x=-0.20, arms=(-1.45, 0.05), lean=-0.06), 0.5), ("b7+0.7", "mom", dict(x=0.26, arms=(-1.45, 0.05), lean=-0.06, eyes=0.8), 0.5),
        # now there was only one crowd
        *place("b8-0.10", "gateS", "jesus", "mom", "son", things=("all1",)), *gate("b8-0.10", 2.6), *thing("b8-0.10", "all1", 0.0, 0.70), ("b8-0.10", "all1", dict(look=0.4), 0.04), *jesus("b8-0.10", 0.0, 0.10, 0.0, joy=0.7), *who("b8-0.10", "son", -0.62, 0.0, 0.1, joy=1.0), *mom("b8-0.10", 0.62, 0.0, -0.1, sad=0.0, joy=1.0, head=(0, 0, 0)), ("m:thank-0.1", "all1", dict(look=1.0), 0.2), ("m:thank-0.1", "son", dict(arms=(-2.6, 0.4)), 0.3), ("m:thank-0.05", "mom", dict(arms=(-2.6, 0.4)), 0.3), *hop("m:thank+0.1", "son", 4, 0.08, 0.15), *hop("m:thank+0.2", "mom", 4, 0.06, 0.15),
        # who do you know, that needs a hug today?
        *place("b9-0.10", "gateS", "pip"), *gate("b9-0.10", 1.9), *pip("b9-0.10", 0.0, -0.40, PI2 - 0.4, s=0.76), ("b9+0.8", "pip", dict(face=0.0), 0.4), *nod("m:hug-0.05", "pip", 3),
    ],
    shots=[
        ("m:with-0.12", (0.0, 0.3, 1.06), -90, 10, 5.2, 45, 0.08),
        ("m:cry0-0.12", (0.0, 0.2, 0.94), -90, 6, 4.4, 45, 0.06),
        ("b1-0.10", (0.0, 0.1, 0.94), -90, 5, 4.0, 45, 0.08),
        ("m:friends-0.12", (0.0, 0.3, 1.02), -90, 8, 5.0, 45, 0.05),
        ("b2-0.10", (0.0, 0.2, 0.94), -90, 6, 4.8, 45, 0.05),
        ("m:husband-0.12", (0.0, 0.2, 0.96), -90, 4, 4.4, 45, 0.06),
        ("m:son-0.12", (0.0, 0.0, 0.98), -90, 3, 3.0, 45, 0.08),
        ("b3-0.10", (0.0, 0.2, 0.90), -90, 6, 5.0, 45, 0.05),
        ("m:saw-0.12", (0.0, 0.2, 0.92), -90, 6, 4.4, 45, 0.05),
        ("m:dont-0.12", (0.0, 0.0, 0.98), -90, 3, 3.0, 45, 0.08),
        ("b4-0.10", (0.0, 0.0, 0.94), -90, 4, 4.2, 45, 0.05),
        ("m:over-0.12", (0.0, 0.2, 0.94), -90, 5, 4.2, 45, 0.05),
        ("b5-0.10", (0.0, 0.2, 0.88), -90, 7, 5.1, 45, 0.05),
        ("b6-0.10", (-0.10, 0.1, 0.92), -90, 15, 4.2, 45, 0.08),
        ("b7-0.10", (0.0, 0.2, 0.94), -90, 5, 5.0, 45, 0.06),
        ("b8-0.10", (0.02, 0.1, 0.94), -90, 4, 4.0, 45, 0.08),
        ("b9-0.10", (0.0, 0.2, 0.98), -90, 7, 4.8, 45, 0.05),
        (None, (0.0, 0.0, 0.60), -90, 8, 3.5, 45, 0.08),
    ],
    sfx=[("m:with+0.0", "crowd_walk.wav", 0.04), ("m:get+0.0", "sparkle.wav", 0.07), ("m:thank-0.05", "crowd_shout.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)
