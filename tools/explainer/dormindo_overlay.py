"""Captions, counters and sound for dormindo.py.   python tools/explainer/dormindo_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, TEAL  # noqa: E402

# ---- keep in step with dormindo.py ----
END, T_REW, T_START = 45.6, 2.4, 4.4
TIM = [(5.4, 6.4, 6.5, 10.2), (11.6, 12.5, 12.6, 15.0), (16.2, 17.1, 17.2, 19.6), (20.9, 21.7, 21.8, 23.4),
       (24.4, 25.1, 25.2, 26.3), (27.3, 28.0, 28.1, 29.1), (30.2, 30.9, 31.0, 32.0)]
T_ANS, T_THIRD, T_TIE, T_CARD = 33.6, 35.9, 38.0, 40.6
LIFE = 80
# the example routine: label, short label, hours per year, years doing it, chip colour, chip ink
ACTS = [
    ("DORMINDO", "SONO", 8 * 365, 80, (72, 92, 158), CREAM),
    ("TRABALHANDO", "TRABALHO", 8 * 5 * 48, 40, (196, 92, 60), CREAM),
    ("NO CELULAR", "CELULAR", 3 * 365, 70, (140, 84, 136), CREAM),
    ("COMENDO", "COMER", 1.5 * 365, 80, (112, 146, 92), CREAM),
    ("BANHO E BANHEIRO", "BANHO", 0.75 * 365, 80, (132, 172, 190), INK),
    ("ESCOLA E ESTUDO", "ESCOLA", 5 * 200, 14, (228, 170, 58), INK),
    ("NO TRÂNSITO", "TRÂNSITO", 1 * 5 * 48, 50, (92, 80, 76), CREAM),
]
HRS = [a[2] * a[3] for a in ACTS]
YRS = [h / 8760.0 for h in HRS]
TOTAL = sum(YRS)
FREE = LIFE - TOTAL


def r1(v):
    """One decimal, normal rounding (half up), as a Brazilian number."""
    return hud.num(math.floor(v * 10 + 0.5 + 1e-9) / 10.0, 1)


def anos(v):
    return f"{r1(v)} {'ANO' if v < 1.95 else 'ANOS'}"


S, W, C, E, B, X, T = range(7)
TAG_D = [(0, -26), (0, -26), (0, -26), (-30, -26), (0, -26), (0, -26), (0, -26)]     # label nudges (px)
CAPS = [
    (-1.0, "DE 80 ANOS, SÓ ISSO É TEMPO LIVRE?", GOLD, INK),
    (T_REW, "VAMOS CONTAR: 1 BLOCO = 1 ANO", TEAL, CREAM),
    (T_START, "80 BLOCOS = 80 ANOS DE VIDA", CREAM, INK),
    (TIM[S][0], "DORMINDO: 8 H POR DIA, A VIDA TODA", CREAM, INK),
    (TIM[S][3], f"DÁ {anos(YRS[S])} DE OLHO FECHADO", ACTS[S][4], CREAM),
    (TIM[W][0], "TRABALHO: 8 H POR DIA, 5 DIAS POR SEMANA", CREAM, INK),
    (13.4, "48 SEMANAS POR ANO, DURANTE 40 ANOS", CREAM, INK),
    (TIM[W][3], f"{hud.num(HRS[W])} HORAS: {anos(YRS[W])} SEM PARAR", ACTS[W][4], CREAM),
    (TIM[C][0], "CELULAR: SE FOR 3 H POR DIA…", CREAM, INK),
    (17.9, "…DOS 10 AOS 80 ANOS DE IDADE", CREAM, INK),
    (TIM[C][3], f"{anos(YRS[C])}: EMPATA COM O TRABALHO!", ACTS[C][4], CREAM),
    (TIM[E][0], "COMENDO: 1,5 H POR DIA, A VIDA TODA", CREAM, INK),
    (TIM[E][3], f"{anos(YRS[E])} INTEIROS SÓ MASTIGANDO", ACTS[E][4], CREAM),
    (TIM[B][0], "BANHO E BANHEIRO: 45 MIN POR DIA", CREAM, INK),
    (TIM[B][3], f"{anos(YRS[B])} DE PORTA FECHADA", ACTS[B][4], INK),
    (TIM[X][0], "ESCOLA: 5 H POR DIA, 200 DIAS POR ANO", CREAM, INK),
    (TIM[X][3] - 0.4, f"DURANTE 14 ANOS: DÁ {anos(YRS[X])}", ACTS[X][4], INK),
    (TIM[T][0], "TRÂNSITO: 1 H POR DIA, 240 DIAS POR ANO", CREAM, INK),
    (TIM[T][3] - 0.4, f"DURANTE 50 ANOS: DÁ {anos(YRS[T])}", ACTS[T][4], CREAM),
    (T_ANS, f"SOBROU ISSO: {anos(FREE)} LIVRES", TEAL, CREAM),
    (T_THIRD, "1/3 DA SUA VIDA É DORMINDO", ACTS[S][4], CREAM),
    (T_TIE, "E O CELULAR EMPATA COM O TRABALHO", ACTS[C][4], CREAM),
]
CUES = [(0.1, "sparkle.wav", 0.5), (T_REW + 0.1, "slide-down.wav", 0.55), (T_START - 0.1, "boing.wav", 0.45)]
for _j, (_j0, _j1, _w0, _w1) in enumerate(TIM):
    CUES += [(_j0, "boing.wav", 0.45), (_w0, "zip-up.wav", 0.4), (_w1 - 0.25, "puff.wav", 0.4), (_w1, "ding.wav", 0.55)]
CUES += [(8.3, "squeak.wav", 0.25), (T_ANS + 0.3, "boing.wav", 0.45), (T_ANS + 1.3, "power-up.wav", 0.6),
         (T_THIRD, "ding.wav", 0.6), (T_TIE, "ding.wav", 0.6), (T_TIE + 0.1, "boing.wav", 0.4),
         (T_CARD, "sparkle.wav", 0.5)]
CUES.sort()


def draw(d, t, row, L):
    hud.title(d, ("80 ANOS DE VIDA:", "PRA ONDE VAI O TEMPO?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]

    def fade(t0, t1, k=0.25):
        return int(255 * hud.ease((t - t0) / k) * hud.ease((t1 - t) / k)) if t0 < t < t1 else 0

    # a label on each finished chunk: the chart builds itself
    for j, a in enumerate(ACTS):
        al = fade(-1.0, T_REW + 0.2) if t < T_START else fade(TIM[j][3] + 0.05, T_CARD)
        if al:
            x, y = p[f"i{j}"]
            hud.tag(d, (x + TAG_D[j][0] / hud.W, y), f"{a[1]} {r1(YRS[j])}" if j < 4 else r1(YRS[j]),
                    30 if j < 4 else 28, a[4], a[5], dy=TAG_D[j][1], a=al)
    al = max(fade(-1.0, T_REW + 0.1), fade(T_ANS + 1.6, T_CARD))
    if al:
        hud.tag(d, p["free"], "LIVRE: ?" if t < T_START else f"LIVRE: {r1(FREE)}", 36, CREAM, INK, dy=120, a=al)
    al = fade(T_START, TIM[0][0] + 0.1)
    if al:
        hud.tag(d, p["you"], "VOCÊ", 38, dy=-30, a=al)

    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(ACTS[S][4], "1/3 DA VIDA DORMINDO", f"8 h por dia somam {r1(YRS[S])} anos em 80"),
                                (ACTS[C][4], "CELULAR = UM EMPREGO", f"3 h por dia dão {r1(YRS[C])} anos, igual ao trabalho"),
                                (TEAL, f"SOBRAM UNS {int(FREE + 0.5)} ANOS LIVRES", "nessa rotina de exemplo; a sua conta é outra")],
                 "PRÓXIMO: POR QUE O CÉU É AZUL?", y0=1300)
        return
    cur, n = row["cur"], row["counted"]
    if t < T_REW:
        hud.chip(d, hud.W // 2, 1540, "TEMPO LIVRE: ? ANOS", 46, GOLD, INK, pad=(26, 14), outline=INK)
    elif t >= T_ANS:
        hud.chip(d, hud.W // 2, 1540, f"LIVRE: {anos(FREE)}", 46, TEAL, CREAM, pad=(26, 14), outline=INK)
    elif cur >= 0:
        a = ACTS[cur]
        done = t >= TIM[cur][3]
        v = YRS[cur] if done else row["curv"]
        hud.chip(d, hud.W // 2, 1540, f"{a[0]}: {anos(v)}", 46, a[4], a[5], pad=(26, 14), outline=INK)
    hud.chip(d, hud.W // 2, 1650, f"ANOS CONTADOS: {r1(n)} DE {LIFE}", 58, CREAM, INK, pad=(34, 22), outline=INK)
    hud.outlined(d, hud.W // 2, 1746, "CONTA COM UMA ROTINA COMUM (EXEMPLO)", 36, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
