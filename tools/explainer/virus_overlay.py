"""Captions, counters and sound for virus.py.   python tools/explainer/virus_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

END, T_BACK, T_REAL = 46.0, 1.7, 3.4                                            # keep in step with virus.py
T_YOU, T_PULL, T_GROW, T_TALL, T_EV, T_CARD = 30.3, 32.8, 33.4, 36.4, 37.0, 41.0
T_HAIR, T_CELL, T_BACT, T_VIRUS = 8.2, 13.0, 18.6, 25.4                         # arrival at each stop
CAPS = [
    (0.0, "E SE UM VÍRUS FOSSE DO SEU TAMANHO?", CREAM, INK),
    (T_BACK, "VOLTANDO AO TAMANHO REAL…", GOLD, INK),
    (T_REAL, "GRÃO DE AREIA: CERCA DE 0,5 MM", CREAM, INK),
    (5.7, "AGORA CHEGA MAIS PERTO…", CREAM, INK),
    (T_HAIR, "FIO DE CABELO: 0,07 MM DE ESPESSURA", CREAM, INK),
    (10.7, "MAIS PERTO…", CREAM, INK),
    (T_CELL, "UMA CÉLULA DO SEU CORPO: 0,02 MM", CREAM, INK),
    (15.7, "MENOR AINDA…", CREAM, INK),
    (T_BACT, "UMA BACTÉRIA: CERCA DE 0,002 MM", CREAM, INK),
    (20.1, "E O VÍRUS? É AQUELE PONTINHO ALI", TEAL, CREAM),
    (22.2, "CONTINUA…", CREAM, INK),
    (T_VIRUS, "VÍRUS: 0,0001 MM (100 NANÔMETROS)", TEAL, CREAM),
    (27.3, "20 VEZES MENOR QUE UMA BACTÉRIA", CREAM, INK),
    (28.8, "5.000 VEZES MENOR QUE O GRÃO DE AREIA", TEAL, CREAM),
    (T_YOU, "E SE ELE FOSSE DO SEU TAMANHO?", CREAM, INK),
    (T_PULL + 0.3, "AÍ O GRÃO DE AREIA TERIA…", CREAM, INK),
    (T_TALL, "…8.500 METROS DE ALTURA!", TEAL, CREAM),
    (T_EV + 1.4, "QUASE A ALTURA DO EVEREST", GOLD, INK),
]
CUES = [(0.15, "sparkle.wav", 0.5), (0.5, "boing.wav", 0.45), (T_BACK, "slide-down.wav", 0.55), (T_REAL, "ding.wav", 0.5),
        (5.7, "zip-up.wav", 0.45), (T_HAIR, "ding.wav", 0.55), (10.7, "zip-up.wav", 0.45), (T_CELL, "ding.wav", 0.55),
        (15.7, "zip-up.wav", 0.5), (T_BACT, "ding.wav", 0.55), (20.1, "squeak.wav", 0.4), (21.5, "zip-up.wav", 0.55),
        (T_VIRUS, "power-up.wav", 0.6), (27.3, "puff.wav", 0.4), (28.8, "ding.wav", 0.55), (T_YOU, "boing.wav", 0.5),
        (T_PULL, "slide-down.wav", 0.45), (T_GROW + 0.2, "zip-up.wav", 0.5), (T_TALL, "ding.wav", 0.7),
        (T_TALL + 0.1, "sparkle.wav", 0.5), (T_EV, "power-up.wav", 0.55), (T_EV + 1.4, "ding.wav", 0.6),
        (T_CARD, "sparkle.wav", 0.5)]
# (from, to, point, label, colour, ink): name tags that ride on the models
TAGS = [(-1, T_BACK + 0.5, "you", "VOCÊ", TEAL, CREAM), (-1, T_BACK + 0.4, "virus", "VÍRUS", TEAL, CREAM),
        (-1, T_BACK + 0.9, "grain", "GRÃO DE AREIA", CREAM, INK),
        (T_REAL, 6.6, "grain", "GRÃO DE AREIA", CREAM, INK),
        (T_HAIR - 0.9, 11.4, "hair", "FIO DE CABELO", CREAM, INK),
        (T_CELL - 1.4, 16.6, "cell", "CÉLULA HUMANA", CREAM, INK),
        (T_BACT - 1.6, 22.6, "bact", "BACTÉRIA", CREAM, INK),
        (20.1, T_PULL, "virus", "VÍRUS", TEAL, CREAM),
        (T_YOU + 0.4, T_PULL, "you", "VOCÊ", TEAL, CREAM),
        (T_PULL + 2.3, T_CARD, "you", "VOCÊ: 1,7 M", TEAL, CREAM), (T_PULL + 2.3, T_CARD, "virus", "VÍRUS: 1,7 M", TEAL, CREAM),
        (T_EV + 1.4, T_CARD, "everest", "EVEREST: 8.849 M", GOLD, INK)]
# what the size line says at each stop
SIZES = [(T_REAL, "GRÃO DE AREIA: CERCA DE 0,5 MM"), (T_HAIR - 0.5, "FIO DE CABELO: CERCA DE 0,07 MM"),
         (T_CELL - 0.5, "CÉLULA HUMANA: CERCA DE 0,02 MM"), (T_BACT - 0.5, "BACTÉRIA: CERCA DE 0,002 MM"),
         (T_VIRUS - 0.5, "VÍRUS: CERCA DE 0,0001 MM")]


def zoom_text(z):
    if z < 1.5:
        return "ZOOM: 1 VEZ"
    if z < 100:
        n = int(round(z))
    elif z < 1000:
        n = int(round(z / 10.0)) * 10
    else:
        n = int(round(z / 100.0)) * 100
    return f"ZOOM: {hud.num(n)} VEZES"


def length(mm):
    """A length in the unit a person would use, Brazilian format."""
    if mm >= 1000:
        return f"{hud.num(mm / 1000, 1)} M"
    if mm >= 10:
        return f"{hud.num(mm / 10, 0)} CM"
    for dec in range(0, 5):
        if mm >= 10 ** -dec:
            return f"{hud.num(mm, dec)} MM"
    return "0,0001 MM"


def draw(d, t, row, L):
    hud.title(d, ("QUÃO PEQUENO", "É UM VÍRUS?"), size=76, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    for (t0, t1, key, label, fill, ink) in TAGS:
        if t0 <= t < t1 and p[key][1] > 0.225:
            a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
            hud.tag(d, p[key], label, 34, fill, ink, dy=-36, a=a)
    if T_TALL <= t < T_CARD and p["grain"][1] > 0.225:
        hud.tag(d, p["grain"], "GRÃO DE AREIA: 8.500 M", 34, TEAL, CREAM, dy=-36, a=int(255 * hud.ease((t - T_TALL) / 0.2)))
    if t < T_BACK + 1.0 or T_PULL + 2.3 < t < T_CARD:
        a = int(210 * (hud.ease((T_BACK + 1.0 - t) / 0.3) if t < 5 else hud.ease((t - T_PULL - 2.3) / 0.3)))
        hud.outlined(d, hud.W // 2, 1548, "VOCÊ E O VÍRUS AMPLIADOS", 28, (255, 240, 220), a=a)
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(GOLD, "GRÃO DE AREIA: 0,5 MM", "um fio de cabelo é 7 vezes mais fino"),
                                (RED, "BACTÉRIA: 0,002 MM", "250 vezes menor que o grão de areia"),
                                (TEAL, "VÍRUS: 0,0001 MM", "com 1,7 m, o grão de areia seria um Everest")],
                 "PRÓXIMO: E SE TODO MUNDO PULASSE AO MESMO TEMPO?", y0=1240)
    elif t < T_REAL:                                   # hook: the virus's size runs back down to the real one
        mm = 10 ** (math.log10(1700.0) + (math.log10(1e-4) - math.log10(1700.0)) * row["kh"])
        hud.counter(d, f"VÍRUS: {length(mm)}", fill=TEAL, ink=CREAM)
        hud.outlined(d, hud.W // 2, 1736, "TAMANHO REAL: 0,0001 MM", 40, (255, 240, 220))
    elif t < T_PULL + 0.6:
        done = row["zoom"] >= 4990
        hud.counter(d, zoom_text(row["zoom"]), fill=TEAL if done else CREAM, ink=CREAM if done else INK)
        sub = [s for (t0, s) in SIZES if t >= t0][-1]
        hud.outlined(d, hud.W // 2, 1736, sub, 40, (255, 240, 220))
    else:
        m = int(round(row["gm"] / 100.0)) * 100
        done = t >= T_TALL
        hud.counter(d, f"GRÃO DE AREIA: {hud.num(m)} M", fill=TEAL if done else CREAM, ink=CREAM if done else INK)
        hud.outlined(d, hud.W // 2, 1736, "SE O VÍRUS TIVESSE 1,7 M", 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
