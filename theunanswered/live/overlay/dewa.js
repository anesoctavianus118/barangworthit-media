// Jurus pamungkas: film pendek satu tembakan. Dunia (tanah, langit, asap) dihitung per piksel pada setengah resolusi, tokoh dan benda dari mesh.
import {KEPALA,D2,D3,SEL} from './derau.js?v=71';
import {T,util,alatBentuk,bahan} from './arena2.js?v=71';
const{rnd,cl,lerp,ez,TAU}=util,P=Math.PI,{abs,sin,cos,min,max,exp,hypot,pow,sqrt}=Math,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},ka=(t,K)=>{let i=0;while(i<K.length-2&&t>K[i+1][0])i++;const a=K[i],b=K[i+1],u=ss(a[0],b[0],t);return a.slice(1).map((x,j)=>lerp(x,b[j+1],u))};
export const DERAU=KEPALA+D2('n2')+D3('n3')+SEL+`float h1(float n){return fract(sin(n*127.1)*43758.5453);}float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}

float h3(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}

float fb2(vec2 p){return n2(p)*.5+n2(p*2.03+3.)*.27+n2(p*4.1+7.)*.14+n2(p*8.3+1.)*.09;}float fb3(vec3 p){return n3(p)*.52+n3(p*2.03+3.)*.27+n3(p*4.1+7.)*.14+n3(p*8.3)*.07;}
vec3 ce2(vec2 p){vec2 i=floor(p),f=fract(p);float d=9.,q=9.,id=0.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){vec2 g=vec2(x,y);vec3 z=rs2(i+g);vec2 o=g+z.xy*.8+.1-f;float r=dot(o,o);if(r<d){q=d;d=r;id=z.z;}else if(r<q)q=r;}return vec3(sqrt(d),sqrt(q)-sqrt(d),id);}
mat2 ro(float x){float c=cos(x),s=sin(x);return mat2(c,-s,s,c);}float ss(float a,float b,float x){return smoothstep(a,b,x);}
`;
// bahan enam unsur: 0 pasir 1 air 2 es 3 api 4 daun 5 batu
const UNSUR=`vec3 unsur(float el,vec2 u,float t,float r,float li,float rim){float n=n2(vec2(u.x*5.+r*31.,u.y*9.));float sh=smoothstep(.035,.0,abs(u.x-.5)*(1.+u.y));
 if(el<.5){float g=n2(vec2(u.x*70.+r*9.,u.y*160.-t*1.2));float w=.5+.5*sin(u.y*42.+u.x*9.+n*5.-t*1.5);return mix(vec3(.42,.23,.07),vec3(1.05,.70,.28),w*.45+g*.45+.1)*(li*1.15+.24)+vec3(1.,.72,.3)*(rim*.35+step(.93,g)*.8);}
 if(el<1.5){float f=n2(vec2(u.x*9.+r*7.,u.y*7.-t*3.2)),g=n2(vec2(u.x*24.,u.y*18.-t*6.));vec3 c=mix(vec3(.01,.10,.42),vec3(.05,.55,1.05),f);c+=vec3(.7,.95,1.1)*pow(g*f*1.7,3.)*1.6;return c*(li*.8+.5)+vec3(.2,.6,1.1)*rim*.9;}
 if(el<2.5){float a=abs(u.x-.5)*2.;float fc=floor(u.y*7.+a*2.5+r*3.);float q=h1(fc+r*17.);vec3 c=mix(vec3(.10,.38,.72),vec3(.62,.88,1.05),q);c=c*(li*.9+.35)+vec3(.75,1.,1.15)*(pow(a,5.)*.9+rim*.8+sh*.7);return c;}
 if(el<3.5){float f=n2(vec2(u.x*6.+r*11.,u.y*5.-t*4.)),g=n2(vec2(u.x*15.+r*3.,u.y*12.-t*8.));float h=f*.65+g*.5-abs(u.x-.5)*.75-u.y*.12+sh*.25;vec3 c=mix(vec3(.55,.03,.0),vec3(1.9,.42,.03),smoothstep(.12,.42,h));return mix(c,vec3(2.7,1.65,.45),smoothstep(.45,.78,h));}
 if(el<4.5){float v=smoothstep(.12,.0,abs(fract(u.y*7.+abs(u.x-.5)*3.)-.5));vec3 c=mix(vec3(.06,.26,.05),vec3(.34,.68,.14),n*.7+u.y*.3);c=c*(li*1.1+.30)+vec3(.35,.6,.15)*(v*.16+sh*.4+rim*.3);float b=h1(floor(u.y*6.)+r*41.);vec2 q=vec2(u.x-.5-(b-.5)*.5,fract(u.y*6.)-.5);float pe=smoothstep(.15,.11,length(q*vec2(1.,.55))*(1.+.25*sin(atan(q.y,q.x)*5.)))*step(.62,b);return mix(c,vec3(1.1,.42,.62)*(li*.8+.5),pe);}
 float c1=n2(u*vec2(6.,13.)+r*19.);float ve=pow(1.-abs(2.*n2(u*vec2(5.,8.)+r*7.)-1.),9.);return vec3(.085,.075,.11)*(.5+c1)*(li*2.+.5)+vec3(.62,.16,1.7)*ve*(1.2+.5*sin(t*3.+u.y*8.))+vec3(.4,.25,.8)*rim*.45;}
`;
const buluG=(nx,ny,k=1)=>{const g=new T.PlaneGeometry(1,1,nx,ny),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i)*2,y=p.getY(i)+.5,w=.105*k*pow(sin(P*min(1,.10+.90*pow(y,.72))),.42)*(y>.86?sqrt(max(0,1-pow((y-.86)/.14,2)))*1:1)*(y<.08?.45+y*7:1);p.setXYZ(i,x*w,y,-.05*x*x*w*3-.10*y*y)}g.computeVertexNormals();return g};
/* ---------- kerangka film ---------- */
export function dewa(D){const R=D.R,PO=D.PO,W=new T.Scene,cam=new T.PerspectiveCamera(46,9/16,.05,400);W.environment=D.S.environment;W.environmentIntensity=.35;
 const hemi=new T.HemisphereLight('#8fa6e0','#2a2018',1.1),sun=new T.DirectionalLight('#ffd9b0',2.2),tepi=new T.DirectionalLight('#9fc0ff',1.6),dada=new T.PointLight('#fff',0,14,1.5);sun.position.set(-5,8,6);tepi.position.set(4,5,-8);W.add(hemi,sun,tepi,dada);
 const RT=new T.WebGLRenderTarget(540,960,{type:T.HalfFloatType,depthBuffer:false}),EC=new T.Camera,ES=new T.Scene,EQ=new T.Mesh(new T.PlaneGeometry(2,2));EQ.frustumCulled=false;ES.add(EQ);
 const latar=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{m:{value:RT.texture}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,1.,1.);}',fragmentShader:'varying vec2 u;uniform sampler2D m;void main(){gl_FragColor=vec4(texture2D(m,u).rgb,1.);}'}));latar.frustumCulled=false;latar.renderOrder=-99;W.add(latar);
 const KU={cp:{value:new T.Vector3},cr:{value:new T.Matrix3},tf:{value:1},t:{value:0},T:{value:0}};
 const dunia=(fs,U={})=>new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{...KU,...U},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 u;uniform vec3 cp;uniform mat3 cr;uniform float tf,t,T;'+DERAU+fs});
 const FILM=[];let X=null,g=0,skl=.5,rt=.016,nk=0;
 const api={W,cam,D,hemi,sun,tepi,dada,KU,dunia,guncang(v){g=max(g,v)}};
 const lukis=()=>{cam.updateMatrixWorld();KU.cp.value.copy(cam.position);KU.cr.value.setFromMatrix4(cam.matrixWorld);KU.tf.value=Math.tan(cam.fov*P/360);const w=max(180,R.domElement.width*skl|0),h=max(320,R.domElement.height*skl|0);if(RT.width!==w)RT.setSize(w,h);EQ.material=X.f.env;const s=R.getRenderTarget();R.setRenderTarget(RT);R.render(ES,EC);R.setRenderTarget(s);PO.gambar(W,cam)};
 return{FILM,get ada(){return X},tambah(b){FILM.push({buat:b})},
  // disiapkan pelan-pelan sesudah halaman jalan supaya LIVE tidak tersendat
  async siapkan(i){const F=FILM[i];if(F.f||F.p)return;F.p=1;const G=new T.Group;W.add(G);G.visible=true;const f=F.buat({...api,G});f.G=G;EQ.material=f.env;try{const s0=R.getRenderTarget();R.setRenderTarget(RT);const a=R.compileAsync(ES,EC);R.setRenderTarget(PO.A);const b=R.compileAsync(W,cam);R.setRenderTarget(s0);await a;await b;const X0=X;if(!X0){X={f};const s=R.getRenderTarget(),k=new T.WebGLRenderTarget(16,16,{type:T.HalfFloatType});for(const o of FILM)if(o.f)o.f.G.visible=false;R.setRenderTarget(k);R.render(ES,EC);R.render(W,cam);R.setRenderTarget(s);k.dispose();X=null}}catch(e){console.error(e);X=null}G.visible=false;F.f=f},
  siap:i=>!!(FILM[i]&&FILM[i].f),
  mulai(i,o){const f=FILM[i].f;X={i,f,o,t:0,r:o.P.r,induk:o.P.r.parent,s:o.P.r.scale.x,p:o.P.r.position.clone(),ry:o.P.r.rotation.y};W.add(X.r);X.r.visible=true;X.r.scale.setScalar(1);f.G.visible=true;g=0;f.mulai&&f.mulai(X)},
  langkah(t,dt){if(!X)return false;X.t+=dt;rt+=(dt-rt)*.06;if(rt>.036&&(nk+=dt)>.7&&skl>.27){skl*=.8;nk=0}else if(rt<=.036)nk=0;KU.t.value=t%200;KU.T.value=X.t;g*=exp(-dt*5);X.f.langkah(X,X.t,dt,t);const q=g+(X.g||0);cam.position.x+=sin(t*47)*q;cam.position.y+=cos(t*53)*q;cam.rotateZ(sin(t*39)*q*.12);cam.updateProjectionMatrix();if(X.t>=X.f.lama){this.selesai();return false}return true},
  gambar:lukis,
  selesai(){if(!X)return;const{r,induk,s,p,f}=X;f.G.visible=false;f.selesai&&f.selesai(X);(induk||D.S).add(r);r.scale.setScalar(s);r.position.copy(p);r.rotation.set(0,X.ry,0);X=null}}}
/* pose tokoh: ry arah, condong, tangan kiri/kanan [x,z], kaki, kepala */
export function pose(P_,{x=0,y=0,z=0,ry=0,rx=0,rz=0,L=[0,-.1],K=[0,.1],kaki=0,jongkok=0,kep=0,bd=0}){const r=P_.r;r.rotation.order='YXZ';r.position.set(x,y,z);r.rotation.set(rx,ry,rz);P_.b.rotation.x=bd;P_.b.position.y=P_.HP-jongkok*.26;P_.ln[0].rotation.set(L[0],0,L[1]);P_.ln[1].rotation.set(K[0],0,K[1]);P_.k.rotation.x=kep;P_.kk[0].position.z=kaki*.18;P_.kk[1].position.z=-kaki*.18;P_.kk[0].rotation.x=-kaki*.5;P_.kk[1].rotation.x=kaki*.7;P_.jb&&(P_.jb.rotation.x=max(.03,.12+.2*abs(kaki)-bd*.6));P_.by.visible=false;P_.aura.material.opacity=0;P_.lk.material.opacity=0;P_.lb.visible=false;P_.seru.visible=false;P_.bn.visible=P_.tg.visible=false}
export{UNSUR,buluG,ka,ss};
