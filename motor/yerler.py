"""Yer çözücü: ülke, bölge (eyalet/il), şehir, kasaba, köy, nehir, boğaz… adını şekle/koordinata çevirir.

Sıra (ilk bulan kazanır):
  1. Ülke (Natural Earth, ~258 ülke/bölge; İngilizce/Türkçe/yerel adlar, kodlar, yaygın takma adlar)
  2. Bölge/eyalet/il (Natural Earth admin-1, ~4.600 kayıt)
  3. Şehir/kasaba/köy (GeoNames, nüfusu 500+ olan ~237.000 yer, alternatif adlarıyla) — çevrimdışı
  4. Her şey (OpenStreetMap Nominatim, sınır şekliyle) — çevrimiçi, önbellekli, saniyede en fazla 1 istek
Bulunamazsa son çare: yazım farklarına toleranslı benzer ad araması.
"""
import difflib, hashlib, json, os, pickle, re, time, unicodedata, urllib.parse, urllib.request
import shapefile
from shapely.geometry import Polygon, Point, shape
from shapely.ops import unary_union

KOK = os.path.dirname(os.path.abspath(__file__))
VERI = os.path.join(KOK, "veri")
ONBELLEK = os.environ.get("HARITA_ONBELLEK", os.path.join(KOK, "onbellek"))
UA = "odd-borders-sablon-motoru/1.0 (map shorts renderer)"

TAKMA = {  # yaygın takma adlar -> ADM0_A3
    "usa": "USA", "us": "USA", "u s": "USA", "america": "USA", "united states of america": "USA", "abd": "USA", "amerika": "USA",
    "uk": "GBR", "britain": "GBR", "great britain": "GBR", "england": "GBR", "scotland": "GBR", "wales": "GBR",
    "northern ireland": "GBR", "ingiltere": "GBR", "birlesik krallik": "GBR",
    "holland": "NLD", "the netherlands": "NLD", "hollanda": "NLD", "czech republic": "CZE", "czechia": "CZE",
    "turkey": "TUR", "turkiye": "TUR", "ivory coast": "CIV", "cote d ivoire": "CIV", "burma": "MMR", "myanmar": "MMR",
    "east timor": "TLS", "timor leste": "TLS", "vatican": "VAT", "vatican city": "VAT", "holy see": "VAT",
    "swaziland": "SWZ", "eswatini": "SWZ", "macedonia": "MKD", "north macedonia": "MKD",
    "dr congo": "COD", "drc": "COD", "congo kinshasa": "COD", "democratic republic of the congo": "COD",
    "congo brazzaville": "COG", "republic of the congo": "COG", "south korea": "KOR", "korea": "KOR",
    "north korea": "PRK", "russia": "RUS", "rusya": "RUS", "china": "CHN", "cin": "CHN", "iran": "IRN",
    "syria": "SYR", "laos": "LAO", "vietnam": "VNM", "bolivia": "BOL", "venezuela": "VEN", "tanzania": "TZA",
    "moldova": "MDA", "palestine": "PSX", "west bank": "PSX", "gaza": "PSX", "cape verde": "CPV",
    "micronesia": "FSM", "uae": "ARE", "emirates": "ARE", "taiwan": "TWN", "kosovo": "KOS", "somaliland": "SOL",
    "northern cyprus": "CYN", "greenland": "GRL", "almanya": "DEU", "fransa": "FRA", "ispanya": "ESP",
    "italya": "ITA", "yunanistan": "GRC", "japonya": "JPN", "misir": "EGY", "hindistan": "IND",
}


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    s = re.sub(r"^the ", "", s)
    return s


def _poligonlar(shp):
    parts = list(shp.parts) + [len(shp.points)]
    out = []
    for i in range(len(parts) - 1):
        pts = shp.points[parts[i]:parts[i + 1]]
        if len(pts) >= 4:
            p = Polygon(pts)
            if not p.is_valid:
                p = p.buffer(0)
            if not p.is_empty:
                out.append(p)
    return unary_union(out) if out else None


class Cozucu:
    def __init__(self, ulkeler):
        self.ulk = ulkeler            # motor.Ulkeler (geo, ad)
        self.ulke_ad = {}
        sf = shapefile.Reader(os.path.join(VERI, "ne_10m_admin_0_countries.shp"))
        alan = [f[0] for f in sf.fields[1:]]
        for rec in sf.records():
            kod = rec[alan.index("ADM0_A3")]
            for f in ("ADMIN", "NAME", "NAME_LONG", "NAME_ALT", "FORMAL_EN", "NAME_EN", "NAME_TR", "BRK_NAME",
                      "NAME_SORT", "GEOUNIT", "SUBUNIT", "NAME_DE", "NAME_ES", "NAME_FR"):
                if f in alan and rec[alan.index(f)]:
                    self.ulke_ad.setdefault(norm(rec[alan.index(f)]), kod)
            for f in ("ADM0_A3", "ISO_A3", "ISO_A2", "ADM0_A3_US"):
                v = rec[alan.index(f)] if f in alan else None
                if v and v != "-99":
                    self.ulke_ad.setdefault(v.lower(), kod)
        for k, v in TAKMA.items():
            self.ulke_ad[norm(k)] = v
        self.iso2 = {}
        for rec in sf.records():
            v = rec[alan.index("ISO_A2_EH")] if "ISO_A2_EH" in alan else rec[alan.index("ISO_A2")]
            if v and v != "-99":
                self.iso2[rec[alan.index("ADM0_A3")]] = v
        self._bolge = None
        self._kasaba = None
        self._son_istek = 0.0

    # ------------------------------------------------ ülke
    def ulke(self, ad):
        n = norm(ad)
        if n in self.ulke_ad:
            return self.ulke_ad[n]
        if str(ad) in self.ulk.geo:
            return str(ad)
        yakin = difflib.get_close_matches(n, list(self.ulke_ad), n=1, cutoff=0.86)
        return self.ulke_ad[yakin[0]] if yakin else None

    # ------------------------------------------------ bölge (admin-1)
    def _bolgeleri_yukle(self):
        if self._bolge is not None:
            return
        self._bolge = {}
        sf = shapefile.Reader(os.path.join(VERI, "ne_10m_admin_1_states_provinces.shp"))
        alan = [f[0] for f in sf.fields[1:]]
        self._bolge_shp = sf
        for i, rec in enumerate(sf.records()):
            adlar = set()
            for f in ("name", "name_en", "name_local", "name_tr", "gn_name", "woe_name"):
                if f in alan and rec[alan.index(f)]:
                    adlar.add(rec[alan.index(f)])
            if rec[alan.index("name_alt")]:
                adlar.update(rec[alan.index("name_alt")].split("|"))
            for a in adlar:
                n = norm(a)
                for son in ("", " oblast", " province", " state", " region", " krai", " prefecture", " county"):
                    if n.endswith(son) and son:
                        self._bolge.setdefault(n[: -len(son)].strip(), []).append((rec[alan.index("adm0_a3")], i, rec[alan.index("name")]))
                self._bolge.setdefault(n, []).append((rec[alan.index("adm0_a3")], i, rec[alan.index("name")]))

    def bolge(self, ad, ulke_kod=None):
        self._bolgeleri_yukle()
        n = norm(ad)
        for son in (" oblast", " province", " state", " region"):
            if n.endswith(son):
                n2 = n[: -len(son)].strip()
                if n2 in self._bolge:
                    n = n2
        adaylar = self._bolge.get(n, [])
        if ulke_kod:
            adaylar = [a for a in adaylar if a[0] == ulke_kod] or []
        if not adaylar:
            return None
        kod, i, isim = adaylar[0]
        g = _poligonlar(self._bolge_shp.shape(i))
        if g is not None:
            g = self._golsuz(g)
        if g is not None and g.bounds[2] - g.bounds[0] > 180:   # 180. boylamı geçen bölge (Alaska): küçük taraftaki adacıkları at
            from shapely.ops import unary_union as _uu
            ps = list(getattr(g, "geoms", [g]))
            bati = sum(p.area for p in ps if p.centroid.x < 0); dogu = sum(p.area for p in ps if p.centroid.x >= 0)
            g = _uu([p for p in ps if (p.centroid.x < 0) == (bati >= dogu)])
        return (g, isim, kod) if g is not None else None

    def _golsuz(self, g):
        """Bölge sınırlarına dahil büyük göl sularını çıkar (Michigan'ın iki parçası görünsün)."""
        if not hasattr(self, "_goller"):
            self._goller = []
            yol = os.path.join(VERI, "ne_10m_lakes.shp")
            if os.path.exists(yol):
                sf = shapefile.Reader(yol)
                for shp in sf.shapes():
                    p = _poligonlar(shp)
                    if p is not None and p.area > 0.05:
                        self._goller.append(p)
        for gol in self._goller:
            if gol.intersects(g):
                g = g.difference(gol)
        return g.buffer(0)

    # ------------------------------------------------ kasaba/şehir/köy (GeoNames)
    def _kasabalari_yukle(self):
        if self._kasaba is not None:
            return
        pk = os.path.join(ONBELLEK, "geonames_dizin.pkl")
        if os.path.exists(pk):
            with open(pk, "rb") as f:
                self._kasaba = pickle.load(f)
            return
        dizin = {}
        with open(os.path.join(VERI, "cities500.txt"), encoding="utf-8") as f:
            for satir in f:
                c = satir.rstrip("\n").split("\t")
                if len(c) < 15:
                    continue
                ad, ascii_, alt = c[1], c[2], c[3]
                kayit = (int(c[14] or 0), float(c[5]), float(c[4]), c[8], ad)
                adlar = {ad, ascii_}
                adlar.update(x for x in alt.split(",") if x and len(x) < 60 and re.search(r"[A-Za-z]", x))
                for a in adlar:
                    n = norm(a)
                    if n:
                        dizin.setdefault(n, []).append(kayit)
        for k in dizin:
            dizin[k].sort(key=lambda r: -r[0])
            dizin[k] = dizin[k][:5]
        os.makedirs(ONBELLEK, exist_ok=True)
        with open(pk, "wb") as f:
            pickle.dump(dizin, f)
        self._kasaba = dizin

    def kasaba(self, ad, ulke_kod=None):
        self._kasabalari_yukle()
        adaylar = self._kasaba.get(norm(ad), [])
        if ulke_kod and ulke_kod in self.iso2:
            adaylar = [a for a in adaylar if a[3] == self.iso2[ulke_kod]]
        if not adaylar:
            return None
        nufus, lon, lat, iso2, isim = adaylar[0]
        return (lon, lat, isim)

    # ------------------------------------------------ her şey (OpenStreetMap Nominatim)
    def osm(self, ad, ulke_kod=None):
        os.makedirs(os.path.join(ONBELLEK, "osm"), exist_ok=True)
        q = {"q": ad, "format": "json", "limit": 1, "polygon_geojson": 1, "polygon_threshold": 0.0005,
             "accept-language": "en"}
        if ulke_kod and ulke_kod in self.iso2:
            q["countrycodes"] = self.iso2[ulke_kod].lower()
        anahtar = hashlib.sha1(json.dumps(q, sort_keys=True).encode()).hexdigest()
        p = os.path.join(ONBELLEK, "osm", anahtar + ".json")
        if os.path.exists(p):
            veri = json.load(open(p, encoding="utf-8"))
        else:
            bekle = 1.1 - (time.time() - self._son_istek)
            if bekle > 0:
                time.sleep(bekle)
            url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(q)
            veri = None
            for i in range(3):
                try:
                    veri = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30))
                    break
                except Exception:
                    time.sleep(2 + 2 * i)
            self._son_istek = time.time()
            if veri is None:
                return None
            json.dump(veri, open(p, "w", encoding="utf-8"))
        if not veri:
            return None
        r = veri[0]
        lon, lat = float(r["lon"]), float(r["lat"])
        g = None
        if r.get("geojson") and r["geojson"]["type"] in ("Polygon", "MultiPolygon"):
            g = shape(r["geojson"]).buffer(0)
        isim = r.get("name") or r.get("display_name", ad).split(",")[0]
        return (lon, lat, g, isim)

    # ------------------------------------------------ Wikipedia koordinatı (doğal yerler, koridorlar, boğazlar…)
    def wikipedia(self, ad):
        os.makedirs(os.path.join(ONBELLEK, "wiki"), exist_ok=True)
        p = os.path.join(ONBELLEK, "wiki", hashlib.sha1(ad.encode()).hexdigest() + ".json")
        if os.path.exists(p):
            veri = json.load(open(p, encoding="utf-8"))
        else:
            q = {"action": "query", "prop": "coordinates", "format": "json", "redirects": 1, "titles": ad}
            url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(q)
            veri = None
            for i in range(4):
                bekle = 2.0 - (time.time() - self._son_istek)
                if bekle > 0:
                    time.sleep(bekle)
                try:
                    veri = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30))
                    self._son_istek = time.time()
                    break
                except Exception:
                    self._son_istek = time.time()
                    time.sleep(5 * (i + 1))
            if veri is None:
                return None
            json.dump(veri, open(p, "w", encoding="utf-8"))
        for sayfa in veri.get("query", {}).get("pages", {}).values():
            k = sayfa.get("coordinates")
            if k:
                return (float(k[0]["lon"]), float(k[0]["lat"]), sayfa.get("title", ad))
        return None

    # ------------------------------------------------ genel
    def alan(self, oge, ipucu=None):
        """vurgu/etiket/cerceve öğesi -> (geometri, etiket_adı, kimlik). Bulamazsa None."""
        if isinstance(oge, dict):
            if oge.get("_geo") is not None:
                return oge["_geo"], oge["_ad"], oge["_id"]
            ad_ulke = oge.get("ulke") or oge.get("kod")
            kod = self.ulke(ad_ulke) if ad_ulke else ipucu
            if oge.get("bolge"):
                b = self.bolge(oge["bolge"], kod)
                if b:
                    return b[0], oge.get("ad") or b[1], f"bolge:{b[1]}"
                return self._yer_alani(oge["bolge"], kod, oge.get("ad"))
            if oge.get("yer"):
                return self._yer_alani(oge["yer"], kod, oge.get("ad"))
            if kod and oge.get("yakin"):
                g = self.ulk.parcalar(kod, oge["yakin"], oge.get("km"))
                return g, oge.get("ad") or self.ulk.ad[kod], f"{kod}@{oge['yakin']}"
            if kod:
                return self.ulk.geo[kod], oge.get("ad") or self.ulk.ad[kod], kod
            return None
        kod = self.ulke(oge)
        if kod:
            return self.ulk.geo[kod], self.ulk.ad[kod], kod
        b = self.bolge(oge, ipucu)
        if b:
            return b[0], b[1], f"bolge:{b[1]}"
        return self._yer_alani(oge, ipucu, None)

    def _yer_alani(self, ad, kod, etiket):
        o = self.osm(ad, kod)
        if o is None and kod:
            o = self.osm(ad, None)          # sınır üstündeki yerler (ortak ada vb.) ülke filtresiyle çıkmayabilir
        if o and o[2] is not None and not o[2].is_empty:
            return o[2], etiket or o[3], f"yer:{o[3]}"
        # şekli olmayan yerler (körfez noktası, kasaba) alan değil NOKTA olarak döner: motor iğne koyar
        k = self.kasaba(ad, kod)
        if k:
            return Point(k[0], k[1]).buffer(0.02), etiket or k[2], f"nokta:{k[2]}"
        if o:
            return Point(o[0], o[1]).buffer(0.02), etiket or o[3], f"nokta:{o[3]}"
        w = self.wikipedia(ad)
        if w:
            return Point(w[0], w[1]).buffer(0.02), etiket or w[2], f"nokta:{w[2]}"
        return None

    def nokta(self, ad, ipucu=None):
        """Yer adı -> (boylam, enlem, ad). Önce OSM (her türlü yer), sonra çevrimdışı GeoNames, sonra bölge/ülke merkezi."""
        o = self.osm(ad, ipucu) or (self.osm(ad, None) if ipucu else None)
        if o:
            return (o[0], o[1], o[3])
        w = self.wikipedia(ad)
        if w:
            return w
        k = self.kasaba(ad, ipucu)
        if k:
            return k
        a = self.alan(ad, ipucu)
        if a:
            c = a[0].representative_point()
            return (c.x, c.y, a[1])
        return None
