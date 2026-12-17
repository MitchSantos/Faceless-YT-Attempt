# Kling 4.5 fight prompts: original fighters

A hand test before we automate anything. Everything here is ours or public-domain folklore: no anime characters, no heroes, no real people, so nothing can be claimed.

## How to run the test (phone, Standard plan)

1. **Make the fighter cards first (Step 1 of each fight).** Use Kling's image tool, 9:16, and keep the best image of each fighter. Reuse the same card in every fight, because the start frame is what keeps a face the same.
2. **Make a video from an image** with the card (or the two-fighter frame) as the start frame.
   - Model: Kling 4.5 Preview. Aspect ratio 9:16.
   - **Draft Mode (480p)** first, then **15 s** before you try 45 s.
3. Only when a draft is good, make the same prompt in 1080p.
4. Paste the prompts **in English** (the model follows English best). Only the spoken lines are in Portuguese.
5. After each try, fill in the checklist at the bottom and send it to me, with the video if you can. Those notes become the rules for the automated reviewer.

## The fighters

| Fighter | Who | Fighting style |
|---|---|---|
| **Dona Neide** | Brazilian grandma, about 70; floral housedress, pink hair curlers, reading glasses on a beaded chain, house slippers | Completely unbothered. Her flip-flop flies like a boomerang and hits like a meteor. Never runs, never sweats |
| **Kauã Relâmpago** | 19, motorbike courier; yellow thermal delivery backpack, scuffed white helmet with a cracked visor, green jacket | Lightning speed, leaves yellow afterimages, fights while checking his delivery app |
| **Mestre Brisa** | Capoeira master, 40s; white abadá trousers, bare chest with a cord belt, calm smile, grey-streaked dreadlocks | Spinning kicks that throw wind blades; berimbau twang on every big move |
| **Tio Brasa** | Huge uncle, 50s; striped apron, flip-flops, thick moustache, carries a long iron skewer like a staff | The skewer glows red-hot; when it hits the ground, a ring of grill smoke and embers |
| **Curupira** | Forest guardian from Brazilian folklore (public domain): small, fierce, flaming orange hair, **feet facing backwards** | Fast, tricky, leaves backwards footprints, commands vines and fireflies |
| **Boitatá** | Fire serpent from Brazilian folklore (public domain): huge, made of blue-white flame, glowing eyes | Coils, flame waves, lights the whole night forest |

### Lines to paste at the end of every video prompt

> **Consistency:** Each character keeps exactly the described look in every shot: same face, hair, outfit and colours from the first frame to the last. Hands with five fingers. Consistent screen direction. Every hit is readable: wind-up, impact frame, reaction.
>
> **Avoid:** no blood, no gore, no text, no logos, no watermark, no subtitles, no extra characters, no morphing faces.

---

## Special moves (the look of the channel)

Each fighter has their own colour and effect style, and named specials. The name is shouted in Portuguese; the title card with the name is added in the edit, never asked of the video model (it garbles text). Full list in `series/fighters.json`.

| Fighter | Colour and effect style | Specials (last one is the finisher) |
|---|---|---|
| Dona Neide | hot-pink comet trails with hand-drawn sparkles, like stickers | Chinelada Teleguiada (homing flip-flop) · Olhar de Vó (frame goes black-and-white, opponent freezes) · **Chinelo Meteoro** (a giant flaming flip-flop falls from the sky) |
| Kauã | electric yellow, lightning drawn as GPS route lines with map pins | Entrega Expressa (zigzag dash, afterimages) · Mochila Térmica (backpack fires glowing boxes) · **Relâmpago Prioritário** (crosses the screen in one frame) |
| Mestre Brisa | white and teal, wind drawn as calligraphy brush strokes | Meia-Lua de Vento (crescent wind blade) · Ginga Furacão (whirlwind) · **Rabo de Arraia** (wind forms a giant stingray) |
| Tio Brasa | ember orange, fire drawn as glowing grill-grate lines | Espeto em Brasa (red-hot thrust) · Fumaça de Domingo (smoke ring) · **Churrasco Vulcânico** (ground cracks into a glowing grill grate) |
| Curupira | leaf green and amber fireflies with light trails | Pegada Trocada (appears behind you) · Mata Viva (vines) · **Enxame de Vagalumes** (fireflies form a giant jaguar) |
| Boitatá | blue-white flame ribbons on night blue | Olhos de Fogo · Onda Azul · **Espiral Fátua** |

---

## Fight 7: "Revanche" (Dona Neide vs Kauã, with specials), 20 s

Uses the same start frame as Fight 1.

> Hand-drawn 2D anime fight, sakuga style, crisp linework, cel shading, smear frames, speed lines, colour-inverted impact frames, dynamic camera. Painted golden-hour hillside street in Brazil.
> Effects: the grandmother's powers are hot pink, drawn as thick comet trails with tiny hand-drawn sparkles. The courier's powers are electric yellow, his lightning drawn as glowing GPS route lines with map-pin sparks, not normal lightning bolts.
> 0–3 s: Standoff. The courier grins and shouts in Brazilian Portuguese: "Entrega Expressa!" He zigzags around her at lightning speed, leaving a glowing yellow route line on the ground and six afterimages circling her.
> 3–7 s: All six afterimages flip open their yellow backpacks and fire a barrage of glowing delivery boxes at her. Without looking, she swats every box with the flip-flop; each one bursts into pink sparkles.
> 7–10 s: Close-up: her glasses flash white. The whole frame drains to black-and-white except her pink; the courier freezes mid-air, one sweat drop falling.
> 10–15 s: She calmly flicks the flip-flop straight up into the sky and says flatly in Brazilian Portuguese: "Chinelo Meteoro." The clouds split; a gigantic flaming pink flip-flop falls like a meteor. 0.3 s slow motion before impact, colour-inverted impact frame, huge shockwave of pink sparkles.
> 15–20 s: Dust clears: the courier lies in a flip-flop-shaped crater, dizzy, still holding up the paper bag. A normal flip-flop drops back into her hand. She takes the bag and says: "Uma estrela." Door closes.
> Sound: electric crackle, phone notification pings, cardboard thuds, rubber slap with an enormous bass boom, a distant dog barking.
> [paste Consistency + Avoid]

---

## Fight 1: "A entrega atrasou" (Dona Neide vs Kauã Relâmpago)

The test of comedy plus spectacle. Kauã delivers her pastel 40 minutes late.

**Step 1, fighter cards** (one image each):

> Full-body character sheet, vertical 9:16, Japanese 2D anime style, crisp clean linework, cel shading, vibrant colours, plain warm background. A Brazilian grandmother about 70 years old, small and round, floral blue-and-white housedress, pink hair curlers, reading glasses hanging on a beaded chain, fluffy house slippers, holding one rubber flip-flop in her right hand, calm half-closed eyes, tiny unimpressed smile.

> Full-body character sheet, vertical 9:16, Japanese 2D anime style, crisp clean linework, cel shading, vibrant colours, plain background. A 19-year-old Brazilian motorbike courier, lean, green jacket, big square yellow thermal delivery backpack, scuffed white helmet with a cracked visor pushed up, sneakers, phone in one hand, cocky grin, tiny lightning sparks around his shoes.

**Step 2, start frame** (both of them):

> Vertical 9:16 anime key frame, crisp linework, cel shading. Narrow residential street in a Brazilian hillside neighbourhood at golden hour, colourful houses, hanging wires. On the left, the grandmother from the reference, standing in her doorway, arms crossed, flip-flop in hand. On the right, the courier from the reference, stopped on his motorbike, holding out a small paper bag. Tense standoff, dramatic low angle.

**Step 3, video** (start from that frame; 15 s first):

> Hand-drawn 2D anime fight, sakuga style, crisp lines, cel shading, dynamic camera.
> 0–3 s: Close-up of the grandmother's face, totally calm. She says in Brazilian Portuguese, flatly: "Quarenta minutos, meu filho." The courier, nervous: "O app travou, tia!"
> 3–6 s: He panics and zips away at lightning speed, leaving yellow afterimages down the street. Camera whips to follow.
> 6–10 s: The grandmother, not moving her feet, throws the flip-flop. It curves around a corner like a boomerang, trailing a pink streak. Slow motion for 0.3 s at the moment of impact on the back of his helmet; white impact frame; comic shockwave.
> 10–15 s: He tumbles in a cartoon dust cloud and lands sitting on the kerb, dizzy, still holding the paper bag up. The flip-flop flies back into her hand. She takes the bag, nods once, closes the door.
> Sound: whoosh, electric crackle, rubber slap with a huge bass boom, dog barking far away.
> [paste Consistency + Avoid]

**45 s version:** add a middle part where he dodges three flip-flop throws at lightning speed across rooftops before the fourth one curves back and gets him.

---

## Fight 2: "Roda no telhado" (Mestre Brisa vs Tio Brasa)

Pure spectacle; tests choreography, wind against fire, and the camera.

**Fighter cards:**

> Full-body character sheet, vertical 9:16, 2D anime style, crisp linework, cel shading. A capoeira master in his 40s, athletic, bare chest, white capoeira trousers with a corded belt, grey-streaked dreadlocks tied back, calm smile, barefoot, faint swirling wind lines around his legs.

> Full-body character sheet, vertical 9:16, 2D anime style, crisp linework, cel shading. A huge Brazilian uncle in his 50s, barrel chest, red-and-white striped apron over a tank top, thick moustache, flip-flops, holding a long iron skewer like a fighting staff, the tip glowing orange-red, tiny embers floating.

**Video** (start frame: both of them on a flat rooftop at sunset, the sea far away):

> 2D anime fight, sakuga style, dramatic sunset light, rooftop of a hillside city above the ocean.
> 0–3 s: Wide shot. The capoeira master sways in ginga rhythm; the uncle plants the glowing skewer, and a ring of embers bursts out. A berimbau twang.
> 3–8 s: The uncle swings the skewer; arcs of fire. The master cartwheels under them, his spinning kick throws a crescent wind blade that splits the fire in two.
> 8–12 s: Close exchange, camera circling: skewer blocks, kick, block, kick. Impact frames on each clash, sparks, 0.3 s slow motion on the third clash.
> 12–15 s: Both are pushed back sliding; they stop, breathing hard, and both grin. The uncle says in Brazilian Portuguese: "Depois a gente come." Freeze on the two grins against the sunset.
> Sound: berimbau, roaring fire, wind whoosh, metal clang, a distant crowd cheering.
> [paste Consistency + Avoid]

---

## Fight 3: "Guardião da mata" (Curupira vs Boitatá)

The epic one: night, glowing light, Brazilian folklore. Tests big-scale effects and whether the backwards feet survive.

**Fighter cards:**

> Full-body character sheet, vertical 9:16, 2D anime style, crisp linework, cel shading, night forest background. A small fierce forest guardian boy from Brazilian folklore, wild flaming orange hair like fire, green leaf clothing, glowing amber eyes, and both feet clearly pointing backwards (heels in front, toes behind), fireflies around him.

> Vertical 9:16 2D anime creature design, crisp linework. A gigantic serpent made entirely of blue-white flame, glowing white eyes, its body coiling through dark tree trunks, lighting the forest in cold blue light.

**Video:**

> 2D anime epic battle, night rainforest by a river, deep greens, blue firelight against orange hair-fire.
> 0–3 s: Low angle: the guardian boy lands on a branch, backwards footprints glowing behind him. Far away, the trees light up blue.
> 3–7 s: The fire serpent bursts out of the trees, coils, roars; a wave of blue flame races across the river toward the boy.
> 7–11 s: The boy runs straight into the flames; vines shoot up from the river and wrap the serpent's jaws. Impact frame, 0.3 s slow motion as the vines tighten, steam bursting.
> 11–15 s: The serpent's flame shrinks to a calm glow; it bows its head. The boy pats its nose and says in Brazilian Portuguese: "A mata é minha. Vai dormir." Hundreds of fireflies rise.
> Sound: jungle night, roaring flame, river splashes, vines snapping tight, deep drum hit.
> [paste Consistency + Avoid]

---

## Fight 4: "Dia de feira" (Dona Neide vs a giant robot)

The unbeatable-grandma series hook. The robot is generic, not any known design.

**Video** (start frame: Dona Neide with a full shopping bag of vegetables and a pastel in her hand, at a street market; a huge plain grey boxy robot rising behind the stalls):

> 2D anime action comedy, street market, bright daylight, fruit stalls with colourful awnings.
> 0–3 s: Vendors run screaming; the giant grey boxy robot stomps between the stalls, its red eye scanning. The grandmother, unbothered, takes a bite of her pastel.
> 3–7 s: The robot fires a red laser; it hits a melon stall right beside her. She looks at the ruined melons, then slowly up at the robot. Close-up: her glasses flash.
> 7–11 s: She puts the shopping bag down carefully, then throws the flip-flop. It flies straight up through the robot's chest and out of its head with a huge impact frame. 0.3 s slow motion.
> 11–15 s: The robot topples backwards in slow motion and lands with a dust cloud. The flip-flop lands back in her hand. She picks up her bag and says in Brazilian Portuguese: "E o melão, quem paga?"
> Sound: crowd panic, heavy robot stomps, laser whine, rubber slap with an enormous boom, a market vendor shouting.
> [paste Consistency + Avoid]

---

## Fight 5: style test, Fight 1 in ink

The viral trick: the same fight in different art styles. Take Fight 1's video prompt and replace its first line with:

> Traditional Japanese sumi-e ink painting animation, black brush strokes on rice paper, splashes of ink on every impact, a single red accent colour for the flip-flop.

Other styles worth a draft: "1990s cel anime, film grain, VHS colour" or "paper cut-out stop-motion".

---

## Fight 6: a 6–8 s loop (cheapest test)

One hit; the ending flows into the start, for a looping Short.

> 2D anime, crisp linework. The grandmother from the reference stands still in her doorway. Without looking, she throws her flip-flop off-screen to the right; 1 second of calm; it flies back in from the left trailing a pink streak and lands in her hand exactly as at the start. Camera locked, slight push-in. Sound: whoosh, a distant boom, a slap into the palm. The last frame matches the first frame.
> [paste Consistency + Avoid]

---

## Checklist for each try (send this back to me)

```
Fight #: ___  Draft or 1080p: ___  Length: ___ s  Credits used: ___
Faces stayed the same (1-5):
Outfits/props stayed the same (1-5):
Hits were readable (1-5):
Melting/morphing moments (timestamps):
Portuguese speech: right words? natural? lips in sync?
Did it follow the shot list, or invent its own?
Would you watch it to the end? Would a stranger?
Best moment (timestamp):
```

## Rules for the future channel

- Only our own fighters and public-domain folklore. Never "X vs Y" with someone else's characters or real people: Content ID, no ad revenue, strikes.
- No blood; cartoon impact only.
- It's openly AI-made. It belongs on its own channel, never on Cubópolis.
- YouTube's synthetic-media label: needed for realistic content, not usually for anime. Check again at upload time.

---

## Fight 8: "Meia-noite no telhado" (Mestre Brisa vs Tio Brasa), epic style, 30 s

The serious, high-budget look: night, rain, elemental effects drawn like woodblock prints. Four beats only, so it's never confusing. Describe the techniques; never name an anime or studio in a prompt.

**Start frame** (make it in the new style; it sets the look for the whole video):

> Vertical 9:16 dark cinematic 2D anime key frame, high-budget TV anime fight quality, thick ink-brush shading, rim lighting, heavy contrast. Night, light rain, a flat rooftop in a Brazilian hillside city, paper lanterns glowing, the sea and city lights far below. On the left, a capoeira master in his 40s, bare chest, white capoeira trousers with a corded belt, grey-streaked dreadlocks tied back, barefoot, in a low ginga stance, pale teal wind curling around his legs like brush strokes. On the right, a huge Brazilian uncle in his 50s, red-and-white striped apron over a tank top, thick moustache, flip-flops, holding a long iron skewer like a staff, its tip glowing orange, embers floating. They face each other. Low angle, rain catching the light.

**Video** (30 s, start from that frame):

> Hand-drawn 2D anime fight, sakuga style, dark cinematic 2D anime at the quality of a high-budget TV anime fight episode: thick ink-brush shading, elemental effects drawn like Japanese woodblock prints (curling ukiyo-e waves, flames and wind), glowing particles, rim lighting, heavy contrast, rough sketchy black-and-red impact frames, slight chromatic aberration on hits. Dynamic 3D camera sweeping around the fighters.
> Effects: the capoeira master's wind is pale teal and white, drawn as calligraphy brush strokes that hang in the air for a moment. The uncle's fire is ember orange, drawn with glowing grill-grate lines and floating ember dots.
> 0–6 s: Slow push-in through the rain. Silence, then a single berimbau twang. The skewer tip flares; the master's wind gathers around his feet.
> 6–13 s: The uncle charges and shouts in Brazilian Portuguese: "Espeto em Brasa!" A red-hot thrust leaving a trail of embers. The master sways under it in slow motion, raindrops frozen in the air, then spins: "Meia-Lua de Vento!" A crescent of brush-stroke wind slices the fire trail in half. Both slide back to their sides.
> 13–21 s: The uncle raises the skewer high and slams it down: "Churrasco Vulcânico!" The roof cracks into a giant glowing grill-grate pattern and pillars of fire erupt in a line toward the master. The master closes his eyes; the wind around him goes still.
> 21–30 s: The master flips upside down into a spinning kick: "Rabo de Arraia." The wind takes the shape of a giant translucent stingray drawn in brush strokes and sweeps through the fire, putting it out. Black-and-red impact frame. Steam and rain. Both stand, breathing hard, and grin.
> Sound: rain, berimbau, roaring fire, wind howl, deep taiko hits on each special, silence right before the finisher.
> Each character keeps exactly the described look in every shot: same face, hair, outfit and colours from the first frame to the last. Hands with five fingers. Every hit is readable: wind-up, impact frame, reaction. One continuous location; each fighter keeps their side of the frame and the camera never crosses the line between them; one attack at a time, never two at once.
> No blood, no gore, no text, no logos, no watermark, no subtitles, no extra characters, no morphing faces.
