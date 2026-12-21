"""Send a timeline to the Modal render farm over plain HTTPS and get frames back.

  python -m tools.render_farm.client TIMELINE.json OUT.mp4 [--res 1080x1920] [--samples 48] [--stills DIR]

The endpoint URL lives in series/render_farm.json. The X-Render-Token header is added by this session's
network proxy (saved through the credential form); on another machine set RENDER_TOKEN.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CFG = ROOT / "series/render_farm.json"


def _url() -> str:
    u = json.loads(CFG.read_text()).get("url") if CFG.exists() else None
    if not u:
        raise RuntimeError("render farm not deployed yet: no url in series/render_farm.json")
    return u.rstrip("/")


TOKEN_FILE = Path.home() / ".config/cubopolis/render_token"   # local only, never in the repo; read on every call


def _token() -> str:
    """Every deploy rotates the token: a file read per request lets a long run pick up the new one."""
    if TOKEN_FILE.exists():
        return TOKEN_FILE.read_text().strip()
    return os.environ.get("RENDER_TOKEN", "proxy-injected")


def _req(method: str, path: str, body: dict | None = None, timeout: int = 120) -> bytes:
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(_url() + path, data=data, method=method, headers={
        "Content-Type": "application/json", "X-Render-Token": _token()})
    with urllib.request.urlopen(r, timeout=timeout) as resp:
        return resp.read()


def available() -> bool:
    try:
        _url()
        return True
    except RuntimeError:
        return False


def run(timeline: dict, mode: str = "video", res: str = "540x960", samples: int = 16, engine: str = "cycles",
        chunk: int = 85, log=print, poll: int = 15, max_wait: int = 2700) -> bytes:
    sub = json.loads(_req("POST", "/submit", {"mode": mode, "timeline": timeline, "res": res, "samples": samples,
                                              "engine": engine, "chunk": chunk}))
    job = sub["job"]
    log(f"[farm] job {job} submitted ({mode}, {res}, {samples} samples), estimate ${sub.get('estimate_usd')}")
    t0, last = time.time(), None
    while time.time() - t0 < max_wait:
        time.sleep(poll)
        try:
            st = json.loads(_req("GET", f"/status/{job}"))
        except Exception as e:  # noqa: BLE001  transient network errors: keep polling
            log(f"[farm] status error {e}; retrying")
            continue
        if st["state"] == "error":
            raise RuntimeError(f"render farm job {job} failed: {st['error']}")
        if st["state"] == "done":
            log(f"[farm] done in {time.time() - t0:.0f}s, downloading")
            return _req("GET", f"/result/{job}", timeout=600)
        msg = f"{st.get('done')}/{st.get('total')} chunks"
        if msg != last:
            log(f"[farm] {msg} ({time.time() - t0:.0f}s)")
            last = msg
    try:   # never leave a job running when we stop waiting for it
        _req("POST", f"/cancel/{job}")
    except Exception:  # noqa: BLE001
        pass
    raise TimeoutError(f"render farm job {job} took longer than {max_wait}s; cancelled")


def render_frames(tl_path: Path, frames: Path, res: str, samples: int, engine: str = "cycles", log=print) -> None:
    """Drop-in for the local director --render: fills FRAMES with f_0001.png ... so assemble works unchanged."""
    video = run(json.loads(tl_path.read_text()), "video", res, samples, engine, log=log)
    frames.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as f:
        f.write(video)
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f.name, "-start_number", "1", str(frames / "f_%04d.png")],
                       check=True)
    finally:
        os.unlink(f.name)


def render_stills(tl_path: Path, out: Path, res: str = "720x1280", samples: int = 16, log=print) -> list[Path]:
    data = run(json.loads(tl_path.read_text()), "stills", res, samples, log=log, poll=8)
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    zipfile.ZipFile(io.BytesIO(data)).extractall(out)
    return sorted(out.glob("*.png"))


def script_stills(script: str, frames: list[int], out: Path, res: str = "540x960", samples: int = 24, log=print) -> list[Path]:
    """Chosen frames of a procedural scene ("horror_lantern", or a CuboLab scene name)."""
    data = run({"script": script, "end": 1, "frames": frames}, "script", res, samples, log=log, poll=5)
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("still_*.png"):
        f.unlink()
    zipfile.ZipFile(io.BytesIO(data)).extractall(out)
    return sorted(out.glob("still_*.png"))


def images(items: list[dict], out: Path, model: str = "flux-schnell", log=print, max_wait: int = 3300) -> list[Path]:
    """Still images. items: [{"id", "prompt", "negative"?, "seed"?, "w"?, "h"?, "steps"?, "cfg"?}] -> out/<id>.png"""
    sub = json.loads(_req("POST", "/submit", {"mode": "images", "model": model, "items": items}))
    job = sub["job"]
    log(f"[farm] image job {job}: {len(items)} x {model}, estimate ${sub.get('estimate_usd')}")
    t0 = time.time()
    while time.time() - t0 < max_wait:
        time.sleep(15)
        try:
            st = json.loads(_req("GET", f"/status/{job}"))
        except Exception as e:  # noqa: BLE001
            log(f"[farm] status error {e}; retrying")
            continue
        if st["state"] == "error":
            raise RuntimeError(f"image job {job} failed: {st['error']}")
        if st["state"] == "done":
            out.mkdir(parents=True, exist_ok=True)
            zipfile.ZipFile(io.BytesIO(_req("GET", f"/result/{job}", timeout=600))).extractall(out)
            log(f"[farm] {len(items)} images in {time.time() - t0:.0f}s")
            return [out / f"{i['id']}.png" for i in items]
        log(f"[farm] {st.get('done')}/{st.get('total')} images ({time.time() - t0:.0f}s)")
    try:
        _req("POST", f"/cancel/{job}")
    except Exception:  # noqa: BLE001
        pass
    raise TimeoutError(f"image job {job} took longer than {max_wait}s; cancelled")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline")
    ap.add_argument("out", help="mp4 path (video) or directory (--stills)")
    ap.add_argument("--res", default="540x960")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--engine", default="cycles")
    ap.add_argument("--stills", action="store_true")
    a = ap.parse_args()
    if a.stills:
        print("\n".join(map(str, render_stills(Path(a.timeline), Path(a.out), a.res, a.samples))))
    else:
        Path(a.out).write_bytes(run(json.loads(Path(a.timeline).read_text()), "video", a.res, a.samples, a.engine))
        print(a.out)
    sys.exit(0)
