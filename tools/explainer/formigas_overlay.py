"""Captions, counters and sound for formigas.py.   python tools/explainer/formigas_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Source for every number: Schultheiss et al., PNAS 2022 (an estimate). About 20 quadrillion ants (a 20 followed by
15 zeros), about 2.5 million per person (20 quadrillion / about 8 billion people), together about 1/5 of the weight
of all humans, most of them in the tropics. The world counter grows as 10^e with e running up to log10(2 x 10^16),
shown with 2 significant digits and Brazilian dots, so the zeros pile up until it reads 20.000.000.000.000.000.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, DIM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# keep in step with formigas.py
END = 46.0
T_LINE, T_CNT0, T_LAND, T_ZEROS = 3.0, 3.3, 12.0, 13.4
T_DIV, T_DIV1, T_MOUND0, T_MOUND1 = 15.0, 16.8, 17.0, 20.4
T_PAN1, T_PAN1B, T_CROWD, T_PILE1 = 23.0, 25.0, 24.7, 25.9
T_PILES = (28.6, 29.3, 30.0, 30.7)
T_LEVEL = 31.2
T_PAN2, T_PAN2B, T_GANTS0, T_GANTS1 = 34.0, 35.8, 35.3, 36.5
T_BACK, T_WAVE0, T_GRAB, T_CARD = 38.4, 38.7, 40.0, 41.0
T_FIFTH = 32.4

E_ALL = math.log10(2e16)                  # 20 quadrillion
BIG = "20" + "0" * 15
PER = 2_500_000
NEXT = "PRÓXIMO: QUANTO PESA UMA NUVEM?"
NAMES = [(3, "MIL"), (6, "MILHÕES"), (9, "BILHÕES"), (12, "TRILHÕES"), (15, "QUATRILHÕES")]


def dots(s):
    out = []
    while len(s) > 3:
        out.insert(0, s[-3:])
        s = s[:-3]
    out.insert(0, s)
    return ".".join(out)


def expo(t):
    """log10 of the running world count: 0 (one ant) up to E_ALL, landing softly at T_LAND."""
    u = min(max((t - T_CNT0) / (T_LAND - T_CNT0), 0.0), 1.0)
    return E_ALL * (1 - (1 - u) ** 1.6)


def count_str(t):
    if t >= T_LAND:
        return dots(BIG), 15
    e = expo(t)
    v = 10 ** e
    if v < 100:
        s = str(int(v))
    else:
        n = int(e)
        lead = 10 ** (e - n + 1)                      # two digits, 10..99
        s = str(int(lead)) + "0" * (n - 1)
    return dots(s), max(0, len(s) - 2)


def mag_name(t):
    e = E_ALL if t >= T_LAND else expo(t)
    name = None
    for k, nm in NAMES:
        if e >= k:
            name = nm
    return name


def when_e(x):
    """Time the counter first reaches 10^x."""
    lo, hi = T_CNT0, T_LAND
    for _ in range(40):
        mid = (lo + hi) / 2
        if expo(mid) < x:
            lo = mid
        else:
            hi = mid
    return hi


T_MIL, T_MI, T_TRI = when_e(3), when_e(6), when_e(12)
CAPS = [
    (-1.0, "1 FORMIGA. QUANTAS EXISTEM NO MUNDO?", TEAL, CREAM),
    (T_LINE, "VAMOS CONTAR TODAS, NO MUNDO INTEIRO", CREAM, INK),
    (T_MI, "MILHÕES… E NÃO PARA", CREAM, INK),
    (T_TRI, "TRILHÕES… AINDA FALTA", GOLD, INK),
    (T_LAND, "CERCA DE 20 QUATRILHÕES!", TEAL, CREAM),
    (T_ZEROS, "UM 20 SEGUIDO DE 15 ZEROS", GOLD, INK),
    (T_DIV, "E SE DIVIDIR ENTRE TODAS AS PESSOAS?", CREAM, INK),
    (T_MOUND0 + 0.2, "ESSA É A SUA PARTE…", CREAM, INK),
    (T_MOUND1, "CERCA DE 2,5 MILHÕES SÓ PRA VOCÊ", TEAL, CREAM),
    (T_PAN1, "E QUANTO PESAM TODAS JUNTAS?", CREAM, INK),
    (T_PILE1 + 0.3, "TODOS OS HUMANOS × TODAS AS FORMIGAS", CREAM, INK),
    (27.2, "OS HUMANOS PESAM MAIS…", RED, CREAM),
    (T_PILES[0] - 0.2, "QUANTOS MONTES PRA EQUILIBRAR?", GOLD, INK),
    (T_LEVEL, "5 MONTES: EQUILIBROU!", TEAL, CREAM),
    (T_FIFTH, "", CREAM, INK),                          # the 1/5 line has its own two-chip caption
    (T_PAN2, "E ONDE VIVE TANTA FORMIGA?", CREAM, INK),
    (T_GANTS1 - 0.3, "A MAIORIA VIVE NOS TRÓPICOS", TEAL, CREAM),
    (T_BACK + 0.1, "E ESSA AQUI SÓ QUERIA SEU BISCOITO", CREAM, INK),
]
GROUPS = [when_e(x) for x in range(3, 16, 3)]
CUES = [(0.05, "sparkle.wav", 0.45), (0.35, "boing.wav", 0.4), (T_LINE, "zip-up.wav", 0.5),
        (T_MI, "squeak.wav", 0.3), (T_TRI, "squeak.wav", 0.35),
        (T_LAND, "ding.wav", 0.7), (T_LAND + 0.05, "sparkle.wav", 0.5), (T_ZEROS, "boing.wav", 0.4),
        (T_DIV, "slide-down.wav", 0.45), (T_MOUND0, "power-up.wav", 0.5), (T_MOUND1, "ding.wav", 0.65),
        (T_MOUND1 + 0.1, "boing.wav", 0.4), (T_PAN1, "zip-up.wav", 0.45), (T_CROWD, "puff.wav", 0.4),
        (T_CROWD + 0.25, "puff.wav", 0.3), (T_PILE1, "puff.wav", 0.45), (T_PILE1 + 0.3, "slide-down.wav", 0.4),
        (27.2, "squeak.wav", 0.35), (T_LEVEL, "ding.wav", 0.65), (T_FIFTH, "sparkle.wav", 0.5),
        (T_PAN2, "zip-up.wav", 0.45), (T_GANTS0, "sparkle.wav", 0.45), (T_GANTS1 - 0.3, "ding.wav", 0.55),
        (T_BACK, "slide-down.wav", 0.4), (T_WAVE0, "squeak.wav", 0.4), (T_GRAB, "boing.wav", 0.45),
        (T_CARD, "sparkle.wav", 0.5)]
CUES += [(g, "puff.wav", 0.2) for g in GROUPS]
CUES += [(tp, "puff.wav", 0.4) for tp in T_PILES]
CUES = sorted(CUES)


def panel(d, label, value, sub=None, sub_fill=None, sub_ink=CREAM, ink=INK, y0=1500, h=300, pop=1.0):
    """The bottom counter panel: a label, a (possibly very long) number, an optional chip under it."""
    d.rounded_rectangle((70 + 5, y0 + 7, W - 70 + 5, y0 + h + 7), 30, fill=(20, 10, 4, 90))
    d.rounded_rectangle((70, y0, W - 70, y0 + h), 30, fill=CREAM + (246,))
    d.text((W // 2, y0 + 48), label, font=hud.F(34), fill=DIM + (255,), anchor="mm")
    fs = 92
    while d.textlength(value, font=hud.F(fs)) > W - 200 and fs > 30:
        fs -= 2
    fs = int(fs * pop)
    d.text((W // 2, y0 + 128), value, font=hud.F(fs), fill=ink + (255,), anchor="mm")
    if sub:
        hud.chip(d, W // 2, y0 + 228, sub, 40, sub_fill or TEAL, sub_ink, pad=(24, 12))


def tag_fade(d, pt, text, t, t0, t1, size=34, fill=TEAL, ink=CREAM, dy=-34):
    if t0 <= t < t1:
        a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
        hud.tag(d, pt, text, size, fill, ink, dy=dy, a=a)


def flash(d, t):
    a = 235 * max(0.0, 1 - abs(t - T_BACK + 0.02) / 0.14)
    if a > 0:
        d.rectangle((0, 0, W, H), fill=CREAM + (int(a),))


def fifth_caption(d, t):
    if not (T_FIFTH <= t < T_PAN2):
        return
    a = int(255 * hud.ease((t - T_FIFTH) / 0.22))
    a2 = int(255 * hud.ease((t - T_FIFTH - 0.35) / 0.22))
    hud.chip(d, W // 2, 345, "JUNTAS, PESAM CERCA DE 1/5", 46, TEAL, CREAM, a)
    if a2 > 0:
        hud.chip(d, W // 2, 431, "DE TODOS OS HUMANOS", 46, CREAM, INK, a2)


def draw(d, t, row, L):
    flash(d, t)
    for y in range(0, 300):                              # a soft dark band keeps the title calm
        a = int(110 * min(1.0, (300 - y) / 150.0))
        d.line((0, y, W, y), fill=(30, 18, 10, a))
    hud.title(d, ("QUANTAS FORMIGAS", "EXISTEM NO MUNDO?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    fifth_caption(d, t)
    if T_GANTS1 - 0.1 <= t < T_BACK:
        a = int(255 * hud.ease((t - T_GANTS1 + 0.1) / 0.3))
        hud.outlined(d, W // 2, 425, "ESTIMATIVA DE CIENTISTAS (2022)", 34, (255, 240, 220), a=a)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "CERCA DE 20 QUATRILHÕES", "um 20 seguido de 15 zeros: formigas na Terra"),
                                (GOLD, "2,5 MILHÕES POR PESSOA", "20 quatrilhões divididos por 8 bilhões de pessoas"),
                                (RED, "PESAM 1/5 DOS HUMANOS", "todas as formigas juntas, contra todos nós")],
                 NEXT, y0=1270)
        return

    # ---- labels in the scene ----
    tag_fade(d, p["you"], "VOCÊ", t, T_DIV1, T_PAN1 + 0.3, 36)
    tag_fade(d, p["mound"], "SUA PARTE", t, T_MOUND0 + 0.6, T_PAN1 + 0.3, 36, GOLD, INK)
    tag_fade(d, p["crowd"], "TODOS OS HUMANOS", t, T_CROWD + 0.5, T_PAN2 + 0.2, 32, CREAM, INK)
    tag_fade(d, p["pile"], "TODAS AS FORMIGAS", t, T_PILE1 + 0.4, T_PILES[0] - 0.1, 32, TEAL, CREAM)
    tag_fade(d, p["pile"], "5 MONTES IGUAIS", t, T_LEVEL + 0.2, T_PAN2 + 0.2, 32, TEAL, CREAM)
    tag_fade(d, p["belt"], "TRÓPICOS", t, T_GANTS1, T_BACK - 0.05, 34, GOLD, INK, dy=0)

    # ---- the number at the bottom ----
    if t < T_CNT0:
        panel(d, "FORMIGAS CONTADAS", "1", "QUANTAS NO MUNDO?" if t >= 0.3 else None, CREAM, INK)
    elif t < T_DIV:
        s, z = count_str(t)
        landed = t >= T_LAND
        last = max([g for g in GROUPS if t >= g] or [-9])
        pop = 1 + 0.08 * max(0.0, 1 - (t - last) / 0.15) if not landed else 1 + 0.10 * max(0.0, 1 - (t - T_LAND) / 0.25)
        if landed:
            sub, sf, si = ("UM 20 SEGUIDO DE 15 ZEROS", GOLD, INK) if t >= T_ZEROS else ("CERCA DE 20 QUATRILHÕES", TEAL, CREAM)
        else:
            nm = mag_name(t)
            sub, sf, si = (f"{nm}…  ZEROS: {z}", CREAM, INK) if nm else (None, None, None)
        panel(d, "FORMIGAS NO MUNDO", s, sub, sf, si, TEAL if landed else INK, pop=pop)
    elif t < T_PAN1 + 0.6:
        k = row["mound_k"]
        done = k >= 0.999
        v = hud.num(round(PER * k / 1000) * 1000 if not done else PER)
        panel(d, "FORMIGAS POR PESSOA", v, "CERCA DE 2,5 MILHÕES" if done else "20 QUATRILHÕES ÷ 8 BILHÕES",
              TEAL if done else CREAM, CREAM if done else INK, TEAL if done else INK,
              pop=1 + 0.10 * max(0.0, 1 - (t - T_MOUND1) / 0.25) if done else 1.0)
    elif t < T_PAN2 + 0.4:
        n = row["piles"]
        level = t >= T_LEVEL
        last = max([tp for tp in (T_PILE1,) + T_PILES if t >= tp] or [-9])
        panel(d, "MONTES IGUAIS DE FORMIGAS", str(n), "5 MONTES = TODOS OS HUMANOS" if level else
              ("1 MONTE = TODAS AS FORMIGAS" if n >= 1 else "TODOS OS HUMANOS NA GANGORRA"),
              TEAL if level else CREAM, CREAM if level else INK, TEAL if level else INK,
              pop=1 + 0.10 * max(0.0, 1 - (t - last - 0.15) / 0.25))
    else:
        panel(d, "FORMIGAS NO MUNDO", dots(BIG), "CERCA DE 20 QUATRILHÕES", TEAL, CREAM, TEAL)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
