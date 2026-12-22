"""Little Lamb Stories EP37: Elisha and the chariots of fire (2 Kings 6:8-23). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2, PI = math.pi / 2, math.pi

EP = dict(
    slug="chariots", title="MORE WITH US", ref="2 Kings 6:8-23",
    verse=['“They that be with us are more', 'than they that be with them.”'],
    verse_ref="2 KINGS 6:16 (KJV)",
    vo=dict(
        text=("An army came to catch one old man... and he gave them lunch.\n"
              "Every time the king of Syria made a secret plan, God told Elisha. And Elisha told the king of Israel.\n"
              "So one night, they came for him. Horses. Chariots. Soldiers, all around the city.\n"
              "In the morning, his helper opened the door. \"Oh no! What are we going to do?\"\n"
              "\"Don't be afraid,\" said Elisha. \"There are more with us than with them.\"\n"
              "The helper looked around. He counted... two.\n"
              "So Elisha prayed. \"Lord, open his eyes.\"\n"
              "And then he saw it. The whole mountain was full of horses, and chariots of fire!\n"
              "Elisha prayed again, and the soldiers couldn't see a thing. \"Follow me,\" he said. And he led them right into the king's own city.\n"
              "\"Should I strike them down?\" asked the king. \"No,\" said Elisha. \"Give them something to eat.\"\n"
              "So the enemies sat down to a great big feast. Then they went home... and they never came back.\n"
              "When you feel outnumbered... who is standing with you that you can't see?"),
        beats=['An army', 'Every time', 'So one night', 'In the morning', '"Don\'t be', 'The helper', 'So Elisha', 'And then he', 'Elisha prayed again', '"Should I', 'So the enemies', 'When you'],
        marks={'army': 'An army', 'old': 'one old man', 'lunch': 'gave them lunch', 'secret': 'secret plan', 'god': 'God told', 'told': 'Elisha told', 'night': 'one night', 'horses': 'Horses.', 'chariots': 'Chariots.', 'soldiers': 'Soldiers, all', 'around': 'all around', 'morning': 'the morning', 'opened': 'opened', 'ohno': 'Oh no', 'do': 'to do', 'afraid': "Don't", 'more': 'There are more', 'them': 'with them', 'looked': 'looked', 'counted': 'He counted', 'two': 'two.', 'prayed': 'prayed', 'open': 'open his', 'eyes': 'eyes', 'saw': 'saw it', 'mountain': 'whole mountain', 'fhorses': 'horses, and', 'fire': 'chariots of fire', 'again': 'prayed again', 'thing': 'a thing', 'follow': 'Follow', 'led': 'he led', 'city': 'own city', 'strike': 'strike', 'no': 'No,', 'give': 'Give them', 'eat': 'to eat', 'feast': 'a great', 'home': 'went home', 'never': 'never came', 'feel': 'you feel', 'who': 'who is', 'see': "can't see?"},
        hold=3.6),
    music=dict(sad="b2", resolve="m:saw"),
    cast=dict(), keys=[], shots=[],
)

if __name__ == "__main__":
    stage.main(EP)
