# satu campuran suara penuh untuk tiap jurus, pas dengan garis waktu jurus.js (AD=1.65). Bahan: rekaman asli + sintesis sub/riser.
import sys,subprocess,numpy as np
import sfx_raid as z
from sfx_raid import s,SR,lib,nada,ruang,rapat,sub,D
r=np.random.default_rng(11);AD=1.65;N=int(13.4*SR);tt=lambda n:np.arange(n)/SR
C={}
def L(p):
    if p not in C:C[p]=rapat(lib(p)) if '/' in p else rapat(D[p]);C[p]=C[p]/np.abs(C[p]).max()
    return C[p]
def pot(y,d,a=0,f1=.02,f2=.3):y=y[int(a*SR):int((a+d)*SR)].copy();n1,n2=min(len(y)//2,int(f1*SR)),min(len(y)//2,int(f2*SR));y[:n1]*=np.linspace(0,1,n1)[:,None];y[len(y)-n2:]*=np.linspace(1,0,n2)[:,None]**1.5;return y
def ulang(y,d):k=int(d*SR);return np.concatenate([y]*(k//len(y)+1))[:k]
def laju(y,f,d):                      # kecepatan putar berubah (doppler)
    n=int(d*SR);v=np.array([f(q) for q in np.linspace(0,1,200)]);v=np.interp(np.arange(n)/n,np.linspace(0,1,200),v);x=np.cumsum(v)%(len(y)-2);i=x.astype(int);w=(x-i)[:,None];return y[i]*(1-w)+y[i+1]*w
def amp(y,pts):e=np.interp(tt(len(y)),[p[0] for p in pts],[p[1] for p in pts]);return y*e[:,None]
def sapu(d,f0,f1,q=1.0):              # desis yang pusat frekuensinya bergerak (blok 20 ms)
    n=int(d*SR);x=r.standard_normal((n,2));o=np.zeros((n,2));y1=np.zeros(2);y2=np.zeros(2);f=f0*(f1/f0)**(np.arange(n)/n)
    from scipy.signal import lfilter
    B=1024;zi=np.zeros((2,2))
    for i in range(0,n,B):
        w=2*np.pi*f[i]/SR;a=np.sin(w)/(2*q);b=np.array([a,0,-a])/(1+a);aa=np.array([1,-2*np.cos(w)/(1+a),(1-a)/(1+a)])
        for c in(0,1):o[i:i+B,c],zi[:,c]=lfilter(b,aa,x[i:i+B,c],zi=zi[:,c])
    return o/np.abs(o).max()
def geser(y,p0,p1):p=np.linspace(p0,p1,len(y));return y*np.stack([np.cos((p+1)*np.pi/4),np.sin((p+1)*np.pi/4)],1)*1.3
def jenuh(y,k=2.):return np.tanh(y*k)/np.tanh(k)
def nadaS(f0,f1,d,h=(1,.5,.3)):t=tt(int(d*SR));f=f0*(f1/f0)**(t/d);p=2*np.pi*np.cumsum(f)/SR;x=sum(a*np.sin(p*(i+1)+.3*i) for i,a in enumerate(h));return np.stack([x,np.roll(x,180)],1)/sum(h)
class M:
    def __init__(q):q.y=np.zeros((N,2));q.b=np.zeros((N,2))
    def __call__(q,y,t,g,gm=.25,mx=None):
        if len(y)==0:return
        y=y/ (np.abs(y).max()+1e-9)*g;i=int(t*SR)
        if i<0:y=y[-i:];i=0
        y=y[:max(0,N-i)];q.y[i:i+len(y)]+=y;q.b[i:i+len(y)]+=y*gm
def naik(m,w=1.):                     # pengumpulan tenaga: bara, hembusan, nada naik, lalu tersedot
    m(amp(sapu(AD,180,3800,.9),[(0,.02),(1.2,.5),(AD-.09,1),(AD-.05,0),(AD,0)]),0,.34*w,.4)
    m(amp(ulang(L('api_besar/kobaran_api.ogg'),AD),[(0,.2),(1.3,1),(AD-.09,1),(AD-.04,0)]),0,.42,.2)
    m(L('api_besar/api_whoosh.ogg')[::-1][-int(AD*SR):],-.06,.40,.3)
    m(amp(nadaS(36,82,AD,(1,.6,.35,.2)),[(0,.1),(1.4,1),(AD-.09,1),(AD-.05,0)]),0,.42,.1)
    m(z.tumpuk((nada(L('lonceng/lonceng_pukul.ogg'),.5)[:3*SR],0,1)),.02,.22,.7)
    for t in(.02,.55,1.02,1.32):m(sub(120,46,.5,.13),t,.55*(.5+.5*t/1.3),.4)
def judul(m):m(jenuh(z.tumpuk((sub(150,34,1.1,.34),0,1),(pot(L('ledakan/ledakan_2.ogg'),1.6),0,.6)),1.6),AD,.62,.5);m(nada(pot(L('cl'),1.2),.55),AD,.16,.8)
def dentum(m,e,w=1.,puing=1.):
    t=AD+e
    m(L('api_besar/api_whoosh.ogg')[::-1][-int(.6*SR):],t-.60,.34*w,.2)
    m(pot(L('petir/petir_dekat.ogg'),2.4),t-.01,.62*w,.35);m(jenuh(pot(L('ledakan/ledakan_1.ogg'),3.4,0,.002,1.6),2.4),t,.85*w,.5);m(jenuh(nada(pot(L('ledakan/ledakan_2.ogg'),3),.62),2.),t+.03,.7*w,.5)
    m(jenuh(sub(105,25,2.8,.85),2.2),t,.95*w,.05);m(sub(210,48,.5,.09),t,.7*w,.2)
    m(nada(pot(L('petir/petir_gemuruh.ogg'),4.5,0,.05,2.),.72),t+.12,.40*w,.5)
    if puing:m(nada(pot(L('puing_runtuh/puing_jatuh.ogg'),3),.72),t+.22,.42*puing,.35);m(nada(L('puing_runtuh/batu_jatuh.ogg'),.6),t+.7,.36*puing,.4);m(nada(L('puing_runtuh/runtuh_tunda.ogg'),.8),t+1.0,.24*puing,.4)
LED=[1,0,0,1,0,1,1,0,0,1,1,1]
def hancur(m,e,k=0):                      # semuanya runtuh: kaca layar, gerbang, lantai, bulan, ledakan susulan, lalu waktu diputar balik
    t=AD+e;k1,k2=L('kaca_pecah/kaca_pecah_1.ogg'),L('kaca_pecah/kaca_pecah_2.ogg')
    m(nada(k1,.72),t+.02,.62,.5);m(geser(nada(k2,1.05),-.8,-.4),t+.07,.34,.5);m(geser(nada(k2,.55),.8,.3),t+.12,.36,.6)
    pj=L('puing_runtuh/puing_jatuh.ogg')
    for i,(d,n,g,p) in enumerate(((.30,.62,.62,-.6),(.62,.5,.60,.6),(1.0,.8,.42,-.2),(1.5,.42,.55,.3),(2.2,.66,.34,-.5))):a=nada(pot(pj,2.8),n);m(geser(a,p,-p*.4),t+d,g,.35)
    for d,n,g,p in((.94,.8,.62,-.7),(1.30,.7,.66,.7),(1.67,.45,.80,0))[:3*LED[k]]:   # tiga ledakan susulan
        m(jenuh(geser(nada(pot(L('ledakan/ledakan_1.ogg'),2.6),n),p,p),2.2),t+d,g,.5);m(jenuh(sub(120*n,26,1.6,.5),2),t+d,g*.95,.1);m(nada(pot(L('petir/petir_gemuruh.ogg'),2.4),n),t+d+.05,g*.5,.5)
    m(nada(k2,.3),t+.85,.42,.9);m(jenuh(sub(70,22,3.4,1.3),2),t+.85,.7,.3)          # bulan pecah
    m(amp(jenuh(ulang(L('puing_runtuh/batu_jatuh.ogg'),3.4),1.6),[(0,.9),(1.5,.7),(3.4,0)]),t+.4,.34,.3)
    m(amp(ulang(L('api_besar/kobaran_api.ogg'),3.4),[(0,0),(.6,1),(3,.8),(3.4,0)]),t+.6,.36,.2);m(amp(jenuh(nadaS(38,30,3.2,(1,.6,.4)),2.2),[(0,0),(.3,1),(2.8,.7),(3.2,0)]),t+.4,.42,.1)
    # potong ke luar angkasa: arena teredam, sunyi sekejap, lalu planet dihantam
    q=int((t+2.74)*SR);w=np.ones(N);w[q:]=.0;w[q:q+int(.10*SR)]=np.linspace(1,0,int(.10*SR));m.y*=w[:,None];m.b*=w[:,None]
    P=t+2.80;I=P+.35
    m(amp(jenuh(nadaS(31,29,2.3,(1,.6,.4,.2)),2),[(0,0),(.3,.8),(2.1,1),(2.3,0)]),P,.42,.2);m(amp(sapu(.36,5200,200,1.2),[(0,.05),(.33,1),(.36,0)]),P,.45,.4)
    m(jenuh(sub(92,19,2.6,1.1),2.6),I,1.15,.2);m(jenuh(nada(pot(L('ledakan/ledakan_1.ogg'),3.2,0,.002,1.8),.42),2.6),I,.95,.7);m(nada(pot(L('petir/petir_gemuruh.ogg'),3.,0,.03,1.6),.5),I+.03,.55,.7)
    m(amp(nadaS(110,104,2.0,(1,.7,.5,.4,.3)),[(0,0),(.05,1),(2.0,0)]),I,.10,1.2)
    planet(m,k,I)
    b=t+4.95                                                                      # diputar balik
    for y,g in((nada(pot(pj,1.5),.9)[::-1],.62),(nada(pot(L('ledakan/ledakan_1.ogg'),1.3),.9)[::-1],.60),(amp(sapu(1.15,300,5200,1.3),[(0,.05),(1.1,1),(1.15,0)]),.36)):m(y[-int(1.15*SR):],b+1.15-min(len(y),int(1.15*SR))/SR,g,.25)
    m(jenuh(sub(130,42,.7,.18),1.8),b+1.15,.75,.5);m(nada(pot(L('lonceng/lonceng_pukul.ogg'),1.8),.75),b+1.15,.22,.9)
IMP=[1.25,.36,.40,1.52,2.47,.98,1.60,1.74,2.22,2.57,1.72,.82]
def planet(m,k,I):
    pj=L('puing_runtuh/puing_jatuh.ogg');k1,k2=L('kaca_pecah/kaca_pecah_1.ogg'),L('kaca_pecah/kaca_pecah_2.ogg');ap=L('api_besar/kobaran_api.ogg');rp=L('ranting_patah/ranting_patah.ogg');lc=L('lonceng/lonceng_pukul.ogg')
    api_=lambda t,g:m(amp(ulang(ap,1.9),[(0,0),(.2,1),(1.6,.9),(1.9,0)]),t,g,.3)
    pecah=lambda t,g,n=.45:m(jenuh(nada(pot(pj,2.4,0,.01,1.2),n),1.8),t,g,.5)
    if k==0:api_(I,.6);pecah(I+.65,.8)
    if k==1:m(nada(L('s13'),.3),I-.1,.8,.8);m(nada(L('cl'),.3),I,.5,1.1);pecah(I+.1,.6,.38)
    if k==2:[m(nada(pot(rp,.6),r.uniform(.2,.4)),I+i*.09,.6,.5) for i in range(18)];pecah(I,.5,.36)
    if k==3:aum(m,I-AD,.75,.4,1);api_(I,.75);[m(geser(nada(pot(L('api_besar/api_whoosh.ogg'),.8),.8),-1+i*.25,1-i*.25),I+i*.055,.35,.3) for i in range(9)]
    if k==4:y=nada(pot(pj,2.),.5)[::-1][-int(1.9*SR):];m(y,I,.7,.4);m(amp(sapu(1.9,200,7000,2.),[(0,0),(1.85,1),(1.9,0)]),I,.35,.3);m(amp(jenuh(nadaS(60,22,1.9,(1,.7,.5)),2),[(0,.2),(1.8,1),(1.9,0)]),I,.8,.2)
    if k==5:m(nada(lc,.3)[:2*SR],I,.7,1.1);m(nada(L('an')[:int(1.2*SR)],.25),I,.7,1.);pecah(I+.35,.7)
    if k==6:[halilintar(m,I-AD+d,g,i) for i,(d,g) in enumerate(((0,.8),(.45,.55),(.9,.6),(1.2,.7)))];pecah(I+1.2,.8);aum(m,I-AD+.2,.5,.3,3)
    if k==7:
        for i in range(40):p=r.uniform(-1,1);m(geser(nada(L(['s1','s5','s8','s9'][i%4]),r.uniform(.8,1.5)),p,p*.2),I-.3+i*.03,.24,.4)
        pecah(I+1.15,.85);m(nada(L('cl'),.4),I+1.15,.5,1.)
    if k==8:
        for i in range(16):m(nada(pot([k1,k2][i%2],.5,r.uniform(0,.3)),r.uniform(.3,.6)),I+i*.06,.34,.5)
        [m(geser(nada([k1,k2][i%2],q),p,p),I+1.1+i*.05,.75,.6) for i,(q,p) in enumerate(((.45,0),(.65,-.7),(.8,.7),(.35,0)))]
    if k==9:m(amp(laju(ulang(L('angin_badai/angin_hutan_kencang.ogg'),8),lambda q:.6+.4*np.sin(q*18),1.95),[(0,0),(.4,1),(1.8,1),(1.95,0)]),I,.8,.3);api_(I,.7)
    if k==10:api_(I-.2,.8);[m(amp(nadaS(f,f*1.02,2.,(1,.3,.2)),[(0,0),(1.4,1),(1.95,1),(2.,0)]),I-.1,.09,1.) for f in(220,277.2,329.6,440)];m(jenuh(amp(nadaS(36,70,2.,(1,.8,.6)),[(0,.2),(1.9,1),(2.,0)]),2),I-.1,.6,.1)
    if k==11:pecah(I,1.,.34);m(nada(L('puing_runtuh/runtuh_tunda.ogg'),.45),I+.3,.6,.5);m(jenuh(sub(80,20,1.6,.6),2.4),I+.12,.9,.2)
def halilintar(m,e,g=.5,k=0):m(pot(L(['petir/petir_dekat.ogg','petir/petir_tepuk.ogg'][k%2]),2.2),AD+e,g,.35)
G=None
def geraman():
    global G
    if G is None:
        def suku(y,n):
            e=np.convolve(np.abs(y).max(1),np.ones(4000)/4000,'same');q=e>e.max()*.13;Z=[];a=None
            for i in range(0,len(q),400):
                if q[i] and a is None:a=i
                if not q[i] and a is not None:
                    if i-a>.35*SR:Z.append(y[a:i])
                    a=None
            return sorted(Z,key=lambda v:-s.rms(v)*min(len(v)/SR,2.5))[:n]
        G=suku(D['m1'],4)+suku(D['m2'],4)
    return G
def aum(m,e,g,n=.55,k=0):a,b=geraman()[k%8],geraman()[(k+3)%8];m(jenuh(z.tumpuk((nada(a,n),0,1),(nada(b,n*.76),.06,.8),(s.sar(nada(a,n*.5),600,'low'),.03,.8)),1.8),AD+e,g,.5)
api=lambda d:ulang(L('api_besar/kobaran_api.ogg'),d);angin=lambda d:ulang(L('angin_badai/angin_melolong.ogg'),d);badai=lambda d:ulang(L('angin_badai/angin_hutan_kencang.ogg'),d)
def j0(m):  # bintang jatuh
    m(geser(amp(laju(api(3),lambda q:.5+1.3*q*q,1.3),[(0,.05),(1.2,1),(1.27,.2)]),.8,0),AD,.75,.2);m(geser(amp(sapu(1.27,2600,240,1.4),[(0,.05),(1.2,1),(1.27,0)]),.8,0),AD,.5,.2);m(amp(nadaS(420,60,1.25),[(0,.1),(1.2,1),(1.25,0)]),AD,.22,.4);dentum(m,1.25,1,1);m(amp(api(3),[(0,1),(3,0)]),AD+1.4,.4,.2)
def j1(m):  # belah bulan
    m(nada(L('s13'),.42),AD,.7,.5);m(geser(sapu(.4,5200,500,1.2),-1,1),AD-.02,.6,.4);m(nada(L('cl'),.42),AD+.10,.4,.9);dentum(m,.36,.85,.3);m(amp(nadaS(1250,1180,3,(1,0,.4,0,.2)),[(0,0),(.05,1),(3,0)]),AD+.36,.10,1.);halilintar(m,1.05,.45,1);m(pot(L('kaca_pecah/kaca_pecah_2.ogg'),1.5),AD+2.45,.12,.8)
def j2(m):  # akar purba
    for i in range(16):m(nada(pot(L('ranting_patah/ranting_patah.ogg'),.6),r.uniform(.28,.6)),AD+.05+i*.05+r.uniform(0,.04),.5,.3)
    m(nada(pot(L('puing_runtuh/puing_jatuh.ogg'),3),.5),AD+.02,.6,.4);dentum(m,.40,.8,1);aum(m,.5,.35,.34,2);m(nada(lib('derit_kayu/perahu_dermaga.ogg')[:int(1.6*SR)],.42),AD+.9,.4,.5)
    for i in range(6):m(nada(pot(L('ranting_patah/ranting_patah.ogg'),.6),r.uniform(.3,.5)),AD+1.2+i*.3,.22,.5)
def j3(m):  # sembilan ekor
    aum(m,.02,.5,.85,1);m(amp(laju(api(4),lambda q:.7+.5*q,1.6),[(0,.1),(.3,1),(1.6,.8)]),AD,.6,.2)
    for i in range(9):m(geser(nada(pot(L('api_besar/api_whoosh.ogg'),.8),r.uniform(1.0,1.5)),-1+i*.25,-1+i*.25),AD+.03+i*.055,.34,.2)
    m(geser(sapu(.45,500,4200,1.),-1,.6),AD+1.08,.7,.2);dentum(m,1.52,1,.6);m(amp(api(3),[(0,1),(3,0)]),AD+1.6,.5,.2)
def j4(m):  # lubang hitam: terbalik, tersedot, hening, runtuh
    m(amp(jenuh(nadaS(58,31,2.4,(1,.7,.5,.3)),2),[(0,.1),(.5,1),(2.3,1),(2.36,0)]),AD,.75,.2);m(amp(laju(badai(6),lambda q:.35+1.6*q**2,2.36),[(0,.2),(2.3,1),(2.36,0)]),AD,.6,.3)
    b=nada(pot(L('puing_runtuh/puing_jatuh.ogg'),2),.8)[::-1];m(b,AD+2.36-len(b)/SR,.5,.3);b=pot(L('petir/petir_gemuruh.ogg'),3)[::-1];m(b,AD+2.36-len(b)/SR,.45,.3);m(amp(sapu(2.36,240,6000,2.),[(0,.0),(2.3,1),(2.36,0)]),AD,.28,.3);aum(m,.3,.22,.26,4);dentum(m,2.47,1.1,.9)
def j5(m):  # pedang langit
    m(z.tumpuk((nada(L('lonceng/lonceng_pukul.ogg'),.42)[:4*SR],0,1)),AD,.5,.9);m(amp(nadaS(196,392,.9,(1,.4,.5,.2,.3)),[(0,0),(.7,1),(.92,0)]),AD,.16,1.);m(amp(sapu(.5,7000,380,1.3),[(0,.05),(.46,1),(.5,0)]),AD+.48,.65,.3);dentum(m,.98,1.05,1);m(nada(L('an')[:int(1.2*SR)],.38),AD+.98,.6,.9);m(nada(L('cl'),.36),AD+1.0,.5,.9);halilintar(m,1.05,.5);halilintar(m,1.65,.45,1)
def j6(m):  # naga petir
    m(geser(amp(laju(badai(5),lambda q:.7+.5*np.sin(q*5),1.7),[(0,.2),(.5,1),(1.7,1)]),.9,-.5),AD,.5,.2);aum(m,.25,.55,.62,3);aum(m,.85,.95,.42,0);[halilintar(m,e,g,i) for i,(e,g) in enumerate(((.1,.4),(.55,.35),(1.0,.4)))];m(geser(amp(sapu(.6,3000,300,1.1),[(0,.1),(.55,1),(.6,0)]),-.4,.1),AD+1.05,.6,.2);dentum(m,1.60,1.1,.9);halilintar(m,1.95,.55,1);halilintar(m,2.5,.45);aum(m,2.4,.3,.36,5)
def j7(m):  # seribu pedang
    K=['s1','s5','s8','s9','s12','s13']
    for i in range(34):a=nada(L(K[i%6]),r.uniform(.8,1.5));p=r.uniform(-1,1);m(geser(a,p,p),AD+i*.018,.20,.3)
    for i in range(6):m(nada(pot(L('cl'),1.4),r.uniform(.9,1.3)),AD+.35+i*.08,.12,.9)
    m(amp(nadaS(294,588,1.1,(1,0,.5,0,.3)),[(0,0),(1,1),(1.1,0)]),AD+.02,.10,1.)
    for i in range(46):
        p=r.uniform(-1,1);t=1.12+i*.0125;m(geser(nada(L(K[r.integers(6)]),r.uniform(.9,1.6)),0,p),AD+t,.26,.2)
        if i%2:m(geser(nada(pot(L('an'),.5,r.uniform(0,.05)),r.uniform(.8,1.5)),p,p),AD+t+.16,.26,.3);m(sub(160,60,.2,.05),AD+t+.16,.25,.1)
    dentum(m,1.74,.85,.6);m(nada(L('cl'),.5),AD+1.76,.35,.9)
def j8(m):  # zaman es
    k1,k2=L('kaca_pecah/kaca_pecah_1.ogg'),L('kaca_pecah/kaca_pecah_2.ogg')
    for i in range(18):p=r.uniform(-1,1);m(geser(nada(pot([k1,k2][i%2],.5,r.uniform(0,.3)),r.uniform(.35,.7)),p,p),AD+.04+i*.028,.32,.4)
    for i in range(12):m(nada(pot(L('langkah_salju/salju_jalan_1.ogg'),.5,i*.2),r.uniform(.3,.55)),AD+.05+i*.05,.5,.2)
    m(amp(ulang(L('badai_salju/badai_salju_malam.ogg'),4.5),[(0,0),(.5,1),(2.2,.9),(4.5,0)]),AD,.45,.2);m(sub(90,34,1.2,.4),AD+.2,.7,.3)
    for f in(1318,1975,2637):m(amp(nadaS(f,f,2.2,(1,)),[(0,0),(.8,1),(2.1,.6),(2.2,0)]),AD+.1,.035,1.)
    for i in range(7):m(nada(pot(L('ranting_patah/ranting_patah.ogg'),.4),r.uniform(1.3,2.)),AD+1.5+i*.1,.18,.6)
    dentum(m,2.22,.85,.25);[m(geser(nada([k1,k2][i%2],q),p,p),AD+2.22+i*.05,.6,.5) for i,(q,p) in enumerate(((.6,0),(.8,-.7),(1.,.7),(.45,0),(1.3,-.3)))]
def j9(m):  # topan api
    m(amp(laju(badai(8),lambda q:.55+.35*np.sin(q*22),2.95),[(0,.1),(.7,1),(2.6,1),(2.95,0)]),AD,.7,.2);w=laju(api(8),lambda q:.7+.3*np.sin(q*26),2.95);p=np.sin(np.arange(len(w))/SR*7);w=w*np.stack([1-.6*p,1+.6*p],1);m(amp(w,[(0,.1),(.7,1),(2.6,1),(2.95,0)]),AD,.7,.2);m(amp(jenuh(nadaS(42,55,2.7,(1,.6,.4)),2),[(0,.1),(.8,1),(2.6,1),(2.7,0)]),AD,.5,.1);m(amp(laju(angin(8),lambda q:.6+.9*q,2.8),[(0,0),(2.5,1),(2.8,0)]),AD,.3,.3);halilintar(m,1.,.5);halilintar(m,1.8,.5,1);m(nada(pot(L('puing_runtuh/puing_jatuh.ogg'),2.4),.9),AD+.8,.3,.3);dentum(m,2.57,1.1,1)
def j10(m): # matahari kedua
    m(amp(jenuh(nadaS(40,70,1.75,(1,.8,.6,.4,.3)),2.4),[(0,.1),(1.2,1),(1.65,1),(1.7,0)]),AD,.75,.2);m(amp(laju(api(6),lambda q:.4+.8*q,1.75),[(0,.1),(1.2,1),(1.68,1),(1.72,0)]),AD,.65,.3);m(amp(sapu(1.3,200,5200,1.6),[(0,.05),(1.25,1),(1.3,0)]),AD,.32,.4)
    for f in(220,277.2,329.6,440):m(amp(nadaS(f,f*1.01,1.7,(1,.3,.2)),[(0,0),(1.2,1),(1.68,.8),(1.7,0)]),AD,.06,1.)
    m(amp(sapu(.42,900,180,1.),[(0,.1),(.38,1),(.42,0)]),AD+1.3,.7,.2);dentum(m,1.72,1.25,1.1);m(amp(api(3.5),[(0,1),(3.5,0)]),AD+1.9,.5,.3)
def j11(m): # tinju raksasa
    m(amp(sapu(.5,1800,160,1.),[(0,.05),(.42,1),(.5,0)]),AD+.36,.7,.2);m(nada(pot(L('puing_runtuh/batu_jatuh.ogg'),1.2),.45),AD,.5,.3);aum(m,.05,.3,.3,6);dentum(m,.82,1.25,1.3);m(nada(L('an')[:SR],.26),AD+.83,.35,.8);m(jenuh(sub(85,24,2.2,.7),2),AD+1.42,.7,.2);m(nada(pot(L('puing_runtuh/puing_jatuh.ogg'),3),.55),AD+1.45,.45,.4);m(nada(L('puing_runtuh/runtuh_tunda.ogg'),.6),AD+2.2,.35,.4)
if __name__=='__main__':
    P=[int(a) for a in sys.argv[1:]] or range(12)
    for k in P:
        m=M();naik(m);judul(m);globals()['j%d'%k](m);hancur(m,IMP[k],k)
        ir=ruang(np.eye(1,2,0)*0+np.concatenate([np.ones((1,2)),np.zeros((10,2))]),1.,3.4,5200)
        from scipy.signal import fftconvolve
        n=int(3.4*SR);q=r.standard_normal((n,2))*np.exp(-np.arange(n)/SR/.75)[:,None];q=s.sar(q,5200,'low');q=s.sar(q,150,'high');q/=np.sqrt((q**2).sum(0));b=np.stack([fftconvolve(m.b[:,c],q[:,c])[:N] for c in(0,1)],1)
        y=s.sar(m.y+b*.8,26,'high');y=np.tanh(y*.95)/np.tanh(.95*1.6);y=y/np.abs(y).max()*.9;A=int(AD*SR);y*=min(1.6,10**(-13/20)/np.sqrt((y[A:A+4*SR]**2).mean()));y=np.tanh(y*1.05);Z=int((AD+IMP[k]+7.3)*SR);y=y[:Z];y[-int(.9*SR):]*=np.linspace(1,0,int(.9*SR))[:,None]
        subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','acompressor=threshold=-16dB:ratio=2.5:attack=12:release=180,alimiter=limit=.93','-b:a','160k','../overlay/sfx/jurus%d.mp3'%(k+1)],input=y.astype('f4').tobytes(),check=True)
        A=int(AD*SR);R=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);print(k,'naik %.1f sela %.1f isi %.1f'%(R(y[:A-3000]),R(y[A-1700:A-200]),R(y[A:A+3*SR])))
