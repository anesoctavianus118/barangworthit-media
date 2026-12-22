import json,re,sys,base64
src,out=sys.argv[1],sys.argv[2]
d=json.load(open(src)); t=d[0]['text']
m=re.search(r'"([A-Za-z0-9+/=]+)"',t); b=m.group(1)
data=base64.b64decode(b); open(out,'wb').write(data)
print(len(b), len(data))
