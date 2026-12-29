# pisahkan Sang Penjaga (sprite) + latar kosong, 270x480 (blok 4 px di 1080x1920)
import cv2,numpy as np
I=cv2.imread('live_api_unggun.jpg'); H,W=I.shape[:2]
# trimap: poligon luar (kemungkinan) & rangka dalam (pasti)
out=np.array([[300,608],[345,608],[365,675],[352,775],[372,800],[385,870],[440,895],[475,885],[502,925],[480,955],[455,950],[470,985],[455,1110],[498,1150],[490,1175],[400,1172],[385,1140],[388,1060],[345,1050],[330,1130],[362,1200],[350,1228],[292,1222],[285,1150],[240,1195],[232,1180],[262,1130],[215,1140],[160,1060],[148,1020],[185,985],[185,890],[160,922],[125,900],[125,875],[165,860],[190,790],[250,765],[262,680]],np.int32)
m=np.full((H,W),cv2.GC_BGD,np.uint8); cv2.fillPoly(m,[out],cv2.GC_PR_FGD)
sure=[[[285,650],[340,650],[345,760],[285,760]],[[215,790],[345,790],[360,900],[350,960],[200,1000],[205,850]],[[245,975],[350,985],[325,1140],[295,1140]],[[350,950],[455,960],[440,1100],[405,1110],[400,1000]],[[185,1010],[235,1000],[225,1120],[180,1070]],[[300,1160],[325,1155],[350,1210],[300,1210]],[[400,1125],[445,1120],[480,1160],[405,1155]],[[355,890],[435,915],[430,940],[360,925]]]
for p in sure: cv2.fillPoly(m,[np.array(p,np.int32)],cv2.GC_FGD)
b=np.zeros((1,65));f=np.zeros((1,65)); cv2.grabCut(I,m,None,b,f,6,cv2.GC_INIT_WITH_MASK)
fg=((m==1)|(m==3)).astype(np.uint8)
n,l,s,_=cv2.connectedComponentsWithStats(fg); fg=(l==1+s[1:,4].argmax()).astype(np.uint8)
fg=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
# latar kosong
ring=np.zeros((H,W),np.uint8); cv2.circle(ring,(321,627),13,1,5); cv2.rectangle(ring,(303,638),(340,662),1,-1); fg|=ring
om=np.zeros((H,W),np.uint8); cv2.fillPoly(om,[out],1)
hole=cv2.dilate(om|fg,np.ones((25,25),np.uint8)); P=I.copy()
pp=lambda v,a,b:a+abs((v-a)%(2*(b-a))-(b-a))
def fill(dst,sa,sb,dy=0):
    x0,y0,x1,y1=dst
    for x in range(x0,x1):
        h=hole[y0:y1,x]>0; P[y0:y1,x][h]=I[y0+dy:y1+dy,pp(x,sa,sb)][h]
fill((235,560,400,752),168,248)
fill((90,752,520,885),392,478)
fill((90,885,520,1060),8,112)
fill((90,1060,560,1250),372,430,130)
q=np.array([[118,1040],[470,985],[500,990],[500,1090],[120,1185]],np.int32)
lm=np.zeros((H,W),np.uint8); cv2.fillPoly(lm,[q],1); lm&=hole
for x in range(110,505):
    u=(x-110)/440; yt=int(1042-62*u); yb=int(1185-108*u)
    A=cv2.resize(I[1040:1172,pp(x,122,158)][:,None],(1,yb-yt),interpolation=cv2.INTER_AREA)[:,0].astype(np.float32)
    B=cv2.resize(I[1000:1085,pp(x,478,528)][:,None],(1,yb-yt),interpolation=cv2.INTER_LINEAR)[:,0].astype(np.float32)
    k=np.clip((x-200)/220,0,1); c=np.clip(A*(1-k)+B*k,0,255)
    h=lm[yt:yb,x]>0; P[yt:yb,x][h]=c[h]
e=cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(hole,cv2.MORPH_GRADIENT,np.ones((5,5),np.uint8)),np.ones((9,9),np.uint8)).astype(np.float32),(0,0),5)[...,None].clip(0,1)
P=(P*(1-e)+cv2.GaussianBlur(P,(0,0),7)*e).astype(np.uint8)
# api statis dihapus dari latar (diganti api pixel hidup), kayu bakar tetap
fm=np.zeros((H,W),np.uint8); cv2.fillPoly(fm,[np.array([[585,985],[650,1090],[652,1185],[610,1195],[578,1155],[535,1198],[500,1180],[505,1110],[560,1060]],np.int32)],1)
hsv=cv2.cvtColor(I,cv2.COLOR_BGR2HSV); fl=((hsv[...,2]>150)&(hsv[...,1]>90)&(fm>0)).astype(np.uint8); fl=cv2.dilate(fl,np.ones((9,9),np.uint8))
ps=cv2.resize(P,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); P2=cv2.resize(cv2.inpaint(ps,cv2.resize(fl,(ps.shape[1],ps.shape[0]),interpolation=cv2.INTER_NEAREST),5,cv2.INPAINT_TELEA),(W,H)); P[fl>0]=P2[fl>0]
S=(270,480)
def pix(im): 
    s=cv2.resize(im,S,interpolation=cv2.INTER_AREA).astype(np.float32); s=np.clip((s-90)*1.12+94,0,255)
    return (np.round(s/10)*10).clip(0,255).astype(np.uint8)
cv2.imwrite('overlay/img/latar.png',pix(P))
a=(cv2.resize(fg*255,S,interpolation=cv2.INTER_AREA)>110).astype(np.uint8)*255
sp=np.dstack([pix(I),a]); cv2.imwrite('overlay/img/penjaga.png',sp)
ys,xs=np.where(a>0); print('bbox',xs.min(),ys.min(),xs.max(),ys.max())
z=lambda im:cv2.resize(im,(540,960),interpolation=cv2.INTER_NEAREST)
gg=np.full((480,270,3),(200,60,200),np.uint8); gg[a>0]=sp[...,:3][a>0]
cv2.imwrite('/tmp/w/cek.png',np.hstack([z(pix(P)),z(gg)]))
