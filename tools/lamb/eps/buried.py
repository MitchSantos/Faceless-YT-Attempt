"""Little Lamb Stories EP112: the money in the hole (Matthew 25:14-29). Family-friendly: bags of gold, a spade, and the one who was too scared to try."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(home=("h1", "h2"), field=("oli", "olj"), out=())
WHO = ("boss", "ha", "hb", "hc", "jesus", "l1", "l2", "pip")
A = tuple(f"a{i}" for i in range(1, 11))
B = tuple(f"b{i}" for i in range(1, 5))
THINGS = ("pitA", "pile", "spd", "clods", "bagC", "ass", "stl", "wares", "stf") + A + B
place = places(SETS, WHO, THINGS)
HX, HY = 0.12, -0.25


def homes(t, y=2.7):
    return thing(t, "h1", -1.15, y, 0.20, 1.35) + thing(t, "h2", 1.25, y + 0.1, -0.25, 1.35)


def field(t):
    return thing(t, "oli", -1.15, 2.1, 0.0, 1.35) + thing(t, "olj", 1.40, 2.8, 0.8, 1.25)


def bags(t, names, spots, s=0.92, pop=None):
    """Bags of money on their spots; with `pop` they jump in one after the other from that time on."""
    k = []
    for i, (n, (x, y, z)) in enumerate(zip(names, spots)):
        k += thing(t, n, x, y, 0.25 * ((i * 7) % 3 - 1), 0.0 if pop else s, z)
        if pop:
            k += [(f"{pop}+{0.10 * i:.2f}", n, dict(s=s * 1.12), 0.10), (f"{pop}+{0.10 * i + 0.10:.2f}", n, dict(s=s), 0.08)]
    return k


def heap(x, y, n=5):
    """Five bags: three below, two on top. Ten: two such heaps in one."""
    five = [(x - 0.30, y, 0.0), (x, y - 0.03, 0.0), (x + 0.30, y, 0.0), (x - 0.15, y, 0.245), (x + 0.15, y, 0.245)]
    if n == 5:
        return five
    return [(x + dx, y + 0.02 * k, 0.0) for k, dx in enumerate((-0.45, -0.15, 0.15, 0.45))] + [(x + dx, y, 0.245) for dx in (-0.30, 0.0, 0.30)] + [(x + dx, y, 0.49) for dx in (-0.15, 0.15)] + [(x, y, 0.735)]


def dig(m, x=HX, y=HY):
    """One spadeful at time m; the digger stands left of the hole."""
    return [(m, "hc", dict(armL=(-0.45, 0.02), armR=(-0.40, -0.12), lean=-0.22), 0.18), (f"{m}+0.26", "hc", dict(armL=(-1.25, 0.10), armR=(-1.05, -0.10), lean=0.0), 0.20), (f"{m}+0.28", "clods", dict(vis=1.0, hold=None, x=x, y=y, z=0.14), 0.04), (f"{m}+0.32", "clods", dict(x=x + 0.26, z=0.46), 0.13), (f"{m}+0.46", "clods", dict(x=x + 0.52, y=y + 0.14, z=0.0), 0.12), (f"{m}+0.58", "clods", dict(z=-0.22), 0.10), (f"{m}+0.69", "clods", dict(vis=0.0), 0.04)]


def digger(t, **ch):
    return who(t, "hc", HX - 0.50, HY + 0.12, PI2 - 0.45, **ch) + held(t, "spd", "hc.L", 0.0, -0.04, 0.0, 0.95)


def report(t, **ch):
    """The boss on the left, room for a helper on the right."""
    return homes(t) + who(t, "boss", -0.46, 0.15, PI2 - 0.45, **ch)


EP = dict(
    slug="buried", title="HE BURIED THE MONEY", ref="Matthew 25",
    verse=["\u201cWell done, thou good", "and faithful servant.\u201d"],
    verse_ref="MATTHEW 25:21 (KJV)",
    vo=dict(
        text=("He dug a hole. And he buried it. And he thought, now it's safe.\n"
              "Jesus told this story. A man went on a long trip. And he gave his money to three helpers, to look after it.\n"
              "One got five bags. One got two. And one got one. He knew what each of them could do.\n"
              "And the first one got right to work. And he turned his five into ten! And the second one turned his two into four!\n"
              "And the third one... dug a hole.\n"
              "And a long, long time later, the man came back. \"Look! Five more!\" \"Well done! Come, and be happy with me!\"\n"
              "\"I have two more.\" And did he say, only two? No. He told him the very same thing. \"Well done!\"\n"
              "And then came the last one. \"I was scared,\" he said. \"So I hid it. Here. You can have it back.\"\n"
              "He didn't lose it. He didn't steal it. He just never used it. And he had to give it up.\n"
              "What did God give you, that's still in a hole?"),
        beats=["He dug a hole.", "Jesus told this story.", "One got five bags.", "And the first one", "And the third one...", "And a long, long", "\"I have two more.\"", "And then came the", "He didn't lose it.", "What did God give"],
        marks={"bury": "And he buried", "safe": "now it's safe", "man": "A man went", "gave": "And he gave", "two": "One got two", "one": "And one got one", "knew": "He knew", "ten": "And he turned", "four": "And the second", "dug": "dug a hole. And", "back": "the man came", "look": "\"Look!", "five": "Five more", "well": "\"Well done!", "come": "Come, and", "say": "And did he", "no": "No.", "same": "He told him", "well2": "\"Well done!\" And then", "scared": "\"I was scared", "hid": "\"So I hid", "here": "Here.", "lose": "He didn't lose", "steal": "He didn't steal", "used": "He just never", "give": "And he had", "hole": "still in a"},
        hold=3.6),
    music=dict(sad="b7", resolve="b9"),
    endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("b4-0.10", "dusk", 0.04), ("b5-0.10", "story", 0.04), ("m:lose-0.12", "dusk", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:ten+0.2", "m:four-0.25", "5 BECAME 10"), ("m:four+0.9", "b4-0.25", "2 BECAME 4")],
    clip_ok=[(n, "*") for n in THINGS + ("h1", "h2", "oli", "olj")] + [("boss", "ha"), ("boss", "hb")],
    touch=[("boss", "ha"), ("boss", "hb"), ("boss", "hc")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        boss=dict(preset="rich", brows=True, s=0.0), ha=dict(preset="man4", robe=(0.26, 0.44, 0.56), beard=True, brows=True, s=0.0), hb=dict(preset="man4", robe=(0.36, 0.50, 0.30), hair=(0.42, 0.22, 0.10), beard=False, brows=True, s=0.0), hc=dict(preset="man4", robe=(0.60, 0.46, 0.28), hair=(0.12, 0.08, 0.06), beard=True, brows=True, s=0.0),
        jesus=dict(preset="jesus", s=0.0), l1=dict(preset="man3", robe=(0.46, 0.36, 0.52), s=0.0), l2=dict(preset="woman1", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), oli=dict(kind="olive", vis=0.0), olj=dict(kind="olive", vis=0.0),
        pitA=dict(kind="pit", vis=0.0, args=dict(r=0.30)), pile=dict(kind="dirtpile", vis=0.0), spd=dict(kind="spade", vis=0.0), clods=dict(kind="clods", vis=0.0), bagC=dict(kind="talentbag", vis=0.0), ass=dict(kind="packass", vis=0.0), stl=dict(kind="plaintable", vis=0.0), wares=dict(kind="vessel", vis=0.0), stf=dict(kind="staff", vis=0.0),
        **{k: dict(kind="talentbag", vis=0.0) for k in A + B},
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he dug a hole, and he buried it
        *place("0", "field", "hc", things=("pitA", "spd", "clods", "bagC")), *field("0"), *thing("0", "pitA", HX, HY), *digger("0", arms=(-1.1, 0.05)), *dig("0.05"), *dig("0.80"), ("0", "bagC", dict(vis=0.0), 0.04), ("0", "clods", dict(vis=0.0), 0.04),
        *thing("m:bury-0.1", "bagC", HX - 0.50, HY + 0.12, 0.0, 0.35, 0.45), ("m:bury-0.059", "bagC", dict(x=HX, y=HY, z=0.62, s=0.95), 0.24), ("m:bury-0.1", "hc", dict(armL=(-0.45, 0.02), armR=(-1.25, -0.20), lean=-0.10), 0.12), ("m:bury+0.2", "bagC", dict(z=-0.04), 0.45), ("m:bury+0.8", "pile", dict(vis=1.0, x=HX, y=HY, z=-0.05, s=0.3), 0.04), ("m:bury+0.84", "pile", dict(s=1.35), 0.25), ("m:safe-0.8", "hc", dict(armL=(-0.45, 0.10), armR=(-0.5, 0.15), lean=0.0, face=0.0), 0.4), ("m:safe-0.1", "hc", dict(armR=(-0.8, 0.9), joy=0.7), 0.3), *nod("m:safe+0.0", "hc", 2),
        # a man went on a long trip
        *place("b1-0.10", "field", "jesus", "l1", "l2"), *field("b1-0.10"), *who("b1-0.10", "jesus", 0.0, 0.15, 0.0, arms=(-0.9, 0.5)), *who("b1-0.10", "l1", -0.66, 0.0, PI2 - 0.4, s=0.88), *who("b1-0.10", "l2", 0.66, 0.0, -PI2 + 0.4, s=0.88),
        *place("m:man-0.12", "home", "boss", things=("ass", "stf")), *homes("m:man-0.12"), *thing("m:man-0.12", "ass", 0.55, 0.60, PI2 - 0.45, 0.92), *who("m:man-0.12", "boss", -0.30, -0.05, PI2 - 0.45, lean=-0.03), *held("m:man-0.12", "stf", "boss.L", 0.0, -0.02, 0.0, 0.92), ("m:man+0.9", "boss", dict(face=0.1, armR=(-2.5, 0.4)), 0.35),
        *place("m:gave-0.12", "home", "boss", "ha", "hb", "hc"), *homes("m:gave-0.12"), *who("m:gave-0.12", "boss", 0.40, -0.25, PI, arms=(-1.0, 0.45)), *who("m:gave-0.12", "ha", -0.68, 0.70, 0.25), *who("m:gave-0.12", "hb", 0.02, 0.80, 0.0), *who("m:gave-0.12", "hc", 0.90, 0.70, -0.35), *nod("m:gave+1.4", "ha", 3), *nod("m:gave+1.6", "hb", 3), *nod("m:gave+1.8", "hc", 3),
        # five, two, one
        *place("b2-0.10", "home", "ha", things=A[:5]), *homes("b2-0.10"), *who("b2-0.10", "ha", 0.0, 0.40, 0.0), *bags("b2-0.10", A[:5], heap(0.0, -0.10), pop="b2+0.35"), ("b2+0.8", "ha", dict(arms=(-1.6, 0.7), joy=0.8), 0.25),
        *place("m:two-0.12", "home", "hb", things=B[:2]), *homes("m:two-0.12"), *who("m:two-0.12", "hb", 0.0, 0.40, 0.0), *bags("m:two-0.12", B[:2], [(-0.18, -0.10, 0), (0.18, -0.10, 0)], pop="m:two+0.15"), ("m:two+0.4", "hb", dict(arms=(-1.3, 0.6), joy=0.8), 0.25),
        *place("m:one-0.12", "home", "hc", things=("bagC",)), *homes("m:one-0.12"), *who("m:one-0.12", "hc", 0.0, 0.40, 0.0), *bags("m:one-0.12", ("bagC",), [(0.0, -0.10, 0)], pop="m:one+0.3"), ("m:one+0.7", "hc", dict(armL=(-1.7, -0.45), head=(0.25, 0, 0), sad=0.4), 0.3),
        *place("m:knew-0.12", "home", "boss", "ha", "hb", "hc", things=A[:5] + B[:2] + ("bagC",)), *homes("m:knew-0.12"), *who("m:knew-0.12", "ha", -0.72, 0.55, 0.1, s=0.88), *who("m:knew-0.12", "hb", 0.04, 0.55, 0.0, s=0.88), *who("m:knew-0.12", "hc", 0.72, 0.55, -0.1, s=0.88), ("m:knew-0.05", "boss", dict(s=0.0), 0.04), *bags("m:knew-0.12", A[:5], [(-0.72 + 0.62 * (x), y, z * 0.70) for x, y, z in heap(0.0, 0.05)], s=0.64), *bags("m:knew-0.12", B[:2], [(-0.08, 0.05, 0), (0.16, 0.05, 0)], s=0.64), *bags("m:knew-0.12", ("bagC",), [(0.72, 0.05, 0)], s=0.64),
        # five into ten, two into four
        *place("b3-0.10", "home", "ha", "l1", things=("stl", "wares")), *homes("b3-0.10"), *thing("b3-0.10", "stl", 0.0, -0.10, 0.0, 1.0), *thing("b3-0.10", "wares", -0.36, 0.0, 0.0, 0.8, 0.54), *who("b3-0.10", "ha", -0.36, 0.42, 0.0, joy=0.6, lean=-0.14, arms=(-1.30, -0.03)), *who("b3-0.10", "l1", 0.44, 0.45, -0.4), *[(f"b3+{0.30 + 0.90 * i:.2f}", n, d, 0.30) for i in range(2) for n, d in (("wares", dict(z=0.44)), ("ha", dict(arms=(-1.14, -0.03), lean=-0.21)))], *[(f"b3+{0.75 + 0.90 * i:.2f}", n, d, 0.30) for i in range(2) for n, d in (("wares", dict(z=0.54)), ("ha", dict(arms=(-1.30, -0.03), lean=-0.14)))], *nod("b3+0.9", "l1", 4),
        *place("m:ten-0.12", "home", "ha", things=A), *homes("m:ten-0.12"), *who("m:ten-0.12", "ha", 0.0, 0.48, 0.0, joy=0.8), *bags("m:ten-0.12", A[:5], heap(0.0, -0.12, 10)[:5]), *bags("m:ten-0.12", A[5:], heap(0.0, -0.12, 10)[5:], pop="m:ten+0.9"), ("m:ten+1.3", "ha", dict(arms=(-2.6, 0.45), joy=1.0), 0.25), *hop("m:ten+1.4", "ha", 2, 0.08, 0.14),
        *place("m:four-0.12", "home", "hb", things=B), *homes("m:four-0.12"), *who("m:four-0.12", "hb", 0.0, 0.40, 0.0, joy=0.8), *bags("m:four-0.12", B[:2], [(-0.18, -0.10, 0), (0.18, -0.10, 0)]), *bags("m:four-0.12", B[2:], [(-0.50, -0.06, 0), (0.50, -0.06, 0)], pop="m:four+1.7"), ("m:four+1.8", "hb", dict(arms=(-2.6, 0.45), joy=1.0), 0.25), *hop("m:four+1.9", "hb", 2, 0.08, 0.14),
        # and the third one dug a hole
        *place("b4-0.10", "field", "hc", things=("pitA", "spd", "clods")), *field("b4-0.10"), *thing("b4-0.10", "pitA", HX, HY), *digger("b4-0.10", arms=(-1.1, 0.05), sad=0.4), ("b4-0.10", "clods", dict(vis=0.0), 0.04), ("b4+0.3", "hc", dict(face=-0.5, head=(0, 0, -0.4)), 0.3), ("b4+0.9", "hc", dict(face=0.6, head=(0, 0, 0.4)), 0.35), ("b4+1.4", "hc", dict(face=PI2 - 0.45, head=(0.1, 0, 0)), 0.3), *dig("m:dug-0.05"), *dig("m:dug+0.75"),
        # the man came back
        *place("b5-0.10", "home", "boss", things=("ass", "stf")), *homes("b5-0.10"), *thing("b5-0.10", "ass", 0.95, 0.65, -PI2 + 0.45, 0.92), *who("b5-0.10", "boss", 0.55, -0.05, -PI2 + 0.45, walk=1.0), *held("b5-0.10", "stf", "boss.R", 0.0, -0.02, 0.0, 0.92), ("b5+0.0", "boss", dict(x=-0.30), 3.2), ("b5+0.0", "ass", dict(x=0.45), 3.2), ("m:back+0.2", "boss", dict(walk=0.0, face=0.0, armL=(-2.5, 0.4)), 0.35),
        *place("m:look-0.12", "home", "boss", "ha", things=A), *report("m:look-0.12"), *who("m:look-0.12", "ha", 0.50, 0.50, -PI2 + 0.75, joy=1.0, arms=(-1.1, 0.6)), *bags("m:look-0.12", A, [(0.44 + 0.62 * x, y, z * 0.70) for x, y, z in heap(0.0, -0.22, 10)], s=0.64), ("m:five-0.05", "ha", dict(arms=(-2.4, 0.45)), 0.25), ("m:five+0.0", "boss", dict(arms=(-1.6, 0.7), joy=0.8), 0.3),
        *place("m:well-0.12", "home", "boss", "ha"), *report("m:well-0.12", joy=0.9, arms=(-1.0, 0.7)), *who("m:well-0.12", "ha", 0.44, 0.15, -PI2 + 0.45, joy=0.8), ("m:well+0.0", "boss", dict(arms=(-2.4, 0.45)), 0.25), ("m:come-0.1", "boss", dict(armR=(-0.8, 0.5), armL=(-1.4, 0.10)), 0.4), *hop("m:come+0.6", "ha", 4, 0.06, 0.16), *hop("m:come+0.7", "boss", 4, 0.05, 0.16),
        # two more
        *place("b6-0.10", "home", "boss", "hb", things=B), *report("b6-0.10"), *who("b6-0.10", "hb", 0.50, 0.50, -PI2 + 0.75, joy=0.6, arms=(-1.1, 0.6)), *bags("b6-0.10", B, [(0.20, -0.20, 0), (0.50, -0.22, 0), (0.80, -0.20, 0), (0.50, -0.20, 0.245)]),
        *place("m:say-0.12", "home", "boss"), *homes("m:say-0.12"), *who("m:say-0.12", "boss", 0.0, 0.0, 0.0, armR=(-2.05, -0.35)), ("m:say+0.5", "boss", dict(head=(0, 0, 0.35)), 0.4), ("m:say+1.7", "boss", dict(head=(0, 0, -0.25)), 0.4), ("m:no-0.1", "boss", dict(armR=(-0.7, 0.4), armL=(-0.7, 0.4)), 0.3), *shake("m:no+0.0", "boss", 4, 0.28, 0.14),
        *place("m:same-0.12", "home", "boss", "hb"), *report("m:same-0.12", joy=0.9, arms=(-1.0, 0.7)), *who("m:same-0.12", "hb", 0.44, 0.15, -PI2 + 0.45, joy=0.8), ("m:same+0.2", "boss", dict(armL=(-1.4, 0.10)), 0.4), ("m:well2-0.05", "boss", dict(arms=(-2.4, 0.45)), 0.25), *hop("m:well2+0.2", "hb", 4, 0.06, 0.16), *hop("m:well2+0.3", "boss", 4, 0.05, 0.16),
        # and then came the last one
        *place("b7-0.10", "home", "boss", "hc", things=("bagC",)), *report("b7-0.10"), *who("b7-0.10", "hc", 1.05, 0.15, -PI2 + 0.45, arms=(-1.25, -0.10), sad=0.7, head=(0.2, 0, 0)), *thing("b7-0.10", "bagC", 0.0, -0.36, 0.0, 0.95, 0.72, hold="hc.robe"), ("b7+0.1", "hc", dict(x=0.46), 1.6),
        *place("m:scared-0.12", "home", "hc", things=("bagC",)), *homes("m:scared-0.12"), *who("m:scared-0.12", "hc", 0.0, 0.0, 0.0, arms=(-1.25, -0.10), sad=1.0, head=(0.2, 0, 0)), *thing("m:scared-0.12", "bagC", 0.0, -0.36, 0.0, 0.95, 0.72, hold="hc.robe"), *[(f"m:scared+{0.1 + 0.10 * i:.2f}", "hc", dict(rz=0.03 if i % 2 else -0.03), 0.09) for i in range(14)], ("m:scared+1.6", "hc", dict(rz=0.0), 0.1),
        *place("m:hid-0.12", "home", "boss", "hc", things=("bagC",)), *report("m:hid-0.12"), *who("m:hid-0.12", "hc", 0.46, 0.15, -PI2 + 0.45, arms=(-1.25, -0.10), sad=0.8), *thing("m:hid-0.12", "bagC", 0.0, -0.36, 0.0, 0.95, 0.72, hold="hc.robe"), ("m:here-0.05", "hc", dict(arms=(-1.55, -0.10), lean=-0.10), 0.3), ("m:here-0.05", "bagC", dict(y=-0.42, z=0.86), 0.3), ("m:here+0.7", "boss", dict(sad=0.6, head=(0.15, 0, 0)), 0.4),
        # he didn't lose it, he didn't steal it
        *place("m:lose-0.12", "home", things=("stl", "bagC", "pile")), *homes("m:lose-0.12"), *thing("m:lose-0.12", "stl", 0.0, 0.0), *thing("m:lose-0.12", "bagC", 0.0, 0.0, 0.0, 1.15, 0.44, hold=None), ("m:lose-0.12", "pile", dict(vis=0.0), 0.04), ("m:lose+0.0", "bagC", dict(rz=0.7), 3.4),
        *place("m:used-0.12", "home", "hc", "boss", things=("bagC",)), ("m:used-0.12", "stl", dict(vis=0.0), 0.04), *report("m:used-0.12", sad=0.5, arms=(-1.25, -0.10)), *thing("m:used-0.12", "bagC", 0.0, -0.36, 0.0, 0.95, 0.72, hold="boss.robe"), *who("m:used-0.12", "hc", 0.46, 0.15, -PI2 + 0.45, sad=0.8, head=(0.25, 0, 0)), *shake("m:used+0.2", "boss", 4, 0.22, 0.15), ("m:give+0.0", "hc", dict(face=PI2 - 0.4, x=0.62), 0.6), ("m:give+0.2", "hc", dict(head=(0.35, 0, 0)), 0.4),
        # what did God give you, that's still in a hole?
        *place("b9-0.10", "field", "pip", things=("pitA", "bagC")), *field("b9-0.10"), *thing("b9-0.10", "pitA", 0.40, -0.25, 0.0, 1.0), *thing("b9-0.10", "bagC", 0.40, -0.25, 0.2, 0.85, -0.02, hold=None), *pip("b9-0.10", -0.30, -0.35, PI2 - 0.3, s=0.76, head=(0.30, 0, 0)), ("b9+0.9", "pip", dict(face=0.10, head=(0, 0, 0)), 0.4), *nod("m:hole-0.05", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.76), -90, 12, 4.0, 45, 0.10),
        ("m:man-0.12", (0.0, 0.0, 0.94), -90, 5, 4.7, 45, 0.05),
        ("m:gave-0.12", (0.05, 0.2, 0.92), -90, 5, 4.8, 45, 0.05),
        ("b2-0.10", (0.0, 0.3, 0.94), -90, 9, 5.0, 45, 0.05),
        ("m:two-0.12", (0.0, 0.0, 0.76), -90, 9, 3.6, 45, 0.06),
        ("m:one-0.12", (0.0, 0.0, 0.76), -90, 9, 3.6, 45, 0.06),
        ("m:knew-0.12", (0.0, 0.0, 0.76), -90, 9, 3.6, 45, 0.06),
        ("b3-0.10", (0.0, 0.2, 0.80), -90, 9, 4.9, 45, 0.05),
        ("m:ten-0.12", (0.0, 0.1, 0.84), -90, 7, 4.2, 45, 0.05),
        ("m:four-0.12", (0.0, 0.0, 0.84), -90, 9, 4.2, 45, 0.06),
        ("b4-0.10", (0.0, 0.0, 0.80), -90, 9, 4.0, 45, 0.06),
        ("b5-0.10", (0.0, 0.0, 0.76), -90, 12, 4.2, 45, 0.05),
        ("m:look-0.12", (0.0, 0.2, 0.92), -90, 5, 4.8, 45, 0.05),
        ("m:well-0.12", (0.02, 0.1, 0.84), -90, 8, 4.8, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.94), -90, 5, 4.5, 45, 0.05),
        ("m:say-0.12", (0.05, 0.1, 0.84), -90, 8, 4.8, 45, 0.05),
        ("m:same-0.12", (0.0, 0.0, 0.98), -90, 3, 3.0, 45, 0.08),
        ("b7-0.10", (0.0, 0.0, 0.94), -90, 5, 4.5, 45, 0.05),
        ("m:scared-0.12", (0.0, 0.0, 0.92), -90, 5, 4.6, 45, 0.05),
        ("m:hid-0.12", (0.0, 0.0, 0.92), -90, 4, 3.4, 45, 0.08),
        ("m:lose-0.12", (0.0, 0.0, 0.92), -90, 5, 4.4, 45, 0.05),
        ("m:used-0.12", (0.0, 0.0, 0.66), -90, 8, 2.8, 45, 0.10),
        ("b9-0.10", (0.05, 0.0, 0.92), -90, 5, 4.6, 45, 0.05),
        (None, (0.05, -0.1, 0.52), -90, 14, 3.6, 45, 0.08),
    ],
    sfx=[("0.05", "dig.wav", 0.10), ("0.80", "dig.wav", 0.10), ("m:bury+0.6", "stomp.wav", 0.05), ("b2+0.35", "clink.wav", 0.06), ("m:two+0.15", "clink.wav", 0.06), ("m:one+0.3", "clink.wav", 0.06), ("m:ten+0.9", "ding.wav", 0.08), ("m:four+1.7", "ding.wav", 0.08), ("m:dug-0.05", "dig.wav", 0.10), ("m:dug+0.75", "dig.wav", 0.10), ("m:well+0.0", "sparkle.wav", 0.05), ("m:well2-0.05", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)
