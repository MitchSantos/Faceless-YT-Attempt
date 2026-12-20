"""HUD for freio.py: title, captions, labels, the counter (metres with the eyes off the road, then speed), sound, card.

  python tools/explainer/freio_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

# ---- keep in step with freio.py ----
END = 46.0
T_BLIND, T_WIDE1 = 15.5, 17.8
T_GOLD0, T_GOLD1 = 19.8, 22.6
T_REW0, T_REW1, T_GO = 23.8, 25.2, 25.4
T_BALL0, T_BALL1, T_BRAKE, T_STOP = 27.2, 29.4, 28.45, 34.2
T_CLOSE1, T_ANS, T_ANS1, T_CARD = 37.4, 38.4, 40.4, 41.0
MPS100 = 100 / 3.6
V1 = 5 * MPS100 / T_BLIND
T_POST = [(k + 1) * MPS100 / V1 for k in range(5)]       # when the car passes each 1-second post
T_FIELD = 105.0 / V1                                      # when it passes the end of the field

CAPS = [
    (-1.0, "5 SEGUNDOS NA MENSAGEM…", GOLD, INK),
    (2.0, "QUANTO VOCÊ ANDA SEM VER A RUA?"),
    (4.6, "100 KM/H = 27,8 METROS POR SEGUNDO"),
    (7.6, "CADA SEGUNDO: +27,8 M ÀS CEGAS", RED, CREAM),
    (T_FIELD - 0.2, "JÁ PASSOU UM CAMPO DE FUTEBOL!", GOLD, INK),
    (T_BLIND, "5 SEGUNDOS = 139 M SEM OLHAR", RED, CREAM),
    (T_WIDE1, "MAIS QUE O CAMPO INTEIRO (105 M)"),
    (T_GOLD0 - 0.4, "E SE FOSSE A 50 KM/H?", GOLD, INK),
    (T_GOLD1, "AINDA ≈ 70 M ÀS CEGAS", GOLD, INK),
    (T_REW0, "AGORA DE OLHO NA RUA", TEAL, CREAM),
    (T_BALL0, "UMA BOLA NA RUA!", RED, CREAM),
    (T_BRAKE + 0.2, "VOCÊ VIU. DÁ TEMPO DE FREAR", TEAL, CREAM),
    (T_STOP, "PAROU BEM ANTES DA BOLA", TEAL, CREAM),
    (36.0, "O CELULAR PODE ESPERAR"),
    (T_ANS + 0.2, "NADA NO CELULAR VALE 139 M ÀS CEGAS", RED, CREAM),
]
CUES = [(0.1, "sparkle.wav", 0.5), (0.4, "squeak.wav", 0.35), (2.0, "boing.wav", 0.35), (4.6, "ding.wav", 0.5),
        *[(tp, "puff.wav", 0.45) for tp in T_POST],
        (T_FIELD - 0.2, "ding.wav", 0.55), (T_BLIND, "squeak.wav", 0.55), (T_BLIND + 0.15, "slide-down.wav", 0.45),
        (T_WIDE1, "boing.wav", 0.35), (T_GOLD0 - 0.4, "zip-up.wav", 0.5), (T_GOLD1, "ding.wav", 0.5),
        (T_REW0, "slide-down.wav", 0.5), (T_GO, "zip-up.wav", 0.45), (T_BALL0, "boing.wav", 0.55),
        (T_BALL0 + 0.6, "boing.wav", 0.35), (T_BRAKE, "squeak.wav", 0.6), (T_STOP, "ding.wav", 0.6),
        (36.0, "puff.wav", 0.35), (T_ANS, "power-up.wav", 0.6), (T_ANS + 0.2, "sparkle.wav", 0.5),
        (T_CARD, "sparkle.wav", 0.5)]
# (from, to, point, label, fill, ink, dy, size)
TAGS = [(-1.0, 3.4, "youSide", "VOCÊ", TEAL, CREAM, 0, 38),
        (-1.0, 3.4, "phone", "MENSAGEM NOVA", CREAM, INK, 150, 30),
        *[(tp, T_REW0, f"post{k + 1}", f"{k + 1} s", CREAM, INK, -16, 32) for k, tp in enumerate(T_POST)],
        (6.2, T_FIELD + 1.4, "fieldC", "CAMPO DE FUTEBOL: 105 M", GOLD, INK, 0, 32),
        (T_FIELD - 0.2, T_REW0, "fieldEnd", "105 M", GOLD, INK, 0, 32),
        (T_BLIND, T_REW0, "redEnd", "139 M", RED, CREAM, 36, 34),
        (T_GOLD1 - 0.3, T_REW0, "goldEnd", "70 M", GOLD, INK, 36, 32),
        (T_GO, T_BALL0, "you", "VOCÊ", TEAL, CREAM, -20, 32),
        (T_BALL0, 35.4, "ball", "BOLA!", RED, CREAM, -16, 32),
        (T_STOP, 36.6, "car", "PAROU", TEAL, CREAM, -40, 32),
        (T_ANS + 1.4, T_CARD, "redEnd", "139 M", RED, CREAM, 36, 34),
        (T_ANS1, T_CARD, "fieldC", "CAMPO: 105 M", GOLD, INK, 0, 30)]


def fade(t, t0, t1, d=0.2):
    return int(255 * max(0.0, min(1.0, hud.ease((t - t0) / d) * hud.ease((t1 - t) / d))))


def draw(d, t, row, L):
    hud.title(d, ("OLHAR O CELULAR", "A 100 KM/H?"), size=80, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(RED, "5 s NO CELULAR = 139 M ÀS CEGAS", "a 100 km/h o carro anda 27,8 m por segundo"),
                                (GOLD, "MAIS QUE UM CAMPO DE FUTEBOL", "o campo tem uns 105 m; a 50 km/h ainda são 70 m"),
                                (TEAL, "OLHO NA RUA, CELULAR DEPOIS", "quem vê o perigo a tempo consegue frear")],
                 "PRÓXIMO: QUANTOS BLOCOS TEM A GRANDE PIRÂMIDE?", y0=1240)
        return
    for (t0, t1, key, label, fill, ink, dy, size) in TAGS:
        if t0 <= t < t1 and p[key] and 0.25 < p[key][1] < 0.80:
            hud.tag(d, p[key], label, size, fill, ink, dy=dy, a=fade(t, t0, t1))
    blind, s1 = row["blind"], row["s1"]
    if t < T_GOLD0:
        done = blind >= 138.8
        hud.counter(d, f"METROS ÀS CEGAS: {round(blind)}", fill=RED if done else CREAM, ink=CREAM if done else INK)
        sub = f"OLHOS NO CELULAR: {hud.num(s1, 1)} s  ·  100 KM/H"
    elif t < T_REW0:
        g = row["gold"]
        hud.counter(d, f"A 50 KM/H: {round(g)} M ÀS CEGAS", fill=GOLD, ink=INK)
        sub = "5 s NO CELULAR  ·  13,9 M POR SEGUNDO"
    elif t < T_ANS:
        kmh = row["kmh"]
        hud.counter(d, f"VELOCIDADE: {round(kmh)} KM/H", fill=TEAL if t >= T_STOP else CREAM,
                    ink=CREAM if t >= T_STOP else INK)
        sub = "METROS ÀS CEGAS: 0  ·  OLHO NA RUA"
    else:
        hud.counter(d, "5 s NO CELULAR = 139 M", fill=RED, ink=CREAM)
        sub = "MAIS QUE UM CAMPO DE FUTEBOL"
    hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
