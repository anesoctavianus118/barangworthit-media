# tenaga suara: dentuman berlapis, terompet perang, paduan suara, genderang, dan mastering yang memberi ruang untuk hantaman
import numpy as np,subprocess
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt
import suasana as s
SR=s.SR;R=np.random.default_rng(77)
tt=lambda d:np.arange(int(d*SR))/SR
def lp(y,f,o=2):return sosfilt(butter(o,min(f,SR*.45),'low',fs=SR,output='sos'),y,axis=0)
def hp(y,f,o=2):return sosfilt(butter(o,f,'high',fs=SR,output='sos'),y,axis=0)
def bp(y,a,b):return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),y,axis=0)
def gergaji(f,d,cent=0,vib=0):
    t=tt(d);f=f*2**(cent/1200)*(1+vib*np.sin(2*np.pi*5.2*t+R.random()*6));p=np.cumsum(f)/SR+R.random();n=int(min(40,6000/np.max(f)));return sum(np.sin(2*np.pi*k*p)/k for k in range(1,n+1))
def lebar(f,d,C=(-13,-6,0,7,12),vib=.0):L=[gergaji(f,d,c,vib) for c in C];return np.stack([sum(a*(1-.16*i) for i,a in enumerate(L)),sum(a*(.36+.16*i) for i,a in enumerate(L))],1)/len(C)
def lengkung(d,a,h,r):t=tt(d);return np.clip(t/a,0,1)*np.where(t<h,1,np.exp(-(t-h)/r))
def sapuan(y,f0,f1,f2):                 # saringan terbuka lalu menutup (campuran tiga pita)
    n=len(y);u=np.linspace(0,1,n);a,b,c=lp(y,f0),lp(y,f1),lp(y,f2);w1=np.clip(u/.10,0,1);w2=np.clip((u-.15)/.7,0,1);return a*(1-w1)[:,None]+b*(w1*(1-w2))[:,None]+c*w2[:,None]
def terompet(f=55,d=2.6,k=3.2):          # BRAAM
    y=lebar(f,d)+.8*lebar(f*2,d)+.45*lebar(f*3,d)+.35*lebar(f*4,d);y=sapuan(y,260,2600,420);y=np.tanh(y*k)/np.tanh(k);return y*lengkung(d,.035,d*.35,d*.24)[:,None]
def koor(F,d,a=.5,r=.6):                 # paduan suara: gergaji bergetar lewat forman "ah"
    y=sum(lebar(f,d,(-9,-3,4,10),.006) for f in F);z=1.*bp(y,520,860)+.75*bp(y,980,1320)+.32*bp(y,2400,3100)+.35*lp(y,420);t=tt(d);return z*(np.clip(t/a,0,1)*np.clip((d-t)/r,0,1))[:,None]
def genderang(w=1.,f=62):
    d=.95;t=tt(d);x=np.sin(2*np.pi*np.cumsum(f+f*1.7*np.exp(-t*34))/SR)*np.exp(-t/.21);n=lp(R.standard_normal((len(t),2)),950)*np.exp(-t/.045)[:,None]*3.2;c=hp(R.standard_normal((len(t),2)),1800)*np.exp(-t/.008)[:,None]*.5;return np.tanh((x[:,None]*1.5+n+c)*1.7*w)
def gesek(f,d=.15):return lp(lebar(f,d,(-8,0,9)),1500)*lengkung(d,.006,.05,.045)[:,None]
def dahsyat(m,t,w=1.,f=55,terom=1.,ekor=3.8):   # satu dentuman besar: letup, badan, sub panjang, terompet, gemuruh, gema tebing
    d=ekor;q=tt(d);k=np.exp(-q/.010)[:,None]*hp(R.standard_normal((len(q),2)),900)*1.4+np.exp(-q/.05)[:,None]*bp(R.standard_normal((len(q),2)),180,3200)*2.4
    sb=np.sin(2*np.pi*np.cumsum(27+110*np.exp(-q*8.5))/SR)*np.exp(-q/(d*.34));bd=np.tanh(np.sin(2*np.pi*np.cumsum(54+170*np.exp(-q*17))/SR)*np.exp(-q/.42)*4)   # badan 54-220 Hz: terdengar juga di HP
    ga=np.tanh(lp(R.standard_normal((len(q),2)),230,3)*9*np.exp(-q/(d*.30))[:,None])
    y=1.15*k+(1.25*sb+1.0*bd)[:,None]+.55*ga;y=np.tanh(y*1.5)
    for dt,g,p in((.19,.34,-.8),(.37,.24,.8),(.61,.15,-.4)):n=int(dt*SR);e=lp(y[:-n],1500)*g;y[n:]+=e*np.array([1-p*.6,1+p*.6])
    m.hantam(y,t,1.05*w)
    if terom:m.hantam(terompet(f,min(d,3.0)),t+.012,.62*w*terom)
def irama(m,t0,t1,f,bpm=140,g=.5,pola='x..x..x.x..x.xxx',naik=0):
    st=60/bpm/4;i=0;t=t0
    while t<t1-.05:
        u=(t-t0)/max(.01,t1-t0);a=g*(1-naik+naik*u)
        if pola[i%16]=='x':m(genderang(1.+.3*(i%8==0),58 if i%8==0 else 74),t,a*(1. if i%8==0 else .72),.35)
        if i%2==0:m(gesek(f*(2 if (i//2)%4 else 1)*(1.189 if (i//2)%8==6 else 1)),t,a*.42,.2)
        t+=st;i+=1
def geram_naik(m,t0,t1,f,g=.5):           # gemuruh genderang makin rapat menuju hantaman
    t=t0;st=.30
    while t<t1-.10:u=(t-t0)/(t1-t0);m(genderang(1.,66+22*u),t,g*(.35+.65*u),.3);st=.30*(1-u)+.055;t+=st
    d=t1-t0-.09;y=lebar(f,d)+lebar(f*1.5,d)*.7;u=np.linspace(0,1,len(y));y=lp(y,300)*(1-u)[:,None]+lp(y,2600)*u[:,None];m(np.tanh(y*2)*(u**1.8)[:,None],t0,g*.85,.2)
def pasang(M):
    a=M.__init__
    def init(q):a(q);q.h=np.zeros_like(q.y);q.T=[]
    def hantam(q,y,t,g=1.):
        i=int(t*SR);j=max(0,-i);i=max(0,i);y=y[j:]/(np.abs(y).max()+1e-9)*g;y=y[:max(0,len(q.h)-i)];q.h[i:i+len(y)]+=y;q.T.append(t)
    M.__init__=init;M.hantam=hantam
def olah(m,N,jalur,Z,dasar=.62):
    ir=np.random.default_rng(5).standard_normal((int(3.6*SR),2))*np.exp(-np.arange(int(3.6*SR))/SR/.8)[:,None];ir=hp(lp(ir,4600),170);ir/=np.sqrt((ir**2).sum(0));g=lambda y:np.stack([fftconvolve(y[:,c],ir[:,c])[:N] for c in(0,1)],1)
    bed=m.y+g(m.b)*.8;bed/=np.sqrt((bed**2).mean())+1e-9;bed=np.tanh(bed*.55)*.40*dasar/.62
    hit=m.h/max(1e-9,np.abs(m.h).max());hit=hit+.22*g(hp(hit,120))
    # tirai: hening sekejap sebelum hantaman, lalu dasar suara menyingkir
    e=np.abs(hit).max(1);k=int(.004*SR);e=np.convolve(e,np.ones(k)/k,'same');b=np.zeros(N);c=0.;rl=np.exp(-1/(.42*SR/64))
    E=e[:N//64*64].reshape(-1,64).max(1);o=np.zeros(len(E))
    for i,x in enumerate(E):c=max(x,c*rl);o[i]=c
    dk=np.interp(np.arange(N),np.arange(len(o))*64,o);w=1/(1+4.5*np.clip(dk,0,1))
    for t in sorted(set(round(t,2) for t in m.T)):
        i=int((t-.13)*SR);j=int(t*SR)
        if i>0:w[i:j]=np.minimum(w[i:j],np.linspace(1,.08,j-i)**1.5)
    y=bed*w[:,None]+hit*1.02;y=hp(y,27);y=np.tanh(y*1.05)/np.tanh(1.05);y=y[:Z];q=int(.8*SR);y[-q:]*=np.linspace(1,0,q)[:,None]
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','equalizer=f=62:t=q:w=0.9:g=2.5,equalizer=f=170:t=q:w=1:g=1.8,equalizer=f=3200:t=q:w=1.2:g=1.5,volume=-1.2dB,alimiter=limit=0.84:attack=1.5:release=70:level=0','-ar','44100','-b:a','192k',jalur],input=y.astype('f4').tobytes(),check=True)
