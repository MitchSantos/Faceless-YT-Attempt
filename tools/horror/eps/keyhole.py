"""Nightmare Minutes EP117, decision video: our sun is a keyhole, and every night something looks in. No gore, nobody is hurt.
Rule for the pictures: EMERALD belongs only to whoever looks in: her eye, her sleeve, and what is painted on the outside of the box."""



EP = dict(
    slug="keyhole", gap=0.55,
    say=[
        dict(id="a1", text="Our sun is a keyhole. ... And every night, something leans down, and looks in.", pre=0.30, post=0.45, marks={"sun1": "sun", "keyhole1": "keyhole", "night1": "night", "leans1": "leans", "looks1": "looks"}),
        dict(id="a2", text="That's why it gets dark.", post=0.60, marks={"dark1": "dark"}),
        dict(id="b1", text="Nobody in my town talks about it. And nobody talks about the letters in the sky.", post=0.45, marks={"nobody1": "Nobody", "letters1": "letters", "sky1": "sky"}),
        dict(id="b2", text="They're backwards. ... So I brought a mirror.", post=1.30, marks={"backwards1": "backwards", "mirror1": "mirror"}),
        dict(id="b3", text="That's not a sky. ... It's a lid.", post=0.55, marks={"notsky1": "not", "lid1": "lid"}),
        dict(id="o1", text="So tonight, I climbed up on our roof. And I looked back. ... And it blinked. ... So, what would you do?", post=0.45, marks={"climbed1": "climbed", "back1": "back", "blinked1": "blinked", "what1": "what"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="So I knocked. ... Three times.", pre=0.1, post=0.55, marks={"knocked1": "knocked", "three1": "Three"}),
        dict(id="w2", text="You know what you do with a box that knocks? ... You shake it.", post=0.30, marks={"box1": "box", "knocks1": "knocks", "shake1": "shake"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="So I wrote it a letter. On the football field, in lanterns. As big as I could.", post=0.45, marks={"wrote1": "wrote", "field1": "field", "lanterns1": "lanterns", "big1": "big"}),
        dict(id="e2", text="But I only had enough for three words.", post=0.50, marks={"enough1": "enough", "words1": "words"}),
        dict(id="c2", hold=6.0),
        dict(id="w3", text="So I wrote, LET US OUT. ... And it stopped blinking.", pre=0.1, post=0.55, marks={"wrote3": "wrote", "out1": "out", "stopped1": "stopped"}),
        dict(id="w4", text="That's what the others had said.", post=0.35, marks={"others1": "others", "said1": "said"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="g1", text="So I wrote, ARE YOU OKAY. ... Nobody had ever asked her that.", post=0.60, marks={"wrote4": "wrote", "okay1": "okay", "asked1": "asked", "her1": "her"}),
        dict(id="g2", text="And it rained. ... And the rain was salty.", post=0.65, marks={"rained1": "rained", "salty1": "salty"}),
        dict(id="h1", text="She had opened this box once before. Everything bad in the world was in it. And everything bad got out.", post=0.50, marks={"opened1": "opened", "bad1": "bad", "gotout1": "got"}),
        dict(id="h2", text="She slammed it shut, just in time. So that one thing would stay inside.", post=0.55, marks={"slammed1": "slammed", "shut1": "shut", "thing1": "thing", "inside1": "inside"}),
        dict(id="h3", text="And every night, she only came to see if we were still here.", post=0.75, marks={"every3": "every", "still1": "still"}),
        dict(id="i1", text="This morning, the sun didn't come up. ... The whole sky did.", post=1.00, marks={"morning1": "morning", "didnt1": "didn't", "whole1": "whole"}),
        dict(id="s1", voice="pan117", text="It's bad out here. ... I need you now.", post=0.80, marks={"out3": "out", "need1": "need"}),
        dict(id="j1", text="I looked back at the box. There's a name on it. ... It says, HOPE.", post=1.10, marks={"look3": "looked", "name1": "name", "hope1": "HOPE"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
