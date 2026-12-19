"""Captions, counters and sound for girar.py.   python tools/explainer/girar_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

# keep in step with girar.py
END, T_REW0, T_SPIN, T_STOP, T_REW1, T_BACK = 46.0, 2.6, 3.8, 14.6, 22.9, 24.1
T_Y0, T_ORB0, T_ORB1, T_GOOD, T_GO, T_MOON, T_CARD = 24.3, 25.3, 33.3, 33.6, 33.6, 35.8, 41.0
T_POLE0, T_POLE1, T_ANSWER, T_RELAX = 19.6, 22.9, 37.6, 39.3
NIGHT = (30, 36, 72)
CAPS = [
    (-0.4, "A TERRA PAROU. VOCÊ NÃO.", RED, CREAM),
    (T_REW0, "CALMA. VOLTA A FITA.", TEAL, CREAM),
    (3.9, "A TERRA DÁ 1 VOLTA A CADA 24 HORAS", CREAM, INK),
    (6.6, "NO EQUADOR, O CHÃO CORRE A 1.670 KM/H", CREAM, INK),
    (9.2, "MAIS RÁPIDO QUE O SOM (1.235 KM/H)", GOLD, INK),
    (11.4, "VOCÊ NÃO SENTE: TUDO VAI JUNTO", CREAM, INK),
    (13.3, "E SE ELA PARASSE DE REPENTE?", TEAL, CREAM),
    (T_STOP, "O CHÃO PARA. O RESTO CONTINUA.", RED, CREAM),
    (16.5, "GENTE, CARRO, MAR E AR: TUDO PRO LESTE", CREAM, INK),
    (18.3, "SÓ FICA O QUE ESTÁ PRESO NA ROCHA", CREAM, INK),
    (20.3, "NOS POLOS? QUASE NADA ACONTECE", TEAL, CREAM),
    (T_REW1, "VOLTA A FITA DE NOVO.", TEAL, CREAM),
    (T_Y0, "E SE ELA FICASSE PARADA?", CREAM, INK),
    (T_ORB0 + 0.4, "6 MESES DE LUZ…", GOLD, INK),
    (29.5, "…E 6 MESES DE ESCURO", NIGHT, CREAM),
    (31.6, "UM DIA INTEIRO DURARIA 1 ANO", CREAM, INK),
    (T_GOOD, "BOA NOTÍCIA: ELA NÃO PARA DE REPENTE", TEAL, CREAM),
    (T_MOON, "A LUA FREIA A TERRA BEM DEVAGAR", CREAM, INK),
    (T_ANSWER, "PARANDO: VOCÊ VOARIA A 1.670 KM/H", RED, CREAM),
    (T_RELAX, "MAS RELAXA: SÃO 2 MS POR SÉCULO", TEAL, CREAM),
]
CUES = [(0.1, "squeak.wav", 0.7), (0.3, "slide-down.wav", 0.45), (T_REW0, "zip-up.wav", 0.6), (3.9, "ding.wav", 0.4),
        (6.6, "power-up.wav", 0.45), (9.2, "ding.wav", 0.45), (11.4, "sparkle.wav", 0.35), (13.3, "squeak.wav", 0.35),
        (T_STOP - 0.05, "squeak.wav", 0.8), (T_STOP + 0.1, "boing.wav", 0.6), (T_STOP + 0.5, "slide-down.wav", 0.55),
        (T_STOP + 1.3, "boing.wav", 0.4), (T_STOP + 2.0, "puff.wav", 0.5), (T_STOP + 2.8, "boing.wav", 0.35),
        (20.9, "ding.wav", 0.5), (T_REW1, "zip-up.wav", 0.6), (T_Y0, "puff.wav", 0.45), (T_ORB0 + 0.4, "sparkle.wav", 0.4),
        (29.5, "slide-down.wav", 0.35), (31.6, "ding.wav", 0.45), (T_GOOD, "power-up.wav", 0.55), (T_MOON, "puff.wav", 0.45),
        (T_ANSWER, "squeak.wav", 0.4), (T_RELAX, "ding.wav", 0.6), (T_RELAX + 0.2, "boing.wav", 0.35),
        (T_CARD, "sparkle.wav", 0.5)]


def kmh(v):
    return f"{hud.num(int(round(v / 10.0)) * 10)} KM/H"


def draw(d, t, row, L):
    hud.title(d, ("E SE A TERRA", "PARASSE DE GIRAR?"), size=70)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(RED, "1.670 KM/H PRO LESTE", "é como você voaria se ela parasse de repente"),
                                (GOLD, "1 DIA = 1 ANO", "se ficasse parada: 6 meses de luz, 6 de escuro"),
                                (TEAL, "PODE RELAXAR", "a Lua freia o giro só 2 ms por século")],
                 "PRÓXIMO: QUÃO LONGE FICA O ESPAÇO?", y0=1240)
        return
    sub = None
    if t < T_REW0 or (T_STOP <= t < T_POLE0):                      # the stop: the loose things keep their speed
        if t < 1.9 or T_STOP + 0.2 < t < T_STOP + 1.4:
            hud.tag(d, p["you"], "VOCÊ", 40)
        if 0.5 < t < T_REW0 or 18.3 < t < T_POLE0:
            hud.tag(d, p["house"], "PRESA NO CHÃO", 34, CREAM, INK)
        hud.counter(d, "VOCÊ: 1.670 KM/H", fill=RED, ink=CREAM)
        sub = "O CHÃO: 0 KM/H"
    elif t < T_SPIN:                                               # rewind
        hud.counter(d, "O CHÃO: 0 KM/H")
        sub = "REBOBINANDO…"
    elif t < T_STOP:                                               # the spin
        if row["front"] > 0.25 and 4.6 < t < 13.0:
            hud.tag(d, p["pin"], "VOCÊ ESTÁ AQUI", 34, a=int(255 * min(1.0, (row["front"] - 0.25) / 0.25)))
        fast = row["ground"] > 1235 and t >= 9.2
        hud.counter(d, f"VOCÊ ESTÁ A {kmh(row['ground'])}", fill=GOLD if fast else CREAM)
        sub = f"JÁ VIAJOU {hud.num(row['km'], 1)} KM PRO LESTE"
    elif t < T_POLE1:                                              # equator -> pole
        lat = row["lat"]
        v = 1670.0 * math.cos(math.radians(lat))
        if lat > 89:
            hud.tag(d, p["pole"], "POLO NORTE", 36, CREAM, INK)
        hud.counter(d, f"O CHÃO IA A {kmh(v)}", fill=TEAL if v < 100 else CREAM, ink=CREAM if v < 100 else INK)
        sub = f"LATITUDE {int(round(lat))}°"
    elif t < T_Y0:                                                 # second rewind
        hud.counter(d, "O CHÃO: 0 KM/H")
        sub = "REBOBINANDO…"
    elif t < T_GOOD:                                               # stays stopped: one day per year
        month = min(12, int(row["year"] * 12) + 1)
        lit = row["year"] < 0.5
        if t > T_Y0 + 0.5 and row["sun_front"] > -0.3 and t < 29.0:
            hud.tag(d, p["sun"], "SOL", 34, GOLD, INK, dy=-50)
        hud.counter(d, "1 DIA = 1 ANO", fill=GOLD if lit else NIGHT, ink=INK if lit else CREAM)
        sub = f"MÊS {month} DE 12: " + ("CLARO" if lit else "ESCURO")
    else:                                                          # it only slows down
        if t > T_MOON + 0.5:
            hud.tag(d, p["moon"], "LUA", 34, CREAM, INK, dy=-36)
        years = 100.0 * min(1.0, max(0.0, (t - T_MOON) / (T_RELAX - T_MOON)))
        if t < T_MOON:
            hud.counter(d, f"VOCÊ ESTÁ A {kmh(row['ground'])}")
            sub = "E NEM SENTE" if row["ground"] > 1600 else "VOLTANDO A GIRAR…"
        else:
            hud.counter(d, f"DIA MAIS LONGO: +{hud.num(years * 0.02, 1)} MS", fill=TEAL, ink=CREAM)
            sub = f"DAQUI A {int(round(years))} ANOS"
    if sub:
        hud.outlined(d, hud.W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
