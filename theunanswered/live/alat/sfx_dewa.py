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
def gunung(m):
    OM='ombak' # laut: desis lambat berlapis
    for i in range(5):m(amp(sapu(3.2,420,900,.6),[(0,0),(1.3,1),(3.2,0)]),-.4+i*1.1,.13,.3)
    m(amp(ulang(L('angin_badai/angin_hutan_kencang.ogg'),15.7),[(0,.12),(4.5,.25),(5.5,.9),(7.4,.5),(7.9,.12),(8.4,.1),(8.7,1),(12.4,1),(13.2,.5),(14.5,.12),(15.7,0)]),0,.30,.15)
    m(nada(pot(L(LC),2.5),.8),2.,.32,1.1);m(jenuh(sub(120,36,1.2,.4),2),2.,.6,.3)
    m(amp(jenuh(nadaS(27,46,3.1,(1,.8,.6,.4,.3)),2.4),[(0,0),(2.6,1),(3.0,1),(3.1,0)]),2.0,.75,.15)
    for i in range(22):m(nada(pot(L('langkah_salju/salju_jalan_1.ogg'),.35,(i%6)*.3),.35+.02*i),2.7+i*.10,.10+.012*i,.3)
    m(amp(api(3),[(0,0),(2.2,.8),(2.4,0)]),2.6,.25,.2);pad(m,2.2,3.0,(55,82.4,110,164.8),.16,.8);sedot(m,4.2,.8,.45)
    dent(m,5.,1.15,1.2);m(amp(sapu(2.8,3000,300,.6),[(0,1),(.4,.9),(2.8,0)]),5.02,.8,.5)
    m(amp(jenuh(ulang(L('puing_runtuh/batu_jatuh.ogg'),2.7),1.7),[(0,.8),(1.8,1),(2.5,.3),(2.7,0)]),5.,.6,.35);m(amp(jenuh(nadaS(34,52,2.6,(1,.7,.5,.4)),2.4),[(0,.6),(2.2,1),(2.6,0)]),5.,.7,.1)
    for i in range(6):m(nada(pot(L(PJ),2.4,(i%3)*.3),.4+.05*i),5.1+i*.38,.42,.4)
    m(amp(sapu(1.6,200,900,.7),[(0,0),(.7,1),(1.6,0)]),6.0,.45,.3)
    for t in(7.52,7.95,8.25):m(jenuh(sub(70,34,.5,.16),2),t,.5,.6);m(amp(api(1),[(0,0),(.12,1),(.38,0)]),t,.22,.4)
    m(amp(nadaS(220,223,1.1,(1,.2)),[(0,0),(.9,1),(1.1,0)]),7.45,.05,1.2);sedot(m,8.02,.46,.5)
    dent(m,8.5,1.5,1.2);m(jenuh(nada(pot(L('ledakan/ledakan_1.ogg'),3.4),.36),2.8),8.52,1.1,.8);m(jenuh(sub(60,17,3.4,1.5),2.6),8.5,1.1,.2)
    m(amp(api(5),[(0,0),(.4,1),(3.7,1),(4.02,.1),(4.1,0)]),8.5,.8,.25);m(amp(jenuh(ulang(L('petir/petir_gemuruh.ogg'),4.),1.6),[(0,.4),(1,1),(3.8,1),(4.,0)]),8.5,.55,.3)
    for i,t in enumerate((9.1,9.55,10.05,10.5,10.95,11.4,11.9)):hal(m,t,.34+.04*(i%3),i)
    for i in range(12):t=10.45+i*.19;p=r_()*1.6-.8;m(geser(jenuh(nada(pot(L('ledakan/ledakan_2.ogg'),1.4),.7+.4*r_()),1.8),p,p),t,.34,.4);m(geser(amp(sapu(1.1,2600,500,.7),[(0,1),(1.1,0)]),p,p),t+.02,.22,.4)
    pad(m,8.6,3.95,(55,82.4,110,130.8,164.8),.22,.5);m(amp(jenuh(nadaS(30,58,1.35,(1,.8,.6,.5)),2.4),[(0,.1),(1.25,1),(1.35,0)]),11.15,.85,.1)
    m(jenuh(sub(150,30,1.3,.4),2.4),12.5,1.,.5);m(nada(L(KC[0]),.32),12.5,.75,.9);m(nada(pot(L(PJ),2.4),.35),12.52,.6,.6)
    for i in range(16):m(nada(pot(L(RP),.5),.3+.03*i),12.52+i*.05,.26,.5)
    deru(m,12.55,1.3,900,260,.5);pad(m,12.8,2.9,(146.8,220,293.7,370,440),.17,.25);[m(nada(pot(L(LC),1.3),1.4+.15*((i*3)%5)),13.3+i*.3,.08,1.) for i in range(6)]
    for i in range(2):m(amp(sapu(2.6,420,900,.6),[(0,0),(1.1,1),(2.6,0)]),13.1+i*1.1,.16,.3)
r_=np.random.default_rng(4).random
FILM=[(sayap,18.6),(gunung,16.1)]
if __name__=='__main__':
    for k in [int(a) for a in sys.argv[1:]] or range(len(FILM)):
        f,d=FILM[k];J.N=N=int((d+.4)*SR);m=J.M();f(m)
        n=int(3.4*SR);q=J.r.standard_normal((n,2))*np.exp(-np.arange(n)/SR/.8)[:,None];q=s.sar(q,5200,'low');q=s.sar(q,150,'high');q/=np.sqrt((q**2).sum(0));b=np.stack([fftconvolve(m.b[:,c],q[:,c])[:N] for c in(0,1)],1)
        y=s.sar(m.y+b*.8,26,'high');y/=np.sqrt((y**2).mean());y=np.tanh(y*.30);y=y/np.abs(y).max()*.92;Z=int(d*SR);y=y[:Z];y[-int(.9*SR):]*=np.linspace(1,0,int(.9*SR))[:,None]
        subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.2:LRA=14','-ar','44100','-b:a','160k','../overlay/sfx/jurus%d.mp3'%(13+k)],input=y.astype('f4').tobytes(),check=True)
        print(k,'ok')
