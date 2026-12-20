"""Captions, counters and sound for copo.py.   python tools/explainer/copo_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: a 250 ml glass of water holds about 8 x 10^24 molecules (8 followed by 24 zeros). All the oceans hold about
1,3 billion km3 of water, about 5 x 10^21 glasses of 250 ml. So one glass holds about 1,600 times more molecules
than there are glasses of water in all the oceans (8 / 5 x 1,000). The "on screen" counter counts the model
molecules inside the picture (labels.json "vis"); the cup counters count the model cups that have landed.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

# keep in step with copo.py
END = 45.0
T_Z0, T_Z1 = 6.0, 9.4
T_C0, T_C1 = 13.5, 19.0
T_P0, T_P1 = 21.0, 23.8
T_O0, T_O1 = 24.5, 30.0
T_W0, T_W1 = 31.6, 33.6
T_ANS = 37.8
T_E0, T_E1 = 37.6, 39.6
T_CARD = 40.0
T_ZEROS, T_DIV = 33.8, 35.4           # "3 zeros a mais", then the ratio counter runs to 1.600
T_R1 = 37.4

BLUE = (30, 110, 175)
NEXT = "PRÓXIMO: COMO A INTERNET ATRAVESSA O OCEANO?"
MOLS = "8 × 10²⁴"
CUPS = "5 × 10²¹"
CAPS = [
    (-1.0, "MAIS MOLÉCULAS AQUI OU COPOS ALI?", TEAL, CREAM),
    (2.4, "ESVAZIAR O MAR, COPO POR COPO?", CREAM, INK),
    (4.3, "UM COPO: 250 ML DE ÁGUA", GOLD, INK),
    (T_Z0, "AGORA, BEM DE PERTO…", CREAM, INK),
    (T_Z1 + 0.1, "A ÁGUA É FEITA DE MOLÉCULAS", CREAM, INK),
    (11.4, "CADA UMA: 1 OXIGÊNIO E 2 HIDROGÊNIOS", CREAM, INK),
    (T_C0, "QUANTAS CABEM NUM COPO?", TEAL, CREAM),
    (T_C1, "CERCA DE 8 SEGUIDO DE 24 ZEROS!", TEAL, CREAM),
    (T_P0 + 0.2, "E O MAR? QUANTOS COPOS ELE ENCHE?", CREAM, INK),
    (T_P1, "OCEANOS: CERCA DE 1,3 BILHÃO DE KM³", CREAM, INK),
    (T_O1, "CERCA DE 5 SEGUIDO DE 21 ZEROS", BLUE, CREAM),
    (T_W0 + 0.2, "MOLÉCULAS NO COPO × COPOS NO MAR", CREAM, INK),
    (T_ZEROS, "24 ZEROS CONTRA 21: 3 A MAIS…", CREAM, INK),
    (T_DIV, "8 ÷ 5 × 1.000 = 1.600", GOLD, INK),
    (T_ANS, "O COPO GANHA: CERCA DE 1.600 VEZES", TEAL, CREAM),
]


def cues(L):
    rows = L["rows"]
    c = [(0.05, "sparkle.wav", 0.45), (0.25, "boing.wav", 0.35)]
    prev = rows[0]["shore"]
    for j, r in enumerate(rows):                                   # a soft puff for every cup that lands
        if r["shore"] > prev and j / 24 < 4.0:
            c.append((j / 24 - 0.05, "puff.wav", 0.28))
        prev = r["shore"]
    c += [(2.4, "squeak.wav", 0.35), (4.3, "ding.wav", 0.45), (T_Z0, "zip-up.wav", 0.5),
          (T_Z1 - 1.2, "sparkle.wav", 0.4), (T_Z1 + 0.1, "ding.wav", 0.45), (11.4, "squeak.wav", 0.3),
          (T_C0, "power-up.wav", 0.55), (T_C1, "ding.wav", 0.7), (T_C1 + 0.05, "sparkle.wav", 0.45),
          (T_P0, "slide-down.wav", 0.45), (T_P1, "ding.wav", 0.4), (T_O0, "power-up.wav", 0.45)]
    t = T_O0 + 0.3
    while t < T_O1:                                                # cups splashing in, faster and faster
        c.append((t, "puff.wav", 0.22))
        t += 0.42 - 0.25 * (t - T_O0) / (T_O1 - T_O0)
    c += [(T_O1, "ding.wav", 0.7), (T_O1 + 0.05, "sparkle.wav", 0.4), (T_W0, "zip-up.wav", 0.45),
          (T_ZEROS, "squeak.wav", 0.35), (T_DIV, "power-up.wav", 0.5), (T_ANS, "ding.wav", 0.75),
          (T_ANS + 0.05, "sparkle.wav", 0.5), (T_ANS + 0.4, "boing.wav", 0.45), (T_CARD, "sparkle.wav", 0.5)]
    return sorted(c)


def fade(t, t0, t1, d=0.2):
    return int(255 * hud.ease((t - t0) / d) * hud.ease((t1 - t) / d))


def pointer(d, pt, text, size=36, fill=TEAL, ink=CREAM, dx=0, dy=-120, gap=10, a=255):
    """A label on a short stalk (pt = [x, y] in 0..1)."""
    if not pt or not (0.03 < pt[0] < 0.97 and 0.23 < pt[1] < 0.80) or a <= 0:
        return
    x, y = pt[0] * W, pt[1] * hud.H
    cx, cy = x + dx, y + dy
    d.line((cx, cy, x, y - gap), fill=(38, 22, 12, a), width=11)
    d.line((cx, cy, x, y - gap), fill=fill + (a,), width=5)
    hud.chip(d, cx, cy, text, size, fill, ink, a, pad=(18, 10))


def big(lead, zeros_f):
    """lead x 10^zeros_f written out in full (3 significant digits, then zeros), Brazilian dots."""
    e = math.log10(lead) + zeros_f
    ie = int(math.floor(e))
    if ie < 2:
        n = int(round(10 ** e))
    else:
        n = int(round(10 ** (e - ie + 2))) * 10 ** (ie - 2)
    return f"{n:,}".replace(",", ".")


def draw(d, t, row, L):
    for y in range(0, 300):                                        # a soft dark band keeps the title calm
        a = int(110 * min(1.0, (300 - y) / 150.0))
        d.line((0, y, W, y), fill=(30, 18, 10, a))
    hud.title(d, ("QUANTAS MOLÉCULAS TEM", "NUM COPO D'ÁGUA?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, f"COPO: CERCA DE {MOLS}", "moléculas em 250 ml (8 seguido de 24 zeros)"),
                                (BLUE, f"MAR: CERCA DE {CUPS}", "copos de água em 1,3 bilhão de km³ de oceano"),
                                (GOLD, "CERCA DE 1.600 VEZES", "mais moléculas num copo que copos no mar")],
                 NEXT, y0=1270)
        return

    # ---- labels in the scene ----
    if t < T_Z0 + 0.4:
        a = fade(t, -1.0, T_Z0 + 0.3)
        hud.tag(d, p["you"], "VOCÊ", 40, a=a) if t < 2.3 else None
        pointer(d, p["cup"], "AQUI", 38, TEAL, CREAM, dx=150, dy=-110, a=a)
        pointer(d, p["seafar"], "ALI", 38, BLUE, CREAM, dx=0, dy=-90, a=a)
    if 11.4 <= t < T_C0 + 0.8:
        a = fade(t, 11.6, T_C0 + 0.8)
        pointer(d, p["hero"], "OXIGÊNIO", 34, RED, CREAM, dx=-170, dy=-150, gap=40, a=a)
        pointer(d, p["heroH"], "HIDROGÊNIO", 34, CREAM, INK, dx=170, dy=190, gap=-36, a=a)
    if T_W1 - 0.2 <= t < T_E0 + 0.3:
        a = fade(t, T_W1 - 0.2, T_E0 + 0.3)
        pointer(d, p["cup"], f"AQUI: {MOLS}", 34, TEAL, CREAM, dx=150, dy=-120, a=a)
        pointer(d, p["seafar"], f"ALI: {CUPS}", 34, BLUE, CREAM, dx=0, dy=-90, a=a)
    if t >= T_E1 - 0.3:
        hud.tag(d, p["you"], "VOCÊ", 40, a=fade(t, T_E1 - 0.3, T_CARD + 1))

    # ---- the number at the bottom ----
    sub = None
    if t < 4.3:
        n = row["shore"]
        hud.counter(d, f"COPOS CHEIOS: {n}")
        sub = "QUANTOS COPOS O MAR ENCHERIA?"
    elif t < T_Z1 - 1.0 or (t < T_C0 and row["vis"] == 0):
        hud.counter(d, "1 COPO = 250 ML", fill=GOLD)
        sub = "QUANTAS MOLÉCULAS TEM AQUI?"
    elif t < T_C0:
        hud.counter(d, f"MOLÉCULAS NA TELA: {row['vis']}")
        sub = "E ISSO É SÓ UM PEDACINHO DO COPO"
    elif t < T_P0 + 0.6:
        k = hud.ease((t - T_C0) / (T_C1 - T_C0)) ** 1.6
        done = t >= T_C1
        hud.counter(d, big(8, 24) if done else big(8 * k + 1 * (1 - k), 24 * k), fill=TEAL if done else CREAM,
                    ink=CREAM if done else INK)
        sub = f"MOLÉCULAS NO COPO: CERCA DE {MOLS}" if done else "MOLÉCULAS NO COPO"
    elif t < T_W0 + 0.4:
        if t < T_O0:
            hud.counter(d, "COPOS NO OCEANO: ?")
            sub = "COPOS DE 250 ML"
        else:
            k = hud.ease((t - T_O0) / (T_O1 - T_O0)) ** 1.6
            done = t >= T_O1
            hud.counter(d, big(5, 21) if done else big(5 * k + 1 * (1 - k), 21 * k), fill=BLUE if done else CREAM,
                        ink=CREAM if done else INK)
            sub = f"COPOS NO OCEANO: CERCA DE {CUPS}" if done else "COPOS NO OCEANO"
    elif t < T_DIV:
        hud.chip(d, W // 2, 1600, f"MOLÉCULAS NO COPO: {MOLS}", 50, TEAL, CREAM, pad=(30, 18))
        hud.chip(d, W // 2, 1730, f"COPOS NO OCEANO: {CUPS}", 50, BLUE, CREAM, pad=(30, 18))
    else:
        k = hud.ease((t - T_DIV) / (T_R1 - T_DIV))
        v = int(round(1 + 1599 * k))
        done = t >= T_R1
        hud.counter(d, "CERCA DE 1.600 VEZES MAIS" if done else f"{hud.num(v)} VEZES MAIS", fill=TEAL if done else CREAM, ink=CREAM if done else INK)
        sub = "MOLÉCULAS NUM COPO ÷ COPOS NO MAR"
    if sub:
        hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, cues, END)
