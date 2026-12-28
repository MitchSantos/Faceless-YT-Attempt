"""Nightmare Minutes EP105, decision: a field with one gate, and nobody can find it, except the one who never touched the ground. No gore, nobody is hurt.
Rule for the pictures: red is the way out: the gate, and my sister's shoes. Nothing else is red."""



EP = dict(
    slug="onegate", gap=0.66,
    say=[
        dict(id="a1", text="This field has one gate. I came in through it. ... And I can't find it.", pre=0.40, post=0.60, marks={"one1": "one", "gate1": "gate", "came1": "came", "cant1": "can't"}),
        dict(id="b1", text="It's our own field. I walk home through it every day. ... That's our kitchen light, right there.", post=0.45, marks={"own1": "own", "walk1": "walk", "thats1": "That's", "light1": "light"}),
        dict(id="b2", text="I was carrying my sister. ... She's three. And her shoes are new.", post=0.45, marks={"carry1": "carrying", "three1": "three", "shoes1": "shoes"}),
        dict(id="b3", text="We went all the way along the wall. ... And all the way back.", post=0.55, marks={"along1": "along", "back1": "back"}),
        dict(id="s1", voice="sis105", text="There.", post=0.35, marks={"there1": "There"}),
        dict(id="b4", text="My sister points at everything.", post=0.55, marks={"points1": "points", "every1": "everything"}),
        dict(id="b5", text="Grandma says that every field has one piece of grass that doesn't like to be stepped on. ... And if you do, the field keeps you.", post=0.50, marks={"grandma1": "Grandma", "piece1": "piece", "stepped1": "stepped", "keeps1": "keeps"}),
        dict(id="b6", text="Unless you swap your shoes.", post=0.45, marks={"unless1": "Unless", "swap1": "swap"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="So we climbed over the wall. ... And there was a field. And on the other side of it, somebody was climbing over the wall.", pre=0.10, marks={"climb1": "climbed", "field1": "field", "other1": "other", "some1": "somebody"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="So I put the left one on the right, and the right one on the left. ... There was some grass stuck to one of them. I didn't think about it.", post=0.45, marks={"left1": "left", "stuck1": "stuck", "think1": "think"}),
        dict(id="e2", text="And there was the gate! ... We ran right through it.", post=0.55, marks={"gate2": "gate", "ran1": "ran"}),
        dict(id="e3", text="Into a field. ... With one gate.", post=0.60, marks={"into1": "Into", "one2": "one"}),
        dict(id="s2", voice="sis105", text="There.", post=0.45, marks={"there2": "There"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="So I ran to the light. And it never got any closer. ... And then I found a path. It was very deep. ... It was mine.", pre=0.10, marks={"ran2": "ran", "never1": "never", "path1": "path", "deep1": "deep", "mine1": "mine"}),
        dict(id="got2", hold=2.6),
        dict(id="rw2", hold=1.7),
        dict(id="f1", text="Where? I said.", gain=1.5, post=0.30, marks={"where1": "Where"}),
        dict(id="s3", voice="sis105", text="There!", post=0.45, marks={"there3": "There"}),
        dict(id="f2", text="And then I looked at her shoes. ... They were still new. She had never touched the ground.", post=0.60, marks={"looked1": "looked", "still1": "still", "touch1": "touched"}),
        dict(id="f3", text="So I closed my eyes. And she steered.", post=0.40, marks={"closed1": "closed", "steer1": "steered"}),
        dict(id="s4", voice="sis105", text="Left. ... Left. ... No! Left!", gain=1.15, post=0.60, marks={"l1": "Left", "l2": "Left@2", "no1": "No", "l3": "Left@3"}),
        dict(id="g1", text="And then it was warm. And it smelled like soup.", post=0.60, marks={"warm1": "warm", "soup1": "soup"}),
        dict(id="g2", text="Mom put her to bed. And I took off my shoes. ... There was still some grass stuck to one of them.", post=0.75, marks={"bed1": "bed", "took1": "took", "still2": "still", "grass2": "grass"}),
        dict(id="h1", text="Our kitchen has one door. I came in through it.", post=0.80, marks={"kitchen1": "kitchen", "door1": "door", "came2": "came"}),
        dict(id="h2", text="And my sister's asleep.", gain=1.9, post=0.95, marks={"sister2": "sister's", "asleep1": "asleep"}),
        dict(id="tip", hold=0.08),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
