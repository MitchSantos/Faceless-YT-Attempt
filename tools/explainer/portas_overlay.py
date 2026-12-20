"""HUD for portas.py: title, captions, door chips, the 1,000-game tally, sound, recap card.

  python tools/explainer/portas_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, DIM, GOLD, INK, RED, TEAL, W  # noqa: E402

# keep in step with portas.py
T_REW, T_PICK, T_HOST, T_OPEN, T_ASK, T_SIM, T_WHY, T_PAIR, T_TAKE, T_FOLD, T_ANS, T_WIN, T_CARD = (
    2.6, 5.0, 6.6, 8.3, 10.6, 14.0, 25.5, 28.0, 31.0, 33.4, 36.5, 38.0, 41.5)
END = 46.5
T_TRAP, T_DONE = 12.4, 23.5
SLOT_OPENS = [15.08, 17.38, 19.2, 20.66, 21.94, 23.12]      # the host's door in each replayed game

CAPS = [
    (-1.0, "TROCAR DE PORTA DOBRA SUA CHANCE. SÉRIO.", TEAL, CREAM),
    (T_REW + 0.2, "DO COMEÇO: 3 PORTAS, 1 PRÊMIO, 2 BODES"),
    (T_PICK - 0.4, "VOCÊ ESCOLHE A PORTA 1"),
    (T_HOST, "O APRESENTADOR SABE ONDE ESTÁ O PRÊMIO", GOLD, INK),
    (T_OPEN + 0.5, "ELE SEMPRE ABRE UMA PORTA COM BODE"),
    (T_ASK, "E SEMPRE OFERECE: TROCA OU FICA?"),
    (T_TRAP, "PARECE 50/50. É A PEGADINHA.", RED, CREAM),
    (T_SIM, "TESTAMOS EM 1.000 JOGOS"),
    (T_DONE, "TROCAR GANHOU QUASE 2 EM CADA 3", TEAL, CREAM),
    (T_WHY, "POR QUÊ? SUA 1ª ESCOLHA ACERTA 1 EM 3"),
    (T_PAIR, "AS OUTRAS DUAS JUNTAS: 2 EM 3"),
    (T_TAKE, "O APRESENTADOR TIRA UM BODE DALI…", GOLD, INK),
    (T_FOLD, "…E OS 2/3 FICAM NUMA PORTA SÓ", TEAL, CREAM),
    (T_ANS, "ENTÃO TROQUE. SEMPRE."),
    (T_WIN + 0.7, "TROCAR GANHA 2 EM CADA 3 VEZES", TEAL, CREAM),
]
CUES = [(0.2, "sparkle.wav", 0.5), (T_REW, "zip-up.wav", 0.5), (T_PICK + 0.4, "boing.wav", 0.5),
        (T_HOST, "ding.wav", 0.5), (T_OPEN, "squeak.wav", 0.5), (T_OPEN + 0.7, "slide-down.wav", 0.55),
        (T_ASK, "ding.wav", 0.6), (T_TRAP, "puff.wav", 0.5), (T_SIM, "zip-up.wav", 0.6)] + [
        (s, "squeak.wav", 0.35) for s in SLOT_OPENS] + [
        (T_DONE, "ding.wav", 0.7), (T_WHY, "puff.wav", 0.4), (T_WHY + 0.6, "boing.wav", 0.4),
        (T_PAIR + 0.4, "boing.wav", 0.4), (T_TAKE + 0.4, "squeak.wav", 0.5), (T_FOLD, "zip-up.wav", 0.55),
        (T_ANS + 0.2, "boing.wav", 0.35), (T_WIN, "squeak.wav", 0.5), (T_WIN + 0.5, "power-up.wav", 0.7),
        (T_WIN + 0.7, "sparkle.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)]


def pop_chip(d, pt, text, t, t0, size=54, fill=CREAM, ink=INK, dy=0, t1=None):
    k = hud.ease((t - t0) / 0.25)
    if t1 is not None:
        k *= 1 - hud.ease((t - t1) / 0.25)
    if k > 0.01 and pt:
        hud.chip(d, pt[0] * W, pt[1] * hud.H + dy - int((1 - k) * 22), text, size, fill, ink, int(255 * k), pad=(20, 12))


def tally(d, t, row):
    """FICAR x TROCAR over the simulated games."""
    n, st, sw = row["n"], row["stay"], row["sw"]
    a = int(255 * hud.ease((t - T_SIM) / 0.3) * (1 - hud.ease((t - (T_WHY - 0.3)) / 0.3)))
    if a <= 0:
        return
    d.rounded_rectangle((70, 1466, W - 70, 1800), 30, fill=CREAM + (int(a * 0.96),))
    d.text((110, 1522), "QUEM GANHOU?", font=hud.F(40), fill=INK + (a,), anchor="lm")
    d.text((W - 110, 1522), f"JOGO {hud.num(n)} DE 1.000", font=hud.F(36), fill=DIM + (a,), anchor="rm")
    for i, (name, v, col) in enumerate((("FICAR", st, RED), ("TROCAR", sw, TEAL))):
        y = 1614 + i * 96
        d.text((110, y), name, font=hud.F(44), fill=col + (a,), anchor="lm")
        x0, x1 = 330, W - 250
        d.rounded_rectangle((x0, y - 24, x1, y + 24), 14, fill=(222, 206, 180, a))
        if v:
            d.rounded_rectangle((x0, y - 24, x0 + max(28, (x1 - x0) * v / 700), y + 24), 14, fill=col + (a,))
        d.text((W - 110, y), hud.num(v), font=hud.F(52), fill=INK + (a,), anchor="rm")


def draw(d, t, row, L):
    hud.title(d, ("3 PORTAS, 1 PRÊMIO:", "VOCÊ TROCA?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    prize, opened = row["prize"], row["open"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(RED, "FICAR: 1 EM 3", "a chance da 1ª escolha não muda (33,3%)"),
                                (TEAL, "TROCAR: 2 EM 3", "o dobro: 66,7%. Troque sempre"),
                                (GOLD, "E COM 100 PORTAS?", "ele abre 98 bodes. Aí você trocava, né?")],
                 "PRÓXIMO: QUANTO SANGUE SEU CORAÇÃO BOMBEIA?", y0=1240)
        return
    # who is who
    if t < 2.4 or T_PICK + 0.9 < t < T_HOST or T_ANS + 1.5 < t < T_WIN + 0.4:
        hud.tag(d, p["you"], "VOCÊ", 38, dy=-30)
    if T_HOST + 0.2 < t < T_OPEN + 0.4:
        hud.tag(d, p["host"], "APRESENTADOR", 30, GOLD, INK, dy=-26)
    # what the open doors show (not during the fast replay)
    if t < T_SIM or t >= T_WHY:
        for k in range(3):
            if opened[k] > 0.7:
                if k == prize:
                    hud.tag(d, p[f"in{k}"], "PRÊMIO", 34, GOLD, INK, dy=0)
                else:
                    hud.tag(d, p[f"in{k}"], "BODE", 32, CREAM, INK, dy=0)
    # the hook and the question: the two closed doors
    if t < T_REW:
        for k in (0, 1):
            pop_chip(d, p[f"low{k}"], "?", t, -1.0, 72, TEAL, CREAM, t1=T_REW - 0.3)
    if T_ASK <= t < T_SIM:
        pop_chip(d, p["top0"], "FICAR", t, T_ASK + 0.3, 46, CREAM, INK, dy=64, t1=T_SIM - 0.3)
        pop_chip(d, p["top1"], "TROCAR", t, T_ASK + 0.7, 46, TEAL, CREAM, dy=64, t1=T_SIM - 0.3)
    # the replay: who won each game shown
    if row["res"]:
        win = row["res"] == "T"
        hud.chip(d, W // 2, 470, "TROCAR GANHOU" if win else "FICAR GANHOU", 44, TEAL if win else RED, CREAM, pad=(22, 12))
    # the intuition: 1/3 on your door, 2/3 on the other two, folding onto the one left
    if T_WHY <= t < T_ANS + 0.4:
        pop_chip(d, p["top0"], "1/3", t, T_WHY + 0.6, 58, RED, CREAM, dy=-14, t1=T_ANS)
        pop_chip(d, p["bracket"], "2/3", t, T_PAIR + 0.4, 58, TEAL, CREAM, dy=-48, t1=T_ANS)
    # bottom: the number
    if t < T_PICK - 0.4:
        hud.counter(d, "FICAR OU TROCAR?")
    elif t < T_ASK:
        hud.counter(d, "CHANCE DE ACERTAR: 1 EM 3", sub="3 PORTAS, 1 PRÊMIO")
    elif t < T_SIM:
        trap = t >= T_TRAP
        hud.counter(d, "50%  E  50%?", sub="É O QUE QUASE TODO MUNDO RESPONDE",
                    fill=RED if trap else CREAM, ink=CREAM if trap else INK)
    elif t < T_WHY:
        tally(d, t, row)
    elif t < T_PAIR + 0.4:
        hud.counter(d, "FICAR: 33,3%", sub="1 PORTA EM 3")
    elif t < T_ANS:
        hud.counter(d, "FICAR 33,3%  ·  TROCAR 66,7%",
                    sub="SUA 1ª ESCOLHA CONTINUA COM 1/3" if t >= T_TAKE else "2 PORTAS EM 3", size=56)
    else:
        hud.counter(d, "TROCAR: 66,7%", sub="FICAR: 33,3%", fill=TEAL, ink=CREAM)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
