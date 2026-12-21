import numpy as np, json
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR=44100; sr,n=wavfile.read("narr_s.wav"); n=n.astype(np.float32)/32768
if n.ndim>1: n=n.mean(1)
TL=json.load(open("timeline_s.json")); END=TL[-1]["end"]+2.2
N=int(END*SR); rng=np.random.default_rng(9)
def lp(x,f): b,a=butter(2,f/(SR/2),"low"); return lfilter(b,a,x)
def bp(x,lo,hi): b,a=butter(2,[lo/(SR/2),hi/(SR/2)],"band"); return lfilter(b,a,x)
t=np.arange(N)/SR
voice=np.zeros(N); voice[:min(N,len(n))]=n[:N]
# ombak: noise low-pass dengan amplitudo naik-turun
waves=lp(rng.standard_normal(N),500)*(0.55+0.45*np.sin(2*np.pi*t/6.5)**2)
hiss=bp(rng.standard_normal(N),1500,5000)*(0.3+0.7*np.sin(2*np.pi*t/6.5+1)**4)*0.25
wind=bp(rng.standard_normal(N),300,900)*(0.5+0.5*np.sin(2*np.pi*t/11))*0.5
# drone gelap (A minor, sangat pelan) + bel kapal samar
drone=np.zeros(N)
for f,a in [(55,1),(82.4,.6),(110,.35),(130.8,.25)]:
    drone+=a*np.sin(2*np.pi*f*t+np.sin(2*np.pi*0.07*t)*2)
drone=lp(drone,600)*(0.6+0.4*np.sin(2*np.pi*t/9))
def creak(st):
    d=0.9; tt=np.arange(int(d*SR))/SR; f=180+60*np.sin(2*np.pi*1.3*tt)
    s=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-3*tt)*np.sin(np.pi*tt/d)
    i=int(st*SR); m=min(len(s),N-i); fx[i:i+m]+=bp(s,300,2500)[:m]*0.25
def bell(st):
    d=4; tt=np.arange(int(d*SR))/SR
    s=sum(a*np.sin(2*np.pi*f*tt)*np.exp(-k*tt) for f,a,k in [(523,1,0.8),(1250,.4,1.4),(2100,.2,2.2)])
    i=int(st*SR); m=min(len(s),N-i); fx[i:i+m]+=s[:m]*0.18
fx=np.zeros(N)
for st in [3.0,12.5,27.0,31.0,44.0]: creak(st)
bell(TL[2]["start"]-0.3); bell(TL[18]["start"]-0.5)
# hit rendah saat "Tidak ada seorang pun" & "9 tong kosong"
for st in [TL[7]["start"]-0.1, TL[13]["start"]+1.2]:
    d=2.5; tt=np.arange(int(d*SR))/SR; s=np.sin(2*np.pi*(45+20*np.exp(-tt*3))*tt)*np.exp(-1.5*tt)
    i=int(st*SR); m=min(len(s),N-i); fx[i:i+m]+=s[:m]*0.6
def nz(x,p): return x/(np.max(np.abs(x))+1e-9)*p
venv=lp(np.abs(voice),5); venv/=venv.max()+1e-9; duck=1-0.45*np.clip(venv*4,0,1)
bed=(nz(waves,.22)+nz(hiss,.05)+nz(wind,.08)+nz(drone,.14))*duck
mix=nz(voice,.85)+bed+nz(fx,.3)
fi=int(1.0*SR); fo=int(1.5*SR); mix[:fi]*=np.linspace(0,1,fi); mix[-fo:]*=np.linspace(1,0,fo)
mix=np.tanh(mix*1.05)*.92
d=int(.012*SR); R=np.concatenate([np.zeros(d),bed[:-d]])
st=np.stack([mix, mix-bed+R],1)
wavfile.write("mc_audio.wav",SR,(np.clip(st,-1,1)*32767).astype(np.int16)); print("ok",END)
