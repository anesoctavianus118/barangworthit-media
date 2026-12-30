# musik LIVE buatan sendiri (sintesis penuh, tanpa sampel): seram tapi jenaka. Keluaran: overlay/musik/{jinjit,wals,kotak,kejar}.mp3 (loop mulus)
import numpy as np,subprocess,os,sys
from scipy.signal import lfilter,fftconvolve,butter,sosfilt
SR=44100;rng=np.random.default_rng(7);OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../overlay/musik/');os.makedirs(OUT,exist_ok=True)
NM={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def f(n):
    p=NM[n[0]]+(n.count('#')-n.count('b'));return 440*2**((p+12*(int(n[-1])+1)-69)/12)
t_=lambda d:np.arange(int(d*SR))/SR
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a): return sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
def petik(fr,d=.5,v=1,terang=.5,red=.994):   # pizzicato / bas petik (Karplus-Strong)
    N=max(2,int(SR/fr));n=int((d+.35)*SR);b=np.zeros(n);w=rng.uniform(-1,1,N);w=lp(np.tile(w,3),900+6000*terang)[N:2*N];b[:N]=w;a=np.zeros(N+2);a[0]=1;a[N]=-red*.5;a[N+1]=-red*.5;y=lfilter([1],a,b);e=np.ones(n);k=int(d*SR);e[k:]=np.exp(-np.arange(n-k)/(.05*SR));y*=e;return v*y/(np.abs(y).max()+1e-9)
def modal(fr,d,R,v=1,ketuk=.15):
    t=t_(d);y=sum(a*np.sin(2*np.pi*fr*r*t+p)*np.exp(-t*k) for r,a,k,p in R if fr*r<16000);y[:400]+=ketuk*rng.uniform(-1,1,min(400,len(y)))*np.linspace(1,0,min(400,len(y)));return v*y*np.minimum(1,t/.0015)
xilo=lambda fr,v=1:modal(fr,.5,[(1,1,11,0),(3.0,.42,19,.3),(6.1,.18,34,.8)],v,.25)
marim=lambda fr,v=1:modal(fr,.8,[(1,1,6.5,0),(3.93,.22,20,.2),(9.2,.07,40,.4)],v,.10)
celes=lambda fr,v=1:modal(fr,1.8,[(1,1,2.6,0),(2.0,.12,4,.1),(4.02,.26,6,.5),(8.1,.06,12,.2)],v,.04)
kotak=lambda fr,v=1:modal(fr,2.4,[(1,1,1.9,0),(2.76,.20,4.5,.3),(5.4,.13,8,.7),(8.93,.05,14,.1)],v,.06)
def klar(fr,d,v=1):
    t=t_(d+.08);vib=1+.004*np.sin(2*np.pi*5.2*t)*np.minimum(1,t/.3);ph=2*np.pi*np.cumsum(fr*vib)/SR;y=np.sin(ph)+.42*np.sin(3*ph)+.20*np.sin(5*ph)+.05*np.sin(2*ph)+.07*np.sin(7*ph);e=np.minimum(1,t/.035)*np.clip((d+.08-t)/.08,0,1);return v*.7*lp(y*e+.02*rng.uniform(-1,1,len(t))*e,3200)
def tere(P,v=1):   # theremin: [(frek,durasi)] meluncur antar nada
    F=np.concatenate([np.full(int(d*SR),x) for x,d in P]);k=int(.11*SR);F=np.convolve(np.pad(np.log(F),(k,k),'edge'),np.hanning(2*k+1)/np.hanning(2*k+1).sum(),'same')[k:-k];n=len(F);t=np.arange(n)/SR;F=np.exp(F)*(1+.012*np.sin(2*np.pi*5.8*t));ph=2*np.pi*np.cumsum(F)/SR;y=np.sin(ph)+.16*np.sin(2*ph)+.05*np.sin(3*ph);return v*y*np.minimum(1,t/.15)*np.clip((n/SR-t)/.25,0,1)
def tuba(fr,d,v=1):
    t=t_(d+.1);ph=2*np.pi*fr*t;y=sum(np.sin(k*ph)*[0,1,.7,.45,.25,.12,.06][k] for k in range(1,7));return v*.6*lp(y,700)*np.minimum(1,t/.02)*np.exp(-t*1.6)*np.clip((d+.1-t)/.1,0,1)
def pad(fr,d,v=1):
    t=t_(d+.8);y=sum(np.sin(2*np.pi*fr*q*t+p)+.4*np.sin(4*np.pi*fr*q*t+p) for q,p in((1,0),(1.004,1),(.996,2)));return v*.3*lp(y,1100)*np.minimum(1,t/.7)*np.clip((d+.8-t)/.8,0,1)
def sikat(v=1,d=.09,a=2500,b=9000): t=t_(d);return v*bp(rng.uniform(-1,1,len(t)),a,b)*np.exp(-t*38)
def ketuk(v=1,fr=900): t=t_(.09);return v*(np.sin(2*np.pi*fr*t)+.5*np.sin(2*np.pi*fr*1.52*t))*np.exp(-t*70)
def dug(v=1): t=t_(.25);return v*np.sin(2*np.pi*(52*t+22*(1-np.exp(-t*30))/30*2))*np.exp(-t*15)
def jentik(v=1): t=t_(.12);return v*bp(rng.uniform(-1,1,len(t)),1400,3400)*np.exp(-t*55)
def tulang(v=1): return sum(np.pad(ketuk(v*(1-.13*i),1500+i*170),(int(i*.028*SR),int((6-i)*.028*SR))) for i in range(6))
class Lagu:
    def __init__(s,bpm,ketukan,bar): s.b=60/bpm;s.k=ketukan;s.n=int(bar*ketukan*s.b*SR);s.x=np.zeros((s.n+4*SR,2));s.r=np.zeros((s.n+4*SR,2))
    def t(s,bar,k,ayun=0): fr=k%1;k2=int(k)+(fr if not ayun or abs(fr-.5)>.01 else .5+ayun);return (bar*s.k+k2)*s.b
    def p(s,y,w,pan=0,basah=.25):
        i=int((w+rng.uniform(-.004,.004))*SR);i=max(0,i);y=y[:len(s.x)-i];g=np.array([np.sqrt((1-pan)/2),np.sqrt((1+pan)/2)]);z=y[:,None]*g;s.x[i:i+len(y)]+=z;s.r[i:i+len(y)]+=z*basah
    def tulis(s,nama,lufs):
        t=t_(2.4);ir=np.stack([rng.normal(size=len(t))*np.exp(-t*3.1) for _ in(0,1)],1);ir=np.stack([lp(ir[:,c],4200) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));w=np.stack([fftconvolve(s.r[:,c],ir[:,c]) for c in(0,1)],1)
        y=np.zeros((len(w),2));y[:len(s.x)]+=s.x;y+=w*.9;L=y[:s.n].copy();e=y[s.n:];
        while len(e): m=min(len(e),s.n);L[:m]+=e[:m];e=e[m:]
        L=np.tanh(L/np.percentile(np.abs(L),99.7)*.9);a=os.path.join('/tmp/w/mu',nama+'.wav');subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-',a],input=L.astype(np.float32).tobytes(),check=True)
        q=subprocess.run(['ffmpeg','-i',a,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;I=float(q[q.rindex('I:')+2:].split('LUFS')[0]);subprocess.run(['ffmpeg','-y','-v','error','-i',a,'-af','volume=%.2fdB'%(lufs-I),'-b:a','112k',OUT+nama+'.mp3'],check=True);print(nama,'%.1f dtk'%(s.n/SR),'asal %.1f LUFS'%I,os.path.getsize(OUT+nama+'.mp3')//1024,'KB')
AK={'Dm':('D','F','A'),'Bb':('Bb','D','F'),'A7':('A','C#','G'),'Gm':('G','Bb','D'),'Eb':('Eb','G','Bb'),'F':('F','A','C'),'E7':('E','G#','D'),'C':('C','E','G'),'B0':('B','D','F')}
def nada(L,bar,seq,alat,v=1,pan=0,basah=.35,ayun=0,okt=0):   # seq: (ketukan, nada, durasi)
    for k,n,d in seq:
        fr=f(n)*2**okt;L.p(alat(fr,d*L.b*.92,v) if alat in(klar,) else alat(fr,v),L.t(bar,k,ayun),pan,basah)
# ---------- 1. jinjit: berjingkat, ayun 4/4 ----------
def jinjit():
    L=Lagu(108,4,32);ay=.16;K=['Dm','Dm','Bb','A7','Gm','Dm','Eb','A7','Dm','Dm','Gm','Dm','Bb','Eb','A7','Dm']*2
    M1=[[(0,'D5',.5),(.5,'F5',.5),(1,'A5',.5),(2,'G#5',.5),(2.5,'A5',.5)],[(0,'D5',.5),(.5,'F5',.5),(1,'A5',.5),(2.5,'Bb5',.5),(3,'A5',.5)],[(0,'F5',.5),(.5,'D5',.5),(1,'Bb4',.5),(2,'C#5',.5),(2.5,'D5',.5)],[(0,'E5',.5),(1,'C#5',.5),(2,'A4',.5),(3,'G#4',.5),(3.5,'A4',.5)],
        [(0,'Bb4',.5),(.5,'D5',.5),(1,'G5',.5),(2,'F#5',.5),(2.5,'G5',.5)],[(0,'F5',.5),(1,'E5',.5),(1.5,'Eb5',.5),(2,'D5',.5)],[(0,'Eb5',.5),(.5,'G5',.5),(1,'Bb5',.5),(2,'A5',.5),(2.5,'G5',.5)],[(0,'E5',.5),(.5,'C#5',.5),(1,'E5',.5),(2,'A4',.5)]]
    M2=[[(0,'A5',1),(1.5,'G#5',.5),(2,'A5',1)],[(0,'F5',1),(1.5,'E5',.5),(2,'D5',1.5)],[(0,'G5',1),(1.5,'F#5',.5),(2,'G5',1)],[(0,'F5',.7),(1,'E5',.7),(2,'D5',1.5)],[(0,'D5',.7),(1,'F5',.7),(2,'Bb5',1.5)],[(0,'G5',.7),(1,'Eb5',.7),(2,'Bb4',1.5)],[(0,'C#5',.7),(1,'E5',.7),(2,'G5',.7),(3,'Bb5',.7)],[(0,'A5',.5),(.5,'F5',.5),(1,'D5',2)]]
    for b in range(32):
        a=AK[K[b]];r=a[0];oc='2' if r in'DEFGC' or r=='Eb' else '1'
        L.p(petik(f(r+oc),.42,1.0,.35),L.t(b,0),-.1,.12);L.p(petik(f(a[2]+('1' if NM[a[2][0]]>8 else '2')),.36,.85,.35),L.t(b,2),-.1,.12)
        if b%4==3:L.p(petik(f('G#1'),.2,.6,.3),L.t(b,3.5,ay),-.1,.12)
        for k in(1,3):
            for i,n in enumerate(a):L.p(petik(f(n+('4' if NM[n[0]]<5 else '3')),.10,.34,.7),L.t(b,k),.35-.2*i,.3)
        for k in(1,3):L.p(jentik(.38),L.t(b,k),.25,.35)
        for k in(.5,1.5,2.5,3.5):L.p(sikat(.10),L.t(b,k,ay),-.3,.1)
        L.p(dug(.5),L.t(b,0),0,.05)
        s=b%16
        if s<8:nada(L,b,M1[s],marim if b<16 else xilo,.62,.15,.35,ay);b>=16 and nada(L,b,M1[s],celes,.16,-.4,.6,ay,1)
        else:nada(L,b,M2[s-8],klar,.30,-.25,.45,ay,-1);nada(L,b,[(3,a[1]+'5',.4),(3.5,a[2]+'5',.4)],celes,.22,.5,.6,ay)
        if s in(7,15):L.p(tulang(.20),L.t(b,3),.55,.4)
    L.tulis('jinjit',-22)
# ---------- 2. wals: wals hantu 3/4 dengan theremin ----------
def wals():
    L=Lagu(144,3,48);K=['Dm','Dm','A7','A7','A7','A7','Dm','Dm','Gm','Gm','Dm','Dm','E7','E7','A7','A7']
    for b in range(48):
        a=AK[K[b%16]];r=a[0] if b%2==0 else a[2];L.p(tuba(f(r+('2' if NM[r[0]]<9 else '1')),.42,.75),L.t(b,0),-.15,.15);L.p(dug(.35),L.t(b,0),0,.05)
        for k in(1,2):
            for i,n in enumerate(a):L.p(petik(f(n+('4' if NM[n[0]]<5 else '3')),.12,.32,.65),L.t(b,k),.3-.3*i,.3)
            L.p(sikat(.13,.07),L.t(b,k),.3,.15)
    T=[('A4',3),('F5',2),('E5',1),('G5',3),('E5',3),('C#5',3),('G5',2),('F5',1),('A5',3),('D5',3),('Bb5',3),('A5',2),('G5',1),('A5',3),('F5',3),('G#5',3),('B5',3),('A5',5),('G5',1)]
    for o in(0,32):L.p(tere([(f(n),d*L.b) for n,d in T],.34),L.t(o,0),.1,.7)
    X=[[(0,'D5',1),(.5,'E5',1),(1,'F5',1),(2,'A5',1)],[(0,'G#5',1),(1,'A5',1)],[(0,'C#5',1),(.5,'D5',1),(1,'E5',1),(2,'G5',1)],[(0,'F#5',1),(1,'G5',1)],[(0,'Bb5',1),(1,'A5',1),(2,'G5',1)],[(0,'E5',1),(1,'C#5',1),(2,'E5',1)],[(0,'F5',1),(.5,'E5',1),(1,'D5',1)],[(0,'A4',1),(1,'D5',1)],[(0,'Bb4',1),(.5,'D5',1),(1,'G5',1),(2,'Bb5',1)],[(0,'A5',1),(1,'G5',1)],[(0,'F5',1),(.5,'A5',1),(1,'D6',1)],[(0,'C#6',1),(1,'D6',1)],[(0,'B5',1),(1,'G#5',1),(2,'E5',1)],[(0,'D5',1),(1,'E5',1),(2,'G#5',1)],[(0,'A5',1),(.5,'Bb5',1),(1,'A5',1),(2,'G5',1)],[(0,'E5',1),(1,'C#5',1),(2,'A4',1)]]
    for b in range(16):nada(L,16+b,X[b],xilo,.55,-.2,.35);nada(L,32+b,X[b],celes,.20,-.45,.6)
    for b in(7,23,39,47):L.p(tulang(.2),L.t(b,1),.5,.4)
    L.tulis('wals',-22)
# ---------- 3. kotak: kotak musik pelan yang nakal ----------
def kotakm():
    L=Lagu(92,4,24);K=['Dm','F','C','Gm','Bb','Dm','Eb','A7','Dm','F','Gm','B0','Bb','A7','Dm','Dm']
    M=[[(0,'A5'),(1,'D6'),(1.5,'C#6'),(2,'D6'),(3,'F6')],[(0,'E6'),(1,'C6'),(2,'A5'),(3,'C6')],[(0,'G5'),(1,'C6'),(1.5,'B5'),(2,'C6'),(3,'E6')],[(0,'D6'),(1,'Bb5'),(2,'G5')],[(0,'F5'),(.5,'Bb5'),(1,'D6'),(2,'C6'),(3,'Bb5')],[(0,'A5'),(1,'F5'),(2,'D5'),(3,'F5')],[(0,'G5'),(.5,'Bb5'),(1,'Eb6'),(2,'D6'),(3,'Bb5')],[(0,'A5'),(1,'C#6'),(2,'E6'),(3,'G6')]]
    for b in range(24):
        a=AK[K[b%16]]
        for i,n in enumerate((a[0],a[1],a[2],a[1])*2):L.p(kotak(f(n+('5' if NM[n[0]]<3 else '4')),.16),L.t(b,i*.5),-.35+.1*i,.55)
        nada(L,b,[(k,n,1) for k,n in M[b%8]],kotak,.42,.15,.6)
        L.p(petik(f(a[0]+('2' if NM[a[0][0]]<9 else '1')),.9,.75,.25),L.t(b,0),0,.2)
        if b>=8:
            L.p(petik(f(a[2]+('2' if NM[a[2][0]]<9 else '1')),.4,.5,.25),L.t(b,2.5),0,.2)
            for k in(1,3):L.p(jentik(.26),L.t(b,k),.3,.4)
            for k in(0,2):L.p(ketuk(.12,700),L.t(b,k+.5),-.4,.4)
        if 8<=b<16:
            for n in a:L.p(pad(f(n+'3'),4*L.b,.16),L.t(b,0),0,.6)
        if b in(11,15,23):nada(L,b,[(2,'A4',.6),(2.7,'G#4',.5),(3.2,'A4',.8)],klar,.24,-.4,.5,0,-1)
    L.tulis('kotak',-23)
# ---------- 4. kejar: PENCARIAN x2 ----------
def kejar():
    L=Lagu(166,4,24);K=['Dm','Dm','Eb','Dm','Gm','Dm','Bb','A7']
    R=[[(0,'D5'),(.5,'D5'),(1,'F5'),(1.5,'D5'),(2,'A5'),(2.5,'G#5'),(3,'A5'),(3.5,'F5')],[(0,'D5'),(.5,'E5'),(1,'F5'),(1.5,'G5'),(2,'A5'),(3,'D6')],[(0,'Eb6'),(.5,'Bb5'),(1,'G5'),(1.5,'Bb5'),(2,'Eb6'),(2.5,'D6'),(3,'Bb5'),(3.5,'G5')],[(0,'A5'),(.5,'F5'),(1,'D5'),(1.5,'F5'),(2,'A5'),(3,'A5')],[(0,'Bb5'),(.5,'A5'),(1,'G5'),(1.5,'F#5'),(2,'G5'),(2.5,'Bb5'),(3,'D6')],[(0,'C#6'),(.5,'D6'),(1,'A5'),(1.5,'F5'),(2,'D5'),(3,'D5')],[(0,'F5'),(.5,'G5'),(1,'G#5'),(1.5,'A5'),(2,'Bb5'),(3,'D6')],[(0,'C#6'),(.5,'A5'),(1,'G5'),(1.5,'E5'),(2,'C#5'),(2.5,'E5'),(3,'A5')]]
    for b in range(24):
        a=AK[K[b%8]]
        for k in range(4):
            n=(a[0],a[2])[k%2];L.p(petik(f(n+('2' if NM[n[0]]<9 else '1')),.22,.9,.5),L.t(b,k),-.1,.1);L.p(dug(.55 if k%2==0 else .25),L.t(b,k),0,.05);L.p(sikat(.16,.05),L.t(b,k+.5),.3,.1)
            for i,m in enumerate(a):L.p(petik(f(m+('4' if NM[m[0]]<5 else '3')),.08,.26,.75),L.t(b,k+.5),.35-.3*i,.25)
        for k in(1,3):L.p(jentik(.42),L.t(b,k),.2,.3)
        nada(L,b,[(k,n,.5) for k,n in R[b%8]],xilo,.62,.1,.3)
        if b>=8:nada(L,b,[(0,a[1]+'4',1.6),(2,a[2]+'4',1.6)],klar,.24,-.35,.35)
        if b>=16:nada(L,b,[(k,n,.5) for k,n in R[b%8] if k%1==0],celes,.18,-.5,.5,0,1)
        if b%8==7:L.p(tulang(.24),L.t(b,3),.5,.4)
    L.tulis('kejar',-21)
if __name__=='__main__':
    for g in(jinjit,wals,kotakm,kejar):g()
