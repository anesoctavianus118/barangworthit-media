// Jembatan LIVE: menyajikan overlay di http://localhost:8765 dan meneruskan gift/komentar TikFinity ke overlay.
const http=require('http'),fs=require('fs'),path=require('path');
const PORT=8765,TF=process.env.TF||'ws://127.0.0.1:21213/',DIR=__dirname,LOG=path.join(DIR,'catatan-jembatan.txt');
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.png':'image/png','.jpg':'image/jpeg','.ttf':'font/ttf'};
const tamu=new Set;let ok=false,n=0;
fs.writeFileSync(LOG,'');const catat=s=>{const l=new Date().toLocaleString('sv')+' '+s;console.log(l);if(n++<400)fs.appendFileSync(LOG,l+'\r\n')};
const siar=o=>{const s='data: '+JSON.stringify(o)+'\n\n';for(const r of tamu)r.write(s)};
http.createServer((q,r)=>{
  const p=decodeURIComponent(new URL(q.url,'http://x').pathname);
  if(p==='/events'){r.writeHead(200,{'Content-Type':'text/event-stream','Cache-Control':'no-store',Connection:'keep-alive'});tamu.add(r);catat('overlay terbuka: '+String(q.headers['user-agent']).slice(0,160));r.write('data: '+JSON.stringify({event:'jembatan',ok})+'\n\n');q.on('close',()=>{tamu.delete(r);catat('overlay tertutup')});return}
  if(p==='/backsound.mp3')return suara(q,r);
  const f=p==='/'?'index.html':p.slice(1);
  if(!/^(index\.html|app\.js|app_lama\.js|mesin\.js|config\.js|suara\.js|Montserrat\.ttf|img\/[a-z0-9_]+\.(png|jpg))$/.test(f)){r.writeHead(404);return r.end()}
  fs.readFile(path.join(DIR,f),(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'Content-Type':T[path.extname(f)],'Cache-Control':'no-store'});r.end(b)});
}).on('error',e=>{catat(e.code==='EADDRINUSE'?'Jembatan sudah berjalan di jendela lain.':'Gagal: '+e.message);process.exit(1)}).listen(PORT,'127.0.0.1',()=>catat('jembatan siap: http://localhost:'+PORT));
function suara(q,r){const f=path.join(DIR,'backsound_seram.mp3');fs.stat(f,(e,st)=>{if(e){r.writeHead(404);return r.end()}const m=/bytes=(\d+)-(\d*)/.exec(q.headers.range||''),a=m?+m[1]:0,b=m&&m[2]?Math.min(+m[2],st.size-1):st.size-1;if(a>b){r.writeHead(416);return r.end()}r.writeHead(m?206:200,{'Content-Type':'audio/mpeg','Accept-Ranges':'bytes','Content-Length':b-a+1,...(m&&{'Content-Range':`bytes ${a}-${b}/${st.size}`})});fs.createReadStream(f,{start:a,end:b}).pipe(r)})}
// tes dari jauh: isi tes-gift.txt dengan nama gift (mis. Galaxy) atau "chat: semarang"
const TES=path.join(DIR,'tes-gift.txt');let tesT=0;try{tesT=fs.statSync(TES).mtimeMs}catch(e){}
setInterval(()=>fs.stat(TES,(e,st)=>{if(e||st.mtimeMs===tesT)return;tesT=st.mtimeMs;fs.readFile(TES,'utf8',(x,s)=>{if(x)return;s=s.trim().slice(0,60);const c=/^chat:/i.test(s);catat('TES: '+s+' -> '+tamu.size+' overlay');siar(c?{event:'chat',data:{nickname:'Tes',userId:'tes'+Date.now(),comment:s.slice(5)}}:{event:'gift',data:{nickname:'Tes',giftName:s,giftType:2,repeatEnd:true,repeatCount:1,diamondCount:1}})})}),1000);
setInterval(()=>{for(const r of tamu)r.write(': \n\n')},15000);
(function sambung(){const w=new WebSocket(TF);
  w.onopen=()=>{ok=true;catat('TikFinity tersambung');siar({event:'jembatan',ok})};
  w.onmessage=m=>{let d;try{d=JSON.parse(m.data)}catch(e){return}if(d.event==='gift'||d.event==='chat'){const x=d.data||{};if(d.event==='gift')catat('gift: '+(x.giftName||x.giftDetails?.giftName)+' koin '+(x.diamondCount??x.giftDetails?.diamondCount)+' tipe '+(x.giftType??x.giftDetails?.giftType)+' selesai '+x.repeatEnd);siar(d)}else if(d.event!=='like'&&d.event!=='member'&&d.event!=='roomUser')catat('event: '+d.event)};
  w.onclose=()=>{if(ok)catat('TikFinity terputus');ok=false;siar({event:'jembatan',ok});setTimeout(sambung,3000)};w.onerror=()=>{};
})();
