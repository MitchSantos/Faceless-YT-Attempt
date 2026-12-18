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
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_qc  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CFG = json.loads((ROOT / "series/voices.json").read_text())
CACHE = ROOT / "assets/vo"
PRON = ROOT / "series/pronunciation.json"
KEY = lambda: os.environ.get("ELEVENLABS_API_KEY", "proxy-injected")
TAIL = " ..."           # appended to what ElevenLabs reads: without it v3 often chops a line's last syllable
                        # (measured: "Hoje eu viro lenda!" ended mid-word on 3/3 takes; with " ..." 0/2)
KEEP_AFTER = 0.35       # the take is trimmed this long after the last real word, with a fade, so the tail
FADE = 0.12             # the suffix buys can't leak a breath or mumble into the next line
ATTEMPTS = 3            # takes per line when the listen-back check hears a word wrong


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
            if cur and any(k.isalnum() for k in cur):
                words.append({"w": cur, "s": start, "e": prev_e})
            cur, start = "", None
            continue
        if start is None:
            start = s
        cur += ch
        prev_e = e
    if cur and any(k.isalnum() for k in cur):
        words.append({"w": cur, "s": start, "e": prev_e})
    return words


def spoken(text: str) -> str:
    """Caption text: the line without audio tags."""
    import re
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", "", text)).strip()


def _respell_map() -> dict:
    return {k.lower(): v for k, v in json.loads(PRON.read_text())["words"].items()} if PRON.exists() else {}


def respell(text: str) -> str:
    """The text ElevenLabs reads: dictionary respellings applied to whole words, audio tags untouched."""
    import re
    m = _respell_map()

    def sub(w):
        r = m.get(w.group(0).lower())
        if not r:
            return w.group(0)
        return r.upper() if w.group(0).isupper() and len(w.group(0)) > 1 else r
    parts = re.split(r"(\[[^\]]*\])", text)
    return "".join(p if p.startswith("[") else re.sub(r"[\wÀ-ÿ]+", sub, p) for p in parts)


def _norm(w: str) -> str:
    """Compare words the way an ear does: no accents, no case, stretched letters collapsed (PODEEER = poder)."""
    import re
    import unicodedata
    w = unicodedata.normalize("NFKD", w.lower())
    w = "".join(c for c in w if c.isalnum())
    return re.sub(r"(.)\1+", r"\1", w)


def transcribe(mp3: Path) -> str:
    """ElevenLabs speech-to-text on our own take: what a viewer would actually hear."""
    return transcribe_full(mp3).get("text", "")


def transcribe_full(mp3: Path) -> dict:
    """Full Scribe result: text plus words with start/end times (items of type "word")."""
    import uuid
    b = uuid.uuid4().hex
    fields = [("model_id", "scribe_v1"), ("language_code", "por"), ("tag_audio_events", "false")]
    body = b"".join(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode() for k, v in fields)
    body += (f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"take.mp3\"\r\n"
             f"Content-Type: audio/mpeg\r\n\r\n").encode() + mp3.read_bytes() + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/speech-to-text", data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={b}", "xi-api-key": KEY()})
    return json.load(urllib.request.urlopen(req, timeout=120))


_STT_OFF = []   # set once the key turns out to lack speech_to_text, so we stop asking


def listen(text: str, mp3: Path) -> dict:
    """Which intended words did not come out? Short function words are ignored (STT drops them, so do ears)."""
    if _STT_OFF:
        return {"error": _STT_OFF[0], "missing": [], "unchecked": True}
    try:
        heard = transcribe(mp3)
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            _STT_OFF.append("ElevenLabs key lacks the speech_to_text permission: pronunciation NOT checked")
            print(f"[voice] WARNING {_STT_OFF[0]}", flush=True)
            return {"error": _STT_OFF[0], "missing": [], "unchecked": True}
        raise
    got = {_norm(w) for w in heard.split()}
    want = [w for w in spoken(text).split() if len(_norm(w)) >= 3]
    missing = [w.strip(".,!?…;:\"'") for w in want if _norm(w) not in got]
    return {"heard": heard, "missing": missing}


TARGET_WPS = 3.2
RUSHED_WPS = 3.6   # kids 8-14 lose a line said faster than this; such a take is re-rolled like a chopped one


def _take(c: dict, tts: str) -> dict:
    body = {"text": tts, "model_id": CFG["model"], "language_code": CFG["language_code"], "voice_settings": c["settings"]}
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{c['voice_id']}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "xi-api-key": KEY()})
    return json.load(urllib.request.urlopen(req, timeout=120))


def line(who: str, text: str, check: bool = True, fresh: bool = False) -> dict:
    """One line of dialogue. Captions keep `text`; ElevenLabs reads respell(text). With check, every take is
    transcribed and re-rolled (up to ATTEMPTS) while a word comes out wrong. Every take is also measured
    (audio_qc) and re-rolled when the voice is chopped at either edge, which ElevenLabs does now and then.
    The take with the fewest defects wins; what is left is recorded in meta["listen"] for the pipeline."""
    c = CFG["cast"][who]
    tts = respell(text).rstrip() + TAIL
    key = hashlib.sha1(json.dumps([c["voice_id"], c["settings"], CFG["model"], tts]).encode()).hexdigest()[:12]
    meta_p, mp3 = CACHE / f"{who}-{key}.json", CACHE / f"{who}-{key}.mp3"
    if meta_p.exists() and not fresh and not audio_qc.check_file(mp3):   # a chopped cached take is replaced below
        meta = json.loads(meta_p.read_text())
        if not check or "listen" in meta:
            return meta
        meta["listen"] = {**listen(text, mp3), "takes": 1}   # cached before the listen-back check existed
        if meta["listen"].get("unchecked"):
            return meta   # can't hear it: keep the take, check again once STT works (listen not saved)
        if not meta["listen"]["missing"]:
            meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
            return meta
    CACHE.mkdir(parents=True, exist_ok=True)
    best = None
    for n in range(ATTEMPTS):
        d = _take(c, tts)
        tmp = CACHE / f"{who}-{key}.take{n}.mp3"
        tmp.write_bytes(base64.b64decode(d["audio_base64"]))
        lis = {"missing": []}
        if check:
            try:
                lis = listen(text, tmp)
            except Exception as e:  # noqa: BLE001
                lis = {"error": str(e)[:200], "missing": []}
        w_end = (_words(tts, d["alignment"]) or [{"e": None}])[-1]["e"]
        lis["audio"] = audio_qc.check_file(tmp, w_end, KEEP_AFTER)
        nw, w0 = len(_words_plain(text)), (_words(tts, d["alignment"]) or [{"s": 0}])[0]["s"]
        lis["wps"] = round(nw / max(0.3, (w_end or 0) - w0), 2) if w_end else None
        lis["rushed"] = bool(nw >= 4 and lis["wps"] and lis["wps"] > RUSHED_WPS)
        bad = lambda L: len(L["missing"]) + 2 * len(L["audio"]) + int(L.get("rushed", False))   # chopped > misheard > rushed
        if best is None or bad(lis) < bad(best[2]):
            best = (tmp, d, lis)
        if lis["audio"]:
            print(f"[voice] {who}: {[i['kind'] for i in lis['audio']]} in {spoken(text)[:40]!r} (take {n + 1})", flush=True)
        if lis["rushed"]:
            print(f"[voice] {who}: rushed ({lis['wps']} words/s) {spoken(text)[:40]!r} (take {n + 1})", flush=True)
        if not lis["missing"] and not lis["audio"] and not lis["rushed"]:
            break   # (also when unchecked: re-rolling blind would only cost credits)
        if lis["missing"]:
            print(f"[voice] {who}: heard {lis.get('heard')!r}, missing {lis['missing']} (take {n + 1})", flush=True)
    tmp, d, lis = best
    al = d["alignment"]
    words = _words(tts, al)
    _trim(tmp, mp3, words[-1]["e"] if words else al["character_end_times_seconds"][-1])
    for f in CACHE.glob(f"{who}-{key}.take*.mp3"):
        f.unlink()
    if lis.get("rushed"):   # v3 ignores voice_settings.speed: stretch the take (pitch kept) to a pace kids follow
        f = max(0.8, TARGET_WPS / lis["wps"])
        slow = mp3.with_suffix(".slow.mp3")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-filter:a", f"atempo={f:.3f}",
                        "-b:a", "128k", str(slow)], check=True)
        slow.replace(mp3)
        words = [{**w, "s": round(w["s"] / f, 3), "e": round(w["e"] / f, 3)} for w in words]
        lis = {**lis, "stretched": round(f, 3), "wps": round(lis["wps"] * f, 2), "rushed": False}
        print(f"[voice] {who}: slowed to {f:.2f}x -> {lis['wps']} words/s", flush=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                               capture_output=True, text=True).stdout)
    shown = _words_plain(text)
    if len(shown) == len(words):   # respellings are one word each: give captions back the real spelling
        words = [{**w, "w": s} for w, s in zip(words, shown)]
    meta = {"who": who, "text": text, "tts": tts, "file": str(mp3.relative_to(ROOT)), "duration": round(dur, 3),
            "speech_end": round(max([w["e"] for w in words] or [al["character_end_times_seconds"][-1]]), 3),
            "words": words, "caption": spoken(text), "listen": {**lis, "takes": n + 1}}
    meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    return meta


def _words_plain(text: str) -> list[str]:
    return [w for w in spoken(text).split() if any(k.isalnum() for k in w)]


def _trim(src: Path, dst: Path, end: float) -> None:
    """Cut the take KEEP_AFTER past the last word with a fade-out (and a 10 ms fade-in against clicks)."""
    stop = end + KEEP_AFTER
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af",
                    f"atrim=0:{stop:.3f},afade=t=in:d=0.01,afade=t=out:st={stop - FADE:.3f}:d={FADE}",
                    "-c:a", "libmp3lame", "-b:a", "128k", str(dst)], check=True)
