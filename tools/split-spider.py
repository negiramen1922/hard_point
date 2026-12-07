# Split a radial multi-legged drive (one mesh from glb2model.py, legs fanning out from the centre) into body + thigh 'f<q>' + shin 's<q>' per leg.
# Usage: python3 tools/split-spider.py <in.json> <out.json> '<legs json>' [W] [D]
#   legs: [[yawDeg, hipR, hipY, kneeR, kneeY], ...]  (yaw = atan2(x, z) of the leg; R = distance from the centre in xz along the leg)
#   A triangle belongs to leg q when its centre is within W (0.22) sideways of the leg line and past hipR-0.03 along it. Then:
#     shin  if r > kneeR+0.02 and y < kneeY-0.1, or r > kneeR+0.08
#     thigh if past hipR and within D (0.14) of the hip-knee line in the r-y plane (or round the knee joint)
#     body  otherwise (the hull, the ram's lower end and its bracket stay on the hull)
#   f<q>.o = hip pivot, s<q>.o = knee pivot (both on the leg line), s<q>.tip = lowest point of the shin, relative to the knee.
#   Mesh vertices of each part are stored relative to its pivot. Writes ymin/ytop so the game can stand it on the ground.
import json,base64,sys,numpy as np
a=sys.argv;d=json.load(open(a[1]));L=json.loads(a[3]);W=float(a[4]) if len(a)>4 else .22;D=float(a[5]) if len(a)>5 else .14
q=d['parts']['body'];P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3);U=np.frombuffer(base64.b64decode(q['u']),'<f4').reshape(-1,2)
I=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').reshape(-1,3);C=P[I].mean(1)
grp=np.array(['body']*len(I),object)
for k,(yw,hr,hy,kr,ky) in enumerate(L):
    t=np.radians(yw);u=np.array([np.sin(t),0,np.cos(t)]);v=np.array([np.cos(t),0,-np.sin(t)])
    r=C@u;l=C@v;y=C[:,1];m=(abs(l)<W)&(r>hr-.03)&(grp=='body')
    sh=m&(((r>kr+.02)&(y<ky-.1))|(r>kr+.08))
    # thigh: a bar along the hip-knee line (distance in the r-y plane < D), past the hip; anything else near the hull stays on the body
    dr,dy=kr-hr,ky-hy;n=np.hypot(dr,dy);dist=abs((r-hr)*dy-(y-hy)*dr)/n;th=m&~sh&(r>hr)&((dist<D)|(r>kr-.1)&(y>ky-.15))
    grp[sh]='s%d'%k;grp[th]='f%d'%k
e=lambda x:base64.b64encode(np.ascontiguousarray(x).tobytes()).decode()
parts={}
def put(g,o,extra={}):
    T=I[grp==g];vs=np.unique(T);rm=np.full(len(P),-1);rm[vs]=np.arange(len(vs))
    parts[g]=dict({'p':e((P[vs]-np.array(o,'<f4')).astype('<f4')),'u':e(U[vs]),'i':e(rm[T].astype('<u2')),'o':[float(x) for x in o]},**extra);print(g,len(T),'tris');return P[vs]
put('body',[0,0,0])
for k,(yw,hr,hy,kr,ky) in enumerate(L):
    t=np.radians(yw);ho=[hr*np.sin(t),hy,hr*np.cos(t)];ko=[kr*np.sin(t),ky,kr*np.cos(t)]
    put('f%d'%k,ho);V=P[np.unique(I[grp=='s%d'%k])];tp=V[V[:,1].argmin()]-np.array(ko);put('s%d'%k,ko,{'tip':[float(x) for x in tp]})
json.dump({'parts':parts,'tex':d['tex'],'legs':L,'ymin':float(P[:,1].min()),'ytop':float(P[:,1].max()),'bmin':d['bmin'],'bmax':d['bmax']},open(a[2],'w'))
