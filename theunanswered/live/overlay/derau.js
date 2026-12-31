// Derau lewat tekstur (bukan hash panjang) dan batas putaran dinamis: shader jadi pendek, sehingga Direct3D menyusunnya cepat dan layar tidak membeku.
import * as T from './pustaka/three.module.js';
const H=T.DataUtils.toHalfFloat,rng=(s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296})(20261231);
const dua=()=>{const n=256,v=new Float32Array(n*n).map(rng),d=new Uint16Array(n*n*4),g=(x,y)=>v[(y&255)*n+(x&255)];for(let y=0;y<n;y++)for(let x=0;x<n;x++)d.set([H(g(x,y)),H(g(x+1,y)),H(g(x,y+1)),H(g(x+1,y+1))],(y*n+x)*4);const t=new T.DataTexture(d,n,n,T.RGBAFormat,T.HalfFloatType);t.needsUpdate=true;return t},
 tiga=()=>{const n=32,v=new Float32Array(n*n*n).map(rng),d=new Uint16Array(n*n*n*4),g=(x,y,z)=>v[((z&31)*n+(y&31))*n+(x&31)];for(let z=0;z<n;z++)for(let y=0;y<n;y++)for(let x=0;x<n;x++)d.set([H(g(x,y,z)),H(g(x+1,y,z)),H(g(x,y+1,z)),H(g(x+1,y+1,z))],((z*n+y)*n+x)*4);const t=new T.Data3DTexture(d,n,n,n);t.format=T.RGBAFormat;t.type=T.HalfFloatType;t.needsUpdate=true;return t},
 sel=()=>{const n=64,d=new Uint16Array(n*n*4);for(let i=0;i<d.length;i++)d[i]=H(rng());const t=new T.DataTexture(d,n,n,T.RGBAFormat,T.HalfFloatType);t.needsUpdate=true;return t};
const U={N2t:{value:dua()},N3t:{value:tiga()},NCt:{value:sel()},zr:{value:0}};
export const KEPALA='uniform highp sampler2D N2t;uniform highp sampler3D N3t;uniform highp sampler2D NCt;uniform int zr;\n';
export const D2=n=>`float ${n}(vec2 x){vec2 i=floor(x),f=x-i;f=f*f*(3.-2.*f);vec4 v=texelFetch(N2t,ivec2(i)&255,0);return mix(mix(v.x,v.y,f.x),mix(v.z,v.w,f.x),f.y);}`,
 D3=n=>`float ${n}(vec3 x){vec3 i=floor(x),f=x-i;f=f*f*(3.-2.*f);ivec3 k=ivec3(i);vec4 v=mix(texelFetch(N3t,k&31,0),texelFetch(N3t,(k+ivec3(0,0,1))&31,0),f.z);return mix(mix(v.x,v.y,f.x),mix(v.z,v.w,f.x),f.y);}`,
 // tiga angka acak untuk satu sel
 SEL='vec3 rs2(vec2 i){return texelFetch(NCt,ivec2(i)&63,0).xyz;}vec3 rs3(vec3 i){ivec3 k=ivec3(i);return texelFetch(NCt,ivec2(k.x+k.z*17,k.y+k.z*29)&63,0).xyz;}';
export function ringan(s){for(const k of['vertexShader','fragmentShader'])if(s[k].includes('zr;')&&!s[k].includes('texture2D('))s[k]=s[k].replace(/for\(int (\w+)=(-?\d+);\1(<=?)(\d+);/g,'for(int $1=$2;$1$3$4+zr;');if((s.vertexShader+s.fragmentShader).includes('N2t'))Object.assign(s.uniforms,U)}
T.Material.prototype.onBeforeCompile=function(s){ringan(s)};
