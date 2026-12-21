import numpy as np, json, subprocess, re
from scipy.io import wavfile
SENT = """Sebuah kapal ditemukan terombang-ambing di tengah Samudra Atlantik.
Tanpa satu pun manusia di atasnya.
Namanya Mary Celeste.
Pada tujuh November 1872, kapal ini berangkat dari New York menuju Genoa, membawa sekitar seribu tujuh ratus tong alkohol.
Di dalamnya ada Kapten Benjamin Briggs, istrinya, putri mereka yang berusia dua tahun, dan tujuh awak kapal.
Pada empat Desember 1872, awak kapal Dei Gratia melihatnya hanyut di dekat Kepulauan Azores.
Mereka naik ke atas kapal.
Tidak ada seorang pun.
Kapal itu masih layak berlayar.
Tapi sekoci penyelamatnya hilang.
Persediaan makanan dan air untuk enam bulan masih ada.
Tidak ada tanda-tanda perkelahian.
Catatan terakhir di papan log bertanggal dua puluh lima November.
Dan saat muatan dibongkar, sembilan tong alkohol ternyata kosong.
Ada yang menduga, awak panik karena takut uap alkohol meledak.
Ada juga yang menduga, kapal dikira akan tenggelam.
Tapi semuanya hanya teori.
Sepuluh orang itu tidak pernah ditemukan.
Menurutmu, apa yang sebenarnya terjadi?""".split("\n")
out = subprocess.run(["ffmpeg","-hide_banner","-i","narr_raw.wav","-af","silencedetect=noise=-38dB:d=0.28","-f","null","-"],capture_output=True,text=True).stderr
ss=[float(x) for x in re.findall(r"silence_start: ([0-9.]+)",out)]; se=[float(x) for x in re.findall(r"silence_end: ([0-9.]+)",out)]
sr, a = wavfile.read("narr_raw.wav"); D=len(a)/sr
# potongan ucapan
chunks=[]; cur=0.0
for s,e in zip(ss,se):
    if s>cur+0.05: chunks.append((cur,s))
    cur=e
if D>cur+0.05: chunks.append((cur,D))
# rapikan potongan yang sangat kecil
chunks=[c for c in chunks if c[1]-c[0]>0.06]
L=[len(s) for s in SENT]; tot_speech=sum(e-s for s,e in chunks); rate=tot_speech/sum(L)
n,m=len(chunks),len(SENT)
INF=1e18; dp=np.full((m+1,n+1),INF); bk=np.zeros((m+1,n+1),int); dp[0,0]=0
for i in range(1,m+1):
    for j in range(i,n+1):
        for k in range(i-1,j):
            if dp[i-1,k]>=INF: continue
            dur=chunks[j-1][1]-chunks[k][0]
            c=dp[i-1,k]+(dur-L[i-1]*rate)**2
            if c<dp[i,j]: dp[i,j]=c; bk[i,j]=k
j=n; groups=[]
for i in range(m,0,-1):
    k=bk[i,j]; groups.append((k,j)); j=k
groups=groups[::-1]
res=[]
for (k,j),txt in zip(groups,SENT):
    res.append({"text":txt,"chunks":chunks[k:j]})
    print(f"{chunks[k][0]:6.2f}-{chunks[j-1][1]:6.2f} ({len(chunks[k:j])}) {txt}")
json.dump(res,open("align.json","w"))
