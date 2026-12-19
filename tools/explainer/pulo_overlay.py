"""Captions, counters and sound for pulo.py.   python tools/explainer/pulo_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

# keep in step with pulo.py
END, T_REW, T_G0, T_G1, T_CROWD0 = 47.0, 1.8, 4.4, 10.4, 14.2
T_SQUAT, T_C3, T_C2, T_C1, T_JUMP = 17.0, 17.6, 18.3, 19.0, 19.7
T_GLOBE0, T_IN1, T_OUT0, T_BACK0, T_LAND, T_CARD = 22.0, 25.5, 35.8, 38.4, 40.2, 42.0
T_HIT = T_LAND + 0.4
CAPS = [
    (0.2, "8 BILHÕES DE PESSOAS NO AR. E AGORA?", RED, CREAM),
    (T_REW, "CALMA. VOLTA A FITA…", TEAL, CREAM),
    (3.4, "PRIMEIRO: JUNTAR TODO MUNDO", CREAM, INK),
    (6.6, "OMBRO A OMBRO: 4 PESSOAS POR M²", CREAM, INK),
    (T_G1, "8 BILHÕES CABEM EM 2.000 KM²", TEAL, CREAM),
    (12.3, "POUCO MAIS QUE A CIDADE DE SÃO PAULO", CREAM, INK),
    (14.9, "JUNTOS: 500 BILHÕES DE KG", CREAM, INK),
    (T_SQUAT, "TODO MUNDO AGACHA…", CREAM, INK),
    (T_JUMP, "JÁ! TODO MUNDO PULA 30 CM", TEAL, CREAM),
    (20.9, "PAUSA! TODO MUNDO NO AR", CREAM, INK),
    (T_GLOBE0 + 0.2, "O PULO EMPURRA A TERRA PRO OUTRO LADO", CREAM, INK),
    (24.3, "QUANTO ELA SE MOVEU? LUPA NELA", GOLD, INK),
    (25.9, "MOVEU 1 MILÍMETRO? NÃO.", CREAM, INK),
    (27.5, "1 MICRÔMETRO? TAMBÉM NÃO.", CREAM, INK),
    (29.4, "1 NANÔMETRO? AINDA NÃO.", CREAM, INK),
    (30.9, "MENOS QUE A LARGURA DE UM ÁTOMO", RED, CREAM),
    (32.2, "E O ZOOM CONTINUA…", CREAM, INK),
    (34.0, "MILHARES DE VEZES MENOR QUE UM ÁTOMO", TEAL, CREAM),
    (T_OUT0 + 0.2, "A TERRA TEM 6 SEPTILHÕES DE KG", GOLD, INK),
    (37.5, "10 TRILHÕES DE VEZES MAIS QUE NÓS", GOLD, INK),
    (39.2, "E QUANDO TODO MUNDO CAI…", CREAM, INK),
    (T_HIT, "…A TERRA VOLTA PRO LUGAR. NADA MUDA.", TEAL, CREAM),
]
CUES = [(0.2, "slide-down.wav", 0.5), (0.9, "squeak.wav", 0.3), (T_REW, "zip-up.wav", 0.6), (3.4, "squeak.wav", 0.35),
        (4.6, "zip-up.wav", 0.35), (6.6, "puff.wav", 0.3), (8.4, "puff.wav", 0.3), (T_G1, "ding.wav", 0.6),
        (12.3, "sparkle.wav", 0.4), (14.9, "puff.wav", 0.4), (T_SQUAT, "squeak.wav", 0.45), (T_C3, "ding.wav", 0.4),
        (T_C2, "ding.wav", 0.45), (T_C1, "ding.wav", 0.5), (T_JUMP, "boing.wav", 0.75), (T_JUMP + 0.1, "zip-up.wav", 0.4),
        (20.9, "squeak.wav", 0.35), (23.3, "slide-down.wav", 0.4), (24.2, "boing.wav", 0.35), (25.9, "puff.wav", 0.35),
        (26.6, "zip-up.wav", 0.4), (27.5, "puff.wav", 0.35), (28.5, "zip-up.wav", 0.4), (29.4, "puff.wav", 0.35),
        (30.3, "zip-up.wav", 0.4), (30.9, "ding.wav", 0.5), (32.0, "zip-up.wav", 0.5), (33.0, "zip-up.wav", 0.4),
        (34.0, "power-up.wav", 0.6), (34.1, "sparkle.wav", 0.45), (T_OUT0 + 0.2, "ding.wav", 0.45), (37.5, "ding.wav", 0.5),
        (T_LAND, "slide-down.wav", 0.45), (T_HIT, "puff.wav", 0.7), (T_HIT + 0.9, "squeak.wav", 0.4),
        (T_CARD, "sparkle.wav", 0.5)]
# (zeta of the level, label under the thing in the lens, value in the counter, line under the counter)
LADDER = [(3.0, "GRÃO DE AREIA: 1 MILÍMETRO", "MENOS DE 1 MILÍMETRO", "NA LUPA: UM GRÃO DE AREIA"),
          (6.0, "BACTÉRIA: 1 MICRÔMETRO", "MENOS DE 1 MICRÔMETRO", "MIL VEZES MENOR QUE O GRÃO DE AREIA"),
          (9.0, "MOLÉCULA DE AÇÚCAR: 1 NANÔMETRO", "MENOS DE 1 NANÔMETRO", "MIL VEZES MENOR QUE A BACTÉRIA"),
          (10.0, "ÁTOMO: 0,1 NANÔMETRO", "MENOS QUE UM ÁTOMO", "UM ÁTOMO: 0,0000000001 M")]
ZEND = 13.13
SHIFT_TXT = "0,00000000000002 M"


def people(n):
    return hud.num(int(round(n / 1e6)) * 1000000)


def bracket(d, cx, y, half, a):
    """A horizontal measure mark: |-----|"""
    c = CREAM + (a,)
    k = (38, 22, 12, a)
    for (x0, y0, x1, y1) in ((cx - half, y - 5, cx + half, y + 5), (cx - half - 5, y - 20, cx - half + 5, y + 20),
                             (cx + half - 5, y - 20, cx + half + 5, y + 20)):
        d.rounded_rectangle((x0 - 3, y0 - 3, x1 + 3, y1 + 3), 5, fill=k)
    for (x0, y0, x1, y1) in ((cx - half, y - 5, cx + half, y + 5), (cx - half - 5, y - 20, cx - half + 5, y + 20),
                             (cx + half - 5, y - 20, cx + half + 5, y + 20)):
        d.rounded_rectangle((x0, y0, x1, y1), 4, fill=c)


def label_chip(d, text):
    hud.chip(d, hud.W // 2, 1556, text, 38, INK, CREAM, pad=(22, 12))


def draw(d, t, row, L):
    hud.title(d, ("E SE TODO MUNDO PULASSE", "AO MESMO TEMPO?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    W, H = hud.W, hud.H
    zeta = row["zeta"]

    def fade(t0, t1, f=0.2):
        return int(255 * hud.ease((t - t0) / f) * hud.ease((t1 - t) / f)) if t0 < t < t1 else 0

    for (t0, t1, key, label, fill, ink, dy) in (
            (0.3, T_REW, "you", "VOCÊ", TEAL, CREAM, -40), (15.6, T_C3, "you", "VOCÊ", TEAL, CREAM, -40),
            (T_HIT + 0.5, T_CARD, "you", "VOCÊ", TEAL, CREAM, -40),
            (T_G1 + 0.1, T_CROWD0 + 0.2, "dot", "TODO MUNDO AQUI", TEAL, CREAM, -74),
            (T_GLOBE0 + 1.2, 23.6, "dot", "TODO MUNDO AQUI", TEAL, CREAM, -74)):
        a = fade(t0, t1)
        if a and 0.24 < p[key][1] < 0.80:
            hud.tag(d, p[key], label, 36, fill, ink, dy=dy, a=a)

    # inside the magnifier: what the thing in view is, and at the end the Earth's shift itself
    if T_IN1 - 0.3 < t < T_OUT0 + 0.3:
        cx, cy = p["lc"][0] * W, p["lc"][1] * H
        u = (p["lr"][0] - p["lc"][0]) * W                  # pixels per lens unit
        lens_in = hud.ease((t - T_IN1 + 0.3) / 0.3) * hud.ease((T_OUT0 + 0.3 - t) / 0.3)
        for (z0, label, _, _) in LADDER:
            a = int(255 * lens_in * max(0.0, 1 - abs(zeta - z0) / 0.045))
            if a > 0:
                s = 10 ** (zeta - z0)
                bracket(d, cx, cy + 1.02 * u * s, 1.1 * u * s, a)
                hud.chip(d, cx, cy + 1.02 * u + 62, label, 34, CREAM, INK, a, pad=(18, 10), maxw=W - 330)
        a = int(255 * lens_in * hud.ease((zeta - 13.0) / 0.12)) if zeta > 13.0 else 0
        if a > 0:
            hud.chip(d, cx, cy - 0.62 * u, "O QUANTO A TERRA SE MOVEU", 34, TEAL, CREAM, a, pad=(18, 10))
            hud.chip(d, cx, cy + 0.62 * u, "TUDO EM VOLTA: 1 ÁTOMO", 30, CREAM, INK, a, pad=(16, 9))

    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "8 BILHÕES EM 2.000 KM²", "ombro a ombro: pouco mais que a cidade de São Paulo"),
                                (GOLD, "TERRA: 6 SEPTILHÕES DE KG", "10 trilhões de vezes mais que todos nós juntos"),
                                (RED, "ELA SE MOVE MENOS QUE 1 ÁTOMO", "milhares de vezes menos, e volta quando a gente cai")],
                 "PRÓXIMO: E SE A TERRA PARASSE DE GIRAR?", y0=1240)
        return

    # the counter
    sub = None
    if t < T_REW:
        hud.counter(d, "8.000.000.000 NO AR", fill=RED, ink=CREAM)
        sub = "E O CHÃO, AGUENTA?"
    elif t < 14.9:
        n = row["count"]
        done = t >= T_G1
        hud.counter(d, f"PESSOAS: {people(n)}", fill=TEAL if done else CREAM, ink=CREAM if done else INK)
        km2 = int(round(n / 4e6 / 10.0)) * 10
        sub = f"ÁREA OCUPADA: {hud.num(km2)} KM²" if t < 12.3 else "2.000 KM²  ·  SÃO PAULO: 1.521 KM²"
    elif t < T_C3:
        kg = 5e11 * hud.ease((t - 14.9) / 1.3)
        hud.counter(d, f"{hud.num(int(round(kg / 1e9)) * 1000000000)} KG")
        sub = "8 BILHÕES × UNS 60 KG CADA"
    elif t < T_JUMP:
        n, t0 = (3, T_C3) if t < T_C2 else (2, T_C2) if t < T_C1 else (1, T_C1)
        k = hud.ease((t - t0) / 0.18)
        hud.chip(d, W // 2, 1640, str(n), int(70 + 50 * k), GOLD, INK, pad=(60, 26))
        sub = "TODO MUNDO JUNTO…"
    elif t < T_GLOBE0 + 0.2:
        hud.counter(d, f"ALTURA DO PULO: {int(round(row['h']))} CM", fill=TEAL, ink=CREAM)
        sub = "8 BILHÕES AO MESMO TEMPO"
    elif t < T_OUT0 + 0.2:
        label_chip(d, "A TERRA SE MOVEU:")
        if zeta >= ZEND - 0.03:
            hud.counter(d, SHIFT_TXT, fill=TEAL, ink=CREAM, y=1660)
            sub = "UM ÁTOMO É UMAS 5.000 VEZES MAIOR"
        elif t < 25.9:
            hud.counter(d, "???", y=1660)
            sub = "DÁ PRA VER? DÁ PRA MEDIR?"
        else:
            cur = LADDER[0]
            for lv in LADDER:
                if zeta >= lv[0] - 0.03:
                    cur = lv
            hud.counter(d, cur[2], fill=RED if cur[0] == 10.0 else CREAM, ink=CREAM if cur[0] == 10.0 else INK, y=1660)
            sub = cur[3] if zeta < 10.4 else "MAIS ZOOM… MAIS ZOOM…"
        hud.outlined(d, W // 2, 1756, sub, 38, (255, 240, 220))
        return
    elif t < 39.2:
        label_chip(d, "A TERRA PESA:")
        hud.chip(d, W // 2, 1660, "6.000.000.000.000.000.000.000.000 KG", 62, GOLD, INK, pad=(24, 22), maxw=W - 110)
        hud.outlined(d, W // 2, 1756, "NÓS, JUNTOS: 500.000.000.000 KG", 38, (255, 240, 220))
        return
    elif t < T_HIT:
        label_chip(d, "A TERRA SE MOVEU:")
        hud.counter(d, SHIFT_TXT, fill=TEAL, ink=CREAM, y=1660)
        hud.outlined(d, W // 2, 1756, "MAS TODO MUNDO AINDA VAI CAIR…", 38, (255, 240, 220))
        return
    else:
        label_chip(d, "A TERRA SE MOVEU:")
        hud.counter(d, "NO FINAL: ZERO", fill=TEAL, ink=CREAM, y=1660)
        hud.outlined(d, W // 2, 1756, "O PLANETA NEM SENTIU", 38, (255, 240, 220))
        return
    if sub:
        hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
