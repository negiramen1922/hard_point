# Label the open rock beetle's triangles (oorocko) so the game can open its shell halves and wings: body 0, left shell 1, right shell 2,
# left wing 3, right wing 4 ('pt', one byte a triangle). The shell halves and wings stand out of the back (well off the middle, or high);
# the wings are the pink ones among them (from the texture). Usage: python3 tools/rk-parts.py models/oorocko.json [preview.png]
import json,base64,io,sys,numpy as np
from PIL import Image,ImageDraw
f=sys.argv[1];d=json.load(open(f))
r=d['pr'];A=np.frombuffer(base64.b64decode(d['pq']),'<u2').reshape(-1,3)/65535;P=np.array(r[:3])+A*(np.array(r[3:])-np.array(r[:3]))
r=d['ur'];A=np.frombuffer(base64.b64decode(d['uq']),'<u2').reshape(-1,2)/65535;U=np.array(r[:2])+A*(np.array(r[2:])-np.array(r[:2]))
I=np.frombuffer(base64.b64decode(d['i']),'<u4' if d.get('i32') else '<u2').reshape(-1,3);C=P[I].mean(1);X,Y,Z=C.T;ax=np.abs(X)
tex=np.asarray(Image.open(io.BytesIO(base64.b64decode(d['tex'].split(',')[1]))).convert('RGB')).astype(int);th,tw=tex.shape[:2]
uv=U[I].mean(1);col=tex[np.clip((uv[:,1]*th).astype(int),0,th-1),np.clip((uv[:,0]*tw).astype(int),0,tw-1)]   # v=0 is the top row
pink=(col[:,2]>col[:,1]+25)&(col[:,2]>90)
out=(ax>.17)&(((Y>.05)&(ax>.42))|(Y>.5))
# smooth the pink mark over touching triangles (the wing veins are darker than the membrane)
_,wv=np.unique(np.round(P,4),axis=0,return_inverse=True);wv=wv.ravel()[I];sc=pink.astype(float)
for _ in range(6):
    acc=np.zeros(wv.max()+1);cnt=np.zeros(wv.max()+1)
    for j in range(3):np.add.at(acc,wv[:,j],sc);np.add.at(cnt,wv[:,j],1)
    sc=(acc[wv]/cnt[wv]).mean(1)
pink=sc>.35
L=np.zeros(len(I),np.uint8);sh=out&~pink;wg=out&pink&(ax>.35)
L[sh&(X<0)]=1;L[sh&(X>0)]=2;L[wg&(X<0)]=3;L[wg&(X>0)]=4
d['pt']=base64.b64encode(L.tobytes()).decode();json.dump(d,open(f,'w'),separators=(',',':'))
print({k:int((L==k).sum()) for k in range(5)})
if len(sys.argv)>2:
    S=300;im=Image.new('RGB',(S*6,S*2),'white');dr=ImageDraw.Draw(im);CL=[(90,150,220),(220,80,60),(230,190,50),(240,120,220),(120,220,120)]
    nrm=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)+1e-9
    for vi,(a,b,dp,sg) in enumerate([(0,1,2,1),(2,1,0,1),(0,2,1,-1)]):
        for t in np.argsort(P[I][:,:,dp].mean(1)):
            k=.5+.5*abs(nrm[t,dp]);c=tuple(int(x*k) for x in CL[L[t]])
            dr.polygon([(vi*2*S+S+P[q,a]*S*.8,S-sg*P[q,b]*S*.8) for q in I[t]],fill=c)
    im.save(sys.argv[2])
