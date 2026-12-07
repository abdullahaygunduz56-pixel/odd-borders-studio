"""Duygu-baskın 'countryball' Shorts (9:16, ~40 sn): konuşan toplar (ağız sese göre), harita, kül/gri ton, sinematik bant,
sessizlik anı (siyah ekran + alıntı), hicaz makamında sentetik ud müziği. Kullanım:
  MOTOR_IS=4 python3 drama2.py drama/endulus_tr.json cikti.mp4
Sahne tipleri: "harita" (dosya/ad/renk, kirp, toplar), "yakin" (konusan/digeri), "siyah" (alinti).
Konuşmacı: "N" anlatıcı; diğerleri JSON'daki "sesler" sözlüğünde.
"""
import asyncio, json, math, os, random, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from shapely.geometry import box

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KOK); sys.path.insert(0, os.path.join(KOK, "motor"))
import motor  # noqa: E402
import evrim, evrim2, drama  # noqa: E402
from uret import sure  # noqa: E402

W, H, FPS = motor.W, motor.H, motor.FPS
SARI = motor.SARI


def tts(metin, yol, ses, hiz="+0%", perde="+0Hz"):
    import edge_tts
    async def f():
        await edge_tts.Communicate(metin, ses, proxy=os.environ.get("HTTPS_PROXY") or None, rate=hiz, pitch=perde).save(yol)
    for _ in range(4):
        try:
            asyncio.run(f())
            if os.path.getsize(yol) > 1000:
                return
        except Exception as e:
            print("TTS tekrar", e)
    raise SystemExit("TTS olmadı")


def zarf(wav):
    """Kare başına ses yüksekliği (ağız hareketi için)."""
    with wave.open(wav) as f:
        sr = f.getframerate(); a = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").astype(np.float32) / 32768
    n = int(len(a) / sr * FPS) + 1; spf = sr / FPS
    r = np.array([np.sqrt(np.mean(a[int(i * spf):int((i + 1) * spf)] ** 2) + 1e-9) for i in range(n)])
    return np.clip(r / (r.max() + 1e-9) * 1.4, 0, 1)


def top(fl, cap, mod, t=0.0, tac=False, agiz=0.0):
    im = drama.top(fl, cap * 2, mod, t, tac)
    if agiz > 0.08:
        d = ImageDraw.Draw(im); s = cap * 2; mw = s * 0.16; mh = s * 0.12 * agiz
        d.ellipse((s / 2 - mw / 2, s * 0.66 - mh / 2, s / 2 + mw / 2, s * 0.66 + mh / 2), fill=(40, 0, 0, 255), outline=(0, 0, 0, 255), width=int(s * .012))
    elif mod in ("uzgun",):
        d = ImageDraw.Draw(im); s = cap * 2
        d.arc((s * 0.42, s * 0.66, s * 0.58, s * 0.78), 200, 340, fill=(0, 0, 0, 255), width=int(s * .015))
    return im.resize((cap, cap), Image.LANCZOS)


def ud_muzik(sure_, yol, sessiz, umut_t=None):
    """Hicaz makamında Karplus-Strong 'ud' melodisi + dem (drone). sessiz=[(bas,bit),...] aralığında müzik kısılır."""
    sr = 48000; n = int(sure_ * sr); out = np.zeros(n)
    kok = 146.83   # D3
    hicaz = [0, 1, 4, 5, 7, 8, 10, 12]   # D Eb F# G A Bb C D
    rng = np.random.default_rng(3)

    def pluck(f, sn, guc=1.0):
        N = int(sr / f); buf = rng.uniform(-1, 1, N); m = int(sn * sr); o = np.zeros(m)
        for i in range(m):
            o[i] = buf[i % N]; buf[i % N] = 0.996 * 0.5 * (buf[i % N] + buf[(i + 1) % N])
        return o * guc
    melodi = [7, 8, 7, 5, 4, 5, 4, 1, 0, 1, 4, 5, 7, 5, 4, 1, 0]
    t = 0.3; k = 0
    while t < sure_ - 1:
        der = melodi[k % len(melodi)]; f = kok * 2 ** (hicaz.index(der) if der in hicaz else 0) if False else kok * 2 ** (der / 12)
        u = pluck(f * 2, 1.4, 0.55 if k % 4 else 0.8); b = int(t * sr); e = min(n, b + len(u)); out[b:e] += u[:e - b]
        t += 0.62 if k % 4 != 3 else 1.0; k += 1
    tt = np.arange(n) / sr
    out += 0.12 * (np.sin(2 * np.pi * kok * tt) + 0.5 * np.sin(2 * np.pi * kok * 1.5 * tt)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.2 * tt))
    kazanc = np.ones(n)
    for a, b in sessiz:
        ia, ib = int(a * sr), int(b * sr)
        kazanc[max(0, ia - sr // 3):ia] = np.linspace(1, 0.05, len(kazanc[max(0, ia - sr // 3):ia]))
        kazanc[ia:ib] = 0.05
        kazanc[ib:ib + sr] = np.linspace(0.05, 1, len(kazanc[ib:ib + sr]))
    out *= kazanc
    out = out / (np.abs(out).max() + 1e-9) * 0.8
    with wave.open(yol, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((out * 32767).astype("<i2").tobytes())


def kul(img, t, yogun=60):
    d = ImageDraw.Draw(img); rnd = random.Random(7)
    for i in range(yogun):
        x0 = rnd.uniform(0, W); hz = rnd.uniform(40, 110); r = rnd.uniform(2, 6)
        y = (rnd.uniform(0, H) + t * hz) % H; x = x0 + 30 * math.sin(t * 0.8 + i)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 200, 200, int(rnd.uniform(90, 180))))


def bant(img):
    d = ImageDraw.Draw(img); d.rectangle((0, 0, W, 110), fill=(0, 0, 0, 255)); d.rectangle((0, H - 110, W, H), fill=(0, 0, 0, 255))


def main(js, cikti):
    b = json.load(open(js, encoding="utf-8")); taban = os.path.dirname(os.path.abspath(js))
    evrim2.TR = True
    S = b["sahneler"]; sesler = b["sesler"]
    fl = {}

    def bayr(k):
        if k not in fl:
            fl[k] = drama.bayrak(k, taban)
        return fl[k]
    for s in S:
        if s["tip"] == "harita":
            g = evrim.yukle(s["dosya"], s["ad"])
            if s.get("kirp"):
                g = g.intersection(box(*s["kirp"]))
            s["_g"] = g
            s["_rak"] = []
            for r in s.get("rakip_sekil", []):
                rg = evrim.yukle(s["dosya"], [r])
                if s.get("kirp"):
                    rg = rg.intersection(box(*s["kirp"]))
                s["_rak"].append(rg)
    KAM = motor.sinirla(motor.kamera_sigdir(box(*b["kamera_kutu"]), hedef=(40, 520, W - 40, 1380), doluluk=0.95, zmin=1.0, zmax=9))
    tmp = tempfile.mkdtemp(prefix="drama2_"); os.makedirs(os.path.join(tmp, "k"))
    parcalar, zam, t = [], [], 0.0
    bos = os.path.join(tmp, "bos.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.35", bos], check=True)
    for j, s in enumerate(S):
        kim = s.get("kim", "N"); v = sesler[kim]
        p = os.path.join(tmp, f"{j}.mp3"); q = os.path.join(tmp, f"{j}.wav")
        tts(s["soz"], p, v["ses"], v.get("hiz", "+0%"), v.get("perde", "+0Hz")); evrim2.kirp_wav(p, q)
        s["_zarf"] = zarf(q)
        d = sure(q) + s.get("ek", 0.35); parcalar += [q]
        if d - sure(q) > 0.01:
            ek = os.path.join(tmp, f"{j}_e.wav")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{d - sure(q):.3f}", ek], check=True); parcalar.append(ek)
        zam.append((t, t + d)); t += d
    son = 2.8; toplam = t + son
    with open(os.path.join(tmp, "l.txt"), "w") as f:
        for q in parcalar:
            f.write(f"file '{q}'\n")
    anlatim = os.path.join(tmp, "anlatim.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-c", "copy", anlatim], check=True)
    sessiz = [zam[j] for j, s in enumerate(S) if s.get("sessiz")]
    son_harita = [None]

    def harita_zemin(s, yerel, sn, tglob):
        z = KAM[2] + s.get("zoom", 0) + 0.15 * min(1, yerel / sn)
        kam = KAM if not s.get("merkez") else motor.sinirla((s["merkez"][0], s["merkez"][1], KAM[2]))
        kam = (kam[0], kam[1], z)
        if s.get("sarsinti") and yerel < 0.5:
            kam = (kam[0] + math.sin(yerel * 70) * 0.08 * (1 - yerel / 0.5), kam[1], kam[2])
        img = motor.arka_plan(kam)
        img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.3)
        if s.get("griton"):
            img = Image.blend(img, ImageOps.grayscale(img).convert("RGB"), min(0.85, 0.3 + yerel / sn))
        return img.convert("RGBA"), motor.ekrana(kam)

    def kare(fi):
        t = fi / FPS
        j = 0
        while j < len(zam) - 1 and t >= zam[j][1]:
            j += 1
        s = S[j]; yerel = t - zam[j][0]; sn = zam[j][1] - zam[j][0]
        konusma = s["_zarf"][min(len(s["_zarf"]) - 1, int(yerel * FPS))] if yerel < sure_safe(s, sn) else 0
        hs = s if s["tip"] == "harita" else next((S[k] for k in range(j, -1, -1) if S[k]["tip"] == "harita"), S[0])
        if s["tip"] == "siyah":
            img = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(img)
            a = min(1.0, yerel / 0.6)
            f2, sat = motor.sigan_satirlar(evrim2.BUYUK(s["alinti"]), d, W - 160, 700, 96, 54)
            hh = len(sat) * f2.size * 1.22; yy = H / 2 - hh / 2 - 60
            for line in sat:
                w = d.textlength(line, font=f2); d.text(((W - w) / 2, yy), line, font=f2, fill=(255, 255, 255, int(255 * a))); yy += f2.size * 1.22
            if s.get("kaynak"):
                f3 = motor.font(42); m = s["kaynak"]; w = d.textlength(m, font=f3); d.text(((W - w) / 2, yy + 40), m, font=f3, fill=SARI + (int(255 * a),))
        else:
            img, P = harita_zemin(hs, yerel if s is hs else (t - zam[S.index(hs)][0]), max(sn, 1), t)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            for rg in hs.get("_rak", []):
                evrim.poly_ciz(d, rg, P, (120, 120, 120, 90), (220, 220, 220, 180), 3)
            if not hs["_g"].is_empty:
                glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
                evrim.poly_ciz(dg, hs["_g"], P, (0, 0, 0, 0), tuple(hs["renk"]) + (230,), 24)
                ov = Image.alpha_composite(ov, glow.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(ov)
                evrim.poly_ciz(d, hs["_g"], P, tuple(hs["renk"]) + (150,), (255, 255, 255, 250), 5)
            img = Image.alpha_composite(img, ov)
            if s["tip"] == "yakin":   # yakın plan: zemin bulanık, konuşan dev top
                img = img.filter(ImageFilter.GaussianBlur(14)); img = Image.blend(img, Image.new("RGBA", (W, H), (0, 0, 0, 255)), 0.35)
                kn = s["konusan"]; cap = int(560 * (1 + 0.025 * math.sin(t * 5)))
                if yerel < 0.2:
                    cap = int(cap * (0.8 + yerel))
                tb = top(bayr(kn["bayrak"]), cap, kn.get("mod", "normal"), yerel, kn.get("tac", False), konusma)
                img.alpha_composite(tb, (int(W / 2 - cap / 2 + kn.get("dx", 0)), int(950 - cap / 2)))
                if s.get("digeri"):
                    dg_ = s["digeri"]; c2 = 260
                    tb2 = top(bayr(dg_["bayrak"]), c2, dg_.get("mod", "normal"), yerel, dg_.get("tac", False))
                    img.alpha_composite(tb2, (int(dg_.get("x", 820) - c2 / 2), int(1330 - c2 / 2)))
            else:
                for k, tp in enumerate(s.get("toplar", [])):
                    gir = min(1.0, max(0, (yerel - 0.2 * k) / 0.35))
                    if gir <= 0:
                        continue
                    x, y = P(tp["lon"], tp["lat"]); cap = int(tp.get("boy", 200) * (0.6 + 0.4 * gir))
                    ag = konusma if tp.get("konusuyor") else 0
                    tb = top(bayr(tp["bayrak"]), cap, tp.get("mod", "normal"), yerel, tp.get("tac", False), ag)
                    img.alpha_composite(tb, (int(x - cap / 2), int(y - cap / 2 - 30 * math.sin(gir * math.pi))))
            if s.get("kul"):
                kul(img, t, s.get("kul") if isinstance(s.get("kul"), int) else 70)
            d = ImageDraw.Draw(img)
            pop = min(1.0, yerel / 0.2)
            if s.get("yil"):
                evrim.yazi_ortala(d, s["yil"], 150, int(150 * (0.75 + 0.25 * pop)), SARI)
            if s.get("yazi"):
                evrim.yazi_ortala(d, evrim2.BUYUK(s["yazi"]), 330, int(96 * (0.8 + 0.2 * pop)), (255, 255, 255))
            if t < zam[-1][1]:
                evrim2.altyazi(d, s["soz"], yerel, sn)
        if b.get("bant", True):
            bant(img)
        d = ImageDraw.Draw(img)
        sonb = zam[-1][1]
        if t > sonb - 0.1:
            aa = min(1.0, (t - sonb + 0.1) / 0.3)
            f2, sat = motor.sigan_satirlar(evrim2.BUYUK(b["soru"]), d, W - 180, 300, 84, 48)
            hh = len(sat) * f2.size * 1.18 + 120; y0 = int(H * 0.36 - hh / 2)
            d.rounded_rectangle((60, y0 - 30, W - 60, y0 + hh), 28, fill=(0, 0, 0, int(225 * aa)), outline=SARI + (int(255 * aa),), width=5)
            yy = y0
            for line in sat:
                w = d.textlength(line, font=f2); d.text(((W - w) / 2, yy), line, font=f2, fill=(255, 255, 255)); yy += f2.size * 1.18
            f3 = motor.font(50); m = b.get("yorum_cagri", "YORUMLARA YAZ"); w = d.textlength(m, font=f3); d.text(((W - w) / 2, yy + 22), m, font=f3, fill=SARI)
        d.text((28, H - 100), "Sınırlar yaklaşık: historical-basemaps (GPL-3.0) · Uydu: Sentinel-2 cloudless, EOX (CC BY 4.0)", font=motor.font(20), fill=(200, 200, 200, 160))
        img.convert("RGB").save(os.path.join(tmp, "k", f"{fi:05d}.jpg"), quality=90)
        return fi

    def sure_safe(s, sn):
        return len(s["_zarf"]) / FPS
    globals()["sure_safe"] = sure_safe

    n = int(toplam * FPS)
    motor.arka_plan(KAM)
    for s in S:
        if s.get("merkez"):
            motor.arka_plan(motor.sinirla((s["merkez"][0], s["merkez"][1], KAM[2])))
    evrim._F = kare
    import multiprocessing as mp
    with mp.get_context("fork").Pool(int(os.environ.get("MOTOR_IS", "4"))) as hv:
        for k, _ in enumerate(hv.imap_unordered(evrim._cagir, range(n), chunksize=8)):
            if k % 300 == 0:
                print("kare", k, "/", n, flush=True)
    m = os.path.join(tmp, "m.wav"); ud_muzik(toplam, m, sessiz)
    efekt = os.path.join(tmp, "wh.wav"); motor.whoosh_izi([zam[j][0] for j, s in enumerate(S) if s.get("vurus")], toplam, efekt)
    ses = os.path.join(tmp, "ses.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", anlatim, "-i", m, "-i", efekt, "-filter_complex",
                    f"[0:a]apad,atrim=0:{toplam:.2f}[v];[1:a]volume=0.30[m];[2:a]volume=0.5[e];"
                    f"[v][m][e]amix=inputs=3:duration=first:normalize=0,afade=t=out:st={toplam - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5[o]",
                    "-map", "[o]", "-ar", "48000", ses], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "k", "%05d.jpg"), "-i", ses,
                    "-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", cikti], check=True)
    print("tamam", cikti, round(toplam, 1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
