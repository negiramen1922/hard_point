# Reduce the polygon count of a game model (models/<id>.json, already compressed: pq/pr, uq/ur).
# Usage: python3 tools/decimate-model.py <in.json> <out.json> <target triangles per part | ratio 0-1> [part,part,...]
#   e.g. python3 tools/decimate-model.py models/w_lamp.json /tmp/w_lamp.json 1500
#   python3 tools/decimate-model.py models/bug.json models/bugL.json 2000 --notex   (light version for far away: no texture, the game uses the full model's)
# A model without parts (the creatures) is reduced as a whole. Per-vertex rig weights ('g', 'g2': 4 bytes each) are copied from the
# nearest original vertex, so the walk animation still works.
# Every part with an index ('i') is reduced (or only the listed parts). The texture is kept as it is.
# How: weld the vertices by position (Tripo meshes are split at every UV seam), simplify the shape (fast-simplification),
# then give every corner of every new triangle the UV of the nearest point on the original surface that faces the same way.
import json,base64,sys,numpy as np,fast_simplification as fs
av=[a for a in sys.argv[1:] if a!='--notex'];notex='--notex' in sys.argv
src,dst,tgt=av[0],av[1],float(av[2])
only=set(av[3].split(',')) if len(av)>3 else None
d=json.load(open(src))
def dq(s,r,n):
    q=np.frombuffer(base64.b64decode(s),'<u2').reshape(-1,n).astype('f8');lo=np.array(r[:n]);hi=np.array(r[n:])
    return lo+q/65535*(hi-lo)
def qz(a,n):
    lo=a.min(0);hi=a.max(0);rg=np.where(hi-lo>0,hi-lo,1)
    return base64.b64encode(np.round((a-lo)/rg*65535).clip(0,65535).astype('<u2').tobytes()).decode(),[float(x) for x in lo]+[float(x) for x in hi]
def bary(p,a,b,c):
    v0=b-a;v1=c-a;v2=p-a;d00=(v0*v0).sum(-1);d01=(v0*v1).sum(-1);d11=(v1*v1).sum(-1);d20=(v2*v0).sum(-1);d21=(v2*v1).sum(-1)
    den=d00*d11-d01*d01;den=np.where(np.abs(den)<1e-20,1e-20,den);v=(d11*d20-d01*d21)/den;w=(d00*d21-d01*d20)/den
    B=np.stack([1-v-w,v,w],-1);B=np.clip(B,0,None);return B/np.maximum(B.sum(-1,keepdims=True),1e-9)
def red(name,p):
    P=dq(p['pq'],p['pr'],3);F=np.frombuffer(base64.b64decode(p['i']),'<u2').reshape(-1,3).astype('i8');U=dq(p['uq'],p['ur'],2)
    n0=len(F);goal=tgt if tgt>1 else n0*tgt
    if goal>=n0:return
    ext=(P.max(0)-P.min(0)).max();key=np.round(P/ext*2e4).astype('i8')
    _,wid,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.reshape(-1);W=P[wid];WF=inv[F]
    WF=WF[(WF[:,0]!=WF[:,1])&(WF[:,1]!=WF[:,2])&(WF[:,0]!=WF[:,2])]
    pts,fc=fs.simplify(W.astype('f4'),WF.astype('i4'),1-goal/len(WF))
    pts=pts.astype('f8');keep=np.unique(fc);re=np.full(len(pts),-1);re[keep]=np.arange(len(keep));pts=pts[keep];fc=re[fc]
    # original triangles: corners, centroids, normals
    A,B_,C=P[F[:,0]],P[F[:,1]],P[F[:,2]];oc=(A+B_+C)/3;on=np.cross(B_-A,C-A);on/=np.maximum(np.linalg.norm(on,axis=1,keepdims=True),1e-12)
    na,nb,nc=pts[fc[:,0]],pts[fc[:,1]],pts[fc[:,2]];cc=(na+nb+nc)/3;nn=np.cross(nb-na,nc-na);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12)
    K=12;best=np.zeros(len(fc),'i8')
    for s in range(0,len(fc),256):
        dd=((cc[s:s+256,None,:]-oc[None,:,:])**2).sum(-1);cand=np.argpartition(dd,K,axis=1)[:,:K]
        # score: distance plus a penalty when the original triangle faces another way
        dist=np.take_along_axis(dd,cand,1);dot=(nn[s:s+256,None,:]*on[cand]).sum(-1);sc=dist+(1-dot)*ext*ext*.002
        best[s:s+256]=cand[np.arange(len(cand)),sc.argmin(1)]
    # UV islands of the original (its vertices are split at the seams, so connected triangles = one island)
    par=np.arange(len(P))
    def fd(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    for a,b,c in F:
        ra,rb,rc=fd(a),fd(b),fd(c);par[rb]=ra;par[fd(c)]=ra
    isl=np.array([fd(a) for a in F[:,0]])
    # each corner takes its UV from the nearest original triangle on the SAME island as its face, so a new triangle never
    # stretches across two islands of the texture
    uv=np.zeros((len(fc),3,2));K2=24
    for k,pt in enumerate([na,nb,nc]):
        for s in range(0,len(fc),256):
            q=pt[s:s+256];dd=((q[:,None,:]-oc[None,:,:])**2).sum(-1);cand=np.argpartition(dd,K2,axis=1)[:,:K2]
            ok=isl[cand]==isl[best[s:s+256]][:,None];cand=np.where(ok,cand,best[s:s+256][:,None])
            Fc=F[cand];a,b,c=P[Fc[...,0]],P[Fc[...,1]],P[Fc[...,2]];bc=bary(q[:,None,:],a,b,c)
            rp=bc[...,0:1]*a+bc[...,1:2]*b+bc[...,2:3]*c;dist=((rp-q[:,None,:])**2).sum(-1);j=dist.argmin(1);r=np.arange(len(q))
            t=Fc[r,j];w=bc[r,j];uv[s:s+256,k]=w[:,0:1]*U[t[:,0]]+w[:,1:2]*U[t[:,1]]+w[:,2:3]*U[t[:,2]]
    # vertices = (position, uv) pairs, shared when equal
    vp=fc.reshape(-1);vu=uv.reshape(-1,2);kk=np.concatenate([vp[:,None].astype('f8'),np.round(vu*4096)],1)
    _,first,idx=np.unique(kk,axis=0,return_index=True,return_inverse=True);idx=idx.reshape(-1)
    NP=pts[vp[first]];NU=vu[first]
    for ga in ('g','g2'):
        if ga in p:
            G=np.frombuffer(base64.b64decode(p[ga]),'u1').reshape(-1,4);near=np.zeros(len(NP),'i8')
            for s in range(0,len(NP),512):near[s:s+512]=((NP[s:s+512,None,:]-P[None,:,:])**2).sum(-1).argmin(1)
            p[ga]=base64.b64encode(G[near].tobytes()).decode()
    p['pq'],p['pr']=qz(NP,3);p['uq'],p['ur']=qz(NU,2);p['i']=base64.b64encode(idx.astype('<u2').tobytes()).decode()
    print('%s: %d -> %d tris, %d verts'%(name,n0,len(fc),len(NP)))
if 'parts' in d and isinstance(d['parts'],dict) and d['parts']:
    for k,p in d['parts'].items():
        if isinstance(p,dict) and 'i' in p and 'pq' in p and (only is None or k in only):red(k,p)
else:red('model',d)
if notex:
    for k in ('tex','em'):d.pop(k,None)
json.dump(d,open(dst,'w'),separators=(',',':'))
