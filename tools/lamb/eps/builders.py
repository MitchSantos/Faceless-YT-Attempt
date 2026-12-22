"""Little Lamb Stories EP22: the two builders (Matthew 7:24-27). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi
OFF, ON = dict(vis=0.0), dict(vis=1.0)


def everyone(t, who, dur=0.04, **ch):
    return [(t, n, dict(ch), dur) for n in who]


EP = dict(
    slug="builders", title="TWO HOUSES, ONE STORM", ref="Matthew 7",
    verse=["\u201cAnd the rain descended,", "and the floods came, and the winds blew,", "and it fell not.\u201d"],
    verse_ref="MATTHEW 7:25 (KJV)",
    vo=dict(
        text=("Two men built two houses. Only one is still standing.\n"
              "The first man was in no hurry. He dug... and he dug... until he hit solid rock. And that's where he built.\n"
              "The second man didn't want all that work. The sand was soft, the view was nice, and his house was finished first.\n"
              "Both houses looked beautiful. From the outside, you couldn't tell the difference.\n"
              "Then the rain came down. The river rose. And the wind hit both houses, hard.\n"
              "The house on the sand started to lean... and lean... and down it went!\n"
              "But the house on the rock? It didn't even move.\n"
              "Jesus told this story. \"Whoever hears my words and does them,\" he said, \"is like the man who built on the rock.\"\n"
              "The storm comes to both houses. What matters is what's underneath.\n"
              "So what will you build on this year?"),
        beats=["Two men", "The first", "The second", "Both houses", "Then the", "The house on the sand", "But the house", "Jesus told", "The storm", "So what"],
        marks={"two": "two houses", "only": "Only one", "dug": "He dug", "dug2": "and he dug", "rock": "solid rock", "where": "where he built", "work": "that work", "sand": "sand was", "view": "view was", "first": "finished first", "both": "Both houses looked", "outside": "outside", "rain": "rain came", "river": "river rose", "wind": "wind hit", "lean": "to lean", "lean2": "and lean", "down": "down it went", "onrock": "on the rock?", "move": "even move", "jesus": "Jesus told", "hears": "hears my", "does": "does them", "like": "like the man", "comes": "storm comes", "under": "underneath"}),
    music=dict(sad="b4", resolve="b6"),
    endcard_at="b9-0.2",
    set=dict(road=False),
    cast=dict(pip=dict(kind="pip", x=1.35, y=-0.75, face=-0.5, s=0.0)),
    props=dict(),
    keys=[],
    shots=[(None, (0, 0, 0.8), -90, 6, 6, 45, 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)
