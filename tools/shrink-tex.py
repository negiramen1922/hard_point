#!/usr/bin/env python3
"""Shrink the textures inside already-compressed models (models/<id>.json) to at most N px.
   python3 tools/shrink-tex.py <N> <id> [<id> ...]
   python3 tools/shrink-tex.py --em <N> <id> ...   only the glow maps ('em'): they are blurry glow, 512px is enough
   Textures already N px or smaller are left alone (so running it twice does not re-encode anything).
   Afterwards run python3 tools/asset-hash.py."""
import sys,json,base64,io,os
from PIL import Image
A=sys.argv[1:];EM=A[0]=='--em'
if EM:A=A[1:]
N=int(A[0]);tot0=tot1=0
for mid in A[1:]:
    p=f'models/{mid}.json';d=json.load(open(p));s0=os.path.getsize(p);n=0
    def fix(v):
        global n
        hd,b=v.split(',',1);im=Image.open(io.BytesIO(base64.b64decode(b)))
        if max(im.size)<=N:return v
        k=N/max(im.size);im2=im.resize((round(im.size[0]*k),round(im.size[1]*k)),Image.LANCZOS);o=io.BytesIO()
        if 'png' in hd:im2.save(o,'PNG',optimize=True)
        else:im2.convert('RGB').save(o,'JPEG',quality=82,optimize=True,progressive=True)
        n+=1;return hd+','+base64.b64encode(o.getvalue()).decode()
    def walk(o):
        if isinstance(o,dict):
            for k,v in o.items():
                if isinstance(v,str) and v.startswith('data:image'):o[k]=fix(v) if not EM or k=='em' else v
                else:walk(v)
        elif isinstance(o,list):
            for i,v in enumerate(o):
                if isinstance(v,str) and v.startswith('data:image'):o[i]=v if EM else fix(v)
                else:walk(v)
    walk(d)
    if n:json.dump(d,open(p,'w'),separators=(',',':'))
    s1=os.path.getsize(p);tot0+=s0;tot1+=s1;print(f'{mid:10s} {s0/1e6:5.2f} -> {s1/1e6:5.2f} MB ({n} tex)')
print(f'total {tot0/1e6:.1f} -> {tot1/1e6:.1f} MB')
