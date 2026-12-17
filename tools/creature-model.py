# Replace an alien's model (models/<id>.json, top-level format with a 'g' rig) with a new Tripo GLB of the same design.
# Usage: python3 tools/creature-model.py <new.glb or glb2model .json> <old models/<id>.json> <out.json> <tex px> <turn deg> [tris] [glow spec] [preview.png]
#   turn deg : turn the new mesh around y so it faces +z like the old one (0, 90, 180, -90)
#   tris     : reduce to this many triangles first (tools/decimate-model.py), 0 = keep
#   glow spec: comma list of mode:gain for the emissive map, e.g. "orange:1.5,cyan:1.4" (orange, cyan, green, yellow, purple)
#   preview  : top / side point clouds of old and new (colour = leg weight rig.x) to check the fit
# The new mesh is centred and scaled to the old one's box, then every vertex takes the rig of the nearest old vertex
# (rig = leg weight, gait phase, tail/sac, head — what the vertex shader in RIG_GLSL moves). Compress afterwards:
#   python3 tools/compress-models.py <folder> models 80 80 <id if 768px>
import json,base64,io,sys,os,subprocess,tempfile,numpy as np
from PIL import Image,ImageFilter,ImageDraw
glb,old,out,TS,turn=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),float(sys.argv[5])
tris=int(sys.argv[6]) if len(sys.argv)>6 else 0;glow=sys.argv[7] if len(sys.argv)>7 else '';prev=sys.argv[8] if len(sys.argv)>8 else ''
T=os.path.dirname(os.path.abspath(__file__));tmp=tempfile.mkdtemp()
if glb.endswith('.json'):import shutil;shutil.copy(glb,tmp+'/a.json')   # an already converted (and hand-fixed) model, e.g. from tools/design/cut-box.py
else:subprocess.run(['python3',T+'/glb2model.py',glb,tmp+'/a.json',str(TS)],check=True,stdout=subprocess.DEVNULL)
if tris:
    subprocess.run(['python3',T+'/compress-models.py',tmp,tmp,'95','95'],check=True,stdout=subprocess.DEVNULL)
    subprocess.run(['python3',T+'/decimate-model.py',tmp+'/a.json',tmp+'/a.json',str(tris)],check=True)
n=json.load(open(tmp+'/a.json'));q=n['parts']['body']
def f32(s,k):return np.frombuffer(base64.b64decode(s),'<f4').reshape(-1,k).astype('f8')
def dq(s,r,k):
    a=np.frombuffer(base64.b64decode(s),'<u2').reshape(-1,k).astype('f8');return np.array(r[:k])+a/65535*(np.array(r[k:])-np.array(r[:k]))
P=f32(q['p'],3) if 'p' in q else dq(q['pq'],q['pr'],3);U=f32(q['u'],2) if 'u' in q else dq(q['uq'],q['ur'],2)
I=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').astype('i8')
a=np.radians(turn);c,s=np.cos(a),np.sin(a);P=np.stack([P[:,0]*c+P[:,2]*s,P[:,1],-P[:,0]*s+P[:,2]*c],1)
o=json.load(open(old));OP=dq(o['pq'],o['pr'],3) if 'pq' in o else f32(o['p'],3);G=np.frombuffer(base64.b64decode(o['g']),'u1').reshape(-1,4)
# fit the new box into the old box (uniform scale by the longest side, centres matched)
lo,hi=P.min(0),P.max(0);olo,ohi=OP.min(0),OP.max(0);k=(ohi-olo).max()/(hi-lo).max();P=(P-(lo+hi)/2)*k+(olo+ohi)/2
NG=np.zeros((len(P),4),'u1')
for i in range(0,len(P),512):
    d=((P[i:i+512,None,:]-OP[None,:,:])**2).sum(-1);NG[i:i+512]=G[d.argmin(1)]
# one gait phase per leg: the nearest-vertex copy can mix two legs' phases where they pass close, so group the leg vertices
# by their direction around the body (k = LEGS, env) and give each group the circular mean of its copied phases
LEGS=os.environ.get('LEGS','0')
if LEGS=='old':
    # the old model has one exact phase per leg: take the direction of each old leg (around the legs' centre) and give every
    # new leg vertex the phase of the old leg pointing the same way
    ol=G[:,0]>150;oc=OP[ol][:,[0,2]].mean(0);phs=np.unique(G[ol,1]);oa=[]
    for ph in phs:
        m=ol&(G[:,1]==ph);v=OP[m][:,[0,2]].mean(0)-oc;oa.append(np.arctan2(v[0],v[1]))
    oa=np.array(oa);nl=NG[:,0]>0;nc=P[NG[:,0]>150][:,[0,2]].mean(0);na_=np.arctan2(P[:,0]-nc[0],P[:,2]-nc[1])
    j=np.abs(((na_[:,None]-oa[None,:])+np.pi)%(2*np.pi)-np.pi).argmin(1);NG[nl,1]=phs[j[nl]]
    print('legs (deg, phase):',[(int(np.degrees(x)),int(y)) for x,y in zip(oa,phs)])
    LEGS='0'
LEGS=int(LEGS)
if LEGS:
    ang=np.arctan2(P[:,0],P[:,2]);lg=NG[:,0]>80;cen=np.linspace(-np.pi,np.pi,LEGS,endpoint=False)+np.pi/LEGS
    for it in range(30):
        dd=np.abs(((ang[lg,None]-cen[None,:])+np.pi)%(2*np.pi)-np.pi);lab=dd.argmin(1)
        for j in range(LEGS):
            m=lab==j
            if m.any():cen[j]=np.arctan2(np.sin(ang[lg][m]).mean(),np.cos(ang[lg][m]).mean())
    ph=np.zeros(LEGS)
    for j in range(LEGS):
        m=lab==j;t=NG[lg][m,1].astype(float)/256*2*np.pi;w=NG[lg][m,0].astype(float)
        ph[j]=(np.arctan2((np.sin(t)*w).sum(),(np.cos(t)*w).sum())/(2*np.pi))%1 if m.any() else 0
    al=np.abs(((ang[:,None]-cen[None,:])+np.pi)%(2*np.pi)-np.pi).argmin(1);hasw=NG[:,0]>0
    NG[hasw,1]=np.round(ph[al[hasw]]*256).astype(int)%256
    print('legs (deg, phase):',[(int(np.degrees(c)),round(p_,2)) for c,p_ in zip(cen,ph)])
e=lambda x:base64.b64encode(x.tobytes()).decode()
D={'p':e(P.astype('<f4')),'u':e(U.astype('<f4')),'i':e(I.astype('<u2')),'tex':n['tex'],'g':e(NG),'bmin':[float(x) for x in P.min(0)],'bmax':[float(x) for x in P.max(0)]}
if 'g2' in o:print('note: the old model also has g2 (not transferred)')
if glow:
    im=Image.open(io.BytesIO(base64.b64decode(n['tex'].split(',')[1]))).convert('RGB');A=np.asarray(im).astype(float);r,g,b=A[...,0],A[...,1],A[...,2];W=np.zeros(r.shape)
    for sp in glow.split(','):
        m,gn=sp.split(':');gn=float(gn)
        if m=='orange':w=np.clip((r-b-120)/60,0,1)*(r>200)*(g>90)
        elif m=='cyan':w=np.clip((np.minimum(g,b)-r*1.3)/60,0,1)*(b>120)
        elif m=='green':w=np.clip((g-np.maximum(r,b)*1.1)/50,0,1)*(g>140)
        elif m=='yellow':w=np.clip((np.minimum(r,g)-b*1.4-60)/50,0,1)*(g>150)
        elif m=='purple':w=np.clip((np.minimum(r*1.2,b)-g-60)/50,0,1)*(b>130)   # violet glow (the rock beetle's eyes, throat and back)
        else:raise SystemExit('glow mode?')
        W=np.maximum(W,np.clip(w*gn,0,1))
    W=np.asarray(Image.fromarray((W*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float)/255
    em=(A*W[...,None]).clip(0,255).astype(np.uint8);t=io.BytesIO();Image.fromarray(em).save(t,'PNG');D['em']='data:image/png;base64,'+base64.b64encode(t.getvalue()).decode()
    print('glow pixels %.1f%%'%(100*(W>.2).mean()))
json.dump(D,open(out,'w'),separators=(',',':'))
print(len(P),'verts',len(I)//3,'tris; rig from',len(OP),'old verts')
if prev:
    S=300;im=Image.new('RGB',(S*4,S),'white');dr=ImageDraw.Draw(im)
    for j,(Q,GG) in enumerate([(OP,G),(P,NG)]):
        for v,(ax,ay) in enumerate([(2,0),(2,1)]):
            ox=(j*2+v)*S
            for p_,gg in zip(Q[::2],GG[::2]):
                x=ox+S/2+p_[ax]*S*.48;y=S/2-p_[ay]*S*.48*(1 if ay==1 else -1);col=(int(gg[0]),60,int(255-gg[0])) if gg[2]<100 else (0,200,0)
                dr.point((x,y),fill=col)
    im.save(prev)
