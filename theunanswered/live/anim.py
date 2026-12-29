import cv2, numpy as np, subprocess, sys
W,H,FPS,DUR=1080,1920,30,30.0
src=cv2.imread('live_api_unggun.jpg'); s=W/786
base=cv2.resize(src,(W,int(1397*s)),interpolation=cv2.INTER_LANCZOS4)
base=cv2.copyMakeBorder(base,0,H-base.shape[0],0,0,cv2.BORDER_REPLICATE) if base.shape[0]<H else base[:H]
P=lambda x,y:(x*s,y*s)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
TAU=2*np.pi
def per(t,k=1): return TAU*k*t/DUR   # fungsi periodik → loop mulus
# area api unggun
fx,fy=P(575,1100); fire=np.exp(-(((xx-fx)/(95*s))**2+((yy-fy)/(120*s))**2)).astype(np.float32)
fire_top=fire*np.clip((fy+60*s-yy)/(180*s),0,1)
lx,ly=P(310,730); lant=np.exp(-((xx-lx)**2+(yy-ly)**2)/(2*(26*s)**2)).astype(np.float32)
# syal (ujung kiri berkibar)
scarf=np.exp(-(((xx-P(165,890)[0])/(70*s))**2+((yy-P(165,890)[1])/(45*s))**2)).astype(np.float32)
mx,my=P(527,165); moon=np.exp(-((xx-mx)**2+(yy-my)**2)/(2*(80*s)**2)).astype(np.float32)
rng=np.random.default_rng(2)
# bintang berkelip
stars=[(rng.uniform(0,W),rng.uniform(0,H*0.38),rng.uniform(0,TAU),rng.integers(1,4)) for _ in range(40)]
# percikan api
sparks=[(rng.uniform(-50,50)*s,rng.uniform(0,1),rng.uniform(0.8,1.6),rng.uniform(0,TAU)) for _ in range(60)]
# kabut
fog=cv2.GaussianBlur(rng.random((H//24,W//12)).astype(np.float32),(0,0),2.2); fog=(fog-fog.min())/(fog.max()-fog.min())
fog=cv2.resize(fog,(W*2,H)).clip(0,1)**2
band=np.clip((yy-H*0.5)/(H*0.12),0,1)*np.clip((H*0.75-yy)/(H*0.1),0,1)
# siluet melesat (bentuk manusia hitam)
def silhouette(h):
    c=np.zeros((h,int(h*0.45)),np.uint8); w=c.shape[1]
    cv2.ellipse(c,(w//2,int(h*0.09)),(int(h*0.07),int(h*0.085)),0,0,360,255,-1)
    pts=np.array([[w*0.28,h*0.18],[w*0.72,h*0.18],[w*0.85,h*0.55],[w*0.7,h*0.56],[w*0.66,h],[w*0.54,h],[w*0.5,h*0.62],[w*0.46,h],[w*0.34,h],[w*0.3,h*0.56],[w*0.15,h*0.55]],np.int32)
    cv2.fillPoly(c,[pts],255); return c
sil=silhouette(int(105*s))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
N=int(DUR*FPS)
for i in range(N):
    t=i/FPS
    # warp: api menjilat ke atas + syal berkibar + napas kamera
    dx=(fire_top*np.sin(yy/(9*s)-per(t,14))*6*s + scarf*np.sin(xx/(14*s)+per(t,6))*5*s*np.clip((P(200,0)[0]-xx)/(70*s),0,1))
    dy=fire_top*(np.sin(xx/(11*s)+per(t,9))*5*s - 3*s)
    z=1.03+0.012*np.sin(per(t,1))
    mapx=((xx-W/2)/z+W/2+dx).astype(np.float32); mapy=((yy-H*0.55)/z+H*0.55+dy).astype(np.float32)
    fr=cv2.remap(base,mapx,mapy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    fl=0.85+0.1*np.sin(per(t,17))+0.05*np.sin(per(t,41))
    lf=0.88+0.08*np.sin(per(t,11)+1)+0.04*np.sin(per(t,29))
    fr*= (1+0.10*(fl-0.9)*np.exp(-(((xx-fx)/(420*s))**2+((yy-fy)/(380*s))**2)))[...,None]
    fr+= (fire*110*(fl-0.6)+lant*120*(lf-0.6))[...,None]*np.array([0.3,0.65,1.0])
    fr+= (moon*25*(0.8+0.2*np.sin(per(t,2))))[...,None]*np.array([0.3,0.3,1.0])
    off=int(t/DUR*W)%W
    fr+= (fog[:,off:off+W]*band*60)[...,None]*np.array([0.9,0.92,0.85])
    fr=np.clip(fr,0,255).astype(np.uint8)
    for (x,y,ph,r) in stars:
        b=0.5+0.5*np.sin(per(t,3)+ph)
        if b>0.6: cv2.circle(fr,(int(x),int(y)),int(r),(int(200*b),)*3,-1,cv2.LINE_AA)
    for (ox,ph0,sp,ph) in sparks:
        u=(t/DUR*sp*6+ph0)%1.0
        x=fx+ox+np.sin(per(t,4)+ph)*14*s; y=fy-20*s-u*300*s
        a=(1-u)
        cv2.circle(fr,(int(x),int(y)),max(1,int(2.2*s*(1-u*0.6))),(int(80*a),int(180*a),int(255*a)),-1,cv2.LINE_AA)
    # mata siluet pengintip berkedip
    for ex,ey in [(112,792),(119,792),(721,790),(727,790)]:
        blink=(np.sin(per(t,2)+ex)>-0.92)
        if blink: cv2.circle(fr,(int(ex*s),int(ey*s)),int(2*s),(150,230,255),-1,cv2.LINE_AA)
    # siluet melesat sekali per loop (detik 6.0-6.8)
    if 6.0<=t<=6.8:
        k=(t-6.0)/0.8; X=int(470*s+k*(W-470*s+200)); Y=int(708*s)
        layer=np.zeros((H,W),np.float32); h,w=sil.shape
        x0,x1=max(0,X),min(W,X+w); 
        if x1>x0: layer[Y:Y+h,x0:x1]=sil[:,x0-X:x1-X]/255
        ks=int(90*s)|1; streak=cv2.blur(layer,(ks,1))
        m=np.maximum(layer,streak*0.8)[...,None]
        fr=(fr*(1-0.92*m)).astype(np.uint8)

    # warga desa membawa obor berjalan di kejauhan (detik 4-26), kiri->kanan di balik pohon
    if 4.0<=t<=26.0:
        k=(t-4.0)/22.0
        for j in range(4):
            X=int(600+k*(W-600+260*s)-j*70*s); Yb=int(842*s)
            hgt=int(58*s); bob=int(2*s*abs(np.sin(t*5.5+j)))
            if X<620 or X>W+60: continue
            # tubuh siluet
            cv2.ellipse(fr,(X,Yb-hgt+int(6*s)-bob),(int(5*s),int(6*s)),0,0,360,(10,8,8),-1,cv2.LINE_AA)
            pts=np.array([[X-int(8*s),Yb-hgt+int(13*s)-bob],[X+int(8*s),Yb-hgt+int(13*s)-bob],[X+int(9*s),Yb-int(22*s)-bob],[X+int(5*s),Yb],[X-int(5*s),Yb],[X-int(9*s),Yb-int(22*s)-bob]],np.int32)
            cv2.fillPoly(fr,[pts],(10,8,8),cv2.LINE_AA)
            st=np.sin(t*5.5+j)*4*s
            cv2.line(fr,(X-int(2*s),Yb-int(6*s)),(int(X-2*s+st),Yb+int(4*s)),(10,8,8),max(2,int(3*s)))
            cv2.line(fr,(X+int(2*s),Yb-int(6*s)),(int(X+2*s-st),Yb+int(4*s)),(10,8,8),max(2,int(3*s)))
            # obor
            hx,hy=X+int(10*s),Yb-hgt+int(4*s)-bob
            cv2.line(fr,(X+int(6*s),Yb-hgt+int(22*s)-bob),(hx,hy),(20,30,40),max(2,int(2*s)))
            fl=0.8+0.2*np.sin(t*23+j*2)
            cv2.circle(fr,(hx,hy-int(3*s)),int(4*s*fl),(90,200,255),-1,cv2.LINE_AA)
            cv2.circle(fr,(hx,hy-int(5*s)),int(2*s*fl),(180,240,255),-1,cv2.LINE_AA)
            g=np.zeros((int(120*s),int(120*s)),np.float32); c=g.shape[0]//2
            cv2.circle(g,(c,c),int(14*s),1.0,-1); g=cv2.GaussianBlur(g,(0,0),18*s/1.4)*0.55*fl
            y0,x0=hy-c,hx-c
            ya,yb_,xa,xb=max(0,y0),min(H,y0+g.shape[0]),max(0,x0),min(W,x0+g.shape[1])
            if yb_>ya and xb>xa:
                gg=g[ya-y0:yb_-y0,xa-x0:xb-x0][...,None]*np.array([60,150,255])
                fr[ya:yb_,xa:xb]=np.clip(fr[ya:yb_,xa:xb].astype(np.float32)+gg,0,255).astype(np.uint8)
    p.stdin.write(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB).tobytes())
p.stdin.close(); p.wait()
