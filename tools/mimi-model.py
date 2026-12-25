# Mimi (the drone) and her skins: one Tripo GLB -> models/w_<id>.json, cut into the parts that move, with a glow image.
#   mimi      body + earL / earR (turn round their hinge)
#   mimi_old  the old-time drone: body + propL / propR (spin; "ax" in the file = centre and axis)
#   mimi_tv   the television: body + earL / earR (the antennas); "face" = the shape of the screen, the game draws the face on it
#   mimi_ring the halo: body (ball and axles) + ring (turns round the axles); "groove" = the circle of the unlit strip on its back
# Usage: python3 tools/mimi-model.py <out folder> [id ...]      (then copy to models/ and run tools/asset-hash.py)
import json,base64,io,sys,os,subprocess,tempfile,numpy as np
from PIL import Image,ImageFilter,ImageDraw
T=os.path.dirname(os.path.abspath(__file__));out=sys.argv[1];os.makedirs(out,exist_ok=True)
GLB={'mimi':'mimi_v1','mimi_old':'mimi_sk1_v1','mimi_tv':'mimi_tv_v1','mimi_ring':'mimi_ring_v1'};PX=768
py=lambda *a:subprocess.run(['python3',*a],check=True,stdout=subprocess.DEVNULL);b64=lambda x:base64.b64encode(x.tobytes()).decode()
class M:   # a mesh whose parts are cut off one after another
    def __init__(s,P,U,I,dk):s.P,s.U,s.I,s.dk=P,U,I,dk
    def cut(s,F):   # takes the part with F > 0 away; triangles across the border are cut where F = 0, so neighbours still meet
        P=[*s.P];U=[*s.U];f=list(F(s.P));tr=[];te=[]
        def mid(i,j):
            if f[i]>f[j]:i,j=j,i
            a,b=0.,1.
            for _ in range(18):
                c=(a+b)/2
                if F((P[i]+(P[j]-P[i])*c)[None])[0]>0:b=c
                else:a=c
            P.append(P[i]+(P[j]-P[i])*b);U.append(U[i]+(U[j]-U[i])*b);f.append(0.);return len(P)-1
        for t in s.I:
            e=[f[v]>0 for v in t];k=sum(e)
            if k in(0,3):tr.append(list(t));te.append(k==3);continue
            o=e.index(k==1);a,b,c=t[o],t[(o+1)%3],t[(o+2)%3];m,n=mid(a,b),mid(a,c);tr+=[[a,m,n],[m,b,c],[m,c,n]];te+=[k==1,k!=1,k!=1]
        s.P=np.array(P);s.U=np.array(U);tr=np.array(tr);te=np.array(te);s.cap0=np.array([v<=0 and v==0 for v in f]);r=s.out(tr[te]);k=s.capped(tr[~te]);s.I=k;return r
    def capped(s,t):   # closes the holes the cut left (only loops that lie on the cut)
        _,w=np.unique(np.round(s.P,4),axis=0,return_inverse=True);w=w.ravel();E={}
        for a in t:
            for k in range(3):E[(w[a[k]],w[a[(k+1)%3]])]=a[k]
        nx={k[0]:(k[1],v) for k,v in E.items() if (k[1],k[0]) not in E};used=set();V=[];X=[];b0=len(s.P)
        for q in list(nx):
            if q in used:continue
            L=[];c=q
            while c in nx and c not in used:used.add(c);L.append(nx[c][1]);c=nx[c][0]
            if len(L)<3 or s.cap0[L].mean()<.6:continue
            b=b0+len(V);V+=[s.P[i] for i in L]+[s.P[L].mean(0)];X+=[[b+(k+1)%len(L),b+k,b+len(L)] for k in range(len(L))]
        if V:s.P=np.vstack([s.P,V]);s.U=np.vstack([s.U,np.repeat(s.dk[None],len(V),0)]);s.cap0=np.r_[s.cap0,np.zeros(len(V),bool)];t=np.vstack([t,X])
        return t.astype(int)
    def out(s,t):t=s.capped(t);return s.pack(t)
    def pack(s,t):
        k,i=np.unique(t,return_inverse=True);p=s.P[k];print('  part',len(t),'tris',p.min(0).round(2),p.max(0).round(2));return{'p':b64(p.astype('<f4')),'u':b64(s.U[k].astype('<f4')),'i':b64(i.astype('<u2'))}
for ID in(sys.argv[2:] or list(GLB)):
    d=tempfile.mkdtemp();f=f'{d}/w_{ID}.json';py(T+'/glb2model.py',f'{T}/../docs/design/tripo/{GLB[ID]}_hd.glb',f,str(PX));n=json.load(open(f));q=n['parts']['body']
    P=np.frombuffer(base64.b64decode(q['p']),'<f4').reshape(-1,3).astype(float);U=np.frombuffer(base64.b64decode(q['u']),'<f4').reshape(-1,2).astype(float);I=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').reshape(-1,3).astype(int)
    A=np.asarray(Image.open(io.BytesIO(base64.b64decode(n['tex'].split(',')[1]))).convert('RGB')).astype(float);h=len(A);R_,G_,B_=A[...,0],A[...,1],A[...,2]
    lum=np.array([A.sum(2)[int(v%1*h)%h,int(u%1*h)%h] for u,v in U]);dk=U[int(np.argmin(np.where(lum>40,lum,999)))];parts={};extra={};print(ID)
    cyan=np.clip((np.minimum(G_,B_)-R_*1.35-25)/50,0,1)*(B_>110)
    def where(sel):   # the texels of the triangles sel
        im=Image.new('L',(h,h));dr=ImageDraw.Draw(im)
        for t in I[sel]:dr.polygon([tuple(U[v]*h) for v in t],fill=255)
        return np.asarray(im.filter(ImageFilter.MaxFilter(3)))/255.
    c_=P[I].mean(1)
    if ID=='mimi_tv':   # Tripo made one thruster longer than the other: bring both to the same length
        near=lambda sx:(P[:,0]*sx>.0)&(P[:,2]<-.40)&(np.abs(P[:,0])<.4)
        lo=[P[(P[:,0]*sx>.06)&(P[:,2]<-.40)][:,2].min() for sx in(-1,1)];k=int(np.argmin(lo));m=near((-1,1)[k])|((P[:,2]<lo[1-k]-.004)&(np.abs(P[:,0])<.4));P[m,2]=-.40+(P[m,2]+.40)*(lo[1-k]+.40)/(lo[k]+.40);print('  thrusters',lo)
    if ID=='mimi':
        glow=cyan;ms=M(P,U,I,dk);HY,HZ,HR=-.09,.105,.25
        for nm,sx in(('earL',-1),('earR',1)):
            def F(p,sx=sx):
                x,y,z=p.T;return np.minimum(np.minimum(np.hypot(y-HY,z-HZ)-HR,x*sx-np.where(y>.19,.575+(y-.2)*.22,.605)),y+.02)
            parts[nm]=ms.cut(F)
    if ID=='mimi_tv':
        glow=cyan;ms=M(P,U,I,dk);extra['ax']={}
        for nm,sx in(('earL',-1),('earR',1)):
            s2=P[(P[:,0]*sx>.4)&(P[:,1]>.78)];a=(s2.max(0)+s2.min(0))/2;c=np.array([sx*.10,.34,.195]);ax=a-c;ax/=np.linalg.norm(ax);print('  rod',ax.round(3),'ball',a.round(3))
            extra['ax'][nm]={'c':[float(v) for v in c],'n':[float(v) for v in ax]}
            parts[nm]=ms.cut(lambda p,sx=sx,c=c,ax=ax:np.minimum(np.minimum((p-c)@ax-.07,p[:,0]*sx-.03),.17-np.linalg.norm((p-c)-((p-c)@ax)[:,None]*ax,axis=1)))
        # the screen: a smooth surface z = a + bx + cy + dx^2 + ey^2 + fxy through the middle of the glass
        k=(c_[:,2]>.5)&(c_[:,0]>-.45)&(c_[:,0]<.24)&(c_[:,1]>-.53)&(c_[:,1]<.0);t=P[I[k]];ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);g=np.random.default_rng(0);t=t[g.choice(len(t),6000,p=ar/ar.sum())];X=(t*g.dirichlet([1,1,1],6000)[...,None]).sum(1)
        for _ in range(6):x,y,z=X.T;C=np.c_[np.ones(len(x)),x,y,x*x,y*y,x*y];co=np.linalg.lstsq(C,z,rcond=None)[0];e=np.abs(C@co-z);X=X[e<max(.004,np.quantile(e,.93))]
        print('  screen z',z.min().round(3),z.max().round(3),'fit err',e.max().round(4),len(X));extra['face']={'z':[float(v) for v in co],'b':[-.50,-.57,.28,.04]}
    if ID=='mimi_ring':
        glow=np.clip((np.minimum(G_,B_)-R_*1.12-12)/35,0,1)*np.clip((B_-110)/60,0,1);ms=M(P,U,I,dk);m=(np.abs(P[:,0])>.56)&(np.abs(P[:,0])<.70)&(np.abs(P[:,1]+.12)<.2);c=(P[m].max(0)+P[m].min(0))/2;c[0]=0;print('  axle',c.round(3),(np.ptp(P[m],0)/2).round(3));extra['ax']={'ring':{'c':[float(v) for v in c],'n':[1,0,0]}}
        # the dark groove on the back of the ring: its plane, centre and radius
        k=np.linalg.norm(c_-c,axis=1)>.74;g=A.sum(2);uc=U[I].mean(1);k&=np.array([g[int(v*h)%h,int(u*h)%h]<200 for u,v in uc])&(np.abs(c_[:,1]+.1)<.62);q=c_[k]
        for _ in range(8):
            o=q.mean(0);nn=np.linalg.svd(q-o)[2][2];nn*=np.sign(nn[2]);a=np.cross([0,1,0],nn);a/=np.linalg.norm(a);b=np.cross(nn,a);X,Y=(q-o)@a,(q-o)@b;z=np.linalg.lstsq(np.c_[2*X,2*Y,np.ones(len(X))],X*X+Y*Y,rcond=None)[0];o=o+a*z[0]+b*z[1];rad=np.sqrt(z[2]+z[0]**2+z[1]**2);e=np.abs((q-o)@nn)+np.abs(np.linalg.norm(q-o,axis=1)-rad);q=q[e<=max(.03,np.quantile(e,.9))]
        print('  groove',o.round(3),nn.round(3),rad.round(3),len(q),e.max().round(3));extra['groove']={'c':[float(v) for v in o],'n':[float(v) for v in nn],'r':float(rad)}
        parts['ring']=ms.cut(lambda p:np.linalg.norm((p-o)-((p-o)@nn)[:,None]*nn,axis=1)-.67)
    if ID=='mimi_old':
        extra['ax']={};ms=M(P,U,I,dk);N=np.cross(P[I][:,1]-P[I][:,0],P[I][:,2]-P[I][:,0]);ar=np.linalg.norm(N,axis=1)+1e-12;N/=ar[:,None]
        for nm,sx,n0,c0 in(('propL',-1,[.13,.98,.1],[-.68,.056,-.007]),('propR',1,[-.15,.975,.12],[.678,.04,.04])):
            ax=np.array(n0,float);ax/=np.linalg.norm(ax);c=np.array(c0,float)
            for _ in range(8):   # the inside wall of the ring gives the axis (its faces look at it) and the centre
                v=c_-c;t=v@ax;r=v-t[:,None]*ax;rr=np.linalg.norm(r,axis=1);w=(rr>.17)&(rr<.26)&(np.abs(t+.1)<.1)&((N*r).sum(1)/np.maximum(rr,1e-6)<-.8)
                e,V=np.linalg.eigh((N[w]*ar[w,None]).T@N[w]);ax=V[:,0]*np.sign(V[1,0]);a=np.cross(ax,[0,0,1]);a/=np.linalg.norm(a);b=np.cross(ax,a);p=P[np.unique(I[w])]-c;X,Y=p@a,p@b;z=np.linalg.lstsq(np.c_[2*X,2*Y,np.ones(len(X))],X*X+Y*Y,rcond=None)[0];c=c+a*z[0]+b*z[1];rad=np.sqrt(z[2]+z[0]**2+z[1]**2)
            # the hub stands a little off the ring's centre: spin it round the hub
            p=P-c;t=p@ax;r=np.linalg.norm(p-t[:,None]*ax,axis=1);m=(r<.075)&(t>-.03)&(np.abs(p[:,0])<.2);q0=p[m]-t[m][:,None]*ax;hb=c+(q0@a).max()/2*a+(q0@a).min()/2*a+(q0@b).max()/2*b+(q0@b).min()/2*b
            print('  ring',nm,'axis',ax.round(3),'centre',c.round(3),'r',rad.round(3),'hub off',np.linalg.norm(hb-c).round(3),'h of the hub top',t[m].max().round(3))
            H,_=np.histogram(t[(r<.16)&(r>.09)],np.arange(-.3,.1,.02));print('   blades/struts by height',list(zip(np.arange(-.3,.08,.02).round(2).tolist(),H.tolist())))
            hub=hb
            extra['ax'][nm]={'c':[float(v) for v in hub],'n':[float(v) for v in ax]};HC={'propL':-.12,'propR':-.12}[nm]
            parts[nm]=ms.cut(lambda p,c=c,ax=ax,HC=HC,rad=rad:(lambda t,r:np.minimum(rad-.02-r,t-HC))((p-c)@ax,np.linalg.norm((p-c)-((p-c)@ax)[:,None]*ax,axis=1)))
        lens=(c_[:,2]>.5)&(np.abs(c_[:,0])<.32);lamp=(np.abs(c_[:,0])>.5)&(c_[:,2]<-.12)
        wl=where(lamp)*np.clip((R_-150)/40,0,1)*np.clip((G_-90)/40,0,1)*np.clip((R_-B_-50)/50,0,1)   # the two lamps at the back are the gauge: dark glass here, the game lights them
        yel=where((np.abs(c_[:,0])>.5)&(c_[:,1]<.03)&(c_[:,2]<-.19));wl*=yel
        glow=np.clip((R_-120)/60,0,1)*np.clip((G_-60)/60,0,1)*np.clip((R_-B_-50)/50,0,1)*where(lens&(c_[:,2]>.52))
        A*=1-.8*wl[...,None];t=io.BytesIO();Image.fromarray(A.astype('u1')).save(t,'PNG');n['tex']='data:image/png;base64,'+base64.b64encode(t.getvalue()).decode()
    parts['body']=ms.pack(ms.I)
    m=np.asarray(Image.fromarray((glow*255).astype('u1')).filter(ImageFilter.GaussianBlur(1))).astype(float)/255;print('  glow %.1f%%'%(100*(m>.2).mean()))
    t=io.BytesIO();Image.fromarray((A*m[...,None]).clip(0,255).astype('u1')).resize((256,256),Image.LANCZOS).save(t,'PNG')
    json.dump({'parts':parts,'tex':n['tex'],'em':'data:image/png;base64,'+base64.b64encode(t.getvalue()).decode(),'bmin':n['bmin'],'bmax':n['bmax'],**extra},open(f,'w'));py(T+'/compress-models.py',d,out,'82','80')
    print(' ',os.path.getsize(f'{out}/w_{ID}.json')//1024,'KB',[k for k in json.load(open(f'{out}/w_{ID}.json'))])
