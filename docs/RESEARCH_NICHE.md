# Niche research: Roblox / Minecraft-style story Shorts (Dec 2026)

**Question:** what do the best channels in this niche post, how often, when and how long, and what do their videos look like? We take inspiration from that, decide our own format, and stay away from the "AI-made" look.

## Method (and its limits)
- **Searches:** 13 plain searches, as a viewer would type them: "roblox shorts", "minecraft shorts", "roblox story", "minecraft animation", "roblox história", "nessa cidade roblox", "historia roblox shorts" and so on. Plus 5 Brazilian ones.
- **Channels:** the 31 that kept coming up, split into story Shorts (EN and BR), hand-animated series, and Brookhaven text stories.
- **Per channel:**
  - Shorts and video lists (titles, long-form durations and views).
  - The RSS feed: exact publish times and views of the **latest 15 uploads**.
  - For 12 channels, the two best recent Shorts: the cover plus YouTube's 3 auto-frames (about 25/50/75% through).
- **Limits:**
  - YouTube blocks full video pages from our cloud server (bot check). We don't work around it, and we don't use anyone's cookies. So there are **no Short durations and no full-video frame-by-frame**, only 4 frames per video.
  - Views are a snapshot.
  - The RSS feed covers 15 uploads, which is only 2–4 days for the busiest channels, so the weekday counts are skewed.
- Raw data and images are in `data/research/`. It's gitignored, and the images belong to their creators.

## 1. The format that wins this niche: narrated "rule of the world" story Shorts
Almost every big story channel does the same thing: a world with one strange rule, a kid for whom it goes wrong, and a twist. Cannon, TeamDeam, VoidCast, Custki, Leifrango, Vila Tijolinho and Xenost all follow it. Long-form is **compilations of those Shorts**.

| Channel | Origin | Shorts/day | Median views/Short | Best | Long-form |
|---|---|---|---|---|---|
| Custki | **BR** (multi-language) | 5.8 | **3.9M** | 7.4M | 30 min "FULL" compilations |
| TeamDeam | EN | 3.5 | **3.6M** | 8.6M | compilations |
| Leifrango | **BR** (multi-language) | 4.1 | 1.8M | 4.4M | 18 min |
| VoidCast | EN | 6.1 | 1.2M | 2.8M | compilations |
| cannonanimates | EN | **0.2** | 1.1M | 5.6M | rare |
| Vila Tijolinho | **BR** | 1.2 | 750k | 3.3M | 1–2 h compilations |
| Unlucky Guy | EN | 1.0 | 137k | 0.4M | 22 min, 3/week |
| Dusk | EN/BR | 6.3 | 121k | 0.2M | 30 min |
| Ashyyy | EN | 4.0 | 88k | 0.5M | 27 min, 13/week |
| Breu Quadrado | **BR** (multi-language) | 2.1 | 31k | 0.2M | 33 min, 7/week |
| Saxx | EN | 3.0 | 21k | 0.03M | 33 min |
| Gelo Stories | EN | 5.5 | 19k | 0.02M | 33 min |

The hand-animated series (Alan Becker, Element Animation, Blue Monkey, GibbsonTV) get 3–29M per Short but post a few times a *year*. That's a different game.

**What this says:**
- **Volume doesn't decide winners.** Gelo, Saxx and Dusk post 3–6 a day for 20–120k. Cannon posts about twice a week for 1.1M. Premise, hook and title win. Volume multiplies a good format; it doesn't fix a weak one.
- **Brazilian creators dominate this niche, and go global with multi-language.** Custki, Leifrango, Breu Quadrado, Peralta Spider, kaioblocks and Vila Tijolinho publish in Portuguese with translated titles (we saw the originals in the RSS feeds and the English versions on the channel pages). Custki also labels versions "EN"/"PT". Our pt-BR-first plan is right. Adding **EN (and ES) titles plus dubbed audio** to the same video is probably the biggest single reach lever. This is still a hypothesis to test: YouTube's multi-language audio is added in Studio.

## 2. When they post
Story Shorts by hour, Brasília time (all story channels, latest 15 uploads each):
- **Biggest peak: 18:00** (41 of 211). Next: **20:00** (18), then **13:00 and 15:00** (14 each), then 16:00, 17:00 and 21:00 (about 10 each).
- The six best channels follow the same shape: 18:00 > 13:00 > 15:00/16:00 > 20:00/23:00.
- That fits kids after school or lunch (13:00) and after school or dinner (18:00–20:00).
- Days: the sample is too short to say. Test it ourselves.

**Starting point for us:** 1 Short a day at **18:00 BRT**. At 2 a day, add **12:30–13:00**. A third, if ever, goes at 20:00.

## 3. Length
- **Shorts:** we couldn't measure durations (bot check). Our earlier Cannon study and gates (28–58 s) stand. On the PC, open 10 top Shorts and note their lengths. It takes 5 minutes.
- **Long-form in this niche:**
  - **compilations of 15–35 minutes** (median per channel: 14–40 min), some "1 HOUR"
  - posted **2–13 times a week** by the big story channels
  - typically far fewer views than their Shorts (30k–350k median)
- The hand-animated series instead post **10–15 minute original episodes** rarely, for millions each.

That defines the two real options for our long format (the owner decides; see `docs/VISION.md`):
1. **Compilation** (the niche standard; our `tools/longform/compile.py` already does this). Cheap, weekly or more often.
2. **Recurring original story** (the owner's leaning): a 10–15 minute episode of one continuing story, like the animated-series channels. It costs more per minute, but it's the route to a real series identity. A hybrid works too: the story runs as numbered Shorts during the week (Cannon's "Part 1–4"), and the weekly long-form is that arc's full episode with extra scenes.

## 4. Titles
- Median **38 characters** (25th–75th percentile: 24–60). **47% use an emoji**, usually at the end (😭 😳 😱 💀).
- 37% say "roblox" and 23% carry hashtags. **We never use game names.** That's a deliberate cost for staying original and avoiding trademark trouble.
- Dominant patterns:
  - **The rule:** "In This Town, Everyone Gets One Rule", "NESSA CIDADE, TODO MUNDO NASCE NUM BLOCO", "Your Name Decides How FAST You Run…"
  - **The warning:** "NÃO OLHE DEBAIXO DA CAMA 😭", "DON'T SAY MY NAME 😭" (Custki and Vila Tijolinho: short, ALL CAPS)
  - **"Everyone is X… except me":** "Todo Mundo Tem LEÃO… o Meu É um GATO" (Breu Quadrado)
  - **The person:** "The Boy Who Could Stop Time", "He Could Hear What Objects Remember" (Cannon)
  - **First person:** "I'm The Only Kid Who Can LIE 😳", "EU NASCI CINZA NA CIDADE DOS LÁPIS"
  - **Multi-part:** "(Part 1)", "PARTE 2"; only about 5% of titles, but Cannon's best arcs use it.

## 5. What their videos look like (from the frames)
- **Captions: one word at a time**, big, white with a thick black outline, in the middle of the frame. Nearly universal (Custki, Vila, Leifrango, Breu, Xenost, Dusk, Gelo). Some use 2–3 words with one coloured. Cannon uses small, multi-word, lower-third captions and still wins.
- **Name tags floating over characters** ("Brody", "Mayor Archer", "Mom" on TeamDeam; labels on VoidCast). A new viewer knows who is who instantly. We don't have this.
- **Close-ups dominate.** The character fills half the frame or more. Faces read clearly with big eyes and simple decals.
- **Saturated, bright, toy-like colour.** Cannon is the exception: darker and cinematic for its spookier stories.
- **Custom characters beyond the standard avatar:** pencils, a dog, snacks, ducks, an apple, snails. **Objects with faces** are a strong sub-trend (Leifrango's pencil city, Gelo's snacks).
- **Readable signs and props as gags** ("TACOS", "NOT SOUP AGAIN.", "PIADA DO DIA", a report card with a red 0).
- Strong **power and effect shots** (glow, energy) on the winners: Custki's lightning, Vila's blocks.
- **Themes:** power and rule premises; family humour (dads, siblings, bedtime: VoidCast, Xenost); objects-as-characters; light horror ("Never Say Its Name..💀", "NÃO OLHE DEBAIXO DA CAMA"). Also crush and romance (TeamDeam, Saxx); we skip that for an 8–14 made-for-kids channel.

Our renders already match much of this: rounded avatars, bright sets, glow effects, centred captions with a coloured keyword. **The gaps are name tags, one-word caption pacing, custom non-human characters and readable sign gags.**

## 6. The "AI-made" problem is real, and growing
- The first results for "roblox shorts" were **tutorials on making viral Roblox Shorts with AI (several with Claude)**, at 13k–235k views each. A flood of look-alike channels is coming.
- There's also reaction content mocking it: **"Laughing At Terrible AI Roblox Shorts"** (63k), "Roasting Cringe Roblox Shorts". Viewers notice, and they make fun of it.
- What gives AI Shorts away (from our review experience and these frames; to verify by watching some on the PC):
  - flat, evenly paced text-to-speech
  - stock premises with no payoff
  - the same camera angle and timing in every video
  - characters that never interact physically
  - generic captions
  - no recurring cast, so nobody to care about
  - identical thumbnails and titles in a row
- **Our defences, and the next steps:**
  1. **Recurring characters people learn to love.** No story channel in this list has a recurring cast; their heroes are one-off. This is our clearest differentiator, and it fits the owner's recurring-story idea.
  2. **Voice acting, not reading:** ElevenLabs v3 delivery tags, varied pacing, real pauses, and interruptions between characters.
  3. **Physical comedy and real interaction:** pushes, falls, chases, props changing hands (the director supports some of this; extend it).
  4. **Variety per episode:** shot patterns, set, time of day and music should change from video to video, not stay one template.
  5. **Handmade details:** readable sign gags, name tags, background jokes and recurring props.
  6. **Keep the isolated reviewers strict.** They are the reason our scripts aren't generic.
- Policy note: in July 2025 YouTube's "inauthentic content" monetisation rule replaced "repetitious content". It targets exactly the mass-produced template channel. Quality gates protect monetisation, not just taste.

## 7. Recommendations (pending the owner's decisions)
1. **Cadence:** start at **1 Short a day at 18:00 BRT**, then 2 a day (13:00 + 18:00) once the reviewers pass enough scripts. Never post lower quality to hit a quota.
2. **Language:** pt-BR original plus **EN/ES translated titles and dubbed audio** on the same video. Test it on the first 10 Shorts.
3. **Visual upgrades, in order:** name tags over characters, then a 1–2-word caption mode (A/B test against the current 3-word one), then sign and prop gags in the sets, then 1–2 non-human recurring characters (an object with a face).
4. **Long format:** decide between compilation, recurring story, or the hybrid (a Shorts arc during the week plus a long episode on the weekend). Evidence: the niche standard is 15–35 minute compilations; original 10–15 minute episodes earn the biggest per-video numbers but cost more.
5. **Titles:** keep the rule / warning / "everyone… except me" shapes, around 40 characters and one emoji, in natural Portuguese. Our packaging gates already fit this, minus game names.

## Also seen (for the other channel ideas in VISION.md)
- **Light horror already works with kids in this niche:** Cannon's "Never Say Its Name..💀" and "The Empty Seat Wasn't Empty..🥹", Custki's "NÃO OLHE DEBAIXO DA CAMA 😭". A "scary but not too scary" channel has proven demand.
