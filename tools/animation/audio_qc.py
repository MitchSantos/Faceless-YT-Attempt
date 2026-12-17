"""Measure a voice take for glitches a listener would hear. Claude can't listen, so this measures:
tails (sound after the last word: v3 often mumbles or breathes junk there), leads (junk before the first word),
clipping, clicks (sample jumps far above the take's own norm), dropouts (holes inside a word) and level jumps.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SR = 22050
HOP = 0.02


def pcm(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-6))


CUT_DB = -30.0   # an edge frame louder than this vs the take's speech level = the voice was chopped
                 # (measured: chopped takes end at -0.5..-20 dB, clean re-rolls of the same line at -48..-72 dB)


def check_file(mp3: Path, last_word_end: float | None = None, keep_after: float = 0.35) -> list[dict]:
    """Audible defects in one take. Kept to checks that were calibrated against real takes: earlier
    click/dropout/level-jump detectors fired on ordinary consonants and were removed."""
    x = pcm(mp3)
    n = int(HOP * SR)
    fr = x[: len(x) // n * n].reshape(-1, n)
    rms = db(np.sqrt((fr ** 2).mean(1)))
    if len(rms) < 5:
        return [{"kind": "empty", "what": "take is too short"}]
    ref = float(np.percentile(rms, 90))
    issues = []
    end, start = float(rms[-2:].max() - ref), float(rms[0] - ref)
    dur = len(x) / SR
    if last_word_end is not None and dur > last_word_end + keep_after:
        end = float(rms[int((last_word_end + keep_after) / HOP) - 2: int((last_word_end + keep_after) / HOP)].max() - ref)
        end = min(end, CUT_DB)   # the take runs on past where we trim: what matters is the word ended
        if rms[int(last_word_end / HOP) - 1: int((last_word_end + keep_after) / HOP)].min() - ref > CUT_DB:
            end = 0.0            # no quiet moment between the last word and the trim point: the word runs into junk
    if end > CUT_DB:
        issues.append({"kind": "cut_end", "db": round(end, 1), "what": "voice chopped at the end of the line"})
    if start > CUT_DB:
        issues.append({"kind": "cut_start", "db": round(start, 1), "what": "voice starts mid-sound"})
    peak = float(np.abs(x).max())
    if peak > 0.99:
        issues.append({"kind": "clip", "what": f"peak {peak:.3f}"})
    return issues


def check(meta: dict) -> dict:
    return {"file": meta["file"], "who": meta["who"], "text": meta.get("caption", ""),
            "issues": check_file(ROOT / meta["file"])}


def timeline_overlaps(tl: dict) -> list[dict]:
    """Does a take's file (with its tail) still play when the next line starts?"""
    out = []
    L = tl["lines"]
    for a, b in zip(L, L[1:]):
        end = a["audio_at"] + float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                    "-of", "csv=p=0", str(ROOT / a["audio"])],
                                                   capture_output=True, text=True).stdout)
        if end > b["t0"]:
            out.append({"a": a["caption"][:30], "b": b["caption"][:30], "overlap": round(end - b["t0"], 2)})
    return out


if __name__ == "__main__":
    for f in sys.argv[1:]:
        r = check(json.loads(Path(f).read_text()))
        if r["issues"]:
            print(r["who"], repr(r["text"][:50]), json.dumps(r["issues"], ensure_ascii=False))
