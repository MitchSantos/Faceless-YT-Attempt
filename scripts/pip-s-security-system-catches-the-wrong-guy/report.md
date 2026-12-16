# Pip's security system catches the wrong guy

Premise: Pip builds a 'totally safe' redstone security system for his house

## Verdict: NOT GOOD ENOUGH YET

Blocking reasons:
- editor still has 3 quoted issue(s) open at 7/10

```
TITLE: Pip's security system catches the wrong guy
GAME: minecraft

[00.00-01.48] Pip: "Nobody gets in. Ever." [sfx: redstone ticking hum]
    ON SCREEN: Frame 0: wide shot of a small oak house covered in redstone dust, with repeaters and dispensers sticking out of every wall. The front is an iron door with a red carpet welcome mat. A plain wooden back door with no redstone is clearly visible on the side. Pip stands in front with his arms out.
[01.48-03.63] Moss [deadpan]: "You have a back door." [hold 0.3s]
    ON SCREEN: Moss slowly turns his head. Quick pan to the plain wooden back door.
[03.63-06.23] Pip: "Back doors are for cowards. Level one!" [sfx: egg throw, chicken cluck]
    ON SCREEN: Pip throws an egg. A chicken spawns and waddles onto a stone pressure plate on the path.
[06.23-07.53] (no dialogue) [sfx: pressure plate click, arrow thunk, egg plop]
    ON SCREEN: Click. A dispenser fires one arrow and it misses the chicken by a block. The chicken looks at the arrow, then lays an egg right on the pressure plate.
[07.53-10.12] Pip: "Warning arrow. She's been warned. Level two!" [sfx: lever click, zombie groan]
    ON SCREEN: Pip pulls a lever. A zombie from a spawn egg shuffles onto a slime block pad by the door.
[10.12-11.62] (no dialogue) [sfx: piston BOING, fading zombie groan]
    ON SCREEN: A sticky piston shoves the slime block up and the zombie launches into the sky and out of frame. The camera tilts up after it, then back down.
[11.62-12.39] Moss [deadpan]: "Okay." [hold 0.4s]
    ON SCREEN: Close on Moss. He blinks once.
[12.39-16.46] Pip: "Level three only hits strangers. It knows my footsteps. We're close." [sfx: footsteps on wool]
    ON SCREEN: Pip pats the iron door like a pet and strolls onto the red carpet welcome mat.
[16.46-18.96] (no dialogue) [sfx: iron bars clank, water splash, rapid snowball thwaps]
    ON SCREEN: Click. Iron bars drop around Pip and cage him in. A dispenser above dumps a water bucket on his head. Four dispensers rapid-fire snowballs at him from every side.
[18.96-21.04] Pip [sighs]: "We are not close." [hold 0.6s] [sfx: snowball thwap]
    ON SCREEN: Pip in the cage, soaked, with snowballs bouncing off his face.
[21.04-22.90] Pip [panicked]: "Moss! Off lever's inside! Hurr—" [sfx: thwap]
    ON SCREEN: Pip presses his face to the bars. A snowball hits him mid-word.
[22.90-25.90] (no dialogue) [sfx: wooden door creak, cake munch]
    ON SCREEN: Moss calmly walks around the side, opens the plain wooden back door and steps in. Cut to the front window: Moss sits inside at a table with a placed cake, takes a bite, and looks out at Pip.
[25.90-27.07] Moss [deadpan]: "Coward." [hold 0.8s] [sfx: munch, distant thwap]
    ON SCREEN: Close on Moss in the window, chewing, with one cake slice missing. Behind him the off lever sits on the wall, untouched. Outside, one more snowball hits Pip.

ENDING TYPE: punchline
```

Runtime estimate: 27.1s
Gate warnings: static beat 12.39-16.46s: nothing new on screen for 4.1s

## Editor: ship 7/10
Swipe at: Nones, The hook works: the back door is visible and called out at 1.5s, which makes viewers ask "will that matter?" A new trap fires every 2–3 seconds with a different result each time (miss, launch, self-own), and the setup pays off at the end. The weakest spot is the dead "Okay." beat at 11.62s, but it's only 0.8s and the 'knows my footsteps' setup follows right after.
- "Okay.": Major. This is a flat, generic reaction right after the biggest visual laugh so far (the zombie launch). Moss's deadpan adds nothing here and burns a beat where a second laugh could go. → Moss [deadpan, still looking up]: "He lives up there now."
- "Level three only hits strangers. It knows my footsteps. We're close.": Minor. It explains the joke twice: 'only hits strangers' and 'knows my footsteps' say the same thing. That slows the setup and delays 'We're close,' the line that 'We are not close.' pays off. → Pip: "Level three knows my footsteps. We're close."
- "Coward.": Minor. The callback lands, but it's unclear whether Moss is insulting Pip or proudly claiming the label after using the back door. The cake, which is the real image of the ending, isn't part of the punchline. → Moss [deadpan, raises cake slice]: "Cowards get cake."

## Panel
- **swiper_11**: swipe=None, laughs=['Pip [sighs]: "We are not close."', 'Moss [deadpan]: "Coward."'], rewatch=False, block=[]. _Okay the zombie getting yeeted into the sky and Pip being SO confident then getting caged is pretty good, and Moss just eating cake in the back door is a solid payoff. Start is a little slow with the setup, but I'd have stayed and probably sent it to one friend._
- **slapstick_8**: swipe=None, laughs=['Okay.', 'Coward.'], rewatch=False, block=[]. _The zombie flying into the sky and Pip getting caged and splashed and snowballed was funny. Moss eating cake while Pip got pelted was the best part. I'd probably stay to the end._
- **parent**: swipe=None, laughs=["Warning arrow. She's been warned. Level two!", 'Coward.'], rewatch=True, block=[]. _Harmless cartoon Minecraft slapstick: snowballs, a launched zombie and a smug friend eating cake. Pip's own trap catches him, so it's more silly than mean. There's no scare, no buying pitch and nothing dumb to copy. The setup and payoff are tidy, but it's still pretty standard Minecraft filler. I'd be fine with it on repeat._

## Variants
- V1 (winner): Pip's security system catches the wrong guy | rounds=3 | editor=7 | ship=False | angle: The confident character's plan escalates in three steps; the deadpan friend's tiny reaction is the final punch.
- V2: Pip builds a totally safe house | rounds=3 | editor=7 | ship=False | angle: A game mechanic (mob AI, redstone, villager trading, physics) takes the plan literally and backfires.
- V3: Pip gets locked out by his own security system | rounds=3 | editor=7 | ship=False | angle: A status reversal: the character who is in charge ends up the butt of the joke, set up from the first line.

Blind tournament points: {'V1': 2.5, 'V2': 2.0, 'V3': 1.5} (judge inconsistency rate 0.83; high values mean the judges couldn't tell them apart)

> Uncalibrated: until tools/gauntlet/calibrate.py shows the reviewers can rank real hits above real flops, treat these scores as opinions, not predictions.