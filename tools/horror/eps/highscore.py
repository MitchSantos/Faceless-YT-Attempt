"""Nightmare Minutes EP101, a decision story: a game with no name, at which everybody was just about to start. The levels are the two choices, and the player is whoever is watching. No gore, nobody is hurt, no real game, and the screen never flashes.
Rule for the pictures: green light belongs to the game, and to whoever it is playing with. Nothing else is green."""



EP = dict(
    slug="highscore", gap=0.66,
    say=[
        dict(id="a1", text="There's a new game at our arcade. ... Nobody remembers playing it.", pre=0.40, post=0.50, marks={"game1": "game", "arcade1": "arcade", "nobody1": "Nobody", "playing1": "playing"}),
        dict(id="b1", text="It has no name. It has no slot for the coins. ... And there's always somebody standing there.", post=0.40, marks={"name1": "name", "slot": "slot", "always1": "always", "standing": "standing"}),
        dict(id="b2", text="Ask them how it was. ... They all say the same thing.", post=0.30, marks={"ask0": "Ask", "same": "same"}),
        dict(id="k1", voice="kid101", text="I was just about to start.", post=0.60, marks={"about1": "about"}),
        dict(id="b3", text="Once a week, a man in a gray coat opens the back. ... He doesn't take any money. ... He just writes something down.", post=0.55,
             marks={"week": "week", "coat": "coat", "opens": "opens", "money": "money", "writes": "writes"}),
        dict(id="b4", text="On Friday, there was nobody in line. ... And it said,", post=0.35, marks={"friday": "Friday", "line1": "line", "said1": "said"}),
        dict(id="m1", voice="mach101", text="Press start.", post=0.45, marks={"press1": "Press", "start1": "start"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="I pressed it. ... And then it was morning. ... And I was just about to start.", pre=0.10, post=0.35, marks={"pressed": "pressed", "morning": "morning", "about2": "about"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="I walked away. ... And behind me, it said,", post=0.30, marks={"walked": "walked", "behind1": "behind"}),
        dict(id="m2", voice="mach101", text="Good. ... Level two.", post=0.55, marks={"good": "Good", "level2": "Level"}),
        dict(id="e2", text="On the screen, there was an arcade. ... And a kid, walking away from a machine.", post=0.40, marks={"screen1": "screen", "arcade2": "arcade", "kid1": "kid", "machine1": "machine"}),
        dict(id="e3", text="I stopped. ... The kid stopped. ... I put my hand up. ... So did the kid.", post=0.60, marks={"stop1": "stopped", "stop2": "stopped@2", "hand1": "hand", "sodid": "So"}),
        dict(id="e4", text="Nobody ever played that game. ... Somebody was playing us.", post=0.55, marks={"nobody2": "Nobody", "somebody1": "Somebody", "us1": "us"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="I pulled the plug. ... I mean, I tried. ... It was never plugged in.", pre=0.10, post=0.45, marks={"pulled": "pulled", "tried": "tried", "never1": "never"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="f1", text="I turned around. ... And I saw you.", post=0.90, marks={"turned": "turned", "saw": "saw", "you1": "you"}),
        dict(id="f2", text="Twice tonight, everything ran backwards. ... Nobody noticed but me.", post=0.40, marks={"twice": "Twice", "backwards": "backwards", "noticed": "noticed"}),
        dict(id="f3", text="You picked. ... And he wrote it down.", post=0.60, marks={"picked": "picked", "wrote": "wrote"}),
        dict(id="m3", voice="mach101", text="New high score.", post=0.50, marks={"score": "score"}),
        dict(id="g1", text="Please don't play again. ... Every time you do, I forget everything. ... And I have to start over.", post=0.45, marks={"please": "Please", "again1": "again", "forget": "forget", "over1": "over"}),
        dict(id="tip", hold=0.08),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
