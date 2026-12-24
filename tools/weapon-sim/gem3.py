"""ジェミニ：マガジンを増やし、自動装填がだんだん速くなる案を比べる。
自動装填の速さ（発/秒）= min(上限, 最初の速さ + 加速×装填し続けた秒数)。撃つと装填の時間は0に戻る。"""
def gem(H,L,mag=40,dry=4.0,ld0=5.0,acc=0.0,cap=5.0,rgW=.4,heatT=4,cool=5,r0=3.2,r1=5.5,dmg=6800,T=300,dt=.005,dump=False):
    t=0;ammo=mag;heat=0;acc_=0;rl=0;rg=0;last=-9;firing=True;shots=0;fireT=0;tl=0;gaps=[];gs=None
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
            heat=min(1,heat+dt/heatT);acc_+=(r0+(r1-r0)*heat)*dt
            while acc_>=1 and ammo>0: acc_-=1;ammo-=1;shots+=1;last=t
            fireT+=dt;tl=0
            if gs is not None: gaps.append(t-gs);gs=None
        else:
            heat=max(0,heat-dt/cool)
            if gs is None: gs=t
        if ammo<=0 and rl<=0: rl=dry;heat=0;rg=0
        if rl<=0 and ammo<mag and t-last>rgW and not (pr and ammo>0):
            tl+=dt;rg+=dt*min(cap,ld0+acc*tl)
            while rg>=1 and ammo<mag: rg-=1;ammo+=1
        else: rg=0
        t+=dt
    return shots*dmg/T, fireT/T, (max(gaps) if gaps else 0)
def best(mag,**k):
    b=None
    for H in range(4,mag+1,4):
        for L in range(0,H,2):
            r=gem(H,L,mag=mag,T=90,dt=.01,**k)
            if not b or r[0]>b[0][0]: b=(r,H,L)
    return gem(b[1],b[2],mag=mag,**k),b[1],b[2]
if __name__=='__main__':
    import sys
    C=[('今のテスト版',dict(mag=40,dry=4,ld0=5,acc=0,cap=5,rgW=.4)),
       ('前の案（装填0.08秒）',dict(mag=40,dry=5,ld0=12.5,acc=0,cap=12.5,rgW=.25))]
    for mag in (60,80):
        for acc,cap in ((5,15),(10,20),(20,25)):
            for dry in (4,5):
                C.append((f'弾{mag} 加速{acc}/秒²→上限{cap}発/秒 空撃ち{dry}秒',dict(mag=mag,dry=dry,ld0=5,acc=acc,cap=cap,rgW=.3)))
    for n,k in C:
        d=gem(0,0,dump=True,**k);b=best(**k)
        print(f"{n:34s} 撃ち切り {d[0]:6.0f} | 止めて装填 {b[0][0]:6.0f} (弾{b[1]}まで装填・{b[2]}で止める) 撃っている時間{b[0][1]*100:3.0f}% 最長の隙{b[0][2]:.1f}秒",flush=True)
def keep_heat():
    """止めて装填している間も連射の速さ（熱）を保つ案"""
    for n,k in [('弾60 加速10→20 空撃ち5秒 熱を保つ',dict(mag=60,dry=5,ld0=5,acc=10,cap=20,rgW=.3,cool=1e9)),
                ('弾40 加速10→20 空撃ち5秒 熱を保つ',dict(mag=40,dry=5,ld0=5,acc=10,cap=20,rgW=.3,cool=1e9)),
                ('弾40 加速20→25 空撃ち5秒 熱を保つ',dict(mag=40,dry=5,ld0=5,acc=20,cap=25,rgW=.3,cool=1e9)),
                ('弾40 加速10→20 空撃ち5秒',dict(mag=40,dry=5,ld0=5,acc=10,cap=20,rgW=.3))]:
        d=gem(0,0,dump=True,**k);b=best(**k)
        print(f"{n:30s} 撃ち切り {d[0]:6.0f} | 止めて装填 {b[0][0]:6.0f} (弾{b[1]}まで装填・{b[2]}で止める) 撃っている時間{b[0][1]*100:3.0f}% 最長の隙{b[0][2]:.1f}秒",flush=True)
def no_heat():
    """ヒートドライブ（撃ち続けると連射が上がる）をなくし、連射を一定にする案"""
    C=[]
    for r in (4.5,5.0):
        for mag,acc,cap,dry in ((60,10,20,4),(60,10,20,5),(60,5,15,4),(60,20,25,4),(50,10,20,4)):
            C.append((f'連射{r}発/秒 弾{mag} 加速{acc}→上限{cap} 空撃ち{dry}秒',dict(mag=mag,dry=dry,ld0=5,acc=acc,cap=cap,rgW=.3,r0=r,r1=r)))
    for n,k in C:
        d=gem(0,0,dump=True,**k);b=best(**k)
        print(f"{n:34s} 撃ち切り {d[0]:6.0f} 隙{k['dry']:.0f}秒 | 止めて装填 {b[0][0]:6.0f} (弾{b[1]}まで装填・{b[2]}で止める) 最長の隙{b[0][2]:.1f}秒",flush=True)
def no_heat_dry():
    """ヒートドライブなし・撃ち切ったときのリロードを長くして、止めて装填するほうを得にする"""
    for r,mag,acc,cap in ((4.5,60,10,20),(4.5,60,20,25),(4.5,50,20,25),(4.5,40,20,25)):
        for dry in (5.5,6.5):
            k=dict(mag=mag,dry=dry,ld0=5,acc=acc,cap=cap,rgW=.3,r0=r,r1=r)
            d=gem(0,0,dump=True,**k);b=best(**k)
            print(f"連射{r} 弾{mag} 装填5→最大{cap}（毎秒+{acc}） 空撃ち{dry}秒: 撃ち切り {d[0]:6.0f} | 止めて装填 {b[0][0]:6.0f}（弾{b[1]}まで装填・{b[2]}で止める）差 {b[0][0]/d[0]*100-100:+.0f}% 最長の隙{b[0][2]:.1f}秒",flush=True)
