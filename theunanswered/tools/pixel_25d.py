import cv2, numpy as np, sys
W,H=1080,1920
src=cv2.imread(sys.argv[1]); src=cv2.resize(src,(W,H),interpolation=cv2.INTER_AREA)
mode=sys.argv[3]
px=4 if len(sys.argv)<5 else int(sys.argv[4])
small=cv2.resize(src,(W//px,H//px),interpolation=cv2.INTER_AREA).astype(np.float32)
# palet gothic: hitam, navy, teal, abu, amber, oranye, merah tua, krem
pal=np.array([[8,6,10],[30,20,18],[48,36,26],[70,62,40],[96,92,70],[60,80,96],[40,60,140],[30,110,210],[60,170,250],[150,220,255],[30,30,120],[40,40,175],[150,170,190],[200,215,225]],np.float32)
if mode=='red':
    g=cv2.cvtColor(small.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
    h,w=g.shape; yy,xx=np.mgrid[0:h,0:w]
    bg=np.dstack([20+30*(1-yy/h),20+20*(1-yy/h),150+80*(1-yy/h)])  # merah
    sil=(g<70).astype(np.float32)
    flame=(g>170).astype(np.float32)
    small=bg*(1-sil[...,None])+np.array([8,6,10])*sil[...,None]
    small=small*(1-flame[...,None])+np.array([120,220,255])*flame[...,None]
# kontras + kuantisasi dengan dithering ringan
small=np.clip((small-128)*1.15+128,0,255)
h,w=small.shape[:2]
bay=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]],np.float32)/16-0.5
small=small+np.tile(bay,(h//4+1,w//4+1))[:h,:w,None]*18
d=((small[:,:,None,:]-pal[None,None])**2).sum(-1); q=pal[d.argmin(-1)].astype(np.uint8)
big=cv2.resize(q,(W,H),interpolation=cv2.INTER_NEAREST)
# HD-2D: bloom + tilt-shift + bara piksel
bright=cv2.threshold(cv2.cvtColor(big,cv2.COLOR_BGR2GRAY),170,255,cv2.THRESH_TOZERO)[1]
bl=cv2.GaussianBlur(cv2.resize(cv2.bitwise_and(big,big,mask=bright),(W//4,H//4)),(0,0),8)
big=cv2.add(big,cv2.resize(bl,(W,H)))
yy=np.mgrid[0:H,0:W][0].astype(np.float32)
t=np.clip(np.abs(yy-H*0.45)/(H*0.45),0,1)[...,None]**2
big=(big*(1-t*0.6)+cv2.GaussianBlur(big,(0,0),6)*(t*0.6)).astype(np.uint8)
rng=np.random.default_rng(5)
for i in range(70):
    x=int(rng.uniform(0,W)//px*px); y=int(rng.uniform(0,H)//px*px); s=px*int(rng.choice([1,1,2]))
    c=(60,170,255) if mode!='red' else (150,230,255)
    cv2.rectangle(big,(x,y),(x+s,y+s),c,-1)
vig=1-0.55*np.clip(((np.mgrid[0:H,0:W][1]-W/2)/(W*0.75))**2+((yy-H*0.45)/(H*0.62))**2,0,1)
big=(big*vig[...,None]).astype(np.uint8)
cv2.imwrite(sys.argv[2],big,[cv2.IMWRITE_JPEG_QUALITY,94])
