#!/usr/bin/env python3
"""Fetch reference Shorts metadata + timed transcripts for calibration.

Usage: python tools/corpus/fetch.py @Zoomy_prota en 150
       python tools/corpus/fetch.py @dagar-minecraft es 150

Writes data/reference/<handle>/index.jsonl and <id>.<lang>.json3 subtitle files.
data/ is gitignored: transcripts belong to their creators and are used only for
internal analysis, never republished.
"""
import json, subprocess, sys, time
from pathlib import Path

handle, lang, limit = sys.argv[1], sys.argv[2], int(sys.argv[3])
out = Path("data/reference") / handle.lstrip("@")
out.mkdir(parents=True, exist_ok=True)
index = out / "index.jsonl"
done = {json.loads(l)["id"] for l in index.open()} if index.exists() else set()

ids = subprocess.run(
    ["yt-dlp", "--flat-playlist", "--playlist-end", str(limit), "--print", "%(id)s",
     f"https://www.youtube.com/{handle}/shorts"],
    capture_output=True, text=True, check=True).stdout.split()

langs = lang if lang == "en" else f"{lang},en"  # non-English: also take YouTube's English auto-translation
for i, vid in enumerate(ids):
    if vid in done:
        continue
    r = subprocess.run(
        ["yt-dlp", "--skip-download", "--write-auto-subs", "--write-subs", "--sub-langs", langs,
         "--sub-format", "json3", "-o", str(out / "%(id)s.%(ext)s"), "--print",
         "%(.{id,title,view_count,like_count,comment_count,duration,upload_date,channel_follower_count})j",
         "--no-simulate", f"https://www.youtube.com/shorts/{vid}"],
        capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        print(f"[{i}] {vid} failed: {r.stderr.strip()[-200:]}", file=sys.stderr)
        continue
    meta = json.loads(r.stdout.strip().splitlines()[-1])
    meta["subs"] = sorted(p.name for p in out.glob(f"{vid}.*.json3"))
    with index.open("a") as f:
        f.write(json.dumps(meta) + "\n")
    print(f"[{i}] {vid} views={meta.get('view_count')} subs={meta['subs']}")
    time.sleep(1)
