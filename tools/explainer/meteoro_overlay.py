"""Captions, tags, the altitude counter and gauge, the speed bars and sound for meteoro.py.

  python tools/explainer/meteoro_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: most shooting stars are bits of space dust about the size of a grain of sand, or smaller, hitting the air at
about 11 to 72 km/s and burning about 80 to 100 km up. They are not stars. Many happen every night; you see more
after midnight, far from city lights. Derived: at 72 km/s, 100 km take 100 / 72 = 1,39 s (about 1,4 s).
Rough comparison, labelled as such and kept out of the recap: a rifle bullet flies at about 1 km/s.
The counter is the example grain's altitude (labels.json "alt": 100 -> 80 km, in slow motion).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

# ---- keep in step with meteoro.py ----
END = 45.5
T_IN0, T_IN1 = 9.0, 11.4
T_OUT0, T_OUT1 = 14.4, 16.4
T_IN2, T_IN3 = 25.0, 27.4
T_PEEL0, T_PEEL1 = 29.8, 32.0
T_ANS = 34.6
T_WIDE0, T_WIDE1 = 36.0, 38.4
T_SHRINK, T_BURN = 36.2, 37.4
T_CARD = 40.5
T_ALT = 8.6                     # the altitude gauge comes in
T_SPD0, T_SPD1 = 16.6, 23.0     # the speed bars are shown
NEXT = "PRÓXIMO: POR QUE A LUA MOSTRA SEMPRE O MESMO LADO?"

CAPS = [
    (-1.0, "UMA ESTRELA CAINDO?", GOLD, INK),
    (2.2, "MAS NÃO É UMA ESTRELA!", RED, CREAM),
    (4.2, "VEIO DO ESPAÇO E BATEU NO AR"),
    (6.4, "DE QUE TAMANHO ELA É?", GOLD, INK),
    (T_ALT, "ELA BRILHA LÁ NO ALTO…"),
    (10.8, "A CERCA DE 80 A 100 KM DE ALTURA", TEAL, CREAM),
    (13.2, "E CHEGA RÁPIDO DEMAIS…"),
    (T_SPD0, "CERCA DE 11 A 72 KM POR SEGUNDO!", TEAL, CREAM),
    (18.9, "UMA BALA DE FUZIL: CERCA DE 1 KM/S"),
    (21.0, "A 72 KM/S: 100 KM EM 1,4 SEGUNDO"),
    (23.2, "ELA BATE NO AR E QUEIMA", RED, CREAM),
    (24.9, "O BRILHO PARECE GRANDE…"),
    (27.5, "MAS O QUE TEM LÁ DENTRO?", GOLD, INK),
    (T_PEEL0, "TIRANDO O BRILHO…"),
    (32.2, "É POEIRA DO ESPAÇO", TEAL, CREAM),
    (T_ANS, "DO TAMANHO DE UM GRÃO DE AREIA!", TEAL, CREAM),
    (36.6, "A MAIORIA É ASSIM, OU MENOR"),
    (38.6, "E CAEM MUITAS TODA NOITE", GOLD, INK),
]
CUES = [(0.0, "zip-up.wav", 0.5), (0.2, "sparkle.wav", 0.45), (2.2, "boing.wav", 0.4), (4.2, "puff.wav", 0.35),
        (6.4, "ding.wav", 0.45), (T_IN0, "zip-up.wav", 0.35), (T_ALT, "sparkle.wav", 0.3), (10.8, "ding.wav", 0.45),
        (13.2, "squeak.wav", 0.3), (T_SPD0, "power-up.wav", 0.55), (16.7, "boing.wav", 0.35), (18.9, "puff.wav", 0.35),
        (21.0, "zip-up.wav", 0.4), (23.2, "puff.wav", 0.45), (24.9, "slide-down.wav", 0.3), (27.5, "squeak.wav", 0.4),
        (T_PEEL0, "slide-down.wav", 0.4), (31.0, "sparkle.wav", 0.35), (32.2, "ding.wav", 0.5),
        (T_ANS, "power-up.wav", 0.6), (T_ANS + 0.1, "sparkle.wav", 0.55), (36.6, "squeak.wav", 0.3),
        (T_BURN - 0.1, "puff.wav", 0.45), (37.9, "zip-up.wav", 0.3), (38.6, "ding.wav", 0.45), (39.2, "zip-up.wav", 0.3),
        (40.3, "zip-up.wav", 0.25), (T_CARD, "sparkle.wav", 0.5), (41.7, "zip-up.wav", 0.2), (43.0, "zip-up.wav", 0.2),
        (44.2, "zip-up.wav", 0.18)]
# (from, to, point, label, fill, ink, dy, size)
TAGS = [(-1.0, 2.1, "you", "VOCÊ", TEAL, CREAM, -30, 40),
        (2.2, 6.2, "head", "ESTRELA CADENTE", CREAM, INK, 70, 34),
        (T_OUT1, 21.0, "you", "VOCÊ", TEAL, CREAM, -30, 36),
        (32.2, T_WIDE0 + 0.3, "grain", "GRÃO DE AREIA (AMPLIADO)", TEAL, CREAM, -70, 34),
        (38.6, T_CARD, "you", "VOCÊ", TEAL, CREAM, -30, 34)]


def fade(t, t0, t1, d=0.2):
    return hud.ease((t - t0) / d) * hud.ease((t1 - t) / d)


def gauge(d, alt, a):
    """Altitude gauge down the left edge: 0 to 120 km, the 80-100 km band where they burn, the grain's marker."""
    if a <= 0:
        return
    x, y0, y1, top = 78, 1420, 700, 120.0

    def Y(km):
        return y0 + (y1 - y0) * km / top
    d.rounded_rectangle((x - 18 + 4, y1 - 20 + 6, x + 18 + 4, y0 + 20 + 6), 18, fill=(20, 10, 4, int(a * 0.3)))
    d.rounded_rectangle((x - 18, y1 - 20, x + 18, y0 + 20), 18, fill=CREAM + (int(a * 0.92),), outline=(38, 22, 12, a),
                        width=4)
    d.rectangle((x - 12, Y(100), x + 12, Y(80)), fill=TEAL + (a,))
    for km in (0, 20, 40, 60, 80, 100, 120):
        d.line((x + 18, Y(km), x + 30, Y(km)), fill=(38, 22, 12, a), width=4)
        hud.outlined(d, x + 36, Y(km), f"{km}", 26, (255, 240, 220), a=a, anchor="lm")
    hud.outlined(d, x + 40, Y(90), "QUEIMAM AQUI", 26, (150, 240, 230), a=a, anchor="lm")
    hud.outlined(d, x, y1 - 52, "KM", 30, (255, 240, 220), a=a)
    if alt is not None:
        y = Y(alt)
        d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(255, 236, 190, a), outline=(38, 22, 12, a), width=3)
    hud.outlined(d, x + 36, y0 + 46, "VOCÊ: 0", 24, (150, 240, 230), a=a, anchor="lm")


def speed_bars(d, t, a):
    """Two bars on one scale (0 to 75 km/s): the grain's range, 11 to 72, and a rifle bullet, about 1."""
    if a <= 0:
        return
    x0, x1, y = 120, 960, 448
    d.rounded_rectangle((x0 - 30 + 5, y + 7, x1 + 30 + 5, y + 190 + 7), 26, fill=(20, 10, 4, int(a * 0.35)))
    d.rounded_rectangle((x0 - 30, y, x1 + 30, y + 190), 26, fill=CREAM + (int(a * 0.96),))
    bx0, bx1 = 330, x1 - 10

    def X(v):
        return bx0 + (bx1 - bx0) * v / 75.0
    g = hud.ease((t - T_SPD0 - 0.15) / 1.2)
    v = 11 + (72 - 11) * g
    d.text((x0, y + 58), "O GRÃO", font=hud.F(34), fill=INK + (a,), anchor="lm")
    d.rounded_rectangle((X(0), y + 40, X(75), y + 76), 18, fill=(226, 212, 186, a))
    d.rounded_rectangle((X(11), y + 40, max(X(v), X(11) + 36), y + 76), 18, fill=TEAL + (a,))
    d.text((X(11) + 14, y + 58), "11", font=hud.F(30), fill=CREAM + (a,), anchor="lm")
    if g > 0.05:
        d.text((X(v) - 14, y + 58), f"{int(round(v))} KM/S", font=hud.F(30), fill=CREAM + (a,), anchor="rm")
    k = hud.ease((t - 18.9) / 0.3)
    if k > 0:
        aa = int(a * k)
        d.text((x0, y + 132), "BALA", font=hud.F(34), fill=INK + (aa,), anchor="lm")
        d.rounded_rectangle((X(0), y + 114, X(75), y + 150), 18, fill=(226, 212, 186, aa))
        d.rounded_rectangle((X(0), y + 114, X(1) + 30, y + 150), 18, fill=GOLD + (aa,))
        d.text((X(1) + 48, y + 132), "CERCA DE 1 KM/S (FUZIL, APROX.)", font=hud.F(28), fill=INK + (aa,), anchor="lm")


def draw(d, t, row, L):
    hud.title(d, ("QUAL O TAMANHO DE UMA", "ESTRELA CADENTE?"), size=72, y=125)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    alt = row["alt"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "UM GRÃO DE AREIA, OU MENOR", "a maioria: poeira do espaço"),
                                (GOLD, "CERCA DE 11 A 72 KM/S", "queima a cerca de 80 a 100 km de altura"),
                                (RED, "NÃO SÃO ESTRELAS", "veja mais após a meia-noite, longe da cidade")],
                 NEXT, y0=1270)
        return
    for t0, t1, key, label, fill, ink, dy, size in TAGS:
        if t0 <= t < t1 and 0.25 < p[key][1] < 0.80:
            hud.tag(d, p[key], label, size, fill, ink, dy=dy, a=int(255 * fade(t, t0, t1)))
    gauge(d, alt if t < T_BURN else None, int(255 * fade(t, T_ALT, T_BURN + 0.6, 0.3)))
    speed_bars(d, t, int(255 * fade(t, T_SPD0, T_SPD1, 0.25)))
    if t < T_BURN - 0.05:
        hud.counter(d, f"ALTURA: {hud.num(alt, 1)} KM")
        hud.outlined(d, W // 2, 1736, "ESTE GRÃO, EM CÂMERA LENTA", 40, (255, 240, 220))
    else:
        hud.counter(d, "O GRÃO QUEIMOU A 80 KM", fill=TEAL, ink=CREAM, size=58)
        hud.outlined(d, W // 2, 1736, "QUEIMAM A CERCA DE 80 A 100 KM", 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
