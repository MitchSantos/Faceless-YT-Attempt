# Nightmare Minutes: look decisions

Channel: Nightmare Minutes (folklore survival horror, general audience, no gore).
Frames: `tools/horror/style_frames.py`; grading looks: `tools/horror/post.py`.

## Grading looks (owner, Dec 21, 2026)
- `cine`, `dusk`, `vhs`: approved. They are presets, picked per episode to fit the story.
- `ink` (noir): the owner's least favourite. Use it only when the theme calls for it, for example
  an old-legend flashback or a story told as a woodcut or ink tale. Never as the default.
- The owner cares more about world detail (set dressing, props, environment) than the colour filter.
  Spend effort on the scene, not the grade.

## Owner's decisions, Dec 21, 2026 (after EP01 "The Fourth Lantern")
- The look and format of EP01 are approved ("It looks really good").
- Other filters and colour themes are welcome when the story asks for them. EP02 uses `amber` (lantern light, teal shadows).
- More world detail is always welcome.
- Mix decision videos in with the told stories, and get the rewind effect right.
- No weird clipping of models, on any channel.

## Decision videos (tools/horror/dstage.py)
1. First-person view. The picture freezes on a choice: two options, five seconds, ticking, a heartbeat.
2. The wrong option plays first. You are caught: cut to black before anything happens. No gore.
3. Rewind, like a real VCR with the picture on: the footage that was just seen runs backwards on an eased curve, colour mostly gone,
   three rolling noise bars with the picture leaning after each, bands from slightly different moments, noise at the bottom edge,
   the counter running down. Sound: clunk, whirr, the scene's own audio backwards, clunk.
   It must land on exactly the frame of the choice, in full colour. Steps, lantern swing and noise continue from that frame.
4. The same card again: the wrong option struck out, then the right one lit, while the narrator says why.
5. Two decisions per video. The rule must come from the real legend: check it in more than one source before writing.
6. About 90 seconds. The last ten seconds turn the story once more.

## Clipping (every channel)
- Little Lamb: `python3 tools/ci/clipcheck.py tools/lamb/eps/<slug>.py` must be clean before a render is queued. The stage keeps people
  apart, stops hands at surfaces, and keeps feet out of hills, rocks and walls.
- Decision stories: `python3 tools/horror/clip.py <slug>`.

## Checks on Modal
- Stills: 24 frames cost about 5 cents. Never preview a whole film there: 95 seconds cost more than a dollar. Render only the stretch in doubt.
