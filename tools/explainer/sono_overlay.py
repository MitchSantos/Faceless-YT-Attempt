"""Captions, counters and sound for sono.py.   python tools/explainer/sono_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

# keep in step with sono.py
END, T_REW0, T_REW1, T_GO, T_H17, T_GO2, T_H24 = 46.0, 2.4, 4.0, 7.5, 13.5, 19.5, 24.0
T_MS0, T_MS1, T_SLEEP0, T_SLEEP1, T_CARD = 30.7, 33.9, 38.4, 39.5, 41.0
PRESS = [(6.1, 0.22), (15.3, 0.9), (25.4, 1.6), (30.9, 3.4)]
RESULT = [("REFLEXO: RÁPIDO", TEAL, CREAM), ("REFLEXO: LENTO", GOLD, INK), ("REFLEXO: BEM LENTO", RED, CREAM),
          ("NEM VIU ACENDER", RED, CREAM)]
CAPS = [
    (0.2, "24 HORAS SEM DORMIR.", RED, CREAM),
    (T_REW0, "VOLTANDO A FITA…", TEAL, CREAM),
    (4.1, "07:00: VOCÊ ACABOU DE ACORDAR", CREAM, INK),
    (5.4, "TESTE: ACENDEU, APERTOU", CREAM, INK),
    (T_GO, "AGORA FIQUE ACORDADO…", TEAL, CREAM),
    (11.2, "ANOITECEU. E NADA DE CAMA.", CREAM, INK),
    (T_H17, "17 H: COMO 0,05% DE ÁLCOOL NO SANGUE", GOLD, INK),
    (16.7, "ATENÇÃO E REFLEXOS JÁ PIORAM", CREAM, INK),
    (T_GO2, "A MADRUGADA INTEIRA EM CLARO", CREAM, INK),
    (T_H24, "24 H: COMO 0,10% DE ÁLCOOL NO SANGUE", RED, CREAM),
    (27.4, "É COMO DIRIGIR BÊBADO", RED, CREAM),
    (29.2, "DEPOIS DE UMA NOITE SEM DORMIR…", CREAM, INK),
    (T_MS0, "MICROSSONO: APAGÃO DE ALGUNS SEGUNDOS", TEAL, CREAM),
    (34.1, "E VOCÊ NEM PERCEBE QUE APAGOU", CREAM, INK),
    (36.0, "24 H ACORDADO = COMO ESTAR BÊBADO", RED, CREAM),
    (38.2, "CAFÉ SÓ DISFARÇA. O CONSERTO É DORMIR.", TEAL, CREAM),
]


def cues(L):
    c = [(0.1, "squeak.wav", 0.45), (0.95, "boing.wav", 0.45), (T_REW0, "zip-up.wav", 0.6), (4.1, "sparkle.wav", 0.4),
         (T_GO, "power-up.wav", 0.45), (T_H17, "ding.wav", 0.65), (T_H24, "ding.wav", 0.7), (T_H24 + 0.1, "squeak.wav", 0.4),
         (27.4, "slide-down.wav", 0.45), (T_MS0, "slide-down.wav", 0.55), (T_MS1, "boing.wav", 0.55),
         (36.0, "ding.wav", 0.6), (T_SLEEP0, "slide-down.wav", 0.4), (T_SLEEP1, "sparkle.wav", 0.45),
         (T_CARD, "sparkle.wav", 0.5)]
    for t_on, delay in PRESS:
        c += [(t_on, "ding.wav", 0.45), (t_on + delay, "puff.wav", 0.6)]
    prev = None
    for row in L["rows"]:                       # a soft pop for every new coffee
        if prev is not None and row["t"] > T_REW1 and row["mugs"] > prev:
            c.append((row["t"], "boing.wav", 0.3))
        prev = row["mugs"]
    return sorted(c)


def period(x):
    return "MADRUGADA" if x < 6 else "MANHÃ" if x < 12 else "TARDE" if x < 18 else "NOITE"


def zzz(d, t, pt, a=1.0):
    """Three Zs drifting up from the head."""
    for k in range(3):
        u = (t * 0.55 + k / 3.0) % 1.0
        al = int(255 * a * math.sin(math.pi * u) ** 0.7)
        if al > 8:
            hud.outlined(d, pt[0] * hud.W + 70 + 60 * u + 14 * math.sin(u * 7 + k), pt[1] * hud.H - 30 - 170 * u,
                         "Z", int(34 + 34 * u), (255, 250, 240), al)


def draw(d, t, row, L):
    hud.title(d, ("24 HORAS SEM DORMIR:", "O QUE ACONTECE?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t < 2.0:
        hud.tag(d, p["head"], "VOCÊ", 40, dy=-44)
    # the nods, the blackout and the sleep at the end
    za = max(min(1.0, (t - T_MS0 - 0.5) / 0.4) * (1.0 if t < T_MS1 else 0.0), min(1.0, max(0.0, (t - T_SLEEP1 + 0.3) / 0.5)),
             min(1.0, max(0.0, (row["droop"] - 0.55) / 0.2)) if t < T_REW0 else 0.0)
    if za > 0 and t < T_CARD + 0.3:
        zzz(d, t, p["head"], za)
    # the reaction button
    for k, (t_on, delay) in enumerate(PRESS):
        tp = t_on + delay
        if t_on <= t < tp:
            hud.tag(d, p["btn"], "ACENDEU!", 36, GOLD, INK, dy=92, a=int(255 * hud.ease((t - t_on) / 0.15)))
        elif tp <= t < tp + 1.5 and t < T_CARD:
            txt, fill, ink = RESULT[k]
            hud.tag(d, p["btn"], txt, 36, fill, ink, dy=92, a=int(255 * hud.ease((t - tp) / 0.15)))
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(GOLD, "17 H ACORDADO", "como 0,05% de álcool no sangue"),
                                (RED, "24 H ACORDADO", "como 0,10%: é como dirigir bêbado"),
                                (TEAL, "CAFÉ SÓ DISFARÇA", "o único conserto é dormir")],
                 "PRÓXIMO: QUANTO OURO EXISTE NO MUNDO?", y0=1240)
        return
    n = int(row["h"] + 0.25)
    if t >= T_SLEEP1:
        hud.counter(d, "DORMINDO… FINALMENTE", fill=TEAL, ink=CREAM)
        sub = "DEPOIS DE 24 H ACORDADO"
    else:
        fill, ink = (RED, CREAM) if n >= 24 else (GOLD, INK) if n >= 17 else (CREAM, INK)
        hud.counter(d, f"ACORDADO HÁ {n} H", fill=fill, ink=ink)
        x = row["tod"]
        slow = t < T_REW0 or T_H17 <= t < T_GO2 or t >= T_H24 or T_REW1 <= t < T_GO
        mm = int(x * 60) % 60 if slow else (int(x * 6) % 6) * 10
        sub = f"{int(x):02d}:{mm:02d}  ·  {period(x)}"
        if t < T_REW0:
            sub = f"{int(x):02d}:{mm:02d} DO DIA SEGUINTE"
        if T_H17 <= t < T_GO2 or T_H24 <= t < 29.2 or 36.0 <= t < 38.2:
            sub = "EM TESTES DE ATENÇÃO E REAÇÃO"
        if PRESS[3][0] <= t < T_MS1 + 1.2:
            sub = f"APAGADO HÁ {hud.num(row['ms'], 1)} S"
    hud.outlined(d, hud.W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, cues, END)
