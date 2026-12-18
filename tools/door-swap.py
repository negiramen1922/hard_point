# The supply crate with doors that open: the closed crate (w_sup) with its four side panels cut off as hinged doors, and the open crate's
# inner door boards and gear rack (w_supo) put inside, so the doors show the closed crate's outside when shut and the open crate's inside
# when folded down. One model, one texture (the two textures stacked: closed on top, open below).
# Usage: python3 tools/door-swap.py <closed.json> <open.json> <out.json>   (float p/u models straight from glb2model.py, before compress)
# Parts: body (closed crate minus the panels), rack (the open crate's gear rack), wpx wnx wpz wnz (a door each, stored around its hinge
# at the bottom outer edge; shut = rotation 0, it folds out about its hinge).
import json,base64,io,sys,numpy as np
from PIL import Image
a=sys.argv
def load(f):
    d=json.load(open(f));q=d['parts']['body']
    P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3).astype(float);U=np.frombuffer(base64.b64decode(q['u']),'<f4').reshape(-1,2).astype(float)
    I=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').reshape(-1,3)
    return d,P,U,I
dc,Pc,Uc,Ic=load(a[1]);do,Po,Uo,Io=load(a[2])
img=lambda d:Image.open(io.BytesIO(base64.b64decode(d['tex'].split(',')[1]))).convert('RGB').resize((2048,2048),Image.LANCZOS)
at=Image.new('RGB',(2048,4096));at.paste(img(dc),(0,0));at.paste(img(do),(0,2048))
b=io.BytesIO();at.save(b,'PNG');tex='data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
Uc=np.c_[Uc[:,0],Uc[:,1]*.5];Uo=np.c_[Uo[:,0],.5+Uo[:,1]*.5]   # v=0 is the top row of the image (glTF; the game loads textures with flipY off)
e=lambda x:base64.b64encode(np.ascontiguousarray(x).tobytes()).decode()
def part(P,U,T,off=(0,0,0)):
    vs=np.unique(T);rm=np.full(len(P),-1);rm[vs]=np.arange(len(vs))
    r={'p':e((P[vs]-np.array(off)).astype('<f4')),'u':e(U[vs].astype('<f4')),'i':e(rm[T].astype('<u4' if len(vs)>65535 else '<u2'))}
    if len(vs)>65535:r['i32']=1
    if any(off):r['o']=[float(v) for v in off]
    return r
def merge(A,B):
    (P1,U1,T1),(P2,U2,T2)=A,B;return np.r_[P1,P2],np.r_[U1,U2],np.r_[T1,T2+len(P1)]
def sub(P,U,T):
    vs=np.unique(T);rm=np.full(len(P),-1);rm[vs]=np.arange(len(vs));return P[vs],U[vs],rm[T]
# the closed crate: its shell is 0.52 out from the middle between the base (top at -0.68) and the lid (from 0.5)
HY,R,TOP=-.68,.52,.5
C=Pc[Ic].mean(1);ax=np.abs(C[:,0])>=np.abs(C[:,2])
band=(C[:,1]>HY)&(C[:,1]<TOP)&(np.maximum(np.abs(C[:,0]),np.abs(C[:,2]))>.45)
W={'wpx':band&ax&(C[:,0]>0),'wnx':band&ax&(C[:,0]<0),'wpz':band&~ax&(C[:,2]>0),'wnz':band&~ax&(C[:,2]<0)}
# the open crate: doors lie out from hinges 0.31 from the middle; the rack stands inside, below its lid (0.35)
Co=Po[Io].mean(1);axo=np.abs(Co[:,0])>=np.abs(Co[:,2])
bo=(Co[:,1]>-.47)&(Co[:,1]<-.1)&((np.abs(Co[:,0])>.31)|(np.abs(Co[:,2])>.31))
Wo={'wpx':bo&axo&(Co[:,0]>0),'wnx':bo&axo&(Co[:,0]<0),'wpz':bo&~axo&(Co[:,2]>0),'wnz':bo&~axo&(Co[:,2]<0)}
rack=(~bo)&(Co[:,1]>-.43)&(Co[:,1]<.35)&(np.maximum(np.abs(Co[:,0]),np.abs(Co[:,2]))<.36)
out={'parts':{},'tex':tex}
out['parts']['body']=part(Pc,Uc,Ic[~band])
# the rack, fitted to the closed crate's inside: from the base to the lid, 0.37 out
P,U,T=sub(Po,Uo,Io[rack]);lo,hi=P.min(0),P.max(0);sx=.37/max(abs(lo[0]),hi[0],abs(lo[2]),hi[2]);sy=(TOP-HY)/(hi[1]-lo[1])
P=np.c_[P[:,0]*sx,HY+(P[:,1]-lo[1])*sy,P[:,2]*sx];out['parts']['rack']=part(P,U,T)
D={'wpx':(np.array([1,0,0]),2),'wnx':(np.array([-1,0,0]),2),'wpz':(np.array([0,0,1]),0),'wnz':(np.array([0,0,-1]),0)}
for k,(d,wi) in D.items():
    hinge=np.array([0.,HY,0.]);hinge[np.argmax(np.abs(d))]=R*d.sum()
    # the open crate's door board, stood up inside the panel: along the board -> up, its top face -> inward, across -> across
    P,U,T=sub(Po,Uo,Io[Wo[k]]);al=P@d;t=P[:,1];w=P[:,wi]
    m,c=np.polyfit(al,t,1);t=t-(m*al+c)                     # take out its droop
    al=al-al.min();sa=(TOP-HY-.02)/al.max();w=w-(w.min()+w.max())/2;sw=.96/(w.max()-w.min())
    st=.35;inw=.035+(t-t.min())*st
    Q=hinge[None,:]+np.outer(al*sa,[0,1,0])-np.outer(inw,d);Q[:,wi]+=w*sw
    inner=(Q,U,T)
    outer=sub(Pc,Uc,Ic[W[k]])
    P2,U2,T2=merge(outer,inner);out['parts'][k]=part(P2,U2,T2,hinge)
    print(k,'panel',int(W[k].sum()),'board',int(Wo[k].sum()))
print('body',int((~band).sum()),'rack',int(rack.sum()))
json.dump(out,open(a[3],'w'))
