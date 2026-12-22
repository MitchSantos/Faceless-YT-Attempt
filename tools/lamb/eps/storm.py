"""Little Lamb Stories EP11: Jesus Calms the Storm (Mark 4:35-41)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
BOAT = (0.0, 0.15)
SEAT_Z = 0.0
RIDERS = {"d1": -0.98, "d2": 0.06, "d3": 0.64, "jesus": 1.2}
WAVES = [(-1.6, -0.35), (1.7, -0.3), (-1.2, 0.8), (1.4, 0.85), (0.1, -0.7)]
CLOUDS = [(-1.6, 2.4, 2.4), (0.4, 2.6, 2.7), (2.0, 2.3, 2.3)]


def _clock():
    """Numeric times from the voice file once it exists (rocking needs real start and stop times)."""
    import json
    f = Path(__file__).resolve().parents[3] / "assets/lamb/storm_vo.json"
    if f.exists():
        v = json.loads(f.read_text())
        return v["beats"], v["marks"]
    return [i * 6.0 for i in range(10)], {}


BEATS, MARKS = _clock()


def rocking(t0, t1, amp=0.07, bob=0.035, period=0.9):
    """Keys that roll and bob the boat (and lift its riders with it) between two times in seconds."""
    out, i, t = [], 0, t0
    while t < t1 - period * 0.5:
        s = 1 if i % 2 == 0 else -1
        out.append((t, "boat", dict(rx=s * amp, z=s * bob), period))
        for n in RIDERS:
            out.append((t, n, dict(z=SEAT_Z + s * bob), period))
        for j, _ in enumerate(WAVES):
            out.append((t, f"w{j}", dict(z=(-s if j % 2 else s) * 0.05), period))
        i, t = i + 1, t + period
    out.append((t1, "boat", dict(rx=0.0, z=0.0), 0.8))
    for n in RIDERS:
        out.append((t1, n, dict(z=SEAT_Z), 0.8))
    return out


def weather(t, up, dur=0.8):
    """Waves rise and storm clouds roll in (up=True), or the reverse."""
    out = []
    for j, (x, y) in enumerate(WAVES):
        out.append((t, f"w{j}", dict(s=1.0 if up else 0.0), dur))
    for j, (x, y, z) in enumerate(CLOUDS):
        out.append((t, f"c{j}", dict(x=x, z=z) if up else dict(x=x + (6 if j % 2 else -6), z=z + 1.0), dur * 1.5))
    return out


EP = dict(
    push=False, slug="storm", title="JESUS CALMS THE STORM", ref="Mark 4",
    verse=["\u201cAnd he arose, and rebuked the wind,", "and said unto the sea, Peace, be still.",
           "And the wind ceased,", "and there was a great calm.\u201d"],
    verse_ref="MARK 4:39 (KJV)",
    vo=dict(
        text=("The storm was so bad, even fishermen thought they were going to sink... and Jesus was asleep.\n"
              "One evening, Jesus and his friends got into a boat to cross the lake. Jesus was tired, so he lay "
              "down and fell asleep.\n"
              "Then a huge storm came. The wind howled, and the waves crashed into the boat.\n"
              "The disciples were terrified. They woke him up: \"Teacher, don't you care that we're sinking?\"\n"
              "Jesus stood up and said to the wind and the waves, \"Quiet! Be still!\"\n"
              "And everything... went calm.\n"
              "He asked them, \"Why are you so afraid? Do you still not trust me?\"\n"
              "They whispered, \"Who is this? Even the wind and the waves obey him!\"\n"
              "When life feels stormy, remember who's in the boat with you.\n"
              "What storm do you need Jesus to calm today?"),
        beats=["The storm was", "One evening", "Then a huge", "The disciples", "Jesus stood", "And everything",
               "He asked", "They whispered", "When life", "What storm"],
        marks={"asleep": "asleep.", "boat": "boat", "lay": "lay", "storm": "huge storm", "howled": "howled",
               "crashed": "crashed", "terrified": "terrified", "woke": "woke", "sinking": "sinking?",
               "stood": "stood up", "quiet": "Quiet!", "still": "Be still", "calm": "calm.", "afraid": "afraid?",
               "trust": "trust me", "who": "Who is this", "obey": "obey", "withyou": "boat with you"}),
    music=dict(sad="b2", resolve="b5"),
    endcard_at="w:What-0.2",
    set=dict(road=False, hills=8, stones=6, sun=None,
             trees=[(-3.6, 2.4, 0.9), (-2.4, 2.9, 0.8), (2.6, 2.9, 0.85), (3.6, 2.3, 0.9)],
             decor=[("lake", dict(at=(0.0, 0.55))), ("rocks", dict(at=(-3.3, -1.0), r=0.45, count=4)),
                    ("bush", dict(at=(3.2, -1.1), thorns=False, r=0.35))]),
    cast=dict(
        jesus=dict(preset="jesus", x=BOAT[0] + RIDERS["jesus"], y=BOAT[1], z=SEAT_Z, face=-PI2 + 0.25, kneel=0.8,
                   head=(-0.35, 0, 0.2), eyes=1.0),
        d1=dict(preset="man4", x=BOAT[0] + RIDERS["d1"], y=BOAT[1], z=SEAT_Z, face=PI2 - 0.25, kneel=0.8),
        d2=dict(preset="man1", x=BOAT[0] + RIDERS["d2"], y=BOAT[1], z=SEAT_Z, face=-0.3, kneel=0.8),
        d3=dict(preset="man3", x=BOAT[0] + RIDERS["d3"], y=BOAT[1], z=SEAT_Z, face=0.3, kneel=0.8),
        pip=dict(kind="pip", x=1.9, y=-1.75, face=-0.3),
    ),
    props=dict(
        boat=dict(kind="boat", x=BOAT[0], y=BOAT[1], z=0.0, args=dict(length=1.75, width=0.48)),
        **{f"w{j}": dict(kind="wave", x=x, y=y, s=1.0) for j, (x, y) in enumerate(WAVES)},
        **{f"c{j}": dict(kind="stormcloud", args=dict(r=0.85), x=x, y=y, z=z) for j, (x, y, z) in enumerate(CLOUDS)},
    ),
    keys=[
        # the hook: the storm, and Jesus asleep through it
        *rocking(0.0, BEATS[1] - 0.05),
        # (cut) a calm evening: they set off; Jesus lies down to sleep
        *weather("b1", up=False, dur=0.05),
        ("b1", "jesus", dict(kneel=0.8, head=(0, 0, 0), eyes=0.0, face=-0.2, joy=0.5), 0.05),
        ("b1", "d2", dict(joy=0.6), 0.05), ("b1", "d1", dict(joy=0.4), 0.05),
        ("m:lay-0.4", "jesus", dict(face=-PI2 + 0.25, joy=0.0), 0.5),
        ("m:lay+0.2", "jesus", dict(head=(-0.35, 0, 0.2), eyes=1.0), 0.8),
        # the storm: waves up, clouds in, the boat tossed
        *weather("m:storm-0.6", up=True, dur=1.2),
        *(rocking(MARKS["storm"] - 0.6, MARKS["calm"] - 0.2) if MARKS else []),
        ("m:storm", "d1", dict(joy=0.0, sad=0.6, face=-0.2), 0.4), ("m:storm+0.2", "d2", dict(joy=0.0, sad=0.6), 0.4),
        ("m:storm+0.3", "d3", dict(sad=0.6), 0.4),
        ("m:crashed", "d1", dict(sad=1.0, lean=-0.2, arms="up"), 0.3),
        ("m:crashed+0.1", "d2", dict(sad=1.0, armL=(-1.55, -0.25), armR=(-1.55, -0.25)), 0.3),
        ("m:terrified", "d3", dict(sad=1.0, lean=-0.15, arms="up"), 0.3),
        # they wake him
        ("m:woke-0.3", "d3", dict(face="@jesus", arms="down", armR=(-0.75, 0.30), lean=0.12), 0.4),
        ("m:woke+0.4", "jesus", dict(eyes=0.0, head=(0, 0, 0)), 0.4),
        ("m:sinking-0.6", "d1", dict(arms="open"), 0.3),
        # "Quiet! Be still!"
        ("m:stood-0.2", "jesus", dict(kneel=0.0, face=-0.25), 0.5),
        ("m:stood-0.2", "d3", dict(lean=-0.2, armR="down"), 0.4),
        ("m:quiet-0.2", "jesus", dict(armR="open", armL=(-0.95, -0.10), head=(-0.15, 0, 0), proud=0.4), 0.4),
        ("m:still-0.1", "jesus", dict(armR="up"), 0.3),
        # and everything went calm
        *weather("m:calm-0.6", up=False, dur=1.4),
        ("m:calm+0.4", "jesus", dict(arms="down", head=(0, 0, 0), proud=0.0), 0.6),
        ("m:calm", "d1", dict(sad=0.2, lean=0.0, arms="down"), 0.6), ("m:calm", "d2", dict(sad=0.2, arms="down"), 0.6),
        ("m:calm+0.2", "d3", dict(sad=0.2, lean=0.0, arms="down"), 0.6),
        # "why are you so afraid?"
        ("b6", "jesus", dict(face="@d3", armL="hold"), 0.4), ("b6+0.2", "d3", dict(face="@jesus"), 0.4),
        ("m:trust", "jesus", dict(armL="down", joy=0.5), 0.5),
        # "who is this?"
        ("b7-0.2", "d1", dict(face="@d2", sad=0.0, lean=0.15), 0.4), ("b7", "d2", dict(face="@d1", sad=0.0, lean=0.15), 0.4),
        ("m:obey-0.3", "d1", dict(face="@jesus", joy=0.8, lean=0.0), 0.5),
        ("m:obey-0.2", "d2", dict(face="@jesus", joy=0.8, lean=0.0), 0.5),
        ("m:obey", "d3", dict(joy=1.0), 0.5),
        ("b8", "jesus", dict(face=-0.2, joy=1.0), 0.5),
        ("b9+0.5", "pip", dict(look=1.0, face=-0.5), 0.8),
    ],
    shots=[
        ("m:asleep-1.6", (0.15, 0.2, 0.6), -90, 10, 5.0, 40, 0.05),
        ("b1", "@jesus", -105, 12, 1.9, 55, 0.06),
        ("m:lay-0.4", (0.15, 0.2, 0.55), -90, 12, 5.0, 40, 0.04),
        ("b2", "@jesus|d3", -82, 5, 2.4, 52, 0.06),
        ("m:crashed+0.6", (0.15, 0.2, 0.6), -95, 8, 4.9, 40, 0.05),
        ("b3", "@d1|d2", -85, 5, 2.6, 50, 0.05),
        ("b4", "@d3|jesus", -100, 6, 2.6, 52, 0.05),
        ("m:calm-0.6", "@jesus", -92, -8, 2.4, 48, 0.05),
        ("b6", (0.35, 0.2, 0.6), -90, 10, 5.2, 40, 0.03),
        ("b7", "@jesus|d3", -80, 5, 2.3, 52, 0.05),
        ("b8", "@d1|d2", -95, 5, 2.6, 50, 0.05),
        ("end-5.2", "@jesus", -85, 5, 2.0, 55, 0.08),
        (None, "@pip", -95, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:storm+0.2", "b3", "boat", "SUDDEN STORM"), ("m:calm+0.3", "b6", "boat", "TOTAL CALM")],
    sfx=[("m:crashed", "puff.wav", 0.12), ("m:quiet", "sparkle.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)
