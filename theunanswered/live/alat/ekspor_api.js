// lidah api untuk skin level: overlay/img/api_skin.webp (12 bingkai x 7 warna (4 skin + 3 juara))
const fs=require('fs'),{execFileSync}=require('child_process'),{chromium}=require('/opt/node22/lib/node_modules/playwright');const V=[[[1,.30,.05],[1,.80,.35]],[[.08,.38,1],[.62,.95,1]],[[.55,.10,1],[1,.62,1]],[[1,.55,.06],[1,.97,.72]],[[.95,.12,.62],[.35,1,.95]],[[.42,.52,.72],[1,1,1]],[[.75,.26,.10],[.45,1,.62]],[[.02,.45,.62],[.55,1,.92]]];
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-proxy-server','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('pageerror',e=>console.log(e.message.slice(0,900)));await p.goto('file://'+__dirname+'/pengelana.html');fs.mkdirSync('/tmp/w/p/api',{recursive:true});
for(let k=0;k<8;k++)for(let i=0;i<12;i++)fs.writeFileSync(`/tmp/w/p/api/${k}${String(i).padStart(2,'0')}.png`,Buffer.from((await p.evaluate(a=>gb(...a),[140,200,{mode:2,tp:0,fase:i/12*6.2831853,jalan:0,angkat:0,girang:0,nap:0,warna:V[k][0],warna2:V[k][1]}])).split(',')[1],'base64'));await b.close();
execFileSync('python3',['-c',`
from PIL import Image
import glob
L=sorted(glob.glob('/tmp/w/p/api/*.png'));A=Image.new('RGBA',(140*12,1600))
for i,f in enumerate(L):A.paste(Image.open(f),(i%12*140,i//12*200))
A.save('${__dirname}/../overlay/img/api_skin.webp','WEBP',quality=80,alpha_quality=75,method=5)
B=Image.new('RGBA',A.size,(30,38,46,255));B.alpha_composite(A);B.convert('RGB').save('/tmp/w/p/api.png')`],{stdio:'inherit'})})()
