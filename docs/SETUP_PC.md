# Running Cubópolis on the PC (Windows, RTX 5090)

## One-time setup (about 20 minutes)

1. Install **Git** (`winget install Git.Git`), then clone the repo and check out the working branch:
   ```
   git clone https://github.com/MitchSantos/Faceless-YT-Attempt.git
   cd Faceless-YT-Attempt
   git checkout claude/practical-feynman-s3qh8u
   ```
2. Right-click the Start button, choose **Terminal**, `cd` into the folder and run:
   ```
   powershell -ExecutionPolicy Bypass -File setup\setup_pc.ps1
   ```
   The script checks or installs, in order:

   | Step | What it does | If it complains |
   |---|---|---|
   | Python 3.13 | Installed with winget if missing. bpy 5.3.1 only exists for Python 3.13. | Open a new terminal and re-run. |
   | `.venv` | Creates it and installs bpy, pillow and numpy. | Check your internet connection and re-run. |
   | ffmpeg | Installs the Gyan build, which includes libass for the captions. | Open a new terminal (to refresh PATH) and re-run. |
   | Claude Code | Installed if missing, then asked one tiny question. It runs the writers and the reviewers on your Claude subscription. | Run `claude` once, log in, and re-run. |
   | ElevenLabs | Asks for your API key once and stores it as a *user environment variable* (never in the repo), then reads your plan's character usage. | Make a fresh key at elevenlabs.io. |
   | GPU smoke test | Renders preview stills of an old episode at 1080x1920 on the GPU (OptiX) into `logs\smoke`. | Update the NVIDIA driver. |

   The script is safe to re-run until everything shows **OK**.

## Every night

1. Add premises to `series\backlog.txt`, one per line as `story | premise` (or `comedy | premise`).
2. Double-click `setup\run_overnight.bat`. It works through the backlog:
   - **Writes** each premise. This runs the full gauntlet (variants, gates, editor, panel, blind tournament, polish) and saves the result in `scripts\<slug>\`.
   - **Renders** only the scripts the gauntlet marked SHIP CANDIDATE. These go to `episodes\<slug>\video.mp4` at 1080x1920, followed by the frame review.
   - **Writes** `series\backlog_report.md`. Open it in the morning.
3. Options you can add after `run_overnight.bat`:

   | Option | Effect |
   |---|---|
   | `--scripts-only` | Writing only; no GPU work. |
   | `--hours 8` | Starts nothing new after 8 hours. |
   | `--max 3` | Stops after 3 premises. |
   | `--render-unshipped` | Also renders the scripts that were rejected, as clearly labelled internal drafts. |
   | `--retry-failed` | Tries again on premises that crashed. |
   | `--samples 64` | Raises quality. The default is 48. |
4. Stopping and restarting is safe. Progress lives in `series\backlog_state.json`, and finished scripts are never paid for twice.

## Rules that stay in force

- **Nothing uploads by itself.** Watch every `video.mp4` and read its `report.md` before posting.
- Never commit `.env`, keys, `data\` or reference downloads. The repo is public.

## Speed expectations

The cloud sandbox renders on CPU at about 50 s per frame at 540x960 with 16 samples. On the 5090 with OptiX and denoising, a 1080x1920 frame at 48 samples should take roughly 1–3 s, so a 45 s Short is about 30–60 min. Pass `--samples 24` for faster test renders.
