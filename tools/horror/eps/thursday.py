"""Nightmare Minutes EP80, told: Somebody Moves the Hands in This Window Every Night (after La Pascualita, the mannequin in a shop window in Mexico). No gore.
Five hands, five letters of the American manual alphabet, right hands, palm to the reader: Monday ALIVE, Tuesday BELOW, Wednesday LEAVE, Thursday OLIVE.
The first picture of the video is Thursday's."""



EP = dict(
    slug="thursday", spoken={},
    say=[
        dict(id="a1", text="Every night, somebody moves the hands in this window.", pre=0.45, post=0.35, marks={"night": "night", "moves": "moves", "window": "window"}),
        dict(id="a2", text="The store's been closed for nine years.", post=0.60, marks={"closed": "closed"}),
        dict(id="b1", text="My sister says that's not moving. ... That's talking.", post=0.50, marks={"sister": "sister", "talking": "talking"}),
        dict(id="b2", text="Olive's deaf. ... We talk with our hands. ... And she reads a lot faster than I do.", post=0.70, marks={"olive": "Olive's", "wetalk": "We", "faster": "faster"}),
        dict(id="c1", text="Monday.", post=0.35, marks={"monday": "Monday"}),
        dict(id="c2", text="A. ... L. ... I. ... V. ... E.", post=0.55, marks={"m1": "A", "m2": "L", "m3": "I", "m4": "V", "m5": "E"}),
        dict(id="c3", text="Alive.", post=0.90, marks={"alive": "Alive"}),
        dict(id="d1", gain=2.05, text="Tuesday. ... Below.", post=0.75, marks={"tuesday": "Tuesday", "below": "Below"}),
        dict(id="d2", text="There's a grate, right under that window. ... We were standing on it.", post=0.75, marks={"grate": "grate", "standing": "standing"}),
        dict(id="e1", text="I yelled, is somebody down there? ... Nothing.", post=0.55, marks={"yelled": "yelled", "nothing": "Nothing"}),
        dict(id="e2", text="So Olive asked with her hands.", post=1.30, marks={"asked": "asked"}),
        dict(id="e3", text="And a hand came up. ... And did exactly what hers did.", post=0.70, marks={"hand": "hand", "exactly": "exactly"}),
        dict(id="e4", text="She thought it was a game. ... So she taught it her name.", post=1.60, marks={"game": "game", "name": "name"}),
        dict(id="f1", text="Wednesday. ... Leave.", post=0.80, marks={"wednesday": "Wednesday", "leave": "Leave"}),
        dict(id="f2", text="Alive. ... Below. ... Leave.", post=0.70, marks={"r1": "Alive", "r2": "Below", "r3": "Leave"}),
        dict(id="f3", text="They weren't asking for help. ... They were warning us.", post=0.85, marks={"help": "help", "warning": "warning"}),
        dict(id="g1", text="And today, it says Alive again.", post=0.70, marks={"today": "today", "again": "again"}),
        dict(id="g2", text="That's what I thought. ... But Olive let go of my hand.", post=0.80, marks={"thought": "thought", "letgo": "let"}),
        dict(id="g3", text="That first letter isn't an A.", post=1.10, marks={"first": "first", "isnt": "isn't"}),
        dict(id="h1", text="And those aren't the mannequins' hands.", post=0.30, marks={"those": "those", "arent": "aren't", "hands": "hands"}),
        dict(id="tip", hold=1.3),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
