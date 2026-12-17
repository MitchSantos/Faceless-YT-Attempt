"""Step 2: per channel: subs, RSS timing (last 15), shorts tab views, sample of shorts (duration/date), long videos."""
import json, subprocess, urllib.request, re, sys, concurrent.futures as cf
from xml.etree import ElementTree as ET
OUT = "data/research"
CH = {  # group: [(name, channel_id or @handle)]
 "story_en": [("cannonanimates", "@cannonanimates"), ("Unlucky Guy", "UCB4H9VsgYNwHuXrcL6F_v5g"), ("Kai", "UC8mVT9CWrRDiHnuLEFTbQyQ"),
              ("VoidCast", "UCyyGQfCJdADdby5IVe0-EGw"), ("Xenost", "UC6VBobwMlMuAQPcc04ImdLQ"), ("TeamDeam", "UC8gew-znaaBaCwq8rgSscgg"),
              ("Saxx (horror)", "UC7ca7JZIWC-CxRSFjXaOREA"), ("Dusk", "UCx9tYOxyVukyDxQxaqS8Fog"), ("Leifrango", "UCW9QkVYeYIbaBhyJfIw-mUQ"),
              ("Gelo Stories", "UCUayw3SkGYlGK_XosKVbtZg"), ("Ashyyy", "UCe2OVkuOsDmlpiAgjrfO7mw"), ("Peralta Spider", "UCsAPUSd7sM4wFWCLVxXWidA"),
              ("SpongeBlox", "UCoSqtaXutLymQ_w8BWV_hzg")],
 "story_br": [("Custki", "UCieWWOnmFlS6HGIz9vz0fOg"), ("Breu Quadrado", "UCWQyKgepYCd9n0h21jgAF5A"), ("Vila Tijolinho", "UCKihznZ9lFFNI0ltrhtbYwg"),
              ("kaioblocks", "UC0EDPXZueaK36vfpiONBnQg"), ("Blokinho", "UCIhjKu_3X624bMwrkJ_bowg"), ("Ana Beatriz Games", "UCk039hD6SCH90Er4uxk7p9g")],
 "anim_series": [("Alan Becker", "UCbKWv2x9t6u8yZoB3KcPtnw"), ("Squared Media", "UCawEP-InoKYKutsgq_vqIXA"), ("Element Animation", "UC0AE_22J0kAo30yjasaeFqw"),
                 ("GibbsonTV", "UCVycbNg9MtedSTmea6PRuNA"), ("Blue Monkey", "UChsteS_YFQWQkDyrEdqIOSA"), ("GameToons", "UCToxKVrkEuAONR4rFIJ_DyQ"),
                 ("Cubus Maximus", "UCMSB8IYCWuA0vR2aphUeTZg"), ("Haha Animations", "UCeBK_I4PIMjMxQe6zPSbibw"), ("ToonAnimations", "UCHFAmszewXFeXO0beSTGuNQ")],
 "brookhaven_text": [("VeluBlox", "UClmBZqJfdG5WEjbvPHdkAxQ"), ("Luna Roblox", "UCUfhmGYWgK1jLISQS8xN40w"), ("iamtomi", "UC5QZtp26L3wzk2baJ1TTlkg")],
}
def url(cid, tab=""):
    base = f"https://www.youtube.com/{cid}" if cid.startswith("@") else f"https://www.youtube.com/channel/{cid}"
    return base + (f"/{tab}" if tab else "")
def flat(u, n):
    r = subprocess.run(["yt-dlp", "--flat-playlist", "--playlist-end", str(n), "-J", u], capture_output=True, text=True, timeout=400)
    try: return json.loads(r.stdout)
    except Exception: return {}
def full(vid):
    r = subprocess.run(["yt-dlp", "--skip-download", "-J", f"https://www.youtube.com/watch?v={vid}"], capture_output=True, text=True, timeout=200)
    try:
        d = json.loads(r.stdout)
        return {k: d.get(k) for k in ("id", "title", "duration", "timestamp", "upload_date", "view_count", "like_count", "comment_count",
                                      "tags", "description", "width", "height", "categories", "language", "chapters")}
    except Exception: return None
def rss(cid):
    try:
        x = urllib.request.urlopen(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}", timeout=30).read()
    except Exception as e: return [{"err": str(e)}]
    ns = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/", "yt": "http://www.youtube.com/xml/schemas/2015"}
    out = []
    for e in ET.fromstring(x).findall("a:entry", ns):
        st = e.find("m:group/m:community/m:statistics", ns)
        out.append({"id": e.find("yt:videoId", ns).text, "title": e.find("a:title", ns).text, "published": e.find("a:published", ns).text,
                    "link": e.find("a:link", ns).get("href"), "views": int(st.get("views")) if st is not None else None})
    return out
def one(group, name, cid):
  try:
    return _one(group, name, cid)
  except Exception as e:
    print("FAIL", name, e, flush=True); return {"group": group, "name": name, "error": str(e)}
def _one(group, name, cid):
    info = flat(url(cid), 1)
    cid2 = info.get("channel_id") or cid
    res = {"group": group, "name": name, "channel_id": cid2, "subs": info.get("channel_follower_count"),
           "handle": info.get("uploader_id"), "desc": (info.get("description") or "")[:400]}
    import os
    cache = f"{OUT}/ch_{re.sub(r'[^A-Za-z0-9]+', '_', name)}.json"
    if os.path.exists(cache):
        return json.load(open(cache))
    sh = flat(url(cid2, "shorts"), 120) or {}; vd = flat(url(cid2, "videos"), 60) or {}
    res["subs"] = vd.get("channel_follower_count") or sh.get("channel_follower_count")
    res["shorts"] = [{"id": e["id"], "title": e.get("title"), "views": e.get("view_count")} for e in (sh.get("entries") or []) if e]
    res["videos"] = [{"id": e["id"], "title": e.get("title"), "views": e.get("view_count"), "duration": e.get("duration")} for e in (vd.get("entries") or []) if e]
    res["rss"] = rss(cid2)
    sample = [s["id"] for s in res["shorts"][:4]] + [s["id"] for s in sorted(res["shorts"][:120], key=lambda s: -(s["views"] or 0))[:3]]
    res["short_sample"] = [x for x in (full(v) for v in dict.fromkeys(sample)) if x]
    res["video_sample"] = [x for x in (full(v["id"]) for v in res["videos"][:3]) if x]
    json.dump(res, open(cache, "w"), ensure_ascii=False)
    print("done", name, res["subs"], len(res["shorts"]), len(res["videos"]), flush=True)
    return res
jobs = [(g, n, c) for g, l in CH.items() for n, c in l]
with cf.ThreadPoolExecutor(4) as ex:
    allres = list(ex.map(lambda j: one(*j), jobs))
json.dump(allres, open(f"{OUT}/channels.json", "w"), ensure_ascii=False, indent=0)
print("ALL DONE")
