# Split a gatling (one mesh from glb2model.py) into body / spinning barrel clusters / ammo drum, already moved into the game's weapon frame.
# Usage: python3 tools/split-gun.py <in.json> <out.json> '<json options>'
#   flip: turn 180 degrees about y first (muzzles were at -z); s: scale; dy, dz: offset after scaling (+z forward)
#   axes: [[x,y],...] barrel axes (model units, after the flip); bz: barrels start at this z; br: barrel radius
#   drum: {ymax, zmin, zmax, xr}  (model units)
# Parts: body, bar0[, bar1] (stored around their axis, o = axis point at z 0), mag (stored around its centre, o = centre)
import json,base64,sys,numpy as np
a=sys.argv;d=json.load(open(a[1]));O=json.loads(a[3])
q=d['parts']['body'];P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3).copy();U=np.frombuffer(base64.b64decode(q['u']),'<f4').reshape(-1,2)
I=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').reshape(-1,3)
if O.get('flip'):P[:,0]*=-1;P[:,2]*=-1
C=P[I].mean(1);grp=np.array(['body']*len(I),dtype=object)
dr=O['drum'];m=(C[:,1]<dr['ymax'])&(C[:,2]>dr['zmin'])&(C[:,2]<dr['zmax'])&(np.abs(C[:,0])<dr['xr']);grp[m]='mag'
dist=np.stack([np.hypot(C[:,0]-x,C[:,1]-y) for x,y in O['axes']],1);near=dist.argmin(1)
m=(C[:,2]>O['bz'])&(dist.min(1)<O['br'])
for k in range(len(O['axes'])):grp[m&(near==k)]='bar%d'%k
s=O['s'];T=lambda v:np.array([v[0]*s,v[1]*s+O['dy'],v[2]*s+O['dz']],'<f4')
G=(P*s+np.array([0,O['dy'],O['dz']])).astype('<f4')
e=lambda x:base64.b64encode(np.ascontiguousarray(x).tobytes()).decode()
parts={}
for g in sorted(set(grp)):
    Tr=I[grp==g];vs=np.unique(Tr);rm=np.full(len(P),-1);rm[vs]=np.arange(len(vs));V=G[vs]
    if g.startswith('bar'):k=int(g[3:]);o=[float(x) for x in T([*O['axes'][k],0])];o[2]=0.0
    elif g=='mag':o=[float(x) for x in (V.min(0)+V.max(0))/2]
    else:o=[0.0,0.0,0.0]
    parts[g]={'p':e((V-np.array(o,'<f4')).astype('<f4')),'u':e(U[vs]),'i':e(rm[Tr].astype('<u2')),'o':o};print(g,len(Tr),'tris',[round(x,3) for x in o])
json.dump({'parts':parts,'tex':d['tex'],'axes':[[float(x) for x in T([*ax,0])][:2] for ax in O['axes']],'muz':float(G[:,2].max()),'bmin':[float(x) for x in G.min(0)],'bmax':[float(x) for x in G.max(0)]},open(a[2],'w'))
