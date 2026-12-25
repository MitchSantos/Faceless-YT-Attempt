"""Nightmare Minutes EP64, told: Every Friday Night, My Brothers Lock Me in the Barn (after the lobizon of Argentina, the seventh son). No gore.
Clue for the eyes: at sunset seven men cross the yard, and six of the long shadows on the barn have ears."""



EP = dict(
    slug="barn", spoken={},
    say=[
        dict(id="a1", text="Every Friday night, my brothers lock me in the barn.", pre=0.40, post=0.40, marks={"night": "night", "lock": "lock"}),
        dict(id="a2", text="It's okay. ... They do it because they love me.", post=0.70, marks={"love": "love"}),
        dict(id="b1", text="I'm the seventh son. Six older brothers, no sisters.", post=0.45, marks={"six": "Six"}),
        dict(id="b2", text="And out here, everyone knows what happens to the seventh son. ... On Friday nights, he turns into a wolf.", post=0.60, marks={"everyone": "everyone", "friday": "On", "wolf": "wolf"}),
        dict(id="b3", text="That's why the president is my godfather. ... I'm serious. We have the medal.", post=0.65, marks={"president": "president", "serious": "I'm", "medal": "medal"}),
        dict(id="c1", text="So every Friday, at sunset, they walk me across the yard.", post=0.45, marks={"sunset": "sunset"}),
        dict(id="s1", voice="juan", text="Whatever you hear tonight ... don't open this door.", post=0.50, marks={"hear": "hear", "dont": "don't"}),
        dict(id="c2", text="He locks his side. ... And he makes me lock mine.", post=0.75, marks={"his": "his", "mine": "And"}),
        dict(id="d1", text="I never remember anything. I fall asleep, I wake up, and one of our sheep is gone.", post=0.50, marks={"asleep": "asleep", "wake": "wake", "sheep": "sheep"}),
        dict(id="d2", text="At breakfast, nobody says a word. ... Nobody's even hungry. ... Except me.", post=0.75, marks={"word": "word", "hungry": "Nobody's", "except": "Except"}),
        dict(id="e1", text="Last Friday, I wanted to see it. ... So I filmed myself. All night.", post=0.55, marks={"see": "see", "filmed": "So", "all": "All"}),
        dict(id="e2", text="Nine hours. ... I snore. ... I steal the dog's blanket.", post=0.55, marks={"snore": "snore", "steal": "steal"}),
        dict(id="e3", text="I don't turn into anything.", post=0.70, marks={"turn": "turn"}),
        dict(id="f1", text="I was so happy, I ran out to tell them.", post=0.55, marks={"happy": "happy", "ran": "ran"}),
        dict(id="f2", text="And then I saw the other side of the door.", post=0.35, marks={"other": "other"}),
        dict(id="door", hold=2.2),
        dict(id="g1", text="They were never keeping me in.", post=0.70, marks={"never": "never"}),
        dict(id="s2", voice="juan", text="You're up early, little brother. ... Hungry?", post=1.00, marks={"eat": "Hungry"}),
        dict(id="h1", text="It's Friday again. ... I put a second lock on the door. ... On my side.", post=0.90, marks={"again": "again", "second": "second", "side": "On"}),
        dict(id="s3", voice="juan2", text="It's morning, little brother. ... You can open up now.", post=0.45, marks={"open": "You"}),
        dict(id="tip", hold=2.6),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
