"""Captions, counters and sound for polvo.py.   python tools/explainer/polvo_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: 3 hearts (2 pump blood through the gills, 1 pumps it to the rest of the body); blue blood (copper,
hemocyanin, instead of iron); the main heart stops while it swims, so it prefers to crawl; 8 arms, about 2/3 of
its neurons are in the arms. The beat counter only counts the animation's beats (no real rate is claimed).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, DIM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# keep in step with polvo.py
END = 45.5
T_LIT = (0.0, 0.75, 1.5)
T_IN0, T_GILL0, T_GILL1, T_MAIN0, T_MAIN1 = 2.9, 6.0, 12.3, 12.4, 16.7
T_OUT1, T_RED, T_TEAL, T_DROPS_OFF = 18.8, 19.2, 20.6, 23.0
T_SW0, T_JET, T_STOP, T_GO, T_SINK0, T_LAND = 23.0, 24.0, 25.9, 30.9, 29.0, 30.5
T_BACK1, T_NEU, T_ANS, T_CARD = 32.1, 32.6, 37.0, 40.5
T_RESUME = 31.48                          # the first beat after the pause
GREY = (150, 150, 150)
NEXT = "PRÓXIMO: QUANTO PESA O AR DO SEU QUARTO?"

CAPS = [
    (-1.0, "CONTA OS CORAÇÕES DESTE POLVO", CREAM, INK),
    (1.75, "3 CORAÇÕES! MAS PRA QUÊ?", TEAL, CREAM),
    (T_IN0 + 0.3, "CADA UM TEM UM TRABALHO", CREAM, INK),
    (T_GILL0, "2 CORAÇÕES FICAM NAS BRÂNQUIAS", TEAL, CREAM),
    (8.2, "ELES BOMBEIAM O SANGUE POR ELAS", CREAM, INK),
    (10.3, "É ALI QUE O SANGUE PEGA OXIGÊNIO", CREAM, INK),
    (T_MAIN0, "O 3º É O CORAÇÃO PRINCIPAL", GOLD, INK),
    (14.4, "ELE BOMBEIA PRO RESTO DO CORPO", CREAM, INK),
    (16.9, "E REPARA NA COR DO SANGUE…", CREAM, INK),
    (18.9, "O SANGUE DO POLVO É AZUL!", TEAL, CREAM),
    (T_TEAL, "O SEU USA FERRO. O DELE, COBRE", CREAM, INK),
    (21.9, "ISSO SE CHAMA HEMOCIANINA", CREAM, INK),
    (T_SW0 + 0.2, "AGORA ELE VAI NADAR…", CREAM, INK),
    (T_STOP, "O CORAÇÃO PRINCIPAL PAROU!", RED, CREAM),
    (27.6, "POR ISSO NADAR CANSA TANTO", CREAM, INK),
    (T_SINK0 + 0.2, "DE VOLTA PRO CHÃO…", CREAM, INK),
    (T_RESUME - 0.1, "ANDANDO, O PRINCIPAL VOLTA A BATER", TEAL, CREAM),
    (33.0, "E OLHA OS 8 BRAÇOS DELE", CREAM, INK),
    (34.7, "≈ 2/3 DOS NEURÔNIOS FICAM NOS BRAÇOS", GOLD, INK),
    (T_ANS, "POR ISSO ELE PREFERE ANDAR", TEAL, CREAM),
    (38.8, "ANDANDO, NENHUM CORAÇÃO PARA", CREAM, INK),
]
# (from, to, point, label, fill, ink, dy, size)
TAGS = [(T_LIT[0] + 0.1, T_IN0 + 0.4, "main", "1", TEAL, CREAM, -30, 40),
        (T_LIT[1] + 0.05, T_IN0 + 0.4, "gl", "2", TEAL, CREAM, -30, 40),
        (T_LIT[2] + 0.05, T_IN0 + 0.4, "gr", "3", TEAL, CREAM, -30, 40),
        (T_GILL0 + 0.3, T_GILL1, "gillL", "BRÂNQUIA", CREAM, INK, -30, 32),
        (T_GILL0 + 0.3, T_GILL1, "gillR", "BRÂNQUIA", CREAM, INK, -30, 32),
        (T_MAIN0 + 0.3, T_MAIN1, "main", "PRINCIPAL", GOLD, INK, -34, 34),
        (T_OUT1 - 0.3, T_SW0, "you", "VOCÊ", TEAL, CREAM, -30, 34),
        (T_RED + 0.2, T_DROPS_OFF, "red", "FERRO", RED, CREAM, -30, 34),
        (T_TEAL + 0.2, T_DROPS_OFF, "teal", "COBRE", TEAL, CREAM, -30, 34),
        (T_BACK1, T_CARD, "you", "VOCÊ", TEAL, CREAM, -30, 34)]


def cues(L):
    c = [(0.05, "sparkle.wav", 0.45), (T_LIT[0] + 0.1, "ding.wav", 0.45), (T_LIT[1] + 0.05, "ding.wav", 0.5),
         (T_LIT[2] + 0.05, "ding.wav", 0.6), (1.75, "power-up.wav", 0.4), (T_IN0, "zip-up.wav", 0.4),
         (T_GILL0, "sparkle.wav", 0.4), (T_MAIN0, "ding.wav", 0.5), (16.9, "squeak.wav", 0.35), (18.9, "sparkle.wav", 0.5),
         (T_RED, "boing.wav", 0.4), (T_TEAL, "boing.wav", 0.45), (21.9, "ding.wav", 0.4), (T_JET, "zip-up.wav", 0.5),
         (24.6, "puff.wav", 0.3), (25.2, "puff.wav", 0.3), (T_STOP, "slide-down.wav", 0.55), (27.6, "squeak.wav", 0.35),
         (T_SINK0, "slide-down.wav", 0.3), (T_LAND, "puff.wav", 0.4), (T_RESUME, "ding.wav", 0.55),
         (T_NEU, "sparkle.wav", 0.45), (34.7, "power-up.wav", 0.45), (T_ANS, "ding.wav", 0.7), (T_ANS + 0.05, "sparkle.wav", 0.5),
         (T_ANS + 0.1, "boing.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)]
    rows = L["rows"]
    for a, b in zip(rows, rows[1:]):                      # a soft thump on every beat of the main heart
        if b["beats"] > a["beats"] and b["t"] < T_CARD + 2:
            c.append((b["t"], "puff.wav", 0.14 if b["t"] < T_CARD else 0.08))
    return sorted(c)


def heart_poly(cx, cy, s):
    pts = []
    for k in range(40):
        a = 2 * math.pi * k / 40
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * s / 32, cy - y * s / 32 - s * 0.05))
    return pts


def heart_counter(d, row, t, y=1640):
    """The counter: 'CORAÇÕES: n' and three heart icons (gill, main, gill) that beat with the scene's hearts."""
    lit = row["lit"]
    text = f"CORAÇÕES: {lit}"
    f = hud.F(62)
    tw = d.textlength(text, font=f)
    icons = [(1, 50), (0, 66), (2, 50)]
    gap = 14
    iw = sum(s for _, s in icons) + gap * 2
    w = tw + 40 + iw + 68
    x0, x1 = W / 2 - w / 2, W / 2 + w / 2
    hh = 62 / 2 + 22
    d.rounded_rectangle((x0 + 5, y - hh + 7, x1 + 5, y + hh + 7), 22, fill=(20, 10, 4, 90))
    d.rounded_rectangle((x0, y - hh, x1, y + hh), 22, fill=CREAM + (255,))
    d.text((x0 + 34, y), text, font=f, fill=INK + (255,), anchor="lm")
    x = x0 + 34 + tw + 40
    main_x = None
    for idx, s in icons:
        on = t >= T_LIT[idx]
        c = row["c0"] if idx == 0 else row["c1"]
        k = s * (1 + 0.22 * max(c, 0.0))
        col = TEAL if on else (200, 190, 175)
        if idx == 0 and row["paused"] > 0.5:
            col = GREY
        d.polygon(heart_poly(x + s / 2, y, k), fill=col + (255,))
        if idx == 0:
            main_x = x + s / 2
        x += s + gap
    return main_x


def draw(d, t, row, L):
    for yy in range(0, 300):                              # a soft dark band keeps the title calm
        a = int(110 * min(1.0, (300 - yy) / 150.0))
        d.line((0, yy, W, yy), fill=(30, 18, 10, a))
    hud.title(d, ("POR QUE O POLVO TEM", "3 CORAÇÕES?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "3 CORAÇÕES", "2 bombeiam pelas brânquias, 1 pro resto do corpo"),
                                (GOLD, "SANGUE AZUL", "usa cobre (hemocianina) no lugar do ferro"),
                                (RED, "NADOU? O PRINCIPAL PARA", "por isso ele prefere andar com os 8 braços")],
                 NEXT, y0=1290)
        return
    for (t0, t1, key, label, fill, ink, dy, size) in TAGS:
        if t0 <= t < t1:
            a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
            hud.tag(d, p[key], label, size, fill, ink, dy=dy, a=a)
    mx = heart_counter(d, row, t)
    pz = row["paused"]
    if pz > 0.02:
        hud.chip(d, mx, 1552, "PAUSOU!", 34, RED, CREAM, int(255 * pz), pad=(16, 9))
    stopped = pz > 0.5
    sub = f"BATIDAS DO PRINCIPAL: {row['beats']}"
    hud.outlined(d, W // 2, 1742, sub, 40, (255, 150, 130) if stopped else (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, cues, END)
