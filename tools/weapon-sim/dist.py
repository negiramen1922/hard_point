"""距離ごとの3場面：小さな敵1体・群れ・大きな敵1体。python3 dist.py <武器名> → res/d_<武器名>.json"""
import sys,os,json,math,random
sys.argv,name=[sys.argv[0]],sys.argv[1]
from sim import W,P,E,run
HERE=os.path.dirname(os.path.abspath(__file__))
DM=[25,50,100,150,200,250,300]  # m
SEEDS=range(4)
def cluster(cx,hp,seed,N=20,R=12):
  r=random.Random(seed);L=[]
  while len(L)<N:
    a=r.random()*math.tau;q=R*math.sqrt(r.random());x=cx+q*math.cos(a);z=q*math.sin(a)
    if all(math.hypot(x-e.x,z-e.z)>3.0 for e in L):L.append(E(x,z,hp))
  return L
def avg(f):
  v=[f(s) for s in SEEDS];return sum(v)/len(v)
base=W[name];out={'c':base['c'],'test':base.get('test',0),'dist':DM}
for tag,w in (('now',dict(base)),('new',{**base,**P.get(name,{})})):
  if tag=='new' and name not in P:continue
  if name=='Gemini':w['H']=0 if tag=='now' else w['H']
  o={}
  for dm in DM:
    d=dm/2.5
    # 小さな敵（ドローン HP5,000・半径1.55）：10秒で入るダメージ（倒れない的）と、1体を倒すまでの秒数
    sd=avg(lambda s:run(w,'static',T=10,dt=.02,horde=[E(d,0,1e12,1.55)],seed=s)[1])
    tk=[run(w,'static',T=30,dt=.01,horde=[E(d,0,5000,1.55)],seed=s)[0] for s in SEEDS]
    # 群れ（20体・HP8,500・半径2.7、半径30mのかたまり。手前の端がその距離）：10秒で入るダメージの合計（倒れない的・動かない）と、向かってくる群れを全部倒すまでの秒数・近寄られた数
    gd=avg(lambda s:run(w,'static',T=10,dt=.02,horde=cluster(d+12,1e12,s),seed=s)[1])
    gc=[run(w,'horde',T=60,dt=.02,horde=cluster(d+12,8500,s),seed=s) for s in SEEDS]
    gn=sum(g[1] for g in gc)/len(gc);gc=[g[0] for g in gc]
    # 大きな敵（半径6＝15m、倒れない）：30秒で入るダメージ
    bd=avg(lambda s:run(w,'static',T=30,dt=.02,horde=[E(d,0,1e12,6)],seed=s)[1])
    o[dm]=dict(sd=round(sd),ttk=None if None in tk else round(sum(tk)/len(tk),2),gd=round(gd),gc=None if None in gc else round(sum(gc)/len(gc),1),gn=round(gn,1),bd=round(bd))
  out[tag]=o
json.dump(out,open(os.path.join(HERE,'res','d_'+name.replace(' ','_')+'.json'),'w'))
print(name,'ok',flush=True)
