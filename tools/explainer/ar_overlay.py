"""Captions, counters and sound for ar.py.   python tools/explainer/ar_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# keep in step with ar.py
END, T_EMPTY, T_MEAS, T_C1, T_FULL = 46.0, 3.4, 4.6, 7.9, 17.2
T_CMP0, T_UP0, T_COL0, T_COL1, T_DN0, T_DN1 = 18.0, 21.6, 22.6, 28.4, 30.2, 31.8
T_PRESS, T_LIFT, T_IN, T_OUT, T_OK, T_CARD = 32.0, 33.9, 34.8, 37.0, 39.0, 41.0
T_VOL = 6.1                              # "= 40 m³"
T_HALF = 15.67                           # the first half cube lands (TL[32] in ar.py)
NEXT = "PRÓXIMO: DE CARRO ATÉ A ESTRELA MAIS PERTO?"

CAPS = [
    (-1.0, "QUANTO PESA O AR AQUI DENTRO?", TEAL, CREAM),
    (1.8, "SE DESSE PRA PÔR SÓ O AR NA BALANÇA…", CREAM, INK),
    (T_EMPTY, "PRIMEIRO, TIRA TUDO DO QUARTO", CREAM, INK),
    (T_MEAS, "4 M × 4 M, COM TETO DE 2,5 M", CREAM, INK),
    (T_VOL, "SÃO 40 M³ DE AR", TEAL, CREAM),
    (T_C1 - 0.3, "1 M³ DE AR PESA CERCA DE 1,2 KG", GOLD, INK),
    (9.6, "ISSO NO NÍVEL DO MAR", CREAM, INK),
    (11.0, "AGORA ENCHE, CUBO POR CUBO…", CREAM, INK),
    (13.0, "PARECE NADA, MAS VAI SOMANDO", CREAM, INK),
    (T_HALF - 0.1, "E O ÚLTIMO MEIO METRO ATÉ O TETO", CREAM, INK),
    (T_FULL, "CERCA DE 48 KG DE AR!", TEAL, CREAM),
    (19.3, "QUASE O PESO DE UMA PESSOA", GOLD, INK),
    (T_UP0, "E O AR EM CIMA DE VOCÊ?", CREAM, INK),
    (T_COL0 + 0.4, "TODO O AR ACIMA DE 1 M² DE CHÃO…", CREAM, INK),
    (25.4, "SOBE, SOBE, SOBE…", CREAM, INK),
    (T_COL1, "CERCA DE 10 TONELADAS!", RED, CREAM),
    (T_DN0 + 0.4, "CERCA DE 10 T EM CIMA DE VOCÊ?", CREAM, INK),
    (T_PRESS + 1.1, "POR QUE ISSO NÃO TE ESMAGA?", RED, CREAM),
    (T_IN, "O AR EMPURRA DE TODOS OS LADOS", GOLD, INK),
    (T_OUT, "E SEU CORPO EMPURRA DE VOLTA", TEAL, CREAM),
    (T_OK, "TUDO SE EQUILIBRA: NEM DÁ PRA SENTIR", TEAL, CREAM),
]
# (from, to, point, label, fill, ink, dy, size)
TAGS = [(-1.0, T_C1 - 0.6, "you", "VOCÊ", TEAL, CREAM, -30, 40),
        (T_C1 + 0.1, 10.8, "c1", "1 M³ = 1,2 KG", GOLD, INK, -30, 34),
        (T_FULL + 0.2, T_UP0, "dial", "48 KG", TEAL, CREAM, -26, 36),
        (19.4, T_UP0, "you", "VOCÊ", TEAL, CREAM, -30, 40),
        (T_COL0 - 0.3, T_DN0 + 0.3, "plateR", "1 M²", TEAL, CREAM, 0, 36),
        (T_DN0 + 0.7, T_PRESS, "head", "VOCÊ", TEAL, CREAM, -30, 42)]


def cues(L):
    rows = L["rows"]
    c = [(0.05, "boing.wav", 0.4), (0.15, "sparkle.wav", 0.45), (1.8, "squeak.wav", 0.35),
         (T_EMPTY, "puff.wav", 0.45), (T_EMPTY + 0.25, "puff.wav", 0.4), (T_EMPTY + 0.5, "puff.wav", 0.35),
         (T_MEAS, "zip-up.wav", 0.4), (T_MEAS + 0.5, "zip-up.wav", 0.4), (T_MEAS + 1.0, "zip-up.wav", 0.4),
         (T_VOL, "ding.wav", 0.5), (T_C1 - 0.5, "slide-down.wav", 0.35), (T_FULL, "ding.wav", 0.7),
         (T_FULL + 0.1, "sparkle.wav", 0.5), (19.3, "boing.wav", 0.4), (T_UP0, "zip-up.wav", 0.45),
         (T_COL0 - 0.6, "power-up.wav", 0.4), (T_COL1, "ding.wav", 0.7), (T_PRESS, "slide-down.wav", 0.55),
         (T_PRESS + 0.35, "squeak.wav", 0.4), (T_LIFT, "zip-up.wav", 0.4), (T_IN, "puff.wav", 0.45),
         (T_OUT, "power-up.wav", 0.55), (T_OK, "sparkle.wav", 0.55), (T_OK + 0.2, "boing.wav", 0.45),
         (T_CARD, "sparkle.wav", 0.5)]
    for a, b in zip(rows, rows[1:]):     # one soft puff for each cube of air that lands, one tick per cube of the column
        if b["n"] > a["n"]:
            c.append((b["t"] - 0.25, "puff.wav", 0.32 if b["n"] <= 3 else 0.16))
    return sorted(c)


def measure(d, a, b, text, alpha, side=1):
    """A measuring line between two projected points, with end ticks and a label on it."""
    x0, y0, x1, y1 = a[0] * W, a[1] * H, b[0] * W, b[1] * H
    dx, dy = x1 - x0, y1 - y0
    n = max((dx * dx + dy * dy) ** 0.5, 1.0)
    px, py = -dy / n * 22, dx / n * 22
    for w, col in ((14, (38, 22, 12, alpha)), (6, (255, 250, 240, alpha))):
        d.line((x0, y0, x1, y1), fill=col, width=w)
        for x, y in ((x0, y0), (x1, y1)):
            d.line((x - px, y - py, x + px, y + py), fill=col, width=w)
    hud.chip(d, (x0 + x1) / 2, (y0 + y1) / 2, text, 40, TEAL, CREAM, alpha, pad=(16, 9))


def fade(t, t0, t1, k=0.22):
    return int(255 * hud.ease((t - t0) / k) * hud.ease((t1 - t) / k)) if t0 < t < t1 else 0


def draw(d, t, row, L):
    for y in range(0, 300):                               # a soft dark band keeps the title calm
        a = int(110 * min(1.0, (300 - y) / 150.0))
        d.line((0, y, W, y), fill=(30, 18, 10, a))
    hud.title(d, ("QUANTO PESA O AR", "DO SEU QUARTO?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(GOLD, "1 M³ DE AR: CERCA DE 1,2 KG", "no nível do mar"),
                                (TEAL, "SEU QUARTO: CERCA DE 48 KG", "4 × 4 m, teto de 2,5 m = 40 m³ de ar"),
                                (RED, "CERCA DE 10 T DE AR POR M²", "o ar empurra de todos os lados: a gente nem sente")],
                 NEXT, y0=1270)
        return
    for (t0, t1, text, fill) in ((T_MEAS, T_C1 - 0.4, "4 M", 0), (T_MEAS + 0.5, T_C1 - 0.4, "4 M", 1),
                                 (T_MEAS + 1.0, T_C1 - 0.4, "2,5 M", 2)):
        a = fade(t, t0, t1)
        if a:
            ends = (("fl", "fr"), ("fl", "bl"), ("br", "brt"))[fill]
            measure(d, p[ends[0]], p[ends[1]], text, a)
    for (t0, t1, key, label, fill, ink, dy, size) in TAGS:
        a = fade(t, t0, t1)
        if a and p[key][1] > 0.215:
            hud.tag(d, p[key], label, size, fill, ink, dy=dy, a=a)

    # the counter
    fill, ink, sub = CREAM, INK, None
    n = row["n"]
    if t < T_C1 - 0.3:
        main = "AR NO QUARTO: ? KG"
        sub = "40 M³ DE AR" if t >= T_VOL else "CHUTA: 0,5 KG? 5 KG? 50 KG?"
    elif t < T_FULL:
        m3 = sum(1.0 if k < 32 else 0.5 for k in range(n))
        main = f"AR NO QUARTO: {hud.num(1.2 * m3, 1)} KG"
        sub = f"{hud.num(m3, 1 if m3 % 1 else 0)} DE 40 M³"
    elif t < T_COL0:
        main, fill, ink = "AR NO QUARTO: CERCA DE 48 KG", TEAL, CREAM
        sub = "40 M³ × 1,2 KG = 48 KG"
    elif t < T_COL1:
        main = f"AR ACIMA DE 1 M²: {hud.num(row['col'])} KG"
        sub = "DAQUI ATÉ O TOPO DA ATMOSFERA"
    else:
        main, fill, ink = "AR ACIMA DE 1 M²: CERCA DE 10 T", RED, CREAM
        sub = "O PESO DE CERCA DE 200 QUARTOS DE AR" if t < T_IN else "EMPURRANDO DE TODOS OS LADOS"
    hud.counter(d, main, fill=fill, ink=ink)
    if sub:
        hud.outlined(d, W // 2, 1752, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, cues, END)
