#!/usr/bin/env python3
"""Split the Tripo hangar lift (glb2model json, one part 'body', 2x2 units) into
   frame (hazard border + the 4 corner clamps), dl / dr (the two floor doors).
   The triangles are clipped exactly on the cut lines (new vertices, UV interpolated) and the cuts get side walls,
   so the frame has a clean square hole and the doors are closed blocks.
   usage: split-lift.py <in.json> <out.json> [inner half-width=0.80] [clamp shift=0.12]"""
import sys,json,base64,numpy as np
src,dst=sys.argv[1],sys.argv[2];A=float(sys.argv[3]) if len(sys.argv)>3 else .80;SH=float(sys.argv[4]) if len(sys.argv)>4 else .12
d=json.load(open(src));b=d['parts']['body'];f=lambda s,t:np.frombuffer(base64.b64decode(s),dtype=t)
P=f(b['p'],np.float32).reshape(-1,3).astype(np.float64);U=f(b['u'],np.float32).reshape(-1,2).astype(np.float64)
I=f(b['i'],np.uint16 if len(P)<65536 else np.uint32).reshape(-1,3)
# turn 90 deg so the door seam runs along z (doors open to -x / +x)
P=np.stack([P[:,2],P[:,1],-P[:,0]],1)
TOP=0.035
def clip(poly,ax,val,keep_less):
  out=[];n=len(poly)
  for k in range(n):
    a,bq=poly[k],poly[(k+1)%n];da=a[0][ax]-val;db=bq[0][ax]-val
    ina=da<=0 if keep_less else da>=0;inb=db<=0 if keep_less else db>=0
    if ina:out.append(a)
    if ina!=inb:t=da/(da-db);out.append((a[0]+(bq[0]-a[0])*t,a[1]+(bq[1]-a[1])*t))
  return out
parts={'frame':[],'dl':[],'dr':[]}
for t in I:
  poly=[(P[j],U[j]) for j in t];c=P[t].mean(0)
  if c[1]>TOP:  # a clamp: frame, pushed out toward its corner
    poly=[(p+np.array([np.sign(c[0])*SH,0,np.sign(c[2])*SH]),u) for p,u in poly];parts['frame'].append(poly);continue
  rest=poly
  for ax,val,less in[(0,A,False),(0,-A,True),(2,A,False),(2,-A,True)]:
    o=clip(rest,ax,val,less)
    if len(o)>=3:parts['frame'].append(o)
    rest=clip(rest,ax,val,not less)
    if len(rest)<3:break
  if len(rest)>=3:
    l=clip(rest,0,0,True);r=clip(rest,0,0,False)
    if len(l)>=3:parts['dl'].append(l)
    if len(r)>=3:parts['dr'].append(r)
y0=P[:,1].min();y1=0.027
# a dark UV (the slab's underside) for the cut walls
uvD=U[np.argmin(P[:,1])]
def wall(lst,p0,p1,inward):
  """vertical quad from p0 to p1 (x,z), facing 'inward' (x,z normal)"""
  a=np.array([p0[0],y1,p0[1]]);b2=np.array([p1[0],y1,p1[1]]);a0=a.copy();a0[1]=y0;b0=b2.copy();b0[1]=y0
  q=[a,b2,b0,a0];n=np.cross(q[1]-q[0],q[3]-q[0])
  if np.dot(n,[inward[0],0,inward[1]])<0:q=q[::-1]
  lst.append([(p,uvD) for p in q])
for (p0,p1,n) in[((-A,-A),(A,-A),(0,1)),((A,-A),(A,A),(-1,0)),((A,A),(-A,A),(0,-1)),((-A,A),(-A,-A),(1,0))]:wall(parts['frame'],p0,p1,n)
for nm,x0,x1 in[('dl',-A,0),('dr',0,A)]:
  for (p0,p1,n) in[((x0,-A),(x1,-A),(0,-1)),((x1,-A),(x1,A),(1,0)),((x1,A),(x0,A),(0,1)),((x0,A),(x0,-A),(-1,0))]:wall(parts[nm],p0,p1,n)
out={'parts':{},'tex':d['tex']}
allp=[]
for nm,polys in parts.items():
  V=[];UV=[];IX=[];key={}
  def vid(p,u):
    k=(round(p[0],5),round(p[1],5),round(p[2],5),round(u[0],5),round(u[1],5))
    if k not in key:key[k]=len(V);V.append(p);UV.append(u)
    return key[k]
  for poly in polys:
    ids=[vid(p,u) for p,u in poly]
    for k in range(1,len(ids)-1):
      if len({ids[0],ids[k],ids[k+1]})==3:IX+=[ids[0],ids[k],ids[k+1]]
  V=np.array(V,np.float32);allp.append(V)
  out['parts'][nm]={'p':base64.b64encode(V.tobytes()).decode(),'u':base64.b64encode(np.array(UV,np.float32).tobytes()).decode(),
    'i':base64.b64encode(np.array(IX,np.uint16 if len(V)<65536 else np.uint32).tobytes()).decode()}
  print(nm,len(V),'verts',len(IX)//3,'tris')
A2=np.concatenate(allp);out['bmin']=A2.min(0).tolist();out['bmax']=A2.max(0).tolist()
json.dump(out,open(dst,'w'))
