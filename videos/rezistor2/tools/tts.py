import sys, json, numpy as np, soundfile as sf, subprocess, os
G="/tmp/claude-0/s/884086658777/scratchpad/g"; sys.path.insert(0,G+"/runtime")
import pocket_onnx as P
m=P.PocketONNX(G+"/large",threads=4,suffix="_int8",normalize="literary")
L=json.load(open("lines.json")); only=set(sys.argv[1:])
TRIM="silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
for l in L:
    i=l[0]; o=l[2] if len(l)>2 else {}
    raw=f"audio/{i}_raw.wav"
    if (not only or i in only) or not os.path.exists(raw):
        a=np.concatenate(list(m.speak(l[1],voice=o.get("voice","m1"),role=o.get("role","assistant"),manner=o.get("manner","cheerful"),seed=o.get("seed",7))))
        sf.write(raw,a,24000)
    subprocess.run(["ffmpeg","-y","-v","error","-i",raw,"-af",TRIM+",rubberband=tempo=1.1:formant=preserved,acompressor=threshold=-18dB:ratio=3,bass=g=2","-ar","48000","-ac","1",f"audio/{i}.wav"],check=True)
    a,_=sf.read(f"audio/{i}.wav"); a=a/(np.abs(a).max()+1e-9)*0.9; sf.write(f"audio/{i}.wav",a,48000)
    print(i,round(len(a)/48000,2),flush=True)
