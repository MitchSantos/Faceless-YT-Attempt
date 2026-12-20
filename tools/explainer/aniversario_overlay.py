"""Captions, counters and sound for aniversario.py.
    python tools/explainer/aniversario_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

# keep in step with aniversario.py
END, T_CUT, T_23 = 46.0, 3.4, 15.6
T_REV = T_23 + 0.55
T_TRAP, T_PAIRS, T_MORE, T_ANS, T_CARD = 20.4, 25.0, 30.8, 37.0, 41.0
T_NONE = T_TRAP + 3.4
FIRST = 23
NEXT = "PRÓXIMO: O PROBLEMA DAS 3 PORTAS"


def chance(n):
    """Chance that at least two of n people share a birthday (365 equally likely dates, 29 Feb ignored)."""
    q = 1.0
    for k in range(n):
        q *= (365 - k) / 365
    return 1 - q


def pct(x, dec=1):
    return hud.num(100 * x, dec) + "%"


N_PAIRS = FIRST * (FIRST - 1) // 2                     # 253
P_MINE = 1 - (364 / 365) ** (FIRST - 1)                # someone has YOUR date among the other 22
P23 = pct(chance(FIRST))
_script: dict = {}


def script(L):
    """Caption and sound times that follow the guest counter in labels.json."""
    if _script:
        return _script
    rows = L["rows"]

    def when(n):
        return next(r["t"] for r in rows if r["t"] >= T_CUT and r["n"] >= n)
    t2, t4, t10, t13, t20, t22, t30, t50, t70 = (when(n) for n in (2, 4, 10, 13, 20, 22, 30, 50, 70))
    full = next(r["t"] for r in rows if r["pairs"] >= N_PAIRS)
    caps = [
        (0.0, "", CREAM, INK),                          # the hook has its own two-line caption
        (2.3, "COINCIDÊNCIA? VAMOS CONTAR.", RED, CREAM),
        (T_CUT, "A FESTA COMEÇA: VOCÊ CHEGA PRIMEIRO", CREAM, INK),
        (t2, f"2 PESSOAS: CHANCE DE {pct(chance(2))}", CREAM, INK),
        (t4, "CADA CONVIDADO AUMENTA A CHANCE", CREAM, INK),
        (t10, f"10 PESSOAS: {pct(chance(10))}", CREAM, INK),
        (t13, "E SOBE CADA VEZ MAIS RÁPIDO", CREAM, INK),
        (t20, f"20 PESSOAS: JÁ SÃO {pct(chance(20))}", GOLD, INK),
        (t22 + 0.25, "QUASE 50%… FALTA UM", CREAM, INK),
        (T_23, "23 PESSOAS: PASSOU DE 50%!", TEAL, CREAM),
        (T_REV + 0.5, "E OLHA: DUAS DATAS IGUAIS!", TEAL, CREAM),
        (T_TRAP, "A PEGADINHA: VOCÊ SÓ PENSA NA SUA DATA", CREAM, INK),
        (T_TRAP + 2.0, f"SÃO SÓ 22 COMPARAÇÕES: CHANCE DE {pct(P_MINE)}", GOLD, INK),
        (T_NONE, "E NINGUÉM AQUI TEM A SUA DATA", CREAM, INK),
        (T_PAIRS, "MAS QUALQUER PAR VALE!", TEAL, CREAM),
        (T_PAIRS + 2.0, "TODO MUNDO COM TODO MUNDO…", CREAM, INK),
        (full, f"{N_PAIRS} PARES. BASTA UM COINCIDIR.", TEAL, CREAM),
        (T_MORE, "E SE CHEGAR MAIS GENTE?", CREAM, INK),
        (t30, f"30 PESSOAS: {pct(chance(30))}", CREAM, INK),
        (33.0, "CHEGANDO MAIS…", CREAM, INK),
        (t50, f"50 PESSOAS: {pct(chance(50))}", GOLD, INK),
        (35.0, "E MAIS…", CREAM, INK),
        (t70, f"70 PESSOAS: {pct(chance(70))}", RED, CREAM),
        (T_ANS, "DE VOLTA AOS 23: COINCIDÊNCIA?", CREAM, INK),
        (T_ANS + 1.8, f"NÃO: É MAIS PROVÁVEL QUE SIM ({P23})", TEAL, CREAM),
    ]
    pops = []
    prev = None
    for r in rows:
        if prev is not None and r["t"] > T_CUT and r["n"] > prev:
            pops.append((r["t"], r["n"]))
        prev = r["n"]
    _script.update(caps=caps, pops=pops, full=full, t30=t30, t50=t50, t70=t70)
    return _script


def cues(L):
    S = script(L)
    c = [(0.1, "boing.wav", 0.5), (0.2, "sparkle.wav", 0.5), (2.3, "squeak.wav", 0.4), (T_CUT, "zip-up.wav", 0.55),
         (T_23, "ding.wav", 0.7), (T_REV, "sparkle.wav", 0.6), (T_REV + 0.1, "boing.wav", 0.5),
         (T_TRAP, "squeak.wav", 0.45), (T_NONE, "slide-down.wav", 0.45), (T_PAIRS, "zip-up.wav", 0.6),
         (S["full"], "ding.wav", 0.7), (T_MORE, "power-up.wav", 0.5), (S["t30"], "ding.wav", 0.45),
         (S["t50"], "ding.wav", 0.5), (S["t70"], "ding.wav", 0.6), (T_ANS, "puff.wav", 0.4),
         (T_ANS + 1.8, "sparkle.wav", 0.55), (T_CARD, "sparkle.wav", 0.5)]
    for t, n in S["pops"]:                               # a soft pop for every sign that goes up
        if n < FIRST:
            c.append((t + 0.12, "puff.wav", 0.32))
        elif n > FIRST and n % 3 == 0:
            c.append((t, "puff.wav", 0.22))
    return sorted(c)


def hook_caption(d, t):
    """The hook line is too long for one chip: two stacked lines."""
    if t >= 2.3:
        return
    k = hud.ease(t / 0.22) if t > 0 else 1.0
    a = int(255 * max(k, 0.999 if t < 0.05 else 0))
    hud.chip(d, hud.W // 2, 338, "SÓ 23 PESSOAS.", 46, CREAM, INK, a)
    hud.chip(d, hud.W // 2, 424, "E DOIS FAZEM ANIVERSÁRIO JUNTOS.", 46, TEAL, CREAM, a)


def gauge(d, p, y=1808):
    """Thin bar: the chance from 0 to 100%, with a tick at 50%."""
    x0, x1 = 190, hud.W - 190
    d.rounded_rectangle((x0 - 4, y - 13, x1 + 4, y + 13), 13, fill=(38, 22, 12, 235))
    d.rounded_rectangle((x0, y - 9, x1, y + 9), 9, fill=(222, 206, 180, 255))
    w = (x1 - x0) * min(max(p / 100.0, 0.0), 1.0)
    if w > 4:
        d.rounded_rectangle((x0, y - 9, x0 + max(w, 18), y + 9), 9, fill=(TEAL if p >= 50 else GOLD) + (255,))
    xm = (x0 + x1) // 2
    d.rectangle((xm - 3, y - 20, xm + 3, y + 20), fill=(38, 22, 12, 255))
    hud.outlined(d, x0 - 20, y, "0", 30, (255, 240, 220), anchor="rm")
    hud.outlined(d, x1 + 20, y, "100", 30, (255, 240, 220), anchor="lm")


def draw(d, t, row, L):
    S = script(L)
    for y in range(0, 300):                              # a soft dark band keeps the title calm over busy shots
        a = int(135 * min(1.0, (300 - y) / 150.0))
        d.line((0, y, hud.W, y), fill=(30, 18, 10, a))
    hud.title(d, ("23 PESSOAS:", "DOIS ANIVERSÁRIOS IGUAIS?"))
    hook_caption(d, t)
    hud.caption(d, t, S["caps"], until=T_CARD)
    p = row["pts"]

    # who is who: VOCÊ is the first guest in; the pair is marked by its glowing signs
    if (T_CUT <= t < 7.2 and row["pts"]["you"][0] > 0.03) or T_TRAP + 0.2 < t < T_PAIRS + 0.6:
        hud.tag(d, p["you"], "VOCÊ", 34, dy=-26)

    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, f"23 PESSOAS: {P23}", "mais provável ter data repetida do que não ter"),
                                (GOLD, f"{N_PAIRS} PARES", "qualquer dupla pode coincidir, não só você"),
                                (RED, f"70 PESSOAS: {pct(chance(70))}", "aí é quase impossível não repetir")],
                 NEXT, y0=1240)
        return

    # the counter
    if t < T_CUT:
        hud.counter(d, "PESSOAS: 23", y=1612)
        hud.chip(d, hud.W // 2, 1722, "DATAS POSSÍVEIS: 365", 44, CREAM, INK, pad=(26, 14))
    elif T_TRAP <= t < T_PAIRS:
        none = t >= T_NONE
        hud.counter(d, "IGUAIS À SUA: 0" if none else f"COMPARAÇÕES: {row['cmp']}", y=1612,
                    fill=CREAM if none or not row["cmp"] else GOLD)
        k = hud.ease((t - T_TRAP - 2.0) / 0.25)
        if k > 0:
            hud.chip(d, hud.W // 2, 1722, f"ALGUÉM COM A SUA DATA: {pct(P_MINE)}", 44, CREAM, INK, int(255 * k), pad=(26, 14))
        else:
            hud.chip(d, hud.W // 2, 1722, "VOCÊ CONTRA OS OUTROS 22", 44, CREAM, INK, pad=(26, 14))
    elif T_PAIRS <= t < T_MORE:
        done = row["pairs"] >= N_PAIRS
        hud.counter(d, f"PARES: {max(row['pairs'], FIRST - 1)}", y=1612, fill=TEAL if done else CREAM,
                    ink=CREAM if done else INK)
        hud.chip(d, hud.W // 2, 1722, "23 × 22 ÷ 2 = 253 PARES" if done else "ENTRE AS 23 PESSOAS", 44, CREAM, INK, pad=(26, 14))
    elif t >= T_ANS:
        hud.counter(d, f"23 PESSOAS: {P23}", y=1612, fill=TEAL, ink=CREAM)
        hud.chip(d, hud.W // 2, 1722, f"PORQUE SÃO {N_PAIRS} PARES", 44, CREAM, INK, pad=(26, 14))
    else:
        n, pr = row["n"], row["p"]
        hot = pr >= 50
        hud.counter(d, f"PESSOAS: {n}", y=1600)
        hud.chip(d, hud.W // 2, 1706, f"CHANCE DE REPETIR: {hud.num(pr, 1)}%", 44, TEAL if hot else CREAM,
                 CREAM if hot else INK, pad=(26, 14))
        gauge(d, pr)


if __name__ == "__main__":
    hud.run(draw, cues, END)
