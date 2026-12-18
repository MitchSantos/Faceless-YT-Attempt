"""Cubópolis render farm on Modal GPUs.

Deployed by GitHub Actions (.github/workflows/render.yml) whenever the renderer changes; that is the only
step that needs Modal's own client. Renders are then plain HTTPS calls to the web endpoint below, made by
tools/render_farm/client.py.

  POST /submit   {"mode": "video"|"stills", "timeline": {...}, "res": "1080x1920", "samples": 48,
                  "engine": "cycles", "chunk": 120}           -> {"job": id}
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
)
web_image = modal.Image.debian_slim(python_version="3.13").pip_install("fastapi[standard]")


def _job(job: str) -> Path:
    p = Path(JOBS) / job
    p.mkdir(parents=True, exist_ok=True)
    return p


def _director(tl_path: str, extra: list[str], res: str, samples: int, engine: str) -> None:
    cmd = ["python", f"{REPO}/tools/animation/director.py", tl_path, "--res", res, "--samples", str(samples),
           "--device", "gpu", "--engine", engine] + extra
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"director failed:\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    print(next((l for l in r.stdout.splitlines() if l.startswith("[director]")), ""), flush=True)


@app.function(image=gpu_image, gpu="L40S", timeout=3600, max_containers=10, volumes={JOBS: vol})
def render_chunk(job: str, f0: int, f1: int, res: str, samples: int, engine: str) -> str:
    jd = _job(job)
    vol.reload()
    tl_path = str(jd / "timeline.json")
    frames = Path(f"/tmp/f_{f0}")
    frames.mkdir(parents=True, exist_ok=True)
    _director(tl_path, ["--render", str(frames), "--frames", f"{f0}-{f1}"], res, samples, engine)
    seg = jd / f"seg_{f0:05d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-pattern_type", "glob", "-i",
                    str(frames / "f_*.png"), "-c:v", "libx264", "-crf", "12", "-preset", "fast",
                    "-pix_fmt", "yuv420p", str(seg)], check=True)
    (jd / f"done_{f0:05d}").write_text("1")
    vol.commit()
    return seg.name


@app.function(image=gpu_image, gpu="L40S", timeout=1800, volumes={JOBS: vol})
def render_stills(job: str, res: str, samples: int, engine: str) -> str:
    import shutil
    jd = _job(job)
    vol.reload()
    out = Path("/tmp/stills")
    _director(str(jd / "timeline.json"), ["--preview", str(out)], res, samples, engine)
    shutil.make_archive(str(jd / "stills"), "zip", out)
    vol.commit()
    return "stills.zip"


@app.function(image=gpu_image, timeout=7200, volumes={JOBS: vol})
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


@app.function(image=web_image, volumes={JOBS: vol}, secrets=[modal.Secret.from_name("cubopolis-render-token")])
@modal.asgi_app(label="render")
def web():
    from fastapi import FastAPI, Header, HTTPException, Request
    from fastapi.responses import FileResponse

    api = FastAPI()

    def auth(tok: str | None) -> None:
        if not tok or tok != os.environ["RENDER_TOKEN"]:
            raise HTTPException(401, "bad token")

    @api.post("/submit")
    async def submit(req: Request, x_render_token: str | None = Header(None)):
        auth(x_render_token)
        b = await req.json()
        job = uuid.uuid4().hex[:12]
        jd = _job(job)
        (jd / "timeline.json").write_text(json.dumps(b["timeline"]))
        vol.commit()
        run_job.spawn(job, b.get("mode", "video"), b.get("res", "1080x1920"), int(b.get("samples", 48)),
                      b.get("engine", "cycles"), int(b.get("chunk", 120)))
        return {"job": job}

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
