"""Nightmare Minutes EP07: Under the Ice. Told story, no gore, nobody is taken on screen.
Folklore: the Qalupalik of the Inuit: it lives under the sea ice, hums to draw children to thin ice, and carries them off in the
back of its parka; the knocking is part of several tellings. The fishing hole in the floor is ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

EP = dict(
    slug="ice", look="aurora", choices=[], spoken={"Qalupalik.": "Kah-loo-pah-lick."},
    say=[
        dict(id="a1", text="If something knocks under the ice... never knock back.", pre=0.9, post=0.7, marks={"never": "never"}),
        dict(id="a2", text="My father told me that, the first winter he took me fishing. We had a little cabin, out on the frozen sea.", post=0.35, marks={"cabin": "cabin"}),
        dict(id="a3", text="A stove. Two beds. And a hole in the floor, to fish through.", post=0.6, marks={"beds": "beds", "hole": "hole"}),
        dict(id="a4", text="He said something lives down there. The elders call it Qalupalik.", post=0.45, marks={"lives": "lives"}),
        dict(id="a5", text="It hums, so children will come close. And then it carries them away.", post=0.7, marks={"close": "close"}),
        dict(id="b1", text="That night, the sky turned green. And I heard humming.", post=1.0, marks={"heard": "heard"}),
        dict(id="b2", text="I followed it, out to where the ice was clear as glass.", post=0.7, marks={"clear": "clear"}),
        dict(id="b3", text="And right under my boots... something knocked.", post=0.1, marks={"right": "right"}),
        dict(id="kn1", hold=2.2),
        dict(id="b4", text="I was six years old. So I knocked back.", post=0.1, marks={"so": "so"}),
        dict(id="kn2", hold=1.9),
        dict(id="b5", text="And a hand pressed up against the ice.", post=1.5, marks={"hand": "hand"}),
        dict(id="c1", text="I ran. My father bolted the door, and he held me. He said, the ice is thick here. It can't get through.", post=0.8, marks={"bolted": "bolted", "thick": "thick"}),
        dict(id="c2", text="And then it knocked again.", post=0.1),
        dict(id="kn3", hold=2.0),
        dict(id="c3", text="Not on the door.", post=1.3),
        dict(id="d1", text="We forgot... about the hole in the floor.", post=3.4, marks={"about": "about"}),
    ],
)
