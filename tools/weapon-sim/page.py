import json,glob,html,os
HERE=os.path.dirname(os.path.abspath(__file__))
D={}
for f in glob.glob(os.path.join(HERE,'res','r_*.json')):D[os.path.basename(f)[2:-5].replace('_',' ')]=json.load(open(f))
# 本番の武器を先に、テスト版だけの武器（WIP.W）をうしろに
heavy=['Hammerhead','Tempest','Gemini','Trident','Solar Lance','Behemoth','Smelter','Gungnir','Nova','Zeus']
light=['Breacher','Squall','Arc Chain','Inferno','Volley','Swarm','Talon','Crescendo','Ion','Gauss','Ricochet']
CH={'Gemini':'撃ち切り4秒→5秒・自動装填 0.2→0.08秒/発・待ち0.4→0.25秒（案は小刻みに撃つ）','Behemoth':'直撃 27,000→34,000','Solar Lance':'照射 42,000→52,500/秒','Zeus':'リロード 5→4秒','Smelter':'DPS 12,000→15,000','Volley':'リロード 5→4.5秒','Ricochet':'1発 20,000→23,000','Swarm':'リロード 6→4.8秒','Tempest':'最大射程 300→200m','Squall':'最大射程 300→200m'}
def panel(n):
  d=D[n];a=d['now']['cum'];b=d.get('new',{}).get('cum')
  W,H,pl,pb,pt,pr=230,150,38,22,22,8;mx=1.6e6
  X=lambda i:pl+(W-pl-pr)*i/(len(a)-1);Y=lambda v:pt+(H-pt-pb)*(1-min(v,mx)/mx)
  g=''.join(f'<line x1="{pl}" x2="{W-pr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="grid"/><text x="{pl-4}" y="{Y(v)+3:.1f}" class="ax" text-anchor="end">{int(v/1e4)}万</text>' for v in (0,5e5,1e6,1.5e6))
  g+=''.join(f'<text x="{X(i):.1f}" y="{H-6}" class="ax" text-anchor="middle">{i//10}秒</text>' for i in (0,100,200,len(a)-1))
  path=lambda c:'M'+' L'.join(f'{X(i):.1f},{Y(v):.1f}' for i,v in enumerate(c))
  s=f'<path d="{path(a)}" class="l1"/>'
  if b and b!=a:s+=f'<path d="{path(b)}" class="l2"/>'
  t=d.get('test') and '<span class="tst">テスト版</span>' or ''
  ch=f'<div class="ch">案：{html.escape(CH[n])}</div>' if n in CH else '<div class="ch none">変更なし</div>'
  data=json.dumps({'a':a,'b':b if b and b!=a else None})
  return f'<div class="pn"><div class="pt">{n}{t}</div><svg viewBox="0 0 {W} {H}" data-s=\'{data}\' data-w="{W}" data-pl="{pl}" data-pr="{pr}">{g}{s}<line class="xh" y1="{pt}" y2="{H-pb}" x1="-9" x2="-9"/></svg>{ch}</div>'
def bars(key,title,note):
  rows=[(n,D[n]['now'+key],D[n].get('new'+key)) for n in heavy+light]
  rows.sort(key=lambda r:(D[r[0]].get('test',0),r[1]['clear'] or 999))
  mx=max(max(r[1]['clear'] or 0,(r[2] or {}).get('clear') or 0) for r in rows)
  W=640;L=120;R=70;bh=9;gap=2;rowh=bh*2+gap+10;H=len(rows)*rowh+30
  s=''
  for i,(n,a,b) in enumerate(rows):
    y=10+i*rowh;w=lambda v:(W-L-R)*v/mx
    if D[n].get('test') and not D[rows[i-1][0]].get('test'):s+=f'<line x1="0" x2="{W}" y1="{y-6}" y2="{y-6}" class="grid"/><text x="0" y="{y+4}" class="vl">テスト版だけ</text>'
    s+=f'<text x="{L-8}" y="{y+bh+4}" class="lb" text-anchor="end">{n}</text>'
    s+=f'<rect x="{L}" y="{y}" width="{w(a["clear"]):.1f}" height="{bh}" rx="3" class="b1"><title>{n} 今：{a["clear"]:.1f}秒・近寄られた {a["contact"]:.1f}体</title></rect><text x="{L+w(a["clear"])+4:.1f}" y="{y+bh-1}" class="vl">{a["clear"]:.1f}秒{" ⚠"+format(a["contact"],".0f")+"体" if a["contact"]>=1 else ""}</text>'
    if b:
      s+=f'<rect x="{L}" y="{y+bh+gap}" width="{w(b["clear"]):.1f}" height="{bh}" rx="3" class="b2"><title>{n} 案：{b["clear"]:.1f}秒・近寄られた {b["contact"]:.1f}体</title></rect><text x="{L+w(b["clear"])+4:.1f}" y="{y+2*bh+gap-1}" class="vl">{b["clear"]:.1f}秒{" ⚠"+format(b["contact"],".0f")+"体" if b["contact"]>=1 else ""}</text>'
  return f'<h3>{title}</h3><p class="nt">{note}</p><svg viewBox="0 0 {W} {H}" class="bars">{s}</svg>'

PROP=[
 ('Tempest','最大射程 300m → 200m','ユーザーが決めた。遠くから一方的に撃てる強さをおさえ、近づくリスクを持たせる','200m より遠くの敵には当たらなくなる（下の距離の表の 250m・300m が空く）。ただしもともと遠くの小さな敵にはほとんど当たっていない'),
 ('Squall','最大射程 300m → 200m','テンペストと同じ','同上'),
 ('Gemini','空撃ちリロード 4秒 → 5秒<br>自動装填 0.2秒に1発 → 0.08秒に1発<br>撃ち止めてから装填が始まるまで 0.4秒 → 0.25秒','今のテスト版は「撃ち切って4秒リロード」が「止めて自動装填を待つ」より強い（単体 22.5k 対 16.5k）。自動装填の仕組みが生きていない。止めて装填する遊び方が得になるように、空撃ちは重く、自動装填は速くする','撃ち切り 22.5k → 20.9k、小刻みに撃つ 16.5k → 約24.5k。うまく撃つほど強い。ただし散らばった群れは少し遅くなる'),
 ('Behemoth','1発 27,000 → 34,000','重武器の中で継続火力が低め（約16k）。1発が遅い大砲なのに1発の重さが足りない','継続 16.4k → 20.6k'),
 ('Solar Lance','照射 42,000/秒 → 52,500/秒（+25%）','溜めと照射後の待ちがあり、継続火力が低め（約17k）','継続 16.8k → 20.8k'),
 ('Smelter','DPS 12,000/秒 → 15,000/秒','重武器でいちばん継続火力が低い（約10k）','継続 9.9k → 12.3k'),
 ('Volley','リロード 5秒 → 4.5秒','撃っている時間が短く（約3割）、待ちが長い','継続 14.9k → 16.0k'),
 ('Swarm','リロード 6秒 → 4.8秒','軽武器でいちばん継続火力が低い（約11k）。群れにも近寄られやすい','継続 11.1k → 13.5k'),
 ('Zeus','リロード 5秒 → 4秒（テスト版だけ）','1発は大きいが待ちが長い','継続 16k → 20k'),
 ('Ricochet','1発 20,000 → 23,000（テスト版だけ）','軽武器の中で火力が低め','継続 12.9k → 14.8k'),
]
DIST=[25,50,100,150,200,250,300]
def dload():
  R={}
  for f in glob.glob(os.path.join(HERE,'res','d_*.json')):R[os.path.basename(f)[2:-5].replace('_',' ')]=json.load(open(f))
  return R
DD=dload()
def fmtv(v,kind):
  if v is None:return ''
  if kind=='t':return f'{v:.1f}'
  return f'{v/1e4:.1f}万' if v>=1e4 else f'{v:,.0f}'
def heat(key,title,note,kind,win=None):
  # kind 'd' = damage (bigger is better), 't' = seconds (smaller is better)
  rows=[]
  for grp,names in (('重',heavy),('軽',light)):
    for n in names:
      d=DD[n]
      for t,lab in (('now',''),('new','案')):
        if t in d:rows.append((n,lab,d[t],d.get('test'),grp))
  vals=[r[2][str(m)][key] for r in rows for m in DIST if r[2][str(m)][key] not in (None,0)]
  lo,hi=min(vals),max(vals)
  def col(v):
    if v in (None,0):return None
    import math
    if kind=='d':x=(math.log(v)-math.log(lo))/(math.log(hi)-math.log(lo) or 1)
    else:x=1-(math.log(v)-math.log(lo))/(math.log(hi)-math.log(lo) or 1)
    return x
  ramp=['#eaf2fc','#cfe1f8','#a8c9f1','#7aaee8','#4f90dc','#2f74c8','#1d5aa6','#123f7a']
  h=f'<h3>{title}</h3><p class="nt">{note}</p><div class="hm"><table class="hmt"><tr><th></th><th></th>'+''.join(f'<th>{m}m</th>' for m in DIST)+'</tr>'
  last=None
  for n,lab,o,tst,grp in rows:
    sec=('重' if grp=='重' else '軽')+('t' if tst else '')
    if sec!=last:
      nm={'重':'重武器','軽':'軽武器','重t':'重武器（テスト版だけ）','軽t':'軽武器（テスト版だけ）'}[sec]
      h+=f'<tr class="sec"><td colspan="{2+len(DIST)}">{nm}</td></tr>';last=sec
    h+=f'<tr{" class=pr" if lab else ""}><td class="wn">{n if not lab else ""}</td><td class="lb2">{"案" if lab else "今"}</td>'
    for m in DIST:
      v=o[str(m)][key];x=col(v)
      extra=''
      if key=='gc' and v is not None and o[str(m)].get('gn',0)>=1:extra=f' <small>⚠{o[str(m)]["gn"]:.0f}</small>'
      if x is None:
        h+=f'<td class="na" title="{n} {m}m：{"射程外" if v in (None,0) and key!="ttk" and key!="gc" else "倒せない"}">{"射程外" if key in ("sd","gd","bd") else "―"}</td>'
      else:
        c=ramp[min(7,int(x*7.999))];fg='#fff' if x>.55 else '#191919'
        h+=f'<td style="background:{c};color:{fg}" title="{n}{" 案" if lab else ""} {m}m：{fmtv(v,kind)}{"秒" if kind=="t" else ""}">{fmtv(v,kind)}{extra}</td>'
    h+='</tr>'
  return h+'</table></div>'
ptab='<table class="pt2"><tr><th>武器</th><th>今 → 案</th><th>なぜ</th><th>どうなる</th></tr>'+''.join(f'<tr><td>{n}</td><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for n,a,b,c in PROP)+'</table>'
rows=''
for n in heavy+light:
  d=D[n]
  for t,lab in (('now','今'),('new','案')):
    if t not in d:continue
    o=d[t];p=d[t+'2']
    rows+=f'<tr><td>{n}</td><td>{lab}</td><td>{o["cum"][-1]:,}</td><td>{o["cum"][-1]/30:,.0f}</td><td>{o["clear"]:.1f}</td><td>{o["contact"]:.1f}</td><td>{p["clear"]:.1f}</td><td>{p["contact"]:.1f}</td></tr>'
css='''
.viz-root{--surface-1:#fff;--text-primary:#191919;--text-secondary:#666;--grid:#e6e6e6;--series-1:#257de0;--series-2:#f47230;color-scheme:light}
@media (prefers-color-scheme:dark){.viz-root{--surface-1:#191919;--text-primary:#efefef;--text-secondary:#9c9c9c;--grid:#333;--series-1:#338ced;--series-2:#e76624;color-scheme:dark}}
body{margin:0;background:var(--surface-1)}.viz-root{background:var(--surface-1);color:var(--text-primary);font:14px/1.6 system-ui,"Hiragino Sans","Noto Sans JP",sans-serif;padding:20px;max-width:1100px;margin:auto}
h1{font-size:20px;margin:0 0 4px}h2{font-size:17px;margin:28px 0 6px}h3{font-size:15px;margin:20px 0 2px}.nt{color:var(--text-secondary);font-size:12.5px;margin:2px 0 8px}
.lg{display:flex;gap:16px;font-size:13px;margin:6px 0}.lg i{display:inline-block;width:14px;height:3px;border-radius:2px;vertical-align:middle;margin-right:5px}
.grid2{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}.pn{border:1px solid var(--grid);border-radius:6px;padding:6px}
.pt{font-weight:600;font-size:13px}.tst{font-size:10px;color:var(--text-secondary);margin-left:6px;border:1px solid var(--grid);padding:0 4px;border-radius:3px}
.ch{font-size:11px;color:var(--text-secondary)}.ch.none{opacity:.7}svg{width:100%;height:auto;display:block}
.grid{stroke:var(--grid);stroke-width:1}.ax{fill:var(--text-secondary);font-size:9px}.l1{fill:none;stroke:var(--series-1);stroke-width:2}.l2{fill:none;stroke:var(--series-2);stroke-width:2;stroke-dasharray:5 3}
.xh{stroke:var(--text-secondary);stroke-width:1;opacity:.5}.b1{fill:var(--series-1)}.b2{fill:var(--series-2)}.lb{fill:var(--text-primary);font-size:11px}.vl{fill:var(--text-secondary);font-size:10px}
.bars{max-width:700px}#tip{position:fixed;pointer-events:none;background:var(--surface-1);color:var(--text-primary);border:1px solid var(--grid);border-radius:4px;padding:4px 7px;font-size:12px;display:none;box-shadow:0 2px 6px rgba(0,0,0,.2)}
table{border-collapse:collapse;font-size:12px}td,th{border-bottom:1px solid var(--grid);padding:3px 8px;text-align:right}td:first-child,td:nth-child(2),th{text-align:left}
details{margin-top:18px}
.pt2{font-size:12.5px;max-width:1060px}.pt2 td,.pt2 th{text-align:left;vertical-align:top;padding:5px 8px}.pt2 td:first-child{font-weight:600;white-space:nowrap}
.hm{overflow-x:auto}.hmt{font-size:11.5px;border-collapse:separate;border-spacing:2px}.hmt td,.hmt th{border:0;text-align:center;padding:3px 6px;min-width:52px;border-radius:3px}
.hmt td.wn{text-align:right;font-weight:600;min-width:90px}.hmt td.lb2{color:var(--text-secondary);min-width:20px;padding:3px 2px}.hmt tr.pr td.lb2{color:var(--series-2);font-weight:700}
.hmt td.na{color:var(--text-secondary);opacity:.55;font-size:10px}.hmt tr.sec td{text-align:left;font-weight:700;padding-top:10px;color:var(--text-secondary)}.hmt small{font-size:9px}

'''
js='''const tip=document.getElementById('tip');document.querySelectorAll('svg[data-s]').forEach(sv=>{const d=JSON.parse(sv.dataset.s),W=+sv.dataset.w,pl=+sv.dataset.pl,pr=+sv.dataset.pr,xh=sv.querySelector('.xh');
sv.addEventListener('mousemove',ev=>{const r=sv.getBoundingClientRect(),x=(ev.clientX-r.left)/r.width*W;const i=Math.max(0,Math.min(d.a.length-1,Math.round((x-pl)/(W-pl-pr)*(d.a.length-1))));const X=pl+(W-pl-pr)*i/(d.a.length-1);xh.setAttribute('x1',X);xh.setAttribute('x2',X);
tip.style.display='block';tip.style.left=(ev.clientX+12)+'px';tip.style.top=(ev.clientY+12)+'px';tip.innerHTML=(i/10).toFixed(1)+'秒<br>今：'+d.a[i].toLocaleString()+(d.b?'<br>案：'+d.b[i].toLocaleString():'')});
sv.addEventListener('mouseleave',()=>{tip.style.display='none';xh.setAttribute('x1',-9);xh.setAttribute('x2',-9)})});'''
lg='<div class="lg"><span><i style="background:var(--series-1)"></i>今</span><span><i style="background:var(--series-2)"></i>案</span></div>'
page=f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>HARD POINT 武器のダメージの出方と群れの殲滅力</title><style>{css}</style></head><body><div class="viz-root">
<h1>武器のダメージの出方と群れの殲滅力（シミュレーション）</h1>
<p class="nt">すべて Lv1・カードなし。ゲームの数値（WP）を元に、撃つ仕組み（連射の上がり方・リロード・自動装填・爆風・貫通・連鎖）をまねて計算した<b>シミュレーションの値</b>です。狙いは完璧（外さない）、敵は撃ち返してこない想定。実際のプレイの値ではありません。</p>
<h2>0. 案の中身</h2><p class="nt">まだゲームには入れていない。「継続」は最適な撃ち方で撃ち続けたときの1秒あたりのダメージ（リロードの待ちも入れた平均）。</p>{ptab}
<h2>距離ごとの比べ（小さな敵1体・群れ・大きな敵1体）</h2>
<p class="nt">敵は動かない的（「向かってくる群れ」だけ動く）。弾はゲームと同じばらけ方で飛び、敵の大きさの中を通った弾だけが当たる。爆発する弾は外れても近くで爆発する。色が濃いほど強い（ダメージは多いほど、秒数は短いほど）。</p>
{heat('sd','小さな敵（ドローン・半径約4m）に10秒で入るダメージ','倒れない的で測った量。遠いほど下がるのは、ほとんどが<b>弾のばらけで外れる分</b>（Trident・Nova・Crescendo など）。威力の距離減衰があるのは AP 弾で fo を持つ武器（Tempest・Squall・Hammerhead・Breacher・Talon・Crescendo）だけ。HE・EN は減衰しない。','d')}
{heat('ttk','小さな敵（HP 5,000）1体を倒すまでの秒数','撃ち始めの遅れ（回転待ち・溜め）も入る。','t')}
{heat('gd','群れ（20体・半径30mのかたまり）に10秒で入るダメージの合計','かたまりの手前の端がその距離。爆風・貫通・連鎖で何体にも入るほど多い。射程に入っている敵だけに当たる。','d')}
{heat('gc','向かってくる群れ（20体・HP 8,500）を全部倒すまでの秒数','群れが1秒に約11mで寄ってくる。⚠＝機体のすぐ近くまで来られた数（25m は最初から目の前にいるので多く出る）。','t')}
{heat('bd','大きな敵（半径15m）に30秒で入るダメージ','リロードの待ちも入る。','d')}
<h2>1. 1体の大きな敵に撃ち続けたときの、たまっていくダメージ（0〜30秒）</h2>
<p class="nt">最適射程で撃ちっぱなし。線が急なところ＝火力が出ている時間、平らなところ＝リロードなどの隙。上限160万で切っています。マウスを乗せると値が出ます。</p>{lg}
<h3>重武器</h3><div class="grid2">{''.join(panel(n) for n in heavy)}</div>
<h3>軽武器</h3><div class="grid2">{''.join(panel(n) for n in light)}</div>
<h2>2. 群れの殲滅力：20体（1体 8,500）を全部倒すまでの秒数</h2>
<p class="nt">短いほど強い。敵は時速約40km（1秒に約11m）でまっすぐ向かってくる。⚠＝機体のすぐ近くまで来られた数（5回の平均）。各武器は射程内のいちばん近い敵を狙う。</p>{lg}
{bars('','密集した群れ（250m先の、半径45mのかたまりで押し寄せる）','爆風・貫通・連鎖のある武器が強く出ます。')}
{bars('2','散らばった群れ（150〜275m先、四方からばらばらに来る）','1体ずつ倒す力と、遠くで当てられるか（射程・ばらけ）が効きます。')}
<details><summary>表で見る</summary><table><tr><th>武器</th><th></th><th>30秒の合計</th><th>平均/秒</th><th>密集 秒</th><th>近寄られた</th><th>散開 秒</th><th>近寄られた</th></tr>{rows}</table></details>
</div><div id="tip"></div><script>{js}</script></body></html>'''
open(os.path.join(HERE,'..','..','docs','weapon-sim.html'),'w').write(page)
