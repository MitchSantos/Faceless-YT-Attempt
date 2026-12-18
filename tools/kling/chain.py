"""Chain hand-made Kling clips into one Short of at most 45 s.

The owner generates each shot in the Kling app and uploads it. For every shot this tool saves the LAST FRAME
(the start image for the next shot, so the action continues without a jump), keeps the running length, checks
that each shot really starts where the previous one ended, and finally joins everything into one 1080x1920 file.

  python tools/kling/chain.py add EPISODE CLIP.mp4 [--cut]   # --cut: this shot starts a new scene on purpose
  python tools/kling/chain.py status EPISODE
  python tools/kling/chain.py build EPISODE [--audio narration_or_mix.wav] [--keep-audio]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EPS = ROOT / "episodes_kling"
MAX_S = 45.0
W, H, FPS = 1080, 1920, 30
JUMP = 14.0          # mean pixel difference (0-255) above which a join counts as a visible jump


def dur(p: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def frame(p: Path, out: Path, last: bool) -> Path:
    pre = ["-sseof", "-1"] if last else []
    post = ["-update", "1"] if last else ["-frames:v", "1"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *pre, "-i", str(p), *post, "-q:v", "1", str(out)], check=True)
    return out


def diff(a: Path, b: Path) -> float:
    from PIL import Image, ImageChops, ImageStat
    x = Image.open(a).convert("L").resize((90, 160))
    y = Image.open(b).convert("L").resize((90, 160))
    return ImageStat.Stat(ImageChops.difference(x, y)).mean[0]


def load(ep: Path) -> dict:
    f = ep / "chain.json"
    return json.loads(f.read_text()) if f.exists() else {"shots": []}


def status(ep: Path, S: dict) -> None:
    total = sum(s["seconds"] for s in S["shots"])
    for s in S["shots"]:
        note = "new scene" if s["cut"] else ("JUMP at the join" if s.get("jump") else "continues")
        print(f"  shot {s['n']:02d}  {s['seconds']:5.1f}s  {note}")
    print(f"total {total:.1f}s of {MAX_S:.0f}s, {max(0.0, MAX_S - total):.1f}s left")
    if S["shots"]:
        print(f"next start frame: {ep / 'shots' / (S['shots'][-1]['file'][:-4] + '_last.png')}")
    if total > MAX_S:
        print("OVER the limit: the build will refuse until a shot is shortened or removed")


def add(ep: Path, clip: Path, cut: bool) -> None:
    S = load(ep)
    shots = ep / "shots"
    shots.mkdir(parents=True, exist_ok=True)
    n = len(S["shots"]) + 1
    dst = shots / f"{n:02d}.mp4"
    shutil.copy(clip, dst)
    frame(dst, shots / f"{n:02d}_last.png", True)
    frame(dst, shots / f"{n:02d}_first.png", False)
    row = {"n": n, "file": dst.name, "seconds": round(dur(dst), 2), "cut": bool(cut or n == 1)}
    if n > 1 and not cut:
        d = diff(shots / f"{n - 1:02d}_last.png", shots / f"{n:02d}_first.png")
        row["join_diff"], row["jump"] = round(d, 1), d > JUMP
    S["shots"].append(row)
    (ep / "chain.json").write_text(json.dumps(S, indent=1))
    status(ep, S)


def build(ep: Path, audio: Path | None, keep_audio: bool) -> Path:
    S = load(ep)
    total = sum(s["seconds"] for s in S["shots"])
    if not S["shots"]:
        raise SystemExit("no shots yet")
    if total > MAX_S + 0.05:
        raise SystemExit(f"{total:.1f}s is over the {MAX_S:.0f}s limit")
    ins, parts = [], []
    for i, s in enumerate(S["shots"]):
        ins += ["-i", str(ep / "shots" / s["file"])]
        parts.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
                     f"fps={FPS},setsar=1,format=yuv420p[v{i}]")
    n = len(S["shots"])
    fc = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]"
    out = ep / "video.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", *ins]
    maps = ["-map", "[v]"]
    if audio:
        cmd += ["-i", str(audio)]
        fc += f";[{n}:a]loudnorm=I=-14:TP=-1.5[a]"
        maps += ["-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    elif keep_audio:
        fc += ";" + "".join(f"[{i}:a]" for i in range(n)) + f"concat=n={n}:v=0:a=1,loudnorm=I=-14:TP=-1.5[a]"
        maps += ["-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    subprocess.run([*cmd, "-filter_complex", fc, *maps, "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                    "-t", str(MAX_S), str(out)], check=True)
    print(out, f"{dur(out):.1f}s")
    return out


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("episode")
    a.add_argument("clip")
    a.add_argument("--cut", action="store_true")
    s = sub.add_parser("status")
    s.add_argument("episode")
    b = sub.add_parser("build")
    b.add_argument("episode")
    b.add_argument("--audio")
    b.add_argument("--keep-audio", action="store_true")
    x = ap.parse_args()
    ep = EPS / x.episode
    if x.cmd == "add":
        add(ep, Path(x.clip), x.cut)
    elif x.cmd == "status":
        status(ep, load(ep))
    else:
        build(ep, Path(x.audio) if x.audio else None, x.keep_audio)


if __name__ == "__main__":
    main()
