"""Calibration: can our judges tell a channel's real hits from its real flops?

  python -m tools.gauntlet.calibrate data/reference/Zoomy_prota --k 15

Labels come from views / the channel's own median (controls for channel size), excluding Shorts
under 14 days old. Each hit is paired with a flop from the SAME channel and judged blind, in both orders.
If the judges can't beat a coin flip here, their opinion of OUR scripts is worthless and the report says so.

Caveat: transcripts have no visuals. A lot of Shorts comedy is visual, so this tests the
script-level judgment only. Add frame descriptions (ai-video-vision skill) for a fuller test.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics
from datetime import date, datetime
from pathlib import Path

from . import pairwise, review


def transcript(path: Path) -> str:
    d = json.loads(path.read_text())
    lines = []
    for ev in d.get("events", []):
        txt = "".join(s.get("utf8", "") for s in ev.get("segs", []) or []).strip()
        if txt:
            lines.append(f"[{ev.get('tStartMs', 0) / 1000:05.2f}] {txt}")
    return "\n".join(lines)


def load(folder: Path, lang_pref=("en",), min_age_days=14):
    rows = [json.loads(l) for l in (folder / "index.jsonl").open()]
    out = []
    for r in rows:
        if not r.get("view_count") or not r.get("upload_date") or (r.get("duration") or 0) > 61:
            continue
        if (date.today() - datetime.strptime(r["upload_date"], "%Y%m%d").date()).days < min_age_days:
            continue
        sub = next((folder / s for lp in lang_pref for s in r["subs"] if s.endswith(f".{lp}.json3")), None)
        if not sub:
            continue
        t = transcript(sub)
        if len(t.split()) < 15:  # mostly visual / music: can't judge from text
            continue
        out.append({**r, "text": f"TITLE: {r['title']}\n{t}"})
    med = statistics.median(r["view_count"] for r in out)
    for r in out:
        r["ratio"] = r["view_count"] / med
    return sorted(out, key=lambda r: -r["ratio"])


def wilson(k: int, n: int, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (round(c - h, 3), round(c + h, 3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--k", type=int, default=15, help="hits and flops per channel")
    ap.add_argument("--judges", default="opus,sonnet")
    ap.add_argument("--editor", action="store_true", help="also test the absolute editor score")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    random.seed(a.seed)
    results, editor_rows = [], []
    for f in a.folders:
        folder = Path(f)
        rows = load(folder, ("en",) if "dagar" not in f.lower() else ("en", "es"))
        if len(rows) < 2 * a.k:
            print(f"{folder}: only {len(rows)} usable Shorts, need {2 * a.k}; lower --k or fetch more")
            continue
        hits, flops = rows[:a.k], rows[-a.k:]
        random.shuffle(flops)
        for h, fl in zip(hits, flops):
            for m in a.judges.split(","):
                r = pairwise.judge(h["text"], fl["text"], m)
                results.append({"channel": folder.name, "judge": m, "hit": h["id"], "flop": fl["id"],
                                "hit_ratio": round(h["ratio"], 2), "flop_ratio": round(fl["ratio"], 2), "result": r})
                print(results[-1])
        if a.editor:
            for r in hits + flops:
                ed = review.editor(r["text"])
                editor_rows.append({"id": r["id"], "hit": r in hits, "score": ed["score"], "verdict": ed["verdict"]})
    decided = [r for r in results if r["result"] != "inconsistent"]
    correct = sum(r["result"] == "x" for r in decided)
    lo, hi = wilson(correct, len(decided))
    summary = {"pairs_judged": len(results), "decided": len(decided), "correct": correct,
               "accuracy": round(correct / max(len(decided), 1), 3), "ci95": [lo, hi],
               "inconsistent_rate": round(1 - len(decided) / max(len(results), 1), 3),
               "TRUSTWORTHY": lo > 0.5}
    if editor_rows:
        hs = [r["score"] for r in editor_rows if r["hit"]]
        fs = [r["score"] for r in editor_rows if not r["hit"]]
        auc = sum((x > y) + 0.5 * (x == y) for x in hs for y in fs) / (len(hs) * len(fs))
        summary["editor_auc"] = round(auc, 3)
    out = Path("data/calibration") / f"{datetime.now():%Y%m%d-%H%M}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"summary": summary, "pairs": results, "editor": editor_rows}, indent=2))
    print(json.dumps(summary, indent=2))
    if not summary["TRUSTWORTHY"]:
        print("Judges did NOT beat chance with 95% confidence. Do not trust their script verdicts yet.")


if __name__ == "__main__":
    main()
