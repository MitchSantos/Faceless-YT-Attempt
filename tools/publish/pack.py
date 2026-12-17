"""Publish pack for one rendered episode: title, description, tags, cover still and thumbnail, checked by an isolated reviewer.

  python -m tools.publish.pack episodes/<slug>            # writes episodes/<slug>/publish/
  python -m tools.publish.pack episodes/<slug> --no-review # gates only (no reviewer call)

Output (episodes/<slug>/publish/):
  metadata.json   ready for tools.publish.upload (always uploads PRIVATE; a person publishes in Studio)
  publish.md      what a person reads before approving: titles, the reviewer's notes, the checklist
  cover.png       1080x1920 still (pick it as the Short's thumbnail frame in the YouTube app if you like)
  thumb.png       1280x720 thumbnail (for long-form / compilations)
Nothing here uploads anything.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import subprocess
import sys
import textwrap
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.gauntlet import llm  # noqa: E402
from tools.portable import FONT, ensure_utf8  # noqa: E402

CHANNEL = ROOT / "series/channel.json"
FPS = 24
BANNED = re.compile(r"roblox|minecraft|robux|fortnite|brookhaven|bedwars|blox\b|\boof\b|mrbeast|skibidi", re.I)
BAIT = re.compile(r"assista at[ée] o fim|n[ãa]o vai acreditar|inscreva|curta|like|comenta|link na bio", re.I)

PACK_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["titles", "description", "hashtags", "tags", "cover_beat", "thumb_text"],
    "properties": {
        "titles": {"type": "array", "items": {"type": "string"}, "minItems": 3, "maxItems": 3},
        "description": {"type": "string"},
        "hashtags": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 3},
        "tags": {"type": "array", "items": {"type": "string"}, "minItems": 5, "maxItems": 10},
        "cover_beat": {"type": "integer", "minimum": 0},
        "thumb_text": {"type": "string"},
    },
}
REVIEW_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["ranking", "issues", "approve", "summary"],
    "properties": {
        "ranking": {"type": "array", "items": {"type": "string"}},
        "issues": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["quote", "problem", "fix", "severity"],
            "properties": {"quote": {"type": "string"}, "problem": {"type": "string"}, "fix": {"type": "string"},
                           "severity": {"type": "string", "enum": ["fatal", "major", "minor"]}}}},
        "approve": {"type": "boolean"},
        "summary": {"type": "string"},
    },
}


def channel() -> dict:
    return json.loads(CHANNEL.read_text(encoding="utf-8"))


def script_text(script: dict, tl: dict) -> str:
    """The script with the times the rendered video actually has, so 'first 3 seconds' means the real first 3 seconds."""
    times = {b["i"]: (b["t0"], b["t1"]) for b in tl.get("beats", [])}
    out = [f"TITLE (working): {script['title']}", f"RUNTIME: {tl['end']:.1f}s"]
    if script.get("series"):
        out.append(f"SERIES: {script['series']}, part {script.get('part', 1)}")
    for i, b in enumerate(script["beats"]):
        t0, t1 = times.get(i, (None, None))
        when = f"{t0:.1f}-{t1:.1f}s" if t0 is not None else "?"
        out.append(f"[beat {i} | {when}] {b['speaker']}: \"{b['line']}\"  (on screen: {b['action']})")
    return "\n".join(out)


def gate(p: dict, n_beats: int) -> list[str]:
    errs = []
    for t in p["titles"]:
        if len(t) > 60:
            errs.append(f'title over 60 characters ({len(t)}): "{t}"')
        if BANNED.search(t) or BAIT.search(t):
            errs.append(f'title uses a banned or bait word: "{t}"')
        if "<" in t or ">" in t or "#" in t:
            errs.append(f'title has <, > or #: "{t}"')
        if sum(w.isupper() and len(w) > 2 for w in t.split()) > 1:
            errs.append(f'title shouts (more than one ALL-CAPS word): "{t}"')
    blob = " ".join([p["description"], *p["hashtags"], *p["tags"], p["thumb_text"]])
    if BANNED.search(blob):
        errs.append(f"banned name in description/tags/hashtags: {BANNED.search(blob).group(0)}")
    if BAIT.search(p["description"]):
        errs.append("description asks for engagement (not allowed on made-for-kids)")
    if len(p["description"]) > 200 or "<" in p["description"] or ">" in p["description"]:
        errs.append("description over 200 characters or contains < >")
    if not p["hashtags"] or p["hashtags"][0].lower() != "#cubopolis":
        errs.append("first hashtag must be #cubopolis")
    if sum(len(t) + 2 for t in p["tags"]) > 450:
        errs.append("tags over YouTube's 500-character budget")
    if len(p["thumb_text"].split()) > 4:
        errs.append(f'thumb_text over 4 words: "{p["thumb_text"]}"')
    if not 0 <= p["cover_beat"] < n_beats:
        errs.append(f"cover_beat {p['cover_beat']} out of range")
    return errs


def write(st: str, feedback: str = "", prev: dict | None = None, model: str = "sonnet") -> dict:
    user = llm.fence("script", st) + "\nPackage this Short."
    if feedback:
        if prev:
            user += "\n\nYour previous package:\n" + json.dumps(prev, ensure_ascii=False, indent=1)
        user += ("\n\nAn independent reviewer rejected parts of it. Keep what was not criticised (the reviewer's best title "
                 "first, if it had no major problem), fix or replace everything below:\n" + feedback)
    return llm.call(llm.prompt("publisher.md"), user, PACK_SCHEMA, model=model)


LOC_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["en", "es"],
              "properties": {l: {"type": "object", "additionalProperties": False, "required": ["title", "description"],
                                 "properties": {"title": {"type": "string"}, "description": {"type": "string"}}}
                             for l in ("en", "es")}}


def localize(title: str, desc: str) -> dict:
    """English + Spanish title/description on the same video (YouTube shows each viewer their language).
    The Brazilian channels leading this niche reach the world this way."""
    sysp = ("You adapt YouTube Short titles and descriptions for kids from Brazilian Portuguese into natural English and "
            "Latin-American Spanish, the way a kid in that country would say it. Keep the hook, the length (under 60 "
            "characters for titles), the emoji, character names and hashtags. Never add game or brand names. Return JSON.")
    try:
        out = llm.call(sysp, llm.fence("pt", f"TITLE: {title}\nDESCRIPTION: {desc}") + "\nAdapt it.", LOC_SCHEMA, model="sonnet")
    except llm.LLMError:
        return {}
    return {l: v for l, v in out.items() if 0 < len(v["title"]) <= 100 and not BANNED.search(v["title"] + v["description"])}


def blocking(rv: dict) -> list[dict]:
    """Fatal/major issues that matter: on the chosen title or the rest of the package, not on titles that lost."""
    win = rv["ranked_titles"][0].lower()
    losers = [t.lower() for t in rv["ranked_titles"][1:]]
    out = []
    for i in rv["issues"]:
        q = i["quote"].strip().lower()
        if i["severity"] == "minor":
            continue
        if i["severity"] == "major" and q not in win and any(q in t for t in losers):
            continue
        out.append(i)
    return out


def review(st: str, p: dict, files: dict, model: str = "opus") -> tuple[dict, dict]:
    ids = [f"T{i + 1}" for i in range(len(p["titles"]))]
    order = list(range(len(p["titles"])))
    random.shuffle(order)   # the reviewer never sees the writer's preferred order
    blind = {ids[k]: p["titles"][j] for k, j in enumerate(order)}
    pkg = "\n".join([*(f"{k}: {v}" for k, v in blind.items()), f"description: {p['description']}",
                     f"hashtags: {' '.join(p['hashtags'])}", f"tags: {', '.join(p['tags'])}",
                     f"thumb_text: {p['thumb_text'] or '(none)'}"])
    user = llm.fence("script", st) + "\n" + llm.fence("package", pkg)
    if files:
        user += "\nCover images in your working directory: " + ", ".join(files) + " (the small one is feed size)."
    r = llm.call(llm.prompt("packaging_reviewer.md"), user, REVIEW_SCHEMA, model=model, files=files)
    # quote-or-void: a critique that quotes nothing in the package is thrown away
    hay = pkg.lower()
    r["voided"] = [i for i in r["issues"] if i["quote"].strip().lower() not in hay]
    r["issues"] = [i for i in r["issues"] if i not in r["voided"]]
    ranked = [blind[k] for k in r["ranking"] if k in blind]
    r["ranked_titles"] = ranked + [t for t in p["titles"] if t not in ranked]
    return r, blind


# ---------- images ----------

def frame(video: Path, t: float, out: Path):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1", str(out)],
                   check=True)


def _text(img: Image.Image, text: str, box_w: int, y: int, size: int, anchor_x: int | None = None):
    if not text:
        return
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(str(FONT), size)
    lines = textwrap.wrap(text.upper(), 14) or [""]
    while max(d.textlength(ln, font=f) for ln in lines) > box_w and size > 30:
        size = int(size * 0.9)
        f = ImageFont.truetype(str(FONT), size)
    stroke = max(4, size // 9)
    for k, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        x = (img.width - w) / 2 if anchor_x is None else anchor_x
        yy = y + k * int(size * 1.08)
        d.text((x + stroke * 0.6, yy + stroke * 0.9), ln, font=f, fill=(0, 0, 0))   # drop shadow
        d.text((x, yy), ln, font=f, fill=(255, 214, 54) if k == len(lines) - 1 else (255, 255, 255),
               stroke_width=stroke, stroke_fill=(0, 0, 0))


def sharpness(img: Image.Image) -> float:
    g = img.convert("L").resize((270, 480))
    e = g.filter(ImageFilter.FIND_EDGES)
    px = list(e.get_flattened_data() if hasattr(e, "get_flattened_data") else e.getdata())
    m = sum(px) / len(px)
    return sum((v - m) ** 2 for v in px) / len(px)


def best_frame(ep: Path, video: Path, t0: float, t1: float, out: Path) -> tuple[Image.Image, float]:
    """The sharpest of 6 frames inside the beat. Uses the caption-free stills make.py keeps (4 per second) when they
    exist, else frames from the video (those have the burned-in captions)."""
    stills = ep / video.name.replace(".mp4", "_stills")
    cands = []
    for k in range(6):
        t = t0 + (0.15 + 0.7 * k / 5) * (t1 - t0)
        n = round(t * FPS / 6) * 6 + 1
        raw = stills / f"f_{n:04d}.jpg"
        if not raw.exists():
            raw = out / f"_frame{k}.png"
            frame(video, t, raw)
        img = Image.open(raw).convert("RGB")
        cands.append((sharpness(img), (n - 1) / FPS if raw.parent == stills else t, img))
        if raw.parent == out:
            raw.unlink()
    _, t, img = max(cands, key=lambda c: c[0])
    return img, t


def images(src: Image.Image, thumb_text: str, out: Path) -> dict:
    cover = src.resize((1080, int(1080 * src.height / src.width)), Image.LANCZOS)
    # Shorts safe zone: text in the top third, away from the bottom 20% and the right-hand buttons
    _text(cover, thumb_text, 860, int(cover.height * 0.12), 120)
    cover.save(out / "cover.png")
    # 16:9 thumbnail: blurred fill + the vertical frame's upper middle (where faces are) as the subject
    bg = src.resize((1280, int(1280 * src.height / src.width)), Image.LANCZOS)
    top = int(bg.height * 0.40 - 360)
    bg = bg.crop((0, max(0, top), 1280, max(0, top) + 720)).filter(ImageFilter.GaussianBlur(18))
    fg = src.resize((int(720 * src.width / src.height * 1.7), int(720 * 1.7)), Image.LANCZOS)
    fy = int(fg.height * 0.36 - 360)
    fg = fg.crop((0, max(0, fy), fg.width, max(0, fy) + 720))
    x = 1280 - fg.width - 40 if thumb_text else (1280 - fg.width) // 2
    bg.paste(fg, (x, 0))
    _text(bg, thumb_text, 1280 - fg.width - 120, 200, 130, anchor_x=50)
    bg.save(out / "thumb.png")
    cover.resize((180, 320), Image.LANCZOS).save(out / "_cover_feed.png")
    return {"cover.png": out / "cover.png", "cover_feed_size.png": out / "_cover_feed.png"}


# ---------- main ----------

def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pack(ep: Path, rounds: int = 2, do_review: bool = True, log=print) -> Path:
    mk = json.loads((ep / "make.json").read_text(encoding="utf-8"))
    sd = ROOT / mk["script"] if not Path(mk["script"]).is_absolute() else Path(mk["script"])
    script = json.loads((sd / "final.json").read_text(encoding="utf-8"))
    best = mk.get("best") or "video.mp4"
    video = ep / best
    tl_name = "timeline.json" if best == "video.mp4" else best.replace("video", "timeline").replace(".mp4", ".json")
    tl = json.loads((ep / tl_name).read_text(encoding="utf-8"))
    if not video.exists():
        raise SystemExit(f"no rendered video at {video}")
    out = ep / "publish"
    out.mkdir(exist_ok=True)
    st = script_text(script, tl)
    times = {b["i"]: (b["t0"], b["t1"]) for b in tl["beats"]}
    script_ok = "SHIP CANDIDATE" in (sd / "report.md").read_text(encoding="utf-8")
    ep_ok = "READY FOR HUMAN SPOT-CHECK" in (ep / "report.md").read_text(encoding="utf-8") if (ep / "report.md").exists() else False

    feedback, p, rv, files, history = "", None, None, {}, []
    for rnd in range(rounds + 1):
        log(f"[pack] writing package (round {rnd + 1})")
        p = write(st, feedback, p if feedback else None)
        errs = gate(p, len(script["beats"]))
        if errs:
            log("[pack] gate: " + "; ".join(errs))
            p = write(st, "\n".join(f"- {e}" for e in errs), p)
            errs = gate(p, len(script["beats"]))
        t0, t1 = times.get(p["cover_beat"], (0.0, min(2.0, tl["end"])))
        img, cover_t = best_frame(ep, video, t0, t1, out)
        files = images(img, p["thumb_text"], out)
        if not do_review:
            rv = {"approve": not errs, "issues": [], "voided": [], "summary": "not reviewed",
                  "ranked_titles": p["titles"], "ranking": []}
            break
        log("[pack] isolated review")
        rv, _ = review(st, p, files)
        bad = blocking(rv)
        history.append({"package": p, "gate": errs, "review": rv})
        log(f"[pack] approve={rv['approve']} fatal/major={len(bad)} voided={len(rv['voided'])}")
        if rv["approve"] and not bad and not errs:
            break
        feedback = "\n".join([f"- {e}" for e in errs] + [f"- reviewer's ranking, best first: {rv['ranked_titles']}"] +
                             [f'- [{i["severity"]}] "{i["quote"]}": {i["problem"]} -> {i["fix"]}' for i in rv["issues"]])
    blocking_ = blocking(rv)
    errs = gate(p, len(script["beats"]))
    ready = rv["approve"] and not blocking_ and not errs

    ch = channel()
    title = rv["ranked_titles"][0]
    desc = p["description"].strip()
    if ch.get("description_footer"):
        desc += "\n\n" + ch["description_footer"]
    desc += "\n\n" + " ".join(p["hashtags"])
    meta = {
        "snippet": {"title": title, "description": desc, "tags": p["tags"], "categoryId": ch["category_id"],
                    "defaultLanguage": ch["language"], "defaultAudioLanguage": ch["language"]},
        "localizations": localize(title, desc) if ch.get("translate_titles", True) else {},
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": ch["made_for_kids"],
                   "containsSyntheticMedia": ch["contains_synthetic_media"], "embeddable": True, "license": "youtube"},
        "video": str(video.relative_to(ROOT).as_posix()), "video_sha256": sha(video),
        "thumbnail": str((out / "thumb.png").relative_to(ROOT).as_posix()),
        "playlist": ch.get("playlists", {}).get(script.get("series") or "", "") or ch.get("playlists", {}).get("default", ""),
        "alt_titles": [t for t in rv["ranked_titles"][1:]   # only alternatives the reviewer had no major note on
                       if not any(i["severity"] != "minor" and i["quote"].strip().lower() in t.lower() for i in rv["issues"])], "is_short": tl["end"] <= 180,
        "pack_ready": ready, "script_shipped": script_ok, "episode_ready": ep_ok,
        "packed_at": datetime.now().isoformat(timespec="seconds"),
    }
    (out / "metadata.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "history.json").write_text(json.dumps(history, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "_cover_feed.png").unlink(missing_ok=True)

    ok = lambda b: "✅" if b else "❌"  # noqa: E731
    L = [f"# Publish pack: {title}", "",
         f"**Overall: {'READY TO APPROVE' if ready and script_ok and ep_ok else 'NOT READY'}** "
         "(nothing uploads until you run `tools.publish.approve` and then `tools.publish.upload`, and the upload is private)", "",
         "| Check | |", "|---|---|",
         f"| Script passed the gauntlet | {ok(script_ok)} |",
         f"| Render passed the frame review | {ok(ep_ok)} |",
         f"| Packaging gates (length, banned names, bait, hashtags) | {ok(not errs)} {'; '.join(errs)} |",
         f"| Isolated packaging reviewer approves | {ok(rv['approve'] and not blocking_)} |",
         f"| Made for kids | {meta['status']['selfDeclaredMadeForKids']} (series/channel.json) |",
         "| **You** watched it start to finish, with sound, on a phone | ⬜ |", "",
         "## Title", f"**{title}** ({len(title)} characters)", "",
         "Alternatives for Test & Compare: " + (" · ".join(f"{t} ({len(t)})" for t in meta["alt_titles"]) or "none clean enough"), "",
         "## Description (copy-paste)", "```", desc, "```", "",
         "## Other languages (YouTube shows each viewer theirs)"] + [f"- **{l}**: {v['title']}" for l, v in meta["localizations"].items()] + ["",
         "## Tags", ", ".join(p["tags"]), "",
         f"## Cover / thumbnail\nBeat {p['cover_beat']} at {cover_t:.1f}s, text: \"{p['thumb_text']}\". "
         "Files: `cover.png` (vertical), `thumb.png` (16:9).", "",
         f"## Reviewer\n_{rv['summary']}_"]
    L += [f'- **{i["severity"]}** "{i["quote"]}": {i["problem"]} → {i["fix"]}' for i in rv["issues"]]
    if rv.get("voided"):
        L.append(f"_{len(rv['voided'])} critique(s) voided for quoting nothing in the package._")
    L += ["", "## After upload", "- In Studio: check the Short's thumbnail frame; set Related video when a long-form exists.",
          "- At 48 h and 7 days: note *Stayed to watch* and average % viewed against the channel median."]
    (out / "publish.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    log(f"[pack] {'ready' if ready else 'NOT ready'}: {out / 'publish.md'}")
    return out


def main():
    ensure_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--rounds", type=int, default=2, help="rewrite rounds after a rejection")
    ap.add_argument("--no-review", action="store_true")
    a = ap.parse_args()
    pack(Path(a.episode).resolve(), a.rounds, not a.no_review)


if __name__ == "__main__":
    main()
