# Kling fight pipeline: design

Goal: original anime-fight Shorts (9:16, 15–45 s, Portuguese) made automatically. The cost of each Short is known and capped before money is spent, and a human approves before anything is published. It's a separate channel from Cubópolis: this content is openly AI-made.

Status: **designed and built in dry-run mode** (`--provider dry` makes stand-in videos for free). Two things are still missing for real runs: the provider's exact API fields (its docs are unreachable from the cloud session) and a provider key. See "Before the first real run" below.

## Flow

```
roster (series/fighters.json)
  │
  1. WRITE      Claude writes 3 fight concepts from the roster (shot list, PT lines, start-frame prompt)
  2. GATE       code: banned names (anime/hero/brand/real people), length, PT lines ≤ 8 words, fighters exist
  3. PICK       isolated blind judge ranks the concepts on hook, readability and originality → winner
  │                                                              (all of the above: free)
  4. FRAME      image model makes 3 start frames → isolated reviewer picks the one that matches the
  │             fighter cards (face, outfit, colours) and reads at phone size        (~$0.05–0.15)
  5. DRAFTS     Kling 4.5 Draft Mode (480p), 2 takes from the winning frame         (~$0.04/s each)
  6. REVIEW     contact sheets + the clip's own audio transcribed (ElevenLabs STT) → isolated reviewer
  │             scores faces, outfits, hits, morphing, PT speech, shot list. A fatal issue means re-roll or stop
  7. FINAL      the best draft's prompt + frame (+ seed, if the provider takes one) in 1080p  (~$0.16/s)
  8. REVIEW     same reviewer on the 1080p take; a fail allows 1 re-roll inside the budget, else stop
  │
  9. FINISH     word captions from the STT timings (same look as Cubópolis), loudnorm −14 LUFS,
  │             video.mp4 + report.md + ledger
 10. PACK/APPROVE  titles, cover, then a human types the approval (tools/publish/*), as now
```

Every step writes into `episodes_kling/<slug>/`, and every paid call is first checked against the budget.

## Budget (series/kling.json)

- Before each paid call: estimate = seconds × price for its resolution. If episode spend + estimate > `max_per_episode_usd`, or the day's spend > `max_per_day_usd`, the call is refused and the run stops with a reason.
- Every call goes to `episodes_kling/ledger.jsonl` (time, slug, provider, model, seconds, resolution, estimated and actual cost, request id).
- Starting caps: US$6 per 15 s Short, US$15 per day.

Expected cost per Short (Krea's published prices, to be confirmed):

| | 15 s | 45 s |
|---|---|---|
| 2 drafts at 480p | $1.18 | $3.53 |
| 1 final at 1080p | $2.36 | $7.09 |
| start frames | ~$0.10 | ~$0.10 |
| **Total, no re-rolls** | **≈ $3.65** | **≈ $10.70** |

Hence the plan: start at 15 s, and move to 45 s only if retention says it's worth it.

## Providers (tools/kling/providers.py)

One small adapter per provider, all behind the same `submit → wait → download` interface. Field names live in `series/kling.json`, so a renamed field is a config edit, not a code change.

| Provider | Kling 4.5 price | State |
|---|---|---|
| `dry` | free | works: renders a labelled test-pattern clip with a tone, so the whole pipeline runs without spend |
| `fal` | ~$0.197/s at 1080p | built on fal's standard queue protocol (submit → status → result). The model id `kling/v4.5-preview/image-to-video` is from fal's site; the input field names are **unverified** |
| `krea` | $0.0392/s at 480p, $0.1576/s at 1080p (cheapest found) | endpoint known (`POST api.krea.ai/generate/video/kling/kling-4-5-preview`); auth header and polling **unverified**, so it refuses to run until they're confirmed |

## Reviewers (isolated, like the Cubópolis gauntlet)

- **Concept judge** (`prompts/fight_judge.md`): blind ranking of the 3 concepts; ids are shuffled.
- **Frame picker** (`prompts/fight_frame.md`): sees the fighter cards and the candidates.
- **Clip reviewer** (`prompts/fight_clip.md`): sees the contact sheets, the shot list and what the STT heard. Schema: scores for faces, outfits, hits and the PT speech (1–5); morph moments with timestamps; whether it followed the shot list; verdict. Timestamps that weren't sampled are voided, and severities are fatal/major/minor, as in frame_review.
- The owner's hand-test checklist (FIGHT_PROMPTS.md) is the clip reviewer's rubric. Owner notes from real tries get added to it.

## Rules the code enforces

- Only fighters from `series/fighters.json`. Concepts naming anything else are rejected.
- Banned-name regex: known anime, hero, game and brand names, plus "vs" with any proper noun not in the roster. On top of that, an LLM originality check in the judge.
- No blood or gore: in the prompt's Avoid block, and a fatal issue for the reviewer.
- Nothing uploads. Publishing goes through `tools/publish/approve.py`, with a human.

## Before the first real run (owner)

1. Pick a provider. Krea is cheapest for Kling 4.5; fal has the most standard API.
2. On their site: make an API key and add about US$10–20 credit.
3. In the cloud session I'll ask to allow the provider's hosts (e.g. `api.krea.ai`, or `queue.fal.run` and `fal.media`), and you enter the key in the secure form. It never goes in chat or files.
4. I read their API page, fill in the field names in `series/kling.json`, and run one 15 s fight with a US$5 cap.

## Open questions the first real run answers

1. Does a 1080p "final" reproduce the chosen 480p draft (same seed), or is it a new roll? If it's a new roll, drafts only test the prompt, not the take, and the final review matters more.
2. Is Kling's own Portuguese dialogue good enough, or do we dub with ElevenLabs (our voices, our listen-back check) and keep Kling's sound effects?
3. How often do faces drift in 15 s against 45 s? This sets the default length.
4. Does the image model keep the fighters on-model across fights, or do we need a fixed "fighter card + pose" library?
