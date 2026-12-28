"""Little Lamb Stories EP162: Job and the questions out of the storm (Job 38, 42:5). Family-friendly and gentle; God only as storm, light and voice."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(land=("rkA", "rkB"), farm=("hsA", "ol"), sky=(), out=())
WHO = ("job", "f1", "f2", "f3", "pip")
QS = tuple(f"q{i}" for i in range(12))
THINGS = QS + ("oxA", "flk", "cam", "wy1", "wy2", "wy3", "moonA", "strs", "lgt", "scA", "scB", "scC", "wnd", "swr", "swA", "swB", "swC", "glb", "st1", "st2", "st3", "n1", "n2", "sunb", "mnd", "shf", "crg", "rvn", "beamL", "gl")
place = places(SETS, WHO, THINGS)
SPOT = ((0.0, 1.62), (-0.62, 1.50), (0.62, 1.52), (-0.85, 1.95), (0.30, 2.02), (-0.30, 2.08), (0.88, 1.98), (-0.60, 2.45), (0.05, 2.50), (0.62, 2.42), (-0.95, 1.10), (0.95, 1.08))


def land(t):
    return thing(t, "rkA", -1.40, 2.1, 0.4, 1.2) + thing(t, "rkB", 1.45, 2.3, 2.0, 1.3)


def storm(t, k=0.7):
    return thing(t, "scA", -0.75, 2.4, 0.0, 1.0, 2.55) + thing(t, "scB", 0.80, 2.7, 0.0, 1.15, 2.75) + thing(t, "scC", 0.05, 3.1, 0.0, 1.2, 3.15) + thing(t, "wnd", -2.2, 1.0, 0.0, 1.0, 0.3) + thing(t, "lgt", 0.25, -1.5, 0.0, k, 1.75)


STORM = ("scA", "scB", "scC", "wnd", "lgt")

EP = dict(
    slug="job", title="GOD ANSWERED WITH QUESTIONS", ref="Job 38",
    verse=["\u201cI have heard of thee", "by the hearing of the ear:", "but now mine eye seeth thee.\u201d"],
    verse_ref="JOB 42:5 (KJV)",
    vo=dict(
        text=("He asked God one question. And God asked him... about seventy.\n"
              "Job was a good man. And he lost everything. And nobody could tell him why.\n"
              "So he asked God. Again, and again, and again. \"Why?\"\n"
              "And one day, God answered him. Out of a storm.\n"
              "\"Where were you, when I made the earth? When the morning stars were singing?\"\n"
              "\"Did you ever tell the morning to get up? Did you ever see where I keep the snow?\"\n"
              "\"And who finds dinner for the baby ravens?\"\n"
              "And he never told him why.\n"
              "But Job said, \"Before, I had only heard about you. And now, I've seen you.\" And that was enough.\n"
              "So what's the question... that you're still waiting on?"),
        beats=["He asked God one", "Job was a good", "So he asked God.", "And one day, God", "\"Where were you, when", "\"Did you ever tell", "\"And who finds dinner", "And he never told", "But Job said, \"Before,", "So what's the question..."],
        marks={"asked": "And God asked him", "many": "about seventy", "lost": "And he lost everything", "nobody": "And nobody could", "again": "Again, and again", "why": "\"Why?\"", "ans": "God answered him", "storm": "Out of a storm", "earth": "when I made the earth", "stars": "When the morning stars", "morn": "\"Did you ever tell the morning", "snow": "Did you ever see where", "never": "And he never told", "heard": "\"Before, I had only", "now": "And now, I've", "enough": "And that was enough", "what": "So what's the question", "still": "that you're still"},
        hold=3.6),
    music=dict(sad="m:lost", resolve="m:now"),
    endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("m:nobody-0.12", "dusk", 0.04), ("b2-0.10", "night", 0.04), ("b3-0.10", "storm", 0.04), ("b4-0.10", "night", 0.04), ("b5-0.10", "firstlight", 0.04), ("m:snow-0.12", "morning", 0.04), ("b6-0.10", "morning", 0.04), ("b7-0.10", "storm", 0.04), ("b8-0.10", "dusk", 0.04), ("b9-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("rkA", "rkB", "hsA", "ol")],
    set=dict(desert=True, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        job=dict(preset="elder", robe=(0.30, 0.44, 0.56), cloth=(0.88, 0.80, 0.64), beard_col=(0.62, 0.56, 0.50), brows=True, s=0.0), f1=dict(preset="man1", robe=(0.56, 0.32, 0.24), brows=True, s=0.0), f2=dict(preset="man4", robe=(0.36, 0.46, 0.30), hair=(0.12, 0.08, 0.05), brows=True, s=0.0), f3=dict(preset="man2", robe=(0.60, 0.46, 0.22), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rkA=dict(kind="rocks", vis=0.0), rkB=dict(kind="rocks", vis=0.0), hsA=dict(kind="house", vis=0.0), ol=dict(kind="olive", vis=0.0),
        **{q: dict(kind="word", vis=0.0, args=dict(text="?", size=0.46 if i else 0.60, col=((0.62, 0.10, 0.07), (0.08, 0.30, 0.48), (0.16, 0.40, 0.22))[i % 3], glow=0.05)) for i, q in enumerate(QS)},
        oxA=dict(kind="ox", vis=0.0), flk=dict(kind="sheepflock", vis=0.0), cam=dict(kind="camel", vis=0.0), wy1=dict(kind="word", vis=0.0, args=dict(text="WHY?", size=0.30)), wy2=dict(kind="word", vis=0.0, args=dict(text="WHY?", size=0.30)), wy3=dict(kind="word", vis=0.0, args=dict(text="WHY?", size=0.30)), moonA=dict(kind="moon", vis=0.0), strs=dict(kind="stars", vis=0.0), lgt=dict(kind="glow", vis=0.0, args=dict(power=22.0, r=0.01, count=0, size=0.8)), scA=dict(kind="stormcloud", vis=0.0), scB=dict(kind="stormcloud", vis=0.0), scC=dict(kind="stormcloud", vis=0.0), wnd=dict(kind="windbits", vis=0.0), swr=dict(kind="dustswirl", vis=0.0), swA=dict(kind="dustswirl", vis=0.0), swB=dict(kind="dustswirl", vis=0.0), swC=dict(kind="dustswirl", vis=0.0), glb=dict(kind="globe", vis=0.0), st1=dict(kind="star", vis=0.0), st2=dict(kind="star", vis=0.0), st3=dict(kind="star", vis=0.0), n1=dict(kind="note", vis=0.0), n2=dict(kind="note", vis=0.0, args=dict(two=True)), sunb=dict(kind="sunball", vis=0.0), mnd=dict(kind="mound", vis=0.0, args=dict(w=2.6, d=1.5, h=0.75)), shf=dict(kind="snowshelf", vis=0.0), crg=dict(kind="crag", vis=0.0), rvn=dict(kind="ravennest", vis=0.0), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.55, r1=0.24, power=26.0, a=0.08)), gl=dict(kind="glow", vis=0.0, args=dict(power=8.0, r=0.6, count=90, size=0.4)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he asked God one question; and God asked him about seventy
        *place("0", "land", "job", things=("q0",)), *land("0"), *who("0", "job", 0.0, 0.0, 0.0, s=0.98, arms=(-0.75, 0.8)), *thing("0", "q0", 0.0, 0.05, 0.0, 0.9, 1.55), ("0.1", "q0", dict(z=1.62), 0.5), ("m:asked-0.05", "job", dict(head=(-0.2, 0, 0)), 0.3), *[k for i, q in enumerate(QS[1:]) for k in thing(f"m:asked+{0.62 + 0.17 * i:.2f}", q, SPOT[i + 1][0], 0.15 + 0.05 * (i % 3), 0.0, 0.05, SPOT[i + 1][1]) + [(f"m:asked+{0.66 + 0.17 * i:.2f}", q, dict(s=0.9 - 0.08 * (i % 3)), 0.18)]], ("m:asked+1.4", "job", dict(arms=(-2.4, 0.2), head=(0, 0, 0)), 0.25),
        # Job was a good man. And he lost everything
        *place("b1-0.10", "farm", "job", things=("oxA", "flk", "cam")), *thing("b1-0.10", "hsA", -0.55, 2.0, 0.0, 1.25), *thing("b1-0.10", "ol", 1.35, 2.5, 0.0, 1.2), *thing("b1-0.10", "oxA", -0.88, 0.55, 0.5, 0.80), *thing("b1-0.10", "cam", 0.85, 0.75, -0.4, 0.95), *thing("b1-0.10", "flk", 0.0, 1.0, 0.0, 0.7), *who("b1-0.10", "job", 0.0, -0.25, 0.0, s=0.98, joy=1.0, arms=(-0.5, 0.6)), ("m:lost+0.05", "oxA", dict(s=0.0), 0.2), ("m:lost+0.40", "cam", dict(s=0.0), 0.2), ("m:lost+0.75", "flk", dict(s=0.0), 0.2), ("m:lost+1.1", "hsA", dict(s=0.0), 0.2), ("m:lost+0.1", "job", dict(joy=0.0, sad=1.0, arms="down", head=(0, 0, -0.5)), 0.3), ("m:lost+0.8", "job", dict(head=(0, 0, 0.5)), 0.3), ("m:lost+1.3", "job", dict(head=(0.28, 0, 0)), 0.4),
        # nobody could tell him why
        *place("m:nobody-0.12", "land", "job", "f1", "f2", "f3"), *land("m:nobody-0.12"), *who("m:nobody-0.12", "job", 0.0, -0.35, 0.0, s=0.96, kneel=0.8, sad=1.0, head=(0.20, 0, 0)), *who("m:nobody-0.12", "f1", -0.72, 0.20, 0.35, s=0.90), *who("m:nobody-0.12", "f2", 0.0, 0.62, 0.0, s=0.92), *who("m:nobody-0.12", "f3", 0.72, 0.20, -0.35, s=0.90), *[(f"m:nobody+{0.3 + 0.25 * i:.2f}", n, dict(arms=(-0.75, 0.95), head=(0, 0.14, 0)), 0.3) for i, n in enumerate(("f1", "f2", "f3"))],
        # so he asked God. Why?
        *place("b2-0.10", "land", "job", things=("moonA", "strs", "lgt")), *land("b2-0.10"), *thing("b2-0.10", "moonA", 0.80, 5.0, 0.0, 0.8, 2.95), *thing("b2-0.10", "strs", 0.0, 5.2), *thing("b2-0.10", "lgt", 0.25, -1.5, 0.0, 0.9, 1.75), *who("b2-0.10", "job", 0.0, 0.0, 0.0, s=0.98, kneel=0.8, head=(-0.28, 0, 0), arms=(-0.6, 0.6)), *[k for w, x, z, m in (("wy1", -0.55, 1.35, "m:again+0.0"), ("wy2", 0.52, 1.68, "m:again+0.7"), ("wy3", -0.10, 2.05, "m:why-0.05")) for k in thing(m, w, x, 0.1, 0.0, 0.05, z - 0.15) + [(m + "+0.05" if m.count("+") + m.count("-") == 0 else m.replace("+0.0", "+0.05").replace("+0.7", "+0.75").replace("-0.05", "-0.01"), w, dict(s=1.25 if w == "wy3" else 0.9, z=z), 0.25)]], ("m:why-0.05", "job", dict(arms=(-2.5, 0.4)), 0.3),
        # God answered him, out of a storm
        *place("b3-0.10", "land", "job", things=STORM + ("swr",)), *land("b3-0.10"), *storm("b3-0.10", 0.8), *thing("b3-0.10", "scA", -2.4, 2.4, 0.0, 1.0, 2.55), *thing("b3-0.10", "scB", 2.5, 2.7, 0.0, 1.15, 2.75), ("b3-0.05", "scA", dict(x=-0.75), 1.6), ("b3-0.05", "scB", dict(x=0.80), 1.6), ("b3-0.05", "wnd", dict(x=2.0), 3.6), *[k for i, (n, x0, x1, y, z) in enumerate((("swA", -1.7, 1.7, 0.5, 0.1), ("swB", -1.9, 1.9, 0.9, 0.5), ("swC", -1.6, 1.8, 0.3, 0.7))) for k in thing(f"b3+{0.3 * i:.1f}", n, x0, y, 0.0, 1.8, z) + [(f"b3+{0.05 + 0.3 * i:.2f}", n, dict(x=x1, rz=9.0), 2.6)]], ("b3-0.10", "swr", dict(vis=0.0), 0.02), *thing("m:storm-0.1", "swr", 0.0, 1.5, 0.0, 0.3, 0.0), ("m:storm-0.05", "swr", dict(s=4.2, rz=14.0), 3.0), *who("b3-0.10", "job", 0.0, -0.10, 0.0, s=0.98), ("m:ans-0.05", "job", dict(head=(-0.25, 0, 0)), 0.3), ("m:storm+0.1", "job", dict(arms=(-2.45, -0.15), lean=0.06, head=(0, 0, 0)), 0.3), *shake("m:storm+0.3", "job", 5, 0.05, 0.12),
        # where were you when I made the earth, when the morning stars were singing?
        *place("b4-0.10", "land", "job", things=("strs", "lgt", "glb", "st1", "st2", "st3", "n1", "n2")), *land("b4-0.10"), *thing("b4-0.10", "strs", 0.0, 5.2), *thing("b4-0.10", "lgt", 0.25, -1.5, 0.0, 0.9, 1.75), *who("b4-0.10", "job", -0.52, -0.25, PI - 0.75, s=0.88, head=(-0.35, 0, 0)), *thing("b4-0.10", "glb", 0.28, 0.9, 0.0, 0.1, 1.45), ("m:earth-0.2", "glb", dict(s=2.6), 0.6), ("m:earth+0.4", "glb", dict(rz=2.2), 5.0), *[(f"b4-0.10", n, dict(vis=0.0), 0.02) for n in ("st1", "st2", "st3", "n1", "n2")], *[k for i, (n, x, z, s) in enumerate((("st1", -0.70, 2.10, 0.8), ("st2", 0.12, 2.50, 1.0), ("st3", 0.92, 2.25, 0.8), ("n1", -0.30, 2.60, 1.2), ("n2", 0.62, 2.78, 1.2))) for k in thing(f"m:stars+{0.12 * i:.2f}", n, x, 1.0, 0.0, 0.05, z) + [(f"m:stars+{0.05 + 0.12 * i:.2f}", n, dict(s=s), 0.2)] + [(f"m:stars+{0.35 + 0.12 * i + 0.3 * j:.2f}", n, dict(z=z + (0.12 if j % 2 == 0 else 0.0)), 0.28) for j in range(6)]],
        # did you ever tell the morning to get up?
        *place("b5-0.10", "land", "job", things=("sunb", "mnd", "lgt")), *land("b5-0.10"), *thing("b5-0.10", "lgt", 0.25, -1.5, 0.0, 0.45, 1.75), *thing("b5-0.10", "mnd", 0.0, 2.1, 0.0, 1.15), *thing("b5-0.10", "sunb", 0.25, 3.1, 0.0, 1.5, 0.0), ("m:morn+0.4", "sunb", dict(z=1.55), 1.6), *who("b5-0.10", "job", -0.45, -0.10, 0.6, s=0.94), ("m:morn+0.5", "job", dict(face=PI - 0.7, armL=(-2.35, 0.3)), 0.5),
        # did you ever see where I keep the snow?
        *place("m:snow-0.12", "land", "job", things=("shf",)), *land("m:snow-0.12"), *thing("m:snow-0.12", "shf", 0.14, 0.75, 0.0, 1.2), *who("m:snow-0.12", "job", -0.52, -0.20, PI2 + 0.35, s=0.92, head=(-0.12, 0, 0)), ("m:snow+0.8", "job", dict(armL=(-2.05, -0.20)), 0.3),
        # and who finds dinner for the baby ravens?
        *place("b6-0.10", "land", things=("crg", "rvn")), *land("b6-0.10"), *thing("b6-0.10", "crg", 0.0, 0.25, 0.0, 0.85), *thing("b6-0.10", "rvn", 0.0, 0.05, 0.0, 2.1, 0.22), *[(f"b6+{0.05 + 0.24 * i:.2f}", "rvn", dict(rz=0.10 if i % 2 else -0.10, z=0.26 if i % 2 else 0.22), 0.22) for i in range(10)],
        # and he never told him why
        *place("b7-0.10", "land", "job", things=("wy3", "lgt")), *land("b7-0.10"), *thing("b7-0.10", "lgt", 0.25, -1.5, 0.0, 0.7, 1.75), *who("b7-0.10", "job", 0.0, 0.0, 0.0, s=0.92), *thing("b7-0.10", "wy3", 0.0, 0.0, 0.0, 1.0, 1.62), ("m:never+0.4", "job", dict(head=(-0.28, 0, 0)), 0.4),
        # but now I've seen you. And that was enough
        *place("b8-0.10", "land", "job", things=("wy3", "beamL", "gl")), *land("b8-0.10"), *who("b8-0.10", "job", 0.0, 0.0, 0.0, s=1.0, armL=(-0.7, 0.4)), ("b8-0.10", "beamL", dict(vis=0.0), 0.02), ("b8-0.10", "gl", dict(vis=0.0), 0.02), *thing("b8-0.10", "wy3", 0.0, 0.0, 0.0, 1.0, 1.72), *thing("m:now-0.1", "beamL", 0.0, 0.6), *thing("m:now-0.1", "gl", 0.0, 0.2, 0.0, 0.9, 0.9), ("m:now-0.05", "job", dict(head=(-0.24, 0, 0), armL=(-1.95, -0.24), joy=0.7), 0.4), ("m:enough-0.1", "wy3", dict(s=0.0, z=2.0), 0.6), ("m:enough+0.2", "job", dict(eyes=1.0), 0.4),
        # what's the question you're still waiting on?
        *place("b9-0.10", "land", "pip", things=("q0",)), *land("b9-0.10"), *thing("b9-0.10", "q0", -0.34, 0.05, 0.0, 1.2, 0.62), *pip("b9-0.10", 0.32, -0.25, -0.8, s=0.76), ("m:what+0.6", "pip", dict(face=0.0), 0.35), *nod("m:still+0.2", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 1.28), -90, 4, 5.2, 45, 0.05),
        ("m:nobody-0.12", (0.0, 0.2, 0.90), -90, 7, 5.2, 45, 0.04),
        ("b2-0.10", (0.0, 0.0, 0.88), -90, 6, 4.7, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 1.22), -90, 4, 5.0, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 1.25), -90, 4, 5.2, 45, 0.05),
        ("b5-0.10", (0.05, 0.0, 1.30), -90, 4, 5.2, 45, 0.05),
        ("m:snow-0.12", (0.0, 0.0, 1.02), -90, 5, 4.7, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.94), -90, 5, 4.7, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.52), -90, 9, 2.9, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 1.05), -90, 4, 4.4, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 1.08), -90, 4, 3.9, 45, 0.05),
        (None, (0.0, 0.0, 0.66), -90, 6, 4.0, 45, 0.06),
    ],
    sfx=[("m:asked+0.7", "ding.wav", 0.05), ("m:asked+1.4", "ding.wav", 0.04), ("m:storm-0.1", "wind_mighty.wav", 0.06), ("m:stars+0.2", "sparkle.wav", 0.06), ("m:earth-0.2", "puff.wav", 0.04), ("m:now-0.05", "sparkle.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)
