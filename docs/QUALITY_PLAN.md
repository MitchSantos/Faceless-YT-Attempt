# Cubópolis quality plan (Dec 18, 2026)

Why the first 7 renders failed, from four research passes, and the order we fix it in.

## Diagnosis

- **Story:** scripts stack 3-4 invented rules per Short, hide key facts in `premise`, and need multi-step inference (a 9-year-old retells Bento as "he got a light, then got zapped too?"). Reviewers read the writer's own ON SCREEN text, so they judge the imagined picture. The panel flagged the confusing lines in all three episodes, but `decide()` never reads `confusing`. Bop and Pip were rendered with `--allow-unshipped` despite NOT GOOD ENOUGH scripts.
- **Staging:** fixed slots ignore story geography (Pip always inside Bop's pop radius, so he's knocked flat at 4 s); the stager never sees the premise (put the power beam on the powerless hero); effects change meaning mid-episode; causes and effects land off screen.
- **Camera:** free placement leads to backs of heads, clipping, occlusion. Re-staging moved the problems around (4/10 before and after).
- **Voice:** one ElevenLabs v3 call per short line (worst case for intonation); rules rushed at 3.5-4.4 words/s, jokes dragged at 1.0-1.5; the gauntlet timed everything at a flat 2.4 w/s.
- **Look:** hand-keyed procedural motion, weak faces, empty procedural sets.
- **Speed:** CPU rendering, ~5 h per Short, so one feedback round a day.

## Plan (in order)

1. **Fast loop.** Modal GPUs: GitHub Actions only deploys (within Actions terms); each render is an HTTPS call to one `*.modal.run` endpoint. Chunked frames over up to 10 L40S, Cycles OptiX + denoise; low-res EEVEE previews if EEVEE works headless. Target: preview in minutes, final in ~10 min, ~$1-4 per final inside the $30 credit, with a Modal budget cap.
2. **Regression set.** Every change re-runs Bop, Bento, Pip and new episodes through the same checks and compares scores, so a fix that breaks something else is caught.
3. **Story rules + Cold Viewer gate.** One rule per Short, shown before used; setup, 2 escalations on the same rule, payoff needing at most one earlier fact; at most 2 speakers + Bop + narrator; role word on first appearance; no English-only puns; a story card (premise, want, 3 cause/effect turns, ending meaning). Cold Viewer: isolated agents see only frames + unlabeled transcript and retell the plot; a judge compares with the story card; must pass 2 of 3. Panel `confusing` flags on setup lines block shipping. No more `--allow-unshipped` renders.
4. **Voice.** A/B on one scene: v3 per line (today) vs v3 dialogue vs eleven_v4 Text-to-Dialogue with timestamps (whole scene in one call, stability ~0.3, sparing English tags, 2-4 seeded takes picked by STT + timing). Per-line words-per-second band gate.
5. **Camera system.** Shot library per scene type (establishing wide, two-shot, over-shoulder, speaker/reactor close-up, prop insert), 180-degree line, eyes in upper third, face toward camera within ±60°, raycast occlusion test, no camera inside bounding boxes, fallback to wide. Causal beats get a held two-shot or wide.
6. **Faces.** Expression atlas (eyes, brows, mouths) on the face, lip sync from Rhubarb (MIT), emotion from script tags, blinks and eye darts.
7. **Animation.** CC0 clips (Quaternius Universal Animation Library, Kenney blocky characters) retargeted onto our rig, plus springs for overlap, anticipation/overshoot easing, idle breathing, held poses on punchlines.
8. **Sets.** 6-10 hand-dressed sets from CC0 kits (Kenney city kits, Poly Haven), recoloured into our own look, with depth layers, fog and grading.
9. **Finishing layer.** Remotion (free at ≤3 people) or HyperFrames (Apache 2.0) for captions, punch-ins, title cards, SFX timing.

## Risks

- YouTube's "mass-produced or repetitive" monetization policy: vary sets, shot patterns and story shapes.
- Recognisable stock assets: recolour and combine.
- Nothing actually Roblox: no R6 proportions + classic face decal, noob colours, Roblox UI/fonts/sounds.
