import json, re, numpy as np, soundfile as sf
SR=48000
B=json.load(open("beats.json"))
CAP={"d4e5","g4f3","d1f3","d6e5","c3b5","c6b5","c4b5","d1d7","d8d7","b5d7","f6d7","d7b8"}
def mdur(u): return 1.9 if u in CAP else (2.2 if u=="O-O-O" else 1.35)
t=1.2; says=[]; moves=[]; pend=[]; k=0
for b in B:
    if b[0]=="move": pend.append(b); continue
    if b[0]=="pause": t+=b[1]; continue
    k+=1; i=f"s{k:02d}"; a,_=sf.read(f"audio/{i}.wav"); d=len(a)/SR
    # moves attached: first move starts slightly before line, rest chain
    mt=t
    for m in pend:
        dd=mdur(m[1]); moves.append({"uci":m[1],"label":m[2],"start":round(mt,3),"dur":dd,"cap":m[1] in CAP}); mt+=dd+0.15
    start = t+ (0.55 if pend else 0)
    pend=[]
    hop=SR//30; env=[float(np.sqrt(np.mean(a[j:j+hop]**2))) for j in range(0,len(a),hop)]; mx=max(env)
    txt=b[3]; ws=txt.split(); wt=[len(w)+(5 if w[-1] in ".!?" else 3 if w[-1] in ",;" else 1) for w in ws]; kk=d/sum(wt); c=start; W=[]
    for w,x in zip(ws,wt): W.append({"w":w,"s":round(c,3),"e":round(c+len(w)*kk,3)}); c+=x*kk
    says.append({"id":i,"who":b[1],"piece":b[2],"text":txt,"start":round(start,3),"end":round(start+d,3),"words":W,"env":[round(min(1,x/mx*1.6),2) for x in env]})
    t=max(start+d, mt)+0.4
for m in pend:
    dd=mdur(m[1]); moves.append({"uci":m[1],"label":m[2],"start":round(t,3),"dur":dd,"cap":m[1] in CAP}); t+=dd+0.15
total=round(t+3.0,2)
voice=np.zeros(int(total*SR))
for s in says:
    a,_=sf.read(f"audio/{s['id']}.wav"); p=int(s["start"]*SR); voice[p:p+len(a)]+=a
sf.write("audio/voice.wav",voice,SR)
json.dump({"duration":total,"says":says,"moves":moves},open("tl.json","w"),ensure_ascii=False)
for m in moves: print(m["label"],m["start"])
print("TOTAL",total)
