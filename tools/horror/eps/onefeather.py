"""Nightmare Minutes EP114, told: my brother touched the golden goose, and nobody who wants him back can let go. No gore, nobody is hurt.
Rule for the pictures: GOLD belongs only to the goose: her feathers, her light, her one loose feather."""



EP = dict(
    slug="onefeather", gap=0.55,
    say=[
        dict(id="a1", gain=1.25, text="My brother touched the golden goose. ... Don't touch my brother.", pre=0.30, post=0.45, marks={"touched1": "touched", "goose1": "goose", "dont1": "Don't"}),
        dict(id="a2", text="He only wanted one feather. And now, he can't let go.", post=0.50, marks={"only1": "only", "feather1": "feather", "go1": "go"}),
        dict(id="b1", text="So Mom pulled him. ... And then, Mom couldn't let go.", post=0.45, marks={"mom1": "Mom", "pulled1": "pulled", "mom2": "Mom@2"}),
        dict(id="b2", text="Then Dad. Then the mailman. Then the whole swim team.", post=0.55, marks={"dad1": "Dad", "mail1": "mailman", "swim1": "swim"}),
        dict(id="c1", text="By Friday, the line was a mile long. And the goose just kept walking.", post=0.55, marks={"friday1": "Friday", "mile1": "mile", "kept1": "kept"}),
        dict(id="c2", text="I walked next to them. I brought them soup. And I never touched anyone.", post=0.50, marks={"next1": "next", "soup1": "soup", "never1": "never"}),
        dict(id="s1", voice="bro114", text="Come on. Just pull me. One time.", post=0.55, marks={"come1": "Come", "pull1": "pull", "time1": "time"}),
        dict(id="d1", text="And I wanted to. So badly. ... And that's when I saw it.", post=0.45, marks={"want1": "wanted", "badly1": "badly", "saw1": "saw"}),
        dict(id="d2", text="My brother wanted the feather. Mom wanted my brother. Dad wanted Mom.", post=0.45, marks={"bwant1": "brother", "mwant1": "Mom", "dwant1": "Dad"}),
        dict(id="d3", text="The goose wasn't holding anybody. ... You only stick if you want something.", post=0.55, marks={"hold1": "holding", "stick1": "stick", "some1": "something"}),
        dict(id="d4", text="And I wanted my brother back. More than anything. ... So I could never touch him.", post=0.75, marks={"back1": "back", "more1": "More", "could1": "could"}),
        dict(id="e1", text="On Sunday, we came past a house with a girl in the window. ... She had never laughed. Not once in her life.", post=0.45,
             marks={"sunday1": "Sunday", "girl1": "girl", "laughed1": "laughed", "once1": "once"}),
        dict(id="e2", text="And she looked down. At a mile of people in pajamas. ... Behind a goose.", post=0.60, marks={"down1": "down", "pajama1": "pajamas", "behind1": "Behind"}),
        dict(id="e3", gain=1.15, text="And she laughed.", post=1.30, marks={"laughed2": "laughed"}),
        dict(id="f1", text="And then, the mailman laughed. And Dad. And Mom. All the way down the line.", post=0.50, marks={"mail2": "mailman", "dad2": "Dad", "mom3": "Mom", "way1": "way"}),
        dict(id="f2", text="And you can't want anything while you're laughing.", post=0.70, marks={"cant1": "can't", "while1": "while"}),
        dict(id="f3", text="They let go.", post=1.00, marks={"let1": "let"}),
        dict(id="g1", text="And my brother fell over backwards. With empty hands.", post=1.10, marks={"fell1": "fell", "empty1": "empty"}),
        dict(id="h1", gain=1.25, text="That was a week ago. Nobody knows where the goose went.", post=0.45, marks={"week1": "week", "nobody1": "Nobody"}),
        dict(id="h2", gain=1.55, text="I do. ... It's in our yard. And it really is beautiful.", post=0.60, marks={"do1": "do", "yard1": "yard", "beaut1": "beautiful"}),
        dict(id="h3", text="I don't want the goose. ... I only want one feather.", post=0.75, marks={"want2": "want", "one1": "one"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
