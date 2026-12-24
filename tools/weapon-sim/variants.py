"""ユーザーの案を比べる（ベヒーモスの爆発、トライデント・ボレーの一斉発射）。python3 variants.py"""
import sys,math,random
sys.argv=[sys.argv[0]]
from sim import W,E,run
def cluster(cx,hp,seed,N=20,R=12):
  r=random.Random(seed);L=[]
  while len(L)<N:
    a=r.random()*math.tau;q=R*math.sqrt(r.random());x=cx+q*math.cos(a);z=q*math.sin(a)
    if all(math.hypot(x-e.x,z-e.z)>3.0 for e in L):L.append(E(x,z,hp))
  return L
def m(w):
  big=sum(run(w,'static',T=30,dt=.02,horde=[E(40,0,1e12,6)],seed=s)[1] for s in range(3))/3/30
  grp=sum(run(w,'static',T=10,dt=.02,horde=cluster(52,1e12,s),seed=s)[1] for s in range(3))/3
  hs=[run(w,'horde',T=60,dt=.02,horde=cluster(72,8500,s),seed=s) for s in range(4)]
  hc=[h[0] for h in hs];cl=None if None in hc else sum(hc)/len(hc);cn=sum(h[1] for h in hs)/len(hs)
  return big,grp,cl,cn
V=[]
B=W['Behemoth']
V+=[('Behemoth','今（爆発半径6・爆風×0.6）',B),
    ('Behemoth','前の案：1発 34,000',{**B,'dmg':34000}),
    ('Behemoth','爆発半径 6→9',{**B,'aoe':9}),
    ('Behemoth','爆発半径 6→9・爆風 ×0.6→×1.0',{**B,'aoe':9,'sp':1.0}),
    ('Behemoth','爆発半径 6→12',{**B,'aoe':12})]
T=W['Trident'];SAL=dict(burst=14,bi=.035,rate=1/1.2)
V+=[('Trident','今（1秒5発で撃ち続ける）',T),
    ('Trident','一斉発射：14発×3回（1.2秒ごと）',{**T,**SAL}),
    ('Trident','一斉発射＋爆発半径 3→4.5',{**T,**SAL,'aoe':4.5}),
    ('Trident','一斉発射＋爆発半径 3→4.5・爆風×0.7→×1.0',{**T,**SAL,'aoe':4.5,'sp':1.0})]
Vo=W['Volley'];SV=dict(burst=8,bi=.06,rate=1,spread=.035,yfull=1)
V+=[('Volley','今（1秒4発・まっすぐ）',Vo),
    ('Volley','一斉発射：8発を一度に',{**Vo,**SV}),
    ('Volley','一斉発射＋爆発半径 4.2→6',{**Vo,**SV,'aoe':6}),
    ('Volley','一斉発射＋爆発半径 4.2→6・爆風×0.7→×1.0',{**Vo,**SV,'aoe':6,'sp':1.0})]
V+=[('Trident','一斉発射＋爆発半径4.5・リロード 6.5→12秒',{**T,**SAL,'aoe':4.5,'rl':12}),
    ('Trident','一斉発射＋爆発半径4.5・爆風×1.0・リロード12秒',{**T,**SAL,'aoe':4.5,'sp':1.0,'rl':12}),
    ('Trident','一斉発射＋爆発半径4.5・爆風×1.0・1発 8,000→5,000',{**T,**SAL,'aoe':4.5,'sp':1.0,'dmg':5000}),
    ('Volley','一斉発射＋爆発半径6・リロード 5→6.5秒',{**Vo,**SV,'aoe':6,'rl':6.5}),
    ('Volley','一斉発射＋爆発半径6・爆風×1.0・リロード6.5秒',{**Vo,**SV,'aoe':6,'sp':1.0,'rl':6.5}),
    ('Volley','一斉発射＋爆発半径5・爆風×0.85・リロード6秒',{**Vo,**SV,'aoe':5,'sp':.85,'rl':6})]
if __name__=='__main__':
  print('武器 | 案 | 大きな敵（100m）1秒あたり | 群れ（100m）10秒のダメージ | 向かってくる群れ（150m〜）全滅 秒 | 近寄られた')
  only=sys.argv[1:] if len(sys.argv)>1 else None
  for n,lab,w in V:
    big,grp,cl,cn=m(w)
    print(f"{n} | {lab} | {big:,.0f} | {grp/1e4:.1f}万 | {'―' if cl is None else f'{cl:.1f}'} | {cn:.1f}",flush=True)
