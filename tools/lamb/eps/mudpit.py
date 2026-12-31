"""Little Lamb Stories EP92: Jeremiah pulled out with old rags (Jeremiah 38:4-13). Family-friendly: only mud, a rope and a kind friend."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(pit=("cis",), hallS=("hall", "throneP"), street=("h1", "h2"), store=("house",), out=())
WHO = ("jer", "ebed", "king", "g1", "g2", "g3", "g4", "pip")
THINGS = ("crownK", "mudP", "rop", "rop2", "cord", "slg", "ragA", "ragB", "ragC", "guests", "splash")
place = places(SETS, WHO, THINGS)
TOP = 1.75                                   # the ground at the top of the cut-open well; its floor is at 0.05
KY = 0.88


def machinery(st, t):
    M = st.P.stage_matrix()
    c = st.state["crownK"]
    if c["vis"] > 0.5 and st.state["king"]["s"] > 0.1:
        st.A["crownK"]["root"].matrix_world = st.A["king"]["head"].matrix_world @ M.Translation((0, 0.01, 0.235))

    j, P = st.state["jer"], st.P
    for n, sx in (("rop", -1), ("rop2", 1)):
        if st.state[n]["vis"] > 0.5:
            a, b = (j["x"] + sx * 0.20 * j["s"], j["y"], j["z"] + 0.68 * j["s"]), (sx * 0.40, 0.24, TOP + 0.74)
            if t < st.T("m:truth-0.12"):                      # the men pull the empty rope up into their hands
                u = stage.smooth((t - 2.0) / 0.75)
                a = tuple(q + (w - q) * u for q, w in zip(a, b))
            elif t > st.T("m:up+0.80"):                       # he stands on top: they let go, the end slips to him
                u = stage.smooth((t - st.T("m:up+0.80")) / 0.22)
                b = tuple(q + (w - q) * u for q, w in zip(b, a))
            P.pullrope_pose(st.A[n]["root"], a, b)
    if st.state["cord"]["vis"] > 0.5:
        r = st.state["ragC"]
        P.pullrope_pose(st.A["cord"]["root"], (r["x"], r["y"], r["z"] + 0.10), (0.46, 0.16, TOP + 0.42))


def men(t):
    return who(t, "g1", -0.82, 0.25, PI2 - 0.15, z=TOP) + who(t, "g2", 0.82, 0.25, -PI2 + 0.15, z=TOP)


def pit(t):
    return thing(t, "cis", 0.0, 0.0, 0.0, 1.0, TOP) + thing(t, "mudP", 0.0, 0.12, 0.0, 1.0, 0.075)


def jer(t, x, y, face, **ch):
    return who(t, "jer", x, y, face, **{**dict(s=0.84), **ch})


def ebed(t, x, y, face, **ch):
    return who(t, "ebed", x, y, face, **ch)


def court(t, **ch):
    return thing(t, "hall", 0.0, -0.55) + thing(t, "throneP", 0.0, KY) + who(t, "king", 0.0, KY + 0.05, 0.0, **{**dict(kneel=0.62, z=0.18, arms=(-0.95, 0.12)), **ch}) + thing(t, "crownK", 0.0, 0.0)


EP = dict(
    slug="mudpit", title="PULLED OUT WITH OLD RAGS", ref="Jeremiah 38",
    verse=["\u201cPut now these old cast clouts\u2026 under thine", "armholes under the cords.\u201d"],
    verse_ref="JEREMIAH 38:12 (KJV)",
    vo=dict(
        text=("They dropped him down a well. And there was no water in it. Just mud.\n"
              "Jeremiah had told people the truth. And they didn't like it. So they let him down with ropes. And he sank in.\n"
              "And the king knew. And the king didn't do anything.\n"
              "But there was a man who worked in the palace. He came from far away, from Ethiopia. And he heard about it.\n"
              "And he went to the king, in front of everybody. \"What they did to Jeremiah is wrong! He's going to die down there!\"\n"
              "And the king said, \"Take thirty men. Get him out.\"\n"
              "But first, he ran and got some old clothes. Some old rags.\n"
              "And he let them down on a rope. \"Put these under your arms,\" he said. \"So the ropes won't hurt you.\"\n"
              "And they pulled. And up he came!\n"
              "Thirty men could pull him out. But only one of them thought about his arms.\n"
              "Who could use your help today... the gentle way?"),
        beats=["They dropped him down", "Jeremiah had told people", "And the king knew.", "But there was a", "And he went to", "And the king said,", "But first, he ran", "And he let them", "And they pulled. And", "Thirty men could pull", "Who could use your"],
        marks={"nowater": "And there was no", "mud": "Just mud", "truth": "Jeremiah had", "didnt": "And they didn't", "let": "So they let", "sank": "And he sank", "knew": "And the king knew", "nothing": "And the king didn't", "man": "But there was a", "far": "He came from", "heard": "And he heard", "went": "And he went to", "wrong": "What they did", "die": "He's going", "thirty": "Take thirty", "out": "Get him out", "ran": "he ran", "rags": "Some old rags", "down": "And he let them", "put": "Put these", "hurt": "So the ropes", "pulled": "And they pulled", "up": "And up he", "could": "Thirty men could", "one": "But only one", "who": "Who could use", "gentle": "the gentle"},
        hold=3.6),
    music=dict(sad="b0", resolve="m:man"),
    endcard_at="b10-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "dusk", 0.04), ("m:man-0.12", "story", 0.04), ("m:down-0.12", "dusk", 0.04), ("m:up-0.12", "morning", 0.04), ("b10-0.10", "story", 0.04)],
    labels=[("m:man+0.5", "m:far-0.15", "EBED-MELECH"), ("m:thirty-0.05", "m:out-0.10", "30 MEN")],
    clip_ok=[(n, "*") for n in THINGS + ("cis", "hall", "throneP", "h1", "h2", "house")] + [("jer", "ebed")],
    touch=[("jer", "ebed")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jer=dict(preset="elder", robe=(0.52, 0.44, 0.34), cloth=(0.80, 0.70, 0.54), beard_col=(0.50, 0.44, 0.38), brows=True, s=0.0), ebed=dict(preset="man4", robe=(0.86, 0.60, 0.20), skin=(0.30, 0.18, 0.12), hair=(0.06, 0.04, 0.03), beard=True, beard_col=(0.06, 0.04, 0.03), brows=True, s=0.0), king=dict(preset="king", robe=(0.30, 0.34, 0.50), brows=True, s=0.0),
        g1=dict(preset="man1", robe=(0.44, 0.36, 0.30), brows=True, s=0.0), g2=dict(preset="man2", robe=(0.36, 0.40, 0.34), brows=True, s=0.0), g3=dict(preset="man3", robe=(0.46, 0.34, 0.26), brows=True, s=0.0), g4=dict(preset="man1", robe=(0.38, 0.34, 0.42), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        cis=dict(kind="cistern", vis=0.0, args=dict(w=5.4, h=1.70, r=0.55)), hall=dict(kind="hall", vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throneP=dict(kind="throne", vis=0.0), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), house=dict(kind="openhouse", vis=0.0, args=dict(w=3.7, d=2.2, h=1.86, hole=False)),
        crownK=dict(kind="crown", vis=0.0), mudP=dict(kind="mud", vis=0.0, args=dict(r=0.56)), rop=dict(kind="pullrope", vis=0.0), rop2=dict(kind="pullrope", vis=0.0), cord=dict(kind="pullrope", vis=0.0), slg=dict(kind="armsling", vis=0.0), ragA=dict(kind="ragheap", vis=0.0), ragB=dict(kind="ragheap", vis=0.0, args=dict(r=0.12, count=10)), ragC=dict(kind="ragheap", vis=0.0, args=dict(r=0.09, count=8)),
        guests=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7), (0.88, 6)), s=0.84, gap=0.50)), splash=dict(kind="mudsplash", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # down a well with no water
        *place("0", "pit", "jer", "g1", "g2", things=("rop", "rop2")), *pit("0"), *men("0"), *jer("0", 0.0, 0.10, 0.0, z=1.05, arms=(-0.5, 0.5), sad=0.8), ("0.0", "g1", dict(arms=(-1.5, 0.05), head=(0.30, 0, 0)), 0.04), ("0.0", "g2", dict(arms=(-1.5, 0.05), head=(0.30, 0, 0)), 0.04), ("0.05", "jer", dict(z=0.05), 1.9), ("2.76", "rop", dict(vis=0.0), 0.04), ("2.76", "rop2", dict(vis=0.0), 0.04), ("2.70", "g1", dict(arms=(-0.35, 0.12)), 0.4), ("2.76", "g2", dict(arms=(-0.35, 0.12)), 0.4), ("m:nowater-0.2", "jer", dict(head=(0.35, 0, 0.4)), 0.4), ("m:nowater+0.6", "jer", dict(head=(0.35, 0, -0.4)), 0.4), *thing("m:mud-0.05", "splash", 0.0, 0.10, 0.0, 0.62, 0.05), ("m:mud+0.35", "splash", dict(s=0.0), 0.25), ("m:mud-0.02", "jer", dict(z=-0.12, arms=(-1.3, 0.9), head=(0.2, 0, 0)), 0.18), ("0", "splash", dict(vis=0.0), 0.04),
        # he had told the truth
        *place("m:truth-0.12", "street", "jer", things=("guests",)), *thing("m:truth-0.12", "h1", -1.15, 2.7, 0.20, 1.35), *thing("m:truth-0.12", "h2", 1.25, 2.8, -0.25, 1.35), *thing("m:truth-0.12", "guests", 0.0, 0.85), *jer("m:truth-0.12", 0.0, -0.40, 0.25, s=0.92, armR=(-1.6, 0.45)), ("m:truth+0.8", "jer", dict(face=-0.25, armR=(-0.5, 0.3), armL=(-1.6, 0.45)), 0.4), ("m:truth+1.7", "jer", dict(face=0.0, arms=(-1.2, 0.6)), 0.4),
        *place("m:didnt-0.12", "street", "g1", "g2", "g3", things=("guests",)), *thing("m:didnt-0.12", "h1", -1.15, 2.7, 0.20, 1.35), *thing("m:didnt-0.12", "h2", 1.25, 2.8, -0.25, 1.35), *thing("m:didnt-0.12", "guests", 0.0, 1.15), *who("m:didnt-0.12", "g1", -0.66, 0.15, 0.25, sad=-0.6, armR="hips", armL="hips"), *who("m:didnt-0.12", "g2", 0.02, 0.05, 0.0, sad=-0.6, arms=(-1.35, -0.40)), *who("m:didnt-0.12", "g3", 0.70, 0.15, -0.25, sad=-0.6, armR=(-1.4, 0.1)), *shake("m:didnt+0.1", "g2", 6, 0.25, 0.16), *shake("m:didnt+0.2", "g1", 5, 0.2, 0.18),
        *place("m:let-0.12", "pit", "jer", "g1", "g2", things=("rop", "rop2")), *pit("m:let-0.12"), *men("m:let-0.12"), ("m:let-0.12", "g1", dict(arms=(-1.5, 0.05), head=(0.30, 0, 0)), 0.04), ("m:let-0.12", "g2", dict(arms=(-1.5, 0.05), head=(0.30, 0, 0)), 0.04), *jer("m:let-0.12", 0.0, 0.10, 0.0, z=0.95, sad=0.9, arms=(-0.5, 0.5), head=(-0.3, 0, 0)), ("m:let+0.0", "jer", dict(z=0.05), 1.5),
        *place("m:sank-0.25", "pit", "jer"), *pit("m:sank-0.25"), *jer("m:sank-0.25", 0.0, 0.10, 0.0, z=0.05, sad=0.9, arms=(-0.9, 0.7), head=(0.25, 0, 0)), *thing("m:sank-0.25", "splash", 0.0, 0.10, 0.0, 0.50, 0.03), ("m:sank-0.05", "jer", dict(z=-0.34, arms=(-1.7, 0.9), head=(-0.15, 0, 0)), 1.5), ("m:sank+0.6", "splash", dict(s=0.0), 0.5),
        # the king knew
        *place("b2-0.10", "hallS", "king", "g1", things=("crownK",)), *court("b2-0.10", head=(0.05, 0, -0.5)), *who("b2-0.10", "g1", -0.66, 0.20, PI - 0.6, armL=(-1.4, 0.1)), *nod("b2+0.3", "king", 3), ("m:nothing-0.15", "king", dict(head=(0.0, 0, 0.7)), 0.4), ("m:nothing+0.7", "king", dict(arms=(-0.75, 0.75), head=(0, 0.18, 0.5)), 0.35), ("m:nothing+1.5", "king", dict(arms=(-0.95, 0.12)), 0.35),
        # a man from Ethiopia
        *place("m:man-0.12", "hallS", "ebed", "g3", "g4"), *thing("m:man-0.12", "hall", 0.0, -0.55), ("m:man-0.12", "throneP", dict(vis=0.0), 0.04), *ebed("m:man-0.12", -0.95, -0.25, PI2 - 0.35), *who("m:man-0.12", "g3", 0.42, 1.05, PI2 - 0.2, s=0.0), *who("m:man-0.12", "g4", 0.95, 1.05, -PI2 + 0.2, s=0.0), *run("m:man+0.0", "ebed", -0.95, -0.25, 0.0, -0.25, 2.4, 0.03, 0.26), ("m:far-0.2", "ebed", dict(face=0.0), 0.35), ("m:far+0.5", "ebed", dict(armR=(-1.3, 0.35), joy=0.4), 0.35), ("m:far+1.7", "ebed", dict(armR=(-0.3, 0.2), joy=0.0), 0.35),
        *place("m:heard-0.12", "hallS", "ebed", "g3", "g4"), *thing("m:heard-0.12", "hall", 0.0, -0.55), ("m:heard-0.12", "throneP", dict(vis=0.0), 0.04), *ebed("m:heard-0.12", -0.35, -0.35, -0.25), *who("m:heard-0.12", "g3", 0.30, 0.55, PI2 - 0.3, armL=(-2.0, -0.40)), *who("m:heard-0.12", "g4", 0.95, 0.50, -PI2 + 0.3), *nod("m:heard+0.1", "g4", 5), ("m:heard+0.4", "ebed", dict(head=(0, 0, 0.7), sad=0.8, arms=(-0.9, 0.5)), 0.3),
        # he went to the king
        *place("b4-0.10", "hallS", "king", "ebed", "g1", "g3", things=("crownK",)), *court("b4-0.10"), *who("b4-0.10", "g1", -1.00, 0.45, PI2 - 0.2), *who("b4-0.10", "g3", 1.00, 0.45, -PI2 + 0.2), *ebed("b4-0.10", 0.62, -1.05, PI - 0.1, s=0.92), *run("b4-0.05", "ebed", 0.62, -1.05, 0.30, -0.30, 1.7, 0.04, 0.22), ("m:went+1.8", "ebed", dict(face=PI + 0.55), 0.2),
        *place("m:wrong-0.12", "hallS", "ebed", "g1", "g3"), *thing("m:wrong-0.12", "hall", 0.0, -0.10), ("m:wrong-0.12", "throneP", dict(vis=0.0), 0.04), *ebed("m:wrong-0.12", 0.0, -0.20, 0.20, sad=-0.5, armR=(-1.5, 0.35)), *who("m:wrong-0.12", "g1", -0.85, 0.65, 0.6, s=0.88), *who("m:wrong-0.12", "g3", 0.88, 0.65, -0.6, s=0.88), *[(f"m:wrong+{0.25 + 0.22 * i:.2f}", "ebed", dict(armR=(-2.0 if i % 2 == 0 else -1.4, 0.35)), 0.2) for i in range(8)], ("m:die-0.05", "ebed", dict(arms=(-1.3, 0.80), sad=1.0, head=(-0.05, 0, 0)), 0.3),
        # thirty men
        *place("b5-0.10", "hallS", "king", things=("crownK",)), *court("b5-0.10", head=(0.05, 0, 0)), ("b5+0.3", "king", dict(z=0.10, kneel=0.0, y=0.42, arms=(-0.5, 0.2)), 0.45), ("m:thirty-0.1", "king", dict(armR=(-1.9, 0.30)), 0.3), ("m:out-0.1", "king", dict(armR=(-1.4, 0.75)), 0.2), *hop("m:out-0.05", "king", 1, 0.05, 0.14, 0.10),
        # some old rags
        *place("b6-0.10", "store", "ebed", things=("ragA", "ragB", "ragC")), *thing("b6-0.10", "house", 0.0, 0.70), *thing("b6-0.10", "ragA", 0.42, 0.05, 0.0, 1.3), ("b6-0.10", "ragB", dict(vis=0.0), 0.04), ("b6-0.10", "ragC", dict(vis=0.0), 0.04), *ebed("b6-0.10", -1.05, -0.15, PI2 - 0.2), *run("b6-0.05", "ebed", -1.05, -0.15, -0.12, -0.10, 1.0, 0.08, 0.12), ("m:ran+0.9", "ebed", dict(kneel=0.75, lean=-0.20, arms=(-1.1, 0.05), face=PI2 - 0.4), 0.3), ("m:rags-0.25", "ebed", dict(kneel=0.0, lean=0.0, face=0.25, arms=(-1.35, -0.38), joy=0.6), 0.35), ("m:rags-0.28", "ragB", dict(vis=1.0, hold="ebed.robe", x=0.35, y=-0.44, z=0.10, s=0.8), 0.001), ("m:rags-0.27", "ragB", dict(x=0.0, y=-0.33, z=0.60, s=1.0), 0.34), ("m:rags-0.28", "ragA", dict(s=0.8), 0.1),
        # put these under your arms
        *place("m:down-0.12", "pit", "jer", "ebed", "g1", things=("ragC", "cord", "slg")), *pit("m:down-0.12"), *jer("m:down-0.12", 0.0, 0.10, 0.0, z=-0.30, sad=0.8, head=(-0.35, 0, 0)), *ebed("m:down-0.12", 0.88, 0.25, -PI2 + 0.5, z=TOP, kneel=0.70, arms=(-1.25, 0.05), head=(0.25, 0, 0)), *who("m:down-0.12", "g1", -0.95, 0.30, PI2 - 0.4, z=TOP, head=(0.25, 0, 0)), *thing("m:down-0.12", "ragC", 0.20, 0.02, 0.0, 1.0, 1.60), ("m:down-0.12", "slg", dict(vis=0.0), 0.04), ("m:down+0.0", "ragC", dict(z=0.60), 1.6), ("m:down+0.9", "jer", dict(armL=(-2.2, 0.15)), 0.4),
        *place("m:put-0.12", "pit", "jer", things=("slg", "ragC", "cord")), *pit("m:put-0.12"), *jer("m:put-0.12", 0.0, 0.10, 0.0, z=-0.30, head=(-0.2, 0, 0), arms=(-1.3, -0.30)), *thing("m:put-0.12", "ragC", 0.0, -0.215, 0.0, 0.9, 0.345), ("m:put-0.12", "cord", dict(vis=0.0), 0.04), ("m:put-0.12", "slg", dict(hold="jer.robe", x=0.0, y=0.0, z=0.66, s=0.0, vis=1.0), 0.04), ("m:put+0.6", "jer", dict(arms=(-0.4, 1.25)), 0.3), ("m:put+0.60", "ragC", dict(s=0.0, y=0.06, z=0.30), 0.24), ("m:put+0.65", "slg", dict(s=1.0), 0.2), ("m:hurt-0.1", "jer", dict(arms=(-0.25, 0.55), joy=0.8, sad=0.0, head=(-0.30, 0, 0.3)), 0.4), *nod("m:hurt+0.4", "jer", 3),
        # and they pulled
        *place("m:pulled-0.12", "pit", "jer", "ebed", "g1", "g2", "g3", "g4", things=("rop", "rop2", "slg")), *pit("m:pulled-0.12"), *jer("m:pulled-0.12", 0.0, 0.10, 0.0, z=-0.30, arms=(-2.75, 0.10), head=(-0.2, 0, 0)), ("m:pulled-0.12", "slg", dict(s=1.0), 0.04), *who("m:pulled-0.12", "g1", -0.82, 0.25, PI2, z=TOP, arms=(-1.45, 0.0)), *ebed("m:pulled-0.12", 0.82, 0.25, -PI2, z=TOP, arms=(-1.45, 0.0)), *who("m:pulled-0.12", "g2", -1.45, 0.30, PI2, z=TOP, arms=(-1.45, 0.0)), *who("m:pulled-0.12", "g3", 1.45, 0.30, -PI2, z=TOP, arms=(-1.45, 0.0)), ("m:pulled-0.12", "g4", dict(s=0.0), 0.04), *[(f"m:pulled+{0.05 + 0.42 * i:.2f}", n, dict(lean=0.24 if i % 2 == 0 else 0.02), 0.36) for i in range(5) for n in ("g1", "g2", "g3", "ebed")], ("m:pulled+0.05", "jer", dict(z=0.55), "m:up-0.1"),
        ("m:up-0.1", "jer", dict(z=TOP + 0.02), 0.95), ("m:up+1.03", "rop", dict(vis=0.0), 0.04), ("m:up+1.03", "rop2", dict(vis=0.0), 0.04), ("m:up+0.85", "jer", dict(arms=(-2.4, 0.5), joy=1.0, sad=0.0, head=(0, 0, 0), y=-0.06), 0.25), ("m:up+0.85", "g1", dict(arms=(-2.4, 0.4), joy=1.0, lean=0.0), 0.3), ("m:up+0.85", "ebed", dict(arms=(-2.4, 0.4), joy=1.0, lean=0.0), 0.3),
        # his arms
        *place("m:could-0.12", "street", "g1", "g2", "g3", things=("guests",)), *thing("m:could-0.12", "h1", -1.15, 3.0, 0.20, 1.35), *thing("m:could-0.12", "h2", 1.25, 3.1, -0.25, 1.35), *thing("m:could-0.12", "guests", 0.0, 0.70), *who("m:could-0.12", "g1", -0.66, 0.05, 0.15, joy=0.6, armR=(-2.2, 0.5)), *who("m:could-0.12", "g2", 0.02, 0.00, 0.0, joy=0.6, armR=(-2.2, 0.5)), *who("m:could-0.12", "g3", 0.70, 0.05, -0.15, joy=0.6, armR=(-2.2, 0.5)),
        *place("m:one-0.12", "street", "jer", "ebed", things=("ragC",)), *thing("m:one-0.12", "h1", -1.15, 2.7, 0.20, 1.35), *thing("m:one-0.12", "h2", 1.25, 2.8, -0.25, 1.35), *jer("m:one-0.12", -0.32, 0.0, PI2 - 0.55, s=0.92, joy=0.8, armL=(-1.25, 0.05)), *ebed("m:one-0.12", 0.36, 0.0, -PI2 + 0.55, joy=0.8, armR=(-1.35, 0.10)), *thing("m:one-0.12", "ragC", 0.02, -0.42, 0.0, 1.0), ("m:one+1.0", "jer", dict(armL=(-1.5, -0.25), head=(0.25, 0, 0)), 0.4), ("m:one+1.4", "ebed", dict(head=(0.15, 0, 0)), 0.4), *nod("m:one+2.2", "jer", 3),
        # the gentle way
        *place("b10-0.10", "street", "pip", things=("ragA",)), *thing("b10-0.10", "h1", -1.15, 2.4, 0.20, 1.35), *thing("b10-0.10", "h2", 1.25, 2.6, -0.25, 1.35), *thing("b10-0.10", "ragA", 0.42, -0.35, 0.0, 1.1), *pip("b10-0.10", -0.28, -0.38, PI2 - 0.35, s=0.72, head=(0.25, 0, 0)), ("m:who+0.7", "pip", dict(face=0.10, look=0.2, head=(0, 0, 0)), 0.45), *nod("m:gentle-0.05", "pip", 3),
    ],
    shots=[
        ("m:truth-0.12", (0.0, 0.1, 1.42), -90, 3, 4.6, 45, 0.08),
        ("m:didnt-0.12", (0.0, 0.0, 0.90), -90, 5, 4.4, 45, 0.06),
        ("m:let-0.12", (0.0, 0.0, 0.92), -90, 4, 3.9, 45, 0.05),
        ("m:sank-0.25", (0.0, 0.1, 1.42), -90, 3, 4.6, 45, 0.05),
        ("b2-0.10", (0.0, 0.1, 0.62), -90, 4, 2.5, 45, 0.08),
        ("m:man-0.12", (0.0, 0.4, 1.02), -90, 6, 5.0, 45, 0.08),
        ("m:heard-0.12", (0.0, 0.0, 0.92), -90, 5, 4.2, 45, 0.05),
        ("b4-0.10", (0.12, 0.0, 0.88), -90, 5, 4.3, 45, 0.05),
        ("m:wrong-0.12", (0.05, 0.2, 0.96), -90, 9, 5.4, 45, 0.06),
        ("b5-0.10", (0.0, 0.0, 0.96), -90, 3, 3.3, 45, 0.08),
        ("b6-0.10", (0.0, 0.4, 1.04), -90, 4, 4.2, 45, 0.05),
        ("m:down-0.12", (0.0, 0.1, 0.80), -90, 8, 4.4, 45, 0.05),
        ("m:put-0.12", (0.05, 0.1, 1.42), -90, 3, 4.8, 45, 0.06),
        ("m:pulled-0.12", (0.0, 0.1, 0.62), -90, 4, 2.4, 45, 0.08),
        ("m:could-0.12", (0.0, 0.1, 1.50), -90, 3, 5.0, 45, 0.05),
        ("m:one-0.12", (0.0, 0.2, 0.90), -90, 7, 5.0, 45, 0.05),
        ("b10-0.10", (0.0, 0.0, 0.84), -90, 5, 3.7, 45, 0.07),
        (None, (0.05, 0.0, 0.58), -90, 9, 4.0, 45, 0.08),
    ],
    sfx=[("m:mud-0.05", "squeak.wav", 0.05), ("m:mud-0.02", "splash.wav", 0.06), ("m:sank-0.1", "squeak.wav", 0.05), ("m:thirty-0.05", "stomp.wav", 0.06), ("b6-0.05", "zip-up.wav", 0.05), ("m:up+0.0", "slide-down.wav", 0.05), ("m:up+0.8", "ding.wav", 0.09), ("m:one-0.05", "sparkle.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)
