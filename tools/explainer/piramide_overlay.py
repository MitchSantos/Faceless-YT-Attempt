"""Captions, counters and sound for piramide.py.
    python tools/explainer/piramide_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# keep in step with piramide.py
END, T_CUT, T_ONE = 46.5, 3.0, 3.25
T_PULL0, T_B0, T_B1 = 7.4, 6.8, 38.4
T_RAMP0, T_RAMP1, T_RBACK0 = 19.4, 22.0, 26.0
T_DOWN0, T_ANS, T_TALL, T_CARD = 38.9, 38.6, 40.2, 41.5
TOTAL, NL, H_M = 2_300_000, 12, 146
NEXT = "PRÓXIMO: POR QUE O GELO FLUTUA?"

CAPS = [
    (-1.0, "BLOCO POR BLOCO, HÁ ≈ 4.500 ANOS", TEAL, CREAM),
    (1.6, "QUANTOS SÃO? VAMOS CONTAR.", RED, CREAM),
    (T_CUT, "COMEÇA COM 1 BLOCO DE PEDRA", CREAM, INK),
    (4.7, "CADA UM PESA ≈ 2,5 TONELADAS", GOLD, INK),
    (6.9, "AGORA, EMPILHE…", CREAM, INK),
    (9.6, "CAMADA POR CAMADA", CREAM, INK),
    (12.6, "A OBRA LEVOU ≈ 20 ANOS", CREAM, INK),
    (15.8, "≈ 315 BLOCOS POR DIA!", GOLD, INK),
    (19.4, "NUM DIA DE 10 HORAS DE TRABALHO…", CREAM, INK),
    (22.2, "1 BLOCO A CADA ≈ 2 MINUTOS!", TEAL, CREAM),
    (25.6, "TODO DIA, DURANTE 20 ANOS", CREAM, INK),
    (28.9, "A BASE É QUE LEVA MAIS BLOCOS", CREAM, INK),
    (31.6, "E SOBE ATÉ ≈ 146 METROS", GOLD, INK),
    (35.2, "FALTA SÓ O TOPO…", CREAM, INK),
    (T_ANS, "≈ 2,3 MILHÕES DE BLOCOS!", TEAL, CREAM),
    (T_TALL, "A MAIS ALTA DO MUNDO POR ≈ 3.800 ANOS", GOLD, INK),
]
# (from, to, point, label, fill, ink, dy)
TAGS = [(T_CUT + 0.3, 7.3, "you", "VOCÊ", TEAL, CREAM, -30), (4.9, 7.3, "hero", "≈ 2,5 T", GOLD, INK, -30),
        (10.8, 13.5, "you", "VOCÊ", TEAL, CREAM, -26), (T_TALL + 0.3, T_CARD, "you", "VOCÊ", TEAL, CREAM, -26)]
_script: dict = {}


def script(L):
    """Sound times that follow the scene: each block that reaches the top, each layer that closes."""
    if _script:
        return _script
    rows = L["rows"]
    deliv, layers = [], []
    for a, b in zip(rows, rows[1:]):
        if b["since"] >= 0 and (a["since"] < 0 or b["since"] < a["since"]) and not b["hook"]:
            deliv.append(b["t"])
        if not b["hook"] and not a["hook"] and int(b["s"] + 1e-6) > int(a["s"] + 1e-6):
            layers.append(b["t"])
    _script.update(deliv=deliv, layers=layers)
    return _script


def cues(L):
    S = script(L)
    c = [(0.05, "boing.wav", 0.45), (0.15, "sparkle.wav", 0.45), (1.6, "squeak.wav", 0.4), (T_CUT, "slide-down.wav", 0.5),
         (T_ONE, "boing.wav", 0.5), (4.7, "ding.wav", 0.55), (T_PULL0, "zip-up.wav", 0.5), (12.6, "ding.wav", 0.45),
         (15.8, "ding.wav", 0.6), (T_RAMP0, "zip-up.wav", 0.4), (22.2, "sparkle.wav", 0.55), (31.6, "power-up.wav", 0.45),
         (T_B1, "sparkle.wav", 0.6), (T_ANS, "ding.wav", 0.7), (T_DOWN0, "slide-down.wav", 0.4),
         (T_TALL, "power-up.wav", 0.55), (T_CARD, "sparkle.wav", 0.5)]
    for t in S["deliv"]:
        if t < T_B1:
            c.append((t, "puff.wav", 0.28 if T_RAMP0 <= t < T_RBACK0 + 1 else 0.16))
    for t in S["layers"]:
        if t < T_B1 - 0.3:
            c.append((t, "ding.wav", 0.22))
    return sorted(c)


def clock_chip(d, cx, cy, since, a=255):
    """Time since the last block reached the top: the video runs 1 s = 1 min of work."""
    m = since % 2.0 if since >= 0 else 0.0
    w, h = 300, 250
    b = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    d.rounded_rectangle((b[0] + 5, b[1] + 7, b[2] + 5, b[3] + 7), 26, fill=(20, 10, 4, int(a * 0.35)))
    d.rounded_rectangle(b, 26, fill=CREAM + (a,))
    ox, oy, r = cx, cy - 40, 58
    d.ellipse((ox - r, oy - r, ox + r, oy + r), fill=(255, 250, 240, a), outline=INK + (a,), width=8)
    d.pieslice((ox - r + 10, oy - r + 10, ox + r - 10, oy + r - 10), -90, -90 + 360 * m / 2.0, fill=TEAL + (a,))
    ang = 2 * math.pi * m / 2.0
    d.line((ox, oy, ox + (r - 14) * math.sin(ang), oy - (r - 14) * math.cos(ang)), fill=INK + (a,), width=8)
    d.ellipse((ox - 8, oy - 8, ox + 8, oy + 8), fill=INK + (a,))
    sec = int(m * 60)
    d.text((cx, cy + 62), f"{sec // 60}:{sec % 60:02d} MIN", font=hud.F(44), fill=INK + (a,), anchor="mm")
    d.text((cx, cy + 104), "POR BLOCO", font=hud.F(28), fill=hud.DIM + (a,), anchor="mm")


def ruler(d, p, s, a):
    """A height ruler beside the pyramid, filled up to the layers built so far."""
    (x0, y0), (x1, y1) = p["rul0"], p["rul1"]
    x0, y0, x1, y1 = x0 * W, y0 * H, x1 * W, y1 * H
    k = min(max(s / NL, 0.0), 1.0)
    d.line((x0, y0, x1, y1), fill=(38, 22, 12, int(a * 0.9)), width=14)
    d.line((x0, y0, x1, y1), fill=(246, 236, 216, int(a * 0.55)), width=6)
    xm, ym = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    d.line((x0, y0, xm, ym), fill=GOLD + (a,), width=10)
    for x, y in ((x0, y0), (x1, y1)):
        d.line((x - 22, y, x + 22, y), fill=(38, 22, 12, a), width=8)
    d.line((xm - 26, ym, xm + 26, ym), fill=GOLD + (a,), width=10)
    hud.chip(d, xm + 92, ym, f"≈ {hud.num(H_M * k)} M", 34, GOLD if k < 1 else TEAL, INK if k < 1 else CREAM, a,
             pad=(14, 8))


def draw(d, t, row, L):
    for y in range(0, 300):                               # a soft dark band keeps the title calm
        a = int(120 * min(1.0, (300 - y) / 150.0))
        d.line((0, y, W, y), fill=(30, 18, 10, a))
    a = int(235 * max(0.0, 1 - abs(t - T_CUT + 0.02) / 0.14))   # a soft flash on the cut
    if a > 0:
        d.rectangle((0, 0, W, H), fill=CREAM + (a,))
    hud.title(d, ("QUANTOS BLOCOS TEM", "A GRANDE PIRÂMIDE?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "≈ 2,3 MILHÕES DE BLOCOS", "cada um com ≈ 2,5 toneladas, em média"),
                                (GOLD, "≈ 315 BLOCOS POR DIA", "durante ≈ 20 anos: 1 a cada ≈ 2 minutos"),
                                (RED, "≈ 146 METROS DE ALTURA", "a mais alta feita por pessoas por ≈ 3.800 anos")],
                 NEXT, y0=1270)
        return
    for (t0, t1, key, label, fill, ink, dy) in TAGS:
        if t0 <= t < t1:
            a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
            hud.tag(d, p[key], label, 34, fill, ink, dy=dy, a=a)
    if 28.8 <= t:                                         # the height ruler for the last stretch
        a = int(255 * hud.ease((t - 28.8) / 0.3))
        ruler(d, p, row["s"], a)
    if T_RAMP1 - 0.4 <= t < T_RBACK0 + 0.3:               # 1 s of video = 1 minute of work
        a_ok = hud.ease((t - T_RAMP1 + 0.4) / 0.3) * hud.ease((T_RBACK0 + 0.3 - t) / 0.3)
        if a_ok > 0:
            clock_chip(d, W - 200, 1330, row["since"], int(255 * a_ok))

    # the counter
    b = row["blocks"]
    done = t >= T_B1
    if done:
        hud.counter(d, "BLOCOS: ≈ 2.300.000", fill=TEAL, ink=CREAM)
    else:
        shown = b if b < 1000 else int(round(b, -2))
        hud.counter(d, f"BLOCOS: {hud.num(shown)}")
    if b >= 1:
        year = max(1, math.ceil(20 * b / TOTAL - 1e-9))
        hud.outlined(d, W // 2, 1752, f"ANO {year} DE 20" if b > 1 else "≈ 2,5 TONELADAS", 44, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, cues, END)
