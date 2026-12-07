# Split a jet-lift drive (Dragonfly v2; one mesh from glb2model.py) into the hull ('body') and four engine pods ('e0'..'e3'),
# each pod stored around its own centre (x/z centre of its box, pivot height pivY), so the game can tilt it on its axle.
# Usage: python3 tools/split-jets.py <in.json> <out.json> <xcut> <pivY>
#   triangles whose centre has |x| > xcut are engine pods; the quadrant (sign x, sign z) picks the pod: e0 (+x,+z), e1 (-x,+z), e2 (+x,-z), e3 (-x,-z)
# Writes noz (lowest y of the pods, the nozzle exit) and ytop (top of the model) for the game.
import json,base64,sys,numpy as np
a=sys.argv;d=json.load(open(a[1]));xc,py=float(a[3]),float(a[4])
q=d['parts']['body'];P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3);U=np.frombuffer(base64.b64decode(q['u']),'<f4').reshape(-1,2)
I=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').reshape(-1,3);C=P[I].mean(1)
grp=np.full(len(I),'body',dtype='<U4');eng=abs(C[:,0])>xc
k=np.where(C[:,0]>0,0,1)+np.where(C[:,2]>0,0,2);grp[eng]=np.char.add('e',k[eng].astype(str))
e=lambda x:base64.b64encode(np.ascontiguousarray(x).tobytes()).decode()
parts={};noz=1e9
for g in ['body','e0','e1','e2','e3']:
    T=I[grp==g];vs=np.unique(T);rm=np.full(len(P),-1);rm[vs]=np.arange(len(vs));V=P[vs]
    o=[0.,0.,0.] if g=='body' else [float((V[:,0].min()+V[:,0].max())/2),py,float((V[:,2].min()+V[:,2].max())/2)]
    if g!='body':noz=min(noz,float(V[:,1].min()))
    parts[g]={'p':e((V-np.array(o,'<f4')).astype('<f4')),'u':e(U[vs]),'i':e(rm[T].astype('<u4' if len(vs)>65535 else '<u2')),'o':o}
    if len(vs)>65535:parts[g]['i32']=1
    print(g,len(T),'tris',[round(v,3) for v in o])
json.dump({'parts':parts,'tex':d['tex'],'noz':noz,'ytop':float(P[:,1].max()),'bmin':d['bmin'],'bmax':d['bmax']},open(a[2],'w'))
