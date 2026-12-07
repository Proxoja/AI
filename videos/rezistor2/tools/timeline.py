import json, numpy as np, soundfile as sf
SR=48000; L=json.load(open("lines.json"))
PRE={"h1":0.25,"h2":0.25,"i1":0.5,"x1":0.6,"x2":0.9,"x3":0.4,"x4":0.5,"c1":0.8,"c2":0.4,"c3":0.6,"t1":0.8,"t2":0.4,"t3":0.5,"t4":0.4,"q1":0.8,"q2":3.2}
t=0; out=[]
for i,txt,*_ in L:
    a,_=sf.read(f"audio/{i}.wav"); d=len(a)/SR; t+=PRE[i]
    ws=txt.split(); wt=[len(w)+(5 if w[-1] in ".!?" else 3 if w[-1] in ",;:" else 1) for w in ws]; k=d/sum(wt); c=t; W=[]
    for w,x in zip(ws,wt): W.append({"w":w,"s":round(c,3),"e":round(c+len(w)*k,3)}); c+=x*k
    out.append({"id":i,"text":txt,"start":round(t,3),"end":round(t+d,3),"words":W}); t+=d
D=round(t+2.8,2); v=np.zeros(int(D*SR))
for o in out:
    a,_=sf.read(f"audio/{o['id']}.wav"); s=int(o["start"]*SR); v[s:s+len(a)]+=a
sf.write("audio/voice.wav",v,SR); json.dump({"duration":D,"lines":out},open("tl.json","w"),ensure_ascii=False)
for o in out: print(o["id"],o["start"],o["end"])
print("TOTAL",D)
