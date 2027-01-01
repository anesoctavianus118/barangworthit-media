# Rekaman ucapan ADU KEKUATAN. Suara AI: Supertonic 3 (Open RAIL-M / kode MIT). Keluaran: overlay/ku/v/<kunci>.mp3 + ku/suara.js (durasi)
import json,subprocess,os,sys,numpy as np,re
from scipy.signal import fftconvolve,butter,sosfilt
O='/home/claude/barangworthit-media/theunanswered/live/overlay/';V=O+'ku/v/';os.makedirs(V,exist_ok=True);SR=44100;TMP='/tmp/w/tts/o';os.makedirs(TMP,exist_ok=True)
js=subprocess.run(['node','--input-type=module','-e',f"import{{DAFTAR}}from'{O}ku/daftar.js';import{{N,TKS}}from'{O}ku/naskah.js';globalThis.window={{}};await import('{O}config.js');console.log(JSON.stringify({{D:DAFTAR.map(d=>[d.n,d.j,d.t]),N,TKS,nm:window.CFG.NAMA_SUARA}}))"],capture_output=True,text=True);J=json.loads(js.stdout)
def kunci(s):
    h=5381
    for c in s:h=((h*33)^ord(c))&0xffffffff
    a='';
    while h:h,r=divmod(h,36);a='0123456789abcdefghijklmnopqrstuvwxyz'[r]+a
    return a or '0'
def besar(s):return s.capitalize()
L=[]  # kunci, teks, suara, laju, gaya
for g,a in J['N'].items():
    for s in a:
        t=re.sub(r'^\{n\},? *','',s);t=t[0].upper()+t[1:] if '{n}' not in t else t
        if '{n}' in t:t=t.replace(' {n}','').replace('untuk!','telah tiba!').replace('Hidup!','Hidup raja baru!')
        L.append((g[:2]+':'+s,t,1 if g[:2]=='k_' else 7,.95 if g[:2]=='k_' else .84,'kunang' if g[:2]=='k_' else 'penjaga'))
for i,s in enumerate(J['TKS']):L.append(('tk:%d'%i,s,6,.60,'langit%d'%[0,1,2,2,3,4][i]))
for n,j,t in J['D']:L.append(('kk:'+n,besar(n)+'!',6,.58,'langit%d'%[0,1,2,2,3,4][t]));L.append(('jr:'+j,besar(j)+'!',6,.64,'langit%d'%[0,1,2,2,3,3][t]))
for n in dict.fromkeys(J['nm']):L.append(('nm:'+n.lower(),n+'!',7,.80,'penjaga'))
def dasar(k,t,sid,sp,lg='id'):
    f=f'{TMP}/{kunci(k+t+str(sid)+str(sp))}.wav'
    if not os.path.exists(f):
        if t.startswith('God of'):os.environ['LG']='en'
        subprocess.run(['/tmp/w/tts/ucap.sh',str(sid),str(sp),f,t],capture_output=True);os.environ.pop('LG',None)
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,'f4');e=np.abs(y)>.012;i=np.argmax(e);j=len(y)-np.argmax(e[::-1]);return y[max(0,i-400):j+2500]
def nada(y,st):  # geser nada tanpa ubah tempo
    r=2**(st/12);p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'asetrate={int(SR*r)},aresample={SR},atempo={1/r:.5f}','-f','f32le','-'],input=y.astype('f4').tobytes(),capture_output=True).stdout;return np.frombuffer(p,'f4')
R=np.random.default_rng(4)
def ruang(y,d,w,pre=.02):
    n=int(d*2.2*SR);ir=R.standard_normal((n,2))*np.exp(-np.arange(n)/SR/d*2.2)[:,None];so=butter(2,[220,5200],'band',fs=SR,output='sos');ir=sosfilt(so,ir,axis=0);ir/=np.sqrt((ir**2).sum(0));z=np.zeros((len(y)+n,2));z[:len(y)]=y[:,None];q=int(pre*SR);g=np.stack([fftconvolve(y,ir[:,c]) for c in(0,1)],1);h=min(len(g),len(z)-q);z[q:q+h]+=w*g[:h];return z[:len(y)+int(min(d*1.1,2.2)*SR)]
def sat(y,k):return np.tanh(y*k)/np.tanh(k)
def olah(y,g):
    y=y/np.abs(y).max()
    if g=='kunang':return ruang(nada(y,4.2),.35,.10)
    if g=='penjaga':b=sosfilt(butter(2,170,'low',fs=SR,output='sos'),y);return ruang(sat(y+.35*b,1.4),.5,.12)
    t=int(g[-1]);d=nada(y,[0,-.5,-1.2,-1.8,-2.4][t]);z=sat(d,1.3)
    if t>=2:  # suara langit: lapisan oktaf bawah, gandaan, gema luas
        o=nada(y,-12);n=max(len(o),len(d))+2000;z=np.zeros(n);z[:len(d)]+=d;z[:len(o)]+=.20*o;q=nada(y,[0,0,-1.5,-2.2,-2.9][t]);z[500:500+len(q)]+=.22*q[:n-500]
        z=sat(z/np.abs(z).max(),1.5)
    return ruang(z,[.5,.6,1.3,2.0,3.0][t],[.08,.10,.15,.20,.26][t],.06)
def jadi(a):
    k,t,sid,sp,g=a;f=V+kunci(k)+'.mp3';y=dasar(k,t,sid,sp);z=olah(y,g);z=z/np.abs(z).max();m=np.sqrt((z[np.abs(z).max(1)>.05]**2).mean());z=np.tanh(z*min(4,.24/m))*.93;q=int(.25*SR);z[-q:]*=np.linspace(1,0,q)[:,None]
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-b:a','96k',f],input=z.astype('f4').tobytes(),check=True)
    return kunci(k),round(len(y)/SR,2)
if __name__=='__main__':
    from multiprocessing import Pool
    A=L if len(sys.argv)<2 else [x for x in L if re.search(sys.argv[1],x[0])]
    if os.environ.get('BARU'):old=json.loads(open(O+'ku/suara.js').read().split('=',1)[1].rstrip(';\n'));A=[x for x in A if kunci(x[0]) not in old or x[0].startswith('tk:')]
    print(len(A),flush=True)
    with Pool(2) as p:r=dict(p.imap_unordered(jadi,A))
    f=O+'ku/suara.js';old={}
    if os.path.exists(f):old=json.loads(open(f).read().split('=',1)[1].rstrip(';\n'))
    old.update(r);open(f,'w').write('export const SUARA='+json.dumps(old,separators=(',',':'))+';\n');print(len(r),'rekaman')
