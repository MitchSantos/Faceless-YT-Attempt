"""Upload one video to YouTube as PRIVATE from a headless machine.

Usage: yt_upload.py TOKEN.enc VIDEO.mp4 META.json
Needs YT_CLIENT_ID and YT_CLIENT_SECRET in the environment. Never prints a token.
"""
import json, os, subprocess, sys, urllib.parse, urllib.request, urllib.error


def call(req):
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


def main(enc, video, meta_path):
    meta = json.load(open(meta_path))
    refresh = subprocess.run(
        ["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-iter", "600000",
         "-pass", "env:YT_CLIENT_SECRET", "-in", enc],
        check=True, capture_output=True).stdout.decode().strip()
    st, _, body = call(urllib.request.Request(
        "https://oauth2.googleapis.com/token",
        urllib.parse.urlencode({
            "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
            "refresh_token": refresh, "grant_type": "refresh_token"}).encode()))
    if st != 200:
        err = json.loads(body or b"{}")
        sys.exit("TOKEN REFRESH FAILED: %s %s (login again if invalid_grant)" % (st, err.get("error")))
    auth = {"Authorization": "Bearer " + json.loads(body)["access_token"]}
    resource = {
        "snippet": {
            "title": meta["title"][:100], "description": meta.get("description", ""),
            "tags": meta.get("tags", []), "categoryId": str(meta.get("category", 27)),
            "defaultLanguage": meta.get("lang", "pt-BR"), "defaultAudioLanguage": meta.get("lang", "pt-BR"),
        },
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False},
    }
    size = os.path.getsize(video)
    st, hdr, body = call(urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        json.dumps(resource).encode(),
        {**auth, "Content-Type": "application/json; charset=UTF-8",
         "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)}))
    if st != 200:
        sys.exit("UPLOAD START FAILED: %s %s" % (st, body[:500].decode("utf-8", "replace")))
    st, _, body = call(urllib.request.Request(
        hdr["Location"], open(video, "rb").read(),
        {**auth, "Content-Type": "video/mp4", "Content-Length": str(size)}, method="PUT"))
    if st not in (200, 201):
        sys.exit("UPLOAD FAILED: %s %s" % (st, body[:500].decode("utf-8", "replace")))
    v = json.loads(body)
    print("UPLOADED %s id=%s privacy=%s" % (os.path.basename(video), v["id"], v["status"]["privacyStatus"]))


if __name__ == "__main__":
    main(*sys.argv[1:4])
