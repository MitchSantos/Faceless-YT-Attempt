# Premise → finished Short

```
python -m tools.gauntlet.make "Pip tenta provar que o Bop é um cão de guarda"
python -m tools.gauntlet.make --from scripts/<slug>        # reuse an approved script
```

Every arrow below is a gate. A failed gate either loops back once with concrete notes, or stops the run and says why in `episodes/<slug>/report.md`. Nothing gets rendered unless the step before it passed.

| Step | Who | Gate |
|---|---|---|
| 1. Write | `writer_cubopolis.md` writes natively in pt-BR, in our world, using only what the engine can show | numeric gates: hook ≤ 2.5 s / 6 words, 18–45 s, banned phrases |
| 2. Review | isolated editor (Brazilian brief) plus a panel of an 11-year-old, an 8-year-old and a parent; blind pairwise tournament across 3 angles | no fatal/major issues, editor ships at ≥ 7, no early swipe, at least one kid laughs, parent doesn't block |
| 3. Stage | `tools/gauntlet/stage.py`, isolated: chooses shots, actions and extra SFX per beat. Words, delivery tags and holds are copied by code. | `timeline.validate`: only known shots, acts, cast and sounds; beats it can't show are reported |
| 4. Voice + time | ElevenLabs v3 per line (cached), word timestamps, leading silence trimmed | pacing QC: first cut ≤ 1.6 s, shots ≤ 2 s, no dead air (otherwise re-stage once) |
| 5. Render | `director.py` (Blender Cycles, live-aimed cameras) + `assemble.py` (word-highlight captions, SFX, ducked music) | loudness −14 LUFS ±1.5 |
| 6. Frame review | a fresh reviewer with the Read tool only sees contact sheets (one frame every 0.5 s, timestamped) and the line timings | every note must cite a sampled timestamp; fatal/major notes → re-stage + re-render once, the better cut is kept |
| 7. Human | one watch with sound before upload | lip-sync, audio and motion between sampled frames are not machine-reviewed |

## Honest limits
- **The reviewers are uncalibrated.** Until `calibrate.py` shows they rank real hits above real flops, read their scores as opinions.
- **Frame review sees stills, not motion.** It catches framing, readability, broken geometry and repeated angles. It cannot judge comic timing in motion.
- **The engine has one set** (the square), four characters and one prop (Bop). The writer is told this list, and gags outside it get reported as unstageable. New sets and props are the main lever for variety: each one we add is added to `timeline.ACTS` and `prompts/writer_cubopolis.md` together.
- **Render cost.** The cloud container runs about 5 s per frame at 540×960 on CPU (around 30 min for a 15 s Short).
  - On the home PC (RTX 5090), `director.py` picks OptiX automatically (`--device auto`), and `make.py` defaults to 1080×1920 with 48 samples. Expect a few minutes per Short (estimate; time the first one).
  - `--engine eevee` is near real-time on that card, but it has not been tested yet. Compare one Eevee render against Cycles before switching to it.
  - Blender's pip package (`pip install bpy`) needs a recent NVIDIA driver for the 50-series. If it reports `device=CPU`, update the driver first.
