import cv2, numpy as np, sys
W,H=1080,1920
src=cv2.imread(sys.argv[1]); src=cv2.resize(src,(W,H),interpolation=cv2.INTER_LANCZOS4)
cx,cy,rw,rh=[float(v) for v in sys.argv[3].split(',')]; lx,ly=float(sys.argv[4])*W,float(sys.argv[5])*H
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# fokus: subjek tajam, sekeliling blur (kedalaman)
foc=np.exp(-(((xx-cx*W)/(rw*W))**2+((yy-cy*H)/(rh*H))**2)**2)[...,None]
blur=cv2.GaussianBlur(src,(0,0),7)
img=src.astype(np.float32)*foc+blur.astype(np.float32)*(1-foc)
# split-tone dark fantasy: bayangan teal, sorotan amber
lum=cv2.cvtColor(np.clip(img,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)/255
sh=(1-lum)[...,None]; hi=lum[...,None]
img=img*(0.78+0.22*foc) + sh*np.array([28,18,-6])*1.0 + hi*np.array([-12,6,22])
# cahaya lentera volumetrik + rim halus
d=np.hypot(xx-lx,yy-ly)
img+=(np.exp(-(d/260)**2)*120+np.exp(-d/900)*40)[...,None]*np.array([0.3,0.62,1.0])
rng=np.random.default_rng(7)
def fog(scale,sig,amp,y0,y1,seed):
    r=np.random.default_rng(seed); f=cv2.GaussianBlur(r.random((H//scale,W//scale)).astype(np.float32),(0,0),sig)
    f=(f-f.min())/(f.max()-f.min()); f=cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1)**2.2
    band=np.clip((yy-y0)/(y1-y0),0,1)
    return (f*band*amp)[...,None]*np.array([0.95,0.92,0.8])
img+=fog(30,2.2,70,300,1200,1)*(1-0.6*foc)
img+=fog(16,2.0,120,1250,1920,2)
# bara melayang (bokeh dekat + kecil jauh)
emb=np.zeros((H,W),np.float32)
for i in range(130):
    x=rng.uniform(0,W); y=rng.uniform(0,H*0.95); s=rng.choice([1.5,2,2.5,3,9,14],p=[.25,.25,.2,.15,.1,.05])
    cv2.circle(emb,(int(x),int(y)),int(s),float(rng.uniform(0.35,1)*(0.5 if s>5 else 1)),-1,cv2.LINE_AA)
emb=cv2.GaussianBlur(emb,(0,0),1.2)+cv2.GaussianBlur(emb,(0,0),6)*1.5
img+=emb[...,None]*np.array([55,150,255])
# vignette kuat + bingkai depan gelap
vig=1-0.72*np.clip(((xx-W*cx)/(W*0.75))**2+((yy-H*0.47)/(H*0.62))**2,0,1)**1.2
img*=vig[...,None]
img=np.clip(img,0,255).astype(np.uint8)
# kontras S-curve
x=np.arange(256)/255; lut=np.clip((x+0.18*np.sin(2*np.pi*x)*x*(1-x)*4/np.pi*0+ (x-0.5)*0.12*np.sin(np.pi*x))*255,0,255)
lut=np.clip(255*(1/(1+np.exp(-(x-0.5)*5.2))-0.069)/(0.931-0.069),0,255).astype(np.uint8)
img=cv2.addWeighted(img,0.55,cv2.LUT(img,lut),0.45,0)
g=rng.normal(0,6,(H,W)).astype(np.float32)
img=np.clip(img.astype(np.float32)+g[...,None],0,255).astype(np.uint8)
cv2.imwrite(sys.argv[2],img,[cv2.IMWRITE_JPEG_QUALITY,93])
