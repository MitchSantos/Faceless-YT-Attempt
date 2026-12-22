"""Little Lamb Stories EP26: the boy who heard his name (1 Samuel 3:1-10). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi
MX, MY = -0.95, 0.30          # the middle of his mat (his head is to the left, his feet to the right)
FEET = (MX + 0.40, MY)
ELI = (1.52, 0.98)            # the old man's bed
SAT = (-0.55, 0.22)


def asleep(t, eyes=1.0):
    """He lies on his mat, under the blanket."""
    return [(t, "samuel", dict(x=FEET[0], y=FEET[1], z=0.055, face=PI2, lie=1.0, kneel=0.0, eyes=eyes, sad=0.0, joy=0.0, head=(0, 0, 0), lean=0.0, arms=(-0.05, -0.02)), 0.04),
            (t, "cover", dict(vis=1.0), 0.04), (t, "thrown", dict(vis=0.0), 0.04)]


def wake(t, up=0.55):
    """A light on his face, his eyes open; then he is up and out of bed."""
    return [(t, "samuel", dict(eyes=0.0), 0.12), (f"{t}+{up:.2f}", "cover", dict(vis=0.0), 0.04), (f"{t}+{up:.2f}", "thrown", dict(vis=1.0), 0.04), (f"{t}+{up:.2f}", "samuel", dict(lie=0.0, x=FEET[0] + 0.10), 0.34), (f"{t}+{up + 0.34:.2f}", "samuel", dict(x=FEET[0] + 0.16, z=0.0), 0.16)]


def call(t, k=1.0, d=1.5):
    """The light behind the veil grows, and the seven lamps with it. Nobody is seen."""
    return [(f"{t}-0.15", "light", dict(s=1.0, lit=k), 0.45), (f"{t}+{d:.2f}", "light", dict(s=0.02, lit=0.0), 0.8), (f"{t}-0.15", "lamp", dict(lit=1.7), 0.4), (f"{t}+{d:.2f}", "lamp", dict(lit=1.0), 0.8)]


def run(t, d, x=0.80, y=0.22):
    return [(t, "samuel", dict(x=x, y=y, armR=(-0.9, 0.2), armL=(-0.9, 0.2)), d)]


def eli_bed(t):
    return [(t, "eli", dict(x=ELI[0] - 0.60, y=ELI[1], z=0.245, face=-PI2, lie=1.0, kneel=0.0, eyes=1.0, arms="down", head=(0, 0, 0), lean=0.0), 0.04), (t, "ecover", dict(vis=1.0), 0.04), (t, "ethrown", dict(vis=0.0), 0.04)]


def eli_sits(t, **ch):
    return [(t, "eli", dict(dict(x=ELI[0] - 0.02, y=ELI[1] - 0.10, z=0.215, face=-0.55, lie=0.0, kneel=1.0, eyes=0.45, arms="down", head=(0.05, 0, 0), lean=0.0), **ch), 0.04), (t, "ecover", dict(vis=0.0), 0.04), (t, "ethrown", dict(vis=1.0), 0.04)]


def by_eli(t, **ch):
    """Standing at the old man's bedside."""
    return [(t, "samuel", dict(dict(x=0.84, y=0.36, z=0.0, face=PI2 + 0.12, lie=0.0, kneel=0.0, eyes=0.0, arms="down", head=(-0.12, 0, 0), lean=0.0, sad=0.0, joy=0.0), **ch), 0.04), (t, "cover", dict(vis=0.0), 0.04), (t, "thrown", dict(vis=1.0), 0.04)]


def shake(t, who, n=4, w=0.3):
    return [(f"{t}+{0.26 * i:.2f}", who, dict(head=(0.05, 0, w if i % 2 else -w) if i < n - 1 else (0.05, 0, 0)), 0.26) for i in range(n)]


EP = dict(
    slug="samuel", title="WHO CALLED MY NAME?", ref="1 Samuel 3",
    verse=["\u201cSpeak; for thy", "servant heareth.\u201d"],
    verse_ref="1 SAMUEL 3:10 (KJV)",
    vo=dict(
        text=("Someone called his name in the middle of the night. But nobody was there.\n"
              "Samuel was just a boy. He lived in the house of God, with an old priest named Eli, and he slept near the lamp.\n"
              "One night he heard it. \"Samuel!\" He jumped up and ran to Eli. \"Here I am. You called me!\"\n"
              "\"I didn't call you,\" said Eli. \"Go back to bed.\"\n"
              "Then it came again. \"Samuel!\" And again he ran. \"I didn't call, my son. Lie down.\"\n"
              "But the third time... old Eli, who could barely see, finally understood. It was God.\n"
              "\"Go and lie down,\" he told him. \"And if he calls you, say this. Speak, Lord. Your servant is listening.\"\n"
              "So Samuel lay down in the dark... and he waited. \"Samuel. Samuel.\"\n"
              "And this time, he didn't run. He said, \"Speak. Your servant is listening.\"\n"
              "There were priests in that house. But that night, God called a child.\n"
              "Tonight, when everything gets quiet... would you hear him?"),
        beats=["Someone", "Samuel was", "One night", "\"I didn't call you", "Then it came", "But the third", "\"Go and lie", "So Samuel", "And this time", "There were", "Tonight"],
        marks={"nobody": "nobody was", "boy": "a boy", "house": "house of God", "eli": "named Eli", "lamp": "near the lamp", "call1": "Samuel!\" He", "ran1": "ran to Eli", "here": "Here I am", "bed": "back to bed", "call2": "Samuel!\" And", "ran2": "again he ran", "didnt2": "didn't call, my", "lie2": "Lie down.\"", "third": "third time", "old": "old Eli", "see": "barely see", "under": "finally understood", "god": "It was God", "calls": "if he calls", "speak1": "Speak, Lord", "listen1": "listening.\"\nSo", "dark": "in the dark", "waited": "he waited", "call3": "Samuel. Samuel", "run": "didn't run", "speak2": "Speak. Your", "listen2": "listening.\"\nThere", "priests": "priests", "child": "a child", "quiet": "gets quiet", "hear": "hear him"},
        ),
    music=dict(sad="b5", resolve="m:god"),
    endcard_at="b10-0.2",
    mood=[("0", "night", 0.04)],
    clip_ok=[("samuel", "*"), ("eli", "*"), ("pallet", "*")],
    push=False,
    set=dict(road=False, hills=6, stones=4, trees=[(-3.3, 2.7, 1.1), (3.2, 2.6, 1.0)], sun=(1.45, 4.3, 3.75), clouds=[(-2.4, 4.0, 4.6, 0.8)], clear=[(-2.9, 2.8, -1.4, 2.4)],
             decor=[("shiloh", dict()), ("stars", dict(at=(0, 4.05, 0), count=30, x=3.0, z0=2.4, z1=5.6))]),
    cast=dict(
        samuel=dict(preset="boy", robe=(0.94, 0.92, 0.86), sash=(0.24, 0.36, 0.66), x=FEET[0], y=FEET[1], z=0.055, face=PI2, lie=1.0, eyes=1.0, s=1.04, arms=(-0.05, -0.02)),
        eli=dict(preset="elder", robe=(0.70, 0.56, 0.40), x=ELI[0] - 0.60, y=ELI[1], z=0.245, face=-PI2, lie=1.0, eyes=1.0),
        pip=dict(kind="pip", x=-1.95, y=0.05, face=0.7, s=0.0),
    ),
    props=dict(
        lamp=dict(kind="lampstand", x=-1.98, y=0.86), light=dict(kind="glow", x=-1.10, y=1.18, z=0.98, s=0.02, args=dict(power=46.0, r=0.42, count=60, size=0.30)),
        pallet=dict(kind="pallet", x=MX, y=MY), cover=dict(kind="blanket", x=MX + 0.17, y=MY, z=0.060, args=dict(L=0.72, w=0.345, h=0.41)), thrown=dict(kind="blanket", x=MX + 0.42, y=MY + 0.10, z=0.060, rz=0.3, vis=0.0, args=dict(L=0.55, w=0.24, flat=True)),
        ebed=dict(kind="lowbed", x=ELI[0], y=ELI[1]), ecover=dict(kind="blanket", x=ELI[0] - 0.24, y=ELI[1], z=0.262, rz=PI, args=dict(L=0.96, w=0.32, h=0.50, col=(0.55, 0.30, 0.22))), ethrown=dict(kind="blanket", x=ELI[0] - 0.42, y=ELI[1] + 0.05, z=0.262, vis=0.0, args=dict(L=0.55, w=0.26, flat=True, col=(0.55, 0.30, 0.22))),
        epil=dict(kind="pillow", x=ELI[0] + 0.52, y=ELI[1], z=0.262),
        stool=dict(kind="stool", x=2.02, y=0.36), elamp=dict(kind="oillamp", x=2.02, y=0.36, z=0.285, s=1.3), efl=dict(kind="flame", x=2.02, y=0.245, z=0.315, s=1.3, args=dict(power=7.0)),
    ),
    keys=[
        # the hook: a voice, and nobody there
        ("0", "samuel", dict(eyes=1.0), 0.04), *call("0.55", 1.0, 1.2), *wake("0.75", 0.75), ("2.5", "samuel", dict(face=0.25), 0.4), ("3.0", "samuel", dict(head=(0, 0, 0.7)), 0.4), ("3.7", "samuel", dict(head=(0, 0, -0.75)), 0.55), ("4.5", "samuel", dict(head=(-0.1, 0, 0)), 0.35),
        # who he is
        ("b1", "samuel", dict(x=-1.52, y=0.52, z=0.0, face=PI - 0.75, lie=0.0, eyes=0.0, head=(-0.15, 0, 0), armR=(-1.9, 0.1)), 0.04), ("b1", "cover", dict(vis=0.0), 0.04), ("b1", "thrown", dict(vis=1.0), 0.04), *[(f"b1+{0.4 + 0.45 * i:.2f}", "samuel", dict(armR=(-2.1 if i % 2 else -1.7, 0.1)), 0.4) for i in range(8)], ("m:house", "samuel", dict(armR="down", face=0.5), 0.6),
        *eli_sits("m:eli-0.75", eyes=0.45, face=-0.25), ("m:eli+0.2", "eli", dict(armR=(-1.3, 0.3), head=(0.1, 0, 0.12)), 0.6), ("m:eli+1.0", "eli", dict(armR="down"), 0.5),
        *asleep("m:lamp-0.75", 0.0), *eli_bed("m:lamp-0.75"), ("m:lamp+0.2", "samuel", dict(eyes=1.0), 0.6),
        # the first call
        *call("m:call1"), *wake("m:call1+0.15", 0.75), *run("m:ran1-0.75", 1.35), *eli_sits("m:here-0.32"), *by_eli("m:here-0.32"), ("m:here-0.1", "samuel", dict(armR=(-1.5, 0.35), z=0.05, joy=0.8), 0.22), ("m:here+0.15", "samuel", dict(z=0.0), 0.2), ("m:here+1.0", "samuel", dict(armR=(-1.25, 0.1)), 0.3),
        ("b3-0.1", "samuel", dict(armR="down", joy=0.0), 0.4), *shake("b3+0.1", "eli", 5), ("m:bed-0.5", "eli", dict(armR=(-1.35, 0.75), head=(0, 0, 0.25)), 0.4), ("m:bed+0.35", "samuel", dict(face=-PI2, head=(0.1, 0, 0)), 0.4), ("m:bed+0.75", "samuel", dict(x=0.10, y=0.24), 1.3),
        # and again
        *asleep("b4-0.25"), *eli_bed("b4-0.25"), *call("m:call2"), *wake("m:call2+0.10", 0.45), *run("m:ran2-0.62", 1.15), *eli_sits("m:didnt2-0.62"), *by_eli("m:didnt2-0.62", joy=0.3), *shake("m:didnt2-0.4", "eli", 5), ("m:lie2-0.3", "eli", dict(armR=(-1.2, 0.6), head=(0.1, 0, 0.2)), 0.4), ("m:lie2+0.2", "samuel", dict(head=(0.30, 0, 0), sad=0.35), 0.4), ("m:lie2+0.65", "samuel", dict(face=-PI2), 0.35),
        # the third time
        *asleep("b5-0.25"), *eli_bed("b5-0.25"), *call("m:third-0.05"), *wake("m:third+0.05", 0.30), *run("m:third+0.62", 1.0), *eli_sits("m:old-0.12", eyes=0.62, head=(0.2, 0, 0.1)), *by_eli("m:old-0.12"), ("m:see-0.2", "eli", dict(armR=(-1.55, 0.05), head=(0.12, 0, 0.0)), 0.6), ("m:see+0.7", "eli", dict(armR="down"), 0.4),
        ("m:under-0.1", "eli", dict(eyes=0.0, head=(-0.18, 0, 0.0)), 0.35), ("m:under+0.5", "eli", dict(head=(-0.12, 0, -0.75)), 0.8), *call("m:god-0.3", 1.25, 3.6), ("m:god-0.2", "samuel", dict(face=-PI2 + 0.45, head=(-0.1, 0, 0)), 0.5),
        # what to say
        *eli_sits("b6-0.12", eyes=0.0, face=-0.75, head=(0.18, 0, 0)), *by_eli("b6-0.12", head=(-0.25, 0, 0)), ("b6+0.2", "eli", dict(armR=(-1.25, 0.05), lean=0.10), 0.5), ("m:calls-0.2", "eli", dict(armR=(-1.95, 0.35), joy=0.6), 0.5), ("m:speak1+0.5", "eli", dict(arms="pray", head=(-0.12, 0, 0)), 0.6), ("m:listen1-0.2", "samuel", dict(head=(0.15, 0, 0), joy=0.6), 0.25), ("m:listen1+0.1", "samuel", dict(head=(-0.2, 0, 0)), 0.25),
        # he waits in the dark
        *asleep("b7", 0.0), *eli_sits("b7", eyes=0.0, face=-0.75, arms="pray"), ("b7", "lamp", dict(lit=0.45), 0.04), ("m:dark+0.3", "samuel", dict(head=(0, 0, 0.35)), 0.5), ("m:waited-0.2", "samuel", dict(head=(0, 0, -0.3)), 0.7), ("m:waited+0.8", "samuel", dict(head=(0, 0, 0)), 0.4),
        *call("m:call3", 1.35, 16.0), ("m:call3+0.5", "samuel", dict(joy=0.6), 0.4),
        # and this time he does not run
        ("b8", "cover", dict(vis=0.0), 0.04), ("b8", "thrown", dict(vis=1.0), 0.04), ("b8", "samuel", dict(x=-0.93, y=MY - 0.02, z=0.055, face=PI - 0.55, lie=0.0, kneel=1.0, eyes=0.0, head=(-0.1, 0, 0), joy=0.5), 0.04), ("m:run+0.2", "samuel", dict(arms="pray"), 0.6), ("m:speak2-0.3", "samuel", dict(face=0.55, head=(-0.30, 0, 0), arms="open", joy=1.0), 0.6), ("m:speak2+1.6", "samuel", dict(arms="pray", head=(0.1, 0, 0)), 0.7),
        ("m:child-0.6", "samuel", dict(head=(-0.28, 0, 0), arms="open"), 0.7),
        # and you?
        *asleep("b10-0.1", 1.0), *eli_bed("b10-0.1"), ("b10-0.1", "light", dict(s=0.02, lit=0.0), 0.04), ("b10-0.1", "lamp", dict(lit=1.0), 0.04), ("b10-0.1", "pip", dict(s=0.60, x=-0.70, y=-0.30, face=-0.55), 0.04), ("b10+0.6", "pip", dict(look=1.0, face=-0.12), 0.8), ("m:hear", "light", dict(s=1.0, lit=0.8), 1.2), ("m:hear", "lamp", dict(lit=1.5), 1.0),
    ],
    shots=[
        ("1.40", (-1.02, 0.30, 0.34), -90, 22, 2.6, 46, 0.08),
        ("b1", (-1.05, 0.55, 0.60), -90, 9, 4.5, 45, 0.05),
        ("m:house-0.1", (-1.42, 0.60, 0.62), -90, 6, 3.4, 46, 0.06),
        ("m:eli-0.75", (-0.05, 0.9, 0.95), -90, 11, 8.9, 45, 0.05),
        ("m:lamp-0.75", (1.52, 0.8, 0.72), -90, 6, 3.4, 46, 0.06),
        ("b2", (-1.35, 0.45, 0.52), -90, 9, 3.9, 45, 0.05),
        ("m:ran1-0.75", (-1.00, 0.35, 0.44), -90, 14, 3.0, 46, 0.08),
        ("m:here-0.32", [("m:ran1-0.75", (-0.85, 0.35, 0.55)), ("m:ran1+0.65", (0.95, 0.45, 0.55))], -90, 7, 4.0, 45, 0.02),
        ("m:bed+0.30", (1.24, 0.6, 0.62), -90, 6, 3.3, 47, 0.06),
        ("b4-0.25", (0.75, 0.5, 0.60), -90, 7, 4.3, 45, 0.04),
        ("m:ran2-0.62", (-1.00, 0.35, 0.44), -90, 14, 3.0, 46, 0.08),
        ("m:didnt2-0.62", [("m:ran2-0.62", (-0.85, 0.35, 0.55)), ("m:ran2+0.55", (0.95, 0.45, 0.55))], -90, 7, 4.0, 45, 0.02),
        ("b5-0.25", (1.24, 0.6, 0.62), -90, 6, 3.3, 47, 0.06),
        ("m:old-0.12", [("m:third+0.55", (-0.90, 0.35, 0.52)), ("m:third+1.6", (0.95, 0.45, 0.55))], -90, 8, 3.9, 45, 0.02),
        ("m:under-0.25", (1.45, 0.75, 0.74), -90, 5, 2.7, 48, 0.08),
        ("m:god-0.45", (1.42, 0.75, 0.80), -90, 3, 2.4, 49, 0.08),
        ("b6-0.12", (-0.05, 0.9, 0.95), -90, 11, 8.9, 45, 0.08),
        ("m:speak1-0.3", (1.24, 0.6, 0.64), -90, 6, 3.2, 47, 0.06),
        ("b7", (1.24, 0.6, 0.66), -90, 4, 2.7, 48, 0.08),
        ("m:call3-0.35", (-1.10, 0.32, 0.36), -90, 20, 2.5, 47, 0.10),
        ("b8", (-1.10, 0.75, 0.68), -90, 9, 4.4, 45, 0.10),
        ("m:speak2-0.5", (-0.98, 0.45, 0.52), -90, 7, 3.2, 47, 0.06),
        ("b9", (-0.97, 0.3, 0.52), -90, 3, 2.3, 49, 0.08),
        ("m:child-0.75", (-0.05, 0.9, 0.95), -90, 11, 8.9, 45, 0.08),
        ("b10-0.1", (-1.02, 0.6, 0.62), -90, 7, 3.6, 46, 0.12),
        (None, (-1.10, 0.1, 0.72), -90, 9, 3.7, 46, 0.10),
    ],
    sfx=[("0.45", "sparkle.wav", 0.10), ("m:call1-0.15", "sparkle.wav", 0.10), ("m:call2-0.15", "sparkle.wav", 0.10), ("m:third-0.15", "sparkle.wav", 0.10), ("m:god-0.3", "sparkle.wav", 0.12), ("m:call3-0.15", "sparkle.wav", 0.12), ("m:here-0.25", "boing.wav", 0.04), ("m:child", "ding.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)
