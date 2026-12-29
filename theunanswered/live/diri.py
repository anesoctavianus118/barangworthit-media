# Sang Penjaga berdiri (dari acuan RESMI) -> bagian tubuh + peta relief 2.5D; juga relief untuk versi duduk
import cv2,numpy as np,sys,os
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);os.chdir(D)
from adegan import komik
O='overlay/img/';FA=[(400,280),(422,282),(432,345),(470,372),(452,432),(420,470),(392,505),(330,560),(262,668),(200,625),(206,570),(330,480),(338,448),(362,430),(400,358)]
g=lambda x,s:cv2.GaussianBlur(x.astype(np.float32),(0,0),s)
I=cv2.imread('../acuan/sang-penjaga-RESMI-utama.png');h,w=I.shape[:2]
s=941/400;P=lambda L,k=1:np.array([[int(x*k),int(y*k)] for x,y in L],np.int32)
m=np.full((h,w),cv2.GC_BGD,np.uint8)
cv2.fillPoly(m,[P([(150,20),(205,20),(218,75),(220,135),(300,175),(395,250),(388,300),(300,235),(318,300),(312,345),(300,415),(328,545),(245,568),(248,690),(110,697),(120,560),(72,545),(110,300),(78,245),(98,175),(150,150),(135,75)],s)],cv2.GC_PR_FGD)
cv2.fillPoly(m,[P(q,s) for q in([(155,65),(200,65),(203,125),(160,130)],[(110,190),(255,170),(300,300),(290,520),(100,520),(125,300),(95,240)],[(140,520),(180,520),(178,640),(150,640)],[(192,520),(240,520),(225,650),(200,650)],[(270,185),(370,245),(360,265),(290,225)])],cv2.GC_FGD)
b=np.zeros((1,65));f=np.zeros((1,65));cv2.grabCut(I,m,None,b,f,8,cv2.GC_INIT_WITH_MASK)
a=((m==1)|(m==3)).astype(np.uint8);k=cv2.connectedComponentsWithStats(a);a=(k[1]==1+k[2][1:,4].argmax()).astype(np.uint8)
poly=lambda *L:cv2.fillPoly(np.zeros((h,w),np.uint8),[P(q) for q in L],1)
# rapikan: sisa latar di ketiak, tepi mantel kanan, bawah sepatu; isi lubang kaca & jari; gagang lentera
a[poly([(608,690),(625,690),(628,738),(612,742)],[(690,955),(705,955),(705,1075),(690,1060),(668,985),(672,960)],[(270,672),(290,672),(290,720),(280,720)],[(270,1608),(425,1596),(425,1672),(270,1672)],[(425,1580),(456,1580),(456,1672),(425,1672)],[(456,1597),(580,1590),(580,1672),(456,1672)],[(440,1318),(458,1318),(452,1470),(440,1470)])>0]=0
a[poly([(342,190),(492,185),(492,320),(356,330)],[(400,285),(420,285),(465,370),(450,430),(370,460),(362,430),(400,360)],[(280,1560),(420,1560),(418,1606),(330,1618),(284,1610)])>0]=1
cv2.ellipse(a,(406,82),(23,22),0,0,360,1,5)
A=np.clip((g(a,1.1)-.4)/.35,0,1)
C=komik(I);_l=cv2.cvtColor(C,cv2.COLOR_BGR2LAB).astype(np.float32);_i=cv2.cvtColor(I,cv2.COLOR_BGR2LAB).astype(np.float32)
_w=np.clip((np.hypot(_i[...,1]-128,_i[...,2]-128)-14)/14,0,1)                      # kain gelap: cokelat hangat seperti versi duduk
_l[...,0]=np.clip(_l[...,0]*1.32+13,0,255);_l[...,1]=_l[...,1]*_w+(1-_w)*(128+6);_l[...,2]=_l[...,2]*_w+(1-_w)*(128+10)
_s=g(cv2.fillPoly(np.zeros((h,w),np.uint8),[P([(515,345),(610,392),(915,515),(915,695),(860,695),(690,555),(630,430),(545,380)]),P([(355,335),(520,335),(548,378),(480,400),(352,395)])],1)*(1-cv2.fillPoly(np.zeros((h,w),np.uint8),[P(FA)],1)),2)
_l[...,0]=_l[...,0]*(1-_s)+np.clip(_l[...,0]*1.0+8,0,120)*_s;_l[...,1]=_l[...,1]*(1-_s)+160*_s;_l[...,2]=_l[...,2]*(1-_s)+144*_s
C=cv2.cvtColor(_l.astype(np.uint8),cv2.COLOR_LAB2BGR)
# warna tepi diperluas keluar supaya tidak ada pinggiran latar
er=cv2.erode(a,np.ones((5,5),np.uint8));small=cv2.inpaint(C,((1-er)*cv2.dilate(a,np.ones((15,15),np.uint8))).astype(np.uint8),5,cv2.INPAINT_TELEA);C=small
head=poly([(320,40),(500,40),(505,200),(505,325),(478,350),(370,350),(345,320),(320,200)])
fa=poly([(400,280),(422,282),(432,345),(470,372),(452,432),(420,470),(392,505),(330,560),(262,668),(200,625),(206,570),(330,480),(338,448),(362,430),(400,358)])
leg=(np.arange(h)[:,None]>1180).astype(np.uint8)*poly([(300,1100),(575,1100),(590,1672),(260,1672)])
kaki=leg*a;kaki[:1300][poly([(300,1100),(372,1100),(376,1215),(300,1250)])[:1300]>0]=0
face=cv2.inpaint(C,cv2.dilate(fa,np.ones((9,9),np.uint8))*poly([(340,200),(500,200),(500,360),(340,360)]),7,cv2.INPAINT_TELEA)
mant=C.copy();fx=cv2.dilate(fa,np.ones((9,9),np.uint8));_c=np.median(C[760:900,310:370].reshape(-1,3),axis=0);rng=np.random.default_rng(3)
fil=np.zeros((h,w,3),np.float32)+_c;sy=g(poly([(350,335),(520,335),(480,395),(380,405),(352,390)]),5)[...,None];fil=fil*(1-sy)+np.array([26,22,92],np.float32)*sy
fil=np.clip(fil+g(rng.normal(0,30,(h,w)),1.0)[...,None],0,255)
mm=g(fx,2.5)[...,None];mant=(C*(1-mm)+fil*mm)
bA=A*(1-g(np.where(np.arange(h)[:,None]<338,head,0),1.2));bA*=np.clip((1318-np.arange(h)[:,None])/6,0,1)
bA[poly([(376,1218),(436,1210),(440,1330),(300,1330),(300,1258)])>0]*=0
hA=A*head;fA=A*g(fa,1.2);kA=A*(kaki>0)
S=(471,836)
def simpan(n,col,al):
    al=np.clip(al,0,1);c=cv2.resize(col.astype(np.float32),S,interpolation=cv2.INTER_AREA);q=cv2.resize(al.astype(np.float32),S,interpolation=cv2.INTER_AREA)
    cv2.imwrite(O+n+'.png',np.dstack([np.clip(c,0,255),q*255]).astype(np.uint8),[9,9])
simpan('d_badan',mant,bA);simpan('d_lengan',C,fA);simpan('d_kaki',C,kA)
def relief(parts,lum,size,n):
    H=np.zeros(parts[0][0].shape,np.float32)
    for msk,base,tg in parts:
        d=cv2.distanceTransform((msk>.5).astype(np.uint8),cv2.DIST_L2,5);r=np.clip(d/tg,0,1);e=np.sqrt(np.clip(1-(1-r)**2,0,1))
        H=np.where(msk>.5,np.maximum(H*0,base+e*.42),H)
    H=g(H,5);l=lum.astype(np.float32);H2=H*150+(g(l,3.5)-g(l,16))*.12
    H2=g(H2,2.6);gx=cv2.Sobel(H2,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(H2,cv2.CV_32F,0,1,ksize=3)/8;nz=1/np.sqrt(1+gx*gx*1.6+gy*gy*1.6)
    N=np.dstack([H/max(H.max(),1e-3),-gy*1.26*nz*.5+.5,-gx*1.26*nz*.5+.5]);cv2.imwrite(O+n+'.png',cv2.resize(np.clip(N*255,0,255).astype(np.uint8),size,interpolation=cv2.INTER_AREA),[9,9])
gl=cv2.cvtColor(C,cv2.COLOR_BGR2GRAY)
syal=poly([(520,350),(600,390),(910,520),(910,690),(860,690),(700,560),(560,400)])*a
relief([(A*(syal>0),.1,40),(kA,.2,60),(A*(1-(syal>0))*(np.arange(h)[:,None]<1318)*(1-head),.28,150),(A*poly([(520,760),(640,740),(715,860),(700,965),(600,945)]),.5,50),(hA,.45,70),(fA,.6,45)],gl,(471,836),'d_relief')
# relief versi duduk, kotak (110,590)-(520,1240)
bd=cv2.imread(O+'badan.png',-1);kp=cv2.imread(O+'kepala.png',-1);ln=cv2.imread(O+'lengan.png',-1)
Z=np.zeros((650,410),np.float32);Lm=np.zeros((650,410),np.float32)
def tar(i,x,y):
    q=np.zeros((650,410),np.float32);hh,ww=i.shape[:2];x-=110;y-=590;al=i[...,3]/255.;q[y:y+hh,x:x+ww]=al[:650-y,:410-x];l=cv2.cvtColor(i[...,:3],cv2.COLOR_BGR2GRAY);Lm[y:y+hh,x:x+ww]=Lm[y:y+hh,x:x+ww]*(1-al)+l*al;return q
B=tar(bd,110,740);Kp=tar(kp,250,590);Ln=tar(ln,396,870)
pg=lambda q:cv2.fillPoly(np.zeros((650,410),np.uint8),[np.array([[x-110,y-590] for x,y in q],np.int32)],1)
relief([(B,.2,95),(B*pg([(300,960),(470,940),(520,1010),(470,1110),(400,1240),(300,1240),(250,1010)]),.42,45),(Kp,.4,50),(Ln,.55,22)],Lm,(410,650),'relief')
if __name__=='__main__':
    def lay(G,n):
        i=cv2.imread(O+n+'.png',-1).astype(np.float32);al=i[...,3:]/255;return G*(1-al)+i[...,:3]*al
    G=np.full((836,471,3),(120,90,100),np.float32);v=[]
    for n in('d_kaki','d_badan'):G=lay(G,n)
    v.append(G.copy());v.append(lay(G,'d_lengan'));v.append(lay(np.full((836,471,3),(120,90,100),np.float32),'d_kaki'));v.append(cv2.imread(O+'d_relief.png').astype(np.float32));r=cv2.imread(O+'relief.png');rr=np.zeros((836,410,3),np.float32);rr[:650]=r;v.append(rr)
    cv2.imwrite('/tmp/w/j/v.png',np.hstack(v))
