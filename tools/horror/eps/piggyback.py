"""EP65 There's a Man on My Back (Hildesheim, the Huckup), decision video.

One apple from the old tree behind the church, and somebody jumps on my back. He doesn't get heavier from the walking.
Clues: the basket in Mom's kitchen, the peel in her hand, the low branches that somebody has picked before me.
"""
from pathlib import Path
import math
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE)), sys.path.insert(0, str(HERE.parent / "explainer"))

SAY = [
    dict(id="a1", text="There's a man on my back.", gain=1.75, pre=0.40, post=0.45, marks={"man": "man"}),
    dict(id="a2", text="And he's getting heavier.", gain=1.28, post=0.80, marks={"heavier": "heavier"}),
    dict(id="b1", text="It started with an apple.", post=0.50, marks={"apple": "apple"}),
    dict(id="b2", text="The old tree behind the church has a sign on it. ... I can read. ... I just wanted one.", post=0.55, marks={"sign": "sign", "read": "read", "one": "one"}),
    dict(id="b3", text="Nobody saw me. ... And then something jumped on my back.", post=0.95, marks={"nobody": "Nobody", "jumped": "jumped"}),
    dict(id="h1", text="Evening, boy. ... What's in your pocket?", voice="huck", post=0.45, marks={"evening": "Evening", "pocket": "pocket"}),
    dict(id="c1", hold=6.0),
    dict(id="w1", text="Nothing!", gain=1.3, pre=0.1, post=0.40),
    dict(id="h2", text="Nothing? ... Oh, that's a heavy one.", voice="huck", post=0.35, marks={"heavy": "heavy"}),
    dict(id="got1", hold=2.1),
    dict(id="rw1", hold=1.7),
    dict(id="d1", text="An apple. ... I stole it.", pre=1.7, post=0.45, marks={"stole": "stole"}),
    dict(id="h3", text="There. ... That wasn't so hard.", voice="huck", post=0.45, marks={"there": "There", "hard": "hard"}),
    dict(id="d2", text="He got lighter. ... But he didn't get off.", post=0.60, marks={"lighter": "lighter", "off": "off"}),
    dict(id="d3", text="So I walked home. With him.", post=0.55, marks={"walked": "walked", "him": "him"}),
    dict(id="h4", text="Who broke the school window?", voice="huck", post=0.35, marks={"window": "window"}),
    dict(id="d4", text="Me.", post=0.55, marks={"me1": "Me"}),
    dict(id="h5", text="Who ate your sister's chocolate?", voice="huck", post=0.35, marks={"chocolate": "chocolate"}),
    dict(id="d5", text="Also me.", post=0.60, marks={"me2": "me"}),
    dict(id="d6", text="By the time we got to my house, he weighed almost nothing.", gain=1.25, post=0.50, marks={"house": "house", "almost": "almost"}),
    dict(id="m1", text="There you are! ... Is everything all right?", voice="mama", post=0.45, marks={"are": "are", "right": "right"}),
    dict(id="c2", hold=6.0),
    dict(id="w2", text="I'm fine.", gain=1.5, pre=0.1, post=0.45),
    dict(id="h6", text="Ohhh, boy.", voice="huck", post=0.30),
    dict(id="got2", hold=2.1),
    dict(id="rw2", hold=1.7),
    dict(id="e1", text="Mom? ... There's a man on my back.", pre=1.7, post=1.00, marks={"mom": "Mom", "theres": "There's"}),
    dict(id="m2", text="I know. ... He used to sit on mine.", voice="mama", post=0.70, marks={"know": "know", "mine": "mine"}),
    dict(id="e2", text="So I put the apple back. ... And he got off.", post=0.75, marks={"put": "put", "gotoff": "off"}),
    dict(id="f1", text="When I came home, there was apple cake. ... Still warm.", post=0.50, marks={"cake": "cake", "warm": "warm"}),
    dict(id="f2", text="Mom? ... Where did you get the apples?", post=0.55, marks={"where": "Where", "apples": "apples"}),
    dict(id="m3", text="The apples? ... I bought them.", voice="mama", post=1.25, marks={"bought": "bought"}),
    dict(id="h7", text="Evening, Anna.", voice="huck", post=0.15, marks={"anna": "Anna"}),
    dict(id="tip", hold=1.7),
]



EP = dict(
    slug="piggyback", spoken={},
    say=SAY,
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
