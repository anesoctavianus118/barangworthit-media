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
def simpan(y,n,I):subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=%g:TP=-4:LRA=14'%I,'-ar','44100','-b:a','128k',O+n+'.mp3'],input=y.astype(np.float32).tobytes(),check=True);print(n,'%.0f dtk'%(len(y)/SR))
rms=lambda y:np.sqrt((y**2).mean())
def hutan(parts):
    d=baca(parts)[SR:-SR];e=sar(d,140,'high');e=sar(e,700,'high',1)*1.0+e*.35;e=simpul(e,6);w=np.array([rms(e[i:i+SR//2]) for i in range(0,len(e),SR//2)]);print('daun: %.0f dtk, naik-turun %.1f dB'%(len(e)/SR,20*np.log10(np.percentile(w,95)/np.percentile(w,10))),'puncak',round(float(abs(e).max()/rms(e)),1))
    b=muat(D+'/../backsound_seram.mp3');b=sar(b,2300,'low',3)*1+.13*sar(b,2300,'high',3);b=sar(b,110,'high');n=int(len(b)//len(e))or 1;E=np.concatenate([e]*2);m=min(len(E),len(b));b=simpul(b[:m+0],5)
    m=len(e)*(len(b)//len(e))or len(e);y=np.concatenate([e]*(m//len(e)));b=b[:m] if len(b)>=m else np.pad(b,((0,m-len(b)),(0,0)));k=4*SR;u=np.linspace(0,1,k)[:,None];b[:k]*=u;b[-k:]*=1-u
    simpan(y/rms(y)+b/rms(b)*.30,'hutan',-27)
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
def lagu(nama,bpm,prog,mel,bar,I):
    r=np.random.default_rng(5);b=60/bpm;m=Main();m.alat(0,24,54,70,100);m.alat(1,0,74,90,92);m.alat(2,89,64,80,60)
    for q in range(bar):
        g,pd=prog[q%len(prog)];t0=q*4*b
        for k,i in([(0,0),(.5,2),(1,3),(1.5,4),(2,1),(2.5,3),(3,2)] if q%2==0 else [(0,0),(1,2),(1.5,3),(2,4),(3,3)]):m.n(t0+k*b+r.uniform(0,.014),(4-k)*b*.98,0,mk(g[i]),(58 if i==0 else 42)+r.integers(-5,5))
        for x in pd:m.n(t0,4*b*1.01,2,mk(x),34)
    for q,L in mel:
        for k,x,d,v in L:m.n(q*4*b+k*b+r.uniform(0,.016),d*b,1,mk(x),v+r.integers(-3,3))
    T=bar*4*b;y=m.rekam(T+7);n=int(T*SR);z=y[:n].copy();e=y[n:];z[:len(e)]+=e;simpan(z,nama,I);return z
if __name__=='__main__':
    if len(sys.argv)>1:hutan(sys.argv[1:])
    P=[(('F2','C3','A3','C4','E4'),('A3','C4')),(('D3','A3','C4','E4','F4'),('A3','D4')),(('Bb2','F3','A3','D4','F4'),('F3','Bb3')),(('C3','G3','Bb3','D4','E4'),('G3','C4'))]
    M=[(4,[(0,'A4',2,50),(2,'C5',2,46)]),(5,[(0,'F5',3,52)]),(6,[(0,'D5',2,48),(2,'C5',1,42),(3,'A4',1,40)]),(7,[(0,'G4',3.5,46)]),(8,[(1,'C5',1,44),(2,'E5',2,50)]),(9,[(0,'D5',1.5,48),(2,'A4',2,44)]),(10,[(0,'Bb4',1,42),(1,'C5',1,42),(2,'D5',2,48)]),(11,[(0,'C5',4,46)]),
       (16,[(0,'E5',2,50),(2,'C5',2,44)]),(17,[(0,'D5',1,46),(1,'E5',1,44),(2,'F5',2,50)]),(18,[(0,'A5',2,52),(2,'F5',2,44)]),(19,[(0,'G5',3,48)]),(20,[(0,'E5',2,48),(2,'A4',2,42)]),(21,[(0,'C5',3,46)]),(22,[(0,'Bb4',2,44),(2,'A4',2,42)]),(23,[(0,'G4',4,44)])]
    lagu('api',66,P,M,28,-27)
    P=[(('A2','E3','C4','E4','G4'),('C4','E4')),(('F2','C3','A3','C4','G4'),('A3','C4')),(('C3','G3','B3','E4','G4'),('G3','C4')),(('G2','D3','B3','D4','G4'),('G3','B3'))]
    M=[(4,[(0,'E5',3,46)]),(5,[(0,'C5',2,44),(2,'A4',2,40)]),(6,[(0,'G4',2,42),(2,'B4',2,42)]),(7,[(0,'D5',4,46)]),(8,[(1,'C5',1,42),(2,'E5',2,46)]),(9,[(0,'A5',2,48),(2,'G5',2,42)]),(10,[(0,'E5',4,46)]),(11,[(0,'D5',2,42),(2,'B4',2,40)]),(16,[(0,'A4',2,42),(2,'C5',2,42)]),(17,[(0,'F5',2,46),(2,'E5',2,42)]),(18,[(0,'G4',4,42)]),(19,[(0,'B4',2,42),(2,'D5',2,42)]),(20,[(0,'C5',4,44)])]
    lagu('embun',60,P,M,24,-27)
