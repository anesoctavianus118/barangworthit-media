// bunyi permainan (sama dengan versi 2D, diambil dari cari.js): benda, tingkat, alat, gerakan
window.Bunyi=x=>{const{C,noise,rnd}=x;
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
// bentuk baru (nomor = bentuk di benda.js)
Object.assign(BAHAN,{38:()=>{nd(260,0,.08,.25,{ty:'triangle',ke:140,g:0});nt(.10,1400,500,.07,.3);nd(230,.12,.08,.2,{ty:'triangle',ke:130,g:0})},
 39:()=>{bel(930,0,.18,.10);bel(760,.11,.22,.08);nt(.02,3000,1500,.1,.12)},40:()=>{for(let i=0;i<4;i++)nd(900-i*90,i*.05,.05,.12,{ty:'square',lp:2500,g:0})},
 23:()=>{bel(1180,0,.5,.09);nd(300,.10,.12,.2,{ke:620,g:0});nt(.10,900,400,.08,.2)},24:()=>{bel(2400,0,1.1,.07);bel(3200,.10,.9,.04)},25:()=>{for(let i=0;i<6;i++)nd(i%2?1500:1900,i*.16,.03,.14,{ty:'square',lp:5000,g:0})},
 26:()=>[784,988,1175,988].forEach((f,i)=>bel(f,i*.17,.6,.06)),27:()=>{nt(0,3500,1500,.22,.2);nt(.18,2600,4200,.25,.16)},28:()=>{bel(140,0,2.8,.30);bel(147,.02,2.6,.16)},29:()=>{nd(420,0,.07,.2,{ty:'triangle',ke:260});nd(500,.16,.06,.2,{ty:'triangle',ke:280});nt(.28,2400,5000,.12,.16)},
 30:()=>{nt(0,300,1400,.9,.28,'lowpass');nt(.7,1400,300,.9,.2,'lowpass')},31:()=>{nt(0,1200,4200,.35,.2);nt(.28,4200,900,.4,.16)},32:()=>{for(let i=0;i<7;i++)nd(1100+rnd(-200,500),i*.045,.06,.09,{ty:'triangle'})},33:()=>{for(let i=0;i<6;i++)nd(rnd(500,900),i*(.06+i*.012),.04,.16,{ty:'square',lp:2200,g:0})},
 34:()=>{for(let i=0;i<5;i++)nd(i%2?620:480,i*.09,.05,.18,{ty:'square',lp:1800,g:0})},35:()=>{[523,659,831,1047].forEach((f,i)=>nd(f,i*.05,1.8,.06,{at:.2}))},36:()=>{nt(0,1800,3200,.5,.2);nd(880,.25,.35,.07,{ty:'square',lp:2600,ke:660});nt(.5,3200,1500,.3,.14)},37:()=>{nt(0,500,2600,.22,.3);nd(180,.18,.12,.25,{ke:90,g:0})}});
// ---- bunyi gerakan ---- dibatasi supaya 30 orang tidak jadi bising
const SL={},JD={langkah:.09,lari:.06,tap:.10,masuk:.25,tiba:.12,pulang:.3,kaget:.12,angkat:.15,gali:.045};
function sfx(n,v=0,paksa){const T=x.T();if(!paksa&&T-(SL[n]??-9)<(JD[n]||0))return;SL[n]=T;const b=1+v*.06;
 ({langkah(){nd(rnd(95,125)*b,0,.06,.10,{ke:55,g:0});noise(700,300,.03,.05)},lari(){nd(rnd(130,170),0,.045,.12,{ke:70,g:0});noise(1200,500,.03,.08)},
 masuk(){noise(400,2600,.35,.12);nd(392*b,.10,.35,.08,{ty:'triangle'});nd(587*b,.22,.5,.08,{ty:'triangle'})},tiba(){nd(150,0,.10,.22,{ke:60,g:0});noise(900,300,.08,.12)},
 pulang(){nd(587*b,0,.3,.06,{ty:'triangle',ke:392});noise(2200,400,.4,.08)},kaget(){nd(620*b,0,.16,.12,{ty:'triangle',ke:1150});nd(1150*b,.12,.12,.08,{ty:'triangle',ke:900})},
 angkat(){nd(330*b,0,.28,.07,{ty:'triangle',ke:660});noise(600,1800,.2,.06)},tap(){nd(1250*b,0,.05,.07,{ke:1700,g:0})},
 alat(){[392,523,659,784,1046].forEach((f,i)=>nd(f*(1+v*.03),i*.075,.55,.12,{ty:'triangle'}));bel(1568,.40,1.4,.07);nt(.05,600,4500,.5,.14)},
 paus(){nd(95,0,3.2,.35,{ke:190,at:.6});nd(190,1.6,3,.28,{ke:82,at:.5});nd(286,2.6,2.6,.12,{ke:140,at:.6});nt(0,200,1500,3.5,.3,'lowpass');[392,523,659,784,1046,1318].forEach((f,i)=>nd(f,.3+i*.12,1.4,.09,{ty:'triangle'}))}}[n]||(()=>{}))()}
const GALI=[u=>bel(1500+u*500,0,.12,.07),u=>{bel(820+u*250,0,.14,.09);noise(2600,1200,.05,.10)},u=>{noise(1500,500,.12,.22);nd(130,0,.08,.16,{ke:70,g:0})},u=>{nd(120+u*20,0,.11,.30,{ke:48,g:0});noise(800,250,.09,.18)},u=>{bel(1050+u*300,0,.20,.11);nd(140,0,.08,.2,{ke:60,g:0})},
 u=>{nd(150+u*160,0,.20,.13,{ty:'sawtooth',lp:900,ke:230+u*200});nd(900,.04,.06,.05)},u=>{nd(1100+u*900,0,.07,.13,{ty:'square',lp:4200,g:0})},u=>{nd(170+u*170,0,.19,.15,{ty:'sawtooth',lp:1700,ke:260+u*230,g:0});noise(3000,1500,.12,.14)},
 u=>{noise(5200,300,.24,.34);nd(75,0,.35,.42,{ke:30});nd(2100,0,.05,.09,{ty:'sawtooth',lp:6000,ke:300})},u=>{nd(110+u*50,0,.30,.20,{ty:'sawtooth',lp:800,ke:62});bel(784*(1+u*.5),.03,.5,.07);noise(500,1700,.22,.18)}];
const DERAJAT=[()=>nd(330,.05,.5,.13,{ty:'triangle',ke:165}),
 ()=>[659,880].forEach((f,i)=>nd(f,.10+i*.10,.35,.10,{ty:'triangle'})),
 ()=>[523,659,784,988,1319].forEach((f,i)=>{nd(f,.08+i*.06,.9,.09,{ty:'triangle'});nd(f*2,.08+i*.06,.5,.03)}),
 ()=>{bel(110,.05,3.4,.34);[[220,.25],[262,.25],[330,.25],[440,.7]].forEach(([f,t])=>{nd(f,t,2.4,.07,{ty:'sawtooth',lp:1500,at:.35});nd(f*1.006,t,2.4,.06,{ty:'sawtooth',lp:1400,at:.35})})},
 ()=>{[0,.18].forEach(t=>nd(110,t,.35,.5,{ke:45}));[392,494,587,784,988,1175,1568].forEach((f,i)=>nd(f,.12+i*.07,1.2,.08,{ty:'triangle'}));bel(98,.62,3.4,.32);[[196,0],[294,0],[392,.1],[494,.2]].forEach(([f,t])=>{nd(f,.62+t,2.4,.08,{ty:'sawtooth',lp:2200,at:.12});nd(f*1.006,.62+t,2.4,.06,{ty:'sawtooth',lp:2000,at:.12})})},
 ()=>{[0,.22,.44].forEach((t,i)=>nd(95+i*8,t,.45,.6,{ke:38,g:1}));nt(.1,250,6000,1.1,.35);[[147,0],[220,0],[294,0],[370,0],[440,.12],[587,.24]].forEach(([f,t])=>{nd(f,.72+t,2.6,.10,{ty:'sawtooth',lp:3000,at:.04});nd(f*1.007,.72+t,2.6,.07,{ty:'sawtooth',lp:2600,at:.04})});bel(73,.70,3.8,.4)},
 ()=>{nt(0,200,9000,1.5,.45);nd(55,0,1.6,.5,{ty:'sawtooth',lp:700,ke:220,at:1.3});const t=1.65;nd(48,t,3.4,.8,{ke:27});bel(55,t,4.5,.45);[277,349,415,554,698,831,1109].forEach((f,i)=>{nd(f,t+i*.07,3.8,.09,{ty:'sawtooth',lp:3600,at:.03});nd(f*1.008,t+i*.07,3.8,.06,{at:.03})});for(let i=0;i<16;i++)bel(1100+i*170+rnd(-50,50),t+.5+i*.085,1.2,.028)}];
function bunyi(ix,t,oto){const k=C.TEMUAN[ix].b;const v=t>=5,K=[2.4,2.6,2.4,1.7,1.6,1.6,1.3][t]*(oto&&t<3?.45:1),m=f=>()=>{GK=K;f();GK=1};setTimeout(m(BAHAN[k]),v?(t>5?2600:1500):0);setTimeout(m(DERAJAT[t]),v?0:130)}


return{bunyi,sfx,gali:(i,u,k=1)=>{GK=k;GALI[i](u);GK=1},nd,bel}};
