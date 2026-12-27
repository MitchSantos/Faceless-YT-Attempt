"""Nightmare Minutes EP98, told: the last bus is empty, and every night the driver says it is full. Everybody who ever fell asleep on it is still sitting there. No gore, nobody dies, nobody is hurt.
Rule for the pictures: red is the bell button and its light, and nothing else. Amber is warm and sleepy, blue is cold and awake."""



EP = dict(
    slug="noroom", gap=0.66,
    say=[
        dict(id="a1", text="The last bus is empty. ... And every night, the driver says it's full.", pre=0.40, post=0.40, marks={"empty1": "empty", "every1": "every", "full1": "full"}),
        dict(id="a2", voice="drv98", text="Sorry, kid. No room.", post=0.55, marks={"sorry": "Sorry", "room1": "room"}),
        dict(id="b1", text="So I looked. ... All the windows were foggy. ... And every one had a round, clear spot. Right where you'd lean your head.", post=0.50,
             marks={"looked": "looked", "foggy": "foggy", "round1": "round", "right1": "Right", "lean1": "lean"}),
        dict(id="b2", text="The seats were squashed flat.", post=0.45, marks={"squash": "squashed"}),
        dict(id="b3", text="And the whole empty bus was snoring.", post=1.20, marks={"whole": "whole", "snoring": "snoring"}),
        dict(id="b4", text="There's a sign over the driver. Please do not fall asleep. ... I thought that was for him.", post=0.60, marks={"sign": "sign", "please": "Please", "asleep1": "asleep", "forhim": "him"}),
        dict(id="c1", text="Then, one night, it snowed. ... And one of the seats popped up.", post=0.35, marks={"snowed": "snowed", "popped": "popped"}),
        dict(id="k1", voice="nob98", text="Excuse me.", post=0.25, marks={"excuse": "Excuse"}),
        dict(id="c2", text="Said nobody. ... And a little cloud of breath walked past me, and went home.", post=0.45, marks={"nobody1": "nobody", "cloud": "cloud", "past1": "past", "home1": "home"}),
        dict(id="k2", voice="drv98", text="Room for one more.", post=0.70, marks={"room2": "Room", "more": "more"}),
        dict(id="d1", text="My stop is four minutes away. ... I only had to stay awake for four minutes.", post=0.50, marks={"four1": "four", "awake1": "awake"}),
        dict(id="d2", text="But it was so warm. ... And the seat was so soft. ... And everybody was breathing so slow.", post=0.55, marks={"warm": "warm", "soft": "soft", "slow": "slow"}),
        dict(id="d3", text="I pinched my arm. ... I put snow down my neck. ... I held my eyes open with my fingers.", post=0.65, marks={"pinched": "pinched", "snow2": "snow", "held": "held"}),
        dict(id="d4", text="Then I leaned my head on the window. ... Just for a second.", post=1.10, marks={"leaned": "leaned", "just1": "Just", "second1": "second"}),
        dict(id="d5", text="And when I looked down, ... I couldn't see my hands.", post=0.80, marks={"down1": "down", "hands": "hands"}),
        dict(id="e1", text="So I pushed the button.", post=1.30, marks={"pushed": "pushed", "button": "button"}),
        dict(id="e2", text="And fifty-one people woke up.", post=0.50, marks={"fifty": "fifty-one", "woke": "woke"}),
        dict(id="p1", voice="slp98", text="Is this my stop?", post=0.20, marks={"mystop": "stop"}),
        dict(id="p2", voice="slp98b", text="Who ate my sandwich?", post=0.45, marks={"who": "Who", "sandwich": "sandwich"}),
        dict(id="f1", text="They got off, one by one by one. ... And out in the snow, I could see them again.", post=0.35, marks={"gotoff": "got", "snow3": "snow", "see": "see"}),
        dict(id="p3", voice="slp98c", text="What year is it?", post=0.60, marks={"year": "year"}),
        dict(id="k3", voice="drv98", text="Forty years. ... And nobody ever stayed awake long enough to ring the bell.", post=0.70, marks={"forty": "Forty", "nobody2": "nobody", "bell": "bell"}),
        dict(id="g1", text="So now, the last bus really is empty. ... And there's always room for me.", post=0.45, marks={"now": "now", "really": "really", "always": "always"}),
        dict(id="g2", text="I take it every night. It's warm. It's quiet. And I'm only going to close my eyes for a", post=0.02, marks={"take": "take", "warm2": "warm", "quiet": "quiet", "only2": "only", "close": "close", "eyes2": "eyes"}),
        dict(id="tip", hold=0.10),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
