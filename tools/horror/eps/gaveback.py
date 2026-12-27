"""Nightmare Minutes EP90, told: The Hook, Given Back (after "The Hook", the oldest story there is about a parked car). No gore; the man with the hook is the nicest person in it.
Rule for the pictures: red belongs to people (the car, a cap, a mug). Whatever was out there is only ever dark, wet and in the way of the light."""



EP = dict(
    slug="gaveback", spoken={}, gap=0.66,
    say=[
        dict(id="a1", text="There was a hook hanging from our car door. ... So we went back to return it.", pre=0.40, post=0.60, marks={"there1": "There", "hook1": "hook", "door1": "door", "back1": "back", "return": "return"}),
        dict(id="b1", text="The night before, my sister drove me out to the lake, ... to look for shooting stars.", post=0.50, marks={"night": "night", "lake1": "lake", "shooting": "shooting"}),
        dict(id="b2", text="She told me about the man with the hook. ... He walks around out there at night, she said. ... And he tries every car door.", post=0.90, gain=1.25, marks={"told": "told", "man1": "man", "walks": "walks", "tries": "tries"}),
        dict(id="b3", text="Then something scratched along our car. ... From the back, ... all the way to the front.", post=0.55, marks={"some1": "something", "from1": "From", "all1": "all", "front1": "front"}),
        dict(id="b4", text="My sister isn't scared of anything. ... We were home in four minutes.", post=0.55, marks={"scared1": "scared", "home1": "home", "four1": "four"}),
        dict(id="c1", text="And there it was. ... On our door handle. ... Still swinging.", post=0.60, marks={"there2": "there", "handle": "handle", "swing": "swinging"}),
        dict(id="c2", text="Mom wasn't scared. ... She was worried.", post=0.30, marks={"mom": "Mom", "worried": "worried"}),
        dict(id="k1", voice="mom90", text="That poor man! ... How is he supposed to hold his coffee?", post=0.65, gain=1.75, marks={"poor": "poor", "coffee1": "coffee"}),
        dict(id="d1", text="There's only one man at the lake with a hook. ... His name is Walt. ... He fixes boats.", post=0.50, marks={"one1": "one", "walt1": "Walt", "boats": "boats"}),
        dict(id="d2", text="He was holding his coffee.", post=1.00, marks={"holding": "holding", "coffee2": "coffee"}),
        dict(id="d3", text="We looked at his hook. ... We looked at ours.", post=0.70, marks={"his1": "his", "ours": "ours"}),
        dict(id="k2", voice="walt90", text="That's not mine.", post=0.70, gain=2.1, marks={"mine": "mine"}),
        dict(id="d4", text="He walked around our car. ... One hook makes one scratch, he said. ... We had five.", post=0.75, marks={"walked": "walked", "one2": "One", "had": "had", "five": "five"}),
        dict(id="d5", text="Then he tapped it on the table. ... It didn't ring.", post=0.80, marks={"tapped": "tapped", "ring": "ring"}),
        dict(id="k3", voice="walt90", text="That's not a hook.", post=1.05, gain=2.1, marks={"nota": "hook"}),
        dict(id="e1", text="And something scratched along the wall outside. ... From the back, ... all the way to the front. ... Four scratches, this time.", post=0.65, marks={"some2": "something", "wall": "wall", "from2": "From", "all2": "all", "front2": "front", "four2": "Four"}),
        dict(id="e2", text="Walt opened the door. ... Just a little. ... And he hung it on the outside.", post=0.45, gain=1.12, marks={"opened": "opened", "little": "little", "hung": "hung", "outside": "outside"}),
        dict(id="k4", voice="walt90", text="You dropped this.", post=1.30, gain=2.2, marks={"dropped": "dropped"}),
        dict(id="e3", text="Something took it. ... Very gently.", post=0.80, marks={"took": "took", "gently": "gently"}),
        dict(id="f1", text="People say it's him out there at night. ... He lets them. ... That way, nobody goes looking.", post=0.75, gain=1.35, marks={"people": "People", "lets": "lets", "nobody": "nobody", "looking": "looking"}),
        dict(id="g1", text="We drove home. ... Slowly. ... I got out, ... and I closed my door.", post=0.70, gain=1.15, marks={"drove": "drove", "slowly": "Slowly", "got": "got", "closed": "closed"}),
        dict(id="tip", hold=0.15),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
