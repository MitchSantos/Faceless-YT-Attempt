"""Little Lamb Stories EP14: Jesus Walks on Water (Matthew 14:22-33). Peter sinks only to his waist, then is caught."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
BOAT = (-1.75, 0.2)
SEAT_Z = 0.0
RIDERS = {"d1": -0.98, "d2": 0.06, "peter": 0.64}
WAVES = [(-1.9, -0.35), (1.9, -0.3), (-1.3, 0.95), (2.3, 1.2), (0.2, -0.75), (0.6, 0.9)]
CLOUDS = [(-1.6, 2.4, 2.4), (0.4, 2.6, 2.7), (2.0, 2.3, 2.3)]
SEA = 0.03          # the top of the water
J_OUT = (1.4, 0.35)  # where Jesus stands on the water


def _clock():
    import json
    f = Path(__file__).resolve().parents[3] / "assets/lamb/water_vo.json"
    if f.exists():
        v = json.loads(f.read_text())
        return v["beats"], v["marks"]
    return [i * 6.0 for i in range(12)], {}


BEATS, MARKS = _clock()


def rocking(t0, t1, amp=0.05, bob=0.025, period=1.0, riders=tuple(RIDERS)):
    out, i, t = [], 0, t0
    while t < t1 - period * 0.5:
        s = 1 if i % 2 == 0 else -1
        out.append((t, "boat", dict(rx=s * amp, z=s * bob), period))
        for n in riders:
            out.append((t, n, dict(z=SEAT_Z + s * bob), period))
        for j, _ in enumerate(WAVES):
            out.append((t, f"w{j}", dict(z=(-s if j % 2 else s) * 0.04), period))
        i, t = i + 1, t + period
    out.append((t1, "boat", dict(rx=0.0, z=0.0), 0.8))
    for n in riders:
        out.append((t1, n, dict(z=SEAT_Z), 0.8))
    return out


def waves(t, s, dur=0.8):
    return [(t, f"w{j}", dict(s=s), dur) for j, _ in enumerate(WAVES)]


def clouds(t, up, dur=1.2):
    return [(t, f"c{j}", dict(x=x, z=z) if up else dict(x=x + (6 if j % 2 else -6), z=z + 1.0), dur)
            for j, (x, y, z) in enumerate(CLOUDS)]


def seat(n, t, **kw):
    return (t, n, dict(x=BOAT[0] + RIDERS[n], y=BOAT[1], z=SEAT_Z, kneel=0.8, **kw), 0.05)


EP = dict(
    push=False, slug="water", title="JESUS WALKS ON WATER", ref="Matthew 14",
    verse=["\u201cAnd immediately Jesus", "stretched forth his hand,", "and caught him.\u201d"],
    verse_ref="MATTHEW 14:31 (KJV)",
    vo=dict(
        text=("His friend stepped out of the boat... and walked on the water.\n"
              "That night, the disciples were rowing across the lake. The wind was against them, and the waves "
              "were rough.\n"
              "Then they saw someone walking toward them, right on top of the water! They screamed, \"It's a ghost!\"\n"
              "But Jesus called out, \"Take courage! It is I. Don't be afraid.\"\n"
              "Peter said, \"Lord, if it's you, tell me to come to you.\" And Jesus said, \"Come.\"\n"
              "So Peter climbed out... and walked on the water toward Jesus!\n"
              "But when he looked at the wind and the waves, he got scared, and began to sink. \"Lord, save me!\"\n"
              "Right away, Jesus reached out his hand and caught him. \"Why did you doubt?\"\n"
              "When they climbed into the boat, the wind stopped. And everyone worshiped him.\n"
              "Keep your eyes on Jesus, not on the waves.\n"
              "What waves are you looking at today?"),
        beats=["His friend", "That night", "Then they saw", "But Jesus", "Peter said", "So Peter", "But when",
               "Right away", "When they", "Keep your", "What waves"],
        marks={"walked": "walked on the water.", "rowing": "rowing", "wind": "wind was", "someone": "someone",
               "ghost": "ghost!", "courage": "Take courage", "afraid": "afraid.", "come": "Come.",
               "climbed": "climbed out", "toward": "toward Jesus", "looked": "looked", "scared": "scared",
               "sink": "sink.", "save": "save me", "reached": "reached", "caught": "caught", "doubt": "doubt?",
               "stopped": "stopped", "worshiped": "worshiped", "eyes": "eyes"}),
    music=dict(sad="b6", resolve="b7"),
    endcard_at="w:What-0.2",
    set=dict(road=False, hills=8, stones=6, sun=None,
             trees=[(-3.6, 2.4, 0.9), (-2.4, 2.9, 0.8), (2.6, 2.9, 0.85), (3.6, 2.3, 0.9)],
             decor=[("lake", dict(at=(0.0, 0.55))), ("rocks", dict(at=(-3.3, -1.0), r=0.45, count=4)),
                    ("bush", dict(at=(3.2, -1.1), thorns=False, r=0.35))]),
    cast=dict(
        # the hook: Peter already out on the water, Jesus waiting for him
        peter=dict(preset="man3", x=0.7, y=0.3, z=SEA, face=PI2 - 0.3, joy=0.9, arms="open"),
        jesus=dict(preset="jesus", x=J_OUT[0], y=J_OUT[1], z=SEA, face=-PI2 + 0.3, joy=0.7, armR="reach"),
        d1=dict(preset="man4", x=BOAT[0] + RIDERS["d1"], y=BOAT[1], z=SEAT_Z, face=PI2 - 0.25, kneel=0.8),
        d2=dict(preset="man1", x=BOAT[0] + RIDERS["d2"], y=BOAT[1], z=SEAT_Z, face=0.6, kneel=0.8),
        pip=dict(kind="pip", x=1.9, y=-1.75, face=-0.3),
    ),
    props=dict(
        boat=dict(kind="boat", x=BOAT[0], y=BOAT[1], z=0.0, args=dict(length=1.75, width=0.48)),
        **{f"w{j}": dict(kind="wave", x=x, y=y, s=0.6) for j, (x, y) in enumerate(WAVES)},
        **{f"c{j}": dict(kind="stormcloud", args=dict(r=0.85), x=x, y=y, z=z) for j, (x, y, z) in enumerate(CLOUDS)},
    ),
    keys=[
        *rocking(0.0, BEATS[1] - 0.05, riders=("d1", "d2")),
        # (cut) that night: Peter back in the boat, Jesus not yet in sight
        seat("peter", "b1", face=0.4, joy=0.0, arms="down", sad=0.4),
        ("b1", "jesus", dict(x=2.6, y=1.3, s=0.0, armR="down", joy=0.0), 0.05),
        ("b1", "d1", dict(sad=0.4), 0.05), ("b1", "d2", dict(sad=0.4), 0.05),
        *waves("b1", 0.9, 0.05),
        *(rocking(BEATS[1], BEATS[5] - 0.3) if MARKS else []),
        *(rocking(BEATS[5] - 0.3, MARKS["stopped"] - 0.2, riders=("d1", "d2")) if MARKS else []),
        *[(f"m:rowing+{0.9 * i:.2f}", n, dict(lean=0.2 if i % 2 == 0 else -0.05), 0.85)
          for i in range(6) for n in ("d1", "d2")],
        # someone walking on the water
        ("b2-0.2", "jesus", dict(s=1.0), 0.4),
        ("b2", "jesus", dict(x=J_OUT[0], y=J_OUT[1], face=-PI2 + 0.45), "b3+0.8"),
        ("m:someone", "peter", dict(face=PI2 - 0.2, sad=0.6), 0.4),
        ("m:someone+0.2", "d2", dict(face=PI2 - 0.4), 0.4),
        ("m:ghost-0.5", "d1", dict(sad=1.0, lean=-0.2, arms="up"), 0.3),
        ("m:ghost-0.4", "d2", dict(sad=1.0, lean=-0.15, arms="up"), 0.3),
        ("m:ghost-0.3", "peter", dict(sad=1.0, lean=-0.15, armL="hug", armR="hug"), 0.3),
        # "take courage!"
        ("m:courage-0.3", "jesus", dict(arms="open", joy=0.7, face=-PI2 + 0.3), 0.4),
        ("m:afraid", "d1", dict(sad=0.3, lean=0.0, arms="down"), 0.6),
        ("m:afraid+0.1", "d2", dict(sad=0.3, lean=0.0, arms="down"), 0.6),
        ("m:afraid+0.2", "peter", dict(sad=0.0, lean=0.1, arms="down"), 0.6),
        ("b4", "jesus", dict(arms="down"), 0.5),
        # Peter asks; "Come."
        ("b4", "peter", dict(face="@jesus", armR=(-1.75, 0.1), joy=0.4), 0.4),
        ("m:come-0.4", "jesus", dict(armR="reach", joy=0.9), 0.4),
        # Peter climbs out and walks on the water
        ("b5-0.2", "peter", dict(armR="down", kneel=0.0, z=0.0, x=BOAT[0] + 1.12, joy=0.6), 0.7),
        ("m:climbed+0.1", "peter", dict(x=BOAT[0] + 1.62, z=0.46), 0.38),
        ("m:climbed+0.48", "peter", dict(x=0.45, y=0.28, z=SEA, face=PI2 - 0.3), 0.5),
        ("m:toward-0.6", "peter", dict(x=0.75, y=0.3, arms="open", joy=1.0), "b6"),
        # the waves rise, he looks at them, and sinks
        *waves("b6", 1.4, 1.0), *clouds("b6", True, 1.4),
        ("m:looked", "peter", dict(face=-0.3, arms="down", joy=0.0), 0.5),
        ("m:scared-0.2", "peter", dict(sad=1.0, lean=-0.15), 0.3),
        ("m:sink-0.6", "peter", dict(z=-0.3, arms="up"), 1.2),
        ("m:save-0.3", "peter", dict(face="@jesus", arms="down", armR="up"), 0.3),
        # Jesus catches him
        ("b7-0.3", "jesus", dict(x=1.39, y=0.32, face="@peter", armL="down", armR=(-1.15, 0.0), joy=0.3), 0.6),
        ("b7+0.15", "peter", dict(armL=(-1.90, 0.16)), 0.4),
        ("m:caught-0.2", "peter", dict(z=SEA, lean=0.0, sad=0.5, armL=(-1.20, 0.30)), 0.8),
        ("m:doubt-0.5", "peter", dict(armL="down"), 0.4),
        ("m:doubt-0.5", "jesus", dict(armR="down", joy=0.6), 0.4),
        ("m:doubt", "peter", dict(sad=0.4, armR=(-0.35, 0.45), head=(-0.2, 0, 0)), 0.4),
        # back in the boat: the wind stops; they worship
        seat("peter", "b8", face=PI2 - 0.4, sad=0.0, head=(0, 0, 0), joy=0.5),
        ("b8", "jesus", dict(x=BOAT[0] + 1.2, y=BOAT[1], z=SEAT_Z, kneel=0.8, face=-PI2 + 0.3, joy=0.7), 0.05),
        ("b8", "d1", dict(sad=0.0, joy=0.4, arms="down", lean=0.0), 0.05),
        ("b8", "d2", dict(sad=0.0, joy=0.4, arms="down", lean=0.0, face=0.9), 0.05),
        *waves("b8", 1.2, 0.05),
        *waves("m:stopped-0.4", 0.0, 1.2), *clouds("m:stopped-0.4", False, 1.6),
        ("m:worshiped-0.3", "d1", dict(lean=0.35, head=(0.3, 0, 0), joy=0.8), 0.6),
        ("m:worshiped-0.2", "d2", dict(lean=0.35, head=(0.3, 0, 0), joy=0.8), 0.6),
        ("m:worshiped-0.1", "peter", dict(lean=0.35, head=(0.3, 0, 0), joy=0.8), 0.6),
        ("b9", "jesus", dict(face=-0.2, joy=1.0), 0.5),
        ("b9+0.3", "d1", dict(lean=0.0, head=(0, 0, 0)), 0.6), ("b9+0.3", "d2", dict(lean=0.0, head=(0, 0, 0)), 0.6),
        ("b9+0.4", "peter", dict(lean=0.0, head=(0, 0, 0), face="@jesus"), 0.6),
        ("b10+0.5", "pip", dict(look=1.0, face=-0.5), 0.8),
    ],
    shots=[
        ("b1", "@peter|jesus", -90, 20, 3.0, 44, 0.05),
        ("b2", (BOAT[0] + 0.1, BOAT[1], 0.6), -90, 10, 4.6, 40, 0.04),
        ("m:ghost-0.6", "@jesus", -88, 16, 3.0, 44, 0.04),
        ("b3", "@d2|peter", -78, 5, 2.4, 50, 0.05),
        ("b4", "@jesus", -105, 6, 2.2, 52, 0.06),
        ("b5", "@peter", -62, 6, 2.2, 52, 0.05),
        ("m:toward-0.3", "@peter", -88, 16, 2.7, 46, 0.05),
        ("b6", "@peter|jesus", -90, 20, 3.0, 44, 0.05),
        ("b7", "@peter", -95, 18, 2.5, 48, 0.05),
        ("b8", "@peter|jesus", -90, 18, 2.8, 46, 0.05),
        ("b9", (BOAT[0] + 0.35, BOAT[1], 0.6), -90, 10, 4.6, 40, 0.03),
        ("end-5.2", "@jesus", -85, 5, 2.0, 55, 0.08),
        (None, "@pip", -95, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:someone+0.3", "m:ghost", "jesus", "ON THE WATER?!"), ("m:toward-0.4", "b6", "peter", "PETER WALKS TOO")],
    sfx=[("m:ghost", "puff.wav", 0.10), ("m:caught", "sparkle.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)
