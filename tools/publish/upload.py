"""Upload one approved episode to YouTube as PRIVATE. A person makes it public (or schedules it) in YouTube Studio.

  python -m tools.publish.upload episodes/<slug> --dry-run    # show exactly what would be sent
  python -m tools.publish.upload episodes/<slug>

One-time setup (docs/PUBLISHING.md): a Google Cloud project with the YouTube Data API v3 and an OAuth
"Desktop app" client saved as secrets/client_secret.json. The first run opens a browser to log in; the token is
kept in secrets/youtube_token.json (gitignored). Each upload costs 1600 of the default 10,000 daily quota units.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

from tools.portable import ensure_utf8
from tools.publish.approve import check

ROOT = Path(__file__).resolve().parents[2]
SECRETS = ROOT / "secrets"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"]


def client():
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        raise SystemExit("missing packages: .venv\\Scripts\\pip install google-api-python-client google-auth-oauthlib")
    tok = SECRETS / "youtube_token.json"
    creds = Credentials.from_authorized_user_file(str(tok), SCOPES) if tok.exists() else None
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    if not creds or not creds.valid:
        cs = SECRETS / "client_secret.json"
        if not cs.exists():
            raise SystemExit(f"put the OAuth desktop client at {cs} (see docs/PUBLISHING.md)")
        creds = InstalledAppFlow.from_client_secrets_file(str(cs), SCOPES).run_local_server(port=0)
        SECRETS.mkdir(exist_ok=True)
        tok.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


def main():
    ensure_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--again", action="store_true", help="upload even though this episode was uploaded before")
    a = ap.parse_args()
    ep = Path(a.episode).resolve()
    pub = ep / "publish"
    meta = json.loads((pub / "metadata.json").read_text(encoding="utf-8"))
    body = {"snippet": meta["snippet"], "status": {**meta["status"], "privacyStatus": "private"}}   # never public from here
    if meta.get("localizations"):
        body["localizations"] = meta["localizations"]
    if a.dry_run:
        print(json.dumps(body, indent=1, ensure_ascii=False))
        print("video:", ROOT / meta["video"], "| playlist:", meta["playlist"] or "-")
        print("approval:", check(ep)[1])
        return
    ok, why = check(ep)
    if not ok:
        raise SystemExit(why)
    done = pub / "uploaded.json"
    if done.exists() and not a.again:
        raise SystemExit(f"already uploaded: {json.loads(done.read_text(encoding='utf-8'))['url']} (use --again to upload a copy)")

    from googleapiclient.http import MediaFileUpload
    yt = client()
    req = yt.videos().insert(part=",".join(k for k in ("snippet", "status", "localizations") if k in body), body=body,
                             media_body=MediaFileUpload(str(ROOT / meta["video"]), chunksize=8 << 20, resumable=True))
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"  {int(status.progress() * 100)}%", flush=True)
    vid = resp["id"]
    print("uploaded:", vid)
    if not meta["is_short"]:   # custom thumbnails only show on long-form; needs a verified channel
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(ROOT / meta["thumbnail"]))).execute()
        except Exception as e:  # noqa: BLE001
            print("thumbnail not set (verify the channel by phone to allow custom thumbnails):", e)
    if meta["playlist"]:
        yt.playlistItems().insert(part="snippet", body={"snippet": {
            "playlistId": meta["playlist"], "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
    rec = {"id": vid, "url": f"https://youtu.be/{vid}", "studio": f"https://studio.youtube.com/video/{vid}/edit",
           "at": datetime.now().isoformat(timespec="seconds"), "privacy": "private"}
    done.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(f"PRIVATE. Check it, then publish or schedule it in Studio: {rec['studio']}")


if __name__ == "__main__":
    main()
