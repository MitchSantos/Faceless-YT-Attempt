"""Captions, counters and sound for sol.py.   python tools/explainer/sol_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

END = 45.5                                                                   # keep in step with sol.py
T_TOSS, T_ROW0, T_ROW1, T_RUL0 = 2.3, 3.0, 7.8, 9.2
T_IN, T_ONE0, T_BIG, T_GO, T_LVL, T_JUP, T_FULL, T_CARD = 10.6, 11.3, 15.5, 16.5, 17.0, 19.2, 34.5, 40.5
N_WIDE, N_FIT, KM_EARTH = 109, 1300000, 12742
N_ONE, ONE_ROLL = 24, 0.8
ONE_EXIT = [T_ONE0 + 3.2 * (q / (N_ONE - 1)) ** 0.7 + ONE_ROLL for q in range(N_ONE)]     # when each single Earth drops in
BLUE = (36, 104, 178)
CAPS = [
    (-1.0, "ESSE PONTINHO É A TERRA. NA ESCALA!", CREAM, INK),
    (T_ROW0, "QUANTAS TERRAS DE UM LADO AO OUTRO?", CREAM, INK),
    (T_ROW1, "A LARGURA DO SOL: CERCA DE 109 TERRAS", TEAL, CREAM),
    (T_IN, "E LÁ DENTRO? QUANTAS CABEM?", CREAM, INK),
    (12.1, "UMA TERRA DE CADA VEZ…", CREAM, INK),
    (13.7, "ASSIM NÃO ACABA NUNCA.", RED, CREAM),
    (T_BIG + 0.2, "NOVA REGRA: 1 BOLINHA = 1.000 TERRAS", TEAL, CREAM),
    (17.3, "AGORA VAI!", CREAM, INK),
    (T_JUP, "ESTE É JÚPITER, O MAIOR PLANETA", GOLD, INK),
    (21.0, "NELE CABEM CERCA DE 1.300 TERRAS", GOLD, INK),
    (23.2, "E O SOL? AINDA ESTÁ QUASE VAZIO", CREAM, INK),
    (25.6, "NO SOL CABEM CERCA DE 1.000 JÚPITERES", GOLD, INK),
    (28.4, "O SOL: CERCA DE 99,86% DE TODA A MASSA", CREAM, INK),
    (30.6, "…DO SISTEMA SOLAR INTEIRO", CREAM, INK),
    (32.6, "QUASE CHEIO…", CREAM, INK),
    (T_FULL, "CABEM CERCA DE 1,3 MILHÃO DE TERRAS!", TEAL, CREAM),
    (37.3, "E O SOL É SÓ UMA ESTRELA MÉDIA", GOLD, INK),
    (38.9, "HÁ ESTRELAS CENTENAS DE VEZES MAIS LARGAS", CREAM, INK),
]
CUES = [(0.15, "sparkle.wav", 0.5), (T_TOSS, "boing.wav", 0.4), (T_ROW0, "zip-up.wav", 0.45), (4.6, "puff.wav", 0.25),
        (6.2, "puff.wav", 0.25), (T_ROW1, "ding.wav", 0.6), (T_RUL0, "slide-down.wav", 0.45), (T_IN, "squeak.wav", 0.35),
        (12.1, "puff.wav", 0.3), (12.75, "puff.wav", 0.28), (13.25, "puff.wav", 0.26), (13.7, "squeak.wav", 0.4),
        (14.3, "puff.wav", 0.24), (14.8, "puff.wav", 0.24), (T_BIG, "boing.wav", 0.5), (T_BIG + 0.5, "ding.wav", 0.55),
        (T_GO, "slide-down.wav", 0.4), (17.3, "zip-up.wav", 0.5), (18.4, "puff.wav", 0.3), (T_JUP, "boing.wav", 0.5),
        (21.0, "ding.wav", 0.5), (22.6, "slide-down.wav", 0.35), (23.8, "puff.wav", 0.3), (25.6, "ding.wav", 0.5),
        (26.8, "puff.wav", 0.3), (28.4, "ding.wav", 0.5), (29.6, "puff.wav", 0.3), (30.9, "puff.wav", 0.3),
        (32.6, "zip-up.wav", 0.45), (T_FULL, "power-up.wav", 0.6), (T_FULL + 0.1, "sparkle.wav", 0.5),
        (T_FULL + 0.6, "boing.wav", 0.35), (37.3, "ding.wav", 0.6), (38.9, "squeak.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)]
# (from, to, point, label, colour, ink)
TAGS = [(-1.0, T_ROW0 + 0.3, "you", "VOCÊ", TEAL, CREAM), (T_ROW1 + 0.2, T_RUL0, "rowmid", "109 TERRAS", BLUE, CREAM),
        (T_ROW1 + 0.2, T_RUL0 + 0.6, "you", "VOCÊ", TEAL, CREAM),
        (T_BIG + 0.5, T_GO + 0.2, "big", "1.000 TERRAS", BLUE, CREAM),
        (T_JUP + 0.3, 22.9, "jup", "JÚPITER", GOLD, INK), (25.4, 28.0, "you", "VOCÊ", TEAL, CREAM),
        (T_FULL + 0.3, T_CARD, "you", "VOCÊ", TEAL, CREAM)]


def pointer(d, pt, text, t, dx=150, dy=-120, fill=BLUE, a=255):
    """A ring around a tiny thing, with a label on a short line."""
    x, y = pt[0] * W, pt[1] * H
    r = 24 + 5 * math.sin(t * 6.0)
    col = (255, 250, 240, a)
    d.line((x + r * 0.7, y - r * 0.7, x + dx - 40, y + dy + 26), fill=(38, 22, 12, a), width=11)
    d.line((x + r * 0.7, y - r * 0.7, x + dx - 40, y + dy + 26), fill=col, width=5)
    d.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), outline=(38, 22, 12, a), width=12)
    d.ellipse((x - r, y - r, x + r, y + r), outline=col, width=6)
    hud.chip(d, x + dx, y + dy, text, 36, fill, CREAM, a, pad=(18, 10))


def draw(d, t, row, L):
    hud.title(d, ("QUANTAS TERRAS", "CABEM NO SOL?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    for (t0, t1, key, label, fill, ink) in TAGS:
        if t0 <= t < t1 and 0.235 < p[key][1] < 0.80:
            a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
            hud.tag(d, p[key], label, 34, fill, ink, dy=-36, a=a)
    if t < T_ROW0 + 0.5:
        a = int(255 * hud.ease((T_ROW0 + 0.5 - t) / 0.3))
        if a > 0:
            pointer(d, p["earth"], "A TERRA", t, a=a)
    if T_ONE0 + 0.3 < t < T_ONE0 + 1.5:
        a = int(255 * hud.ease((t - T_ONE0 - 0.3) / 0.2) * hud.ease((T_ONE0 + 1.5 - t) / 0.2))
        pointer(d, p["one"], "1 TERRA", t, dx=120, dy=-110, a=a)
    for q, te in enumerate(ONE_EXIT):                      # a "+1" pops where each single Earth drops in
        u = (t - te) / 0.45
        if 0 <= u < 1:
            x, y = p["exit"][0] * W + 30 + 62 * (q % 3), p["exit"][1] * H - 34 - 80 * hud.ease(u)
            hud.outlined(d, x, y, "+1", 44, (150, 205, 255), int(255 * min(1.0, 3 * (1 - u))))
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "1,3 MILHÃO DE TERRAS", "é o que cabe dentro do Sol, em volume (cerca de)"),
                                (GOLD, "109 TERRAS DE LARGURA", "o Sol tem cerca de 1,39 milhão de km de diâmetro"),
                                (RED, "E É UMA ESTRELA MÉDIA", "com 99,86% da massa do Sistema Solar")],
                 "PRÓXIMO: QUANTA ÁGUA EXISTE NA TERRA?", y0=1240)
        return
    fill, ink = CREAM, INK
    if t < T_ROW0:
        text, sub = "TERRAS: 1", "QUANTAS CABEM NAQUELE SOL?"
    elif t < T_IN:
        n = min(max(int(row["row"]), 1), N_WIDE)
        if t >= T_ROW1:
            fill, ink = TEAL, CREAM
            text, sub = "109 TERRAS LADO A LADO", "CERCA DE 1,39 MILHÃO DE KM"
        else:
            text, sub = f"LADO A LADO: {n}", f"{hud.num(n * KM_EARTH)} KM"
    else:
        n = row["ones"]
        big = int(round(row["frac"] * N_FIT / 1000.0)) * 1000
        if t >= T_FULL:
            big, fill, ink = N_FIT, TEAL, CREAM
        n = max(n, big)
        text = f"TERRAS: {hud.num(n)}"
        if t < T_BIG + 0.2:
            sub = "CONTANDO DE UMA EM UMA…"
        else:
            pct = 100 if t >= T_FULL else min(int(row["frac"] * 100), 99)
            sub = f"1 BOLINHA = 1.000 TERRAS  ·  {pct}% CHEIO"
    hud.counter(d, text, fill=fill, ink=ink)
    hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
