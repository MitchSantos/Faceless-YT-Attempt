"""Human approval gate. Upload refuses any episode a person has not approved here.

  python -m tools.publish.approve episodes/<slug>

The approval is tied to the exact video file and metadata (sha256). Re-rendering or re-packing voids it.
"""
from __future__ import annotations

import argparse
import getpass
import hashlib
import json
from datetime import datetime
from pathlib import Path

from tools.portable import ensure_utf8

ROOT = Path(__file__).resolve().parents[2]


def digest(ep: Path) -> dict:
    meta_p = ep / "publish/metadata.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8"))
    h = hashlib.sha256()
    with open(ROOT / meta["video"], "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return {"video_sha256": h.hexdigest(), "metadata_sha256": hashlib.sha256(meta_p.read_bytes()).hexdigest()}


def check(ep: Path) -> tuple[bool, str]:
    ap = ep / "publish/approved.json"
    if not (ep / "publish/metadata.json").exists():
        return False, "no publish pack yet: run python -m tools.publish.pack " + str(ep)
    if not ap.exists():
        return False, "not approved: run python -m tools.publish.approve " + str(ep)
    a = json.loads(ap.read_text(encoding="utf-8"))
    d = digest(ep)
    if a["video_sha256"] != d["video_sha256"]:
        return False, "the video changed after approval: watch it again and re-approve"
    if a["metadata_sha256"] != d["metadata_sha256"]:
        return False, "title/description changed after approval: re-approve"
    return True, f"approved by {a['by']} at {a['at']}"


def main():
    ensure_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    a = ap.parse_args()
    ep = Path(a.episode).resolve()
    meta = json.loads((ep / "publish/metadata.json").read_text(encoding="utf-8"))
    print((ep / "publish/publish.md").read_text(encoding="utf-8"))
    print("Video:", ROOT / meta["video"])
    if not (meta["pack_ready"] and meta["script_shipped"] and meta["episode_ready"]):
        print("\n!! The pipeline did NOT mark this ready (see the table above). Approving overrides it.")
    print("\nApprove only if you watched the whole video, with sound, and would show it to a 10-year-old you know.")
    if input('Type "assisti e aprovo" to approve: ').strip().lower() != "assisti e aprovo":
        raise SystemExit("not approved")
    who = input(f"Your name [{getpass.getuser()}]: ").strip() or getpass.getuser()
    rec = {"by": who, "at": datetime.now().isoformat(timespec="seconds"), **digest(ep),
           "overrode_pipeline": not (meta["pack_ready"] and meta["script_shipped"] and meta["episode_ready"])}
    (ep / "publish/approved.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print("Approved. Next: python -m tools.publish.upload", ep)


if __name__ == "__main__":
    main()
