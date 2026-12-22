"""Little Lamb Stories EP23: the ten lamps (Matthew 25:1-13). Family-friendly."""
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
    slug="lamps", title="AT MIDNIGHT, A SHOUT", ref="Matthew 25",
    verse=["\u201cWatch therefore,", "for ye know neither the day", "nor the hour.\u201d"],
    verse_ref="MATTHEW 25:13 (KJV)",
    vo=dict(
        text=("Ten girls waited for a wedding. Only five got in.\n"
              "They were bridesmaids, and they had one job: to light the way with their lamps when the groom arrived.\n"
              "Five of them brought extra oil. Five of them didn't.\n"
              "But the groom was late. They waited... and waited... until every one of them fell asleep.\n"
              "Then, at midnight, somebody shouted. \"He's coming! Go out and meet him!\"\n"
              "They all jumped up. But five of the lamps were going out.\n"
              "\"Give us some of your oil!\" they begged. \"There isn't enough for all of us,\" the others said. \"Run and buy some!\"\n"
              "And while they were gone... he came. The five who were ready walked in with him, to the wedding. And the door was shut.\n"
              "Jesus told this story because nobody knows the day or the hour. \"So stay awake,\" he said. Be ready.\n"
              "If he came tonight... would your lamp be burning?"),
        beats=["Ten girls", "They were", "Five of them brought", "But the groom", "Then, at", "They all", "\"Give us", "And while", "Jesus told", "If he came"],
        marks={"ten": "Ten girls", "five": "Only five", "job": "one job", "light": "light the way", "groom": "groom arrived", "extra": "extra oil", "didnt": "didn't.", "late": "was late", "waited": "They waited", "waited2": "and waited", "asleep": "fell asleep", "midnight": "midnight", "coming": "He's coming", "meet": "meet him", "jumped": "jumped up", "out": "going out", "give": "Give us", "enough": "isn't enough", "buy": "Run and buy", "gone": "were gone", "came": "he came. The", "ready": "who were ready", "in": "walked in", "shut": "was shut", "nobody": "nobody knows", "awake": "stay awake", "ready2": "Be ready", "burning": "be burning"}),
    music=dict(sad="b3", resolve="b7"),
    endcard_at="b9-0.2",
    set=dict(road=False),
    cast=dict(pip=dict(kind="pip", x=1.35, y=-0.75, face=-0.5, s=0.0)),
    props=dict(),
    keys=[],
    shots=[(None, (0, 0, 0.8), -90, 6, 6, 45, 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)
