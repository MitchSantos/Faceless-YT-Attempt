"""Spend control. Every paid call is estimated, checked against the caps in series/kling.json, then logged.
The caps are enforced here, in code, not left to a prompt."""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEDGER = ROOT / "episodes_kling" / "ledger.jsonl"


class BudgetError(RuntimeError):
    pass


def _rows() -> list[dict]:
    return [json.loads(l) for l in LEDGER.read_text().splitlines() if l.strip()] if LEDGER.exists() else []


def spent(slug: str | None = None, day: str | None = None) -> float:
    return round(sum(r["usd"] for r in _rows()
                     if (slug is None or r["slug"] == slug) and (day is None or r["at"][:10] == day)), 4)


def estimate(cfg: dict, kind: str, seconds: float = 0, n: int = 1) -> float:
    """kind: '480p' | '1080p' (per second of video) or 'image' (per image)."""
    price = cfg["providers"][cfg["provider"]]["price"][kind]
    return round(price * (n if kind == "image" else seconds * n), 4)


def check(cfg: dict, slug: str, usd: float) -> None:
    b = cfg["budget"]
    today = dt.date.today().isoformat()
    ep, day = spent(slug), spent(day=today)
    if ep + usd > b["max_per_episode_usd"] + 1e-9:
        raise BudgetError(f"episode cap: spent ${ep:.2f} + next ${usd:.2f} > ${b['max_per_episode_usd']:.2f}")
    if day + usd > b["max_per_day_usd"] + 1e-9:
        raise BudgetError(f"daily cap: spent ${day:.2f} today + next ${usd:.2f} > ${b['max_per_day_usd']:.2f}")


def log(cfg: dict, slug: str, step: str, kind: str, usd: float, **extra) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    row = {"at": dt.datetime.now().isoformat(timespec="seconds"), "slug": slug, "provider": cfg["provider"],
           "step": step, "kind": kind, "usd": usd, **extra}
    with LEDGER.open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
