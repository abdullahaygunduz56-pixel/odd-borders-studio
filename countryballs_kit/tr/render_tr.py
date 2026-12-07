import json, math, random, os, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1280,720,24
GEO="../geo/"
TL=json.load(open("timeline.json"))
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def fnt(s): return ImageFont.truetype(FB,s)
F34,F44,F64,F96=fnt(34),fnt(44),fnt(64),fnt(96)
os.makedirs("frames",exist_ok=True)
SS=2
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def lerp(a,b,t): return a+(b-a)*t

# ---------------- textures ----------------
def union_jack(w,h=None):
    h=h or w; im=Image.new("RGB",(w,h),"#012169"); d=ImageDraw.Draw(im); s=min(w,h); k=s/6
    d.line([(0,0),(w,h)],fill="white",width=int(k)); d.line([(0,h),(w,0)],fill="white",width=int(k))
    d.line([(0,0),(w,h)],fill="#C8102E",width=int(k/3)); d.line([(0,h),(w,0)],fill="#C8102E",width=int(k/3))
    d.rectangle([w/2-k*0.8,0,w/2+k*0.8,h],fill="white"); d.rectangle([0,h/2-k*0.8,w,h/2+k*0.8],fill="white")
    d.rectangle([w/2-k*0.45,0,w/2+k*0.45,h],fill="#C8102E"); d.rectangle([0,h/2-k*0.45,w,h/2+k*0.45],fill="#C8102E")
    return im
def star(d,cx,cy,r,n=7,fill="white"):
    pts=[]
    for i in range(n*2):
        a=math.pi*i/n-math.pi/2; rr=r if i%2==0 else r*0.45
        pts.append((cx+math.cos(a)*rr,cy+math.sin(a)*rr))
    d.polygon(pts,fill=fill)
def tex(kind,s):
    if kind=="U": return union_jack(s)
    if kind=="Z": return Image.new("RGB",(s,s),"#c1121f")
    if kind=="A":
        im=Image.new("RGB",(s,s),"#012169"); im.paste(union_jack(s//2),(int(s*0.12),int(s*0.12)))
        d=ImageDraw.Draw(im); star(d,s*0.3,s*0.78,s*0.09)
        for (x,y) in [(0.75,0.3),(0.62,0.55),(0.86,0.5),(0.75,0.8)]: star(d,s*x,s*y,s*0.05)
        return im
    if kind=="M": return Image.new("RGB",(s,s),"#c1121f")
BASE={"U":"#1f3a8a","Z":"#c1121f","A":"#012169","M":"#c1121f"}
TEXC={}
def ball(kind,r,expr="normal",mouth=0.0,look=(0,0),blink=False,acc=True):
    s=int(r*2*SS); pad=int(r*1.1*SS)
    im=Image.new("RGBA",(s+2*pad,s+2*pad),(0,0,0,0)); o=pad
    key=(kind,s)
    if key not in TEXC: TEXC[key]=tex(kind,s)
    mask=Image.new("L",(s,s),0); ImageDraw.Draw(mask).ellipse([0,0,s-1,s-1],fill=255)
    body=TEXC[key].convert("RGBA")
    # shading
    sh=Image.new("RGBA",(s,s),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    for i in range(12):
        a=int(7*i); rr=s*(0.5+i*0.045)
        sd.ellipse([s*0.35-rr,s*0.3-rr,s*0.35+rr,s*0.3+rr],outline=(0,0,0,a),width=int(s*0.05))
    body=Image.alpha_composite(body,sh)
    hl=Image.new("RGBA",(s,s),(0,0,0,0)); ImageDraw.Draw(hl).ellipse([s*0.18,s*0.1,s*0.5,s*0.32],fill=(255,255,255,70))
    body=Image.alpha_composite(body,hl.filter(ImageFilter.GaussianBlur(s*0.03)))
    im.paste(body,(o,o),mask)
    d=ImageDraw.Draw(im); lw=max(2,int(s*0.022))
    d.ellipse([o,o,o+s-1,o+s-1],outline="black",width=lw)
    # eyes
    ew,eh=s*0.2,s*0.25
    if expr=="shock": ew,eh=s*0.23,s*0.3
    lx,ly=look
    for side,ex in ((-1,0.34),(1,0.66)):
        cx=o+s*ex+lx*s*0.03; cy=o+s*0.40+ly*s*0.02
        box=[cx-ew/2,cy-eh/2,cx+ew/2,cy+eh/2]
        if blink and expr!="shock":
            d.arc([box[0],cy-eh*0.2,box[2],cy+eh*0.3],200,340,fill="black",width=lw); continue
        d.ellipse(box,fill="white",outline="black",width=lw)
        pr=ew*(0.18 if expr=="shock" else 0.27)
        px=cx+lx*ew*0.22; py=cy+eh*0.05+ly*eh*0.15
        d.ellipse([px-pr,py-pr,px+pr,py+pr],fill="black")
        d.ellipse([px-pr*0.55,py-pr*0.75,px-pr*0.05,py-pr*0.25],fill="white")
        col=BASE[kind]
        if expr=="smug":
            lid=cy-eh*0.02
            d.chord([box[0]-1,box[1]-1,box[2]+1,box[3]+1],180,360,fill=col)
            d.line([box[0],lid,box[2],lid],fill="black",width=lw)
        # brows
        bw=ew*0.62; by=cy-eh*0.68
        if expr=="angry":
            d.line([cx-bw,by-side*eh*0.12*-1 - eh*0.06, cx+bw, by+side*eh*0.12*-1 - eh*0.06],fill="black",width=int(lw*2.2))
        elif expr=="shock":
            d.arc([cx-bw,by-eh*0.35,cx+bw,by+eh*0.15],200,340,fill="black",width=int(lw*1.8))
        elif expr=="smug":
            d.line([cx-bw,by+(eh*0.08 if side<0 else -eh*0.05),cx+bw,by+(-eh*0.08 if side<0 else eh*0.02)],fill="black",width=int(lw*1.8))
        else:
            d.line([cx-bw,by,cx+bw,by-eh*0.04*side],fill="black",width=int(lw*1.6))
    # mouth
    mx,my=o+s*0.5+lx*s*0.02,o+s*0.70; mw=s*0.22
    if expr=="shock" and mouth<0.15: mouth=0.5
    if mouth>0.08:
        mh=s*0.03+s*0.15*min(1,mouth)
        d.ellipse([mx-mw/2,my-mh/2,mx+mw/2,my+mh/2],fill="#5a0d0d",outline="black",width=lw)
        if mh>s*0.06: d.chord([mx-mw/2+lw,my-mh/2+lw,mx+mw/2-lw,my+mh/2-lw],200,340,fill="white")
        if mh>s*0.09: d.ellipse([mx-mw*0.22,my+mh*0.05,mx+mw*0.22,my+mh/2-lw],fill="#d9534f")
    else:
        if expr=="smug": d.arc([mx-mw/2,my-s*0.08,mx+mw/2,my+s*0.04],20,150,fill="black",width=int(lw*1.4))
        elif expr=="angry": d.arc([mx-mw/2,my,mx+mw/2,my+s*0.1],200,340,fill="black",width=int(lw*1.4))
        else: d.arc([mx-mw/2,my-s*0.06,mx+mw/2,my+s*0.04],20,160,fill="black",width=int(lw*1.4))
    if acc and kind=="U":
        cx=o+s*0.66+lx*s*0.03; cy=o+s*0.40; rr=s*0.135
        d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],outline="#d4af37",width=int(lw*1.2))
        d.line([cx+rr*0.7,cy+rr*0.7,cx+rr*1.3,cy+rr*2.8],fill="#d4af37",width=max(1,lw//2))
        # top hat
        hw=s*0.24; top=o-s*0.02
        d.rectangle([o+s/2-hw*1.55,top+s*0.04,o+s/2+hw*1.55,top+s*0.09],fill="black")
        d.rectangle([o+s/2-hw,top-s*0.30,o+s/2+hw,top+s*0.06],fill="#111")
        d.rectangle([o+s/2-hw,top-s*0.02,o+s/2+hw,top+s*0.03],fill="#8b0000")
    if acc and kind=="Z":
        # turban
        cx=o+s/2; top=o+s*0.02
        for i,(wf,yf) in enumerate([(0.62,0.02),(0.55,-0.08),(0.44,-0.17)]):
            d.ellipse([cx-s*wf/2,top+s*yf-s*0.08,cx+s*wf/2,top+s*yf+s*0.08],fill="#f5f2ea",outline="black",width=lw)
        d.ellipse([cx-s*0.04,top-s*0.08,cx+s*0.04,top],fill="#2e7d32",outline="black",width=max(1,lw//2))
    if acc and kind=="M":
        # mini soldier: red fez
        cx=o+s/2; d.polygon([(cx-s*0.18,o+s*0.05),(cx+s*0.18,o+s*0.05),(cx+s*0.13,o-s*0.2),(cx-s*0.13,o-s*0.2)],fill="#8b0000",outline="black")
    return im.resize((im.width//SS,im.height//SS),Image.LANCZOS)

def put(img,b,cx,cy,shadow=True,ground=None):
    if shadow:
        sd=ImageDraw.Draw(img,"RGBA"); r=b.width/2/2.1
        gy=ground if ground else cy+r*0.95
        sd.ellipse([cx-r*0.8,gy-r*0.12,cx+r*0.8,gy+r*0.12],fill=(0,0,0,70))
    img.alpha_composite(b,(int(cx-b.width/2),int(cy-b.height/2)))

# ---------------- map ----------------
def load_polys(path,keep=None):
    d=json.load(open(path)); out=[]
    for f in d["features"]:
        p=f["properties"]; name=p.get("ADMIN") or ""
        if keep and not keep(p): continue
        g=f["geometry"]; polys=g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            a=np.array(poly[0]); out.append((name,a,a[:,0].min(),a[:,0].max(),a[:,1].min(),a[:,1].max()))
    return out
COUNTRIES=load_polys(GEO+"countries50.geojson")
def isl(p): return True
ZAN=[]
for f in json.load(open(GEO+"land10.geojson"))["features"]:
    g=f["geometry"]; polys=g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]
    for poly in polys:
        a=np.array(poly[0]); c=a.mean(0)
        if 39.0<c[0]<40.0 and -6.7<c[1]<-4.8 and len(a)<3000: ZAN.append(a)
EMPIRE={"United Kingdom","Ireland","Canada","Australia","New Zealand","India","Pakistan","Bangladesh","Myanmar","Sri Lanka","Malaysia","South Africa","Lesotho","Eswatini","Botswana","Zimbabwe","Zambia","Malawi","Egypt","Nigeria","Ghana","Sierra Leone","Gambia","Kenya","Uganda","Guyana","Belize","Jamaica","The Bahamas","Cyprus","Brunei","Papua New Guinea"}
def draw_map(img,clon,clat,sc,pulse=0.0,zan=False):
    d=ImageDraw.Draw(img); d.rectangle([0,0,W,H],fill="#3b6e99")
    l0=clon-W/2/sc; l1=clon+W/2/sc; b0=clat-H/2/sc; b1=clat+H/2/sc
    emp=tuple(int(lerp(a,b,pulse)) for a,b in zip((204,40,40),(240,80,80)))
    for name,a,x0,x1,y0,y1 in COUNTRIES:
        if x1<l0 or x0>l1 or y1<b0 or y0>b1: continue
        if (x1-x0)*sc<1.5 and (y1-y0)*sc<1.5: continue
        px=(a[:,0]-clon)*sc+W/2; py=(clat-a[:,1])*sc+H/2
        pts=list(zip(px.tolist(),py.tolist()))
        if len(pts)<3: continue
        d.polygon(pts,fill=emp if name in EMPIRE else (233,220,190),outline=(90,80,60))
    if zan:
        for a in ZAN:
            px=(a[:,0]-clon)*sc+W/2; py=(clat-a[:,1])*sc+H/2
            d.polygon(list(zip(px.tolist(),py.tolist())),fill=(193,18,31),outline=(255,255,255))
def geo2px(lon,lat,clon,clat,sc): return ((lon-clon)*sc+W/2,(clat-lat)*sc+H/2)

# ---------------- scenery ----------------
def sky(d,top,bot):
    for y in range(0,H,2):
        t=y/H; c=tuple(int(lerp(top[i],bot[i],t)) for i in range(3)); d.rectangle([0,y,W,y+2],fill=c)
def sea(d,y0,gt):
    d.rectangle([0,y0,W,H],fill="#2b6f9e")
    for row in range(4):
        yy=y0+15+row*50
        for i in range(-1,W//80+2):
            x=i*80+((gt*30+row*37)%80)
            d.arc([x,yy,x+60,yy+16],200,340,fill="#8cc8ec",width=3)
def beach(d,y0): d.polygon([(0,y0),(560,y0),(640,H),(0,H)],fill="#e8d39a"); d.line([(560,y0),(640,H)],fill="#c9b27a",width=4)
def palace(d,x,y,state="ok",gt=0,flag=True,pole_angle=0):
    if state=="ok":
        d.rectangle([x,y,x+400,y+230],fill="#f3ead8",outline="#6b5e45",width=4)
        d.rectangle([x+150,y-100,x+250,y],fill="#f3ead8",outline="#6b5e45",width=4)
        d.polygon([(x-15,y),(x+415,y),(x+400,y-20),(x,y-20)],fill="#d9c9a3",outline="#6b5e45")
        for i in range(5):
            for j in range(2):
                d.rounded_rectangle([x+25+i*76,y+40+j*95,x+62+i*76,y+105+j*95],radius=14,fill="#4d3b26")
    else:
        pts=[(x,y+230),(x,y+130),(x+70,y+95),(x+120,y+150),(x+190,y+70),(x+250,y+140),(x+320,y+105),(x+400,y+160),(x+400,y+230)]
        d.polygon(pts,fill="#cfc4ad",outline="#5b4e35")
        for i in range(16):
            rr=random.Random(i); rx=x+rr.randint(0,400); ry=y+190+rr.randint(0,40)
            d.ellipse([rx-16,ry-10,rx+16,ry+10],fill="#a89c84",outline="#5b4e35")
        for k in range(6):  # fire
            fx=x+40+k*65; fl=24+10*math.sin(gt*17+k*2)
            d.polygon([(fx-22,y+170),(fx,y+170-fl*3.2),(fx+22,y+170)],fill="#ff6a00")
            d.polygon([(fx-12,y+170),(fx,y+170-fl*1.8),(fx+12,y+170)],fill="#ffd000")
    if flag:
        bx,by=x+200,y-100
        L=110; a=math.radians(pole_angle)
        tx,ty=bx+math.sin(a)*L,by-math.cos(a)*L
        d.line([bx,by,tx,ty],fill="#333",width=6)
        fw=(math.cos(a)*70,math.sin(a)*70); fh=(math.sin(a)*-45*-1,0)
        wv=math.sin(gt*6)*4
        p1=(tx,ty); p2=(tx+math.cos(a)*75,ty+math.sin(a)*75+wv); p3=(p2[0]-math.sin(a)*45*-1*-1+0,p2[1]+math.cos(a)*45); p4=(tx-math.sin(a)*-45*0+math.sin(a)*45*-0,ty+45*math.cos(a))
        p3=(p2[0]-math.sin(a)*45,p2[1]+math.cos(a)*45); p4=(tx-math.sin(a)*45,ty+math.cos(a)*45)
        d.polygon([p1,p2,p3,p4],fill="#c1121f",outline="#600")
def smoke(d,x,y,gt,n=6,spread=300):
    for k in range(n):
        ph=(gt*0.35+k/n)%1.0; sx=x+((k*97)%spread); sy=y-ph*260; r=25+ph*70
        g=int(lerp(90,170,ph)); d.ellipse([sx-r,sy-r,sx+r,sy+r],fill=(g,g,g))
def ship(d,x,y,s=1.0,flash=0):
    d.polygon([(x,y),(x+230*s,y),(x+200*s,y+48*s),(x+28*s,y+48*s)],fill="#4f5a66",outline="#20262c",width=2)
    d.rectangle([x+65*s,y-42*s,x+155*s,y],fill="#6a7682",outline="#20262c")
    d.rectangle([x+95*s,y-90*s,x+118*s,y-42*s],fill="#37404a"); d.rectangle([x+125*s,y-80*s,x+143*s,y-42*s],fill="#37404a")
    d.line([x+60*s,y-15*s,x-10*s,y-28*s],fill="#20262c",width=max(2,int(7*s)))
    d.rectangle([x+200*s,y-60*s,x+203*s,y],fill="#222"); d.rectangle([x+203*s,y-60*s,x+240*s,y-38*s],fill="#ffffff")
    d.line([x+203*s,y-49*s,x+240*s,y-49*s],fill="#c8102e",width=max(2,int(5*s))); d.line([x+221*s,y-60*s,x+221*s,y-38*s],fill="#c8102e",width=max(2,int(5*s)))
    if flash>0:
        r=40*s*flash; fx,fy=x-14*s,y-30*s
        d.ellipse([fx-r,fy-r*0.6,fx+r,fy+r*0.6],fill="#ffe066"); d.ellipse([fx-r*0.5,fy-r*0.3,fx+r*0.5,fy+r*0.3],fill="white")
def yacht(d,x,y,tilt=0,sink=0,flash=0):
    y+=sink
    pts=[(x,y),(x+160,y),(x+140,y+35),(x+15,y+35)]
    c=(x+80,y+17); a=math.radians(tilt)
    rot=lambda p:(c[0]+(p[0]-c[0])*math.cos(a)-(p[1]-c[1])*math.sin(a), c[1]+(p[0]-c[0])*math.sin(a)+(p[1]-c[1])*math.cos(a))
    d.polygon([rot(p) for p in pts],fill="#f2efe6",outline="#333",width=2)
    d.polygon([rot(p) for p in [(x+50,y),(x+110,y),(x+110,y-30),(x+50,y-30)]],fill="#d8d2c2",outline="#333")
    d.line([rot((x+80,y-30)),rot((x+80,y-95))],fill="#333",width=4)
    d.polygon([rot(p) for p in [(x+80,y-95),(x+120,y-85),(x+80,y-75)]],fill="#c1121f")
    if flash>0:
        fx,fy=rot((x+165,y+5)); r=30*flash; d.ellipse([fx-r,fy-r*0.6,fx+r,fy+r*0.6],fill="#ffe066")
def explosion(d,cx,cy,t,scale=1.0):
    for col,k in (("#ff3b00",1.0),("#ff9a00",0.72),("#fff27a",0.42)):
        r=(25+t*170)*k*scale; d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=col)
    for i in range(8):
        a=i/8*2*math.pi+t; r=(60+t*240)*scale
        d.line([cx+math.cos(a)*r*0.6,cy+math.sin(a)*r*0.6,cx+math.cos(a)*r,cy+math.sin(a)*r],fill="#ffd166",width=4)
def clock(d,cx,cy,R,hh,mm):
    d.ellipse([cx-R-8,cy-R-8,cx+R+8,cy+R+8],fill="#3a2a1a"); d.ellipse([cx-R,cy-R,cx+R,cy+R],fill="#fbf6ea",outline="black",width=5)
    for h in range(60):
        a=h/60*2*math.pi; r0=0.86 if h%5 else 0.76
        d.line([cx+math.sin(a)*R*r0,cy-math.cos(a)*R*r0,cx+math.sin(a)*R*0.94,cy-math.cos(a)*R*0.94],fill="black",width=5 if h%5==0 else 2)
    ah=((hh%12)+mm/60)/12*2*math.pi; am=mm/60*2*math.pi
    d.line([cx,cy,cx+math.sin(ah)*R*0.5,cy-math.cos(ah)*R*0.5],fill="black",width=11)
    d.line([cx,cy,cx+math.sin(am)*R*0.8,cy-math.cos(am)*R*0.8],fill="black",width=6)
    d.ellipse([cx-10,cy-10,cx+10,cy+10],fill="#c1121f")
def consulate(d,x,y):
    d.rectangle([x,y,x+150,y+160],fill="#e7e2d6",outline="#555",width=3); d.polygon([(x-10,y),(x+160,y),(x+75,y-45)],fill="#9e2b25",outline="#555")
    d.rectangle([x+55,y+90,x+95,y+160],fill="#4d3b26")
    d.line([x+75,y-45,x+75,y-120],fill="#333",width=4)
    for i,c in enumerate(["black","white","#dd0000"]): d.rectangle([x+77,y-120+i*12,x+130,y-108+i*12],fill=c)
    d.text((x+8,y+20),"ALMAN",font=fnt(22),fill="#333"); d.text((x+6,y+46),"KONSOLOSLUĞU",font=fnt(16),fill="#333")

# ---------------- text fx ----------------
def text_img(text,font,fill,stroke=6,sfill="black"):
    dd=ImageDraw.Draw(Image.new("RGBA",(1,1))); bb=dd.multiline_textbbox((0,0),text,font=font,stroke_width=stroke,align="center")
    im=Image.new("RGBA",(bb[2]-bb[0]+20,bb[3]-bb[1]+20),(0,0,0,0))
    ImageDraw.Draw(im).multiline_text((10-bb[0],10-bb[1]),text,font=font,fill=fill,stroke_width=stroke,stroke_fill=sfill,align="center")
    return im
TXC={}
def pop(img,text,t,cx,cy,font=F96,fill="#ffd34d",rot=0,sfill="black"):
    if t<0: return
    key=(text,id(font),fill,sfill)
    if key not in TXC: TXC[key]=text_img(text,font,fill,sfill=sfill)
    im=TXC[key]
    s=ease(t/0.18)*(1+0.25*math.exp(-t*7)*math.cos(t*22)) if t<1.2 else 1
    if s<=0.02: return
    im2=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.LANCZOS)
    if rot: im2=im2.rotate(rot,expand=True,resample=Image.BICUBIC)
    img.alpha_composite(im2,(int(cx-im2.width/2),int(cy-im2.height/2)))
def subtitle(img,text,t,dur):
    if not text: return
    d=ImageDraw.Draw(img); words=text.split()
    lines=[];cur=[]
    for w in words:
        if d.textlength(" ".join(cur+[w]),font=F34)>W-220: lines.append(cur); cur=[w]
        else: cur.append(w)
    lines.append(cur)
    tot=sum(len(w)+1 for w in words); prog=min(1,t/max(0.1,dur*0.95))*tot
    y=H-36-len(lines)*46; acc=0
    for ln in lines:
        lw=d.textlength(" ".join(ln),font=F34); x=(W-lw)/2
        for w in ln:
            c="#ffd34d" if acc<=prog<acc+len(w)+1 else "white"
            d.text((x,y),w,font=F34,fill=c,stroke_width=5,stroke_fill="black"); x+=d.textlength(w+" ",font=F34); acc+=len(w)+1
        y+=46

def camera(img,z,cx=W/2,cy=H/2,shake=(0,0)):
    if z<=1.001 and shake==(0,0): return img
    w,h=W/z,H/z; x0=min(max(cx-w/2+shake[0],0),W-w); y0=min(max(cy-h/2+shake[1],0),H-h)
    return img.crop((int(x0),int(y0),int(x0+w),int(y0+h))).resize((W,H),Image.BILINEAR)

# ---------------- audio envelopes ----------------
ENV={}
for i,l in enumerate(TL):
    if l.get("wav"):
        a,sr=sf.read(l["wav"]); a=a if a.ndim==1 else a.mean(1)
        n=int(len(a)/sr*FPS)+1; e=np.array([np.sqrt(np.mean(a[int(k*sr/FPS):int((k+1)*sr/FPS)]**2)+1e-9) for k in range(n)])
        e=np.nan_to_num(e); ENV[i]=e/(np.percentile(e,95)+1e-6)

def mouth_for(i,who,f):
    l=TL[i]
    if l["who"]!=who or i not in ENV: return 0
    e=ENV[i]; return float(min(1,e[f]*1.1)) if f<len(e) else 0

BG={}
def scene_harbor(gt,palace_state="ok",ships=5,ship_in=None,flash=None,flag=True,sky_c=((126,200,240),(217,242,255)),fire=False):
    img=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(img)
    sky(d,*sky_c); sea(d,470,gt); beach(d,470)
    palace(d,80,240,palace_state,gt,flag=flag)
    if fire: smoke(d,100,250,gt,8,380)
    pos=[(720,470,1.0),(980,505,0.8),(860,575,1.1),(1100,600,0.7),(690,630,0.6)]
    for k,(sx,sy,ss) in enumerate(pos[:ships]):
        off=0
        if ship_in is not None:
            p=ease((ship_in-k*0.35)/0.6); off=(1-p)*700
        fl=flash[k] if flash else 0
        ship(d,sx+off+math.sin(gt*1.5+k)*4,sy+math.sin(gt*2+k)*3,ss,fl)
    return img
def blurred(key,maker):
    if key not in BG: BG[key]=ImageEnhance.Brightness(maker().filter(ImageFilter.GaussianBlur(9))).enhance(0.75)
    return BG[key].copy()

# ---------------- main loop ----------------
frame=0; sfx=[]; t0=0; music_marks=[]
CUT_HITS={"title","bombard","bill_Z","open_ruins"}
for i,l in enumerate(TL):
    dur=(l["dur"] if l.get("wav") else l["dur"])+ (0.3 if l.get("wav") else 0)
    n=int(round(dur*FPS)); sh=l["shot"]; who=l["who"]
    if i>0: sfx.append(("hit" if sh in CUT_HITS else "whoosh",t0))
    music_marks.append((sh,t0))
    for f in range(n):
        t=f/FPS; gt=t0+t; talking=t<l.get("dur",0) and l.get("wav")
        bl=lambda seed:(int(gt*FPS)+seed)%(FPS*3+seed)<3
        mU=mouth_for(i,"U",f); mZ=mouth_for(i,"Z",f)
        z=1.0; cx,cy=W/2,H/2; shake=(0,0)
        if sh=="open_ruins":
            img=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(img); sky(d,(120,40,30),(250,150,80)); sea(d,470,gt); beach(d,470)
            ang=ease((t-1.2)/1.3)*95
            palace(d,330,250,"ruined",gt,flag=True,pole_angle=ang); smoke(d,350,260,gt,9,380)
            z=1.05+0.1*t/dur; cy=H*0.45
            img=camera(img,z,cx,cy)
            pop(img,"SAAT 09:40",t-0.3,W/2,120,F96,"white")
        elif sh=="open_clock":
            img=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(img); d.rectangle([0,0,W,H],fill="#14161f")
            p=ease(t/0.9); mm=lerp(40,2,p)
            clock(d,W/2,290,200,9,mm)
            pop(img,"SAAT 09:02",t-0.9,W/2,550,F64,"white")
            img=camera(img,1.0+0.05*t/dur)
        elif sh=="open_tea":
            img=blurred("ruinsbg",lambda:scene_harbor(5,"ruined",flag=False,sky_c=((240,160,100),(255,225,180)),fire=True))
            d=ImageDraw.Draw(img)
            put(img,ball("U",190,"smug",0,(1,0),bl(0)),560,400,ground=600)
            d.rounded_rectangle([780,430,880,520],radius=12,fill="white",outline="black",width=5); d.arc([860,450,910,500],-90,90,fill="black",width=6)
            for k in range(3):
                yy=410-((t*40+k*30)%90); d.arc([800+k*25,yy-30,830+k*25,yy],90,270,fill=(255,255,255),width=4)
            img=camera(img,1.0+0.12*ease(t/dur),620,380)
            pop(img,"38 DAKİKA",t-0.4,W/2,110,F96,"#ff4d4d")
        elif sh=="title":
            img=Image.new("RGBA",(W,H)); draw_map(img,30,10,3.5); img=ImageEnhance.Brightness(img.filter(ImageFilter.GaussianBlur(3))).enhance(0.35).convert("RGBA")
            pop(img,"TARİHİN EN KISA",t-0.05,W/2,170,F96,"#ffd34d",rot=-3)
            pop(img,"SAVAŞI",t-0.45,W/2,280,F96,"white",rot=-3)
            pU=ease((t-0.8)/0.4); pZ=ease((t-0.95)/0.4)
            put(img,ball("U",100,"smug",0,(1,0),bl(0)),lerp(-200,330,pU),520,ground=640)
            put(img,ball("Z",100,"angry",0,(-1,0),bl(5)),lerp(W+200,950,pZ),520,ground=640)
            pop(img,"VS",t-1.2,W/2,520,F96,"#ff4d4d")
            shake=(random.randint(-8,8),random.randint(-6,6)) if t<0.25 or 0.45<t<0.65 else (0,0)
            img=camera(img,1.02,W/2,H/2,shake)
        elif sh in("map_world","map_zanzibar"):
            img=Image.new("RGBA",(W,H))
            pulse=0.5+0.5*math.sin(gt*4)
            if sh=="map_world":
                clon,clat,sc=lerp(10,25,t/dur),lerp(25,15,t/dur),3.6
                draw_map(img,clon,clat,sc,pulse)
                ux,uy=geo2px(-2,54,clon,clat,sc)
                put(img,ball("U",36,"smug",mU,(1,0),bl(0)),ux,uy-20)
                pop(img,"1896",t-0.2,W/2,90,F96,"white")
                pop(img,"BRİTANYA İMPARATORLUĞU",t-1.4,W/2,175,F44,"#ff6b6b")
            else:
                p=ease(t/3.2); s0,s1=3.6,230
                sc=s0*(s1/s0)**p; clon=lerp(25,39.35,p); clat=lerp(15,-5.9,p)
                draw_map(img,clon,clat,sc,pulse*(1-p),zan=True)
                if t>3.0:
                    zx,zy=geo2px(39.3,-6.1,clon,clat,sc)
                    put(img,ball("Z",int(60*ease((t-3.0)/0.3)) or 1,"normal",0,(-1,0),bl(3)),zx,zy-30)
                    pop(img,"ZANZİBAR",t-3.2,W/2,100,F96,"#ffd34d")
                    pop(img,"DOĞU AFRİKA",t-3.6,260,380,F44,"white")
        elif sh=="palace_khalid":
            img=scene_harbor(gt,ships=0)
            p=ease((t-1.8)/0.6)
            put(img,ball("Z",80,"smug" if t>3 else "normal",0,(1,0),bl(3)),lerp(-120,280,p),190+ (math.sin(t*12)*8 if p<1 else 0))
            pop(img,"25 AĞUSTOS 1896",t-0.2,W/2,90,F64,"white")
            if t>3.2: pop(img,"HALİD",t-3.2,520,150,F44,"#ffd34d")
            img=camera(img,1.0+0.1*ease(t/dur),420,320)
        elif sh=="close_Z":
            img=blurred("palbg",lambda:scene_harbor(1,ships=0)); put(img,ball("Z",200,"smug",mZ,(0.5,0),bl(3)),W/2-60,390,ground=610)
            img=camera(img,1.0+0.06*t/dur)
        elif sh in("close_U","ruins_tea"):
            if sh=="close_U": img=blurred("harbg",lambda:scene_harbor(1))
            else: img=blurred("ruinsbg",lambda:scene_harbor(5,"ruined",flag=False,sky_c=((240,160,100),(255,225,180)),fire=True))
            d=ImageDraw.Draw(img); put(img,ball("U",190,"smug",mU,(-0.5,0),bl(0)),W/2+40,400,ground=610)
            if sh=="ruins_tea":
                d.rounded_rectangle([880,440,970,520],radius=12,fill="white",outline="black",width=5); d.arc([950,455,995,500],-90,90,fill="black",width=6)
                pop(img,"38 DK",t-0.6,250,140,F96,"#ff4d4d",rot=6)
            img=camera(img,1.0+0.06*t/dur)
        elif sh=="ultimatum":
            img=blurred("harbg",lambda:scene_harbor(1)); d=ImageDraw.Draw(img)
            p=ease(t/0.5); y=lerp(H+300,110,p)
            d.rectangle([390,y,890,y+470],fill="#f4ecd8",outline="#5b4e35",width=6)
            d.text((640-d.textlength("ÜLTİMATOM",font=F64)/2,y+30),"ÜLTİMATOM",font=F64,fill="#7a1010")
            for k,(tx,fz) in enumerate([("Sarayı terk etmek için son saat",F34),("9:00",F96),("27 Ağustos 1896",F34)]):
                d.text((640-d.textlength(tx,font=fz)/2,y+130+[0,50,170][k]),tx,font=fz,fill="#222")
            if t>2.6:
                st=text_img("BRİTANYA",F64,"#c1121f",stroke=0); s=1+1.5*math.exp(-(t-2.6)*12)
                st=st.resize((int(st.width*s),int(st.height*s))).rotate(14,expand=True)
                img.alpha_composite(st,(int(690-st.width/2),int(y+400-st.height/2)))
        elif sh=="palace_dialog":
            img=scene_harbor(gt,ships=1)
            put(img,ball("Z",85,l.get("expr") if who=="Z" else "angry",mZ,(1,0),bl(3)),300,185)
            put(img,ball("U",80,"smug",mU,(-1,0),bl(0)),830,360,shadow=False)
            tz=(300,260) if who=="Z" else (830,380)
            img=camera(img,1.18,*tz)
        elif sh=="defenders":
            img=scene_harbor(gt,ships=0); d=ImageDraw.Draw(img)
            yacht(d,600,520)
            put(img,ball("Z",70,"angry",0,(1,0),bl(3)),280,190)
            cnt=int(min(1,t/2.5)*24)
            for k in range(cnt):
                r,c=divmod(k,8); put(img,ball("M",17,"angry",0,(1,0),bl(k)),70+c*60+(r%2)*30,520+r*48)
            if t>1.2:
                d.rectangle([450,505,520,525],fill="#333"); d.ellipse([440,515,470,545],fill="#5b4a33")
            pop(img,"≈3.000 SAVUNUCU",t-0.6,W/2+120,110,F64,"white")
            if t>3.6: pop(img,"1 KRALİYET YATI",t-3.6,760,430,F44,"#ffd34d")
        elif sh=="warships":
            img=scene_harbor(gt,ships=5,ship_in=t*2.2)
            put(img,ball("U",60,"smug",0,(-1,0),bl(0)),845+(1-ease(t*2.2/0.6))*700,400,shadow=False)
            pop(img,"5 SAVAŞ GEMİSİ",t-0.5,W/2+150,110,F96,"#ffd34d")
            for k in range(5):
                if abs(t*2.2-k*0.35)<0.05: pass
        elif sh=="clock_tick":
            img=ImageEnhance.Brightness(scene_harbor(gt)).enhance(0.55).convert("RGBA"); d=ImageDraw.Draw(img)
            mm=59+ (1 if t>dur*0.45 else 0)
            hh=8 if mm==59 else 9; mm=mm%60
            clock(d,W/2,280,190,hh,mm)
            if t>dur*0.45: pop(img,"9:00",t-dur*0.45,W/2,530,F96,"#ff4d4d")
            z=1.0+0.08*t/dur; img=camera(img,z,W/2,300)
        elif sh in("bombard","bombard_Z"):
            fl=[max(0,1-((gt*1.3+k*0.27)%1.0)*5) for k in range(5)]
            base=scene_harbor(gt,ships=5,flash=fl,fire=True)
            d=ImageDraw.Draw(base)
            for k in range(4):
                ph=((gt*1.6)+k*0.25)%1.0; rr=random.Random(int(gt*1.6+k*0.25)*13+k)
                ex,ey=rr.randint(110,470),rr.randint(230,440)
                if ph<0.45: explosion(d,ex,ey,ph/0.45)
            shake=(random.randint(-12,12),random.randint(-8,8)) if (f%8)<4 else (0,0)
            if sh=="bombard":
                put(base,ball("Z",66,"shock",0,(1,0),False),280+shake[0],190)
                img=camera(base,1.04,W/2,H/2,shake)
                pop(img,"09:02",t-0.3,W/2+200,100,F96,"#ff4d4d")
            else:
                img=ImageEnhance.Brightness(base.filter(ImageFilter.GaussianBlur(6))).enhance(0.8).convert("RGBA")
                put(img,ball("Z",200,"shock",mZ,(0,-0.5),False),W/2+shake[0],400+shake[1],ground=610)
        elif sh=="yacht":
            img=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(img); sky(d,(126,200,240),(217,242,255)); sea(d,380,gt)
            hit=1.6; tilt=0 if t<hit else min(35,(t-hit)*22); sink=0 if t<hit else (t-hit)**1.6*35
            yacht(d,520,420,tilt,sink,flash=max(0,1-abs(t-0.6)*5))
            if t>hit-0.05 and t<hit+0.5: explosion(d,600,430,(t-hit)/0.5,0.8)
            d.rectangle([0,450,W,H],fill=None)
            sea_over=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sea_over).rectangle([0,455,W,H],fill=(43,111,158,255)); img.alpha_composite(sea_over)
            if t>hit+0.6: pop(img,"BATTI",t-hit-0.6,W/2,140,F96,"#ff4d4d",rot=-8)
            img=camera(img,1.12,640,420)
        elif sh=="ruins":
            img=scene_harbor(gt,"ruined",flag=False,sky_c=((240,160,100),(255,225,180)),fire=True); d=ImageDraw.Draw(img)
            consulate(d,-10+0,300)
            p=ease((t-2.4)/1.4)
            put(img,ball("Z",55,"shock",0,(-1,0),False),lerp(420,90,p),420+abs(math.sin(t*14))*-12*(1-p) if p<1 else 420)
            pop(img,"SAAT 09:40",t-0.3,W/2+180,100,F96,"white")
        elif sh=="somber":
            base=scene_harbor(gt,"ruined",flag=False,sky_c=((150,150,160),(200,200,205)),fire=False)
            img=ImageEnhance.Color(base).enhance(0.15); img=ImageEnhance.Brightness(img).enhance(0.6).convert("RGBA")
            a=ease(t/0.6)
            if t>0.3: pop(img,"≈500",t-0.3,W/2,200,F96,"white")
            if t>0.3: pop(img,"ölü veya yaralı",t-0.5,W/2,290,F44,"#dddddd")
            if t>3.4: pop(img,"1 İngiliz denizci yaralı",t-3.4,W/2,420,F44,"#dddddd")
        elif sh in("bill","bill_Z"):
            img=blurred("ruinsbg",lambda:scene_harbor(5,"ruined",flag=False,sky_c=((240,160,100),(255,225,180)),fire=True)); d=ImageDraw.Draw(img)
            if sh=="bill":
                p=ease(t/0.5); x=lerp(W+50,680,p)
                d.rectangle([x,110,x+470,560],fill="white",outline="#333",width=4)
                d.text((x+30,135),"FATURA",font=F64,fill="#7a1010")
                for k,tx in enumerate(["Kime: Halid'in destekçileri","Kalem: Mermi (kullanılmış)","Adet: ÇOK","ÖDENECEK TUTAR:"]):
                    d.text((x+30,240+k*55),tx,font=fnt(27),fill="#222")
                d.text((x+30,460),"£ £ £",font=F64,fill="#c1121f")
                put(img,ball("Z",120,"normal" if t<2.5 else "shock",0,(1,0),bl(3)),330,400,ground=540)
            else:
                put(img,ball("Z",210,"shock",mZ,(0,0),False),W/2,400,ground=620)
                img=camera(img,1.0+0.25*ease(t/0.25),W/2,380)
        elif sh=="end":
            img=Image.new("RGBA",(W,H)); draw_map(img,134,-26,14); img=ImageEnhance.Brightness(img).enhance(0.5).convert("RGBA")
            pop(img,"SIRADAKİ BÖLÜM:",t-0.1,W/2,100,F64,"white")
            pop(img,"EMU SAVAŞI",t-0.5,W/2,200,F96,"#ffd34d",rot=-3)
            put(img,ball("A",110,"shock",0,(0,0),bl(2)),430,420,ground=550)
            if t>2.4:
                d=ImageDraw.Draw(img); s=1+0.15*math.exp(-(t-2.4)*6)*math.cos((t-2.4)*20)
                bw,bh=360*s,90*s; d.rounded_rectangle([860-bw/2,420-bh/2,860+bw/2,420+bh/2],radius=20,fill="#e62117")
                tw=d.textlength("ABONE OL",font=F44); d.text((860-tw/2,398),"ABONE OL",font=F44,fill="white")
                if 2.4<t<2.5: sfx.append(("pop",gt))
        else:
            img=Image.new("RGBA",(W,H),"black")
        if img.mode!="RGBA": img=img.convert("RGBA")
        if l.get("wav") and talking: subtitle(img,l["text"],t,l["dur"])
        if f<3 and sh in CUT_HITS:
            fl=Image.new("RGBA",(W,H),(255,255,255,int(160*(1-f/3)))); img.alpha_composite(fl)
        img.convert("RGB").save(f"frames/{frame:05d}.png"); frame+=1
    t0+=dur
json.dump({"frames":frame,"sfx":sfx,"marks":music_marks},open("meta.json","w"))
print("frames",frame,frame/FPS)
