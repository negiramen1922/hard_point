# Split a two-legged drive (one mesh from glb2model.py) into pelvis + thigh/shin per side, each stored around its pivot.
# Usage: python3 tools/split-legs.py <in.json> <out.json> hipY hipZ kneeY kneeZ legX pelvisHalfX [frontZ frontKneeCutY]
#   triangles with |x| < pelvisHalfX (centre) -> 'pel' (pivot 0,hipY,hipZ); others -> 't'/'k' + 'R' (x>0) or 'L'
#   thigh if centre y > kneeY (or > frontKneeCutY where z > frontZ, so the knee cap stays on the shin)
# Writes yh/yk/zh/zk/lx/ymin so the game can rebuild the pivots.
import json,base64,sys,numpy as np
a=sys.argv;d=json.load(open(a[1]));yh,zh,yk,zk,lx,px=map(float,a[3:9]);fz=float(a[9]) if len(a)>9 else 9;fy=float(a[10]) if len(a)>10 else yk
q=d['parts']['body'];P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3);U=np.frombuffer(base64.b64decode(q['u']),'<f4').reshape(-1,2)
I=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').reshape(-1,3);C=P[I].mean(1)
grp=np.empty(len(I),object)
for n,c in enumerate(C):
    if abs(c[0])<px:grp[n]='pel';continue
    sd='R' if c[0]>0 else 'L';th=c[1]>(fy if c[2]>fz else yk);grp[n]=('t' if th else 'k')+sd
e=lambda x:base64.b64encode(np.ascontiguousarray(x).tobytes()).decode()
parts={}
for g in ['pel','tR','kR','tL','kL']:
    T=I[grp==g];vs=np.unique(T);remap=np.full(len(P),-1);remap[vs]=np.arange(len(vs))
    sx=0 if g=='pel' else (lx if g[1]=='R' else -lx);o=[sx,yh,zh] if g[0] in 'pt' else [sx,yk,zk]
    parts[g]={'p':e((P[vs]-np.array(o,'<f4')).astype('<f4')),'u':e(U[vs]),'i':e(remap[T].astype('<u2')),'o':o}
    print(g,len(T),'tris')
json.dump({'parts':parts,'tex':d['tex'],'yh':yh,'zh':zh,'yk':yk,'zk':zk,'lx':lx,'ymin':float(P[:,1].min()),'ytop':float(P[:,1].max()),'bmin':d['bmin'],'bmax':d['bmax']},open(a[2],'w'))
