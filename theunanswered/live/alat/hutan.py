# suasana hutan santai: backsound lama (jangkrik dipelankan) + angin & gesekan daun sintetis. Loop mulus -> overlay/musik/hutan.mp3
import numpy as np,subprocess,os
from scipy.signal import butter,sosfilt,sosfiltfilt,welch
D=os.path.dirname(os.path.abspath(__file__));SR=44100;rng=np.random.default_rng(11)
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+'/../backsound_seram.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float);N=len(x)
f,p=welch(x[:,0],SR,nperseg=8192);pk=[(int(a),round(10*np.log10(b),1)) for a,b in zip(f,p) if 2000<a<9000];pk.sort(key=lambda z:-z[1]);print('puncak jangkrik (Hz,dB)',pk[:6],'panjang %.0f dtk'%(N/SR))
def lingkar(fn,y): k=3*SR;z=np.concatenate([y[-k:],y,y[:k]]);return fn(z)[k:-k]     # saring melingkar supaya sambungan loop halus
sar=lambda y,a,b,t='band',o=2:lingkar(lambda z:sosfiltfilt(butter(o,[a,b] if t=='band' else a,t,fs=SR,output='sos'),z),y)
lama=np.stack([sar(x[:,c],2300,0,'low',3)+.16*sar(x[:,c],2300,0,'high',3) for c in(0,1)],1)       # di atas 2,3 kHz (jangkrik) tinggal 16%
def lambat(per,s): # kurva hembusan halus & periodik
    t=np.arange(N)/N*2*np.pi;K=max(2,int(N/SR/per));y=sum(rng.uniform(.5,1)*np.sin(k*t+rng.uniform(0,6.28)) for k in range(max(1,K//3),K+1));y=(y-y.min())/(y.max()-y.min());return y**s
g=lambat(14,1.7);g2=lambat(5,1.3);emb=.16+.84*g*(.65+.35*g2)
out=np.zeros((N,2))
for c in(0,1):
    n=rng.normal(size=N);h=np.roll(emb,int((.25*c)*SR))
    angin=sar(n,90,420)*.9*(h**.9);desau=sar(rng.normal(size=N),420,1900)*.55*h**1.25;daun=sar(rng.normal(size=N),1800,5200)*.26*h**1.8
    # daun-daun kecil bergesek: butir pendek acak yang makin rapat saat angin lewat
    q=np.zeros(N);M=9000;pos=rng.choice(N,M,p=(h**2.2)/(h**2.2).sum())
    for a in pos:
        L=int(rng.uniform(.012,.055)*SR);w=np.hanning(L)*rng.normal(size=L)*rng.uniform(.2,1);b=(a+np.arange(L))%N;q[b]+=w
    q=sar(q,1500,4800)*.42
    out[:,c]=angin+desau+daun+q
out/=np.sqrt((out**2).mean());lama/=np.sqrt((lama**2).mean())
y=out*1.0+lama*.40;y=np.stack([sar(y[:,c],6500,0,'low',1) for c in(0,1)],1);y=np.tanh(y/np.percentile(np.abs(y),99.9)*.8)
O=D+'/../overlay/musik/hutan.mp3';subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-26:TP=-6:LRA=11','-ar','44100','-b:a','112k',O],input=y.astype(np.float32).tobytes(),check=True);print(os.path.getsize(O)//1024,'KB')
