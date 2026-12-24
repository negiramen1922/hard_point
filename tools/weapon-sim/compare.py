"""トライデント（前・今・案）を、Tempest・Hammerhead・Gemini・Behemoth と比べる。python3 compare.py → res/compare.json"""
import sys,os,json,math,random
sys.argv=[sys.argv[0]]
from sim import W,E,run
HERE=os.path.dirname(os.path.abspath(__file__))
def cluster(cx,hp,seed,N=20,R=12):
  r=random.Random(seed);L=[]
  while len(L)<N:
    a=r.random()*math.tau;q=R*math.sqrt(r.random());x=cx+q*math.cos(a);z=q*math.sin(a)
    if all(math.hypot(x-e.x,z-e.z)>3.0 for e in L):L.append(E(x,z,hp))
  return L
T=W['Trident'];G=W['Gemini']
GNEW={**G,'r0':4.5,'r1':4.5,'mag':50,'dry':5.5,'rgW':.3,'ld0':5,'ldA':20,'ldMax':25}
C=[('Trident 前','1秒5発で撃ち続ける・爆風3・リロード6.5秒',{**T,'rate':5,'burst':1,'aoe':3,'rl':6.5}),
   ('Trident 今','14発×3回の一斉発射・爆風4.5・リロード6秒',T),
   ('Trident 案','今と同じで1発 8,000→5,000',{**T,'dmg':5000}),
   ('Tempest','最大射程200m',W['Tempest']),
   ('Hammerhead','最大射程150m',W['Hammerhead']),
   ('Gemini 前','テスト版の今：撃ち切り（ヒートドライブあり）',{**G,'H':0}),
   ('Gemini 新・撃ち切り','ヒートドライブなし・弾50・装填加速・空撃ち5.5秒',{**GNEW,'H':0}),
   ('Gemini 新・止めて装填','同じで、弾2で止めて44まで装填',{**GNEW,'H':44,'L':2}),
   ('Behemoth','爆風9',W['Behemoth']),
   ('Tempest 前','最大射程300m（弱体化前）',{**W['Tempest'],'rng':120}),
   ('Volley 前','1秒8発で撃ち続ける・爆風4.2・リロード5秒',{**W['Volley'],'rate':8,'burst':1,'aoe':4.2,'spread':.02}),
   ('Volley 今','8発を一斉に・爆風6・リロード5秒',W['Volley']),
   ('Swarm 今','弾16・リロード6秒',{**W['Swarm'],'mag':16,'rl':6}),
   ('Swarm 案','弾16・リロード4.5秒',{**W['Swarm'],'mag':16,'rl':4.5})]
ONLY=os.environ.get('ONLY');C=[x for x in C if not ONLY or x[0] in ONLY.split(',')]
S=range(3)
def avg(f):return sum(f(s) for s in S)/len(S)
out=[]
for name,lab,w in C:
  o={'name':name,'lab':lab}
  # 単体：大きな敵（半径15m）が 100m に1体。10・30・60秒で入るダメージ
  for T_ in (10,30,60):o[f'big{T_}']=avg(lambda s:run(w,'static',T=T_,dt=.02,horde=[E(40,0,1e12,6)],seed=s)[1])
  # 対集団：20体のかたまり（半径30m・手前の端が100m）に 10秒・30秒で入るダメージ（倒れない的）
  for T_ in (10,30):o[f'grp{T_}']=avg(lambda s:run(w,'static',T=T_,dt=.02,horde=cluster(52,1e12,s),seed=s)[1])
  # 群れが続けて来る：8秒ごとに20体が150m先から向かってくる・6回（120体）・60秒
  for key,hp in (('w1',8500),('w2',16000),('w3',25000)):
    cs,ks,ls,wt=[],[],[],[]
    for s in S:
      waves=[(k*8,cluster(72,hp,s*10+k)) for k in range(6)]
      r=run(w,'horde',T=60,dt=.02,horde=[],seed=s,spawn=[(t0,list(L)) for t0,L in waves])
      cs.append(r[0]);ks.append(r[1]);ls.append(r[2])
      for t0,L in waves:wt.append(max(getattr(e,'dt',99) for e in L)-t0 if all(hasattr(e,'dt') for e in L) else None)
    o[key+'_contact']=sum(cs)/len(cs);o[key+'_kill']=sum(ks)/len(ks);o[key+'_left']=sum(ls)/len(ls)
    ok=[x for x in wt if x is not None];o[key+'_wave']=sum(ok)/len(ok) if len(ok)==len(wt) else None;o[key+'_waveok']=len(ok)/len(wt)
  out.append(o);print(name,{k:round(v) if isinstance(v,float) else v for k,v in o.items() if k not in('name','lab')},flush=True)
fn=os.path.join(HERE,'res','compare.json');old=json.load(open(fn)) if ONLY and os.path.exists(fn) else []
names=[o['name'] for o in out];json.dump([o for o in old if o['name'] not in names]+out,open(fn,'w'),ensure_ascii=False)
