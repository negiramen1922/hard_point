# Split reverse-jointed legs (one mesh from glb2model.py) into pelvis + thigh / shin / metatarsal-and-foot per side, each stored around its pivot.
# Usage: python3 tools/split-rev.py <in.json> <out.json> '<json opts>'
#   opts: hip/knee/hock/ank = [y,z] joint centres in the side view, lx = leg centre |x|,
#         pelO/pelY = |x| > pelO and y > pelY is pelvis (hip axles and side pods), pelX/pelYc = |x| < pelX and y > pelYc is pelvis (the centre block), footY = below this is foot
#   leg triangles go to the nearest bone in the side view: thigh hip->knee ('t'), shin knee->hock ('k'), metatarsal hock->ank ('a'); feet go to 'a'.
#   Pivots: pel and t at the hip, k at the knee, a at the hock. Writes the joints so the game can rebuild them.
import json,base64,sys,numpy as np
a=sys.argv;d=json.load(open(a[1]));O=json.loads(a[3])
q=d['parts']['body'];P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3);U=np.frombuffer(base64.b64decode(q['u']),'<f4').reshape(-1,2)
I=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').reshape(-1,3);C=P[I].mean(1)
J={k:np.array(O[k],float) for k in ['hip','knee','hock','ank']}
def dseg(p,a,b):
    ab=b-a;t=np.clip(((p-a)@ab)/(ab@ab),0,1);return np.linalg.norm(p-(a+t[:,None]*ab),axis=1)
yz=C[:,[1,2]]
D=np.stack([dseg(yz,J['hip'],J['knee']),dseg(yz,J['knee'],J['hock']),dseg(yz,J['hock'],J['ank'])],1)
seg=np.array(['t','k','a'])[D.argmin(1)]
seg[C[:,1]<O['footY']]='a'
pel=((abs(C[:,0])>O['pelO'])&(C[:,1]>O['pelY']))|((abs(C[:,0])<O['pelX'])&(C[:,1]>O['pelYc']))
grp=np.where(pel,'pel',np.char.add(seg,np.where(C[:,0]>0,'R','L')))
e=lambda x:base64.b64encode(np.ascontiguousarray(x).tobytes()).decode()
piv={'pel':J['hip'],'t':J['hip'],'k':J['knee'],'a':J['hock']}
parts={}
for g in ['pel','tR','kR','aR','tL','kL','aL']:
    T=I[grp==g];vs=np.unique(T);rm=np.full(len(P),-1);rm[vs]=np.arange(len(vs))
    j=piv[g if g=='pel' else g[0]];sx=0 if g=='pel' else (O['lx'] if g[1]=='R' else -O['lx']);o=[sx,float(j[0]),float(j[1])]
    parts[g]={'p':e((P[vs]-np.array(o,'<f4')).astype('<f4')),'u':e(U[vs]),'i':e(rm[T].astype('<u2')),'o':o}
    print(g,len(T),'tris')
out={'parts':parts,'tex':d['tex'],'lx':O['lx'],'ymin':float(P[:,1].min()),'ytop':float(P[:,1].max()),'bmin':d['bmin'],'bmax':d['bmax']}
for k in J:out[k]=[float(v) for v in J[k]]
json.dump(out,open(a[2],'w'))
