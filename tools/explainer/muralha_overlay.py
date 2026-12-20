"""Captions, counters and sound for muralha.py.   python tools/explainer/muralha_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: the Great Wall is about 21 mil km long with all its branches, but only about 5 to 9 m wide and close in colour to
the land around it. From the space station (about 400 km) astronauts say it is very hard to see with the naked eye, at
best. Cities at night, big roads and airports are much easier. From the Moon (about 384 mil km) it is impossible.
The counter is labels.json "alt" (km).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# ---- keep in step with muralha.py ----
END = 46.0
T_UP0, T_UP1 = 6.6, 25.0
T_ST0, T_ST1 = 24.2, 30.6
T_NIGHT = 27.8
T_GO, T_CUT, T_MOON = 31.0, 32.2, 34.8
T_CARD = 41.0
NAVY = (22, 38, 84)
NEXT = "PRÓXIMO: POR QUE O MAR É SALGADO?"


def first(L, cond):
    for r in L["rows"]:
        if cond(r):
            return r["t"]
    return 1e9


def times(L):
    return dict(km1=first(L, lambda r: r["alt"] >= 1.0), cloud=first(L, lambda r: r["alt"] >= 1.75),
                km10=first(L, lambda r: r["alt"] >= 10.0), km60=first(L, lambda r: r["alt"] >= 60.0))


def caps(L):
    k = times(L)
    return [
        (-1.0, "CERCA DE 21 MIL KM, SOMANDO OS RAMOS", GOLD, INK),
        (2.6, "MAS SÓ 5 A 9 M DE LARGURA", TEAL, CREAM),
        (4.6, "E QUASE DA COR DO CHÃO EM VOLTA", CREAM, INK),
        (T_UP0 + 0.2, "VOCÊ SOBE. DÁ PRA VER DAQUI?", TEAL, CREAM),
        (k["km1"], "1 KM: AINDA DÁ PRA VER", CREAM, INK),
        (k["cloud"] + 0.3, "PASSANDO PELAS NUVENS…", CREAM, INK),
        (k["km10"], "10 KM: VIROU UM RISCO FINO", CREAM, INK),
        (k["km60"], "E O RISCO VAI SUMINDO…", CREAM, INK),
        (T_UP1, "CERCA DE 400 KM: A ESTAÇÃO ESPACIAL", GOLD, INK),
        (26.5, "ASTRONAUTAS: MUITO DIFÍCIL A OLHO NU", RED, CREAM),
        (28.0, "ESTRADAS E AEROPORTOS: BEM MAIS FÁCIL", CREAM, INK),
        (29.6, "CIDADES À NOITE: BEM MAIS FÁCIL", GOLD, INK),
        (T_GO, "E DA LUA?", TEAL, CREAM),
        (T_MOON, "A LUA: CERCA DE 384 MIL KM", GOLD, INK),
        (36.6, "DIZEM QUE DÁ PRA VER DAQUI…", CREAM, INK),
        (38.4, "DA LUA: IMPOSSÍVEL", RED, CREAM),
    ]


def cues(L):
    k = times(L)
    return sorted([
        (0.05, "sparkle.wav", 0.45), (0.3, "zip-up.wav", 0.35), (2.6, "ding.wav", 0.5), (4.6, "squeak.wav", 0.3),
        (T_UP0, "power-up.wav", 0.55), (k["km1"], "ding.wav", 0.45), (k["cloud"] + 0.3, "puff.wav", 0.45),
        (k["km10"], "ding.wav", 0.5), (k["km60"], "slide-down.wav", 0.4), (T_UP1, "ding.wav", 0.7),
        (T_UP1 + 0.05, "sparkle.wav", 0.5), (26.5, "squeak.wav", 0.4), (28.0, "ding.wav", 0.45),
        (T_NIGHT + 0.6, "zip-up.wav", 0.35), (29.6, "sparkle.wav", 0.5), (T_GO, "power-up.wav", 0.6),
        (T_CUT - 0.1, "zip-up.wav", 0.5), (T_MOON, "ding.wav", 0.7), (36.6, "squeak.wav", 0.35),
        (38.4, "boing.wav", 0.55), (38.45, "puff.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)])


_CAPS = None


def fade(t, t0, t1, k=0.22):
    return int(255 * hud.ease((t - t0) / k) * hud.ease((t1 - t) / k)) if t0 < t < t1 else 0


def measure(d, a, b, text, alpha, size=36):
    """A short measuring bar across the wall, with end ticks, and its label above."""
    x0, y0, x1, y1 = a[0] * W, a[1] * H, b[0] * W, b[1] * H
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    n = max(math.hypot(dx, dy), 1.0)
    ux, uy = dx / n, dy / n
    half = max(n / 2, 22)
    x0, y0, x1, y1 = cx - ux * half, cy - uy * half, cx + ux * half, cy + uy * half
    for w, col in ((11, (38, 22, 12, alpha)), (5, (255, 250, 240, alpha))):
        d.line((x0, y0, x1, y1), fill=col, width=w)
        for x, y in ((x0, y0), (x1, y1)):
            d.line((x - uy * 16, y + ux * 16, x + uy * 16, y - ux * 16), fill=col, width=w)
        d.line((cx, cy - 22, cx, cy - 64), fill=col, width=w)
    hud.chip(d, cx, cy - 92, text, size, TEAL, CREAM, alpha, pad=(16, 9))


def ring(d, pt, t, alpha, r0=40, col=TEAL):
    x, y = pt[0] * W, pt[1] * H
    r = r0 + 5 * math.sin(t * 6.0)
    for w, c in ((11, (38, 22, 12, alpha)), (5, col + (alpha,))):
        d.ellipse((x - r, y - r, x + r, y + r), outline=c, width=w)


def alt_text(a):
    if a < 1.0:
        return f"{hud.num(int(round(a * 100)) * 10)} M"
    if a < 9.95:
        return f"{hud.num(a, 1)} KM"
    return f"{hud.num(round(a))} KM"


def draw(d, t, row, L):
    global _CAPS
    if _CAPS is None:
        _CAPS = caps(L)
    a = 235 * max(0.0, 1 - abs(t - T_CUT + 0.02) / 0.14)             # a soft flash hides the cut
    if a > 0:
        d.rectangle((0, 0, W, H), fill=CREAM + (int(a),))
    for y in range(0, 300):                                          # a soft dark band keeps the title calm
        al = int(100 * min(1.0, (300 - y) / 150.0))
        d.line((0, y, W, y), fill=(30, 18, 10, al))
    hud.title(d, ("DÁ PRA VER A MURALHA", "DA CHINA DO ESPAÇO?"))
    hud.caption(d, t, _CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(GOLD, "CERCA DE 21 MIL KM DE MURALHA", "mas só 5 a 9 m de largura, e da cor do chão"),
                                (TEAL, "DA ESTAÇÃO: MUITO DIFÍCIL DE VER", "a cerca de 400 km, a olho nu, dizem os astronautas"),
                                (RED, "DA LUA: IMPOSSÍVEL", "a cerca de 384 mil km de distância")],
                 NEXT, y0=1250)
        return
    # VOCÊ
    for t0, t1 in ((-1.0, 2.4), (T_UP0 + 0.2, T_UP0 + 2.2), (T_CUT + 1.2, T_MOON + 1.6)):
        al = fade(t, t0, t1)
        if al:
            hud.tag(d, p["you"], "VOCÊ", 38, TEAL, CREAM, dy=-8, a=al)
    # the wall
    al = fade(t, 2.7, 6.4)
    if al:
        measure(d, p["wa"], p["wb"], "5 A 9 M", al)
    al = fade(t, T_UP0 + 2.2, 22.6)
    if al:
        hud.tag(d, p["wall"], "MURALHA", 32, CREAM, INK, dy=-44, a=al)
        x, y = p["wall"][0] * W, p["wall"][1] * H
        d.line((x, y - 22, x, y - 8), fill=(38, 22, 12, al), width=6)
    al = fade(t, 25.6, 27.9)
    if al:
        ring(d, p["wall"], t, al, 46, RED)
        hud.tag(d, p["wall"], "CADÊ?", 34, RED, CREAM, dy=-92, a=al)
    al = fade(t, 28.1, 29.7)
    if al:
        hud.tag(d, p["hw"], "ESTRADA", 32, CREAM, INK, dy=-30, a=al)
        hud.tag(d, p["air"], "AEROPORTO", 32, CREAM, INK, dy=-36, a=al)
    al = fade(t, 29.7, T_GO + 0.4)
    if al:
        hud.tag(d, p["city"], "CIDADE", 34, GOLD, INK, dy=-60, a=al)
    al = fade(t, T_ST0 + 0.8, 26.4)
    if al and 0.05 < p["st"][0] < 0.95:
        hud.tag(d, p["st"], "ESTAÇÃO ESPACIAL", 32, GOLD, INK, dy=-30, a=al)
    al = fade(t, T_CUT + 1.6, T_CARD + 0.1)
    if al:
        hud.tag(d, p["earth"], "TERRA", 34, CREAM, INK, dy=-60, a=al)
    # the counter
    h = row["alt"]
    dark = h >= 30.0
    hud.counter(d, f"ALTITUDE: {alt_text(h)}", fill=NAVY if dark else CREAM, ink=CREAM if dark else INK)
    sub = "MURALHA: SÓ 5 A 9 M DE LARGURA" if t < T_GO else "RUMO À LUA"
    if t >= T_MOON:
        sub = "VOCÊ, PERTO DA LUA"
    hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, cues, END)
