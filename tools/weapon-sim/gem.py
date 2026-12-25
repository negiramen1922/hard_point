import itertools,sys
def gem(H,L,dry=4.0,regen=.2,rgW=.4,heatT=4,cool=5,r0=3.2,r1=5.5,mag=40,dmg=6800,T=600,dt=.005,dump=False):
    t=0;ammo=mag;heat=0;acc=0;rl=0;rg=0;last=-9;firing=True;shots=0;fireT=0;gaps=[];gs=None
    while t<T:
        if dump: firing=True
        else:
            if firing and ammo<=L: firing=False
            elif not firing and ammo>=H: firing=True
        pr=firing and rl<=0
        if rl>0:
            rl-=dt
            if rl<=0: ammo=mag
        if pr and ammo>0:
            heat=min(1,heat+dt/heatT);acc+=(r0+(r1-r0)*heat)*dt
            while acc>=1 and ammo>0: acc-=1;ammo-=1;shots+=1;last=t
            fireT+=dt
            if gs is not None: gaps.append(t-gs);gs=None
        else:
            heat=max(0,heat-dt/cool)
            if gs is None: gs=t
        if ammo<=0 and rl<=0: rl=dry;heat=0;rg=0
        if rl<=0 and ammo<mag and t-last>rgW and not (pr and ammo>0):
            rg+=dt/regen
            while rg>=1 and ammo<mag: rg-=1;ammo+=1
        else: rg=0
        t+=dt
    return shots*dmg/T, fireT/T, (max(gaps) if gaps else 0)
def best(**k):
    b=None
    for H in range(2,41,2):
        for L in range(1,H,1):
            r=gem(H,L,T=120,dt=.01,**k)
            if not b or r[0]>b[0][0]: b=(r,H,L)
    r=gem(b[1],b[2],**k);return r,b[1],b[2]
if __name__=='__main__':
  pass
