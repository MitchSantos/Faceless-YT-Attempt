# Overnight progress (Dec 18, 2026)

Short version: the camera now reliably shows whoever is talking, lines are no longer rushed, the script
reviewers stopped going in circles, and a new episode was written and rendered under the new story
rules. Two things need you (at the bottom).

## What changed

**Camera.** I added rules plus an automatic audit. It checks every spoken line every 0.3 s:
- the speaker is on frame and not at the edge;
- they face us;
- nobody blocks them;
- the camera isn't inside a body;
- every pop and fall happens on screen.

| Episode | Before | Now |
|---|---|---|
| Bento | 7/9 lines clean | 8/9 |
| Bop | 6/9 | 8/10 (one problem is new: the stricter pop check flags it) |
| Pip | 9/10 | 10/10 |
| New episode | 7/10 | 10/10 |

The old 3-checks-per-line audit said 9/9. The denser one is stricter, so these numbers are lower but
truer.

The rules:
- The face we see is the face we hear.
- The speaker faces the lens.
- The camera is never inside a body.
- Nobody hops across the lens.
- No shot of the back of someone's head.
- Characters finish their line before walking off or turning their back.
- White flashes are capped. Fallen characters are filmed from above, so their face shows.
- A story beat stays on its cause: when Bop pops, the shot shows Bop *and* the speaker.
- A pop is filmed from the front of whoever just lied, so their face and the pop share the frame.
- A line that names Bop ("se mentir, o Bop ESTOURA!") shows Bop.

The audit now runs before every render. If it fails, the scene is re-staged once automatically, before any render money or time is spent.

**Pacing.** Rules used to be read at 4+ words/s and kids lose them. The voice step now catches rushed
takes, re-rolls them, then gently slows them to about 3.2 words/s with the pitch kept.
ElevenLabs v3 ignores its own speed setting, so this is done on the audio.

**Staging.** The stager now sees the story card: rule, turns, ending. It is told that each turn's
effect must be on screen.
- A pop knocks over exactly one person, the nearest within 1.6 m. Others nearby step back.
  (Before, it floored whoever was close, even the wrong character.)
- The fallen character bounces back up about a second later. They used to lie there for 12 s.
- A wrong "uh-oh" puff now visibly deflates.
- Captions colour the keyword in the speaker's colour.

**Reviewers.** The panel used to block a script whenever two kids each stumbled on *different*
lines. That made an endless whack-a-mole: fix one line and another got flagged. Now a line blocks
only if 2+ reviewers trip on the *same* line. I replayed this on 12 past rounds: real confusion
("Eu sou mais alta que você", flagged by all 3) still blocks.

**Animation.** I found a CC0 copy of Quaternius's Universal Animation Library (46 real motion clips)
and baked it onto our block characters:
- Talking characters now gesture with a real talking motion instead of a canned point or shrug.
- Walking uses a real walk cycle, with arms and legs swinging together.

Licence and source are in `assets/clips/`.

**Camera through bodies.** Testing the walk turned up an older bug. A camera that travels with a
walking character could pass straight through a bystander, giving solid black frames. The checks
now test the camera's real moving path, and the audit flags any shot where the lens meets a body.

**Faces.** Mouths now change with emotion: a frown when brows go down, an "O" when someone falls or
flinches. Lip-sync is still timed to the real words.

**Bug fix.** Name tags were mirrored in the first shot of every episode.

## New episode: "O Bop estoura quando alguém mente"

The rule is "Bop pops whenever someone lies". The cast is Pip and Lumi, with no Moss (see below). The
script went through 14 review rounds. The kids now laugh at the setup ("Tá. Eu sou um dinossauro.")
and at the twist ("Pera... EU SOU BOM?!").

The editor still rated it 6-7/10 and contradicted itself between rounds. I rendered a 540p draft
anyway (flagged `--allow-unshipped`), because the real test is whether a cold viewer can retell it
from the video. See `episodes/o-bop-estoura-quando-algu-m-mente/report.md`.

**Cold-viewer results.** Three isolated viewers watch the draft and retell it. A judge compares each
retelling to the story card. A pass needs 2 of 3.

| Render | Result | What changed / what they still missed |
|---|---|---|
| 1 | 0/3 | Lost early; the rule wasn't clear |
| 2 | 0/3 | Endings now match 2/3 |
| 3 | 0/3 | Turn 1 reads; the "horrível" pop was filmed from behind Pip, so nobody linked it to the lie |
| 4 | 0/3 | **All 3 now state the rule correctly** ("Bop is a lie detector"). Bop is shown in the hook. Pip's face is in the frame when it pops |

What still fails after render 4:
1. Viewers think *Pip* says "Eu sou um dinossauro" (it's Lumi). Her line needs her face, on her own shot.
2. They still read "Sou um inventor HORRÍVEL" as true. The pop lands 0.6 s after the line, and "Pera... EU
   SOU BOM?!" starts right after it, so the pop gets read as part of the next beat. Next fix: the pop
   lands on the last word, with a beat of silence before the next line.
3. Nobody notices Bop swelling before Lumi's "...mais ou menos". It needs a dedicated shot on Bop.
4. The hook is still misheard as "vou à pistola" by speech-to-text. Possibly a voice re-take.

This is a story-clarity problem now, not a broken-camera problem. Each render fixes the specific things the
viewers name.


## Needs you

1. **Render farm: working (thanks for approving).** It runs on Modal GPUs (L40S) and has these caps:
   - $15/month
   - $4/day
   - $2.50/job
   - preview resolution only

   The full 27 s draft takes **3 minutes instead of ~70 on this CPU**, at twice the samples, for about
   $0.42. Total spent so far: $0.56. I fixed 4 farm bugs along the way:
   - the submit endpoint rejected every request;
   - the motion clips were missing from the image;
   - the OptiX denoiser failed, so it now uses OpenImageDenoise;
   - a job could start before its timeline was saved.
2. **Moss's name.** Text-to-speech says "Moss" and speech-to-text hears Moço / Boss / Vamos. I tried 4
   spellings and none came through reliably. Either listen and tell me if it sounds right to you, or
   we rename him to something unambiguous in Portuguese (e.g. "Musgo" is the literal meaning).
3. **Voice A/B.** Still waiting on your pick of the 4 samples I sent (v3 per line vs v4 dialogue).

## Still on the list
- More clips: hit reactions, jumps, falls.
- Dressed sets from CC0 kits. Kenney's site isn't reachable from here, so I'm looking for GitHub
  mirrors with clear licences.
- Remotion finishing layer.
