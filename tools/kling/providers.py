"""Video and image generation behind one interface, so the provider is a config choice.

Provider.video(prompt, image, seconds, res, ...) -> path to an mp4 with audio
Provider.image(prompt, out) -> path to a png

Keys come from the environment (KLING_PROVIDER_KEY) or, in the cloud session, are injected by the network
proxy ('proxy-injected' placeholder): they never go in files or chat.
"""
from __future__ import annotations

import base64
import json
import os
import subprocess
import time
import urllib.request
from pathlib import Path

KEY = lambda: os.environ.get("KLING_PROVIDER_KEY", "proxy-injected")


class ProviderError(RuntimeError):
    pass


def _http(url: str, data: dict | None = None, headers: dict | None = None, timeout: int = 120) -> dict:
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Content-Type": "application/json", **(headers or {})},
                                 method="POST" if data is not None else "GET")
    try:
        return json.load(urllib.request.urlopen(req, timeout=timeout))
    except urllib.error.HTTPError as e:
        raise ProviderError(f"{e.code} from {url}: {e.read()[:400]!r}") from e


def _download(url: str, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=300) as r:
        out.write_bytes(r.read())
    return out


def _data_uri(p: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()


class Dry:
    """Free stand-in: a labelled test pattern with a tone, the asked length and aspect. Lets the whole pipeline
    (budget, reviews, captions, packing) run end to end without spending anything."""
    name = "dry"

    def __init__(self, cfg: dict):
        self.cfg = cfg

    def image(self, prompt: str, out: Path, aspect: str = "9:16") -> Path:
        from PIL import Image, ImageDraw
        w, h = (720, 1280) if aspect == "9:16" else (1280, 720)
        im = Image.new("RGB", (w, h), (40, 44, 70))
        d = ImageDraw.Draw(im)
        words, line, y = prompt.split(), "", 40
        for wd in words:
            if len(line) + len(wd) > 38:
                d.text((30, y), line, fill="white"); y += 22; line = ""
            line += wd + " "
        d.text((30, y), line, fill="white")
        out.parent.mkdir(parents=True, exist_ok=True)
        im.save(out)
        return out

    def video(self, prompt: str, image: Path, seconds: float, res: str, out: Path, aspect: str = "9:16",
              negative: str = "", seed: int | None = None) -> tuple[Path, dict]:
        w, h = (480, 854) if res == "480p" else (1080, 1920)
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", str(seconds), "-i", str(image),
                        "-f", "lavfi", "-t", str(seconds), "-i", "sine=f=220:sample_rate=44100",
                        "-vf", f"scale={w}:{h},drawtext=text='DRY {res} %{{pts\\:hms}}':x=20:y=h-60:fontsize=28:fontcolor=yellow",
                        "-r", "24", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(out)], check=True)
        return out, {"request_id": "dry", "seed": seed}


class Fal:
    """fal.ai queue API: POST queue.fal.run/<model> -> {request_id, status_url, response_url}; poll status_url
    until COMPLETED; GET response_url. The protocol is fal's standard one; the Kling 4.5 input field names come
    from series/kling.json and are UNVERIFIED until checked against the model's API page."""
    name = "fal"

    def __init__(self, cfg: dict):
        self.c = cfg["providers"]["fal"]
        self.h = {"Authorization": f"Key {KEY()}"}

    def _run(self, model: str, args: dict, timeout_s: int = 1800) -> dict:
        sub = _http(f"https://queue.fal.run/{model}", args, self.h)
        t0 = time.time()
        while True:
            st = _http(sub["status_url"], headers=self.h)
            if st.get("status") == "COMPLETED":
                return _http(sub["response_url"], headers=self.h) | {"request_id": sub.get("request_id")}
            if st.get("status") not in ("IN_QUEUE", "IN_PROGRESS"):
                raise ProviderError(f"fal status {st}")
            if time.time() - t0 > timeout_s:
                raise ProviderError(f"fal timeout after {timeout_s}s ({sub.get('request_id')})")
            time.sleep(10)

    def image(self, prompt: str, out: Path, aspect: str = "9:16") -> Path:
        r = self._run(self.c["image_model"], {"prompt": prompt, "image_size": "portrait_16_9" if aspect == "9:16" else "landscape_16_9"})
        return _download(r["images"][0]["url"], out)

    def video(self, prompt: str, image: Path, seconds: float, res: str, out: Path, aspect: str = "9:16",
              negative: str = "", seed: int | None = None) -> tuple[Path, dict]:
        f = self.c["fields"]
        args = {f["prompt"]: prompt, f["image"]: _data_uri(image), f["duration"]: str(int(seconds)),
                f["aspect"]: aspect, f["resolution"]: self.c["resolution_values"][res]}
        if negative:
            args[f["negative"]] = negative
        if seed is not None:
            args[f["seed"]] = seed
        r = self._run(self.c["video_model"], args)
        return _download(r["video"]["url"], out), {"request_id": r.get("request_id"), "seed": r.get("seed", seed)}


class Krea:
    name = "krea"

    def __init__(self, cfg: dict):
        self.c = cfg["providers"]["krea"]

    def _no(self, *a, **k):
        raise ProviderError("Krea adapter not wired yet: its auth header, polling and field names must be read from "
                            "its API page first (unreachable from the cloud session). See docs/kling/PIPELINE.md.")
    image = video = _no


def get(cfg: dict):
    return {"dry": Dry, "fal": Fal, "krea": Krea}[cfg["provider"]](cfg)
