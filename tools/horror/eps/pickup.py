"""Nightmare Minutes EP104, told: a boy sells all of his teeth to the tooth mouse, and pickup is on Friday. No gore, no tooth is ever pulled, nobody is hurt.
Rule for the pictures: ivory white belongs to teeth. Nothing else is white: paper is brown, sheets are blue, the piping is honey."""



EP = dict(
    slug="pickup", gap=0.66,
    say=[
        dict(id="a1", text="I asked the tooth mouse how much it would pay for all of them. ... And it paid.", pre=0.40, post=0.60, marks={"asked1": "asked", "all1": "all", "paid1": "paid"}),
        dict(id="b1", text="In our house, it isn't a fairy. ... It's a mouse.", post=0.45, marks={"fairy1": "fairy", "mouse1": "mouse"}),
        dict(id="b2", text="You put your tooth under the pillow. ... And in the morning, there's a coin.", post=0.45, marks={"put1": "put", "pillow1": "pillow", "morn1": "morning", "coin1": "coin"}),
        dict(id="b3", text="But I wanted a bike. ... So I wrote it a note.", post=1.35, marks={"wanted": "wanted", "bike1": "bike", "wrote1": "wrote", "note1": "note"}),
        dict(id="b4", text="And in the morning, I was rich.", post=0.75, marks={"morn2": "morning", "rich1": "rich"}),
        dict(id="b5", text="I had that bike for one whole day.", post=0.55, marks={"bike2": "bike", "whole1": "whole", "day1": "day"}),
        dict(id="c1", text="Then there was another note. ... It was very, very small.", post=0.45, marks={"another1": "another", "small1": "small"}),
        dict(id="m1", voice="mouse104", text="Dear Sir. Thank you for your teeth. ... We will pick them up on Friday.", post=0.60, marks={"dear1": "Dear", "teeth1": "teeth", "pick1": "pick", "friday1": "Friday"}),
        dict(id="c2", text="On Wednesday, the first one started to wobble. ... On Thursday, they all did.", post=1.25, marks={"wed1": "Wednesday", "first1": "first", "wobble1": "wobble", "thu1": "Thursday", "all2": "all"}),
        dict(id="d1", text="I tried to give the money back.", post=0.35, marks={"tried": "tried", "back1": "back"}),
        dict(id="m2", voice="mouse104", text="All sales are final.", post=0.60, marks={"sales1": "sales", "final1": "final"}),
        dict(id="d2", text="And then I saw a light in the wall. ... So I looked.", post=0.55, marks={"saw1": "saw", "light1": "light", "looked1": "looked"}),
        dict(id="d3", text="It was a palace. ... And it was made of every tooth that anybody ever lost.", post=0.50, marks={"palace1": "palace", "every1": "every", "lost1": "lost"}),
        dict(id="d4", text="Only one tower wasn't finished. ... They were waiting for me.", post=0.85, marks={"tower1": "tower", "waiting1": "waiting", "me1": "me"}),
        dict(id="e1", text="And on Friday night, they came.", post=1.10, marks={"friday2": "Friday", "came1": "came"}),
        dict(id="e2", text="They had my note with them. ... How much for all of them?", post=0.60, marks={"had1": "had", "note2": "note", "much1": "much", "all3": "all"}),
        dict(id="e3", text="And then I saw it. ... I never wrote whose.", post=0.80, marks={"saw2": "saw", "never1": "never", "whose1": "whose"}),
        dict(id="f1", text="Do you know how many things in a house have teeth?", post=0.40, marks={"things1": "things", "teeth2": "teeth"}),
        dict(id="f2", text="The combs. ... The saw. ... The rake. ... Every single zipper.", post=0.55, marks={"combs1": "combs", "saw3": "saw", "rake1": "rake", "zip1": "zipper"}),
        dict(id="f3", text="They took everything. ... And then they shook my hand.", post=0.75, marks={"took1": "took", "shook1": "shook", "hand1": "hand"}),
        dict(id="g1", text="Nothing in our house has teeth any more.", post=0.50, marks={"nothing1": "Nothing", "more1": "more"}),
        dict(id="gp1", voice="gramp104", text="Hash anybody sheen my teesh?", post=0.95, marks={"sheen1": "sheen", "teesh1": "teesh"}),
        dict(id="h1", text="And this morning, there was another note. ... And I hadn't even asked.", post=0.50, marks={"morn3": "morning", "another2": "another", "asked2": "asked"}),
        dict(id="m3", voice="mouse104", text="Dear Sir. ... How much for the rest of you?", post=0.95, marks={"dear3": "Dear", "much3": "much", "rest3": "rest"}),
        dict(id="tip", hold=0.08),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
