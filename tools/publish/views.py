"""Public view counts of our Shorts, matched with their publish times. No login: reads the channels' public Shorts pages.
python3 -I tools/publish/views.py        prints a table and appends it to docs/stats/views.tsv (one row per video and check)"""
import datetime as d, glob, json, re, subprocess, time
from pathlib import Path
R = Path(__file__).resolve().parents[2]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
MUL = {"thousand": 1e3, "million": 1e6}

def page(handle):
    """{video id: views} of the newest ~48 Shorts"""
    s = subprocess.run(["curl", "-s", "-m", "30", "-A", UA, "-H", "Accept-Language: en-US,en",
                        f"https://www.youtube.com/@{handle}/shorts"], capture_output=True, text=True).stdout
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", s, re.S); got = {}
    def walk(o):
        if isinstance(o, dict):
            x = o.get("shortsLockupViewModel")
            if x:
                i = re.search(r'"videoId": "([\w-]{11})"', json.dumps(x))
                v = re.search(r", ([\d.,]+|No) ?(thousand|million)? views?\b", x.get("accessibilityText", ""))
                if i and v:
                    got[i.group(1)] = 0 if v.group(1) == "No" else int(float(v.group(1).replace(",", "")) * MUL.get(v.group(2), 1))
            for y in o.values(): walk(y)
        elif isinstance(o, list):
            for y in o: walk(y)
    if m: walk(json.loads(m.group(1)))
    return got

now = d.datetime.now(d.timezone.utc); cards = []
for f in glob.glob(str(R / "publish_queue/*.json")):
    q = json.load(open(f))
    if isinstance(q, dict) and q.get("video_id"): cards.append((q.get("publish_at") or "", Path(f).stem, q["video_id"]))
log = R / "docs/stats/views.tsv"; log.parent.mkdir(exist_ok=True)
if not log.exists(): log.write_text("checked\tchannel\tcard\tvideo_id\tpublished\thours\tviews\n")
with open(log, "a") as out:
    for h in ("CuboLabs", "Little_Lamb_Stories", "NightmareMinute"):
        got = page(h) or time.sleep(5) or page(h); print(f"== {h}: {len(got)} public Shorts read")
        for at, card, i in sorted(cards):
            if i in got:
                hrs = "" if not at else round((now - d.datetime.fromisoformat(at.replace("Z", "+00:00"))).total_seconds() / 3600)
                print(f"  {card:22} {hrs!s:>5} h {got[i]:>9,}")
                out.write(f"{now:%Y-%m-%dT%H:%MZ}\t{h}\t{card}\t{i}\t{at}\t{hrs}\t{got[i]}\n")
        time.sleep(3)
