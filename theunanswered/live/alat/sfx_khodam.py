# suara gim ADU KHODAM: semua disintesis sendiri (tanpa sampel orang lain)
import numpy as np,subprocess,os,sys
import orkes as K
from orkes import tt,lp,hp,bp,gergaji,lebar,lengkung,SR
R=np.random.default_rng(9);O='../overlay/kh/s/';os.makedirs(O,exist_ok=True)
N=lambda d:R.standard_normal((int(d*SR),2))
class M:
    def __init__(s,d):s.y=np.zeros((int(d*SR),2))
    def __call__(s,y,t=0,g=1.,pan=0):
        if y.ndim==1:y=np.stack([y,y],1)
        y=y/(np.abs(y).max()+1e-9)*g*np.array([1-max(0,pan),1+min(0,pan)]);i=int(t*SR);y=y[:max(0,len(s.y)-i)];s.y[i:i+len(y)]+=y
def gema(y,d=1.6,w=.25,t=.5):
    from scipy.signal import fftconvolve
    r=R.standard_normal((int(d*SR),2))*np.exp(-tt(d)/t)[:,None];r=hp(lp(r,5000),200);r/=np.sqrt((r**2).sum(0));return y+w*np.stack([fftconvolve(y[:,c],r[:,c])[:len(y)] for c in(0,1)],1)
def simpan(n,m,pk=.9,g=1.3,bit='128k'):
    y=m.y if isinstance(m,M) else m;y=np.tanh(y/np.abs(y).max()*g)/np.tanh(g)*pk;q=int(min(.05,len(y)/SR*.1)*SR);y[-q:]*=np.linspace(1,0,q)[:,None]
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-ar','44100','-b:a',bit,O+n+'.mp3'],input=y.astype('f4').tobytes(),check=True)
def nada(f,d,a=.004,r=.25,h=(1,.35,.12)):t=tt(d);return sum(k*np.sin(2*np.pi*f*(i+1)*t) for i,k in enumerate(h))*np.clip(t/a,0,1)*np.exp(-t/r)
def lonceng(f,d=1.6):t=tt(d);return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/q) for r,a,q in((1,1,.6),(2.01,.5,.4),(2.76,.35,.25),(5.4,.2,.12)))*np.clip(t/.002,0,1)
def swip(d,a,b,g=1):
    y=N(d);u=np.linspace(0,1,len(y));o=np.zeros_like(y);n=12
    for i in range(n):c=a*(b/a)**(i/(n-1));w=np.exp(-((u*(n-1)-i)/1.1)**2);o+=bp(y,c*.7,min(c*1.4,20000))*w[:,None]
    return o*np.sin(np.pi*u)[:,None]**.8*g
def dentum(d=2.4,f0=150,f1=30,k=3):q=tt(d);s=np.sin(2*np.pi*np.cumsum(f1+f0*np.exp(-q*9))/SR)*np.exp(-q/(d*.26));b=np.tanh(np.sin(2*np.pi*np.cumsum(58+190*np.exp(-q*18))/SR)*np.exp(-q/.35)*4);c=hp(N(d),1200)*np.exp(-q/.012)[:,None];n=lp(N(d),420,3)*np.exp(-q/(d*.2))[:,None]*3.5;return np.tanh(((1.2*s+b)[:,None]+c*.9+n)*k*.5)
def raung(f,d,k=1.):   # raungan makhluk: gergaji kasar + desis lewat forman bergerak
    t=tt(d);e=np.clip(t/.09,0,1)*np.clip((d-t)/.35,0,1);p=f*(1+.35*np.sin(np.pi*np.clip(t/d,0,1))+.05*np.sin(2*np.pi*27*t)+.03*R.standard_normal(len(t)).cumsum()/np.sqrt(len(t)));x=np.sign(np.sin(2*np.pi*np.cumsum(p)/SR))*.5+gergaji(f,d)*.4;x=x*(1+.7*np.sin(2*np.pi*(31+9*np.sin(2*np.pi*2*t))*t));y=np.stack([x,np.roll(x,190)],1)+N(d)*.35;z=bp(y,280,620)*1.3+bp(y,900,1500)*.8+lp(y,220)*1.2+bp(y,2300,3300)*.3;return np.tanh(z*2.4*k)*e[:,None]
m=M(.09);m(nada(880,.09,.001,.02),0,.6);m(hp(N(.03),2500)*np.exp(-tt(.03)/.006)[:,None],0,.8);simpan('tik',m)
simpan('wus',swip(.55,300,4200));simpan('wus2',swip(.9,2600,200))
m=M(.5);[m(np.sin(2*np.pi*np.cumsum(46+60*np.exp(-tt(.28)*30))/SR)*np.exp(-tt(.28)/.07),t,g) for t,g in((0,1),(.20,.7))];simpan('jantung',m)
m=M(3.0);u=tt(2.9)/2.9
for i,f in enumerate((55,82.4,110,164.8)):y=lebar(f,2.9);y=lp(y,300)*(1-u)[:,None]+lp(y,3800)*u[:,None];m(y*(u**1.7)[:,None],0,.45)
t=0
while t<2.85:m(K.genderang(1.,70+60*t/2.9),t,.25+.6*t/2.9);t+=.24*(1-t/2.9)+.045
m(swip(2.9,200,9000)*(u**2)[:,None],0,.6);simpan('naik',m)
CH=[(261.6,329.6,392),(293.7,370,440,554),(311,392,466,622),(261.6,329.6,392,523.3,659),(277,349,415.3,554.4,698.5,830.6),(196,261.6,329.6,392,523.3,659,784)]
for k in range(6):      # bam: makin tinggi tingkat, makin menggelegar dan makin megah
    d=[2.0,2.4,3.0,4.0,5.2,7.5][k];m=M(d);m(dentum(min(d,1.6+.5*k),150+10*k,30-k),0,1.);m(swip(.5,5000,300),0,.35)
    for j,f in enumerate(CH[k]):m(lebar(f/(1 if k<3 else 2),min(d,1.4+.5*k))*lengkung(min(d,1.4+.5*k),.01,.25+.12*k,.35+.14*k)[:,None],.02,.20+.02*k);m(lonceng(f*2,1.8),.05+j*.055,.22)
    if k>=2:m(K.terompet(55 if k<4 else 41.2,min(d,2.6)),.03,.5+.05*k)
    if k>=3:m(K.koor([f/2 for f in CH[k]],min(d,2.5+.5*(k-3)),.1,.8),.05,.55);m(dentum(2.2,170,27),.42,.7)
    if k>=4:m(dentum(3.,190,25),.95,.9);[m(lonceng(f*4,1.6),1.0+j*.09,.16) for j,f in enumerate(CH[k])]
    if k==5:
        for q in(1.7,2.5,3.4):m(dentum(3.4,200,24),q,1.);m(K.terompet(49,2.4),q,.6)
        m(K.koor((196,261.6,329.6,392,523),4.4,.4,1.2),2.4,.7)
    simpan('bam%d'%k,gema(m.y,1.8,.22+.03*k,.5),.95,1.3+.12*k,'160k')
for i,(f,d) in enumerate(((230,.7),(150,1.0),(98,1.3),(62,1.9))):simpan('raung%d'%i,gema(raung(f,d),.9,.15,.25))
for i in range(3):m=M(.7);m(dentum(.7,120+30*i,44),0,1);m(hp(N(.2),700)*np.exp(-tt(.2)/.03)[:,None],0,.7);simpan('pukul%d'%i,m,.9,1.8)
m=M(3.2);m(dentum(3.2,200,27,4),0,1);m(K.terompet(46,2.4),.02,.6);m(swip(1.,7000,200),0,.5);simpan('ultimate',gema(m.y,1.6,.25,.5),.95,1.7)
m=M(1.6);[m(lonceng(f,1.3),i*.07,.5) for i,f in enumerate((784,988,1175,1568,1976))];simpan('hadiah',gema(m.y,1.,.2,.3))
m=M(3.4);[(m(lebar(f,.5)*lengkung(.5,.01,.12,.14)[:,None],t,.5),m(lebar(f*1.5,.5)*lengkung(.5,.01,.12,.14)[:,None],t,.35),m(K.genderang(1.),t,.5)) for f,t in((261.6,0),(261.6,.16),(261.6,.32),(349.2,.5),(440,.78))];[m(lebar(f,1.9)*lengkung(1.9,.02,.7,.4)[:,None],1.05,.42) for f in(261.6,349.2,440,523.3,698.5)];m(K.koor((261.6,349.2,440),1.9,.1,.7),1.05,.4);simpan('menang',gema(m.y,1.4,.22,.4))
m=M(1.3);[m(nada(f,.5,.005,.2),i*.2,.6) for i,f in enumerate((392,370,349,294))];simpan('kalah',gema(m.y,.9,.2,.3))
m=M(1.6);t=tt(1.5);[m(bp(N(1.5),500+130*i,1300+260*i)*(np.clip(t/.15,0,1)*np.exp(-t/.5)*(1+.4*np.sin(2*np.pi*(5+i)*t)))[:,None],0,.5) for i in range(4)];simpan('sorak',m)
m=M(.5);m(nada(523,.3,.004,.09),0,.6);m(nada(784,.35,.004,.12),.08,.6);simpan('masuk',m)
m=M(.10);m(nada(1,.1),0,0.001);t=tt(.07);simpan('bip',np.stack([(np.sign(np.sin(2*np.pi*330*t))*.4+np.sin(2*np.pi*330*t))*np.exp(-t/.03)]*2,1),.5)
m=M(1.3);m(raung(70,1.2,1.4),0,.5);m(dentum(1.3,120,34),0,.8);simpan('tantang',m)
# musik balai: petikan gamelan-pop riang; musik arena: genderang dan bas
def petik(f,d=.9):t=tt(d);return (np.sin(2*np.pi*f*t)+.45*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.08)+.25*np.sin(2*np.pi*f*4.1*t)*np.exp(-t/.05))*np.clip(t/.002,0,1)*np.exp(-t/.28)
def lagu(n,bpm,bar,AK,MEL,berat):
    b=60/bpm;d=bar*4*b;m=M(d+1.5)
    for i in range(bar):
        A=AK[i%len(AK)];t0=i*4*b
        for f in A[1:]:m(lp(lebar(f,4*b),1100 if not berat else 1500)*(np.clip(tt(4*b)/.3,0,1)*np.clip((4*b-tt(4*b))/.3,0,1))[:,None],t0,.07)
        for q in range(8 if berat else 4):s=.5 if berat else 1;m(lp(lebar(A[0],b*.45),500 if not berat else 800)*lengkung(b*.45,.005,.08,.10)[:,None],t0+q*b*s,.30 if berat else .22)
        for q in range(16):
            if berat:
                if 'x..x..x.x.x.x.xx'[q]=='x':m(K.genderang(1.,60 if q%8==0 else 84),t0+q*b/4,.42 if q%8==0 else .24)
                if q%2==0:m(hp(N(.05),6000)*np.exp(-tt(.05)/.012)[:,None],t0+q*b/4,.07)
            else:
                if q in(0,8,10):m(nada(62,.22,.002,.07),t0+q*b/4,.34)
                if q in(4,12):m(bp(N(.12),900,5000)*np.exp(-tt(.12)/.03)[:,None],t0+q*b/4,.14)
                if q%2:m(hp(N(.04),7000)*np.exp(-tt(.04)/.01)[:,None],t0+q*b/4,.05)
        for q,s in enumerate(MEL[i%len(MEL)]):
            if s!='.':
                f=A[1+int(s)%(len(A)-1)]*(2 if int(s)<len(A)-1 else 4);m(petik(f) if not berat else lebar(f/1,.3)*lengkung(.3,.004,.07,.08)[:,None],t0+q*b/2,.20 if not berat else .13,.3*np.sin(q))
    y=gema(m.y,1.2,.16,.35);L=int(d*SR);z=y[:L].copy();z[:len(y)-L]+=y[L:];simpan(n,z,.7,1.1,'128k')
a=lambda *x:[440*2**((v-69)/12) for v in x]
lagu('lagu_balai',104,16,[a(41,60,65,69,72),a(43,59,62,67,71),a(45,60,64,69,72),a(36,60,64,67,72)],['0.2.31.2','1.3.20.1','2.1.30.2','3.2.1.0.','0.23.1.2','3.1.2..0','1.2.3.21','0...2.3.'],0)
lagu('lagu_arena',148,16,[a(40,59,64,67),a(36,60,64,67),a(43,59,62,67),a(38,57,62,66)],['0..1..2.','2..1..0.','0..2..1.','1.2.1.0.'],1)
