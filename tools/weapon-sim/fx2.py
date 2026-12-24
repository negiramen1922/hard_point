import sys;sys.argv=[sys.argv[0]]
from sim import W
from variants import m
I=W['Inferno']
for n,w in [('今の計算（同じ高さから水平に）',I),('腕の高さ4.9から撃つ',{**I,'mz':4.9}),('腕の高さ4.9・3体まで',{**I,'mz':4.9,'pmax':3}),('腕の高さ4.9・×0.6',{**I,'mz':4.9,'pdec':.6}),('腕の高さ4.9・2体まで',{**I,'mz':4.9,'pmax':2})]:
  b,g,c,cn=m(w);print(f"{n:24s} 大きな敵 {b:7,.0f} | 集団10秒 {g/1e4:6.1f}万 | 群れ {('%.1f秒'%c) if c else '倒しきれない'} 接触{cn:.1f}",flush=True)
