"""Nightmare Minutes EP113, decision video: a covered bridge, a troll, and a sentence that every child has said for two hundred years. No gore, nobody is eaten, nobody is hurt.
Rule for the pictures: TURQUOISE belongs only to whoever our words have called: the eyes, the bell and the breath of Somebody Bigger."""



EP = dict(
    slug="bigger", gap=0.55,
    say=[
        dict(id="a1", text="There's a troll under our bridge. ... And there's only one way to get across.", pre=0.30, post=0.45, marks={"troll1": "troll", "bridge1": "bridge", "across1": "across"}),
        dict(id="a2", text="You stop in the middle. And you say, don't take me. Somebody bigger is coming behind me.", post=0.55,
             marks={"middle1": "middle", "dont1": "don't", "somebody1": "Somebody", "behind1": "behind"}),
        dict(id="b1", text="And he lets you go. ... But you never turn around.", post=0.50, marks={"lets1": "lets", "never1": "never", "turn1": "turn"}),
        dict(id="b2", text="My mom said it. My grandpa said it. For two hundred years, somebody bigger was coming.", post=0.45,
             marks={"mom1": "mom", "grandpa1": "grandpa", "years1": "years", "coming1": "coming"}),
        dict(id="b3", text="Nobody ever came.", post=0.60, marks={"ever1": "ever"}),
        dict(id="o1", text="Last night, I said it. ... And something stepped onto the bridge. Behind me.", post=0.55, marks={"night1": "night", "said1": "said", "step1": "stepped", "behind2": "Behind"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="So I ran. ... It took me forty steps. ... It took him one.", pre=0.1, post=0.50, marks={"ran1": "ran", "forty1": "forty", "one1": "one"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="So I climbed over the side, and hid under the bridge. ... Next to the troll.", post=0.45, marks={"climbed1": "climbed", "hid1": "hid", "next1": "Next"}),
        dict(id="e2", text="He was hiding, too.", post=0.55, marks={"hiding1": "hiding"}),
        dict(id="v1", voice="tro113", text="You said it.", post=0.45, marks={"yousaid1": "You"}),
        dict(id="v2", voice="tro113", text="All of you said it. Two hundred years of somebody bigger. ... Where did you think he would come from?", post=0.50,
             marks={"all1": "All", "two1": "Two", "where1": "Where", "come1": "come"}),
        dict(id="f1", text="And then it stopped. Right above us.", post=0.45, marks={"stopped1": "stopped", "above1": "above"}),
        dict(id="v3", voice="big113", text="Who's that, hiding under my bridge?", post=0.55, marks={"who1": "Who's", "my1": "my"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="So I said, don't take us. Somebody bigger is coming behind us. ... And then there were two.", pre=0.1, post=0.55,
             marks={"take2": "take", "bigger2": "bigger", "then1": "then", "two2": "two"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="g1", text="So I said, don't take us. Somebody smaller is coming.", post=0.45, marks={"dont3": "don't", "smaller1": "smaller"}),
        dict(id="g2", text="And the steps got quieter. ... And quieter. ... Trip, trap. Trip, trap.", post=0.55, marks={"quieter1": "quieter", "quieter2": "quieter@2", "trip1": "Trip", "trip2": "Trip@2"}),
        dict(id="g3", text="And he looked over the edge.", post=1.70, marks={"looked1": "looked", "edge1": "edge"}),
        dict(id="h1", text="He was only ever as big as we said he was.", post=0.55, marks={"only1": "only", "big1": "big"}),
        dict(id="h2", text="And the troll hadn't eaten in two hundred years. ... Because of us.", post=0.50, marks={"eaten1": "eaten", "because1": "Because"}),
        dict(id="i1", text="So now, we say it like this. Don't take me. ... Somebody with a sandwich is coming behind me.", post=0.45,
             marks={"now1": "now", "dont4": "Don't", "sand1": "sandwich"}),
        dict(id="i2", text="And somebody always is.", post=0.55, marks={"always1": "always"}),
        dict(id="j1", text="This morning, my little brother went across, all by himself. ... I asked him what he said.", post=0.35, marks={"morning1": "morning", "brother1": "brother", "himself1": "himself", "asked1": "asked"}),
        dict(id="v4", voice="bro113", text="A dragon.", post=1.15, marks={"dragon1": "dragon"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
