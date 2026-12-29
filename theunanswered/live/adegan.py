# adegan tambahan: gambar Flow -> gaya komik (tinta + warna rata + palet teal/amber) + topeng gerak otomatis
import cv2,numpy as np
O='overlay/img/'; A='../rebranding/aset_flow/'; K='../praproduksi/2026-12-29-1/aset_komik/'
SC={'buku':A+'sp_membaca_buku.jpg','berkas':A+'sp_berkas.jpg','dinding':A+'sp_kaca_pembesar_dinding.jpg','lemari':A+'sp_kaca_pembesar_lemari.jpg',
'bisik':A+'sp_koridor_ssst_buku.jpg','jauh':A+'sp_koridor_308.jpg','cermin':A+'s_cermin_wanita.jpg','pintu':A+'s_pintu_308.jpg','koran':A+'s_koran_tua.jpg',
'hotel':A+'s_hotel_tebing.jpg','jendela':A+'s_jendela_hijau.jpg','pantai':A+'s_pria_pantai.jpg','gelap':K+'lorong_lampu.jpg'}
g=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
def komik(I):
    J=I.copy()
    for _ in range(4): J=cv2.bilateralFilter(J,9,28,7)
    L=cv2.cvtColor(I,cv2.COLOR_BGR2LAB).astype(np.float32); l=L[...,0]
    lj=cv2.cvtColor(J,cv2.COLOR_BGR2LAB).astype(np.float32)
    # terang lokal diangkat supaya terbaca di HP, lalu dibuat bertingkat
    v=cv2.createCLAHE(2.2,(6,10)).apply(lj[...,0].astype(np.uint8)).astype(np.float32); v=lj[...,0]*.45+v*.55
    q=np.round(v/17)*17; v=v*.45+g(q,.7)*.55
    d=g(l,1.0)-.985*g(l,2.1); ink=np.clip(1+np.tanh(.75*(d-.1)),0,1)          # garis tinta
    e=np.clip((g(l,.9)-g(l,4.5))/22,-1,1)
    v=v*(.32+.68*ink)+np.clip(e,0,1)*26                                      # tinta + sorot tepi
    lj[...,0]=np.clip(v,0,255); a,b=lj[...,1]-128,lj[...,2]-128
    w=1/(1+np.exp(-(b-9)/3)); dark=np.clip(1-v/190,0,1)
    a2=a*1.35-(1-w)*9*(.4+dark); b2=b*1.3*(.55+.45*w)-(1-w)*5*(.4+dark)
    lj[...,1]=np.clip(a2+128,0,255); lj[...,2]=np.clip(b2+128,0,255)
    return cv2.cvtColor(lj.astype(np.uint8),cv2.COLOR_LAB2BGR)
if __name__=='__main__':
    T=[]
    for n,f in SC.items():
        I=cv2.imread(f); J=I if n=='gelap' else komik(I); h,w=J.shape[:2]
        F=I.astype(np.float32); B,G,R=[F[...,i] for i in range(3)]
        api=g(np.clip((R-175)/60,0,1)*np.clip((R-B-55)/60,0,1),5); api=np.clip(api*1.6,0,1)*.5
        syal=np.clip((R-G*1.75)/30,0,1)*np.clip((R-45)/40,0,1)*np.clip((150-G)/40,0,1); syal=np.clip(g(syal,9)*1.4,0,1)*.6*(1-api)
        yy,xx=np.mgrid[0:h,0:w].astype(np.float32); dep=np.clip(1-np.hypot((xx-w/2)/(w*.62),(yy-h*.55)/(h*.62)),0,1)*.65+.12
        if n in('pantai','hotel'):
            laut=np.clip((yy-(560 if n=='pantai' else 860))/120,0,1)*np.clip((1330-yy)/120,0,1)
            if n=='pantai': laut*=1-np.clip(g(cv2.ellipse(np.zeros((h,w),np.float32),(440,1000),(105,330),0,0,360,1,-1),14),0,1)
            else: laut*=np.clip((430-xx+(yy-900)*.35)/90,0,1)
            syal=laut*1.0
        cv2.imwrite(O+n+'.jpg',J,[1,88]); m=np.dstack([np.clip(v,0,1)*255 for v in(dep,api,syal,np.zeros_like(dep))]).astype(np.uint8)
        cv2.imwrite(O+n+'_m.png',cv2.resize(m,(197,349),interpolation=cv2.INTER_AREA))
        T.append(cv2.resize(J,(393,698),interpolation=cv2.INTER_AREA))
    T+=[T[0]*0]*(14-len(T)); cv2.imwrite('/tmp/w/kom.jpg',np.vstack([np.hstack(T[:7]),np.hstack(T[7:])]))
