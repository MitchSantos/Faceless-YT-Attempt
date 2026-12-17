"""Weekly long-form: compile finished episodes into one 16:9 video with a cold open, part cards and chapters.

  python -m tools.longform.compile --series "O poder do Pip"          # every episode of a story series, in part order
  python -m tools.longform.compile --since 2026-12-10                 # every episode uploaded since that date
  python -m tools.longform.compile --episodes episodes/a episodes/b   # an explicit list, in that order

Episodes are re-rendered natively in 16:9 (same cameras, wider frame; ~1-3 s a frame on the 5090) unless
--format pillarbox, which reuses the vertical videos over a blurred background (instant, looks cheaper).
Only approved episodes go in unless --allow-unapproved (internal drafts).

Output: episodes/_long/<slug>/long.mp4 plus publish/ (metadata.json, publish.md, thumb.png). The same
tools.publish.approve and tools.publish.upload then work on it (upload stays private).
"""
from __future__ import annotations

import argparse
import json
import random
import re
import shutil
import subprocess
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools/animation"))
from tools.gauntlet import llm  # noqa: E402
from tools.portable import FONT, ensure_utf8  # noqa: E402
from tools.publish import pack as P  # noqa: E402

W, H, FPS = 1920, 1080, 24
CARD_S = 1.6
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-fps_mode", "cfr", "-video_track_timescale", "24000",   # identical timebase on every piece, or stream-copy concat breaks
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]

LONG_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["teaser", "titles", "description_hook", "hashtags", "tags", "thumb_text"],
    "properties": {
        "teaser": {"type": "object", "additionalProperties": False, "required": ["episode", "beat"],
                   "properties": {"episode": {"type": "integer", "minimum": 0}, "beat": {"type": "integer", "minimum": 0}}},
        "titles": {"type": "array", "items": {"type": "string"}, "minItems": 3, "maxItems": 3},
        "description_hook": {"type": "string"},
        "hashtags": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 3},
        "tags": {"type": "array", "items": {"type": "string"}, "minItems": 8, "maxItems": 15},
        "thumb_text": {"type": "string"},
    },
}


def slugify(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60] or "compilado"


def run(cmd: list[str]):
    subprocess.run(cmd, check=True)


def duration(p: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True, check=True).stdout.strip())


# ---------- episodes ----------

class Ep:
    def __init__(self, d: Path):
        self.dir = d
        self.mk = json.loads((d / "make.json").read_text(encoding="utf-8"))
        sd = Path(self.mk["script"])
        self.script_dir = sd if sd.is_absolute() else ROOT / sd
        self.script = json.loads((self.script_dir / "final.json").read_text(encoding="utf-8"))
        best = self.mk.get("best") or "video.mp4"
        self.video = d / best
        tl_name = "timeline.json" if best == "video.mp4" else best.replace("video", "timeline").replace(".mp4", ".json")
        self.tl_path = d / tl_name
        self.tl = json.loads(self.tl_path.read_text(encoding="utf-8"))
        self.title = self.script["title"]
        self.part = self.script.get("part")
        self.series = self.script.get("series")

    def text(self, i: int) -> str:
        times = {b["i"]: (b["t0"], b["t1"]) for b in self.tl.get("beats", [])}
        L = [f"EPISODE {i}: {self.title}" + (f" (part {self.part} of '{self.series}')" if self.series else "")]
        for k, b in enumerate(self.script["beats"]):
            t0, t1 = times.get(k, (0, 0))
            L.append(f"  [beat {k} | {t0:.1f}-{t1:.1f}s] {b['speaker']}: \"{b['line']}\"  (on screen: {b['action']})")
        return "\n".join(L)


def find_episodes(a) -> list[Ep]:
    if a.episodes:
        return [Ep(Path(e).resolve()) for e in a.episodes]
    eps = []
    for mk in sorted((ROOT / "episodes").glob("*/make.json")):
        if mk.parent.name.startswith("_"):
            continue
        try:
            e = Ep(mk.parent)
        except (OSError, KeyError, json.JSONDecodeError):
            continue
        if a.series and (e.series or "").strip().lower() != a.series.strip().lower():
            continue
        if a.since:
            up = mk.parent / "publish/uploaded.json"
            if not up.exists() or json.loads(up.read_text(encoding="utf-8"))["at"][:10] < a.since:
                continue
        eps.append(e)
    if a.series:
        eps.sort(key=lambda e: e.part or 0)
    else:
        eps.sort(key=lambda e: (json.loads((e.dir / "publish/uploaded.json").read_text(encoding="utf-8"))["at"]
                                if (e.dir / "publish/uploaded.json").exists()
                                else datetime.fromtimestamp(e.dir.stat().st_mtime).isoformat()))
    return eps


# ---------- pictures ----------

def font(size: int):
    return ImageFont.truetype(str(FONT), size)


def card(bg: Image.Image, top: str, big: str, out: Path):
    """Part card: blurred, darkened frame of the episode + 'PARTE 2' + the episode title."""
    img = bg.convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(22))
    img = Image.blend(img, Image.new("RGB", (W, H), (10, 14, 30)), 0.45)
    d = ImageDraw.Draw(img)
    y = H // 2 - 120
    if top:
        f = font(84)
        d.text(((W - d.textlength(top, font=f)) / 2, y - 90), top, font=f, fill=(255, 214, 54), stroke_width=7, stroke_fill=(0, 0, 0))
    size = 132
    words, lines = big.split(), []
    while True:
        f = font(size)
        lines, cur = [], ""
        for w in words:
            if d.textlength((cur + " " + w).strip(), font=f) > W * 0.82:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        if len(lines) <= 2 or size < 60:
            break
        size -= 8
    for k, ln in enumerate(lines):
        d.text(((W - d.textlength(ln, font=f)) / 2, y + 20 + k * int(size * 1.12)), ln, font=f, fill=(255, 255, 255),
               stroke_width=max(6, size // 12), stroke_fill=(0, 0, 0))
    img.save(out)


def still_of(seg_dir: Path, seg: Path, t: float, tmp: Path) -> Image.Image:
    stills = seg_dir / f"{seg.stem}_stills"
    n = round(t * FPS / 6) * 6 + 1
    p = stills / f"f_{n:04d}.jpg"
    if not p.exists():
        p = tmp / "_still.png"
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(seg), "-frames:v", "1", str(p)])
    return Image.open(p).convert("RGB")


# ---------- clips ----------

def segment(e: Ep, seg_dir: Path, fmt: str, res: str, samples: int, log) -> Path:
    out = seg_dir / f"{e.dir.name}.mp4"
    if out.exists() and out.stat().st_mtime > e.tl_path.stat().st_mtime:
        log(f"  cached: {out.name}")
        return out
    if fmt == "native":
        from tools.gauntlet import make
        log(f"  rendering 16:9: {e.title}")
        make.render(e.tl_path, out, res, samples)
    else:
        log(f"  pillarbox: {e.title}")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(e.video), "-filter_complex",
             f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:2,eq=brightness=-0.10[bg];"
             f"[0:v]scale=-2:{H}[fg];[bg][fg]overlay=(W-w)/2:0", *ENC, str(out)])
    return out


def norm(src: Path, out: Path, ss: float | None = None, t: float | None = None):
    """Re-encode any piece to the same size, rate and audio layout so the concat can stream-copy."""
    cut = (["-ss", f"{ss:.3f}"] if ss is not None else []) + (["-t", f"{t:.3f}"] if t is not None else [])
    run(["ffmpeg", "-y", "-loglevel", "error", *cut, "-i", str(src), "-vf",
         f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,fps={FPS}",
         "-af", "aresample=48000", *ENC, str(out)])


def card_clip(png: Path, out: Path, sfx: Path | None):
    inputs = ["-loop", "1", "-t", f"{CARD_S}", "-i", str(png)]
    if sfx:
        inputs += ["-i", str(sfx)]
        af = ["-filter_complex", f"[1:a]volume=0.8,apad,atrim=0:{CARD_S}[a]", "-map", "0:v", "-map", "[a]"]
    else:
        inputs += ["-f", "lavfi", "-t", f"{CARD_S}", "-i", "anullsrc=r=48000:cl=stereo"]
        af = ["-map", "0:v", "-map", "1:a"]
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, *af, "-vf",
         f"zoompan=z='1+0.0008*on':d={int(CARD_S * FPS)}:s={W}x{H}:fps={FPS}", *ENC, "-shortest", str(out)])


def sfx(name: str) -> Path | None:
    import timeline as T   # tools/animation/timeline.py
    return T.sfx_path(name)


# ---------- packaging ----------

def package(eps: list[Ep], do_review: bool, rounds: int, log) -> tuple[dict, dict, list]:
    st = "\n\n".join(e.text(i) for i, e in enumerate(eps))
    feedback, p, rv, history = "", None, None, []
    for rnd in range(rounds + 1):
        log(f"[long] packaging (round {rnd + 1})")
        user = llm.fence("episodes", st) + "\nPackage this compilation."
        if feedback:
            user += ("\n\nYour previous package:\n" + json.dumps(p, ensure_ascii=False, indent=1) +
                     "\n\nAn independent reviewer rejected parts of it. Keep what was not criticised, fix the rest:\n" + feedback)
        p = llm.call(llm.prompt("publisher_long.md"), user, LONG_SCHEMA, model="sonnet")
        errs = gate(p, eps)
        if not do_review:
            rv = {"approve": not errs, "issues": [], "voided": [], "summary": "not reviewed", "ranked_titles": p["titles"]}
            break
        ids = [f"T{i + 1}" for i in range(3)]
        order = random.sample(range(3), 3)
        blind = {ids[k]: p["titles"][j] for k, j in enumerate(order)}
        te = p["teaser"]
        tline = (eps[te["episode"]].script["beats"][te["beat"]]["line"]
                 if te["episode"] < len(eps) and te["beat"] < len(eps[te["episode"]].script["beats"]) else "?")
        pkg = "\n".join([*(f"{k}: {v}" for k, v in blind.items()),
                         f"teaser: episode {te['episode']}, beat {te['beat']}: {tline}",
                         f"description_hook: {p['description_hook']}", f"hashtags: {' '.join(p['hashtags'])}",
                         f"tags: {', '.join(p['tags'])}", f"thumb_text: {p['thumb_text'] or '(none)'}"])
        log("[long] isolated review")
        rv = llm.call(llm.prompt("packaging_reviewer_long.md"), llm.fence("episodes", st) + "\n" + llm.fence("package", pkg),
                      P.REVIEW_SCHEMA, model="opus")
        hay = pkg.lower()
        rv["voided"] = [i for i in rv["issues"] if i["quote"].strip().lower() not in hay]
        rv["issues"] = [i for i in rv["issues"] if i not in rv["voided"]]
        ranked = [blind[k] for k in rv["ranking"] if k in blind]
        rv["ranked_titles"] = ranked + [t for t in p["titles"] if t not in ranked]
        bad = P.blocking(rv)
        history.append({"package": p, "gate": errs, "review": rv})
        log(f"[long] approve={rv['approve']} blocking={len(bad)} gate={len(errs)}")
        if rv["approve"] and not bad and not errs:
            break
        feedback = "\n".join([f"- {e}" for e in errs] + [f"- reviewer's ranking, best first: {rv['ranked_titles']}"] +
                             [f'- [{i["severity"]}] "{i["quote"]}": {i["problem"]} -> {i["fix"]}' for i in rv["issues"]])
    return p, rv, history


def gate(p: dict, eps: list[Ep]) -> list[str]:
    errs = []
    for t in p["titles"]:
        if not 20 <= len(t) <= 70:
            errs.append(f'title must be 20-70 characters ({len(t)}): "{t}"')
        if P.BANNED.search(t) or P.BAIT.search(t) or re.search(r"[<>#]", t):
            errs.append(f'title has a banned/bait word or < > #: "{t}"')
        if sum(w.isupper() and len(w) > 2 for w in t.split()) > 1:
            errs.append(f'title shouts: "{t}"')
    blob = " ".join([p["description_hook"], *p["hashtags"], *p["tags"], p["thumb_text"]])
    if P.BANNED.search(blob) or P.BAIT.search(p["description_hook"]):
        errs.append("banned name or engagement bait in description/tags")
    if len(p["description_hook"]) > 250 or re.search(r"[<>]", p["description_hook"]):
        errs.append("description_hook over 250 characters or has < >")
    if not p["hashtags"] or p["hashtags"][0].lower() != "#cubopolis":
        errs.append("first hashtag must be #cubopolis")
    if sum(len(t) + 2 for t in p["tags"]) > 450:
        errs.append("tags over the 500-character budget")
    if len(p["thumb_text"].split()) > 4:
        errs.append("thumb_text over 4 words")
    te = p["teaser"]
    if te["episode"] >= len(eps) or te["beat"] >= len(eps[te["episode"]].script["beats"]):
        errs.append(f"teaser {te} out of range")
    return errs


def thumb(img: Image.Image, text: str, out: Path):
    img = img.convert("RGB").resize((1280, 720), Image.LANCZOS)
    P._text(img, text, 620, 60, 120, anchor_x=50)
    img.save(out)


def stamp(t: float) -> str:
    t = int(t)
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60}:{t % 60:02d}"


# ---------- main ----------

def compile_long(eps: list[Ep], fmt: str, res: str, samples: int, do_review: bool, rounds: int, log=print) -> Path:
    if len(eps) < 2:
        raise SystemExit("need at least 2 episodes")
    p, rv, history = package(eps, do_review, rounds, log)
    title = rv["ranked_titles"][0]
    out = ROOT / "episodes/_long" / slugify(title)
    seg_dir, tmp, pub = out / "segments", out / "_tmp", out / "publish"
    for d in (seg_dir, tmp, pub):
        d.mkdir(parents=True, exist_ok=True)
    log(f"[long] {len(eps)} episodes -> {out}")
    segs = [segment(e, seg_dir, fmt, res, samples, log) for e in eps]

    pieces, chapters, t = [], [], 0.0
    # cold open: the teaser beat, ~4 s
    te = p["teaser"] if not gate(p, eps) else {"episode": len(eps) - 1, "beat": len(eps[-1].script["beats"]) // 2}
    e = eps[te["episode"]]
    b = next((x for x in e.tl["beats"] if x["i"] == te["beat"]), e.tl["beats"][0])
    t0 = max(0.0, b["t0"] - 0.3)
    dur = min(4.5, max(2.5, b["t1"] - b["t0"] + 0.8))
    norm(segs[te["episode"]], tmp / "00_teaser.mp4", t0, dur)
    pieces.append(tmp / "00_teaser.mp4")
    teaser_still = still_of(seg_dir, segs[te["episode"]], b["t0"] + 0.6 * (b["t1"] - b["t0"]), tmp)
    whoosh = sfx("whoosh-short") or sfx("whoosh-reverse-1s")
    for i, (e, seg) in enumerate(zip(eps, segs)):
        top = f"PARTE {e.part}" if e.part else f"EPISÓDIO {i + 1}"
        card(still_of(seg_dir, seg, 1.0, tmp), top, e.title, tmp / f"{i + 1:02d}_card.png")
        card_clip(tmp / f"{i + 1:02d}_card.png", tmp / f"{i + 1:02d}_a_card.mp4", whoosh)
        norm(seg, tmp / f"{i + 1:02d}_b_ep.mp4")
        chapters.append((0.0 if i == 0 else sum(duration(x) for x in pieces), e.title))
        pieces += [tmp / f"{i + 1:02d}_a_card.mp4", tmp / f"{i + 1:02d}_b_ep.mp4"]
    lst = tmp / "concat.txt"
    lst.write_text("".join(f"file '{x.as_posix()}'\n" for x in pieces), encoding="utf-8")
    raw = tmp / "raw.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(raw)])
    final = out / "long.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(final)])
    total = duration(final)
    log(f"[long] {final} ({total:.0f}s)")

    # packaging files, same layout as a Short's so approve/upload work unchanged
    thumb(teaser_still, p["thumb_text"], pub / "thumb.png")
    ch = P.channel()
    chap_txt = "\n".join(f"{stamp(s)} {name}" for s, name in chapters)
    desc = p["description_hook"].strip() + "\n\n" + chap_txt
    if ch.get("description_footer"):
        desc += "\n\n" + ch["description_footer"]
    desc += "\n\n" + " ".join(p["hashtags"])
    errs = gate(p, eps)
    blocking = P.blocking(rv)
    short_ch = [n for (s, n), (s2, _) in zip(chapters, chapters[1:] + [(total, "")]) if s2 - s < 10]
    eps_ok = all((e.dir / "publish/approved.json").exists() for e in eps)
    ready = rv["approve"] and not blocking and not errs and not short_ch
    meta = {
        "snippet": {"title": title, "description": desc, "tags": p["tags"], "categoryId": ch["category_id"],
                    "defaultLanguage": ch["language"], "defaultAudioLanguage": ch["language"]},
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": ch["made_for_kids"],
                   "containsSyntheticMedia": ch["contains_synthetic_media"], "embeddable": True, "license": "youtube"},
        "video": final.relative_to(ROOT).as_posix(), "video_sha256": P.sha(final),
        "thumbnail": (pub / "thumb.png").relative_to(ROOT).as_posix(),
        "playlist": ch.get("playlists", {}).get("long", "") or ch.get("playlists", {}).get("default", ""),
        "alt_titles": [x for x in rv["ranked_titles"][1:]
                       if not any(i["severity"] != "minor" and i["quote"].strip().lower() in x.lower() for i in rv["issues"])],
        "is_short": False, "pack_ready": ready, "script_shipped": True, "episode_ready": eps_ok,
        "episodes": [e.dir.relative_to(ROOT).as_posix() for e in eps], "format": fmt, "teaser": te,
        "packed_at": datetime.now().isoformat(timespec="seconds"),
    }
    (pub / "metadata.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    (pub / "history.json").write_text(json.dumps(history, indent=1, ensure_ascii=False), encoding="utf-8")
    ok = lambda x: "✅" if x else "❌"  # noqa: E731
    L = [f"# Long-form: {title}", "", f"**{'READY TO APPROVE' if ready and eps_ok else 'NOT READY'}**, "
         f"{total / 60:.1f} min, {len(eps)} episodes, {fmt} 16:9. Upload stays private until you publish in Studio.", "",
         "| Check | |", "|---|---|",
         f"| Every episode was approved as a Short | {ok(eps_ok)} |",
         f"| Packaging gates | {ok(not errs)} {'; '.join(errs)} |",
         f"| Isolated reviewer approves title + teaser | {ok(rv['approve'] and not blocking)} |",
         f"| Chapters each ≥ 10 s | {ok(not short_ch)} {', '.join(short_ch)} |",
         "| **You** watched it start to finish, with sound | ⬜ |", "",
         "## Title", f"**{title}** ({len(title)} characters)", "",
         "Alternatives for Test & Compare: " + (" · ".join(meta["alt_titles"]) or "none clean enough"), "",
         f"## Cold open\nEpisode {te['episode'] + 1} \"{eps[te['episode']].title}\", beat {te['beat']}, {dur:.1f}s.", "",
         "## Description (copy-paste)", "```", desc, "```", "", "## Tags", ", ".join(p["tags"]), "",
         f"## Thumbnail\n`thumb.png`, text \"{p['thumb_text']}\"", "", f"## Reviewer\n_{rv['summary']}_"]
    L += [f'- **{i["severity"]}** "{i["quote"]}": {i["problem"]} → {i["fix"]}' for i in rv["issues"]]
    if ch["made_for_kids"]:
        L += ["", "_Made for kids: end screens and cards are unavailable, so there is no end card._"]
    (pub / "publish.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    log(f"[long] {'ready' if ready else 'NOT ready'}: {pub / 'publish.md'}")
    return out


def main():
    ensure_utf8()
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--series")
    g.add_argument("--since", help="YYYY-MM-DD: episodes uploaded on or after this date")
    g.add_argument("--episodes", nargs="+")
    ap.add_argument("--format", default="native", choices=["native", "pillarbox"])
    ap.add_argument("--res", default="1920x1080")
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--allow-unapproved", action="store_true", help="include episodes nobody approved (internal drafts)")
    ap.add_argument("--no-review", action="store_true")
    ap.add_argument("--rounds", type=int, default=2)
    a = ap.parse_args()
    eps = find_episodes(a)
    if not a.allow_unapproved:
        from tools.publish.approve import check
        skipped = [e for e in eps if not check(e.dir)[0]]
        for e in skipped:
            print(f"[long] skipping unapproved: {e.dir.name}")
        eps = [e for e in eps if e not in skipped]
    print(f"[long] episodes: {[e.title for e in eps]}")
    compile_long(eps, a.format, a.res, a.samples, not a.no_review, a.rounds)


if __name__ == "__main__":
    main()
