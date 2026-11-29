"""Wikimedia Commons araması (curl ile; urllib 429 alıyor). Sadece PD / CC0 / CC BY(-SA).
Kullanım: python3 commons_ara.py <klasör> "<arama>" <etiket> [adet]   -> klasör/aday/etiket_NN.jpg + klasör/adaylar.json
İndirme: python3 commons_ara.py --indir <klasör> <etiket_NN> <hedef.jpg>  (tam boy, 2400px)"""
import json, os, re, subprocess, sys, time, urllib.parse
UA = "OddBorders-research/1.0 (documentary)"
API = "https://commons.wikimedia.org/w/api.php"


def curl(url, cikti=None):
    for i in range(5):
        r = subprocess.run(["curl", "-sL", "-A", UA, "--max-time", "60"] + (["-o", cikti] if cikti else []) + [url], capture_output=True)
        if r.returncode == 0 and (cikti is None or os.path.getsize(cikti) > 2000):
            return r.stdout
        time.sleep(4 * (i + 1))
    return b""


def get(params):
    t = curl(API + "?" + urllib.parse.urlencode(params))
    try:
        return json.loads(t)
    except Exception:
        return {}


def ara(sorgu, etiket, adet=8):
    r = get({"action": "query", "format": "json", "generator": "search", "gsrsearch": f"filetype:bitmap {sorgu}",
             "gsrnamespace": 6, "gsrlimit": 30, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 480})
    out = []
    for p in sorted((r.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
        lis = re.sub("<[^>]+>", "", md.get("LicenseShortName", {}).get("value", ""))
        if not re.search(r"public domain|^pd|cc0|cc by", lis, re.I) or re.search(r"nc|nd", lis, re.I):
            continue
        if ii.get("width", 0) < int(os.environ.get("MIN_EN", "1200")):
            continue
        out.append({"etiket": etiket, "baslik": p["title"], "lisans": lis,
                    "yazar": re.sub(r"\s+", " ", re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", ""))).strip()[:80],
                    "kucuk": ii.get("thumburl"), "url": ii.get("url"), "boyut": [ii.get("width"), ii.get("height")], "sayfa": ii.get("descriptionurl")})
        if len(out) >= adet:
            break
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--indir":
        kl, ad, hedef = sys.argv[2:5]
        a = {f"{e['etiket']}_{e['_i']:02d}": e for e in json.load(open(os.path.join(kl, "adaylar.json")))}[ad]
        adaylar = ([re.sub(r"/\d+px-", f"/{g}px-", a["kucuk"]) for g in (2560, 1920) if a["boyut"][0] > g]) + [a["url"]]
        for u in adaylar:   # Wikimedia sadece standart küçük resim boyutlarını veriyor
            curl(u, hedef)
            if open(hedef, "rb").read(4)[:3] == b"\xff\xd8\xff" or open(hedef, "rb").read(8).startswith(b"\x89PNG"):
                break
            time.sleep(5)
        print(hedef, a["lisans"], a["yazar"]); sys.exit()
    kl, sorgu, etiket = sys.argv[1:4]; adet = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    sonuc = ara(sorgu, etiket, adet)
    os.makedirs(os.path.join(kl, "aday"), exist_ok=True)
    for i, s in enumerate(sonuc):
        s["_i"] = i; yol = os.path.join(kl, "aday", f"{etiket}_{i:02d}.jpg")
        if not os.path.exists(yol) and s["kucuk"]:
            curl(s["kucuk"], yol); time.sleep(1)
    kayit = os.path.join(kl, "adaylar.json")
    eski = json.load(open(kayit)) if os.path.exists(kayit) else []
    json.dump([e for e in eski if e["etiket"] != etiket] + sonuc, open(kayit, "w"), ensure_ascii=False, indent=1)
    print(etiket, len(sonuc))
