"""Nightmare Minutes EP26, decision video: the rider who carries his own head, and the ring he can not cross (the Dullahan, Ireland; gold is what modern
retellings say he fears). Set: gloam.py."""
EP = dict(
    slug="headless",
    say=[
        dict(id="a1", text="That rider has no head. He's holding it up... so it can look for your grandpa.", pre=0.35, post=0.7, marks={"rider": "rider", "nohead": "no", "holding": "holding", "look": "look", "grandpa": "grandpa"}),
        dict(id="a2", text="For forty years, your grandpa never took off his gold ring. Not to wash. Not to sleep.", post=0.6, marks={"forty": "forty", "ring": "ring", "wash": "wash", "sleep": "sleep"}),
        dict(id="a3", text="This morning, a nurse did. For a scan. And you walked home with it.", post=0.7, marks={"nurse": "nurse", "scan": "scan", "walked": "walked"}),
        dict(id="a4", text="At sunset, the phone rings.", post=0.4, marks={"sunset": "sunset", "phone": "phone"}),
        dict(id="v1", text="Bring my ring back! Before dark. He can't cross gold!", voice="grampst", post=0.6, marks={"before": "before", "he": "He", "gold": "gold"}),
        dict(id="a5", text="So you run. The sun is going down. And behind you, every gate on the road falls open.", post=0.6, marks={"run": "run", "sun": "sun", "behind": "behind", "every": "every", "falls": "falls"}),
        dict(id="a6", text="He doesn't even look at you. He's looking at that window, up on the hill.", post=0.5, marks={"even": "even", "at": "at@2", "window": "window"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You jump the wall, and he rides right past you. And up on the hill, one window goes dark.", post=0.3, marks={"jump": "jump", "rides": "rides", "past": "past", "up": "up", "window1": "window", "dark": "dark"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="So you put the ring down, right in the middle of the road.", pre=1.7, post=0.5, marks={"put": "put", "down": "down", "middle": "middle"}),
        dict(id="b2", text="And the horse stops. He tries the left. He tries the right. He can't cross it.", post=0.8, marks={"stops": "stops", "left": "left", "right": "right", "cant": "can't"}),
        dict(id="b3", text="Then the head starts to talk. In your grandpa's voice.", post=0.5, marks={"head": "head", "talk": "talk", "in": "In"}),
        dict(id="v2", text="Good job, kid. Now bring me my ring.", voice="grampsh", post=0.6, marks={"now": "Now", "ring2": "ring"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You pick it up. And now there's nothing in his way.", post=0.4, marks={"pick": "pick", "nothing": "nothing"}),
        dict(id="got2", hold=2.3),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="So you don't move. And neither does he. All night.", pre=1.7, post=1.0, marks={"dont": "don't", "neither": "neither", "all": "All"}),
        dict(id="d2", text="When the sun comes up, he turns around. But first, he looks at you. And he says your name.", post=1.0, marks={"comes": "comes", "turns": "turns", "first": "first", "looks": "looks", "says": "says", "name": "name"}),
        dict(id="d3", text="You bring your grandpa his ring. And he puts it on your finger.", post=0.6, marks={"bring": "bring", "puts": "puts", "finger": "finger"}),
        dict(id="v3", text="I did the same for your grandma. He wants you now. Never take it off.", voice="gramps", post=0.7, marks={"same": "same", "wants": "wants", "never": "Never"}),
        dict(id="d4", text="And now you know why he never did.", post=1.9, marks={"why": "why"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
