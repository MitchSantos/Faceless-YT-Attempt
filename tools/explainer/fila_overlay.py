"""fila.py frames (12 fps) + labels.json -> finished 24 fps vertical clip: title, captions, tags, counters, sound.

  python tools/explainer/fila_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]
"""
from __future__ import annotations

import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
T_STALL, T_WHY, T_SIM, T_FIX, T_RECAP, END = 3.0, 14.0, 22.0, 32.0, 43.5, 47.5   # keep in step with fila.py
W, H, FPS = 1080, 1920, 24
FONT = str(ROOT / "assets/fonts/Inter-Black.otf")
_fonts: dict = {}
CREAM, INK, TEAL, RED, DIM = (246, 236, 216), (44, 28, 18), (13, 170, 160), (222, 62, 48), (150, 120, 96)
CLOCK = 15          # one second on screen stands for 15 s in the shop
NEXT = "PRÓXIMO: POR QUE O TRÂNSITO PARA DO NADA?"


def F(n):
    if n not in _fonts:
        _fonts[n] = ImageFont.truetype(FONT, n)
    return _fonts[n]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def mmss(sec):
    sec = int(sec)
    return f"{sec // 60}:{sec % 60:02d}"


def chip(d, cx, cy, text, size, fill, ink, a=255, pad=(26, 16), outline=None):
    f = F(size)
    while d.textlength(text, font=f) > W - 150 and size > 26:
        size -= 2
        f = F(size)
    tw = d.textlength(text, font=f)
    box = (cx - tw / 2 - pad[0], cy - size / 2 - pad[1], cx + tw / 2 + pad[0], cy + size / 2 + pad[1])
    d.rounded_rectangle((box[0] + 5, box[1] + 7, box[2] + 5, box[3] + 7), 22, fill=(20, 10, 4, int(a * 0.35)))
    d.rounded_rectangle(box, 22, fill=fill + (a,), outline=(outline + (a,)) if outline else None, width=5)
    d.text((cx, cy), text, font=f, fill=ink + (a,), anchor="mm")


def monte_carlo(n=1000):
    """How often each of 3 identical queues is the fastest (4 customers ahead, 10% of customers are slow)."""
    rng = random.Random(2026)
    wins = [0, 0, 0]
    for _ in range(n):
        t = [sum(rng.uniform(7, 11) if rng.random() < 0.10 else rng.uniform(1.7, 2.5) for _ in range(4)) for _ in range(3)]
        wins[t.index(min(t))] += 1
    return wins


def build_script(L):
    rows = L["rows"]
    rival_out = next((r["t"] for i, r in enumerate(rows) if i and rows[i - 1]["rival_here"] and not r["rival_here"]), 11.0)
    you_out = next((r["t"] for i, r in enumerate(rows) if i and rows[i - 1]["you_wait"] is not None and r["you_wait"] is None
                    and r["t"] < T_FIX), 20.0)
    you_out2 = next((r["t"] for i, r in enumerate(rows) if i and rows[i - 1]["you_wait"] is not None and r["you_wait"] is None
                     and r["t"] > T_FIX), END)
    caps = [
        (0.3, "VOCÊ ESCOLHE A FILA MENOR…", CREAM, INK),
        (T_STALL + 0.5, "…E ELA TRAVA.", RED, CREAM),
        (rival_out, "QUEM CHEGOU COM VOCÊ JÁ FOI.", CREAM, INK),
        (T_WHY, "AZAR? NÃO. É MATEMÁTICA.", CREAM, INK),
        (T_WHY + 3.6, "3 FILAS: A SUA SÓ GANHA 1 VEZ EM 3", TEAL, CREAM),
        (T_SIM, "TESTAMOS EM 1.000 COMPRAS", CREAM, INK),
        (T_FIX, "A SOLUÇÃO: FILA ÚNICA", TEAL, CREAM),
        (T_FIX + 4.5, "UM CAIXA TRAVOU? A FILA ANDA.", CREAM, INK),
    ]
    return dict(caps=caps, rival_out=rival_out, you_out=you_out, you_out2=you_out2, wins=monte_carlo())


def hud(img, t, row, L, S):
    base = img.convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, line in enumerate(("POR QUE A OUTRA FILA", "SEMPRE ANDA MAIS RÁPIDO?")):
        d.text((W // 2, 150 + i * 80), line, font=F(64), fill=(255, 250, 240, 255), anchor="mm",
               stroke_width=7, stroke_fill=(38, 22, 12, 255))
    # caption for the current beat
    if t < T_RECAP:
        start, text, fill, ink = max((c for c in S["caps"] if t >= c[0]), default=(None,) * 4, key=lambda c: c[0])
        if text:
            k = ease((t - start) / 0.22)
            chip(d, W // 2, 345 + int((1 - k) * 26), text, 46, fill, ink, int(255 * k))
    # who is who
    you, rival = row.get("you"), row.get("rival")
    if you and (t < 3.2 or 5.6 < t < T_WHY - 1.2 or T_FIX + 0.3 < t < T_FIX + 3.2):
        chip(d, you[0] * W, you[1] * H - 34, "VOCÊ", 40, TEAL, CREAM, pad=(18, 10))
    if rival and (0.7 < t < 3.2 or T_FIX + 0.9 < t < T_FIX + 3.2):
        chip(d, rival[0] * W, rival[1] * H - 30, "CHEGOU JUNTO", 30, RED, CREAM, pad=(14, 9))
    # 1/3 over each checkout
    if T_WHY + 3.6 <= t < T_SIM:
        for i, (x, y) in enumerate(row["lamps"]):
            k = ease((t - T_WHY - 3.6 - i * 0.25) / 0.25)
            if k > 0:
                mine = i == 1
                chip(d, x * W + 20, y * H - 110 - int((1 - k) * 20), "1/3", 54, TEAL if mine else CREAM,
                     CREAM if mine else INK, int(255 * k), pad=(20, 12))
    # wait clock
    w1 = L["wait1"] * CLOCK
    if t < T_SIM:
        wait = row["you_wait"] * CLOCK if row["you_wait"] is not None else w1
        late = wait > 150
        chip(d, W // 2, 1640, f"ESPERA  {mmss(wait)}", 62, RED if late else CREAM, CREAM if late else INK, pad=(34, 22))
    elif t < T_FIX:        # tally of the 1000 runs
        k = ease((t - T_SIM - 0.3) / 7.5) if t > T_SIM + 0.3 else 0.0
        k = min(1.0, (t - T_SIM - 0.3) / 7.5) if t > T_SIM + 0.3 else 0.0
        d.rounded_rectangle((70, 1450, W - 70, 1800), 30, fill=CREAM + (245,))
        d.text((W // 2, 1500), "QUAL FILA FOI A MAIS RÁPIDA?", font=F(40), fill=INK + (255,), anchor="mm")
        total = sum(S["wins"])
        for i, wv in enumerate(S["wins"]):
            y = 1570 + i * 72
            n = int(round(wv * k))
            mine = i == 1
            d.text((110, y), f"CAIXA {i + 1}" + ("  (VOCÊ)" if mine else ""), font=F(34), fill=(TEAL if mine else INK) + (255,), anchor="lm")
            x0, x1 = 440, W - 220
            d.rounded_rectangle((x0, y - 18, x1, y + 18), 12, fill=(222, 206, 180, 255))
            d.rounded_rectangle((x0, y - 18, x0 + max(24, (x1 - x0) * n / (total * 0.5)), y + 18), 12,
                                fill=(TEAL if mine else DIM) + (255,))
            d.text((W - 110, y), str(n), font=F(40), fill=INK + (255,), anchor="rm")
    elif t < T_RECAP:
        wait = (row["you_wait"] if row["you_wait"] is not None else L["wait2"]) * CLOCK
        chip(d, W // 2, 1620, f"ESPERA  {mmss(wait)}", 62, CREAM, INK, pad=(34, 22))
        d.text((W // 2, 1722), f"ANTES: {mmss(w1)}", font=F(40), fill=(255, 240, 220, 255), anchor="mm",
               stroke_width=5, stroke_fill=(38, 22, 12, 255))
    else:                  # recap card
        a = int(255 * ease((t - T_RECAP) / 0.3))
        d.rounded_rectangle((60, 1330, W - 60, 1790), 34, fill=CREAM + (int(a * 0.97),))
        items = [(RED, "FILAS SEPARADAS", "a sua só é a mais rápida 1 vez em 3"),
                 (TEAL, "FILA ÚNICA", "um caixa trava e ninguém fica preso")]
        for i, (c, head, sub) in enumerate(items):
            k = ease((t - T_RECAP - 0.2 - i * 0.4) / 0.3)
            if k <= 0:
                continue
            aa, y = int(255 * k), 1385 + i * 140
            d.rounded_rectangle((100, y, 164, y + 64), 16, fill=c + (aa,))
            d.text((132, y + 33), str(i + 1), font=F(42), fill=CREAM + (aa,), anchor="mm")
            d.text((190, y - 2), head, font=F(48), fill=INK + (aa,))
            d.text((192, y + 60), sub, font=F(34), fill=DIM + (aa,))
        k = ease((t - T_RECAP - 1.5) / 0.3)
        if k > 0:
            f = F(36)
            d.text((W // 2, 1725), NEXT, font=f, fill=TEAL + (int(255 * k),), anchor="mm")
    return Image.alpha_composite(base, lay).convert("RGB")


def sound(out_wav, S, music):
    s = ROOT / "assets/sfx"
    cues = [(0.25, "sparkle.wav", 0.5), (T_STALL + 0.5, "slide-down.wav", 0.6), (T_STALL + 0.2, "boing.wav", 0.45),
            (S["rival_out"], "ding.wav", 0.6), (T_WHY, "puff.wav", 0.4), (T_WHY + 3.6, "squeak.wav", 0.4),
            (T_WHY + 3.85, "squeak.wav", 0.4), (T_WHY + 4.1, "squeak.wav", 0.4), (S["you_out"], "ding.wav", 0.4),
            (T_SIM, "zip-up.wav", 0.6), (T_SIM + 7.9, "ding.wav", 0.6), (T_FIX, "power-up.wav", 0.7),
            (T_FIX + 0.6, "boing.wav", 0.35), (min(S["you_out2"], T_RECAP - 0.2), "ding.wav", 0.6),
            (T_RECAP, "sparkle.wav", 0.5)]
    inputs, parts = ["-f", "lavfi", "-t", str(END), "-i", "anullsrc=r=48000:cl=stereo"], []
    for i, (t, name, vol) in enumerate(cues, start=1):
        inputs += ["-i", str(s / name)]
        ms = int(t * 1000)
        parts.append(f"[{i}]volume={vol},adelay={ms}|{ms}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(1, len(cues) + 1))
    n = len(cues) + 1
    if music:
        inputs += ["-i", str(music)]
        parts.append(f"[{n}]volume=0.30[mus]")
        mix += "[mus]"
        n += 1
    fc = ";".join(parts) + f";[0]{mix}amix=inputs={n}:normalize=0,loudnorm=I=-15:TP=-1.5[out]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", "-t", str(END),
                    "-ar", "48000", str(out_wav)], check=True)


def main(frames_dir, out, music=None, only=None):
    fd = Path(frames_dir)
    L = json.loads((fd / "labels.json").read_text())
    S = build_script(L)
    print("[overlay]", {k: v for k, v in S.items() if k != "caps"})
    rows = L["rows"]
    step = FPS // L["fps"]
    cache = (None, None)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        n = len(rows) * step
        for j in (only or range(n)):
            i = min(j // step, len(rows) - 1)
            f = fd / f"f_{i + 1:04d}.png"
            if not f.exists():
                if only:
                    continue
                break
            if cache[0] != i:
                cache = (i, Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS))
            img = hud(cache[1], j / FPS, rows[i], L, S)
            if only:
                img.save(Path(out).with_name(f"hud_{j:04d}.jpg"), quality=88)
            else:
                img.save(tmp / f"o_{j + 1:04d}.jpg", quality=95)
        if only:
            return
        sound(tmp / "a.wav", S, music)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(tmp / "o_%04d.jpg"),
                        "-i", str(tmp / "a.wav"), "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    only = None
    if "--only" in a:
        k = a.index("--only")
        only = [int(x) for x in a[k + 1].split(",")]
        a = a[:k]
    main(a[0], a[1], a[2] if len(a) > 2 else None, only)
