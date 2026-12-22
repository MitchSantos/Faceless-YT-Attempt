"""Sound effects for Nightmare Minutes from ElevenLabs text-to-sound, kept in assets/horror/sfx and reused.
    python tools/horror/sfx.py            # makes the ones that are missing
The key is injected by the network proxy; nothing secret is stored here.
"""
import json
import sys
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets/horror/sfx"
SFX = {
    "vhs_rewind": ("VHS tape rewinding inside a VCR: mechanical clunk, then a fast high-pitched whirring chatter that speeds up, "
                   "then a clunk as it stops. Dry, close, no music", 3.0, 0.7),
    "wolf_growl": ("A large wolf growling low and menacing, close, breathing, at night, dry recording, no music", 5.0, 0.6),
    "wolf_lunge": ("A wolf suddenly snarls and lunges at the camera with a loud vicious bark, close, no music", 2.0, 0.6),
    "wolf_calm": ("A large dog calmly sitting down on dry leaves and breathing softly, a quiet huff, no music", 4.0, 0.6),
    "paws": ("Heavy wolf paws padding slowly over dry leaves on a dirt path at night, no music, no voice", 6.0, 0.6),
    "walk_leaves": ("One person walking slowly on a dirt mountain path with dry leaves, straw sandals, steady steps, no music", 8.0, 0.6),
    "run_leaves": ("A person sprinting in panic through a forest path over dry leaves, heavy frightened breathing, no music", 4.0, 0.6),
    "body_fall": ("A person trips and falls hard onto a dirt path with leaves, a grunt, a paper lantern clatters, no music", 2.0, 0.6),
    "night_bamboo": ("Night ambience in a bamboo forest in the mountains: soft wind, creaking bamboo, distant owl, a few crickets, "
                     "no music", 14.0, 0.5),
    "loch_shore": ("Small waves lapping very gently on a stony lake shore, soft wind, vast and quiet, no birds, no music", 14.0, 0.5),
    "steps_shingle": ("One person walking slowly on wet sand and small stones by a lake, leather boots, no music", 8.0, 0.6),
    "slow_drips": ("Slow heavy water drops falling one by one onto stone just outside a window at night, very quiet, close, no music", 10.0, 0.7),
    "horse_breath": ("A large horse breathing out slowly and heavily through its nostrils, very close, wet, no music", 4.0, 0.7),
    "hearth": ("A small peat fire crackling softly in a stone fireplace, indoors, quiet, no music", 10.0, 0.6),
    "iron_bolt": ("A heavy old iron door bolt sliding shut and hitting home, close, indoors, no music", 2.0, 0.7),
    "water_out": ("Something heavy wading slowly out of shallow water onto wet stones, water pouring off it, night, no music", 6.0, 0.6),
    "dawn": ("Quiet mountain dawn: a few birds, light breeze, very calm, no music", 8.0, 0.5),
}


def make(name):
    text, dur, infl = SFX[name]
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128",
                                 data=json.dumps(dict(text=text, duration_seconds=dur, prompt_influence=infl)).encode(),
                                 headers={"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    (OUT / f"{name}.mp3").write_bytes(urllib.request.urlopen(req, timeout=180).read())


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n in (sys.argv[1:] or [k for k in SFX if not (OUT / f"{k}.mp3").exists()]):
        make(n)
        print(n, (OUT / f"{n}.mp3").stat().st_size)
