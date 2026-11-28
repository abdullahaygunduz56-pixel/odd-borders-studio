"""The Odd Borders — UZUN VİDEO (16:9) motoru.
Girdi: bolum.json  {"sahneler":[{tip: kart|harita|foto, ...}], "hiz": "-8%", "crf": 23}
  kart  : {"tip":"kart","no":"#3","baslik":"BAARLE","alt":"The town with 22 pieces of Belgium","sure":2.4}
  harita: {"tip":"harita","soz":"...","vurgu":["Belgium","Netherlands",{"yer":"Baarle-Hertog","ulke":"Belgium"}],
           "cerceve":[...] (isteğe bağlı), "km":40 (isteğe bağlı), "doluluk":0.85,
           "sayac":{"hedef":"<vurgu adı>","son":22,"etiket":"pieces"}, "kart":"1843", "etiket":[...] (yoksa vurgulananlar)}
  foto  : {"tip":"foto","soz":"...","dosya":"foto/esik.jpg","yazi":"Baarle, Belgium","yon":"in|out|sol|sag","kredi":"Photo: X, CC BY-SA 4.0"}
  Foto yolları bolum.json'un bulunduğu klasöre göredir.
Kullanım: MOTOR_IS=4 python uzun.py bolum.json cikti.mp4
"""
import asyncio, json, math, os, subprocess, sys, tempfile, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from shapely.geometry import Polygon, box
from shapely.ops import unary_union, polylabel
from shapely.affinity import translate

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, "motor"))
import motor  # noqa: E402
from yerler import Cozucu  # noqa: E402

W, H, FPS = 1920, 1080, 30
motor.W, motor.H = W, H            # arka_plan / ekrana 16:9 çalışsın
SARI = motor.SARI
RENK = motor.VURGU_RENK
GECIS = 0.4                        # sahneler arası çapraz geçiş (sn)


def font(n): return motor.font(n)


def sinirla(k):
    lon, lat, z = k
    z = max(z, math.log2(H / 256) + 0.05)
    X, Y = motor.merc(lon, lat, z); s = 256 * 2 ** z
    pay = 0 if z < 4 else 200   # dünya görünümünde üstte siyah bant olmasın
    Y = min(max(Y, H / 2 - pay), s - H / 2 + pay)
    return (lon, motor.merc_ters(X, Y, z)[1], z)


async def seslendir(metin, ses, yol, hiz):
    import edge_tts
    for k in range(5):
        try:
            await edge_tts.Communicate(metin, ses, proxy=os.environ.get("HTTPS_PROXY") or None, rate=hiz).save(yol)
            if os.path.getsize(yol) > 1000:
                return
        except Exception as e:  # ağ hatası: tekrar dene
            print("TTS tekrar", k, e)
        await asyncio.sleep(2 + 2 * k)
    raise RuntimeError("ses üretilemedi: " + metin[:40])


def sure(yol):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", yol]))


# ------------------------------------------------------------------ hazırlık
def hazirla(bolum, tmp):
    ulk = ulk_cache(); coz = Cozucu(ulk)
    renkler = {}
    for s in bolum["sahneler"]:
        if s["tip"] != "harita":
            continue
        for alan in ("vurgu", "cerceve", "etiket"):
            out = []
            for k in s.get(alan, []):
                r = coz.alan(k)
                if r is None:
                    print("UYARI bulunamadı:", k); continue
                out.append({"geo": r[0], "ad": (k.get("ad") if isinstance(k, dict) and k.get("ad") else r[1]).upper(), "id": r[2]})
            s["_" + alan] = out
        for v in s["_vurgu"]:
            v["renk"] = RENK[renkler.setdefault(v["id"], len(renkler)) % len(RENK)]
        if not s.get("etiket"):
            s["_etiket"] = s["_vurgu"]
        hedef = s.get("_cerceve") or s["_vurgu"]
        g = unary_union([motor.ana_govde(h["geo"]) for h in hedef])
        if s.get("km"):
            c = g.centroid; d = s["km"] / 111.0
            g = box(c.x - d / 2, c.y - d / 4, c.x + d / 2, c.y + d / 4)
        s["_kam"] = sinirla(motor.kamera_sigdir(g, hedef=(140, 120, W - 140, H - 200), doluluk=s.get("doluluk", 0.85), zmin=1.0))
    # seslendirme
    zam = []; t = 0.0; parcalar = []
    bos = os.path.join(tmp, "bos.wav")

    def sessiz(sn, yol):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{sn:.3f}", yol], check=True)
    sessiz(0.25, bos)
    for i, s in enumerate(bolum["sahneler"]):
        if s.get("soz"):
            p = os.path.join(tmp, f"{i}.mp3")
            asyncio.run(seslendir(s["soz"], bolum.get("ses", "en-US-AndrewNeural"), p, bolum.get("hiz", "-4%")))
            q = os.path.join(tmp, f"{i}.wav")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-af",
                            "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                            "-ar", "48000", "-ac", "1", q], check=True)
            d = sure(q); parcalar += [q, bos]; zam.append((t, t + d + 0.25)); t += d + 0.25
        else:
            d = float(s.get("sure", 2.4)); q = os.path.join(tmp, f"{i}_s.wav"); sessiz(d, q)
            parcalar.append(q); zam.append((t, t + d)); t += d
    with open(os.path.join(tmp, "l.txt"), "w") as f:
        for q in parcalar:
            f.write(f"file '{q}'\n")
    anlatim = os.path.join(tmp, "anlatim.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-c", "copy", anlatim], check=True)
    return zam, anlatim, t


# ------------------------------------------------------------------ çizimler
_foto = {}
_ulk = {}


def ulk_cache():
    if "u" not in _ulk:
        _ulk["u"] = motor.Ulkeler()
    return _ulk["u"]


def foto_hazirla(yol):
    """Fotoğrafı 16:9 tuvale yerleştir: oran tutmuyorsa arkası bulanık kopya. %12 pay bırak (Ken Burns için)."""
    if yol in _foto:
        return _foto[yol]
    im = ImageOps.exif_transpose(Image.open(yol)).convert("RGB")
    BW, BH = int(W * 1.12), int(H * 1.12)
    arka = ImageOps.fit(im, (BW, BH), Image.LANCZOS).filter(ImageFilter.GaussianBlur(30)).point(lambda v: v * 0.55)
    oran = im.width / im.height
    if abs(oran - W / H) < 0.25:
        on = ImageOps.fit(im, (BW, BH), Image.LANCZOS)
        arka.paste(on, (0, 0))
    else:
        k = min(BW / im.width, BH / im.height)
        on = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        arka.paste(on, ((BW - on.width) // 2, (BH - on.height) // 2))
    _foto[yol] = arka
    return arka


def foto_kare(s, u):
    tuval = foto_hazirla(s["_yol"])
    BW, BH = tuval.size
    yon = s.get("yon", "in")
    if yon == "in":
        z = 1.0 + 0.12 * u; cx, cy = 0.5, 0.5
    elif yon == "out":
        z = 1.12 - 0.12 * u; cx, cy = 0.5, 0.5
    elif yon == "sol":
        z = 1.12; cx, cy = 0.56 - 0.12 * u, 0.5
    else:
        z = 1.12; cx, cy = 0.44 + 0.12 * u, 0.5
    gw, gh = BW / z, BH / z
    x0 = min(max(cx * BW - gw / 2, 0), BW - gw); y0 = min(max(cy * BH - gh / 2, 0), BH - gh)
    img = tuval.crop((int(x0), int(y0), int(x0 + gw), int(y0 + gh))).resize((W, H), Image.BILINEAR).convert("RGBA")
    d = ImageDraw.Draw(img)
    if s.get("yazi"):
        f = font(40); w = d.textlength(s["yazi"], font=f)
        d.rounded_rectangle((50, 50, 50 + w + 40, 50 + 66), 12, fill=(0, 0, 0, 175))
        d.rectangle((50, 50, 58, 116), fill=SARI + (255,))
        d.text((74, 56), s["yazi"], font=f, fill=(255, 255, 255))
    if s.get("kredi"):
        f = font(20); w = d.textlength(s["kredi"], font=f)
        d.rectangle((W - w - 30, H - 36, W, H), fill=(0, 0, 0, 120))
        d.text((W - w - 18, H - 32), s["kredi"], font=f, fill=(230, 230, 230))
    return img


def harita_kare(s, u, zam_i):
    k = s["_kam"]
    kam = sinirla((k[0], k[1], k[2] + 0.18 * u))
    img = motor.arka_plan(kam)
    img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.18).convert("RGBA")
    gor = motor.gorunen_alan(kam)
    X0, Y0 = motor.merc(kam[0], kam[1], kam[2])

    def P(lon, lat):   # sarmasız izdüşüm; 180. boylam kopyalarla çözülür
        x, y = motor.merc(lon, lat, kam[2]); return (x - X0 + W / 2, y - Y0 + H / 2)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    sade = ulk_cache().sadelik(kam[2])
    gb = gor.bounds
    for kod, g in sade.items():
        bx = ulk_cache().kutu[kod]
        for dx in (0, -360, 360):
            if dx and not ((dx < 0 and gb[0] < -180) or (dx > 0 and gb[2] > 180)):
                continue
            if bx[2] + dx < gb[0] or bx[0] + dx > gb[2] or bx[3] < gb[1] or bx[1] > gb[3]:
                continue
            gg = (translate(g, dx) if dx else g).intersection(gor)
            for p in getattr(gg, "geoms", [gg]):
                if isinstance(p, Polygon):
                    d.line([P(*c) for c in p.exterior.coords], fill=(255, 255, 255, 100), width=2)
    sayac = s.get("sayac")
    for v in sorted(s["_vurgu"], key=lambda v: -v["geo"].area):
        kaba = kam[2] >= 8.5 and ":" not in v["id"]
        dolgu = 45 if kaba else 130
        parcalar = [p for p in getattr(v["geo"], "geoms", [v["geo"]]) if isinstance(p, Polygon)]
        if sayac and v["ad"] == str(sayac["hedef"]).upper():
            parcalar.sort(key=lambda p: (-p.centroid.y, p.centroid.x))
            n = max(1, int(round(len(parcalar) * min(1.0, u / 0.75))))
            parcalar = parcalar[:n]
        katman = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dk = ImageDraw.Draw(katman)
        for p in [kk for pr in parcalar for kk in motor.sarmal(pr, gor)]:
            q = p.intersection(gor)
            for pp in getattr(q, "geoms", [q]):
                if isinstance(pp, Polygon) and not pp.is_empty:
                    pts = [P(*c) for c in pp.exterior.coords]
                    dk.polygon(pts, fill=v["renk"] + (dolgu,))
                    for delik in pp.interiors:
                        dk.polygon([P(*c) for c in delik.coords], fill=(0, 0, 0, 0))
                    c = list(pp.exterior.coords)
                    for j in range(len(c) - 1):
                        if abs(c[j][0]) > 179.9 and abs(c[j + 1][0]) > 179.9:
                            continue
                        dk.line([P(*c[j]), P(*c[j + 1])], fill=(255, 255, 255, 110 if kaba else 235), width=2 if kaba else 4)
        ov.alpha_composite(katman)
        # ekranda çok küçükse halka
        bx = v["geo"].bounds; a = P(bx[0], bx[3]); b = P(bx[2], bx[1])
        if (b[0] - a[0]) < 40 and (b[1] - a[1]) < 40:
            cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; r = 34 * (1 + 0.12 * math.sin(u * 12))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=SARI + (255,), width=6)
    img = Image.alpha_composite(img, ov); d = ImageDraw.Draw(img)
    dolu = [(0, H - 230, W, H)]
    if s.get("kart") and not s.get("sayac"):
        dolu.append((W / 2 - 420, H - 440, W / 2 + 420, H - 250))   # kart alanına etiket koyma
    if s.get("sayac"):
        dolu.append((W - 900, 60, W, 240))
    f = font(52)
    g0 = motor.gorunen_alan(kam, 0.0)
    for e in s["_etiket"]:
        polys = []
        for gs in motor.sarmal(e["geo"], g0):
            g = gs.intersection(g0)
            polys += [Polygon([P(*c) for c in p.exterior.coords]) for p in getattr(g, "geoms", [g]) if isinstance(p, Polygon) and not p.is_empty]
        if not polys:
            continue
        en = max(polys, key=lambda p: p.area).buffer(0)
        if en.is_empty:
            continue
        if en.area > 160 * 60:
            lp = polylabel(en, 4); x, y = lp.x, lp.y
        else:
            bx = en.bounds; x, y = (bx[0] + bx[2]) / 2, bx[1] - 40
        w = d.textlength(e["ad"], font=f); x = min(max(x, 30 + w / 2), W - 30 - w / 2); y = min(max(y, 60), H - 260)
        kutu = (x - w / 2 - 8, y - 30, x + w / 2 + 8, y + 34)
        if any(not (kutu[2] < b[0] or kutu[0] > b[2] or kutu[3] < b[1] or kutu[1] > b[3]) for b in dolu):
            continue
        d.text((x - w / 2, y - 28), e["ad"], font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0)); dolu.append(kutu)
    if sayac:
        n = int(round(sayac["son"] * min(1.0, u / 0.75)))
        m = f"{n} {sayac.get('etiket', '')}".upper(); fk = font(120); w = d.textlength(m, font=fk)
        d.rounded_rectangle((W - w - 110, 70, W - 50, 230), 22, fill=(0, 0, 0, 200)); d.text((W - w - 80, 78), m, font=fk, fill=SARI)
    elif s.get("kart"):
        pop = min(1.0, u * 6)
        fk = font(int(130 * (0.7 + 0.3 * pop))); m = str(s["kart"]).upper(); w = d.textlength(m, font=fk)
        d.rounded_rectangle((W / 2 - w / 2 - 40, H - 430, W / 2 + w / 2 + 40, H - 260), 24, fill=(0, 0, 0, 205))
        d.text((W / 2 - w / 2, H - 425), m, font=fk, fill=SARI)
    d.text((W - 640, H - 34), motor.KAYNAK + " · OSM", font=font(20), fill=(230, 230, 230, 170))
    return img


def kart_kare(s, u, zemin):
    img = zemin.copy().convert("RGBA"); d = ImageDraw.Draw(img)
    a = min(1.0, u / 0.25)
    fno = font(220); w = d.textlength(s["no"], font=fno)
    d.text(((W - w) / 2, 210 - 30 * (1 - a)), s["no"], font=fno, fill=SARI + (int(255 * a),))
    fb = font(110); m = s.get("baslik", "").upper(); w = d.textlength(m, font=fb)
    if w > W - 160:
        fb = font(int(110 * (W - 160) / w)); w = d.textlength(m, font=fb)
    d.text(((W - w) / 2, 520), m, font=fb, fill=(255, 255, 255, int(255 * a)))
    if s.get("alt"):
        fa = font(52); m = s["alt"].upper(); w = d.textlength(m, font=fa)
        d.text(((W - w) / 2, 680), m, font=fa, fill=(220, 220, 220, int(255 * min(1, max(0, (u - 0.15) / 0.25)))))
    return img


def altyazi(img, s, yerel, sn):
    """Konuşmayı 7 kelimelik parçalara böl, süreye orantılı göster; bir kelimeyi sarı vurgula."""
    if not s.get("soz"):
        return img
    kel = s["soz"].split()
    parca = [kel[i:i + 7] for i in range(0, len(kel), 7)]
    toplam = sum(len(p) for p in parca)
    konus = max(sn - 0.25, 0.3)
    t = 0.0; secili = parca[-1]
    for p in parca:
        t += konus * len(p) / toplam
        if yerel < t:
            secili = p; break
    d = ImageDraw.Draw(img); f = font(60)
    satir = " ".join(secili); w = d.textlength(satir, font=f)
    x = (W - w) / 2; y = H - 160
    vurgu = max(range(len(secili)), key=lambda j: len(secili[j].strip(",.?!")))
    for j, k in enumerate(secili):
        renk = SARI if j == vurgu else (255, 255, 255)
        d.text((x, y), k, font=f, fill=renk, stroke_width=6, stroke_fill=(0, 0, 0))
        x += d.textlength(k + " ", font=f)
    return img


def muzik_yatagi(sn, yol):
    """Telifsiz sentetik müzik yatağı: yavaş değişen akor pad'i."""
    sr = 48000; n = int(sn * sr); t = np.arange(n) / sr
    akorlar = [(110.0, 130.81, 164.81), (98.0, 123.47, 146.83), (87.31, 110.0, 130.81), (98.0, 123.47, 164.81)]
    out = np.zeros(n)
    blok = 8.0
    for i, ak in enumerate(akorlar * int(sn / (blok * len(akorlar)) + 2)):
        b0 = int(i * blok * sr)
        if b0 >= n:
            break
        b1 = min(n, int((i + 1) * blok * sr + sr))
        tt = t[b0:b1] - t[b0]
        zarf = np.minimum(1, tt / 1.5) * np.minimum(1, (tt[-1] - tt + 1e-9) / 1.5)
        for fr in ak:
            out[b0:b1] += zarf * (np.sin(2 * np.pi * fr * tt) + 0.3 * np.sin(2 * np.pi * fr * 2 * tt)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.1 * tt))
    out = out / (np.abs(out).max() + 1e-9) * 0.5
    import wave
    with wave.open(yol, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((out * 32767).astype("<i2").tobytes())


# ------------------------------------------------------------------ üretim
_KARE = {}


def _kare_cagir(fi):
    return _KARE["f"](fi)


def uret_uzun(bolum, cikti):
    tmp = tempfile.mkdtemp(prefix="uzun_")
    taban = os.path.dirname(os.path.abspath(bolum["_yol"]))
    for s in bolum["sahneler"]:
        if s["tip"] == "foto":
            s["_yol"] = os.path.join(taban, s["dosya"])
            if not os.path.exists(s["_yol"]):
                raise SystemExit("foto yok: " + s["_yol"])
    zam, anlatim, toplam = hazirla(bolum, tmp)
    sah = bolum["sahneler"]
    # kart zemini: koyu bulanık dünya
    zemin = motor.arka_plan(sinirla((10, 30, 2.2))).filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * 0.35)

    def ciz(i, yerel):
        s = sah[i]; sn = zam[i][1] - zam[i][0]; u = min(1.0, max(0.0, yerel / max(sn, 0.1)))
        if s["tip"] == "kart":
            img = kart_kare(s, u, zemin)
        elif s["tip"] == "foto":
            img = foto_kare(s, u)
        else:
            img = harita_kare(s, u, i)
        return altyazi(img, s, yerel, sn)

    def kare(fi):
        t = fi / FPS
        i = 0
        while i < len(zam) - 1 and t >= zam[i][1]:
            i += 1
        yerel = t - zam[i][0]
        img = ciz(i, yerel)
        if i > 0 and yerel < GECIS:
            onceki = ciz(i - 1, zam[i - 1][1] - zam[i - 1][0] + yerel)
            img = Image.blend(onceki.convert("RGB"), img.convert("RGB"), yerel / GECIS)
        img.convert("RGB").save(os.path.join(tmp, "k", f"{fi:05d}.jpg"), quality=90)
        return fi
    os.makedirs(os.path.join(tmp, "k"))
    n = int((toplam + 0.5) * FPS)
    # karoları önceden indir (paralel işçiler aynı karoyu tekrar indirmesin)
    for i, s in enumerate(sah):
        if s["tip"] == "harita":
            for u in (0.0, 0.5, 1.0):
                k = s["_kam"]; motor.arka_plan(sinirla((k[0], k[1], k[2] + 0.18 * u)))
    _KARE["f"] = kare
    is_sayisi = max(1, int(os.environ.get("MOTOR_IS", "4")))
    import multiprocessing as mp
    print("kare 0 /", n, flush=True)
    with mp.get_context("fork").Pool(is_sayisi) as havuz:
        for j, _ in enumerate(havuz.imap_unordered(_kare_cagir, range(n), chunksize=8)):
            if j % 600 == 0 and j:
                print("kare", j, "/", n, flush=True)
    # ses: anlatım + müzik + whoosh
    muzik = os.path.join(tmp, "muzik.wav"); muzik_yatagi(toplam + 1, muzik)
    efekt = os.path.join(tmp, "wh.wav"); motor.whoosh_izi([zam[i][0] for i in range(1, len(zam)) if sah[i]["tip"] != sah[i - 1]["tip"] or sah[i]["tip"] == "kart"], toplam + 0.5, efekt)
    ses = os.path.join(tmp, "ses.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", anlatim, "-i", muzik, "-i", efekt, "-filter_complex",
                    f"[0:a]apad,atrim=0:{toplam + 0.5:.2f}[v];[1:a]volume=0.10[m];[2:a]volume=0.45[e];"
                    f"[v][m][e]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[o]",
                    "-map", "[o]", "-ar", "48000", ses], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "k", "%05d.jpg"), "-i", ses,
                    "-c:v", "libx264", "-preset", "medium", "-crf", str(bolum.get("crf", 23)), "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", cikti], check=True)
    shutil.rmtree(os.path.join(tmp, "k"), ignore_errors=True)
    with open(os.path.join(tmp, "zaman.json"), "w") as f:
        json.dump([[s["tip"], s.get("no"), s.get("baslik"), round(a, 2)] for s, (a, b) in zip(sah, zam)], f)
    print("tamam", cikti, round(toplam, 1), "sn", "| zamanlar:", os.path.join(tmp, "zaman.json"))


if __name__ == "__main__":
    b = json.load(open(sys.argv[1], encoding="utf-8")); b["_yol"] = sys.argv[1]
    uret_uzun(b, sys.argv[2])
