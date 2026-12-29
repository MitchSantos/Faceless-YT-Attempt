"""Nightmare Minutes EP115, decision video: a small wooden hand, three wishes, and a note about the last owner. No gore, nobody is hurt.
Rule for the pictures: COBALT BLUE belongs only to the rain and to every kind of water that comes from it."""



EP = dict(
    slug="threefingers", gap=0.55,
    say=[
        dict(id="a1", text="This hand grants three wishes. ... The last owner used his third one to forget the first two.", pre=0.30, post=0.45,
             marks={"hand1": "hand", "three1": "three", "last1": "last", "forget1": "forget"}),
        dict(id="b1", text="That's what the note says. ... They were on my desk this morning. I don't know who put them there.", post=0.45, marks={"note1": "note", "desk1": "desk", "who1": "who"}),
        dict(id="b2", text="Three fingers up. Three wishes left.", post=0.50, marks={"up1": "up", "left1": "left"}),
        dict(id="o1", text="It was raining. And I had a game at noon. ... So, what would you wish for?", post=0.45, marks={"rain1": "raining", "game1": "game", "what1": "what"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", gain=1.25, text="So I wished for a million dollars. ... And I got it. ... In pennies.", pre=0.1, post=0.35, marks={"million1": "million", "got01": "got", "penny1": "pennies"}),
        dict(id="w2", text="That's two hundred and fifty tons.", post=0.30, marks={"tons1": "tons"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="So I wished for no more rain. ... And it stopped. Before I'd even finished.", post=0.45, marks={"nomore1": "more", "stopped1": "stopped", "before1": "Before"}),
        dict(id="e2", text="We won. Best day of my life.", post=0.60, marks={"won1": "won", "best1": "Best"}),
        dict(id="e3", text="That was in March. ... Now, it's October. And it hasn't rained since.", post=0.50, marks={"march1": "March", "october1": "October", "since1": "since"}),
        dict(id="e4", text="The lake is gone. The birds are gone. And everybody keeps looking up.", post=0.55, marks={"lake1": "lake", "birds1": "birds", "look1": "looking"}),
        dict(id="f1", text="So I took it out again. Two fingers left.", post=0.45, marks={"took1": "took", "two1": "Two"}),
        dict(id="c2", hold=6.0),
        dict(id="w3", gain=1.2, text="So I wished for rain. ... And it rained. And it rained. ... And it forgot how to stop.", pre=0.1, post=0.35,
             marks={"wished3": "wished", "rained1": "rained", "rained2": "rained@2", "forgot1": "forgot"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="g1", text="So I wished that I had never made a wish. ... And it was that morning again. And it was raining.", post=0.45, marks={"made1": "made", "again1": "again", "rain2": "raining"}),
        dict(id="g2", text="I have never been so happy to miss a game.", post=0.80, marks={"happy1": "happy", "miss1": "miss"}),
        dict(id="h1", text="But I still knew. ... Every night, I lay awake, and listened. In case it stopped.", post=0.60, marks={"still1": "still", "night1": "night", "listen1": "listened", "case1": "case"}),
        dict(id="h2", text="And I had one finger left.", post=0.55, marks={"one1": "one"}),
        dict(id="h3", text="But first, I wrote a note. To warn the next owner.", post=1.70, marks={"first1": "first", "wrote1": "wrote", "warn1": "warn"}),
        dict(id="i1", text="This hand grants three wishes. ... The last owner used his third one to forget the first two.", post=0.45,
             marks={"hand2": "hand", "last2": "last", "forget2": "forget"}),
        dict(id="i2", text="They were on my desk this morning. ... I don't know who put them there.", post=0.75, marks={"desk2": "desk", "who2": "who"}),
        dict(id="j1", text="It's funny, though. ... That looks like my handwriting.", post=0.95, marks={"funny1": "funny", "mine1": "handwriting"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
