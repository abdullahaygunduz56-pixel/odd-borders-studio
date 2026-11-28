"""The Odd Borders — Şablon Motoru (uydu haritalı Shorts).

Yapay zekâ SADECE içerik verir (konu, ülke kodları, cümleler, koordinat).
Bütün görüntü kararları (kamera, vurgu, etiket yeri, yazı yeri) burada KODLA hesaplanır.

Kullanım:
    python motor.py konu.json cikti.mp4 [--ses anlatim.mp3] [--muzik muzik.mp3]

Girdi (konu.json) örneği: ornekler/ klasörüne bakın.
Uydu: EOX Sentinel-2 cloudless 2016 (CC BY 4.0). Sınırlar: Natural Earth (kamu malı).
"""
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile, time, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import shapefile
from shapely.geometry import Polygon, MultiPolygon, Point, box, LineString
from shapely.ops import unary_union, polylabel
from shapely.affinity import translate
from yerler import Cozucu

KOK = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, TS = 1080, 1920, 30, 256
FONT = os.path.join(KOK, "font", "anton.ttf")
ONBELLEK = os.environ.get("HARITA_ONBELLEK", os.path.join(KOK, "onbellek"))
URL = "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg"
KAYNAK = "Sentinel-2 cloudless 2016 © EOX (CC BY 4.0) · Natural Earth"

# Ekran bölgeleri (sabit): yazılar burada, konu daima ORTA bantta.
UST_BANT = (0, 0, W, 330)                    # kanca (küçük kanca bu bandın içinde)
ALT_BANT = (0, 1420, W, H)                   # altyazı + kaynak notu
ORTA = (60, int(H * 0.27), W - 60, int(H * 0.68))  # konu burada durur

SARI = (255, 214, 0)
KIRMIZI = (220, 30, 40)
KISA_AD = {"UNITED STATES OF AMERICA": "UNITED STATES", "DEMOCRATIC REPUBLIC OF THE CONGO": "DR CONGO",
           "CENTRAL AFRICAN REP.": "CENTRAL AFRICA", "BOSNIA AND HERZ.": "BOSNIA", "DOMINICAN REP.": "DOMINICAN REP",
           "UNITED ARAB EMIRATES": "UAE", "UNITED KINGDOM": "UK"}
VURGU_RENK = [(220, 30, 40), (30, 110, 230), (240, 150, 20), (40, 170, 90)]   # kırmızı, mavi, turuncu, yeşil


class Hata(Exception):
    pass


# ---------------------------------------------------------------- harita verisi
def merc(lon, lat, z):
    s = TS * 2 ** z
    lat = max(min(lat, 85.0), -85.0)
    x = (lon + 180.0) / 360.0 * s
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * s
    return x, y


def merc_ters(x, y, z):
    s = TS * 2 ** z
    lon = x / s * 360.0 - 180.0
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / s))))
    return lon, lat


class Ulkeler:
    def __init__(self):
        sf = shapefile.Reader(os.path.join(KOK, "veri", "ne_10m_admin_0_countries.shp"))
        alan = [f[0] for f in sf.fields[1:]]
        self.geo, self.ad = {}, {}
        for rec, shp in zip(sf.records(), sf.shapes()):
            kod = rec[alan.index("ADM0_A3")]
            parts = list(shp.parts) + [len(shp.points)]
            polys = []
            for i in range(len(parts) - 1):
                pts = shp.points[parts[i]:parts[i + 1]]
                if len(pts) >= 4:
                    p = Polygon(pts)
                    if not p.is_valid:
                        p = p.buffer(0)
                    if not p.is_empty:
                        polys.append(p)
            g = unary_union(polys)
            self.geo[kod] = g
            self.ad[kod] = rec[alan.index("NAME")]
        self.kodlar = set(self.geo)
        # hız için: sadeleştirilmiş kopyalar ve sınır kutuları
        self.sade = {tol: {k: g.simplify(tol) for k, g in self.geo.items()} for tol in (0.08, 0.02, 0.005, 0.0012)}
        self.kutu = {k: g.bounds for k, g in self.geo.items()}

    def sadelik(self, zoom):
        for tol, zsin in ((0.08, 3.5), (0.02, 5.5), (0.005, 7.5)):
            if zoom < zsin:
                return self.sade[tol]
        return self.sade[0.0012]

    def parcalar(self, kod, yakin=None, km=None):
        """Ülkenin poligonu; 'yakin' verilirse sadece o noktaya km yakınındaki parçalar (örn. Kaliningrad)."""
        if kod not in self.geo:
            raise Hata(f"Bilinmeyen ülke kodu: {kod}")
        g = self.geo[kod]
        if yakin is None:
            return g
        derece = (km or 300) / 111.0
        alan = Point(yakin).buffer(derece)
        polys = [p for p in getattr(g, "geoms", [g]) if p.intersects(alan)]
        if not polys:
            raise Hata(f"{kod} için {yakin} noktasına {km} km içinde parça yok")
        return unary_union(polys)


# ---------------------------------------------------------------- karolar
_karo_bellek = {}


def karo(z, x, y):
    n = 2 ** z
    x %= n
    if y < 0 or y >= n:
        return Image.new("RGB", (TS, TS), (8, 18, 36))
    anahtar = (z, x, y)
    if anahtar in _karo_bellek:
        return _karo_bellek[anahtar]
    os.makedirs(ONBELLEK, exist_ok=True)
    p = os.path.join(ONBELLEK, f"{z}_{x}_{y}.jpg")
    if not os.path.exists(p):
        son = None
        for i in range(4):
            try:
                req = urllib.request.Request(URL.format(z=z, x=x, y=y), headers={"User-Agent": "odd-borders-sablon-motoru"})
                veri = urllib.request.urlopen(req, timeout=30).read()
                with open(p + ".tmp", "wb") as f:
                    f.write(veri)
                os.replace(p + ".tmp", p)
                break
            except Exception as e:
                son = e
                time.sleep(2 + 3 * i)
        else:
            raise Hata(f"Uydu karosu indirilemedi ({z}/{x}/{y}): {son}")
        time.sleep(0.05)
    img = Image.open(p).convert("RGB")
    if len(_karo_bellek) > 600:
        _karo_bellek.clear()
    _karo_bellek[anahtar] = img
    return img


def arka_plan(kam):
    lon, lat, zf = kam
    zi = min(max(int(math.ceil(zf)), 2), 13)
    olcek = 2 ** (zf - zi)
    cx, cy = merc(lon, lat, zi)
    hw, hh = W / 2 / olcek, H / 2 / olcek
    x0, y0, x1, y1 = cx - hw, cy - hh, cx + hw, cy + hh
    tx0, ty0, tx1, ty1 = int(x0 // TS), int(y0 // TS), int(x1 // TS), int(y1 // TS)
    mos = Image.new("RGB", ((tx1 - tx0 + 1) * TS, (ty1 - ty0 + 1) * TS))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            mos.paste(karo(zi, tx, ty), ((tx - tx0) * TS, (ty - ty0) * TS))
    mos = _antimeridyen_onar(mos, zi, tx0)
    kirp = mos.crop((int(x0 - tx0 * TS), int(y0 - ty0 * TS), int(x1 - tx0 * TS), int(y1 - ty0 * TS)))
    return kirp.resize((W, H), Image.BILINEAR)


def _antimeridyen_onar(mos, zi, tx0):
    """EOX uydu verisinde 180. boylamda karada beyaz (veri yok) şerit var: satır satır komşu piksellerle doldur."""
    dunya = TS * 2 ** zi
    bant = max(4, int(dunya * 3.0 / 360))
    m0 = tx0 * TS; m1 = m0 + mos.size[0]
    kesikler = [k * dunya for k in range(int(m0 // dunya), int(m1 // dunya) + 2) if m0 - bant <= k * dunya <= m1 + bant]
    if not kesikler:
        return mos
    a = np.asarray(mos).astype(np.float32).copy()
    for kx in kesikler:
        c0, c1 = max(0, int(kx - bant - m0)), min(a.shape[1], int(kx + bant - m0))
        if c1 - c0 < 3:
            continue
        parca = a[:, c0:c1]
        beyaz = (parca.min(axis=2) >= 175)
        for _ in range(3):   # kenardaki yarı-beyaz (jpeg) pikselleri de al
            beyaz[:, 1:] |= beyaz[:, :-1]; beyaz[:, :-1] |= beyaz[:, 1:]
        if not beyaz.any():
            continue
        idx = np.arange(c1 - c0)
        for r in np.where(beyaz.any(axis=1))[0]:
            iyi = ~beyaz[r]
            if iyi.sum() < 2:
                continue
            for ch in range(3):
                parca[r, ~iyi, ch] = np.interp(idx[~iyi], idx[iyi], parca[r, iyi, ch])
        a[:, c0:c1] = parca
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def ekrana(kam):
    lon0, lat0, zf = kam
    X, Y = merc(lon0, lat0, zf)
    def f(lon, lat):
        while lon - lon0 > 180:
            lon -= 360
        while lon - lon0 < -180:
            lon += 360
        x, y = merc(lon, lat, zf)
        return (x - X + W / 2, y - Y + H / 2)
    return f


def gorunen_alan(kam, pay=0.3):
    lon0, lat0, zf = kam
    X, Y = merc(lon0, lat0, zf)
    a = merc_ters(X - W * (0.5 + pay), Y - H * (0.5 + pay), zf)
    b = merc_ters(X + W * (0.5 + pay), Y + H * (0.5 + pay), zf)
    return box(a[0], max(b[1], -85), b[0], min(a[1], 85))   # boylam ±180'i aşabilir (sarmal çizim)


def sarmal(g, gor):
    """180. boylamı geçen görünümde geometrinin ±360 kaydırılmış kopyalarını da döndür (Bering Boğazı, Fiji)."""
    out = [g]
    x0, _, x1, _ = gor.bounds
    if x0 < -180:
        out.append(translate(g, -360))
    if x1 > 180:
        out.append(translate(g, 360))
    return out


# ---------------------------------------------------------------- kamera (KODLA)
def kamera_sigdir(geo, hedef=ORTA, doluluk=0.80, zmin=2.2, zmax=13.6):
    """geo'nun sınır kutusunu ORTA bandın 'doluluk' oranına sığdıran merkez+zoom."""
    minx, miny, maxx, maxy = geo.bounds
    bw, bh = (hedef[2] - hedef[0]) * doluluk, (hedef[3] - hedef[1]) * doluluk
    z = zmax
    while z > zmin:
        x0, y0 = merc(minx, maxy, z)
        x1, y1 = merc(maxx, miny, z)
        if (x1 - x0) <= bw and (y1 - y0) <= bh:
            break
        z -= 0.05
    x0, y0 = merc(minx, maxy, z)
    x1, y1 = merc(maxx, miny, z)
    # ORTA bandın merkezi ekran merkezinin biraz üstünde: kamerayı kaydır
    ox = (hedef[0] + hedef[2]) / 2 - W / 2
    oy = (hedef[1] + hedef[3]) / 2 - H / 2
    lon, lat = merc_ters((x0 + x1) / 2 - ox, (y0 + y1) / 2 - oy, z)
    return (lon, lat, z)


def kamera_nokta(lon, lat, km):
    """Noktayı ORTA bandın merkezine koy, ekran genişliği ~km olsun."""
    derece_x = km / (111.0 * max(math.cos(math.radians(lat)), 0.2))
    g = box(lon - derece_x / 2, lat - 0.01, lon + derece_x / 2, lat + 0.01)
    return kamera_sigdir(g, doluluk=1.0)


def sinirla(kam):
    """Kamera dünyanın dışını göstermesin (üst/alt boşluk olmasın)."""
    lon, lat, z = kam
    z = max(z, math.log2(H / TS) + 0.05)
    X, Y = merc(lon, lat, z)
    s = TS * 2 ** z
    Y = min(max(Y, H / 2 - 520), s - H / 2 + 520)   # kutuplara yakin yerler ortalanabilsin
    lon2, lat2 = merc_ters(X, Y, z)
    return (lon, lat2, z)


def ara(k0, k1, t):
    t = t * t * (3 - 2 * t)
    # zoom logaritmik uzayda zaten doğrusal; merkez Mercator pikselinde ara
    z = k0[2] + (k1[2] - k0[2]) * t
    a = merc(k0[0], k0[1], 0); b = merc(k1[0], k1[1], 0)
    x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
    lon, lat = merc_ters(x, y, 0)
    return sinirla((lon, lat, z))


# ---------------------------------------------------------------- yazı yardımcıları
_fontlar = {}


def font(boy):
    if boy not in _fontlar:
        _fontlar[boy] = ImageFont.truetype(FONT, boy)
    return _fontlar[boy]


def satirla(metin, f, genislik, d):
    kelimeler, satirlar, s = metin.split(), [], ""
    for k in kelimeler:
        dene = (s + " " + k).strip()
        if d.textlength(dene, font=f) <= genislik:
            s = dene
        else:
            if s:
                satirlar.append(s)
            s = k
    if s:
        satirlar.append(s)
    return satirlar


def sigan_satirlar(metin, d, genislik, yukseklik, boy, minboy):
    while boy >= minboy:
        f = font(boy)
        sat = satirla(metin, f, genislik, d)
        if all(d.textlength(s, font=f) <= genislik for s in sat) and len(sat) * boy * 1.18 <= yukseklik:
            return f, sat
        boy -= 4
    kelime = metin.split()
    while len(kelime) > 2:
        kelime = kelime[:-1]
        f = font(minboy)
        sat = satirla(" ".join(kelime) + "…", f, genislik, d)
        if len(sat) * minboy * 1.18 <= yukseklik:
            return f, sat
    return font(minboy), [metin[:20]]


# ---------------------------------------------------------------- çözümleme + doğrulama
def sablondan_sahneler(konu):
    """SABİT ŞABLON: yapay zekâ sadece ülkeleri, (varsa) tek bir yer adını, cümleleri ve kartları verir.
    Sahne düzenini, kamerayı, iğneyi motor kurar:  dünya -> ülkeler -> [yer / ülkeler dönüşümlü] -> ülkeler."""
    U = konu.get("ulkeler") or []
    Y = konu.get("yer")
    C = [c for c in konu.get("cumleler", []) if str(c).strip()]
    if not C:
        raise Hata("cümle yok")
    if not U and not Y:
        raise Hata("ülke ya da yer yok")
    kart = {}
    for k in konu.get("kartlar", []) or []:
        if isinstance(k, dict) and "cumle" in k and k.get("metin"):
            kart[int(k["cumle"])] = str(k["metin"])[:18]
    n = len(C)
    sahneler = []
    for i, c in enumerate(C):
        if i == 0 and konu.get("acilis") == "dunya":
            s = {"gorunum": "dunya", "vurgu": list(U) if U else [Y]}
        elif i == 0:
            # ŞOK GİRİŞ: ilk karede tuhaflığın kendisi; uzaydan hızlı dalış (crash zoom)
            s = ({"vurgu": [Y] + list(U), "cerceve": [Y], "etiket": list(U), "_yer_sahnesi": True} if Y else {"vurgu": list(U), "_ulke_sahnesi": True})
            s["_giris"] = True
        elif i == n - 1 or i == 1:
            s = {"vurgu": list(U), "_ulke_sahnesi": True} if U else {"vurgu": [Y]}
        elif Y and i % 2 == 0:
            s = {"vurgu": [Y] + list(U), "cerceve": [Y], "etiket": list(U), "_yer_sahnesi": True}
        else:
            s = {"vurgu": list(U), "_ulke_sahnesi": True} if U else {"vurgu": [Y]}
            if not Y and U and i % 2 == 0:
                if len(U) > 1:
                    s["cerceve"] = [U[(i // 2 - 1) % len(U)]]   # sırayla tek ülkeye yakınlaş
                else:
                    s["gorunum"] = "bolge"                       # tek ülke: çevresiyle geniş görünüm
        s["soz"] = str(c).strip()
        if i in kart:
            s["kart"] = kart[i]
        sahneler.append(s)
    # yer sahnesi hiç yoksa (kısa video) ikinci sahneyi yer yap
    if Y and not any(s.get("_yer_sahnesi") for s in sahneler) and n >= 3:
        sahneler[1].update({"vurgu": [Y], "etiket": list(U), "_yer_sahnesi": True})
        sahneler[1].pop("_ulke_sahnesi", None)
    if konu.get("yer_km"):
        for s in sahneler:
            if s.get("_yer_sahnesi"):
                s["_en_az"] = float(konu["yer_km"]) / 111.0
    return {"kanca": konu.get("kanca") or C[0][:60], "sahneler": sahneler, "zamanlar": konu.get("zamanlar"),
            "yorum_sorusu": konu.get("yorum_sorusu"), "takip": konu.get("takip")}


def cozumle(konu, ulk):
    if konu.get("cumleler"):
        konu = sablondan_sahneler(konu)
    elif os.environ.get("MOTOR_SADECE_SABLON") == "1":
        raise Hata("eski 'sahneler' biçimi kapalı: Sahne Planlayıcı sabit şablonu (ulkeler/yer/cumleler/kartlar) kullanmalı")
    # birim düzeltmesi: cümle "square kilometers" diyorsa kart "km²" olsun
    for s in konu["sahneler"]:
        k = str(s.get("kart") or "")
        if k and re.search(r"square (kilomet|mile)", s.get("soz", ""), re.I) and re.search(r"\b(km|mi)$", k, re.I):
            s["kart"] = k + "²"
    """Yapay zekânın yazdığı adları (ülke, bölge, şehir, kasaba, köy, doğal yer) gerçek şekil ve koordinata çevirir.
    Bulunamayan yardımcı öğeler (etiket/çerçeve) atlanır ve uyarı yazılır; video durmaz."""
    if not konu.get("sahneler"):
        raise Hata("sahne yok")
    coz = Cozucu(ulk)
    uyarilar = []
    if not konu.get("kanca"):
        konu["kanca"] = konu["sahneler"][0]["soz"].split(".")[0][:60]
        uyarilar.append("kanca yoktu, ilk cümleden alındı")
    ipucu = None
    for s in konu["sahneler"]:
        for k in s.get("vurgu", []) + s.get("cerceve", []):
            ad = k.get("ulke") or k.get("kod") if isinstance(k, dict) else k
            if ad and coz.ulke(ad):
                ipucu = coz.ulke(ad); break
        if ipucu:
            break
    GENEL = {"border", "borders", "the border", "frontier", "here", "this place", "area", "zone", "region", "city", "capital"}
    for i, s in enumerate(konu["sahneler"]):
        if not s.get("soz"):
            raise Hata(f"sahne {i+1}: 'soz' (anlatım cümlesi) yok")
        ad_n = str(s.get("nokta_ad") or (s.get("nokta") if isinstance(s.get("nokta"), str) else "")).strip().lower()
        if ad_n in GENEL:
            # "Border", "Gulf" gibi genel adların gerçek bir yeri yok: iğne konmaz (uydurma yer gösterilmez)
            s.pop("nokta", None); s.pop("nokta_ad", None)
            uyarilar.append(f"sahne {i+1}: genel ad '{ad_n}' için iğne konmadı")
        for alan in ("vurgu", "etiket", "cerceve"):
            yeni = []
            for k in s.get(alan, []):
                r = coz.alan(k, ipucu)
                if r is None or r[0] is None or r[0].is_empty:
                    uyarilar.append(f"sahne {i+1}: '{k}' haritada bulunamadı, atlandı")
                    continue
                if r[2].startswith("nokta:"):
                    # şekli yok: alan gibi boyanmaz, iğne olur (aşırı yakınlaşma ve sahte şekil olmaz)
                    if not s.get("nokta") or isinstance(s.get("nokta"), (list, tuple)):
                        c = r[0].centroid
                        s["nokta"] = [c.x, c.y]; s["nokta_ad"] = r[1]; s.setdefault("km", 300)
                        s["_nokta_dogrulandi"] = True
                    continue
                yeni.append({"_geo": r[0], "_ad": r[1], "_id": r[2]})
            s[alan] = yeni
        n = s.get("nokta")
        if isinstance(n, str) or (n is None and s.get("nokta_ad") and s.get("gorunum") == "nokta"):
            ad = n if isinstance(n, str) else s["nokta_ad"]
            r = coz.nokta(ad, ipucu)
            if r:
                s["nokta"] = [r[0], r[1]]
                s.setdefault("nokta_ad", ad)
            else:
                s.pop("nokta", None)
                uyarilar.append(f"sahne {i+1}: nokta '{ad}' bulunamadı, iğnesiz gösterildi")
        elif isinstance(n, (list, tuple)) and not s.get("_nokta_dogrulandi"):
            lon, lat = n
            if not (-180 <= lon <= 180 and -85 <= lat <= 85):
                s.pop("nokta"); uyarilar.append(f"sahne {i+1}: geçersiz koordinat atlandı")
            elif s.get("nokta_ad"):
                # yapay zekâ koordinat yazdıysa adıyla doğrula: ad gerçek bir yerse onun koordinatı kullanılır,
                # ad haritada yoksa ("Open border", "ARC Caldas crisis") iğne KONMAZ — uydurma yer gösterilmez
                r = coz.nokta(s["nokta_ad"], ipucu)
                if r is None:
                    s.pop("nokta", None); s.pop("nokta_ad", None)
                    uyarilar.append(f"sahne {i+1}: iğne adı haritada yok, iğne konmadı")
                elif Point(lon, lat).distance(Point(r[0], r[1])) > 0.55:
                    s["nokta"] = [r[0], r[1]]
                    uyarilar.append(f"sahne {i+1}: '{s['nokta_ad']}' koordinatı düzeltildi")
            else:
                s.pop("nokta", None)
                uyarilar.append(f"sahne {i+1}: adsız koordinat doğrulanamadı, iğne konmadı")
        if not (s.get("vurgu") or s.get("cerceve") or s.get("etiket") or s.get("nokta") or s.get("gorunum") == "dunya" or s.get("rota")):
            s["_onceki_kamera"] = True
    # aynı yer video boyunca aynı renkte kalsın; vurgulanan yer adı kendiliğinden yazılsın
    renkler = {}
    for once_ulke in (True, False):
        for s in konu["sahneler"]:
            for v in s.get("vurgu", []):
                ulke_mi = ":" not in v["_id"]
                if ulke_mi == once_ulke:
                    v["_renk"] = renkler.setdefault(v["_id"], len(renkler))
    yer_geo = None
    for s in konu["sahneler"]:
        if s.get("_yer_sahnesi"):
            if s.get("vurgu"):
                yer_geo = s["vurgu"][0]["_geo"]
            elif s.get("nokta"):
                yer_geo = Point(s["nokta"]).buffer(0.05)
            if yer_geo is not None:
                break
    if yer_geo is not None:
        cevre = yer_geo.centroid.buffer(6.0)          # ~600 km: ülkeler yerin çevresinde gösterilir
        for s in konu["sahneler"]:
            if s.get("_ulke_sahnesi") and s.get("vurgu"):
                parca = unary_union([v["_geo"].intersection(cevre) for v in s["vurgu"]] + [yer_geo])
                s["_cerceve_geo"] = parca
    for s in konu["sahneler"]:
        if s.get("_yer_sahnesi") and s.get("vurgu") and not s.get("nokta"):
            y = s["vurgu"][0]
            bx0, by0, bx1, by1 = y["_geo"].bounds
            if (bx1 - bx0) < 0.6 and (by1 - by0) < 0.6:      # küçük yer: adı okunur kutuyla
                c = y["_geo"].representative_point()
                s["nokta"] = [c.x, c.y]; s["nokta_ad"] = y["_ad"]; s["_nokta_dogrulandi"] = True
                s["_sekil_kamerasi"] = not s.get("_en_az")
    for s in konu["sahneler"]:
        if s.get("gorunum") == "dunya":
            continue
        mevcut = {e["_id"] for e in s.get("etiket", [])}
        for v in s.get("vurgu", []):
            if s.get("nokta_ad") and str(s["nokta_ad"]).upper() == str(v["_ad"]).upper():
                continue            # adı zaten iğne kutusunda yazıyor: ikinci kez yazma
            if v["_id"] not in mevcut:
                s.setdefault("etiket", []).append({"_geo": v["_geo"], "_ad": v["_ad"], "_id": v["_id"]})
    if all(s.get("_onceki_kamera") for s in konu["sahneler"]):
        raise Hata("hiçbir sahnede haritada gösterilecek yer bulunamadı")
    return konu, uyarilar


_geo_bellek = {}


def ulke_geo(ulk, k):
    if isinstance(k, dict) and k.get("_geo") is not None:
        return k["_geo"]
    anahtar = json.dumps(k, sort_keys=True)
    if anahtar not in _geo_bellek:
        if isinstance(k, dict):
            _geo_bellek[anahtar] = ulk.parcalar(k["kod"], k.get("yakin"), k.get("km"))
        else:
            _geo_bellek[anahtar] = ulk.parcalar(k)
    return _geo_bellek[anahtar]


def ana_govde(g, derece=9.0):
    """Kamera için ülkenin ana gövdesi: en büyük parça + ona ~400 km yakın parçalar.
    (Hollanda'nın Karayip adaları, Fransa'nın Guyana'sı, ABD'nin Hawaii'si kamerayı okyanusa kaydırmasın.)"""
    parcalar = [p for p in getattr(g, "geoms", [g]) if isinstance(p, Polygon) and not p.is_empty]
    if len(parcalar) <= 1:
        return g
    en = max(parcalar, key=lambda p: p.area)
    return unary_union([p for p in parcalar if p is en or p.distance(en) <= derece])


# ---------------------------------------------------------------- sahne planı
def sahne_kamerasi(s, ulk, onceki_konu):
    if s.get("gorunum") == "dunya":
        if s.get("rota"):
            g = LineString(s["rota"])
            return kamera_sigdir(g, hedef=(40, int(H * 0.22), W - 40, int(H * 0.72)), doluluk=1.0, zmin=1.0)
        lon, lat = onceki_konu
        return sinirla((lon, lat, 3.3))
    if s.get("nokta") and s.get("gorunum") in ("nokta", None) and not s.get("_sekil_kamerasi"):
        return kamera_nokta(s["nokta"][0], s["nokta"][1], max(float(s.get("km", 250) or 250), 40) if not s.get("_en_az") else s["_en_az"] * 111.0)
    if s.get("_cerceve_geo") is not None:
        return kamera_sigdir(s["_cerceve_geo"], doluluk=0.80)
    hedefler = s.get("cerceve") or s.get("vurgu") or s.get("etiket")
    if not hedefler:
        raise Hata("sahnede kamera hedefi yok (cerceve/vurgu/etiket/nokta)")
    geo = unary_union([ana_govde(ulke_geo(ulk, k)) for k in hedefler])
    minx, miny, maxx, maxy = geo.bounds
    gercek_sekil = all(str((k.get("_id") if isinstance(k, dict) else "")).startswith(("yer:", "bolge:")) for k in hedefler)
    en_az = s.get("_en_az") or (0.06 if gercek_sekil else 1.1)
    if (maxx - minx) < en_az and (maxy - miny) < en_az:
        geo = unary_union([geo, geo.centroid.buffer(en_az / 2)])
    if s.get("nokta"):
        geo = unary_union([geo, Point(s["nokta"]).buffer(0.05)])
    komsu_var = any(k["_id"] not in [v["_id"] for v in s.get("vurgu", [])] for k in s.get("etiket", []))
    if s.get("gorunum") == "bolge":
        dol = 0.55
    elif komsu_var:
        dol = 0.62   # komşu etiketlerine yer kalsın
    else:
        dol = 0.85
    return kamera_sigdir(geo, doluluk=dol)


def zamanla(konu, ses_suresi):
    """Her sahneye süre ver. Ses varsa sözlerin harf sayısına göre böl."""
    sozler = [s["soz"] for s in konu["sahneler"]]
    if konu.get("zamanlar"):
        return konu["zamanlar"]
    harf = [max(len(x), 1) for x in sozler]
    if ses_suresi:
        toplam = ses_suresi
    else:
        toplam = sum(len(x.split()) for x in sozler) / 2.6 + 0.4 * len(sozler)
    zam, t = [], 0.0
    for h in harf:
        d = toplam * h / sum(harf)
        zam.append((t, t + d))
        t += d
    return zam


# ---------------------------------------------------------------- çizim
def ciz_kare(t, plan, ulk, konu, kontrol, sadece_karo=False):
    # hangi sahne?
    i = 0
    while i < len(plan) - 1 and t >= plan[i]["bas"] + (plan[i]["bit"] - plan[i]["bas"]):
        i += 1
    s = plan[i]
    yerel = t - s["bas"]
    gecis = min(1.1, (s["bit"] - s["bas"]) * 0.45)
    if i == 0 and s.get("_giris") and yerel < 1.1:
        k = s["kam"]; u = 1 - (1 - yerel / 1.1) ** 3          # ease-out
        kam = sinirla((k[0], k[1], k[2] - 5.0 * (1 - u)))
    elif yerel < gecis and i > 0:
        kam = ara(plan[i - 1]["kam_son"], s["kam"], yerel / gecis)
    else:
        oran = (yerel - (gecis if i > 0 else 0)) / max(s["bit"] - s["bas"], 0.1)
        k = s["kam"]
        kam = sinirla((k[0], k[1], k[2] + 0.12 * max(0.0, min(oran, 1.0))))   # yavaş itme
    img = arka_plan(kam)
    if sadece_karo:
        return None
    img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.22)
    P = ekrana(kam)
    gor = gorunen_alan(kam)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    zoom = kam[2]
    tol = 0.02 * 2 ** max(0, 6 - zoom)
    sade = ulk.sadelik(zoom)
    gx0, gy0, gx1, gy1 = gor.bounds
    # tüm sınırlar ince
    kaymalar = [0] + ([-360] if gx0 < -180 else []) + ([360] if gx1 > 180 else [])
    for kod, g0 in sade.items():
      for kay in kaymalar:
        bx0, by0, bx1, by1 = ulk.kutu[kod]
        if bx1 + kay < gx0 or bx0 + kay > gx1 or by1 < gy0 or by0 > gy1:
            continue
        g = translate(g0, kay) if kay else g0
        gg = g.intersection(gor)
        for p in getattr(gg, "geoms", [gg]):
            if isinstance(p, Polygon):
                c = list(p.exterior.coords)
                for j in range(len(c) - 1):
                    if abs(c[j][0]) > 179.9 and abs(c[j + 1][0]) > 179.9:
                        continue                               # 180. boylam kesim çizgisi çizilmez
                    d.line([P(*c[j]), P(*c[j + 1])], fill=(255, 255, 255, 110), width=2)
    # vurgu (konu): kırmızı dolgu + kalın beyaz kenar; sahneye girişte yavaşça belirir
    alfa = min(1.0, yerel / 0.5) if i == s.get("_vurgu_ilk", -1) else 1.0
    sirali = sorted(enumerate(s.get("vurgu", [])), key=lambda e: -ulke_geo(ulk, e[1]).area)  # büyük alt, küçük üst
    for vi, k in sirali:
        renk = VURGU_RENK[k.get("_renk", vi) % len(VURGU_RENK)]
        g = ulke_geo(ulk, k)
        gg = unary_union([x.intersection(gor) for x in sarmal(g, gor)]).simplify(tol / 2)
        katman = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dk = ImageDraw.Draw(katman)
        kaba = zoom >= 8.5 and ":" not in str(k.get("_id", "") if isinstance(k, dict) else "")   # yakında ülke sınırı kaba: hafif boya
        dolgu = 45 if kaba else 125
        for p in getattr(gg, "geoms", [gg]):
            if isinstance(p, Polygon) and not p.is_empty:
                dk.polygon([P(*c) for c in p.exterior.coords], fill=renk + (int(dolgu * alfa),))
                for delik in p.interiors:                       # iç delikler (örn. Lesotho) boyanmaz
                    dk.polygon([P(*c) for c in delik.coords], fill=(0, 0, 0, 0))
        for p in getattr(gg, "geoms", [gg]):
            if isinstance(p, Polygon) and not p.is_empty:
                for halka in [p.exterior] + list(p.interiors):
                    c = list(halka.coords)
                    for j in range(len(c) - 1):
                        if abs(c[j][0]) > 179.9 and abs(c[j + 1][0]) > 179.9:
                            continue                            # 180. boylam kesim çizgisi çizilmez
                        dk.line([P(*c[j]), P(*c[j + 1])], fill=(255, 255, 255, int((110 if kaba else 240) * alfa)), width=2 if kaba else 5)
        ov.alpha_composite(katman)
    # vurgu ekranda çok küçükse otomatik halka (konu kaybolmasın)
    if not s.get("nokta"):
        for k in s.get("vurgu", []):
            g = ulke_geo(ulk, k)
            minx, miny, maxx, maxy = g.bounds
            a = P(minx, maxy); b = P(maxx, miny)
            if (b[0] - a[0]) < 40 and (b[1] - a[1]) < 40:
                cx, cy = P(g.centroid.x, g.centroid.y)
                r = 30 * (1 + 0.15 * math.sin(yerel * 5))
                d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=SARI + (255,), width=6)
    # rota
    if s.get("rota"):
        r = [P(*c) for c in s["rota"]]
        oran = max(0.0, min(1.0, (yerel - 0.3) / max(s["bit"] - s["bas"] - 0.8, 0.5)))
        uz = sum(math.dist(r[j], r[j + 1]) for j in range(len(r) - 1)) * oran
        cizilen = [r[0]]
        for j in range(len(r) - 1):
            seg = math.dist(r[j], r[j + 1])
            if uz >= seg:
                cizilen.append(r[j + 1]); uz -= seg
            else:
                f = uz / seg if seg else 0
                cizilen.append((r[j][0] + (r[j + 1][0] - r[j][0]) * f, r[j][1] + (r[j + 1][1] - r[j][1]) * f))
                break
        if len(cizilen) > 1:
            d.line(cizilen, fill=(0, 0, 0, 160), width=14, joint="curve")
            d.line(cizilen, fill=SARI + (255,), width=8, joint="curve")
    img = Image.alpha_composite(img.convert("RGBA"), ov)
    d = ImageDraw.Draw(img)
    dolu = [UST_BANT, ALT_BANT]
    # bilgi kartı (büyük rakam)
    if s.get("kart"):
        pop = min(1.0, yerel / 0.25)
        f, sat = sigan_satirlar(s["kart"].upper(), d, W - 200, 260, int(120 * (0.85 + 0.15 * pop)), 60)
        top_h = len(sat) * f.size * 1.15
        y0 = ORTA[3] - top_h - 30
        for j, line in enumerate(sat):
            w = d.textlength(line, font=f)
            x0 = (W - w) / 2
            y = y0 + j * f.size * 1.15
            d.rounded_rectangle((x0 - 24, y - 8, x0 + w + 24, y + f.size + 14), 16, fill=(0, 0, 0, 200))
            d.text((x0, y), line, font=f, fill=SARI)
            dolu.append((x0 - 24, y - 8, x0 + w + 24, y + f.size + 14))
    # nokta + iğne
    if s.get("nokta"):
        x, y = P(*s["nokta"])
        nab = 1 + 0.15 * math.sin(yerel * 5)
        r = 26 * nab
        d.ellipse((x - r, y - r, x + r, y + r), outline=SARI + (255,), width=5)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=KIRMIZI + (255,), outline=(255, 255, 255, 255), width=3)
        if s.get("nokta_ad"):
            f = font(54)
            yaz = s["nokta_ad"].upper()
            w = d.textlength(yaz, font=f)
            kx = min(max(x - w / 2, 30), W - 30 - w)
            ky = y - 110
            kutu = (kx - 16, ky - 6, kx + w + 16, ky + 66)
            d.rounded_rectangle(kutu, 12, fill=(0, 0, 0, 190))
            d.text((kx, ky), yaz, font=f, fill=SARI)
            dolu.append(kutu)
            kontrol["etiketler"].append({"ad": yaz, "kutu": kutu, "sahne": i})
    # ülke etiketleri: poligonun İÇİNDE (polylabel), çakışırsa çizilmez
    for k in s.get("etiket", []):
        g = ulke_geo(ulk, k)
        ad_k = k["_ad"].upper()
        ekran_poly = []
        ga = gorunen_alan(kam, 0.0)
        gg = unary_union([x.intersection(ga) for x in sarmal(g, ga)])
        for p in getattr(gg, "geoms", [gg]):
            if isinstance(p, Polygon) and not p.is_empty:
                ekran_poly.append(Polygon([P(*c) for c in p.exterior.coords]))
        if not ekran_poly:
            continue
        serbest = box(40, UST_BANT[3] + 10, W - 40, ALT_BANT[1] - 10)
        for b in dolu[2:]:   # kart, iğne adı ve önceki etiketlerin kapladığı yerleri çıkar
            serbest = serbest.difference(box(b[0] - 8, b[1] - 8, b[2] + 8, b[3] + 8))
        kirpik = []
        for p in ekran_poly:
            q = p.buffer(0).intersection(serbest)
            kirpik += [x for x in getattr(q, "geoms", [q]) if isinstance(x, Polygon) and not x.is_empty]
        en = max(kirpik, key=lambda p: p.area) if kirpik else None
        if en is None or en.area < 140 * 60:
            # şekil yazı sığmayacak kadar küçük: adı şeklin hemen üstüne/altına kutulu yaz
            hedef = max(ekran_poly, key=lambda p: p.area)
            bx0, by0, bx1, by1 = hedef.bounds
            cx = (bx0 + bx1) / 2
            f = font(42); yaz = KISA_AD.get(ad_k, ad_k); w = d.textlength(yaz, font=f)
            cx = min(max(cx, 24 + w / 2), W - 24 - w / 2)
            konuldu = False
            for ky in (by0 - 70, by1 + 16):
                kutu = (cx - w / 2 - 12, ky - 4, cx + w / 2 + 12, ky + 56)
                if kutu[1] < UST_BANT[3] or kutu[3] > ALT_BANT[1] or any(kesisir(kutu, b) for b in dolu):
                    continue
                d.rounded_rectangle(kutu, 10, fill=(0, 0, 0, 185))
                d.text((cx - w / 2, ky), yaz, font=f, fill=(255, 255, 255))
                dolu.append(kutu); konuldu = True
                kontrol["etiketler"].append({"ad": yaz, "kutu": kutu, "sahne": i})
                break
            if not konuldu:
                (yerel > gecis + 0.2) and kontrol["atlanan_etiket"].append(ad_k)
            continue
        lp = polylabel(en, tolerance=4)
        yaz = KISA_AD.get(ad_k, ad_k)
        boy = 44
        f = font(boy)
        w = d.textlength(yaz, font=f)
        cx = min(max(lp.x, 24 + w / 2), W - 24 - w / 2)          # ekran dışına taşmasın
        kutu = (cx - w / 2 - 6, lp.y - boy / 2 - 4, cx + w / 2 + 6, lp.y + boy / 2 + 8)
        if not en.contains(Point(lp.x, lp.y)) or not en.buffer(8).contains(box(*kutu).buffer(-max(0, (kutu[2]-kutu[0])/2 - 4))):
            pass
        if any(kesisir(kutu, b) for b in dolu):
            (yerel > gecis + 0.2) and kontrol["atlanan_etiket"].append(yaz)
            continue
        d.text((kutu[0] + 6, kutu[1] + 2), yaz, font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
        dolu.append(kutu)
        kontrol["etiketler"].append({"ad": yaz, "kutu": kutu, "icinde": en.contains(Point(lp.x, lp.y)), "sahne": i})
    # kapanış: yorum sorusu (izleyiciyi yoruma çağırır) + takip çağrısı
    son = plan[-1]["bit"]
    if konu.get("yorum_sorusu") and t > son - 2.6:
        a = min(1.0, (t - (son - 2.6)) / 0.25)
        f, sat = sigan_satirlar(konu["yorum_sorusu"].upper(), d, W - 180, 300, 84, 48)
        hh = len(sat) * f.size * 1.18 + 120
        y0 = int(H * 0.40 - hh / 2)
        d.rounded_rectangle((60, y0 - 30, W - 60, y0 + hh), 28, fill=(0, 0, 0, int(215 * a)), outline=SARI + (int(255 * a),), width=5)
        y = y0
        for line in sat:
            w = d.textlength(line, font=f); d.text(((W - w) / 2, y), line, font=f, fill=(255, 255, 255, int(255 * a))); y += f.size * 1.18
        f2 = font(50); alt = "COMMENT YOUR ANSWER"
        w = d.textlength(alt, font=f2); d.text(((W - w) / 2, y + 22), alt, font=f2, fill=SARI + (int(255 * a),))
    if konu.get("takip") and t > son - 2.6:
        f3 = font(46); m = konu["takip"].upper(); w = d.textlength(m, font=f3)
        d.rounded_rectangle(((W - w) / 2 - 24, 1300, (W + w) / 2 + 24, 1366), 14, fill=(220, 30, 40, 230))
        d.text(((W - w) / 2, 1304), m, font=f3, fill=(255, 255, 255))
    # kanca: ilk sahnede tam, sonra küçük başlık olarak kalır
    kanca = konu["kanca"].upper()
    if i == 0:
        f, sat = sigan_satirlar(kanca, d, W - 140, UST_BANT[3] - 150, 104, 56)
    else:
        f, sat = sigan_satirlar(kanca, d, W - 160, 140, 58, 36)
    y = 150
    for line in sat:
        w = d.textlength(line, font=f)
        d.rounded_rectangle(((W - w) / 2 - 26, y - 10, (W + w) / 2 + 26, y + f.size + 16), 18, fill=(0, 0, 0, 185))
        d.text(((W - w) / 2, y), line, font=f, fill=SARI if i == 0 else (255, 255, 255))
        y += f.size * 1.25
    kontrol["kanca_alt"] = max(kontrol.get("kanca_alt", 0), y)
    # altyazı: o anki cümle, 4 kelimelik parçalar, aktif kelime sarı
    altyazi(d, s, yerel)
    # kaynak notu
    d.text((28, H - 46), KAYNAK, font=font(22), fill=(255, 255, 255, 150))
    return img.convert("RGB")


def kesisir(a, b):
    return not (a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3])


def altyazi(d, s, yerel):
    kelimeler = s["soz"].split()
    sure = s["bit"] - s["bas"]
    harf = [len(k) + 1 for k in kelimeler]
    top = sum(harf)
    t, bas = 0.0, []
    for h in harf:
        bas.append(t); t += sure * h / top
    aktif = max(j for j in range(len(kelimeler)) if bas[j] <= yerel) if yerel >= 0 else 0
    parca = aktif // 4
    grup = kelimeler[parca * 4: parca * 4 + 4]
    f = font(84)
    metin = " ".join(grup).upper()
    while d.textlength(metin, font=f) > W - 120 and f.size > 50:
        f = font(f.size - 4)
    w = d.textlength(metin, font=f)
    x = (W - w) / 2
    y = int(H * 0.76)
    for j, k in enumerate(grup):
        kk = k.upper()
        renk = SARI if parca * 4 + j == aktif else (255, 255, 255)
        d.text((x, y), kk, font=f, fill=renk, stroke_width=7, stroke_fill=(0, 0, 0))
        x += d.textlength(kk + " ", font=f)


# ---------------------------------------------------------------- ses
def sure_olc(yol):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", yol],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def whoosh_izi(anlar, sure, cikti):
    """Sahne geçişlerine kısa 'whoosh' (sentetik, telifsiz)."""
    import numpy as np, wave
    sr = 48000; n = int(0.5 * sr)
    rng = np.random.default_rng(7)
    g = rng.standard_normal(n)
    # süpürülen bant geçiren benzeri: hareketli ortalama genişliği zamanla azalır
    out = np.zeros(n); pencere = np.linspace(40, 4, n).astype(int)
    cs = np.cumsum(np.insert(g, 0, 0))
    for k in range(n):
        w = pencere[k]; a = max(0, k - w); out[k] = (cs[k + 1] - cs[a]) / (k + 1 - a)
    zarf = np.sin(np.linspace(0, np.pi, n)) ** 2
    ses = out * zarf; ses = ses / (np.abs(ses).max() + 1e-9) * 0.5
    iz = np.zeros(int(sure * sr) + n)
    for t0 in anlar:
        b = int(max(0, t0 - 0.18) * sr); iz[b:b + n] += ses
    iz = np.clip(iz[: int(sure * sr)], -1, 1)
    with wave.open(cikti, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((iz * 32767).astype("<i2").tobytes())


def ses_karis(anlatim, muzik, sure, cikti, efekt=None):
    if anlatim and efekt:
        karisik = cikti + ".fx.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", anlatim, "-i", efekt, "-filter_complex",
                        f"[0:a]apad,atrim=0:{sure:.2f}[v];[1:a]volume=0.55[e];[v][e]amix=inputs=2:duration=first:normalize=0[o]",
                        "-map", "[o]", "-ar", "48000", karisik], check=True)
        anlatim = karisik
    if not anlatim and not muzik:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                        "-t", f"{sure:.2f}", cikti], check=True)
        return
    girdiler, filtre = [], []
    if anlatim:
        girdiler += ["-i", anlatim]
    if muzik:
        girdiler += ["-stream_loop", "-1", "-i", muzik]
    if anlatim and muzik:
        filtre = (f"[1:a]volume=0.12,atrim=0:{sure:.2f}[m];[0:a]apad,atrim=0:{sure:.2f}[v];"
                  f"[v][m]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-14:TP=-1.5:LRA=11[o]")
    elif anlatim:
        filtre = f"[0:a]apad,atrim=0:{sure:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[o]"
    else:
        filtre = f"[0:a]volume=0.3,atrim=0:{sure:.2f}[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *girdiler, "-filter_complex", filtre, "-map", "[o]",
                    "-ar", "48000", cikti], check=True)


# ---------------------------------------------------------------- ana akış
def uret(konu, cikti, ses=None, muzik=None, kare_dizini=None):
    ulk = Ulkeler()
    konu, cozum_uyarilari = cozumle(konu, ulk)
    ses_suresi = sure_olc(ses) if ses else None
    zam = zamanla(konu, ses_suresi)
    # konu merkezi (dünya görünümü için)
    ilk = next((s for s in konu["sahneler"] if s.get("vurgu") or s.get("nokta")), konu["sahneler"][0])
    if ilk.get("nokta"):
        merkez = tuple(ilk["nokta"])
    else:
        c = unary_union([ana_govde(ulke_geo(ulk, k)) for k in ilk["vurgu"]]).centroid
        merkez = (c.x, c.y)
    plan = []
    for s, (b, e) in zip(konu["sahneler"], zam):
        p = dict(s)
        p["bas"], p["bit"] = b, e
        if s.get("_onceki_kamera"):
            p["kam"] = plan[-1]["kam_son"] if plan else sinirla((merkez[0], merkez[1], 3.3))
        else:
            p["kam"] = sinirla(sahne_kamerasi(s, ulk, merkez))
        p["kam_son"] = (p["kam"][0], p["kam"][1], p["kam"][2] + 0.12)
        plan.append(p)
    toplam = zam[-1][1] + 0.6
    kontrol = {"etiketler": [], "atlanan_etiket": []}
    gecici = kare_dizini or tempfile.mkdtemp(prefix="kare_")
    os.makedirs(gecici, exist_ok=True)
    n = int(toplam * FPS)
    is_sayisi = max(1, min(int(os.environ.get("MOTOR_IS", "0")) or (os.cpu_count() or 2) // 2, 6))
    # önce tüm karoları indir (paralel çizimde aynı karoyu iki kez indirmesin)
    for fi in range(0, n, 3):
        ciz_kare(min(fi / FPS, zam[-1][1] - 0.01), plan, ulk, konu, kontrol, sadece_karo=True)
    if is_sayisi == 1:
        for fi in range(n):
            _kaydet((fi, min(fi / FPS, zam[-1][1] - 0.01), gecici), plan, ulk, konu, kontrol)
    else:
        import multiprocessing as mp
        isler = [(fi, min(fi / FPS, zam[-1][1] - 0.01), gecici) for fi in range(n)]
        with mp.get_context("spawn").Pool(is_sayisi, initializer=_isci_bas, initargs=(plan, konu)) as havuz:
            for j, k in enumerate(havuz.imap_unordered(_isci_kare, isler, chunksize=8)):
                kontrol["etiketler"] += k["etiketler"]; kontrol["atlanan_etiket"] += k["atlanan_etiket"]
                if j % 120 == 0:
                    print(f"kare {j}/{n}", flush=True)
    sesdosya = os.path.join(gecici, "ses.m4a")
    efekt = None
    if ses:
        efekt = os.path.join(gecici, "whoosh.wav")
        whoosh_izi([0.0] + [p["bas"] for p in plan[1:] if not p.get("_onceki_kamera")], toplam, efekt)
    ses_karis(ses, muzik, toplam, sesdosya, efekt)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(gecici, "%05d.jpg"),
                    "-i", sesdosya, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", cikti], check=True)
    rapor = kalite_kontrol(plan, ulk, kontrol, toplam, cikti, cozum_uyarilari)
    if not kare_dizini:
        shutil.rmtree(gecici, ignore_errors=True)
    return rapor


_ISCI = {}


def _isci_bas(plan, konu):
    _ISCI["ulk"] = Ulkeler(); _ISCI["plan"] = plan; _ISCI["konu"] = konu


def _isci_kare(is_):
    k = {"etiketler": [], "atlanan_etiket": []}
    _kaydet(is_, _ISCI["plan"], _ISCI["ulk"], _ISCI["konu"], k)
    return k


def _kaydet(is_, plan, ulk, konu, kontrol):
    fi, t, dizin = is_
    ciz_kare(t, plan, ulk, konu, kontrol).save(os.path.join(dizin, f"{fi:05d}.jpg"), quality=90)


def kalite_kontrol(plan, ulk, kontrol, toplam, cikti, on_uyarilar=()):
    sorunlar = []
    for i, s in enumerate(plan):
        P = ekrana(s["kam"])
        for k in s.get("vurgu", []):
            g = ana_govde(ulke_geo(ulk, k))
            minx, miny, maxx, maxy = g.bounds
            x0, y0 = P(minx, maxy); x1, y1 = P(maxx, miny)
            if s.get("gorunum") not in ("dunya", "bolge") and not s.get("nokta") and s.get("_cerceve_geo") is None and not s.get("cerceve") and (y0 < ORTA[1] - 40 or y1 > ORTA[3] + 40):
                sorunlar.append(f"sahne {i+1}: konu yazı bandına taşıyor")
        if s.get("nokta"):
            x, y = P(*s["nokta"])
            if not (ORTA[0] <= x <= ORTA[2] and ORTA[1] - 20 <= y <= ORTA[3] + 20):
                sorunlar.append(f"sahne {i+1}: nokta orta bantta değil")
    for e in kontrol["etiketler"]:
        if e.get("icinde") is False:
            sorunlar.append(f"etiket ülkesinin dışında: {e['ad']}")
    if not (15 <= toplam <= 62):
        sorunlar.append(f"süre {toplam:.1f} sn (15–60 olmalı)")
    uyarilar = list(on_uyarilar) + [f"etiket gösterilemedi (yer yok): {a}" for a in sorted(set(kontrol["atlanan_etiket"]))]
    rapor = {"uyarilar": uyarilar, "video": cikti, "sure": round(toplam, 2), "sorunlar": sorunlar,
             "atlanan_etiketler": sorted(set(kontrol["atlanan_etiket"])), "durum": "TAMAM" if not sorunlar else "HATA"}
    with open(os.path.splitext(cikti)[0] + "_rapor.json", "w", encoding="utf-8") as f:
        json.dump(rapor, f, ensure_ascii=False, indent=1)
    return rapor


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("konu"); ap.add_argument("cikti")
    ap.add_argument("--ses"); ap.add_argument("--muzik"); ap.add_argument("--kareler")
    a = ap.parse_args()
    try:
        konu = json.load(open(a.konu, encoding="utf-8"))
        r = uret(konu, a.cikti, a.ses, a.muzik, a.kareler)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        sys.exit(0 if r["durum"] == "TAMAM" else 2)
    except Hata as e:
        print("HATA:", e, file=sys.stderr)
        sys.exit(3)
