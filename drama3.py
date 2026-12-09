"""Aksiyonlu countryball Shorts (9:16): hareket eden/konuşan/çarpışan toplar + harita + duygu efektleri.
Kullanım: MOTOR_IS=4 python3 drama3.py drama/endulus3_tr.json cikti.mp4
Sahne: {"soz","kim"(konuşan oyuncu id ya da "N"), "zemin":"harita"|"yakin"|"siyah", "sekil":[dosya,[ad],renk] veya
        "sekiller":[[oran,dosya,[ad],renk],...], "rakip":[...], "oyuncular":{id:{bayrak,boy,mod,tac,yol:[[oran,lon,lat]] veya px:[[oran,x,y]],
        mod_seq:[[oran,mod]]}}, "carp":[[oran,"A","B","YAZI"]], "anahtar":[oran0,oran1,"A","B"], efektler: griton, kul, sarsinti...}
"""
import json, math, os, random, subprocess, sys, tempfile, wave
from PIL import ImageFont
ImageFont_truetype = ImageFont.truetype
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from shapely.geometry import box

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KOK); sys.path.insert(0, os.path.join(KOK, "motor"))
import motor  # noqa: E402
import evrim, evrim2, drama, drama2  # noqa: E402
from uret import sure  # noqa: E402

W, H, FPS = motor.W, motor.H, motor.FPS
SARI = motor.SARI


def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def kf(yol, u):
    """Anahtar kareler [[oran,a,b],...] arasında yumuşak geçiş."""
    if u <= yol[0][0]:
        return yol[0][1], yol[0][2]
    for (u0, a0, b0), (u1, a1, b1) in zip(yol, yol[1:]):
        if u <= u1:
            k = ease((u - u0) / max(u1 - u0, 1e-6)); return a0 + (a1 - a0) * k, b0 + (b1 - b0) * k
    return yol[-1][1], yol[-1][2]


def top3(fl, cap, mod, t, tac, agiz, bak, kirp):
    """Gözleri bakış yönüne dönen, göz kırpan, ağzı oynayan countryball."""
    s = cap * 2
    im = ImageOps.fit(fl, (s, s), Image.LANCZOS)
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse((6, 6, s - 6, s - 6), fill=255)
    out = Image.new("RGBA", (s, s), (0, 0, 0, 0)); out.paste(im, (0, 0), m)
    d = ImageDraw.Draw(out); d.ellipse((6, 6, s - 6, s - 6), outline=(0, 0, 0, 255), width=int(s * .03))
    par = Image.new("RGBA", (s, s), (0, 0, 0, 0)); ImageDraw.Draw(par).ellipse((s * .22, s * .14, s * .42, s * .26), fill=(255, 255, 255, 70))
    out = Image.alpha_composite(out, par); d = ImageDraw.Draw(out)   # parlama (üstüne karıştır, delik açma)
    bx, by = bak; ey = s * .42; er = s * .105
    for i, x in enumerate((s * .36, s * .64)):
        if kirp:
            d.line((x - er, ey, x + er, ey), fill="black", width=int(s * .025)); continue
        if mod == "uzgun":
            d.ellipse((x - er, ey - er * .45, x + er, ey + er), fill="white", outline="black", width=int(s * .015))
            d.ellipse((x - er * .35 + bx * er * .4, ey + bx * 0 + by * er * .3, x + er * .35 + bx * er * .4, ey + er * .7 + by * er * .3), fill="black")
            k = 1 if i == 0 else -1
            d.line((x - er * 1.1, ey - er * (0.5 if k == 1 else 1.2), x + er * 1.1, ey - er * (1.2 if k == 1 else 0.5)), fill="black", width=int(s * .025))
            if i == 0:
                ty = ey + er + (t * 160 % (s * .32))
                d.ellipse((x - er * .35, ty, x + er * .35, ty + er * .75), fill=(90, 170, 255, 255), outline=(0, 60, 140, 255), width=3)
        elif mod == "sok":
            d.ellipse((x - er * 1.25, ey - er * 1.25, x + er * 1.25, ey + er * 1.25), fill="white", outline="black", width=int(s * .015))
            d.ellipse((x - er * .22 + bx * er * .3, ey - er * .22, x + er * .22 + bx * er * .3, ey + er * .22), fill="black")
        elif mod == "sinsi":
            d.chord((x - er, ey - er, x + er, ey + er), 0, 180, fill="white", outline="black", width=int(s * .015))
            d.line((x - er, ey, x + er, ey), fill="black", width=int(s * .025))
            d.ellipse((x - er * .3 + bx * er * .55, ey + er * .1, x + er * .3 + bx * er * .55, ey + er * .65), fill="black")
        elif mod == "kizgin":
            d.ellipse((x - er, ey - er, x + er, ey + er), fill="white", outline="black", width=int(s * .015))
            d.ellipse((x - er * .38 + bx * er * .4, ey - er * .1 + by * er * .3, x + er * .38 + bx * er * .4, ey + er * .6 + by * er * .3), fill="black")
            k = 1 if i == 0 else -1
            d.line((x - er * 1.3, ey - er * (1.5 if k == 1 else .5), x + er * 1.3, ey - er * (.5 if k == 1 else 1.5)), fill="black", width=int(s * .04))
        else:   # normal / gurur
            d.ellipse((x - er, ey - er, x + er, ey + er), fill="white", outline="black", width=int(s * .015))
            d.ellipse((x - er * .45 + bx * er * .4, ey - er * .35 + by * er * .35, x + er * .45 + bx * er * .4, ey + er * .55 + by * er * .35), fill="black")
            if mod == "gurur":
                d.arc((x - er * 1.1, ey - er * 2.1, x + er * 1.1, ey - er * .7), 200, 340, fill="black", width=int(s * .022))
    if agiz > 0.08:
        mw = s * .17; mh = s * .14 * agiz
        d.ellipse((s / 2 - mw / 2, s * .67 - mh / 2, s / 2 + mw / 2, s * .67 + mh / 2), fill=(60, 0, 0, 255), outline="black", width=int(s * .012))
    elif mod == "uzgun":
        d.arc((s * .42, s * .67, s * .58, s * .79), 200, 340, fill="black", width=int(s * .016))
    elif mod in ("sinsi", "gurur"):
        d.arc((s * .4, s * .58, s * .62, s * .72), 20, 160, fill="black", width=int(s * .016))
    if mod == "kizgin":   # öfke işareti
        cx, cy = s * .82, s * .16
        for a in (0, 90):
            d.arc((cx - s * .07, cy - s * .07, cx + s * .07, cy + s * .07), a + 20, a + 70, fill=(220, 0, 0, 255), width=int(s * .02))
    if tac == "sarik":   # sarık
        d.ellipse((s * .12, -s * .02, s * .88, s * .26), fill=(245, 240, 225, 255), outline="black", width=int(s * .014))
        for k in range(3):
            d.arc((s * .15, s * (.0 + k * .05), s * .85, s * (.2 + k * .05)), 190, 350, fill=(200, 190, 170, 255), width=int(s * .012))
        d.ellipse((s * .46, s * .06, s * .54, s * .14), fill=(30, 140, 70, 255), outline="black", width=3)
        tac = False
    elif tac == "migfer":   # şövalye miğferi + tüy
        d.chord((s * .14, -s * .08, s * .86, s * .4), 180, 360, fill=(170, 175, 185, 255), outline="black", width=int(s * .016))
        d.rectangle((s * .14, s * .1, s * .86, s * .14), fill=(130, 135, 145, 255), outline="black")
        d.ellipse((s * .44, -s * .16, s * .62, s * .02), fill=(200, 20, 30, 255), outline="black", width=3)
        tac = False
    if tac:
        tw = s * .42; tx = s / 2; ty = s * .0
        d.polygon([(tx - tw / 2, ty + s * .17), (tx - tw / 2, ty + s * .02), (tx - tw / 4, ty + s * .1), (tx, ty - s * .02), (tx + tw / 4, ty + s * .1),
                   (tx + tw / 2, ty + s * .02), (tx + tw / 2, ty + s * .17)], fill=SARI + (255,), outline=(0, 0, 0, 255))
    return out.resize((cap, cap), Image.LANCZOS)


_KAGIT = {}


def kagit():
    """Eski parşömen dokusu (bir kez üretilir): sıcak kâğıt rengi + lekeler + yanık kenar."""
    if "k" in _KAGIT:
        return _KAGIT["k"]
    rng = np.random.default_rng(11)
    kaba = Image.fromarray((rng.random((H // 16, W // 16)) * 255).astype("uint8")).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30))
    ince = Image.fromarray((rng.random((H, W)) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))
    k = np.asarray(kaba, dtype=np.float32) / 255; i = np.asarray(ince, dtype=np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    yanik = np.clip((r - .75) * 1.6, 0, 1)
    ton = .9 + .12 * (k - .5) + .05 * (i - .5) - .45 * yanik
    renk = np.stack([232 * ton, 212 * ton, 168 * ton], -1).clip(0, 255).astype("uint8")
    _KAGIT["k"] = Image.fromarray(renk)
    return _KAGIT["k"]


def parsomen(kam, ulk):
    """Uydu yerine eski harita: kâğıt + mürekkep kıyılar + soluk deniz taraması + sınırlar + pusula."""
    img = kagit().copy(); P = motor.ekrana(kam); gor = motor.gorunen_alan(kam)
    deniz = Image.new("L", (W, H), 255); dm = ImageDraw.Draw(deniz)
    sade = ulk.sadelik(kam[2]); gb = gor.bounds; kara = []
    for kod, g in sade.items():
        bx = ulk.kutu[kod]
        if bx[2] < gb[0] or bx[0] > gb[2] or bx[3] < gb[1] or bx[1] > gb[3]:
            continue
        gg = g.intersection(gor)
        for pp in getattr(gg, "geoms", [gg]):
            if pp.geom_type == "Polygon" and not pp.is_empty:
                pts = [P(*c) for c in pp.exterior.coords]; dm.polygon(pts, fill=0); kara.append(pts)
    # deniz: hafif mavi-gri yıkama + dalga çizgileri
    mavi = Image.blend(img, Image.new("RGB", (W, H), (150, 170, 175)), .32)
    dd = ImageDraw.Draw(mavi)
    for y in range(0, H, 26):
        for x in range(0, W, 90):
            dd.arc((x + (y // 26 % 2) * 45, y, x + 40 + (y // 26 % 2) * 45, y + 14), 200, 340, fill=(110, 125, 130), width=2)
    img = Image.composite(mavi, img, deniz)
    # kara gölgesi (kıyıdan içe koyulaşan)
    ic = deniz.point(lambda v: 255 - v).filter(ImageFilter.GaussianBlur(18))
    koyu = Image.blend(img, Image.new("RGB", (W, H), (150, 120, 80)), .18)
    img = Image.composite(img, koyu, ic)
    d = ImageDraw.Draw(img)
    kenar = deniz.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))
    img.paste((80, 55, 35), mask=kenar)                                  # kıyı çizgisi (koyu mürekkep)
    # pusula
    cx, cy, r = W - 150, 420, 70
    for k_ in range(8):
        a = k_ * math.pi / 4; L = r if k_ % 2 == 0 else r * .55
        d.polygon([(cx, cy), (cx + math.cos(a + .18) * L * .3, cy + math.sin(a + .18) * L * .3), (cx + math.cos(a) * L, cy + math.sin(a) * L)], fill=(90, 60, 35) if k_ % 2 == 0 else (190, 150, 90), outline=(70, 45, 25))
    d.ellipse((cx - r * .2, cy - r * .2, cx + r * .2, cy + r * .2), outline=(70, 45, 25), width=3)
    d.text((cx - 10, cy - r - 40), "N", font=motor.font(36), fill=(70, 45, 25))
    # altın çerçeve
    for k_, (pad, w_) in enumerate(((22, 6), (36, 2))):
        d.rectangle((pad, 112 + pad, W - pad, H - 112 - pad), outline=(185, 145, 60), width=w_)
    return img


def asker(d, x, y, sc, tip, kalkan, adim, ol=0.0, yon=1):
    """Minyatür asker: dönemin kıyafeti (sarik: Endülüs/Mağribi, sovalye: Kastilya, yeniceri, roma)."""
    if ol > 0:   # düşen asker: yana yatar
        d.line((x - 10 * sc, y, x + 10 * sc, y - 2 * sc), fill=(60, 50, 40, int(255 * (1 - ol * .5))), width=int(5 * sc)); return
    ac = math.sin(adim) * 4 * sc
    d.line((x, y - 6 * sc, x - ac, y + 6 * sc), fill=(40, 30, 25, 255), width=int(3 * sc))       # bacaklar
    d.line((x, y - 6 * sc, x + ac, y + 6 * sc), fill=(40, 30, 25, 255), width=int(3 * sc))
    govde = {"sarik": (235, 225, 200), "sovalye": (160, 165, 175), "yeniceri": (190, 30, 40), "roma": (180, 40, 40)}.get(tip, (120, 120, 120))
    d.rectangle((x - 4 * sc, y - 16 * sc, x + 4 * sc, y - 5 * sc), fill=govde + (255,), outline=(0, 0, 0, 255))
    d.ellipse((x - 3.5 * sc, y - 23 * sc, x + 3.5 * sc, y - 16 * sc), fill=(225, 185, 150, 255), outline=(0, 0, 0, 255))
    if tip == "sarik":
        d.ellipse((x - 4.5 * sc, y - 26 * sc, x + 4.5 * sc, y - 20 * sc), fill=(250, 248, 240, 255), outline=(0, 0, 0, 255))
    elif tip == "sovalye":
        d.chord((x - 4.5 * sc, y - 27 * sc, x + 4.5 * sc, y - 17 * sc), 180, 360, fill=(150, 155, 165, 255), outline=(0, 0, 0, 255))
        d.line((x, y - 27 * sc, x, y - 31 * sc), fill=(200, 20, 30, 255), width=int(2 * sc))
    elif tip == "yeniceri":
        d.polygon([(x - 4 * sc, y - 21 * sc), (x + 4 * sc, y - 21 * sc), (x + 1 * sc, y - 32 * sc)], fill=(245, 245, 245, 255), outline=(0, 0, 0, 255))
    elif tip == "roma":
        d.chord((x - 4.5 * sc, y - 27 * sc, x + 4.5 * sc, y - 17 * sc), 180, 360, fill=(200, 160, 60, 255), outline=(0, 0, 0, 255))
        d.arc((x - 4 * sc, y - 33 * sc, x + 4 * sc, y - 25 * sc), 180, 360, fill=(200, 20, 30, 255), width=int(2 * sc))
    d.line((x + 6 * sc * yon, y - 30 * sc, x + 6 * sc * yon, y + 4 * sc), fill=(90, 70, 40, 255), width=int(2 * sc))   # mızrak
    d.polygon([(x + 6 * sc * yon - 2 * sc, y - 30 * sc), (x + 6 * sc * yon + 2 * sc, y - 30 * sc), (x + 6 * sc * yon, y - 35 * sc)], fill=(200, 200, 210, 255))
    d.ellipse((x - 9 * sc * yon - 4 * sc, y - 15 * sc, x - 9 * sc * yon + 4 * sc, y - 5 * sc), fill=tuple(kalkan) + (255,), outline=(0, 0, 0, 255))  # kalkan


def ordu_ciz(img, P, o, u, t, sn):
    d = ImageDraw.Draw(img)
    lo, la = kf(o["yol"], u); x0, y0 = P(lo, la)
    lo2, la2 = kf(o["yol"], min(1, u + .02)); x1, _ = P(lo2, la2)
    yuruyor = abs(x1 - x0) > .5 or abs(P(lo2, la2)[1] - y0) > .5
    yon = 1 if (x1 - x0) >= 0 else -1
    sc = o.get("olcek", 2.2); n = o.get("sayi", 12); sut = o.get("sutun", 4)
    ol_bas = o.get("ol", None)
    for i in range(n):
        r, c = divmod(i, sut)
        x = x0 + (c - sut / 2) * 24 * sc * 0.55 + (r % 2) * 6 * sc
        y = y0 + r * 14 * sc * 0.6
        ol = 0.0
        if ol_bas is not None and u >= ol_bas + (i % 5) * .03:
            ol = min(1, (u - ol_bas) * sn / .4)
        adim = t * 12 + i if yuruyor else 0
        asker(d, x, y, sc, o["tip"], o.get("kalkan", (200, 30, 40)), adim, ol, yon)
    if o.get("sancak") is not None:   # öndeki sancak
        fx = x0 + yon * (sut / 2 + 1) * 24 * sc * .55; fy = y0 - 10 * sc
        d.line((fx, fy, fx, fy - 60 * sc * .6), fill=(70, 50, 30, 255), width=int(3 * sc))
        fl = o["sancak"].resize((int(36 * sc * .7), int(24 * sc * .7)))
        dalga = int(math.sin(t * 6) * 2)
        img.alpha_composite(fl.convert("RGBA"), (int(fx), int(fy - 60 * sc * .6 + dalga)))


def kale_ciz(img, x, y, fl, sc=1.0, yanik=False):
    d = ImageDraw.Draw(img); w = 70 * sc; h = 46 * sc
    renk = (110, 100, 90, 255) if yanik else (215, 195, 160, 255)
    d.rectangle((x - w / 2, y - h, x + w / 2, y), fill=renk, outline=(0, 0, 0, 255), width=3)
    for k in range(5):   # mazgallar
        d.rectangle((x - w / 2 + k * w / 4.5, y - h - 9 * sc, x - w / 2 + k * w / 4.5 + w / 9, y - h), fill=renk, outline=(0, 0, 0, 255))
    d.rectangle((x - 9 * sc, y - 22 * sc, x + 9 * sc, y), fill=(60, 40, 30, 255))
    d.line((x, y - h - 9 * sc, x, y - h - 50 * sc), fill=(60, 40, 30, 255), width=3)
    img.alpha_composite(fl.resize((int(34 * sc), int(22 * sc))).convert("RGBA"), (int(x), int(y - h - 50 * sc)))


def anahtar(d, x, y, r, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py): return (x + px * ca - py * sa, y + px * sa + py * ca)
    d.ellipse((R(-r, 0)[0] - r * .45, R(-r, 0)[1] - r * .45, R(-r, 0)[0] + r * .45, R(-r, 0)[1] + r * .45), outline=SARI + (255,), width=int(r * .22))
    d.line([R(-r * .55, 0), R(r, 0)], fill=SARI + (255,), width=int(r * .22))
    for px in (r * .55, r * .85):
        d.line([R(px, 0), R(px, r * .35)], fill=SARI + (255,), width=int(r * .2))


def kilic_ciz(img, x, y, cap, aci):
    """Topun yanında tutulan kılıç; aci: derece (0 = sağa yatay)."""
    d = ImageDraw.Draw(img); L = cap * .75; a = math.radians(aci)
    hx, hy = x + math.cos(a) * cap * .42, y + math.sin(a) * cap * .42          # kabza topun kenarında
    tx, ty = hx + math.cos(a) * L, hy + math.sin(a) * L                          # uç
    nx, ny = -math.sin(a), math.cos(a); w = cap * .045
    d.polygon([(hx + nx * w, hy + ny * w), (tx, ty), (hx - nx * w, hy - ny * w)], fill=(225, 230, 240, 255), outline=(40, 40, 50, 255))
    d.line((hx, hy, tx, ty), fill=(255, 255, 255, 200), width=2)
    gw = cap * .14
    d.line((hx + nx * gw, hy + ny * gw, hx - nx * gw, hy - ny * gw), fill=(200, 160, 40, 255), width=int(cap * .045))   # siper
    d.line((hx, hy, hx - math.cos(a) * cap * .14, hy - math.sin(a) * cap * .14), fill=(90, 50, 25, 255), width=int(cap * .06))  # kabza
    return tx, ty


def kivilcim(img, x, y, k):
    d = ImageDraw.Draw(img); rnd = random.Random(int(x + y))
    for i in range(14):
        a = rnd.uniform(0, 6.28); r0 = 10 + 90 * k * rnd.uniform(.5, 1); r1 = r0 + 30
        d.line((x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1), fill=(255, 230, 120, int(255 * (1 - k))), width=5)
    rr = 40 * (1 - k) + 10
    d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 220, int(220 * (1 - k))))


def clang_izi(anlar, sure_, yol):
    """Kılıç çarpışma (metal) sesi: uyumsuz kısmi tonlar, hızlı sönüm."""
    sr = 48000; n = int(sure_ * sr); out = np.zeros(n)
    for t0 in anlar:
        b = int(t0 * sr); m = min(n - b, int(1.2 * sr))
        if m <= 0:
            continue
        tt = np.arange(m) / sr; sig = np.zeros(m)
        for f, a, dk in ((1180, 1, 6), (1730, .7, 8), (2650, .5, 10), (3920, .35, 14), (5100, .2, 18)):
            sig += a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * dk)
        sig += np.random.default_rng(int(t0 * 100)).standard_normal(m) * np.exp(-tt * 60) * .5
        out[b:b + m] += sig
    out = out / (np.abs(out).max() + 1e-9) * .7
    with wave.open(yol, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((out * 32767).astype("<i2").tobytes())


def duygusal_muzik(sure_, yol, sessiz):
    """Sakin, duygusal yaylı altyapı (Am–F–C–G) + yumuşak melodi + yankı. Davul yok."""
    sr = 48000; n = int(sure_ * sr); t = np.arange(n) / sr; out = np.zeros(n)
    A = 110.0
    ak = [(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5)]          # Am F C G (A'ya göre yarım ton)
    blok = 4.0
    for i in range(int(sure_ / blok) + 2):
        b0 = int(i * blok * sr); b1 = min(n, int((i + 1) * blok * sr + sr * 1.5))
        if b0 >= n:
            break
        tt = t[b0:b1] - t[b0]; z = np.minimum(1, tt / 1.6) * np.minimum(1, np.maximum(0, (blok + 1.5 - tt) / 1.5))
        for st in ak[i % 4]:
            f = A * 2 ** (st / 12) * 2
            for det in (-.4, 0, .4):   # hafif akortsuz üç ses = yaylı korosu
                ff = f + det
                out[b0:b1] += z * (np.sin(2 * np.pi * ff * tt) + .35 * np.sin(2 * np.pi * 2 * ff * tt) + .15 * np.sin(2 * np.pi * 3 * ff * tt)) * .09
        bas = A * 2 ** (ak[i % 4][0] / 12)
        out[b0:b1] += z * np.sin(2 * np.pi * bas * tt) * .25
    mel = [12, 10, 7, 8, 7, 5, 3, 5, 7, 3, 2, 0]
    nt = 2.0
    for k in range(int(sure_ / nt)):
        b0 = int(k * nt * sr); m = min(n - b0, int(nt * 1.6 * sr))
        if m <= 0:
            break
        tt = np.arange(m) / sr; f = A * 4 * 2 ** (mel[k % len(mel)] / 12)
        vib = 1 + .004 * np.sin(2 * np.pi * 5 * tt)
        out[b0:b0 + m] += np.sin(2 * np.pi * f * vib * tt) * np.minimum(1, tt / .4) * np.exp(-tt * .9) * .22
    ek = np.zeros_like(out)   # basit yankı
    for gec, g in ((.11, .35), (.23, .25), (.37, .18), (.53, .12)):
        k = int(gec * sr); ek[k:] += out[:-k] * g
    out = out + ek
    kaz = np.ones(n)
    for a, b in sessiz:
        ia, ib = int(a * sr), int(b * sr)
        seg = kaz[max(0, ia - sr // 2):ia]; kaz[max(0, ia - sr // 2):ia] = np.linspace(1, .04, len(seg))
        kaz[ia:ib] = .04; seg = kaz[ib:ib + sr]; kaz[ib:ib + sr] = np.linspace(.04, 1, len(seg))
    out = out * kaz; out = out / (np.abs(out).max() + 1e-9) * .8
    with wave.open(yol, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((out * 32767).astype("<i2").tobytes())


def yagmur(img, t, yogun=320):
    d = ImageDraw.Draw(img); rnd = random.Random(3)
    for i in range(yogun):
        x = (rnd.uniform(0, W) + t * 180) % W; y = (rnd.uniform(0, H) + t * rnd.uniform(1400, 2000)) % H; L = rnd.uniform(25, 55)
        d.line((x, y, x - L * .25, y + L), fill=(235, 240, 255, 210), width=3)
    return Image.alpha_composite(img, Image.new("RGBA", (W, H), (15, 25, 45, 90)))


def alev(img, x, y, t, sc=1.0):
    """Kale üstünde titreyen alevler + duman."""
    d = ImageDraw.Draw(img); rnd = random.Random(int(x))
    for k in range(5):
        ox = (k - 2) * 14 * sc; h = (40 + 25 * math.sin(t * 9 + k * 1.7)) * sc
        d.polygon([(x + ox - 12 * sc, y), (x + ox, y - h), (x + ox + 12 * sc, y)], fill=(255, 120 + k * 15, 20, 230))
        d.polygon([(x + ox - 6 * sc, y), (x + ox, y - h * .6), (x + ox + 6 * sc, y)], fill=(255, 230, 90, 240))
    for k in range(4):
        py = y - 60 * sc - ((t * 40 + k * 30) % 120) * sc; r = (14 + k * 6) * sc
        d.ellipse((x - r + 10 * math.sin(t + k), py - r, x + r + 10 * math.sin(t + k), py + r), fill=(70, 65, 60, 110))


def gunbatimi(img, k=1.0):
    gr = Image.new("RGBA", (1, H)); gr.putdata([(255, int(120 + 60 * (yy / H)), int(60 + 80 * (yy / H)), int(70 * k)) for yy in range(H)])
    return Image.alpha_composite(img, gr.resize((W, H)))


def ortam_izi(araliklar, sure_, yol):
    """Ortam sesleri: ruzgar, yagmur, nal, kalabalik, ates. araliklar=[(tip,bas,bit),...]"""
    sr = 48000; n = int(sure_ * sr); out = np.zeros(n); rng = np.random.default_rng(5)
    def lp(x, a):   # tek kutuplu alçak geçiren
        y = np.zeros_like(x); acc = 0.0
        for i in range(len(x)):
            acc += a * (x[i] - acc); y[i] = acc
        return y
    for tip, a, b in araliklar:
        ia, ib = int(a * sr), min(n, int(b * sr)); m = ib - ia
        if m <= 0:
            continue
        tt = np.arange(m) / sr; z = np.minimum(1, tt / .6) * np.minimum(1, (tt[-1] - tt + 1e-9) / .6)
        if tip == "ruzgar":
            sig = lp(rng.standard_normal(m), .02) * (0.6 + 0.4 * np.sin(2 * np.pi * .23 * tt)) * 6
        elif tip == "yagmur":
            sig = (rng.standard_normal(m) - lp(rng.standard_normal(m), .3)) * .35
        elif tip == "ates":
            sig = lp(rng.standard_normal(m), .15) * 1.5 + (rng.random(m) > .9993) * rng.standard_normal(m) * 3
        elif tip == "kalabalik":
            sig = lp(rng.standard_normal(m), .08) * 3 * (0.7 + 0.3 * np.sin(2 * np.pi * 1.3 * tt) * np.sin(2 * np.pi * .4 * tt))
        elif tip == "nal":
            sig = np.zeros(m); per = int(.19 * sr)
            for k in range(0, m, per):
                ln = min(m - k, int(.05 * sr)); q = np.arange(ln) / sr
                sig[k:k + ln] += np.sin(2 * np.pi * (300 + 200 * (k // per % 2)) * q) * np.exp(-q * 70)
        else:
            continue
        out[ia:ib] += sig * z
    out = out / (np.abs(out).max() + 1e-9) * .6
    with wave.open(yol, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((out * 32767).astype("<i2").tobytes())


def imza_muzik(yol, sure_):
    """Kanalın 2 sn'lik imza melodisi: derin vuruş + yükselen üç nota (zil/arp)."""
    sr = 48000; n = int(sure_ * sr); out = np.zeros(n)
    tt = np.arange(int(1.2 * sr)) / sr
    out[:len(tt)] += np.sin(2 * np.pi * (40 + 60 * np.exp(-tt * 12)) * tt) * np.exp(-tt * 3) * .9
    for k, f in enumerate((440.0, 554.37, 659.25)):
        b = int((.15 + k * .22) * sr); q = np.arange(int(1.4 * sr)) / sr; e = min(n, b + len(q))
        out[b:e] += (np.sin(2 * np.pi * f * q) + .3 * np.sin(2 * np.pi * 2.76 * f * q))[:e - b] * np.exp(-q * 3)[:e - b] * .35
    out = out / (np.abs(out).max() + 1e-9) * .7
    with wave.open(yol, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((out * 32767).astype("<i2").tobytes())


def thud_izi(anlar, sure_, yol):
    sr = 48000; n = int(sure_ * sr); out = np.zeros(n)
    for t0 in anlar:
        b = int(t0 * sr); m = min(n - b, int(0.5 * sr))
        if m <= 0:
            continue
        tt = np.arange(m) / sr
        out[b:b + m] += np.sin(2 * np.pi * (45 + 120 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 9) + np.random.default_rng(int(t0 * 10)).standard_normal(m) * np.exp(-tt * 30) * .3
    out = out / (np.abs(out).max() + 1e-9) * .9
    with wave.open(yol, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((out * 32767).astype("<i2").tobytes())


_FOTO = {}


def _foto_yukle(yol):
    if yol not in _FOTO:
        _FOTO[yol] = ImageOps.exif_transpose(Image.open(yol)).convert("RGB")
    return _FOTO[yol]


_ULK = {}


def drama2_ulk():
    if "u" not in _ULK:
        _ULK["u"] = motor.Ulkeler()
    return _ULK["u"]


def main(js, cikti):
    b = json.load(open(js, encoding="utf-8")); taban = os.path.dirname(os.path.abspath(js))
    evrim2.TR = b.get("dil", "tr") == "tr"
    S = b["sahneler"]; sesler = b["sesler"]; fl = {}
    KIRP = b.get("kirp")

    def bayr(k):
        if k not in fl:
            fl[k] = drama.bayrak(k, taban)
        return fl[k]

    def sekil(dosya, ad):
        g = evrim.yukle(dosya, ad)
        return g.intersection(box(*KIRP)) if KIRP else g
    for s in S:
        if s.get("sekil"):
            s["sekiller"] = [[0] + s["sekil"]]
        s["_sek"] = [[u, sekil(f, a), tuple(r)] for u, f, a, r in s.get("sekiller", [])]
        s["_rak"] = [sekil(f, a) for f, a in s.get("rakip", [])]
    KAM = motor.sinirla(motor.kamera_sigdir(box(*b["kamera_kutu"]), hedef=(40, 520, W - 40, 1380), doluluk=0.95, zmin=1.0, zmax=9))
    tmp = tempfile.mkdtemp(prefix="drama3_"); os.makedirs(os.path.join(tmp, "k"))
    parcalar, zam, t = [], [], 0.0
    for j, s in enumerate(S):
        v = sesler[s.get("kim", "N")] if s.get("kim", "N") in sesler else sesler["N"]
        p = os.path.join(tmp, f"{j}.mp3"); q = os.path.join(tmp, f"{j}.wav")
        drama2.tts(s["soz"], p, v["ses"], v.get("hiz", "+0%"), v.get("perde", "+0Hz")); evrim2.kirp_wav(p, q)
        s["_zarf"] = drama2.zarf(q); s["_konus"] = sure(q)
        d = sure(q) + s.get("ek", 0.3); parcalar.append(q)
        ek = os.path.join(tmp, f"{j}_e.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{d - sure(q):.3f}", ek], check=True); parcalar.append(ek)
        zam.append((t, t + d)); t += d
    toplam = t + 2.8
    with open(os.path.join(tmp, "l.txt"), "w") as f:
        for q in parcalar:
            f.write(f"file '{q}'\n")
    anlatim = os.path.join(tmp, "anlatim.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-c", "copy", anlatim], check=True)
    carpmalar = [zam[j][0] + c[0] * (zam[j][1] - zam[j][0]) for j, s in enumerate(S) for c in s.get("carp", [])]

    def kare(fi):
        t = fi / FPS
        j = 0
        while j < len(zam) - 1 and t >= zam[j][1]:
            j += 1
        s = S[j]; yerel = t - zam[j][0]; sn = zam[j][1] - zam[j][0]; u = yerel / sn
        env = s["_zarf"][min(len(s["_zarf"]) - 1, int(yerel * FPS))] if yerel < s["_konus"] else 0.0
        # çarpışma etkisi
        sars = 0.0; flas = 0.0; cyazi = None
        for c in s.get("carp", []):
            dt = (u - c[0]) * sn
            if 0 <= dt < 0.45:
                sars = max(sars, (1 - dt / 0.45) * .35); flas = max(flas, (1 - dt / 0.18) * .3)
            if 0 <= dt < 1.4 and len(c) > 3:
                cyazi = (c[3], dt)
        zemin = s.get("zemin", "harita")
        if zemin == "foto":
            fo = _foto_yukle(os.path.join(taban, s["dosya"]))
            sc_ = H / fo.height * 1.05; fw = int(fo.width * sc_)
            big = fo.resize((fw, int(fo.height * sc_)), Image.LANCZOS)
            px0 = s.get("pan", [0.15, 0.55]); xo = int((fw - W) * (px0[0] + (px0[1] - px0[0]) * ease(u)))
            img = big.crop((xo, (big.height - H) // 2, xo + W, (big.height - H) // 2 + H)).convert("RGBA")
            gr = Image.new("L", (1, H)); gr.putdata([int(max(0, (yy - H * .55) / (H * .45)) * 200) for yy in range(H)])
            img = Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, gr.resize((W, H)))
            if s.get("parlak"):
                from PIL import ImageEnhance
                img = ImageEnhance.Brightness(img.convert("RGB")).enhance(s["parlak"]).convert("RGBA")
            if s.get("sepya"):
                g_ = ImageOps.grayscale(img.convert("RGB")); img = Image.blend(img, ImageOps.colorize(g_, (40, 25, 10), (240, 220, 180)).convert("RGBA"), .35)
            if s.get("gunbatimi"):
                img = gunbatimi(img, .7)
            if yerel < .6:
                img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, yerel / .6)
            d = ImageDraw.Draw(img); pop = ease(yerel / .3)
            if s.get("yil"):
                evrim.yazi_ortala(d, s["yil"], 160, int(150 * (.75 + .25 * pop)), SARI)
            if s.get("yazi"):
                evrim.yazi_ortala(d, evrim2.BUYUK(s["yazi"]), 340, int(96 * (.8 + .2 * pop)), (255, 255, 255))
            if s.get("kredi"):
                d.text((40, H - 150), s["kredi"], font=motor.font(24), fill=(230, 230, 230))
            if t < zam[-1][1]:
                evrim2.altyazi(d, s["soz"], yerel, sn)
        elif zemin == "mektup":
            img = kagit().copy().convert("RGBA")
            img = Image.blend(img, Image.new("RGBA", (W, H), (255, 240, 210, 255)), .25)
            d = ImageDraw.Draw(img)
            for yy in range(590, H - 240, 118):   # sayfa çizgileri
                d.line((110, yy, W - 110, yy), fill=(150, 125, 95, 110), width=2)
            fh = ImageFont_truetype(os.path.join(KOK, "motor", "font", "caveat.ttf"), 100)
            if s.get("baslik_m"):
                d.text((120, 400), s["baslik_m"], font=ImageFont_truetype(os.path.join(KOK, "motor", "font", "caveat.ttf"), 76), fill=(90, 50, 30))
            metin = s["mektup"]; kac = int(len(metin) * min(1.0, yerel / max(s["_konus"], .1)))
            satirlar = []; cur = ""
            for kel in metin.split():
                if d.textlength((cur + " " + kel).strip(), font=fh) > W - 230:
                    satirlar.append(cur); cur = kel
                else:
                    cur = (cur + " " + kel).strip()
            satirlar.append(cur)
            kalan = kac; yy = 510; son_xy = (120, 510)
            for line in satirlar:
                if kalan <= 0:
                    break
                parca = line[:kalan]; kalan -= len(line) + 1
                d.text((125, yy), parca, font=fh, fill=(35, 20, 12), stroke_width=1, stroke_fill=(35, 20, 12)); son_xy = (125 + d.textlength(parca, font=fh), yy + 55); yy += 118
            if kac < len(metin):   # kalem ucu
                x, y = son_xy; d.line((x + 8, y, x + 70, y - 90), fill=(60, 40, 25), width=8); d.ellipse((x + 2, y - 4, x + 12, y + 6), fill=(20, 10, 5))
            mum = .5 + .5 * math.sin(t * 11) * math.sin(t * 7.3)
            img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (255, 170, 60, int(18 + 14 * mum))))
        elif zemin == "siyah":
            img = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(img); a = min(1.0, yerel / .6)
            f2, sat = motor.sigan_satirlar(evrim2.BUYUK(s["alinti"]), d, W - 160, 700, 96, 54)
            hh = len(sat) * f2.size * 1.22; yy = H / 2 - hh / 2 - 60
            for line in sat:
                w = d.textlength(line, font=f2); d.text(((W - w) / 2, yy), line, font=f2, fill=(255, 255, 255, int(255 * a))); yy += f2.size * 1.22
            if s.get("kaynak"):
                f3 = motor.font(42); m = s["kaynak"]; w = d.textlength(m, font=f3); d.text(((W - w) / 2, yy + 40), m, font=f3, fill=SARI + (int(255 * a),))
        else:
            zoom = KAM[2] + s.get("zoom0", 0) + s.get("zoom", 0) * ease(u) + 0.12 * u
            mer = s.get("merkez")
            kam = motor.sinirla(((mer[0] if mer else KAM[0]), (mer[1] if mer else KAM[1]), zoom))
            kam = (kam[0] + math.sin(t * 80) * 0.12 * sars, kam[1] + math.cos(t * 70) * 0.08 * sars, kam[2])
            if b.get("stil") == "parsomen":
                img = parsomen(kam, drama2_ulk())
            else:
                img = motor.arka_plan(kam); img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.3)
            if s.get("griton"):
                img = Image.blend(img, ImageOps.grayscale(img).convert("RGB"), min(.85, .3 + u))
            img = img.convert("RGBA"); P = motor.ekrana(kam)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            for rg in s["_rak"]:
                evrim.poly_ciz(d, rg, P, (120, 120, 120, 90) if b.get("stil") != "parsomen" else (110, 90, 70, 70), (220, 220, 220, 170) if b.get("stil") != "parsomen" else (90, 65, 40, 200), 3)
            if s["_sek"]:
                ak = [x for x in s["_sek"] if x[0] <= u][-1] if any(x[0] <= u for x in s["_sek"]) else s["_sek"][0]
                ki = s["_sek"].index(ak)
                if ki > 0:   # az önce kaybedilen parça griye döner
                    onceki = s["_sek"][ki - 1]; k = min(1, (u - ak[0]) * sn / .8)
                    kay = onceki[1].difference(ak[1].buffer(.03))
                    rr = tuple(int(c1 + (c2 - c1) * k) for c1, c2 in zip(onceki[2], (90, 90, 90)))
                    evrim.poly_ciz(d, kay, P, rr + (150,), (230, 230, 230, 200), 3)
                glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
                evrim.poly_ciz(dg, ak[1], P, (0, 0, 0, 0), ak[2] + (230,), 24)
                ov = Image.alpha_composite(ov, glow.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(ov)
                evrim.poly_ciz(d, ak[1], P, ak[2] + (150 if b.get("stil") != "parsomen" else 120,), (255, 255, 255, 250) if b.get("stil") != "parsomen" else (70, 40, 20, 255), 5)
            img = Image.alpha_composite(img, ov)
            if zemin == "yakin":
                img = img.filter(ImageFilter.GaussianBlur(14)); img = Image.blend(img, Image.new("RGBA", (W, H), (0, 0, 0, 255)), .35)
            # kaleler
            for kl in s.get("kaleler", []):
                bf = kl["bayrak"]
                for uu, bb in kl.get("bayrak_seq", []):
                    if u >= uu:
                        bf = bb
                kx, ky = P(kl["lon"], kl["lat"])
                kale_ciz(img, kx, ky, bayr(bf), kl.get("olcek", 1.3), kl.get("yanik_u", 9) <= u)
                if kl.get("yanik_u", 9) <= u:
                    alev(img, kx, ky - 50 * kl.get("olcek", 1.3), t, kl.get("olcek", 1.3))
                if kl.get("ad"):
                    dd = ImageDraw.Draw(img); f = motor.font(34); w = dd.textlength(kl["ad"], font=f)
                    dd.text((kx - w / 2, ky + 4), kl["ad"], font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
            for od in s.get("ordular", []):
                if od.get("sancak_bayrak"):
                    od["sancak"] = bayr(od["sancak_bayrak"])
                ordu_ciz(img, P, od, u, t, sn)
            for tz in s.get("toz", []):   # savaş tozu ve kılıç parıltısı
                if tz[0] <= u <= tz[1]:
                    tx_, ty_ = P(tz[2], tz[3]); dd = ImageDraw.Draw(img); rnd = random.Random(int(t * 10))
                    for _ in range(14):
                        rx, ry = rnd.uniform(-90, 90), rnd.uniform(-50, 30); rr = rnd.uniform(18, 40)
                        dd.ellipse((tx_ + rx - rr, ty_ + ry - rr, tx_ + rx + rr, ty_ + ry + rr), fill=(190, 170, 140, 120))
                    for _ in range(3):
                        sx, sy = tx_ + rnd.uniform(-70, 70), ty_ + rnd.uniform(-50, 10)
                        dd.line((sx - 14, sy - 14, sx + 14, sy + 14), fill=(255, 255, 220, 255), width=4)
                        dd.line((sx - 14, sy + 14, sx + 14, sy - 14), fill=(255, 255, 220, 255), width=4)
            # oyuncular
            konum = {}
            for oid, o in s.get("oyuncular", {}).items():
                if "px" in o:
                    x, y = kf(o["px"], u)
                else:
                    lo, la = kf(o["yol"], u); x, y = P(lo, la)
                konum[oid] = (x, y)
            for oid, o in s.get("oyuncular", {}).items():
                x, y = konum[oid]; cap = o.get("boy", 220)
                mod = o.get("mod", "normal")
                for uu, mm in o.get("mod_seq", []):
                    if u >= uu:
                        mod = mm
                konusuyor = s.get("kim") == oid
                ag = env if konusuyor else 0.0
                giris = ease(yerel / .35) if o.get("zipla_gir", True) else 1
                # hareket hızı -> eğilme + sekme
                if "px" in o:
                    x2, y2 = kf(o["px"], min(1, u + .02))
                else:
                    x2, y2 = P(*kf(o["yol"], min(1, u + .02)))
                hiz = x2 - x
                hop = abs(math.sin(t * 9)) * 26 if abs(hiz) > 1.5 else 0
                konus_hop = abs(math.sin(t * 14)) * 22 * ag
                bob = math.sin(t * 3 + hash(oid) % 7) * 6
                titre = math.sin(t * 60) * 7 if mod == "kizgin" and konusuyor else 0
                sq = 0.08 * ag * math.sin(t * 28) + (0.12 * (1 - giris) if giris < 1 else 0)
                diger = [konum[k] for k in konum if k != oid]
                bak = (max(-1, min(1, (diger[0][0] - x) / 300)), max(-1, min(1, (diger[0][1] - y) / 300))) if diger else (0, 0)
                kirp = (int(t * FPS + hash(oid) % 50) % 95) < 3
                tb = top3(bayr(o["bayrak"]), int(cap * (0.5 + 0.5 * giris)), mod, yerel, o.get("tac", False), ag, bak, kirp)
                tb = tb.resize((int(tb.width * (1 + sq)), int(tb.height * (1 - sq))), Image.LANCZOS)
                if abs(hiz) > 1.5:
                    tb = tb.rotate(-max(-12, min(12, hiz * .6)), expand=True, resample=Image.BICUBIC)
                elif o.get("egil"):   # yas: baş öne eğilir, yavaşça sallanır
                    eg = ease(min(1, yerel / 1.5)); tb = tb.rotate(-o.get("egil_yon", 1) * (9 * eg + 2.5 * math.sin(t * 1.6)), expand=True, resample=Image.BICUBIC)
                    y += 25 * eg
                cy_ = y - hop - konus_hop + bob - (1 - giris) * 120
                img.alpha_composite(tb, (int(x - tb.width / 2 + titre), int(cy_ - tb.height / 2)))
                if o.get("kilic"):
                    hedef = diger[0] if diger else (x + 1, y)
                    yonaci = math.degrees(math.atan2(hedef[1] - cy_, hedef[0] - x))
                    aci = yonaci - 70   # bekleme: kılıç havada
                    for c in s.get("carp", []):
                        if oid in c[1:3]:
                            dt = (u - c[0]) * sn
                            if -0.35 <= dt < 0:
                                aci = yonaci - 70 - 40 * ease((dt + .35) / .35)       # kaldır
                            elif 0 <= dt < 0.12:
                                aci = yonaci - 110 + 110 * ease(dt / .12)              # indir (vuruş)
                            elif 0.12 <= dt < 0.6:
                                aci = yonaci - 70 * ease((dt - .12) / .48)             # geri çek
                    uc = kilic_ciz(img, x + titre, cy_, cap * (0.5 + 0.5 * giris), aci)
                    o["_uc"] = uc
            for c in s.get("carp", []):   # kılıçlar çarpışınca kıvılcım
                dt = (u - c[0]) * sn
                if 0 <= dt < .35 and c[1] in konum and c[2] in konum:
                    (ax, ay), (bx_, by_) = konum[c[1]], konum[c[2]]
                    kivilcim(img, (ax + bx_) / 2, (ay + by_) / 2 - 40, dt / .35)
            # anahtar uçuşu
            if s.get("anahtar"):
                a0, a1, src, dst = s["anahtar"]
                if a0 <= u <= a1 + .3:
                    k = ease((u - a0) / (a1 - a0)); (x0, y0), (x1, y1) = konum[src], konum[dst]
                    x = x0 + (x1 - x0) * k; y = y0 + (y1 - y0) * k - math.sin(k * math.pi) * 220
                    anahtar(ImageDraw.Draw(img), x, y, 60, k * 6.28)
            if s.get("kul"):
                drama2.kul(img, t, s["kul"])
            if s.get("yagmur"):
                img = yagmur(img, t)
            if s.get("gunbatimi"):
                img = gunbatimi(img)
            d = ImageDraw.Draw(img)
            pop = ease(yerel / .2)
            if s.get("yil"):
                evrim.yazi_ortala(d, s["yil"], 150, int(150 * (.75 + .25 * pop)), SARI)
            if s.get("yazi"):
                evrim.yazi_ortala(d, evrim2.BUYUK(s["yazi"]), 330, int(96 * (.8 + .2 * pop)), (255, 255, 255))
            if cyazi:
                m, dt = cyazi; sc = 1.4 - .4 * ease(dt / .25); f = motor.font(int(120 * sc)); m = evrim2.BUYUK(m)
                w = d.textlength(m, font=f); rot = Image.new("RGBA", (int(w + 60), int(f.size * 1.6)), (0, 0, 0, 0))
                ImageDraw.Draw(rot).text((30, 10), m, font=f, fill=(255, 60, 40), stroke_width=10, stroke_fill=(0, 0, 0))
                rot = rot.rotate(-8, expand=True)
                img.alpha_composite(rot, (int(W / 2 - rot.width / 2), 470)); d = ImageDraw.Draw(img)
            if flas > 0:
                img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (255, 255, 255, int(170 * flas)))); d = ImageDraw.Draw(img)
            if t < zam[-1][1]:
                evrim2.altyazi(d, s["soz"], yerel, sn)
        drama2.bant(img); d = ImageDraw.Draw(img)
        gor_logo = t > zam[-1][1] - 0.3  # ilk karede logo yok (kaydirma)
        if b.get("logo") and gor_logo:
            f = motor.font(40); d.text((40, 34), b["logo"], font=f, fill=(255, 214, 0))
        if b.get("bolum") and gor_logo:
            f = motor.font(40); w = d.textlength(b["bolum"], font=f)
            d.rounded_rectangle((W - w - 70, 26, W - 30, 86), 12, fill=(200, 30, 40)); d.text((W - w - 50, 30), b["bolum"], font=f, fill=(255, 255, 255))
        sonb = zam[-1][1]
        if t > sonb - .1:
            aa = min(1.0, (t - sonb + .1) / .3)
            f2, sat = motor.sigan_satirlar(evrim2.BUYUK(b["soru"]), d, W - 180, 300, 84, 48)
            hh = len(sat) * f2.size * 1.18 + 120; y0 = int(H * .36 - hh / 2)
            d.rounded_rectangle((60, y0 - 30, W - 60, y0 + hh), 28, fill=(0, 0, 0, int(225 * aa)), outline=SARI + (int(255 * aa),), width=5)
            yy = y0
            for line in sat:
                w = d.textlength(line, font=f2); d.text(((W - w) / 2, yy), line, font=f2, fill=(255, 255, 255)); yy += f2.size * 1.18
            f3 = motor.font(50); m = b.get("yorum_cagri", "YORUMLARA YAZ"); w = d.textlength(m, font=f3); d.text(((W - w) / 2, yy + 22), m, font=f3, fill=SARI)
            if b.get("devam"):
                f4 = motor.font(50); m = evrim2.BUYUK(b["devam"]); w = d.textlength(m, font=f4)
                d.rounded_rectangle(((W - w) / 2 - 26, 1250, (W + w) / 2 + 26, 1330), 16, fill=(200, 30, 40, int(240 * aa))); d.text(((W - w) / 2, 1256), m, font=f4, fill=(255, 255, 255))
        d.text((28, H - 100), b.get("kaynak_yazi", "Sınırlar yaklaşık: historical-basemaps (GPL-3.0) · Uydu: Sentinel-2 cloudless, EOX (CC BY 4.0)"), font=motor.font(20), fill=(200, 200, 200, 160))
        img.convert("RGB").save(os.path.join(tmp, "k", f"{fi:05d}.jpg"), quality=90)
        return fi

    n = int(toplam * FPS)
    motor.arka_plan(KAM)
    for s in S:
        if s.get("merkez"):
            motor.arka_plan(motor.sinirla((s["merkez"][0], s["merkez"][1], KAM[2] + s.get("zoom0", 0))))
    evrim._F = kare
    import multiprocessing as mp
    with mp.get_context("fork").Pool(int(os.environ.get("MOTOR_IS", "4"))) as hv:
        for k, _ in enumerate(hv.imap_unordered(evrim._cagir, range(n), chunksize=8)):
            if k % 300 == 0:
                print("kare", k, "/", n, flush=True)
    sessiz = [zam[j] for j, s in enumerate(S) if s.get("sessiz")]
    m = os.path.join(tmp, "m.wav"); duygusal_muzik(toplam, m, sessiz)
    efekt = os.path.join(tmp, "wh.wav"); motor.whoosh_izi([zam[j][0] for j, s in enumerate(S) if s.get("vurus")], toplam, efekt)
    thud = os.path.join(tmp, "th.wav"); clang_izi(carpmalar, toplam, thud)
    ort = os.path.join(tmp, "ort.wav")
    ortam_izi([(o, zam[j][0], zam[j][1]) for j, s in enumerate(S) for o in s.get("ortam", [])], toplam, ort)
    imz = os.path.join(tmp, "imz.wav"); imza_muzik(imz, toplam)
    kapi = os.path.join(tmp, "kapi.wav"); thud_izi([zam[j][0] + s["kapi"] * (zam[j][1] - zam[j][0]) for j, s in enumerate(S) if "kapi" in s], toplam, kapi)
    ses = os.path.join(tmp, "ses.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", anlatim, "-i", m, "-i", efekt, "-i", thud, "-i", ort, "-i", imz, "-i", kapi, "-filter_complex",
                    f"[0:a]apad,atrim=0:{toplam:.2f}[v];[1:a]volume=0.34[m];[2:a]volume=0.35[e];[3:a]volume=0.55[t];[4:a]volume=0.35[o2];[5:a]volume=0.5[i];[6:a]volume=0.6[k];"
                    f"[v][m][e][t][o2][i][k]amix=inputs=7:duration=first:normalize=0,afade=t=out:st={toplam - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5[o]",
                    "-map", "[o]", "-ar", "48000", ses], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "k", "%05d.jpg"), "-i", ses,
                    "-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", cikti], check=True)
    print("tamam", cikti, round(toplam, 1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
