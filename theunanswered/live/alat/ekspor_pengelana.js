// render pengelana & benda temuan 3D -> overlay/img/pg_0..5.webp (8x4 bingkai) dan benda.webp (7x2). Pakai: node alat/ekspor_pengelana.js [uji]
const fs=require('fs'),{execFileSync}=require('child_process'),{chromium}=require('/opt/node22/lib/node_modules/playwright');const uji=process.argv[2]=='uji',O=__dirname+'/../overlay/img/';
const V=[[[.30,.16,.10],[.62,.10,.07]],[[.13,.24,.20],[.70,.32,.08]],[[.17,.17,.30],[.36,.44,.62]],[[.34,.07,.08],[.75,.55,.22]],[[.24,.13,.34],[.80,.45,.12]],[[.16,.14,.13],[.65,.12,.08]]];
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-proxy-server','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('pageerror',e=>console.log(e.message.slice(0,900)));p.setDefaultTimeout(0);await p.goto('file://'+__dirname+'/pengelana.html');
const T=6.2831853,rm=(d,nm)=>{fs.mkdirSync('/tmp/w/p/'+d,{recursive:true});return '/tmp/w/p/'+d+'/'+nm+'.png'},sv=(f,s)=>fs.writeFileSync(f,Buffer.from(s.split(',')[1],'base64'));
const W=uji?150:184,H=uji?196:240;
for(let k=0;k<6;k++){const F=uji?[[1,0,0,1],[0,1,0,1],[0,0,1,1.2],[0,0,0,0]]:[];if(!uji)for(let r=0;r<4;r++)for(let i=0;i<8;i++)F.push([r==0?1:0,r==2?1:0,r==3?1:0,i/8*T]);
 for(const[i,f]of F.entries())sv(rm('k'+k,String(i).padStart(2,'0')),await p.evaluate(a=>gb(...a),[W,H,{mode:0,tp:k,fase:f[3],jalan:f[0],angkat:f[1],girang:f[2],nap:Math.sin(f[3]),warna:V[k][0],warna2:V[k][1]}]))}
const S=uji?150:230;for(let k=0;k<13;k++)sv(rm('b',String(k).padStart(2,'0')),await p.evaluate(a=>gb(...a),[S,S,{mode:1,tp:k,fase:0,jalan:0,angkat:0,girang:0,nap:0,warna:[1,1,1],warna2:[1,1,1]}]));await b.close();
execFileSync('python3',['-c',`
from PIL import Image
import glob
u=${uji?1:0}
def atl(d,c,o,bg=None):
    L=[Image.open(f) for f in sorted(glob.glob('/tmp/w/p/'+d+'/*.png'))][:c[0]*c[1]];w,h=L[0].size;A=Image.new('RGBA',(w*c[0],h*c[1]),bg or (0,0,0,0))
    for i,x in enumerate(L):A.paste(x,(i%c[0]*w,i//c[0]*h),x if bg else None)
    if o: A.save(o,'WEBP',quality=84,alpha_quality=80,method=5)
    return A
if u:
    R=[atl('k%d'%k,(4,1),None,(38,48,58,255)) for k in range(6)]+[atl('b',(7,2),None,(38,48,58,255))]
    W=1210;A=Image.new('RGB',(W,196*3+300));[A.paste(R[k],((k%2)*605,(k//2)*196)) for k in range(6)];A.paste(R[6],(0,588));A.save('/tmp/w/p/uji.png')
else:
    for k in range(6):atl('k%d'%k,(8,4),'${O}pg_%d.webp'%k)
    atl('b',(7,2),'${O}benda.webp')
`],{stdio:'inherit'})})()
