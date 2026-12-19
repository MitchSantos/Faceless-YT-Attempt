"""Edit hand-made Kling shots into one Short, like cutting a film: trims, cuts, fades, the clips' own sound,
then narration and music on top.

  python tools/kling/edit.py EPISODE            # reads episodes_kling/EPISODE/edit.json, writes video.mp4

edit.json:
{
  "max_s": 45,
  "clips": [
    {"file": "shots/01.mp4", "in": 0.0, "out": 5.0, "join": "cut"},          # join = how this clip STARTS
    {"file": "broll/aerial.mp4", "in": 1.0, "out": 6.0, "join": "fade", "t": 0.5, "sound": 0.6},
    {"file": "shots/06.mp4", "join": "black", "t": 0.8}                       # dip through black
  ],
  "narration": "narration.mp3", "narration_at": 0.4,     # optional
  "music": "music.mp3", "music_vol": 0.22,               # optional; ducked under the narration
  "end_fade": 0.6
}
"in"/"out" are seconds inside the clip (default: whole clip). "sound" scales that clip's own audio (default 1).
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EPS = ROOT / "episodes_kling"
W, H, FPS = 1080, 1920, 30
JOINS = {"cut": None, "fade": "fade", "black": "fadeblack"}


def probe(p: Path) -> tuple[float, bool]:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type", "-of", "json",
                        str(p)], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    return float(j["format"]["duration"]), any(s["codec_type"] == "audio" for s in j["streams"])


def vdur(p: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration",
                        "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def run(cmd):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *cmd], check=True)


def main(episode: str) -> Path:
    ep = EPS / episode
    E = json.loads((ep / "edit.json").read_text())
    max_s = float(E.get("max_s", 45))
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        parts = []                      # normalised pieces: same size, rate and audio layout
        for i, c in enumerate(E["clips"]):
            src = ep / c["file"]
            d, has_audio = probe(src)
            a, b = float(c.get("in", 0)), min(float(c.get("out", d)), d)
            out = tmp / f"p{i:02d}.mp4"
            vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},"
                  f"setsar=1,format=yuv420p")
            cmd = ["-ss", str(a), "-t", str(b - a), "-i", str(src)]
            if has_audio:
                cmd += ["-af", f"volume={c.get('sound', 1.0)},aresample=48000,aformat=channel_layouts=stereo"]
            else:
                cmd += ["-f", "lavfi", "-t", str(b - a), "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a"]
            run([*cmd, "-vf", vf, "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-c:a", "pcm_s16le",
                 "-t", str(b - a), str(out.with_suffix(".mov"))])
            parts.append((out.with_suffix(".mov"), vdur(out.with_suffix(".mov")), c))
        ins, fc = [], []
        for p, _, _ in parts:
            ins += ["-i", str(p)]
        v, a, t = "[0:v]", "[0:a]", parts[0][1]
        for i in range(1, len(parts)):
            _, d, c = parts[i]
            kind = JOINS[c.get("join", "cut")]
            if not kind:                # a plain cut
                fc.append(f"{v}[{i}:v]concat=n=2:v=1:a=0[v{i}]")
                fc.append(f"{a}[{i}:a]concat=n=2:v=0:a=1[a{i}]")
                v, a, t = f"[v{i}]", f"[a{i}]", t + d
                continue
            x = min(float(c.get("t", 0.5)), d / 2, t / 2)
            fc.append(f"{v}[{i}:v]xfade=transition={kind}:duration={x:.3f}:offset={t - x:.3f}[v{i}]")
            fc.append(f"{a}[{i}:a]acrossfade=d={x:.3f}:c1=tri:c2=tri[a{i}]")
            v, a, t = f"[v{i}]", f"[a{i}]", t + d - x
        if t > max_s + 0.05:
            raise SystemExit(f"the cut is {t:.1f}s, over the {max_s:.0f}s limit: shorten a clip")
        ef = float(E.get("end_fade", 0.6))
        fc.append(f"{v}fade=t=out:st={t - ef:.3f}:d={ef:.3f}[vout]")
        mix, n = [a], len(parts)
        if E.get("narration"):
            ins += ["-i", str(ep / E["narration"])]
            ms = int(float(E.get("narration_at", 0.4)) * 1000)
            fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},apad,asplit=2[nar][key]")
            mix.append("[nar]")
            n += 1
        if E.get("music"):
            ins += ["-stream_loop", "-1", "-i", str(ep / E["music"])]
            m = (f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={E.get('music_vol', 0.22)},"
                 f"atrim=0:{t:.3f}")
            if E.get("narration"):
                fc.append(m + "[mraw]")
                fc.append("[mraw][key]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=500[mus]")
            else:
                fc.append(m + "[mus]")
            mix.append("[mus]")
            n += 1
        elif E.get("narration"):
            fc.append("[key]anullsink")
        fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{t:.3f},"
                  f"afade=t=out:st={t - ef:.3f}:d={ef:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
        out = ep / "video.mp4"
        run([*ins, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]", "-t", f"{t:.3f}",
             "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
             "-movflags", "+faststart", str(out)])
    print(out, f"{probe(out)[0]:.1f}s, {len(parts)} clips")
    return out


if __name__ == "__main__":
    main(sys.argv[1])
