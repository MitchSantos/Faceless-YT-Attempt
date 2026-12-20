"""Captions, counters and sound for teleporte.py.   python tools/explainer/teleporte_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

The atom counter grows as 7 x 10^k with k running up to 27, shown with 2 significant digits and Brazilian dots,
so the zeros pile up group by group until it reads 7 followed by 27 zeros (cerca de 7 octilhões).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, DIM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# keep in step with teleporte.py
END = 46.0
T_FLASH, T_ARR, T_REW = 0.62, 1.6, 3.0
T_SCAN, T_CONV0, T_CONV1 = 4.3, 6.2, 9.6
T_LAND = 12.5
T_SEND, T_SEND1 = 16.2, 22.8
T_B0, T_B1 = 18.4, 22.4
T_SOLB0, T_SOLB1 = 22.8, 23.6
T_CATCH, T_DIS = 24.4, 26.0
T_COPY, T_EXACT = 28.4, 29.8
T_GLITCH, T_RW0, T_RW1, T_SOLA1 = 31.2, 31.6, 32.5, 33.1
T_OUT, T_POINT, T_WHO = 33.3, 34.7, 36.3
T_CLOSE, T_ASK, T_CARD = 38.5, 39.7, 41.0
T_CNT0 = 6.6                                      # the scan counter starts running
T_ZEROS = 14.2

CAPS = [
    (-1.0, "DE A PRA B EM 1 SEGUNDO.", CREAM, INK),
    (T_ARR + 0.15, "VOCÊ ENTRARIA?", TEAL, CREAM),
    (T_REW + 0.05, "COMO ISSO TERIA QUE FUNCIONAR?", CREAM, INK),
    (T_SCAN, "A CABINE A PRECISA ESCANEAR VOCÊ", CREAM, INK),
    (T_CONV0 + 1.3, "E ANOTAR ONDE ESTÁ CADA ÁTOMO", CREAM, INK),
    (T_LAND, "VOCÊ TEM CERCA DE 7 OCTILHÕES", TEAL, CREAM),
    (T_ZEROS, "UM 7 SEGUIDO DE 27 ZEROS!", GOLD, INK),
    (T_SEND, "A LISTA VAI PELO CABO, COMO DADOS", CREAM, INK),
    (T_B0 + 0.1, "B MONTA UM CORPO NOVO, PEÇA POR PEÇA", CREAM, INK),
    (20.9, "COM ÁTOMOS QUE JÁ ESTAVAM EM B", CREAM, INK),
    (T_CATCH, "MAS OS SEUS ÁTOMOS NÃO VIAJAM…", GOLD, INK),
    (T_DIS - 0.1, "O SEU CORPO EM A É DESMONTADO", RED, CREAM),
    (T_COPY, "O DE B É FEITO DE OUTROS ÁTOMOS", CREAM, INK),
    (T_EXACT, "É UMA CÓPIA EXATA DE VOCÊ", TEAL, CREAM),
    (T_GLITCH, "E SE A MÁQUINA NÃO DESMONTAR A?", GOLD, INK),
    (T_POINT - 0.3, "AGORA EXISTEM DOIS DE VOCÊ", CREAM, INK),
    (T_WHO, "QUAL DOS DOIS É VOCÊ?", TEAL, CREAM),
    (T_CLOSE, "A CÓPIA LEMBRA DE TUDO…", CREAM, INK),
    (T_ASK, "…MAS VOCÊ ENTRARIA NA CABINE?", TEAL, CREAM),
]
GROUPS = [T_CNT0 + (T_LAND - T_CNT0) * ((g + 1) / 9) ** 0.8 for g in range(9)]   # when each new "000" lands
CUES = [(0.0, "power-up.wav", 0.45), (T_FLASH - 0.05, "zip-up.wav", 0.6), (T_FLASH + 0.05, "puff.wav", 0.4),
        (T_ARR - 0.05, "sparkle.wav", 0.6), (T_ARR + 0.35, "boing.wav", 0.45), (T_REW, "slide-down.wav", 0.45),
        (T_SCAN, "zip-up.wav", 0.4), (T_CONV0, "power-up.wav", 0.45), (T_CONV0 + 1.3, "squeak.wav", 0.35),
        (T_LAND, "ding.wav", 0.7), (T_LAND + 0.05, "sparkle.wav", 0.5), (T_ZEROS, "boing.wav", 0.4),
        (T_SEND, "zip-up.wav", 0.5), (T_B0, "power-up.wav", 0.4), (20.9, "squeak.wav", 0.35),
        (T_SOLB0, "zip-up.wav", 0.45), (T_SOLB1, "sparkle.wav", 0.5), (T_SOLB1 + 0.3, "boing.wav", 0.35),
        (T_CATCH, "slide-down.wav", 0.45), (T_DIS + 0.2, "puff.wav", 0.5), (T_DIS + 0.8, "puff.wav", 0.4),
        (T_DIS + 1.4, "puff.wav", 0.35), (T_COPY, "ding.wav", 0.5), (T_EXACT, "sparkle.wav", 0.45),
        (T_GLITCH, "squeak.wav", 0.5), (T_RW0, "zip-up.wav", 0.5), (T_RW1, "sparkle.wav", 0.4),
        (T_OUT + 0.1, "boing.wav", 0.3), (T_POINT, "boing.wav", 0.45), (T_POINT + 0.6, "boing.wav", 0.45),
        (T_WHO, "ding.wav", 0.6), (T_CLOSE, "slide-down.wav", 0.45), (T_ASK, "squeak.wav", 0.45),
        (T_CARD, "sparkle.wav", 0.5)] + [(g, "puff.wav", 0.18) for g in GROUPS[:-1]]
BIG = "7" + "000" * 9                            # 7 followed by 27 zeros


def dots(s):
    """Brazilian thousands dots on a string of digits."""
    out = []
    while len(s) > 3:
        out.insert(0, s[-3:])
        s = s[:-3]
    out.insert(0, s)
    return ".".join(out)


def atoms(k):
    """The running count for k in 0..1: 7 x 10^(27k), 2 significant digits, exact at the end."""
    if k >= 1:
        return dots(BIG), 27
    e = 27 * k
    n = int(e)
    lead = 7 * 10 ** (e - n)
    if lead >= 10:
        lead, n = lead / 10, n + 1
    d = f"{lead:.1f}".replace(".", "")          # two digits
    s = (d + "0" * max(0, n - 1)) if n >= 1 else d[0]
    s = s.lstrip("0") or "0"
    return dots(s), max(0, len(s) - 1)


def scan_k(t):
    """How far the scan count has run (0..1), landing at T_LAND."""
    u = min(max((t - T_CNT0) / (T_LAND - T_CNT0), 0.0), 1.0)
    return u ** 0.8 if u < 1 else 1.0


def build_k(t):
    u = min(max((t - T_B0) / (T_B1 - T_B0 + 0.2), 0.0), 1.0)
    return u ** 0.8 if u < 1 else 1.0


def panel(d, label, value, sub=None, sub_fill=None, ink=INK, label_fill=DIM, y0=1500, h=300, pop=1.0):
    """The bottom counter panel: a label, a (possibly very long) number, an optional chip under it."""
    d.rounded_rectangle((70 + 5, y0 + 7, W - 70 + 5, y0 + h + 7), 30, fill=(20, 10, 4, 90))
    d.rounded_rectangle((70, y0, W - 70, y0 + h), 30, fill=CREAM + (246,))
    d.text((W // 2, y0 + 48), label, font=hud.F(34), fill=label_fill + (255,), anchor="mm")
    fs = 92
    while d.textlength(value, font=hud.F(fs)) > W - 200 and fs > 30:
        fs -= 2
    fs = int(fs * pop)
    d.text((W // 2, y0 + 128), value, font=hud.F(fs), fill=ink + (255,), anchor="mm")
    if sub:
        hud.chip(d, W // 2, y0 + 228, sub, 40, sub_fill or TEAL, CREAM, pad=(24, 12))


def flash(d, t):
    a = 0.0
    for t0, w, peak in ((T_FLASH, 0.16, 170), (T_ARR, 0.16, 150), (T_REW, 0.14, 235), (T_CLOSE, 0.14, 235)):
        a = max(a, peak * max(0.0, 1 - abs(t - t0) / w))
    if a > 0:
        d.rectangle((0, 0, W, H), fill=CREAM + (int(a),))


def tag_fade(d, pt, text, t, t0, t1, size=34, fill=TEAL, ink=CREAM, dy=-34):
    if t0 <= t < t1:
        a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
        hud.tag(d, pt, text, size, fill, ink, dy=dy, a=a)


def bubble(d, pt, text, t, t0, t1, dy, size=36):
    """A speech chip that pops in above a head."""
    if not (t0 <= t < t1) or not pt:
        return
    k = hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2)
    pulse = 1 + 0.06 * max(0.0, math.sin((t - t0) * 9.0)) * (1 - hud.ease((t - t0) / 0.8))
    hud.chip(d, pt[0] * W, pt[1] * H + dy - int((1 - k) * 18), text, int(size * pulse), CREAM, INK, int(255 * k),
             pad=(18, 10), outline=TEAL)


def draw(d, t, row, L):
    flash(d, t)
    hud.title(d, ("TELETRANSPORTE:", "BOA IDEIA?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "7 OCTILHÕES DE ÁTOMOS PRA COPIAR", "um 7 seguido de 27 zeros, no corpo de um adulto"),
                                (RED, "O ORIGINAL É DESMONTADO", "seus átomos não viajam: ficam em A"),
                                (GOLD, "A CÓPIA ACHA QUE É VOCÊ", "e lembra de tudo, mas é feita de outros átomos")],
                 "PRÓXIMO: QUAL A CHANCE DE UM RAIO TE ACERTAR?", y0=1270)
        return
    # ---- labels in the scene ----
    tag_fade(d, p["you"], "VOCÊ", t, -1.0, T_FLASH - 0.05, 38)
    tag_fade(d, p["copy"], "VOCÊ?", t, T_ARR + 0.3, T_REW - 0.1, 38)
    tag_fade(d, p["baseA"], "CABINE A", t, -1.0, T_REW - 0.1, 32, CREAM, INK, dy=0)
    tag_fade(d, p["baseB"], "CABINE B", t, -1.0, T_REW - 0.1, 32, CREAM, INK, dy=0)
    tag_fade(d, p["you"], "VOCÊ", t, T_REW + 0.2, T_SCAN + 0.6, 38)
    tag_fade(d, p["cable"], "DADOS", t, T_SEND + 0.4, T_B0 + 1.0, 34, TEAL, CREAM)
    tag_fade(d, p["bin"], "MATÉRIA-PRIMA DE B", t, T_B0 + 0.3, T_SOLB0, 30, CREAM, INK, dy=0)
    tag_fade(d, p["pile"], "O ORIGINAL", t, T_DIS + 2.2, T_GLITCH - 0.1, 34, RED, CREAM)
    tag_fade(d, p["copy"], "VOCÊ?", t, T_SOLB1 + 0.2, T_CATCH, 36, TEAL, CREAM)
    tag_fade(d, p["copy"], "CÓPIA", t, T_EXACT + 0.1, T_GLITCH, 36, TEAL, CREAM)
    tag_fade(d, p["capA"], "FALHA!", t, T_GLITCH + 0.15, T_OUT + 0.6, 40, RED, CREAM, dy=0)
    bubble(d, p["youH"], "EU SOU O ORIGINAL!", t, T_POINT, T_CLOSE - 0.1, -150, 36)
    bubble(d, p["copyH"], "EU SOU O ORIGINAL!", t, T_POINT + 0.6, T_CLOSE - 0.1, -55, 36)
    tag_fade(d, p["you"], "VOCÊ", t, T_CLOSE + 0.2, T_CARD, 38)
    # ---- the number at the bottom ----
    if t < T_REW:
        # the trip: a progress bar from A to B (the 1 second in the caption)
        k = min(max((t - T_FLASH) / (T_ARR - T_FLASH), 0.0), 1.0)
        y = 1650
        d.rounded_rectangle((160 + 5, y - 52 + 7, W - 160 + 5, y + 52 + 7), 30, fill=(20, 10, 4, 90))
        d.rounded_rectangle((160, y - 52, W - 160, y + 52), 30, fill=CREAM + (255,))
        d.text((220, y), "A", font=hud.F(60), fill=INK + (255,), anchor="mm")
        d.text((W - 220, y), "B", font=hud.F(60), fill=INK + (255,), anchor="mm")
        x0, x1 = 275, W - 275
        d.rounded_rectangle((x0, y - 14, x1, y + 14), 14, fill=(222, 206, 180, 255))
        if k > 0:
            d.rounded_rectangle((x0, y - 14, x0 + max(28, (x1 - x0) * k), y + 14), 14, fill=TEAL + (255,))
    elif t < T_SEND - 0.3:
        k = scan_k(t)
        s, z = atoms(k) if t >= T_CNT0 else ("0", 0)
        landed = t >= T_LAND
        grp = sum(1 for g in GROUPS if t >= g)
        last = max([g for g in GROUPS if t >= g] or [-9])
        pop = 1 + 0.08 * max(0.0, 1 - (t - last) / 0.15) if grp < 9 else 1 + 0.10 * max(0.0, 1 - (t - T_LAND) / 0.25)
        panel(d, "ÁTOMOS ESCANEADOS NO SEU CORPO", s,
              "CERCA DE 7 OCTILHÕES" if landed else (f"ZEROS: {z}" if t >= T_CNT0 else None),
              TEAL if landed else DIM, TEAL if landed else INK, pop=pop)
    elif t < T_CATCH:
        k = build_k(t)
        if t < T_B0:
            panel(d, "ÁTOMOS ESCANEADOS NO SEU CORPO", dots(BIG), "CERCA DE 7 OCTILHÕES", TEAL)
        else:
            s, z = atoms(k)
            done = k >= 1
            panel(d, "ÁTOMOS MONTADOS EM B", s if k > 0 else "0", "CERCA DE 7 OCTILHÕES" if done else f"ZEROS: {z}",
                  TEAL if done else DIM, TEAL if done else INK)
    elif t < T_GLITCH:
        hot = t >= T_DIS
        panel(d, "SEUS ÁTOMOS QUE CHEGARAM EM B", "0", "NENHUM" if hot else None, RED, RED if hot else INK)
    else:
        n = 2 if t >= T_SOLA1 else 1
        if t < T_CLOSE:
            shake = int(10 * math.sin(t * 23.0)) if t >= T_POINT else 0
            hot = n == 2 and t >= T_POINT
            hud.chip(d, W // 2 + shake, 1640, f"VOCÊS: {n}" + ("?" if t >= T_WHO else ""), 62,
                     RED if hot else CREAM, CREAM if hot else INK, pad=(34, 22))
        else:
            hud.counter(d, "VOCÊS: 1", sub="POR ENQUANTO")


if __name__ == "__main__":
    hud.run(draw, CUES, END)
