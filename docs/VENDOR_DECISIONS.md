# Vendor decisions (2026-12-16)

We cloned 24 candidate repos, read them without running anything, and kept only what earned its place.
Everything copied is MIT or CC0 and keeps its LICENSE plus a `SOURCE.md` that records the exact commit.

**Main finding:** none of the 24 repos has real comedy craft. Nothing covers punch-up, beat timing, rule of three,
callbacks or reaction holds, and none calibrates its critics against known hits and flops.
**We write the comedy reviewer and the calibrated gauntlet ourselves.** The vendored parts below are plumbing and ideas.

## Live skills (`.claude/skills/`)
| Skill | From | Why |
|---|---|---|
| `youtube-seo` | ISpEedTEST/youtube-seo-skill (whole) | The only YouTube pack whose claims carry sources (each marked Official / Interview / Heuristic). Shorts are judged by "stayed to watch" against our own median. Used for titles and descriptions. |
| `ai-video-vision` | i-smiling-buddha/ai-video-vision-skill | Eyes and ears for the video reviewer: frames, contact sheets, cut/silence/loudness detection, `--hook` mode, optional Gemini audio. **Patched:** no pasting API keys in chat; installs need the user's approval. |

## Vendored for porting (`vendor/<owner>__<repo>/`)
| Area | Files | Use |
|---|---|---|
| Gauntlet: debate | deghosal adversarial-debate: `debate_controller.py`, `synthesis.py`, `noise_floor.py`, `permutation_control.py` | Concede/rebut/carry protocol, a disagreement report that keeps dissent, and a way to measure the gauntlet's own noise. Their field test found that reviewers from the same model family rubber-stamp each other, so mix model families. |
| Gauntlet: quote-or-void | mrdmitrydouble anti-sycophancy: `as_verify_verdict.py`, `as-critic-blind.md` | Any critique whose quote isn't word-for-word in the script is voided. The blind critic runs with `tools: []`, `omitClaudeMd`, a nonce-fenced input, and is told to ignore steering from the caller. Port it; **don't install the plugin** (its hooks intercept every subagent). Its prompts are in Russian. |
| Gauntlet: blind ranking | arminanton council: `peer_review.py`, `sycophancy.py` | Anonymize A/B/C, rank, Borda count, reject invalid ballots. The regexes in `sycophancy.py` catch empty or rubber-stamp critique. |
| Gauntlet: flow | victor36max agentic-debate `SKILL.md` | Reference only: Explorer → Adversary (2x penalty for wrong disproofs) → Referee. Cap findings at the top 3, or it nitpicks. |
| Writing craft | jwynia: `joke-engineering`, `dialogue`, `cliche-transcendence` | Diagnostic states for jokes that fall flat, voice checks for two-character dialogue, and a test for stale tropes. Trim the boilerplate before use. |
| Editing rubric and SFX | kmilo93sd agent-video-editor: `review-checklist.md`, `references/*`, `library/` (CC0 SFX and music), `memes/catalog.json` | The best editing judgment found, e.g. -14 LUFS, music 18–25 dB under the voice, text on screen for max(1.5 s, words×0.33+0.5 s). **Spot-check the CC0 claims before monetizing.** |
| QC and captions | digitalsamba toolkit: `qc.py` (+ `sync_timing.py`, `win_encoding.py`, `pacing.py`), `captions.py` (+ `media_spend.py`), `sync_check.py`, `Captions.tsx`, `youtube_upload.py`, `youtube_stats.py` | Pre- and post-render QC (dead air, WPM, LUFS, frozen frames, motion in the first 2 s) and script-to-Scribe word alignment. **Deliberately not taken:** `file_transfer.py`, which uploads media to anonymous public hosts. |
| Voice and mixing | hassancs91 faceless-shorts: `gen_voice.py`, `mix_sfx.py`, `mix_music.py`, `shorts.tsx`, `frames.mjs`, `suggest-sfx` | ElevenLabs `/with-timestamps` → word times with a cache, a declarative SFX plan with ducking, safe areas, frame-0 hook and loop rules. Retune `suggest-sfx` from "calm/premium" to comedy. **Its bundled audio is not taken** (it falls under the author's ElevenLabs plan). |
| Analytics and research ideas | darkzOGx automation-agent: `scene-retention-engine.js`, `channel-learning-engine.js`, `opportunity-radar-service.js`, `publishing-scheduling-agent.js` | Retention curve → drop-off per scene; per-video comparison against our own median; outlier = views ÷ the channel's median; approval gate; how it sets both disclosure flags. Rewrite in our stack. |
| Retention and hook tools | jakeschincariol youtube-agent-skill: `retention.py`, `title.py`, `hookscore.py` | Offline, stdlib-only parsers. **TODO:** add a Shorts hook window (it hardcodes 30 s). The `ahmedsakri/youtube-agent-pro` fork has that patch, but its LICENSE drops Jake's copyright, so we patch it ourselves. |
| Shorts hypotheses | AgriciDaniel claude-youtube: `shorts-playbook.md`, `retention-scripting-guide.md` | Checklists only. **Its statistics are unsourced** and should be tested against our own analytics. |

## Dependency, pinned (not vendored)
- **sigvardt/youtube-mcp** @ `1a78d34d286e1e2edf129a6cf2fd8498bcb57135`: upload (resumable), Analytics v2, Reporting API.
  - Tokens are kept in the OS keyring.
  - Enable the mutating guard and the hard quota limit, and allow only the videos insert/list/update, thumbnails and analytics/reporting tools.
  - Wrap upload in our own skill that **always** sets `containsSyntheticMedia` and `selfDeclaredMadeForKids`.

## Dropped
- **elevenlabs/elevenlabs-mcp:** no timestamps, no dialogue endpoint, and it exposes paid outbound-call tools. We call the SDK directly instead.
- **maagpi-youtube-mcp:** hardcodes `madeForKids=false`, has no synthetic-media flag, its upload retry is buggy, and it requests overly broad scopes.
- **fo0/tubetrend:** filters out Shorts and has no channel baseline.
- **gyoridavid/short-video-maker:** a stock-footage slop generator whose bundled music has unclear rights.
- **sherifkozman/the-llm-council:** heavy plumbing with no blind ranking.
- **vinimrdi/critical-evaluation:** just a "be critical" prompt.
- **AgriciDaniel/claude-shorts:** clips Shorts out of long-form videos, with a clickbait rubric.
- **poseljacob/agentic-video-editor:** reference only; its ideas are noted below.
- **talsraviv/comedy-writers-room:** no license. We'll build our own audience-persona panel ("bored 11-year-old", "parent in the room").
- **ahmedsakri/youtube-agent-pro:** a fork whose license omits the original author's copyright.

## Ideas recorded, not copied
- **poseljacob reviewer:** the overall score is "NOT a plain mean", and any score below 0.7 must cite timestamps or beats. Caption phrase breaks: 2–4 words, ≤28 characters, ≤1.8 s, a 0.45 s gap, and a break at punctuation.
- **Swipe-away rate has no API metric.** Approximate it with engagedViews/views plus an early point on the retention curve, or export from Studio.
