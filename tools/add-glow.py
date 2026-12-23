# Bake a glow (emissive) map into a model JSON from its own texture: only the pixels that look like lights are kept.
# Usage: python3 tools/add-glow.py models/<id>.json <mode> <gain>
#   mode red   : red / red-orange lights (Cerberus, Dragoon); flat orange paint stripes are left out
#        amber : warm amber / yellow lights
#        cyan  : cyan lights (Bastion, Juggernaut)
#        blue  : electric-blue lights (Arc Chain); the copper and orange paint stay unlit
#        magenta: pink-magenta glow (big centipede's tail orb)
#        lime  : toxic yellow-green glow (big Muspel)
#        green : pale green repair lights (the repair drone)
# The game reads 'em' (wpMat: emissive white x emissiveMap). The texture itself is not touched, so running it again just replaces 'em'.
import json,base64,io,sys
import numpy as np
from PIL import Image,ImageFilter
f,mode,gain=sys.argv[1],sys.argv[2],float(sys.argv[3])
d=json.load(open(f))
a=np.asarray(Image.open(io.BytesIO(base64.b64decode(d['tex'].split(',')[1]))).convert('RGB')).astype(float)
r,g,b=a[...,0],a[...,1],a[...,2]
if mode=='red':w=np.clip((r-1.6*g-.3*b)/70,0,1)*(r>90)
elif mode=='amber':w=np.clip((np.minimum(r,g*1.2)-b-90)/50,0,1)*(r>225)*(g>165)   # bright yellow-amber lamps; the darker orange paint (g < 165) stays unlit
elif mode=='cyan':w=np.clip((np.minimum(g,b)-r*1.3)/60,0,1)*(b>120)
elif mode=='blue':w=np.clip((b-np.maximum(r*1.15,g*.9)-20)/50,0,1)*(b>150)
elif mode=='lime':w=np.clip((g-b-90)/50,0,1)*(g>175)   # toxic yellow-green glow (big Muspel's sac, eyes, mouth); the olive shell (g < 175) stays unlit
elif mode=='green':w=np.clip((g-np.maximum(r,b)-25)/35,0,1)*(g>150)   # pale green repair lights (the repair drone's cross and lens)
elif mode=='magenta':w=np.clip((np.minimum(r,b*1.15)-g-70)/50,0,1)*(r>170)*(b>130)   # pink-magenta glow (the big centipede's tail orb); the dark red-brown shell stays unlit
else:raise SystemExit('mode?')
w=np.asarray(Image.fromarray((w*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float)/255
e=np.clip(a*w[...,None]*gain,0,255).astype(np.uint8)
bio=io.BytesIO();Image.fromarray(e).save(bio,'JPEG',quality=80)
d['em']='data:image/jpeg;base64,'+base64.b64encode(bio.getvalue()).decode()
json.dump(d,open(f,'w'),separators=(',',':'))
print(f,mode,'lit',round(float((w>.2).mean())*100,2),'% of texels, em',len(d['em'])//1024,'KB')
