# buat overlay/suara.js: kunci -> [durasi, bentuk gelombang 12/dtk (0-9)]
import glob,os,json,subprocess,numpy as np
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'overlay/');D={}
for f in sorted(glob.glob(O+'suara/*.mp3')):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','s16le','-ac','1','-ar','12000','-'],capture_output=True).stdout,np.int16)/32768.
    e=[float(np.sqrt((x[i:i+1000]**2).mean())) for i in range(0,len(x),1000)]; m=np.percentile(e,92)
    D[os.path.basename(f)[:-4]]=[round(len(x)/12000,2),''.join(str(int(min(9,max(0,v/m)**.7*9))) for v in e)]
open(O+'suara.js','w').write('window.SUARA='+json.dumps(D,separators=(',',':'))+';\n');print(len(D),'suara',round(sum(v[0] for v in D.values())),'dtk',sum(os.path.getsize(f) for f in glob.glob(O+'suara/*.mp3'))//1024,'KB')
