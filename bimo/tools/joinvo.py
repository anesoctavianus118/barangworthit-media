import json,re,base64,sys
out=sys.argv[1]; s=''
for f in sys.argv[2:]:
    t=json.load(open(f))[0]['text']; m=re.match(r'"([A-Za-z0-9+/=]+)"',t); s+=m.group(1)
open(out,'wb').write(base64.b64decode(s)); print(len(s))
