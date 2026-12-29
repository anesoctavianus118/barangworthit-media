# Sang Penjaga berdiri memegang buku terbuka (dari sp_berkas; map diganti buku tua) + tekstur halaman untuk animasi balik halaman
import cv2,numpy as np,os,sys
D=os.path.dirname(os.path.abspath(__file__));os.chdir(D);sys.path.insert(0,D)
from adegan import komik
O='overlay/img/';g=lambda x,s:cv2.GaussianBlur(x.astype(np.float32),(0,0),s);rng=np.random.default_rng(7)
I=cv2.imread('../rebranding/aset_flow/sp_berkas.jpg');h,w=I.shape[:2];s=786/500
P=lambda L,k=1:np.array([[int(x*k),int(y*k)] for x,y in L],np.int32);poly=lambda *L:cv2.fillPoly(np.zeros((h,w),np.uint8),[P(q) for q in L],1)
m=np.full((h,w),cv2.GC_BGD,np.uint8)
cv2.fillPoly(m,[P([(180,250),(320,245),(360,280),(400,310),(425,400),(445,500),(440,575),(415,590),(405,640),(420,889),(80,889),(110,640),(95,590),(60,560),(62,480),(95,390),(115,310),(170,285)],s)],cv2.GC_PR_FGD)
cv2.fillPoly(m,[P(q,s) for q in([(200,290),(340,290),(380,320),(400,420),(410,540),(380,560),(385,889),(120,889),(125,640),(100,560),(85,540),(110,420),(130,330)],[(135,488),(240,520),(390,495),(388,605),(245,640),(114,605)])],cv2.GC_FGD)
b=np.zeros((1,65));f=np.zeros((1,65));cv2.grabCut(I,m,None,b,f,6,cv2.GC_INIT_WITH_MASK);a=((m==1)|(m==3)).astype(np.uint8);k=cv2.connectedComponentsWithStats(a);a=(k[1]==1+k[2][1:,4].argmax()).astype(np.uint8)
a[poly([(210,760),(600,760),(610,960),(385,1010),(176,950)],[(300,900),(480,900),(480,1397),(300,1397)])>0]=1;a=cv2.medianBlur(a*255,9)//255
I2=cv2.fastNlMeansDenoisingColored(I,None,9,9,5,15);I2=cv2.bilateralFilter(I2,9,30,6);C=komik(I2);l=cv2.cvtColor(C,cv2.COLOR_BGR2LAB).astype(np.float32);i0=cv2.cvtColor(I,cv2.COLOR_BGR2LAB).astype(np.float32)
W=np.clip((np.hypot(np.clip(i0[...,1]-128,0,99),np.clip(i0[...,2]-128,0,99))-14)/14,0,1)
l[...,0]=np.clip(l[...,0]*1.2+10,0,255);l[...,1]=l[...,1]*W+(1-W)*134;l[...,2]=l[...,2]*W+(1-W)*138
sy=g(poly([(300,390),(330,395),(470,395),(560,455),(560,760),(480,790),(455,500),(400,490),(310,480),(298,430)],[(495,990),(585,970),(600,1100),(495,1110)]),3)*np.clip((i0[...,1]-134)/8,0,1)
l[...,1]=l[...,1]*(1-sy)+162*sy;l[...,2]=l[...,2]*(1-sy)+145*sy;C=cv2.cvtColor(np.clip(l,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR)
# ---- halaman ----
def halaman(seed,gbr):
    r=np.random.default_rng(seed);p=np.zeros((420,340,3),np.float32)+np.array([132,182,214],np.float32)
    n=g(r.normal(0,1,(420,340)),18);n/=np.abs(n).max();p*=(1+.16*n)[...,None];p+=g(r.normal(0,60,(420,340)),1)[...,None]*.5
    yy,xx=np.mgrid[0:420,0:340];e=np.minimum.reduce([xx,339-xx,yy,419-yy])/46.;p*=np.clip(.5+e*.5+.18*n,.42,1)[...,None]
    tinta=np.zeros((420,340),np.float32)
    def tulis(x0,x1,y):
        x=x0
        while x<x1:
            L=r.integers(14,46);pts=[(x+t,y+np.sin(t*r.uniform(.5,1.1)+r.uniform(0,6))*r.uniform(2,5.5)) for t in range(0,L,2)]
            cv2.polylines(tinta,[np.array(pts,np.int32)],False,1,1,cv2.LINE_AA);x+=L+r.integers(6,12)
    if gbr is None:
        for y in range(46,390,19): tulis(34+r.integers(0,6),r.integers(255,306),y)
    else:
        for y in list(range(44,82,19))+list(range(330,392,19)): tulis(34,r.integers(240,300),y)
        gbr(tinta,r)
    t=g(tinta,.7);p=p*(1-np.clip(t*1.25,0,.86))[...,None]+np.array([18,24,40])*np.clip(t*1.25,0,.86)[...,None];return np.clip(p,0,255).astype(np.uint8)
C_=np.median(C[1250:1330,330:430].reshape(-1,3),0);_q=g(poly([(335,1320),(450,1320),(450,1397),(335,1397)]),6)[...,None];C=np.clip(C*(1-_q)+C_*_q,0,255).astype(np.uint8)
L=lambda T,pts,th=2:cv2.polylines(T,[np.array(pts,np.int32)],False,1,th,cv2.LINE_AA)
def mata(T,r):
    for q in range(3): cv2.ellipse(T,(170,205),(96-q*2,50-q),0,0,360,1,1,cv2.LINE_AA)
    cv2.circle(T,(170,205),32,1,2,cv2.LINE_AA);cv2.circle(T,(170,205),13,1,-1,cv2.LINE_AA)
    for i in range(26): t=i/26*6.283;L(T,[(170+np.cos(t)*106,205+np.sin(t)*60),(170+np.cos(t)*(126+(i%3)*9),205+np.sin(t)*(80+(i%3)*9))],1)
def sosok(T,r):
    cv2.ellipse(T,(170,135),(19,27),0,0,360,1,-1)
    for k in(-1,1):
        L(T,[(170,168),(170+k*34,190),(170+k*46,250),(170+k*40,312)],4);L(T,[(170,235),(170+k*18,280),(170+k*20,320)],5)
        for a in(.3,.7,1.1): L(T,[(170+k*6,116),(170+k*np.sin(a)*52,116-np.cos(a)*34),(170+k*np.sin(a)*66,100-np.cos(a)*36)],2)
        for j in(-6,0,6): L(T,[(170+k*40,310),(170+k*40+j,328)],1)
    L(T,[(170,160),(170,240)],13)
def bulan(T,r):
    for x,R0 in((80,20),(170,44),(260,20)): cv2.circle(T,(x,200),R0,1,2,cv2.LINE_AA)
    for i in range(70): x,y=r.integers(130,210),r.integers(160,240); (np.hypot(x-170,y-200)<40) and cv2.circle(T,(int(x),int(y)),int(r.integers(1,4)),1,1)
    for i in range(12): t=i/12*6.283;L(T,[(170+np.cos(t)*60,200+np.sin(t)*60),(170+np.cos(t)*92,200+np.sin(t)*92)],1)
    cv2.circle(T,(170,200),100,1,1,cv2.LINE_AA)
H=[halaman(1,None),halaman(2,mata),halaman(3,sosok),halaman(4,None),halaman(5,bulan)]
cv2.imwrite(O+'halaman.jpg',np.hstack(H),[1,86])
def tempel(dst,pg,q):
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[340,0],[340,420],[0,420]]),np.float32(q));W_=cv2.warpPerspective(pg,M,(w,h),flags=cv2.INTER_AREA);k=cv2.warpPerspective(np.ones((420,340),np.float32),M,(w,h));return dst*(1-k[...,None])+W_*k[...,None]
B=C.astype(np.float32);kul=poly([(203,748),(384,797),(588,757),(624,968),(386,1026),(164,960)])
nk=g(rng.normal(0,40,(h,w)),1.2);B=np.where(kul[...,None]>0,np.array([26,44,74])*1.0+nk[...,None],B)
for d in range(7,0,-1): B=tempel(B,(H[0]*(.55+.05*(d%2))).astype(np.uint8),[(384,801+d),(580+d*3.2,766+d),(613+d*1.4,957+d*1.8),(384,1007+d*2)]);B=tempel(B,(H[0]*(.55+.05*(d%2))).astype(np.uint8),[(210-d*3.2,757+d),(384,801+d),(384,1007+d*2),(174-d*1.4,947+d*1.8)])
kiri=[(210,757),(384,803),(384,1007),(174,947)];kan=[(384,803),(580,766),(613,957),(384,1007)]
B=tempel(B,H[0],kiri);B=tempel(B,H[1],kan)
xx=np.mgrid[0:h,0:w][1];lip=1-.55*np.exp(-np.abs(xx-384)/16.);pg=poly(kiri,kan);B=np.where(pg[...,None]>0,B*lip[...,None],B)
tg=g(poly([(118,800),(150,788),(190,795),(222,832),(236,858),(214,868),(196,866),(190,915),(120,915)],[(652,800),(600,800),(565,828),(540,862),(560,876),(590,868),(604,915),(655,915)])*(cv2.cvtColor(I,cv2.COLOR_BGR2GRAY)<112),1.1)[...,None]
B=B*(1-tg)+C*tg
A=np.maximum(np.clip((g(a,1.1)-.4)/.35,0,1),kul);A[:392]=0
cv2.imwrite(O+'b_badan.png',np.dstack([np.clip(B,0,255),A*255]).astype(np.uint8))
from diri import relief
lum=cv2.cvtColor(np.clip(B,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
relief([(A,.2,170),(A*poly([(490,440),(560,440),(560,790),(480,790)]),.34,50),(A*poly([(120,560),(250,700),(240,930),(118,930)],[(560,640),(700,640),(660,930),(540,930)]),.4,60),(kul.astype(np.float32),.62,200),(tg[...,0],.8,30)],lum,(393,698),'b_relief')
G=np.full((h,w,3),(120,90,100),np.float32);cv2.imwrite('/tmp/w/j/v.png',np.hstack([G*(1-A[...,None])+B*A[...,None],cv2.resize(cv2.imread(O+'b_relief.png'),(w,h))])[380:])
