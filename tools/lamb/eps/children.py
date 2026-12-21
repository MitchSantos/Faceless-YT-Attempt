"""Little Lamb Stories EP15: Let the Little Children Come to Me (Mark 10:13-16)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
JESUS = (0.6, 0.75)
# where each family member waits once the disciples stop them, and where each child ends up by Jesus
WAIT = {"mom1": (-0.65, 0.4), "girl": (-0.3, 0.15), "mom2": (-0.75, 0.9), "boy": (-0.4, 0.62),
        "dad": (-0.95, 0.2), "kid3": (-0.55, -0.05)}
BY_JESUS = {"girl": (0.27, 0.66), "boy": (0.93, 0.68), "kid3": (0.0, 0.85)}
KIDS = ("girl", "boy", "kid3")
GROWN = ("mom1", "mom2", "dad")


EP = dict(
    slug="children", title="LET THE CHILDREN COME", ref="Mark 10",
    verse=["\u201cSuffer the little children", "to come unto me,", "and forbid them not:",
           "for of such is the kingdom of God.\u201d"],
    verse_ref="MARK 10:14 (KJV)",
    vo=dict(
        text=("Some grown-ups tried to send the kids away... and Jesus was not happy about it.\n"
              "One day, moms and dads brought their little children to Jesus, so he could bless them.\n"
              "But the disciples stopped them. \"Go away! The teacher is too busy for children.\"\n"
              "When Jesus saw this, he was upset. He said, \"Let the little children come to me! Don't stop them.\"\n"
              "\"The kingdom of God belongs to people like these.\"\n"
              "So the children ran to Jesus. He knelt down, and hugged them.\n"
              "He put his hands on them, and blessed them, one by one.\n"
              "Jesus is never too busy for you. You can come to him anytime.\n"
              "What would you like to tell Jesus today?"),
        beats=["Some grown-ups", "One day", "But the disciples", "When Jesus", "The kingdom", "So the children",
               "He put", "Jesus is never", "What would"],
        marks={"happy": "happy about it.", "brought": "brought", "bless": "bless them.", "stopped": "stopped them",
               "away": "Go away", "busy": "busy for", "saw": "saw this", "upset": "upset.", "letcome": "Let the",
               "stop": "Don't stop", "kingdom": "kingdom", "like": "like these", "ran": "ran", "knelt": "knelt",
               "hugged": "hugged", "hands": "hands", "blessed": "blessed them,", "onebyone": "one by one",
               "never": "never too busy", "anytime": "anytime"}),
    music=dict(sad="b2", resolve="b5"),
    endcard_at="w:What-0.2",
    set=dict(road=(-0.2, 0.45), hills=10, stones=8, sun=(-1.6, 4.4, 2.4),
             trees=[(-3.6, 2.3, 0.9), (-1.9, 2.8, 0.85), (2.4, 2.7, 0.9), (3.6, 2.0, 0.85)],
             decor=[("rocks", dict(at=(3.3, -0.9), r=0.4, count=4)), ("bush", dict(at=(-3.2, -1.0), thorns=False, r=0.35))]),
    cast=dict(
        # the hook: the children already stopped, the disciples shooing them, Jesus behind not pleased
        jesus=dict(preset="jesus", x=JESUS[0], y=JESUS[1], face=-PI2 + 0.5, sad=0.6),
        d1=dict(preset="man4", x=0.05, y=0.3, face=-PI2 + 0.3, armR="point", lean=0.1),
        d2=dict(preset="man1", x=0.2, y=0.95, face=-PI2 + 0.2, arms="open"),
        mom1=dict(preset="woman2", x=WAIT["mom1"][0], y=WAIT["mom1"][1], face=PI2 - 0.3, sad=0.5),
        girl=dict(preset="girl", x=WAIT["girl"][0], y=WAIT["girl"][1], face=PI2 - 0.3, sad=0.8),
        mom2=dict(preset="woman3", x=WAIT["mom2"][0], y=WAIT["mom2"][1], face=PI2 - 0.2, sad=0.5),
        boy=dict(preset="boy", x=WAIT["boy"][0], y=WAIT["boy"][1], face=PI2 - 0.2, sad=0.8),
        dad=dict(preset="man2", x=WAIT["dad"][0], y=WAIT["dad"][1], face=PI2 - 0.3, sad=0.4),
        kid3=dict(preset="boy", robe=(0.36, 0.50, 0.42), hair=(0.30, 0.18, 0.08), x=WAIT["kid3"][0],
                  y=WAIT["kid3"][1], face=PI2 - 0.4, sad=0.8),
        pip=dict(kind="pip", x=1.9, y=-1.65, face=-0.3),
    ),
    props=dict(),
    keys=[
        # (cut) one day: the families walk in, happy, while Jesus talks with his friends
        ("b1", "jesus", dict(sad=0.0, joy=0.5, face="@d2"), 0.05),
        ("b1", "d1", dict(x=0.2, y=0.45, face=PI2 - 0.6, armR="down", lean=0.0), 0.05),
        ("b1", "d2", dict(x=0.35, y=1.05, face=PI2 - 0.9, arms="down"), 0.05),
        *[("b1", n, dict(x=WAIT[n][0] - 1.6, y=WAIT[n][1], sad=0.0, joy=0.8), 0.05) for n in WAIT],
        *[("b1+0.3", n, dict(x=WAIT[n][0] + 0.05, y=WAIT[n][1]), "m:bless+0.2") for n in WAIT],
        # the disciples stop them
        ("b2-0.4", "d1", dict(x=0.05, y=0.3, face=-PI2 + 0.3), 0.6),
        ("b2-0.3", "d2", dict(x=0.2, y=0.95, face=-PI2 + 0.2), 0.6),
        ("m:away-0.3", "d1", dict(armR="point", lean=0.1), 0.3),
        ("m:away-0.2", "d2", dict(arms="open"), 0.3),
        *[("m:away", n, dict(x=WAIT[n][0], y=WAIT[n][1]), 0.6) for n in WAIT],
        *[(f"m:busy-{0.1 * i:.1f}", n, dict(joy=0.0, sad=0.8 if n in KIDS else 0.5), 0.5)
          for i, n in enumerate(WAIT)],
        ("m:busy", "girl", dict(head=(0.25, 0, 0)), 0.5),
        # Jesus sees it, and is upset
        ("m:saw-0.3", "jesus", dict(face="@d1", joy=0.0), 0.5),
        ("m:upset-0.3", "jesus", dict(sad=0.6, lean=0.1), 0.4),
        ("m:letcome-0.2", "jesus", dict(face=-PI2 + 0.4, sad=0.0, joy=0.6, arms="open", lean=0.0), 0.4),
        ("m:letcome", "girl", dict(head=(0, 0, 0), sad=0.2), 0.5),
        ("m:stop-0.2", "d1", dict(x=0.1, y=1.45, face="@jesus", armR="down", lean=0.0, sad=0.3), 0.9),
        ("m:stop", "d2", dict(x=0.4, y=1.55, face="@jesus", arms="down", sad=0.3), 0.9),
        ("m:kingdom", "jesus", dict(arms="down"), 0.5),
        ("m:like-0.4", "jesus", dict(armL="open"), 0.4),
        # the children run to him; he kneels and hugs them
        ("m:ran-0.4", "jesus", dict(armL="down", face=0.0), 0.5),
        *[(f"m:ran-{0.3 - 0.15 * i:.2f}", k, dict(x=BY_JESUS[k][0], y=BY_JESUS[k][1], face=PI2 - 0.3,
                                                     joy=1.0, sad=0.0), 1.4) for i, k in enumerate(KIDS)],
        *[(f"m:ran+{1.3 + 0.1 * i:.1f}", k, dict(face=f), 0.3) for i, (k, f) in enumerate(zip(KIDS, (PI2 - 0.75, -PI2 + 0.75, 0.5)))],
        ("m:knelt-0.2", "jesus", dict(kneel=0.8, joy=1.0), 0.6),
        ("m:hugged-0.3", "jesus", dict(arms="hug"), 0.4),
        *[(f"m:ran+{0.6 + 0.2 * i:.1f}", n, dict(x=WAIT[n][0] + 0.45, joy=0.8, sad=0.0), 1.6)
          for i, n in enumerate(GROWN)],
        # he blesses them one by one
        ("m:hands-0.3", "jesus", dict(arms="down", armR="reach", face=-0.6), 0.5),
        ("m:blessed", "girl", dict(eyes=1.0, head=(0.2, 0, 0)), 0.3),
        ("m:onebyone-0.4", "jesus", dict(armR="down", armL="reach", face=0.6), 0.5),
        ("m:onebyone-0.3", "girl", dict(eyes=0.0, head=(0, 0, 0)), 0.3),
        ("m:onebyone", "boy", dict(eyes=1.0, head=(0.2, 0, 0)), 0.3),
        ("b7-0.4", "boy", dict(eyes=0.0, head=(0, 0, 0)), 0.3),
        ("b7-0.3", "jesus", dict(armL="down", face=0.0), 0.5),
        ("m:anytime-0.4", "jesus", dict(arms="open"), 0.5),
        ("b8", "jesus", dict(arms="down"), 0.5),
        ("b8+0.5", "pip", dict(look=1.0, face=-0.5), 0.8),
    ],
    shots=[
        ("b1", (-0.15, 0.55, 0.45), -90, 18, 4.4, 38, 0.05),
        ("b2", "@mom1|girl", -84, 12, 3.2, 42, 0.04),
        ("m:busy+0.4", "@d1", -125, 6, 2.2, 52, 0.06),
        ("b3", "@girl|mom1", -68, 6, 2.2, 52, 0.05),
        ("m:letcome-0.3", "@jesus", -112, 6, 2.2, 52, 0.06),
        ("b5", "@jesus", -105, 6, 2.4, 50, 0.05),
        ("m:hands-0.4", (JESUS[0] - 0.1, JESUS[1], 0.4), -90, 16, 2.8, 44, 0.05),
        ("b7", (JESUS[0] - 0.15, JESUS[1], 0.42), -90, 12, 2.2, 50, 0.05),
        ("end-5.2", (0.0, 0.7, 0.45), -90, 16, 4.3, 38, 0.04),
        (None, "@pip", -95, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:busy-0.2", "b3", "d1", "\u201cTOO BUSY\u201d"), ("m:letcome+0.3", "b4", "jesus", "LET THEM COME")],
    sfx=[("m:hugged", "sparkle.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)
