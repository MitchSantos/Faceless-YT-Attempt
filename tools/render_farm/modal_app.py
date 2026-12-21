"""Cubópolis render farm on Modal GPUs.

Deployed by GitHub Actions (.github/workflows/render.yml) whenever the renderer changes; that is the only
step that needs Modal's own client. Renders are then plain HTTPS calls to the web endpoint below, made by
tools/render_farm/client.py.

  POST /submit   {"mode": "video"|"stills", "timeline": {...}, "res": "1080x1920", "samples": 16,
                  "engine": "cycles", "chunk": 150}           -> {"job": id}
  GET  /status/{job}                                          -> {"state", "done", "total", "error"}
  POST /submit   {"mode": "images", "model": "flux-schnell"|"qwen-image",
                  "items": [{"id", "prompt", "negative"?, "seed"?, "w"?, "h"?, "steps"?, "cfg"?}]}
  GET  /result/{job}                                          -> video.mp4 (no audio), stills.zip or images.zip

Every request needs the header X-Render-Token matching the Modal secret "cubopolis-render-token".
"""
from __future__ import annotations

import json
import os
import re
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
DAY_CAP_USD = 8.0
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
    .add_local_dir("assets/horror", f"{REPO}/assets/horror")      # narration timings (Nightmare Minutes)
    .add_local_dir("assets/clips", f"{REPO}/assets/clips")        # baked CC0 motion clips (talk, walk)
)
# ---- still images (survival channel): open-weight models whose licences allow commercial use ----
# weights are cached in their own volume, downloaded once by a CPU function (no GPU billed for downloads)
models_vol = modal.Volume.from_name("cubopolis-models", create_if_missing=True)
MODELS = "/models"
IMAGE_MODELS = {
    # name: (Hugging Face repo, GPU, $/s with ~15% margin, est. GPU s per image, est. load s, default steps, cfg)
    "flux-schnell": ("black-forest-labs/FLUX.1-schnell", "L40S", 0.000553 * 1.15, 6, 120, 4, 0.0),     # Apache-2.0
    "qwen-image": ("Qwen/Qwen-Image", "H100", 0.001097 * 1.15, 35, 240, 30, 4.0),                     # Apache-2.0
}
MAX_IMAGES = 40
MAX_IMAGE_PIXELS = 1088 * 1920
img_image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("torch==2.8.0", "diffusers>=0.35", "transformers>=4.51,<5", "accelerate", "sentencepiece",
                 "protobuf", "huggingface_hub", "pillow")
    .env({"HF_HOME": f"{MODELS}/hf", "HF_HUB_DISABLE_TELEMETRY": "1"})
)
web_image = modal.Image.debian_slim(python_version="3.13").pip_install("fastapi[standard]")


def _script(name: str) -> str:
    """Scene name -> file in the deployed repo. "horror_x" is a Nightmare Minutes episode."""
    sub = f"horror/eps/{name[7:]}" if name.startswith("horror_") else f"explainer/{name}"
    return f"{REPO}/tools/{sub}.py"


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


def _bill_at(seconds: float, usd_per_s: float) -> None:
    _bill(seconds * usd_per_s / GPU_USD_PER_S)


def _director(tl_path: str, extra: list[str], res: str, samples: int, engine: str) -> None:
    cmd = ["python", f"{REPO}/tools/animation/director.py", tl_path, "--res", res, "--samples", str(samples),
           "--device", "gpu", "--engine", engine] + extra
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"director failed:\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    print(next((l for l in r.stdout.splitlines() if l.startswith("[director]")), ""), flush=True)


@app.function(image=gpu_image, gpu="L40S", timeout=CHUNK_TIMEOUT, max_containers=8, scaledown_window=10,
              volumes={JOBS: vol})
def render_chunk(job: str, f0: int, f1: int, res: str, samples: int, engine: str, script: str | None = None) -> str:
    import time
    t = time.time()
    jd = _job(job)
    vol.reload()
    tl_path = str(jd / "timeline.json")
    frames = Path(f"/tmp/f_{f0}")
    frames.mkdir(parents=True, exist_ok=True)
    try:
        if script:   # a procedural explainer scene from the deployed repo (never code sent by the client)
            r = subprocess.run(["python", _script(script), str(frames), "--frames", f"{f0}-{f1}",
                                "--res", res, "--samples", str(samples), "--device", "gpu"], capture_output=True, text=True)
            if r.returncode:
                raise RuntimeError(f"{script} failed:\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
        else:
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


@app.function(image=gpu_image, gpu="L40S", timeout=CHUNK_TIMEOUT, scaledown_window=10, volumes={JOBS: vol})
def render_script_stills(job: str, script: str, frames: list[int], res: str, samples: int) -> str:
    """A handful of frames from a procedural scene, for a quick look."""
    import shutil
    import time
    t = time.time()
    jd = _job(job)
    out = Path("/tmp/sstills")
    shutil.rmtree(out, ignore_errors=True)
    try:
        r = subprocess.run(["python", _script(script), str(out), "--still", ",".join(map(str, frames)), "--res", res,
                            "--samples", str(samples), "--device", "gpu"], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f"{script} failed:\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
        shutil.make_archive(str(jd / "stills"), "zip", out)
    finally:
        _bill(time.time() - t)
        vol.commit()
    return "stills.zip"


@app.function(image=img_image, timeout=3600, volumes={MODELS: models_vol})
def fetch_model(repo: str) -> None:
    from huggingface_hub import snapshot_download
    # diffusers layout only (FLUX also ships one-file copies of the same weights at the repo root)
    snapshot_download(repo, ignore_patterns=["*.md", "*.png", "*.jpg", "*.gif", "flux1-*.safetensors", "ae.safetensors"])
    models_vol.commit()


def _gen_images(job: str, model: str) -> str:
    import time
    import zipfile
    import torch
    t = time.time()
    jd = _job(job)
    vol.reload()
    models_vol.reload()
    repo, _, _, _, _, steps0, cfg0 = IMAGE_MODELS[model]
    items = json.loads((jd / "items.json").read_text())
    try:
        if model == "flux-schnell":
            from diffusers import FluxPipeline
            pipe = FluxPipeline.from_pretrained(repo, torch_dtype=torch.bfloat16).to("cuda")
        else:
            from diffusers import DiffusionPipeline
            pipe = DiffusionPipeline.from_pretrained(repo, torch_dtype=torch.bfloat16).to("cuda")
        out = jd / "images"
        out.mkdir(exist_ok=True)
        for k, it in enumerate(items):
            g = torch.Generator("cuda").manual_seed(int(it.get("seed", 0)))
            kw = dict(prompt=it["prompt"], width=int(it.get("w", 768)), height=int(it.get("h", 1344)),
                      num_inference_steps=int(it.get("steps", steps0)), generator=g)
            if model == "flux-schnell":
                kw.update(guidance_scale=0.0, max_sequence_length=256)
            else:
                kw.update(true_cfg_scale=float(it.get("cfg", cfg0)), negative_prompt=it.get("negative") or " ")
            pipe(**kw).images[0].save(out / f"{it['id']}.png")
            (jd / f"done_{k:05d}").write_text("1")
            vol.commit()
        with zipfile.ZipFile(jd / "images.zip", "w") as z:
            for f in sorted(out.glob("*.png")):
                z.write(f, f.name)
        vol.commit()
    finally:
        _bill_at(time.time() - t, IMAGE_MODELS[model][2])
    return "images.zip"


@app.function(image=img_image, gpu="L40S", timeout=CHUNK_TIMEOUT, scaledown_window=10,
              volumes={JOBS: vol, MODELS: models_vol})
def images_l40s(job: str, model: str) -> str:
    return _gen_images(job, model)


@app.function(image=img_image, gpu="H100", timeout=CHUNK_TIMEOUT, scaledown_window=10,
              volumes={JOBS: vol, MODELS: models_vol})
def images_h100(job: str, model: str) -> str:
    return _gen_images(job, model)


@app.function(image=gpu_image, timeout=JOB_TIMEOUT, scaledown_window=10, volumes={JOBS: vol})
def run_job(job: str, mode: str, res: str, samples: int, engine: str, chunk: int) -> None:
    jd = _job(job)
    vol.reload()
    try:
        if mode == "stills":
            render_stills.remote(job, res, samples, engine)
            (jd / "result").write_text("stills.zip")
        elif mode == "images":
            model = (jd / "model").read_text()
            fetch_model.remote(IMAGE_MODELS[model][0])     # no-op once cached
            fn = images_h100 if IMAGE_MODELS[model][1] == "H100" else images_l40s
            fn.remote(job, model)
            (jd / "result").write_text("images.zip")
        else:
            tl = json.loads((jd / "timeline.json").read_text())
            script = tl.get("script") if mode == "script" else None
            if script and tl.get("frames"):
                render_script_stills.remote(job, script, [int(f) for f in tl["frames"]], res, samples)
                (jd / "result").write_text("stills.zip")
                vol.commit()
                return
            last = int(round(tl["end"] * FPS)) + 1
            ranges = [(a, min(a + chunk - 1, last)) for a in range(1, last + 1, chunk)]
            (jd / "total").write_text(str(len(ranges)))
            vol.commit()
            segs = sorted(render_chunk.starmap([(job, a, b, res, samples, engine, script) for a, b in ranges]))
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
        images = b.get("mode") == "images"
        if images:
            model, items = b.get("model", "flux-schnell"), b.get("items") or []
            if model not in IMAGE_MODELS:
                raise HTTPException(400, f"unknown model {model}; have {sorted(IMAGE_MODELS)}")
            if not 0 < len(items) <= MAX_IMAGES:
                raise HTTPException(400, f"1..{MAX_IMAGES} images per job")
            if any(int(i.get("w", 768)) * int(i.get("h", 1344)) > MAX_IMAGE_PIXELS for i in items):
                raise HTTPException(400, f"image over {MAX_IMAGE_PIXELS} px")
            _, _, rate, per, load, steps0, _ = IMAGE_MODELS[model]
            est = (load + per * sum(int(i.get("steps", steps0)) / steps0 for i in items)) * rate
            w = h = 1
        elif b.get("mode") == "script" and not re.fullmatch(r"[a-z_]{1,40}", str(b.get("timeline", {}).get("script", ""))):
            raise HTTPException(400, "script must be a scene name under tools/explainer/ (or horror_<slug>)")
        elif len(b.get("timeline", {}).get("frames") or []) > 60:
            raise HTTPException(400, "at most 60 stills per job")
        elif w * h > MAX_RES_PIXELS or int(b.get("samples", 16)) > MAX_SAMPLES:
            raise HTTPException(400, f"over preview limits ({MAX_RES_PIXELS} px, {MAX_SAMPLES} samples)")
        import time
        if any(not (d / "result").exists() and not (d / "error").exists() and (d / "started").exists()
               and time.time() - (d / "started").stat().st_mtime < JOB_TIMEOUT + 120
               for d in Path(JOBS).glob("*/")):
            raise HTTPException(429, "another job is still running; one at a time")
        if not images:
            picks = b["timeline"].get("frames") if b.get("mode") == "script" else None
            frames = 30 if b.get("mode") == "stills" else len(picks) + 10 if picks else int(round(b["timeline"]["end"] * FPS)) + 1
            est = frames * EST_S_PER_FRAME * (w * h) / MAX_RES_PIXELS * max(1, int(b.get("samples", 16))) / 16 * GPU_USD_PER_S
        if est > JOB_CAP_USD:
            raise HTTPException(402, f"job estimate ${est:.2f} is over the ${JOB_CAP_USD} per-job cap")
        if _spent(False) + est > DAY_CAP_USD or _spent(True) + est > MONTH_CAP_USD:
            raise HTTPException(402, f"spending cap: day ${_spent(False):.2f}/{DAY_CAP_USD}, month ${_spent(True):.2f}/{MONTH_CAP_USD}")
        job = uuid.uuid4().hex[:12]
        jd = _job(job)
        if images:
            (jd / "items.json").write_text(json.dumps(items))
            (jd / "model").write_text(model)
            (jd / "total").write_text(str(len(items)))
        else:
            (jd / "timeline.json").write_text(json.dumps(b["timeline"]))
        vol.commit()   # the job runs in another container: it must see the timeline before it starts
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
