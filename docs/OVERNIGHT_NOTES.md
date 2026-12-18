# Overnight progress (Dec 18, 2026)

Short version: the camera now reliably shows whoever is talking, lines are no longer rushed, the script
reviewers stopped going in circles, and a new episode was written and rendered under the new story
rules. Two things need you (at the bottom).

## What changed

**Camera.** I added rules plus an automatic audit that checks every spoken line three times.

| Episode | Before | Now |
|---|---|---|
| Bento | 7/9 lines clean | 9/9 |
| Bop | 6/9 | 9/9 |
| Pip | 9/10 | 10/10 |

The rules:
- The face we see is the face we hear.
- The speaker faces the lens.
- The camera is never inside a body.
- Nobody hops across the lens.
- No shot of the back of someone's head.
- Characters finish their line before walking off or turning their back.
- White flashes are capped. Fallen characters are filmed from above, so their face shows.

The audit now runs before every render. If it fails, the scene is re-staged once automatically, before any render money or time is spent.

**Pacing.** Rules used to be read at 4+ words/s and kids lose them. The voice step now catches rushed
takes, re-rolls them, then gently slows them to about 3.2 words/s with the pitch kept.
ElevenLabs v3 ignores its own speed setting, so this is done on the audio.

**Staging.** The stager now sees the story card: rule, turns, ending. It is told that each turn's
effect must be on screen. Bop's pop only knocks over someone right next to it. Others step back.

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

RESULT_PLACEHOLDER

## Needs you

1. **Render farm approval.** The farm is deployed on Modal and the caps are in place:
   - $15/month
   - $4/day
   - $2.50/job
   - preview resolution only

   This sandbox just needs permission to reach `mitchsantos--render.us-east.modal.run`. I've asked for it
   (an approval prompt in the app). Once approved, drafts take minutes instead of the ~80 min a 27 s
   draft takes on this CPU.
2. **Moss's name.** Text-to-speech says "Moss" and speech-to-text hears Moço / Boss / Vamos. I tried 4
   spellings and none came through reliably. Either listen and tell me if it sounds right to you, or
   we rename him to something unambiguous in Portuguese (e.g. "Musgo" is the literal meaning).
3. **Voice A/B.** Still waiting on your pick of the 4 samples I sent (v3 per line vs v4 dialogue).

## Still on the list
- More clips: hit reactions, jumps, falls.
- Dressed sets from CC0 kits. Kenney's site isn't reachable from here, so I'm looking for GitHub
  mirrors with clear licences.
- Remotion finishing layer.
