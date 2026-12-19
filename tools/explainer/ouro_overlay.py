"""Captions, counters and sound for ouro.py.   python tools/explainer/ouro_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

END, T_REW0, T_REW1, T_BLD, T_FULL, T_IN0, T_CARD = 45.5, 1.8, 3.7, 23.3, 31.0, 38.4, 40.5   # keep in step with ouro.py
CAPS = [
    (0.2, "DE ONDE SAIU ESSA PAREDE DE OURO?", CREAM, INK),
    (T_REW0, "PERA. VOLTA A FITA…", GOLD, INK),
    (3.8, "COMEÇA COM UMA BARRA: 12,4 KG", CREAM, INK),
    (5.3, "JUNTA ANEL, MOEDA, BARRA… TUDO", CREAM, INK),
    (8.0, "1 TONELADA: UM CUBO DE SÓ 37 CM", TEAL, CREAM),
    (9.9, "OURO: 19,3 VEZES MAIS DENSO QUE A ÁGUA", CREAM, INK),
    (14.0, "1.000 TONELADAS: 3,7 M DE LADO", TEAL, CREAM),
    (15.9, "E A HUMANIDADE NÃO PAROU DE CAVAR", CREAM, INK),
    (22.4, "ATÉ 1950: SÓ 1/3 DE TODO O OURO", GOLD, INK),
    (25.1, "DE 1950 PRA CÁ: O DOBRO DISSO", CREAM, INK),
    (28.2, "QUASE DA ALTURA DO PRÉDIO…", CREAM, INK),
    (T_FULL, "TODO O OURO DA HISTÓRIA: 216.000 T", TEAL, CREAM),
    (33.0, "ENCHERIA SÓ 4 OU 5 PISCINAS OLÍMPICAS", CREAM, INK),
    (35.0, "TUDO ISSO CABE NUM CUBO DE 22 METROS", TEAL, CREAM),
    (37.4, "DA ALTURA DE UM PRÉDIO DE 7 ANDARES", GOLD, INK),
]
CUES = [(0.2, "sparkle.wav", 0.5), (T_REW0, "boing.wav", 0.4), (T_REW0 + 0.1, "slide-down.wav", 0.6),
        (3.8, "ding.wav", 0.45), (5.3, "zip-up.wav", 0.4), (6.2, "puff.wav", 0.3), (7.1, "puff.wav", 0.3),
        (8.0, "ding.wav", 0.55), (9.9, "zip-up.wav", 0.45), (11.4, "puff.wav", 0.3), (12.7, "puff.wav", 0.3),
        (14.0, "ding.wav", 0.55), (15.9, "zip-up.wav", 0.45), (17.6, "puff.wav", 0.3), (19.2, "puff.wav", 0.3),
        (20.7, "squeak.wav", 0.35), (22.4, "ding.wav", 0.55), (T_BLD, "boing.wav", 0.5), (25.1, "zip-up.wav", 0.45),
        (27.0, "puff.wav", 0.3), (29.0, "puff.wav", 0.3), (T_FULL, "power-up.wav", 0.6), (T_FULL + 0.1, "sparkle.wav", 0.5),
        (33.0, "squeak.wav", 0.35), (35.0, "ding.wav", 0.7), (37.4, "ding.wav", 0.5), (T_IN0, "slide-down.wav", 0.35),
        (T_CARD, "sparkle.wav", 0.5)]
# (from, to, point, label, colour, ink)
TAGS = [(0.3, T_REW0, "you", "VOCÊ", TEAL, CREAM), (3.9, 7.4, "you", "VOCÊ", TEAL, CREAM),
        (3.9, 5.6, "bar", "1 BARRA", GOLD, INK),
        (8.1, 9.8, "cube", "37 CM", GOLD, INK), (14.1, 15.8, "cube", "3,7 M", GOLD, INK),
        (22.5, 25.0, "cube", "15,5 M", GOLD, INK),
        (T_BLD + 0.4, 28.0, "bld", "PRÉDIO DE 7 ANDARES", CREAM, INK), (T_BLD + 0.4, 26.5, "you", "VOCÊ", TEAL, CREAM),
        (T_FULL + 0.2, T_IN0, "cube", "22 M", GOLD, INK), (35.2, T_IN0, "bld", "7 ANDARES", CREAM, INK),
        (35.2, T_IN0 + 0.4, "you", "VOCÊ", TEAL, CREAM), (T_IN0 + 1.6, T_CARD, "you", "VOCÊ", TEAL, CREAM)]


def weight(mass):
    """Tonnes as a person would read them; the keys land on exact values."""
    if mass < 0.0995:
        return f"{hud.num(mass * 1000, 1)} KG"
    if mass < 0.9995:
        return f"{hud.num(round(mass * 1000, -1))} KG"
    if mass < 100:
        n = int(round(mass))
        return f"{n} TONELADA{'S' if n > 1 else ''}"
    step = 10 if mass < 10000 else 100 if mass < 100000 else 1000
    return f"{hud.num(int(round(mass / step)) * step)} TONELADAS"


def side(m):
    if m < 0.995:
        return f"{int(round(m * 100))} CM"
    if m < 20:
        return f"{hud.num(m, 1)} M"
    return f"{hud.num(m, 0)} M"


def draw(d, t, row, L):
    hud.title(d, ("QUANTO OURO", "EXISTE NO MUNDO?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    for (t0, t1, key, label, fill, ink) in TAGS:
        if t0 <= t < t1 and 0.235 < p[key][1] < 0.80:
            a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
            hud.tag(d, p[key], label, 34, fill, ink, dy=-60 if key == "bar" else -36, a=a)
    if t < T_CARD:
        if t < T_REW0:
            hud.counter(d, "??? TONELADAS", fill=GOLD)
            sub = "QUANTO OURO TEM AQUI?"
        else:
            done = t >= T_FULL
            hud.counter(d, weight(row["mass"]), fill=TEAL if done else CREAM, ink=CREAM if done else INK)
            sub = "UMA BARRA DE OURO" if row["mass"] < 0.0125 else f"LADO DO CUBO: {side(row['side'])}"
        hud.outlined(d, hud.W // 2, 1736, sub, 40, (255, 240, 220))
    else:
        hud.card(d, t, T_CARD, [(TEAL, "216.000 TONELADAS", "todo o ouro já minerado na história (estimativa)"),
                                (GOLD, "UM CUBO DE 22 METROS", "da altura de um prédio de 7 andares"),
                                (RED, "2/3 DEPOIS DE 1950", "e tudo caberia em 4 ou 5 piscinas olímpicas")],
                 "PRÓXIMO: QUANTO PESA UMA NUVEM?", y0=1240)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
