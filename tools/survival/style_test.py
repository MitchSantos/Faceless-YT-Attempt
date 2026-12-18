"""Art-style test for the survival channel: the same scenes in several candidate styles, one contact sheet.

Only the style words change between rows (same scenes, same seeds), so the sheet compares styles and nothing else.

  python -m tools.survival.style_test OUT_DIR [--model flux-schnell|qwen-image] [--styles a,b] [--scenes x,y]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]

HERO = "a bearded lighthouse keeper in his forties wearing a yellow raincoat, and his scruffy grey dog with one white ear"

SCENES = {
    "lamp_room": (f"{HERO} inside a lighthouse lamp room at night, warm lantern light on their faces, "
                  "rain-streaked windows, a violent storm and dark sea outside, the keeper looking out worried"),
    "shore": ("night, thick fog on a rocky shore, seen from behind the lighthouse keeper in a yellow raincoat holding "
              "up a lantern with his scruffy grey dog beside him, far away in the fog a line of dark human silhouettes "
              "with faint glowing eyes walking out of the sea"),
    "tower": ("a lone lighthouse on a cliff during a storm at night, its beam cutting through rain, huge waves, "
              "one small lit window, wide establishing shot, ominous"),
}

STYLES = {
    "round_cartoon": ("2D cartoon illustration: simple characters with round heads, small dot eyes and thick eyebrows, "
                      "flat clean shapes, placed on a detailed painted dark background, cute characters in a grim world"),
    "ink_noir": ("graphic novel ink illustration, heavy solid black shadows, bold confident linework, limited palette "
                 "of deep navy blue with a single warm orange accent, subtle halftone texture"),
    "painted_cinematic": ("cinematic digital matte painting, muted desaturated colours, volumetric fog, "
                          "realistic proportions, subtle film grain, moody film still"),
    "paper_cutout": ("layered paper cutout diorama, backlit cut-paper silhouettes, visible paper fibres and torn edges, "
                     "several depth layers, handmade craft look"),
    "clay_stopmotion": ("stop-motion animation still, handmade clay figures with visible fingerprints, felt and fabric "
                        "textures, miniature practical set with tiny real lights, shallow depth of field"),
    "lowpoly_retro": ("retro low-poly 3D render, late-1990s console horror game look, chunky polygons, "
                      "dithered low-resolution textures, heavy distance fog"),
}

NEGATIVE = "text, letters, watermark, logo, signature, blood, gore, extra limbs, deformed hands"
SIZE = {"flux-schnell": (768, 1344), "qwen-image": (928, 1664)}
SEEDS = {"lamp_room": 11, "shore": 23, "tower": 37}


def items(model: str, styles: list[str], scenes: list[str]) -> list[dict]:
    w, h = SIZE[model]
    return [{"id": f"{st}__{sc}", "prompt": f"{STYLES[st]}. {SCENES[sc]}. Vertical composition.",
             "negative": NEGATIVE, "seed": SEEDS[sc], "w": w, "h": h}
            for st in styles for sc in scenes]


def sheet(out: Path, model: str, styles: list[str], scenes: list[str]) -> Path:
    cw = 300
    first = Image.open(out / f"{styles[0]}__{scenes[0]}.png")
    ch = int(cw * first.height / first.width)
    lab = 190
    W, H = lab + cw * len(scenes), 44 + ch * len(styles)
    img = Image.new("RGB", (W, H), (18, 18, 20))
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(str(ROOT / "assets/fonts/Inter-Black.otf"), 20)
    small = ImageFont.truetype(str(ROOT / "assets/fonts/Inter-Black.otf"), 15)
    d.text((10, 12), "art style test", fill=(240, 240, 240), font=font)
    for j, sc in enumerate(scenes):
        d.text((lab + j * cw + 8, 16), sc.replace("_", " "), fill=(170, 170, 170), font=small)
    for i, st in enumerate(styles):
        y = 44 + i * ch
        d.text((10, y + ch // 2 - 24), f"{chr(65 + i)}", fill=(255, 210, 60), font=ImageFont.truetype(
            str(ROOT / "assets/fonts/Inter-Black.otf"), 40))
        d.text((10, y + ch // 2 + 24), st.replace("_", " "), fill=(240, 240, 240), font=small)
        for j, sc in enumerate(scenes):
            p = out / f"{st}__{sc}.png"
            if p.exists():
                img.paste(Image.open(p).convert("RGB").resize((cw, ch), Image.LANCZOS), (lab + j * cw, y))
    dst = out / f"STYLE_SHEET_{model}.jpg"
    img.save(dst, quality=88)
    return dst


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--model", default="flux-schnell")
    ap.add_argument("--styles", default=",".join(STYLES))
    ap.add_argument("--scenes", default=",".join(SCENES))
    ap.add_argument("--sheet-only", action="store_true")
    a = ap.parse_args(argv)
    out = Path(a.out)
    styles, scenes = a.styles.split(","), a.scenes.split(",")
    if not a.sheet_only:
        from tools.render_farm import client
        its = items(a.model, styles, scenes)
        out.mkdir(parents=True, exist_ok=True)
        (out / f"prompts_{a.model}.json").write_text(json.dumps(its, indent=1))
        client.images(its, out, a.model)
    print(sheet(out, a.model, styles, scenes))


if __name__ == "__main__":
    main()
