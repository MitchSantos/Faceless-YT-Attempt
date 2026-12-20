"""Captions, counters and sound for arcoiris.py.   python tools/explainer/arcoiris_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: each raindrop bends and reflects sunlight back toward you at about 42° from the point directly opposite the
Sun (your shadow's head); all the drops at that angle form a circle around that point; the ground hides the lower
part, so we see an arc; from a plane you can see the whole circle; each person sees their own rainbow, from their
own drops; the Sun must be behind you.
Counters come from labels.json: "ang" is the angle at VOCÊ's eye between the axis (towards the shadow's head) and the
gold look line, measured in the scene; "sweep" is how far the line has gone around the axis; "pring" is how much of
the plane's ring is built.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# keep in step with arcoiris.py
END = 45.0
T_L0, T_L1 = 0.5, 3.4
T_SUN0, T_SUN1, T_DOWN0, T_DOWN1 = 4.6, 6.0, 7.6, 8.8
T_DROP0, T_DROP1, T_RAYIN, T_RAYOUT = 11.0, 12.4, 12.8, 14.6
T_SIDE0, T_SIDE1, T_SW0, T_SW1 = 18.2, 19.8, 19.6, 28.6
T_CUT0, T_CUT1, T_FALL0, T_FALL1, T_UP0, T_UP1 = 24.2, 25.4, 25.4, 26.3, 29.6, 30.5
T_PL0, T_PL1, T_PR0, T_PR1, T_PX0, T_PX1 = 30.2, 31.6, 32.0, 33.8, 35.4, 36.2
T_FR0, T_FR1, T_CHEER, T_CARD = 36.2, 37.6, 38.4, 40.0
BOW = (196, 60, 40)
SKY = (52, 98, 170)
NEXT = "PRÓXIMO: QUANTO DNA CABE NUMA CÉLULA?"

CAPS = [
    (-1.0, "TEM UM NÚMERO ESCONDIDO AQUI", CREAM, INK),
    (T_L1, "42°. GUARDE ESSE NÚMERO", GOLD, INK),
    (T_SUN0 + 0.2, "O SOL TEM QUE ESTAR ATRÁS DE VOCÊ", GOLD, INK),
    (6.6, "SUA SOMBRA APONTA PRO ARCO-ÍRIS", CREAM, INK),
    (T_DOWN1, "A CABEÇA DA SOMBRA: OPOSTO AO SOL", CREAM, INK),
    (T_DROP0, "AGORA, UMA GOTA DE CHUVA", SKY, CREAM),
    (T_RAYIN, "ELA DESVIA E REFLETE A LUZ DO SOL…", CREAM, INK),
    (T_RAYOUT, "…E DEVOLVE PRA VOCÊ A CERCA DE 42°", GOLD, INK),
    (16.6, "42° A PARTIR DO PONTO OPOSTO AO SOL", CREAM, INK),
    (T_SIDE0, "E TODAS AS GOTAS A 42°?", CREAM, INK),
    (20.6, "JUNTAS, ELAS FORMAM UM CÍRCULO", GOLD, INK),
    (22.4, "EM VOLTA DO PONTO OPOSTO AO SOL", CREAM, INK),
    (24.0, "MAS O CHÃO ESCONDE A PARTE DE BAIXO", CREAM, INK),
    (T_FALL1, "SEM O CHÃO: UM CÍRCULO INTEIRO!", GOLD, INK),
    (28.2, "DO CHÃO, SÓ SOBRA UM ARCO", CREAM, INK),
    (T_PL0 + 0.2, "E LÁ DE CIMA, DE UM AVIÃO?", SKY, CREAM),
    (T_PR1, "DÁ PRA VER O CÍRCULO TODO!", GOLD, INK),
    (T_FR0, "SEU AMIGO VÊ OUTRO, COM OUTRAS GOTAS", CREAM, INK),
    (T_CHEER, "CADA UM VÊ O SEU ARCO-ÍRIS!", TEAL, CREAM),
]
CUES = [(0.05, "sparkle.wav", 0.5), (T_L0, "zip-up.wav", 0.4), (T_L1, "ding.wav", 0.6), (T_SUN0, "slide-down.wav", 0.35),
        (T_SUN0 + 0.3, "power-up.wav", 0.35), (6.6, "squeak.wav", 0.3), (T_DOWN0, "slide-down.wav", 0.3),
        (T_DOWN1, "boing.wav", 0.4), (T_DROP0, "zip-up.wav", 0.35), (T_DROP1 - 0.3, "boing.wav", 0.4),
        (T_RAYIN, "zip-up.wav", 0.4), (T_RAYOUT, "sparkle.wav", 0.5), (T_RAYOUT + 1.0, "ding.wav", 0.5),
        (16.6, "squeak.wav", 0.3), (T_SIDE0, "slide-down.wav", 0.35), (T_SW0 + 0.2, "zip-up.wav", 0.4),
        (20.6, "sparkle.wav", 0.45), (22.4, "squeak.wav", 0.3), (24.0, "boing.wav", 0.35),
        (T_FALL0 + 0.2, "slide-down.wav", 0.45), (T_FALL1, "puff.wav", 0.7), (T_FALL1 + 0.1, "ding.wav", 0.5),
        (T_SW1, "sparkle.wav", 0.55), (28.2, "squeak.wav", 0.3), (T_UP0, "zip-up.wav", 0.4), (T_UP1, "puff.wav", 0.5),
        (T_PL0, "slide-down.wav", 0.3), (T_PL0 + 0.6, "zip-up.wav", 0.35), (T_PR0, "zip-up.wav", 0.45),
        (T_PR1, "ding.wav", 0.6), (T_PR1 + 0.05, "sparkle.wav", 0.45), (T_PX0, "puff.wav", 0.4),
        (T_FR0, "boing.wav", 0.45), (T_FR0 + 0.4, "zip-up.wav", 0.4), (T_FR1, "ding.wav", 0.45),
        (T_CHEER, "power-up.wav", 0.5), (T_CHEER + 0.1, "boing.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)]
CUES.sort()
# (from, to, point, label, fill, ink, dy)
TAGS = [(-1.0, T_L1 + 0.6, "you", "VOCÊ", TEAL, CREAM, -30),
        (T_SUN1 - 0.6, T_DROP0, "sun", "SOL", GOLD, INK, -20),
        (6.8, T_DROP0, "shadow", "CABEÇA DA SOMBRA", CREAM, INK, 34),
        (T_DROP1, T_SIDE0 - 0.3, "drop", "GOTA", SKY, CREAM, -56),
        (T_DROP1, T_SIDE0 - 0.3, "you", "VOCÊ", TEAL, CREAM, -30),
        (T_SIDE1, 23.6, "you", "VOCÊ", TEAL, CREAM, -30),
        (T_FALL1 + 0.2, T_UP0 - 0.3, "centre", "CENTRO", CREAM, INK, 40),
        (T_PL1, T_PX0, "plane", "AVIÃO", CREAM, INK, -24),
        (T_FR1 + 0.6, T_CARD, "yring", "O SEU", TEAL, CREAM, 0),
        (T_FR1 + 0.6, T_CARD, "fring", "O DELE", CREAM, INK, 0),
        (T_FR0 + 0.2, T_FR1 + 0.6, "friend", "AMIGO", CREAM, INK, -30),
        (T_FR0 + 0.2, T_FR1 + 0.6, "you", "VOCÊ", TEAL, CREAM, -30)]


def fade(t, t0, t1, d=0.2):
    return int(255 * max(0.0, min(1.0, hud.ease((t - t0) / d) * hud.ease((t1 - t) / d))))


def draw(d, t, row, L):
    for y in range(0, 300):                              # a soft band keeps the title calm over the cloud
        a = int(90 * min(1.0, (300 - y) / 150.0))
        d.line((0, y, W, y), fill=(20, 16, 18, a))
    hud.title(d, ("POR QUE O ARCO-ÍRIS", "É CURVO?"), size=80, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(GOLD, "GOTAS A 42° DA SUA SOMBRA", "devolvem a luz do Sol, que está atrás de você"),
                                (BOW, "JUNTAS, FORMAM UM CÍRCULO", "o chão esconde a parte de baixo: sobra o arco"),
                                (TEAL, "CADA UM VÊ O SEU", "de um avião, dá pra ver o círculo inteiro")],
                 NEXT, y0=1240)
        return
    for (t0, t1, key, label, fill, ink, dy) in TAGS:
        q = p.get(key)
        if q and t0 <= t < t1 and 0.24 < q[1] < 0.8:
            hud.tag(d, q, label, 34, fill, ink, dy=dy, a=fade(t, t0, t1))
    if T_DROP1 < t < T_SW1:
        hud.outlined(d, W // 2, 1812, "TAMANHOS FORA DE ESCALA", 28, (255, 240, 220), a=210)
    sub = None
    if t < T_SIDE0:
        a = row["ang"]
        hud.counter(d, f"ÂNGULO: {round(a)}°", fill=GOLD if a > 41.5 else CREAM)
        sub = "DA SUA SOMBRA ATÉ O ARCO" if t >= T_DOWN0 else "MEDIDO NO SEU OLHO"
    elif t < T_PL0 + 0.3:
        s = row["sweep"]
        done = s >= 359.5
        hud.counter(d, f"VOLTA: {round(s)}°" + (" · CÍRCULO!" if done else ""), fill=GOLD if done else CREAM)
        sub = "SEMPRE A 42° DA SOMBRA"
    elif t < T_FR0:
        s = row["pring"]
        done = s >= 359.5
        hud.counter(d, f"VOLTA DO AVIÃO: {round(s)}°", fill=GOLD if done else CREAM)
        sub = "LÁ DE CIMA, O CHÃO NÃO ESCONDE"
    else:
        n = 2 if t >= T_FR0 + 0.4 else 1
        hud.counter(d, f"PESSOAS: {n} · ARCO-ÍRIS: {n}", fill=TEAL if n == 2 else CREAM, ink=CREAM if n == 2 else INK)
        sub = "CADA UM COM AS SUAS GOTAS"
    if sub:
        hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
