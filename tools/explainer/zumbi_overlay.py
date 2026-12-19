"""Captions, counters and sound for zumbi.py.   python tools/explainer/zumbi_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

END, T_REW, T_ZERO, T_MAP, T_BACK, T_RUN2, T_WALL, T_CARD = 46.0, 2.6, 4.4, 17.0, 30.8, 32.6, 36.15, 41.0  # as in zumbi.py
GREEN = (96, 150, 52)
CAPS = [
    (0.2, "TODO MUNDO VIROU ZUMBI. MENOS VOCÊ.", RED, CREAM),
    (T_REW, "VOLTANDO PRO DIA 0…", TEAL, CREAM),
    (T_ZERO + 0.2, "DIA 0: UM ZUMBI. SÓ UM.", CREAM, INK),
    (6.0, "CADA ZUMBI PEGA 1 PESSOA POR DIA", CREAM, INK),
    (9.0, "ENTÃO O NÚMERO DOBRA TODO DIA", RED, CREAM),
    (11.7, "16… 32… 64…", CREAM, INK),
    (14.0, "PARECE DEVAGAR. NÃO É.", CREAM, INK),
    (15.3, "DIA 8: O QUARTEIRÃO INTEIRO", RED, CREAM),
    (T_MAP + 0.2, "E NUM PAÍS INTEIRO?", CREAM, INK),
    (18.7, "DIA 10: 1.024 ZUMBIS", CREAM, INK),
    (20.2, "NO MAPA, AINDA NEM APARECE…", CREAM, INK),
    (23.2, "DIA 20: MAIS DE 1 MILHÃO", RED, CREAM),
    (24.8, "E CONTINUA DOBRANDO…", CREAM, INK),
    (28.7, "DIA 28: MAIS QUE O BRASIL INTEIRO", RED, CREAM),
    (T_BACK, "DE NOVO, AGORA COM QUARENTENA", TEAL, CREAM),
    (T_RUN2 + 0.2, "DIA 0: O MESMO ZUMBI", CREAM, INK),
    (33.5, "MESMA REGRA: DOBRA TODO DIA", CREAM, INK),
    (35.5, "DIA 3: JÁ SÃO 8…", RED, CREAM),
    (T_WALL, "…CERCA NELES!", TEAL, CREAM),
    (37.6, "OS DIAS PASSAM. NINGUÉM MAIS VIRA.", CREAM, INK),
    (39.0, "QUARENTENA NO DIA 3: SÓ 8 INFECTADOS", TEAL, CREAM),
]
CUES = [(0.2, "slide-down.wav", 0.5), (T_REW, "zip-up.wav", 0.6), (T_ZERO + 0.2, "squeak.wav", 0.5),
        (6.05, "boing.wav", 0.45), (7.55, "boing.wav", 0.45), (9.05, "boing.wav", 0.45), (10.45, "puff.wav", 0.4),
        (11.75, "puff.wav", 0.4), (12.95, "puff.wav", 0.45), (14.05, "puff.wav", 0.45), (15.1, "slide-down.wav", 0.55),
        (T_MAP, "zip-up.wav", 0.4), (18.7, "ding.wav", 0.5), (23.2, "ding.wav", 0.6), (24.8, "squeak.wav", 0.4),
        (26.2, "puff.wav", 0.4), (27.2, "puff.wav", 0.5), (28.6, "power-up.wav", 0.6), (T_BACK, "zip-up.wav", 0.6),
        (T_RUN2 + 0.2, "squeak.wav", 0.45), (33.55, "boing.wav", 0.4), (34.45, "boing.wav", 0.4), (35.35, "boing.wav", 0.4),
        (T_WALL + 0.42, "boing.wav", 0.7), (37.6, "sparkle.wav", 0.45), (39.0, "ding.wav", 0.7), (T_CARD, "sparkle.wav", 0.5)]


def draw(d, t, row, L):
    hud.title(d, ("COMO UM SURTO ZUMBI", "SE ESPALHA?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t < T_REW + 0.3 or 14.2 < t < T_MAP + 0.3 or 38.6 < t < T_CARD:
        hud.tag(d, p["you"], "VOCÊ", 40 if t < 3 else 34, dy=-46)
    if T_ZERO + 0.1 < t < 8.6 or T_RUN2 + 0.1 < t < 34.4:
        hud.tag(d, p["zero"], "ZUMBI Nº 1", 34, RED, CREAM, dy=-70)
    if T_WALL + 0.5 < t < T_CARD:
        hud.tag(d, p["pen"], "QUARENTENA", 34, TEAL, CREAM, dy=-44)
    if T_MAP + 1.5 < t < T_BACK + 0.2:
        hud.tag(d, p["map"], "BRASIL: CERCA DE 213 MILHÕES", 34, CREAM, INK, dy=0)
        if row["green"] < 0.02:
            hud.tag(d, p["origin"], "O SURTO", 30, RED, CREAM, dy=-40)
    if t < T_CARD:
        safe = row["phase"] == "run2" and t >= T_WALL + 0.4
        hot = row["phase"] == "hook" or (row["phase"] == "run1" and row["inf"] >= 256)
        rew = row["phase"] == "rewind"
        fill = TEAL if (safe or rew) else RED if hot else CREAM
        ink = INK if fill == CREAM else CREAM
        hud.chip(d, hud.W // 2, 1590, f"DIA {row['day']}", 50, INK, CREAM, pad=(26, 14))
        hud.chip(d, hud.W // 2, 1700, f"INFECTADOS: {hud.num(row['inf'])}", 60, fill, ink, pad=(34, 22))
    else:
        hud.card(d, t, T_CARD, [(RED, "DOBRA TODO DIA", "dia 10: 1.024 · dia 20: 1.048.576"),
                                (GOLD, "DIA 28: 268.435.456", "mais que o Brasil inteiro (cerca de 213 milhões)"),
                                (TEAL, "QUARENTENA NO DIA 3: SÓ 8", "o que para um surto é isolar rápido, não armas")],
                 "PRÓXIMO: QUÃO PEQUENO É UM VÍRUS?", y0=1310)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
