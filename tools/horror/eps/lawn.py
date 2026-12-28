"""Nightmare Minutes EP103, a decision story: somebody crawls across the lawn in an old picture of our house, but only while nobody is looking. We never see him move either. No gore, nobody is taken, and he is never seen clearly.
Rule for the pictures: the picture is gray ink on gray paper. Yellow belongs to the pencil, and to whatever is drawn with it. Nothing else is yellow."""



EP = dict(
    slug="lawn", gap=0.66,
    say=[
        dict(id="a1", text="There's a picture of our house in the hall. ... And somebody is crawling across the lawn.", pre=0.40, post=0.50, marks={"pict1": "picture", "house1": "house", "hall1": "hall", "crawl1": "crawling", "lawn1": "lawn"}),
        dict(id="b1", text="He wasn't there on Monday. ... On Tuesday, there was a spot by the gate. ... On Wednesday, the spot had knees.", post=0.50, marks={"monday": "Monday", "tuesday": "Tuesday", "spot1": "spot", "gate1": "gate", "wednesday": "Wednesday", "knees": "knees"}),
        dict(id="b2", text="He only moves when nobody's looking. ... I went to brush my teeth. ... When I came back, he was past the apple tree.", post=0.55, marks={"only1": "only", "looking1": "looking", "teeth": "teeth", "back1": "back", "apple": "apple"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="I turned it to the wall. ... So now nobody was looking. ... When I turned it back, the lawn was empty. ... And our front door was open.", pre=0.10, post=0.45, marks={"turned1": "turned", "wall1": "wall", "nobody1": "nobody", "back2": "back", "empty1": "empty", "door1": "door", "open1": "open"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="I kept looking. ... For two whole hours, he didn't move a finger.", post=0.75, marks={"kept": "kept", "hours": "hours", "finger": "finger"}),
        dict(id="e2", text="Then I sneezed.", post=1.30, marks={"sneezed": "sneezed"}),
        dict(id="e3", text="He was at the door. ... And all I had was a pencil.", post=0.40, marks={"atdoor": "door", "pencil": "pencil"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", gain=1.35, text="I rubbed him out. ... And it worked. ... I can't see him anymore. ... I can only hear him.", pre=0.10, post=0.70, marks={"rubbed": "rubbed", "worked": "worked", "see1": "see", "hear1": "hear"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="f1", text="I drew a dog. ... And then I did the hardest part. ... I looked away.", post=0.95, marks={"drew": "drew", "dog1": "dog", "hardest": "hardest", "away1": "away"}),
        dict(id="f2", text="When I looked back, he was at the gate. ... I've never seen anybody crawl so fast.", post=0.55, marks={"back3": "back", "gate2": "gate", "never1": "never", "fast": "fast"}),
        dict(id="f3", text="There's just one problem. ... I can't draw dogs.", post=0.75, marks={"problem": "problem", "cant": "can't", "dogs": "dogs"}),
        dict(id="g1", text="This morning, the lawn in the picture was empty.", post=0.65, marks={"morning": "morning", "empty2": "empty"}),
        dict(id="m1", voice="mom103", text="Honey? ... What is that on our lawn?", post=2.60, marks={"honey": "Honey", "what1": "What", "lawn2": "lawn"}),
        dict(id="tip", hold=0.08),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
