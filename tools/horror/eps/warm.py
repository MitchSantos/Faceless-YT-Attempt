"""Nightmare Minutes EP70, told: Put Your Back to the Door (after the bannik, the spirit of the bathhouse in East Slavic folklore). No gore.
Clue for the eyes: the first hand is small and has a red thread round the wrist. The hand that touches my father and my sister is large and shaggy. The red thread is mine."""



EP = dict(
    slug="warm", spoken={},
    say=[
        dict(id="a1", text="You put your back to this door. ... And you wait for a hand.", pre=0.35, post=0.75, marks={"back": "back", "door1": "door", "wait1": "wait", "hand1": "hand"}),
        dict(id="b1", text="It's our old bathhouse. Something lives in there. We don't ask what.", post=0.45, marks={"old": "old", "lives": "lives", "ask": "ask"}),
        dict(id="b2", text="If the hand is warm, you'll have a good year. ... If it's cold, you won't.", post=0.45, marks={"ifwarm": "warm", "good": "good", "cold1": "cold", "wont": "won't"}),
        dict(id="c1", text="There's one rule. You don't turn around.", post=0.65, marks={"rule": "rule", "turn1": "turn"}),
        dict(id="d1", text="My dad went first.", post=0.95, marks={"dad": "dad", "first": "first"}),
        dict(id="p1", voice="pap", text="Warm!", post=0.60, marks={"pwarm": "Warm"}),
        dict(id="d2", text="Then my sister.", gain=1.5, post=0.80, marks={"sister": "sister"}),
        dict(id="n1", voice="nina", text="Warm! ... It tickles!", post=0.55, marks={"nwarm": "Warm", "tickles": "tickles"}),
        dict(id="d3", text="It leaves a black hand on your shirt. You get to keep it.", post=0.65, marks={"leaves": "leaves", "black": "black", "keep": "keep"}),
        dict(id="e1", text="Then it was my turn. I waited. ... And waited. ... Nobody touched me.", post=1.10, marks={"myturn": "turn", "waited": "waited", "waited2": "waited@2", "nobody": "Nobody"}),
        dict(id="e2", text="But they were all looking at me. So I said it anyway. ... Warm.", post=0.90, marks={"looking": "looking", "anyway": "anyway", "lied": "Warm"}),
        dict(id="f1", text="After that night, the bathhouse never got hot again. We burned a whole wall of firewood. ... It stayed cold.", post=0.55, marks={"after": "After", "never1": "never", "wall": "wall", "stayed": "stayed"}),
        dict(id="f2", text="And I was never cold again.", post=0.95, marks={"never2": "never", "again2": "again"}),
        dict(id="g1", text="In the spring, Mom hung my shirt in the sun. There was no hand on it. ... Not on the outside.", post=1.30, marks={"spring": "spring", "sun": "sun", "nohand": "no", "outside": "outside"}),
        dict(id="h1", text="He didn't touch me that night. ... He moved.", post=1.00, marks={"touch": "touch", "moved": "moved"}),
        dict(id="i1", text="And tonight, they're out there again, with their backs to the door. ... Somebody has to be the hand.", post=0.70, marks={"tonight": "tonight", "backs": "backs", "somebody": "Somebody", "be1": "be"}),
        dict(id="n2", voice="nina2", text="Warm!", post=0.20, marks={"last": "Warm"}),
        dict(id="tip", hold=1.1),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
