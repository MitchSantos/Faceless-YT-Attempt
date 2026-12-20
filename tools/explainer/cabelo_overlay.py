"""Captions, counters and sound for cabelo.py.   python tools/explainer/cabelo_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: hair grows about 1 cm per month (about 12 cm per year); at that rate 80 years would be about 9,6 m (shown only
as "if it never stopped"); each hair grows for only about 2 to 7 years and then falls out, so for most people it
stops at about 1 m (some people much more); losing about 50 to 100 hairs a day is normal.
The counter is the hair length on screen (labels.json "len", metres). In the dream it is 12 cm x years; the sub line
always says it is the "never stops" case. In the real version it lands on "cerca de 1 m".
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

# ---- keep in step with cabelo.py ----
END = 45.5
T_RW0, T_RW1, T_GO = 2.4, 3.5, 3.7
T_FLOOR = 313 / 24                         # the locks touch the floor (cabelo.py I_FLOOR)
T_40, T_80 = 412 / 24, 562 / 24            # 40 and 80 years (cabelo.py I_40, I_80)
T_RR0, T_RR1, T_RG0, T_RG1 = 26.1, 27.3, 27.5, 30.4
T_FALL0, T_FALL1, T_NEW0, T_NEW1 = 30.9, 31.8, 32.3, 35.0
T_DROP = 36.9
T_ANS, T_CARD = 38.9, 40.5
NEXT = "PRÓXIMO: QUAL O TAMANHO DE UMA ESTRELA CADENTE?"

CAPS = [
    (-1.0, "80 ANOS SEM CORTAR DARIA ISSO?", GOLD, INK),
    (T_RW0, "VAMOS VER DO COMEÇO…", CREAM, INK),
    (T_GO + 0.3, "CRESCE CERCA DE 1 CM POR MÊS", CREAM, INK),
    (7.0, "CERCA DE 12 CM POR ANO", GOLD, INK),
    (9.7, "E VOCÊ NUNCA CORTA…", CREAM, INK),
    (T_FLOOR, "CHEGOU NO CHÃO!", TEAL, CREAM),
    (T_FLOOR + 2.2, "E CONTINUA CRESCENDO…", CREAM, INK),
    (T_40, "40 ANOS: CERCA DE 4,8 M", CREAM, INK),
    (19.6, "VIROU UMA PISCINA DE CABELO", CREAM, INK),
    (T_80, "80 ANOS: CERCA DE 9,6 M!", TEAL, CREAM),
    (T_80 + 1.2, "…SE ELE NUNCA PARASSE DE CRESCER", GOLD, INK),
    (T_RR0 + 0.2, "MAS NA VIDA REAL NÃO É ASSIM", RED, CREAM),
    (T_RG0 + 0.1, "CADA FIO CRESCE SÓ DE 2 A 7 ANOS", CREAM, INK),
    (T_FALL0, "…E DEPOIS CAI!", RED, CREAM),
    (T_NEW0 + 0.2, "E OUTRO NASCE NO LUGAR", TEAL, CREAM),
    (33.7, "PRA MAIORIA, PARA PERTO DE 1 M", GOLD, INK),
    (35.4, "EM ALGUMAS PESSOAS, BEM MAIS", CREAM, INK),
    (T_DROP, "PERDER 50 A 100 FIOS POR DIA É NORMAL", CREAM, INK),
    (T_ANS, "SEM CORTAR: CERCA DE 1 M, NÃO 9,6 M", TEAL, CREAM),
]
# (from, to, point, label, fill, ink, dy, size)
TAGS = [(-1.0, T_RW0 + 0.3, "you", "VOCÊ", TEAL, CREAM, -20, 40),
        (T_RG0 + 0.3, T_FALL0, "hl", "1 FIO", TEAL, CREAM, 40, 34),
        (T_FALL1 - 0.1, T_NEW0 + 1.2, "fio", "CAIU", RED, CREAM, -40, 36),
        (T_ANS, T_CARD, "you", "VOCÊ", TEAL, CREAM, -20, 38)]
CUES = [(0.05, "sparkle.wav", 0.45), (0.3, "boing.wav", 0.35), (T_RW0, "slide-down.wav", 0.5),
        (T_GO + 0.3, "zip-up.wav", 0.4), (7.0, "ding.wav", 0.5), (9.7, "squeak.wav", 0.35),
        (T_FLOOR, "boing.wav", 0.5), (T_FLOOR + 0.05, "ding.wav", 0.45), (T_FLOOR + 2.2, "zip-up.wav", 0.35),
        (T_40, "ding.wav", 0.5), (19.6, "puff.wav", 0.35), (T_80, "power-up.wav", 0.6), (T_80 + 0.1, "sparkle.wav", 0.5),
        (T_80 + 1.2, "squeak.wav", 0.35), (T_RR0, "slide-down.wav", 0.55), (T_RG0 + 0.1, "zip-up.wav", 0.4),
        (T_FALL0 + 0.6, "puff.wav", 0.55), (T_FALL0 + 0.62, "boing.wav", 0.3), (T_NEW0 + 0.2, "sparkle.wav", 0.45),
        (33.7, "ding.wav", 0.55), (35.4, "squeak.wav", 0.35), (T_DROP + 0.7, "puff.wav", 0.3),
        (T_DROP + 1.3, "puff.wav", 0.28), (T_DROP + 1.9, "puff.wav", 0.26), (T_ANS, "ding.wav", 0.7),
        (T_ANS + 0.05, "sparkle.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)]


def fade(t, t0, t1, d=0.2):
    return hud.ease((t - t0) / d) * hud.ease((t1 - t) / d)


def length_text(m):
    if m < 0.995:
        return f"{int(round(m * 100))} CM"
    return f"{hud.num(math.floor(m * 10 + 1e-6) / 10, 1)} M"


def draw(d, t, row, L):
    for yy in range(0, 300):                               # a soft dark band keeps the title calm
        a = int(100 * min(1.0, (300 - yy) / 150.0))
        d.line((0, yy, W, yy), fill=(30, 18, 10, a))
    hud.title(d, ("E SE VOCÊ NUNCA", "CORTASSE O CABELO?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "CERCA DE 1 CM POR MÊS", "cerca de 12 cm por ano"),
                                (GOLD, "9,6 M SÓ SE NUNCA PARASSE", "se crescesse 80 anos sem parar"),
                                (RED, "NA VIDA REAL: CERCA DE 1 M", "cada fio cresce de 2 a 7 anos e cai (alguns: bem mais)")],
                 NEXT, y0=1290)
        return
    for t0, t1, key, label, fill, ink, dy, size in TAGS:
        if t0 <= t < t1 and 0.2 < p[key][1] < 0.82:
            hud.tag(d, p[key], label, size, fill, ink, dy=dy, a=int(255 * fade(t, t0, t1)))
    m, ph, yrs = row["len"], row["phase"], row["years"]
    if ph in ("hook", "rewind"):
        hud.counter(d, "COMPRIMENTO: ?")
        sub = "SE VOCÊ NUNCA CORTASSE…"
    elif ph in ("dream", "rewind2"):
        top = ph == "dream" and yrs >= 79.99
        hud.counter(d, f"COMPRIMENTO: {length_text(m)}", fill=TEAL if top else CREAM, ink=CREAM if top else INK)
        if ph == "rewind2":
            sub = "VOLTANDO…"
        elif yrs < 1.0:
            mo = int(math.floor(yrs * 12 + 1e-6))
            sub = f"{mo} {'MÊS' if mo == 1 else 'MESES'}  ·  SE NUNCA PARASSE DE CRESCER"
        else:
            yr = int(math.floor(yrs + 1e-6))
            sub = f"{yr} {'ANO' if yr == 1 else 'ANOS'}  ·  SE NUNCA PARASSE DE CRESCER"
    else:
        done = t >= T_RG1 - 0.2
        hud.counter(d, "COMPRIMENTO: CERCA DE 1 M" if done else f"COMPRIMENTO: {length_text(m)}",
                    fill=GOLD if done else CREAM, ink=INK)
        sub = "NA VIDA REAL, PRA MAIORIA DAS PESSOAS"
    hud.outlined(d, W // 2, 1736, sub, 38, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
