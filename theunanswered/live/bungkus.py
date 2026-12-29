# satukan mesin + app + gambar jadi satu app.js untuk PC LIVE (jalan dengan jembatan versi mana pun)
import base64,json,re,sys,os,shutil
o=sys.argv[1]; os.makedirs(o,exist_ok=True); s='overlay/'
m=open(s+'mesin.js').read(); a=open(s+'app.js').read()
sc=re.search(r"for\(const n of\[(.*?)\]\)TX",m).group(1).replace("'",'').split(',')
n=[f for x in sc for f in(x+'.jpg',x+'_m.png')]+['badan.png','kepala.png','lengan.png','bayangan.png']
I={k:'data:image/'+('jpeg' if k.endswith('jpg') else 'png')+';base64,'+base64.b64encode(open(s+'img/'+k,'rb').read()).decode() for k in n}
open(o+'/app.js','w').write('window.IMG='+json.dumps(I)+';\n'+m+'\n'+a)
open(o+'/index.html','w').write(open(s+'index.html').read().replace('<script src="mesin.js"></script>',''))
for f in('config.js','jembatan.js','app_lama.js'): shutil.copy(s+f,o)
print(len(n),'gambar',os.path.getsize(o+'/app.js')//1024,'KB')
