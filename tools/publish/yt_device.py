"""One-time YouTube login for a headless machine (Google's device flow).

Prints a short code for the owner to type at google.com/device, waits for
approval, then writes the refresh token encrypted with the client secret.
Never prints a token.
"""
import json, os, subprocess, sys, time, urllib.parse, urllib.request, urllib.error

CID = os.environ.get("YT_CLIENT_ID", "").strip()
CSEC = os.environ.get("YT_CLIENT_SECRET", "").strip()
SCOPE = "https://www.googleapis.com/auth/youtube"


def post(url, data):
    req = urllib.request.Request(url, urllib.parse.urlencode(data).encode())
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def main(out):
    if not CID or not CSEC:
        sys.exit("MISSING SECRETS: YT_CLIENT_ID set=%s, YT_CLIENT_SECRET set=%s" % (bool(CID), bool(CSEC)))
    st, d = post("https://oauth2.googleapis.com/device/code", {"client_id": CID, "scope": SCOPE})
    if st != 200:
        sys.exit("DEVICE CODE REFUSED: %s %s" % (st, {k: d.get(k) for k in ("error", "error_description")}))
    print("LOGIN_URL=%s" % d["verification_url"], flush=True)
    print("LOGIN_CODE=%s" % d["user_code"], flush=True)
    # Job logs are hidden until the job ends, so hand the code over as a release file.
    open("yt_login_code.txt", "w").write("%s %s\n" % (d["verification_url"], d["user_code"]))
    subprocess.run(["gh", "release", "upload", "cubolab-renders", "yt_login_code.txt", "--clobber"], check=False)
    wait, end = int(d.get("interval", 5)), time.time() + min(int(d.get("expires_in", 1800)), 1500)
    tok = None
    while time.time() < end:
        time.sleep(wait)
        st, t = post("https://oauth2.googleapis.com/token", {
            "client_id": CID, "client_secret": CSEC, "device_code": d["device_code"],
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code"})
        if st == 200:
            tok = t
            break
        err = t.get("error")
        if err == "slow_down":
            wait += 5
        elif err != "authorization_pending":
            sys.exit("LOGIN FAILED: %s %s" % (err, t.get("error_description")))
    if not tok:
        sys.exit("LOGIN TIMED OUT: nobody entered the code")
    if not tok.get("refresh_token"):
        sys.exit("LOGIN GAVE NO REFRESH TOKEN")
    req = urllib.request.Request(
        "https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
        headers={"Authorization": "Bearer " + tok["access_token"]})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            items = json.load(r).get("items", [])
        name = items[0]["snippet"]["title"] if items else "(account has no channel)"
        print("CHANNEL=%s" % name)
        # which channel this login reached (a name, not a secret), so the session can check it
        open("yt_login_result.txt", "w").write("%s %s\n" % (out, name))
        subprocess.run(["gh", "release", "upload", "cubolab-renders", "yt_login_result.txt", "--clobber"], check=False)
    except urllib.error.HTTPError as e:
        print("CHANNEL CHECK FAILED: %s %s" % (e.code, e.read()[:300]))
    subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", "600000", "-salt",
                    "-pass", "env:YT_CLIENT_SECRET", "-out", out],
                   input=tok["refresh_token"].encode(), check=True)
    subprocess.run(["gh", "release", "delete-asset", "cubolab-renders", "yt_login_code.txt", "-y"], check=False)
    print("LOGIN_OK")


if __name__ == "__main__":
    main(sys.argv[1])
