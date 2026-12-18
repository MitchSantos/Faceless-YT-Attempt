"""Frames + timeline -> vertical MP4: word-highlight captions, voices, SFX, ducked music bed.

  python3 tools/animation/assemble.py TIMELINE.json FRAMES_DIR OUT.mp4
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from timeline import sfx_path  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.portable import FONTS, ff  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FPS = 24
COLORS = {"pip": "&H00FFFFFF", "moss": "&H0096F0C8", "lumi": "&H0080E6FF", "bento": "&H00F0B4D2", "glitch": "&H00FFFF80"}
HIGHLIGHT = "&H0000E1FF"  # yellow (ASS is BGR)
# who is talking: the coloured word matches the speaker's shirt (cold viewers couldn't tell Pip's lines from Lumi's)
_SHIRT = {"pip": "#ff7a1a", "moss": "#5fcf6a", "lumi": "#ffd23f", "bento": "#a77cf0"}
SPEAKER_COL = {k: f"&H{v[5:7]}{v[3:5]}{v[1:3]}&".upper() for k, v in _SHIRT.items()}   # \\c wants &HBBGGRR&


def ts(t: float) -> str:
    t = max(t, 0)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def chunks(words: list[dict], max_words: int = 3, max_chars: int = 16) -> list[list[dict]]:
    out, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or len(" ".join(x["w"] for x in cur + [w])) > max_chars):
            out.append(cur)
            cur = []
        cur.append(w)
        if w["w"][-1] in ".!?":
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


STOP = set("""o a os as um uma uns umas de do da dos das em no na nos nas e é que se por para pra com sem mas ou ele ela eles
elas eu tu você vocês me te lhe isso isto esse essa este esta aquele aquela muito mais menos já não sim só ao à aos às como
quando onde todo toda todos todas tudo nada seu sua seus suas meu minha teu tua dele dela foi era ser tem ter tá está estava
vai vou the and of to in is it""".split())
PALETTE = ["&H3FD2FF&", "&HFFD636&", "&H8B4FFF&", "&H7AFF5D&", "&HFF7BB5&"]   # yellow, cyan, pink, green, purple (BGR)


def _bare(wd: str) -> str:
    return re.sub(r"[^\wÀ-ÿ]", "", wd.lower())


def pick_keyword(chunk: list[dict], keyword: str | None) -> int | None:
    """Index of the word to colour: the line's keyword if it is in this chunk, else its strongest content word."""
    if keyword:
        k = _bare(keyword)
        for i, x in enumerate(chunk):
            if _bare(x["w"]) == k:
                return i
    best = [(len(_bare(x["w"])), i) for i, x in enumerate(chunk) if _bare(x["w"]) not in STOP and len(_bare(x["w"])) >= 4]
    return max(best)[1] if best else None


def word_chunks(words: list[dict]) -> list[list[dict]]:
    """One word per caption, like the niche's top channels. Tiny function words ride with the next word
    ("o PIP", "de NOVO") so nothing flashes for 100 ms."""
    out, hold = [], []
    for w in words:
        b = _bare(w["w"])
        if len(b) <= 2 and b in STOP and w["w"][-1] not in ".!?,":
            hold.append(w)
            continue
        out.append(hold + [w])
        hold = []
    if hold:
        (out[-1].extend(hold) if out else out.append(hold))
    return out


def line_keyword(ln: dict) -> str | None:
    """The one word to colour in a line: the script's keyword, else its longest content word."""
    if ln.get("keyword"):
        return _bare(ln["keyword"])
    best = [(len(_bare(x["w"])), _bare(x["w"])) for x in ln["words"] if _bare(x["w"]) not in STOP and len(_bare(x["w"])) >= 4]
    return max(best)[1] if best else None


def ass_story(tl: dict, w: int, h: int) -> str:
    """Reference caption style: big, bold, white, centred. Default "word": one word at a time, only the line's
    keyword coloured (what Custki, Vila Tijolinho, Leifrango... do). "chunk": 3 words, one coloured per chunk."""
    one = tl.get("caption_mode", "word") == "word"
    fs = int(h * (0.082 if one else 0.068))
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Black,{fs},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,1,0,1,{max(4, fs // 8)},{max(2, fs // 18)},5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev, n = [], 0
    pos = f"{{\\an5\\pos({w // 2},{int(h * 0.6)})}}"   # below the faces, above the Shorts UI
    lines = sorted(tl["lines"], key=lambda l: l["t0"])
    for li, ln in enumerate(lines):
        cs = word_chunks(ln["words"]) if one else chunks(ln["words"], max_words=3, max_chars=13)
        nxt = lines[li + 1]["t0"] - 0.02 if li + 1 < len(lines) else 1e9
        kw = line_keyword(ln)
        col = SPEAKER_COL.get(ln["who"]) or PALETTE[n % len(PALETTE)]   # the keyword wears the speaker's colour
        n += 1
        for ci, ch in enumerate(cs):
            c_end = cs[ci + 1][0]["s"] if ci + 1 < len(cs) else min(ln["t1"] + 0.3, nxt)
            if one:
                k = next((j for j, x in enumerate(ch) if _bare(x["w"]) == kw), None)
            else:
                k = pick_keyword(ch, ln.get("keyword"))
                col = SPEAKER_COL.get(ln["who"]) or PALETTE[n % len(PALETTE)]
                n += 1
            txt = " ".join((f"{{\\c{col}}}{x['w'].upper()}{{\\c&HFFFFFF&}}" if j == k else x["w"].upper()) for j, x in enumerate(ch))
            pop = "{\\fscx70\\fscy70\\t(0,90,\\fscx108\\fscy108)\\t(90,150,\\fscx100\\fscy100)}"
            ev.append(f"Dialogue: 0,{ts(ch[0]['s'])},{ts(c_end)},Cap,,0,0,0,,{pos}{pop}{txt}")
    return head + "\n".join(ev) + "\n"


def ass(tl: dict, w: int, h: int) -> str:
    if tl.get("captions", "story") == "story":
        return ass_story(tl, w, h)
    fs = int(h * 0.052)
    mv = int(h * 0.25)  # sits above the Shorts title/buttons overlay, below the faces
    styles = "\n".join(
        f"Style: {k},Inter Display,{fs},{c},{c},&H00000000,&H78000000,1,0,0,0,100,100,0,0,1,{max(3, fs // 11)},2,2,40,40,{mv},1"
        for k, c in COLORS.items())
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{styles}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    lines = sorted(tl["lines"], key=lambda l: l["t0"])
    for li, ln in enumerate(lines):
        cs = chunks(ln["words"])
        nxt = lines[li + 1]["t0"] - 0.02 if li + 1 < len(lines) else 1e9   # never overlap the next caption
        for ci, ch in enumerate(cs):
            c_end = cs[ci + 1][0]["s"] if ci + 1 < len(cs) else min(ln["t1"] + 0.3, nxt)
            for wi, wd in enumerate(ch):
                w_end = ch[wi + 1]["s"] if wi + 1 < len(ch) else c_end
                txt = " ".join((f"{{\\c{HIGHLIGHT}}}{x['w'].upper()}{{\\r}}" if j == wi else x["w"].upper())
                               for j, x in enumerate(ch))
                pop = "{\\fscx85\\fscy85\\t(0,70,\\fscx100\\fscy100)}" if wi == 0 else ""
                ev.append(f"Dialogue: 0,{ts(wd['s'])},{ts(w_end)},{ln['who']},,0,0,0,,{pop}{txt}")
    return head + "\n".join(ev) + "\n"


def main(tl_path: str, frames: str, out: str):
    tl = json.loads(Path(tl_path).read_text())
    first = sorted(Path(frames).glob("f_*.png"))[0]
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                                    "-of", "csv=p=0:s=x", str(first)], capture_output=True, text=True).stdout.strip().split("x"))
    end = tl["end"]
    with tempfile.TemporaryDirectory() as tmp:
        sub = Path(tmp) / "subs.ass"
        sub.write_text(ass(tl, w, h))
        inputs = ["-f", "lavfi", "-t", str(end), "-i", "anullsrc=r=48000:cl=stereo"]
        f, n, vo, fx = [], 2, [], []

        def add(path, t, vol, label, bus):
            nonlocal n
            inputs.extend(["-i", str(path)])
            ms = int(max(t, 0) * 1000)
            f.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[{label}{n}]")
            bus.append(f"[{label}{n}]")
            n += 1

        for ln in tl["lines"]:
            add(ROOT / ln["audio"], ln["audio_at"], 1.0, "v", vo)
        for s in tl["sfx"]:
            p = sfx_path(s["name"])
            if p:
                add(p, s["t"], s.get("vol", 0.6), "s", fx)
        music = tl.get("music")
        if music and sfx_path(music):
            inputs.extend(["-stream_loop", "-1", "-i", str(sfx_path(music))])
            f.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.16,atrim=0:{end},"
                     f"afade=t=in:d=0.3,afade=t=out:st={max(end - 0.8, 0)}:d=0.8[mus]")
            fx.append("[mus]")
            n += 1
        if vo:
            f.append(f"{''.join(vo)}amix=inputs={len(vo)}:normalize=0,asplit=2[vo][key]")
            f.append(f"[1:a]{''.join(fx)}amix=inputs={len(fx) + 1}:normalize=0[fxbus]")
            f.append("[fxbus][key]sidechaincompress=threshold=0.04:ratio=5:attack=5:release=220[fxd]")
            f.append("[vo][fxd]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
        else:
            f.append(f"[1:a]{''.join(fx)}amix=inputs={len(fx) + 1}:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
        f.append(f"[0:v]subtitles=filename={ff(sub)}:fontsdir={ff(FONTS)}[v]")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{frames}/f_%04d.png", *inputs,
               "-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p",
               "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-t", str(end), "-movflags", "+faststart", out]
        subprocess.run(cmd, check=True)
    # single-pass loudnorm undershoots on short clips: measure and trim the gain to hit -14 LUFS
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    if m and abs(float(m[-1]) + 14) > 0.5:
        tmp_out = out + ".tmp.mp4"
        gain = -14 - float(m[-1])
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-c:v", "copy", "-af",
                        f"volume={gain:.2f}dB,alimiter=limit=0.84:level=false", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", tmp_out], check=True)
        Path(tmp_out).replace(out)
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
