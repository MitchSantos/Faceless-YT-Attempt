# Kling 4.5 features, prompting and settings for maximum quality (state as of 17 Dec 2026)

> **Reliability note for the report writer.** Page fetching was blocked in this session (kling.ai, pollo.ai, technode.com and every other host failed DNS resolution from the sandbox). Everything below comes from web-search result extracts, not from full-page reads. Facts attributed to kling.ai are what the search engine extracted from Kling's own pages; I could not open those pages to check wording or context. Kling 4.5 is a **Preview launched 14 Dec 2026** (three days before these notes), so almost all guidance is launch-week vendor/reseller material with small test samples and no independent benchmarks. Each fact is labelled with the version it applies to.

## 1. Generation modes, clip length, resolutions, aspect ratios

### Takeaway
Kling 4.5 Preview (launched 14 Dec 2026, paid subscribers only, web/desktop) generates 3-45 s clips in one pass with native audio, at 480p draft or 1080p final, from text, a start frame, or start + end frames. It has no reference/elements mode, no intermediate keyframes and no 4K; those remain in Kling 4.0 (3-30 s, up to 4K, 10 keyframes, 15-asset omni reference).

### Cited Findings
**Kling 4.5 Preview**
- It is a preview, launched 14 Dec 2026; Kling says an official Kling 4.5 will follow later. It is described as the third major release in recent months after Kling 4.0 (September) and Kling Image 4.0 (November). — [Kling blog](https://kling.ai/blog/kling45preview-is-now-live-subscribers-get-early-access); [Plataforma Media press release](https://www.plataformamedia.com/en/2026/12/14/media-outreach-508146/). A LinkedIn post dates 4.0 to October instead — [LinkedIn](https://mx.linkedin.com/in/diegogarciamotion)
- Clip length 3-45 s in a single generation, up from 30 s in Kling 4.0. — [TechNode](https://technode.com/2026/12/15/kling-launches-4-5-preview-with-45-second-videos-and-lower-cost-draft-mode/); [aibase](https://www.aibase.com/news/32895); [Pollo](https://pollo.ai/hub/kling-4-5-overview)
- Output is 1080p final with a 480p draft mode; no 4K. — [Pollo](https://pollo.ai/zh/hub/kling-4-5-overview); [Dzine](https://www.dzine.ai/tools/kling-4-5/)
- One tester's actual files measured 1920x1072 (final) and 832x464 (draft), so slight cropping/scaling may be needed for exact 1080p. — [search extract of launch-week reviews, e.g. buildfastwithai](https://www.buildfastwithai.com/blogs/kling-4-5-review)
- Kling's page says 4.5 Preview runs exclusively in "Keyframes" mode; Omni Reference and intermediate keyframes are unavailable for this model. — [Kling feature page](https://kling.ai/feature/kling-4-5-preview)
- Inputs: text only, start frame, or start + end frame. Higgsfield says start, end, or both; the kie.ai API says an end frame alone is not supported. — [Higgsfield](https://higgsfield.ai/kling/4-5); [kie.ai](https://kie.ai/kling-4-5)
- No References mode and no video editing; images are accepted only as start/end frames. — [Higgsfield](https://higgsfield.ai/blog/kling-4-5-on-higgsfield)
- Multi-shot is prompt-driven: Kling says a multi-shot sequence can be directed entirely through text. — [Kling feature page](https://kling.ai/feature/kling-4-5-preview)
- Aspect ratio: frame-based clips follow the input image's ratio; input frames must have width:height between 2:5 and 5:2; the kie.ai text-to-video endpoint has an `aspect_ratio` parameter defaulting to auto. No explicit preset list was found. — [Higgsfield](https://higgsfield.ai/kling/4-5); [Kling feature page](https://kling.ai/feature/kling-4-5-preview); [kie.ai](https://kie.ai/kling-4-5)
- Native audio: dialogue, lip sync (more languages, accents and dialects), music and sound effects in the same generation; one source describes stereo AAC. — [TechNode](https://technode.com/2026/12/15/kling-launches-4-5-preview-with-45-second-videos-and-lower-cost-draft-mode/); [Kling blog](https://kling.ai/blog/kling45preview-is-now-live-subscribers-get-early-access); [evolink](https://evolink.ai/blog/what-is-kling-4-5)
- Access: paid subscribers on web and desktop; mobile app "coming soon"; API for selected users; free Basic plan shows "Not available yet". — [LetsDataScience](https://letsdatascience.com/news/kling-ai-launches-kling-45-preview-with-45-second-single-pas-ec953088); [CometAPI](https://www.cometapi.com/models/kling/kling-4-5/); [Kling feature page](https://kling.ai/feature/kling-4-5-preview)
- No independent benchmarks exist yet; announcements rest on company claims and creator showcases. — [LetsDataScience](https://letsdatascience.com/news/kling-ai-launches-kling-45-preview-with-45-second-single-pas-ec953088)

**Kling 4.0 (still the model for references, keyframes and 4K)**
- 3-30 s per generation; multi-shot enabled by default, model splits and paces shots itself. — [Kling 4.0 User Guide](https://kling.ai/quickstart/kling-4-model-user-guide)
- 720p, 1080p and 4K; 16:9, 9:16, 1:1, 21:9; up to 10 keyframes. — [Nereo](https://www.nereo.io/blog/kling-4-0-release-date-features)
- 10-bit HDR: some sources say "coming soon", Artlist describes it as available (off by default, not at 720p). — [Genfire](https://www.genfire.ai/kling-4); contradicted by [Artlist](https://help.artlist.io/hc/en-us/articles/40075326862237-Kling-4-0)
- Omni reference: up to 15 assets per task (up to 10 images, 5 videos, 7 elements, 3 of them buildable from video). — [Nereo](https://www.nereo.io/blog/kling-4-0-release-date-features); [kie.ai](https://kie.ai/kling-4-0)
- Keyframes: 1-10 images in playback order, each a state the clip must pass through. — [search extract, WaveSpeed/Virse guides](https://wavespeed.ai/blog/ai-guides/multi-shot-action-scenes-with-kling-4-0/)
- Storyboard reference: character design from one image, storyboard from another; tell the model not to render panel borders/labels. — [Kling 4.0 User Guide](https://kling.ai/quickstart/kling-4-model-user-guide); [Lumos guide](https://lumosaistudio.com/en/guides/kling-4-prompt-guide)
- Stereo audio with tighter lip sync than 3.0; a lighter "Flash" variant exists. — [Artlist](https://help.artlist.io/hc/en-us/articles/40075326862237-Kling-4-0); [The Decoder](https://the-decoder.com/kling-ai-drops-version-4-0-with-stereo-audio-multilingual-lip-sync-and-a-lighter-flash-variant/)
- Motion Control is not mentioned in the 4.0 announcement; it is a Kling 3.0 feature. — [Genfire](https://www.genfire.ai/kling-4); [Imageat](https://imageat.com/kling-4)

### Inferences
- For anime fights with a recurring cast, 4.5's lack of reference/elements means character identity must come from the start (and end) frame image plus text description. A practical split is 4.5 for long, audio-rich action takes and 4.0 where a fixed character sheet, 10-keyframe control or 4K matters.
- Because frame-based clips inherit the image's ratio, the start image should be made at the final delivery ratio (16:9 for YouTube, 9:16 for Shorts).

### Gaps
- No verified list of 4.5 text-to-video aspect-ratio presets, frame rate, or file-size/resolution limits for input frames.
- Video extension, standalone lip-sync tool and motion control for 4.5: no source confirmed any of them; treat as not available in the Preview.
- Whether the official 4.5 release will restore references/keyframes/4K is unknown.

## 2. Recommended prompt structure, multi-shot/timestamps, length limits, negative prompts

### Takeaway
Write the prompt as a short chronological shot list (timed blocks, one idea per shot, camera move tied to an action), with style in the first line and a Sound line at the end. There is no separate negative-prompt box; state prohibitions in plain text. The 4.5 limit is reported as 16,000 tokens.

### Cited Findings
- (4.5) Kling says the release follows shot order, perspective changes and pacing more closely; its page says to write the shots in order and indicate where to cut. — [Pollo tutorial](https://pollo.ai/hub/kling-4-5-tutorial); [Kling feature page](https://kling.ai/feature/kling-4-5-preview)
- (4.5) Timed shot syntax recommended by Replicate's model readme: `[0-8s] wide shot of ...`, `[8-17s] close-up as ...`; their test followed a five-shot, 45-second storyboard in order. — [Replicate readme](https://replicate.com/kwaivgi/kling-v4.5-preview/readme)
- (4.5) Write in on-screen order: subject and setting first, tie each camera move to an action, and say what is heard at that moment. — [MyClaw guide](https://myclaw.ai/blog/kling-4-5-prompt-guide)
- (4.5) Prompt limit: 16,000 tokens per Kling/aibase; one third party says 8,000 characters. — [aibase](https://www.aibase.com/news/32895); contradicted by [Flick](https://flick.art/blog/kling-4-5-guide)
- (4.5) Dialogue: put lines in quotes with the speaker named; a 15 s test with Spanish, Japanese and English lines came out in the right order and language. — [Replicate readme](https://replicate.com/kwaivgi/kling-v4.5-preview/readme)
- (4.5) Sound: end with a Sound line; if omitted the model chooses. Add "No music" for voices and effects only; 4.5 is reported to obey negative audio rules like "no music". — [PixelDojo](https://pixeldojo.ai/guides/kling-4-5-preview-prompting-guide); [BeatAPI comparison](https://beatapi.io/blog/kling-4-5-preview-vs-happywan)
- (4.5) Cuts: the model can cut between angles on its own. For an unbroken take write "one continuous shot with no cuts" and describe the route in order; do not mix that with separate shot instructions. — [DEV Community](https://dev.to/brianlovett/kling-45-preview-prompts-45-second-scenes-dialogue-and-480p-drafts-45l9); [OrcaRouter](https://www.orcarouter.ai/blog/kling-4-5-preview-playbook)
- (4.0) Template: each shot gets a time range plus framing, camera and action lines; 3-6 shots, each with one primary idea, a duration and a purpose. — [Lumos guide](https://lumosaistudio.com/en/guides/kling-4-prompt-guide); [Virse](https://www.virse.ai/blog/how-to-use-kling-4-0)
- (4.0) No standalone negative-prompt box; write prohibitions in the prompt (e.g. no logos, no subtitles). "Medium shot, then close-up" without forbidding cuts usually yields a hard edit. — [search extract of 4.0 guides, e.g. Lumos](https://lumosaistudio.com/en/guides/kling-4-prompt-guide)
- (3.0) Per-shot controls: duration, shot size, perspective, narrative content, camera movement. — [fal Kling 3 page](https://fal.ai/kling-3)
- (Anime, 4.5) Put the medium in the first line: "2D hand-drawn TV anime, clean ink line art, flat cel shading", plus "no 3D render". — [Vidguy](https://www.vidguy.ai/blog/how-to-make-ai-anime-with-kling-4-5)
- (Anime, general Kling) Bare "anime style" drifts to 3D; use "cel-shaded, flat color fills, hard shadows, clean ink outlines, 24fps animation feel". — [videoai.me](https://videoai.me/blog/kling-ai-anime-prompts)
- (Anime fight, 4.5) Sakuga wording used in a tested prompt: "Hand-drawn sakuga animation: clean line art, flat colour, two-tone cel shading, painted night town; on ones for every strike; smear frames, afterimages, speed lines, 2-frame black-and-white impact frames." — [Higgsfield creator test](https://higgsfield.ai/@dyyhoangaiker/blogs/is-kling-4-5-the-best-model-for-anime-8-text-to-video-tests-with-every-prompt)
- (Official, pre-4.5) Kling published an anime guide (July 2026) covering cel-shaded action, painterly backgrounds, multi-shot storyboards and native-audio lip sync. — [Kling anime prompts blog](https://kling.ai/nl/blog/kling-ai-anime-video-prompts)
- A curated set of 4.5 prompts with playable examples (anime, action) exists. — [awesome-kling-4-5-prompts](https://github.com/BeatAPI/awesome-kling-4-5-prompts)

### Inferences
- A workable fight prompt skeleton for 4.5: line 1 style/medium + "no 3D render"; line 2 characters (2-3 loud visual identifiers each) and setting; then 4-6 timed shot blocks each with framing, camera move, one action beat and its impact effect; final "Sound:" line listing impacts, whooshes, energy hum, any shouted line in quotes, and "No music" if scoring in the edit.
- Token headroom (16k) is far beyond what a 45 s shot list needs; length is not the constraint, clarity per shot is.

### Gaps
- No official Kling 4.5 prompting guide was found; I could not read Kling's own feature page or anime guide in full, so official example prompts are not quoted.
- Exact character/token cap in the Kling web UI is unconfirmed (16,000 tokens vs 8,000 characters conflict).

## 3. Does the 1080p render reproduce the draft take?

### Takeaway
Multiple launch-week sources say yes: a 480p draft can be promoted to 1080p as the same take within 14 days, keeping prompt, frames, length and aspect ratio. No source describes user-facing seed control.

### Cited Findings
- (4.5) Draft mode previews each take at 480p and finishes the chosen one in 1080p as the same take, for up to 14 days. — [Imageat](https://imageat.com/kling-4-5); [Higgsfield](https://higgsfield.ai/blog/best-ways-to-use-kling-4-5)
- (4.5) The draft keeps its prompt, frames, length and aspect ratio; promotion is by draft/asset ID, not a new render. — [search extract of launch guides, e.g. Arcads](https://www.arcads.ai/blog/kling-4-5-guide)
- (4.5) The upgrade is charged at the 1080p rate for the draft's length (on top of the draft cost). — [PixelDojo](https://pixeldojo.ai/guides/kling-4-5-preview-prompting-guide)
- (4.5) Pollo phrases it as "rerun your favourite take at 1080p". — [Pollo tutorial](https://pollo.ai/hub/kling-4-5-tutorial)

### Inferences
- Total cost of a kept take is draft rate + 1080p rate; rejected takes cost only the draft rate. Checking cuts, 3D drift and limb tangling in the draft before upgrading is the main cost lever.

### Gaps
- Not confirmed from Kling's own documentation how faithful the 1080p version is (identical motion vs "close"); no seed parameter documented. Verify with one cheap test before relying on it.

## 4. Credit costs and plan pricing

### Takeaway
Kling has not published 4.5 pricing; the only report for Kling's own site is 4 credits/s at 480p and 15 credits/s at 1080p (one creator's screenshot). Web plans run from about $8.80/month (660 credits) to Pro about $32.56 (3,000) and Premier about $80.96 (8,000). Reseller credit numbers are in different units and are not comparable.

### Cited Findings
- (4.5, Kling site) 4 credits/s at 480p draft, 15 credits/s at 1080p, as seen by a Japanese creator on the generation screen; Kling has not published pricing and it may change. — [cut.pro](https://cut.pro/en/blog/kling-4-5-preview-45-second-ai-video-2026)
- (4.5, resellers, own credit units) Higgsfield 2 / 7.75 per s; Nereo 2.75 / 10.75; Renoise 13 / 46; ImagineArt 35 / 130. — [Higgsfield](https://higgsfield.ai/blog/best-ways-to-use-kling-4-5); [Nereo](https://www.nereo.io/blog/how-to-use-kling-4-5); [Renoise](https://renoise.ai/models/kling-4-5)
- (4.0) One source: 10 credits/s at 720p, 15 credits/s at 1080p on Kling (unconfirmed against Kling's page). — [search extract of pricing guides, e.g. magichour](https://magichour.ai/blog/kling-ai-pricing)
- (3.0, official) 1080p: 12 credits/s with audio, 8 without; 720p: 9 / 6; native 4K: 30 credits/s. — [Kling 3.0 credit cost guide](https://kling.ai/blog/kling-video-3-0-credit-cost-guide)
- Plans (web, Dec 2026): Standard $6.99 first month then $8.80/month, 660 credits; Pro about $32.56, 3,000 credits; Premier 8,000 credits at $80.96 (tiers up to 38,000); top tier disputed (Ultra $159.99/26,000 vs Ultra+ about $544.99/57,000). Annual billing saves about 34%. — [search extract of pricing guides, e.g. eesel](https://www.eesel.ai/blog/kling-ai-pricing); [aiformortals](https://www.aiformortals.co/blog/kling-pricing)
- Renewal costs about 25% more per credit than promotional first-month pricing; credit packs about $1 per 66 credits; free plan 66 credits/day (4.5 not available on free). — [eesel](https://www.eesel.ai/blog/kling-ai-pricing); [Kling feature page](https://kling.ai/feature/kling-4-5-preview)
- Web vs app: iPhone App Store Standard listed at $8.79-$10.00/month and managed through Apple; the web plan is the better ongoing price. — [search extract of pricing guides, e.g. frameliq](https://www.frameliq.com/blog/kling-ai-pricing-explained)
- Discounts: no subscriber-specific 4.5 discount found on Kling. OrcaRouter mentions a promo of up to 50% off through 21 Dec 2026, unclear whether it applies to Kling's own credits. — [OrcaRouter](https://www.orcarouter.ai/blog/kling-4-5-preview-playbook)

### Inferences
- If 4/15 credits per second holds: a 45 s draft = 180 credits, 45 s at 1080p = 675 credits, a kept take (draft + upgrade) = 855 credits. Standard's 660 credits would not cover one finished 45 s clip; Pro's 3,000 covers roughly three with no retries. A 15 s fight beat costs 60 (draft) + 225 (final) = 285 credits.
- At roughly $0.011-0.015 per credit, a finished 45 s 1080p take is on the order of $9-13 before retries.

### Gaps
- No official Kling 4.5 credit table; whether audio changes the rate is unknown.
- Which plan tiers get 4.5 access (all paid vs higher tiers) not confirmed.
- The "50% off through 21 Dec" promo needs checking on Kling's pricing page.

## 5. Strengths, weaknesses and power-user practice for anime fights

### Takeaway
Early tests rate 4.5 Preview as one of the strongest current models for 2D anime action (fights, transformations, smear and impact frames), with three recurring failures: drift from 2D to 3D, character redesign across self-chosen cuts, and limb tangling in the fastest close grappling. Fixes are a hard style line, a shared key frame with loud character features, tight shot timing, and checking in draft.

### Cited Findings
- (4.5) Leads on 2D anime, fast choreography and obeying "no music"; a rival (HappyWan) leads on live-action skin, dense sets and unbroken long takes. — [BeatAPI comparison](https://beatapi.io/blog/kling-4-5-preview-vs-happywan)
- (4.5) Won the action round "decisively" in a three-model test, but not every test. — [stork.ai](https://www.stork.ai/blog/kling-45-preview-wins-on-action-not-every-test)
- (4.5) Handled anime fights, transformations, smear frames and impact frames better than other models tested; ranked #1 for animation in one arena (single leaderboard, text-to-video only). — [Higgsfield creator test](https://higgsfield.ai/@dyyhoangaiker/blogs/is-kling-4-5-the-best-model-for-anime-8-text-to-video-tests-with-every-prompt); [Higgsfield animation blog](https://higgsfield.ai/@higgsfield.studio/blogs/kling-4-5-for-animation)
- (4.5) Weakness: some 2D anime shots drift into a 3D look mid-clip; Kling drifts toward realism unless pushed. — [getimg review](https://getimg.ai/blog/kling-4-5-preview-review); [Vidguy](https://www.vidguy.ai/blog/how-to-make-ai-anime-with-kling-4-5)
- (4.5) Weakness: the model cut a fight into several shots on its own and a masked warrior's design changed between cuts, while the more distinctive design stayed on model. Fix: give both fighters loud features or start from a key frame containing both; start every shot from a key frame of the same design. — [Vidguy](https://www.vidguy.ai/blog/how-to-make-ai-anime-with-kling-4-5)
- (4.5) Weakness: in the fastest grappling, around the 8 s mark, limbs and uniforms tangle and morph slightly. — [getimg review](https://getimg.ai/blog/kling-4-5-preview-review)
- (4.5) Without constraints the model padded time with slow motion, posing and a 3 s hold at the end; a last shot longer than 2.5 s, or words like "away"/"opposite rooftops", made it pull back and slow down. — [Higgsfield creator test](https://higgsfield.ai/@dyyhoangaiker/blogs/is-kling-4-5-the-best-model-for-anime-8-text-to-video-tests-with-every-prompt)
- (4.5) Removing 4.0's 15-item omni reference hurts cast consistency. — [BeatAPI](https://beatapi.io/blog/what-is-kling-4-5-preview)
- (4.5) Lip sync usable for short exchanges in English/Japanese/Spanish; slips on long speeches and overlapping dialogue (vendor-run review). — [OrcaRouter](https://www.orcarouter.ai/blog/kling-4-5-preview-playbook)
- (4.5) Workflow: draft at 480p, check cuts and motion, then upgrade the best take. — [Pollo tutorial](https://pollo.ai/hub/kling-4-5-tutorial); [DEV Community](https://dev.to/brianlovett/kling-45-preview-prompts-45-second-scenes-dialogue-and-480p-drafts-45l9)
- (General Kling) Example fight cues: handheld camera feel, fast motion blur, intense expressions; rainy alley, water splashes, slow-motion kicks. — [Elser](https://www.elser.ai/blog/kling-ai-prompts-guide-25-cinematic-prompts-that-actually-work-in-2026)

### Inferences
- Favour weapon/energy exchanges at arm's length or greater, with clear silhouettes, over clinch grappling; keep each fast exchange short and cut before the roughly 8 s tangle point.
- Keep the final shot short (under about 2.5 s) and end on an impact or pose to avoid the pull-back/slow-down ending.
- Give each shot explicit pace words ("full speed, no slow motion") unless slow motion is wanted, and budget one deliberate slow-motion beat rather than letting the model choose.
- Image-first (generate the two-character key frame in Kling Image 4.0 or another image model, then use it as start frame) is the only identity anchor 4.5 offers. Longer sequences are best built as several 10-20 s clips sharing key frames, with the previous clip's last frame as the next start frame.
- Restating the style line in every shot block is a reasonable guard against 3D drift (inference, not tested in sources).

### Gaps
- No Reddit power-user threads on 4.5 surfaced (model is three days old); all practice notes are from vendor blogs and individual creators.
- No source tested energy/power VFX (beams, domain-style environments, elemental effects) systematically, or measured audio SFX quality for impacts.
- No tested camera-vocabulary list specific to 4.5.

## 6. Content rules: violence, blood, copyrighted characters

### Takeaway
Kling's Community Guidelines prohibit glorifying violence and unauthorised use of others' content; third-party guides report the filter in practice rejects gore wording and named franchise characters. Stylised combat with original characters and no explicit gore is the safe zone.

### Cited Findings
- Official: prohibits inciting, promoting or glorifying violence, or violent content that could cause injury or death or threaten public safety; bars copying, adapting or disseminating content owned by others without authorisation. — [Kling Community Guidelines](https://kling.ai/docs/community-policy)
- Third party: prompts naming a copyrighted character are refused or produce something deliberately generic; remove names of real people, characters and brands. — [vdobloom](https://vdobloom.com/blog/kling-prompt-rejected-fix/); [goenhance](https://www.goenhance.ai/blog/kling-ai-censorship)
- Third party: words such as "bloody" and "attack" are likely triggers; rejections also apply to uploaded images; error messages are generic. — [vdobloom](https://vdobloom.com/blog/kling-prompt-rejected-fix/)
- Third party: extreme violence, gore and graphic scenes are strictly forbidden. — [magiclight](https://magiclight.ai/academy/kling-ai-censorship/)

### Inferences
- Describe fights in choreography and effect terms (strike, parry, clash, shockwave, sparks, dust, cracked ground, torn sleeve) rather than injury terms (blood, kill, stab, wound); show damage as energy, debris and clothing wear.
- Name the look, not the franchise: describe studio-style traits (e.g. thick ink lines, painterly effects, digital compositing glow) and use original character designs. Naming Fate, Jujutsu Kaisen, Demon Slayer or Naruto characters risks a block and, for a monetised YouTube channel, a copyright problem independent of Kling's filter.

### Gaps
- No source documents 4.5-specific moderation behaviour or a published banned-word list; reported trigger words are anecdotal.
- Whether naming a studio or series as a style reference (not a character) is blocked was not established.
