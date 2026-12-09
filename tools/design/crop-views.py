# Crop named views out of a free-layout sheet (dark background, labels): same scale for all, padded with the background colour, 1024px.
# Usage: python3 tools/design/crop-views.py <sheet> <name> <out folder> '{"front":[x0,y0,x1,y1],...}'  (boxes in sheet pixels, keep labels outside)
import sys,json,numpy as np
from PIL import Image
src,name,out,boxes=sys.argv[1],sys.argv[2],sys.argv[3],json.loads(sys.argv[4])
im=Image.open(src).convert('RGB');a=np.asarray(im).astype(int);bb={}
for n,(x0,y0,x1,y1) in boxes.items():
    s=a[y0:y1,x0:x1];bg=np.median(np.concatenate([s[:3].reshape(-1,3),s[-3:].reshape(-1,3),s[:,:3].reshape(-1,3),s[:,-3:].reshape(-1,3)]),0)
    m=np.abs(s-bg).max(2)>22;ys,xs=np.where(m);bb[n]=(x0+xs.min(),y0+ys.min(),x0+xs.max()+1,y0+ys.max()+1,tuple(int(v) for v in bg))
    print(n,bb[n][:4],'edge' if xs.min()<1 or ys.min()<1 or xs.max()>=s.shape[1]-2 or ys.max()>=s.shape[0]-2 else '')
S=int(max(max(b[2]-b[0],b[3]-b[1]) for b in bb.values())*1.12)
for n,(x0,y0,x1,y1,bg) in bb.items():
    c=Image.new('RGB',(S,S),bg);c.paste(im.crop((x0,y0,x1,y1)),(int(S/2-(x1-x0)/2),int(S/2-(y1-y0)/2)));c.resize((1024,1024),Image.LANCZOS).save(f'{out}/{name}_{n}.png')
