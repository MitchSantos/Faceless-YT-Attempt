"""Captions, counters and sound for gelo.py.   python tools/explainer/gelo_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: water expands about 9% when it freezes, so ice is less dense than water (about 0,92 against 1,0; the
density counter shows 1 / (1 + volume growth), which lands on 0,92 at +9%). That is why ice floats and why about
90% of an iceberg is under the water. Lakes freeze from the top down; the ice on top keeps the water below liquid,
so fish survive the winter. The cup counter is the cube's own submerged share in the scene (it settles at 90%).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

# keep in step with gelo.py
END = 45.0
T_PAN1, T_PAN1B = 7.4, 9.0
T_FRZ0, T_FRZ1 = 12.4, 15.6
T_PAN2, T_PAN2B = 20.0, 21.6
T_REV0, T_REV1 = 23.0, 26.0
T_PAN3, T_PAN3B = 29.8, 31.4
T_ICE0, T_ICE1 = 32.0, 35.0
T_WALK0, T_WALK1 = 35.2, 36.8
T_FISH0, T_FISH1 = 36.4, 38.8
T_CARD = 40.0
T_FROZEN = 16.2                       # every molecule has locked in (see freeze_k in gelo.py)

BLUE, ICE = (40, 110, 170), (214, 236, 242)
NEXT = "PRÓXIMO: JÁ EXISTIU UM BARALHO IGUAL AO SEU?"
CAPS = [
    (-1.0, "A MAIORIA DOS SÓLIDOS AFUNDA…", TEAL, CREAM),
    (2.3, "A PEDRA AFUNDA. O GELO, NÃO.", CREAM, INK),
    (4.6, "MAS GELO É SÓ ÁGUA SÓLIDA!", GOLD, INK),
    (T_PAN1 + 0.8, "DE PERTO: MOLÉCULAS DE ÁGUA", CREAM, INK),
    (10.4, "NA ÁGUA LÍQUIDA: BAGUNÇA E APERTO", CREAM, INK),
    (T_FRZ0, "AO CONGELAR, ELAS SE ENCAIXAM…", CREAM, INK),
    (14.2, "…EM ANÉIS, COM BURACOS NO MEIO", CREAM, INK),
    (T_FROZEN, "O GELO OCUPA 9% MAIS ESPAÇO!", TEAL, CREAM),
    (17.9, "MESMA ÁGUA, MAIS ESPAÇO: MENOS DENSO", CREAM, INK),
    (19.0, "POR ISSO O GELO BOIA", GOLD, INK),
    (T_PAN2B - 0.4, "E UM ICEBERG? SÓ A PONTA APARECE…", CREAM, INK),
    (T_REV1, "90% FICA ESCONDIDO DEBAIXO D'ÁGUA", TEAL, CREAM),
    (27.8, "DAÍ VEM “É SÓ A PONTA DO ICEBERG”", GOLD, INK),
    (T_PAN3 + 0.6, "E UM LAGO, NO INVERNO?", CREAM, INK),
    (T_ICE0 + 0.3, "ELE CONGELA DE CIMA PRA BAIXO", CREAM, INK),
    (T_WALK0, "O GELO FICA EM CIMA, COMO UMA TAMPA…", CREAM, INK),
    (T_FISH0 + 0.6, "…E A ÁGUA EMBAIXO CONTINUA LÍQUIDA", CREAM, INK),
    (38.4, "POR ISSO OS PEIXES PASSAM O INVERNO", TEAL, CREAM),
]
CUES = [(0.05, "sparkle.wav", 0.45), (0.3, "squeak.wav", 0.35), (0.42, "puff.wav", 0.5), (1.25, "puff.wav", 0.45),
        (1.0, "slide-down.wav", 0.4), (2.3, "boing.wav", 0.4), (4.6, "ding.wav", 0.5),
        (T_PAN1, "zip-up.wav", 0.45), (10.4, "squeak.wav", 0.3), (T_FRZ0, "power-up.wav", 0.5),
        (14.2, "sparkle.wav", 0.4), (T_FROZEN, "ding.wav", 0.7), (T_FROZEN + 0.05, "sparkle.wav", 0.45),
        (17.9, "squeak.wav", 0.3), (19.0, "boing.wav", 0.45), (T_PAN2, "zip-up.wav", 0.45),
        (T_REV0, "slide-down.wav", 0.5), (T_REV1, "ding.wav", 0.7), (T_REV1 + 0.1, "boing.wav", 0.4),
        (27.8, "sparkle.wav", 0.4), (T_PAN3, "zip-up.wav", 0.45), (T_ICE0, "power-up.wav", 0.45),
        (T_ICE1, "ding.wav", 0.5), (T_WALK0 + 0.4, "squeak.wav", 0.3), (T_WALK0 + 1.0, "squeak.wav", 0.3),
        (T_FISH0 + 0.6, "puff.wav", 0.35), (38.4, "ding.wav", 0.65), (38.5, "sparkle.wav", 0.45),
        (T_CARD, "sparkle.wav", 0.5)]
CUES = sorted(CUES)


def fade(t, t0, t1, d=0.2):
    return int(255 * hud.ease((t - t0) / d) * hud.ease((t1 - t) / d))


def tag_fade(d, pt, text, t, t0, t1, size=34, fill=TEAL, ink=CREAM, dy=-34):
    if t0 <= t < t1 and pt[1] > 0.235:
        hud.tag(d, pt, text, size, fill, ink, dy=dy, a=fade(t, t0, t1))


def draw(d, t, row, L):
    for y in range(0, 300):                              # a soft dark band keeps the title calm
        a = int(110 * min(1.0, (300 - y) / 150.0))
        d.line((0, y, W, y), fill=(30, 18, 10, a))
    hud.title(d, ("POR QUE O GELO", "FLUTUA?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "+9% DE VOLUME", "a água se expande quando congela"),
                                (GOLD, "0,92 CONTRA 1,0", "o gelo é menos denso que a água: boia"),
                                (BLUE, "90% ESCONDIDO", "debaixo d'água: só a ponta do iceberg aparece")],
                 NEXT, y0=1270)
        return

    # ---- labels in the scene ----
    tag_fade(d, p["you"], "VOCÊ", t, -1.0, 2.2, 38)
    tag_fade(d, p["pebble"], "PEDRA", t, 0.15, T_PAN1, 32, CREAM, INK)
    tag_fade(d, p["cube"], "GELO", t, 0.6, T_PAN1, 32, ICE, INK)
    tag_fade(d, p["liq"], "ÁGUA LÍQUIDA", t, T_PAN1B, T_FRZ0 + 0.4, 34, BLUE, CREAM, dy=0)
    tag_fade(d, p["mark0"], "ANTES", t, T_FRZ0 + 1.2, T_PAN2, 28, (70, 52, 40), CREAM, dy=0)
    tag_fade(d, p["mark1"], "GELO: +9%", t, T_FROZEN, T_PAN2, 32, TEAL, CREAM)
    tag_fade(d, p["you2"], "VOCÊ", t, T_PAN2B, T_REV0 + 0.6, 36)
    tag_fade(d, p["tip"], "A PONTA: 10%", t, T_PAN2B + 0.4, T_PAN3, 32, ICE, INK)
    tag_fade(d, p["under"], "90% DEBAIXO D'ÁGUA", t, T_REV1 + 0.2, T_PAN3, 34, TEAL, CREAM, dy=0)
    if row["ice"] > 0.25:
        tag_fade(d, p["lakeIce"], "GELO", t, T_ICE0 + 1.0, T_FISH0 + 0.4, 30, ICE, INK, dy=0)
    tag_fade(d, p["lakeWater"], "ÁGUA LÍQUIDA", t, T_ICE1 + 0.2, T_FISH0 + 0.4, 32, BLUE, CREAM, dy=0)
    tag_fade(d, p["you3"], "VOCÊ", t, T_PAN3B, T_ICE0 + 1.0, 34)
    tag_fade(d, p["you3"], "VOCÊ", t, T_WALK0 + 0.2, T_FISH0 + 0.4, 32)
    tag_fade(d, p["fish"], "VIVO!", t, T_FISH1 - 0.2, T_CARD, 32, GOLD, INK, dy=30)

    # ---- the number at the bottom ----
    sub = None
    if t < T_PAN1 + 0.6:
        s = row["sub"]
        settled = t > 3.2
        hud.counter(d, f"PARTE SUBMERSA: {int(round(s * 100))}%", fill=ICE, ink=INK)
        sub = "O GELO BOIA, MAS QUASE TODO SUBMERSO" if settled else "A PEDRA VAI PRO FUNDO"
    elif t < T_PAN2 + 0.4:
        k = row["col"]
        v = 9 * k
        dens = 1 / (1 + 0.09 * k)
        done = k > 0.999
        hud.counter(d, f"VOLUME: +{int(round(v))}%", fill=TEAL if done else CREAM, ink=CREAM if done else INK)
        sub = f"DENSIDADE: {hud.num(dens, 2)}" + ("  (ÁGUA: 1,0)" if done else "")
    elif t < T_PAN3 + 0.4:
        k = hud.ease((t - T_REV0) / (T_REV1 - T_REV0)) if t > T_REV0 else 0.0
        hidden = int(round(90 * k))
        done = k > 0.999
        hud.counter(d, f"ESCONDIDO: {hidden}%" if k > 0 else "ESCONDIDO: ?", fill=TEAL if done else CREAM, ink=CREAM if done else INK)
        sub = "DEBAIXO D'ÁGUA" if done else "QUANTO DO ICEBERG NÃO SE VÊ?"
    else:
        hud.counter(d, "GELO 0,92 × ÁGUA 1,0", fill=ICE, ink=INK)
        sub = "O MAIS LEVE FICA EM CIMA"
    if sub:
        hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
