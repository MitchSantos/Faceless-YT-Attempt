# Reference: @cannonanimates (look + format target)

Studied from the channel's Shorts list, cover frames and YouTube's auto-frames (Dec 2026). The images are not stored in the repo.

## Format
- **Narrated high-concept story Shorts**, not skits. Every title is a premise:
  - "In This Town, Everyone Gets One Rule"
  - "The Kid Who Could Give Himself Any Power"
  - "The Boy Whose Shadow Was Alive"
  - "Everything He Drew Became Real"
- A narrator tells the story ("Ever since Brody was a kid..."), with occasional character lines. Endings are twists or emotional turns.
- **Multi-part series** ("The World Where Spirit Beasts Determine Power, Part 1–4"), plus long-form compilations of the Shorts.
- **Captions:** bold white, centred in the middle of the frame, with one keyword per line coloured (purple, red, blue). Some lines are one word at a time.

## Look
- **Avatars:** blocky R6 bodies with a rounded, cylinder-like head (not a cube). Faces are simple drawn decals (dot eyes, smiles, a "chill" smirk, sleepy). Detailed hair meshes (anime spikes, long hair), printed 2D clothing textures, accessories (crowns, horns, ears).
- **Sets:** full, detailed spaces, with no empty lawns:
  - suburban houses with fences and lamp posts
  - parks with swings
  - furnished interiors with ceiling lights
  - throne rooms
  - pine forests
  - mountains in the distance
- **Light:** bright, soft daylight, a realistic cloudy sky, bloom, shallow depth of field on close-ups.
- **VFX:** glowing auras and rings, light rays, sparkles, energy bursts. Power reveals are the money shots.
- **Camera:** mostly close-ups and mediums. Hero low angles for power moments, top-down for comedy.

## Gap to our renderer (what to build to get close)
1. **Avatar:** rounded head with decal faces (an expression set), hair meshes, clothing textures, accessories.
2. **Sets:** CC0 building, furniture and nature kits (Kenney, Quaternius), plus several locations.
3. **Sky and light:** CC0 HDRI skies (Poly Haven), bloom/glare, warmer key light.
4. **VFX:** aura and ring shaders, sparkles, light beams, a power-up flash.
5. **Writer:** a narrated-story mode ("In this world..."), series arcs and twist endings, with captions styled the same way.

## Progress: avatar v2 (style "roblox")
- `tools/animation/avatar.py`: block avatars with R6-style proportions, a rounded cylinder head, Pillow-drawn decal faces (blink, talk and brows still animate), hair domes plus spikes/tufts/long hair, printed shirts (hoodie, leaf tee, overalls, apron), and per-character extras.
- Enable with `CUBO_STYLE=roblox` (or `B.set_style("roblox")`). The director builds `avatar.Avatar` instead of `Character`.
- Look: a blue game sky down to the horizon, a brighter sun, and the Standard view transform (no filmic desaturation).
- Still to do: narrated-story writer mode, caption style.

## Progress: sets v1
- `tools/animation/sets.py` builds every set from parts in code: boxes, cylinders, slanted-box roofs, decal signs. Tiling textures (brick, planks, pavers, cobble, grass, dirt, static) are drawn by Pillow and cached in `assets/textures/` (gitignored). Nothing is downloaded, so there are no licences to track.
- Sets (canon places from the series bible):
  - `square`: Bento's shop "MERCADO DO BENTO", fountain, houses, lamps, bench, mosaic
  - `workshop`: Pip's, interior, with gears that turn all episode, a blueprint, the robot, a workbench
  - `edge`: golden hour, cliff, sea of clouds, far islands, the Tall Tree lookout
  - `glitch`: grey world, holes, floating tumbling cubes, a flickering cyan rift
- `tools/animation/setlist.py` is the bpy-free registry (descriptions and named places). The writer picks `set` (schema field), the stager gets the set's places, the timeline validates walks/hops against them, the director builds the set.
- Every set keeps the same acting area around the origin and an open front, so the speaker slots and camera logic work unchanged.
- Default style is now `roblox`. Old timelines without `set` build the square.

## Progress: glow and effects v1
- **Bloom:** compositor glare, set by `vfx.bloom()` in every director build. The threshold sits above the sky, so only lights and effects glow. It runs on the CPU compositor, because the GPU one needs EGL, which headless machines lack.
- **`tools/animation/vfx.py`:**
  - effects: `aura` (follows a character: rim-lit shells, a ground ring, rising motes, coloured light), `beam` (a pillar of light from the sky), `sparkles`, `ring` (shockwave), `hit` (spiky spark), `dust`, and `flash` (a card on every camera, hidden except during the flash)
  - every effect has its own fading glow material
- **Acts** for the stager: `aura|beam|sparkle|ring` (arg = gold|cyan|pink|green|purple|red|white, plus dur) and `flash`. Auto sounds: `power-up` and `sparkle` (synthesised, CC0), whoosh, stinger hit.
- **Automatic effects:** a pop gets a ring, sparkles and a hit spark; a fall gets dust and a gold hit; a jump landing gets dust.
- Effects are built after the cameras are placed, so the glowing shells never block the camera clearance ray-casts.
- **Lesson:** a "before" keyframe less than one frame early lands on the same frame and overwrites the start key, so the effect shows from frame 1. `vfx.PRE` is 2.5 frames.
- **Fixed an old bug:** `arms_up` and `shrug` rotated the arms around their own length, so they never moved visibly. They now swing out on Y.

## Progress: narrated story mode + reference captions
- **Story mode:**
  - `python -m tools.gauntlet.make "<premise>" --mode story`
  - continue a series with `--part-of scripts/<previous-part>`: the writer gets every earlier part, links them through `previous_part`, and writes the next part
- **Writer:** `prompts/writer_cubopolis_story.md`
  - the premise line is the hook
  - one kid, one want, three turns
  - the narrator says what happens; faces and 2–5 character lines carry the feeling
  - endings are a twist or a cliffhanger
  - each beat has a `keyword` for the captions
- **Reviewer:** `prompts/story_reviewer.md`, the same quote-or-void rules as the comedy editor. The panel judges "grabbed" moments and "would watch part 2".
- **Gates:**
  - 28–58 s runtime; the hook is the premise line (≤10 words, ≤4.2 s)
  - the ending must be a twist or a cliffhanger
  - fails if there is no narration; warns on fewer than 2 character lines
- **Narrator:** `narrator` in `series/voices.json` (Bane "Storyteller", a Brazilian library voice; candidates are in `renders/narrator_sampler.mp3`). The narrator has no body: no set slot and no lip-sync. Narration is cut into a new angle about every 2 s, always on a word; the first cut lands by 1.6 s.
- **Captions** (`assemble.ass_story`, the default):
  - big bold white Inter Black with a heavy outline, centred at 60 % height
  - 1–3 words per chunk, with a pop-in
  - one coloured word per chunk: the beat's keyword, else its strongest content word; the palette rotates through yellow, cyan, pink, green and purple
  - the old karaoke style is still available with `"captions": "karaoke"` in the timeline
