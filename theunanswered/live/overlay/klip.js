// klip sinematik (video AI, jalur gratis) untuk tiap jurus; bila gagal dimuat, versi 3D yang tampil.
const F='https://files.leadconnectorhq.com/file/6b3597a98dff9dec6a442315/';
const K='https://r2.professionals.ai/org_3NdjfEGdq29Ypa43nlBCLZQ5h5s/karyawan-gen/uploads/';
export const KLIP={0:K+'1798674627707_gen-UYdSedw1SctIk75fvfK9.mp4',1:K+'1798674626516_gen-zrd3Z06MZLhaBaOK9mjB.mp4',2:K+'1798674648776_gen-rGE3rULAeARpGfqx3PUZ.mp4',3:K+'1798674850624_gen-50SYkOJr3MAgrI3PoSiL.mp4',4:K+'1798674859495_gen-M53sITb2vnrhQ95LGKZf.mp4',5:K+'1798674875257_gen-5MT1beBHSa6NquJ3JlLV.mp4'},TUAN=['1798674343994-gen-9oyouy6b57hl2nczhnmy.mp4'];
export function klip(wadah,aktif){const V={},H=[];if(!aktif)return{V,H};const mk=(u,l)=>{const v=document.createElement('video');v.src=/^http|^\./.test(u)?u:F+u;v.preload='auto';v.playsInline=true;v.muted=l;v.loop=l;v.className='vj';v.siap=()=>v.readyState>=3&&!v.error;wadah.append(v);return v};
 const L=[...TUAN.map(u=>()=>H.push(mk(u,true))),...Object.keys(KLIP).map(k=>()=>V[k]=mk(KLIP[k],false))];let i=0;const t=setInterval(()=>{if(i>=L.length)return clearInterval(t);L[i++]()},900);return{V,H}}
