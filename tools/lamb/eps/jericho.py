"""Little Lamb Stories EP27: the walls of Jericho (Joshua 6; Hebrews 11:30). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

EP = dict(
    slug="jericho", title="THE STRANGEST BATTLE PLAN", ref="Joshua 6",
    verse=["\u201cBy faith the walls of Jericho", "fell down, after they were", "compassed about seven days.\u201d"],
    verse_ref="HEBREWS 11:30 (KJV)",
    vo=dict(
        text=("It was the strangest battle plan ever. Walk. And don't say a word.\n"
              "The walls of Jericho were huge, and the gates were shut tight. Nobody could get in. Nobody could get out.\n"
              "But God told Joshua what to do. \"March around the city once a day, for six days. And carry seven trumpets.\"\n"
              "Day one. All the way around, without a sound. And nothing happened.\n"
              "Day two. Nothing. Day three. Day four. Day five. Nothing.\n"
              "Day six. And not one stone had moved.\n"
              "On the seventh day, they got up at dawn. This time they went around once... twice... seven times.\n"
              "Then the trumpets blew. And Joshua said, \"Now... shout!\"\n"
              "And the walls came down.\n"
              "Only Rahab, who had helped them, was kept safe, with her whole family.\n"
              "For six days, it looked like nothing was working. So... what if they had stopped on day six?"),
        beats=["It was", "The walls of", "But God", "Day one", "Day two", "Day six. And", "On the seventh", "Then the", "And the walls", "Only Rahab", "For six days"],
        marks={"walk": "Walk. And", "word": "say a word", "huge": "were huge", "shut": "shut tight", "in": "get in", "out": "get out", "joshua": "told Joshua", "march": "March around", "once": "once a day", "six": "for six days", "seven": "seven trumpets", "day1": "Day one", "sound": "without a sound", "nothing1": "And nothing", "day2": "Day two", "nothing2": "Nothing. Day", "day3": "Day three", "day4": "Day four", "day5": "Day five", "nothing5": "Nothing.\nDay", "day6": "Day six. And", "stone": "not one stone", "moved": "had moved", "seventh": "the seventh", "dawn": "at dawn", "lap1": "around once", "lap2": "twice", "lap7": "seven times", "blew": "trumpets blew", "now": "Now...", "shout": "shout!", "down": "came down", "rahab": "Rahab", "safe": "kept safe", "family": "whole family", "looked": "looked like", "stopped": "stopped on"},
        ),
)
if __name__ == "__main__":
    stage.main(EP)
