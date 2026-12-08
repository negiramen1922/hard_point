# Write the content hash of every model (models/*.json) and ground texture (tex/*.jpg) into index.html (the line `const AH={...};`).
# The game asks for models/<id>.json?v=<hash>, so a file is downloaded again only when its content changed (not on every BUILD).
# Run it after adding or changing any file in models/ or tex/:  python3 tools/asset-hash.py
import hashlib,glob,os,re,json
H={}
for f in sorted(glob.glob('models/*.json'))+sorted(glob.glob('tex/*.jpg')):
    n=os.path.basename(f);
    if n.startswith('_'):continue
    k=n[:-5] if f.startswith('models/') else 'tex/'+n[:-4]
    H[k]=hashlib.md5(open(f,'rb').read()).hexdigest()[:8]
s=open('index.html').read();new='const AH='+json.dumps(H,separators=(',',':'))+';'
s2,n=re.subn(r'const AH=\{[^}]*\};',lambda m:new,s,count=1)
assert n==1,'const AH={...}; not found in index.html'
open('index.html','w').write(s2);print(len(H),'files hashed')
