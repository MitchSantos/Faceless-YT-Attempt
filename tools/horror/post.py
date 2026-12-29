"""Post looks for the folklore-survival style frames (grain, grade, found-footage camera, ink) + the choice screen.
    python -I tools/horror/post.py RAW_DIR OUT_DIR
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
W, H = 1080, 1920
FONT = str(ROOT / "assets/fonts/Inter-Black.otf")


def F(n):
    return ImageFont.truetype(FONT, n)


def load(p):
    return np.asarray(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32) / 255


def save(a, p):
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p, quality=92)


def grain(a, amt, seed=1):
    g = np.random.default_rng(seed).normal(0, amt, a.shape[:2])[..., None]
    return a + g


def vignette(a, k=0.55):
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return a * (1 - k * np.clip(r - 0.35, 0, 1) ** 1.6)[..., None]


def cine(a):
    lum = a.mean(2, keepdims=True)
    shadows = np.array([0.80, 0.95, 1.10])   # teal shadows, warm highlights
    highs = np.array([1.08, 1.0, 0.90])
    m = np.clip(lum * 1.6, 0, 1)
    a = a * (shadows * (1 - m) + highs * m)
    return grain(vignette(a, 0.6), 0.035)


def amber(a):
    """Lantern light on a cold night: teal shadows, amber highlights, a little more colour than cine."""
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.7, 0, 1)
    a = lum + (a - lum) * 1.12
    a = a * (np.array([0.78, 1.00, 1.04]) * (1 - m) + np.array([1.10, 1.0, 0.84]) * m)
    return grain(vignette(a, 0.55), 0.032)


def loch(a):
    """Last light in northern fog: slate blue shadows, a little peat brown and amber kept alive. Muted, never black and white."""
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.5, 0, 1)
    a = lum + (a - lum) * 1.42
    a = a * (np.array([0.80, 0.99, 1.16]) * (1 - m) + np.array([1.025, 1.0, 0.965]) * m)
    a = np.clip(a, 0, None)
    a = a * (1 + 0.16 * np.clip((lum - 0.25) * 2, -1, 1)) + 0.012
    return grain(vignette(a, 0.42), 0.028, 7)


def storm(a):
    """Tropical storm night: violet darkness, wet green kept alive, gold where a lamp burns."""
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    a = lum + (a - lum) * 1.22
    a = a * (np.array([0.93, 0.97, 1.12]) * (1 - m) + np.array([1.04, 1.0, 0.97]) * m)
    return grain(vignette(a, 0.50), 0.030, 9)


def haint(a):
    """Moonlight on old blue paint: teal in the shadows, silver on top, the lamp stays amber."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.30 * np.clip(glow - 0.45, 0, 1)
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.7, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.80, 1.05, 1.12]) * (1 - m) + np.array([0.93, 1.02, 1.05]) * m
    a = (lum + (a - lum) * 1.08) * (cool * (1 - warm) + np.array([1.05, 0.98, 0.88]) * warm) + np.array([0.004, 0.010, 0.014])
    return grain(vignette(a, 0.42), 0.030, 9)


def cinnabar(a):
    """Lantern night: lacquer red in the shadows, bone in the highlights, anything green stays green."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.34 * np.clip(glow - 0.42, 0, 1)
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.8, 0, 1)
    green = np.clip((a[..., 1:2] - np.maximum(a[..., :1], a[..., 2:])) * 9, 0, 1)
    tone = np.array([1.12, 0.93, 0.90]) * (1 - m) + np.array([1.05, 0.99, 0.92]) * m
    a = (lum + (a - lum) * 1.06) * (tone * (1 - green) + np.array([0.86, 1.06, 0.92]) * green) + np.array([0.014, 0.004, 0.005])
    return grain(vignette(a, 0.44), 0.030, 9)


def noon(a):
    """White heat: bleached highlights that bloom, gold in the middle, shadows that stay warm."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.42 * np.clip(glow - 0.52, 0, 1)
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.25, 0, 1)
    a = lum + (a - lum) * (1.10 - 0.30 * m)
    a = a * (np.array([1.03, 0.98, 0.93]) * (1 - m) + np.array([1.03, 1.0, 0.94]) * m)
    return grain(vignette(a, 0.22), 0.022, 9)


def aurora(a):
    """Polar night: ink-blue shadows, the green light glows and spills, firelight stays amber."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.38 * np.clip(glow - 0.34, 0, 1)
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.80, 1.00, 1.16]) * (1 - m) + np.array([0.95, 1.03, 1.02]) * m
    a = (lum + (a - lum) * (1.14 - 0.26 * warm)) * (cool * (1 - warm) + np.array([1.04, 0.99, 0.90]) * warm) + np.array([0.003, 0.008, 0.016])
    return grain(vignette(a, 0.42), 0.028, 9)


def frost(a):
    """The last night of the year: indigo shadows, candle gold that glows and spills, rose when the morning is real."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.40 * np.clip(glow - 0.36, 0, 1) * np.array([1.10, 0.96, 0.80])
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.5, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.88, 0.92, 1.20]) * (1 - m) + np.array([0.97, 0.99, 1.06]) * m
    a = (lum + (a - lum) * (1.16 - 0.16 * warm)) * (cool * (1 - warm) + np.array([1.05, 0.99, 0.88]) * warm) + np.array([0.007, 0.005, 0.018])
    return grain(vignette(a, 0.40), 0.026, 9)


def jade(a):
    """Warm wet night: milky jade mist, deep green-blue shadows, and marigold that glows wherever the lamp reaches."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.38 * np.clip(glow - 0.36, 0, 1)
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.80, 1.06, 1.02]) * (1 - m) + np.array([0.97, 1.04, 0.95]) * m
    a = (lum + (a - lum) * (1.10 + 0.04 * warm)) * (cool * (1 - warm) + np.array([1.06, 0.98, 0.84]) * warm) + np.array([0.003, 0.011, 0.012])
    return grain(vignette(a, 0.42), 0.028, 9)


def lacquer(a):
    """A painted black box: black-green shadows, birch white, and every flame red and gold."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.36 * np.clip(glow - 0.38, 0, 1) * np.array([1.12, 0.92, 0.74])
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.80, 1.03, 0.98]) * (1 - m) + np.array([0.99, 1.02, 0.97]) * m
    a = (lum + (a - lum) * (1.05 + 0.22 * warm)) * (cool * (1 - warm) + np.array([1.08, 0.97, 0.80]) * warm) + np.array([0.004, 0.009, 0.008])
    return grain(vignette(a, 0.42), 0.028, 9)


def dashlight(a):
    """Rain at night from inside a warm car: petrol-blue dark, amber dials, headlight cream that spreads a little."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.34 * np.clip(glow - 0.40, 0, 1) * np.array([1.05, 0.98, 0.86])
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.76, 1.02, 1.12]) * (1 - m) + np.array([0.96, 1.01, 1.00]) * m
    a = (lum + (a - lum) * (1.10 + 0.10 * warm)) * (cool * (1 - warm) + np.array([1.06, 0.98, 0.84]) * warm) + np.array([0.003, 0.009, 0.013])
    return grain(vignette(a, 0.42), 0.028, 9)


def beams(a):
    """Headlights on an empty farm road: ink violet in the dark, warm straw and white where a lamp reaches, one small red that stays red."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.44 * np.clip(glow - 0.36, 0, 1) * np.array([1.06, 0.97, 0.84])
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.7, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.96, 0.90, 1.20]) * (1 - m) + np.array([1.00, 1.00, 1.01]) * m
    a = (lum + (a - lum) * (1.06 + 0.12 * warm)) * (cool * (1 - warm) + np.array([1.05, 0.98, 0.86]) * warm) + np.array([0.008, 0.005, 0.016])
    return grain(vignette(a, 0.40), 0.030, 9)


def tasogare(a):
    """The hour when one cannot tell who is coming (Japan): plum and indigo in the shadows, a pink sky that glows, tangerine under the lamps, one red that burns."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.34 * np.clip(glow - 0.40, 0, 1) * np.array([1.10, 0.90, 0.96])
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.7, 0, 1)
    red = np.clip((a[..., :1] - np.maximum(a[..., 1:2], a[..., 2:])) * 3, 0, 1)
    cool = np.array([0.98, 0.95, 1.13]) * (1 - m) + np.array([1.00, 1.00, 1.00]) * m
    a = (lum + (a - lum) * (1.06 + 0.08 * red)) * (cool * (1 - red) + np.array([1.05, 0.96, 0.97]) * red) + np.array([0.010, 0.006, 0.018])
    a = np.where(a > 0.82, 0.82 + (a - 0.82) * 0.62, a)
    return grain(vignette(a, 0.42), 0.026, 37)


def gloaming(a):
    """The last light on a bog road: plum in the shadows, apricot that glows round the sun, gold that stays gold, and one sick green light."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.34 * np.clip(glow - 0.42, 0, 1) * np.array([1.12, 0.92, 0.78])
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.7, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([1.04, 0.95, 1.12]) * (1 - m) + np.array([1.00, 1.00, 1.00]) * m
    a = (lum + (a - lum) * (1.08 + 0.10 * warm)) * (cool * (1 - warm) + np.array([1.05, 0.975, 0.90]) * warm) + np.array([0.010, 0.006, 0.014])
    a = np.where(a > 0.80, 0.80 + (a - 0.80) * 0.60, a)
    return grain(vignette(a, 0.42), 0.026, 31)


def varnish(a):
    """An old sea painting under yellowed varnish: umber and bottle green in the dark, cream where a lamp falls, and an ember red that glows."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.42 * np.clip(glow - 0.30, 0, 1) * np.array([1.12, 0.94, 0.78])
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.7, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.92, 1.03, 0.94]) * (1 - m) + np.array([1.03, 1.01, 0.94]) * m
    a = (lum + (a - lum) * (1.05 + 0.16 * warm)) * (cool * (1 - warm) + np.array([1.07, 0.97, 0.86]) * warm) + np.array([0.014, 0.013, 0.008])
    return grain(vignette(a, 0.42), 0.030, 9)


def peat(a):
    """An Irish night: moss-green and silver out of doors, peat-fire orange inside, and a soft bloom on whatever burns or shines."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.34 * np.clip(glow - 0.40, 0, 1) * np.array([1.06, 1.0, 0.84])
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.82, 1.07, 0.96]) * (1 - m) + np.array([0.96, 1.02, 0.99]) * m
    a = (lum + (a - lum) * (1.04 + 0.12 * warm)) * (cool * (1 - warm) + np.array([1.05, 0.97, 0.84]) * warm) + np.array([0.004, 0.010, 0.008])
    return grain(vignette(a, 0.40), 0.028, 9)


def aegean(a):
    """A white village by the sea at night: lapis in the shadows, moonlit lime that stays clean, ember gold that spills out of doors."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.32 * np.clip(glow - 0.42, 0, 1) * np.array([1.10, 0.98, 0.80])
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.5, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.74, 0.92, 1.24]) * (1 - m) + np.array([0.95, 1.00, 1.05]) * m
    a = (lum + (a - lum) * (1.10 + 0.12 * warm)) * (cool * (1 - warm) + np.array([1.07, 0.97, 0.80]) * warm) + np.array([0.003, 0.006, 0.016])
    return grain(vignette(a, 0.40), 0.028, 9)


def larch(a):
    """The north woods in October: blue in the shade and the mist, gold wherever the sun or a needle is, and the light spills a little."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.30 * np.clip(glow - 0.42, 0, 1) * np.array([1.08, 0.98, 0.80])
    lum = a.mean(2, keepdims=True)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 5, 0, 1)
    m = np.clip(lum * 1.5, 0, 1)
    cool = np.array([0.84, 0.99, 1.13]) * (1 - m) + np.array([0.95, 1.01, 1.05]) * m
    a = (lum + (a - lum) * (1.08 + 0.14 * warm)) * (cool * (1 - warm) + np.array([1.06, 0.98, 0.82]) * warm)
    a = np.clip(a, 0, None)
    a = a + 0.10 * (a - 0.38) * np.clip(1 - np.abs(a - 0.45) * 1.6, 0, 1)
    return grain(vignette(a + np.array([0.002, 0.005, 0.012]), 0.34), 0.026, 9)


def snowblind(a):
    """A white fear: everything pale burns out and spills over, the dark is blue and thin, and nothing has a colour but what is red."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-5, 6)) / 11
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.55 * np.clip(glow - 0.40, 0, 1) * np.array([0.90, 1.00, 1.12])
    lum = a.mean(2, keepdims=True)
    red = np.clip((a[..., :1] - 2.1 * np.maximum(a[..., 1:2], a[..., 2:])) * 6, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 3.0, 0, 1) * (1 - red)
    m = np.clip(lum * 1.6, 0, 1)
    cool = np.array([0.84, 0.97, 1.20]) * (1 - m) + np.array([0.95, 1.00, 1.05]) * m
    a = (lum + (a - lum) * (0.62 + 0.14 * warm + 0.62 * red)) * (cool * (1 - warm) * (1 - red) + np.array([1.03, 0.98, 0.90]) * warm + np.array([1.12, 0.92, 0.90]) * red)
    a = np.clip(a, 0, None)
    a = a + 0.12 * (a - 0.40) * np.clip(1 - np.abs(a - 0.45) * 1.7, 0, 1)
    return grain(vignette(a + np.array([0.010, 0.014, 0.024]), 0.24), 0.026, 9)


def stainless(a):
    """An elevator after midnight: brushed steel and old green paint under a cold tube, almost without colour. One thing is orange."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.42 * np.clip(glow - 0.45, 0, 1) * np.array([0.96, 1.05, 1.00])
    a = np.clip(a, 0, None)
    lum = a.mean(2, keepdims=True)
    hot = np.clip((a[..., :1] - 2.7 * a[..., 2:] - 0.02) * 7, 0, 1) * np.clip((a[..., :1] - 2.0 * a[..., 1:2]) * 12, 0, 1)      # orange, and the red light
    warm = np.clip((a[..., :1] - a[..., 2:]) * 3.0, 0, 1) * (1 - hot)
    m = np.clip(lum * 1.5, 0, 1)
    cool = np.array([0.86, 1.02, 1.05]) * (1 - m) + np.array([0.98, 1.02, 0.99]) * m
    a = (lum + (a - lum) * (0.70 + 0.06 * warm + 0.62 * hot)) * (cool * (1 - hot) + np.array([1.12, 0.97, 0.86]) * hot)
    a = np.clip(a, 0, None)
    a = a + 0.20 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.009, 0.010]), 0.40), 0.030, 9)


def sunup(a):
    """The hour before the sun in a small Texas town: plum shadows, fog the colour of a peach, and red lamps that mean stop."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.34 * np.clip(glow - 0.42, 0, 1) * np.array([1.06, 0.92, 0.82])
    a = np.clip(a, 0, None) ** 1.05
    lum = a.mean(2, keepdims=True)
    red = np.clip((a[..., :1] - 2.2 * a[..., 1:2]) * 5, 0, 1)
    m = np.clip(lum * 1.45, 0, 1)
    tone = np.array([0.90, 0.92, 1.16]) * (1 - m) + np.array([1.07, 0.985, 0.90]) * m
    a = (lum + (a - lum) * (1.06 + 0.30 * red)) * (tone * (1 - red) + np.array([1.10, 0.92, 0.86]) * red)
    a = np.clip(a, 0, None)
    a = a + 0.34 * (a - 0.40) * np.clip(1 - np.abs(a - 0.42) * 1.7, 0, 1)
    return grain(vignette(a + np.array([0.007, 0.005, 0.012]), 0.38), 0.030, 9)


def brass(a):
    """Half a mile under the ground: soot black, stone the colour of cold ash, and a brass flame that lets everything near it glow."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.46 * np.clip(glow - 0.30, 0, 1) * np.array([1.08, 0.90, 0.60])
    a = np.clip(a, 0, None) ** 0.93
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.7, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 3.2, 0, 1)
    cool = np.array([0.88, 1.00, 1.14]) * (1 - m) + np.array([0.98, 1.01, 1.02]) * m
    a = (lum + (a - lum) * (0.98 - 0.10 * warm)) * (cool * (1 - warm) + np.array([1.04, 0.99, 0.88]) * warm)
    a = np.clip(a, 0, None)
    a = a + 0.12 * (a - 0.34) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.006, 0.008, 0.013]), 0.36), 0.030, 9)


def tunnel(a):
    """The last metro: steel that is almost blue, tiles under tube light, black where the rails go. Only what is painted green has a warm light inside."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.40 * np.clip(glow - 0.40, 0, 1) * np.array([0.98, 1.04, 1.04])
    a = np.clip(a, 0, None) ** 0.90
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.5, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 3.4, 0, 1)
    cool = np.array([0.84, 1.00, 1.16]) * (1 - m) + np.array([0.95, 1.02, 1.05]) * m
    a = (lum + (a - lum) * (0.86 + 0.24 * warm)) * (cool * (1 - warm) + np.array([1.05, 0.98, 0.88]) * warm)
    a = np.clip(a, 0, None)
    a = a + 0.16 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.008, 0.013]), 0.40), 0.028, 9)


def umi(a):
    """A black sea in the fog: ink with a little green in it, one lantern the colour of persimmons, and fire that is cold."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.40 * np.clip(glow - 0.34, 0, 1)
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.80, 1.02, 1.09]) * (1 - m) + np.array([0.94, 1.03, 1.03]) * m
    a = (lum + (a - lum) * (1.12 - 0.04 * warm)) * (cool * (1 - warm) + np.array([1.07, 0.97, 0.86]) * warm)
    a = np.clip(a, 0, None)
    a = a + 0.10 * (a - 0.30) * np.clip(1 - np.abs(a - 0.35) * 1.9, 0, 1)
    return grain(vignette(a + np.array([0.002, 0.008, 0.012]), 0.40), 0.028, 9)


def holly(a):
    """Christmas in a cold valley: snow blue as ink outside, fir green, oxblood and gold inside; little lights bloom softly."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.50 * np.clip(glow - 0.34, 0, 1) * np.array([1.05, 0.97, 0.90])
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.84, 0.97, 1.16]) * (1 - m) + np.array([0.96, 1.01, 1.06]) * m
    a = (lum + (a - lum) * 1.12) * (cool * (1 - warm) + np.array([1.03, 1.00, 0.93]) * warm)
    a = np.clip(a, 0, None)
    a = a + 0.14 * (a - 0.32) * np.clip(1 - np.abs(a - 0.36) * 1.9, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.006, 0.012]), 0.40), 0.028, 9)


def ardoise(a):
    """The last night of December in Brittany: blue slate and hoar frost outside, honey and polished oak inside. Real colours, soft light round the flames."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.42 * np.clip(glow - 0.36, 0, 1) * np.array([1.05, 0.98, 0.90])
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.88, 0.97, 1.12]) * (1 - m) + np.array([0.97, 1.01, 1.05]) * m
    a = (lum + (a - lum) * (1.08 - 0.08 * warm)) * (cool * (1 - warm) + np.array([1.04, 1.00, 0.92]) * warm)
    a = np.clip(a, 0, None)
    a = a + 0.12 * (a - 0.32) * np.clip(1 - np.abs(a - 0.36) * 1.9, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.006, 0.012]), 0.42), 0.028, 9)


def hearth(a):
    """A snowed-in farmhouse in the thirties: straw gold and soot inside, pale indigo snow outside; the colours of an old hand-tinted postcard, blacks a little lifted."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.40 * np.clip(glow - 0.36, 0, 1) * np.array([1.04, 0.98, 0.88])
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.92, 0.98, 1.10]) * (1 - m) + np.array([1.00, 1.00, 1.01]) * m
    a = (lum + (a - lum) * (1.02 + 0.06 * warm)) * (cool * (1 - warm) + np.array([1.04, 0.99, 0.88]) * warm)
    a = np.clip(a, 0, None)
    a = a + 0.12 * (a - 0.32) * np.clip(1 - np.abs(a - 0.36) * 1.9, 0, 1)
    return grain(vignette(a + np.array([0.014, 0.011, 0.012]), 0.44), 0.034, 9)


def lava(a):
    """A black sand beach in Hawaii at midnight: green-blue dark, and everything the torches touch goes orange, with a bloom round each flame."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.50 * np.clip(glow - 0.30, 0, 1) * np.array([1.10, 0.90, 0.70])
    a = a ** 0.90                                               # lift the dark: a phone in daylight still shows the beach
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.82, 1.05, 1.08]) * (1 - m) + np.array([0.96, 1.01, 1.03]) * m
    a = (lum + (a - lum) * (1.12 + 0.02 * warm)) * (cool * (1 - warm) + np.array([1.06, 0.99, 0.88]) * warm)
    a = np.clip(a, 0, None)
    a = a + 0.12 * (a - 0.32) * np.clip(1 - np.abs(a - 0.36) * 1.9, 0, 1)
    return grain(vignette(a + np.array([0.002, 0.007, 0.010]), 0.42), 0.028, 9)


def bohio(a):
    """A painted wooden house in the Dominican mountains, just after the rain: wet green-black night, a turquoise wall, a coral door, one mango-yellow lamp."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.42 * np.clip(glow - 0.32, 0, 1) * np.array([1.12, 0.92, 0.62])
    a = a ** 0.90
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.80, 1.07, 0.99]) * (1 - m) + np.array([0.97, 1.01, 1.00]) * m
    a = (lum + (a - lum) * (1.18 + 0.05 * warm)) * (cool * (1 - warm) + np.array([1.06, 0.99, 0.84]) * warm)
    a = np.clip(a, 0, None)
    a = a + 0.12 * (a - 0.32) * np.clip(1 - np.abs(a - 0.36) * 1.9, 0, 1)
    return grain(vignette(a + np.array([0.001, 0.008, 0.007]), 0.42), 0.028, 9)


def barbe(a):
    """A rich quiet house after dark: petrol blue in every shadow, lamplight like old brass, and one drop that is really red."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.32 * np.clip(glow - 0.40, 0, 1) * np.array([1.16, 0.90, 0.54])
    a = np.clip(a, 0, None) ** 0.93
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.55, 0, 1)
    red = np.clip((a[..., :1] - 3.2 * a[..., 1:2]) * 7, 0, 1) * np.clip((a[..., :1] - 0.10) * 8, 0, 1)
    tone = np.array([0.80, 0.98, 1.14]) * (1 - m) + np.array([1.07, 1.00, 0.86]) * m
    a = (lum + (a - lum) * (1.02 + 0.28 * red)) * (tone * (1 - red) + np.array([1.10, 0.88, 0.88]) * red)
    a = np.clip(a, 0, None)
    a = a + 0.26 * (a - 0.35) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.001, 0.004, 0.009]), 0.44), 0.026, 9)


def yatai(a):
    """A city hill after rain: bottle glass in the shadows, vermilion paper lanterns, and one small cold screen."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.42 * np.clip(glow - 0.40, 0, 1) * np.array([1.06, 0.98, 0.90])
    a = np.clip(a, 0, None) ** 0.91
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    warm = np.clip((a[..., :1] - 1.3 * a[..., 2:3]) * 6, 0, 1)
    tone = np.array([0.82, 1.03, 1.02]) * (1 - m) + np.array([0.98, 1.01, 0.98]) * m
    a = (lum + (a - lum) * (0.96 + 0.04 * warm)) * (tone * (1 - warm) + np.array([1.05, 0.99, 0.92]) * warm)
    a = np.clip(a, 0, None)
    a = a + 0.24 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.001, 0.007, 0.007]), 0.42), 0.028, 9)


def mere(a):
    """A grey northern day, slate and brick and rain water, and two things in it that are far too bright: a green, and a red ball."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.24 * np.clip(glow - 0.44, 0, 1) * np.array([0.96, 1.00, 0.94])
    a = np.clip(a, 0, None) ** 0.93
    lum = a.mean(2, keepdims=True)
    hi, lo = a.max(2, keepdims=True), a.min(2, keepdims=True)
    sat = (hi - lo) / np.maximum(hi, 0.04)
    green = np.clip((a[..., 1:2] - np.maximum(a[..., :1] * 1.12, a[..., 2:3])) / np.maximum(hi, 0.04) * 3.2 - 0.10, 0, 1)
    red = np.clip((a[..., :1] - np.maximum(a[..., 1:2], a[..., 2:3])) / np.maximum(hi, 0.04) * 2.4 - 1.30, 0, 1)
    keep = np.clip(np.maximum(green, red) * np.clip(sat * 2.2, 0, 1), 0, 1)
    m = np.clip(lum * 1.4, 0, 1)
    tone = np.array([0.86, 0.99, 1.10]) * (1 - m) + np.array([1.02, 1.00, 0.95]) * m
    b = (lum + (a - lum) * 0.68) * tone
    c = lum + (a - lum) * 1.14
    a = np.clip(b * (1 - keep) + c * keep, 0, None)
    a = a + 0.22 * (a - 0.38) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.005, 0.008, 0.010]), 0.42), 0.026, 9)


def minmin(a):
    """EP50: the desert at night, rust and petrol blue; anything that shines is the colour of an old headlight and bleeds into the dust."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.34 * np.clip(glow - 0.34, 0, 1) * np.array([1.04, 0.90, 0.66])
    a = np.clip(a, 0, None) ** 0.92
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    warm = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.05) * 2.0 - 0.55, 0, 1) * np.clip(hi * 4 - 0.4, 0, 1)
    m = np.clip(lum * 1.4, 0, 1)
    tone = np.array([0.80, 1.00, 1.12]) * (1 - m) + np.array([1.06, 1.00, 0.88]) * m
    a = (lum + (a - lum) * (0.80 + 0.26 * warm)) * (tone * (1 - 0.65 * warm) + 0.65 * warm)
    a = np.clip(a, 0, None)
    a = a + 0.22 * (a - 0.38) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.007, 0.010, 0.013]), 0.42), 0.028, 9)


def vanity(a):
    """EP51: a pink and mint bathroom at night. Pink stays pink, the dark goes green, and lamps bloom like on an old print."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.26 * np.clip(glow - 0.42, 0, 1) * np.array([1.05, 0.88, 0.72])
    a = np.clip(a, 0, None) ** 0.94
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.5, 0, 1)
    tone = np.array([0.82, 1.03, 0.99]) * (1 - m) + np.array([1.05, 0.99, 0.92]) * m
    red = np.clip((a[..., :1] - a[..., 1:2]) / np.maximum(a.max(2, keepdims=True), 0.05) * 1.6 - 0.35, 0, 1)
    a = (lum + (a - lum) * (0.86 + 0.20 * red)) * (tone * (1 - 0.6 * red) + 0.6 * red)
    a = np.clip(a, 0, None)
    a = a + 0.20 * (a - 0.38) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.006, 0.012, 0.011]), 0.44), 0.028, 9)


def khlong(a):
    """EP53: a canal at night, 1860s. Teal-black water and one amber lamp; the only other colour is green."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.24 * np.clip(glow - 0.42, 0, 1) * np.array([1.06, 0.86, 0.58])
    a = np.clip(a, 0, None) ** 0.90
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    green = np.clip((a[..., 1:2] - np.maximum(a[..., :1], a[..., 2:3])) / np.maximum(hi, 0.04) * 3.0 - 0.25, 0, 1) * np.clip(hi * 6 - 0.4, 0, 1)
    m = np.clip(lum * 1.7 - 0.08, 0, 1)
    tone = np.array([0.80, 1.00, 1.12]) * (1 - m) + np.array([1.06, 0.98, 0.88]) * m
    a = (lum + (a - lum) * (0.90 + 0.42 * green)) * (tone * (1 - green) + green)
    a = np.clip(a, 0, None)
    a = a + 0.20 * (a - 0.38) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.003, 0.009, 0.014]), 0.42), 0.027, 9)


def kidul(a):
    """EP56: an old hotel by the sea, cream and teak. Only what is hers has a colour."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * np.clip(glow - 0.44, 0, 1) * np.array([0.98, 1.00, 0.88])
    a = np.clip(a, 0, None) ** 0.87
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    sea = np.clip((a[..., 1:2] - a[..., :1]) / np.maximum(hi, 0.04) * 2.6 - 0.30, 0, 1) * np.clip(hi * 6 - 0.3, 0, 1)
    m = np.clip(lum * 1.4, 0, 1)
    tone = np.array([0.94, 0.98, 0.96]) * (1 - m) + np.array([1.03, 1.00, 0.91]) * m
    a = (lum + (a - lum) * (0.80 + 0.32 * sea)) * (tone * (1 - sea) + sea)
    a = np.clip(a, 0, None)
    a = a + 0.20 * (a - 0.38) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.003, 0.007, 0.007]), 0.40), 0.026, 9)


def rehe(a):
    """EP55: blue frost, white snow. The only warm thing for miles is what looks out of the pot."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    red = np.clip(glow[..., :1] - glow[..., 2:3], 0, 1)
    a = a + 0.16 * np.clip(glow - 0.50, 0, 1) * np.array([0.84, 0.95, 1.06]) + 0.34 * red * np.array([1.0, 0.24, 0.05])
    a = np.clip(a, 0, None) ** 0.90
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    fire = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.04) * 1.9 - 0.75, 0, 1) * np.clip(hi * 5 - 0.6, 0, 1)
    m = np.clip(lum * 1.45, 0, 1)
    tone = np.array([0.82, 0.96, 1.18]) * (1 - m) + np.array([0.97, 1.00, 1.05]) * m
    a = (lum + (a - lum) * (0.86 + 0.40 * fire)) * (tone * (1 - fire) + fire)
    a = np.clip(a, 0, None)
    a = a + 0.20 * (a - 0.40) * np.clip(1 - np.abs(a - 0.42) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.003, 0.006, 0.013]), 0.40), 0.026, 9)


def wode(a):
    """EP57: a stormy night in steel and slate. One red thing in it, and one torch."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * np.clip(glow - 0.45, 0, 1) * np.array([0.88, 0.97, 1.05])
    a = np.clip(a, 0, None) ** 0.84
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    red = np.clip((a[..., :1] - np.maximum(a[..., 1:2], a[..., 2:3])) / np.maximum(hi, 0.03) * 2.2 - 0.95, 0, 1) * np.clip(hi * 8 - 0.4, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.04) * 1.6 - 0.30, 0, 1)
    m = np.clip(lum * 1.35, 0, 1)
    tone = np.array([0.80, 0.97, 1.16]) * (1 - m) + np.array([0.95, 1.00, 1.06]) * m
    cool = lum + (a - lum) * (0.62 + 0.30 * warm)
    a = cool * (tone * (1 - 0.8 * warm) + 0.8 * warm) * (1 - red) + (lum + (a - lum) * 1.22) * red
    a = np.clip(a, 0, None)
    a = a + 0.24 * (a - 0.38) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.003, 0.006, 0.012]), 0.38), 0.028, 9)


def kar(a):
    """EP59: snow at night, blue and grey. Only tea is red."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * np.clip(glow - 0.45, 0, 1) * np.array([0.90, 0.98, 1.08])
    a = np.clip(a, 0, None) ** 0.88
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    red = np.clip((a[..., :1] - a[..., 1:2]) / np.maximum(hi, 0.05) * 2.6 - 0.85, 0, 1) * np.clip(hi * 6 - 0.5, 0, 1)
    m = np.clip(lum * 1.30, 0, 1)
    tone = np.array([0.90, 0.99, 1.07]) * (1 - m) + np.array([0.985, 1.00, 1.015]) * m
    cool = (lum + (a - lum) * 0.52) * tone
    tea = (lum + (a - lum) * 1.10) * np.array([1.05, 0.92, 0.88])
    a = np.clip(cool * (1 - red) + tea * red, 0, None)
    a = a + 0.26 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.007, 0.011]), 0.38), 0.027, 9)


def cera(a):
    """EP58: wet slate, moss and lime. Only wax and what burns on it is warm."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.22 * np.clip(glow - 0.42, 0, 1) * np.array([1.05, 0.95, 0.80])
    a = np.clip(a, 0, None) ** 0.86
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    warm = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.04) * 1.9 - 0.34, 0, 1) * np.clip(hi * 7 - 0.4, 0, 1)
    m = np.clip(lum * 1.35, 0, 1)
    tone = np.array([0.86, 1.00, 1.02]) * (1 - m) + np.array([0.97, 1.01, 0.99]) * m
    cool = (lum + (a - lum) * 0.74) * tone
    gold = (lum + (a - lum) * 1.06) * np.array([1.03, 1.00, 0.94])
    a = np.clip(cool * (1 - warm) + gold * warm, 0, None)
    a = a + 0.24 * (a - 0.38) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.009, 0.009]), 0.36), 0.026, 9)


def ulua(a):
    """EP54: one lantern on old lime. Whatever is drawn is black, whatever is sea is blue."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.24 * np.clip(glow - 0.42, 0, 1) * np.array([1.03, 0.94, 0.80])
    a = np.clip(a, 0, None) ** 0.88
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    blue = np.clip((a[..., 2:3] - a[..., :1]) / np.maximum(hi, 0.04) * 2.4 - 0.25, 0, 1) * np.clip(hi * 6 - 0.2, 0, 1)
    m = np.clip(lum * 1.4, 0, 1)
    tone = np.array([1.00, 0.97, 0.88]) * (1 - m) + np.array([1.03, 1.00, 0.92]) * m
    a = (lum + (a - lum) * (0.80 + 0.34 * blue)) * (tone * (1 - blue) + blue)
    a = np.clip(a, 0, None)
    a = a + 0.26 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.006, 0.005, 0.004]), 0.42), 0.030, 9)


def soot(a):
    """EP52: London in 1838, all smoke and lamp oil. Everything is brown but one thing: his blue."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.26 * np.clip(glow - 0.40, 0, 1) * np.array([1.04, 0.92, 0.74])
    a = np.clip(a, 0, None) ** 0.90
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    blue = np.clip((a[..., 2:3] - a[..., :1]) / np.maximum(hi, 0.04) * 2.2 - 0.35, 0, 1) * np.clip(hi * 6 - 0.3, 0, 1)
    m = np.clip(lum * 1.4, 0, 1)
    tone = np.array([1.02, 0.98, 0.80]) * (1 - m) + np.array([1.05, 1.00, 0.88]) * m
    a = (lum + (a - lum) * (0.74 + 0.46 * blue)) * (tone * (1 - blue) + blue)
    a = np.clip(a, 0, None)
    a = a + 0.22 * (a - 0.38) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.012, 0.009, 0.004]), 0.44), 0.030, 9)


def koikoi(a):
    """EP49: a school at night. One pair of heels is red; nothing else is."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.28 * np.clip(glow - 0.38, 0, 1) * np.array([0.92, 0.96, 1.00])
    a = np.clip(a, 0, None) ** 0.90
    lum = a.mean(2, keepdims=True)
    hi, lo = a.max(2, keepdims=True), np.maximum(a[..., 1:2], a[..., 2:3])
    red = np.clip(((a[..., :1] - lo) / np.maximum(hi, 0.04) - 0.66) / 0.16, 0, 1) * np.clip(hi * 6 - 0.5, 0, 1)
    m = np.clip(lum * 1.4, 0, 1)
    tone = np.array([0.84, 0.99, 1.10]) * (1 - m) + np.array([1.04, 1.01, 0.92]) * m
    a = (lum + (a - lum) * (0.70 + 0.42 * red)) * (tone * (1 - red) + red)
    a = np.clip(a, 0, None)
    a = a + 0.22 * (a - 0.38) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.007, 0.010, 0.013]), 0.42), 0.027, 9)


def bayou(a):
    """Still black water: everything goes the green of moss and old glass, and only copper, brown eggs and two eyes stay warm."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.30 * np.clip(glow - 0.36, 0, 1) * np.array([1.00, 0.84, 0.58])
    a = np.clip(a, 0, None) ** 0.90
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    warm = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.05) * 2.2 - 0.85, 0, 1) * np.clip(hi * 4 - 0.5, 0, 1)
    m = np.clip(lum * 1.4, 0, 1)
    tone = np.array([0.80, 1.05, 0.92]) * (1 - m) + np.array([1.05, 1.02, 0.86]) * m
    a = (lum + (a - lum) * (0.66 + 0.44 * warm)) * (tone * (1 - 0.8 * warm) + 0.8 * warm)
    a = np.clip(a, 0, None)
    a = a + 0.22 * (a - 0.38) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.006, 0.011, 0.009]), 0.42), 0.028, 9)


def hameln(a):
    """An old wall painting of a day in June: chalk, sage and grey, and the only two colours that have not faded are red and yellow. At night it is all pewter."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.26 * np.clip(glow - 0.44, 0, 1) * np.array([1.00, 0.95, 0.82])
    a = np.clip(a, 0, None) ** 0.94
    lum = a.mean(2, keepdims=True)
    hi, lo = a.max(2, keepdims=True), a.min(2, keepdims=True)
    keep = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.05) * 2.6 - 1.15, 0, 1) * np.clip(hi * 5 - 0.7, 0, 1)
    m = np.clip(lum * 1.5, 0, 1)
    tone = np.array([0.93, 0.99, 1.05]) * (1 - m) + np.array([1.04, 1.01, 0.93]) * m
    a = (lum + (a - lum) * (0.72 + 0.44 * keep)) * (tone * (1 - keep) + keep)
    a = np.clip(a, 0, None)
    a = a + 0.22 * (a - 0.40) * np.clip(1 - np.abs(a - 0.42) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.008, 0.008, 0.009]), 0.40), 0.030, 9)


def farol(a):
    """One iron lantern in an indigo street: ochre where its light falls, teal where it does not, and the rain between them."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.36 * np.clip(glow - 0.34, 0, 1) * np.array([1.00, 0.80, 0.50])
    a = np.clip(a, 0, None) ** 0.92
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    cold = np.clip((a[..., 2:3] - 1.02 * a[..., :1]) * 6, 0, 1)
    tone = np.array([0.88, 1.00, 1.10]) * (1 - m) + np.array([1.05, 1.00, 0.92]) * m
    tone = tone * (1 - cold) + np.array([0.80, 1.02, 1.10]) * cold
    a = (lum + (a - lum) * 1.10) * tone
    a = np.clip(a, 0, None)
    a = a + 0.22 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.002, 0.006, 0.012]), 0.42), 0.028, 9)


def tenebris(a):
    """One fire in a dark kitchen, as in the old Dutch paintings: umber shadows, honey where the light falls, and the night outside the window green-blue."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.34 * np.clip(glow - 0.36, 0, 1) * np.array([1.00, 0.86, 0.62])
    a = np.clip(a, 0, None) ** 0.94
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.5, 0, 1)
    cold = np.clip((a[..., 2:3] - 1.05 * a[..., :1]) * 6, 0, 1)
    tone = np.array([1.05, 0.98, 0.90]) * (1 - m) + np.array([1.02, 1.00, 0.95]) * m
    tone = tone * (1 - cold) + np.array([0.86, 1.03, 1.03]) * cold
    a = (lum + (a - lum) * (1.02 + 0.02 * cold)) * tone
    a = np.clip(a, 0, None)
    a = a + 0.20 * (a - 0.38) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.010, 0.006, 0.003]), 0.42), 0.028, 9)


def dove(a):
    """Grey rooms and snow light: almost no colour at all, but skin stays skin, a candle stays a candle, and the ribbon is the only green in the world."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.30 * np.clip(glow - 0.45, 0, 1) * np.array([1.00, 0.99, 0.97])
    a = np.clip(a, 0, None) ** 0.93
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.4, 0, 1)
    green = np.clip((a[..., 1:2] - np.maximum(a[..., :1], a[..., 2:3]) * 1.12) * 14, 0, 1)
    warm = np.clip((a[..., :1] - 1.08 * a[..., 2:3]) * 5, 0, 1)
    tone = np.array([0.95, 0.98, 1.05]) * (1 - m) + np.array([1.01, 1.00, 0.985]) * m
    a = (lum + (a - lum) * (0.66 + 0.26 * warm + 0.72 * green)) * tone
    a = np.clip(a, 0, None)
    a = a + 0.24 * (a - 0.40) * np.clip(1 - np.abs(a - 0.42) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.005, 0.009]), 0.42), 0.028, 9)


def galerie(a):
    """New Year's Eve over the snow: indigo in the shadows, the moon like cream, and one lantern."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.40 * np.clip(glow - 0.40, 0, 1) * np.array([1.00, 0.98, 0.94])
    a = np.clip(a, 0, None) ** 0.91
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.5, 0, 1)
    warm = np.clip((a[..., :1] - 1.20 * a[..., 2:3]) * 6, 0, 1)
    tone = np.array([0.88, 0.95, 1.12]) * (1 - m) + np.array([1.01, 1.00, 0.97]) * m
    a = (lum + (a - lum) * (0.90 + 0.10 * warm)) * (tone * (1 - warm) + np.array([1.05, 0.99, 0.91]) * warm)
    a = np.clip(a, 0, None)
    a = a + 0.23 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.003, 0.004, 0.012]), 0.42), 0.028, 9)


def myrka(a):
    """An Icelandic winter night: silver on the snow, ink in the shadows, breath you can see, and one red coat."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.34 * np.clip(glow - 0.42, 0, 1) * np.array([0.94, 0.98, 1.04])
    a = np.clip(a, 0, None) ** 0.93
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.5, 0, 1)
    warm = np.clip((a[..., :1] - 1.12 * a[..., 2:3]) * 7, 0, 1)
    tone = np.array([0.82, 0.96, 1.13]) * (1 - m) + np.array([0.98, 1.00, 1.01]) * m
    a = (lum + (a - lum) * (0.68 + 0.26 * warm)) * (tone * (1 - warm) + np.array([1.03, 0.98, 0.95]) * warm)
    a = np.clip(a, 0, None)
    a = a + 0.30 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.7, 0, 1)
    return grain(vignette(a + np.array([0.002, 0.005, 0.010]), 0.46), 0.030, 9)


def ridge(a):
    """A cabin in the old mountains: lamplight like honey on logs, a yard the colour of cold tea with blue in it, and a green that does not belong to any lamp."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.36 * np.clip(glow - 0.42, 0, 1) * np.array([1.02, 1.00, 0.86])
    a = np.clip(a, 0, None) ** 0.90
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.5, 0, 1)
    fox = np.clip((a[..., 1:2] - 1.35 * a[..., 2:3]) * 5, 0, 1) * np.clip((a[..., 1:2] - 1.8 * a[..., :1]) * 6, 0, 1)
    warm = np.clip((a[..., :1] - 1.25 * a[..., 2:3]) * 6, 0, 1)
    tone = np.array([0.90, 1.00, 1.08]) * (1 - m) + np.array([0.98, 1.01, 1.00]) * m
    a = (lum + (a - lum) * (0.92 - 0.14 * warm + 0.22 * fox)) * (tone * (1 - warm) + np.array([1.04, 1.00, 0.92]) * warm)
    a = np.clip(a, 0, None)
    a = a + 0.22 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.002, 0.005, 0.009]), 0.40), 0.028, 9)


def belle(a):
    """A grand hotel by gaslight: plum in the shadows, old gold in the light. Rose stays rose, and the blue of the other room stays cold."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.36 * np.clip(glow - 0.44, 0, 1) * np.array([1.12, 0.94, 0.72])
    a = np.clip(a, 0, None) ** 0.93
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.5, 0, 1)
    blue = np.clip((a[..., 2:3] - 1.10 * a[..., :1]) * 7, 0, 1)
    tone = np.array([1.06, 0.93, 1.02]) * (1 - m) + np.array([1.06, 1.00, 0.88]) * m
    a = (lum + (a - lum) * (0.94 + 0.12 * blue)) * (tone * (1 - blue) + np.array([0.94, 1.01, 1.07]) * blue)
    a = np.clip(a, 0, None)
    a = a + 0.22 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.008, 0.002, 0.008]), 0.42), 0.028, 9)


def qilou(a):
    """A covered street in the rain at night: sea-green shadows, lamplight the colour of weak tea. Red is kept for the envelope, the thread and the bride."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.34 * np.clip(glow - 0.44, 0, 1) * np.array([1.04, 1.02, 0.86])
    a = np.clip(a, 0, None) ** 0.92
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.5, 0, 1)
    red = np.clip((a[..., :1] - 2.3 * a[..., 1:2]) * 6, 0, 1) * np.clip((a[..., :1] - 0.08) * 8, 0, 1)
    tone = np.array([0.82, 1.04, 1.02]) * (1 - m) + np.array([1.04, 1.01, 0.90]) * m
    a = (lum + (a - lum) * (0.96 + 0.10 * red)) * (tone * (1 - red) + np.array([1.08, 0.92, 0.88]) * red)
    a = np.clip(a, 0, None)
    a = a + 0.24 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.001, 0.006, 0.007]), 0.42), 0.028, 9)


def bor(a):
    """An old pine wood late in the day: honey light in shafts, moss that almost glows, trunks the colour of rust, and shadows that go bottle green. Only the scarf is really red."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.36 * np.clip(glow - 0.42, 0, 1) * np.array([1.12, 0.94, 0.62])
    a = np.clip(a, 0, None) ** 0.94
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.5, 0, 1)
    red = np.clip((a[..., :1] - 2.1 * a[..., 1:2]) * 6, 0, 1) * np.clip((a[..., :1] - 0.08) * 8, 0, 1)
    tone = np.array([0.88, 1.05, 0.95]) * (1 - m) + np.array([1.05, 1.00, 0.88]) * m
    a = (lum + (a - lum) * (1.04 + 0.30 * red)) * (tone * (1 - red) + np.array([1.08, 0.92, 0.88]) * red)
    a = np.clip(a, 0, None)
    a = a + 0.24 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.002, 0.007, 0.004]), 0.42), 0.028, 9)


def gogo(a):
    """A bedroom nine floors up: chalk and mint by day, slate blue by night. Nothing in it is red, except the bricks."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.30 * np.clip(glow - 0.48, 0, 1) * np.array([1.06, 0.98, 0.86])
    a = np.clip(a, 0, None) ** 0.94
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.4, 0, 1)
    red = np.clip((a[..., :1] - 1.9 * a[..., 1:2]) * 6, 0, 1) * np.clip((a[..., :1] - 0.08) * 8, 0, 1)
    tone = np.array([0.86, 1.00, 1.12]) * (1 - m) + np.array([1.03, 1.00, 0.95]) * m
    a = (lum + (a - lum) * (0.84 + 0.46 * red)) * (tone * (1 - red) + np.array([1.08, 0.94, 0.90]) * red)
    a = np.clip(a, 0, None)
    a = a + 0.26 * (a - 0.38) * np.clip(1 - np.abs(a - 0.42) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.003, 0.006, 0.010]), 0.40), 0.028, 9)


def den(a):
    """A living room in 1987 after midnight: carpet orange and walnut under one lamp, television blue on the other side, and the shadows go plum."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.34 * np.clip(glow - 0.40, 0, 1) * np.array([1.05, 0.97, 0.92])
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.6, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:]) * 4, 0, 1)
    cool = np.array([0.95, 0.92, 1.12]) * (1 - m) + np.array([0.97, 1.00, 1.05]) * m
    a = (lum + (a - lum) * (1.10 + 0.06 * warm)) * (cool * (1 - warm) + np.array([1.06, 0.98, 0.87]) * warm)
    a = np.clip(a, 0, None)
    a = a + 0.10 * (a - 0.32) * np.clip(1 - np.abs(a - 0.36) * 1.9, 0, 1)
    return grain(vignette(a + np.array([0.009, 0.004, 0.012]), 0.42), 0.030, 9)


def fluoro(a):
    """A gas station at three in the morning: tube light that turns white to mint, wet black outside, neon red that bleeds into the rain."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.36 * np.clip(glow - 0.42, 0, 1) * np.array([0.92, 1.06, 0.96])
    lum = a.mean(2, keepdims=True)
    m = np.clip(lum * 1.5, 0, 1)
    warm = np.clip((a[..., :1] - np.maximum(a[..., 1:2], a[..., 2:])) * 4, 0, 1)
    cool = np.array([0.80, 1.02, 1.08]) * (1 - m) + np.array([0.94, 1.03, 0.97]) * m
    a = (lum + (a - lum) * (1.10 + 0.14 * warm)) * (cool * (1 - warm) + np.array([1.08, 0.95, 0.92]) * warm) + np.array([0.003, 0.008, 0.010])
    return grain(vignette(a, 0.42), 0.028, 9)


def shimmer(a, t, y0, y1, amp):
    """Air shaking over hot ground, strongest between the heights y0 and y1 (0 top, 1 bottom); amp in pixels."""
    h, w = a.shape[:2]
    y = np.arange(h) / h
    k = np.clip(1 - np.abs((y - (y0 + y1) / 2) / ((y1 - y0) / 2)), 0, 1) ** 0.7 * amp
    s = k * (np.sin(y * 210 + t * 7.1) + 0.7 * np.sin(y * 347 - t * 9.7 + 1) + 0.5 * np.sin(y * 95 + t * 4.3 + 2))
    x = np.arange(w)[None, :] + s[:, None]
    x0 = np.floor(x).astype(int)
    f = (x - x0)[..., None]
    r = np.arange(h)[:, None]
    return a[r, np.clip(x0, 0, w - 1)] * (1 - f) + a[r, np.clip(x0 + 1, 0, w - 1)] * f


def vhs(a):
    lum = (a * [0.3, 0.59, 0.11]).sum(2)
    lum = np.clip((lum - 0.02) * 1.15, 0, 1) ** 1.1
    g = np.stack([lum * 0.35, lum * 1.0, lum * 0.45], 2)
    g = grain(g, 0.07, 3)
    g[::4] *= 0.82                               # scanlines
    sh = np.roll(g, 3, axis=1)
    g[..., 0] = sh[..., 0]                       # slight colour fringing
    g = vignette(g, 0.75)
    img = Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.ellipse((70, 92, 110, 132), fill=(230, 40, 30))
    d.text((128, 112), "REC", font=F(54), fill=(235, 255, 235), anchor="lm")
    d.text((W - 70, 112), "03:12 AM", font=F(46), fill=(235, 255, 235), anchor="rm")
    d.text((70, H - 110), "NIGHT  \u25B6  SP", font=F(40), fill=(220, 250, 220), anchor="lm")
    for i in range(4):                           # viewfinder corners
        x0, y0 = (60 if i % 2 == 0 else W - 60), (200 if i < 2 else H - 200)
        sx, sy = (1 if i % 2 == 0 else -1), (1 if i < 2 else -1)
        d.line((x0, y0, x0 + 80 * sx, y0), fill=(235, 255, 235), width=5)
        d.line((x0, y0, x0, y0 + 80 * sy), fill=(235, 255, 235), width=5)
    return np.asarray(img).astype(np.float32) / 255


def ink(a):
    red = (a[..., 0] > 0.35) & (a[..., 0] > a[..., 1] * 2.2)
    lum = (a * [0.3, 0.59, 0.11]).sum(2)
    lum = np.clip((lum - 0.02) * 1.25, 0, 1) ** 1.2
    post = np.round(lum * 4) / 4                  # 5 flat ink tones
    img = Image.fromarray((lum * 255).astype(np.uint8))
    edges = np.asarray(img.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))).astype(np.float32) / 255
    out = np.clip(post - edges * 1.6, 0, 1)
    paper = np.array([0.93, 0.90, 0.84])
    o = out[..., None] * paper
    # hatching in the darks
    y, x = np.mgrid[0:H, 0:W]
    hatch = ((x + y) % 14 < 2) & (out < 0.3) & (out > 0.05)
    o[hatch] *= 0.35
    o[red] = [0.85, 0.06, 0.04]
    glow = Image.fromarray((red * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
    gl = np.asarray(glow).astype(np.float32)[..., None] / 255
    o = o * (1 - gl) + np.array([0.9, 0.05, 0.03]) * gl
    return grain(o, 0.02, 5)


def dusk(a):
    lum = a.mean(2, keepdims=True)
    a = a * 0.45 + lum * 0.55                    # drained colour
    a = a * 0.9 + 0.04                           # lifted blacks
    return grain(vignette(a, 0.4), 0.03, 7)


def choice(a):
    """The interactive beat: freeze, darken, two options and a 5 s countdown."""
    img = Image.fromarray((np.clip(a * 0.55, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.text((W / 2, 300), "SHE HASN'T SEEN YOU YET.", font=F(56), fill=(245, 240, 230, 255), anchor="mm")
    d.text((W / 2, 385), "WHAT DO YOU DO?", font=F(78), fill=(235, 60, 45, 255), anchor="mm")
    for i, (k, txt) in enumerate((("A", "RUN BACK THE WAY YOU CAME"), ("B", "BLOW OUT YOUR LIGHT. STAY STILL."))):
        y = 1260 + i * 190
        d.rounded_rectangle((90, y - 70, W - 90, y + 70), 30, fill=(10, 10, 12, 215), outline=(245, 240, 230, 255),
                            width=4)
        d.ellipse((120, y - 45, 210, y + 45), fill=(245, 240, 230, 255))
        d.text((165, y), k, font=F(56), fill=(15, 15, 15, 255), anchor="mm")
        d.text((240, y), txt, font=F(37), fill=(245, 240, 230, 255), anchor="lm")
    cx, cy, r = W / 2, 1700, 70                   # countdown ring at "3"
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(90, 90, 90, 255), width=10)
    d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * 3 / 5, fill=(235, 60, 45, 255), width=10)
    d.text((cx, cy), "3", font=F(70), fill=(245, 240, 230, 255), anchor="mm")
    return np.asarray(Image.alpha_composite(img, lay).convert("RGB")).astype(np.float32) / 255


def main(raw, out):
    raw, out = Path(raw), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    looks = {"cine": cine, "vhs": vhs, "ink": ink, "dusk": dusk}
    for k, f in looks.items():
        p = raw / f"raw_{k}.png"
        if p.exists():
            r = f(load(p))
            save(r, out / f"horror_{k}.jpg")
            if k == "cine":
                save(choice(r), out / "horror_cine_choice.jpg")
    print("ok")


if __name__ == "__main__":
    main(*sys.argv[1:3])


def plog(a):
    """EP61: a house in the snow at night. Blue from the snow and the television; the orange light of the plow in full colour."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.24 * np.clip(glow - 0.38, 0, 1) * np.array([0.98, 0.96, 1.00])
    a = np.clip(a, 0, None) ** 0.86
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    org = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.05) * 2.4 - 0.75, 0, 1) * np.clip(hi * 6 - 0.6, 0, 1)
    m = np.clip(lum * 1.30, 0, 1)
    tone = np.array([0.90, 0.99, 1.06]) * (1 - m) + np.array([0.99, 1.00, 1.01]) * m
    cool = (lum + (a - lum) * 0.70) * tone
    fire = (lum + (a - lum) * 1.16) * np.array([1.08, 0.97, 0.88])
    a = np.clip(cool * (1 - org) + fire * org, 0, None)
    a = a + 0.26 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.007, 0.011]), 0.36), 0.026, 9)


def boto(a):
    """EP60: a river night, black and green; flags, lamps and paper in full colour, whites a little cream."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.26 * np.clip(glow - 0.40, 0, 1) * np.array([1.10, 0.90, 0.66])
    a = np.clip(a, 0, None) ** 0.86
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    warm = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.04) * 1.9 - 0.20, 0, 1) * np.clip(hi * 7 - 0.4, 0, 1)
    m = np.clip(lum * 1.35, 0, 1)
    tone = np.array([0.86, 1.02, 1.02]) * (1 - m) + np.array([1.02, 1.00, 0.95]) * m
    cool = (lum + (a - lum) * 0.72) * tone
    fire = (lum + (a - lum) * 1.12) * np.array([1.04, 0.98, 0.92])
    a = np.clip(cool * (1 - warm) + fire * warm, 0, None)
    a = a + 0.28 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.008, 0.009]), 0.36), 0.025, 9)


def vico(a):
    """EP62: an old flat in Naples. Chalky blue and green; gold and the red shoe in full colour, whites a little cream."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.24 * np.clip(glow - 0.42, 0, 1) * np.array([1.04, 1.00, 0.90])
    a = np.clip(a, 0, None) ** 0.84
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    warm = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.04) * 2.2 - 0.95, 0, 1) * np.clip(hi * 7 - 0.5, 0, 1)
    m = np.clip(lum * 1.30, 0, 1)
    tone = np.array([0.90, 1.01, 1.03]) * (1 - m) + np.array([1.02, 1.00, 0.955]) * m
    cool = (lum + (a - lum) * 0.76) * tone
    fire = (lum + (a - lum) * 1.06) * np.array([1.05, 1.00, 0.90])
    a = np.clip(cool * (1 - warm) + fire * warm, 0, None)
    a = a + 0.28 * (a - 0.38) * np.clip(1 - np.abs(a - 0.42) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.007, 0.008]), 0.34), 0.026, 9)


def gott(a):
    """EP66: a gorge in the first snow. Cold slate and cream; ochre and red calm, and one green that keeps its full colour."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * np.clip(glow - 0.50, 0, 1) * np.array([0.98, 1.0, 1.04])
    a = np.clip(a, 0, None) ** 0.90
    lum = a.mean(2, keepdims=True)
    hi, lo = a.max(2, keepdims=True), a.min(2, keepdims=True)
    green = np.clip((a[..., 1:2] - np.maximum(a[..., :1], a[..., 2:3])) / np.maximum(hi, 0.04) * 3.2 - 0.35, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.04) * 1.8 - 0.75, 0, 1)
    m = np.clip(lum * 1.25, 0, 1)
    tone = np.array([0.90, 0.985, 1.07]) * (1 - m) + np.array([1.03, 1.0, 0.955]) * m
    calm = (lum + (a - lum) * (0.70 + 0.28 * warm)) * tone
    full = lum + (a - lum) * 1.22
    a = np.clip(calm * (1 - green) + full * green, 0, None)
    a = a + 0.36 * (a - 0.38) * np.clip(1 - np.abs(a - 0.42) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.006, 0.010]), 0.32), 0.026, 9)


def pampa(a):
    """EP64: a sheep farm on the plain. Dust and olive; sky blue (the youngest) and gold (evening, medal, eyes) keep their full colour."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.24 * np.clip(glow - 0.44, 0, 1) * np.array([1.06, 0.98, 0.86])
    a = np.clip(a, 0, None) ** 0.86
    lum = a.mean(2, keepdims=True)
    hi, lo = a.max(2, keepdims=True), a.min(2, keepdims=True)
    sat = (hi - lo) / np.maximum(hi, 0.04)
    gold = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.04) * 2.4 - 0.62, 0, 1) * np.clip(hi * 3 - 0.5, 0, 1)
    sky = np.clip((a[..., 2:3] - a[..., :1]) / np.maximum(hi, 0.04) * 2.6 - 1.15, 0, 1) * np.clip(hi * 4 - 1.0, 0, 1)
    k = np.clip(gold + sky, 0, 1) * np.clip(sat * 2 - 0.5, 0, 1)
    m = np.clip(lum * 1.30, 0, 1)
    tone = np.array([0.93, 0.99, 1.03]) * (1 - m) + np.array([1.045, 1.0, 0.93]) * m
    calm = (lum + (a - lum) * 0.80) * tone
    full = lum + (a - lum) * 1.10
    a = np.clip(calm * (1 - k) + full * k, 0, None)
    a = a + 0.30 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.007, 0.006, 0.006]), 0.34), 0.026, 9)


def dal(a):
    """EP63: a mountain pass under the moon. Silver and straw; red and blue belong to the two belts and stay in full colour."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.26 * np.clip(glow - 0.40, 0, 1) * np.array([0.96, 0.99, 1.04])
    a = np.clip(a, 0, None) ** 0.84
    lum = a.mean(2, keepdims=True)
    hi, lo = a.max(2, keepdims=True), a.min(2, keepdims=True)
    sat = (hi - lo) / np.maximum(hi, 0.04)
    red = np.clip((a[..., :1] - np.maximum(a[..., 1:2], a[..., 2:3])) / np.maximum(hi, 0.04) * 2.6 - 1.05, 0, 1)
    blue = np.clip((a[..., 2:3] - a[..., :1]) / np.maximum(hi, 0.04) * 2.6 - 1.30, 0, 1) * np.clip(hi * 5 - 0.9, 0, 1)
    k = np.clip(red + blue, 0, 1) * np.clip(sat * 2 - 0.5, 0, 1)
    m = np.clip(lum * 1.30, 0, 1)
    tone = np.array([0.90, 0.99, 1.05]) * (1 - m) + np.array([1.02, 1.00, 0.965]) * m
    calm = (lum + (a - lum) * 0.70) * tone
    full = lum + (a - lum) * 1.14
    a = np.clip(calm * (1 - k) + full * k, 0, None)
    a = a + 0.28 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.007, 0.011]), 0.34), 0.026, 9)


def boskop(a):
    """EP65: an autumn night in an old German town. Moss and slate; lamp gold and the red of the apples keep their full colour."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.28 * np.clip(glow - 0.40, 0, 1) * np.array([1.08, 0.98, 0.82])
    a = np.clip(a, 0, None) ** 0.84
    lum = a.mean(2, keepdims=True)
    hi, lo = a.max(2, keepdims=True), a.min(2, keepdims=True)
    sat = (hi - lo) / np.maximum(hi, 0.04)
    warm = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.04) * 2.2 - 0.62, 0, 1) * np.clip(hi * 3 - 0.4, 0, 1)
    k = warm * np.clip(sat * 2 - 0.4, 0, 1)
    m = np.clip(lum * 1.30, 0, 1)
    tone = np.array([0.88, 1.01, 1.03]) * (1 - m) + np.array([1.04, 1.0, 0.93]) * m
    calm = (lum + (a - lum) * 0.76) * tone
    full = lum + (a - lum) * 1.10
    a = np.clip(calm * (1 - k) + full * k, 0, None)
    a = a + 0.28 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.008, 0.009]), 0.34), 0.026, 9)


def bukid(a):
    """EP67: a village path after a hot day. Wet greens and blue-green dark; lamplight, my red slippers and his blue ones keep their full colour."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.34 * np.clip(glow - 0.36, 0, 1) * np.array([1.10, 0.90, 0.62])
    a = np.clip(a, 0, None) ** 0.84
    lum = a.mean(2, keepdims=True)
    hi, lo = a.max(2, keepdims=True), a.min(2, keepdims=True)
    sat = (hi - lo) / np.maximum(hi, 0.04)
    lamp = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.04) * 2.2 - 0.70, 0, 1) * np.clip(hi * 3 - 0.6, 0, 1)
    blue = np.clip((a[..., 2:3] - a[..., :1]) / np.maximum(hi, 0.04) * 2.6 - 1.35, 0, 1) * np.clip(hi * 4 - 1.1, 0, 1)
    k = np.clip(lamp + blue, 0, 1) * np.clip(sat * 2 - 0.5, 0, 1)
    m = np.clip(lum * 1.35, 0, 1)
    tone = np.array([0.84, 1.02, 1.06]) * (1 - m) + np.array([1.05, 1.0, 0.90]) * m
    calm = (lum + (a - lum) * 0.92) * tone
    full = lum + (a - lum) * 1.14
    a = np.clip(calm * (1 - k) + full * k, 0, None)
    a = a + 0.28 * (a - 0.34) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.003, 0.008, 0.010]), 0.36), 0.026, 9)


def marche(a):
    """EP68: the last cold day before spring. Bone-pale sky, teal and mustard a little faded, brown brick; red is the only colour that shouts."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.22 * np.clip(glow - 0.44, 0, 1) * np.array([1.06, 0.98, 0.86])
    a = np.clip(a, 0, None) ** 0.86
    lum = a.mean(2, keepdims=True)
    hi, lo = a.max(2, keepdims=True), a.min(2, keepdims=True)
    red = np.clip((a[..., :1] - np.maximum(a[..., 1:2] * 1.25, a[..., 2:3])) / np.maximum(hi, 0.04) * 3.0 - 0.95, 0, 1)
    m = np.clip(lum * 1.30, 0, 1)
    tone = np.array([0.90, 0.99, 1.06]) * (1 - m) + np.array([1.045, 1.0, 0.925]) * m
    calm = (lum + (a - lum) * 0.84) * tone
    full = lum + (a - lum) * 1.12
    a = np.clip(calm * (1 - red) + full * red, 0, None)
    a = a + 0.32 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.007, 0.011]), 0.34), 0.026, 9)


def witte(a):
    """EP69: fog on the heath at night. Slate and grey-green, soft whites that never burn, and one warm lamp, which is the only colour that glows."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.30 * np.clip(glow - 0.34, 0, 1) * np.array([1.06, 0.98, 0.86])
    a = np.clip(a, 0, None) ** 0.88
    lum = a.mean(2, keepdims=True)
    hi, lo = a.max(2, keepdims=True), a.min(2, keepdims=True)
    warm = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.04) * 2.4 - 0.45, 0, 1)
    m = np.clip(lum * 1.35, 0, 1)
    tone = np.array([0.88, 1.01, 1.05]) * (1 - m) + np.array([0.99, 1.01, 1.0]) * m
    calm = (lum + (a - lum) * 0.80) * tone
    full = (lum + (a - lum) * 1.08) * np.array([1.03, 1.0, 0.94])
    a = np.clip(calm * (1 - warm) + full * warm, 0, None)
    a = a + 0.30 * (a - 0.32) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.003, 0.007, 0.010]), 0.36), 0.026, 9)


def banya(a):
    """EP70: a bathhouse in the snow. Ink blue shadows, milk-white linen and snow that keep their folds, lamplight like honey, and one red thread nothing may dull."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.24 * np.clip(glow - 0.38, 0, 1) * np.array([1.10, 0.96, 0.80])
    a = np.clip(a, 0, None) ** 0.90
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    red = np.clip((a[..., :1] - np.maximum(a[..., 1:2], a[..., 2:3])) / np.maximum(hi, 0.05) * 3.2 - 1.45, 0, 1)
    warm = np.clip((a[..., :1] - a[..., 2:3]) / np.maximum(hi, 0.04) * 2.2 - 0.40, 0, 1)
    m = np.clip(lum * 1.35, 0, 1)
    tone = np.array([0.86, 0.97, 1.13]) * (1 - m) + np.array([0.99, 1.00, 1.02]) * m
    calm = (lum + (a - lum) * 0.88) * tone
    full = (lum + (a - lum) * 1.10) * np.array([1.05, 0.99, 0.90])
    a = calm * (1 - warm) + full * warm
    a = a * (1 - red) + (lum + (a - lum) * 1.35) * np.array([1.12, 0.92, 0.92]) * red
    a = np.clip(a, 0, None)
    a = a + 0.34 * (a - 0.32) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.002, 0.005, 0.012]), 0.38), 0.024, 9)


def wadi(a):
    """EP71: noon in a town of mud. Sun like honey on the walls, shade that leans to teal, whitewash that keeps its brush marks, turquoise doors louder than anything else."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.16 * np.clip(glow - 0.55, 0, 1) * np.array([1.10, 0.98, 0.80])
    a = np.clip(a, 0, None) ** 0.94
    lum = a.mean(2, keepdims=True)
    hi = a.max(2, keepdims=True)
    teal = np.clip((np.minimum(a[..., 1:2], a[..., 2:3]) - a[..., :1]) / np.maximum(hi, 0.05) * 2.6 - 0.75, 0, 1) * np.clip(1.5 - np.abs(a[..., 1:2] - a[..., 2:3]) / np.maximum(hi, 0.05) * 5, 0, 1)
    m = np.clip((lum - 0.06) * 2.1, 0, 1)
    tone = np.array([0.80, 0.98, 1.12]) * (1 - m) + np.array([1.05, 1.00, 0.91]) * m
    full = (lum + (a - lum) * 0.94) * tone
    a = full * (1 - teal) + (lum + (a - lum) * 1.30) * np.array([0.86, 1.05, 1.06]) * teal
    a = np.clip(a, 0, None)
    a = a - 0.10 * np.clip(a - 0.72, 0, 1)                      # the white walls stay readable
    a = a + 0.38 * (a - 0.34) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.008, 0.012]), 0.34), 0.026, 9)


def junedoor(a):
    """EP72: the last hour of school. Honey light through a door and long blue shade on the boards; when it rains the honey is gone and only two lamps are warm."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * np.clip(glow - 0.50, 0, 1) * np.array([1.12, 0.96, 0.72])
    a = np.clip(a, 0, None) ** 0.92
    lum = a.mean(2, keepdims=True)
    m = np.clip((lum - 0.08) * 2.0, 0, 1)
    tone = np.array([0.82, 0.96, 1.16]) * (1 - m) + np.array([1.06, 1.00, 0.88]) * m
    a = np.clip((lum + (a - lum) * 1.02) * tone, 0, None)
    a = a - 0.12 * np.clip(a - 0.74, 0, 1)
    a = a + 0.34 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.007, 0.014]), 0.36), 0.026, 9)


def gazer(a):
    """EP73: a flat coast by a full moon. Silver and blue-green everywhere; the only warm things are a yellow taxi and whatever he might look at."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.26 * np.clip(glow - 0.42, 0, 1) * np.array([0.94, 1.00, 1.08])
    a = np.clip(a, 0, None) ** 0.88
    lum = a.mean(2, keepdims=True)
    hi = np.maximum(a.max(2, keepdims=True), 0.04)
    warm = np.clip((np.minimum(a[..., :1], a[..., 1:2] * 1.25) - a[..., 2:3]) / hi * 1.8 - 0.35, 0, 1)
    m = np.clip((lum - 0.06) * 2.0, 0, 1)
    cool = (lum + (a - lum) * 0.92) * (np.array([0.80, 0.99, 1.10]) * (1 - m) + np.array([0.95, 1.02, 1.04]) * m)
    gold = (lum + (a - lum) * 1.12) * np.array([1.07, 0.99, 0.88])
    a = np.clip(cool * (1 - warm) + gold * warm, 0, None)
    a = a - 0.10 * np.clip(a - 0.76, 0, 1)
    a = a + 0.36 * (a - 0.33) * np.clip(1 - np.abs(a - 0.37) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.003, 0.008, 0.015]), 0.34), 0.026, 9)


def squall(a):
    """EP74: the evening before a storm. Apricot and violet, sea green, painted wood; every colour a little too good. Whatever is grey stays plain grey."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * np.clip(glow - 0.50, 0, 1) * np.array([1.08, 0.96, 0.86])
    a = np.clip(a, 0, None) ** 0.94
    lum = a.mean(2, keepdims=True)
    hi = np.maximum(a.max(2, keepdims=True), 0.04)
    sat = (hi - a.min(2, keepdims=True)) / hi
    k = 1.0 + 0.30 * np.clip((sat - 0.12) / 0.25, 0, 1)         # colours up, greys untouched
    a = lum + (a - lum) * k
    m = np.clip((lum - 0.05) * 1.8, 0, 1)
    a = a * (np.array([0.94, 0.99, 1.08]) * (1 - m) + np.array([1.03, 1.00, 0.97]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.12 * np.clip(a - 0.78, 0, 1)
    a = a + 0.34 * (a - 0.36) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.006, 0.012]), 0.30), 0.024, 9)


def thinair(a):
    """EP75: a farm road in the rain. Deep green-blue evening, lamps the colour of persimmons; yellow and red stay loud."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.28 * np.clip(glow - 0.36, 0, 1) * np.array([1.05, 1.00, 0.94])
    a = np.clip(a, 0, None) ** 0.90
    lum = a.mean(2, keepdims=True)
    hi = np.maximum(a.max(2, keepdims=True), 0.04)
    warm = np.clip((a[..., :1] - a[..., 2:3]) / hi * 2.0 - 0.30, 0, 1)
    m = np.clip((lum - 0.05) * 1.9, 0, 1)
    cool = (lum + (a - lum) * 1.02) * (np.array([0.80, 1.00, 1.04]) * (1 - m) + np.array([0.94, 1.02, 1.02]) * m)
    gold = (lum + (a - lum) * 1.14) * np.array([1.06, 0.98, 0.90])
    a = np.clip(cool * (1 - warm) + gold * warm, 0, None)
    a = a - 0.12 * np.clip(a - 0.78, 0, 1)
    a = a + 0.38 * (a - 0.34) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.003, 0.008, 0.011]), 0.32), 0.025, 9)


def dusk12(a):
    """EP76: a fire lookout's evening. Tangerine sky, violet fog, black figures; the greens and browns of the room stay warm and dim."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * np.clip(glow - 0.50, 0, 1) * np.array([1.10, 0.90, 0.66])
    a = np.clip(a, 0, None) ** 0.93
    lum = a.mean(2, keepdims=True)
    hi = np.maximum(a.max(2, keepdims=True), 0.04)
    warm = np.clip((a[..., :1] - a[..., 2:3]) / hi * 1.8 - 0.20, 0, 1)
    m = np.clip((lum - 0.05) * 1.8, 0, 1)
    cool = (lum + (a - lum) * 1.08) * (np.array([0.90, 0.92, 1.12]) * (1 - m) + np.array([0.98, 0.96, 1.05]) * m)
    gold = (lum + (a - lum) * 1.16) * np.array([1.07, 0.96, 0.86])
    a = np.clip(cool * (1 - warm) + gold * warm, 0, None)
    a = a - 0.14 * np.clip(a - 0.76, 0, 1)
    a = a + 0.42 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.006, 0.003, 0.010]), 0.32), 0.025, 9)


def telha(a):
    """EP78: two colours. The kitchen is egg-yolk yellow, the roof is moon blue. The lamp blooms a little, brown stays warm, a dark gap stays dark."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * np.clip(glow - 0.42, 0, 1) * np.array([1.08, 0.94, 0.72])
    a = np.clip(a, 0, None) ** 0.90
    lum = a.mean(2, keepdims=True)
    hi = np.maximum(a.max(2, keepdims=True), 0.04)
    warm = np.clip((a[..., :1] - a[..., 2:3]) / hi * 1.8 - 0.20, 0, 1)
    m = np.clip((lum - 0.05) * 1.8, 0, 1)
    cool = (lum + (a - lum) * 1.08) * (np.array([0.86, 0.99, 1.13]) * (1 - m) + np.array([0.96, 1.0, 1.05]) * m)
    gold = (lum + (a - lum) * 1.06) * np.array([1.05, 0.985, 0.86])
    a = np.clip(cool * (1 - warm) + gold * warm, 0, None)
    a = a - 0.18 * np.clip(a - 0.74, 0, 1)
    a = a + 0.38 * (a - 0.34) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.006, 0.011]), 0.32), 0.025, 9)


def sluagh(a):
    """EP77: a dusk of pearl and slate. The grass gives its green away, lamps and the sun stay gold, a blue and a red curtain keep their colour, birds are black."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.17 * np.clip(glow - 0.46, 0, 1) * np.array([1.06, 0.95, 0.80])
    a = np.clip(a, 0, None) ** 0.90
    lum = a.mean(2, keepdims=True)
    hi = np.maximum(a.max(2, keepdims=True), 0.04)
    warm = np.clip((a[..., :1] - a[..., 2:3]) / hi * 1.7 - 0.22, 0, 1)
    green = np.clip((a[..., 1:2] - np.maximum(a[..., :1] * 1.00, a[..., 2:3])) / hi * 6.0, 0, 1)
    m = np.clip((lum - 0.05) * 1.8, 0, 1)
    sat = 1.04 - 0.50 * green
    cool = (lum + (a - lum) * sat) * (np.array([0.90, 0.98, 1.10]) * (1 - m) + np.array([0.985, 0.995, 1.02]) * m)
    gold = (lum + (a - lum) * 1.12 * (1 - 0.35 * green)) * np.array([1.05, 0.975, 0.89])
    a = np.clip(cool * (1 - warm) + gold * warm, 0, None)
    a = a - 0.16 * np.clip(a - 0.74, 0, 1)
    a = a + 0.40 * (a - 0.34) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.006, 0.010]), 0.32), 0.026, 9)


def encanta(a):
    """EP79: a midsummer night in blue-green and pale stone. Gold stays gold, a fire far away stays orange, and the pink and blue of a child's shoes are the only loud colours up here."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.22 * np.clip(glow - 0.40, 0, 1) * np.array([1.06, 0.95, 0.80])
    a = np.clip(a, 0, None) ** 0.91
    lum = a.mean(2, keepdims=True)
    hi = np.maximum(a.max(2, keepdims=True), 0.04)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:3]
    warm = np.clip((r - b) / hi * 1.7 - 0.22, 0, 1)
    loud = np.clip((np.maximum(r, b) - g) / hi * 2.2 - 0.55, 0, 1) * (1 - warm)               # pink, violet, strong blue
    m = np.clip((lum - 0.05) * 1.8, 0, 1)
    cool = (lum + (a - lum) * 0.90) * (np.array([0.80, 1.00, 1.08]) * (1 - m) + np.array([0.955, 1.005, 1.015]) * m)
    gold = (lum + (a - lum) * 1.14) * np.array([1.05, 0.975, 0.84])
    pop = (lum + (a - lum) * 1.25) * np.array([1.04, 0.96, 1.04])
    q = cool * (1 - warm) + gold * warm
    a = np.clip(q * (1 - loud) + pop * loud, 0, None)
    a = a - 0.18 * np.clip(a - 0.74, 0, 1)
    a = a + 0.40 * (a - 0.34) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.003, 0.007, 0.010]), 0.32), 0.025, 9)


def vitrine(a):
    """EP80: a rainy street that has gone a little milky, like glass someone breathed on. Turquoise paint and orange wool keep their colour; skin and plastic stay two different things."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.16 * np.clip(glow - 0.36, 0, 1) * np.array([0.98, 1.00, 1.00])
    a = np.clip(a, 0, None) ** 0.94
    lum = a.mean(2, keepdims=True)
    hi = np.maximum(a.max(2, keepdims=True), 0.04)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:3]
    warm = np.clip((r - b) / hi * 1.6 - 0.30, 0, 1)
    turq = np.clip((np.minimum(g, b) - r) / hi * 2.0 - 0.30, 0, 1)
    m = np.clip((lum - 0.05) * 1.7, 0, 1)
    pale = (lum + (a - lum) * 0.84) * (np.array([0.84, 1.00, 1.08]) * (1 - m) + np.array([1.005, 1.005, 0.985]) * m)
    wool = (lum + (a - lum) * 1.12) * np.array([1.045, 0.985, 0.90])
    paint = (lum + (a - lum) * 1.10) * np.array([0.94, 1.01, 1.02])
    q = pale * (1 - warm) + wool * warm
    a = np.clip(q * (1 - turq) + paint * turq, 0, None)
    a = a - 0.16 * np.clip(a - 0.76, 0, 1)
    a = a + 0.46 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.002, 0.005, 0.007]), 0.30), 0.024, 9)


def carreta(a):
    """EP81: a painted wheel. Reds and yellows as thick as oil paint, a petrol-blue night that the lamps eat holes into."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * np.clip(glow - 0.32, 0, 1) * np.array([1.06, 0.94, 0.72])
    a = np.clip(a, 0, None) ** 0.92
    lum = a.mean(2, keepdims=True)
    hi = np.maximum(a.max(2, keepdims=True), 0.04)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:3]
    warm = np.clip((r - b) / hi * 1.7 - 0.24, 0, 1)
    m = np.clip((lum - 0.04) * 1.8, 0, 1)
    dusk = (lum + (a - lum) * 0.94) * (np.array([0.72, 1.00, 1.12]) * (1 - m) + np.array([0.985, 1.005, 0.985]) * m)
    paint = (lum + (a - lum) * 1.16) * np.array([1.055, 0.975, 0.86])
    a = np.clip(dusk * (1 - warm) + paint * warm, 0, None)
    a = a - 0.18 * np.clip(a - 0.74, 0, 1)
    a = a + 0.46 * (a - 0.34) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.001, 0.005, 0.008]), 0.32), 0.024, 9)


def mlyn(a):
    """EP82: pond light. Shadows like green bottle glass, chalk and porcelain a little creamy, ribbons and painted cups as bright as sweets."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.17 * np.clip(glow - 0.30, 0, 1) * np.array([1.04, 0.98, 0.80])
    a = np.clip(a, 0, None) ** 0.90
    lum = a.mean(2, keepdims=True)
    hi, lo = np.maximum(a.max(2, keepdims=True), 0.04), a.min(2, keepdims=True)
    bright = np.clip((hi - lo) / hi * 1.9 - 0.62, 0, 1)
    m = np.clip((lum - 0.04) * 1.7, 0, 1)
    water = (lum + (a - lum) * 0.86) * (np.array([0.80, 1.02, 0.99]) * (1 - m) + np.array([1.015, 1.010, 0.945]) * m)
    paint = (lum + (a - lum) * 1.14) * np.array([1.030, 0.990, 0.930])
    a = np.clip(water * (1 - bright) + paint * bright, 0, None)
    a = a - 0.17 * np.clip(a - 0.75, 0, 1)
    a = a + 0.44 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.001, 0.007, 0.006]), 0.31), 0.024, 9)


def salar(a):
    """EP83: a salt desert at night. Shadows violet and ink, salt like cold milk, and one colour that is allowed to burn: gold."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-5, 6)) / 11
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.30 * np.clip(glow - 0.22, 0, 1) * np.array([1.16, 0.86, 0.50])
    a = np.clip(a, 0, None) ** 0.93
    lum = a.mean(2, keepdims=True)
    hi = np.maximum(a.max(2, keepdims=True), 0.04)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:3]
    gold = np.clip((r - b) / hi * 1.9 - 0.42, 0, 1) * np.clip((lum - 0.02) * 6, 0, 1)
    m = np.clip((lum - 0.03) * 2.0, 0, 1)
    salt = (lum + (a - lum) * 0.84) * (np.array([0.92, 0.88, 1.16]) * (1 - m) + np.array([0.985, 1.00, 1.045]) * m)
    fire = (lum + (a - lum) * 1.12) * np.array([1.07, 0.985, 0.84])
    a = np.clip(salt * (1 - gold) + fire * gold, 0, None)
    a = a - 0.17 * np.clip(a - 0.76, 0, 1)
    a = a + 0.48 * (a - 0.33) * np.clip(1 - np.abs(a - 0.35) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.006, 0.002, 0.012]), 0.32), 0.024, 9)


def varun(a):
    """EP85: a painted miniature. Ochre and rose paper light, soft ink in the shadows; the turquoise of the thing that listens keeps its full colour."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-5, 6)) / 11
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.10 * np.clip(glow - 0.52, 0, 1) * np.array([1.10, 0.92, 0.66])
    a = np.clip(a, 0, None) ** 0.92
    lum = a.mean(2, keepdims=True)
    hi = np.maximum(a.max(2, keepdims=True), 0.05)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:3]
    tq = np.clip((np.minimum(g, b) - r) / hi * 2.6 - 0.25, 0, 1)
    m = np.clip((lum - 0.05) * 1.7, 0, 1)
    paper = (lum + (a - lum) * 1.10) * (np.array([0.96, 0.95, 1.12]) * (1 - m) + np.array([0.985, 0.995, 1.045]) * m)
    jewel = (lum + (a - lum) * 1.38) * np.array([0.94, 1.03, 1.05])
    a = np.clip(paper * (1 - tq) + jewel * tq, 0, None)
    a = a - 0.24 * np.clip(a - 0.74, 0, 1)
    a = a + 0.36 * (a - 0.38) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.003, 0.008]), 0.24), 0.020, 9)


def munro(a):
    """EP84: sunrise above the clouds. Slate blue shadows, peach light, moss; the red of one hat and the gold of the sun keep their full colour."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-5, 6)) / 11
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.13 * np.clip(glow - 0.50, 0, 1) * np.array([1.16, 0.88, 0.58])
    a = np.clip(a, 0, None) ** 0.92
    lum = a.mean(2, keepdims=True)
    hi = np.maximum(a.max(2, keepdims=True), 0.04)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:3]
    red = np.clip((r - np.maximum(g, b)) / hi * 2.2 - 0.80, 0, 1)
    m = np.clip((lum - 0.05) * 1.7, 0, 1)
    air = (lum + (a - lum) * 1.16) * (np.array([0.88, 0.97, 1.13]) * (1 - m) + np.array([1.030, 0.990, 0.950]) * m)
    hat = (lum + (a - lum) * 1.16) * np.array([1.06, 0.96, 0.95])
    a = np.clip(air * (1 - red) + hat * red, 0, None)
    a = a - 0.24 * np.clip(a - 0.72, 0, 1)
    a = a + 0.42 * (a - 0.38) * np.clip(1 - np.abs(a - 0.40) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.003, 0.005, 0.010]), 0.28), 0.022, 9)


def bazyl(a):
    """EP86: a cellar by lamplight. Umber and slate, bread coloured light, snow; the sulphur yellow of the eyes keeps its full colour."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-5, 6)) / 11
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.14 * np.clip(glow - 0.42, 0, 1) * np.array([1.14, 0.88, 0.58])
    a = np.clip(a, 0, None) ** 0.90
    lum = a.mean(2, keepdims=True)
    hi = np.maximum(a.max(2, keepdims=True), 0.05)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:3]
    y = np.clip((np.minimum(r, g) - b) / hi * 2.4 - 1.05, 0, 1) * np.clip((hi - 0.45) * 3.0, 0, 1)
    m = np.clip((lum - 0.05) * 1.7, 0, 1)
    room = (lum + (a - lum) * 1.06) * (np.array([0.90, 0.99, 1.13]) * (1 - m) + np.array([1.030, 0.992, 0.945]) * m)
    eyes = (lum + (a - lum) * 1.42) * np.array([1.00, 1.04, 0.80])
    a = np.clip(room * (1 - y) + eyes * y, 0, None)
    a = a - 0.24 * np.clip(a - 0.74, 0, 1)
    a = a + 0.38 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.005, 0.009]), 0.30), 0.022, 9)


def huldra(a):
    """EP91: an old school photograph from the edge of a forest. Moss in the shadows, cream in the light, everything a little pale except the green, a soft bloom at the windows, fine grain."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-6, 7)) / 13
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - 0.24 * np.clip(glow, 0, 1) * np.array([1.00, 1.02, 0.92]))
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    gr = np.clip((a[..., 1:2] - np.maximum(a[..., 0:1], a[..., 2:3])) * 5.0, 0, 1)      # only the green keeps its strength
    a = lum + (a - lum) * (0.86 + 0.30 * gr)
    m = np.clip((lum - 0.07) * 1.8, 0, 1)
    a = a * (np.array([0.86, 1.05, 0.98]) * (1 - m) + np.array([1.022, 1.004, 0.940]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.28 * np.clip(a - 0.75, 0, 1)
    a = a + 0.38 * (a - 0.34) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.007, 0.012, 0.006]), 0.34), 0.020, 9)


def aspen(a):
    """EP94: a holiday slide from 1974. Honey and rust where the lamp is, teal in the shadows, blue snow, blacks a little milky, soft light round everything that shines; yellow stays loud."""
    hot = np.clip(a - 0.56, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.34 * glow * np.array([1.08, 0.82, 0.55])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    yel = np.clip(np.minimum(a[..., 0:1], 1.35 * a[..., 1:2]) - 1.15 * a[..., 2:3] - 0.10, 0, 1)
    a = lum + (a - lum) * (0.80 + 0.55 * np.clip(yel * 2.2, 0, 1))
    m = np.clip((lum - 0.10) * 1.6, 0, 1)
    a = a * (np.array([0.86, 1.02, 1.12]) * (1 - m) + np.array([1.04, 1.00, 0.90]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.26 * np.clip(a - 0.78, 0, 1)
    a = a + 0.24 * (a - 0.34) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a * 0.975 + np.array([0.020, 0.022, 0.026]), 0.24), 0.024, 9)


def rime(a):
    """EP96: the morning after the snow. Pink and pearl where the sun lies, clean blue in every hollow, and one thing in town that is red."""
    hot = np.clip(a - 0.70, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-6, 7)) / 13
    glow = np.asarray(Image.fromarray((np.clip(small * 2.0, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * glow * np.array([1.10, 0.88, 0.80])
    a = np.clip(a, 0, None) ** 0.86
    lum = a.mean(2, keepdims=True)
    red = np.clip(a[..., 0:1] - 1.35 * a[..., 1:2], 0, 1)
    a = lum + (a - lum) * (1.06 + 0.55 * np.clip(red * 3.0, 0, 1))
    m = np.clip((lum - 0.12) * 1.5, 0, 1)
    a = a * (np.array([0.86, 0.98, 1.16]) * (1 - m) + np.array([1.03, 0.995, 0.985]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.26 * np.clip(a - 0.80, 0, 1)
    a = a + 0.30 * (a - 0.42) * np.clip(1 - np.abs(a - 0.44) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.006, 0.012]), 0.24), 0.020, 9)


def ginkgo(a):
    """EP99: a street of ginkgo trees in November. Indigo like dyed cloth in the shadows, the leaves pure gold; a little of the grain of a wood block in the dark."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-5, 6)) / 11
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.24 * np.clip(glow - 0.34, 0, 1) * np.array([1.10, 0.90, 0.56])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    m = np.clip((lum - 0.07) * 1.9, 0, 1)
    gold = np.clip((np.minimum(a[..., :1], 1.25 * a[..., 1:2]) - a[..., 2:3]) * 2.6, 0, 1)         # leaves, lamps
    a = lum + (a - lum) * (1.12 + 0.14 * gold)
    a = a * (np.array([0.80, 0.98, 1.24]) * (1 - m) + np.array([1.030, 1.000, 0.930]) * m)
    a = a * (1 + gold * m * np.array([0.03, 0.065, -0.05]))                                         # yellow, not brown
    a = np.clip(a, 0, None)
    a = a - 0.26 * np.clip(a - 0.76, 0, 1)
    a = a + 0.34 * (a - 0.33) * np.clip(1 - np.abs(a - 0.35) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.008, 0.016]), 0.26), 0.020, 9)


def delft(a):
    """EP100: forty plates. Everything of ours is butter, straw and rust; only what belongs to the hill is a clean cobalt on white."""
    hot = np.clip(a - 0.64, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-6, 7)) / 13
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.24 * glow * np.array([1.05, 0.92, 0.68])
    a = np.clip(a, 0, None) ** 0.79
    lum = a.mean(2, keepdims=True)
    blu = np.clip(a[..., 2:3] - 1.16 * a[..., 0:1], 0, 1)
    wrm = np.clip(a[..., 0:1] - 1.25 * a[..., 2:3], 0, 1)
    a = lum + (a - lum) * (0.88 + 0.55 * np.clip(1.7 * blu, 0, 1) + 0.12 * np.clip(2.0 * wrm, 0, 1))
    m = np.clip((lum - 0.08) * 1.6, 0, 1)
    a = a * (np.array([0.93, 0.97, 1.16]) * (1 - m) + np.array([1.028, 1.004, 0.945]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.32 * np.clip(a - 0.76, 0, 1)
    a = a + 0.24 * (a - 0.34) * np.clip(1 - np.abs(a - 0.37) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.013, 0.013, 0.020]), 0.22), 0.020, 9)


def mezzotint(a):
    """EP103: a hall with green wallpaper, seen the way an old print sees it: deep blacks, silver lights, rose lamps. The pencil's yellow is the only thing that shouts."""
    hot = np.clip(a - 0.58, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-6, 7)) / 13
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.16 * glow * np.array([1.05, 0.95, 0.88])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    yel = np.clip(np.minimum(a[..., 0:1], a[..., 1:2] * 1.25) - 1.9 * a[..., 2:3], 0, 1)
    a = lum + (a - lum) * (0.90 + 0.55 * np.clip(2.4 * yel, 0, 1))
    m = np.clip((lum - 0.07) * 1.7, 0, 1)
    a = a * (np.array([0.95, 1.00, 1.09]) * (1 - m) + np.array([1.020, 1.000, 0.965]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.32 * np.clip(a - 0.74, 0, 1)
    a = a + 0.30 * (a - 0.34) * np.clip(1 - np.abs(a - 0.37) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.010, 0.012, 0.016]), 0.26), 0.021, 9)


def clover(a):
    """EP105: the field with one gate. A violet dusk over cold green, honey in the window; red stays the loudest thing in every picture."""
    hot = np.clip(a - 0.58, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.24 * glow * np.array([1.15, 0.86, 0.56])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    red = np.clip((r - 1.9 * np.maximum(g, b)) * 5, 0, 1)
    green = np.clip((g - 1.04 * np.maximum(r, b)) * 7, 0, 1)
    a = lum + (a - lum) * (1.04 + 0.26 * red + 0.10 * green)
    m = np.clip((lum - 0.05) * 1.9, 0, 1)
    a = a * (np.array([1.00, 0.93, 1.16]) * (1 - m) + np.array([1.045, 1.000, 0.945]) * m)
    a = a * (1 - 0.10 * green * np.array([1.0, 0.0, 0.2]))
    a = np.clip(a, 0, None)
    a = a - 0.34 * np.clip(a - 0.74, 0, 1)
    a = a + 0.28 * (a - 0.33) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.012, 0.010, 0.020]), 0.24), 0.021, 9)


def jodel(a):
    """EP119: myecho. High mountains on a clear cold day, grey rock, bleached wood, and lilac for nothing but the echo."""
    hot = np.clip(a - 0.72, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.10 * glow * np.array([1.02, 0.99, 0.96])
    a = np.clip(a, 0, None) ** 0.94
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    lil = np.clip((np.minimum(r, b) - 1.12 * g - 0.015) * 7, 0, 1)
    a = lum + (a - lum) * (0.98 + 0.34 * lil)
    m = np.clip((lum - 0.06) * 1.6, 0, 1)
    tone = np.array([0.955, 0.998, 1.045]) * (1 - m) + np.array([1.028, 1.000, 0.965]) * m
    a = a * (tone * (1 - lil) + np.array([1.05, 0.90, 1.12]) * lil)
    a = np.clip(a, 0, None)
    a = a - 0.36 * np.clip(a - 0.76, 0, 1)
    a = a + 0.30 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.012, 0.014, 0.018]), 0.24), 0.018, 9)


def pomade(a):
    """EP118: curlers. A hairdresser's shop in powder pink and chrome, a bright Saturday, and yellow for nothing but what lives in her curlers."""
    hot = np.clip(a - 0.66, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.22 * glow * np.array([1.05, 0.98, 0.90])
    a = np.clip(a, 0, None) ** 0.82
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    red = np.clip((np.minimum(r, g) - 1.75 * b - 0.02) * 6, 0, 1)
    a = lum + (a - lum) * (0.90 + 0.32 * red)
    m = np.clip((lum - 0.06) * 1.6, 0, 1)
    tone = np.array([0.965, 1.000, 1.030]) * (1 - m) + np.array([1.022, 0.998, 0.980]) * m
    a = a * (tone * (1 - red) + np.array([1.08, 1.04, 0.78]) * red)
    a = np.clip(a, 0, None)
    a = a - 0.36 * np.clip(a - 0.76, 0, 1)
    a = a + 0.24 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.014, 0.013, 0.015]), 0.22), 0.018, 9)


def serrure(a):
    """EP117: keyhole. A town in a wooden box, lamplight and walnut, and emerald for nothing but the one who looks in."""
    hot = np.clip(a - 0.66, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.18 * glow * np.array([1.06, 0.98, 0.82])
    a = np.clip(a, 0, None) ** 0.84
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    red = np.clip((g - 1.35 * np.maximum(r, b) - 0.015) * 7, 0, 1)
    a = lum + (a - lum) * (0.92 + 0.30 * red)
    m = np.clip((lum - 0.06) * 1.6, 0, 1)
    tone = np.array([0.965, 0.985, 1.045]) * (1 - m) + np.array([1.030, 1.005, 0.945]) * m
    a = a * (tone * (1 - red) + np.array([0.86, 1.12, 0.96]) * red)
    a = np.clip(a, 0, None)
    a = a - 0.36 * np.clip(a - 0.76, 0, 1)
    a = a + 0.26 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.012, 0.012, 0.017]), 0.24), 0.020, 9)


def epicea(a):
    """EP116: crumbs. Spruce, moss and cardboard, a garden in the sun, and scarlet for nothing but the rings."""
    hot = np.clip(a - 0.66, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.18 * glow * np.array([1.04, 1.00, 0.88])
    a = np.clip(a, 0, None) ** 0.84
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    red = np.clip((r - 1.9 * np.maximum(g, b) - 0.02) * 6, 0, 1)
    a = lum + (a - lum) * (0.86 + 0.34 * red)
    m = np.clip((lum - 0.06) * 1.6, 0, 1)
    tone = np.array([0.955, 1.010, 1.000]) * (1 - m) + np.array([1.025, 1.010, 0.940]) * m
    a = a * (tone * (1 - red) + np.array([1.14, 0.94, 0.90]) * red)
    a = np.clip(a, 0, None)
    a = a - 0.36 * np.clip(a - 0.76, 0, 1)
    a = a + 0.26 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.012, 0.016, 0.014]), 0.24), 0.020, 9)


def penny(a):
    """EP115: three wishes. Warm wood, wallpaper and dust, and cobalt for the rain and for all the water that comes from it."""
    hot = np.clip(a - 0.62, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * glow * np.array([1.06, 0.99, 0.88])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    blue = np.clip((b - 1.30 * np.maximum(r, 0.92 * g)) * 7, 0, 1)
    a = lum + (a - lum) * (0.84 + 0.26 * blue)
    m = np.clip((lum - 0.06) * 1.6, 0, 1)
    tone = np.array([1.045, 0.985, 0.965]) * (1 - m) + np.array([1.045, 1.000, 0.925]) * m
    a = a * (tone * (1 - blue) + np.array([0.90, 0.98, 1.16]) * blue)
    a = np.clip(a, 0, None)
    a = a - 0.36 * np.clip(a - 0.74, 0, 1)
    a = a + 0.26 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.018, 0.012, 0.010]), 0.24), 0.020, 9)


def gosling(a):
    """EP114: one feather. Mist, sage, slate and lilac flannel on a grey March road, and gold for the goose alone."""
    hot = np.clip(a - 0.62, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.24 * glow * np.array([1.08, 0.98, 0.80])
    a = np.clip(a, 0, None) ** 0.86
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    gold = np.clip((g - 1.55 * b) * 7, 0, 1) * np.clip((r - 1.04 * g) * 10, 0, 1)
    a = lum + (a - lum) * (0.84 + 0.30 * gold)
    m = np.clip((lum - 0.06) * 1.6, 0, 1)
    tone = np.array([0.955, 0.990, 1.075]) * (1 - m) + np.array([1.000, 1.004, 1.000]) * m
    a = a * (tone * (1 - gold) + np.array([1.30, 1.19, 0.92]) * gold)
    a = np.clip(a, 0, None)
    a = a - 0.36 * np.clip(a - 0.74, 0, 1)
    a = a + 0.26 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.010, 0.013, 0.020]), 0.24), 0.020, 9)


def ahorn(a):
    """EP113: somebody bigger. Maple red, ochre and old timber in low light, slate and plum at night, and turquoise for whoever our words have called."""
    hot = np.clip(a - 0.62, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.22 * glow * np.array([1.06, 0.99, 0.88])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    turq = np.clip((np.minimum(g, b) - 1.35 * r) * 7, 0, 1)
    a = lum + (a - lum) * (0.90 + 0.18 * turq)
    m = np.clip((lum - 0.06) * 1.6, 0, 1)
    tone = np.array([1.035, 0.965, 1.055]) * (1 - m) + np.array([1.030, 1.000, 0.940]) * m
    a = a * (tone * (1 - turq) + np.array([0.90, 1.06, 1.06]) * turq)
    a = np.clip(a, 0, None)
    a = a - 0.36 * np.clip(a - 0.74, 0, 1)
    a = a + 0.26 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.016, 0.011, 0.018]), 0.24), 0.020, 9)


def argent(a):
    """EP112: worn out. A warm small room above, silver and ink below, candle light on both, and raspberry for what is being worn through."""
    hot = np.clip(a - 0.62, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.22 * glow * np.array([1.06, 0.98, 0.86])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    rasp = np.clip((r - 1.9 * np.maximum(g, 0.75 * b)) * 7, 0, 1) * np.clip((b - 0.95 * g) * 12 + 0.4, 0, 1)
    a = lum + (a - lum) * (0.86 + 0.16 * rasp)
    m = np.clip((lum - 0.06) * 1.6, 0, 1)
    tone = np.array([0.95, 0.985, 1.07]) * (1 - m) + np.array([1.012, 1.002, 0.978]) * m
    a = a * (tone * (1 - rasp) + np.array([1.08, 0.94, 1.02]) * rasp)
    a = np.clip(a, 0, None)
    a = a - 0.36 * np.clip(a - 0.74, 0, 1)
    a = a + 0.26 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.008, 0.012, 0.022]), 0.24), 0.020, 9)


def tweed(a):
    """EP111: at your feet. Lamp light on brown wool: amber, umber, moss and rust, soft blacks, and periwinkle blue for the coat alone."""
    hot = np.clip(a - 0.62, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * glow * np.array([1.12, 0.94, 0.72])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    peri = np.clip((b - 1.12 * np.maximum(r, g)) * 6, 0, 1)
    a = lum + (a - lum) * (0.84 - 0.10 * peri)
    m = np.clip((lum - 0.08) * 1.7, 0, 1)
    warm = np.array([1.08, 0.98, 0.88]) * (1 - m) + np.array([1.024, 1.002, 0.944]) * m
    a = a * (warm * (1 - peri) + np.array([1.06, 0.98, 1.08]) * peri)
    a = np.clip(a, 0, None)
    a = a - 0.36 * np.clip(a - 0.74, 0, 1)
    a = a + 0.26 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.018, 0.011, 0.007]), 0.25), 0.022, 9)


def kaki(a):
    """EP110: nobody. Persimmon, brick and old varnish, the colours of a Greek jar, and one clear sea green that belongs to somebody else."""
    hot = np.clip(a - 0.62, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.18 * glow * np.array([1.12, 0.96, 0.80])
    a = np.clip(a, 0, None) ** 0.82
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    sea = np.clip((np.minimum(g, 1.25 * b) - 1.25 * r) * 7, 0, 1)
    a = lum + (a - lum) * (1.06 + 0.26 * sea)
    m = np.clip((lum - 0.08) * 1.7, 0, 1)
    warm = np.array([1.10, 0.97, 0.90]) * (1 - m) + np.array([1.030, 1.004, 0.940]) * m
    a = a * (warm * (1 - sea) + np.array([0.94, 1.04, 1.02]) * sea)
    a = np.clip(a, 0, None)
    a = a - 0.34 * np.clip(a - 0.76, 0, 1)
    a = a + 0.28 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.012, 0.006, 0.004]), 0.24), 0.021, 9)


def mohair(a):
    """EP109: a loose thread. Cool teal and slate, a little fuzzy at the edges, and one warm mustard line that runs through all of it."""
    hot = np.clip(a - 0.60, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * glow * np.array([1.02, 0.98, 0.94])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    must = np.clip((np.minimum(r, 1.6 * g) - 1.75 * b) * 6, 0, 1)
    a = lum + (a - lum) * (1.02 + 0.26 * must)
    m = np.clip((lum - 0.08) * 1.7, 0, 1)
    a = a * (np.array([0.90, 1.02, 1.12]) * (1 - m) + np.array([1.010, 1.004, 0.984]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.34 * np.clip(a - 0.76, 0, 1)
    a = a + 0.28 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.004, 0.010, 0.016]), 0.24), 0.021, 9)


def hjerte(a):
    """EP108: only one. Ice, mint and lavender, very quiet, so that one coral light can be warm."""
    hot = np.clip(a - 0.62, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * glow * np.array([1.10, 0.92, 0.90])
    a = np.clip(a, 0, None) ** 0.82
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    coral = np.clip((r - 1.35 * np.maximum(g, b)) * 6, 0, 1)
    a = lum + (a - lum) * (1.06 + 0.24 * coral)
    m = np.clip((lum - 0.08) * 1.7, 0, 1)
    a = a * (np.array([1.02, 0.95, 1.14]) * (1 - m) + np.array([0.985, 1.010, 1.000]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.34 * np.clip(a - 0.76, 0, 1)
    a = a + 0.28 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.010, 0.010, 0.018]), 0.24), 0.021, 9)


def prune(a):
    """EP107: the crooked man. Butter and teal by day, and plum in every shadow, because the plum is his."""
    hot = np.clip(a - 0.62, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-6, 7)) / 13
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.18 * glow * np.array([1.12, 0.92, 0.70])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    plum = np.clip((np.minimum(r, b) - 1.30 * g) * 8, 0, 1)
    a = lum + (a - lum) * (1.12 + 0.22 * plum)
    m = np.clip((lum - 0.08) * 1.8, 0, 1)
    a = a * (np.array([1.05, 0.93, 1.12]) * (1 - m) + np.array([1.035, 1.000, 0.945]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.32 * np.clip(a - 0.76, 0, 1)
    a = a + 0.26 * (a - 0.35) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.012, 0.006, 0.016]), 0.24), 0.021, 9)


def merino(a):
    """EP106: the good dog. Ink-blue night, felt-soft fire light; the only pink is one flower."""
    hot = np.clip(a - 0.60, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-7, 8)) / 15
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.22 * glow * np.array([1.18, 0.84, 0.52])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]
    pink = np.clip((np.minimum(r, b) - 1.45 * g) * 6, 0, 1)
    a = lum + (a - lum) * (1.05 + 0.35 * pink)
    m = np.clip((lum - 0.06) * 1.8, 0, 1)
    a = a * (np.array([0.92, 0.97, 1.17]) * (1 - m) + np.array([1.05, 1.000, 0.935]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.34 * np.clip(a - 0.74, 0, 1)
    a = a + 0.26 * (a - 0.33) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.008, 0.012, 0.024]), 0.24), 0.021, 9)


def nacre(a):
    """EP104: the tooth mouse. Aubergine dark, honey light, and mother-of-pearl on every tooth."""
    hot = np.clip(a - 0.60, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-6, 7)) / 13
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * glow * np.array([1.10, 0.92, 0.70])
    a = np.clip(a, 0, None) ** 0.79
    lum = a.mean(2, keepdims=True)
    pale = np.clip((lum - 0.42) * 2.4, 0, 1) * np.clip(1 - 3.2 * (a.max(2, keepdims=True) - a.min(2, keepdims=True)), 0, 1)
    a = lum + (a - lum) * 1.08
    m = np.clip((lum - 0.06) * 1.8, 0, 1)
    a = a * (np.array([1.07, 0.92, 1.13]) * (1 - m) + np.array([1.045, 1.000, 0.925]) * m)
    a = a * (1 - pale) + a * np.array([0.985, 0.998, 1.030]) * pale
    a = np.clip(a, 0, None)
    a = a - 0.34 * np.clip(a - 0.74, 0, 1)
    a = a + 0.28 * (a - 0.34) * np.clip(1 - np.abs(a - 0.37) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.013, 0.008, 0.016]), 0.24), 0.021, 9)


def parapluie(a):
    """EP102: the umbrella over my bed. Ink blue nights and a painted noon, gouache warm; vermilion stays the loudest thing in every picture."""
    hot = np.clip(a - 0.58, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-6, 7)) / 13
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * glow * np.array([1.05, 0.94, 0.76])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    red = np.clip(a[..., 0:1] - 1.70 * np.maximum(a[..., 1:2], a[..., 2:3]), 0, 1)
    a = lum + (a - lum) * (0.96 + 0.42 * np.clip(2.4 * red, 0, 1))
    m = np.clip((lum - 0.07) * 1.7, 0, 1)
    a = a * (np.array([0.88, 0.99, 1.17]) * (1 - m) + np.array([1.030, 1.002, 0.940]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.32 * np.clip(a - 0.74, 0, 1)
    a = a + 0.28 * (a - 0.34) * np.clip(1 - np.abs(a - 0.37) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.009, 0.012, 0.020]), 0.24), 0.021, 9)


def kineskop(a):
    """EP101: an arcade after dark, on a picture tube. Plum in the shadows, neon that bleeds, and one green that glows by itself."""
    hot = np.clip(a - 0.50, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-6, 7)) / 13
    glow = np.asarray(Image.fromarray((np.clip(small * 2.4, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * glow
    a = np.clip(a, 0, None) ** 0.86
    lum = a.mean(2, keepdims=True)
    grn = np.clip(a[..., 1:2] - 1.10 * np.maximum(a[..., 0:1], a[..., 2:3]), 0, 1)
    a = lum + (a - lum) * (1.02 + 0.45 * np.clip(2.2 * grn, 0, 1))
    m = np.clip((lum - 0.07) * 1.7, 0, 1)
    a = a * (np.array([1.04, 0.92, 1.20]) * (1 - m) + np.array([1.030, 0.998, 0.950]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.42 * np.clip(a - 0.70, 0, 1)
    a = a + 0.26 * (a - 0.34) * np.clip(1 - np.abs(a - 0.37) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.012, 0.007, 0.020]), 0.24), 0.021, 9)


def nachtbus(a):
    """EP98: the last bus. Butter light inside, ink blue outside; a red button that is allowed to shout."""
    hot = np.clip(a - 0.60, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-6, 7)) / 13
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.30 * glow * np.array([1.06, 0.88, 0.58])
    a = np.clip(a, 0, None) ** 0.76
    lum = a.mean(2, keepdims=True)
    red = np.clip(a[..., 0:1] - 1.9 * np.maximum(a[..., 1:2], a[..., 2:3]), 0, 1)
    blu = np.clip(a[..., 2:3] - 1.12 * a[..., 0:1], 0, 1)
    a = lum + (a - lum) * (0.90 + 0.50 * np.clip(2.6 * red, 0, 1) + 0.34 * np.clip(3.0 * blu, 0, 1))
    m = np.clip((lum - 0.07) * 1.7, 0, 1)
    a = a * (np.array([0.90, 0.98, 1.22]) * (1 - m) + np.array([1.030, 1.000, 0.930]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.30 * np.clip(a - 0.76, 0, 1)
    a = a + 0.24 * (a - 0.33) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.010, 0.012, 0.022]), 0.24), 0.020, 9)


def haricot(a):
    """EP97: colour plates in an old book of tales. Plum and ink blue in the shadows, everything of ours a little dusty, but green and gold glow as if they were painted last."""
    hot = np.clip(a - 0.62, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-6, 7)) / 13
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.26 * glow * np.array([1.06, 0.90, 0.60])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    grn = np.clip(a[..., 1:2] - 0.55 * a[..., 0:1] - 0.45 * a[..., 2:3], 0, 1)
    gld = np.clip(a[..., 0:1] - 1.6 * a[..., 2:3], 0, 1) * np.clip(1 - 2.2 * np.abs(a[..., 1:2] / (a[..., 0:1] + 1e-3) - 0.72), 0, 1)
    a = lum + (a - lum) * (0.92 + 0.62 * np.clip(3.2 * grn, 0, 1) + 0.30 * np.clip(2.5 * gld, 0, 1))
    m = np.clip((lum - 0.08) * 1.7, 0, 1)
    a = a * (np.array([1.00, 0.95, 1.17]) * (1 - m) + np.array([1.040, 1.005, 0.900]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.28 * np.clip(a - 0.77, 0, 1)
    a = a + 0.28 * (a - 0.34) * np.clip(1 - np.abs(a - 0.37) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.014, 0.010, 0.016]), 0.26), 0.022, 9)


def savon(a):
    """EP95: painted plates by lamplight. Reds, blues and yellows as loud as on a market stall, whites that bloom a little and lean to cold, night blue in the window."""
    hot = np.clip(a - 0.66, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-6, 7)) / 13
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.24 * glow * np.array([0.88, 0.96, 1.06])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    sat = np.clip(a.max(2, keepdims=True) - a.min(2, keepdims=True), 0, 1)
    a = lum + (a - lum) * (0.96 + 0.42 * np.clip(sat * 2.0, 0, 1))
    m = np.clip((lum - 0.10) * 1.6, 0, 1)
    a = a * (np.array([0.88, 0.97, 1.16]) * (1 - m) + np.array([1.01, 1.00, 0.97]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.24 * np.clip(a - 0.80, 0, 1)
    a = a + 0.26 * (a - 0.36) * np.clip(1 - np.abs(a - 0.38) * 1.8, 0, 1)
    return grain(vignette(a * 0.98 + np.array([0.012, 0.014, 0.020]), 0.22), 0.020, 9)


def vlaams(a):
    """EP93: an old Flemish panel. Umber and amber where the lamps are, deep teal in the dusk, varnish over everything, soft edges round the lights; orange stays loud."""
    hot = np.clip(a - 0.58, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-6, 7)) / 13
    glow = np.asarray(Image.fromarray((np.clip(small * 2.3, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.30 * glow * np.array([1.12, 0.78, 0.40])
    a = np.clip(a, 0, None) ** 0.80
    lum = a.mean(2, keepdims=True)
    org = np.clip(a[..., 0:1] - 0.9 * a[..., 1:2], 0, 1) * np.clip(1 - 3.0 * a[..., 2:3], 0, 1)
    a = lum + (a - lum) * (0.98 + 0.42 * np.clip(org * 3.0, 0, 1))
    m = np.clip((lum - 0.08) * 1.7, 0, 1)
    a = a * (np.array([0.80, 1.03, 1.12]) * (1 - m) + np.array([1.075, 0.995, 0.850]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.28 * np.clip(a - 0.76, 0, 1)
    a = a + 0.30 * (a - 0.33) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.010, 0.010, 0.008]), 0.28), 0.020, 9)


def wushi(a):
    """EP92: a New Year's poster. Jade in the shadows, gold in the light, red like fresh lacquer, a soft glow round the lanterns, the grain of cheap paper."""
    hot = np.clip(a - 0.60, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-5, 6)) / 11
    glow = np.asarray(Image.fromarray((np.clip(small * 2.2, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.26 * glow * np.array([1.10, 0.80, 0.52])
    a = np.clip(a, 0, None) ** 0.78
    lum = a.mean(2, keepdims=True)
    red = np.clip(a[..., 0:1] - 0.5 * (a[..., 1:2] + a[..., 2:3]), 0, 1)
    a = lum + (a - lum) * (1.10 + 0.26 * np.clip(red * 2.2, 0, 1))
    m = np.clip((lum - 0.07) * 1.8, 0, 1)
    a = a * (np.array([0.82, 1.05, 1.09]) * (1 - m) + np.array([1.045, 0.998, 0.905]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.30 * np.clip(a - 0.76, 0, 1)
    a = a + 0.32 * (a - 0.33) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.006, 0.010, 0.010]), 0.26), 0.022, 9)


def drivein(a):
    """EP90: slide film from a drive-in summer. Navy in the shadows, red that stays red, warm lamps with a red ring of light round them, coarse grain."""
    hot = np.clip(a - 0.62, 0, 1)
    small = hot[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-5, 6)) / 11
    glow = np.asarray(Image.fromarray((np.clip(small * 2.4, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.34 * glow.mean(2, keepdims=True) * np.array([1.18, 0.46, 0.22])
    a = np.clip(a, 0, None) ** 0.83
    lum = a.mean(2, keepdims=True)
    red = np.clip(a[..., 0:1] - 0.5 * (a[..., 1:2] + a[..., 2:3]), 0, 1)
    a = lum + (a - lum) * (1.10 + 0.55 * np.clip(red * 2.2, 0, 1))
    m = np.clip((lum - 0.07) * 1.8, 0, 1)
    a = a * (np.array([0.80, 0.92, 1.26]) * (1 - m) + np.array([1.060, 0.990, 0.880]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.30 * np.clip(a - 0.76, 0, 1)
    a = a + 0.46 * (a - 0.33) * np.clip(1 - np.abs(a - 0.35) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.006, 0.006, 0.016]), 0.34), 0.026, 9)


def hosadu(a):
    """EP89: a stairwell at midnight, painted in cinema-poster colours. Teal and bottle green in the shadows, lamp light like turmeric, a soft bloom round the bulb, fine grain."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-5, 6)) / 11
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - 0.20 * np.clip(glow, 0, 1) * np.array([1.08, 0.94, 0.72]))
    a = np.clip(a, 0, None) ** 0.82
    lum = a.mean(2, keepdims=True)
    m = np.clip((lum - 0.07) * 1.9, 0, 1)
    a = (lum + (a - lum) * 1.16) * (np.array([0.80, 1.06, 1.12]) * (1 - m) + np.array([1.045, 1.000, 0.905]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.28 * np.clip(a - 0.74, 0, 1)
    a = a + 0.40 * (a - 0.34) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.003, 0.009, 0.010]), 0.30), 0.020, 9)


def biscuit(a):
    """EP88: a child's bedroom out of an old picture book. Ink blue in the shadows, lamp light like honey, a soft bloom, the grain of the paper."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-6, 7)) / 13
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - 0.22 * np.clip(glow, 0, 1) * np.array([1.06, 0.96, 0.84]))
    a = np.clip(a, 0, None) ** 0.84
    lum = a.mean(2, keepdims=True)
    m = np.clip((lum - 0.08) * 1.8, 0, 1)
    a = (lum + (a - lum) * 1.13) * (np.array([0.82, 0.97, 1.22]) * (1 - m) + np.array([1.035, 0.995, 0.930]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.26 * np.clip(a - 0.74, 0, 1)
    a = a + 0.36 * (a - 0.33) * np.clip(1 - np.abs(a - 0.35) * 1.8, 0, 1)
    h, w = a.shape[:2]
    r = np.random.default_rng(88)
    pap = np.asarray(Image.fromarray((r.random((h // 3 + 2, w // 3 + 2)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)).astype(np.float32)[..., None] / 255 - 0.5
    a = a * (1 + 0.045 * pap)
    return grain(vignette(a + np.array([0.004, 0.006, 0.013]), 0.32), 0.018, 9)


def gumnut(a):
    """EP87: a gum forest at night. Blue green like the leaves in the shadows, torchlight the colour of tea; what shines (steel, eyes) keeps shining."""
    small = a[::8, ::8]
    for _ in range(3):
        for ax in (0, 1):
            small = sum(np.roll(small, k, ax) for k in range(-4, 5)) / 9
    glow = np.asarray(Image.fromarray((np.clip(small, 0, 1) * 255).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    a = a + 0.20 * np.clip(glow - 0.36, 0, 1) * np.array([1.12, 0.84, 0.52])
    a = np.clip(a, 0, None) ** 0.86
    lum = a.mean(2, keepdims=True)
    m = np.clip((lum - 0.06) * 1.9, 0, 1)
    a = (lum + (a - lum) * 1.10) * (np.array([0.84, 1.03, 1.06]) * (1 - m) + np.array([1.045, 0.995, 0.915]) * m)
    a = np.clip(a, 0, None)
    a = a - 0.22 * np.clip(a - 0.76, 0, 1)
    a = a + 0.42 * (a - 0.34) * np.clip(1 - np.abs(a - 0.36) * 1.8, 0, 1)
    return grain(vignette(a + np.array([0.003, 0.007, 0.008]), 0.30), 0.022, 9)
