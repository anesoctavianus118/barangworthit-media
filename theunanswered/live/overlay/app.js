(()=>{
const C=window.CFG,$=i=>document.getElementById(i),q=new URLSearchParams(location.search);
if(q.has('jual'))C.JUALAN_AKTIF=true;
const g=$('c').getContext('2d');g.imageSmoothingEnabled=false;
const W=270,H=480,TAU=6.2832,rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0];
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),ez=v=>{v=cl(v);return v*v*(3-2*v)};
const img=n=>{const i=new Image;i.src='img/'+n+'.png';return i},BG=img('latar'),SP=img('penjaga');
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d',{willReadFrequently:true});x.imageSmoothingEnabled=false;return[c,x]};
const fit=()=>{const k=Math.min(innerWidth/1080,innerHeight/1920);$('s').style.transform=`scale(${k})`};fit();addEventListener('resize',fit);

/* ---------- suara (sintesis, tanpa file) ---------- */
let A,vol;try{A=new AudioContext;vol=A.createGain();vol.gain.value=C.SUARA_EFEK;vol.connect(A.destination)}catch(e){}
const nb=A&&(()=>{const b=A.createBuffer(1,A.sampleRate*2,A.sampleRate),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;return b})();
function noise(f0,f1,dur,v,type='bandpass',Q=1){if(!A||A.state!='running')return;const s=A.createBufferSource(),f=A.createBiquadFilter(),e=A.createGain(),t=A.currentTime;s.buffer=nb;s.loop=true;f.type=type;f.Q.value=Q;f.frequency.setValueAtTime(f0,t);f.frequency.exponentialRampToValueAtTime(f1,t+dur);e.gain.setValueAtTime(.0001,t);e.gain.linearRampToValueAtTime(v,t+dur*.3);e.gain.exponentialRampToValueAtTime(.0001,t+dur);s.connect(f).connect(e).connect(vol);s.start(t,Math.random());s.stop(t+dur)}
function tone(f0,f1,dur,v){if(!A||A.state!='running')return;const o=A.createOscillator(),e=A.createGain(),t=A.currentTime;o.frequency.setValueAtTime(f0,t);o.frequency.exponentialRampToValueAtTime(f1,t+dur);e.gain.setValueAtTime(v,t);e.gain.exponentialRampToValueAtTime(.0001,t+dur);o.connect(e).connect(vol);o.start(t);o.stop(t+dur)}
const whoosh=()=>noise(300,1600,.9,.35),boom=()=>{tone(75,32,1.4,.6);noise(200,60,1.2,.4,'lowpass')},klik=()=>noise(2600,1800,.05,.25);

/* ---------- keadaan ---------- */
const S={};const reset=()=>Object.assign(S,{front:[],hilang:0,x:0,y:0,sc:1,flip:0,a:1,sink:0,diss:0,tint:null,ta:0,flame:[255,160,50],fire:0,dark:0,shake:0});reset();
let P=[];const add=o=>{if(P.length<900)P.push(Object.assign({vx:0,vy:0,g:0,l:1,s:1,t:0},o))};
const [fc,fx]=mk(W*2,60);{const d=fx.createImageData(W*2,60);for(let y=0;y<60;y++)for(let x=0;x<W*2;x++){const u=x/(W*2)*TAU,n=Math.sin(u*3+y*.09)+Math.sin(u*7+1.7-y*.13)*.7+Math.sin(u*13+y*.21)*.4,i=(y*W*2+x)*4;d.data[i]=150;d.data[i+1]=172;d.data[i+2]=178;d.data[i+3]=Math.max(0,Math.round((n+1)*3.2)*7*Math.sin(y/60*3.14))}fx.putImageData(d,0,0)}
/* api piksel */
const FW=44,FH=60,F=new Uint8Array(FW*FH),[ac,ax]=mk(FW,FH),PALS={
 api:[[90,20,20],[160,40,20],[215,80,25],[245,130,35],[255,185,70],[255,235,160]],
 teal:[[10,40,60],[20,85,100],[30,140,150],[70,200,200],[140,240,230],[230,255,250]],
 ungu:[[45,15,70],[90,30,130],[140,55,190],[190,100,235],[225,160,255],[250,230,255]],
 merah:[[50,5,15],[110,10,25],[175,20,40],[230,50,60],[255,120,110],[255,220,200]]};
let pal='api';
function fire(){for(let x=0;x<FW;x++){const d=Math.abs(x-FW/2)/(FW/2);F[(FH-1)*FW+x]=d<.72?(Math.random()<.93?36:18)*(1-d*.4):0}
 for(let y=0;y<FH-1;y++)for(let x=0;x<FW;x++){const v=F[(y+1)*FW+x],n=cl(x+(Math.random()*3|0)-1,0,FW-1);F[y*FW+n]=Math.max(0,v-(Math.random()*(S.fire>0?1.25:1.7)|0)-(Math.abs(x-FW/2)>12&&Math.random()<.45?1:0))}
 const d=ax.createImageData(FW,FH),p=PALS[pal];for(let i=0;i<F.length;i++){const v=F[i];if(v<5)continue;const c=p[Math.min(5,(v-5)/5.4|0)];d.data.set([c[0],c[1],c[2],255],i*4)}ax.putImageData(d,0,0)}
const glow=(x,y,r,c,a)=>{const k=g.createRadialGradient(x,y,0,x,y,r);k.addColorStop(0,`rgba(${c},${a})`);k.addColorStop(1,`rgba(${c},0)`);g.globalCompositeOperation='lighter';g.fillStyle=k;g.fillRect(x-r,y-r,r*2,r*2);g.globalCompositeOperation='source-over'};
const px=(x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(Math.round(x),Math.round(y),w,h)};

/* ---------- Sang Penjaga ---------- */
const [tc,tx]=mk(W,H),DN=new Float32Array(W*H).map(()=>Math.random());
function sprite(t){tx.clearRect(0,0,W,H);const b=Math.sin(t*1.7)>.1?1:0,n=Math.sin(t*.55)>.75?1:0;
 tx.drawImage(SP,0,325,W,H-325,0,325,W,H-325);
 tx.drawImage(SP,63,262,W-63,64,63,262+b,W-63,64);tx.drawImage(SP,0,200,W,63,n,200+b,W,63);
 for(let x=40;x<63;x++){const k=(63-x)/23;tx.drawImage(SP,x,262,1,64,x,262+b+Math.round(Math.sin(t*3.1-x*.33)*2.6*k),1,64)}
 if(S.tint){tx.globalCompositeOperation='source-atop';tx.fillStyle=`rgba(${S.tint},${S.ta})`;tx.fillRect(0,0,W,H);tx.globalCompositeOperation='source-over'}
 if(S.diss>0){const d=tx.getImageData(40,205,135,220);for(let y=0;y<220;y++)for(let x=0;x<135;x++)if(DN[(y>>1)*W+(x>>1)]<S.diss)d.data[(y*135+x)*4+3]=0;tx.putImageData(d,40,205)}}
function drawSP(t){if(S.a<=0||S.diss>=1||S.sc<.02)return;sprite(t);g.save();g.globalAlpha=S.a;
 if(S.sink>0){g.beginPath();g.rect(0,0,W,419);g.clip()}
 g.translate(108+S.x,420+S.y+S.sink);g.scale(S.sc*(S.flip?-1:1),S.sc);g.translate(-108,-420);g.drawImage(tc,0,0);g.restore();
 const lx=108+S.x+(S.flip?1:-1)*1*S.sc,ly=420+S.y+S.sink-171*S.sc,f=.55+.1*Math.sin(t*11)+.07*Math.sin(t*23);
 if(S.sink<150&&S.diss<.6){glow(lx,ly,(26+bicara*10)*S.sc+4,S.flame,(f+bicara*.3)*S.a);glow(lx,ly,75*S.sc,S.flame,.2*S.a)}}
let bicara=0;
const head=()=>[108+S.x,420+S.y+S.sink-171*S.sc];

/* ---------- potongan gambar ---------- */
const ART={foto:["wwwwwww","wddddgw","wdgdddw","wdggddw","wggggdw","wwwwwww"],kunci:[".yyy...","y...y..","y...y..",".yyy...","..y....","..yy...","..y....","..yy..."],jimat:["..y..",".y.y.","yyyyy","yryry","yyryy","yryry",".yyy."],
 hati:[".rr..rr.","rrrrrrrr","rwrrrrrr","rrrrrrrr",".rrrrrr.","..rrrr..","...rr..."],tanya:[".yyyy.","yy..yy","....yy","..yyy.","..yy..","......","..yy.."],
 gulung:["yyyyyyyy",".wwwwww.",".wddddw.",".wwwwww.",".wdddww.",".wwwwww.","yyyyyyyy"],uang:["eeeeeee","evvyvve","evyyyve","evvyvve","eeeeeee"],
 anjing:["..........kk.k",".........kkkkk",".........kokok","k........kkkkkk","kk.......kkkkk.",".kkkkkkkkkkkk..","..kkkkkkkkkkk..","..kkkkkkkkkkk..","..kkkkkkkkkk...","..kk.kk.kk.kk..","..kk.kk.kk.kk.."],
 duduk:["...kk.k..","...kkkkk.","...kokok.","...kkkkkk","...kkkkk.","..kkkk...",".kkkkkk..",".kkkkkkk.","kkkkkkkk.","k.kkkkkkk"]};
const COL={w:'#e9dfc4',d:'#4a4436',g:'#8c9a94',y:'#f2c230',r:'#d8323c',e:'#2f6b4a',v:'#7fb58c',k:'#05070a',o:'#ffd36b'};
const art=(n,x,y,s=1,al=1,flip)=>{if(n=='anjing'||n=='duduk'){g.globalAlpha=al*.75;ART[n].forEach((r,j)=>[...r].forEach((c,i)=>{if(c!='.'){px(x+i*s-1,y+j*s-1,s+2,s+2,'#8a4a20')}}))}g.globalAlpha=al;const a=ART[n],w=a[0].length;a.forEach((r,j)=>[...r].forEach((c,i)=>{if(c!='.')px(x+(flip?(w-1-i):i)*s,y+j*s,s,s,COL[c])}));g.globalAlpha=1};
function vortex(x,y,rx,ry,t,k){if(k<=0)return;rx*=k;ry*=k;const Y=Math.ceil(ry);
 for(let j=-Y;j<=Y;j++){const w=Math.sqrt(Math.max(0,1-(j/ry)**2))*rx;for(let i=-Math.ceil(w);i<=w;i++){const u=i/rx,v=j/ry,r=Math.hypot(u,v),a=Math.atan2(v,u),z=Math.sin(a*3+r*9-t*5)+Math.sin(a*2-r*14-t*3)*.6;
  px(x+i,y+j,1,1,r>.9?(Math.random()<.5?'#ff6a70':'#c4283a'):r<.16?'#e8fffb':z>.7?'#7ff0e0':z>0?'#2aa7a6':z>-.7?'#145a6b':'#0a2534')}}
 for(let n=0;n<3;n++){let a=rnd(0,TAU),r=1;for(let m=0;m<7;m++){px(x+Math.cos(a)*rx*r,y+Math.sin(a)*ry*r,2,1,'#ff9aa0');r+=.06;a+=rnd(-.12,.12)}}
 glow(x,y,Math.max(rx,ry)*1.7,[40,190,190],.28*k)}
const asap=(n,c,o={})=>{const[x,y]=[108+S.x,330+S.y];for(let i=0;i<n;i++)add({x:x+rnd(-32,32)*S.sc,y:y+rnd(-70,80)*S.sc,vx:rnd(-14,14),vy:rnd(-34,-6),l:rnd(.7,1.8),s:pick([2,3,4]),c:pick(c),...o})};

/* ---------- animasi gift: intro → cerita → penutup ---------- */
const once=(e,k,f)=>{if(!e[k]){e[k]=1;f()}};
const FX={
 api:{i:.8,o:.8,f(e,t,p,d){pal='teal';S.flame=[60,220,210];if(Math.random()<.4)add({x:head()[0]+rnd(-6,6),y:head()[1],vy:-30,vx:rnd(-8,8),l:1,c:'#7ff0e0'})}},
 hati:{i:1,o:1,f(e,t,p,d){const[x,y]=head(),k=ez(t/.8),h=(t%2.4)<1.4;S.front.push(()=>{glow(x,y-52,34,h?[255,60,80]:[255,200,60],.4*k);art(h?'hati':'tanya',x-(h?8:6),y-26-34*k-Math.sin(t*4)*2,2,k*(1-ez((t-d+1)/1)))});if(Math.random()<.3)add({x:x+rnd(-14,14),y:y-20,vy:-22,vx:rnd(-10,10),l:1.2,s:2,c:'#ff6a78'})}},
 es:{i:1.5,o:1.2,f(e,t,p,d){const k=ez(t/1.5)*(1-ez((t-d+1.2)/1.2));S.tint=[190,225,245];S.ta=.42*k;S.flame=[130,205,255];for(let i=0;i<3;i++)add({x:rnd(-20,W),y:rnd(120,420),vx:rnd(30,70),vy:rnd(4,16),l:rnd(.8,1.8),s:pick([1,1,2]),c:pick(['#e8f6ff','#a9d6ea'])});g.fillStyle=`rgba(120,190,220,${.12*k})`;g.fillRect(0,0,W,H)}},
 parfum:{i:1.5,o:1.2,f(e,t){pal='ungu';S.flame=[190,110,255];for(let n=0;n<3;n++){const a=t*2.4+n*2.1,r=52+Math.sin(t+n)*8;add({x:108+Math.cos(a)*r,y:330+Math.sin(a)*22-((t*22+n*40)%110)+40,vy:-8,l:1.3,s:3,c:pick(['#8c37be','#be64eb','#5a1e82'])})}
  const k=cl(t/2);siluet(42-k*70,262,t,1);siluet(248+k*50,264,t,1)}},
 corgi:{i:2.2,o:1.6,f(e,t,p,d){const o=ez((t-d+1.6)/1.6);if(t<2){const x=-34+ez(t/2)*218;art('anjing',x*.82,424-Math.abs(Math.sin(t*14))*4,2);if(Math.random()<.5)add({x:x*.82,y:446,vy:-6,l:.5,s:2,c:'#1a2226'})}else{art('duduk',152,424+(Math.sin(t*9)>0?0:1),2,1-o);if(o>0&&Math.random()<.8)add({x:152+rnd(0,18),y:rnd(424,444),vy:-24,l:1,s:2,c:'#0b0f12'})}glow(166,434,24,[255,170,60],.12)}},
 mawar:{i:1.6,o:1,f(e,t,p,d){e.v=e.v||pick(['foto','kunci','jimat']);const k=ez(t/1.6),o=ez((t-d+1)/1),x=104+k*54,y=306-Math.sin(k*3.14)*26+k*-14+Math.sin(t*3)*1.5;S.front.push(()=>{glow(x+5,y+5,26,[255,200,90],.4*(1-o));art(e.v,x-2,y,2,k*(1-o))})}},
 donat:{i:2.2,o:1.4,f(e,t,p,d){e.v=e.v||pick(['kunci','jimat','foto','gulung']);once(e,'w',whoosh);const o=ez((t-d+1.4)/1.4),k=ez(t/1.2)*(1-o);vortex(160,286,17,24,t,k);const u=ez((t-1.2)/1);if(u>0)art(e.v,153,286-u*24+Math.sin(t*3),2,u*(1-o))}},
 topi:{i:2.6,o:2.4,f(e,t,p,d){const pr=()=>asap(90,['#14191d','#2a3238','#46525a','#ff9a3c','#ffd070']),T=(t0,to)=>{const u=t-t0;if(u<0)return;if(u<.7)S.diss=ez(u/.7);else{to();S.diss=1-ez((u-.7)/.8)}};
  S.dark=.3*ez(t)*(1-ez((t-d+.8)/.8));const far=()=>{S.x=104;S.y=-90;S.sc=.6;S.flip=1};
  if(t<d-2.2){once(e,'a',()=>{whoosh();pr()});T(.2,far);if(t>.9)once(e,'b',pr)}else{far();once(e,'c',()=>{whoosh();pr()});T(d-2.1,()=>Object.assign(S,{x:0,y:0,sc:1,flip:0}));if(t>d-1.4)once(e,'d',pr)}}},
 uang:{i:3,o:2.6,f(e,t,p,d){once(e,'a',boom);const dn=ez(t/2.6),up=ez((t-d+2.4)/2.2);if(up>0)once(e,'b',boom);S.sink=230*(dn-up);S.shake=(t<2.6||(up>0&&up<1))?2:0;
  g.fillStyle='#020304';const k=Math.min(1,dn*4)*(1-ez((t-d+.5)/.5));for(let j=-7;j<=7;j++){const w=Math.sqrt(1-(j/7.5)**2)*62*k;px(108-w,414+j,w*2,1,j<-5?'#3a2417':'#020304')}
  if(t<d-6&&Math.random()<.6)add({x:rnd(10,250),y:-6,vy:rnd(75,120),vx:rnd(-12,12),l:8,art:'uang',w:rnd(0,6)});if(S.shake)for(let i=0;i<4;i++)add({x:108+rnd(-60,60),y:414,vy:rnd(-50,-15),vx:rnd(-20,20),g:90,l:1,s:2,c:pick(['#5a3a22','#3a2417','#7a5232'])})}},
 portal:{i:4.4,o:4.2,f(e,t,p,d){const inn=ez((t-1.6)/1.8),back=ez((t-d+3.2)/1.6),dim=ez((t-3.2)/1)*(1-ez((t-d+4)/.9));once(e,'a',()=>{boom();whoosh()});
  if(dim>0){g.globalAlpha=dim;dunia(t);g.globalAlpha=1;S.hilang=dim}
  const k=ez(t/1.6)*(1-ez((t-d+1.4)/1.2));S.shake=k<1&&t<2?1:0;vortex(176,250,40,72,t,k);
  if(t<d-3.2){S.x=68*inn;S.y=-126*inn;S.sc=1-inn;S.tint=[90,230,220];S.ta=.6*inn}
  else{once(e,'b',whoosh);const b=back;S.x=68*(1-b);S.y=-126*(1-b);S.sc=b;S.tint=[90,230,220];S.ta=.6*(1-b);if(b>.95){S.front.push(()=>{glow(162,296,34,[255,205,90],.45);art('gulung',154,284+Math.sin(t*3)*1.5,2)})}}}},
 semesta:{i:7,o:4.2,f(e,t,p,d){once(e,'a',boom);pal='merah';const k=ez(t/2.2)*(1-ez((t-d+3)/2));S.shake=t<2.4?2:0;let x=135;
  for(let y=0;y<250;y++){x+=Math.sin(y*.37)*1.6+Math.sin(y*.11)*.9;const w=k*(11-y/26)*(1+.25*Math.sin(y*.5+t*9));if(w>0){px(x-w-2,y,w*2+4,1,'#c4283a');px(x-w,y,w*2,1,'#ffb060');px(x-w*.5,y,w,1,'#fff6d8')}}
  glow(135,60,190,[255,120,60],.35*k);if(Math.random()<.6*k)add({x:135+rnd(-20,20),y:rnd(0,150),vx:rnd(-90,90),vy:rnd(60,150),l:1.4,s:2,c:pick(['#ffd070','#ff7a50','#fff6d8'])});
  if(t>2.6)FX.portal.f(e.p||(e.p={}),t-2.6,0,d-2.6)}}
};
function siluet(x,y,t,r){g.save();g.globalAlpha=.95;const s=Math.sin(t*16)*4;px(x-2,y,5,6,'#040608');px(x-4,y+6,9,13,'#040608');px(x-4+s,y+19,3,12,'#040608');px(x+2-s,y+19,3,12,'#040608');px(x-7-s*.6,y+8,3,10,'#040608');px(x+6+s*.6,y+8,3,10,'#040608');g.restore()}
/* suasana sepi: warga berobor, Banaspati, sayap di bulan, Si Penunggu Beringin */
let su=null,suNext=14,suI=0;
const SUASANA={
 obor:{d:22,f(t){for(let j=0;j<4;j++){const x=206+t/22*92-j*18,b=Math.abs(Math.sin(t*5.5+j))|0,s=Math.sin(t*5.5+j)*2;if(x<206||x>W+8)continue;g.globalAlpha=cl((x-206)/14);px(x-2,269-b,4,4,'#07090b');px(x-3,273-b,6,9,'#07090b');px(x-2+s,282,2,6,'#07090b');px(x+1-s,282,2,6,'#07090b');px(x+5,266-b,1,9,'#3a2a18');px(x+4,263-b,3,3,'#ffb84a');px(x+5,262-b,1,2,'#fff0b0');g.globalAlpha=1;glow(x+5,264,15,[255,150,50],.35+.1*Math.sin(t*23+j*2))}}},
 banaspati:{d:11,f(t){const x=-20+t/11*310,y=236+Math.sin(t*1.7)*16;glow(x,y,34,[255,90,30],.5);for(let i=0;i<3;i++)add({x:x+rnd(-4,4),y:y+rnd(-3,3),vx:rnd(-16,-6),vy:rnd(-22,-6),l:rnd(.4,.9),s:pick([2,3]),c:pick(['#ff7a28','#ffb84a','#c8321e'])});px(x-4,y-4,8,8,'#ffcf5a');px(x-3,y-2,2,2,'#3a0c06');px(x+1,y-2,2,2,'#3a0c06');px(x-2,y+2,4,1,'#3a0c06')}},
 sayap:{d:7,f(t){const x=300-t/7*340,y=66+Math.sin(t*1.2)*6,w=Math.sin(t*5)*9;g.fillStyle='rgba(4,5,9,.94)';for(const k of[-1,1]){g.beginPath();g.moveTo(x,y);g.lineTo(x+k*14,y-6-w);g.lineTo(x+k*34,y-w*.4);g.lineTo(x+k*24,y+2);g.lineTo(x+k*13,y+3);g.closePath();g.fill()}g.fillRect(x-3,y-3|0,6,11)}},
 beringin:{d:9,f(t){const a=ez(t/1.6)*(1-ez((t-7.2)/1.6)),k=Math.sin(t*2.1)>-.9?1:0;g.globalAlpha=a*k;px(201,176,6,4,'#8dff7a');px(219,176,6,4,'#8dff7a');px(203,177,2,3,'#0b2a10');px(221,177,2,3,'#0b2a10');g.globalAlpha=1;glow(204,178,16,[80,255,90],.4*a*k);glow(222,178,16,[80,255,90],.4*a*k)}}
};
const [dc,dx]=mk(W,H/2|0);
function dunia(t){for(let j=0;j<240;j+=2)for(let i=0;i<W;i+=3){const u=(i-135)/135,v=(j*2-250)/250,r=Math.hypot(u,v)+.02,a=Math.atan2(v,u),z=Math.sin(a*4+6/r**.6-t*2)+Math.sin(a*2-9*r+t*1.4)*.7;dx.fillStyle=z>.9?'#2f8f92':z>.2?'#175463':z>-.6?'#0d2f3f':'#081a26';dx.fillRect(i,j,3,2)}g.drawImage(dc,0,0,W,480);
 for(let n=0;n<7;n++){const a=t*.25+n*.9,r=70+n*13;const x=135+Math.cos(a)*r,y=280+Math.sin(a)*r*.8;px(x-7,y-10,14,20,'#4d5a58');px(x-5,y-8,10,3,'#7d8b85');px(x-5,y-2,10,2,'#2f3937');px(x-5,y+4,10,2,'#2f3937')}}

/* ---------- antrean & teks ---------- */
let Q=[],cur=null,sela=0;const TIER={api:0,hati:0,es:1,parfum:1,corgi:1,mawar:1,donat:2,topi:3,uang:4,portal:5,semesta:6},MAX={api:4,hati:5,es:6,parfum:6,corgi:7,mawar:7,donat:15,topi:20,uang:20,portal:40,semesta:44},last={};
const nama=s=>{s=String(s||'').normalize('NFKC').replace(/[\p{C}\u202a-\u202e]/gu,'').trim();const k=s.toLowerCase().replace(/[^a-z]/g,'');if(!s||/https?:|www\.|\.com|\d{8,}/i.test(s)||C.NAMA_TERLARANG.some(b=>k.includes(b)))return'teman misterius';return[...s].slice(0,20).join('')};
function cerita(k){if(k=='semesta')k='portal';const a=C.CERITA[k]||[''];if(a.length<2)return a[0];let i;do i=Math.random()*a.length|0;while(i===last[k]);last[k]=i;return a[i]}
function gift(k,who,n=1){if(!FX[k])return;if(TIER[k]<2){const s=Q.find(x=>x.k==k);if(s){if(!s.who.includes(who)&&s.who.length<3)s.who.push(who);s.n+=n;return}}Q.push({k,who:[who],n});Q.sort((a,b)=>TIER[b.k]-TIER[a.k])}
function mulai(e){cur=e;e.t=0;const f=FX[e.k],nm=e.who.join(', ');let pg=cerita(e.k).split('|').map(s=>s.replaceAll('{nama}',e.who[0]));
 const need=pg.map(s=>Math.max(1.9,s.length/17+.7)),sum=need.reduce((a,b)=>a+b),room=MAX[e.k]-f.i-f.o,sc=Math.min(1,Math.max(room/sum,.72));
 e.st=[];let a=f.i;need.forEach((n,i)=>{e.st.push([a,a+n*sc,pg[i]]);a+=n*sc});e.d=a+f.o;e.end=a;
 $('siapa').textContent=`${nm} mengirim ${e.g||NM[e.k]}${e.n>1?' ×'+e.n:''}`;$('fiksi').style.display=C.FIKSI.includes(e.k)?'':'none';$('teks').textContent='';$('cerita').classList.add('awal');e.pi=-1}
const NM={api:'gift',hati:'hati',es:'es krim',parfum:'parfum',corgi:'corgi',mawar:'mawar',donat:'donat',topi:'topi',uang:'Money Gun',portal:'gift raksasa',semesta:'gift langka'};
function teks(e){let on=false;bicara*=.9;e.st.forEach(([a,b,s],i)=>{if(e.t>=a&&e.t<b){on=true;$('cerita').classList.remove('awal');const n=Math.floor((e.t-a)*38);if(e.pi!==i||n<=s.length+2){e.pi=i;const v=s.slice(0,n);if($('teks').textContent!==v){$('teks').textContent=v;if(n%3==0)klik();bicara=1}}}});return on||(e.t>.3&&e.t<e.end)}
const show=(i,v)=>$(i).classList.toggle('off',!v);

/* ---------- sapaan & etalase ---------- */
let bc=null,bNext=8,bL=[],KQ=[];
const kota=s=>{s=' '+String(s||'').toLowerCase().replace(/[^a-z ]/g,' ')+' ';return Object.keys(C.KOTA||{}).find(k=>s.includes(' '+k+' '))};
function ucap(){if(!bL.length)bL=C.SEPI.filter(x=>C.JUALAN_AKTIF||!x.includes('keranjang')).sort(()=>Math.random()-.5);return bL.pop()}
function bicaralah(t){bc={t:0,s:t,d:Math.max(4.2,t.length/15+2)}}
let SQ=[],seen=new Map,sNext=0,T=0,jNext=C.JUALAN_TIAP_MENIT*60,jEnd=0,ji=0;
function sapa(id,who){const n=Date.now();if(n-(seen.get(id)||0)<C.SAPA_ULANG_MENIT*6e4)return;seen.set(id,n);if(seen.size>5000)seen.delete(seen.keys().next().value);if(SQ.length<8)SQ.push(who)}
function jual(){const p=C.PRODUK[ji++%C.PRODUK.length];$('jual').children[0].textContent=p[0];const d=$('jual').children[1].children;d[0].textContent=p[1];d[1].textContent=p[2];jEnd=T+C.JUALAN_LAMA_DETIK}
{const m=$('menu'),h=document.createElement('h1');h.textContent='MENU GIFT';m.append(h);C.MENU.forEach(r=>{const p=document.createElement('p');r.forEach((s,i)=>{const e=document.createElement(['span','b','i'][i]);e.textContent=s;p.append(e)});m.append(p)})}

/* ---------- gambar ---------- */
const ST=Array.from({length:34},()=>[rnd(0,W),rnd(0,170),rnd(0,6),pick([1,1,2])]);let lari=-1,nl=12,ft=0;
function frame(dt){T+=dt;const t=T;reset();pal='api';ft+=dt;
 if(!cur&&T>sela&&Q.length)mulai(Q.shift());
 const e=cur;if(e)e.t+=dt;
 const sx=()=>S.shake?Math.round(rnd(-S.shake,S.shake)):0;
 g.setTransform(1,0,0,1,0,0);g.drawImage(BG,0,0);
 ST.forEach(s=>{const b=Math.sin(t*1.3+s[2]*3);if(b>.35)px(s[0],s[1],s[3]>1&&b>.9?2:1,1,`rgba(220,235,245,${b*.8})`)});
 glow(181,57,40,[255,50,60],.12+.05*Math.sin(t*.8));
 [[38.5,272],[41,272],[247.6,271],[249.7,271]].forEach(([x,y],i)=>{if(Math.sin(t*.9+(i>1?2:0))>-.93)px(x,y,1,1,'#fff0c0')});
 if(t>nl){lari=0;nl=t+rnd(22,40)}if(lari>=0){lari+=dt;const x=-10+lari*230;for(let i=1;i<9;i++)px(x-i*5,275+i%3*4,5,2,`rgba(4,6,8,${.4-i*.04})`);siluet(x,262,t*1.6);if(x>300)lari=-1}
 g.drawImage(fc,(t*7)%W,0,W,60,0,250,W,60);
 if(!su&&!cur&&t>suNext){const u=['obor','banaspati','sayap','beringin'];su={k:u[suI++%4],t:0}}
 if(su){su.t+=dt;SUASANA[su.k].f(su.t);if(su.t>=SUASANA[su.k].d){su=null;suNext=t+rnd(18,34)}}
 if(e)FX[e.k].f(e,e.t,0,e.d);
 if(S.shake)g.translate(sx(),sx());
 if(S.sc<.8)drawSP(t);
 if(S.dark){g.fillStyle=`rgba(2,4,8,${S.dark})`;g.fillRect(-4,-4,W+8,H+8)}
 if(ft>.05){ft=0;fire()}
 const fl=.8+.12*Math.sin(t*13)+.08*Math.sin(t*29),fcx={api:[255,130,40],teal:[50,200,190],ungu:[170,80,240],merah:[255,50,50]}[pal];
 g.globalAlpha=1-S.hilang;g.drawImage(ac,199-FW/2,349);g.globalAlpha=1;
 if(S.sc>=.8)drawSP(t);
 S.front.forEach(f=>f());
 if(S.hilang<.5){glow(199,392,95,fcx,.24*fl);glow(199,398,36,fcx,.3*fl)}
 if(S.hilang<.5&&Math.random()<.35)add({x:199+rnd(-14,14),y:372,vy:rnd(-46,-22),vx:rnd(-7,7),l:rnd(1,2.6),c:pick([`rgb(${PALS[pal][4]})`,`rgb(${PALS[pal][3]})`]),w:rnd(0,6)});
 P=P.filter(p=>{p.t+=dt;if(p.t>p.l||p.y>H+8)return false;p.vy+=p.g*dt;p.x+=(p.vx+(p.w!==undefined?Math.sin(p.t*3+p.w)*9:0))*dt;p.y+=p.vy*dt;if(p.art)art(p.art,p.x,p.y,Math.sin(p.t*4+p.w)>-.3?2:1);else{g.globalAlpha=cl((1-p.t/p.l)*1.6);px(p.x,p.y,p.s,p.s,p.c);g.globalAlpha=1}return true});
 g.drawImage(fc,(t*13+90)%W,0,W,60,0,418,W,60);
 if(A&&Math.random()<dt*5)noise(rnd(1200,4200),900,rnd(.02,.07),rnd(.05,.22));
 // panel
 let c=false;if(e){c=teks(e);if(e.t>=e.d){cur=null;sela=T+.8;bicara=0;c=false}}
 const aman=C.JUALAN_AKTIF&&!cur&&!Q.length;if(aman&&T>=jNext){jNext=T+C.JUALAN_TIAP_MENIT*60;jual()}
 const j=T<jEnd&&!cur;show('jual',j);show('cerita',c);show('menu',!cur&&!j);
 if(cur){bc=null;bNext=T+6}
 else if(!bc){if(KQ.length)bicaralah(KQ.shift());else if(SQ.length&&T>sNext){bc={t:0,s:pick(C.SAPAAN).replaceAll('{nama}',SQ.shift()),d:3.2};sNext=T+Math.max(3.4,C.SAPA_JEDA_DETIK)}else if(T>bNext)bicaralah(ucap())}
 if(bc){bc.t+=dt;const n=Math.floor(bc.t*34),v=bc.s.slice(0,n);if($('ucap').textContent!==v){$('ucap').textContent=v;bicara=1}if(bc.t>bc.d){bc=null;bNext=T+rnd(11,19)}}
 if(!cur&&!bc)bicara*=.9;if(bc)bicara*=.96;show('sapa',!!bc&&!cur)}

/* ---------- TikFinity ---------- */
function pilih(name,koin){name=String(name||'').toLowerCase().trim();for(const[k,v]of C.GIFT)if(new RegExp('(^|[^a-z])'+k.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'([^a-z]|$)').test(name))return v;for(const[m,v]of C.KOIN)if(koin>=m)return v}
function pesan(m){const d=m&&m.data;if(!d)return;const u=d.user||{},who=nama(d.nickname||u.nickname||d.uniqueId||u.uniqueId),id=d.userId||d.uniqueId||u.userId||u.uniqueId||who;
 if(m.event==='gift'){const ty=d.giftType??d.giftDetails?.giftType,end=d.repeatEnd;if(ty===1&&!end)return;gift(pilih(d.giftName||d.giftDetails?.giftName,+(d.diamondCount??d.giftDetails?.diamondCount??0)),who,+d.repeatCount||1)}
 else if(m.event==='chat'){const k=kota(d.comment),n=Date.now();if(k&&n-(kotaT[k]||0)>12e4&&KQ.length<4){kotaT[k]=n;KQ.push(`${who}, ${C.KOTA[k]}`)}else sapa(id,who);if(/\blihat\b/i.test(d.comment||'')&&lari<0)nl=T}}
const kotaT={};
let hub='mencari TikFinity…';function sambung(){let w;try{w=new WebSocket(C.TIKFINITY)}catch(e){return setTimeout(sambung,3000)}w.onopen=()=>hub='TikFinity tersambung ✅';w.onmessage=e=>{try{pesan(JSON.parse(e.data))}catch(x){}};w.onclose=()=>{hub='TikFinity belum tersambung';setTimeout(sambung,3000)}}
let mus;function musik(){if(!C.MUSIK||mus)return;mus=new Audio(lokal?'/backsound.mp3':'../backsound_seram.mp3');mus.loop=true;mus.volume=C.MUSIK;mus.play().catch(()=>{mus=null;setTimeout(musik,4000)})}
const lokal=/^(localhost|127\.0\.0\.1)$/.test(location.hostname);
function jembatan(){const s=new EventSource('/events');s.onmessage=e=>{try{const d=JSON.parse(e.data);if(d.event==='jembatan')hub=d.ok?'TikFinity tersambung ✅':'TikFinity belum tersambung';else pesan(d)}catch(x){}};s.onerror=()=>hub='Jembatan belum jalan'}
if(!q.has('tes')){lokal?jembatan():sambung();musik()}
if(q.has('uji')){const d=document.createElement('div');d.id='uji';const st=document.createElement('span');d.append(st);setInterval(()=>st.textContent=hub+' ',500);Object.keys(FX).forEach(k=>{const b=document.createElement('button');b.textContent=k;b.onclick=()=>{A&&A.resume();gift(k,'Rani')};d.append(b)});[['komentar',()=>sapa(Math.random(),'Dimas')],['etalase',jual]].forEach(([n,f])=>{const b=document.createElement('button');b.textContent=n;b.onclick=f;d.append(b)});document.body.append(d)}
window.LIVE={gift,sapa,jual,pesan,frame,get cur(){return cur},get Q(){return Q},nama,pilih};
if(!q.has('tes')){let l=performance.now(),acc=0;const loop=n=>{const dt=Math.min(.1,(n-l)/1000);l=n;acc+=dt;if(acc>=1/31){frame(acc);acc=0}requestAnimationFrame(loop)};requestAnimationFrame(loop)}
})();
