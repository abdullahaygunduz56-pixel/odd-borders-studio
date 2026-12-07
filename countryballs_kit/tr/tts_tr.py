import json, wave, subprocess, numpy as np, soundfile as sf
from piper import PiperVoice, SynthesisConfig
V=PiperVoice.load("../models/tr_TR-dfki-medium.onnx")
# who -> (length_scale, pitch factor)
P={"N":(0.95,1.0),"U":(1.05,0.86),"Z":(0.92,1.17)}
lines=json.load(open("lines.json")); out=[]
for i,l in enumerate(lines):
    if l["who"]=="-": l["wav"]=None; out.append(l); continue
    ls,pf=P[l["who"]]
    raw=f"raw{i:02d}.wav"
    with wave.open(raw,"wb") as wf: V.synthesize_wav(l["text"],wf,syn_config=SynthesisConfig(length_scale=ls))
    fn=f"a{i:02d}.wav"
    a,sr=sf.read(raw)
    flt=f"asetrate={int(sr*pf)},aresample=24000,atempo={1/pf:.4f}" if pf!=1.0 else "aresample=24000"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",raw,"-af",flt+",loudnorm=I=-16:TP=-1.5","-ar","24000","-ac","1",fn],check=True)
    b,_=sf.read(fn); l["wav"]=fn; l["dur"]=len(b)/24000; out.append(l)
json.dump(out,open("timeline.json","w"),indent=1,ensure_ascii=False)
print([round(l["dur"],1) for l in out], sum(l["dur"] for l in out))
