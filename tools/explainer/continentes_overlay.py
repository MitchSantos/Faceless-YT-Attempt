"""HUD for continentes.py: title, captions, tags, the timeline / months / years counter, sound, recap card.

Facts: the continents move about 2 to 5 cm per year; the Atlantic widens about 2,5 cm per year, about as fast as
your fingernails grow; South America and Africa started to split about 130 milhões de anos atrás; in an 80-year
life that is about 2 m (80 x 2,5 cm). The timeline number is read from the scene (it follows Africa's place).
    python tools/explainer/continentes_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

# ---- keep in step with continentes.py ----
END = 46.0
T_RW0, T_RW1, T_LAND, T_SPLIT = 0.3, 3.0, 3.5, 5.4
T_DR0, T_DR1 = 6.6, 18.6
T_CUT1, T_B0, T_B1 = 21.0, 22.0, 27.0
T_CUT2, T_L0, T_L1 = 30.6, 31.6, 36.0
T_CARD = 41.0
RATE_CM = 2.5
NEXT = "PRÓXIMO: EXPLOSÃO NO ESPAÇO FAZ BARULHO?"
SAND, LEAF, SEA = (196, 150, 86), (106, 132, 76), (60, 112, 150)

CAPS = [
    (-1.0, "PARECEM PEÇAS DE QUEBRA-CABEÇA"),
    (1.5, "ELAS JÁ FORAM JUNTAS?", GOLD, INK),
    (T_LAND, "SIM! HÁ CERCA DE 130 MILHÕES DE ANOS", TEAL, CREAM),
    (T_SPLIT, "AÍ COMEÇARAM A SE SEPARAR…"),
    (7.8, "E O ATLÂNTICO FOI SE ABRINDO NO MEIO"),
    (12.0, "BEM DEVAGARZINHO…"),
    (15.4, "ATÉ CHEGAR NO MAPA DE HOJE"),
    (19.0, "QUANTO ELAS SE AFASTAM POR ANO?", GOLD, INK),
    (T_CUT1, "DE PERTO, DURANTE 1 ANO…"),
    (23.6, "OLHE A COSTA… E A SUA UNHA"),
    (T_B1, "EM 1 ANO: CERCA DE 2,5 CM A MAIS", TEAL, CREAM),
    (28.6, "MAIS OU MENOS COMO A SUA UNHA CRESCE"),
    (T_CUT2, "E NUMA VIDA DE 80 ANOS?", GOLD, INK),
    (33.6, "VOCÊ VAI ENVELHECENDO…"),
    (36.3, "NA SUA VIDA: CERCA DE 2 M", GOLD, INK),
    (38.4, "SIM! ANDAM CERCA DE 2 A 5 CM POR ANO", TEAL, CREAM),
]
CUES = [(0.0, "zip-up.wav", 0.5), (0.25, "sparkle.wav", 0.4), (1.5, "squeak.wav", 0.35), (T_RW1 - 0.5, "slide-down.wav", 0.4),
        (T_LAND, "boing.wav", 0.6), (T_LAND + 0.1, "ding.wav", 0.55), (T_SPLIT, "squeak.wav", 0.45),
        (T_DR0, "slide-down.wav", 0.5), (7.8, "puff.wav", 0.35), (12.0, "squeak.wav", 0.25), (15.4, "puff.wav", 0.3),
        (T_DR1, "ding.wav", 0.6), (19.0, "squeak.wav", 0.4), (T_CUT1, "puff.wav", 0.45)] + [
    (T_B0 + (T_B1 - T_B0) * k / 12, "squeak.wav", 0.15) for k in range(1, 12)] + [
    (T_B1, "ding.wav", 0.65), (T_B1 + 0.1, "sparkle.wav", 0.45), (28.6, "boing.wav", 0.4), (T_CUT2, "puff.wav", 0.45),
    (T_L0, "zip-up.wav", 0.4), (33.6, "slide-down.wav", 0.35), (36.3, "ding.wav", 0.7), (36.4, "power-up.wav", 0.5),
    (38.4, "sparkle.wav", 0.55), (T_CARD, "sparkle.wav", 0.5)]


def fade(t, t0, t1, d=0.3):
    return int(255 * max(0.0, min(1.0, hud.ease((t - t0) / d) * hud.ease((t1 - t) / d))))


def cm_txt(cm):
    if cm >= 99.5:
        return f"{hud.num(cm / 100, 1)} M"
    return f"{hud.num(cm, 1)} CM" if cm < 10 else f"{hud.num(round(cm))} CM"


def draw(d, t, row, L):
    hud.title(d, ("OS CONTINENTES", "ESTÃO SE MEXENDO?"), size=74, y=122)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "CERCA DE 130 MILHÕES DE ANOS", "quando a América do Sul e a África começaram a se separar"),
                                (GOLD, "CERCA DE 2,5 CM POR ANO", "o Atlântico alarga, mais ou menos como a sua unha cresce"),
                                (RED, "CERCA DE 2 M NA SUA VIDA", "em 80 anos; os continentes andam cerca de 2 a 5 cm por ano")],
                 NEXT, y0=1240)
        return
    # ---- tags ----
    if t < T_CUT1:
        a = fade(t, -1.0, T_LAND + 0.2)
        if a:
            hud.tag(d, p["youSide"], "VOCÊ", 38, dy=0, a=a)
        a = fade(t, -1.0, 9.0)
        hud.tag(d, p["sa"], "AMÉRICA DO SUL", 30, LEAF, CREAM, dy=-20, a=a)
        hud.tag(d, p["africa"], "ÁFRICA", 30, SAND, INK, dy=-20, a=a)
        if t > 9.6:
            hud.tag(d, p["gap"], "ATLÂNTICO", 32, SEA, CREAM, dy=0, a=fade(t, 9.6, T_CUT1 + 1))
    elif t < T_CUT2:
        hud.tag(d, p["coastTag"], "ÁFRICA", 32, SAND, INK, dy=-20, a=fade(t, T_CUT1 + 0.2, T_CUT2 + 1))
        hud.tag(d, p["seaB"], "ATLÂNTICO", 30, SEA, CREAM, dy=-10, a=fade(t, T_CUT1 + 0.4, T_CUT2 + 1))
        hud.tag(d, p["finger"], "SUA UNHA", 32, TEAL, CREAM, dy=-40, a=fade(t, T_CUT1 + 0.6, T_CUT2 + 1))
        if t >= T_B1:
            hud.tag(d, p["coastEdge"], "+2,5 CM", 30, CREAM, INK, dy=0, a=fade(t, T_B1, T_CUT2 + 1))
            hud.tag(d, p["nailTip"], "+2,5 CM", 30, CREAM, INK, dy=-46, a=fade(t, T_B1, T_CUT2 + 1))
    else:
        hud.tag(d, p["youSide"], "VOCÊ", 38, dy=0, a=fade(t, T_CUT2 + 0.2, T_L0 + 1.6))
        if t >= T_L1:
            hud.tag(d, p["poleTop"], "2 M", 38, TEAL, CREAM, dy=-36, a=fade(t, T_L1, T_CARD + 1))
    # ---- counter ----
    if t < T_CUT1:
        n = int(round(row["ago"]))
        hud.outlined(d, W // 2, 1548, "LINHA DO TEMPO", 38, (255, 240, 220))
        if n <= 0:
            hud.counter(d, "HOJE", sub="O MAPA DE HOJE" if t >= T_DR1 else None, fill=TEAL if t >= T_DR1 else CREAM,
                        ink=CREAM if t >= T_DR1 else INK)
        else:
            txt = "HÁ 1 MILHÃO DE ANOS" if n == 1 else f"HÁ {hud.num(n)} MILHÕES DE ANOS"
            sub = "JUNTAS" if n >= 130 and t >= T_LAND - 0.3 else ("SE SEPARANDO" if t >= T_SPLIT else None)
            hud.counter(d, txt, sub=sub, fill=GOLD if n >= 130 else CREAM, ink=INK)
    elif t < T_CUT2:
        m = row["months"]
        mi = int(m + 1e-6)
        cm = RATE_CM * (12 if m >= 11.999 else mi) / 12.0
        done = m >= 11.999
        hud.outlined(d, W // 2, 1548, "DE PERTO", 38, (255, 240, 220))
        main = "1 ANO" if done else ("1 MÊS" if mi == 1 else f"{mi} MESES")
        hud.counter(d, main, sub=f"ATLÂNTICO: +{hud.num(cm, 1)} CM", fill=TEAL if done else CREAM,
                    ink=CREAM if done else INK)
    else:
        y = row["years"]
        yi = int(round(y)) if y > 79.5 else int(y)
        cm = RATE_CM * yi
        done = y >= 79.999
        hud.outlined(d, W // 2, 1548, "SUA VIDA", 38, (255, 240, 220))
        main = "1 ANO" if yi == 1 else f"{yi} ANOS"
        sub = "ATLÂNTICO: CERCA DE 2 M A MAIS" if done else f"ATLÂNTICO: +{cm_txt(cm)}"
        hud.counter(d, main, sub=sub, fill=GOLD if done else CREAM, ink=INK)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
