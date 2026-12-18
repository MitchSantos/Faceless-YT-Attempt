"""Screen recording of a Studio take -> the finished Short.

Camera.client.luau puts a MAGENTA 9:16 card on screen until t = 0 and a GREEN one after the last act. Here:
  1. find the card in the recording: its box is the crop, the first frame without it is t = 0, the first green
     frame is the end (so the Studio window can be any size, anywhere on screen, and OBS can start any time before);
  2. cut, crop and scale that span to 24 fps frames f_0001.png... (f_0001 = t 0, as the Blender renders);
  3. hand the frames and the timeline to tools/animation/assemble.py, which adds voices, captions, SFX and music.

  python -m tools.studio.post RECORDING.mp4 TIMELINE.json OUT.mp4 [--res 1080x1920] [--keep FRAMES_DIR]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FPS = 24
SCAN_W = 480           # detection runs on a small copy of the recording


def _probe(path: Path) -> tuple[int, int, float, float]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,avg_frame_rate:format=duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    num, den = (s.get("avg_frame_rate") or "30/1").split("/")
    rate = float(num) / float(den) if float(den) else 30.0
    return int(s["width"]), int(s["height"]), float(j["format"]["duration"]), rate


def _frames(path: Path, w: int, h: int, fps: float, start: float = 0.0, dur: float | None = None):
    """Yield (t, HxWx3 uint8) from the recording, scaled to w x h at fps."""
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-i", str(path)]
    if dur:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-vf", f"fps={fps},scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    n, size = 0, w * h * 3
    try:
        while True:
            buf = p.stdout.read(size)
            if len(buf) < size:
                break
            yield start + n / fps, np.frombuffer(buf, np.uint8).reshape(h, w, 3)
            n += 1
    finally:
        p.stdout.close()
        p.wait()


def _mask(img: np.ndarray, colour: str) -> np.ndarray:
    r, g, b = (img[..., i].astype(np.int16) for i in range(3))
    if colour == "magenta":
        return (r > 200) & (b > 200) & (g < 70)
    return (g > 200) & (r < 70) & (b < 70)


def _bbox(m: np.ndarray) -> tuple[int, int, int, int] | None:
    ys, xs = np.nonzero(m)
    if len(xs) < 50:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def _edge(path: Path, sw: int, sh: int, rate: float, near: float, colour: str, gone: bool) -> float:
    """First frame time within ~2 scan steps of `near` where the card has just gone (gone) / just appeared."""
    start = max(near - 2.5 / FPS, 0)
    for t, img in _frames(path, sw, sh, rate, start=start, dur=5 / FPS):
        on = _mask(img, colour).mean() > 0.04
        if on != gone:
            return t
    return near


def find_card(path: Path) -> dict:
    """{'crop': (x, y, w, h) in recording pixels, 't0': s, 'end': s or None}"""
    W, H, dur, rate = _probe(path)
    sw = SCAN_W
    sh = int(round(H * sw / W / 2)) * 2
    seen, last_card, t0, end, box = False, None, None, None, None
    for t, img in _frames(path, sw, sh, FPS):
        m = _mask(img, "magenta")
        frac = m.mean()
        if frac > 0.04:
            seen, last_card, box = True, t, _bbox(m)
        elif seen and t0 is None and last_card is not None and t - last_card > 0.5 / FPS:
            t0 = last_card + 1 / FPS
        if t0 is not None and _mask(img, "green").mean() > 0.04:
            end = t
            break
    if not seen:
        raise SystemExit("no magenta sync card in the recording: did OBS start before Play, and is the Studio viewport in the captured area?")
    if t0 is None:
        raise SystemExit("the magenta card never went away: the take didn't start (see the Studio output for errors)")
    # the scan steps 1/24 s; refine both edges at the recording's own frame rate
    t0 = _edge(path, sw, sh, rate, t0, "magenta", gone=True)
    if end is not None:
        end = _edge(path, sw, sh, rate, end, "green", gone=False)
    # exact box from one full-resolution frame on the card
    t_card = max(t0 - 2 / FPS, 0)
    _, full = next(_frames(path, W, H, FPS, start=t_card, dur=0.2))
    fb = _bbox(_mask(full, "magenta"))
    if fb is None:
        fb = tuple(int(round(v * W / sw)) for v in box)
    x0, y0, x1, y1 = fb
    inset = max(2, (x1 - x0) // 200)            # stay clear of the antialiased edge
    x0, y0, x1, y1 = x0 + inset, y0 + inset, x1 - inset, y1 - inset
    w, h = (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2
    return {"crop": (x0, y0, w, h), "t0": round(t0, 4), "end": round(end, 4) if end is not None else None,
            "recording": [W, H, dur]}


def extract(path: Path, card: dict, length: float, frames: Path, res: str = "1080x1920") -> int:
    frames.mkdir(parents=True, exist_ok=True)
    for old in frames.glob("f_*.png"):
        old.unlink()
    x, y, w, h = card["crop"]
    ow, oh = res.split("x")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{card['t0']:.4f}", "-i", str(path), "-t", f"{length:.3f}",
                    "-vf", f"crop={w}:{h}:{x}:{y},scale={ow}:{oh}:flags=lanczos,fps={FPS}",
                    "-start_number", "1", str(frames / "f_%04d.png")], check=True)
    return len(list(frames.glob("f_*.png")))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("recording")
    ap.add_argument("timeline")
    ap.add_argument("out")
    ap.add_argument("--res", default="1080x1920")
    ap.add_argument("--keep", help="keep the frames in this folder")
    a = ap.parse_args(argv)
    rec, tl_path = Path(a.recording), Path(a.timeline)
    tl = json.loads(tl_path.read_text())
    card = find_card(rec)
    length = tl["end"]
    if card["end"] is not None and card["end"] - card["t0"] < length - 0.25:
        print(f"warning: the take ended {length - (card['end'] - card['t0']):.2f} s early", file=sys.stderr)
        length = card["end"] - card["t0"]
    print(json.dumps(card))
    sys.path.insert(0, str(ROOT / "tools/animation"))
    import assemble  # noqa: E402
    with tempfile.TemporaryDirectory() as tmp:
        frames = Path(a.keep) if a.keep else Path(tmp) / "frames"
        n = extract(rec, card, length, frames, a.res)
        print(f"{n} frames -> {a.out}")
        assemble.main(str(tl_path), str(frames), a.out)
    return card


if __name__ == "__main__":
    main()
