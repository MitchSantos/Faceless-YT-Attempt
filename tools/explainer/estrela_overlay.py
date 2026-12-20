"""Captions, counters and sound for estrela.py.   python tools/explainer/estrela_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

The counter first rolls the distance up to 40 trilhões de km, then becomes TEMPO DE VIAGEM: the car's first 100
years, the light (4,2 anos), the probe (75 mil anos) and the car again, all the way to 45 milhões de anos.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

# keep in step with estrela.py
END = 46.0
T_PUSH0, T_PUSH1, T_GO, T_C1, T_WHITE = 7.4, 9.0, 8.0, 13.4, 12.9
T_OUT0, T_OUT1, T_L0, T_L1, T_P0, T_P1 = 14.4, 16.0, 16.8, 19.6, 21.6, 27.6
T_TR0, T_TR1, T_C2, T_C3, T_CARD = 28.9, 30.5, 30.2, 39.4, 41.0
KM = 40e12
SLATE = (74, 94, 128)
NEXT = "PRÓXIMO: VOCÊ SÓ USA 10% DO CÉREBRO?"

CAPS = [
    (-1.0, "BORA DE CARRO?", TEAL, CREAM),
    (2.5, "A ESTRELA MAIS PERTO DEPOIS DO SOL", CREAM, INK),
    (4.4, "PROXIMA CENTAURI: 4,2 ANOS-LUZ", GOLD, INK),
    (6.1, "SÃO ≈ 40 TRILHÕES DE KM", CREAM, INK),
    (T_GO, "A 100 KM/H, SEM NUNCA PARAR", TEAL, CREAM),
    (10.3, "O TEMPO VAI PASSANDO…", CREAM, INK),
    (T_C1, "100 ANOS E NEM SAIU DO LUGAR", RED, CREAM),
    (T_OUT0 + 0.9, "E SE FOSSE A LUZ?", GOLD, INK),
    (T_L1, "A LUZ CHEGA EM 4,2 ANOS", GOLD, INK),
    (T_P0 - 0.8, "A SONDA MAIS RÁPIDA: 61.000 KM/H", CREAM, INK),
    (24.4, "INDO PRA FORA DO SISTEMA SOLAR…", CREAM, INK),
    (T_P1, "A SONDA CHEGA EM ≈ 75 MIL ANOS", SLATE, CREAM),
    (T_TR0 + 0.2, "E VOCÊ? AINDA NA ESTRADA…", TEAL, CREAM),
    (T_C2 + 1.4, "TEMPO CADA VEZ MAIS ACELERADO…", CREAM, INK),
    (34.0, "OS DINOSSAUROS SUMIRAM", CREAM, INK),
    (35.6, "…HÁ ≈ 66 MILHÕES DE ANOS", GOLD, INK),
    (37.4, "E O CARRO QUASE LÁ…", CREAM, INK),
    (T_C3, "DE CARRO: ≈ 45 MILHÕES DE ANOS!", TEAL, CREAM),
]
CUES = [(0.05, "power-up.wav", 0.45), (0.5, "boing.wav", 0.4), (2.5, "sparkle.wav", 0.45), (4.4, "ding.wav", 0.45),
        (6.1, "puff.wav", 0.4), (T_PUSH0, "slide-down.wav", 0.35), (T_GO, "zip-up.wav", 0.5),
        (10.3, "squeak.wav", 0.3), (T_WHITE, "puff.wav", 0.5), (T_C1, "boing.wav", 0.5),
        (T_OUT0, "slide-down.wav", 0.4), (T_L0 - 0.7, "sparkle.wav", 0.5), (T_L0, "zip-up.wav", 0.6),
        (T_L1, "ding.wav", 0.7), (T_P0 - 1.0, "boing.wav", 0.45), (T_P0, "power-up.wav", 0.45),
        (T_P1, "ding.wav", 0.6), (T_TR0, "slide-down.wav", 0.4), (T_C2, "zip-up.wav", 0.45),
        (34.0, "squeak.wav", 0.35), (35.6, "puff.wav", 0.4), (T_C3, "ding.wav", 0.75), (T_C3 + 0.1, "sparkle.wav", 0.55),
        (T_C3 + 0.3, "boing.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)]

UNITS = ((1e12, "TRILHÃO", "TRILHÕES"), (1e9, "BILHÃO", "BILHÕES"), (1e6, "MILHÃO", "MILHÕES"), (1e3, "MIL", "MIL"))


def big(n):
    """1.234 -> '1.234'; 2,5 milhões -> '2,5 MILHÕES'; one decimal under 10 of a unit."""
    for v, one, many in UNITS[:3]:
        if n >= v:
            x = n / v
            if x < 10:
                x = math.floor(x * 10) / 10
                s = hud.num(x, 1).replace(",0", "")
            else:
                s = hud.num(math.floor(x))
            return f"{s} {one if s == '1' else many}"
    return hud.num(math.floor(n))


def years(y):
    if y < 1:
        dd = int(y * 365.25)
        return f"{dd} {'DIA' if dd == 1 else 'DIAS'}"
    if y < 1e6:
        return f"{hud.num(math.floor(y))} {'ANO' if int(y) == 1 else 'ANOS'}"
    return f"{big(y)} DE ANOS"


def draw(d, t, row, L):
    hud.title(d, ("DE CARRO ATÉ A", "ESTRELA MAIS PERTO?"), size=76, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(GOLD, "LUZ: 4,2 ANOS", "a estrela mais perto fica a ≈ 40 trilhões de km"),
                                (SLATE, "SONDA: ≈ 75 MIL ANOS", "a 61.000 km/h, a mais rápida saindo do Sistema Solar"),
                                (TEAL, "CARRO: ≈ 45 MILHÕES DE ANOS", "a 100 km/h, sem parar nem uma vez")],
                 NEXT, y0=1290)
        return

    def show(t0, t1, key, label, fill=TEAL, ink=CREAM, dy=-30, dx=0, size=34):
        if t0 <= t < t1 and p[key][1] > 0.25:
            a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
            pt = [p[key][0] + dx / W, p[key][1]]
            hud.tag(d, pt, label, size, fill, ink, dy=dy, a=a)
    show(-1, T_PUSH0, "you", "VOCÊ")
    show(2.5, T_PUSH0, "star", "PROXIMA CENTAURI", GOLD, INK)
    show(2.5, T_PUSH0, "earth", "TERRA", CREAM, INK)
    show(T_GO + 0.3, T_OUT0, "you", "VOCÊ: 100 KM/H")
    show(T_C1 + 0.2, T_OUT0 + 0.8, "carlow", "SÓ 0,0002% DO CAMINHO", RED, CREAM, dy=10)
    show(T_L0 - 0.6, T_L1, "bead", "LUZ: 300.000 KM/S", GOLD, INK)
    show(T_L1, T_TR0 + 0.4, "lfin", "4,2 ANOS", GOLD, INK, dx=-60)
    show(T_P0 - 0.9, T_P1, "probe", "SONDA: 61.000 KM/H", SLATE, CREAM)
    show(T_P1, T_TR0 + 0.4, "pfin", "75 MIL ANOS", SLATE, CREAM, dx=-60)
    show(T_OUT1, T_TR0 + 0.4, "you", "VOCÊ")
    show(T_TR1, T_C3, "you", "VOCÊ: 100 KM/H")
    show(T_C3 + 0.2, T_CARD, "you", "VOCÊ", dy=-40)
    hud.outlined(d, W // 2, 1812, "TAMANHOS E DISTÂNCIAS FORA DE ESCALA", 28, (255, 240, 220), a=210)

    def counter(text, sub, state):
        fill, ink = {"run": (RED, CREAM), "done": (TEAL, CREAM), "idle": (CREAM, INK), "gold": (GOLD, INK),
                     "slate": (SLATE, CREAM)}[state]
        hud.counter(d, text, fill=fill, ink=ink)
        hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))
    if t < T_GO - 0.5:
        k = hud.ease((t + 0.6) / 6.6)
        km = 10 ** (6 + (math.log10(KM) - 6) * k)
        counter(f"{big(km)} DE KM" if km >= 1e6 else f"{hud.num(km)} KM", "DISTÂNCIA ATÉ A ESTRELA", "idle")
    elif t < T_GO:
        counter("0 DIAS", "TEMPO DE VIAGEM · CARRO A 100 KM/H", "idle")
    elif t < T_OUT1:
        cy = row["cy"]
        counter(years(cy), "TEMPO DE VIAGEM · CARRO A 100 KM/H", "run" if t < T_C1 else "done")
    elif t < T_L1 + 1.0:
        ly = 4.2 * row["lu"]
        counter(f"{hud.num(math.floor(ly * 10) / 10, 1)} ANOS", "TEMPO DE VIAGEM · LUZ", "gold")
    elif t < T_P1 + 1.2:
        py = 75000 * row["pu"]
        counter(f"{hud.num(math.floor(py / 100) * 100)} ANOS", "TEMPO DE VIAGEM · SONDA", "slate")
    else:
        cy = row["cy"]
        counter(years(cy) if t < T_C3 else "≈ 45 MILHÕES DE ANOS", "TEMPO DE VIAGEM · CARRO A 100 KM/H",
                "run" if t < T_C3 else "done")


if __name__ == "__main__":
    hud.run(draw, CUES, END)
