"""Captions, counters and sound for elevador.py.   python tools/explainer/elevador_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

# keep in step with elevador.py
END, T_PAUSE, T_FALL1, T_HIT1, T_REW1, T_LIE, T_FALL2, T_HIT2, T_REW2, T_REAL = 44.5, 2.4, 5.6, 9.6, 12.0, 13.2, 15.4, 18.2, 21.0, 22.2
T_LAST, T_GRIP, T_SAFE, T_CARD = 27.4, 28.5, 33.0, 38.8
CAPS = [
    (0.2, "O CABO ARREBENTOU.", RED, CREAM),
    (1.3, "10 ANDARES DE QUEDA", CREAM, INK),
    (T_PAUSE, "PAUSA. O QUE VOCÊ FARIA?", TEAL, CREAM),
    (3.9, "IDEIA 1: PULAR NA HORA H", CREAM, INK),
    (T_HIT1, "PULOU… E BATEU A 77 KM/H", RED, CREAM),
    (10.8, "O PULO SÓ TIRA UNS 10 KM/H", CREAM, INK),
    (T_REW1, "DE NOVO.", TEAL, CREAM),
    (T_LIE, "IDEIA 2: DEITAR NO CHÃO", CREAM, INK),
    (T_HIT2, "ESPALHA O IMPACTO: É O MENOS PIOR", GOLD, INK),
    (T_REW2, "AGORA, A VIDA REAL", TEAL, CREAM),
    (T_REAL + 0.2, "SÃO VÁRIOS CABOS, NÃO UM", CREAM, INK),
    (24.7, "CADA UM AGUENTA A CABINE SOZINHO", CREAM, INK),
    (T_LAST, "E SE TODOS ARREBENTAREM?", RED, CREAM),
    (T_GRIP, "O FREIO MORDE OS TRILHOS", TEAL, CREAM),
    (30.7, "ELE EXISTE HÁ MAIS DE 170 ANOS", CREAM, INK),
    (T_SAFE, "ELEVADOR: MAIS SEGURO QUE ESCADA", TEAL, CREAM),
]
CUES = [(0.2, "squeak.wav", 0.7), (0.5, "boing.wav", 0.5), (1.0, "slide-down.wav", 0.6), (T_PAUSE, "puff.wav", 0.5),
        (3.9, "ding.wav", 0.4), (T_FALL1, "slide-down.wav", 0.6), (T_HIT1 - 0.4, "boing.wav", 0.5), (T_HIT1, "puff.wav", 0.9),
        (T_REW1, "zip-up.wav", 0.6), (T_LIE, "ding.wav", 0.4), (T_FALL2, "slide-down.wav", 0.6), (T_HIT2, "puff.wav", 0.9),
        (T_REW2, "zip-up.wav", 0.6), (23.4, "squeak.wav", 0.45), (24.0, "squeak.wav", 0.45), (24.6, "squeak.wav", 0.45),
        (25.2, "squeak.wav", 0.45), (T_LAST, "boing.wav", 0.5), (T_GRIP, "power-up.wav", 0.7), (T_GRIP + 0.8, "ding.wav", 0.6),
        (T_SAFE - 1.4, "sparkle.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)]


def draw(d, t, row, L):
    hud.title(d, ("O QUE FAZER NUM", "ELEVADOR EM QUEDA?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t < 2.0:
        hud.tag(d, p["you"], "VOCÊ", 40, dy=-30)
    if T_REAL + 0.2 < t < T_LAST and row["cables"]:
        n = row["cables"]
        hud.tag(d, p["cables"], f"{n} CABOS" if n > 1 else "1 CABO", 38, CREAM, INK, dy=-10)
    if T_GRIP < t < T_GRIP + 3.5:
        hud.tag(d, p["grip"], "FREIO", 36, RED, CREAM, dy=60)
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(RED, "PULAR NÃO ADIANTA", "tira só uns 10 km/h de 87"),
                                (GOLD, "O MENOS PIOR", "deitar de costas no chão"),
                                (TEAL, "NA VIDA REAL", "o freio trava a cabine nos trilhos")],
                 "PRÓXIMO: 24 HORAS SEM DORMIR", y0=1240)
        return
    kmh = row["kmh"]
    if T_HIT1 - 0.42 <= t < T_HIT1:
        kmh -= 10 * (t - (T_HIT1 - 0.42)) / 0.42
    if T_HIT1 <= t < T_REW1:
        kmh = 77
    if T_HIT2 <= t < T_REW2:
        kmh = 87
    hot = kmh >= 40
    hud.counter(d, f"{int(round(kmh))} KM/H", fill=RED if hot else CREAM, ink=CREAM if hot else INK)
    hud.outlined(d, hud.W // 2, 1736, f"{row['floor']}º ANDAR", 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
