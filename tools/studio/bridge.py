"""Local HTTP bridge between Python and the Cubópolis Studio plugin (tools/studio/plugin/CubopolisBridge.server.lua).

The plugin can't be called into, so it long-polls us: GET /poll waits up to POLL_HOLD seconds for a command
({"id","op","args"}) and returns an empty body if there is none; the plugin runs it and POSTs {"id","ok","result",
"error"} to /result. Listens on 127.0.0.1 only.

    with Bridge() as b:
        b.call("ping")
"""
from __future__ import annotations

import itertools
import json
import queue
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 44800
POLL_HOLD = 15.0


class StudioError(RuntimeError):
    pass


class Bridge:
    def __init__(self, port: int = PORT):
        self.port = port
        self.cmds: queue.Queue = queue.Queue()
        self.waiting: dict[int, dict] = {}
        self.cv = threading.Condition()
        self.ids = itertools.count(1)
        self.last_poll = 0.0
        self.httpd: ThreadingHTTPServer | None = None

    # --- server -------------------------------------------------------------------------------------------
    def _handler(self):
        bridge = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, code: int, body: bytes = b""):
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path != "/poll":
                    return self._send(404)
                import time
                bridge.last_poll = time.time()
                try:
                    cmd = bridge.cmds.get(timeout=POLL_HOLD)
                except queue.Empty:
                    return self._send(200)
                self._send(200, json.dumps(cmd).encode())

            def do_POST(self):
                if self.path != "/result":
                    return self._send(404)
                n = int(self.headers.get("Content-Length") or 0)
                msg = json.loads(self.rfile.read(n) or b"{}")
                with bridge.cv:
                    bridge.waiting[msg.get("id")] = msg
                    bridge.cv.notify_all()
                self._send(200, b"{}")

        return H

    def start(self):
        self.httpd = ThreadingHTTPServer(("127.0.0.1", self.port), self._handler())
        self.httpd.daemon_threads = True
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        return self

    def stop(self):
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
            self.httpd = None

    def __enter__(self):
        return self.start()

    def __exit__(self, *a):
        self.stop()

    # --- client -------------------------------------------------------------------------------------------
    def connected(self, within: float = POLL_HOLD + 5) -> bool:
        import time
        return time.time() - self.last_poll < within

    def wait_for_plugin(self, timeout: float = 60) -> None:
        import time
        end = time.time() + timeout
        while not self.last_poll and time.time() < end:
            time.sleep(0.2)
        if not self.last_poll:
            raise StudioError("Studio plugin never polled: is Studio open with a place, and the plugin installed and allowed HTTP?")

    def call(self, op: str, args: dict | None = None, timeout: float = 120):
        i = next(self.ids)
        self.cmds.put({"id": i, "op": op, "args": args or {}})
        with self.cv:
            if not self.cv.wait_for(lambda: i in self.waiting, timeout=timeout):
                raise StudioError(f"no answer from Studio to {op!r} in {timeout:.0f} s")
            msg = self.waiting.pop(i)
        if not msg.get("ok"):
            raise StudioError(f"{op}: {msg.get('error')}")
        return msg.get("result")
