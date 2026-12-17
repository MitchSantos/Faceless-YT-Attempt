"""Small helpers that keep the pipeline identical on Linux, macOS and Windows."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "assets/fonts"
FONT = FONTS / "Inter-Black.otf"          # bundled (SIL OFL 1.1), so captions look the same on every machine


def ensure_utf8():
    """Windows Python reads and writes files as cp1252 by default, which mangles every accent in pt-BR.
    Re-run the current command in UTF-8 mode (python -X utf8) when it isn't on already; children inherit it."""
    if sys.flags.utf8_mode or os.environ.get("PYTHONUTF8") == "1":
        return
    os.environ["PYTHONUTF8"] = "1"
    if os.name == "nt":
        args = [sys.executable, "-X", "utf8"] + (["-m", _module()] if _module() else [sys.argv[0]]) + sys.argv[1:]
        sys.exit(subprocess.call(args))


def _module() -> str | None:
    main = sys.modules.get("__main__")
    spec = getattr(main, "__spec__", None)
    return spec.name if spec else None


def ff(path) -> str:
    """A file path written inside an ffmpeg filter graph (drawtext fontfile=, subtitles=): forward slashes,
    the drive colon escaped, single-quoted. 'C:\\x\\y.ass' -> 'C\\:/x/y.ass'."""
    p = Path(path).resolve().as_posix().replace(":", "\\:").replace("'", "\\'")
    return f"'{p}'"
