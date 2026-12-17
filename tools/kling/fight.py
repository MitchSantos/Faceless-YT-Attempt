"""Original anime-fight Shorts with Kling, end to end. Design: docs/kling/PIPELINE.md

    python -m tools.kling.fight                      # provider from series/kling.json (default: dry, free)
    python -m tools.kling.fight --provider fal --length 15 --fighters neide kaua
    python -m tools.kling.fight --plan-only          # write + gate + judge only: free, no video

Steps: write 3 concepts -> code gate -> blind judge -> start frames -> pick -> 480p drafts -> clip review ->
1080p final -> clip review -> word captions + loudnorm -> episodes_kling/<slug>/video.mp4 + report.md.
Every paid call goes through ledger.check first; a cap stops the run with the reason in the report.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools/animation"))

from tools.gauntlet import llm  # noqa: E402
from tools.gauntlet.frame_review import STEP, sheets  # noqa: E402
from tools.kling import ledger, providers  # noqa: E402
from tools.portable import FONTS, ff  # noqa: E402
import voice  # noqa: E402

OUT = ROOT / "episodes_kling"

# Other people's characters, franchises, games, brands and real people. A concept that names any of them is
# rejected before a cent is spent (the judge also checks for thin copies the regex can't see).
BANNED = re.compile(r"\b(" + "|".join([
    "naruto", "sasuke", "goku", "vegeta", "dragon ?ball", "kamehameha", "rasengan", "one ?piece", "luffy", "zoro",
    "saitama", "one[- ]?punch", "jujutsu", "gojo", "sukuna", "demon ?slayer", "tanjiro", "bleach", "ichigo",
    "attack on titan", "chainsaw ?man", "solo leveling", "jinwoo", "my hero", "deku", "all might",
    "jojo", "hunter ?x", "killua", "evangelion", "pokemon", "pok[eé]mon", "pikachu",
    "hulk", "marvel", "avengers", "thanos", "batman", "superman", "spider-?man", "dc comics", "goku",
    "sonic", "mario", "zelda", "street fighter", "hadouken", "mortal kombat", "tekken", "roblox", "minecraft",
    "fortnite", "free ?fire", "brookhaven", "skibidi", "mrbeast", "bruce lee", "neymar", "pel[eé]", "ronaldo",
    "messi", "lula", "bolsonaro", "ifood", "rappi", "uber", "coca-?cola", "nike", "adidas", "disney", "pixar",
    "ghibli", "totoro", "kling", "sora", "veo"]) + r")\b", re.I)

CONSISTENCY = ("Each character keeps exactly the described look in every shot: same face, hair, outfit and colours "
               "from the first frame to the last. Hands with five fingers. Consistent screen direction. Every hit is "
               "readable: wind-up, impact frame, reaction. One continuous location; each fighter keeps their side of the "
               "frame and the camera never crosses the line between them; one attack at a time, never two at once.")
AVOID = "blood, gore, text, logos, watermark, subtitles, extra characters, morphing faces, extra limbs"

CONCEPTS = {
    "type": "object", "required": ["concepts"],
    "properties": {"concepts": {"type": "array", "items": {
        "type": "object",
        "required": ["title_pt", "fighters", "setting", "hook", "start_frame", "shots", "lines", "sound", "button"],
        "properties": {
            "title_pt": {"type": "string"},
            "fighters": {"type": "array", "items": {"type": "string"}},
            "setting": {"type": "string"},
            "hook": {"type": "string", "description": "what makes someone stop scrolling in the first 2 s"},
            "start_frame": {"type": "string", "description": "first frame: who is where, setting, light, camera"},
            "shots": {"type": "array", "items": {"type": "object", "required": ["t0", "t1", "what"], "properties": {
                "t0": {"type": "number"}, "t1": {"type": "number"}, "what": {"type": "string"}}}},
            "lines": {"type": "array", "items": {"type": "object", "required": ["who", "t", "pt"], "properties": {
                "who": {"type": "string"}, "t": {"type": "number"}, "pt": {"type": "string"},
                "delivery": {"type": "string"}}}},
            "sound": {"type": "string"},
            "button": {"type": "string", "description": "the last beat: why someone rewatches or comments"}}}}}}

RANKING = {
    "type": "object", "required": ["ranking", "notes"],
    "properties": {
        "ranking": {"type": "array", "items": {"type": "string"}},
        "notes": {"type": "array", "items": {"type": "object", "required": ["id", "quote", "problem"], "properties": {
            "id": {"type": "string"}, "quote": {"type": "string"}, "problem": {"type": "string"},
            "disqualify": {"type": "boolean"}}}}}}

FRAME_PICK = {
    "type": "object", "required": ["pick", "reasons"],
    "properties": {"pick": {"type": "string", "description": "frame file name, or 'none'"},
                   "reasons": {"type": "array", "items": {"type": "object", "required": ["frame", "verdict", "why"],
                               "properties": {"frame": {"type": "string"}, "verdict": {"type": "string"},
                                              "why": {"type": "string"}}}}}}

CLIP = {
    "type": "object", "required": ["faces", "outfits", "hits", "speech", "issues", "followed_plan", "verdict"],
    "properties": {
        **{k: {"type": "integer", "minimum": 1, "maximum": 5} for k in ("faces", "outfits", "hits", "speech")},
        "issues": {"type": "array", "items": {"type": "object", "required": ["t", "what", "severity"], "properties": {
            "t": {"type": "number"}, "what": {"type": "string"},
            "severity": {"type": "string", "enum": ["fatal", "major", "minor"]}}}},
        "followed_plan": {"type": "string"},
        "verdict": {"type": "string", "enum": ["ship", "fix first", "reject"]}}}


def cfg() -> dict:
    return json.loads((ROOT / "series/kling.json").read_text())


def roster() -> dict:
    return json.loads((ROOT / "series/fighters.json").read_text())


def slugify(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:50] or "fight"


# ---------- 1-3: write, gate, judge (free) ----------

def write(n: int, length: int, fighters: list[str] | None, feedback: str = "") -> list[dict]:
    R = roster()
    pool = {k: v for k, v in R["fighters"].items() if not fighters or k in fighters}
    user = (f"Roster (use these ids only):\n{json.dumps({k: {x: v[x] for x in ('name', 'power', 'voice', 'moves')} for k, v in pool.items()}, ensure_ascii=False, indent=1)}\n\n"
            f"Length: {length} seconds, one continuous generation, vertical 9:16.\nWrite {n} concepts.")
    if fighters:
        user += f"\nEvery concept must use exactly these fighters: {', '.join(fighters)}."
    if feedback:
        user += f"\n\nThe previous batch was rejected:\n{feedback}"
    return llm.call(llm.prompt("fight_writer.md"), user, CONCEPTS, model="sonnet", timeout=600)["concepts"]


def gate(c: dict, length: int) -> list[str]:
    R = roster()["fighters"]
    errs = []
    blob = json.dumps(c, ensure_ascii=False)
    if (m := BANNED.search(blob)):
        errs.append(f"names something that isn't ours: {m.group(0)!r}")
    bad = [f for f in c["fighters"] if f not in R]
    if bad:
        errs.append(f"unknown fighters {bad}")
    if not 1 <= len(c["fighters"]) <= 2:
        errs.append("needs 1 or 2 fighters")
    for ln in c["lines"]:
        if ln["who"] not in c["fighters"]:
            errs.append(f"line by {ln['who']} who isn't in the fight")
        if len(ln["pt"].split()) > 8:
            errs.append(f"line over 8 words: {ln['pt']!r}")
        if re.search(r"([a-zA-ZÀ-ÿ])\1\1", ln["pt"]):
            errs.append(f"stretched spelling: {ln['pt']!r}")
    low = blob.lower()
    for f in c["fighters"]:
        mv = [m["name"] for m in R.get(f, {}).get("moves", [])]
        if mv and not any(n.lower() in low for n in mv):
            errs.append(f"{R[f]['name']} uses none of their named specials {mv}")
    sh = sorted(c["shots"], key=lambda s: s["t0"])
    if not sh or sh[0]["t0"] > 0.01 or abs(sh[-1]["t1"] - length) > 0.6:
        errs.append(f"shots must cover 0-{length}s")
    for a, b in zip(sh, sh[1:]):
        if b["t0"] - a["t1"] > 0.3:
            errs.append(f"gap between shots at {a['t1']}s")
    return errs


def judge(concepts: list[dict]) -> tuple[list[dict], dict]:
    ids = [f"C{k}" for k in random.sample(range(100, 999), len(concepts))]
    by = dict(zip(ids, concepts))
    order = list(ids)
    random.shuffle(order)
    body = "\n\n".join(llm.fence(f"concept-{i}", json.dumps(by[i], ensure_ascii=False, indent=1)) for i in order)
    out = llm.call(llm.prompt("fight_judge.md"), f"Concepts by id: {', '.join(order)}\n\n{body}\n\nRank them.",
                   RANKING, model="opus", timeout=600)
    dq = {n["id"] for n in out["notes"] if n.get("disqualify")}
    ranked = [by[i] for i in out["ranking"] if i in by and i not in dq]
    return ranked, out


def revise(c: dict, notes: list[dict], length: int) -> dict:
    """One rewrite of the winner with the judge's notes on it (quote + problem), then the gate again."""
    fb = "\n".join(f"- \"{n['quote']}\": {n['problem']}" for n in notes)
    user = (f"Roster ids: {', '.join(roster()['fighters'])}. Length {length}s.\nThis concept won, but fix these notes "
            f"without losing what made it win:\n{fb}\n\n{llm.fence('concept', json.dumps(c, ensure_ascii=False, indent=1))}\n"
            f"Return exactly 1 concept.")
    out = llm.call(llm.prompt("fight_writer.md"), user, CONCEPTS, model="sonnet", timeout=600)["concepts"]
    return out[0] if out and not gate(out[0], length) else c


# ---------- prompts (code, not the model, assembles them) ----------

def looks(c: dict) -> str:
    R = roster()
    return " ".join(f"{R['fighters'][f]['name']}: {R['fighters'][f]['look']}." for f in c["fighters"])


def image_prompt(c: dict) -> str:
    return (f"Vertical 9:16 anime key frame, {roster()['style']}. {c['start_frame']} Characters: {looks(c)} "
            f"Faces clearly visible, no text, no logos.")


def effects(c: dict) -> str:
    R = roster()["fighters"]
    return " ".join(f"{R[k]['name']}'s powers are {R[k]['signature']}." for k in c["fighters"] if R[k].get("signature"))


def video_prompt(c: dict) -> str:
    R = roster()["fighters"]
    shots = "\n".join(f"{s['t0']:g}-{s['t1']:g}s: {s['what']}" for s in sorted(c["shots"], key=lambda s: s["t0"]))
    said = "\n".join(f"At {l['t']:g}s {R[l['who']]['name']} says in Brazilian Portuguese"
                     f"{' (' + l['delivery'] + ')' if l.get('delivery') else ''}: \"{l['pt']}\""
                     for l in c["lines"])
    return (f"Hand-drawn 2D anime fight, sakuga style, {roster()['style']}, dynamic 3D camera sweeping around the fighters. Setting: {c['setting']}\n"
            f"Characters: {looks(c)}\nEffects: {effects(c)}\n{shots}\n{said}\nSound: {c['sound']}\n{CONSISTENCY}")


def plan_txt(c: dict) -> str:
    R = roster()["fighters"]
    return ("SHOTS\n" + "\n".join(f"{s['t0']:g}-{s['t1']:g}s {s['what']}" for s in c["shots"]) +
            "\n\nLINES (Brazilian Portuguese)\n" + "\n".join(f"{l['t']:g}s {R[l['who']]['name']}: {l['pt']}" for l in c["lines"]))


# ---------- 4-8: frames, drafts, review (paid) ----------

def paid(C: dict, slug: str, step: str, kind: str, seconds: float = 0, n: int = 1) -> float:
    usd = ledger.estimate(C, kind, seconds, n)
    ledger.check(C, slug, usd)
    return usd


def pick_frame(c: dict, frames: list[Path]) -> tuple[Path | None, dict]:
    R = roster()["fighters"]
    with tempfile.TemporaryDirectory() as tmp:
        files = {p.name: p for p in frames}
        for f in c["fighters"]:
            p = Path(tmp) / f"card_{f}.txt"
            p.write_text(f"{R[f]['name']}: {R[f]['look']}")
            files[p.name] = p
        out = llm.call(llm.prompt("fight_frame.md"), f"Candidates: {', '.join(p.name for p in frames)}. Pick one.",
                       FRAME_PICK, model="opus", timeout=600, files=files)
    hit = [p for p in frames if p.name == out["pick"]]
    return (hit[0] if hit else None), out


def heard(video: Path) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        mp3 = Path(tmp) / "a.mp3"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-b:a", "96k", str(mp3)], check=True)
        return voice.transcribe_full(mp3)


def review_clip(c: dict, video: Path, length: float, stt: dict) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        shs = sheets(video, Path(tmp) / "s", length)
        (Path(tmp) / "plan.txt").write_text(plan_txt(c))
        (Path(tmp) / "heard.txt").write_text(stt.get("text") or "(no speech heard)")
        files = {p.name: p for p in shs} | {n: Path(tmp) / n for n in ("plan.txt", "heard.txt")}
        out = llm.call(llm.prompt("fight_clip.md"), f"{len(shs)} sheets, {STEP}s between frames, {length:.1f}s clip. Review it.",
                       CLIP, model="opus", timeout=600, files=files)
    sampled = [round(i * STEP, 2) for i in range(int(length / STEP) + 1)]
    out["voided"] = [i for i in out["issues"] if not any(abs(i["t"] - s) <= STEP / 2 + 0.01 for s in sampled)]
    out["issues"] = [i for i in out["issues"] if i not in out["voided"]]
    out["blocking"] = [i for i in out["issues"] if i["severity"] in ("fatal", "major")]
    out["passed"] = (out["verdict"] == "ship" and not out["blocking"] and min(out["faces"], out["outfits"]) >= 4)
    out["score"] = out["faces"] + out["outfits"] + out["hits"] + out["speech"] - 3 * len(out["blocking"])
    return out


# ---------- 9: finish ----------

def captions(stt: dict, w: int, h: int) -> str | None:
    """Cubópolis word captions from the clip's own speech timings, grouped into lines at pauses."""
    import assemble
    ws = [x for x in stt.get("words", []) if x.get("type") == "word"]
    if not ws:
        return None
    lines, cur = [], []
    for x in ws:
        if cur and x["start"] - cur[-1]["e"] > 0.6:
            lines.append(cur); cur = []
        cur.append({"w": x["text"], "s": x["start"], "e": x["end"]})
    lines.append(cur)
    tl = {"caption_mode": "word", "lines": [{"who": "x", "t0": l[0]["s"], "t1": l[-1]["e"], "words": l, "keyword": None,
                                            "caption": " ".join(x["w"] for x in l)} for l in lines]}
    return assemble.ass_story(tl, w, h)


def finish(raw: Path, stt: dict, out: Path) -> Path:
    w, h = 1080, 1920
    vf = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
    ass = captions(stt, w, h)
    if ass:
        sub = out.parent / "captions.ass"
        sub.write_text(ass, encoding="utf-8")
        vf += f",subtitles=filename={ff(sub)}:fontsdir={ff(FONTS)}"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-vf", vf, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-r", "24", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(out)], check=True)
    return out


# ---------- orchestration ----------

def run(C: dict, length: int, fighters: list[str] | None, plan_only: bool, review_dry: bool, log=print) -> Path:
    R: dict = {"provider": C["provider"], "length": length}
    concepts, feedback = [], ""
    for rnd in range(2):
        log(f"writing concepts (round {rnd + 1})")
        batch = write(3, length, fighters, feedback)
        ok = [(c, gate(c, length)) for c in batch]
        concepts = [c for c, e in ok if not e]
        R.setdefault("gate", []).extend([{"title": c["title_pt"], "errors": e} for c, e in ok if e])
        if concepts:
            break
        feedback = "\n".join(f"- {c['title_pt']}: {'; '.join(e)}" for c, e in ok)
    if not concepts:
        return report(OUT / "_failed", R | {"stopped": "no concept passed the gate"})
    log(f"judging {len(concepts)} concepts")
    ranked, R["judge"] = judge(concepts)
    if not ranked:
        return report(OUT / "_failed", R | {"stopped": "judge disqualified every concept"})
    c = ranked[0]
    win_id = R["judge"]["ranking"][0] if R["judge"]["ranking"] else None
    notes = [n for n in R["judge"]["notes"] if n["id"] == win_id]
    if notes:
        log(f"revising the winner with {len(notes)} judge notes")
        R["before_revision"] = c
        c = revise(c, notes, length)
    slug = slugify(c["title_pt"])
    ep = OUT / slug
    ep.mkdir(parents=True, exist_ok=True)
    (ep / "concept.json").write_text(json.dumps(c, ensure_ascii=False, indent=1))
    (ep / "prompts.txt").write_text(f"IMAGE\n{image_prompt(c)}\n\nVIDEO\n{video_prompt(c)}\n\nNEGATIVE\n{AVOID}\n")
    R["concept"] = c
    if plan_only:
        return report(ep, R | {"stopped": "plan only (no video requested)"})

    P = providers.get(C)
    dry = C["provider"] == "dry"
    reviews = not dry or review_dry
    try:
        log("start frames")
        frames = []
        for k in range(C["frames"]):
            usd = paid(C, slug, "frame", "image")
            frames.append(P.image(image_prompt(c), ep / f"frame_{k + 1}.png", C["aspect_ratio"]))
            ledger.log(C, slug, "frame", "image", usd)
        if reviews:
            frame, R["frame_pick"] = pick_frame(c, frames)
            if not frame:
                return report(ep, R | {"stopped": "no usable start frame"})
        else:
            frame, R["frame_pick"] = frames[0], {"pick": frames[0].name, "reasons": "skipped: dry run"}

        def take(res: str, name: str, seed: int | None = None) -> dict:
            usd = paid(C, slug, name, res, length)
            path, meta = P.video(video_prompt(c), frame, length, res, ep / f"{name}.mp4", C["aspect_ratio"], AVOID, seed)
            ledger.log(C, slug, name, res, usd, seconds=length, request_id=meta.get("request_id"))
            stt = heard(path) if not dry else {"text": "", "words": []}
            rv = review_clip(c, path, length, stt) if reviews else {"passed": True, "score": 0, "skipped": "dry run"}
            log(f"{name}: {'pass' if rv['passed'] else 'fail'} (score {rv.get('score')})")
            return {"name": name, "path": str(path), "meta": meta, "stt": stt, "review": rv}

        log(f"{C['drafts']} drafts at 480p")
        drafts = [take("480p", f"draft_{k + 1}", seed=random.randint(1, 2**31 - 1)) for k in range(C["drafts"])]
        R["drafts"] = [{k: d[k] for k in ("name", "meta", "review")} for d in drafts]
        best = max(drafts, key=lambda d: (d["review"]["passed"], d["review"].get("score", 0)))
        if not best["review"]["passed"]:
            return report(ep, R | {"stopped": "no draft passed review: the prompt itself needs work (see draft notes)"})
        final = None
        for k in range(1 + C["final_retries"]):
            log(f"final 1080p (try {k + 1})")
            f = take("1080p", f"final_{k + 1}", seed=best["meta"].get("seed"))
            R.setdefault("finals", []).append({k2: f[k2] for k2 in ("name", "meta", "review")})
            if f["review"]["passed"]:
                final = f
                break
        if not final:
            return report(ep, R | {"stopped": "1080p take failed review"})
        log("captions + loudnorm")
        finish(Path(final["path"]), final["stt"], ep / "video.mp4")
        R["video"] = str((ep / "video.mp4").relative_to(ROOT))
    except ledger.BudgetError as e:
        return report(ep, R | {"stopped": f"budget: {e}"})
    except providers.ProviderError as e:
        return report(ep, R | {"stopped": f"provider: {e}"})
    return report(ep, R)


def report(ep: Path, R: dict) -> Path:
    ep.mkdir(parents=True, exist_ok=True)
    slug = ep.name
    R["spent_usd"] = ledger.spent(slug)
    (ep / "report.json").write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str))
    L = [f"# {R.get('concept', {}).get('title_pt', slug)}",
         f"**{'READY FOR HUMAN REVIEW' if R.get('video') and not R.get('stopped') else 'STOPPED: ' + str(R.get('stopped'))}**",
         f"Provider {R['provider']}, {R['length']}s, spent ${R['spent_usd']:.2f}"]
    for g in R.get("gate", []):
        L.append(f"- gate rejected {g['title']!r}: {'; '.join(g['errors'])}")
    for d in R.get("drafts", []) + R.get("finals", []):
        rv = d["review"]
        L.append(f"## {d['name']}: {'pass' if rv.get('passed') else 'fail'} "
                 + (f"(faces {rv['faces']}, outfits {rv['outfits']}, hits {rv['hits']}, speech {rv['speech']}, {rv['verdict']})" if "faces" in rv else f"({rv.get('skipped')})"))
        for i in rv.get("issues", []):
            L.append(f"- {i['t']:.1f}s [{i['severity']}] {i['what']}")
    (ep / "report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return ep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider")
    ap.add_argument("--length", type=int)
    ap.add_argument("--fighters", nargs="*")
    ap.add_argument("--plan-only", action="store_true")
    ap.add_argument("--review-dry", action="store_true", help="run the vision reviewers even on dry stand-in clips")
    a = ap.parse_args()
    C = cfg()
    if a.provider:
        C["provider"] = a.provider
    run(C, a.length or C["length"], a.fighters, a.plan_only, a.review_dry, log=lambda m: print(f"[fight] {m}", flush=True))


if __name__ == "__main__":
    main()
