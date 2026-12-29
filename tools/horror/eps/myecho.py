"""Nightmare Minutes EP119, decision video: every echo comes back a little late, mine comes early. No gore, nobody is hurt.
Rule for the pictures: LILAC belongs only to the echo: to the rings in which it travels."""



EP = dict(
    slug="myecho", gap=0.55,
    say=[
        dict(id="x0", voice="ech119", text="Help!", pre=0.35, post=0.45, marks={"help0": "Help"}),
        dict(id="a1", text="That was my echo. ... I hadn't said that yet.", post=0.55, marks={"echo1": "echo", "yet1": "yet"}),
        dict(id="b1", text="In our valley, every echo comes back a second late. ... Mine comes early.", post=0.45, marks={"valley1": "valley", "late1": "late", "early1": "early"}),
        dict(id="b2", text="It started last summer. I took a deep breath. ... And the mountain said:", post=0.25, marks={"summer1": "summer", "breath1": "breath", "mountain1": "mountain"}),
        dict(id="x1", voice="ech119", text="Hello!", post=0.50, marks={"hello1": "Hello"}),
        dict(id="b3", text="By winter, it was a whole minute early. By last week, it was ten.", post=0.40, marks={"winter1": "winter", "minute1": "minute", "ten1": "ten"}),
        dict(id="b4", text="Whatever I'm going to shout, it already knows. And it's never been wrong.", post=0.50, marks={"knows1": "knows", "never1": "never"}),
        dict(id="o1", text="So this morning, when it called for help, I looked at my watch. ... I had ten minutes. What would you do?", post=0.45, marks={"called1": "called", "watch1": "watch", "ten2": "ten", "what1": "What"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="So I decided not to say it. I wrapped my scarf around my mouth. Twice.", pre=0.1, post=0.50, marks={"decided1": "decided", "scarf1": "scarf", "twice1": "Twice"}),
        dict(id="w2", text="And ten minutes later, I really needed help. ... And I couldn't call.", post=0.30, marks={"later1": "later", "needed1": "needed", "couldnt1": "couldn't"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="You can't ask an echo a question. It only says what I'm going to shout.", post=0.40, marks={"ask1": "ask", "only1": "only"}),
        dict(id="e2", text="So I made myself a promise. Whatever happens, I'll shout where I am.", post=0.55, marks={"promise1": "promise", "where1": "where"}),
        dict(id="e3", text="And the mountain said:", post=0.25, marks={"mountain2": "mountain"}),
        dict(id="x2", voice="ech119", text="Help! ... The old bridge!", post=0.60, marks={"help2": "Help", "bridge2": "bridge"}),
        dict(id="f1", text="I got there in eight minutes. The bridge was fine. There was nobody on it.", post=0.50, marks={"eight1": "eight", "fine1": "fine", "nobody1": "nobody"}),
        dict(id="f2", text="And then I saw my sister. She'd heard me, calling for help, from the old bridge. ... So she came running, to save me.", post=0.40,
             marks={"sister1": "sister", "heard1": "heard", "running1": "running", "save1": "save"}),
        dict(id="f3", text="Right onto the old bridge.", post=0.85, marks={"onto1": "onto", "bridge3": "bridge"}),
        dict(id="f4", text="I took a deep breath. ... What do you shout?", post=0.35, marks={"breath2": "breath", "what2": "What"}),
        dict(id="c2", hold=6.0),
        dict(id="s1", voice="sho119", text="Help! The old bridge!", pre=0.1, post=0.35, marks={"help3": "Help", "bridge4": "bridge"}),
        dict(id="w3", text="And that was exactly what she'd heard.", post=0.35, marks={"exactly1": "exactly"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="s2", voice="sho119", text="I'm fine! Go home!", post=0.55, marks={"imfine1": "fine", "home1": "home"}),
        dict(id="g1", text="And the bridge was empty. ... My echo had already said it. Ten minutes ago.", post=0.55, marks={"empty1": "empty", "already1": "already", "ago1": "ago"}),
        dict(id="g2", text="She was at home, eating cereal. She said she'd heard me on the mountain, shouting that I was fine. ... She thought that was weird.", post=0.65,
             marks={"cereal1": "cereal", "shouting1": "shouting", "weird1": "weird"}),
        dict(id="h1", text="So nobody ever called for help. ... But I heard it.", post=0.65, marks={"nobody2": "nobody", "iheard1": "heard"}),
        dict(id="h2", text="My echo is a whole day early now. Last night, it was very quiet. It said:", post=0.35, marks={"day1": "day", "night1": "night", "quiet1": "quiet"}),
        dict(id="x3", voice="wis119", text="Who's there?", post=0.80, marks={"who1": "Who's"}),
        dict(id="i1", text="I haven't said that yet.", post=1.30, marks={"havent1": "haven't"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
