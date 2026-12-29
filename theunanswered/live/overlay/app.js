(()=>{
const C=window.CFG,$=i=>document.getElementById(i),q=new URLSearchParams(location.search);
if(q.has('jual'))C.JUALAN_AKTIF=true;
const lokal=/^(localhost|127\.0\.0\.1)$/.test(location.hostname);var mus;
const rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],TAU=6.2832;
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),ez=v=>{v=cl(v);return v*v*(3-2*v)},lerp=(a,b,k)=>a+(b-a)*k;
const fit=()=>{const k=Math.min(innerWidth/1080,innerHeight/1920);$('s').style.transform=`scale(${k})`};fit();addEventListener('resize',fit);
const PX_=+q.get('px')||C.PIKSEL||3,ZP=3/PX_;$('gl').style.imageRendering=$('c').style.imageRendering='auto';const M=Mesin($('gl'),PX_),W=M.W,H=M.H,cv=$('c');$('gl').addEventListener('webglcontextlost',()=>setTimeout(()=>location.reload(),1500));cv.width=W;cv.height=H;const g=cv.getContext('2d');g.imageSmoothingEnabled=true;
const U=W/786;                                  // satuan gambar: piksel ilustrasi (786 x 1397)
const BAY=new Image;BAY.src=(window.IMG||{})['bayangan.png']||'img/bayangan.png';

/* ---------- suara (sintesis, tanpa file) ---------- */
let A,vol;try{A=new AudioContext;vol=A.createGain();vol.gain.value=C.SUARA_EFEK;vol.connect(A.destination)}catch(e){}
const nb=A&&(()=>{const b=A.createBuffer(1,A.sampleRate*2,A.sampleRate),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;return b})();
function noise(f0,f1,dur,v,type='bandpass',Q=1){if(!A||A.state!='running')return;const s=A.createBufferSource(),f=A.createBiquadFilter(),e=A.createGain(),t=A.currentTime;s.buffer=nb;s.loop=true;f.type=type;f.Q.value=Q;f.frequency.setValueAtTime(f0,t);f.frequency.exponentialRampToValueAtTime(f1,t+dur);e.gain.setValueAtTime(.0001,t);e.gain.linearRampToValueAtTime(v,t+dur*.3);e.gain.exponentialRampToValueAtTime(.0001,t+dur);s.connect(f).connect(e).connect(vol);s.start(t,Math.random());s.stop(t+dur)}
function tone(f0,f1,dur,v){if(!A||A.state!='running')return;const o=A.createOscillator(),e=A.createGain(),t=A.currentTime;o.frequency.setValueAtTime(f0,t);o.frequency.exponentialRampToValueAtTime(f1,t+dur);e.gain.setValueAtTime(v,t);e.gain.exponentialRampToValueAtTime(.0001,t+dur);o.connect(e).connect(vol);o.start(t);o.stop(t+dur)}
const jerit=(v=.5)=>{if(!A||A.state!='running')return;const t=A.currentTime,e=A.createGain(),f=A.createBiquadFilter();f.type='bandpass';f.frequency.setValueAtTime(900,t);f.frequency.linearRampToValueAtTime(2600,t+.25);f.frequency.linearRampToValueAtTime(1100,t+1.3);f.Q.value=1.4;e.gain.setValueAtTime(.0001,t);e.gain.linearRampToValueAtTime(v,t+.05);e.gain.linearRampToValueAtTime(v*.7,t+.8);e.gain.exponentialRampToValueAtTime(.0001,t+1.6);f.connect(e).connect(vol);for(const[k,d]of[[1,0],[1.06,.01],[1.49,0],[2.03,.02],[.5,0]]){const o=A.createOscillator(),l=A.createOscillator(),lg=A.createGain();o.type='sawtooth';o.frequency.setValueAtTime(420*k,t+d);o.frequency.linearRampToValueAtTime(1050*k,t+.22);o.frequency.linearRampToValueAtTime(880*k,t+.8);o.frequency.exponentialRampToValueAtTime(230*k,t+1.6);l.frequency.value=23+k*5;lg.gain.value=70*k;l.connect(lg).connect(o.frequency);const g=A.createGain();g.gain.value=.22;o.connect(g).connect(f);o.start(t);l.start(t);o.stop(t+1.7);l.stop(t+1.7)}noise(2400,700,1.5,v*.8)};
const dengung=(d,v=.3)=>{if(!A||A.state!='running')return;const t=A.currentTime,e=A.createGain(),f=A.createBiquadFilter();f.type='lowpass';f.frequency.setValueAtTime(120,t);f.frequency.linearRampToValueAtTime(420,t+d);e.gain.setValueAtTime(.0001,t);e.gain.linearRampToValueAtTime(v,t+d*.9);e.gain.linearRampToValueAtTime(.0001,t+d);f.connect(e).connect(vol);for(const q of[41,43.6,61.8,87.3]){const o=A.createOscillator();o.type='sawtooth';o.frequency.setValueAtTime(q,t);o.frequency.linearRampToValueAtTime(q*1.12,t+d);o.connect(f);o.start(t);o.stop(t+d)}};
const jantung=(v=.55)=>{tone(64,38,.17,v);setTimeout(()=>tone(56,34,.2,v*.8),190)},derit=()=>{tone(rnd(700,1100),rnd(380,600),.5,.05);noise(1800,900,.5,.12,'bandpass',9)};let sunyi=0;
const whoosh=()=>noise(300,1600,.9,.35),boom=()=>{tone(75,32,1.4,.6);noise(200,60,1.2,.4,'lowpass')},klik=()=>noise(2600,1800,.05,.25);

/* ---------- keadaan ---------- */
const API={api:[1,.52,.16],teal:[.16,.95,.88],ungu:[.72,.3,1],merah:[1,.14,.16],es:[.45,.8,1]};
const K={t:0,cam:[393,700,1.03,0],camB:null,par:[0,0],bic:0,tub:[0,0,1,1],pose:[0,0,0,0],ch:[0,1,9999,0],tint:[1,1,1],ta:0,api:[...API.api],mix:0,kilat:0,gelap:0,padam:0,retak:0,lubang:0,hantu:0,fog:1};
const S={};const reset=()=>Object.assign(S,{A:'s0',B:null,mix:0,cam:[393,700,1.03],camB:null,shake:0,x:0,y:0,sc:1,flip:1,diss:0,a:1,clip:9999,tint:[1,1,1],ta:0,api:API.api,retak:0,lubang:0,hantu:0,gelap:0,kilat:0,padam:0,wa:null,front:[],putar:0,sedot:0,kk1:0,kk2:0,lean:0,head:0,arm:0,turn:0,snap:0,cz:0});reset();
let bicara=0,camN=[393,700,1.03],P=[];
const px=x=>(x-K.cam[0])*K.cam[2]+K.cam[0],py=y=>(y-K.cam[1])*K.cam[2]+K.cam[1];
const add=o=>{if(P.length<900)P.push(Object.assign({vx:0,vy:0,g:0,l:1,s:1,t:0},o))};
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
let su=null,suNext=7,suI=0;
const SUASANA={
 obor:{d:24,f(t){for(let j=0;j<5;j++){const x=880-t*17-j*52,b=Math.abs(Math.sin(t*4.6+j*1.3))*4;if(x<430||x>830)continue;const al=cl((x-430)/60)*.96;orang(x,846-b,-.62-(j%2)*.06,al);const hx=x-17,hy=788-b;ruang(()=>{g.globalAlpha=al;g.strokeStyle='#2a1a10';g.lineWidth=4;g.beginPath();g.moveTo(x-12,820-b);g.lineTo(hx,hy);g.stroke()});glow(hx,hy-6,11,[255,226,150],al);glow(hx,hy-4,62,[255,130,40],(.55+.12*Math.sin(t*21+j*2))*al);if(Math.random()<.2)add({x:hx,y:hy-8,vy:-40,vx:rnd(-8,8),l:.8,c:'255,170,70'})}}},
 banaspati:{d:12,f(t){const x=860-t/12*960,y=640+Math.sin(t*1.6)*52;glow(x,y,150,[255,70,20],.6);glow(x,y,42,[255,190,80],1);for(let i=0;i<4;i++)add({x:x+rnd(-14,14),y:y+rnd(-14,14),vx:rnd(20,75),vy:rnd(-60,-10),l:rnd(.4,1.1),s:pick([1,2,3]),c:pick(['255,120,30','255,200,90','220,50,20'])});ruang(()=>{g.fillStyle='#2a0703';for(const k of[-1,1]){g.beginPath();g.ellipse(x+k*10,y-4,5,7,k*.4,0,TAU);g.fill()}g.beginPath();g.ellipse(x,y+13,9,5+Math.sin(t*9)*2,0,0,TAU);g.fill()})}},
 sayap:{d:8,f(t){const x=900-t/8*1040,y=205+Math.sin(t*1.2)*26,w=Math.sin(t*4.4)*30;ruang(()=>{g.fillStyle='rgba(5,6,11,.96)';for(const k of[-1,1]){g.beginPath();g.moveTo(x,y-8);g.quadraticCurveTo(x+k*46,y-34-w,x+k*118,y-w*.9);g.quadraticCurveTo(x+k*92,y+4-w*.3,x+k*84,y+16-w*.1);g.quadraticCurveTo(x+k*66,y+4,x+k*56,y+20);g.quadraticCurveTo(x+k*36,y+6,x+k*10,y+18);g.fill()}g.beginPath();g.ellipse(x,y+6,11,25,0,0,TAU);g.fill();g.beginPath();g.moveTo(x-9,y+24);g.lineTo(x,y+54);g.lineTo(x+9,y+24);g.fill()})}},
 beringin:{d:10,f(t){const a=ez(t/1.8)*(1-ez((t-8)/1.8)),k=Math.sin(t*2.1)>-.92?1:.05,lx=Math.sin(t*.8)*5;for(const x of[574,640]){glow(x,522,64,[70,255,90],.42*a*k);ruang(()=>{g.globalAlpha=a;g.fillStyle='#b9ffa0';g.beginPath();g.ellipse(x,522,16,9*k,x<600?.22:-.22,0,TAU);g.fill();g.fillStyle='#06240c';g.beginPath();g.ellipse(x+lx,522,4,8*k,0,0,TAU);g.fill();g.globalAlpha=1})}}}
};
/* siluet raksasa & sosok cerita rakyat di kejauhan (gambar sendiri, bukan tokoh film/gim) */
const HITAM='8,14,19';let pudar=1;
const kabutan=(y0,y1,al)=>{const G=g.createLinearGradient(0,y0,0,y1);G.addColorStop(0,`rgba(${HITAM},${al*pudar})`);G.addColorStop(.55,`rgba(${HITAM},${al*.92*pudar})`);G.addColorStop(1,`rgba(${HITAM},0)`);return G};
const tebal=(pts,w0,w1)=>{for(let i=1;i<pts.length;i++){g.lineWidth=w0+(w1-w0)*i/pts.length;g.beginPath();g.moveTo(...pts[i-1]);g.lineTo(...pts[i]);g.stroke()}};
const elp=(x,y,a,b,q=0)=>{g.beginPath();g.ellipse(x,y,a,b,q,0,TAU);g.fill()};
const mm=(x,y,r,c,a)=>{a*=pudar;glow(x,y,r*5,c,a*.55);ruang(()=>{g.globalAlpha=a;g.fillStyle=`rgb(${c.map(v=>Math.min(255,v+60))})`;elp(x,y,r,r);g.globalAlpha=1})};
const muncul=(t,d,a=2,b=2)=>ez(t/a)*(1-ez((t-d+b)/b));
Object.assign(SUASANA,{
 jangkung:{d:26,k:1,f(t){const a=muncul(t,26,2.5,3),st=Math.floor(t/2.2),u=t/2.2-st,h=t>11&&t<17,gs=h?11/2.2:t>=17?(t-6)/2.2:t/2.2,x=-34+gs*30,ph=h?0:gs*Math.PI,y=770;if(!h&&u<dtS/2.2&&t>1){S.shake=5;noise(90,45,.5,.5,'lowpass')}
  ruang(()=>{g.strokeStyle=g.fillStyle=kabutan(250,760,.95*a);g.lineCap='round';g.lineJoin='round';const hy=440+Math.abs(Math.sin(ph))*5,sx=x+Math.sin(t*.7)*3;
   for(const k of[1,-1]){const s=Math.sin(ph)*k;tebal([[x,hy],[x+s*30+7,hy+145-Math.max(0,Math.cos(ph)*k)*20],[x+s*52,y]],11,6)}
   tebal([[x,hy+6],[sx+7,370],[sx+3,322]],20,15);
   for(const k of[1,-1]){const s=-Math.sin(ph)*k*24+Math.sin(t+k)*5;tebal([[sx+k*4,336],[sx+k*24+s*.4,452],[sx+k*18+s,588],[sx+k*24+s*1.2,640]],8,4);for(const j of[-1,0,1])tebal([[sx+k*24+s*1.2,638],[sx+k*24+s*1.2+j*8,668]],3,1.5)}
   const hd=h?.3*Math.sin((t-11)*1.05):0;g.save();g.translate(sx+3,318);g.rotate(hd);elp(0,-12,11,17);for(const[k,q,l]of[[-1,.5,62],[1,.45,70],[-1,1.05,44],[1,1,48]]){const X=Math.sin(q)*l*k,Y=-20-Math.cos(q)*l;tebal([[0,-20],[X*.5,Y*.55-6],[X,Y]],6,2);tebal([[X*.55,Y*.6-4],[X*.55+k*16,Y*.6-26]],3,1.5);tebal([[X*.78,Y*.8],[X*.78-k*12,Y*.8-19]],2.5,1.2)}g.restore()});
  if(h){const o=muncul(t-11.6,5,.4,.5);mm(sx0(x,t)-1,305,2.6,[255,235,190],o);mm(sx0(x,t)+8,306,2.6,[255,235,190],o)}}},
 pengamat:{d:20,k:1,f(t){const a=muncul(t,20,3.8,3),x=150+Math.sin(t*.2)*8,y=lerp(830,560,a),bk=Math.sin(t*1.1)>-.93?1:.06,b2=Math.sin(t*1.1-.35)>-.93?1:.06,l=Math.sin(t*.5)*4,q=Math.sin(t*.33)*.09;ruang(()=>{g.save();g.beginPath();g.rect(-80,0,950,758);g.clip();g.fillStyle=g.strokeStyle=kabutan(y-130,800,.95);g.lineCap='round';g.beginPath();g.moveTo(x-250,900);g.quadraticCurveTo(x-215,y+116,x-64,y+92);g.lineTo(x+64,y+92);g.quadraticCurveTo(x+215,y+116,x+250,900);g.fill();g.translate(x,y);g.rotate(q);g.beginPath();g.moveTo(-34,110);g.quadraticCurveTo(-40,64,-62,22);g.bezierCurveTo(-92,-70,-52,-134,0,-134);g.bezierCurveTo(52,-134,92,-70,62,22);g.quadraticCurveTo(40,64,34,110);g.fill();for(let i=0;i<9;i++){const s=i<4.5?-1:1,v=i%5;tebal([[s*(66-v*5),-60+v*9],[s*(80+v*3)+Math.sin(t*.9+i)*5,10+v*22],[s*(74+v*6)+Math.sin(t*.8+i)*9,70+v*24]],7,1.5)}g.restore()});
   const o=a*cl((t-3)/1.4)*(.75+.25*Math.sin(t*2.7));for(const[k,b]of[[-1,bk],[1,b2]]){const ex=x+Math.cos(q)*k*29+Math.sin(q)*30+l,ey=y-34+Math.sin(q)*k*29;glow(ex,ey,46,[190,225,225],.5*o*b);ruang(()=>{g.globalAlpha=o;g.fillStyle='#dfeee9';elp(ex,ey,7.5,4.6*b,k*.12);g.globalAlpha=1})}}},
 buto:{d:22,k:1,f(t){const a=muncul(t,22,2.2,2.6),x=lerp(-120,205,ez(t/9)*(1-ez((t-14)/8))),ph=t*3,go=t<9||t>14,b=go?Math.abs(Math.sin(ph))*10:Math.sin(t*2)*4,y=560-b,gr=!go?muncul(t-9,5,.8,.8):0;if(go&&Math.abs(Math.sin(ph))<dtS*1.6){S.shake=8}
  ruang(()=>{g.fillStyle=g.strokeStyle=kabutan(330,765,.95*a);g.lineCap='round';for(const k of[-1,1]){const s=go?Math.sin(ph)*k*24:0;tebal([[x+k*34,y+66],[x+k*44+s,y+140],[x+k*46+s*1.3,772]],54,36)}
   g.beginPath();g.moveTo(x-112,y-74);g.quadraticCurveTo(x,y-128,x+112,y-74);g.quadraticCurveTo(x+88,y+20,x+62,y+78);for(let i=0;i<6;i++)g.lineTo(x+62-i*25,y+(i&1?96:138)+Math.sin(t*2+i)*4);g.lineTo(x-62,y+78);g.quadraticCurveTo(x-88,y+20,x-112,y-74);g.fill();for(let i=0;i<34;i++){const k=i&1?1:-1,v=i/34,X=x+k*lerp(110,60,v),Y=y-74+v*150;tebal([[X-k*8,Y-6],[X+k*(12+(i%3)*4)+Math.sin(t*2+i)*2,Y+15]],7,1.5)}for(let i=0;i<16;i++){const u=i/15*2-1,X=x+u*104,Y=y-98+u*u*22;tebal([[X,Y+8],[X+u*9,Y-13-(i%2)*7]],7,1.5)}for(const k of[-1,1]){const s=go?Math.sin(ph)*k*-22:0;tebal([[x+k*82,y-66],[x+k*(116+gr*14),y+8-gr*60],[x+k*(96+gr*44)+s,y+92-gr*190]],40,28);for(const j of[-1,0,1])tebal([[x+k*(96+gr*44)+s+j*10,y+96-gr*198],[x+k*(96+gr*44)+s+j*15,y+122-gr*250]],9,3)}
   g.save();g.translate(x,y-122);g.rotate(Math.sin(t*1.1)*.06);elp(0,0,48,46);for(let i=-7;i<=7;i++){const q=i*.24,w=Math.sin(t*2.2+i)*6;g.beginPath();g.moveTo(Math.sin(q-.13)*42,-Math.cos(q-.13)*40);g.lineTo(Math.sin(q)*(86+(i&1)*14)+w,-Math.cos(q)*(80+(i&1)*16));g.lineTo(Math.sin(q+.13)*42,-Math.cos(q+.13)*40);g.fill()}g.restore()});
  const ex=x+Math.sin(t*1.1)*7;for(const k of[-1,1])mm(ex+k*17,y-140,4,[255,60,30],a*(Math.sin(t*2.3)>-.96?1:.1));ruang(()=>{g.globalAlpha=a*.85;g.globalAlpha*=pudar;g.fillStyle='#d9cfb0';for(const k of[-1,1]){g.beginPath();g.moveTo(ex+k*17,y-96);g.quadraticCurveTo(ex+k*25,y-104,ex+k*22,y-118);g.lineTo(ex+k*11,y-97);g.fill()}g.globalAlpha=1})}},
 naga:{d:21,k:1,f(t){const a=muncul(t,21,2,2);gNaga(t,a,u=>[900-(t*62-u*15)*1,250+Math.sin((t*62-u*15)*.0125)*72+Math.sin(u*.33+t*1.3)*10])}},
 garuda:{d:11,k:1,f(t){const x=lerp(-190,980,t/11),y=205+Math.sin(t*1.1)*34,w=Math.sin(t*3.1),s=1.12;ruang(()=>{g.fillStyle='rgba(6,9,15,.96)';g.save();g.translate(x,y);g.scale(s,s);g.rotate(-.08+Math.sin(t*1.1)*.06);for(const k of[-1,1]){g.beginPath();g.moveTo(k*10,-14);g.quadraticCurveTo(k*70,-60-w*34,k*150,-52-w*66);for(let i=0;i<7;i++){const u=i/6,X=k*(150-u*128),Y=lerp(-52-w*66,20,u);g.lineTo(X+k*4,Y+44-u*18+w*6);g.lineTo(X-k*9,Y+14)}g.fill()}elp(0,6,17,34);g.beginPath();g.moveTo(-12,30);for(let i=-3;i<=3;i++){g.lineTo(i*13,82-Math.abs(i)*6);g.lineTo(i*13+6,60)}g.lineTo(12,30);g.fill();elp(6,-34,13,13);g.beginPath();g.moveTo(14,-40);g.quadraticCurveTo(34,-38,30,-22);g.lineTo(14,-28);g.fill();for(const i of[-6,1,8]){g.beginPath();g.moveTo(i-4,-44);g.lineTo(i-2,-66+Math.abs(i));g.lineTo(i+5,-44);g.fill()}g.lineCap='round';g.strokeStyle=g.fillStyle;for(const k of[-1,1])tebal([[k*7,36],[k*9,62],[k*16,72]],6,3);g.restore()});mm(x+10,y-38,2.6,[255,200,90],1);if(Math.random()<.1)add({x,y:y+30,vx:rnd(-30,10),vy:rnd(20,50),l:3,s:2,c:'60,70,86',w:rnd(0,6),n:1})}},
 kunti:{d:17,k:1,f(t){const a=muncul(t,17,2.6,1.2)*(t>13&&Math.sin(t*31)<0?.35:1),x=682+Math.sin(t*.5)*46,y=662+Math.sin(t*1.15)*17;glow(x,y+20,130,[150,190,200],.2*a);ruang(()=>{g.globalAlpha=a;const G=g.createLinearGradient(0,y-60,0,y+128);G.addColorStop(0,'rgba(196,212,210,.95)');G.addColorStop(.6,'rgba(140,164,168,.7)');G.addColorStop(1,'rgba(120,150,160,0)');g.fillStyle=G;g.beginPath();g.moveTo(x-15,y-46);g.quadraticCurveTo(x-34,y+30,x-40+Math.sin(t*1.7)*9,y+122);for(let i=0;i<6;i++)g.lineTo(x-34+i*14+Math.sin(t*2+i)*7,y+104+(i&1)*24);g.quadraticCurveTo(x+32,y+30,x+15,y-46);g.fill();g.lineCap='round';g.strokeStyle='rgba(170,190,190,.8)';for(const k of[-1,1])tebal([[x+k*14,y-34],[x+k*27+Math.sin(t+k)*4,y+6],[x+k*20+Math.sin(t*1.3+k)*6,y+42]],9,4);g.fillStyle='rgba(8,10,14,.97)';g.beginPath();g.moveTo(x-17,y-62);g.quadraticCurveTo(x,y-90,x+17,y-62);g.quadraticCurveTo(x+30,y,x+22+Math.sin(t*1.4)*6,y+48);g.lineTo(x+8,y+10);g.lineTo(x+4,y-48);g.lineTo(x-4,y-48);g.lineTo(x-8,y+16);g.lineTo(x-24+Math.sin(t*1.4+1)*6,y+52);g.quadraticCurveTo(x-30,y,x-17,y-62);g.fill();g.globalAlpha=1})}},
 genderuwo:{d:19,k:1,f(t){const k=ez(t/3)*(1-ez((t-15)/3)),x=lerp(640,498,k),y=852,b=Math.sin(t*1.5)*4;ruang(()=>{g.save();g.beginPath();g.rect(330,400,278,470);g.clip();g.fillStyle=g.strokeStyle=kabutan(590,866,.97);g.lineCap='round';elp(x,y-112+b,52,82);elp(x,y-172+b,66,42);for(const s of[-1,1]){tebal([[x+s*24,y-60],[x+s*27,y+6]],36,28);tebal([[x+s*58,y-176+b],[x+s*76,y-108+b],[x+s*66,y-46+b]],29,19)}elp(x,y-222+b,33,36);for(let i=0;i<46;i++){const q=i/46*TAU,rx=i%3?60:36,ry=i%3?88:40,cy=i%3?y-122:y-222;const X=x+Math.sin(q)*rx,Y=cy+b+Math.cos(q)*ry;tebal([[X,Y],[X+Math.sin(q)*13+Math.sin(t*2+i)*2,Y+Math.cos(q)*8+9]],5,1.5)}g.restore()});const o=k*(Math.sin(t*1.9)>-.95?1:.1);if(x<570)for(const s of[-1,1])mm(x+s*12+Math.sin(t*.7)*3,y-226+b,4,[255,40,20],o)}},
 kereta:{d:13,k:1,f(t){const X=960-t*62,al=x=>cl((x-432)/70);const kuda=(x,o)=>{const f=t*13+o,b=-Math.abs(Math.sin(f))*5;g.globalAlpha=al(x);elp(x,806+b,31,14);tebal([[x-22,800+b],[x-44,770+b],[x-58,764+b]],15,10);tebal([[x-56,762+b],[x-74,776+b]],12,7);g.beginPath();g.moveTo(x-50,758+b);g.lineTo(x-51,744+b);g.lineTo(x-43,757+b);g.fill();for(let i=0;i<5;i++)tebal([[x-28-i*5,786-i*5+b],[x-10-i*5+Math.sin(f+i)*4,774-i*5+b]],5,1.5);tebal([[x+29,800+b],[x+50,806+b+Math.sin(f)*7],[x+58,822+b]],8,2);for(const[v,q]of[[-20,0],[-13,1.7],[17,3.1],[24,4.6]]){const s=Math.sin(f+q);tebal([[x+v,814+b],[x+v+s*13,830+b],[x+v+s*19-5,846-Math.max(0,Math.cos(f+q))*9]],7,4)}};
  ruang(()=>{g.fillStyle=g.strokeStyle=`rgba(${HITAM},.95)`;g.lineCap='round';kuda(X,0);kuda(X+20,1.1);const c=X+126;g.globalAlpha=al(c);tebal([[X+20,804],[c-40,812]],4,3);g.beginPath();g.moveTo(c-44,818);g.lineTo(c-52,762);g.quadraticCurveTo(c,738,c+52,762);g.lineTo(c+44,818);g.fill();for(let i=-2;i<=2;i++){g.beginPath();g.moveTo(c+i*20-7,754);g.lineTo(c+i*20,728+Math.abs(i)*5);g.lineTo(c+i*20+7,754);g.fill()}g.lineWidth=4;for(const w of[-32,34]){g.beginPath();g.arc(c+w,826,20,0,TAU);g.stroke();for(let i=0;i<6;i++){const q=i*1.047-t*4;g.beginPath();g.moveTo(c+w,826);g.lineTo(c+w+Math.cos(q)*19,826+Math.sin(q)*19);g.stroke()}}g.globalAlpha=al(c);g.fillStyle='rgba(120,215,190,.75)';g.fillRect(c-17,768,34,26);g.fillStyle=`rgba(${HITAM},.95)`;elp(c+2,782,7,9);g.globalAlpha=1});const c=X+126;glow(c,780,60,[90,220,180],.5*al(c));glow(c-54,770,42,[255,170,70],.8*al(c));if(Math.random()<dtS*9)noise(500,220,.06,.3*al(X))}}});
function gNaga(t,a,h,buka){const n=46;ruang(()=>{g.fillStyle=`rgba(7,11,18,${.95*a*pudar})`;for(let u=n;u>=0;u--){const[x,y]=h(u),r=(u<4?20+u*1.6:26*(1-u/n)**.6+3);elp(x,y,r,r*.94);if(u%2==0&&u<n-3){const[x2,y2]=h(u+1),q=Math.atan2(y2-y,x2-x);g.save();g.translate(x,y);g.rotate(q);g.beginPath();g.moveTo(-9,r*.7);g.lineTo(5,r+15);g.lineTo(9,r*.7);g.fill();g.restore()}if(u==9||u==27){g.lineCap='round';g.strokeStyle=g.fillStyle;const s=Math.sin(t*3+u)*12;tebal([[x,y+12],[x+13+s,y+42],[x-3+s,y+60]],11,5)}}
   const[x,y]=h(0),[x2,y2]=h(2),q=Math.atan2(y-y2,x-x2),bk=buka??.16+.13*Math.sin(t*1.9);g.save();g.translate(x,y);g.rotate(q);g.scale(1,q>1.6||q<-1.6?-1:1);for(const s of[-1,1]){g.save();g.rotate(s*bk);g.beginPath();g.moveTo(-14,s*3);g.quadraticCurveTo(26,s*26,66,s*(s<0?12:6));g.lineTo(60,s*1);g.lineTo(-8,0);g.fill();g.restore()}for(const[i,l]of[[-6,44],[4,54],[14,40]]){g.beginPath();g.moveTo(i-9,-16);g.lineTo(i-20,-16-l);g.lineTo(i+7,-18);g.fill()}g.strokeStyle=g.fillStyle;tebal([[52,-8],[84,-24+Math.sin(t*4)*8],[62,-48+Math.sin(t*3)*8]],4,1.5);g.restore()});
  const[x,y]=h(0);mm(x-13,y-9,4.6,[255,190,60],a);if(Math.sin(t*1.9)>.7&&Math.random()<.5)add({x:x-58,y:y+6,vx:rnd(-120,-60),vy:rnd(-20,30),l:rnd(.4,1),s:pick([1,2,3]),c:pick(['255,150,50','255,210,110'])})}
let dtS=.03;const sx0=(x,t)=>x+Math.sin(t*.7)*3;
let lari=-1,nl=11;

/* ---------- Sang Penjaga berdiri & berkeliling (tubuh 2.5D di mesin.js: diri()) ---------- */
const TG={x:322,y:1262,s:.62,a:0,tn:0,tl:0,hd:0,ar:0,j:0,cr:0,vx:0,vy:0,ct:0,cv:0,pg:0,nk:0,bh:0},DK={a:1,naik:0};let lk=null,lkNext=20,pancing=null;
const pilihKata=k=>{const A=C.LAKON[k],B=A.filter(punya);return kocok('lk_'+k,B.length?B:A)};
// kaki menapak di tanah: satu kaki diam di tempatnya sementara badan bergerak, kaki lain melangkah ke depan
const KK=[{x:0,y:0},{x:0,y:0}],DL=[-57,78];let giliran=0,jedaK=0,lamaK=0,kakiSiap=false;
const taruh=()=>{KK.forEach((k,i)=>{k.x=TG.x+DL[i]*TG.s;k.y=TG.y;k.u=-1;k.l=0;k.p=0});kakiSiap=true;TG.lx=TG.x;TG.ly=TG.y;TG.vx=TG.vy=0};
function kaki(dt){if(!kakiSiap||TG.a<.02){taruh()}
 const vx=(TG.x-TG.lx)/dt,vy=(TG.y-TG.ly)/dt;TG.lx=TG.x;TG.ly=TG.y;const h=Math.min(1,dt*14);TG.vx=lerp(TG.vx,vx,h);TG.vy=lerp(TG.vy,vy,h);
 const v=Math.hypot(TG.vx,TG.vy)/TG.s,jln=v>14,D=cl(.50-v*.0006,.34,.46),J=.07;jedaK-=dt;
 const R0=i=>[TG.x+DL[i]*TG.s,TG.y];
 if(KK[0].u<0&&KK[1].u<0&&jedaK<=0){const g=giliran,[rx,ry]=R0(g),e=Math.hypot(KK[g].x-rx,KK[g].y-ry)/TG.s;if(jln||e>16){const k=KK[g];k.u=0;k.ax=k.x;k.ay=k.y;k.D=jln?D:.34;k.t=cl(v/170,.35,1)}else giliran=1-g}
 KK.forEach((k,i)=>{if(k.u>=0){k.u=Math.min(1,k.u+dt/k.D);const [rx,ry]=R0(i),sisa=(1-k.u)*k.D,st=(k.D+2*J)/2,bx=rx+TG.vx*(sisa+(jln?st:0)),by=ry+TG.vy*(sisa+(jln?st:0)),u=k.u,m=u*u*u*(u*(u*6-15)+10);k.x=lerp(k.ax,bx,m);k.y=lerp(k.ay,by,m);k.l=Math.sin(Math.PI*Math.pow(u,.85))*(jln?34+26*k.t:20);k.p=u<.4?-ez(u/.4)*.55*k.t:lerp(-.55*k.t,.35*k.t,ez((u-.4)/.45))*(1-ez((u-.85)/.15));if(k.u>=1){k.u=-1;k.l=0;k.p=0;giliran=1-i;jedaK=J;if(TG.a>.5)noise(380,110,.12,.3*TG.s,'lowpass')}}});
 const s=KK.find(k=>k.u>=0),u=s?s.u:-1,ki=s?KK.indexOf(s):giliran,am=cl(v/150);
 const tp=s?(ki==0?1:-1)*Math.sin(Math.PI*u)*11*Math.max(am,.35):0;TG.pg=lerp(TG.pg,tp,Math.min(1,dt*9));
 TG.nk=lerp(TG.nk,s?-Math.sin(Math.PI*u)*13*am:5*am,Math.min(1,dt*12));TG.bh=lerp(TG.bh,s?(ki==0?1:-1)*Math.sin(Math.PI*u)*am:0,Math.min(1,dt*7));
 // mantel tertinggal dan berayun seperti kain
 const tj=cl(TG.vx/TG.s*.16,-42,42)+TG.pg*1.5,N=Math.max(1,Math.ceil(dt/.012)),q=dt/N;for(let n=0;n<N;n++){TG.cv+=((tj-TG.ct)*46-TG.cv*6.2)*q;TG.ct+=TG.cv*q}
 const o=i=>{const k=KK[i],[rx,ry]=R0(i);return[cl((k.x-rx)/TG.s,-170,170),cl((k.y-ry)/TG.s,-90,90),k.l,k.p]};K.kA=o(0);K.kB=o(1);K.j4=[TG.ct,TG.cr,TG.pg,TG.nk]}
const JAUH=[835,955,.27];
const L_={
 bangun:(d=1.7)=>({d,m(){Object.assign(TG,{x:322,y:1262,s:.62,tl:0,tn:0,j:0,cr:1,arah:0});taruh()},f(t){const u=t/d;DK.naik=ez(u/.42);DK.a=1-ez((u-.36)/.12);TG.a=ez((u-.33)/.1);TG.cr=1-ez((u-.36)/.64);TG.tl=-.10*(1-ez((u-.4)/.5));TG.arah=0}}),
 duduk:(d=1.7)=>({d,f(t){const u=1-t/d;DK.naik=ez(u/.42);DK.a=1-ez((u-.36)/.12);TG.a=ez((u-.33)/.1);TG.cr=1-ez((u-.36)/.64);TG.tl=-.10*(1-ez((u-.4)/.5));TG.arah=0},e(){DK.a=1;DK.naik=0;TG.a=0;TG.cr=0}}),
 // lewat titik-titik; keluar=true: tidak melambat di ujung
 jalan:(titik,keluar=false,masuk=false)=>{const s={d:1,m(){const P=[[TG.x,TG.y,TG.s],...titik];this.P=P;this.L=[0];for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i];this.L.push(this.L[i-1]+Math.hypot(b[0]-a[0],(b[1]-a[1])*1.5)/((a[2]+b[2])/2))}this.W=this.L.at(-1);const r1=masuk?0:.9,r2=keluar?0:.9;this.r=[r1,r2];this.V=175;this.d=this.W/this.V+(r1+r2)/2;s.d=this.d},
  f(t){const V=this.V,[a,b]=this.r,d=this.d,I=(x,r)=>{const u=x/r;return r*(u*u*u-u*u*u*u/2)};let w=t<a?V*I(t,a):V*(t-a/2);if(b&&t>d-b)w=this.W-V*I(d-t,b);w=cl(w,0,this.W);let i=1;while(i<this.L.length-1&&w>this.L[i])i++;const u=(w-this.L[i-1])/(this.L[i]-this.L[i-1]||1),P=this.P,A=P[i-1],B=P[i],Z=P[i-2]||A,N=P[i+1]||B,cr=(k)=>{const p0=Z[k],p1=A[k],p2=B[k],p3=N[k];return .5*(2*p1+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u*u*u)};TG.x=cr(0);TG.y=cr(1);TG.s=cr(2);const v=Math.hypot(TG.vx,TG.vy)+1;TG.arah=cl(TG.vx/v*1.1,-1,1)*cl(v/60);TG.tlT=-cl(TG.vx/TG.s/175,-1,1)*.035}};return s},
 diam:(d,kata,ar=0)=>({d,kata,f(t){TG.arah=Math.sin(t*.8)*.6*cl(t);TG.arT=ar*(muncul(t,d,.9,.9));TG.tlT=Math.sin(t*.6)*.012}}),
 hilang:d=>({d,m(){TG.a=0;TG.j=0;TG.cr=0},f(){}}),
 letak:(x,y,s,j=0)=>({d:.02,f(){},m(){Object.assign(TG,{x,y,s,j,a:.03,tl:0,cr:0,tn:0});taruh()}}),
 intip:(sisi,d,kata)=>({d,kata,m(){const k=sisi=='kanan'?1:-1;this.k=k;Object.assign(TG,{x:393+k*560,y:1420,s:.84,a:1,j:0,tl:0,cr:0});taruh()},f(t){const u=muncul(t,d,1.5,.8),k=this.k;TG.tl=k*(.05+u*(.31+.02*Math.sin(t*1.7)));TG.arah=-k;TG.hdT=k*.12*u+Math.sin(t*2.1)*.05;TG.x=393+k*(620-u*80);TG.tlT=TG.tl;taruh()}})};
const KURSI=[322,1262,.62],PULANG=[[700,1085,.41],[728,1318,.68],KURSI];
const balik=()=>[L_.letak(...JAUH,.35),L_.jalan(PULANG,false,true),L_.duduk()];
const LAKON={
 kanan:()=>[L_.diam0(1.4,'pergi'),L_.bangun(),L_.jalan([[640,1370,.74],[1010,1500,.88]],true),L_.hilang(.7),L_.intip('kanan',6.5,'intip'),L_.hilang(.2),...balik(),L_.diam0(3,'kembali')],
 dekat:()=>[L_.bangun(),L_.jalan([[380,1650,1]]),L_.diam(6.5,'dekat',-.55),L_.jalan([[620,1950,1.3],[1250,2300,1.6]],true),L_.hilang(.4),...balik()],
 kiri:()=>[L_.diam0(1.4,'pergi'),L_.bangun(),L_.jalan([[120,1370,.74],[-260,1490,.88]],true),L_.hilang(.7),L_.intip('kiri',6,'intip'),L_.hilang(.2),...balik(),L_.diam0(3,'kembali')],
 patroli:()=>[L_.bangun(),L_.jalan([[640,1370,.74],[1010,1500,.88]],true),L_.hilang(1.8),L_.letak(850,900,.2,.5),L_.jalan([[560,898,.2]],false,true),L_.diam(4.5,'jauh'),L_.jalan([[680,930,.24],[800,1030,.36],[735,1318,.68],KURSI]),L_.duduk()],
 api:()=>[L_.bangun(),L_.jalan([[230,1345,.7]]),L_.diam(7,'tegak',-.4),L_.jalan([KURSI]),L_.duduk()],
 kejutan:()=>[L_.diam0(1.4,'pergi'),L_.bangun(),L_.jalan([[120,1370,.74],[-260,1490,.88]],true),L_.hilang(1.3),L_.intip('kanan',6.5,'intip'),L_.hilang(.2),...balik(),L_.diam0(3,'kembali')]};
// ---- diserang: makhluk menerjang, lentera membara besar, makhluk lari jadi bara ----
const skala=(x,y,X,Y,z,f)=>{const o=K.cam;if(Math.abs(z-1)<.01)z=1.01;K.cam=[(X-x*z)/(1-z),(Y-y*z)/(1-z),z];f();K.cam=o};
const MUSUH={kunti:0,bulu:1,rata:2};
// makhluk sudah dirender jadi rangkaian gambar: mk/<tipe>.bin (dibuat dengan alat/ekspor_makhluk.js)
const PAK=[0,1,2].map(()=>null),SIAP=new Map;let mkAkhir=null;
const muatPak=async i=>{if(PAK[i])return;PAK[i]=[];try{const b=await(await fetch('mk/'+i+'.bin?v=1')).arrayBuffer(),d=new DataView(b),n=d.getUint32(0,true);let o=4+n*4;const L=[];for(let k=0;k<n;k++){const z=d.getUint32(4+k*4,true);L.push(new Blob([new Uint8Array(b,o,z)],{type:'image/webp'}));o+=z}PAK[i]=L}catch(e){PAK[i]=null}};
const bingkai=(tp,i)=>{const L=PAK[tp];if(!L||!L.length)return null;for(let k=i;k<Math.min(L.length,i+9);k++){const q=tp+'_'+k;if(!SIAP.has(q)){SIAP.set(q,null);createImageBitmap(L[k],{premultiplyAlpha:'none'}).then(b=>SIAP.set(q,b))}}for(const[q,b]of SIAP){const[a,k]=q.split('_');if(b&&(+a!=tp||+k<i-2||+k>i+12)&&b!==mkAkhir){b.close&&b.close();SIAP.delete(q)}}const b=SIAP.get(tp+'_'+i)||SIAP.get(tp+'_'+(i-1));if(b)mkAkhir=b;return b?{a:1,img:b}:null};
const mk0=(tipe,x,y,s,o={})=>Object.assign({a:1,t:T,tipe,rahang:0,raih:0,bakar:0,hidup:1,kotak:[x,y,s],putar:[0,0,0],capi:[.5,.22,.08],lam:[TG.x,TG.y-1340*TG.s],clam:[.10,.07,.05]},o);
// daftar mata yang menatap dari hutan
const MATA=[[64,742],[176,706],[452,735],[528,706],[668,762],[744,716],[300,722]].map((m,i)=>({x:m[0],y:m[1],o:.5+i*.37}));
const intaian=(a,t)=>MATA.forEach((m,i)=>{const q=TG.S&&TG.S.mk3d;if((TG.a>.5&&Math.abs(m.x-TG.x-10)<190*TG.s+20)||(q&&Math.abs(m.x-q.kotak[0])<q.kotak[2]*1.25))return;const b=a*cl((t-m.o)/.25)*(Math.sin(t*1.9+i*2.7)>-.93?1:.05);if(b>.02)for(const k of[-1,1]){const x=m.x+k*(5+i%3)+Math.sin(t*.4+i)*2;glow(x,m.y,15,[210,225,215],.35*b);ruang(()=>{g.globalAlpha=b;g.fillStyle='#e8efe6';elp(x,m.y,2.3,1.5);g.globalAlpha=1})}});
L_.serang=k=>({d:15.5,m(){TG.S={k,bara:0};sunyi=0;this.h=0;this.kd=-1},f(t,dt){const s=TG.S,tp=MUSUH[k],J=7.0;let gl=0,mk=null;
   // 0-3: semua mendadak sunyi, api mengecil, mata-mata terbuka
   const gp=ez(t/2.6)*(1-ez((t-10.4)/2.4));sunyi=gp;const ked=t<J?(Math.sin(t*31)*Math.sin(t*17.3)>.55?.72:1):1;
   S.wa=[lerp(1,.54,gp)*ked,lerp(1,.63,gp)*ked,lerp(1,.76,gp)*ked];S.api=[lerp(1,.42,gp),lerp(.52,.17,gp),lerp(.16,.06,gp)];S.cam=[400,740,1.0+.05*ez(t/6)];
   if(!this.a){this.a=1;muatPak(tp);dengung(J-.35,.34);derit()}if(t<J-.4&&t>this.h){this.h=t+lerp(1.15,.42,t/J);jantung(lerp(.35,.8,t/J))}
   TG.arah=t<2?-.4:.9;TG.hdT=t>1.2&&t<J?.05+.03*Math.sin(t*9)*(t>4?1:0):0;TG.tlT=t>3&&t<J?.04:0;TG.arT=t>J&&t<10.5?-.85:-.05;
   S.front.push(()=>intaian(gp*(t<J?1:1-ez((t-J)/.6)),t-.9));
   // 3-6.6: lampu berkedip; setiap menyala dia sudah lebih dekat
   const K_=[3.1,4.3,5.35,6.45],D_=[.18,.17,.2,.55];K_.forEach((q,i)=>{if(t>q&&t<q+D_[i])gl=.985;if(t>q&&this.kd<i){this.kd=i;tone(90,40,.12,.5);if(i<3)derit()}});
   const w=Math.floor(t*9),rq=(q,z)=>{const v=Math.sin(w*q*12.9898+z)*43758.5;return v-Math.floor(v)-.5};
   if(t>3.2&&t<6.5){const st=t<4.4?0:t<5.45?1:2,q=[[664,640,92,.06,0],[610,600,168,.12,.05],[548,575,262,.35,.45]][st];mk=mk0(tp,q[0]+rq(1,2)*5,q[1]+rq(2,1)*5,q[2],{t:w/9,rahang:q[3]+Math.max(0,rq(3,4))*.25,raih:q[4],putar:[-.35+rq(1.7,3)*.16,.10,[.32,-.42,.5][st]+rq(2.3,7)*.22],capi:[.62,.27,.10],clam:[.34,.24,.16],hidup:tp==1?1:.7})}
   // 7: menerjang ke layar
   if(t>J&&t<9.9){const u=ez((t-J)/.30),m=ez((t-J-.95)/1.5),b=cl((t-J-1.0)/1.75);if(!this.j){this.j=1;jerit(.55);boom()}
    s.bara=ez((t-J-.62)/.35)*(1-ez((t-10.6)/2));if(!this.b&&t>J+.62){this.b=1;boom();noise(300,2600,1.8,.8);if(!cur)bicaralah(pilihKata('usir'))}
    const x=lerp(lerp(560,410,u),690,m),y=lerp(lerp(560,640,u),500,m),z=lerp(lerp(300,610,u),270,m),gt=t<J+1?9:4;mk=mk0(tp,x+Math.sin(t*71)*gt,y+Math.cos(t*63)*gt,z,{t:t*1.6,rahang:lerp(.5,1.05,u)-.1*Math.abs(Math.sin(t*38)),raih:lerp(.5,1.1,u)*(1-.4*m),bakar:b*1.05,putar:[lerp(-.1,-.55,m)+Math.sin(t*47)*.05,-.10+.25*m,Math.sin(t*53)*.07+.3*m],capi:[.9,.45,.2],clam:[.95+1.5*s.bara,.80+.35*s.bara,.66-.25*s.bara]});
    if(b>.05&&b<1)for(let i=0;i<9;i++)add({x:x+rnd(-.5,.5)*z*1.1,y:y+rnd(-.5,1.6)*z,vx:rnd(20,230),vy:rnd(-210,-30),l:rnd(.5,1.8),s:pick([1,2,3,4]),c:pick(['255,150,50','255,90,30','255,220,120'])});S.shake=lerp(16,5,cl((t-J)/1.2))*(1-m*.6)}
   else s.bara=t>J?1-ez((t-10.2)/2):0;
   if(s.bara>.05){S.kilat=Math.max(S.kilat,.10*Math.sin(Math.PI*cl((t-J-.6)/.6)));const q=s.bara;S.wa=S.wa.map((v,i)=>lerp(v,[1.15,1,.84][i],q*.8))}
   // 12.6: satu pasang mata masih ada
   if(t>12.4&&t<14.6)S.front.push(()=>{const b=muncul(t-12.4,2.2,.4,.12);for(const k of[-1,1]){glow(655+k*7,742,20,[255,70,40],.6*b);ruang(()=>{g.globalAlpha=b;g.fillStyle='#ffd9c0';elp(655+k*7,742,2.8,1.8);g.globalAlpha=1})}});
   S.gelap=Math.max(S.gelap,gl);s.mk3d=mk;const fi=mk?(t<6.6?Math.floor(t*9)-28:30+Math.floor((t-J)*30)):t<J&&t>6?30:0;s.mk=mk?bingkai(tp,fi):(t>1&&t<J&&bingkai(tp,fi),null);
   S.front.push(()=>{const h=kepalaDi();if(!h||s.bara<.02)return;const[x,y]=h;glow(x,y,560*s.bara,[255,140,50],.5*s.bara);glow(x,y,230*s.bara,[255,215,130],.75*s.bara);const r=(t-J-.62)/.9;if(t<J+3)for(let i=0;i<10*s.bara;i++)add({x:x+20,y:y-10+rnd(-24,24),vx:(700-x)*rnd(.9,1.9),vy:rnd(-160,190),g:-60,l:rnd(.35,.75),s:pick([2,3,4,5]),c:pick(['255,240,180','255,190,80','255,120,30'])});if(r>0&&r<1)ruang(()=>{g.globalAlpha=(1-r)*.6;g.strokeStyle='#ffd58a';g.lineWidth=16*(1-r)+2;g.beginPath();g.ellipse(x,y,r*760,r*620,0,0,TAU);g.stroke();g.globalAlpha=1})})},e(){TG.S=null;sunyi=0}});
for(const k in MUSUH)LAKON['serang_'+k]=()=>[L_.bangun(),L_.jalan([[235,1310,.66]]),L_.serang(k),L_.diam(3.2,'selesai',-.2),L_.jalan([KURSI]),L_.duduk()];
// sekilas: api berkedip, sesosok berdiri di dekat pohon, lalu lenyap
SUASANA.sekilas={d:6.5,k:1,f(t){const tp=this.tp??=0,g1=ez(t/1.6)*(1-ez((t-4.9)/1.5));S.wa=[lerp(1,.5,g1),lerp(1,.58,g1),lerp(1,.68,g1)];sunyi=g1;S.api=[lerp(1,.5,g1),lerp(.52,.2,g1),.08];if(t<.1){this.p=0;muatPak(tp);dengung(4.4,.22)}
  if((t>1.9&&t<2.05)||(t>3.1&&t<3.28)||(t>4.55&&t<4.75))S.gelap=.98;if((t>1.98&&t<3.2)||(t>3.2&&t<4.65)){const d=t>3.2,w=Math.floor(t*8);TG.mk=bingkai(tp,d?12+w%8:w%8)}if(t>4.6&&!this.p){this.p=1;tone(80,38,.5,.6);this.tp=(tp+1)%3}if(t>6)sunyi=0}};

/* ---------- berdiri membaca buku (b_badan.png + halaman.jpg) ---------- */
const HAL=new Image;HAL.src=(window.IMG||{})['halaman.jpg']||'img/halaman.jpg';
const BK={a:0,x:300,y:404,z:1,kiri:0,kanan:1,lipat:-1,depan:1,blk:3,sinar:0};
const bkT=(X,Y)=>[(X-393)*BK.z+BK.x,(Y-425)*BK.z+BK.y+Math.sin(T*1.45)*-1.5];
function lembar(pg,u,redup=0){const n=16,c=Math.cos(Math.PI*u),s=Math.sin(Math.PI*u),k=(1-c)/2,W0=196,pt=q=>{const b=Math.sin(Math.PI*q)*s*26,x=384+lerp(196,-174,k)*q*(1)+0,yt=803+lerp(-37,-46,k)*q-s*q*96-b,yb=1007+lerp(-50,-60,k)*q-s*q*78-b,xb=384+lerp(229,-210,k)*q;return[bkT(x,yt),bkT(xb,yb)]};const L=u>.5;
 for(let i=0;i<n;i++){const[a,b]=pt(i/n),[d]=pt((i+1)/n),sw=340/n,sx=L?340-(i+1)*sw:i*sw;g.save();if(L){const[a2,b2]=pt((i+1)/n);g.transform((a[0]-a2[0])/sw,(a[1]-a2[1])/sw,(b2[0]-a2[0])/420,(b2[1]-a2[1])/420,a2[0],a2[1])}else g.transform((d[0]-a[0])/sw,(d[1]-a[1])/sw,(b[0]-a[0])/420,(b[1]-a[1])/420,a[0],a[1]);g.drawImage(HAL,pg*340+sx,0,sw,420,0,0,sw+1,420);g.globalCompositeOperation='multiply';g.fillStyle='rgba(255,196,120,.62)';g.fillRect(0,0,sw+1,420);g.globalCompositeOperation='source-over';const g0=redup+s*.28*(1-i/n)+.42*Math.exp(-i/1.6);if(g0>.02){g.globalAlpha*=Math.min(.8,g0);g.fillStyle='#1a0d04';g.fillRect(0,0,sw+1,420)}g.restore()}}
function gambarBuku(){if(BK.a<.98||!HAL.complete)return;ruang(()=>{const lubang=()=>{g.beginPath();g.rect(-50,300,900,1100);for(const[x,y,a,b,q]of[[190,850,52,60,.5],[588,852,56,48,-.45]]){const[X,Y]=bkT(x,y);g.moveTo(X+a*Math.cos(q),Y+a*Math.sin(q));g.ellipse(X,Y,a,b,q,0,TAU)}g.clip('evenodd')};
  g.save();lubang();if(BK.lipat>=0){lembar(BK.kanan2,0,.05);lembar(BK.kiri,1,.05)}else if(BK.ubah){lembar(BK.kanan,0,.05);lembar(BK.kiri,1,.05)}g.restore();if(BK.lipat>=0)lembar(BK.lipat<.5?BK.depan:BK.blk,BK.lipat)});
 const[X,Y]=bkT(384,880);glow(X,Y-40,330,[255,190,90],.30*BK.sinar);glow(X,Y,150,[255,225,150],.22*BK.sinar)}
L_.baca=()=>({d:15,m(){const A=C.CERITA.mawar.filter(punya);this.s=kocok('baca',A);const v=punya(this.s);this.d=Math.max(13,4.4+(v?v[0]:6)+2.6);Object.assign(BK,{a:0,kiri:0,kanan:1,lipat:-1,ubah:0,sinar:0});this.pg=[0,1];this.n=0},f(t){const d=this.d,m=muncul(t,d,.5,.5);TG.arah=0;TG.arT=0;BK.a=ez((t-.12)/.22)*(1-ez((t-d+.34)/.22));TG.a=1-ez((t-.2)/.16)*(1-ez((t-d+.42)/.16));bicara=Math.max(bicara,.9*Math.sin(Math.PI*cl(t/.5)),.9*Math.sin(Math.PI*cl((t-d+.5)/.5)));
   BK.sinar=ez((t-.5)/1.6)*(1-ez((t-d+1.2)/.8))*(.62+.06*Math.sin(t*3.1)+.05*Math.sin(t*7.7));TG.hdT=.07+.02*Math.sin(t*.9);BK.x=300+Math.sin(t*.35)*5;BK.y=404+Math.sin(t*.5)*3;S.wa=[lerp(1,.80,m),lerp(1,.80,m),lerp(1,.86,m)];S.cam=[300,560,1.02+.05*ez(t/d)];
   const F=[[1.5,3,2],[2.7,0,4],[d*.62,3,1]];BK.lipat=-1;F.forEach(([q,bl,kn],i)=>{const u=(t-q)/.95;if(u>=0&&u<1){if(this.n==i){this.n=i+1;BK.depan=BK.kanan;BK.blk=bl;BK.kanan2=kn;noise(1500,3800,.55,.32,'bandpass',.8)}BK.lipat=ez(u)}else if(u>=1&&BK.kanan!=kn&&this.n==i+1){BK.kiri=bl;BK.kanan=kn;BK.ubah=1}});
   if(t>1.5&&t<d-1&&Math.random()<.5){const[X,Y]=bkT(rnd(200,570),rnd(830,930));add({x:X,y:Y,vy:rnd(-120,-40),vx:rnd(-14,14),l:rnd(1.4,3),s:pick([1,1,2,3]),c:pick(['255,214,130','255,180,80']),w:rnd(0,6)})}
   if(!this.k&&t>3.9){this.k=1;if(!cur)bicaralah(this.s.replace(/^@\w+ /,''),this.s)}S.front.push(gambarBuku)},e(){BK.a=0;BK.sinar=0;TG.a=1}});
LAKON.buku=()=>[L_.bangun(),L_.jalan([[300,2057,1.32]]),L_.baca(),L_.jalan([[620,2200,1.45],[1250,2400,1.65]],true),L_.hilang(.4),...balik()];
L_.diam0=(d,kata)=>({d,kata,f(){}});
function lakon(k){TG.S=null;BK.a=0;sunyi=0;pudar=1;k=k||kocok('lakon',Object.keys(LAKON));lk={k,s:LAKON[k](),i:-1,t:0};lkLanjut()}
function lkLanjut(){lk.i++;lk.t=0;const s=lk.s[lk.i];if(!s){lk=null;lkNext=T+rnd(13,24);TG.a=0;TG.cr=0;DK.a=1;DK.naik=0;return}s.m&&s.m();if(s.kata&&!cur&&!bc)lk.kata=pilihKata(s.kata)}
function langkah(dt){dtS=dt;if(cur&&lk){lk=null;TG.S=null;pudar=1;sunyi=0;BK.a=0;lkNext=T+cur.d+rnd(10,18)}
 if(pancing&&!lk&&!cur&&!KQ.length&&!bc){su=null;const k=pancing;pancing=null;lakon(k)}
 if(!lk&&!cur&&T>lkNext&&!su&&!Q.length&&!bc)lakon();
 TG.arT=0;TG.hdT=0;TG.tlT=null;TG.arah=lk?TG.arah:0;if(lk){lk.t+=dt;const s=lk.s[lk.i];s.f(Math.min(lk.t,s.d),dt);if(lk.kata&&lk.t>.5){bicaralah(lk.kata);lk.kata=null}const omong=bc&&s.kata&&bc.t<bc.d-.4;if(lk.t>=s.d&&!omong){s.e&&s.e();lkLanjut()}else if(lk.t>=s.d&&omong)lk.t=Math.min(lk.t,s.d-(s.k?1.2:.75))}
 else{const k=Math.min(1,dt*7);if(TG.a>.02&&DK.a<.98&&Math.random()<.6)add({x:TG.x+rnd(-60,60),y:TG.y-rnd(0,700),vy:rnd(-60,-10),l:rnd(.4,1),s:pick([1,2,3]),c:'255,170,80'});TG.a=lerp(TG.a,0,k);DK.a=lerp(DK.a,1,k);DK.naik*=1-k}
 if(TG.tlT!=null)TG.tl=lerp(TG.tl,TG.tlT,Math.min(1,dt*3.5));if(lk&&TG.a>0&&TG.a<1&&TG.j)TG.a=Math.min(1,TG.a+dt*1.2);else if(lk&&lk.s[lk.i]&&lk.s[lk.i].P)TG.a=Math.min(1,TG.a+dt*1.2);TG.j*=TG.s>.4?0:1;if(TG.j&&TG.s>.2)TG.j=.5*cl((.42-TG.s)/.2);kaki(dt);
 TG.tn=lerp(TG.tn,cl(TG.arah||0,-1,1),Math.min(1,dt*3));TG.hd=lerp(TG.hd,TG.hdT-TG.pg*.0016+Math.sin(T*.7)*.03+(bicara>.06?Math.sin(T*4.3)*.045*cl(bicara*1.6):0),Math.min(1,dt*7));TG.ar=lerp(TG.ar,TG.arT+(bicara>.06&&TG.a>.5?-.16-.1*Math.sin(T*3.1):0)-.02*Math.sin(T*1.3),Math.min(1,dt*6))}
const kepalaDi=()=>{if(BK.a>.5)return[BK.x+20,BK.y-90];if(TG.a<.5||DK.a>.5)return null;const c=Math.cos(TG.tl),s=Math.sin(TG.tl),X=(-2+TG.pg)*TG.s,Y=-(1340-378*TG.cr+TG.nk)*TG.s;return[TG.x+c*X+s*Y,TG.y-s*X+c*Y]};

/* gerakan tubuh saat santai */
let ges=null,gNext=2;const GES={
 putar:{d:5,f(k,t){S.turn+=Math.sin(t*1.25)*1.25*k;S.lean+=Math.sin(t*1.25)*.05*k}},
 condong:{d:4.5,f(k){S.lean+=.2*k;S.head-=.1*k;S.arm-=.35*k;S.kk1+=.2*k;S.cz=.09*k}},
 regang:{d:4,f(k,t){S.lean-=.13*k;S.head-=.12*k;S.arm-=.75*k;S.kk2-=.25*k;S.y-=6*k}},
 kaget:{d:3,f(k,t){const q=Math.exp(-t*2.2);S.lean-=.22*q*k;S.turn+=1.2*k;S.head+=.1*k;S.y-=26*Math.max(0,Math.sin(cl(t/.35)*Math.PI));S.shake=4*q}},
 goyangkaki:{d:5,f(k,t){S.kk1+=Math.sin(t*5)*.16*k;S.kk2-=Math.sin(t*5)*.16*k;S.head+=Math.sin(t*2.5)*.05*k}},
 api:{d:5,f(k){S.lean+=.10*k;S.head+=.10*k;S.arm+=.16*k+Math.sin(T*5)*.03*k}},
 kiri:{d:4,f(k){S.turn-=.95*k;S.head-=.07*k;S.lean-=.025*k}},
 kanan:{d:4,f(k){S.turn+=.95*k;S.head+=.05*k}},
 langit:{d:4.5,f(k){S.head-=.17*k;S.lean-=.045*k;S.turn+=.4*k}},
 tangan:{d:4.5,f(k,t){S.arm-=(.42+Math.sin(t*3.4)*.12)*k;S.head+=.05*k}},
 angguk:{d:2.2,f(k,t){S.head+=Math.sin(t*6.5)*.085*k;S.lean+=.02*k}},
 heran:{d:3.2,f(k){S.head+=.2*k;S.turn+=.35*k}}
};

/* ---------- animasi gift ---------- */
const uangJatuhAwal=(t,d)=>{if(t<d-5&&Math.random()<.4)add({x:rnd(0,786),y:-30,vy:rnd(200,330),l:9,w:rnd(0,6),ic:'💵'})};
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
 uang:{i:4.6,o:3.1,f(e,t,p,d){once(e,'a',boom);const T2=4.4,up=t-(d-2.9);uangJatuhAwal(t,d);S.cam=[300,1000,1.12];
  S.lubang=Math.min(1.1,cl(t/.8)*1.1,cl((d-t)/.4));
  if(t<T2){const tarik=.12*ez((t-.5)/.35)+.13*ez((t-1.4)/.3)-.07*ez((t-1.85)/.5)+.2*ez((t-2.5)/.3)-.06*ez((t-2.95)/.4)+.68*Math.pow(cl((t-3.35)/.95),2.4),pn=ez(t/.5),ro=cl((t-.3)/.5);
   S.y=690*tarik;S.clip=1207;S.sedot=.25*pn+.95*ez((t-2.4)/1.8);S.shake=2+4*(tarik>.25);
   S.putar=(Math.sin(t*8.3)*.1+Math.sin(t*5.1)*.08)*ro+.55*Math.pow(cl((t-3.3)/1),1.6);S.x=Math.sin(t*6.7)*15*ro+(t>3.3?Math.sin(t*12)*12:0);
   S.kk1=Math.sin(t*15)*.95*ro;S.kk2=Math.sin(t*15+2.4)*.95*ro;S.lean=-.12*pn+Math.sin(t*7.1)*.13*ro;S.head=-.22*ro+Math.sin(t*9.7)*.2*ro;S.turn=Math.sin(t*6.2)*1.2*ro;S.arm=-.95*ro+Math.sin(t*13)*.5*ro;
   if(t>.5&&t<3.6)S.front.push(()=>{for(const[x,h,q]of[[215,75,0],[425,85,2.2],[320,55,4]])lengan(x,1214,h*ez((t-.5-q*.12)/.5)*(1-ez((t-3.2)/.4)),q,t*1.6)});
   for(let i=0;i<5;i++){const a=rnd(0,TAU);add({x:325+Math.cos(a)*230,y:1205+Math.sin(a)*42,vx:-Math.cos(a)*260-Math.sin(a)*160,vy:-Math.sin(a)*60+Math.cos(a)*30,l:.7,s:pick([2,3,4]),c:pick(['120,74,42','255,140,60','90,58,34']),n:1})}once(e,'t'+(t>1.4)+(t>2.5)+(t>3.35),whoosh)}
  else if(up<0){S.y=760;S.clip=1207;S.a=0;const u=t-T2;S.head=0;if(u<.3)S.shake=9;
   S.front.push(()=>{glow(325,1205,190,[255,110,30],.22+.1*Math.sin(t*5));for(let i=0;i<26;i++){const a=t*3.2+i*.92,q=(t*.45+i/26)%1,R=(1-q)*215;glow(325+Math.cos(a+q*5)*R,1205+Math.sin(a+q*5)*R*.19,9,[255,150,70],q*.9)}const lt=.35+.65*Math.max(0,Math.sin(t*2.3));mata(325+Math.sin(t*.9)*40,1207,15,5,lt*ez((u-1)/.6)*(1-ez((up+.7)/.4)));
    lengan(250,1214,(70+30*Math.sin(t*1.9))*ez((u-.6)/.6)*(1-ez((up+.6)/.4)),1,t);lengan(410,1214,(95+30*Math.sin(t*1.5+2))*ez((u-1.6)/.6)*(1-ez((up+.6)/.4)),3,t)});
   if(Math.random()<.5)add({x:rnd(180,470),y:1205,vy:rnd(-190,-70),vx:rnd(-30,30),l:1.1,s:pick([1,2,3]),c:'255,140,60'})}
  else{once(e,'b',()=>{boom();asap(30,['255,150,70','120,74,42'])});const k=up<.75?1-Math.sin(cl(up/.75)*1.571)*1.32:lerp(-.32,0,1-Math.pow(1-cl((up-.75)/.45),1)*1);const hh=up<.75?k:-.32*(1-Math.pow(cl((up-.75)/.42),2));
   S.y=690*hh;S.clip=hh>0?1207:9999;S.sedot=Math.max(0,1-up*2);S.putar=-6.283*ez(up/1.1)+(up>1.1?6.283:0);if(up>1.1&&!e.nol){e.nol=1;PS[4]+=6.283}S.kk1=Math.sin(t*13)*.7*(1-ez((up-.9)/.4));S.kk2=-S.kk1;S.arm=-.9*(1-ez((up-1.1)/.5));S.head=-.15+(up>1.4?Math.sin(up*16)*.16*(1-ez((up-1.5)/.9)):0);
   if(up>1.13&&up<1.4){once(e,'j',boom);S.shake=9;for(let i=0;i<9;i++)add({x:318+rnd(-130,130),y:1200,vx:rnd(-240,240),vy:rnd(-190,-30),g:420,l:.8,s:pick([2,3,4]),c:'105,72,46',n:1})}}}},
 portal:{i:3.1,o:3.3,f(e,t,p,d){const L=d-2.1;if(t<L){if(t<1.3){once(e,'a',boom);S.api=API.teal;S.shake=3;S.cam=[330,850,1.12];S.arm-=.5;S.head-=.08;glow(575,1000,330,[60,240,225],.5*ez(t/1.2))}
   pindah(e,t,d+9,'portal',[430,640,1.0],[540,600,1.3],1.1,1.2);if(t>L-.9){once(e,'m',whoosh);const z=ez((t-L+.9)/.9);S.cam=[582,590,lerp(1.3,7,z*z)];S.kilat=z*z*.9;S.snap=1}}
  else{once(e,'k',()=>{boom();P=[]});const u=t-L;S.kilat=.9*(1-ez(u/.7));S.cam=[270,880,1.17];S.snap=u<.1?1:0;S.diss=1-ez(u/1.2);S.api=u<.9?API.teal:API.api;if(u<1)asap(5,['110,255,240','255,120,110','255,220,160']);S.arm-=.25;const k=ez((u-.7)/.5)*(1-ez((u-1.7)/.4));S.front.push(()=>{glow(478,870+Math.sin(t*3)*5,130,[255,205,90],.75*k);tulis('📜',478,868+Math.sin(t*3)*5,62,k)})}}},
 semesta:{i:5.7,o:3.3,f(e,t,p,d){once(e,'a',()=>{boom();noise(2400,120,1.6,.35)});if(t<3.9){S.retak=ez(t/1.6);S.api=API.merah;S.shake=t<2?5:2;S.cam=[393,560,1.0];S.head-=.24;S.turn+=.4;S.lean-=.05;S.wa=[1.2,.86,.84];S.kilat=.35*(1-cl(t/.3));if(Math.random()<.9)add({x:420+rnd(-60,60),y:rnd(0,480),vx:rnd(-330,330),vy:rnd(160,460),l:1.6,s:pick([1,2,3]),c:pick(['255,210,120','255,110,60','255,250,220'])})}if(t>2.6){const w=S.wa,r=S.retak,sh=S.shake,f=e.p||(e.p={a:1});FX.portal.f(f,t-2.6,0,d-2.6);if(t<3.9){S.retak=r;S.wa=w;S.shake=sh;S.api=API.merah}}}}
};

/* ---------- ragam gaya tiap gift ---------- */
const HIJAU=[.3,1,.35],BULAN=new Image;BULAN.src=(window.IMG||{})['s0.jpg']||'img/s0.jpg';
const masuk=(t,d,a=1,b=1)=>ez(t/a)*(1-ez((t-d+b)/b));
const hujan=(n=9)=>{for(let i=0;i<n*1.6;i++)add({x:rnd(-40,900),y:rnd(-60,1000),vx:-90,vy:1500,l:.45,r:pick([9,14,20]),c:'170,215,235'})};
const petir=(e,t,tiap=3.4)=>{const u=t%tiap;if(u<.05)noise(180,60,1.6,.35,'lowpass');S.kilat=Math.max(S.kilat,.5*(u<.07?1:u<.14?.1:u<.22?.7:0))};
const debu=()=>{if(Math.random()<.25)add({x:rnd(0,786),y:rnd(300,1300),vx:rnd(-14,14),vy:rnd(-16,4),l:4,s:1,c:'255,225,170',w:rnd(0,6)})};
const kertas=()=>{if(Math.random()<.09)add({x:-40,y:rnd(520,1250),vx:rnd(120,260),vy:rnd(-60,20),l:7,w:rnd(0,6),ic:pick(['📄','📰','📜']),z:pick([44,58,72])})};
const mata=(x,y,j,r,a=1)=>{for(const k of[-1,1]){glow(x+k*j,y,r*3.4,[255,30,20],.85*a);glow(x+k*j,y,r,[255,235,190],a)}};
// adegan gambar penuh: nama, kamera awal, kamera akhir, hiasan
const adeg=(n,c0,c1,ex,o)=>({i:1.5,o:1.4,...o,f(e,t,p,d){pindah(e,t,d,n,c0,c1);if(S.A==n||S.mix>.5)ex&&ex(e,t,d);else debu()}});
// horor: adegan mendekat, gelap, lalu wajah
const kaget=(n,c0,c1,cj,mt,pra)=>({i:1.6,o:2.3,f(e,t,p,d){const L=d-1.05,u=cl((t-1.6)/(L-2.4));pindah(e,t,d+9,n,c0,c1);if(t>2)S.padam=Math.max(0,Math.sin(t*2.3)*Math.sin(t*7.7)-.72)*3;pra&&pra(e,t,u,L);
 if(t>L-.75){once(e,'g',()=>noise(400,90,.5,.4,'lowpass'));S.gelap=.985}
 if(t>L){once(e,'b',()=>{boom();noise(900,200,.9,.3)});S.gelap=0;S.padam=0;S.cam=cj;S.snap=1;S.shake=9;S.kilat=.12*(1-cl((t-L)/.25));S.front.push(()=>mata(...mt));e.loncat&&e.loncat(t-L)}
 if(t>L+.55){S.A='s0';S.B=null;S.cam=[393,700,1.03];S.shake=0;S.hantu=0;S.kilat=0;S.front=[];S.gelap=1-ez((t-L-.55)/.5)}}});
// arsip: adegan pembuka di api unggun, cerita di adegan lain, lalu pulang
const pulang=(e,t,d)=>{const u=t-(d-1.9);if(u>0){S.api=API.api;S.cam=[270,880,1.17];S.arm-=.25;const k=ez((u-.5)/.5)*(1-ez((u-1.5)/.4));S.front.push(()=>{glow(478,870+Math.sin(t*3)*5,130,[255,205,90],.75*k);tulis('📜',478,868+Math.sin(t*3)*5,62,k)})}};
const arsip=(n,c0,c1,buka,ex)=>({i:3.1,o:3.3,f(e,t,p,d){const L=d-1.9;if(t<1.5){once(e,'a',boom);buka(e,t)}
 if(t<L){pindah(e,t,d+9,n,c0,c1,1.1,1.2);if(S.A==n)ex&&ex(e,t,d);if(t>L-.8){once(e,'m',whoosh);const z=ez((t-L+.8)/.8);S.kilat=z*z*.95;S.cam=[c1[0],c1[1],c1[2]*(1+z*1.6)]}}
 else{once(e,'k',()=>{boom();P=[]});const u=t-L;S.kilat=.95*(1-ez(u/.7));S.snap=u<.1?1:0;S.diss=1-ez(u/1.1);if(u<1)asap(5,['255,220,160','255,150,70','110,255,240']);pulang(e,t,d)}}});
const kupu=(x,y,s,t,c)=>ruang(()=>{const w=Math.abs(Math.sin(t*9))*.85+.15;g.translate(x,y);g.rotate(Math.sin(t*1.7)*.4);g.fillStyle=c;for(const k of[-1,1]){g.beginPath();g.ellipse(k*s*.62*w,-s*.3,s*.62*w,s*.55,k*.5,0,TAU);g.fill();g.beginPath();g.ellipse(k*s*.45*w,s*.42,s*.42*w,s*.4,-k*.4,0,TAU);g.fill()}g.fillStyle='#120818';g.fillRect(-s*.07,-s*.6,s*.14,s*1.2)});
const lengan=(x,y,h,ph,t)=>{if(h<8)return;ruang(()=>{const sx=Math.sin(t*2.1+ph)*26,tx=x+sx,ty=y-h,ay=Math.cos(t*2.7+ph)*.3;g.lineCap='round';for(const[o,c]of[[3,'#b4551c'],[0,'#080a0d']]){g.strokeStyle=c;g.lineWidth=20;g.beginPath();g.moveTo(x+o,y);g.quadraticCurveTo(x-sx*.7+o,y-h*.55,tx+o,ty);g.stroke();g.lineWidth=7;for(let i=0;i<5;i++){const a=-1.57+(i-2)*.42+ay,r=i==0||i==4?26:36,k=.55+.45*Math.sin(t*4+ph+i*.5);g.beginPath();g.moveTo(tx+o,ty);g.quadraticCurveTo(tx+Math.cos(a)*r*.7+o,ty+Math.sin(a)*r*.7,tx+Math.cos(a+.5*k)*r+o,ty+Math.sin(a+.5*k)*r);g.stroke()}}})};
let titikB=null;const titik=()=>{if(titikB)return titikB;const c=document.createElement('canvas');c.width=66;c.height=98;const x=c.getContext('2d');titikB=[];try{x.drawImage(BAY,0,0);const D=x.getImageData(0,0,66,98).data;for(let j=0;j<98;j+=2)for(let i=0;i<66;i+=2)if(D[(j*66+i)*4+3]>120)titikB.push([i-33,j-98])}catch(e){}return titikB};
const putih=(x,y,s,al,t)=>{if(al<=0)return;glow(x,y-130*s,190*s,[170,215,225],.34*al);ruang(()=>{g.globalAlpha=al*.94;g.translate(x,y+Math.sin(t*1.6)*7);g.scale(s,s);const w=k=>Math.sin(t*1.8+k)*7;for(const[o,c]of[[3,'#10181c'],[0,'#dfe9e6']]){g.fillStyle=c;g.beginPath();g.moveTo(-17-o,-205);g.quadraticCurveTo(-32-o,-150,-30-o,-95);g.quadraticCurveTo(-40-o,-40,-52+w(0)-o,8+o);g.lineTo(-30+w(1),-6);g.lineTo(-12+w(2),16+o);g.lineTo(8+w(3),-4);g.lineTo(28+w(4),14+o);g.lineTo(50+w(5)+o,-2);g.quadraticCurveTo(38+o,-50,30+o,-95);g.quadraticCurveTo(32+o,-150,17+o,-205);g.fill()}g.strokeStyle='#a9bab8';g.lineWidth=2;for(const q of[-16,2,18]){g.beginPath();g.moveTo(q*.6,-120);g.quadraticCurveTo(q*1.3,-60,q*1.9+w(q),-4);g.stroke()}g.fillStyle='#cfdcd8';for(const k of[-1,1]){g.beginPath();g.moveTo(k*16,-190);g.quadraticCurveTo(k*46,-150,k*34,-92);g.lineTo(k*24,-96);g.quadraticCurveTo(k*28,-140,k*10,-170);g.fill()}g.fillStyle='#e8efe9';g.beginPath();g.ellipse(0,-226,15,20,0,0,TAU);g.fill();g.fillStyle='#07090b';g.beginPath();g.moveTo(0,-254);g.quadraticCurveTo(-32,-250,-27,-205);g.quadraticCurveTo(-30+w(1)*.5,-150,-24,-118);g.lineTo(-9,-135);g.quadraticCurveTo(-13,-200,-3,-238);g.quadraticCurveTo(6,-215,5,-150);g.lineTo(23,-116);g.quadraticCurveTo(31+w(2)*.5,-160,27,-207);g.quadraticCurveTo(31,-250,0,-254);g.fill();g.fillStyle='#07090b';g.fillRect(-8,-229,5,4);g.fillRect(5,-229,4,4);g.globalAlpha=1})};
const pelari=(x,y,s,t,al=1)=>ruang(()=>{g.globalAlpha=al;g.translate(x,y-Math.abs(Math.sin(t*13))*9);g.scale(s,s);const f=Math.sin(t*13);g.lineCap=g.lineJoin='round';for(const[o,c]of[[3,'#b9551c'],[0,'#07090c']]){g.strokeStyle=g.fillStyle=c;g.lineWidth=21;for(const k of[1,-1]){const q=f*k;g.beginPath();g.moveTo(-3+o,-78);g.lineTo(17*q+8+o,-42);g.lineTo(17*q-14+(q>0?20:-14)+o,q>0?-6:-20);g.stroke()}g.lineWidth=16;for(const k of[1,-1]){const q=-f*k;g.beginPath();g.moveTo(6+o,-122);g.lineTo(22*q+6+o,-100);g.lineTo(22*q+24+o,-112-q*8);g.stroke()}g.lineWidth=36;g.beginPath();g.moveTo(-3+o,-80);g.lineTo(9+o,-120);g.stroke();g.beginPath();g.ellipse(20+o,-156,17,19,.2,0,TAU);g.fill()}g.fillStyle='#ffd98a';g.beginPath();g.ellipse(27,-158,2.6,3.4,0,0,TAU);g.fill();g.beginPath();g.ellipse(17,-159,2.6,3.4,0,0,TAU);g.fill();g.globalAlpha=1});
const uangJatuh=(p=.4)=>{if(Math.random()<p)add({x:rnd(0,786),y:-30,vy:rnd(200,330),l:9,w:rnd(0,6),ic:'💵'})};
const langitMata=(t,k)=>{const x=527+.35*K.par[0],y=166+.35*K.par[1],r=66*(1+k*.9),lx=Math.sin(t*1.7)*r*.3,ly=Math.abs(Math.sin(t*.9))*r*.22,kd=t%1.9<.13?.12:1;glow(x,y,r*3.4,[255,40,25],.5*k);ruang(()=>{g.globalAlpha=k;{const Z=g.createRadialGradient(x+lx,y+ly,r*.3,x,y,r*1.25);Z.addColorStop(0,'#f0c4a0');Z.addColorStop(.55,'#c9785c');Z.addColorStop(1,'#4e120d');g.fillStyle=Z}g.beginPath();g.ellipse(x,y,r*1.25,r*.8*kd*k,0,0,TAU);g.fill();g.save();g.clip();g.strokeStyle='#b3261c';g.lineWidth=2;for(let i=0;i<14;i++){const a=i*.449;g.beginPath();g.moveTo(x+Math.cos(a)*r*1.25,y+Math.sin(a)*r*.8);g.lineTo(x+Math.cos(a+.12)*r*.72,y+Math.sin(a+.1)*r*.5);g.stroke()}g.fillStyle='#c22a16';g.beginPath();g.arc(x+lx,y+ly,r*.5,0,TAU);g.fill();g.fillStyle='#ff8a2c';g.beginPath();g.arc(x+lx,y+ly,r*.36,0,TAU);g.fill();g.fillStyle='#070203';g.beginPath();g.ellipse(x+lx,y+ly,r*.1,r*.42,0,0,TAU);g.fill();g.restore();g.strokeStyle='#1a0505';g.lineWidth=7;g.beginPath();g.ellipse(x,y,r*1.25,r*.8*kd*k,0,0,TAU);g.stroke();g.globalAlpha=1})};
const TELE=(e,t)=>{S.api=API.teal;S.shake=3;S.cam=[330,850,1.12];S.arm-=.5;S.head-=.08};
const LEBUR=(e,t)=>{S.api=API.teal;S.cam=[310,850,1.25];S.diss=ez(t/1.2);S.putar=-.25*ez(t/1.2);S.y=-70*ez(t/1.2);S.arm-=.7;S.head-=.2;S.kk1=Math.sin(t*9)*.4;asap(6,['110,255,240','60,190,200','255,220,160'])};
const DALAM=(e,t)=>{const z=ez(t/1.4);S.cam=[314,715,lerp(1.1,3.4,z)];S.head-=.05;S.shake=2};
const KABUT=(e,t)=>{S.api=HIJAU;S.shake=4;S.cam=[393,900,1.08];S.wa=[.75,1.15,.85];S.head+=.15;for(let i=0;i<5;i++)add({x:rnd(0,786),y:rnd(1150,1390),vy:rnd(-160,-40),l:1.2,s:pick([2,3,4]),c:'90,255,150'})};
const GAYA={
 api:{
  warna:{...FX.api,f(e,t,p,d){FX.api.f(e,t,p,d);S.api=e.w||(e.w=pick([API.teal,API.ungu,HIJAU,API.merah]))}},
  kembang:{i:.6,o:1.2,f(e,t){S.cam=[393,900,1.02];S.head-=.14;S.api=[1,.7,.3];if(t-(e.n1||0)>.24){e.n1=t;noise(700,120,.4,.18);const x=rnd(90,700),y=rnd(480,800),c=pick(['255,120,80','110,255,235','255,215,110','210,120,255']);for(let i=0;i<58;i++){const a=i/29*TAU,v=i<29?rnd(210,250):rnd(90,140);add({x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,g:120,l:rnd(.7,1.2),s:pick([2,3,4]),c})}e.kl=[x,y,t,c]}if(e.kl){const[x,y,t0,c]=e.kl,q=1-(t-t0)/.3;if(q>0)glow(x,y,260,c.split(',').map(Number),.6*q)}}},
  kunang:{i:.6,o:1.2,f(e,t,p,d){const k=masuk(t,d,.8,.9);S.cam=[330,900,1.1];S.turn+=Math.sin(t*1.3)*.6;S.head-=.06;S.wa=[.8,1,.9];S.front.push(()=>{for(let i=0;i<30;i++){const x=393+Math.sin(t*.7+i*2.4)*(150+i*8),y=860+Math.cos(t*.9+i*1.7)*(90+i*8),b=.4+.6*Math.max(0,Math.sin(t*3+i*1.9));glow(x,y,26,[190,255,90],.65*b*k);glow(x,y,6,[245,255,200],b*k)}})}},
  naga:{i:.8,o:1.1,f(e,t,p,d){const k=masuk(t,d,.6,.8);S.cam=[330,900,1.08];S.turn+=Math.sin(t*2.4)*.9;S.shake=1.2*k;const at=u=>[350+Math.cos(u)*285+Math.sin(u*2.3)*26,850+Math.sin(u*1.5)*230+Math.sin(u*5)*20];
   S.front.push(()=>{ruang(()=>{g.lineCap='round';for(const[w,c,o]of[[62,'#3a0d05',0],[52,'#d93a0c',0],[36,'#ff8a1f',-3],[18,'#ffe08a',-6]])for(let i=56;i>=1;i--){const u=t*2.1-i*.045,[x,y]=at(u),[x2,y2]=at(u+.05);g.globalAlpha=k;g.strokeStyle=c;g.lineWidth=w*(1-i/60)+1;g.beginPath();g.moveTo(x,y+o);g.lineTo(x2,y2+o);g.stroke()}
     for(let i=4;i<50;i+=4){const u=t*2.1-i*.045,[x,y]=at(u),q=1-i/60,f=.7+.5*Math.sin(t*14+i);g.fillStyle='#ff6a18';g.beginPath();g.moveTo(x-15*q,y-18*q);g.lineTo(x+Math.sin(t*9+i)*9,y-(34+26*f)*q);g.lineTo(x+15*q,y-18*q);g.fill()}
     const u=t*2.1,[x,y]=at(u),[x2,y2]=at(u+.06);g.save();g.translate(x2,y2);g.rotate(Math.atan2(y2-y,x2-x));if(x2<x)g.scale(1,-1);const mu=.2+.14*Math.sin(t*6);for(const[o,c]of[[4,'#3a0d05'],[0,'#f0560f']]){g.fillStyle=c;g.beginPath();g.moveTo(-34-o,-26-o);g.quadraticCurveTo(18,-42-o,72+o,-10);g.lineTo(30,0);g.lineTo(66+o,16+60*mu);g.quadraticCurveTo(10,40+o,-34-o,26+o);g.fill();g.beginPath();g.moveTo(-14,-28);g.lineTo(-62-o,-66-o);g.lineTo(-36,-18);g.fill();g.beginPath();g.moveTo(-26,20);g.lineTo(-66-o,46+o);g.lineTo(-36,8);g.fill()}g.fillStyle='#fff6c8';g.beginPath();g.ellipse(18,-15,10,6,.25,0,TAU);g.fill();g.fillStyle='#200500';g.fillRect(17,-20,4,11);g.restore();g.globalAlpha=1});const[x,y]=at(t*2.1+.1);glow(x,y,170,[255,120,30],.4*k)});
   for(let i=0;i<3;i++){const[x,y]=at(t*2.1-rnd(0,2.3));add({x:x+rnd(-20,20),y:y-15,vy:rnd(-120,-40),vx:rnd(-30,30),l:.7,s:pick([2,3,4]),c:pick(['255,130,40','255,210,100'])})}}},
  tiang:{i:.8,o:1.1,f(e,t,p,d){once(e,'a',whoosh);const k=masuk(t,d,.7,.8);S.cam=[393,1000,1.02];S.shake=3*k;S.lean-=.1*k;S.arm-=.7*k;S.turn+=.8;S.head-=.12*k;S.kk1=.25*Math.sin(t*9)*k;S.kilat=.05*k;S.wa=[1.12,.98,.88];
   S.front.push(()=>{ruang(()=>{g.globalAlpha=k;for(const[w,c,q]of[[120,'#4a1206',0],[100,'#d43a0a',1.1],[70,'#ff8f1e',2.3],[36,'#ffeaa0',3.7]]){g.fillStyle=c;g.beginPath();const T0=1165,Hh=1230*k,N=34;for(let s=0;s<2;s++)for(let n=0;n<=N;n++){const v=(s?N-n:n)/N,y=T0-v*Hh,b=w*(.55+.45*Math.sin(v*3.1))*(1-v*.55)*Math.min(1,.3+v*7),x=575+Math.sin(v*9-t*7)*(12+v*46)+Math.sin(v*23-t*15+q)*9,z=b*.5*(1+.3*Math.sin(v*31-t*21+q+s*2));g.lineTo(x+(s?z:-z),y)}g.fill()}g.globalAlpha=1});for(const y of[1050,800,550,300])glow(575,y,300,[255,110,30],.22*k)});
   for(let i=0;i<7;i++){const u=Math.random(),A=t*8+u*13;add({x:575+Math.cos(A)*(70+u*80),y:1150-u*900*k,vx:-Math.sin(A)*230,vy:-330,l:.5,s:pick([2,3,4]),c:pick(['255,150,50','255,220,120'])})}}}
 },
 hati:{
  tanda:FX.hati,
  balon:{i:.8,o:1.4,f(e,t,p,d){S.cam=[393,900,1.03];S.head-=.12;S.arm-=.35;if(t<d-1.6&&Math.random()<.28)add({x:575+rnd(-60,60),y:1060,vx:rnd(-70,40),vy:rnd(-210,-120),l:4.5,hh:rnd(12,30),w:rnd(0,6),c:pick(['#ff3f5e','#ff6d83','#d61f45','#ffb0bd'])})}},
  bara:{i:.9,o:1.1,f(e,t,p,d){const k=masuk(t,d,1.1,.8);S.cam=[300,880,1.12];S.turn+=.8*k;S.arm-=.3*k;S.front.push(()=>{glow(500,740,170,[255,60,60],.35*k);for(let i=0;i<74;i++){const a=i/74*TAU+t*.25,s=(5.6+Math.sin(t*5)*.35)*k,X=16*Math.sin(a)**3,Y=-(13*Math.cos(a)-5*Math.cos(2*a)-2*Math.cos(3*a)-Math.cos(4*a)),f=1-k,x=lerp(575,500+X*s,k)+Math.sin(i*9.1+t*3)*4+f*Math.sin(i*7)*60,y=lerp(1080,740+Y*s,k)+Math.cos(i*5.3+t*2)*4;glow(x,y,13,[255,90,50],.8);glow(x,y,4,[255,240,190],1)}})}},
  bayang:{i:.9,o:1.2,f(e,t,p,d){const k=masuk(t,d,1,.9);S.cam=[420,850,1.12];S.turn+=.7*k;for(const[x,s,q]of[[455,1,0],[700,-.92,1.3],[765,-.7,2.2]]){const b=Math.abs(Math.sin(t*3+q))*8;orang(x,848-b,s,k*.96);S.front.push(()=>{const y=730-b+Math.sin(t*2+q)*6;glow(x,y,50,[255,60,80],.45*k);hati(x,y,(15+Math.sin(t*7+q)*2)*k,'#ff3f5e')})}}},
  denyut:{i:.9,o:1.1,f(e,t,p,d){const k=masuk(t,d,.6,.8),u=t%1,b=(Math.exp(-u*9)+.6*Math.exp(-Math.pow((u-.28)*9,2)))*k;S.api=[1,.2,.28];S.cam=[300,800,1.24+.035*b];S.head-=.04;bicara=Math.max(bicara,b*.8);once(e,'q'+(t|0),()=>noise(120,50,.2,.4,'lowpass'));S.front.push(()=>{for(let i=0;i<3;i++){const w=(t*.5+i/3)%1;ruang(()=>{g.globalAlpha=(1-w)*.7*k;g.strokeStyle='#ff4a62';g.lineWidth=5;const r=20+w*230,x=314,y=715;g.beginPath();g.moveTo(x,y+r*.9);g.bezierCurveTo(x-r*1.7,y-r*.2,x-r*.8,y-r*1.25,x,y-r*.35);g.bezierCurveTo(x+r*.8,y-r*1.25,x+r*1.7,y-r*.2,x,y+r*.9);g.stroke();g.globalAlpha=1})}glow(314,715,150,[255,50,70],.5*b)})}}
 },
 es:{
  beku:FX.es,
  salju:{i:1.3,o:1.3,f(e,t,p,d){const k=masuk(t,d,1.5,1.2);S.cam=[330,900,1.1];S.wa=[lerp(1,.86,k),1,lerp(1,1.14,k)];S.lean+=.06*k;S.arm+=.12*k;S.head-=.07;for(let i=0;i<5;i++)if(k>.2)add({x:rnd(-60,820),y:rnd(-30,300),vx:rnd(-30,40),vy:rnd(110,230),l:rnd(3,6),s:pick([1,2,2,3,4]),c:'240,250,255',w:rnd(0,6)});if(k>.3&&Math.random()<.06)add({x:rnd(40,740),y:380,vy:rnd(90,150),l:6,w:rnd(0,6),ic:'❄️',z:pick([34,48])});ruang(()=>{const G=g.createLinearGradient(0,1130,0,1397);G.addColorStop(0,'rgba(225,240,250,0)');G.addColorStop(1,`rgba(225,240,250,${.5*k})`);g.fillStyle=G;g.fillRect(-60,1130,920,320)})}},
  hujan:{i:1.2,o:1.3,f(e,t,p,d){const k=masuk(t,d,1,1);S.cam=[393,850,1.05];S.wa=[lerp(1,.72,k),lerp(1,.86,k),lerp(1,1.04,k)];S.lean+=.09*k;S.head+=.16*k;S.api=[lerp(1,.75,k),lerp(.52,.36,k),.12];if(k>.3){hujan(16);petir(e,t);for(let i=0;i<4;i++)add({x:rnd(0,786),y:rnd(1130,1390),vy:-90,vx:rnd(-40,40),g:500,l:.25,s:1,c:'200,230,245'})}}},
  aurora:{i:1.3,o:1.3,f(e,t,p,d){const k=masuk(t,d,1.6,1.2);S.cam=[393,900,1.0];S.head-=.17*k;S.turn+=.4*k;S.wa=[.85,1.05,1.08];g.globalCompositeOperation='lighter';for(let x=0;x<W;x+=2){const u=x/W,y=(.2+.05*Math.sin(u*7+t*.6)+.03*Math.sin(u*17-t*.9))*H,h=(.27+.07*Math.sin(u*11+t*1.1)+.05*Math.sin(u*31+t*2))*H,a=(.5+.25*Math.sin(u*23+t*1.6))*k,G=g.createLinearGradient(0,y,0,y+h);const q=.5+.5*Math.sin(u*5+t*.35),c=`${80+80*q|0},${255-120*q|0},${190+65*q|0}`;G.addColorStop(0,`rgba(${c},0)`);G.addColorStop(.65,`rgba(${c},${a})`);G.addColorStop(1,'rgba(80,255,200,0)');g.fillStyle=G;g.fillRect(x,y,2,h)}g.globalCompositeOperation='source-over';if(Math.random()<.3)add({x:rnd(0,786),y:rnd(100,600),vy:20,l:2,s:pick([1,2]),c:'190,255,235'})}},
  kristal:{i:1.3,o:1.3,f(e,t,p,d){once(e,'a',()=>noise(5200,2400,.8,.2));const k=masuk(t,d,1.3,.8);S.api=API.es;S.cam=[420,1050,1.25];S.turn+=.8*k;S.head+=.14*k;S.arm-=.2*k;S.front.push(()=>{ruang(()=>{for(const[x,h,w,r]of[[468,150,26,-.32],[505,220,32,-.14],[655,235,34,.13],[694,160,28,.3],[545,120,24,-.05],[616,130,24,.06],[430,90,20,-.45],[728,95,20,.42]]){const y=1215-Math.abs(x-580)*.08;g.save();g.translate(x,y);g.rotate(r);const q=h*ez(k*1.2-Math.abs(x-580)*.0012);g.fillStyle='rgba(120,205,245,.72)';g.beginPath();g.moveTo(-w,0);g.lineTo(-w*.55,-q*.75);g.lineTo(0,-q);g.lineTo(0,0);g.fill();g.fillStyle='rgba(215,245,255,.85)';g.beginPath();g.moveTo(w,0);g.lineTo(w*.5,-q*.7);g.lineTo(0,-q);g.lineTo(0,0);g.fill();g.strokeStyle='#0c2c44';g.lineWidth=3;g.beginPath();g.moveTo(-w,0);g.lineTo(-w*.55,-q*.75);g.lineTo(0,-q);g.lineTo(w*.5,-q*.7);g.lineTo(w,0);g.stroke();g.restore()}});glow(580,1100,230,[120,210,255],.3*k)})}}
 },
 parfum:{
  ungu:FX.parfum,
  melati:{i:1.4,o:1.3,f(e,t,p,d){const k=masuk(t,d,2,1);S.cam=[400,850,1.12];S.turn+=(t>3?1:-.4)*k;S.head-=.06;S.wa=[.94,1.02,1.04];if(Math.random()<.5)add({x:rnd(-40,560),y:rnd(350,800),vx:rnd(20,80),vy:rnd(40,110),l:5,s:pick([2,3,3,4]),c:pick(['255,255,245','245,250,235','255,240,220']),w:rnd(0,6),n:1});putih(640,925,1.3,ez((t-1.6)/1.4)*(1-ez((t-d+1.5)/1.2))*(.88+.12*Math.sin(t*9)),t)}},
  hijau:{i:1.4,o:1.3,f(e,t,p,d){const k=masuk(t,d,1.2,1);S.api=HIJAU;S.wa=[lerp(1,.75,k),lerp(1,1.12,k),lerp(1,.82,k)];S.cam=[393,880,1.05];S.turn+=Math.sin(t*2)*1.1*k;for(let i=0;i<4;i++)add({x:rnd(0,786),y:rnd(820,1000),vx:rnd(30,90),vy:rnd(-25,5),l:2.2,s:pick([3,4,5]),c:'70,180,90'});S.front.push(()=>{for(let i=0;i<8;i++){const u=t*1.1-i*.33-.6,a=u>0?masuk(u,2.4,.25,.5):0;if(a>0){const x=[70,170,450,520,610,690,745,400][i],y=[800,760,790,740,810,770,815,745][i];for(const q of[-9,9]){glow(x+q,y,24,[150,255,110],.7*a);glow(x+q,y,5,[245,255,210],a)}}}})}},
  kupu:{i:1.3,o:1.3,f(e,t,p,d){const k=masuk(t,d,1.2,1);S.api=API.ungu;S.cam=[300,880,1.15];S.head-=.08;S.arm-=.4*k;S.front.push(()=>{for(let i=0;i<13;i++){const u=t*(.5+i%4*.09)+i*1.9,R=(i%2?230:150)+i*6,x=330+Math.cos(u)*R*k+(1-k)*(i%2?-500:500),y=860+Math.sin(u*1.4)*170-(1-k)*200;glow(x,y,46,[180,90,255],.4*k);kupu(x,y,17+i%3*6,t+i*.37,['#c06bff','#ff8ad8','#7fe6ff'][i%3])}})}},
  sosok:{i:1.5,o:1.3,f(e,t,p,d){const k=masuk(t,d,1.8,1);S.api=API.ungu;S.cam=[430,880,1.1];S.turn+=.9*k;S.lean-=.05*k;const A=titik(),s=6.2;S.front.push(()=>{glow(575,880,260,[150,60,230],.3*k);for(let n=0;n<A.length;n+=1){const[i,j]=A[n],w=Math.sin(t*1.7+j*.06)*12,q=(1-k)*3,x=575+(i-4)*s*.8*(.4+.6*k)+w+Math.sin(n*7.3)*30*q,y=1100+j*s*.95*k+Math.sin(t*2+n)*4;const a=.85*k*(.7+.3*Math.sin(t*3+n));g.fillStyle=`rgba(${n%2?'190,110,255':'130,50,210'},${a})`;g.fillRect(px(x)*U|0,py(y)*U|0,4,4)}mata(582,1100-79*s*k,20,7,k*(t>1.8?1:0))})}}
 },
 corgi:{
  duduk:FX.corgi,
  kawanan:{i:2.4,o:1.6,f(e,t,p,d){const o=ez((t-d+1.5)/1.5);S.cam=[330,1000,1.12];S.head+=.12;S.turn+=Math.sin(t*1.1)*.6;[[430,1262,0],[250,1300,.5],[620,1330,.9]].forEach(([x,y,w])=>{const u=t-w;u<2?anjing(lerp(-90,x,ez(u/2)),y,u,0,1):anjing(x,y+(Math.sin(t*9+w*7)>.8?-3:0),t+w,1,1-o)})}},
  gonggong:{i:2,o:1.6,f(e,t,p,d){const o=ez((t-d+1.3)/1.3),g1=t>2&&Math.sin(t*7)>.55;S.cam=[430,980,1.14];S.turn+=t>2?1.1:0;S.lean+=t>2?.06:0;if(g1&&!e.gg)noise(520,240,.16,.35);e.gg=g1;if(t<1.7)anjing(lerp(-80,400,ez(t/1.7)),1262,t,0,1);else anjing(400+(g1?12:0),1262-(g1?9:0),t,1,1-o);const k=ez((t-1.6)/.6)*(1-ez((t-d+2)/.35));S.front.push(()=>mata(560,790,13,7,k))}},
  kejar:{i:2.2,o:1.3,f(e,t,p,d){S.cam=[393,1000,1.05];S.turn+=Math.sin(t*1.5)*1;const u=(t%3.4)/3.4,x=lerp(-180,1100,u),y=1290;S.front.push(()=>{for(let i=2;i>=1;i--)pelari(x-i*30,y,1.15,t-i*.05,.13);pelari(x,y,1.15,t);anjing(x-190,y,t,0,1)});if(Math.random()<.5)add({x:x-190,y,vx:rnd(-90,-20),vy:rnd(-60,-10),l:.6,s:pick([2,3]),c:'110,80,55',n:1})}},
  tulang:{i:2.4,o:1.6,f(e,t,p,d){const o=ez((t-d+1.5)/1.5),x=t<2.2?lerp(-80,430,ez(t/2.2)):430;S.cam=[300,1000,1.2];S.head+=.17;S.arm+=t>2.2?.16+Math.sin(t*4)*.05:0;S.lean+=t>2.2?.07:0;anjing(x,1262,t,t>2.2?1:0,1-o);S.front.push(()=>{const j=t>2.6?ez((t-2.6)/.3):0;tulis('🦴',t<2.2?x+92:lerp(x+44,x+62,j),t<2.2?1192:lerp(1186,1256,j),46,1-o)})}}
 },
 mawar:{
  ssst:FX.mawar,
  buku:adeg('buku',[405,-300,1.12],[420,-120,1.24],debu),
  dinding:adeg('dinding',[330,100,1.1],[260,260,1.26],debu),
  bisik:adeg('bisik',[360,-420,1.5],[350,-360,1.66],debu),
  koran:adeg('koran',[560,520,1.02],[430,640,1.28],kertas),
  berkas:adeg('berkas',[395,-900,1.18],[395,-700,1.25],debu),
  pantai:{...adeg('pantai',[440,760,1.0],[430,640,1.2],()=>{for(let i=0;i<3;i++)add({x:rnd(0,786),y:rnd(500,1000),vx:rnd(-160,-50),vy:rnd(-40,60),l:1.1,s:pick([1,2]),c:'200,230,235'})}),khusus:1}
 },
 donat:{
  toleh:FX.donat,
  lemari:adeg('lemari',[440,-700,1.17],[380,-420,1.24],debu),
  koran:adeg('koran',[330,760,1.34],[560,560,1.06],kertas),
  berkas:adeg('berkas',[400,700,1.5],[395,-760,1.22],debu),
  dinding:adeg('dinding',[180,420,1.42],[330,100,1.12],debu),
  gelap:adeg('gelap',[400,700,1.0],[420,640,1.42],(e,t)=>{S.padam=Math.max(0,Math.sin(t*3.1)*Math.sin(t*9.7)-.8)*3}),
  jauh:{...adeg('jauh',[393,577,1.0],[393,600,1.7]),khusus:1},
  hotel:{...adeg('hotel',[500,-300,1.14],[470,-160,1.26],(e,t)=>{hujan(10);petir(e,t)}),khusus:1},
  pantai:{...adeg('pantai',[440,620,1.3],[440,760,1.0],(e,t)=>{hujan(7);petir(e,t,4.6)}),khusus:1}
 },
 topi:{
  lorong:FX.topi,
  gelap:kaget('gelap',[400,700,1],[400,650,1.35],[430,700,1.5],[466,604,40,17],(e,t,u,L)=>{S.padam=Math.max(S.padam,u*.35,Math.sin(t*5)>.8?.7:0);const s=t>L?11:.9+u*2.3,y=t>L?1500:760+u*190;S.front.push(()=>orang(400,y,s,.97))}),
  pintu:kaget('pintu',[400,1000,1.3],[406,1080,1.85],[406,1100,3.3],[404,1082,30,9],(e,t,u,L)=>{for(let i=0;i<4;i++){const q=3+i*.42+(i==3?3.4:0);if(t>q&&t<q+.16){once(e,'n'+i,()=>{boom()});S.shake=9}}}),
  lemari:kaget('lemari',[470,-500,1.16],[210,-300,1.5],[77,0,3],[185,200,24,8],(e,t,u,L)=>{if(t>L-.75)S.front.push(()=>ruang(()=>{g.fillStyle='#030506';g.beginPath();g.ellipse(185,205,50,60,0,0,TAU);g.fill();g.beginPath();g.moveTo(60,300);g.quadraticCurveTo(90,235,160,240);g.lineTo(212,240);g.quadraticCurveTo(285,238,312,300);g.fill()}))}),
  buku:kaget('buku',[405,-300,1.1],[420,0,1.36],[905,33,3],[733,226,20,8],(e,t,u,L)=>{if(t>L-.75)S.front.push(()=>ruang(()=>{g.fillStyle='#04080a';g.beginPath();g.ellipse(733,234,38,50,0,0,TAU);g.fill();g.beginPath();g.moveTo(655,390);g.quadraticCurveTo(662,290,715,276);g.lineTo(752,276);g.quadraticCurveTo(800,290,808,390);g.fill()}))}),
  cermin:kaget('cermin',[400,450,1.03],[400,250,1.5],[400,400,3.4],[401,452,19,7],(e,t,u)=>{if(u>.55&&Math.sin(t*13)>.9)S.front.push(()=>mata(401,452,19,4,.6))}),
  pantai:kaget('pantai',[440,800,1.02],[440,640,1.55],[440,625,3.3],[441,618,17,7],()=>hujan(6)),
  jendela:kaget('jendela',[419,-200,1.2],[419,380,2.6],[419,425,6.2],[422,439,3.4,1.7],(e,t,u)=>{if(u>.35)S.front.push(()=>orang(419,474,.44,ez((u-.35)*4)))})
 },
 uang:{
  lubang:FX.uang,
  tangan:{i:2.6,o:2.4,f(e,t,p,d){once(e,'a',boom);const k=masuk(t,d,1.4,1.3);S.lubang=1.12*Math.min(1,k*1.2);S.cam=[325,1040,1.14];S.shake=t<1.4?4:0;S.lean-=.07*k;S.head+=.2*Math.sin(t*2.6)*k+.08;S.arm-=.55*k;S.turn+=Math.sin(t*2.2)*k;S.y=-26*k-Math.abs(Math.sin(t*4))*14*k;S.kk1=Math.sin(t*11)*.75*k;S.kk2=Math.sin(t*11+2.5)*.75*k;S.x=Math.sin(t*3.3)*9*k;uangJatuh(.45*k);S.front.push(()=>{for(const[x,h,q]of[[130,190,0],[205,120,1.7],[300,95,3.1],[395,130,4.4],[470,215,5.2],[250,235,2.4],[540,150,.8]])lengan(x,1216+Math.sin(q)*14,h*ez(k*1.5-q*.09)*(.8+.2*Math.sin(t*1.7+q)),q,t)});if(k>.8)glow(325,1200,200,[255,120,30],.15)}},
  raksasa:{i:2.8,o:2.5,f(e,t,p,d){once(e,'a',boom);const k=masuk(t,d,2.4,1.6);S.sc=1+.4*k;S.cam=[393,1300,1.0];S.kk1=Math.sin(t*2.6)*.4*k;S.turn+=Math.sin(t*.9)*1.1*k;S.lean+=Math.sin(t*1.3)*.07*k;S.shake=(t>.2&&t<2.4)||(t>d-1.8&&t<d-.3)?5:0;S.head+=.12*k;S.lean+=.03*k;S.arm-=.4*k;uangJatuh(.4);if(S.shake)for(let i=0;i<4;i++)add({x:rnd(0,786),y:1240,vy:rnd(-300,-80),vx:rnd(-60,60),g:520,l:1,s:pick([2,3,4]),c:'95,62,38',n:1})}},
  ombak:{i:2.4,o:1.8,f(e,t,p,d){once(e,'a',whoosh);uangJatuh(.3);pindah(e,t,d,'pantai',[440,820,1.0],[430,560,1.45],.7,1.2);if(S.A=='pantai'){hujan(9);petir(e,t,3.9);S.shake=1.5+Math.sin(t*.8);if(Math.random()<.35)add({x:820,y:rnd(560,1200),vx:rnd(-420,-240),vy:rnd(-60,60),l:4,w:rnd(0,6),ic:'💵',z:pick([36,46,60])})}}},
  emas:{i:2.4,o:2.6,f(e,t,p,d){const k=ez(t/1.6),L=d-2.1,x=t>L;once(e,'a',()=>noise(3800,1500,.9,.2));uangJatuh(.3);S.cam=[290,900,1.2];if(!x){S.tint=[1.25,.86,.3];S.ta=.86*k;S.wa=[1.03,1,.92];S.api=[1,.6,.2];S.lean=lerp(S.lean,.02,k);S.head=lerp(S.head,.05,k);S.arm=lerp(S.arm,-.12,k);S.turn=lerp(S.turn,0,k);if(k>.6){const u=(t*.45)%1.4;S.front.push(()=>{for(const[a,b,q]of[[230,850,0],[318,760,.3],[380,960,.55],[270,1040,.8],[420,1100,.2]]){const s=Math.max(0,Math.sin((u+q)*4.5));glow(a,b,46*s,[255,235,150],.9*s)}})}if(t>L-.6)S.shake=4}else{once(e,'b',()=>{boom();asap(60,['255,215,90','255,170,40','255,245,190'])});const u=t-L;S.kilat=.3*(1-cl(u/.3));S.diss=.5*(1-ez(u/1));S.head-=.1}}},
  pusar:{i:2.6,o:2.3,f(e,t,p,d){once(e,'a',whoosh);const k=masuk(t,d,1.8,1.3);S.cam=[330,980,1.05];S.y=-150*k+Math.sin(t*2.3)*14*k;S.x=Math.sin(t*1.9)*12*k;S.putar=Math.sin(t*1.6)*.3*k;S.kk1=Math.sin(t*6)*.6*k;S.kk2=Math.sin(t*6+2)*.6*k;S.lean+=Math.sin(t*2.1)*.09*k;S.arm-=.6*k;S.head-=.12*k;S.shake=1.5*k;const G=(dp)=>{for(let i=0;i<34;i++){const a=t*(3.1-i%3*.4)+i*1.13,u=(i*.0294+t*.12)%1;if((Math.sin(a)>0)!=dp)continue;const R=(80+u*230)*k,x=318+Math.cos(a)*R,y=1270-u*760+Math.sin(a)*R*.2;ruang(()=>{g.globalAlpha=k*Math.sin(u*3.14);g.translate(x,y);g.rotate(a);g.scale(1,Math.cos(t*5+i));g.font='44px sans-serif';g.textAlign='center';g.fillText('💵',0,0);g.globalAlpha=1})}};S.front.push(()=>{G(true);G(false)});for(let i=0;i<5;i++){const a=rnd(0,TAU),u=Math.random();add({x:318+Math.cos(a)*(60+u*200),y:1270-u*700,vx:-Math.sin(a)*300,vy:-120,l:.4,s:pick([1,2,3]),c:'150,170,165',n:1})}}}
 },
 portal:{
  portal:FX.portal,
  berkas:arsip('berkas',[395,-900,1.18],[400,-640,1.27],LEBUR,debu),
  buku:arsip('buku',[405,-300,1.1],[430,0,1.32],DALAM,debu),
  pintu:arsip('pintu',[400,820,1.05],[406,1060,1.7],KABUT,(e,t)=>{if(Math.random()<.5)add({x:rnd(200,620),y:1110,vy:rnd(-90,-30),vx:rnd(-40,40),l:1.8,s:pick([2,3]),c:'90,255,160'})}),
  koran:arsip('koran',[560,520,1.0],[380,700,1.4],LEBUR,kertas),
  langit:{i:3.1,o:3.3,f(e,t,p,d){once(e,'a',boom);const L=d-1.9,k=ez((t-.5)/2.2)*(1-ez((t-L+.6)/1.4)),b=masuk(t,d,.7,1);S.api=t<L?API.teal:API.api;S.y=-205*k+Math.sin(t*1.3)*16*k;S.x=Math.sin(t*.8)*14*k;S.putar=Math.sin(t*.7)*.16*k;S.kk1=Math.sin(t*1.9)*.45*k;S.kk2=Math.sin(t*1.9+1.6)*.45*k;S.arm-=.55*k;S.head-=.15*k;S.lean-=.05*k;S.cam=[340,1000,1.03];S.shake=t<2.5?3:.6;S.wa=[.84,1.04,1.06];const bl=()=>{const G=g.createLinearGradient((318-190)*U,0,(318+190)*U,0);G.addColorStop(0,'rgba(80,255,235,0)');G.addColorStop(.5,`rgba(120,255,240,${.34*b})`);G.addColorStop(1,'rgba(80,255,235,0)');g.globalCompositeOperation='lighter';g.fillStyle=G;g.fillRect(0,0,W,1230*U);g.globalCompositeOperation='source-over'};S.front.push(()=>{bl();glow(318,1215,230,[90,255,235],.45*b);for(let i=0;i<9;i++){const a=t*.7+i*.7,x=318+Math.cos(a)*(215+i%3*22),y=1010+Math.sin(a)*44-k*(60+i*26)+Math.sin(t*1.7+i)*9,s=(12+i%4*6)*k;ruang(()=>{g.translate(x,y);g.rotate(t*.5+i);g.fillStyle='#0b1216';g.beginPath();for(let q=0;q<6;q++)g.lineTo(Math.cos(q*1.05)*s*(q%2?1:.78),Math.sin(q*1.05)*s*.8);g.fill();g.strokeStyle='#5ef0df';g.lineWidth=2;g.stroke()})}});for(let i=0;i<3;i++)add({x:318+rnd(-150,150),y:1220,vy:rnd(-520,-260),l:1.6,s:pick([1,2,3]),c:'140,255,240'});pulang(e,t,d)}}
 }
};
// semesta: pembuka langit yang besar, lalu salah satu arsip
const KIAMAT={
 retak(e,t){S.retak=ez(t/1.6);S.api=API.merah;S.shake=t<2?5:2;S.wa=[1.2,.86,.84];S.kilat=.35*(1-cl(t/.3));if(Math.random()<.9)add({x:420+rnd(-60,60),y:rnd(0,480),vx:rnd(-330,330),vy:rnd(160,460),l:1.6,s:pick([1,2,3]),c:pick(['255,210,120','255,110,60','255,250,220'])})},
 mata(e,t){const k=ez(t/1.1);S.api=API.merah;S.wa=[1.15,.82,.82];S.shake=t<1.2?5:1.5;S.front.push(()=>langitMata(t,k))},
 meteor(e,t){S.api=[1,.4,.1];S.wa=[1.1,.92,.86];S.shake=2;if(t-(e.mt||-1)>.26){e.mt=t;const x=rnd(80,900),y=rnd(-80,60);e.ms=(e.ms||[]);e.ms.push({x,y,t0:t,s:rnd(.7,1.6)})}S.front.push(()=>{e.ms=(e.ms||[]).filter(m=>{const u=(t-m.t0)/.75,x=m.x-u*430,y=m.y+u*820;if(u>1){noise(300,60,.5,.3,'lowpass');S.shake=8;for(let i=0;i<22;i++)add({x,y,vx:rnd(-190,190),vy:rnd(-300,-40),g:420,l:1,s:pick([2,3,4]),c:pick(['255,170,70','255,90,30','90,60,40'])});guncang=8;return false}for(let i=0;i<9;i++)glow(x+i*17*m.s,y-i*32*m.s,(34-i*3)*m.s,[255,130-i*8,40],.6-i*.05);glow(x,y,20*m.s,[255,245,200],1);return true})})},
 gerhana(e,t){const k=ez(t/1.3);S.api=[.75,.8,1];S.wa=[lerp(1,.5,k),lerp(1,.55,k),lerp(1,.72,k)];S.shake=1.5;S.front.push(()=>{const x=527,y=166,r=64+k*34;for(let i=0;i<22;i++){const a=i*.2856+t*.12,q=r*(1.55+.5*Math.sin(t*2.2+i*2.7));glow(x+Math.cos(a)*r*1.02,y+Math.sin(a)*r*1.02,q*.42,[220,235,255],.6*k)}ruang(()=>{g.globalAlpha=k;g.fillStyle='#010203';g.beginPath();g.arc(x,y,r,0,TAU);g.fill();g.globalAlpha=1})})},
 bulan(e,t){const k=ez(t/3.2);S.api=API.merah;S.wa=[1.2,.86,.84];S.shake=1+k*6;S.front.push(()=>{const s=1+k*3.6,x=lerp(527,430,k),y=lerp(166,330,k);glow(x,y,100*s,[255,50,30],.45);ruang(()=>{g.save();g.beginPath();g.arc(x,y,53*s,0,TAU);g.clip();g.imageSmoothingEnabled=true;g.drawImage(BULAN,527-66,166-66,132,132,x-66*s,y-66*s,132*s,132*s);g.imageSmoothingEnabled=false;g.restore()})})}
};
GAYA.semesta={};for(const n in KIAMAT)GAYA.semesta[n]={i:5.9,o:3.3,tunda:3,f(e,t,p,d){once(e,'a',()=>{boom();noise(2400,120,1.6,.35)});
 if(t<3.9){S.cam=[393,560,1.0];S.head-=.24;S.turn+=.4;S.lean-=.05;S.arm-=.55+Math.sin(t*5)*.15;S.kk1=-.35;S.x=Math.sin(t*31)*2;KIAMAT[n](e,t)}
 if(t>2.8){const s={...S,front:S.front},f=e.p||(e.p={a:1,w:pick(Object.keys(GAYA.portal))}),aw=t<3.9;S.front=[];GAYA.portal[f.w].f(f,t-2.8,0,d-2.8);if(aw){const F2=S.front,D=S.diss,B=S.B,m=S.mix,cb=S.camB;Object.assign(S,s);S.front=[...s.front.map(q=>()=>{if(m<.5)q()}),...F2];S.diss=D;S.B=B;S.mix=m;S.camB=cb}}}};
/* ---------- antrean & teks ---------- */
let Q=[],cur=null,sela=0;const TIER={api:0,hati:0,es:1,parfum:1,corgi:1,mawar:1,donat:2,topi:3,uang:4,portal:5,semesta:6},MAX={api:4,hati:5,es:6,parfum:6,corgi:7,mawar:7,donat:15,topi:20,uang:20,portal:40,semesta:44},last={};
const nama=s=>{s=String(s||'').normalize('NFKC').replace(/[\p{C}\u202a-\u202e]/gu,'').trim();const k=s.toLowerCase().replace(/[^a-z]/g,'');if(!s||/https?:|www\.|\.com|\d{8,}/i.test(s)||C.NAMA_TERLARANG.some(b=>k.includes(b)))return'teman misterius';return[...s].slice(0,20).join('')};
const TAS={};const kocok=(key,arr)=>{let b=TAS[key];if(!b||!b.length){b=TAS[key]=arr.slice().sort(()=>Math.random()-.5);if(b.length>1&&b[b.length-1]===last[key])b.unshift(b.pop())}return last[key]=b.pop()};
// "@nama teks" = teks yang hanya cocok dengan satu gaya; tanpa @ = gaya digilir. Tidak ada yang berulang sebelum semua kebagian.
function cerita(k){const G=GAYA[k],pk=(window.LIVE||{}).paksa||{},f=pk[k];let sk=k=='semesta'?'portal':k,A=C.CERITA[sk]||[''];const tag=s=>(s.match(/^@(\w+) /)||[])[1];
 if(f&&k!='semesta'){const B=A.filter(s=>tag(s)==f);A=B.length?B:A.filter(s=>!tag(s))}
 const berGaya=A.every(tag)&&!f;let v,s;
 if(berGaya){v=kocok('g_'+k,Object.keys(G).filter(x=>A.some(s=>tag(s)==x)));s=kocok('s_'+k+v,A.filter(s=>tag(s)==v))}
 else{s=kocok('s_'+k+(f||''),A);v=f||(k!='semesta'&&tag(s))||kocok('g_'+k,Object.keys(G).filter(x=>!G[x].khusus))}
 return[v,s.replace(/^@\w+ /,''),s]}
function gift(k,who,n=1){if(!GAYA[k])return;if(TIER[k]<2){const s=Q.find(x=>x.k==k);if(s){if(!s.who.includes(who)&&s.who.length<3)s.who.push(who);s.n+=n;return}}Q.push({k,who:[who],n});Q.sort((a,b)=>TIER[b.k]-TIER[a.k])}
function mulai(e){cur=e;e.t=0;diam();e.nm=sebut(e.who[0]);const[gy,isi,raw]=cerita(e.k),f=e.fx=GAYA[e.k][gy],nm=e.who.join(', ');e.gy=gy;let pg=isi.split('|').map(s=>s.replaceAll('{nama}',e.who[0]));
 const need=pg.map(s=>Math.max(1.9,s.length/17+.7)),sum=need.reduce((a,b)=>a+b),room=MAX[e.k]-f.i-f.o,sc=Math.min(1,Math.max(room/sum,.72));
 const D=punya(raw);e.raw=D?raw:null;e.st=[];let a=f.i;if(D){const w=isi.split('|').map(s=>s.length+6),W0=w.reduce((x,y)=>x+y);w.forEach((n,i)=>{const z=a+(D[0]+(i==w.length-1?.5:0))*n/W0;e.st.push([a,z,pg[i],Math.max(16,pg[i].length/((z-a)*.8))]);a=z})}else need.forEach((n,i)=>{e.st.push([a,a+n*sc,pg[i]]);a+=n*sc});e.d=a+f.o;e.end=a;
 $('siapa').textContent=`${nm} mengirim ${e.g||NM[e.k]}${e.n>1?' ×'+e.n:''}`;$('fiksi').style.display=C.FIKSI.includes(e.k)?'':'none';$('teks').textContent='';$('cerita').classList.add('awal');ges=null;e.pi=-1}
const NM={api:'gift',hati:'hati',es:'es krim',parfum:'parfum',corgi:'corgi',mawar:'mawar',donat:'donat',topi:'topi',uang:'Money Gun',portal:'gift raksasa',semesta:'gift langka'};
function teks(e){let on=false;bicara*=.9;if(e.nm&&!e.nu&&e.t>.2){e.nu=1;if(SR[kunci('nama:'+e.nm)][0]<e.st[0][0]+.5)ucapkan_(kunci('nama:'+e.nm))}if(e.raw&&!e.uc&&e.t>=e.st[0][0]){e.uc=1;ucapkan(e.raw)}e.st.forEach(([a,b,s,cp=38],i)=>{if(e.t>=a&&e.t<b){on=true;$('cerita').classList.remove('awal');const n=Math.floor((e.t-a)*cp);if(e.pi!==i||n<=s.length+2){e.pi=i;const v=s.slice(0,n);if($('teks').textContent!==v){$('teks').textContent=v;if(!vo){if(n%3==0)klik();bicara=1}}}}});return on||(e.t>(e.fx.tunda||.3)&&e.t<e.end)}
const show=(i,v)=>$(i).classList.toggle('off',!v);

/* ---------- suara Sang Penjaga (Enzo): suara/<kunci>.mp3, daftar & bentuk gelombang di suara.js ---------- */
const kunci=s=>{let h=5381;for(const c of s)h=(h*33^c.codePointAt(0))>>>0;return h.toString(36)},SR=window.SUARA||{};
let vo=null,mVol=1;const NM_=new Set((C.NAMA_SUARA||[]).map(x=>x.toLowerCase()).filter(n=>SR[kunci('nama:'+n)]));
// cari nama depan yang bisa diucapkan di dalam nama akun, mis. "rizky_gaming88" -> rizki
const EJA={rizky:'rizki',riski:'rizki',rizqi:'rizki',yudha:'yudi',dhika:'dika',fitria:'fitri',dhani:'dani',andy:'andi',rendi:'reni',muh:'',deddy:'dedi',dedy:'dedi',denny:'deni',deny:'deni',donny:'doni',hendry:'hendri',ferry:'feri',ferdy:'feri',roby:'robi',robby:'robi',ronny:'roni',rony:'roni',rudy:'rudi',sandy:'sandi',tony:'toni',teddy:'',yogie:'yogi',dimaz:'dimas',agoes:'agus',boedi:'budi',achmad:'ahmad',akhmad:'ahmad',arief:'arif',ayuk:'ayu',dhimas:'dimas',indra:'indra',nadya:'nadia',novy:'novi',putry:'putri',riyan:'rian',ryan:'rian',sinta:'sinta',shinta:'sinta',syifa:'',wahyoe:'wahyu',nico:'niko',ricky:'riko',cahyo:'cahya'};
const sebut=s=>{const w=String(s||'').normalize('NFKD').toLowerCase().replace(/[^a-z]+/g,' ').trim().split(' ');for(const x of w){const n=EJA[x]||x;if(NM_.has(n))return n}for(const x of w)if(x.length>5){let b='';for(const n of NM_)if(n.length>=4&&x.startsWith(n)&&n.length>b.length)b=n;if(b)return b}return null};
const punya=raw=>SR[kunci(raw)];
function ucapkan(raw,nm){const s0=SR[kunci(raw)],n=nm&&kunci('nama:'+nm);if(n&&SR[n]){const d=ucapkan_(n);if(s0)vo.lanjut=kunci(raw);return d+(s0?s0[0]-.1:0)}return ucapkan_(kunci(raw))}
function ucapkan_(k){const s=SR[k];diam();if(!s)return 0;vo={t:0,d:s[0],e:s[1],k};if(!q.has('tes')){const u=(lokal?'https://anesoctavianus118.github.io/barangworthit-media/theunanswered/live/overlay/':'')+'suara/'+k+'.mp3',x=vo.a=new Audio(u);x.volume=C.VOLUME_SUARA??1;x.play().catch(()=>{})}return s[0]}
function diam(){if(vo&&vo.a){const x=vo.a;let v=x.volume;const z=setInterval(()=>{v-=.12;if(v<=0){x.pause();clearInterval(z)}else x.volume=v},30)}vo=null}
function mulut(dt){if(vo){vo.t+=dt;if(vo.lanjut&&vo.t>vo.d-.1)ucapkan_(vo.lanjut);else if(vo.t>vo.d+.15)vo=null}const m=(vo?.38:1)*(1-sunyi);mVol+=(m-mVol)*Math.min(1,dt*5);if(mus)mus.volume=Math.max(0,Math.min(1,C.MUSIK*mVol));if(!vo)return;const i=vo.t*12,k=i|0,g=n=>(vo.e.charCodeAt(n)-48)/9||0;bicara=Math.max(.07,g(k)*(1-i+k)+g(k+1)*(i-k))}

/* ---------- sapaan & etalase ---------- */
let bc=null,bNext=8,bL=[],KQ=[];
const kota=s=>{s=' '+String(s||'').toLowerCase().replace(/[^a-z ]/g,' ')+' ';return Object.keys(C.KOTA||{}).find(k=>s.includes(' '+k+' '))};
function ucap(){if(!bL.length)bL=C.SEPI.filter(x=>C.JUALAN_AKTIF||!x.includes('keranjang')).sort(()=>Math.random()-.5);return bL.pop()}
function bicaralah(t,raw=t,nm=null){const v=ucapkan(raw,nm);bc={t:0,s:t,d:v?v+1.1:Math.max(4.2,t.length/15+2),cp:v?Math.max(14,t.length/(v*.86)):34}}
let SQ=[],seen=new Map,sNext=0,T=0,jNext=C.JUALAN_TIAP_MENIT*60,jEnd=0,ji=0;
function sapa(id,who){const n=Date.now();if(n-(seen.get(id)||0)<C.SAPA_ULANG_MENIT*6e4)return;seen.set(id,n);if(seen.size>5000)seen.delete(seen.keys().next().value);if(SQ.length<8)SQ.push(who)}
function jual(){const p=C.PRODUK[ji++%C.PRODUK.length];bc=null;ucapkan(p[1]+'. '+p[2]);$('jual').children[0].textContent=p[0];const d=$('jual').children[1].children;d[0].textContent=p[1];d[1].textContent=p[2];jEnd=T+C.JUALAN_LAMA_DETIK}
{const m=$('menu'),h=document.createElement('h1');h.textContent='MENU GIFT';m.append(h);C.MENU.forEach(r=>{const p=document.createElement('p');r.forEach((s,i)=>{const e=document.createElement(['span','b','i'][i]);e.textContent=s;p.append(e)});m.append(p)})}

/* ---------- gambar ---------- */
const PS=[0,0,0,0,0,0,0],PV=[0,0,0,0,0,0,0];let warnaApi=[...API.api],guncang=0;
function frame(dt){T+=dt;const t=T;reset();
 if(!cur&&T>sela&&Q.length)mulai(Q.shift());const e=cur;if(e)e.t+=dt;
 g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,H);
 // gerakan santai & saat bicara
 S.lean+=Math.sin(t*.47)*.012;S.head+=Math.sin(t*.61+1)*.022+Math.sin(t*1.45)*.008;S.arm+=Math.sin(t*.9)*.03;S.turn+=Math.sin(t*.29)*.22;
 if(bicara>.06){const b=cl(bicara*1.4);S.arm-=(.24+.16*Math.sin(t*2.9)+.07*Math.sin(t*5.3))*b;S.head+=(Math.sin(t*4.1)*.035+.02)*b;S.lean+=.028*b}
 if(!ges&&t>gNext&&!cur)ges={k:pick(Object.keys(GES)),t:0};
 if(ges){ges.t+=dt;const G=GES[ges.k];G.f(ez(ges.t/.9)*(1-ez((ges.t-G.d+.9)/.9)),ges.t);if(ges.t>G.d||cur){ges=null;gNext=t+rnd(.8,2.6)}}
 S.cam=[393+Math.sin(t*.13)*26,700+Math.sin(t*.17)*18,1.045+.022*Math.sin(t*.21)];langkah(dt);if(S.cz)S.cam=[320,840,1.045+S.cz];{const h=kepalaDi();if(BK.a>.01||TG.S){}else if(h&&lk){S.cam=TG.j?[lerp(393,TG.x,.6),820,1.32]:[lerp(393,cl(TG.x,150,640),.35),760,1.03]}else if(bc&&!cur)S.cam=[285,860,1.12]}S.lean+=DK.naik*.16;S.y-=DK.naik*62;S.sc*=1+DK.naik*.05;if(DK.a<1)S.a*=DK.a;
 const bx=S.cam;if(e)e.fx.f(e,e.t,0,e.d);
 // kamera & sendi memakai pegas supaya tidak pernah patah-patah
 const kc=S.snap?1:1-Math.exp(-dt*2.2);camN=camN.map((v,i)=>lerp(v,S.cam[i],kc));
 S.kk1+=Math.sin(t*.8)*.05;S.kk2+=Math.sin(t*1.7+1)*.07+Math.max(0,Math.sin(t*.37)-.6)*Math.sin(t*7)*.22;
 [S.lean,S.head,S.arm,S.turn,S.putar,S.kk1,S.kk2].forEach((v,i)=>{const w=[5.5,7,8,6,6,11,11][i],N=Math.max(1,Math.ceil(dt/.02)),h=dt/N;for(let j=0;j<N;j++){PV[i]+=((v-PS[i])*w*w-PV[i]*w*1.7)*h;PS[i]+=PV[i]*h}});
 warnaApi=warnaApi.map((v,i)=>lerp(v,S.api[i],1-Math.exp(-dt*6)));guncang=lerp(guncang,S.shake,.3);
 const jx=Math.sin(t*61)*guncang,jy=Math.cos(t*53)*guncang;
 mulut(dt);K.t=t;K.bic=lerp(K.bic,bicara,.5);K.cam=[camN[0]+jx,camN[1]+jy,camN[2],guncang*.0012*Math.sin(t*47)];K.camB=S.camB?[...S.camB,0]:null;K.par=[Math.sin(t*.31)*34+jx*2,Math.sin(t*.23)*10+jy*2];K.pose=PS.slice(0,4);K.liar=[PS[4],S.sedot,PS[5],PS[6]];K.tub=[S.x,S.y,S.sc,S.flip];K.ch=[S.diss,S.a*(cur?DK.a:1),S.clip,0];K.j0=[TG.x,TG.y,TG.s,S.A=='s0'?TG.a:0];K.j1=[TG.tn,TG.bh,0,TG.tl];K.j2=[TG.hd,TG.ar,1,TG.j];{const h=kepalaDi(),b=TG.S?TG.S.bara:0;K.mk=TG.S?TG.S.mk:TG.mk||null;TG.mk=null;K.j5=[BK.x,BK.y,BK.z,S.A=='s0'?BK.a:0];K.sinar=BK.sinar;K.j3=h&&b>.01?[h[0],h[1]+62*TG.s,150*b*(.93+.07*Math.sin(t*17)),(430+40*Math.sin(t*9))*b]:[0,0,1,0]}
 K.tint=S.tint;K.ta=S.ta;K.api=warnaApi;K.mix=S.mix;for(const n of['retak','lubang','hantu','gelap','kilat','padam','wa'])K[n]=S[n];
 M.gambar(S.A,S.B,K);
 const luar=S.A=='s0'&&S.mix<.5&&S.gelap<.5;
 if(luar){
  if(!su&&!cur&&!lk&&t>suNext&&!(lkNext-t<3&&t<lkNext)){const k=kocok('su',Object.keys(SUASANA));su={k,t:0};if(SUASANA[k].k)tone(46,38,3,.35)}if(su&&C.SILUET[su.k]&&!su.uc&&su.t>3.2&&!bc&&!cur){su.uc=1;bicaralah(kocok('sl_'+su.k,C.SILUET[su.k]))}if(cur){su=null;lari=-1}if(su){su.t+=dt;SUASANA[su.k].f(su.t);if(su.t>=SUASANA[su.k].d){su=null;suNext=t+rnd(7,15);lkNext=Math.max(lkNext,t+2.5)}}
  if(t>nl){lari=0;nl=t+rnd(24,42)}if(lari>=0){lari+=dt;const x=400+lari*560;if(x>400)for(let i=5;i>=0;i--)orang(x-i*20,848-Math.abs(Math.sin(lari*17))*5,.95,i?.13:.95);if(x>850)lari=-1}
  if(Math.random()<dt*20&&!S.lubang)add({x:575+rnd(-42,42),y:1060,vy:rnd(-190,-80),vx:rnd(-22,22),l:rnd(1,3),s:pick([1,1,2]),c:warnaApi.map(v=>Math.round(cl(v*.8+.3)*255)).join(','),w:rnd(0,6)});
 }else if(su)su=null;
 if(!luar&&Math.random()<dt*9)add({x:rnd(0,786),y:rnd(500,1397),vy:rnd(-80,-25),vx:rnd(-20,20),l:rnd(1.5,3.5),s:pick([1,1,2]),c:'255,150,70',w:rnd(0,6)});
 S.front.forEach(f=>f());
 P=P.filter(p=>{p.t+=dt;if(p.t>p.l||p.y>1450)return false;p.vy+=p.g*dt;p.x+=(p.vx+(p.w!==undefined?Math.sin(p.t*3+p.w)*26:0))*dt;p.y+=p.vy*dt;
  if(p.ic)ruang(()=>{g.translate(p.x,p.y);g.rotate(Math.sin(p.t*2+p.w)*.9);g.scale(Math.cos(p.t*3.1+p.w),1);g.font=(p.z||46)+'px sans-serif';g.textAlign='center';g.fillText(p.ic,0,0)});
  else if(p.hh)hati(p.x,p.y,p.hh*cl(p.t*4)*cl((1-p.t/p.l)*3),p.c);
  else if(p.r){const x=Math.round(px(p.x)*U),y=Math.round(py(p.y)*U);g.fillStyle=`rgba(${p.c},.5)`;g.fillRect(x,y,ZP,p.r*ZP)}
  else{const a=cl((1-p.t/p.l)*1.7),x=px(p.x)*U,y=py(p.y)*U,z=p.s*ZP;if(!p.n)g.globalCompositeOperation='lighter';g.fillStyle=`rgba(${p.c},${a})`;if(ZP>1.2&&p.s>1){g.beginPath();g.arc(x,y,z*.55,0,TAU);g.fill()}else g.fillRect(x,y,z,z);if(!p.n&&p.s>1){g.fillStyle=`rgba(${p.c},${a*.2})`;g.beginPath();g.arc(x,y,z*1.05,0,TAU);g.fill()}g.globalCompositeOperation='source-over'}return true});
 if(A&&Math.random()<dt*5)noise(rnd(1200,4200),900,rnd(.02,.07),rnd(.05,.22));
 // panel
 let c=false;if(e){c=teks(e);if(e.t>=e.d){cur=null;sela=T+.8;bicara=0;c=false}}
 const aman=C.JUALAN_AKTIF&&!cur&&!Q.length;if(aman&&T>=jNext){jNext=T+C.JUALAN_TIAP_MENIT*60;jual()}
 const j=T<jEnd&&!cur;show('jual',j);show('cerita',c);show('menu',!cur&&!j&&!lk&&!(su&&SUASANA[su.k].k)&&T%46<30);
 if(cur){bc=null;bNext=T+6}else if(T<jEnd){}
 else if(!bc){if(KQ.length)bicaralah(...KQ.shift());else if(SQ.length&&T>sNext){const w=SQ.shift(),nm=sebut(w),s=nm?kocok('sp2',C.SAPA_NAMA):kocok('sp1',C.SAPAAN);if(nm)bicaralah(w+'. '+s,s,nm);else bicaralah(s.replaceAll('{nama}',w),s);sNext=T+Math.max(bc.d+.3,C.SAPA_JEDA_DETIK)}else if(T>bNext&&!lk){const o=[...hadir].filter(([,v])=>Date.now()-v.t<3e5&&v.nm&&Date.now()-(v.s||0)>18e4);if(o.length&&Math.random()<.4){const[w,v]=pick(o),s=kocok('sb',C.SEBUT);v.s=Date.now();bicaralah(w+'. '+s,s,v.nm)}else bicaralah(ucap())}}
 if(bc){bc.t+=dt;const n=Math.floor(bc.t*bc.cp),v=bc.s.slice(0,n);if($('ucap').textContent!==v){$('ucap').textContent=v;if(!vo)bicara=1}if(bc.t>bc.d){bc=null;bNext=T+rnd(5,10)}}
 if(!cur&&!bc)bicara*=.9;if(bc)bicara*=.96;show('sapa',!!bc&&!cur);{const h=kepalaDi(),b=$('sapa'),f=1080/786;let x=500,y=800,k='';if(h){const X=px(h[0])*f,Y=py(h[1])*f;const kn=X>560;x=cl(kn?X-600:X+130*Math.max(.35,TG.s/.58),30,580);y=cl(Y-60,250,1180);k=kn?'kn':''}if(BK.a>.5){x=590;y=235;k='np'}if(!h&&su&&['kunti','genderuwo','kereta'].includes(su.k)){x=70;y=300;k='np'}b.classList.toggle('np',k=='np');b.style.left=x+'px';b.style.top=y+'px';b.classList.toggle('kn',k=='kn')}}

/* ---------- TikFinity ---------- */
function pilih(name,koin){name=String(name||'').toLowerCase().trim();for(const[k,v]of C.GIFT)if(new RegExp('(^|[^a-z])'+k.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'([^a-z]|$)').test(name))return v;for(const[m,v]of C.KOIN)if(koin>=m)return v}
function pesan(m){const d=m&&m.data;if(!d)return;const u=d.user||{},who=nama(d.nickname||u.nickname||d.uniqueId||u.uniqueId),id=d.userId||d.uniqueId||u.userId||u.uniqueId||who;
 if(m.event==='gift'){const ty=d.giftType??d.giftDetails?.giftType,end=d.repeatEnd;if(ty===1&&!end)return;gift(pilih(d.giftName||d.giftDetails?.giftName,+(d.diamondCount??d.giftDetails?.diamondCount??0)),who,+d.repeatCount||1)}
 else if(m.event==='chat'){const k=kota(d.comment),n=Date.now();if(k&&n-(kotaT[k]||0)>12e4&&KQ.length<4){kotaT[k]=n;KQ.push([`${who}, ${C.KOTA[k]}`,'Kawan, '+C.KOTA[k],sebut(who)])}else if(/monster|makhluk|serang|naga|buto|raksasa/i.test(d.comment||'')&&n-(kotaT._m||0)>9e4){kotaT._m=n;const c=d.comment.toLowerCase();pancing='serang_'+(/buto|raksasa|gender/.test(c)?'bulu':pick(['kunti','bulu','rata']));KQ.push([`${who}. Kamu memanggilnya. Sekarang dia datang.`,'Kamu memanggilnya. Sekarang dia datang.',sebut(who)])}else{const c=' '+String(d.comment||'').toLowerCase().replace(/[^a-z ]/g,' ').replace(/(.)\1{2,}/g,'$1$1').replace(/ +/g,' ')+' ',J=C.JAWAB.findIndex(j=>j[0].split('|').some(x=>c.includes(' '+x+' ')));if(J>=0&&n-(kotaT['j'+J]||0)>45e3&&KQ.length<3){kotaT['j'+J]=n;const s=kocok('jw'+J,C.JAWAB[J][1]);KQ.push([`${who}. ${s}`,s,sebut(who)]);seen.set(id,n)}else sapa(id,who)}{const s=hadir.get(who)?.s;hadir.delete(who);hadir.set(who,{t:n,nm:sebut(who),s})}if(hadir.size>40)hadir.delete(hadir.keys().next().value);if(/\blihat\b/i.test(d.comment||'')&&lari<0)nl=T}}
const kotaT={},hadir=new Map;
let hub='mencari TikFinity…';function sambung(){let w;try{w=new WebSocket(C.TIKFINITY)}catch(e){return setTimeout(sambung,3000)}w.onopen=()=>hub='TikFinity tersambung ✅';w.onmessage=e=>{try{pesan(JSON.parse(e.data))}catch(x){}};w.onclose=()=>{hub='TikFinity belum tersambung';setTimeout(sambung,3000)}}
function musik(){if(!C.MUSIK||mus)return;mus=new Audio(lokal?'/backsound.mp3':'../backsound_seram.mp3');mus.loop=true;mus.volume=C.MUSIK*mVol;mus.play().catch(()=>{mus=null;setTimeout(musik,4000)})}
function jembatan(){const s=new EventSource('/events');s.onmessage=e=>{try{const d=JSON.parse(e.data);if(d.event==='jembatan')hub=d.ok?'TikFinity tersambung ✅':'TikFinity belum tersambung';else pesan(d)}catch(x){}};s.onerror=()=>hub='Jembatan belum jalan'}
if(!q.has('tes')){lokal?jembatan():sambung();musik()}
if(q.has('uji')){const d=document.createElement('div');d.id='uji';const st=document.createElement('span');d.append(st);setInterval(()=>st.textContent=hub+' ',500);Object.keys(FX).forEach(k=>{const b=document.createElement('button');b.textContent=k;b.onclick=()=>{A&&A.resume();gift(k,'Rani')};d.append(b)});[['komentar',()=>sapa(Math.random(),'Dimas')],['etalase',jual]].forEach(([n,f])=>{const b=document.createElement('button');b.textContent=n;b.onclick=f;d.append(b)});document.body.append(d)}
if(!q.has('tes')||q.has('pak'))setTimeout(()=>[0,1,2].reduce((p,i)=>p.then(()=>muatPak(i)),Promise.resolve()),3000);
window.LIVE={_mk(k,t){const s=L_.serang(k);Object.assign(TG,{x:235,y:1310,s:.66,a:1});T=t;s.m();reset();s.f(t,1/30);return TG.S.mk3d},M,gaya:Object.fromEntries(Object.entries(GAYA).map(([k,v])=>[k,Object.keys(v)])),gift,sapa,jual,pesan,frame,get cur(){return cur},get Q(){return Q},nama,pilih,punya,sebut,lakon,siluet(k){su={k,t:0};lk=null;TG.S=null;BK.a=0;TG.a=0;DK.a=1},get lk(){return lk},get su(){return su},bicaralah,get vo(){return vo}};
if(!q.has('tes')){let l=performance.now(),acc=0,hal=.02,nF=0,tF=-6;const loop=n=>{const dt=Math.min(.1,(n-l)/1000);l=n;acc+=dt;hal=lerp(hal,dt,.1);nF++;tF+=dt;if(tF>9&&!q.has('px')){const f=nF/tF;tF=nF=0;if(f<24&&PX_<3){const u=new URL(location);u.searchParams.set('px',3);location.replace(u)}}if(acc>=1/63){try{frame(acc<.05?lerp(acc,hal,.6):acc)}catch(e){console.error(e);lk=su=cur=bc=null;pudar=1;TG.S=null;sunyi=0;BK.a=0;TG.a=0;DK.a=1;DK.naik=0;lkNext=T+20}acc=0}requestAnimationFrame(loop)};requestAnimationFrame(loop)}
})();
