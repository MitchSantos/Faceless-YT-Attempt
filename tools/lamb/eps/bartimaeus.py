"""Little Lamb Stories EP29: blind Bartimaeus (Mark 10:46-52). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi
SX, SY = -0.78, 0.30                      # where he sits
WALK = {"c1": (-0.62, 0.34), "c2": (-1.18, -0.36), "c3": (0.62, 0.40), "c4": (0.58, -0.40), "boy": (0.05, 0.62), "d1": (-1.30, 0.42), "d2": (1.16, 0.10)}
HUSH = ("c1", "c2", "c3")


def place(t, names, **ch):
    return [(t, n, dict(ch), 0.04) for n in names]


def crowd(t, x, y=0.0, on=True, face=0.0, **ch):
    return [(t, n, dict(x=x + dx, y=y + dy, s=(0.70 if n == "boy" else 0.95) if on else 0.0, face=face, **ch), 0.04) for n, (dx, dy) in WALK.items()]


def go(t, dx, dur, x0, y=0.0, names=None):
    return [(t, n, dict(x=x0 + dx + a, y=y + b), dur) for n, (a, b) in WALK.items() if names is None or n in names]


def seated(t, **ch):
    d = dict(s=0.95, x=SX, y=SY, z=0.0, face=0.25, kneel=1.0, eyes=1.0, arms="hold", head=(0, 0, 0), lean=0.0, joy=0.0, sad=0.0)
    d.update(ch)
    return [(t, "bart", d, 0.04), (t, "cloak", dict(hold="bart.robe", x=0.0, y=0.0, z=0.445, rx=0.0, rz=0.0, vis=1.0), 0.04)]


def hushers(t, on=True, at=None):
    """Three faces lean over him, a finger to their lips."""
    o = []
    for i, (n, x, y, f) in enumerate(at or (("c1", SX - 0.66, SY - 0.10, 0.75), ("c2", SX + 0.06, SY + 0.66, 0.0), ("c3", SX + 0.70, SY - 0.06, -0.75))):
        o += [(t, n, dict(x=x, y=y, s=0.95 if on else 0.0, face=f, armR=(-2.10, -0.50), armL="down", head=(0.16, 0, 0), lean=-0.16, joy=0.0), 0.04), (t, f"h{i + 1}", dict(vis=1.0 if on else 0.0), 0.04)]
    return o


def lens(st, t):
    """A blind man's story: the dark, and then the first light he sees, out of focus until it is a face."""
    import bpy
    T = st.T
    q = lambda a, b: min(1.0, max(0.0, (t - T(a)) / (T(b) - T(a))))    # noqa: E731
    k = 0.0
    if T("m:crowd-0.10") <= t < T("m:its"):
        k = 1 - q("m:what+0.9", "m:its-0.1") if t > T("m:what+0.9") else q("m:crowd-0.10", "m:crowd+0.25")
    if T("m:healed+0.35") <= t < T("m:was"):
        k = q("m:healed+0.35", "m:healed+0.75") if t < T("b10") else 1 - stage.smooth(q("b10+0.15", "b10+1.15"))
    vs = bpy.context.scene.view_settings
    if not hasattr(st, "expo"):
        st.expo, st.fstop = vs.exposure, st.cam.data.dof.aperture_fstop
    vs.exposure = st.expo - 9.0 * k ** 0.7
    d = st.cam.data.dof
    d.aperture_fstop = st.fstop
    if T("b10-0.05") <= t < T("m:was+1.2"):
        u = 1 - stage.smooth(q("b10+0.5", "m:was-0.35"))
        d.aperture_fstop = st.fstop * (1 - 0.92 * u)
        d.focus_distance *= 1 - 0.72 * u


EP = dict(
    slug="bartimaeus", title="HE WOULDN'T BE QUIET", ref="Mark 10:46-52",
    verse=["\u201cGo thy way;", "thy faith hath", "made thee whole.\u201d"],
    verse_ref="MARK 10:52 (KJV)",
    vo=dict(
        text=("Everybody told him to be quiet. So he shouted even louder.\n"
              "Bartimaeus was blind. Every day he sat by the road, outside Jericho, and begged.\n"
              "One day he heard a crowd go by. \"What's happening?\" \"It's Jesus! Jesus of Nazareth!\"\n"
              "So he shouted. \"Jesus! Have mercy on me!\"\n"
              "\"Shh! Be quiet!\" they told him.\n"
              "But he shouted all the more. \"Son of David! Have mercy on me!\"\n"
              "And Jesus... stopped. \"Call him,\" he said.\n"
              "Bartimaeus threw off his cloak, jumped up, and came to Jesus.\n"
              "\"What do you want me to do for you?\" \"Teacher... I want to see.\"\n"
              "\"Go,\" said Jesus. \"Your faith has healed you.\"\n"
              "And the first face he saw... was Jesus.\n"
              "He never sat by that road again. He got up, and followed him.\n"
              "So if Jesus stopped for you today... what would you ask him for?"),
        beats=["Everybody told", "Bartimaeus was", "One day", "So he shouted. \"", "\"Shh!", "But he shouted", "And Jesus...", "Bartimaeus threw", "\"What do you want", "\"Go", "And the first", "He never", "So if"],
        marks={"quiet": "be quiet", "louder": "even louder", "blind": "blind", "road": "by the road", "begged": "begged", "crowd": "a crowd", "what": "What's", "its": "It's Jesus", "naz": "of Nazareth", "jesus4": "Jesus! Have", "mercy4": "mercy on", "shh": "Shh", "told5": "they told", "more": "all the more", "son": "Son of", "mercy6": "mercy on", "stopped": "stopped", "call": "Call him", "threw": "threw off", "jumped": "jumped", "came": "came to", "want": "want me", "teacher": "Teacher", "see": "I want to see", "go": "Go", "faith": "Your faith", "healed": "healed", "first": "the first", "was": "was Jesus", "never": "never sat", "followed": "followed", "if": "if Jesus", "ask": "ask him"},
        ),
    music=dict(sad="b1", resolve="b10"),
    endcard_at="m:if-0.1",
    after=lens,
    mood=[("0", "story", 0.04), ("m:never", "firstlight", 2.0)],
    labels=[("m:crowd+0.15", "m:crowd+0.95", "footsteps..."), ("m:crowd+0.95", "m:what+0.05", "voices..."), ("m:son-0.05", "m:mercy6-0.05", "SON OF DAVID!")],
    clip_ok=[("cloak", "*"), ("pile", "*"), ("gate", "*")],
    near={("boy", "bart"): 0.40},
    set=dict(road=(-0.55, 1.25), hills=0, stones=8, trees=[], sun=(2.1, 4.4, 3.3), clouds=[(-2.7, 4.1, 4.9, 0.9), (1.2, 4.1, 5.6, 0.8), (3.2, 4.1, 4.5, 0.7)],
             decor=[("palm", dict(at=(-3.0, 0.75, 0), s=1.05)), ("palm", dict(at=(2.75, 0.85, 0), s=0.95, rz=2.0)), ("palm", dict(at=(2.2, 1.05, 0), s=0.70, rz=4.0))]),
    cast=dict(
        bart=dict(preset="man3", robe=(0.52, 0.46, 0.38), cloth=None, hair=(0.17, 0.11, 0.07), brows=True, s=0.0),
        jesus=dict(preset="jesus", s=0.0),
        c1=dict(preset="man1", s=0.0), c2=dict(preset="woman2", s=0.0), c3=dict(preset="man2", s=0.0), c4=dict(preset="woman3", s=0.0), d1=dict(preset="man4", s=0.0), d2=dict(preset="woman1", s=0.0),
        boy=dict(preset="boy", h=0.85, robe=(0.80, 0.46, 0.24), s=0.0),
        pip=dict(kind="pip", x=0.0, y=-1.1, face=-0.3, s=0.0),
    ),
    props=dict(
        gate=dict(kind="gate", x=0.55, y=1.60), bowl=dict(kind="begbowl", x=SX + 0.34, y=SY - 0.46, args=dict(coins=1)),
        cloak=dict(kind="cloak", hold="bart.robe", x=0.0, y=0.0, z=0.445), pile=dict(kind="blanket", x=SX, y=SY, z=0.0, s=0.95, vis=0.0, args=dict(flat=True, L=0.80, w=0.34, col=(0.30, 0.23, 0.18), trim=(0.25, 0.19, 0.15))),
        **{f"h{i}": dict(kind="finger", hold=f"c{i}.R", vis=0.0) for i in (1, 2, 3)},
        coin=dict(kind="coin", x=SX + 0.34, y=SY - 0.46, z=0.55, s=0.0, args=dict(metal="copper", r=0.045)),
        light=dict(kind="glow", hold="jesus.robe", x=0.0, y=-0.35, z=1.15, s=0.02, lit=0.0, args=dict(power=14.0, r=0.30, count=34)),
    ),
    keys=[
        # the hook: hush!
        *seated("0", face=0.0), *hushers("0"), ("0", "bart", dict(head=(-0.10, 0, 0.35), arms=(-1.4, 0.4)), 0.04), ("0.5", "bart", dict(head=(-0.05, 0, -0.35)), 0.6), ("0.7", "c1", dict(head=(0.22, 0, 0.1)), 0.4), ("1.0", "c3", dict(head=(0.22, 0, -0.1)), 0.4),
        ("m:louder-0.55", "bart", dict(head=(-0.38, 0, 0), arms=(-2.25, 0.55), kneel=0.75), 0.35), *[(f"m:louder-{0.35 - 0.1 * i:.2f}", n, dict(arms=(-1.9, 0.75), lean=0.22, head=(-0.1, 0, 0)), 0.25) for i, n in enumerate(HUSH)], *place("m:louder-0.35", ("h1", "h2", "h3"), vis=0.0),
        # every day, by the road
        *seated("b1"), *place("b1", HUSH, s=0.0, lean=0.0, head=(0, 0, 0), arms="down"), ("b1", "c4", dict(s=0.95, x=1.30, y=-0.55, face=-PI2), 0.04), ("b1+0.05", "c4", dict(x=-2.4), 5.2), ("b1", "d1", dict(s=0.95, x=-1.9, y=-0.85, face=PI2), 0.04), ("b1+0.05", "d1", dict(x=2.0), 6.0), ("m:blind-0.2", "bart", dict(head=(-0.1, 0, 0.3)), 0.6), ("m:blind+0.6", "bart", dict(head=(0.05, 0, -0.2)), 0.7),
        *place("m:begged-0.75", ("c4", "d1"), s=0.0), ("m:begged-0.75", "bart", dict(armR=(-1.05, 0.10), armL=(-0.6, 0.1), head=(0.12, 0, 0.1)), 0.04), ("m:begged-0.35", "coin", dict(s=1.0), 0.04), ("m:begged-0.35", "coin", dict(z=0.10), 0.30), ("m:begged-0.02", "coin", dict(s=0.0), 0.04),
        # a crowd: he hears it before anybody tells him
        ("b2-0.05", "bart", dict(armR="hold", head=(0.05, 0, 0.0)), 0.04), ("m:crowd-0.6", "bart", dict(head=(-0.08, 0.16, -0.75)), 0.45),
        ("m:what+0.6", "bart", dict(armR=(-1.5, 0.35), head=(-0.2, 0, -0.55), face=0.55), 0.04), ("m:what+0.6", "boy", dict(s=0.80, x=SX + 0.62, y=SY + 0.10, face=-PI2 + 0.4, arms="down", head=(0.1, 0, 0)), 0.04), ("m:its-0.15", "boy", dict(armL=(-1.55, 0.45), face=0.45, joy=1.0, head=(0, 0, 0.5)), 0.35), ("m:its+0.5", "boy", dict(z=0.06), 0.15), ("m:its+0.65", "boy", dict(z=0.0), 0.15),
        ("m:naz-0.25", "boy", dict(s=0.0, armL="down"), 0.04), *crowd("m:naz-0.25", 2.35, -0.55, face=-PI2), ("m:naz-0.25", "jesus", dict(s=1.0, x=2.35, y=-0.55, face=-PI2), 0.04), ("m:naz-0.2", "jesus", dict(x=1.35), 1.9), *go("m:naz-0.2", -1.0, 1.9, 2.35, -0.55),
        # he shouts
        *crowd("b3-0.08", 2.0, -0.62, face=-PI2), *place("b3-0.08", ("d1",), s=0.0), ("b3-0.08", "jesus", dict(x=2.0, y=-0.62), 0.04), ("b3-0.03", "jesus", dict(x=0.95), 3.6), *go("b3-0.03", -1.05, 3.6, 2.0, -0.62), ("b3-0.08", "bart", dict(face=0.75, arms=(-1.5, 0.3), head=(-0.1, 0, 0)), 0.04), ("m:jesus4-0.15", "bart", dict(arms=(-2.45, 0.40), head=(-0.42, 0, 0), kneel=0.8), 0.35), ("m:mercy4", "bart", dict(arms=(-2.1, 0.70)), 0.3),
        # shh
        *crowd("b4-0.08", 0, 0, False), ("b4-0.08", "jesus", dict(s=0.0), 0.04), *hushers("b4-0.08"), ("b4-0.08", "bart", dict(face=0.0, kneel=1.0, arms="hold", head=(-0.1, 0, 0.3)), 0.04), ("m:told5-0.2", "bart", dict(head=(0.30, 0, 0), sad=0.7), 0.5),
        # louder
        *hushers("b5-0.08", False), *place("b5-0.08", HUSH, lean=0.0, head=(0, 0, 0), arms="down"), ("b5-0.08", "bart", dict(sad=0.0, head=(0.2, 0, 0), arms="hold"), 0.04), ("m:more", "bart", dict(head=(-0.05, 0, 0)), 0.4), ("m:son-0.25", "bart", dict(arms=(-2.35, 0.55), head=(-0.42, 0, 0), kneel=0.65), 0.25), *[(f"m:son+{0.1 + 0.22 * k:.2f}", "bart", dict(head=(-0.42 if k % 2 else -0.34, 0, 0.10 * (1 if k % 2 else -1)), arms=(-2.35 if k % 2 else -2.15, 0.55 if k % 2 else 0.70)), 0.2) for k in range(13)],
        # and Jesus stops
        *crowd("b6-0.08", 1.55, -0.60, face=-PI2), *place("b6-0.08", ("d1",), s=0.0), ("b6-0.08", "jesus", dict(s=1.0, x=1.55, y=-0.60, face=-PI2, arms="down", head=(0, 0, 0)), 0.04), ("b6-0.03", "jesus", dict(x=0.62), 1.35), *go("b6-0.03", -0.93, 1.35, 1.55, -0.60), ("m:stopped-0.05", "jesus", dict(head=(-0.05, 0, 0.40)), 0.5), *[(f"m:stopped+{0.1 + 0.08 * i:.2f}", n, dict(lean=-0.12 if i % 2 else 0.12, head=(0, 0, 0.3 if i % 2 else -0.3)), 0.2) for i, n in enumerate(WALK)], *[(f"m:stopped+{0.45 + 0.08 * i:.2f}", n, dict(lean=0.0), 0.3) for i, n in enumerate(WALK)],
        ("m:call-0.35", "jesus", dict(face=-0.45, head=(-0.02, 0, -0.15), joy=0.7), 0.45), *place("m:call-0.45", ("c2", "d1"), s=0.0), ("m:call-0.1", "jesus", dict(armR=(-1.25, 0.30)), 0.4),
        # the cloak flies, and he runs
        *crowd("b7-0.08", 0, 0, False, lean=0.0, head=(0, 0, 0)), ("b7-0.08", "jesus", dict(s=0.0, armR="down"), 0.04), ("b7-0.08", "bart", dict(face=0.35, kneel=1.0, arms="hold", head=(-0.1, 0, 0), joy=0.6), 0.04), ("m:threw-0.15", "bart", dict(kneel=0.0, arms=(-2.5, 0.8), head=(-0.2, 0, 0)), 0.30), ("m:threw", "cloak", dict(hold=None, x=SX, y=SY + 0.06, z=0.92, rz=0.35), 0.04), ("m:threw+0.02", "cloak", dict(x=SX - 0.75, y=SY + 0.25, z=1.55, rx=1.1, rz=1.6), 0.42), ("m:threw+0.44", "cloak", dict(x=SX - 1.0, y=SY + 0.30, z=0.35, rx=2.4, rz=2.6), 0.40), ("m:threw+0.86", "cloak", dict(vis=0.0), 0.04), ("m:threw+0.86", "pile", dict(vis=1.0, x=SX - 0.95, y=SY + 0.25), 0.04),
        ("m:jumped-0.10", "bart", dict(z=0.22), 0.20), ("m:jumped+0.10", "bart", dict(z=0.0, arms=(-1.35, 0.30)), 0.20),
        ("m:came-0.35", "boy", dict(s=0.80, x=SX + 0.55, y=-0.70, face=PI2, armL=(-0.25, 0.60), armR="down", joy=1.0), 0.04), ("m:came-0.35", "bart", dict(x=SX, y=-0.70, face=PI2, armR=(-1.0, 0.45), armL=(-1.35, 0.25)), 0.04), ("m:came-0.30", "bart", dict(x=-0.18), 1.9), ("m:came-0.30", "boy", dict(x=0.42), 1.9), ("m:came-0.35", "jesus", dict(s=1.0, x=1.12, y=-0.70, face=-PI2, joy=1.0, arms="open"), 0.04),
        # what do you want?
        ("b8-0.08", "boy", dict(s=0.0), 0.04), ("b8-0.08", "bowl", dict(x=-0.98, y=0.10), 0.04), ("m:never-0.12", "bowl", dict(x=SX + 0.34, y=SY - 0.46), 0.04), ("m:followed-1.75", "bowl", dict(x=SX + 0.42, y=SY + 0.14), 0.04), ("b8-0.08", "bart", dict(x=-0.42, y=-0.40, face=PI2 - 0.42, arms=(-0.75, 0.1), head=(-0.05, 0, 0), joy=0.0), 0.04), ("b8-0.08", "jesus", dict(x=0.42, y=-0.40, face=-PI2 + 0.42, arms="down", head=(0.02, 0, 0), joy=0.8), 0.04), ("b8-0.08", "c1", dict(s=0.92, x=-1.10, y=0.55, face=0.5), 0.04), ("b8-0.08", "c2", dict(s=0.92, x=-0.42, y=0.72, face=0.1), 0.04), ("b8-0.08", "c3", dict(s=0.92, x=0.42, y=0.74, face=-0.1), 0.04), ("b8-0.08", "c4", dict(s=0.92, x=1.12, y=0.55, face=-0.5), 0.04),
        ("m:want-0.2", "jesus", dict(armR=(-1.0, 0.28)), 0.5), ("m:teacher-0.2", "jesus", dict(armR="down"), 0.5), ("m:teacher", "bart", dict(head=(-0.22, 0, 0)), 0.5), ("m:see-0.1", "bart", dict(arms=(-1.75, -0.22), head=(-0.12, 0, 0), sad=0.4), 0.6),
        # your faith has healed you
        *place("b9-0.08", ("c1", "c2", "c3", "c4"), s=0.92), ("b9-0.08", "bart", dict(arms="pray", sad=0.0), 0.04), ("b9-0.08", "light", dict(s=1.0, lit=1.0), 1.0), ("b9-0.08", "jesus", dict(joy=1.0), 0.04), ("m:faith-0.4", "jesus", dict(armR=(-1.55, 0.05), armL=(-0.5, 0.1)), 0.6), ("m:faith", "bart", dict(head=(-0.20, 0, 0)), 0.6),
        # the first face
        *place("b10-0.05", ("c1", "c2", "c3", "c4"), s=0.0), ("b10-0.05", "bart", dict(s=0.0), 0.04), ("b10-0.05", "light", dict(y=0.42, z=1.50), 0.04), ("b10-0.05", "jesus", dict(x=0.0, y=-0.40, face=0.0, arms=(-0.55, 0.35), head=(0.03, 0, 0.12), joy=1.0), 0.04), ("m:was", "jesus", dict(head=(0.03, 0, -0.04)), 0.8),
        ("m:was+1.15", "jesus", dict(s=0.0), 0.04), ("m:was+1.15", "light", dict(s=0.02, lit=0.0), 0.04), ("m:was+1.15", "bart", dict(s=1.0, x=0.0, y=-0.45, face=0.0, eyes=0.0, arms=(-1.9, 0.75), head=(-0.12, 0, 0), joy=1.0), 0.04),
        # he never sat there again
        ("m:never-0.12", "bart", dict(s=0.0), 0.04), ("m:never-0.12", "pile", dict(x=SX - 0.10, y=SY + 0.05), 0.04),
        *crowd("m:followed-1.75", -0.35, -0.60, face=PI2), *place("m:followed-1.75", ("c2", "c4", "d1"), s=0.0), ("m:followed-1.75", "jesus", dict(s=1.0, x=0.10, y=-0.62, face=PI2, arms="down", head=(0, 0, 0)), 0.04), ("m:followed-1.70", "jesus", dict(x=1.35), 3.2), *go("m:followed-1.70", 1.25, 3.2, -0.35, -0.60), ("m:followed-1.75", "bart", dict(s=1.0, x=-0.62, y=-0.62, face=PI2 - 0.2, arms="down", head=(-0.2, 0, 0)), 0.04), ("m:followed-1.70", "bart", dict(x=0.63), 3.2), ("m:followed-1.2", "bart", dict(head=(-0.35, 0, -0.7), armR=(-1.5, 0.6)), 0.5), ("m:followed-0.2", "bart", dict(head=(-0.2, 0, 0.5), arms=(-2.2, 0.6)), 0.5),
        # what would you ask him for?
        *crowd("b12-0.08", 0, 0, False), ("b12-0.08", "bart", dict(s=0.0), 0.04), ("b12-0.08", "jesus", dict(x=0.42, y=-0.35, face=-0.25, arms="down", joy=1.0), 0.04), ("b12-0.08", "pip", dict(s=0.85, x=-0.34, y=-1.05, face=0.4, look=0.6), 0.04), ("m:ask-0.1", "jesus", dict(armR=(-0.85, 0.40), head=(0.12, 0, -0.1)), 0.6), ("m:ask+0.6", "pip", dict(face=-0.1, look=0.9), 0.7),
    ],
    shots=[
        ("m:louder-0.60", (SX + 0.02, 0.2, 0.84), -90, 4, 3.9, 46, 0.14),
        ("b1", (SX + 0.02, 0.2, 0.82), -90, 0, 4.0, 46, 0.12),
        ("m:begged-0.75", (-0.12, 0.2, 0.86), -90, 6, 5.6, 45, 0.08),
        ("b2-0.05", (SX + 0.20, SY - 0.35, 0.34), -82, 14, 1.9, 47, 0.06),
        ("m:crowd+0.30", (SX, SY, 0.66), -88, 3, 1.9, 48, 0.10),
        ("m:naz-0.25", (SX + 0.30, SY, 0.72), -90, 4, 2.9, 46, 0.06),
        ("b3-0.08", (1.48, -0.4, 0.86), -98, 4, 4.4, 45, 0.06),
        ("b4-0.08", (0.06, -0.1, 0.84), -112, 7, 4.9, 45, 0.08),
        ("b5-0.08", (SX + 0.02, 0.2, 0.80), -90, 5, 3.8, 46, 0.12),
        ("b6-0.08", (SX, SY, 0.72), -90, -2, 2.9, 46, 0.24),
        ("m:call-0.45", (0.42, -0.4, 0.82), -90, 4, 4.4, 45, 0.08),
        ("b7-0.08", (0.55, -0.5, 0.98), -92, 3, 2.3, 47, 0.08),
        ("m:came-0.35", (SX - 0.10, 0.2, 0.88), -90, 3, 4.1, 45, 0.04),
        ("b8-0.08", (0.26, -0.5, 0.86), -90, 5, 5.5, 45, 0.08),
        ("m:teacher-0.25", (0.02, -0.3, 0.84), -90, 4, 3.5, 46, 0.06),
        ("b9-0.08", (-0.36, -0.4, 0.98), -52, 2, 2.1, 48, 0.08),
        ("m:healed-0.35", (0.04, -0.3, 0.90), -90, 3, 3.2, 46, 0.10),
        ("b10-0.05", (-0.36, -0.4, 1.02), -52, 2, 1.7, 48, 0.06),
        ("m:was+1.15", (0.0, -0.4, 1.02), -90, -4, 1.75, 48, 0.10),
        ("m:never-0.12", (0.0, -0.4, 1.02), -90, 1, 2.1, 47, 0.14),
        ("m:followed-1.75", (SX + 0.05, SY - 0.2, 0.26), -88, 12, 2.6, 46, -0.10),
        ("b12-0.08", (0.45, -0.4, 0.84), -90, 5, 4.6, 45, 0.04),
        (None, (0.04, -0.6, 0.94), -90, 5, 4.6, 45, 0.06),
    ],
    sfx=[("m:begged-0.05", "clink.wav", 0.16), ("m:crowd-0.05", "crowd_walk.wav", 0.42), ("b3", "crowd_walk.wav", 0.16), ("b6-0.05", "crowd_walk.wav", 0.18), ("m:threw+0.02", "zip-up.wav", 0.06), ("m:jumped-0.1", "boing.wav", 0.06), ("m:healed+0.2", "sparkle.wav", 0.12), ("b10+0.3", "sparkle.wav", 0.10), ("m:was", "ding.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)
