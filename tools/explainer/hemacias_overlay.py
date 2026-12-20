"""Captions, counters and sound for hemacias.py.   python tools/explainer/hemacias_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: about 2 million new red blood cells (hemácias) a second, made in the bone marrow; each lives about 120 days;
about 25 trillion in the body, most of all your cells; they carry oxygen. The counter is 2 million x the video's
own clock (it starts at 0:00), so every reading is what that rate gives for the time shown.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# keep in step with hemacias.py
END = 45.5
PER_SEC = 2_000_000
T_FILL0, T_FILL_DT = 17.0, 0.14
T_AGE0, T_AGE1, T_DIE, T_NEW = 21.6, 24.0, 24.1, 24.5
T_SEC0, T_SEC1 = 35.4, 36.4               # the "1 second" check on the counter
T_ANS, T_CARD = 37.4, 40.5
O2 = (150, 196, 226)
NEXT = "PRÓXIMO: DÁ PRA VER A MURALHA DA CHINA DO ESPAÇO?"

CAPS = [
    (-1.0, "SEUS OSSOS FAZEM ISSO AGORA MESMO", TEAL, CREAM),
    (2.4, "QUANTAS POR SEGUNDO?", GOLD, INK),
    (4.6, "ESSES DISCOS SÃO HEMÁCIAS", RED, CREAM),
    (6.6, "OS GLÓBULOS VERMELHOS DO SANGUE", CREAM, INK),
    (9.4, "NASCEM NA MEDULA, DENTRO DO OSSO", CREAM, INK),
    (13.6, "ELAS LEVAM OXIGÊNIO PELO CORPO", RED, CREAM),
    (17.2, "SÃO CERCA DE 25 TRILHÕES EM VOCÊ", TEAL, CREAM),
    (19.3, "A MAIORIA DE TODAS AS SUAS CÉLULAS", CREAM, INK),
    (21.2, "CADA UMA VIVE CERCA DE 120 DIAS", RED, CREAM),
    (T_NEW + 0.1, "DEPOIS, UMA NOVA TOMA O LUGAR", CREAM, INK),
    (26.6, "POR ISSO A MEDULA NUNCA PARA", GOLD, INK),
    (29.6, "ESTE CONTADOR COMEÇOU NO 0:00", CREAM, INK),
    (32.2, "MAIS OU MENOS O QUE VOCÊ JÁ FEZ", CREAM, INK),
    (34.8, "OLHA SÓ 1 SEGUNDO DO CONTADOR", GOLD, INK),
    (T_ANS, "CERCA DE 2 MILHÕES POR SEGUNDO!", TEAL, CREAM),
    (39.0, "SÓ DE HEMÁCIAS, A VIDA TODA", CREAM, INK),
]
# (from, to, point, label, fill, ink, dy)
TAGS = [(-1.0, 2.3, "you", "VOCÊ", TEAL, CREAM, -34), (-1.0, 2.3, "boneSide", "OSSO", CREAM, INK, 0),
        (2.6, 6.2, "you", "VOCÊ", TEAL, CREAM, -34),
        (9.6, 11.8, "marrow", "MEDULA ÓSSEA", RED, CREAM, 0),
        (14.0, 15.6, "lung", "PULMÃO", CREAM, INK, -34), (14.3, 15.6, "o2", "OXIGÊNIO", O2, INK, 0),
        (17.6, 19.2, "rackL", "HEMÁCIAS", RED, CREAM, -30), (19.3, 21.0, "rackR", "OUTRAS CÉLULAS", CREAM, INK, -30),
        (17.4, 21.0, "you", "VOCÊ", TEAL, CREAM, -34),
        (T_ANS, T_CARD, "you", "VOCÊ", TEAL, CREAM, -34)]


def cues(L):
    c = [(0.05, "zip-up.wav", 0.45), (0.15, "sparkle.wav", 0.45), (0.35, "boing.wav", 0.35), (2.4, "squeak.wav", 0.4),
         (4.6, "ding.wav", 0.45), (8.4, "zip-up.wav", 0.4), (9.4, "sparkle.wav", 0.4), (11.9, "slide-down.wav", 0.35),
         (13.6, "ding.wav", 0.45), (15.4, "slide-down.wav", 0.3), (17.2, "ding.wav", 0.5), (19.3, "squeak.wav", 0.35),
         (21.2, "zip-up.wav", 0.45), (T_DIE, "puff.wav", 0.55), (T_NEW, "sparkle.wav", 0.5), (T_NEW + 0.05, "boing.wav", 0.35),
         (26.2, "slide-down.wav", 0.3), (26.6, "ding.wav", 0.45), (29.6, "squeak.wav", 0.35), (32.2, "sparkle.wav", 0.35),
         (34.8, "squeak.wav", 0.4), (T_SEC0, "zip-up.wav", 0.5), (T_SEC1, "ding.wav", 0.6),
         (T_ANS, "power-up.wav", 0.6), (T_ANS + 0.1, "sparkle.wav", 0.5), (T_ANS + 0.2, "boing.wav", 0.35),
         (39.0, "ding.wav", 0.45), (T_CARD, "sparkle.wav", 0.5)]
    for j in range(12):                                   # each token popping into the rack
        if j % 2 == 0:
            c.append((T_FILL0 + j * T_FILL_DT, "boing.wav", 0.18))
    return sorted(c)


def made(t):
    return int(PER_SEC * max(t, 0.0) + 1e-6)


def draw(d, t, row, L):
    hud.title(d, ("QUANTAS CÉLULAS VOCÊ", "FAZ POR SEGUNDO?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "CERCA DE 2 MILHÕES POR SEGUNDO", "hemácias novas, feitas na medula dos ossos"),
                                (RED, "CERCA DE 25 TRILHÕES EM VOCÊ", "a maioria de todas as suas células"),
                                (GOLD, "CADA UMA VIVE CERCA DE 120 DIAS", "e leva oxigênio pelo corpo todo")],
                 NEXT, y0=1300)
        return
    for (t0, t1, key, label, fill, ink, dy) in TAGS:
        if t0 <= t < t1:
            a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
            hud.tag(d, p[key], label, 34, fill, ink, dy=dy, a=a)
    # the hero disc's age (a time-lapse, labelled as one)
    if T_AGE0 - 0.4 <= t < 26.2:
        a = int(255 * hud.ease((t - T_AGE0 + 0.4) / 0.2) * hud.ease((26.2 - t) / 0.2))
        if t < T_NEW:
            n = int(row["days"] + 1e-6)
            txt, fill, ink = f"IDADE: {n} DIA{'S' if n != 1 else ''}", (RED if n >= 120 else CREAM), (CREAM if n >= 120 else INK)
        else:
            txt, fill, ink = "NOVA: 0 DIAS", TEAL, CREAM
        hud.tag(d, p["hero"], txt, 34, fill, ink, dy=-30, a=a)
        if T_AGE0 <= t < T_AGE1 + 0.3:
            hud.outlined(d, p["hero"][0] * W, p["hero"][1] * H - 96, "ACELERADO »»", 30, (255, 236, 200), a=a)
    # the counter and the clock
    landed = T_ANS <= t < T_CARD
    hud.counter(d, f"HEMÁCIAS NOVAS: {hud.num(made(t))}", fill=TEAL if landed else CREAM,
                ink=CREAM if landed else INK, size=56)
    hud.outlined(d, W // 2, 1736, f"TEMPO: {hud.mmss(t)}", 44, (255, 240, 220))
    hi = (29.6 <= t < 34.8)
    if hi:                                                 # point at the counter while the captions talk about it
        k = hud.ease((t - 29.6) / 0.3) * hud.ease((34.8 - t) / 0.3)
        hud.outlined(d, W // 2, 1548, "▼", 46, GOLD, a=int(255 * k))
    if T_SEC0 - 0.3 <= t < T_ANS:                          # 1 second, read off the counter itself
        u = min(max((t - T_SEC0) / (T_SEC1 - T_SEC0), 0.0), 1.0)
        a = int(255 * hud.ease((t - T_SEC0 + 0.3) / 0.25) * hud.ease((T_ANS - t) / 0.25))
        done = t >= T_SEC1
        hud.chip(d, W // 2, 1532, f"EM 1 SEGUNDO: +{hud.num(int(PER_SEC * u))}", 40, TEAL if done else GOLD,
                 CREAM if done else INK, a, pad=(22, 12))


if __name__ == "__main__":
    hud.run(draw, cues, END)
