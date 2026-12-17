"""Step 1: simple searches -> channels that keep showing up."""
import json, subprocess, collections, urllib.parse, sys
OUT = "data/research"
Q = ["roblox shorts", "minecraft shorts", "roblox story", "minecraft animation", "roblox animation",
     "roblox story shorts", "minecraft story", "roblox história", "minecraft animação", "historia roblox",
     "roblox shorts brasil", "minecraft shorts português", "roblox animação"]
rows = []
for q in Q:
    for kind, url in [("any", "ytsearch60:" + q),
                      ("shorts", "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q) + "&sp=EgIQCQ%253D%253D")]:
        r = subprocess.run(["yt-dlp", "--flat-playlist", "--playlist-end", "60", "-J", url], capture_output=True, text=True, timeout=300)
        try:
            ents = json.loads(r.stdout).get("entries", [])
        except Exception:
            print("fail", q, kind, r.stderr[-200:], file=sys.stderr); continue
        for rank, e in enumerate(ents):
            rows.append({"q": q, "kind": kind, "rank": rank, "id": e.get("id"), "title": e.get("title"),
                         "channel": e.get("channel") or e.get("uploader"), "channel_id": e.get("channel_id"),
                         "views": e.get("view_count"), "duration": e.get("duration"), "url": e.get("url")})
        print(q, kind, len(ents), flush=True)
json.dump(rows, open(f"{OUT}/search.json", "w"), ensure_ascii=False, indent=0)
