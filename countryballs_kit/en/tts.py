import json, soundfile as sf, sys
from kokoro_onnx import Kokoro
T="../models/"
k=Kokoro(T+"kokoro-v1.0.onnx",T+"voices-v1.0.bin")
lines=json.load(open("lines.json"))
out=[]
for i,l in enumerate(lines):
    if not l["voice"]:
        l["wav"]=None; out.append(l); continue
    s,sr=k.create(l["text"],voice=l["voice"],speed=l.get("speed",1.0),lang="en-us" if l["voice"][0]=="a" else "en-gb")
    fn=f"a{i:02d}.wav"; sf.write(fn,s,sr); l["wav"]=fn; l["dur"]=len(s)/sr; out.append(l)
json.dump(out,open("timeline.json","w"),indent=1)
print([round(l["dur"],1) for l in out], sum(l["dur"] for l in out))
