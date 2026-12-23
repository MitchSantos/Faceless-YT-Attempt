"""The Flying Dutchman (Nightmare Minutes EP25), told: never carry her letters."""
EP = dict(
    slug="dutchman", look="varnish", choices=[],
    say=[
        dict(id="a1", text="If a ship ever asks you to carry her mail... don't.", pre=0.45, post=0.5, marks={"ship": "ship", "mail": "mail", "dont": "don't"}),
        dict(id="a2", text="Four in the morning, off the Cape of Good Hope. I had the watch. Thick fog. And not a breath of wind.", post=0.5, marks={"cape": "cape", "watch": "watch", "fog": "fog", "breath": "breath", "wind": "wind"}),
        dict(id="a3", text="Then a ship came out of it. Old. Wooden. With every sail full.", post=0.8, marks={"came": "came", "old": "old", "wooden": "wooden", "every": "every", "full": "full"}),
        dict(id="a4", text="They rowed across. And a man stood up, and held out a bundle of letters.", post=0.5, marks={"rowed": "rowed", "stood": "stood", "held": "held", "bundle": "bundle"}),
        dict(id="v1", text="Please. We've been gone so long. Just see that they get home.", voice="dutch", post=0.7, marks={"gone": "gone", "just": "just", "home1": "home"}),
        dict(id="a5", text="Every sailor knows that ship. The captain swore he'd get around this Cape, if it took him forever. So... it's taking him forever.", post=0.6, marks={"knows": "knows", "swore": "swore", "around": "around", "forever": "forever", "so": "so", "taking": "taking"}),
        dict(id="a6", text="And you never take the letters. The people they're written to have been dead for three hundred years.", post=0.6, marks={"never": "never", "people": "people", "dead": "dead", "hundred": "hundred"}),
        dict(id="a7", text="But he looked so tired. So I took them.", post=0.8, marks={"tired": "tired", "took": "took"}),
        dict(id="a8", text="Names I'd never heard. Streets that aren't there anymore. And then, at the bottom... a new one. It was to my mother.", post=0.7, marks={"names": "names", "streets": "streets", "bottom": "bottom", "new": "new", "mother": "mother"}),
        dict(id="a9", text="In my handwriting.", post=0.7, marks={"hand": "handwriting"}),
        dict(id="a10", text="Dear Mom. Don't worry. We'll be around the Cape any day now.", post=0.7, marks={"dear": "dear", "worry": "worry", "cape2": "cape", "any": "any"}),
        dict(id="a11", text="I never wrote that. Not yet.", post=0.9, marks={"wrote": "wrote", "notyet": "not"}),
        dict(id="a12", text="And then I looked up. There was still no wind. And our flag... was flying.", post=1.0, marks={"looked": "looked", "still": "still", "flag": "flag", "flying": "flying"}),
        dict(id="a13", text="That was a long time ago. But tonight, there are lights in the fog. Another ship. So we're rowing across.", post=0.6, marks={"long": "long", "tonight": "tonight", "lights": "lights", "another": "another", "rowing": "rowing"}),
        dict(id="a14", text="Please. We've been gone so long. Just see that it gets home.", post=1.3, marks={"please": "please", "gone2": "gone", "home2": "home"}),
    ],
)
