# The script gauntlet

```
premise
  └─ 3 variants, each from a different comedic angle (writer: isolated call)
       ├─ hard gates (tools/gauntlet/gates.py): hook ≤2 s, 18–45 s, every beat recordable, banned phrases, rhythm
       ├─ comedy editor (isolated): swipe second, ≤3 issues that must QUOTE the script, best line, kill/rewrite/ship
       ├─ panel (isolated): bored 11-year-old, slapstick 8-year-old, parent-in-the-room
       ├─ quote-or-void + generic-critique filter (checks.py): misquoted or vague notes are thrown out
       └─ revise up to 2× with only the surviving critique (writer sees no reviewer identity)
  └─ blind round-robin tournament, both orders, two judges; order-flipping judgments recorded as "inconsistent"
  └─ report.md + shotlist.md
```

**Ship candidate** only if all of these hold:
- the gates pass
- the editor says ship with ≥7 *and* a valid best-line quote
- neither the editor nor the 11-year-old predicts a swipe before 80% of the runtime
- the editor has no fatal or major issues left open (minor polish notes are allowed)

The tournament winner then gets up to 3 polish rounds; a revision that scores lower than the previous version is never kept.
- at least one kid laughs at a real line
- the parent flags nothing

Everything else is "NOT GOOD ENOUGH YET", even if the scores look nice.

## Why it isn't a yes-man
- **Isolation:** every reviewer is a new `claude -p` process with no tools, no CLAUDE.md, no memory, and the script fenced with a random nonce.
- **Framing:** reviewers are told it's a competitor's draft and that the typical score is 4/10.
- **Evidence:** praise without a quote isn't trusted; critique without a real quote is voided.
- **Pairwise in both orders:** position bias shows up as inconsistency instead of a fake winner.

## Known weaknesses (honest list)
- **All judges are Claude models.** Same-family reviewers agree with each other more than they should; the adversarial-debate field test saw exactly this. Add a non-Claude judge (e.g. Gemini) to the tournament.
- **Uncalibrated.** Until `calibrate.py` shows that judges pick real hits over real flops with the 95% lower bound above 50%, the scores are opinions.
- **Text only.** Visual comedy is invisible to a script reviewer. The rendered-video review (ai-video-vision skill) is the next layer.

## Calibrating (run on your own computer)
From a cloud server, YouTube blocks video pages with a "confirm you're not a bot" check, but it works from a home connection:
```bash
pip install yt-dlp
python3 tools/corpus/fetch.py @Zoomy_prota en 150
python3 tools/corpus/fetch.py @dagar-minecraft es 150     # Spanish; also pulls YouTube's English auto-translation
python3 -m tools.gauntlet.calibrate data/reference/Zoomy_prota data/reference/dagar-minecraft --k 15 --editor
```
`data/` is gitignored: transcripts belong to their creators and are used only to test our judges.
