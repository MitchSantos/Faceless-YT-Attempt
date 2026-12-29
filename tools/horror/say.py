"""Narration in separate takes laid on a timeline with exact gaps, for stories with silence, choices and rewinds.
    python tools/horror/say.py wolf

EP["say"] is a list of dict(id, text) spoken takes and dict(id, hold=seconds) silent stretches, in order. Each take may
have pre / post silence. Writes <slug>_vo.mp3 and <slug>_vo.json: marks["id"] and marks["id_e"] are the start and end of
every entry, words are the captions. EP["spoken"] = {"Dokkoisho": "Doh-koy-show"} changes only what the voice reads.
"""
import base64
import importlib.util
import json
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "assets/horror"
VOICE = "iP95p4xoKVk53GoZ742B"      # Chris (down-to-earth, American)
SET = {"stability": 0.42, "similarity_boost": 0.8, "style": 0.15, "speed": 0.95}


VOICES = {"mask": ("XrExE9yKIg1WjnnlVkGX", {"stability": 0.44, "similarity_boost": 0.8, "style": 0.30, "speed": 0.76}),         # soft, close, very polite
          "mom": ("XrExE9yKIg1WjnnlVkGX", {"stability": 0.40, "similarity_boost": 0.8, "style": 0.35, "speed": 0.88}),          # the same voice, in a warm kitchen
          "wife": ("pFZP5JQG7iQjIQuC4Bku", {"stability": 0.42, "similarity_boost": 0.8, "style": 0.30, "speed": 0.84}),        # soft, close, a little amused
          "wifeo": ("pFZP5JQG7iQjIQuC4Bku", {"stability": 0.40, "similarity_boost": 0.8, "style": 0.38, "speed": 0.78}),       # the same woman forty years on
          "lily": ("pFZP5JQG7iQjIQuC4Bku", {"stability": 0.38, "similarity_boost": 0.8, "style": 0.25, "speed": 0.78}),
          "hag": ("Xb7hH8MSUJpSbSDYk0k2", {"stability": 0.30, "similarity_boost": 0.7, "style": 0.45, "speed": 0.72}),
          "tailypo": ("N2lVS1w4EtoT3dr4eOWO", {"stability": 0.30, "similarity_boost": 0.7, "style": 0.55, "speed": 0.74}),
          "kalli": ("N2lVS1w4EtoT3dr4eOWO", {"stability": 0.28, "similarity_boost": 0.7, "style": 0.60, "speed": 0.76}),
          "nishi": ("XrExE9yKIg1WjnnlVkGX", {"stability": 0.45, "similarity_boost": 0.8, "style": 0.30, "speed": 0.72}),
          "nishi3": ("XrExE9yKIg1WjnnlVkGX", {"stability": 0.62, "similarity_boost": 0.8, "style": 0.10, "speed": 0.70}),
          "ma": ("XrExE9yKIg1WjnnlVkGX", {"stability": 0.32, "similarity_boost": 0.8, "style": 0.40, "speed": 0.80}),
          "girl": ("EXAVITQu4vr4xnSDxMaL", {"stability": 0.40, "similarity_boost": 0.8, "style": 0.25, "speed": 0.82}),       # one woman, three ages
          "girl2": ("EXAVITQu4vr4xnSDxMaL", {"stability": 0.48, "similarity_boost": 0.8, "style": 0.15, "speed": 0.80}),
          "girl3": ("EXAVITQu4vr4xnSDxMaL", {"stability": 0.32, "similarity_boost": 0.75, "style": 0.40, "speed": 0.74}),
          "drowned": ("N2lVS1w4EtoT3dr4eOWO", {"stability": 0.34, "similarity_boost": 0.7, "style": 0.35, "speed": 0.72}),       # many at once
          "sly": ("EXAVITQu4vr4xnSDxMaL", {"stability": 0.60, "similarity_boost": 0.75, "style": 0.10, "speed": 0.74}),        # my own reflection, close to the glass
          "maya": ("cgSgspJ2msm6clMCkdW9", {"stability": 0.34, "similarity_boost": 0.78, "style": 0.50, "speed": 0.96}),         # eleven, afraid of nothing
          "kid": ("EXAVITQu4vr4xnSDxMaL", {"stability": 0.62, "similarity_boost": 0.75, "style": 0.08, "speed": 0.80}),        # flat and polite
          "dad": ("cjVigY5qzO86Huf0OWal", {"stability": 0.40, "similarity_boost": 0.8, "style": 0.30, "speed": 0.86}),        # on the telephone
          "mamm": ("Xb7hH8MSUJpSbSDYk0k2", {"stability": 0.40, "similarity_boost": 0.78, "style": 0.35, "speed": 0.80}),       # an old woman who is not done yet
          "mamm2": ("Xb7hH8MSUJpSbSDYk0k2", {"stability": 0.55, "similarity_boost": 0.78, "style": 0.15, "speed": 0.74}),
          "chief": ("N2lVS1w4EtoT3dr4eOWO", {"stability": 0.55, "similarity_boost": 0.7, "style": 0.20, "speed": 0.74}),         # he has walked this path for a very long time
          "tutu": ("Xb7hH8MSUJpSbSDYk0k2", {"stability": 0.50, "similarity_boost": 0.78, "style": 0.22, "speed": 0.80}),          # a grandmother who will not argue
          "mari": ("N2lVS1w4EtoT3dr4eOWO", {"stability": 0.38, "similarity_boost": 0.7, "style": 0.45, "speed": 0.78}),          # a skull that sings at the door
          "sis": ("EXAVITQu4vr4xnSDxMaL", {"stability": 0.32, "similarity_boost": 0.75, "style": 0.45, "speed": 0.95}),         # nine years old, always wins
          "sis2": ("EXAVITQu4vr4xnSDxMaL", {"stability": 0.40, "similarity_boost": 0.75, "style": 0.25, "speed": 0.84}),
          "dutch": ("JBFqnCBsd6RMkjVDRZzb", {"stability": 0.34, "similarity_boost": 0.8, "style": 0.35, "speed": 0.78}),       # worn out, polite, three hundred years at sea
          "trucker": ("nPczCjzI2devNBz1zQrb", {"stability": 0.40, "similarity_boost": 0.8, "style": 0.35, "speed": 0.86}),      # out of breath, and kind
          "ify": ("cgSgspJ2msm6clMCkdW9", {"stability": 0.36, "similarity_boost": 0.78, "style": 0.45, "speed": 0.92}),          # twelve, whispering with a torch under her chin, enjoying it
    "ranger": ("IKne3meq5aSn9XLyUdCD", {"stability": 0.62, "similarity_boost": 0.8, "style": 0.12, "speed": 0.84}),        # a guide who has told this joke a thousand times and doesn't smile
    "dadfork": ("cjVigY5qzO86Huf0OWal", {"stability": 0.30, "similarity_boost": 0.8, "style": 0.55, "speed": 1.02}),        # a father who has stopped laughing
    "ouch": ("N2lVS1w4EtoT3dr4eOWO", {"stability": 0.40, "similarity_boost": 0.8, "style": 0.40, "speed": 0.80}),        # something heavy that sat down on a fork
    "ozdad": ("IKne3meq5aSn9XLyUdCD", {"stability": 0.42, "similarity_boost": 0.8, "style": 0.30, "speed": 0.90}),        # an Australian who has an answer to everything
    "healer": ("XrExE9yKIg1WjnnlVkGX", {"stability": 0.44, "similarity_boost": 0.8, "style": 0.30, "speed": 0.80}),      # a grown woman, warm, in no hurry, a little amused
    "kratt": ("SOYHLrjzK2X1ezoPC6cr", {"stability": 0.42, "similarity_boost": 0.8, "style": 0.30, "speed": 0.78}),        # a pot with a crack in it; it has all night
    "donna": ("pFZP5JQG7iQjIQuC4Bku", dict(stability=0.48, similarity_boost=0.8, style=0.34, speed=0.86)),   # EP62: the landlady, she has said this many times
    "tala": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.44, similarity_boost=0.8, style=0.30, speed=0.93)),    # EP67: sixteen, says it as if it were nothing
    "tala2": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.50, similarity_boost=0.8, style=0.25, speed=0.86)),   # the same cousin, looking for me from very high up
    "pap": ("nPczCjzI2devNBz1zQrb", dict(stability=0.36, similarity_boost=0.8, style=0.50, speed=0.94)),     # EP70: a father in the snow without a coat, relieved
    "mill": ("N2lVS1w4EtoT3dr4eOWO", dict(stability=0.50, similarity_boost=0.8, style=0.28, speed=0.82)),    # EP82: the man at the old mill, very polite, a little under water
    "pros": ("cjVigY5qzO86Huf0OWal", dict(stability=0.34, similarity_boost=0.8, style=0.60, speed=0.98)),    # EP83: Dad, who only wants to look
    "prosx": ("cjVigY5qzO86Huf0OWal", dict(stability=0.34, similarity_boost=0.8, style=0.62, speed=0.94)),   # EP83: Dad, from a ledge under the edge of a cliff
    "pros2": ("cjVigY5qzO86Huf0OWal", dict(stability=0.30, similarity_boost=0.8, style=0.62, speed=0.90)),   # EP83: Dad, lying
    "cupboy": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.36, similarity_boost=0.8, style=0.40, speed=0.82)),  # EP82: seven, inside a cup since 1981, just woken up
    "cupboy2": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.36, similarity_boost=0.8, style=0.40, speed=0.82)), # EP82: the same voice. Not the same boy
    "ines": ("cgSgspJ2msm6clMCkdW9", dict(stability=0.32, similarity_boost=0.8, style=0.60, speed=1.02)),    # EP81: ten, helmet on, scared of nothing
    "baker": ("Xb7hH8MSUJpSbSDYk0k2", dict(stability=0.46, similarity_boost=0.8, style=0.35, speed=0.86)),   # EP81: up since three in the morning
    "roadie": ("cjVigY5qzO86Huf0OWal", dict(stability=0.36, similarity_boost=0.8, style=0.55, speed=1.00)),  # EP81: Dad, on his own road
    "biskid": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.40, similarity_boost=0.8, style=0.35, speed=0.86)),    # EP88: nine, polite to whatever is under her bed
    "mom90": ("XrExE9yKIg1WjnnlVkGX", dict(stability=0.34, similarity_boost=0.8, style=0.55, speed=0.94)),  # EP90: a mother who feels sorry for a man she has never met
    "walt90": ("nPczCjzI2devNBz1zQrb", dict(stability=0.58, similarity_boost=0.8, style=0.18, speed=0.84)),  # EP90: he fixes boats, and he has heard every joke there is
    "skog": ("pFZP5JQG7iQjIQuC4Bku", dict(stability=0.46, similarity_boost=0.8, style=0.38, speed=0.86)),  # EP91: a teacher with lovely manners, and nothing behind them
    "bub": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.30, similarity_boost=0.8, style=0.60, speed=1.00)),   # EP89: five, winning a board game, and he has forgotten the one word
    "biskid2": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.42, similarity_boost=0.8, style=0.30, speed=0.84)),   # the same, very relieved
    "nina": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.30, similarity_boost=0.8, style=0.58, speed=1.00)),    # EP70: eight, has waited for this all year
    "nina2": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.34, similarity_boost=0.8, style=0.52, speed=0.98)),   # the same girl, from the other side of the door
    "hush94": ("SAz9YHcvj6GT2YYXdXww", dict(stability=0.46, similarity_boost=0.8, style=0.12, speed=0.78)),  # EP94: a whisper on the telephone that could be anybody
    "kid94w": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.42, similarity_boost=0.8, style=0.35, speed=0.84)),  # EP94: the same whisper, now you know how old it is
    "kid94": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.36, similarity_boost=0.8, style=0.40, speed=0.94)),   # EP94: six, over a mug, not sorry
    "op94": ("cgSgspJ2msm6clMCkdW9", dict(stability=0.44, similarity_boost=0.8, style=0.35, speed=0.98)),    # EP94: the operator, chewing gum
    "mom94": ("XrExE9yKIg1WjnnlVkGX", dict(stability=0.36, similarity_boost=0.8, style=0.50, speed=1.00)),   # EP94: their real mother, from a phone booth
    "wap93s": ("JBFqnCBsd6RMkjVDRZzb", dict(stability=0.34, similarity_boost=0.8, style=0.52, speed=0.92)),  # EP93: a very polite gentleman the size of a bottle
    "wash95": ("Xb7hH8MSUJpSbSDYk0k2", dict(stability=0.52, similarity_boost=0.8, style=0.42, speed=0.88)),  # EP95: Tuesday, inside: very friendly, very clean
    "wash95d": ("Xb7hH8MSUJpSbSDYk0k2", dict(stability=0.50, similarity_boost=0.8, style=0.46, speed=0.86)),  # EP95: the same through a closed door
    "bro95": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.36, similarity_boost=0.8, style=0.45, speed=0.96)),   # EP95: five, new freckles
    "sis96": ("EXAVITQu4vr4xnSDxMaL", dict(stability=0.38, similarity_boost=0.8, style=0.35, speed=0.92)),   # EP96: the sister, seven, a matter of fact
    "post96": ("CwhRBWXzGAHq8TQ4Fs17", dict(stability=0.40, similarity_boost=0.8, style=0.45, speed=0.96)),   # EP96: the postman, cheerful, over the hedge
    "pip97": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.34, similarity_boost=0.8, style=0.45, speed=0.86)),   # EP97: as tall as a boot, very brave, scared stiff
    "pod97": ("EXAVITQu4vr4xnSDxMaL", dict(stability=0.32, similarity_boost=0.8, style=0.60, speed=0.98)),   # EP97: his whole village, very proud
    "dad97": ("cjVigY5qzO86Huf0OWal", dict(stability=0.34, similarity_boost=0.8, style=0.55, speed=0.94)),   # EP97: Dad, in his pajamas, across the lawn
    "drv98": ("nPczCjzI2devNBz1zQrb", dict(stability=0.50, similarity_boost=0.8, style=0.30, speed=0.88)),   # EP98: he has driven the last bus for forty years, and he is very tired and very kind
    "nob98": ("XrExE9yKIg1WjnnlVkGX", dict(stability=0.36, similarity_boost=0.8, style=0.35, speed=0.86)),   # EP98: nobody
    "slp98": ("pFZP5JQG7iQjIQuC4Bku", dict(stability=0.34, similarity_boost=0.8, style=0.45, speed=0.86)),   # EP98: an old lady who has just woken up
    "slp98b": ("SOYHLrjzK2X1ezoPC6cr", dict(stability=0.34, similarity_boost=0.8, style=0.55, speed=0.94)),  # EP98: a man who had a sandwich in 1987
    "slp98c": ("CwhRBWXzGAHq8TQ4Fs17", dict(stability=0.36, similarity_boost=0.8, style=0.50, speed=0.90)),  # EP98: a man with a very big telephone
    "aft99": ("nPczCjzI2devNBz1zQrb", dict(stability=0.52, similarity_boost=0.8, style=0.30, speed=0.74)),   # EP99: very polite, very tall, right behind you
    "aft99b": ("nPczCjzI2devNBz1zQrb", dict(stability=0.24, similarity_boost=0.8, style=0.62, speed=0.92)),  # EP99: the same, and now there is somebody behind HIM
    "bet99": ("cgSgspJ2msm6clMCkdW9", dict(stability=0.34, similarity_boost=0.8, style=0.45, speed=0.84)),   # EP99: wooden shoes, whispering
    "kid101": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.46, similarity_boost=0.8, style=0.25, speed=0.90)),  # EP101: whoever has just played, wide awake and quite sure
    "mach101": ("onwK4e9ZLuTAKqWW03F9", dict(stability=0.70, similarity_boost=0.8, style=0.10, speed=0.86)),  # EP101: the machine, pleased with you
    "umb102": ("JBFqnCBsd6RMkjVDRZzb", dict(stability=0.44, similarity_boost=0.8, style=0.30, speed=0.82)),  # EP102: he who opens the umbrella, kind, patient, very close to your ear
    "mom103": ("cgSgspJ2msm6clMCkdW9", dict(stability=0.42, similarity_boost=0.8, style=0.35, speed=0.90)),  # EP103: Mom, at the kitchen window, more puzzled than worried
    "mouse104": ("onwK4e9ZLuTAKqWW03F9", dict(stability=0.62, similarity_boost=0.8, style=0.12, speed=0.92)),  # EP104: the tooth mouse, a clerk; very small, very polite, in no hurry at all
    "gramp104": ("nPczCjzI2devNBz1zQrb", dict(stability=0.36, similarity_boost=0.8, style=0.45, speed=0.88)),  # EP104: Grandpa at breakfast, without his teeth
    "sis105": ("cgSgspJ2msm6clMCkdW9", dict(stability=0.40, similarity_boost=0.8, style=0.35, speed=0.86)),  # EP105: my sister; she is three, and she is right
    "yel106": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.28, similarity_boost=0.8, style=0.65, speed=1.0)),   # EP106: a girl on a hill, as loud as she can
    "bak106": ("CwhRBWXzGAHq8TQ4Fs17", dict(stability=0.44, similarity_boost=0.8, style=0.35, speed=0.86)),  # EP106: the baker, up all night anyway
    "bak106w": ("CwhRBWXzGAHq8TQ4Fs17", dict(stability=0.36, similarity_boost=0.8, style=0.40, speed=0.86)),  # the same man, whispering without moving his lips
    "nob110": ("CwhRBWXzGAHq8TQ4Fs17", dict(stability=0.50, similarity_boost=0.8, style=0.25, speed=0.84)),  # EP110: Nobody, a sailor who gave his name away
    "gia110": ("nPczCjzI2devNBz1zQrb", dict(stability=0.30, similarity_boost=0.8, style=0.65, speed=0.92)),  # EP110: the giant without his cheese
    "dad110": ("bIHbv24MWmeRgasZH58o", dict(stability=0.42, similarity_boost=0.8, style=0.40, speed=0.92)),  # EP110: Dad
    "mom110": ("XrExE9yKIg1WjnnlVkGX", dict(stability=0.42, similarity_boost=0.8, style=0.35, speed=0.90)),  # EP110: Mom
    "tail111": ("rfHVfqlu6LXw4vLf7q4i", dict(stability=0.55, similarity_boost=0.8, style=0.15, speed=0.82)),  # EP111: a tailor, older than any bed he stands by, and never in a hurry
    "old111": ("pqHfZKP75CvOlQylNhV4", dict(stability=0.40, similarity_boost=0.8, style=0.38, speed=0.88)),  # EP111: whoever has been telling this, all along
    "sis112": ("cgSgspJ2msm6clMCkdW9", dict(stability=0.42, similarity_boost=0.8, style=0.30, speed=0.88)),  # EP112: my big sister, twelve, tired, and very good at dancing
    "tall112": ("JBFqnCBsd6RMkjVDRZzb", dict(stability=0.50, similarity_boost=0.8, style=0.30, speed=0.80)),  # EP112: the tallest dancer; he has not said a word for three hundred years
    "tro113": ("N2lVS1w4EtoT3dr4eOWO", dict(stability=0.36, similarity_boost=0.8, style=0.45, speed=0.86)),  # EP113: the troll; enormous, wet, whispering, and frightened out of his moss
    "big113": ("rfHVfqlu6LXw4vLf7q4i", dict(stability=0.48, similarity_boost=0.8, style=0.35, speed=0.84)),  # EP113: Somebody Bigger
    "bro113": ("cgSgspJ2msm6clMCkdW9", dict(stability=0.34, similarity_boost=0.8, style=0.50, speed=0.90)),  # EP113: my brother, five, very pleased with his idea
    "bro114": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.38, similarity_boost=0.8, style=0.45, speed=0.90)),   # EP114: my brother, ten, five days behind a goose
    "sis116": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.30, similarity_boost=0.8, style=0.65, speed=0.96)),   # EP116: my little sister, six, extremely proud of her number
    "pan117": ("pFZP5JQG7iQjIQuC4Bku", dict(stability=0.42, similarity_boost=0.8, style=0.40, speed=0.78)),   # EP117: whoever looks in every night; enormous, young, and very tired
    "med118": ("hpp4J3VqNfWAUOO0d1Us", dict(stability=0.42, similarity_boost=0.8, style=0.45, speed=0.86)),   # EP118: our hairdresser: warm, amused, never in a hurry
    "bro118": ("cgSgspJ2msm6clMCkdW9", dict(stability=0.28, similarity_boost=0.8, style=0.70, speed=0.96)),   # EP118: my little brother, five, dizzy and delighted
    "ech119": ("iP95p4xoKVk53GoZ742B", dict(stability=0.28, similarity_boost=0.8, style=0.70, speed=0.92)),   # EP119: my echo: my own voice, from the other side of the valley
    "sho119": ("iP95p4xoKVk53GoZ742B", dict(stability=0.28, similarity_boost=0.8, style=0.70, speed=0.96)),   # EP119: me, as loud as I can
    "wis119": ("iP95p4xoKVk53GoZ742B", dict(stability=0.60, similarity_boost=0.8, style=0.10, speed=0.80)),   # EP119: my echo, very quiet
    "giant108": ("nPczCjzI2devNBz1zQrb", dict(stability=0.52, similarity_boost=0.8, style=0.20, speed=0.80)),  # EP108: he who has no heart in his body; enormous, and shy
    "weave109": ("SAz9YHcvj6GT2YYXdXww", dict(stability=0.40, similarity_boost=0.8, style=0.45, speed=0.78)),  # EP109: whoever is at the other end of the thread
    "crk107": ("JBFqnCBsd6RMkjVDRZzb", dict(stability=0.55, similarity_boost=0.8, style=0.20, speed=0.80)),  # EP107: the crooked man, very polite
    "dad107": ("cjVigY5qzO86Huf0OWal", dict(stability=0.42, similarity_boost=0.8, style=0.35, speed=0.92)),  # EP107: Dad and his spirit level
    "bak106f": ("CwhRBWXzGAHq8TQ4Fs17", dict(stability=0.28, similarity_boost=0.8, style=0.65, speed=0.96)),  # the same man, far down in the town
    "hil100": ("SAz9YHcvj6GT2YYXdXww", dict(stability=0.50, similarity_boost=0.8, style=0.30, speed=0.84)),  # EP100: the hill, very polite, more than one of them, like cups on a shelf
    "fin100": ("cgSgspJ2msm6clMCkdW9", dict(stability=0.34, similarity_boost=0.8, style=0.50, speed=0.94)),  # EP100: the little brother, six, thinks about cake
    "wap93b": ("JBFqnCBsd6RMkjVDRZzb", dict(stability=0.50, similarity_boost=0.8, style=0.30, speed=0.84)),  # EP93: the same gentleman, as tall as the church
    "unc92": ("CwhRBWXzGAHq8TQ4Fs17", dict(stability=0.56, similarity_boost=0.8, style=0.16, speed=0.84)),  # EP92: my uncle, who has drummed for this street for thirty years and does not raise his voice
    "coach": ("CwhRBWXzGAHq8TQ4Fs17", dict(stability=0.45, similarity_boost=0.8, style=0.30, speed=0.92)),   # EP69: skating coach, a thermos, no doubts
    "lad": ("bIHbv24MWmeRgasZH58o", dict(stability=0.35, similarity_boost=0.8, style=0.45, speed=0.96)),     # a boy with a flat tire, very friendly
    "lad2": ("bIHbv24MWmeRgasZH58o", dict(stability=0.55, similarity_boost=0.8, style=0.20, speed=0.84)),    # the same boy, who has all the time in the world
    "fogs": ("pFZP5JQG7iQjIQuC4Bku", dict(stability=0.60, similarity_boost=0.8, style=0.15, speed=0.80)),    # three women, one breath
    "june": ("EXAVITQu4vr4xnSDxMaL", dict(stability=0.40, similarity_boost=0.8, style=0.38, speed=0.97)),    # EP68: thirteen, had one job that day
    "ollie": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.28, similarity_boost=0.8, style=0.62, speed=1.02)),   # EP68: five, and the loudest thing in the parade
    "walter": ("nPczCjzI2devNBz1zQrb", dict(stability=0.38, similarity_boost=0.8, style=0.50, speed=1.00)),  # EP68: a man in a fish mask
    "agnes": ("Xb7hH8MSUJpSbSDYk0k2", dict(stability=0.36, similarity_boost=0.8, style=0.52, speed=1.00)),   # EP68: a lady across the street
    "rouge": ("JBFqnCBsd6RMkjVDRZzb", dict(stability=0.48, similarity_boost=0.8, style=0.30, speed=0.84)),   # EP68: older than the streets, and honestly curious
    "nuno": ("pqHfZKP75CvOlQylNhV4", dict(stability=0.30, similarity_boost=0.8, style=0.60, speed=1.00)),    # EP67: twelve centimetres tall and delighted
    "nuno2": ("pqHfZKP75CvOlQylNhV4", dict(stability=0.55, similarity_boost=0.8, style=0.20, speed=0.84)),   # the same old man, if you were the small one
    "tall": ("nPczCjzI2devNBz1zQrb", dict(stability=0.60, similarity_boost=0.8, style=0.15, speed=0.84)),    # somebody on the way home, taller than the clouds, and polite
    "lena": ("cgSgspJ2msm6clMCkdW9", dict(stability=0.38, similarity_boost=0.8, style=0.42, speed=0.98)),    # EP66: eleven, has an opinion on everything, and a goat
    "halb": ("onwK4e9ZLuTAKqWW03F9", dict(stability=0.36, similarity_boost=0.8, style=0.45, speed=0.92)),    # EP71: the neighbour. Friendly, a little short of breath, one side of a voice
    "mum": ("pFZP5JQG7iQjIQuC4Bku", dict(stability=0.38, similarity_boost=0.8, style=0.45, speed=0.92)),     # EP71: a mother calling from the kitchen
    "miss": ("XrExE9yKIg1WjnnlVkGX", dict(stability=0.34, similarity_boost=0.8, style=0.50, speed=0.80)),    # EP72: our teacher, very quietly
    "dee": ("hpp4J3VqNfWAUOO0d1Us", dict(stability=0.38, similarity_boost=0.8, style=0.45, speed=0.84)),     # EP73: my aunt, who drives a taxi
    "contrary": ("nPczCjzI2devNBz1zQrb", dict(stability=0.52, similarity_boost=0.8, style=0.30, speed=0.80)),   # EP85: as big as a hill, and it is only asking
    "glaz": ("JBFqnCBsd6RMkjVDRZzb", dict(stability=0.60, similarity_boost=0.8, style=0.12, speed=0.86)),     # EP86: a glazier with pins in his mouth
    "glaz2": ("JBFqnCBsd6RMkjVDRZzb", dict(stability=0.60, similarity_boost=0.8, style=0.12, speed=0.86)),    # the same, remembered
    "olek": ("bIHbv24MWmeRgasZH58o", dict(stability=0.26, similarity_boost=0.8, style=0.60, speed=1.06)),     # the boy, in the middle of his sentence
    "mehri": ("hpp4J3VqNfWAUOO0d1Us", dict(stability=0.34, similarity_boost=0.8, style=0.45, speed=0.84)),      # EP85: Mom, who has waited for three hours
    "mehri2": ("hpp4J3VqNfWAUOO0d1Us", dict(stability=0.28, similarity_boost=0.8, style=0.70, speed=0.96)),     # and as loud as she can
    "mina": ("cgSgspJ2msm6clMCkdW9", dict(stability=0.36, similarity_boost=0.8, style=0.50, speed=0.98)),       # my little sister, five
    "wren": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.34, similarity_boost=0.8, style=0.42, speed=0.92)),    # EP74: six, on the steps of the last house, not afraid at all
    "vera": ("cgSgspJ2msm6clMCkdW9", dict(stability=0.34, similarity_boost=0.8, style=0.30, speed=0.80)),     # EP79: the girl at the spring, asking what she always asks
    "vera2": ("cgSgspJ2msm6clMCkdW9", dict(stability=0.32, similarity_boost=0.8, style=0.45, speed=0.88)),    # EP79: the same girl, who has just remembered her shoes
    "vmom": ("pFZP5JQG7iQjIQuC4Bku", dict(stability=0.36, similarity_boost=0.8, style=0.42, speed=0.88)),     # EP79: my mom at the fire
    "murdo": ("pqHfZKP75CvOlQylNhV4", dict(stability=0.34, similarity_boost=0.8, style=0.42, speed=0.82)),   # EP77: ninety-one, his last night, clear in his head
    "log9": ("pqHfZKP75CvOlQylNhV4", dict(stability=0.44, similarity_boost=0.8, style=0.30, speed=0.88)),    # EP76: the first lookout
    "log10": ("nPczCjzI2devNBz1zQrb", dict(stability=0.42, similarity_boost=0.8, style=0.36, speed=0.92)),   # EP76: the one after him, friendly, going up to say hello
    "log12": ("cgSgspJ2msm6clMCkdW9", dict(stability=0.42, similarity_boost=0.8, style=0.34, speed=0.90)),   # EP76: the one after me, writes her first line
    "taiko": ("Xb7hH8MSUJpSbSDYk0k2", dict(stability=0.46, similarity_boost=0.8, style=0.40, speed=0.92)),   # EP75: teaches the big drum, has met it herself
    "mio": ("FGY2WhTYpPnrIDTdsKH5", dict(stability=0.36, similarity_boost=0.8, style=0.40, speed=0.86)),     # EP75: six, in a yellow raincoat, whispers
    "green": ("onwK4e9ZLuTAKqWW03F9", dict(stability=0.55, similarity_boost=0.8, style=0.20, speed=0.84)),   # EP66: the man in green. He is very polite and has all the time in the world
    "huck": ("N2lVS1w4EtoT3dr4eOWO", dict(stability=0.36, similarity_boost=0.8, style=0.50, speed=0.84)),    # EP65: a small old man right behind your ear, very pleased with you
    "mama": ("XrExE9yKIg1WjnnlVkGX", dict(stability=0.42, similarity_boost=0.8, style=0.35, speed=0.93)),    # Mom at the front door, flour on her hands
    "dok": ("pNInz6obpgDQGcFmaJgB", dict(stability=0.30, similarity_boost=0.8, style=0.60, speed=0.96)),     # EP63: very big, very cheerful, hasn't had a match in weeks
    "dok2": ("pNInz6obpgDQGcFmaJgB", dict(stability=0.46, similarity_boost=0.8, style=0.35, speed=0.88)),    # the same, right behind you
    "juan": ("nPczCjzI2devNBz1zQrb", dict(stability=0.50, similarity_boost=0.8, style=0.28, speed=0.90)),     # EP64: the eldest of seven brothers, gentle, has worked since four
    "juan2": ("nPczCjzI2devNBz1zQrb", dict(stability=0.58, similarity_boost=0.8, style=0.22, speed=0.82)),    # the same through an inch of wood, very close to it
    "driver": ("cjVigY5qzO86Huf0OWal", dict(stability=0.42, similarity_boost=0.8, style=0.30, speed=0.93)),  # the man who drives the last bus, and isn't joking
    "monk": ("SAz9YHcvj6GT2YYXdXww", dict(stability=0.46, similarity_boost=0.8, style=0.22, speed=0.80)),    # the little one from the well: kind, and very old
    "edad": ("bIHbv24MWmeRgasZH58o", dict(stability=0.40, similarity_boost=0.8, style=0.30, speed=0.92)),    # EP61: Dad behind the front door
    "edad2": ("bIHbv24MWmeRgasZH58o", dict(stability=0.55, similarity_boost=0.8, style=0.12, speed=0.84)),   # the one next to me on the couch
    "edad3": ("bIHbv24MWmeRgasZH58o", dict(stability=0.38, similarity_boost=0.8, style=0.40, speed=0.96)),   # Dad in the hall
    "tio": ("CwhRBWXzGAHq8TQ4Fs17", dict(stability=0.36, similarity_boost=0.8, style=0.45, speed=0.98)),   # EP60: my uncle, out of breath, on the pier
    "boss": ("CwhRBWXzGAHq8TQ4Fs17", {"stability": 0.40, "similarity_boost": 0.8, "style": 0.42, "speed": 0.92}),         # EP56: a man who has never been told no
    "boss2": ("CwhRBWXzGAHq8TQ4Fs17", {"stability": 0.62, "similarity_boost": 0.8, "style": 0.10, "speed": 0.80}),        # the same man, much later, from the other side of the door
    "usta": ("pqHfZKP75CvOlQylNhV4", {"stability": 0.42, "similarity_boost": 0.8, "style": 0.34, "speed": 0.94}),        # EP59: he has made tea for fifty years
    "usta2": ("pqHfZKP75CvOlQylNhV4", {"stability": 0.72, "similarity_boost": 0.8, "style": 0.05, "speed": 0.82}),       # what says the same words behind the door
    "kara": ("xWY1l40tqoiPeKEuBpJV", {"stability": 0.62, "similarity_boost": 0.8, "style": 0.12, "speed": 0.78}),        # it asks, politely
    "wode": ("rfHVfqlu6LXw4vLf7q4i", {"stability": 0.55, "similarity_boost": 0.8, "style": 0.22, "speed": 0.82}),         # he who hunts: very old, in no hurry, almost friendly
    "nak": ("hpp4J3VqNfWAUOO0d1Us", {"stability": 0.46, "similarity_boost": 0.8, "style": 0.24, "speed": 0.78}),          # a young wife, soft, glad he is home
    "ferry": ("nPczCjzI2devNBz1zQrb", {"stability": 0.40, "similarity_boost": 0.8, "style": 0.34, "speed": 0.80}),        # an old man with an oar, not looking round
    "spring": ("N2lVS1w4EtoT3dr4eOWO", {"stability": 0.34, "similarity_boost": 0.8, "style": 0.48, "speed": 0.92}),       # a policeman in a hurry, at a gate, 1838
    "spring2": ("N2lVS1w4EtoT3dr4eOWO", {"stability": 0.42, "similarity_boost": 0.8, "style": 0.42, "speed": 0.78}),      # the same man, close, not a policeman
    "judge": ("JBFqnCBsd6RMkjVDRZzb", {"stability": 0.46, "similarity_boost": 0.8, "style": 0.34, "speed": 0.84}),        # bored and careful, high up in a wooden room
    "alsop": ("pFZP5JQG7iQjIQuC4Bku", {"stability": 0.46, "similarity_boost": 0.8, "style": 0.32, "speed": 0.88}),        # eighteen, and quite sure
    "stocky": ("JBFqnCBsd6RMkjVDRZzb", {"stability": 0.40, "similarity_boost": 0.8, "style": 0.35, "speed": 0.82}),       # an old man at a fuel pump
    "amaka": ("EXAVITQu4vr4xnSDxMaL", {"stability": 0.44, "similarity_boost": 0.78, "style": 0.30, "speed": 0.80}),        # twelve, and so tired
    "madam": ("Xb7hH8MSUJpSbSDYk0k2", {"stability": 0.62, "similarity_boost": 0.8, "style": 0.10, "speed": 0.78}),         # a teacher: she never had to raise her voice
    "ted": ("JBFqnCBsd6RMkjVDRZzb", {"stability": 0.40, "similarity_boost": 0.78, "style": 0.34, "speed": 0.86}),        # a man from the north who has seen this before
          "tess": ("EXAVITQu4vr4xnSDxMaL", {"stability": 0.45, "similarity_boost": 0.75, "style": 0.25, "speed": 0.92}),      # five, puzzled, not afraid
          "gramps": ("pqHfZKP75CvOlQylNhV4", {"stability": 0.36, "similarity_boost": 0.8, "style": 0.40, "speed": 0.88}),     # an old man who means it
          "grampst": ("pqHfZKP75CvOlQylNhV4", {"stability": 0.32, "similarity_boost": 0.8, "style": 0.45, "speed": 0.95}),    # the same man, on the telephone, afraid
          "grampsh": ("pqHfZKP75CvOlQylNhV4", {"stability": 0.58, "similarity_boost": 0.8, "style": 0.12, "speed": 0.78}),    # his voice, out of the wrong head
          "yuki": ("XrExE9yKIg1WjnnlVkGX", {"stability": 0.50, "similarity_boost": 0.8, "style": 0.20, "speed": 0.74}),       # quiet, close, without any warmth
          "whisper": ("EXAVITQu4vr4xnSDxMaL", {"stability": 0.55, "similarity_boost": 0.75, "style": 0.10, "speed": 0.78}),    # a child on the back seat, very quiet
          "lift": ("cgSgspJ2msm6clMCkdW9", {"stability": 0.52, "similarity_boost": 0.8, "style": 0.12, "speed": 0.82}),       # a polite young neighbour who has asked this many times
          "bro": ("cjVigY5qzO86Huf0OWal", {"stability": 0.34, "similarity_boost": 0.8, "style": 0.42, "speed": 0.92}),         # your brother, calling between the trees
          "bro2": ("cjVigY5qzO86Huf0OWal", {"stability": 0.55, "similarity_boost": 0.8, "style": 0.15, "speed": 0.76}),        # the same voice, from much too high up
          "host": ("onwK4e9ZLuTAKqWW03F9", {"stability": 0.46, "similarity_boost": 0.8, "style": 0.30, "speed": 0.82}),        # rich, polite, never in a hurry
          "amah": ("XrExE9yKIg1WjnnlVkGX", {"stability": 0.36, "similarity_boost": 0.8, "style": 0.35, "speed": 0.76}),        # somebody's mother, close to tears, happy
          "clerk": ("JBFqnCBsd6RMkjVDRZzb", {"stability": 0.48, "similarity_boost": 0.8, "style": 0.28, "speed": 0.84}),       # a very good hotel, and very sorry
          "bride": ("cgSgspJ2msm6clMCkdW9", {"stability": 0.52, "similarity_boost": 0.8, "style": 0.20, "speed": 0.80}),       # sweet, light, a little flat
          "gran": ("XrExE9yKIg1WjnnlVkGX", {"stability": 0.38, "similarity_boost": 0.8, "style": 0.40, "speed": 0.80}),        # a mountain grandmother, warm
          "cook": ("nPczCjzI2devNBz1zQrb", {"stability": 0.44, "similarity_boost": 0.8, "style": 0.34, "speed": 0.90}),       # a lumber camp cook, in charge of the rules
          "jon": ("TX3LPaxmHKxFdv7VOQHJ", {"stability": 0.50, "similarity_boost": 0.8, "style": 0.25, "speed": 0.84}),        # a young man in love, on a horse
          "draug": ("TX3LPaxmHKxFdv7VOQHJ", {"stability": 0.36, "similarity_boost": 0.8, "style": 0.35, "speed": 0.72}),      # the same one, a week under the ice
          "soba": ("N2lVS1w4EtoT3dr4eOWO", {"stability": 0.46, "similarity_boost": 0.8, "style": 0.30, "speed": 0.86}),       # an old man, kind, at a noodle cart
          "phonev": ("FGY2WhTYpPnrIDTdsKH5", {"stability": 0.85, "similarity_boost": 0.8, "style": 0.0, "speed": 0.98}),       # the voice of a telephone
          "abuela": ("XrExE9yKIg1WjnnlVkGX", {"stability": 0.40, "similarity_boost": 0.8, "style": 0.42, "speed": 0.82}),      # a grandmother in Guatemala: glad to see you
          "abuelo": ("XrExE9yKIg1WjnnlVkGX", {"stability": 0.46, "similarity_boost": 0.8, "style": 0.30, "speed": 0.78}),      # the same words from something that only looks like her
          "muhme": ("Xb7hH8MSUJpSbSDYk0k2", {"stability": 0.44, "similarity_boost": 0.8, "style": 0.34, "speed": 0.84}),       # the old woman next door: kind, and sure of herself
          "mawmaw": ("XrExE9yKIg1WjnnlVkGX", {"stability": 0.36, "similarity_boost": 0.8, "style": 0.44, "speed": 0.86}),      # a grandmother on the bayou, on the telephone from the hospital
          "remy": ("N2lVS1w4EtoT3dr4eOWO", {"stability": 0.48, "similarity_boost": 0.8, "style": 0.30, "speed": 0.80}),        # uncle Remy, slow and friendly
          "rouga": ("N2lVS1w4EtoT3dr4eOWO", {"stability": 0.42, "similarity_boost": 0.8, "style": 0.40, "speed": 0.74}),       # the same voice, from a longer throat
          "wechsel": ("N2lVS1w4EtoT3dr4eOWO", {"stability": 0.30, "similarity_boost": 0.8, "style": 0.62, "speed": 0.86}),     # very old, very amused, in a cradle
          "notgran": ("XrExE9yKIg1WjnnlVkGX", {"stability": 0.42, "similarity_boost": 0.8, "style": 0.34, "speed": 0.76}),    # the same voice through a door, from something else
          "yaga": ("Xb7hH8MSUJpSbSDYk0k2", {"stability": 0.34, "similarity_boost": 0.75, "style": 0.45, "speed": 0.88})}     # say entries: voice="lily"
# colour on the voices that are not the narrator: the same time, so the word times still hold
FX = {"whisper": "asetrate=44100*1.19,aresample=44100,atempo=0.840336,highpass=f=520,treble=g=7:f=5200,aecho=0.9:0.30:9|17:0.16|0.10,acompressor=threshold=0.08:ratio=3,volume=1.05",
      "lift": "highpass=f=170,treble=g=2:f=4800,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.40:13|27|44:0.24|0.17|0.10,volume=1.35",
      "mask": "highpass=f=150,treble=g=3:f=5000,aecho=0.9:0.32:29|61:0.16|0.09,acompressor=threshold=0.1:ratio=3,volume=1.35",
      "mom": "highpass=f=130,treble=g=1:f=5000,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.25:11|23:0.10|0.05,volume=1.30",
      "ify": "asetrate=44100*1.10,aresample=44100,atempo=0.909091,highpass=f=190,treble=g=2:f=4500,aecho=0.9:0.25:17|29:0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=3.90",
    "ranger": "highpass=f=90,bass=g=2:f=170,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.22:23|51:0.08|0.05,volume=7.30",
    "dadfork": "highpass=f=110,treble=g=1:f=4500,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.22:11|19:0.10|0.06,volume=5.90",
    "ouch": "asetrate=44100*0.70,aresample=44100,atempo=1.25,highpass=f=70,bass=g=4:f=130,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.30:29|67:0.14|0.08,volume=6.20",
    "ozdad": "highpass=f=100,treble=g=1:f=4500,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.28:9|17:0.10|0.06,volume=5.40",
    "healer": "highpass=f=110,treble=g=2:f=5000,aecho=0.9:0.30:29|61|113:0.16|0.11|0.07,acompressor=threshold=0.1:ratio=3,volume=2.40,alimiter=limit=0.8:level=0",
    "kratt": "asetrate=44100*0.84,aresample=44100,atempo=1.190476,highpass=f=75,aecho=0.9:0.55:9|17|29|43:0.42|0.33|0.24|0.15,treble=g=3:f=3500,acompressor=threshold=0.1:ratio=3,volume=1.85,alimiter=limit=0.8:level=0",
    "donna": "asetrate=44100*0.96,aresample=44100,atempo=1.041667,highpass=f=100,aecho=0.9:0.35:29|67:0.14|0.08,acompressor=threshold=0.1:ratio=3,volume=3.15,alimiter=limit=0.8:level=0",
    "tala": "highpass=f=130,treble=g=1.5:f=4500,acompressor=threshold=0.1:ratio=3,volume=1.50,alimiter=limit=0.8:level=0",
    "tala2": "asetrate=44100*0.70,aresample=44100,atempo=1.25,highpass=f=50,bass=g=5:f=130,aecho=0.9:0.45:90|210|380:0.30|0.20|0.12,acompressor=threshold=0.1:ratio=3,volume=2.40,alimiter=limit=0.8:level=0",
    "coach": "highpass=f=85,treble=g=1.0:f=4000,aecho=0.9:0.2:61|113:0.07|0.05,acompressor=threshold=0.1:ratio=3,volume=5.4,alimiter=limit=0.8:level=0",
    "lad": "asetrate=44100*1.16,aresample=44100,atempo=0.862069,highpass=f=130,aecho=0.9:0.3:83|171:0.12|0.08,acompressor=threshold=0.1:ratio=3,volume=2.6,alimiter=limit=0.8:level=0",
    "lad2": "asetrate=44100*1.16,aresample=44100,atempo=0.862069,highpass=f=130,aecho=0.9:0.5:110|230|390:0.26|0.18|0.12,acompressor=threshold=0.1:ratio=3,volume=2.6,alimiter=limit=0.8:level=0",
    "fogs": "chorus=0.6:0.9:43|61|79:0.42|0.36|0.30:0.30|0.42|0.24:2.0|2.4|1.7,highpass=f=170,treble=g=4:f=5000,aecho=0.9:0.55:70|160|310:0.32|0.24|0.16,acompressor=threshold=0.1:ratio=3,volume=2.6,alimiter=limit=0.8:level=0",
    "pap": "highpass=f=80,aecho=0.9:0.25:31|83:0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=3.6,alimiter=limit=0.8:level=0",
    "mill": "asetrate=44100*0.95,aresample=44100,atempo=1.0526,highpass=f=70,bass=g=3:f=180,lowpass=f=6500,chorus=0.7:0.9:41|57:0.22|0.16:0.33|0.21:1.6|2.1,acompressor=threshold=0.1:ratio=3,volume=1.75,alimiter=limit=0.8:level=0",
    "pros": "highpass=f=95,treble=g=1:f=3800,acompressor=threshold=0.1:ratio=3,volume=1.80,alimiter=limit=0.8:level=0",
    "prosx": "highpass=f=140,lowpass=f=4600,aecho=0.85:0.55:170|310|520:0.34|0.24|0.15,acompressor=threshold=0.1:ratio=3,volume=2.6,alimiter=limit=0.8:level=0",
    "pros2": "highpass=f=95,treble=g=1:f=3800,acompressor=threshold=0.1:ratio=3,volume=1.80,alimiter=limit=0.8:level=0",
    "cupboy": "asetrate=44100*1.17,aresample=44100,atempo=0.90,highpass=f=260,lowpass=f=4200,equalizer=f=1250:t=q:w=1.6:g=5,aecho=0.85:0.45:7|13|19:0.42|0.30|0.20,acompressor=threshold=0.1:ratio=3,volume=2.0,alimiter=limit=0.8:level=0",
    "cupboy2": "asetrate=44100*1.17,aresample=44100,atempo=0.90,highpass=f=300,lowpass=f=3300,equalizer=f=1250:t=q:w=1.6:g=6,aecho=0.85:0.5:7|13|19:0.45|0.33|0.24,acompressor=threshold=0.1:ratio=3,volume=2.0,alimiter=limit=0.8:level=0",
    "ines": "asetrate=44100*1.10,aresample=44100,atempo=0.935,highpass=f=170,treble=g=1.5:f=4200,aecho=0.9:0.2:37|83:0.09|0.05,acompressor=threshold=0.1:ratio=3,volume=4.1,alimiter=limit=0.8:level=0",
    "baker": "highpass=f=110,equalizer=f=280:t=q:w=1:g=2,aecho=0.9:0.25:23|59:0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=3.2,alimiter=limit=0.8:level=0",
    "roadie": "highpass=f=95,treble=g=1:f=3800,aecho=0.9:0.25:61|143:0.10|0.07,acompressor=threshold=0.1:ratio=3,volume=4.0,alimiter=limit=0.8:level=0",
    "nina": "asetrate=44100*1.16,aresample=44100,atempo=0.905,highpass=f=170,treble=g=1.5:f=4200,aecho=0.9:0.2:41|97:0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=4.0,alimiter=limit=0.8:level=0",
    "nina2": "asetrate=44100*1.16,aresample=44100,atempo=0.905,highpass=f=170,lowpass=f=2600,aecho=0.9:0.4:17|29:0.20|0.12,acompressor=threshold=0.1:ratio=3,volume=1.7,alimiter=limit=0.8:level=0",
    "june": "asetrate=44100*1.05,aresample=44100,atempo=0.952381,highpass=f=110,treble=g=1.5:f=4500,acompressor=threshold=0.1:ratio=3,volume=0.92,alimiter=limit=0.8:level=0",
    "ollie": "asetrate=44100*1.24,aresample=44100,atempo=0.86,highpass=f=190,treble=g=2:f=4200,aecho=0.9:0.2:37|83:0.12|0.07,acompressor=threshold=0.1:ratio=3,volume=3.1,alimiter=limit=0.8:level=0",
    "walter": "highpass=f=140,lowpass=f=4200,aecho=0.9:0.45:11|23|71:0.26|0.16|0.10,acompressor=threshold=0.1:ratio=3,volume=2.8,alimiter=limit=0.8:level=0",
    "agnes": "highpass=f=190,lowpass=f=5200,aecho=0.9:0.40:47|113|190:0.20|0.13|0.07,acompressor=threshold=0.1:ratio=3,volume=2.2,alimiter=limit=0.8:level=0",
    "rouge": "asetrate=44100*0.82,aresample=44100,atempo=1.219512,highpass=f=55,bass=g=4:f=130,aecho=0.9:0.3:13|29|47:0.16|0.11|0.07,acompressor=threshold=0.1:ratio=3,volume=3.6,alimiter=limit=0.8:level=0",
    "nuno": "asetrate=44100*1.30,aresample=44100,atempo=0.80,highpass=f=240,equalizer=f=2400:t=q:w=1.2:g=4,aecho=0.9:0.2:7|13:0.14|0.08,acompressor=threshold=0.1:ratio=3,volume=4.6,alimiter=limit=0.8:level=0",
    "nuno2": "asetrate=44100*0.66,aresample=44100,atempo=1.32,highpass=f=42,bass=g=6:f=110,aecho=0.9:0.45:110|240|430:0.30|0.22|0.14,acompressor=threshold=0.1:ratio=3,volume=2.50,alimiter=limit=0.8:level=0",
    "tall": "asetrate=44100*0.74,aresample=44100,atempo=1.20,highpass=f=42,bass=g=5:f=110,aecho=0.9:0.5:130|290|520:0.32|0.24|0.16,acompressor=threshold=0.1:ratio=3,volume=2.70,alimiter=limit=0.8:level=0",
    "lena": "asetrate=44100*1.035,aresample=44100,atempo=0.966184,highpass=f=110,treble=g=1.5:f=4500,acompressor=threshold=0.1:ratio=3,volume=1.42,alimiter=limit=0.8:level=0",
    "halb": "asetrate=44100*1.03,aresample=44100,atempo=0.970874,highpass=f=210,treble=g=3:f=3600,aecho=0.9:0.24:19|43:0.16|0.08,acompressor=threshold=0.1:ratio=3,volume=5.2,alimiter=limit=0.8:level=0",
    "mum": "highpass=f=140,treble=g=1:f=4500,aecho=0.9:0.25:23|47:0.18|0.10,acompressor=threshold=0.1:ratio=3,volume=3.1,alimiter=limit=0.8:level=0",
    "miss": "highpass=f=110,asetrate=44100*0.94,aresample=44100,aecho=0.9:0.28:37|83|151:0.16|0.10|0.05,acompressor=threshold=0.1:ratio=3,volume=2.6,alimiter=limit=0.8:level=0",
    "dee": "highpass=f=100,asetrate=44100*0.93,aresample=44100,aecho=0.9:0.25:9|19:0.14|0.08,acompressor=threshold=0.1:ratio=3,volume=2.2,alimiter=limit=0.8:level=0",
    "contrary": "asetrate=44100*0.70,aresample=44100,atempo=1.28,highpass=f=40,bass=g=6:f=105,aecho=0.9:0.5:170|360|640:0.30|0.22|0.15,acompressor=threshold=0.1:ratio=3,volume=2.70,alimiter=limit=0.8:level=0",
    "glaz": "highpass=f=85,bass=g=2:f=130,aecho=0.9:0.25:27|49:0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=3.5,alimiter=limit=0.8:level=0",
    "glaz2": "highpass=f=260,lowpass=f=2600,aecho=0.9:0.6:120|260|410:0.38|0.28|0.18,acompressor=threshold=0.1:ratio=3,volume=2.7,alimiter=limit=0.8:level=0",
    "olek": "asetrate=44100*1.20,aresample=44100,atempo=0.833333,highpass=f=140,aecho=0.9:0.42:61|127|210:0.22|0.15|0.09,acompressor=threshold=0.1:ratio=3,volume=2.6,alimiter=limit=0.8:level=0",
    "mehri": "highpass=f=110,aecho=0.9:0.25:11|23:0.11|0.06,acompressor=threshold=0.1:ratio=3,volume=4.4,alimiter=limit=0.8:level=0",
    "mehri2": "highpass=f=120,aecho=0.9:0.28:13|29:0.14|0.08,acompressor=threshold=0.1:ratio=3,volume=2.9,alimiter=limit=0.8:level=0",
    "biskid": "asetrate=44100*1.17,aresample=44100,atempo=0.90,highpass=f=190,treble=g=1.2:f=4200,acompressor=threshold=0.1:ratio=3,volume=1.5,alimiter=limit=0.8:level=0",
    "mom90": "highpass=f=120,treble=g=1:f=5000,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.25:13|29:0.10|0.05,volume=2.6,alimiter=limit=0.8:level=0",
    "hush94": "highpass=f=200,afftfilt=real='hypot(re,im)*cos((random(0)*2-1)*2*3.14)':imag='hypot(re,im)*sin((random(1)*2-1)*2*3.14)':win_size=512:overlap=0.75,highpass=f=420,lowpass=f=3600,treble=g=5:f=2200,acompressor=threshold=0.06:ratio=4,aecho=0.9:0.25:7|15:0.16|0.10,volume=11.5,alimiter=limit=0.8:level=0",
    "kid94w": "asetrate=44100*1.17,aresample=44100,atempo=0.90,asplit[a][b];[a]afftfilt=real='hypot(re,im)*cos((random(0)*2-1)*2*3.14)':imag='hypot(re,im)*sin((random(1)*2-1)*2*3.14)':win_size=512:overlap=0.75,volume=1.5[w];[b]volume=0.34[v];[w][v]amix=inputs=2:normalize=0,volume=0.24,highpass=f=400,lowpass=f=3800,treble=g=4:f=2400,acompressor=threshold=0.06:ratio=4,volume=5.0,alimiter=limit=0.8:level=0",
    "kid94": "asetrate=44100*1.19,aresample=44100,atempo=0.90,highpass=f=180,treble=g=1.2:f=4200,acompressor=threshold=0.1:ratio=3,volume=1.15,alimiter=limit=0.8:level=0",
    "op94": "highpass=f=420,lowpass=f=3300,treble=g=3:f=1800,acompressor=threshold=0.08:ratio=4,volume=2.1,alimiter=limit=0.8:level=0",
    "mom94": "highpass=f=380,lowpass=f=3500,treble=g=3:f=1900,acompressor=threshold=0.08:ratio=4,volume=2.0,alimiter=limit=0.8:level=0",
    "wap93s": "asetrate=44100*1.42,aresample=44100,atempo=0.80,highpass=f=300,treble=g=2:f=4200,aecho=0.85:0.3:11|23:0.14|0.08,acompressor=threshold=0.1:ratio=3,volume=4.4,alimiter=limit=0.8:level=0",
    "wash95": "asetrate=44100*1.03,aresample=44100,atempo=0.97,highpass=f=170,chorus=0.7:0.85:17|29:0.22|0.18:0.35|0.27:1.4|1.9,treble=g=3:f=5200,aecho=0.9:0.35:34|71:0.16|0.10,acompressor=threshold=0.1:ratio=3,volume=4.1,alimiter=limit=0.8:level=0",
    "wash95d": "asetrate=44100*1.03,aresample=44100,atempo=0.97,highpass=f=190,chorus=0.7:0.85:17|29:0.22|0.18:0.35|0.27:1.4|1.9,lowpass=f=1500,equalizer=f=700:t=q:w=1:g=4,aecho=0.9:0.4:58|130:0.22|0.14,acompressor=threshold=0.1:ratio=3,volume=3.3,alimiter=limit=0.8:level=0",
    "bro95": "asetrate=44100*1.22,aresample=44100,atempo=0.88,highpass=f=190,treble=g=1.2:f=4200,acompressor=threshold=0.1:ratio=3,volume=1.15,alimiter=limit=0.8:level=0",
    "sis96": "asetrate=44100*1.17,aresample=44100,atempo=0.90,highpass=f=180,treble=g=1.2:f=4200,acompressor=threshold=0.1:ratio=3,volume=1.15,alimiter=limit=0.8:level=0",
    "post96": "highpass=f=120,acompressor=threshold=0.1:ratio=3,volume=3.9,aecho=0.8:0.6:60:0.10,alimiter=limit=0.8:level=0",
    "pip97": "asetrate=44100*1.40,aresample=44100,atempo=0.82,highpass=f=280,treble=g=2:f=4600,acompressor=threshold=0.1:ratio=3,volume=1.6,alimiter=limit=0.8:level=0",
    "pod97": "asetrate=44100*1.42,aresample=44100,atempo=0.84,highpass=f=300,chorus=0.7:0.85:23|41|59:0.45|0.38|0.30:0.5|0.4|0.6:2.2|1.7|1.3,treble=g=2:f=4600,aecho=0.85:0.3:37|83:0.18|0.12,acompressor=threshold=0.1:ratio=3,volume=1.6,alimiter=limit=0.8:level=0",
    "dad97": "highpass=f=80,bass=g=2:f=140,aecho=0.85:0.45:95|210|380:0.22|0.15|0.09,acompressor=threshold=0.1:ratio=3,volume=2.2,alimiter=limit=0.8:level=0",
    "drv98": "highpass=f=85,bass=g=2:f=140,aecho=0.9:0.22:13|29:0.12|0.07,acompressor=threshold=0.1:ratio=3,volume=4.3,alimiter=limit=0.8:level=0",
    "nob98": "highpass=f=220,treble=g=3:f=4200,chorus=0.8:0.6:29|47:0.25|0.18:0.4|0.3:1.6|1.2,aecho=0.85:0.5:61|127:0.25|0.16,acompressor=threshold=0.1:ratio=3,volume=2.0,alimiter=limit=0.8:level=0",
    "slp98": "highpass=f=140,aecho=0.9:0.3:23|47:0.16|0.10,acompressor=threshold=0.1:ratio=3,volume=3.9,alimiter=limit=0.8:level=0",
    "slp98b": "highpass=f=110,aecho=0.9:0.32:31|59:0.18|0.11,acompressor=threshold=0.1:ratio=3,volume=2.8,alimiter=limit=0.8:level=0",
    "slp98c": "highpass=f=100,aecho=0.85:0.4:95|210:0.14|0.08,acompressor=threshold=0.1:ratio=3,volume=3.4,alimiter=limit=0.8:level=0",
    "aft99": "asetrate=44100*0.78,aresample=44100,atempo=1.10,highpass=f=55,bass=g=3:f=120,aecho=0.9:0.40:23|47|89:0.22|0.14|0.08,acompressor=threshold=0.1:ratio=3,volume=2.6,alimiter=limit=0.8:level=0",
    "aft99b": "asetrate=44100*0.92,aresample=44100,atempo=1.04,highpass=f=80,vibrato=f=6.5:d=0.18,aecho=0.9:0.32:23|47:0.16|0.09,acompressor=threshold=0.1:ratio=3,volume=2.4,alimiter=limit=0.8:level=0",
    "kid101": "asetrate=44100*1.14,aresample=44100,atempo=0.90,highpass=f=190,treble=g=1.2:f=4200,acompressor=threshold=0.1:ratio=3,volume=1.25,alimiter=limit=0.8:level=0",
    "mach101": "asetrate=44100*0.93,aresample=44100,atempo=1.0,acrusher=bits=5:mix=0.55:samples=5,tremolo=f=62:d=0.55,highpass=f=210,lowpass=f=4300,aecho=0.9:0.35:11|29:0.30|0.16,acompressor=threshold=0.09:ratio=4,volume=5.2,alimiter=limit=0.8:level=0",
    "umb102": "asplit=2[hx][hy];[hx]asetrate=44100*1.12,aresample=44100,atempo=0.8929[hx1];[hy]asetrate=44100*1.12,aresample=44100,atempo=0.8929,afftfilt=real='hypot(re,im)*cos((random(0)*2-1)*2*3.14)':imag='hypot(re,im)*sin((random(1)*2-1)*2*3.14)':win_size=512:overlap=0.75,volume=0.8[hy1];[hx1][hy1]amix=inputs=2:normalize=0:duration=first,highpass=f=130,aecho=0.85:0.35:60:0.12,acompressor=threshold=0.1:ratio=3,volume=2.5,alimiter=limit=0.8:level=0",
    "mom103": "highpass=f=240,lowpass=f=3800,acompressor=threshold=0.1:ratio=3,aecho=0.8:0.55:46|83:0.26|0.16,volume=2.5,alimiter=limit=0.8:level=0",
    "mouse104": "asetrate=44100*1.36,aresample=44100,atempo=0.7353,highpass=f=420,treble=g=3:f=5200,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.35:13|29:0.22|0.12,volume=5.2,alimiter=limit=0.8:level=0",
    "gramp104": "asetrate=44100*0.93,aresample=44100,atempo=1.0753,highpass=f=80,lowpass=f=5200,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.25:19|41:0.10|0.06,volume=5.0,alimiter=limit=0.8:level=0",
    "sis105": "asetrate=44100*1.34,aresample=44100,atempo=0.7463,highpass=f=200,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.2:21|47:0.08|0.05,volume=7.5,alimiter=limit=0.8:level=0",
    "yel106": "asetrate=44100*1.16,aresample=44100,atempo=0.92,highpass=f=220,treble=g=1.5:f=3600,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.35:240|430:0.16|0.09,volume=3.0,alimiter=limit=0.85:level=0",
    "bak106": "highpass=f=85,bass=g=1.5:f=150,acompressor=threshold=0.1:ratio=3,volume=1.9,alimiter=limit=0.8:level=0",
    "bak106w": "highpass=f=140,afftfilt=real='hypot(re,im)*cos((random(0)*2-1)*2*3.14)':imag='hypot(re,im)*sin((random(1)*2-1)*2*3.14)':win_size=512:overlap=0.75,highpass=f=300,treble=g=3:f=2800,acompressor=threshold=0.1:ratio=3,volume=3.6,alimiter=limit=0.8:level=0",
    "nob110": "highpass=f=80,bass=g=2:f=130,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.25:29|53:0.12|0.07,volume=6.0,alimiter=limit=0.8:level=0",
    "gia110": "asetrate=44100*0.62,aresample=44100,atempo=1.32,highpass=f=45,bass=g=4:f=100,treble=g=2:f=3000,acompressor=threshold=0.1:ratio=4,aecho=0.9:0.5:160|370:0.26|0.16,volume=5.0,alimiter=limit=0.9:level=0",
    "dad110": "highpass=f=90,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.2:17|31:0.08|0.05,volume=7.0,alimiter=limit=0.8:level=0",
    "mom110": "highpass=f=120,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.2:19|37:0.08|0.05,volume=7.0,alimiter=limit=0.8:level=0",
    "tail111": "highpass=f=55,bass=g=4:f=110,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.32:61|127:0.14|0.08,volume=4.4,alimiter=limit=0.85:level=0",
    "old111": "highpass=f=85,treble=g=2:f=4200,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.25:23|47:0.10|0.06,volume=5.6,alimiter=limit=0.85:level=0",
    "sis112": "asetrate=44100*1.10,aresample=44100,atempo=0.93,highpass=f=170,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.2:23|43:0.08|0.05,volume=6.0,alimiter=limit=0.8:level=0",
    "tall112": "highpass=f=70,treble=g=2:f=3800,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.5:113|229:0.26|0.16,volume=5.0,alimiter=limit=0.8:level=0",
    "tro113": "asetrate=44100*0.80,aresample=44100,atempo=1.12,highpass=f=60,bass=g=3:f=130,treble=g=2:f=3400,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.4:47|97|173:0.20|0.14|0.08,volume=5.0,alimiter=limit=0.8:level=0",
    "big113": "asetrate=44100*0.66,aresample=44100,atempo=1.20,highpass=f=40,bass=g=6:f=90,treble=g=2:f=3000,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.5:160|370|710:0.28|0.20|0.12,volume=4.2,alimiter=limit=0.88:level=0",
    "bro113": "asetrate=44100*1.22,aresample=44100,atempo=0.90,highpass=f=190,treble=g=1.2:f=4200,acompressor=threshold=0.1:ratio=3,volume=2.5,alimiter=limit=0.8:level=0",
    "bro114": "asetrate=44100*1.13,aresample=44100,atempo=0.94,highpass=f=170,treble=g=1.0:f=4200,acompressor=threshold=0.1:ratio=3,volume=1.35,alimiter=limit=0.8:level=0",
    "sis116": "asetrate=44100*1.16,aresample=44100,atempo=0.92,highpass=f=180,treble=g=1.0:f=4200,acompressor=threshold=0.1:ratio=3,volume=1.35,alimiter=limit=0.8:level=0",
    "pan117": "asetrate=44100*0.90,aresample=44100,atempo=1.04,highpass=f=70,bass=g=3:f=160,treble=g=2:f=3600,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.5:140|330|620:0.24|0.17|0.11,volume=3.0,alimiter=limit=0.85:level=0",
    "med118": "highpass=f=90,bass=g=2:f=180,treble=g=1:f=4200,aecho=0.9:0.25:21|43:0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=2.4,alimiter=limit=0.8:level=0",
    "bro118": "asetrate=44100*1.22,aresample=44100,atempo=0.90,highpass=f=190,treble=g=1.2:f=4200,acompressor=threshold=0.1:ratio=3,volume=2.5,alimiter=limit=0.8:level=0",
    "ech119": "asetrate=44100*1.06,aresample=44100,atempo=0.96,highpass=f=260,lowpass=f=3400,acompressor=threshold=0.1:ratio=3,aecho=0.85:0.75:310|640|1010:0.42|0.26|0.15,volume=2.3,alimiter=limit=0.8:level=0",
    "sho119": "asetrate=44100*1.06,aresample=44100,atempo=0.96,highpass=f=140,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.3:420|830:0.10|0.06,volume=6.5,alimiter=limit=0.85:level=0",
    "wis119": "asetrate=44100*1.06,aresample=44100,atempo=0.96,afftfilt=real='hypot(re,im)*cos((random(0)*2-1)*2*3.14)':imag='hypot(re,im)*sin((random(1)*2-1)*2*3.14)':win_size=512:overlap=0.75,highpass=f=300,aecho=0.85:0.6:330|690:0.30|0.18,volume=2.6,alimiter=limit=0.8:level=0",
    "giant108": "asetrate=44100*0.70,aresample=44100,atempo=1.16,highpass=f=42,bass=g=5:f=95,treble=g=2:f=3200,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.45:140|330|610:0.22|0.15|0.09,volume=4.6,alimiter=limit=0.85:level=0",
    "weave109": "asetrate=44100*0.86,aresample=44100,atempo=1.06,highpass=f=110,vibrato=f=6.5:d=0.10,treble=g=3:f=4200,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.4:47|113|241:0.30|0.22|0.12,volume=4.4,alimiter=limit=0.85:level=0",
    "crk107": "asetrate=44100*0.93,aresample=44100,atempo=1.04,highpass=f=70,bass=g=2:f=140,vibrato=f=1.1:d=0.14,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.3:38|71:0.16|0.10,volume=5.6,alimiter=limit=0.8:level=0",
    "dad107": "highpass=f=90,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.2:17|31:0.08|0.05,volume=7.4,alimiter=limit=0.8:level=0",
    "bak106f": "highpass=f=320,lowpass=f=1900,aecho=0.7:0.6:190|370|610:0.30|0.20|0.12,acompressor=threshold=0.1:ratio=3,volume=3.0,alimiter=limit=0.6:level=0",
    "hil100": "asplit=3[hx][hy][hz];[hx]asetrate=44100*0.90,aresample=44100,atempo=1.1111[hx1];[hy]asetrate=44100*1.14,aresample=44100,atempo=0.8772,adelay=21,volume=0.55[hy1];[hz]asetrate=44100*1.33,aresample=44100,atempo=0.7519,adelay=37,volume=0.30[hz1];[hx1][hy1][hz1]amix=inputs=3:normalize=0:duration=first,highpass=f=170,treble=g=3:f=3800,aecho=0.9:0.4:23|61|137:0.26|0.18|0.12,acompressor=threshold=0.09:ratio=3,volume=1.9,alimiter=limit=0.8:level=0",
    "fin100": "asetrate=44100*1.17,aresample=44100,atempo=0.90,highpass=f=190,treble=g=1.2:f=4200,acompressor=threshold=0.1:ratio=3,volume=1.3,alimiter=limit=0.8:level=0",
    "bet99": "asetrate=44100*1.26,aresample=44100,atempo=0.86,highpass=f=240,afftfilt=real='hypot(re,im)*cos((random(0)*2-1)*2*3.14)':imag='hypot(re,im)*sin((random(1)*2-1)*2*3.14)':win_size=512:overlap=0.75,highpass=f=520,treble=g=4:f=2600,acompressor=threshold=0.06:ratio=4,aecho=0.9:0.25:9|19:0.18|0.10,volume=9.0,alimiter=limit=0.8:level=0",
    "wap93b": "asetrate=44100*0.68,aresample=44100,atempo=1.32,highpass=f=48,bass=g=5:f=120,aecho=0.9:0.45:110|260|470:0.30|0.20|0.12,acompressor=threshold=0.1:ratio=3,volume=4.6,alimiter=limit=0.8:level=0",
    "unc92": "highpass=f=80,bass=g=1.5:f=150,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.18:19|41:0.09|0.05,volume=4.6,alimiter=limit=0.8:level=0",
    "walt90": "highpass=f=80,bass=g=2:f=140,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.22:17|37:0.10|0.06,volume=2.8,alimiter=limit=0.8:level=0",
    "skog": "highpass=f=110,treble=g=1.5:f=5200,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.30:19|43|71:0.10|0.07|0.04,volume=5.0,alimiter=limit=0.8:level=0",
    "bub": "asetrate=44100*1.23,aresample=44100,atempo=0.86,highpass=f=190,treble=g=1.6:f=4200,aecho=0.9:0.18:23|41:0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=2.3,alimiter=limit=0.8:level=0",
    "biskid2": "asetrate=44100*1.17,aresample=44100,atempo=0.90,highpass=f=190,treble=g=1.2:f=4200,acompressor=threshold=0.1:ratio=3,volume=1.5,alimiter=limit=0.8:level=0",
    "mina": "asetrate=44100*1.19,aresample=44100,atempo=0.90,highpass=f=190,treble=g=1.0:f=4200,acompressor=threshold=0.1:ratio=3,volume=1.6,alimiter=limit=0.8:level=0",
    "wren": "asetrate=44100*1.18,aresample=44100,atempo=0.90,highpass=f=180,treble=g=1.2:f=4200,acompressor=threshold=0.1:ratio=3,volume=1.40,alimiter=limit=0.8:level=0",
    "vera": "asetrate=44100*1.06,aresample=44100,atempo=0.943396,highpass=f=170,treble=g=2:f=5200,aecho=0.9:0.36:53|97|151:0.24|0.16|0.10,acompressor=threshold=0.1:ratio=3,volume=3.0,alimiter=limit=0.8:level=0",
    "vera2": "asetrate=44100*1.06,aresample=44100,atempo=0.943396,highpass=f=150,treble=g=1:f=5000,aecho=0.9:0.22:31|57:0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=4.6,alimiter=limit=0.8:level=0",
    "vmom": "highpass=f=120,treble=g=1:f=4500,acompressor=threshold=0.1:ratio=3,volume=1.45,alimiter=limit=0.8:level=0",
    "murdo": "asetrate=44100*0.955,aresample=44100,atempo=1.04712,highpass=f=100,treble=g=2:f=4200,aecho=0.9:0.28:17|33:0.13|0.08,acompressor=threshold=0.1:ratio=3,volume=4.2,alimiter=limit=0.8:level=0",
    "log9": "highpass=f=130,lowpass=f=5200,aecho=0.9:0.35:19|37:0.20|0.12,acompressor=threshold=0.1:ratio=3,volume=4.0,alimiter=limit=0.8:level=0",
    "log10": "highpass=f=120,lowpass=f=6000,aecho=0.9:0.30:13|29:0.16|0.10,acompressor=threshold=0.1:ratio=3,volume=4.1,alimiter=limit=0.8:level=0",
    "log12": "highpass=f=130,aecho=0.9:0.25:11|23:0.12|0.08,acompressor=threshold=0.1:ratio=3,volume=3.7,alimiter=limit=0.8:level=0",
    "taiko": "highpass=f=95,asetrate=44100*0.97,aresample=44100,aecho=0.9:0.25:13|29:0.16|0.10,acompressor=threshold=0.1:ratio=3,volume=3.4,alimiter=limit=0.8:level=0",
    "mio": "asetrate=44100*1.20,aresample=44100,atempo=0.90,highpass=f=190,treble=g=1.2:f=4200,acompressor=threshold=0.1:ratio=3,volume=1.5,alimiter=limit=0.8:level=0",
    "green": "asetrate=44100*0.86,aresample=44100,atempo=1.162791,highpass=f=55,bass=g=5:f=120,aecho=0.9:0.3:31|67|110:0.16|0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=4.2,alimiter=limit=0.8:level=0",
    "huck": "asetrate=44100*0.93,aresample=44100,atempo=1.075269,highpass=f=75,bass=g=4:f=170,treble=g=3:f=4800,aecho=0.9:0.18:11|19:0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=5.5,alimiter=limit=0.8:level=0",
    "mama": "highpass=f=120,treble=g=1:f=5000,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.25:13|29:0.10|0.05,volume=5.2,alimiter=limit=0.8:level=0",
    "dok": "asetrate=44100*0.90,aresample=44100,atempo=1.111111,highpass=f=65,equalizer=f=165:t=q:w=1.1:g=4,aecho=0.9:0.30:83|167:0.12|0.07,acompressor=threshold=0.1:ratio=3,volume=1.95,alimiter=limit=0.8:level=0",
    "dok2": "asetrate=44100*0.90,aresample=44100,atempo=1.111111,highpass=f=65,equalizer=f=165:t=q:w=1.1:g=4,aecho=0.9:0.25:19|43:0.12|0.07,acompressor=threshold=0.1:ratio=3,volume=2.4,alimiter=limit=0.8:level=0",
    "juan": "highpass=f=75,aecho=0.9:0.25:23|61:0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=3.7,alimiter=limit=0.8:level=0",
    "juan2": "lowpass=f=2100,equalizer=f=190:t=q:w=1.0:g=4,aecho=0.9:0.30:17|39:0.16|0.10,acompressor=threshold=0.1:ratio=3,volume=3.0,alimiter=limit=0.8:level=0",
    "driver": "highpass=f=95,treble=g=1.5:f=4000,aecho=0.9:0.25:11|23:0.14|0.08,acompressor=threshold=0.1:ratio=3,volume=3.9,alimiter=limit=0.8:level=0",
    "monk": "asetrate=44100*1.09,aresample=44100,atempo=0.917431,highpass=f=150,aecho=0.9:0.55:31|73|131|211:0.30|0.22|0.15|0.09,acompressor=threshold=0.1:ratio=3,volume=2.0,alimiter=limit=0.8:level=0",
    "edad": "highpass=f=110,lowpass=f=1500,equalizer=f=320:t=q:w=1.1:g=4,aecho=0.9:0.35:17|41:0.18|0.10,acompressor=threshold=0.1:ratio=3,volume=3.0,alimiter=limit=0.8:level=0",
    "edad2": "highpass=f=80,equalizer=f=160:t=q:w=1:g=3,acompressor=threshold=0.1:ratio=3,volume=2.2,alimiter=limit=0.8:level=0",
    "edad3": "highpass=f=90,treble=g=1.5:f=4000,aecho=0.9:0.25:19|43:0.12|0.07,acompressor=threshold=0.1:ratio=3,volume=2.2,alimiter=limit=0.8:level=0",
    "tio": "highpass=f=95,equalizer=f=220:t=q:w=1:g=2,aecho=0.9:0.4:70|140:0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=2.60,alimiter=limit=0.8:level=0",
    "boss": "highpass=f=85,treble=g=1.5:f=4000,acompressor=threshold=0.1:ratio=3,volume=2.20,alimiter=limit=0.8:level=0",
    "boss2": "asetrate=44100*0.93,aresample=44100,atempo=1.075269,vibrato=f=4.6:d=0.22,lowpass=f=1250,equalizer=f=420:t=q:w=1.2:g=6,aecho=0.9:0.6:31|67|113|190:0.36|0.28|0.20|0.12,acompressor=threshold=0.1:ratio=3,volume=3.4,alimiter=limit=0.8:level=0",
    "usta": "highpass=f=95,treble=g=1.5:f=4000,aecho=0.9:0.25:13|29:0.12|0.07,acompressor=threshold=0.1:ratio=3,volume=4.30,alimiter=limit=0.8:level=0",
    "usta2": "asetrate=44100*0.96,aresample=44100,atempo=1.041667,lowpass=f=1900,equalizer=f=380:t=q:w=1.2:g=4,aecho=0.9:0.45:23|51|97:0.26|0.18|0.10,acompressor=threshold=0.1:ratio=3,volume=2.10,alimiter=limit=0.8:level=0",
    "kara": "asetrate=44100*0.80,aresample=44100,atempo=1.25,highpass=f=55,equalizer=f=120:t=q:w=1.1:g=4,treble=g=2:f=3000,aecho=0.9:0.45:19|47|113|201:0.24|0.20|0.13|0.08,acompressor=threshold=0.1:ratio=3,volume=1.65,alimiter=limit=0.8:level=0",
    "wode": "asetrate=44100*0.92,aresample=44100,atempo=1.086957,highpass=f=60,equalizer=f=150:t=q:w=1.1:g=4,aecho=0.9:0.34:61|127|241:0.20|0.13|0.08,acompressor=threshold=0.1:ratio=3,volume=3.30,alimiter=limit=0.8:level=0",
    "nak": "highpass=f=130,treble=g=2:f=5000,aecho=0.9:0.28:21|47|83:0.13|0.09|0.05,acompressor=threshold=0.1:ratio=3,volume=5.40,alimiter=limit=0.8:level=0",
    "ferry": "asetrate=44100*0.95,aresample=44100,atempo=1.052632,highpass=f=95,treble=g=2:f=4000,aecho=0.9:0.25:97|173:0.09|0.05,acompressor=threshold=0.1:ratio=3,volume=4.30,alimiter=limit=0.8:level=0",
    "spring": "highpass=f=120,treble=g=2:f=3800,aecho=0.9:0.32:23|58:0.16|0.09,acompressor=threshold=0.1:ratio=3,volume=2.10",
    "spring2": "asetrate=44100*0.94,aresample=44100,atempo=1.063830,highpass=f=80,bass=g=2:f=150,treble=g=3:f=4600,aecho=0.9:0.24:15|31:0.14|0.08,acompressor=threshold=0.1:ratio=3,volume=4.10",
    "judge": "asetrate=44100*0.96,aresample=44100,atempo=1.041667,highpass=f=90,treble=g=2:f=4000,aecho=0.9:0.40:41|87|141:0.22|0.14|0.08,acompressor=threshold=0.1:ratio=3,volume=2.40",
    "alsop": "highpass=f=170,treble=g=2:f=4600,aecho=0.9:0.38:37|79|131:0.20|0.12|0.07,acompressor=threshold=0.1:ratio=3,volume=2.40",
    "stocky": "asetrate=44100*0.94,aresample=44100,atempo=1.063830,highpass=f=85,treble=g=2:f=4000,acompressor=threshold=0.1:ratio=3,volume=1.60",
    "amaka": "asetrate=44100*1.09,aresample=44100,atempo=0.917431,highpass=f=190,aecho=0.9:0.40:37|83|131:0.18|0.12|0.07,acompressor=threshold=0.1:ratio=3,volume=1.60",
    "madam": "asetrate=44100*0.95,aresample=44100,atempo=1.052632,highpass=f=110,aecho=0.9:0.45:41|97|167:0.24|0.16|0.10,acompressor=threshold=0.1:ratio=3,volume=1.80",
    "ted": "asetrate=44100*0.92,aresample=44100,atempo=1.086957,highpass=f=85,treble=g=2:f=3800,acompressor=threshold=0.1:ratio=3,volume=1.90",
      "tess": "asetrate=44100*1.19,aresample=44100,atempo=0.840336,highpass=f=190,treble=g=2:f=4500,aecho=0.9:0.35:19|31:0.20|0.14,acompressor=threshold=0.1:ratio=3,volume=1.50",
      "gramps": "highpass=f=95,treble=g=2:f=4000,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.3:23|47:0.12|0.07,volume=1.35",
      "grampst": "highpass=f=420,lowpass=f=3100,acompressor=threshold=0.05:ratio=6,acrusher=bits=11:mode=log:mix=0.25,volume=1.7",
      "grampsh": "asetrate=44100*0.92,aresample=44100,atempo=1.086957,highpass=f=80,aecho=0.9:0.55:37|74|148:0.34|0.24|0.16,acompressor=threshold=0.1:ratio=3,volume=1.40",
      "dutch": "asetrate=44100*0.93,aresample=44100,atempo=1.075269,highpass=f=95,treble=g=2:f=4000,aecho=0.9:0.42:47|110|205:0.22|0.14|0.08,acompressor=threshold=0.1:ratio=3,volume=1.40",
      "trucker": "highpass=f=95,treble=g=2:f=4000,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.3:31|67:0.12|0.07,volume=1.35",
      "chief": "asetrate=44100*0.80,aresample=44100,atempo=1.25,highpass=f=70,lowpass=f=3800,aecho=0.9:0.5:60|130|240:0.30|0.20|0.12,acompressor=threshold=0.1:ratio=3,volume=1.45",
      "tutu": "highpass=f=110,aecho=0.9:0.35:70|150:0.18|0.10,volume=1.15",
      "mari": "asetrate=44100*0.82,aresample=44100,atempo=1.219512,highpass=f=110,lowpass=f=4200,aecho=0.9:0.5:17|39|61:0.34|0.22|0.14,acompressor=threshold=0.1:ratio=3,volume=1.40",
      "sis": "asetrate=44100*1.15,aresample=44100,atempo=0.869565,highpass=f=170,treble=g=2:f=4500,acompressor=threshold=0.1:ratio=3,volume=1.30",
      "sis2": "asetrate=44100*1.15,aresample=44100,atempo=0.869565,highpass=f=170,treble=g=2:f=4500,acompressor=threshold=0.1:ratio=3,volume=1.30",
      "wife": "highpass=f=100,acompressor=threshold=0.1:ratio=3,volume=1.45",
      "wifeo": "asetrate=44100*0.92,aresample=44100,atempo=1.086957,highpass=f=100,vibrato=f=5.2:d=0.10,acompressor=threshold=0.1:ratio=3,volume=1.75",
      "lily": "highpass=f=120,aecho=0.9:0.35:38|71:0.22|0.13,volume=1.05",
      "hag": "asetrate=44100*0.84,aresample=44100,atempo=1.190476,highpass=f=90,aecho=0.9:0.5:23|47:0.30|0.18,acompressor=threshold=0.1:ratio=3,volume=1.35",
      "nishi": "highpass=f=260,lowpass=f=3400,aecho=0.8:0.6:140|290|470:0.34|0.22|0.12,volume=1.15",
      "nishi3": "highpass=f=170,vibrato=f=2.2:d=0.10,aecho=0.9:0.4:31|67:0.22|0.12,volume=1.30",
      "ma": "highpass=f=130,treble=g=2:f=5000,acompressor=threshold=0.08:ratio=3,volume=1.25",
      "girl": "highpass=f=140,aecho=0.9:0.35:19|41:0.16|0.08,volume=1.20",
      "girl2": "asetrate=44100*0.95,aresample=44100,atempo=1.052632,highpass=f=120,aecho=0.9:0.35:19|41:0.16|0.08,volume=1.20",
      "girl3": "asetrate=44100*0.88,aresample=44100,atempo=1.136364,highpass=f=105,treble=g=2:f=4200,vibrato=f=5.2:d=0.05,volume=1.30",
      "drowned": "asetrate=44100*0.90,aresample=44100,atempo=1.111111,highpass=f=150,lowpass=f=5200,chorus=0.75:0.9:42|63|88|117:0.55|0.50|0.45|0.40:0.35|0.55|0.45|0.70:2.6|1.9|3.1|2.2,aecho=0.85:0.6:180|390|640:0.32|0.22|0.13,acompressor=threshold=0.1:ratio=3,volume=1.45",
      "sly": "highpass=f=240,treble=g=6:f=5000,aecho=0.9:0.42:37|71|149:0.26|0.18|0.12,acompressor=threshold=0.08:ratio=3,volume=1.60",
      "maya": "asetrate=44100*1.13,aresample=44100,atempo=0.884956,highpass=f=190,treble=g=2:f=4500,aecho=0.9:0.25:17|29:0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=3.90",
      "kid": "asetrate=44100*1.17,aresample=44100,atempo=0.854701,highpass=f=190,treble=g=2:f=4500,aecho=0.9:0.42:21|33:0.30|0.20,acompressor=threshold=0.1:ratio=3,volume=1.40",
      "dad": "highpass=f=420,lowpass=f=3100,acompressor=threshold=0.05:ratio=6,acrusher=bits=11:mode=log:mix=0.25,volume=1.7",
      "mamm": "asetrate=44100*0.90,aresample=44100,atempo=1.111111,highpass=f=120,treble=g=2:f=4200,vibrato=f=5.6:d=0.045,aecho=0.9:0.35:17|33:0.14|0.07,acompressor=threshold=0.1:ratio=3,volume=1.45",
      "mamm2": "asetrate=44100*0.87,aresample=44100,atempo=1.149425,highpass=f=100,treble=g=2:f=4200,vibrato=f=4.8:d=0.05,aecho=0.9:0.5:41|97|180:0.30|0.20|0.12,acompressor=threshold=0.1:ratio=3,volume=1.45",
      "yuki": "highpass=f=170,treble=g=5:f=6000,acompressor=threshold=0.1:ratio=3,aecho=0.9:0.38:41|83|167:0.20|0.14|0.09,volume=1.30",
      "bro": "highpass=f=230,lowpass=f=5200,aecho=0.85:0.5:150|320|560:0.30|0.20|0.12,acompressor=threshold=0.1:ratio=3,volume=1.35",
      "bro2": "asetrate=44100*0.90,aresample=44100,atempo=1.111111,highpass=f=80,aecho=0.88:0.6:90|210|400:0.34|0.24|0.15,acompressor=threshold=0.1:ratio=3,volume=1.50",
      "amah": "asetrate=44100*0.93,aresample=44100,atempo=1.075269,vibrato=f=5.0:d=0.035,highpass=f=120,aecho=0.9:0.34:29|61:0.16|0.10,volume=1.80",
      "clerk": "highpass=f=95,treble=g=2:f=4200,aecho=0.9:0.34:29|61|107:0.17|0.11|0.06,acompressor=threshold=0.1:ratio=3,volume=2.85",
      "bride": "asetrate=44100*1.05,aresample=44100,atempo=0.952381,highpass=f=260,treble=g=4:f=5200,tremolo=f=11:d=0.12,aecho=0.9:0.34:17|37|71:0.20|0.13|0.08,acompressor=threshold=0.1:ratio=3,volume=2.40",
      "host": "asetrate=44100*0.95,aresample=44100,atempo=1.052632,highpass=f=80,bass=g=2:f=160,aecho=0.9:0.34:31|67|118:0.16|0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=1.35",
      "gran": "asetrate=44100*0.93,aresample=44100,atempo=1.075269,highpass=f=110,acompressor=threshold=0.1:ratio=3,volume=1.55",
      "cook": "highpass=f=90,treble=g=2:f=4000,aecho=0.9:0.22:37|79:0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=1.9",
      "jon": "highpass=f=95,treble=g=1.5:f=4000,aecho=0.9:0.2:43|91:0.08|0.05,acompressor=threshold=0.1:ratio=3,volume=4.6",
      "draug": "asetrate=44100*0.88,aresample=44100,atempo=1.136364,highpass=f=80,treble=g=2:f=4200,aecho=0.9:0.42:53|117|230:0.24|0.16|0.10,acompressor=threshold=0.1:ratio=3,volume=2.3",
      "soba": "highpass=f=80,bass=g=2:f=160,treble=g=1.5:f=3800,aecho=0.9:0.25:41|83:0.10|0.06,acompressor=threshold=0.1:ratio=3,volume=3.3",
      "phonev": "highpass=f=420,lowpass=f=5200,equalizer=f=1900:t=q:w=1.1:g=5,acompressor=threshold=0.08:ratio=4,volume=1.5",
      "abuela": "asetrate=44100*0.95,aresample=44100,atempo=1.052632,highpass=f=110,acompressor=threshold=0.1:ratio=3,volume=1.55",
      "abuelo": "asetrate=44100*0.90,aresample=44100,atempo=1.111111,highpass=f=100,aecho=0.9:0.32:29|61:0.16|0.09,acompressor=threshold=0.1:ratio=3,volume=2.40",
      "muhme": "asetrate=44100*0.94,aresample=44100,atempo=1.063830,highpass=f=110,acompressor=threshold=0.1:ratio=3,volume=1.6",
      "mawmaw": "asetrate=44100*0.93,aresample=44100,atempo=1.075269,highpass=f=380,lowpass=f=3300,acompressor=threshold=0.06:ratio=5,acrusher=bits=11:mode=log:mix=0.18,volume=2.1",
      "remy": "asetrate=44100*0.94,aresample=44100,atempo=1.063830,highpass=f=75,bass=g=2:f=150,treble=g=1.5:f=3600,aecho=0.9:0.22:31|61:0.09|0.05,acompressor=threshold=0.1:ratio=3,volume=4.2",
      "rouga": "asetrate=44100*0.74,aresample=44100,atempo=1.25,highpass=f=55,bass=g=4:f=110,treble=g=3:f=3000,vibrato=f=17:d=0.10,aecho=0.9:0.30:23|47:0.16|0.10,acompressor=threshold=0.1:ratio=4,volume=3.4",
      "wechsel": "asetrate=44100*0.90,aresample=44100,atempo=1.111111,highpass=f=80,bass=g=2:f=170,treble=g=2:f=3600,aecho=0.9:0.28:37|71:0.12|0.07,acompressor=threshold=0.1:ratio=3,volume=3.2",
      "notgran": "asetrate=44100*0.92,aresample=44100,atempo=1.086957,highpass=f=140,lowpass=f=3400,vibrato=f=4.2:d=0.045,aecho=0.9:0.40:31|67:0.24|0.14,acompressor=threshold=0.1:ratio=3,volume=1.75",
      "yaga": "asetrate=44100*0.86,aresample=44100,atempo=1.162791,highpass=f=95,treble=g=2:f=4000,aecho=0.9:0.4:17|33:0.20|0.10,acompressor=threshold=0.1:ratio=3,volume=1.45",
      "kalli": "asetrate=44100*1.22,aresample=44100,atempo=0.819672,highpass=f=170,treble=g=3:f=4200,aecho=0.9:0.4:13|27:0.22|0.12,acompressor=threshold=0.1:ratio=3,volume=1.45",
      "tailypo": "asetrate=44100*0.88,aresample=44100,atempo=1.136364,highpass=f=110,treble=g=3:f=4500,aecho=0.9:0.45:19|41:0.28|0.16,acompressor=threshold=0.1:ratio=3,volume=1.35"}


def tts(text, before, after, voice=None):
    vid, vset = VOICES.get(voice, (VOICE, SET))
    body = dict(text=text, model_id="eleven_multilingual_v2", voice_settings=vset, seed=11)
    if voice:
        before = after = None
    if before:
        body["previous_text"] = before[-300:]
    if after:
        body["next_text"] = after[:200]
    r = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128",
                               data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    return json.loads(urllib.request.urlopen(r, timeout=180).read())


def guess(slug):
    """Timings without a recording, from the narrators' measured pace: `say.py <slug> --guess`. The scenes can be built and checked with
    them; the real recording later replaces the file (same words, same marks)."""
    import re
    f = OUT / f"{slug}_vo.json"
    if f.exists() and not json.loads(f.read_text()).get("guess"):
        sys.exit(f"{f} is a real recording, nothing written")
    s = importlib.util.spec_from_file_location("ep", HERE / "eps" / f"{slug}.py")
    m = importlib.util.module_from_spec(s)
    if not f.exists():                                        # an episode reads its own marks when it loads
        f.write_text(json.dumps(dict(voice="guess", guess=True, beats=[0.0], marks={}, end=1.0, words=[])))
    s.loader.exec_module(m)
    pace = [0, 0.06, 0.13, 0.19, 0.27, 0.35, 0.41, 0.47, 0.56, 0.62, 0.72]
    t, marks, words = 0.0, {}, []
    for e in m.EP["say"]:
        if "hold" in e:
            marks[e["id"]], marks[e["id"] + "_e"] = round(t, 3), round(t + e["hold"], 3)
            t += e["hold"]
            continue
        t += e.get("pre", 0.0)
        k = 0.95 / VOICES[e["voice"]][1]["speed"] if e.get("voice") else 1.0
        t0, ws = t, []
        for w in e["text"].split():
            n = len(re.sub(r"\W", "", w))
            d = 1.10 * k * (pace[min(n, 10)] + 0.07 * max(0, n - 10))
            ws.append(dict(w=w, s=round(t, 3), e=round(t + d, 3), id=e["id"]))
            q = re.search(r"(\.\.\.|[.,!?:;])[\"']*$", w)
            t += d + 1.10 * k * ({",": 0.25, ":": 0.45, ";": 0.4}.get(q.group(1), 0.58) if q else 0.062)
        marks[e["id"]], marks[e["id"] + "_e"] = round(t0, 3), ws[-1]["e"]
        for key, phrase in e.get("marks", {}).items():
            phrase, _, nth = phrase.partition("@")
            j = [q for q, w in enumerate(ws) if w["w"].strip('".,?!').lower() == phrase.lower()][int(nth or 1) - 1]
            marks[key] = ws[j]["s"]
        words += ws
        t = ws[-1]["e"] + e.get("post", 0.25)
    f.write_text(json.dumps(dict(voice="guess", guess=True, beats=[0.0], marks=marks, end=round(t, 2), words=words), indent=1))
    print(slug, "end", round(t, 2), {k: v for k, v in marks.items() if not k.endswith("_e")})


def main(slug):
    s = importlib.util.spec_from_file_location("ep", HERE / "eps" / f"{slug}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    ep = m.EP
    say, spoken = ep["say"], ep.get("spoken", {})
    cache = OUT / "takes" / slug
    cache.mkdir(parents=True, exist_ok=True)
    texts = [e.get("text") for e in say]
    t, marks, words, parts = 0.0, {}, [], []
    for i, e in enumerate(say):
        if "hold" in e:
            marks[e["id"]], marks[e["id"] + "_e"] = round(t, 3), round(t + e["hold"], 3)
            t += e["hold"]
            continue
        txt = e["text"]
        for a, b in spoken.items():
            txt = txt.replace(a, b)
        f, key = cache / f"{e['id']}.json", [txt, *(reversed(VOICES[e["voice"]]) if e.get("voice") else (SET, VOICE))]
        d = json.loads(f.read_text()) if f.exists() else {}
        if d.get("key") != key:
            r = tts(txt, " ".join(x for x in texts[:i] if x), " ".join(x for x in texts[i + 1:] if x), e.get("voice"))
            (cache / f"{e['id']}.mp3").write_bytes(base64.b64decode(r["audio_base64"]))
            d = dict(key=key, al=r["alignment"])
            f.write_text(json.dumps(d))
        al = d["al"]
        t += e.get("pre", 0.0)
        cur, s0, last, ws = "", None, 0.0, []
        for ch, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
            if ch.isspace():
                if cur:
                    ws.append(dict(w=cur, s=s0, e=last))
                cur, s0 = "", None
                continue
            s0 = a if s0 is None else s0
            cur, last = cur + ch, b
        if cur:
            ws.append(dict(w=cur, s=s0, e=last))
        cuts, sh, gap = [], 0.0, e.get("gap", ep.get("gap"))      # EP["gap"]: no pause inside a line is longer than this (cut out of its middle)
        for j in range(len(ws)):
            hole = ws[j]["s"] - was if gap and j else 0.0
            was = ws[j]["e"]
            if gap and hole > gap:
                cuts.append((ws[j]["s"] - hole + gap / 2, ws[j]["s"] - gap / 2))
                sh += hole - gap
            ws[j]["s"], ws[j]["e"] = ws[j]["s"] - sh, ws[j]["e"] - sh
        for a, b in spoken.items():                              # a number that is said in several words is one word again
            q = b.split()
            for j in range(len(ws) - len(q), -1, -1):
                g = ws[j:j + len(q)]
                if len(q) > 1 and [w["w"].strip('".,?!') for w in g] == q:
                    ws[j:j + len(q)] = [dict(w=a + g[-1]["w"][len(q[-1]):], s=g[0]["s"], e=g[-1]["e"])]
        for w in ws:
            for a, b in spoken.items():
                w["w"] = w["w"].replace(b, a)
            if any(c.isalnum() for c in w["w"]):                 # a lone "..." is a pause, not a caption
                words.append(dict(w=w["w"], s=round(t + w["s"], 3), e=round(t + w["e"], 3), id=e["id"]))
        marks[e["id"]], marks[e["id"] + "_e"] = round(t, 3), round(t + ws[-1]["e"], 3)
        for k, phrase in e.get("marks", {}).items():
            phrase, _, nth = phrase.partition("@")            # "word@2" is the second time the word is said
            j = [q for q, w in enumerate(ws) if w["w"].strip('".,?!').lower() == phrase.lower()][int(nth or 1) - 1]
            marks[k] = round(t + ws[j]["s"], 3)
        parts.append((t, cache / f"{e['id']}.mp3", e.get("voice"), e.get("gain", 1.0), cuts))
        t += ws[-1]["e"] + e.get("post", 0.25)
    end = round(t, 2)
    inp, flt = [], []
    for k, (at, f, who, gain, cuts) in enumerate(parts):
        inp += ["-i", str(f)]
        out_ = "aselect='not(" + "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in cuts) + ")',asetpts=N/SR/TB," if cuts else ""
        flt.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=mono,{out_}{FX[who] + "," if who in FX else ""}{f"volume={gain}," if gain != 1.0 else ""}adelay={int(at * 1000)}:all=1[a{k}]")
    flt.append("".join(f"[a{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad=whole_dur={end}[o]")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *inp, "-filter_complex", ";".join(flt), "-map", "[o]", "-b:a", "160k",
                    str(OUT / f"{slug}_vo.mp3")], check=True)
    (OUT / f"{slug}_vo.json").write_text(json.dumps(dict(voice="Chris", beats=[0.0], marks=marks, end=end, words=words), indent=1))
    print(slug, "end", end)
    for k, v in marks.items():
        if not k.endswith("_e"):
            print(f"  {k:8s} {v:6.2f} - {marks.get(k + '_e', v):6.2f}")


if __name__ == "__main__":
    (guess if "--guess" in sys.argv else main)(sys.argv[1])
