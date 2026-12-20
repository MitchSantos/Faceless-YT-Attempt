"""Captions, counters and sound for cerebro.py.   python tools/explainer/cerebro_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: the "you only use 10% of your brain" idea is a myth: brain scans show all regions are used, just not all at
once. Different areas work for seeing (at the back of the brain), moving and talking. The brain is about 2% of the
body's weight (about 1.4 kg) but uses about 20% of the body's energy at rest.
The brain counter is the clay model's own share: labels.json "used" is the % of the model's surface whose pieces have
lit at least once (it reaches 100%), "now" the % lit at this moment (never all of it). The pie counters run 0 -> 2%
and 0 -> 20% with the wedges.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, DIM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# keep in step with cerebro.py
END = 45.0
T_Q, T_Q1, T_TEST, T_TURN, T_SEE = 2.4, 4.4, 3.6, 5.0, 5.8
T_WALK0, T_WALK1, T_TALK, T_MONT, MONT_DT = 10.6, 13.8, 16.2, 21.8, 0.65
T_ALL = T_MONT + 7 * MONT_DT + 0.45
T_PAN, T_PANB, T_W0, T_W1, T_E0, T_E1 = 29.2, 30.8, 31.2, 32.6, 33.6, 35.4
T_BACK, T_CARD = 36.6, 40.0
W_PCT, E_PCT = 2.0, 20.0
NEXT = "PRÓXIMO: QUÃO LONGE CAIU ESSE RAIO?"

CAPS = [
    (-1.0, "SÓ 10%?", GOLD, INK),
    (1.3, "DIZEM QUE O RESTO FICA PARADO…", CREAM, INK),
    (T_TEST, "VAMOS VER O QUE ACENDE", CREAM, INK),
    (T_TURN, "VOCÊ VÊ UMA BORBOLETA…", CREAM, INK),
    (T_SEE + 0.5, "VER USA A PARTE DE TRÁS", TEAL, CREAM),
    (T_WALK0, "VOCÊ VAI ATRÁS DELA…", CREAM, INK),
    (T_WALK0 + 1.1, "ANDAR USA OUTRA ÁREA", TEAL, CREAM),
    (T_TALK, "VOCÊ DIZ “OI!”…", CREAM, INK),
    (T_TALK + 1.0, "FALAR USA OUTRAS ÁREAS", TEAL, CREAM),
    (T_MONT - 0.5, "EXAMES DO CÉREBRO MOSTRAM:", GOLD, INK),
    (T_MONT + 1.0, "CADA TAREFA USA ÁREAS DIFERENTES", CREAM, INK),
    (T_MONT + 3.0, "E TODAS AS ÁREAS SÃO USADAS", CREAM, INK),
    (T_ALL, "100% (NÃO TUDO DE UMA VEZ)", TEAL, CREAM),
    (T_PAN, "E QUANTO ELE PESA?", CREAM, INK),
    (T_W0, "CERCA DE 1,4 KG…", CREAM, INK),
    (T_W1, "CERCA DE 2% DO PESO DO CORPO", TEAL, CREAM),
    (T_E0 - 0.4, "MAS QUANTA ENERGIA ELE GASTA?", GOLD, INK),
    (T_E1, "CERCA DE 20% DA ENERGIA DO CORPO", TEAL, CREAM),
    (T_BACK, "O MITO DOS 10% É FALSO", RED, CREAM),
    (T_BACK + 1.7, "VOCÊ USA TUDO, SÓ NÃO DE UMA VEZ", TEAL, CREAM),
]
CUES = [(0.05, "sparkle.wav", 0.45), (0.5, "squeak.wav", 0.3), (1.3, "boing.wav", 0.35),
        (T_Q, "zip-up.wav", 0.4), (T_TEST, "slide-down.wav", 0.45), (T_TURN - 0.8, "sparkle.wav", 0.35),
        (T_SEE, "power-up.wav", 0.45), (T_SEE + 0.5, "ding.wav", 0.6),
        (T_WALK0 + 0.2, "power-up.wav", 0.4), (T_WALK0 + 1.1, "ding.wav", 0.6),
        (T_TALK - 0.3, "squeak.wav", 0.35), (T_TALK + 0.3, "boing.wav", 0.4), (T_TALK + 1.0, "ding.wav", 0.6),
        (T_MONT - 0.5, "zip-up.wav", 0.4), (T_ALL, "ding.wav", 0.75), (T_ALL + 0.05, "sparkle.wav", 0.5),
        (T_PAN, "zip-up.wav", 0.45), (T_W0, "power-up.wav", 0.35), (T_W1, "ding.wav", 0.55),
        (T_E0, "power-up.wav", 0.45), (T_E1, "ding.wav", 0.7), (T_E1 + 0.05, "sparkle.wav", 0.45),
        (T_BACK, "puff.wav", 0.5), (T_BACK + 0.1, "slide-down.wav", 0.4), (T_BACK + 1.7, "ding.wav", 0.6),
        (T_BACK + 1.9, "boing.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)]
CUES += [(T_MONT + MONT_DT * k, "squeak.wav", 0.22) for k in range(8)]
CUES = sorted(CUES)


def fade(t, t0, t1, d=0.2):
    return int(255 * hud.ease((t - t0) / d) * hud.ease((t1 - t) / d))


def tag_fade(d, pt, text, t, t0, t1, size=34, fill=TEAL, ink=CREAM, dy=-34):
    if t0 <= t < t1 and pt[1] > 0.235:
        hud.tag(d, pt, text, size, fill, ink, dy=dy, a=fade(t, t0, t1))


def box_panel(d, y0=1500, h=300):
    d.rounded_rectangle((70 + 5, y0 + 7, W - 70 + 5, y0 + h + 7), 30, fill=(20, 10, 4, 90))
    d.rounded_rectangle((70, y0, W - 70, y0 + h), 30, fill=CREAM + (246,))


def fit(d, s, fs, maxw):
    while d.textlength(s, font=hud.F(fs)) > maxw and fs > 26:
        fs -= 2
    return fs


def panel(d, label, value, sub=None, sub_fill=TEAL, sub_ink=CREAM, ink=INK, pop=1.0, y0=1500, h=300):
    """The bottom counter panel: a label, a number, an optional chip under it."""
    box_panel(d, y0, h)
    d.text((W // 2, y0 + 48), label, font=hud.F(fit(d, label, 34, W - 200)), fill=DIM + (255,), anchor="mm")
    fs = int(fit(d, value, 92, W - 200) * pop)
    d.text((W // 2, y0 + 128), value, font=hud.F(fs), fill=ink + (255,), anchor="mm")
    if sub:
        hud.chip(d, W // 2, y0 + 228, sub, 40, sub_fill, sub_ink, pad=(24, 12))


def pies_panel(d, t, y0=1500, h=300):
    """Two counters side by side: the brain's share of the body's weight and of its energy."""
    box_panel(d, y0, h)
    w = W_PCT * hud.ease((t - T_W0) / (T_W1 - T_W0)) if t > T_W0 else 0.0
    e = E_PCT * hud.ease((t - T_E0) / (T_E1 - T_E0)) if t > T_E0 else 0.0
    for cx, label, v, t0, t1, dec in ((290, "DO PESO", w, T_W0, T_W1, 1), (W - 290, "DA ENERGIA", e, T_E0, T_E1, 0)):
        d.text((cx, y0 + 46), label, font=hud.F(34), fill=DIM + (255,), anchor="mm")
        done = t >= t1
        s = "?" if t < t0 else (hud.num(round(v)) if done else hud.num(v, dec)) + "%"
        pop = 1 + 0.12 * max(0.0, 1 - (t - t1) / 0.25) if done else 1.0
        d.text((cx, y0 + 132), s, font=hud.F(int(96 * pop)), fill=(TEAL if done else INK) + (255,), anchor="mm")
        d.text((cx, y0 + 214), "CERCA DE", font=hud.F(30), fill=DIM + (255 if done else 0,), anchor="mm")
    d.line((W // 2, y0 + 40, W // 2, y0 + h - 40), fill=DIM + (120,), width=4)
    hud.chip(d, W // 2, y0 + h - 8, "O CÉREBRO", 34, TEAL, CREAM, pad=(20, 8))


def flash(d, t):
    a = 235 * max(0.0, 1 - abs(t - T_BACK + 0.02) / 0.14)
    if a > 0:
        d.rectangle((0, 0, W, H), fill=CREAM + (int(a),))


def bubble(d, pt, text, a):
    """A speech bubble to the right of VOCÊ's head."""
    if a <= 0:
        return
    x, y = pt[0] * W + 120, pt[1] * H - 40
    f = hud.F(48)
    tw = d.textlength(text, font=f)
    b = (x - tw / 2 - 26, y - 44, x + tw / 2 + 26, y + 40)
    d.polygon([(b[0] + 18, b[3] - 8), (b[0] - 22, b[3] + 26), (b[0] + 44, b[3] - 4)], fill=CREAM + (a,))
    d.rounded_rectangle(b, 26, fill=CREAM + (a,), outline=INK + (a,), width=4)
    d.text((x, y - 2), text, font=f, fill=INK + (a,), anchor="mm")


def draw(d, t, row, L):
    flash(d, t)
    for y in range(0, 300):                              # a soft dark band keeps the title calm
        a = int(110 * min(1.0, (300 - y) / 150.0))
        d.line((0, y, W, y), fill=(30, 18, 10, a))
    hud.title(d, ("VOCÊ SÓ USA 10%", "DO CÉREBRO?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "100% É USADO", "todas as áreas trabalham, só não de uma vez"),
                                (GOLD, "CERCA DE 2% DO PESO", "cerca de 1,4 kg, e 20% da energia em repouso"),
                                (RED, "10%? É MITO", "ver, andar e falar usam áreas diferentes")],
                 NEXT, y0=1270)
        return

    # ---- labels in the scene ----
    tag_fade(d, p["myth"], "10%", t, -1.0, T_TEST + 0.3, 40, GOLD, INK)
    tag_fade(d, p["you"], "VOCÊ", t, T_Q1 - 0.6, T_TURN + 0.6, 36)
    tag_fade(d, p["occip"], "VER", t, T_SEE + 0.4, T_WALK0 + 0.5, 36)
    tag_fade(d, p["motor"], "ANDAR", t, T_WALK0 + 0.9, T_TALK - 0.5, 36)
    tag_fade(d, p["speech"], "FALAR", t, T_TALK + 1.0, T_MONT - 0.3, 36, dy=30)
    bubble(d, p["you"], "OI!", fade(t, T_TALK + 0.2, T_TALK + 3.2))
    tag_fade(d, p["pieW"], "PESO", t, T_PANB - 0.4, T_BACK, 34, CREAM, INK, dy=0)
    tag_fade(d, p["pieE"], "ENERGIA", t, T_PANB - 0.4, T_BACK, 34, CREAM, INK, dy=0)
    tag_fade(d, p["sliceW"], "CÉREBRO: 2%", t, T_W1, T_BACK, 32, TEAL, CREAM, dy=0)
    tag_fade(d, p["sliceE"], "CÉREBRO: 20%", t, T_E1, T_BACK, 32, TEAL, CREAM, dy=0)
    if T_E1 + 0.3 <= t < T_BACK:
        hud.outlined(d, W // 2, 425, "COM O CORPO EM REPOUSO", 34, (255, 240, 220), a=fade(t, T_E1 + 0.3, T_BACK))

    # ---- the number at the bottom ----
    if t < T_TEST + 0.6:
        panel(d, "QUANTO DO CÉREBRO VOCÊ USA?", "10%?", "É O QUE DIZEM", GOLD, INK)
    elif t < T_PAN + 0.6 or t >= T_BACK:
        u, n = row["used"], row["now"]
        done = u > 99.95
        val = "100%" if done else hud.num(u, 0) + "%"
        pop = 1 + 0.10 * max(0.0, 1 - (t - T_ALL) / 0.25) if done and t < T_PAN else 1.0
        panel(d, "PARTES DESTE CÉREBRO QUE JÁ ACENDERAM", val, "ACESAS AGORA: " + hud.num(n, 0) + "%",
              TEAL if done else CREAM, CREAM if done else INK, TEAL if done else INK, pop)
    else:
        pies_panel(d, t)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
