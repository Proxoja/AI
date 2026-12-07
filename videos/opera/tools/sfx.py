import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR=48000; rng=np.random.default_rng(5)
TL=json.load(open("tl.json")); D=TL["duration"]; N=int(D*SR)
mix=np.zeros((N,2)); mus=np.zeros((N,2))
T=lambda d: np.arange(int(d*SR))/SR
def put(buf,x,t0,g=1.0,pan=0.0):
    if x.ndim==1: x=np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1)
    s=int(t0*SR)
    if s>=len(buf): return
    if s<0: x=x[-s:]; s=0
    e=min(len(buf),s+len(x)); buf[s:e]+=x[:e-s]*g
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def noise(d): return rng.standard_normal(int(d*SR))
def thud(d=0.7,f=55):
    t=T(d); ph=2*np.pi*np.cumsum(f*(1+2*np.exp(-t*25)))/SR
    return np.sin(ph)*np.exp(-t*6)+lp(noise(d),400)*np.exp(-t*18)*0.5
def step(): t=T(0.25); return lp(noise(0.25),900)*np.exp(-t*30)*0.6+thud(0.25,90)*0.4
def scrape(d=0.8): t=T(d); return bp(noise(d),300,2500)*np.sin(np.pi*t/d)*0.25
def clang(d=1.6):
    t=T(d); fs=[523,1187,1745,2611,3920,5230]
    x=sum(np.sin(2*np.pi*f*(1+0.002*k)*t)*np.exp(-t*(2.5+k*1.2)) for k,f in enumerate(fs))/4
    return x+hp(noise(d),3000)*np.exp(-t*40)*0.8
def shatter(d=1.6):
    x=np.zeros(int(d*SR))
    for _ in range(70):
        p=int(rng.uniform(0,0.9)*SR*(rng.uniform()**2)); L=rng.integers(300,2500)
        if p+L<len(x): x[p:p+L]+=bp(rng.standard_normal(L),rng.uniform(400,3000),rng.uniform(3500,9000))*np.exp(-np.arange(L)/rng.uniform(150,700))*rng.uniform(.3,1)
    return x*0.7+thud(d,45)*0.7
def whoosh(d=0.7,f0=300,f1=3000):
    n=noise(d); out=np.zeros_like(n); seg=int(SR*0.02)
    for i in range(0,len(n),seg):
        f=f0*(f1/f0)**(i/len(n)); out[i:i+seg]=bp(n[max(0,i-seg):i+seg],f*0.7,min(f*1.4,20000))[-len(n[i:i+seg]):]
    return out*np.sin(np.pi*T(d)/d)**2*0.5
def hooves():
    x=np.zeros(int(0.7*SR))
    for k,s in enumerate([0,0.09,0.32,0.41]):
        c=bp(noise(0.08),500,3500)*np.exp(-T(0.08)*60); i=int(s*SR); x[i:i+len(c)]+=c*(0.8 if k%2 else 1)
    return x
def drum(d=1.2,f=60):
    t=T(d); return np.sin(2*np.pi*np.cumsum(f*(1+0.6*np.exp(-t*30)))/SR)*np.exp(-t*4)+lp(noise(d),300)*np.exp(-t*20)*0.4
def horn(d=1.6,f=147):
    t=T(d); x=sum(np.sign(np.sin(2*np.pi*f*h*t))/h for h in (1,1.5,2))
    return lp(x,1400)*0.12*np.minimum(1,t/0.15)*np.minimum(1,(d-t)/0.4)
def thunder(d=4.0):
    t=T(d); n=noise(d); return lp(n,600)*(np.exp(-t*1.2)+0.6*np.exp(-np.abs(t-0.6)*4))*1.2+hp(n,2000)*np.exp(-t*12)*0.6
def wind(d):
    t=T(d); n=noise(d); return bp(n,200,900)*0.05*(0.6+0.4*np.sin(2*np.pi*0.07*t))
def fire(d):
    x=bp(noise(d),200,2000)*0.015; 
    for _ in range(int(d*14)):
        p=rng.integers(0,len(x)-600); L=rng.integers(80,500); x[p:p+L]+=hp(rng.standard_normal(L),2000)*np.exp(-np.arange(L)/50)*0.25
    return x
put(mix,wind(D),0,1.0); put(mix,fire(D),0,0.8,pan=0.3)
put(mix,whoosh(2.0,150,2500),0.2,0.8); put(mix,drum(2.0,48),1.0,0.9)
CHK={"11. Fil×b5+","15. Fil×d7+","16. Farzin b8+!!"}
for m in TL["moves"]:
    s,d,u=m["start"],m["dur"],m["uci"]
    knight = u in ("g1f3","g8f6","b1c3","c3b5","b8d7","f6d7","d7b8")
    if u=="O-O-O":
        put(mix,scrape(1.6),s+0.1,1.0); put(mix,thud(0.8,50),s+1.8,0.8); continue
    if knight: put(mix,whoosh(0.6,400,2500),s+0.15,0.7); put(mix,hooves(),s+0.1,0.6); put(mix,thud(0.5,70),s+d-0.55,0.6)
    else:
        put(mix,scrape(d*0.7),s+0.1,0.8)
        for k in range(3): put(mix,step(),s+0.15+k*0.28,0.7,pan=0.2*(-1)**k)
    if m["cap"]:
        hit=s+d-0.7
        put(mix,whoosh(0.4,800,5000),hit-0.3,0.7); put(mix,clang(),hit,0.8); put(mix,shatter(),hit+0.08,0.9)
    if m["label"] in CHK or "+" in m["label"]:
        put(mix,drum(1.4,55),s+d-0.2,1.0); put(mix,horn(1.6,147),s+d-0.1,0.9)
    if "#" in m["label"]:
        put(mix,clang(2.5),s+d-0.6,1.0); put(mix,drum(2.0,45),s+d-0.3,1.3); put(mix,thunder(5),s+d,1.2); put(mix,shatter(2.0),s+d+0.9,0.8)
# --- epic music: Dm drone strings + taiko pulse, intensity grows ---
bpm=84; beat=60/bpm
def string_pad(fs,d):
    t=T(d); x=sum(np.sin(2*np.pi*f*t+0.3*np.sin(2*np.pi*5*t))+0.5*np.sin(2*np.pi*f*2.003*t) for f in fs)
    return lp(x,1500)*0.03*np.minimum(1,np.minimum(t/0.8,(d-t)/0.8))
def mt(m): return 440*2**((m-69)/12)
prog=[(50,57,62,65),(46,53,58,62),(48,55,60,64),(45,52,57,61)]  # Dm Bb C A
t=0; bar=0; mateT=[m for m in TL["moves"] if "#" in m["label"]][0]
mate=mateT["start"]+mateT["dur"]
while t<D-2:
    dur=4*beat; ch=prog[bar%4]; inten=min(1,t/(mate))
    put(mus,string_pad([mt(m) for m in ch],dur+0.6),t,1.0)
    if t<mate-1:
        for k in range(4):
            g=0.25+0.5*inten
            put(mus,drum(0.6,52)*0.5,t+k*beat,g)
            if inten>0.4 and k%2==1: put(mus,drum(0.4,90)*0.3,t+k*beat+beat/2,g)
    t+=dur; bar+=1
# triumphant chord after mate
put(mus,string_pad([mt(m) for m in (50,57,62,66,69)],6)*2.0,mate+1.5,1.0)
v,_=sf.read("audio/voice.wav")
e=np.convolve(np.abs(v),np.ones(4800)/4800,'same'); duck=1-0.55*np.clip(e/0.05,0,1); duck=np.convolve(duck,np.ones(9600)/9600,'same')
mus*=duck[:,None]; mix[:, :]*= (1-0.25*np.clip(e/0.05,0,1))[:,None]
final=mix*0.5+mus*0.9+np.stack([v,v],1)*0.95
final[-int(2*SR):]*=np.linspace(1,0,int(2*SR))[:,None]
final/=max(1,np.abs(final).max()/0.97)
sf.write("audio/final_mix.wav",final,SR); print("ok",D)
