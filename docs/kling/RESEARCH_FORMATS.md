# What to make with Kling (research, Dec 18, 2026)

Decision: Kling is used by hand in the owner's app (their plan has no API). Claude writes prompts and does
review, captions, sound and packaging. Source quality: most pages found are tool-vendor blogs; numbers from
them are unverified unless a news outlet is named.

## What the models offer (third-party descriptions; check the app for what the plan actually shows)
- Kling 3.0: multi-shot storyboard (up to 6 shots in a 15 s clip), native audio and dialogue, better character
  consistency. 3.0 Omni and O1 accept reference inputs ("Elements": a reusable character built from 2 to 4
  images, optionally with a voice).
- Kling 4.0 (Oct 2026): single takes up to 30 s, up to 10 keyframes, "Omni Reference" with many inputs
  (character sheet, video, voice), stereo audio with dialogue, steadier fast motion (fights). Specs conflict
  between sites.
- Kling's own guidance: words alone do not lock a character; build an element once and reuse it per scene.
- Strengths reviewers repeat: realistic motion, physics, camera moves, animating a still image.
  Weaknesses: long-form, no built-in editing, prompt craft takes practice, slow generations.

## Formats that have worked for AI video
- Serialized micro-drama with recurring characters: "Fruit Love Island" (TikTok, March 2026) averaged over
  10M views per episode (Wall Street Journal, via Wikipedia), 2 to 4 minute episodes, about 3 hours each to make.
  TikTok later removed episodes and a creator accused it of copying her series: originality matters.
- Absurd character memes ("Italian brainrot"), hypnotic loops, transformation reveals, POV recreations,
  horror narration, faceless storytelling (vendor lists, unverified numbers).
- Zombie content: individual POV shorts and AI short films exist (Veo "Z" chase, "DEAD ZONE"), plus a
  "zombie love story" effect trend. No established recurring AI zombie story series was found: open space.

## Platform risk
- YouTube (July 2026 clarification): AI is allowed; channels of generic/repetitive videos, off-putting or
  distressing content, or AI personas on sensitive topics lose monetization, channel-wide.
  For us: every episode needs its own story (not a template), and the zombie series stays tense, not gory.

## Recommendation
The zombie/survival story is the best fit for Kling: it needs organic motion, mood and a recurring character,
which is what Kling does well and our code-built animation did badly. Plan:
1. Character elements for Elias (keeper) and Nemo (dog) from our ink-noir stills (docs/survival).
2. Episodes of 30 to 45 s built from 5 to 10 s beats, one story beat each, ending on a cliffhanger.
3. Narration in a designed voice (PT-BR and EN channels), Kling's own audio for ambience and effects.
4. First test: 3 shots of the same character in 3 places, to see whether the element holds.
