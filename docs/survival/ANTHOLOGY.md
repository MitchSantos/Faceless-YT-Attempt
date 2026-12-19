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

## World 1: "Os Girassóis" / "The Sunflowers" (running story, set in a big city)
Look: realistic, cinematic (owner's decision, Dec 18). Not the ink-noir look of the earlier stills.
- The infected are driven by a plant growing through them. It feeds on sunlight. By day they are fast and
  they all turn their faces to follow the sun, like a field of sunflowers. That image is the series' signature.
- In the dark they stop: standing, rooted, eyes open. Humanity now lives at night and hides in dark places
  by day. Sunrise is the deadline in every episode. Clouds slow them. Strong lamps wake the ones nearby.
- Creature design (owner's direction, Dec 19; our own design, never name another show or game in a prompt):
  thin dark roots spread under the skin from the neck up across the face like veins; yellow petals bloom out
  of the eye sockets, so each face carries two small sunflowers instead of eyes; leaves and shoots in the
  hair, moss and vines on the clothes. In sunlight the flowers are wide open and the body is fast and violent.
  In the dark the petals close into tight buds and the body stands still. Under a full moon they half open.
  Body horror without blood: unsettling and strangely beautiful, never gory.
- World look: months after the outbreak the city is overrun by plants. Vines over buildings, trees through
  car roofs, roots splitting the asphalt, flowers in every crack, wrecked and abandoned streets.
- Camera language: dynamic. Handheld tracking, low angles, fast drone dives, whip pans, something crossing
  the foreground. Avoid static, centred, walking-toward-camera shots.
- Protagonist (proposal, to be confirmed): Caio, 24, a delivery rider who knows every street of the city.
  Strong, athletic, short dark hair, a small scar through the left eyebrow, olive bomber jacket over a white
  T-shirt, dark jeans, a plain grey courier backpack (no logos). Calm under pressure, talks little.
- Arc (each episode still stands alone):
  1. "Meio-dia" / "Noon": a packed square at midday. It starts. Caio runs, and ends up in a metro
     station as the power dies. The ones chasing him stop at the edge of the dark. He does not know why.
  2. "A primeira noite" / "First night": he comes up after sunset. The streets are full of people standing
     still, all facing east. Waiting.
  3. "Ela" / "Her": a second survivor, already living by the rule he has not understood yet.
  4. "Nuvens" / "Clouds": a storm day makes people careless. The sun comes out for forty seconds.
  5. "Lua cheia" / "Full moon": they go out as always. The figures are swaying. One takes a step.
     (Moonlight is reflected sunlight, far weaker: they move slowly, but they move.)
  6. "A lâmpada" / "The lamp": someone is running grow lamps in a cellar. Why keep them awake?
- Planted details to use later: sunflowers in a flower stall in episode 1; a street dog that never barks
  at night; a wall calendar with the moon phases circled.

### Episode 1 story card: "Meio-dia" / "Noon"
- Who: Caio, on a delivery, crossing the busiest square in the city. Where/when: 12:00, full sun.
- The rule (not explained yet): they need light.
- Goal: get out of the open. The turn: the only way out is down, into a metro station going dark.
- Last line: "They stopped where the light stopped. He would spend the night working out why."
- Narration (EN, about 85 words): "At noon, the square was full. At 12:01, a man by the fountain turned
  his face up to the sun and did not look away. Then a woman. Then forty people. Caio was halfway across
  when the first one ran at him. He did not fight. He ran: past the flower stall, down the metro stairs,
  as the lights below went out one by one. He stopped in the dark, out of breath. Behind him, on the
  stairs, they stood in the last strip of sunlight. They stopped where the light stopped. He would spend
  the night working out why."

## World 2: "Depois do clarão" / "After the Flash" (one-offs and short runs)
Years after the bombs. A sealed shelter, rationed air, rules painted on walls, the surface unknown.
Situations: the door counter says the shelter was opened once from outside; the radio answers back with
your own voice; the water filter needs a part that only exists above.

## World 3: "Estrada Seca" / "Dry Road" (one-offs)
Desert highways, fuel as money, patched vehicles, convoys. Situations: a trade that is too generous; a
map with a town nobody remembers; the engine noise that follows at the same distance all night.

## World 4: "Sozinho" / "Alone" (one-offs)
One person, one place, long after everyone left: a flooded city, a mountain station, a ship, a lighthouse
(Elias the keeper and his dog Nemo from the earlier tests can live here).
Situations: fresh footprints; a light in a window across the water; a clock that someone keeps winding.

## How an episode is made (shot like a film, cut here)
1. Story card + shot list. Shots are separate pieces, not one continuous take: hero shots, shots with no hero
   (the infected alone, a horde facing the sun), aerials of the city, close details. Mix them in the edit.
2. The owner generates each shot in Kling (4.5 Draft, 9:16) with Kling's own sound on: ambience, the
   infected, effects that match the picture. No speech and no music from Kling.
3. Each clip is uploaded here. `tools/kling/chain.py add` saves its last frame for a shot that must continue
   the action (use at most 2 or 3 in a row; long chains lose the face and the quality).
4. Reusable b-roll goes in a library (`episodes_kling/_broll/`): aerials, hordes, empty streets, sunrise,
   sunset. One good aerial can serve several episodes.
5. `tools/kling/edit.py EPISODE` cuts it from `edit.json`: trims, cuts, fades, dips to black, each clip's own
   sound at a chosen level, then narration (ElevenLabs) and music (Suno or Mureka, made by the owner) on top,
   with the music lowered automatically under the voice. Never over 45 s. Captions come from the narration.
6. Music: instrumental only, no vocals; one theme per world so the series is recognisable by ear.
