"""Little Lamb Stories EP22: the two builders (Matthew 7:24-27). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi
OFF, ON = dict(vis=0.0), dict(vis=1.0)


def everyone(t, who, dur=0.04, **ch):
    return [(t, n, dict(ch), dur) for n in who]


WAVES = [(-1.7, -0.15), (0.0, -0.35), (1.5, -0.10), (0.25, 1.9), (2.2, 0.5)]
CLOUDS = [(-1.5, 2.6, 2.55), (0.2, 2.9, 2.9), (1.7, 2.6, 2.5), (-0.5, 2.4, 3.3), (1.0, 2.5, 3.4)]
W, C = tuple(f"w{k}" for k in range(len(WAVES))), tuple(f"c{k}" for k in range(len(CLOUDS)))


def storm(t, z):
    """Straight into the storm, on a cut: clouds, rain and high water."""
    return everyone(t, W + C + ("rain", "flood"), vis=1.0) + [(t, "flood", dict(z=z), 0.04)] + [(t, f"c{k}", dict(x=x), 0.04) for k, (x, y, z_) in enumerate(CLOUDS)] + [(t, w, dict(z=z - 0.04), 0.04) for w in W]


def calm(t):
    return everyone(t, W + C + ("rain", "flood"), vis=0.0) + [(t, "flood", dict(z=-0.2), 0.04)] + [(t, f"c{k}", dict(x=x + (5.5 if x > 0 else -5.5)), 0.04) for k, (x, y, z) in enumerate(CLOUDS)] + [(t, w, dict(z=-0.3), 0.04) for w in W]


def waves(t, z, rise, n):
    """The waves come up and roll from side to side."""
    return [(t, w, dict(z=z), rise) for w in W] + [(f"{t}+{rise + 0.7 * i + 0.13 * k:.2f}", w, dict(x=WAVES[k][0] + (0.16 if i % 2 == 0 else -0.10), z=z + (0.05 if (i + k) % 2 else 0.0)), 0.7) for i in range(n) for k, w in enumerate(W)]


def dig(a, n, z0=-0.02, dz=-0.028, grow=True):
    """One spadeful at second `a`: down, up, and the earth flies onto the pile."""
    z = z0 + dz * n
    o = [(f"{a}", "man1", dict(armR=(-0.45, 0.05), armL=(-0.35, -0.15), lean=0.28, z=z), 0.25), (f"{a + 0.35}", "man1", dict(armR=(-1.25, 0.10), armL=(-1.05, -0.10), lean=0.0, z=z + dz / 2), 0.3)]
    o += [(f"{a + 0.38}", "clods", dict(vis=1.0, x=-0.81, y=0.36, z=0.22), 0.04), (f"{a + 0.42}", "clods", dict(x=-0.63, z=0.50), 0.16), (f"{a + 0.58}", "clods", dict(x=-0.47, y=0.50, z=0.16), 0.17), (f"{a + 0.76}", "clods", OFF, 0.04)]
    return o + ([(f"{a + 0.72}", "pile", dict(s=0.35 + 0.13 * (n + 1)), 0.15)] if grow else [])


EP = dict(
    slug="builders", title="TWO HOUSES, ONE STORM", ref="Matthew 7",
    verse=["\u201cAnd the rain descended,", "and the floods came, and the winds blew,", "\u2026and it fell not.\u201d"],
    verse_ref="MATTHEW 7:25 (KJV)",
    vo=dict(
        text=("Two men built two houses. Only one is still standing.\n"
              "The first man was in no hurry. He dug... and he dug... until he hit solid rock. And that's where he built.\n"
              "The second man didn't want all that work. The sand was soft, the view was nice, and his house was finished first.\n"
              "Both houses looked beautiful. From the outside, you couldn't tell the difference.\n"
              "Then the rain came down. The river rose. And the wind hit both houses, hard.\n"
              "The house on the sand started to lean... and lean... and down it went!\n"
              "But the house on the rock? It didn't even move.\n"
              "Jesus told this story. \"Whoever hears my words and does them,\" he said, \"is like the man who built on the rock.\"\n"
              "The storm comes to both houses. What matters is what's underneath.\n"
              "So what will you build on this year?"),
        beats=["Two men", "The first", "The second", "Both houses", "Then the", "The house on the sand", "But the house", "Jesus told", "The storm", "So what"],
        marks={"two": "two houses", "only": "Only one", "dug": "He dug", "dug2": "and he dug", "rock": "solid rock", "where": "where he built", "work": "that work", "sand": "sand was", "view": "view was", "first": "finished first", "both": "Both houses looked", "outside": "outside", "rain": "rain came", "river": "river rose", "wind": "wind hit", "lean": "to lean", "lean2": "and lean", "down": "down it went", "onrock": "on the rock?", "move": "even move", "jesus": "Jesus told", "hears": "hears my", "does": "does them", "like": "like the man", "comes": "storm comes", "under": "underneath"}),
    music=dict(sad="b4", resolve="b6"),
    endcard_at="b9-0.2",
    mood=[("m:only-0.12", "storm", 0.04), ("b1-0.02", "story", 0.04), ("b4-0.5", "storm", 1.8), ("m:move-0.6", "story", 2.4), ("b8", "storm", 0.04), ("m:under-1.9", "story", 1.6)],
    set=dict(road=False, hills=7, stones=10, trees=[(-2.9, 2.6, 1.0), (0.05, 3.1, 0.8)], sun=(-0.4, 4.4, 2.5), clear=[(-2.6, 2.9, -0.7, 2.0)]),
    cast=dict(
        man1=dict(preset="man1", robe=(0.36, 0.46, 0.60), x=-1.02, y=0.48, z=0.30, s=0.62, face=0.25, joy=0.6), man2=dict(preset="man2", robe=(0.80, 0.52, 0.28), cloth=(0.92, 0.84, 0.66), x=0.17, y=0.36, z=0.08, s=0.62, face=-0.25, joy=0.6),
        jesus=dict(preset="jesus", x=0.0, y=0.62, face=0.0, s=0.0),
        l1=dict(preset="woman2", x=-0.92, y=0.42, face=PI2 - 0.45, s=0.0), l2=dict(preset="man3", x=0.95, y=0.45, face=-PI2 + 0.45, s=0.0), l3=dict(preset="boy", x=0.56, y=-0.08, face=-PI2 - 0.25, kneel=0.5, s=0.0), l4=dict(preset="girl", x=-0.55, y=-0.10, face=PI2 + 0.25, kneel=0.5, s=0.0), l5=dict(preset="woman3", x=1.50, y=0.95, face=-PI2 + 0.5, s=0.0), l6=dict(preset="man2", x=-1.48, y=0.95, face=PI2 - 0.5, s=0.0),
        pip=dict(kind="pip", x=0.10, y=-0.95, face=-0.4, s=0.0),
    ),
    props=dict(
        crag=dict(kind="crag", x=-0.80, y=1.0, args=dict(w=1.36)), dune=dict(kind="dune", x=0.86, y=0.98, args=dict(w=1.02)), palm=dict(kind="palm", x=2.00, y=1.95, args=dict(h=1.35), s=0.9),
        h1=dict(kind="house", x=-0.80, y=1.12, z=0.29, s=0.86, args=dict(w=1.08, h=1.05)), h2=dict(kind="house", x=0.80, y=1.08, z=0.10, s=0.86, args=dict(w=1.08, h=1.05)),
        pit=dict(kind="pit", x=-1.10, y=0.45, vis=0.0), bed=dict(kind="pit", x=-1.10, y=0.45, vis=0.0, args=dict(rock=True)), pile=dict(kind="dirtpile", x=-0.47, y=0.52, s=0.2, vis=0.0), clods=dict(kind="clods", x=-0.6, y=0.4, z=0.2, vis=0.0), spade=dict(kind="spade", hold="man1.R", x=0.0, y=-0.02, z=0.02, vis=0.0),
        foot=dict(kind="footing", args=dict(w=1.0), x=-0.80, y=1.12, z=0.29, s=0.86, vis=0.0), block=dict(kind="block", hold="man1.R", x=-0.07, y=-0.06, z=0.03, s=0.86, vis=0.0),
        flood=dict(kind="flood", x=0.0, y=0.0, z=-0.2, vis=0.0), rain=dict(kind="rain", x=0.0, y=0.75, vis=0.0, loop=(-0.22, -1.0, 0.25)), splash=dict(kind="splash", x=1.20, y=0.85, z=0.1, s=0.1, vis=0.0),
        **{f"w{k}": dict(kind="wave", x=x, y=y, z=-0.3, s=0.62, vis=0.0) for k, (x, y) in enumerate(WAVES)}, **{f"c{k}": dict(kind="stormcloud", x=x + (5.5 if x > 0 else -5.5), y=y, z=z, args=dict(r=0.75), vis=0.0) for k, (x, y, z) in enumerate(CLOUDS)},
    ),
    keys=[
        # the hook: two houses, and then the storm
        ("m:two-0.3", "man1", dict(armR=(-2.5, 0.4)), 0.35), ("m:two-0.1", "man2", dict(armL=(-2.5, 0.4)), 0.35), *storm("m:only-0.12", 0.17), *everyone("m:only-0.12", ("man1", "man2"), s=0.0), ("m:only", "h2", dict(ry=0.20), 1.9), ("m:only", "palm", dict(ry=0.30), 0.7),
        # the first man digs
        *calm("b1-0.02"), ("b1", "h2", dict(vis=0.0, ry=0.0), 0.04), ("b1", "palm", dict(ry=0.0), 0.04), *everyone("b1", ("crag", "h1"), vis=0.0), *everyone("b1", ("pit", "pile", "spade"), vis=1.0),
        ("b1", "man1", dict(s=0.62, x=-1.10, y=0.45, z=-0.02, face=0.45, joy=0.1, arms="down", armR=(-0.75, 0.05), armL=(-0.6, -0.15), head=(0.15, 0, 0)), 0.04), *[k for n, a in enumerate((5.35, 6.25, 7.15, 8.05, 8.95, 9.85)) for k in dig(a, n)],
        # solid rock
        *everyone("m:rock-0.35", ("pit", "clods"), vis=0.0), ("m:rock-0.35", "bed", ON, 0.04), ("m:rock-0.35", "man1", dict(z=-0.05, armR=(-1.25, 0.05), armL=(-1.05, -0.12), lean=0.05), 0.04), ("m:rock-0.2", "man1", dict(armR=(-0.65, 0.05), armL=(-0.5, -0.15), lean=0.25), 0.16), ("m:rock+0.15", "man1", dict(armR=(-0.85, 0.05), lean=0.18, head=(0.3, 0, 0)), 0.2), ("m:rock+0.7", "man1", dict(head=(-0.1, 0, 0), joy=1.0, lean=0.0, armL=(-2.6, 0.4)), 0.4),
        # and that is where he builds
        *everyone("m:where-0.35", ("bed", "pile", "spade"), vis=0.0), *everyone("m:where-0.35", ("crag", "foot", "block"), vis=1.0), ("m:where-0.35", "man1", dict(x=-1.62, y=0.62, z=0.29, face=PI2 - 0.35, arms="down", armR=(-1.0, 0.0), joy=0.7, head=(0, 0, 0)), 0.04), ("m:where-0.35", "man1", dict(x=-1.38, y=0.52, z=0.29), 0.04), ("m:where+0.2", "man1", dict(armR=(-0.55, 0.0), lean=0.2, head=(0.2, 0, 0)), 0.5),
        # the second man looks at all that work
        *everyone("b2", ("crag", "foot", "block"), vis=0.0), *everyone("b2", ("pit", "pile", "spade"), vis=1.0), ("b2", "man1", dict(x=-1.10, y=0.45, z=-0.10, face=0.45, armR=(-0.75, 0.05), armL=(-0.6, -0.15), joy=0.0, lean=0.0, head=(0.1, 0, 0)), 0.04), ("b2", "man2", dict(s=0.62, x=0.22, y=0.30, z=0.07, face=-PI2 + 0.45, arms="hips", joy=0.0), 0.04), *[k for n, a in enumerate((14.6, 15.5, 16.4)) for k in dig(a, n, z0=-0.10, dz=0.0, grow=False)],
        *[(f"m:work-0.5+{0.24 * i:.2f}", "man2", dict(head=(0, 0, 0.35 if i % 2 else -0.35)), 0.24) for i in range(5)],
        ("m:sand-0.45", "man2", dict(x=0.86, y=0.30, z=0.10, face=0.0, head=(0.25, 0, 0), arms="down", joy=0.8), 0.04), *[(f"m:sand-0.3+{0.25 * i:.2f}", "man2", dict(z=0.16 if i % 2 == 0 else 0.10), 0.25) for i in range(6)], ("m:view-0.35", "man2", dict(face=PI2 - 0.5, head=(-0.1, 0, 0), armR=(-2.25, -0.10), armL="hips"), 0.5),
        # and he is finished first
        *everyone("m:first-0.75", ("pit", "pile", "spade"), vis=0.0), *everyone("m:first-0.75", ("crag", "foot", "block"), vis=1.0), ("m:first-0.75", "man1", dict(x=-1.06, y=0.46, z=0.29, face=0.35, armR=(-0.85, 0.0), armL="down", head=(0, 0, 0.4)), 0.04), ("m:first-0.75", "man2", dict(x=0.12, y=0.34, z=0.05, face=PI2 - 0.7, arms=(-0.8, 0.5)), 0.04), ("m:first-0.75", "h2", dict(vis=1.0, sz=0.05), 0.04), ("m:first-0.7", "h2", dict(sz=1.10), 0.45), ("m:first-0.25", "h2", dict(sz=1.0), 0.25), ("m:first-0.2", "man2", dict(arms="up", face=-0.2, joy=1.0), 0.4),
        # from the outside you cannot tell
        *everyone("b3", ("foot", "block"), vis=0.0), ("b3", "h1", ON, 0.04), ("b3", "man1", dict(x=-1.02, y=0.46, z=0.30, face=0.25, arms="down", head=(0, 0, 0), joy=0.8, lean=0.0), 0.04), ("b3", "man2", dict(x=0.14, y=0.36, z=0.08, face=-0.25, arms="hips"), 0.04), ("b3+0.6", "man1", dict(armR=(-2.5, 0.4), face=0.7), 0.4), ("b3+1.0", "man2", dict(armL=(-2.5, 0.4), face=-0.7), 0.4), ("m:outside-0.4", "man1", dict(arms="hips", face=0.0), 0.5), ("m:outside-0.2", "man2", dict(arms="hips", face=0.0), 0.5),
        # the storm
        *[(f"b4-0.6+{0.12 * k:.2f}", f"c{k}", dict(vis=1.0), 0.04) for k in range(len(CLOUDS))], *[(f"b4-0.5+{0.12 * k:.2f}", f"c{k}", dict(x=x), 1.8) for k, (x, y, z) in enumerate(CLOUDS)], ("b4", "man1", dict(head=(-0.35, 0, 0), arms="down", joy=0.0), 0.4), ("b4+0.1", "man2", dict(head=(-0.35, 0, 0), arms="down", joy=0.0), 0.4), ("m:rain-0.1", "rain", ON, 0.04),
        *everyone("m:river-0.35", ("man1", "man2"), s=0.0), *everyone("m:river-0.35", ("flood",) + W, vis=1.0), ("m:river-0.3", "flood", dict(z=0.15), 2.2), *waves("m:river-0.3", 0.11, 2.4, 14), ("m:wind-0.2", "palm", dict(ry=0.34), 0.6), *[(f"m:wind+{0.5 + 0.55 * i:.2f}", "palm", dict(ry=0.22 if i % 2 == 0 else 0.36), 0.55) for i in range(12)],
        # the house on the sand
        ("b5", "man2", dict(s=0.62, x=0.62, y=0.38, z=0.10, face=-PI2 + 0.4, sad=0.9, joy=0.0, arms="up", head=(0, 0, 0)), 0.04), ("b5", "man1", dict(s=0.62, x=-0.50, y=0.44, z=0.30, face=PI2 - 0.4, arms="reach", joy=0.0, head=(0, 0, 0)), 0.04), ("m:lean-0.5", "h2", dict(ry=0.10), 0.9), ("b5+0.35", "man2", dict(x=0.08, z=0.10, face=-PI2 + 0.3), 1.6), ("m:lean+0.3", "man2", dict(arms=(-1.2, 0.1)), 0.3), ("m:lean+0.6", "man2", dict(x=-0.26, z=0.30), 0.45), ("m:lean+0.6", "man1", dict(x=-0.86), 0.45), ("m:lean+0.6", "man1", dict(arms="open"), 0.4),
        ("m:lean2-0.3", "h2", dict(ry=0.22, z=0.06), 0.9), ("m:lean2+0.6", "man2", dict(face=PI2 - 0.5, arms="down", head=(0, 0, 0)), 0.4), ("m:lean2+0.7", "man1", dict(face=PI2 - 0.5, arms="down"), 0.4),
        ("m:down-0.25", "h2", dict(ry=0.95, z=-0.10, x=1.06), 0.55), ("m:down+0.25", "h2", dict(ry=1.25, z=-1.15, x=1.24), 0.9), ("m:down+0.05", "splash", dict(vis=1.0, s=0.3), 0.04), ("m:down+0.1", "splash", dict(s=1.35, z=0.16), 0.3), ("m:down+0.45", "splash", dict(z=-0.55, s=1.7), 0.6), ("m:down+1.1", "splash", OFF, 0.04), ("m:down+1.1", "h2", OFF, 0.04),
        # the house on the rock
        ("b6", "man1", dict(x=-1.14, y=0.42, face=0.5, sad=0.0, head=(0, 0, 0)), 0.04), ("b6", "man2", dict(x=-0.36, y=0.42, face=-0.6, sad=0.3), 0.04), ("m:onrock+0.2", "man2", dict(head=(-0.1, 0, -0.5)), 0.5), ("m:move-0.6", "rain", OFF, 0.04), *[(f"m:move-1.2+{0.1 * k:.2f}", f"c{k}", dict(x=x + (5.5 if x > 0 else -5.5)), 1.8) for k, (x, y, z) in enumerate(CLOUDS)], ("m:move-0.3", "man1", dict(joy=1.0, armR=(-1.5, 0.30)), 0.4), ("m:move+0.1", "man2", dict(joy=1.0, sad=0.0, head=(0, 0, 0)), 0.4),
        # who told this story
        *everyone("b7", ("crag", "dune", "h1", "h2", "palm", "flood") + W + C, vis=0.0), *everyone("b7", ("man1", "man2"), s=0.0), *everyone("b7", ("jesus", "l1", "l2", "l3", "l4", "l5", "l6"), s=1.0), ("b7+0.2", "jesus", dict(arms="open"), 0.6), ("m:hears-1.4", "jesus", dict(arms="down", face=-0.35, armR=(-1.0, 0.35)), 0.5), ("m:hears", "l1", dict(joy=0.6), 0.4), ("m:does-0.3", "jesus", dict(face=0.35, armR="down", armL=(-1.0, 0.35)), 0.5), ("m:does", "l3", dict(joy=1.0, armR=(-2.4, 0.3)), 0.4), ("m:does+0.3", "l2", dict(head=(0.15, 0, 0)), 0.3),
        *everyone("m:like-0.3", ("crag", "h1"), vis=1.0), *everyone("m:like-0.3", ("jesus", "l1", "l2", "l3", "l4", "l5", "l6"), s=0.0), ("m:like-0.3", "man1", dict(s=0.62, x=-1.14, y=0.42, z=0.30, face=0.2, joy=1.0, arms="hips"), 0.04), ("m:like+1.0", "man1", dict(armR=(-1.45, 0.45), face=0.4), 0.5),
        # the storm comes to both
        *storm("b8", 0.15), ("b8", "man1", dict(s=0.0), 0.04), *everyone("b8", ("dune", "h2", "palm"), vis=1.0), ("b8", "h2", dict(ry=0.0, x=0.80, z=0.10, vis=1.0), 0.04), *waves("b8+0.05", 0.11, 0.05, 6), ("b8", "palm", dict(ry=0.25), 0.04), ("b8+0.1", "palm", dict(ry=0.36), 0.8), ("b8+0.9", "palm", dict(ry=0.22), 0.8),
        *calm("m:under-1.9"), *everyone("m:under-1.9", ("palm",), ry=0.0), ("m:under-1.9", "h2", OFF, 0.04), ("m:under-1.9", "man1", dict(s=0.62, x=-1.62, y=0.10, z=0.0, face=PI2, arms="down", kneel=0.6), 0.04), ("m:under-1.9", "man1", dict(x=-1.66, y=0.24, face=PI2 - 0.2, kneel=0.7), 0.04), *[(f"m:under-0.75+{0.24 * i:.2f}", "man1", dict(armR=(-1.25 if i % 2 == 0 else -0.95, 0.0)), 0.2) for i in range(5)], ("m:under+0.5", "man1", dict(face=0.4, joy=1.0, kneel=0.3), 0.4),
        ("b9", "pip", dict(s=0.62), 0.04), ("b9", "man1", dict(s=0.0), 0.04), ("b9+0.5", "pip", dict(look=1.0, face=-0.2), 0.8),
    ],
    shots=[
        ("m:only-0.12", (0.0, 0.6, 0.58), -90, 8, 6.4, 45, 0.06),
        ("b1", (0.04, 0.6, 0.58), -90, 8, 6.2, 45, 0.05),
        ("m:dug2-0.15", (-0.86, 0.45, 0.36), -90, 14, 3.2, 47, 0.06),
        ("m:rock-0.35", (-0.78, 0.45, 0.30), -84, 20, 2.8, 48, 0.08),
        ("m:where-0.35", (-1.06, 0.42, 0.28), -90, 28, 2.2, 50, 0.06),
        ("b2", (-0.90, 0.75, 0.50), -90, 12, 3.5, 47, 0.06),
        ("m:sand-0.45", (-0.42, 0.40, 0.38), -90, 9, 4.6, 46, 0.05),
        ("m:first-0.75", (0.98, 0.55, 0.50), -90, 7, 3.3, 47, 0.06),
        ("b3", (0.02, 0.65, 0.58), -90, 8, 6.2, 45, 0.05),
        ("m:outside+0.2", (0.0, 0.65, 0.58), -90, 8, 6.2, 45, 0.08),
        ("m:river-0.35", (0.0, 0.65, 0.75), -90, 7, 6.5, 45, 0.06),
        ("m:wind-0.2", (0.0, 0.5, 0.35), -90, 13, 4.8, 46, 0.08),
        ("b5", (1.05, 0.75, 0.62), -92, 7, 4.4, 46, 0.06),
        ("m:lean2+0.35", (0.12, 0.60, 0.55), -90, 8, 5.8, 45, 0.05),
        ("b6", (0.42, 0.65, 0.50), -90, 8, 5.9, 45, 0.05),
        ("b7", (-0.76, 0.70, 0.62), -90, 7, 4.1, 47, 0.10),
        ("m:hears-0.6", (0.0, 0.3, 0.70), -90, 6, 5.0, 45, 0.06),
        ("m:like-0.3", (0.0, 0.35, 0.78), -90, 5, 4.3, 46, 0.06),
        ("b8", (-0.84, 0.70, 0.62), -90, 7, 3.9, 47, 0.06),
        ("m:under-1.9", (0.0, 0.65, 0.65), -90, 8, 6.4, 45, 0.05),
        ("b9", (-1.26, 0.40, 0.34), -90, 9, 3.5, 47, 0.08),
        (None, "@pip", -92, 6, 2.5, 60, 0.12),
    ],
    sfx=[("m:only-0.1", "rain_short.wav", 0.10), ("b1+0.95", "dig.wav", 0.10), ("b1+1.85", "dig.wav", 0.10), ("b1+2.75", "dig.wav", 0.10), ("b1+3.65", "dig.wav", 0.10), ("b1+4.55", "dig.wav", 0.10), ("m:rock-0.05", "clink.wav", 0.16),
         ("m:first-0.6", "boing.wav", 0.07), ("m:rain-0.6", "rain_long.wav", 0.13), ("m:down+0.05", "splash.wav", 0.22), ("m:move+0.2", "sparkle.wav", 0.08), ("b8-0.05", "rain_short.wav", 0.09), ("m:under-0.65", "clink.wav", 0.07), ("m:under-0.17", "clink.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)
