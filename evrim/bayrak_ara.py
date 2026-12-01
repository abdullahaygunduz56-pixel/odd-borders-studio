import json, re, subprocess, sys, time, urllib.parse
UA = "OddBorders-research/1.0 (documentary)"
def api(p):
    for i in range(4):
        t = subprocess.run(["curl", "-sL", "-A", UA, "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)], capture_output=True, text=True).stdout
        try: return json.loads(t)
        except Exception: time.sleep(20)
    return {}
for q in sys.argv[1:]:
    r = api({"action": "query", "format": "json", "generator": "search", "gsrsearch": f"filetype:drawing intitle:flag {q}", "gsrnamespace": 6, "gsrlimit": 6,
             "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 500})
    for p in sorted((r.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
        print(q, "|", p["title"][5:70], "|", re.sub("<[^>]+>", "", md.get("LicenseShortName", {}).get("value", "")), "|", ii.get("thumburl", "")[:150])
    time.sleep(12)
