"""One command, premise -> finished Short, with a gate at every step.

  python -m tools.gauntlet.make "Pip tenta ensinar o Bop a ficar parado"
  python -m tools.gauntlet.make --from scripts/<slug>          # skip writing, use an approved script

Steps (each one can stop the run; nothing is rendered unless the step before it passed):
  1. script gauntlet (writer -> gates -> isolated editor + Brazilian kid/parent panel -> blind tournament)
  2. stager (isolated) turns the approved script into shots/actions; words are copied by code, never rewritten
  3. voices (ElevenLabs, cached) -> exact timeline -> pacing QC (cut by 1.6s, max 2s shots, no dead air)
  4. render (Blender Cycles) + assemble (captions, SFX, music, -14 LUFS)
  5. loudness check + frame review by a fresh reviewer that sees only contact sheets
  6. if the frame review has fatal/major notes: re-stage with those notes and re-render (keeps the better cut)
Output: episodes/<slug>/ with report.md (read this first), video.mp4, stage.json, timeline.json, reviews.
"""
from __future__ import annotations

import argparse
import os
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from . import benchmark, frame_review, llm, run, stage

sys.path.insert(0, str(llm.ROOT / "tools/animation"))
import assemble  # noqa: E402
import timeline as T  # noqa: E402
from tools.portable import ensure_utf8  # noqa: E402

PY = sys.executable


def loudness(video: Path) -> float | None:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1]) if m else None


def render(tl_path: Path, out: Path, res: str, samples: int) -> None:
    frames = out.parent / f"{out.stem}_frames"
    from tools.render_farm import client as farm
    if farm.available() and os.environ.get("RENDER_LOCAL") != "1":
        # Modal GPUs, preview quality while we fix story and camera (the farm refuses more than 720p/32 samples)
        farm.render_frames(tl_path, frames, "540x960", 16)
    else:
        subprocess.run([PY, str(llm.ROOT / "tools/animation/director.py"), str(tl_path), "--render", str(frames),
                        "--res", res, "--samples", str(samples)], check=True, stdout=subprocess.DEVNULL)
    assemble.main(str(tl_path), str(frames), str(out))
    keep_stills(frames, out.parent / f"{out.stem}_stills")
    shutil.rmtree(frames, ignore_errors=True)


def camera_audit(tl_path: Path) -> list[dict]:
    """Build the scene without rendering and check every spoken line: speaker on frame, facing us, unblocked.
    Costs ~20 s of CPU; catches staging that no camera can save before an expensive render."""
    aud = tl_path.with_suffix(".audit.json")
    subprocess.run([PY, str(llm.ROOT / "tools/animation/director.py"), str(tl_path), "--audit", str(aud)],
                   check=True, stdout=subprocess.DEVNULL)
    return [r for r in json.loads(aud.read_text()) if r["problems"]]


def keep_stills(frames: Path, stills: Path, every: int = 6) -> None:
    """Caption-free JPEGs of every 6th frame (4 per second), for covers and thumbnails (tools/publish/pack.py)."""
    from PIL import Image
    stills.mkdir(exist_ok=True)
    for f in sorted(frames.glob("f_*.png")):
        if (int(f.stem[2:]) - 1) % every == 0:
            Image.open(f).convert("RGB").save(stills / f"{f.stem}.jpg", quality=90)


def build_timeline(st: dict, ep: Path, tag: str) -> tuple[dict, Path]:
    tl = T.plan(st)              # generates (or reuses cached) ElevenLabs audio
    tl["qc"] = T.qc(tl)
    for _ in range(2):           # a chopped or misheard line gets fresh takes, not a re-stage
        bad = {(b["who"], b["line"]) for b, ln in zip([b for b in st["beats"] if b.get("who")], tl["lines"])
               if any(not v.startswith(("pronunciation unchecked", "misheard?")) for v in ln.get("voice_issues", []))
               or any("is rushed" in f and repr(ln["caption"][:30]) in f for f in tl["qc"]["fails"])}
        if not bad:
            break
        for who, text in bad:
            T.voice.line(who, text, fresh=True)
        tl = T.plan(st)
        tl["qc"] = T.qc(tl)
    p = ep / f"timeline{tag}.json"
    p.write_text(json.dumps(tl, indent=1, ensure_ascii=False))
    return tl, p


def make(script_dir: Path, res: str, samples: int, restage: int, log) -> Path:
    script = json.loads((script_dir / "final.json").read_text())
    ep = llm.ROOT / "episodes" / script_dir.name
    ep.mkdir(parents=True, exist_ok=True)
    R = {"script": str(script_dir.relative_to(llm.ROOT)), "attempts": []}

    log("staging")
    s = stage.stage(script)
    if not s["stage"]:
        R["stopped"] = "stager could not produce a valid stage: " + "; ".join(s["errors"])
        return finish(ep, script, R)
    st, R["unstageable"] = s["stage"], s["unstageable"]
    (ep / "stage.json").write_text(json.dumps(st, indent=1, ensure_ascii=False))

    log("voices + timeline")
    tl, tl_path = build_timeline(st, ep, "")
    if not tl["qc"]["passed"]:
        log("pacing QC failed, re-staging once")
        s = stage.stage(script, feedback="PACING QC FAILURES:\n- " + "\n- ".join(tl["qc"]["fails"]))
        if s["stage"]:
            st = s["stage"]
            (ep / "stage.json").write_text(json.dumps(st, indent=1, ensure_ascii=False))
            tl, tl_path = build_timeline(st, ep, "")
    R["qc"] = tl["qc"]
    if not tl["qc"]["passed"]:
        R["stopped"] = "pacing QC failed: " + "; ".join(tl["qc"]["fails"])
        return finish(ep, script, R)

    bad = camera_audit(tl_path)
    if bad:
        log(f"camera audit: {len(bad)} spoken line(s) not clearly seen, re-staging once")
        notes = "CAMERA AUDIT (these lines can't be filmed so we see the speaker's face):\n- " + "\n- ".join(
            f"{r['t0']:.1f}s {r['who']} {r['caption']!r}: {'; '.join(r['problems'])}" for r in bad) + (
            "\nKeep the speaker still, facing the others, and clear of other bodies while they talk.")
        s = stage.stage(script, feedback=notes)
        if s["stage"]:
            tl2, p2 = build_timeline(s["stage"], ep, "_cam")
            if tl2["qc"]["passed"]:
                bad2 = camera_audit(p2)
                if len(bad2) < len(bad):
                    st, tl, tl_path, bad = s["stage"], tl2, p2, bad2
                    (ep / "stage.json").write_text(json.dumps(st, indent=1, ensure_ascii=False))
    R["camera_audit"] = [f"{r['t0']:.1f}s {r['who']}: {'; '.join(r['problems'])}" for r in bad]
    log(f"camera audit: {len(bad)} problem line(s) left")

    best = None
    for attempt in range(restage + 1):
        out = ep / ("video.mp4" if attempt == 0 else f"video_r{attempt}.mp4")
        log(f"render {attempt + 1}: {tl['end']:.1f}s at {res}, {samples} samples")
        render(tl_path, out, res, samples)
        lufs = loudness(out)
        log("frame review")
        fr = frame_review.review(out, tl)
        (ep / f"frame_review{'' if attempt == 0 else f'_r{attempt}'}.json").write_text(json.dumps(fr, indent=1, ensure_ascii=False))
        a = {"video": out.name, "lufs": lufs, "score": fr["score"], "swipe": fr["swipe_second"],
             "blocking": len(fr["blocking"]), "review": fr}
        R["attempts"].append(a)
        if best is None or (a["blocking"], -a["score"]) < (best["blocking"], -best["score"]):
            best = a
        if not fr["blocking"] or attempt == restage:
            break
        log("re-staging from frame notes")
        s = stage.stage(script, feedback=frame_review.as_feedback(fr, tl))
        if not s["stage"]:
            break
        st = s["stage"]
        (ep / f"stage_r{attempt + 1}.json").write_text(json.dumps(st, indent=1, ensure_ascii=False))
        tl, tl_path = build_timeline(st, ep, f"_r{attempt + 1}")
        if not tl["qc"]["passed"]:
            break
    R["best"] = best["video"]
    log("feed benchmark (next to the niche's leading Shorts)")
    bm = benchmark.benchmark(ep / best["video"], tl if best is R["attempts"][-1] else json.loads(
        (ep / ("timeline.json" if best["video"] == "video.mp4" else best["video"].replace("video", "timeline").replace(".mp4", ".json"))).read_text()))
    R["benchmark"] = bm
    if script.get("story_card"):
        log("cold viewer (can a stranger retell it from the video alone?)")
        from . import cold_viewer
        R["cold_viewer"] = cold_viewer.run(ep / best["video"], script["story_card"])
    return finish(ep, script, R)


def finish(ep: Path, script: dict, R: dict) -> Path:
    (ep / "make.json").write_text(json.dumps(R, indent=1, ensure_ascii=False))
    L = [f"# {script['title']}", "", f"Script and its gauntlet report: `{R['script']}/report.md`", ""]
    if R.get("stopped"):
        L += [f"## STOPPED: {R['stopped']}", ""]
    if R.get("unstageable"):
        L += ["## Beats the engine can't show as written (staged as the closest version)"] + \
             [f"- #{u['i']}: {u['reason']}" for u in R["unstageable"]] + [""]
    if R.get("qc"):
        if "camera_audit" in R:
            L += [f"## Camera audit: {len(R['camera_audit'])} spoken line(s) not clearly seen"] + [f"- {x}" for x in R["camera_audit"]] + [""]
        q = R["qc"]
        L += [f"## Pacing QC: {'pass' if q['passed'] else 'FAIL'}", f"{q['shots']} shots, average {q['avg_shot_s']}s, runtime {q['runtime_s']}s"] + \
             [f"- {w}" for w in q["fails"] + q["warnings"]] + [""]
    for a in R.get("attempts", []):
        fr = a["review"]
        ok = a["lufs"] is not None and -15.5 <= a["lufs"] <= -12.5
        L += [f"## {a['video']}{' (best)' if a['video'] == R.get('best') else ''}: frame review {a['score']}/10, "
              f"swipe at {a['swipe']}, loudness {a['lufs']} LUFS{'' if ok else ' (OFF TARGET)'}",
              f"_First second: {fr['first_impression']}_"]
        L += [f"- **{i['t']}s [{i['severity']}]** {i['problem']} → {i['fix']}" for i in fr["issues"]]
        if fr.get("voided_issues"):
            L.append(f"_{len(fr['voided_issues'])} note(s) voided for pointing at no sampled frame._")
        L.append("")
    if R.get("best"):
        b = next(a for a in R["attempts"] if a["video"] == R["best"])
        bm = R.get("benchmark")
        if bm:
            L += [f"## Feed benchmark: {bm['verdict']}, polish {bm['polish_vs_feed']}/10 next to the niche's leaders"]
            L += [f"- **{x['t']}s [{x['severity']}]** {x['what']} → {x['fix']}" for x in bm["tells"]]
            L += ["", "They do, we don't: " + "; ".join(bm["they_do_we_dont"]),
                  "We do better: " + ("; ".join(bm["we_do_better"]) or "-"), ""]
        else:
            L += ["## Feed benchmark: skipped (no reference frames in data/research; run tools/corpus/research2.py)", ""]
        cv = R.get("cold_viewer")
        if cv:
            from . import cold_viewer
            L += [f"## Cold viewer: {cv['summary']} ({'PASS' if cv['passed'] else 'FAIL'})"] + \
                 [f"- {line}" for line in cold_viewer.as_feedback(cv).splitlines()[1:]] + [""]
        ready = b["blocking"] == 0 and b["score"] >= 7 and (not bm or (bm["verdict"] == "ship" and not bm["blocking"])) \
            and (cv is None or cv["passed"])
        L += [f"## Verdict: {'READY FOR HUMAN SPOT-CHECK' if ready else 'NEEDS WORK'}",
              "A person still watches it once with sound before upload (lip-sync, audio and motion between sampled frames are not machine-reviewed)."]
    (ep / "report.md").write_text("\n".join(L))
    return ep


def main():
    ensure_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("premise", nargs="?")
    ap.add_argument("--from", dest="src", help="use an existing scripts/<slug> instead of writing one")
    ap.add_argument("--allow-unshipped", action="store_true", help="render even if the script gauntlet said not good enough")
    ap.add_argument("--variants", type=int, default=3)
    ap.add_argument("--rounds", type=int, default=2)
    ap.add_argument("--polish", type=int, default=3)
    ap.add_argument("--res", default="1080x1920", help="final upload size; use 540x960 for quick drafts")
    ap.add_argument("--samples", type=int, default=48, help="Cycles samples; 48 + OptiX denoise is clean on an RTX card")
    ap.add_argument("--restage", type=int, default=1)
    ap.add_argument("--mode", default="comedy", choices=["comedy", "story"], help="story = narrated story Shorts")
    ap.add_argument("--part-of", help="story series: scripts/<slug> of the previous part")
    a = ap.parse_args()
    log = lambda m: print(f"[make] {m}", flush=True)  # noqa: E731
    if a.src:
        sd = Path(a.src).resolve()
    else:
        if not a.premise:
            ap.error("give a premise or --from")
        log("script gauntlet")
        sd = run.gauntlet(a.premise, "cubopolis", a.variants, a.rounds, a.polish, a.mode, a.part_of)
    shipped = "SHIP CANDIDATE" in (sd / "report.md").read_text()
    if not shipped and a.allow_unshipped:
        log("WARNING: rendering a script the gauntlet said is NOT good enough (--allow-unshipped). "
            "Two of the first three renders did this, and both were unwatchable.")
    if not shipped and not a.allow_unshipped:
        log(f"script not good enough yet, not rendering. See {sd / 'report.md'}")
        return
    print(make(sd, a.res, a.samples, a.restage, log) / "report.md")


if __name__ == "__main__":
    main()
