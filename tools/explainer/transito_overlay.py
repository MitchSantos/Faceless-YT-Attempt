"""Captions, counters and sound for transito.py.   python tools/explainer/transito_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

END, T_REW, T_FLOW, T_TAP, T_BACK, T_FIX, T_TAP2, T_CARD = 46.0, 4.0, 6.6, 11.1, 32.6, 34.0, 35.5, 41.0   # as in transito.py
CAPS = [
    (0.3, "TUDO PARADO. CADÊ O ACIDENTE?", RED, CREAM),
    (2.2, "NÃO TEM ACIDENTE NENHUM.", CREAM, INK),
    (T_REW, "VOLTANDO NO TEMPO…", TEAL, CREAM),
    (T_FLOW, "20 CARROS, TODOS NO MESMO RITMO", CREAM, INK),
    (T_TAP, "UM MOTORISTA FREIA POR 1 SEGUNDO", RED, CREAM),
    (13.8, "O DE TRÁS FREIA MAIS FORTE…", CREAM, INK),
    (16.6, "…E O SEGUINTE, MAIS AINDA", CREAM, INK),
    (19.4, "A FREADA VIROU UMA ONDA", RED, CREAM),
    (22.6, "E A ONDA ANDA PRA TRÁS", RED, CREAM),
    (26.4, "LÁ ATRÁS, VOCÊ PARA SEM SABER POR QUÊ", TEAL, CREAM),
    (T_BACK, "DE NOVO, MAS DIRIGINDO DIFERENTE", TEAL, CREAM),
    (T_TAP2, "A MESMA FREADA…", RED, CREAM),
    (37.2, "…MAS TODOS FREIAM SUAVE E RETOMAM", CREAM, INK),
    (39.2, "A ONDA MORRE. NINGUÉM PARA.", TEAL, CREAM),
]
CUES = [(0.25, "slide-down.wav", 0.5), (2.2, "puff.wav", 0.4), (T_REW, "zip-up.wav", 0.6), (T_FLOW, "sparkle.wav", 0.45),
        (T_TAP, "squeak.wav", 0.7), (13.8, "squeak.wav", 0.45), (16.6, "squeak.wav", 0.45), (19.4, "boing.wav", 0.45),
        (22.6, "slide-down.wav", 0.5), (26.4, "puff.wav", 0.45), (T_BACK, "zip-up.wav", 0.6), (T_TAP2, "squeak.wav", 0.6),
        (39.2, "power-up.wav", 0.6), (T_CARD, "sparkle.wav", 0.5)]


def draw(d, t, row, L):
    hud.title(d, ("POR QUE O TRÂNSITO", "PARA DO NADA?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t < 3.6 or 26.6 < t < T_BACK or T_FIX + 0.3 < t < T_FIX + 2.2:
        hud.tag(d, p.get("you"), "VOCÊ", 38, dy=-40)
    if T_TAP - 0.3 < t < T_TAP + 3.4 or T_TAP2 - 0.2 < t < T_TAP2 + 1.8:
        hud.tag(d, p.get("tapper"), "FREOU", 36, RED, CREAM, dy=-40)
    if 19.4 < t < 26.2 and row["stopped"] >= 3:
        hud.tag(d, p.get("wave"), "ONDA", 36, RED, CREAM, dy=0)
    if t < T_CARD:
        rew = row["phase"] == "rewind"
        slow = row["kmh"] < 12
        hud.counter(d, f"MÉDIA  {int(round(row['kmh']))} KM/H", fill=TEAL if rew else RED if slow else CREAM,
                    ink=INK if not (rew or slow) else CREAM)
        hud.outlined(d, hud.W // 2, 1736, f"CARROS PARADOS: {row['stopped']} DE 20", 40, (255, 240, 220))
    else:
        hud.card(d, t, T_CARD, [(RED, "SEM ACIDENTE", "uma freada de 1 segundo vira engarrafamento"),
                                (GOLD, "A ONDA ANDA PRA TRÁS", "por isso você para sem ver o motivo"),
                                (TEAL, "DEIXE ESPAÇO", "dá pra frear suave, e a onda morre")],
                 "PRÓXIMO: E SE VOCÊ PULASSE NUM BURACO ATRAVÉS DA TERRA?", y0=1240)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
