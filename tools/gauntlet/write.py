"""Script writer: an isolated call that returns schema-valid JSON."""
from __future__ import annotations

import json

from . import llm

SCHEMA = json.loads((llm.ROOT / "schemas/script.schema.json").read_text())


def write(premise: str, game: str = "minecraft", feedback: str | None = None,
          previous: str | None = None, model: str = "opus", angle: str | None = None,
          mode: str = "comedy", earlier_parts: list[dict] | None = None) -> dict:
    cubo = game == "cubopolis"
    bible = (llm.ROOT / ("docs/SERIES_BIBLE.md" if cubo else "docs/STYLE_BIBLE.md")).read_text()
    if cubo:
        bible += "\n\nCONTINUITY (canon so far):\n" + (llm.ROOT / "series/continuity.json").read_text()
    user = llm.fence("series-bible" if cubo else "style-bible", bible) + f"\n\nGAME: {game}\nPREMISE / TOPIC: {premise}\n"
    if angle:
        user += f"ANGLE FOR THIS DRAFT: {angle}\n"
    story = cubo and mode == "story"
    if story and earlier_parts:
        user += "\n" + llm.fence("earlier-parts-of-this-series", json.dumps(earlier_parts, ensure_ascii=False)) + \
            f"\nThis is PART {len(earlier_parts) + 1} of the series \"{earlier_parts[-1].get('series') or earlier_parts[-1]['title']}\".\n"
    if previous and feedback:
        user += "\n" + llm.fence("previous-draft", previous) + "\n" + llm.fence("critique", feedback)
        user += "\nWrite the improved script."
    else:
        user += "\nWrite the script."
    system = llm.prompt(("writer_cubopolis_story.md" if story else "writer_cubopolis.md") if cubo else "writer.md")
    if cubo:
        import sys
        sys.path.insert(0, str(llm.ROOT / "tools/animation"))
        import setlist
        system = system.replace("{SETS}", setlist.menu())
    out = llm.call(system, user, SCHEMA, model=model)
    if cubo:
        out["lang"] = "pt-BR"   # written natively in Brazilian Portuguese
        out.setdefault("set", "square")
        out["mode"] = "story" if story else "comedy"
        if story and earlier_parts:
            out["part"] = len(earlier_parts) + 1
            out["series"] = earlier_parts[-1].get("series") or earlier_parts[-1]["title"]
    return out
