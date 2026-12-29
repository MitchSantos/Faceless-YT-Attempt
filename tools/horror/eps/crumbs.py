"""Nightmare Minutes EP116, told: a trail of breadcrumbs that nobody of us has laid, and what our grandpa does with birds. No gore, nobody is hurt.
Rule for the pictures: SCARLET belongs only to the rings: mine, my sister's, Grandpa's, and the ones on the birds."""



EP = dict(
    slug="crumbs", gap=0.55,
    say=[
        dict(id="a1", text="We ran out of breadcrumbs an hour ago. ... The trail keeps going.", pre=0.30, post=0.45, marks={"ran1": "ran", "hour1": "hour", "trail1": "trail", "going1": "going"}),
        dict(id="a2", text="And now, it's going around corners.", post=0.55, marks={"corner1": "corners"}),
        dict(id="b1", text="My sister says the birds eat them. That's how it goes in the story. ... But there are no birds. It's completely quiet.", post=0.50,
             marks={"sister1": "sister", "eat1": "eat", "story1": "story", "nobirds1": "But", "quiet1": "quiet"}),
        dict(id="b2", text="And every crumb is exactly one hop away from the last one.", post=0.60, marks={"every1": "every", "hop1": "hop"}),
        dict(id="c1", text="I know about crumbs. Our grandpa counts birds. He puts down crumbs, in a line. He puts up a box, on a stick. He ties a string to the stick. And then, he waits.", post=0.45,
             marks={"grandpa1": "grandpa", "line1": "line", "box1": "box", "string1": "string", "waits1": "waits"}),
        dict(id="c2", text="And when a bird walks in, he pulls. He weighs it. He measures it. He puts a little ring on its leg, with a number. And then, he lets it go.", post=0.50,
             marks={"walks1": "walks", "pulls1": "pulls", "weighs1": "weighs", "measures1": "measures", "ring1": "ring", "number1": "number", "lets1": "lets"}),
        dict(id="c3", text="It doesn't hurt. ... It just never knows why.", post=0.75, marks={"hurt1": "hurt", "why1": "why"}),
        dict(id="d1", text="So I should have known. When the trail ended, under a roof.", post=0.50, marks={"should1": "should", "ended1": "ended", "roof1": "roof"}),
        dict(id="d2", text="It wasn't a roof. ... It was cardboard.", post=0.60, marks={"wasnt1": "wasn't", "card1": "cardboard"}),
        dict(id="d3", text="And then, I saw the string.", post=2.10, marks={"saw1": "saw", "string2": "string"}),
        dict(id="e1", text="They weighed us. They measured us. My sister says they were very professional.", post=0.50, marks={"weighed1": "weighed", "measured1": "measured", "prof1": "professional"}),
        dict(id="e2", text="And then, they took off my boot, for the ring. ... And they stopped. And they all leaned in.", post=0.60, marks={"boot1": "boot", "ring2": "ring", "stopped1": "stopped", "leaned1": "leaned"}),
        dict(id="e3", text="Because I already had one.", post=0.90, marks={"already1": "already", "one1": "one"}),
        dict(id="e4", text="They read the number. They looked it up. ... And then they looked at me, the way Grandpa does, when one comes back.", post=0.85,
             marks={"read1": "read", "lookup1": "looked", "lookme1": "looked@2", "grandpa2": "Grandpa", "back1": "back"}),
        dict(id="f1", text="They let us go. And my sister has a number, too.", post=0.25, marks={"letgo1": "let", "too1": "too"}),
        dict(id="s1", voice="sis116", text="Four hundred and twelve!", post=0.35, marks={"four1": "Four"}),
        dict(id="f2", text="She tells everybody.", post=0.60, marks={"tells1": "tells"}),
        dict(id="g1", text="So I asked Grandpa about mine. He didn't say anything. ... He just rolled down his sock.", post=0.75, marks={"asked1": "asked", "didnt1": "didn't", "rolled1": "rolled", "sock1": "sock"}),
        dict(id="g2", text="He's number seven.", post=1.20, marks={"seven1": "seven"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
