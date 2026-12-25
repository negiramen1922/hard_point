# Split a GPT 2x2 turnaround sheet into four 1024px views for Tripo (front / right / back / q = 3/4 front), all at one scale.
# Usage: python3 tools/design/split-sheet.py <sheet image> <name> <out folder>   -> <out>/<name>_front.png, _right.png, _back.png, _q.png
#   The split lines default to the middle of the image. When a part crosses the middle (wing tips etc.), move them with
#   env XT (x of the split in the top row), XB (x in the bottom row), YM (y between the rows), in pixels of the sheet.
#   A view printed with "touch edge" is cut off: move the lines and run it again.
#   Name the side view by the way it faces: front of the machine toward the image's right = a RIGHT view (Tripo's Right slot).
#   When it faces image-left, rename the file to _left.png and put it in the Left slot.
import sys,numpy as np
from PIL import Image
src,name,out=sys.argv[1],sys.argv[2],sys.argv[3]
im=Image.open(src).convert('RGB');W,H=im.size;a=np.asarray(im).astype(int)
import os
# the background: white as before, or the sheet's own flat colour (a pale machine is drawn on gray); the views are then padded with that colour
BG=np.median(np.concatenate([a[:12].reshape(-1,3),a[-12:].reshape(-1,3)]),0);PLAIN=BG.min()<240
XT=int(os.environ.get('XT',W//2));XB=int(os.environ.get('XB',W//2));YM=int(os.environ.get('YM',H//2))
Q=[('front',0,0,XT,YM),('right',XT,0,W,YM),('back',0,YM,XB,H),('q',XB,YM,W,H)];bb={}
for n,x0,y0,xe,ye in Q:
  s=a[y0:ye,x0:xe];m=(np.abs(s-BG).max(2)>22) if PLAIN else (s.min(2)<235)
  if PLAIN:m&=(sum(np.roll(m,d,x) for d in(-1,1) for x in(0,1))>=3)   # single specks of the gray do not count
  ys,xs=np.where(m);bb[n]=(x0+xs.min(),y0+ys.min(),x0+xs.max()+1,y0+ys.max()+1)
  print(n,bb[n],'touch edge' if xs.max()>=s.shape[1]-2 or ys.max()>=s.shape[0]-2 or (x0>0 and xs.min()<2) or (y0>0 and ys.min()<2) else '')
S=int(max(max(b[2]-b[0],b[3]-b[1]) for b in bb.values())*1.12)
for n,(x0,y0,x1,y1) in bb.items():
  cx,cy=(x0+x1)/2,(y0+y1)/2;c=Image.new('RGB',(S,S),tuple(int(v) for v in BG) if PLAIN else 'white')
  part=im.crop((x0,y0,x1,y1));c.paste(part,(int(S/2-(x1-x0)/2),int(S/2-(y1-y0)/2)))
  c.resize((1024,1024),Image.LANCZOS).save(f'{out}/{name}_{n}.png')
