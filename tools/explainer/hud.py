"""CuboLab overlay kit: captions, chips, counters, sound and the final encode (1080x1920, 24 fps).

An episode overlay defines draw(d, t, row, L) (PIL drawing on a transparent layer), a list of sound cues
(time, file in assets/sfx, volume) and the clip length, then calls hud.run(...).
    python tools/explainer/<ep>_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
W, H, FPS = 1080, 1920, 24
FONT = str(ROOT / "assets/fonts/Inter-Black.otf")
_fonts: dict = {}
CREAM, INK, TEAL, RED, DIM = (246, 236, 216), (44, 28, 18), (13, 170, 160), (222, 62, 48), (150, 120, 96)
GOLD = (232, 168, 44)


def F(n):
    if n not in _fonts:
        _fonts[n] = ImageFont.truetype(FONT, n)
    return _fonts[n]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def num(n, dec=0):
    """Brazilian number format: 1.234.567,8"""
    s = f"{n:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def mmss(sec):
    sec = int(sec)
    return f"{sec // 60}:{sec % 60:02d}"


def chip(d, cx, cy, text, size, fill=CREAM, ink=INK, a=255, pad=(26, 16), outline=None, maxw=W - 150):
    f = F(size)
    while d.textlength(text, font=f) > maxw and size > 26:
        size -= 2
        f = F(size)
    tw = d.textlength(text, font=f)
    cx = min(max(cx, tw / 2 + pad[0] + 16), W - tw / 2 - pad[0] - 16)
    b = (cx - tw / 2 - pad[0], cy - size / 2 - pad[1], cx + tw / 2 + pad[0], cy + size / 2 + pad[1])
    d.rounded_rectangle((b[0] + 5, b[1] + 7, b[2] + 5, b[3] + 7), 22, fill=(20, 10, 4, int(a * 0.35)))
    d.rounded_rectangle(b, 22, fill=fill + (a,), outline=(outline + (a,)) if outline else None, width=5)
    d.text((cx, cy), text, font=f, fill=ink + (a,), anchor="mm")


def outlined(d, cx, cy, text, size, fill=(255, 250, 240), a=255, anchor="mm", stroke=None):
    d.text((cx, cy), text, font=F(size), fill=fill + (a,), anchor=anchor,
           stroke_width=stroke or max(4, size // 9), stroke_fill=(38, 22, 12, a))


def title(d, lines, size=64, y=150):
    for i, line in enumerate(lines):
        f = size
        while d.textlength(line, font=F(f)) > W - 110:
            f -= 2
        outlined(d, W // 2, y + i * int(size * 1.25), line, f, stroke=7)


def caption(d, t, caps, y=345, size=46, until=None):
    """caps: [(start, text, fill, ink)]; shows the latest one that has started."""
    if until is not None and t >= until:
        return
    cur = None
    for c in caps:
        if t >= c[0] and (cur is None or c[0] >= cur[0]):
            cur = c
    if cur and cur[1]:
        k = ease((t - cur[0]) / 0.22)
        chip(d, W // 2, y + int((1 - k) * 26), cur[1], size, cur[2] if len(cur) > 2 else CREAM,
             cur[3] if len(cur) > 3 else INK, int(255 * k))


def counter(d, text, sub=None, y=1640, fill=CREAM, ink=INK, size=62):
    chip(d, W // 2, y, text, size, fill, ink, pad=(34, 22))
    if sub:
        outlined(d, W // 2, y + 96, sub, 40, (255, 240, 220))


def tag(d, pt, text, size=38, fill=TEAL, ink=CREAM, dy=-34, a=255):
    """A small label that follows a projected point (pt = [x, y] in 0..1)."""
    if pt and -0.1 < pt[0] < 1.1 and 0.0 < pt[1] < 1.0:
        chip(d, pt[0] * W, pt[1] * H + dy, text, size, fill, ink, a, pad=(18, 10))


def card(d, t, t0, items, next_line=None, y0=1330):
    """End recap card. items: [(colour, heading, sub)] (2 or 3 rows)."""
    a = int(255 * ease((t - t0) / 0.3))
    if a <= 0:
        return
    h = 110 + len(items) * 140 + (60 if next_line else 0)
    d.rounded_rectangle((60, y0, W - 60, y0 + h), 34, fill=CREAM + (int(a * 0.97),))
    for i, (c, head, sub) in enumerate(items):
        k = ease((t - t0 - 0.2 - i * 0.4) / 0.3)
        if k <= 0:
            continue
        aa, y = int(255 * k), y0 + 55 + i * 140
        d.rounded_rectangle((100, y, 164, y + 64), 16, fill=c + (aa,))
        d.text((132, y + 33), str(i + 1), font=F(42), fill=CREAM + (aa,), anchor="mm")
        fs = 48
        while d.textlength(head, font=F(fs)) > W - 300:
            fs -= 2
        d.text((190, y - 2), head, font=F(fs), fill=INK + (aa,))
        fs = 34
        while d.textlength(sub, font=F(fs)) > W - 300:
            fs -= 1
        d.text((192, y + 60), sub, font=F(fs), fill=DIM + (aa,))
    if next_line:
        k = ease((t - t0 - 0.4 * len(items) - 0.7) / 0.3)
        if k > 0:
            fs = 36
            while d.textlength(next_line, font=F(fs)) > W - 180:
                fs -= 1
            d.text((W // 2, y0 + h - 62), next_line, font=F(fs), fill=TEAL + (int(255 * k),), anchor="mm")


def sound(out_wav, cues, end, music=None, music_vol=0.30):
    s = ROOT / "assets/sfx"
    inputs, parts = ["-f", "lavfi", "-t", str(end), "-i", "anullsrc=r=48000:cl=stereo"], []
    for i, (t, name, vol) in enumerate(cues, start=1):
        inputs += ["-i", str(s / name)]
        ms = int(max(t, 0) * 1000)
        parts.append(f"[{i}]volume={vol},adelay={ms}|{ms}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(1, len(cues) + 1))
    n = len(cues) + 1
    if music:
        inputs += ["-i", str(music)]
        parts.append(f"[{n}]volume={music_vol}[mus]")
        mix += "[mus]"
        n += 1
    fc = ";".join(parts) + f";[0]{mix}amix=inputs={n}:normalize=0,loudnorm=I=-15:TP=-1.5[out]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", "-t", str(end),
                    "-ar", "48000", str(out_wav)], check=True)


def run(draw, cues, end, argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    only = None
    if "--only" in a:
        k = a.index("--only")
        only = [int(x) for x in a[k + 1].split(",")]
        a = a[:k]
    fd, out, music = Path(a[0]), a[1], (a[2] if len(a) > 2 else None)
    L = json.loads((fd / "labels.json").read_text())
    rows = L["rows"]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for j in (only or range(len(rows))):
            f = fd / f"f_{j + 1:04d}.png"
            if not f.exists():
                f = fd / f"still_{j + 1:04d}.png"
                if not f.exists():
                    if only:
                        continue
                    break
            base = Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            draw(ImageDraw.Draw(lay), j / FPS, rows[j], L)
            img = Image.alpha_composite(base, lay).convert("RGB")
            if only:
                img.save(Path(out).with_name(f"hud_{j + 1:04d}.jpg"), quality=88)
            else:
                img.save(tmp / f"o_{j + 1:04d}.jpg", quality=95)
        if only:
            return
        sound(tmp / "a.wav", cues(L) if callable(cues) else cues, end, music)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(tmp / "o_%04d.jpg"),
                        "-i", str(tmp / "a.wav"), "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print(out)
