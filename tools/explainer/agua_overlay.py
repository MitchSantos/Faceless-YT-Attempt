"""Captions, counters and sound for agua.py.   python tools/explainer/agua_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

# keep in step with agua.py
END, T_REW, T_FULL, T_SPIN0, T_SPIN1, T_PLUG, T_BALL = 45.0, 2.6, 4.1, 4.3, 9.9, 11.2, 17.0
T_F0, T_F1, T_S0, T_S1, T_ANS, T_OUT0, T_OUT1, T_CHEER, T_CARD = 24.8, 26.8, 29.9, 31.7, 33.6, 35.6, 37.6, 38.3, 40.0
T_THIN, T_SALT, T_ICE = 7.2, 21.0, 23.0
BLUE = (24, 120, 190)
CAPS = [
    (-0.4, "ISSO É TODA A ÁGUA DO PLANETA", BLUE, CREAM),
    (T_REW, "NÃO ACREDITA? VOLTA A FITA.", TEAL, CREAM),
    (T_SPIN0, "A ÁGUA COBRE CERCA DE 71% DA TERRA", CREAM, INK),
    (T_THIN, "MAS O MAR É SÓ UMA CASQUINHA FINA", CREAM, INK),
    (9.0, "FUNDURA MÉDIA: CERCA DE 3,7 KM", GOLD, INK),
    (10.5, "E SE A GENTE PUXAR A TAMPA?", TEAL, CREAM),
    (T_PLUG + 0.3, "MAR, GELO, RIOS, NUVENS: JUNTA TUDO", CREAM, INK),
    (14.6, "ATÉ A ÁGUA QUE ESTÁ NO SUBSOLO", CREAM, INK),
    (T_BALL, "DÁ UMA BOLA DE CERCA DE 1.385 KM", BLUE, CREAM),
    (19.1, "UM NONO DA LARGURA DA TERRA", CREAM, INK),
    (T_SALT, "CERCA DE 97% DISSO É ÁGUA SALGADA", CREAM, INK),
    (T_ICE, "DA ÁGUA DOCE, CERCA DE 69% É GELO", CREAM, INK),
    (T_F0, "A DOCE LÍQUIDA: UMA BOLA DE 273 KM", BLUE, CREAM),
    (27.5, "E QUASE TODA ELA ESTÁ NO SUBSOLO", CREAM, INK),
    (T_S0, "LAGOS E RIOS: UMA BOLINHA DE 56 KM", BLUE, CREAM),
    (T_ANS, "A ÁGUA FÁCIL DE USAR É ESSE PONTINHO", RED, CREAM),
    (T_OUT1 - 0.3, "DE LONGE, ELA NEM APARECE", CREAM, INK),
]
CUES = [(0.1, "sparkle.wav", 0.55), (0.4, "boing.wav", 0.4), (T_REW, "zip-up.wav", 0.6), (T_FULL - 0.1, "puff.wav", 0.4),
        (T_SPIN0, "ding.wav", 0.4), (T_THIN, "squeak.wav", 0.35), (9.0, "ding.wav", 0.45), (10.5, "squeak.wav", 0.4),
        (T_PLUG, "puff.wav", 0.7), (T_PLUG + 0.2, "slide-down.wav", 0.5), (T_PLUG + 0.85, "boing.wav", 0.35),
        (13.2, "power-up.wav", 0.45), (T_BALL, "ding.wav", 0.7), (T_BALL + 0.1, "sparkle.wav", 0.45),
        (19.1, "ding.wav", 0.4), (T_SALT, "squeak.wav", 0.35), (T_ICE, "ding.wav", 0.4), (T_F0, "puff.wav", 0.55),
        (T_F1 - 0.2, "boing.wav", 0.35), (27.5, "ding.wav", 0.4), (T_S0, "puff.wav", 0.45), (T_S1 - 0.1, "ding.wav", 0.5),
        (T_ANS, "power-up.wav", 0.55), (T_OUT0, "slide-down.wav", 0.45), (T_CHEER, "boing.wav", 0.4),
        (T_CHEER + 0.3, "ding.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)]


def pointer(d, pt, text, size=36, fill=BLUE, ink=CREAM, dy=-120, dx=0, gap=10, a=255):
    """A label on a short stalk, for things too small to carry a tag (pt = [x, y] in 0..1)."""
    if not pt or not (0.03 < pt[0] < 0.97 and 0.24 < pt[1] < 0.80) or a <= 0:
        return
    x, y = pt[0] * hud.W, pt[1] * hud.H
    cx, cy = x + dx, y + dy
    d.line((cx, cy, x, y - gap), fill=(38, 22, 12, a), width=11)
    d.line((cx, cy, x, y - gap), fill=fill + (a,), width=5)
    hud.chip(d, cx, cy, text, size, fill, ink, a, pad=(18, 10))


def fade(t, t0, t1=None, d=0.3):
    a = hud.ease((t - t0) / d)
    if t1 is not None:
        a *= 1 - hud.ease((t - t1) / d)
    return int(255 * max(0.0, min(1.0, a)))


def km(v):
    return f"{hud.num(int(round(v)))} KM"


def draw(d, t, row, L):
    hud.title(d, ("QUANTA ÁGUA", "EXISTE NA TERRA?"), size=76)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(BLUE, "BOLA DE 1.385 KM", "toda a água da Terra: mar, gelo, rios, nuvens"),
                                (GOLD, "BOLA DE 273 KM", "a água doce líquida (quase toda no subsolo)"),
                                (RED, "BOLINHA DE 56 KM", "lagos e rios: a água que a gente mais usa")],
                 "PRÓXIMO: 23 PESSOAS, DOIS ANIVERSÁRIOS IGUAIS?", y0=1120)
        return
    sub = None
    if t < T_REW:                                                  # hook
        if t < 2.0:
            hud.tag(d, p["you"], "VOCÊ", 40)
        pointer(d, p["ball_top"], "TODA A ÁGUA", 40, dy=-150, dx=150, a=fade(t, 0.0, T_REW - 0.2, 0.25) if t > 0.2 else 255)
        hud.counter(d, "BOLA DE 1.385 KM", fill=BLUE, ink=CREAM)
        sub = "A TERRA TEM 12.742 KM DE LARGURA"
    elif t < T_THIN:                                               # rewind, then the slow turn
        wet = 71.0 * row["cover"]
        hud.counter(d, f"{int(round(wet))}% COBERTO DE ÁGUA")
        sub = "REBOBINANDO…" if t < T_FULL else "OCEANOS, MARES, LAGOS, GELO"
    elif t < T_PLUG:                                               # a thin film
        hud.counter(d, "MAR: 3,7 KM DE FUNDURA", fill=GOLD)
        sub = "TERRA: 12.742 KM DE LARGURA"
        if t > 10.4 and row["front"] > 0.95:
            pointer(d, p["plug"], "TAMPA", 36, RED, CREAM, dy=-110, dx=-120, a=fade(t, 10.4))
    elif t < T_BALL:                                               # everything into one ball
        hud.counter(d, f"BOLA DE {km(row['diam'])}", fill=BLUE, ink=CREAM)
        sub = f"ÁGUA JUNTADA: {int(round(100 * row['share']))}%"
    elif t < T_F0:                                                 # the ball of all the water
        hud.counter(d, "BOLA DE 1.385 KM", fill=BLUE, ink=CREAM)
        if t < T_SALT:
            sub = "1,386 BILHÃO DE KM³ DE ÁGUA" if t < 19.1 else "TERRA: 12.742 KM  ·  BOLA: 1.385 KM"
        else:
            sub = "97% SALGADA  ·  3% DOCE" if t < T_ICE else "ÁGUA DOCE: 69% GELO, 30% SUBSOLO"
        pointer(d, p["ball_top"], "TODA A ÁGUA", 38, dy=-120, a=fade(t, 18.0))
    elif t < T_S0:                                                 # liquid fresh water
        v = 1385 + (273 - 1385) * row["f2"]
        hud.counter(d, f"BOLA DE {km(v)}" if row["f2"] < 0.999 else "ÁGUA DOCE LÍQUIDA: 273 KM", fill=BLUE, ink=CREAM)
        sub = "SUBSOLO, LAGOS, PÂNTANOS E RIOS"
        if row["lens"] < 600:
            pointer(d, p["ball_top"], "TODA A ÁGUA", 38, dy=-120, a=fade(t, 18.0, 27.9, 0.3))
        if row["f2"] > 0.9:
            near = row["lens"] < 600
            pointer(d, p["fresh"], "DOCE LÍQUIDA", 36, dy=150 if near else -210, dx=90 if near else 70,
                    gap=-52 if near else 10, a=fade(t, T_F1 - 0.2))
    else:                                                          # lakes and rivers, the answer, back out
        v = 273 + (56 - 273) * row["f3"]
        ans = t >= T_ANS
        label = "ÁGUA FÁCIL DE USAR: 56 KM" if ans else "LAGOS E RIOS: 56 KM" if row["f3"] >= 0.999 else f"BOLA DE {km(v)}"
        hud.counter(d, label, fill=RED if ans else BLUE, ink=CREAM)
        sub = "NUM PLANETA DE 12.742 KM" if ans else "A ÁGUA QUE A GENTE MAIS USA"
        zoomed = row["lens"] > 1200
        if zoomed and t < T_OUT0 + 0.5:
            pointer(d, p["fresh"], "DOCE LÍQUIDA: 273 KM", 34, dy=-250, dx=-40, a=fade(t, 29.5, T_OUT0 + 0.2))
            if row["f3"] > 0.9:
                pointer(d, p["speck"], "LAGOS E RIOS: 56 KM", 34, RED if ans else BLUE, CREAM, dy=190, dx=20, gap=-54,
                        a=fade(t, T_S1 - 0.2, T_OUT0 + 0.2))
        if t > T_OUT1 - 0.4:
            a = fade(t, T_OUT1 - 0.4)
            pointer(d, p["ball_top"], "TODA A ÁGUA", 36, dy=-150, dx=-150, a=a)
            pointer(d, p["speck"], "A QUE A GENTE USA", 36, RED, CREAM, dy=190, dx=190, gap=-14, a=a)
            if t > T_CHEER + 0.3:
                hud.tag(d, p["you"], "VOCÊ", 38)
    if sub:
        hud.outlined(d, hud.W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
