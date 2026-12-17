# (2026-12-17) used for the big Ullr: Tripo grew a second head on its back. Usage: python3 tools/design/cut-box.py <glb2model json> <out> "x0,x1,y0,y1,z0,z1;..." (normalized like grid-view)
# remove triangles whose centre is inside any box (normalized coords like grid-view); args: in out "x0,x1,y0,y1,z0,z1;..."
import json,base64,sys,numpy as np
d=json.load(open(sys.argv[1]));q=d['parts']['body']
P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3);I32=q.get('i32');I=np.frombuffer(base64.b64decode(q['i']),'<u4' if I32 else '<u2').reshape(-1,3)
lo,hi=P.min(0),P.max(0);N=(P-(lo+hi)/2)/((hi-lo).max()/2);C=N[I].mean(1);kill=np.zeros(len(I),bool)
for b in sys.argv[3].split(';'):
    x0,x1,y0,y1,z0,z1=map(float,b.split(','));kill|=(C[:,0]>x0)&(C[:,0]<x1)&(C[:,1]>y0)&(C[:,1]<y1)&(C[:,2]>z0)&(C[:,2]<z1)
I=I[~kill];q['i']=base64.b64encode(I.astype('<u4' if I32 else '<u2').tobytes()).decode();print('removed',kill.sum(),'left',len(I))
json.dump(d,open(sys.argv[2],'w'))
