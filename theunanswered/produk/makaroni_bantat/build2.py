import cv2, numpy as np, subprocess, sys, math
sys.path.insert(0,'/home/claude/barangworthit-media/theunanswered/tools')
from PIL import Image, ImageDraw, ImageFont
from logo_anim import Watermark
import sfx_lib as S
from scipy.io import wavfile
W,H,FPS=1080,1920,30
FA='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
import glob; FA=(glob.glob('/usr/share/fonts/**/Anton*.ttf',recursive=True) or [FA])[0]
FM=(glob.glob('/usr/share/fonts/**/Montserrat*Bold*.ttf',recursive=True) or glob.glob('/usr/share/fonts/**/*Bold*.ttf',recursive=True))[0]
imgs=[cv2.resize(cv2.imread(f),(int(W*1.12),int(H*1.12)),interpolation=cv2.INTER_LANCZOS4) for f in ['p1.jpg','p2.jpg','p3.jpg']]
SH=[(0,5.0,0,'push'),(5.0,10.0,1,'up'),(10.0,15.0,2,'pull')]; END=15.0; TOT=17.5
def cam(im,u,mode):
    e=u*u*(3-2*u)
    z={'push':1.0+0.10*e,'pull':1.10-0.08*e,'up':1.04+0.04*e}[mode]
    dy={'push':0,'pull':0,'up':-40*e}[mode]
    h,w=im.shape[:2]; cx,cy=w/2,h/2+dy
    M=np.float32([[z,0,W/2-cx*z],[0,z,H/2-cy*z]])
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def txt(s,size,fill,stroke=8,font=FA,pad=20):
    f=ImageFont.truetype(font,size); d=ImageDraw.Draw(Image.new('L',(1,1))); l,t,r,b=d.textbbox((0,0),s,font=f,stroke_width=stroke)
    im=Image.new('RGBA',(r-l+pad*2,b-t+pad*2),(0,0,0,0)); ImageDraw.Draw(im).text((pad-l,pad-t),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0,255))
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGBA2BGRA)
def badge(s,size,bg,fg,font=FA):
    f=ImageFont.truetype(font,size); d=ImageDraw.Draw(Image.new('L',(1,1))); l,t,r,b=d.textbbox((0,0),s,font=f)
    w,h=r-l+70,b-t+44; im=Image.new('RGBA',(w+12,h+12),(0,0,0,0)); dd=ImageDraw.Draw(im)
    dd.rounded_rectangle((6,8,w+6,h+8),radius=h//2,fill=(0,0,0,140)); dd.rounded_rectangle((0,0,w,h),radius=h//2,fill=bg)
    dd.text((35-l,22-t),s,font=f,fill=fg); return cv2.cvtColor(np.array(im),cv2.COLOR_RGBA2BGRA)
def paste(dst,src,x,y,a=1.0,sc=1.0):
    if sc!=1.0: src=cv2.resize(src,None,fx=sc,fy=sc)
    h,w=src.shape[:2]; x=int(x-w/2) if x=='c' else int(x); 
    if isinstance(x,str): pass
    x0,y0=max(0,x),max(0,int(y)); x1,y1=min(W,x+w),min(H,int(y)+h)
    if x1<=x0 or y1<=y0: return
    s=src[y0-int(y):y1-int(y),x0-x:x1-x]; al=s[...,3:4].astype(np.float32)/255*a
    dst[y0:y1,x0:x1]=(dst[y0:y1,x0:x1]*(1-al)+s[...,:3]*al).astype(np.uint8)
def cx(src,sc=1.0): return int(W/2-src.shape[1]*sc/2)
T1=txt('SUKA NGEMIL MALAM?',104,(255,255,255,255)); T1b=txt('COBAIN INI!',150,(255,196,40,255))
T2=txt('SEKILO, PUAS',110,(255,255,255,255)); T2b=txt('BUAT NONTON BARENG',84,(255,196,40,255))
T3=txt('RENYAH • GURIH • PEDAS',78,(255,255,255,255))
B_hot=badge('🔥 TERLARIS',56,(220,40,40,255),(255,255,255,255),FM); B_hot=badge('TERLARIS',60,(220,40,40,255),(255,255,255,255))
PRICE=badge('Rp37.900',96,(255,196,40,255),(20,10,0,255))
CTA1=txt('KLIK KERANJANG KUNING',96,(255,255,255,255)); CTA2=txt('DI BAWAH  ⬇',110,(255,196,40,255))
CTA2=txt('SEBELUM HABIS!',120,(255,196,40,255))
WM=Watermark(300)
import pickle
SPR=pickle.load(open('sprites.pkl','rb'))
prng=np.random.default_rng(11)
class P:
    def __init__(s,t0,x,y,vx,vy,size,depth,g=900.0):
        s.t0=t0;s.x=x;s.y=y;s.vx=vx;s.vy=vy;s.g=g;s.d=depth
        k,img=SPR[prng.integers(len(SPR))]; s.img=img; s.sz=size
        s.rot0=prng.uniform(0,360); s.vr=prng.uniform(-400,400)
def burst(t0,x,y,n,sp,up=True,size=(70,150),g=900):
    out=[]
    for _ in range(n):
        a=prng.uniform(-np.pi,0) if up else prng.uniform(0,2*np.pi); v=prng.uniform(sp*0.4,sp)
        out.append(P(t0,x,y,np.cos(a)*v,np.sin(a)*v,prng.uniform(*size),prng.uniform(0.6,1.4),g))
    return out
PS=[]
PS+=burst(0.0,W/2,H*0.55,40,2200,up=False,size=(60,160),g=500)       # hook ledakan
PS+=burst(1.5,W*0.5,H*0.3,18,1300,up=False,size=(50,120),g=400)
for k in range(0,6): PS+=burst(5.0+k*0.55,W*0.5,H*0.32,10,1700,up=True,size=(60,150),g=1800)  # menyembur dari bungkus
for k in range(14): PS.append(P(10.0+k*0.3,prng.uniform(W*0.3,W*0.7),-150,prng.uniform(-60,60),prng.uniform(200,500),prng.uniform(70,140),1.0,1500))  # jatuh ke mangkuk
for k in range(6): PS+=burst(10.2+k*0.8,W*0.5,H*0.72,6,900,up=True,size=(50,100),g=1600)
def draw_particles(fr,t):
    for p in PS:
        dt=t-p.t0
        if dt<0 or dt>3.0: continue
        x=p.x+p.vx*dt; y=p.y+p.vy*dt+0.5*p.g*dt*dt
        if y>H+200 or x<-200 or x>W+200: continue
        sz=p.sz*p.d; ang=p.rot0+p.vr*dt
        im=p.img; h,w=im.shape[:2]; sc=sz/max(h,w)
        M=cv2.getRotationMatrix2D((w/2,h/2),ang,sc); dim=int(sz*1.5)+4
        M[0,2]+=dim/2-w/2; M[1,2]+=dim/2-h/2
        r=cv2.warpAffine(im,M,(dim,dim),flags=cv2.INTER_LINEAR)
        sp=np.hypot(p.vx,p.vy+p.g*dt)
        if sp>900:  # motion blur arah gerak
            kl=int(min(25,sp/120))|1; ker=np.zeros((kl,kl),np.float32)
            vx,vy=p.vx,p.vy+p.g*dt; nn=np.hypot(vx,vy)+1e-6
            for q in range(kl):
                c=q-kl//2; xi=int(kl//2+c*vx/nn); yi=int(kl//2+c*vy/nn)
                if 0<=xi<kl and 0<=yi<kl: ker[yi,xi]=1
            ker/=ker.sum(); r=cv2.filter2D(r,-1,ker)
        if p.d<0.8: r=cv2.GaussianBlur(r,(0,0),2.5)
        if p.d>1.3: r=cv2.GaussianBlur(r,(0,0),3.5)
        paste(fr,r,int(x-dim/2),int(y-dim/2),min(1,(3.0-dt)/0.4))
rng=np.random.default_rng(3); spk=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(0,6.28),rng.uniform(1.5,3.5)) for _ in range(40)]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','/tmp/mk_v.mp4'],stdin=subprocess.PIPE)
N=int(TOT*FPS); last=None
ease=lambda x: (lambda y:y*y*(3-2*y))(min(1,max(0,x)))
for i in range(N):
    t=i/FPS
    if t<END:
        k=[j for j,(a,b,_,_) in enumerate(SH) if a<=t<b][0]; a,b,ix,m=SH[k]; u=(t-a)/(b-a)
        fr=cam(imgs[ix],u,m)
        if k>0 and t-a<0.25:  # transisi zoom-blur kilat
            prev=cam(imgs[SH[k-1][2]],1.0,SH[k-1][3]); al=1-(t-a)/0.25
            fr=cv2.addWeighted(fr,1-al,prev,al,0); fr=cv2.addWeighted(fr,1,np.full_like(fr,255),0.25*al,0)
        # kilau berkelip
        for (x,y,ph,s) in spk:
            bb=max(0,math.sin(t*4+ph)); 
            if bb>0.7: cv2.circle(fr,(int(x),int(y)),int(s*bb),(200,240,255),-1,cv2.LINE_AA)
        draw_particles(fr,t)
        last=fr.copy()
        if k==0:
            pop=1+0.25*max(0,1-t/0.2); paste(fr,T1,cx(T1,pop),150,ease(t/0.15),pop); 
            if t>0.4: pop2=1+0.25*max(0,1-(t-0.4)/0.2); paste(fr,T1b,cx(T1b,pop2),300,ease((t-0.4)/0.15),pop2)
            if t>1.2: paste(fr,B_hot,W-B_hot.shape[1]-40,560,ease((t-1.2)/0.2))
        if k==1:
            tt=t-a; paste(fr,T2,cx(T2),150,ease(tt/0.15)); 
            if tt>0.3: paste(fr,T2b,cx(T2b),300,ease((tt-0.3)/0.15))
            if tt>1.0: sc=1+0.08*math.sin(tt*6); paste(fr,PRICE,cx(PRICE,sc),1560,ease((tt-1.0)/0.2),sc)
        if k==2:
            tt=t-a; paste(fr,T3,cx(T3),180,ease(tt/0.2))
            sc=1+0.08*math.sin(tt*6); paste(fr,PRICE,cx(PRICE,sc),1560,1.0,sc)
        WM.paste(fr,t,y=60)
    else:
        tt=t-END; dim=ease(tt/0.3)*0.6
        fr=cv2.addWeighted(last,1-dim,np.zeros_like(last),dim,0)
        pop=1+0.2*max(0,1-tt/0.2)
        paste(fr,CTA1,cx(CTA1,pop),700,ease(tt/0.15),pop); paste(fr,CTA2,cx(CTA2),860,ease((tt-0.2)/0.15))
        # panah memantul
        y0=int(1120+30*abs(math.sin(tt*6)))
        pts=np.array([[W//2-90,y0],[W//2+90,y0],[W//2,y0+120]],np.int32); cv2.fillPoly(fr,[pts],(40,196,255),cv2.LINE_AA)
        paste(fr,PRICE,cx(PRICE),1320,ease((tt-0.3)/0.2))
    p.stdin.write(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB).tobytes())
p.stdin.close(); p.wait()
# audio: beat 120bpm + whoosh transisi + hit
sr=44100; n=int(TOT*sr); a=np.zeros(n); tt=np.arange(n)/sr
bpm=120; beat=60/bpm
for kb in range(int(TOT/beat)):
    t0=kb*beat; s=int(t0*sr); L=int(0.25*sr)
    if s+L>n: break
    e=np.exp(-np.arange(L)/sr*18); a[s:s+L]+=0.6*np.sin(2*np.pi*(55+70*np.exp(-np.arange(L)/sr*30))*np.arange(L)/sr)*e
    if kb%2==1:
        h=np.random.default_rng(kb).normal(0,1,int(0.12*sr))*np.exp(-np.arange(int(0.12*sr))/sr*25)*0.18; a[s:s+len(h)]+=h
    hh=int((t0+beat/2)*sr); 
    if hh+2000<n: a[hh:hh+2000]+=np.random.default_rng(kb+99).normal(0,1,2000)*np.exp(-np.arange(2000)/300)*0.08
bass=0.12*np.sin(2*np.pi*55*tt)*(0.5+0.5*np.sign(np.sin(2*np.pi*tt/beat))); a+=bass*(tt<END)
for tw in [0.0,5.0,10.0,15.0]: S.place(a,'api_whoosh',max(0,tw-0.15),gain=-8,fade=0.01)
a=a/np.abs(a).max()*0.5
vr,vo=wavfile.read('vo.wav'); vo=vo.astype(np.float32)/32768
import scipy.signal as ss; vo=ss.resample_poly(vo,441,240)
st0=int(0.25*sr); vo=vo[:n-st0]
env=np.zeros(n); env[st0:st0+len(vo)]=np.abs(vo); env=np.convolve(env,np.ones(4410)/4410,'same'); duck=1-0.6*np.clip(env*12,0,1)
a=a*duck; a[st0:st0+len(vo)]+=vo/np.abs(vo).max()*0.95
a=a/np.abs(a).max()*0.9; wavfile.write('/tmp/mk_a.wav',sr,(a*32767).astype(np.int16))
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/mk_v.mp4','-i','/tmp/mk_a.wav','-af','loudnorm=I=-14:TP=-1.5','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',sys.argv[1]],check=True)
print('ok')
