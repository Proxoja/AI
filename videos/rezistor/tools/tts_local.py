import sys, json, time, os, numpy as np, soundfile as sf
G="/tmp/claude-0/s/884086658777/scratchpad/g"; sys.path.insert(0,G+"/runtime")
import pocket_onnx as P
m=P.PocketONNX(G+"/large",threads=4,suffix="_int8",normalize="literary")
L=json.load(open(sys.argv[1])); only=set(sys.argv[2:])
for l in L:
    if only and l["id"] not in only: continue
    kw=dict(voice=l["voice"],role=l["role"],manner=l["manner"],seed=l.get("seed",7))
    if "pace" in l: kw["pace"]=l["pace"]
    t=time.time(); a=np.concatenate(list(m.speak(l["text"],**kw)))
    sf.write(f"audio/{l['id']}_raw.wav",a,24000); print(l["id"],round(len(a)/24000,2),"s audio",round(time.time()-t,1),"s wall",flush=True)
