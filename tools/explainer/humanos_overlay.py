"""Captions, counters and sound for humanos.py.   python tools/explainer/humanos_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: about 8 bilhões de pessoas; standing close, about 4 per m² (a packed concert); 8 bilhões / 4 = 2 bilhões de m² =
2.000 km², a square of sqrt(2000) = 44,7 km (about 45 km) on each side, smaller than many big metropolitan areas.
Earth's land area is about 149 milhões de km²: the square is about 0,0013% of it (2.000 / 149.000.000).
The counter is labels.json "people": in act 1 the figures standing on the tiles, in act 2 4 per m² x side².
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# keep in step with humanos.py
END, T_TILE, T_TILE1, T_GROW, T_PULL0, T_FULL = 46.0, 2.6, 6.0, (6.6, 8.8), 6.2, 10.75
T_CUT, T_SQ0, T_SQ1, T_Z0, T_Z1, T_CARD = 13.6, 15.4, 25.0, 29.4, 34.6, 41.0
T_DOT = 33.6
NEXT = "PRÓXIMO: O DIA EM VÊNUS É MAIOR QUE O ANO?"


def first(L, cond, t0=0.0):
    for r in L["rows"]:
        if r["t"] >= t0 and cond(r):
            return r["t"]
    return 1e9


def caps(L):
    t_mi = first(L, lambda r: r["people"] >= 1e6, T_CUT) + 0.1          # the first million in the square
    t_bi = first(L, lambda r: r["people"] >= 1e9, T_CUT) + 0.1          # the first billion
    t_8 = first(L, lambda r: r["people"] >= 7.995e9, T_CUT)               # everyone
    return [
        (-1.0, "E SE TODO MUNDO FICASSE JUNTINHO?", TEAL, CREAM),
        (T_TILE, "1 M²: 4 PESSOAS, COMO NUM SHOW LOTADO", GOLD, INK),
        (T_GROW[0], "MAIS GENTE? MAIS CHÃO…", CREAM, INK),
        (T_FULL, "10 M × 10 M: 400 PESSOAS", TEAL, CREAM),
        (T_CUT + 0.1, "NO MAPA: CADA QUADRADINHO = 10 KM", CREAM, INK),
        (T_SQ0, "O QUADRADO CRESCE, 4 PESSOAS POR M²", CREAM, INK),
        (t_mi, "JÁ SÃO MILHÕES…", CREAM, INK),
        (t_bi, "MAIS DE 1 BILHÃO… E CONTINUA", GOLD, INK),
        (t_8, "8 BILHÕES: TODA A HUMANIDADE", TEAL, CREAM),
        (26.5, "TUDO EM CERCA DE 2.000 KM²", GOLD, INK),
        (28.0, "MENOR QUE MUITAS REGIÕES METROPOLITANAS", CREAM, INK),
        (T_Z0 + 0.2, "E VISTO DA TERRA INTEIRA?", CREAM, INK),
        (T_DOT, "VIROU UM PONTINHO", TEAL, CREAM),
        (35.6, "ESPAÇO NÃO É O PROBLEMA", CREAM, INK),
        (37.2, "RECURSOS NÃO ESTÃO ESPALHADOS POR IGUAL", GOLD, INK),
        (39.0, "TODO MUNDO CABE NUM QUADRADO DE ≈ 45 KM", TEAL, CREAM),
    ]


def cues(L):
    rows = L["rows"]
    t_mi = first(L, lambda r: r["people"] >= 1e6, T_CUT)
    t_bi = first(L, lambda r: r["people"] >= 1e9, T_CUT)
    t_8 = first(L, lambda r: r["people"] >= 7.995e9, T_CUT)
    c = [(0.05, "sparkle.wav", 0.45), (0.3, "squeak.wav", 0.3), (T_TILE, "ding.wav", 0.5), (T_TILE + 0.1, "boing.wav", 0.4),
         (T_PULL0, "zip-up.wav", 0.4), (T_FULL, "ding.wav", 0.65), (T_FULL + 0.05, "sparkle.wav", 0.4),
         (T_CUT - 0.05, "zip-up.wav", 0.5), (T_CUT + 0.6, "squeak.wav", 0.3), (T_SQ0, "power-up.wav", 0.45),
         (t_mi, "ding.wav", 0.4), (t_bi, "ding.wav", 0.5), (t_8, "ding.wav", 0.7), (t_8 + 0.05, "sparkle.wav", 0.5),
         (26.5, "boing.wav", 0.35), (28.0, "squeak.wav", 0.3), (T_Z0, "slide-down.wav", 0.5), (T_DOT, "ding.wav", 0.6),
         (35.6, "puff.wav", 0.4), (37.2, "squeak.wav", 0.3), (39.0, "ding.wav", 0.7), (39.05, "sparkle.wav", 0.45),
         (T_CARD, "sparkle.wav", 0.5)]
    seen = 144
    for a, b in zip(rows, rows[1:]):     # a soft puff for every 16 figures that pop in
        if b["t"] < T_CUT and b["people"] // 16 > seen // 16:
            c.append((b["t"] - 0.15, "puff.wav", 0.18))
        seen = b["people"] if b["t"] < T_CUT else seen
    return sorted(c)


_CAPS = None


def fade(t, t0, t1, k=0.22):
    return int(255 * hud.ease((t - t0) / k) * hud.ease((t1 - t) / k)) if t0 < t < t1 else 0


def measure(d, a, b, text, alpha, size=38):
    """A measuring line between two projected points, with end ticks and a label on it."""
    x0, y0, x1, y1 = a[0] * W, a[1] * H, b[0] * W, b[1] * H
    dx, dy = x1 - x0, y1 - y0
    n = max((dx * dx + dy * dy) ** 0.5, 1.0)
    px, py = -dy / n * 20, dx / n * 20
    for w, col in ((13, (38, 22, 12, alpha)), (5, (255, 250, 240, alpha))):
        d.line((x0, y0, x1, y1), fill=col, width=w)
        for x, y in ((x0, y0), (x1, y1)):
            d.line((x - px, y - py, x + px, y + py), fill=col, width=w)
    hud.chip(d, (x0 + x1) / 2, (y0 + y1) / 2, text, size, TEAL, CREAM, alpha, pad=(16, 9))


def ring(d, pt, t, alpha, r0=46):
    if not pt:
        return
    x, y = pt[0] * W, pt[1] * H
    r = r0 + 6 * math.sin(t * 6.0)
    for w, col in ((12, (38, 22, 12, alpha)), (6, TEAL + (alpha,))):
        d.ellipse((x - r, y - r, x + r, y + r), outline=col, width=w)


def people(n):
    if n < 1e6:
        return hud.num(n)
    if n < 1e9:
        m = int(n / 1e6)
        return f"{hud.num(m)} {'MILHÃO' if m < 2 else 'MILHÕES'}"
    if n >= 7.995e9:
        return "8 BILHÕES"
    b = int(n / 1e8) / 10.0
    return f"{hud.num(b, 1)} {'BILHÃO' if b < 2 else 'BILHÕES'}"


def side(km):
    if km >= 44.7:
        return "≈ 45 KM"
    if km < 1.0:
        return f"{hud.num(round(km * 1000))} M"
    if km < 10:
        return f"{hud.num(km, 1)} KM"
    return f"{hud.num(int(km))} KM"


def draw(d, t, row, L):
    global _CAPS
    if _CAPS is None:
        _CAPS = caps(L)
    a = 235 * max(0.0, 1 - abs(t - T_CUT + 0.02) / 0.14)             # a soft flash hides the cut
    if a > 0:
        d.rectangle((0, 0, W, H), fill=CREAM + (int(a),))
    for y in range(0, 300):                                          # a soft dark band keeps the title calm
        al = int(110 * min(1.0, (300 - y) / 150.0))
        d.line((0, y, W, y), fill=(30, 18, 10, al))
    hud.title(d, ("ONDE CABEM TODOS", "OS HUMANOS?"))
    hud.caption(d, t, _CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "8 BILHÕES, 4 POR M²", "bem apertado, como num show lotado"),
                                (GOLD, "CABEM EM CERCA DE 2.000 KM²", "um quadrado de cerca de 45 km de lado"),
                                (RED, "TERRA FIRME: 149 MILHÕES DE KM²", "o quadrado é cerca de 0,0013% disso")],
                 NEXT, y0=1270)
        return

    # ---- act 1: the crowd
    if t < T_CUT:
        a = fade(t, -1.0, T_PULL0 + 1.6)
        if a and p["you"][1] > 0.22:
            hud.tag(d, p["you"], "VOCÊ", 40, TEAL, CREAM, dy=-30, a=a)
        a = fade(t, T_TILE + 0.25, T_TILE1)
        if a:
            measure(d, p["tl"], p["tr"], "1 M", a)
        a = fade(t, T_FULL + 0.3, T_CUT + 0.05)
        if a:
            measure(d, p["cfl"], p["cfr"], "10 M", a, 40)
            measure(d, p["cfr"], p["cbr"], "10 M", a, 40)
    # ---- act 2: the globe
    else:
        sk = row["side"]
        a = fade(t, T_CUT + 0.3, 19.6)
        if a:
            ring(d, p["c"], t, a)
            hud.tag(d, p["c"], "AQUI: " + side(sk) + " DE LADO", 34, CREAM, INK, dy=-92, a=a)
        a = fade(t, T_CUT + 0.4, T_Z0 + 0.4)
        if a:
            measure(d, p["g10a"], p["g10b"], "10 KM", a, 32)
        a = fade(t, T_SQ1 + 0.3, T_Z0 + 0.5)
        if a:
            measure(d, p["sfl"], p["sfr"], "≈ 45 KM", a, 36)
            measure(d, p["sfr"], p["sbr"], "≈ 45 KM", a, 36)
        a = fade(t, T_DOT - 0.3, T_CARD + 0.1)
        if a:
            ring(d, p["c"], t, a, 40)
            hud.tag(d, p["c"], "TODOS AQUI", 36, TEAL, CREAM, dy=-86, a=a)

    # ---- the counter
    n = row["people"]
    if t < T_Z1 + 0.4:
        done = n >= 7.995e9
        hud.counter(d, f"PESSOAS NO QUADRADO: {people(n)}", fill=TEAL if done else CREAM, ink=CREAM if done else INK,
                    size=56)
        sub = "4 PESSOAS POR M²" if t < T_CUT else f"LADO DO QUADRADO: {side(row['side'])}"
    else:
        hud.counter(d, "TERRA FIRME: 149 MILHÕES DE KM²", fill=GOLD, ink=INK, size=56)
        sub = "O QUADRADO: CERCA DE 0,0013% DISSO"
    hud.outlined(d, W // 2, 1752, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, cues, END)
