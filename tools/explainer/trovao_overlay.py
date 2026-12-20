"""Captions, counters and sound for trovao.py.   python tools/explainer/trovao_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: light arrives almost at once; sound travels about 343 m a second in air, so about 1 km every 3 seconds;
count the seconds from the flash to the thunder and divide by 3 to get km. Thunder in under 30 s: the lightning
is within about 10 km. If you can hear thunder, lightning is close enough to hit you: go indoors.
The counters come from labels.json: "sec" is the time since the latest flash (stopped when the thunder reaches
VOCÊ), "km" is how far the sound has gone in that time (0,343 km a second): 3 s -> 1,0 km, 9 s -> 3,1 km.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, DIM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# keep in step with trovao.py
END = 45.0
T_S1, T_S2, T_RE = 0.0, 11.4, 20.0
D1, D2 = 9.0, 3.0
T_CAM1, T_CAM2, T_CAM3 = 10.0, 17.6, 30.6
T_WALK0, T_WALK1, T_SHUT = 36.0, 38.2, 38.5
T_CARD = 40.0
A1, A2, A3 = T_S1 + D1, T_S2 + D2, T_RE + D1           # the thunder reaches VOCÊ
NEXT = "PRÓXIMO: ONDE CABEM TODOS OS HUMANOS?"

CAPS = [
    (-1.0, "CLARÃO! CONTE ATÉ OUVIR O TROVÃO", CREAM, INK),
    (2.6, "A LUZ CHEGA QUASE NA HORA…", GOLD, INK),
    (4.8, "…O SOM DO TROVÃO VEM DEPOIS", CREAM, INK),
    (6.8, "O ANEL É O SOM INDO ATÉ VOCÊ", TEAL, CREAM),
    (A1, "BUM! 9 SEGUNDOS. QUÃO LONGE?", GOLD, INK),
    (T_S2, "OUTRO RAIO, MAIS PERTO. CONTE:", CREAM, INK),
    (12.4, "O SOM ANDA CERCA DE 343 M POR SEGUNDO", CREAM, INK),
    (A2, "BUM! 3 SEGUNDOS: CERCA DE 1 KM", TEAL, CREAM),
    (16.0, "A REGRA: SEGUNDOS ÷ 3 = KM", GOLD, INK),
    (T_CAM2 + 0.2, "E AQUELE PRIMEIRO RAIO?", CREAM, INK),
    (T_RE, "CONTE JUNTO: 1, 2, 3…", CREAM, INK),
    (T_RE + 3.0, "3 SEGUNDOS: CERCA DE 1 KM", CREAM, INK),
    (T_RE + 6.0, "6 SEGUNDOS: CERCA DE 2 KM", CREAM, INK),
    (A3, "9 SEGUNDOS ÷ 3 = CERCA DE 3 KM", TEAL, CREAM),
    (30.8, "ESSE RAIO CAIU A CERCA DE 3 KM", GOLD, INK),
    (32.6, "TROVÃO EM MENOS DE 30 SEGUNDOS?", CREAM, INK),
    (33.9, "RAIO A MENOS DE CERCA DE 10 KM", CREAM, INK),
    (35.2, "SE DÁ PRA OUVIR, DÁ PRA TE ATINGIR", RED, CREAM),
    (36.8, "OUVIU TROVÃO? VÁ PRA DENTRO.", TEAL, CREAM),
]
CUES = [(0.0, "puff.wav", 0.7), (0.03, "sparkle.wav", 0.45), (T_S2, "puff.wav", 0.6), (T_S2 + 0.03, "sparkle.wav", 0.4),
        (T_RE, "puff.wav", 0.6), (T_RE + 0.03, "sparkle.wav", 0.4)]
for a in (A1, A2, A3):                                    # the thunder
    CUES += [(a, "slide-down.wav", 0.6), (a + 0.02, "puff.wav", 0.8), (a + 0.08, "boing.wav", 0.35)]
for t0, n in ((T_S1, D1), (T_S2, D2), (T_RE, D1)):        # a soft tick on each counted second
    CUES += [(t0 + k, "ding.wav", 0.16) for k in range(1, int(n))]
CUES += [(6.8, "zip-up.wav", 0.35), (12.4, "squeak.wav", 0.3), (16.0, "ding.wav", 0.5), (T_CAM2, "zip-up.wav", 0.4),
         (30.8, "ding.wav", 0.65), (30.85, "sparkle.wav", 0.45), (32.6, "squeak.wav", 0.3), (35.2, "power-up.wav", 0.4),
         (36.8, "ding.wav", 0.5), (T_WALK0 + 0.4, "squeak.wav", 0.3), (T_SHUT, "slide-down.wav", 0.35),
         (T_SHUT + 0.4, "ding.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)]
CUES.sort()


def fade(t, t0, t1, d=0.2):
    return int(255 * hud.ease((t - t0) / d) * hud.ease((t1 - t) / d))


def tag_at(d, p, text, t, t0, t1, size=34, fill=TEAL, ink=CREAM, dy=-34):
    if p and t0 <= t < t1 and 0.25 < p[1] < 0.8:
        hud.tag(d, p, text, size, fill, ink, dy=dy, a=fade(t, t0, t1))


def bubble(d, p, text, k, size=44):
    """A speech chip by VOCÊ's head that pops in (k = time since it started)."""
    if not p or k < 0:
        return
    s = 1 + 0.25 * math.sin(math.pi * min(k / 0.18, 1.0)) if k < 0.18 else 1.0
    a = int(255 * hud.ease(k / 0.08))
    x, y = p[0] * W + 70, p[1] * H - 40
    hud.chip(d, x, y, text, int(size * s), CREAM, INK, a, pad=(18, 10))


def boom(d, p, k):
    if not p or not (0 <= k < 1.1):
        return
    s = 1 + 0.35 * math.sin(math.pi * min(k / 0.2, 1.0)) if k < 0.2 else 1.0
    a = int(255 * hud.ease(k / 0.06) * hud.ease((1.1 - k) / 0.25))
    hud.outlined(d, min(max(p[0] * W - 40, 220), W - 220), p[1] * H - 150, "BUM!", int(96 * s), (255, 214, 90), a, stroke=9)


def draw(d, t, row, L):
    for y in range(0, 300):                              # a soft dark band keeps the title calm over the storm
        a = int(120 * min(1.0, (300 - y) / 150.0))
        d.line((0, y, W, y), fill=(14, 12, 18, a))
    for t0 in (T_S1, T_S2, T_RE):                         # the flash
        a = int(40 * max(0.0, 1 - abs(t - t0 - 0.02) / 0.12) + 25 * max(0.0, 1 - abs(t - t0 - 0.32) / 0.08))
        if a > 0:
            d.rectangle((0, 0, W, H), fill=(235, 240, 255, a))
    hud.title(d, ("QUÃO LONGE CAIU", "ESSE RAIO?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if T_CAM2 + 0.6 <= t < T_CAM3:
        hud.chip(d, W // 2, 432, "REPLAY: O PRIMEIRO RAIO", 30, (60, 44, 34), CREAM, fade(t, T_CAM2 + 0.6, T_CAM3),
                 pad=(18, 10))
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(GOLD, "A LUZ CHEGA QUASE NA HORA", "o som vem depois: cerca de 343 m por segundo"),
                                (TEAL, "SEGUNDOS ÷ 3 = KM", "3 s: cerca de 1 km · 9 s: cerca de 3 km"),
                                (RED, "OUVIU TROVÃO? VÁ PRA DENTRO", "trovão em menos de 30 s: raio a menos de cerca de 10 km")],
                 NEXT, y0=1240)
        return

    # ---- labels in the scene ----
    tag_at(d, p.get("you"), "VOCÊ", t, -1.0, 2.4, 38)
    tag_at(d, p.get("s1"), "RAIO", t, -1.0, A1 + 0.6, 32, (230, 236, 250), INK, dy=-10)
    tag_at(d, p.get("r1front"), "SOM", t, 6.8, A1 - 1.5, 30, TEAL, CREAM, dy=-20)
    tag_at(d, p.get("you"), "VOCÊ", t, T_CAM1 + 1.0, T_S2 + 1.6, 36)
    tag_at(d, p.get("s2"), "RAIO", t, T_S2, A2 + 0.6, 32, (230, 236, 250), INK, dy=-10)
    tag_at(d, p.get("r2front"), "SOM", t, T_S2 + 0.6, A2 - 0.7, 30, TEAL, CREAM, dy=-20)
    tag_at(d, p.get("post1"), "1 KM", t, T_RE - 0.6, A3 - 0.1, 30, CREAM, INK, dy=-24)
    tag_at(d, p.get("post2"), "2 KM", t, T_RE - 0.4, A3 - 0.1, 30, CREAM, INK, dy=-24)
    tag_at(d, p.get("s1"), "RAIO", t, T_RE, A3 + 0.6, 32, (230, 236, 250), INK, dy=-10)
    tag_at(d, p.get("you"), "VOCÊ", t, T_RE - 0.6, T_RE + 0.9, 36)
    tag_at(d, p.get("r1front"), "SOM", t, T_RE + 0.8, A3 - 1.7, 30, TEAL, CREAM, dy=-20)
    tag_at(d, p.get("you"), "VOCÊ", t, T_CAM3 + 0.8, T_WALK0 + 1.2, 36)

    # counting bubbles and the thunder
    for t0, n in ((T_S1, D1), (T_S2, D2), (T_RE, D1)):
        k = t - t0
        if 1.0 <= k < n + 0.0:
            c = int(k)
            bubble(d, p.get("youhead"), f"{c}…", k - c)
        elif n <= k < n + 1.1:
            bubble(d, p.get("youhead"), f"{int(n)}!", k - n)
    for a in (A1, A2, A3):
        boom(d, p.get("youhead"), t - a)

    # ---- the counter ----
    sec, km = row["sec"], row["km"]
    if t < T_S2:
        done = t >= A1
        hud.counter(d, f"SEGUNDOS: {hud.num(sec, 1)}", fill=GOLD if done else CREAM, ink=INK)
        sub = "DISTÂNCIA: ? KM"
    elif t < T_RE - 0.6:
        done = t >= A2
        hud.counter(d, f"SEGUNDOS: {hud.num(sec, 1)}", fill=GOLD if done else CREAM, ink=INK)
        sub = f"DISTÂNCIA: {hud.num(km, 1)} KM"
    elif t < T_CAM3:
        done = t >= A3
        hud.counter(d, f"SEGUNDOS: {hud.num(max(sec, 0), 1)}" if t >= T_RE else "SEGUNDOS: 0,0",
                    fill=GOLD if done else CREAM, ink=INK)
        sub = f"DISTÂNCIA: {hud.num(km if t >= T_RE else 0, 1)} KM"
    else:
        hud.counter(d, "DISTÂNCIA: CERCA DE 3 KM", fill=TEAL, ink=CREAM)
        sub = "9 SEGUNDOS ÷ 3"
    hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
