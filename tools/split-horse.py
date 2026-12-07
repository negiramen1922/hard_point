# Split a four-legged drive (one mesh from glb2model.py) into body + thigh/shin per leg, each stored around its pivot.
# Usage: python3 tools/split-horse.py <in.json> <out.json> '<{"FR":[legX,hipY,hipZ,kneeY,kneeZ,zMin,zMax],...}>' [innerX=.2] [cutY=.15]
#   a triangle is a leg's if its centre has |x| > innerX on that leg's side, y < cutY and zMin < z < zMax;
#   then it is the shin ('s'+name, pivot at the knee) if y < kneeY, else the thigh ('t'+name, pivot at the hip). The rest is 'body'.
#   Names: F/B = front (+z) / back, R/L = the machine's right (-x) / left (+x).
# Writes o (pivot) per part, and ymin / ytop so the game can stand it on the ground.
import json,base64,sys,numpy as np
a=sys.argv;d=json.load(open(a[1]));L=json.loads(a[3]);ix=float(a[4]) if len(a)>4 else .2;cy=float(a[5]) if len(a)>5 else .15
q=d['parts']['body'];P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3);U=np.frombuffer(base64.b64decode(q['u']),'<f4').reshape(-1,2)
I=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').reshape(-1,3);C=P[I].mean(1)
grp=np.array(['body']*len(I),object)
for n,(lx,hy,hz,ky,kz,z0,z1) in L.items():
    m=(C[:,0]*np.sign(lx)>ix)&(C[:,1]<cy)&(C[:,2]>z0)&(C[:,2]<z1)
    grp[m&(C[:,1]<ky)]='s'+n;grp[m&(C[:,1]>=ky)]='t'+n
piv={'body':[0,0,0]}
for n,(lx,hy,hz,ky,kz,z0,z1) in L.items():piv['t'+n]=[lx,hy,hz];piv['s'+n]=[lx,ky,kz]
parts={}
for g,o in piv.items():
    tri=I[grp==g]
    if not len(tri):print('empty',g);continue
    vs,inv=np.unique(tri.ravel(),return_inverse=True);p=(P[vs]-np.array(o,'f4')).astype('<f4');u=U[vs].astype('<f4');ii=inv.astype('<u4' if len(vs)>65535 else '<u2')
    e={'p':base64.b64encode(p.tobytes()).decode(),'u':base64.b64encode(u.tobytes()).decode(),'i':base64.b64encode(ii.tobytes()).decode(),'o':[round(float(x),4) for x in o]}
    if len(vs)>65535:e['i32']=1
    parts[g]=e;print(g,len(tri),'tris')
d['parts']=parts;d['ymin']=float(P[:,1].min());d['ytop']=float(np.percentile(P[(np.abs(P[:,0])<.3)&(np.abs(P[:,2])<.5),1],95))
json.dump(d,open(a[2],'w'),separators=(',',':'));print('ymin',round(d['ymin'],3),'ytop',round(d['ytop'],3))
