"""Finishes a pause-game video: letters, timers, room counter, the door flashes and the rewind."""
import math
import subprocess
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
W, H = 1080, 1920
YEL, GRN, RED, WHT, INK = (255, 200, 30), (40, 232, 130), (255, 62, 76), (255, 255, 255), (16, 16, 30)
G = {}


def init(mod, fd, tmp):
    import importlib.util
    s = importlib.util.spec_from_file_location("ep", mod)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    G.update(ep=m, fd=Path(fd), tmp=Path(tmp), cache={})


def font(n):
    from PIL import ImageFont
    return ImageFont.truetype(str(ROOT / "assets/fonts/Inter-Black.otf"), n)


def pic(j):
    """Rendered picture j (0-based) at full size, 0..1."""
    from PIL import Image, ImageFilter
    if j in G["cache"]:
        return G["cache"][j]
    f = next((x for q in (0, 1, -1) for x in (G["fd"] / f"f_{j + q + 1:04d}.png", G["fd"] / f"still_{j + q + 1:04d}.png") if x.exists()), None)
    if f is None:
        return None
    a = Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 55, 2))
    a = np.asarray(a).astype(np.float32) / 255
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(np.hypot((x - W / 2) / W, (y - H / 2) / H) - 0.42, 0, 1)
    a = a * (1 - 0.55 * v)[..., None]
    if len(G["cache"]) > 5:
        G["cache"].pop(next(iter(G["cache"])))
    G["cache"][j] = a
    return a


def pop(t, t0, d=0.16):
    """Size of a word that jumps in: a little too big, then right."""
    u = min(1.0, max(0.0, (t - t0) / d))
    return 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2 if u < 1 else 1.0


def word(im, text, y, size, col=WHT, t=1e9, t0=0.0, tilt=0.0, x=W / 2, stroke=13):
    from PIL import Image, ImageDraw
    f = font(size)
    k = pop(t, t0)
    if k <= 0.03:
        return
    d = ImageDraw.Draw(im)
    while d.textlength(text, font=f) > W - 120:
        size -= 3
        f = font(size)
    w, h = int(d.textlength(text, font=f)) + 80, size + 80
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    q = ImageDraw.Draw(lay)
    q.text((w / 2, h / 2 + 7), text, font=f, fill=(*INK, 255), anchor="mm", stroke_width=stroke, stroke_fill=(*INK, 255))
    q.text((w / 2, h / 2), text, font=f, fill=(*col, 255), anchor="mm", stroke_width=stroke, stroke_fill=(*INK, 255))
    q.text((w / 2, h / 2), text, font=f, fill=(*col, 255), anchor="mm")
    lay = lay.resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS)
    if tilt:
        lay = lay.rotate(tilt, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(lay, (max(0, int(x - lay.width / 2)), max(0, int(y - lay.height / 2))))


def timer(im, u, y=372):
    """The bar that runs out, yellow, then red. u: 1 full .. 0 empty."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    w, h = 620, 40
    x0 = (W - w) / 2
    d.rounded_rectangle((x0 - 10, y - 10, x0 + w + 10, y + h + 10), 30, fill=(*INK, 255))
    c = YEL if u > 0.4 else RED
    if u > 0.02:
        d.rounded_rectangle((x0, y, x0 + max(h, w * u), y + h), 20, fill=(*c, 255))
        d.rounded_rectangle((x0 + 12, y + 7, x0 + max(h, w * u) - 12, y + 14), 4, fill=(255, 255, 255, 110))


def pips(im, room, t, ok):
    """Three squares in the corner: which room you are in, which ones you have got through."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    for k in range(3):
        x, y, s = 62 + k * 74, 96, 56
        c = GRN if k < ok else YEL if k == room else (70, 74, 110)
        g = 5 * abs(math.sin(t * 5)) if k == room and k >= ok else 0
        d.rounded_rectangle((x - 7 - g, y - 7 - g, x + s + 7 + g, y + s + 7 + g), 17, fill=(*INK, 255))
        d.rounded_rectangle((x, y, x + s, y + s), 11, fill=(*c, 255))
        if k < ok:
            d.line([(x + 13, y + 29), (x + 24, y + 41), (x + 44, y + 16)], fill=(*INK, 255), width=9, joint="curve")
        else:
            d.text((x + s / 2, y + s / 2), str(k + 1), font=font(36), fill=(*INK, 255), anchor="mm")


def rewind(i, t, a, b, src0, src1):
    """Backwards through pictures that really happened: colours split, lines slip."""
    u = (t - a) / (b - a)
    e = u * u * (3 - 2 * u)
    fps = G["ep"].FPS
    j = int(round((src0 + (src1 - src0) * e) * fps))
    p = pic(j)
    if p is None:
        return None
    g = np.random.default_rng(i)
    k = math.sin(math.pi * u) ** 0.5
    s = int(16 * k)
    o = p.copy()
    o[..., 0], o[..., 2] = np.roll(p[..., 0], s, 1), np.roll(p[..., 2], -s, 1)
    for _ in range(int(9 * k)):
        y, h = g.integers(0, H - 80), g.integers(8, 70)
        o[y:y + h] = np.roll(o[y:y + h], int(g.normal(0, 70)), 1)
    o = o * (1 - 0.18 * k * ((np.arange(H) // 5) % 2)[:, None, None]) + np.array((0.05, 0.0, 0.12), np.float32) * k
    return o


def frame(i):
    from PIL import Image
    ep = G["ep"]
    t = i / ep.FPS
    im = ep.finish_frame(__import__("sys").modules[__name__], i, t)
    if im is not None:
        im.convert("RGB").save(G["tmp"] / f"o_{i + 1:04d}.jpg", quality=95)
    _ = Image


def finish(ep, argv, only=None):
    from multiprocessing import Pool
    fd, out = argv[0], argv[1]
    with tempfile.TemporaryDirectory() as tmp:
        with Pool(initializer=init, initargs=(ep.__file__, fd, only or tmp)) as p:
            p.map(frame, range(ep.N) if only is None else [int(x) for x in argv[3].split(",")], chunksize=6)
        if only:
            return
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", str(ep.FPS), "-i", f"{tmp}/o_%04d.jpg", "-i", argv[2], "-map", "0:v", "-map", "1:a", "-t", f"{ep.END}",
                        "-c:v", "libx264", "-crf", "19", "-maxrate", "18M", "-bufsize", "36M", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", out], check=True)
    print(out)
