import sys, os
sys.path.insert(0, "../.."); sys.path.insert(0, "../../motor")
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
import uzun, motor
from yerler import Cozucu
F = "../../motor/font/anton.ttf"
def yaz(d, txt, xy, s, c, sw=9):
    d.text(xy, txt, font=ImageFont.truetype(F, s), fill=c, stroke_width=sw, stroke_fill=(0, 0, 0))
# A: kapı
im = Image.open("foto/esik.jpg").convert("RGB")
w, h = im.size; kes = im.crop((0, int(h * 0.22), w, int(h * 0.22) + int(w * 9 / 16)))
A = ImageEnhance.Contrast(ImageEnhance.Color(kes.resize((1280, 720), Image.LANCZOS)).enhance(1.3)).enhance(1.1).convert("RGBA")
ov = Image.new("RGBA", A.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
for x in range(560): d.line([(x, 0), (x, 720)], fill=(0, 0, 0, int(210 * (1 - x / 560))))
A = Image.alpha_composite(A, ov); d = ImageDraw.Draw(A)
yaz(d, "1 DOOR", (45, 60), 150, (255, 255, 255)); yaz(d, "2 COUNTRIES", (45, 240), 120, (255, 214, 0))
f = ImageFont.truetype(F, 44); d.rounded_rectangle((45, 430, 540, 498), 12, fill=(220, 30, 40)); d.text((65, 432), "TOP 10 STRANGEST BORDERS", font=f, fill="white")
A.convert("RGB").save("kapak_A_kapi.jpg", quality=92)
# B: Bir Tawil uydu
coz = Cozucu(uzun.ulk_cache()); r = coz.alan("Bir Tawil"); g = r[0]; print("Bir Tawil", g.bounds)
kam = uzun.sinirla(motor.kamera_sigdir(g, hedef=(900, 160, 1860, 940), doluluk=0.55, zmin=1.0))
B = motor.arka_plan(kam).convert("RGBA"); X0, Y0 = motor.merc(kam[0], kam[1], kam[2])
P = lambda lo, la: (motor.merc(lo, la, kam[2])[0] - X0 + uzun.W / 2, motor.merc(lo, la, kam[2])[1] - Y0 + uzun.H / 2)
ov = Image.new("RGBA", B.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
for p in getattr(g, "geoms", [g]):
    pts = [P(*c) for c in p.exterior.coords]; d.polygon(pts, fill=(255, 214, 0, 70)); d.line(pts, fill=(255, 214, 0, 255), width=10)
B = Image.alpha_composite(B, ov).resize((1280, 720), Image.LANCZOS)
ov = Image.new("RGBA", B.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
for x in range(600): d.line([(x, 0), (x, 720)], fill=(0, 0, 0, int(200 * (1 - x / 600))))
B = Image.alpha_composite(B, ov); d = ImageDraw.Draw(B)
yaz(d, "NOBODY", (45, 70), 140, (255, 255, 255)); yaz(d, "WANTS THIS", (45, 230), 105, (255, 214, 0)); yaz(d, "LAND", (45, 360), 105, (255, 214, 0))
f = ImageFont.truetype(F, 44); d.rounded_rectangle((45, 520, 540, 588), 12, fill=(220, 30, 40)); d.text((65, 522), "TOP 10 STRANGEST BORDERS", font=f, fill="white")
B.convert("RGB").save("kapak_B_birtawil.jpg", quality=92)
