# hasil rekam (paket opus base64) -> wav -> potong per kalimat memakai jeda terpanjang -> mp3 overlay/suara/<hash>.mp3
import sys,re,json,base64,struct,subprocess,numpy as np,os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'overlay/suara'); os.makedirs(OUT,exist_ok=True)
T=[]
for i in range(256):
    r=i<<24
    for _ in range(8): r=((r<<1)^0x04c11db7)&0xffffffff if r&0x80000000 else (r<<1)&0xffffffff
    T.append(r)
def crc(b):
    c=0
    for x in b: c=((c<<8)&0xffffffff)^T[(c>>24)^x]
    return c
def page(pk,gp,seq,fl):
    seg=b''.join(bytes([255]*(len(p)//255)+[len(p)%255]) for p in pk); body=b''.join(pk)
    h=b'OggS'+struct.pack('<BBqIII',0,fl,gp,1,seq,0)+bytes([len(seg)])+seg
    c=crc(h+body); return h[:22]+struct.pack('<I',c)+h[26:]+body
def muat(f):
    b=base64.b64decode(''.join(re.search(r'B64S([A-Za-z0-9+/=]*)B64E',open(z).read()).group(1) for z in f)); P=[];k=0
    while k<len(b): n=b[k]<<8|b[k+1]; P.append(b[k+2:k+2+n]); k+=2+n
    o=page([b'OpusHead'+struct.pack('<BBHIhB',1,1,312,24000,0,0)],0,0,2)+page([b'OpusTags'+struct.pack('<I',2)+b'tu'+struct.pack('<I',0)],0,1,0)
    g=0
    for q in range(0,len(P),40): g+=960*len(P[q:q+40]); o+=page(P[q:q+40],g,2+q//40,4 if q+40>=len(P) else 0)
    open('/tmp/w/x.ogg','wb').write(o); return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/tmp/w/x.ogg','-f','s16le','-ac','1','-ar','24000','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
def potong(x,L):
    n=240; e=np.sqrt(np.convolve(x**2,np.ones(720)/720,'same')[::n]+1e-12); th=max(np.percentile(e,95)*.035,.0018); q=e<th
    J=[];i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if i>20 and j<len(q)-5 and j-i>=9: J.append((j-i,i,j))
            i=j
        else: i+=1
    # satuan = kalimat; tiap kalimat dicocokkan ke bunyi di antara jeda (tanpa menghitung diam), akhir paragraf harus jeda panjang
    U=[];A=[]
    for t in L:
        p=[k for k in re.split(r'(?<=[.!?…:])\s+',t) if len(re.sub(r'\W','',k))]; U+=p; A+=[0]*(len(p)-1)+[1]
    N=len(U); ln=np.array([len(t)+5 for t in U],float); M=len(J)+2
    a0=np.where(~q)[0][0]; z0=np.where(~q)[0][-1]+1; ms=[a0]+[k[2] for k in J]+[z0]; ak=[a0]+[k[1] for k in J]+[z0]; W=[0]+[k[0] for k in J]+[0]
    cs=np.concatenate([[0],np.cumsum(~q)]); r=cs[z0]/ln.sum()
    D=np.full((N+1,M),1e18);B=np.zeros((N+1,M),int);D[0,0]=0
    for a in range(1,N+1):
        for b in range(a,M):
            c=0 if b==M-1 else (max(0,75-W[b])/7. -min(W[b],170)/40. if A[a-1] else max(0,25-W[b])/9.+max(0,W[b]-85)/16.)
            for p in range(max(a-1,b-9),b):
                if D[a-1,p]>=1e18: continue
                v=D[a-1,p]+16*np.log(max(cs[ak[b]]-cs[ms[p]],3)/(r*ln[a-1]))**2+c
                if v<D[a,b]: D[a,b]=v;B[a,b]=p
    b=M-1;I=[b]
    for a in range(N,0,-1): b=B[a,b]; I.append(b)
    I=I[::-1]; S=[];st=0;V=[]
    for a in range(N):
        if A[a]:
            S.append((ms[I[st]]*n-1400,ak[I[a+1]]*n+3200)); st=a+1
            if a<N-1: V.append(W[I[a+1]])
    dv=[np.log((cs[ak[I[a+1]]]-cs[ms[I[a]]])/(r*ln[a])) for a in range(N)]
    print('  penyimpangan tempo per kalimat: maks %.2f'%max(map(abs,dv)),[(U[a][:28],round(float(dv[a]),2)) for a in range(N) if abs(dv[a])>.42])
    return S,V,J
if __name__=='__main__':
    R=json.load(open('/tmp/w/rekam.json'));i=int(sys.argv[1]);x=muat(sys.argv[2:]);L=R[i]['l'];S,W,J=potong(x,[k['t'] for k in L])
    print('batch',i,'%.0f dtk'%(len(x)/24000),'potongan',len(S),'jeda terpilih min',min(W)*10 if W else 0,'ms | jeda lain terpanjang',sorted([k[0]*10 for k in J if k[0] not in W])[-3:])
    for k,(a,b) in zip(L,S):
        y=x[max(a,0):b].copy(); f=min(400,len(y)//4); y[:f]*=np.linspace(0,1,f); y[-1200:]*=np.linspace(1,0,1200) if len(y)>1200 else 1
        p=subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','24000','-ac','1','-i','-','-af','highpass=f=60,silenceremove=stop_periods=-1:stop_duration=0.55:stop_threshold=-42dB,equalizer=f=140:t=q:w=1:g=2.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=160,aecho=0.9:0.5:55|95:0.10|0.06,loudnorm=I=-16:TP=-1.5:LRA=9','-ar','44100','-ac','1','-b:a','64k',f"{OUT}/{k['h']}.mp3"],input=y.astype(np.float32).tobytes())
        print('  %5.1fs %4.1f hr/dtk %s'%(len(y)/24000,len(k['t'])/(len(y)/24000),k['t'][:60]))
