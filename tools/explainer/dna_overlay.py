"""Captions, counters and sound for dna.py.   python tools/explainer/dna_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: each cell holds about 2 m of DNA, packed into a nucleus about 6 micrômetros (0,006 mm) wide; at tennis-ball
scale that is like packing about 20 km of thread into a tennis ball; you have trillions of cells.
The first counter is the length of thread hanging below the 2 m pillar top (drawn to VOCÊ's scale, 1,7 m); the
second is the tennis-ball analogy, 0 -> 20 km as the spool empties into the ball.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

# keep in step with dna.py
END = 45.0
T_TB, T_TH0, T_SL0, T_SL1 = 27.0, 28.6, 29.4, 34.4
T_ANS, T_CELLS, T_CARD = 35.6, 37.8, 40.0
T_TWO = 21.6                               # the tip touches the desk: 2 m
NEXT = "PRÓXIMO: OS CONTINENTES ESTÃO SE MEXENDO?"

CAPS = [
    (-1.0, "TEM UM FIO SAINDO DESSA CÉLULA", CREAM, INK),
    (2.3, "QUANTO TEM AQUI DENTRO?", GOLD, INK),
    (4.4, "ESSE FIO É O DNA", TEAL, CREAM),
    (6.3, "FICA ENROLADO NO NÚCLEO", CREAM, INK),
    (8.4, "O NÚCLEO TEM CERCA DE 0,006 MM", CREAM, INK),
    (10.6, "VAMOS DESENROLAR TUDO…", GOLD, INK),
    (13.6, "JÁ PASSOU DE 1 METRO…", CREAM, INK),
    (16.6, "E AINDA TEM MAIS…", CREAM, INK),
    (T_TWO, "CERCA DE 2 METROS!", TEAL, CREAM),
    (23.4, "MAIS COMPRIDO QUE A SUA ALTURA", CREAM, INK),
    (25.2, "E CABE NUM NÚCLEO DE 0,006 MM", GOLD, INK),
    (27.2, "SE O NÚCLEO FOSSE UMA BOLA DE TÊNIS…", CREAM, INK),
    (T_SL0, "…SEU DNA TERIA CERCA DE 20 KM", TEAL, CREAM),
    (32.4, "TUDO DOBRADINHO LÁ DENTRO", CREAM, INK),
    (T_ANS, "CERCA DE 2 M EM CADA CÉLULA", TEAL, CREAM),
    (T_CELLS, "E VOCÊ TEM TRILHÕES DE CÉLULAS", GOLD, INK),
]
# (from, to, point, label, fill, ink, dy)
TAGS = [(-1.0, 2.2, "you", "VOCÊ", TEAL, CREAM, -34), (-1.0, 4.2, "cell", "CÉLULA", CREAM, INK, -30),
        (4.6, 6.0, "dna", "DNA", TEAL, CREAM, 0),
        (6.5, 10.4, "yarnR", "NÚCLEO", CREAM, INK, 0),
        (11.0, T_TWO + 1.5, "m2", "2 M", CREAM, INK, 0), (11.0, T_TWO + 1.5, "m1", "1 M", CREAM, INK, 0),
        (11.0, 25.2, "you", "VOCÊ: 1,7 M", TEAL, CREAM, -34),
        (T_TB + 0.2, T_ANS, "ball", "BOLA DE TÊNIS = NÚCLEO", CREAM, INK, 34),
        (T_TH0, T_ANS, "spool", "20 KM DE FIO", TEAL, CREAM, -30),
        (T_ANS, T_CARD, "you", "VOCÊ", TEAL, CREAM, -34)]


def cues(L):
    c = [(0.05, "zip-up.wav", 0.45), (0.15, "boing.wav", 0.4), (0.3, "sparkle.wav", 0.4), (2.3, "squeak.wav", 0.4),
         (2.6, "slide-down.wav", 0.3), (4.4, "ding.wav", 0.45), (6.0, "zip-up.wav", 0.35), (6.3, "sparkle.wav", 0.35),
         (8.4, "ding.wav", 0.45), (10.0, "slide-down.wav", 0.35), (10.6, "zip-up.wav", 0.5), (13.6, "ding.wav", 0.45),
         (16.6, "squeak.wav", 0.35), (T_TWO, "power-up.wav", 0.6), (T_TWO + 0.05, "boing.wav", 0.4),
         (23.4, "ding.wav", 0.45), (25.2, "slide-down.wav", 0.35), (T_TB, "boing.wav", 0.5), (T_TB + 0.1, "sparkle.wav", 0.4),
         (T_TH0, "zip-up.wav", 0.45), (T_SL0, "zip-up.wav", 0.5), (31.0, "zip-up.wav", 0.4), (32.4, "squeak.wav", 0.35),
         (T_SL1, "ding.wav", 0.6), (35.0, "slide-down.wav", 0.3), (T_ANS, "power-up.wav", 0.6), (T_ANS + 0.1, "sparkle.wav", 0.5),
         (T_CARD, "sparkle.wav", 0.5)]
    for j in range(0, 30, 4):                              # the little cells popping in
        c.append((T_CELLS + j * 0.045, "boing.wav", 0.18))
    return sorted(c)


def draw(d, t, row, L):
    hud.title(d, ("QUANTO DNA CABE", "NUMA CÉLULA?"), size=72, y=125)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "CERCA DE 2 M EM CADA CÉLULA", "o DNA de uma célula só, esticado"),
                                (GOLD, "NÚCLEO: CERCA DE 0,006 MM", "6 micrômetros: é onde o DNA fica"),
                                (RED, "COMO 20 KM NUMA BOLA DE TÊNIS", "e você tem trilhões de células")],
                 NEXT, y0=1270)
        return
    for (t0, t1, key, label, fill, ink, dy) in TAGS:
        if t0 <= t < t1 and p[key][1] > 0.235:
            a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
            hud.tag(d, p[key], label, 34, fill, ink, dy=dy, a=a)
    m = row["m"]
    if 10.6 <= t < T_TWO:               # the length rides on the thread's tip
        a = int(255 * hud.ease((t - 10.6) / 0.2) * hud.ease((T_TWO - t) / 0.15))
        hud.tag(d, [p["tip"][0] + 0.075, p["tip"][1]], f"{hud.num(m, 2)} M", 32, TEAL, CREAM, dy=0, a=a)
    # the counter
    if t < 26.6:
        done = m >= 1.999
        txt = "DNA ESTICADO: CERCA DE 2 M" if done else f"DNA ESTICADO: {hud.num(m, 2)} M"
        hud.counter(d, txt, fill=TEAL if done else CREAM, ink=CREAM if done else INK, size=56)
        hud.outlined(d, W // 2, 1736, "DE UMA CÉLULA SÓ", 40, (255, 240, 220))
    elif t < T_ANS:
        km = row["km"]
        done = km >= 19.99
        txt = "FIO: CERCA DE 20 KM" if done else f"FIO: {hud.num(km, 1)} KM"
        hud.counter(d, txt, fill=TEAL if done else CREAM, ink=CREAM if done else INK, size=56)
        hud.outlined(d, W // 2, 1736, "NA ESCALA DA BOLA DE TÊNIS", 40, (255, 240, 220))
    else:
        hud.counter(d, "DNA POR CÉLULA: CERCA DE 2 M", fill=TEAL, ink=CREAM, size=54)
        hud.outlined(d, W // 2, 1736, "E SÃO TRILHÕES DE CÉLULAS", 40, (255, 240, 220))
    # scale note (the models are enlarged; the hanging length is not)
    if t < T_CARD:
        note = "CÉLULA E ESPESSURA DO FIO AMPLIADAS" if t < 26.6 else "BOLA E CARRETEL FORA DE ESCALA"
        hud.outlined(d, W // 2, 1532, note, 26, (255, 240, 220), a=190)


if __name__ == "__main__":
    hud.run(draw, cues, END)
