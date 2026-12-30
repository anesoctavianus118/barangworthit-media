// 112 benda -> img/benda.webp (11 x 10, 180px); 10 alat -> img/alat.webp (5 x 2, 230px); serta overlay/benda.js (nama, tingkat, kalimat)
const fs=require('fs'),{execFileSync}=require('child_process'),{chromium}=require('/opt/node22/lib/node_modules/playwright');const X=require('./benda_daftar.js'),O=__dirname+'/../overlay/';
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-proxy-server','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.setDefaultTimeout(0);p.on('pageerror',e=>console.log(e.message.slice(0,1500)));await p.goto('file://'+__dirname+'/pengelana.html');for(const d of['bn','al'])fs.rmSync('/tmp/w/p3/'+d,{recursive:true,force:true}),fs.mkdirSync('/tmp/w/p3/'+d,{recursive:true});
const sv=(f,s)=>fs.writeFileSync(f,Buffer.from(s.split(',')[1],'base64'));
if(process.argv[2]!='alat')for(const[i,x]of X.entries())sv('/tmp/w/p3/bn/'+String(i).padStart(3,'0')+'.png',await p.evaluate(a=>gb(...a),[320,320,{mode:1,tp:x.tp,fase:x.ny,jalan:x.ny>=1?1:0,angkat:0,girang:0,nap:x.ny*.6,warna:x.w,warna2:x.w2}]));
await b.close();

execFileSync('python3',['-c',`
from PIL import Image
import glob
for d,c,o in (('bn',11,'benda3'),):
    L=[Image.open(f) for f in sorted(glob.glob('/tmp/w/p3/%s/*.png'%d))]
    if not L: continue
    w=L[0].size[0];A=Image.new('RGBA',(w*c,w*((len(L)+c-1)//c)))
    for i,x in enumerate(L):A.paste(x,(i%c*w,i//c*w))
    A.save('${O}img/%s.webp'%o,'WEBP',quality=84,alpha_quality=80,method=5);B=Image.new('RGBA',A.size,(38,48,58,255));B.alpha_composite(A);B.convert('RGB').resize((A.size[0]*3//4,A.size[1]*3//4)).save('/tmp/w/p3/%s_uji.png'%o)
`],{stdio:'inherit'})})()
