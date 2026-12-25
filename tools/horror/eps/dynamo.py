"""EP69 My Bike Light Only Works When I'm Moving (Netherlands, the witte wieven), decision video.

"Keep your light on, and they'll stay behind it." They do. All the way home.
Clues: a boy whose bike stands still and whose light is on; whatever the lamp doesn't reach is full of fog; "behind it".
"""
from pathlib import Path
import math
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE)), sys.path.insert(0, str(HERE.parent / "explainer"))

SAY = [
    dict(id="a1", text="My bike light only works when I'm moving.", pre=0.40, post=0.45, marks={"light": "light", "moving": "moving"}),
    dict(id="a2", text="So in the fog ... you don't stop.", post=0.75, marks={"fog": "fog", "stop": "stop"}),
    dict(id="b1", text="It's eleven minutes home from practice. Across the heath, past the three hills.", post=0.40, marks={"eleven": "eleven", "heath": "heath", "hills": "hills"}),
    dict(id="b2", text="There are people buried in those hills. From before there were roads. ... And some nights, the fog comes out of them.", post=0.50, marks={"buried": "buried", "roads": "roads", "comes": "comes"}),
    dict(id="k1", text="Keep your light on, kid. ... And they'll stay behind it.", voice="coach", post=0.60, marks={"keep": "Keep", "behind1": "behind"}),
    dict(id="d1", text="Halfway home, there's a boy next to the path. With a flat tire.", post=0.40, marks={"half": "Halfway", "boy": "boy", "flat": "flat"}),
    dict(id="s1", text="Hey! ... Do you have a pump?", voice="lad", post=0.45, marks={"hey": "Hey", "pump": "pump"}),
    dict(id="c1", hold=6.0),
    dict(id="w1", text="I stopped. And my light went out. ... His didn't.", pre=0.1, post=1.30, marks={"stopped": "stopped", "out": "out", "his": "His"}),
    dict(id="got1", hold=2.1),
    dict(id="rw1", hold=1.7),
    dict(id="e1", text="I yelled: I'll send somebody! ... And I kept riding.", pre=1.7, post=0.55, marks={"send": "send", "kept": "kept"}),
    dict(id="e2", text="And then I thought about it. ... He was standing still. And his light was on.", post=0.80, marks={"thought": "thought", "still": "still", "on": "on"}),
    dict(id="f1", text="After that, the fog kept up with me.", post=0.70, marks={"after": "After", "up": "up"}),
    dict(id="f2", text="And then, the gate. It's always open. ... It wasn't open.", post=0.45, marks={"gate": "gate", "open1": "open", "wasnt": "wasn't"}),
    dict(id="c2", hold=6.0),
    dict(id="w2", text="I ran. But without a light, you don't run straight in the fog. ... You run in a circle.", pre=0.1, post=0.40, marks={"ran": "ran", "straight": "straight", "circle": "circle"}),
    dict(id="s2", text="Did you find a pump?", voice="lad2", post=0.60, marks={"find": "find"}),
    dict(id="got2", hold=2.1),
    dict(id="rw2", hold=1.7),
    dict(id="g1", text="I picked up the front wheel. And I spun it. ... And the light came on.", pre=1.7, post=0.55, marks={"picked": "picked", "spun": "spun", "came": "came"}),
    dict(id="g2", text="I got the gate open with my foot. And I didn't stop until I was home.", post=0.70, marks={"foot": "foot", "until": "until"}),
    dict(id="h1", text="I put my bike in the hall. I locked the door. And the light went out.", post=0.80, marks={"hall": "hall", "locked": "locked", "went": "went"}),
    dict(id="h2", text="And Coach was right. They stayed behind it. ... All the way home.", post=1.20, marks={"right": "right", "behind2": "behind", "way": "way"}),
    dict(id="i1", text="My bike light only works when it's moving.", post=0.90, marks={"only": "only", "moving2": "moving"}),
    dict(id="v1", text="Don't stop.", voice="fogs", post=0.20, marks={"dont": "Don't"}),
    dict(id="tip", hold=1.9),
]



EP = dict(
    slug="dynamo",
    say=SAY,
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
