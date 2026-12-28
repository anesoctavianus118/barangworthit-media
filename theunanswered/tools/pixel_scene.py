import numpy as np, cv2, sys
w,h=216,384; S=5
rng=np.random.default_rng(1)
K=float(sys.argv[2]); PX=int(sys.argv[3]); PY=int(sys.argv[4]); RED=sys.argv[5]=='red'
img=np.zeros((h,w,3),np.float32)
yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
# langit: navy -> teal kelam, sedikit merah dekat bulan
top=np.array([22,10,8]); mid=np.array([60,42,20]); 
t=(yy/h)[...,None]; img=top*(1-t)+mid*t
mx,my,mr=150,70,26
d=np.hypot(xx-mx,yy-my)
img+=np.clip(1-d/140,0,1)[...,None]**2*(np.array([10,15,120]) if RED else np.array([20,30,90]))
moon=(d<mr); img[moon]=np.array([60,70,190]) if RED else np.array([150,190,225])
# kawah bulan
for cx,cy,r in [(142,62,5),(158,78,4),(150,85,3),(160,60,3)]:
    img[np.hypot(xx-cx,yy-cy)<r]=np.array([45,50,150]) if RED else np.array([120,160,200])
# bintang
for i in range(60):
    x,y=rng.integers(0,w),rng.integers(0,int(h*0.45))
    if not moon[y,x]: img[y,x]=np.array([160,180,200])*rng.uniform(.4,1)
def ridge(base,amp,freq,col,seed,rough=1.0):
    r=np.random.default_rng(seed); ph=r.uniform(0,6.3,4)
    xs=np.arange(w)
    y=base+amp*(np.sin(xs*freq+ph[0])*0.6+np.sin(xs*freq*2.3+ph[1])*0.3*rough+np.sin(xs*freq*5.1+ph[2])*0.1*rough)
    for x in xs: img[int(y[x]):,x]=col
ridge(200,18,0.03,np.array([48,36,22]),3)          # bukit jauh
ridge(230,10,0.05,np.array([36,26,16]),4)
# pepohonan/bambu tengah
for i in range(26):
    x=int(rng.uniform(-10,w+10)); top_=int(rng.uniform(150,215)); col=np.array([20,14,10])
    th=int(rng.uniform(2,4)); img[top_:,max(0,x):max(0,x+th)]=col
    for k in range(int(rng.uniform(3,7))):
        ly=top_+int(rng.uniform(0,40)); ln=int(rng.uniform(6,16)); dx=1 if rng.random()<.5 else -1
        for j in range(ln):
            xx_=x+dx*j; yy_=ly+j//3
            if 0<=xx_<w: img[yy_:yy_+2,xx_]=col
# rumah joglo tua dengan jendela menyala
hx,hy=40,232
img[hy:hy+40,hx:hx+70]=np.array([18,12,9])
for j in range(22): img[hy-j:hy-j+1,hx-8+j*2:hx+78-j*2]=np.array([16,11,8])   # atap
win=[(hx+14,hy+12),(hx+46,hy+12)]
for wx,wy in win: img[wy:wy+10,wx:wx+8]=np.array([40,140,230])
img[hy+10:hy+40,hx+30:hx+40]=np.array([10,8,6])   # pintu
# tanah
img[300:,:]=np.array([26,20,14])
# jalan setapak bercahaya
for y in range(300,h):
    half=int(8+(y-300)*0.55); cx=108+int((y-300)*0.1)
    img[y,max(0,cx-half):min(w,cx+half)]=np.array([40,34,24])
# SANG PENJAGA sprite (tinggi ±78 px) di jalan
px_,py_=PX,PY
def R(x0,y0,x1,y1,c):
    img[py_+int(round(y0*K)):py_+int(round(y1*K)),px_+int(round(x0*K)):px_+int(round(x1*K))]=c
coat=np.array([28,22,20]); coat2=np.array([40,32,28]); scarf=np.array([30,30,150]); scarf2=np.array([20,20,110])
glove=np.array([14,12,12]); brass=np.array([40,130,180]); flame=np.array([90,200,255]); flame2=np.array([150,235,255])
R(-9,24,10,66,coat)        # mantel
R(-11,40,-8,66,coat2); R(8,40,11,66,coat2)
R(-12,26,-9,48,coat); R(9,26,12,48,coat)   # lengan
R(-13,48,-9,52,glove); R(9,48,13,52,glove)
R(-6,66,-2,76,np.array([12,10,10])); R(2,66,6,76,np.array([12,10,10]))  # kaki
R(-3,24,3,40,np.array([60,58,56]))  # kemeja/rompi
R(-1,24,1,38,np.array([14,12,12]))  # dasi
R(-1,33,2,36,brass)        # liontin ?
R(-7,20,8,25,scarf); R(4,24,8,46,scarf); R(5,40,8,46,scarf2)   # syal
# kepala lentera
R(-6,2,7,4,brass); R(-1,-1,2,2,brass)      # tutup + gantungan
R(-6,4,7,18,np.array([30,70,110]))          # kaca
R(-5,5,6,17,np.array([50,140,220]))
R(-2,8,3,16,flame); R(-1,10,2,15,flame2)
R(-6,18,7,20,brass)
sp=np.zeros((h,w),np.uint8)
x0,x1=px_+int(-13*K),px_+int(13*K); y0,y1=py_+int(20*K),py_+int(76*K)
reg=img[y0:y1,x0:x1]; m=(reg.sum(-1)<120).astype(np.uint8)
er=cv2.erode(m,np.ones((3,3),np.uint8)); edge=(m-er).astype(bool)
reg[edge]=reg[edge]*0.4+np.array([40,110,200])*0.6
img=np.clip(img,0,255).astype(np.uint8)
big=cv2.resize(img,(w*S,h*S),interpolation=cv2.INTER_NEAREST)
# cahaya: bloom lentera, jendela, bulan
gl=np.zeros((h*S,w*S),np.float32)
for (gx,gy,r,s) in [(px_,py_+11*K,1,1.0)]+[(wx+4,wy+5,1,0.5) for wx,wy in win]+[(mx,my,1,0.35)]:
    gl+=s*np.exp(-((np.mgrid[0:h*S,0:w*S][1]-gx*S)**2+(np.mgrid[0:h*S,0:w*S][0]-gy*S)**2)/(2*(60*S/5)**2))
big=np.clip(big.astype(np.float32)+gl[...,None]*np.array([40,120,230]),0,255)
# kabut (piksel kasar) di lapis bawah
f=cv2.GaussianBlur(rng.random((h//6,w//6)).astype(np.float32),(0,0),1.5); f=(f-f.min())/(f.max()-f.min())
f=cv2.resize(f,(w,h),interpolation=cv2.INTER_NEAREST); band=np.clip((yy-230)/120,0,1)*np.clip((360-yy)/60,0,1)
fog=cv2.resize((f*band*55).astype(np.float32),(w*S,h*S),interpolation=cv2.INTER_NEAREST)
big+=fog[...,None]*np.array([0.9,0.9,0.75])
# kunang/bara piksel
for i in range(45):
    x=int(rng.uniform(0,w))*S; y=int(rng.uniform(150,370))*S
    big[y:y+S,x:x+S]=np.array([90,200,255])
# rumput depan blur (HD-2D)
fg=np.zeros((h*S,w*S),np.float32)
for i in range(120):
    x=rng.uniform(0,w*S); y0=h*S; hh=rng.uniform(60,220)
    cv2.line(fg,(int(x),int(y0)),(int(x+rng.uniform(-30,30)),int(y0-hh)),1.0,int(rng.uniform(6,14)))
fg=cv2.GaussianBlur(fg,(0,0),9)
big=big*(1-0.95*fg[...,None])
yyb=np.mgrid[0:h*S,0:w*S][0].astype(np.float32); xxb=np.mgrid[0:h*S,0:w*S][1].astype(np.float32)
vig=1-0.55*np.clip(((xxb-540)/810)**2+((yyb-900)/1200)**2,0,1)
big=np.clip(big*vig[...,None],0,255).astype(np.uint8)
cv2.imwrite(sys.argv[1],big,[cv2.IMWRITE_JPEG_QUALITY,95])
