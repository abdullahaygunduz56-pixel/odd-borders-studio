"""'Countryball dram' Shorts formatı (9:16, ~20 sn): harita + yüzlü ülke topları + duygusal yazılar + müzik + anlatım.
Kullanım: MOTOR_IS=4 python3 drama.py drama/osmanli_tr.json cikti.mp4
"""
import json, math, os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KOK); sys.path.insert(0, os.path.join(KOK, "motor"))
import motor  # noqa: E402
import evrim, evrim2  # noqa: E402
from uret import sure  # noqa: E402

W, H, FPS = motor.W, motor.H, motor.FPS
SARI = motor.SARI
UCRENK = {"fransa": [(0, 85, 164), (255, 255, 255), (239, 65, 53), "dikey"], "italya": [(0, 146, 70), (255, 255, 255), (206, 43, 55), "dikey"],
          "rusya": [(255, 255, 255), (0, 57, 166), (213, 43, 30), "yatay"], "avusturya": [(200, 16, 46), (255, 255, 255), (200, 16, 46), "yatay"],
          "yunanistan": None}


IKIRENK = {"polonya": [(255, 255, 255), (220, 20, 60)], "prusya": [(20, 20, 20), (255, 255, 255)], "habsburg": [(20, 20, 20), (255, 205, 0)]}
UCYATAY = {"rus_imp": [(20, 20, 20), (255, 200, 0), (255, 255, 255)], "sirbistan": [(198, 54, 60), (12, 64, 118), (255, 255, 255)]}


def bayrak(ad, taban):
    if ad in IKIRENK:
        im = Image.new("RGB", (300, 200)); d = ImageDraw.Draw(im); a_, b_ = IKIRENK[ad]
        d.rectangle((0, 0, 300, 100), fill=a_); d.rectangle((0, 100, 300, 200), fill=b_); return im
    if ad in UCYATAY:
        im = Image.new("RGB", (300, 201)); d = ImageDraw.Draw(im)
        for k, r in enumerate(UCYATAY[ad]):
            d.rectangle((0, k * 67, 300, k * 67 + 67), fill=r)
        return im
    if ad in UCRENK and UCRENK[ad]:
        a, b, c, yon = UCRENK[ad]; im = Image.new("RGB", (300, 200)); d = ImageDraw.Draw(im)
        for k, r in enumerate((a, b, c)):
            d.rectangle((k * 100, 0, k * 100 + 100, 200) if yon == "dikey" else (0, k * 67, 300, k * 67 + 67), fill=r)
        return im
    return Image.open(os.path.join(taban, ad)).convert("RGB")


def top(fl, cap, mod, t=0.0, tac=False):
    """Countryball: bayrak dokulu yuvarlak + duyguya göre gözler."""
    s = cap * 2   # yüksek çözünürlükte çiz, sonra küçült (yumuşak kenar)
    im = ImageOps.fit(fl, (s, s), Image.LANCZOS)
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse((6, 6, s - 6, s - 6), fill=255)
    out = Image.new("RGBA", (s, s), (0, 0, 0, 0)); out.paste(im, (0, 0), m)
    d = ImageDraw.Draw(out); d.ellipse((6, 6, s - 6, s - 6), outline=(0, 0, 0, 255), width=int(s * 0.03))
    ex = [s * 0.36, s * 0.64]; ey = s * 0.42; er = s * 0.11
    for i, x in enumerate(ex):
        if mod == "uzgun":   # yarı kapalı göz + gözyaşı
            d.ellipse((x - er, ey - er * 0.4, x + er, ey + er), fill="white", outline="black", width=int(s * .015))
            d.rectangle((x - er - 4, ey - er, x + er + 4, ey + er * 0.1), fill=None)
            d.line((x - er, ey + er * 0.05, x + er, ey - er * 0.35 * (1 if i == 0 else -1) * -1), fill="black", width=int(s * .02))
            if i == 0:
                ty = ey + er + (t * 120 % (s * 0.3))
                d.ellipse((x - er * .35, ty, x + er * .35, ty + er * .7), fill=(90, 170, 255, 255), outline=(0, 60, 140, 255), width=3)
        elif mod == "sok":
            d.ellipse((x - er * 1.2, ey - er * 1.2, x + er * 1.2, ey + er * 1.2), fill="white", outline="black", width=int(s * .015))
            d.ellipse((x - er * .25, ey - er * .25, x + er * .25, ey + er * .25), fill="black")
        elif mod == "sinsi":  # yarım kapak, yana bakan
            d.chord((x - er, ey - er, x + er, ey + er), 0, 180, fill="white", outline="black", width=int(s * .015))
            d.line((x - er, ey, x + er, ey), fill="black", width=int(s * .02))
            d.ellipse((x + er * .1, ey + er * .1, x + er * .6, ey + er * .6), fill="black")
        elif mod == "kizgin":
            d.ellipse((x - er, ey - er, x + er, ey + er), fill="white", outline="black", width=int(s * .015))
            d.ellipse((x - er * .4, ey - er * .2, x + er * .4, ey + er * .6), fill="black")
            k = 1 if i == 0 else -1
            d.line((x - er * 1.2, ey - er * (1.4 if k == 1 else 0.6), x + er * 1.2, ey - er * (0.6 if k == 1 else 1.4)), fill="black", width=int(s * .035))
        else:   # gururlu / normal
            d.ellipse((x - er, ey - er, x + er, ey + er), fill="white", outline="black", width=int(s * .015))
            d.ellipse((x - er * .45, ey - er * .3, x + er * .45, ey + er * .6), fill="black")
            if mod == "gurur":
                d.arc((x - er * 1.1, ey - er * 2.0, x + er * 1.1, ey - er * 0.6), 200, 340, fill="black", width=int(s * .02))
    if tac:   # taç
        tw = s * 0.42; tx = s / 2; ty = s * 0.02
        d.polygon([(tx - tw / 2, ty + s * .17), (tx - tw / 2, ty + s * .02), (tx - tw / 4, ty + s * .1), (tx, ty - s * .02), (tx + tw / 4, ty + s * .1),
                   (tx + tw / 2, ty + s * .02), (tx + tw / 2, ty + s * .17)], fill=SARI + (255,), outline=(0, 0, 0, 255))
    return out.resize((cap, cap), Image.LANCZOS)


def muzik(sure_, yol, umut_t):
    """Hüzünlü minör pad + son kısımda umutlu majör + davul."""
    sr = 48000; n = int(sure_ * sr); t = np.arange(n) / sr; out = np.zeros(n)
    huzun = [(55.0, 65.41, 82.41), (43.65, 55.0, 65.41), (49.0, 58.27, 73.42), (41.2, 49.0, 61.74)]   # Am F Gm Em
    umut = [(65.41, 82.41, 98.0), (49.0, 61.74, 73.42)]   # C G
    blok = 2.4
    for i in range(int(sure_ / blok) + 1):
        b0 = int(i * blok * sr); b1 = min(n, int((i + 1) * blok * sr) + sr // 2)
        if b0 >= n:
            break
        tt = t[b0:b1] - t[b0]; z = np.minimum(1, tt / 0.5) * np.exp(-tt * 0.25)
        ak = umut[i % 2] if i * blok >= umut_t else huzun[i % 4]
        for f in ak:
            out[b0:b1] += 0.2 * z * (np.sin(2 * np.pi * f * 4 * tt) + 0.4 * np.sin(2 * np.pi * f * 8 * tt) + 0.6 * np.sin(2 * np.pi * f * 2 * tt))
    v = 60 / 92
    for k in range(int(sure_ / v)):   # davul sadece umut kısmında
        if k * v < umut_t:
            continue
        b = int(k * v * sr); m = min(n - b, int(0.45 * sr)); tt = np.arange(m) / sr
        out[b:b + m] += np.sin(2 * np.pi * (50 + 80 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 8) * 0.9
    out = out / (np.abs(out).max() + 1e-9) * 0.8
    with wave.open(yol, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((out * 32767).astype("<i2").tobytes())


def main(js, cikti):
    b = json.load(open(js, encoding="utf-8")); taban = os.path.dirname(os.path.abspath(js))
    evrim2.TR = b.get("ses", "").startswith("tr-")
    A = b["asamalar"]
    for a in A:
        a["_g"] = evrim.yukle(a["dosya"], a["ad"])
    kam_g = A[b.get("kamera_asama", 0)]["_g"]
    KAM = motor.sinirla(motor.kamera_sigdir(motor.ana_govde(kam_g, 25.0), hedef=(40, 520, W - 40, 1380), doluluk=0.9, zmin=1.0, zmax=7))
    tmp = tempfile.mkdtemp(prefix="drama_"); os.makedirs(os.path.join(tmp, "k"))
    parcalar, zam, t = [], [], 0.0
    bos = os.path.join(tmp, "bos.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.2", bos], check=True)
    for j, a in enumerate(A):
        p = os.path.join(tmp, f"{j}.mp3"); q = os.path.join(tmp, f"{j}.wav")
        evrim2.tts(a["soz"], p, b.get("ses", "tr-TR-AhmetNeural"), b.get("hiz", "-4%")); evrim2.kirp_wav(p, q)
        d = sure(q) + 0.2; parcalar += [q, bos]; zam.append((t, t + d)); t += d
    son = 2.6; toplam = t + son
    with open(os.path.join(tmp, "l.txt"), "w") as f:
        for q in parcalar:
            f.write(f"file '{q}'\n")
    anlatim = os.path.join(tmp, "anlatim.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-c", "copy", anlatim], check=True)
    fl = {}
    for a in A:
        for k in [a["top"]["bayrak"]] + [r[0] for r in a.get("toplar", [])]:
            if k not in fl:
                fl[k] = bayrak(k, taban)
    umut_i = next((j for j, a in enumerate(A) if a.get("umut")), len(A))
    umut_t = zam[umut_i][0] if umut_i < len(A) else toplam + 1

    def kare(fi):
        t = fi / FPS
        j = 0
        while j < len(zam) - 1 and t >= zam[j][1]:
            j += 1
        a = A[j]; yerel = t - zam[j][0]; sn = zam[j][1] - zam[j][0]
        z = KAM[2] + 0.25 * (t / toplam) + (0.6 * min(1, yerel / 1.2) if a.get("yakinlas") else 0)
        kam = motor.sinirla((KAM[0], KAM[1], z))
        if a.get("sarsinti") and yerel < 0.5:
            kam = (kam[0] + math.sin(yerel * 60) * 0.25 * (1 - yerel / 0.5), kam[1], kam[2])
        img = motor.arka_plan(kam)
        img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.3)
        if a.get("griton"):   # hüzün: renkleri soldur
            g = ImageOps.grayscale(img).convert("RGB"); img = Image.blend(img, g, min(0.7, yerel / sn * 1.2))
        img = img.convert("RGBA"); P = motor.ekrana(kam)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        # kaybedilen topraklar: önceki şekil - şimdiki şekil, griye döner
        if j > 0:
            kayip = A[j - 1]["_g"].difference(a["_g"].buffer(0.05))
            u = min(1.0, yerel / 0.8)
            renk_k = tuple(int(c1 + (c2 - c1) * u) for c1, c2 in zip(A[j - 1]["renk"], (90, 90, 90)))
            evrim.poly_ciz(d, kayip, P, renk_k + (int(150 - 60 * u),), (200, 200, 200, int(200 - 100 * u)), 3)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
        evrim.poly_ciz(dg, a["_g"], P, (0, 0, 0, 0), tuple(a["renk"]) + (230,), 24)
        ov = Image.alpha_composite(ov, glow.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(ov)
        evrim.poly_ciz(d, a["_g"], P, tuple(a["renk"]) + (150,), (255, 255, 255, 250), 5)
        for ok in a.get("oklar", []):
            uc = evrim2.ok_ciz(d, P, ok[0], ok[1], min(1.0, max(0, (yerel - 0.2) / 0.9)))
            if uc and yerel > 1.1:
                evrim2.kilic(d, uc[0], uc[1] - 60, 28)
        img = Image.alpha_composite(img, ov)
        # rakip toplar (haritadaki yerlerinde, zıplayarak girer)
        for k, (bk, lo, la, mod) in enumerate(a.get("toplar", [])):
            gir = min(1.0, max(0, (yerel - 0.15 * k) / 0.35))
            if gir <= 0:
                continue
            x, y = P(lo, la); cap = int(170 * (0.6 + 0.4 * gir)); y -= int(30 * math.sin(gir * math.pi))
            tb = top(fl[bk], cap, mod, yerel)
            img.alpha_composite(tb, (int(x - cap / 2), int(y - cap / 2)))
        # ana top (alt ortada, nefes alır gibi)
        tp = a["top"]; cap = int(330 * (1 + 0.03 * math.sin(t * 4)))
        if yerel < 0.25:
            cap = int(cap * (0.85 + 0.6 * yerel))
        tb = top(fl[tp["bayrak"]], cap, tp.get("mod", "normal"), yerel, tp.get("tac", False))
        img.alpha_composite(tb, (int(W / 2 - cap / 2), int(1345 - cap / 2)))
        d = ImageDraw.Draw(img)
        # üst: büyük duygusal yazı + yıl
        pop = min(1.0, yerel / 0.2)
        if a.get("yil"):
            evrim.yazi_ortala(d, a["yil"], 150, int(150 * (0.75 + 0.25 * pop)), SARI)
        if a.get("yazi"):
            evrim.yazi_ortala(d, evrim2.BUYUK(a["yazi"]), 330, int(96 * (0.8 + 0.2 * pop)), (255, 255, 255))
        if t < zam[-1][1]:
            evrim2.altyazi(d, a["soz"], yerel, sn)
        sonb = zam[-1][1]
        if t > sonb - 0.1:   # bitiş sorusu
            aa = min(1.0, (t - sonb + 0.1) / 0.3)
            f2, sat = motor.sigan_satirlar(evrim2.BUYUK(b["soru"]), d, W - 180, 300, 84, 48)
            hh = len(sat) * f2.size * 1.18 + 120; y0 = int(H * 0.36 - hh / 2)
            d.rounded_rectangle((60, y0 - 30, W - 60, y0 + hh), 28, fill=(0, 0, 0, int(225 * aa)), outline=SARI + (int(255 * aa),), width=5)
            yy = y0
            for line in sat:
                w = d.textlength(line, font=f2); d.text(((W - w) / 2, yy), line, font=f2, fill=(255, 255, 255)); yy += f2.size * 1.18
            f3 = motor.font(50); m = b.get("yorum_cagri", "COMMENT"); w = d.textlength(m, font=f3); d.text(((W - w) / 2, yy + 22), m, font=f3, fill=SARI)
        d.text((28, H - 74), "Borders: historical-basemaps (aourednik, GPL-3.0) · approximate", font=motor.font(22), fill=(255, 255, 255, 150))
        d.text((28, H - 46), motor.KAYNAK, font=motor.font(22), fill=(255, 255, 255, 150))
        img.convert("RGB").save(os.path.join(tmp, "k", f"{fi:05d}.jpg"), quality=90)
        return fi

    n = int(toplam * FPS)
    motor.arka_plan(KAM)
    evrim._F = kare
    import multiprocessing as mp
    with mp.get_context("fork").Pool(int(os.environ.get("MOTOR_IS", "4"))) as hv:
        for k, _ in enumerate(hv.imap_unordered(evrim._cagir, range(n), chunksize=8)):
            if k % 300 == 0:
                print("kare", k, "/", n, flush=True)
    m = os.path.join(tmp, "m.wav"); muzik(toplam, m, umut_t)
    efekt = os.path.join(tmp, "wh.wav"); motor.whoosh_izi([z[0] for z in zam[1:]], toplam, efekt)
    ses = os.path.join(tmp, "ses.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", anlatim, "-i", m, "-i", efekt, "-filter_complex",
                    f"[0:a]apad,atrim=0:{toplam:.2f}[v];[1:a]volume=0.32[m];[2:a]volume=0.4[e];"
                    f"[v][m][e]amix=inputs=3:duration=first:normalize=0,afade=t=out:st={toplam - 1.0:.2f}:d=1.0,loudnorm=I=-14:TP=-1.5[o]",
                    "-map", "[o]", "-ar", "48000", ses], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "k", "%05d.jpg"), "-i", ses,
                    "-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", cikti], check=True)
    print("tamam", cikti, round(toplam, 1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
