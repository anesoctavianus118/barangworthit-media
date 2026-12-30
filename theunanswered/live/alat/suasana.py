# suasana LIVE: rekaman asli "Leaves in the wind" (Gravity Sound, CC BY 4.0) + backsound lama yang dipelankan; lagu tenang gubahan sendiri dimainkan FluidSynth (soundfont GM)
import ctypes as C,numpy as np,subprocess,os,sys,glob,re
from scipy.signal import butter,sosfiltfilt,welch
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..');import potong_suara as ps
D=os.path.dirname(os.path.abspath(__file__));O=D+'/../overlay/musik/';SR=44100
def baca(parts):
    import base64,struct
    b=base64.b64decode(''.join(re.search(r'B64S([A-Za-z0-9+/=]*)B64E',open(z).read()).group(1) for z in parts));P=[];k=0
    while k<len(b):n=b[k]<<8|b[k+1];P.append(b[k+2:k+2+n]);k+=2+n
    o=ps.page([b'OpusHead'+struct.pack('<BBHIhB',1,2,312,48000,0,0)],0,0,2)+ps.page([b'OpusTags'+struct.pack('<I',2)+b'tu'+struct.pack('<I',0)],0,1,0);g=0
    for q in range(0,len(P),40):g+=960*len(P[q:q+40]);o+=ps.page(P[q:q+40],g,2+q//40,4 if q+40>=len(P) else 0)
    open('/tmp/w/y.ogg','wb').write(o);return muat('/tmp/w/y.ogg')
def muat(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
def sar(y,a,t,o=2):return np.stack([sosfiltfilt(butter(o,a,t,fs=SR,output='sos'),y[:,c]) for c in(0,1)],1)
def simpul(y,k):  # loop mulus: ekor dilebur ke awal
    k=int(k*SR);u=np.linspace(0,1,k)[:,None];z=y[:-k].copy();z[:k]=y[:k]*np.sqrt(u)+y[-k:]*np.sqrt(1-u);return z
def simpan(y,n,I):subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','acompressor=threshold=-26dB:ratio=2:attack=60:release=900:makeup=1,loudnorm=I=%g:TP=-4:LRA=9'%I,'-ar','44100','-b:a','128k',O+n+'.mp3'],input=y.astype(np.float32).tobytes(),check=True);print(n,'%.0f dtk'%(len(y)/SR))
rms=lambda y:np.sqrt((y**2).mean())
def hutan(parts):
    d=baca(parts)[SR:-SR];e=sar(d,140,'high');e=sar(e,700,'high',1)*1.0+e*.35;e=simpul(e,6);w=np.array([rms(e[i:i+SR//2]) for i in range(0,len(e),SR//2)]);print('daun: %.0f dtk, naik-turun %.1f dB'%(len(e)/SR,20*np.log10(np.percentile(w,95)/np.percentile(w,10))),'puncak',round(float(abs(e).max()/rms(e)),1))
    b=muat(D+'/../backsound_seram.mp3');b=sar(b,2300,'low',3)*1+.13*sar(b,2300,'high',3);b=sar(b,110,'high');n=int(len(b)//len(e))or 1;E=np.concatenate([e]*2);m=min(len(E),len(b));b=simpul(b[:m+0],5)
    m=len(e)*(len(b)//len(e))or len(e);y=np.concatenate([e]*(m//len(e)));b=b[:m] if len(b)>=m else np.pad(b,((0,m-len(b)),(0,0)));k=4*SR;u=np.linspace(0,1,k)[:,None];b[:k]*=u;b[-k:]*=1-u
    simpan(y/rms(y)+b/rms(b)*.30,'hutan',-27)
def api(crackle,roar):   # api unggun: letupan "Campfire sound ambience" (Glaneur de sons, CC BY 3.0) + gemuruh "Fire Crackle" (Dma62, CC0)
    c=baca([crackle]);l=np.array([rms(c[i:i+SR//2]) for i in range(0,len(c)-SR//2,SR//2)]);a=int(np.argmax(l>np.median(l)*.3))*SR//2+SR//2;c=c[a:-SR//2];c=sar(c,420,'high');c=sar(c,6500,'low',1);c=.75*sar(c,3800,'low',1)+.25*c
    m=np.abs(c).max(1);k=int(.004*SR);from scipy.ndimage import maximum_filter1d,gaussian_filter1d;e=gaussian_filter1d(maximum_filter1d(m,k*3),k)+1e-9;q=np.percentile(e,90);g=np.minimum(1,(q/e)**.62);c*=g[:,None]                     # letupan keras dijinakkan
    c=.62*c+.38*np.roll(c[:,::-1],int(.011*SR),0)                                                                                                     # sedikit lebar
    w=baca([roar])[SR//2:-SR//2];w=sar(sar(w,70,'high'),650,'low');c=simpul(c,3);w=simpul(w,4);n=len(c)*2;C2=np.concatenate([c,np.roll(c,len(c)//3,0)[:, ::-1]]);k=int(1.2*SR);u=np.linspace(0,1,k)[:,None];j=len(c)
    # dua putaran berbeda disambung halus
    C2[j-k:j]*=np.sqrt(1-u)
    C2[:k]*=np.sqrt(u);C2[-k:]*=np.sqrt(1-u);C2[j:j+k]*=np.sqrt(u);W2=np.concatenate([w]*(n//len(w)+1))[:n];W2[:k]*=u;W2[-k:]*=1-u
    simpan(C2/rms(C2)+W2/rms(W2)*.5,'api_unggun',-25)
F=C.CDLL('libfluidsynth.so.3');F.new_fluid_settings.restype=F.new_fluid_synth.restype=C.c_void_p
class Main:
    def __init__(s):
        s.S=C.c_void_p(F.new_fluid_settings());F.fluid_settings_setnum(s.S,b'synth.sample-rate',C.c_double(SR));F.fluid_settings_setnum(s.S,b'synth.gain',C.c_double(.6));F.fluid_settings_setint(s.S,b'synth.polyphony',256)
        s.y=C.c_void_p(F.new_fluid_synth(s.S));s.f=F.fluid_synth_sfload(s.y,b'/usr/share/sounds/sf2/TimGM6mb.sf2',1);F.fluid_synth_set_reverb(s.y,C.c_double(.82),C.c_double(.25),C.c_double(.9),C.c_double(.55));s.E=[]
    def alat(s,ch,pr,pan,rev,vol):
        F.fluid_synth_program_change(s.y,ch,pr)
        for c,v in((10,pan),(91,rev),(93,0),(7,vol)):F.fluid_synth_cc(s.y,ch,c,v)
    def n(s,t,d,ch,k,v):s.E+=[(t,1,ch,k,int(v)),(t+d,0,ch,k,0)]
    def rekam(s,T):
        s.E.sort(key=lambda e:(e[0],e[1]));o=[];p=0
        def lanjut(m):
            nonlocal p
            if m<=p:return
            L=(C.c_float*(m-p))();R=(C.c_float*(m-p))();F.fluid_synth_write_float(s.y,m-p,L,0,1,R,0,1);o.append(np.stack([np.array(L),np.array(R)],1));p=m
        for t,on,ch,k,v in s.E:
            lanjut(int(t*SR));F.fluid_synth_noteon(s.y,ch,k,v) if on else F.fluid_synth_noteoff(s.y,ch,k)
        lanjut(int(T*SR));return np.concatenate(o)
NM={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11};mk=lambda x:NM[x[0]]+x.count('#')-x[1:].count('b')+12*(int(x[-1])+1)
from scipy.signal import fftconvolve
def gema(d,seed,gelap):   # ruang besar & hangat: ekor panjang, makin lama makin gelap
    r=np.random.default_rng(seed);n=int(d*1.6*SR);t=np.arange(n)/SR;h=np.stack([r.normal(size=n) for _ in(0,1)],1);a=sar(h,gelap,'low',1);b=sar(h,gelap*.4,'low',1);w=np.clip(t/d,0,1)[:,None];h=(a*(1-w)+b*2.2*w)*np.exp(-t*6.9/d)[:,None]*np.minimum(1,t/.06)[:,None];h=sar(h,130,'high',1);return h/np.sqrt((h**2).sum(0))
def ruang(x,h):return np.stack([fftconvolve(x[:,c],h[:,c]) for c in(0,1)],1)
def alunan(N,frs,t0,d,v,r):  # pad: sinus berlapis sedikit beda, masuk & keluar 4 detik
    n=int((d+5)*SR);t=np.arange(n)/SR;e=np.minimum(1,t/4.5)**1.5*np.clip((d+5-t)/5,0,1)**1.5;o=np.zeros((n,2))
    for k,f in enumerate(frs):
        for q in range(3):
            p=.5+.45*np.sin(k*2.1+q*2.0);y=sum(a*np.sin(2*np.pi*f*h*(1+(q-1)*.0011)*t+r.uniform(0,6.28)) for h,a in((1,1),(2,.22),(3,.06)));y*=1+.18*np.sin(2*np.pi*(.05+.013*q)*t+k);o[:,0]+=y*np.sqrt(1-p);o[:,1]+=y*np.sqrt(p)
    o*=e[:,None]*v/len(frs);i=int(t0*SR);m=min(n,len(N)-i);N[i:i+m]+=o[:m]
FR=lambda x:440*2**((mk(x)-69)/12)
def lagu(nama,akor,mel,dA,I,seed):   # akor: (bas, [nada pad], [nada kiri]); dA = lama satu akor (detik); mel: per akor [(detik, nada, kekuatan)]
    r=np.random.default_rng(seed);T=len(akor)*dA;m=Main();F.fluid_synth_set_reverb_on(m.y,0);F.fluid_synth_set_chorus_on(m.y,0);m.alat(0,0,58,0,110);m.alat(1,0,70,0,110)
    N=np.zeros((int((T+16)*SR),2))
    for q,(bas,pd,kiri) in enumerate(akor):
        t0=q*dA;m.n(t0+r.uniform(0,.03),dA*.95,0,mk(bas),30);
        for i,x in enumerate(kiri):m.n(t0+(i+1)*dA/6+r.uniform(-.05,.07),dA*.8,0,mk(x),34+r.integers(-3,4))
        alunan(N,[FR(x) for x in pd]+[FR(bas)],t0,dA,.55,r)
        for t,x,v in mel[q]:m.n(t0+t+r.uniform(-.04,.05),5.5,1,mk(x),v+r.integers(-2,3))
    y=m.rekam(T+16);y=np.pad(y,((0,max(0,len(N)-len(y))),(0,0)))[:len(N)]
    y=sar(y,1500,'low',1);y=sar(y,3200,'low',2);y=sar(y,75,'high')          # piano "kain": serangan lembut, tanpa nada tajam
    y/=np.percentile(np.abs(y),99.8);N=sar(N,900,'low',1);N/=np.percentile(np.abs(N),99.8);h=gema(5.5,3,2600)
    B=ruang(y*.85+N*.2,h);n=int(T*SR);z=np.zeros((len(B),2));z[:len(y)]+=y*.36+N*.46;z+=B*.62;o=z[:n].copy();e=z[n:]
    while len(e):k=min(len(e),n);o[:k]+=e[:k];e=e[k:]
    simpan(o,nama,I)
def ketuk(nama,bpm,akor,barPer,I,seed):   # ketukan tenang tanpa melodi: gendang dalam, gesekan halus, kayu jauh, alunan hangat
    r=np.random.default_rng(seed);b=60/bpm;bar=len(akor)*barPer;T=bar*4*b;N=np.zeros((int((T+14)*SR),2));K=N.copy();W=N.copy()
    def p(B,y,t,pan,v):i=max(0,int(t*SR));m=min(len(y),len(B)-i);B[i:i+m,0]+=y[:m]*v*np.sqrt((1-pan)/2);B[i:i+m,1]+=y[:m]*v*np.sqrt((1+pan)/2)
    def dalam(f0,d):t=np.arange(int(d*SR))/SR;return np.sin(2*np.pi*(f0*t+f0*.55*(1-np.exp(-t*26))/26))*np.exp(-t*4.6/d)*np.minimum(1,t/.007)
    def tangan(f0,d):t=np.arange(int(d*SR))/SR;y=np.sin(2*np.pi*f0*t)+.35*np.sin(2*np.pi*f0*1.59*t)*np.exp(-t*9)+.18*np.sin(2*np.pi*f0*2.14*t)*np.exp(-t*14);return y*np.exp(-t*6/d)*np.minimum(1,t/.004)
    def gesek(d):n=int(d*SR);y=r.normal(size=(n,2));y=sar(y,[1700,4200],'band',1)[:,0];return y*np.hanning(n)**1.5
    def kayu(f0):t=np.arange(int(.16*SR))/SR;return np.sin(2*np.pi*f0*t)*np.exp(-t*42)*np.minimum(1,t/.002)
    for q in range(bar):
        t0=q*4*b;j=lambda:r.uniform(-.008,.012);u=q%8
        p(K,dalam(70,.95),t0+j(),0,1.0);p(K,dalam(70,.8),t0+2.5*b+j(),0,.55 if q%2 else .42)
        if q%4==3:p(K,dalam(70,.7),t0+3.5*b+j(),0,.30)
        for k,f,v in([(1,122,.30),(1.75,146,.15),(3,122,.33),(3.5,163,.12)] if q%2==0 else [(1,122,.30),(2,146,.13),(3,122,.33),(3.75,146,.14)]):
            if r.random()<.94:p(W,tangan(f*r.uniform(.99,1.01),.75),t0+k*b+j(),-.25 if f<130 else .3,v*r.uniform(.85,1.1))
        for k in range(4):p(W,gesek(b*.62),t0+(k+.42)*b+j(),.4 if k%2 else -.4,.055+.02*(k%2))
        if u in(2,5,6) and r.random()<.8:p(W,kayu(r.choice([520,590])),t0+r.choice([1.5,2.25,3.25])*b,.55,.08)
    d=barPer*4*b
    for q,pd in enumerate(akor):alunan(N,[FR(x) for x in pd],q*d,d,.55,r)
    N=sar(N,700,'low',1);N/=np.percentile(np.abs(N),99.8);K=sar(K,260,'low',2);K/=np.abs(K).max();W=sar(W,3000,'low',1);W/=np.abs(W).max();h=gema(3.8,3,2400);B=ruang(W*.7+N*.12,h);n=int(T*SR);z=np.zeros((len(B),2));z[:len(N)]+=K*.44+W*.46+N*.20;z+=B*.34;o=z[:n].copy();e=z[n:]
    while len(e):k=min(len(e),n);o[:k]+=e[:k];e=e[k:]
    simpan(o,nama,I)
if __name__=='__main__':
    if len(sys.argv)>1:hutan(sys.argv[1:])   # api('/tmp/w/asli/f3.txt','/tmp/w/asli/f2.txt') untuk api unggun
    A=['D3','A3','D4','E4','A4'];B=['B2','A3','D4','F#4','A4'];C_=['G2','B3','D4','A4','D4'];D_=['A2','A3','D4','E4','A4']
    ketuk('detak',62,[A,A,B,B,C_,C_,D_,A],2+2,-27,4)
