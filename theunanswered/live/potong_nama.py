# potong rekaman daftar nama: satu nama = satu bunyi di antara jeda panjang
import sys,json,subprocess,numpy as np
from potong_suara import muat,OUT
R=json.load(open('/tmp/w/rekam.json'));i=int(sys.argv[1]);x=muat(sys.argv[2:]);L=R[i]['l'];N=len(L)
n=240;e=np.sqrt(np.convolve(x**2,np.ones(720)/720,'same')[::n]+1e-12);q=e<max(np.percentile(e,95)*.04,.0018)
def ruas(g):
    S=[];a=None;last=-999
    for k,v in enumerate(~q):
        if v:
            if a is None: a=k
            elif k-last>g: S.append((a,last));a=k
            last=k
    if a is not None:S.append((a,last))
    return [s for s in S if s[1]-s[0]>=9]
ok=[g for g in range(8,120) if len(ruas(g))==N];print('batch',i,'%.0f dtk'%(len(x)/24000),'nama',N,'ambang cocok',(ok[0],ok[-1]) if ok else 'TIDAK ADA',[len(ruas(g)) for g in(12,20,30,45,60)])
if ok:
    S=ruas(ok[len(ok)//2]);d=[(b-a)/100 for a,b in S];print('  panjang',min(d),max(d),[(L[k]['t'],round(d[k],2)) for k in range(N) if d[k]>1.1 or d[k]<.22])
    r=[d[k]/(len(L[k]['t'])+2) for k in range(N)];print('  korelasi panjang nama vs bunyi %.2f'%np.corrcoef(d,[len(k['t']) for k in L])[0,1])
    for k,(a,b) in zip(L,S):
        y=x[max(0,a*n-900):b*n+2200].copy();y[:300]*=np.linspace(0,1,300);y[-900:]*=np.linspace(1,0,900)
        subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','24000','-ac','1','-i','-','-af','highpass=f=60,equalizer=f=140:t=q:w=1:g=2.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=160,aecho=0.9:0.5:55|95:0.10|0.06,volume=%.2fdB'%(-16.5-20*np.log10(np.sqrt((y[np.abs(y)>.01]**2).mean())+1e-6)),'-ar','44100','-ac','1','-b:a','64k',f"{OUT}/{k['h']}.mp3"],input=y.astype(np.float32).tobytes())
