"""Swarm・Inferno の案。python3 fx.py"""
import sys;sys.argv=[sys.argv[0]]
from sim import W
from variants import m
Sw=W['Swarm'];I=W['Inferno'];Tm=W['Tempest'];Vo=W['Volley'];Tr=W['Trident'];Bh=W['Behemoth']
V=[('Trident（くらべ）',Tr),('Behemoth（くらべ）',Bh),('Volley（くらべ）',Vo),('Squall（くらべ）',W['Squall']),('Breacher（くらべ）',W['Breacher']),
 ('Swarm 今（12発・6秒・ロック120m）',Sw),
 ('Swarm 弾16',{**Sw,'mag':16}),('Swarm 弾20',{**Sw,'mag':20}),
 ('Swarm 爆風2.2→3.5',{**Sw,'aoe':3.5}),
 ('Swarm ロック範囲120→200m',{**Sw,'rng':80}),
 ('Swarm 弾16・爆風3.5・200m',{**Sw,'mag':16,'aoe':3.5,'rng':80}),
 ('Inferno 今（突き抜けても弱くならない）',I),
 ('Inferno 1体ぬけるごとに×0.6',{**I,'pdec':.6}),
 ('Inferno 1体ぬけるごとに×0.5',{**I,'pdec':.5}),
 ('Inferno 3体まで',{**I,'pmax':3}),
 ('Inferno 2体まで',{**I,'pmax':2}),
 ('Inferno 燃焼 4500→2500',{**I,'burn':2500}),
]
for n,w in V:
  b,g,c,cn=m(w);print(f"{n:28s} 大きな敵(秒あたり) {b:7,.0f} | 集団10秒 {g/1e4:6.1f}万 | 向かってくる群れ {('%.1f秒'%c) if c else '倒しきれない'} 接触{cn:.1f}",flush=True)
