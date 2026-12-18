# CuboLab: format menu (research, Dec 18, 2026)

Goal: one recognisable world (the blocky iso world, same cast, same look) but several recipes, so the channel never
becomes one repeated template and reaches different kinds of viewers.

## Who does what (reference channels)

| Channel | Format | Voice? | Why it works | Source |
|---|---|---|---|---|
| Zack D. Films | 3D "what happens if..." shorts (body, accidents, odd facts), ~30 s | Narrated, fast | Curiosity gap held to the last second; ~29–30M subs, ~81B views since 2021 | vidIQ, Modash |
| thachdv.it (the reel you sent) | Isometric system animations, counters, recap list | No voice, music + text | Saves: people keep it as a reference | your recording |
| Kurzgesagt | Flat 2D science explainers | Narrated, calm | Beautiful, trustworthy; ~25M subs | Wikipedia, ytstats |
| MetaBallStudios | 3D size comparisons (animals, buildings, vehicles) | No voice | Works in every language; ~1.9M subs | TV Tropes, youtubers.me |
| Primer | Blob simulations (evolution, games), built in Blender with code | Narrated | "We ran the experiment": real results, not opinions | GitHub (primer code) |
| Branch Education | Accurate 3D teardowns of how devices work | Narrated | Depth, accuracy | brancheducation |
| Você Sabia? (BR) | Fast curiosity facts | Narrated, energetic | ~47M subs: Brazil loves a voice with personality | suaimprensa |
| Ciência Todo Dia (BR) | Physics "pills" in Shorts | Narrated, host | Trusted host, short format | tesify |

Not verified: claims that AI voices cut retention (a "35% drop" figure is only quoted in vendor blogs). Our own
experience agrees that flat AI read-outs hurt, so any voice must be designed, acted and listened back.

## Our recipes (all in the same blocky world)

1. **Silent system** (what we built): flows, queues, counters, recap card. Music + text. Best for "how does X
   work" with lots of moving parts. Cheap to translate (only the text layer).
2. **Narrated "what happens if"**: a character (our host or a blocky volunteer) goes through something, a voice
   narrates fast with a curiosity gap ("...and that's when the real problem starts"). Zack D.-style pacing, our
   world. Biggest reach on Shorts.
3. **Size / scale comparison**: no words needed, universal (both channels get it for free). "How big is a
   blue whale next to a school bus / a city block / a Roblox player".
4. **We ran the simulation**: Primer-style. 1000 blocky people, one rule, we watch what happens ("If everyone
   copies the winner...", "zombie outbreak with 3 strategies"). Narrated or text. Our engine already simulates.
5. **The Inventor** (comedy, "what if" sci-fi): our own mad-inventor character builds absurd gadgets (teleporter,
   shrink ray, gravity switch) that go wrong, with real science in the punchline. Narrated, character voices.
   Original character, not anyone else's.
6. **Guess first** (quiz): "Which falls first?" / "Which uses more water?" 3 s pause, then the reveal.
   Drives comments.
7. **Top 5 / countdown**: ranked list with a counter ("5 jogos que mais travam celulares e por quê").

## How to use the menu

- Same world, cast and colour rules across all recipes = the brand. The recipe changes, the world doesn't.
- Rotate: never two of the same recipe in a row. First 10 uploads: 3 silent system, 3 narrated what-if,
  1 scale, 1 simulation, 1 inventor, 1 quiz. Then keep more of what the numbers reward.
- Voices: design 1 narrator voice (energetic BR-PT, not a news reader) + the Inventor's voice in ElevenLabs;
  every narrated episode goes through our listen-back check (STT + human-sounding pacing rules).
- Each recipe gets its own small template in tools/explainer/, sharing the kit pieces.
