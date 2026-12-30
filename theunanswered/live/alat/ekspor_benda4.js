// menggambar 42 barang tambahan lalu menggabungkannya ke img/benda4.webp (11 kolom x 14 baris x 320 px). Jalankan dengan server di :8899
const{chromium}=require('/opt/node22/lib/node_modules/playwright'),fs=require('fs'),{execSync}=require('child_process');(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-proxy-server','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('pageerror',x=>console.log('ERR',x.stack.slice(0,500)));await p.goto('http://localhost:8899/theunanswered/live/alat/benda4.html');await p.waitForFunction(()=>window.siap,null,{timeout:60000});fs.mkdirSync('/tmp/w/b4',{recursive:true});const n=await p.evaluate(()=>N);console.log(n);for(let i=0;i<n;i++)fs.writeFileSync(`/tmp/w/b4/${String(i).padStart(2,'0')}.png`,Buffer.from((await p.evaluate(i=>gambar(i),i)).split(',')[1],'base64'));await b.close();
fs.writeFileSync('/tmp/w/b4/g.py',`
from PIL import Image
import glob
a=Image.open('${__dirname}/../overlay/img/benda3.webp').convert('RGBA');W=Image.new('RGBA',(3520,4480));W.paste(a,(0,0))
for j,f in enumerate(sorted(glob.glob('/tmp/w/b4/*.png'))):
  k=112+j;W.paste(Image.open(f).convert('RGBA').resize((320,320),Image.LANCZOS),(k%11*320,k//11*320))
W.save('${__dirname}/../overlay/img/benda4.webp',quality=86,method=5)
c=W.crop((0,3200,3520,4480)).resize((1408,512));q=Image.new('RGBA',c.size,(58,40,104,255));q.alpha_composite(c);q.convert('RGB').save('/tmp/w/mu/b4.png')
`);execSync('python3 /tmp/w/b4/g.py')})()
