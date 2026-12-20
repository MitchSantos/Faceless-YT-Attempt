# Where everything stands (Dec 18, 2026)

One page so any thread can be picked up later. Newest decision first.

## Pinned (Dec 19): dystopia channel made with Kling ("Os Girassóis" and other worlds)
- Owner's verdict: unique, has an edge; paused only because generating clips by hand is too much work.
- Everything needed to resume: bible `docs/survival/ANTHOLOGY.md`, prompting skill `.claude/skills/kling-shot`,
  prompt log `docs/kling/PROMPT_LOG.md`, model and credit research `docs/kling/RESEARCH_FORMATS.md`,
  editor `tools/kling/edit.py` (+ `chain.py`), creature reference `docs/survival/creature_ref.jpg`,
  Caio reference `docs/survival/caio/caio_kling_ref.jpg`, shot prompts `docs/survival/episodes/`.
- Measured: Kling 4.5 Draft = 2 credits/s; owner has about 7,700 credits. One close subject per shot works
  best; crowds with detailed faces are weak.
- To resume: automate generation (browser control on the owner's PC after checking Kling's terms, or a paid
  API), captions in the editor, music themes from Suno/Mureka, YouTube upload.

## ACTIVE (Dec 19): CuboLab (explainer channel, PT-BR, general audience)
- Goal now: start posting, one video a day.
- Channel created by the owner. Look decided: clay model on a desk, night variant (`docs/explainer/STYLE.md`).
- Format menu and launch slate of 12 topics: `docs/explainer/FORMATS.md`, `docs/explainer/SLATE.md`.
- Pilot 1 done: "Por que a outra fila sempre anda mais rápido?" (47 s, smooth 24 fps).
  Code: `tools/explainer/fila.py` + `fila_overlay.py`. Video (not in git): `episodes_explainer/por-que-a-outra-fila/`.
- Earlier test: "Por que o Roblox laga?" (`tools/explainer/lag.py` + `overlay.py`).
- Rendering route (free, no Modal): GitHub Actions. Add or change a file in `render_queue/<slug>.json`
  (bump `rev` to re-render) and push; `.github/workflows/explainer.yml` splits the video into 18 chunks,
  renders them in parallel, assembles it and attaches the mp4 to the `cubolab-renders` release:
  `https://github.com/MitchSantos/Faceless-YT-Attempt/releases/download/cubolab-renders/<out>`.
  About 40 minutes of rendering per video; the account runs 20 jobs at once, so videos queue behind each other.
- Episode kit: `tools/explainer/kit.py` (scene, people, camera, CLI) and `hud.py` (overlay, captions, sound).
  Each episode is `<name>.py` + `<name>_overlay.py`.
- Queued Dec 19 (posting order, each end card names the next): 01 fila, 02 transito, 03 buraco, 04 bilhao,
  05 papel, 06 oceano, 07 elevador. The elevator card promises "24 horas sem dormir" (not written yet).
- YouTube upload: not set up; the owner is partway through the Google Cloud steps (device-code login planned,
  uploads land private).
- Open: people small in some wide shots; music is a code-made placeholder; no narration yet.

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

## 2026-12-20 — CuboLab stock: 30/30 rendered
All 30 episodes rendered on GitHub runners and checked (1080x1920, ~45-46 s, audio, mean volume -15.7 to -16.9 dB, contact sheet).
Schedule runs to 2027-01-03 at 2/day (15:00Z, 21:00Z). Uploads: 07-12 on Dec 20, 13-18 Dec 21, 19-24 Dec 22, 25-30 Dec 23 (scheduled tasks).
YouTube login expires ~Dec 26 (Testing mode, 7 days): re-run login before any upload after that.

## 2026-12-20 — CuboLab episodes 31-60 written and queued
Specs: `docs/explainer/SLATE2.md`. All 30 scripts + overlays committed; render jobs in `render_queue/31..60`.
Metadata in `publish_hold/31..60` (publish_at 2027-01-03T21Z to 2027-01-18T15Z, 2/day).
Rendering on GitHub runners, one run at a time (~40 min each, runs share the 20-job runner limit).
Before uploading 31-60: re-login (bump rev in `publish_queue/login.json`), then move ≤6 a day to `publish_queue`.
Accepted weak spots: see the 31-60 notes in the session (small VOCÊ in muralha/continentes/lado, plain mountain in mar).
