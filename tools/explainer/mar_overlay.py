"""Captions, counters and sound for mar.py.   python tools/explainer/mar_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: rain is slightly acidic and slowly dissolves minerals from rocks; rivers carry them to the sea; the sun
evaporates the water but the salt stays; over millions of years it built up. Seawater has about 35 g of salt per
litre (about 3,5%), about 2 tablespoons. River water also carries salts, just far too little to taste.
The counter follows the tray: 1 litre of seawater drying in the sun (labels.json "ml"), and the salt left in it
once it comes out of the water ("g", which ends at 35 g when the tray is dry).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, DIM, GOLD, INK, RED, TEAL, W  # noqa: E402

# keep in step with mar.py
END = 45.0
T_POUR0, T_POUR1, T_DRY0, T_DRY1 = 3.4, 5.4, 5.8, 34.4
T_UP0, T_UP1, T_RAIN0, T_RAIN1 = 6.0, 8.4, 8.0, 14.2
T_DN0, T_DN1, T_SEA0, T_SEA1 = 14.6, 18.8, 19.2, 21.0
T_EV0, T_EV1, T_WIDE0, T_WIDE1, T_RAIN2, T_RAIN3 = 21.0, 31.6, 26.6, 28.4, 27.0, 31.0
T_TR0, T_TR1, T_SP, T_ANS, T_CARD = 31.4, 33.0, 36.6, 38.4, 40.0
NEXT = "PRÓXIMO: QUANTOS PASSOS VOCÊ DÁ NA VIDA?"
BLUE = (30, 110, 175)

CAPS = [
    (-1.0, "ECA! A ÁGUA DO MAR É SALGADA!", CREAM, INK),
    (1.7, "DE ONDE VEM ESSE SAL?", TEAL, CREAM),
    (T_POUR0, "TESTE: 1 LITRO DE MAR AO SOL", GOLD, INK),
    (T_UP0 + 0.3, "ENQUANTO SECA, VAMOS À MONTANHA", CREAM, INK),
    (T_RAIN0 + 0.5, "A CHUVA É LEVEMENTE ÁCIDA", CREAM, INK),
    (10.9, "ELA DISSOLVE MINERAIS DAS ROCHAS", CREAM, INK),
    (T_DN0 + 0.2, "OS RIOS LEVAM ISSO PRO MAR", TEAL, CREAM),
    (16.9, "A ÁGUA DO RIO TAMBÉM TEM SAL…", CREAM, INK),
    (18.9, "…MAS TÃO POUCO QUE NEM DÁ GOSTO", CREAM, INK),
    (T_EV0 + 0.2, "NO MAR, O SOL EVAPORA A ÁGUA", CREAM, INK),
    (23.6, "MAS O SAL NÃO EVAPORA. ELE FICA!", TEAL, CREAM),
    (T_WIDE0 + 0.2, "CHUVA, RIO, MAR… DE NOVO E DE NOVO", CREAM, INK),
    (29.0, "MILHÕES DE ANOS: O SAL SE ACUMULOU", GOLD, INK),
    (T_TR0 + 0.2, "E A NOSSA BANDEJA?", CREAM, INK),
    (33.2, "A ÁGUA EVAPOROU. O SAL FICOU!", TEAL, CREAM),
    (35.0, "1 LITRO DE MAR: CERCA DE 35 G DE SAL", GOLD, INK),
    (T_SP + 0.2, "CERCA DE 2 COLHERES DE SOPA", CREAM, INK),
    (T_ANS, "VEM DAS ROCHAS, TRAZIDO PELOS RIOS", TEAL, CREAM),
]
# (from, to, point, label, fill, ink, dy, size)
TAGS = [(-1.0, 3.0, "you", "VOCÊ", TEAL, CREAM, -55, 38),
        (1.9, T_POUR1, "jug", "1 LITRO", GOLD, INK, -40, 34),
        (T_POUR1 - 0.2, T_UP0 + 1.2, "tray", "BANDEJA AO SOL", CREAM, INK, -40, 32),
        (T_RAIN0 + 0.5, T_RAIN1, "cloud", "CHUVA", CREAM, INK, 0, 34),
        (10.9, T_DN0, "slope", "MINERAIS", CREAM, INK, -34, 32),
        (T_DN0 + 0.6, T_DN1, "riverMid", "RIO", BLUE, CREAM, -30, 34),
        (T_EV0 + 0.8, T_WIDE0, "steam", "SÓ A ÁGUA SOBE", CREAM, INK, 0, 32),
        (23.8, T_WIDE0, "seaFront", "O SAL FICA", TEAL, CREAM, -40, 32),
        (T_WIDE1, T_TR0, "you", "VOCÊ", TEAL, CREAM, -20, 32),
        (33.4, T_SP, "tray", "SAL", TEAL, CREAM, -40, 34),
        (T_SP + 0.3, T_CARD, "spoons", "2 COLHERES", GOLD, INK, -50, 32)]


def cues(L):
    c = [(0.02, "squeak.wav", 0.5), (0.35, "puff.wav", 0.35), (0.8, "puff.wav", 0.3), (1.7, "boing.wav", 0.35),
         (T_POUR0, "zip-up.wav", 0.35), (T_POUR0 + 0.5, "slide-down.wav", 0.35), (T_POUR1, "ding.wav", 0.45),
         (T_UP0, "zip-up.wav", 0.4), (T_RAIN0 + 0.4, "sparkle.wav", 0.35), (10.9, "squeak.wav", 0.3),
         (T_DN0, "slide-down.wav", 0.4), (16.9, "ding.wav", 0.35), (18.9, "squeak.wav", 0.3),
         (T_EV0, "power-up.wav", 0.45), (23.6, "ding.wav", 0.55), (T_WIDE0, "zip-up.wav", 0.4),
         (29.0, "power-up.wav", 0.5), (T_TR0, "slide-down.wav", 0.4), (33.2, "sparkle.wav", 0.5),
         (35.0, "ding.wav", 0.7), (T_SP, "boing.wav", 0.4), (T_SP + 0.3, "boing.wav", 0.35),
         (T_ANS, "ding.wav", 0.7), (T_ANS + 0.05, "sparkle.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)]
    rows = L["rows"]
    last = -1.0
    for a, b in zip(rows, rows[1:]):                           # a soft tick when specks settle in the sea
        if b["arrived"] > a["arrived"] and b["t"] - last > 0.14:
            c.append((b["t"], "puff.wav", 0.14))
            last = b["t"]
    return sorted(c)


def cell(d, cx, y, label, value, on, win=False):
    w, h = 420, 168
    fill = GOLD if win else (TEAL if on else CREAM)
    ink = INK if win else (CREAM if on else INK)
    sub = INK if win else (CREAM if on else DIM)
    b = (cx - w / 2, y - h / 2, cx + w / 2, y + h / 2)
    d.rounded_rectangle((b[0] + 5, b[1] + 7, b[2] + 5, b[3] + 7), 26, fill=(20, 10, 4, 90))
    d.rounded_rectangle(b, 26, fill=fill + (255,))
    fs = 34
    while d.textlength(label, font=hud.F(fs)) > w - 30:
        fs -= 1
    d.text((cx, y - 44), label, font=hud.F(fs), fill=sub + (255,), anchor="mm")
    fs = 74
    while d.textlength(value, font=hud.F(fs)) > w - 40:
        fs -= 2
    d.text((cx, y + 22), value, font=hud.F(fs), fill=ink + (255,), anchor="mm")


def draw(d, t, row, L):
    for yy in range(0, 300):                                   # a soft dark band keeps the title calm
        a = int(110 * min(1.0, (300 - yy) / 150.0))
        d.line((0, yy, W, yy), fill=(30, 18, 10, a))
    hud.title(d, ("POR QUE O MAR", "É SALGADO?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(GOLD, "O SAL VEM DAS ROCHAS", "a chuva dissolve minerais, os rios levam pro mar"),
                                (TEAL, "O SOL EVAPORA SÓ A ÁGUA", "o sal fica: milhões de anos acumulando"),
                                (BLUE, "CERCA DE 35 G POR LITRO", "cerca de 3,5%: umas 2 colheres de sopa")],
                 NEXT, y0=1290)
        return
    for (t0, t1, key, label, fill, ink, dy, size) in TAGS:
        if t0 <= t < t1:
            a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
            hud.tag(d, p[key], label, size, fill, ink, dy=dy, a=a)

    # ---- the number at the bottom ----
    ml, g = row["ml"], row["g"]
    if t < T_POUR0 + 0.4:
        hud.counter(d, "SAL POR LITRO: ?")
        hud.outlined(d, W // 2, 1736, "NA ÁGUA DO MAR", 40, (255, 240, 220))
        return
    y = 1630
    dry = ml < 0.5 and t > T_POUR1
    pouring = t < T_POUR1
    cell(d, W / 2 - 225, y, "ÁGUA NA BANDEJA", f"{hud.num(round(ml))} ML", pouring or (T_UP0 < t < T_UP0 + 1.0) or dry)
    if g <= 0.0:
        sv = "?"
    else:
        sv = f"{int(g)} G" if g < 34.95 else "35 G"
    cell(d, W / 2 + 225, y, "SAL QUE FICOU", sv, g > 0 and not dry, win=dry)
    if dry:
        sub = "CERCA DE 3,5% DA ÁGUA DO MAR"
    elif pouring:
        sub = "ENCHENDO COM 1 LITRO DE MAR"
    elif g > 0:
        sub = "O SAL COMEÇA A APARECER NO FUNDO"
    else:
        sub = "1 LITRO DE MAR SECANDO AO SOL"
    hud.outlined(d, W // 2, 1780, sub, 38, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, cues, END)
