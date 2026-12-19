"""Turn the render_queue/*.json files changed by the last push into a GitHub Actions matrix.

A queue file: {"script": "fila", "overlay": "fila_overlay", "frames": 1140, "end": 47.5,
               "res": "720x1280", "samples": 16, "chunks": 16, "out": "cubolab_fila.mp4"}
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
    n, k = int(q["frames"]), max(1, min(int(q.get("chunks", 16)), 18))
    size = -(-n // k)
    for c, a in enumerate(range(1, n + 1, size)):
        chunks.append({"slug": slug, "script": q["script"], "res": q.get("res", "720x1280"),
                       "samples": int(q.get("samples", 16)), "c": c, "frames": f"{a}-{min(a + size - 1, n)}"})
    jobs.append({"slug": slug, "script": q["script"], "overlay": q["overlay"], "end": q.get("end", 45),
                 "res": q.get("res", "720x1280"), "out": q.get("out", slug + ".mp4"),
                 "music": q.get("music", "")})
if len(chunks) > 250:
    sys.exit("too many chunks in one push")
print("chunks=" + json.dumps({"include": chunks}))
print("jobs=" + json.dumps({"include": jobs}))
print("any=" + ("yes" if jobs else "no"))
