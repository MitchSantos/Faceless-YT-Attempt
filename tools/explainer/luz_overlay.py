"""Captions, counters and sound for luz.py.   python tools/explainer/luz_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

END, T_SLOW, T_DOCK, T_GO, T_ONE = 47.0, 2.6, 3.3, 4.6, 14.6      # keep in step with luz.py
P1A, P1B, T_GO2, T_MOON = 16.3, 18.3, 19.0, 22.8
P2A, P2B, T_GO3, T_SUN = 24.5, 26.5, 27.3, 32.2
T_RET0, T_RET1, T_STAR, T_SG, T_SE, T_CARD = 33.7, 35.5, 37.2, 38.3, 40.4, 42.0
C_KM_S, LAP_KM, LAPS = 300000, 40000, 7.5                         # light, one lap of the Earth, laps per second
MOON_KM, MOON_S, SUN_MKM, SUN_S, STAR_LY = 384400, 1.28, 150, 500, 4.2
T_PLANE = 11.4
CAPS = [
    (-1.0, "E SE A LUZ DESSE A VOLTA NA TERRA?", CREAM, INK),
    (T_SLOW, "DE NOVO, EM CÂMERA LENTA…", GOLD, INK),
    (T_GO, "JÁ! VALENDO 1 SEGUNDO", TEAL, CREAM),
    (6.4, "CADA VOLTA NA TERRA: 40.000 KM", CREAM, INK),
    (8.8, "A LUZ FAZ 300.000 KM POR SEGUNDO", CREAM, INK),
    (T_PLANE, "DE AVIÃO: 45 HORAS PRA DAR 1 VOLTA", CREAM, INK),
    (T_ONE, "1 SEGUNDO: 7,5 VOLTAS NA TERRA!", TEAL, CREAM),
    (P1A + 0.2, "E ATÉ A LUA? SÃO 384.400 KM", CREAM, INK),
    (T_GO2, "LÁ VAI…", CREAM, INK),
    (T_MOON, "CHEGOU NA LUA: 1,3 SEGUNDO", TEAL, CREAM),
    (P2A + 0.2, "E ATÉ O SOL? 150 MILHÕES DE KM", CREAM, INK),
    (T_GO3, "LÁ VAI… (TEMPO ACELERADO)", CREAM, INK),
    (29.6, "NADA VIAJA MAIS RÁPIDO QUE A LUZ", CREAM, INK),
    (T_SUN, "CHEGOU NO SOL: 8 MINUTOS E 20 SEGUNDOS", TEAL, CREAM),
    (T_RET0 + 0.1, "A LUZ DO SOL DEMORA O MESMO PRA VIR", CREAM, INK),
    (T_RET1, "VOCÊ VÊ O SOL DE 8 MINUTOS ATRÁS", TEAL, CREAM),
    (T_STAR + 0.1, "A ESTRELA MAIS PRÓXIMA DEPOIS DO SOL", GOLD, INK),
    (T_SG + 0.5, "ESSA LUZ SAIU DE LÁ HÁ MAIS DE 4 ANOS", CREAM, INK),
    (T_SE, "OLHAR PRO CÉU É OLHAR PRO PASSADO", TEAL, CREAM),
]
_LAP_T = [T_GO + (T_ONE - T_GO) * (0.02 + 0.96 * k / LAPS) for k in range(1, 8)]     # when each lap is completed
CUES = ([(0.1, "sparkle.wav", 0.5), (0.3, "zip-up.wav", 0.5), (T_SLOW, "slide-down.wav", 0.5), (T_GO, "ding.wav", 0.55),
         (T_GO + 0.05, "zip-up.wav", 0.45)]
        + [(tl, "puff.wav", 0.3) for tl in _LAP_T]
        + [(T_PLANE, "squeak.wav", 0.35), (T_ONE, "ding.wav", 0.7), (T_ONE + 0.1, "sparkle.wav", 0.5),
           (P1A, "slide-down.wav", 0.45), (T_GO2, "zip-up.wav", 0.5), (T_MOON, "ding.wav", 0.7), (T_MOON + 0.2, "boing.wav", 0.4),
           (P2A, "slide-down.wav", 0.45), (T_GO3, "zip-up.wav", 0.5), (T_SUN, "power-up.wav", 0.6), (T_SUN + 0.1, "ding.wav", 0.6),
           (T_RET0, "zip-up.wav", 0.4), (T_RET1, "squeak.wav", 0.45), (T_STAR + 0.8, "boing.wav", 0.45),
           (T_SG, "sparkle.wav", 0.4), (T_SE, "ding.wav", 0.7), (T_CARD, "sparkle.wav", 0.5)])
# (from, to, point, label, colour, ink, dy)
TAGS = [(-1, 2.3, "side", "VOCÊ", TEAL, CREAM, 0), (T_DOCK + 0.2, 6.0, "side", "VOCÊ", TEAL, CREAM, 0),
        (T_PLANE, P1A, "plane", "AVIÃO: 250 M EM 1 SEGUNDO", CREAM, INK, -30),
        (P1B - 0.4, P2A, "moon", "LUA", CREAM, INK, -36), (P1B - 0.2, T_GO2 + 0.8, "you", "VOCÊ", TEAL, CREAM, -30),
        (P2B - 0.3, T_RET1 + 0.6, "sun", "SOL", GOLD, INK, -30), (P2B - 0.2, T_GO3 + 0.8, "you", "VOCÊ", TEAL, CREAM, -30),
        (T_RET1 + 0.6, T_CARD, "sunc", "O SOL DE 8 MINUTOS ATRÁS", GOLD, INK, 0)]


def clock(sec):
    return f"{int(sec) // 60} MIN {int(sec) % 60:02d} S"


def draw(d, t, row, L):
    hud.title(d, ("QUÃO RÁPIDA", "É A LUZ?"), size=76, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p, seg, u = row["pts"], row["seg"], row["u"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "300.000 KM POR SEGUNDO", "7,5 voltas na Terra: nada viaja mais rápido"),
                                (GOLD, "LUA: 1,3 S · SOL: 8 MIN 20 S", "o tempo que a luz leva pra chegar lá"),
                                (RED, "O CÉU É O PASSADO", "o Sol de 8 min atrás, a estrela de 4 anos atrás")],
                 "PRÓXIMO: QUANTAS PESSOAS JÁ VIVERAM?", y0=1240)
        return
    for (t0, t1, key, label, fill, ink, dy) in TAGS:
        if t0 <= t < t1 and p[key][1] > 0.235:
            a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
            hud.tag(d, p[key], label, 34, fill, ink, dy=dy, a=a)
    if t >= T_STAR + 1.0:                              # the star's label sits beside it, clear of the caption
        a = int(255 * hud.ease((t - T_STAR - 1.0) / 0.2))
        hud.chip(d, p["star"][0] * hud.W + 250, p["star"][1] * hud.H + 62, "A 4,2 ANOS-LUZ", 34, GOLD, INK, a, pad=(18, 10))
    # the lap count, written on the globe while the slow-motion second runs
    if T_GO <= t < P1A:
        laps = row["laps"] if seg == "orb" else LAPS
        done = t >= T_ONE
        a = int(255 * hud.ease((t - T_GO) / 0.3) * hud.ease((P1A - t) / 0.3))
        gx, gy = p["globe"][0] * hud.W, p["globe"][1] * hud.H
        hud.outlined(d, gx, gy - 20, hud.num(laps, 1), 170, (150, 240, 228) if done else (255, 250, 240), a=a)
        hud.outlined(d, gx, gy + 100, "VOLTAS", 52, (255, 240, 220), a=a)
    hud.outlined(d, hud.W // 2, 1812, "TAMANHOS E DISTÂNCIAS FORA DE ESCALA", 28, (255, 240, 220), a=210)

    def counter(text, sub, state):
        fill, ink = {"run": (RED, CREAM), "done": (TEAL, CREAM), "idle": (CREAM, INK), "gold": (GOLD, INK)}[state]
        hud.counter(d, text, fill=fill, ink=ink)
        hud.outlined(d, hud.W // 2, 1736, sub, 40, (255, 240, 220))
    if t < T_SLOW:
        counter("7,5 VOLTAS EM 1 SEGUNDO", "A LUZ DANDO VOLTAS NA TERRA", "done")
    elif t < T_GO:
        counter("0,00 S", "CRONÔMETRO ZERADO", "idle")
    elif t < P1B - 0.3:
        laps = row["laps"] if seg == "orb" else LAPS
        if t < T_ONE:
            km = int(round(laps * LAP_KM / 1000.0)) * 1000
            counter(f"{hud.num(laps / LAPS, 2)} S", f"{hud.num(km)} KM", "run")
        else:
            counter("1,00 S", "300.000 KM: 7,5 VOLTAS NA TERRA", "done")
    elif t < T_GO2:
        counter("0,00 S", "ATÉ A LUA: 384.400 KM", "idle")
    elif t < P2B - 0.3:
        if t < T_MOON:
            km = int(round(MOON_KM * u / 1000.0)) * 1000
            counter(f"{hud.num(MOON_S * u, 2)} S", f"{hud.num(km)} KM", "run")
        else:
            counter("1,28 S", "DA TERRA À LUA: 384.400 KM", "done")
    elif t < T_GO3:
        counter(clock(0), "ATÉ O SOL: 150 MILHÕES DE KM", "idle")
    elif t < T_SG:
        if t < T_SUN:
            counter(clock(SUN_S * u), f"{hud.num(SUN_MKM * u)} MILHÕES DE KM", "run")
        else:
            counter(clock(SUN_S), "DA TERRA AO SOL: 150 MILHÕES DE KM", "done")
    else:
        yrs = STAR_LY * (u if seg == "star" else 1.0)
        counter(f"{hud.num(yrs, 1)} ANOS", "VIAJANDO SEM PARAR A 300.000 KM/S", "gold")


if __name__ == "__main__":
    hud.run(draw, CUES, END)
