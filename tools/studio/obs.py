"""Start/stop an OBS recording over obs-websocket (OBS 28+ has it built in: Tools > WebSocket Server Settings).

Env: OBS_HOST (default 127.0.0.1), OBS_PORT (4455), OBS_PASSWORD (the one OBS shows; keep it out of the repo).
Needs `pip install obsws-python`.
"""
from __future__ import annotations

import os
import time
from pathlib import Path


def _client():
    import obsws_python as obs
    return obs.ReqClient(host=os.environ.get("OBS_HOST", "127.0.0.1"), port=int(os.environ.get("OBS_PORT", "4455")),
                         password=os.environ.get("OBS_PASSWORD", ""), timeout=10)


class Recorder:
    def __init__(self):
        self.c = _client()

    def start(self) -> None:
        if self.c.get_record_status().output_active:
            self.c.stop_record()
            time.sleep(1)
        self.c.start_record()
        for _ in range(50):
            if self.c.get_record_status().output_active:
                return
            time.sleep(0.1)
        raise RuntimeError("OBS did not start recording")

    def stop(self) -> Path:
        res = self.c.stop_record()
        path = Path(getattr(res, "output_path", "") or "")
        # OBS finishes writing the file a moment after it reports the path
        last = -1
        for _ in range(100):
            if path.is_file() and path.stat().st_size == last:
                break
            last = path.stat().st_size if path.is_file() else -1
            time.sleep(0.3)
        if not path.is_file():
            raise RuntimeError(f"OBS reported no recording file ({path})")
        return path
