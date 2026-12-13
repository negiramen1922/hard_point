// Promo PV (vertical 9:16, about 60 s) for events: records real gameplay frame by frame like tools/pv-harbor.js
// (the game clock is stepped 1/FPS per frame), adds captions, then joins the frames and the BGM with ffmpeg.
// Record the production build so only released content shows:
//   git worktree add /tmp/mainwt origin/main && python3 -m http.server 8791 -d /tmp/mainwt &
//   node tools/pv-promo.js <out dir> [scene list]   -> <out dir>/pv.mp4
// scenes: open,city,custom,desert,harbor,bosses,feat,end   env: FPS (30), W/H (540x960 CSS px, x DSF 2 = 1080x1920), PORT (8791),
//   ONLY_FRAMES=1 (keep the jpgs, no mp4), BGM=<song id> (boss), STEP=n (record every n-th frame only, for a quick look)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{execSync}=require('child_process');
const OUT=process.argv[2]||'/tmp/pvp',LIST=(process.argv[3]||'open,city,custom,cards,harbor,bosses,feat,end').split(','),E=process.env,
  FPS=+(E.FPS||30),W=+(E.W||540),H=+(E.H||960),DSF=+(E.DSF||2),PORT=E.PORT||8791,STEP=+(E.STEP||1);
fs.mkdirSync(OUT,{recursive:true});for(const f of fs.readdirSync(OUT))if(/^f\d+\.jpg$/.test(f))fs.unlinkSync(path.join(OUT,f));
(async()=>{const b=await chromium.launch({args:['--js-flags=--max-old-space-size=4096']});let c,p;const errs=[];
 const openPage=async()=>{if(c)await c.close();c=await b.newContext({viewport:{width:W,height:H},deviceScaleFactor:DSF});p=await c.newPage();p.setDefaultTimeout(180000);
 await p.addInitScript(()=>{for(const k of['rg_name','t_rg_name'])localStorage.setItem(k,'PILOT');for(const k of['rg_tut','t_rg_tut'])localStorage.setItem(k,'1')});
 await p.route(/\/index\.html$/,async rt=>{const res=await rt.fetch();let t=await res.text();
  t=t.replace("function loop(t){\n  requestAnimationFrame(loop);","function loop(t){\n  if(!window.__MAN)requestAnimationFrame(loop);");
  t=t.replace("const cfg={",`window.__T=()=>({launch,openPick,nextWave,enemies,P,V,cam,scene,R,spawn,ARENA,modelsP,nearest,useBody,useLeg,AB,joy,inp,buildMech,WP,BODY,LEGS,WIP,
    get cfg(){return cfg},get mech(){return mech},
    get state(){return state},get phase(){return phase},setSP(ph,s){phase=ph;sub=s},setDif(v){DIF=v},clearTo(){toSpawn=[]},get lockT(){return lockT},setLock(e){lockT=e},
    setYaw(y,pt){camYaw=y;if(pt!=null)camPitch=pt},get camYaw(){return camYaw},step(dt){window.__tt=(window.__tt||performance.now())+dt*1000;loop(window.__tt)}});const cfg={`);
  /* no supply pods (and their landing marks) or repair drones in the PV: the next wave just starts */
  t=t.replace("function supplyDrop(rare,cb){","function supplyDrop(rare,cb){if(window.__MAN){if(cb)setTimeout(cb,0);return}");
  t=t.replace("function repairDrone(pct,fix){","function repairDrone(pct,fix){if(window.__MAN)return;");
  rt.fulfill({response:res,body:t})});
 p.on('pageerror',e=>errs.push(e.message));
 await p.goto(`http://localhost:${PORT}/index.html`);await p.waitForTimeout(3500);
 await p.evaluate(async()=>{const b=document.getElementById('dlOk');if(b&&b.offsetParent)b.click();await __T().modelsP});await p.waitForTimeout(1500);
 for(let k=0;k<6;k++){await p.evaluate(()=>[...document.querySelectorAll("button")].filter(x=>/^(決定|受け取る|閉じる|OK)$/.test(x.textContent.trim())&&x.offsetParent).forEach(x=>x.click()));await p.waitForTimeout(200)}
 await p.evaluate(()=>document.fonts.ready);
 /* overlay: captions + fade (vertical layout: big copy in the upper third, names in the lower third) */
 const F=`"Zen Kaku Gothic New",sans-serif`,FE=`"Chakra Petch","Zen Kaku Gothic New",sans-serif`;
 await p.addStyleTag({content:`#plh,.lvdbg,#ver,#testMark,[class*=testb],#hurt,#banner,#mimi{display:none!important}body:not(.pvPick) #pick{display:none!important}
  body.pvPick #pick .pc{transition:none}body.pvPick #pick .pc.pvHi{transform:scale(1.06);box-shadow:0 0 0 3px #ff6a24,0 0 30px #ff6a24aa;z-index:2}body.pvPick #pkR{display:none}
  body.pvPick .pk{width:92vw;margin-top:16vh}body.pvPick .pk h3{font-size:${Math.round(W*.05)}px}body.pvPick .pk h3 small{font-size:${Math.round(W*.032)}px}
  body.pvPick #pkC{grid-template-columns:1fr;gap:${Math.round(W*.03)}px}
  body.pvPick .pc{display:flex;align-items:center;gap:${Math.round(W*.035)}px;padding:${Math.round(W*.03)}px ${Math.round(W*.035)}px;font-size:${Math.round(W*.034)}px}
  body.pvPick .pc b{font-size:${Math.round(W*.048)}px}body.pvPick .pc i{font-size:${Math.round(W*.026)}px}body.pvPick .pc .crate{flex:none;transform:scale(1.25);margin:0 ${Math.round(W*.02)}px}
  #pvF{position:fixed;inset:0;background:#000;opacity:0;z-index:99998;pointer-events:none}
  #pvFl{position:fixed;inset:0;background:#fff;opacity:0;z-index:99997;pointer-events:none}
  #pvV{position:fixed;inset:0;z-index:99990;pointer-events:none;background:linear-gradient(#000a 0%,#0000 26%,#0000 70%,#000b 100%)}
  #pvT{position:fixed;inset:0;z-index:99999;pointer-events:none;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;color:#fff;text-shadow:0 2px 14px #000c;opacity:0}
  .lg{font:700 ${Math.round(W*.155)}px ${FE};letter-spacing:.04em;line-height:1;color:#fff;text-shadow:0 0 18px #ff5a1e88,0 3px 0 #000}
  .lg b{color:#ff6a24;font-weight:700}
  .cp{font:700 ${Math.round(W*.062)}px ${F};letter-spacing:.08em;margin-top:.6em}
  .sm{font:700 ${Math.round(W*.042)}px ${F};letter-spacing:.06em;color:#ffd2a8;margin-top:.5em}
  .url{font:700 ${Math.round(W*.046)}px ${FE};letter-spacing:.02em;margin-top:1.4em;padding:.45em .9em;border:2px solid #ff6a24;background:#0009;border-radius:6px}
  .go{font:700 ${Math.round(W*.05)}px ${F};color:#111;background:#ff6a24;padding:.35em 1.2em;margin-top:1em;border-radius:40px;letter-spacing:.12em;text-shadow:none}
  #pvC{position:fixed;left:0;right:0;top:9%;z-index:99999;pointer-events:none;text-align:center;color:#fff;font:700 ${Math.round(W*.07)}px/1.35 ${F};text-shadow:0 2px 12px #000,0 0 3px #000;opacity:0;letter-spacing:.04em}
  #pvC em{font-style:normal;color:#ff7a2a}
  #pvN{position:fixed;left:6%;bottom:13%;z-index:99999;pointer-events:none;color:#fff;font:700 ${Math.round(W*.08)}px ${FE};text-shadow:0 2px 10px #000;opacity:0;border-left:6px solid #ff5a1e;padding-left:.45em;line-height:1.1}
  #pvN small{display:block;font:700 ${Math.round(W*.04)}px ${F};color:#cfe6ff;letter-spacing:.1em;margin-top:.25em}
  #pvM{position:fixed;left:0;right:0;bottom:5%;z-index:99999;pointer-events:none;text-align:center;color:#fffc;font:700 ${Math.round(W*.04)}px ${FE};letter-spacing:.12em;text-shadow:0 2px 8px #000}`});
 await p.evaluate(()=>{for(const id of['pvV','pvFl','pvF','pvT','pvC','pvN','pvM']){const d=document.createElement('div');d.id=id;document.body.appendChild(d)}window.__MAN=true;for(const e of document.querySelectorAll('body *')){const own=[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('').trim();const af=getComputedStyle(e,'::after').content+getComputedStyle(e,'::before').content;if(own==='TEST'||/TEST/.test(af))e.style.setProperty('display','none','important')}});
 await p.evaluate(()=>{const rc=new THREE.Raycaster();let hid=[];
  window.__occ=(T,c)=>{hid=[];const P=new THREE.Vector3(T.P.pos.x,T.P.y+2.5,T.P.pos.z),d=c.position.clone().sub(P),L=d.length();rc.set(P,d.normalize());rc.far=L;rc.camera=c;let hits=[];try{hits=rc.intersectObjects(T.scene.children,true)}catch(e){}
   for(const h of hits){let o=h.object,m=false;for(let q=o;q;q=q.parent)if(q===T.mech){m=true;break}if(m||!o.visible||!o.isMesh)continue;const bs=o.geometry&&(o.geometry.boundingSphere||(o.geometry.computeBoundingSphere(),o.geometry.boundingSphere));if(bs&&bs.radius*Math.max(o.scale.x,o.scale.y,o.scale.z)>150)continue;o.visible=false;hid.push(o)}};
  window.__occR=()=>{for(const o of hid)o.visible=true;hid=[]}});
 await p.waitForTimeout(300)};
 let fn=0,gi=0;const dt=1/FPS;
 const shot=async()=>{if(gi++%STEP===0)await p.screenshot({path:path.join(OUT,'f'+String(fn++).padStart(5,'0')+'.jpg'),type:'jpeg',quality:90})};
 const run=async(n,pre,post,rec=true)=>{for(let i=0;i<n;i++){await p.evaluate(([i,n,pre,post,dt])=>{const T=__T();if(T.state==='pick'&&!window.__NOPICK){const pc=document.querySelector('#pkC .pc span');if(pc)pc.click()}if(pre)(new Function('T','i','n','dt',pre))(T,i,n,dt);T.step(dt);if(post)(new Function('T','i','n','dt',post))(T,i,n,dt)},[i,n,pre,post,dt]);if(rec)await shot()}};
 const ff=async(sec,pre)=>{await run(Math.round(sec/.05),pre,null,false)};
 const ui=(sel,html,op)=>p.evaluate(([s,h,o])=>{const d=document.getElementById(s);if(h!=null)d.innerHTML=h;if(o!=null)d.style.opacity=o},[sel,html,op]);
 /* fade from/to black over len frames at the clip ends (fi/fo = 0 to skip one end) */
 const fade=(fi,fo)=>`{const f=document.getElementById('pvF');f.style.opacity=Math.max(0,${fi}?1-i/${fi}:0,${fo}?(i-(n-${fo}))/${fo}:0);}`;
 /* a quick white flash at the clip start (hard cut accent) */
 const flash=`{document.getElementById('pvFl').style.opacity=Math.max(0,.55-i*.11);}`;
 const show=(id,a,b)=>`{document.getElementById('${id}').style.opacity=Math.min(1,Math.max(0,(i-${a||0})/${Math.round(FPS*.25)}))*Math.min(1,Math.max(0,(n-(${b||0})-i)/${Math.round(FPS*.25)}));}`;
 const AUTO=`const t=T.enemies.find(o=>o.type==='boss')||((T.lockT&&T.enemies.includes(T.lockT))?T.lockT:T.nearest(T.P.pos,140));T.P.hp=T.P.max;let mx=0,mz=0;if(t){const dx=t.m.position.x-T.P.pos.x,dz=t.m.position.z-T.P.pos.z,dd=Math.hypot(dx,dz)||1,ux=dx/dd,uz=dz/dd,want=window.__RNG||22,rad=Math.max(-1,Math.min(1,(dd-want)/10)),sg=Math.sin(i*.012)>0?1:-1;mx=ux*rad-uz*sg*.8;mz=uz*rad+ux*sg*.8;const ty=Math.atan2(dx,dz);T.setYaw(T.camYaw+Math.atan2(Math.sin(ty-T.camYaw),Math.cos(ty-T.camYaw))*.12,window.__PIT)}
    const r=Math.hypot(T.P.pos.x,T.P.pos.z);if(r>T.ARENA*.6){mx-=T.P.pos.x/r;mz-=T.P.pos.z/r}const y=T.camYaw,fx=Math.sin(y),fz=Math.cos(y),rx=-Math.cos(y),rz=Math.sin(y);T.joy.x=Math.max(-1,Math.min(1,mx*rx+mz*rz));T.joy.y=Math.max(-1,Math.min(1,-(mx*fx+mz*fz)));T.inp.all=!!t&&!window.__HOLD;`;
 /* chase camera behind the mech, looking past it at the target; side offset S */
 /* chase camera: follows a smoothed heading toward the target (no snapping when the target changes),
    orbits by sw radians over the clip starting at a0, pushes in slowly and drifts in height, so the angle keeps moving */
 const CHASE=(D,Hh,S=0,sw=0,a0=0)=>`{const t=T.enemies.find(o=>o.type==='boss')||((T.lockT&&T.enemies.includes(T.lockT))?T.lockT:T.nearest(T.P.pos,160));const P=T.P.pos,c=T.cam,u=i/n;let dx=Math.sin(T.camYaw),dz=Math.cos(T.camYaw),qy=0;if(t){const q=t.m.position;dx=q.x-P.x;dz=q.z-P.z;qy=Math.max(q.y||0,t.y||0)}const L=Math.hypot(dx,dz)||1,ta=Math.atan2(dx,dz);
  if(window.__ca==null)window.__ca=ta;window.__ca+=Math.atan2(Math.sin(ta-window.__ca),Math.cos(ta-window.__ca))*.045;const h=window.__ca,a=h+${a0}+${sw}*(u-.5),Dn=${D}*(1.08-.16*u),Hn=${Hh}*(1+.12*Math.sin(u*Math.PI*1.3));
  const want=new T.V(P.x-Math.sin(a)*Dn+Math.cos(a)*${S},T.P.y+Hn,P.z-Math.cos(a)*Dn-Math.sin(a)*${S});window.__cp=window.__cp||want.clone();window.__cp.lerp(want,.35);c.position.copy(window.__cp);
  const ly=Math.min((qy+T.P.y)*.5+2,T.P.y+Hn*.55),ah=Math.min(L*.45,${D}*.6),lk=new T.V(P.x+Math.sin(h)*ah,ly,P.z+Math.cos(h)*ah);window.__cl=window.__cl||lk.clone();window.__cl.lerp(lk,.2);c.lookAt(window.__cl);c.clearViewOffset();window.__occ(T,c);T.R.render(T.scene,c);window.__occR()}`;
 const ORBIT=(R,Hh,a0,a1,lk)=>`const u=i/n,a=${a0}+(${a1}-${a0})*u,c=T.cam;c.position.set(Math.sin(a)*${R},${Hh},Math.cos(a)*${R});c.lookAt(${lk||'0,0,0'});T.R.render(T.scene,c);`;
 const hud=on=>p.evaluate(o=>{document.getElementById('hud').style.visibility=o?'':'hidden';document.getElementById('ctl').style.setProperty('display','none','important');const hid=el=>{if(!el)return;let e=el;while(e.parentElement&&e.parentElement!==document.body&&e.parentElement.id!=='hud')e=e.parentElement;if(e!==document.body&&e.id!=='hud')e.style.setProperty('display','none','important')};hid(document.getElementById('fireC'));hid([...document.querySelectorAll('body *')].find(x=>x.childElementCount===0&&x.textContent.trim()==='左Shift'))},on);
 /* loadout: body, drive, and weapons picked from a list by slot type (heavy/light) */
 const setCfg=(B,G,want)=>p.evaluate(([B,G,want])=>{const T=__T(),cf=T.cfg;cf.B=B;cf.G=G;cf.A=T.BODY[B].ab;const used=[];cf.W=T.BODY[B].slots.map(s=>{const k=want.find(w=>T.WP[w]&&T.WP[w].c===s&&!used.includes(w))||want.find(w=>T.WP[w]&&T.WP[w].c===s)||Object.keys(T.WP).find(w=>T.WP[w].c===s&&!(T.WIP.W||[]).includes(w));used.push(k);return k});return cf.W},[B,G,want]);
 const startMap=async(map,stage,dif)=>{await p.evaluate(([m,s,d])=>{const T=__T();T.setDif(d);T.launch(s,m)},[map,stage,dif]);for(let k=0;k<400;k++){const s=await p.evaluate(()=>__T().state);if(s==='play')break;await p.evaluate(()=>__T().step(.05))}
   await p.evaluate(()=>{const T=__T();T.P.hp=T.P.max;window.__cp=null;window.__cl=null;window.__ca=null})};
 const toBoss=async()=>{await p.evaluate(()=>{const T=__T();T.enemies.length=0;T.clearTo();T.setSP('ruins',3);T.nextWave()});for(let k=0;k<900;k++){const s=await p.evaluate(()=>{const T=__T();T.P.hp=T.P.max;return T.phase+'/'+T.state});if(s==='boss/play')break;await p.evaluate(()=>__T().step(.05))}
   for(let k=0;k<900;k++){const s=await p.evaluate(()=>{const T=__T();T.P.hp=T.P.max;const e=T.enemies.find(o=>o.type==='boss');return !!e&&!(e.mat>0)&&!e.intro&&!e.call});if(s)break;await p.evaluate(()=>__T().step(.05))}};
 const S=x=>Math.round(FPS*x);

 for(const sc of LIST){console.log('scene',sc,new Date().toISOString());await openPage();
  if(sc==='open'){/* 0-4 s: the city from above, the logo */
   await setCfg('std','bip',['gat','shot']);await startMap('deadcity',1,0);await p.evaluate(()=>{const T=__T();T.enemies.length=0;T.clearTo();T.setSP('pvhold',0)});await ff(5);await hud(false);
   await ui('pvT','<div class="lg">HARD<br><b>POINT</b></div><div class="cp">ブラウザで遊べるメカTPS</div>',0);
   await run(S(4.2),fade(S(.6),0)+show('pvT',S(.5),S(.2)),ORBIT(70,34,.4,1.3,'0,4,0'))}
  if(sc==='city'){/* 4-11 s: a real fight in DEAD CITY */
   await setCfg('std','bip',['gat','shot']);await startMap('deadcity',2,1);await p.evaluate(()=>{window.__RNG=26;window.__PIT=.2});await ff(6,AUTO);await hud(false);
   await ui('pvC','エイリアンの群れを<br><em>殲滅せよ</em>',0);await ui('pvN','DEAD CITY',0);
   await run(S(6),AUTO+flash+show('pvC',S(.3),S(.2))+show('pvN',S(.3),S(.2)),CHASE(17,7.5,0,1.1,-.55));await ui('pvN',null,0)}
  if(sc==='custom'){/* 11-20 s: parts swapped on the spot, orbiting camera */
   await startMap('deadcity',1,0);await p.evaluate(()=>{const T=__T();T.enemies.length=0;T.clearTo();T.setSP('pvhold',0)});await hud(false);
   const L=[['std','bip',['gat','shot']],['fort','tank',['cannon','beam']],['quad','horse',['twin','rkt','shot','mini']],['lite','rev',['shot','twin']],['cerb','horse',['gat','melt','cannon']],['chim','skate',['twin','pod','rkt','burst']],['lanc','bip',['beam','shot']],['fort','spider',['burst','gat']]];
   await ui('pvC','ボディ・脚・武器を<br>組み替えて<br><em>自分だけの機体に</em>',0);
   const per=S(8/L.length);let k=0;
   for(const [B,G,Wn] of L){const ws=await setCfg(B,G,Wn);await p.evaluate(()=>{const T=__T();T.buildMech();const bb=new THREE.Box3().setFromObject(T.mech),sz=bb.getSize(new THREE.Vector3());window.__fit={d:Math.max(sz.y*1.05,Math.hypot(sz.x,sz.z)*.8,5),h:sz.y*.5,y0:bb.min.y}});
    const nm=await p.evaluate(ws=>{const T=__T();return [T.BODY[T.cfg.B].n,T.LEGS[T.cfg.G].n,ws.map(w=>T.WP[w].n).join(' / ')]},ws);
    await ui('pvN',`${nm[0]}<small>${nm[1]}　${nm[2]}</small>`,1);
    const a0=k*.55;
    await run(per,`T.P.hp=T.P.max;T.inp.all=false;T.joy.x=0;T.joy.y=0;{const o=document.getElementById('pvC'),g=${k}*${per}+i,N=${per*L.length};o.style.opacity=Math.min(1,Math.max(0,(g-${S(.3)})/${S(.3)}))*Math.min(1,(N-g)/${S(.3)});}`+(k===0?flash:'')+`{const fl=document.getElementById('pvFl');if(${k}>0)fl.style.opacity=Math.max(0,.35-i*.12);}`,
     `const P=T.P.pos,c=T.cam,u=i/n,F=window.__fit,a=T.camYaw+.7+${a0}+u*.5;c.position.set(P.x+Math.sin(a)*F.d,F.y0+F.h*1.1,P.z+Math.cos(a)*F.d);c.lookAt(P.x,F.y0+F.h*1.2,P.z);T.R.render(T.scene,c);`);k++}
   await ui('pvN',null,0);await ui('pvC',null,0)}
  if(sc==='cards'){/* the roguelike part: a supply drop's three cards, one is picked */
   await setCfg('std','bip',['gat','shot']);await startMap('desert',2,1);await p.evaluate(()=>{window.__RNG=24;window.__PIT=.18});await ff(5,AUTO);await hud(false);
   await ui('pvN','SCORCHED DUNES',0);
   await run(S(1.8),AUTO+flash+show('pvN',S(.3),S(.15)),CHASE(16,6,0,.5,.3));
   await p.evaluate(()=>{window.__NOPICK=1;document.body.classList.add('pvPick');const T=__T();T.inp.all=false;T.openPick(false,()=>{})});
   await ui('pvN','',0);await ui('pvC','選ぶカードで<br><em>毎回ちがう戦い方に</em>',0);
   const pk=S(3.6),hi=S(1.4),sel=S(2.6);
   await run(pk,`{const pc=[...document.querySelectorAll('#pkC .pc')],k=i<${hi}?-1:Math.min(pc.length-1,Math.floor((i-${hi})/${S(.4)}));pc.forEach((e,j)=>e.classList.toggle('pvHi',j===k));const pk=document.querySelector('#pick .pk');if(pk){const a=Math.min(1,i/${S(.25)});pk.style.transform='translateY('+(1-a)*40+'px) scale('+(0.94+0.06*a)+')';pk.style.opacity=a}}`+show('pvC',S(.3),-999)+(`if(i===${sel}){const pc=document.querySelectorAll('#pkC .pc');const e=pc[Math.min(2,pc.length-1)];if(e){e.classList.add('pvHi');e.querySelector('span').click()}}`),
    `{const pk=document.getElementById('pick');pk.style.opacity=i>${sel}?Math.max(0,1-(i-${sel})/${S(.3)}):1;}`);
   await p.evaluate(()=>{window.__NOPICK=0;document.body.classList.remove('pvPick');const pk=document.getElementById('pick');pk.style.opacity='';document.getElementById('pvC').style.opacity=0});
   await run(S(4.5),AUTO+`{document.getElementById('pvFl').style.opacity=Math.max(0,.4-i*.1)}`,CHASE(16,4.5,0,-.9,.4));await ui('pvN',null,0);await ui('pvC',null,0)}
  if(sc==='desert'){/* 20-27 s: a heavy loadout in the dunes */
   await setCfg('fort','tank',['cannon','gat']);await startMap('desert',2,1);await p.evaluate(()=>{window.__RNG=28;window.__PIT=.18});await ff(6,AUTO);await hud(false);
   await ui('pvN','SCORCHED DUNES',0);
   await run(S(5),AUTO+flash+show('pvN',S(.3),S(.2)),CHASE(16,4.5,0,-.9,.55));await ui('pvN',null,0)}
  if(sc==='harbor'){/* 27-33 s: the harbor's own creatures */
   await setCfg('quad','spider',['twin','rkt','shot','mini']);await startMap('harbor',2,0);
   await p.evaluate(()=>{const T=__T();T.enemies.length=0;T.clearTo();const P=T.P.pos,V=T.V;const put=(k,x,z)=>T.spawn(k,new V(P.x+x,0,P.z+z));put('kolga',-10,46);put('kolga',26,58);put('mjoll',-8,26);put('mjoll',6,30);put('mjoll',14,24);put('drifa',-14,34);put('drifa',10,40);put('drifa',0,44);put('manta',18,50);T.setYaw(0,.22)});
   await p.evaluate(()=>{window.__RNG=26;window.__PIT=.2});await ff(1.2,AUTO);await hud(false);
   await ui('pvN','FROST HARBOR',0);
   await run(S(4.5),AUTO+flash+show('pvN',S(.3),S(.2))+`if(T.enemies.length<6){const P=T.P.pos,V=T.V;T.spawn(['mjoll','drifa','kolga'][i%3],new V(P.x+(Math.random()-.5)*40,0,P.z+40))}`,CHASE(21,10,0,.8,-.2));await ui('pvN',null,0)}
  if(sc==='bosses'){/* 33-49 s: four bosses, about 4 s each */
   const BS=[['deadcity',1,'FENRIR','DEAD CITY',['std','bip',['gat','shot']],16,15,5.5,.9,-.5],['desert',1,'JORMUNGANDR','SCORCHED DUNES',['lanc','bip',['beam','shot']],22,13,3.5,-.7,.7],['harbor',1,'AEGIR','FROST HARBOR',['cerb','horse',['gat','melt','cannon']],16,15,6,.6,1.1],['harbor',2,'BALDR','FROST HARBOR',['fort','tank',['cannon','beam']],30,26,15,-.9,-.3]];
   let k=0;for(const [m,st,bn,mn,ld,rng,D,Hh,sw,a0] of BS){await setCfg(...ld);await startMap(m,st,1);await toBoss();await p.evaluate(r=>{window.__RNG=r;window.__PIT=.12},rng);await ff(2.5,AUTO);await hud(false);
    await ui('pvN',`${bn}<small>${mn} ― BOSS</small>`,0);if(k===0)await ui('pvC','巨大ボスとの<br><em>死闘</em>',0);
    await run(S(3.7),AUTO+flash+show('pvN',S(.25),S(.15))+(k===0?show('pvC',S(.2),S(.1)):''),CHASE(D,Hh*.45+2.5,0,sw,a0));k++}
   await ui('pvN',null,0);await ui('pvC',null,0)}
  if(sc==='feat'){/* 49-54 s: phone and PC, no install */
   await setCfg('chim','skate',['twin','pod','rkt','burst']);await startMap('desert',1,1);await p.evaluate(()=>{window.__RNG=26;window.__PIT=.2});await ff(5,AUTO);await hud(false);
   await ui('pvC','スマホでもPCでも<br><em>インストール不要</em>',0);
   await run(S(5),AUTO+flash+show('pvC',S(.3),S(.1))+fade(0,S(.5)),CHASE(15,6,0,-1.3,.5))}
  if(sc==='end'){/* 54-60 s: the end card over a slow orbit */
   await setCfg('std','bip',['gat','shot']);await startMap('deadcity',1,0);await p.evaluate(()=>{const T=__T();T.enemies.length=0;T.clearTo();T.setSP('pvhold',0);T.buildMech()});await ff(1);await hud(false);
   await ui('pvC','',0);await ui('pvT','<div class="lg">HARD<br><b>POINT</b></div><div class="cp">ブラウザで遊べるメカTPS</div><div class="sm">無料・登録不要ですぐ遊べる</div><div class="url">negiramen1922.github.io/hard_point</div><div class="go">今すぐプレイ</div>',0);
   await run(S(6),fade(S(.5),0)+show('pvT',S(.4),-999)+`{const fl=document.getElementById('pvF');if(i>=${S(.5)})fl.style.opacity=.45*Math.min(1,(i-${S(.5)})/${S(.5)});}`,
    `const P=T.P.pos,c=T.cam,u=i/n,a=T.camYaw+Math.PI+.5+u*.6;c.position.set(P.x+Math.sin(a)*8,T.P.y+2.6,P.z+Math.cos(a)*8);c.lookAt(P.x,T.P.y+3.4,P.z);T.R.render(T.scene,c);`)}
 }
 console.log('frames',fn,'errs',errs.slice(0,5));await c.close();await b.close();
 if(!E.ONLY_FRAMES){const fr=FPS/STEP;let au='';
  if(E.NOBGM!=='1'){const sec=Math.ceil(fn/fr)+1;execSync(`node ${__dirname}/pv-bgm.js ${E.BGM||'boss'} ${sec} ${OUT}/bgm.raw`,{stdio:'inherit'});au=`-f s16le -ar 44100 -ac 2 -i ${OUT}/bgm.raw -c:a aac -b:a 192k -shortest`}
  execSync(`ffmpeg -y -loglevel error -framerate ${fr} -i ${OUT}/f%05d.jpg ${au} -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart ${OUT}/pv.mp4`);console.log('wrote',OUT+'/pv.mp4')}
})();
