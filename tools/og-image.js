// Link-card image (og-image.png, 1200x630): a staged DEAD CITY scene from the test build (the remade mechs and aliens),
// a rear view of the player's machine facing the crowd, with the logo and copy laid over it.
// Usage (server running at the repo root: python3 -m http.server 8791 &):
//   node tools/og-image.js <out dir>      -> <out dir>/scene.png (the game view) and <out dir>/og-image.png (the card)
// env: PORT (8791), CFG (machine, cfg json), SEED (enemy layout), CAM json {b: distance behind, h: height, ly: look height, lf: look distance}
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const OUT=process.argv[2]||'og',E=process.env,PORT=E.PORT||8791,W=1200,H=630;
fs.mkdirSync(OUT,{recursive:true});
const CFG=E.CFG||'{"B":"std","G":"bip","A":"missile","L":"twin","R":"twin"}',CAM=JSON.parse(E.CAM||'{"b":12,"h":2.2,"ly":11,"lf":60,"x":5}');
(async()=>{const b=await chromium.launch(),errs=[];
 const c=await b.newContext({viewport:{width:W,height:H},deviceScaleFactor:2}),p=await c.newPage();
 await p.addInitScript(()=>{for(const k of['rg_name','t_rg_name'])localStorage.setItem(k,'TEST');for(const k of['rg_tut','t_rg_tut'])localStorage.setItem(k,'1')});
 await p.route(/\/index\.html$/,async rt=>{const res=await rt.fetch();let t=await res.text();
  t=t.replace("if(!/\\/test\\//.test(location.pathname))return;","");/* the test build: the remade models */
  t=t.replace("fx(sdt);camUpdate(dt);","fx(sdt);if(!window.__FZ)camUpdate(dt);").replace("if(state==='play'){update(sdt);","if(state==='play'&&!window.__FZ){update(sdt);");
  t=t.replace("const cfg={","window.__O=()=>({SET,P,UNL,cfg,sortie,modelsP,enemies,spawn,openPortal,kill,cam,R,scene,camYaw,get toSpawn(){return toSpawn},set toSpawn(v){toSpawn=v},setBK:v=>BK_OVR=v,ooAt:(t,p)=>{OO_MK=1;spawn(t,p);OO_MK=0;makeOomono(enemies[enemies.length-1])},get state(){return state},V:THREE.Vector3,bossFx});const cfg={");
  rt.fulfill({response:res,body:t})});
 p.on('pageerror',e=>errs.push(e.message));
 await p.goto(`http://localhost:${PORT}/index.html`);await p.waitForTimeout(4000);
 await p.evaluate(async cj=>{{const b=document.getElementById('dlOk');if(b&&b.offsetParent)b.click()}const T=__O();Object.assign(T.cfg,JSON.parse(cj));for(const k of['B','G'])if(T.cfg[k])T.UNL.push(k+':'+T.cfg[k]);
  await T.modelsP;T.SET.drop=false;T.sortie(1)},CFG);
 for(let k=0;k<60;k++){await p.waitForTimeout(500);if(await p.evaluate(()=>__O().state==='play'))break;await p.evaluate(()=>[...document.querySelectorAll('button')].filter(x=>/^(決定|受け取る|閉じる|OK)$/.test(x.textContent.trim())&&x.offsetParent).forEach(x=>x.click()))}
 await p.waitForTimeout(1500);
 /* the cast, placed in front of the machine (x: right of the view, z: ahead) */
 await p.evaluate(()=>{const T=__O();T.toSpawn=[];for(const e of T.enemies.slice())T.kill(e);T.P.hp=T.P.max=1e7;
  const yaw=T.camYaw,fx=Math.sin(yaw),fz=Math.cos(yaw),P=T.P.pos,at=(x,z,y)=>new T.V(P.x+fx*z-fz*x,y||0,P.z+fz*z+fx*x);window.__AT={yaw,P:P.clone()};
  T.setBK('quad');T.spawn('boss',at(-36,28));/* FENRIR, left */
  const S=[['flyer',-26,22],['flyer',-10,44],['flyer',12,34],['flyer',24,42],['flyer',2,56],
   ['mortar',17,26],['mortar',-28,46],['hound',-8,18],['hound',7,20],['hound',-14,24],['hound',13,16],['hound',22,22],['hound',-22,20],['hound',0,28],
   ['guard',26,30],['drone',4,30],['drone',-5,38],['shooter',30,40],['logi',-22,40]];
  for(const [t,x,z] of S)T.spawn(t,at(x,z));
  T.ooAt('sniper',at(20,64));T.ooAt('guard',at(12,40))});
 await p.waitForTimeout(9000);/* let them come out and start walking (headless runs slow) */
 await p.evaluate(()=>{const T=__O();T.toSpawn=[]});
 await p.waitForTimeout(3000);
 await p.evaluate(C=>{const T=__O();window.__FZ=1;T.P.hp=T.P.max;
  for(const el of document.body.children)if(el.id!=='c'&&el.tagName!=='CANVAS')el.style.visibility='hidden';
  const {yaw,P}=window.__AT,fx=Math.sin(yaw),fz=Math.cos(yaw),Q=T.P.pos;
  const sx=C.x||0;/* sideways: + puts the camera to the right of the machine */T.cam.position.set(Q.x-fx*C.b-fz*sx,(T.P.y||0)+C.h,Q.z-fz*C.b+fx*sx);T.cam.lookAt(Q.x+fx*C.lf-fz*sx*.4,C.ly,Q.z+fz*C.lf+fx*sx*.4);T.cam.updateMatrixWorld();
  T.R.setPixelRatio(2);T.R.setSize(innerWidth,innerHeight);T.cam.aspect=innerWidth/innerHeight;T.cam.updateProjectionMatrix()},CAM);
 await p.waitForTimeout(1500);
 await p.screenshot({path:path.join(OUT,'scene.png')});
 console.log(await p.evaluate(()=>{const T=__O(),v=new T.V();return T.enemies.map(e=>{v.copy(e.m.position).project(T.cam);return e.type+(e.oo?'*':'')+' '+v.x.toFixed(2)+','+v.y.toFixed(2)+' y'+e.m.position.y.toFixed(0)}).join(' | ')}));
 /* the card: the scene with the logo and copy (the game's fonts) */
 const bg='data:image/png;base64,'+fs.readFileSync(path.join(OUT,'scene.png')).toString('base64');
 const q=await (await b.newContext({viewport:{width:W,height:H},deviceScaleFactor:1})).newPage();
 await q.setContent(`<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@600;700&family=Zen+Kaku+Gothic+New:wght@500;700;900&display=swap" rel="stylesheet">
 <style>*{margin:0;box-sizing:border-box}body{width:${W}px;height:${H}px;position:relative;overflow:hidden;background:#140c08 url(${bg}) center/cover;font-family:'Zen Kaku Gothic New',sans-serif}
 .hz{position:absolute;left:0;right:0;top:0;height:12px;background:repeating-linear-gradient(-45deg,#ff5a1f 0 18px,#140c08 18px 36px)}
 .tg{position:absolute;left:0;top:0;right:0;height:210px;background:linear-gradient(#0d0705e6,#0d070500)}
 .bg{position:absolute;left:0;right:0;bottom:0;height:250px;background:linear-gradient(#0d070500,#0d0705ee 70%)}
 .logo{position:absolute;left:48px;top:36px;border-left:5px solid #ff5a1f;padding:2px 0 8px 22px}
 .logo h1{font:700 58px/1 'Chakra Petch';color:#fff;letter-spacing:2px}.logo h1 b{color:#ff5a1f}
 .logo p{font:600 14px 'Chakra Petch';color:#d9d0c8;letter-spacing:4px;margin-top:16px}
 .cp{position:absolute;left:48px;bottom:84px;font:900 44px/1.1 'Zen Kaku Gothic New';color:#ffd23a;letter-spacing:2px;text-shadow:0 2px 0 #0008}
 .ch{position:absolute;left:48px;bottom:32px;display:flex;gap:12px}.ch span{background:#ff5a1f;color:#fff;font:700 17px 'Zen Kaku Gothic New';padding:7px 14px}
 .r{position:absolute;right:42px;bottom:38px;color:#f2ebe4;font:700 17px 'Zen Kaku Gothic New'}</style></head><body>
 <div class="tg"></div><div class="bg"></div><div class="hz"></div>
 <div class="logo"><h1>HARD <b>POINT</b></h1><p>BIOMECH INVASION</p></div>
 <div class="cp">エイリアンの群れを殲滅せよ</div>
 <div class="ch"><span>自由にカスタマイズ</span><span>迫りくる群れと巨大ボス</span><span>スマホ・PCのブラウザですぐ遊べる</span></div>
 <div class="r">ブラウザで遊べる3DメカTPS</div></body></html>`);
 await q.evaluate(()=>document.fonts.ready);await q.waitForTimeout(800);
 await q.screenshot({path:path.join(OUT,'og-image.png')});
 console.log('errors',errs.slice(0,5));await b.close()})();
