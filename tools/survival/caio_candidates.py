"""Four candidate looks for Caio, the protagonist of "Os Girassóis" (realistic, cinematic). Owner picks one.

  python tools/survival/caio_candidates.py OUT_DIR
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.render_farm import client  # noqa: E402

BASE = ("Cinematic photograph, realistic, shot on a 50mm lens, natural midday light, shallow depth of field. "
        "A strong, athletic 24-year-old Brazilian man, a delivery rider, standing in a busy city street, facing "
        "the camera, full body visible from head to knees, calm and alert expression. {face} "
        "A small scar through his left eyebrow. He wears an olive green bomber jacket, open, over a plain white "
        "T-shirt, dark jeans, and a plain grey courier backpack with no logos. Blurred city crowd and buildings "
        "behind him. Film still, natural skin texture, muted cinematic colour grade. Vertical composition.")
FACES = {
    "A": "Short dark hair with a low fade, light brown skin, square jaw, clean shaven.",
    "B": "Short dark curly hair, brown skin, strong cheekbones, light stubble.",
    "C": "Very short cropped black hair, dark brown skin, broad shoulders, clean shaven.",
    "D": "Short straight dark brown hair pushed back, olive skin, sharp jawline, light stubble.",
}
NEGATIVE = ("cartoon, illustration, anime, 3d render, text, watermark, logo, brand, extra fingers, deformed hands, "
            "blurry face, sunglasses, hat, helmet, gore, blood")

if __name__ == "__main__":
    out = Path(sys.argv[1])
    items = [{"id": k, "prompt": BASE.format(face=v), "negative": NEGATIVE, "seed": 4100 + i, "w": 928, "h": 1664}
             for i, (k, v) in enumerate(FACES.items())]
    client.images(items, out, "qwen-image")
    print(client._req("GET", "/usage").decode())
