import json, numpy as np
from scipy.io import wavfile
sr,a=wavfile.read("narr_raw.wav"); a=a.astype(np.float32)/32768
al=json.load(open("align.json"))
INTRA, INTER, LEAD = 0.18, 0.42, 0.5
out=[np.zeros(int(LEAD*sr))]; t=LEAD; tl=[]
fade=int(0.012*sr)
for si,s in enumerate(al):
    seg_times=[]
    for ci,(c0,c1) in enumerate(s["chunks"]):
        x=a[int(max(0,c0-0.03)*sr):int(min(len(a)/sr,c1+0.06)*sr)].copy()
        x[:fade]*=np.linspace(0,1,fade); x[-fade:]*=np.linspace(1,0,fade)
        seg_times.append((t, t+len(x)/sr)); out.append(x); t+=len(x)/sr
        if ci<len(s["chunks"])-1:
            out.append(np.zeros(int(INTRA*sr))); t+=INTRA
    tl.append({"text":s["text"],"start":seg_times[0][0],"end":seg_times[-1][1],"chunks":seg_times})
    if si<len(al)-1:
        out.append(np.zeros(int(INTER*sr))); t+=INTER
out.append(np.zeros(int(2.5*sr))); y=np.concatenate(out)
wavfile.write("narr.wav",sr,(y*32767).astype(np.int16))
json.dump(tl,open("timeline.json","w"),indent=1)
print("total",round(len(y)/sr,2)); [print(f"{s['start']:6.2f}-{s['end']:6.2f} {s['text'][:50]}") for s in tl]
