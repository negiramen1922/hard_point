# Shrink models/*.json: positions/UVs -> uint16 (pq/pr, uq/ur; the game restores them in dqModel), textures -> JPEG.
# Usage: python3 tools/compress-models.py models models 80 80 <comma-separated ids whose textures may drop to 768px>
# Already-compressed files pass through unchanged (no 'p'/'u' left, JPEGs are only replaced when smaller).
import json,glob,base64,io,os,sys,numpy as np
from PIL import Image
src,dst,TQ,EQ=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
SMALL=set((sys.argv[5] if len(sys.argv)>5 else '').split(','))
cur=None
os.makedirs(dst,exist_ok=True)
def b64(a):return base64.b64encode(a.tobytes()).decode()
def quant(s,n):
    a=np.frombuffer(base64.b64decode(s),'<f4')
    if a.size%n:return None
    a=a.reshape(-1,n);lo=a.min(0);hi=a.max(0);rg=np.where(hi-lo>0,hi-lo,1)
    q=np.round((a-lo)/rg*65535).clip(0,65535).astype('<u2')
    return b64(q),[float(x) for x in lo]+[float(x) for x in hi]
def jpg(s,q,key):
    im=Image.open(io.BytesIO(base64.b64decode(s.split(',',1)[1]))).convert('RGB')
    if cur in SMALL and im.size[0]>768:im=im.resize((768,768),Image.LANCZOS)
    b=io.BytesIO();im.save(b,'JPEG',quality=q,optimize=True,progressive=True,subsampling=2)
    new='data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
    return new if len(new)<len(s) else s
def walk(o):
    if isinstance(o,list):
        for v in o:walk(v)
        return
    if not isinstance(o,dict):return
    if isinstance(o.get('p'),str) and isinstance(o.get('i'),str):
        r=quant(o['p'],3)
        if r:o['pq'],o['pr']=r;del o['p']
        if isinstance(o.get('u'),str):
            r=quant(o['u'],2)
            if r:o['uq'],o['ur']=r;del o['u']
    for k,v in list(o.items()):
        if isinstance(v,str) and v.startswith('data:image'):
            o[k]=jpg(v,EQ if k=='em' else TQ,k)
        elif isinstance(v,(dict,list)):walk(v)
tot0=tot1=0
for f in sorted(glob.glob(src+'/*.json')):
    cur=os.path.basename(f)[:-5];raw=open(f).read();d=json.loads(raw);walk(d);out=json.dumps(d,separators=(',',':'))
    open(os.path.join(dst,os.path.basename(f)),'w').write(out);tot0+=len(raw);tot1+=len(out)
print('before %.1fMB after %.1fMB'%(tot0/1e6,tot1/1e6))
