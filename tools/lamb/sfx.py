"""Extra sound effects for Little Lamb Stories (ElevenLabs text-to-sound), kept as wav in assets/sfx.
    python tools/lamb/sfx.py            # makes the ones that are missing
The key is injected by the network proxy; nothing secret is stored here.
"""
import json
import subprocess
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets/sfx"
SFX = {
    "shofar": ("Seven ancient ram's horn shofars blown together, one long powerful steady blast outdoors, bright and majestic, no music, no voices", 3.4, 0.6),
    "shofar_short": ("One ram's horn shofar, a short clear call outdoors, no music", 1.4, 0.6),
    "crowd_shout": ("A big crowd of men, women and children gives one long joyful victory shout outdoors, no words, no music", 2.4, 0.6),
    "wall_fall": ("A huge ancient stone wall collapses: deep rumble, big blocks tumbling and thudding on the ground, then dust settling, no screams, no music", 4.0, 0.6),
    "fire_roar": ("A huge brick furnace roaring up: a deep whoosh as the fire grows, then strong crackling flames, no music, no voices", 4.0, 0.6),
    "wind_mighty": ("A mighty storm wind howling through rocky mountains, powerful roaring gusts from the very start, sand and pebbles hissing against stone, no voices, no music", 5.0, 0.6),
    "quake": ("A strong earthquake: deep low rumbling and shaking from the very start, big rocks cracking, tumbling and thudding down, then the rumble dies away, no voices, no music", 4.4, 0.6),
    "clonk": ("One heavy clay cooking pot with a loose lid is put down hard on a wooden kitchen table: a single loud clonk and the lid rattles, dry close room, no voices, no music", 1.4, 0.7),
    "clonk_big": ("One huge heavy clay pot is slammed down on a stone floor: a single very loud low CLONK, the lid bounces and spins to a stop, cups on a shelf rattle, no voices, no music", 2.2, 0.7),
    "stomp": ("One person in sandals marches angrily across a clay floor, about five firm quick stomping steps, dry close room, no voices, no music", 2.4, 0.7),
    "crowd_walk": ("A big friendly crowd walking past on a dirt road, many sandaled footsteps, excited murmuring voices with no clear words, outdoors, no music", 4.0, 0.6),
    "pour_oil": ("Thick golden oil pours in a steady thin stream from a small clay jar into a big clay jar: soft smooth glugging, close and dry, no splashing water, no voices, no music", 5.0, 0.7),
    "drip": ("One single drop falls into a full clay jar of oil: one small clear round plip, close and dry, no music", 0.8, 0.7),
    "knock": ("A knuckle knocks three times on an old wooden door, close and dry, no voices, no music", 1.3, 0.7),
    "chains_fall": ("Heavy iron chains and two shackles fall off and drop onto a stone floor: a short loud clattering jangle in a stone cell, no voices, no music", 1.8, 0.7),
    "iron_gate": ("A huge old iron gate swings open slowly by itself: one long deep creak and groan of metal hinges, then a heavy soft boom, outdoors at night, no voices, no music", 3.4, 0.7),
}

for n, (text, dur, infl) in SFX.items():
    if (OUT / f"{n}.wav").exists():
        continue
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128", data=json.dumps(dict(text=text, duration_seconds=dur, prompt_influence=infl)).encode(),
                                 headers={"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    raw = urllib.request.urlopen(req, timeout=180).read()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "pipe:0", "-af", f"loudnorm=I=-18:TP=-2,afade=t=in:d=0.02,afade=t=out:st={dur - 0.5}:d=0.5", "-ar", "48000", str(OUT / f"{n}.wav")], input=raw, check=True)
    print(n)
