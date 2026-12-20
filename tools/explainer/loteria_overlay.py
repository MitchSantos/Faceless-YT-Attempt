"""HUD for loteria.py: title, captions, ball numbers, the combinations / tickets / years counter, sound, recap card.

  python tools/explainer/loteria_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

# keep in step with loteria.py
END = 46.0
T_D = (3.2, 5.0, 6.8, 8.6, 10.4, 12.2)
FLY = 0.8
T_SORT, T_SORT1 = 14.8, 16.2
T_YOURS = 20.0
T_LINE, T_LINE1 = 21.8, 28.4
T_WEEK, T_WEEK1 = 29.0, 34.0
T_ANS, T_ALG, T_YOU = 36.4, 38.0, 39.6
T_CARD = 41.0
DRAWN = (41, 7, 56, 22, 13, 38)
SORTED = sorted(DRAWN)
NEXT = "PRÓXIMO: QUÃO FINO É O AR QUE COBRE A TERRA?"

FACT = (60, 59, 58, 57, 56, 55)
PROD = [1]
for _f in FACT:
    PROD.append(PROD[-1] * _f)                     # 60, 3.540, 205.320, 11.703.240, 655.381.440, 36.045.979.200
GAMES = PROD[-1] // 720                            # 50.063.860
assert GAMES == 50_063_860
WEEKS_PER_YEAR = 365.25 / 7
YEARS = GAMES / WEEKS_PER_YEAR                     # about 959.500
T_DIV0, T_DIV1 = 17.0, 18.0                        # the counter divides by 720
T_BIL0, T_BIL1 = 22.2, 28.2                        # the ticket count
T_YR0, T_YR1 = 30.0, 33.2                          # the weeks go by

CAPS = [
    (0.0, "6 NÚMEROS DE 60", TEAL, CREAM),
    (1.5, "QUANTOS JOGOS DIFERENTES EXISTEM?"),
    (T_D[0], "1ª BOLA: 60 OPÇÕES"),
    (T_D[1], "2ª BOLA: SÓ SOBRAM 59"),
    (T_D[2], "CADA BOLA MULTIPLICA AS OPÇÕES"),
    (T_D[4] + FLY + 0.1, "JÁ PASSOU DE 600 MILHÕES…"),
    (T_D[5] + FLY + 0.1, "36 BILHÕES DE SEQUÊNCIAS!", GOLD, INK),
    (T_SORT - 0.2, "MAS A ORDEM NÃO IMPORTA"),
    (16.4, "6 BOLAS PODEM SAIR EM 720 ORDENS"),
    (T_DIV1, "÷ 720 = 50.063.860 JOGOS", TEAL, CREAM),
    (T_YOURS, "SEU BILHETE É SÓ 1 DELES"),
    (T_LINE, "IMAGINE UM BILHETE DE CADA JOGO"),
    (24.6, "MAIS DE 50 MILHÕES DE BILHETES…"),
    (26.8, "E SÓ 1 ACERTA OS 6 NÚMEROS", RED, CREAM),
    (T_WEEK + 0.2, "E JOGANDO 1 BILHETE POR SEMANA?"),
    (31.0, "TODA SEMANA, SEM FALTAR…"),
    (T_YR1, "EM MÉDIA: ≈ 960 MIL ANOS ESPERANDO", GOLD, INK),
    (35.0, "MAIS DE 10 MIL VIDAS DE 90 ANOS"),
    (T_ANS, "A CHANCE: 1 EM 50.063.860", TEAL, CREAM),
    (T_ALG, "DE VEZ EM QUANDO ALGUÉM GANHA…", GOLD, INK),
    (T_YOU, "…MAS RARAMENTE É VOCÊ"),
]
CUES = [(0.2, "sparkle.wav", 0.5)] + [(td - 0.3, "zip-up.wav", 0.35) for td in T_D] + [
    (td + FLY, "boing.wav", 0.45) for td in T_D] + [
    (T_D[5] + FLY + 0.1, "ding.wav", 0.6), (T_SORT, "slide-down.wav", 0.45), (16.4, "puff.wav", 0.45),
    (T_DIV1, "ding.wav", 0.7), (T_YOURS, "sparkle.wav", 0.45), (T_LINE, "zip-up.wav", 0.55),
    (26.8, "squeak.wav", 0.5), (T_WEEK, "slide-down.wav", 0.45)] + [
    (T_YR0 + k * 0.5, "squeak.wav", 0.2) for k in range(6)] + [
    (T_YR1, "ding.wav", 0.6), (35.0, "puff.wav", 0.4), (T_ANS, "ding.wav", 0.6), (T_ALG, "power-up.wav", 0.6),
    (T_ALG + 0.15, "sparkle.wav", 0.5), (T_YOU, "boing.wav", 0.45), (T_CARD, "sparkle.wav", 0.5)]


def combos(t):
    """(value, label, formula) for the combinations counter."""
    done = sum(1 for td in T_D if t >= td + FLY)
    v = PROD[done] if done else 0
    for j, td in enumerate(T_D):                   # ease up to the next product as each ball lands
        land = td + FLY
        if land <= t < land + 0.6:
            v = PROD[j] + (PROD[j + 1] - PROD[j]) * hud.ease((t - land) / 0.6) if j else PROD[1] * hud.ease((t - land) / 0.6)
    f = " × ".join(str(x) for x in FACT[:max(done, 1)])
    label = "SEQUÊNCIAS (COM ORDEM)"
    if t >= T_DIV0:
        k = hud.ease((t - T_DIV0) / (T_DIV1 - T_DIV0))
        v = PROD[6] / (1 + 719 * k)
        f = "60 × 59 × 58 × 57 × 56 × 55 ÷ 720"
        label = "COMBINAÇÕES"
    return int(round(v)), label, f


def draw(d, t, row, L):
    hud.title(d, ("QUAL A CHANCE DE", "GANHAR NA LOTERIA?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "1 EM 50.063.860", "a chance de 1 bilhete acertar os 6 números"),
                                (GOLD, "60×59×58×57×56×55 ÷ 720", "720: as ordens das mesmas 6 bolas"),
                                (RED, "≈ 960 MIL ANOS", "jogando 1 bilhete por semana, em média")],
                 NEXT, y0=1240)
        return
    # who is who
    if t < 2.8 or T_WEEK + 1.4 < t < T_WEEK + 3.0 or t >= T_YOU:
        hud.tag(d, p["you"], "VOCÊ", 38, dy=-30)
    if T_YOURS <= t < T_LINE + 0.6:
        a = int(255 * hud.ease((t - T_YOURS) / 0.25) * (1 - hud.ease((t - T_LINE) / 0.4)))
        hud.tag(d, p["ticket"], "SEU BILHETE", 32, TEAL, CREAM, dy=-150, a=a)
    # the numbers on the drawn balls
    if T_D[0] < t < T_LINE + 0.3:
        a = 255 if t < T_LINE else int(255 * (1 - (t - T_LINE) / 0.3))
        for j in range(6):
            land = T_D[j] + FLY
            if t >= land - 0.15:
                k = hud.ease((t - land + 0.15) / 0.25)
                pt = p[f"b{j}"]
                hud.chip(d, pt[0] * W, pt[1] * hud.H - 24, f"{DRAWN[j]:02d}", 30, CREAM, INK, int(a * k), pad=(9, 7))
    # bottom: the number
    if t < T_D[0]:
        hud.counter(d, "COMBINAÇÕES: ?", sub="6 NÚMEROS ENTRE 1 E 60")
    elif t < T_YOURS:
        v, label, f = combos(t)
        hud.outlined(d, W // 2, 1548, label, 38, (255, 240, 220))
        done = t >= T_DIV1
        hud.counter(d, hud.num(v), sub=f, fill=TEAL if done else CREAM, ink=CREAM if done else INK)
    elif t < T_LINE:
        hud.counter(d, "1 EM 50.063.860", sub="A CHANCE DO SEU BILHETE", fill=TEAL, ink=CREAM)
    elif t < T_YR0:
        k = min(1.0, max(0.0, (t - T_BIL0) / (T_BIL1 - T_BIL0))) ** 1.7
        n = int(round(GAMES * k))
        hud.outlined(d, W // 2, 1548, "BILHETES", 38, (255, 240, 220))
        hud.counter(d, hud.num(n), sub="1 PRA CADA JOGO POSSÍVEL")
    elif t < T_ANS:
        k = min(1.0, max(0.0, (t - T_YR0) / (T_YR1 - T_YR0))) ** 1.5
        weeks = int(round(GAMES * k))
        yrs = int(round(YEARS * k / 10000.0)) * 10000
        hot = k >= 1.0
        hud.outlined(d, W // 2, 1548, "1 BILHETE POR SEMANA", 38, (255, 240, 220))
        hud.counter(d, f"≈ {hud.num(yrs)} ANOS", sub=f"{hud.num(weeks)} SEMANAS", fill=GOLD if hot else CREAM, ink=INK)
    else:
        hud.counter(d, "1 EM 50.063.860", sub="CHANCE DE ACERTAR OS 6", fill=TEAL, ink=CREAM)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
