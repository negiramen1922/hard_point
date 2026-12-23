# Build the two big bomber bugs and the hive parts (2026-12-23) from their Tripo GLBs: models/megat, juggb, hivec (core shut), hiveo (core open), hivech (chimney) + the light versions <id>L.
# Usage: python3 tools/bomber-hive.py <out folder>      (then copy the files to models/ and run tools/asset-hash.py)
# The bugs get their walk weights here, from the shape (rig: x = leg weight, y = gait phase, z = sac pulse; what RIG_GLSL.drone moves): the small bomber's rig
# does not fit them (nearest-vertex copy mixes the sac and the legs). The two hive cores get their claws' weights (x = how far up the claw, y = the way the claw faces / 2pi,
# z = the radius of its root): hvMat's uBd bends each claw round its root (+ in / - out).
import json,base64,io,sys,os,subprocess,tempfile,numpy as np
from PIL import Image,ImageFilter
T=os.path.dirname(os.path.abspath(__file__));S=os.path.join(T,'..','docs','design','tripo');out=sys.argv[1];os.makedirs(out,exist_ok=True)
py=lambda *a:subprocess.run(['python3',*a],check=True,stdout=subprocess.DEVNULL)
b64=lambda x:base64.b64encode(x.tobytes()).decode()
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
#   id      glb                 tex  em  tris  light
SRC=[('megat','megaton_v1',512,512,6000,1500),('juggb','juggernaut_bug_v1',768,512,7500,2000),('hivec','hive_closed_v1',768,0,7000,2200),('hiveo','hive_open_v1',768,512,7500,2500),('hivech','hive_chimney_v1',512,256,3600,900)]
for id,src,px,epx,tris,lt in SRC:
    d=tempfile.mkdtemp();f=d+'/'+id+'.json';py(T+'/glb2model.py',f'{S}/{src}_hd.glb',f,str(px));py(T+'/compress-models.py',d,d,'95','95');py(T+'/decimate-model.py',f,f,str(tris))
    n=json.load(open(f));q=n['parts']['body'] if 'parts' in n else n
    dq=lambda s,r,k:np.array(r[:k])+np.frombuffer(base64.b64decode(s),'<u2').reshape(-1,k)/65535*(np.array(r[k:])-np.array(r[:k]))
    P=dq(q['pq'],q['pr'],3);D={'p':b64(P.astype('<f4')),'u':b64(dq(q['uq'],q['ur'],2).astype('<f4')),'i':q['i'],'tex':n['tex'],'bmin':[float(v) for v in P.min(0)],'bmax':[float(v) for v in P.max(0)]}
    x,y,z=P.T;ax=np.abs(x)
    if id in('megat','juggb'):
        if id=='megat':# thin legs spread at 45 degrees from under the ball: outside the ball (r .82 round (0,.15,-.1)), below its middle
            out_=np.sqrt(x*x+(y-.15)**2+(z+.1)**2);w=st(.80,1.12,out_)*st(-.2,-.34,y)*st(.42,.6,ax);sac=st(-.45,-.05,y)*(1-w)*(1-st(.72,.85,z)*st(.0,-.2,y))
        else:# pillar legs at the corners: weight grows downward from the hip
            w=st(.02,-.62,y)*st(.34,.5,ax);sac=st(-.15,.2,y)*(1-w)
        ph=np.where((x>0)==(z>0),0,128)
        G=np.zeros((len(P),4),'u1');G[:,0]=np.round(w*255);G[:,1]=np.where(w>0,ph,0);G[:,2]=np.round(sac*150);D['g']=b64(G)
    if id in('hivec','hiveo'):
        I=np.frombuffer(base64.b64decode(q['i']),'<u2').reshape(-1,3);_,wd=np.unique(np.round(P,3),axis=0,return_inverse=True);wd=wd.ravel()
        y0=-.1 if id=='hiveo' else .31;par=np.arange(wd.max()+1)
        def fd(a):
            while par[a]!=a:par[a]=par[par[a]];a=par[a]
            return a
        for t in I:
            if (y[t]>y0).all():
                a,b_,c=[fd(wd[v]) for v in t];par[b_]=a;par[fd(c)]=a
        up=y>y0;cp=np.array([fd(k) for k in wd]);claws=[];cl=np.full(len(P),-1)
        for k in np.unique(cp[up]):
            m=up&(cp==k)
            if m.sum()<12:continue
            cx,cz=x[m].mean(),z[m].mean();rr=np.hypot(cx,cz)
            if rr<.16:continue   # the core itself
            cl[m]=len(claws);claws.append(np.arctan2(cx,cz))
        print(id,'claws at',[int(np.degrees(a)) for a in claws]);ca=np.array(claws);az=np.arctan2(x,z);r_=np.hypot(x,z)
        near=np.abs((az[:,None]-ca[None]+np.pi)%(2*np.pi)-np.pi).argmin(1);lo=(~up)&(r_>(.4 if id=='hiveo' else np.interp(y,[.1,.3],[.4,.24])));cl[lo]=near[lo]
        w=st(-.3,.62,y)*(cl>=0);G=np.zeros((len(P),4),'u1');G[:,0]=np.round(w*255);G[:,1]=np.round((ca[np.maximum(cl,0)]/(2*np.pi)%1)*255);G[:,2]=int(.5*255);D['g']=b64(G)
    if epx:
        A=np.asarray(Image.open(io.BytesIO(base64.b64decode(n['tex'].split(',')[1]))).convert('RGB')).astype(float);r,g,b=A[...,0],A[...,1],A[...,2]
        if id=='hiveo':m=np.clip((r-b-75)/60,0,1)*np.clip((r-1.5*b-60)/40,0,1)*(r>135)   # the lava red core and cracks; the wine-violet shell stays dark
        else:m=np.clip((r-b-90)/50,0,1)*(r>170)*(g>50)
        if id in('megat','juggb'):m=np.maximum(m,np.clip((np.minimum(g,b)-r*1.3)/50,0,1)*(b>110))   # teal eyes and knees
        m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float)/255
        em=Image.fromarray((A*m[...,None]).clip(0,255).astype(np.uint8)).resize((epx,epx),Image.LANCZOS);t=io.BytesIO();em.save(t,'PNG');D['em']='data:image/png;base64,'+base64.b64encode(t.getvalue()).decode();print(id,'glow %.1f%%'%(100*(m>.2).mean()))
    json.dump(D,open(f,'w'),separators=(',',':'));py(T+'/compress-models.py',d,out,'80','80');py(T+'/decimate-model.py',f'{out}/{id}.json',f'{out}/{id}L.json',str(lt),'--notex')
    for k in(id,id+'L'):q=json.load(open(f'{out}/{k}.json'));print(k,os.path.getsize(f'{out}/{k}.json')//1024,'KB',len(base64.b64decode(q['i']))//6,'tris',list(q))
