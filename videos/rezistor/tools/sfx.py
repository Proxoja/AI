import json, numpy as np, soundfile as sf
from scipy.signal import butter, lfilter, sosfilt
SR=48000; rng=np.random.default_rng(3)
TL=json.load(open("timeline.json")); D=TL["duration"]; Ls={l["id"]:l for l in TL["lines"]}
def wt(lid,prefix):
    for w in Ls[lid]["words"]:
        if w["w"].lower().startswith(prefix): return w["s"]
N=int(D*SR); mix=np.zeros((N,2)); music=np.zeros((N,2))
def T(d): return np.arange(int(d*SR))/SR
def env(d,a=0.01,r=None):
    t=T(d); r=r or d*0.6; e=np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)/(r/4)); return e
def put(buf,x,t0,g=1.0,pan=0.0):
    if x.ndim==1: x=np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1)
    s=int(t0*SR); e=min(len(buf),s+len(x))
    if s>=len(buf): return
    if s<0: x=x[-s:]; s=0
    buf[s:e]+=x[:e-s]*g
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def whoosh(d=0.9,f0=300,f1=4000):
    n=rng.standard_normal(int(d*SR)); t=T(d); out=np.zeros_like(n)
    seg=int(SR*0.02)
    for i in range(0,len(n),seg):
        f=f0*(f1/f0)**(i/len(n)); out[i:i+seg]=bp(n[max(0,i-seg):i+seg],f*0.7,min(f*1.4,20000))[-len(n[i:i+seg]):]
    return out*np.sin(np.pi*t/d)**2*0.6
def crackle(d=1.0,dens=60):
    x=np.zeros(int(d*SR))
    for _ in range(int(d*dens)):
        p=rng.integers(0,len(x)-400); L=rng.integers(40,400); x[p:p+L]+=rng.standard_normal(L)*np.exp(-np.arange(L)/60)*rng.uniform(.3,1)
    return hp(x,1500)*0.5
def thud(d=0.8,f=55):
    t=T(d); ph=2*np.pi*np.cumsum(f*(1+2*np.exp(-t*25)))/SR
    return (np.sin(ph)*np.exp(-t*6)+lp(rng.standard_normal(len(t)),400)*np.exp(-t*18)*0.6)*0.9
def boom(d=2.2):
    t=T(d); n=rng.standard_normal(len(t))
    return (lp(n,1800)*np.exp(-t*3.5)*0.9+thud(d,45)*0.9+hp(n,3000)*np.exp(-t*30)*0.6)
def glass(d=0.8):
    t=T(d); x=sum(np.sin(2*np.pi*f*t)*np.exp(-t*rng.uniform(8,20)) for f in rng.uniform(2500,7000,12))
    return x/12*0.6+crackle(d,200)*np.exp(-t*6)
def sizzle(d=2.5): t=T(d); return hp(rng.standard_normal(len(t)),4000)*0.12*(1-t/d)*(0.6+0.4*np.sin(2*np.pi*7*t))
def whine(d=3.0,f0=400,f1=2600):
    t=T(d); f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)+0.3*np.sign(np.sin(ph*0.5)))*0.12*(t/d)**1.5
def ding(f=1320,d=1.2):
    t=T(d); return (np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*4)+0.3*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*8))*np.exp(-t*3.2)*0.35
def sparkle(d=1.4):
    x=np.zeros(int(d*SR))
    for k in range(14):
        f=rng.uniform(2000,6000); s=rng.uniform(0,d-0.4); put1=ding(f,0.4)*0.4; i=int(s*SR); x[i:i+len(put1)]+=put1
    return x
def hum(d):
    t=T(d); return (np.sin(2*np.pi*100*t)*0.5+np.sin(2*np.pi*200*t)*0.25+np.sign(np.sin(2*np.pi*100*t))*0.05)*0.05
def zap(d=0.25):
    t=T(d); f=3000*np.exp(-t*12)+200; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*14)*0.25
def drone(d):
    t=T(d); x=sum(np.sin(2*np.pi*f*t+np.sin(2*np.pi*0.3*t)) for f in (41,41.6,61.7,82.4))
    return lp(x,300)*0.12*np.minimum(1,t/1.0)
# --- events ---
put(mix,whoosh(1.2,200,6000),0.1,0.8); put(mix,sparkle(1.5),0.4,0.5)
put(mix,hum(D),0,0.6)
l2=Ls["l02"]; put(mix,whoosh(1.0,500,5000),l2["end"]-0.2,0.7)
l3=Ls["l03"]
for k in range(9): put(mix,zap(),l3["start"]-0.3+k*0.33,0.9,pan=(-0.6 if k%2 else 0.6))
put(mix,crackle(3.0,20),l3["start"],0.5)
l4=Ls["l04"]; bt=l4["end"]+0.25
put(mix,whine(bt-l4["start"]+0.3,350,3000),l4["start"]-0.3,1.0)
put(mix,crackle(bt-l4["start"],70)*np.linspace(0.2,1,int((bt-l4["start"])*SR)),l4["start"],0.6)
put(mix,boom(),bt,1.0); put(mix,glass(),bt+0.02,0.7); put(mix,sizzle(3.0),bt+0.3,1.0)
l6=Ls["l06"]; put(mix,whoosh(0.9,3000,300),l6["start"]-1.05,0.9); put(mix,thud(1.0,50),l6["start"]-0.25,1.0)
put(mix,crackle(0.3,300),l6["start"]-0.25,0.6)
put(mix,sizzle(4.0)*0.6,wt("l06","issiq")-0.4,0.8)
for p,f in (("jigar",880),("qora",990),("qizil",1175)): put(mix,ding(f),wt("l07",p),0.9)
put(mix,ding(1568,1.6)+ding(1976,1.6)*0.6,wt("l07","kiloom")-0.05,0.9)
l8=Ls["l08"]; put(mix,sparkle(1.6),l8["start"]-0.7,0.9); put(mix,ding(2093,1.0),l8["start"]-0.6,0.5)
l9=Ls["l09"]; put(mix,drone(l9["end"]-l9["start"]+2.5),l9["start"]-1.3,1.3)
put(mix,boom(1.8)*0.7,l9["start"]-0.6,0.8); put(mix,crackle(l9["end"]-l9["start"]+0.6,40),l9["start"]-0.6,0.8)
l10=Ls["l10"]; put(mix,whoosh(1.0,300,5000),l10["start"]-0.8,0.7)
put(mix,thud(1.2,60),l10["end"]+0.25,0.9); put(mix,ding(784,1.8)+ding(1175,1.8),l10["end"]+0.25,0.7)
# --- music: playful pluck arpeggio + pad, Am-F-C-G, 100 bpm; dark section during l09 ---
bpm=100; beat=60/bpm
prog=[(57,60,64),(53,57,60),(48,52,55),(55,59,62)]
def mt(m): return 440*2**((m-69)/12)
def pluck(f,d=0.45):
    t=T(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(4*np.pi*f*t)*np.exp(-t*10))*np.exp(-t*7)*0.18
def pad(fs,d):
    t=T(d); x=sum(np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*1.003*t) for f in fs)
    return lp(x,1200)*0.035*np.minimum(1,np.minimum(t/0.3,(d-t)/0.3))
t=0; bar=0; dark0=l9["start"]-1.4; dark1=l9["end"]+0.6
while t<D-1.0:
    ch=prog[bar%4]; dur=4*beat
    if not(dark0-dur<t<dark1):
        put(music,pad([mt(m) for m in ch],dur),t,1.0)
        for k in range(8):
            m=ch[[0,1,2,1,0,2,1,2][k]]+12+(12 if k in (3,7) else 0)
            put(music,pluck(mt(m)),t+k*beat/2,1.0,pan=0.3*np.sin(k))
        put(music,thud(0.25,50)*0.25,t,1.0); put(music,thud(0.25,50)*0.25,t+2*beat,1.0)
    t+=dur; bar+=1
# sad dip during l05: lower music
v,_=sf.read("audio/voice.wav")
e=np.convolve(np.abs(v),np.ones(4800)/4800,'same'); duck=1-0.6*np.clip(e/0.05,0,1)
duck=np.convolve(duck,np.ones(9600)/9600,'same')
l5=Ls["l05"]; s5,e5=int((l5["start"]-1)*SR),int(l5["end"]*SR); music[s5:e5]*=0.5
music*=duck[:,None]*0.9
final=mix*0.55+music+np.stack([v,v],1)*0.95
final[-int(1.5*SR):]*=np.linspace(1,0,int(1.5*SR))[:,None]**0.5
final/=max(1,np.abs(final).max()/0.97)
sf.write("audio/final_mix.wav",final,SR); print("ok",D)
