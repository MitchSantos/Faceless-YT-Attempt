"""Captions, counters and sound for ossos.py.   python tools/explainer/ossos_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: a newborn has about 300 bones, many soft and in parts; as we grow, many fuse; an adult has 206. The smallest
bone is the stirrup (estribo), in the ear, about 3 mm. A baby's skull has soft gaps (moleiras).
The counter is a running tally that lands on 206 (adult) and about 300 (newborn).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, DIM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# keep in step with ossos.py
END = 45.5
T_IN0, T_CA0, T_CA1, T_TB0, T_CB0, T_CB1 = 2.7, 4.7, 10.3, 10.9, 13.2, 19.6
T_SOFT0, T_CR0, T_CR1, T_W0, T_G0, T_G1 = 20.6, 22.8, 24.4, 26.0, 27.4, 31.8
T_E0, T_LENS, T_RUL0, T_RUL1, T_B0, T_RW0, T_RW1 = 32.8, 33.6, 34.8, 35.8, 36.4, 37.6, 38.6
T_ANS, T_CARD = 38.8, 40.5
NEXT = "PRÓXIMO: QUAL A CHANCE DE GANHAR NA LOTERIA?"


def pass_time():
    """When the baby's tally passes 206 (same eased curve as the scene)."""
    def cc(x):
        return x * x * x * (x * (6 * x - 15) + 10)
    lo, hi = 0.0, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if cc(mid) * 300 < 206.5:
            lo = mid
        else:
            hi = mid
    return T_CB0 + lo * (T_CB1 - T_CB0)


T_PASS = pass_time()

CAPS = [
    (-1.0, "QUEM TEM MAIS OSSOS?", TEAL, CREAM),
    (T_IN0 + 0.1, "VAMOS CONTAR. PRIMEIRO, VOCÊ", CREAM, INK),
    (T_CA0 + 0.3, "CONTANDO OS OSSOS DE UM ADULTO…", CREAM, INK),
    (T_CA1 + 0.05, "UM ADULTO TEM 206 OSSOS", TEAL, CREAM),
    (T_TB0 + 0.4, "E O BEBÊ? ELE É BEM MENOR…", CREAM, INK),
    (T_CB0 + 0.1, "CONTANDO OS OSSOS DO BEBÊ…", CREAM, INK),
    (T_PASS, "JÁ PASSOU DO ADULTO!", GOLD, INK),
    (T_CB1 + 0.05, "CERCA DE 300 OSSOS!", TEAL, CREAM),
    (T_SOFT0, "MUITOS SÃO MOLES E EM PEDAÇOS", CREAM, INK),
    (T_CR0 + 0.2, "NA CABEÇA, ESPAÇOS MOLES…", CREAM, INK),
    (T_CR1 + 0.1, "SÃO AS MOLEIRAS", GOLD, INK),
    (T_W0 + 0.3, "E QUANDO O BEBÊ CRESCE…", CREAM, INK),
    (T_G0 + 0.8, "MUITOS OSSOS SE JUNTAM", TEAL, CREAM),
    (T_G1 - 0.8, "NO ADULTO: 206, COMO VOCÊ", CREAM, INK),
    (T_E0 + 0.1, "E O MENOR OSSO DE TODOS?", CREAM, INK),
    (T_LENS + 0.4, "FICA NO OUVIDO: O ESTRIBO", TEAL, CREAM),
    (T_RUL0 + 0.1, "ELE TEM CERCA DE 3 MM", GOLD, INK),
    (T_RW0 - 0.2, "DE VOLTA AO NASCIMENTO…", CREAM, INK),
    (T_ANS, "O BEBÊ GANHA: CERCA DE 300!", TEAL, CREAM),
]
# (from, to, point, label, fill, ink, dy, size)
TAGS = [(-1.0, T_IN0 + 0.3, "baby", "BEBÊ", CREAM, INK, -30, 38),
        (-1.0, T_IN0 + 0.3, "you", "VOCÊ", TEAL, CREAM, 0, 38),
        (T_SOFT0 + 0.3, T_CR0, "soft", "MOLE", (236, 150, 150), INK, 40, 32),
        (T_CR1 + 0.1, T_W0, "gap", "MOLEIRA", GOLD, INK, -40, 34),
        (T_W0 + 0.3, T_G0 + 0.8, "baby", "BEBÊ", CREAM, INK, -30, 36),
        (T_W0 + 0.3, T_G0 + 0.8, "you", "VOCÊ", TEAL, CREAM, 0, 36),
        (T_LENS + 0.4, T_B0, "lens", "ESTRIBO", TEAL, CREAM, -30, 34),
        (T_LENS + 0.6, T_B0, "lensLow", "AMPLIADO", CREAM, INK, 34, 28),
        (T_RUL0, T_B0, "ruler", "≈ 3 MM", GOLD, INK, -10, 32),
        (T_RW1 - 0.2, T_CARD, "baby", "BEBÊ", GOLD, INK, -30, 36),
        (T_RW1 - 0.2, T_CARD, "you", "VOCÊ", TEAL, CREAM, 0, 36)]


def cues(L):
    c = [(0.05, "sparkle.wav", 0.45), (0.5, "squeak.wav", 0.3), (T_IN0, "zip-up.wav", 0.4),
         (T_CA1, "ding.wav", 0.65), (T_TB0, "slide-down.wav", 0.35), (T_PASS, "power-up.wav", 0.5),
         (T_CB1, "ding.wav", 0.7), (T_CB1 + 0.05, "sparkle.wav", 0.4), (T_SOFT0 + 0.1, "squeak.wav", 0.45),
         (T_SOFT0 + 0.9, "squeak.wav", 0.35), (T_CR0, "zip-up.wav", 0.35), (T_CR1 + 0.1, "boing.wav", 0.4),
         (T_W0, "slide-down.wav", 0.3), (T_G0, "power-up.wav", 0.5), (T_G1 - 0.8, "ding.wav", 0.55),
         (T_E0, "zip-up.wav", 0.4), (T_LENS, "boing.wav", 0.4), (T_LENS + 0.4, "sparkle.wav", 0.45),
         (T_RUL0, "zip-up.wav", 0.3), (T_RUL1, "ding.wav", 0.55), (T_RW0, "slide-down.wav", 0.5),
         (T_ANS, "ding.wav", 0.7), (T_ANS + 0.05, "sparkle.wav", 0.5), (T_ANS + 0.1, "boing.wav", 0.35),
         (T_CARD, "sparkle.wav", 0.5)]
    rows = L["rows"]
    last = -1.0
    for a, b in zip(rows, rows[1:]):                       # soft ticks while the tallies run
        for key in ("adult", "baby"):
            if int(b[key] / 12) != int(a[key] / 12) and b["t"] < T_G1 and b["t"] - last > 0.12:
                c.append((b["t"], "puff.wav", 0.16))
                last = b["t"]
    return sorted(c)


def cell(d, cx, y, label, value, on, win=False):
    w, h = 400, 168
    fill = GOLD if win else (TEAL if on else CREAM)
    ink = INK if win else (CREAM if on else INK)
    sub = INK if win else (CREAM if on else DIM)
    b = (cx - w / 2, y - h / 2, cx + w / 2, y + h / 2)
    d.rounded_rectangle((b[0] + 5, b[1] + 7, b[2] + 5, b[3] + 7), 26, fill=(20, 10, 4, 90))
    d.rounded_rectangle(b, 26, fill=fill + (255,))
    d.text((cx, y - 44), label, font=hud.F(34), fill=sub + (255,), anchor="mm")
    fs = 74
    while d.textlength(value, font=hud.F(fs)) > w - 40:
        fs -= 2
    d.text((cx, y + 22), value, font=hud.F(fs), fill=ink + (255,), anchor="mm")


def draw(d, t, row, L):
    for yy in range(0, 300):                               # a soft dark band keeps the title calm
        a = int(110 * min(1.0, (300 - yy) / 150.0))
        d.line((0, yy, W, yy), fill=(30, 18, 10, a))
    hud.title(d, ("QUANTOS OSSOS", "UM BEBÊ TEM?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(GOLD, "BEBÊ: CERCA DE 300 OSSOS", "muitos são moles e em pedaços"),
                                (TEAL, "ADULTO: 206 OSSOS", "crescendo, muitos ossos se juntam"),
                                (RED, "O MENOR: O ESTRIBO", "fica no ouvido e tem cerca de 3 mm")],
                 NEXT, y0=1290)
        return
    for (t0, t1, key, label, fill, ink, dy, size) in TAGS:
        if t0 <= t < t1:
            a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
            pt = p[key]
            if key == "you":                               # beside the arrow, not over the title
                pt = [pt[0] - 0.13, pt[1]]
            hud.tag(d, pt, label, size, fill, ink, dy=dy, a=a)
    # the counter: BEBÊ | ADULTO
    g, b, ad = row["g"], row["baby"], row["adult"]
    if t < T_CB0:
        bv = "?"
    elif b >= 299.5 and (t < T_G0 or t >= T_RW1 - 0.05):
        bv = "≈ 300"
    else:
        bv = hud.num(round(b))
    av = "?" if t < T_CA0 else hud.num(round(ad))
    if T_G0 <= t < T_RW0:
        bl = "JÁ ADULTO" if g > 0.97 else "CRESCENDO…"
    else:
        bl = "BEBÊ"
    b_on = (T_CB0 <= t < T_CB1 + 1.2) or (T_G0 <= t < T_G1 + 0.4) or (T_RW0 <= t < T_ANS)
    a_on = T_CA0 <= t < T_CA1 + 1.2
    win = t >= T_ANS
    y = 1640
    cell(d, W / 2 - 215, y, bl, bv, b_on, win)
    cell(d, W / 2 + 215, y, "ADULTO", av, a_on)
    hud.outlined(d, W / 2, y, "×", 44, (255, 240, 220))
    if row["lens"] > 0.05 and t < T_B0:
        mm = row["mm"]
        text = "ESTRIBO: CERCA DE 3 MM" if mm > 2.99 else f"MEDINDO: {hud.num(mm, 1)} MM"
        hud.outlined(d, W / 2, 1782, text, 40, (255, 220, 140) if mm > 2.99 else (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, cues, END)
