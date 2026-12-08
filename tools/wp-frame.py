# Put a weapon from glb2model.py into the game's weapon frame and optionally split out moving parts.
# Usage: python3 tools/wp-frame.py <in.json> <out.json> ['<json options>']
#   Frame (what wpSculpt expects): muzzle toward +z, the model spans z -1..0 (front end at 0), x/y centred on the bounding box.
#   options: flip: turn 180 degrees about y first (muzzle was at -z)
#            parts: {name: {box:[x0,y0,z0,x1,y1,z1], o:[x,y,z] | "c"}}  triangles whose centre is inside the box (frame units) become that part;
#                   o = pivot (the part is stored around it; "c" = centre of the part's box). First matching part wins; the rest stays 'body'.
#                   r: keep only triangles within this distance of the z axis (rings inside rails)
#                   hg: [x,y,z] optional hinge point stored with the part (Behemoth's cylinder crane)
import json,base64,sys,numpy as np
a=sys.argv;d=json.load(open(a[1]));O=json.loads(a[3]) if len(a)>3 else {}
q=d['parts']['body'];P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3).copy();U=np.frombuffer(base64.b64decode(q['u']),'<f4').reshape(-1,2)
I=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').reshape(-1,3)
if O.get('flip'):P[:,0]*=-1;P[:,2]*=-1
lo,hi=P.min(0),P.max(0);L=hi[2]-lo[2];P=((P-np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,hi[2]]))/L).astype('<f4')
C=P[I].mean(1);grp=np.array(['body']*len(I),dtype=object)
for nm,sp in O.get('parts',{}).items():
    b=sp['box'];m=(grp=='body')&np.all((C>=b[:3])&(C<=b[3:]),1)
    if 'r' in sp:m&=np.hypot(C[:,0],C[:,1])<sp['r']
    grp[m]=nm
e=lambda x:base64.b64encode(np.ascontiguousarray(x).tobytes()).decode()
parts={}
for g in ['body']+[n for n in O.get('parts',{}) if (grp==n).any()]:
    Tr=I[grp==g];vs=np.unique(Tr);rm=np.full(len(P),-1);rm[vs]=np.arange(len(vs));V=P[vs]
    if g=='body':o=[0.0,0.0,0.0]
    else:
        oo=O['parts'][g].get('o','c');o=[float(x) for x in ((V.min(0)+V.max(0))/2 if oo=='c' else oo)]
    parts[g]={'p':e((V-np.array(o,'<f4')).astype('<f4')),'u':e(U[vs]),'i':e(rm[Tr].astype('<u2')),'o':o};
    if g!='body' and 'hg' in O['parts'][g]:parts[g]['hg']=O['parts'][g]['hg']
    print(g,len(Tr),'tris o',[round(x,3) for x in o])
out={'parts':parts,'tex':d['tex'],'bmin':[float(x) for x in P.min(0)],'bmax':[float(x) for x in P.max(0)]}
json.dump(out,open(a[2],'w'))
