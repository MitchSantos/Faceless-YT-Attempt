"""Cubópolis render farm on Modal GPUs.

Deployed by GitHub Actions (.github/workflows/render.yml) whenever the renderer changes; that is the only
step that needs Modal's own client. Renders are then plain HTTPS calls to the web endpoint below, made by
tools/render_farm/client.py.

  POST /submit   {"mode": "video"|"stills", "timeline": {...}, "res": "1080x1920", "samples": 16,
                  "engine": "cycles", "chunk": 150}           -> {"job": id}
  GET  /status/{job}                                          -> {"state", "done", "total", "error"}
  GET  /result/{job}                                          -> video.mp4 (no audio) or stills.zip

Every request needs the header X-Render-Token matching the Modal secret "cubopolis-render-token".
"""
from __future__ import annotations

import json
import os
import subprocess
import uuid
from pathlib import Path

import modal

REPO = "/root/repo"
FPS = 24
JOBS = "/jobs"

# ---- spending fail-safes (enforced here on the server, so no client can skip them) ----
GPU_USD_PER_S = 0.000553 * 1.15    # L40S list price + ~15% for CPU/RAM, rounded up on purpose
MONTH_CAP_USD = 15.0               # refuse new jobs past this (Modal's own $20 budget is the last backstop)
DAY_CAP_USD = 4.0
JOB_CAP_USD = 2.5                  # refuse a job whose estimate is over this
MAX_RES_PIXELS = 720 * 1280        # previews only for now; 1080p comes later
MAX_SAMPLES = 32
CHUNK_TIMEOUT = 900                # a chunk that hangs is killed after 15 min
JOB_TIMEOUT = 2400                 # a whole job is killed after 40 min
EST_S_PER_FRAME = 4.0              # pessimistic GPU seconds per frame until measured

app = modal.App("cubopolis-render")
vol = modal.Volume.from_name("cubopolis-jobs", create_if_missing=True)

gpu_image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("libxrender1", "libxi6", "libxkbcommon0", "libsm6", "libgl1", "libegl1", "libxxf86vm1",
                 "libxfixes3", "ffmpeg")
    .pip_install("bpy==5.3.1", "pillow", "numpy")
    .add_local_dir("tools", f"{REPO}/tools", ignore=["**/__pycache__/**"])
    .add_local_dir("series", f"{REPO}/series")
    .add_local_dir("assets/fonts", f"{REPO}/assets/fonts")
    .add_local_dir("assets/clips", f"{REPO}/assets/clips")        # baked CC0 motion clips (talk, walk)
    .add_local_dir("assets/avatar", f"{REPO}/assets/avatar")
    .add_local_dir("assets/textures", f"{REPO}/assets/textures")
)
web_image = modal.Image.debian_slim(python_version="3.13").pip_install("fastapi[standard]")


def _job(job: str) -> Path:
    p = Path(JOBS) / job
    p.mkdir(parents=True, exist_ok=True)
    return p


def _usage() -> dict:
    p = Path(JOBS) / "_usage.json"
    return json.loads(p.read_text()) if p.exists() else {"gpu_s": {}}


def _spent(month: bool) -> float:
    import datetime as dt
    key = dt.date.today().isoformat()[: 7 if month else 10]
    return sum(v for d, v in _usage()["gpu_s"].items() if d.startswith(key)) * GPU_USD_PER_S


def _bill(seconds: float) -> None:
    import datetime as dt
    vol.reload()
    u = _usage()
    d = dt.date.today().isoformat()
    u["gpu_s"][d] = u["gpu_s"].get(d, 0) + seconds
    (Path(JOBS) / "_usage.json").write_text(json.dumps(u))
    vol.commit()


def _director(tl_path: str, extra: list[str], res: str, samples: int, engine: str) -> None:
    cmd = ["python", f"{REPO}/tools/animation/director.py", tl_path, "--res", res, "--samples", str(samples),
           "--device", "gpu", "--engine", engine] + extra
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"director failed:\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    print(next((l for l in r.stdout.splitlines() if l.startswith("[director]")), ""), flush=True)


@app.function(image=gpu_image, gpu="L40S", timeout=CHUNK_TIMEOUT, max_containers=8, scaledown_window=10,
              volumes={JOBS: vol})
def render_chunk(job: str, f0: int, f1: int, res: str, samples: int, engine: str) -> str:
    import time
    t = time.time()
    jd = _job(job)
    vol.reload()
    tl_path = str(jd / "timeline.json")
    frames = Path(f"/tmp/f_{f0}")
    frames.mkdir(parents=True, exist_ok=True)
    try:
        _director(tl_path, ["--render", str(frames), "--frames", f"{f0}-{f1}"], res, samples, engine)
    finally:
        _bill(time.time() - t)   # bill failed chunks too, so the caps see every GPU second
        t = time.time()
    seg = jd / f"seg_{f0:05d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-pattern_type", "glob", "-i",
                    str(frames / "f_*.png"), "-c:v", "libx264", "-crf", "12", "-preset", "fast",
                    "-pix_fmt", "yuv420p", str(seg)], check=True)
    (jd / f"done_{f0:05d}").write_text("1")
    vol.commit()
    _bill(time.time() - t)
    return seg.name


@app.function(image=gpu_image, gpu="L40S", timeout=CHUNK_TIMEOUT, scaledown_window=10, volumes={JOBS: vol})
def render_stills(job: str, res: str, samples: int, engine: str) -> str:
    import shutil
    import time
    t = time.time()
    jd = _job(job)
    vol.reload()
    out = Path("/tmp/stills")
    try:
        _director(str(jd / "timeline.json"), ["--preview", str(out)], res, samples, engine)
    finally:
        _bill(time.time() - t)
        t = time.time()
    shutil.make_archive(str(jd / "stills"), "zip", out)
    vol.commit()
    _bill(time.time() - t)
    return "stills.zip"


@app.function(image=gpu_image, timeout=JOB_TIMEOUT, scaledown_window=10, volumes={JOBS: vol})
def run_job(job: str, mode: str, res: str, samples: int, engine: str, chunk: int) -> None:
    jd = _job(job)
    try:
        if mode == "stills":
            render_stills.remote(job, res, samples, engine)
            (jd / "result").write_text("stills.zip")
        else:
            tl = json.loads((jd / "timeline.json").read_text())
            last = int(round(tl["end"] * FPS)) + 1
            ranges = [(a, min(a + chunk - 1, last)) for a in range(1, last + 1, chunk)]
            (jd / "total").write_text(str(len(ranges)))
            vol.commit()
            segs = sorted(render_chunk.starmap([(job, a, b, res, samples, engine) for a, b in ranges]))
            vol.reload()
            (jd / "concat.txt").write_text("".join(f"file '{jd / s}'\n" for s in segs))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(jd / "concat.txt"),
                            "-c", "copy", str(jd / "video.mp4")], check=True)
            (jd / "result").write_text("video.mp4")
    except Exception as e:  # noqa: BLE001
        (jd / "error").write_text(str(e)[-4000:])
    vol.commit()


@app.function(image=web_image, volumes={JOBS: vol}, secrets=[modal.Secret.from_name("cubopolis-render-token")],
              scaledown_window=10, max_containers=1)
@modal.asgi_app(label="render")
def web():
    from fastapi import Body, FastAPI, Header, HTTPException
    from fastapi.responses import FileResponse

    api = FastAPI()

    def auth(tok: str | None) -> None:
        if not tok or tok != os.environ["RENDER_TOKEN"]:
            raise HTTPException(401, "bad token")

    @api.post("/submit")
    async def submit(b: dict = Body(...), x_render_token: str | None = Header(None)):
        # (a plain JSON body: with `from __future__ import annotations` FastAPI couldn't resolve a local
        # `Request` annotation and asked for it as a query parameter, so every submit was a 422)
        auth(x_render_token)
        vol.reload()
        w, h = map(int, b.get("res", "720x1280").split("x"))
        if w * h > MAX_RES_PIXELS or int(b.get("samples", 16)) > MAX_SAMPLES:
            raise HTTPException(400, f"over preview limits ({MAX_RES_PIXELS} px, {MAX_SAMPLES} samples)")
        import time
        if any(not (d / "result").exists() and not (d / "error").exists() and (d / "started").exists()
               and time.time() - (d / "started").stat().st_mtime < JOB_TIMEOUT + 120
               for d in Path(JOBS).glob("*/")):
            raise HTTPException(429, "another job is still running; one at a time")
        frames = 30 if b.get("mode") == "stills" else int(round(b["timeline"]["end"] * FPS)) + 1
        est = frames * EST_S_PER_FRAME * (w * h) / MAX_RES_PIXELS * max(1, int(b.get("samples", 16))) / 16 * GPU_USD_PER_S
        if est > JOB_CAP_USD:
            raise HTTPException(402, f"job estimate ${est:.2f} is over the ${JOB_CAP_USD} per-job cap")
        if _spent(False) + est > DAY_CAP_USD or _spent(True) + est > MONTH_CAP_USD:
            raise HTTPException(402, f"spending cap: day ${_spent(False):.2f}/{DAY_CAP_USD}, month ${_spent(True):.2f}/{MONTH_CAP_USD}")
        job = uuid.uuid4().hex[:12]
        jd = _job(job)
        (jd / "timeline.json").write_text(json.dumps(b["timeline"]))
        call = run_job.spawn(job, b.get("mode", "video"), b.get("res", "720x1280"), int(b.get("samples", 16)),
                             b.get("engine", "cycles"), int(b.get("chunk", 150)))
        (jd / "started").write_text(call.object_id)
        vol.commit()
        return {"job": job, "estimate_usd": round(est, 2)}

    @api.post("/cancel/{job}")
    def cancel(job: str, x_render_token: str | None = Header(None)):
        auth(x_render_token)
        vol.reload()
        jd = Path(JOBS) / job
        if (jd / "started").exists():
            modal.FunctionCall.from_id((jd / "started").read_text()).cancel(terminate_containers=True)
            (jd / "error").write_text("cancelled")
            vol.commit()
        return {"cancelled": job}

    @api.get("/usage")
    def usage(x_render_token: str | None = Header(None)):
        auth(x_render_token)
        vol.reload()
        return {"today_usd": round(_spent(False), 3), "month_usd": round(_spent(True), 3),
                "caps": {"day": DAY_CAP_USD, "month": MONTH_CAP_USD, "job": JOB_CAP_USD}}

    @api.get("/status/{job}")
    def status(job: str, x_render_token: str | None = Header(None)):
        auth(x_render_token)
        vol.reload()
        jd = Path(JOBS) / job
        if not jd.exists():
            raise HTTPException(404, "no such job")
        if (jd / "error").exists():
            return {"state": "error", "error": (jd / "error").read_text()}
        total = int((jd / "total").read_text()) if (jd / "total").exists() else None
        done = len(list(jd.glob("done_*")))
        return {"state": "done" if (jd / "result").exists() else "running", "done": done, "total": total}

    @api.get("/result/{job}")
    def result(job: str, x_render_token: str | None = Header(None)):
        auth(x_render_token)
        vol.reload()
        jd = Path(JOBS) / job
        if not (jd / "result").exists():
            raise HTTPException(409, "not finished")
        name = (jd / "result").read_text()
        return FileResponse(jd / name, filename=name)

    return api
