"""BPL için 16:9 belgesel haritaları (uydu altlık, rota, etiket). Taslak üretici."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
import motor

motor.W, motor.H = 1920, 1080
W, H = 1920, 1080
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor", "font")
F_BASLIK = ImageFont.truetype(os.path.join(FONT, "anton.ttf"), 64)
F_YER = ImageFont.truetype(os.path.join(FONT, "oswald.ttf"), 34)
F_NOT = ImageFont.truetype(os.path.join(FONT, "oswald.ttf"), 28)
SARI = (255, 214, 0)


def kamera(noktalar, pay=0.18):
    xs = [p[0] for p in noktalar]; ys = [p[1] for p in noktalar]
    z = 9.0
    while z > 1.5:
        x0, y0 = motor.merc(min(xs), max(ys), z); x1, y1 = motor.merc(max(xs), min(ys), z)
        if (x1 - x0) <= W * (1 - 2 * pay) and (y1 - y0) <= H * (1 - 2 * pay):
            break
        z -= 0.05
    x0, y0 = motor.merc(min(xs), max(ys), z); x1, y1 = motor.merc(max(xs), min(ys), z)
    lon, lat = motor.merc_ters((x0 + x1) / 2, (y0 + y1) / 2, z)
    return (lon, lat, z)


def ciz(baslik, yerler, rotalar, notlar, cikti, ekstra=()):
    tum = [p for _, p, *_ in yerler] + [p for r in rotalar for p in r["pts"]] + list(ekstra)
    kam = kamera(tum)
    img = motor.arka_plan(kam)
    img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.10).convert("RGBA")
    # eski belgesel tonu: hafif sepya
    gri = img.convert("L").convert("RGB")
    img = Image.blend(img.convert("RGB"), Image.merge("RGB", [gri.split()[0].point(lambda v: min(255, v * 1.08)),
                                                          gri.split()[0], gri.split()[0].point(lambda v: v * 0.86)]), 0.55).convert("RGBA")
    X, Y = motor.merc(kam[0], kam[1], kam[2])
    P = lambda lon, lat: (motor.merc(lon, lat, kam[2])[0] - X + W / 2, motor.merc(lon, lat, kam[2])[1] - Y + H / 2)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for r in rotalar:
        pts = [P(*p) for p in r["pts"]]
        if r.get("kesik"):
            for j in range(len(pts) - 1):
                a, b = pts[j], pts[j + 1]; L = math.dist(a, b); n = max(1, int(L // 26))
                for k in range(n):
                    if k % 2 == 0:
                        t0, t1 = k / n, min(1, (k + 1) / n)
                        d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                                (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=r.get("renk", SARI) + (255,), width=6)
        else:
            d.line(pts, fill=(0, 0, 0, 150), width=12, joint="curve")
            d.line(pts, fill=r.get("renk", SARI) + (255,), width=6, joint="curve")
        if r.get("ad"):
            m = pts[len(pts) // 2]
            w = d.textlength(r["ad"], font=F_NOT)
            mx = (pts[0][0] + pts[-1][0]) / 2; my = (pts[0][1] + pts[-1][1]) / 2 + 30
            d.rounded_rectangle((mx - w / 2 - 12, my, mx + w / 2 + 12, my + 44), 8, fill=(0, 0, 0, 170))
            d.text((mx - w / 2, my + 2), r["ad"], font=F_NOT, fill=(255, 255, 255))
    for ad, p, *yon in yerler:
        x, y = P(*p)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=SARI + (255,), outline=(0, 0, 0, 255), width=3)
        w = d.textlength(ad, font=F_YER)
        sag = (yon[0] if yon else "sag") == "sag"
        tx = x + 18 if sag else x - 18 - w
        d.text((tx, y - 22), ad, font=F_YER, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
    for metin, p in notlar:          # yaklaşık bölge: kesikli halka + etiket
        x, y = P(*p); r = 46
        for a in range(0, 360, 20):
            d.arc((x - r, y - r, x + r, y + r), a, a + 11, fill=(230, 60, 50, 255), width=5)
        w = d.textlength(metin, font=F_NOT)
        d.text((x + r + 12, y - 18), metin, font=F_NOT, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 110), fill=(0, 0, 0, 160))
    d.text((60, 18), baslik, font=F_BASLIK, fill=(255, 255, 255))
    d.text((W - 560, H - 42), "Sentinel-2 cloudless 2016 © EOX (CC BY 4.0)", font=ImageFont.truetype(os.path.join(FONT, "oswald.ttf"), 22), fill=(220, 220, 220))
    img.convert("RGB").save(cikti, quality=90)
    print(cikti)


if __name__ == "__main__":
    os.makedirs("harita", exist_ok=True)
    # 0..360 boylam (180°'yi geçen rotalar için)
    OAHU = (360 - 157.84, 21.52); PALMYRA = (360 - 162.08, 5.88); FUNAFUTI = (179.2, -8.52); NAURU = (166.93, -0.52)
    KWAJ = (167.73, 9.19); MALOELAP = (171.1, 8.7); OFUNA = (139.53, 35.35); CRASH = (360 - 160.3, 13.5)
    ciz("1943: HAWAII · FUNAFUTI · NAURU", [("Oahu", OAHU), ("Funafuti", FUNAFUTI), ("Nauru", NAURU, "sol")],
        [{"pts": [OAHU, FUNAFUTI]}, {"pts": [FUNAFUTI, NAURU], "renk": (230, 60, 50), "ad": "Raid on Nauru"}], [], "harita/H1_hawaii_funafuti_nauru.jpg")
    ciz("MAY 27, 1943: THE SEARCH FLIGHT", [("Oahu (Kualoa Field)", OAHU), ("Palmyra", PALMYRA)],
        [{"pts": [OAHU, PALMYRA], "kesik": True}], [("Approximate crash area", CRASH)], "harita/H2_arama_ucusu.jpg")
    ciz("47 DAYS ADRIFT", [("Oahu", OAHU), ("Marshall Islands", MALOELAP, "sol")],
        [{"pts": [CRASH, (190.0, 11.5), (180.0, 10.0), MALOELAP], "kesik": True, "ad": "About 2,000 miles"}],
        [("Crash area", CRASH)], "harita/H3_surukleme.jpg", ekstra=[PALMYRA])
    ciz("PRISONERS: KWAJALEIN TO JAPAN", [("Kwajalein", KWAJ), ("Ofuna, Japan", OFUNA, "sol")],
        [{"pts": [KWAJ, (155.0, 22.0), OFUNA]}], [], "harita/H4_kwajalein_ofuna.jpg")
