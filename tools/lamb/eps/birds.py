"""Little Lamb Stories EP25: do not worry, the birds and the flowers (Matthew 6:25-34). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2, PI = math.pi / 2, math.pi
OFF, ON = dict(vis=0.0), dict(vis=1.0)
WHO = ("jesus", "father", "mother", "boy", "girl", "elder", "wo3", "farmer", "king")
OVER = dict(father=1.62, mother=1.62, boy=1.30, girl=1.30, elder=1.62)          # how high each one's cloud hangs
FIELD = dict(lil1=(-1.50, 1.18, 0.95), lil2=(1.52, 1.16, 1.0), lil3=(-0.30, 1.55, 1.0), lil4=(0.62, 1.75, 1.0), lil5=(-1.55, 1.75, 1.0), lil6=(1.60, 1.70, 1.0))


def everyone(t, who, dur=0.04, **ch):
    return [(t, n, dict(ch), dur) for n in who]


def only(t, *who):
    """On a cut: these people are here, the others are not."""
    return [(t, n, dict(s=1.0 if n in who else 0.0, eyes=0.0, lean=0.0, kneel=0.0, head=(0, 0, 0), arms="down", sad=0.0, joy=0.0, rz=0.0), 0.04) for n in WHO]


def clouds(t, *who):
    return [(t, "w_" + n, dict(vis=1.0 if n in who else 0.0, s=1.0, x=0.0, y=0.0, z=OVER[n]), 0.04) for n in OVER]


def bob(t, who, n=6, h=0.035):
    """Clouds that bob slowly up and down over their people."""
    return [(f"{t}+{0.05 + 0.13 * j + 0.75 * i:.2f}", "w_" + w, dict(z=OVER[w] + (h if i % 2 == 0 else 0.0)), 0.75) for j, w in enumerate(who) for i in range(n)]


def bye(t, n):
    """A worry goes: the cloud shrinks away with a little jump."""
    return [(t, "w_" + n, dict(z=OVER[n] + 0.12, s=1.12), 0.18), (f"{t}+0.18", "w_" + n, dict(s=0.0, z=OVER[n] + 0.24), 0.28), (f"{t}+0.5", "w_" + n, OFF, 0.04)]


def peep(t, n, z, times=3, h=0.035, gap=0.22):
    return [k for i in range(times) for k in ((f"{t}+{i * gap:.2f}", n, dict(z=z + h), gap * 0.4), (f"{t}+{i * gap + gap * 0.4:.2f}", n, dict(z=z), gap * 0.4))]


def dig(t, z=0.0):
    return [(t, "farmer", dict(armR=(-0.45, 0.05), armL=(-0.35, -0.15), lean=0.28), 0.25), (f"{t}+0.35", "farmer", dict(armR=(-1.25, 0.10), armL=(-1.05, -0.10), lean=0.0), 0.3),
            (f"{t}+0.38", "clods", dict(vis=1.0, x=0.08, y=0.30, z=0.10), 0.04), (f"{t}+0.42", "clods", dict(x=-0.10, z=0.34), 0.16), (f"{t}+0.58", "clods", dict(x=-0.26, z=0.06), 0.17), (f"{t}+0.76", "clods", OFF, 0.04)]


EP = dict(
    slug="birds", title="WHY JESUS POINTED AT A BIRD", ref="Matthew 6",
    verse=["\u201cConsider the lilies of the field,", "how they grow; they toil not,", "neither do they spin.\u201d"],
    verse_ref="MATTHEW 6:28 (KJV)",
    vo=dict(
        text=("When people were worried about everything, Jesus pointed at a bird.\n"
              "They had real problems. What will we eat? What will we wear? What about tomorrow?\n"
              "\"Look at the birds,\" Jesus said. \"They don't plant. They don't fill up barns. And your Father in heaven feeds them.\"\n"
              "\"Aren't you worth so much more than they are?\"\n"
              "\"Can worrying add one single hour to your life?\"\n"
              "Then he looked at the flowers. \"They don't work. They don't sew. But not even King Solomon, in all his gold, was dressed as beautifully as one of these.\"\n"
              "\"If God takes such good care of the flowers... won't he take care of you?\"\n"
              "\"So don't worry about tomorrow. Put God first, and he will give you what you need.\"\n"
              "A whole new year is starting. You don't have to carry it all today.\n"
              "So what worry can you hand over to him right now?"),
        beats=["When people", "They had", "\"Look at", "\"Aren't", "\"Can worrying", "Then he", "\"If God", "\"So don't", "A whole", "So what"],
        marks={"jesus": "Jesus pointed", "bird": "a bird", "eat": "we eat", "wear": "we wear", "tom0": "about tomorrow?", "look": "Look at the birds", "plant": "plant", "barns": "barns", "father": "your Father", "feeds": "feeds", "worth": "worth", "hour": "single hour", "life": "your life", "flowers": "flowers.", "work": "work.", "sew": "sew", "king": "King Solomon", "gold": "his gold", "one": "one of these", "care": "such good", "you": "care of you", "tom": "worry about tomorrow.", "first": "God first", "give": "give you", "year": "new year", "carry": "carry", "today": "today", "hand": "hand over"}),
    music=dict(sad="b1", resolve="m:look-0.2"),
    endcard_at="b9-0.2",
    mood=[("m:tom0-0.55", "dusk", 0.04), ("b2-0.1", "story", 0.04), ("b4-0.05", "night", 0.04), ("m:life+0.3", "dusk", 1.0), ("b5-0.1", "story", 0.04)],
    set=dict(road=False, hills=8, stones=9, trees=[(-2.75, 2.7, 1.05), (2.65, 2.6, 1.0), (-0.2, 3.2, 0.8)], sun=False, clear=[(-1.8, 1.8, -1.6, 2.1)]),
    push=False, hands=True, clip_ok=[("perch", "*"), ("nest", "*")],
    cast=dict(
        jesus=dict(preset="jesus", x=0.02, y=0.72, face=0.0), father=dict(preset="man1", x=-0.62, y=0.30, face=0.35, sad=0.8), mother=dict(preset="woman2", x=0.68, y=0.34, face=-0.40, sad=0.8), boy=dict(preset="boy", x=0.36, y=-0.10, face=-0.3, sad=0.7), girl=dict(preset="girl", x=1.20, y=0.00, face=-0.7, sad=0.7, s=1.0), elder=dict(preset="elder", x=-1.16, y=0.62, face=0.75, sad=0.8),
        wo3=dict(preset="woman3", x=-0.5, y=0.3, s=0.0), farmer=dict(preset="man2", x=0.25, y=0.55, s=0.0), king=dict(preset="king", x=0.0, y=0.95, s=0.0),
        pip=dict(kind="pip", x=0.0, y=-0.62, face=-0.15, s=0.0),
    ),
    props=dict(
        sun=dict(kind="sunball", x=-1.0, y=4.4, z=2.7, s=1.15),
        **{"w_" + n: dict(kind="worry", hold=n + ".over", x=0.0, y=0.0, z=z) for n, z in OVER.items()}, w_pip=dict(kind="worry", x=0.02, y=-0.86, z=0.92, vis=0.0), w_hand=dict(kind="worry", x=0.0, y=0.0, z=0.9, vis=0.0),
        blue=dict(kind="bird", args=dict(col=(0.40, 0.56, 0.80), breast=(0.96, 0.82, 0.66)), x=2.2, y=0.1, z=2.0, s=1.25, vis=0.0, flap=(0.28, 0.85)), rust=dict(kind="bird", args=dict(col=(0.80, 0.42, 0.28), breast=(0.98, 0.90, 0.74)), s=1.2, vis=0.0, flap=(0.31, 0.85)), yel=dict(kind="bird", args=dict(col=(0.95, 0.76, 0.32), breast=(0.99, 0.94, 0.78)), s=1.15, vis=0.0, flap=(0.33, 0.85)),
        **{n: dict(kind="lilies", x=x, y=y, s=s, args=dict(count=8, w=0.24, d=0.14, cols=(("white", "pink", "gold"), ("violet", "white", "gold"), ("red", "white", "pink"))[i % 3])) for i, (n, (x, y, s)) in enumerate(FIELD.items())},
        **{f"new{k}": dict(kind="lilies", x=x, y=y, s=0.0, args=dict(count=7, w=0.20, d=0.10, cols=c)) for k, (x, y, c) in enumerate(((-1.00, -0.36, ("white", "gold")), (1.02, -0.36, ("pink", "white")), (-0.44, -0.56, ("violet", "white")), (0.44, -0.58, ("gold", "red")), (0.02, -0.70, ("white", "pink"))))},
        empty=dict(kind="openbasket", hold="mother.robe", x=0.0, y=-0.42, z=0.44, s=1.1, vis=0.0), rag=dict(kind="rag", hold="father.robe", x=0.0, y=-0.44, z=0.80, vis=0.0), pat=dict(kind="patches", hold="girl.robe", vis=1.0), pat2=dict(kind="patches", hold="boy.robe", vis=1.0),
        furrow=dict(kind="furrows", x=0.0, y=0.00, vis=0.0, args=dict(w=1.5, rows=5)), spade=dict(kind="spade", hold="farmer.R", x=0.0, y=-0.02, z=0.02, vis=0.0), clods=dict(kind="clods", vis=0.0), perch=dict(kind="stone", x=-0.48, y=-0.42, z=0.02, args=dict(r=0.16), vis=0.0),
        barn=dict(kind="barn", x=0.30, y=1.35, vis=0.0), sk1=dict(kind="sack", x=0.86, y=0.62, s=0.95, vis=0.0), sk2=dict(kind="sack", x=1.12, y=0.76, vis=0.0), sh1=dict(kind="sheaf", x=-0.56, y=0.70, vis=0.0), sh2=dict(kind="sheaf", x=-0.86, y=0.86, vis=0.0, s=1.1), sk3=dict(kind="sack", hold="farmer.robe", x=0.0, y=-0.38, z=0.36, vis=0.0, s=0.9),
        branch=dict(kind="branch", x=0.0, y=0.30, z=1.30, vis=0.0), nest=dict(kind="nest", x=0.0, y=0.22, z=1.315, vis=0.0), **{f"ch{k}": dict(kind="chick", x=x, y=0.19 + y, z=1.36, rz=r, vis=0.0) for k, (x, y, r) in enumerate(((-0.088, 0.0, 0.25), (0.012, -0.045, 0.0), (0.100, 0.015, -0.25)))}, berry=dict(kind="berry", vis=0.0),
        mat=dict(kind="mat", x=0.0, y=0.95, vis=0.0), lamp=dict(kind="oillamp", x=-0.98, y=0.62, z=0.045, s=1.3, vis=0.0), flame=dict(kind="flame", x=-0.98, y=0.62 - 0.11, z=0.055, s=1.3, vis=0.0, args=dict(power=5.0)), moon=dict(kind="moon", x=-1.9, y=4.35, z=2.6, vis=0.0),
        sew=dict(kind="sewing", hold="wo3.robe", vis=0.0), needle=dict(kind="needle", hold="wo3.R", x=0.0, y=-0.05, z=0.0, vis=0.0),
        hall=dict(kind="hall", x=0.0, y=0.95, vis=0.0), throne=dict(kind="throne", x=0.0, y=1.75, vis=0.0), crown=dict(kind="crown", hold="king.robe", x=0.0, y=0.03, z=1.185, vis=0.0), gold1=dict(kind="chest", x=-0.78, y=0.80, rz=0.35, vis=0.0), gold2=dict(kind="coins", x=-0.72, y=0.42, vis=0.0), pot=dict(kind="king_lily", x=0.52, y=0.22, z=0.02, vis=0.0),
        full=dict(kind="basket", hold="wo3.robe", x=0.0, y=-0.36, z=0.46, s=1.15, vis=0.0), loaf=dict(kind="loaves", hold="boy.robe", x=0.0, y=-0.30, z=0.36, vis=0.0), load=dict(kind="load", hold="father.robe", vis=0.0), load2=dict(kind="load", x=0.26, y=0.20, z=0.0, rz=0.5, vis=0.0),
    ),
    keys=[
        # the hook: everybody worried, and a bird that is not
        *bob("0", ("mother", "boy", "girl", "elder"), 5), *bob("0", ("father",), 2), ("0", "mother", dict(arms="pray"), 0.04), ("0", "father", dict(arms=(-0.95, -0.40)), 0.04), ("0", "elder", dict(armR=(-1.9, -0.35)), 0.04), *[(f"{0.1 + 0.55 * i:.2f}", "father", dict(rz=0.0, head=(0.05, 0, 0.22 if i % 2 else -0.22)), 0.5) for i in range(3)],
        ("0.45", "blue", dict(vis=1.0, wave=1.0, x=1.9, y=0.05, z=2.15, face=-PI2), 0.04), ("0.5", "blue", dict(x=-0.52, y=0.20), 1.35), ("0.5", "blue", dict(z=1.42), 1.45), ("1.72", "w_father", dict(z=2.00), 0.28),
        ("1.98", "blue", dict(hold="father.robe", x=0.0, y=-0.045, z=1.30, face=0.0, wave=0.0), 0.04), ("1.98", "father", dict(head=(-0.10, 0, 0), arms="down"), 0.25), ("m:jesus-0.15", "jesus", dict(face=-0.55, armL=(-1.55, 0.30), joy=0.8), 0.35), ("m:jesus+0.2", "mother", dict(head=(0, 0, -0.5), arms="down"), 0.35), ("m:jesus+0.3", "boy", dict(head=(-0.1, 0, -0.6), face=-0.7), 0.35), ("m:jesus+0.35", "elder", dict(head=(-0.1, 0, 0.4)), 0.35),
        *peep("m:bird+0.1", "blue", 1.30, 4), ("m:bird+0.1", "father", dict(sad=0.2, head=(-0.22, 0, 0)), 0.3),
        # they had real problems
        *only("b1", "father", "mother", "boy", "girl", "elder"), ("b1", "blue", dict(OFF, hold=None), 0.04), *everyone("b1", ("father", "mother", "boy", "girl", "elder"), sad=0.9), *clouds("b1", *OVER), *bob("b1", tuple(OVER), 3),
        ("b1", "father", dict(x=-0.42, y=0.30, face=0.45, arms="open"), 0.04), ("b1", "mother", dict(x=0.32, y=0.34, face=-0.45, arms="pray"), 0.04), ("b1", "boy", dict(x=0.02, y=-0.22, face=0.0), 0.04), ("b1", "girl", dict(x=0.86, y=0.00, face=-0.5), 0.04), ("b1", "elder", dict(x=-1.02, y=0.36, face=0.6, armR=(-1.9, -0.35)), 0.04), ("b1+0.4", "father", dict(head=(0, 0, 0.5)), 0.4), ("b1+0.9", "mother", dict(head=(0.1, 0, -0.4)), 0.4),
        # what will we eat?
        *only("m:eat-0.55", "mother", "boy"), *clouds("m:eat-0.55", "mother", "boy"), ("m:eat-0.55", "empty", ON, 0.04), ("m:eat-0.55", "mother", dict(x=-0.26, y=0.18, face=0.50, arms=(-0.95, 0.02), sad=0.9, head=(0.15, 0, 0)), 0.04), ("m:eat-0.55", "boy", dict(x=0.40, y=0.02, face=-1.05, arms=(-0.75, -0.55), sad=0.9), 0.04), ("m:eat", "mother", dict(head=(0.2, 0, 0.35)), 0.4), ("m:eat+0.1", "boy", dict(head=(-0.15, 0, -0.2)), 0.4),
        # what will we wear?
        *only("m:wear-0.45", "father", "girl"), *clouds("m:wear-0.45", "father", "girl"), ("m:wear-0.45", "empty", OFF, 0.04), ("m:wear-0.45", "rag", ON, 0.04), ("m:wear-0.45", "father", dict(x=-0.26, y=0.26, face=0.25, arms=(-1.25, 0.10), sad=0.9, head=(0.2, 0, 0)), 0.04), ("m:wear-0.45", "girl", dict(x=0.42, y=0.02, face=-0.55, arms=(-0.95, -0.50), sad=0.9), 0.04), *[(f"m:wear-0.4+{0.12 * i:.2f}", "girl", dict(rz=0.03 if i % 2 else -0.03), 0.12) for i in range(11)], ("m:wear+0.2", "father", dict(head=(0.1, 0, 0.4)), 0.4),
        # what about tomorrow?
        *only("m:tom0-0.55", "elder"), *clouds("m:tom0-0.55", "elder"), ("m:tom0-0.55", "rag", OFF, 0.04), ("m:tom0-0.55", "w_elder", dict(s=1.7, z=1.80), 0.04), ("m:tom0-0.55", "elder", dict(x=-0.10, y=0.10, face=0.25, armR=(-2.05, -0.30), armL=(-0.9, -0.5), sad=1.0, head=(0.1, 0, 0)), 0.04), *[(f"m:tom0-0.4+{0.5 * i:.2f}", "elder", dict(head=(0.1, 0, 0.35 if i % 2 else -0.35)), 0.45) for i in range(5)],
        # look at the birds
        *only("b2-0.1", "jesus", "boy", "girl"), *clouds("b2-0.1", "boy", "girl"), ("b2-0.1", "jesus", dict(x=-0.05, y=0.50, face=0.15, armR=(-1.55, 0.30), joy=0.8, head=(0, 0, 0.3)), 0.04), ("b2-0.1", "boy", dict(x=-0.62, y=-0.02, face=2.45, sad=0.0), 0.04), ("b2-0.1", "girl", dict(x=0.82, y=-0.02, face=-2.45, sad=0.0), 0.04), ("b2-0.1", "blue", dict(vis=1.0, hold="jesus.R", x=0.0, y=-0.01, z=0.050, face=-0.35, wave=0.0), 0.04), *peep("m:look+0.3", "blue", 0.050, 3), *peep("m:look+1.6", "blue", 0.050, 2), ("m:look+0.9", "jesus", dict(head=(0, 0, -0.2)), 0.5), ("m:look+1.0", "blue", dict(face=0.5), 0.2), ("m:look+2.0", "blue", dict(face=-0.4), 0.2),
        # they do not plant
        *only("m:plant-0.65", "farmer"), *clouds("m:plant-0.65"), *everyone("m:plant-0.65", ("furrow", "spade", "perch"), vis=1.0), ("m:plant-0.65", "farmer", dict(x=0.24, y=0.74, face=-0.45, armR=(-0.75, 0.05), armL=(-0.6, -0.15), sad=0.3, head=(0.15, 0, 0)), 0.04), *dig("m:plant-0.55"), *dig("m:plant+0.35"), ("m:plant-0.65", "blue", dict(hold=None, x=-0.46, y=-0.42, z=0.108, face=0.9, wave=0.0, vis=1.0), 0.04), *[(f"m:plant-0.35+{0.45 * i:.2f}", "blue", dict(ry=0.0, rx=0.45 if i % 2 == 0 else 0.0), 0.2) for i in range(4)],
        # they do not fill up barns
        *everyone("m:barns-0.7", ("furrow", "spade", "perch", "clods"), vis=0.0), *everyone("m:barns-0.7", ("barn", "sk1", "sk2", "sh1", "sh2", "sk3"), vis=1.0), ("m:barns-0.7", "farmer", dict(x=-1.05, y=0.10, face=PI2 + 0.45, arms=(-0.95, -0.12), lean=-0.10, sad=0.4, head=(0, 0, 0)), 0.04), ("m:barns-0.65", "farmer", dict(x=0.05, y=0.42), 2.0),
        *everyone("m:barns-0.7", ("lil3", "lil4"), vis=0.0), *everyone("m:father-0.2", ("lil3", "lil4"), vis=1.0), ("m:barns-0.7", "blue", dict(x=0.05, y=1.35, z=1.40, face=0.2, rx=0.0), 0.04), ("m:barns-0.7", "rust", dict(vis=1.0, x=0.34, y=1.35, z=1.40, face=-0.3), 0.04), ("m:barns-0.7", "yel", dict(vis=1.0, x=0.66, y=1.35, z=1.40, face=0.1), 0.04), *peep("m:barns-0.3", "blue", 1.40, 5), *peep("m:barns-0.1", "yel", 1.40, 4),
        # and your Father feeds them
        *only("m:father-0.2"), *everyone("m:father-0.2", ("barn", "sk1", "sk2", "sh1", "sh2", "sk3", "rust", "yel"), vis=0.0), *everyone("m:father-0.2", ("branch", "nest", "ch0", "ch1", "ch2"), vis=1.0), *[(f"m:father-0.15+{0.07 * k + 0.24 * i:.2f}", f"ch{k}", dict(z=1.395 if i % 2 == 0 else 1.36), 0.12) for k in range(3) for i in range(12)],
        ("m:father-0.2", "blue", dict(x=1.05, y=0.10, z=2.02, face=-PI2, wave=1.0, s=1.15), 0.04), ("m:father-0.15", "blue", dict(x=0.262, y=0.215, z=1.435), 1.15), ("m:father+0.95", "blue", dict(wave=0.0, face=-1.15), 0.2), ("m:father-0.2", "berry", dict(vis=1.0, x=0.86, y=0.10, z=2.22), 0.04), ("m:father-0.15", "berry", dict(x=0.092, y=0.140, z=1.638), 1.15), ("m:feeds+0.1", "blue", dict(rx=0.42), 0.2), ("m:feeds+0.1", "berry", dict(x=0.082, y=0.120, z=1.555), 0.2), ("m:feeds+0.32", "berry", OFF, 0.04), ("m:feeds+0.45", "blue", dict(rx=0.0), 0.2),
        # aren't you worth much more?
        *only("b3-0.1", "jesus", "boy", "mother"), *clouds("b3-0.1", "boy", "mother"), *everyone("b3-0.1", ("branch", "nest", "ch0", "ch1", "ch2"), vis=0.0), ("b3-0.1", "jesus", dict(x=-0.32, y=0.10, face=0.85, kneel=0.75, joy=0.9, armR=(-1.05, 0.12)), 0.04), ("b3-0.1", "boy", dict(x=0.39, y=-0.11, face=-0.75, sad=0.4), 0.04), ("b3-0.1", "mother", dict(x=0.72, y=0.62, face=-0.6, arms="pray", sad=0.4), 0.04), ("b3-0.1", "blue", dict(vis=1.0, hold="jesus.robe", x=-0.235, y=0.0, z=0.545, face=0.35, wave=0.0, s=1.0), 0.04), *peep("b3+0.2", "blue", 0.545, 3),
        ("m:worth", "boy", dict(sad=0.0, joy=1.0, head=(-0.1, 0, 0)), 0.5), *bye("m:worth+0.75", "boy"), ("m:worth+1.1", "boy", dict(arms="up"), 0.35), ("m:worth+1.6", "mother", dict(sad=0.0, joy=0.6), 0.5),
        # one single hour: the night watch
        *only("b4-0.05", "father"), *clouds("b4-0.05", "father"), ("b4-0.05", "w_father", dict(s=1.35, z=1.70), 0.04), ("b4-0.05", "blue", dict(OFF, hold=None), 0.04), *everyone("b4-0.05", ("mat", "lamp", "flame", "moon"), vis=1.0), ("b4-0.05", "sun", dict(vis=0.0), 0.04), ("b5-0.1", "sun", dict(vis=1.0), 0.04), ("b4-0.05", "father", dict(x=-0.55, y=0.30, face=PI2 - 0.3, arms=(-0.95, -0.40), sad=0.9), 0.04), ("b4", "father", dict(x=0.50), 1.1), ("b4+1.1", "father", dict(face=-PI2 + 0.3), 0.25), ("b4+1.3", "father", dict(x=-0.50), 1.1), ("b4+2.4", "father", dict(face=PI2 - 0.3), 0.25), ("b4+2.6", "father", dict(x=0.02), 0.65), ("b4", "moon", dict(x=0.0, z=3.35), 1.7), ("b4+1.7", "moon", dict(x=1.95, z=2.3), 1.6),
        ("m:life+0.1", "father", dict(face=0.0, arms="open", head=(0, 0, 0)), 0.35), ("m:life+0.5", "flame", dict(s=0.0), 0.2), ("m:life+0.5", "father", dict(arms="down", head=(0.25, 0, 0), eyes=0.55), 0.6),
        # the flowers
        *only("b5-0.1", "jesus", "girl"), *clouds("b5-0.1", "girl"), *everyone("b5-0.1", ("mat", "lamp", "flame", "moon"), vis=0.0), ("b5-0.1", "jesus", dict(x=-0.36, y=0.36, face=0.6, kneel=0.75, joy=0.8, armR=(-1.0, 0.0), head=(0.15, 0, 0)), 0.04), ("b5-0.1", "girl", dict(x=0.62, y=0.30, face=-0.85, sad=0.2, head=(0.2, 0, 0)), 0.04), ("b5-0.1", "new4", dict(s=1.15, x=0.10, y=-0.08), 0.04), ("m:flowers", "girl", dict(kneel=0.4, arms=(-0.8, 0.05)), 0.5),
        *only("m:work-0.55", "wo3"), *clouds("m:work-0.55"), ("m:work-0.55", "sew", ON, 0.04), ("m:work-0.55", "needle", ON, 0.04), ("m:work-0.55", "wo3", dict(x=-0.40, y=0.32, face=0.35, kneel=0.75, sad=0.5, armL=(-0.95, 0.05), armR=(-1.05, 0.0), head=(0.25, 0, 0)), 0.04), ("m:work-0.55", "new4", dict(s=1.5, x=0.46, y=0.02), 0.04), *[(f"m:work-0.45+{0.32 * i:.2f}", "wo3", dict(armR=(-1.45, 0.20) if i % 2 == 0 else (-1.02, -0.05)), 0.3) for i in range(13)], *[(f"m:work-0.5+{0.8 * i:.2f}", "new4", dict(ry=0.07 if i % 2 == 0 else -0.07), 0.8) for i in range(5)],
        # not even King Solomon
        *only("m:king-0.85", "king"), *everyone("m:king-0.85", ("sew", "needle"), vis=0.0), ("m:king-0.85", "new4", dict(s=0.0, ry=0.0), 0.04), *everyone("m:king-0.85", tuple(FIELD), s=0.0), *everyone("m:king-0.85", ("hall", "throne", "crown", "gold1", "gold2"), vis=1.0), ("m:king-0.85", "king", dict(x=0.0, y=0.62, face=0.0, arms="hips", proud=1.0, joy=0.6), 0.04), ("m:king+0.1", "king", dict(arms="open"), 0.4), ("m:gold", "king", dict(face=0.35, armL=(-1.2, -0.35)), 0.4), ("m:gold+0.6", "king", dict(face=-0.2, armL="open", armR=(-1.2, -0.35)), 0.4),
        ("m:one-1.75", "pot", dict(vis=1.0, s=0.1), 0.04), ("m:one-1.7", "pot", dict(s=1.12), 0.2), ("m:one-1.5", "pot", dict(s=1.0), 0.15), ("m:one-1.4", "king", dict(face=0.75, head=(0.25, 0, 0.2), proud=0.0, joy=0.0, arms="down"), 0.5), ("m:one-0.7", "king", dict(head=(0.35, 0, -0.5), armL=(-0.9, -0.2)), 0.4), ("m:one-0.2", "king", dict(head=(0.25, 0, 0.2), armL="down"), 0.4), ("m:one+0.5", "king", dict(lean=0.18, joy=0.7), 0.6),
        # such good care
        *only("b6-0.1", "jesus", "father", "mother", "boy", "girl"), *clouds("b6-0.1", "father", "mother", "girl"), *everyone("b6-0.1", ("hall", "throne", "crown", "gold1", "gold2", "pot"), vis=0.0), *[("b6-0.1", n, dict(s=s), 0.04) for n, (x, y, s) in FIELD.items()], ("b6-0.1", "new4", dict(x=0.02, y=-0.70), 0.04), ("b6-0.1", "jesus", dict(x=0.0, y=0.50, face=0.0, arms="open", joy=0.8), 0.04), ("b6-0.1", "father", dict(x=-0.80, y=0.42, face=0.75, sad=0.5), 0.04), ("b6-0.1", "mother", dict(x=0.82, y=0.44, face=-0.75, sad=0.4), 0.04), ("b6-0.1", "boy", dict(x=-0.45, y=-0.12, face=0.5, joy=1.0), 0.04), ("b6-0.1", "girl", dict(x=0.47, y=-0.10, face=-0.5, sad=0.2), 0.04),
        *[k for i in range(5) for k in ((f"m:care-0.6+{0.28 * i:.2f}", f"new{i}", dict(s=1.18), 0.18), (f"m:care-0.6+{0.28 * i + 0.18:.2f}", f"new{i}", dict(s=1.0), 0.14))], ("m:care+0.3", "boy", dict(face=0.1, head=(0.25, 0, -0.3)), 0.4), ("m:care+0.5", "girl", dict(face=0.1, head=(0.25, 0, 0.3), joy=1.0, sad=0.0), 0.4), *bye("m:care+1.2", "girl"),
        *everyone("m:you-0.55", ("boy", "girl", "mother"), s=0.0), ("m:you-0.5", "jesus", dict(face=-0.75, armL=(-1.25, 0.05), armR="down"), 0.5), ("m:you-0.2", "father", dict(head=(-0.1, 0, 0.15), sad=0.2), 0.5),
        # do not worry about tomorrow
        *only("b7", "father", "mother", "boy", "girl", "wo3"), *clouds("b7", "father", "mother"), ("b7", "father", dict(x=-0.36, y=0.18, face=0.15, kneel=0.75, arms="pray", head=(0.25, 0, 0), eyes=1.0), 0.04), ("b7", "mother", dict(x=0.34, y=0.22, face=-0.15, kneel=0.75, arms="pray", head=(0.25, 0, 0), eyes=1.0), 0.04), ("b7", "boy", dict(x=-0.90, y=0.14, face=0.35, kneel=0.5, arms="pray", eyes=1.0), 0.04), ("b7", "girl", dict(x=0.90, y=0.16, face=-0.35, kneel=0.5, arms="pray", eyes=1.0), 0.04), ("b7", "wo3", dict(s=0.0), 0.04), *bye("m:tom+0.9", "mother"), ("m:first-0.2", "father", dict(head=(-0.2, 0, 0), eyes=0.0), 0.5),
        ("m:first-0.1", "w_father", dict(s=0.75), 0.6),
        *only("m:give-0.35", "father", "mother", "boy", "girl", "wo3"), *clouds("m:give-0.35", "father"), ("m:give-0.35", "w_father", dict(s=0.75), 0.04), ("m:give-0.35", "full", ON, 0.04), ("m:give-0.35", "wo3", dict(x=0.80, y=0.64, face=-0.95, arms=(-0.95, 0.02), joy=0.9), 0.04), ("m:give-0.3", "wo3", dict(x=0.38, y=0.36), 1.0), ("m:give-0.35", "mother", dict(x=-0.50, y=0.54, face=0.80, arms="pray", joy=0.9), 0.04), ("m:give+0.6", "mother", dict(arms="open"), 0.4), ("m:give-0.35", "father", dict(x=-1.10, y=0.58, face=0.90, joy=0.8), 0.04), ("m:give-0.35", "boy", dict(x=-0.36, y=-0.14, face=1.75, joy=1.0), 0.04), ("m:give-0.35", "girl", dict(x=0.88, y=0.06, face=-2.0, joy=1.0), 0.04),
        ("m:give+1.2", "loaf", dict(vis=1.0, s=0.2), 0.04), ("m:give+1.25", "loaf", dict(s=1.0), 0.25), ("m:give+1.2", "boy", dict(arms=(-0.95, -0.05), face=0.25), 0.3), ("m:give+1.5", "girl", dict(arms="up", face=-0.35), 0.35),
        # a new year, and far too much to carry
        *only("b8-0.05", "father"), *clouds("b8-0.05", "father"), ("b8-0.05", "w_father", dict(z=2.35, y=0.10, s=1.2), 0.04), ("b8-0.05", "full", OFF, 0.04), ("b8-0.05", "loaf", OFF, 0.04), ("b8-0.05", "load", ON, 0.04), ("b8-0.05", "father", dict(x=-0.42, y=0.20, face=PI2 - 0.35, lean=0.0, arms="down", sad=0.6), 0.04), ("b8", "father", dict(x=0.26), 2.7), *[(f"b8+{0.45 * i:.2f}", "father", dict(rz=0.045 if i % 2 == 0 else -0.045), 0.45) for i in range(6)], ("b8+2.7", "father", dict(rz=0.0, face=0.5), 0.3),
        ("m:carry-0.25", "load", dict(hold=None, x=0.0, y=0.0, z=0.0, face=0.0, vis=0.0), 0.04), ("m:carry-0.25", "load2", dict(vis=1.0), 0.04), ("m:carry-0.2", "load2", dict(z=-0.61), 0.40), ("m:carry-0.2", "load2", dict(x=-0.42, y=0.10, rz=0.75), 0.45), ("m:carry-0.25", "w_father", dict(y=0.0, z=1.62, s=0.9), 0.5), ("m:carry+0.35", "father", dict(sad=0.0, joy=0.9, arms="up", head=(-0.2, 0, 0)), 0.4), ("m:today+0.2", "father", dict(arms="down", head=(0, 0, 0)), 0.4),
        # hand it over
        *only("b9-0.1", "father", "jesus"), *clouds("b9-0.1"), ("b9-0.1", "load2", OFF, 0.04), ("b9-0.1", "father", dict(x=-0.42, y=0.16, face=PI2 - 0.35, arms=(-1.10, -0.10), joy=0.4), 0.04), ("b9-0.1", "jesus", dict(x=0.46, y=0.20, face=-PI2 + 0.35, arms=(-0.95, 0.10), joy=0.9), 0.04), ("b9-0.1", "w_hand", dict(vis=1.0, s=0.85, x=-0.10, y=0.02, z=0.98), 0.04), ("m:hand-0.3", "w_hand", dict(x=0.07, y=0.03, z=0.96), 0.7), ("m:hand+0.45", "w_hand", dict(s=0.0, z=1.30), 0.45), ("m:hand+0.9", "w_hand", OFF, 0.04),
        ("m:hand+0.65", "blue", dict(vis=1.0, hold=None, x=0.05, y=0.02, z=1.02, s=0.2, face=0.6, wave=1.0), 0.04), ("m:hand+0.7", "blue", dict(s=1.25), 0.2), ("m:hand+0.75", "blue", dict(x=1.55, y=-0.45, z=1.42), 1.2), ("m:hand+0.5", "father", dict(arms="open", joy=1.0, head=(-0.15, 0, 0.1)), 0.4),
        # and Pip
        ("m:hand+1.95", "pip", dict(s=0.62), 0.04), *only("m:hand+1.95"), ("m:hand+1.95", "w_pip", dict(vis=1.0, s=0.8, z=0.86), 0.04), ("m:hand+1.95", "new4", dict(x=0.52, y=-0.35), 0.04), ("m:hand+1.95", "new2", dict(x=-0.52, y=-0.35), 0.04), ("m:hand+1.95", "new3", dict(s=0.0), 0.04), ("m:hand+1.95", "blue", dict(x=1.2, y=-0.80, z=1.55, face=-PI2, wave=1.0, s=1.15), 0.04), ("m:hand+2.1", "blue", dict(x=0.04, y=-0.865, z=0.475), 1.15), ("m:hand+2.45", "w_pip", dict(x=-0.40, z=1.06, s=0.9), 0.40), ("m:hand+3.05", "w_pip", dict(s=0.0, x=-0.55, z=1.20), 0.30), ("m:hand+3.4", "w_pip", OFF, 0.04),
        ("m:hand+3.25", "blue", dict(wave=0.0, face=0.2), 0.15), ("m:hand+2.2", "pip", dict(look=0.5), 0.4), ("m:hand+3.4", "pip", dict(look=0.2, face=-0.05), 0.4), *peep("m:hand+3.7", "blue", 0.475, 3),
    ],
    shots=[
        ("m:bird-0.15", (-0.05, 0.25, 0.92), -90, 6, 5.3, 45, 0.10),
        ("b1", (-0.60, 0.28, 1.18), -84, 3, 2.5, 50, 0.10),
        ("m:eat-0.55", (-0.05, 0.2, 0.92), -90, 6, 5.0, 45, 0.08),
        ("m:wear-0.45", (0.06, 0.08, 0.80), -90, 9, 3.7, 47, 0.08),
        ("m:tom0-0.55", (0.06, 0.08, 0.80), -88, 6, 3.7, 47, 0.08),
        ("b2-0.1", (-0.06, 0.10, 1.10), -90, 2, 3.9, 47, 0.10),
        ("m:plant-0.65", (0.10, 0.35, 0.95), -90, 4, 4.0, 47, 0.12),
        ("m:barns-0.7", (0.0, 0.10, 0.50), -90, 9, 3.9, 47, 0.06),
        ("m:father-0.2", (0.02, 0.9, 0.80), -90, 5, 5.6, 45, 0.06),
        ("b3-0.1", (0.03, 0.20, 1.50), -90, 7, 1.75, 50, 0.10),
        ("b4-0.05", (0.06, 0.05, 0.72), -90, 4, 3.4, 48, 0.12),
        ("b5-0.1", (0.0, 0.40, 1.05), -90, 4, 4.9, 45, 0.05),
        ("m:work-0.55", (0.08, 0.10, 0.52), -90, 8, 3.4, 47, 0.12),
        ("m:king-0.85", (0.04, 0.15, 0.50), -90, 7, 3.1, 48, 0.08),
        ("m:one-0.05", (0.08, 0.70, 0.88), -90, 4, 4.4, 46, 0.12),
        ("b6-0.1", (0.52, 0.22, 0.48), -86, 5, 1.6, 52, 0.12),
        ("m:you-0.55", (0.0, 0.15, 0.78), -90, 8, 5.0, 45, 0.10),
        ("b7", (-0.38, 0.45, 1.00), -86, 3, 3.2, 48, 0.08),
        ("m:give-0.35", (0.0, 0.12, 0.70), -90, 5, 4.6, 45, 0.10),
        ("b8-0.05", (-0.05, 0.10, 0.70), -90, 7, 4.8, 45, 0.08),
        ("b9-0.1", (-0.08, 0.35, 1.05), -90, 4, 5.6, 45, 0.06),
        ("m:hand+1.95", (0.03, 0.12, 1.00), -90, 3, 3.9, 47, 0.08),
        (None, (0.02, -0.62, 0.70), -91, 5, 3.1, 52, 0.08),
    ],
    sfx=[("1.95", "squeak.wav", 0.05), ("m:bird+0.1", "squeak.wav", 0.05), ("m:look+0.3", "squeak.wav", 0.04), ("m:plant-0.45", "dig.wav", 0.10), ("m:plant+0.45", "dig.wav", 0.10), ("m:feeds+0.15", "squeak.wav", 0.05), ("m:worth+0.8", "puff.wav", 0.07), ("m:one-1.7", "sparkle.wav", 0.09), ("m:care-0.6", "sparkle.wav", 0.10), ("m:care+1.25", "puff.wav", 0.06), ("m:tom+0.95", "puff.wav", 0.06), ("m:give+0.8", "ding.wav", 0.07),
         ("m:carry-0.15", "boing.wav", 0.07), ("m:hand+0.5", "sparkle.wav", 0.11), ("m:hand+3.05", "puff.wav", 0.07), ("m:hand+3.7", "squeak.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)
