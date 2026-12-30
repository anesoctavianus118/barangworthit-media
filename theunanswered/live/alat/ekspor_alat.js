// alat gali: overlay/img/alat.webp (5 x 1): sendok, spatula, sekop, cangkul, bor api
const fs=require('fs'),{execFileSync}=require('child_process'),{chromium}=require('/opt/node22/lib/node_modules/playwright');(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-proxy-server','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('pageerror',e=>console.log(e.message.slice(0,900)));await p.goto('file://'+__dirname+'/pengelana.html');fs.mkdirSync('/tmp/w/p/alat',{recursive:true});
for(let k=0;k<5;k++)fs.writeFileSync('/tmp/w/p/alat/'+k+'.png',Buffer.from((await p.evaluate(a=>gb(...a),[230,230,{mode:1,tp:13+k,fase:0,jalan:0,angkat:0,girang:0,nap:0,warna:[1,1,1],warna2:[1,1,1]}])).split(',')[1],'base64'));await b.close();
execFileSync('python3',['-c',`
from PIL import Image
A=Image.new('RGBA',(1150,230))
for i in range(5):A.paste(Image.open('/tmp/w/p/alat/%d.png'%i),(i*230,0))
A.save('${__dirname}/../overlay/img/alat.webp','WEBP',quality=84,method=5);B=Image.new('RGBA',A.size,(38,48,58,255));B.alpha_composite(A);B.convert('RGB').save('/tmp/w/p/alat.png')`],{stdio:'inherit'})})()
