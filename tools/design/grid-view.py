# Textured orthographic view of a model JSON (before or after compress-models.py) with a 0.1 grid in model units, to read joint and mount positions.
# Usage: python3 tools/design/grid-view.py <model.json> front|side|lside|back|top <out.png>   (side = seen from +x, z to the right)
import json,base64,io,sys,numpy as np
from PIL import Image,ImageDraw
d=json.load(open(sys.argv[1]));view=sys.argv[2];S=500
tex=np.asarray(Image.open(io.BytesIO(base64.b64decode(d['tex'].split(',')[1]))).convert('RGB'))
th,tw=tex.shape[:2]
im=Image.new('RGB',(S*2+80,S*2+80),'white');dr=ImageDraw.Draw(im)
def deq(q,k):
    if k in q:return np.frombuffer(base64.b64decode(q[k]),'<f4')
for name,q in d['parts'].items():
    if 'p' in q:P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3);U=np.frombuffer(base64.b64decode(q['u']),'<f4').reshape(-1,2)
    else:
        r=q['pr'];A=np.frombuffer(base64.b64decode(q['pq']),'<u2').reshape(-1,3)/65535;P=np.array(r[:3])+A*(np.array(r[3:])-np.array(r[:3]))
        r=q['ur'];A=np.frombuffer(base64.b64decode(q['uq']),'<u2').reshape(-1,2)/65535;U=np.array(r[:2])+A*(np.array(r[2:])-np.array(r[:2]))
    P=P+np.array(q.get('o',[0,0,0]))
    I=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').reshape(-1,3)
    if view=='front':X,Yv,Dp=P[:,0],P[:,1],P[:,2]
    elif view=='back':X,Yv,Dp=-P[:,0],P[:,1],-P[:,2]
    elif view=='side':X,Yv,Dp=P[:,2],P[:,1],P[:,0]   # from +x: z to the right
    elif view=='lside':X,Yv,Dp=-P[:,2],P[:,1],-P[:,0]
    elif view=='top':X,Yv,Dp=P[:,0],-P[:,2],P[:,1]
    order=np.argsort(Dp[I].mean(1))
    uv=U[I].mean(1)
    for t in order:
        u,v=uv[t];c=tex[int(np.clip((1-v)*th,0,th-1)),int(np.clip(u*tw,0,tw-1))]
        pts=[(40+S+X[k]*S,40+S-Yv[k]*S) for k in I[t]]
        dr.polygon(pts,fill=tuple(int(x) for x in c))
for g in np.arange(-1,1.001,.1):
    col=(255,0,0) if abs(g)<1e-6 else (0,160,255)
    w=1
    dr.line([(40+S+g*S,40),(40+S+g*S,40+2*S)],fill=col,width=w);dr.line([(40,40+S-g*S),(40+2*S,40+S-g*S)],fill=col,width=w)
    if round(g*10)%2==0:dr.text((40+S+g*S-8,22),f'{g:.1f}',fill=(0,0,0));dr.text((4,40+S-g*S-5),f'{g:.1f}',fill=(0,0,0))
im.save(sys.argv[3])
