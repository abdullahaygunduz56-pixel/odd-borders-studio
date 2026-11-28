"""Wikimedia Commons'ta arama: sadece kamu malı / CC lisanslı dosyalar. Sonuçları json'a yazar, küçük önizleme indirir.
Kullanım: python commons_ara.py "<arama>" <etiket> [adet]"""
import json, os, re, sys, time, urllib.parse, urllib.request

UA = "BehindPacificLines-research/1.0 (archival research)"
API = "https://commons.wikimedia.org/w/api.php"
KOK = os.path.dirname(os.path.abspath(__file__))


def get(params):
    url = API + "?" + urllib.parse.urlencode(params)
    for i in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30))
        except Exception:
            time.sleep(5 * (i + 1))
    return {}


def ara(sorgu, etiket, adet=8):
    r = get({"action": "query", "format": "json", "generator": "search", "gsrsearch": f"filetype:bitmap {sorgu}",
             "gsrnamespace": 6, "gsrlimit": 25, "prop": "imageinfo", "iiprop": "url|extmetadata|size",
             "iiurlwidth": 480})
    sayfalar = sorted((r.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 0))
    out = []
    for p in sayfalar:
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        lis = re.sub("<[^>]+>", "", md.get("LicenseShortName", {}).get("value", ""))
        if not re.search(r"public domain|pd|cc0|cc by", lis, re.I):
            continue
        if ii.get("width", 0) < int(os.environ.get("MIN_EN", "900")):
            continue
        out.append({"etiket": etiket, "baslik": p["title"], "lisans": lis,
                    "yazar": re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", ""))[:80],
                    "aciklama": re.sub("<[^>]+>", "", md.get("ImageDescription", {}).get("value", ""))[:160],
                    "kucuk": ii.get("thumburl"), "url": ii.get("url"), "boyut": [ii.get("width"), ii.get("height")],
                    "sayfa": ii.get("descriptionurl")})
        if len(out) >= adet:
            break
    return out


if __name__ == "__main__":
    sonuc = ara(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8)
    d = os.path.join(KOK, "aday"); os.makedirs(d, exist_ok=True)
    for i, s in enumerate(sonuc):
        yol = os.path.join(d, f"{s['etiket']}_{i:02d}.jpg")
        if not os.path.exists(yol) and s["kucuk"]:
            for k in range(4):
                try:
                    data = urllib.request.urlopen(urllib.request.Request(s["kucuk"], headers={"User-Agent": UA}), timeout=30).read()
                    open(yol, "wb").write(data); break
                except Exception:
                    time.sleep(6 * (k + 1))
            time.sleep(1.5)
        s["dosya"] = yol
    kayit = os.path.join(KOK, "adaylar.json")
    eski = json.load(open(kayit)) if os.path.exists(kayit) else []
    eski = [e for e in eski if e["etiket"] != sys.argv[2]] + sonuc
    json.dump(eski, open(kayit, "w"), ensure_ascii=False, indent=1)
    print(sys.argv[2], len(sonuc))
