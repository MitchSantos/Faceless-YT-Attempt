"""Captions, counters and sound for som.py.   python tools/explainer/som_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: sound is a vibration that needs something to travel through (air, water, solids). Space is almost empty,
so an explosion there makes no sound you could hear. Astronauts talk by radio. Sound in air goes about 343 m a
second, in water about 1.500 m a second (1500 / 343 = 4,4: more than 4x faster). Movies add the sound for drama.
The lab counters come from labels.json: "lab" is real seconds since the drum was hit (the lab runs 4x slow);
the distances are 343 m/s and 1.500 m/s times that, capped at the 343 m a column stands for.
Sound design: the hook is the loud "movie" version (a stack of booms and a rumble tail); the empty column and the
whole silent replay (from the end of the rewind to the recap card) have no sound at all.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# ---- keep in step with som.py ----
END = 45.0
T_BOOM1, T_Q0, T_Q1, T_CUTB = -0.25, 2.4, 4.6, 5.0
T_HA, T_J1, T_J1B, T_HS, T_J2, T_J2B, T_HR = 6.8, 13.6, 14.4, 15.6, 21.0, 21.8, 22.8
T_CUTA, T_RW0, T_RW1, T_BOOM2 = 29.6, 29.9, 31.1, 31.6
T_RAD0, T_RAD1, T_PUSH0 = 33.0, 35.6, 35.2
T_CARD = 40.0
SLOW, C_AIR, C_WATER, COL_M = 4.0, 343.0, 1500.0, 343.0
A_AIR1 = T_HA + SLOW * COL_M / C_AIR
A_WAT = T_HR + SLOW * COL_M / C_WATER
A_AIR2 = T_HR + SLOW * COL_M / C_AIR
NEXT = "PRÓXIMO: E SE VOCÊ NUNCA CORTASSE O CABELO?"
NAVY = (26, 34, 70)

CAPS = [
    (-1.0, "NOS FILMES: BUUUUM!", GOLD, INK),
    (2.3, "MAS NO ESPAÇO DE VERDADE…", CREAM, INK),
    (3.5, "VOCÊ OUVIRIA ESSA EXPLOSÃO?", TEAL, CREAM),
    (T_CUTB, "NA TERRA, AS BOLINHAS SÃO O AR", CREAM, INK),
    (T_HA, "TUM! O SOM É UMA VIBRAÇÃO…", GOLD, INK),
    (8.5, "…QUE PASSA DE BOLINHA EM BOLINHA", CREAM, INK),
    (A_AIR1, "CHEGOU EM VOCÊ: VOCÊ OUVE!", TEAL, CREAM),
    (12.2, "NO AR: CERCA DE 343 M POR SEGUNDO", CREAM, INK),
    (T_J1 + 0.8, "AGORA, O ESPAÇO: QUASE VAZIO", NAVY, CREAM),
    (T_HS, "MAS QUASE NÃO HÁ O QUE VIBRAR…", NAVY, CREAM),
    (17.5, "A VIBRAÇÃO NÃO TEM POR ONDE IR", CREAM, INK),
    (19.6, "NADA CHEGA: VOCÊ NÃO OUVE NADA", RED, CREAM),
    (T_J2, "E NA ÁGUA? CORRIDA!", CREAM, INK),
    (T_HR, "AR CONTRA ÁGUA… JÁ!", GOLD, INK),
    (A_WAT, "NA ÁGUA, CHEGOU PRIMEIRO!", TEAL, CREAM),
    (24.9, "NA ÁGUA: CERCA DE 1.500 M POR SEGUNDO", CREAM, INK),
    (A_AIR2, "MAIS DE 4× MAIS RÁPIDO QUE NO AR", GOLD, INK),
    (28.2, "O SOM PRECISA DE ALGO PRA ATRAVESSAR", CREAM, INK),
    (T_CUTA, "AGORA SEM O EFEITO DE FILME:", CREAM, INK),
    (T_BOOM2 + 0.3, "NENHUM BARULHO.", CREAM, INK),
    (T_RAD0, "ASTRONAUTAS CONVERSAM POR RÁDIO", CREAM, INK),
    (T_RAD1 - 0.4, "NO ESPAÇO, SILÊNCIO TOTAL", TEAL, CREAM),
    (37.4, "O BUM DOS FILMES É PURO EFEITO", GOLD, INK),
]

# ---- sound: loud "movie" boom, a lab with soft drum hits, then real silence ----
CUES = [  # the movie boom: a stack of hits, then a rumble that dies away
    (0.0, "puff.wav", 1.6), (0.0, "slide-down.wav", 1.3), (0.02, "boing.wav", 0.8), (0.08, "puff.wav", 1.4),
    (0.16, "sparkle.wav", 0.6), (0.2, "puff.wav", 1.2), (0.3, "slide-down.wav", 0.9), (0.42, "puff.wav", 0.9),
    (0.62, "puff.wav", 0.7), (0.85, "puff.wav", 0.5), (1.1, "puff.wav", 0.35), (1.4, "puff.wav", 0.22),
    (2.3, "squeak.wav", 0.4), (3.5, "ding.wav", 0.45), (T_CUTB, "zip-up.wav", 0.35),
    # the air column: the drum, then the push reaches VOCÊ
    (T_HA - 0.5, "squeak.wav", 0.2), (T_HA, "puff.wav", 0.6), (T_HA + 0.01, "boing.wav", 0.35),
    (A_AIR1, "ding.wav", 0.65), (A_AIR1 + 0.05, "sparkle.wav", 0.35), (12.2, "ding.wav", 0.35),
    (T_J1, "boing.wav", 0.4), (T_J1B, "puff.wav", 0.3),
    # the empty column: the mallet lands in silence (nothing until VOCÊ hops back)
    (T_J2, "boing.wav", 0.4), (T_J2B, "puff.wav", 0.3),
    # the race
    (T_HR - 0.5, "squeak.wav", 0.2), (T_HR, "puff.wav", 0.65), (T_HR + 0.01, "boing.wav", 0.4),
    (A_WAT, "ding.wav", 0.65), (A_WAT + 0.05, "sparkle.wav", 0.35), (24.9, "squeak.wav", 0.25),
    (A_AIR2, "ding.wav", 0.6), (28.2, "squeak.wav", 0.25),
    # back to the diorama and the rewind; after it, total silence until the card
    (T_CUTA, "puff.wav", 0.3), (T_RW0, "zip-up.wav", 0.4), (T_RW0 + 0.32, "zip-up.wav", 0.4),
    (T_RW0 + 0.64, "zip-up.wav", 0.35),
    # the radio: the only thing VOCÊ hears out here (soft blips, so the silence doesn't read as broken audio)
    (T_RAD0 + 0.1, "ding.wav", 0.25), (T_RAD0 + 0.7, "squeak.wav", 0.18), (T_RAD0 + 1.4, "ding.wav", 0.22),
    (T_RAD0 + 2.1, "squeak.wav", 0.16),
    (T_CARD, "ding.wav", 0.45), (T_CARD + 0.05, "sparkle.wav", 0.4),
]
# every cue after the hook plays softer than the movie boom
CUES = [(t, f, v if t < 1.5 else round(v * 0.55, 3)) for t, f, v in CUES]
CUES.sort()


def fade(t, t0, t1, d=0.2):
    return int(255 * max(0.0, min(1.0, hud.ease((t - t0) / d) * hud.ease((t1 - t) / d))))


def tag_at(d, p, text, t, t0, t1, size=34, fill=TEAL, ink=CREAM, dy=-34):
    if p and t0 <= t < t1 and 0.25 < p[1] < 0.8 and 0.04 < p[0] < 0.96:
        hud.tag(d, p, text, size, fill, ink, dy=dy, a=fade(t, t0, t1))


def bubble(d, p, text, k, dur=1.2, size=46, fill=CREAM, ink=INK):
    if not p or not (0 <= k < dur):
        return
    s = 1 + 0.25 * math.sin(math.pi * min(k / 0.18, 1.0)) if k < 0.18 else 1.0
    a = int(255 * hud.ease(k / 0.08) * hud.ease((dur - k) / 0.2))
    hud.chip(d, p[0] * W + 70, p[1] * H - 40, text, int(size * s), fill, ink, a, pad=(18, 10))


def boom_word(d, p, k):
    """The movie's big comic BUUUM over the burst (frame 1 already shows it)."""
    if not p or not (-0.2 <= k < 2.0):
        return
    k = max(k, 0.06)
    s = 1 + 0.3 * math.sin(math.pi * min(k / 0.25, 1.0)) if k < 0.25 else 1.0
    a = int(255 * hud.ease((2.0 - k) / 0.35))
    x = min(max(p[0] * W + 40, 330), W - 330)
    y = p[1] * H - 40
    hud.outlined(d, x, y, "BUUUM!", int(150 * s), (255, 206, 80), a, stroke=12)


def bracket(d, pb, pt, text, a, fill=CREAM, ink=INK):
    """A height bracket on the left of a column with its label."""
    if a <= 0 or not pb or not pt:
        return
    x, y0, y1 = pb[0] * W - 10, pb[1] * H, pt[1] * H
    for w, col in ((11, (38, 22, 12, a)), (5, (255, 250, 240, a))):
        d.line((x, y0, x, y1), fill=col, width=w)
        d.line((x - 16, y0, x + 16, y0), fill=col, width=w)
        d.line((x - 16, y1, x + 16, y1), fill=col, width=w)
    hud.chip(d, x, (y0 + y1) / 2, text, 32, fill, ink, a, pad=(14, 8))


def radio(d, p0, p1, t, t0, t1):
    """Teal radio arcs from one antenna towards the other."""
    if not p0 or not p1 or not (t0 <= t < t1):
        return
    a0 = fade(t, t0, t1, 0.25)
    x0, y0, x1, y1 = p0[0] * W, p0[1] * H, p1[0] * W, p1[1] * H
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for j in range(3):
        ph = ((t - t0) * 1.4 + j / 3) % 1.0
        r = 30 + 130 * ph
        a = int(a0 * min(ph / 0.15, 1.0) * (1 - ph))
        bb = (x0 - r, y0 - r, x0 + r, y0 + r)
        d.arc(bb, ang - 32, ang + 32, fill=(20, 40, 40, a), width=15)
        d.arc(bb, ang - 30, ang + 30, fill=TEAL + (a,), width=9)


def draw(d, t, row, L):
    hud.title(d, ("EXPLOSÃO NO ESPAÇO", "FAZ BARULHO?"), size=76, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "SOM É VIBRAÇÃO", "precisa de algo pra atravessar: ar, água, sólidos"),
                                (GOLD, "AR: CERCA DE 343 M/S", "água: cerca de 1.500 m/s, mais de 4× mais rápido"),
                                (RED, "NO ESPAÇO: SILÊNCIO", "quase vazio; astronautas conversam por rádio")],
                 NEXT, y0=1240)
        return
    setA = t < T_CUTB or t >= T_CUTA
    # ---- small chips under the caption ----
    if T_RW0 <= t < T_RW1 + 0.2:
        hud.chip(d, W // 2, 432, "REBOBINANDO…", 30, (60, 44, 34), CREAM, fade(t, T_RW0, T_RW1 + 0.2), pad=(18, 10))
    for t0, t1 in ((T_HA - 0.3, A_AIR1 + 0.4), (T_HS - 0.3, T_HS + 4.6), (T_HR - 0.3, A_AIR2 + 0.4)):
        if t0 <= t < t1:
            hud.outlined(d, W // 2, 1812, "EM CÂMERA LENTA: 4× MAIS DEVAGAR", 30, (255, 240, 220), a=fade(t, t0, t1))

    if setA:
        boom_word(d, p.get("boomtop"), t)
        if T_BOOM2 + 0.3 <= t < T_RAD0:
            hud.outlined(d, min(max(p["boomtop"][0] * W + 40, 260), W - 260), p["boomtop"][1] * H - 60, "(SILÊNCIO)", 54,
                         (215, 225, 240), fade(t, T_BOOM2 + 0.3, T_RAD0, 0.3), stroke=6)
        tag_at(d, p.get("you"), "VOCÊ", t, -1.0, T_Q0 - 0.1, 40)
        tag_at(d, p.get("you"), "VOCÊ", t, T_Q1 - 1.0, T_CUTB, 40)
        tag_at(d, p.get("you"), "VOCÊ", t, T_CUTA, T_RAD0 - 0.1, 38)
        tag_at(d, p.get("you"), "VOCÊ", t, T_RAD1, T_CARD, 38)
        radio(d, p.get("youant"), p.get("friendant"), t, T_RAD0 + 0.2, T_RAD0 + 1.4)
        radio(d, p.get("friendant"), p.get("youant"), t, T_RAD0 + 1.4, T_RAD1)
        tag_at(d, p.get("friend"), "RÁDIO", t, T_RAD0 + 0.3, T_RAD1, 32, TEAL, CREAM, dy=-50)
    else:
        tag_at(d, p.get("youB"), "VOCÊ", t, T_CUTB, T_HA, 40)
        tag_at(d, p.get("youB"), "VOCÊ", t, T_J2B, T_HR, 36)
        tag_at(d, p.get("airbase"), "AR", t, T_CUTB, T_CUTA, 36, CREAM, INK, dy=34)
        tag_at(d, p.get("spacebase"), "ESPAÇO: QUASE VAZIO", t, T_J1 + 0.4, T_J2 + 0.4, 32, NAVY, CREAM, dy=34)
        tag_at(d, p.get("waterbase"), "ÁGUA", t, T_J2 + 0.4, T_CUTA, 36, (60, 120, 190), CREAM, dy=34)
        tag_at(d, p.get("fish"), "PEIXE", t, T_J2B, T_HR, 32, (230, 130, 50), CREAM, dy=-30)
        bracket(d, p.get("airbot"), p.get("airtop"), "343 M", fade(t, T_HA - 0.8, T_J1))
        bracket(d, p.get("waterbot"), p.get("watertop"), "343 M", fade(t, T_J2B, T_CUTA))
        tag_at(d, p.get("airfront"), "SOM", t, T_HA + 0.2, A_AIR1, 30, TEAL, CREAM, dy=0)
        tag_at(d, p.get("airfront"), "SOM", t, T_HR + 0.2, A_AIR2, 30, TEAL, CREAM, dy=0)
        bubble(d, p.get("youBhead"), "OUVI!", t - A_AIR1)
        bubble(d, p.get("youBhead"), "OUVI!", t - A_AIR2)
        bubble(d, p.get("fish"), "OUVI!", t - A_WAT, size=40)
        bubble(d, p.get("youBhead"), "…?", t - (T_HS + SLOW), dur=1.3)

    # ---- counter ----
    lab = row["lab"]
    if t < T_CUTB:
        hud.counter(d, f"TEMPO: {hud.num(row['secs'], 1)} S")
        sub = "SOM QUE CHEGA ATÉ VOCÊ: ?"
    elif t < T_HS - 0.6:
        la = min(lab, 1.0)
        done = la >= 1.0
        hud.counter(d, f"O SOM ANDOU: {hud.num(C_AIR * la)} M", fill=GOLD if done else CREAM, ink=INK)
        sub = f"NO AR · TEMPO REAL: {hud.num(la, 2)} S"
    elif t < T_HR - 0.6:
        hud.counter(d, "O SOM ANDOU: 0 M", fill=RED if t >= T_HS else CREAM, ink=CREAM if t >= T_HS else INK)
        sub = f"NO ESPAÇO · TEMPO REAL: {hud.num(lab, 2)} S"
    elif t < T_CUTA:
        la = min(lab, 1.0)
        w = min(C_WATER * la, COL_M)
        hud.counter(d, f"ÁGUA: {hud.num(w)} M · AR: {hud.num(C_AIR * la)} M", fill=GOLD if la >= 1.0 else CREAM, ink=INK)
        sub = f"TEMPO REAL: {hud.num(la, 2)} S" + (" · ÁGUA: 0,23 S" if t >= A_WAT else "")
    else:
        hud.counter(d, f"TEMPO: {hud.num(row['secs'], 1)} S", fill=TEAL if t >= T_BOOM2 else CREAM,
                    ink=CREAM if t >= T_BOOM2 else INK)
        sub = "SOM QUE CHEGA ATÉ VOCÊ: NENHUM" if t >= T_BOOM2 else "REPLAY, SEM EFEITO DE FILME"
    hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
