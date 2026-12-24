import math,random,json
M=2.5  # display m per internal unit
# weapon defs (internal units). kind: gat, gun, beam, laser, flame, tesla, zeus, harpoon, msl, disc, gauss, gem
W={
 'Tempest':dict(c='重',k='gat',r0=14,r1=40,heatT=4.5,spin=.9,dmg=990,mag=480,rl=4.5,rng=80,fo=(40,100,.6),spread=.055,hw=.9),
 'Gemini':dict(c='重',k='gem',dmg=6800,mag=40,r0=3.2,r1=5.5,heatT=4,cool=5,dry=4,regen=.2,rgW=.4,rng=150,aoe=2.4,sp=.6,H=0,L=0,spread=.016),
 'Behemoth':dict(c='重',k='gun',rate=.85,dmg=27000,mag=6,rl=2.8,rng=119,aoe=9,sp=.6,spread=.004),
 'Solar Lance':dict(c='重',k='beam',charge=1.5,dps=42000,maxT=2.6,cd=2.4,rng=100),
 'Smelter':dict(c='重',k='laser',dps=12000,heatT=12,cool=2.6,rng=200),
 'Hammerhead':dict(c='重',k='gun',rate=.95,burst=3,bi=.1,pel=9,dmg=1650,mag=18,rl=2.9,rng=60,fo=(40,100,.6),spread=.075),
 'Trident':dict(c='重',k='gun',rate=1/1.2,burst=14,bi=.035,dmg=5000,mag=42,rl=6,rng=100,aoe=4.5,sp=.7,spread=.035,yfull=1),
 'Gungnir':dict(c='重',k='harpoon',dmg=22000,back=.6,cyc=.96,rng=20,test=1),
 'Nova':dict(c='重',k='gat',r0=4,r1=8,heatT=4,spin=.7,dmg=4500,mag=80,rl=4.6,rng=120,aoe=.8,sp=.6,test=1,spread=.03,hw=.7),
 'Zeus':dict(c='重',k='zeus',dmg=80000,rl=5,rng=80,chain=7,jump=8,test=1),
 'Squall':dict(c='軽',k='gat',r0=14,r1=36,heatT=3,spin=.35,dmg=660,mag=300,rl=3.5,rng=80,fo=(40,100,.6),spread=.065,hw=.9),
 'Breacher':dict(c='軽',k='gun',rate=1.7,pel=8,dmg=2300,mag=6,rl=1.9,rng=60,fo=(40,100,.6),spread=.085),
 'Volley':dict(c='軽',k='gun',rate=1,burst=8,bi=1.5/7,dmg=13000,mag=8,rl=5,rng=220,aoe=6,sp=.7,spread=.035,yfull=1),
 'Swarm':dict(c='軽',k='msl',dmg=6400,mag=12,salvo=.9,rl=6,rng=48),
 'Arc Chain':dict(c='軽',k='tesla',dmg=2000,cd=.1,mag=80,rl=2.6,rng=30,chain=3,jump=4),
 'Inferno':dict(c='軽',k='flame',dps=19000,fuelT=8,rl=2.4,burn=4500,burnT=2.6,rng=80,rate=16),
 'Talon':dict(c='軽',k='gun',rate=99,burst=2,bi=.14,pel=9,dmg=1800,mag=2,rl=1.4,rng=60,fo=(30,80,.5),test=1,spread=.095),
 'Crescendo':dict(c='軽',k='gun',rate=3.8,burst=5,bi=.05,dmg=1760,mag=100,rl=2.6,rng=100,fo=(40,100,.6),test=1,spread=.025),
 'Ion':dict(c='軽',k='gun',rate=.9,burst=3,bi=.09,dmg=7500,mag=18,rl=2.6,rng=120,aoe=1.2,sp=.6,test=1,spread=.012),
 'Gauss':dict(c='軽',k='gauss',dmg=72000,chg=4.5,mag=6,rl=2.4,rng=150,aoe=9.5,sp=.6,test=1,spread=.003),
 'Ricochet':dict(c='軽',k='disc',rate=.9,dmg=20000,mag=6,rl=2.6,rng=80,bn=2,jump=8,test=1),
}
P={ # proposals not in the game yet (2026-12-24: Tempest/Squall 200m, Behemoth aoe 9, Trident/Volley salvo are in the game now)
 'Solar Lance':dict(dps=52500),'Zeus':dict(rl=4),'Ricochet':dict(dmg=23000),
}
class E:
  def __init__(s,x,z,hp,r=2.7):s.x=x;s.z=z;s.hp=hp;s.max=hp;s.r=r;s.burn=0;s.heat=0
def run(w,mode,T=30,dt=.01,horde=None,boss_d=None,seed=0,spawn=None):
  pend=sorted(spawn or [],key=lambda x:x[0])
  """mode 'single': one huge target at boss_d (internal). 'horde': list of E rushing. returns (times,cum) or (clear_time,contacts,kills_t)"""
  rnd=random.Random(seed)
  if mode=='single': en=[E(boss_d,0,1e12,5)];spd=0
  elif mode=='static': en=horde;spd=0
  else: en=horde;spd=4.5
  dmg_total=0;cum=[];t=0
  st=dict(ammo=w.get('mag',1),rl=0,heat=0,spin=0,acc=0,bq=0,bt=0,last=-9,rg=0,fire=True,ph=0,pt=0,beam=0,fuel=1,tgt=None,sm=0)
  def alive():return [e for e in en if e.hp>0]
  def dist(e):return math.hypot(e.x,e.z)
  def fo(d):
    f=w.get('fo')
    if not f:return 1
    if d<=f[0]:return 1
    if d>=f[1]:return f[2]
    return 1-(1-f[2])*(d-f[0])/(f[1]-f[0])
  def hitfrac(d,heat=0):
    ef=w.get('eff')
    if not ef:return 1
    R=ef[0]+(ef[1]-ef[0])*heat
    return min(1,.5*(R/max(d,1))**2) if d>R*0.7071 else 1
  def hurt(e,q):
    nonlocal dmg_total
    if e.hp<=0:return
    q*= (1+e.heat) ; d=min(e.hp,q) if mode=='horde' else q
    if mode=='static':hits[0]+=q
    e.hp-=q;dmg_total+=d
    if e.hp<=0 and not hasattr(e,'dt'):e.dt=t
  def splash(c,q,R,ex):
    for o in alive():
      if o is ex:continue
      d=math.hypot(o.x-c.x,o.z-c.z)
      if d<R+o.r:hurt(o,q*(1-.5*d/(R+o.r)))
  def line(tg,q,rng):
    L=dist(tg) or 1;ux=tg.x/L;uz=tg.z/L
    for o in alive():
      a=o.x*ux+o.z*uz
      if a<0 or a>rng+o.r:continue
      if abs(-o.x*uz+o.z*ux)<o.r:hurt(o,q)
  def chain(tg,first,later,n,jump,k=1.0):
    hurt(tg,first);cur=tg;hit={tg}
    for i in range(n):
      c=[o for o in alive() if o not in hit and math.hypot(o.x-cur.x,o.z-cur.z)-o.r-cur.r<jump]
      if not c:break
      o=min(c,key=lambda o:math.hypot(o.x-cur.x,o.z-cur.z));hit.add(o)
      hurt(o,later*(k**(i+1)) if k!=1 else later);cur=o
  def shot(tg,q,heat=0):
    # every round/pellet flies with the game's spread (fireBullet: x,z +-s, y +-s/2); it hits if it passes within the enemy's radius
    d=dist(tg);n=w.get('pel',1);per=q/n*fo(d);s=w.get('spread',0)*(1+heat*w.get('hw',0))
    for _ in range(n):
      if w.get('hw')==.9 and d<tg.r+4.5 and rnd.random()>s*3:hurt(tg,per);continue  # gatlings: point-blank rounds hit outright
      ux=(rnd.random()-.5)*2*s;uz=(rnd.random()-.5)*2*s;uy=(rnd.random()-.5)*(2 if w.get('yfull') else 1)*s
      off=math.hypot(uz,uy)/(1+ux)*d
      if off<tg.r:
        hurt(tg,per)
        if w.get('aoe'):splash(tg,per*w['sp'],w['aoe'],tg)
        if n>1:splash(tg,per*.3,1.8,tg)  # shotgun pellets splash a little (b.spl)
      elif w.get('aoe'):
        # a missed shell bursts on the ground near the enemy: the blast reaches it from 'off' away
        c=E(tg.x,tg.z+off,1,0);splash(c,per*w['sp'],w['aoe'],None)
  k=w['k'];contacts=0;contacted=set();clear=None;hits=[0]
  while t<T:
    A=alive()
    if mode=='horde':
      for e in A:
        d=dist(e)
        if d>6+e.r:
          e.x-=e.x/d*spd*dt;e.z-=e.z/d*spd*dt
        elif e not in contacted: contacted.add(e)
        if e.burn>0:e.burn-=dt;hurt(e,w.get('burn',0)*dt)
      while pend and pend[0][0]<=t:en.extend(pend.pop(0)[1])
      if not alive() and not pend:clear=t;break
    else:
      if mode=='static' and not alive():clear=t;break
      for e in A:
        if e.burn>0:e.burn-=dt;hurt(e,w.get('burn',0)*dt)
    inr=[e for e in alive() if dist(e)-e.r<=w['rng']]
    tg=min(inr,key=dist) if inr else None
    pr=tg is not None
    # ---- weapon
    if k=='gat':
      if st['rl']>0:
        st['rl']-=dt;st['heat']=max(0,st['heat']-dt/1.2);st['spin']=max(0,st['spin']-dt*1.1)
        if st['rl']<=0:st['ammo']=w['mag']
      elif pr:
        st['spin']=min(1,st['spin']+dt/w['spin'])
        if st['spin']>.3:st['heat']=min(1,st['heat']+dt/w['heatT'])
        st['acc']+=(w['r0']+(w['r1']-w['r0'])*st['heat'])*st['spin']*dt
        while st['acc']>=1 and st['ammo']>0:
          st['acc']-=1;st['ammo']-=1;shot(tg,w['dmg'],st['heat'])
        if st['ammo']<=0:st['rl']=w['rl']
      else:
        st['spin']=max(0,st['spin']-dt*1.1);st['heat']=max(0,st['heat']-dt/2.5)
    elif k=='gem':
      H,L=w['H'],w['L'];dump=H==0
      if not dump:
        if st['fire'] and st['ammo']<=L:st['fire']=False
        elif not st['fire'] and st['ammo']>=H:st['fire']=True
      p=pr and (dump or st['fire']) and st['rl']<=0
      if st['rl']>0:
        st['rl']-=dt
        if st['rl']<=0:st['ammo']=w['mag']
      if p and st['ammo']>0:
        st['heat']=min(1,st['heat']+dt/w['heatT']);st['acc']+=(w['r0']+(w['r1']-w['r0'])*st['heat'])*dt
        while st['acc']>=1 and st['ammo']>0:st['acc']-=1;st['ammo']-=1;st['last']=t;shot(tg,w['dmg'])
      else: st['heat']=max(0,st['heat']-dt/w['cool'])
      if st['ammo']<=0 and st['rl']<=0:st['rl']=w['dry'];st['heat']=0;st['rg']=0
      if st['rl']<=0 and st['ammo']<w['mag'] and t-st['last']>w['rgW'] and not (p and st['ammo']>0):
        st['tl']=st.get('tl',0)+dt
        st['rg']+=dt*(min(w['ldMax'],w['ld0']+w['ldA']*st['tl']) if w.get('ldA') else 1/w['regen'])  # Gemini (new): auto-load speeds up the longer it loads
        while st['rg']>=1 and st['ammo']<w['mag']:st['rg']-=1;st['ammo']+=1
      else: st['rg']=0;st['tl']=0
    elif k=='gun':
      if st['rl']>0:
        st['rl']-=dt
        if st['rl']<=0:st['ammo']=w['mag']
      st['pt']-=dt
      if st['bq']>0:
        st['bt']-=dt
        if st['bt']<=0 and st['ammo']>0 and tg:
          st['bq']-=1;st['ammo']-=1;st['bt']=w['bi'];shot(tg,w['dmg']*w.get('pel',1))
          if st['ammo']<=0:st['rl']=w['rl'];st['bq']=0
      elif pr and st['rl']<=0 and st['pt']<=0 and st['ammo']>0:
        st['pt']=1/w['rate'];b=w.get('burst',1)
        st['ammo']-=1;shot(tg,w['dmg']*w.get('pel',1))
        if b>1:st['bq']=b-1;st['bt']=w['bi']
        if st['ammo']<=0:st['rl']=w['rl'];st['bq']=0
    elif k=='beam':
      if st['rl']>0:st['rl']-=dt
      elif st['beam']>0:
        st['beam']-=dt
        bd=st['bd'];fake=E(bd[0]*50,bd[1]*50,1);line(fake,w['dps']*dt,w['rng'])
        if st['beam']<=0:st['rl']=w['cd']
      elif pr:
        st['ph']+=dt
        if st['ph']>=w['charge']:
          st['ph']=0;st['beam']=w['maxT'];L=dist(tg) or 1;st['bd']=(tg.x/L,tg.z/L)  # the beam hardly turns while it fires
    elif k=='laser':
      if st['rl']>0:st['rl']-=dt
      elif pr:
        st['fuel']-=dt/w['heatT']
        if st['tgt'] is not tg:st['tgt']=tg;st['sm']=0
        st['sm']+=dt;tg.heat=max(tg.heat,min(.6,.12*int(st['sm']/.5)))
        hurt(tg,w['dps']*dt)
        if st['fuel']<=0:st['rl']=w['cool'];st['fuel']=1
    elif k=='flame':
      if st['rl']>0:
        st['rl']-=dt
      elif pr:
        st['fuel']-=dt/w['fuelT'];st['acc']+=w['rate']*dt
        while st['acc']>=1:
          # one flame blob (fireFlame): spread x,z +-.04, y +-.03; it goes through enemies and grows (radius .45->2.35 over its range)
          st['acc']-=1;L=dist(tg) or 1;ax,az=tg.x/L,tg.z/L
          H=w.get('mz',0);ty=tg.r*.53 if H else 0;s0=(ty-H)/L  # mz: muzzle height (game: about 4.9). aims at the target's centre, so the flame goes down into the ground behind it
          dx=ax+(rnd.random()-.5)*.08;dz=az+(rnd.random()-.5)*.08;dy=s0+(rnd.random()-.5)*.06;n_=math.sqrt(dx*dx+dz*dz);dx/=n_;dz/=n_
          gy=2.5*min(1,17/w['rng'])  # the flame floats up a little (fbTick)
          hs=[]
          for o in alive():
            pa=o.x*dx+o.z*dz
            if pa<0 or pa>w['rng']:continue
            tt=pa/30;yb=H+dy*pa+.5*gy*tt*tt
            if H:
              # it dies where it touches the ground
              a2=.5*gy/900;b2=dy;c2=H  # y(p)=a2 p^2 + b2 p + c2
              disc=b2*b2-4*a2*c2
              if b2<0 and disc>=0 and (-b2-math.sqrt(disc))/(2*a2)<pa:continue
            px,py,pz=o.x-pa*dx,yb-(o.r*.53 if H else 0),o.z-pa*dz
            if math.sqrt(px*px+py*py+pz*pz)<o.r+.45+1.9*pa/w['rng']:hs.append((pa,o))
          hs.sort(key=lambda x:x[0]);q=w['dps']/w['rate']
          for o in [x[1] for x in hs][:w.get('pmax',99)]:hurt(o,q);o.burn=w['burnT'];q*=w.get('pdec',1)  # pdec: weaker after each enemy it goes through
        if st['fuel']<=0:st['rl']=w['rl'];st['fuel']=1
    elif k=='tesla':
      if st['rl']>0:
        st['rl']-=dt
        if st['rl']<=0:st['ammo']=w['mag']
      st['pt']-=dt
      if pr and st['rl']<=0 and st['pt']<=0:
        st['pt']=w['cd'];st['ammo']-=1;chain(tg,w['dmg'],w['dmg'],w['chain'],w['jump'],.85)
        if st['ammo']<=0:st['rl']=w['rl']
    elif k=='zeus':
      if st['rl']>0:st['rl']-=dt
      elif pr:
        chain(tg,w['dmg'],w['dmg']*.5,w['chain'],w['jump']);st['rl']=w['rl']
    elif k=='harpoon':
      st['pt']-=dt
      if pr and st['pt']<=0:
        st['pt']=w['cyc'];line(tg,w['dmg'],w['rng']);st['bk']=.24+.32
      if st.get('bk',0)>0:
        st['bk']-=dt
        if st['bk']<=0 and alive():
          t2=min(alive(),key=dist);line(t2,w['dmg']*w['back'],w['rng'])
    elif k=='msl':
      if st['rl']>0:
        st['rl']-=dt
      elif pr:
        L=sorted(inr,key=dist)[:w.get('lock',99)];n=w['mag'];i=0
        # spread over targets, more on the tougher ones
        for j in range(n):
          e=L[j%len(L)];hurt(e,w['dmg']);splash(e,w['dmg']*.3,w.get('aoe',2.2),e)  # homing missile: small blast (radius 2.2, 30%)
        st['rl']=w['rl']+w['salvo']
    elif k=='disc':
      if st['rl']>0:
        st['rl']-=dt
        if st['rl']<=0:st['ammo']=w['mag']
      st['pt']-=dt
      if pr and st['rl']<=0 and st['pt']<=0:
        st['pt']=1/w['rate'];st['ammo']-=1;chain(tg,w['dmg'],w['dmg'],w['bn'],w['jump'],.75)
        if st['ammo']<=0:st['rl']=w['rl']
    elif k=='gauss':
      if st['rl']>0:
        st['rl']-=dt
        if st['rl']<=0:st['ammo']=w['mag']
      else:
        st['ph']+=dt
        if pr and st['ph']>=w['chg']:
          st['ph']=0;st['ammo']-=1;shot(tg,w['dmg'])
          if st['ammo']<=0:st['rl']=w['rl']
    if mode=='single' and abs((t/.1)-round(t/.1))<dt/.2:cum.append(round(dmg_total))
    t+=dt
  if mode=='single':return cum
  if mode=='static':return clear,hits[0]
  if spawn is not None:return len(contacted),sum(1 for e in en if e.hp<=0),len(alive()),dmg_total
  return (clear if clear is not None else None), len(contacted), sum(1 for e in en if e.hp<=0)
def horde(seed,N=20,hp=8500,D=100,R=18):
  r=random.Random(seed);L=[]
  while len(L)<N:
    a=r.random()*math.tau;q=R*math.sqrt(r.random());x=D+q*math.cos(a);z=q*math.sin(a)
    if all(math.hypot(x-e.x,z-e.z)>5.5 for e in L):L.append(E(x,z,hp))
  return L
def spread(seed,N=20,hp=8500):
  r=random.Random(seed+100);L=[]
  while len(L)<N:
    a=r.random()*math.tau;q=60+50*r.random();x=q*math.cos(a);z=q*math.sin(a)
    if all(math.hypot(x-e.x,z-e.z)>12 for e in L):L.append(E(x,z,hp))
  return L
def opt_d(w):
  ef=w.get('eff');return min(w['rng']*.9, ef[1]*.7 if ef else 30)
import sys
if __name__=='__main__':
  name=sys.argv[1];base=W[name];out={'c':base['c'],'test':base.get('test',0)}
  for tag,w in (('now',dict(base)),('new',{**base,**P.get(name,{})})):
      if tag=='new' and name not in P:continue
      if name=='Gemini' and tag=='now':w['H']=0
      cum=run(w,'single',dt=.02,boss_d=min(w['rng']*.9,12))
      hs=[run(w,'horde',T=60,dt=.02,horde=horde(s),seed=s) for s in range(5)]
      ct=[h[0] for h in hs]
      hs2=[run(w,'horde',T=90,dt=.02,horde=spread(s),seed=s) for s in range(5)]
      c2=[h[0] for h in hs2]
      out[tag+'2']=dict(clear=(sum(c2)/5) if all(c is not None for c in c2) else None,contact=sum(h[1] for h in hs2)/5,kills=sum(h[2] for h in hs2)/5)
      out[tag]=dict(cum=cum,clear=(sum(ct)/len(ct)) if all(c is not None for c in ct) else None,clr_n=sum(1 for c in ct if c is not None),kills=sum(h[2] for h in hs)/5,contact=sum(h[1] for h in hs)/5)
      print(name,tag,round(cum[-1]/30),out[tag]['clear'],out[tag]['kills'],out[tag]['contact'],flush=True)
  import os;os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)),'res'),exist_ok=True)
  json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'res','r_'+name.replace(' ','_')+'.json'),'w'))
