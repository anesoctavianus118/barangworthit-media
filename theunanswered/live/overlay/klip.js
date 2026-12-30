// klip sinematik (video AI, jalur gratis) untuk tiap jurus; bila gagal dimuat, versi 3D yang tampil.
const F='https://files.leadconnectorhq.com/file/6b3597a98dff9dec6a442315/';
export const KLIP={},TUAN=['1798674343994-gen-9oyouy6b57hl2nczhnmy.mp4'];
export function klip(wadah,aktif){const V={},H=[];if(!aktif)return{V,H};const mk=(u,l)=>{const v=document.createElement('video');v.src=/^http|^\./.test(u)?u:F+u;v.preload='auto';v.playsInline=true;v.muted=l;v.loop=l;v.className='vj';v.siap=()=>v.readyState>=3&&!v.error;wadah.append(v);return v};
 const L=[...TUAN.map(u=>()=>H.push(mk(u,true))),...Object.keys(KLIP).map(k=>()=>V[k]=mk(KLIP[k],false))];let i=0;const t=setInterval(()=>{if(i>=L.length)return clearInterval(t);L[i++]()},900);return{V,H}}
