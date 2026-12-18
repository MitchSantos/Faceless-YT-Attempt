# Direct Kling 4.5 like a storyboarder

The best Kling 4.5 fight Shorts will come from treating the model as an animation crew that needs a storyboard: a 9:16 key frame holding both original fighters, a timed shot list with one action per shot, a style line that forbids 3D, a "Sound:" line, and a 480p draft checked before any 1080p credit is spent. Kling 4.5 is a Preview launched on 14 Dec 2026 that generates 3–45 s clips with native dialogue, music and sound effects, and launch-week tests rate it among the strongest models for 2D anime action. It gives up the reference/Elements mode that Kling 4.0 uses to hold a cast together, so the start frame is the only identity anchor. For audio, use Kling's native effects as a sync guide, turn native music off, and build the final track in the edit with ElevenLabs Brazilian Portuguese voices, layered impacts and one continuous score. Nobody has yet tested Kling's Portuguese accent, its impact sounds, or how well a character holds over 45 s. Cleverness has to be written before generation: one power with a visible limit per fighter, one planted detail, one false victory, one reversal. Evidence is thin throughout. The researchers could not open any web page and worked from search extracts only, the model was three days old, and most technique vocabulary and all timing templates are their own untested synthesis. A set of seven cheap tests, about 720 credits if the one reported price is right, settles the unknowns that matter most.

## How far to trust each kind of claim

Three kinds of claim appear below, and they deserve different weight.

**Sourced facts** carry a link. Even these rest on search-engine extracts of the linked page, not a full read, so exact wording and numbers should be re-checked before anything depends on them. Almost all Kling 4.5 material is launch-week vendor or reseller content; one outlet notes that no independent benchmarks exist yet ([LetsDataScience](https://letsdatascience.com/news/kling-ai-launches-kling-45-preview-with-45-second-single-pas-ec953088)).

**Unconfirmed reports** are single-source, promotional or contradicted claims. The text names them as such.

**Untested synthesis** is the researchers' own construction: the prompt skeleton, staging advice, beat timings, the fight-pattern toolkit, the sound recipe and much of the vocabulary. It is reasonable craft reasoning, but none of it has been run through Kling 4.5.

Three topics had no usable sources at all: Brazilian folklore, CapCut or DaVinci editing workflows, and ElevenLabs pricing. No Reddit threads or tutorial transcripts surfaced, and no interview with an anime sound director could be read.

## Kling 4.5 trades cast references for 45-second audio takes

### What the Preview does and does not do

**Kling 4.5 Preview generates 3–45 s in one pass**, up from 30 s in Kling 4.0, with a 480p draft mode and a 1080p final, and no 4K ([TechNode](https://technode.com/2026/12/15/kling-launches-4-5-preview-with-45-second-videos-and-lower-cost-draft-mode/); [Pollo](https://pollo.ai/hub/kling-4-5-overview)). Dialogue, lip sync, music and sound effects come out in the same generation ([Kling blog](https://kling.ai/blog/kling45preview-is-now-live-subscribers-get-early-access)). Access is limited to paid subscribers on web and desktop.

The main limit is inputs. Kling's feature page says the model runs only in "Keyframes" mode, with Omni Reference and intermediate keyframes unavailable ([Kling feature page](https://kling.ai/feature/kling-4-5-preview)). Images are accepted only as a start frame or a start plus end frame, and there is no References mode or video editing ([Higgsfield](https://higgsfield.ai/blog/kling-4-5-on-higgsfield)). An end frame alone is reportedly unsupported on one API ([kie.ai](https://kie.ai/kling-4-5)). No source confirmed video extension, a standalone lip-sync pass or motion control for 4.5.

Some third-party pages say 4.5 keeps characters stable through @-tag references and voice bindings ([nanobanana.org](https://nanobanana.org/kling-4-5)). That contradicts Kling's own page and should be treated as an unconfirmed report until checked in the interface.

Kling 4.0 remains the model for fixed cast references: it is reported to take up to 15 reference assets per task, 10 keyframes and 4K output ([Nereo](https://www.nereo.io/blog/kling-4-0-release-date-features)).

For vertical Shorts, frame-based clips follow the ratio of the input image, which must fall between 2:5 and 5:2 ([Higgsfield](https://higgsfield.ai/kling/4-5)). A 9:16 start frame therefore fixes the delivery format. One tester measured landscape files at 1920x1072 for final and 832x464 for draft ([buildfastwithai](https://www.buildfastwithai.com/blogs/kling-4-5-review)). Nobody has reported vertical pixel dimensions, so expect a small scale or crop to reach exact 1080x1920.

### Where it is strong and where it breaks

Early tests favour the model for this use. It won the action round "decisively" in one three-model comparison ([stork.ai](https://www.stork.ai/blog/kling-45-preview-wins-on-action-not-every-test)). A creator test found it handled anime fights, transformations, smear frames and impact frames better than the other models tried ([Higgsfield creator test](https://higgsfield.ai/@dyyhoangaiker/blogs/is-kling-4-5-the-best-model-for-anime-8-text-to-video-tests-with-every-prompt)). The samples are small and several come from vendors.

Four failures recur across those tests:

| Failure | What was observed | Reported or inferred fix |
|---|---|---|
| Drift from 2D to 3D | Some anime shots turn 3D-looking mid-clip ([getimg](https://getimg.ai/blog/kling-4-5-preview-review)) | Put the medium in the first line and add "no 3D render" ([Vidguy](https://www.vidguy.ai/blog/how-to-make-ai-anime-with-kling-4-5)) |
| Redesign across cuts | The model cut a fight itself and a masked fighter's design changed, while the more distinctive design held ([Vidguy](https://www.vidguy.ai/blog/how-to-make-ai-anime-with-kling-4-5)) | Give both fighters loud visual features and start from a key frame containing both |
| Limb tangling | In the fastest grappling, around 8 s, limbs and uniforms tangle and morph ([getimg](https://getimg.ai/blog/kling-4-5-preview-review)) | Untested: fight at arm's length or with weapons and energy, and cut before long clinches |
| Padding | Slow motion, posing and a 3 s end hold; a last shot over 2.5 s made it pull back and slow down ([Higgsfield creator test](https://higgsfield.ai/@dyyhoangaiker/blogs/is-kling-4-5-the-best-model-for-anime-8-text-to-video-tests-with-every-prompt)) | Keep the last shot short; untested: add pace words such as "full speed, no slow motion" |

No source systematically tested energy effects, sealed-arena environments or elemental powers. The powers half of the brief is therefore the least evidenced part of the model's behaviour.

### How to structure the prompt

No official 4.5 prompting guide was found. The third-party guidance agrees on the following:

- **Write shots in order and mark the cuts.** Kling's page says to write the shots in order and indicate where to cut ([Kling feature page](https://kling.ai/feature/kling-4-5-preview)).
- **Use timed blocks.** Replicate's readme recommends `[0-8s] wide shot of ...`, and its test followed a five-shot, 45 s storyboard in order ([Replicate readme](https://replicate.com/kwaivgi/kling-v4.5-preview/readme)).
- **Tie each camera move to an action** and say what is heard at that moment ([MyClaw](https://myclaw.ai/blog/kling-4-5-prompt-guide)).
- **Name the speaker and quote the line.** A 15 s test with Spanish, Japanese and English lines came out in the right order and language ([Replicate readme](https://replicate.com/kwaivgi/kling-v4.5-preview/readme)).
- **End with a "Sound:" line.** Without one the model chooses; "No music" is reported to be obeyed ([PixelDojo](https://pixeldojo.ai/guides/kling-4-5-preview-prompting-guide)).
- **Write prohibitions as plain text.** There is no negative-prompt box, at least in 4.0 guides ([Lumos](https://lumosaistudio.com/en/guides/kling-4-prompt-guide)).
- **Do not mix a single-take instruction with shot blocks.** For an unbroken take, write "one continuous shot with no cuts" and describe the route ([DEV Community](https://dev.to/brianlovett/kling-45-preview-prompts-45-second-scenes-dialogue-and-480p-drafts-45l9)).

For the anime look, bare "anime style" drifts to 3D; guides recommend "cel-shaded, flat color fills, hard shadows, clean ink outlines, 24fps animation feel" ([videoai.me](https://videoai.me/blog/kling-ai-anime-prompts)). One tested fight prompt used "smear frames, afterimages, speed lines, 2-frame black-and-white impact frames" ([Higgsfield creator test](https://higgsfield.ai/@dyyhoangaiker/blogs/is-kling-4-5-the-best-model-for-anime-8-text-to-video-tests-with-every-prompt)).

Prompt length is not the constraint. The limit is reported as 16,000 tokens ([aibase](https://www.aibase.com/news/32895)), though one third party says 8,000 characters ([Flick](https://flick.art/blog/kling-4-5-guide)).

The skeleton below is the researchers' untested assembly of those sourced parts, written for two original characters. It describes techniques only and names no show or studio.

```
2D hand-drawn TV anime, clean ink line art, flat cel shading, two-tone hard
shadows, painted backgrounds, 24fps animation feel. No 3D render, no
photorealism, no subtitles, no on-screen text.

Lia: short white hair, teal scarf, white coat; her power is flat-coloured
water ribbons with bold black ink outlines. Dário: tall, black coat, amber
gauntlets; his power is jagged angular amber lightning. Moonlit stone
courtyard, one cracked pillar behind Dário, a single cold moonlight source;
the effects rim-light both characters.

[0-3s] Low-angle wide shot, both fighters in full silhouette. Lia holds a
tense wind-up pose, scarf settling. Full speed, no slow motion.
[3-8s] Camera tracks alongside the exchange: she slashes, he blocks with a
gauntlet in a burst of sparks and a ring-shaped shockwave; the block drives
her sliding backward, feet carving furrows. Limbs stretch into smear
streaks, fading after-images.
[8-13s] Close-up: Lia draws her blade an inch and shouts in Brazilian
Portuguese: "Maré Cortante!" Stylised woodblock-print water trails the sword
arc. A split-second high-contrast black-and-white impact frame at contact, a
brief freeze, then Dário is launched back into the cracked pillar, which
shatters into blocky geometric rubble.
[13-15s] Wide shot: dust ring expanding, Lia skids to a stop in a held pose.

Sound: sparse footsteps and cloth; ringing steel clash; rising hum under the
shout; sudden silence; one huge stylised impact crack with a deep sub-bass
boom; rumbling echo and falling rubble. No music.
```

One conflict in the sources affects this skeleton. Older image-to-video guides say to keep the motion prompt to one or two sentences and not re-describe an uploaded image ([ai-coding-flow](https://ai-coding-flow.com/blog/kling-ai-image-to-video-prompt-guide-2026/)). The 4.5 guidance favours full shot lists. When a start frame is supplied, trim the setting description but keep each fighter's two or three loud identifiers, because those are what held across cuts in the one relevant test.

### Draft first, and what it costs

A 480p draft can be promoted to 1080p **as the same take for up to 14 days** ([Imageat](https://imageat.com/kling-4-5); [Higgsfield](https://higgsfield.ai/blog/best-ways-to-use-kling-4-5)). The upgrade is charged at the 1080p rate on top of the draft ([PixelDojo](https://pixeldojo.ai/guides/kling-4-5-preview-prompting-guide)). No source confirms from Kling's own documentation that motion is identical after promotion, and Pollo calls it a "rerun"; the first test below checks this.

Kling has not published 4.5 pricing. The only figure for Kling's own site is one creator's screenshot: **4 credits/s at 480p and 15 credits/s at 1080p** ([cut.pro](https://cut.pro/en/blog/kling-4-5-preview-45-second-ai-video-2026)). Reseller numbers use different credit units and do not compare.

Reported web plans are Standard at $8.80/month for 660 credits, Pro at about $32.56 for 3,000 and Premier at $80.96 for 8,000 ([eesel](https://www.eesel.ai/blog/kling-ai-pricing)). Which tiers include 4.5 is unconfirmed.

The table is derived arithmetic that depends on that single screenshot. Dollar figures assume roughly $0.011–0.015 per credit, from the plan and credit-pack prices.

| Length | Draft (4/s) | 1080p upgrade (15/s) | Kept take | Approx. cost |
|---|---|---|---|---|
| 15 s | 60 | 225 | 285 | $3–4 |
| 30 s | 120 | 450 | 570 | $6–9 |
| 45 s | 180 | 675 | 855 | $9–13 |

A rejected draft costs about a quarter of a final, so judging cuts, 3D drift and limb tangling at 480p is the main cost lever. On these numbers Standard's 660 credits do not cover one finished 45 s Short. Pro covers about three with no retries, or one or two with a realistic number of rejected drafts.

### Content rules

Kling's guidelines prohibit glorifying violence and using others' content without authorisation ([Kling Community Guidelines](https://kling.ai/docs/community-policy)). Third-party guides report that named franchise characters are refused or genericised and that words such as "bloody" and "attack" trigger rejections ([vdobloom](https://vdobloom.com/blog/kling-prompt-rejected-fix/)). Those trigger words are anecdotal, and nothing 4.5-specific is documented.

The project's bloodless, original-character rule already sits in the safe zone. Write choreography and effect words (strike, parry, clash, shockwave, sparks, cracked ground, torn sleeve) and avoid injury words.

## The start frame is the only identity anchor 4.5 offers

### Building the key frame

With references removed, one reviewer says cast consistency is worse than in 4.0 ([BeatAPI](https://beatapi.io/blog/what-is-kling-4-5-preview)). The key frame has to carry identity.

Sourced image-to-video advice, all from Kling 3.0/4.0-era guides:

- Use a clean, well-lit image already cropped to the final ratio.
- Avoid cropped limbs, overlapping hands, text and a frame already full of extreme action ([DreamDrive](https://www.dreamdrive.ai/learn/kling/kling-image-to-video-guide/)).
- Judge drift on a still frame, not on the playing clip ([Pixara](https://www.pixara.ai/blogs/Kling-ai-maximum-video-length-2026)).

The fight-specific staging is untested synthesis: both fighters fully visible in a wind-up stance, not mid-impact, with empty space for the movement to travel into, and each held to a fixed screen position for the whole fight. In 9:16 a side-by-side two-shot is cramped. Staging in depth, with one fighter low in the foreground and the other higher and further back, is a plausible answer that no source addresses.

### One long take or several chained clips

No source measured identity drift inside a single 30–45 s generation. What is documented is drift across chains:

- Extend-style continuation seeds mostly from the trailing frame, so a blurry final frame makes drift grow ([AI Tools Guidebook](https://aitoolsguidebook.com/en/articles/ai-video-extension-loses-style/)).
- Small drift compounds across extensions ([PromptsRush](https://promptsrush.com/blog/how-to-keep-characters-consistent-in-kling-ai)).
- A fight clip's last frame is often motion-blurred, which makes it the worst possible seed.

The usual fix in older guides, re-binding the same character Element on every segment, does not apply to 4.5 if Kling's feature page is right.

Our recommended structure, as untested synthesis, is two or three clips of 10–20 s. Each starts from its own clean key frame, generated in advance from the same character designs, not from the previous clip's last frame. Each clip ends on a readable held pose so the edit can cut on it. Use an end frame only when a clip must land on a specific pose; the one source on end frames says to keep the two frames close in composition ([DreamDrive](https://www.dreamdrive.ai/learn/kling/kling-image-to-video-guide/)).

A single 45 s take keeps audio and lighting continuous and costs the same per second, so it is worth one draft-rate comparison (test 3). If cast drift proves unmanageable in 4.5, Kling 4.0 with bound character Elements is the fallback. Kling's own guides recommend a front view plus one to three angle views per Element ([Kling Element Library guide](https://kling.ai/quickstart/klingai-element-library-3-user-guide)). The cost is a 30 s ceiling per generation.

## Native audio for sync, ElevenLabs for Portuguese voices

### What Kling's native audio is known to do

Portuguese is on Kling 4.0's official list of nine lip-synced languages, with no Brazilian or European variant specified ([Kling lip sync page](https://kling.ai/feature/lip-sync)). Kling says 4.5 adds 18 more dialogue languages ([Kling blog](https://kling.ai/blog/kling45preview-is-now-live-subscribers-get-early-access)); third-party counts disagree on the total.

**No independent test of Kling's Portuguese accent exists**, in English or Portuguese. A Brazilian guide for 4.0 recommends writing "em português do Brasil" in the prompt and warns that accent and proper names can still come out wrong ([Uztech](https://uztech.com.br/kling-ai-gratis)). Resellers claim 4.5 supports regional accents such as Argentinian Spanish ([kie.ai](https://kie.ai/kling-4-5)), which makes an explicit Brazilian-accent instruction worth testing.

Other known limits:

- Lip sync is described as usable for short exchanges and slipping on long speeches and overlapping dialogue, in a vendor-run review that did not test Portuguese ([OrcaRouter](https://www.orcarouter.ai/blog/kling-4-5-preview-playbook)).
- No listening test of native impacts, whooshes or energy sounds exists.
- One vendor claims a timed sound cue can land on the frame of an on-screen hit ([Vidguy](https://www.vidguy.ai/blog/how-to-make-ai-anime-with-kling-4-5)); this is unverified.
- Voice binding is a 4.0 feature and unconfirmed for 4.5, so a character's native voice will probably differ between generations.

Guides for earlier versions converge on one dialogue shape: speaker label, delivery cue, quoted line, then a separate audio description. Kling's own 3.0 guide endorses delivery words such as "whispers" and "exclaims" ([Kling 3.0 Omni audio guide](https://kling.ai/blog/kling-video-3-omni-native-lip-sync-audio-guide)).

### What ElevenLabs adds

ElevenLabs lists Portuguese with a Brazil and Portugal breakdown ([ElevenLabs models docs](https://elevenlabs.io/docs/overview/models)). Eleven v3 controls delivery with inline bracketed audio tags ([ElevenLabs audio tags blog](https://elevenlabs.io/blog/v3-audiotags)). Its text-to-sound-effects model generates clips of 0.1–30 s ([ElevenLabs sound effects docs](https://elevenlabs.io/docs/overview/capabilities/sound-effects)). Nobody has compared its Brazilian voices for shouted anime delivery, and its pricing was not researched.

### The recommended split

This hybrid is untested synthesis:

1. Generate with native effects and ambience and "No music", and keep that track as a timing guide.
2. Let Kling attempt only short native lines such as attack names and one-liners.
3. Give every recurring character one fixed ElevenLabs Brazilian voice, and replace the native line wherever the accent or voice is wrong.
4. Stage dialogue where the mouth is hidden or still: back shots, masks, wide shots, impact frames. One hands-on write-up of an anime fight short did exactly this and checked that impact sounds landed on picture with zero offset ([Medium, davishaal](https://davishaal.medium.com/how-to-make-an-anime-fight-scene-with-claude-ai-no-video-model-needed-f8a18a49936e)).
5. Add music once in the edit, so it stays continuous across clips.

## A technique vocabulary the model can draw

The reference shows share a small set of devices, and each can be written as a description of a look. Prompts must use these descriptions and never a show, studio or animator name; that keeps the Short clear of Kling's reported filter and of copyright exposure on a monetised channel.

Sourced accounts of the craft agree that **impact comes from timing and contrast, not drawing count**: a held wind-up, a clear impact moment, then recovery ([documentarytube](https://www.documentarytube.com/?p=395312)). Impact frames are described as single high-contrast, often monochrome frames inserted at a moment of extreme force ([80.lv](https://80.lv/articles/learn-how-to-add-accents-to-your-animations-with-impact-frames)). TV anime is typically drawn "on twos", about 12 drawings per second, with "on ones" kept for the most fluid moments ([ANN Lexicon](https://AnimeNewsNetwork.com/encyclopedia/lexicon.php?id=61)).

Two production findings shape how effects should be worded. The producer of one of the reference series says its water effects are almost entirely hand-drawn, with only a little 3DCG in the composite ([ANN producer interview](https://www.animenewsnetwork.com/feature/2019-08-28/interview-demon-slayer-producer-yuma-takahashi/.149177)). So ask for outlined, flat-coloured, hand-drawn effects; "realistic water" would pull a video model toward photoreal fluid. A studio photography chief says correct lighting is what lets 2D characters blend into 3D backgrounds ([ANN digital team interview](https://www.animenewsnetwork.com/feature/2018-01-10/interview-yuichi-terao-chief-of-ufotable-digital-team/.125658)). So specify one dominant light source and say the effects light the characters.

In the tables, "Sourced" means a cited description supports the on-screen look. "Standard term" means the researcher supplied it from general animation knowledge without a source. Every prompt phrase is the researchers' wording and untested on Kling 4.5, apart from the smear, after-image, speed-line and impact-frame terms that appeared in one tested prompt.

**Animation timing and impact**

| Technique | Prompt phrase | Basis |
|---|---|---|
| Stepped cadence, fluid peaks | "crisp stepped hand-drawn motion that turns fluid at the fastest strikes" | Sourced |
| Smear frame | "limbs and blade stretch into elongated smear streaks mid-swing" | Sourced |
| After-image | "fading after-images trail behind each dash" | Sourced |
| Impact frame | "a split-second high-contrast black-and-white impact frame at the moment of contact" | Sourced |
| Hit-stop | "a brief freeze on contact, then the opponent is launched backward" | Sourced, low-authority site |
| Wind-up | "a tense held wind-up pose before the strike" | Sourced |
| Follow-through | "cloth and hair whip forward, feet skidding to a stop" | Sourced |
| Repeated impact | "the decisive hit shown from three rapid angles" | Sourced |
| Speed ramp | "slow motion into the strike, snapping to full speed on impact" | Sourced, listicle |
| Speed lines | "background dissolves into streaking speed lines" | Standard term |

**Camera and compositing**

| Technique | Prompt phrase | Basis |
|---|---|---|
| Orbiting camera | "camera orbits rapidly around the two fighters as the environment rotates in true 3D perspective" | Sourced, fan analysis |
| Tracking shot | "fast tracking shot following the fighter, strong parallax" | Sourced, fan analysis |
| Camera shake | "sharp hand-held camera shake on every impact" | Sourced, individual blog |
| Wide-lens distortion | "wide-angle distortion as the strike lunges toward the lens" | Sourced |
| Matched lighting | "characters rim-lit by the glow of the effects, lighting matched to the environment" | Sourced |
| Low-angle wide | "low-angle wide shot, both fighters in full silhouette" | Standard term |
| Eye close-up | "extreme close-up on narrowed eyes reflecting the glow" | Standard term |
| Whip pan | "whip pan from attacker to defender" | Standard term |

**Effects and powers**

| Technique | Prompt phrase | Basis |
|---|---|---|
| Print-style water | "stylised water in woodblock-print style, bold black ink outlines, curling foam crests, trailing the sword arc" | Sourced |
| Geometric debris | "ground shatters into blocky geometric rubble tumbling past the camera" | Sourced |
| Angular effects | "jagged angular hand-drawn lightning and coiling flame shapes" | Sourced |
| Projectile swarm | "a swarm of projectiles on curving smoke trails, camera weaving through them in one continuous shot" | Sourced |
| Sealed arena | "the surroundings are swallowed by a sealed surreal arena with a mirror-like floor and a single dominant colour" | Colour identity sourced; staging standard |
| Dark energy | "crackling black lightning with a red edge glow around the fist" | Standard term |
| Sword trail | "a glowing crescent sword trail lingering behind each slash" | Standard term |
| Weapon clash | "blades clash in a burst of sparks and a ring-shaped shockwave" | Standard term |
| Climax style shift | "the art style shifts to rough high-contrast ink sketch for the final blow" | Researchers' inference |

Two choreography points have sourced support. The best-regarded hand-to-hand fights in one reference series trace to live-action martial-arts cinema ([SlashFilm](https://www.slashfilm.com/925006/why-the-action-in-naruto-looks-so-good)). And a fight stops working when viewers cannot read what happens ([documentarytube](https://www.documentarytube.com/?p=395312)).

For a video model, that means writing choreography as a short ordered list of concrete actions with colour-coded subjects, for example "she strikes, he parries and counters, she answers with a stronger technique". Give each fighter one effect colour and one shape language so the viewer always knows whose power is on screen.

## Clever fights come from limits planted on screen

### Design the power by its limits

Sanderson's laws state the principle the fight-writing sources share: an author's ability to resolve conflict with magic is proportional to how well the audience understands it ([Sanderson's First Law](https://brandonsanderson.com/sandersons-first-law/)), and limitations are more interesting than capabilities ([Sanderson's Second Law](https://brandonsanderson.com/sandersons-second-law/)). His third law, expand what you have before adding something new, suits a Shorts series: the same few powers reused in new matchups also keep the visual motif constant.

The reference shows apply this in ways that can be borrowed as mechanics without borrowing content. In one, power is bought by self-imposed restriction or by explaining one's own technique to the opponent ([The Mary Sue](https://www.themarysue.com/what-is-a-binding-vow-in-jujutsu-kaisen-explained/)). In another, a trump card requires speaking its true name, which reveals who the user is ([Otaku Mode](https://otakumode.com/otapedia/anime/fate/fate_noble_phantasms)). These descriptions come from fan sites and wikis, not author statements.

The researchers' working tool, as untested synthesis, is a five-line power card per character:

1. One verb the power does.
2. One hard limit (range, duration, line of sight, needs contact, one use).
3. One cost.
4. One condition that upgrades it.
5. One weakness the opponent could find.

Fights are written from lines 2 to 5.

### Pick one pattern and plant it

A clever moment pays off something the audience already saw. Critics' main complaint about the genre is the reverse: wins that trace to nothing established, such as unearned power-ups or willpower closing a huge gap ([CBR](https://www.cbr.com/anime-characters-can-never-beat-the-antagonists-without-the-latest-power-up/)).

The pattern list is the researchers' synthesis; only the decoy has a directly cited example ([Sportskeeda](https://sportskeeda.com/anime/7-innovative-jutsu-uses-naruto)).

| Pattern | Plant (on screen about 1 s) | Payoff |
|---|---|---|
| Decoy | A tell: the copy casts no shadow | The thing that got hit was not the fighter |
| Feint as positioning | A big flashy move that "misses" | It moved the opponent onto a chosen spot |
| Environment as weapon | First exchange cracks a pillar or spills water | The damaged scenery decides the last exchange |
| Return to sender | The opponent's power shown with its cost | Their own limit backfires |
| Planted object | Something thrown and "missed" | It becomes the anchor or trigger |
| Deliberate sacrifice | A weapon, sleeve or guard given up | One opening is bought, bloodlessly |
| Exploited condition | The opponent's rule demonstrated once | They are forced to break it |
| Comic flip | An elaborate build-up | It loses to something mundane |

### Compress it into 30 seconds

No source addresses fights under 45 seconds; the rules here are untested proposals. A twist needs three visual elements: the rule shown once as a demonstration, the plant, and a beat where the opponent appears to have won. Use one reversal for 15–20 s and two for 30–45 s.

| Time | Beat | Content |
|---|---|---|
| 0–2 s | Hook | Mid-action image with a sound sting |
| 2–7 s | Rule demo | Each fighter shows their one power; the plant is placed |
| 7–15 s | Escalation | The opponent's power dominates; the plant goes unnoticed |
| 15–20 s | False victory | A hold in near silence |
| 20–26 s | Reversal | The plant pays off; named finisher |
| 26–30 s | Button | Consequence, visible cost, a reaction |

This maps onto Kling's shot-list format, and the false-victory hold doubles as the clean cut point between two generated clips. The dialogue budget is the attack call-out plus one or two short lines. Because the fight is bloodless, sell the finisher by consequence (crater, shattered scenery, a stunned face), not by the strike itself.

To make a signature move recognisable across episodes, the researchers propose a fixed recipe: a two-to-four-word Portuguese name shoutable in under 1.5 s, an identical build-up gesture every episode, one colour and shape motif, stillness before release, then a cut to the consequence. The gesture and motif also serve as consistency anchors in every prompt.

This originality also protects monetisation. YouTube's July 2026 clarification made generic or repetitive content non-monetisable while not banning AI video ([TechCrunch](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/)). Clearly animated content does not require the altered-content disclosure ([YouTube Help](https://support.google.com/youtube/answer/14328491?hl=en&co=GENIE.Platform%3DDesktop)).

## Build each hit from silence, a transient and a sub

### What the sound sources support

Impact sound is layered: a sharp transient, a weighty body, a dry low sub and a reverb tail. A thin impact usually means the sub or tail is missing ([Violet Recording](https://violetrecording.com/how-to-make-impact-sounds/)).

Contrast does more than volume. Jumping from near silence to a full impact makes it feel larger, and designers reserve that for finishers ([eXputer](https://exputer.com/features/what-makes-combat-hits-feel-heavy-action-games/)).

Anime's signature sounds are constructed, not recorded; the ringing sword is described as "a complete fabrication" built from knife scrapes and coat hangers ([Studio Kagura](http://studio-kagura.com/anime-foley-sound-designers-tokyo/)). Ask for "stylised" or "exaggerated" impacts, never "realistic" ones.

Timing figures come from game-development guides, not anime production, and the search extract did not tie each number to one page: a whoosh 50–100 ms before contact, a freeze of 60–120 ms, a 200–500 ms tail, and a warning that sound arriving even slightly late disconnects the hit ([Bugnet](https://bugnet.io/blog/how-to-use-hit-pause-to-make-impacts-feel-powerful)).

The one sourced music pattern is that the score pauses or changes before a decisive move and the theme enters as the finisher lands ([TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/ThemeMusicPowerUp/AnimeAndManga)).

### The recipe for one special-move beat

This recipe is the researchers' construction from those figures and is untested.

| Time | Stage | Layers |
|---|---|---|
| 0.0–1.5 s | Ritual | Music thins to a drone; cloth rustle, foot plant, sheath click; a low hum with light crackle begins to climb |
| 1.5–2.5 s | Call-out | Hum peaks with a riser; the shouted attack name sits dry and forward on top |
| 2.5–3.0 s | Vacuum | A reverse-suck, then near silence; music fully out. The only silence in the Short |
| 3.0 s | Hit | Whoosh just before contact; then transient crack, body boom, dry sub drop and the character's signature texture together; music enters |
| 3.2–5.5 s | Aftermath | Dark reverb tail and low rumble; rubble clatter, dust hiss; one vocal reaction |

For Kling's "Sound:" line, compress this into one sentence in event order, as in the skeleton prompt. Whether Kling honours ordered sounds or an instruction for silence is unknown (test 5).

In the edit, generate each layer as its own short clip and stack them. Mix priority is call-out voice, then impact, then music.

Prompt words for either tool, a constructed list checked only against commercial sound-pack category names such as sword shings, whooshes, charges and risers ([Unity Asset Store](https://marketplace.unity.com/packages/audio/sound-fx/this-is-anime-sound-effects-pack-292694)):

| Category | Usable phrases |
|---|---|
| Movement | sharp air whoosh; fast cloth snap; whip-crack dash; skidding sandals on stone; heavy landing thud |
| Blades | bright sword shing on draw; ringing steel clash; blade scrape in a lock; high parry "ting"; sheath click |
| Bloodless impacts | dry punchy thud; deep chest-thump hit; stylised impact crack; air-pressure boom; shockwave slap |
| Energy charge | rising hum; drone climbing in pitch; electric crackle; inhaling reverse-suck; quickening pulse |
| Energy release | bright burst; thunderclap crack; glassy shatter; sub-bass drop; rolling low rumble |
| Debris | stone cracking; rubble clatter and pebble rain; wood splintering; dust hiss |
| Voice | short effort shout; sharp inhale; strained growl; shouted attack name; surprised gasp; comic yelp |
| Space | sudden silence; muffled low-pass moment; single heartbeat; long reverb tail; wind only |

Avoid wet or flesh descriptors; they break the bloodless rule and are the kind of wording third-party guides say trips Kling's filter. Give each character one sound signature to match their visual motif, for example one glassy and high and the other low and gritty.

For the opening second, open mid-action on a clash or on the call-out, and add an on-screen text hook for muted viewers. The retention statistics behind short-form hook advice all come from vendor blogs that conflict with each other, so they are omitted here; the channel's own A/B results are the only reliable guide.

## The workflow we recommend, and seven tests to run first

### Workflow

The first two steps are sourced craft principle. The rest is untested assembly of the parts above.

1. **Write the fight on paper.** Two power cards, one pattern from the toolkit, the 30 s beat sheet, one Portuguese attack name.
2. **Design the look.** One colour, one shape language and one sound signature per fighter; two or three loud visual identifiers each.
3. **Make the key frames.** Generate 9:16 start frames in an image model, one per clip, each showing both fighters in a clean wind-up stance.
4. **Write each clip's prompt.** Style line with "no 3D render", short identifiers, three to five timed shot blocks with one action each, a final shot under 2.5 s, and a "Sound:" line ending in "No music".
5. **Draft at 480p.** Reject on a still frame for off-model faces, on motion for 3D drift, tangling, unwanted cuts and slow-motion padding. Change one variable per retry.
6. **Promote the kept takes to 1080p** within 14 days.
7. **Finish in the edit.** Cut on held poses. Keep native effects where they land. Add ElevenLabs Brazilian voices, layered impacts with the single pre-finisher silence, one continuous score that drops out before the finisher, and captions.

### Tests

Credit costs assume the unconfirmed 4/15 rate.

| # | Question | Test | Approx. credits |
|---|---|---|---|
| 1 | Is the 1080p upgrade the same take, and what are the vertical dimensions? | Promote one 5 s 9:16 draft and compare frame by frame | 95 |
| 2 | Does native Portuguese sound Brazilian? | Two 5 s drafts of one shouted line and one calm line, with and without an explicit Brazilian-accent instruction | 40 |
| 3 | One 45 s take or three 15 s clips? | Draft the same fight both ways; compare faces and outfits on stills at start, middle and end | 360 |
| 4 | Does the style line hold 2D? | Two 10 s drafts, one with the style line once and one restating it in every shot block | 80 |
| 5 | Does native audio follow ordered sounds and silence? | Two 8 s drafts of the special-move beat with the compressed sound sentence | 64 |
| 6 | Which effect phrases actually render? | Four 5 s drafts: print-style water, impact frame, sealed arena, geometric debris | 80 |
| 7 | Do @-tags, Elements or voice binding exist for 4.5? | Check the generation screen and the plan page, including the real per-second rate | 0 |

The total is about 720 credits, roughly a quarter of a Pro month. Run test 7 first, because the real rate rescales every other figure in this report. A parallel test outside Kling costs no Kling credits: generate the same shouted Portuguese line with two or three ElevenLabs Brazilian voices and lay it over a hidden-mouth shot.

## Conclusion

The research shifts where the effort should go. Kling 4.5's reported failures are mostly direction failures (unrequested cuts, padding, drift), and the available fixes are all forms of specificity: a key frame, a timed shot list, a stated sound order. The things that make a fight memorable, a limit the viewer understands, a planted detail and a silence before the hit, cost no credits and are decided before the first draft. The tool rewards exactly the planning that separates a fight from a montage.

The split between 4.5 and 4.0 is also a strategic choice that will not stay fixed. Today 4.5 offers length and audio while 4.0 offers a stable cast; whether the official 4.5 release restores references is unknown. A series designed around loud, simple character silhouettes and a reusable ritual pose survives either outcome. Until the seven tests are run, treat everything here as a well-reasoned starting configuration, not a proven recipe: the accent, the impact sounds and 45-second consistency could each change the plan.
