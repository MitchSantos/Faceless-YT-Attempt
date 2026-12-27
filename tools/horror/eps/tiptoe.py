"""Nightmare Minutes EP96, told: a line of small hoofprints over every roof of a snowed-in seaside town. Every roof but ours. No gore, nobody is touched, nobody is hurt.
Rule for the pictures: terracotta red belongs to the thing on our roof. All the other roofs are white."""



EP = dict(
    slug="tiptoe", gap=0.70,
    say=[
        dict(id="a1", text="Every roof in town has footprints. ... Every roof except ours.", pre=0.40, post=0.55, marks={"every1": "Every", "prints1": "footprints", "except1": "except"}),
        dict(id="a2", text="They came in the night, with the snow. ... One straight line. ... Small, like a pony's. ... Up one wall, over the roof, and down the other side.", post=0.50,
             marks={"night1": "night", "line": "line", "small": "Small", "upone": "Up", "over": "over", "down1": "down"}),
        dict(id="b1", text="They went through a drainpipe. ... This wide. ... They went into a haystack, and out the back. ... The haystack was fine.", post=0.55,
             marks={"pipe": "drainpipe", "wide": "wide", "into": "into", "back": "back", "fine": "fine"}),
        dict(id="b2", text="The newspaper said it was a badger. ... My teacher said it was a kangaroo.", post=0.30, marks={"news": "newspaper", "badger": "badger", "teacher": "teacher", "roo": "kangaroo"}),
        dict(id="k1", voice="sis96", text="It was on tiptoe.", post=0.55, marks={"tip1": "tiptoe"}),
        dict(id="c1", text="So we followed them. ... Down our street. ... All the way to our gate. ... And there they stopped.", post=0.45,
             marks={"followed": "followed", "street": "street", "gate1": "gate", "stopped": "stopped"}),
        dict(id="c2", text="It stood there for a while. ... Left foot. ... Right foot. ... Then it turned around, ... and it ran.", post=0.70,
             marks={"stood": "stood", "left": "Left", "right": "Right", "turned": "turned", "ran": "ran"}),
        dict(id="m1", voice="post96", text="Lucky house!", post=0.40, marks={"lucky": "Lucky"}),
        dict(id="k2", voice="sis96", text="Why is there no snow on our roof?", post=0.65, marks={"why": "Why", "nosnow": "snow"}),
        dict(id="e1", text="It had snowed on every roof in town. ... It didn't skip our house. ... Our roof was taken.", post=0.80, marks={"snowed": "snowed", "skip": "skip", "ourroof": "Our@2", "taken": "taken"}),
        dict(id="f1", text="That night, it came back. ... It stood at our gate, and it looked at me.", post=0.55, marks={"night2": "night", "came": "came", "gate2": "gate", "atme": "looked"}),
        dict(id="f2", text="No. ... It looked above me.", post=0.30, marks={"no": "No", "above": "above"}),
        dict(id="eye", hold=3.00),
        dict(id="g1", text="It's always nice and warm in our house. ... Dad says that's the chimney.", post=0.60, marks={"warm": "warm", "dad": "Dad", "chim1": "chimney"}),
        dict(id="g2", text="We don't have a chimney.", post=0.90, marks={"dont": "don't", "chim2": "chimney"}),
        dict(id="h1", text="Last night, it snowed again.", post=0.45, marks={"last": "Last", "again": "again"}),
        dict(id="tip", hold=0.15),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
