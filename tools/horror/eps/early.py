"""EP61 The Early One (Norway, the vardøger), decision video.

You hear somebody come home before he comes home. A boy, his dad who drives the snowplow, a porch, ten minutes.
Clue for the eyes: the plow's orange light sweeps through the house only when the plow is really there.
"""
from pathlib import Path
import math
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE)), sys.path.insert(0, str(HERE.parent / "explainer"))

SAY = [
    dict(id="a1", text="My dad is sitting right next to me.", pre=0.55, post=0.55),
    dict(id="a2", text="And I can hear him coming home.", post=0.95, marks={"hear": "hear"}),
    dict(id="b1", text="Dad drives the snowplow. Every night, he's home at ten.", post=0.55, marks={"ten": "ten"}),
    dict(id="b2", text="But at nine fifty, we hear him. ... The engine. ... The keys. ... Two stomps on the mat.", post=0.60, marks={"nine": "nine", "engine": "engine", "keys": "keys", "stomps": "Two"}),
    dict(id="b3", text="And there's nobody there.", post=0.75, marks={"nobody": "nobody"}),
    dict(id="b4", text="Mom calls it the early one. ... It comes first. Then Dad comes.", post=0.55, marks={"then": "Then"}),
    dict(id="b5", text="So we have one rule. Nobody opens the door before ten.", post=0.80, marks={"rule": "rule"}),
    dict(id="b6", text="Tonight I'm home alone. ... It's nine fifty.", post=0.70, marks={"clock": "nine"}),
    dict(id="p1", text="It's freezing, buddy. I lost my key. ... Open up.", voice="edad", pre=1.10, post=0.45, marks={"open": "Open"}),
    dict(id="c1", hold=6.0),
    dict(id="w1", text="Coming, Dad!", pre=0.1, post=0.40),
    dict(id="got1", hold=2.1),
    dict(id="rw1", hold=1.7),
    dict(id="d1", text="I sit on my hands. ... I wait.", pre=1.7, post=0.75),
    dict(id="d2", text="Ten o'clock. ... Orange light, all over the ceiling. ... Then the keys.", post=0.60, marks={"orange": "Orange", "keys2": "keys"}),
    dict(id="p2", text="Hey, buddy. ... You're still up?", voice="edad3", post=0.80),
    dict(id="e1", text="The next night he's home early. Nine fifty.", post=0.55, marks={"early": "early"}),
    dict(id="e2", text="He sits down next to me. He doesn't take his jacket off. ... His boots are dry.", post=0.65, marks={"jacket": "jacket", "boots": "boots"}),
    dict(id="e3", text="And at ten ...", post=2.30, marks={"at": "at"}),
    dict(id="p3", text="Don't open it. ... That's only the early one.", voice="edad2", post=0.60),
    dict(id="p4", text="Buddy? ... Who are you talking to?", voice="edad", post=0.40, marks={"who": "Who"}),
    dict(id="c2", hold=6.0),
    dict(id="w2", text="I stay on the couch.", pre=0.1, post=0.35),
    dict(id="p5", text="Good boy.", voice="edad2", post=0.30),
    dict(id="got2", hold=2.1),
    dict(id="rw2", hold=1.7),
    dict(id="f1", text="The early one always comes first. ... So I run to the door.", pre=1.7, post=0.70, marks={"run": "run"}),
    dict(id="f2", text="Snow on his shoulders. ... And nobody on the couch.", post=0.75, marks={"couch": "nobody"}),
    dict(id="p6", text="Come on. Let's watch the end.", voice="edad3", post=0.90),
    dict(id="g1", text="That was ten minutes ago.", post=0.85),
    dict(id="g2", text="The snow on the mat still hasn't melted.", post=1.10, marks={"melted": "melted"}),
    dict(id="tip", hold=3.6),
]

EP = dict(
    slug="early", spoken={},
    say=SAY,
)
