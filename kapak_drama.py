"""Duygusal kapak: parşömen zemin + büyük ağlayan top + kale + büyük yazı.
Kullanım: python3 kapak_drama.py <bayrak_ana> <bayrak_rakip> "<ÜST YAZI>" "<ALT YAZI>" cikti_dikey.jpg cikti_yatay.jpg"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "motor"))
import motor, drama, drama3, evrim
W, H = motor.W, motor.H
ana, rakip, ust, alt, cd, cy = sys.argv[1:7]
sapka_ana = sys.argv[7] if len(sys.argv) > 7 else "sarik"; sapka_rak = sys.argv[8] if len(sys.argv) > 8 else "migfer"
sapka_ana = False if sapka_ana == "yok" else sapka_ana; sapka_rak = False if sapka_rak == "yok" else sapka_rak
taban = os.getcwd()
img = drama3.kagit().copy().convert("RGBA")
img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (30, 20, 10, 70)))
drama3.kale_ciz(img, 300, 1150, drama.bayrak(rakip, taban), 3.2, True); drama3.alev(img, 300, 990, 0.7, 3.0)
tb = drama3.top3(drama.bayrak(ana, taban), 760, "uzgun", 0.55, sapka_ana, 0, (-0.6, -0.2), False)
img.alpha_composite(tb, (W - 760 + 60, 820))
rk = drama3.top3(drama.bayrak(rakip, taban), 300, "sinsi", 0, sapka_rak, 0, (1, 0.3), False)
img.alpha_composite(rk, (40, 560))
drama2 = __import__("drama2"); drama2.kul(img, 3.0, 80)
d = ImageDraw.Draw(img)
evrim.yazi_ortala(d, ust, 160, 230, motor.SARI)
evrim.yazi_ortala(d, alt, 420, 120, (255, 255, 255))
img.convert("RGB").save(cd, quality=92)
# yatay (1280x720): dikeyden kırp + yeniden diz
y = Image.new("RGB", (1280, 720)); kag = drama3.kagit().resize((1280, 2276)).crop((0, 700, 1280, 1420)); y.paste(kag, (0, 0))
yy = y.convert("RGBA"); yy = Image.alpha_composite(yy, Image.new("RGBA", (1280, 720), (30, 20, 10, 70)))
tb2 = tb.resize((560, 560)); yy.alpha_composite(tb2, (700, 150)); yy.alpha_composite(rk.resize((220, 220)), (560, 60))
d = ImageDraw.Draw(yy)
for txt, yp, sz, col in ((ust, 80, 170, motor.SARI), (alt, 300, 90, (255, 255, 255))):
    f = motor.font(sz); d.text((50, yp), txt, font=f, fill=col, stroke_width=9, stroke_fill=(0, 0, 0))
yy.convert("RGB").save(cy, quality=92)
print("ok")
