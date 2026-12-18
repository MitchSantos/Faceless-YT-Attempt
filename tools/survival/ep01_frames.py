"""Start frames for Os Girassóis episode 1 (Kling takes a start frame per shot). Shot 4 starts from shot 3's last frame.

  python tools/survival/ep01_frames.py OUT_DIR [ids...]
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.render_farm import client  # noqa: E402

CAIO = ("a strong athletic 24-year-old man with short dark curly hair and light stubble, olive green bomber jacket "
        "open over a white T-shirt, dark jeans, a plain grey courier backpack")
STYLE = ("Cinematic film still, realistic photograph, 35mm lens, natural light, muted colours, fine film grain. "
         "A large modern city with no readable signs. Vertical composition.")
NEG = ("cartoon, illustration, anime, 3d render, text, letters, signs, watermark, logo, brand, flag, gore, blood, "
       "deformed hands, extra limbs, duplicate person")
SHOTS = {
    "s1": f"High wide shot of a packed city square at noon under harsh sunlight, a stone fountain in the middle, "
          f"a flower stall full of sunflowers in the lower left corner. In the middle of the crowd, {CAIO}, walks "
          f"toward the camera looking down at his phone. Dozens of ordinary people walking in all directions.",
    "s2": "Medium shot beside a stone fountain in a sunny city square at noon. A man in his forties in a light blue "
          "office shirt, mid-step, looking straight ahead with a blank face, sunlight on his face. Blurred people "
          "walking past him on both sides.",
    "s3": f"Wide shot at eye level in a crowded sunny city square at noon. In the centre of the frame, {CAIO}, "
          f"seen from the front at three-quarter angle, walking, surrounded by dozens of ordinary people walking "
          f"past. A stone fountain behind them. Harsh midday shadows.",
    "s5": f"Camera inside an underground metro station at the bottom of a wide concrete staircase, looking up toward "
          f"the street. {CAIO}, runs down the stairs toward the camera, face tense, looking over his shoulder. "
          f"Bright midday daylight behind him at the top of the stairs, a row of ceiling lights on above the "
          f"stairway, tiled walls.",
    "s6": "View from the dark bottom of a wide metro staircase, looking up toward the street. Bright midday "
          "sunlight falls on the top half of the stairs and stops in a sharp line; below the line everything is "
          "dark. A crowd of about twenty people stands motionless on the sunlit steps, right at the edge of the "
          "light, staring down, none of them in the shadow. In the dark foreground, the back silhouette of a man "
          "with curly hair and a backpack, looking up at them.",
}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    want = sys.argv[2:] or list(SHOTS)
    items = [{"id": k, "prompt": f"{SHOTS[k]} {STYLE}", "negative": NEG, "seed": 7320 + i, "w": 928, "h": 1664}
             for i, k in enumerate(SHOTS) if k in want]
    client.images(items, out, "qwen-image")
    print(client._req("GET", "/usage").decode())
