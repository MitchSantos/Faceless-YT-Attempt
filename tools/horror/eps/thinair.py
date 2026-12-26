"""Nightmare Minutes EP75, decision: There's Nothing on This Road (after the nurikabe of Kyushu, Japan: at night the road turns into a wall, and a stick tapped at its foot makes it go). No gore.
It is only ever seen where the rain runs down it. Clues for the first question: ten toes at the bottom. For the second: it stepped BACK, toward us, so it has its back to us; and it is shaking."""



EP = dict(
    slug="thinair", spoken={},
    say=[
        dict(id="a1", text="There's nothing on this road. ... And I can't get past it.", pre=0.45, post=0.95, marks={"nothing": "nothing", "cant": "can't", "past": "past"}),
        dict(id="b1", text="Every Thursday, my little sister and I walk home from drum practice.", post=0.55, marks={"thursday": "Thursday", "sister": "sister", "drum": "drum"}),
        dict(id="b2", text="Our teacher had warned us.", post=0.30, marks={"teacher": "teacher"}),
        dict(id="b3", voice="taiko", text="Some nights, the road turns into a wall. ... Don't be rude. ... Just tap it, and it goes.", post=0.45, marks={"wall": "wall", "rude": "rude", "tap0": "tap"}),
        dict(id="b4", text="She didn't say where.", post=0.55, marks={"where": "where"}),
        dict(id="c0", text="But the rain runs down it. ... So look closely.", post=0.75, marks={"rain": "rain", "closely": "closely"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="I tapped it up high. ... It leaned down to see who that was.", pre=0.1, post=0.10, marks={"high": "high", "leaned": "leaned", "who": "who"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="d1", text="I tapped it down low. ... And the whole road jumped.", post=0.70, marks={"low": "low", "jumped": "jumped"}),
        dict(id="d2", text="But it didn't go. ... It took one step back. ... Toward us.", post=0.85, marks={"go": "go", "back": "back", "toward": "Toward"}),
        dict(id="e1", text="My sister put her hand on it.", post=0.35, marks={"hand": "hand"}),
        dict(id="k1", voice="mio", text="It's shaking.", post=0.75, marks={"shaking": "shaking"}),
        dict(id="e2", text="And then somebody knocked. ... From the other side.", post=0.75, marks={"knocked": "knocked", "other": "other"}),
        dict(id="e3", text="Down the road, the lights went out. ... One. ... By one.", post=0.80, marks={"lights": "lights", "one1": "One", "one2": "one@2"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="One more tap. ... And the road was free. ... For everybody.", pre=0.1, post=0.10, marks={"more": "more", "free": "free", "everybody": "everybody"}),
        dict(id="got2", hold=2.0),
        dict(id="rw2", hold=1.7),
        dict(id="f1", text="I put the sticks away. ... We sat down and leaned against it. ... And it stopped shaking.", post=0.80, marks={"away": "away", "sat": "sat", "stopped": "stopped"}),
        dict(id="f2", text="All night, something felt its way along the wall ... looking for the end. ... There isn't one.", post=1.00, marks={"night": "night", "felt": "felt", "end1": "end", "isnt": "isn't"}),
        dict(id="g1", gain=1.35, text="In the morning, its footprints were still there. ... And the toes pointed away from us.", post=0.90, marks={"morning": "morning", "prints": "footprints", "toes": "toes"}),
        dict(id="g2", text="It never stood in our way. ... It stood in front of us.", post=1.10, marks={"never": "never", "front": "front"}),
        dict(id="h1", text="Now we leave it a rice ball every Thursday. ... And in the morning, it's gone.", post=0.70, marks={"rice": "rice", "gone": "gone"}),
        dict(id="h2", text="But last week, the rice ball was still there. ... And tonight ... there's nothing on this road.", post=0.10, marks={"last": "last", "still": "still", "tonight": "tonight", "nothing2": "nothing"}),
        dict(id="tip", hold=1.5),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
