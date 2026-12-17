"""Script writer: an isolated call that returns schema-valid JSON."""
from __future__ import annotations

import json

from . import llm

SCHEMA = json.loads((llm.ROOT / "schemas/script.schema.json").read_text())


def write(premise: str, game: str = "minecraft", feedback: str | None = None,
          previous: str | None = None, model: str = "opus", angle: str | None = None) -> dict:
    cubo = game == "cubopolis"
    bible = (llm.ROOT / ("docs/SERIES_BIBLE.md" if cubo else "docs/STYLE_BIBLE.md")).read_text()
    if cubo:
        bible += "\n\nCONTINUITY (canon so far):\n" + (llm.ROOT / "series/continuity.json").read_text()
    user = llm.fence("series-bible" if cubo else "style-bible", bible) + f"\n\nGAME: {game}\nPREMISE / TOPIC: {premise}\n"
    if angle:
        user += f"ANGLE FOR THIS DRAFT: {angle}\n"
    if previous and feedback:
        user += "\n" + llm.fence("previous-draft", previous) + "\n" + llm.fence("critique", feedback)
        user += "\nWrite the improved script."
    else:
        user += "\nWrite the script."
    system = llm.prompt("writer_cubopolis.md" if cubo else "writer.md")
    if cubo:
        import sys
        sys.path.insert(0, str(llm.ROOT / "tools/animation"))
        import setlist
        system = system.replace("{SETS}", setlist.menu())
    out = llm.call(system, user, SCHEMA, model=model)
    if cubo:
        out["lang"] = "pt-BR"   # written natively in Brazilian Portuguese
        out.setdefault("set", "square")
    return out
