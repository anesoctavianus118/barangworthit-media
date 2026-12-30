import cv2, numpy as np, subprocess, math
W,H,FPS,T=1080,1920,30,6.0
img=cv2.resize(cv2.imread('praproduksi/2026-12-29-1/aset_komik/lorong_bayangan.jpg'),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# pseudo-depth: tengah lorong jauh, tepi dekat -> parallax
depth=np.clip(np.hypot((xx-W*0.45)/W,(yy-H*0.42)/H)*2.2,0,1)
lx,ly=int(0.33*W),int(0.38*H)
glow=np.exp(-((xx-lx)**2+(yy-ly)**2)/(2*110**2))[...,None]
rng=np.random.default_rng(3)
fog=cv2.GaussianBlur(rng.random((H//8,W//4)).astype(np.float32),(0,0),6); fog=cv2.resize(fog,(W*2,H))
emb=[(rng.uniform(0,W),rng.uniform(H*0.3,H),rng.uniform(20,60),rng.uniform(0,6)) for _ in range(60)]
# sosok bayangan: area gelap di ujung lorong (sekitar x .5, y .45)
fx,fy=int(0.5*W),int(0.47*H)
fig=np.exp(-(((xx-fx)/95)**2+((yy-fy)/230)**2))[...,None]
def px(im,b=4):
    s=cv2.resize(im,(W//b,H//b),interpolation=cv2.INTER_AREA); return cv2.resize(s,(W,H),interpolation=cv2.INTER_NEAREST)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','demo/demo_animasi.mp4'],stdin=subprocess.PIPE)
for i in range(int(T*FPS)):
    t=i/FPS; u=t/T
    z=1.0+0.10*u                       # dorong kamera masuk lorong
    sway=6*math.sin(t*0.9)
    mx=(xx-W/2)/z+W/2+sway*(1-depth)*0.0+sway*depth*1.6
    my=(yy-H/2)/z+H/2+3*math.sin(t*0.7)*depth
    fr=cv2.remap(img,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    fl=0.85+0.15*math.sin(t*23)*math.sin(t*7.3)+(0.0 if rng.random()>0.04 else -0.35)  # api lentera berkedip
    fr=fr*(0.88+0.12*fl)+glow*np.array([40,140,255],np.float32)*0.55*fl
    # sosok mendekat lalu hilang
    a=np.clip(math.sin(min(1,t/4.5)*math.pi),0,1)
    fr=fr*(1-fig*0.6*a)
    fo=fog[:, int((t*40)%W):int((t*40)%W)+W][..., None]
    fr=fr*(1-0.18*fo)+np.array([90,85,60],np.float32)*0.25*fo
    fr=np.clip(fr,0,255).astype(np.uint8)
    for (ex,ey,sp,ph) in emb:
        y=int((ey-sp*t*3)%H); x=int(ex+12*math.sin(t*2+ph))
        cv2.circle(fr,(x,y),2,(80,170,255),-1,cv2.LINE_AA)
    if 2.6<t<3.0:  # siluet melintas cepat
        k=(t-2.6)/0.4; sx=int(-200+(W+400)*k)
        cv2.ellipse(fr,(sx,int(H*0.55)),(60,170),0,0,360,(10,12,14),-1,cv2.LINE_AA)
    fr=px(fr,4)
    p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait()
