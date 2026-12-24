# Mimi (the drone): one Tripo GLB -> models/<id>.json with the parts body / earL / earR (the ears turn round their hinge) + a glow image.
# Usage: python3 tools/mimi-model.py <out folder>      (then copy to models/ and run tools/asset-hash.py)
import json,base64,io,sys,os,subprocess,tempfile,numpy as np
from PIL import Image,ImageFilter
T=os.path.dirname(os.path.abspath(__file__));out=sys.argv[1];os.makedirs(out,exist_ok=True);ID='mimi';HY,HZ,HR=-.09,.105,.25   # the hinge: centre (y, z) and the radius the ear is cut at
py=lambda *a:subprocess.run(['python3',*a],check=True,stdout=subprocess.DEVNULL);b64=lambda x:base64.b64encode(x.tobytes()).decode()
d=tempfile.mkdtemp();f=d+f'/{ID}.json';py(T+'/glb2model.py',T+'/../docs/design/tripo/mimi_v1_hd.glb',f,'768');n=json.load(open(f));q=n['parts']['body']
P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3);U=np.frombuffer(base64.b64decode(q['u']),'<f4').reshape(-1,2);I=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').reshape(-1,3).astype(int)
A=np.asarray(Image.open(io.BytesIO(base64.b64decode(n['tex'].split(',')[1]))).convert('RGB')).astype(float)
def F(p):   # > 0: ear
    x,y,z=np.asarray(p).T;return np.minimum(np.minimum(np.hypot(y-HY,z-HZ)-HR,np.abs(x)-np.where(y>.19,.575+(y-.2)*.22,.605)),y+.02)
# cut the triangles that lie across the border (each edge at the point where F = 0, so neighbours still meet)
P=[*P.astype(float)];U=[*U.astype(float)];f0=list(F(P));tr=[];te=[]
def mid(i,j):
    if f0[i]>f0[j]:i,j=j,i
    a,b=0.,1.
    for _ in range(18):
        c=(a+b)/2
        if F(P[i]+(P[j]-P[i])*c)>0:b=c
        else:a=c
    P.append(P[i]+(P[j]-P[i])*b);U.append(U[i]+(U[j]-U[i])*b);f0.append(0.);return len(P)-1
for t in I:
    e=[f0[v]>0 for v in t];k=sum(e)
    if k in(0,3):tr.append(list(t));te.append(k==3);continue
    o=e.index(k==1);a,b,c=t[o],t[(o+1)%3],t[(o+2)%3];m,n_=mid(a,b),mid(a,c);tr+=[[a,m,n_],[m,b,c],[m,c,n_]];te+=[k==1,k!=1,k!=1]
P=np.array(P);U=np.array(U);I=np.array(tr);te=np.array(te);x,y,z=P.T;side=np.sign(x[I].mean(1))
# a dark texel for the caps
g=A.sum(2);h=A.shape[0];lum=[g[int(v%1*h)%h,int(u%1*h)%h] for u,v in U];dk=U[int(np.argmin(np.where(np.array(lum)>40,lum,999)))]
_,wd=np.unique(np.round(P,4),axis=0,return_inverse=True);wd=wd.ravel()
def part(m,cap):
    t=I[m];E={}
    for a in t:
        for k in range(3):
            i,j=a[k],a[(k+1)%3];E[(wd[i],wd[j])]=(i,j)
    bd={k:v for k,v in E.items() if (k[1],k[0]) not in E};nx={k[0]:(k[1],v) for k,v in bd.items()};used=set();V=[];X=[];base=len(P)
    for s in list(nx):
        if s in used:continue
        L=[];c=s
        while c in nx and c not in used:used.add(c);L.append(nx[c][1][0]);c=nx[c][0]
        if len(L)<3 or not cap(P[L]):continue
        c0=P[L].mean(0);b=base+len(V);V+= [P[i] for i in L]+[c0];X+=[[b+(k+1)%len(L),b+k,b+len(L)] for k in range(len(L))]
    PP=np.vstack([P,V]) if V else P;UU=np.vstack([U,np.repeat(dk[None],len(V),0)]) if V else U;tt=np.vstack([t,X]).astype(int) if X else t
    k,inv=np.unique(tt,return_inverse=True);print(len(tt),'tris',len(X),'cap');return{'p':b64(PP[k].astype('<f4')),'u':b64(UU[k].astype('<f4')),'i':b64(inv.astype('<u2'))},PP[k]
near=lambda L:np.abs(L[:,0]).min()>.5
B,_=part(~te,near);EL,pl=part(te&(side<0),near);ER,pr=part(te&(side>0),near);print('ears',pl.min(0).round(2),pl.max(0).round(2),pr.min(0).round(2),pr.max(0).round(2))
r,g,b=A[...,0],A[...,1],A[...,2];m=np.clip((np.minimum(g,b)-r*1.35-25)/50,0,1)*(b>110);m=np.asarray(Image.fromarray((m*255).astype('u1')).filter(ImageFilter.GaussianBlur(1))).astype(float)/255;print('glow %.1f%%'%(100*(m>.2).mean()))
t=io.BytesIO();Image.fromarray((A*m[...,None]).clip(0,255).astype('u1')).resize((256,256),Image.LANCZOS).save(t,'PNG')
json.dump({'parts':{'body':B,'earL':EL,'earR':ER},'tex':n['tex'],'em':'data:image/png;base64,'+base64.b64encode(t.getvalue()).decode(),'bmin':n['bmin'],'bmax':n['bmax']},open(f,'w'));py(T+'/compress-models.py',d,out,'82','80');print(os.path.getsize(f'{out}/{ID}.json')//1024,'KB')
