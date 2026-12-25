# Build the boss WIDOW's three models from their Tripo GLBs: models/wdbody (body + six legs), wdcore (blue abdomen + cannon), wdpetal (one shell petal, drawn 11 times).
# Usage: python3 tools/widow-model.py <out folder>      (then copy the files to models/ and run tools/asset-hash.py)
# wdbody gets walk weights from its shape (rig: x = leg weight from hip to foot, y = gait phase, w = fangs; RIG_GLSL.widow moves them);
# wdcore gets rig x = how far along the cannon's neck (RIG_GLSL.wdcore bends it up) and z = the round abdomen (swells).
import json,base64,io,sys,os,subprocess,tempfile,numpy as np
T=os.path.dirname(os.path.abspath(__file__));S=os.path.join(T,'..','docs','design','tripo');out=sys.argv[1];os.makedirs(out,exist_ok=True)
py=lambda *a:subprocess.run(['python3',*a],check=True,stdout=subprocess.DEVNULL)
b64=lambda x:base64.b64encode(x.tobytes()).decode()
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
#   id        glb              tex  tris  glow
SRC=[('wdbody','widow_body_v2',768,7500,('cyan','1.6')),('wdcore','widow_core_v1',768,2800,('blue','1')),('wdpetal','widow_petal_v1',512,700,None)]
for id,src,px,tris,glow in SRC:
    d=tempfile.mkdtemp();f=d+'/'+id+'.json';py(T+'/glb2model.py',f'{S}/{src}_hd.glb',f,str(px));py(T+'/compress-models.py',d,d,'95','95');py(T+'/decimate-model.py',f,f,str(tris))
    n=json.load(open(f));q=n['parts']['body']
    dq=lambda s,r,k:np.array(r[:k])+np.frombuffer(base64.b64decode(s),'<u2').reshape(-1,k)/65535*(np.array(r[k:])-np.array(r[:k]))
    P=dq(q['pq'],q['pr'],3);D={'p':b64(P.astype('<f4')),'u':b64(dq(q['uq'],q['ur'],2).astype('<f4')),'i':q['i'],'tex':n['tex'],'bmin':[float(v) for v in P.min(0)],'bmax':[float(v) for v in P.max(0)]}
    x,y,z=P.T;ax=np.abs(x);G=np.zeros((len(P),4),'u1')
    if id=='wdbody':
        fr,re=z>.27,z<0;w=np.where(fr,(ax-.27)/.43,np.where(re,(ax-.25)/.39,(ax-.3)/.66)).clip(0,1)
        A=(x>0)^(~fr&~re)   # tripod gait: front and rear of one side step with the middle of the other
        G[:,0]=np.round(w*255);G[:,1]=np.where(A&(w>0),128,0);G[:,3]=np.round(st(-.08,-.2,y)*st(.38,.46,z)*(ax<.2)*255)
    if id=='wdcore':G[:,0]=np.round(st(.4,.62,z)*255);G[:,2]=np.round((1-st(.2,.5,z))*st(-.68,-.45,y)*255)
    if id!='wdpetal':D['g']=b64(G)
    json.dump(D,open(f,'w'),separators=(',',':'))
    if glow:py(T+'/add-glow.py',f,*glow)
    py(T+'/compress-models.py',d,out,'80','80');r=json.load(open(f'{out}/{id}.json'));print(id,os.path.getsize(f'{out}/{id}.json')//1024,'KB',len(base64.b64decode(r['i']))//6,'tris',list(r))
