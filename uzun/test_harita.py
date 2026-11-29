"""Uzun bölümün sadece harita sahnelerini (seslendirmesiz) çizip kontak sayfası yapar.
Kullanım: python3 test_harita.py bolum.json cikti.jpg"""
import json, os, sys
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK); sys.path.insert(0, os.path.join(KOK, "motor"))
import uzun, motor
from yerler import Cozucu
from shapely.geometry import box
from shapely.ops import unary_union
from PIL import Image, ImageDraw
b = json.load(open(sys.argv[1]))
ulk = uzun.ulk_cache(); coz = Cozucu(ulk); renk = {}
ims = []
for no, s in enumerate(b["sahneler"]):
    if s["tip"] != "harita":
        continue
    for alan in ("vurgu", "cerceve", "etiket"):
        out = []
        for k in s.get(alan, []):
            r = coz.alan(k)
            if r is None:
                print("BULUNAMADI", no, k); continue
            out.append({"geo": r[0], "ad": (k.get("ad") if isinstance(k, dict) and k.get("ad") else r[1]).upper(), "id": r[2]})
        s["_" + alan] = out
    for v in s["_vurgu"]:
        v["renk"] = uzun.RENK[renk.setdefault(v["id"], len(renk)) % len(uzun.RENK)]
    if not s.get("etiket"):
        s["_etiket"] = s["_vurgu"]
    hedef = s.get("_cerceve") or s["_vurgu"]
    g = unary_union([motor.ana_govde(h["geo"]) for h in hedef])
    if s.get("km"):
        c = g.centroid; d = s["km"] / 111.0; g = box(c.x - d / 2, c.y - d / 4, c.x + d / 2, c.y + d / 4)
    s["_kam"] = uzun.sinirla(motor.kamera_sigdir(g, hedef=(140, 120, uzun.W - 140, uzun.H - 200), doluluk=s.get("doluluk", 0.85), zmin=1.0))
    im = uzun.harita_kare(s, 0.5, no).convert("RGB").resize((480, 270))
    ImageDraw.Draw(im).text((6, 4), str(no), fill=(255, 255, 0))
    ims.append(im)
sutun = 6; out = Image.new("RGB", (480 * sutun, 270 * ((len(ims) + sutun - 1) // sutun)))
for i, im in enumerate(ims):
    out.paste(im, ((i % sutun) * 480, (i // sutun) * 270))
out.save(sys.argv[2], quality=85); print(len(ims), "harita")
