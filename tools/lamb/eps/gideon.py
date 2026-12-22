"""Little Lamb Stories EP38: Gideon's three hundred (Judges 7). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2, PI = math.pi / 2, math.pi

EP = dict(
    slug="gideon", title="TOO MANY SOLDIERS", ref="Judges 7",
    verse=['“The people that are with thee', 'are too many.”'],
    verse_ref="JUDGES 7:2 (KJV)",
    vo=dict(
        text=("God looked at Gideon's army, and he said... \"That's too many soldiers.\"\n"
              "Too many? The enemy filled the whole valley. They had so many camels, nobody could count them!\n"
              "But God said, \"If you win like this, you'll think you did it all by yourselves. So whoever is afraid... let him go home.\"\n"
              "And twenty-two thousand men went home.\n"
              "\"Still too many,\" said God. \"Take them down to the water.\"\n"
              "Most of them got down on their knees to drink. But three hundred drank from their hands. \"Those,\" said God. \"Just those.\"\n"
              "Three hundred men. And what did Gideon give them? A horn. A clay jar. And a torch, hidden inside.\n"
              "In the middle of the night, they crept up around the camp. Nobody made a sound. And then...\n"
              "Smash! Three hundred jars! Three hundred lights! Three hundred horns, all at once!\n"
              "And the whole enemy army ran away.\n"
              "So do you feel too small today? With God... that might be just the right size."),
        beats=['God looked', 'Too many?', 'But God', 'And twenty', '"Still', 'Most of', 'Three hundred men', 'In the middle', 'Smash', 'And the whole', 'So do you'],
        marks={'army': "Gideon's army", 'toomany': "That's too", 'enemy': 'The enemy', 'valley': 'valley', 'camels': 'so many camels', 'count': 'count them', 'win': 'If you win', 'think': 'think', 'whoever': 'whoever', 'home': 'go home', 'twenty': 'twenty-two', 'went': 'went home', 'still': 'Still', 'water': 'the water', 'most': 'Most', 'knees': 'their knees', 'three': 'But three', 'hands': 'their hands', 'those': 'Those', 'just': 'Just those', 'men': 'Three hundred men', 'what': 'And what', 'horn': 'A horn', 'jar': 'A clay', 'torch': 'a torch', 'inside': 'hidden', 'night': 'the night', 'crept': 'crept', 'sound': 'Nobody', 'then': 'And then', 'smash': 'Smash', 'jars': 'hundred jars', 'lights': 'hundred lights', 'horns': 'hundred horns', 'once': 'all at once', 'ran': 'ran away', 'small': 'too small', 'god': 'With God', 'size': 'right size'},
        hold=3.6),
    music=dict(sad="b1", resolve="m:smash"),
    cast=dict(), keys=[], shots=[],
)

if __name__ == "__main__":
    stage.main(EP)
