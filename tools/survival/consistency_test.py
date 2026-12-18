"""Does the hero stay the same person across very different shots? Style B (ink noir), prompt-only identity.

  python -m tools.survival.consistency_test OUT_DIR
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.survival.style_test import NEGATIVE, STYLES  # noqa: E402

STYLE = STYLES["ink_noir"]
KEEPER = ("Elias, a lighthouse keeper in his late forties: short grey-brown beard, tired kind eyes, thick dark "
          "eyebrows, dark blue knit beanie, mustard-yellow hooded raincoat over a grey wool sweater, dark trousers, "
          "black rubber boots")
DOG = "Nemo, his scruffy medium-sized grey dog with one white ear and a red collar"
SHOTS = {
    "01_closeup": f"close-up portrait of {KEEPER}, looking worried, lit by a lantern from below, rain behind him",
    "02_radio": f"{KEEPER} sitting at an old radio set in a cramped lighthouse room at night, holding the microphone, {DOG} lying at his feet",
    "03_stairs": f"{KEEPER} running up a spiral iron staircase inside the lighthouse holding a flashlight, seen from below",
    "04_dog_alert": f"{DOG} standing on rocks at night, ears up, staring at the dark sea, growling",
    "05_day_dock": f"daytime, grey overcast sky, {KEEPER} tying a small boat to a wooden dock, {DOG} watching",
    "06_door": f"{KEEPER} bracing his back against a wooden door from inside, terrified, something pushing from outside, {DOG} barking",
    "07_window": f"{KEEPER} and {DOG} seen through a rain-covered window from outside, inside a warm lit room, a shadowy hand on the glass in the foreground",
    "08_beach_walk": f"wide shot, {KEEPER} and {DOG} walking along an empty beach at dawn, footprints behind them, a wrecked boat in the distance",
    "09_kneel": f"{KEEPER} kneeling to hug {DOG}, relieved, inside the lamp room, the big lighthouse lens glowing behind them",
    "10_profile": f"side profile of {KEEPER} holding a flare that lights up the fog in red, determined expression",
}
SEED = 101


def items():
    return [{"id": k, "prompt": f"{STYLE}. {v}. Vertical composition.", "negative": NEGATIVE, "seed": SEED + i,
             "w": 928, "h": 1664} for i, (k, v) in enumerate(SHOTS.items())]


def sheet(out: Path) -> Path:
    cw, ch, cols = 260, 466, 5
    font = ImageFont.truetype(str(ROOT / "assets/fonts/Inter-Black.otf"), 18)
    img = Image.new("RGB", (cw * cols, 40 + ch * 2), (18, 18, 20))
    d = ImageDraw.Draw(img)
    d.text((10, 10), "style B: same keeper + dog across 10 shots (prompt only)", fill=(240, 240, 240), font=font)
    for i, k in enumerate(SHOTS):
        p = out / f"{k}.png"
        if p.exists():
            img.paste(Image.open(p).convert("RGB").resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, 40 + (i // cols) * ch))
        d.text(((i % cols) * cw + 6, 44 + (i // cols) * ch), k[:2], fill=(255, 210, 60), font=font)
    dst = out / "CONSISTENCY_SHEET.jpg"
    img.save(dst, quality=88)
    return dst


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    if "--sheet-only" not in sys.argv:
        from tools.render_farm import client
        its = items()
        (out / "prompts.json").write_text(json.dumps(its, indent=1))
        client.images(its, out, "qwen-image")
    print(sheet(out))
