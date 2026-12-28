"""Nightmare Minutes EP110, told: the man who told a giant that his name was Nobody, and never got his own name back.
Rule for the pictures: SEA GREEN belongs to whoever is Nobody (his sweater, the light in his windows). Everything else is brick, apricot, cream and brown."""



EP = dict(
    slug="nobody", gap=0.55,
    say=[
        dict(id="a1", text="Nobody lives in the house next door. ... He waved at me this morning.", pre=0.30, post=0.35, marks={"lives1": "lives", "house1": "house", "next1": "door", "waved1": "waved"}),
        dict(id="a2", text="That's his name.", post=0.55, marks={"name1": "name"}),
        dict(id="b1", text="Nobody likes my trumpet. ... He claps.", post=0.45, marks={"likes1": "likes", "trump1": "trumpet", "claps1": "claps"}),
        dict(id="b2", text="Nobody came to my birthday. ... He had three pieces of cake.", post=0.60, marks={"came1": "came", "birth1": "birthday", "three1": "three", "cake1": "cake"}),
        dict(id="o1", text="He told me how he got that name. A long time ago, he was stuck in a cave, with a giant. And the giant asked him who he was.", post=0.25,
             marks={"told1": "told", "long1": "long", "cave1": "cave", "giant1": "giant", "asked1": "asked"}),
        dict(id="n1", voice="nob110", text="Nobody.", post=0.40, marks={"said1": "Nobody"}),
        dict(id="o2", text="So when all the giant's cheese was gone, and he yelled, and the other giants came running, and asked him who took it,", post=0.20,
             marks={"cheese1": "cheese", "yelled1": "yelled", "others1": "other", "took1": "took"}),
        dict(id="n2", voice="gia110", text="NOBODY!", post=0.35, marks={"roar1": "NOBODY"}),
        dict(id="o3", text="they went back to bed.", post=0.55, marks={"bed1": "bed"}),
        dict(id="o4", text="Best trick in the world. ... But then he got home. And he knocked. And they asked him who was there.", post=0.40,
             marks={"trick1": "trick", "home1": "home", "knock1": "knocked", "there1": "there"}),
        dict(id="n3", voice="nob110", text="Nobody.", post=1.25, marks={"said2": "Nobody"}),
        dict(id="o5", text="He says you can't give a name like that back. Somebody has to take it.", post=0.60, marks={"back1": "back", "somebody1": "Somebody", "take1": "take"}),
        dict(id="d1", text="Then, last week, I broke my dad's favorite cup.", post=0.40, marks={"broke1": "broke", "cup1": "cup"}),
        dict(id="v1", voice="dad110", text="Who did this?", post=0.35, marks={"who1": "Who"}),
        dict(id="d2", text="And I said, ... Nobody.", post=1.00, marks={"isaid1": "said", "nobody1": "Nobody"}),
        dict(id="d3", text="But I did it. So if I did it, and Nobody did it, ... then", post=1.00, marks={"idid1": "did", "ifi1": "did@2", "nodid1": "Nobody", "then1": "then"}),
        dict(id="e1", text="He left that same night. ... He was singing.", post=0.50, marks={"left1": "left", "sing1": "singing"}),
        dict(id="e2", text="And at dinner, there were only three plates. My mom looked right at me, and said,", post=0.25, marks={"dinner1": "dinner", "plates1": "plates", "looked1": "looked"}),
        dict(id="v2", voice="mom110", text="Is somebody sitting there?", post=0.35, marks={"sit1": "sitting"}),
        dict(id="v3", voice="dad110", text="Nobody.", post=0.80, marks={"dadno1": "Nobody"}),
        dict(id="f1", text="So now I live next door. Nobody tells me when to go to bed. ... Nobody misses my mom. ... Every night.", post=0.80,
             marks={"live2": "live", "bed2": "bed", "misses1": "misses", "every1": "Every"}),
        dict(id="g1", text="And then I got it. It's the same trick, only backwards. So I ran home, and I knocked.", post=0.30, marks={"gotit1": "got", "backw1": "backwards", "ran1": "ran", "knock2": "knocked"}),
        dict(id="v4", voice="dad110", text="Who's there?", post=0.30, marks={"whos1": "Who's"}),
        dict(id="g2", text="It's me. ... I broke the cup.", post=0.40, marks={"me1": "me", "broke2": "broke"}),
        dict(id="v5", voice="dad110", text="There you are!", post=0.70, marks={"youare1": "There"}),
        dict(id="h1", text="So now the house next door is empty. Really empty. ... But my little sister just broke the lamp.", post=0.35,
             marks={"empty1": "empty", "really1": "Really", "sister1": "sister", "lamp1": "lamp"}),
        dict(id="v6", voice="mom110", text="Who did this?", post=0.10, marks={"who2": "Who"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
