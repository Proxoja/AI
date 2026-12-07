import sys, json, numpy as np, soundfile as sf, subprocess, os
G="/tmp/claude-0/s/884086658777/scratchpad/g"; sys.path.insert(0,G+"/runtime")
import pocket_onnx as P
m=P.PocketONNX(G+"/large",threads=4,suffix="_int8",normalize="literary")
B=json.load(open("beats.json")); C=json.load(open("cast.json")); k=0
TRIM="silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
for b in B:
    if b[0]!="say": continue
    k+=1; i=f"s{k:02d}"; c=C[b[1]]; raw=f"audio/{i}_raw.wav"
    if not os.path.exists(raw):
        kw=dict(voice=c["voice"],role=c["role"],manner=c["manner"],seed=(b[4]["seed"] if len(b)>4 else 7))
        if "pace" in c: kw["pace"]=c["pace"]
        a=np.concatenate(list(m.speak(b[3],**kw))); sf.write(raw,a,24000)
    subprocess.run(["ffmpeg","-y","-v","error","-i",raw,"-af",TRIM+","+c["fx"],"-ar","48000","-ac","1",f"audio/{i}.wav"],check=True)
    a,_=sf.read(f"audio/{i}.wav"); a=a/(np.abs(a).max()+1e-9)*0.89; sf.write(f"audio/{i}.wav",a,48000)
    print(i,b[1],round(len(a)/48000,2),flush=True)
