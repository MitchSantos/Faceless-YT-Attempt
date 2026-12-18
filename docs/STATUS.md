# Where everything stands (Dec 18, 2026)

One page so any thread can be picked up later. Newest decision first.

## Pinned: CuboLab (explainer channel, PT-BR, general audience)
- Channel created by the owner. Look decided: clay model on a desk, night variant (`docs/explainer/STYLE.md`).
- Format menu and launch slate of 12 topics: `docs/explainer/FORMATS.md`, `docs/explainer/SLATE.md`.
- Pilot 1 done: "Por que a outra fila sempre anda mais rápido?" (47 s, smooth 24 fps).
  Code: `tools/explainer/fila.py` + `fila_overlay.py`. Video (not in git): `episodes_explainer/por-que-a-outra-fila/`.
- Earlier test: "Por que o Roblox laga?" (`tools/explainer/lag.py` + `overlay.py`).
- Open when resumed: people too small in wide shots; music is a code-made placeholder (ElevenLabs music
  permission missing on the key); no narration yet; pilots #1 (ocean depth) and #3 (hole through the Earth).
- Owner's verdict when pinned: not worth continuing right now.

## Pinned: rendering on the owner's RTX 5090
- Would make renders free. Needs the owner at the PC once: share a folder via the Claude desktop app
  (Settings, Claude Code, Remote Control) or run a session on the PC. Not set up.

## Pinned: Roblox Studio route (Cubópolis)
- Studio automation built (`tools/studio/`, `docs/STUDIO_SETUP.md`); needs a Windows machine. Cloud PC declined.

## Pinned: survival/zombie channel
- Art style B (ink noir) chosen; character holds, dog and framing drift (`docs/survival/STYLE.md`).

## Kling channel (anime-style fights, openly AI-made, separate channel)
- Prompts with original fighters: `docs/kling/FIGHT_PROMPTS.md`. Pipeline design: `docs/kling/PIPELINE.md`
  (built in dry-run; no provider API key connected). Owner made drafts by hand in the Kling app and liked them.

## Render farm (Modal)
- Caps: $8/day, $15/month, $2.50/job. Spent this month: $5.52 (all on Dec 18).
- Measured: 47 s clay video at 630x1120 = 9 minutes, $1.25.
