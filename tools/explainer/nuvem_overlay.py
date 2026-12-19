"""Captions, counters and sound for nuvem.py.   python tools/explainer/nuvem_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

# keep in step with nuvem.py
END, T_DIM, T_ZOOM0, T_SINK, T_AIR, T_MERGE0, T_MERGE1, T_RAIN = 46.0, 3.4, 7.4, 12.8, 15.2, 17.6, 19.2, 19.5
T_PULL0, T_SCALE, T_LAND, T_J0, T_J1, T_BAL, T_LIFT, T_CARD = 21.2, 21.9, 23.5, 24.3, 25.1, 34.5, 37.6, 41.0
T_W, T_H = 4.6, 5.5                    # the two measures appear
BLUE = (52, 110, 168)
CAPS = [
    (0.2, "PARECE ALGODÃO FLUTUANDO…", CREAM, INK),
    (1.8, "…MAS PESA MAIS QUE ESSE ELEFANTE", RED, CREAM),
    (T_DIM, "UMA NUVEM COMUM DE TEMPO BOM:", CREAM, INK),
    (T_W, "1 KM DE LARGURA, 1 KM DE ALTURA…", CREAM, INK),
    (6.3, "…E 1 KM DE FUNDO: 1 KM³", TEAL, CREAM),
    (7.8, "ELA É FEITA DE GOTINHAS DE ÁGUA", CREAM, INK),
    (9.7, "SÓ 0,5 GRAMA DE ÁGUA EM CADA M³", BLUE, CREAM),
    (11.5, "CADA GOTINHA TEM UNS 0,02 MM", CREAM, INK),
    (13.2, "TÃO PEQUENA QUE QUASE NÃO CAI", CREAM, INK),
    (T_AIR, "E O AR QUENTE QUE SOBE SEGURA ELAS", GOLD, INK),
    (T_MERGE0, "MAS QUANDO AS GOTINHAS SE JUNTAM…", CREAM, INK),
    (T_RAIN, "…FICAM PESADAS E CAEM: É A CHUVA", BLUE, CREAM),
    (T_PULL0 + 0.3, "E A NUVEM INTEIRA, QUANTO PESA?", CREAM, INK),
    (T_LAND + 0.1, "DE UM LADO, A NUVEM.", CREAM, INK),
    (T_J0, "DO OUTRO, ELEFANTES DE 5 TONELADAS", CREAM, INK),
    (25.9, "2, 3, 4, 5… NEM MEXEU", CREAM, INK),
    (28.3, "10 ELEFANTES… NADA", CREAM, INK),
    (29.8, "MAIS ELEFANTES!", CREAM, INK),
    (31.15, "50 ELEFANTES: COMEÇOU A MEXER…", CREAM, INK),
    (32.9, "QUASE…", CREAM, INK),
    (T_BAL - 0.2, "EQUILIBROU: 100 ELEFANTES!", TEAL, CREAM),
    (36.1, "A NUVEM PESA 500 TONELADAS", TEAL, CREAM),
    (T_LIFT + 0.8, "E FLUTUA BEM EM CIMA DA SUA CABEÇA", RED, CREAM),
]
CUES = [(0.2, "sparkle.wav", 0.5), (1.8, "squeak.wav", 0.45), (T_DIM, "puff.wav", 0.35), (T_W, "ding.wav", 0.45),
        (T_H, "ding.wav", 0.45), (6.3, "power-up.wav", 0.5), (T_ZOOM0, "zip-up.wav", 0.4), (8.3, "puff.wav", 0.3),
        (8.9, "puff.wav", 0.3), (9.7, "ding.wav", 0.45), (13.2, "slide-down.wav", 0.3), (T_AIR, "zip-up.wav", 0.45),
        (T_MERGE0, "squeak.wav", 0.4), (T_MERGE1, "puff.wav", 0.4), (T_RAIN, "slide-down.wav", 0.5),
        (T_RAIN + 0.55, "puff.wav", 0.45), (T_RAIN + 1.1, "puff.wav", 0.4), (T_RAIN + 1.65, "puff.wav", 0.4),
        (T_SCALE, "zip-up.wav", 0.5), (T_LAND, "boing.wav", 0.55), (T_J0, "zip-up.wav", 0.45), (T_J1, "boing.wav", 0.5),
        (25.9, "puff.wav", 0.4), (26.6, "puff.wav", 0.4), (27.2, "puff.wav", 0.4), (27.7, "puff.wav", 0.4),
        (28.3, "boing.wav", 0.4), (29.1, "puff.wav", 0.45), (29.8, "puff.wav", 0.45), (30.45, "puff.wav", 0.45),
        (31.05, "puff.wav", 0.45), (31.6, "puff.wav", 0.45), (32.15, "puff.wav", 0.45), (32.7, "puff.wav", 0.45),
        (33.25, "puff.wav", 0.45), (33.8, "puff.wav", 0.45), (T_BAL - 0.2, "ding.wav", 0.7), (T_BAL, "sparkle.wav", 0.5),
        (36.1, "power-up.wav", 0.6), (T_LIFT, "zip-up.wav", 0.45), (T_LIFT + 0.35, "boing.wav", 0.55),
        (T_LIFT + 2.3, "squeak.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)]


def measure(d, a, b, text, alpha, vertical=False):
    """A measuring line between two projected points with a label on it."""
    x0, y0, x1, y1 = a[0] * hud.W, a[1] * hud.H, b[0] * hud.W, b[1] * hud.H
    if vertical:
        x1 = x0
    else:
        y1 = y0
    for w, col in ((14, (38, 22, 12, alpha)), (6, (255, 250, 240, alpha))):
        d.line((x0, y0, x1, y1), fill=col, width=w)
        for x, y in ((x0, y0), (x1, y1)):
            if vertical:
                d.line((x - 24, y, x + 24, y), fill=col, width=w)
            else:
                d.line((x, y - 24, x, y + 24), fill=col, width=w)
    hud.chip(d, (x0 + x1) / 2, (y0 + y1) / 2, text, 42, TEAL, CREAM, alpha, pad=(16, 9))


def draw(d, t, row, L):
    hud.title(d, ("QUANTO PESA", "UMA NUVEM?"), size=76, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]

    def fade(t0, t1, k=0.25):
        return int(255 * hud.ease((t - t0) / k) * hud.ease((t1 - t) / k)) if t0 < t < t1 else 0

    if fade(T_W, T_ZOOM0 + 0.2):
        measure(d, p["bw0"], p["bw1"], "1 KM", fade(T_W, T_ZOOM0 + 0.2))
    if fade(T_H, T_ZOOM0 + 0.2):
        measure(d, p["bh0"], p["bh1"], "1 KM", fade(T_H, T_ZOOM0 + 0.2), vertical=True)
    for name, text, t0, t1, fill, ink, size, dy in (
            ("ele", "ELEFANTE: 5 T", -1.0, T_DIM + 0.6, CREAM, INK, 36, -30),
            ("you", "VOCÊ", -1.0, 2.6, TEAL, CREAM, 38, -34),
            ("drops", "GOTINHAS", 9.0, 11.4, BLUE, CREAM, 34, -30),
            ("air", "AR QUENTE", T_AIR + 0.3, T_MERGE0, GOLD, INK, 32, 30),
            ("ele", "5 T", T_J1 + 0.1, 25.8, CREAM, INK, 34, -30),
            ("ctop", "NUVEM", T_LAND + 0.4, 25.8, CREAM, INK, 34, -30),
            ("stack", "100 ELEFANTES", T_BAL + 0.2, T_CARD, GOLD, INK, 36, -34),
            ("ctop", "500 T", 36.1, T_CARD, TEAL, CREAM, 40, -34),
            ("you", "VOCÊ", T_LIFT + 2.4, T_CARD, TEAL, CREAM, 30, -24)):
        a = fade(t0, t1)
        if a and p[name][1] > 0.215:
            hud.tag(d, p[name], text, size, fill, ink, dy=dy, a=a)
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "500 TONELADAS", "a água de uma nuvem fofa de 1 km³ (0,5 g por m³)"),
                                (GOLD, "= 100 ELEFANTES", "de 5 toneladas cada, flutuando sobre você"),
                                (BLUE, "POR QUE NÃO CAI?", "gotinhas minúsculas + ar quente subindo")],
                 "PRÓXIMO: COMO UM SURTO ZUMBI SE ESPALHA?", y0=1240)
        return
    fill, ink = CREAM, INK
    if t < T_DIM:
        main, sub = "PESO DA NUVEM: ???", "CHUTA AÍ: MAIS OU MENOS QUE 5 T?"
    elif t < T_ZOOM0 + 0.4:
        v = row["vol"]
        done = v >= 1e9 - 1
        main = f"VOLUME: {hud.num(1e9 if done else int(v))} M³"
        sub = "1 KM × 1 KM × 1 KM = 1 BILHÃO DE M³" if done else "1 KM × 1 KM × 1 KM"
        if done:
            fill, ink = TEAL, CREAM
    elif t < 11.5:
        main, sub = "ÁGUA: 0,5 G POR M³", "UMAS 10 GOTAS EM CADA METRO CÚBICO"
    elif t < T_PULL0 + 0.3:
        mm = row["mm"]
        big = mm >= 1.995
        main = ("GOTA: " if mm > 0.5 else "GOTINHA: ") + (f"{hud.num(mm, 2 if mm < 0.1 else 1)} MM" if not big else "2 MM")
        sub = ("CAI A MAIS DE 20 KM/H" if t >= T_RAIN else "CRESCENDO…" if t >= T_MERGE0 else
               "CAI A CERCA DE 1 CM POR SEGUNDO")
        if big:
            fill, ink = BLUE, CREAM
    else:
        n = row["n"]
        done = n >= 100 and t >= T_BAL - 0.2
        main = f"{n} ELEFANTE{'S' if n != 1 else ''} = {hud.num(5 * n)} T"
        sub = "NUVEM: 1 KM³ × 0,5 G POR M³ = 500 T" if t >= 36.1 else "CADA ELEFANTE: 5 TONELADAS"
        if done:
            fill, ink = TEAL, CREAM
    hud.counter(d, main, fill=fill, ink=ink)
    hud.outlined(d, hud.W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
