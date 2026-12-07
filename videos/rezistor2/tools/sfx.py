import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR=48000; rng=np.random.default_rng(11)
TL=json.load(open("tl.json")); D=TL["duration"]; N=int(D*SR); Ls={l["id"]:l for l in TL["lines"]}
def wt(i,p):
    for w in Ls[i]["words"]:
        if w["w"].lower().strip(",.!?:").startswith(p): return w["s"]
    raise SystemExit(f"no word {i} {p}")
fx=np.zeros((N,2)); mus=np.zeros((N,2)); T=lambda d: np.arange(int(d*SR))/SR
def put(buf,x,t0,g=1.0,pan=0.0):
    if x.ndim==1: x=np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1)
    s=int(t0*SR)
    if s>=len(buf): return
    if s<0: x=x[-s:]; s=0
    e=min(len(buf),s+len(x)); buf[s:e]+=x[:e-s]*g
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
nz=lambda d: rng.standard_normal(int(d*SR))
def kick(d=0.5,f=50):
    t=T(d); return np.sin(2*np.pi*np.cumsum(f*(1+3*np.exp(-t*30)))/SR)*np.exp(-t*7)
def impact(): t=T(2.0); return kick(2.0,40)*1.2+lp(nz(2.0),900)*np.exp(-t*5)*0.6+hp(nz(2.0),3000)*np.exp(-t*25)*0.5
def riser(d=1.0): t=T(d); f=200*(30**(t/d)); return (bp(nz(d),300,6000)*0.4+np.sin(2*np.pi*np.cumsum(f)/SR)*0.15)*(t/d)**2
def whoosh(d=0.6,f0=300,f1=4000):
    n=nz(d); out=np.zeros_like(n); seg=int(SR*0.02)
    for i in range(0,len(n),seg):
        f=f0*(f1/f0)**(i/len(n)); out[i:i+seg]=bp(n[max(0,i-seg):i+seg],f*0.7,min(f*1.4,20000))[-len(n[i:i+seg]):]
    return out*np.sin(np.pi*T(d)/d)**2*0.6
def glitch(d=0.35):
    x=np.zeros(int(d*SR)); 
    for k in range(8):
        s=int(rng.uniform(0,d-0.04)*SR); L=int(0.03*SR); x[s:s+L]+=np.sign(np.sin(2*np.pi*rng.uniform(200,2000)*T(0.03)))*0.3
    return x
def ding(f=1320,d=1.0): t=T(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*5))*np.exp(-t*4)*0.35
def pop(): t=T(0.12); return np.sin(2*np.pi*np.cumsum(900*np.exp(-t*25)+300)/SR)*np.exp(-t*30)*0.5
def clink(f): t=T(0.5); return sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(8+h*3)) for h in (1,2.7,5.1))*0.18
def laser(d):
    t=T(d); f=1800+400*np.sin(2*np.pi*13*t); x=np.sin(2*np.pi*np.cumsum(f)/SR)*0.12+hp(nz(d),5000)*0.08
    for k in range(int(d*25)):
        s=rng.integers(0,len(x)-300); x[s:s+300]+=hp(rng.standard_normal(300),3000)*np.exp(-np.arange(300)/40)*0.4
    return x*np.minimum(1,np.minimum(t/0.05,(d-t)/0.1))
def tick(): t=T(0.05); return hp(nz(0.05),2000)*np.exp(-t*120)*0.6
def buzzer(): t=T(0.6); return np.sign(np.sin(2*np.pi*180*t))*0.12*np.exp(-t*2)
def sizzle(d): t=T(d); return hp(nz(d),4000)*0.08*(0.6+0.4*np.sin(2*np.pi*7*t))
def shimmer(d=1.2):
    x=np.zeros(int(d*SR))
    for k in range(10): y=ding(rng.uniform(2500,6000),0.4)*0.5; s=int(rng.uniform(0,d-0.4)*SR); x[s:s+len(y)]+=y
    return x
def ratchet(n=6):
    x=np.zeros(int(0.6*SR))
    for k in range(n): s=int(k*0.08*SR); c=bp(nz(0.02),1500,6000)*np.exp(-T(0.02)*200); x[s:s+len(c)]+=c
    return x
# hook
put(fx,impact(),0.0,1.0); put(fx,glitch(),0.05,0.8); put(fx,glitch(),1.0,0.5)
put(fx,whoosh(0.7,4000,300),Ls["h2"]["start"]-0.2,0.6); put(fx,ding(1760),wt("h2","besh"),0.5)
put(fx,whoosh(0.8),Ls["i1"]["start"]-0.4,0.7)
put(fx,whoosh(0.5,200,1500),wt("i1","tor")-0.1,0.5)
# explode
put(fx,riser(1.0),Ls["x1"]["start"],0.8); put(fx,impact()*0.6,Ls["x1"]["end"]+0.1,0.8)
for k,f in enumerate([1900,2300,1700,2600,2100,1500,2800,2000]): put(fx,clink(f),Ls["x1"]["end"]+0.15+k*0.07,0.8,pan=0.5*(-1)**k)
for p,f in (("x2","keramik"),("x2","metall"),("x4","metall"),("x4","simlar"),("x4","himoya"),("x4","rang")):
    put(fx,pop(),wt(p,f)-0.05,0.8); put(fx,ding(1320 if p=="x2" else 1568,0.6),wt(p,f),0.35)
lz=wt("x3","lazer"); put(fx,laser(3.2),lz,0.9)
# code
put(fx,whoosh(0.7),Ls["c1"]["start"]-0.5,0.7)
for k in range(10): put(fx,pop(),wt("c1","har")+k*0.09,0.4)
for p,f in (("sariq",1047),("binafsha",1319),("qizil",1568)): put(fx,ding(f),wt("c2",p),0.8); put(fx,whoosh(0.3,600,4000),wt("c2",p)+0.25,0.4)
put(fx,ding(1568,1.4)+ding(2093,1.4)*0.7,wt("c3","kiloom")-0.05,0.9)
put(fx,shimmer(),wt("c3","oltin"),0.6)
# types
put(fx,whoosh(0.8),Ls["t1"]["start"]-0.4,0.8)
for k in range(3): put(fx,tick(),wt("t2","to'rt")+k*0.45,1.0)
put(fx,ding(1760),wt("t2","kiloom")-0.05,0.6)
put(fx,whoosh(0.6),wt("t3","sement")-0.3,0.7); put(fx,kick(0.6,45)*0.6,wt("t3","sement"),0.8)
put(fx,whoosh(0.6),wt("t3","potensiometr")-0.3,0.7); put(fx,ratchet(8),wt("t3","potensiometr")+0.1,0.9)
put(fx,whoosh(0.5),wt("t4","termistor")-0.3,0.6); put(fx,sizzle(1.4),wt("t4","termistor"),1.0)
put(fx,whoosh(0.5),wt("t4","fotorezistor")-0.3,0.6); put(fx,shimmer(1.4),wt("t4","fotorezistor"),0.8)
# quiz
put(fx,impact()*0.7,Ls["q1"]["start"]-0.15,0.8); put(fx,glitch(),Ls["q1"]["start"]-0.1,0.5)
cd=Ls["q1"]["end"]+0.3
for k in range(3): put(fx,tick(),cd+k*0.9,1.0); put(fx,ding(880,0.3),cd+k*0.9,0.4)
put(fx,buzzer(),cd+2.7,0.9)
put(fx,pop(),Ls["q2"]["start"],0.8); put(fx,ding(1568,1.2)+ding(2093,1.2),Ls["q2"]["end"]+0.2,0.7)
# music: 112 bpm electronic beat, Am-F-C-G
bpm=112; b=60/bpm
def hat(): t=T(0.05); return hp(nz(0.05),7000)*np.exp(-t*90)*0.25
def bass(f,d): t=T(d); return lp(np.sign(np.sin(2*np.pi*f*t)),600)*0.12*np.exp(-t*3)
def pluck(f,d=0.3): t=T(d); return (np.sin(2*np.pi*f*t)+0.3*np.sign(np.sin(2*np.pi*f*t)))*np.exp(-t*12)*0.07
mt=lambda m:440*2**((m-69)/12); prog=[(57,60,64),(53,57,60),(48,52,55),(55,59,62)]
t=0.0; bar=0; cdT=(cd-0.2, Ls["q2"]["start"]-0.1)
while t<D-1.5:
    ch=prog[bar%4]
    for k in range(4):
        tt=t+k*b
        if cdT[0]<tt<cdT[1]: continue
        put(mus,kick(0.4,50)*0.55,tt); put(mus,hat(),tt+b/2,1.0,pan=0.3)
        if k%2==1: put(mus,hp(nz(0.15),1500)*np.exp(-T(0.15)*25)*0.18,tt)
        put(mus,bass(mt(ch[0]-24),b*0.9),tt,1.0)
        for j in range(2): put(mus,pluck(mt(ch[(k*2+j)%3]+12)),tt+j*b/2,1.0,pan=0.4*(-1)**j)
    t+=4*b; bar+=1
v,_=sf.read("audio/voice.wav")
e=np.convolve(np.abs(v),np.ones(4800)/4800,'same'); duck=1-0.6*np.clip(e/0.05,0,1); duck=np.convolve(duck,np.ones(4800)/4800,'same')
final=fx*0.6+mus*duck[:,None]*0.8+np.stack([v,v],1)
final[-int(1.5*SR):]*=np.linspace(1,0,int(1.5*SR))[:,None]
final/=max(1,np.abs(final).max()/0.97); sf.write("audio/final_mix.wav",final,SR); print("ok",D)
