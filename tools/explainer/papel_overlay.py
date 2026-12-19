"""Captions, counters and sound for papel.py.   python tools/explainer/papel_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

END, T_FOLD, T_42, T_CARD = 45.5, 3.0, 36.5, 40.5      # keep in step with papel.py
CAPS = [
    (0.2, "QUANTAS DOBRAS ATÉ A LUA? CHUTA!", CREAM, INK),
    (1.5, "100? 1.000? 1 MILHÃO?", GOLD, INK),
    (T_FOLD, "CADA DOBRA DOBRA A ESPESSURA", CREAM, INK),
    (7.7, "10 DOBRAS: 10 CM. UMA CANECA.", TEAL, CREAM),
    (9.6, "PARECE POUCO. CONTINUA…", CREAM, INK),
    (11.3, "14 DOBRAS: JÁ É DO SEU TAMANHO", TEAL, CREAM),
    (12.8, "CONTINUA DOBRANDO…", CREAM, INK),
    (15.3, "20 DOBRAS: UM PRÉDIO DE 30 ANDARES", TEAL, CREAM),
    (17.5, "MAIS TRÊS DOBRAS…", CREAM, INK),
    (19.1, "23: PASSOU O PRÉDIO MAIS ALTO DO MUNDO", TEAL, CREAM),
    (21.0, "MAIS QUATRO…", CREAM, INK),
    (23.1, "27 DOBRAS: ACIMA DO EVEREST", TEAL, CREAM),
    (24.6, "E ACIMA DE ONDE OS AVIÕES VOAM", CREAM, INK),
    (25.8, "MAIS TRÊS…", CREAM, INK),
    (27.5, "30 DOBRAS: O PAPEL CHEGOU AO ESPAÇO", TEAL, CREAM),
    (30.2, "E A LUA? AINDA ESTÁ LONGE…", CREAM, INK),
    (33.5, "FALTAM SÓ 3 DOBRAS", GOLD, INK),
    (T_42, "42 DOBRAS. SÓ ISSO.", TEAL, CREAM),
    (38.6, "NA VIDA REAL, O RECORDE É 12 DOBRAS", CREAM, INK),
]
CUES = [(0.2, "sparkle.wav", 0.5), (2.4, "boing.wav", 0.45), (3.4, "squeak.wav", 0.4), (4.15, "squeak.wav", 0.4),
        (4.85, "squeak.wav", 0.4), (5.3, "zip-up.wav", 0.45), (7.6, "ding.wav", 0.55), (9.5, "zip-up.wav", 0.4),
        (11.2, "ding.wav", 0.55), (12.7, "zip-up.wav", 0.45), (15.2, "ding.wav", 0.55), (17.4, "zip-up.wav", 0.4),
        (19.0, "ding.wav", 0.55), (20.9, "zip-up.wav", 0.45), (23.0, "ding.wav", 0.55), (25.7, "zip-up.wav", 0.4),
        (27.4, "power-up.wav", 0.55), (29.5, "zip-up.wav", 0.5), (33.4, "puff.wav", 0.45), (34.7, "boing.wav", 0.4),
        (35.6, "boing.wav", 0.45), (T_42, "ding.wav", 0.7), (T_42 + 0.1, "sparkle.wav", 0.55),
        (T_CARD, "sparkle.wav", 0.5)]
# (from, to, point, label, colour, ink)
TAGS = [(0.3, 5.0, "moon", "LUA", CREAM, INK), (0.3, 2.9, "you", "VOCÊ", TEAL, CREAM),
        (11.4, 12.9, "you", "VOCÊ", TEAL, CREAM),
        (15.5, 17.5, "bld", "100 M", CREAM, INK), (19.2, 21.0, "tower", "828 M", CREAM, INK),
        (23.2, 25.9, "everest", "EVEREST: 8,8 KM", CREAM, INK), (24.6, 26.4, "plane", "AVIÕES: 11 KM", CREAM, INK),
        (27.6, 29.5, "space", "O ESPAÇO COMEÇA AQUI: 100 KM", CREAM, INK),
        ]


def size(n):
    """Thickness after n folds of a 0.1 mm sheet, in the unit a person would use."""
    mm = 0.1 * 2 ** n
    if mm < 10:
        return f"{hud.num(mm, 1)} MM"
    if mm < 1000:
        return f"{hud.num(mm / 10, 1)} CM"
    if mm < 1e6:
        m = mm / 1000
        return f"{hud.num(m, 1 if m < 10 else 0)} M"
    km = mm / 1e6
    return f"{hud.num(km, 1 if km < 100 else 0)} KM"


def draw(d, t, row, L):
    hud.title(d, ("QUANTAS DOBRAS PRO PAPEL", "CHEGAR NA LUA?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    for (t0, t1, key, label, fill, ink) in TAGS:
        if t0 <= t < t1 and p[key][1] > 0.235:
            a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
            hud.tag(d, p[key], label, 34, fill, ink, dy=-36, a=a)
    if 0.3 <= t < 1.9:
        a = int(255 * hud.ease((t - 0.3) / 0.2) * hud.ease((1.9 - t) / 0.2))
        hud.tag(d, p["sheet"], "PAPEL: 0,1 MM", 34, TEAL, CREAM, dy=-36, a=a)
    if 33.3 <= t < T_CARD and 0.235 < p["moonc"][1] < 1:
        a = int(255 * hud.ease((t - 33.3) / 0.2))
        hud.chip(d, p["moonc"][0] * hud.W + 215, p["moonc"][1] * hud.H, "LUA: 384.400 KM", 34, CREAM, INK, a, pad=(18, 10))
    if T_42 - 2.6 < t < T_CARD:
        hud.outlined(d, hud.W // 2, 1548, "TERRA E LUA AMPLIADAS", 28, (255, 240, 220),
                     a=int(200 * hud.ease((t - T_42 + 2.6) / 0.3)))
    if t < T_CARD:
        n = row["n"]
        done = n >= 42
        hud.counter(d, f"DOBRAS: {n}", fill=TEAL if done else CREAM, ink=CREAM if done else INK)
        hud.outlined(d, hud.W // 2, 1736, f"ESPESSURA: {size(n)}", 40, (255, 240, 220))
    else:
        hud.card(d, t, T_CARD, [(RED, "10 DOBRAS = 10 CM", "a altura de uma caneca"),
                                (GOLD, "27 DOBRAS = 13,4 KM", "mais alto que o Everest e os aviões"),
                                (TEAL, "42 DOBRAS = 439.805 KM", "passou da Lua, que fica a 384.400 km")],
                 "PRÓXIMO: QUÃO FUNDO É O OCEANO?", y0=1240)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
