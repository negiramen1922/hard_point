# Split a wheeled two-stage-shin biped (Slider; one mesh from glb2model.py) into parts, each stored around its own pivot:
#   pel (pelvis), and per side R (x>0) / L: t thigh (hip->knee), k upper shin (knee->mid), m lower shin (mid->ankle), f foot,
#   kw knee wheel, tw heel wheel (each around the wheel centre so the game can spin it).
# Usage: python3 tools/split-wheel-legs.py <in.json> <out.json> '<json opts>'
#   opts: hip/knee/mid/ank = [y,z] joint centres in the side view, lx = leg centre |x|,
#         kw/tw = [y,z,r] wheel centre and radius, wx = wheel half-width in x around the leg centre,
#         pelX/pelY = |x| < pelX and y > pelY is pelvis, pelTop = y above this is pelvis too, footY = below this is foot,
#         force = [[bone,y0,y1,z0,z1],...] side-view boxes that go to that bone (e.g. a wheel's fender rides with the wheel)
# Writes the joints so the game can rebuild the pivots.
import json,base64,sys,numpy as np
a=sys.argv;d=json.load(open(a[1]));O=json.loads(a[3])
q=d['parts']['body'];P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3);U=np.frombuffer(base64.b64decode(q['u']),'<f4').reshape(-1,2)
I=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').reshape(-1,3);C=P[I].mean(1);V=P[I]
J={k:np.array(O[k],float) for k in ['hip','knee','mid','ank']}
def dseg(p,a,b):
    ab=b-a;t=np.clip(((p-a)@ab)/(ab@ab),0,1);return np.linalg.norm(p-(a+t[:,None]*ab),axis=1)
yz=C[:,[1,2]]
D=np.stack([dseg(yz,J['hip'],J['knee']),dseg(yz,J['knee'],J['mid']),dseg(yz,J['mid'],J['ank'])],1)
seg=np.array(['t','k','m'],dtype='<U3')[D.argmin(1)]
seg[C[:,1]<O['footY']]='f'
for g,y0,y1,z0,z1 in O.get('force',[]):seg[(C[:,1]>y0)&(C[:,1]<y1)&(C[:,2]>z0)&(C[:,2]<z1)]=g   # boxes in the side view that go to a given bone (wheel fenders)
lxs=np.where(C[:,0]>0,O['lx'],-O['lx'])
for w in ['kw','tw']:
    y,z,r=O[w];dv=np.sqrt((V[:,:,1]-y)**2+(V[:,:,2]-z)**2).max(1)   # every corner inside the wheel disc
    seg[(dv<r)&(abs(C[:,0]-lxs)<O['wx'])]=w
pel=((abs(C[:,0])<O['pelX'])&(C[:,1]>O['pelY']))|(C[:,1]>O['pelTop'])
grp=np.where(pel,'pel',np.char.add(seg,np.where(C[:,0]>0,'R','L')))
e=lambda x:base64.b64encode(np.ascontiguousarray(x).tobytes()).decode()
piv={'pel':J['hip'],'t':J['hip'],'k':J['knee'],'m':J['mid'],'f':J['ank'],'kw':np.array(O['kw'][:2]),'tw':np.array(O['tw'][:2])}
parts={}
for g in ['pel']+[p+s for s in 'RL' for p in ['t','k','m','f','kw','tw']]:
    T=I[grp==g];vs=np.unique(T);rm=np.full(len(P),-1);rm[vs]=np.arange(len(vs))
    b=g if g=='pel' else g[:-1];j=piv[b];sx=0 if g=='pel' else (O['lx'] if g[-1]=='R' else -O['lx']);o=[sx,float(j[0]),float(j[1])]
    parts[g]={'p':e((P[vs]-np.array(o,'<f4')).astype('<f4')),'u':e(U[vs]),'i':e(rm[T].astype('<u2')),'o':o}
    print(g,len(T),'tris')
out={'parts':parts,'tex':d['tex'],'lx':O['lx'],'ymin':float(P[:,1].min()),'ytop':float(P[:,1].max()),'bmin':d['bmin'],'bmax':d['bmax']}
for k in J:out[k]=[float(v) for v in J[k]]
for k in ['kw','tw']:out[k]=[float(v) for v in O[k]]
json.dump(out,open(a[2],'w'))
