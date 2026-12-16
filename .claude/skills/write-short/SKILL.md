---
name: write-short
description: Write a Minecraft/Roblox comedy Short script and put it through the isolated review gauntlet (numeric gates, comedy editor, kid/parent audience panel, blind tournament). Use when asked to write, punch up, or review a Short script, or invoked as /write-short <premise>.
---

# write-short

Run the pipeline. Don't write or judge the script yourself in this chat: the point is that the writer and every reviewer are fresh, isolated calls that never see this conversation.

```bash
python3 -m tools.gauntlet.run "<premise>" --game minecraft --variants 3 --rounds 2
```
It prints the path to `scripts/<slug>/report.md`. It takes several minutes; run it in the background.

Then:
1. Read `report.md` and show the user the verdict, the script, the editor's quoted issues and the panel reactions **as written**.
2. Do not soften a NOT GOOD ENOUGH verdict. Do not edit the script by hand to make it pass and then call it reviewed. If the user wants changes, rerun the pipeline with their note added to the premise.
3. If the user wants to keep it, point them to `scripts/<slug>/shotlist.md`: that's what they record in-game.
4. Remind them that the reviewers are **uncalibrated** until `tools/gauntlet/calibrate.py` passes (see docs/GAUNTLET.md).

Kill a premise if it fails twice with an editor verdict of `kill`; propose a different premise instead of grinding on it.
