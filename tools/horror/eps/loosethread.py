"""Nightmare Minutes EP109, decision video: never pull a loose thread. No gore, nobody is hurt, and whatever is at the other end is only ever seen by its sleeves.
Rule for the pictures: MUSTARD YELLOW is the wool of my sweater, wherever it goes."""



EP = dict(
    slug="loosethread", gap=0.55,
    say=[
        dict(id="a1", text="I pulled a loose thread on my sweater. ... It pulled back.", pre=0.35, post=0.50, marks={"pulled1": "pulled", "sweater1": "sweater", "back1": "back"}),
        dict(id="b1", text="It goes across my room. Down the stairs. And out through the mail slot.", post=0.45, marks={"room1": "room", "stairs1": "stairs", "slot1": "slot"}),
        dict(id="b2", text="And my sweater's getting shorter. ... That's one sleeve.", post=0.75, marks={"short1": "shorter", "one1": "one"}),
        dict(id="b3", text="That's two.", post=0.50, marks={"two1": "two"}),
        dict(id="o1", text="There's an old story from Japan, about a man who sat down by a waterfall. A little spider came out of the water, put a thread around his foot, and went back in.", post=0.40,
             marks={"old1": "old", "man1": "man", "fall1": "waterfall", "spider1": "spider", "foot1": "foot", "in1": "in"}),
        dict(id="o2", text="Then it came out again, with another one. And another one. ... He thought it was cute.", post=0.45, marks={"again1": "again", "another1": "another", "cute1": "cute"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="So I cut it. ... And everything went quiet. Do you know what a spider does, when a thread breaks? ... It comes to fix it.", pre=0.1, post=0.45,
             marks={"cut1": "cut", "quiet1": "quiet", "breaks1": "breaks", "fix1": "fix"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="I tied it to the couch. ... Goodbye, couch.", post=0.60, marks={"tied1": "tied", "couch1": "couch", "bye1": "Goodbye"}),
        dict(id="e2", text="That's what the man did. He tied his thread to a tree stump. And the whole stump went into the water. And then, something down there said,", post=0.25,
             marks={"did1": "did", "stump1": "stump", "whole1": "whole", "down1": "down", "said1": "said"}),
        dict(id="v1", voice="weave109", text="Clever.", post=0.80, marks={"clever1": "Clever"}),
        dict(id="e3", text="That wasn't the story. ... That was the mail slot.", post=0.50, marks={"wasnt1": "wasn't", "slot2": "slot"}),
        dict(id="e4", text="And then there were more of them. One on the lamp. One on the fridge. One on my brother.", post=0.40, marks={"more1": "more", "lamp1": "lamp", "fridge1": "fridge", "bro1": "brother"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="So we held on. All four of us. And we pulled, and we pulled, and we won! ... So now it's here.", pre=0.1, post=0.45, marks={"held1": "held", "four1": "four", "pulled2": "pulled", "won1": "won", "here1": "here"}),
        dict(id="got2", hold=2.4),
        dict(id="rw2", hold=1.7),
        dict(id="f1", text="I tied them all together. This end, to that end. ... So now, whenever it pulls, it's pulling on itself.", post=0.40, marks={"tied2": "tied", "end1": "end", "when1": "whenever", "itself1": "itself"}),
        dict(id="v2", voice="weave109", text="Clever! ... Clever! ... Clever!", post=0.45, marks={"clever2": "Clever"}),
        dict(id="g1", text="It's been at it all week.", post=0.55, marks={"week1": "week"}),
        dict(id="g2", text="Mom got me a new sweater. ... It has a loose thread. And I know. I know. But", post=0.02, marks={"new1": "new", "loose1": "loose", "know1": "know", "but1": "But"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
