import json, numpy as np, soundfile as sf, math
SR=24000; TL=json.load(open("timeline.json")); M=json.load(open("meta.json"))
total=M["frames"]/24; N=int(total*SR)+SR
voice=np.zeros(N); sfx=np.zeros(N); rng=np.random.default_rng(3)
t=0; starts={}
for i,l in enumerate(TL):
    d=l["dur"]+(0.3 if l.get("wav") else 0); starts.setdefault(l["shot"],[]).append((t,d))
    if l.get("wav"):
        a,_=sf.read(l["wav"]); a=a if a.ndim==1 else a.mean(1); k=int(t*SR); voice[k:k+len(a)]+=a
    t+=d
def add(buf,x,at,g=1.0):
    k=int(at*SR); e=min(N,k+len(x)); 
    if k<N: buf[k:e]+=x[:e-k]*g
tt=lambda dur:np.arange(int(dur*SR))/SR
def whoosh(d=0.35):
    x=rng.standard_normal(int(d*SR)); env=np.sin(np.linspace(0,math.pi,len(x)))**2
    y=np.convolve(x,np.ones(12)/12,"same"); return y*env*0.35
def hit():
    a=tt(1.2); thump=np.sin(2*np.pi*48*a*np.exp(-a*2))*np.exp(-a*4)
    n=rng.standard_normal(len(a))*np.exp(-a*9)*0.4; return (thump+n)*0.8
def boom():
    a=tt(1.0); low=np.convolve(rng.standard_normal(len(a)),np.ones(50)/50,"same")*np.exp(-a*5)*2
    thump=np.sin(2*np.pi*55*a*np.exp(-a*3))*np.exp(-a*6); return (low+thump)*0.55
def tick():
    a=tt(0.06); return np.sin(2*np.pi*2400*a)*np.exp(-a*90)*0.5
def scratch():
    a=tt(0.45); f=900*np.abs(np.sin(a*14))+200; ph=np.cumsum(2*np.pi*f/SR)
    return (np.sign(np.sin(ph))*0.25+rng.standard_normal(len(a))*0.15)*np.exp(-a*3)
def pop_s():
    a=tt(0.12); return np.sin(2*np.pi*(600+3000*a)*a)*np.exp(-a*35)*0.4
for kind,at in M["sfx"]:
    if kind=="whoosh": add(sfx,whoosh(),max(0,at-0.12))
    elif kind=="hit": add(sfx,hit(),at)
    elif kind=="pop": add(sfx,pop_s(),at)
# title stamps
st,_=starts["title"][0]; add(sfx,hit(),st+0.05); add(sfx,hit(),st+0.45,0.8); add(sfx,whoosh(),st+0.8)
# opening: rewind + ticks
st,d=starts["open_clock"][0]; add(sfx,whoosh(0.8)[::-1]*1.0,st)
st,d=starts["clock_tick"][0]
for k in range(int(d/0.5)+1): add(sfx,tick(),st+k*0.5)
add(sfx,hit(),st+d*0.45,0.7)
# bombard booms
for shot in ("bombard","bombard_Z"):
    for (st,d) in starts[shot]:
        for k in range(4):
            n=math.ceil(st*1.6+k*0.25)
            while (n-k*0.25)/1.6<st+d: add(sfx,boom(),(n-k*0.25)/1.6); n+=1
# yacht hit + sink gurgle
st,d=starts["yacht"][0]; add(sfx,boom(),st+0.6,0.4); add(sfx,boom(),st+1.6)
# ultimatum stamp
st,d=starts["ultimatum"][0]; add(sfx,hit(),st+2.6,0.6)
# punchline scratch
st,d=starts["bill_Z"][0]; add(sfx,scratch(),st)
# ---- music ----
music=np.zeros(N)
def note(m,d,amp=1.0,kind="pluck"):
    f=440*2**((m-69)/12); a=tt(d)
    if kind=="pluck": return (np.sin(2*np.pi*f*a)+0.35*np.sin(4*np.pi*f*a))*np.exp(-a*8)*amp
    if kind=="pad": return (np.sin(2*np.pi*f*a)+0.5*np.sin(2*np.pi*f*1.005*a))*np.minimum(1,a*3)*np.minimum(1,(d-a)*3)*amp
def kick(): a=tt(0.3); return np.sin(2*np.pi*60*a*np.exp(-a*12))*np.exp(-a*10)
def hat(): a=tt(0.05); return rng.standard_normal(len(a))*np.exp(-a*80)*0.25
open_end=starts["title"][0][0]; somber=starts["somber"][0]; bill=starts["bill"][0][0]; end=total
# intro: low drone pulse
a=tt(open_end); music[:len(a)]+=(np.sin(2*np.pi*55*a)*0.5+np.sin(2*np.pi*82.5*a)*0.25)*(0.6+0.4*np.sin(2*np.pi*2*a))*np.minimum(1,a)
# main groove from title to somber, and from bill to end
bpm=126; b=60/bpm
prog=[(57,60,64),(53,57,60),(55,59,62),(52,55,59)]  # Am F G Em
def groove(t0,t1,energy=1.0):
    k=0; tt0=t0
    while tt0<t1:
        ch=prog[(k//8)%4]
        add(music,note(ch[k%3]+12,0.3),tt0,0.5)
        if k%2==0: add(music,note(ch[0]-12,0.45),tt0,0.7)
        if k%4==0: add(music,kick(),tt0,0.9*energy)
        if k%2==1: add(music,hat(),tt0,energy)
        tt0+=b/2; k+=1
groove(open_end+0.9,somber[0])
# somber pad
for j,ch in enumerate([(57,60,64),(53,57,60)]):
    for m in ch: add(music,note(m,somber[1]/2+0.3,0.25,"pad"),somber[0]+j*somber[1]/2)
groove(bill,starts["bill_Z"][0][0],0.6)
groove(starts["end"][0][0],end,1.0)
# ducking
env=np.abs(voice); win=int(0.15*SR); env=np.convolve(env,np.ones(win)/win,"same")
duck=1-0.65*np.clip(env/ (np.percentile(env[env>0],60)+1e-6),0,1)
mix=voice*1.0+sfx*0.9+music*0.11*duck
mix=mix[:int(total*SR)]; mix=np.tanh(mix*1.1)/np.tanh(1.1)
mix/=max(1e-6,np.abs(mix).max()/0.95)
sf.write("mix2.wav",mix,SR); print("ok",total)
