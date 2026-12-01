"""'Evolution of X' — zengin sürüm: anlatım + altyazı + portre + başkent + zaman çizgisi + bayrak (9:16).
Kullanım: MOTOR_IS=4 python3 evrim2.py evrim/turkiye2.json cikti.mp4
Aşama alanları: dosya, ad, etiket, yil, yil_sayi (zaman çizgisi için), soz (anlatım), renk,
                portre ("foto/x.jpg"), portre_ad, baskent [ad, lon, lat], bayrak ("hilal"), bos
Kök alanlar: baslik, kanca_soz (açılış anlatımı), kanca, soru, takip, ses, hiz
"""
import asyncio, json, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageOps, ImageFilter
from shapely.geometry import GeometryCollection

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KOK); sys.path.insert(0, os.path.join(KOK, "motor"))
import motor  # noqa: E402
import evrim  # noqa: E402
from uret import seslendir, sure  # noqa: E402

W, H, FPS = motor.W, motor.H, motor.FPS
GECIS = 0.6
SARI = motor.SARI


def tts(metin, yol, ses, hiz):
    import edge_tts
    async def f():
        await edge_tts.Communicate(metin, ses, proxy=os.environ.get("HTTPS_PROXY") or None, rate=hiz).save(yol)
    for k in range(4):
        try:
            asyncio.run(f())
            if os.path.getsize(yol) > 1000:
                return
        except Exception as e:
            print("TTS tekrar", e)
    raise SystemExit("TTS olmadı")


def kirp_wav(mp3, wav):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                    "-ar", "48000", "-ac", "1", wav], check=True)


def portre_yuvarlak(yol, cap=300):
    im = ImageOps.fit(Image.open(yol).convert("RGB"), (cap, cap), Image.LANCZOS, centering=(0.5, 0.3))
    m = Image.new("L", (cap, cap), 0); ImageDraw.Draw(m).ellipse((0, 0, cap, cap), fill=255)
    out = Image.new("RGBA", (cap + 16, cap + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.ellipse((0, 0, cap + 16, cap + 16), fill=SARI + (255,))
    out.paste(im, (8, 8), m)
    return out


def hilal(d, cx, cy, r, renk=(255, 255, 255, 255), zemin=(220, 30, 40, 255)):
    """Hilal ve yıldız (bayrak sembolü) — kendimiz çiziyoruz."""
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=renk)
    r2 = r * 0.8; ox = cx + r * 0.25
    d.ellipse((ox - r2, cy - r2, ox + r2, cy + r2), fill=zemin)
    sx, sy, sr = cx + r * 0.95, cy, r * 0.42
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5 + math.pi / 2   # yıldız sola bakan bir uçla
        rr = sr if k % 2 == 0 else sr * 0.4
        pts.append((sx + rr * math.cos(a - math.pi / 2), sy + rr * math.sin(a - math.pi / 2)))
    d.polygon(pts, fill=renk)


TR = False


def BUYUK(m):
    """Türkçe büyük harf: i→İ, ı→I (Python'un upper()'ı bunu yanlış yapar)."""
    return (m.replace("i", "İ").replace("ı", "I") if TR else m).upper()


def alan_km2(g):
    """Yaklaşık alan (km²): her parçayı kendi enleminde düzelt."""
    t = 0.0
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.geom_type != "Polygon":
            continue
        t += p.area * (111.32 ** 2) * math.cos(math.radians(p.centroid.y))
    return t


def sayi_tr(n):
    return f"{int(round(n, -4)):,}".replace(",", ".")


def kilic(d, x, y, r, renk=(255, 255, 255, 255)):
    """Çapraz kılıç simgesi."""
    for s in (1, -1):
        d.line((x - r * s, y - r, x + r * s, y + r), fill=(0, 0, 0, 255), width=12)
        d.line((x - r * s, y - r, x + r * s, y + r), fill=renk, width=6)
        d.line((x - r * s * 0.55 - 10 * s, y + r * 0.45 + 10, x - r * s * 0.55 + 10 * s, y + r * 0.45 - 10), fill=renk, width=6)


def ok_ciz(d, P, a, b, u, renk=(255, 214, 0, 255)):
    """a'dan b'ye u oranında büyüyen kavisli ok."""
    (x0, y0), (x1, y1) = P(*a), P(*b)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2; dx, dy = x1 - x0, y1 - y0
    cx, cy = mx - dy * 0.18, my + dx * 0.18
    pts = []
    for k in range(31):
        t = u * k / 30
        pts.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1))
    if len(pts) < 2:
        return None
    d.line(pts, fill=(0, 0, 0, 200), width=20, joint="curve"); d.line(pts, fill=renk, width=11, joint="curve")
    (ax, ay), (bx, by) = pts[-2], pts[-1]; ang = math.atan2(by - ay, bx - ax); L = 38
    d.polygon([(bx + 8 * math.cos(ang), by + 8 * math.sin(ang)), (bx - L * math.cos(ang - 0.5), by - L * math.sin(ang - 0.5)),
               (bx - L * math.cos(ang + 0.5), by - L * math.sin(ang + 0.5))], fill=renk, outline=(0, 0, 0, 255))
    return pts[-1]


def altyazi(d, metin, yerel, sn):
    kel = metin.split(); parca = [kel[i:i + 4] for i in range(0, len(kel), 4)]
    top = sum(len(p) for p in parca); t = 0.0; sec = parca[-1]
    for p in parca:
        t += max(sn - 0.2, 0.3) * len(p) / top
        if yerel < t:
            sec = p; break
    f = motor.font(74); satir = BUYUK(" ".join(sec)); w = d.textlength(satir, font=f)
    while w > W - 80:
        f = motor.font(f.size - 4); w = d.textlength(satir, font=f)
    x = (W - w) / 2; y = 1560
    vurgu = max(range(len(sec)), key=lambda j: len(sec[j].strip(",.?!")))
    for j, k in enumerate(sec):
        d.text((x, y), BUYUK(k), font=f, fill=SARI if j == vurgu else (255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0))
        x += d.textlength(BUYUK(k) + " ", font=f)


def main(js, cikti):
    b = json.load(open(js, encoding="utf-8")); taban = os.path.dirname(os.path.abspath(js))
    A = b["asamalar"]; ses = b.get("ses", "en-US-AndrewNeural"); hiz = b.get("hiz", "+0%")
    global TR
    TR = ses.startswith("tr-")
    for i, a in enumerate(A):
        a["_renk"] = tuple(a.get("renk") or evrim.RENKLER[i % len(evrim.RENKLER)])
        if a.get("bos"):
            a["_g"] = GeometryCollection(); a["_kam"] = A[i - 1]["_kam"]; a["_alan"] = 0; a["_rakip"] = []; continue
        a["_g"] = evrim.yukle(a["dosya"], a["ad"])
        a["_alan"] = 0
        g = motor.ana_govde(a["_g"], 25.0)
        a["_kam"] = motor.sinirla(motor.kamera_sigdir(g, hedef=(40, 560, W - 40, 1480), doluluk=0.88, zmin=1.0, zmax=7))
        if a.get("portre"):
            a["_portre"] = portre_yuvarlak(os.path.join(taban, a["portre"]))
        a["_alan"] = alan_km2(a["_g"])
        a["_rakip"] = []
        for veri_ad, etiket in a.get("rakipler", []):
            try:
                a["_rakip"].append((evrim.yukle(a["dosya"], [veri_ad]), etiket))
            except SystemExit:
                print("rakip yok:", veri_ad)
        if a.get("bayrak_img"):
            fl = Image.open(os.path.join(taban, a["bayrak_img"])).convert("RGBA"); fl.thumbnail((230, 160))
            a["_bayrak"] = fl
    tmp = tempfile.mkdtemp(prefix="evrim2_"); os.makedirs(os.path.join(tmp, "k"))
    # anlatım: açılış + her aşama
    parcalar = []; zam = []; t = 0.0
    bos = os.path.join(tmp, "bos.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.25", bos], check=True)
    metinler = [b["kanca_soz"]] + [a.get("soz", "") for a in A]
    for j, m in enumerate(metinler):
        if m:
            p = os.path.join(tmp, f"{j}.mp3"); q = os.path.join(tmp, f"{j}.wav"); tts(m, p, ses, hiz); kirp_wav(p, q)
            d = max(sure(q) + 0.25, 2.2); parcalar += [q, bos]
            if d > sure(q) + 0.25:   # kısa cümle: sessizlikle doldur
                ek = os.path.join(tmp, f"{j}_ek.wav"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{d - sure(q) - 0.25:.3f}", ek], check=True); parcalar.append(ek)
        else:
            d = 2.2; ek = os.path.join(tmp, f"{j}_ek.wav")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{d:.3f}", ek], check=True); parcalar.append(ek)
        zam.append((t, t + d)); t += d
    son_kart = 3.0; toplam = t + son_kart
    with open(os.path.join(tmp, "l.txt"), "w") as f:
        for q in parcalar:
            f.write(f"file '{q}'\n")
    anlatim = os.path.join(tmp, "anlatim.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-c", "copy", anlatim], check=True)
    KA = A[b.get("kanca_asama", -1)]   # açılışta gösterilecek dönem (kanca kanıtı)
    yillar = [a.get("yil_sayi") for a in A if a.get("yil_sayi") is not None]
    y0, y1 = min(yillar), max(yillar)

    def kare(fi):
        t = fi / FPS
        j = 0
        while j < len(zam) - 1 and t >= zam[j][1]:
            j += 1
        yerel = t - zam[j][0]; sn = zam[j][1] - zam[j][0]
        if j == 0:                                   # açılış: bugünkü hali
            a = KA; i = -1; k = a["_kam"]; u = min(1, t / sn)
            kam = motor.sinirla((k[0], k[1], k[2] - 1.0 * (1 - u) ** 2 + 0.08 * u)); alfa = min(1.0, t * 3)
        else:
            i = j - 1; a = A[i]; kam = a["_kam"]; alfa = 1.0
            onceki = A[i - 1] if i > 0 else KA
            if yerel < GECIS:
                u = yerel / GECIS; u = u * u * (3 - 2 * u); kam = motor.ara(onceki["_kam"], a["_kam"], u)
            kam = (kam[0], kam[1], kam[2] + 0.12 * min(1, max(0, (yerel - GECIS) / max(sn - GECIS, 0.1))))
        img = motor.arka_plan(kam)
        img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.22).convert("RGBA")
        # kenar karartma (sinematik)
        vin = Image.new("L", (W, H), 0); dv = ImageDraw.Draw(vin)
        dv.rectangle((0, 0, W, 520), fill=150); dv.rectangle((0, 1450, W, H), fill=170)
        img = Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, vin.filter(ImageFilter.GaussianBlur(120)))
        P = motor.ekrana(kam)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        if j > 0 and yerel < GECIS:
            onceki = A[i - 1] if i > 0 else KA; u = yerel / GECIS
            evrim.poly_ciz(d, onceki["_g"], P, onceki["_renk"] + (int(150 * (1 - u)),), (255, 255, 255, int(220 * (1 - u))), 4)
            alfa = u
        # rakip devletler (gri)
        if j > 0:
            ra = min(1.0, max(0.0, (yerel - 0.2) / 0.4))
            for rg, ret in a["_rakip"]:
                evrim.poly_ciz(d, rg, P, (150, 150, 150, int(70 * ra)), (210, 210, 210, int(170 * ra)), 3)
        # büyüyen sınır: başkentten (yoksa merkezden) dışa doğru açılır
        katman = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dk = ImageDraw.Draw(katman)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
        evrim.poly_ciz(dg, a["_g"], P, (0, 0, 0, 0), a["_renk"] + (230,), 22)
        katman = Image.alpha_composite(katman, glow.filter(ImageFilter.GaussianBlur(10))); dk = ImageDraw.Draw(katman)
        evrim.poly_ciz(dk, a["_g"], P, a["_renk"] + (145,), (255, 255, 255, 250), 5)
        if j > 0 and not a["_g"].is_empty:
            bu = min(1.0, max(0.0, (yerel - 0.15) / 1.0)); bu = 1 - (1 - bu) ** 3
            if a.get("baskent"):
                ox, oy = P(a["baskent"][1], a["baskent"][2])
            else:
                c = a["_g"].representative_point(); ox, oy = P(c.x, c.y)
            rmax = math.hypot(max(ox, W - ox), max(oy, H - oy))
            mask = Image.new("L", (W, H), 0); rr = rmax * bu
            ImageDraw.Draw(mask).ellipse((ox - rr, oy - rr, ox + rr, oy + rr), fill=255)
            katman.putalpha(Image.fromarray((np.asarray(katman.split()[3], dtype=np.uint16) * np.asarray(mask.filter(ImageFilter.GaussianBlur(25))) // 255).astype("uint8")))
        elif j == 0:
            katman.putalpha(katman.split()[3].point(lambda v: int(v * alfa)))
        ov = Image.alpha_composite(ov, katman); d = ImageDraw.Draw(ov)
        # açılış: bugünkü sınır beyaz çizgiyle (karşılaştırma)
        if j == 0 and KA is not A[-1]:
            evrim.poly_ciz(d, A[-1]["_g"], P, (255, 255, 255, int(60 * alfa)), (255, 255, 255, int(255 * alfa)), 7)
            c = A[-1]["_g"].representative_point(); x, y = P(c.x, c.y)
            f = motor.font(52); m = b.get("bugun_etiket", "TODAY"); w = d.textlength(m, font=f)
            d.text((x - w / 2, y - 30), m, font=f, fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
        # rakip etiketleri
        if j > 0:
            for rg, ret in a["_rakip"]:
                gv = rg.intersection(motor.gorunen_alan(kam, 0.0))
                if gv.is_empty:
                    continue
                en = max(getattr(gv, "geoms", [gv]), key=lambda q: q.area)
                if en.geom_type != "Polygon":
                    continue
                c = en.representative_point(); x, y = P(c.x, c.y)
                if not (60 < x < W - 60 and 560 < y < 1440):
                    continue
                f = motor.font(40); w = d.textlength(ret, font=f)
                d.text((x - w / 2, y - 22), ret, font=f, fill=(235, 235, 235, int(255 * ra)), stroke_width=4, stroke_fill=(40, 40, 40, int(255 * ra)))
        # fetih okları
        if j > 0:
            for ok in a.get("oklar", []):
                u_ok = min(1.0, max(0.0, (yerel - 0.6) / 1.0))
                if u_ok <= 0:
                    continue
                uc = ok_ciz(d, P, ok[0], ok[1], u_ok)
                if uc and u_ok >= 1:
                    kilic(d, uc[0], uc[1] - 70, 30)
                    if len(ok) > 2:
                        f = motor.font(48); w = d.textlength(ok[2], font=f); tx = min(max(uc[0] - w / 2, 30), W - w - 30)
                        d.rounded_rectangle((tx - 14, uc[1] + 26, tx + w + 14, uc[1] + 90), 12, fill=(0, 0, 0, 210))
                        d.text((tx, uc[1] + 30), ok[2], font=f, fill=SARI)
        # başkent
        if a.get("baskent") and alfa > 0.5 and j > 0:
            ad, lo, la = a["baskent"]; x, y = P(lo, la); r = 14 + 4 * math.sin(yerel * 8)
            d.ellipse((x - r - 8, y - r - 8, x + r + 8, y + r + 8), outline=SARI + (200,), width=4)
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=SARI + (255,), outline=(0, 0, 0, 255), width=3)
            f = motor.font(46); w = d.textlength(ad, font=f); tx = min(max(x + 26, 30), W - w - 30)
            d.text((tx, y - 30), ad, font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0))
        if j > 0 and yerel < 0.15:
            ov = Image.alpha_composite(ov, Image.new("RGBA", (W, H), (255, 255, 255, int(80 * (1 - yerel / 0.15)))))
        img = Image.alpha_composite(img, ov); d = ImageDraw.Draw(img)
        # başlık bandı
        f = motor.font(54); m = b["baslik"]; w = d.textlength(m, font=f)
        d.rounded_rectangle(((W - w) / 2 - 28, 110, (W + w) / 2 + 28, 192), 18, fill=(0, 0, 0, 200)); d.text(((W - w) / 2, 117), m, font=f, fill=SARI)
        if j == 0:
            evrim.yazi_ortala(d, b["baslik"].replace("EVOLUTION OF ", ""), 240, 150, (255, 255, 255))
            evrim.yazi_ortala(d, b.get("kanca", "HOW DID IT GET HERE?"), 410, 76, SARI)
        else:
            pop = min(1.0, yerel / 0.25)
            evrim.yazi_ortala(d, a["etiket"].upper(), 230, int(92 * (0.8 + 0.2 * pop)), (255, 255, 255))
            evrim.yazi_ortala(d, a["yil"], 355, int(120 * (0.8 + 0.2 * pop)), SARI)
            if a.get("_bayrak") is not None:
                fl = a["_bayrak"]; bx, by = W - fl.width - 50, 470
                d.rectangle((bx - 6, by - 6, bx + fl.width + 6, by + fl.height + 6), fill=(255, 255, 255, 255))
                img.alpha_composite(fl, (bx, by)); d = ImageDraw.Draw(img)
            elif a.get("bayrak") == "hilal":
                bx, by = W - 190, 470
                d.rounded_rectangle((bx - 90, by - 60, bx + 90, by + 60), 10, fill=(220, 30, 40, 255), outline=(255, 255, 255, 255), width=3)
                hilal(d, bx - 15, by, 36)
            if a.get("_portre") is not None:
                g2 = min(1.0, max(0, (yerel - 0.3) / 0.3))
                if g2 > 0:
                    pr = a["_portre"]; px, py = 40, 470
                    img.alpha_composite(Image.eval(pr, lambda v: v) if g2 >= 1 else Image.blend(Image.new("RGBA", pr.size, (0, 0, 0, 0)), pr, g2), (px, py))
                    d = ImageDraw.Draw(img); f = motor.font(40); m = BUYUK(a.get("portre_ad", "")); w = d.textlength(m, font=f)
                    d.rounded_rectangle((px + 158 - w / 2 - 16, py + 322, px + 158 + w / 2 + 16, py + 378), 12, fill=(0, 0, 0, 210))
                    d.text((px + 158 - w / 2, py + 326), m, font=f, fill=SARI)
        # alan sayacı
        if j > 0 and a["_alan"] > 0 and b.get("alan_sayaci", True):
            hedef_alan = a["_alan"]; once = (A[i - 1]["_alan"] if i > 0 else 0)
            uu = min(1.0, yerel / 1.0); deger = once + (hedef_alan - once) * (1 - (1 - uu) ** 3)
            f = motor.font(52); m = f"~{sayi_tr(deger)} KM²"; w = d.textlength(m, font=f)
            d.rounded_rectangle((W / 2 - w / 2 - 24, 1390 - 70, W / 2 + w / 2 + 24, 1390), 14, fill=(0, 0, 0, 200))
            d.text((W / 2 - w / 2, 1390 - 66), m, font=f, fill=(255, 255, 255))
        # zaman çizgisi
        zx0, zx1, zy = 90, W - 90, 1480
        d.line((zx0, zy, zx1, zy), fill=(255, 255, 255, 140), width=6)
        if j > 0 and a.get("yil_sayi") is not None:
            ys = a["yil_sayi"]
            if yerel < GECIS and i > 0 and A[i - 1].get("yil_sayi") is not None:
                u = yerel / GECIS; ys = A[i - 1]["yil_sayi"] + (ys - A[i - 1]["yil_sayi"]) * u
            xx = zx0 + (zx1 - zx0) * (ys - y0) / (y1 - y0)
            d.line((zx0, zy, xx, zy), fill=SARI + (255,), width=8)
            d.ellipse((xx - 16, zy - 16, xx + 16, zy + 16), fill=SARI + (255,), outline=(0, 0, 0, 255), width=4)
        fz = motor.font(30)
        for yy, et in ((y0, b.get("zaman_bas", "")), (y1, b.get("zaman_son", ""))):
            xx = zx0 + (zx1 - zx0) * (yy - y0) / (y1 - y0); w = d.textlength(et, font=fz)
            d.text((min(max(xx - w / 2, 20), W - w - 20), zy + 18), et, font=fz, fill=(220, 220, 220))
        # altyazı
        m = metinler[j]
        if m and t < zam[-1][1]:
            altyazi(d, m, yerel, sn)
        # bitiş kartı
        son = zam[-1][1]
        if t > son - 0.2:
            aa = min(1.0, (t - son + 0.2) / 0.3)
            f2, sat = motor.sigan_satirlar(BUYUK(b["soru"]), d, W - 180, 300, 84, 48)
            hh = len(sat) * f2.size * 1.18 + 120; y0k = int(H * 0.40 - hh / 2)
            d.rounded_rectangle((60, y0k - 30, W - 60, y0k + hh), 28, fill=(0, 0, 0, int(220 * aa)), outline=SARI + (int(255 * aa),), width=5)
            yy = y0k
            for line in sat:
                w = d.textlength(line, font=f2); d.text(((W - w) / 2, yy), line, font=f2, fill=(255, 255, 255)); yy += f2.size * 1.18
            f3 = motor.font(50); m = b.get("yorum_cagri", "COMMENT YOUR ANSWER"); w = d.textlength(m, font=f3); d.text(((W - w) / 2, yy + 22), m, font=f3, fill=SARI)
            if b.get("takip"):
                f4 = motor.font(44); m = BUYUK(b["takip"]); w = d.textlength(m, font=f4)
                d.rounded_rectangle(((W - w) / 2 - 24, 1300, (W + w) / 2 + 24, 1362), 14, fill=(220, 30, 40, 230)); d.text(((W - w) / 2, 1302), m, font=f4, fill=(255, 255, 255))
        d.text((28, H - 74), "Borders: historical-basemaps (aourednik, GPL-3.0) · approximate", font=motor.font(22), fill=(255, 255, 255, 150))
        d.text((28, H - 46), motor.KAYNAK, font=motor.font(22), fill=(255, 255, 255, 150))
        img.convert("RGB").save(os.path.join(tmp, "k", f"{fi:05d}.jpg"), quality=90)
        return fi

    n = int(toplam * FPS)
    for a in A:
        motor.arka_plan(a["_kam"])
    evrim._F = kare
    import multiprocessing as mp
    with mp.get_context("fork").Pool(int(os.environ.get("MOTOR_IS", "4"))) as hv:
        for k, _ in enumerate(hv.imap_unordered(evrim._cagir, range(n), chunksize=8)):
            if k % 300 == 0:
                print("kare", k, "/", n, flush=True)
    m = os.path.join(tmp, "m.wav"); evrim.muzik(toplam, m)
    efekt = os.path.join(tmp, "wh.wav"); motor.whoosh_izi([z[0] for z in zam[1:]], toplam, efekt)
    sesd = os.path.join(tmp, "ses.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", anlatim, "-i", m, "-i", efekt, "-filter_complex",
                    f"[0:a]apad,atrim=0:{toplam:.2f}[v];[1:a]volume=0.22[m];[2:a]volume=0.45[e];"
                    f"[v][m][e]amix=inputs=3:duration=first:normalize=0,afade=t=out:st={toplam - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5[o]",
                    "-map", "[o]", "-ar", "48000", sesd], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "k", "%05d.jpg"), "-i", sesd,
                    "-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", cikti], check=True)
    print("tamam", cikti, round(toplam, 1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
