"""Nightmare Minutes EP82, told: Every Cup in His Kitchen Is Upside Down (after the vodnik, the water man of Czech and Slovak millponds). No gore.
The first picture of the video is the last one: every cup stands right side up, but the green one."""



EP = dict(
    slug="cups", spoken={},
    say=[
        dict(id="a1", text="Don't turn over the green cup.", pre=0.45, post=0.40, marks={"dont": "Don't", "greencup": "green"}),
        dict(id="a2", text="When I started this job, they were all upside down.", post=0.60, marks={"started": "started", "allup": "all"}),
        dict(id="b1", text="I clean for the man at the old mill. ... He only has two rules.", post=0.40, marks={"clean": "clean", "mill": "mill", "rules": "rules"}),
        dict(id="m1", voice="mill", text="Never turn over a cup. ... And never light the stove.", post=0.55, marks={"never1": "Never", "stove1": "stove"}),
        dict(id="b2", text="He's nice. ... He even asked me my favorite color. ... Green.", post=0.55, marks={"nice": "nice", "color": "color", "mygreen": "Green"}),
        dict(id="b3", text="But his coat is always dripping. ... Just the one side. ... And it hasn't rained in weeks.", post=0.65, marks={"drips": "dripping", "side": "side", "rained": "rained"}),
        dict(id="c1", text="Last Friday, one of the cups was tapping.", post=0.75, marks={"friday": "Friday", "tapping": "tapping"}),
        dict(id="c2", text="So I put my ear on it.", post=0.65, marks={"ear": "ear"}),
        dict(id="k1", voice="cupboy", text="Is it morning yet?", post=1.00, marks={"morning1": "morning"}),
        dict(id="c3", text="I turned it over.", post=0.55, marks={"turned": "turned"}),
        dict(id="c4", text="Out came a bubble. ... It went out the window, across the pond, ... and straight to Mrs. Hale's house.", post=0.55, marks={"bubble": "bubble", "window": "window", "across": "across", "straight": "straight", "hale": "Hale's"}),
        dict(id="c5", text="Her son went swimming in nineteen eighty-one. ... She still leaves the light on.", post=1.00, marks={"son": "son", "still": "still", "lighton": "light"}),
        dict(id="d1", gain=1.55, text="That's who's in the cups.", post=0.70, marks={"who": "who's"}),
        dict(id="d2", text="And at the end of the shelf, there was a new one. ... Right side up. ... Green.", post=0.60, marks={"endshelf": "end", "newone": "new", "rightup": "Right", "green3": "Green"}),
        dict(id="m2", voice="mill", text="Do you like it?", post=0.80, marks={"like": "like"}),
        dict(id="e1", text="And then I remembered the other rule. ... So I lit the stove.", post=0.70, marks={"other": "other", "lit": "lit"}),
        dict(id="e2", text="His coat stopped dripping. ... And he got smaller. ... And smaller.", post=0.55, marks={"stopped": "stopped", "smaller1": "smaller", "smaller2": "smaller@2"}),
        dict(id="e3", text="So I did what you do with a spider.", post=0.95, marks={"spider": "spider"}),
        dict(id="f1", text="That night, I turned over all the others.", post=1.70, marks={"thatnight": "night", "others": "others"}),
        dict(id="f2", text="Now every cup in that kitchen is right side up. ... Except one.", post=0.85, marks={"every": "every", "except": "Except"}),
        dict(id="k2", voice="cupboy2", text="Is it morning yet?", post=0.10, marks={"morning2": "morning"}),
        dict(id="tip", hold=1.2),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
