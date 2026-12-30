"""Rapikan jeda narasi mentah (maks 0.26 dtk) + atempo, dan simpan peta potongan. python3 prep_narr.py raw.wav out.wav"""
import sys, re, subprocess, json, numpy as np
from scipy.io import wavfile
raw, out = sys.argv[1], sys.argv[2]
o = subprocess.run(["ffmpeg","-hide_banner","-i",raw,"-af","silencedetect=noise=-40dB:d=0.2","-f","null","-"],capture_output=True,text=True).stderr
ss=[float(x) for x in re.findall(r"silence_start: ([0-9.]+)",o)]; se=[float(x) for x in re.findall(r"silence_end: ([0-9.]+)",o)]
sr,a=wavfile.read(raw); a=a.astype(np.float32); D=len(a)/sr
ch=[];cur=0.0
for s,e in zip(ss,se):
    if s>cur+0.05: ch.append([cur,s])
    cur=e
if D>cur+0.05: ch.append([cur,D])
GAP=0.16; parts=[]; newch=[]; t=0.0
for i,(s,e) in enumerate(ch):
    s2=max(0,s-0.04); e2=min(D,e+0.05)
    seg=a[int(s2*sr):int(e2*sr)]; parts.append(seg); newch.append([t+ (s-s2), t+(s-s2)+(e-s)]); t+=len(seg)/sr
    if i<len(ch)-1: g=min(GAP,max(0.0,ch[i+1][0]-e-0.09)); parts.append(np.zeros(int(g*sr))); t+=g
y=np.concatenate(parts); wavfile.write('/home/claude/k30/np.wav',sr,y.astype(np.int16))
TEMPO=1.22
subprocess.run(['ffmpeg','-v','error','-y','-i','/home/claude/k30/np.wav','-af',f'atempo={TEMPO},loudnorm=I=-15:TP=-1.5','-ar','44100','-ac','1',out],check=True)
json.dump([[s/TEMPO,e/TEMPO] for s,e in newch],open(out+'.chunks.json','w'))
print(len(ch),'potongan', round(t/TEMPO,2),'dtk')
