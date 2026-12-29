// render makhluk 3D (alat/makhluk.js) menjadi overlay/mk/0..2.bin. Jalankan dari repo: python3 -m http.server 8899, lalu node alat/ekspor_makhluk.js
const fs=require('fs'),{execFileSync}=require('child_process'),{chromium}=require('/opt/node22/lib/node_modules/playwright');const D=__dirname+'/';
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-proxy-server','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:360,height:640}});p.on('pageerror',e=>console.log(e.message));
const mj=fs.readFileSync(D+'makhluk.js','utf8')+'\n'+fs.readFileSync(D+'../overlay/mesin.js','utf8');await p.route('**/mesin.js*',r=>r.fulfill({contentType:'text/javascript',body:mj}));
await p.goto('http://localhost:8899/theunanswered/live/overlay/index.html?tes&px=2.2');await p.waitForTimeout(4000);const T=[];for(let w=28;w<=58;w++)T.push(Math.max(3.21,(w+.5)/9));for(let i=0;i<87;i++)T.push(7.001+i/30);
for(const[i,k]of['kunti','bulu','rata','naga','topeng'].entries()){if(process.argv[2]&&!process.argv[2].split(',').includes(String(i)))continue;const F=[];for(const t of T){const r=await p.evaluate(([k,t])=>{const m=LIVE._mk(k,t);if(!m)return null;const a=LIVE.M.ekspor(m);let s='';for(let i=0;i<a.length;i+=32768)s+=String.fromCharCode(...a.subarray(i,i+32768));return[LIVE.M.MW,LIVE.M.MH,btoa(s)]},[k,t]);if(!r){console.log('kosong',k,t);continue}F.push(r)}
 fs.writeFileSync('/tmp/mk.json',JSON.stringify(F));execFileSync('python3',['-c',`
import json,base64,io,struct
from PIL import Image
F=json.load(open('/tmp/mk.json'));O=[]
for w,h,s in F:
    im=Image.frombytes('RGBA',(w,h),base64.b64decode(s)).transpose(Image.FLIP_TOP_BOTTOM);b=io.BytesIO();im.save(b,'WEBP',quality=80,alpha_quality=70,method=4);O.append(b.getvalue())
open('${D}../overlay/mk/${i}.bin','wb').write(struct.pack('<I',len(O))+struct.pack('<%dI'%len(O),*map(len,O))+b''.join(O));print('${k}',len(O),sum(map(len,O))//1024,'KB')`],{stdio:'inherit'})}
await b.close()})()
