# Survival-story channel: style study

Studied from a phone screen recording of two Shorts by a small zombie-survival channel (Part 5 of a fire-tower story and Part 1 of a subway outbreak story), Dec 2026. Their own zombie stories are what get their views; their earlier nostalgia Shorts reused other people's cartoons, which we never do.

## What the format is

- **Serialized story in Shorts.** Part 1, 2, 3... each ~60-75 s, each ending on a cliffhanger line. The last part of a season is a trailer that sends people to a 3-6 min long-form compilation ("click the link below to watch the full video").
- **One recurring hero plus a companion** (a ranger and his dog). The companion carries mystery ("the dog wasn't normal").
- **Narration is the whole show.** Deep, calm, documentary male voice, ~2.3 words/s with real pauses. Third person, past tense.

## Writing pattern (subway episode, 70 s)

1. Cold open with an exact time: "At 11:14 PM, every phone in the subway screamed at once." + phones ringing SFX.
2. Time jump card: "Ten seconds later..."
3. Short in-world voices (dispatch radio: "Stop at next station. Evacuate.").
4. The hero's one decision, stated with stakes: "Cole didn't stop, and that single choice kept 40 people alive."
5. A world "fact" that makes it feel real: "50 feet under downtown, you have no idea what's happening on the sidewalk above."
6. The reveal, held back with a pause: "...weren't trying to escape. [pause] They were hunting."
7. A rule of the world that sets up the danger: "Stopping the train opens all 12 doors at once."
8. Cliffhanger line + scream: "One mistake and a steel fortress turns into a slaughterhouse."

## Visual pattern

- **Still images with slow motion** (push-ins, pans), a new image about every 2-3 s; soft crossfades or pushes between related images, hard cuts on scares.
- **Character style:** simple round-headed cartoon people (dot eyes, thick brows) on detailed, painted, dark backgrounds. Contrast between cute characters and grim worlds is the hook.
- **Diegetic UI graphics** do a lot of the storytelling: a phone showing EMERGENCY ALERT, a train schematic "TRAIN 7: MOVING / PASSENGERS", a city map with "?" and "SURFACE STATUS: UNKNOWN", a depth gauge "50 FT", a panel "CAR 6: INTERCOM", a warning sign "THIRD RAIL: LIVE / ALL DOORS: LOCKED".
- **Desaturated / blurred frames** for flashbacks and dread; heavy vignettes; silhouettes with glowing eyes; warm lamp light against blue-grey dark.
- **Captions:** 2-3 words at a time, bold condensed caps, white with the key word in yellow, centred low-middle. Typewriter text on black for the final line.
- **Covers:** gritty big type, "PART 2 / DEAD RAIL", red for endings.

## Sound

Constant ambience bed (rumble, wind), SFX on every beat (phones, gun cock, gunshot, screams, doors), music low under narration, a hit or silence before the reveal line.

## Our version (rules)

- Our own hero, companion, world and monsters. No other show's or game's designs, names or logos.
- Horror for teens/adults: NOT made for kids, separate channel from Cubópolis. Scary, not gory: no blood close-ups.
- Images: one fixed character sheet per recurring character, reused as reference in every image.
- Pipeline reuse: ElevenLabs narration + STT listen-back, word captions (restyle: yellow keyword), loudnorm. New: story bible with season arcs, image-shot list writer, Ken Burns motion + UI-graphic overlays made in code (sharp text, no AI-garbled letters), SFX bed.

## Status: PINNED (Dec 18, 2026)

On hold by the owner's call while Cubópolis gets fixed. Decided so far: both English and Brazilian Portuguese, as two separate channels sharing the same images. Season not picked yet (candidates: The Lighthouse / O Farol, Station Zero / Estação Zero, Zero Score / Nota Zero).

## Art style test v1 (Dec 18, 2026)

`style_sheet_v1.jpg`: same 3 scenes, same seeds, 6 styles, Qwen-Image (Apache-2.0) on the farm, $0.52 for 18 images.
FLUX.1-schnell is now gated on Hugging Face (needs a login), so it was dropped.

- A round cartoon: off-model (the keeper turns into a blob, extra figures appear). Weakest.
- B ink noir: consistent keeper and dog in all shots, readable at phone size, flat graphic look hides AI tells. Strong.
- C painted cinematic: prettiest but the most "generic AI image" look.
- D paper cutout: most distinctive; the shore shot is the best image on the sheet.
- E clay stop-motion: charming, maybe too cute for horror; the tower shot invented extra clay people.
- F low-poly retro: style only half-applied (reads as painted).
Shortlist: B and D. Waiting on the owner's pick.

## Decision: style B (ink noir), Dec 18, 2026

Owner picked B. Consistency test v1 (`consistency_v1.jpg`, 10 shots, prompt-only identity, $0.35):
- Keeper holds well: same beanie, mustard raincoat, grey sweater, beard in all 10. Face age drifts a little (10 looks younger).
- Dog: grey + red collar every time, but the white ear and breed drift (06 looks like a husky).
- Weak: framing. The model defaults to a centred full-body pose; close-up (01), bracing the door (06) and the
  monster-hand-at-window (07) didn't come out as asked. Two shots (04, 05) drifted to a cream paper border.
Next: stronger camera/pose wording; if that isn't enough, a reference-image edit model (Qwen-Image-Edit, Apache-2.0)
to place the same keeper sheet into each shot.
