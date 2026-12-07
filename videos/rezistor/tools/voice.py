import json, subprocess, numpy as np, soundfile as sf, re
SR=48000
L=json.load(open("lines.json"))
def ff(inp,out,af): subprocess.run(["ffmpeg","-y","-v","error","-i",inp,"-af",af,"-ar",str(SR),"-ac","1",out],check=True)
TRIM="silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
def rb(p=1.0,t=1.0): return f"rubberband=pitch={p}:tempo={t}:formant=preserved"
FX={
 "Hikoyachi":       [rb(1.0,1.12)],
 "Bek Akkumulyator":[rb(1.06,1.05),"bass=g=3"],
 "Laylo":           [rb(1.12,1.04),"treble=g=2"],
 "Rustam aka":      [rb(0.92,1.06),"bass=g=4","aecho=0.8:0.5:30:0.12"],
 "Kalta":           [rb(0.72,0.98),"flanger=delay=2:depth=3:speed=0.4","aecho=0.8:0.7:90|180:0.35|0.2","acrusher=bits=10:mix=0.25","bass=g=6"],
}
outs=[]
for l in L:
    i=l["id"]; raw=f"audio/{i}_raw.wav"; o=f"audio/{i}.wav"
    if l["who"]=="Eltoylar":
        parts=[]
        for k,(p,d) in enumerate([(1.5,0),(1.62,45),(1.4,90)]):
            ff(raw,f"audio/{i}_c{k}.wav",",".join([TRIM,f"rubberband=pitch={p}:tempo=1.1",f"adelay={d}"]))
            parts.append(sf.read(f"audio/{i}_c{k}.wav")[0])
        n=max(len(x) for x in parts); a=sum(np.pad(x,(0,n-len(x))) for x in parts)/2.2
        sf.write(o,a,SR)
    else:
        ff(raw,o,",".join([TRIM]+FX[l["who"]]))
    a,_=sf.read(o); a=a/ (np.abs(a).max()+1e-9)*0.89; sf.write(o,a,SR)
# timeline: start offsets with pauses for SFX moments
PRE={"l01":1.6,"l02":0.5,"l03":0.35,"l04":0.9,"l05":1.6,"l06":1.1,"l07":0.6,"l08":0.8,"l09":1.4,"l10":0.9}
t=0; TL=[]
for l in L:
    a,_=sf.read(f"audio/{l['id']}.wav"); t+=PRE[l["id"]]; d=len(a)/SR
    # word timings: proportional by length in voiced region
    txt=re.sub(r"\[\w+\]\s*","",l["text"]); ws=txt.split()
    wt=[len(w)+(5 if w[-1] in ".!?" else 3 if w[-1] in ",;" else 1) for w in ws]; k=d/sum(wt); c=t; W=[]
    for w,x in zip(ws,wt): W.append({"w":w,"s":round(c,3),"e":round(c+len(w)*k,3)}); c+=x*k
    TL.append({**l,"start":round(t,3),"end":round(t+d,3),"words":W}); t+=d
total=round(t+2.2,2)
voice=np.zeros(int(total*SR))
for x in TL:
    a,_=sf.read(f"audio/{x['id']}.wav"); s=int(x["start"]*SR); voice[s:s+len(a)]+=a
sf.write("audio/voice.wav",voice,SR)
json.dump({"duration":total,"lines":TL},open("timeline.json","w"),ensure_ascii=False,indent=1)
for x in TL: print(x["id"],x["who"],x["start"],x["end"])
print("TOTAL",total)
