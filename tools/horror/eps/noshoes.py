"""Nightmare Minutes EP92, told, for Lunar New Year's Day: the Nian, met by the child who plays the drum for the lion dance. No gore, nobody is touched.
Rule for the pictures: red belongs to people (paper on the doors, lanterns, the drum, the ribbon on our lion's horn). It has no red on it anywhere, not even its tongue."""



EP = dict(
    slug="noshoes", spoken={"Nian": "Nyen"}, gap=0.66,
    say=[
        dict(id="a1", text="If the lion isn't wearing shoes, ... keep drumming.", pre=0.45, post=0.60, marks={"lion1": "lion", "shoes1": "shoes", "keep1": "keep"}),
        dict(id="a2", text="My uncle told me that, the day he gave me his drum.", post=0.35, marks={"uncle1": "uncle", "gave": "gave", "drum1": "drum"}),
        dict(id="k1", voice="unc92", gain=1.72, text="Red keeps it out. ... Noise keeps it busy.", post=0.50, marks={"red1": "Red", "noise": "Noise"}),
        dict(id="a3", text="He never said what, it, was.", post=0.65, marks={"never1": "never", "it1": "it"}),
        dict(id="b1", text="On New Year's Day, our lion visits every door on the street. ... Two cousins. ... One lion. ... It follows the drum. ... Always.", post=0.45, marks={"every1": "every", "cousins1": "cousins", "one1": "One", "follows1": "follows", "always": "Always"}),
        dict(id="b2", text="You hang up a lettuce. ... The lion chews it up, ... and spits it back at you. ... That's good luck.", post=0.60, marks={"lettuce": "lettuce", "chews": "chews", "spits": "spits", "luck": "luck"}),
        dict(id="b3", text="At the last door, ... it didn't spit. ... It swallowed.", post=0.80, marks={"last1": "last", "didnt": "didn't", "swallow": "swallowed"}),
        dict(id="c1", text="I looked down. ... No shoes.", post=0.75, marks={"looked": "looked", "noshoes": "No"}),
        dict(id="c2", text="My cousins were across the street. ... Eating dumplings.", post=0.75, marks={"cousins2": "cousins", "eating": "Eating"}),
        dict(id="d1", text="So I kept drumming. ... And it kept dancing.", post=0.45, marks={"kept1": "kept", "dancing": "dancing"}),
        dict(id="d2", text="When I slowed down, ... it looked at the baby. ... I sped up.", post=0.55, marks={"slowed": "slowed", "looked2": "looked", "baby": "baby", "sped": "sped"}),
        dict(id="d3", text="Then one of my sticks broke.", post=0.75, marks={"sticks": "sticks", "broke": "broke"}),
        dict(id="e1", text="But every lion dance has an ending. ... Three bows, and the lion goes home. ... So I played the ending.", post=0.30, marks={"ending1": "ending", "three1": "Three", "home1": "home", "played1": "played"}),
        dict(id="bows", hold=2.70),
        dict(id="e2", text="And it was gone.", post=0.85, gain=0.75, marks={"gone": "gone"}),
        dict(id="f1", text="I carried my drum home.", post=0.35, gain=1.2, marks={"carried": "carried", "home2": "home"}),
        dict(id="k2", voice="unc92", gain=1.72, text="Why did you stop?", post=0.45, marks={"stop": "stop"}),
        dict(id="f2", text="I played the ending, I said. ... It went home.", post=0.50, marks={"played2": "played", "went": "went"}),
        dict(id="k3", voice="unc92", gain=1.72, text="It follows the drum.", post=1.15, marks={"follows2": "follows"}),
        dict(id="g1", text="It can't come into my room. ... There's red paper on my door. ... But it won't leave, either. ... I've got the drum.", post=0.65, gain=1.3, marks={"cant": "can't", "paper": "paper", "leave": "leave", "got": "got"}),
        dict(id="g2", text="How long do I have to keep drumming, I asked.", post=0.45, marks={"long1": "long", "asked": "asked"}),
        dict(id="k4", voice="unc92", gain=1.72, text="It's called Nian. ... It means, year.", post=1.05, marks={"called": "called", "means": "means"}),
        dict(id="tip", hold=0.15),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
