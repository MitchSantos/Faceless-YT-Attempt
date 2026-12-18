"""Rendered explainer frames + labels.json -> finished vertical clip: glow, title, counters, tags, SFX.

  python -m tools.explainer.overlay FRAMES_DIR OUT.mp4
FRAMES_DIR holds f_0001.png... and labels.json from tools/explainer/lag.py.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/explainer"))
from lag import CAP, END, FPS, T_FIX, T_RUSH  # noqa: E402

W, H = 1080, 1920
FONT = str(ROOT / "assets/fonts/Inter-Black.otf")
F = {n: ImageFont.truetype(FONT, n) for n in (30, 34, 40, 46, 58, 66, 76)}
WHITE, DIM = (245, 246, 250), (150, 156, 175)
GREEN, YELLOW, RED, CYAN, PURPLE = (70, 235, 140), (255, 205, 60), (255, 70, 100), (80, 220, 255), (170, 120, 255)

BEATS = [  # start, number, heading, subline, colour
    (0.0, 1, "UM SERVIDOR", "Cada clique vira uma mensagem", CYAN),
    (T_RUSH, 2, "50 JOGADORES ENTRAM", "Fila no servidor = LAG", RED),
    (T_FIX, 3, "MAIS SERVIDORES", "O jogo divide a galera", GREEN),
]
TITLE = "POR QUE O ROBLOX LAGA?"
TEASER = "PARTE 2: E O SEU WI-FI?"


def players_at(t):
    if t < T_RUSH + 0.15:
        return 1
    return min(50, 1 + int((t - T_RUSH - 0.15) / 0.045) + 1)


def ping_at(q1):
    return 40 + q1 * 45


def ping_col(p):
    return GREEN if p < 120 else (YELLOW if p < 350 else RED)


def bloom(img: Image.Image) -> Image.Image:
    a = np.asarray(img).astype(np.float32) / 255
    bright = np.clip(a - 0.55, 0, 1) * 2.2
    small = Image.fromarray((bright * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    g1 = np.asarray(small.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    g2 = np.asarray(small.filter(ImageFilter.GaussianBlur(18)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    out = 1 - (1 - a) * (1 - np.clip(g1 * 0.55 + g2 * 0.45, 0, 1))      # screen blend
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def rrect(d, box, r, fill=None, outline=None, width=2):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def ease(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3


def hud(img: Image.Image, t: float, row: dict, smooth: dict) -> Image.Image:
    base = img.convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    # darken the top so text always reads
    grad = np.linspace(0.82, 0, 560)[:, None] * np.ones((1, W))
    shade = Image.fromarray((grad * 255).astype(np.uint8), "L")
    lay.paste((8, 9, 16, 255), (0, 0, W, 560), shade)
    d = ImageDraw.Draw(lay)

    d.text((60, 92), TITLE, font=F[58], fill=WHITE)
    beat = max(i for i, b in enumerate(BEATS) if t >= b[0])
    for i, b in enumerate(BEATS):              # progress segments under the title
        x0 = 60 + i * 120
        rrect(d, (x0, 172, x0 + 104, 180), 4, fill=b[4] + ((255,) if i <= beat else (70,)))

    start, num, head, sub, col = BEATS[beat]
    k = ease((t - start) / 0.25)
    dx = int((1 - k) * -60)
    alpha = int(255 * k)
    rrect(d, (60 + dx, 218, 128 + dx, 286), 14, fill=col + (alpha,))
    d.text((94 + dx, 252), str(num), font=F[46], fill=(10, 10, 16, alpha), anchor="mm")
    d.text((148 + dx, 252), head, font=F[66], fill=WHITE[:3] + (alpha,), anchor="lm")
    d.text((62 + dx, 318), sub, font=F[40], fill=col + (alpha,))

    # counters
    n = players_at(t)
    p = smooth["ping"] = smooth.get("ping", 40) + (ping_at(row["queue"]["1"]) - smooth.get("ping", 40)) * 0.18
    for x0, label, val, vcol in ((60, "JOGADORES", f"{n}", WHITE), (560, "PING", f"{int(round(p))} ms", ping_col(p))):
        rrect(d, (x0, 382, x0 + 460, 456), 12, fill=(20, 22, 34, 230), outline=(60, 66, 90, 255))
        d.text((x0 + 22, 419), label, font=F[30], fill=DIM, anchor="lm")
        d.text((x0 + 438, 419), val, font=F[46], fill=vcol, anchor="rm")

    # server load tags
    for k_, (sx, sy) in row["servers"].items():
        q = row["queue"][k_]
        share = 1.0 if len(row["active"]) == 1 else 1 / len(row["active"])
        if len(row["active"]) == 1:
            load = 100 if t >= T_RUSH + 2.0 else (8 if t < T_RUSH else int(8 + (t - T_RUSH) / 2.0 * 92))
        else:
            load = 100 if q > 3 else int(round(share * 100))
        tag = f"{load}%"
        c = RED if load >= 90 else GREEN
        x, y = sx * W, sy * H - 44
        tw = d.textlength(tag, font=F[34])
        rrect(d, (x - tw / 2 - 16, y - 26, x + tw / 2 + 16, y + 26), 12, fill=(12, 14, 22, 235), outline=c + (255,), width=3)
        d.text((x, y), tag, font=F[34], fill=c, anchor="mm")

    if t > END - 2.6:   # part-2 hook
        a = int(255 * ease((t - (END - 2.6)) / 0.3))
        rrect(d, (90, 1640, W - 90, 1740), 20, fill=(20, 16, 40, int(a * 0.92)), outline=PURPLE + (a,), width=3)
        d.text((W // 2, 1690), TEASER, font=F[46], fill=WHITE[:3] + (a,), anchor="mm")
    return Image.alpha_composite(base, lay).convert("RGB")


def sfx(out_wav: Path, labels: list[dict]):
    s = ROOT / "assets/sfx"
    cues = [(0.25, "sparkle.wav", 0.5)]
    for i in range(0, 49, 6):                       # a few pops as the crowd arrives
        cues.append((T_RUSH + 0.15 + i * 0.045, "squeak.wav", 0.35))
    cues.append((T_RUSH + 2.2, "slide-down.wav", 0.6))  # server overwhelmed
    cues.append((T_FIX, "power-up.wav", 0.8))
    calm = next((r["t"] for r in labels if r["t"] > T_FIX and r["queue"]["1"] == 0), T_FIX + 4)
    cues.append((calm, "ding.wav", 0.7))
    cues.append((END - 2.6, "zip-up.wav", 0.6))
    inputs, parts = ["-f", "lavfi", "-t", str(END), "-i", "anullsrc=r=48000:cl=stereo"], []
    for i, (t, name, vol) in enumerate(cues, start=1):
        inputs += ["-i", str(s / name)]
        ms = int(t * 1000)
        parts.append(f"[{i}]volume={vol},adelay={ms}|{ms}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(1, len(cues) + 1))
    fc = ";".join(parts) + f";[0]{mix}amix=inputs={len(cues) + 1}:normalize=0,loudnorm=I=-16:TP=-1.5[out]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", "-t", str(END),
                    "-ar", "48000", str(out_wav)], check=True)


def main(frames_dir: str, out: str):
    fd = Path(frames_dir)
    labels = json.loads((fd / "labels.json").read_text())
    for r in labels:
        r["queue"] = {str(k): v for k, v in r["queue"].items()}
        r["servers"] = {str(k): v for k, v in r["servers"].items()}
    files = sorted(fd.glob("f_*.png"))
    smooth: dict = {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for i, f in enumerate(files):
            row = labels[min(i, len(labels) - 1)]
            img = Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS)
            hud(bloom(img), row["t"], row, smooth).save(tmp / f"o_{i + 1:04d}.png")
        sfx(tmp / "sfx.wav", labels)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(tmp / "o_%04d.png"),
                        "-i", str(tmp / "sfx.wav"), "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
