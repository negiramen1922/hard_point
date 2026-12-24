import sys,math,random;sys.argv=[sys.argv[0]]
from sim import W,E,run
def cl(cx,hp,seed,R,sp,N=20):
  r=random.Random(seed);L=[]
  while len(L)<N:
    a=r.random()*math.tau;q=R*math.sqrt(r.random());x=cx+q*math.cos(a);z=q*math.sin(a)
    if all(math.hypot(x-e.x,z-e.z)>sp for e in L):L.append(E(x,z,hp))
  return L
I={**W['Inferno'],'mz':4.9}
for lab,R,sp in [('ぎっしり（間7.5m）',12,3),('ふつう（間15m）',20,6),('ばらばら（間25m）',30,10)]:
  row=[]
  for n,w in [('Inferno 今',I),('Inferno 3体まで',{**I,'pmax':3}),('Behemoth',W['Behemoth']),('Volley',W['Volley']),('Trident',W['Trident'])]:
    g=sum(run(w,'static',T=10,dt=.02,horde=cl(40+R,1e12,s,R,sp),seed=s)[1] for s in range(3))/3
    row.append(f"{n} {g/1e4:.0f}万")
  print(lab,' | '.join(row),flush=True)
