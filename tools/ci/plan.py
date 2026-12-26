"""Turn the render_queue/*.json files changed by the last push into a GitHub Actions matrix.

A queue file: {"script": "fila", "overlay": "fila_overlay", "frames": 1140, "end": 47.5,
               "res": "720x1280", "samples": 16, "chunks": 16, "out": "cubolab_fila.mp4"}
To finish a video of which some pieces are missing: "only": ["217-252", ...] renders just those frames and "from_run": "<run id>"
takes the rest from that earlier run (pieces are kept for a day); "a,b" takes run a and then run b on top of it. Frames rendered again replace the earlier ones.
"""
import json
import subprocess
import sys

changed = subprocess.run(["git", "diff", "--name-only", "--diff-filter=AM", "HEAD~1", "HEAD", "--", "render_queue"],
                         capture_output=True, text=True, check=True).stdout.split()
chunks, jobs = [], []
for path in changed:
    if not path.endswith(".json"):
        continue
    q = json.load(open(path))
    slug = path.split("/")[-1][:-5]
    n, k = int(q["frames"]), max(1, min(int(q.get("chunks", 16)), 48))
    size = -(-n // k)
    parts = q.get("only") or [f"{a}-{min(a + size - 1, n)}" for a in range(1, n + 1, size)]
    for c, part in enumerate(parts):
        chunks.append({"slug": slug, "script": q["script"], "res": q.get("res", "720x1280"),
                       "samples": int(q.get("samples", 16)), "c": f"x{c}" if q.get("only") else c, "frames": part})
    jobs.append({"slug": slug, "script": q["script"], "overlay": q["overlay"], "end": q.get("end", 45),
                 "res": q.get("res", "720x1280"), "out": q.get("out", slug + ".mp4"),
                 "music": q.get("music", ""), "n": n, "from_run": str(q.get("from_run", "")).split(",")[0], "from_run2": (str(q.get("from_run", "")).split(",") + [""])[1]})
if len(chunks) > 250:
    sys.exit("too many chunks in one push")
print("chunks=" + json.dumps({"include": chunks}))
print("jobs=" + json.dumps({"include": jobs}))
print("any=" + ("yes" if jobs else "no"))
