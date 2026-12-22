"""Little Lamb Stories EP20: the wedding at Cana (John 2:1-11). Family-friendly."""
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


JX = [1.62 + 0.44 * i for i in range(6)]          # the six stone jars
JY = 0.30


def shake(t, n, k=0.45):
    """No."""
    return [(f"{t}+{0.20 * i:.2f}", n, dict(head=(0, 0, k * (1 if i % 2 else -1) * (i < 4))), 0.2) for i in range(5)]


def shake_jug(t):
    return [(f"{float(t) + 0.13 * i:.2f}", "jug1", dict(z=0.05 if i % 2 == 0 else 0.0), 0.13) for i in range(4)]


def dance(t, who, n):
    """Children hopping from one foot to the other."""
    out = []
    for j, w in enumerate(who):
        for i in range(n):
            s = 1 if (i + j) % 2 else -1
            out.append((f"{t}+{0.36 * i:.2f}", w, dict(z=0.07, arms=(-2.3, 0.7), head=(0, 0.18 * s, 0)), 0.18))
            out.append((f"{t}+{0.36 * i + 0.18:.2f}", w, dict(z=0.0), 0.18))
    return out


EP = dict(
    slug="cana", title="THE WEDDING RAN DRY", ref="John 2",
    verse=["\u201cWhatsoever he saith", "unto you, do it.\u201d"],
    verse_ref="JOHN 2:5 (KJV)",
    vo=dict(
        text=("They ran out of wine. In the middle of the wedding.\n"
              "Back then, that was a disaster. The whole village was there, and the family would be so embarrassed.\n"
              "Jesus was a guest that day. So was his mother, Mary. \"They have no more wine,\" she told him.\n"
              "Then she turned to the servants. \"Do whatever he tells you.\"\n"
              "Nearby stood six huge stone jars. \"Fill them with water,\" Jesus said. So they did, right up to the top.\n"
              "\"Now take some to the man in charge.\"\n"
              "He took one sip... and stopped. It wasn't water anymore. It was wine!\n"
              "He called the groom over. \"Everybody serves the best wine first,\" he said. \"But you saved the best for last!\"\n"
              "Only the servants knew where it came from.\n"
              "It was the very first miracle Jesus did. And it began with a small problem... and someone who told him about it.\n"
              "What would you tell him about today?"),
        beats=["They ran", "Back then", "Jesus was", "Then she", "Nearby", "\"Now take", "He took", "He called", "Only the", "It was the very", "What would"],
        marks={"wine": "wine.", "middle": "In the middle", "disaster": "disaster", "village": "whole village", "embarrassed": "embarrassed", "guest": "guest", "mary": "Mary.", "nomore": "no more", "servants": "servants. \"Do", "whatever": "whatever", "six": "six huge", "fill": "Fill them", "did": "they did", "top": "to the top", "take": "take some", "sip": "one sip", "stopped": "and stopped", "water": "water anymore", "waswine": "was wine!", "groom": "groom", "first": "wine first", "last": "best for last", "only": "Only the servants", "where": "where it", "miracle": "miracle", "small": "small problem", "told": "told him about it"}),
    music=dict(sad="b1", resolve="b6"),
    endcard_at="b10-0.2",
    set=dict(road=False, hills=12, stones=8, sun=(-2.9, 4.4, 2.7), trees=[(-3.9, 1.5, 0.9), (3.9, 1.9, 0.9), (-1.35, 3.1, 0.8)],
             decor=[("house", dict(at=(-2.35, 2.35), w=1.7, d=1.0, h=1.15)), ("house", dict(at=(2.35, 2.45), w=1.6, d=0.9, h=1.05, wall="wall2")), ("canopy", dict(at=(0.0, 1.62)))],
             clear=[(-3.0, 3.9, -1.0, 2.0)]),
    cast=dict(
        jesus=dict(preset="jesus", x=-1.72, y=0.82, face=0.0, kneel=0.7, joy=0.5),
        mary=dict(preset="woman2", x=-1.22, y=1.10, face=0.5, joy=0.6),
        d1=dict(preset="man1", x=-2.32, y=0.84, face=0.3, kneel=0.7, joy=0.5), d2=dict(preset="man4", x=-2.86, y=0.70, face=0.6, kneel=0.7, joy=0.5),
        groom=dict(preset="man4", robe=(0.90, 0.80, 0.56), sash=(0.60, 0.16, 0.14), x=0.33, y=1.55, face=-0.35, joy=1.0),
        bride=dict(preset="woman2", robe=(0.95, 0.92, 0.88), cloth=(0.97, 0.95, 0.92), sash="gold", x=-0.33, y=1.55, face=0.35, joy=1.0),
        boss=dict(preset="elder", robe=(0.50, 0.17, 0.22), cloth=(0.90, 0.80, 0.55), x=1.22, y=1.18, face=-0.7, joy=0.7),
        srv1=dict(preset="man2", robe=(0.74, 0.62, 0.42), cloth=(0.40, 0.50, 0.36), x=0.02, y=-0.62, face=0.0),
        srv2=dict(preset="woman1", robe=(0.52, 0.58, 0.44), cloth=(0.90, 0.84, 0.68), x=0.75, y=-0.48, face=-PI2 + 0.3, s=0.0),
        g1=dict(preset="woman3", x=1.72, y=1.55, face=-0.5, joy=1.0), g2=dict(preset="man3", x=2.35, y=1.25, face=-0.7, joy=1.0),
        g3=dict(preset="woman1", x=-1.05, y=1.72, face=0.6, joy=1.0), girl=dict(preset="girl", x=0.62, y=0.62, face=-0.4, joy=1.0), boy=dict(preset="boy", x=-0.45, y=0.45, face=0.5, joy=1.0),
        pip=dict(kind="pip", x=0.95, y=-1.05, face=-0.4, s=0.0),
    ),
    props=dict(
        table=dict(kind="feast", x=-2.05, y=0.20),
        jug1=dict(kind="jug", hold="srv1.R", rz=-PI2, rx=0.0), jug2=dict(kind="jug", hold="srv2.R", rz=-PI2, s=0.0),
        cup0=dict(kind="goblet", hold="srv1.L", z=0.02), drip=dict(kind="fill", args=dict(r=0.017, mat="wine"), x=-0.10, y=-1.0, z=0.8, s=0.0, sz=1.6),
        **{f"jar{i}": dict(kind="jar", x=x, y=JY) for i, x in enumerate(JX)}, **{f"in{i}": dict(kind="fill", x=x, y=JY, z=0.10, s=0.0) for i, x in enumerate(JX)},
        pour1=dict(kind="pour", x=JX[1], y=JY + 0.02, z=0.86, sz=0.01, s=0.0), pour2=dict(kind="pour", x=JX[3], y=JY + 0.02, z=0.86, sz=0.01, s=0.0),
        cup=dict(kind="goblet", hold="srv1.R", z=0.02, s=0.0), cupin=dict(kind="fill", args=dict(r=0.053), hold="srv1.R", z=0.115, s=0.0), cupwine=dict(kind="fill", args=dict(r=0.053, mat="wine"), hold="boss.R", z=0.116, s=0.0),
        wr1=dict(kind="wreath", hold="bride.robe", x=0.0, y=0.03, z=1.13), wr2=dict(kind="wreath", hold="groom.robe", x=0.0, y=0.03, z=1.13),
    ),
    keys=[
        # the hook: the last jug, upside down over a cup: one drop
        ("0", "srv1", dict(armR=(-1.55, -0.10), armL=(-0.95, -0.42), head=(0.15, 0, 0.2)), 0.04), ("0.25", "jug1", dict(rx=2.15), 0.55),
        ("0.85", "drip", dict(s=1.0), 0.04), ("0.9", "drip", dict(z=0.50), 0.30), ("1.22", "drip", dict(s=0.0), 0.04),
        *shake_jug("1.25"), ("1.9", "srv1", dict(head=(0, 0, 0), sad=1.0), 0.3),
        # nobody has noticed yet
        ("m:middle-0.1", "srv1", dict(x=-1.62, y=-0.42, face=PI2 - 0.4), 0.04), ("m:middle-0.1", "cup0", dict(s=0.0), 0.04), ("m:middle-0.1", "jug1", dict(rx=0.0), 0.04), *dance("m:middle-0.1", ("girl", "boy"), 6), ("m:middle-0.1", "bride", dict(face=0.9), 0.5), ("m:middle", "groom", dict(face=-0.9), 0.5), ("m:middle", "g1", dict(arms="up"), 0.5), ("m:middle+0.3", "g3", dict(arms="up"), 0.5),
        # a disaster: both jugs are empty
        ("b1", "cup0", dict(s=0.0), 0.04), ("b1", "jug1", dict(rx=0.0), 0.04), ("b1", "jug2", dict(s=1.0), 0.04), ("b1", "srv2", dict(s=1.0, x=0.42, y=-0.52, face=-PI2 + 0.55, sad=0.8, armR=(-0.9, 0.0)), 0.04),
        ("b1", "srv1", dict(x=-0.34, y=-0.55, face=PI2 - 0.55, sad=0.8, armR=(-0.9, 0.0), armL="down"), 0.04),
        *shake("b1+0.5", "srv1"), *shake("b1+1.3", "srv2"), ("m:disaster", "srv1", dict(head=(0.3, 0, 0)), 0.4), ("m:disaster+0.2", "srv2", dict(head=(0.3, 0, 0)), 0.4),
        *everyone("m:village-0.3", ("srv1", "srv2", "jug1", "jug2"), s=0.0), *dance("m:village-0.3", ("girl", "boy"), 9), *everyone("m:embarrassed-0.5", ("srv1", "srv2", "jug1", "jug2"), s=1.0),
        ("m:embarrassed-0.5", "srv1", dict(face=0.5, head=(0, 0, 0.25), sad=1.0), 0.04), ("m:embarrassed-0.5", "srv2", dict(face=-0.5, head=(0, 0, -0.25), sad=1.0), 0.04),
        ("m:embarrassed", "srv2", dict(face="@srv1", head=(0.1, 0, 0)), 0.4), ("m:embarrassed+0.2", "srv1", dict(face="@srv2", head=(0.1, 0, 0)), 0.4),
        # Jesus is a guest; Mary comes and tells him
        ("b2", "mary", dict(x=-0.05, y=0.80, face=-PI2 + 0.35), 0.04), ("b2", "boy", dict(s=0.0), 0.04), ("m:guest-0.1", "jesus", dict(face=-0.55, joy=1.0), 0.5), ("m:guest+0.3", "d1", dict(face="@jesus"), 0.4), ("m:mary-1.7", "jesus", dict(face=0.1), 0.5),
        ("m:mary-1.5", "mary", dict(x=-1.12, y=0.80, face=-PI2 + 0.35), 1.5), ("m:mary-0.1", "jesus", dict(face="@mary"), 0.4),
        ("m:nomore-0.8", "mary", dict(sad=0.6, lean=0.16, armR=(-0.9, -0.1)), 0.4), ("m:nomore+0.2", "mary", dict(head=(0.0, 0, 0.3)), 0.3), ("m:nomore+0.6", "mary", dict(head=(0.0, 0, 0.0)), 0.3),
        ("m:nomore+0.9", "jesus", dict(joy=0.3, head=(0.1, 0, 0)), 0.5), ("m:nomore+2.0", "mary", dict(sad=0.0, joy=0.6, lean=0.0, armR="down"), 0.5),
        # "do whatever he tells you"
        ("b3", "mary", dict(x=-0.52, y=-0.42, face=PI2 - 0.45, joy=0.7, sad=0.0, head=(0, 0, 0)), 0.04), ("b3", "srv1", dict(x=0.28, y=-0.48, face=-PI2 + 0.45, sad=0.4, head=(0, 0, 0)), 0.04),
        ("b3", "srv2", dict(x=0.88, y=-0.32, face=-PI2 + 0.55, sad=0.4, head=(0, 0, 0)), 0.04), ("m:whatever-0.5", "mary", dict(armL=(-0.9, 0.35), head=(0, 0, 0.2)), 0.4), ("m:whatever+0.7", "srv1", dict(sad=0.0, head=(0.3, 0, 0)), 0.25), ("m:whatever+1.0", "srv1", dict(head=(0, 0, 0)), 0.25),
        # six stone jars, filled to the top
        ("b4", "jesus", dict(x=1.02, y=0.38, kneel=0.0, face=PI2 - 0.55, joy=0.5, head=(0, 0, 0)), 0.04), ("b4", "mary", dict(x=0.35, y=0.72, face=PI2 - 0.5, armL="down", head=(0, 0, 0)), 0.04), *everyone("b4", ("girl", "boy"), s=0.0),
        ("b4", "srv1", dict(x=JX[1] - 0.20, y=0.92, face=0.0, armR=(-0.9, 0.0), sad=0.0), 0.04), ("b4", "srv2", dict(x=JX[3] - 0.20, y=0.92, face=0.0, armR=(-0.9, 0.0), sad=0.0), 0.04), ("b4", "g2", dict(s=0.0), 0.04), ("b4", "g1", dict(s=0.0), 0.04),
        ("m:fill-0.3", "jesus", dict(armR=(-1.05, 0.15)), 0.4), ("m:fill+0.2", "srv1", dict(face=-0.8), 0.3), ("m:fill+0.2", "srv2", dict(face=-0.9), 0.3), ("m:fill+1.2", "srv1", dict(face=0.0), 0.3), ("m:fill+1.2", "srv2", dict(face=0.0), 0.3),
        ("m:fill+1.4", "srv1", dict(armR=(-1.47, 0.0)), 0.4), ("m:fill+1.4", "srv2", dict(armR=(-1.47, 0.0)), 0.4), ("m:fill+1.5", "jug1", dict(rz=0.0), 0.35), ("m:fill+1.5", "jug2", dict(rz=0.0), 0.35),
        ("m:did-0.55", "jug1", dict(rx=1.75), 0.4), ("m:did-0.45", "jug2", dict(rx=1.75), 0.4), *everyone("m:did-0.2", ("pour1", "pour2"), s=1.0), *[("m:did-0.2", n, dict(sz=0.60), 0.25) for n in ("pour1", "pour2")],
        *[("m:did", f"in{i}", dict(s=1.0), 0.04) for i in (1, 3)], *[("m:did", f"in{i}", dict(z=0.548), "m:top+0.6") for i in (1, 3)], *[(f"m:did", n, dict(sz=0.32), "m:top+0.6") for n in ("pour1", "pour2")],
        *everyone("m:top+0.7", ("pour1", "pour2"), s=0.0), ("m:top+0.6", "jug1", dict(rx=0.0), 0.35), ("m:top+0.6", "jug2", dict(rx=0.0), 0.35), *[("m:top+0.3", f"in{i}", dict(s=1.0, z=0.548), 0.04) for i in (0, 2, 4, 5)],
        # a cup of it for the man in charge
        *everyone("b5", ("jug1", "jug2", "pour1", "pour2"), s=0.0), ("b5", "cup", dict(s=1.0), 0.04), ("b5", "cupin", dict(s=1.0), 0.04), ("b5", "srv1", dict(x=1.75, y=-0.30, face=-PI2, armR=(-1.0, -0.05)), 0.04), ("b5+0.05", "srv1", dict(x=0.86, y=-0.22), 1.9),
        ("b5", "boss", dict(x=0.05, y=-0.12, face=0.25, joy=0.4), 0.04), ("b5+1.1", "boss", dict(face=PI2 - 0.35), 0.4), ("b5", "srv2", dict(x=2.0, y=0.92, armR="down"), 0.04), ("b5", "jesus", dict(armR="down"), 0.04), *everyone("b5", ("g1", "g2"), s=1.0),
        ("b5+2.0", "boss", dict(armR=(-0.95, -0.10)), 0.4), ("b5+2.45", "cup", dict(hold="boss.R"), 0.0), ("b5+2.45", "cupin", dict(hold="boss.R"), 0.0), ("b5+2.5", "srv1", dict(armR="down"), 0.4),
        # one sip... he stops
        ("b6", "boss", dict(face=0.35, armR=(-1.0, -0.15)), 0.04), ("b6+0.1", "boss", dict(armR=(-2.05, -0.42), head=(-0.12, 0, 0)), 0.35), ("m:stopped-0.05", "boss", dict(armR=(-1.05, -0.12), head=(0, 0, 0), joy=0.0), 0.3), ("m:stopped+0.4", "boss", dict(head=(0.32, 0, 0.15)), 0.4),
        ("m:water+0.45", "cupwine", dict(s=1.0), 0.35), ("m:water+0.75", "cupin", dict(s=0.0), 0.04), ("m:waswine+0.1", "boss", dict(joy=1.0, head=(-0.25, 0, 0), armL="up"), 0.35),
        # the best for last
        ("b7", "boss", dict(armL="down", head=(0, 0, 0), face="@groom", armR=(-1.0, -0.05)), 0.04), ("b7", "srv1", dict(x=1.42, y=-0.10, face=-PI2 + 0.3), 0.04), ("b7", "groom", dict(x=-0.42, y=0.55, face=PI2 - 0.5), 0.04), ("b7+0.05", "groom", dict(x=-0.62, y=-0.08), 0.95), ("b7", "bride", dict(x=-0.42, y=1.05, face=0.4), 0.04),
        ("m:first-1.4", "boss", dict(armL=(-0.8, 0.45)), 0.4), ("m:first+0.4", "boss", dict(armL="down"), 0.4), ("m:last-1.1", "boss", dict(armR=(-2.35, 0.25), joy=1.0), 0.4), ("m:last-0.5", "groom", dict(joy=1.0, armR=(-2.3, 0.5)), 0.4), ("m:last-0.2", "bride", dict(joy=1.0, arms="up"), 0.4),
        # only the servants knew
        ("b8", "srv1", dict(x=1.42, y=-0.32, face=PI2 - 0.5, joy=0.7), 0.04), ("b8", "srv2", dict(x=2.10, y=-0.28, face=-PI2 + 0.5, joy=0.7), 0.04), ("m:where-0.3", "srv1", dict(face=-PI2 + 0.5), 0.4), ("m:where-0.1", "srv2", dict(face=-PI2 + 0.3), 0.4),
        # the first miracle
        ("b9", "jesus", dict(x=-0.40, y=-0.30, face=0.3, joy=1.0), 0.04), ("b9", "mary", dict(x=0.36, y=-0.26, face=-0.35, joy=0.8), 0.04), *everyone("b9", ("boss", "cup", "cupwine", "srv1"), s=0.0), ("b9", "groom", dict(x=0.33, y=1.55, face=-0.35), 0.04), ("b9", "bride", dict(x=-0.33, y=1.55, face=0.35), 0.04), ("b9", "srv2", dict(s=0.0), 0.04),
        *everyone("b9", ("girl", "boy"), s=1.0), *dance("b9+0.05", ("girl", "boy"), 24), ("m:small-0.2", "mary", dict(face=-0.85), 0.4), ("m:told-0.3", "jesus", dict(face=0.85), 0.4), ("m:told+0.2", "mary", dict(armR=(-0.9, 0.0)), 0.4),
        ("b10", "pip", dict(s=0.62), 0.04), ("b10+0.5", "pip", dict(look=1.0, face=-0.2), 0.8),
    ],
    shots=[
        ("m:middle-0.1", (0.02, -0.62, 0.80), -90, 3, 2.7, 48, 0.06),
        ("b1", (0.0, 1.1, 0.95), -90, 8, 6.0, 44, 0.06),
        ("m:village-0.3", (0.04, -0.5, 0.78), -90, 5, 3.4, 47, 0.05),
        ("m:embarrassed-0.5", (0.15, 1.2, 0.90), -86, 9, 5.2, 45, 0.05),
        ("b2", (0.04, -0.5, 0.86), -90, 3, 2.7, 48, 0.05),
        ("m:mary-0.35", (-1.95, 0.6, 0.62), -90, 10, 4.7, 45, 0.05),
        ("b3", (-1.42, 0.8, 0.72), -86, 5, 3.3, 47, 0.05),
        ("b4", (0.20, -0.42, 0.78), -90, 4, 3.9, 47, 0.05),
        ("m:fill-0.3", [("b4", (1.75, JY, 0.48)), ("b4+0.3", (1.75, JY, 0.48)), ("m:fill-0.3", (2.75, JY, 0.48))], -90, 11, 3.9, 45, 0.02),
        ("m:did-0.4", (1.72, 0.55, 0.70), -88, 8, 4.4, 45, 0.04),
        ("b5", (JX[1] + 0.10, JY, 0.62), -84, 30, 2.5, 46, 0.06),
        ("b6", (0.50, -0.15, 0.76), -90, 5, 3.8, 47, 0.05),
        ("m:water-0.2", "@boss", -88, 4, 2.4, 48, 0.05),
        ("m:waswine+0.05", "@cup", -86, 38, 1.35, 50, 0.10),
        ("b7", "@boss", -88, 3, 3.0, 48, 0.05),
        ("b8", (-0.30, 0.0, 0.84), -90, 5, 4.0, 47, 0.05),
        ("b9", (1.76, -0.3, 0.82), -92, 4, 3.2, 47, 0.05),
        ("m:small-0.3", (-0.02, -0.25, 0.88), -90, 4, 3.2, 47, 0.05),
        ("m:told-0.4", (0.0, 1.0, 0.95), -90, 9, 6.2, 44, 0.05),
        ("b10", (-0.02, -0.25, 0.88), -90, 4, 3.0, 47, 0.05),
        (None, "@pip", -92, 6, 2.5, 60, 0.12),
    ],
    sfx=[("m:water+0.45", "sparkle.wav", 0.12), ("m:last-0.4", "ding.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)
