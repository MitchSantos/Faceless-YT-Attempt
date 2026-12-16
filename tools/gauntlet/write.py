"""Script writer: an isolated call that returns schema-valid JSON."""
from __future__ import annotations

import json

from . import llm

SCHEMA = json.loads((llm.ROOT / "schemas/script.schema.json").read_text())


def write(premise: str, game: str = "minecraft", feedback: str | None = None,
          previous: str | None = None, model: str = "opus", angle: str | None = None) -> dict:
    bible = (llm.ROOT / "docs/STYLE_BIBLE.md").read_text()
    user = llm.fence("style-bible", bible) + f"\n\nGAME: {game}\nPREMISE / TOPIC: {premise}\n"
    if angle:
        user += f"ANGLE FOR THIS DRAFT: {angle}\n"
    if previous and feedback:
        user += "\n" + llm.fence("previous-draft", previous) + "\n" + llm.fence("critique", feedback)
        user += "\nWrite the improved script."
    else:
        user += "\nWrite the script."
    return llm.call(llm.prompt("writer.md"), user, SCHEMA, model=model)
