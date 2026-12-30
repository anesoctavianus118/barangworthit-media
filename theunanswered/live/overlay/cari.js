// Penonton ketik CARI -> pengelana membawa namanya masuk dan mencari benda di kabut. Gratis; peluang semua orang sama; gift tidak mengubah peluang.
window.Cari=x=>{const{C,g,U,px,py,add,tone,noise,rnd,pick,cl,ez,lerp,ruang,$}=x,Z=1080/786,F=[184,240];
const muat=n=>{const i=new Image;i.src='img/'+n;return i},GB=[0,1,2,3,4,5].map(i=>muat('pg_'+i+'.webp')),BD=muat('benda.webp');
// tempat berdiri: x, y kaki, tinggi, lapis label
const TP=[[688,1092,186],[590,918,158],[684,922,158],[84,1128,182],[494,912,154],[108,934,152],[690,1338,205],[92,1345,205],[566,1352,205],[222,1356,205]];
const O=[],SK=new Map;let no=0,urut=0,kartuS=0,cT=9,rekor=0;const lap=$('orang'),kartu=$('kartu');
const huruf=s=>{const a=[...String(s||'')].filter(c=>!/[\u200b-\u200f\u202a-\u202e\u2060-\u2069]/.test(c));return a.length>11?a.slice(0,10).join('')+'…':a.join('')};
const hash=s=>{let h=7;for(const c of String(s))h=(h*31+c.codePointAt(0))>>>0;return h};
const undi=()=>{let r=Math.random()*C.TINGKAT.reduce((a,t)=>a+t.p,0),k=0;for(;k<C.TINGKAT.length-1&&(r-=C.TINGKAT[k].p)>=0;k++);return pick(C.TEMUAN.filter(b=>b.t===k))};
function tempat(){const p=new Set(O.map(o=>o.tp));return TP.findIndex((_,i)=>!p.has(i))}
function buat(id,who,contoh){let i=tempat();if(i<0){const l=O.filter(o=>o.st==='diam'&&!o.sisa).sort((a,b)=>a.akt-b.akt)[0];if(!l)return null;pulang(l);i=l.tp;l.tp=-1}
 const[x0,y,h]=TP[i],kiri=x0<393,e=document.createElement('div');e.className='nm'+(contoh?' ct':'');e.innerHTML='<b></b><i></i>';e.children[0].textContent=huruf(who);lap.append(e);
 const o={id,who,contoh,v:(()=>{const n=[0,1,2,3,4,5].map(k=>O.filter(o=>o.v===k).length),m=Math.min(...n),z=[0,1,2,3,4,5].filter(k=>n[k]===m);return z[hash(id)%z.length]})(),tp:i,tx:x0,x:kiri?-70:856,y,h,st:'jalan',t:0,f:rnd(0,8),bal:kiri?1:-1,sisa:0,n:0,akt:x.T(),e,b:null};O.push(o);return o}
function pulang(o){if(o.st==='pulang')return;o.st='pulang';o.t=0;o.tx=o.x<393?-90:876}
const API={
 cari(id,who){let o=O.find(o=>o.id===id&&o.st!=='pulang'),baru=0;if(!o){const c=O.find(o=>o.contoh);if(c)pulang(c);o=buat(id,who);baru=1;if(!o){if(no<20)no++;return 0}}o.akt=x.T();o.sisa=Math.min(3,o.sisa+1);return baru},
 ada:id=>O.some(o=>o.id===id),juara:()=>[...SK.values()].sort((a,b)=>b.s-a.s).slice(0,3),get kartu(){return kartuS>0},get jumlah(){return O.filter(o=>!o.contoh).length},O,
 sinar(id){const o=O.find(o=>o.id===id);if(o)o.aura=x.T()+90},
 fokus:null,
 paksa(id,k){const o=O.find(o=>o.id===id);if(o)o.pk=k},
 langkah(dt,sibuk,serang){const T=x.T();API.fokus=null;
  if(!O.length)cT-=dt;if(cT<0&&!sibuk){cT=22;const o=buat('contoh'+(urut++),'CONTOH',1);if(o)o.sisa=2}
  for(let i=O.length-1;i>=0;i--){const o=O[i];o.t+=dt;o.f+=dt*(o.st==='jalan'||o.st==='pulang'?11:o.st==='dapat'?9:o.st==='cari'?6:3.2);
   if(o.st==='jalan'||o.st==='pulang'){const d=o.tx-o.x,v=o.h*1.05*dt;o.bal=d>0?1:-1;if(Math.abs(d)<=v){o.x=o.tx;if(o.st==='pulang'){o.e.remove();O.splice(i,1);continue}o.st='diam';o.t=0;o.bal=o.x<560?1:-1}else o.x+=Math.sign(d)*v;if(o.st==='jalan'&&Math.random()<dt*2.2)noise(500,200,.05,.05)}
   else if(o.st==='diam'){if(o.sisa&&o.t>.5&&!serang){o.sisa--;o.st='cari';o.t=0;o.tik=0;o.b=o.pk!=null?C.TEMUAN[o.pk]:undi();o.pk=null;o.lama=o.b.t>=3?4.6:3.4}else if(!o.sisa&&(T-o.akt>(o.contoh?26:C.PULANG_DETIK)))pulang(o)}
   else if(o.st==='cari'){o.tik-=dt;const u=o.t/o.lama;if(o.tik<=0){o.tik=lerp(.42,.09,u);tone(420+u*520,380+u*500,.05,.05)}
    if(Math.random()<dt*26)add({x:o.x+rnd(-46,46),y:o.y+rnd(-6,6),vy:rnd(-60,-20),vx:rnd(-12,12),l:rnd(.6,1.3),s:pick([1,2]),c:C.TINGKAT[o.b.t>=3&&u>.62?o.b.t:1].c,w:rnd(0,6)});
    if(o.b.t>=3&&u>.55&&!sibuk)API.fokus=o;
    if(o.t>=o.lama){o.st=o.b.t?'dapat':'kosong';o.t=0;hasil(o)}}
   else if(o.st==='dapat'||o.st==='kosong'){if(o.b.t>=3&&!sibuk&&o.t<3.4)API.fokus=o;if(o.t>(o.st==='kosong'?2:o.b.t>=3?4.6:3)){o.st='diam';o.t=0;o.b=null;o.akt=T}}}
  if(kartuS>0&&(kartuS-=dt)<=0)kartu.classList.add('off')},
 gambar(dt,tampak,hal){lap.style.opacity=tampak;if(tampak<.02)return;const T=x.T();g.save();g.globalAlpha=tampak;
  for(const o of[...O].sort((a,b)=>a.y-b.y)){const h=o.h,w=h*F[0]/F[1],bar=o.st==='jalan'||o.st==='pulang'?0:o.st==='cari'?2:o.st==='dapat'?3:1,fr=(o.f|0)%8,im=GB[o.v],a=hal(o),wr=o.b&&(o.st==='dapat'||o.st==='cari'&&o.b.t>=3&&o.t/o.lama>.62)?C.TINGKAT[o.b.t].c:o.st==='cari'?'255,200,120':o.aura>T?'255,210,90':null;
   ruang(()=>{g.globalAlpha=tampak*a;const sh=g.createRadialGradient(0,0,2,0,0,w*.5);sh.addColorStop(0,'rgba(0,0,0,.55)');sh.addColorStop(1,'rgba(0,0,0,0)');g.translate(o.x,o.y);g.save();g.scale(1,.28);g.fillStyle=sh;g.beginPath();g.arc(0,0,w*.5,0,7);g.fill();
     if(wr){g.globalCompositeOperation='lighter';for(let i=0;i<2;i++){const r=w*(.42+.28*((T*.9+i*.5)%1));g.strokeStyle=`rgba(${wr},${.8*(1-(T*.9+i*.5)%1)})`;g.lineWidth=4;g.beginPath();g.arc(0,0,r,0,7);g.stroke()}}g.restore();
     if(wr){g.globalCompositeOperation='lighter';const k=o.st==='dapat'?1:.35,G=g.createLinearGradient(0,0,0,-h*2.1);G.addColorStop(0,`rgba(${wr},${.42*k})`);G.addColorStop(1,`rgba(${wr},0)`);g.fillStyle=G;g.fillRect(-w*.36,-h*2.1,w*.72,h*2.1);g.globalCompositeOperation='source-over'}
     g.save();g.scale(-o.bal,1);im.complete&&im.naturalWidth&&g.drawImage(im,fr*F[0],bar*F[1],F[0],F[1],-w*.5,-h*.935,w,h);g.restore();
     if(o.st==='dapat'||o.st==='kosong'){const p=ez(o.t/.45),pl=1+.35*Math.max(0,1-o.t/.35),s=h*(o.b.t>=3?.95:.66)*p*pl,by=-h*1.02-s*.35-Math.sin(T*3)*3,ot=cl((o.st==='kosong'?2:o.b.t>=3?4.6:3)-o.t,0,.4)/.4;g.globalAlpha=tampak*a*ot;if(o.b.t){const G=g.createRadialGradient(0,by,0,0,by,s*.8);G.addColorStop(0,`rgba(${C.TINGKAT[o.b.t].c},.75)`);G.addColorStop(1,`rgba(${C.TINGKAT[o.b.t].c},0)`);g.globalCompositeOperation='lighter';g.fillStyle=G;g.fillRect(-s,by-s,s*2,s*2);g.globalCompositeOperation='source-over'}
      const k=C.TEMUAN.indexOf(o.b),q=230;g.translate(0,by);g.rotate(Math.sin(T*2.2)*.12);BD.complete&&BD.naturalWidth&&g.drawImage(BD,k%7*q,(k/7|0)*q,q,q,-s/2,-s/2,s,s)}});
   const l0=px(o.x)*Z,lx=cl(l0,84,996),ang=o.b&&(o.st==='dapat'||o.st==='kosong'),ly=py(o.y-h*(ang?1.02+(o.b.t>=3?1.3:.95):1.0))*Z,z=cl(o.h/150,.85,1.15);o.e.style.transform=`translate(${lx.toFixed(1)}px,${ly.toFixed(1)}px) translate(-50%,-100%) scale(${z})`;o.e.style.opacity=ang&&o.b.t>=3&&!o.contoh||l0<10||l0>1070?0:a;
   const s=ang?(o.b.t?C.TINGKAT[o.b.t].j+'!':'YAH, KOSONG'):o.st==='cari'?(o.b.t>=3&&o.t/o.lama>.62?'ADA SESUATU!':'mencari'+'.'.repeat(1+(T*3|0)%3)):o.n?o.n+' temuan':'';if(o.s!==s){o.s=s;o.e.children[1].textContent=s;o.e.style.setProperty('--w',ang||o.b&&o.b.t>=3?`rgb(${C.TINGKAT[o.b.t].c})`:'#e9dcc0')}}
  g.restore()}};
function hasil(o){const b=o.b,t=C.TINGKAT[b.t];if(!b.t){tone(300,150,.35,.14);return}
 const N=[0,523,659,784,1046,1318];for(let i=0;i<=b.t;i++)setTimeout(()=>{tone(N[1]*[1,1.25,1.5,2,2.5,3][i],N[1]*[1,1.25,1.5,2,2.5,3][i],.5,.13);tone(N[1]*2*[1,1.25,1.5,2,2.5,3][i],N[1]*2*[1,1.25,1.5,2,2.5,3][i],.3,.05)},i*85);
 if(b.t>=3){tone(70,34,1.6,.5);noise(300,3200,1.1,.25)}
 for(let i=0;i<8+b.t*14;i++){const a=rnd(0,6.28),v=rnd(60,150+b.t*70);add({x:o.x,y:o.y-o.h*1.3,vx:Math.cos(a)*v,vy:Math.sin(a)*v-60,g:160,l:rnd(.6,1.5),s:pick([1,2,2]),c:t.c})}
 if(o.contoh)return;o.n++;const s=SK.get(o.id)||{who:huruf(o.who),s:0,n:0};s.s+=t.s;s.n++;SK.set(o.id,s);rekor++;
 if(b.t>=3){const k=C.TEMUAN.indexOf(b);kartu.style.setProperty('--w',`rgb(${t.c})`);$('kj').textContent=t.j;$('kg').style.backgroundPosition=`${-(k%7)*190}px ${-(k/7|0)*190}px`;$('kn').textContent=b.n;$('ko').textContent=huruf(o.who);$('kk').textContent=b.k;kartu.classList.remove('off');kartuS=5.2}
 x.lapor&&x.lapor(o,b,t)}
return API};
