# Tripo GLB (one textured mesh) -> game model JSON (parts.body with float p/u, uint16/32 i, tex as data URL).
# Usage: python3 tools/glb2model.py <in.glb> <out.json> [texture px, default 1024]
# Centres the mesh and scales it so its largest half-size is 1 (the game fits models by their box). Compress afterwards with compress-models.py.
import json,struct,base64,io,sys,numpy as np
from PIL import Image
src,dst=sys.argv[1],sys.argv[2];TS=int(sys.argv[3]) if len(sys.argv)>3 else 1024
b=open(src,'rb').read();jl=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+jl]);bo=20+jl;bl=struct.unpack('<I',b[bo:bo+4])[0];bin_=b[bo+8:bo+8+bl]
CT={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(k):
    a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(bin_,CT[a['componentType']],a['count']*NC[a['type']],o).reshape(a['count'],-1)
pr=j['meshes'][0]['primitives'][0];P=acc(pr['attributes']['POSITION']).astype('<f4');U=acc(pr['attributes']['TEXCOORD_0']).astype('<f4');I=acc(pr['indices']).ravel()
lo,hi=P.min(0),P.max(0);c=(lo+hi)/2;s=1/max((hi-lo)/2);P=((P-c)*s).astype('<f4')
v=j['bufferViews'][j['images'][0]['bufferView']];im=Image.open(io.BytesIO(bin_[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])).convert('RGB')
if im.size[0]>TS:im=im.resize((TS,TS),Image.LANCZOS)
t=io.BytesIO();im.save(t,'PNG')
e=lambda a:base64.b64encode(a.tobytes()).decode()
big=len(P)>65535
part={'p':e(P),'u':e(U),'i':e(I.astype('<u4' if big else '<u2'))}
if big:part['i32']=1
json.dump({'parts':{'body':part},'tex':'data:image/png;base64,'+base64.b64encode(t.getvalue()).decode(),'bmin':[float(x) for x in P.min(0)],'bmax':[float(x) for x in P.max(0)]},open(dst,'w'))
print(len(P),'verts',len(I)//3,'tris',im.size)
