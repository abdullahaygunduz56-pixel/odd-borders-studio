import json, re, urllib.request, urllib.parse, sys
B = "https://www.googleapis.com/youtube/v3/"
def get(ep, **p):
    return json.load(urllib.request.urlopen(urllib.request.Request(B + ep + "?" + urllib.parse.urlencode(p), headers={"X-Goog-Api-Key": "x"}), timeout=30))
def sn(s):
    m = re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', s); g = [int(x or 0) for x in m.groups()]; return g[0]*86400+g[1]*3600+g[2]*60+g[3]
SORGU = ["lost territory map", "how mexico lost half", "treaty of trianon map", "evolution of country map", "rise and fall empire map",
         "countries that lost land", "what my country lost", "history map shorts", "map edit history", "empire map animation",
         "ottoman empire lost lands", "former territories of"]
vids = {}
for q in SORGU:
    r = get("search", part="snippet", q=q, type="video", maxResults=50, order="viewCount", publishedAfter="2026-06-01T00:00:00Z")
    for it in r.get("items", []):
        vids.setdefault(it["id"]["videoId"], q)
ids = list(vids); V = []
for i in range(0, len(ids), 50):
    V += get("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i+50]))["items"]
chs = list({v["snippet"]["channelId"] for v in V}); C = {}
for i in range(0, len(chs), 50):
    for c in get("channels", part="snippet,statistics", id=",".join(chs[i:i+50]))["items"]:
        C[c["id"]] = (int(c["statistics"].get("subscriberCount", 0)), c["snippet"]["publishedAt"][:10], c["snippet"]["title"])
out = []
for v in V:
    c = C.get(v["snippet"]["channelId"], (0, "", ""))
    out.append({"id": v["id"], "izl": int(v["statistics"].get("viewCount", 0)), "yorum": int(v["statistics"].get("commentCount", 0)),
                "sure": sn(v["contentDetails"]["duration"]), "tarih": v["snippet"]["publishedAt"][:10], "baslik": v["snippet"]["title"],
                "kanal": c[2], "abone": c[0], "acilis": c[1], "sorgu": vids[v["id"]]})
json.dump(out, open("duygu.json", "w"), ensure_ascii=False, indent=1)
out.sort(key=lambda x: -x["izl"])
for o in out[:45]:
    print(f'{o["izl"]:>11,} | {o["yorum"]:>6,} yor | {o["sure"]:>4}s | {o["tarih"]} | {o["kanal"][:22]:22} ({o["abone"]:,} ab, {o["acilis"]}) | {o["baslik"][:70]}')
