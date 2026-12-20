"""Captions, counters and sound for cartas.py.   python tools/explainer/cartas_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

The counter multiplies 52 x 51 x 50 x ... as each card lands, written out in full with Brazilian dots, so the number
grows until it fills three lines: 52! = 80.658.175.170.943.878.571.660.636.856.403.766.975.289.505.440.883.277.824
.000.000.000.000, cerca de 8 seguido de 67 zeros. It is set against the seconds since the Big Bang, cerca de 4 x 10^17.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, DIM, GOLD, INK, RED, TEAL, W  # noqa: E402

# keep in step with cartas.py
END = 46.0
T_GATH = 2.55
SLOW = (4.4, 5.3, 6.2, 7.1)
T_FAST0, T_FAST1 = 8.0, 17.2
T_CMP, T_SEC = 20.6, 22.4
T_COL0, T_COL1 = 33.5, 34.9
T_CROWD, T_CROWD1, T_NEAR = 24.8, 27.0, 31.6
T_BACK = 33.7
T_SHUF, RD = 35.5, 0.46
T_D2 = 39.0
T_ANS, T_CARD = 39.0, 41.0
T_FULL = 17.5
NEXT = "PRÓXIMO: POR QUE FALTA AR NO TOPO DO EVEREST?"

FACT52 = math.factorial(52)
SECONDS = "400.000.000.000.000.000"                # cerca de 4 x 10^17
assert len(str(FACT52)) == 68 and str(FACT52)[0] == "8"

CAPS = [
    (-1.0, "ESSA ORDEM JÁ EXISTIU?", TEAL, CREAM),
    (T_GATH + 0.3, "VAMOS CONTAR AS ORDENS POSSÍVEIS", CREAM, INK),
    (SLOW[0], "1ª CARTA: 52 OPÇÕES", CREAM, INK),
    (SLOW[1], "2ª CARTA: SOBRAM 51", CREAM, INK),
    (SLOW[2], "3ª CARTA: 50. VAI MULTIPLICANDO!", GOLD, INK),
    (SLOW[3], "52 × 51 × 50 × 49 × …", CREAM, INK),
    (9.2, "CADA CARTA MULTIPLICA DE NOVO", CREAM, INK),
    (12.6, "O NÚMERO NÃO PARA DE CRESCER", CREAM, INK),
    (15.6, "ATÉ A ÚLTIMA: SÓ SOBRA 1", CREAM, INK),
    (T_FULL, "CERCA DE 8 SEGUIDO DE 67 ZEROS", GOLD, INK),
    (T_CMP, "QUANTOS SEGUNDOS DESDE O BIG BANG?", CREAM, INK),
    (T_SEC, "SÓ UM 4 SEGUIDO DE 17 ZEROS", TEAL, CREAM),
    (T_CROWD, "E SE TODO MUNDO QUE JÁ VIVEU…", CREAM, INK),
    (27.2, "EMBARALHASSE 1 VEZ POR SEGUNDO…", CREAM, INK),
    (29.4, "DESDE O COMEÇO DO UNIVERSO?", GOLD, INK),
    (T_NEAR, "NEM CHEGARIA PERTO!", RED, CREAM),
    (T_BACK + 0.2, "ENTÃO, NA PRÓXIMA PARTIDA…", CREAM, INK),
    (T_SHUF, "EMBARALHE BEM (7 VEZES)", GOLD, INK),
    (T_ANS, "SUA ORDEM É, QUASE CERTO, INÉDITA", TEAL, CREAM),
]


def dots(s):
    out = []
    while len(s) > 3:
        out.insert(0, s[-3:])
        s = s[:-3]
    out.insert(0, s)
    return ".".join(out)


def product(n):
    return math.perm(52, n)


def factors(n):
    if n <= 0:
        return "52 CARTAS"
    f = [str(52 - k) for k in range(n)]
    if n == 52:
        return "52 × 51 × 50 × … × 2 × 1"
    if n <= 4:
        return " × ".join(f)
    return " × ".join(f[:3]) + " × … × " + f[-1]


def wrap_groups(s, f, maxw, d):
    """Split a dotted number into as few lines as fit in maxw, with the groups shared out evenly
    (each line but the last ends on its dot)."""
    groups = s.split(".")
    for n in range(1, len(groups) + 1):
        per = -(-len(groups) // n)
        lines = [".".join(groups[k:k + per]) for k in range(0, len(groups), per)]
        lines = [ln + ("." if k < len(lines) - 1 else "") for k, ln in enumerate(lines)]
        if all(d.textlength(ln, font=f) <= maxw for ln in lines):
            return lines
    return lines


def big_number(d, s, cx, cy, box_w, box_h, ink=INK, max_size=96, a=255):
    """Draw a long dotted number as large as fits in box_w x box_h, on up to 3 lines."""
    size = max_size
    while size > 26:
        f = hud.F(size)
        lines = wrap_groups(s, f, box_w, d)
        lh = int(size * 1.08)
        if len(lines) <= 3 and lh * len(lines) <= box_h:
            break
        size -= 2
    f = hud.F(size)
    lines = wrap_groups(s, f, box_w, d)
    lh = int(size * 1.08)
    y0 = cy - lh * (len(lines) - 1) / 2
    for k, ln in enumerate(lines):
        d.text((cx, y0 + k * lh), ln, font=f, fill=ink + (a,), anchor="mm")


def panel(d, y0, h, a=246):
    d.rounded_rectangle((70 + 5, y0 + 7, W - 70 + 5, y0 + h + 7), 30, fill=(20, 10, 4, 90))
    d.rounded_rectangle((70, y0, W - 70, y0 + h), 30, fill=CREAM + (a,))


def last_land(L, t):
    rows = L["rows"]
    j = min(int(round(t * hud.FPS)), len(rows) - 1)
    n = rows[j]["n"]
    k = j
    while k > 0 and rows[k - 1]["n"] == n:
        k -= 1
    return rows[k]["t"]


def deal_panel(d, t, row, L):
    n = row["n"] if t >= SLOW[0] else 0
    y0, h = 1470, 380
    panel(d, y0, h)
    full = n >= 52
    d.text((W // 2, y0 + 46), "ORDENS POSSÍVEIS DO BARALHO", font=hud.F(36), fill=(TEAL if full else DIM) + (255,), anchor="mm")
    if n == 0:
        d.text((W // 2, y0 + 168), "?", font=hud.F(110), fill=INK + (255,), anchor="mm")
    else:
        pop = 1 + 0.07 * max(0.0, 1 - (t - last_land(L, t)) / 0.15)
        big_number(d, dots(str(product(n))), W // 2, y0 + 172, W - 220, 210, max_size=int(96 * pop) if n < 8 else 96)
    hud.chip(d, W // 2, y0 + h - 52, factors(n), 38, TEAL if full else GOLD if n else CREAM,
             CREAM if full else INK, pad=(22, 10))


def compare_panel(d, t):
    y0, h = 1440, 410
    panel(d, y0, h)
    d.text((W // 2, y0 + 42), "ORDENS DO BARALHO", font=hud.F(34), fill=DIM + (255,), anchor="mm")
    big_number(d, dots(str(FACT52)), W // 2, y0 + 150, W - 220, 160, max_size=56)
    k = hud.ease((t - T_SEC) / 0.3)
    if k > 0:
        a = int(255 * k)
        d.line((140, y0 + 248, W - 140, y0 + 248), fill=(222, 206, 180, a), width=4)
        d.text((W // 2, y0 + 290), "SEGUNDOS DESDE O BIG BANG (CERCA DE)", font=hud.F(32), fill=DIM + (a,), anchor="mm")
        d.text((W // 2, y0 + 352), SECONDS, font=hud.F(50), fill=TEAL + (a,), anchor="mm")


def crowd_panel(d, t):
    """The share of all the orders the whole of humanity would have seen: the bar barely moves."""
    y0, h = 1500, 330
    panel(d, y0, h)
    d.text((W // 2, y0 + 50), "ORDENS QUE JÁ TERIAM SAÍDO", font=hud.F(38), fill=DIM + (255,), anchor="mm")
    x0, x1, yb = 150, W - 150, y0 + 140
    d.rounded_rectangle((x0, yb - 24, x1, yb + 24), 24, fill=(222, 206, 180, 255))
    jig = 2 * max(0.0, math.sin(t * 9.0))
    d.rounded_rectangle((x0, yb - 24, x0 + 24 + jig, yb + 24), 24, fill=RED + (255,))
    hud.outlined(d, x0, yb + 54, "0%", 30, (255, 240, 220))
    hud.outlined(d, x1, yb + 54, "100%", 30, (255, 240, 220))
    near = t >= T_NEAR
    hud.chip(d, W // 2, y0 + h - 62, "QUASE 0%" if near else "1 VEZ POR SEGUNDO, POR TODOS", 42 if near else 36,
             RED if near else CREAM, CREAM if near else INK, pad=(24, 12))


def draw(d, t, row, L):
    hud.title(d, ("JÁ EXISTIU UM BARALHO", "IGUAL AO SEU?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(GOLD, "8 SEGUIDO DE 67 ZEROS", "cerca disso: as ordens possíveis de 52 cartas"),
                                (TEAL, "4 SEGUIDO DE 17 ZEROS", "cerca disso: os segundos desde o Big Bang"),
                                (RED, "SUA ORDEM É INÉDITA", "quase certo, se você embaralhar bem (7 vezes)")],
                 NEXT, y0=1240)
        return
    # who is who
    if 3.3 < t < SLOW[0] - 0.1 or T_D2 + 1.6 < t < T_CARD:
        hud.tag(d, p["you"], "VOCÊ", 36, dy=-10)
    # the choices left for each of the first four cards
    for k, ts in enumerate(SLOW):
        if ts + 0.45 <= t < T_FAST0 + 0.8:
            kk = hud.ease((t - ts - 0.45) / 0.2) * (1 - hud.ease((t - T_FAST0 - 0.4) / 0.3))
            if kk > 0.01:
                hud.tag(d, p[f"slot{k}"], str(52 - k), 40, GOLD, INK, dy=-8, a=int(255 * kk))
    # the number at the bottom
    if t < T_CMP:
        deal_panel(d, t, row, L)
    elif t < T_CROWD:
        compare_panel(d, t)
    elif t < T_SHUF:
        crowd_panel(d, t)
    elif t < T_ANS:
        n = row["riffles"]
        hud.counter(d, f"EMBARALHADAS: {n} DE 7", y=1630, fill=GOLD if n == 7 else CREAM)
        hud.outlined(d, W // 2, 1730, "7 VEZES JÁ MISTURA BEM", 40, (255, 240, 220))
    else:
        hud.counter(d, "ESSA ORDEM: INÉDITA", y=1630, fill=TEAL, ink=CREAM)
        hud.outlined(d, W // 2, 1730, "QUASE CERTO", 40, (255, 240, 220))


def cues(L):
    rows = L["rows"]
    c = [(0.0, "zip-up.wav", 0.45), (0.15, "sparkle.wav", 0.45), (T_GATH, "puff.wav", 0.45),
         (T_GATH + 0.3, "boing.wav", 0.35), (T_FULL, "ding.wav", 0.7), (T_FULL + 0.05, "sparkle.wav", 0.5),
         (T_CMP, "squeak.wav", 0.4), (T_SEC, "ding.wav", 0.5), (T_COL0, "slide-down.wav", 0.35),
         (T_CROWD, "power-up.wav", 0.5), (27.2, "zip-up.wav", 0.35), (29.4, "zip-up.wav", 0.35),
         (T_NEAR, "slide-down.wav", 0.55), (T_BACK, "zip-up.wav", 0.4), (T_SHUF - 0.1, "ding.wav", 0.4),
         (T_D2, "zip-up.wav", 0.5), (T_ANS + 0.1, "sparkle.wav", 0.6), (T_D2 + 1.6, "power-up.wav", 0.55),
         (T_CARD, "sparkle.wav", 0.5)]
    prev = 0
    for r in rows:                                    # a soft pop as each card lands (every other one when fast)
        if r["n"] > prev and r["t"] < T_CMP:
            if r["n"] <= 4 or r["n"] % 2 == 0:
                c.append((r["t"], "puff.wav", 0.35 if r["n"] <= 4 else 0.2))
        prev = r["n"]
    for k in range(7):                                # each riffle
        c.append((T_SHUF + k * RD + RD * 0.3, "squeak.wav", 0.25))
    return sorted(c)


if __name__ == "__main__":
    hud.run(draw, cues, END)
