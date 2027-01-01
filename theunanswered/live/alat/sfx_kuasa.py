# Efek suara ADU KEKUATAN: sintesis sendiri + rekaman di overlay/sfx (lihat KREDIT_SUARA.md). Keluaran overlay/ku/s/
import numpy as np,subprocess,os,sys,re
import orkes as K
from orkes import tt,lp,hp,bp,gergaji,lebar,lengkung,SR
from scipy.signal import fftconvolve
O='../overlay/ku/s/';F='../overlay/sfx/';os.makedirs(O,exist_ok=True);R=np.random.default_rng(21)
N=lambda d:R.standard_normal((int(d*SR),2))
def rek(n,laju=1.):y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',F+n+'.mp3','-af',f'asetrate={int(44100*laju)},aresample={SR}' ,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,'f4').reshape(-1,2);return y.astype(float)
class M:
    def __init__(s,d):s.y=np.zeros((int(d*SR),2))
    def __call__(s,y,t=0,g=1.,pan=0):
        if y.ndim==1:y=np.stack([y,y],1)
        y=y/(np.abs(y).max()+1e-9)*g*np.array([1-max(0,pan),1+min(0,pan)]);i=int(t*SR);y=y[:max(0,len(s.y)-i)];s.y[i:i+len(y)]+=y;return s
def gema(y,d=1.6,w=.25,t=.5):r=R.standard_normal((int(d*SR),2))*np.exp(-tt(d)/t)[:,None];r=hp(lp(r,5000),180);r/=np.sqrt((r**2).sum(0));return y+w*np.stack([fftconvolve(y[:,c],r[:,c])[:len(y)] for c in(0,1)],1)
def simpan(n,m,w=.25,g=1.3,pk=.95,bit='128k',masuk=0,keluar=.25,rt=.5):
    y=m.y if isinstance(m,M) else m;y=hp(gema(y,1.8,w,rt) if w else y,26);y=np.tanh(y/np.abs(y).max()*g)/np.tanh(g)*pk;d=len(y)/SR;q=int(min(keluar*d,1.2)*SR);y[-q:]*=(np.linspace(1,0,q)**1.5)[:,None]
    if masuk:q=int(masuk*SR);y[:q]*=np.linspace(0,1,q)[:,None]
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-ar','44100','-b:a',bit,O+n+'.mp3'],input=y.astype('f4').tobytes(),check=True)
def amp(d,*P):return np.interp(tt(d),[p[0] for p in P],[p[1] for p in P])[:,None]
def swip(d,a,b,ke=.5,q=1.5):   # desis bergerak; ke = puncak
    y=N(d);u=np.linspace(0,1,len(y));o=np.zeros_like(y);n=14
    for i in range(n):c=a*(b/a)**(i/(n-1));w=np.exp(-((u*(n-1)-i)/1.1)**2);o+=bp(y,c/q**.5,min(c*q**.5,20000))*w[:,None]
    return o*np.where(u<ke,(u/ke)**1.6,((1-u)/(1-ke))**1.1)[:,None]
def bum(d=3.,f0=150,f1=28,k=3.):   # dentuman: letup, badan yang terdengar di HP, sub, gemuruh
    q=tt(d);s=np.sin(2*np.pi*np.cumsum(f1+f0*np.exp(-q*9))/SR)*np.exp(-q/(d*.26));b=np.tanh(np.sin(2*np.pi*np.cumsum(56+190*np.exp(-q*18))/SR)*np.exp(-q/.38)*4);c=hp(N(d),1000)*np.exp(-q/.014)[:,None];m=bp(N(d),160,2600)*np.exp(-q/.07)[:,None]*2.2;n=lp(N(d),330,3)*np.exp(-q/(d*.24))[:,None]*4.5;return np.tanh(((1.2*s+b)[:,None]+c*.9+m+n)*k*.45)
def lonceng(f,d=2.,r=(1,2.01,2.76,5.4,8.9),q=(.9,.6,.4,.2,.1),a=(1,.5,.35,.2,.1)):t=tt(d);return sum(x*np.sin(2*np.pi*f*p*t+i)*np.exp(-t/(z*d/2)) for i,(p,z,x) in enumerate(zip(r,q,a)))*np.clip(t/.002,0,1)
def pecah(d,n,lo,hi,ak=1.8,dr=.02):   # banyak denting kecil menyebar: kaca, es
    m=M(d+.4)
    for i in range(n):t=d*(R.random()**ak);f=lo*(hi/lo)**R.random();e=dr+R.random()*.09;x=tt(e*5);m(np.sin(2*np.pi*f*x)*np.exp(-x/e)+.4*np.sin(2*np.pi*f*2.71*x)*np.exp(-x/e*2),t,(.25+.75*R.random())*(1-.7*t/d),R.uniform(-.8,.8))
    return m.y
def serpih(d,n,lo=90,hi=700,ak=1.6):   # batu berjatuhan
    m=M(d+.5)
    for i in range(n):t=d*(R.random()**ak);f=lo*(hi/lo)**R.random();x=tt(.22);m((np.sin(2*np.pi*f*x*(1-.3*x))*np.exp(-x/.035))[:,None]+bp(N(.22),f*1.5,min(f*9,9000))*np.exp(-x/.022)[:,None]*1.2,t,(.3+.7*R.random())*(1-.6*t/d),R.uniform(-.8,.8))
    return m.y
def raungan(d,f=70):t=tt(d);x=np.sign(np.sin(2*np.pi*np.cumsum(f*(1+.4*np.sin(np.pi*t/d)))/SR))*.5+gergaji(f,d)*.4;x*=1+.7*np.sin(2*np.pi*31*t);y=np.stack([x,np.roll(x,200)],1)+N(d)*.3;return np.tanh((bp(y,260,620)+bp(y,900,1500)*.7+lp(y,200))*2.4)*amp(d,(0,0),(.08,1),(d*.6,.9),(d,0))
api=lambda d:(lp(N(d),900)*1.6+bp(N(d),300,2400)*(1+.9*np.repeat(R.standard_normal(int(d*60)+2),SR//60)[:int(d*SR),None]))
S={}
def S_(f):S[f.__name__[1:]]=f;return f
# --- ledakan lima tingkat
def led(k):
    d=[1.4,2.1,3.2,4.8,8.0][k];m=M(d);m(bum(d,130+14*k,33-2*k,3+.3*k),0,1.1);m(serpih(d*.6,14+16*k),.05,.35+.05*k)
    if k>=1:m(rek('hantam',1.-.05*k),0,.6)
    if k>=2:m(bum(d-.3,170,27),.28,.75);m(rek('runtuh',.9),.1,.45);m(K.terompet([0,0,55,46,41.2][k],min(3.2,d-.2)),.01,.40+.06*k)
    if k>=3:m(rek('petir1',.8),.02,.7);m(bum(d-.8,190,25),.75,.85);m(K.koor([98,146.8,196,233] if k==3 else [98,130.8,196,261.6,311,392],min(4.2,d-.5),.06,1.6),.03,.42)
    if k==4:
        for q,g in((1.35,1.),(2.1,.8),(3.2,.7)):m(bum(4.,200,24),q,g)
        m(K.terompet(36.7,3.4),1.35,.62);m(rek('petir2',.65),1.3,.6);m(K.koor([130.8,196,261.6,311,392,523],4.8,.3,2.),2.9,.5);m(rek('runtuh',.7),2.2,.45)
    simpan('ledak%d'%(k+1),m,.20+.04*k,1.5+.16*k,.97,['112k','112k','128k','160k','160k'][k],rt=.4+.12*k)
for k in range(5):S['ledak%d'%(k+1)]=(lambda k=k:led(k))
@S_
def _guntur():m=M(4.6);m(rek('petir3',.85),0,1);m(bum(3.5,120,30),.03,.7);simpan('guntur',m,.3,1.7)
@S_
def _petirK():
    m=M(1.9);t=tt(.5);z=hp(N(.5),900)*(np.exp(-t/.05)+.5*np.exp(-np.abs(t-.12)/.02)+.35*np.exp(-np.abs(t-.22)/.02))[:,None];m(np.tanh(z*3),0,1);m(rek('petir1',1.35)[:int(1.8*SR)],0,.8);x=tt(.6);m(np.sign(np.sin(2*np.pi*97*x))*np.exp(-x/.12)*(R.random(len(x))>.35),0,.3);simpan('petirK',m,.2,1.8)
@S_
def _angin():m=M(4.5);d=4.5;[m(bp(N(d),f,f*1.5)*(1+.7*np.sin(2*np.pi*(.5+.23*i)*tt(d)+i))[:,None]*amp(d,(0,0),(.7,1),(3,.8),(d,0)),0,g,p) for i,(f,g,p) in enumerate(((180,.8,0),(420,.7,-.4),(900,.45,.4),(1900,.25,0)))];simpan('angin',m,.2,1.4)
@S_
def _pasir():m=M(3.6);d=3.6;[m(bp(N(d),f,f*2)*(1+.5*np.sin(2*np.pi*1.3*tt(d)+i))[:,None]*amp(d,(0,0),(.5,1),(2.2,1),(d,0)),0,g) for i,(f,g) in enumerate(((110,1.),(600,.6),(3800,.35)))];m(bum(3.,90,30),.3,.5);simpan('pasir',m,.2,1.6)
@S_
def _tsunami():
    m=M(5.5);d=5.4;m(lp(N(d),420,3)*amp(d,(0,0),(1.3,.9),(2.2,1),(d,0)),0,1);m(bp(N(d),500,3600)*amp(d,(0,0),(1.2,.35),(1.75,1),(3.2,.5),(d,0)),0,.8);m(bum(3.6,110,27),1.6,1.);m(hp(N(d),5000)*amp(d,(0,0),(1.5,.2),(1.9,1),(d,0)),0,.25);m(K.terompet(49,3.),.2,.25);simpan('tsunami',m,.28,1.6,bit='160k')
@S_
def _ombak():m=M(4.5);[m(bp(N(2.6),240,3200)*(np.sin(np.pi*np.linspace(0,1,int(2.6*SR)))**2)[:,None],t,g,p) for t,g,p in((0,1,-.3),(1.5,.8,.3))];simpan('ombak',m,.15,1.1,.7,masuk=.2)
@S_
def _air():m=M(1.8);m(swip(1.4,500,2600,.15,3),0,1);m(bum(1.5,120,36),0,.7);[m(np.sin(2*np.pi*np.cumsum(R.uniform(300,900)*(1+1.6*tt(.09)/.09))/SR)*np.exp(-tt(.09)/.03),R.random()*1.1,.25,R.uniform(-.7,.7)) for i in range(26)];simpan('air',m,.2,1.4)
@S_
def _es():
    m=M(2.4)
    for i in range(9):t=i*.085*(1-.02*i);m(swip(.16,1600,7800,.7),t,.45,(-1)**i*.5);m(pecah(.35,9,2200,8800),t+.10,.5,(-1)**i*.5);m(bum(.5,130,50),t+.10,.42)
    simpan('es',m,.28,1.5)
@S_
def _kristal():m=M(3.4);m(pecah(2.6,150,1500,10500,2.4,.03),0,1);m(hp(N(.4),3000)*np.exp(-tt(.4)/.05)[:,None],0,.9);m(bum(1.2,170,45),0,.7);[m(lonceng(f,2.6),.02+i*.03,.16) for i,f in enumerate((1318,1760,2093,2637))];simpan('kristal',m,.35,1.5,bit='160k')
@S_
def _api():m=M(2.8);m(api(2.7)*amp(2.7,(0,0),(.12,1),(1.3,.7),(2.7,0)),0,1);m(rek('kobar'),0,.6);m(bum(1.2,110,40),.05,.6);simpan('api',m,.12,1.6)
@S_
def _letus():
    m=M(6.5);m(bum(5,180,25),0,1.1);m(bum(4,160,26),.5,.9);m(api(6.2)*amp(6.2,(0,1),(3.,.9),(6.2,0)),.1,.9);m(lp(N(6.4),160,3)*amp(6.4,(0,1),(4,.8),(6.4,0)),0,1.);m(rek('runtuh',.8),.2,.6);m(serpih(5,90),.3,.5)
    for t in(1.4,2.3,3.1,4.2):m(bum(2.4,140,30),t,.6)
    simpan('letus',m,.28,1.9,bit='160k')
@S_
def _runtuh():m=M(5.);m(rek('runtuh',.9),0,1);m(serpih(4,90),0,.6);m(lp(N(4.8),140,3)*amp(4.8,(0,.3),(.8,1),(4.8,0)),0,.8);simpan('runtuh',m,.2,1.5)
@S_
def _batu():
    m=M(2.6)
    for i in range(16):t=i*.10+R.random()*.03;m(bum(.5,110+6*i,48),t,.6,R.uniform(-.6,.6));m(serpih(.3,6,140,900),t,.45,R.uniform(-.7,.7))
    simpan('batu',m,.22,1.6)
@S_
def _pohon():
    m=M(4.);d=3.4;t=tt(d);x=np.sign(np.sin(2*np.pi*np.cumsum(38+26*np.sin(2*np.pi*.7*t)+R.standard_normal(len(t)).cumsum()*.02)/SR))*(R.random(len(t))>.5);m(bp(np.stack([x,np.roll(x,150)],1),240,1500)*amp(d,(0,0),(.3,1),(2,.6),(d,0)),0,.5);m(swip(3.2,200,5200,.75),0,.6)
    for i in range(22):m(lonceng(440*2**([0,2,4,7,9][i%5]/12+i//5*.5),1.4),.5+i*.10,.20,(-1)**i*.5)
    m(K.koor((261.6,329.6,392,523),2.6,.8,1.),1.0,.45);m(bum(1.5,90,36),.0,.5);simpan('pohon',m,.35,1.2,bit='160k')
@S_
def _racun():m=M(2.4);[m(np.sin(2*np.pi*np.cumsum(R.uniform(90,260)*(1+2.2*tt(.16)/.16))/SR)*np.sin(np.pi*tt(.16)/.16),R.random()*2,.5,R.uniform(-.6,.6)) for i in range(34)];m(bp(N(2.3),1800,5200)*amp(2.3,(0,0),(.3,1),(2.3,0)),0,.35);m(lp(N(2.3),240)*amp(2.3,(0,0),(.4,1),(2.3,0)),0,.5);simpan('racun',m,.25,1.3)
@S_
def _asap():m=M(1.1);m(bum(1.,120,45),0,.9);m(swip(1.,2600,300,.08,3),0,.9);simpan('asap',m,.15,1.4)
@S_
def _sayap():m=M(1.5);[m(swip(.34,700,3400,.6,3),i*.045,.5,(-1)**i*.6) for i in range(6)];m(bum(1.1,90,38),.28,.8);[m(lonceng(f,1.),.25+i*.03,.16) for i,f in enumerate((880,1108,1318,1760))];simpan('sayap',m,.28,1.4)
@S_
def _kepak():m=M(1.9);m(swip(.7,110,700,.55,4),0,1);m(swip(.8,1600,260,.15,3),.33,.55);m(bum(1.5,95,30),.34,1.);simpan('kepak',m,.2,1.6)
@S_
def _tebas():m=M(1.7);m(rek('tebas5',.9),0,1);m(rek('tebas2',.7),.02,.7);m(swip(.5,5200,600,.25),0,.6);m(rek('logam1',.8),.05,.35);m(bum(1.,140,40),.06,.6);simpan('tebas',m,.25,1.5)
@S_
def _pedang():m=M(1.8);m(rek('logam2',.85),0,1);m(rek('logam3',.6),0,.5);[m(lonceng(f,1.6,(1,2.32,3.9,6.1,9)),0,.25) for f in(1240,1871)];simpan('pedang',m,.25,1.3)
@S_
def _hujanpedang():
    m=M(2.4)
    for i in range(26):t=R.random()*1.7;m(rek('logam%d'%(1+i%3),R.uniform(.7,1.3)),t,.5*R.random()+.2,R.uniform(-.8,.8));m(swip(.14,6000,1500,.6),max(0,t-.12),.25,R.uniform(-.8,.8))
    m(bum(2.,120,34),.3,.6);simpan('hujanpedang',m,.28,1.5)
@S_
def _dentang():m=M(3.);m(rek('dentang',.75),0,.9);m(lonceng(174,2.9,(1,1.51,2.32,3.9,6.1)),0,.9);m(bum(1.2,140,45),0,.7);simpan('dentang',m,.25,1.4)
@S_
def _tinju():m=M(.8);m(rek('hantam',1.5)[:int(.7*SR)],0,.7);t=tt(.3);m(np.tanh(np.sin(2*np.pi*np.cumsum(58+230*np.exp(-t*38))/SR)*np.exp(-t/.07)*3),0,1);m(bp(N(.08),900,4200)*np.exp(-tt(.08)/.012)[:,None],0,.7);simpan('tinju',m,.08,1.7)
@S_
def _genderang():m=M(3.2);[m(rek('genderang%d'%(1+i%2),.85),t,g) for i,(t,g) in enumerate(((0,1),(.38,.6),(.57,.7),(.76,1),(1.14,.7),(1.33,.8),(1.52,1)))];m(K.terompet(55,1.5),1.52,.5);simpan('genderang',m,.3,1.6)
@S_
def _terompet():m=M(3.8);m(K.terompet(49,3.4),0,1);m(K.terompet(73.4,3.2),.01,.5);m(bum(3.,150,28),0,.9);m(K.koor((196,293.7,392),3.,.2,1.2),.05,.35);simpan('terompet',m,.35,1.6,bit='160k')
@S_
def _suci():m=M(5.5);[m(K.koor(c,3.2,.35,1.4),t,.7) for c,t in(((261.6,329.6,392,523.3),0),((293.7,392,493.9,587.3),1.35),((329.6,392,523.3,659.3),2.5))];[m(lonceng(523*2**([0,4,7,12,16][i%5]/12),1.8),.2+i*.17,.15,(-1)**i*.5) for i in range(22)];m(lebar(65.4,5.2)*amp(5.2,(0,0),(.4,1),(4,.8),(5.2,0)),0,.35);simpan('suci',m,.45,1.2,bit='160k',rt=.8)
@S_
def _koorGelap():m=M(5.);m(K.koor((110,130.8,155.6,207.7),4.8,.6,1.4),0,.9);m(K.koor((55,82.4),4.8,.3,1.2),0,.6);m(raungan(4.,44),.3,.35);m(lp(N(4.8),120,3)*amp(4.8,(0,0),(1,1),(4.8,0)),0,.5);simpan('koorGelap',m,.4,1.4,bit='160k',rt=.8)
@S_
def _semesta():m=M(4.5);d=4.4;[m(np.stack([np.sin(2*np.pi*f*tt(d)*(1+.0008*i)+np.sin(2*np.pi*.4*tt(d)+i)),np.sin(2*np.pi*f*1.003*tt(d)+i)],1)*amp(d,(0,0),(1.2,1),(3,.8),(d,0)),0,.4) for i,f in enumerate((55,82.4,110,164.8,246.9,369.9))];m(swip(4.,6000,200,.5),0,.3);[m(lonceng(1400*R.uniform(.6,2),1.5),R.random()*3,.10,R.uniform(-.8,.8)) for i in range(18)];simpan('semesta',m,.5,1.2,rt=.9)
@S_
def _hening():m=M(2.2);m(np.sin(2*np.pi*np.cumsum(30+70*np.exp(-tt(2.1)*3))/SR)*np.exp(-tt(2.1)/.7),0,1);m(np.sin(2*np.pi*5200*tt(1.8))*np.exp(-tt(1.8)/.5),.02,.10);m(swip(1.2,4000,120,.02),0,.35);simpan('hening',m,.35,1.1,.85)
@S_
def _bisu():m=M(2.6);[m(bp(N(.5),1500+R.random()*2500,6500)*(np.sin(np.pi*tt(.5)/.5)*(1+np.sin(2*np.pi*(7+i)*tt(.5))))[:,None],i*.22,.5,(-1)**i*.8) for i in range(9)];m(lebar(51.9,2.5)*amp(2.5,(0,0),(.8,1),(2.5,0)),0,.6);simpan('bisu',m,.45,1.1,.8)
@S_
def _hisap():
    m=M(2.1);d=2.;u=np.linspace(0,1,int(d*SR))[:,None];m(swip(d,140,7000,.96,3),0,1);y=lebar(41.2,d)+lebar(61.7,d);m((lp(y,260)*(1-u)+lp(y,3600)*u)*u**1.6,0,.8);m(np.sin(2*np.pi*np.cumsum(60+900*u[:,0]**3)/SR)[:,None]*u**2,0,.25);simpan('hisap',m,.1,1.5,keluar=.02)
@S_
def _naik():
    m=M(3.1);d=3.;u=np.linspace(0,1,int(d*SR))[:,None]
    for f in(55,82.4,110,164.8,220):y=lebar(f,d);m((lp(y,280)*(1-u)+lp(y,4200)*u)*u**1.7,0,.45)
    t=0
    while t<d-.05:m(K.genderang(1.,68+62*t/d),t,.22+.65*t/d);t+=.26*(1-t/d)+.045
    m(swip(d,180,9500,.97,2),0,.7);simpan('naik',m,.1,1.5,keluar=.02)
@S_
def _bangun():m=M(3.6);d=3.5;u=np.linspace(0,1,int(d*SR))[:,None];m(lp(N(d),150,3)*u,0,1);[m(raungan(1.6,38+6*i)*.8,i*.8,.4) for i in range(3)];[m(np.sin(2*np.pi*np.cumsum(R.uniform(70,200)*(1+2*tt(.2)/.2))/SR)*np.sin(np.pi*tt(.2)/.2),3.2*R.random()**.6,.3,R.uniform(-.6,.6)) for i in range(60)];m(K.terompet(36.7,3.)*u[:int(3.*SR)],.4,.5);simpan('bangun',m,.25,1.6,keluar=.06)
@S_
def _jamhenti():
    m=M(4.4)
    for i in range(7):t=i*.05*1.35**i*.9;t=min(t,2.4);f=1900*(.86**i);x=tt(.12);m(np.sin(2*np.pi*f*x)*np.exp(-x/.02)+.5*np.sin(2*np.pi*f*2.3*x)*np.exp(-x/.01),t,.8-.08*i)
    x=tt(2.2);m(np.sin(2*np.pi*np.cumsum(30+500*np.exp(-x*2.6))/SR)*np.exp(-x/.9),0,.9);m(swip(1.6,7000,90,.05,3),0,.7);m(bum(2.4,160,26),0,.8);m(lonceng(98,4.,(1,2,2.4,3,4.5)),.1,.55);simpan('jamhenti',m,.45,1.4,bit='160k',rt=.9)
@S_
def _jambuka():
    m=M(4.4);m(lonceng(110,4.3,(1,2,2.4,3,4.2)),0,1);m(lonceng(165,3.6,(1,2,2.4,3,4.2)),.5,.7);[m(rek('logam%d'%(1+i%3),.5+.03*i),.15+i*.14,.35,(-1)**i*.5) for i in range(13)];m(K.koor((220,277.2,329.6,440),3.6,.5,1.4),.3,.6);m(bum(2.6,140,28),0,.9);[m(nad,.2+i*.14,.3) for i in range(16) for nad in[(lambda x:np.sin(2*np.pi*1900*x)*np.exp(-x/.012))(tt(.07))]];simpan('jambuka',m,.4,1.4,bit='160k',rt=.8)
@S_
def _jamputar():m=M(1.9);[m((lambda x:np.sin(2*np.pi*(1500+50*i)*x)*np.exp(-x/.010)+.6*np.sin(2*np.pi*420*x)*np.exp(-x/.02))(tt(.08)),.9*(i/22)**.7,.5,(-1)**i*.5) for i in range(22)];m(swip(.9,260,5200,.9,3),0,.7);m(bum(1.1,160,36),.82,.9);m(lonceng(220,1.1),.82,.5);simpan('jamputar',m,.25,1.5)
@S_
def _lonceng():m=M(6.5);m(rek('lonceng',.75),0,.8);m(lonceng(73.4,6.4,(.5,1,1.19,1.5,2,),(1,1,.8,.6,.5),(.6,1,.6,.5,.5)),0,1);m(bum(3,130,28),0,.7);simpan('lonceng',m,.4,1.3,bit='160k',rt=.9)
@S_
def _meteor():m=M(2.6);x=tt(2.3);m(np.sin(2*np.pi*np.cumsum(1500*np.exp(-x*.75)+40*np.sin(2*np.pi*9*x))/SR)*np.clip(x/.3,0,1)*np.exp(-x/2),0,.35);m(swip(2.4,5200,260,.7,3),0,1);m(api(2.4)*amp(2.4,(0,0),(1.6,1),(2.4,0)),0,.6);simpan('meteor',m,.2,1.5)
@S_
def _auman():m=M(4.6);m(rek('auman1',.72),0,1);m(rek('auman3',.55),.03,.7);m(raungan(3.2,48),0,.35);m(bum(2.6,90,30),.05,.6);simpan('auman',m,.35,1.8,bit='160k')
@S_
def _geram():m=M(2.6);m(rek('geram1',.8),0,1);m(raungan(1.8,40),0,.3);simpan('geram',m,.2,1.5)
@S_
def _paus():
    m=M(5.);x=tt(2.6)
    for t0,a,b,g in((0,95,240,1),(2.1,260,110,.8)):p=a+(b-a)*(.5-.5*np.cos(np.pi*x/2.6))+6*np.sin(2*np.pi*5*x);y=sum(np.sin(2*np.pi*np.cumsum(p*k)/SR)/k**1.3 for k in range(1,7))*np.sin(np.pi*x/2.6)**.7;m(y,t0,g)
    m(lp(N(4.9),200,3)*amp(4.9,(0,0),(1,1),(4.9,0)),0,.35);simpan('paus',m,.6,1.3,bit='160k',rt=1.)
@S_
def _kepal():m=M(3.);m(bum(2.6,190,28),0,1);m(pecah(1.6,60,500,3800,1.5),.05,.5);m(serpih(1.8,40),.05,.6);m(swip(.9,6000,80,.04,3),0,.7);simpan('kepal',m,.3,1.6)
@S_
def _kilau():m=M(1.8);[m(lonceng(1046*2**([0,4,7,11,14,16,19,24][i]/12),1.3),i*.045,.45,(-1)**i*.4) for i in range(8)];m(swip(.8,3000,12000,.5),0,.25);simpan('kilau',m,.35,1.1,.85)
@S_
def _loncat():m=M(.8);x=tt(.4);m(np.sin(2*np.pi*np.cumsum(160+620*(x/.4)**1.6)/SR)*np.exp(-x/.18),0,.5);m(swip(.5,400,3600,.3),0,.8);m(bum(.6,110,55),0,.7);simpan('loncat',m,.12,1.4)
@S_
def _pop():m=M(.6);x=tt(.1);m(np.sin(2*np.pi*np.cumsum(260+900*(x/.1))/SR)*np.exp(-x/.03),0,1);m(pecah(.3,14,1800,6000),.02,.4);simpan('pop',m,.15,1.2)
@S_
def _magnet():m=M(1.9);x=tt(1.7);m((np.sign(np.sin(2*np.pi*np.cumsum(60+70*x)/SR))*.5+np.sin(2*np.pi*np.cumsum(120+140*x)/SR))*(1+.8*np.sin(2*np.pi*14*x))*np.clip(x/.2,0,1),0,.6);[m(rek('logam%d'%(1+i%3),1.2),.3+i*.15,.35,(-1)**i*.5) for i in range(8)];simpan('magnet',m,.15,1.4)
@S_
def _teriak():
    m=M(1.6);x=tt(1.3);p=210*(1+.10*np.sin(np.pi*x/1.3)+.012*np.sin(2*np.pi*6*x));y=sum(np.sin(2*np.pi*np.cumsum(p*k)/SR)/k for k in range(1,28));y=bp(np.stack([y,y],1),640,980)*1.2+bp(np.stack([y,y],1),1100,1500)+bp(np.stack([y,y],1),2500,3300)*.5;m(np.tanh(y*3)*amp(1.3,(0,0),(.05,1),(1.,.9),(1.3,0)),0,1);m(bum(1.2,120,40),0,.5);simpan('teriak',m,.45,1.6)
@S_
def _wus():simpan('wus',M(.5)(swip(.48,350,4600,.55,2.2),0,1),0,1.2,.85)
@S_
def _wus2():m=M(1.);m(swip(.9,3400,160,.35,2.6),0,1);m(np.sin(2*np.pi*np.cumsum(150*np.exp(-tt(.9)*2))/SR)*np.sin(np.pi*tt(.9)/.9),0,.5);simpan('wus2',m,.08,1.3,.9)
# --- permainan
@S_
def _tik():m=M(.10);x=tt(.09);m(np.sin(2*np.pi*1150*x)*np.exp(-x/.012)+.6*np.sin(2*np.pi*310*x)*np.exp(-x/.02),0,.8);m(hp(N(.03),3000)*np.exp(-tt(.03)/.004)[:,None],0,.6);simpan('tik',m,0,1.3,.85)
@S_
def _jantung():m=M(.62);[m(np.tanh(np.sin(2*np.pi*np.cumsum(48+80*np.exp(-tt(.3)*28))/SR)*np.exp(-tt(.3)/.085)*2.4),t,g) for t,g in((0,1),(.22,.75))];simpan('jantung',m,.12,1.6)
CH=[(261.6,329.6,392),(293.7,370,440,554),(233,293.7,349.2,466),(261.6,329.6,392,523.3,659),(196,261.6,329.6,392,523.3,784)]
def bam(k):   # BAM kekuatan bangun: lima tingkat
    d=[2.4,3.,4.2,5.6,8.][k];m=M(d);m(bum(d,150+14*k,31-k,3+.3*k),0,1.1);m(swip(.5,7000,260,.05),0,.5);m(rek('hantam',1-.06*k),0,.45)
    for j,f in enumerate(CH[k]):e=min(d-.05,1.4+.6*k);m(lebar(f/(1 if k<2 else 2),e)*lengkung(e,.01,.3+.15*k,.4+.16*k)[:,None],.02,.20+.02*k);m(lonceng(f*2,1.8),.05+j*.05,.22)
    if k>=1:m(K.terompet([0,65.4,58.3,49,41.2][k],min(d-.1,3.2)),.02,.5+.06*k)
    if k>=2:m(bum(d-.6,180,26),.5,.8);m(rek('petir1',.85),.03,.55);m(K.koor([f/2 for f in CH[k]],min(d-.1,2.6+.7*(k-2)),.06,1.),.04,.55)
    if k>=3:m(bum(d-1.2,200,25),1.05,.95);m(rek('petir3',.7),1.0,.6);[m(lonceng(f*4,1.6),1.1+j*.08,.16) for j,f in enumerate(CH[k])]
    if k==4:
        for q in(1.8,2.6,3.5):m(bum(4,210,23),q,1.);m(K.terompet(49 if q<3 else 65.4,2.6),q,.6)
        m(K.koor((196,261.6,329.6,392,523,659),4.3,.3,1.6),3.5,.8)
    simpan('bam%d'%k,m,.24+.04*k,1.5+.14*k,.97,'160k',rt=.45+.12*k)
for k in range(5):S['bam%d'%k]=(lambda k=k:bam(k))
@S_
def _ultimate():m=M(3.4);m(bum(3.2,210,27,4),.12,1);m(swip(.5,200,8000,.9,3),0,.6);m(K.terompet(46.2,2.8),.12,.75);m(rek('petir2',.9),.12,.5);m(K.koor((185,277,370),2.4,.1,1.),.14,.4);simpan('ultimate',m,.28,1.8,bit='160k')
@S_
def _bamA():
    d=3.6;m=M(d);m(bum(d,172,30,3.5),0,1.1);m(swip(.5,7000,260,.05),0,.5);m(rek('hantam',.9),0,.5);m(raungan(1.6,62),.10,.45);m(rek('auman1',1.05)[:int(2.4*SR)],.12,.5)
    for j,f in enumerate((220,277.2,329.6,440)):m(lebar(f,2.6)*lengkung(2.6,.01,.4,.5)[:,None],.02,.22);m(lonceng(f*2,1.8),.05+j*.05,.2)
    m(K.terompet(55,2.8),.02,.6);m(bum(2.6,190,28),.42,.7);simpan('bamA',m,.3,1.75,.97,'160k',rt=.62)
@S_
def _laserisi():m=M(1.25);d=1.2;u=np.linspace(0,1,int(d*SR));m(np.sin(2*np.pi*np.cumsum(90+1500*u**2.4)/SR)*u**1.4*(1+.5*np.sin(2*np.pi*(12+40*u)*u)),0,.5);m(swip(d,300,9000,.97,3),0,.8);m(lebar(55,d)*(u**1.5)[:,None],0,.6);simpan('laserisi',m,.12,1.5,keluar=.02)
@S_
def _laser():
    d=2.3;m=M(d+.3);t=tt(d);e=amp(d,(0,1),(1.7,.9),(d,0));x=sum(np.sign(np.sin(2*np.pi*f*t+3*np.sin(2*np.pi*17*t+i))) for i,f in enumerate((73,110,146.5,220.7)));m(lp(np.stack([x,np.roll(x,90)],1),2600)*e,0,.55);m(bp(N(d),900,7000)*e,0,.55);m(lp(N(d),170,3)*e,0,1);m(bum(1.8,210,30),0,1);m(hp(N(.3),2500)*np.exp(-tt(.3)/.05)[:,None],0,.7);simpan('laser',m,.25,1.8,bit='160k')
@S_
def _gong():m=M(4.2);m(lonceng(82,4.1,(1,1.48,1.92,2.55,3.4),(1,.9,.8,.6,.4),(1,.7,.6,.5,.35)),0,1);m(hp(lp(N(3.),5200),700)*(np.clip(tt(3.)/.25,0,1)*np.exp(-tt(3.)/.9))[:,None],0,.35);m(bum(2.,130,32),0,.8);simpan('gong',m,.4,1.5,bit='160k',rt=.8)
@S_
def _kerumun():
    d=2.8;m=M(d+.2);t=tt(d)
    for i in range(12):p=R.uniform(170,310);m(np.sign(np.sin(2*np.pi*np.cumsum(p*(1+.06*np.sin(2*np.pi*R.uniform(2,7)*t+i)))/SR))*(1+.5*np.sin(2*np.pi*R.uniform(1,4)*t))*np.sin(np.pi*t/d)**.5,0,.16,R.uniform(-.9,.9))
    m.y=bp(m.y,260,3800);m(bum(1.2,110,40),1.3,.6);simpan('kerumun',m,.15,1.5)
@S_
def _gerinda():
    d=2.2;m=M(d+.2);t=tt(d);e=amp(d,(0,0),(.35,1),(1.7,1),(d,0));p=70+150*np.clip(t/.6,0,1);x=np.sign(np.sin(2*np.pi*np.cumsum(p)/SR));m(bp(np.stack([x,np.roll(x,60)],1),200,3000)*e,0,.6);m(bp(N(d),2600,9000)*e*(1+.6*np.sin(2*np.pi*31*t))[:,None],0,.5)
    for i in range(6):m(rek('logam%d'%(1+i%3),1.2),.5+i*.22,.35,(-1)**i*.6)
    simpan('gerinda',m,.15,1.7)
@S_
def _rantai():
    m=M(2.)
    for i in range(24):m(rek('logam%d'%(1+i%3),R.uniform(.9,1.7)),i*.045+R.random()*.03,.3+.4*R.random(),R.uniform(-.8,.8))
    m(bum(1.3,150,40),.72,.9);m(rek('dentang',.9),.72,.6);simpan('rantai',m,.25,1.6)
@S_
def _bosdatang():
    m=M(6.4)
    for t in(0,1.25,2.5):m(bum(2.2,130,28),t,.95);m(rek('runtuh',.8)[:int(1.3*SR)],t,.4)
    for i in range(3):m(K.terompet(41.2,1.5),.2+i*1.25,.7);m(K.terompet(61.7,1.4),.21+i*1.25,.4)
    m(rek('auman1',.6),3.5,1);m(raungan(2.6,40),3.5,.5);m(K.koor((82.4,123.5,164.8,196),5.6,1.,1.6),.3,.45);simpan('bosdatang',m,.32,1.9,bit='160k',rt=.7)
@S_
def _naiklevel():
    m=M(2.4)
    for i,f in enumerate((392,523.3,659.3,784,1046.5)):m(lonceng(f,1.6),i*.085,.5,(-1)**i*.35);m(lebar(f/2,.5)*lengkung(.5,.01,.1,.25)[:,None],i*.085,.25)
    m(K.koor((523.3,659.3,784),1.7,.05,.9),.42,.4);m(bum(1.3,150,45),.42,.6);simpan('naiklevel',m,.3,1.2,.9)
if __name__=='__main__':
    from multiprocessing import Pool
    P=sys.argv[1] if len(sys.argv)>1 else '.'
    L=[n for n in S if re.search(P,n)]
    def j(n):
        try:S[n]();return n
        except Exception as e:return 'GAGAL '+n+' '+repr(e)
    with Pool(2) as p:print(' '.join(p.imap_unordered(j,L)))
