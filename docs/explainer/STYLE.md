# CuboLab look (decided Dec 18, 2026)

**Base look: clay model on a wooden desk** (style B, "massinha"). **Variant: night model** (style C) for night,
space and danger topics. Style A (toy daylight) was rejected. Frames: `docs/explainer/style/`.
Source of truth for the values: `STYLES["B"]` and `STYLES["C"]` in `tools/explainer/style_frames.py`.

Rules of the look
- Everything is a small model sitting on a desk: thick base slab, two low walls at most, the desk visible around it.
- Clay: matte (roughness ~0.85), soft bumps, slight colour variation, generous rounded edges. Nothing glossy.
- Light: one warm lamp from the upper left, weak fill, soft long shadows. Night variant: dark set, warm spots
  from above, cool rim, signs and screens glow.
- Palette: earthy and muted for the world; ONE saturated accent per video for the subject (teal in clay,
  orange in night). Glow only on the subject and on screens/signs.
- People: big heads (~40% of height), big dark eyes, flat hair cap, varied skin tones. The subject is 12%
  bigger, wears the accent colour, has a floor ring and an arrow above.
- Camera: long lens, ~34 degrees down, shallow focus on the subject (miniature feel). Vertical 1080x1920, with
  the top ~20% and bottom ~20% left calm for title and counter.
- Text: Inter Black, white with dark outline, at most 2 lines on top; one counter chip at the bottom.

Known limits to solve in the first pilot: queues along the depth axis overlap each other, so lay out lines
across the screen or raise the camera; Cycles is needed for this look (about 1.5 min per 1080x1920 still on
4 CPU cores at 72 samples), so animation renders need the farm or lower samples.

## Pilot 1 render numbers (Dec 18, 2026)

"Por que a outra fila sempre anda mais rápido?" (`tools/explainer/fila.py` + `fila_overlay.py`): 570 frames
(47.5 s animated at 12 fps, "on twos"), 720x1280, 16 samples. Modal farm: 6 minutes, $0.86.
Local CPU for comparison: about 5.6 s per frame at 540x960 (53 minutes). Daily farm cap raised to $8 by the owner.

Motion rule (owner feedback on pilot 1): no stepped "on twos" animation, it reads as lag. Everything moves
smoothly at 24 fps, with eased stops and turns. Pilot 1 v2: 1140 frames at 630x1120, 16 samples: 9 minutes, $1.25.
