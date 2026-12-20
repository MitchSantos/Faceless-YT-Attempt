"""Captions, counter and sound for xadrez.py.
    python tools/explainer/xadrez_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Square n holds 2^(n-1) grains (exact integers, Brazilian dots). Square 10: 512; square 20: 524.288; square 32:
2.147.483.648 (about 2,1 billion); square 64: 9.223.372.036.854.775.808 (about 9,2 quintillion). The whole board
is 2^64 - 1 = 18.446.744.073.709.551.615 (about 18 quintillion), about 460 billion tonnes at about 25 mg a grain,
more than 500 years of the world's rice harvest.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, DIM, GOLD, INK, RED, TEAL, W  # noqa: E402

# keep in step with xadrez.py
END, T_CUT, T_ANS, T_CARD = 47.0, 3.0, 37.2, 42.0
ROWS = [(2, 8, 4.0, 1.0), (9, 16, 11.4, 0.5), (17, 20, 15.6, 0.57), (21, 32, 19.6, 0.42), (33, 64, 27.4, 0.225)]
FILL = {1: 0.0}
for _n0, _n1, _t0, _dt in ROWS:
    for _n in range(_n0, _n1 + 1):
        FILL[_n] = _t0 + (_n - _n0) * _dt
T_TOT, T_500 = T_ANS + 1.6, T_ANS + 3.0
NEXT = "PRÓXIMO: QUANTAS BACTÉRIAS VIVEM EM VOCÊ?"
TOTAL = 2 ** 64 - 1


def dots(v):
    """Exact integer with Brazilian thousands dots (hud.num goes through a float and rounds big numbers)."""
    return f"{v:,d}".replace(",", ".")


assert dots(TOTAL) == "18.446.744.073.709.551.615" and dots(2 ** 63) == "9.223.372.036.854.775.808"

CAPS = [
    (-1.0, "1 GRÃO. DOBRA A CADA CASA.", TEAL, CREAM),
    (1.6, "64 CASAS DEPOIS… ISSO?", RED, CREAM),
    (T_CUT, "DO COMEÇO: 1 GRÃO NA CASA 1", CREAM, INK),
    (FILL[2], "CASA 2: 2 GRÃOS", CREAM, INK),
    (FILL[3], "CASA 3: 4 GRÃOS", CREAM, INK),
    (FILL[4], "FÁCIL: 8… 16… 32…", TEAL, CREAM),
    (FILL[7], "CASA 7: 64 GRÃOS", CREAM, INK),
    (FILL[8], "CASA 8: 128. AINDA FÁCIL", CREAM, INK),
    (FILL[10], "CASA 10: 512 GRÃOS", CREAM, INK),
    (FILL[12], "AINDA PARECE POUCO…", CREAM, INK),
    (FILL[17], "E DOBRA… E DOBRA…", CREAM, INK),
    (FILL[20], "CASA 20: 524.288 GRÃOS", GOLD, INK),
    (FILL[20] + 1.2, "JÁ É UM SACO CHEIO", CREAM, INK),
    (FILL[21], "AGORA A COISA ACELERA", RED, CREAM),
    (FILL[32], "METADE: CERCA DE 2,1 BILHÕES", TEAL, CREAM),
    (FILL[32] + 1.4, "UM MONTE DO TAMANHO DE UM CAMINHÃO", CREAM, INK),
    (FILL[33] - 0.3, "E AINDA FALTAM 32 CASAS", GOLD, INK),
    (29.4, "AS PILHAS NÃO CABEM MAIS NA MESA", RED, CREAM),
    (FILL[64], "CASA 64: CERCA DE 9,2 QUINTILHÕES", GOLD, INK),
    (T_ANS, "TOTAL: CERCA DE 18 QUINTILHÕES", TEAL, CREAM),
    (T_TOT, "CERCA DE 460 BILHÕES DE TONELADAS", GOLD, INK),
    (T_500, "", CREAM, INK),                             # the 500-year line has its own two-chip caption
]
CUES = [(0.05, "sparkle.wav", 0.45), (1.6, "squeak.wav", 0.4), (T_CUT, "puff.wav", 0.5), (T_CUT + 0.05, "zip-up.wav", 0.4),
        (FILL[4] + 0.1, "ding.wav", 0.35), (FILL[10], "ding.wav", 0.45), (FILL[20], "boing.wav", 0.55),
        (FILL[20] + 0.05, "ding.wav", 0.5), (FILL[21], "power-up.wav", 0.45),
        (22.6, "zip-up.wav", 0.45), (FILL[32], "ding.wav", 0.65), (FILL[32] + 0.05, "boing.wav", 0.45),
        (FILL[33] - 0.3, "power-up.wav", 0.5), (29.4, "slide-down.wav", 0.45), (FILL[64], "ding.wav", 0.7),
        (FILL[64] + 0.05, "sparkle.wav", 0.45), (T_ANS, "ding.wav", 0.7), (T_ANS + 0.05, "sparkle.wav", 0.5),
        (T_TOT, "boing.wav", 0.45), (T_500, "power-up.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)]
# a soft tick for every new square (grains rain on the first ones, every other one later)
CUES += [(FILL[n] + 0.15, "puff.wav", 0.28) for n in range(2, 33) if n not in (20, 32)]
CUES += [(FILL[n], "puff.wav", 0.2) for n in range(34, 64, 2)]
CUES = sorted(CUES)


def panel(d, label, value, sub=None, sub_fill=None, sub_ink=CREAM, ink=INK, y0=1500, h=300, pop=1.0):
    """The bottom counter panel: a label, a (possibly very long) number, a chip under it."""
    d.rounded_rectangle((70 + 5, y0 + 7, W - 70 + 5, y0 + h + 7), 30, fill=(20, 10, 4, 90))
    d.rounded_rectangle((70, y0, W - 70, y0 + h), 30, fill=CREAM + (246,))
    d.text((W // 2, y0 + 48), label, font=hud.F(34), fill=DIM + (255,), anchor="mm")
    fs = 96
    while d.textlength(value, font=hud.F(fs)) > W - 200 and fs > 30:
        fs -= 2
    fs = int(fs * pop)
    d.text((W // 2, y0 + 130), value, font=hud.F(fs), fill=ink + (255,), anchor="mm")
    if sub:
        hud.chip(d, W // 2, y0 + 230, sub, 40, sub_fill or CREAM, sub_ink, pad=(24, 12))


def tag_fade(d, pt, text, t, t0, t1, size=34, fill=TEAL, ink=CREAM, dy=-34):
    if t0 <= t < t1:
        a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
        hud.tag(d, pt, text, size, fill, ink, dy=dy, a=a)


def two_line(d, t, t0, l1, l2, c1=(TEAL, CREAM), c2=(CREAM, INK), until=None):
    if t < t0 or (until is not None and t >= until):
        return
    a = int(255 * hud.ease((t - t0) / 0.22))
    a2 = int(255 * hud.ease((t - t0 - 0.35) / 0.22))
    hud.chip(d, W // 2, 345, l1, 46, c1[0], c1[1], a)
    if a2 > 0:
        hud.chip(d, W // 2, 431, l2, 46, c2[0], c2[1], a2)


def draw(d, t, row, L):
    for y in range(0, 300):                              # a soft dark band keeps the title calm
        a = int(110 * min(1.0, (300 - y) / 150.0))
        d.line((0, y, W, y), fill=(30, 18, 10, a))
    hud.title(d, ("ARROZ NO TABULEIRO:", "QUANTO DÁ?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    two_line(d, t, T_500, "MAIS DE 500 ANOS DE", "TODO O ARROZ DO MUNDO", until=T_CARD)
    p = row["pts"]
    n = row["sq"]

    if t >= T_CARD:
        k = hud.ease((t - T_CARD - 0.1) / 0.3)
        hud.outlined(d, W // 2, 470, "VOCÊ ACEITARIA?", 74, (255, 250, 240), a=int(255 * k), stroke=8)
        hud.card(d, t, T_CARD, [(GOLD, "CASA 32: CERCA DE 2,1 BILHÕES", "metade do tabuleiro: um caminhão de arroz"),
                                (TEAL, "TOTAL: CERCA DE 18 QUINTILHÕES", "a soma das 64 casas: 2⁶⁴ − 1 grãos"),
                                (RED, "460 BILHÕES DE TONELADAS", "mais de 500 anos de todo o arroz do mundo")],
                 NEXT, y0=1250)
        return

    # ---- labels in the scene ----
    tag_fade(d, p["sq1"], "1 GRÃO", t, -1.0, 1.55, 34, CREAM, INK, dy=60)
    tag_fade(d, p["sq1"], "CASA 1", t, T_CUT + 0.3, FILL[2] - 0.05, 34, CREAM, INK, dy=60)
    tag_fade(d, p["you"], "VOCÊ", t, T_CUT + 0.3, FILL[3], 34, dy=-26)
    if FILL[2] <= t < FILL[33] - 0.3:
        hud.tag(d, p["cur"], f"CASA {n}", 32, CREAM, INK, dy=60 if n <= 8 else -44)
    tag_fade(d, p["truck"], "CAMINHÃO", t, 24.0, FILL[33] - 0.3, 30, GOLD, INK, dy=-30)
    tag_fade(d, p["you"], "VOCÊ", t, T_ANS + 0.3, T_CARD, 34, dy=-26)
    tag_fade(d, p["you"], "VOCÊ", t, 28.6, 35.6, 30, dy=-18)

    # ---- the counter ----
    if t >= T_ANS:
        pop = 1 + 0.10 * max(0.0, 1 - (t - T_ANS) / 0.25)
        sub = ("CERCA DE 460 BILHÕES DE TONELADAS", GOLD, INK) if t >= T_TOT else ("CERCA DE 18 QUINTILHÕES", TEAL, CREAM)
        panel(d, "GRÃOS NO TABULEIRO TODO", dots(TOTAL), sub[0], sub[1], sub[2], TEAL, pop=pop)
        return
    v = 2 ** (n - 1)
    last = FILL[n] if t >= T_CUT else 0.0
    pop = 1 + 0.09 * max(0.0, 1 - (t - last) / 0.18) if t >= T_CUT else 1.0
    if t < T_CUT:
        sub, sf, si = "CASA 1 DE 64", TEAL, CREAM
        v = 1
    else:
        sub, sf, si = f"CASA {n} DE 64", CREAM, INK
        if n == 32:
            sub, sf, si = "METADE: CERCA DE 2,1 BILHÕES", TEAL, CREAM
        elif n == 64:
            sub, sf, si = "CERCA DE 9,2 QUINTILHÕES", GOLD, INK
        elif n == 20:
            sub, sf, si = "CASA 20: UM SACO CHEIO", GOLD, INK
    panel(d, "GRÃOS NESTA CASA", dots(v), sub, sf, si, TEAL if n in (32, 64) else INK, pop=pop)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
