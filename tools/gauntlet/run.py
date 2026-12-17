"""Write -> gate -> review -> revise, for several variants, then a blind tournament.

  python -m tools.gauntlet.run "Pip tries to tame a creeper as a pet" --variants 3 --rounds 2

Output: scripts/<slug>/ with report.md (read this), shotlist.md (what to record), final.json and history.json.
Nothing here can mark a script as good except: gates pass AND editor ships with evidence
AND the kid panel doesn't swipe early AND the parent doesn't block it.
"""
from __future__ import annotations

import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tools.portable import ensure_utf8

from . import gates, llm, pairwise, review, write

ANGLES_CUBO = [
    "Pip's confident plan escalates in three steps; Moss's tiny reaction (or silence) is the final punch.",
    "Bop does exactly what Pip says, literally, and it backfires: the payoff is set up in the first line.",
    "A status reversal: the one in charge (Pip or Bento) ends up the butt of the joke; Lumi is quietly right all along.",
]
ANGLES_STORY = [
    "A strange rule of the town (everyone gets one power, one wish, one rule) and the one kid it goes wrong for; twist ending set up in the first 10 seconds.",
    "A kid discovers a secret ability or object; each use makes things bigger, and the cost shows up at the end. End on a cliffhanger question.",
    "Someone everybody ignores (Lumi, Moss or Bop) turns out to be the key; the twist reframes the first line.",
]
ANGLES = [
    "The confident character's plan escalates in three steps; the deadpan friend's tiny reaction is the final punch.",
    "A game mechanic (mob AI, redstone, villager trading, physics) takes the plan literally and backfires.",
    "A status reversal: the character who is in charge ends up the butt of the joke, set up from the first line.",
]


def develop(premise: str, game: str, angle: str, rounds: int, mode: str = "comedy", parts: list | None = None) -> dict:
    history = []
    script = write.write(premise, game, angle=angle, mode=mode, earlier_parts=parts)
    for r in range(rounds + 1):
        g = gates.run(script)
        text = gates.render(script)
        rv = review.full(text, lang=script.get("lang", "en"), mode=mode) if g["passed"] or r == rounds else None
        if rv is None:  # failed gates: cheap revision without spending on reviewers
            fb = "HARD GATE FAILURES:\n- " + "\n- ".join(g["fails"])
            history.append({"round": r, "script": script, "gates": g, "review": None, "decision": {"ship": False, "reasons": g["fails"]}})
            script = write.write(premise, game, fb, json.dumps(script), angle=angle, mode=mode, earlier_parts=parts)
            continue
        d = review.decide(rv, g)
        history.append({"round": r, "script": script, "gates": g, "review": rv, "decision": d})
        if d["ship"] or r == rounds or rv["editor"]["verdict"] == "kill":
            break
        script = write.write(premise, game, review.feedback_for_writer(rv, g), json.dumps(script), angle=angle, mode=mode, earlier_parts=parts)
    return {"angle": angle, "history": history, "final": history[-1]}


def polish(w: dict, premise: str, game: str, n: int, mode: str = "comedy", parts: list | None = None) -> dict:
    """Keep revising the winner until it ships or runs out of rounds; never keep a regression."""
    for _ in range(n):
        f = w["final"]
        if f["decision"]["ship"] or not f["review"] or f["review"]["editor"]["verdict"] == "kill":
            break
        nxt = write.write(premise, game, review.feedback_for_writer(f["review"], f["gates"]),
                          json.dumps(f["script"]), angle=w["angle"], mode=mode, earlier_parts=parts)
        g = gates.run(nxt)
        rv = review.full(gates.render(nxt), lang=nxt.get("lang", "en"), mode=mode) if g["passed"] else None
        d = review.decide(rv, g) if rv else {"ship": False, "reasons": g["fails"]}
        entry = {"round": len(w["history"]), "polish": True, "script": nxt, "gates": g, "review": rv, "decision": d}
        w["history"].append(entry)
        if rv and (d["ship"] or rv["editor"]["score"] >= f["review"]["editor"]["score"]):
            w["final"] = entry
    return w


def save(premise: str, variants: list[dict], tour: dict | None, winner: int, out: Path | None = None) -> Path:
    if out is None:
        slug = re.sub(r"[^a-z0-9]+", "-", variants[winner]["final"]["script"]["title"].lower()).strip("-")[:50]
        out = llm.ROOT / "scripts" / slug
    out.mkdir(parents=True, exist_ok=True)
    (out / "final.json").write_text(json.dumps(variants[winner]["final"]["script"], indent=2))
    (out / "history.json").write_text(json.dumps({"premise": premise, "winner": winner, "variants": variants,
                                                  "tournament": tour}, indent=2))
    (out / "report.md").write_text(report(premise, variants, tour, winner))
    (out / "shotlist.md").write_text(shotlist(variants[winner]["final"]["script"]))
    return out


def resume(folder: Path, premise: str, game: str, n: int, mode: str = "comedy", parts: list | None = None) -> Path:
    """Polish an existing run in place."""
    h = json.loads((folder / "history.json").read_text())
    final = json.loads((folder / "final.json").read_text())
    winner = h.get("winner")
    if winner is None:
        winner = next(i for i, v in enumerate(h["variants"]) if v["final"]["script"] == final)
    polish(h["variants"][winner], premise, game, n, mode, parts)
    return save(premise, h["variants"], h["tournament"], winner, folder)


def shotlist(script: dict) -> str:
    out = [f"# Shot list: {script['title']}", "", "Record each shot in order. Times are estimates from the script.", ""]
    for i, (s, e, b) in enumerate(gates.timeline(script), 1):
        txt = re.search(r"\b(sign|name ?tag|chat|message|text|book|title)\b", b["action"], re.I)
        out.append(f"{i}. **{s:.1f}–{e:.1f}s** {b['action']}" + (f"  _(sfx: {b['sfx']})_" if b.get("sfx") else "")
                   + ("\n   - ⚠ in-game text: also record a take with the game language set to Português (Brasil)" if txt else ""))
    return "\n".join(out)


def report(premise: str, variants: list[dict], tour: dict | None, winner: int) -> str:
    w = variants[winner]["final"]
    ship = w["decision"]["ship"]
    L = [f"# {w['script']['title']}", "", f"Premise: {premise}", "",
         f"## Verdict: {'SHIP CANDIDATE' if ship else 'NOT GOOD ENOUGH YET'}", ""]
    if not ship:
        L += ["Blocking reasons:"] + [f"- {x}" for x in w["decision"]["reasons"]] + [""]
    L += ["```", gates.render(w["script"]), "```", "", f"Runtime estimate: {w['gates']['runtime_s']}s",
          "Gate warnings: " + ("; ".join(w["gates"]["warnings"]) or "none"), ""]
    rv = w["review"]
    if rv:
        ed = rv["editor"]
        L += [f"## Editor: {ed['verdict']} {ed['score']}/10", f"Swipe at: {ed['swipe_second']}s, {ed['swipe_reason']}"]
        L += [f'- "{i["quote"]}": {i["problem"]} → {i["fix"]}' for i in ed["issues"]]
        if ed["voided_issues"]:
            L.append(f"_{len(ed['voided_issues'])} critique(s) voided for misquoting or being generic._")
        L += ["", "## Panel"] + [f"- **{n}**: swipe={p['swipe_second']}, laughs={p['laughs']}, "
                                   f"rewatch={p['rewatch']}, block={p['block_flags']}. _{p['reaction']}_"
                                   for n, p in rv["panel"].items()]
    L += ["", "## Variants"]
    for i, v in enumerate(variants):
        f = v["final"]
        sc = f["review"]["editor"]["score"] if f["review"] else "-"
        L.append(f"- V{i + 1}{' (winner)' if i == winner else ''}: {f['script']['title']} | rounds={len(v['history'])} | "
                 f"editor={sc} | ship={f['decision']['ship']} | angle: {v['angle']}")
    if tour:
        L += ["", f"Blind tournament points: {tour['points']} (judge inconsistency rate {tour['inconsistent_rate']}; "
                  "high values mean the judges couldn't tell them apart)"]
    L += ["", "> Uncalibrated: until tools/gauntlet/calibrate.py shows the reviewers can rank real hits above real flops, "
              "treat these scores as opinions, not predictions."]
    return "\n".join(L)


def gauntlet(premise: str, game: str = "cubopolis", n_variants: int = 3, rounds: int = 2, polish_n: int = 3,
             mode: str = "comedy", part_of: str | None = None) -> Path:
    """Full script gauntlet. Returns the scripts/<slug> folder (final.json, report.md, history.json)."""
    class A:  # keep the original body readable
        pass
    a = A()
    a.premise, a.game, a.variants, a.rounds, a.polish = premise, game, n_variants, rounds, polish_n
    with ThreadPoolExecutor(a.variants) as ex:
        angles = (ANGLES_STORY if mode == "story" else ANGLES_CUBO) if a.game == "cubopolis" else ANGLES
        parts = earlier_parts(part_of)
        variants = list(ex.map(lambda ang: develop(a.premise, a.game, ang, a.rounds, mode, parts), angles[:a.variants]))

    tour = None
    if len(variants) > 1:
        tour = pairwise.tournament({f"V{i + 1}": gates.render(v["final"]["script"]) for i, v in enumerate(variants)})
        ranked = [int(n[1:]) - 1 for n in tour["ranking"]]
        shippers = [i for i in ranked if variants[i]["final"]["decision"]["ship"]]
        winner = shippers[0] if shippers else ranked[0]
    else:
        winner = 0

    polish(variants[winner], a.premise, a.game, a.polish, mode, parts)
    if part_of:   # link the series so the next part can read the whole story so far
        variants[winner]["final"]["script"]["previous_part"] = str(Path(part_of).resolve())
    return save(a.premise, variants, tour, winner)


def earlier_parts(part_of: str | None) -> list | None:
    """Story series: the final scripts of every earlier part, oldest first (following each folder's 'previous' link)."""
    if not part_of:
        return None
    chain, folder = [], Path(part_of)
    while folder and (folder / "final.json").exists():
        sc = json.loads((folder / "final.json").read_text())
        chain.insert(0, sc)
        prev = sc.get("previous_part")
        folder = Path(prev) if prev else None
    for i, sc in enumerate(chain):   # the writer needs the story, not our bookkeeping
        sc.pop("previous_part", None)
        sc.setdefault("part", i + 1)
    return chain


def main():
    ensure_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("premise")
    ap.add_argument("--game", default="cubopolis", choices=["cubopolis", "minecraft", "roblox"])
    ap.add_argument("--variants", type=int, default=3)
    ap.add_argument("--rounds", type=int, default=2, help="max revisions per variant")
    ap.add_argument("--polish", type=int, default=3, help="extra revision rounds for the tournament winner")
    ap.add_argument("--resume", help="polish an existing scripts/<slug> folder instead of starting fresh")
    ap.add_argument("--mode", default="comedy", choices=["comedy", "story"], help="story = narrated story Shorts")
    ap.add_argument("--part-of", help="story series: scripts/<slug> of the previous part; this run writes the next part")
    a = ap.parse_args()
    if a.resume:
        print(resume(Path(a.resume), a.premise, a.game, a.polish, a.mode, earlier_parts(a.part_of)) / "report.md")
        return

    print(gauntlet(a.premise, a.game, a.variants, a.rounds, a.polish, a.mode, a.part_of) / "report.md")


if __name__ == "__main__":
    main()
