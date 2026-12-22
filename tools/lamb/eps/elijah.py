"""Little Lamb Stories EP31: Elijah and the whisper (1 Kings 19:1-18). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi

EP = dict(
    slug="elijah", title="THE WHISPER", ref="1 Kings 19:1-18",
    verse=['\u201cAnd after the fire', 'a still small voice.\u201d'],
    verse_ref="1 KINGS 19:12 (KJV)",
    vo=dict(
        text=('Elijah told God, "I can\'t do this anymore." And God... let him take a nap.\n'
              'Elijah was a prophet. And a very angry queen wanted him gone. So he ran. All the way into the desert.\n'
              'He sat down under a little tree, all alone. "I\'ve had enough, Lord," he said. And he fell asleep.\n'
              'Then somebody touched his arm. An angel! "Get up. Eat."\n'
              'There was warm bread, and a jar of water. So he ate... and he went right back to sleep.\n'
              'The angel came again. "Eat some more. It\'s a long way to go."\n'
              'So he walked. Forty days, to the mountain of God. And he hid inside a cave.\n'
              "A wind came, so strong it broke the rocks! But God wasn't in the wind.\n"
              "Then an earthquake! But God wasn't in the earthquake.\n"
              "Then a fire! But God wasn't in the fire.\n"
              'And after the fire... a whisper. "Elijah... what are you doing here?"\n'
              'God wasn\'t angry. "Go back," he said. "You\'re not alone."\n'
              "So if you're tired today... eat something. Get some rest. And listen. He still whispers."),
        beats=['Elijah told', 'Elijah was', 'He sat', 'Then somebody', 'There was warm', 'The angel came', 'So he walked', 'A wind', 'Then an earth', 'Then a fire', 'And after', "God wasn't angry", 'So if'],
        marks={'cant': "I can't", 'nap': 'a nap', 'prophet': 'a prophet', 'queen': 'queen', 'ran': 'he ran', 'desert': 'the desert', 'tree': 'little tree', 'alone': 'all alone', 'enough': "I've had", 'asleep': 'fell asleep', 'touched': 'touched', 'angel': 'An angel', 'getup': 'Get up', 'bread': 'warm bread', 'water': 'jar of', 'ate': 'he ate', 'back': 'back to sleep', 'again': 'came again', 'more': 'Eat some', 'long': 'long way', 'walked': 'he walked', 'forty': 'Forty', 'mountain': 'the mountain', 'cave': 'a cave', 'wind': 'A wind', 'broke': 'broke the', 'notwind': 'in the wind', 'quake': 'earthquake!', 'notquake': 'in the earthquake', 'fire': 'a fire!', 'notfire': 'in the fire', 'after': 'after the', 'whisper': 'a whisper', 'elijah': 'Elijah... what', 'here': 'doing here', 'goback': 'Go back', 'notalone': "You're not", 'tired': 'tired today', 'eat2': 'eat something', 'rest': 'some rest', 'listen': 'And listen', 'still': 'He still'},
        ),
)

if __name__ == "__main__":
    stage.main(EP)
