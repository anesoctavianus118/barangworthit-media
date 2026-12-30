# efek suara raid dari rekaman asli (lihat KREDIT_SUARA.md): potong, tebalkan, beri gema ruang batu -> overlay/sfx/*.mp3
import re,sys,os,subprocess,numpy as np
from scipy.signal import fftconvolve,resample_poly
import suasana as s
SR=s.SR;L='../../sfx_lib/';O='../overlay/sfx/';os.makedirs(O,exist_ok=True);r=np.random.default_rng(2)
D={}
for f in('/tmp/w/sx/a.txt','/tmp/w/sx/b.txt'):
    t=open(f).read()
    for k,v in re.findall(r'<<(\w+)>>([A-Za-z0-9+/=]+)',t):
        open('/tmp/w/sx/z.txt','w').write('B64S'+v+'B64E');D[k]=s.baca(['/tmp/w/sx/z.txt'])
def lib(p):return s.muat(L+p)
def nada(y,k):n=int(len(y)/k);x=np.linspace(0,len(y)-1,n);i=np.arange(len(y));return np.stack([np.interp(x,i,y[:,c]) for c in(0,1)],1)
def ruang(y,b=.25,d=1.6,lp=3800):
    n=int(d*SR);ir=r.standard_normal((n,2))*np.exp(-np.arange(n)/SR/(d*.22))[:,None];ir=s.sar(ir,lp,'low');ir=s.sar(ir,160,'high');ir/=np.sqrt((ir**2).sum(0));z=np.concatenate([y,np.zeros((n,2))]);return z+b*np.stack([fftconvolve(z[:,c],ir[:,c])[:len(z)] for c in(0,1)],1)
def rapat(y,th=.02):
    e=np.abs(y).max(1);e=np.convolve(e,np.ones(400)/400,'same');i=np.where(e>th*e.max())[0];return y[max(0,i[0]-300):i[-1]+2000]
def tumpuk(*A):
    n=max(int(a[1]*SR)+len(a[0]) for a in A);y=np.zeros((n,2))
    for a,t,g in A:i=int(t*SR);y[i:i+len(a)]+=a/np.abs(a).max()*g
    return y
def sub(f0,f1,d,g=.25):n=int(d*SR);t=np.arange(n)/SR;f=f1+(f0-f1)*np.exp(-t*9);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/g);return np.stack([x,x],1)
def tulis(y,n,I=-16,mx=None,out=.25):
    y=rapat(y)
    if mx:y=y[:int(mx*SR)]
    k=min(int(out*SR),len(y)//2);y=y.copy();y[-k:]*=np.linspace(1,0,k)[:,None]**1.5;y=y/np.abs(y).max()*.89
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','acompressor=threshold=-14dB:ratio=3:attack=3:release=120,alimiter=limit=.89','-b:a','112k',O+n+'.mp3'],input=y.astype(np.float32).tobytes(),check=True);print(n,'%.2f dtk'%(len(y)/SR),'rms %.0f dB'%(20*np.log10(s.rms(y))))
def puncak(y,n,jarak=.25,pj=.4):   # n kejadian terkeras
    e=np.convolve(np.abs(y).max(1),np.ones(300)/300,'same').copy();R=[]
    for _ in range(n):i=int(e.argmax());R.append(y[max(0,i-900):i+int(pj*SR)]);e[max(0,i-int(jarak*SR)):i+int(jarak*SR)]=0
    return R
if __name__=='__main__':
    for i,k in enumerate(('s1','s5','s8','s9','s12','s13')):tulis(ruang(tumpuk((rapat(D[k]),0,1),(sub(130,55,.25,.07),.03,.35)),.14,.9),'tebas%d'%(i+1),mx=1.1)
    tulis(ruang(tumpuk((rapat(D['cl']),0,1),(sub(170,50,.4,.12),0,.6)),.22,1.2),'dentang',mx=1.6)
    an=puncak(D['an'],3)
    for i,a in enumerate(an):tulis(ruang(tumpuk((a,0,1),(sub(120,48,.3,.09),0,.5)),.2,1.1),'logam%d'%(i+1),mx=1.0)
    P=[lib('petir/petir_dekat.ogg'),lib('petir/petir_tepuk.ogg'),lib('petir/petir_gemuruh.ogg')]
    for i,p in enumerate(P):
        p=rapat(p,.12);tulis(tumpuk((p,0,1),(sub(90,34,1.2,.5),.02,.7)),'petir%d'%(i+1),mx=4.5,out=1.6)
    # raungan bos: rekaman geraman diturunkan nadanya dan ditumpuk
    def suku(y,n):
        e=np.convolve(np.abs(y).max(1),np.ones(4000)/4000,'same');q=e>e.max()*.13;Z=[];a=None
        for i in range(0,len(q),400):
            if q[i] and a is None:a=i
            if not q[i] and a is not None:
                if i-a>.35*SR:Z.append(y[a:i])
                a=None
        return sorted(Z,key=lambda z:-s.rms(z)*min(len(z)/SR,2.5))[:n]
    G=suku(D['m1'],4)+suku(D['m2'],4);print('geraman',[round(len(g)/SR,1) for g in G])
    for i in range(3):
        a,b=G[i%len(G)],G[(i+3)%len(G)];y=tumpuk((nada(a,.58),0,1),(nada(b,.44),.10,.8),(s.sar(nada(a,.30),700,'low'),.05,.7),(sub(64,36,2.2,1.0),.1,.6));tulis(ruang(y,.42,2.4,2600),'auman%d'%(i+1),mx=4.2,out=1.2)
    for i in range(3):tulis(ruang(nada(G[(i+2)%len(G)],.68),.25,1.6,3000),'geram%d'%(i+1),mx=2.2,out=.6)
    lb,bt,pj=lib('ledakan/ledakan_1.ogg'),lib('puing_runtuh/batu_jatuh.ogg'),lib('puing_runtuh/puing_jatuh.ogg')
    tulis(ruang(tumpuk((rapat(lb,.1)[:int(2.5*SR)],0,1),(rapat(bt),.06,.7),(sub(110,30,1.6,.45),0,1)),.25,1.8),'hantam',mx=3.6,out=1.2)
    tulis(ruang(tumpuk((rapat(pj),0,1),(rapat(bt),.5,.8),(rapat(lib('puing_runtuh/runtuh_tunda.ogg')),.9,.8),(sub(70,30,3,1.4),.1,.7)),.3,2),'runtuh',mx=6,out=2)
    w=lib('api_besar/api_whoosh.ogg');tulis(ruang(tumpuk((rapat(w),0,1),(sub(95,40,.8,.3),.1,.6)),.2,1.2),'kobar',mx=2.6,out=.9)
    tulis(ruang(rapat(lib('koin/koin_1.ogg')),.15,.9),'koin1',mx=1.6);tulis(ruang(rapat(lib('koin/koin_2.ogg')),.15,.9),'koin2',mx=1.8)
    tulis(ruang(rapat(lib('rantai/rantai_gemerincing.ogg'))[:int(1.6*SR)],.2,1.2),'rantai',mx=2.2,out=.8)
    tulis(ruang(tumpuk((nada(rapat(lib('lonceng/lonceng_pukul.ogg')),.62)[:5*SR],0,1),(sub(74,60,3,1.4),0,.5)),.35,2.6,3000),'lonceng',mx=6,out=2.5)
    for i,a in enumerate(puncak(lib('langkah_batu/sandal_bata.ogg'),4,.2,.22)):tulis(ruang(nada(a,.82),.12,.6),'langkah%d'%(i+1),mx=.5,out=.15)
    # genderang perang: kulit dalam + kayu
    for i,(f,g) in enumerate(((98,.42),(120,.30))):
        n=int(1.4*SR);t=np.arange(n)/SR;k=np.stack([np.sin(2*np.pi*(f*.52*t+ (f*.02)*(1-np.exp(-t*30))))*np.exp(-t/g)]*2,1);h=s.sar(r.standard_normal((n,2))*np.exp(-t/.03)[:,None],1800,'low');tulis(ruang(k+h*.5,.35,1.8,2200),'genderang%d'%(i+1),mx=1.9,out=.8)
