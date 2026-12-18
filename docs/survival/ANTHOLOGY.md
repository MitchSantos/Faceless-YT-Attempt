# Dystopia channel: anthology bible (Dec 18, 2026)

Made with Kling by hand in the owner's app (draft quality is accepted for posting), finished by our tools.
Not for kids. Tense, not gory. Our own worlds, characters and creatures; nothing from any film or game.

## The channel in one line
Short survival situations in broken worlds. Some worlds come back as a running story, some are one-offs.
Never two episodes of the same world in a row once there are three worlds running.

## Episode rules
- Length: 30 to 45 s. Never over 45. About 2.3 narrated words per second, so 95 words at most.
- One situation, one decision, one turn. A viewer who has seen nothing else must follow it.
- Structure: (1) 0-3 s: an image that breaks a rule of normal life + one line. (2) the world's rule, shown.
  (3) the survivor's goal tonight. (4) it goes wrong or a detail does not fit. (5) the turn. (6) the open end.
- Open end: stop on a question the story raises, in the story's own voice. Never "watch the next video",
  "part 2", "follow". The viewer should want to go and look for more by themselves.
- Coherence check before any generation: the story card (who, where, the rule, the goal, the turn, the last
  line) must read as a complete tiny story to someone who knows nothing.

## Rewatch tools (add ONE at a time, in this order)
1. Open endings (from episode 1).
2. The planted detail: something visible in the first 5 s that the ending explains (from the 4th upload).
3. The loop: the last line leads back into the first image (occasionally, once 1 and 2 are working).
Never all three in one episode.

## World 1: "Os Girassóis" / "The Sunflowers" (running story)
- The infected are driven by a plant growing through them. It feeds on sunlight. By day they are fast and
  they all turn their faces to follow the sun, like a field of sunflowers. That image is the series' signature.
- In the dark they stop: standing, rooted, eyes open. Humanity now lives at night and hides in dark places
  by day. Sunrise is the deadline in every episode. Clouds slow them. Strong lamps wake the ones nearby.
- Survivor: Elias, a lighthouse keeper (beanie, mustard raincoat, grey beard) and his dog Nemo (grey, one white
  ear, red collar). Irony at the core: a man whose job was to keep a light on must now keep it off.
- Arc (each episode still stands alone):
  1. "Blackout rules": Elias paints the last window black before dawn. We learn the rule by watching him.
  2. "The field": crossing a road at night between hundreds of standing figures. Nemo growls at one.
  3. "Clouds": a storm day makes people careless. The sun comes out for forty seconds.
  4. "Full moon": Elias goes out as always. The figures are swaying. One takes a step. He looks up.
     (Moonlight is reflected sunlight, far weaker: they move slowly, but they move.)
  5. "The lamp": someone has been running grow lamps in a cellar. Why would anyone keep them awake?
  6. "The lighthouse": the only light for miles could draw every one of them away from a town. Or to him.
- Planted details to use later: sunflower seeds in Elias's pocket; Nemo never barks at night; a calendar
  with moon phases crossed out by someone who lived there before.

## World 2: "Depois do clarão" / "After the Flash" (one-offs and short runs)
Years after the bombs. A sealed shelter, rationed air, rules painted on walls, the surface unknown.
Situations: the door counter says the shelter was opened once from outside; the radio answers back with
your own voice; the water filter needs a part that only exists above.

## World 3: "Estrada Seca" / "Dry Road" (one-offs)
Desert highways, fuel as money, patched vehicles, convoys. Situations: a trade that is too generous; a
map with a town nobody remembers; the engine noise that follows at the same distance all night.

## World 4: "Sozinho" / "Alone" (one-offs)
One person, one place, long after everyone left: a flooded city, a mountain station, a ship.
Situations: fresh footprints; a light in a window across the water; a clock that someone keeps winding.

## How an episode is made (the chain)
1. Story card + shot list (5 to 7 shots of 5 to 10 s). Each shot: prompt, camera, what must stay the same.
2. Start frame for shot 1: an image of the character from the reference sheet (always use the reference).
3. Generate shot 1 in Kling (draft mode). Upload it here.
4. `python tools/kling/chain.py add EPISODE clip.mp4` saves its LAST FRAME and the running length.
   The next shot starts from that frame, so the action continues. The tool flags a join that jumps.
5. Chain at most 2 or 3 shots from last frames, then start the next scene from a fresh reference image
   (`--cut`): long chains slowly lose the character's face and the image quality.
6. `chain.py build` joins everything (1080x1920, never over 45 s). Then narration, captions, sound.
