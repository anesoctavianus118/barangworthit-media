import cv2, numpy as np, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
F='/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio[wght].ttf'
fb=ImageFont.truetype(F,48); fb.set_variation_by_name('Bold')
ft=ImageFont.truetype(F,30); ft.set_variation_by_name('Bold')
# kata kunci diwarnai amber/merah: tandai dengan *kata*
LINES=[(0.6,"Ada yang dari tadi cuma *lihat-lihat* ya? Tulis *kotamu*, aku ceritakan misteri di sana."),
       (6.2,"Kalian lihat *siluet* itu juga, kan? Ketik *'lihat'* kalau iya.")]
CREAM=(240,226,196); AMBER=(255,190,70); RED=(235,80,60)
def tokens(t):
    out=[]
    for w in t.split():
        hl=w.startswith('*'); w2=w.strip('*')
        if w.endswith('*') or w.endswith('*,') or w.endswith('*.'): hl=True
        w2=w.replace('*','')
        out.append((w2,hl))
    return out
def layout(toks,maxw):
    d=ImageDraw.Draw(Image.new('L',(1,1))); lines=[[]]; cur=0; sp=d.textlength(' ',font=fb)
    for w,hl in toks:
        lw=d.textlength(w,font=fb)
        if cur+lw>maxw and lines[-1]: lines.append([]); cur=0
        lines[-1].append((w,hl,cur)); cur+=lw+sp
    return lines
def card(text,n,t):
    toks=tokens(text); lines=layout(toks,640)
    lh=64; bw=720; bh=lh*len(lines)+70; pad=40
    im=Image.new('RGBA',(bw+pad*2,bh+pad*2+60),(0,0,0,0))
    # cahaya amber berdenyut di belakang
    glow=Image.new('RGBA',im.size,(0,0,0,0)); g=ImageDraw.Draw(glow)
    fl=0.75+0.25*math.sin(t*7)*math.sin(t*3.1+1)
    g.rounded_rectangle((pad,pad,pad+bw,pad+bh),radius=28,fill=(255,150,40,int(150*fl)))
    glow=glow.filter(ImageFilter.GaussianBlur(22)); im.alpha_composite(glow)
    d=ImageDraw.Draw(im)
    # panel kaca gelap + bingkai emas ganda
    d.rounded_rectangle((pad,pad,pad+bw,pad+bh),radius=28,fill=(14,18,24,225))
    d.rounded_rectangle((pad,pad,pad+bw,pad+bh),radius=28,outline=(200,150,60,255),width=4)
    d.rounded_rectangle((pad+10,pad+10,pad+bw-10,pad+bh-10),radius=20,outline=(120,80,30,200),width=2)
    # ornamen sudut (belah ketupat)
    for cx,cy in [(pad,pad),(pad+bw,pad),(pad,pad+bh),(pad+bw,pad+bh)]:
        d.polygon([(cx,cy-12),(cx+12,cy),(cx,cy+12),(cx-12,cy)],fill=(230,170,60,255))
    # ekor ke lentera
    tx=pad+150
    d.polygon([(tx,pad+bh-3),(tx+56,pad+bh-3),(tx+8,pad+bh+58)],fill=(14,18,24,235))
    d.line([(tx,pad+bh),(tx+8,pad+bh+58),(tx+56,pad+bh)],fill=(200,150,60,255),width=4)
    # papan nama
    nm="SANG PENJAGA"; nw=d.textlength(nm,font=ft)+40
    d.rounded_rectangle((pad+30,pad-24,pad+30+nw,pad+22),radius=10,fill=(150,30,28,255),outline=(230,170,60,255),width=3)
    d.text((pad+50,pad-20),nm,font=ft,fill=(255,235,200,255))
    # teks mengetik
    left=n
    for i,ln in enumerate(lines):
        for w,hl,x in ln:
            if left<=0: break
            part=w[:left]; left-=len(w)+1
            col=AMBER if hl else CREAM
            d.text((pad+40+x,pad+40+i*lh),part,font=fb,fill=col+(255,))
    # kursor api berkedip
    a=np.array(im); return cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA)
def over(dst,src,x,y,al):
    h,w=src.shape[:2]; x=int(x); y=int(y)
    w=min(w,dst.shape[1]-x); h=min(h,dst.shape[0]-y); src=src[:h,:w]
    s=src[...,3:4].astype(np.float32)/255*al
    roi=dst[y:y+h,x:x+w].astype(np.float32); dst[y:y+h,x:x+w]=(roi*(1-s)+src[...,:3]*s).astype(np.uint8)
cap=cv2.VideoCapture(sys.argv[1])
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
i=0; rng=np.random.default_rng(3)
while True:
    ok,fr=cap.read()
    if not ok: break
    t=i/FPS
    for st,txt in LINES:
        plain=txt.replace('*',''); dur=len(plain)/15+2.0
        if st<=t<st+dur:
            n=int((t-st)*24); k=(t-st)
            al=min(1,k/0.25,(st+dur-t)/0.35)
            b=card(txt,n,t)
            sc=1+0.12*max(0,1-k/0.18)   # pop
            if sc!=1: b=cv2.resize(b,None,fx=sc,fy=sc)
            bob=6*math.sin(t*2.2)
            over(fr,b,270-(b.shape[1]-800)//2, 820-b.shape[0]+bob+ (1-min(1,k/0.25))*40, al)
            # bara kecil keluar dari tepi panel
            for j in range(6):
                u=((t*0.8+j/6)%1); x=int(300+j*120+20*math.sin(t*3+j)); y=int(820-60-u*120)
                cv2.circle(fr,(x,y),3,(60,170,255),-1,cv2.LINE_AA)
    p.stdin.write(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB).tobytes()); i+=1
p.stdin.close(); p.wait()
