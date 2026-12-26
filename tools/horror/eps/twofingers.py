"""Nightmare Minutes EP86, told: Two Fingers (after the basilisk in the cellar of old Warsaw, 1587, and the man who went down to it dressed in mirrors). No gore.
Rule for the pictures: sulphur yellow belongs to eyes that are not ours. Whoever counts the yellow points in the photograph knows it before he does."""



EP = dict(
    slug="twofingers", spoken={},
    say=[
        dict(id="a1", text="They gave me a coat made of mirrors, and told me not to open my eyes.", pre=0.40, post=0.45, marks={"gave": "gave", "mirrors1": "mirrors", "told": "told", "eyes1": "eyes"}),
        dict(id="a2", text="Something lives in the cellar under our bakery. ... If it looks you in the eye, you turn to stone.", post=0.50, marks={"something": "Something", "cellar1": "cellar", "looks": "looks", "stone1": "stone"}),
        dict(id="b1", text="We know, because two kids went down there to get their ball.", post=0.45, marks={"know": "know", "twokids": "two", "ball": "ball"}),
        dict(id="b2", text="So the baker lowered his phone on a string, and took a picture. ... The boy was making a peace sign. ... Typical.", post=0.65, marks={"lowered": "lowered", "picture": "picture", "boy1": "boy", "peace1": "peace", "typical": "Typical"}),
        dict(id="c1", text="That's why the glazier sewed me the coat. ... Forty mirrors on the front. ... And one on the back.", post=0.35, marks={"sewed": "sewed", "forty": "Forty", "front": "front", "back1": "back"}),
        dict(id="c2", text="I asked him what that one was for.", post=0.30, marks={"asked": "asked"}),
        dict(id="g1", voice="glaz", text="Just in case.", post=0.70, marks={"case1": "case"}),
        dict(id="d1", text="So I went down. ... Eyes shut. ... It smelled like wet feathers.", post=0.55, marks={"went": "went", "shut": "shut", "feathers": "feathers"}),
        dict(id="d2", text="I heard claws. ... Close. ... Closer. ... Then I heard it look in the mirror.", post=1.90, marks={"claws": "claws", "close1": "Close", "closer": "Closer", "heard2": "heard@2", "mirror2": "mirror"}),
        dict(id="e1", text="I opened my eyes. ... It was the ugliest chicken I've ever seen.", post=0.80, marks={"opened": "opened", "ugliest": "ugliest", "chicken": "chicken"}),
        dict(id="e2", text="I laughed so hard, my coat rang. ... And then I looked at the boy.", post=0.55, marks={"laughed": "laughed", "rang": "rang", "looked": "looked", "boy2": "boy"}),
        dict(id="e3", text="Nobody makes a peace sign with a face like that. ... It wasn't peace. ... It was two.", post=1.05, gain=1.18, marks={"nobody": "Nobody", "face1": "face", "wasnt": "wasn't", "two1": "two"}),
        dict(id="f1", text="Something warm breathed on my neck.", post=1.75, marks={"warm": "warm", "breathed": "breathed", "neck": "neck"}),
        dict(id="g2", voice="glaz2", text="Just in case.", post=0.85, marks={"case2": "case"}),
        dict(id="h1", text="The kids turned back that same second. ... And the boy finished his sentence.", post=0.10, marks={"turned": "turned", "second": "second", "finished": "finished"}),
        dict(id="o1", voice="olek", text="Two of them! ... There's two of them!", post=0.55, marks={"two2": "Two", "two3": "two@2"}),
        dict(id="i1", text="Now there's one on each side of the bakery door. ... People take pictures with them. ... Everybody makes the peace sign.", post=0.65, marks={"each": "each", "people": "People", "everybody": "Everybody", "peace3": "peace"}),
        dict(id="i2", text="This morning, there was an egg between them. ... It's warm. ... So,", post=0.0, marks={"egg": "egg", "warm2": "warm", "so": "So"}),
        dict(id="tip", hold=0.25),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
