---
name: kling-shot
description: Turn the owner's plain description of a shot into a prompt for Kling 4.5 Preview (Draft mode, used by hand in the Kling app), in the look of the dystopia channel ("Os Girassóis" and the other worlds). Use when the owner describes a shot, asks for a Kling prompt, says a Kling result did not match, or invokes /kling-shot <description>.
---

# kling-shot

The owner describes a shot in their own words (often dictated, loosely). Return a prompt they can paste into
the Kling app, plus the settings to choose. They generate by hand; Kling has no API on their plan.

## Before writing
1. Read `docs/kling/PROMPT_LOG.md`: what has worked and failed with this model so far. It outranks this file.
2. Read the world's section in `docs/survival/ANTHOLOGY.md` for the creature, world and character lines.
3. If the description holds more than one camera position, it is more than one shot: split it and say so.
4. Ask a question only if the shot cannot be written without the answer. Otherwise decide and note the choice.

## Rules for Kling 4.5 (from third-party guides, Dec 2026; corrected by our own log)
- **Settings are not prompt text.** Duration, aspect ratio and resolution written in the prompt are ignored:
  give them as settings (9:16, Draft, seconds). Image-to-video takes its aspect ratio from the image.
- **One camera move per shot**, named with its pace and its start and end ("slow push-in from the rooftops
  to street level"). Never "static" plus a move. Two moves give drifting, confused output: make two shots.
- **Timed beats.** Write the action as time ranges that add up to the duration. One main action per range,
  and say how the range ends so the next one starts from there. 5 s = 2 beats, 10 s = 3 or 4 beats.
- **Length matches duration.** A 5 s shot is 3 to 5 short sentences. Long prompts for short clips get ignored
  in parts. Describe a subject once, in the header, not in every beat.
- **Concrete nouns, not moods.** Write what the camera sees ("grey skin split by dark roots") rather than
  "terrifying" or "eerie". Counted and physical details beat adjectives.
- **Continuous takes:** if the shot must not cut, write "One continuous shot, no cuts."
- **Sound goes last**, as its own line: ambience, key effects, creature sounds. Always end it with
  "No music. No speech." (narration and music are added in our edit).
- **Avoid line** last of all: short, only what actually went wrong before or is a real risk.
- **Image-to-video:** the picture already fixes subject, outfit and place. Spend the words on what changes:
  motion, camera path, sound. Do not re-describe the frame.
- **Fast motion:** state speed physically ("sprinting at full speed", "heads snap left in one frame"), keep
  the beat short, and pin what stays still.

## Template
```
[LOOK] one line: realistic, cinematic film look + lens/light + palette.
[SUBJECT/PLACE] who and where, once, concrete.
0-Xs: [shot size], [the ONE camera move]. [one action]. [how it ends].
X-Ys: [next action]. [how it ends].
Sound: [ambience], [effects], [creature]. No music. No speech.
Avoid: [short list].
```
The bracketed labels are not written in the prompt; the time ranges and "Sound:" and "Avoid:" are.

## House look (dystopia channel)
- Look line: "Realistic live-action film still in motion, shot on 35mm, harsh natural light, muted colours
  with vivid yellow petals, fine film grain."
- Mature and graphic, never gory: decay, roots bursting through skin, flowers forced out of eye sockets,
  dark sap instead of blood. No blood, no dismemberment.
- Describe the look in plain words. Do not put titles of films, series, games or studios in prompts.
- Dynamic camera: handheld tracking, low angles, drone dives, body-mounted rigs, foreground crossings.
- No readable text, signs, flags or landmarks (the same video serves every language). Nobody speaks.
- Caio is never described from scratch when his face is clear: that shot starts from a frame of a Kling
  clip that already contains him (`docs/survival/caio/caio_kling_ref.jpg` or a saved last frame).

## Output format (always)
1. **Settings:** mode (text-to-video or image-to-video and which frame), 9:16, Draft, seconds, credits (2/s).
2. **Prompt:** one code block, ready to paste.
3. **Check when it comes back:** 2 or 3 things to look for.
4. If the description was split into several shots: one block per shot, in order, and how they join in the edit.
Keep the whole answer short. No explanation of prompt theory unless asked.

## After each result
When the owner uploads a clip or says what was wrong, add a line to `docs/kling/PROMPT_LOG.md`
(date, shot, what the prompt asked, what came out, the fix), then rewrite the prompt changing one thing at a
time so we learn which change helped.
