// Writes the "parts and enemies" chapter of docs/spec.md (between <!-- gen:parts --> and <!-- /gen:parts -->) from the game's own data,
// and a picture of every body / drive / weapon / alien to docs/spec/img/.
// Usage (from the repository root): node tools/spec-gen.js        (needs Playwright; starts its own local server)
// Run it again after changing parts, enemies or models. The test-site parts (WIP) are included and marked.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{spawn}=require('child_process');
const ROOT=path.resolve(__dirname,'..'),IMG=path.join(ROOT,'docs/spec/img'),PORT=8797;
const src=fs.readFileSync(path.join(ROOT,'index.html'),'utf8');
// enemy tables written inline in spawn(): base HP, hit radius, speed
const obj=(re)=>{const m=src.match(re);if(!m)return{};const o={};for(const p of m[1].matchAll(/(\w+):(.+?)(?=,\w+:|$)/g))o[p[1]]=p[2];return o};
const HP=obj(/hp=\{(drone:[^}]*?),boss:/),SPD=obj(/spd:\{(drone:[^}]*?),boss:/),RAD=obj(/r:\{(drone:[^}]*?),boss:/);
const BOSSM=obj(/boss:\(13000\+stage\*5000\)\*\(\{([^}]*)\}/);
// enemy attacks: damage(n,…,'name') and lobShell(…,'name',{…dmg:n}) and eShoot(e,dir,speed,dmg,…) by enemy type
const ATK={};const addA=(nm,v)=>{const m=nm.match(/^(.+?)の(.+)$/);if(!m)return;(ATK[m[1]]=ATK[m[1]]||new Map()).set(m[2],v)};
for(const m of src.matchAll(/damage\(([^,]{1,40}),[^;]{0,80}?'([^']+の[^']+)'/g))addA(m[2],m[1]);
for(const m of src.matchAll(/lobShell\([^;]{0,200}?'([^']+の[^']+)',\{[^}]*?R:([\d.]+),dmg:(\d+)/g))if(+m[3])addA(m[1],m[3]+'（範囲'+m[2]+'m）');
const SHOT={shooter:'酸弾',flyer:'光弾',manta:'氷弾',fjalar:'結晶の針'};
{const L=src.split('\n');L.forEach((l,i)=>{for(const m of l.matchAll(/eShoot\(e,[^;]*?,(\d+),(\d+),'(\w+)'/g)){let t=null;for(let j=i;j>=0&&!t;j--){const s=j===i?l.slice(0,m.index):L[j];const k=[...s.matchAll(/e\.type==='(\w+)'/g)];if(k.length)t=k[k.length-1][1]}
  if(t&&SHOT[t]&&!(ATK['@'+t]&&ATK['@'+t].has(SHOT[t])))(ATK['@'+t]=ATK['@'+t]||new Map()).set(SHOT[t],m[2]+'（弾速'+m[1]+'）')}})}
if(/lobShell\(from,to\)/.test(src))(ATK['@mortar']=new Map()).set('迫撃弾','150（範囲5m）');

(async()=>{fs.mkdirSync(IMG,{recursive:true});
 const srv=spawn('python3',['-m','http.server',String(PORT)],{cwd:ROOT,stdio:'ignore'});await new Promise(r=>setTimeout(r,800));
 const b=await chromium.launch(),p=await (await b.newContext({viewport:{width:1280,height:720}})).newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{for(const k of['rg_name','t_rg_name'])localStorage.setItem(k,'SPEC');for(const k of['rg_tut','t_rg_tut'])localStorage.setItem(k,'1')});
 await p.route(/\/index\.html$/,async rt=>{const res=await rt.fetch();let t=await res.text();
  t=t.replace("if(!/\\/test\\//.test(location.pathname))return;","");// the test site: WIP parts are kept
  t=t.replace("const cfg={","window.__G=()=>({WP,BODY,LEGS,ABIL,WIP,WCAT,WCAT_OF,DEXE,ENAME,UNLOCK_COST,DEF_UNL,MAPS,modelsP,pvBuild,makeQuad,visBox,bossFx,scene,setBK:v=>{BK_OVR=v},getStage:()=>stage,setStage:v=>{stage=v}});const cfg={");
  rt.fulfill({response:res,body:t})});
 await p.goto(`http://localhost:${PORT}/index.html`);await p.waitForFunction(()=>window.__G&&window.HP_TEST,null,{timeout:30000});
 await p.evaluate(async()=>{const b=document.getElementById('dlOk');if(b&&b.offsetParent)b.click();await __G().modelsP});
 const D=await p.evaluate(()=>{const G=__G(),cl=o=>JSON.parse(JSON.stringify(o,(k,v)=>k==='mt'||k==='lay'?undefined:v));
  return{WP:cl(G.WP),BODY:cl(G.BODY),LEGS:cl(G.LEGS),ABIL:cl(G.ABIL),WIP:{B:G.WIP.B,W:G.WIP.W,G:G.WIP.G},WCAT:Object.fromEntries(Object.entries(G.WCAT).map(([k,v])=>[k,v.n])),WCAT_OF:G.WCAT_OF,DEXE:G.DEXE,ENAME:G.ENAME,COST:G.UNLOCK_COST,DEF:G.DEF_UNL,MAPS:G.MAPS}});
 // pictures: one renderer, three lights, the part centred, seen from the front-left a little above
 const shot=async(kind,id)=>p.evaluate(async([kind,id])=>{const G=__G();if(!window.__R){const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(480,360);R.setClearColor(0x2a2c30);const S=new THREE.Scene();
    S.add(new THREE.HemisphereLight(0xfff0e0,0x4a3a2c,1.05));const d=new THREE.DirectionalLight(0xffe0c0,.9);d.position.set(5,9,7);S.add(d);const d2=new THREE.DirectionalLight(0x9fc8ff,.35);d2.position.set(-6,3,-5);S.add(d2);window.__R={R,S,C:new THREE.PerspectiveCamera(28,4/3,.05,2000)}}
   const {R,S,C}=__R;let g;
   if(kind==='e'){const boss=id.startsWith('boss_'),k=boss?id.slice(5):id,keep=G.getStage();if(boss)G.setBK(k);let q=null;try{q=G.makeQuad(boss?'boss':k,new THREE.MeshLambertMaterial({color:0x5a2448}))}catch(e){}G.setStage(keep);G.setBK(null);if(!q)return null;
     if(q.laser){G.scene.remove(q.laser);const i=G.bossFx.indexOf(q.laser);if(i>=0)G.bossFx.splice(i,1)}q.root.position.set(0,q.cy,0);g=new THREE.Group();g.add(q.root);g.updateMatrixWorld(true);const bb=new THREE.Box3().setFromObject(q.root),c=bb.getCenter(new THREE.Vector3());q.root.position.sub(c);g.userData.r=bb.getSize(new THREE.Vector3()).length()*.5}
   else{try{g=G.pvBuild(kind,id)}catch(e){return null}}
   S.add(g);const r=g.userData.r||2,dist=r/Math.tan(14*Math.PI/180)*.72,yaw=kind==='e'?.75:.6,pit=.2;C.position.set(Math.sin(yaw)*Math.cos(pit)*dist,Math.sin(pit)*dist,Math.cos(yaw)*Math.cos(pit)*dist);C.near=r*.05;C.far=r*20;C.updateProjectionMatrix();C.lookAt(0,0,0);
   await new Promise(r=>setTimeout(r,60));R.render(S,C);const u=R.domElement.toDataURL('image/jpeg',.82);S.remove(g);return u},[kind,id]);
 const save=(f,u)=>{if(u)fs.writeFileSync(path.join(IMG,f),Buffer.from(u.split(',')[1],'base64'));return !!u};
 const pic={};
 for(const id in D.BODY)pic['b_'+id]=save('b_'+id+'.jpg',await shot('B',id));
 for(const id in D.LEGS)pic['g_'+id]=save('g_'+id+'.jpg',await shot('G',id));
 for(const id in D.WP)pic['w_'+id]=save('w_'+id+'.jpg',await shot('W',id));
 /* NIDHOGG's body is laid out only while it swims: no still picture */
 for(const x of D.DEXE)pic['e_'+x.k]=x.k==='boss_nidhogg'?false:save('e_'+x.k+'.jpg',await shot('e',x.k));
 await b.close();srv.kill();

 // ---------- the chapter ----------
 const md=[],P=s=>md.push(s),img=k=>pic[k]?`<img src="spec/img/${k}.jpg" width="240">`:'（画像なし）',d1=s=>String(s||'').replace(/\|/g,'／').replace(/\n/g,' ');
 const rel=(list,id)=>list.includes(id)?'テスト版だけ':'本番';const unl=(k,id)=>(D.DEF[k]||[]).includes(id)?'最初から':D.COST+' スクラップ';
 // the game's expressions in words
 const pretty=v=>String(v).replace(/^(\d+)\+Math\.min\(([\d.]+),wave\*([\d.]+)\)$/,'$1（波ごとに +$3、最大 +$2）').replace(/^ph>=2\?(\d+):(\d+)$/,'$2（第2形態から $1）').replace(/^big\?(\d+):(\d+)$/,'$2（集合体 $1）').replace(/^fin\?(\d+):(\d+)$/,'$2（最後の形態 $1）')
   .replace(/^(\d+)\*dt$/,'$1／秒').replace(/^(\d+)\*\(1-dd\/([\d.]+)\)$/,'最大 $1（中心から $2m で 0）').replace(/^q\.vk==='garma'\?([\d.]+):([\d.]+)$/,'$2');
 P('## 6. パーツ・敵の性能（`node tools/spec-gen.js` で自動生成）');P('');
 P(`この章は \`index.html\` のデータから作っている（手で直さない。直すときはゲームの数値を変えてから再生成）。画像は \`docs/spec/img/\`。最終生成：${new Date().toISOString().slice(0,10)}`);P('');
 P('- 数値はゲーム内部の値。HP とダメージは画面の表示と同じ（2026-12-23 から。それまでは内部の値×100 で表示）');
 P('- 武器の DPS・DPM（1分あたりのダメージ）の計算は `docs/weapon-balance.md`');P('');
 // bodies
 P('### 6-1. ボディ');P('');P('| 画像 | ボディ | 種類 | HP | 重さ | 旋回 | スロット | アビリティ | 公開 | 入手 |');P('|---|---|---|---|---|---|---|---|---|---|');
 for(const [id,x] of Object.entries(D.BODY)){const a=D.ABIL[x.ab]||{};P(`| ${img('b_'+id)} | **${x.n}**（\`${id}\`） | ${x.ty} | ${x.hp} | ${x.wt} | ${x.turn} | ${x.slots.map((c,i)=>(x.sn?x.sn[i]+'：':'')+c).join('・')} | ${a.n||x.ab}${x.fx?'（固定武器：'+(D.WP[x.fx]||{}).n+'）':''} | ${rel(D.WIP.B,id)} | ${unl('B',id)} |`)}
 P('');for(const [id,x] of Object.entries(D.BODY))P(`- **${x.n}**：${d1(x.d)}${x.sp?`（移動 ×${x.sp}）`:''}`);P('');
 // abilities
 P('### 6-2. アビリティ（ボディ内蔵）');P('');P('| アビリティ | 種類 | 再使用（秒） | 効果時間（秒） | 説明 |');P('|---|---|---|---|---|');
 for(const [id,x] of Object.entries(D.ABIL))P(`| **${x.n}**（\`${id}\`） | ${x.ty} | ${x.cd} | ${x.dur||'—'} | ${d1(x.d)} |`);P('');
 // drives
 P('### 6-3. ドライブ');P('');P('| 画像 | ドライブ | 種類 | 速度 | 積載 | HP | 重さ | アビリティ（再使用秒・時間秒） | 公開 | 入手 |');P('|---|---|---|---|---|---|---|---|---|---|');
 for(const [id,x] of Object.entries(D.LEGS))P(`| ${img('g_'+id)} | **${x.n}**（\`${id}\`） | ${x.ty} | ${x.spd} | ${x.cap} | ${x.hp} | ${x.wt} | ${x.ab.n}（${x.ab.cd}${x.ab.dur?'・'+x.ab.dur:''}${x.ab.toggle?'・切り替え':''}） | ${rel(D.WIP.G,id)} | ${unl('G',id)} |`);
 P('');for(const [id,x] of Object.entries(D.LEGS))P(`- **${x.n}**：${d1(x.d)}`);P('');
 P('- 速度は積載（ボディ＋武器＋アビリティの重さの合計 ÷ ドライブの積載）で落ちる。HP はボディ＋ドライブ');P('');
 // weapons
 const wf=x=>{const f=[];const add=(k,n,u='')=>{if(x[k]!=null&&x[k]!==0)f.push(n+' '+(Array.isArray(x[k])?x[k].join('/'):x[k])+u)};
  add('dmg','威力');add('dps','威力/秒');if(x.pel)f.push('散弾 '+x.pel+'粒');if(x.burst)f.push(x.burst+'連バースト');add('rate','連射','/秒');add('rmax','最大連射','/秒');add('mag','装弾');add('rl','リロード','秒');add('aoe','爆発半径','m');add('range','射程','m');add('rng','射程','m');add('vel','弾速');add('spread','ばらつき');add('charge','チャージ','秒');add('maxT','照射','秒');add('cd','待ち','秒');add('heatT','過熱まで','秒');add('fuelT','燃料','秒');add('burn','燃焼');add('chain','連鎖');add('cut','カット率');add('fo','距離減衰');return f.join('、')};
 P('### 6-4. 武器');P('');P('| 画像 | 武器 | 分類 | 重/軽 | 重さ | 弾種 | 数値 | 公開 | 入手 |');P('|---|---|---|---|---|---|---|---|---|');
 for(const [id,x] of Object.entries(D.WP))P(`| ${img('w_'+id)} | **${x.n}**（\`${id}\`） | ${D.WCAT[D.WCAT_OF[id]]||'—'} | ${x.c} | ${x.wt} | ${x.am||'—'} | ${wf(x)} | ${rel(D.WIP.W,id)} | ${unl('W',id)} |`);
 P('');for(const [id,x] of Object.entries(D.WP))P(`- **${x.n}**：${d1(x.d)}`);P('');
 P('- 弾種：AP（徹甲）・HE（榴弾）・EN（エネルギー）。距離減衰 `fo` は [減り始め m, 最小になる m, 最小の倍率]');P('');
 // enemies
 P('### 6-5. エイリアン');P('');P('HP は1波目・難易度ノーマルの基本値（波が進むと ×(1+波×0.09)、難易度で倍率）。ボスは (13000＋ステージ×5000)×倍率。攻撃は内部のダメージ値');P('');
 P('| 画像 | 名前 | 種類 | 出るマップ | HP | 速さ | 当たり半径 | 攻撃 |');P('|---|---|---|---|---|---|---|---|');
 const mapN=k=>(D.MAPS.find(m=>m.id===k)||{}).n||'DEAD CITY';
 for(const x of D.DEXE){const boss=x.k.startsWith('boss_'),k=boss?x.k.slice(5):x.k,nm=x.n;const at=new Map([...(ATK[nm]||new Map())].filter(([a,v])=>!/q\.|\bo\./.test(v)));for(const [a,v] of (ATK['@'+k]||new Map()))at.set(a,v);
  const hp=boss?'×'+(x.k==='boss_garma'?'1.65':BOSSM[k]?pretty(BOSSM[k]):'1'):(HP[k]||'—');P(`| ${img('e_'+x.k)} | **${nm}**（\`${x.k}\`） | ${x.j} | ${mapN(x.map)} | ${hp} | ${boss?3.2:pretty(SPD[k]||'—')} | ${boss?'—':(RAD[k]||'—')} | ${[...at].map(([a,v])=>a+' '+pretty(v)).join('、')||x.a} |`)}
 P('');for(const x of D.DEXE)P(`- **${x.n}**（攻撃：${x.a}）：${d1(x.d)}`);P('');
 const out=md.join('\n'),SP=path.join(ROOT,'docs/spec.md');let s=fs.readFileSync(SP,'utf8');const A='<!-- gen:parts -->',B='<!-- /gen:parts -->';
 if(s.includes(A))s=s.slice(0,s.indexOf(A)+A.length)+'\n'+out+'\n'+s.slice(s.indexOf(B));else s=s.replace('\n## 関連ファイル',`\n${A}\n${out}\n${B}\n\n---\n\n## 関連ファイル`);
 fs.writeFileSync(SP,s);console.log('images',Object.values(pic).filter(Boolean).length,'/',Object.keys(pic).length,'missing',Object.keys(pic).filter(k=>!pic[k]).join(' '),'errors',errs.slice(0,3))})();
