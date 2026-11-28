"""İngilizce'de son dönemde patlamış yeni kanalları bul (uzun video, faceless tarzı nişler)."""
import json, sys, time, urllib.request, urllib.parse, os

API = "https://www.googleapis.com/youtube/v3/"
H = {"X-Goog-Api-Key": "dummy"}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "firsat.json")

def get(ep, **p):
    url = API + ep + "?" + urllib.parse.urlencode(p)
    for i in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=30))
        except Exception as e:
            err = e; time.sleep(2)
    print("HATA", ep, err, file=sys.stderr); return {}

QUERIES = [
    "documentary", "history documentary", "true story", "survival story", "ancient civilizations",
    "prehistoric animals documentary", "deep ocean documentary", "space documentary", "mystery unsolved",
    "true crime documentary", "biography documentary", "mythology explained", "war stories",
    "how it was built", "engineering documentary", "lost cities", "disaster documentary",
    "animal documentary", "psychology explained", "economics explained", "geography explained",
    "strange history", "medieval history", "empire history", "bible stories documentary",
    "cold war documentary", "shipwreck story", "aviation disaster", "heist story", "scam story",
]

AFTER = "2026-08-15T00:00:00Z"
vids = {}
for q in QUERIES:
    r = get("search", part="snippet", q=q, type="video", order="viewCount", videoDuration="long",
            publishedAfter=AFTER, relevanceLanguage="en", maxResults=50)
    for it in r.get("items", []):
        vids[it["id"]["videoId"]] = (q, it["snippet"]["channelId"])
    time.sleep(0.3)
print("video", len(vids), file=sys.stderr)

chans = {}
for cid in {c for _, c in vids.values()}:
    chans[cid] = None
ids = list(chans)
for i in range(0, len(ids), 50):
    r = get("channels", part="snippet,statistics", id=",".join(ids[i:i + 50]))
    for c in r.get("items", []):
        s = c["statistics"]
        chans[c["id"]] = {
            "id": c["id"], "title": c["snippet"]["title"], "created": c["snippet"]["publishedAt"][:10],
            "country": c["snippet"].get("country"), "lang": c["snippet"].get("defaultLanguage"),
            "subs": int(s.get("subscriberCount", 0)), "views": int(s.get("viewCount", 0)),
            "videos": int(s.get("videoCount", 0)), "desc": c["snippet"]["description"][:200],
            "queries": sorted({q for q, cc in vids.values() if cc == c["id"]}),
        }
res = [c for c in chans.values() if c and c["created"] >= "2025-06-01" and 3 <= c["videos"] <= 80 and c["views"] >= 500_000]
for c in res:
    c["per_video"] = c["views"] // max(c["videos"], 1)
res.sort(key=lambda c: -c["per_video"])
json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)
for c in res[:40]:
    print(f'{c["per_video"]:>9,} /vid | {c["views"]:>11,} | {c["subs"]:>8,} abone | {c["videos"]:>3} vid | {c["created"]} | {c["country"]} | {c["title"][:40]} | {",".join(c["queries"])[:50]}')
