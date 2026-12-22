"""Little Lamb Stories EP30: Balaam's donkey (Numbers 22:21-35). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi

LAY = dict(kneel=1.0, z=-0.345)
UP = dict(kneel=0.0, z=0.0)
A0 = 1.30                                  # the angel's size


def ride(t, **ch):
    """Balaam in the saddle."""
    d = dict(hold="jenny.robe", x=0.0, y=0.10, z=0.655, s=0.95, kneel=0.8, face=0.0, arms=(-0.75, 0.12), head=(0, 0, 0), lean=0.0, joy=0.0, sad=0.0, eyes=0.0)
    d.update(ch)
    return [(t, "balaam", d, 0.04), (t, "legs", dict(vis=1.0), 0.04)]


def walk(t, x, y, face=0.0, **ch):
    d = dict(hold=None, x=x, y=y, z=0.0, s=0.95, kneel=0.0, face=face, arms="down", head=(0, 0, 0), lean=0.0, joy=0.0, sad=0.0, eyes=0.0)
    d.update(ch)
    return [(t, "balaam", d, 0.04), (t, "legs", dict(vis=0.0), 0.04)]


def jen(t, x, y, face=0.0, **ch):
    d = dict(x=x, y=y, z=0.0, kneel=0.0, face=face, head=(0, 0, 0), joy=0.0, sad=0.0, look=0.0, eyes=0.0, s=0.95)
    d.update(ch)
    return [(t, "jenny", d, 0.04)]


def angel(t, x=0.0, y=1.15, on=True, **ch):
    d = dict(x=x, y=y, s=A0 if on else 0.0, face=0.0, armR=(-1.15, 0.45), armL=(-0.35, 0.55), head=(0.06, 0, 0), joy=0.6)
    d.update(ch)
    return [(t, "angel", d, 0.04), (t, "aura", dict(s=1.0 if on else 0.02, lit=1.0 if on else 0.0), 0.04)]


def walls(t, x=None):
    return [(t, "wl", dict(vis=0.0 if x is None else 1.0, x=-(x or 1.0)), 0.04), (t, "wr", dict(vis=0.0 if x is None else 1.0, x=x or 1.0), 0.04)]


def talk(st, t):
    """She speaks on the words of her line."""
    T = st.T
    c = st.state["jenny"]
    m = 0.0
    if T("m:what") - 0.05 <= t <= T("b9") - 0.3:
        for w in st.T.words:
            if w["s"] - 0.03 <= t <= w["e"] + 0.02:
                q = (t - w["s"]) / max(0.12, w["e"] - w["s"])
                n = max(1, round((w["e"] - w["s"]) / 0.17))
                m = max(m, 0.25 + 0.75 * abs(math.sin(math.pi * min(1, max(0, q)) * n)))
    if T("m:let") + 0.15 <= t < T("b8") - 0.25:                    # her mouth surprises her too
        m = max(m, 0.55 * max(0.0, math.sin((t - T("m:let") - 0.15) * 5.2)) ** 2)
    st.P.jenny_pose(st.A["jenny"]["root"], c, t, mouth=m, wide=c["look"], lids=c["eyes"])


EP = dict(
    slug="balaam", title="THE DONKEY WHO TALKED BACK", ref="Numbers 22:21-35",
    verse=['\u201cThe LORD opened', 'the eyes', 'of Balaam.\u201d'],
    verse_ref="NUMBERS 22:31 (KJV)",
    vo=dict(
        text=("This donkey just saved his life. And he's yelling at her.\n"
              'His name was Balaam. He was on his way to do something wrong. For money.\n'
              'So God sent an angel, with a sword, to stand in the road.\n'
              "Balaam didn't see a thing. But his donkey did.\n"
              'So she ran off into a field. And Balaam got mad.\n'
              'The angel moved. So she squeezed against a wall, and squished his foot. And Balaam got madder.\n'
              'The angel moved again. And now there was no way around. So she just... lay down.\n'
              'Balaam was furious! And then... God let the donkey talk.\n'
              '"What did I ever do to you? Haven\'t I always been your donkey? Have I ever done this before?"\n'
              'And Balaam said... "No."\n'
              'Then God opened his eyes. And there was the angel.\n'
              '"Three times, she turned away," said the angel. "If she hadn\'t... you wouldn\'t be here."\n'
              "So the next time something gets in your way... don't get mad too fast. God might be saving you."),
        beats=['This donkey', 'His name', 'So God', "Balaam didn't", 'So she ran', 'The angel moved. So', 'The angel moved again', 'Balaam was furious', '"What did I', 'And Balaam said', 'Then God', '"Three times', 'So the next'],
        marks={'saved': 'saved his', 'yelling': 'yelling', 'wrong': 'something wrong', 'money': 'For money', 'sword': 'a sword', 'stand': 'to stand', 'thing': 'see a thing', 'but': 'But his donkey', 'field': 'a field', 'mad': 'got mad', 'moved': 'moved. So', 'wall': 'a wall', 'foot': 'his foot', 'madder': 'got madder', 'noway': 'no way', 'just': 'she just', 'lay': 'lay down', 'furious': 'furious', 'let': 'let the', 'talk': 'donkey talk', 'what': 'What did', 'always': "Haven't", 'ever': 'Have I ever', 'no': 'No.', 'opened': 'opened', 'there': 'there was the', 'three': 'Three times', 'said': 'said the angel', 'if': 'If she', 'here': 'be here', 'way': 'in your way', 'fast': 'too fast', 'might': 'God might'},
        ),
    music=dict(sad="b7", resolve="b10"),
    endcard_at="m:fast+0.75", push=False, each=talk,
    labels=[("m:mad-0.1", "m:mad+1.3", "HEY!!"), ("m:foot-0.05", "m:foot+0.95", "OWWW!"), ("m:furious", "m:furious+1.5", "GRRRR!")],
    clip_ok=[("legs", "*"), ("aura", "*"), ("wings", "angel"), ("balaam", "jenny"), ("field", "*"), ("sword", "angel")],
    set=dict(road=False, hills=7, stones=10, trees=[(-2.9, 2.6, 1.0), (3.1, 3.0, 0.9)], sun=(-1.7, 4.4, 3.6), clear=[(-1.5, 1.5, -4.4, 3.0), (0.6, 3.2, -0.8, 2.6)],
             decor=[("lane", dict()), ("olive", dict(at=(-2.1, 0.9, 0), s=0.95)), ("field", dict(at=(2.20, 1.0, 0), w=1.8, d=2.5, count=290))]),
    cast=dict(
        jenny=dict(kind="jenny", s=0.95, circles=()),
        balaam=dict(preset="man1", robe=(0.20, 0.36, 0.38), skin=(0.60, 0.41, 0.27), cloth=(0.88, 0.74, 0.46), sash="gold", hair=(0.20, 0.14, 0.10), beard=True, brows=True, s=0.95),
        angel=dict(preset="jesus", mantle=None, robe=(0.97, 0.95, 0.90), hair=(0.52, 0.34, 0.15), beard=False, sash="gold", skin=(0.66, 0.46, 0.31), s=0.0),
        pip=dict(kind="pip", x=0.0, y=-1.1, face=-0.3, s=0.0),
    ),
    props=dict(
        legs=dict(kind="riderlegs", hold="jenny.robe"), pouch=dict(kind="pouch", hold="balaam.R", vis=0.0), coin=dict(kind="coin", hold="balaam.L", x=0.0, y=-0.05, z=0.05, s=0.0),
        wings=dict(kind="wings", hold="angel.robe", x=0.0, y=0.10, z=0.02), sword=dict(kind="sword", hold="angel.R", x=0.0, y=-0.03, z=0.0, s=1.25),
        aura=dict(kind="glow", hold="angel.robe", x=0.0, y=0.40, z=0.95, s=0.02, lit=0.0, args=dict(power=26.0, r=0.55, count=30)),
        gleam=dict(kind="glow", hold="jenny.robe", x=0.0, y=-1.05, z=1.02, s=0.02, lit=0.0, args=dict(power=9.0, r=0.22, count=24)),
        wl=dict(kind="lowwall", x=-1.0, y=0.1, vis=0.0, args=dict(L=5.6)), wr=dict(kind="lowwall", x=1.0, y=0.1, vis=0.0, args=dict(L=5.6)),
    ),
    keys=[
        # the hook: one of them is calm
        *jen("0", -0.30, 0.0, 0.38, **LAY, eyes=0.35, head=(0.0, 0, -0.30)), *walk("0", 0.60, 0.05, -PI2 + 0.55, sad=-0.7, arms=(-2.2, 0.8)), ("1.2", "jenny", dict(head=(0.04, 0, 0.25)), 0.5), *walls("0", 1.05),
        *[(f"m:yelling-{0.6 - 0.22 * k:.2f}" if k < 3 else f"m:yelling+{0.22 * k - 0.6:.2f}", "balaam", dict(arms=(-2.7 if k % 2 else -1.7, 0.55), lean=0.10 if k % 2 else -0.14, z=0.05 if k % 2 else 0.0), 0.2) for k in range(8)], ("m:yelling", "jenny", dict(head=(0.05, 0, -0.38), eyes=0.55), 0.5),
        # on his way, for money
        *walls("b1-0.05"), *jen("b1-0.05", 0.0, 1.55, 0.0, joy=0.5), *ride("b1-0.05", joy=0.8), ("b1", "jenny", dict(y=-0.35), 6.2), ("b1-0.05", "pouch", dict(vis=1.0), 0.04), ("b1-0.05", "balaam", dict(armR=(-1.35, 0.18)), 0.04),
        ("m:money-0.45", "balaam", dict(armL=(-1.70, -0.10), head=(0.18, 0, 0.12), joy=1.0), 0.45), ("m:money-0.15", "coin", dict(s=1.0), 0.2),
        # the angel in the road
        *jen("b2-0.05", 0.0, -1.55, PI), *ride("b2-0.05", armR=(-1.2, 0.2)), ("b2-0.05", "coin", dict(s=0.0), 0.04), ("b2", "jenny", dict(y=-0.95), 2.2), ("b2+0.45", "angel", dict(s=A0, x=0.0, y=1.15), 0.5), ("b2+0.45", "aura", dict(s=1.0, lit=1.0), 0.7), ("m:sword-0.35", "angel", dict(armR=(-1.95, 0.40)), 0.5), ("m:sword-0.20", "jenny", dict(y=-6.0), 0.02),
        # he sees nothing. She does
        *angel("b3-0.05", on=False), *jen("b3-0.05", 0.0, 0.30), *ride("b3-0.05", armR=(-1.45, 0.05), armL=(-1.45, 0.05), head=(0.30, 0, 0), joy=1.0), ("b3", "jenny", dict(y=0.0), 1.6), ("m:thing-0.5", "balaam", dict(head=(0.0, 0, 0.55)), 0.45), ("m:thing+0.25", "balaam", dict(head=(0.0, 0, -0.45)), 0.5),
        ("m:but-0.10", "jenny", dict(look=1.0, joy=1.0, head=(-0.14, 0, 0)), 0.35),
        # into the field
        *jen("b4-0.05", 0.0, 0.10, 0.25, look=1.0, joy=-0.4), *ride("b4-0.05"), ("b4+0.05", "jenny", dict(face=PI2 + 0.20, x=0.55, y=0.18), 0.55), ("b4+0.55", "jenny", dict(x=1.75, y=0.62), 1.0), ("b4+0.1", "balaam", dict(arms=(-2.6, 0.9), lean=0.30, head=(-0.25, 0, 0), sad=0.8), 0.35), ("b4+0.05", "pouch", dict(vis=0.0), 0.04), ("m:field+0.35", "jenny", dict(face=0.55, look=0.3, joy=0.2), 0.6),
        ("m:mad-0.45", "balaam", dict(sad=-0.9, lean=-0.18, arms=(-1.7, 0.75), head=(0.42, 0, 0)), 0.3), ("m:mad+0.1", "balaam", dict(armR=(-2.3, 0.6)), 0.2), ("m:mad+0.35", "balaam", dict(armR=(-1.6, 0.6)), 0.2), ("m:mad+0.60", "balaam", dict(armR=(-2.3, 0.6)), 0.2), ("m:mad+0.85", "balaam", dict(armR=(-1.6, 0.6)), 0.2),
        # between the walls
        *walls("b5-0.05", 0.72), *angel("b5-0.05", -0.24, armR=(-1.95, 0.40)), *jen("b5-0.05", 0.0, -1.75, PI), *ride("b5-0.05"), ("b5", "jenny", dict(y=-1.25), 1.6),
        *angel("m:wall-0.95", on=False), *jen("m:wall-0.95", 0.0, 0.30, 0.0, look=0.8, joy=-0.5), *ride("m:wall-0.95"), ("m:wall-0.90", "jenny", dict(x=0.325, y=0.0, face=0.10, sad=0.8, head=(0.22, 0, -0.65)), 1.3), ("m:foot-0.10", "balaam", dict(head=(-0.38, 0, 0.1), sad=1.0, arms=(-2.4, 0.6), lean=0.12), 0.18), ("m:foot+0.9", "balaam", dict(head=(0.35, 0, 0.3), arms=(-0.7, 0.45), lean=-0.12), 0.35),
        ("m:madder-0.55", "balaam", dict(sad=-1.0, head=(0.45, 0, 0), lean=-0.18, arms=(-1.5, 0.8)), 0.3), *[(f"m:madder+{0.2 * k:.2f}", "balaam", dict(head=(0.45, 0, 0.10 if k % 2 else -0.10), arms=(-1.9 if k % 2 else -1.4, 0.8)), 0.18) for k in range(7)], ("m:foot+0.9", "jenny", dict(look=0.0, sad=0.8, head=(0.12, 0, 0.0)), 0.5),
        # nowhere to go
        *walls("b6-0.05", 0.47), *angel("b6-0.05", 0.0, 0.95, armR=(-1.95, 0.40)), *jen("b6-0.05", 0.0, -1.80, PI), *ride("b6-0.05", sad=-0.6), ("b6", "jenny", dict(y=-1.35), 1.8),
        *angel("m:noway-0.45", on=False), *jen("m:noway-0.45", 0.0, 0.0, 0.0, look=0.9), *ride("m:noway-0.45", sad=-0.6), ("m:noway-0.30", "jenny", dict(head=(0.12, 0, 0.85), sad=0.6), 0.4), ("m:noway+0.45", "jenny", dict(head=(0.15, 0, -0.95)), 0.5), ("m:noway+1.15", "jenny", dict(head=(0.05, 0, 0), look=0.0), 0.4), ("m:just+0.35", "jenny", dict(eyes=0.45, sad=0.4), 0.4),
        ("m:lay-0.10", "jenny", dict(**LAY, head=(0.10, 0, 0)), 0.75), ("m:lay-0.05", "balaam", dict(arms=(-2.3, 0.9), head=(-0.15, 0, 0), sad=0.6), 0.3), ("m:lay+0.75", "balaam", dict(arms=(-0.6, 0.5), head=(0.35, 0, 0), sad=0.0), 0.4),
        # furious
        *walls("b7-0.05", 1.05), *jen("b7-0.05", -0.32, 0.0, 0.30, **LAY, sad=0.7, eyes=0.35), *walk("b7-0.05", 0.55, 0.0, -PI2 + 0.35, sad=-1.0, head=(0.25, 0, 0)), *[(f"b7+{0.25 * k:.2f}", "balaam", dict(arms=(-2.6 if k % 2 else -1.5, 0.6), z=0.09 if k % 2 else 0.0, lean=0.10 if k % 2 else -0.16), 0.22) for k in range(14)], ("b7+3.5", "balaam", dict(arms=(-1.5, 0.6), z=0.0, lean=-0.12), 0.2),
        ("m:let-0.30", "jenny", dict(head=(-0.05, 0, 0.0), sad=0.0, joy=0.6, eyes=0.0, look=0.6), 0.5), ("m:let-0.1", "gleam", dict(s=1.0, lit=1.0), 0.5), ("b8-0.7", "gleam", dict(s=0.02, lit=0.0), 0.5),
        # what did I ever do to you?
        ("b8-0.10", "jenny", dict(look=0.0, sad=0.5, joy=0.0, head=(-0.05, 0.10, -0.55)), 0.35), ("b8-0.05", "balaam", dict(arms=(-2.2, 0.65), head=(0.10, 0, 0), sad=0.0, lean=0.0), 0.2), ("m:what+1.2", "jenny", dict(head=(0.05, -0.08, -0.40)), 0.5), ("m:always-0.05", "jenny", dict(head=(-0.12, 0.12, -0.62), sad=0.3), 0.4), ("m:always+0.8", "balaam", dict(arms=(-1.0, 0.40)), 1.2), ("m:always+1.5", "jenny", dict(head=(0.06, -0.10, -0.45)), 0.4),
        ("m:ever-0.10", "jenny", dict(head=(-0.05, 0.16, -0.55), sad=0.6), 0.4), ("m:ever+1.2", "jenny", dict(head=(0.10, -0.05, -0.50)), 0.4), ("m:ever+0.2", "balaam", dict(arms="down"), 0.8),
        # no.
        ("b9-0.05", "balaam", dict(face=-PI2 + 0.75, head=(0.05, 0, 0.0), arms="down", sad=0.4), 0.04), ("m:no-0.75", "balaam", dict(head=(0.0, 0, 0.62)), 0.5), ("m:no-0.05", "balaam", dict(head=(0.12, 0, 0.45), sad=0.8), 0.25), ("m:no+0.25", "balaam", dict(head=(0.12, 0, 0.75)), 0.25),
        # his eyes are opened
        *walk("b10-0.05", 0.0, 0.0, 0.0, eyes=1.0, head=(0.10, 0, 0)), *jen("b10-0.05", -0.95, 0.35, 0.5, **LAY), ("m:opened-0.05", "balaam", dict(eyes=0.0, head=(-0.12, 0, 0)), 0.25), ("m:opened-0.1", "gleam", dict(hold="balaam.robe", x=0.0, y=-0.75, z=1.35, s=1.0, lit=1.0), 0.04), ("m:opened+0.1", "balaam", dict(arms=(-0.7, 0.8)), 0.4),
        *angel("m:there-0.35", 0.0, 1.05, armR=(-0.75, 0.55)), ("m:there-0.35", "gleam", dict(s=0.02, lit=0.0), 0.04), *walk("m:there-0.35", 0.34, -0.62, PI), *jen("m:there-0.35", -0.46, -0.55, PI - 0.2, **LAY, joy=0.8), ("m:there+0.35", "balaam", dict(kneel=1.0, arms=(-0.9, 0.3)), 0.6), ("m:there+0.85", "balaam", dict(lean=-0.75, head=(0.3, 0, 0)), 0.6),
        # three times
        ("m:three-0.05", "angel", dict(armL=(-1.35, 0.25)), 0.5), ("m:three+1.2", "angel", dict(armL=(-0.6, 0.6), head=(0.10, 0, 0.12)), 0.6),
        *angel("m:if-0.25", on=False), *jen("m:if-0.25", -0.34, 0.0, 0.30, **UP, joy=0.8, head=(0, 0, -0.2)), *walk("m:if-0.25", 0.50, 0.05, -0.25, kneel=0.0, sad=0.5, head=(0.05, 0, 0)), ("m:if+0.7", "balaam", dict(head=(0.0, 0, -0.95)), 0.7), ("m:if+1.0", "jenny", dict(head=(0.0, 0.08, -0.55), eyes=0.30), 0.5), ("m:here-0.2", "balaam", dict(armL=(-1.30, -0.10), armR=(-1.30, -0.10), face=-0.9, head=(0.05, 0, -0.3)), 0.6),
        # so the next time
        *walls("b12-0.05"), *jen("b12-0.05", -0.50, 0.0, 0.30, joy=0.6, head=(0.05, 0, -0.10)), *walk("b12-0.05", 0.20, -0.22, -PI2 + 0.35, joy=1.0, armL=(-1.35, -0.05), armR=(-1.35, 0.05), head=(0.02, 0, -0.1)), ("b12-0.05", "pip", dict(s=0.76, x=0.86, y=-0.55, face=-0.65, look=0.6), 0.04), ("m:way", "jenny", dict(head=(0.12, 0.12, -0.50), eyes=0.5), 0.8), ("m:fast+0.2", "jenny", dict(head=(-0.02, 0, 0.05), eyes=0.0), 0.6), ("m:fast+0.2", "balaam", dict(head=(0.0, 0, 0.75)), 0.7),
    ],
    shots=[
        ("m:yelling-0.62", (-0.16, -0.40, 0.76), -86, 2, 2.2, 47, 0.10),
        ("b1-0.05", (0.10, 0, 0.70), -90, 4, 4.4, 46, 0.12),
        ("m:money-0.50", [("b1", (0, 0.6, 0.86)), ("m:money-0.5", (0, 0.0, 0.92))], -58, 7, 4.6, 45, 0.04),
        ("b2-0.05", (0.04, -0.30, 1.16), -54, 4, 2.7, 47, 0.10),
        ("m:sword-0.20", (0.0, 0.2, 0.98), -90, 9, 5.6, 44, 0.10),
        ("b3-0.05", (0.05, 1.15, 1.22), -90, -6, 3.5, 46, 0.12),
        ("m:but-0.15", (0.0, 0.0, 1.02), -55, 5, 3.5, 46, 0.08),
        ("b4-0.05", (0.04, -0.52, 1.06), -64, 1, 2.0, 46, 0.14),
        ("m:mad-0.50", [("b4", (0.22, 0.2, 0.84)), ("m:field-0.2", (1.62, 0.5, 0.86))], -92, 7, 4.4, 45, 0.04),
        ("b5-0.05", (1.72, 0.5, 1.12), -90, 1, 2.9, 46, 0.10),
        ("m:wall-0.95", (0.0, 0.0, 0.96), -90, 10, 5.8, 44, 0.08),
        ("m:foot-0.30", (0.20, 0.0, 0.88), -80, 6, 3.9, 46, 0.08),
        ("m:madder-0.60", (0.40, 0.0, 0.78), -82, 6, 2.9, 46, 0.10),
        ("b6-0.05", (0.30, 0.0, 1.22), -90, 0, 2.2, 47, 0.08),
        ("m:noway-0.45", (0.0, -0.2, 0.98), -90, 9, 5.6, 44, 0.08),
        ("m:just+0.10", (0.0, -0.35, 1.0), -90, 3, 2.7, 46, 0.08),
        ("b7-0.05", (0.0, 0.0, 0.76), -90, 6, 4.0, 46, 0.08),
        ("m:let-0.35", (0.10, 0, 0.74), -90, 3, 4.5, 46, 0.10),
        ("b8-0.10", (-0.12, -0.45, 0.80), -88, 2, 2.1, 47, 0.12),
        ("m:always-0.15", (-0.26, -0.45, 0.72), -72, 2, 2.0, 47, 0.08),
        ("m:ever-0.15", (0.12, 0, 0.78), -90, 3, 4.1, 46, 0.08),
        ("b9-0.05", (-0.26, -0.45, 0.72), -72, 2, 1.8, 47, 0.10),
        ("b10-0.05", (0.52, 0.0, 1.14), -88, 1, 2.0, 47, 0.10),
        ("m:there-0.35", (0.0, 0.0, 1.10), -90, 2, 2.1, 47, 0.14),
        ("m:three-0.15", (0.0, 0.25, 0.90), -90, 8, 5.4, 44, 0.10),
        ("m:if-0.25", (0.0, 1.05, 1.28), -90, -4, 3.3, 46, 0.10),
        ("b12-0.05", (0.08, 0, 0.82), -90, 3, 3.9, 46, 0.10),
        (None, (0.16, -0.1, 0.88), -90, 5, 4.7, 45, 0.06),
    ],
    sfx=[("b2+0.45", "sparkle.wav", 0.14), ("m:but-0.1", "boing.wav", 0.06), ("m:foot-0.1", "boing.wav", 0.09), ("m:lay-0.1", "zip-up.wav", 0.05), ("m:let-0.1", "sparkle.wav", 0.12), ("m:opened-0.05", "sparkle.wav", 0.12), ("m:there-0.3", "ding.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)
