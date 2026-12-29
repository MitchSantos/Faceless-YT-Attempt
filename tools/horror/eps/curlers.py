"""Nightmare Minutes EP118, told: our hairdresser is very good, and you may only look at her in the mirror. No gore, nobody is hurt in the pictures.
Rule for the pictures: YELLOW belongs only to what lives in her curlers."""



EP = dict(
    slug="curlers", gap=0.55,
    say=[
        dict(id="a1", text="You can look at our hairdresser. ... But only in the mirror.", pre=0.30, post=0.40, marks={"look1": "look", "only1": "only", "mirror1": "mirror"}),
        dict(id="a2", text="It says so on the door.", post=0.55, marks={"door1": "door"}),
        dict(id="b1", text="She's new in town. And nobody has ever complained.", post=0.45, marks={"new1": "new", "nobody1": "nobody"}),
        dict(id="b2", text="She wears sunglasses, indoors. And she never takes out her curlers.", post=0.45, marks={"glasses1": "sunglasses", "curlers1": "curlers"}),
        dict(id="b3", text="And there's a pigeon on her windowsill, that hasn't moved since Tuesday. ... It's made of stone.", post=0.65, marks={"pigeon1": "pigeon", "tuesday1": "Tuesday", "stone1": "stone"}),
        dict(id="c1", text="On Saturday, it was our turn. Me, and my little brother.", post=0.40, marks={"turn1": "turn", "brother1": "brother"}),
        dict(id="c2", text="And if you know anything about hairdressers' chairs, you know that they spin.", post=0.50, marks={"chairs1": "chairs", "spin1": "spin"}),
        dict(id="d1", voice="med118", text="Eyes front, sweetheart.", post=0.50, marks={"front1": "front"}),
        dict(id="d2", text="So I looked at her in the mirror. She was nice. She asked about school. ... And then, one of her curlers yawned.", post=0.65,
             marks={"looked1": "looked", "nice1": "nice", "school1": "school", "yawned1": "yawned"}),
        dict(id="e1", text="My brother was spinning. Every time he came around, he went right past her face. But she had her glasses on.", post=0.50,
             marks={"spinning1": "spinning", "around1": "around", "past1": "past", "had1": "had"}),
        dict(id="e2", text="Then, she rinsed my hair. The water was really hot. ... And her glasses fogged up.", post=0.55, marks={"rinsed1": "rinsed", "hot1": "hot", "fogged1": "fogged"}),
        dict(id="e3", text="So she took them off.", post=0.70, marks={"off1": "off"}),
        dict(id="e4", text="And my brother, was still spinning.", post=0.55, marks={"still1": "still"}),
        dict(id="f1", text="I couldn't use my hands. You know those capes. ... So I used my foot.", post=0.90, marks={"hands1": "hands", "capes1": "capes", "foot1": "foot"}),
        dict(id="s1", voice="bro118", text="Again!", post=0.60, marks={"again1": "Again"}),
        dict(id="g1", text="She put her glasses back on. Very slowly.", post=0.35, marks={"back1": "back", "slowly1": "slowly"}),
        dict(id="d3", voice="med118", text="That was close, honey. ... The last one who turned around, is holding your coats.", post=0.95, marks={"close1": "close", "last1": "last", "coats1": "coats"}),
        dict(id="h1", text="When she was done, she held up a little mirror behind me. So I could see the back of my hair. ... And the back of hers.", post=0.35,
             marks={"done1": "done", "little1": "little", "myhair1": "my", "hers1": "hers"}),
        dict(id="h2", text="They all waved.", post=0.70, marks={"waved1": "waved"}),
        dict(id="i1", text="There's a statue in her front window. He's got a sword, and a shield, and the worst haircut I've ever seen.", post=0.40, gain=1.3,
             marks={"statue1": "statue", "sword1": "sword", "shield1": "shield", "haircut1": "haircut"}),
        dict(id="i2", text="She says, he's the only customer who ever complained.", post=0.60, marks={"says1": "says", "complained1": "complained"}),
        dict(id="i3", text="He even brought his own mirror. ... He just held it, the wrong way around.", post=1.10, marks={"own1": "own", "wrong1": "wrong"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
