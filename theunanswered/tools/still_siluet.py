import numpy as np, cv2
W,H=1080,1920
rng=np.random.default_rng(3)
y=np.linspace(0,1,H)[:,None]
# sky gradient teal-navy
sky=np.zeros((H,W,3),np.float32)
top=np.array([18,14,8]);mid=np.array([70,52,28]);  # BGR
sky[:]=top+(mid-top)*np.clip(y*1.6,0,1)[...,None]
# moon + glow
mx,my=760,520
yy,xx=np.mgrid[0:H,0:W]
d=np.sqrt((xx-mx)**2+(yy-my)**2)
glow=np.exp(-(d/320)**2)*0.9+np.exp(-(d/90)**2)
sky+=glow[...,None]*np.array([150,170,175])
sky[d<70]=np.array([215,232,238])
img=sky.copy()
# sea
sea_y=1150
sea=(yy>sea_y)
img[sea]=np.array([30,22,10])+0
# moon reflection on sea
ref=np.exp(-((xx-mx)/60)**2)*(yy>sea_y)*(np.sin(yy*0.35+xx*0.02)>0.2)*np.exp(-(yy-sea_y)/500)
img+=ref[...,None]*np.array([120,140,145])
# distant ghost ship silhouette
ship=np.zeros((H,W),np.uint8)
pts=np.array([[170,1150],[520,1150],[490,1185],[200,1185]]);cv2.fillPoly(ship,[pts],255)
cv2.rectangle(ship,(260,1100),(430,1150),255,-1);cv2.rectangle(ship,(300,1060),(380,1100),255,-1)
cv2.rectangle(ship,(325,960),(333,1060),255,-1);cv2.rectangle(ship,(420,990),(426,1100),255,-1);cv2.rectangle(ship,(345,1010),(365,1060),255,-1)
shipm=cv2.GaussianBlur(ship,(0,0),2)/255.
img=img*(1-shipm[...,None]*0.75)+shipm[...,None]*np.array([40,34,22])*0.75
# fog layers
for i in range(3):
    n=cv2.resize(rng.random((12,7)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    band=np.exp(-((yy-(1080+i*120))/140)**2)
    img+=(n*band*55)[...,None]*np.array([0.9,0.95,0.9])
# foreground deck + railing
deck=np.zeros((H,W),np.uint8)
cv2.fillPoly(deck,[np.array([[0,1560],[W,1500],[W,H],[0,H]])],255)
for x in range(-20,W+40,150): cv2.rectangle(deck,(x,1330+int((W-x)*0.055)),(x+14,1560),255,-1)
cv2.line(deck,(0,1330+59),(W,1330),255,18); cv2.line(deck,(0,1440+59),(W,1440),255,10)
# HUMAN silhouette — back view, man in long coat + flat cap, smooth spline outline
m=np.zeros((H,W),np.uint8)
cx=610
P=[(0,640),(30,646),(46,670),(48,700),(42,728),(30,750),(26,772),(62,790),(106,806),(130,832),(140,874),(146,960),(152,1060),(156,1150),(152,1198),(138,1214),(132,1262),(142,1340),(156,1416),(124,1432),(74,1428),(70,1444),(74,1556),(104,1580),(100,1600),(16,1600),(18,1446),(6,1432),(-6,1432),(-18,1446),(-16,1600),(-100,1600),(-104,1580),(-74,1556),(-70,1444),(-76,1430),(-128,1436),(-162,1424),(-146,1340),(-136,1262),(-144,1214),(-156,1198),(-158,1150),(-152,1060),(-146,960),(-140,874),(-130,832),(-106,806),(-62,790),(-26,772),(-30,750),(-42,728),(-48,700),(-46,670),(-30,646)]
P=np.array([(cx+x,y) for x,y in P],np.float32)
def cr(P,n=12):
    out=[];N=len(P)
    for i in range(N):
        p0,p1,p2,p3=P[i-1],P[i],P[(i+1)%N],P[(i+2)%N]
        for t in np.linspace(0,1,n,endpoint=False):
            t2,t3=t*t,t*t*t
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t2+(-p0+3*p1-3*p2+p3)*t3))
    return np.array(out,np.int32)
cv2.fillPoly(m,[cr(P)],255)
cv2.ellipse(m,(cx,652),(54,24),0,180,360,255,-1)          # flat cap crown
cv2.ellipse(m,(cx,662),(62,10),0,0,360,255,-1)            # cap brim
cv2.fillPoly(m,[cr(np.array([(cx+150,1300),(cx+215,1350),(cx+238,1415),(cx+160,1420)],np.float32),8)],255) # coat tail in wind
m=(cv2.GaussianBlur(m,(0,0),2.5)>120).astype(np.uint8)*255

mask=cv2.GaussianBlur(m,(0,0),1.2)/255.
# rim light from moon (upper right): edge where shifted mask differs
sh=np.roll(np.roll(m,-6,1),5,0)
rim=((m>0)&(sh==0)).astype(np.float32); rim=cv2.GaussianBlur(rim,(0,0),1.5)
deckm=cv2.GaussianBlur(deck,(0,0),1)/255.
black=np.array([6,5,4],np.float32)
img=img*(1-deckm[...,None])+black*deckm[...,None]
img=img*(1-mask[...,None])+black*mask[...,None]
img+=rim[...,None]*np.array([150,175,190])*0.9
# warm lantern on deck left (motivated light)
lx,ly=170,1290
dl=np.sqrt((xx-lx)**2+(yy-ly)**2)
img+=(np.exp(-(dl/170)**2)*0.6)[...,None]*np.array([40,120,230])
cv2.circle(img,(lx,ly),12,(150,215,255),-1); cv2.rectangle(img,(lx-3,ly-50),(lx+3,ly-14),(8,6,5),-1)
# embers / dust
for _ in range(70):
    px,py=int(rng.uniform(0,W)),int(rng.uniform(700,1700)); r=rng.uniform(1,3)
    cv2.circle(img,(px,py),int(r),(180,200,205) if rng.random()<.7 else (80,170,240),-1)
# vignette + grain
v=1-0.65*(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.7))**2)
img*=np.clip(v,0.25,1)[...,None]
img+=rng.normal(0,5,(H,W,1))
img=np.clip(img,0,255).astype(np.uint8)
# text (hook) + watermark
from PIL import Image,ImageDraw,ImageFont
pi=Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGB)); dr=ImageDraw.Draw(pi)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',70)
f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',46)
def ct(t,y,font,fill):
    w=dr.textlength(t,font=font); dr.text(((W-w)/2,y),t,font=font,fill=fill,stroke_width=5,stroke_fill=(0,0,0))
ct('"SEMUA AWAK MATI.',250,f,(255,255,255)); ct('AKU JUGA."',335,f,(235,40,40))
ct('KASUS #2 · Ourang Medan, 1947',1720,f2,(230,220,200))
try:
    lg=Image.open('/home/claude/barangworthit-media/theunanswered/assets/theunanswered-logo-badge.png').convert('RGBA'); lg.thumbnail((110,110)); pi.paste(lg,(W-140,40),lg)
except Exception as e: print(e)
pi.save('/mnt/user-data/outputs/Contoh Gaya Konten Siluet.jpg',quality=92)
