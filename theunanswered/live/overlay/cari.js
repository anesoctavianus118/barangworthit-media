// Penonton ketik CARI -> pengelana membawa namanya masuk dan mencari benda di kabut. Gratis; peluang semua orang sama; gift tidak mengubah peluang.
window.Cari=x=>{const{C,g,U,px,py,add,tone,noise,rnd,pick,cl,ez,lerp,ruang,$}=x,Z=1080/786,F=[184,240];
const muat=n=>{const i=new Image;i.src='img/'+n;return i},GB=[0,1,2,3,4,5].map(i=>muat('pg_'+i+'.webp')),BD=muat('benda.webp'),AP=muat('api_skin.webp'),AL=muat('alat.webp');
// tempat berdiri: x, y kaki, tinggi, lapis label
const TP=[[690,1085,118],[505,912,104],[635,914,104],[100,1120,116],[752,922,106],[105,930,104],[655,1278,124],[145,1352,130],[400,1352,130],[735,1352,130],[230,1278,124],[572,904,102],[485,1278,124],[48,1046,112],[315,1352,130],[570,1352,130],[60,1278,124],[738,1012,112],[700,900,102],[442,904,102],[42,936,104],[752,1140,120],[570,1284,124],[145,1284,124],[315,1284,124],[400,1284,124],[735,1272,124],[230,1356,130],[485,1356,130],[655,1356,130]];
let UK=1.4;const ukur=()=>{const n=O.length;return n<=6?1.42:n<=12?1.24:n<=20?1.1:1};
const O=[],SK=new Map;let no=0,urut=0,kartuS=0,cT=9,rekor=0;
// ---- musim mingguan (Senin 00.00 WIB) ---- tersimpan di browser siaran
const HARI=864e5,kini=()=>x.kini?x.kini():Date.now(),hariKe=()=>Math.floor((kini()+7*36e5)/HARI),musimKe=()=>Math.floor((hariKe()+3)/7),sisaMusim=()=>((musimKe()+1)*7-3)*HARI-7*36e5-kini();
const KUNCI='penjaga_musim';let musim=musimKe(),juaraLalu=[],kotor=0;const bisa=!x.tes;
const simpan=()=>{kotor=1};function tulis(){kotor=0;if(!bisa)return;try{const v=[...SK].sort((a,b)=>(b[1].e||0)-(a[1].e||0)).slice(0,4000);localStorage.setItem(KUNCI,JSON.stringify({musim,juara:juaraLalu,v}))}catch(e){}}
function gantiMusim(m){const T3=[...SK].filter(([,o])=>o.s>0).sort((a,b)=>b[1].s-a[1].s).slice(0,3).map(([id,o])=>[id,o.who,o.s]);juaraLalu=m===musim+1?T3:[];const lama=[...SK];SK.clear();for(const[id,o]of lama){const l=Math.max(alatDari(o),0);if(l>0)SK.set(id,{who:o.who,s:0,n:0,g:0,e:0,lalu:l,pk:0,h:[]})}musim=m;hitungRaja();simpan();for(const o of O){o.lv=0;o.al=0;o.n=0;o.lvB=o.alB=0}}
const akun=(id,who)=>{let s=SK.get(id);if(!s)SK.set(id,s={who:huruf(who),s:0,n:0,g:0});return s};
const alatDari=s=>{let l=0;C.ALAT.forEach((v,i)=>{if((s.e||0)>=v.e)l=i});return l};
const tenaga=(id,who,n)=>{const s=akun(id,who);s.e=(s.e||0)+n;simpan();const o=O.find(o=>o.id===id);if(o&&alatDari(s)>o.al)o.alB=alatDari(s)};
let gilaT=-1;const mabuk=()=>x.T()<gilaT;
const levelDari=s=>{let l=0;C.LEVEL.forEach((v,i)=>{if((s.g||0)>=v.koin||v.poin&&s.s>=v.poin)l=i+1});return l};
const juaraKe=id=>juaraLalu.findIndex(j=>j[0]===id)+1;
// alat minggu lalu bisa kembali: gratis setelah datang 3 hari berbeda, atau lewat gift
function pulih(id,s){if(!s.lalu||alatDari(s)>=s.lalu)return;if((s.h||[]).length>=C.PULIH_HARI||(s.pk||0)>=C.PULIH_KOIN[s.lalu]){s.e=Math.max(s.e||0,C.ALAT[s.lalu].e);s.lalu=0;const o=O.find(o=>o.id===id);if(o)o.alB=alatDari(s);simpan()}}
function hadirHari(id,who){const s=akun(id,who),d=hariKe();s.h=s.h||[];if(!s.h.includes(d)){s.h.push(d);if(s.h.length>7)s.h.shift();simpan();pulih(id,s)}return s}
let raja=null;const hitungRaja=()=>{let b=0;raja=null;for(const[id,s]of SK)if((s.g||0)>b){b=s.g;raja=id}};
if(bisa)try{const v=JSON.parse(localStorage.getItem(KUNCI)||'0');if(v&&v.v){musim=v.musim;juaraLalu=v.juara||[];for(const[k,o]of v.v)SK.set(k,o);if(musimKe()!==musim)gantiMusim(musimKe())}}catch(e){}
hitungRaja();if(bisa)setInterval(()=>kotor&&tulis(),4000);
const lap=$('orang'),kartu=$('kartu');
const huruf=s=>{const a=[...String(s||'')].filter(c=>!/[\u200b-\u200f\u202a-\u202e\u2060-\u2069]/.test(c));return a.length>11?a.slice(0,10).join('')+'…':a.join('')};
const hash=s=>{let h=7;for(const c of String(s))h=(h*31+c.codePointAt(0))>>>0;return h};
const persen=b=>{const p=C.TINGKAT[b.t].p/C.TEMUAN.filter(z=>z.t===b.t).length;return (p>=1?p.toFixed(p%1?1:0):p.toFixed(2).replace(/0$/,'')).replace('.',',')+'%'};
const undi=()=>{let r=Math.random()*C.TINGKAT.reduce((a,t)=>a+t.p,0),k=0;for(;k<C.TINGKAT.length-1&&(r-=C.TINGKAT[k].p)>=0;k++);return pick(C.TEMUAN.filter(b=>b.t===k))};
function tempat(){const p=new Set(O.map(o=>o.tp));return TP.findIndex((_,i)=>!p.has(i))}
function buat(id,who,contoh){let i=tempat();if(i<0){const l=O.filter(o=>o.st==='diam'&&!o.sisa&&o.id!==raja&&!o.jr).sort((a,b)=>a.akt-b.akt)[0];if(!l)return null;pulang(l);i=l.tp;l.tp=-1}
 const[x0,y,h]=TP[i],kiri=x0<393,e=document.createElement('div');e.className='nm'+(contoh?' ct':'');e.innerHTML='<b></b><i></i><u><s></s></u>';e.children[0].textContent=huruf(who);lap.append(e);
 const o={id,who,contoh,v:(()=>{const n=[0,1,2,3,4,5].map(k=>O.filter(o=>o.v===k).length),m=Math.min(...n),z=[0,1,2,3,4,5].filter(k=>n[k]===m);return z[hash(id)%z.length]})(),tp:i,tx:x0,x:kiri?-70:856,y,h,st:'jalan',t:0,f:rnd(0,8),bal:kiri?1:-1,sisa:0,n:0,akt:x.T(),e,b:null,lv:0,lvT:-9,al:0,alT:-9,hd:0};o.jr=contoh?0:juaraKe(id);if(!contoh){const s=hadirHari(id,who);if(s.lalu&&alatDari(s)<s.lalu){o.pl='minggu lalu: '+C.ALAT[s.lalu].n;o.plT=x.T()+9}o.n=s.n;o.lv=levelDari(s);o.al=alatDari(s)}O.push(o);return o}
function pulang(o){if(o.st==='pulang')return;o.st='pulang';o.t=0;o.tx=o.x<393?-90:876}
const masukkan=(id,who)=>{let o=O.find(o=>o.id===id&&o.st!=='pulang'),baru=0;if(!o){const c=O.find(o=>o.contoh);if(c)pulang(c);o=buat(id,who);baru=1}if(o)o.akt=x.T();return[o,baru]};
// ---- mini game: cari benda tersembunyi di layar, jawab huruf A-F ----
const TT=[[80,660],[205,545],[430,480],[570,415],[690,520],[235,1290]],HR='ABCDEF';
const TB={on:0,t:0,d:28,next:38,jb:new Map,isi:[],k:0,di:0,
 mulai(){const n=C.TEMUAN.map((_,i)=>i).sort(()=>Math.random()-.5).slice(0,6);this.isi=n;this.di=Math.random()*6|0;this.k=n[this.di];this.jb.clear();this.on=1;this.t=0;this.st=0;const e=$('tb');e.children[0].style.backgroundPosition=`${-(this.k%7)*110}px ${-(this.k/7|0)*110}px`;$('tn').textContent='DI MANA '+C.TEMUAN[this.k].n.toUpperCase()+'?';$('tk').textContent='Lihat baik-baik. Ketik hurufnya: A – F';e.classList.remove('off');tone(660,660,.25,.12);setTimeout(()=>tone(880,880,.35,.12),130)},
 tebak(id,who,h){if(!this.on||this.st||this.jb.has(id))return false;const[o]=masukkan(id,who);this.jb.set(id,{who,h,t:this.t});if(o){o.pl='pilih '+HR[h];o.plT=x.T()+30}tone(500,620,.08,.08);return true},
 selesai(){this.st=1;this.t=0;const B=[...this.jb].filter(([,v])=>v.h===this.di).sort((a,b)=>a[1].t-b[1].t);B.forEach(([id,v],i)=>{const s=akun(id,v.who),p=i?5:15;s.s+=p;tenaga(id,v.who,C.TENAGA.tebak);const o=O.find(o=>o.id===id);if(o){o.st==='diam'&&(o.st='senang',o.t=0);o.pl='BENAR! +'+p;o.plT=x.T()+6;naik(o)}});for(const[id,v]of this.jb)if(v.h!==this.di){const o=O.find(o=>o.id===id);if(o){o.pl='salah: '+HR[v.h];o.plT=x.T()+5}}simpan();
  $('tn').textContent='JAWABANNYA '+HR[this.di]+'!';$('tk').textContent=B.length?'Tercepat: '+huruf(B[0][1].who)+' (+15)'+(B.length>1?` · ${B.length-1} lainnya +5`:''):'Belum ada yang menemukan. Coba ronde berikutnya.';[523,659,784,1046].forEach((f,i)=>setTimeout(()=>tone(f,f,.5,.13),i*90))},
 tutup(){this.on=0;this.next=x.T()+C.MINI_GAME_TIAP_DETIK;$('tb').classList.add('off')},
 langkah(dt,bebas){const T=x.T();if(!this.on){if(bebas&&T>this.next)this.mulai();return}if(!bebas&&!this.st){this.tutup();this.next=T+12;return}this.t+=dt;$('tw').style.width=(this.st?0:cl(1-this.t/this.d)*100)+'%';if(!this.st&&this.t>=this.d)this.selesai();else if(this.st&&this.t>6)this.tutup()},
 gambar(a){if(!this.on||!BD.naturalWidth)return;const T=x.T();ruang(()=>this.isi.forEach((k,i)=>{const[X,Y]=TT[i],b=i===this.di,q=230,s=(this.st&&b?96+8*Math.sin(T*6):64),kel=.30+.38*ez(this.t/this.d)+.16*Math.max(0,Math.sin(T*.9+i*2.1));g.save();g.translate(X,Y);if(this.st&&b){g.globalCompositeOperation='lighter';const G=g.createRadialGradient(0,0,0,0,0,110);G.addColorStop(0,'rgba(255,205,90,.8)');G.addColorStop(1,'rgba(255,205,90,0)');g.fillStyle=G;g.fillRect(-110,-110,220,220);g.globalCompositeOperation='source-over'}
  g.globalAlpha=a*(this.st?(b?1:.25):kel);g.rotate((i*1.7)%1-.5);g.drawImage(BD,k%7*q,(k/7|0)*q,q,q,-s/2,-s/2,s,s);g.restore();g.globalAlpha=a;g.fillStyle=this.st&&b?'#f2c230':'rgba(10,14,18,.8)';g.strokeStyle='#f2c230';g.lineWidth=2;g.beginPath();g.arc(X+(X>600?-40:40),Y-34,17,0,7);g.fill();g.stroke();g.fillStyle=this.st&&b?'#0b0f13':'#fff';g.font='900 23px Montserrat,sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText(HR[i],X+(X>600?-40:40),Y-33)}))}};
// ---- level skin api: dari koin gift, atau (dua level pertama) dari poin gratis ----
function naik(o){const s=SK.get(o.id);if(!s)return;const l=levelDari(s);if(l>(o.lv||0)){o.lvB=l}}
const API={TB,tap(id,who,n){tenaga(id,who,n)},gila(d){gilaT=x.T()+d;for(const o of O){o.sisa=Math.min(6,o.sisa+2);o.akt=x.T()}[523,659,784,1046,1318].forEach((f,i)=>setTimeout(()=>tone(f,f,.4,.14),i*70));noise(300,5000,1.2,.3)},get mabuk(){return mabuk()},get sisaGila(){return Math.max(0,Math.ceil(gilaT-x.T()))},
 gift(id,who,koin){const s=akun(id,who);s.g=(s.g||0)+koin;tenaga(id,who,koin*C.TENAGA.koin);s.pk=(s.pk||0)+koin;pulih(id,s);hitungRaja();simpan();const[o]=masukkan(id,who);if(o){o.aura=x.T()+20;naik(o)}},
 cari(id,who){const[o,baru]=masukkan(id,who);if(!o)return 0;if(mabuk())o.sisa=Math.min(6,o.sisa+2);else o.sisa=Math.min(3,o.sisa+1);return baru},
 ada:id=>O.some(o=>o.id===id),juara:()=>[...SK.values()].filter(o=>o.s>0).sort((a,b)=>b.s-a.s).slice(0,3),get kartu(){return kartuS>0},get tersimpan(){return SK.size},get reset(){const h=Math.max(0,sisaMusim())/36e5;return h>=24?Math.floor(h/24)+' hari '+Math.floor(h%24)+' jam':Math.floor(h)+' jam '+Math.floor(h*60%60)+' menit'},juaraLalu:()=>juaraLalu,_musim:gantiMusim,_sk:SK,get jumlah(){return O.filter(o=>!o.contoh).length},O,
 sinar(id){const o=O.find(o=>o.id===id);if(o)o.aura=x.T()+90},
 fokus:null,
 paksa(id,k){const o=O.find(o=>o.id===id);if(o)o.pk=k},
 langkah(dt,sibuk,serang){const T=x.T();UK=lerp(UK,ukur(),1-Math.exp(-dt*1.5));if((API.cek=(API.cek||0)-dt)<0){API.cek=20;if(musimKe()!==musim)gantiMusim(musimKe())}API.fokus=null;
  TB.langkah(dt,!sibuk&&!serang&&!API.tahan);if(!O.length)cT-=dt;if(cT<0&&!sibuk){cT=22;const o=buat('contoh'+(urut++),'CONTOH',1);if(o)o.sisa=2}
  for(let i=O.length-1;i>=0;i--){const o=O[i];o.t+=dt;if(!o.contoh&&(o.hd+=dt)>60){o.hd=0;tenaga(o.id,o.who,C.TENAGA.menit)}
   // makhluk datang: semua lari ke belakang Sang Penjaga
   if(serang&&o.st!=='lari'&&o.st!=='takut'&&o.st!=='pulang'){if(o.st==='cari')o.sisa++;o.b=null;o.st='lari';o.t=0;o.jd=rnd(0,.7);const k=o.tp;o.hx=24+(k%6)*30;o.hy=1190+(k/6|0)*36+(k%2)*14;o.rx=o.x;o.ry=o.y}
   if(o.st==='lari'||o.st==='balik'){const X=o.st==='lari'?o.hx:o.tx,Y=o.st==='lari'?o.hy:TP[o.tp][1],dx=X-o.x,dy=Y-o.y,D=Math.hypot(dx,dy),v=o.h*(o.st==='lari'?2.5:1.5)*dt;o.f+=dt*(o.st==='lari'?20:12);if(o.t<(o.jd||0))continue;if(Math.abs(dx)>3)o.bal=dx>0?1:-1;if(D<=v){o.x=X;o.y=Y;o.jd=0;o.st=o.st==='lari'?'takut':'diam';o.t=0;if(o.st==='takut')o.bal=1;else o.bal=o.x<560?1:-1}else{o.x+=dx/D*v;o.y+=dy/D*v;if(o.st==='lari'&&Math.random()<dt*7)add({x:o.x,y:o.y,vy:rnd(-50,-10),vx:rnd(-20,20),l:.7,s:2,c:'190,170,140'})}continue}
   if(o.st==='takut'){if(!serang){o.st='balik';o.t=0;o.jd=rnd(0,.8)}continue}o.f+=dt*(o.st==='jalan'||o.st==='pulang'?11:o.st==='dapat'||o.st==='senang'?9:o.st==='cari'?6:3.2);
   if(o.st==='jalan'||o.st==='pulang'){const d=o.tx-o.x,v=o.h*1.05*dt;o.bal=d>0?1:-1;if(Math.abs(d)<=v){o.x=o.tx;if(o.st==='pulang'){o.e.remove();O.splice(i,1);continue}o.st='diam';o.t=0;o.bal=o.x<560?1:-1}else o.x+=Math.sign(d)*v;if(o.st==='jalan'&&Math.random()<dt*2.2)noise(500,200,.05,.05)}
   else if(o.st==='senang'){if(o.t>2.6){o.st='diam';o.t=0}}
   else if(o.st==='diam'){if(o.alB&&!sibuk&&o.t>.2){o.al=o.alB;o.alB=0;o.alT=T;o.st='senang';o.t=0;[523,784,1046].forEach((f,i)=>setTimeout(()=>tone(f,f,.35,.13),i*80));for(let i=0;i<24;i++)add({x:o.x,y:o.y-o.h*.6,vx:rnd(-160,160),vy:rnd(-230,-40),g:200,l:rnd(.6,1.3),s:pick([1,2]),c:'255,225,140',w:rnd(0,6)})}else if(o.lvB&&!sibuk&&!serang&&o.t>.3){o.lv=o.lvB;o.lvB=0;o.lvT=T;o.st='senang';o.t=0;pesta(o)}else if(o.sisa&&o.t>.5&&!serang){o.sisa--;o.st='cari';o.t=0;o.tik=0;o.b=o.pk!=null?C.TEMUAN[o.pk]:undi();o.pk=null;o.lama=(o.b.t>=3?4.6:3.4)*C.ALAT[o.al].cepat*(mabuk()?.6:1)}else if(!o.sisa&&(T-o.akt>(o.contoh?26:C.PULANG_DETIK)))pulang(o)}
   else if(o.st==='cari'){o.tik-=dt;const u=o.t/o.lama;if(o.tik<=0){o.tik=lerp(.42,.09,u);tone(420+u*520,380+u*500,.05,.05)}
    if(Math.random()<dt*26)add({x:o.x+rnd(-46,46),y:o.y+rnd(-6,6),vy:rnd(-60,-20),vx:rnd(-12,12),l:rnd(.6,1.3),s:pick([1,2]),c:C.TINGKAT[o.b.t>=3&&u>.62?o.b.t:1].c,w:rnd(0,6)});
    if(o.b.t>=3&&u>.55&&!sibuk&&!mabuk())API.fokus=o;if(Math.random()<dt*16)add({x:o.x-o.bal*-1*o.h*.30,y:o.y-4,vy:rnd(-190,-90),vx:rnd(-70,70),g:420,l:rnd(.4,.8),s:pick([1,2,2]),c:'120,84,52',n:1});
    if(o.t>=o.lama){o.st=o.b.t?'dapat':'kosong';o.t=0;hasil(o)}}
   else if(o.st==='dapat'||o.st==='kosong'){if(o.b.t>=3&&!sibuk&&!mabuk()&&o.t<3.4)API.fokus=o;if(o.t>(o.st==='kosong'?2:o.b.t>=3?4.6:3)){o.st='diam';o.t=0;o.b=null;o.akt=T}}}
  if(kartuS>0&&(kartuS-=dt)<=0)kartu.classList.add('off')},
 gambar(dt,tampak,hal){lap.style.opacity=tampak;if(tampak<.02)return;const T=x.T();g.save();g.globalAlpha=tampak;
  for(const o of[...O].sort((a,b)=>a.y-b.y)){const L=o.jr?C.JUARA[o.jr-1]:o.lv?C.LEVEL[o.lv-1]:null,takut=o.st==='lari'||o.st==='takut',kc=(o.kc=lerp(o.kc??1,takut?.74:1,1-Math.exp(-dt*4))),h=o.h*UK*kc*(L?1+(L.besar-1)*(takut?.3:1):1)*(1+.25*Math.max(0,1-(T-o.lvT)/1.2)),w=h*F[0]/F[1],bar=o.st==='senang'?3:o.st==='jalan'||o.st==='pulang'||o.st==='lari'||o.st==='balik'?0:o.st==='cari'?2:o.st==='dapat'?3:1,fr=(o.f|0)%8,im=GB[o.v],a=hal(o),wr=o.b&&(o.st==='dapat'||o.st==='cari'&&o.b.t>=3&&o.t/o.lama>.62)?C.TINGKAT[o.b.t].c:o.st==='cari'?'255,200,120':o.aura>T?'255,210,90':null;
   ruang(()=>{g.globalAlpha=tampak*a;const sh=g.createRadialGradient(0,0,2,0,0,w*.5);sh.addColorStop(0,'rgba(0,0,0,.55)');sh.addColorStop(1,'rgba(0,0,0,0)');g.translate(o.x+(o.st==='takut'?Math.sin(T*47+o.v)*1.6:0),o.y);g.save();g.scale(1,.28);g.fillStyle=sh;g.beginPath();g.arc(0,0,w*.5,0,7);g.fill();
     if(wr){g.globalCompositeOperation='lighter';for(let i=0;i<2;i++){const r=w*(.42+.28*((T*.9+i*.5)%1));g.strokeStyle=`rgba(${wr},${.8*(1-(T*.9+i*.5)%1)})`;g.lineWidth=4;g.beginPath();g.arc(0,0,r,0,7);g.stroke()}}g.restore();
     if(wr){g.globalCompositeOperation='lighter';const k=o.st==='dapat'?1:.35,G=g.createLinearGradient(0,0,0,-h*2.1);G.addColorStop(0,`rgba(${wr},${.42*k})`);G.addColorStop(1,`rgba(${wr},0)`);g.fillStyle=G;g.fillRect(-w*.36,-h*2.1,w*.72,h*2.1);g.globalCompositeOperation='source-over'}
     const nyala=(X,Y,b,t,ph,al)=>{if(takut)al*=.55;const n=((T*13+ph)|0)%12;g.globalAlpha=tampak*a*al;g.drawImage(AP,n*140,(L.api)*200,140,200,X-b/2,Y-t*.97,b,t)};
     if(L&&AP.naturalWidth){const u=o.jr?5-o.jr:o.lv;g.globalCompositeOperation='lighter';const G=g.createRadialGradient(0,-h*.5,0,0,-h*.5,h*(.55+.1*u));G.addColorStop(0,`rgba(${L.c},${.22+.07*u})`);G.addColorStop(1,`rgba(${L.c},0)`);g.globalAlpha=tampak*a;g.fillStyle=G;g.fillRect(-h*1.1,-h*1.6,h*2.2,h*2.2);g.globalCompositeOperation='source-over';
      nyala(-w*.22,4,w*(.62+.1*u),h*(.72+.17*u),o.v*2,.85);nyala(w*.24,4,w*(.60+.1*u),h*(.66+.17*u),o.v*2+5,.85);if(u>1)nyala(0,2,w*(.8+.1*u),h*(.95+.17*u),o.v*2+8,.9);
      if(u>=3&&!takut){g.save();g.translate(0,-h*.72);g.globalCompositeOperation='lighter';g.strokeStyle=`rgba(${L.c},.95)`;g.lineWidth=3;g.globalAlpha=tampak*a*.9;const R=h*.46;g.rotate(T*.6);g.beginPath();g.arc(0,0,R,0,7);g.stroke();g.setLineDash([R*.22,R*.13]);g.lineWidth=7;g.beginPath();g.arc(0,0,R*.86,0,7);g.stroke();g.rotate(-T*1.5);g.setLineDash([R*.05,R*.24]);g.lineWidth=12;g.beginPath();g.arc(0,0,R*1.12,0,7);g.stroke();g.setLineDash([]);g.restore()}
      if(Math.random()<dt*(4+5*u))add({x:o.x+rnd(-w*.4,w*.4),y:o.y-rnd(0,h*.7),vy:rnd(-140,-50),vx:rnd(-20,20),l:rnd(.6,1.5),s:pick([1,2]),c:L.c,w:rnd(0,6)});g.globalAlpha=tampak*a}
     g.save();g.scale(-o.bal,1);im.complete&&im.naturalWidth&&g.drawImage(im,fr*F[0],bar*F[1],F[0],F[1],-w*.5,-h*.935,w,h);
      if(AL.naturalWidth&&(o.st==='cari'||o.st==='diam'||T-o.alT<3)){const gali=o.st==='cari',s=h*(gali?.62:.44)*(1+.9*Math.max(0,1-(T-o.alT)/1.6)),z=Math.sin(T*(gali?13:2)+o.v);g.save();if(T-o.alT<2.6)g.translate(0,-h*1.15);else if(gali)g.translate(-w*.40,-h*.20+z*h*.05);else g.translate(-w*.34,-h*.40);g.rotate(gali?.35+z*.32:T-o.alT<2.6?z*.3:.38);g.drawImage(AL,o.al*230,0,230,230,-s/2,-s/2,s,s);g.restore()}
      g.restore();
     if(L&&L.sayap&&AP.naturalWidth&&!takut)for(const k of[-1,1])for(let i=0;i<3;i++){g.save();g.translate(k*w*.16,-h*.50);g.rotate(k*(.75+i*.42+.10*Math.sin(T*3.2+i)));g.globalAlpha=tampak*a*.0;nyala(0,0,w*.40*L.sayap,h*(.92-.16*i)*L.sayap,i*4+(k>0?2:0),.92);g.restore()}
     if(L&&AP.naturalWidth){nyala(-w*.3,6,w*.42,h*.30,3,.75);nyala(w*.3,6,w*.42,h*.30,9,.75);if(o.lv>3&&!o.jr)for(let k=0;k<3;k++){const z=T*2.1+k*2.094,b=Math.sin(z);nyala(Math.cos(z)*w*.62,-h*.42+b*h*.10,w*.26,h*.28,k*4,b>0?1:.45)}g.globalAlpha=tampak*a}
     if(o.id===raja&&BD.naturalWidth){const s=h*.36;g.drawImage(BD,4*230,230,230,230,-s/2,-h*1.13-s*.5+Math.sin(T*2.4)*3,s,s)}
     if(o.st==='dapat'||o.st==='kosong'){const p=ez(o.t/.45),pl=1+.35*Math.max(0,1-o.t/.35),s=h*(o.b.t>=3?.95:.66)*p*pl,by=-h*1.02-s*.35-Math.sin(T*3)*3,ot=cl((o.st==='kosong'?2:o.b.t>=3?4.6:3)-o.t,0,.4)/.4;g.globalAlpha=tampak*a*ot;if(o.b.t){const G=g.createRadialGradient(0,by,0,0,by,s*.8);G.addColorStop(0,`rgba(${C.TINGKAT[o.b.t].c},.75)`);G.addColorStop(1,`rgba(${C.TINGKAT[o.b.t].c},0)`);g.globalCompositeOperation='lighter';g.fillStyle=G;g.fillRect(-s,by-s,s*2,s*2);g.globalCompositeOperation='source-over'}
      const k=C.TEMUAN.indexOf(o.b),q=230;g.translate(0,by);g.rotate(Math.sin(T*2.2)*.12);BD.complete&&BD.naturalWidth&&g.drawImage(BD,k%7*q,(k/7|0)*q,q,q,-s/2,-s/2,s,s)}});
   const l0=px(o.x)*Z,lx=cl(l0,66,1014),ang=o.b&&(o.st==='dapat'||o.st==='kosong'),ly=py(o.y-h*(ang?1.02+(o.b.t>=3?1.3:.95):o.id===raja?1.38:1.0))*Z,z=cl(o.h*UK/150,.74,1.15);o.e.style.transform=`translate(${lx.toFixed(1)}px,${ly.toFixed(1)}px) translate(-50%,-100%) scale(${z})`;o.e.style.opacity=ang&&o.b.t>=3&&!o.contoh||o.st==='takut'||l0<10||l0>1070?0:a;
   const s=ang?(o.b.t?C.TINGKAT[o.b.t].j+' · '+persen(o.b):'YAH, KOSONG'):o.st==='cari'?(o.b.t>=3&&o.t/o.lama>.62?'ADA SESUATU!':'mencari'+'.'.repeat(1+(T*3|0)%3)):o.st==='lari'||o.st==='takut'?'!!!':T-o.alT<4?'DAPAT '+C.ALAT[o.al].n+'!':T-o.lvT<5?'NAIK: '+L.n+'!':o.plT>T?o.pl:o.contoh?'':o.sisa?C.ALAT[o.al].n+' ×'+o.sisa:C.ALAT[o.al].n;
   if(!o.contoh&&(o.hq=(o.hq||0)-1)<0){o.hq=20;const q=SK.get(o.id),A0=C.ALAT[o.al],A1=C.ALAT[o.al+1];o.e.children[2].firstChild.style.width=(A1?cl(((q&&q.e||0)-A0.e)/(A1.e-A0.e))*100:100)+'%'}if(o.s!==s){o.s=s;o.e.children[1].textContent=s;o.e.style.setProperty('--w',L&&!o.b?`rgb(${L.c})`:ang||o.b&&o.b.t>=3?`rgb(${C.TINGKAT[o.b.t].c})`:'#e9dcc0')}}
  TB.gambar(tampak);g.restore()}};
function pesta(o){const c=C.LEVEL[o.lv-1].c;tone(90,40,1.4,.45);noise(200,4200,1.3,.35);[392,523,659,784,1046].slice(0,o.lv+1).forEach((f,i)=>setTimeout(()=>{tone(f,f,.7,.13);tone(f*1.5,f*1.5,.5,.05)},i*95));for(let i=0;i<30+o.lv*22;i++){const a=rnd(0,6.28),v=rnd(80,230+o.lv*70);add({x:o.x,y:o.y-o.h*.5,vx:Math.cos(a)*v,vy:Math.sin(a)*v-90,g:150,l:rnd(.7,1.8),s:pick([1,2,3]),c})}}
// ---- suara temuan: lapis bahan benda + lapis tingkat (makin langka makin megah) ----
const AU=x.A;let gema=null;if(AU){try{const c=AU.createConvolver(),n=AU.sampleRate*2.6|0,b=AU.createBuffer(2,n,AU.sampleRate);for(let k=0;k<2;k++){const d=b.getChannelData(k);for(let i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/n,2.8)}c.buffer=b;const w=AU.createGain();w.gain.value=.5;c.connect(w).connect(x.vol);gema=c}catch(e){}}
let GK=1;function nd(f,t0,d,v,{ty='sine',ke=f,at=.004,lp=0,g=1}={}){if(!AU||AU.state!=='running')return;v*=GK;const t=AU.currentTime+t0,o=AU.createOscillator(),e=AU.createGain();o.type=ty;o.frequency.setValueAtTime(f,t);if(ke!==f)o.frequency.exponentialRampToValueAtTime(ke,t+d);e.gain.setValueAtTime(.0001,t);e.gain.exponentialRampToValueAtTime(v,t+at);e.gain.exponentialRampToValueAtTime(.0001,t+Math.max(d,at+.02));let u=o;if(lp){const q=AU.createBiquadFilter();q.type='lowpass';q.frequency.setValueAtTime(lp*.3,t);q.frequency.exponentialRampToValueAtTime(lp,t+at+.05);q.frequency.exponentialRampToValueAtTime(lp*.25,t+d);o.connect(q);u=q}u.connect(e);e.connect(x.vol);if(g&&gema)e.connect(gema);o.start(t);o.stop(t+Math.max(d,at+.02)+.05)}
const nt=(t,...a)=>setTimeout(()=>noise(...a),t*1000),bel=(f,t,d,v)=>[[1,1],[2.01,.55],[2.76,.42],[5.4,.22],[8.9,.1]].forEach(([k,q])=>nd(f*k,t,d/Math.sqrt(k),v*q));
const BAHAN=[()=>{nd(210,0,.09,.22,{ty:'triangle',ke:120,g:0});nt(.05,900,300,.12,.2)},                       // ranting
 ()=>{nd(1975,0,.10,.12,{ty:'square',lp:6000});nd(2637,.09,.5,.12,{ty:'square',lp:6000})},                    // koin
 ()=>{for(let i=0;i<5;i++)bel(rnd(2300,3900),i*.055,.22,.05)},                                                // kunci
 ()=>{nd(620,0,.25,.16,{ty:'triangle',ke:560});bel(1240,.02,.35,.06)},                                        // guci
 ()=>{nt(0,1200,7000,.35,.35,'highpass');bel(1480,.16,1.6,.09)},                                              // keris
 ()=>{for(let i=0;i<4;i++)nd(190-i*14,i*.13,.12,.20,{ty:'sawtooth',lp:900,ke:140-i*12})},                    // topeng
 ()=>{for(let i=0;i<9;i++)nd(1400+i*260+rnd(-40,40),i*.045,.7,.035)},                                         // cermin
 ()=>{bel(660,0,1.8,.16);bel(660,.42,1.6,.09)},                                                               // lonceng
 ()=>{nd(95,0,.3,.4,{ke:50});nt(.12,2600,900,.28,.22);nt(.34,3000,1100,.24,.16)},                             // kitab
 ()=>{[784,988,1175,1568].forEach((f,i)=>{nd(f,i*.09,2.2,.07,{at:.05});nd(f*1.005,i*.09,2.2,.05,{at:.05})})},// batu bulan
 ()=>{nd(70,0,1.5,.42,{ty:'sawtooth',lp:520,ke:44,at:.12});nt(.1,220,900,1.3,.4,'lowpass')},                  // sisik naga
 ()=>{[[392,0],[523,.16],[659,.32],[784,.48]].forEach(([f,t])=>{nd(f,t,.55,.11,{ty:'sawtooth',lp:3200,at:.02});nd(f*1.5,t,.5,.05,{ty:'sawtooth',lp:2600,at:.02})})}, // mahkota
 ()=>{for(let i=0;i<3;i++){nd(62,i*.62,.22,.6,{ke:38,g:0});nd(56,i*.62+.17,.2,.45,{ke:34,g:0})}}];             // mata
const DERAJAT=[()=>nd(330,.05,.5,.13,{ty:'triangle',ke:165}),
 ()=>[659,880].forEach((f,i)=>nd(f,.10+i*.10,.35,.10,{ty:'triangle'})),
 ()=>[523,659,784,988,1319].forEach((f,i)=>{nd(f,.08+i*.06,.9,.09,{ty:'triangle'});nd(f*2,.08+i*.06,.5,.03)}),
 ()=>{bel(110,.05,3.4,.34);[[220,.25],[262,.25],[330,.25],[440,.7]].forEach(([f,t])=>{nd(f,t,2.4,.07,{ty:'sawtooth',lp:1500,at:.35});nd(f*1.006,t,2.4,.06,{ty:'sawtooth',lp:1400,at:.35})})},
 ()=>{[0,.18].forEach(t=>nd(110,t,.35,.5,{ke:45}));[392,494,587,784,988,1175,1568].forEach((f,i)=>nd(f,.12+i*.07,1.2,.08,{ty:'triangle'}));bel(98,.62,3.4,.32);[[196,0],[294,0],[392,.1],[494,.2]].forEach(([f,t])=>{nd(f,.62+t,2.4,.08,{ty:'sawtooth',lp:2200,at:.12});nd(f*1.006,.62+t,2.4,.06,{ty:'sawtooth',lp:2000,at:.12})})},
 ()=>{[0,.22,.44].forEach((t,i)=>nd(95+i*8,t,.45,.6,{ke:38,g:1}));nt(.1,250,6000,1.1,.35);[[147,0],[220,0],[294,0],[370,0],[440,.12],[587,.24]].forEach(([f,t])=>{nd(f,.72+t,2.6,.10,{ty:'sawtooth',lp:3000,at:.04});nd(f*1.007,.72+t,2.6,.07,{ty:'sawtooth',lp:2600,at:.04})});bel(73,.70,3.8,.4)},
 ()=>{nt(0,200,9000,1.5,.45);nd(55,0,1.6,.5,{ty:'sawtooth',lp:700,ke:220,at:1.3});const t=1.65;nd(48,t,3.4,.8,{ke:27});bel(55,t,4.5,.45);[277,349,415,554,698,831,1109].forEach((f,i)=>{nd(f,t+i*.07,3.8,.09,{ty:'sawtooth',lp:3600,at:.03});nd(f*1.008,t+i*.07,3.8,.06,{at:.03})});for(let i=0;i<16;i++)bel(1100+i*170+rnd(-50,50),t+.5+i*.085,1.2,.028)}];
function bunyi(k,t){const v=t>=5,K=[2.4,2.6,2.4,1.7,1.6,1.6,1.3][t],m=f=>()=>{GK=K;f();GK=1};setTimeout(m(BAHAN[k]),v?(t>5?2600:1500):0);setTimeout(m(DERAJAT[t]),v?0:130)}
API.bunyi=bunyi;
function hasil(o){const b=o.b,t=C.TINGKAT[b.t];bunyi(C.TEMUAN.indexOf(b),b.t);if(!b.t)return;
 if(b.t>=5&&x.guncang)x.guncang(b.t);for(let i=0;i<8+b.t*(b.t>=5?26:14);i++){const a=rnd(0,6.28),v=rnd(60,150+b.t*70);add({x:o.x,y:o.y-o.h*1.3,vx:Math.cos(a)*v,vy:Math.sin(a)*v-60,g:160,l:rnd(.6,1.5),s:pick([1,2,2]),c:t.c})}
 if(o.contoh)return;o.n++;const s=akun(o.id,o.who);s.s+=t.s+C.ALAT[o.al].poin;s.n++;tenaga(o.id,o.who,C.TENAGA.cari);rekor++;simpan();naik(o);
 if(b.t>=3){const k=C.TEMUAN.indexOf(b);kartu.style.setProperty('--w',`rgb(${t.c})`);$('kj').textContent=t.j;kartu.classList.toggle('puncak',b.t>=6);$('kp').textContent='Peluang '+persen(b);$('kg').style.backgroundPosition=`${-(k%7)*190}px ${-(k/7|0)*190}px`;$('kn').textContent=b.n;$('ko').textContent=huruf(o.who);$('kk').textContent=b.k;kartu.classList.remove('off');kartuS=b.t>=6?9:5.2}
 x.lapor&&x.lapor(o,b,t)}
return API};
