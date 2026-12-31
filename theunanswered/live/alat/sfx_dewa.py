# campuran suara penuh untuk film jurus dewa (jurus13-15.mp3). AD digeser supaya fungsi sfx_jurus memakai waktu film langsung.
import sys,subprocess,numpy as np
import sfx_jurus as J
from sfx_jurus import *
from sfx_jurus import L,pot,ulang,laju,amp,sapu,geser,jenuh,nadaS,nada,sub,s,z,api,angin,badai
from scipy.signal import fftconvolve
AD=J.AD
def T_(f):return lambda m,t,*a,**k:f(m,t-AD,*a,**k)
dent,hal,aumT=T_(J.dentum),T_(J.halilintar),T_(J.aum)
PJ='puing_runtuh/puing_jatuh.ogg';KC=['kaca_pecah/kaca_pecah_1.ogg','kaca_pecah/kaca_pecah_2.ogg'];RP='ranting_patah/ranting_patah.ogg';WH='api_besar/api_whoosh.ogg';LC='lonceng/lonceng_pukul.ogg'
def pad(m,t,d,F,g,naik=.4):
    for i,f in enumerate(F):m(amp(geser(nadaS(f,f*1.003,d,(1,.45,.3,.15,.1)),-.6+1.2*i/max(1,len(F)-1),.6-1.2*i/max(1,len(F)-1)),[(0,0),(d*naik,1),(d*.8,.8),(d,0)]),t,g,1.)
def kepak(m,t,g=.7,n=.6):m(nada(pot(L(WH),1.),n),t,g,.25);m(jenuh(sub(95,38,.5,.14),1.8),t+.08,g*.8,.15)
def deru(m,t,d,f0,f1,g,q=1.1):m(amp(sapu(d,f0,f1,q),[(0,.04),(d*.85,1),(d,0)]),t,g,.35)
def sedot(m,t,d,g):y=pot(L('petir/petir_gemuruh.ogg'),d)[::-1];m(y,t,g,.3);m(amp(sapu(d,300,6500,1.6),[(0,.03),(d*.94,1),(d,0)]),t,g*.8,.3)
def sayap(m):
    m(amp(ulang(L('angin_badai/angin_hutan_kencang.ogg'),18.4),[(0,.35),(1.3,.5),(2.9,1),(4.1,1.1),(5,.4),(11,.35),(12.6,.9),(14.4,1),(15.6,.5),(17,.25),(18.4,0)]),0,.24,.1)
    for i in range(6):m(nada(pot(L(LC),1.6),1.4+.18*i),.62+i*.065,.20,.9)
    m(jenuh(sub(130,40,.6,.2),2),1.05,.8,.2);m(nada(pot(L(PJ),1.2),1.1),1.06,.25,.3);kepak(m,1.02,.6,.9)
    for i in range(6):m(geser(nada(pot(L(WH),.9),.7+.09*i),-.8+.32*i,-.8+.32*i),1.38+i*.016,.45,.3)
    m(nada(pot(L(LC),2.5),.75),1.4,.45,1.1);pad(m,1.4,2.6,(146.8,220,293.7,440),.12);kepak(m,1.82,1.,.42);kepak(m,2.55,.5,.6)
    deru(m,2.95,1.2,260,4200,.55);m(amp(laju(api(4),lambda q:.6+1.4*q,1.0),[(0,0),(.9,1),(1.,.2)]),3.15,.6,.2);dent(m,4.15,1.1,1.)
    m(nada(L(KC[0]),.5),4.17,.45,.6)
    for i in range(6):m(geser(nada(pot(L(WH),.9),1.+.07*i),0,-.9+.36*i),4.2+i*.08,.42,.4)
    pad(m,4.7,7.6,(73.4,146.8,174.6,220,293.7),.15,.3)
    m(amp(laju(badai(5),lambda q:.5+.3*q,1.9),[(0,0),(.8,1),(1.9,0)]),5.5,.75,.3);m(amp(jenuh(nadaS(44,38,1.6),2),[(0,0),(.8,1),(1.6,0)]),5.6,.4,.1)
    m(amp(sapu(1.9,140,700,.7),[(0,0),(.9,1),(1.2,.8),(1.9,0)]),6.25,.8,.4);m(amp(sapu(1.2,1800,500,.8),[(0,0),(.35,1),(1.2,0)]),7.05,.45,.4)
    for i in range(13):m(geser(nada(pot(L(KC[i%2]),.5,(i%5)*.06),.4+.04*i),-.8+.13*i,-.8+.13*i),7.45+i*.055,.42,.5)
    m(jenuh(nada(pot(L('ledakan/ledakan_1.ogg'),2.6),.6),2.2),8.35,.75,.5);m(amp(api(3),[(0,0),(.3,1),(1.8,0)]),8.3,.6,.2);m(jenuh(sub(80,26,1.6,.5),2),8.35,.7,.1)
    for i in range(14):m(nada(pot(L(RP),.6),.35+.03*i),8.75+i*.05,.38,.4)
    pad(m,9.1,1.4,(293.7,370,440,587),.10)
    m(jenuh(nada(pot(L(PJ),2.8),.45),1.8),9.75,.8,.5)
    for i in range(8):m(jenuh(sub(120+10*i,50,.3,.08),1.8),9.6+i*.07,.4,.2)
    for i,t in enumerate((8.25,8.85,9.45,10.05,10.6,11.1)):deru(m,t-.8,.85,500,2600,.24);kepak(m,t,.62,.5+.05*i);m(nada(pot(L(LC),1.4),1.+.12*i),t,.16,.9)
    pad(m,11.3,1.35,(146.8,220,277,293.7),.14,.8);sedot(m,11.85,.72,.55);dent(m,12.6,1.35,.7)
    pad(m,12.6,3.4,(73.4,146.8,220,293.7,370,440,587),.26,.06);m(nada(L(LC)[:4*SR],.38),12.6,.7,1.1);kepak(m,12.62,1.1,.35)
    y=laju(badai(6),lambda q:.7+1.1*q*q,1.7);p=np.sin(np.arange(len(y))/SR*np.linspace(5,18,len(y)));m(amp(y*np.stack([1-.6*p,1+.6*p],1),[(0,0),(.5,.8),(1.55,1),(1.7,0)]),12.75,.55,.2)
    for t,g in((13.2,.6),(13.7,.8)):m(jenuh(sub(140,36,1.,.3),2.2),t,g,.3);m(nada(pot(L(LC),2.),.9),t,g*.4,1.);hal(m,t,.3,1)
    deru(m,13.65,.55,400,7000,.6,1.4);dent(m,14.2,1.35,1.1);kepak(m,14.16,1.1,.3)
    m(amp(laju(badai(6),lambda q:1.2-.6*q,2.2),[(0,1),(.9,1),(2.2,0)]),14.25,.85,.3);m(amp(nada(ulang(L(PJ),2.2),.7),[(0,1),(1,.6),(2.2,0)]),14.35,.45,.3);[m(geser(nada(pot(L(KC[i%2]),.6),.6+.1*i),-.7+.28*i,.7-.28*i),14.4+i*.08,.3,.5) for i in range(6)]
    m(amp(jenuh(nadaS(50,40,2.),2),[(0,0),(.6,1),(2.,0)]),14.9,.4,.2);pad(m,15.4,2.8,(146.8,185,220,293.7),.13,.35)
    for i in range(7):m(nada(pot(L(LC),1.3),1.5+.13*((i*3)%7)),15.5+i*.17,.09,1.);
    m(jenuh(sub(110,45,.35,.1),1.6),16.7,.5,.2);m(nada(L('langkah_salju/salju_jalan_1.ogg')[:int(.4*SR)],.6),16.7,.2,.2)
FILM=[(sayap,18.6)]
if __name__=='__main__':
    for k in [int(a) for a in sys.argv[1:]] or range(len(FILM)):
        f,d=FILM[k];J.N=N=int((d+.4)*SR);m=J.M();f(m)
        n=int(3.4*SR);q=J.r.standard_normal((n,2))*np.exp(-np.arange(n)/SR/.8)[:,None];q=s.sar(q,5200,'low');q=s.sar(q,150,'high');q/=np.sqrt((q**2).sum(0));b=np.stack([fftconvolve(m.b[:,c],q[:,c])[:N] for c in(0,1)],1)
        y=s.sar(m.y+b*.8,26,'high');y/=np.sqrt((y**2).mean());y=np.tanh(y*.30);y=y/np.abs(y).max()*.92;Z=int(d*SR);y=y[:Z];y[-int(.9*SR):]*=np.linspace(1,0,int(.9*SR))[:,None]
        subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.2:LRA=14','-ar','44100','-b:a','160k','../overlay/sfx/jurus%d.mp3'%(13+k)],input=y.astype('f4').tobytes(),check=True)
        print(k,'ok')
