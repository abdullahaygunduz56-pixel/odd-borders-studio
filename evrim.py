"""'Evolution of X' Shorts formatı: tarih boyunca sınırların değişimi (anlatımsız, müzikli, 9:16).
Tarihî sınırlar: historical-basemaps (aourednik, GPL-3.0) — https://github.com/aourednik/historical-basemaps
Kullanım: MOTOR_IS=4 python3 evrim.py evrim/turkiye.json cikti.mp4
JSON: {"baslik":"EVOLUTION OF TÜRKİYE","soru":"Which era was the strongest?","takip":"...",
       "asamalar":[{"dosya":"world_600","ad":["Göktürks"],"etiket":"GÖKTÜRK KHAGANATE","yil":"552"}, ...]}
"""
import json, math, os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import shape
from shapely.ops import unary_union

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, "motor"))
import motor  # noqa: E402

W, H, FPS = motor.W, motor.H, motor.FPS
VERI = os.path.join(KOK, "motor", "veri", "tarihi")
URL = "https://raw.githubusercontent.com/aourednik/historical-basemaps/master/geojson/{}.geojson"
SURE = 2.6          # her aşama (sn)
GECIS = 0.55        # kamera + şekil geçişi
RENKLER = [(220, 30, 40), (30, 110, 230), (240, 150, 20), (40, 170, 90), (150, 60, 200), (0, 170, 190)]


def yukle(dosya, adlar):
    os.makedirs(VERI, exist_ok=True)
    yol = os.path.join(VERI, dosya + ".geojson")
    if not os.path.exists(yol):
        subprocess.run(["curl", "-sL", "-o", yol, URL.format(dosya)], check=True)
    d = json.load(open(yol))
    gs = [shape(f["geometry"]).buffer(0) for f in d["features"]
          if f["properties"].get("NAME") in adlar or f["properties"].get("PARTOF") in adlar]
    if not gs:
        raise SystemExit(f"{dosya}: {adlar} bulunamadı")
    return unary_union(gs).simplify(0.02)


def muzik(sure, yol, bpm=100):
    """Telifsiz sentetik 'epik' altyapı: davul vuruşu + bas + pad."""
    sr = 48000; n = int(sure * sr); t = np.arange(n) / sr
    out = np.zeros(n); vurus = 60 / bpm
    for k in range(int(sure / vurus) + 1):
        b = int(k * vurus * sr); m = min(n - b, int(0.5 * sr))
        if m <= 0:
            break
        tt = np.arange(m) / sr
        davul = np.sin(2 * np.pi * (55 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 7)
        out[b:b + m] += davul * (1.0 if k % 4 == 0 else 0.6)
        if k % 2 == 1:   # trampet benzeri gürültü
            out[b:b + m] += np.random.default_rng(k).standard_normal(m) * np.exp(-tt * 22) * 0.25
    akor = [(55.0, 65.41, 82.41), (49.0, 61.74, 73.42), (43.65, 55.0, 65.41), (49.0, 61.74, 82.41)]
    blok = vurus * 8
    for i in range(int(sure / blok) + 1):
        b0 = int(i * blok * sr); b1 = min(n, int((i + 1) * blok * sr))
        if b0 >= n:
            break
        tt = t[b0:b1] - t[b0]; z = np.minimum(1, tt / 0.6) * np.minimum(1, (tt[-1] - tt + 1e-9) / 0.4)
        for f in akor[i % 4]:
            out[b0:b1] += 0.18 * z * (np.sin(2 * np.pi * f * 2 * tt) + 0.5 * np.sin(2 * np.pi * f * 4 * tt + 0.3))
    out = out / (np.abs(out).max() + 1e-9) * 0.8
    with wave.open(yol, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((out * 32767).astype("<i2").tobytes())


def poly_ciz(d, g, P, fill, line, w):
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.is_empty:
            continue
        pts = [P(*c[:2]) for c in p.exterior.coords]
        d.polygon(pts, fill=fill)
        for h in p.interiors:
            d.polygon([P(*c[:2]) for c in h.coords], fill=(0, 0, 0, 0))
        d.line(pts, fill=line, width=w)


def yazi_ortala(d, txt, y, boy, renk, maxw=W - 100):
    f = motor.font(boy)
    while d.textlength(txt, font=f) > maxw and boy > 40:
        boy -= 4; f = motor.font(boy)
    w = d.textlength(txt, font=f)
    d.text(((W - w) / 2, y), txt, font=f, fill=renk, stroke_width=max(4, boy // 14), stroke_fill=(0, 0, 0))
    return f.size


def main(js, cikti):
    b = json.load(open(js, encoding="utf-8"))
    A = b["asamalar"]
    from shapely.geometry import GeometryCollection
    for i, a in enumerate(A):
        a["_renk"] = tuple(a.get("renk") or RENKLER[i % len(RENKLER)])
        if a.get("bos"):            # haritada yok (örn. Polonya 1795–1918): önceki kamerayı kullan
            a["_g"] = GeometryCollection(); a["_kam"] = A[i - 1]["_kam"]; continue
        a["_g"] = yukle(a["dosya"], a["ad"])
        g = motor.ana_govde(a["_g"], 25.0) if a.get("ana_govde", True) else a["_g"]
        a["_kam"] = motor.sinirla(motor.kamera_sigdir(g, hedef=(40, 420, W - 40, 1500), doluluk=0.9, zmin=1.0, zmax=7))
    giris = 1.8
    toplam = giris + SURE * len(A) + 3.0
    tmp = tempfile.mkdtemp(prefix="evrim_")
    os.makedirs(os.path.join(tmp, "k"))

    def kare(fi):
        t = fi / FPS
        if t < giris:                                   # açılış: bugünkü hali + soru, sonra geçmişe dön
            a = A[-1]; u = t / giris
            k = a["_kam"]; kam = motor.sinirla((k[0], k[1], k[2] - 1.2 * (1 - u) ** 2))
            i, yerel, g, renk, alfa = -1, 0.0, a["_g"], a["_renk"], min(1.0, u * 3)
        else:
            i = min(len(A) - 1, int((t - giris) / SURE)); yerel = t - giris - i * SURE
            a = A[i]; kam = a["_kam"]; g = a["_g"]; renk = a["_renk"]; alfa = 1.0
            if yerel < GECIS:
                u = yerel / GECIS; u = u * u * (3 - 2 * u)
                kam = motor.ara(A[i - 1]["_kam"], a["_kam"], u)   # i=0: bugünden ilk döneme
            kam = (kam[0], kam[1], kam[2] + 0.10 * min(1, max(0, (yerel - GECIS) / (SURE - GECIS))))
        img = motor.arka_plan(kam)
        img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.25).convert("RGBA")
        P = motor.ekrana(kam)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        if t >= giris and yerel < GECIS:                # önceki şekil sönerken yenisi belirir
            u = yerel / GECIS
            poly_ciz(d, A[i - 1]["_g"], P, A[i - 1]["_renk"] + (int(150 * (1 - u)),), (255, 255, 255, int(220 * (1 - u))), 4)
            alfa = u
        poly_ciz(d, g, P, renk + (int(150 * alfa),), (255, 255, 255, int(240 * alfa)), 5)
        # vuruşta hafif parlama
        if t >= giris and yerel < 0.18:
            ov = Image.alpha_composite(ov, Image.new("RGBA", (W, H), (255, 255, 255, int(70 * (1 - yerel / 0.18)))))
        img = Image.alpha_composite(img, ov); d = ImageDraw.Draw(img)
        # üst: dizi başlığı; orta-üst: dönem adı + yıl
        f = motor.font(56); m = b["baslik"]; w = d.textlength(m, font=f)
        d.rounded_rectangle(((W - w) / 2 - 28, 120, (W + w) / 2 + 28, 205), 18, fill=(0, 0, 0, 190))
        d.text(((W - w) / 2, 128), m, font=f, fill=motor.SARI)
        if t < giris:
            yazi_ortala(d, b["baslik"].replace("EVOLUTION OF ", ""), 270, 150, (255, 255, 255))
            yazi_ortala(d, b.get("kanca", "HOW DID IT GET HERE?"), 440, 80, motor.SARI)
        else:
            pop = min(1.0, yerel / 0.2); boy = int(96 * (0.8 + 0.2 * pop))
            yazi_ortala(d, a["etiket"].upper(), 270, boy, (255, 255, 255))
            yazi_ortala(d, a["yil"], 400, int(130 * (0.8 + 0.2 * pop)), motor.SARI)
        son = toplam - 3.0
        if t > son - 0.4:                                # bitiş: yorum sorusu
            aa = min(1.0, (t - son + 0.4) / 0.3)
            f2, sat = motor.sigan_satirlar(b["soru"].upper(), d, W - 180, 300, 84, 48)
            hh = len(sat) * f2.size * 1.18 + 120; y0 = int(H * 0.40 - hh / 2)
            d.rounded_rectangle((60, y0 - 30, W - 60, y0 + hh), 28, fill=(0, 0, 0, int(215 * aa)), outline=motor.SARI + (int(255 * aa),), width=5)
            yy = y0
            for line in sat:
                w = d.textlength(line, font=f2); d.text(((W - w) / 2, yy), line, font=f2, fill=(255, 255, 255)); yy += f2.size * 1.18
            f3 = motor.font(50); m = "COMMENT YOUR ANSWER"; w = d.textlength(m, font=f3); d.text(((W - w) / 2, yy + 22), m, font=f3, fill=motor.SARI)
            if b.get("takip"):
                f4 = motor.font(44); m = b["takip"].upper(); w = d.textlength(m, font=f4)
                d.rounded_rectangle(((W - w) / 2 - 24, 1300, (W + w) / 2 + 24, 1362), 14, fill=(220, 30, 40, 230)); d.text(((W - w) / 2, 1302), m, font=f4, fill=(255, 255, 255))
        d.text((28, H - 74), "Borders: historical-basemaps (aourednik, GPL-3.0) · approximate", font=motor.font(22), fill=(255, 255, 255, 150))
        d.text((28, H - 46), motor.KAYNAK, font=motor.font(22), fill=(255, 255, 255, 150))
        img.convert("RGB").save(os.path.join(tmp, "k", f"{fi:05d}.jpg"), quality=90)
        return fi

    n = int(toplam * FPS)
    for a in A:   # karoları önceden indir (boş aşamalar önceki kamerayı kullanır)
        motor.arka_plan(a["_kam"])
    import multiprocessing as mp
    global _F
    _F = kare
    with mp.get_context("fork").Pool(int(os.environ.get("MOTOR_IS", "4"))) as hv:
        for j, _ in enumerate(hv.imap_unordered(_cagir, range(n), chunksize=8)):
            if j % 300 == 0:
                print("kare", j, "/", n, flush=True)
    m = os.path.join(tmp, "m.wav"); muzik(toplam, m)
    efekt = os.path.join(tmp, "wh.wav"); motor.whoosh_izi([giris + i * SURE for i in range(0, len(A))], toplam, efekt)
    ses = os.path.join(tmp, "ses.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", m, "-i", efekt, "-filter_complex",
                    "[0:a]volume=0.9[a];[1:a]volume=0.5[b];[a][b]amix=inputs=2:normalize=0,afade=t=out:st=%.2f:d=1.5,loudnorm=I=-14:TP=-1.5[o]" % (toplam - 1.5),
                    "-map", "[o]", "-ar", "48000", ses], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "k", "%05d.jpg"), "-i", ses,
                    "-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", cikti], check=True)
    print("tamam", cikti, round(toplam, 1))


_F = None


def _cagir(fi):
    return _F(fi)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
