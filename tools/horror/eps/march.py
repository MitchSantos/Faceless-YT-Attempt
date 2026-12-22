"""Nightmare Minutes EP22, decision: This One Is Mine (the Night Marchers, Hawaii). No gore; nobody is hurt on screen.
Hawaiian belief, told with respect: the huaka'i po, a procession of old warriors with torches, drums and conch shells, still walks its paths at night.
Do not look, lie down; and if one of your own family walks with them, you are safe. The camper, the grandmother's voice and the flower are ours."""

EP = dict(
    slug="march", look="lava", choices=[dict(id="c1", title="WHAT DO YOU DO?", a="RUN", b="LIE FACE DOWN", wrong="a", rewind="rw1", again="b1-0.15"),
                                        dict(id="c2", title="WHAT DO YOU DO?", a="LOOK AT HER", b="KEEP YOUR EYES SHUT", wrong="a", rewind="rw2", again="d1-0.15")],
    say=[
        dict(id="a1", text="If you ever hear drums on a beach in Hawaii, late at night... do not look up.", pre=0.35, post=0.6, marks={"drums": "drums", "beach": "beach", "late": "late", "donot": "do"}),
        dict(id="a2", text="You're camping by yourself, on the beach where your grandma grew up. And around midnight, you hear a shell horn.", post=0.8, marks={"camping": "camping", "grandma": "grandma", "midnight": "midnight", "horn": "horn"}),
        dict(id="a3", text="Then you see torches. A long line of them, coming down the mountain. And none of them leave a footprint.", post=0.6, marks={"torches": "torches", "line": "line", "none": "none", "footprint": "footprint"}),
        dict(id="a4", text="The Night Marchers. Old warriors, still walking the same path. And your tent is right on it.", post=0.5, marks={"warriors": "warriors", "path": "path", "tent": "tent"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You run. But they were never behind you.", post=0.3, marks={"run": "run", "never": "never"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="So you do what your grandma taught you. You lie face down in the sand. You shut your eyes. And the drums get closer.", pre=1.7, post=0.7, marks={"taught": "taught", "lie": "lie", "shut": "shut", "closer": "closer"}),
        dict(id="b2", text="And then they stop. Right next to you.", post=0.9, marks={"stop": "stop", "next": "next"}),
        dict(id="v1", text="This one saw us.", voice="chief", post=0.9),
        dict(id="b3", text="And then somebody else speaks. And you know that voice.", post=0.6, marks={"else": "else", "know": "know"}),
        dict(id="v2", text="No. This one is mine.", voice="tutu", post=0.8),
        dict(id="b4", text="It's your grandma. She died when you were ten.", post=0.5, marks={"its": "grandma", "died": "died"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You look up, just to see her one more time. And she's crying. Because now, you have to come with her.", post=0.4, marks={"look": "look", "crying": "crying", "because": "because", "come": "come"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="So you keep your eyes shut. And a hand touches your hair, just once.", pre=1.7, post=1.0, marks={"keep": "keep", "hand": "hand", "once": "once"}),
        dict(id="d2", text="Then the drums start again. And they walk on, into the sea.", post=0.8, marks={"start": "start", "walk": "walk", "sea": "sea"}),
        dict(id="d3", text="In the morning, there isn't one footprint on that beach. Except for two... right next to where you were lying.", post=2.6, marks={"morning": "morning", "isnt": "isn't", "except": "Except", "two": "two", "right": "right"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)
