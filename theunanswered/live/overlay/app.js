(()=>{
const C=window.CFG,$=i=>document.getElementById(i),q=new URLSearchParams(location.search);
if(q.has('jual'))C.JUALAN_AKTIF=true;
const rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],TAU=6.2832;
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),ez=v=>{v=cl(v);return v*v*(3-2*v)},lerp=(a,b,k)=>a+(b-a)*k;
const fit=()=>{const k=Math.min(innerWidth/1080,innerHeight/1920);$('s').style.transform=`scale(${k})`};fit();addEventListener('resize',fit);
const M=Mesin($('gl'),C.PIKSEL||3),W=M.W,H=M.H,cv=$('c');$('gl').addEventListener('webglcontextlost',()=>setTimeout(()=>location.reload(),1500));cv.width=W;cv.height=H;const g=cv.getContext('2d');g.imageSmoothingEnabled=false;
const U=W/786;                                  // satuan gambar: piksel ilustrasi (786 x 1397)
const BAY=new Image;BAY.src=(window.IMG||{})['bayangan.png']||'img/bayangan.png';

/* ---------- suara (sintesis, tanpa file) ---------- */
let A,vol;try{A=new AudioContext;vol=A.createGain();vol.gain.value=C.SUARA_EFEK;vol.connect(A.destination)}catch(e){}
const nb=A&&(()=>{const b=A.createBuffer(1,A.sampleRate*2,A.sampleRate),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;return b})();
function noise(f0,f1,dur,v,type='bandpass',Q=1){if(!A||A.state!='running')return;const s=A.createBufferSource(),f=A.createBiquadFilter(),e=A.createGain(),t=A.currentTime;s.buffer=nb;s.loop=true;f.type=type;f.Q.value=Q;f.frequency.setValueAtTime(f0,t);f.frequency.exponentialRampToValueAtTime(f1,t+dur);e.gain.setValueAtTime(.0001,t);e.gain.linearRampToValueAtTime(v,t+dur*.3);e.gain.exponentialRampToValueAtTime(.0001,t+dur);s.connect(f).connect(e).connect(vol);s.start(t,Math.random());s.stop(t+dur)}
function tone(f0,f1,dur,v){if(!A||A.state!='running')return;const o=A.createOscillator(),e=A.createGain(),t=A.currentTime;o.frequency.setValueAtTime(f0,t);o.frequency.exponentialRampToValueAtTime(f1,t+dur);e.gain.setValueAtTime(v,t);e.gain.exponentialRampToValueAtTime(.0001,t+dur);o.connect(e).connect(vol);o.start(t);o.stop(t+dur)}
const whoosh=()=>noise(300,1600,.9,.35),boom=()=>{tone(75,32,1.4,.6);noise(200,60,1.2,.4,'lowpass')},klik=()=>noise(2600,1800,.05,.25);

/* ---------- keadaan ---------- */
const API={api:[1,.52,.16],teal:[.16,.95,.88],ungu:[.72,.3,1],merah:[1,.14,.16],es:[.45,.8,1]};
const K={t:0,cam:[393,700,1.03,0],camB:null,par:[0,0],bic:0,tub:[0,0,1,1],pose:[0,0,0,0],ch:[0,1,9999,0],tint:[1,1,1],ta:0,api:[...API.api],mix:0,kilat:0,gelap:0,padam:0,retak:0,lubang:0,hantu:0,fog:1};
const S={};const reset=()=>Object.assign(S,{A:'s0',B:null,mix:0,cam:[393,700,1.03],camB:null,shake:0,x:0,y:0,sc:1,flip:1,diss:0,a:1,clip:9999,tint:[1,1,1],ta:0,api:API.api,retak:0,lubang:0,hantu:0,gelap:0,kilat:0,padam:0,wa:null,front:[],lean:0,head:0,arm:0,turn:0,snap:0});reset();
let bicara=0,camN=[393,700,1.03],P=[];
const px=x=>(x-K.cam[0])*K.cam[2]+K.cam[0],py=y=>(y-K.cam[1])*K.cam[2]+K.cam[1];
const add=o=>{if(P.length<700)P.push(Object.assign({vx:0,vy:0,g:0,l:1,s:1,t:0},o))};
const glow=(x,y,r,c,a)=>{if(a<=0||r<=0)return;x=px(x)*U;y=py(y)*U;r*=U*K.cam[2];const k=g.createRadialGradient(x,y,0,x,y,r);k.addColorStop(0,`rgba(${c},${cl(a)})`);k.addColorStop(.4,`rgba(${c},${cl(a)*.34})`);k.addColorStop(1,`rgba(${c},0)`);g.globalCompositeOperation='lighter';g.fillStyle=k;g.fillRect(x-r,y-r,r*2,r*2);g.globalCompositeOperation='source-over'};
const ruang=f=>{g.save();const z=U*K.cam[2];g.setTransform(z,0,0,z,(K.cam[0]-K.cam[0]*K.cam[2])*U,(K.cam[1]-K.cam[1]*K.cam[2])*U);f();g.restore()};
const tulis=(s,x,y,b,al,warna)=>ruang(()=>{g.globalAlpha=al;g.font=`900 ${b}px M,sans-serif`;g.textAlign='center';g.textBaseline='middle';if(warna)g.fillStyle=warna;g.fillText(s,x,y);g.globalAlpha=1});
const orang=(x,y,sk,al=1)=>ruang(()=>{g.globalAlpha=al;const w=66*Math.abs(sk),h=98*Math.abs(sk);g.translate(x,y);if(sk<0)g.scale(-1,1);g.drawImage(BAY,-w/2,-h,w,h);g.globalAlpha=1});
function hati(x,y,r,c){ruang(()=>{g.fillStyle=c;g.beginPath();g.moveTo(x,y+r*.9);g.bezierCurveTo(x-r*1.7,y-r*.2,x-r*.8,y-r*1.25,x,y-r*.35);g.bezierCurveTo(x+r*.8,y-r*1.25,x+r*1.7,y-r*.2,x,y+r*.9);g.fill()})}
function anjing(x,y,t,duduk,al){ruang(()=>{g.globalAlpha=al;g.translate(x,y);g.scale(1.55,1.55);const gb=(o,c)=>{g.save();g.translate(o,o*.6);g.fillStyle=g.strokeStyle=c;g.lineCap='round';const ell=(a,b,c1,d,e=0)=>{g.beginPath();g.ellipse(a,b,c1,d,e,0,TAU);g.fill()};
 if(duduk){ell(0,-24,17,25,.12);ell(-10,-8,15,10);g.lineWidth=8;for(const v of[4,13]){g.beginPath();g.moveTo(v,-24);g.lineTo(v+2,-2);g.stroke()}g.lineWidth=6;g.beginPath();g.moveTo(-20,-10);g.quadraticCurveTo(-34,-14,-32+Math.sin(t*9)*4,-28);g.stroke();ell(9,-54,15,13);ell(23,-50,9,6);for(const v of[0,15]){g.beginPath();g.moveTo(v-3,-62);g.lineTo(v+1,-82);g.lineTo(v+9,-63);g.fill()}}
 else{const f=Math.sin(t*17),b=-Math.abs(f)*7;g.translate(0,b);ell(0,-28,34,15);g.lineWidth=8;for(const[v,k]of[[-22,1],[-14,-1],[16,-1],[24,1]]){g.beginPath();g.moveTo(v,-20);g.lineTo(v+f*k*13,-3-b*.6);g.stroke()}g.lineWidth=6;g.beginPath();g.moveTo(-32,-32);g.quadraticCurveTo(-46,-40,-44,-52);g.stroke();ell(38,-46,15,12);ell(52,-42,9,6);for(const v of[30,42]){g.beginPath();g.moveTo(v-3,-54);g.lineTo(v,-73);g.lineTo(v+9,-55);g.fill()}}g.restore()};
 gb(2.4,'#c8641e');gb(0,'#07090c');g.fillStyle='#ffd36b';const[ex,ey]=duduk?[13,-56]:[42,-49-Math.abs(Math.sin(t*17))*7];g.fillRect(ex,ey,4,4);if(duduk)g.fillRect(ex-9,ey,4,4)})}

/* suasana sepi */
let su=null,suNext=16,suI=Math.random()*4|0;
const SUASANA={
 obor:{d:24,f(t){for(let j=0;j<5;j++){const x=880-t*17-j*52,b=Math.abs(Math.sin(t*4.6+j*1.3))*4;if(x<430||x>830)continue;const al=cl((x-430)/60)*.96;orang(x,846-b,-.62-(j%2)*.06,al);const hx=x-17,hy=788-b;ruang(()=>{g.globalAlpha=al;g.strokeStyle='#2a1a10';g.lineWidth=4;g.beginPath();g.moveTo(x-12,820-b);g.lineTo(hx,hy);g.stroke()});glow(hx,hy-6,11,[255,226,150],al);glow(hx,hy-4,62,[255,130,40],(.55+.12*Math.sin(t*21+j*2))*al);if(Math.random()<.2)add({x:hx,y:hy-8,vy:-40,vx:rnd(-8,8),l:.8,c:'255,170,70'})}}},
 banaspati:{d:12,f(t){const x=860-t/12*960,y=640+Math.sin(t*1.6)*52;glow(x,y,150,[255,70,20],.6);glow(x,y,42,[255,190,80],1);for(let i=0;i<4;i++)add({x:x+rnd(-14,14),y:y+rnd(-14,14),vx:rnd(20,75),vy:rnd(-60,-10),l:rnd(.4,1.1),s:pick([1,2,3]),c:pick(['255,120,30','255,200,90','220,50,20'])});ruang(()=>{g.fillStyle='#2a0703';for(const k of[-1,1]){g.beginPath();g.ellipse(x+k*10,y-4,5,7,k*.4,0,TAU);g.fill()}g.beginPath();g.ellipse(x,y+13,9,5+Math.sin(t*9)*2,0,0,TAU);g.fill()})}},
 sayap:{d:8,f(t){const x=900-t/8*1040,y=205+Math.sin(t*1.2)*26,w=Math.sin(t*4.4)*30;ruang(()=>{g.fillStyle='rgba(5,6,11,.96)';for(const k of[-1,1]){g.beginPath();g.moveTo(x,y-8);g.quadraticCurveTo(x+k*46,y-34-w,x+k*118,y-w*.9);g.quadraticCurveTo(x+k*92,y+4-w*.3,x+k*84,y+16-w*.1);g.quadraticCurveTo(x+k*66,y+4,x+k*56,y+20);g.quadraticCurveTo(x+k*36,y+6,x+k*10,y+18);g.fill()}g.beginPath();g.ellipse(x,y+6,11,25,0,0,TAU);g.fill();g.beginPath();g.moveTo(x-9,y+24);g.lineTo(x,y+54);g.lineTo(x+9,y+24);g.fill()})}},
 beringin:{d:10,f(t){const a=ez(t/1.8)*(1-ez((t-8)/1.8)),k=Math.sin(t*2.1)>-.92?1:.05,lx=Math.sin(t*.8)*5;for(const x of[574,640]){glow(x,522,64,[70,255,90],.42*a*k);ruang(()=>{g.globalAlpha=a;g.fillStyle='#b9ffa0';g.beginPath();g.ellipse(x,522,16,9*k,x<600?.22:-.22,0,TAU);g.fill();g.fillStyle='#06240c';g.beginPath();g.ellipse(x+lx,522,4,8*k,0,0,TAU);g.fill();g.globalAlpha=1})}}}
};
let lari=-1,nl=11;

/* gerakan tubuh saat santai */
let ges=null,gNext=3;const GES={
 api:{d:5,f(k){S.lean+=.10*k;S.head+=.10*k;S.arm+=.16*k+Math.sin(T*5)*.03*k}},
 kiri:{d:4,f(k){S.turn-=.95*k;S.head-=.07*k;S.lean-=.025*k}},
 kanan:{d:4,f(k){S.turn+=.95*k;S.head+=.05*k}},
 langit:{d:4.5,f(k){S.head-=.17*k;S.lean-=.045*k;S.turn+=.4*k}},
 tangan:{d:4.5,f(k,t){S.arm-=(.42+Math.sin(t*3.4)*.12)*k;S.head+=.05*k}},
 angguk:{d:2.2,f(k,t){S.head+=Math.sin(t*6.5)*.085*k;S.lean+=.02*k}},
 heran:{d:3.2,f(k){S.head+=.2*k;S.turn+=.35*k}}
};

/* ---------- animasi gift ---------- */
const once=(e,k,f)=>{if(!e[k]){e[k]=1;f()}};
const asap=(n,c)=>{for(let i=0;i<n;i++)add({x:318+S.x+rnd(-90,90)*S.sc,y:950+S.y+rnd(-300,240)*S.sc,vx:rnd(-50,50),vy:rnd(-130,-20),l:rnd(.7,2),s:pick([1,2,2,3,4]),c:pick(c),n:c[0].startsWith('2')?0:1})};
// pindah adegan dengan efek kertas terbakar
const pindah=(e,t,d,n,c0,c1,a=.3,b=1.15)=>{const m1=ez((t-a)/b),m2=ez((t-d+b+.15)/b),u=cl((t-a)/(d-a)),c=c0.map((v,i)=>lerp(v,c1[i],ez(u*.5)*2*(1-ez(u*.5)*.0)*.999));once(e,'w',whoosh);if(t>d-b-.15)once(e,'w2',whoosh);
 if(m1<1){S.B=n;S.mix=m1;S.camB=c}else if(m2>0){S.A=n;S.cam=c;S.snap=1;S.B='s0';S.mix=m2;S.camB=[393,700,1.03]}else{S.A=n;S.cam=c;S.snap=1}};
const FX={
 api:{i:.6,o:.9,f(e,t){S.api=API.teal;S.cam=[270,900,1.16];S.head-=.05;if(Math.random()<.7)add({x:575+rnd(-40,40),y:1010,vy:rnd(-190,-90),vx:rnd(-30,30),l:rnd(.6,1.4),s:pick([1,2,3]),c:'90,255,235'})}},
 hati:{i:.9,o:1,f(e,t,p,d){const k=ez(t/.8)*(1-ez((t-d+.8)/.8)),h=(t%2.6)<1.6,y=735+Math.sin(t*3)*9,X=492;S.cam=[270,860,1.18];S.arm-=.35*k;S.head-=.06;S.front.push(()=>{glow(X,y,150,h?[255,40,70]:[255,180,50],.6*k);if(h)hati(X,y,(34+Math.sin(t*8)*4)*k,'#ff3f5e');else tulis('?',X,y,92*k+1,1,'#ffc93c')});if(Math.random()<.5)add({x:X+rnd(-40,40),y:y+20,vy:rnd(-100,-40),vx:rnd(-50,50),l:1.2,s:pick([1,2,3]),c:h?'255,80,110':'255,200,80'})}},
 es:{i:1.5,o:1.2,f(e,t,p,d){const k=ez(t/1.6)*(1-ez((t-d+1.2)/1.2));S.tint=[.62,.88,1.12];S.ta=.5*k;S.wa=[lerp(1,.66,k),lerp(1,.92,k),lerp(1,1.22,k)];if(k>.4)S.api=API.es;S.cam=[270,880,1.2];S.lean+=.05*k;S.head+=.07*k+Math.sin(t*38)*.006*k;for(let i=0;i<5;i++)add({x:rnd(-60,786),y:rnd(120,1100),vx:rnd(90,230),vy:rnd(20,80),l:rnd(.6,1.6),s:pick([1,1,2,3]),c:'225,245,255'})}},
 parfum:{i:1.4,o:1.2,f(e,t){S.api=API.ungu;S.cam=[270,880,1.17];S.head-=.08;S.arm-=.3;for(let n=0;n<4;n++){const a=t*2.2+n*1.6,u=(t*.33+n*.25)%1;add({x:318+Math.cos(a)*(190-u*70),y:1190-u*560,vy:-24,vx:rnd(-10,10),l:rnd(.9,1.6),s:pick([2,3,4]),c:pick(['190,90,255','235,150,255','120,40,200'])})}glow(318,900,300,[150,60,230],.22);const k=ez(t/2.2);orang(112-k*200,846,1,1-k);orang(724+k*180,846,-.9,1-k)}},
 corgi:{i:2.4,o:1.6,f(e,t,p,d){const o=ez((t-d+1.5)/1.5);S.cam=[300,1000,1.2];if(t<2.2)anjing(-70+ez(t/2.2)*490,1262,t,0,1);else{S.head+=.13;S.turn+=.45;S.lean+=.05;S.arm+=.1+Math.sin(t*5)*.05;anjing(430,1262+(Math.sin(t*9)>.8?-2:0),t,1,1-o);if(o>0)for(let i=0;i<3;i++)add({x:430+rnd(-26,26),y:1262-rnd(0,80),vy:-60,l:1,s:pick([2,3]),c:'20,24,30',n:1})}}},
 mawar:{i:1.5,o:1.4,f(e,t,p,d){pindah(e,t,d,'ssst',[393,470,1.02],[393,470,1.13])}},
 donat:{i:1.5,o:1.4,f(e,t,p,d){pindah(e,t,d,'toleh',[400,560,1.0],[400,500,1.42]);if(S.A=='toleh'&&Math.random()<.1)add({x:rnd(100,700),y:1250,vy:rnd(-70,-30),vx:rnd(-20,20),l:3,s:2,c:'255,150,60'})}},
 topi:{i:1.6,o:2.3,f(e,t,p,d){const L=d-1.05;pindah(e,t,d+9,'lorong',[400,700,1.0],[405,740,1.3]);const u=cl((t-1.6)/(L-2.4));S.hantu=.75*u*u;if(t>2)S.padam=Math.max(0,Math.sin(t*2.3)*Math.sin(t*7.7)-.72)*3;if(t>L-.75){once(e,'g',()=>noise(400,90,.5,.4,'lowpass'));S.gelap=.985}if(t>L){once(e,'b',()=>{boom();noise(900,200,.9,.3)});S.gelap=0;S.hantu=2.6;S.cam=[406,690,3.1];S.snap=1;S.shake=9;S.front.push(()=>{for(const x of[388,424]){glow(x,672,26,[255,30,20],.9);glow(x,672,7,[255,235,190],1)}});S.kilat=.12*(1-cl((t-L)/.25))}if(t>L+.55){S.A='s0';S.B=null;S.cam=[393,700,1.03];S.shake=0;S.hantu=0;S.kilat=0;S.gelap=1-ez((t-L-.55)/.5)}}},
 uang:{i:3.2,o:2.7,f(e,t,p,d){once(e,'a',boom);const dn=ez((t-.5)/2.4),up=ez((t-d+2.4)/2.2);if(up>0)once(e,'b',boom);const k=dn-up;S.y=690*k;S.clip=k>.001?1204:9999;S.lubang=Math.min(1,cl(t/.7),cl((d-t)/.5));S.shake=(t<2.9||(up>0&&up<1))?3:0;S.arm-=.6*Math.sin(cl(t/2.8)*3.14);S.head-=.12*Math.sin(cl(t/2.8)*3.14);S.cam=[300,1000,1.12];
  if(t<d-5&&Math.random()<.4)add({x:rnd(0,786),y:-30,vy:rnd(200,330),l:9,w:rnd(0,6),ic:'💵'});if(S.shake)for(let i=0;i<4;i++)add({x:325+rnd(-200,200),y:1200,vy:rnd(-260,-70),vx:rnd(-70,70),g:520,l:1,s:pick([2,3,4]),c:pick(['120,74,42','70,42,24']),n:1});if(k>.9)glow(325,1200,170,[255,120,30],.16+.06*Math.sin(t*5))}},
 portal:{i:3.1,o:3.3,f(e,t,p,d){const L=d-2.1;if(t<L){if(t<1.3){once(e,'a',boom);S.api=API.teal;S.shake=3;S.cam=[330,850,1.12];S.arm-=.5;S.head-=.08;glow(575,1000,330,[60,240,225],.5*ez(t/1.2))}
   pindah(e,t,d+9,'portal',[430,640,1.0],[540,600,1.3],1.1,1.2);if(t>L-.9){once(e,'m',whoosh);const z=ez((t-L+.9)/.9);S.cam=[582,590,lerp(1.3,7,z*z)];S.kilat=z*z*.9;S.snap=1}}
  else{once(e,'k',()=>{boom();P=[]});const u=t-L;S.kilat=.9*(1-ez(u/.7));S.cam=[270,880,1.17];S.snap=u<.1?1:0;S.diss=1-ez(u/1.2);S.api=u<.9?API.teal:API.api;if(u<1)asap(5,['110,255,240','255,120,110','255,220,160']);S.arm-=.25;const k=ez((u-.7)/.5)*(1-ez((u-1.7)/.4));S.front.push(()=>{glow(478,870+Math.sin(t*3)*5,130,[255,205,90],.75*k);tulis('📜',478,868+Math.sin(t*3)*5,62,k)})}}},
 semesta:{i:5.7,o:3.3,f(e,t,p,d){once(e,'a',()=>{boom();noise(2400,120,1.6,.35)});if(t<3.9){S.retak=ez(t/1.6);S.api=API.merah;S.shake=t<2?5:2;S.cam=[393,560,1.0];S.head-=.24;S.turn+=.4;S.lean-=.05;S.wa=[1.2,.86,.84];S.kilat=.35*(1-cl(t/.3));if(Math.random()<.9)add({x:420+rnd(-60,60),y:rnd(0,480),vx:rnd(-330,330),vy:rnd(160,460),l:1.6,s:pick([1,2,3]),c:pick(['255,210,120','255,110,60','255,250,220'])})}if(t>2.6){const w=S.wa,r=S.retak,sh=S.shake,f=e.p||(e.p={a:1});FX.portal.f(f,t-2.6,0,d-2.6);if(t<3.9){S.retak=r;S.wa=w;S.shake=sh;S.api=API.merah}}}}
};
/* ---------- antrean & teks ---------- */
let Q=[],cur=null,sela=0;const TIER={api:0,hati:0,es:1,parfum:1,corgi:1,mawar:1,donat:2,topi:3,uang:4,portal:5,semesta:6},MAX={api:4,hati:5,es:6,parfum:6,corgi:7,mawar:7,donat:15,topi:20,uang:20,portal:40,semesta:44},last={};
const nama=s=>{s=String(s||'').normalize('NFKC').replace(/[\p{C}\u202a-\u202e]/gu,'').trim();const k=s.toLowerCase().replace(/[^a-z]/g,'');if(!s||/https?:|www\.|\.com|\d{8,}/i.test(s)||C.NAMA_TERLARANG.some(b=>k.includes(b)))return'teman misterius';return[...s].slice(0,20).join('')};
function cerita(k){if(k=='semesta')k='portal';const a=C.CERITA[k]||[''];if(a.length<2)return a[0];let i;do i=Math.random()*a.length|0;while(i===last[k]);last[k]=i;return a[i]}
function gift(k,who,n=1){if(!FX[k])return;if(TIER[k]<2){const s=Q.find(x=>x.k==k);if(s){if(!s.who.includes(who)&&s.who.length<3)s.who.push(who);s.n+=n;return}}Q.push({k,who:[who],n});Q.sort((a,b)=>TIER[b.k]-TIER[a.k])}
function mulai(e){cur=e;e.t=0;const f=FX[e.k],nm=e.who.join(', ');let pg=cerita(e.k).split('|').map(s=>s.replaceAll('{nama}',e.who[0]));
 const need=pg.map(s=>Math.max(1.9,s.length/17+.7)),sum=need.reduce((a,b)=>a+b),room=MAX[e.k]-f.i-f.o,sc=Math.min(1,Math.max(room/sum,.72));
 e.st=[];let a=f.i;need.forEach((n,i)=>{e.st.push([a,a+n*sc,pg[i]]);a+=n*sc});e.d=a+f.o;e.end=a;
 $('siapa').textContent=`${nm} mengirim ${e.g||NM[e.k]}${e.n>1?' ×'+e.n:''}`;$('fiksi').style.display=C.FIKSI.includes(e.k)?'':'none';$('teks').textContent='';$('cerita').classList.add('awal');ges=null;e.pi=-1}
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
const PS=[0,0,0,0],PV=[0,0,0,0];let warnaApi=[...API.api],guncang=0;
function frame(dt){T+=dt;const t=T;reset();
 if(!cur&&T>sela&&Q.length)mulai(Q.shift());const e=cur;if(e)e.t+=dt;
 g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,H);
 // gerakan santai & saat bicara
 S.lean+=Math.sin(t*.47)*.012;S.head+=Math.sin(t*.61+1)*.022+Math.sin(t*1.45)*.008;S.arm+=Math.sin(t*.9)*.03;S.turn+=Math.sin(t*.29)*.22;
 if(bicara>.06){const b=cl(bicara*1.4);S.arm-=(.24+.16*Math.sin(t*2.9)+.07*Math.sin(t*5.3))*b;S.head+=(Math.sin(t*4.1)*.035+.02)*b;S.lean+=.028*b}
 if(!ges&&t>gNext&&!cur)ges={k:pick(Object.keys(GES)),t:0};
 if(ges){ges.t+=dt;const G=GES[ges.k];G.f(ez(ges.t/.9)*(1-ez((ges.t-G.d+.9)/.9)),ges.t);if(ges.t>G.d||cur){ges=null;gNext=t+rnd(2.5,6)}}
 S.cam=[393+Math.sin(t*.13)*26,700+Math.sin(t*.17)*18,1.045+.022*Math.sin(t*.21)];if(bc&&!cur)S.cam=[285,860,1.12];
 const bx=S.cam;if(e)FX[e.k].f(e,e.t,0,e.d);
 // kamera & sendi memakai pegas supaya tidak pernah patah-patah
 const kc=S.snap?1:1-Math.exp(-dt*2.2);camN=camN.map((v,i)=>lerp(v,S.cam[i],kc));
 [S.lean,S.head,S.arm,S.turn].forEach((v,i)=>{const w=[5.5,7,8,6][i];PV[i]+=((v-PS[i])*w*w-PV[i]*w*1.7)*dt;PS[i]+=PV[i]*dt});
 warnaApi=warnaApi.map((v,i)=>lerp(v,S.api[i],1-Math.exp(-dt*6)));guncang=lerp(guncang,S.shake,.3);
 const jx=Math.sin(t*61)*guncang,jy=Math.cos(t*53)*guncang;
 K.t=t;K.bic=lerp(K.bic,bicara,.35);K.cam=[camN[0]+jx,camN[1]+jy,camN[2],guncang*.0012*Math.sin(t*47)];K.camB=S.camB?[...S.camB,0]:null;K.par=[Math.sin(t*.19)*20+jx*2,Math.sin(t*.23)*7+jy*2];K.pose=[...PS];K.tub=[S.x,S.y,S.sc,S.flip];K.ch=[S.diss,S.a,S.clip,0];
 K.tint=S.tint;K.ta=S.ta;K.api=warnaApi;K.mix=S.mix;for(const n of['retak','lubang','hantu','gelap','kilat','padam','wa'])K[n]=S[n];
 M.gambar(S.A,S.B,K);
 const luar=S.A=='s0'&&S.mix<.5&&S.gelap<.5;
 if(luar){
  if(!su&&!cur&&t>suNext)su={k:Object.keys(SUASANA)[suI++%4],t:0};if(cur){su=null;lari=-1}if(su){su.t+=dt;SUASANA[su.k].f(su.t);if(su.t>=SUASANA[su.k].d){su=null;suNext=t+rnd(16,30)}}
  if(t>nl){lari=0;nl=t+rnd(24,42)}if(lari>=0){lari+=dt;const x=400+lari*560;if(x>400)for(let i=5;i>=0;i--)orang(x-i*20,848-Math.abs(Math.sin(lari*17))*5,.95,i?.13:.95);if(x>850)lari=-1}
  if(Math.random()<dt*20&&!S.lubang)add({x:575+rnd(-42,42),y:1060,vy:rnd(-190,-80),vx:rnd(-22,22),l:rnd(1,3),s:pick([1,1,2]),c:warnaApi.map(v=>Math.round(cl(v*.8+.3)*255)).join(','),w:rnd(0,6)});
 }else if(su)su=null;
 if(!luar&&Math.random()<dt*9)add({x:rnd(0,786),y:rnd(500,1397),vy:rnd(-80,-25),vx:rnd(-20,20),l:rnd(1.5,3.5),s:pick([1,1,2]),c:'255,150,70',w:rnd(0,6)});
 S.front.forEach(f=>f());
 P=P.filter(p=>{p.t+=dt;if(p.t>p.l||p.y>1450)return false;p.vy+=p.g*dt;p.x+=(p.vx+(p.w!==undefined?Math.sin(p.t*3+p.w)*26:0))*dt;p.y+=p.vy*dt;
  if(p.ic)ruang(()=>{g.translate(p.x,p.y);g.rotate(Math.sin(p.t*2+p.w)*.9);g.scale(Math.cos(p.t*3.1+p.w),1);g.font='46px sans-serif';g.textAlign='center';g.fillText(p.ic,0,0)});
  else{const a=cl((1-p.t/p.l)*1.7),x=Math.round(px(p.x)*U),y=Math.round(py(p.y)*U);if(!p.n)g.globalCompositeOperation='lighter';g.fillStyle=`rgba(${p.c},${a})`;g.fillRect(x,y,p.s,p.s);if(!p.n&&p.s>1){g.fillStyle=`rgba(${p.c},${a*.22})`;g.fillRect(x-1,y-1,p.s+2,p.s+2)}g.globalCompositeOperation='source-over'}return true});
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
