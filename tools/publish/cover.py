"""Channel art for Facebook (and the round pictures for every platform), from finished renders.
    python3 tools/publish/cover.py lamb|nightmare|cubolab IN.png OUT.jpg       cover, 1640x720, the name inside the middle part that phones show
    python3 tools/publish/cover.py round NAME IN.png x y size OUT.png           square picture cut from a render (1080x1080)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/horror"))
F = lambda n, s: ImageFont.truetype(str(ROOT / "assets/fonts" / n), s)    # noqa: E731


def horror(im, look):
    import post
    post.W, post.H = im.size
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    return Image.fromarray((np.clip(getattr(post, look)(a), 0, 1) * 255).astype("uint8"))


def words(im, lines, col, shade, blur, alpha):
    """lines: (text, font, (x, y))"""
    sh = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(sh)
    for t, f, p in lines:
        d.text((p[0], p[1] + 4), t, font=f, fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(min(255, v * alpha)))
    im = Image.composite(Image.new("RGB", im.size, shade), im, sh)
    d = ImageDraw.Draw(im)
    for t, f, p in lines:
        d.text(p, t, font=f, fill=col)
    return im


if __name__ == "__main__":
    k = sys.argv[1]
    if k == "round":
        name, src, x, y, s, out = sys.argv[2:8]
        im = Image.open(src).convert("RGB")
        if name == "nightmare":
            im = horror(im, "amber")
        x, y, s = int(x), int(y), int(s)
        im.crop((x, y, x + s, y + s)).resize((1080, 1080), Image.LANCZOS).save(out)
        sys.exit()
    im = Image.open(sys.argv[2]).convert("RGB")
    if k == "lamb":
        im = words(im, [("Little Lamb", F("Nunito-Black.ttf", 118), (215, 118)), ("Stories", F("Nunito-Black.ttf", 118), (215, 232))], (255, 250, 240), (120, 58, 30), 9, 0.9)
    elif k == "nightmare":
        im = horror(im, "cine")
        t = (im.height - 720) // 2 if len(sys.argv) < 5 else int(sys.argv[4])
        im = im.crop((0, t, 1640, t + 720))
        im = words(im, [("Nightmare", F("Lora-Bold.ttf", 106), (190, 215)), ("Minute", F("Lora-Bold.ttf", 106), (190, 324))], (244, 240, 232), (0, 0, 6), 12, 1.6)
    elif k == "cubolab":                                       # the YouTube banner, cut to the part with the name and the people
        w = 2030
        x0, y0 = 1312 - w // 2, (im.height - round(w * 720 / 1640)) // 2
        im = im.crop((x0, y0, x0 + w, y0 + round(w * 720 / 1640))).resize((1640, 720), Image.LANCZOS)
    im.save(sys.argv[3], quality=94)
