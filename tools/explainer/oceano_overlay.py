"""Captions, counters and sound for oceano.py.   python tools/explainer/oceano_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

END, T_LAMP, T_LAND, T_PULL, T_MORPH, T_EV, T_CARD = 46.0, 12.6, 31.2, 32.6, 34.7, 36.5, 41.0   # as in oceano.py
NAVY = (22, 38, 84)
CAPS = [
    (0.2, "VOCÊ AFUNDA. ATÉ ONDE DÁ PRA IR?", CREAM, INK),
    (2.7, "40 M: LIMITE DO MERGULHO RECREATIVO", TEAL, CREAM),
    (4.9, "E VOCÊ CONTINUA DESCENDO…", CREAM, INK),
    (6.7, "332 M: RECORDE DE MERGULHO COM CILINDRO", GOLD, INK),
    (9.0, "A LUZ VAI SUMINDO…", CREAM, INK),
    (11.0, "1.000 M: A LUZ DO SOL NÃO CHEGA MAIS", NAVY, CREAM),
    (13.4, "DAQUI PRA BAIXO: ESCURIDÃO TOTAL", NAVY, CREAM),
    (16.1, "2.992 M: MERGULHO RECORDE DE UMA BALEIA", TEAL, CREAM),
    (19.0, "3.700 M: PROFUNDIDADE MÉDIA DO OCEANO", CREAM, INK),
    (21.0, "3.800 M: O TITANIC ESTÁ AQUI", GOLD, INK),
    (23.2, "E AINDA FALTA MUITO…", CREAM, INK),
    (25.8, "FOSSA DAS MARIANAS", NAVY, CREAM),
    (28.4, "QUASE LÁ…", CREAM, INK),
    (T_LAND, "10.935 M: O PONTO MAIS FUNDO DO MAR", TEAL, CREAM),
    (T_LAND + 1.7, "PRESSÃO: 1.100 VEZES A DA SUPERFÍCIE", RED, CREAM),
    (T_MORPH - 0.2, "AGORA NA ESCALA DE VERDADE", CREAM, INK),
    (T_EV, "E SE O EVEREST ESTIVESSE AQUI?", CREAM, INK),
    (T_EV + 1.6, "O EVEREST CABE AQUI.", TEAL, CREAM),
    (T_EV + 2.9, "E SOBRAM 2 KM DE ÁGUA.", TEAL, CREAM),
]
CUES = [(0.15, "slide-down.wav", 0.55), (2.7, "ding.wav", 0.5), (6.7, "ding.wav", 0.5), (9.0, "squeak.wav", 0.3),
        (11.0, "puff.wav", 0.5), (T_LAMP, "zip-up.wav", 0.5), (16.1, "squeak.wav", 0.45), (19.0, "puff.wav", 0.35),
        (21.0, "ding.wav", 0.5), (22.8, "slide-down.wav", 0.6), (T_LAND + 1.7, "squeak.wav", 0.4), (T_LAND, "boing.wav", 0.5),
        (T_LAND + 0.05, "ding.wav", 0.6), (T_MORPH, "zip-up.wav", 0.5), (T_EV, "power-up.wav", 0.6),
        (T_EV + 1.6, "ding.wav", 0.6), (T_EV + 2.9, "sparkle.wav", 0.55), (T_CARD, "sparkle.wav", 0.5)]
# landmark tags: (point, text, depth in stretched units, fill, ink)
TAGS = [("diver", "MERGULHADOR", 2.6, CREAM, INK), ("rec", "RECORDE · 2014", 4.4, GOLD, INK),
        ("whale", "BALEIA-BICUDA", 8.0, CREAM, INK), ("wreck", "TITANIC", 9.4, GOLD, INK)]


def sig2(x):
    """Round to two significant figures (integers below 10)."""
    if x < 10:
        return int(round(x))
    p = 10 ** (len(str(int(x))) - 2)
    return int(round(x / p) * p)


def bracket(d, a, b, text, alpha):
    """A vertical measure between two projected points with a label beside it."""
    x, y0, y1 = a[0] * hud.W, a[1] * hud.H, b[1] * hud.H
    for w, col in ((14, (38, 22, 12, alpha)), (6, (255, 250, 240, alpha))):
        d.line((x, y0, x, y1), fill=col, width=w)
        for y in (y0, y1):
            d.line((x - 26, y, x + 26, y), fill=col, width=w)
    hud.chip(d, x + 118, (y0 + y1) / 2, text, 44, TEAL, CREAM, alpha, pad=(18, 10))


def draw(d, t, row, L):
    hud.title(d, ("QUÃO FUNDO", "É O OCEANO?"), size=76, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t < T_MORPH:
        for name, text, s, fill, ink in TAGS:
            near = 1 - abs(row["s"] + 0.3 - s) / 1.15
            if near > 0 and 0.27 < p[name][1] < 0.76:
                hud.tag(d, p[name], text, 34, fill, ink, a=int(255 * hud.ease(near * 4)))
    if t < 1.6 or T_PULL + 1.6 < t < T_CARD:
        if 0.26 < p["you"][1]:
            hud.tag(d, p["you"], "VOCÊ", 40 if t < 2 else 32)
    if T_EV + 1.6 <= t < T_CARD:
        hud.tag(d, p["ev"], "EVEREST: 8.849 M", 36, CREAM, INK, dy=0, a=int(255 * hud.ease((t - T_EV - 1.6) / 0.25)))
    if T_EV + 2.9 <= t < T_CARD:
        bracket(d, p["surf"], p["peak"], "2 KM", int(255 * hud.ease((t - T_EV - 2.9) / 0.25)))
    if t < T_CARD:
        depth = int(round(row["depth"]))
        dark = depth >= 1000
        hud.counter(d, f"PROFUNDIDADE  {hud.num(depth)} M", fill=NAVY if dark else CREAM, ink=CREAM if dark else INK)
        hud.outlined(d, hud.W // 2, 1736, f"PRESSÃO: {hud.num(sig2(1 + depth / 10))}× A DA SUPERFÍCIE", 40, (255, 240, 220))
    else:
        hud.card(d, t, T_CARD, [(NAVY, "1.000 M", "acaba a luz do sol: escuridão total"),
                                (GOLD, "3.800 M", "onde está o Titanic (a média do mar é 3.700 m)"),
                                (TEAL, "10.935 M", "o ponto mais fundo: o Everest cabe e sobram 2 km")],
                 "PRÓXIMO: O QUE FAZER NUM ELEVADOR EM QUEDA?", y0=1240)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
