# Move the triangles of one model part that lie inside a box into a part of their own, stored around a pivot (so the game can turn it).
# Usage: python3 tools/split-box.py <in.json> <out.json> <from part> <new part> x0,x1,y0,y1,z0,z1 px,py,pz
#   a triangle goes when its centre is inside the box. Works on float (p/u) parts, i.e. before compress-models.py.
import json,base64,sys,numpy as np
a=sys.argv;d=json.load(open(a[1]));src,new=a[3],a[4];bx=[float(v) for v in a[5].split(',')];pv=np.array([float(v) for v in a[6].split(',')],'<f4')
q=d['parts'][src];P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3);U=np.frombuffer(base64.b64decode(q['u']),'<f4').reshape(-1,2);o=np.array(q.get('o',[0,0,0]),'<f4')
I=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').reshape(-1,3);C=P[I].mean(1)+o
m=(C[:,0]>bx[0])&(C[:,0]<bx[1])&(C[:,1]>bx[2])&(C[:,1]<bx[3])&(C[:,2]>bx[4])&(C[:,2]<bx[5])
e=lambda x:base64.b64encode(np.ascontiguousarray(x).tobytes()).decode()
def part(T,off):
    vs=np.unique(T);rm=np.full(len(P),-1);rm[vs]=np.arange(len(vs));big=len(vs)>65535
    r={'p':e((P[vs]+o-off).astype('<f4')),'u':e(U[vs]),'i':e(rm[T].astype('<u4' if big else '<u2'))}
    if big:r['i32']=1
    if off.any():r['o']=[float(v) for v in off]
    return r
d['parts'][src]=part(I[~m],o);d['parts'][new]=part(I[m],pv)
print(src,int((~m).sum()),'tris;',new,int(m.sum()),'tris')
json.dump(d,open(a[2],'w'))
