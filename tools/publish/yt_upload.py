"""Upload one video to YouTube as PRIVATE from a headless machine.

Usage: yt_upload.py TOKEN.enc META.json [VIDEO.mp4]
META with "video_id" only updates that video's text; META with "channel": true updates the channel text.
Needs YT_CLIENT_ID and YT_CLIENT_SECRET in the environment. Never prints a token.
"""
import json, os, subprocess, sys, time, urllib.parse, urllib.request, urllib.error


def call(req):
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


def token(enc):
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
    return {"Authorization": "Bearer " + json.loads(body)["access_token"]}


def snippet(meta):
    return {
        "title": meta["title"][:100], "description": meta.get("description", ""),
        "tags": meta.get("tags", []), "categoryId": str(meta.get("category", 27)),
        "defaultLanguage": meta.get("lang", "pt-BR"), "defaultAudioLanguage": meta.get("lang", "pt-BR"),
    }


def api(auth, method, url, obj=None):
    st, _, body = call(urllib.request.Request(
        url, json.dumps(obj).encode() if obj is not None else None,
        {**auth, "Content-Type": "application/json; charset=UTF-8"}, method=method))
    if st != 200:
        sys.exit("API FAILED: %s %s %s" % (method, st, body[:500].decode("utf-8", "replace")))
    return json.loads(body)


def update_video(auth, meta):
    """Change the text of an uploaded video. Visibility changes only when META has "privacy"."""
    body, part = {"id": meta["video_id"], "snippet": snippet(meta)}, "snippet"
    if meta.get("privacy"):
        # the owner's rule: a video that is out keeps its views and likes, so nothing here ever takes it down
        now = api(auth, "GET", "https://www.googleapis.com/youtube/v3/videos?part=status&id=" + meta["video_id"])["items"][0]["status"]
        if now["privacyStatus"] == "public" and meta["privacy"] != "public":
            print("LEFT ALONE id=%s: it is already public" % meta["video_id"])
            return
        part = "snippet,status"
        body["status"] = {"privacyStatus": meta["privacy"], "selfDeclaredMadeForKids": False,
                          "embeddable": True, "publicStatsViewable": True, "license": "youtube"}
        if meta.get("publish_at"):
            body["status"]["publishAt"] = meta["publish_at"]
    v = api(auth, "PUT", "https://www.googleapis.com/youtube/v3/videos?part=" + part, body)
    print("UPDATED id=%s title=%s" % (v["id"], v["snippet"]["title"]))
    time.sleep(6)  # the read-back lags a few seconds behind a change
    s = api(auth, "GET", "https://www.googleapis.com/youtube/v3/videos?part=status&id=" + meta["video_id"])["items"][0]["status"]
    print("STATUS id=%s %s" % (meta["video_id"], json.dumps(s)))


def update_channel(auth, meta):
    ch = api(auth, "GET", "https://www.googleapis.com/youtube/v3/channels?part=brandingSettings&mine=true")["items"][0]
    c = ch["brandingSettings"].setdefault("channel", {})
    c.update({"description": meta["description"], "keywords": meta["keywords"],
              "defaultLanguage": meta.get("lang", "pt-BR"), "country": meta.get("country", "BR")})
    if meta.get("banner"):
        data = open(meta["banner"], "rb").read()
        st, _, body = call(urllib.request.Request(
            "https://www.googleapis.com/upload/youtube/v3/channelBanners/insert?uploadType=media", data,
            {**auth, "Content-Type": "image/jpeg", "Content-Length": str(len(data))}))
        if st != 200:
            sys.exit("BANNER UPLOAD FAILED: %s %s" % (st, body[:500].decode("utf-8", "replace")))
        ch["brandingSettings"]["image"] = {"bannerExternalUrl": json.loads(body)["url"]}
        print("BANNER UPLOADED")
    api(auth, "PUT", "https://www.googleapis.com/youtube/v3/channels?part=brandingSettings",
        {"id": ch["id"], "brandingSettings": ch["brandingSettings"]})
    print("CHANNEL UPDATED id=%s" % ch["id"])


def main(enc, meta_path, video=None):
    meta = json.load(open(meta_path))
    auth = token(enc)
    if meta.get("channel"):
        return update_channel(auth, meta)
    if meta.get("video_id"):
        return update_video(auth, meta)
    resource = {"snippet": snippet(meta), "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False}}
    if meta.get("publish_at"):  # stays private until this time, then YouTube publishes it
        resource["status"]["publishAt"] = meta["publish_at"]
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
