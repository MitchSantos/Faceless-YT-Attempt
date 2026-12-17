# Faceless YT Attempt

A mostly automated pipeline for comedic Minecraft-first (Roblox later) YouTube Shorts. We record the gameplay ourselves, and ElevenLabs provides the voices.
Every script and render passes a fresh-context, calibrated review gauntlet, and a human approves before anything goes up.

- **On the PC:** `docs/SETUP_PC.md` (one-time setup, then `setup\run_overnight.bat` works through `series/backlog.txt`)
- `docs/GAUNTLET.md`: how scripts are written and reviewed, and how to calibrate the reviewers
- `docs/STYLE_BIBLE.md`: format rules and the (placeholder) cast
- `/write-short <premise>` in Claude Code, or `python3 -m tools.gauntlet.run "<premise>"`
- `docs/VENDOR_DECISIONS.md`: which third-party pieces we kept, and why
- `.claude/skills/`: live Claude Code skills
- `vendor/`: third-party code and rubrics kept for porting (each has a LICENSE and SOURCE.md)
