"""Nightmare Minutes EP112, told: my sister never gets out of bed, and every morning her shoes are worn through.
Rule for the pictures: RASPBERRY belongs only to what is being worn out (her dancing shoes, the wheels of my skates). Upstairs is cream, moss and wood; below is silver, ink and candle light."""



EP = dict(
    slug="wornout", gap=0.55,
    say=[
        dict(id="a1", text="My sister never gets out of bed at night. ... And every morning, her shoes are worn through.", pre=0.30, post=0.35, marks={"never1": "never", "bed1": "bed", "shoes1": "shoes", "worn1": "worn"}),
        dict(id="a2", text="These are from Monday.", post=0.50, marks={"these1": "These", "monday1": "Monday"}),
        dict(id="b1", text="We share a room. But every night, she hums me a song, and I'm asleep before it ends.", post=0.40,
             marks={"room1": "room", "hums1": "hums", "asleep1": "asleep", "ends1": "ends"}),
        dict(id="b2", text="So one night, I wore earmuffs.", post=0.60, marks={"earm1": "earmuffs"}),
        dict(id="o1", text="She knocked on her bed. Three times. ... And it went down. With her in it.", post=0.35, marks={"knock1": "knocked", "three1": "Three", "went1": "went", "with1": "With"}),
        dict(id="o2", text="So I jumped.", post=0.70, marks={"jump1": "jumped"}),
        dict(id="o3", text="We went past the kitchen. And the cellar. And then, there were trees. Silver ones.", post=0.45,
             marks={"kitch1": "kitchen", "cellar1": "cellar", "trees1": "trees", "silver1": "Silver"}),
        dict(id="o4", text="And then, water. And her bed just floated.", post=0.40, marks={"water1": "water", "float1": "floated"}),
        dict(id="s1", voice="sis112", text="It's heavier tonight.", post=0.40, marks={"heavy1": "heavier"}),
        dict(id="o5", text="It wasn't the only one.", post=0.80, marks={"only1": "only"}),
        dict(id="p1", text="On the other side, there was music. And they were already waiting.", post=0.45, marks={"other1": "other", "music1": "music", "wait1": "waiting"}),
        dict(id="p2", text="They've been dancing for so long, they wore out their shoes. ... And then they wore out their feet.", post=0.70,
             marks={"long1": "long", "wore1": "wore", "wore2": "wore@2", "feet1": "feet"}),
        dict(id="p3", text="I asked her why she does it.", post=0.25, marks={"asked1": "asked"}),
        dict(id="s2", voice="sis112", text="If nobody comes down to dance, ... they come up.", post=0.45, marks={"nobody1": "nobody", "up1": "up"}),
        dict(id="s3", voice="sis112", text="And never let your shoes wear through before three.", post=0.35, marks={"never2": "never", "through1": "through"}),
        dict(id="p4", text="I asked what happens then. She looked at where their feet used to be.", post=0.70, marks={"asked2": "asked", "looked1": "looked", "used1": "used"}),
        dict(id="q1", text="The next day, my sister fell off her bike.", post=0.45, marks={"next1": "next", "fell1": "fell"}),
        dict(id="q2", text="So that night, her bed stayed up here. And at midnight, somebody knocked. Three times.", post=1.75,
             marks={"stay1": "stayed", "midn1": "midnight", "some1": "somebody", "three2": "Three"}),
        dict(id="q3", text="From below.", post=0.70, marks={"below1": "below"}),
        dict(id="r1", text="My shoes would be gone by one o'clock. ... But shoes wear out. Wheels don't.", post=0.80,
             marks={"gone1": "gone", "out1": "out", "wheels1": "Wheels"}),
        dict(id="r2", text="They had never seen wheels. ... One of them held on to me. Then the next one. Then all of them.", post=0.80,
             marks={"seen1": "seen", "held1": "held", "next2": "next", "all1": "all"}),
        dict(id="r3", text="By one, they were dizzy. By two, they sat down. For the first time in three hundred years.", post=0.55,
             marks={"dizzy1": "dizzy", "two1": "two", "sit1": "sat", "first1": "first", "years1": "years"}),
        dict(id="r4", text="And at three, the tall one bowed.", post=0.30, marks={"three3": "three", "bowed1": "bowed"}),
        dict(id="t1", voice="tall112", text="Tomorrow?", post=0.70, marks={"tomo1": "Tomorrow"}),
        dict(id="u1", text="That was last week. My sister sleeps all night now. Her shoes look great.", post=0.45, marks={"week1": "week", "sleeps1": "sleeps", "great1": "great"}),
        dict(id="u2", text="My skates had eight wheels. ... Now they have three.", post=0.65, marks={"skates1": "skates", "eight1": "eight", "now1": "Now", "left1": "three"}),
        dict(id="u3", text="What should I wear tomorrow?", post=0.35, marks={"wear1": "wear", "tomo2": "tomorrow"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
