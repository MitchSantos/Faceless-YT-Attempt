"""Nightmare Minutes EP102, told: somebody opens an umbrella over my bed every night. The one with pictures is a dream, the empty one is no night at all. The best day of my life has eight lines in the sky. No gore, nobody is hurt.
Rule for the pictures: vermilion belongs to him: the handles, the tips of the ribs, his socks. In the best day a tall red pole stands in the square."""



EP = dict(
    slug="ribs", gap=0.66,
    say=[
        dict(id="a1", text="Every night, somebody opens an umbrella over my bed. ... I hope it's the one with pictures.", pre=0.40, post=0.55, marks={"night1": "night", "opens1": "opens", "bed1": "bed", "hope": "hope", "pics1": "pictures"}),
        dict(id="b1", text="He comes up the stairs in his socks. ... And he always brings two.", post=0.45, marks={"stairs1": "stairs", "socks": "socks", "two1": "two"}),
        dict(id="b2", text="One is full of pictures. ... Whatever's in there, that's your dream.", post=0.45, marks={"full1": "full", "whatever": "Whatever's", "dream1": "dream"}),
        dict(id="b3", text="The other one is empty. ... But first, he asks you something.", post=0.55, marks={"other1": "other", "empty1": "empty", "asks1": "asks"}),
        dict(id="k1", voice="umb102", text="Were you good today?", post=0.60, marks={"good1": "good"}),
        dict(id="b4", text="On Monday, I said yes. ... And he held up a piece of Mom's blue jug.", post=0.65, marks={"monday": "Monday", "yes1": "yes", "held1": "held", "jug1": "jug"}),
        dict(id="b5", text="I closed my eyes. ... And it was Friday.", post=0.55, marks={"closed1": "closed", "friday": "Friday"}),
        dict(id="b6", text="Everybody said I'd been there. ... I'd eaten my peas. I'd said thank you. ... Mom said it was her nicest week ever.", post=0.60,
             marks={"everybody": "Everybody", "peas1": "peas", "thank1": "thank", "mom2": "Mom", "nicest": "nicest"}),
        dict(id="c1", text="So that night, I told him everything. ... And he opened the one with the pictures.", post=0.70, marks={"told": "told", "every2": "everything", "opened2": "opened", "pics2": "pictures"}),
        dict(id="d1", text="The next day was the best day of my life. ... The jug wasn't broken. School was closed. ... And we had a dog.", post=0.75,
             marks={"next1": "next", "best1": "best", "jug2": "jug", "school1": "School", "dog1": "dog"}),
        dict(id="e1", text="Then I looked up. ... The sky has eight lines in it. ... And they all meet in the middle.", post=0.60, marks={"looked": "looked", "sky1": "sky", "eight1": "eight", "meet1": "meet", "middle1": "middle"}),
        dict(id="e2", text="And it has a handle.", post=0.95, marks={"handle1": "handle"}),
        dict(id="f1", text="I've been here for three weeks now. ... I don't think he ever closed it.", post=0.65, marks={"three1": "three", "ever1": "ever", "closed2": "closed"}),
        dict(id="f2", text="And at home, somebody's eating my peas. ... And saying thank you.", post=0.95, marks={"home1": "home", "peas2": "peas", "saying": "saying"}),
        dict(id="tip", hold=0.08),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
