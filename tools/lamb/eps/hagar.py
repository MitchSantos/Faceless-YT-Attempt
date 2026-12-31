"""Little Lamb Stories EP81: the boy under the bush (Genesis 21:14-19). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(home=("h1", "h2"), dry=("broom",), far=(), well=("wl",), out=())
WHO = ("hagar", "boy", "dad", "pip")
THINGS = ("skin", "loaf", "wl", "ray", "gleam", "tL", "tR", "drop", "hotsun", "broom2", "tumb", "jugw")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    """Her tears; the ball of dry twigs that rolls by."""
    for n, sd in (("tL", -1), ("tR", 1)):
        if st.state[n]["vis"] > 0.5:
            t0 = st.T("m:cried") if t < st.T("b5") else st.T("m:tears-1.5") if t > st.T("b9-0.2") else st.T("m:wrong-1.5")
            st.P.tear_pose(st, t, n, "hagar", sd, t0 + (0.45 if sd > 0 else 0.0))
    if st.state["tumb"]["vis"] > 0.5:
        r = st.A["tumb"]["root"]
        r.rotation_euler.y = st.state["tumb"]["x"] / 0.20


def bush(t, x=0.45, y=0.55, s=0.95):
    return thing(t, "broom", x, y, 0.4, s)


def cry(t, n, k=8, d=0.18):
    return [(t, n, dict(arms=(-2.25, -0.40), head=(0.30, 0, 0), sad=1.0), 0.3)] + [(f"{t}+{0.32 + d * i:.2f}", n, dict(lean=-0.10 if i % 2 == 0 else -0.02), d - 0.02) for i in range(k)]


def walk(t, n, x0, y0, x1, y1, d, h=0.045, dt=0.27):
    return run(t, n, x0, y0, x1, y1, d, h, dt)


BOY = 0.70
EP = dict(
    slug="hagar", title="GOD HEARD THE BOY", ref="Genesis 21",
    verse=["\u201c\u2026for God hath heard the voice", "of the lad where he is.\u201d"],
    verse_ref="GENESIS 21:17 (KJV)",
    vo=dict(
        text=("There was no water left. So she put her boy under a bush. And she walked away.\n"
              "She didn't stop loving him. She just couldn't watch.\n"
              "Hagar and her son had been sent away from home, with some bread, and one bottle of water. And the desert was big. And they got lost.\n"
              "And then the bottle was empty.\n"
              "So she sat down, far away from him. And she cried. And the boy cried, too.\n"
              "And God heard the boy. And a voice came from heaven. \"Hagar, what's wrong? Don't be afraid. God heard him... right where he is.\"\n"
              "\"Get up. Go to him. And take him by the hand.\"\n"
              "And God opened her eyes. And there was a well! Full of water!\n"
              "She ran, and she filled the bottle. And her boy drank, and drank, and drank.\n"
              "Maybe that well was there the whole time. And she just couldn't see it through the tears.\n"
              "When was help closer than you thought?"),
        beats=["There was no water", "She didn't stop loving", "Hagar and her son", "And then the bottle", "So she sat down,", "And God heard the", "\"Get up. Go to", "And God opened her", "She ran, and she", "Maybe that well was", "When was help closer"],
        marks={"put": "So she put", "away": "And she walked away", "couldnt": "She just couldn't watch", "bread": "with some bread", "bottle": "and one bottle", "desert": "And the desert", "lost": "And they got lost", "empty": "was empty", "sat": "So she sat down", "cried": "And she cried", "too": "And the boy cried", "voice": "And a voice", "wrong": "what's wrong", "afraid": "Don't be afraid", "right": "right where he is", "go": "Go to him", "take": "And take him", "eyes": "opened her eyes", "well": "there was a well", "full": "Full of water", "filled": "she filled", "drank": "And her boy drank", "whole": "was there the whole", "just": "And she just couldn't", "tears": "through the tears", "when": "When was help"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:well"),
    endcard_at="b10-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:cried-0.4", "dusk", 0.8), ("m:voice-0.3", "story", 0.6)],
    labels=[("m:lost-0.05", "b3-0.15", "LOST"), ("m:whole-0.5", "m:just-0.15", "THE WHOLE TIME")],
    clip_ok=[(n, "*") for n in THINGS + ("broom", "h1", "h2")], touch=[("hagar", "boy")],
    set=dict(desert=True, road=False, hills=0, stones=9, trees=[], sun=(1.75, 4.6, 4.05), clouds=[], clear=[(-2.6, 2.6, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.75), w=2.4, d=0.85, h=0.55)), ("mound", dict(at=(0.2, 3.95), w=2.1, d=0.8, h=0.40)), ("mound", dict(at=(2.2, 3.7), w=2.3, d=0.85, h=0.62))]),
    cast=dict(
        hagar=dict(preset="woman1", robe=(0.60, 0.34, 0.24), cloth=(0.90, 0.72, 0.42), s=0.0), boy=dict(preset="boy", robe=(0.34, 0.52, 0.50), s=0.0), dad=dict(preset="elder", robe=(0.44, 0.34, 0.46), cloth=(0.92, 0.86, 0.72), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), broom=dict(kind="broom", vis=0.0), broom2=dict(kind="broom", vis=0.0), wl=dict(kind="well", vis=0.0, args=dict(frame=False, pail=False, water=0.36)),
        skin=dict(kind="waterskin", vis=0.0), loaf=dict(kind="loaf", vis=0.0), ray=dict(kind="beam", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), tL=dict(kind="tear", vis=0.0), tR=dict(kind="tear", vis=0.0), drop=dict(kind="tear", vis=0.0, args=dict(r=0.022)), hotsun=dict(kind="glow", vis=0.0, args=dict(power=14.0, r=0.01, count=0, size=0.9)), tumb=dict(kind="tumbleweed", vis=0.0), jugw=dict(kind="splash", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # no water left
        *place("0", "dry", "hagar", "boy", things=("skin",)), *bush("0"), *who("0", "hagar", -0.42, -0.10, PI2 - 0.55, arms=(-1.3, 0.05), sad=0.7), *held("0", "skin", "hagar.L", 0.0, -0.03, 0.02, 0.95, sz=0.8, rx=0.0), ("0.35", "hagar", dict(armL=(-1.85, 0.30)), 0.35), ("0.55", "skin", dict(rx=2.6), 0.4), *[(f"{1.0 + 0.16 * i:.2f}", "hagar", dict(armL=(-1.85 if i % 2 else -1.60, 0.30)), 0.14) for i in range(5)], *who("0", "boy", 0.34, -0.20, -PI2 + 0.50, s=BOY, sad=0.8, head=(-0.15, 0, 0)), ("1.2", "boy", dict(head=(0.3, 0, 0)), 0.4),
        *place("m:put-0.12", "dry", "hagar", "boy"), *bush("m:put-0.12", 0.36, 0.52, 1.05), *who("m:put-0.12", "boy", 0.22, -0.05, -0.15, s=BOY, kneel=0.92, sad=1.0, head=(0.25, 0.15, 0)), *who("m:put-0.12", "hagar", -0.52, -0.30, PI2 - 0.45, kneel=0.45, lean=-0.22, armL=(-1.15, 0.0), armR=(-1.2, 0.0), sad=1.0), ("m:put+1.1", "hagar", dict(kneel=0.0, lean=0.0, arms="down"), 0.45), ("m:away-0.15", "hagar", dict(face=-PI2 - 0.25, head=(0.30, 0, 0)), 0.35), *walk("m:away+0.15", "hagar", -0.52, -0.30, -1.35, -0.42, 1.7), ("m:away+0.2", "boy", dict(head=(0.05, 0, -0.7)), 0.4),
        # she couldn't watch
        *place("b1-0.10", "far", "hagar", things=("broom2",)), *who("b1-0.10", "hagar", 0.0, -0.10, 0.10, sad=1.0, head=(0.2, 0, 0)), *thing("b1-0.10", "broom2", 1.0, 2.6, 0.4, 0.70), ("b1+0.6", "hagar", dict(head=(0.1, 0, 0.75)), 0.6), ("m:couldnt-0.1", "hagar", dict(head=(0.35, 0, -0.35), arms=(-2.25, -0.40)), 0.4),
        # sent away from home
        *place("b2-0.10", "home", "hagar", "boy", "dad", things=("skin", "loaf")), *thing("b2-0.10", "h1", -1.0, 1.50, 0.25, 1.45), *thing("b2-0.10", "h2", 1.15, 2.1, -0.25, 1.35), *who("b2-0.10", "dad", -0.86, 0.10, PI2 - 0.4, sad=0.9, head=(0.2, 0, 0)), *who("b2-0.10", "hagar", 0.20, -0.10, -0.25, sad=0.5, armR=(-1.3, 0.05), armL=(-0.5, 0.15)), *who("b2-0.10", "boy", 0.86, -0.22, -0.45, s=BOY, sad=0.4), *held("b2-0.10", "loaf", "hagar.R", 0.0, -0.05, 0.02, 0.0), *held("b2-0.10", "skin", "hagar.L", 0.0, -0.03, 0.02, 0.0), ("m:bread-0.1", "loaf", dict(s=1.0), 0.15), ("m:bread-0.1", "hagar", dict(armR=(-1.65, 0.15)), 0.25), ("m:bottle-0.1", "skin", dict(s=0.95), 0.15), ("m:bottle-0.1", "hagar", dict(armL=(-1.45, 0.45), armR=(-0.9, 0.1)), 0.25),
        *place("m:desert-0.12", "far", "hagar", "boy", things=("skin", "tumb")), *who("m:desert-0.12", "hagar", -0.95, 0.35, PI2 - 0.2, s=0.62, lean=-0.10, sad=0.5), *who("m:desert-0.12", "boy", -1.45, 0.25, PI2 - 0.2, s=0.48, lean=-0.14, sad=0.8, head=(0.25, 0, 0)), *held("m:desert-0.12", "skin", "hagar.L", 0.0, -0.03, 0.02, 0.80), *walk("m:desert-0.05", "hagar", -0.95, 0.35, 0.55, 0.45, 3.4, 0.03, 0.30), *walk("m:desert-0.05", "boy", -1.45, 0.25, 0.02, 0.35, 3.4, 0.03, 0.28), *thing("m:desert-0.12", "tumb", 1.5, -0.45, 0.0, 1.0, 0.20), ("m:desert-0.05", "tumb", dict(x=-1.6), 3.4), ("m:lost+0.1", "hagar", dict(head=(-0.05, 0, 0.8)), 0.35), ("m:lost+0.7", "hagar", dict(head=(-0.05, 0, -0.8)), 0.5),
        # the bottle was empty
        *place("b3-0.10", "far", "hagar", "boy", things=("skin", "drop")), *who("b3-0.10", "hagar", -0.12, 0.0, 0.10, armL=(-2.15, 0.80), head=(-0.25, 0, -0.45), sad=0.6), *who("b3-0.10", "boy", 0.52, -0.05, -0.75, s=BOY, sad=1.0, head=(-0.35, 0, 0)), *held("b3-0.10", "skin", "hagar.L", 0.0, -0.03, 0.0, 1.0, sz=0.55, rx=2.9), *thing("b3-0.10", "drop", -0.60, -0.16, 0.0, 0.0, 0.98), ("b3+0.75", "drop", dict(s=1.0), 0.1), ("b3+0.95", "drop", dict(z=0.02), 0.45), ("b3+1.42", "drop", dict(vis=0.0), 0.03), ("m:empty+0.1", "hagar", dict(head=(0.30, 0, 0), sad=1.0), 0.4),
        # she sat down far away, and they both cried
        *place("b4-0.10", "dry", "hagar", "boy", things=("tL", "tR")), *bush("b4-0.10", 0.95, 2.75, 0.80), *who("b4-0.10", "boy", 0.86, 2.35, -0.2, s=0.60, kneel=0.92, sad=1.0, head=(0.3, 0, 0)), *who("b4-0.10", "hagar", -0.35, -0.10, 0.20, sad=1.0, head=(0.2, 0, 0)), ("m:sat+0.1", "hagar", dict(kneel=0.92), 0.7), ("m:cried-0.05", "hagar", dict(arms=(-0.9, 0.05), head=(0.28, 0, 0.0)), 0.4), *[(f"m:cried+{0.2 + 0.2 * i:.2f}", "hagar", dict(lean=-0.10 if i % 2 == 0 else -0.02), 0.18) for i in range(8)],
        *place("m:too-0.12", "dry", "boy"), *bush("m:too-0.12", 0.30, 0.45, 1.05), *who("m:too-0.12", "boy", 0.10, -0.05, 0.10, s=BOY, kneel=0.92, sad=1.0), *cry("m:too-0.05", "boy", 14),
        # and God heard the boy
        *place("b5-0.10", "dry", "boy", things=("ray", "gleam")), *bush("b5-0.10", 0.30, 0.45, 1.05), *who("b5-0.10", "boy", 0.10, -0.05, 0.10, s=BOY, kneel=0.92, sad=1.0, arms=(-2.25, -0.40), head=(0.30, 0, 0)), *thing("b5-0.10", "ray", 0.10, 2.10, 0.0, 1.0, lit=0.0), *thing("b5-0.10", "gleam", 0.10, -0.05, 0.0, 1.0, 1.1, lit=0.0), ("b5+0.1", "ray", dict(lit=0.8), 1.0), ("b5+0.2", "gleam", dict(lit=0.6), 0.9), ("b5+0.8", "boy", dict(arms=(-0.5, 0.2), head=(-0.30, 0, 0), sad=0.4), 0.5),
        *place("m:voice-0.12", "far", "hagar", things=("ray", "tL", "tR", "gleam")), *who("m:voice-0.12", "hagar", 0.0, -0.10, 0.10, kneel=0.92, sad=1.0, arms=(-2.25, -0.40), head=(0.30, 0, 0)), *thing("m:voice-0.12", "ray", 0.0, 0.85, 0.0, 1.0, lit=0.2), *thing("m:voice-0.12", "gleam", 0.0, 0.0, 0.0, 1.2, 1.4, lit=0.3), ("m:voice-0.05", "ray", dict(lit=1.0), 1.0), ("m:voice+0.6", "hagar", dict(arms=(-0.8, 0.3), head=(-0.30, 0, 0)), 0.5), ("m:afraid-0.1", "hagar", dict(sad=0.4), 0.6), ("m:right-0.6", "hagar", dict(head=(-0.05, 0, 0.9)), 0.5), ("m:right+0.3", "hagar", dict(face=0.75), 0.5),
        # get up, and take his hand
        *place("b6-0.10", "dry", "hagar", "boy", things=("ray",)), *bush("b6-0.10", 0.72, 0.62, 1.05), *who("b6-0.10", "boy", 0.46, -0.18, -0.65, s=BOY, kneel=0.92, sad=0.8, head=(0.2, 0, 0), armR=(-0.95, 0.05), armL=(0.75, 0.10)), *who("b6-0.10", "hagar", -1.05, -0.25, PI2 - 0.35, kneel=0.80), *thing("b6-0.10", "ray", 0.45, 2.10, 0.0, 1.0, lit=0.4), ("b6+0.05", "hagar", dict(kneel=0.0), 0.4), *run("m:go-0.1", "hagar", -1.05, -0.25, 0.01, -0.16, 0.9, 0.06, 0.18), ("m:go+0.5", "boy", dict(head=(-0.20, 0, 0), sad=0.2), 0.3), ("m:take-0.1", "hagar", dict(armL=(-0.78, 0.0), kneel=0.12), 0.35), ("m:take+0.1", "boy", dict(armR=(-1.75, 0.05), armL=(-0.15, 0.08), kneel=0.0, face=-1.20), 0.5), ("m:take+0.5", "hagar", dict(lean=0.0, joy=0.5, sad=0.0), 0.3), ("m:take+0.6", "boy", dict(joy=0.4, sad=0.0), 0.3),
        # there was a well!
        *place("b7-0.10", "well", "hagar", "boy", things=("gleam",)), *thing("b7-0.10", "wl", 0.0, -0.45, 0.0, 1.15), *thing("b7-0.10", "gleam", 0.0, -0.30, 0.0, 1.2, 0.9, lit=0.1), *who("b7-0.10", "hagar", -0.42, 0.42, 0.45, eyes=1.0, head=(0.15, 0, 0)), *who("b7-0.10", "boy", 0.42, 0.42, -0.45, s=BOY, head=(0.0, 0, 0.6)), ("m:eyes-0.05", "hagar", dict(eyes=0.0), 0.12), ("m:well-0.1", "hagar", dict(arms=(-1.3, 0.8), joy=1.0, head=(0.20, 0, 0)), 0.25), ("m:well-0.05", "gleam", dict(lit=0.8), 0.5), ("m:well+0.1", "boy", dict(arms=(-2.5, 0.45), joy=1.0, head=(0.1, 0, 0)), 0.25), *hop("m:well+0.3", "boy", 7, 0.10, 0.13), *hop("m:full-0.1", "hagar", 3, 0.07, 0.14),
        # and he drank, and drank, and drank
        *place("b8-0.10", "well", "hagar", things=("skin", "jugw")), *thing("b8-0.10", "wl", 0.30, -0.34, 0.0, 0.95), *who("b8-0.10", "hagar", -1.15, 0.12, PI2 - 0.10, joy=0.8), *held("b8-0.10", "skin", "hagar.L", 0.0, -0.03, 0.02, 0.95, sz=0.55), *run("b8+0.0", "hagar", -1.15, 0.12, -0.17, 0.23, 0.7, 0.08, 0.15), ("b8+0.42", "hagar", dict(face=0.66, armL=(-1.75, -0.20)), 0.33),
        ("m:filled-0.35", "hagar", dict(lie=-0.17, kneel=0.25, armL=(-1.62, -0.40), head=(0.15, 0, 0)), 0.3), ("m:filled-0.30", "skin", dict(sz=0.95, rx=-0.50, rz=0.66, x=0.03, y=-0.06, z=0.0), 0.3), ("m:filled+0.75", "hagar", dict(lie=0.0, kneel=0.0, armL=(-1.75, -0.20), head=(0, 0, 0)), 0.35), ("m:filled+0.75", "skin", dict(sz=1.05, rx=0.0, x=0.0, y=-0.03, z=0.02), 0.35), ("b8-0.10", "jugw", dict(vis=1.0, x=0.22, y=-0.24, z=0.36, s=0.0), 0.04), ("m:filled-0.05", "jugw", dict(s=0.4), 0.15), ("m:filled+0.15", "jugw", dict(s=0.0), 0.3),
        *place("m:drank-0.12", "well", "hagar", "boy", things=("skin",)), *thing("m:drank-0.12", "wl", 0.05, 0.80, 0.0, 1.15), *who("m:drank-0.12", "boy", 0.14, -0.15, -0.55, s=BOY, arms=(-2.45, -0.10), head=(-0.42, 0, 0), eyes=1.0), *who("m:drank-0.12", "hagar", -0.44, -0.12, PI2 - 0.40, kneel=0.35, armL=(-1.75, 0.0), joy=1.0), *thing("m:drank-0.12", "skin", 0.05, -0.34, -0.55, 0.85, 0.71, rx=-1.62), *[(f"m:drank+{0.32 * i:.2f}", "boy", dict(head=(-0.48 if i % 2 else -0.36, 0, 0)), 0.3) for i in range(14)], ("m:drank+3.4", "skin", dict(rx=-0.15, x=0.01, z=0.64, y=-0.40), 0.3), ("m:drank+3.4", "boy", dict(head=(-0.05, 0, 0), eyes=0.0, joy=1.0, arms=(-1.9, -0.10)), 0.3), ("m:drank+3.5", "hagar", dict(armL=(-1.2, 0.2)), 0.35),
        # the well was there the whole time
        *place("b9-0.10", "well", "hagar", things=("tL", "tR")), *thing("b9-0.10", "wl", 0.62, 0.95, 0.0, 1.10), *who("b9-0.10", "hagar", -0.35, -0.15, 0.10, kneel=0.92, sad=1.0, head=(0.28, 0, 0), arms=(-0.9, 0.05)), *[(f"b9+{0.3 + 0.22 * i:.2f}", "hagar", dict(lean=-0.10 if i % 2 == 0 else -0.02), 0.2) for i in range(16)], ("m:tears-0.3", "hagar", dict(arms=(-2.25, -0.40)), 0.4),
        # when was help closer than you thought?
        *place("b10-0.10", "well", "pip"), *thing("b10-0.10", "wl", 0.45, 0.15, 0.0, 0.95), *pip("b10-0.10", -0.42, -0.35, PI2 + 0.35, s=0.72), ("b10+1.3", "pip", dict(face=0.10, look=0.2), 0.45), *hop("b10+2.1", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("m:put-0.12", (0.02, 0.0, 0.86), -90, 5, 4.4, 45, 0.06),
        ("b1-0.10", (-0.12, 0.0, 0.72), -90, 6, 4.6, 45, 0.06),
        ("b2-0.10", (0.12, 0.0, 0.92), -90, 4, 3.3, 45, 0.05),
        ("m:desert-0.12", (-0.02, 0.0, 0.86), -90, 5, 5.0, 45, 0.06),
        ("b3-0.10", (-0.15, 0.3, 0.80), -90, 9, 5.6, 45, 0.06),
        ("b4-0.10", (0.10, 0.0, 0.94), -90, 3, 3.6, 45, 0.05),
        ("m:too-0.12", (0.16, 0.4, 0.74), -90, 5, 4.6, 45, 0.06),
        ("b5-0.10", (0.12, 0.0, 0.50), -90, 6, 3.0, 45, 0.05),
        ("m:voice-0.12", (0.12, 0.2, 0.86), -90, 7, 4.8, 45, 0.10),
        ("b6-0.10", (0.0, 0.0, 0.80), -90, 5, 3.8, 45, 0.08),
        ("b7-0.10", (-0.05, 0.0, 0.78), -90, 6, 4.4, 45, 0.06),
        ("b8-0.10", (0.0, 0.0, 0.78), -90, 13, 4.2, 45, 0.08),
        ("m:drank-0.12", (0.06, 0.0, 0.74), -90, 11, 4.2, 45, 0.05),
        ("b9-0.10", (-0.12, 0.0, 0.70), -90, 5, 3.6, 45, 0.08),
        ("m:whole-0.45", (-0.35, 0.0, 0.62), -90, 4, 2.8, 45, 0.02),
        ("b10-0.10", (0.10, 0.2, 0.66), -90, 8, 4.6, 45, 0.10),
        (None, (0.02, -0.1, 0.52), -90, 9, 4.0, 45, 0.08),
    ],
    sfx=[("1.0", "drip.wav", 0.06), ("m:desert-0.1", "wind_mighty.wav", 0.05), ("b3+1.38", "drip.wav", 0.09), ("b5+0.1", "sparkle.wav", 0.05), ("m:eyes-0.05", "ding.wav", 0.05), ("m:well-0.1", "sparkle.wav", 0.09), ("m:filled-0.1", "splash.wav", 0.07), ("m:drank+3.3", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)
