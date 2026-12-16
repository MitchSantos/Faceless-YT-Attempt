"""Generate character dialogue with ElevenLabs, audio-first.

Each line is rendered with /with-timestamps and cached by a hash of (voice, settings, text),
so re-running never pays twice. Returns durations + word timings the scene uses for
lip-sync, cuts and captions.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CFG = json.loads((ROOT / "series/voices.json").read_text())
CACHE = ROOT / "assets/vo"


def _words(text: str, al: dict) -> list[dict]:
    """Spoken words with times. v3 audio tags like [excited] are skipped: they are directions, not words."""
    words, cur, start, prev_e, depth = [], "", None, 0.0, 0
    for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch == "[":
            depth += 1
            continue
        if ch == "]":
            depth = max(0, depth - 1)
            continue
        if depth:
            continue
        if ch.isspace():
            if cur:
                words.append({"w": cur, "s": start, "e": prev_e})
            cur, start = "", None
            continue
        if start is None:
            start = s
        cur += ch
        prev_e = e
    if cur:
        words.append({"w": cur, "s": start, "e": prev_e})
    return words


def spoken(text: str) -> str:
    """Caption text: the line without audio tags."""
    import re
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", "", text)).strip()


def line(who: str, text: str) -> dict:
    c = CFG["cast"][who]
    key = hashlib.sha1(json.dumps([c["voice_id"], c["settings"], CFG["model"], text]).encode()).hexdigest()[:12]
    meta_p, mp3 = CACHE / f"{who}-{key}.json", CACHE / f"{who}-{key}.mp3"
    if meta_p.exists():
        return json.loads(meta_p.read_text())
    CACHE.mkdir(parents=True, exist_ok=True)
    body = {"text": text, "model_id": CFG["model"], "language_code": CFG["language_code"], "voice_settings": c["settings"]}
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{c['voice_id']}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 "xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy-injected")})
    d = json.load(urllib.request.urlopen(req, timeout=120))
    mp3.write_bytes(base64.b64decode(d["audio_base64"]))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                               capture_output=True, text=True).stdout)
    al = d["alignment"]
    meta = {"who": who, "text": text, "file": str(mp3.relative_to(ROOT)), "duration": round(dur, 3),
            "speech_end": round(max([w["e"] for w in _words(text, al)] or [al["character_end_times_seconds"][-1]]), 3),
            "words": _words(text, al), "caption": spoken(text)}
    meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    return meta
