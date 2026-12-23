# (2026-12-17) after cut-box.py. Usage: python3 tools/design/cap-holes.py <json> <out> "box of the hole centre" "x,y,z of a vertex whose UV colours the cap"
# cap open holes near a region: weld by position, find boundary loops whose centre is inside the box, fan-fill them to a raised centre.
# All new cap vertices take one UV (sampled at a given normalized point's nearest vertex) so the cap is one shell colour.
import json,base64,sys,numpy as np
from collections import defaultdict
d=json.load(open(sys.argv[1]));q=d['parts']['body'];box=list(map(float,sys.argv[3].split(',')));ref=np.array(list(map(float,sys.argv[4].split(','))))
P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3).copy();U=np.frombuffer(base64.b64decode(q['u']),'<f4').reshape(-1,2).copy()
I32=q.get('i32');I=np.frombuffer(base64.b64decode(q['i']),'<u4' if I32 else '<u2').reshape(-1,3).astype(np.int64)
lo,hi=P.min(0),P.max(0);c0=(lo+hi)/2;s0=(hi-lo).max()/2;N=(P-c0)/s0
key={};W=np.zeros(len(P),np.int64)
for i,p in enumerate(np.round(P/1e-5).astype(np.int64)):W[i]=key.setdefault(tuple(p),i)
E=defaultdict(int);D={}
for t in I:
    for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
        A,B=W[a],W[b];E[(min(A,B),max(A,B))]+=1;D[(A,B)]=1
bd=[(a,b) for (a,b) in D if E[(min(a,b),max(a,b))]==1]
nxt={}
for a,b in bd:nxt.setdefault(b,[]).append(a)   # reversed direction so the cap faces out
seen=set();loops=[]
for a,b in bd:
    if (a,b) in seen:continue
    loop=[b];cur=a;seen.add((a,b));ok=True
    while cur!=b:
        loop.append(cur);n=[x for x in nxt.get(cur,[]) if (cur,x) not in seen and (x,cur) in D]
        nn=[x for (y,x) in [(cur,x) for x in nxt.get(cur,[])]]
        cand=[x for x in nxt.get(cur,[]) if (x,cur) in D and (x,cur) not in seen]
        if not cand:ok=False;break
        seen.add((cand[0],cur));cur=cand[0]
        if len(loop)>5000:ok=False;break
    if ok and len(loop)>=3:loops.append(loop)
ri=np.argmin(((N-ref)**2).sum(1));uv=U[ri]
newP=[];newU=[];newI=[];n0=len(P);capped=0
for L in loops:
    C=N[L].mean(0)
    if not(box[0]<C[0]<box[1] and box[2]<C[1]<box[3] and box[4]<C[2]<box[5]):continue
    capped+=1;cen=P[L].mean(0);cen[1]+=0.02*s0
    ci=n0+len(newP);newP.append(cen);newU.append(uv)
    idx=[]
    for v in L:idx.append(n0+len(newP));newP.append(P[v]);newU.append(uv)
    for k in range(len(idx)):newI.append([ci,idx[k],idx[(k+1)%len(idx)]])
    print('loop',len(L),'centre',C.round(2))
print('loops',len(loops),'capped',capped)
P2=np.vstack([P,np.array(newP,'<f4')]) if newP else P;U2=np.vstack([U,np.array(newU,'<f4')]) if newU else U
I2=np.vstack([I,np.array(newI)]) if newI else I
big=len(P2)>65535;q['i32']=1 if big or I32 else q.get('i32')
q['p']=base64.b64encode(P2.astype('<f4').tobytes()).decode();q['u']=base64.b64encode(U2.astype('<f4').tobytes()).decode()
q['i']=base64.b64encode(I2.astype('<u4' if q.get('i32') else '<u2').tobytes()).decode()
for k in ('n','nq','nr'):
    if k in q:print('note: has',k)
json.dump(d,open(sys.argv[2],'w'))
