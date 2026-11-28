"""Gerçek boyut + tahmin girişi Shorts denemesi (Grönland vs Afrika)."""
import asyncio, json, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KOK); sys.path.insert(0, os.path.join(KOK, "motor"))
import motor, uret, shapefile
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

W, H, FPS = motor.W, motor.H, motor.FPS
ulk = motor.Ulkeler()
GRL = motor.ana_govde(ulk.geo["GRL"]).simplify(0.05)
sf = shapefile.Reader(os.path.join(KOK, "motor", "veri", "ne_10m_admin_0_countries.shp"))
al = [f[0] for f in sf.fields[1:]]
AFR = unary_union([ulk.geo[r[al.index("ADM0_A3")]] for r in sf.records() if r[al.index("CONTINENT")] == "Africa"]).simplify(0.05)

CUMLE = ["Guess this place. On most maps, it looks as big as Africa.",
         "It's Greenland. But watch what happens when we move it to the equator.",
         "As it slides south, it shrinks, and shrinks.",
         "Africa is actually about fourteen times bigger than Greenland.",
         "Most world maps stretch everything near the poles, so Greenland looks huge.",
         "Which place should we show at its real size next?"]
KANCA = "GUESS THIS PLACE?"
YORUM = "Which place should we show next?"


def vec(lon, lat):
    lo, la = math.radians(lon), math.radians(lat)
    return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])


def geri(v):
    return math.degrees(math.atan2(v[1], v[0])), math.degrees(math.asin(max(-1, min(1, v[2]))))


def dondur(g, c0, c1, t):
    """Şekli küre üzerinde c0'dan c1'e t oranında döndür (gerçek boyut korunur)."""
    a, b = vec(*c0), vec(*c1)
    eksen = np.cross(a, b); n = np.linalg.norm(eksen)
    if n < 1e-9:
        return g
    eksen /= n; aci = math.acos(max(-1, min(1, a @ b))) * t
    K = np.array([[0, -eksen[2], eksen[1]], [eksen[2], 0, -eksen[0]], [-eksen[1], eksen[0], 0]])
    R = np.eye(3) + math.sin(aci) * K + (1 - math.cos(aci)) * K @ K
    def ring(cs):
        return [geri(R @ vec(x, y)) for x, y in cs]
    ps = [Polygon(ring(p.exterior.coords)) for p in getattr(g, "geoms", [g]) if p.area > 0.01]
    return unary_union([p.buffer(0) for p in ps])


def poly_ciz(d, g, P, fill, line, w=5):
    for p in getattr(g, "geoms", [g]):
        if isinstance(p, Polygon) and not p.is_empty:
            pts = [P(*c) for c in p.exterior.coords]
            d.polygon(pts, fill=fill); d.line(pts, fill=line, width=w)


def main(cikti):
    tmp = tempfile.mkdtemp(prefix="boyut_")
    parcalar, zam, t = [], [], 0.0
    for i, c in enumerate(CUMLE):
        p = os.path.join(tmp, f"{i}.mp3"); asyncio.run(uret.seslendir(c, "en-US-AndrewNeural", p))
        q = os.path.join(tmp, f"{i}.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                        "-ar", "48000", "-ac", "1", q], check=True)
        d = uret.sure(q); zam.append((t, t + d)); t += d + 0.15; parcalar.append(q)
    bos = os.path.join(tmp, "bos.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.15", bos], check=True)
    with open(os.path.join(tmp, "l.txt"), "w") as f:
        for j, q in enumerate(parcalar):
            f.write(f"file '{q}'\n"); f.write(f"file '{bos}'\n") if j < len(parcalar) - 1 else None
    anlatim = os.path.join(tmp, "anlatim.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-c", "copy", anlatim], check=True)
    toplam = zam[-1][1] + 0.6

    kam = motor.sinirla(motor.kamera_sigdir(box(-60, -36, 52, 84), hedef=(30, 300, W - 30, 1430), doluluk=1.0, zmin=1.0))
    taban = motor.arka_plan(kam)
    taban = Image.blend(taban, Image.new("RGB", taban.size, (0, 0, 0)), 0.25)
    bulanik = taban.filter(ImageFilter.GaussianBlur(18)).point(lambda v: v * 0.45)
    P = motor.ekrana(kam)
    c0 = (GRL.centroid.x, GRL.centroid.y); c1 = (18.0, 3.0)
    s3a, s3b = zam[2][0] - 0.3, zam[2][1] + 0.4
    gd = os.path.join(tmp, "k"); os.makedirs(gd)
    for fi in range(int(toplam * FPS)):
        tt = min(fi / FPS, zam[-1][1] - 0.01)
        i = max(j for j in range(len(zam)) if zam[j][0] <= tt or j == 0)
        if i == 0:   # TAHMİN: siyah zemin, beyaz siluet, ortada
            img = bulanik.copy().convert("RGBA"); d = ImageDraw.Draw(img)
            minx, miny, maxx, maxy = GRL.bounds
            sc = min(700 / (maxx - minx), 760 / (maxy - miny) * 1.0)
            pul = 1 + 0.03 * math.sin(tt * 6)
            Q = lambda x, y: (W / 2 + (x - (minx + maxx) / 2) * sc * pul, 880 - (y - (miny + maxy) / 2) * sc * 1.9 * pul / 1.9)
            # gerçek görünümü korumak için harita projeksiyonuyla ölçekle
            Pm = lambda x, y: P(x, y)
            gx0, gy0 = Pm(minx, maxy); gx1, gy1 = Pm(maxx, miny)
            k = min(760 / (gx1 - gx0), 820 / (gy1 - gy0)) * pul
            Q = lambda x, y: (W / 2 + (Pm(x, y)[0] - (gx0 + gx1) / 2) * k, 880 + (Pm(x, y)[1] - (gy0 + gy1) / 2) * k)
            poly_ciz(d, GRL, Q, (245, 245, 245, 255), (255, 214, 0, 255), 6)
            f = motor.font(64); m = "?"
            fq = motor.font(260); w = d.textlength(m, font=fq); d.text((W / 2 - w / 2, 760), m, font=fq, fill=(20, 20, 30, 230))
        else:
            img = taban.copy().convert("RGBA"); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d2 = ImageDraw.Draw(ov)
            poly_ciz(d2, AFR, P, (30, 110, 230, 120), (255, 255, 255, 220), 4)
            if tt < s3a:
                g = GRL; u = 0.0
            else:
                u = min(1.0, (tt - s3a) / (s3b - s3a)); u = u * u * (3 - 2 * u); g = dondur(GRL, c0, c1, u)
            if u > 0:   # gerçek yerinde soluk iz
                poly_ciz(d2, GRL, P, (220, 30, 40, 50), (255, 255, 255, 90), 2)
            poly_ciz(d2, g, P, (220, 30, 40, 175), (255, 255, 255, 255), 5)
            img = Image.alpha_composite(img, ov); d = ImageDraw.Draw(img)
            fl = motor.font(52)
            gb = g.bounds
            gx, gy = P((gb[0] + gb[2]) / 2, gb[3])
            etiketler = [("AFRICA", P(22, -22)), ("GREENLAND", (gx, gy - 40))]
            for ad, (x, y) in etiketler:
                w = d.textlength(ad, font=fl); d.text((x - w / 2, y - 26), ad, font=fl, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0))
            if i == 3:
                fk = motor.font(150); m = "14x BIGGER"; w = d.textlength(m, font=fk)
                d.rounded_rectangle((W / 2 - w / 2 - 30, 1240, W / 2 + w / 2 + 30, 1420), 24, fill=(0, 0, 0, 210))
                d.text((W / 2 - w / 2, 1245), m, font=fk, fill=motor.SARI)
        # kanca (ilk sahnede büyük, sonra küçük başlık)
        kanca = KANCA if i == 0 else "GREENLAND VS AFRICA"
        f, sat = motor.sigan_satirlar(kanca, d, W - 140, 200, 110 if i == 0 else 60, 40)
        y = 150
        for line in sat:
            w = d.textlength(line, font=f)
            d.rounded_rectangle(((W - w) / 2 - 26, y - 10, (W + w) / 2 + 26, y + f.size + 16), 18, fill=(0, 0, 0, 185))
            d.text(((W - w) / 2, y), line, font=f, fill=motor.SARI if i == 0 else (255, 255, 255)); y += f.size * 1.25
        s = {"soz": CUMLE[i], "bas": zam[i][0], "bit": zam[i][1]}
        motor.altyazi(d, s, tt - zam[i][0])
        if tt > zam[-1][1] - 2.6:
            a = min(1.0, (tt - (zam[-1][1] - 2.6)) / 0.25)
            f2, sat = motor.sigan_satirlar(YORUM.upper(), d, W - 180, 300, 84, 48)
            hh = len(sat) * f2.size * 1.18 + 120; y0 = int(H * 0.40 - hh / 2)
            d.rounded_rectangle((60, y0 - 30, W - 60, y0 + hh), 28, fill=(0, 0, 0, int(215 * a)), outline=motor.SARI + (int(255 * a),), width=5)
            yy = y0
            for line in sat:
                w = d.textlength(line, font=f2); d.text(((W - w) / 2, yy), line, font=f2, fill=(255, 255, 255)); yy += f2.size * 1.18
            f3 = motor.font(50); m = "COMMENT YOUR ANSWER"; w = d.textlength(m, font=f3); d.text(((W - w) / 2, yy + 22), m, font=f3, fill=motor.SARI)
            f4 = motor.font(46); m = "FOLLOW · NEXT: THE FRENCH PRESIDENT IS A PRINCE"; w = d.textlength(m, font=f4)
            d.rounded_rectangle(((W - w) / 2 - 24, 1300, (W + w) / 2 + 24, 1366), 14, fill=(220, 30, 40, 230)); d.text(((W - w) / 2, 1304), m, font=f4, fill=(255, 255, 255))
        d.text((28, H - 46), motor.KAYNAK, font=motor.font(22), fill=(255, 255, 255, 150))
        img.convert("RGB").save(os.path.join(gd, f"{fi:05d}.jpg"), quality=90)
    efekt = os.path.join(tmp, "wh.wav"); motor.whoosh_izi([0.0, zam[1][0], s3a], toplam, efekt)
    ses = os.path.join(tmp, "ses.m4a"); motor.ses_karis(anlatim, None, toplam, ses, efekt)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(gd, "%05d.jpg"), "-i", ses,
                    "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", cikti], check=True)
    print("tamam", cikti, round(toplam, 1))


if __name__ == "__main__":
    main(sys.argv[1])
