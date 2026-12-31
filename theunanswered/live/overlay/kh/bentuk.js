// Bentuk balok bulat ala mainan: tiap tulang digabung jadi satu mesh berwarna per titik (hemat gambar).
import * as T from '../pustaka/three.module.js';
const _c=new T.Color,_m=new T.Matrix4,_n=new T.Matrix3,_v=new T.Vector3,_e=new T.Euler,_q=new T.Quaternion,_s=new T.Vector3,_p=new T.Vector3;
const SAT=(()=>{const g=new T.BoxGeometry(2,2,2,3,3,3),p=g.attributes.position,ix=g.index.array,o=[];for(let i=0;i<ix.length;i++){const k=ix[i],f=a=>{const v=p.getX?[p.getX(k),p.getY(k),p.getZ(k)][a]:0;return Math.abs(v)>.99?Math.sign(v)*2:Math.sign(v)};o.push([f(0),f(1),f(2)])}return o})();
// f: 2 = ujung (ikut membulat), 1 = tepi bagian rata
export function geoKotak(w,h,d,r,tx=1,tz=1){r=Math.min(r,w/2,h/2,d/2);const P=[],N=[];const a=w/2-r,b=h/2-r,c=d/2-r;for(const[x,y,z]of SAT){const dx=Math.abs(x)===2?Math.sign(x):0,dy=Math.abs(y)===2?Math.sign(y):0,dz=Math.abs(z)===2?Math.sign(z):0,l=Math.hypot(dx,dy,dz)||1;let X=Math.sign(x)*a+dx/l*r,Y=Math.sign(y)*b+dy/l*r,Z=Math.sign(z)*c+dz/l*r;const k=(Y/h+.5);X*=1+(tx-1)*k;Z*=1+(tz-1)*k;P.push(X,Y,Z);N.push(dx/l,dy/l,dz/l)}return{P,N}}
const dariGeo=g=>{g=g.index?g.toNonIndexed():g;g.computeVertexNormals();return{P:[...g.attributes.position.array],N:[...g.attributes.normal.array]}};
const GK={};const kerucut=(r,h,n)=>GK['c'+n+r.toFixed(3)+h.toFixed(3)]??=dariGeo(new T.ConeGeometry(r,h,n,1));const silinder=(a,b,h,n)=>GK['s'+[a,b,h,n].join()]??=dariGeo(new T.CylinderGeometry(a,b,h,n,1));const bola=(r,n)=>GK['b'+r+n]??=dariGeo(new T.IcosahedronGeometry(r,n));
const dalam=(g,h)=>h;
// bahan bersama
const rim=s=>{s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`{float f=pow(1.-max(0.,dot(normalize(vViewPosition),normal)),3.);outgoingLight+=diffuseColor.rgb*f*uRim*.9+uRim*f*.10;}
#include <opaque_fragment>`).replace('void main() {','uniform vec3 uRim;void main() {');s.uniforms.uRim=RIM};
export const RIM={value:new T.Color(.7,.75,1.1)};
export const BAHAN=new T.MeshStandardMaterial({vertexColors:true,roughness:.52,metalness:0});BAHAN.onBeforeCompile=rim;
export const LOGAM=new T.MeshStandardMaterial({vertexColors:true,roughness:.26,metalness:.55});LOGAM.onBeforeCompile=rim;
export const NYALA=new T.MeshBasicMaterial({vertexColors:true,fog:false});
export const HITAM=new T.MeshBasicMaterial({color:'#050208',fog:false});
export class Tulang{constructor(induk,x=0,y=0,z=0){this.g=new T.Group;this.g.position.set(x,y,z);this.a=[];this.k=[];this.L={b:[],l:[],n:[]};if(induk){(induk.g||induk).add(this.g);if(induk.k)induk.k.push(this)}this.g.userData.t=this}
 anak(x,y,z){return new Tulang(this,x,y,z)}
 isi(geo,x,y,z,w,o={}){_e.set(o.rx||0,o.ry||0,o.rz||0);_q.setFromEuler(_e);_m.compose(_p.set(x,y,z),_q,_s.set(o.sx||1,o.sy||1,o.sz||1));_n.getNormalMatrix(_m);const L=this.L[o.nyala?'n':o.logam?'l':'b'];_c.set(w);const k=o.nyala||1,w2=o.w2?new T.Color(o.w2):null,P=geo.P,N=geo.N;let y0=1e9,y1=-1e9;if(w2)for(let i=1;i<P.length;i+=3){y0=Math.min(y0,P[i]);y1=Math.max(y1,P[i])}
  for(let i=0;i<P.length;i+=3){_v.set(P[i],P[i+1],P[i+2]).applyMatrix4(_m);const n=[N[i],N[i+1],N[i+2]];let r=_c.r,g=_c.g,b=_c.b;if(w2){const u=(P[i+1]-y0)/(y1-y0||1);r+=(w2.r-r)*u;g+=(w2.g-g)*u;b+=(w2.b-b)*u}const px=_v.x,py=_v.y,pz=_v.z;_v.set(...n).applyMatrix3(_n).normalize();L.push(px,py,pz,_v.x,_v.y,_v.z,r*k,g*k,b*k)}return this}
 kotak(x,y,z,w,h,d,c,o={}){return this.isi(geoKotak(w,h,d,o.r??Math.min(w,h,d)*.18,o.tx,o.tz),x,y,z,c,o)}
 duri(x,y,z,r,h,c,o={}){return this.isi(kerucut(r,h,o.n||4),x,y,z,c,o)}
 bola(x,y,z,r,c,o={}){return this.isi(bola(r,o.n??1),x,y,z,c,o)}
 tabung(x,y,z,a,b,h,c,o={}){return this.isi(silinder(a,b,h,o.n||8),x,y,z,c,o)}
 jadi(M){for(const[k,L]of Object.entries(this.L)){if(!L.length)continue;const n=L.length/9,p=new Float32Array(n*3),q=new Float32Array(n*3),c=new Float32Array(n*3);for(let i=0;i<n;i++)for(let j=0;j<3;j++){p[i*3+j]=L[i*9+j];q[i*3+j]=L[i*9+3+j];c[i*3+j]=L[i*9+6+j]}const g=new T.BufferGeometry;g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('normal',new T.BufferAttribute(q,3));g.setAttribute('color',new T.BufferAttribute(c,3));const m=new T.Mesh(g,k==='b'?BAHAN:k==='l'?LOGAM:NYALA);m.castShadow=k!=='n';m.receiveShadow=k!=='n';m.userData.a=m.material;m.userData.n=k==='n';this.g.add(m);this.a.push(m)}this.L={b:[],l:[],n:[]};for(const t of this.k)t.jadi();return this}
 semua(f){this.a.forEach(f);this.k.forEach(t=>t.semua(f))}
 buang(){this.semua(m=>m.geometry.dispose());this.g.removeFromParent()}}
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+(b-a)*t,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},rnd=(a=0,b=1)=>a+Math.random()*(b-a),pilih=a=>a[Math.random()*a.length|0],hash=s=>{let h=2166136261;for(const c of String(s)){h^=c.codePointAt(0);h=Math.imul(h,16777619)}return h>>>0};
export const pantul=x=>{x=cl(x);return 1+2.7*Math.pow(x-1,3)+1.7*Math.pow(x-1,2)};
export{T};
