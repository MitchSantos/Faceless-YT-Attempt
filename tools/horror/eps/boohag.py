"""Nightmare Minutes EP06: Count the Straws. Decision video, no gore.
Folklore: the boo hag of the Gullah Lowcountry. Blue paint on doors and windows keeps such things out; a broom by the bed stops her,
because she has to count every straw; she sits on a sleeper's chest, and the sleeper wakes worn out. The bare broom is ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

EP = dict(
    slug="boohag", look="haint",
    choices=[dict(id="c1", title="SHE'S COMING IN!", a="HIDE UNDER THE BED", b="GRAB THE BROOM", wrong="a", rewind="rw1", again="rw1_e+1.5"),
             dict(id="c2", title="WHAT DO YOU DO?", a="RUN FOR THE DOOR", b="LIE STILL", wrong="a", rewind="rw2", again="rw2_e+1.5")],
    say=[
        dict(id="a1", text="You rent an old house, deep in the marsh. Every door is painted blue. Every window, too.", pre=0.4, post=0.5, marks={"door": "door", "window": "window"}),
        dict(id="a2", text="There's a note on your bed. It says, the blue keeps her out. Never leave a window open.", post=0.6, marks={"note": "note", "says": "says", "never": "never"}),
        dict(id="a3", text="You look up.", post=0.5),
        dict(id="a4", text="The window is open.", post=1.0),
        dict(id="q1", text="And something is climbing through it.", post=0.35),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You slide under the bed. You hold your breath.", pre=0.2, post=0.7, marks={"hold": "hold"}),
        dict(id="got1", text="She always looks there first.", post=1.9),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="You drop the broom across the floor.", pre=1.7, post=0.4, marks={"broom": "broom"}),
        dict(id="b2", text="And she stops.", post=0.6),
        dict(id="b3", text="A boo hag can't step over a broom. Not until she has counted every straw.", post=0.4, marks={"counted": "counted"}),
        dict(id="h1", voice="hag", text="One... two... three...", post=0.6),
        dict(id="b4", text="She counts all night long.", post=0.7),
        dict(id="b5", text="And right before sunrise... she slows down.", post=0.5, marks={"slows": "slows"}),
        dict(id="q2", text="The door is right there.", post=0.35),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You run. And your foot hits the broom.", pre=0.2, post=0.6, marks={"foot": "foot"}),
        dict(id="got2", voice="hag", text="You made me lose count.", post=1.5),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="You lie still. You don't even blink.", pre=1.7, post=0.6),
        dict(id="d2", text="And then... the sun comes up. And she's gone.", post=0.7, marks={"sun": "sun", "gone": "gone"}),
        dict(id="d3", text="You made it.", post=0.9),
        dict(id="d4", text="But the broom on the floor is bare. And every straw is lying next to it. In one neat row.", post=0.7, marks={"bare": "bare", "every": "every", "row": "row"}),
        dict(id="d5", text="She finished counting.", post=1.0),
        dict(id="d6", text="So why can't you move?", post=2.8),
    ],
)
