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
from lag import END, FPS, T_CABLE, T_FIX, T_RECAP, T_RUSH, T_WIFI  # noqa: E402

W, H = 1080, 1920
FONT = str(ROOT / "assets/fonts/Inter-Black.otf")
F = {n: ImageFont.truetype(FONT, n) for n in (30, 34, 40, 46, 58, 66, 76)}
WHITE, DIM = (245, 246, 250), (150, 156, 175)
GREEN, YELLOW, RED, CYAN, PURPLE = (70, 235, 140), (255, 205, 60), (255, 70, 100), (80, 220, 255), (170, 120, 255)

BEATS = [  # start, number, heading, subline, colour
    (0.0, 1, "UM SERVIDOR", "Cada clique vira uma mensagem", CYAN),
    (T_RUSH, 2, "50 JOGADORES ENTRAM", "Fila no servidor = LAG", RED),
    (T_FIX, 3, "MAIS SERVIDORES", "O jogo divide a galera", GREEN),
    (T_WIFI, 4, "E O SEU WI-FI?", "Wi-Fi fraco perde mensagens", YELLOW),
    (T_CABLE, 5, "USE CABO", "Ou fique perto do roteador", GREEN),
]
TITLE = "POR QUE O ROBLOX LAGA?"
RECAP = [(RED, "SERVIDOR LOTADO", "o jogo abre mais servidores"), (YELLOW, "WI-FI FRACO", "cabo ou perto do roteador")]
NEXT = "PRÓXIMO: POR QUE O FPS CAI?"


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
        x0 = 60 + i * 96
        rrect(d, (x0, 172, x0 + 84, 180), 4, fill=b[4] + ((255,) if i <= beat else (70,)))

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
    target = row["your_ping"] if t >= T_WIFI else ping_at(row["queue"]["1"])
    p = smooth["ping"] = smooth.get("ping", 40) + (target - smooth.get("ping", 40)) * 0.18
    plabel = "SEU PING" if t >= T_WIFI else "PING"
    for x0, label, val, vcol in ((60, "JOGADORES", f"{n}", WHITE), (560, plabel, f"{int(round(p))} ms", ping_col(p))):
        rrect(d, (x0, 382, x0 + 460, 456), 12, fill=(20, 22, 34, 230), outline=(60, 66, 90, 255))
        d.text((x0 + 22, 419), label, font=F[30], fill=DIM, anchor="lm")
        d.text((x0 + 438, 419), val, font=F[46], fill=vcol, anchor="rm")

    # server load tags
    for k_, (sx, sy) in (row["servers"].items() if not (T_WIFI + 0.2 < t < T_RECAP + 0.4) else []):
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

    # YOU + router tags while the camera is on them
    if "you" in row and T_WIFI + 0.4 <= t < T_RECAP:
        a = int(255 * ease((t - T_WIFI - 0.4) / 0.3))
        x, y = row["you"][0] * W, row["you"][1] * H
        rrect(d, (x - 70, y - 30, x + 70, y + 30), 14, fill=(255, 190, 60, a))
        d.text((x, y), "VOCÊ", font=F[40], fill=(20, 14, 6, a), anchor="mm")
        x, y = row["router"][0] * W, row["router"][1] * H
        wifi = t < T_CABLE + 0.4
        tag, c = ("WI-FI FRACO", RED) if wifi else ("CABO", GREEN)
        tw = d.textlength(tag, font=F[34])
        rrect(d, (x - tw / 2 - 16, y - 26, x + tw / 2 + 16, y + 26), 12, fill=(12, 14, 22, int(a * 0.92)), outline=c + (a,), width=3)
        d.text((x, y), tag, font=F[34], fill=c + (a,), anchor="mm")
    for x, y in row.get("lost", []):   # a lost message
        x, y = x * W, y * H
        d.line((x - 16, y - 16, x + 16, y + 16), fill=RED, width=7)
        d.line((x - 16, y + 16, x + 16, y - 16), fill=RED, width=7)

    if t >= T_RECAP + 0.3:   # recap card, like the reference's closing list
        a = int(255 * ease((t - T_RECAP - 0.3) / 0.35))
        rrect(d, (60, 1330, W - 60, 1720), 26, fill=(14, 14, 26, int(a * 0.94)), outline=(70, 76, 110, a), width=3)
        for i, (c, head, sub) in enumerate(RECAP):
            y = 1390 + i * 130
            k = ease((t - T_RECAP - 0.45 - i * 0.35) / 0.3)
            if k <= 0:
                continue
            aa = int(255 * k)
            rrect(d, (100, y, 160, y + 60), 12, fill=c + (aa,))
            d.text((130, y + 31), str(i + 1), font=F[40], fill=(10, 10, 16, aa), anchor="mm")
            d.text((186, y + 2), head, font=F[46], fill=WHITE[:3] + (aa,))
            d.text((188, y + 60), sub, font=F[34], fill=DIM + (aa,))
        k = ease((t - T_RECAP - 1.4) / 0.3)
        if k > 0:
            d.text((W // 2, 1660), NEXT, font=F[40], fill=PURPLE + (int(255 * k),), anchor="mm")
    return Image.alpha_composite(base, lay).convert("RGB")


def sfx(out_wav: Path, labels: list[dict], music: Path | None = None):
    s = ROOT / "assets/sfx"
    cues = [(0.25, "sparkle.wav", 0.5)]
    for i in range(0, 49, 6):                       # a few pops as the crowd arrives
        cues.append((T_RUSH + 0.15 + i * 0.045, "squeak.wav", 0.35))
    cues.append((T_RUSH + 2.2, "slide-down.wav", 0.6))  # server overwhelmed
    cues.append((T_FIX, "power-up.wav", 0.8))
    calm = next((r["t"] for r in labels if r["t"] > T_FIX and r["queue"]["1"] == 0), T_FIX + 4)
    cues.append((calm, "ding.wav", 0.7))
    cues.append((T_WIFI, "slide-down.wav", 0.4))
    lost_t = [r["t"] for i, r in enumerate(labels) if r.get("lost") and not (i and labels[i - 1].get("lost"))]
    cues += [(t, "puff.wav", 0.35) for t in lost_t]
    cues.append((T_CABLE, "zip-up.wav", 0.7))
    cues.append((T_CABLE + 1.6, "ding.wav", 0.6))
    cues.append((T_RECAP + 0.3, "sparkle.wav", 0.5))
    inputs, parts = ["-f", "lavfi", "-t", str(END), "-i", "anullsrc=r=48000:cl=stereo"], []
    for i, (t, name, vol) in enumerate(cues, start=1):
        inputs += ["-i", str(s / name)]
        ms = int(t * 1000)
        parts.append(f"[{i}]volume={vol},adelay={ms}|{ms}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(1, len(cues) + 1))
    n = len(cues) + 1
    if music:
        inputs += ["-i", str(music)]
        parts.append(f"[{n}]volume=0.32[mus]")
        mix += "[mus]"
        n += 1
    fc = ";".join(parts) + f";[0]{mix}amix=inputs={n}:normalize=0,loudnorm=I=-15:TP=-1.5[out]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", "-t", str(END),
                    "-ar", "48000", str(out_wav)], check=True)


def main(frames_dir: str, out: str, music: str | None = None):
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
        sfx(tmp / "sfx.wav", labels, Path(music) if music else None)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(tmp / "o_%04d.png"),
                        "-i", str(tmp / "sfx.wav"), "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
