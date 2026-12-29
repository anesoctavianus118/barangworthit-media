import cv2, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
F='/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio[wght].ttf'
font=ImageFont.truetype(F,46); font.set_variation_by_name('Bold')
LINES=[(0.6,"Ada yang dari tadi cuma lihat-lihat ya? Tulis kotamu, aku ceritakan misteri di sana."),
       (5.6,"Kalian lihat siluet itu juga, kan? Ketik 'lihat' kalau iya.")]
def wrap(t,maxw):
    d=ImageDraw.Draw(Image.new('L',(1,1))); out=[]; cur=''
    for w in t.split():
        test=(cur+' '+w).strip()
        if d.textlength(test,font=font)>maxw and cur: out.append(cur); cur=w
        else: cur=test
    out.append(cur); return out
def bubble(text, nchars, tail):
    lines=wrap(text,600); shown=text[:nchars]
    # tampilkan per karakter (efek mengetik) tapi ukuran gelembung tetap
    lh=60; bw=680; bh=lh*len(lines)+60
    im=Image.new('RGBA',(bw+40,bh+90),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((20,20,20+bw,20+bh),radius=34,fill=(240,228,205,240),outline=(20,14,10,255),width=6)
    tx,ty=tail
    d.polygon([(tx,20+bh-4),(tx+60,20+bh-4),(tx+10,20+bh+70)],fill=(240,228,205,240),outline=(20,14,10,255))
    d.line([(tx+3,20+bh-3),(tx+57,20+bh-3)],fill=(240,228,205,240),width=8)
    left=nchars
    for i,l in enumerate(lines):
        part=l[:max(0,left)]; left-=len(l)+1
        d.text((50,48+i*lh),part,font=font,fill=(25,16,10,255))
    a=np.array(im); return cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA)
def over(dst,src,x,y,al):
    h,w=src.shape[:2]; w=min(w,dst.shape[1]-x); h=min(h,dst.shape[0]-y); src=src[:h,:w]; s=src[...,3:4].astype(np.float32)/255*al
    roi=dst[y:y+h,x:x+w].astype(np.float32); dst[y:y+h,x:x+w]=(roi*(1-s)+src[...,:3]*s).astype(np.uint8)
cap=cv2.VideoCapture(sys.argv[1])
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
i=0
while True:
    ok,fr=cap.read()
    if not ok: break
    t=i/FPS
    for st,txt in LINES:
        dur=len(txt)/16+1.8
        if st<=t<st+dur:
            n=int((t-st)*22); al=min(1,(t-st)/0.2,(st+dur-t)/0.3)
            b=bubble(txt,n,(170,0)); pop=1+0.08*max(0,1-(t-st)/0.15)
            if pop!=1: b=cv2.resize(b,None,fx=pop,fy=pop)
            over(fr,b,max(0,300-int((pop-1)*300)),640-b.shape[0],al)
    p.stdin.write(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB).tobytes()); i+=1
p.stdin.close(); p.wait()
