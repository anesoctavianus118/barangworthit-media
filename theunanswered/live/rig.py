# bahan mesin v2: latar bersih, tubuh per bagian (badan, kepala, lengan), topeng gerak per adegan
import cv2,numpy as np,re,shutil
src=open('cut.py').read().split('S=(270,480)')[0]; exec(src)      # I, P(latar), fg(topeng tokoh)
Hh,Ww=I.shape[:2]; O='overlay/img/'
cv2.imwrite(O+'s0.jpg',P,[1,92])
soft=lambda m,s:cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
poly=lambda pts:cv2.fillPoly(np.zeros((Hh,Ww),np.uint8),[np.array(pts,np.int32)],1)
# buang kayu yang ikut terpotong di bawah mantel
a=fg.copy(); a[poly([[176,1090],[262,1095],[283,1150],[275,1200],[170,1200]])>0]=0
ed=soft(a,0.9); A=np.clip((ed-.35)/.4,0,1)
col=I.copy(); inv=cv2.inpaint(I,(1-cv2.erode(a,np.ones((3,3),np.uint8))).astype(np.uint8)*cv2.dilate(a,np.ones((9,9),np.uint8)),4,cv2.INPAINT_TELEA); col=inv
head=poly([[262,600],[380,600],[380,690],[356,752],[345,782],[290,782],[272,745],[262,660]])
arm=poly([[404,890],[440,893],[470,880],[510,905],[510,945],[470,948],[455,946],[432,944],[404,938]])
hA=A*head; aA=A*soft(arm,1.2)
bA=A.copy(); bA[(head>0)&(np.arange(Hh)[:,None]<748)]=0; bA[poly([[428,885],[515,870],[515,946],[466,946],[455,944],[428,942]])>0]=0
bA[poly([[280,735],[362,735],[352,762],[338,775],[300,776],[284,764]])>0]=0
save=lambda n,c,al:cv2.imwrite(O+n+'.png',np.dstack([c,(np.clip(al,0,1)*255).astype(np.uint8)]))
def crop(n,al,x0,y0,x1,y1): save(n,col[y0:y1,x0:x1],al[y0:y1,x0:x1])
crop('badan',bA,110,740,520,1240); crop('kepala',hA,250,590,390,790); crop('lengan',aA,396,870,516,956)
# bayangan pengintip -> sprite
g=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY)[748:846,84:150]; al=np.clip((62-soft(g,.8))/22,0,1); al[:, :3]=0; al[:,-3:]=0
k=cv2.connectedComponentsWithStats((al>.5).astype(np.uint8)); kk=(k[1]==1+k[2][1:,4].argmax()); fig=np.zeros(g.shape,np.uint8); cv2.ellipse(fig,(39,17),(10,13),0,0,360,1,-1); cv2.fillPoly(fig,[np.array([[31,26],[47,26],[54,36],[54,68],[49,72],[46,54],[43,76],[20,76],[18,55],[11,62],[8,58],[14,38],[20,31]],np.int32)],1); al=soft(fig,.9)*np.clip((78-np.arange(98)[:,None])/14,0,1)
eye=(g>140); sp=np.zeros((*g.shape,3),np.uint8)+np.array([12,8,6],np.uint8); sp[eye]=(190,240,255); save('bayangan',sp,al)
# topeng: B=kedalaman G=api/cahaya R=kibaran A=khusus (awan / hantu)
def ell(cx,cy,rx,ry,s): return soft(cv2.ellipse(np.zeros((Hh,Ww),np.uint8),(cx,cy),(rx,ry),0,0,360,1,-1),s)
yy,xx=np.mgrid[0:Hh,0:Ww].astype(np.float32)
def mask(n,R,G,B,Al): cv2.imwrite(O+n+'_m.png',cv2.resize(np.dstack([np.clip(v,0,1)*255 for v in(B,G,R,Al)]).astype(np.uint8),(393,698),interpolation=cv2.INTER_AREA))
pohon=np.maximum(ell(585,520,215,135,26),ell(70,640,95,75,20)*.8); sulur=ell(600,735,150,60,22)*.8
rumput=np.clip((yy-1235)/110,0,1)*.9+np.clip((yy-930)/200,0,1)*np.clip((xx-640)/90,0,1)*.5+np.clip((yy-900)/200,0,1)*np.clip((60-xx)/60,0,1)*.4
api=ell(575,1150,70,50,16)
awan=np.clip((600-yy)/200,0,1)*(1-ell(527,166,92,92,14))*(1-np.clip(ell(585,520,235,155,20),0,1))
dep=np.clip((yy-700)/700,0,1)*.75+.1; dep=np.maximum(dep,pohon*.32)
mask('s0',np.clip(pohon*.45+sulur*.6+rumput*.55,0,1),api*.35,dep,awan)
def scene(n,f,R,G,B,Al=0): shutil.copy(f,O+n+'.jpg'); mask(n,R,G,B,Al+np.zeros((Hh,Ww),np.float32))
K='../praproduksi/2026-12-29-1/aset_komik/'
tok=soft(poly([[0,1397],[0,900],[190,760],[200,650],[180,250],[270,0],[560,0],[610,260],[600,640],[786,780],[786,1397]]),14)
scene('ssst',K+'sp_ssst.jpg',soft(poly([[600,760],[786,760],[786,1397],[640,1397],[590,1000]]),40)*.55,ell(393,455,75,150,26),tok*.75+.1)
scene('toleh',K+'sp_menoleh.jpg',soft(poly([[480,540],[560,590],[680,740],[600,790],[540,700],[470,590]]),14)*.9,ell(400,470,26,52,10),ell(420,760,150,430,40)*.7+.12)
scene('lorong',K+'lorong_bayangan.jpg',soft(poly([[80,350],[150,380],[300,960],[180,930],[120,650]]),16),ell(273,570,26,46,10),np.clip(np.hypot((xx-400)/400,(yy-700)/700),0,1)*.8,ell(406,735,75,135,26))
scene('portal','live_portal.jpg',soft(poly([[360,530],[560,540],[540,620],[500,730],[400,620]]),12)*.8+soft(poly([[60,900],[480,900],[470,1080],[80,1080]]),24)*.35,np.maximum(ell(301,435,30,58,10),ell(568,1090,70,110,20)),ell(260,800,220,520,40)*.7+.1)
G=np.full((Hh,Ww,3),(160,60,160),np.float32)
def over(im,al,x0,y0):
    h,w=al.shape; G[y0:y0+h,x0:x0+w]=G[y0:y0+h,x0:x0+w]*(1-al[...,None])+im*al[...,None]
over(col,hA,0,0); v1=G.copy(); G[:]=(160,60,160); over(col,bA,0,0); v2=G.copy(); G[:]=(160,60,160); over(col,aA,0,0); v3=G.copy()
cv2.imwrite('/tmp/w/rig.jpg',np.hstack([P[560:1260,80:560],v1[560:1260,80:560],v2[560:1260,80:560],v3[560:1260,80:560]]))
bb=np.full((98,66,3),110,np.float32); bb=bb*(1-al[...,None])+sp*al[...,None]; cv2.imwrite('/tmp/w/bay.png',cv2.resize(bb,None,fx=4,fy=4))

# bersihkan sisa cahaya jingga di sekitar kepala
import cv2 as _c,numpy as _n
_s=_c.imread('overlay/img/s0.jpg').astype(_n.float32);_m=_n.zeros(_s.shape[:2],_n.float32);_c.ellipse(_m,(318,705),(125,125),0,0,360,1,-1);_m=_c.GaussianBlur(_m,(0,0),14)[...,None]
_b=_c.GaussianBlur(_s,(0,0),9);_t=_s.copy();_x=_n.clip(_t[...,2]-_t[...,1]*.8,0,None);_t[...,2]-=_x;_t[...,1]-=_x*.15
_c.imwrite('overlay/img/s0.jpg',_s*(1-_m)+_t*_m,[1,93])
