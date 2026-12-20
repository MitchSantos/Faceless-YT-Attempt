"""Captions, counters and sound for venus.py.   python tools/explainer/venus_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: one turn of Venus on itself takes about 243 Earth days, one trip around the Sun about 225, so its day
(one turn) is longer than its year; it turns backwards (the other way from the Earth), so the Sun rises in the
west there; the surface is about 465 °C, hotter than Mercury. The thermometer counter is the reading of the
clay thermometer as it climbs (it does not claim the ground was ever cooler).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# keep in step with venus.py
END = 45.5
T_R0, T_SLOW, T_YR, T_GO2, T_DAY = 0.6, 18.6, 22.0, 24.0, 27.0
T_CUT1, T_SUN0, T_SUN1, T_HOT0, T_HOT1 = 29.0, 29.4, 32.2, 32.2, 33.4
T_CUT2, T_CARD = 37.0, 40.5
T_WEST, T_MERC = 30.3, 35.3
D_SPIN, D_YEAR, HOT = 243, 225, 465
NEXT = "PRÓXIMO: QUANTAS MOLÉCULAS TEM NUM COPO D'ÁGUA?"
PALE = (240, 226, 190)

CAPS = [
    (-1.0, "QUAL ACABA PRIMEIRO: O DIA OU O ANO?", CREAM, INK),
    (2.6, "1 GIRO EM TORNO DE SI = 1 DIA", TEAL, CREAM),
    (5.0, "1 VOLTA EM TORNO DO SOL = 1 ANO", GOLD, INK),
    (7.6, "VÊNUS GIRA MUITO DEVAGAR…", CREAM, INK),
    (10.0, "…E AO CONTRÁRIO DA TERRA!", RED, CREAM),
    (12.6, "O ANO ESTÁ NA FRENTE…", CREAM, INK),
    (15.4, "QUEM CHEGA PRIMEIRO?", CREAM, INK),
    (T_SLOW + 0.2, "QUASE LÁ…", CREAM, INK),
    (T_YR, "1 ANO COMPLETO: CERCA DE 225 DIAS!", GOLD, INK),
    (T_GO2 - 0.3, "E O DIA AINDA NÃO ACABOU!", RED, CREAM),
    (T_DAY, "1 DIA: CERCA DE 243 DIAS DA TERRA", TEAL, CREAM),
    (T_CUT1, "E COMO ELA GIRA AO CONTRÁRIO…", CREAM, INK),
    (T_WEST, "LÁ O SOL NASCE NO OESTE!", GOLD, INK),
    (T_HOT0 - 0.2, "E O CHÃO? VAMOS MEDIR…", CREAM, INK),
    (T_HOT1, "CERCA DE 465 °C!", RED, CREAM),
    (T_MERC, "MAIS QUENTE ATÉ QUE MERCÚRIO", CREAM, INK),
    (T_CUT2, "SIM: 1 GIRO DURA MAIS QUE 1 ANO!", TEAL, CREAM),
]
CUES = [(0.1, "sparkle.wav", 0.45), (T_R0, "zip-up.wav", 0.4), (2.6, "ding.wav", 0.4), (5.0, "ding.wav", 0.4),
        (7.6, "puff.wav", 0.3), (10.0, "squeak.wav", 0.4), (12.6, "puff.wav", 0.3), (15.4, "puff.wav", 0.3),
        (T_SLOW + 0.2, "slide-down.wav", 0.3), (T_YR, "ding.wav", 0.65), (T_YR + 0.05, "boing.wav", 0.4),
        (T_GO2 - 0.3, "squeak.wav", 0.35), (T_GO2, "zip-up.wav", 0.4), (T_DAY, "power-up.wav", 0.6),
        (T_DAY + 0.05, "sparkle.wav", 0.45), (T_DAY + 0.55, "boing.wav", 0.35), (T_CUT1, "puff.wav", 0.45),
        (T_WEST, "sparkle.wav", 0.5), (T_HOT0, "zip-up.wav", 0.45), (T_HOT0 + 1.0, "boing.wav", 0.25),
        (T_HOT0 + 1.55, "boing.wav", 0.25), (T_HOT0 + 2.1, "boing.wav", 0.25), (T_HOT1, "ding.wav", 0.5), (T_MERC, "squeak.wav", 0.35),
        (T_CUT2, "puff.wav", 0.4), (T_CUT2 + 0.1, "ding.wav", 0.6), (T_CUT2 + 0.6, "boing.wav", 0.35),
        (T_CARD, "sparkle.wav", 0.5)]
# (from, to, point, label, fill, ink)
TAGS = [(-1.0, 2.5, "venus", "VÊNUS", PALE, INK), (-1.0, 2.5, "you", "VOCÊ", TEAL, CREAM),
        (2.7, 5.0, "dialD", "1 GIRO = 1 DIA", TEAL, CREAM),
        (5.1, 7.5, "dialA", "1 VOLTA NO SOL = 1 ANO", GOLD, INK), (5.1, 7.5, "sun", "SOL", GOLD, INK),
        (7.7, 12.5, "venus", "VÊNUS", PALE, INK),
        (T_CUT1 + 0.1, T_SUN0 + 1.0, "you2", "VOCÊ EM VÊNUS", TEAL, CREAM),
        (T_WEST + 0.2, T_HOT0, "hsun", "SOL", GOLD, INK)]


def fade(t, t0, t1, d=0.2):
    return hud.ease((t - t0) / d) * hud.ease((t1 - t) / d)


def spin_arrow(d, pt, fh, a):
    """A curved arrow under Venus: its front turns to the left (it spins clockwise seen from above)."""
    r = 0.50 / fh * H
    cx, cy = pt[0] * W, pt[1] * H + (0.65 / fh) * H                  # pt is 0.15 above the top of the ball
    rx, ry = 1.45 * r, 0.42 * r
    pts = [(cx + rx * math.cos(math.radians(u)), cy + 0.25 * r + ry * math.sin(math.radians(u))) for u in range(20, 166, 6)]
    for wdt, col in ((15, (38, 22, 12, a)), (8, RED + (a,))):
        d.line(pts, fill=col, width=wdt, joint="curve")
    x, y = pts[-1]
    tip = [(x - 26, y - 4), (x + 4, y - 22), (x + 8, y + 16)]
    d.polygon(tip, fill=RED + (a,), outline=(38, 22, 12, a), width=4)


def draw(d, t, row, L):
    hud.title(d, ("O DIA EM VÊNUS É", "MAIOR QUE O ANO?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    for (t0, t1, key, label, fill, ink) in TAGS:
        if t0 <= t < t1 and 0.235 < p[key][1] < 0.80:
            hud.tag(d, p[key], label, 34, fill, ink, dy=-30, a=int(255 * fade(t, t0, t1)))
    if 7.7 <= t < 12.5:
        spin_arrow(d, p["venus"], row["fh"], int(255 * fade(t, 7.7, 12.5)))
    orrery = t < T_CUT1 or t >= T_CUT2
    if orrery and t >= 7.6:                                        # the two dials' scores
        a = int(255 * min(1.0, hud.ease((t - 7.6) / 0.2)) * (1 - hud.ease((t - T_CARD + 0.2) / 0.2)))
        if t >= T_DAY:
            ld, la = "243 DIAS", "225 DIAS"
        else:
            ld, la = f"DIA {int(row['fd'] * 100)}%", f"ANO {int(row['fy'] * 100)}%"
        if a > 0:
            hud.tag(d, p["dialD"], ld, 36, TEAL, CREAM, dy=-30, a=a)
            hud.tag(d, p["dialA"], la, 36, GOLD, INK, dy=-30, a=a)
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "1 DIA: CERCA DE 243 DIAS", "é o tempo de Vênus dar 1 giro em torno de si"),
                                (GOLD, "1 ANO: CERCA DE 225 DIAS", "é o tempo de Vênus dar 1 volta em torno do Sol"),
                                (RED, "O SOL NASCE NO OESTE", "ela gira ao contrário; o chão tem cerca de 465 °C")],
                 NEXT, y0=1240)
        return
    fill, ink = CREAM, INK
    if t < T_CUT1:
        n = int(row["days"] + 1e-6)
        text = f"DIAS DA TERRA: {n}"
        if t >= T_DAY:
            fill, ink, sub = TEAL, CREAM, "1 DIA DE VÊNUS > 1 ANO DE VÊNUS"
        elif t >= T_YR:
            fill, sub = GOLD, f"ANO: 100%  ·  DIA: {int(row['fd'] * 100)}%"
        else:
            sub = f"ANO: {int(row['fy'] * 100)}%  ·  DIA: {int(row['fd'] * 100)}%"
    elif t < T_CUT2:
        if t < T_HOT0:
            fill, ink = TEAL, CREAM
            text, sub = "1 DIA = 243 DIAS DA TERRA", "1 ANO = 225 DIAS DA TERRA"
        else:
            v = row["temp"]
            fill, ink = (RED, CREAM) if v >= HOT else (CREAM, INK)
            text = f"TERMÔMETRO: {int(v)} °C"
            sub = "MAIS QUENTE QUE MERCÚRIO" if t >= T_MERC else ("NO CHÃO DE VÊNUS" if v >= HOT else "SUBINDO…")
    else:
        fill, ink = TEAL, CREAM
        text, sub = "DIA: 243  >  ANO: 225", "EM DIAS DA TERRA"
    hud.counter(d, text, fill=fill, ink=ink)
    hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
