"""Frames -> vertical MP4 with styled captions and SFX (and voice tracks once ElevenLabs is connected).

  python3 tools/animation/assemble.py tools/animation/scenes/test_bop.py FRAMES_DIR OUT.mp4
"""
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SFX_DIR = ROOT / "vendor/kmilo93sd__agent-video-editor/skills/editing-videos/library/sfx"
FPS = 24


def load_scene(path):
    spec = importlib.util.spec_from_file_location("scene", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def ts(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def ass(lines, w=720, h=1280):
    # Big, bold, outlined, sitting above the Shorts UI (bottom ~20% is covered by buttons/title)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: pip,Inter Display,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,5,2,2,60,60,330,1
Style: moss,Inter Display,58,&H0096F0C8,&H0096F0C8,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,5,2,2,60,60,330,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for t0, t1, who, text in lines:
        # pop-in: start at 80% scale, settle to 100% in 80 ms
        ev.append(f"Dialogue: 0,{ts(t0)},{ts(t1 + 0.35)},{who},,0,0,0,,{{\\fscx80\\fscy80\\t(0,80,\\fscx100\\fscy100)}}{text.upper()}")
    return head + "\n".join(ev) + "\n"


def main(scene_path, frames, out):
    sc = load_scene(scene_path)
    with tempfile.TemporaryDirectory() as tmp:
        sub = Path(tmp) / "subs.ass"
        sub.write_text(ass(sc.LINES))
        inputs, filters = ["-f", "lavfi", "-t", str(sc.END), "-i", "anullsrc=r=48000:cl=stereo"], []
        n, voices, sfx = 2, [], []
        for t, f in getattr(sc, "VOICES", []):
            inputs += ["-i", str(ROOT / f)]
            filters.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(t * 1000)}|{int(t * 1000)}[v{n}]")
            voices.append(f"[v{n}]")
            n += 1
        for t, name in sc.SFX:
            inputs += ["-i", str(SFX_DIR / f"{name}.wav")]
            filters.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.7,adelay={int(t * 1000)}|{int(t * 1000)}[s{n}]")
            sfx.append(f"[s{n}]")
            n += 1
        if voices:  # voice bus ducks the SFX bus (sidechain), so effects never bury a line
            filters.append(f"{''.join(voices)}amix=inputs={len(voices)}:normalize=0,asplit=2[vo][vokey]")
            filters.append(f"[1:a]{''.join(sfx)}amix=inputs={len(sfx) + 1}:normalize=0[fx]")
            filters.append("[fx][vokey]sidechaincompress=threshold=0.05:ratio=6:attack=5:release=250[fxd]")
            filters.append("[vo][fxd]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
        else:
            filters.append(f"[1:a]{''.join(sfx)}amix=inputs={len(sfx) + 1}:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
        filters.append(f"[0:v]subtitles={sub}[v]")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{frames}/f_%04d.png", *inputs,
               "-filter_complex", ";".join(filters), "-map", "[v]", "-map", "[a]",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "192k",
               "-t", str(sc.END), "-movflags", "+faststart", out]
        subprocess.run(cmd, check=True)
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
