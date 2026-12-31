import sys, numpy as np, cv2, time
sys.argv=[sys.argv[0]]+sys.argv[1:]
import build as b
ts=[float(x) for x in sys.argv[2].split(',')]
ims=[]
for t in ts:
    t0=time.time(); f=b.frame(int(t*b.FPS))[0]; print(t, round(time.time()-t0,2), flush=True)
    s=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA); cv2.putText(s,f'{t:.1f}',(5,20),0,0.6,(0,255,0),2); ims.append(s)
while len(ims)%6: ims.append(np.zeros_like(ims[0]))
rows=[np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)]
cv2.imwrite(sys.argv[1],np.vstack(rows))
