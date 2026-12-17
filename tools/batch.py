"""Overnight batch: work through series/backlog.txt, write + review every premise, render the ones that pass.

  python -m tools.batch                      # everything pending: scripts, then renders of shipped scripts
  python -m tools.batch --scripts-only       # only run the script gauntlet (fast, no GPU)
  python -m tools.batch --max 3 --hours 8    # stop after 3 premises or 8 hours, whichever first

Resumable: progress lives in series/backlog_state.json, so a crash, a reboot or Ctrl+C loses at most the item in
progress. Script folders a gauntlet already produced for a premise (scripts/*/history.json) are reused, never paid twice.
Nothing is uploaded: every rendered episode gets a publish pack and waits for a human to watch and approve it
(tools.publish.approve, then tools.publish.upload, which only ever uploads as private).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import traceback
from datetime import datetime
from pathlib import Path

from tools.portable import ensure_utf8

ROOT = Path(__file__).resolve().parents[1]
BACKLOG = ROOT / "series/backlog.txt"
STATE = ROOT / "series/backlog_state.json"
REPORT = ROOT / "series/backlog_report.md"


def items() -> list[dict]:
    out = []
    for raw in BACKLOG.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        mode, _, premise = line.partition("|")
        if not premise:
            mode, premise = "comedy", mode
        premise = premise.strip()
        out.append({"id": hashlib.sha1(premise.encode()).hexdigest()[:10], "mode": mode.strip() or "comedy", "premise": premise})
    return out


def load_state() -> dict:
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}


def save_state(st: dict):
    STATE.write_text(json.dumps(st, indent=1, ensure_ascii=False), encoding="utf-8")


def existing_script(premise: str) -> Path | None:
    """A scripts/<slug> folder an earlier gauntlet produced for exactly this premise (newest wins)."""
    hits = []
    for h in (ROOT / "scripts").glob("*/history.json"):
        try:
            if json.loads(h.read_text(encoding="utf-8")).get("premise", "").strip() == premise:
                hits.append(h.parent)
        except (json.JSONDecodeError, OSError):
            continue
    return max(hits, key=lambda p: p.stat().st_mtime) if hits else None


def shipped(script_dir: Path) -> bool:
    return "SHIP CANDIDATE" in (script_dir / "report.md").read_text(encoding="utf-8")


def report(st: dict, todo: list[dict]):
    L = [f"# Backlog report ({datetime.now():%Y-%m-%d %H:%M})", "",
         "| # | mode | premise | status | script | episode | note |", "|---|---|---|---|---|---|---|"]
    for k, it in enumerate(todo, 1):
        s = st.get(it["id"], {})
        L.append(f"| {k} | {it['mode']} | {it['premise'][:70]} | {s.get('status', 'pending')} | "
                 f"{Path(s['script']).name if s.get('script') else ''} | {Path(s['episode']).name if s.get('episode') else ''} | "
                 f"{(s.get('note') or '')[:80]} |")
    L += ["", "Statuses: scripted-not-shipped = the gauntlet said not good enough (see the script's report.md); "
          "rendered = an episode is waiting for you in episodes/ (watch it before uploading anything). "
          "Its episodes/<slug>/publish/publish.md has the title, description and cover; then run tools.publish.approve "
          "and tools.publish.upload (uploads are always private)."]
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    ensure_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("--scripts-only", action="store_true", help="only run the script gauntlet")
    ap.add_argument("--render-unshipped", action="store_true",
                    help="also render scripts the gauntlet rejected (internal drafts, clearly marked)")
    ap.add_argument("--max", type=int, default=0, help="stop after this many premises (0 = all)")
    ap.add_argument("--hours", type=float, default=0, help="time budget; no new item starts after it (0 = none)")
    ap.add_argument("--res", default="1080x1920")
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--restage", type=int, default=1)
    ap.add_argument("--retry-failed", action="store_true")
    ap.add_argument("--no-pack", action="store_true", help="skip the publish pack (title, description, cover) after a render")
    a = ap.parse_args()

    from tools.gauntlet import make, run   # imported late: ensure_utf8 must run first on Windows
    log = lambda m: print(f"[batch {datetime.now():%H:%M}] {m}", flush=True)  # noqa: E731
    todo, st = items(), load_state()
    t0, done = time.time(), 0
    for it in todo:
        s = st.setdefault(it["id"], {"premise": it["premise"], "mode": it["mode"], "status": "pending"})
        if s["status"] in ("rendered", "scripted-not-shipped") and not (a.render_unshipped and s["status"] == "scripted-not-shipped"):
            continue
        if s["status"] == "failed" and not a.retry_failed:
            continue
        if s["status"] == "scripted" and a.scripts_only:
            continue
        if (a.max and done >= a.max) or (a.hours and time.time() - t0 > a.hours * 3600):
            log("budget reached, stopping")
            break
        done += 1
        log(f"{it['mode']}: {it['premise'][:80]}")
        try:
            sd = Path(s["script"]) if s.get("script") else existing_script(it["premise"])
            if sd is None:
                log("  script gauntlet")
                sd = run.gauntlet(it["premise"], "cubopolis", mode=it["mode"])
            s["script"] = str(sd)
            ok = shipped(sd)
            s["status"], s["note"] = ("scripted", "") if ok else ("scripted-not-shipped", "see report.md")
            save_state(st)
            if a.scripts_only or (not ok and not a.render_unshipped):
                continue
            log(f"  render ({'ship candidate' if ok else 'INTERNAL DRAFT, not shipped'})")
            ep = make.make(sd, a.res, a.samples, a.restage, log)
            s["episode"], s["status"] = str(ep), "rendered"
            s["note"] = "" if ok else "draft of an unshipped script"
            if ok and not a.no_pack:
                from tools.publish import pack
                log("  publish pack")
                pub = pack.pack(Path(ep), log=log)
                s["publish"] = str(pub / "publish.md")
                s["note"] = "pack ready for your approval" if json.loads((pub / "metadata.json").read_text(
                    encoding="utf-8"))["pack_ready"] else "pack needs a look (see publish.md)"
        except KeyboardInterrupt:
            log("interrupted: progress saved")
            save_state(st)
            report(st, todo)
            raise
        except Exception as e:   # one bad premise must not stop the night
            s["status"], s["note"] = "failed", f"{type(e).__name__}: {e}"[:300]
            log("  FAILED: " + s["note"])
            traceback.print_exc()
        save_state(st)
        report(st, todo)
    report(st, todo)
    log(f"done. Report: {REPORT}")


if __name__ == "__main__":
    main()
