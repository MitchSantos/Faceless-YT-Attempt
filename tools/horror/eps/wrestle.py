"""EP63 Don't Say No (Korea, the dokkaebi), decision video.

The last bus stops on the wrong side of the mountain. On the pass a very big man asks everybody the same question.
Clue for the eyes: straw sticks out of the leg on MY left, and that foot leaves no footprints, only scratches.
"""
from pathlib import Path
import math
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE)), sys.path.insert(0, str(HERE.parent / "explainer"))


CAPS, MIX = [], []
SOUND = dict(drone=[], booms=[], heart=[], sting=[])

SAY = [
    dict(id="a1", text="Hey! ... You want to wrestle?", voice="dok", pre=0.35, post=0.50, marks={"want": "You"}),
    dict(id="a2", text="If he ever asks you that ... don't say no.", post=0.85, marks={"dont": "don't"}),
    dict(id="b1", text="The last bus stops here. My house is on the other side of the mountain.", post=0.50, marks={"house": "house"}),
    dict(id="p1", text="You're walking? ... Then listen. There's a big man up on the pass. He'll ask you to wrestle.", voice="driver", post=0.45, marks={"listen": "listen", "big": "big"}),
    dict(id="p2", text="Don't say no. ... His right leg is no good. ... And when you've won, tie him to the tree. ... And leave him there.", voice="driver", post=0.40, marks={"leg": "right", "tie": "tie", "leave": "leave"}),
    dict(id="b2", text="I laughed. ... He didn't.", post=0.65, marks={"didnt": "didn't"}),
    dict(id="b3", text="Halfway up, I saw blue lanterns. ... They weren't lanterns.", post=0.70, marks={"lanterns": "blue", "werent": "weren't"}),
    dict(id="q1", text="Hey! ... You want to wrestle?", voice="dok", pre=0.30, post=0.45, marks={"hey": "Hey"}),
    dict(id="c1", hold=6.0),
    dict(id="w1", text="Nope!", pre=0.1, post=0.25),
    dict(id="run", hold=3.0),
    dict(id="q2", text="Back already?", voice="dok2", post=0.30),
    dict(id="got1", hold=2.1),
    dict(id="rw1", hold=1.7),
    dict(id="d1", text="Okay. ... Okay. ... Let's wrestle.", pre=1.7, post=0.50, marks={"lets": "Let's"}),
    dict(id="d2", text="I get the red belt. He takes the blue one.", post=0.50, marks={"red": "red", "blue": "blue"}),
    dict(id="d3", text="It's like hugging a tree.", post=0.55, marks={"tree": "tree"}),
    dict(id="d4", text="His right leg is no good. ... His right leg.", post=0.35, marks={"good": "good"}),
    dict(id="c2", hold=6.0),
    dict(id="w2", text="The right one!", gain=0.72, pre=0.1, post=0.70),
    dict(id="q3", text="That's YOUR right.", voice="dok2", post=0.30),
    dict(id="got2", hold=2.1),
    dict(id="rw2", hold=1.7),
    dict(id="e1", text="His right. ... My left.", pre=1.7, post=0.35, marks={"left": "left"}),
    dict(id="fall", hold=2.3),
    dict(id="q4", text="Ha! ... Good match!", voice="dok", post=0.55, marks={"match": "Good"}),
    dict(id="e2", text="I tied him to the old tree, with his own belt.", post=0.85, marks={"tied": "tied", "belt": "belt"}),
    dict(id="f1", text="In the morning I went back to look.", post=0.55, marks={"look": "look"}),
    dict(id="f2", text="It was a broom. ... Just an old broom, tied to a tree.", post=0.70, marks={"broom": "broom", "just": "Just"}),
    dict(id="g1", text="And honestly ... it was a good broom.", post=0.60, marks={"honest": "honestly", "good2": "good"}),
    dict(id="g2", text="So I took it home.", post=1.40, marks={"home": "home"}),
    dict(id="q5", text="Best of three?", voice="dok2", post=0.20),
    dict(id="tip", hold=1.6),
]

EP = dict(
    slug="wrestle", look="dal", black_from=None, live=True, cap_y=CAPS,
    spoken={},
    black=[("got1+1.60", "rw1"), ("got2+1.60", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.75", "rw2")],
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="RUN", b="WRESTLE", wrong="a", rewind="rw1", again="d1-0.15"),
             dict(id="c2", title="WHICH LEG DO YOU HOOK?", a="THE ONE ON MY LEFT", b="THE ONE ON MY RIGHT", wrong="b", rewind="rw2", again="e1-0.15")],
    pairs=[],
    mix=MIX, sound=SOUND,
    say=SAY,
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
